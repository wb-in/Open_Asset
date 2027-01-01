#!/usr/bin/env python3
"""Single-model runner invoked inside each parallel GitHub Actions matrix job.

Runs under `xvfb-run -a` with Mesa `llvmpipe` software OpenGL so OpenGL-backed
tools (pymeshlab filters, Blender) can execute headless on CPU-only runners.

Never overwrites original `*_finished.glb` or `*_rigged.glb` files.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time


def run_cmd(cmd, env=None, timeout=600):
    t0 = time.time()
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
    return p.returncode, time.time() - t0, p.stdout, p.stderr


def check_pymeshlab_opengl(glb_path, tmp_dir):
    """Test pymeshlab with Mesa llvmpipe (including an OpenGL-backed filter)."""
    result = {"available": False, "opengl_decimation_ok": False}
    try:
        import pymeshlab
        import trimesh
    except Exception as e:
        result["error"] = f"import_failed: {e}"
        return result

    result["available"] = True
    try:
        scene = trimesh.load(glb_path, force="scene")
        mesh = trimesh.util.concatenate(
            [g for g in scene.geometry.values() if isinstance(g, trimesh.Trimesh)]
        )
        obj_path = os.path.join(tmp_dir, "pymeshlab_probe.obj")
        mesh.export(obj_path)

        ms = pymeshlab.MeshSet()
        ms.load_new_mesh(obj_path)
        topo = ms.get_topological_measures()
        geom = ms.get_geometric_measures()
        before_faces = ms.current_mesh().face_number()

        result["before_faces"] = int(before_faces)
        result["boundary_edges"] = int(topo.get("boundary_edges", -1))
        result["non_manifold_edges"] = int(topo.get("non_two_manifold_edges", -1))
        result["connected_components"] = int(topo.get("connected_components_number", -1))
        result["surface_area"] = round(float(geom.get("surface_area", 0.0)), 4)

        # Exercise a filter plugin that previously crashed without libOpenGL.so.0
        target_faces = max(500, int(before_faces * 0.5))
        ms.meshing_decimation_quadric_edge_collapse(targetfacenum=target_faces)
        after_faces = ms.current_mesh().face_number()
        result["after_decimate_faces"] = int(after_faces)
        result["opengl_decimation_ok"] = after_faces < before_faces
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--repo-root", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--tools-dir", default="/tmp/tools")
    ap.add_argument("--run-pymeshlab", action="store_true")
    ap.add_argument("--run-xatlas", action="store_true")
    ap.add_argument("--run-rig-qa", action="store_true")
    ap.add_argument("--frames", type=int, default=12)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    model_dir = os.path.join(args.repo_root, "finished_model", args.model)
    finished_glb = os.path.join(model_dir, f"{args.model}_finished.glb")
    rigged_glb = os.path.join(model_dir, f"{args.model}_rigged.glb")
    blender_bin = os.path.join(args.tools_dir, "blender", "blender")
    bpy_py = os.path.join(args.tools_dir, "blender", "4.2", "python", "bin", "python3.11")

    env = os.environ.copy()
    libs_dir = os.path.join(args.tools_dir, "libs")
    if os.path.isdir(libs_dir):
        env["LD_LIBRARY_PATH"] = libs_dir + (":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
    # Force Mesa software OpenGL (virtual GPU on CPU)
    env.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
    env.setdefault("GALLIUM_DRIVER", "llvmpipe")
    env.setdefault("MESA_GL_VERSION_OVERRIDE", "4.5")

    t_start = time.time()
    summary = {
        "model": args.model,
        "status": "ok",
        "cpu_count": os.cpu_count(),
        "gl_renderer": env.get("GALLIUM_DRIVER", "unknown"),
        "finished_glb_exists": os.path.isfile(finished_glb),
        "rigged_glb_exists": os.path.isfile(rigged_glb),
        "steps": {},
    }

    # Probe actual GLX renderer string if glxinfo is installed
    if shutil.which("glxinfo"):
        rc, _, out, _ = run_cmd(["glxinfo", "-B"], env=env, timeout=30)
        if rc == 0:
            for line in out.splitlines():
                if "OpenGL renderer string:" in line or "OpenGL version string:" in line:
                    summary.setdefault("glx_info", []).append(line.strip())

    # 1. PyMeshLab OpenGL/software-vGPU test
    if args.run_pymeshlab and os.path.isfile(finished_glb):
        with tempfile.TemporaryDirectory() as td:
            t0 = time.time()
            pm = check_pymeshlab_opengl(finished_glb, td)
            pm["elapsed_s"] = round(time.time() - t0, 2)
            with open(os.path.join(args.out_dir, "pymeshlab_qa.json"), "w") as f:
                json.dump(pm, f, indent=2)
            summary["steps"]["pymeshlab"] = pm
            print(f"[PYMESHLAB] {args.model}: ok={pm.get('opengl_decimation_ok')} faces={pm.get('before_faces')}->{pm.get('after_decimate_faces')} err={pm.get('error', '')}", flush=True)

    # 2. Mesh + UV + xatlas test (uses finished_glb if present, else rigged_glb)
    qa_target = finished_glb if os.path.isfile(finished_glb) else rigged_glb
    if args.run_xatlas and os.path.isfile(qa_target):
        out_json = os.path.join(args.out_dir, "mesh_tex_qa.json")
        rc, dt, out, err = run_cmd(
            [
                bpy_py,
                os.path.join(args.repo_root, "tools", "inspect_mesh_texture_qa.py"),
                "--glb", qa_target,
                "--out", out_json,
                "--test-xatlas",
            ],
            env=env,
            timeout=300,
        )
        step = {"rc": rc, "elapsed_s": round(dt, 2)}
        if rc == 0 and os.path.isfile(out_json):
            data = json.load(open(out_json))
            step["faces"] = data.get("faces")
            step["non_manifold_edges"] = data.get("non_manifold_edges")
            step["pedestal"] = data.get("likely_pedestal_base")
            step["uv_before_pct"] = data.get("existing_uv", {}).get("uv_occupancy_pct")
            step["uv_xatlas_pct"] = data.get("xatlas_reunwrap_test", {}).get("uv_occupancy_pct")
            step["uv_xatlas_overlap_pct"] = data.get("xatlas_reunwrap_test", {}).get("estimated_overlap_pct")
        else:
            step["error"] = (err or out)[-600:]
            summary["status"] = "partial"
        summary["steps"]["xatlas_qa"] = step
        print(f"[XATLAS] {args.model}: rc={rc} dt={dt:.1f}s uv={step.get('uv_before_pct')}%->{step.get('uv_xatlas_pct')}%", flush=True)

    # 3. Blender visual Rig & Animation QA (X-ray bones + filmstrip + MP4 + GIF + validator)
    if args.run_rig_qa and os.path.isfile(rigged_glb):
        # Copy rigged GLB to temp so gltf_validator writes *.report.json outside repo
        with tempfile.TemporaryDirectory() as td:
            tmp_glb = os.path.join(td, os.path.basename(rigged_glb))
            shutil.copy2(rigged_glb, tmp_glb)
            rc, dt, out, err = run_cmd(
                [
                    blender_bin, "--background",
                    "--python", os.path.join(args.repo_root, "tools", "inspect_rig_qa.py"),
                    "--",
                    "--glb", tmp_glb,
                    "--out-dir", args.out_dir,
                    "--frames", str(args.frames),
                ],
                env=env,
                timeout=420,
            )
            qa_json = os.path.join(args.out_dir, "qa_report.json")
            step = {"rc": rc, "elapsed_s": round(dt, 2)}
            if rc == 0 and os.path.isfile(qa_json):
                q = json.load(open(qa_json))
                for k in [
                    "bone_count", "joints_outside_bbox", "max_joint_to_mesh_dist_ratio",
                    "unweighted_verts", "edge_stretch_p99", "edge_stretch_max",
                    "min_floor_drift_m", "max_floor_drift_m", "total_clips",
                    "dead_clips", "gltf_validator_errors",
                ]:
                    step[k] = q.get(k)
            else:
                step["error"] = (err or out)[-800:]
                summary["status"] = "failed"
            summary["steps"]["rig_qa"] = step
            print(f"[RIG_QA] {args.model}: rc={rc} dt={dt:.1f}s jout={step.get('joints_outside_bbox')}/{step.get('bone_count')} st99={step.get('edge_stretch_p99')} stMax={step.get('edge_stretch_max')} err={step.get('gltf_validator_errors')}", flush=True)

    # Remove raw temporary frame folder if left behind
    fr_dir = os.path.join(args.out_dir, "_fr")
    if os.path.isdir(fr_dir):
        shutil.rmtree(fr_dir, ignore_errors=True)

    summary["total_elapsed_s"] = round(time.time() - t_start, 2)
    with open(os.path.join(args.out_dir, "ci_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

    if summary["status"] == "failed":
        sys.exit(1)


if __name__ == "__main__":
    main()
