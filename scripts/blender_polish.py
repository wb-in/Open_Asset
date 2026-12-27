"""Proprietary headless Blender auto-polish + AO bake pipeline for SF3D / HD GLB assets.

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
import numpy as np
from mathutils import Vector

POLISH_VERSION = 3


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
    ap.add_argument("--no-ao", action="store_true")
    ap.add_argument("--ao-strength", type=float, default=0.35)
    ap.add_argument("--ao-res", type=int, default=512)
    ap.add_argument("--ao-samples", type=int, default=12)
    ap.add_argument("--ao-distance-ratio", type=float, default=0.22)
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
    diag = math.sqrt((max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2 + (max(zs) - min(zs)) ** 2) or 1.0
    eps = max(1e-6, diag * 1e-4)
    inv_eps = 1.0 / eps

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


def _find_base_color_image_node(node, depth: int = 0):
    if depth > 4 or node is None:
        return None
    if node.type == "TEX_IMAGE" and node.image is not None:
        return node
    for inp in node.inputs:
        if inp.is_linked:
            for lk in inp.links:
                found = _find_base_color_image_node(lk.from_node, depth + 1)
                if found is not None:
                    return found
    return None


def _bilinear_resize_gray(arr: np.ndarray, out_h: int, out_w: int) -> np.ndarray:
    in_h, in_w = arr.shape
    if in_h == out_h and in_w == out_w:
        return arr
    ys = np.linspace(0.0, in_h - 1, out_h, dtype=np.float32)
    xs = np.linspace(0.0, in_w - 1, out_w, dtype=np.float32)
    y0 = np.floor(ys).astype(np.int64)
    x0 = np.floor(xs).astype(np.int64)
    y1 = np.minimum(y0 + 1, in_h - 1)
    x1 = np.minimum(x0 + 1, in_w - 1)
    fy = (ys - y0)[:, None]
    fx = (xs - x0)[None, :]
    top = arr[y0[:, None], x0[None, :]] * (1.0 - fx) + arr[y0[:, None], x1[None, :]] * fx
    bot = arr[y1[:, None], x0[None, :]] * (1.0 - fx) + arr[y1[:, None], x1[None, :]] * fx
    return top * (1.0 - fy) + bot * fy


def _bake_soft_ao_into_basecolor(
    obj,
    diag: float,
    ao_strength: float,
    ao_res: int,
    ao_samples: int,
    ao_dist_ratio: float,
    tmp_dir: Path,
) -> tuple[bool, str, float | None, list[Path]]:
    """Bake gentle Ambient Occlusion via Cycles EMIT pass and multiply into baseColorTexture."""
    temp_files: list[Path] = []
    if not obj.data.uv_layers:
        return False, "skipped (no UVs)", None, temp_files
    if not obj.material_slots or not obj.material_slots[0].material:
        return False, "skipped (no material)", None, temp_files
    mat = obj.material_slots[0].material
    if not mat.use_nodes or not mat.node_tree:
        return False, "skipped (no node tree)", None, temp_files

    nt = mat.node_tree
    out_node = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    bsdf_node = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if out_node is None or bsdf_node is None:
        return False, "skipped (missing Principled/Output)", None, temp_files

    bc_input = bsdf_node.inputs.get("Base Color")
    if bc_input is None or not bc_input.is_linked:
        return False, "skipped (no linked baseColorTexture)", None, temp_files
    base_node = _find_base_color_image_node(bc_input.links[0].from_node)
    if base_node is None or base_node.image is None:
        return False, "skipped (baseColor image not found)", None, temp_files
    base_img = base_node.image
    base_w, base_h = int(base_img.size[0]), int(base_img.size[1])
    if base_w <= 0 or base_h <= 0:
        return False, "skipped (empty baseColor image)", None, temp_files

    orig_surface_from = out_node.inputs["Surface"].links[0].from_socket if out_node.inputs["Surface"].is_linked else None
    orig_engine = bpy.context.scene.render.engine
    orig_colorspace = base_img.colorspace_settings.name

    ao_img = bpy.data.images.new("TempAOBake", width=ao_res, height=ao_res, alpha=False, float_buffer=True)
    ao_img.colorspace_settings.name = "Non-Color"
    ao_node = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao_node.samples = max(4, int(ao_samples))
    ao_node.inputs["Distance"].default_value = max(0.05, diag * ao_dist_ratio)
    emit_node = nt.nodes.new("ShaderNodeEmission")
    bake_tex = nt.nodes.new("ShaderNodeTexImage")
    bake_tex.image = ao_img

    try:
        nt.links.new(ao_node.outputs["AO"], emit_node.inputs["Color"])
        nt.links.new(emit_node.outputs["Emission"], out_node.inputs["Surface"])

        for n in nt.nodes:
            n.select = False
        bake_tex.select = True
        nt.nodes.active = bake_tex

        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 2
        scene.cycles.max_bounces = 2
        scene.cycles.use_denoising = False
        scene.cycles.use_adaptive_sampling = False
        scene.render.bake.margin = 6
        scene.render.bake.use_clear = True

        _select_only(obj)
        bpy.ops.object.bake(type="EMIT")

        ao_px = np.empty(ao_res * ao_res * 4, dtype=np.float32)
        ao_img.pixels.foreach_get(ao_px)
        ao_gray = np.clip(ao_px.reshape((ao_res, ao_res, 4))[..., 0], 0.0, 1.0)
        ao_mean = float(ao_gray.mean())
        if ao_mean < 0.05 or ao_mean > 0.999:
            return False, f"skipped (degenerate bake mean={ao_mean:.3f})", round(ao_mean, 4), temp_files

        ao_up = _bilinear_resize_gray(ao_gray, base_h, base_w)
        # Soft crevice shading only — never crushes darks to pitch black.
        factor = 1.0 - max(0.0, min(0.65, ao_strength)) * np.clip(1.0 - ao_up, 0.0, 1.0)

        base_px = np.empty(base_w * base_h * 4, dtype=np.float32)
        base_img.pixels.foreach_get(base_px)
        base_arr = base_px.reshape((base_h, base_w, 4))
        base_arr[..., :3] = np.clip(base_arr[..., :3] * factor[..., None], 0.0, 1.0)
        tmp_png = tmp_dir / ".ao_baked_basecolor.png"
        out_img = bpy.data.images.new("AOBakedBaseColor", width=base_w, height=base_h, alpha=True)
        out_img.colorspace_settings.name = orig_colorspace
        out_img.pixels.foreach_set(base_arr.ravel())
        out_img.filepath_raw = str(tmp_png)
        out_img.file_format = "PNG"
        out_img.save()
        out_img.pack()
        base_node.image = out_img
        temp_files.append(tmp_png)

        return True, f"AO OK (mean={ao_mean:.2f}, str={ao_strength:.2f}, {ao_res}px)", round(ao_mean, 4), temp_files
    finally:
        if orig_surface_from is not None:
            nt.links.new(orig_surface_from, out_node.inputs["Surface"])
        nt.nodes.remove(ao_node)
        nt.nodes.remove(emit_node)
        nt.nodes.remove(bake_tex)
        bpy.data.images.remove(ao_img)
        bpy.context.scene.render.engine = orig_engine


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

    # 2. UV-safe Decimation: delimit={'UV'} prevents collapsing across UV islands.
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
    diag = math.sqrt((bmax[0] - bmin[0]) ** 2 + (bmax[1] - bmin[1]) ** 2 + (bmax[2] - bmin[2]) ** 2) or 1.0

    # 5. Gentle Ambient Occlusion bake (safe fallback if Cycles unavailable).
    ao_baked = False
    ao_status = "disabled"
    ao_mean = None
    temp_files: list[Path] = []
    if not args.no_ao and args.ao_strength > 0:
        try:
            ao_baked, ao_status, ao_mean, temp_files = _bake_soft_ao_into_basecolor(
                obj,
                diag=diag,
                ao_strength=args.ao_strength,
                ao_res=args.ao_res,
                ao_samples=args.ao_samples,
                ao_dist_ratio=args.ao_distance_ratio,
                tmp_dir=args.output_glb.parent,
            )
        except Exception as exc:
            ao_baked = False
            ao_status = f"skipped (error: {str(exc)[:120]})"

    # 6. Clean material flags & export standard game-ready GLB 2.0.
    try:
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
    finally:
        for tf in temp_files:
            try:
                if tf.exists():
                    tf.unlink()
            except Exception:
                pass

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
        "aoBaked": ao_baked,
        "aoMean": ao_mean,
        "aoStrength": args.ao_strength if not args.no_ao else 0.0,
        "aoStatus": ao_status,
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
