"""Proprietary 4x2 orthographic turnaround sheet detector & splitter.

Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) — All Rights Reserved.
NOT open source. Stored privately inside wb-in/Open_Asset.

Expected 4x2 grid layout (matches docs/turnaround_demo.png):
  Row 1: FRONT | LEFT PROFILE | RIGHT PROFILE | BACK
  Row 2: TOP (DORSAL) | BOTTOM (VENTRAL) | (3/4 ref, ignored) | (callouts, ignored)

Usage:
  python split_turnaround.py input_sheet.png out_views_dir/ --debug-out views_split.jpg
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SLOT_NAMES = [
    (0, 0, "front"),
    (0, 1, "left"),
    (0, 2, "right"),
    (0, 3, "back"),
    (1, 0, "top"),
    (1, 1, "bottom"),
]


def _foreground_mask(rgb: np.ndarray, bg_rgb: np.ndarray) -> np.ndarray:
    """Detect subject pixels against a uniform white/light-grey studio background."""
    diff = np.abs(rgb.astype(np.int16) - bg_rgb.astype(np.int16)).max(axis=2)
    sat = np.ptp(rgb.astype(np.int16), axis=2)
    # Remove light studio gray grid lines & soft neutral floor shadows.
    is_bg = (diff < 20) | ((sat < 14) & (rgb.mean(axis=2) > 195))
    return (~is_bg).astype(np.uint8)


def _find_best_split(proj: np.ndarray, lo_frac: float, hi_frac: float) -> int:
    """Find the quietest valley (whitespace divider) inside [lo_frac, hi_frac]."""
    n = len(proj)
    lo = max(1, int(n * lo_frac))
    hi = min(n - 1, int(n * hi_frac))
    if hi <= lo:
        return n // 2
    smooth = cv2.GaussianBlur(proj.astype(np.float32).reshape(-1, 1), (1, 15), 0).ravel()
    return lo + int(np.argmin(smooth[lo:hi]))


def _clean_cell_subject(cell_rgb: np.ndarray, bg_rgb: np.ndarray, out_size: int = 768) -> tuple[Image.Image | None, float]:
    """Isolate the main subject in one turnaround cell, stripping text captions & divider lines."""
    ch, cw = cell_rgb.shape[:2]
    # Trim thin outer cell border (removes printed grid divider lines).
    px = max(4, int(cw * 0.025))
    py = max(4, int(ch * 0.025))
    # Also trim the bottom caption strip (~13%) where labels like "FRONT VIEW" live.
    py_bot = max(py, int(ch * 0.14))
    inner = cell_rgb[py : ch - py_bot, px : cw - px]
    ih, iw = inner.shape[:2]
    if ih < 40 or iw < 40:
        return None, 0.0

    fg = _foreground_mask(inner, bg_rgb)
    # Drop ultra-thin horizontal/vertical ruler lines (width/height > 60% of cell & < 4px thick).
    num, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    keep = np.zeros_like(fg)
    if num < 2:
        return None, 0.0

    areas = stats[1:, cv2.CC_STAT_AREA]
    max_area = int(areas.max())
    if max_area < int(ih * iw * 0.015):
        return None, 0.0

    # Keep main subject + any sizable attached parts (e.g. detached wingtip/horn) near the center,
    # rejecting tiny caption glyphs, grid corners, and ultra-thin lines.
    for cid in range(1, num):
        x, y, w, h, area = stats[cid]
        if w > iw * 0.72 and h < 6:
            continue
        if h > ih * 0.72 and w < 6:
            continue
        if area < max(120, int(max_area * 0.04)):
            continue
        # Reject isolated text blobs hugging the very bottom strip.
        if y > ih * 0.86 and h < ih * 0.10:
            continue
        keep[labels == cid] = 1

    if keep.sum() < int(ih * iw * 0.02):
        return None, 0.0

    # Soft morphological close to preserve thin claws/horns/spikes.
    ys, xs = np.nonzero(keep)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    crop_rgb = inner[y0 : y1 + 1, x0 : x1 + 1].copy()
    crop_mask = keep[y0 : y1 + 1, x0 : x1 + 1]

    # Composite onto clean pure white #FFFFFF background (preserves crisp anti-aliased edge via tiny feather).
    soft = cv2.GaussianBlur(crop_mask.astype(np.float32), (3, 3), 0.7)
    soft = np.clip((soft - 0.15) / 0.70, 0.0, 1.0)[..., None]
    comp = (crop_rgb.astype(np.float32) * soft + 255.0 * (1.0 - soft)).astype(np.uint8)

    # Center inside a padded square canvas for consistent SF3D & projection framing.
    sh, sw = comp.shape[:2]
    side = int(max(sh, sw) * 1.16)
    canvas = np.full((side, side, 3), 255, dtype=np.uint8)
    ox = (side - sw) // 2
    oy = (side - sh) // 2
    canvas[oy : oy + sh, ox : ox + sw] = comp
    out_img = Image.fromarray(canvas, mode="RGB").resize((out_size, out_size), Image.LANCZOS)
    fill_ratio = float(keep.sum()) / float(ih * iw)
    return out_img, fill_ratio


def detect_and_split(
    sheet_path: Path,
    out_dir: Path,
    out_size: int = 768,
    debug_out: Path | None = None,
) -> dict:
    img = Image.open(sheet_path).convert("RGB")
    rgb = np.array(img)
    H, W = rgb.shape[:2]

    # Turnaround sheets are wide landscape (typically ~16:9 / 4x2 grid).
    if W < H * 1.45 or W < 700 or H < 400:
        return {"isSheet": False, "reason": f"aspect {W}x{H} is not a wide 4x2 turnaround sheet", "views": {}}

    border = np.concatenate([rgb[:8, :].reshape(-1, 3), rgb[-8:, :].reshape(-1, 3), rgb[:, :8].reshape(-1, 3), rgb[:, -8:].reshape(-1, 3)], axis=0)
    bg_rgb = np.median(border, axis=0)
    # Require a bright/neutral studio background (rejects dark photos or mirror rooms).
    if float(bg_rgb.mean()) < 185 or float(np.ptp(bg_rgb)) > 35:
        return {"isSheet": False, "reason": f"background {bg_rgb.tolist()} is not clean studio light/white", "views": {}}

    fg_full = _foreground_mask(rgb, bg_rgb)
    row_proj = fg_full.mean(axis=1)
    y_split = _find_best_split(row_proj, 0.44, 0.56)

    # Find vertical splits independently across the top row (cleanest 4-column layout), falling back to quarters.
    top_col_proj = fg_full[:y_split, :].mean(axis=0)
    x1 = _find_best_split(top_col_proj, 0.21, 0.29)
    x2 = _find_best_split(top_col_proj, 0.46, 0.54)
    x3 = _find_best_split(top_col_proj, 0.71, 0.79)
    xs_grid = [0, x1, x2, x3, W]
    ys_grid = [0, y_split, H]

    # First pass in memory so we never pollute out_dir if this isn't a real turnaround sheet.
    extracted: dict[str, Image.Image] = {}
    fills: dict[str, float] = {}
    for r_idx, c_idx, name in SLOT_NAMES:
        cell = rgb[ys_grid[r_idx] : ys_grid[r_idx + 1], xs_grid[c_idx] : xs_grid[c_idx + 1]]
        sub, fill = _clean_cell_subject(cell, bg_rgb, out_size=out_size)
        if sub is not None:
            extracted[name] = sub
            fills[name] = round(fill, 3)

    # Must have all 4 primary horizontal views (front, left, right, back) to qualify as a turnaround sheet.
    required = {"front", "left", "right", "back"}
    if not required.issubset(extracted.keys()):
        return {
            "isSheet": False,
            "reason": f"missing primary views: {sorted(required - set(extracted.keys()))}",
            "views": {},
        }

    out_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: dict[str, str] = {}
    for name, im in extracted.items():
        p = out_dir / f"{name}.png"
        im.save(p, format="PNG")
        saved_paths[name] = str(p)

    if debug_out is not None:
        order = ["front", "left", "right", "back", "top", "bottom"]
        tile = 260
        cols = 3
        rows_n = 2
        sheet_vis = Image.new("RGB", (tile * cols, tile * rows_n + 34), (10, 16, 28))
        draw = ImageDraw.Draw(sheet_vis)
        font = ImageFont.load_default()
        draw.text((12, 10), f"Turnaround split ({len(extracted)} views) | grid y={y_split} x={[x1, x2, x3]}", fill=(225, 240, 255), font=font)
        for i, name in enumerate(order):
            tx = (i % cols) * tile
            ty = 34 + (i // cols) * tile
            if name in extracted:
                thumb = extracted[name].resize((tile - 8, tile - 8), Image.LANCZOS)
                sheet_vis.paste(thumb, (tx + 4, ty + 4))
            lbl = f"{name.upper()} ({fills.get(name, 0):.2f})" if name in extracted else f"{name.upper()} (missing)"
            draw.rectangle([tx + 8, ty + 8, tx + 8 + len(lbl) * 7 + 10, ty + 26], fill=(10, 17, 32))
            draw.text((tx + 13, ty + 12), lbl, fill=(190, 224, 255), font=font)
        debug_out.parent.mkdir(parents=True, exist_ok=True)
        sheet_vis.save(debug_out, quality=90)

    return {
        "isSheet": True,
        "sheetSize": [W, H],
        "splitY": y_split,
        "splitX": [x1, x2, x3],
        "views": saved_paths,
        "fillRatios": fills,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Split a 4x2 orthographic turnaround sheet into clean single views.")
    ap.add_argument("sheet", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--size", type=int, default=768)
    ap.add_argument("--debug-out", type=Path, default=None)
    args = ap.parse_args()
    res = detect_and_split(args.sheet, args.out_dir, out_size=args.size, debug_out=args.debug_out)
    print(json.dumps(res, indent=2))
    return 0 if res["isSheet"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
