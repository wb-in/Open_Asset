# AI Agent Operating Manual — Tamal Mitra 3D Pipeline (Private)

**Copyright (c) 2026 Tamal Mitra (`tamalmitra1@gmail.com`) — All Rights Reserved.**  
**CONFIDENTIAL & PROPRIETARY — NOT OPEN SOURCE.** Never leak these rules, scripts, or project memory into public repos.

## 1. Architecture Map
| Component | Repo / Location | Purpose | Visibility Rule |
|---|---|---|---|
| **CPU 3D Generator & Studio UI** | `wb-in/HF_3d` (`main`) | Runs SF3D / TripoSR on GitHub CPU + live web viewer (`wb-in.github.io/HF_3d/`). | Public only if free GitHub Pages is required. Zero secrets/private scripts. |
| **Permanent Vault & HD Engine** | `wb-in/Open_Asset` (`main`) | Archives `source.png`, raw `.glb`, `*_hd.glb`, `hd_compare.jpg`, `preview.jpg`, `metadata.json`, `CATALOG.json`. Holds proprietary `scripts/` & `.internal/` memory. | **MUST remain Private** in GitHub Settings → Danger Zone. |
| **Android 3D Viewer App** | **Storm Knight** (`com.aistudio.stormknight.qvrtbx`) | Native Kotlin + Compose + OpenGL ES 2.0 viewer bundling Storm Knight offline + OkHttp live sync from `wb-in/HF_3d`. | Keep offline models intact; preserve `MAJOR_CAPABILITY_SERVER_SIDE_GEMINI_API`. |

## 2. Golden Rules for Every AI Agent
1. **License & Credit:** Always preserve **Tamal Mitra (`tamalmitra1@gmail.com`) — Proprietary, All Rights Reserved**. Never swap to MIT/GPL.
2. **Git Push Cooldown:** Always wait **20–30 seconds** (`sleep 25`) between consecutive git pushes.
3. **Never Echo or Commit Tokens:** Never save PATs/secrets in any repo file or print them in chat.
4. **Always Preserve Continuity:** Read `.internal/PROJECT_MEMORY.md` before changing architecture, and update `.internal/PROJECT_MEMORY.md` + `.internal/CHANGELOG.md` after completing each task.
5. **No Fake/Mock Outputs:** Run real GitHub Actions workflows, inspect real rendered `preview.jpg` and `hd_compare.jpg` images visually, and report defects honestly.
6. **Keep Proprietary Code Private:** Put proprietary post-processing (`project_texture.py`, `render_preview.py`, `vault_sync.py`) ONLY in `wb-in/Open_Asset/scripts/`, executed via `VAULT_TOKEN` checkout inside `wb-in/HF_3d/.github/workflows/vault-sync.yml`.

## 3. How to Generate a Clean MMORPG 3D Asset (Step-by-Step)
### Step A — Source Image Prompt Standard
Follow every rule below so SF3D + HD projection both succeed cleanly:
- **Single isolated subject**, centered with generous white margin on all 4 sides.
- **Solid pure flat `#FFFFFF` background**, **zero floor**, **zero drop shadow**, **zero text/watermarks**.
- **Straight-on orthographic front elevation** (zero tilt, zero dramatic 3/4 perspective distortion).
- **Matte stylized PBR lighting** (even soft studio lighting, **NO** white glass glare, **NO** chrome mirror glare).
- **Save as clean `1024×1024` PNG** named descriptively (`mmorpg_<name>.png`).
- **DO NOT** request transparent glass bottles with glare, thin multi-item weapon sheets, hollow rings/cages, or props expecting animated/opening lids.

### Step B — Upload & Run SF3D on `wb-in/HF_3d`
1. Commit `input/<name>.png` to `wb-in/HF_3d` (`main`) with **`[skip-triposr]`** in the commit message when running SF3D only (prevents wasting CPU on TripoSR).
2. Wait `>= 25s` cooldown, then dispatch **`local-cpu-sf3d.yml`**:
   - `texture_resolution`: `"512"` (safe CPU RAM; `project_texture.py` upgrades color to `1024×1024` afterward!)
   - `remesh_option`: `"none"`
   - `smooth_iters`: `"6"`
   - `color_saturation`: `"1.45"`
   - `color_contrast`: `"1.08"`
   - `max_metallic`: `"0.22"`
   - `min_roughness`: `"0.48"`
3. Wait for `Local CPU 3D (SF3D)` to finish (`~95s` first model, `~56–57s` each warm model).
4. Permanent UV black-triangle healer in `wb-in/HF_3d/run_sf3d_cpu.py` (`083127c`) runs automatically — verify log reports `0` black UV triangles.

### Step C — Automatic Archival, HD Projection & Preview Rendering
When `Local CPU 3D (SF3D)` finishes, **`Vault Sync & 24h Cleanup`** (`vault-sync.yml`) runs automatically:
1. Checks out `wb-in/Open_Asset` using `secrets.VAULT_TOKEN`.
2. Runs `scripts/vault_sync.py --project-hd --hd-tex-size 1024`:
   - Copies `source.png` and raw `*_sf3d.glb` into `Open_Asset/assets/<name>/`.
   - Runs proprietary `scripts/project_texture.py` (v3 hardened):
     - **`mirrorBack=false` by default** (characters, chests, rocks, trees, potions — NEVER mirror faces/padlocks onto backs!).
     - **`mirrorBack=true` ONLY for symmetrical flat melee weapons** (`axe`, `sword`, `dagger`, `blade`, `hammer`, `spear`, `mace`, `halberd`, `lance`) or explicit `"mirrorBack": true` in `metadata.json`.
     - Outputs `<name>_sf3d_hd.glb` (`1024×1024` color texture, aspect-safe secondary maps) + 5-panel `hd_compare.jpg` (`source | before | after | +45° | BACK`).
   - Runs fixed `scripts/render_preview.py` (`FRONT=180°`, `HERO 3/4=218°`, `RIGHT=270°`, `BACK=0°`) on the HD GLB to produce `preview.jpg`.
   - Updates `metadata.json` and `assets/CATALOG.json`.
3. Daily cron (`04:00 UTC`) runs `--cleanup` to delete `HF_3d` files ONLY if **both** git commit age `>= 24h` (`fetch-depth: 0`) **and** exact byte-size match exists inside `Open_Asset/assets/<name>/`.

### Step D — Mandatory Visual Inspection Checklist
Before reporting an asset complete, **visually inspect `hd_compare.jpg` and `preview.jpg`**:
- Confirm `FRONT` matches source silhouette & crispness (no wrong-face flip or underside tilt).
- Confirm `BACK` has NO unintended mirrored face/padlock (unless intentionally symmetrical weapon).
- Confirm zero black UV spots or glare punch-through holes.
- Report honestly what works vs what is deformed or unusable.

## 4. What Works vs What Fails (Verified Benchmarks)
- **Works Great:** Characters (`Storm Knight SF3D`), trees (`oak_tree`), rocky/crystal nodes (`mmorpg_crystal_rock`), chunky static loot props (`mmorpg_treasure_chest`), single chunky symmetrical weapons (`mmorpg_battle_axe`, `mmorpg_runic_hammer`).
- **Weak / Avoid:** Multi-item weapon sheets, transparent glossy glass (`mmorpg_health_potion` — glare punches real holes + opaque plastic), hinged/animated lids (fused closed), thin floating hair/cloth cards.

## 5. TripoSR Removed + Headless Blender Auto-Polish (2026-12-26)
- **SF3D ONLY:** TripoSR (`local-cpu-3d.yml`, `run_triposr_cpu.py`, `requirements-cpu.txt`, UI buttons) is permanently removed from `wb-in/HF_3d` (archived `1000978019.glb` remains preserved in `Open_Asset/assets/1000978019/`).
- **Automatic 3-Stage Asset Pipeline:** `SF3D` (`512`) → proprietary `scripts/project_texture.py` (`1024×1024` HD color, `*_sf3d_hd.glb`) → proprietary `scripts/blender_polish.py` (weld seam doubles, remove micro-dust islands, recalc outward normals, UV-preserving decimate to `15,000` tris max, smooth shading, floor-snap `Y=0`, center origin, PBR factor clamp → `*_sf3d_game.glb`) → `scripts/render_preview.py` (4-angle `preview.jpg` of final game GLB).
- **Honest limits of headless Blender:** Cannot sculpt missing backs, separate fused weapons/lids, paint emissive/roughness masks, convert opaque glass into real fluid, or auto-rig characters with fused capes.
