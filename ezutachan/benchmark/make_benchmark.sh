#!/usr/bin/env bash
# Build the Ezutachan benchmark clip: voice track from the 3 ElevenLabs lines, official music, plan, checks.
#   bash ezutachan/benchmark/make_benchmark.sh [preview|final]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && (pwd -W 2>/dev/null || pwd))"   # pwd -W: Windows path in Git Bash, so python can open it
C="$ROOT/bounce/clips/ezu_benchmark"
mkdir -p "$C/audio"
cp "$ROOT/ezutachan/benchmark/plan.json" "$C/plan.json"
python -c "import sys; sys.path.insert(0, r'$ROOT'); import make_video; open(r'$C/story.py','w').write(make_video.STUB)"
python "$ROOT/ezutachan/tools/dialogue_track.py" "$C" "$ROOT/ezutachan/benchmark/lines.json" "$ROOT/ezutachan/benchmark"
MUSIC="$ROOT/ezutachan/assets/audio/background-music/ezutachan_theme.mp3"
[ -f "$MUSIC" ] && cp "$MUSIC" "$C/audio/music.mp3" || echo "WARNING: official music not found at $MUSIC"
cd "$ROOT"
python make_video.py check ezu_benchmark || true
case "${1:-preview}" in
  final) python bounce/tools/story_render.py "$C" --res 1080x1920 --samples 16 --quality final --jobs 2 ;;
  *)     python bounce/tools/story_render.py "$C" --res 540x960 --samples 8 --jobs 4 ;;
esac
echo "benchmark -> $C/out.mp4  (+ out.srt)"
