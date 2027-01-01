# AGENT_NOTES.md — Practical Gotchas & Environment Findings

Quick field notes for AI agents working in headless cloud Linux containers (4 CPU cores, 12 GB RAM, **NO GPU**, **NO GUI**):

## Verified Pitfalls & Fixes
1. **Why earlier auto-rigs looked bad (root causes):**
   - Outer bounding-box scaling placed joints wrong on wide/narrow characters, weapons, capes, and pedestal bases.
   - Raw copied animations lacked rest-pose offset compensation and floor-penetration clamping.
   - Single-mesh Bone Heat bent rigid staves/swords and tilted sculpted pedestal bases like boots.
   - Tiny 240×220 4-frame thumbnails hid jitter, foot sliding, and misplaced bones.
2. **Blender 4.2 headless rendering:**
   - Do **not** use `BLENDER_WORKBENCH` headless (aborts without a GL display). Use `CYCLES` CPU (`samples=4–6`, `use_denoising=False`, `max_bounces=2`).
   - Extract Blender `.tar.xz` using Python `tarfile.open(..., "r:xz")` (`xz` CLI may be missing).
   - Provide Debian bookworm `libSM.so.6` (`1.2.3-1`) and `libICE.so.6` (`1.0.10-1`) via `LD_LIBRARY_PATH`.
3. **glTF export bugs to never repeat:**
   - Always set `arm.data.pose_position = 'POSE'` and `export_animation_mode = 'NLA_TRACKS'`. Using `'REST'` or `'ACTIONS'` exports flatlined dead animations.
   - Always decode `EXT_meshopt_compression` via `@gltf-transform/core` + `meshoptimizer` before importing into Blender 4.2 (Blender 4.2's built-in glTF importer rejects meshopt).
4. **Python 3D library notes:**
   - `numpy` 2.x removed `.ptp()` method — always use `np.ptp(arr, axis=0)`.
   - `xatlas` runs fast on CPU (~1s for 12k triangles).
   - `pymeshlab` OpenGL plugins (`libfilter_meshing.so`, `libfilter_ao.so`, etc.) require `libOpenGL.so.0` and will fail in headless containers — use Blender `DECIMATE` and Cycles CPU instead.
   - Keep shell commands compact (< 2–3 minutes per batch) to avoid container RPC timeouts.
5. **Blender 5.x `.blend` files:**
   - Mesh2Motion `.blend` files use Blender 5.x header `BLENDER17-01v0503` (zstd-compressed) and cannot be opened by Blender 4.2.23 LTS. Always use the decoded uncompressed glTF 2.0 files from `Mesh2Motion/mesh2motion-app` (already included in `rig_animation_library/`).
6. **Rig Library Summary:**
   - `rig_animation_library/` contains **57 unique CC0 rigs** and **704 live standalone animation clips** across **11 body-plan groups** (`amphibian`, `aquatic`, `biped`, `bird`, `dragon`, `insect`, `mech_robot`, `quadruped`, `reptile_dino`, `serpent`, `spider`), all uncompressed standard glTF 2.0, `0` dead clips, `0` validator errors.
   - Note: `Mitra123456/grab3d-archive` has 130 rigged GLBs, ~108 of which share the exact same 24-bone `walk`/`run` rig (`biped_humanoid_24`).

## Verified Tool Benchmark (Before vs. After, CPU-Only)

Measured on Blender 4.2.23 LTS (4 CPU cores, 12 GB RAM, no GPU) using `tools/inspect_mesh_texture_qa.py`, `tools/inspect_rig_qa.py`, and `tools/retarget_and_rig.py`.

### UV Packing (`xatlas` vs. existing UV map)
| Model | Tris | Non-Manifold | Flat Pedestal? | Existing UV Occ. | `xatlas` UV Occ. | Overlap |
|---|---:|---:|---:|---:|---:|---:|
| `08_death_knight_finished.glb` | 12,000 | 0 | Yes | 23.92% | **73.71%** | 0.0% |
| `104_shadow_panther_finished.glb` | 10,000 | 0 | No | 16.50% | **59.16%** | 0.0% |
| `dragon_single_demo_finished.glb` | 15,000 | 0 | No | 21.79% | **68.46%** | 0.0% |

### Rigging & Motion QA (Before vs. After `retarget_and_rig.py`)
| Model | Metric | Before | After (v2) | Notes |
|---|---|---:|---:|---|
| `08_death_knight` | `jout` / `jd` | 12/41 / 0.4459 | 13/41 / 0.4294 | KayKit T-pose arms still extend beyond A-pose knight |
| `08_death_knight` | `st99` / `stMax` | 1.888 / 5.687 | 2.114 / 8.218 | Thin ankle-to-pedestal bridge triangles stretch when base is pinned flat |
| `08_death_knight` | `zDrift` (m) | (-0.1168, -0.0343) | **(0.0000, 0.0000)** | Pedestal stays flat on floor across all 12 frames (**updated**) |
| `104_shadow_panther` | `jout` / `jd` | 0/53 / 0.2164 | **0/53 / 0.1936** | Tighter bone fit (fox legs still narrower than panther chest) |
| `104_shadow_panther` | `st99` / `stMax` | 1.797 / 4.640 | **1.520 / 4.604** | -15.4% p99 edge stretch (**updated**) |
| `104_shadow_panther` | `zDrift` (m) | (-0.1076, -0.0129) | **(-0.0030, +0.0080)** | Floor sinking eliminated (**updated**) |
| `dragon_single_demo` | `jout` / `jd` | 10/99 / 0.4572 | 11/99 / 0.4810 | Donor T-pose wing bones mismatch folded target wings |
| `dragon_single_demo` | `st99` / `stMax` | 1.621 / 5.100 | 1.643 / **3.048** | -40.2% max stretch, but front leg pinches on frames 17-20 (kept original GLB) |

All tested GLBs passed with **`dead_clips=0`**, **`unweighted_verts=0`**, and **`gltf_validator_errors=0`**.

### Remaining Limitation (Honest)
`tools/retarget_and_rig.py` currently performs cross-section uniform scaling, translation, pedestal pinning, Laplacian weight smoothing, and floor clamping — it does **not** yet perform automatic **rest-pose limb rotation/re-fitting** (e.g., lowering T-pose biped arms into A-pose, widening narrow fox legs to match a broad panther, or folding flat dragon wing bones to match folded wings). For mismatched rest poses, bones still need manual/solver rest-pose adjustment or a GPU auto-rigger (`UniRig` / `RigAnything`) off-box.
