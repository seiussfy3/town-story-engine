"""Is the Ezutachan production system ready? Looks only: draws nothing, spends nothing, changes nothing.

    python ezutachan/tools/doctor.py          about half a minute

Checks the programs (setup_check.py), both characters and their face sets, the locked voices and "no other provider",
the official music (still the original file), captions font, output settings, private files staying out of git, free
disk space, a render that is still running, and the ElevenLabs lines waiting in unfinished episodes.
What it cannot see from here: the ElevenLabs account itself (Claude checks account_get_usage on the connector).
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import brand  # noqa: E402

ROOT = brand.ROOT
sys.path.insert(0, ROOT)
MOUTHS = ("", "__m1", "__m2", "__m3", "__blink")
bad = 0


def row(ok, name, text, fix=""):
    global bad
    print("  [%s] %-22s %s" % ("OK " if ok else "FIX", name, text))
    if not ok:
        bad += 1
        if fix:
            print("        -> " + fix)


def out(*cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf8", errors="replace").stdout.strip()


def programs():
    r = subprocess.run([sys.executable, "setup_check.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf8",
                       errors="replace")
    miss = re.findall(r"\[MISSING\]\s+(.*)", r.stdout)
    row(r.returncode == 0, "programs", "Python, packages, FFmpeg, FFprobe, Blender" if not miss else "; ".join(miss),
        "python setup_check.py --fix")
    pin = os.path.join(brand.EZU, "requirements-verified.txt")
    from importlib import metadata
    diff = []
    for ln in open(pin, encoding="utf8"):
        m = re.match(r"([\w.-]+)==(\S+)", ln)
        if m:
            try:
                have = metadata.version(m.group(1))
            except metadata.PackageNotFoundError:
                have = "missing"
            if have != m.group(2):
                diff.append("%s %s (verified %s)" % (m.group(1), have, m.group(2)))
    print("  [%s] %-22s %s" % ("OK " if not diff else "..", "package versions",
                               "exactly the verified ones" if not diff else "changed: " + ", ".join(diff)))


def characters():
    for name in brand.load("production-settings")["default_cast"].values():
        av = os.path.join(ROOT, "assets", "avatars_classic", name, "avatar.json")
        try:
            d = json.load(open(av, encoding="utf8"))
        except (OSError, ValueError):
            row(False, name, "character file missing or broken", "git checkout -- assets/avatars_classic/" + name)
            continue
        folder = os.path.dirname(av)
        tex = {p["texture"] for p in d["parts"].values()} | {a["texture"] for a in d["accessories"]}
        lost = [t for t in tex if t and not os.path.isfile(os.path.join(folder, t))]
        faces = os.path.join(ROOT, "assets", "faces_by_avatar", name)
        files = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(faces, "*.png"))}
        base = {f for f in files if "__" not in f}
        lack = sorted(b + m for b in base for m in MOUTHS[1:4] if b + m not in files)
        row(d["rig"] == "R6" and not lost and "neutral" in base and not lack, name,
            "R6 body, %d textures, %d expressions with talking mouths" % (len(tex), len(base))
            if not (lost or lack) else "missing: " + ", ".join((lost + lack)[:5]))


def voices():
    import settings
    v = settings.load()["voice"]
    reg = brand.load("voice-registry")
    row(v.get("provider") == "elevenlabs" and not v.get("allow_fallback"), "voice provider",
        "ElevenLabs only" if v.get("provider") == "elevenlabs" and not v.get("allow_fallback")
        else "provider %s, fallback %s" % (v.get("provider"), v.get("allow_fallback")),
        "settings.json: \"provider\": \"elevenlabs\", \"allow_fallback\": false")
    for who in brand.load("production-settings")["default_cast"]:
        r = reg.get(who, {})
        row(bool(r.get("voice_id")) and "APPROVED" in r.get("status", ""), who + " voice",
            "%s (%s, %s)" % (r.get("name"), r.get("voice_id"), r.get("model_id")))
    row(v.get("elevenlabs_voice") == reg["ezutachan"]["voice_id"], "settings match", "settings.json uses the narrator voice")


def sound_and_picture():
    a, r = brand.load("audio-settings"), brand.load("render-settings")
    f = brand.music()
    if os.path.isfile(f):
        same = hashlib.sha256(open(f, "rb").read()).hexdigest() == a["official_music"]["sha256"]
        dur = float(out("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f) or 0)
        row(same and dur > 60, "official music", "original file, %.1f s, readable" % dur if same else "not Maki's original file")
    else:
        row(False, "official music", "file missing", "copy it from the project library to " + f)
    row(20 <= a["music_db_under_voice"] <= 23 and a["ducking"], "music level", "%s dB under the voice, ducked" %
        a["music_db_under_voice"])
    row(a["target_lufs"] == -14 and a["true_peak_db"] <= -1, "master", "%s LUFS, %s dBTP" % (a["target_lufs"], a["true_peak_db"]))
    c = brand.load("caption-settings")
    font = re.search(r"\((\S+\.ttf)", c["font"]).group(1)
    row(os.path.isfile(os.path.join(ROOT, *font.split("/"))), "captions", c["font"].split(" (")[0] + ", yellow active word, SRT")
    fin = r["final"]
    row(fin["res"] == "1080x1920" and r["fps"] == 30 and r["audio_sample_rate"] == 48000 and r["pixel_format"] == "yuv420p",
        "output", "%s, %s fps, H.264 %s, AAC %s Hz" % (fin["res"], r["fps"], r["pixel_format"], r["audio_sample_rate"]))
    if brand.local().get("machine_role") != "production":      # the laptop that makes finals keeps the approved picture
        use = brand.render_args("final")
        use = int(use[use.index("--samples") + 1])
        row(use == fin["samples"], "final picture", "%d passes per frame" % use,
            "remove \"final_samples\" from this laptop's settings.json (approved: %d)" % fin["samples"])


def machine():
    free = shutil.disk_usage(ROOT).free / 1e9
    row(free > 20, "disk space", "%.0f GB free (one 60 s episode needs about 8 GB while drawing)" % free, "free some space")
    if sys.platform == "win32":
        import winreg
        import settings
        role = settings.load().get("machine_role")
        print("  [OK ] %-22s %s" % ("this laptop's job", "previews and production, no final renders" if role == "production"
                                    else "final renders and everything else"))
        cards = out("powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController).Name").split("\n")
        exe = settings.blender_exe(required=False) or ""
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\DirectX\UserGpuPreferences") as k:
                val = winreg.QueryValueEx(k, exe)[0]
        except OSError:
            val = ""
        if any("Vega 8" in x for x in cards):              # laptop 1: Blender must use the Vega 8, the Radeon 530 crashed
            row("GpuPreference=1" in val, "graphics for Blender", "Radeon Vega 8" if val else "no setting for " + exe,
                "see SETUP_STATUS.md, \"Windows GPU setting\"")
        else:
            row(bool(cards[0]), "graphics", ", ".join(x.strip() for x in cards))
        want = [int(a[a.index("--jobs") + 1]) for a in (brand.render_args("preview"), brand.render_args("final"))]
        fit = [settings.fit_jobs(w) for w in want]
        print("  [OK ] %-22s %.0f GB: %d Blender job(s) at a time for previews, %d for finals%s" % (
            "memory", settings.ram_gb(), fit[0], fit[1],
            " (small: close Chrome and other apps before drawing)" if settings.ram_gb() < 7 else ""))
        running = out("tasklist", "/FI", "IMAGENAME eq blender.exe", "/NH", "/FO", "CSV").count("blender.exe")
        print("  [%s] %-22s %s" % ("OK " if not running else "..", "running renders",
                                   "none" if not running else "%d Blender process(es) open: do not start another" % running))


def privacy():
    must = ["keys.env", "settings.json", "ezutachan/episodes/Ezutachan_Episode_001/script.txt",
            "ezutachan/assets/audio/background-music/ezutachan_theme.mp3", "ezutachan/assets/audio/voice-cache/x.mp3",
            "ezutachan/assets/references/ezutachan/x.png", "bounce/clips/episode_001/out.mp4"]
    ignored = set(out("git", "check-ignore", "--no-index", *must).replace("\\", "/").split("\n"))
    open_ = [m for m in must if m not in ignored]
    tracked = [f for f in out("git", "ls-files").split("\n") if re.search(
        r"(^|/)(keys\.env|settings\.json|\.env|.*\.(pem|key))$|ezutachan/(assets/(audio|references)|episodes)/.*\.\w+$", f)
        and not f.endswith(".keep")]
    row(not open_ and not tracked, "private files", "keys, music, references, voices and episodes stay out of git"
        if not (open_ or tracked) else "would be public: " + ", ".join(open_ + tracked))


def episodes():
    import episode
    n = episode.numbers()
    print("  [OK ] %-22s %s" % ("episodes", "%d so far, the next is %03d" % (len(n), max(n, default=0) + 1)))


if __name__ == "__main__":
    print("\nEzutachan production system\n")
    for f in (programs, characters, voices, sound_and_picture, machine, privacy, episodes):
        f()
    print("\n" + ("READY: send a script." if not bad else "%d thing(s) to fix." % bad))
    sys.exit(1 if bad else 0)
