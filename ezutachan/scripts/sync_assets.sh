#!/usr/bin/env bash
# Copy Maki's private brand assets from the shared project folder into ezutachan/assets (gitignored).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="${PROJECT_FILES:-/mnt/project-files}"
A="$ROOT/ezutachan/assets"
mkdir -p "$A/references/ezutachan" "$A/references/animation-style" "$A/audio/background-music" "$A/audio/sound-effects"
[ -d "$SRC/Roblox-Character/" ] && cp --update=none "$SRC/Roblox-Character/"*.png "$A/references/ezutachan/" || echo "no reference sheets found in $SRC"
[ -f "$SRC/animation-style-reference.mp4" ] && cp --update=none "$SRC/animation-style-reference.mp4" "$A/references/animation-style/" || true
[ -f "$SRC/In this town roblox background music.mp3" ] && cp --update=none "$SRC/In this town roblox background music.mp3" "$A/audio/background-music/ezutachan_theme.mp3" || echo "official music not found in $SRC"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$A/audio/background-music/ezutachan_theme.mp3" >/dev/null && echo "music OK"
