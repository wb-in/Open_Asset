## 2026-12-26 — Option A: 6-View Turnaround Splitter, Multi-View HD & README Demo
- Added `scripts/split_turnaround.py`, `scripts/project_multiview.py`, and automatic sheet detection in `scripts/vault_sync.py` (`15eed48`), plus `crop_turnaround_front()` in `wb-in/HF_3d/run_sf3d_cpu.py` (`173ccd3`).
- Added `docs/turnaround_demo.png` and full Option A upload guide + Do's/Don'ts + copy-paste prompt to both `wb-in/HF_3d/README.md` (cleared stale TripoSR notes) and `wb-in/Open_Asset/README.md`.
- Verified live on `dragon_mv_sheet.png` (`52054557617` → auto `52054905983` → `8b948d4`): all 6 views extracted cleanly (`views_split.jpg`), `front=0.80` & `back=0.78` fused onto real mesh, mismatched side/top/bottom views safely skipped (`0.21–0.38`), `gltfpack` mobile copy built (`270 KB`, `5.7×` smaller).

## 2026-12-26 — New `fantasy_dragon` (First Full Hands-Free v3 Chain Proof)
- Uploaded `input/fantasy_dragon.png` (`10b6ff3`), ran `local-cpu-sf3d.yml` (`52051831483`), and verified `vault-sync.yml` (`52052257949`) **auto-triggered** and produced all tiers in `wb-in/Open_Asset/assets/fantasy_dragon/` (`3195334`): `_sf3d.glb` (`1.35 MB`), `_sf3d_hd.glb` (`1.99 MB`, `IoU=0.80`), `_sf3d_game.glb` (`1.92 MB`, `14,998` tris, `0` holes, AO baked), and `_sf3d_mobile.glb` (`324 KB`, `6.0×` smaller!).
- Visual check: **EXCELLENT** — crisp front/3/4/right/back dragon boss, clean non-mirrored back wings, minor pale spot on tail tip curl.

## 2026-12-26 — Blender AO Baking (v3) & `gltfpack` v1.3 Mobile Compression
- Upgraded `scripts/blender_polish.py` (v3, `b1e138e`) with gentle Cycles CPU Ambient Occlusion baking (`ShaderNodeAmbientOcclusion -> EMIT`, `str=0.35`, `512px`, safe fallback).
- Upgraded `scripts/vault_sync.py` with official `gltfpack` v1.3 producing separate compressed `*_sf3d_mobile.glb` files (`5.6×–6.5×` smaller with quality-8 color WebP + quality-10 normal WebP) alongside universal `*_sf3d_game.glb`.
- Verified live (`52049634710` -> `52984a9`): all 6 priority assets passed with `0` dropped pieces, clean crevice depth, and verified mobile GLBs (`216–484 KB`).

## 2026-12-26 — Blender Auto-Polish v2 (Zero Holes) & Smooth Textured Previews
- Fixed `scripts/blender_polish.py` (v2, `6582fc2`): replaced UV-index island pruning with quantized 3D position shell detection (`bm.verts/faces.index_update()`), `min_island_ratio=0.002`, and `5%` max-drop safety cap so real surface chunks are never deleted.
- Upgraded `scripts/render_preview.py` to a pure NumPy smooth UV-textured z-buffer rasterizer (eliminated flat-shaded low-poly mosaic artifacts).
- Updated `scripts/vault_sync.py` to auto re-polish any asset with `polishVersion < 2` and log shell/dropped-tri counts.
- Verified live (`52048149310` -> `f395088`): all 6 priority assets (`goblin_king`, `mmorpg_treasure_chest`, `oak_tree`, `mmorpg_runic_hammer`, `mmorpg_battle_axe`, `mmorpg_crystal_rock`) passed with **`0` dropped islands / `0` dropped tris** and visually spotless smooth previews.

## 2026-12-26 — Remove TripoSR & Add Headless Blender Auto-Polish
- Removed TripoSR from `wb-in/HF_3d` (`run_triposr_cpu.py`, `requirements-cpu.txt`, `download/1000978019.glb`, `.github/workflows/local-cpu-3d.yml`, UI buttons/filters/radios).
- Added proprietary `scripts/blender_polish.py` and wired it automatically into `scripts/vault_sync.py` (`SF3D → HD → Blender → preview.jpg`).
- Added `katana` to symmetrical weapon auto-mirror list.

# Changelog (Private)

**© 2026 Tamal Mitra — All Rights Reserved.**

## 2026-12-26 — Goblin King Built End-to-End via Actions-Only Token
- Generated clean white-background `goblin_king.png` (`805,112 B`), uploaded (`c145807`, `[skip-triposr]`), and triggered `local-cpu-sf3d.yml` (`51930062741`) **using the restricted Actions-Only token**.
- Automatic `Vault Sync & 24h Cleanup` (`51930504175`) archived raw + generated `goblin_king_sf3d_hd.glb` (`2.21 MB`, `29,250` tris, `IoU=0.91`, `mirror=False`) + `hd_compare.jpg` + `preview.jpg` (catalog total = `8`).
- Visual check: **BEST character result yet** — clean royal crimson back cape, zero mirrored face, crisp front/side/3/4 silhouette.

## 2026-12-26 — Live `mmorpg_runic_hammer` & Full 7-Asset Auto-HD Rollout
- Committed public-safe `AGENTS.md` + `input/mmorpg_runic_hammer.png` (`[skip-triposr]`) to `wb-in/HF_3d` (`5a8c3cd`).
- Built `mmorpg_runic_hammer_sf3d.glb` via SF3D (`51927458947`, `646.5 KB`, `8,788` tris, `open_edges=0`, `black_tris 116 -> 0`, `82.2s`).
- Verified automatic `Vault Sync & 24h Cleanup` (`51927845669`) live: auto-installed HD deps and generated `*_sf3d_hd.glb` + `hd_compare.jpg` + fixed 180° `preview.jpg` for **all 7 assets** (`1000978019`, `oak_tree`, `mmorpg_battle_axe` w/ `mirror=True`, `mmorpg_crystal_rock`, `mmorpg_health_potion`, `mmorpg_treasure_chest`, `mmorpg_runic_hammer` `IoU=0.97 mirror=True`).

## 2026-12-26 — AI Agent Setup & Automated HD Texture Pipeline
- Added proprietary AI Agent Operating Manual (`.internal/AGENTS.md`) covering architecture, privacy, legal credit, asset prompt standards, SF3D workflow settings, HD projection rules, and verified benchmarks.
- Added hardened proprietary `scripts/project_texture.py` (v3 with aspect-safe PBR resize, fixed `BACK` pitch, `--compare-out`, default `mirror=False`).
- Fixed `scripts/render_preview.py` 180° flipped `FRONT`/`BACK` camera labels.
- Upgraded `scripts/vault_sync.py` to run `--project-hd` automatically on SF3D assets, record `hdModel`/`hdCompareFile`/`hdStatus`/`mirrorBack`, and render `preview.jpg` from HD GLBs.

## 2026-12-26 — MMORPG 4-Asset Benchmark & Automated Vault Verified
- Generated 4 MMORPG test props on `wb-in/HF_3d` via SF3D (`deeae18`, run `51916051541`): `mmorpg_crystal_rock`, `mmorpg_treasure_chest`, `mmorpg_health_potion`, `mmorpg_battle_axe` (all healed to `0` black UV triangles; warm speed `~56–57s` per model after `95s` init).
- Verified `VAULT_TOKEN` automation live: `Vault Sync & 24h Cleanup` (run `51916756742`) automatically archived all 4 assets and rendered 4-angle `preview.jpg` contact sheets for all 6 folders inside private `wb-in/Open_Asset`.
- Visual inspection verdict: **Crystal Rock (GREAT)**, **Treasure Chest (VERY GOOD — fused lid & matte brass)**, **Battle Axe (GOOD — sharp double blades, surprisingly clean thin profile)**, **Health Potion (MIXED/WEAK — opaque painted glass, tilted, and glare-induced shoulder holes)**.
- Logged minor bug: `scripts/render_preview.py` camera labels are rotated ~180° relative to SF3D front (`BACK` shows front face).

## 2026-12-25 — Vault Setup & Oak Tree Generation
- Replaced GPL v3 template in `wb-in/Open_Asset` with strict Proprietary All Rights Reserved license & full professional repo docs (`LICENSE`, `COPYRIGHT.md`, `NOTICE`, `CONTRIBUTING.md`, `SECURITY.md`, `README.md`).
- Added private project continuity memory (`.internal/PROJECT_MEMORY.md`, `CHANGELOG.md`, `ROADMAP.md`).
- Added proprietary headless 4-angle `preview.jpg` renderer (`scripts/render_preview.py`) and auto-backup + safe 24h cleanup engine (`scripts/vault_sync.py`).
- Generated `oak_tree_sf3d.glb` on `wb-in/HF_3d` (`ba4599e`); healer repaired `1,209 -> 0` black UV triangles automatically (`0` open edges).
- Archived `1000978019` (Storm Knight SF3D + TripoSR + source PNG) and `oak_tree` (SF3D + source PNG) into `Open_Asset/assets/`.
- Added `wb-in/HF_3d/.github/workflows/vault-sync.yml` for automatic vault backup, `preview.jpg` rendering, and safe 24h cleanup (with 25s push cooldown).

## 2026-12-24 — Storm Knight Android App & Permanent SF3D UV Healer
- Built **Storm Knight** native OpenGL ES 2.0 Android app (`com.aistudio.stormknight.qvrtbx`) bundling both latest Storm Knight models with live `HF_3d` sync.
- Committed permanent `_heal_unbaked_uv_triangles` + 8-pass `_dilate_uv_gutters_u8` fix to `wb-in/HF_3d/run_sf3d_cpu.py` (`083127c`).
- Healed live `chair_sf3d.glb` (`385f2a4`) and `cat_sf3d.glb` (`8c13f58`).
