"""One command from a source folder (lines.json + plan.json + audio/) to a checked, rendered clip.

    python ezutachan/tools/make_clip.py <source dir> <clip name> [check|preview|final|fresh]

    check    preflight + voice track + music + staging check only (default)
    preview  + quick 540x960 render with contact sheets (minutes; only beats that changed are drawn again)
    final    + full 1080x1920 render (about 2.1 h per 60 s on Maki's PC). Run the SAME command again after a stop
             (sleep, crash, power, restart) or after fixing one beat: every good finished frame is kept
    fresh    final, but draws every frame again (normally never needed)

The source dir is e.g. ezutachan/episodes/Ezutachan_Episode_001. The clip is built in bounce/clips/<clip name>/.
Word times must already be in lines.json (episode.py store, or align_lines.py). Settings come from ezutachan/config/.
("resume" still works and means final.)
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import brand  # noqa: E402
import preflight  # noqa: E402

ROOT = brand.ROOT


def py(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT).returncode


def make(src, name, mode="check"):
    """-> exit code (0 = fine)"""
    if mode not in ("check", "preview", "final", "resume", "fresh"):
        sys.exit("unknown mode %s" % mode)
    if mode in ("final", "resume", "fresh") and brand.local().get("machine_role") == "production":
        sys.exit("final renders run on laptop 1. Here: share.py pack <n>, then on laptop 1: share.py unpack <zip> and "
                 "episode.py final <n>")
    src = os.path.abspath(src)
    clip = os.path.join(ROOT, "bounce", "clips", name)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    bad, notes = preflight.check(src)
    for m in bad:
        print("  - " + m)
    for m in notes:
        print("  . note: " + m)
    print("preflight: %d problem(s)" % len(bad), flush=True)
    if bad:
        return 1
    sys.path.insert(0, ROOT)
    import make_video
    shutil.copyfile(os.path.join(src, "plan.json"), os.path.join(clip, "plan.json"))
    if os.path.isfile(os.path.join(src, "viewer_qc.md")):
        shutil.copyfile(os.path.join(src, "viewer_qc.md"), os.path.join(clip, "viewer_qc.md"))
    open(os.path.join(clip, "story.py"), "w").write(make_video.STUB)
    if py(os.path.join(HERE, "dialogue_track.py"), clip, os.path.join(src, "lines.json"), src):
        return 1
    shutil.copyfile(brand.music(), os.path.join(clip, "audio", "music.mp3"))
    checked = py("make_video.py", "check", name)
    if mode == "check":
        return checked
    if mode != "preview" and checked:
        print("staging check has problems: fix them before a final render")
        return 1
    args = brand.render_args("preview" if mode == "preview" else "final")
    if mode != "fresh":
        args += ["--resume"]
    if py(os.path.join("bounce", "tools", "story_render.py"), clip, *args):
        print("the render stopped: run the same command again, it continues from the finished frames")
        return 1
    if mode == "preview" and py(os.path.join("bounce", "tools", "frame_qc.py"), clip):
        print("frame QC found empty frames: fix the staging before a final render")
    print("clip -> %s  (+ out.srt)" % os.path.join(clip, "out.mp4"))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(make(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "check"))
