# Parallel GitHub Actions 3D QA Summary

| Model | Status | Time | GL Renderer | PyMeshLab GL | UV Before → `xatlas` | `jout` | `st99` / `stMax` | `zDrift` (m) | Errs |
|---|---|---:|---|---|---|---:|---|---|---:|
| `08_death_knight` | ok | 6.26s | `llvmpipe (LLVM 22.1.2, 256 bits)` | FAIL | 23.92% → 74.8% | 13/41 | 2.114 / 8.218 | (0.0, 0.0) | 0 |
| `104_shadow_panther` | ok | 5.53s | `llvmpipe (LLVM 22.1.2, 256 bits)` | FAIL | 16.5% → 59.16% | 0/53 | 1.52 / 4.604 | (-0.003, 0.008) | 0 |
| `dragon_single_demo` | ok | 7.95s | `llvmpipe (LLVM 22.1.2, 256 bits)` | FAIL | 21.79% → 69.32% | 10/99 | 1.621 / 5.1 | (-0.0175, 0.0013) | 0 |
