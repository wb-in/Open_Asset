# Changelog (Private)

**© 2026 Tamal Mitra — All Rights Reserved.**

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
