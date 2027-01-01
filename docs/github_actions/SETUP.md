# Enabling the Parallel 3D QA GitHub Actions Workflow

The ready-to-run workflow could not be pushed directly into `.github/workflows/` because the temporary PAT used during setup did not have **Workflows: Read and write** permission.

## Option A — Enable directly in GitHub Web UI (20 seconds, safest)
1. Open `docs/github_actions/3d_qa_and_repack.yml` in `wb-in/Open_Asset` and copy all contents.
2. Click **Add file → Create new file**, set path to:
   `.github/workflows/3d_qa_and_repack.yml`
3. Paste the YAML and click **Commit changes** to `main`.
4. Open the **Actions** tab → **Parallel 3D QA & Software-GL Pipeline** → **Run workflow**.
   - Default `models` is already set to the 3 benchmark models: `08_death_knight,104_shadow_panther,dragon_single_demo`.
   - Default `max_parallel` is `4` (each gets its own 4-CPU / 16-GB public runner with Mesa `llvmpipe` + `xvfb-run`).
   - Leave `commit_results` unchecked for your first dry-run (artifacts will appear in the workflow run summary), or check it to commit merged outputs into `finished_model/<model>/qa_ci/` via a single non-colliding commit.

## Option B — Grant Workflow permission to a fine-grained PAT
If you want an agent to push and trigger the workflow automatically, update (or create) a fine-grained PAT for `wb-in/Open_Asset` with:
- **Contents:** Read and write
- **Workflows:** Read and write
- **Actions:** Read and write
