"""Proprietary headless 4-angle 3D GLB preview renderer.

Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) — All Rights Reserved.
NOT open source. Unauthorized copying, reuse, or redistribution prohibited.

Pure NumPy + Pillow painter's-order orthographic rasterizer — runs reliably on
any headless Linux CPU runner without OpenGL/OSMesa/X11.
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

    if uv is not None and tex_rgb is not None:
        h, w = tex_rgb.shape[:2]
        uv_c = (uv[faces[:, 0]] + uv[faces[:, 1]] + uv[faces[:, 2]]) / 3.0
        xs = np.clip((uv_c[:, 0] * w).astype(np.int64), 0, w - 1)
        ys = np.clip((uv_c[:, 1] * h).astype(np.int64), 0, h - 1)
        face_rgb = tex_rgb[ys, xs]
    elif vcol is not None:
        face_rgb = (vcol[faces[:, 0]] + vcol[faces[:, 1]] + vcol[faces[:, 2]]) / 3.0
    else:
        face_rgb = np.full((len(faces), 3), 0.72, dtype=np.float32)

    bmin = pos.min(axis=0)
    bmax = pos.max(axis=0)
    center = (bmin + bmax) * 0.5
    extent = float(np.linalg.norm(bmax - bmin)) or 1.0
    pos_n = (pos - center) / (extent * 0.5)
    return pos_n, faces, face_rgb, len(pos), len(faces)


def _render_panel(
    pos_n: np.ndarray,
    faces: np.ndarray,
    face_rgb: np.ndarray,
    yaw_deg: float,
    pitch_deg: float,
    size: int,
    label: str,
) -> Image.Image:
    ys = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None]
    top = np.array([15, 23, 39], dtype=np.float32)
    bot = np.array([7, 11, 20], dtype=np.float32)
    bg = np.clip(top * (1.0 - ys[:, :, None]) + bot * ys[:, :, None], 0, 255).astype(np.uint8)
    bg = np.broadcast_to(bg, (size, size, 3)).copy()
    img = Image.fromarray(bg, mode="RGB")
    draw = ImageDraw.Draw(img)

    yr = math.radians(yaw_deg)
    pr = math.radians(pitch_deg)
    cy, sy = math.cos(yr), math.sin(yr)
    cp, sp = math.cos(pr), math.sin(pr)

    x1 = pos_n[:, 0] * cy + pos_n[:, 2] * sy
    z1 = -pos_n[:, 0] * sy + pos_n[:, 2] * cy
    y1 = pos_n[:, 1]
    y2 = y1 * cp - z1 * sp
    z2 = y1 * sp + z1 * cp
    v_rot = np.stack((x1, y2, z2), axis=1)

    max_xy = max(float(np.abs(v_rot[:, 0]).max()), float(np.abs(v_rot[:, 1]).max()), 1e-4)
    scale = (size * 0.42) / max_xy
    sx = size * 0.5 + v_rot[:, 0] * scale
    sy_px = size * 0.52 - v_rot[:, 1] * scale

    bot_y = int(min(size - 16, float(sy_px.max()) - 2))
    draw.ellipse([size * 0.24, bot_y - 10, size * 0.76, bot_y + 10], fill=(4, 7, 14))

    f0 = v_rot[faces[:, 0]]
    f1 = v_rot[faces[:, 1]]
    f2 = v_rot[faces[:, 2]]
    fn = np.cross(f1 - f0, f2 - f0)
    norms = np.linalg.norm(fn, axis=1, keepdims=True)
    fn = fn / np.maximum(norms, 1e-8)
    fn = np.where(fn[:, 2:3] < 0.0, -fn, fn)

    key_dir = np.array([0.48, 0.58, 0.66], dtype=np.float32)
    key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([-0.65, 0.22, 0.35], dtype=np.float32)
    fill_dir /= np.linalg.norm(fill_dir)

    diff_key = np.clip((fn * key_dir).sum(axis=1), 0.0, 1.0)
    diff_fill = np.clip((fn * fill_dir).sum(axis=1), 0.0, 1.0)
    rim = np.power(np.clip(1.0 - np.abs(fn[:, 2]), 0.0, 1.0), 2.5)
    shade = (0.40 + 0.64 * diff_key + 0.20 * diff_fill)[:, None]
    rim_col = np.array([0.14, 0.42, 0.60], dtype=np.float32) * (0.28 * rim[:, None])
    shaded = np.clip(face_rgb * shade + rim_col, 0.0, 1.0)
    cols_u8 = (shaded * 255.0 + 0.5).astype(np.uint8)

    z_avg = (f0[:, 2] + f1[:, 2] + f2[:, 2]) / 3.0
    order = np.argsort(z_avg)

    p0x, p0y = sx[faces[:, 0]], sy_px[faces[:, 0]]
    p1x, p1y = sx[faces[:, 1]], sy_px[faces[:, 1]]
    p2x, p2y = sx[faces[:, 2]], sy_px[faces[:, 2]]

    for fi in order.tolist():
        c = (int(cols_u8[fi, 0]), int(cols_u8[fi, 1]), int(cols_u8[fi, 2]))
        draw.polygon(
            [(float(p0x[fi]), float(p0y[fi])), (float(p1x[fi]), float(p1y[fi])), (float(p2x[fi]), float(p2y[fi]))],
            fill=c,
        )

    font = ImageFont.load_default()
    draw.rectangle([10, 10, 10 + max(58, len(label) * 7 + 16), 30], fill=(10, 17, 32))
    draw.text((18, 14), label, fill=(200, 224, 248), font=font)
    return img


def render_contact_sheet(glb_path: Path, out_jpg: Path, title: str | None = None) -> dict:
    pos_n, faces, face_rgb, vert_count, tri_count = _load_glb(glb_path)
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
        panel = _render_panel(pos_n, faces, face_rgb, yaw, pitch, panel_size, lbl)
        sheet.paste(panel, (i * panel_size, header_h))
        if i > 0:
            draw.line([(i * panel_size, header_h), (i * panel_size, header_h + panel_size)], fill=(28, 44, 68), width=1)

    footer_text = "Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) - All Rights Reserved  |  Open_Asset Private Vault"
    draw.text((16, header_h + panel_size + 9), footer_text, fill=(148, 174, 206), font=font)

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, format="JPEG", quality=90, optimize=True)
    return {"vertices": vert_count, "triangles": tri_count, "bytes": glb_path.stat().st_size}


def main() -> int:
    ap = argparse.ArgumentParser(description="Render 4-angle preview.jpg for a GLB asset.")
    ap.add_argument("glb", type=Path)
    ap.add_argument("out_jpg", type=Path)
    ap.add_argument("--title", default=None)
    args = ap.parse_args()
    stats = render_contact_sheet(args.glb, args.out_jpg, args.title)
    print(f"Rendered {args.out_jpg} ({args.out_jpg.stat().st_size // 1024} KB) | {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
