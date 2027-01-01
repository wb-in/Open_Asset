#!/usr/bin/env bash
# One-shot CPU-first 3D texture, rigging, animation & visual QA tool installer.
# Tested on headless Debian Linux (4 CPU, 12 GB RAM, no GPU).
set -euo pipefail

TOOLS_DIR="${TOOLS_DIR:-/tmp/tools}"
mkdir -p "$TOOLS_DIR/libs" "$TOOLS_DIR/gltf_validator" "$TOOLS_DIR/node_3d"

echo "[1/5] Blender 4.2.23 LTS (headless)..."
if [ ! -f "$TOOLS_DIR/blender/blender" ]; then
  python3 - "$TOOLS_DIR" <<'PY'
import os, sys, urllib.request, tarfile, shutil
td = sys.argv[1]
tgz = os.path.join(td, "blender.tar.xz")
urllib.request.urlretrieve("https://download.blender.org/release/Blender4.2/blender-4.2.23-linux-x64.tar.xz", tgz)
with tarfile.open(tgz, "r:xz") as tf:
    tf.extractall(td)
for n in os.listdir(td):
    if n.startswith("blender-4.2") and os.path.isdir(os.path.join(td, n)):
        shutil.move(os.path.join(td, n), os.path.join(td, "blender"))
        break
os.remove(tgz)
PY
fi

echo "[2/5] Debian bookworm libSM6 + libICE6..."
if [ ! -f "$TOOLS_DIR/libs/libSM.so.6" ]; then
  python3 - "$TOOLS_DIR" <<'PY'
import os, sys, urllib.request, subprocess, shutil
td = sys.argv[1]
for url in [
    "http://deb.debian.org/debian/pool/main/libs/libsm/libsm6_1.2.3-1_amd64.deb",
    "http://deb.debian.org/debian/pool/main/libi/libice/libice6_1.0.10-1_amd64.deb",
]:
    fn = os.path.join(td, os.path.basename(url))
    urllib.request.urlretrieve(url, fn)
    subprocess.run(["dpkg-deb", "-x", fn, os.path.join(td, "debroot")], check=True)
    os.remove(fn)
for root, _, files in os.walk(os.path.join(td, "debroot")):
    for f in files:
        if ".so" in f:
            shutil.copy2(os.path.join(root, f), os.path.join(td, "libs", f))
shutil.rmtree(os.path.join(td, "debroot"), ignore_errors=True)
PY
fi

echo "[3/5] Khronos gltf_validator..."
if [ ! -f "$TOOLS_DIR/gltf_validator/gltf_validator" ]; then
  python3 - "$TOOLS_DIR" <<'PY'
import os, sys, urllib.request, tarfile, shutil
td = sys.argv[1]
fn = os.path.join(td, "gv.tar.xz")
urllib.request.urlretrieve("https://github.com/KhronosGroup/glTF-Validator/releases/download/2.0.0-dev.3.10/gltf_validator-2.0.0-dev.3.10-linux64.tar.xz", fn)
with tarfile.open(fn, "r:xz") as tf:
    tf.extractall(os.path.join(td, "gltf_validator"))
os.remove(fn)
dst = os.path.join(td, "gltf_validator", "gltf_validator")
for root, _, files in os.walk(os.path.join(td, "gltf_validator")):
    for f in files:
        if f == "gltf_validator":
            src = os.path.join(root, f)
            if src != dst:
                shutil.copy2(src, dst)
            os.chmod(dst, 0o755)
PY
fi

echo "[4/5] Python 3D packages (into Blender Python 3.11)..."
BPY="$TOOLS_DIR/blender/4.2/python/bin/python3.11"
"$BPY" -m pip install -q --no-warn-script-location \
  pillow scipy trimesh opencv-python-headless xatlas scikit-image

echo "[5/5] Node glTF-Transform + meshoptimizer + retargeting references..."
if command -v npm >/dev/null 2>&1; then
  npm --prefix "$TOOLS_DIR/node_3d" install --no-save --silent \
    @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer || true
fi
if [ ! -d "$TOOLS_DIR/rokoko_retarget" ]; then
  git clone --depth 1 https://github.com/Rokoko/rokoko-studio-live-blender.git "$TOOLS_DIR/rokoko_retarget" || true
fi
if [ ! -d "$TOOLS_DIR/m2m_src" ]; then
  git clone --depth 1 --filter=blob:none --sparse https://github.com/Mesh2Motion/mesh2motion-app.git "$TOOLS_DIR/m2m_src" || true
  git -C "$TOOLS_DIR/m2m_src" sparse-checkout set src/lib/solvers src/retarget || true
fi

echo "Done. ffmpeg: $(command -v ffmpeg || echo MISSING — install ffmpeg for MP4/GIF previews)"
LD_LIBRARY_PATH="$TOOLS_DIR/libs" "$TOOLS_DIR/blender/blender" --version | head -n 1
