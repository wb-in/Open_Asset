"""Proprietary headless 4-angle smooth UV-textured 3D GLB preview renderer.

Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) — All Rights Reserved.
NOT open source. Unauthorized copying, reuse, or redistribution prohibited.

Pure NumPy + Pillow orthographic z-buffer rasterizer with smooth position-welded
vertex normals and per-pixel UV texture sampling — runs reliably on any headless
Linux CPU runner without OpenGL/OSMesa/X11.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GLB_MAGIC = 0x46546C67
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942
TYPE_N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def _compute_smooth_normals(pos: np.ndarray, faces: np.ndarray) -> np.ndarray:
    """Compute area-weighted smooth vertex normals welded by 3D position."""
    f0 = pos[faces[:, 0]]
    f1 = pos[faces[:, 1]]
    f2 = pos[faces[:, 2]]
    fn = np.cross(f1 - f0, f2 - f0)  # area-weighted

    bmin = pos.min(axis=0)
    bmax = pos.max(axis=0)
    diag = float(np.linalg.norm(bmax - bmin)) or 1.0
    eps = max(1e-6, diag * 1e-4)
    q = np.rint((pos - bmin) / eps).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    n_unique = int(inv.max()) + 1 if len(inv) else 0

    wn = np.zeros((n_unique, 3), dtype=np.float32)
    np.add.at(wn, inv[faces[:, 0]], fn)
    np.add.at(wn, inv[faces[:, 1]], fn)
    np.add.at(wn, inv[faces[:, 2]], fn)
    norms = np.linalg.norm(wn, axis=1, keepdims=True)
    wn = wn / np.maximum(norms, 1e-8)
    return wn[inv]


def _load_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20:
        raise ValueError(f"{path.name}: file too short")
    magic, version, total_len = struct.unpack_from("<III", data, 0)
    if magic != GLB_MAGIC or version != 2:
        raise ValueError(f"{path.name}: not a glTF 2.0 binary")
    json_bytes = None
    bin_bytes = None
    cur = 12
    while cur + 8 <= min(total_len, len(data)):
        clen, ctype = struct.unpack_from("<II", data, cur)
        start = cur + 8
        if ctype == CHUNK_JSON:
            json_bytes = data[start : start + clen]
        elif ctype == CHUNK_BIN:
            bin_bytes = data[start : start + clen]
        cur = start + clen
    if json_bytes is None or bin_bytes is None:
        raise ValueError(f"{path.name}: missing JSON/BIN chunk")

    g = json.loads(json_bytes.decode("utf-8"))
    prim = g["meshes"][0]["primitives"][0]
    attrs = prim["attributes"]
    accs = g["accessors"]
    bvs = g["bufferViews"]

    def read_acc(idx: int) -> np.ndarray:
        acc = accs[idx]
        bv = bvs[acc["bufferView"]]
        off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        count = acc["count"]
        comp = acc["componentType"]
        nc = TYPE_N[acc["type"]]
        dt = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[comp]
        item = np.dtype(dt).itemsize
        stride = bv.get("byteStride") or (item * nc)
        if stride == item * nc:
            arr = np.frombuffer(bin_bytes, dtype=dt, count=count * nc, offset=off).copy()
            return arr.reshape(count, nc) if nc > 1 else arr
        out = np.empty((count, nc), dtype=dt)
        for i in range(count):
            out[i] = np.frombuffer(bin_bytes, dtype=dt, count=nc, offset=off + i * stride)
        return out if nc > 1 else out[:, 0]

    pos = read_acc(attrs["POSITION"]).astype(np.float32)
    if "indices" in prim:
        faces = read_acc(prim["indices"]).astype(np.int64).reshape(-1, 3)
    else:
        faces = np.arange(len(pos), dtype=np.int64).reshape(-1, 3)

    uv = read_acc(attrs["TEXCOORD_0"]).astype(np.float32) if "TEXCOORD_0" in attrs else None
    vcol = None
    if "COLOR_0" in attrs:
        raw_c = read_acc(attrs["COLOR_0"])
        if raw_c.dtype == np.uint8:
            vcol = raw_c[:, :3].astype(np.float32) / 255.0
        elif raw_c.dtype == np.uint16:
            vcol = raw_c[:, :3].astype(np.float32) / 65535.0
        else:
            vcol = np.clip(raw_c[:, :3].astype(np.float32), 0.0, 1.0)

    tex_rgb = None
    mat_idx = prim.get("material")
    if mat_idx is not None and "materials" in g:
        mat = g["materials"][mat_idx]
        pbr = mat.get("pbrMetallicRoughness", {})
        bc_tex = pbr.get("baseColorTexture")
        if bc_tex is not None and "textures" in g and "images" in g:
            img_idx = g["textures"][bc_tex["index"]]["source"]
            img_obj = g["images"][img_idx]
            if "bufferView" in img_obj:
                bv = bvs[img_obj["bufferView"]]
                off = bv.get("byteOffset", 0)
                blen = bv["byteLength"]
                with Image.open(io.BytesIO(bin_bytes[off : off + blen])) as im:
                    tex_rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0

    vn = _compute_smooth_normals(pos, faces)

    bmin = pos.min(axis=0)
    bmax = pos.max(axis=0)
    center = (bmin + bmax) * 0.5
    extent = float(np.linalg.norm(bmax - bmin)) or 1.0
    pos_n = (pos - center) / (extent * 0.5)
    return pos_n, faces, vn, uv, tex_rgb, vcol, len(pos), len(faces)


def _render_panel(
    pos_n: np.ndarray,
    faces: np.ndarray,
    vn: np.ndarray,
    uv: np.ndarray | None,
    tex_rgb: np.ndarray | None,
    vcol: np.ndarray | None,
    yaw_deg: float,
    pitch_deg: float,
    size: int,
    label: str,
) -> Image.Image:
    ys_bg = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None]
    top = np.array([15.0, 23.0, 39.0], dtype=np.float32)
    bot = np.array([7.0, 11.0, 20.0], dtype=np.float32)
    bg = np.clip(top * (1.0 - ys_bg[:, :, None]) + bot * ys_bg[:, :, None], 0.0, 255.0)
    canvas = np.broadcast_to(bg, (size, size, 3)).copy() / 255.0

    yr = math.radians(yaw_deg)
    pr = math.radians(pitch_deg)
    cy, sy = math.cos(yr), math.sin(yr)
    cp, sp = math.cos(pr), math.sin(pr)

    def rotate(arr: np.ndarray) -> np.ndarray:
        x1 = arr[:, 0] * cy + arr[:, 2] * sy
        z1 = -arr[:, 0] * sy + arr[:, 2] * cy
        y1 = arr[:, 1]
        y2 = y1 * cp - z1 * sp
        z2 = y1 * sp + z1 * cp
        return np.stack((x1, y2, z2), axis=1)

    v_rot = rotate(pos_n)
    n_rot = rotate(vn)

    max_xy = max(float(np.abs(v_rot[:, 0]).max()), float(np.abs(v_rot[:, 1]).max()), 1e-4)
    scale = (size * 0.42) / max_xy
    sx = size * 0.5 + v_rot[:, 0] * scale
    sy_px = size * 0.52 - v_rot[:, 1] * scale
    sz = v_rot[:, 2]

    # Subtle floor shadow ellipse before rasterizing model pixels.
    bot_y = int(min(size - 16, float(sy_px.max()) - 2))
    yy_s, xx_s = np.ogrid[:size, :size]
    sh_dx = (xx_s - size * 0.5) / (size * 0.26)
    sh_dy = (yy_s - bot_y) / 10.0
    sh_mask = (sh_dx * sh_dx + sh_dy * sh_dy) <= 1.0
    canvas[sh_mask] = np.array([4.0 / 255.0, 7.0 / 255.0, 14.0 / 255.0], dtype=np.float32)

    zbuf = np.full((size, size), -1e9, dtype=np.float32)

    # Pre-compute smooth lighting factor per vertex (two-sided flip per triangle below).
    key_dir = np.array([0.48, 0.58, 0.66], dtype=np.float32)
    key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([-0.65, 0.22, 0.35], dtype=np.float32)
    fill_dir /= np.linalg.norm(fill_dir)
    rim_rgb = np.array([0.14, 0.42, 0.60], dtype=np.float32)

    has_tex = uv is not None and tex_rgb is not None
    if has_tex:
        th, tw = tex_rgb.shape[:2]
        tex_max_x = float(tw - 1)
        tex_max_y = float(th - 1)
    has_vcol = vcol is not None

    # Sort front-to-back? Not required with z-buffer, keep simple loop over triangles.
    p0x = sx[faces[:, 0]]
    p0y = sy_px[faces[:, 0]]
    p1x = sx[faces[:, 1]]
    p1y = sy_px[faces[:, 1]]
    p2x = sx[faces[:, 2]]
    p2y = sy_px[faces[:, 2]]
    z0a = sz[faces[:, 0]]
    z1a = sz[faces[:, 1]]
    z2a = sz[faces[:, 2]]

    n0a = n_rot[faces[:, 0]]
    n1a = n_rot[faces[:, 1]]
    n2a = n_rot[faces[:, 2]]

    if has_tex:
        uv0 = uv[faces[:, 0]]
        uv1 = uv[faces[:, 1]]
        uv2 = uv[faces[:, 2]]
    elif has_vcol:
        c0a = vcol[faces[:, 0]]
        c1a = vcol[faces[:, 1]]
        c2a = vcol[faces[:, 2]]

    # Pre-compute flat vertex-shade multiplier for both front/back orientation.
    diff_key_f = np.clip((n_rot * key_dir).sum(axis=1), 0.0, 1.0)
    diff_fill_f = np.clip((n_rot * fill_dir).sum(axis=1), 0.0, 1.0)
    rim_f = np.power(np.clip(1.0 - np.abs(n_rot[:, 2]), 0.0, 1.0), 2.5)
    shade_f = (0.40 + 0.64 * diff_key_f + 0.20 * diff_fill_f).astype(np.float32)

    diff_key_b = np.clip((-n_rot * key_dir).sum(axis=1), 0.0, 1.0)
    diff_fill_b = np.clip((-n_rot * fill_dir).sum(axis=1), 0.0, 1.0)
    shade_b = (0.40 + 0.64 * diff_key_b + 0.20 * diff_fill_b).astype(np.float32)

    f_idx = faces[:, 0]
    f_idx1 = faces[:, 1]
    f_idx2 = faces[:, 2]

    max_px = size - 1
    for i in range(len(faces)):
        x0, y0 = float(p0x[i]), float(p0y[i])
        x1, y1 = float(p1x[i]), float(p1y[i])
        x2, y2 = float(p2x[i]), float(p2y[i])

        min_x = int(math.floor(min(x0, x1, x2)))
        max_x = int(math.ceil(max(x0, x1, x2)))
        min_y = int(math.floor(min(y0, y1, y2)))
        max_y = int(math.ceil(max(y0, y1, y2)))
        if max_x < 0 or min_x > max_px or max_y < 0 or min_y > max_px:
            continue
        if min_x < 0:
            min_x = 0
        if max_x > max_px:
            max_x = max_px
        if min_y < 0:
            min_y = 0
        if max_y > max_px:
            max_y = max_px

        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-6:
            continue

        # Determine two-sided normal flip using average vertex normal Z for this triangle.
        nz_avg = float(n0a[i, 2] + n1a[i, 2] + n2a[i, 2])
        if nz_avg >= 0.0:
            s0, s1, s2 = float(shade_f[f_idx[i]]), float(shade_f[f_idx1[i]]), float(shade_f[f_idx2[i]])
        else:
            s0, s1, s2 = float(shade_b[f_idx[i]]), float(shade_b[f_idx1[i]]), float(shade_b[f_idx2[i]])
        r0, r1, r2 = float(rim_f[f_idx[i]]), float(rim_f[f_idx1[i]]), float(rim_f[f_idx2[i]])

        inv_d = 1.0 / denom
        # Pixel center coords in the triangle bounding box.
        xs = np.arange(min_x, max_x + 1, dtype=np.float32) + 0.5
        ys = np.arange(min_y, max_y + 1, dtype=np.float32) + 0.5
        gx, gy = np.meshgrid(xs, ys)

        w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) * inv_d
        w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) * inv_d
        w2 = 1.0 - w0 - w1

        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not inside.any():
            continue

        zb_sub = zbuf[min_y : max_y + 1, min_x : max_x + 1]
        z_vals = w0 * float(z0a[i]) + w1 * float(z1a[i]) + w2 * float(z2a[i])
        mask = inside & (z_vals > zb_sub)
        if not mask.any():
            continue

        zb_sub[mask] = z_vals[mask]
        mw0 = w0[mask]
        mw1 = w1[mask]
        mw2 = w2[mask]

        if has_tex:
            u = np.clip((mw0 * uv0[i, 0] + mw1 * uv1[i, 0] + mw2 * uv2[i, 0]) * tex_max_x, 0.0, tex_max_x)
            v = np.clip((mw0 * uv0[i, 1] + mw1 * uv1[i, 1] + mw2 * uv2[i, 1]) * tex_max_y, 0.0, tex_max_y)
            tx0 = u.astype(np.int64)
            ty0 = v.astype(np.int64)
            tx1 = np.minimum(tx0 + 1, tw - 1)
            ty1 = np.minimum(ty0 + 1, th - 1)
            fx = (u - tx0)[:, None]
            fy = (v - ty0)[:, None]
            c00 = tex_rgb[ty0, tx0]
            c10 = tex_rgb[ty0, tx1]
            c01 = tex_rgb[ty1, tx0]
            c11 = tex_rgb[ty1, tx1]
            albedo = (c00 * (1.0 - fx) + c10 * fx) * (1.0 - fy) + (c01 * (1.0 - fx) + c11 * fx) * fy
        elif has_vcol:
            albedo = mw0[:, None] * c0a[i] + mw1[:, None] * c1a[i] + mw2[:, None] * c2a[i]
        else:
            albedo = np.full((mw0.shape[0], 3), 0.72, dtype=np.float32)

        shade = (mw0 * s0 + mw1 * s1 + mw2 * s2)[:, None]
        rim = (mw0 * r0 + mw1 * r1 + mw2 * r2)[:, None]
        rgb = np.clip(albedo * shade + rim_rgb * (0.28 * rim), 0.0, 1.0)
        sub_c = canvas[min_y : max_y + 1, min_x : max_x + 1]
        sub_c[mask] = rgb

    img = Image.fromarray((np.clip(canvas, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    draw.rectangle([10, 10, 10 + max(58, len(label) * 7 + 16), 30], fill=(10, 17, 32))
    draw.text((18, 14), label, fill=(200, 224, 248), font=font)
    return img


def render_contact_sheet(glb_path: Path, out_jpg: Path, title: str | None = None) -> dict:
    pos_n, faces, vn, uv, tex_rgb, vcol, vert_count, tri_count = _load_glb(glb_path)
    panel_size = 420
    views = [("FRONT", 180.0, 8.0), ("HERO 3/4", 218.0, 12.0), ("RIGHT", 270.0, 8.0), ("BACK", 0.0, 10.0)]

    header_h = 40
    footer_h = 30
    sheet = Image.new("RGB", (panel_size * 4, panel_size + header_h + footer_h), (8, 13, 24))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    name_label = title or glb_path.stem
    header_text = f"{name_label}   |   {glb_path.name}   |   {vert_count:,} verts / {tri_count:,} tris"
    draw.text((16, 14), header_text, fill=(235, 243, 252), font=font)

    for i, (lbl, yaw, pitch) in enumerate(views):
        panel = _render_panel(pos_n, faces, vn, uv, tex_rgb, vcol, yaw, pitch, panel_size, lbl)
        sheet.paste(panel, (i * panel_size, header_h))
        if i > 0:
            draw.line([(i * panel_size, header_h), (i * panel_size, header_h + panel_size)], fill=(28, 44, 68), width=1)

    footer_text = "Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) - All Rights Reserved  |  Open_Asset Private Vault"
    draw.text((16, header_h + panel_size + 9), footer_text, fill=(148, 174, 206), font=font)

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, format="JPEG", quality=90, optimize=True)
    return {"vertices": vert_count, "triangles": tri_count, "bytes": glb_path.stat().st_size}


def main() -> int:
    ap = argparse.ArgumentParser(description="Render 4-angle smooth textured preview.jpg for a GLB asset.")
    ap.add_argument("glb", type=Path)
    ap.add_argument("out_jpg", type=Path)
    ap.add_argument("--title", default=None)
    args = ap.parse_args()
    stats = render_contact_sheet(args.glb, args.out_jpg, args.title)
    print(f"Rendered {args.out_jpg} ({args.out_jpg.stat().st_size // 1024} KB) | {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
