"""Proprietary 6-view orthographic HD texture projection onto SF3D GLB models.

Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) — All Rights Reserved.
NOT open source. Stored privately inside wb-in/Open_Asset.

Reuses raster/sample/source_mask/bbox/view from project_texture.py.
Automatically tests silhouette orientation for LEFT/RIGHT (and TOP/BOTTOM yaw)
so swapped profile labels can never paint a model backwards.

Usage:
  python project_multiview.py model_sf3d.glb views_dir/ out_hd.glb --tex-size 1024 --compare-out hd_compare.jpg
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import cv2
import numpy as np
import trimesh
from PIL import Image

from project_texture import _resize_max, bbox, raster, sample, source_mask, view


def _fit_candidate_pose(
    V: np.ndarray,
    F: np.ndarray,
    rgb: np.ndarray,
    mask: np.ndarray,
    yaw_deg: float,
    pitch_deg: float,
    sc: float = 0.5,
):
    H, W = mask.shape
    lo, hi = bbox(mask)
    h = max(1, int(H * sc))
    w = max(1, int(W * sc))
    ms = cv2.resize(mask.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0
    P = view(V, np.radians(yaw_deg), np.radians(pitch_deg))
    x0, x1 = P[:, 0].min(), P[:, 0].max()
    y0, y1 = P[:, 1].min(), P[:, 1].max()
    s = (hi - lo) / np.maximum([x1 - x0, y1 - y0], 1e-6)
    s_uni = float(min(s[0], s[1]))
    # Blend gentle aspect fit (max 15% stretch) so AI-drawn slight proportion shifts still align cleanly.
    s_adj = np.clip(s, s_uni * 0.88, s_uni * 1.12)
    px = np.c_[
        (P[:, 0] - (x0 + x1) * 0.5) * s_adj[0] + (lo[0] + hi[0]) * 0.5,
        ((y0 + y1) * 0.5 - P[:, 1]) * s_adj[1] + (lo[1] + hi[1]) * 0.5,
    ].astype(np.float32)

    q = px * [w / W, h / H]
    m_r = np.zeros((h, w), np.uint8)
    for tri in q[F].astype(np.int32):
        cv2.fillConvexPoly(m_r, tri, 1)
    m_r = m_r > 0
    iou = float((ms & m_r).sum() / max((ms | m_r).sum(), 1))
    asp_pen = 0.20 * abs(np.log(max(s[0], 1e-6) / max(s[1], 1e-6)))
    return iou - asp_pen, iou, np.radians(yaw_deg), np.radians(pitch_deg), P, px


def _align_front(V: np.ndarray, F: np.ndarray, rgb: np.ndarray, mask: np.ndarray) -> tuple[float, float, float]:
    coarse = sorted(
        (_fit_candidate_pose(V, F, rgb, mask, y, p, 0.35) for y in range(150, 211, 10) for p in (-12, 0, 12)),
        key=lambda t: -t[0],
    )
    best = max(
        (
            _fit_candidate_pose(V, F, rgb, mask, np.degrees(c[2]) + dy, np.degrees(c[3]) + dp, 0.5)
            for c in coarse[:3]
            for dy in (-6, -3, 0, 3, 6)
            for dp in (-6, 0, 6)
        ),
        key=lambda t: t[0],
    )
    return float(best[1]), float(np.degrees(best[2])), float(np.degrees(best[3]))


def _pick_best_pose(
    V: np.ndarray,
    F: np.ndarray,
    rgb: np.ndarray,
    mask: np.ndarray,
    candidates: list[tuple[float, float]],
):
    scored = []
    for y_deg, p_deg in candidates:
        sc_val, iou, y_rad, p_rad, P, px = _fit_candidate_pose(V, F, rgb, mask, y_deg, p_deg, 0.45)
        scored.append((sc_val, iou, y_rad, p_rad, P, px))
    best0 = max(scored, key=lambda t: t[0])
    # Tiny refinement around the winning orientation to compensate for AI sheet drift.
    by, bp = np.degrees(best0[2]), np.degrees(best0[3])
    refined = max(
        (_fit_candidate_pose(V, F, rgb, mask, by + dy, bp + dp, 0.55) for dy in (-8, -4, 0, 4, 8) for dp in (-6, 0, 6)),
        key=lambda t: t[0],
    )
    return refined


def _project_one_view(
    V: np.ndarray,
    N: np.ndarray,
    F: np.ndarray,
    uvp: np.ndarray,
    rgb: np.ndarray,
    mask: np.ndarray,
    yaw: float,
    pitch: float,
    P: np.ndarray,
    px: np.ndarray,
    tex_size: int,
    power: float = 2.2,
    use_flow: bool = True,
    base_tex: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    H, W = mask.shape
    px_use = px
    if use_flow and base_tex is not None:
        try:
            buf, m = raster(px, P[:, 2], F, uvp, H, W)
            render = sample(base_tex, buf)
            g = lambda im, mk: np.where(
                mk, cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) * 0.6 + 60, 255
            ).astype(np.uint8)
            flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(render, m), g(rgb, mask), None)
            mag = np.linalg.norm(flow, axis=2, keepdims=True)
            flow = cv2.GaussianBlur(flow * np.minimum(1.0, 0.035 * max(H, W) / (mag + 1e-6)), (0, 0), 6)
            px_use = px + sample(flow, px[None])[0]
        except Exception:
            px_use = px

    nz = view(N, yaw, pitch)[:, 2]
    attr = np.c_[px_use, P[:, 2], nz]
    A, used = raster(uvp, np.zeros(len(V)), F, attr, tex_size, tex_size)
    front_depth = raster(px, P[:, 2], F, P[:, 2:3], H, W)[0][..., 0]
    tol = 0.035 * float(np.ptp(V, axis=0).max())

    xy = A[..., :2]
    # Sample depth map at unwarped position when flow is active.
    flat_xy = xy if px_use is px else np.clip(xy, 0, [W - 1, H - 1])
    vis = (A[..., 3] > 0.15) & (A[..., 2] >= sample(front_depth, flat_xy) - tol)
    safe = cv2.erode(mask.astype(np.float32), np.ones((7, 7), np.uint8))
    ang_w = np.power(np.clip(A[..., 3], 0.0, 1.0), power)
    w = (ang_w * vis * used * sample(safe, xy)).astype(np.float32)
    col = sample(rgb, xy).astype(np.float32)
    return col, w


def process_multiview(
    glb_path: Path,
    views_dir: Path,
    out_glb: Path,
    tex_size: int = 1024,
    compare_out: Path | None = None,
    min_view_iou: float = 0.45,
) -> dict:
    scene = trimesh.load(str(glb_path), force="scene")
    mesh = next(g for g in scene.geometry.values() if isinstance(g, trimesh.Trimesh))
    V = np.asarray(mesh.vertices, np.float32)
    F = np.asarray(mesh.faces, np.int64)
    N = np.asarray(mesh.vertex_normals, np.float32)
    mat = mesh.visual.material
    tex_img = getattr(mat, "baseColorTexture", None)
    if tex_img is None:
        raise ValueError("multiview projection requires a UV-textured SF3D GLB")
    tex = np.array(tex_img.convert("RGB"), np.float32)
    if tex.shape[0] != tex_size or tex.shape[1] != tex_size:
        tex = cv2.resize(tex, (tex_size, tex_size), interpolation=cv2.INTER_CUBIC)
    uv = np.asarray(mesh.visual.uv, np.float32)
    uvp = np.c_[uv[:, 0] * (tex_size - 1), (1.0 - uv[:, 1]) * (tex_size - 1)].astype(np.float32)

    view_files = {
        k: views_dir / f"{k}.png"
        for k in ("front", "left", "right", "back", "top", "bottom")
        if (views_dir / f"{k}.png").exists()
    }
    if "front" not in view_files:
        raise FileNotFoundError(f"front.png missing in {views_dir}")

    front_rgb, front_mask = source_mask(str(view_files["front"]))
    front_iou, fyaw, fpitch = _align_front(V, F, front_rgb, front_mask)
    if front_iou < min_view_iou:
        return {"ok": False, "status": f"multiview SKIPPED (front IoU={front_iou:.2f})", "views": {}}

    # Build candidate orientations relative to aligned FRONT yaw so left/right labels can never invert!
    candidates_map = {
        "front": [(fyaw, fpitch)],
        "back": [(fyaw + 180.0, -fpitch)],
        "left": [(fyaw + 90.0, 0.0), (fyaw - 90.0, 0.0)],
        "right": [(fyaw - 90.0, 0.0), (fyaw + 90.0, 0.0)],
        "top": [(fyaw, 90.0), (fyaw + 180.0, 90.0), (fyaw + 90.0, 90.0), (fyaw - 90.0, 90.0)],
        "bottom": [(fyaw, -90.0), (fyaw + 180.0, -90.0), (fyaw + 90.0, -90.0), (fyaw - 90.0, -90.0)],
    }

    acc_col = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    acc_w = np.zeros((tex_size, tex_size), dtype=np.float32)
    max_w = np.zeros((tex_size, tex_size), dtype=np.float32)
    used_overall = np.zeros((tex_size, tex_size), dtype=bool)
    view_stats: dict[str, dict] = {}
    used_side_yaws: set[int] = set()

    for name in ("front", "back", "left", "right", "top", "bottom"):
        if name not in view_files:
            continue
        rgb, mask = source_mask(str(view_files[name]))
        cands = candidates_map[name]
        best = _pick_best_pose(V, F, rgb, mask, cands)
        _, iou, yaw, pitch, P, px = best
        yaw_deg = float(np.degrees(yaw) % 360.0)
        pitch_deg = float(np.degrees(pitch))
        # Prevent both left & right accidentally picking the exact same side yaw.
        if name in ("left", "right"):
            bucket = int(round(yaw_deg / 45.0)) % 8
            if bucket in used_side_yaws:
                alt = [c for c in cands if int(round((c[0] % 360.0) / 45.0)) % 8 not in used_side_yaws]
                if alt:
                    best = _pick_best_pose(V, F, rgb, mask, alt)
                    _, iou, yaw, pitch, P, px = best
                    yaw_deg = float(np.degrees(yaw) % 360.0)
                    pitch_deg = float(np.degrees(pitch))
                    bucket = int(round(yaw_deg / 45.0)) % 8
            used_side_yaws.add(bucket)

        v_min_iou = min_view_iou if name in ("front", "back", "left", "right") else 0.42
        if iou < v_min_iou:
            view_stats[name] = {"used": False, "iou": round(iou, 2), "yaw": round(yaw_deg, 1), "pitch": round(pitch_deg, 1)}
            continue

        # Weight front/back slightly higher, top/bottom gentle so crisp side scales win cleanly.
        power = 2.4 if name in ("top", "bottom") else 2.0
        col, w = _project_one_view(
            V, N, F, uvp, rgb, mask, yaw, pitch, P, px, tex_size, power=power, use_flow=(name == "front"), base_tex=tex
        )
        # Mild priority factor so front & back crisp details slightly dominate seams.
        prio = 1.15 if name in ("front", "back") else (0.90 if name in ("top", "bottom") else 1.0)
        w = w * prio
        acc_col += col * w[..., None]
        acc_w += w
        max_w = np.maximum(max_w, w)
        used_overall |= w > 0.05
        view_stats[name] = {"used": True, "iou": round(iou, 2), "yaw": round(yaw_deg, 1), "pitch": round(pitch_deg, 1)}

    accepted = [k for k, v in view_stats.items() if v["used"]]
    if not accepted:
        return {"ok": False, "status": "multiview SKIPPED (no views matched)", "views": view_stats}

    blended = np.where(acc_w[..., None] > 1e-4, acc_col / np.maximum(acc_w[..., None], 1e-4), tex)
    # Soft coverage blend over raw SF3D base so occluded armpits/gaps stay smoothly textured.
    cov = np.clip(max_w / 0.35, 0.0, 1.0)
    cov = cv2.GaussianBlur(cov, (0, 0), 1.2)
    # Match base SF3D tint gently toward multi-view palette on uncovered crevices.
    good = cov > 0.75
    base2 = tex.copy()
    if good.sum() > 500:
        for c in range(3):
            x, y = tex[..., c][good], blended[..., c][good]
            gain = float(np.clip(y.std() / (x.std() + 1e-6), 0.75, 1.25))
            off = float(np.clip(y.mean() - gain * x.mean(), -55, 55))
            base2[..., c] = tex[..., c] * gain + off
    final_rgb = np.clip(base2 * (1.0 - cov[..., None]) + blended * cov[..., None], 0, 255).astype(np.uint8)

    # Inpaint narrow UV gutter margins to prevent dark seams at grazing mip levels.
    _, uv_used = raster(uvp, np.zeros(len(V)), F, np.ones((len(V), 1), np.float32), tex_size, tex_size)
    gut = (~uv_used) & (cv2.dilate(uv_used.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
    final_rgb = cv2.inpaint(final_rgb, gut.astype(np.uint8), 3, cv2.INPAINT_TELEA)

    mat.baseColorTexture = Image.fromarray(final_rgb)
    mat.baseColorTexture.format = "PNG"
    for attr_name in ("normalTexture", "metallicRoughnessTexture", "emissiveTexture", "occlusionTexture"):
        im = getattr(mat, attr_name, None)
        if im is not None and max(im.size) > tex_size:
            setattr(mat, attr_name, _resize_max(im, tex_size))

    out_glb.parent.mkdir(parents=True, exist_ok=True)
    scene.export(str(out_glb))

    if compare_out is not None:
        H, W = 384, 384
        def shot(colors: np.ndarray, yaw_d: float, pitch_d: float) -> np.ndarray:
            Q = view(V, np.radians(yaw_d), np.radians(pitch_d))
            span = max(float(np.ptp(Q[:, 1])), 1e-6)
            sc_f = (H * 0.86) / span
            q = np.c_[Q[:, 0], -Q[:, 1]] * sc_f
            q += np.array([W * 0.5, H * 0.5]) - (q.min(0) + q.max(0)) * 0.5
            b, mm = raster(q, Q[:, 2], F, uvp, H, W)
            return np.where(mm[..., None], sample(colors, b), 255).astype(np.uint8)

        nw = final_rgb.astype(np.float32)
        src_thumb = cv2.resize(front_rgb.astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA)
        panels = [
            src_thumb,
            shot(tex, fyaw, fpitch),
            shot(nw, fyaw, fpitch),
            shot(nw, fyaw + 90.0, 0.0),
            shot(nw, fyaw - 90.0, 0.0),
            shot(nw, fyaw + 180.0, -fpitch),
        ]
        row_img = Image.fromarray(np.hstack(panels))
        compare_out.parent.mkdir(parents=True, exist_ok=True)
        row_img.save(str(compare_out), quality=90)

    summary = ", ".join(f"{k}={v['iou']:.2f}" for k, v in view_stats.items() if v["used"])
    status = f"multiview {len(accepted)}/{len(view_stats)} OK ({summary})"
    return {"ok": True, "status": status, "views": view_stats, "acceptedViews": accepted, "texSize": tex_size}


def main() -> int:
    ap = argparse.ArgumentParser(description="Multi-view orthographic HD texture projection onto SF3D GLB.")
    ap.add_argument("glb", type=Path)
    ap.add_argument("views_dir", type=Path)
    ap.add_argument("out_glb", type=Path)
    ap.add_argument("--tex-size", type=int, default=1024, choices=[512, 1024, 2048])
    ap.add_argument("--compare-out", type=Path, default=None)
    args = ap.parse_args()
    res = process_multiview(args.glb, args.views_dir, args.out_glb, tex_size=args.tex_size, compare_out=args.compare_out)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
