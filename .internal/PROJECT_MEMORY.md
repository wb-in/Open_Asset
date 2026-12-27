# Private Project Memory & Continuity Spec

> **CONFIDENTIAL — PRIVATE TO TAMAL MITRA (`tamalmitra1@gmail.com`)**
> **© 2026 Tamal Mitra — All Rights Reserved.**
> Do NOT copy this file into any public repository or GitHub Pages site.

## 1. Repository Map
| Repo | Visibility | Role |
|---|---|---|
| `wb-in/HF_3d` | Public (`has_pages: True`) | Factory workbench: runs TripoSR & SF3D on GitHub CPU + live web studio (`https://wb-in.github.io/HF_3d/`) |
| `wb-in/Open_Asset` | **Private** (`has_pages: False`) | Permanent proprietary vault: stores source images, `.glb`s, `preview.jpg`s, `CATALOG.json`, proprietary scripts, and this private memory |
| AI Studio Android App | Local workspace | **Storm Knight** native OpenGL ES 2.0 interactive 3D character viewer (`com.aistudio.stormknight.qvrtbx`) |

## 2. Verified Non-Negotiable Features (Do-Not-Downgrade Checklist)

### A. TripoSR CPU Pipeline (`wb-in/HF_3d/run_triposr_cpu.py` + `local-cpu-3d.yml`)
- `scikit-image` marching cubes shim (CPU-safe).
- Square-padding guard when `remove_bg=false`.
- `[sheet-guard]` (`isolate_primary_subject`) crops Front subject from side-by-side turnaround sheets (`crop_sheet_front=true`).
- Pre + post simplification cleanup (`area2 > 1e-22`), floater removal, Taubin smoothing (`10` iters), single `ensure_outward_winding()` after upright Y-up rotation, floor-snap (`minY = 0`), smooth unit normals.
- Gentle vertex color vibrance/contrast boost (`1.25x`), `alphaMode="OPAQUE"`, `doubleSided=True`.
- Skips cleanly when commit message includes `[skip-triposr]`.
- Conflict-safe push: commits `.glb`s (excluding `*_sf3d.glb`) -> `pull --rebase --autostash` -> rebuilds `download/models.json` -> push.
- Defaults: `mc_resolution="192"`, `smooth_iters="10"`, `color_saturation="1.25"`, `target_faces="20000"`.

### B. SF3D CPU Pipeline (`wb-in/HF_3d/run_sf3d_cpu.py` + `local-cpu-sf3d.yml`)
- Square-padding guard + `[sheet-guard]`.
- UV-preserving welded 3D connected-component floater removal (`min_ratio=0.002`, min `25` tris).
- UV-safe Taubin smoothing (`6` iters default, displacement clamp `0.012 * bbox_diag`).
- Sliver threshold `area2 > 1e-22` (tightened from `1e-15` which punched `156-192` real holes).
- Floor-snap (`minY = 0`), verified outward winding + `open_edges` logging.
- Seamless welded smooth vertex normals.
- **Unbaked Pure-Black UV Triangle Healer** (`_heal_unbaked_uv_triangles`, commit `083127c`):
  - Auto-detects `flip_v` vs raw V-axis convention (safety guard skips if `>25%` faces look black).
  - 7-sample check per face (centroid + 3 corners + 3 edge midpoints, `max(R,G,B) <= 4`).
  - Welded 3D edge multi-source BFS (with vertex-welded fallback) duplicates ONLY affected triangle corners and copies nearest painted 3D neighbor's centroid UV.
  - Verified live: `1000978019_sf3d.glb` = `0` black tris; `oak_tree_sf3d.glb` = `1,209 -> 0` black tris healed automatically.
- **8-Pass UV Gutter Bleed** (`_dilate_uv_gutters_u8`, NumPy 1.x/2.x `int32` safe, no wrap-around): filled `54,639` border px on `oak_tree_sf3d.glb`.
- Lossless **PNG** `baseColorTexture`, vibrance `1.45x`, contrast `1.08`, brightness `1.04`, bounded shadow gamma lift (`0.86..1.0`).
- Neutral flat `(128, 128, 255)` `normalTexture` UV gutters.
- Metallic/roughness safety caps (`max_metallic=0.22`, `min_roughness=0.48` default; `0.10`/`0.72` used for matte trees).
- Explicit `alphaMode="OPAQUE"`, `doubleSided=True`.

### C. HF_3d Studio Web UI (`index.html`, `styles.css`, `app.js`, `github-api.js`)
- Dedicated **`SF3D only`** engine card (tags commit `[skip-triposr]`, keeps SF3D options visible).
- **`SF3D Color Boost`** selector (`1.0x` / `1.45x` / `1.75x`).
- **`Auto-remove background`** checkbox.
- `?v=<git_sha>` cache-busting on `modelUrl` / `fallbackUrl` / `downloadUrl`.
- Upload, progress polling, `<model-viewer>` 3.5.0 preview, download, and delete.

### D. Storm Knight Android App (`com.aistudio.stormknight.qvrtbx`)
- Bundled offline: `storm_knight_sf3d.glb` (`1000978019_sf3d.glb`, 14,637 verts / 17,000 tris) & `storm_knight_triposr.glb` (`1000978019.glb`, 9,977 verts / 19,975 tris).
- Native pure-Kotlin **OpenGL ES 2.0** engine (`GlbLoader.kt`, `Shaders.kt`, `CharacterRenderer.kt`, `CharacterGlView.kt`):
  - `GL_UNSIGNED_SHORT` indices (`<=65535` verts) with `GL_UNSIGNED_INT` fallback.
  - Power-of-two mipmap guard for future synced textures.
  - GLSL `.trimIndent()` (`#extension GL_OES_standard_derivatives` at col 0) + `pow(max(..., 0.0001), ...)` + `atan()` zero guards.
  - Cook-Torrance GGX PBR lighting + tangent normal mapping + ACES filmic tone map + double-sided normal flip.
  - Procedural actions: `Idle` breathing, `Strike` lunge, `Guard` crouch + shield dome, `Ascend` levitation spin, tap lightning ripple.
  - Glowing circular rune pedestal + 72 additive storm ember particles + wireframe topology overlay.
  - 3 lighting moods: `Storm`, `Forge`, `Studio`.
  - Smooth orbit drag with momentum, pinch-zoom, single-tap haptic surge, double-tap reset.
- Custom adaptive launcher icon (`#0A1324` corner-matched background + crowned storm helm foreground).
- Local Google Fonts via `font-util`: `Cinzel`, `Plus Jakarta Sans`, `JetBrains Mono`.
- Real OkHttp **Sync Latest from HF_3d** inside `InspectorSheet.kt` (validates glTF header, saves to `filesDir/synced_models/`).
- Active synced model pair automatically surfaces in the top `EngineSwitchPill`.

### E. Open_Asset Private Vault & Auto-Cleanup System
- Proprietary All Rights Reserved legal suite (`LICENSE`, `COPYRIGHT.md`, `NOTICE`, `CONTRIBUTING.md`, `SECURITY.md`).
- Headless CPU software renderer (`scripts/render_preview.py`) producing 4-angle `preview.jpg` contact sheets credited to `© 2026 Tamal Mitra`.
- Proprietary sync + safe 24h cleanup engine (`scripts/vault_sync.py`) stored **privately** inside `Open_Asset`.
- Safety rule: deletes from `HF_3d` ONLY when `age >= 24h` (verified via `fetch-depth: 0` git commit timestamp) AND exact byte-size match exists inside `Open_Asset/assets/<name>/`.
- Push cooldown: `25` seconds between automated git pushes.

## 3. Verified Asset Benchmarks
| Asset | Engine | Size | Verts | Tris | Open Edges | Black Tris | Notes |
|---|---|---:|---:|---:|---:|---:|---|
| `1000978019` (Storm Knight) | SF3D | 1,135,220 B | 14,637 | 17,000 | 0 | 0 | 512×512 PNG color+normal, `m=0.22`, `r=0.48` |
| `1000978019` (Storm Knight) | TripoSR | 520,404 B | 9,977 | 19,975 | 0 | — | Vertex color, `m=0.0`, `r=0.80` |
| `oak_tree` | SF3D | 2,544,424 B | 41,593 | 41,592 | 0 | 0 | Healed 1,209 black tris; sat `0.444->0.610`, `r=0.913` |
| `chair_sf3d` (deleted on HF_3d) | SF3D | 949,612 B | 12,927 | 20,028 | 0 | 0 | Healed 139 black tris |
| `cat_sf3d` (deleted on HF_3d) | SF3D | 976,440 B | 12,549 | 20,140 | 0 | 0 | Healed 107 black tris |
| `mmorpg_crystal_rock` | SF3D | 1,502,880 B | 21,392 | 32,110 | 0 | 0 | Healed 214 black tris; sat `0.277->0.369`, `m=0.22`, `r=0.51`, `56.8s`. **Visual: GREAT** — crisp cyan crystals & mossy rock, zero holes, slightly simpler back face. |
| `mmorpg_treasure_chest` | SF3D | 1,948,128 B | 26,558 | 42,297 | 3 | 0 | Healed 331 black tris; sat `0.402->0.541`, `m=0.22`, `r=0.54`, `56.9s`. **Visual: VERY GOOD** — padlock, brass studs, handles crisp; softer back, lid fused closed, matte brass. |
| `mmorpg_health_potion` | SF3D | 1,451,248 B | 20,302 | 27,858 | 0 | 0 | Healed 331 black tris; sat `0.561->0.672`, `m=0.22`, `r=0.48`, `56.6s`. **Visual: MIXED/WEAK** — opaque red plastic (no glass), tilted stance, and **visible shoulder punch-through holes** caused by white specular glare. |
| `mmorpg_battle_axe` | SF3D | 692,104 B | 6,408 | 8,400 | 0 | 0 | Healed 119 black tris; sat `0.231->0.322`, `m=0.22`, `r=0.48`, `95.4s`. **Visual: GOOD** — surprisingly sharp double blades, rune trim, thin edge profile; slight wavy facets & matte steel. |

## 4. Known Issues & Next Verified Fixes
- `scripts/render_preview.py` camera labels are rotated ~180° relative to SF3D front (`BACK` panel currently shows the true front face, `FRONT` panel shows the rear face). Fix yaw offset (`+180°`) on next script update.
- SF3D exports `alphaMode="OPAQUE"` and bright white reflections on transparent glass can punch real holes into upper flask shoulders (`mmorpg_health_potion`). Avoid glossy glass props or paint them matte.
- SF3D warm CPU batch throughput confirmed: `~95s` first model (cold init), `~56-57s` per subsequent model.
- `VAULT_TOKEN` live & verified: `wb-in/HF_3d` workflow `Vault Sync & 24h Cleanup` (run `51916756742`) automatically backed up all 4 MMORPG assets and rendered `preview.jpg` contact sheets for all 6 asset folders.

## 5. Automated HD Projection & Agent Onboarding (2026-12-26)
- Proprietary v3 HD texture projection deployed to `scripts/project_texture.py` (`--tex-size 1024`, default `mirror=False`, opt-in `--mirror` for symmetrical flat weapons, edge+NCC matching with `150°–210°` SF3D prior, bounded per-channel color transfer, aspect-safe secondary PBR downscaling, negated pitch on `BACK` preview panel, 5-panel `hd_compare.jpg`).
- Fixed `scripts/render_preview.py` 180° camera flip (`FRONT=180°`, `HERO 3/4=218°`, `RIGHT=270°`, `BACK=0°`).
- Upgraded `scripts/vault_sync.py` with `--project-hd` integration, per-asset `mirrorBack` metadata control (auto-seeded `true` only for symmetrical weapon keywords), and HD preview generation.
- Added complete AI agent operating manual at `.internal/AGENTS.md` (mirrored as minimal public-safe `AGENTS.md` inside `wb-in/HF_3d`).

### Live End-to-End Verification (`51927458947` + `51927845669`)
- Added public-safe `AGENTS.md` to `wb-in/HF_3d` (`5a8c3cd`) pointing authorized agents to private `wb-in/Open_Asset/.internal/AGENTS.md`.
- Generated **`mmorpg_runic_hammer`** via SF3D (`51927458947`, `82.2s`): `646.5 KB` raw (`5,972` verts / `8,788` tris, `1` component, `open_edges=0`, `signed_vol=+0.01440`, `black_tris 116 -> 0`, `62,413` gutter px).
- Automatic `Vault Sync & 24h Cleanup` (`51927845669`) installed `opencv-python-headless` + `trimesh` automatically and **HD-upgraded ALL 7 vault assets** to `*_sf3d_hd.glb` (`1024×1024`) + `hd_compare.jpg` + fixed 180° `preview.jpg`!
- `mmorpg_runic_hammer_sf3d_hd.glb`: `1,194,668 B`, `yaw=180 pitch=-8 IoU=0.97 match=0.41 mirror=True OK`. Visual verdict: **GREAT** chunky shape, dark forged steel, gold bands, wood/leather grip on front & back; small cyan runes slightly soft/speckled at `1024` (use `2048` for hero weapons if extra rune sharpness needed).

### Goblin King End-to-End Test (Actions-Only Token Verified)
- **`goblin_king`** (`c145807`, SF3D `51930062741`, Vault Sync `51930504175`): dispatched **live using the restricted Actions-Only token** (`actions=write`, `contents=read`).
- Raw `goblin_king_sf3d.glb`: `1,610,780 B` | HD `goblin_king_sf3d_hd.glb`: `2,314,292 B` (`23,300` verts / `29,250` tris, `yaw=180 pitch=0 IoU=0.91 match=0.33 mirror=False OK`).
- Visual verdict: **EXCELLENT MMORPG boss character** — crisp grinning face, amber eyes, gold crown, bronze pauldrons, spiked mace, rich crimson cape on **BACK with zero face mirroring**! Minor softness on crown tips & tight clearance where mace crosses front of knees.

### Pipeline Upgrade: TripoSR Removed + Headless Blender Auto-Polish (2026-12-26)
- Removed TripoSR completely from `wb-in/HF_3d` (`3276df9` + deleted `.github/workflows/local-cpu-3d.yml`). Backup `1000978019.glb` (`520,404 B`) remains preserved in `Open_Asset/assets/1000978019/`.
- Added proprietary `scripts/blender_polish.py` (welds doubles, removes `<0.5%` micro-islands, recalculates outward normals, UV-preserving decimate `<=15,000` tris, smooth shading, centers X/Z & plants floor at `Y=0`, clamps PBR factors, writes `*_sf3d_game.glb`).
- Wired automatically into `scripts/vault_sync.py` (default ON, `apt-get` installs Blender on Ubuntu CI, `blender_limit=6` backlog cap per run, prioritized hero assets first).

### Blender Auto-Polish v2 & Smooth Preview Verification (`6582fc2` + `52048149310` -> `f395088`)
- Fixed critical v1 bug in `scripts/blender_polish.py` where UV-seam splits caused `_remove_tiny_islands` to delete real mesh chunks (7.5–30.8% loss on v1).
- Upgraded `blender_polish.py` to **v2**: quantized 3D position-based shell connectivity (`bm.verts/faces.index_update()`), `min_island_ratio=0.002`, `max_drop_ratio=0.05` safety cap, `delimit={'UV'}` on `DECIMATE`, custom split-normal clearing after decimation, `polishVersion=2` flag.
- Upgraded `scripts/render_preview.py` from flat per-triangle centroid polygons to a **pure NumPy orthographic z-buffer rasterizer** with position-welded smooth vertex normals and bilinear UV texture sampling (zero extra apt deps).
- Updated `scripts/vault_sync.py` to auto re-polish models with `polishVersion < 2` and log `shells` + `droppedTris`.
- **Live verified (`52048149310`, `completed/success`, commit `f395088`):** all 6 priority assets polished with **`0` dropped islands / `0` dropped tris** and visually verified crisp & hole-free:
  - `goblin_king_sf3d_game.glb`: `29,250 -> 15,000 tris`, `shells=1`, `0` dropped, `1,776,808 B`. **Visual: EXCELLENT.**
  - `mmorpg_treasure_chest_sf3d_game.glb`: `42,297 -> 15,000 tris`, `shells=1`, `0` dropped, `1,902,040 B`. **Visual: EXCELLENT.**
  - `oak_tree_sf3d_game.glb`: `41,592 -> 15,000 tris`, `shells=2`, `0` dropped, `2,370,776 B`. **Visual: EXCELLENT.**
  - `mmorpg_runic_hammer_sf3d_game.glb`: `8,788 -> 8,788 tris`, `shells=1`, `0` dropped, `1,133,748 B`. **Visual: EXCELLENT.**
  - `mmorpg_battle_axe_sf3d_game.glb`: `8,400 -> 8,400 tris`, `shells=1`, `0` dropped, `1,302,536 B`. **Visual: EXCELLENT.**
  - `mmorpg_crystal_rock_sf3d_game.glb`: `32,110 -> 14,999 tris`, `shells=1`, `0` dropped, `1,590,292 B`. **Visual: EXCELLENT.**
- Note: remaining 15 older vault assets will auto-polish in batches of `6` on future `vault-sync.yml` runs (daily cron or manual dispatch).

### Blender AO Baking (v3) & `gltfpack` v1.3 Mobile Compression (`b1e138e` + `52049634710` -> `52984a9`)
- Added gentle **Cycles CPU Ambient Occlusion baking** (`ShaderNodeAmbientOcclusion` -> `EMIT`, `str=0.35`, `512px`, `margin=6`, safe fallback) directly inside `scripts/blender_polish.py` (`polishVersion=3`).
- Added official **Meshoptimizer `gltfpack` v1.3** (`-cc -tw -tq color 8 -tq normal 10 -kn -km`) inside `scripts/vault_sync.py`, saving a **separate** `*_sf3d_mobile.glb` next to universal `*_sf3d_game.glb` (simple viewers keep using `*_sf3d_game.glb`, Unity/Godot/Unreal/Three.js can use `*_sf3d_mobile.glb`).
- **Live verified (`52049634710`, `completed/success`, commit `52984a9`)** across all 6 priority assets (`0` dropped pieces, all 6 previews visually verified clean & richer depth):
  - `goblin_king`: `2,100 KB -> 347 KB` (**6.1× smaller**), `AO mean=0.37` (atlas gutter included)
  - `mmorpg_treasure_chest`: `2,218 KB -> 377 KB` (**5.9× smaller**), `AO mean=0.50`
  - `oak_tree`: `2,700 KB -> 484 KB` (**5.6× smaller**), `AO mean=0.39`
  - `mmorpg_runic_hammer`: `1,399 KB -> 216 KB` (**6.5× smaller**), `AO mean=0.31`
  - `mmorpg_battle_axe`: `1,572 KB -> 247 KB` (**6.3× smaller**), `AO mean=0.32`
  - `mmorpg_crystal_rock`: `1,907 KB -> 317 KB` (**6.0× smaller**), `AO mean=0.36`
- Note: `aoMean` averages over the whole UV image including empty `0.0` gutter pixels; visible surface islands have natural gentle crevice shading with zero black seams.

### Full Hands-Free End-to-End Test: `fantasy_dragon` (`10b6ff3` -> `52051831483` -> auto `52052257949` -> `3195334`)
- Generated clean white-background MMORPG `fantasy_dragon.png` (`853 KB`) and uploaded to `wb-in/HF_3d/input/` (`10b6ff3`).
- Dispatched `local-cpu-sf3d.yml` (`52051831483`, `completed/success`).
- **`Vault Sync & 24h Cleanup` (`52052257949`, `workflow_run`) auto-triggered hands-free**, bypassed the 6-model backlog limit via `sf3d_updated=True`, and generated all 4 tiers + smooth preview + `hd_compare.jpg`:
  - `fantasy_dragon_sf3d.glb`: `1,414,304 B`
  - `fantasy_dragon_sf3d_hd.glb`: `2,085,812 B` (`1024×1024`, `yaw=180 pitch=-8 IoU=0.80 match=0.37 mirror=False OK`)
  - `fantasy_dragon_sf3d_game.glb`: `2,008,852 B` (`26,614 -> 14,998 tris`, `shells=1`, `0` dropped, `AO OK mean=0.31 str=0.35`, grounded `Y=0.0`)
  - `fantasy_dragon_sf3d_mobile.glb`: `332,144 B` (**`324 KB`, `6.0×` smaller!**)
- **Visual verdict: EXCELLENT MMORPG boss** — fierce amber eyes, bronze horns, gold belly plates, armor chest plate, crisp crimson wings, clean non-mirrored back, zero holes. Minor flaw: small pale white-bleed patch at the inner curl of the tail tip near the left wing. Static mesh (0 bones/animations).

### Option A: 6-View Turnaround Sheet Splitter & Multi-View HD Projector (`15eed48` + `173ccd3` -> `52054557617` / auto `52054905983` -> `8b948d4`)
- Added `scripts/split_turnaround.py` (4×2 landscape grid detector/splitter extracting `front`, `left`, `right`, `back`, `top`, `bottom` PNGs + `views_split.jpg`, stripping labels & divider lines).
- Added `scripts/project_multiview.py` (auto-tests orientation for `left`/`right`/`top`/`bottom` against actual silhouette IoU so swapped labels never invert; fuses all accepted views into `1024×1024` texture).
- Wired into `scripts/vault_sync.py` (auto-detects turnaround sheets, saves `views/` + `views_split.jpg`, runs multiview HD before Blender v3 + AO + `gltfpack` mobile).
- Added `crop_turnaround_front()` inside `wb-in/HF_3d/run_sf3d_cpu.py` so uploading one `*_sheet.png` automatically feeds only the clean `FRONT` panel to SF3D.
- Added `docs/turnaround_demo.png` + full Option A upload instructions & prompt to both `wb-in/HF_3d/README.md` (removed stale TripoSR docs) and `wb-in/Open_Asset/README.md`.
- **Live verified on user's 4×2 dragon sheet (`dragon_mv_sheet.png`, `52054557617` -> auto `52054905983` -> `8b948d4`):**
  - `views_split.jpg`: **10/10 spotless** — all 6 clean white-background views extracted with labels/dividers removed.
  - Multi-view fusion: `front=0.80` (OK), `back=0.78` (OK); `left=0.38`, `right=0.37`, `top=0.21`, `bottom=0.21` **safely skipped** because SF3D reconstructed the wide-wingspread front view as a thin flat slab (`depth=0.21` vs `width=0.97`, no long tail/hind legs).
  - `dragon_mv_sheet_sf3d_game.glb`: `12,676 tris`, `0` dropped, AO OK (`1,586,388 B`); `dragon_mv_sheet_sf3d_mobile.glb`: `276,928 B` (**5.7× smaller**).
  - Minor defect logged: `hd_compare.jpg` from `project_multiview.py` shows dark seam speckling from `uvp` / `base_tex` gutter sampling (real `preview.jpg` is smooth).
  - Key lesson: SF3D handles compact tucked poses (`fantasy_dragon`) far better than wide straight-on wing spreads; true multi-view shape fusion needs a GPU model (e.g. Hunyuan3D-2 MV).
