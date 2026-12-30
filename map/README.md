# Sunlit Frontier — Open-World Mobile MMORPG Map (`map/`)

Clean, mobile-ready, PBR-repaired 3-section open-world map created from the 3 raw models in `wb-in/hy_hq3d` (`assets/` untouched).

## Before vs After

| Section | Raw Size / Tris | Output Size / Tris | Collider | glTF Validator |
| :--- | :--- | :--- | :--- | :--- |
| **01 Ancient Temple Ruins** | `91.46 MB` / `1,495,048` tris | **`12.08 MB`** / `55,000` tris | `0.32 MB` (`~3.2k` tris) | **0 err / 0 warn** |
| **02 Forest Camp Crossroads** | `90.61 MB` / `1,499,748` tris | **`10.93 MB`** / `50,000` tris | `0.41 MB` (`~3.2k` tris) | **0 err / 0 warn** |
| **03 Watchtower Outpost & Gate** | `90.53 MB` / `1,496,322` tris *(46% missing index bytes, 89.1% black PNG -> magenta)* | **`11.41 MB`** / `55,000` tris *(fully reconstructed + re-textured)* | `0.05 MB` (`~3.2k` tris) | **0 err / 0 warn** |
| **Stitched Master Map** | `272.60 MB` / `4.49M` tris | **`34.54 MB`** / `160,136` tris | `0.79 MB` | **0 err / 0 warn** |

### Key Fixes Applied
- **Watchtower (`22bcf620`) Forensics & Full Recovery:** Found two zeroed-out byte holes inside the raw GLB (`8.26 MB` of triangle indices missing + `12.58 MB` of albedo PNG missing). All `899,902` vertex positions & normals were intact — rebuilt the complete watertight diorama via Screened Poisson (`depth=9`), flipped upright, decimated to `55k` tris, baked fresh `2048×2048` HP→LP OpenGL (`+Y`) normals & Cycles AO, and re-textured with a cohesive 360° stylized PBR base blended with occlusion-checked orthographic projection from the concept art (zero sky bleed, zero magenta, zero black holes).
- **Mobile PBR Cleanup (All 3 Sections):** Removed Hunyuan's `KHR_materials_specular: { specularColorFactor: [2, 2, 2] }` oily plastic bug, enabled back-face culling, normalized all meshes to real-world scale (`28.0 m` footprint per section, `glTF Y-up`, base at `Y = 0`), packed `2048×2048` **`ORM`** maps (`R=AO` wired to glTF `occlusionTexture`, `G=roughness`, `B=binary metallic`), clamped non-metal sRGB `[28..238]`, gave water `roughness = 0.08`, and normalized all `NORMAL`/`TANGENT` vectors (**0 errors, 0 warnings** in Khronos `gltf-validator`).
- **Stitched Open-World Map & 19 Interactive Anchors:** `open_world_3section_map.glb` connects **Forest Camp Crossroads** → **Ancient Temple Ruins** (north) and **Watchtower Outpost & Gate** (east) via textured cobblestone-and-earth road bridges with earthy cliff sides. All 19 raycast-grounded `INT_*` / `SPAWN_*` nodes are embedded inside both standalone section GLBs and the master map, plus listed in `map_layout.json`.

## Folder Layout
```text
map/
├── open_world_3section_map.glb       # Stitched 3-section map + 2 bridges + 19 INT_* markers
├── open_world_collider.glb           # Low-poly walkable collision proxy for entire map
├── map_layout.json                   # Coordinates, bounds, spawns, roads, all 19 markers
├── README.md                         # Integration guide
├── sections/
│   ├── 01_ancient_temple_ruins/      # Standalone GLB + collider + 2K PNG maps
│   ├── 02_forest_camp_crossroads/    # Standalone GLB + collider + 2K PNG maps
│   └── 03_watchtower_outpost_gate/   # Standalone GLB + collider + 2K PNG maps
├── textures/                         # Seamless road bridge PBR maps
└── screenshots/                      # Before/after, 4-views, hero, reverse, top-down markers
```

## Quick Engine Integration
- **Unity (URP / glTFast):** Import section GLBs or `open_world_3section_map.glb`, attach `MeshCollider` to `*_collider.glb`, and bind interaction triggers to `INT_*` / `SPAWN_*` transforms (or `map_layout.json`).
- **Godot 4:** Drop GLBs in directly; use `*_collider.glb` for `StaticBody3D` / `NavigationRegion3D` and attach `Area3D` zones to `INT_*` `Node3D`s.
- **Unreal Engine 5:** Import via Interchange/glTF (`100 cm/unit`), use `*_collider.glb` for collision/NavMesh, and read `map_layout.json` to spawn Blueprint interactables.
- **Three.js / WebGL:** Load via `GLTFLoader` and bind proximity/click handlers to nodes starting with `INT_`.
