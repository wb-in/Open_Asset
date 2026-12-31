# Open Asset CC0 Rig & Animation Library (v2.0)

A unified, **100% CC0 Public Domain**, uncompressed standard glTF 2.0 library of **57 unique rigs** and **704 live standalone animation clips** spanning **11 body-plan groups**.

Every combined rig and standalone clip is verified with:
- **Real moving keyframes** (`POSE + NLA_TRACKS`, hard binary `moving_samplers > 0` assertion — zero dead/flatlined clips)
- **Uncompressed standard glTF 2.0** (zero `EXT_meshopt_compression`, imports cleanly into Blender, Unity, Godot, Unreal, and Three.js)
- **Khronos `gltf-validator`**: `0` errors across all `57` combined rigs

## Verified CC0 Sources
- **Mesh2Motion** (`CC0 1.0`) — bird, dragon, spider, shark, snake, kaiju, fox, horse, human (127 curated combat/NPC/zombie/locomotion clips)
- **KayKit Character Packs** (`CC0 1.0`, Kay Lousberg) — Adventurer (69 live combat/RPG clips) & Skeleton Warrior (85 live undead/combat clips)
- **Quaternius** (`CC0 1.0`, via `trebeljahr/quaternius-showcase` & `J-Ponzo/gltf-universal-animation-library`) — dinosaurs (T-Rex, Velociraptor, Triceratops, Stegosaurus, Apatosaurus), animals (Wolf, Fox, Deer, Bull, Horse, Rat), enemies (Spider, Wasp, Frog, Snake), fish/aquatic (Clownfish, Dolphin, Manta Ray, Whale), mechs (George, Leela), Knight, and Universal Animation Library (42 Godot-standard clips)
- **mintdotgg/free-animated-3d-characters** (`CC0 1.0`) — android robot (20 clips)
- **Grab3D Archive** (`CC0 1.0`, `Mitra123456/grab3d-archive`) — 22 core biped/quadruped rigs covering 130 rigged archive models (note: remaining ~108 Grab3D rigged humanoids share the same 24-bone `run`/`walk` rig as `biped_humanoid_24` and `biped_villager_19`)

## Body-Plan Groups
| Group | Rigs | Example Creatures / Uses |
|---|---|---|
| `amphibian` | 1 | Frogs, toads, swamp amphibians |
| `aquatic` | 5 | Sharks, fish, koi, whales, dolphins, manta rays |
| `biped` | 8 | Humanoids, knights, mages, archers, rogues, NPCs, villagers, zombies, skeletons, orcs, goblins, trolls, demons, elves, dwarves |
| `bird` | 1 | Eagles, crows, finches, cranes, owls, phoenixes, seagulls |
| `dragon` | 1 | Dragons, wyverns, griffins, winged drakes, gargoyles |
| `insect` | 1 | Wasps, bees, hornets, flying insects |
| `mech_robot` | 3 | Mechs, loader bots, androids, automatons, sci-fi robots |
| `quadruped` | 27 | Wolves, foxes, dogs, cats, boars, bears, stags, deer, bulls, horses, camels, alpacas, rats, badgers, otters |
| `reptile_dino` | 6 | T-Rex, Velociraptor, Triceratops, Stegosaurus, Apatosaurus, Kaiju/behemoths |
| `serpent` | 2 | Snakes, sand worms, eels, hydras |
| `spider` | 2 | Spiders, arachnids, crabs, beetles, scarabs, sentry spider tanks |

## Full Rig Catalog
| Group | Rig ID | Bones | Live Clips | Source |
|---|---|---:|---:|---|
| `amphibian` | `frog_quaternius` | 28 | 4 | Quaternius / easy_enemies_pack |
| `aquatic` | `dolphin_quaternius` | 13 | 1 | Quaternius / fish_pack |
| `aquatic` | `fish_clownfish_quaternius` | 6 | 6 | Quaternius / cute_fish_pack |
| `aquatic` | `manta_ray_quaternius` | 13 | 1 | Quaternius / fish_pack |
| `aquatic` | `shark_m2m` | 33 | 6 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `aquatic` | `whale_quaternius` | 13 | 1 | Quaternius / fish_pack |
| `biped` | `biped_humanoid_24` | 24 | 2 | Mitra123456/grab3d-archive |
| `biped` | `biped_humanoid_54` | 54 | 2 | Mitra123456/grab3d-archive |
| `biped` | `biped_kaykit_adventurer` | 41 | 69 | KayKit / Adventurers Character Pack 1.0 |
| `biped` | `biped_kaykit_skeleton` | 41 | 85 | KayKit / Skeletons Character Pack 1.0 |
| `biped` | `biped_knight_quaternius` | 31 | 12 | Quaternius / single_knight_pack |
| `biped` | `biped_m2m_human` | 66 | 127 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `biped` | `biped_quaternius_ual` | 53 | 42 | J-Ponzo / Quaternius Universal Animation Library |
| `biped` | `biped_villager_19` | 19 | 5 | Mitra123456/grab3d-archive |
| `bird` | `bird_m2m` | 55 | 8 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `dragon` | `dragon_m2m` | 99 | 11 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `insect` | `wasp_quaternius` | 29 | 3 | Quaternius / easy_enemies_pack |
| `mech_robot` | `android_mint` | 17 | 20 | mintdotgg/free-animated-3d-characters |
| `mech_robot` | `mech_george_quaternius` | 47 | 20 | Quaternius / mech_pack |
| `mech_robot` | `mech_leela_quaternius` | 17 | 18 | Quaternius / mech_pack |
| `quadruped` | `bull_quaternius` | 42 | 12 | Quaternius / animals_pack |
| `quadruped` | `deer_quaternius` | 46 | 13 | Quaternius / animals_pack |
| `quadruped` | `fox_m2m` | 53 | 20 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `quadruped` | `fox_quaternius` | 51 | 12 | Quaternius / animals_pack |
| `quadruped` | `horse_m2m` | 56 | 13 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `quadruped` | `horse_quaternius` | 50 | 13 | Quaternius / animals_pack |
| `quadruped` | `quadruped_alpaca` | 71 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_badger` | 39 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_bear` | 41 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_beaver` | 44 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_boar` | 39 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_camel` | 66 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_cat` | 55 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_dog_dachshund` | 56 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_dog_golden` | 46 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_dog_labrador` | 30 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_hamster` | 46 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_horse` | 53 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_hyena` | 43 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_jaguar` | 45 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_otter` | 34 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_porcupine` | 32 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_snow_leopard` | 42 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_stag` | 48 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `quadruped_wolf` | 34 | 5 | Mitra123456/grab3d-archive |
| `quadruped` | `rat_quaternius` | 31 | 6 | Quaternius / easy_enemies_pack |
| `quadruped` | `wolf_quaternius` | 51 | 12 | Quaternius / animals_pack |
| `reptile_dino` | `apatosaurus_quaternius` | 29 | 6 | Quaternius / dinosaurs_pack |
| `reptile_dino` | `kaiju_m2m` | 58 | 9 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `reptile_dino` | `stegosaurus_quaternius` | 29 | 6 | Quaternius / dinosaurs_pack |
| `reptile_dino` | `trex_quaternius` | 29 | 6 | Quaternius / dinosaurs_pack |
| `reptile_dino` | `triceratops_quaternius` | 29 | 6 | Quaternius / dinosaurs_pack |
| `reptile_dino` | `velociraptor_quaternius` | 29 | 6 | Quaternius / dinosaurs_pack |
| `serpent` | `snake_m2m` | 28 | 7 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `serpent` | `snake_quaternius` | 15 | 4 | Quaternius / easy_enemies_pack |
| `spider` | `spider_m2m` | 56 | 10 | Mesh2Motion/mesh2motion-app & mesh2motion-assets |
| `spider` | `spider_quaternius` | 39 | 5 | Quaternius / easy_enemies_pack |

## License
Every rig and animation clip in this library is dedicated under **CC0 1.0 Universal** (Public Domain). Per-rig `LICENSE.txt` files document exact upstream credit.
