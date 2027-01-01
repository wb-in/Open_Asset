# Open_Asset

> **🤖 AI Agents — Read First:** Before modifying any 3D model, texture, rig, or animation in this repo, read **[`AGENTS.md`](./AGENTS.md)** and **[`AGENT_NOTES.md`](./AGENT_NOTES.md)**, install the CPU-first toolchain via **[`tools/install_3d_tools.sh`](./tools/install_3d_tools.sh)**, and verify every rig with **`tools/inspect_rig_qa.py`** (X-ray bone overlay + 8-frame filmstrip + MP4/GIF) and **`tools/inspect_mesh_texture_qa.py`** (`trimesh` + `xatlas`).
>
> **🦴 Rig & Animation Library:** [`rig_animation_library/`](./rig_animation_library/) — **57 unique CC0 rigs** & **704 live standalone clips** across 11 body plans.



> **Proprietary & Private 3D Asset Vault — © 2026 Tamal Mitra. All Rights Reserved.**
>
> This repository is **NOT open source**. See [`LICENSE`](./LICENSE) and [`COPYRIGHT.md`](./COPYRIGHT.md).

## Purpose

`Open_Asset` is the permanent private archive for 3D models, source artwork, multi-view turnaround splits, studio previews, and proprietary optimization scripts created by **Tamal Mitra**.

Every asset generated in `wb-in/HF_3d` (SF3D) automatically triggers `Vault Sync & 24h Cleanup`, running the full chain into `assets/<name>/`:

`SF3D raw GLB → HD texture (1-view or 6-view!) → Blender 5.0.1 + soft AO → gltfpack mobile (~6× smaller) → smooth preview.jpg`

## Folder Structure

```text
Open_Asset/
├── LICENSE                 # Proprietary All Rights Reserved license
├── COPYRIGHT.md            # Ownership, attribution & enforcement rules
├── docs/
│   └── turnaround_demo.png # Reference 4x2 orthographic sheet layout for Option A
├── assets/
│   ├── CATALOG.json        # Machine-readable archive index
│   └── <asset_name>/
│       ├── source.png      # Original uploaded image or 4x2 turnaround sheet
│       ├── views/          # Extracted front/left/right/back/top/bottom PNGs (turnaround sheets)
│       ├── views_split.jpg # Verification sheet showing extracted views
│       ├── <name>_sf3d.glb        # Raw SF3D UV-textured mesh
│       ├── <name>_sf3d_hd.glb     # HD texture projection (single-view or 6-view fusion)
│       ├── <name>_sf3d_game.glb   # Blender-polished + soft AO (universal GLB, ≤15k tris)
│       ├── <name>_sf3d_mobile.glb # gltfpack-compressed GLB (~5–6× smaller, Meshopt + WebP)
│       ├── hd_compare.jpg  # Before/after multi-angle texture comparison
│       ├── preview.jpg     # Smooth 4-angle studio preview contact sheet
│       └── metadata.json   # Timestamps, tri/vert counts, per-view IoU, AO & compression stats
├── scripts/                # Proprietary splitter, HD/multiview projector, Blender AO, preview & sync
└── .internal/              # Private project memory, specs, changelog & roadmap
```

## Best Input Format: 6-View Orthographic Turnaround Sheet (Option A)

Drop a clean 4×2 landscape turnaround sheet (like the demo below) into `wb-in/HF_3d/input/` named `*_sheet.png`. Avoid dark scenes or angled mirror-room photos.

![Good 6-View Turnaround Sheet Demo](docs/turnaround_demo.png)

- **Top row:** `FRONT VIEW | LEFT PROFILE | RIGHT PROFILE | BACK VIEW`
- **Bottom row:** `TOP (DORSAL) | BOTTOM (VENTRAL) | 3/4 (ignored) | Callouts (ignored)`
- Each accepted view (`IoU ≥ 0.45`, auto-orientation checked so left/right labels cannot invert) is fused into the model's `1024×1024` texture before Blender AO & `gltfpack` compression.

---

**Owner & Author:** Tamal Mitra (`tamalmitra1@gmail.com`)

## Authorized AI Agents

Before modifying this repository or generating 3D assets, authorized agents should read `.internal/AGENTS.md` and `.internal/PROJECT_MEMORY.md` to preserve copyright, architecture, and quality standards.
