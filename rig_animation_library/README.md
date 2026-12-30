# Rig & Animation Library (`CC0 1.0`)

Dedicated, deduplicated, **AI- and developer-ready** skeleton & animation library extracted from all **130 rigged models** in `Mitra123456/grab3d-archive` (**22 unique skeletons**, **104 standalone animation clips**, donor meshes stripped, meter-scale normalized).

## Folder Structure

```
rig_animation_library/
├── README.md                  # Quick-start overview & complete rig table
├── AI_USAGE_GUIDE.md          # Exact instructions for AI agents & game engines
├── catalog.json               # Machine-readable master index (paths, bones, clips, metadata)
├── validation_report.json     # Khronos gltf-validator results for all 126 GLBs
├── LICENSE.txt                # CC0 1.0 Universal Public Domain Dedication
├── scripts/
│   └── bind_rig_to_mesh.py    # One-command Blender auto-rigging script (welded-proxy Bone Heat)
└── rigs/
    ├── biped/                 # 3 humanoid/villager skeletons (covers 111 source models)
    │   └── <rig_id>/
    │       ├── <rig_id>.glb           # Full skeleton + all embedded animations
    │       ├── animations/<clip>.glb  # Standalone single-clip GLB
    │       ├── rig_info.json          # Exact bone list, parents, rest bounds, durations
    │       └── LICENSE.txt
    └── quadruped/             # 19 animal skeletons (covers all 19 rigged species)
        └── <rig_id>/
            ├── <rig_id>.glb
            ├── animations/<clip>.glb
            ├── rig_info.json
            └── LICENSE.txt
```

## All 22 Unique Rigs & 104 Animations

| Rig ID | Group | Bones | Animations | Combined Size | Best For |
| --- | --- | ---: | --- | ---: | --- |
| `biped_humanoid_24` | biped | 24 | `run`, `walk` | 41.4 KB | Knights, rogues, goblins, orcs, trolls, skeletons, golems, vampires, zombies, demons, elves |
| `biped_villager_19` | biped | 19 | `idle`, `jump`, `run`, `walk`, `wave` | 73.3 KB | Cozy/stylized NPCs, townsfolk, shopkeepers, casual characters |
| `biped_humanoid_54` | biped | 54 | `run`, `walk` | 93.6 KB | Hero characters, fighters, mages, vikings, samurai needing hand poses |
| `quadruped_wolf` | quadruped | 34 | `death`, `howl`, `idle`, `run`, `walk` | 128.2 KB | Wolves, dire wolves, foxes, hounds, jackals |
| `quadruped_boar` | quadruped | 39 | `death`, `idle`, `run`, `sniff`, `walk` | 148.1 KB | Wild boars, war boars, pigs, stocky beasts |
| `quadruped_stag` | quadruped | 48 | `idle`, `jump`, `look-around`, `run`, `walk` | 181.0 KB | Stags, deer, elk, reindeer, tall horned beasts |
| `quadruped_bear` | quadruped | 41 | `idle`, `lie-down`, `roar`, `run`, `walk` | 155.6 KB | Grizzly bears, polar bears, heavy quadruped monsters |
| `quadruped_horse` | quadruped | 53 | `canter`, `idle`, `jump`, `run`, `walk` | 200.2 KB | Horses, warhorses, unicorns, equine mounts |
| `quadruped_hyena` | quadruped | 43 | `alert`, `death`, `idle`, `run`, `walk` | 162.5 KB | Hyenas, scavengers, sloping quadruped predators |
| `quadruped_jaguar` | quadruped | 45 | `idle`, `lie-down`, `pounce`, `run`, `walk` | 170.4 KB | Jaguars, panthers, lions, tigers, stealth cats |
| `quadruped_snow_leopard` | quadruped | 42 | `idle`, `pounce`, `run`, `sit`, `walk` | 159.1 KB | Snow leopards, cougars, lynxes, agile felines |
| `quadruped_cat` | quadruped | 55 | `act-cute`, `idle`, `run`, `sleep`, `walk` | 207.6 KB | Cats, spirit cats, familiars, small felines |
| `quadruped_dog_labrador` | quadruped | 30 | `eat`, `idle`, `run`, `wag-tail`, `walk` | 114.6 KB | Dogs, hounds, companion pets |
| `quadruped_dog_golden` | quadruped | 46 | `eat`, `idle`, `run`, `sit`, `walk` | 175.1 KB | Large companion dogs, loyal hounds |
| `quadruped_dog_dachshund` | quadruped | 56 | `eat`, `idle`, `run`, `wag-tail`, `walk` | 212.0 KB | Long-bodied dogs, low-slung critters |
| `quadruped_alpaca` | quadruped | 71 | `alert`, `idle-chew`, `idle`, `run`, `walk` | 267.2 KB | Alpacas, llamas, tall slender pack mounts |
| `quadruped_camel` | quadruped | 66 | `alert`, `idle-chew`, `idle`, `run`, `walk` | 249.9 KB | Camels, desert mounts, tall long-necked beasts |
| `quadruped_badger` | quadruped | 39 | `idle`, `run`, `sniff`, `stretch`, `walk` | 147.2 KB | Badgers, wolverines, low forest critters |
| `quadruped_porcupine` | quadruped | 32 | `cower`, `idle`, `run`, `sniff`, `walk` | 122.4 KB | Porcupines, hedgehogs, spiny critters |
| `quadruped_beaver` | quadruped | 44 | `idle`, `run`, `sit`, `sniff`, `walk` | 168.4 KB | Beavers, bulky critters, river mammals |
| `quadruped_otter` | quadruped | 34 | `idle`, `run`, `sit`, `sniff`, `walk` | 129.2 KB | Otters, ferrets, weasels, sleek critters |
| `quadruped_hamster` | quadruped | 46 | `idle`, `look-around`, `run`, `sniff`, `walk` | 173.7 KB | Hamsters, mice, small forest critters |

## Quick Use

- **AI Agents:** Read `catalog.json` first to pick the closest `<rig_id>`, then load `rigs/<group>/<rig_id>/rig_info.json` for exact bone hierarchy & rest dimensions, and bind using `scripts/bind_rig_to_mesh.py`. See **`AI_USAGE_GUIDE.md`** for full conventions.
- **Standalone Clips:** Each rig's `animations/<clip>.glb` contains just one animation clip (ideal for lazy-loading in Unity, Godot, Unreal, or Three.js).
- **Previously Rigged Proof Models:** 7 proof-rigged creatures already live in `finished_model/` (`13_dire_wolf`, `14_wild_boar`, `15_royal_stag`, `16_grizzly_bear`, `17_armored_warhorse`, `249_hq_vanguard_apose`, `119_catfolk_rogue`).
- **Scope Note:** All 22 rigs cover **bipeds** and **quadrupeds**. This library does not contain winged/flying dragons, spiders/multi-leg bugs, snakes/worms, or swimming fish rigs.

## License

All skeletons and animations in this folder are dedicated under **CC0 1.0 Universal** (Public Domain). See `LICENSE.txt`.
