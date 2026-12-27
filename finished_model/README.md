# Finished Models — Upgraded Game-Ready PBR Assets

Upgraded from raw untextured Hunyuan3D meshes (`hy3d_assets/`) using headless **Blender 4.2.23 LTS** (Cycles CPU high-to-low baking) + **6-view orthographic silhouette-aligned projection painting** + **material-classified PBR maps (Wood / Dark Iron / Antique Brass)**.

## Demo Asset: `treasure_chest_mv_sheet`

![Before vs After](treasure_chest_mv_sheet/screenshots/01_before_after.png)

| Metric | Raw (`hy3d_assets/`) | Finished (`finished_model/`) |
| --- | --- | --- |
| Triangles | 566,630 | **14,000** (-97.5%) |
| Vertices | 283,313 | **6,998** |
| File Size | 9.73 MB (10,200,104 B) | **9.08 MB** (9,525,248 B, incl. 2048px PBR maps) |
| UV Unwrap | None | Clean packed `UVMap` (2048x2048) |
| Materials / Textures | None (untextured clay) | PBR Principled BSDF (Albedo, Normal, AO, Roughness, Metallic, ORM) |
| Direct 6-View Coverage | 0% | **100.0%** (front, back, left, right, top, bottom) |
| Pivot & Orientation | Inverted (hinges at -Y) | Bottom-center `(0, 0, 0)`, front (lock) at `-Y`, width `1.0 m` |

### Screenshots

#### 4-View PBR Turntable
![4-View Turntable](treasure_chest_mv_sheet/screenshots/02_turntable_4view.png)

#### Macro Close-Up (Lock Shield, Rivets, Brass & Wood Grain)
![Close-Up](treasure_chest_mv_sheet/screenshots/03_closeup_lock.png)

#### Top & Underside (All 6 Sides Painted)
![Top and Bottom](treasure_chest_mv_sheet/screenshots/04_top_and_bottom.png)

#### Baked & Generated 2048×2048 PBR Texture Maps
![Texture Maps](treasure_chest_mv_sheet/screenshots/05_texture_maps.png)

### Honest Notes / Remaining Limitations
- This asset came from a clean **6-view orthographic sheet** (`1600×900`), which is why all 6 sides painted cleanly. Single-view assets in `hy3d_assets/` (only 1 front `source.png`) will **not** achieve this back/side accuracy without a GPU multi-view painting model (e.g., Hunyuan3D-2 Paint) or manual artist work.
- The original 2D sheet drew **2 hinge straps** on the back and **3 brass straps** on the top lid while Hunyuan sculpted matching subtle ridges; minor soft blending exists around the bottom corner bracket bevels.
- Auto-decimation produces clean static/prop triangle topology (great for props, chests, weapons, statues), not deformable quad retopology for animated characters.
