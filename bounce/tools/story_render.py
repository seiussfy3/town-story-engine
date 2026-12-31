"""Render a segmented story clip end to end.

    python bounce/tools/story_render.py <clip_dir> [--res 540x960] [--samples 12] [--quality preview|final]
                                        [--segs 0,3,5] [--only-post] [--resume]

--resume keeps every segment whose animation, settings and render code did not change since its frames were made
(after a stop: sleep, crash, power cut; or after fixing one beat), and continues a half-finished segment from its
last frame. The stamp also covers the characters and assets/, so --resume is always safe: anything that changed is
drawn again. While it runs, Windows is told not to idle-sleep, and a second render of the same clip is refused.

<clip_dir>/story.py defines SEGMENTS and build(index); timings.json holds word times; audio/vo.wav the voice.
Steps: each segment -> run.py (frames in <clip>/segs/<i>/frames) -> joined into <clip>/frames (absolute numbering)
-> word captions (1-2 words, just below the middle) -> sfx.json from the segments' "sfx" effects + impacts
-> audio mix (audio_tools/mix.py) -> <clip>/out.mp4.
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import post  # noqa: E402
import settings  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="540x960")
ap.add_argument("--samples", type=int, default=None,
                help="default: settings.json final_samples for --quality final (16), otherwise 12")
ap.add_argument("--quality", default=None)
ap.add_argument("--segs", default=None)
ap.add_argument("--only-post", action="store_true")
ap.add_argument("--ambience", action="store_true", help="add per-set ambience beds (off by default: user 2026-11-18)")
ap.add_argument("--ambience-db", type=float, default=0.0, help="ambience this much quieter than the set's own level")
ap.add_argument("--jobs", type=int, default=3, help="segments rendered at the same time")
ap.add_argument("--grade", default="vivid", help="colour grade preset from grade.py, or none")
ap.add_argument("--music-db", default="21", help="music bed level under the voice, dB")
ap.add_argument("--resume", action="store_true",
                help="keep segments whose baked animation, settings and render code are unchanged; finish "
                     "half-done ones (after a stop, or after fixing one beat)")
args = ap.parse_args()
if args.samples is None:
    args.samples = int(settings.load()["final_samples"] or 16) if args.quality == "final" else 12
    if not args.only_post:
        print("drawing passes per frame: %d" % args.samples, flush=True)
warn = settings.stay_awake()                 # 2026-12-25: the laptop fell asleep in the middle of a render
if warn:
    print("WARNING:", warn, flush=True)
clip = os.path.abspath(args.clip)
jobs = settings.fit_jobs(args.jobs)          # never start more Blenders than this computer's memory can hold
if jobs < args.jobs and not args.only_post:
    print("drawing %d beat(s) at a time instead of %d: this computer has %.0f GB of memory"
          % (jobs, args.jobs, settings.ram_gb()), flush=True)

spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
FPS = story.FPS
segs = list(range(len(story.SEGMENTS))) if not args.segs else [int(s) for s in args.segs.split(",")]


def pid_running(pid):
    if sys.platform == "win32":
        r = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH", "/FO", "CSV"], capture_output=True, text=True)
        return '"%d"' % pid in r.stdout and "python" in r.stdout.lower()
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def lock_clip():
    """Two renders of one clip would delete each other's frames."""
    import atexit
    lock = os.path.join(clip, "render.lock")
    if os.path.exists(lock):
        old = open(lock).read().strip()
        if old.isdigit() and int(old) != os.getpid() and pid_running(int(old)):
            sys.exit("this clip is already being rendered (process %s): wait for it, or stop it first" % old)
    open(lock, "w").write(str(os.getpid()))
    atexit.register(lambda: os.path.exists(lock) and os.remove(lock))


lock_clip()

# ------------------------------------------------------------------ 1. render segments
if not args.only_post:
    from concurrent.futures import ThreadPoolExecutor

    def render_seg(i):
        out = os.path.join(clip, "segs", str(i))
        cmd = [sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS),
               "--res", args.res, "--samples", str(args.samples), "--sheet-only", "--out", out]
        if args.quality:
            cmd += ["--quality", args.quality]
        if args.resume:
            cmd += ["--reuse"]
        os.makedirs(out, exist_ok=True)
        env = dict(os.environ, SEG=str(i))
        waited = 0.0
        for attempt in range(12):        # Blender dies when Windows sleeps or the GPU driver resets: carry on from
            r = subprocess.run(cmd, env=env, capture_output=True, text=True)   # the frames already made (--keep)
            ok = "done ->" in r.stdout
            if ok:
                break
            n = len(glob.glob(os.path.join(out, "frames", "*.png")))
            text = r.stdout + r.stderr
            # 2026-12-15: overnight the PC slept and every new Blender crashed creating its GPU context
            # (EXCEPTION_ACCESS_VIOLATION in GPU_fence_signal); the beats that had no frames yet gave up at once.
            # A crash like that is the machine, not the scene: wait (up to ~30 min in all) and try again.
            gpu = "EXCEPTION_ACCESS_VIOLATION" in text and "Traceback" not in text
            if not n and not gpu:
                break                    # a real error in the scene or the code: report it
            if waited >= 1800:
                break
            pause = 0 if (n and not gpu) else min(300, 30 * 2 ** min(attempt, 4))
            print("segment %d %s stopped after %d frames, continuing it%s" % (
                i, story.SEGMENTS[i][0], n, " in %d s (Blender could not start drawing)" % pause if pause else ""),
                flush=True)
            time.sleep(pause)
            waited += pause
            if n and "--keep" not in cmd:
                cmd += ["--keep"]
        kept = " (unchanged, kept)" if "unchanged:" in r.stdout else ""
        print("segment %d %s %s%s" % (i, story.SEGMENTS[i][0], "ok" if ok else "FAILED", kept), flush=True)
        if not ok:
            print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
        return ok

    with ThreadPoolExecutor(jobs) as ex:
        results = list(ex.map(render_seg, segs))
    if not all(results):
        sys.exit(1)

# ------------------------------------------------------------------ 2. join frames
fdir = os.path.join(clip, "frames")
os.makedirs(fdir, exist_ok=True)
for f in glob.glob(os.path.join(fdir, "*.png")):
    os.remove(f)
import foley  # noqa: E402
sfx, pairs, amb = [], [], []
plan_p = os.path.join(clip, "plan.json")
plan = json.load(open(plan_p, encoding="utf8")) if os.path.exists(plan_p) else {}
use_amb = args.ambience and plan.get("ambience", True)      # plan.json "ambience": false switches it off per video
prev_set = None
for i, (name, t0, t1, set_name, fn) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(t0, t1)
    src = sorted(glob.glob(os.path.join(clip, "segs", str(i), "frames", "*.png")))
    if len(src) != f1 - f0:
        print("segment %d has %d frames, expected %d" % (i, len(src), f1 - f0))
        if not src or f1 - f0 - len(src) > 2:                # a hole would cut the video short: never hide it
            sys.exit("segment %d is not finished: run the same render again, it continues from its last frame" % i)
        src += [src[-1]] * (f1 - f0 - len(src))              # rounding: hold the last frame
    bake = json.load(open(os.path.join(clip, "segs", str(i), "bake.json")))
    if args.grade != "none":                 # house interiors get their own calmer grade (grade.LOOK_GRADE)
        import grade
        gp = grade.preset_for(set_name, args.grade, bake.get("look"))
    else:
        gp = "none"
    for k, s in enumerate(src[: f1 - f0]):
        pairs.append((s, os.path.join(fdir, "%04d.png" % (f0 + k + 1)), gp))
    base = f0 / FPS
    fx, bed = foley.segment(bake, base, set_name, prev_set)
    sfx += fx
    if bed and use_amb:                # quiet place sound under everything (street, hallway, park...)
        amb.append(bed[:3] + [bed[3] + args.ambience_db])
    prev_set = set_name
    for e in bake.get("effects", []):
        if e["kind"] == "sfx":
            sfx.append([round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")])
if args.grade != "none":
    import grade
    grade.grade_files(pairs, args.grade)
else:
    for s, d, _g in pairs:
        shutil.copyfile(s, d)
sfx.sort(key=lambda e: e[0])
json.dump(sfx, open(os.path.join(clip, "sfx.json"), "w"))
json.dump(amb, open(os.path.join(clip, "amb.json"), "w"))

# ------------------------------------------------------------------ 3. word captions (one word at a time, lowercase)
tm = json.load(open(os.path.join(clip, "timings.json")))
words, times = tm["words"], tm["times"]
cp = os.path.join(clip, "captions.json")       # a dub (tools/dub.py): staging keeps the source words, captions
if os.path.exists(cp):                         # show the spoken language
    c = json.load(open(cp, encoding="utf8"))
    words, times = c["words"], c["times"]
caps = []
for k, w in enumerate(words):
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    text = w.strip('".,!?;:¿¡').lower()
    if text:
        caps.append([t0, t1, text, "word"])
cap_style = plan.get("caption_style", "word")
if cap_style == "group":                       # Ezutachan default: 2-4 words, yellow active word, + SRT file
    breaks = [ln["w0"] for ln in tm.get("lines", [])]
    groups = post.group_captions(words, times, tm["duration"], breaks)
    json.dump(groups, open(os.path.join(clip, "caption_groups.json"), "w"), indent=1)
    post.group_burn(fdir, groups, FPS)
    post.write_srt(groups, os.path.join(clip, "out.srt"))
else:
    data = dict(fps=FPS, captions=caps, effects=[])
    post.captions(fdir, data)

# ------------------------------------------------------------------ 4. audio + encode
subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "mix.py"), "%.3f" % tm["duration"]], cwd=clip,
               check=True, env=dict(os.environ, MUSIC_DB=args.music_db))
post.sheet(fdir, clip, FPS, per=FPS * 3, cols=8, w=120)
silent = os.path.join(clip, "silent.mp4")
post.encode(fdir, silent, FPS)
out = os.path.join(clip, "out.mp4")
nfr = len(glob.glob(os.path.join(fdir, "*.png")))    # -shortest dropped 1-3 end frames: pad the audio, cut at the video
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(clip, "audio", "final_audio.wav"),
                "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-t", "%.4f" % (nfr / FPS), out], check=True)
print("done ->", out)
