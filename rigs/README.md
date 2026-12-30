# Reusable CC0 Creature & Character Rigs

Extracted from private CC0 1.0 archive `Mitra123456/grab3d-archive` (Grab3D — CC0 1.0 Universal Public Domain Dedication).
Each template GLB contains **skeleton + baked animations only** (donor meshes stripped) and passes Khronos `gltf-validator` with `0` errors / `0` warnings.

## Available Templates

| Rig ID | Source Slug | Bones | Animations | Best For |
| --- | --- | ---: | --- | --- |
| `quadruped_wolf` | `arctic-wolf` | 34 | `death`, `howl`, `idle`, `run`, `walk` | Wolves, dire wolves, foxes, hounds, hyenas |
| `quadruped_boar` | `wild-boar` | 39 | `death`, `idle`, `run`, `sniff`, `walk` | Wild boars, armored boars, stocky quadrupeds |
| `quadruped_stag` | `red-deer-stag` | 48 | `idle`, `jump`, `look-around`, `run`, `walk` | Stags, deer, elk, tall hooved quadrupeds |
| `quadruped_bear` | `grizzly-bear` | 41 | `idle`, `lie-down`, `roar`, `run`, `walk` | Bears, bulky heavy quadrupeds |
| `quadruped_horse` | `arabian-horse` | 53 | `canter`, `idle`, `jump`, `run`, `walk` | Horses, warhorses, equine mounts |
| `biped_humanoid` | `goblin` | 24 | `run`, `walk` | Humanoids, knights, rogues, goblins, skeletons, orcs, trolls (meter-scale normalized) |

## Rigged Proof Models Added in `finished_model/`

Static `_finished.glb` files were preserved untouched. Each folder below now also includes `<name>_rigged.glb`, `rig_report.json`, and `screenshots/rig_poses.jpg`:

- `13_dire_wolf` (`quadruped_wolf` — 5 animations)
- `14_wild_boar` (`quadruped_boar` — 5 animations)
- `15_royal_stag` (`quadruped_stag` — 5 animations; note minor snout/antler deformation on extreme `look-around` turn)
- `16_grizzly_bear` (`quadruped_bear` — 5 animations)
- `17_armored_warhorse` (`quadruped_horse` — 5 animations)
- `249_hq_vanguard_apose` (`biped_humanoid` — 2 animations)
- `119_catfolk_rogue` (`biped_humanoid` — 2 animations; tail moves with hips)

## License

All rig templates and animations in `rigs/` are dedicated under **CC0 1.0 Universal** (see `LICENSE.txt` inside each rig folder).
