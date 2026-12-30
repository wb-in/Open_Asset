# Elven Nature Goddess Statue (`elven_goddess_statue`)

Game-ready 3D statue prop constructed in Blender 4.2.23 LTS from the provided 3-view orthographic turnaround sheet (front, right side profile, back).

## Specifications

| Property | Value |
|---|---|
| **Dimensions (W × D × H)** | `1.28 m × 1.26 m × 3.20 m` (Y-up, grounded at `Y = 0.000`) |
| **Visual Mesh (`elven_goddess_statue.glb`)** | `47,999` tris (`41,944` exported verts w/ UVs & tangents), `8.35 MB` |
| **Collider Mesh (`elven_goddess_statue_collider.glb`)** | `1,400` tris (simplified closed shell for physics blocking) |
| **PBR Material** | Single `2048 × 2048` material (`doubleSided: false`) |
| **Texture Maps** | `albedo.jpg` / `albedo.png` (sRGB), `normal.png` (OpenGL `+Y`), `orm.png` (`R=AO`, `G=Roughness`, `B=Metallic`), `ao.png` |
| **Roughness Tuning** | Limestone `0.83`, moss crevices `0.89–0.92`, sprout leaves `0.74`, smooth stone orb `0.32`, metallic `0.0` |
| **Interaction Anchor** | Empty node `INT_Statue_Shrine` positioned in front of the plinth for shrine/blessing prompts |
| **Khronos `gltf-validator`** | Visual GLB: `0 errors, 0 warnings` (`1 info`: empty anchor node) · Collider GLB: `0 errors, 0 warnings` |

## Package Contents

- `elven_goddess_statue.glb` — Final PBR asset with embedded 2K textures, tangents, and `INT_Statue_Shrine` anchor
- `elven_goddess_statue_collider.glb` — Low-poly physics collision mesh
- `albedo.png` / `albedo.jpg` — 2048×2048 weathered mossy limestone color map (occlusion-checked 4-way projection blended onto seamless 3D base)
- `normal.png` — 2048×2048 tangent-space OpenGL (`+Y`) normal map (baked HP→LP + subtle stone grain)
- `orm.png` — Packed glTF ORM texture (`R=Cycles AO`, `G=Roughness`, `B=Metallic`)
- `ao.png` — Standalone 2048×2048 baked ambient occlusion map
- `00_ref_vs_3d_comparison.jpg` — Reference orthographic sheet vs actual exported GLB
- `01_elven_statue_6view.jpg` — 6-angle inspection turnaround rendered from the exported GLB
- `02_closeup_face_orb.png` — Close-up render of face, crown, mantle clasp, orb, and sprout
- `03_hero_render.png` — Lit 3/4 hero render

## Honest Notes & Limitations

- Built procedurally in headless Blender with multi-view occlusion-checked projection from the supplied turnaround sheet (no ZBrush or external neural mesh generator was available in this environment).
- The silhouette, plinth scroll & lotus emblem, intertwined root base, arched vine canopy with blossoms, draped back cloak, flowing hair, pointed ears, laurel crown, and orb/sprout match the turnaround proportions; fine hand-carved facial expression, intricate fabric embroidery relief, and organic bark micro-sculpting are softer than a hand-sculpted hero cinema asset or dense Hunyuan3D sculpt.
- Because the back reference view omits the upper arch canopy, back projection is intentionally masked off on the arch so the arch preserves consistent sculpted limestone shading.
