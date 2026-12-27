# Finished Production-Ready 3D Assets (`finished_model/`)

Upgraded **206 / 207** raw untextured Hunyuan3D assets from `hy3d_assets/` into game-ready PBR `.glb` models with baked normal maps, ambient occlusion, metallic/roughness (ORM) maps, emissive maps where applicable, and studio turnaround screenshots.

![Batch 3 Gallery (46 New Assets)](GALLERY_BATCH3.jpg)

*(Full galleries: [`GALLERY_BATCH2.jpg`](GALLERY_BATCH2.jpg) and combined [`GALLERY.jpg`](GALLERY.jpg).)*

## Summary Totals (All 206 Completed Assets)

- **Completed assets:** 206 / 207 (Batch 1: 34, Batch 2: 126, Batch 3: 46)
- **Skipped:** `03_oak_treant` (raw mesh had melted crown foliage and thin fused twig legs unsuitable for automated projection)
- **Total triangles:** 83,321,388 -> **2,002,133** (**-97.6%**)
- **Total GLB size:** 1431.2 MB -> **373.0 MB**
- **Image API efficiency:** 40 packed clay-guided multi-view sheet calls total across all 206 models (zero API calls for 61 symmetrical weapons, firearms, shields, trees, ruins, turnaround sheets, and radial props)

## Folder Contents (per asset)

- `<asset_id>_finished.glb` — Game-ready glTF 2.0 binary with embedded PBR textures (`baseColor`, `metallicRoughness` ORM, `normal`, `occlusion`, plus `emissive` on glowing models)
- `textures/` — Individual PNG maps (`albedo.png`, `normal.png`, `ao.png`, `roughness.png`, `metallic.png`, `orm.png`, optional `emissive.png`)
- `screenshots/01_before_after.png` — Side-by-side raw clay vs finished PBR render
- `screenshots/02_turntable_4view.png` — 4-view PBR turntable (`FRONT`, `RIGHT`, `BACK`, `LEFT`)
- `report.json` — Exact triangle count, file size, mode, style, and view silhouette IoU metrics

## Complete Asset Index

| Asset ID | Batch | Mode | Style | Raw Tris | Finished Tris | Reduction | Raw MB | Finished MB | Emissive |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | :---: |
| [`01_goblin_raider`](01_goblin_raider/) | 1 | `mv4` | `default` | 345,751 | 11,999 | -96.5% | 5.94 | 3.10 | No |
| [`02_mossy_stone_troll`](02_mossy_stone_troll/) | 1 | `mv4` | `default` | 475,146 | 12,000 | -97.5% | 8.16 | 3.32 | No |
| [`04_crimson_imp`](04_crimson_imp/) | 1 | `mv4` | `default` | 313,504 | 12,000 | -96.2% | 5.38 | 2.77 | No |
| [`05_skeleton_soldier`](05_skeleton_soldier/) | 1 | `mv4` | `default` | 376,956 | 11,999 | -96.8% | 6.47 | 3.47 | No |
| [`06_lich_mage`](06_lich_mage/) | 1 | `mv4` | `default` | 699,946 | 11,998 | -98.3% | 12.01 | 3.19 | No |
| [`07_stone_gargoyle`](07_stone_gargoyle/) | 1 | `mv4` | `default` | 468,598 | 12,000 | -97.4% | 8.04 | 3.41 | No |
| [`08_death_knight`](08_death_knight/) | 1 | `mv4` | `default` | 382,870 | 12,000 | -96.9% | 6.57 | 3.34 | No |
| [`09_magma_golem`](09_magma_golem/) | 1 | `mv4` | `lava` | 463,384 | 12,000 | -97.4% | 7.96 | 3.56 | Yes |
| [`10_frost_yeti`](10_frost_yeti/) | 1 | `mv4` | `crystal` | 547,214 | 12,000 | -97.8% | 9.39 | 3.84 | Yes |
| [`11_obsidian_demon_lord`](11_obsidian_demon_lord/) | 1 | `mv4` | `default` | 357,064 | 12,000 | -96.6% | 6.13 | 3.24 | No |
| [`12_spider_queen`](12_spider_queen/) | 1 | `mv4` | `default` | 428,599 | 12,000 | -97.2% | 7.36 | 3.24 | No |
| [`13_dire_wolf`](13_dire_wolf/) | 1 | `mv4` | `default` | 425,906 | 12,000 | -97.2% | 7.30 | 3.33 | No |
| [`14_wild_boar`](14_wild_boar/) | 1 | `mv4` | `default` | 459,787 | 12,000 | -97.4% | 7.89 | 3.19 | No |
| [`15_royal_stag`](15_royal_stag/) | 1 | `mv4` | `default` | 185,958 | 12,000 | -93.5% | 3.19 | 2.89 | No |
| [`16_grizzly_bear`](16_grizzly_bear/) | 1 | `mv4` | `default` | 607,524 | 12,000 | -98.0% | 10.43 | 3.09 | No |
| [`17_armored_warhorse`](17_armored_warhorse/) | 1 | `mv4` | `default` | 371,878 | 12,000 | -96.8% | 6.38 | 3.30 | No |
| [`18_desert_camel`](18_desert_camel/) | 1 | `mv4` | `default` | 354,286 | 12,000 | -96.6% | 6.08 | 3.14 | No |
| [`19_armored_war_rhino`](19_armored_war_rhino/) | 1 | `mv4` | `default` | 381,592 | 12,000 | -96.9% | 6.55 | 3.20 | No |
| [`20_golden_griffin`](20_golden_griffin/) | 1 | `mv4` | `default` | 464,304 | 11,999 | -97.4% | 7.97 | 3.46 | No |
| [`21_crystal_slime`](21_crystal_slime/) | 1 | `mv4` | `crystal` | 488,624 | 12,000 | -97.5% | 8.39 | 2.98 | Yes |
| [`22_mushroom_sprite`](22_mushroom_sprite/) | 1 | `mv4` | `default` | 495,930 | 12,000 | -97.6% | 8.51 | 2.56 | No |
| [`23_baby_red_wyvern`](23_baby_red_wyvern/) | 1 | `mv4` | `default` | 311,884 | 11,999 | -96.2% | 5.35 | 3.18 | No |
| [`24_golden_phoenix_owl`](24_golden_phoenix_owl/) | 1 | `mv4` | `default` | 195,934 | 12,000 | -93.9% | 3.36 | 3.45 | No |
| [`25_double_battle_axe`](25_double_battle_axe/) | 1 | `sym` | `weapon` | 66,976 | 5,000 | -92.5% | 1.15 | 2.51 | No |
| [`26_spiked_warhammer`](26_spiked_warhammer/) | 1 | `sym` | `weapon` | 87,504 | 5,000 | -94.3% | 1.50 | 3.07 | No |
| [`27_golden_scimitar`](27_golden_scimitar/) | 1 | `sym` | `weapon` | 49,908 | 5,000 | -90.0% | 0.86 | 1.37 | No |
| [`28_steel_halberd`](28_steel_halberd/) | 1 | `sym` | `weapon` | 45,384 | 5,000 | -89.0% | 0.78 | 1.16 | No |
| [`dragon_single_demo`](dragon_single_demo/) | 1 | `mv4` | `default` | 263,060 | 15,000 | -94.3% | 4.52 | 3.18 | No |
| [`mmorpg_arcane_staff`](mmorpg_arcane_staff/) | 1 | `sym` | `weapon` | 83,026 | 5,000 | -94.0% | 1.43 | 3.50 | Yes |
| [`mmorpg_greatsword`](mmorpg_greatsword/) | 1 | `sym` | `weapon` | 49,440 | 5,000 | -89.9% | 0.85 | 1.92 | Yes |
| [`mmorpg_knight_armor`](mmorpg_knight_armor/) | 1 | `mv4` | `default` | 475,712 | 12,000 | -97.5% | 8.17 | 3.67 | No |
| [`mmorpg_royal_shield`](mmorpg_royal_shield/) | 1 | `sym` | `weapon` | 216,759 | 7,999 | -96.3% | 3.72 | 2.63 | No |
| [`scout_mech_mv_sheet`](scout_mech_mv_sheet/) | 1 | `mv6` | `mech` | 373,284 | 14,000 | -96.2% | 6.41 | 5.88 | No |
| [`treasure_chest_mv_sheet`](treasure_chest_mv_sheet/) | 1 | `` | `standard` | 566,630 | 14,000 | -97.5% | 9.73 | 9.08 | No |
| [`145_tactical_assault_rifle`](145_tactical_assault_rifle/) | 2 | `sym` | `weapon` | 117,570 | 6,000 | -94.9% | 2.02 | 1.42 | No |
| [`146_heavy_pump_shotgun`](146_heavy_pump_shotgun/) | 2 | `sym` | `weapon` | 76,192 | 6,000 | -92.1% | 1.31 | 1.46 | No |
| [`147_chrome_revolver_pistol`](147_chrome_revolver_pistol/) | 2 | `sym` | `metal` | 158,002 | 5,998 | -96.2% | 2.71 | 1.61 | No |
| [`148_compact_submachine_gun`](148_compact_submachine_gun/) | 2 | `sym` | `weapon` | 105,102 | 6,000 | -94.3% | 1.81 | 1.53 | No |
| [`149_plasma_pulse_rifle`](149_plasma_pulse_rifle/) | 2 | `sym` | `plasma` | 123,860 | 6,000 | -95.2% | 2.13 | 1.81 | Yes |
| [`150_heavy_railgun_cannon`](150_heavy_railgun_cannon/) | 2 | `sym` | `plasma` | 117,874 | 6,000 | -94.9% | 2.03 | 1.55 | No |
| [`151_retro_ray_blaster`](151_retro_ray_blaster/) | 2 | `sym` | `plasma` | 205,530 | 6,000 | -97.1% | 3.53 | 1.53 | No |
| [`152_triple_barrel_minigun`](152_triple_barrel_minigun/) | 2 | `sym` | `metal` | 233,468 | 8,000 | -96.6% | 4.01 | 1.73 | No |
| [`172_village_banner_teal`](172_village_banner_teal/) | 2 | `sym` | `standard` | 49,193 | 4,999 | -89.8% | 0.85 | 1.00 | No |
| [`176_tavern_wooden_mug`](176_tavern_wooden_mug/) | 2 | `sym` | `standard` | 768,582 | 6,000 | -99.2% | 13.20 | 1.42 | No |
| [`29_elven_recurve_bow`](29_elven_recurve_bow/) | 2 | `sym` | `gold` | 55,454 | 5,000 | -91.0% | 0.95 | 1.48 | No |
| [`41_frost_dagger`](41_frost_dagger/) | 2 | `sym` | `crystal` | 61,270 | 5,000 | -91.8% | 1.05 | 1.50 | Yes |
| [`43_flanged_mace`](43_flanged_mace/) | 2 | `sym` | `weapon` | 86,516 | 5,000 | -94.2% | 1.49 | 1.41 | No |
| [`44_druid_scythe`](44_druid_scythe/) | 2 | `sym` | `organic` | 68,040 | 5,000 | -92.7% | 1.17 | 0.99 | No |
| [`75_golden_seraph_wings`](75_golden_seraph_wings/) | 2 | `sym` | `gold` | 189,306 | 7,000 | -96.3% | 3.25 | 1.29 | No |
| [`78_emerald_dragon_amulet`](78_emerald_dragon_amulet/) | 2 | `sym` | `gold` | 290,920 | 6,000 | -97.9% | 5.00 | 1.19 | No |
| [`153_frag_hand_grenade`](153_frag_hand_grenade/) | 2 | `radial` | `weapon` | 362,502 | 5,000 | -98.6% | 6.23 | 1.40 | No |
| [`154_round_iron_bomb`](154_round_iron_bomb/) | 2 | `radial` | `metal` | 396,921 | 4,999 | -98.7% | 6.82 | 1.43 | No |
| [`155_scifi_plasma_grenade`](155_scifi_plasma_grenade/) | 2 | `radial` | `plasma` | 428,372 | 6,000 | -98.6% | 7.36 | 1.85 | Yes |
| [`157_naval_spiked_mine`](157_naval_spiked_mine/) | 2 | `radial` | `metal` | 381,598 | 6,000 | -98.4% | 6.56 | 1.56 | No |
| [`160_land_mine_disc`](160_land_mine_disc/) | 2 | `radial` | `weapon` | 319,210 | 5,000 | -98.4% | 5.48 | 1.36 | No |
| [`168_wooden_supply_crate`](168_wooden_supply_crate/) | 2 | `radial` | `standard` | 709,226 | 5,999 | -99.2% | 12.18 | 1.59 | No |
| [`184_healing_waypoint_pillar`](184_healing_waypoint_pillar/) | 2 | `radial` | `crystal` | 390,585 | 7,999 | -98.0% | 6.71 | 1.74 | Yes |
| [`32_tavern_lantern`](32_tavern_lantern/) | 2 | `radial` | `lava` | 329,838 | 7,000 | -97.9% | 5.67 | 1.25 | Yes |
| [`33_health_potion`](33_health_potion/) | 2 | `radial` | `glass` | 401,774 | 6,000 | -98.5% | 6.90 | 1.52 | Yes |
| [`34_blue_mana_flask`](34_blue_mana_flask/) | 2 | `radial` | `glass` | 261,212 | 6,000 | -97.7% | 4.49 | 1.77 | Yes |
| [`35_royal_gold_crown`](35_royal_gold_crown/) | 2 | `radial` | `gold` | 433,734 | 8,000 | -98.2% | 7.45 | 1.45 | No |
| [`36_gold_coin_sack`](36_gold_coin_sack/) | 2 | `radial` | `standard` | 587,022 | 6,999 | -98.8% | 10.09 | 1.23 | No |
| [`39_medieval_camp_tent`](39_medieval_camp_tent/) | 2 | `radial` | `standard` | 421,960 | 7,998 | -98.1% | 7.25 | 1.19 | No |
| [`40_iron_fire_brazier`](40_iron_fire_brazier/) | 2 | `radial` | `metal` | 386,844 | 6,998 | -98.2% | 6.65 | 1.48 | No |
| [`81_ancient_oak_tree`](81_ancient_oak_tree/) | 2 | `radial` | `organic` | 1,462,395 | 14,999 | -99.0% | 25.10 | 1.05 | No |
| [`82_desert_cactus_rock`](82_desert_cactus_rock/) | 2 | `radial` | `organic` | 252,738 | 7,000 | -97.2% | 4.34 | 1.72 | No |
| [`83_glowing_crystal_cluster`](83_glowing_crystal_cluster/) | 2 | `radial` | `crystal` | 466,494 | 8,000 | -98.3% | 8.02 | 1.37 | Yes |
| [`84_mossy_ruin_pillar`](84_mossy_ruin_pillar/) | 2 | `radial` | `standard` | 286,326 | 7,000 | -97.6% | 4.92 | 1.49 | No |
| [`86_stone_watchtower`](86_stone_watchtower/) | 2 | `radial` | `standard` | 541,108 | 10,000 | -98.2% | 9.30 | 1.61 | No |
| [`100_werewolf_alpha`](100_werewolf_alpha/) | 2 | `mv4` | `organic` | 462,056 | 12,000 | -97.4% | 7.94 | 1.22 | No |
| [`101_forest_unicorn`](101_forest_unicorn/) | 2 | `mv4` | `organic` | 253,828 | 12,000 | -95.3% | 4.36 | 1.74 | No |
| [`102_ice_wyrm_drake`](102_ice_wyrm_drake/) | 2 | `mv4` | `crystal` | 417,140 | 12,000 | -97.1% | 7.17 | 1.80 | Yes |
| [`103_coral_reef_turtle`](103_coral_reef_turtle/) | 2 | `mv4` | `organic` | 380,442 | 12,000 | -96.8% | 6.54 | 1.55 | No |
| [`104_shadow_panther`](104_shadow_panther/) | 2 | `mv4` | `organic` | 210,408 | 10,000 | -95.2% | 3.62 | 1.53 | No |
| [`105_horned_fire_demon`](105_horned_fire_demon/) | 2 | `mv4` | `lava` | 422,876 | 12,000 | -97.2% | 7.27 | 1.49 | Yes |
| [`106_pit_fiend_colossus`](106_pit_fiend_colossus/) | 2 | `mv4` | `lava` | 437,678 | 12,000 | -97.3% | 7.52 | 1.48 | Yes |
| [`107_hellhound_beast`](107_hellhound_beast/) | 2 | `mv4` | `lava` | 366,976 | 11,999 | -96.7% | 6.31 | 1.70 | Yes |
| [`108_void_demon_wraith`](108_void_demon_wraith/) | 2 | `mv4` | `plasma` | 248,614 | 12,000 | -95.2% | 4.27 | 1.63 | Yes |
| [`109_mummy_guardian`](109_mummy_guardian/) | 2 | `mv4` | `standard` | 212,182 | 10,000 | -95.3% | 3.65 | 1.66 | No |
| [`110_plague_zombie_brute`](110_plague_zombie_brute/) | 2 | `mv4` | `organic` | 429,056 | 12,000 | -97.2% | 7.37 | 1.40 | No |
| [`111_bone_behemoth`](111_bone_behemoth/) | 2 | `mv4` | `standard` | 483,077 | 11,999 | -97.5% | 8.30 | 1.28 | No |
| [`112_mimic_chest_monster`](112_mimic_chest_monster/) | 2 | `mv4` | `standard` | 864,028 | 12,000 | -98.6% | 14.85 | 1.28 | No |
| [`113_high_elf_archer`](113_high_elf_archer/) | 2 | `mv4` | `standard` | 228,688 | 12,000 | -94.8% | 3.93 | 1.55 | No |
| [`114_dwarf_smith_warrior`](114_dwarf_smith_warrior/) | 2 | `mv4` | `standard` | 386,182 | 12,000 | -96.9% | 6.64 | 1.49 | No |
| [`115_orc_berserker`](115_orc_berserker/) | 2 | `mv4` | `standard` | 407,058 | 12,000 | -97.1% | 7.00 | 1.40 | No |
| [`116_gnome_tinkerer`](116_gnome_tinkerer/) | 2 | `mv4` | `standard` | 321,688 | 12,000 | -96.3% | 5.53 | 1.59 | No |
| [`117_minotaur_champion`](117_minotaur_champion/) | 2 | `mv4` | `standard` | 401,924 | 12,000 | -97.0% | 6.91 | 1.51 | No |
| [`118_lizardfolk_shaman`](118_lizardfolk_shaman/) | 2 | `mv4` | `organic` | 266,068 | 12,000 | -95.5% | 4.57 | 1.74 | No |
| [`119_catfolk_rogue`](119_catfolk_rogue/) | 2 | `mv4` | `standard` | 283,530 | 12,000 | -95.8% | 4.87 | 1.50 | No |
| [`120_bearfolk_paladin`](120_bearfolk_paladin/) | 2 | `mv4` | `metal` | 336,018 | 12,000 | -96.4% | 5.77 | 1.53 | No |
| [`121_grey_alien_trooper`](121_grey_alien_trooper/) | 2 | `mv4` | `metal` | 152,762 | 10,000 | -93.5% | 2.62 | 1.87 | No |
| [`122_insectoid_mantis_warrior`](122_insectoid_mantis_warrior/) | 2 | `mv4` | `organic` | 269,830 | 12,000 | -95.6% | 4.64 | 1.64 | No |
| [`123_crystalline_golem_folk`](123_crystalline_golem_folk/) | 2 | `mv4` | `crystal` | 225,054 | 12,000 | -94.7% | 3.87 | 2.01 | Yes |
| [`124_cyborg_mercenary`](124_cyborg_mercenary/) | 2 | `mv4` | `metal` | 203,922 | 12,000 | -94.1% | 3.50 | 1.75 | No |
| [`125_angel_sentinel`](125_angel_sentinel/) | 2 | `mv4` | `gold` | 411,764 | 12,000 | -97.1% | 7.07 | 1.43 | No |
| [`126_dark_elf_assassin`](126_dark_elf_assassin/) | 2 | `mv4` | `standard` | 282,476 | 12,000 | -95.8% | 4.85 | 1.69 | No |
| [`127_frogfolk_monk`](127_frogfolk_monk/) | 2 | `mv4` | `organic` | 276,736 | 12,000 | -95.7% | 4.76 | 1.61 | No |
| [`128_djinn_genie_lord`](128_djinn_genie_lord/) | 2 | `mv4` | `plasma` | 215,410 | 12,000 | -94.4% | 3.70 | 1.83 | Yes |
| [`129_retro_sports_coupe`](129_retro_sports_coupe/) | 2 | `mv4` | `vehicle` | 212,332 | 12,000 | -94.3% | 3.65 | 1.81 | No |
| [`130_offroad_utility_jeep`](130_offroad_utility_jeep/) | 2 | `mv4` | `vehicle` | 499,934 | 12,000 | -97.6% | 8.59 | 1.45 | No |
| [`131_armored_cyber_sedan`](131_armored_cyber_sedan/) | 2 | `mv4` | `vehicle` | 227,550 | 12,000 | -94.7% | 3.91 | 1.74 | No |
| [`132_heavy_cargo_pickup`](132_heavy_cargo_pickup/) | 2 | `mv4` | `vehicle` | 429,354 | 12,000 | -97.2% | 7.38 | 1.31 | No |
| [`133_armored_battle_tank`](133_armored_battle_tank/) | 2 | `mv4` | `metal` | 632,385 | 13,999 | -97.8% | 10.86 | 1.23 | No |
| [`134_sci_fi_hover_bike`](134_sci_fi_hover_bike/) | 2 | `mv4` | `vehicle` | 314,092 | 12,000 | -96.2% | 5.40 | 1.65 | No |
| [`135_tactical_humvee_apc`](135_tactical_humvee_apc/) | 2 | `mv4` | `vehicle` | 559,367 | 11,999 | -97.9% | 9.61 | 1.44 | No |
| [`136_heavy_combat_helicopter`](136_heavy_combat_helicopter/) | 2 | `mv4` | `metal` | 453,110 | 14,998 | -96.7% | 7.79 | 1.73 | No |
| [`137_white_service_android`](137_white_service_android/) | 2 | `mv4` | `metal` | 160,492 | 12,000 | -92.5% | 2.76 | 1.98 | No |
| [`138_industrial_loader_mech`](138_industrial_loader_mech/) | 2 | `mv4` | `metal` | 520,704 | 14,000 | -97.3% | 8.95 | 1.28 | No |
| [`139_rusty_scrap_automaton`](139_rusty_scrap_automaton/) | 2 | `mv4` | `metal` | 299,484 | 12,000 | -96.0% | 5.15 | 1.58 | No |
| [`140_stealth_combat_bot`](140_stealth_combat_bot/) | 2 | `mv4` | `metal` | 284,684 | 12,000 | -95.8% | 4.89 | 1.63 | No |
| [`141_spider_sentry_tank`](141_spider_sentry_tank/) | 2 | `mv4` | `metal` | 510,246 | 12,000 | -97.6% | 8.77 | 1.46 | No |
| [`142_floating_sphere_drone`](142_floating_sphere_drone/) | 2 | `mv4` | `plasma` | 376,752 | 7,998 | -97.9% | 6.47 | 1.50 | Yes |
| [`143_quad_rotor_cargo_drone`](143_quad_rotor_cargo_drone/) | 2 | `mv4` | `metal` | 315,974 | 14,000 | -95.6% | 5.43 | 1.62 | No |
| [`144_robotic_guard_dog`](144_robotic_guard_dog/) | 2 | `mv4` | `metal` | 431,218 | 12,000 | -97.2% | 7.41 | 1.83 | No |
| [`156_dynamite_bundle`](156_dynamite_bundle/) | 2 | `mv4` | `standard` | 423,110 | 6,000 | -98.6% | 7.27 | 1.45 | No |
| [`158_c4_satchel_charge`](158_c4_satchel_charge/) | 2 | `mv4` | `weapon` | 246,766 | 6,000 | -97.6% | 4.24 | 1.74 | No |
| [`159_rpg_rocket_missile`](159_rpg_rocket_missile/) | 2 | `mv4` | `metal` | 193,320 | 6,000 | -96.9% | 3.32 | 1.73 | No |
| [`164_general_merchant_house`](164_general_merchant_house/) | 2 | `mv4` | `standard` | 502,698 | 12,000 | -97.6% | 8.64 | 1.85 | No |
| [`180_ruin_fallen_column_steps`](180_ruin_fallen_column_steps/) | 2 | `mv4` | `standard` | 316,110 | 7,000 | -97.8% | 5.43 | 1.70 | No |
| [`30_leather_arrow_quiver`](30_leather_arrow_quiver/) | 2 | `mv4` | `standard` | 243,966 | 7,000 | -97.1% | 4.19 | 1.50 | No |
| [`31_rune_spellbook`](31_rune_spellbook/) | 2 | `mv4` | `gold` | 320,458 | 7,000 | -97.8% | 5.51 | 1.69 | No |
| [`37_wooden_ale_barrel`](37_wooden_ale_barrel/) | 2 | `mv4` | `standard` | 516,630 | 7,000 | -98.6% | 8.88 | 1.49 | No |
| [`38_healing_shrine_statue`](38_healing_shrine_statue/) | 2 | `mv4` | `standard` | 518,881 | 9,999 | -98.1% | 8.91 | 1.20 | No |
| [`42_dwarven_crossbow`](42_dwarven_crossbow/) | 2 | `mv4` | `weapon` | 190,364 | 7,000 | -96.3% | 3.27 | 1.81 | No |
| [`85_medieval_stone_cottage`](85_medieval_stone_cottage/) | 2 | `mv4` | `organic` | 557,364 | 12,000 | -97.8% | 9.58 | 1.61 | No |
| [`87_desert_adobe_house`](87_desert_adobe_house/) | 2 | `mv4` | `standard` | 532,226 | 12,000 | -97.7% | 9.14 | 1.73 | No |
| [`45_dragonscale_chestplate`](45_dragonscale_chestplate/) | 2 | `mv4` | `gold` | 479,620 | 8,000 | -98.3% | 8.24 | 1.34 | No |
| [`46_ranger_leather_brigandine`](46_ranger_leather_brigandine/) | 2 | `mv4` | `standard` | 574,068 | 8,000 | -98.6% | 9.86 | 1.14 | No |
| [`47_paladin_plate_cuirass`](47_paladin_plate_cuirass/) | 2 | `mv4` | `gold` | 479,578 | 8,000 | -98.3% | 8.24 | 1.11 | No |
| [`48_bone_necromancer_cuirass`](48_bone_necromancer_cuirass/) | 2 | `mv4` | `standard` | 669,684 | 8,000 | -98.8% | 11.51 | 1.05 | No |
| [`49_archmage_velvet_robe`](49_archmage_velvet_robe/) | 2 | `mv4` | `gold` | 598,272 | 8,000 | -98.7% | 10.28 | 1.27 | No |
| [`50_elven_forest_tunic`](50_elven_forest_tunic/) | 2 | `mv4` | `standard` | 381,514 | 7,998 | -97.9% | 6.56 | 1.39 | No |
| [`51_noble_royal_doublet`](51_noble_royal_doublet/) | 2 | `mv4` | `gold` | 617,052 | 7,999 | -98.7% | 10.60 | 1.15 | No |
| [`52_shadow_assassin_coat`](52_shadow_assassin_coat/) | 2 | `mv4` | `standard` | 394,886 | 8,000 | -98.0% | 6.79 | 1.21 | No |
| [`53_steel_plate_gauntlet`](53_steel_plate_gauntlet/) | 2 | `mv4` | `metal` | 264,748 | 7,000 | -97.4% | 4.55 | 1.84 | No |
| [`54_assassin_leather_glove`](54_assassin_leather_glove/) | 2 | `mv4` | `standard` | 277,524 | 7,000 | -97.5% | 4.77 | 1.42 | No |
| [`55_frost_mage_mitt`](55_frost_mage_mitt/) | 2 | `mv4` | `crystal` | 268,978 | 7,000 | -97.4% | 4.62 | 1.72 | Yes |
| [`56_obsidian_claw_gauntlet`](56_obsidian_claw_gauntlet/) | 2 | `mv4` | `lava` | 271,052 | 7,000 | -97.4% | 4.66 | 1.66 | Yes |
| [`57_knight_plate_greave_boot`](57_knight_plate_greave_boot/) | 2 | `mv4` | `metal` | 344,658 | 7,000 | -98.0% | 5.92 | 1.61 | No |
| [`58_ranger_cuffed_leather_boot`](58_ranger_cuffed_leather_boot/) | 2 | `mv4` | `standard` | 399,286 | 6,998 | -98.2% | 6.86 | 1.49 | No |
| [`59_arcane_silk_slipper`](59_arcane_silk_slipper/) | 2 | `mv4` | `gold` | 479,618 | 7,000 | -98.5% | 8.24 | 1.51 | No |
| [`60_fur_lined_nordic_boot`](60_fur_lined_nordic_boot/) | 2 | `mv4` | `standard` | 520,018 | 7,000 | -98.7% | 8.94 | 1.26 | No |
| [`61_winged_valkyrie_helm`](61_winged_valkyrie_helm/) | 2 | `mv4` | `gold` | 481,419 | 7,999 | -98.3% | 8.27 | 1.35 | No |
| [`62_wizard_pointed_hat`](62_wizard_pointed_hat/) | 2 | `mv4` | `standard` | 425,162 | 6,998 | -98.4% | 7.31 | 1.32 | No |
| [`63_viking_horned_helmet`](63_viking_horned_helmet/) | 2 | `mv4` | `metal` | 446,612 | 7,998 | -98.2% | 7.67 | 1.49 | No |
| [`64_plague_doctor_mask_hat`](64_plague_doctor_mask_hat/) | 2 | `mv4` | `standard` | 439,509 | 8,000 | -98.2% | 7.55 | 1.54 | No |
| [`65_champion_gold_belt`](65_champion_gold_belt/) | 2 | `mv4` | `gold` | 319,852 | 7,000 | -97.8% | 5.50 | 1.34 | No |
| [`66_alchemist_potion_belt`](66_alchemist_potion_belt/) | 2 | `mv4` | `standard` | 448,367 | 7,999 | -98.2% | 7.70 | 1.35 | No |
| [`67_iron_chain_war_belt`](67_iron_chain_war_belt/) | 2 | `mv4` | `metal` | 415,001 | 6,999 | -98.3% | 7.13 | 1.40 | No |
| [`68_ranger_leather_sash_belt`](68_ranger_leather_sash_belt/) | 2 | `mv4` | `standard` | 340,130 | 7,000 | -97.9% | 5.84 | 1.40 | No |
| [`69_steel_knight_cuisses`](69_steel_knight_cuisses/) | 2 | `mv4` | `metal` | 218,660 | 8,000 | -96.3% | 3.76 | 1.90 | No |
| [`70_studded_leather_trousers`](70_studded_leather_trousers/) | 2 | `mv4` | `standard` | 209,538 | 8,000 | -96.2% | 3.60 | 1.67 | No |
| [`71_royal_embroidered_leggings`](71_royal_embroidered_leggings/) | 2 | `mv4` | `gold` | 208,886 | 8,000 | -96.2% | 3.59 | 1.58 | No |
| [`72_barbarian_fur_kilt_pants`](72_barbarian_fur_kilt_pants/) | 2 | `mv4` | `standard` | 295,532 | 8,000 | -97.3% | 5.08 | 1.53 | No |
| [`73_crimson_royal_cape`](73_crimson_royal_cape/) | 2 | `mv4` | `organic` | 863,528 | 8,999 | -99.0% | 14.83 | 0.83 | No |
| [`74_adventurer_leather_backpack`](74_adventurer_leather_backpack/) | 2 | `mv4` | `standard` | 514,546 | 8,000 | -98.4% | 8.84 | 1.50 | No |
| [`76_alchemist_boiler_pack`](76_alchemist_boiler_pack/) | 2 | `mv4` | `metal` | 554,282 | 8,000 | -98.6% | 9.52 | 1.60 | No |
| [`77_ruby_signet_ring`](77_ruby_signet_ring/) | 2 | `mv4` | `gold` | 456,254 | 6,000 | -98.7% | 7.84 | 1.37 | No |
| [`79_lion_plate_pauldron`](79_lion_plate_pauldron/) | 2 | `mv4` | `metal` | 452,252 | 7,998 | -98.2% | 7.77 | 1.59 | No |
| [`80_steel_spiked_bracer`](80_steel_spiked_bracer/) | 2 | `mv4` | `metal` | 700,836 | 7,000 | -99.0% | 12.04 | 1.21 | No |
| [`171_guild_banner_red`](171_guild_banner_red/) | 3 | `sym` | `standard` | 54,634 | 5,000 | -90.8% | 0.94 | 1.29 | No |
| [`178_ruin_stone_arch`](178_ruin_stone_arch/) | 3 | `sym` | `organic` | 255,188 | 7,000 | -97.3% | 4.38 | 1.22 | No |
| [`173_shrine_mossy_floor_slab`](173_shrine_mossy_floor_slab/) | 3 | `top_radial` | `organic` | 255,426 | 6,000 | -97.7% | 4.39 | 1.21 | No |
| [`179_central_rune_altar`](179_central_rune_altar/) | 3 | `top_radial` | `crystal` | 502,258 | 8,000 | -98.4% | 8.63 | 1.61 | Yes |
| [`167_tavern_oak_barrel`](167_tavern_oak_barrel/) | 3 | `radial` | `standard` | 564,352 | 7,000 | -98.8% | 9.70 | 1.37 | No |
| [`170_stone_campfire_pit`](170_stone_campfire_pit/) | 3 | `radial` | `organic` | 511,012 | 8,000 | -98.4% | 8.78 | 1.14 | No |
| [`174_ruin_column_tall`](174_ruin_column_tall/) | 3 | `radial` | `organic` | 155,800 | 6,000 | -96.1% | 2.68 | 1.82 | No |
| [`175_ruin_column_short`](175_ruin_column_short/) | 3 | `radial` | `organic` | 300,610 | 6,000 | -98.0% | 5.16 | 1.50 | No |
| [`177_ruin_column_medium_vines`](177_ruin_column_medium_vines/) | 3 | `radial` | `organic` | 223,316 | 7,000 | -96.9% | 3.84 | 1.66 | No |
| [`182_celestial_stone_temple`](182_celestial_stone_temple/) | 3 | `radial` | `organic` | 701,439 | 13,999 | -98.0% | 12.05 | 1.15 | No |
| [`185_windswept_pine_tree`](185_windswept_pine_tree/) | 3 | `radial` | `organic` | 788,356 | 13,999 | -98.2% | 13.54 | 0.96 | No |
| [`186_golden_ginkgo_tree`](186_golden_ginkgo_tree/) | 3 | `radial` | `organic` | 1,358,141 | 36,051 | -97.3% | 23.26 | 2.60 | No |
| [`187_cherry_blossom_tree`](187_cherry_blossom_tree/) | 3 | `radial` | `organic` | 2,396,079 | 48,135 | -98.0% | 41.07 | 3.50 | No |
| [`188_weeping_willow_tree`](188_weeping_willow_tree/) | 3 | `radial` | `organic` | 1,277,339 | 14,999 | -98.8% | 21.93 | 1.06 | No |
| [`189_giant_glow_mushroom`](189_giant_glow_mushroom/) | 3 | `radial` | `crystal` | 580,574 | 9,998 | -98.3% | 9.98 | 1.74 | Yes |
| [`190_magical_flower_bush`](190_magical_flower_bush/) | 3 | `radial` | `organic` | 1,252,994 | 14,000 | -98.9% | 21.51 | 0.93 | No |
| [`191_tall_fern_cluster`](191_tall_fern_cluster/) | 3 | `radial` | `organic` | 664,592 | 9,999 | -98.5% | 11.42 | 0.99 | No |
| [`90_fantasy_street_lamp`](90_fantasy_street_lamp/) | 3 | `radial` | `metal` | 97,830 | 7,000 | -92.8% | 1.68 | 1.92 | No |
| [`96_red_fire_hydrant`](96_red_fire_hydrant/) | 3 | `radial` | `metal` | 311,236 | 7,000 | -97.8% | 5.35 | 1.75 | No |
| [`161_inn_tavern`](161_inn_tavern/) | 3 | `mv4` | `organic` | 596,070 | 12,000 | -98.0% | 10.24 | 1.85 | No |
| [`162_blacksmith_forge`](162_blacksmith_forge/) | 3 | `mv4` | `standard` | 577,024 | 12,000 | -97.9% | 9.92 | 1.17 | No |
| [`163_alchemist_magic_shop`](163_alchemist_magic_shop/) | 3 | `mv4` | `standard` | 603,002 | 12,000 | -98.0% | 10.36 | 1.66 | No |
| [`165_rentable_cottage_a`](165_rentable_cottage_a/) | 3 | `mv4` | `organic` | 651,642 | 12,000 | -98.2% | 11.20 | 1.67 | No |
| [`166_rentable_cottage_b`](166_rentable_cottage_b/) | 3 | `mv4` | `organic` | 531,788 | 12,000 | -97.7% | 9.14 | 1.74 | No |
| [`181_wind_temple_gate`](181_wind_temple_gate/) | 3 | `mv4` | `organic` | 430,329 | 11,000 | -97.4% | 7.39 | 1.21 | No |
| [`183_mossy_fox_shrine`](183_mossy_fox_shrine/) | 3 | `mv4` | `organic` | 585,872 | 10,000 | -98.3% | 10.06 | 1.39 | No |
| [`89_wooden_stone_well`](89_wooden_stone_well/) | 3 | `mv4` | `organic` | 482,696 | 10,000 | -97.9% | 8.29 | 1.57 | No |
| [`169_rustic_wooden_bench`](169_rustic_wooden_bench/) | 3 | `mv4` | `standard` | 248,106 | 7,000 | -97.2% | 4.26 | 1.58 | No |
| [`192_lotus_lily_rock`](192_lotus_lily_rock/) | 3 | `mv4` | `organic` | 679,918 | 10,000 | -98.5% | 11.68 | 1.10 | No |
| [`91_wooden_bridge_arch`](91_wooden_bridge_arch/) | 3 | `mv4` | `organic` | 306,908 | 9,000 | -97.1% | 5.27 | 1.15 | No |
| [`92_wooden_supply_cart`](92_wooden_supply_cart/) | 3 | `mv4` | `standard` | 423,080 | 9,999 | -97.6% | 7.27 | 1.61 | No |
| [`88_scifi_bunker_pod`](88_scifi_bunker_pod/) | 3 | `mv4` | `metal` | 429,672 | 10,000 | -97.7% | 7.38 | 1.83 | No |
| [`93_concrete_jersey_barrier`](93_concrete_jersey_barrier/) | 3 | `mv4` | `standard` | 340,948 | 6,000 | -98.2% | 5.86 | 1.25 | No |
| [`94_cyber_vending_machine`](94_cyber_vending_machine/) | 3 | `mv4` | `plasma` | 470,474 | 9,000 | -98.1% | 8.08 | 1.74 | Yes |
| [`95_scifi_energy_generator`](95_scifi_energy_generator/) | 3 | `mv4` | `plasma` | 585,912 | 11,000 | -98.1% | 10.07 | 1.63 | Yes |
| [`193_jade_spirit_fox`](193_jade_spirit_fox/) | 3 | `mv4` | `organic` | 387,036 | 10,000 | -97.4% | 6.65 | 1.54 | No |
| [`194_meadow_sika_deer`](194_meadow_sika_deer/) | 3 | `mv4` | `organic` | 222,810 | 10,000 | -95.5% | 3.83 | 1.56 | No |
| [`195_songbird_finch`](195_songbird_finch/) | 3 | `mv4` | `organic` | 433,800 | 7,999 | -98.2% | 7.45 | 1.43 | No |
| [`196_emerald_swamp_frog`](196_emerald_swamp_frog/) | 3 | `mv4` | `organic` | 549,619 | 8,999 | -98.4% | 9.44 | 1.42 | No |
| [`197_golden_carp_koi`](197_golden_carp_koi/) | 3 | `mv4` | `organic` | 343,340 | 9,000 | -97.4% | 5.90 | 1.70 | No |
| [`198_mossy_forest_rabbit`](198_mossy_forest_rabbit/) | 3 | `mv4` | `organic` | 358,792 | 9,000 | -97.5% | 6.17 | 1.64 | No |
| [`199_crystal_scarab_beetle`](199_crystal_scarab_beetle/) | 3 | `mv4` | `crystal` | 350,542 | 9,000 | -97.4% | 6.02 | 1.67 | Yes |
| [`200_white_meadow_crane`](200_white_meadow_crane/) | 3 | `mv4` | `organic` | 221,057 | 9,000 | -95.9% | 3.80 | 1.67 | No |
| [`97_swamp_hydraling`](97_swamp_hydraling/) | 3 | `mv4` | `organic` | 561,955 | 11,999 | -97.9% | 9.66 | 1.60 | No |
| [`98_sand_worm_beast`](98_sand_worm_beast/) | 3 | `mv4` | `organic` | 392,082 | 11,000 | -97.2% | 6.74 | 1.64 | No |
| [`99_cyclops_brute`](99_cyclops_brute/) | 3 | `mv4` | `organic` | 440,714 | 12,000 | -97.3% | 7.57 | 1.62 | No |
