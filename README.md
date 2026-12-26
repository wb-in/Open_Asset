# Open_Asset

> **Proprietary & Private 3D Asset Vault — © 2026 Tamal Mitra. All Rights Reserved.**
>
> This repository is **NOT open source**. See [`LICENSE`](./LICENSE) and [`COPYRIGHT.md`](./COPYRIGHT.md).

## Purpose
`Open_Asset` is the permanent private archive for 3D models, source artwork,
rendered multi-angle previews, and proprietary pipeline engineering created by
**Tamal Mitra**.

Each generated asset lives in its own dedicated folder so nothing is ever lost
when the working generator repo (`wb-in/HF_3d`) clears old outputs every 24
hours.

## Folder Structure
```text
Open_Asset/
├── LICENSE                 # Proprietary All Rights Reserved license
├── COPYRIGHT.md            # Ownership, attribution & enforcement rules
├── NOTICE                  # Attribution header
├── CONTRIBUTING.md         # Closed-source policy
├── SECURITY.md             # Secret-handling & leak reporting policy
├── assets/
│   ├── CATALOG.json        # Machine-readable archive index
│   └── <asset_name>/
│       ├── source.png      # Original input artwork (reusable in future projects!)
│       ├── <name>_sf3d.glb # SF3D UV-textured PBR mesh (when generated)
│       ├── <name>.glb      # TripoSR vertex-color mesh (when generated)
│       ├── preview.jpg     # Auto-rendered 4-angle studio preview contact sheet
│       └── metadata.json   # Timestamps, triangle/vertex counts, file sizes & credit
├── scripts/                # Proprietary preview renderer & vault sync/cleanup logic
└── .internal/              # Private project memory, specs, changelog & roadmap
```

## Automated Workflow
1. Add a repository secret named **`VAULT_TOKEN`** in **`wb-in/HF_3d`**
   (`Settings -> Secrets and variables -> Actions`) using a fine-grained token
   scoped only to `wb-in/Open_Asset` (`Contents: Read and write`).
2. After every **TripoSR** or **SF3D** generation finishes in `wb-in/HF_3d`
   (and once daily at `04:00 UTC`), `HF_3d` runs the private scripts stored here
   to back up each asset folder, render a 4-angle `preview.jpg`, and update
   `assets/CATALOG.json`.
3. Old files in `wb-in/HF_3d` are cleared automatically **only after 24 hours
   AND only after byte-size verification confirms the backup exists here**.

---
**Owner & Author:** Tamal Mitra (`tamalmitra1@gmail.com`)

## Authorized AI Agents
Before modifying this repository or generating 3D assets, authorized agents should read `.internal/AGENTS.md` and `.internal/PROJECT_MEMORY.md` to preserve copyright, architecture, and quality standards.
