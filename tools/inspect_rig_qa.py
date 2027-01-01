#!/usr/bin/env python3
"""Visual Rig & Animation QA Tool (CPU-only: Blender 4.2 + ffmpeg + Pillow + scipy).
Outputs:
  - xray_bones.jpg     (Front / Left / Right / Back with color-coded X-ray bones drawn through the mesh)
  - motion_strip.jpg   (8-frame full-cycle animation filmstrip)
  - motion_preview.mp4 (H.264 playable looping animation preview via ffmpeg)
  - motion_preview.gif (lightweight animated preview via ffmpeg)
  - qa_report.json     (joint placement, edge stretch, floor drift, unweighted verts, binary motion, validator errors)
"""
import argparse, json, os, shutil, struct, subprocess, sys
import bpy, numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--glb", required=True)
ap.add_argument("--out-dir", required=True)
ap.add_argument("--clip", default="")
ap.add_argument("--frames", type=int, default=12)
args = ap.parse_args(argv)

os.makedirs(args.out_dir, exist_ok=True)
name = os.path.splitext(os.path.basename(args.glb))[0]

def setup_cycles(rx=340, ry=300, samples=4):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 2
    s.world = bpy.data.worlds.new("QAW")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.14, 0.15, 0.19, 1.0)
    bg.inputs[1].default_value = 1.65
    s.render.resolution_x = rx
    s.render.resolution_y = ry
    s.render.image_settings.file_format = 'JPEG'
    return s

def make_cam(loc, target):
    cd = bpy.data.cameras.new("QACam"); cd.lens = 45
    c = bpy.data.objects.new("QACam", cd)
    bpy.context.scene.collection.objects.link(c)
    c.location = Vector(loc)
    c.rotation_euler = (Vector(target) - c.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = c
    return c

def draw_bones(img, scene, cam, arm):
    dr = ImageDraw.Draw(img, "RGBA")
    mw = arm.matrix_world
    w, h = scene.render.resolution_x, scene.render.resolution_y
    for pb in arm.pose.bones:
        p0 = world_to_camera_view(scene, cam, mw @ pb.head)
        p1 = world_to_camera_view(scene, cam, mw @ pb.tail)
        if p0.z <= 0 or p1.z <= 0:
            continue
        bn = pb.name.lower()
        if "left" in bn or bn.endswith(".l") or "_l_" in bn or bn.endswith("_l"):
            col = (70, 225, 255, 245)
        elif "right" in bn or bn.endswith(".r") or "_r_" in bn or bn.endswith("_r"):
            col = (255, 145, 70, 245)
        else:
            col = (100, 255, 120, 245)
        x0, y0 = p0.x * w, (1.0 - p0.y) * h
        x1, y1 = p1.x * w, (1.0 - p1.y) * h
        dr.line([(x0, y0), (x1, y1)], fill=col, width=3)
        dr.ellipse([x0 - 3, y0 - 3, x0 + 3, y0 + 3], fill=(255, 255, 255, 250), outline=(0, 0, 0, 220))
    return img

def eval_verts(mesh):
    dg = bpy.context.evaluated_depsgraph_get()
    em = mesh.evaluated_get(dg)
    me = em.to_mesh()
    mw = em.matrix_world
    pts = np.array([tuple(mw @ v.co) for v in me.vertices], dtype=np.float64)
    em.to_mesh_clear()
    return pts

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
            if to is not None and len(to) > 1 and float(np.max(np.ptp(to, axis=0))) > 1e-4:
                mov += 1
        out.append({"name": an.get("name",""), "moving_samplers": mov, "total_samplers": len(an.get("samplers",[]))})
    return out

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.glb)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
arm = max(arms, key=lambda o: len(o.data.bones))
if len(meshes) > 1:
    bpy.ops.object.select_all(action='DESELECT')
    for m in meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]

acts = list(bpy.data.actions)
if arm.animation_data:
    for t in arm.animation_data.nla_tracks: t.mute = True
    arm.animation_data.action = None
chosen = None
if args.clip:
    chosen = next((a for a in acts if args.clip.lower() in a.name.lower()), None)
if chosen is None:
    for pref in ("walk", "flap", "run", "attack", "jog", "swim", "idle"):
        chosen = next((a for a in acts if pref in a.name.lower()), None)
        if chosen: break
if chosen is None and acts:
    chosen = acts[0]

for pb in arm.pose.bones:
    pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0); pb.rotation_euler=(0,0,0); pb.scale=(1,1,1)
bpy.context.view_layer.update()
rest_pts = eval_verts(mesh)
mn, mx = rest_pts.min(axis=0), rest_pts.max(axis=0)
ctr = 0.5*(mn+mx); sz = mx-mn; rad = float(np.linalg.norm(sz))*0.55

bheads = np.array([tuple(arm.matrix_world @ b.head_local) for b in arm.data.bones], dtype=np.float64)
inside_bbox = int(np.sum(np.all((bheads >= mn - 0.02*sz) & (bheads <= mx + 0.02*sz), axis=1)))
jdists, _ = cKDTree(rest_pts).query(bheads)
max_jd = round(float(jdists.max() / max(np.max(sz), 1e-4)), 4)
unweighted = int(sum(1 for v in mesh.data.vertices if sum(g.weight for g in v.groups) < 1e-4))
over4 = int(sum(1 for v in mesh.data.vertices if len(v.groups) > 4))

scene = setup_cycles(340, 300, samples=3)
cam = make_cam(ctr + Vector((0, -rad*2.5, rad*0.1)), ctr)
views = [("FRONT", (0, -rad*2.5, rad*0.1)), ("LEFT", (-rad*2.5, 0, rad*0.1)), ("RIGHT", (rad*2.5, 0, rad*0.1)), ("BACK", (0, rad*2.5, rad*0.1))]
xtiles = []
for i, (lbl, off) in enumerate(views):
    cam.location = Vector(ctr) + Vector(off)
    cam.rotation_euler = (Vector(ctr) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    tp = os.path.join(args.out_dir, f"_xr{i}.jpg")
    scene.render.filepath = tp; bpy.ops.render.render(write_still=True)
    im = draw_bones(Image.open(tp).convert("RGB"), scene, cam, arm)
    dr = ImageDraw.Draw(im); dr.rectangle([0,0,340,20], fill=(12,12,16))
    dr.text((5,4), f"{name[:16]} | {lbl} (L=cy R=or C=gr)", fill=(255,240,140))
    xtiles.append(im); os.remove(tp)
xr = Image.new("RGB", (680, 600), (16,16,20))
for i, im in enumerate(xtiles):
    r, c = divmod(i, 2); xr.paste(im, (c*340, r*300))
xr.save(os.path.join(args.out_dir, "xray_bones.jpg"), quality=86)

rng = np.random.default_rng(42)
edges = np.array([[e.vertices[0], e.vertices[1]] for e in mesh.data.edges], dtype=np.int32)
if len(edges) > 4000: edges = edges[rng.choice(len(edges), 4000, replace=False)]
rest_el = np.maximum(np.linalg.norm(rest_pts[edges[:,1]] - rest_pts[edges[:,0]], axis=1), 1e-5)

max_stretch = p99_stretch = 1.0
max_disp = 0.0
z_drifts = []
if chosen:
    fdir = os.path.join(args.out_dir, "_fr"); os.makedirs(fdir, exist_ok=True)
    scene.render.resolution_x = 280; scene.render.resolution_y = 240
    f0, f1 = int(round(chosen.frame_range[0])), int(round(chosen.frame_range[1]))
    if f1 <= f0: f1 = f0 + 1
    arm.animation_data.action = chosen
    n_fr = max(8, args.frames)
    frs = [f0 + (f1 - f0)*i/max(1, n_fr-1) for i in range(n_fr)]
    cam.location = Vector(ctr) + Vector((rad*1.75, -rad*1.95, rad*0.35))
    cam.rotation_euler = (Vector(ctr) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    strip_idx = set(np.linspace(0, n_fr-1, 8, dtype=int).tolist())
    simgs = []
    for i, fr in enumerate(frs):
        scene.frame_set(int(round(fr)), subframe=fr - int(round(fr)))
        bpy.context.view_layer.update()
        pts = eval_verts(mesh)
        max_disp = max(max_disp, float(np.linalg.norm(pts - rest_pts, axis=1).max()))
        z_drifts.append(float(pts[:,2].min() - mn[2]))
        ratios = np.linalg.norm(pts[edges[:,1]] - pts[edges[:,0]], axis=1) / rest_el
        max_stretch = max(max_stretch, float(ratios.max()))
        p99_stretch = max(p99_stretch, float(np.percentile(ratios, 99)))
        fp = os.path.join(fdir, f"f_{i:03d}.jpg")
        scene.render.filepath = fp; bpy.ops.render.render(write_still=True)
        im = Image.open(fp).convert("RGB")
        dr = ImageDraw.Draw(im); dr.rectangle([0,0,280,18], fill=(12,12,16))
        dr.text((4,3), f"{name[:13]} | {chosen.name[:14]} f={int(round(fr))}", fill=(255,240,140))
        im.save(fp, quality=86)
        if i in strip_idx: simgs.append(im)
    strip = Image.new("RGB", (4*280, 2*240), (16,16,20))
    for i, im in enumerate(simgs[:8]):
        r, c = divmod(i, 4); strip.paste(im, (c*280, r*240))
    strip.save(os.path.join(args.out_dir, "motion_strip.jpg"), quality=86)
    if shutil.which("ffmpeg"):
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","8","-i",os.path.join(fdir,"f_%03d.jpg"),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",os.path.join(args.out_dir,"motion_preview.mp4")], check=False)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","7","-i",os.path.join(fdir,"f_%03d.jpg"),"-vf","scale=280:-1",os.path.join(args.out_dir,"motion_preview.gif")], check=False)
    shutil.rmtree(fdir, ignore_errors=True)

gv_bin = "/tmp/tools/gltf_validator/gltf_validator"
gv_err = 0 if (os.path.exists(gv_bin) and subprocess.run([gv_bin, args.glb], capture_output=True).returncode == 0) else (1 if os.path.exists(gv_bin) else -1)
bm = check_bin_motion(args.glb)
dead = [c["name"] for c in bm if c["moving_samplers"] == 0]
rep = {
    "model": name, "clip_inspected": chosen.name if chosen else None,
    "bone_count": len(arm.data.bones), "joints_outside_bbox": len(arm.data.bones)-inside_bbox,
    "max_joint_to_mesh_dist_ratio": max_jd, "vertex_count": len(mesh.data.vertices),
    "unweighted_verts": unweighted, "verts_over_4_influences": over4,
    "max_vertex_displacement_m": round(max_disp, 4),
    "edge_stretch_p99": round(p99_stretch, 3), "edge_stretch_max": round(max_stretch, 3),
    "min_floor_drift_m": round(min(z_drifts), 4) if z_drifts else 0.0,
    "max_floor_drift_m": round(max(z_drifts), 4) if z_drifts else 0.0,
    "total_clips": len(bm), "dead_clips": dead, "gltf_validator_errors": gv_err,
}
with open(os.path.join(args.out_dir, "qa_report.json"), "w") as f: json.dump(rep, f, indent=2)
print(f"RIG_QA {name:30s} clip={str(rep['clip_inspected'])[:16]:16s} jout={rep['joints_outside_bbox']:2d}/{rep['bone_count']:2d} jd={max_jd:.3f} st99={rep['edge_stretch_p99']:.2f} stMax={rep['edge_stretch_max']:.2f} zDrift=({rep['min_floor_drift_m']:+.2f},{rep['max_floor_drift_m']:+.2f}) dead={len(dead)} err={gv_err}", flush=True)
