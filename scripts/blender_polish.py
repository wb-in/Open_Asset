"""Proprietary headless Blender auto-polish pipeline for SF3D / HD GLB assets.

Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) — All Rights Reserved.
NOT open source. Stored privately inside wb-in/Open_Asset.

Usage:
  blender --background --python blender_polish.py -- input.glb output_game.glb --max-tris 15000 --json-out report.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

POLISH_VERSION = 2


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    ap = argparse.ArgumentParser()
    ap.add_argument("input_glb", type=Path)
    ap.add_argument("output_glb", type=Path)
    ap.add_argument("--max-tris", type=int, default=15000)
    ap.add_argument("--min-island-ratio", type=float, default=0.002)
    ap.add_argument("--max-drop-ratio", type=float, default=0.05)
    ap.add_argument("--json-out", type=Path, default=None)
    return ap.parse_args(argv)


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _select_only(obj) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def _count_tris(mesh) -> int:
    return sum(max(1, len(p.vertices) - 2) for p in mesh.polygons)


def _remove_tiny_3d_shells(
    bm: bmesh.types.BMesh,
    min_ratio: float,
    max_drop_ratio: float,
) -> tuple[int, int, int]:
    """Remove ONLY genuinely disconnected floating 3D dust shells.

    SF3D / xatlas meshes split surfaces into thousands of tiny UV islands.
    Connecting faces by quantized 3D vertex position (NOT mesh edge/UV index)
    prevents UV seams from ever being misclassified as floating dust.

    Returns: (shells_before, removed_shells, removed_faces)
    """
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.verts.index_update()
    bm.faces.index_update()
    total = len(bm.faces)
    if total < 200:
        return (1 if total > 0 else 0), 0, 0

    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    dx = max(xs) - min(xs)
    dy = max(ys) - min(ys)
    dz = max(zs) - min(zs)
    diag = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    eps = max(1e-6, diag * 1e-4)
    inv_eps = 1.0 / eps

    # Map every vertex to its quantized 3D position key so UV-split duplicates join cleanly.
    vert_key = [
        (int(round(v.co.x * inv_eps)), int(round(v.co.y * inv_eps)), int(round(v.co.z * inv_eps)))
        for v in bm.verts
    ]

    faces_by_pos: dict[tuple[int, int, int], list[bmesh.types.BMFace]] = {}
    for face in bm.faces:
        seen_keys = set()
        for v in face.verts:
            k = vert_key[v.index]
            if k not in seen_keys:
                seen_keys.add(k)
                faces_by_pos.setdefault(k, []).append(face)

    visited = set()
    components: list[list[bmesh.types.BMFace]] = []
    for face in bm.faces:
        if face.index in visited:
            continue
        comp: list[bmesh.types.BMFace] = []
        q = deque([face])
        visited.add(face.index)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for v in cur.verts:
                for nb in faces_by_pos.get(vert_key[v.index], ()):
                    if nb.index not in visited:
                        visited.add(nb.index)
                        q.append(nb)
        components.append(comp)

    shells_before = len(components)
    if shells_before <= 1 or min_ratio <= 0 or max_drop_ratio <= 0:
        return shells_before, 0, 0

    largest = max(len(c) for c in components)
    cutoff = max(4, int(total * min_ratio))
    drop_budget = int(total * max_drop_ratio)

    # Sort smallest first so we respect the safety drop budget cleanly.
    candidates = sorted(
        (c for c in components if len(c) < cutoff and len(c) < largest),
        key=len,
    )
    to_delete: list[bmesh.types.BMFace] = []
    removed_shells = 0
    for comp in candidates:
        if len(to_delete) + len(comp) > drop_budget:
            break
        to_delete.extend(comp)
        removed_shells += 1

    if to_delete:
        bmesh.ops.delete(bm, geom=to_delete, context="FACES")
    return shells_before, removed_shells, len(to_delete)


def _ground_and_center(obj) -> tuple[list[float], list[float]]:
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    mesh = eval_obj.to_mesh()
    if len(mesh.vertices) == 0:
        eval_obj.to_mesh_clear()
        return [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    world_pts = [obj.matrix_world @ v.co for v in mesh.vertices]
    eval_obj.to_mesh_clear()
    xs = [p.x for p in world_pts]
    ys = [p.y for p in world_pts]
    zs = [p.z for p in world_pts]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    min_z = min(zs)
    # In Blender Z-up, moving Z by -min_z seats the model flush on glTF floor Y = 0.0.
    obj.location += Vector((-cx, -cy, -min_z))
    _select_only(obj)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    bpy.context.view_layer.update()
    bmin = [round(min(xs) - cx, 4), round(min(ys) - cy, 4), 0.0]
    bmax = [round(max(xs) - cx, 4), round(max(ys) - cy, 4), round(max(zs) - min_z, 4)]
    return bmin, bmax


def _polish_materials(obj) -> None:
    for slot in obj.material_slots:
        mat = slot.material
        if not mat:
            continue
        mat.use_backface_culling = False
        if mat.use_nodes and mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    if "Metallic" in node.inputs and not node.inputs["Metallic"].is_linked:
                        node.inputs["Metallic"].default_value = min(
                            0.25, max(0.0, node.inputs["Metallic"].default_value)
                        )
                    if "Roughness" in node.inputs and not node.inputs["Roughness"].is_linked:
                        node.inputs["Roughness"].default_value = max(
                            0.45, min(0.95, node.inputs["Roughness"].default_value)
                        )


def main() -> int:
    args = _parse_args()
    if not args.input_glb.exists():
        raise FileNotFoundError(f"Missing input GLB: {args.input_glb}")

    _clear_scene()
    bpy.ops.import_scene.gltf(filepath=str(args.input_glb))

    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("No mesh objects found in GLB")

    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    verts_before = len(obj.data.vertices)
    tris_before = _count_tris(obj.data)

    # 1. Remove ONLY true floating 3D dust shells (safe across UV seams, capped at max_drop_ratio).
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    shells_before, removed_islands, dropped_tris = _remove_tiny_3d_shells(
        bm, args.min_island_ratio, args.max_drop_ratio
    )
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

    # 2. UV-safe Decimation: delimit={'UV'} prevents collapsing across UV islands!
    tris_cur = _count_tris(obj.data)
    decimated = False
    if args.max_tris > 0 and tris_cur > args.max_tris:
        ratio = max(0.10, min(0.98, args.max_tris / float(tris_cur)))
        mod = obj.modifiers.new(name="MobileDecimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        if hasattr(mod, "delimit"):
            mod.delimit = {"UV"}
        _select_only(obj)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        decimated = True

    # 3. Clean smooth shading (clear stale imported split normals after decimation if present).
    if decimated and getattr(obj.data, "has_custom_normals", False):
        try:
            _select_only(obj)
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception:
            pass
    if len(obj.data.polygons) > 0:
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    obj.data.update()

    # 4. Center X/Y and seat lowest point flush at floor (glTF Y = 0.0).
    bmin, bmax = _ground_and_center(obj)

    # 5. Clean material flags & export standard game-ready GLB 2.0.
    _polish_materials(obj)
    args.output_glb.parent.mkdir(parents=True, exist_ok=True)
    _select_only(obj)

    op_props = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    export_kwargs = {
        "filepath": str(args.output_glb),
        "export_format": "GLB",
        "use_selection": True,
        "export_apply": True,
        "export_texcoords": True,
        "export_normals": True,
        "export_materials": "EXPORT",
        "export_yup": True,
    }
    if "export_image_format" in op_props:
        export_kwargs["export_image_format"] = "AUTO"
    bpy.ops.export_scene.gltf(**export_kwargs)

    report = {
        "polishVersion": POLISH_VERSION,
        "blenderVersion": bpy.app.version_string,
        "vertsBefore": verts_before,
        "trisBefore": tris_before,
        "vertsAfter": len(obj.data.vertices),
        "trisAfter": _count_tris(obj.data),
        "weldedVerts": 0,
        "shellsBefore": shells_before,
        "removedIslands": removed_islands,
        "droppedTris": dropped_tris,
        "decimated": decimated,
        "uvSafe": True,
        "maxTris": args.max_tris,
        "bboxMinBlenderZUp": bmin,
        "bboxMaxBlenderZUp": bmax,
        "bytes": args.output_glb.stat().st_size,
    }
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("BLENDER_POLISH_REPORT=" + json.dumps(report), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
