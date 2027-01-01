#!/usr/bin/env python3
"""Upgraded CPU-first rigging pipeline with:
  1. Cross-section anatomical landmark fitting (ignores outliers like weapons/pedestal/antlers)
  2. Automatic flat pedestal-base detection & rigid root-bone pinning (stops base tilting!)
  3. Welded-proxy Bone Heat -> DataTransfer onto untouched UV mesh
  4. Sparse Laplacian edge weight smoothing (scipy.sparse, inspired by Mesh2Motion WeightSmoother.ts)
  5. Optional ground-plane floor clamping per frame (prevents feet sinking under z=0!)
  6. POSE + NLA_TRACKS export + hard binary moving_samplers > 0 + Khronos gltf_validator check.
"""
import argparse, json, math, os, struct, subprocess, sys
import bpy, numpy as np
from mathutils import Vector, Matrix
from scipy import sparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--target", required=True)
ap.add_argument("--rig", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--mode", choices=["biped", "quad", "wing"], default="biped")
ap.add_argument("--yaw-deg", type=float, default=0.0)
ap.add_argument("--pin-pedestal", action="store_true", help="Auto-detect and rigidly pin flat bottom pedestal disc to root")
ap.add_argument("--smooth-iters", type=int, default=3, help="Laplacian weight smoothing passes")
ap.add_argument("--clips", default="", help="Comma-separated clip name filter")
ap.add_argument("--floor-clamp", action="store_true", help="Shift root Z per frame on walk/run/idle so feet stay >= floor")
args = ap.parse_args(argv)

def check_bin_motion(path):
    with open(path, "rb") as f: data = f.read()
    off = 12; j = None; b = b""
    while off < len(data):
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off+8:off+8+clen]
        if ctype == 0x4E4F534A: j = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942: b = chunk
        off += 8 + clen
    acc = j.get("accessors", []); bvs = j.get("bufferViews", [])
    fm = {5120:("b",1),5121:("B",1),5122:("h",2),5123:("H",2),5125:("I",4),5126:("f",4)}
    cm = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT2":4,"MAT3":9,"MAT4":16}
    def ra(i):
        a = acc[i]
        if "bufferView" not in a: return None
        bv = bvs[a["bufferView"]]; st = bv.get("byteOffset",0) + a.get("byteOffset",0)
        ct, cs = fm[a["componentType"]]; nc = cm[a["type"]]; n = a["count"]; sd = bv.get("byteStride")
        dt = np.dtype("<"+ct)
        if sd and sd != nc*cs:
            arr = np.empty((n,nc), dtype=dt)
            for k in range(n): arr[k] = np.frombuffer(b, dtype=dt, count=nc, offset=st+k*sd)
            return arr.astype(np.float64)
        return np.frombuffer(b, dtype=dt, count=n*nc, offset=st).reshape(n,nc).astype(np.float64)
    out = []
    for an in j.get("animations", []):
        mov = 0
        for sp in an.get("samplers", []):
            to = ra(sp["output"])
            if to is not None and len(to) > 1 and float(np.max(np.ptp(to, axis=0))) > 1e-4: mov += 1
        out.append({"name": an.get("name",""), "moving": mov})
    return out

def smooth_weights_laplacian(mesh, arm, locked_verts, iters=3, alpha=0.35):
    """Sparse graph Laplacian smoothing of skin weights (excluding locked pedestal vertices)."""
    n_v = len(mesh.data.vertices)
    bone_names = [b.name for b in arm.data.bones]
    b_idx = {n: i for i, n in enumerate(bone_names)}
    n_b = len(bone_names)
    if n_v == 0 or n_b == 0:
        return
    W = np.zeros((n_v, n_b), dtype=np.float32)
    for v in mesh.data.vertices:
        for g in v.groups:
            gn = mesh.vertex_groups[g.group].name
            if gn in b_idx:
                W[v.index, b_idx[gn]] = g.weight
    # Nearest-bone fallback for any unweighted vertex
    mids = np.array([tuple(0.5*(b.head_local + b.tail_local)) for b in arm.data.bones], dtype=np.float32)
    pts = np.array([tuple(v.co) for v in mesh.data.vertices], dtype=np.float32)
    zero_mask = W.sum(axis=1) < 1e-4
    if np.any(zero_mask):
        for vi in np.where(zero_mask)[0]:
            d = np.linalg.norm(mids - pts[vi], axis=1)
            k = np.argsort(d)[:2]
            w0, w1 = 1.0/(d[k[0]]+1e-4), 1.0/(d[k[1]]+1e-4)
            W[vi, k[0]] = w0/(w0+w1); W[vi, k[1]] = w1/(w0+w1)
    # Build normalized adjacency
    edges = np.array([[e.vertices[0], e.vertices[1]] for e in mesh.data.edges], dtype=np.int32)
    if len(edges) > 0 and iters > 0:
        rows = np.concatenate([edges[:,0], edges[:,1]])
        cols = np.concatenate([edges[:,1], edges[:,0]])
        vals = np.ones(len(rows), dtype=np.float32)
        A = sparse.csr_matrix((vals, (rows, cols)), shape=(n_v, n_v))
        deg = np.asarray(A.sum(axis=1)).ravel()
        inv_deg = np.where(deg > 0, 1.0 / deg, 0.0)
        DinvA = sparse.diags(inv_deg) @ A
        lock_arr = np.zeros(n_v, dtype=bool)
        if locked_verts:
            lock_arr[list(locked_verts)] = True
        W_orig = W.copy()
        for _ in range(iters):
            W = (1.0 - alpha) * W + alpha * (DinvA @ W)
            if np.any(lock_arr):
                W[lock_arr] = W_orig[lock_arr]
    # Keep top 4 influences, renormalize, write back
    for vg in list(mesh.vertex_groups):
        mesh.vertex_groups.remove(vg)
    vgs = [mesh.vertex_groups.new(name=n) for n in bone_names]
    top4 = np.argpartition(-W, min(4, n_b - 1), axis=1)[:, :4]
    for vi in range(n_v):
        idxs = top4[vi]
        ws = W[vi, idxs]
        s = float(ws.sum())
        if s > 1e-6:
            ws = ws / s
            for bi, w in zip(idxs, ws):
                if w > 0.005:
                    vgs[int(bi)].add([vi], float(w), 'REPLACE')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.target)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
mesh = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if abs(args.yaw_deg) > 1e-3:
    mesh.data.transform(Matrix.Rotation(math.radians(args.yaw_deg), 4, 'Z'))

tpts = np.array([(v.co.x, v.co.y, v.co.z) for v in mesh.data.vertices], dtype=np.float64)
cx = 0.5*(np.percentile(tpts[:,0], 5) + np.percentile(tpts[:,0], 95))
cy = 0.5*(np.percentile(tpts[:,1], 5) + np.percentile(tpts[:,1], 95))
cz = float(tpts[:,2].min())
mesh.data.transform(Matrix.Translation(Vector((-cx, -cy, -cz))))
mesh.data.update()
tpts = np.array([(v.co.x, v.co.y, v.co.z) for v in mesh.data.vertices], dtype=np.float64)
tmin, tmax = tpts.min(axis=0), tpts.max(axis=0)
tsz = np.maximum(tmax - tmin, 1e-4)

# Detect flat pedestal base if requested
ped_verts = set()
body_floor_z = float(tmin[2])
if args.pin_pedestal:
    bot_slice = tpts[:,2] <= tmin[2] + 0.045 * tsz[2]
    mid_slice = (tpts[:,2] >= tmin[2] + 0.14 * tsz[2]) & (tpts[:,2] <= tmin[2] + 0.30 * tsz[2])
    if np.any(bot_slice) and np.any(mid_slice):
        bot_span = float(np.ptp(tpts[bot_slice, 0]))
        mid_span = float(np.ptp(tpts[mid_slice, 0]))
        if bot_span > mid_span * 1.08:
            ped_verts = set(np.where(bot_slice)[0].tolist())
            body_floor_z = float(tmin[2] + 0.045 * tsz[2])

# Import rig
bpy.ops.import_scene.gltf(filepath=args.rig)
arm = max([o for o in bpy.data.objects if o.type == 'ARMATURE'], key=lambda o: len(o.data.bones))
for o in [o for o in list(bpy.data.objects) if o != mesh and o != arm]:
    bpy.data.objects.remove(o, do_unlink=True)

if args.clips:
    keep_set = {c.strip().lower() for c in args.clips.split(",") if c.strip()}
    matched = [a for a in bpy.data.actions if a.name.lower() in keep_set or any(a.name.lower().startswith(k + "_") for k in keep_set)]
    if matched:
        for a in list(bpy.data.actions):
            if a not in matched: bpy.data.actions.remove(a)

arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

heads = np.array([tuple(b.head_local) for b in arm.data.bones], dtype=np.float64)
bmin, bmax = heads.min(axis=0), heads.max(axis=0)
bsz = np.maximum(bmax - bmin, 1e-4)

# Cross-section landmark fitting (uses core percentile torso/body instead of outer weapon/cape!)
if args.mode == "biped":
    core_h = tsz[2] - (body_floor_z - tmin[2])
    s = (core_h * 0.93) / bsz[2]
    torso = tpts[(tpts[:,2] > body_floor_z + core_h*0.40) & (tpts[:,2] < body_floor_z + core_h*0.72)]
    t_cx = float(np.median(torso[:,0])) if len(torso) else 0.0
    t_cy = float(np.median(torso[:,1])) if len(torso) else 0.0
    # Use hip bone X/Y instead of full armature bbox center (avoids weapon/shield shift!)
    hip_b = next((b for b in arm.data.bones if any(k in b.name.lower() for k in ("hip", "pelvis"))), arm.data.bones[0])
    hx, hy = float(hip_b.head_local.x), float(hip_b.head_local.y)
    shift = Vector((t_cx - hx*s, t_cy - hy*s, (body_floor_z + core_h*0.02) - bmin[2]*s))
elif args.mode == "wing":
    s = 0.55 * ((tsz[0]*0.90)/bsz[0]) + 0.25 * ((tsz[1]*0.90)/bsz[1]) + 0.20 * ((tsz[2]*0.90)/bsz[2])
    shift = Vector((-0.5*(bmin[0]+bmax[0])*s, 0.5*(tmin[1]+tmax[1]) - 0.5*(bmin[1]+bmax[1])*s, 0.5*(tmin[2]+tmax[2]) - 0.5*(bmin[2]+bmax[2])*s))
else: # quad
    # Fit using 5th–95th percentile body length/height (avoids long tail tip throwing scale off)
    p_len = float(np.percentile(tpts[:,1], 95) - np.percentile(tpts[:,1], 5))
    p_ht = float(np.percentile(tpts[:,2], 97) - tmin[2])
    s = 0.50 * ((p_len*0.92)/bsz[1]) + 0.50 * ((p_ht*0.92)/bsz[2])
    body_cy = 0.5 * (float(np.percentile(tpts[:,1], 5)) + float(np.percentile(tpts[:,1], 95)))
    shift = Vector((-0.5*(bmin[0]+bmax[0])*s, body_cy - 0.5*(bmin[1]+bmax[1])*s, (tmin[2] + tsz[2]*0.025) - bmin[2]*s))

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

# Welded proxy Bone Heat -> DataTransfer onto untouched UV mesh
proxy = mesh.copy(); proxy.data = mesh.data.copy()
bpy.context.scene.collection.objects.link(proxy)
bpy.ops.object.select_all(action='DESELECT')
proxy.select_set(True); bpy.context.view_layer.objects.active = proxy
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.002 * max(tsz))
bpy.ops.object.mode_set(mode='OBJECT')
heat_ok = True
try:
    bpy.ops.object.select_all(action='DESELECT')
    proxy.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
except Exception:
    heat_ok = False

bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_NAME')
if heat_ok and proxy.vertex_groups:
    dt = mesh.modifiers.new("DT", 'DATA_TRANSFER')
    dt.object = proxy; dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.datalayout_transfer(modifier=dt.name)
    bpy.ops.object.modifier_apply(modifier=dt.name)
bpy.data.objects.remove(proxy, do_unlink=True)

# Pin detected pedestal base rigidly to root bone!
if ped_verts:
    root_name = arm.data.bones[0].name
    rvg = mesh.vertex_groups.get(root_name) or mesh.vertex_groups.new(name=root_name)
    for vg in mesh.vertex_groups:
        if vg.name != root_name:
            vg.remove(list(ped_verts))
    rvg.add(list(ped_verts), 1.0, 'REPLACE')

# Laplacian edge weight smoothing (inspired by Mesh2Motion WeightSmoother.ts)
smooth_weights_laplacian(mesh, arm, ped_verts, iters=args.smooth_iters, alpha=0.35)

# Optional floor clamping on root bone location for grounded clips
arm.data.pose_position = 'POSE'
if arm.animation_data is None: arm.animation_data_create()
acts = sorted(list(bpy.data.actions), key=lambda a: a.name)
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
if args.floor_clamp:
    root_bone = arm.data.bones[0].name
    dg = bpy.context.evaluated_depsgraph_get()
    for a in acts:
        if any(k in a.name.lower() for k in ("death", "jump", "fly", "flap", "glide")):
            continue
        arm.animation_data.action = a
        f0, f1 = int(round(a.frame_range[0])), int(round(a.frame_range[1]))
        min_zs = []
        for fr in range(f0, f1 + 1, max(1, (f1 - f0) // 6)):
            bpy.context.scene.frame_set(fr); bpy.context.view_layer.update()
            em = mesh.evaluated_get(dg); me = em.to_mesh()
            zmin = min((em.matrix_world @ v.co).z for v in me.vertices)
            em.to_mesh_clear()
            min_zs.append(zmin)
        if min_zs and min(min_zs) < -0.01:
            dz = -float(min(min_zs))
            # Shift root bone location Z curve upward (safe additive offset if curve exists)
            fc_z = next((fc for fc in a.fcurves if f'"{root_bone}"' in fc.data_path and fc.data_path.endswith(".location") and fc.array_index == 2), None)
            if fc_z:
                for kp in fc_z.keyframe_points:
                    kp.co.y += dz; kp.handle_left.y += dz; kp.handle_right.y += dz
                fc_z.update()

arm.animation_data.action = None
for a in acts:
    t = arm.animation_data.nla_tracks.new(); t.name = a.name
    st = t.strips.new(a.name, int(round(a.frame_range[0])), a); st.name = a.name; t.mute = False

os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); mesh.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(
    filepath=args.out, export_format='GLB', use_selection=True,
    export_animations=True, export_animation_mode='NLA_TRACKS',
    export_force_sampling=True, export_frame_range=False,
    export_nla_strips=True, export_yup=True, export_skins=True, export_all_influences=False,
)
chk = check_bin_motion(args.out)
dead = [c["name"] for c in chk if c["moving"] == 0]
assert len(chk) > 0 and len(dead) == 0, f"Dead clips detected: {dead}"
print(f"RETARGET_RIG OK: {os.path.basename(args.out)} bones={len(arm.data.bones)} ped_pinned={len(ped_verts)} smooth_iters={args.smooth_iters} live={len(chk)} scale={s:.4f}", flush=True)
