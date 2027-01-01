# AGENTS.md — Default Instructions for AI Agents Working on `Open_Asset`

> Read this file **before** touching any 3D model, texture, rig, animation, or script in `wb-in/Open_Asset`.
> Also read [`AGENT_NOTES.md`](./AGENT_NOTES.md), [`LICENSE`](./LICENSE), and [`COPYRIGHT.md`](./COPYRIGHT.md) (and `.internal/AGENTS.md` if present).

## 1. Non-Negotiable Ground Rules
- **Never overwrite or delete original static meshes** (`finished_model/<name>/<name>_finished.glb` or `assets/<name>/...`). Rigged outputs go alongside as `<name>_rigged.glb`, `rig_report.json`, and `screenshots/`.
- **Never print, log, or commit access tokens / secrets.**
- **Never ship dead/flatlined animations.** Every exported rig & rigged model MUST use:
  - `arm.data.pose_position = 'POSE'`
  - `export_animation_mode = 'NLA_TRACKS'`
  - Hard binary glTF assertion: **`moving_samplers > 0`** on every animation clip.
- **Standard uncompressed glTF 2.0 only** in `rig_animation_library/` (zero `EXT_meshopt_compression` so Blender, Godot, Unity, Unreal, and Three.js all load directly).
- **License discipline:** Only add CC0 / public-domain rigs & animations into `rig_animation_library/` with per-rig `LICENSE.txt` attribution.
- **Validate every exported GLB** with Khronos `gltf_validator` (`0` errors required).

## 2. First Step: Install the CPU-First 3D Toolset
Run [`tools/install_3d_tools.sh`](./tools/install_3d_tools.sh) (or follow the table below) **before** creating, texturing, rigging, or reviewing any 3D asset. Typical cloud build containers are **CPU-only** (4 cores, 12 GB RAM, no NVIDIA GPU, no GUI desktop).

### Required Tools (Install First — Verified CPU-Only)
| Purpose | Tool / Repo | Install / Notes |
|---|---|---|
| Headless 3D Engine & Cycles PBR Bake | **Blender 4.2.23 LTS** | Extract `.tar.xz` via Python `tarfile` `r:xz` (no `xz` CLI needed). Needs Debian bookworm `libSM6` + `libICE6`. |
| Video & GIF Motion Previews | **`ffmpeg`** | Renders playable `.mp4` / `.gif` looping motion previews so humans/reviewers can watch real movement. |
| Mesh & Scene Geometry QA | **`trimesh`** (MIT) | Fast GLB load, bounding boxes, watertight/winding checks, connected components (pedestal/weapon detection). |
| Auto UV Unwrapping & Overlap QA | **`xatlas`** (`mworchel/xatlas-python`, MIT) | Non-overlapping UV chart packing (12k tris in ~1s on CPU). |
| Image Processing & Contact Sheets | **`Pillow`**, **`opencv-python-headless`**, **`scipy`**, **`numpy`** | Contact sheets, X-ray bone overlays, sparse Laplacian weight smoothing, KD-tree nearest-bone checks. |
| glTF Validation | **Khronos `gltf_validator`** (`2.0.0-dev.3.10`, Apache-2.0) | Mandatory `0` error gate on every exported GLB. |
| glTF Optimization & Meshopt Decode | **`@gltf-transform/core` + `extensions` + `functions` + `meshoptimizer`** (Node.js) | Decode `EXT_meshopt_compression`, prune/dedup, inspect skins/animations. |
| Animation Retargeting Reference | **`Rokoko/rokoko-studio-live-blender`** (LGPL-3.0) | Reference `core/retargeting.py` for rest-pose offset & bone-mapping math. |
| Auto-Skinning / Retargeting Solvers | **`Mesh2Motion/mesh2motion-app`** (TypeScript) | Reference `src/lib/solvers/` (`WeightSmoother`, `ExtremityWeightCorrector`, `HeadWeightCorrector`) & `src/retarget/`. |
| CC0 Rig & Animation Library | **`rig_animation_library/`** (this repo) | 57 unique CC0 rigs & 704 live standalone clips across 11 body plans (`catalog.json`). |

### Optional Tools (Only Install If Needed)
- **`pymeshlab` (GPL-3.0):** CPU topology measures (`get_topological_measures()`) work fast; **do NOT call OpenGL/mesh-filter plugins** (like `meshing_decimation_quadric_edge_collapse`) on headless containers lacking `libOpenGL.so.0` — use Blender's `DECIMATE` modifier instead.
- **`libigl` (GPL-3.0):** Useful for Bounded Biharmonic Weights (BBW) experiments on CPU.

### Tools That Do NOT Run Here (GPU / GUI Required)
Do **not** waste time trying to run these in a CPU-only container:
- `VAST-AI-Research/UniRig` (requires CUDA `spconv`, `torch_scatter`, `torch_cluster`)
- `Isabella98Liu/RigAnything` (explicitly requires `cuda:0`)
- `jasongzy/Make-It-Animatable` (PyTorch GPU; training used A100 80 GB)
- `Seed3D/MagicArticulate` (PyTorch GPU)
- `ahujasid/blender-mcp` (requires a live GUI desktop Blender instance)

## 3. Mandatory Quality Gates Before Pushing Any Rigged Model
1. **Mesh & Texture QA (`tools/inspect_mesh_texture_qa.py`):**
   - Check vertex/triangle count, connected components, non-overlapping UV occupancy (`xatlas` test if needed), and embedded PBR maps (`baseColor`, `metallicRoughness`, `normal`, `occlusion`).
2. **Anatomical Fitting — Never Blind BBox Scaling:**
   - Detect pedestal/floor discs at the bottom (`z < 8%` flat wide region) and pin them **rigidly to the root bone** so bases never tilt like boots.
   - Use **cross-section landmark fitting** (feet/ankles, knees, hip/crotch width, waist, shoulder span, head) and uniform scale (zero shear!).
   - Smooth bone weights along mesh edges (sparse Laplacian smoothing, `limit=4` influences, normalized, `0` unweighted vertices).
   - Clamp pelvis/floor penetration and check ground drift across the loop.
3. **Visual QA You Can Actually See (`tools/inspect_rig_qa.py`):**
   - Render **`xray_bones.jpg`** — Front / Left / Right / Back with **color-coded X-ray bones drawn through the mesh** (`L=cyan`, `R=orange`, `Center=green`). **Inspect this image directly!** Verify shoulders, elbows, wrists, hips, knees, ankles, wings, jaw, and spine sit inside the anatomy.
   - Render **`motion_strip.jpg`** — **8-frame full-cycle filmstrip** of the clip (`walk`/`run`/`flap`/`attack`).
   - Export **`motion_preview.mp4`** & **`motion_preview.gif`** via `ffmpeg` so the user can watch the actual looping motion.
   - Never rely on 1–4 tiny static thumbnails alone.

## 4. Standard Workflow
```bash
# 1. Install CPU-first 3D toolchain
bash tools/install_3d_tools.sh

# 2. Inspect raw mesh, topology, UVs, and textures
/tmp/tools/blender/4.2/python/bin/python3.11 tools/inspect_mesh_texture_qa.py \
  --glb finished_model/<name>/<name>_finished.glb \
  --out /tmp/qa/<name>/mesh_tex_qa.json --test-xatlas

# 3. Rig with landmark fitting, rigid-base pinning, and Laplacian weight smoothing
LD_LIBRARY_PATH=/tmp/tools/libs /tmp/tools/blender/blender --background \
  --python tools/retarget_and_rig.py -- \
  --target finished_model/<name>/<name>_finished.glb \
  --rig rig_animation_library/rigs/<group>/<rig_id>/<rig_id>.glb \
  --out finished_model/<name>/<name>_rigged.glb \
  --mode biped --yaw-deg 0

# 4. Run full X-ray + 8-frame filmstrip + MP4/GIF + binary motion QA
LD_LIBRARY_PATH=/tmp/tools/libs /tmp/tools/blender/blender --background \
  --python tools/inspect_rig_qa.py -- \
  --glb finished_model/<name>/<name>_rigged.glb \
  --out-dir finished_model/<name>/qa --frames 16
```

## 5. Radical Honesty Rule
Always report **exact failures, skipped models, pedestal/weapon bending artifacts, and measured QA numbers** (`joints_outside_bbox`, `edge_stretch_p99`, `edge_stretch_max`, `min/max_floor_drift_m`, `dead_clips`, `gltf_validator_errors`, `uv_occupancy_pct`). Never say a rig "looks great" unless you actually inspected `xray_bones.jpg` and `motion_strip.jpg`.
