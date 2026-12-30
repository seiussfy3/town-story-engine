#!/usr/bin/env bash
# One command from a source folder (lines.json + plan.json + audio/) to a checked, rendered clip.
#
#   bash ezutachan/tools/make_clip.sh <source dir> <clip name> [check|preview|final|resume]
#
#   check    voice track + music + staging check only (default)
#   preview  + quick 540x960 render with contact sheets (minutes; only beats that changed are drawn again)
#   final    + full 1080x1920 render of every beat (per 60 s: 3-4.5 h on Maki's new laptop, 2.1 h on the old PC;
#            keep the computer awake). --jobs is an upper limit: less memory means fewer jobs (settings.fit_jobs).
#            Drawing passes per frame: "final_samples" in settings.json (16; Maki's new laptop: 8)
#   resume   final render that keeps every finished, unchanged beat: after a stop (sleep, crash, power) or
#            after fixing one beat. Use final (not resume) after changing a character's look or assets/.
#
# The source dir is e.g. ezutachan/episodes/Ezutachan_Episode_001 or ezutachan/readiness_test. The clip is built
# in bounce/clips/<clip name>/. Word times must already be in lines.json (ezutachan/tools/align_lines.py).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && (pwd -W 2>/dev/null || pwd))"   # pwd -W: Windows path in Git Bash
SRC="$(cd "$1" && (pwd -W 2>/dev/null || pwd))"
NAME="$2"
MODE="${3:-check}"
C="$ROOT/bounce/clips/$NAME"
mkdir -p "$C/audio"
for f in lines.json plan.json; do [ -f "$SRC/$f" ] || { echo "missing $SRC/$f"; exit 1; }; done
python - "$SRC/lines.json" <<'EOF'
import json, sys
bad = [l["id"] for l in json.load(open(sys.argv[1], encoding="utf8"))["lines"] if not l.get("words")]
if bad:
    sys.exit("lines without word times: %s -> run: python ezutachan/tools/align_lines.py %s" % (bad, sys.argv[1]))
EOF
cp "$SRC/plan.json" "$C/plan.json"
python -c "import sys; sys.path.insert(0, r'$ROOT'); import make_video; open(r'$C/story.py','w').write(make_video.STUB)"
python "$ROOT/ezutachan/tools/dialogue_track.py" "$C" "$SRC/lines.json" "$SRC"
MUSIC="$ROOT/ezutachan/assets/audio/background-music/ezutachan_theme.mp3"
[ -f "$MUSIC" ] && cp "$MUSIC" "$C/audio/music.mp3" || { echo "official music missing: $MUSIC"; exit 1; }
cd "$ROOT"
CHECK=0
python make_video.py check "$NAME" || CHECK=$?
case "$MODE" in
  check)   exit $CHECK ;;
  preview) python bounce/tools/story_render.py "$C" --res 540x960 --samples 8 --jobs 3 --resume
           python bounce/tools/frame_qc.py "$C" || echo "frame QC found empty frames: fix the staging before a final render" ;;
  final)   [ "$CHECK" = 0 ] || { echo "staging check has problems: fix them before a final render"; exit 1; }
           python bounce/tools/story_render.py "$C" --res 1080x1920 --quality final --jobs 2 ;;
  resume)  [ "$CHECK" = 0 ] || { echo "staging check has problems: fix them before a final render"; exit 1; }
           python bounce/tools/story_render.py "$C" --res 1080x1920 --quality final --jobs 2 --resume ;;
  *)       echo "unknown mode $MODE"; exit 2 ;;
esac
echo "clip -> $C/out.mp4  (+ out.srt)"
