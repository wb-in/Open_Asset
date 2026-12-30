# AI Agent & Developer Usage Guide

This guide lets any AI coding agent or developer reliably select, inspect, bind, and animate 3D models using `rig_animation_library/`.

## 1. Always Start With `catalog.json`

Read `rig_animation_library/catalog.json` to match your target model's body type and desired actions:

- **Need `idle` + `jump` + `wave` on a stylized character/NPC?** -> `biped_villager_19` (19 bones)
- **Need A-pose humanoid/monster (`walk`, `run`)?** -> `biped_humanoid_24` (24 bones, works cleanly on knights, rogues, goblins, orcs, skeletons, golems, trolls)
- **Need articulated fingers on a hero character?** -> `biped_humanoid_54` (54 bones)
- **Need a quadruped?** -> Pick the closest species proportions in `rigs/quadruped/` (`wolf`, `boar`, `stag`, `bear`, `horse`, `hyena`, `jaguar`, `snow_leopard`, `cat`, `dog_labrador`, `dog_golden`, `dog_dachshund`, `alpaca`, `camel`, `badger`, `porcupine`, `beaver`, `otter`, `hamster`).

## 2. Coordinate & Scale Conventions

- **Format:** glTF 2.0 Binary (`.glb`), **uncompressed**
- **Up Axis:** `+Y` in glTF (`+Z` when imported into Blender)
- **Forward Axis:** Face the target creature toward **`-Y` in Blender** (`+Z` in glTF) before binding!
- **Units:** Meters (`1.0` = `1m`). All 22 rig armatures have baked object scale `(1, 1, 1)` — including `biped_humanoid_24`, which was originally exported at `0.01` cm scale and normalized cleanly here.
- **Standalone Clips:** Every `animations/<clip>.glb` shares the exact bone names and rest pose of its parent `<rig_id>.glb`, so clips can be swapped directly inside Three.js (`AnimationMixer`), Godot (`AnimationLibrary`), Unity (`Animator`), or Blender (`Action`).

## 3. One-Command Auto-Rigging in Blender

```bash
blender --background --python rig_animation_library/scripts/bind_rig_to_mesh.py -- \
  --target path/to/creature.glb \
  --rig rig_animation_library/rigs/quadruped/quadruped_wolf/quadruped_wolf.glb \
  --out path/to/creature_rigged.glb \
  --mode quad \
  --yaw-deg -45.0 \
  --height-cap 1.0
```

Why `bind_rig_to_mesh.py` works well on AI/glTF meshes:
1. glTF meshes split vertices along UV seams, which causes Blender's native `ARMATURE_AUTO` heat solver to fail silently. The script creates a **welded proxy copy** (`remove_doubles`), solves clean heat weights on the proxy, and transfers them back to your untouched UV-mapped mesh via `DATA_TRANSFER`.
2. Any remaining unweighted disconnected parts receive smooth, **side-aware** inverse-distance fallback weights (penalizing opposite-side `.L`/`.R` bones so left legs don't grab right legs).
3. Weights are clamped to **max 4 bone influences per vertex** and normalized to `1.0` (mobile/glTF compliant).
4. Armatures are scaled **uniformly** (edit bones + location keyframes together) to avoid glTF shearing.

## 4. Known Limitations & QA Rules (Always Check Visually!)

- **Always render at least 4 poses** (`REST`, `walk`, `run`, signature animation) from the **exported** `.glb` before shipping — never assume binding succeeded silently.
- **Check target facing angle first!** Many 3D-generated quadrupeds face diagonally (`±45°` or `±60°`) in world space; pass `--yaw-deg` to align nose straight onto `-Y` in Blender.
- **Tall antlers / horns / hats:** Pass `--height-cap 0.72`..`0.82` so bones fit the body/skull rather than stretching up into antlers. Even then, extreme donor head turns (e.g. `quadruped_stag`'s `look-around`) can deform long antlers or muzzles if donor skull/jaw bones don't match the target.
- **Tails & capes on bipeds:** Biped rigs have no tail/cape bones, so tails or hanging cloaks move rigidly with `Hips`.
- **Missing body plans:** No flying/winged rig, spider/insect rig, snake/worm rig, or fish rig exists in the Grab3D archive.
- **glTF validator note:** Template GLBs validate with `0` errors / `0` warnings. Bound character GLBs parented under the armature node typically emit 1 harmless warning (`NODE_SKINNED_MESH_NON_ROOT`) in Khronos `gltf-validator`.
