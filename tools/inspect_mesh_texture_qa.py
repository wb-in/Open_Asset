#!/usr/bin/env python3
"""Fast CPU Mesh, UV, Topology & Texture QA using trimesh and xatlas.
Usage:
  /tmp/tools/blender/4.2/python/bin/python3.11 tools/inspect_mesh_texture_qa.py \
    --glb path/to/model.glb --out path/to/report.json [--test-xatlas]
"""
import argparse, json, os, struct
import numpy as np
import trimesh
import xatlas
from PIL import Image, ImageDraw

def glb_info(path):
    with open(path, "rb") as f:
        data = f.read()
    clen, _ = struct.unpack_from("<II", data, 12)
    j = json.loads(data[20:20 + clen].decode("utf-8"))
    mats = j.get("materials", [])
    skins = j.get("skins", [])
    anims = [a.get("name", "") for a in j.get("animations", [])]
    return {
        "embedded_images": len(j.get("images", [])),
        "materials": len(mats),
        "material_features": [
            {
                "name": m.get("name", ""),
                "base_color_tex": "baseColorTexture" in m.get("pbrMetallicRoughness", {}),
                "mr_tex": "metallicRoughnessTexture" in m.get("pbrMetallicRoughness", {}),
                "normal_tex": "normalTexture" in m,
                "ao_tex": "occlusionTexture" in m,
                "emissive_tex": "emissiveTexture" in m,
            }
            for m in mats
        ],
        "skins": len(skins),
        "joint_count": len(skins[0].get("joints", [])) if skins else 0,
        "animation_count": len(anims),
        "animations": anims[:25],
    }

def uv_stats(uvs, faces, res=256):
    if uvs is None or len(uvs) == 0 or len(faces) == 0:
        return 0.0, 0.0, False
    u, v = uvs[:, 0], uvs[:, 1]
    oob = bool(u.min() < -0.01 or u.max() > 1.01 or v.min() < -0.01 or v.max() > 1.01)
    img = Image.new("L", (res, res), 0)
    draw = ImageDraw.Draw(img)
    pts = np.stack([np.clip(u, 0, 1) * (res - 1), (1.0 - np.clip(v, 0, 1)) * (res - 1)], axis=1)
    area_sum = 0.0
    for tri in faces:
        p0, p1, p2 = pts[tri[0]], pts[tri[1]], pts[tri[2]]
        area_sum += 0.5 * abs((p1[0]-p0[0])*(p2[1]-p0[1]) - (p2[0]-p0[0])*(p1[1]-p0[1]))
        draw.polygon([tuple(p0), tuple(p1), tuple(p2)], fill=255)
    occ = float(np.count_nonzero(np.array(img))) / float(res * res)
    tot = area_sum / float(res * res)
    return round(occ * 100.0, 2), round(tot * 100.0, 2), oob

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-xatlas", action="store_true")
    args = ap.parse_args()

    scene = trimesh.load(args.glb, force="scene")
    geoms = list(scene.geometry.values())
    mesh = trimesh.util.concatenate(geoms) if len(geoms) > 1 else geoms[0]
    verts = np.asarray(mesh.vertices, dtype=np.float32)
    faces = np.asarray(mesh.faces, dtype=np.uint32)
    uvs = getattr(mesh.visual, "uv", None)

    # Edge manifoldness count via numpy (pure CPU, instant)
    edges = np.sort(np.vstack([faces[:, [0,1]], faces[:, [1,2]], faces[:, [2,0]]]), axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    boundary_edges = int(np.sum(counts == 1))
    non_manifold_edges = int(np.sum(counts > 2))

    # UV check
    uv_occ, uv_sum, uv_oob = uv_stats(uvs, faces)
    xatlas_stats = None
    if args.test_xatlas and len(faces) <= 30000:
        atlas = xatlas.Atlas()
        atlas.add_mesh(verts, faces)
        atlas.generate()
        _, idx, x_uvs = atlas[0]
        x_occ, x_sum, x_oob = uv_stats(x_uvs, idx)
        xatlas_stats = {
            "faces": int(len(idx)),
            "uv_verts": int(len(x_uvs)),
            "uv_occupancy_pct": x_occ,
            "uv_area_sum_pct": x_sum,
            "estimated_overlap_pct": round(max(0.0, x_sum - x_occ), 2),
            "out_of_bounds": x_oob,
        }

    # Pedestal/base heuristic (Y-up in trimesh GLTF!)
    mn, mx = verts.min(axis=0), verts.max(axis=0)
    sz = np.maximum(mx - mn, 1e-4)
    y_bot = verts[verts[:, 1] <= mn[1] + 0.04 * sz[1]]
    y_mid = verts[(verts[:, 1] >= mn[1] + 0.15 * sz[1]) & (verts[:, 1] <= mn[1] + 0.35 * sz[1])]
    bot_span = float(np.ptp(y_bot[:, 0])) if len(y_bot) else 0.0
    mid_span = float(np.ptp(y_mid[:, 0])) if len(y_mid) else 1e-4
    likely_pedestal = bool(bot_span > mid_span * 1.12 and len(y_bot) > len(verts) * 0.03)

    tex_sizes = []
    for g in geoms:
        mat = getattr(g.visual, "material", None)
        if mat is not None:
            for attr in ("baseColorTexture", "metallicRoughnessTexture", "normalTexture", "occlusionTexture", "emissiveTexture", "image"):
                im = getattr(mat, attr, None)
                if im is not None and hasattr(im, "size"):
                    tex_sizes.append({attr: list(im.size)})

    report = {
        "file": os.path.basename(args.glb),
        "file_mb": round(os.path.getsize(args.glb) / (1024 * 1024), 2),
        "vertices": int(len(verts)),
        "faces": int(len(faces)),
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "boundary_edges": boundary_edges,
        "non_manifold_edges": non_manifold_edges,
        "likely_pedestal_base": likely_pedestal,
        "bounds_size": [round(float(x), 4) for x in sz],
        "existing_uv": {
            "has_uv": uvs is not None and len(uvs) > 0,
            "uv_occupancy_pct": uv_occ,
            "uv_area_sum_pct": uv_sum,
            "estimated_overlap_pct": round(max(0.0, uv_sum - uv_occ), 2),
            "out_of_bounds": uv_oob,
        },
        "xatlas_reunwrap_test": xatlas_stats,
        "textures": tex_sizes[:8],
        "gltf_info": glb_info(args.glb),
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(report, f, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    xa = f"{xatlas_stats['uv_occupancy_pct']}% (ov={xatlas_stats['estimated_overlap_pct']}%)" if xatlas_stats else "skip"
    print(f"TEX_QA {report['file']:32s} tris={report['faces']:6d} nonMan={non_manifold_edges:3d} bnd={boundary_edges:4d} ped={str(likely_pedestal):5s} uv={uv_occ:5.1f}% (ov={report['existing_uv']['estimated_overlap_pct']:4.1f}%) -> xatlas={xa}", flush=True)

if __name__ == "__main__":
    main()
