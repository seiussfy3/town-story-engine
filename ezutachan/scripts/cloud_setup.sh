#!/usr/bin/env bash
# One-time setup for a fresh Claude cloud machine (Linux). Safe to run again.
# Installs Blender 5.1 (official "bpy" package from PyPI) behind a small `blender` stand-in,
# the software graphics library Blender needs without a GPU, and the engine's Python packages.
# Then copies Maki's private assets from the project folder (they are NOT in git: the repo is public).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BPY_VER="${BPY_VER:-5.1.2}"

if ! /opt/blender-shim/blender --version >/dev/null 2>&1; then
  command -v apt-get >/dev/null && (apt-get install -y -q libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 >/dev/null 2>&1 \
    || (apt-get update -q >/dev/null && apt-get install -y -q libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 >/dev/null))
  uv venv -q -p python3.13 /opt/bpyenv
  uv pip install -q -p /opt/bpyenv/bin/python "bpy==${BPY_VER}" numpy
  mkdir -p /opt/blender-shim
  cp "$ROOT/ezutachan/scripts/blender_shim.py" /opt/blender-shim/blender
  chmod +x /opt/blender-shim/blender
fi
/opt/blender-shim/blender --version

cd "$ROOT"
python3 setup_check.py --fix >/dev/null || true
python3 - <<'PY'
import json, os
p = "settings.json"
s = json.load(open(p)) if os.path.exists(p) else json.load(open("settings.example.json"))
s["blender"] = "/opt/blender-shim/blender"
json.dump(s, open(p, "w"), indent=2)
PY
bash "$ROOT/ezutachan/scripts/sync_assets.sh"
python3 setup_check.py
