"""Moves private work between Maki's two laptops (the GitHub repo is public, so these files never go there).

    python ezutachan/tools/share.py assets              music, references, extra sounds -> zips of up to 18 MB
    python ezutachan/tools/share.py pack <n>            episode n's source (script, voices, plan) -> one zip
    python ezutachan/tools/share.py unpack <zip>        put either zip in its place on this laptop

The zips land in ezutachan/share/ (not in git). Claude carries them through the private project library.
Keys, settings.json and finished videos are never packed. unpack never touches a finished episode, keeps the files it
replaces as *.before-unpack, and says when this laptop needs a "git pull" first.
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import brand  # noqa: E402

PART = 18e6                                   # bytes per zip
SHARE = os.path.join(brand.EZU, "share")
ASSETS = ("assets/audio/background-music", "assets/audio/sound-effects", "assets/references/ezutachan",
          "assets/references/washington")
ALLOWED = re.compile(r"assets/(audio|references)/[\w ./()&-]+|episodes/Ezutachan_Episode_\d{3,}/[\w ./()&-]+")
KINDS = (".mp3", ".wav", ".png", ".jpg", ".json", ".txt", ".md")


def git(*a):
    return subprocess.run(["git", *a], cwd=brand.ROOT, capture_output=True, text=True)


def pack(name, folders, what):
    os.makedirs(SHARE, exist_ok=True)
    out, files = os.path.join(SHARE, name), []
    for f in folders:
        for d, _, fs in os.walk(os.path.join(brand.EZU, *f.split("/"))):
            files += [os.path.join(d, x) for x in fs if x.lower().endswith(KINDS) and ".old." not in x
                      and ".before-unpack" not in x]
    if not files:
        sys.exit("nothing to pack")
    sums = {os.path.relpath(p, brand.EZU).replace("\\", "/"): hashlib.sha256(open(p, "rb").read()).hexdigest() for p in files}
    odd = [r for r in sums if not ALLOWED.fullmatch(r)]
    if odd:
        sys.exit("cannot pack these file names: " + ", ".join(odd))
    parts, size = [[]], 0
    for r in sums:                                         # the project library takes files up to 20 MB
        b = os.path.getsize(os.path.join(brand.EZU, *r.split("/")))
        if parts[-1] and size + b > PART:
            parts.append([])
            size = 0
        parts[-1].append(r)
        size += b
    for old in glob.glob(out[:-4] + "*.zip"):
        os.remove(old)
    for i, part in enumerate(parts, 1):
        f = out if len(parts) == 1 else "%s_%dof%d.zip" % (out[:-4], i, len(parts))
        info = dict(what=what if len(parts) == 1 else "%s, part %d of %d" % (what, i, len(parts)),
                    engine=git("rev-parse", "HEAD").stdout.strip(), files={r: sums[r] for r in part})
        with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("manifest.json", json.dumps(info, indent=1))
            for r in part:
                z.write(os.path.join(brand.EZU, *r.split("/")), r)
        print("%s (%d files, %.1f MB)" % (f, len(part), os.path.getsize(f) / 1e6))
    if git("status", "--porcelain").stdout.strip():
        print("  ! this laptop has engine changes that are not committed: the other laptop will not have them")


def unpack(path):
    with zipfile.ZipFile(path) as z:
        info = json.loads(z.read("manifest.json"))
        names = [n for n in z.namelist() if n != "manifest.json"]
        for n in names:                                    # only known folders, no way out of ezutachan/
            if not ALLOWED.fullmatch(n) or ".." in n.split("/") or not n.lower().endswith(KINDS):
                sys.exit("unexpected file in the zip, nothing was unpacked: " + n)
        if set(names) != set(info["files"]):
            sys.exit("the zip does not match its own list, nothing was unpacked")
        data = {n: z.read(n) for n in names}
    broken = [n for n in names if hashlib.sha256(data[n]).hexdigest() != info["files"][n]]
    if broken:
        sys.exit("damaged in transfer, nothing was unpacked: " + ", ".join(broken))
    for ep in {n.split("/")[1] for n in names if n.startswith("episodes/")}:
        if os.path.isfile(os.path.join(brand.EPISODES, ep, ep + ".mp4")):
            sys.exit("%s is already finished on this laptop: nothing was unpacked" % ep)
        script = os.path.join(brand.EPISODES, ep, "script.txt")
        theirs = data.get("episodes/%s/script.txt" % ep)
        if os.path.isfile(script) and theirs is not None and open(script, "rb").read() != theirs:
            sys.exit("%s here is a different story with the same number: nothing was unpacked" % ep)
    new = same = 0
    for n in names:
        p = os.path.join(brand.EZU, *n.split("/"))
        if os.path.isfile(p):
            if open(p, "rb").read() == data[n]:
                same += 1
                continue
            shutil.copyfile(p, p + ".before-unpack")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data[n])
        new += 1
    print("%s: %d files written, %d already the same" % (info["what"], new, same))
    if info["engine"] and git("merge-base", "--is-ancestor", info["engine"], "HEAD").returncode:
        print("  ! made with a newer engine (%s): run  git pull  here before rendering" % info["engine"][:7])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["assets"]:
        pack("ezutachan_private_assets.zip", ASSETS, "private assets")
    elif a[:1] == ["pack"] and len(a) == 2 and a[1].isdigit():
        ep = "Ezutachan_Episode_%03d" % int(a[1])
        if os.path.isfile(os.path.join(brand.EPISODES, ep, ep + ".mp4")):
            sys.exit(ep + " is finished already")
        pack(ep + "_source.zip", ["episodes/" + ep], ep)
    elif a[:1] == ["unpack"] and len(a) == 2:
        unpack(a[1])
    else:
        sys.exit(__doc__)
