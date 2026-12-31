#!/usr/bin/env python3
"""Reusable Blender script: bind any CC0 rig from rig_animation_library to an unrigged GLB.

Usage:
  blender --background --python scripts/bind_rig_to_mesh.py -- \
    --target my_creature.glb \
    --rig rigs/quadruped/quadruped_wolf/quadruped_wolf.glb \
    --out my_creature_rigged.glb \
    --mode quad \
    --yaw-deg 0.0 \
    --height-cap 1.0
"""
import argparse, json, math, os, struct, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--target", required=True)
ap.add_argument("--rig", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--mode", choices=["quad", "biped"], default="quad")
ap.add_argument("--yaw-deg", type=float, default=0.0, help="Rotate target around Z so front faces -Y in Blender")
ap.add_argument("--height-cap", type=float, default=1.0, help="Fraction of target height used for rig fit (e.g. 0.78 to ignore tall antlers)")
args = ap.parse_args(argv)

def join_meshes(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    m = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return m

def dist_to_seg(p, a, b):
    ab = b - a
    denom = float(np.dot(ab, ab))
    if denom < 1e-10:
        return float(np.linalg.norm(p - a))
    t = float(np.clip(np.dot(p - a, ab) / denom, 0.0, 1.0))
    return float(np.linalg.norm(p - (a + t * ab)))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.target)
mesh = join_meshes([o for o in bpy.data.objects if o.type == 'MESH'])
if abs(args.yaw_deg) > 1e-3:
    mesh.data.transform(Matrix.Rotation(math.radians(args.yaw_deg), 4, 'Z'))
pts = np.array([(v.co.x, v.co.y, v.co.z) for v in mesh.data.vertices], dtype=np.float64)
cx, cy, cz = 0.5*(pts[:,0].min()+pts[:,0].max()), 0.5*(pts[:,1].min()+pts[:,1].max()), pts[:,2].min()
mesh.data.transform(Matrix.Translation(Vector((-cx, -cy, -cz))))
mesh.data.update()

bpy.ops.import_scene.gltf(filepath=args.rig)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
for o in [o for o in list(bpy.data.objects) if o.type == 'MESH' and o != mesh]:
    bpy.data.objects.remove(o, do_unlink=True)

# Fit armature uniformly using joint head_local (zero shear)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
heads = np.array([tuple(arm.matrix_world @ b.head_local) for b in arm.data.bones], dtype=np.float64)
bmin, bmax = heads.min(axis=0), heads.max(axis=0)
bsz = bmax - bmin
tpts = np.array([(v.co.x, v.co.y, v.co.z) for v in mesh.data.vertices], dtype=np.float64)
tmin, tmax = tpts.min(axis=0), tpts.max(axis=0)
tsz = tmax - tmin

if args.mode == "quad":
    eff_h = tsz[2] * args.height_cap
    body = tpts[tpts[:,2] <= tmin[2] + eff_h]
    body_len = float(body[:,1].max() - body[:,1].min())
    s_h = eff_h / max(bsz[2], 1e-4)
    s_l = body_len / max(bsz[1], 1e-4)
    s = min(0.55 * s_h + 0.45 * s_l, s_h * 1.03)
    t_cy = 0.5 * (body[:,1].min() + body[:,1].max())
    shift = Vector((-0.5*(bmin[0]+bmax[0])*s, t_cy - 0.5*(bmin[1]+bmax[1])*s, (tmin[2]+tsz[2]*0.02) - bmin[2]*s))
else:
    s = (tsz[2] * 0.94) / max(bsz[2], 1e-4)
    waist = tpts[(tpts[:,2] > tsz[2]*0.35) & (tpts[:,2] < tsz[2]*0.72)]
    t_cy = float(np.median(waist[:,1])) if len(waist) else 0.0
    shift = Vector((-0.5*(bmin[0]+bmax[0])*s, t_cy - 0.5*(bmin[1]+bmax[1])*s, (tmin[2]+tsz[2]*0.025) - bmin[2]*s))

bpy.ops.object.mode_set(mode='EDIT')
for eb in arm.data.edit_bones:
    eb.head = eb.head * s + shift
    eb.tail = eb.tail * s + shift
bpy.ops.object.mode_set(mode='OBJECT')
for act in bpy.data.actions:
    for fc in act.fcurves:
        if fc.data_path.endswith(".location"):
            for kp in fc.keyframe_points:
                kp.co.y *= s; kp.handle_left.y *= s; kp.handle_right.y *= s
            fc.update()

# Welded-proxy Bone Heat -> DataTransfer onto untouched UV mesh
proxy = mesh.copy(); proxy.data = mesh.data.copy()
bpy.context.collection.objects.link(proxy)
bm = bmesh.new(); bm.from_mesh(proxy.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(proxy.data); bm.free()

bpy.ops.object.select_all(action='DESELECT')
proxy.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
try:
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
except Exception as e:
    print("Heat solve warning:", e)
pw = sum(1 for v in proxy.data.vertices if sum(g.weight for g in v.groups) > 1e-4)

bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_NAME')

if pw > len(proxy.data.vertices) * 0.5:
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
    for vg in proxy.vertex_groups:
        if vg.name not in mesh.vertex_groups:
            mesh.vertex_groups.new(name=vg.name)
    dt = mesh.modifiers.new("WeightXfer", 'DATA_TRANSFER')
    dt.object = proxy; dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'NEAREST'
    bpy.ops.object.datalayout_transfer(modifier=dt.name)
    bpy.ops.object.modifier_apply(modifier=dt.name)

pm = proxy.data
bpy.data.objects.remove(proxy, do_unlink=True); bpy.data.meshes.remove(pm)

# Fallback smooth side-aware weights for any unweighted verts
deform = [b for b in arm.data.bones if b.name.lower() != "root"]
segs = [(b.name, np.array(arm.matrix_world @ b.head_local), np.array(arm.matrix_world @ b.tail_local)) for b in deform]
for bn, _, _ in segs:
    if bn not in mesh.vertex_groups:
        mesh.vertex_groups.new(name=bn)
vgs = {vg.index: vg for vg in mesh.vertex_groups}
vg_name = {vg.name: vg for vg in mesh.vertex_groups}
for v in mesh.data.vertices:
    if sum(g.weight for g in v.groups if g.group in vgs) < 1e-4:
        p = np.array(mesh.matrix_world @ v.co)
        dists = []
        for bn, a, e in segs:
            d = dist_to_seg(p, a, e)
            bl = bn.lower()
            if (("left" in bl) or bl.endswith(".l") or (".l_" in bl)) and p[0] < -0.02: d *= 2.5
            elif (("right" in bl) or bl.endswith(".r") or (".r_" in bl)) and p[0] > 0.02: d *= 2.5
            dists.append((d, bn))
        dists.sort()
        invs = [(1.0 / max(d, 0.01) ** 3.5, bn) for d, bn in dists[:3]]
        tot = sum(w for w, _ in invs)
        for w, bn in invs:
            vg_name[bn].add([v.index], w / tot, 'REPLACE')

bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')

arm.data.pose_position = 'POSE'
bpy.context.view_layer.update()
if not arm.animation_data:
    arm.animation_data_create()
for tr in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(tr)
arm.animation_data.action = None
for a in sorted(bpy.data.actions, key=lambda x: x.name):
    tr = arm.animation_data.nla_tracks.new()
    tr.name = a.name
    st = tr.strips.new(a.name, int(round(a.frame_range[0])), a)
    st.name = a.name

os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=args.out, export_format='GLB',
    export_animations=True, export_animation_mode='NLA_TRACKS',
    export_yup=True, export_skins=True,
    export_def_bones=False, export_tangents=True,
)
# Hard post-export motion verification: fail fast if any clip flattened!
_b = open(args.out, "rb").read()
_jl = struct.unpack_from("<I", _b, 12)[0]
_j = json.loads(_b[20:20+_jl].decode("utf-8"))
_accs = _j.get("accessors", [])
_mot = {a.get("name","?"): sum(1 for s in a.get("samplers",[]) if _accs[s["output"]].get("count",0) > 2) for a in _j.get("animations",[])}
assert _mot and all(v > 0 for v in _mot.values()), f"DEAD ANIM IN {args.out}: {_mot}"
print(f"MOTION_OK {os.path.basename(args.out)} -> {_mot}")
print(f"EXPORTED {args.out} (proxy_heat={pw} verts)")
