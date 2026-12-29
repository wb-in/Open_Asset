# Finished Game-Ready PBR Assets (`finished_model/`)

All **260 / 260 (100%)** Hunyuan3D source assets from `hy3d_assets/` have been cleaned, decimated, UV-unwrapped, baked (tangent-space normal + AO), painted across 360° using packed clay-guided multi-view sheets and direct orthographic projections, assigned PBR material maps (`albedo`, `normal`, `ao`, `roughness`, `metallic`, `orm`, plus `emissive` where applicable), exported as `.glb`, and rendered in Blender 4.2.23 LTS (AgX studio lighting).

## Galleries
- [Combined Gallery (`GALLERY.jpg` — all 260 models)](GALLERY.jpg)
- [Batch 4 Showcase (`GALLERY_BATCH4.jpg` — 54 new assets including `03_oak_treant`)](GALLERY_BATCH4.jpg)
- [Batch 3 Showcase (`GALLERY_BATCH3.jpg` — 46 assets)](GALLERY_BATCH3.jpg)
- [Batch 2 Showcase (`GALLERY_BATCH2.jpg` — 126 assets)](GALLERY_BATCH2.jpg)
- [Full JSON Catalog (`CATALOG.json`)](CATALOG.json)

## Collection Totals (260 Assets)
| Metric | Value |
|---|---|
| **Completed / Source** | **260 / 260 (100%)** |
| **Skipped** | **0** (`03_oak_treant` completed in Batch 4!) |
| **Total Triangles** | **110,946,670 → 2,551,042 (-97.7%)** |
| **Total GLB Size** | **1905.7 MB → 547.2 MB** |
| **Image API Calls Used** | **49 total** (Batch 1: 9, Batch 2: 24, Batch 3: 7, Batch 4: 9) |

## Batch Breakdown
- **Batch 1 (34 assets):** Initial hero characters, weapons, armor, props & creatures (`9` packed sheets).
- **Batch 2 (126 assets):** Extended medieval RPG, furniture, gear & fantasy props (`24` packed sheets).
- **Batch 3 (46 assets):** Buildings, shrines, nature trees, sci-fi props & creatures (`7` packed sheets).
- **Batch 4 (54 assets):** Guild hall, cottages, market stalls, village furniture, food, signs, forest/river biome, wildlife, vanguard hero, arcane war golem, royal knight armor, 4 `gemini_generated_image_*` assets, and **`03_oak_treant`** (`8` packed 4×4 sheets + `1` orthographic crate tile = `9` calls; `22` assets zero-API via `mv_sheet`/`sym`/`radial`/`top_radial`).

## Contents Per Asset Folder
- `<asset_id>_finished.glb` — Game-ready PBR mesh with embedded textures (note: `treasure_chest_mv_sheet` retains its original demo filename `treasure_chest_finished.glb`).
- `report.json` — Triangle counts, file sizes, reduction %, projection mode, view IoUs, emissive flag.
- `textures/` — `albedo.png`, `normal.png`, `ao.png`, `roughness.png`, `metallic.png`, `orm.png` (`R=AO, G=Roughness, B=Metallic`), and `emissive.png` where glowing elements are present.
- `screenshots/01_before_after.png` — Side-by-side raw clay vs finished PBR render.
- `screenshots/02_turntable_4view.png` — 4-view orthographic turntable (`FRONT`, `RIGHT`, `BACK`, `LEFT`).

## Honest Notes
- Exported meshes are **static decimated triangle meshes** (not hand-retopologized quad topology and not rigged/animated).
- Thin wrought-iron sign brackets (`223`–`226`) and `215_cooking_pot_stand` retain minor light edge flecks where 3/4 concept art meets narrow 3D geometry.
- The wooden crate (`gemini_generated_image_021ac14e9fc02983 (1)`) uses a crisp tri-planar orthographic box projection whose flat X-brace sits at a slight angle relative to the raw mesh's sculpted relief.
- In Batch 3, dense foliage caused Blender's decimator to stop at ~36k tris on `186_golden_ginkgo_tree` and ~48k tris on `187_cherry_blossom_tree` (darker burgundy-pink shading under AgX).
