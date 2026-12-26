# Changelog (Private)

**© 2026 Tamal Mitra — All Rights Reserved.**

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
