# Roadmap (Private)

**© 2026 Tamal Mitra — All Rights Reserved.**

## Immediate Manual Actions (Owner Only)
1. In **`wb-in/HF_3d`** -> **Settings -> Secrets and variables -> Actions -> New repository secret**:
   - Name: `VAULT_TOKEN`
   - Value: fresh fine-grained token scoped **only** to `wb-in/Open_Asset` (`Contents: Read and write`).
2. **Rotate** any tokens previously pasted into chat logs once setup is verified.
3. Optional: run **Vault Sync & 24h Cleanup** manually once in `wb-in/HF_3d` Actions to verify the first automated `preview.jpg` render + backup end-to-end.

## Upcoming Ideas
- **Public Showcase Gallery (optional):** Publish *only* watermarked `preview.jpg` thumbnails to a separate public showcase repo if public browsing is desired while keeping `.glb`s and source artwork private.
- **Natural Prop Library:** Batch generate rocks, stumps, mossy logs, mushrooms, crystals, and gnarled trees using SF3D matte settings (`max_metallic=0.10`, `min_roughness=0.72`).
- **Storm Knight Diorama Mode:** Let the Android app place synced props (`oak_tree`, rocks) around the Storm Knight with gentle wind sway.
- **Single-Weapon Crops:** Split multi-item sprite sheets into individual centered PNGs before running SF3D.
