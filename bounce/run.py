"""Bounce engine runner: scene script -> baked JSON -> Blender frames -> captions -> MP4 + contact sheet.

    python bounce/run.py bounce/scenes/demo.py                    # 24 fps, 540x960 preview
    python bounce/run.py bounce/scenes/demo.py --fps 24 --res 1080x1920 --samples 32 --out bounce/out/demo_final
    python bounce/run.py bounce/scenes/walk.py --sheet-only        # bake + render, sheet of every frame, no mp4
    python bounce/run.py bounce/scenes/walk.py --curves            # also plot the channel curves (no Blender)

A scene script defines build() -> anim.Scene (see scenes/demo.py).
Outputs in --out (default bounce/out/<scene name>): bake.json, frames/0001.png..., sheet_NN.jpg, out.mp4,
curves.png.
"""
import argparse
import glob
import importlib.util
import json
import math
import os
import subprocess
import sys


def _settings():
    """The project's settings.py (finds Blender on Windows, Mac and Linux)."""
    import importlib.util
    p = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "settings.py"))
    spec = importlib.util.spec_from_file_location("settings", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "core"))
sys.path.insert(0, os.path.join(HERE, "moves"))
sys.path.insert(0, os.path.join(HERE, "tools"))
import anim  # noqa: E402



def blender_exe():
    return _settings().blender_exe()


def load_scene(path):
    spec = importlib.util.spec_from_file_location("scene_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build()


def _hash_assets(h, data):
    """The files the pictures are made of: the cast's own characters and faces by content, shared assets by size."""
    A = os.path.join(ROOT, "assets")
    for av in sorted(set((data.get("actors") or {}).values())):
        for d in ("avatars_classic", "avatars", "faces_by_avatar"):
            for f in sorted(glob.glob(os.path.join(A, d, str(av), "*"))):
                if os.path.isfile(f):
                    h.update(os.path.basename(f).encode() + open(f, "rb").read())
    for d in ("models", "textures", "fonts", "generated"):
        for f in sorted(glob.glob(os.path.join(A, d, "**", "*"), recursive=True)):
            if os.path.isfile(f):
                h.update(("%s %d" % (os.path.relpath(f, A).replace(os.sep, "/"), os.path.getsize(f))).encode())


def drop_broken_frames(fdir):
    """After a crash or power cut: delete the newest frame and every PNG that is empty or cut short, keep the rest."""
    done = sorted(glob.glob(os.path.join(fdir, "*.png")))
    bad = set(done[-1:])
    for f in done:
        with open(f, "rb") as fh:
            fh.seek(max(0, os.path.getsize(f) - 12))
            if b"IEND" not in fh.read():
                bad.add(f)
    for f in bad:
        os.remove(f)
    return len(done) - len(bad)


def render_stamp(args, bake, data):
    """Fingerprint of everything that decides the pictures: render settings, the baked animation, the render code,
    the characters and the shared assets. Same stamp = finished frames can be kept."""
    import hashlib
    h = hashlib.sha1(json.dumps([args.res, args.samples, args.quality, args.look, args.blur, args.dof,
                                 args.frames]).encode())
    h.update(open(bake, "rb").read())
    for f in sorted(glob.glob(os.path.join(HERE, "render", "**", "*.py"), recursive=True)):
        h.update(open(f, "rb").read())
    _hash_assets(h, data)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--blur", type=float, default=0.0)  # reference: no motion blur
    ap.add_argument("--dof", type=float, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--frames", default=None, help="a-b (1-based) render only these")
    ap.add_argument("--curves", action="store_true", help="plot channel curves only, no render")
    ap.add_argument("--sheet-only", action="store_true")
    ap.add_argument("--quality", default=None, help="preview | final (renderer default: auto by resolution)")
    ap.add_argument("--look", default=None, help="look preset override: day | night | interior")
    ap.add_argument("--keep", action="store_true", help="resume: keep frames already rendered, render the rest")
    ap.add_argument("--reuse", action="store_true",
                    help="skip the render when the baked animation, settings and render code are unchanged since "
                         "the frames in --out were made (a half-finished set is continued)")
    args = ap.parse_args()

    sc = load_scene(args.scene)
    out = args.out or os.path.join(HERE, "out", sc.name)
    os.makedirs(out, exist_ok=True)
    data = sc.bake(args.fps)
    bake = os.path.join(out, "bake.json")
    anim.save(data, bake)
    import plot_curves
    plot_curves.plot(sc, os.path.join(out, "curves.png"), fps=30)
    print("baked", len(data["frames"]), "frames ->", bake)
    if args.curves:
        return

    fdir = os.path.join(out, "frames")
    stamp, st = render_stamp(args, bake, data), os.path.join(out, "stamp.txt")
    if args.reuse:
        same = os.path.exists(st) and open(st).read().split()[:1] == [stamp]
        have = len(glob.glob(os.path.join(fdir, "*.png")))
        if same and have >= len(data["frames"]):
            print("unchanged: kept %d rendered frames" % have)
            print("done ->", out)
            return
        args.keep = same and have > 0
    open(st, "w").write(stamp + "\n")          # what these frames were drawn from (for a later --reuse)
    if os.path.isdir(fdir) and args.keep:              # resume: redo half-written frames, keep every good one
        print("resuming: %d good frames kept" % drop_broken_frames(fdir))
    elif os.path.isdir(fdir) and not args.frames:
        for f in glob.glob(os.path.join(fdir, "*.png")):
            os.remove(f)
    cmd = [blender_exe(), "-b", "--python", os.path.join(HERE, "render", "blender_render.py"), "--", bake, fdir,
           "--res", args.res, "--samples", str(args.samples), "--blur", str(args.blur), "--dof", str(args.dof)]
    if args.frames:
        cmd += ["--frames", args.frames]
    if args.quality:
        cmd += ["--quality", args.quality]
    if args.look:
        cmd += ["--look", args.look]
    if args.keep:
        cmd += ["--keep"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        print(r.stdout[-4000:])
        print(r.stderr[-4000:])
        sys.exit("render failed")
    import post
    post.captions(fdir, data)
    post.sheet(fdir, out, data["fps"])
    if not args.sheet_only:
        post.encode(fdir, os.path.join(out, "out.mp4"), data["fps"])
    print("done ->", out)


if __name__ == "__main__":
    main()
