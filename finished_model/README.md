# Finished Models — Upgraded Game-Ready PBR Collection (`34 / 35`)

![Master PBR Gallery](GALLERY.jpg)

## Collection Summary
- **Completed & Verified:** `34 / 35` assets (with embedded PBR textures, baked high→low normals & AO, clean UVs, centered bottom pivots, GLB verified)
- **Total Triangles:** `11,880,322` → **`368,993`** (**-96.9%** reduction)
- **Total GLB Size:** `203.9 MB` raw clay → **`112.2 MB`** textured PBR
- **Multi-View Image Efficiency:** Only **`9` image-generation calls total** for all 25 creatures (packed `3×4` exact grey-clay orthographic grids = 12 pixel-aligned views per call!), plus **`0` image calls** for `treasure_chest_mv_sheet`, `scout_mech_mv_sheet`, and all 7 weapons/shields.
- **Skipped Honestly (`1`):** `03_oak_treant` — raw Hunyuan3D mesh had blobby/melted crown foliage and thin fused twig legs unsuitable for clean automated texturing.

## Asset Table

| Asset | Mode | Raw Tris | Finished Tris | GLB Size | Tex Res | Emissive | Preview |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [`01_goblin_raider`](01_goblin_raider/) | `mv4` | 345,751 | **11,999** (-96.5%) | 3.10 MB | 1024x1024 | No | [Before/After](01_goblin_raider/screenshots/01_before_after.png) |
| [`02_mossy_stone_troll`](02_mossy_stone_troll/) | `mv4` | 475,146 | **12,000** (-97.5%) | 3.32 MB | 1024x1024 | No | [Before/After](02_mossy_stone_troll/screenshots/01_before_after.png) |
| [`04_crimson_imp`](04_crimson_imp/) | `mv4` | 313,504 | **12,000** (-96.2%) | 2.77 MB | 1024x1024 | No | [Before/After](04_crimson_imp/screenshots/01_before_after.png) |
| [`05_skeleton_soldier`](05_skeleton_soldier/) | `mv4` | 376,956 | **11,999** (-96.8%) | 3.47 MB | 1024x1024 | No | [Before/After](05_skeleton_soldier/screenshots/01_before_after.png) |
| [`06_lich_mage`](06_lich_mage/) | `mv4` | 699,946 | **11,998** (-98.3%) | 3.19 MB | 1024x1024 | No | [Before/After](06_lich_mage/screenshots/01_before_after.png) |
| [`07_stone_gargoyle`](07_stone_gargoyle/) | `mv4` | 468,598 | **12,000** (-97.4%) | 3.41 MB | 1024x1024 | No | [Before/After](07_stone_gargoyle/screenshots/01_before_after.png) |
| [`08_death_knight`](08_death_knight/) | `mv4` | 382,870 | **12,000** (-96.9%) | 3.34 MB | 1024x1024 | No | [Before/After](08_death_knight/screenshots/01_before_after.png) |
| [`09_magma_golem`](09_magma_golem/) | `mv4` | 463,384 | **12,000** (-97.4%) | 3.56 MB | 1024x1024 | Yes | [Before/After](09_magma_golem/screenshots/01_before_after.png) |
| [`10_frost_yeti`](10_frost_yeti/) | `mv4` | 547,214 | **12,000** (-97.8%) | 3.84 MB | 1024x1024 | Yes | [Before/After](10_frost_yeti/screenshots/01_before_after.png) |
| [`11_obsidian_demon_lord`](11_obsidian_demon_lord/) | `mv4` | 357,064 | **12,000** (-96.6%) | 3.24 MB | 1024x1024 | No | [Before/After](11_obsidian_demon_lord/screenshots/01_before_after.png) |
| [`12_spider_queen`](12_spider_queen/) | `mv4` | 428,599 | **12,000** (-97.2%) | 3.24 MB | 1024x1024 | No | [Before/After](12_spider_queen/screenshots/01_before_after.png) |
| [`13_dire_wolf`](13_dire_wolf/) | `mv4` | 425,906 | **12,000** (-97.2%) | 3.33 MB | 1024x1024 | No | [Before/After](13_dire_wolf/screenshots/01_before_after.png) |
| [`14_wild_boar`](14_wild_boar/) | `mv4` | 459,787 | **12,000** (-97.4%) | 3.19 MB | 1024x1024 | No | [Before/After](14_wild_boar/screenshots/01_before_after.png) |
| [`15_royal_stag`](15_royal_stag/) | `mv4` | 185,958 | **12,000** (-93.5%) | 2.89 MB | 1024x1024 | No | [Before/After](15_royal_stag/screenshots/01_before_after.png) |
| [`16_grizzly_bear`](16_grizzly_bear/) | `mv4` | 607,524 | **12,000** (-98.0%) | 3.09 MB | 1024x1024 | No | [Before/After](16_grizzly_bear/screenshots/01_before_after.png) |
| [`17_armored_warhorse`](17_armored_warhorse/) | `mv4` | 371,878 | **12,000** (-96.8%) | 3.30 MB | 1024x1024 | No | [Before/After](17_armored_warhorse/screenshots/01_before_after.png) |
| [`18_desert_camel`](18_desert_camel/) | `mv4` | 354,286 | **12,000** (-96.6%) | 3.14 MB | 1024x1024 | No | [Before/After](18_desert_camel/screenshots/01_before_after.png) |
| [`19_armored_war_rhino`](19_armored_war_rhino/) | `mv4` | 381,592 | **12,000** (-96.9%) | 3.20 MB | 1024x1024 | No | [Before/After](19_armored_war_rhino/screenshots/01_before_after.png) |
| [`20_golden_griffin`](20_golden_griffin/) | `mv4` | 464,304 | **11,999** (-97.4%) | 3.46 MB | 1024x1024 | No | [Before/After](20_golden_griffin/screenshots/01_before_after.png) |
| [`21_crystal_slime`](21_crystal_slime/) | `mv4` | 488,624 | **12,000** (-97.5%) | 2.98 MB | 1024x1024 | Yes | [Before/After](21_crystal_slime/screenshots/01_before_after.png) |
| [`22_mushroom_sprite`](22_mushroom_sprite/) | `mv4` | 495,930 | **12,000** (-97.6%) | 2.56 MB | 1024x1024 | No | [Before/After](22_mushroom_sprite/screenshots/01_before_after.png) |
| [`23_baby_red_wyvern`](23_baby_red_wyvern/) | `mv4` | 311,884 | **11,999** (-96.2%) | 3.18 MB | 1024x1024 | No | [Before/After](23_baby_red_wyvern/screenshots/01_before_after.png) |
| [`24_golden_phoenix_owl`](24_golden_phoenix_owl/) | `mv4` | 195,934 | **12,000** (-93.9%) | 3.45 MB | 1024x1024 | No | [Before/After](24_golden_phoenix_owl/screenshots/01_before_after.png) |
| [`25_double_battle_axe`](25_double_battle_axe/) | `sym` | 66,976 | **5,000** (-92.5%) | 2.51 MB | 1024x1024 | No | [Before/After](25_double_battle_axe/screenshots/01_before_after.png) |
| [`26_spiked_warhammer`](26_spiked_warhammer/) | `sym` | 87,504 | **5,000** (-94.3%) | 3.07 MB | 1024x1024 | No | [Before/After](26_spiked_warhammer/screenshots/01_before_after.png) |
| [`27_golden_scimitar`](27_golden_scimitar/) | `sym` | 49,908 | **5,000** (-90.0%) | 1.37 MB | 1024x1024 | No | [Before/After](27_golden_scimitar/screenshots/01_before_after.png) |
| [`28_steel_halberd`](28_steel_halberd/) | `sym` | 45,384 | **5,000** (-89.0%) | 1.16 MB | 1024x1024 | No | [Before/After](28_steel_halberd/screenshots/01_before_after.png) |
| [`dragon_single_demo`](dragon_single_demo/) | `mv4` | 263,060 | **15,000** (-94.3%) | 3.18 MB | 1024x1024 | No | [Before/After](dragon_single_demo/screenshots/01_before_after.png) |
| [`mmorpg_arcane_staff`](mmorpg_arcane_staff/) | `sym` | 83,026 | **5,000** (-94.0%) | 3.50 MB | 1024x1024 | Yes | [Before/After](mmorpg_arcane_staff/screenshots/01_before_after.png) |
| [`mmorpg_greatsword`](mmorpg_greatsword/) | `sym` | 49,440 | **5,000** (-89.9%) | 1.92 MB | 1024x1024 | Yes | [Before/After](mmorpg_greatsword/screenshots/01_before_after.png) |
| [`mmorpg_knight_armor`](mmorpg_knight_armor/) | `mv4` | 475,712 | **12,000** (-97.5%) | 3.67 MB | 1024x1024 | No | [Before/After](mmorpg_knight_armor/screenshots/01_before_after.png) |
| [`mmorpg_royal_shield`](mmorpg_royal_shield/) | `sym` | 216,759 | **7,999** (-96.3%) | 2.63 MB | 1024x1024 | No | [Before/After](mmorpg_royal_shield/screenshots/01_before_after.png) |
| [`scout_mech_mv_sheet`](scout_mech_mv_sheet/) | `mv6` | 373,284 | **14,000** (-96.2%) | 5.88 MB | 1536x1536 | No | [Before/After](scout_mech_mv_sheet/screenshots/01_before_after.png) |
| [`treasure_chest_mv_sheet`](treasure_chest_mv_sheet/) | `mv6` | 566,630 | **14,000** (-97.5%) | 9.08 MB | 2048x2048 | No | [Before/After](treasure_chest_mv_sheet/screenshots/01_before_after.png) |

## Honest Notes & Limitations
- Static/prop **decimated triangle topology** (excellent for props, weapons, statues, and LODs; not deformable quad retopology for complex facial/joint rigging).
- `05_skeleton_soldier` retains a thin crescent ground-shadow flake attached to its right boot from the original raw Hunyuan3D mesh.
- `06_lich_mage`, `07_stone_gargoyle`, and `08_death_knight` retain their sculpted circular tabletop bases from the raw meshes.
- `13_dire_wolf` has slightly soft muzzle detail on the straight-on front view due to its angled 3/4 head pose.
- `03_oak_treant` was intentionally skipped due to deformed/blobby raw mesh geometry.