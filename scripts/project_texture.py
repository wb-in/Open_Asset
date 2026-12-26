"""Proprietary HD source-art texture projection onto SF3D/TripoSR GLB models.

Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) — All Rights Reserved.
NOT open source. Stored privately inside wb-in/Open_Asset.

One model:  python project_texture.py model.glb source.png out.glb
All assets: python project_texture.py assets/ out/
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import struct
import numpy as np
import trimesh
import cv2
from PIL import Image


def raster(pts, depth, faces, attr, H, W):
    """Vectorized z-buffer: faces are batched by bounding-box size."""
    out = np.zeros((H * W, attr.shape[1]), np.float32)
    z = np.full(H * W, -1e9, np.float32)
    p = pts[faces]
    lo = np.maximum(np.floor(p.min(1)).astype(int) - 1, 0)
    ext = np.minimum(np.ceil(p.max(1)).astype(int) + 1, [W - 1, H - 1]) - lo + 1
    size = 2 ** np.ceil(np.log2(np.maximum(ext.max(1), 1))).astype(int)
    for n in np.unique(size):
        ids = np.flatnonzero((size == n) & (ext > 0).all(1))
        gy, gx = np.mgrid[0:n, 0:n].reshape(2, -1)
        step = max(1, 400000 // (n * n))
        for i in range(0, len(ids), step):
            j = ids[i : i + step]
            a, b, c = p[j, 0], p[j, 1], p[j, 2]
            d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
            d = np.where(np.abs(d) < 1e-9, np.inf, d)[:, None]
            X = lo[j, 0:1] + gx
            Y = lo[j, 1:2] + gy
            dx = X - c[:, 0:1]
            dy = Y - c[:, 1:2]
            u = ((b[:, 1] - c[:, 1])[:, None] * dx + (c[:, 0] - b[:, 0])[:, None] * dy) / d
            v = ((c[:, 1] - a[:, 1])[:, None] * dx + (a[:, 0] - c[:, 0])[:, None] * dy) / d
            w = 1 - u - v
            k, t = np.nonzero((u >= -0.01) & (v >= -0.01) & (w >= -0.01) & (X < W) & (Y < H) & np.isfinite(d))
            if k.size == 0:
                continue
            f = faces[j[k]]
            bc = np.stack([u[k, t], v[k, t], w[k, t]], 1)
            dd = (bc * depth[f]).sum(1)
            at = Y[k, t] * W + X[k, t]
            np.maximum.at(z, at, dd)
            win = dd >= z[at]
            out[at[win]] = np.einsum("ij,ijk->ik", bc[win], attr[f[win]])
    return out.reshape(H, W, -1), (z > -1e8).reshape(H, W)


def sample(img, xy):
    m = xy.astype(np.float32)
    if m.shape[1] > 30000:
        return np.concatenate(
            [sample(img, m[:, i : i + 30000]) for i in range(0, m.shape[1], 30000)],
            axis=1,
        )
    return cv2.remap(img, m[..., 0], m[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def source_mask(path):
    a = np.array(Image.open(path).convert("RGBA"))
    rgb = a[..., :3].copy()
    H, W = a.shape[:2]
    border = np.r_[rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]].astype(int)
    bg = np.median(border, 0)
    if (a[..., 3] < 128).mean() > 0.02:
        m = a[..., 3] > 128
    elif (np.abs(border - bg).max(1) < 22).mean() > 0.85:
        near = (np.abs(rgb.astype(int) - bg).max(2) < 22).astype(np.uint8)
        if bg.min() > 200:
            px_ = rgb.astype(int)
            near |= ((np.ptp(px_, axis=2) < 14) & (px_.mean(2) > 165)).astype(np.uint8)
        lab = cv2.connectedComponents(near)[1]
        edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
        m = ~(np.isin(lab, edge) & (near > 0))
    else:
        try:
            from rembg import remove

            m = np.array(remove(Image.fromarray(rgb)))[..., 3] > 128
        except Exception:
            gm = np.zeros((H, W), np.uint8)
            cv2.grabCut(
                rgb,
                gm,
                (W // 20, H // 20, W * 9 // 10, H * 9 // 10),
                np.zeros((1, 65)),
                np.zeros((1, 65)),
                5,
                cv2.GC_INIT_WITH_RECT,
            )
            m = (gm == 1) | (gm == 3)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    if n < 2:
        raise ValueError("no subject found in source image")
    m = np.isin(lab, 1 + np.flatnonzero(st[1:, 4] > 0.03 * st[1:, 4].max()))
    return rgb.astype(np.float32), m


def bbox(m):
    y, x = np.nonzero(m)
    return np.array([x.min(), y.min()]), np.array([x.max(), y.max()])


def view(V, yaw, pitch=0.0):
    c, s = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)
    P = V @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    return P @ np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]])


def glb_colors(path, count):
    """Read COLOR_0 directly: trimesh drops it when the primitive also has a material."""
    with open(path, "rb") as fh:
        b = fh.read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20 : 20 + n])
    prims = [p for me in j["meshes"] for p in me["primitives"] if "COLOR_0" in p["attributes"]]
    ac = next(
        j["accessors"][p["attributes"]["COLOR_0"]]
        for p in prims
        if j["accessors"][p["attributes"]["COLOR_0"]]["count"] == count
    )
    bv = j["bufferViews"][ac["bufferView"]]
    k = 4 if ac["type"] == "VEC4" else 3
    dt = {5121: np.uint8, 5123: np.uint16, 5126: np.float32}[ac["componentType"]]
    off = 28 + n + bv.get("byteOffset", 0) + ac.get("byteOffset", 0)
    step = bv.get("byteStride", k * np.dtype(dt).itemsize)
    c = np.array([np.frombuffer(b, dt, 3, off + i * step) for i in range(count)], np.float32)
    return c * {np.uint8: 1, np.uint16: 1 / 257, np.float32: 255}[dt]


def _resize_max(im: Image.Image, max_dim: int) -> Image.Image:
    w, h = im.size
    m = max(w, h)
    if m <= max_dim:
        return im
    scale = max_dim / float(m)
    return im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.LANCZOS)


def process(glb, src, out, mirror=False, min_iou=0.55, tex_size=1024, force_yaw=None, compare_out=None):
    scene = trimesh.load(glb, force="scene", process=False)
    mesh = max(scene.geometry.values(), key=lambda g: len(g.faces))
    V0 = np.array(mesh.vertices)
    V = V0 - V0.mean(0)
    F = np.array(mesh.faces)
    N = np.array(mesh.vertex_normals)
    textured = (
        getattr(mesh.visual, "uv", None) is not None
        and getattr(mesh.visual.material, "baseColorTexture", None) is not None
    )
    rgb, mask = source_mask(src)
    k = min(1.0, 1024 / max(mask.shape))
    if k < 1:
        rgb = cv2.resize(rgb, None, fx=k, fy=k)
        mask = cv2.resize(mask.astype(np.uint8), None, fx=k, fy=k) > 0
    H, W = mask.shape
    lo, hi = bbox(mask)
    T = tex_size
    if textured:
        mat = mesh.visual.material
        UV = np.array(mesh.visual.uv)
        tex = np.array(mat.baseColorTexture.convert("RGB").resize((T, T), Image.LANCZOS), np.float32)
        uvp = np.c_[UV[:, 0] * (T - 1), (1 - UV[:, 1]) * (T - 1)]
    else:
        vc = glb_colors(glb, len(mesh.vertices))
        mesh.vertex_attributes.pop("color", None)
        mesh.visual = trimesh.visual.ColorVisuals(mesh, vertex_colors=vc.astype(np.uint8))

    def fit(yaw, pitch, sc):
        P = view(V, yaw, pitch)
        q = np.c_[P[:, 0], -P[:, 1]]
        s = (hi - lo) / np.maximum(np.ptp(q, axis=0), 1e-6)
        px = (q - q.min(0)) * s + lo
        h, w = max(1, int(H * sc)), max(1, int(W * sc))
        buf, m = raster(px * sc, P[:, 2], F, uvp if textured else vc, h, w)
        mk = cv2.resize(mask.astype(np.uint8), (w, h), interpolation=0) > 0
        iou = (m & mk).sum() / max((m | mk).sum(), 1)
        col = sample(tex, buf) if textured else buf
        small = cv2.resize(rgb, (w, h))
        both = cv2.erode((m & mk).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        if both.sum() < 50:
            return -9, iou, yaw, pitch, P, px, s, 0.0
        g1 = cv2.cvtColor(np.clip(col, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
        g2 = cv2.cvtColor(small.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)

        def ncc(x, y):
            x = x[both] - x[both].mean()
            y = y[both] - y[both].mean()
            return float((x * y).sum() / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-6))

        edges = lambda g: cv2.GaussianBlur(
            np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)),
            (0, 0),
            2,
        )
        match = 0.6 * ncc(cv2.GaussianBlur(g1, (0, 0), 1.5), cv2.GaussianBlur(g2, (0, 0), 1.5)) + 0.4 * ncc(
            edges(g1), edges(g2)
        )
        score = iou + match - 0.25 * abs(np.log(max(s[0], 1e-6) / max(s[1], 1e-6)))
        return score, iou, yaw, pitch, P, px, s, match

    sc = 256 / max(H, W)
    r = np.radians
    yaws = range(150, 211, 10) if force_yaw is None else [force_yaw]
    coarse = sorted((fit(r(y), r(p), sc) for y in yaws for p in (-15, 0, 15)), key=lambda x: -x[0])
    tops = []
    for c in coarse:
        if all(np.cos(c[2] - t[2]) < 0.9 for t in tops):
            tops.append(c)
        if len(tops) == 3:
            break
    steps = (-8, -4, 0, 4, 8) if force_yaw is None else (0,)
    best = max(
        (fit(t[2] + r(y), t[3] + r(p), sc * 2) for t in tops for y in steps for p in (-7, 0, 7)),
        key=lambda x: x[0],
    )
    _, iou, yaw, pitch, P, px, s, match = best
    info = f"yaw={np.degrees(yaw) % 360:.0f} pitch={np.degrees(pitch):.0f} IoU={iou:.2f} match={match:.2f} mirror={mirror}"
    if iou < min_iou or (match < 0.15 and force_yaw is None):
        return info + " SKIPPED (poor match, original kept)", None

    buf, m = raster(px, P[:, 2], F, uvp if textured else vc, H, W)
    render = sample(tex, buf) if textured else buf
    g = lambda im, mk: np.where(
        mk, cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) * 0.6 + 60, 255
    ).astype(np.uint8)
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(render, m), g(rgb, mask), None)
    mag = np.linalg.norm(flow, axis=2, keepdims=True)
    flow = cv2.GaussianBlur(flow * np.minimum(1, 0.04 * max(H, W) / (mag + 1e-6)), (0, 0), 6)
    px2 = px + sample(flow, px[None])[0]

    attr = np.c_[px2, P[:, 2], view(N, yaw, pitch)[:, 2]]
    if textured:
        A, used = raster(uvp, np.zeros(len(V)), F, attr, T, T)
    else:
        A, used = attr[None].astype(np.float32), np.ones((1, len(V)), bool)
    front = raster(px, P[:, 2], F, P[:, 2:3], H, W)[0][..., 0]
    back = raster(px, -P[:, 2], F, P[:, 2:3], H, W)[0][..., 0]
    tol = 0.03 * np.ptp(V, axis=0).max()
    xy = A[..., :2]
    flat = xy - sample(flow, xy)
    isfront = A[..., 3] >= 0
    vis = np.where(isfront, A[..., 2] >= sample(front, flat) - tol, mirror & (A[..., 2] <= sample(back, flat) + tol))
    safe = cv2.erode(mask.astype(np.float32), np.ones((5, 5), np.uint8))
    w = (np.clip((np.abs(A[..., 3]) - 0.2) / 0.4, 0, 1) * vis * used * sample(safe, xy)).astype(np.float32)
    col = sample(rgb, xy)
    base = tex if textured else vc[None]

    # Bounded per-channel color transfer removes SF3D pastel/neon casts safely.
    good = (w > 0.8) & used
    coverage = good.sum() / max(used.sum(), 1)
    base2 = base.copy()
    if good.sum() > 200 and coverage > 0.05:
        for c in range(3):
            x, y = base[..., c][good], col[..., c][good]
            gain = np.clip(y.std() / (x.std() + 1e-6), 0.7, 1.3)
            off = np.clip(y.mean() - gain * x.mean(), -60, 60)
            base2[..., c] = base[..., c] + min(1.0, coverage / 0.25) * (base[..., c] * (gain - 1) + off)
    if textured:
        w = cv2.GaussianBlur(w, (0, 0), 1.5)
    new = np.clip(base2 * (1 - w[..., None]) + col * w[..., None], 0, 255).astype(np.uint8)
    if textured:
        gut = (~used) & (cv2.dilate(used.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
        new = cv2.inpaint(new, gut.astype(np.uint8), 3, cv2.INPAINT_TELEA)
        mat.baseColorTexture = Image.fromarray(new)
        mat.baseColorTexture.format = "PNG"
    else:
        mesh.visual.vertex_colors = np.c_[new[0], np.full(len(V), 255)].astype(np.uint8)
    if textured:
        for name in ("normalTexture", "metallicRoughnessTexture", "emissiveTexture", "occlusionTexture"):
            im = getattr(mat, name, None)
            if im is not None and max(im.size) > T:
                setattr(mat, name, _resize_max(im, T))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    scene.export(out)

    def shot(colors, ang, cam_pitch):
        Q = view(V, yaw + ang, cam_pitch)
        q = np.c_[Q[:, 0], -Q[:, 1]] * ((hi - lo)[1] / np.maximum(np.ptp(Q[:, 1]), 1e-6)) * 0.90
        q += [W / 2, H / 2] - (q.min(0) + q.max(0)) / 2
        b, mm = raster(q, Q[:, 2], F, uvp if textured else colors, H, W)
        return np.where(mm[..., None], sample(colors, b) if textured else b, 255).astype(np.uint8)

    old = tex if textured else vc
    nw = new.astype(np.float32) if textured else new[0].astype(np.float32)
    # Negate pitch on BACK so top-down shots do not tilt the underside up in compare.jpg.
    row = np.hstack(
        [
            np.where(mask[..., None], rgb, 255).astype(np.uint8),
            shot(old, 0, pitch),
            shot(nw, 0, pitch),
            shot(nw, np.radians(45), pitch),
            shot(nw, np.pi, -pitch),
        ]
    )
    row_img = Image.fromarray(row).resize((1500, max(1, 300 * H // W)), Image.LANCZOS)
    if compare_out:
        os.makedirs(os.path.dirname(os.path.abspath(compare_out)), exist_ok=True)
        row_img.save(compare_out, quality=90)
    return info + " OK", row_img


def main():
    ap = argparse.ArgumentParser(description="Sharpen GLB colors using the source image")
    ap.add_argument("paths", nargs="+", help="model.glb source.png out.glb  OR  assets_folder out_folder")
    ap.add_argument("--mirror", action="store_true", help="also paint the back (symmetric weapons only)")
    ap.add_argument("--tex-size", type=int, default=1024, choices=[512, 1024, 2048])
    ap.add_argument("--yaw", type=float, help="force front angle in degrees if auto-match misses")
    ap.add_argument("--compare-out", default=None, help="optional path to write comparison JPEG")
    a = ap.parse_args()
    p = a.paths
    if len(p) == 3:
        jobs = [tuple(p)]
    else:
        os.makedirs(p[1], exist_ok=True)
        jobs = []
        for d in sorted(glob.glob(os.path.join(p[0], "*", ""))):
            for glb in sorted(glob.glob(d + "*.glb")):
                if glb.lower().endswith("_hd.glb"):
                    continue
                if os.path.exists(d + "source.png"):
                    jobs.append((glb, d + "source.png", os.path.join(p[1], os.path.basename(glb)[:-4] + "_hd.glb")))
    rows = []
    for glb, src, out in jobs:
        try:
            msg, row = process(
                glb,
                src,
                out,
                mirror=a.mirror,
                tex_size=a.tex_size,
                force_yaw=a.yaw,
                compare_out=a.compare_out if len(jobs) == 1 else None,
            )
            if row:
                rows.append(row)
        except Exception as e:
            msg = f"FAILED: {e}"
        print(os.path.basename(glb), msg, flush=True)
    if rows and not (len(jobs) == 1 and a.compare_out):
        sheet = Image.new("RGB", (1500, sum(r.height for r in rows)), "white")
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        out_dir = p[1] if len(p) == 2 else (os.path.dirname(os.path.abspath(p[2])) or ".")
        sheet.save(os.path.join(out_dir, "compare.jpg"), quality=88)


if __name__ == "__main__":
    main()
