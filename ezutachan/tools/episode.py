"""The whole Ezutachan episode workflow, one step per command. Claude runs these; Maki only sends the script.

    python ezutachan/tools/episode.py new --script script.txt [--title "..."]   next free number + source folder
    python ezutachan/tools/episode.py voices <n>      lines that still need a voice (text, voice id, model, credits)
    python ezutachan/tools/episode.py store <n>       after downloading them: word times + voice cache
    python ezutachan/tools/episode.py check <n>       preflight + staging + continuity (no drawing)
    python ezutachan/tools/episode.py preview <n>     540x960 with contact sheets
    python ezutachan/tools/episode.py final <n>       1080x1920, then packages and measures the finished episode
    python ezutachan/tools/episode.py status [n]      what is done, how many frames are drawn

Folder: ezutachan/episodes/Ezutachan_Episode_NNN/ (private, not in git); clip: bounce/clips/episode_NNN/.
new writes script.txt (Maki's text, untouched), spoken.txt (only what is said), lines.json (speakers and voices) and
an empty plan.json to stage. Speaker labels ("Washington: ...", "NARRATOR: ...") and [directions] / (directions) are
production notes: they are kept with the line and never spoken.
Voices are made by Claude with the ElevenLabs connector, saved as the "file" of their line. A line whose text, voice,
model and settings did not change is never paid for twice (ezutachan/assets/audio/voice-cache/).
"""
import argparse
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

CACHE = os.path.join(brand.EZU, "assets", "audio", "voice-cache")
CREDITS_PER_CHAR = 0.5                       # eleven_v4 (budget-settings.json)
NARRATOR = ("narrator", "narration", "voiceover", "voice over", "voice-over", "vo", "v.o.", "v.o")
ALIAS = {"ezu": "ezutachan", "e": "ezutachan", "w": "washington", "wash": "washington"}
MAX_CHARS = 170                              # longer narration is split at sentence ends: shorter takes, safer timing


def folder(n):
    return os.path.join(brand.EPISODES, "Ezutachan_Episode_%03d" % int(n))


def numbers():
    return sorted(int(m.group(1)) for d in os.listdir(brand.EPISODES)
                  for m in [re.fullmatch(r"Ezutachan_Episode_(\d+)", d)] if m)


def read(n, name="lines.json"):
    return json.load(open(os.path.join(folder(n), name), encoding="utf8"))


def write(n, name, data):
    json.dump(data, open(os.path.join(folder(n), name), "w", encoding="utf8"), indent=1, ensure_ascii=False)


# ------------------------------------------------------------------ script -> lines

def speaker_of(label):
    """'WASHINGTON (whispering)' -> (speaker, kind, direction), or None when it is not a speaker label."""
    m = re.fullmatch(r"\s*([^()\[\]]+?)\s*(?:[(\[]([^)\]]*)[)\]])?\s*", label)
    if not m:
        return None
    raw, note = m.group(1).strip(" *_"), (m.group(2) or "").strip()
    name = ALIAS.get(raw.lower(), raw.lower())
    if name in NARRATOR:
        return "ezutachan", "narration", note
    known = name in brand.cast_voices()
    if not known and not (raw.isupper() and len(raw.split()) <= 3 and not re.search(r"\d", raw)):
        return None
    kind = "dialogue"
    if re.search(r"\b(v\.?o\.?|voice ?over|narrat\w*)\b", note, re.I):
        kind = "narration"
    elif re.search(r"\b(think\w*|thought\w*|in (his|her|their) head)\b", note, re.I):
        kind = "thought"
    return re.sub(r"\W+", "_", name).strip("_"), kind, note


def parse(text):
    """-> [{"speaker", "kind", "text", "direction"}]: every spoken word once, in order; directions kept aside."""
    out, pending = [], []
    for para in text.replace("\r", "").split("\n"):
        para = para.strip()
        if not para or re.fullmatch(r"[-=*_#\s]+", para):
            continue
        if re.fullmatch(r"\*{0,2}[\[(].*[\])]\*{0,2}", para) and not re.search(r"[\])].*[\[(]", para):
            pending.append(para.strip("*[]() "))                 # a whole line of direction
            continue
        who, kind, note, body = "ezutachan", "narration", "", para
        m = re.match(r"([^:“\"]{1,40}):\**\s*(.*)$", para)
        sp = speaker_of(m.group(1)) if m else None
        if sp:
            (who, kind, note), body = sp, m.group(2)
        elif m and re.match(r"(scene|setting|location|sfx|sound|music|camera|visual|title|cut to|fade)\b", m.group(1), re.I):
            pending.append(para)
            continue
        notes = pending + ([note] if note else []) + re.findall(r"[(\[]([^)\]]*)[)\]]", body)
        body = re.sub(r"\s+", " ", re.sub(r"[(\[][^)\]]*[)\]]", " ", body)).strip(" *_")
        body = re.sub(r"\s+([,.!?;:])", r"\1", body)
        if kind == "dialogue" and len(body) > 1 and body[0] in "\"“" and body[-1] in "\"”":
            body = body[1:-1].strip()
        if not body:
            pending = notes
            continue
        pending = []
        for k, part in enumerate(split(body)):
            out.append(dict(speaker=who, kind=kind, text=part, direction="; ".join(notes) if k == 0 else ""))
    if pending and out:
        out[-1]["direction"] = "; ".join(x for x in [out[-1]["direction"], "after: " + "; ".join(pending)] if x)
    return out


def split(body):
    if len(body) <= MAX_CHARS:
        return [body]
    out, cur = [], ""
    for s in re.findall(r".+?(?:[.!?…]+[\"'”’)]*(?=\s|$)|$)", body):
        s = s.strip()
        if s and cur and len(cur) + len(s) + 1 > MAX_CHARS:
            out.append(cur)
            cur = s
        elif s:
            cur = (cur + " " + s).strip()
    return out + ([cur] if cur else [])


def cmd_new(a):
    text = open(a.script, encoding="utf-8-sig").read() if a.script else a.text
    if not (text or "").strip():
        sys.exit("give the script: --script file.txt or --text \"...\"")
    lines = parse(text)
    if not lines:
        sys.exit("no spoken words found in that script")
    n = max(numbers(), default=0) + 1
    d = folder(n)
    os.makedirs(os.path.join(d, "audio"))                        # fails if it exists: never overwrites an episode
    open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(text)
    open(os.path.join(d, "spoken.txt"), "w", encoding="utf8").write("\n".join(x["text"] for x in lines) + "\n")
    L = []
    for i, x in enumerate(lines, 1):
        v = brand.voice(x["speaker"]) or {}
        L.append(dict(id="l%d" % i, speaker=x["speaker"], kind=x["kind"], direction=x["direction"],
                      file="audio/l%d_%s.mp3" % (i, x["speaker"]), voice_id=v.get("voice_id", ""),
                      model_id=v.get("model_id", "eleven_v4"), text=x["text"]))
    write(n, "lines.json", dict(title=a.title or "", credits_used=0, tail=1.2, lines=L))
    cast = dict(brand.load("production-settings")["default_cast"])
    for x in L:
        cast.setdefault(x["speaker"], "")                        # supporting cast: choose (make_video.py cast)
    write(n, "plan.json", dict(fps=30, face_style="classic", caption_style="group", cast=cast,
                               beats=[dict(text=x["text"], set="", place={}, do=[], shots=[]) for x in L]))
    words = sum(len(x["text"].split()) for x in L)
    print("episode %03d -> %s" % (n, d))
    for x in L:
        print("  %-4s %-11s %-9s %s%s" % (x["id"], x["speaker"], x["kind"], x["text"],
                                          "   {%s}" % x["direction"] if x["direction"] else ""))
    print("%d lines, %d words, about %d s of speech. Check speakers and kinds above, then stage plan.json."
          % (len(L), words, round(words / 2.3)))
    for s in sorted({x["speaker"] for x in L if not x["voice_id"]}):
        print("  ! %s has no registered voice: pick one and add it to config/voice-registry.json \"supporting\"" % s)


# ------------------------------------------------------------------ voices and their cache

def key(ln):
    v = brand.voice(ln["speaker"]) or {}
    return hashlib.sha1(json.dumps([ln["text"], ln.get("voice_id"), ln.get("model_id", "eleven_v4"),
                                    v.get("settings", {})], ensure_ascii=False).encode()).hexdigest()[:20]


def cmd_voices(a):
    d, L = folder(a.n), read(a.n)
    need = []
    for ln in L["lines"]:
        if not ln.get("voice_id"):
            ln["voice_id"] = (brand.voice(ln["speaker"]) or {}).get("voice_id", "")
        k, f = key(ln), os.path.join(d, ln["file"])
        if os.path.isfile(f) and ln.get("voiced") == k:
            continue
        c = os.path.join(CACHE, k)
        if os.path.isfile(c + ".mp3"):
            shutil.copyfile(c + ".mp3", f)
            ln.update(voiced=k, words=json.load(open(c + ".json", encoding="utf8"))["words"])
            print("  %-4s from the cache (0 credits)" % ln["id"])
            continue
        if os.path.isfile(f) and ln.get("voiced"):               # text or voice changed since this take
            os.replace(f, f[:-4] + ".old.mp3")
        if not os.path.isfile(f):
            ln.pop("voiced", None)
            ln.pop("words", None)
        need.append((ln, os.path.isfile(f)))
    write(a.n, "lines.json", L)
    todo = [ln for ln, there in need if not there]
    for ln in todo:
        print("  NEED %-4s voice %s  %s  -> %s\n       %s" % (ln["id"], ln["voice_id"] or "(none!)",
                                                              ln.get("model_id", "eleven_v4"), ln["file"], ln["text"]))
    if len(need) > len(todo):
        print("  %d downloaded line(s) not stored yet: run  episode.py store %s" % (len(need) - len(todo), a.n))
    chars = sum(len(ln["text"]) for ln in todo)
    print("%d line(s) to make, %d characters, about %d credits (one take each)" % (
        len(todo), chars, round(chars * CREDITS_PER_CHAR)))


def cmd_store(a):
    d, p = folder(a.n), os.path.join(folder(a.n), "lines.json")
    code = subprocess.run([sys.executable, os.path.join(HERE, "align_lines.py"), p]).returncode
    os.makedirs(CACHE, exist_ok=True)
    L = read(a.n)
    for ln in L["lines"]:
        f = os.path.join(d, ln["file"])
        if os.path.isfile(f) and ln.get("words"):
            k = ln["voiced"] = key(ln)
            if not os.path.isfile(os.path.join(CACHE, k + ".mp3")):
                shutil.copyfile(f, os.path.join(CACHE, k + ".mp3"))
            json.dump(dict(text=ln["text"], voice_id=ln.get("voice_id"), model_id=ln.get("model_id"), words=ln["words"]),
                      open(os.path.join(CACHE, k + ".json"), "w", encoding="utf8"), ensure_ascii=False)
    write(a.n, "lines.json", L)
    print("%d of %d lines voiced and timed" % (sum(1 for x in L["lines"] if x.get("voiced")), len(L["lines"])))
    return code


# ------------------------------------------------------------------ build

def clip_name(n):
    return "episode_%03d" % int(n)


def cmd_build(a):
    import make_clip
    code = make_clip.make(folder(a.n), clip_name(a.n), a.cmd)
    if code or a.cmd != "final":
        return code
    title = a.title or read(a.n).get("title", "")
    cmd = [sys.executable, os.path.join(HERE, "package_episode.py"),
           os.path.join(brand.ROOT, "bounce", "clips", clip_name(a.n)), str(int(a.n)),
           "--lines", os.path.join(folder(a.n), "lines.json"), "--title", title]
    return subprocess.run(cmd + (["--replace"] if a.replace else [])).returncode


def cmd_status(a):
    for n in ([int(a.n)] if a.n else numbers()):
        d, c = folder(n), os.path.join(brand.ROOT, "bounce", "clips", clip_name(n))
        L = read(n)["lines"] if os.path.isfile(os.path.join(d, "lines.json")) else []
        tm = os.path.join(c, "timings.json")
        total = round(json.load(open(tm))["duration"] * 30) if os.path.isfile(tm) else 0
        res = ""
        frames = glob.glob(os.path.join(c, "segs", "*", "frames", "*.png"))
        if frames:
            from PIL import Image
            res = " at %dx%d" % Image.open(max(frames, key=os.path.getmtime)).size
        done = os.path.isfile(os.path.join(d, os.path.basename(d) + ".mp4"))
        print("episode %03d: %d/%d lines voiced, %d of %d frames drawn%s, %s" % (
            n, sum(1 for x in L if x.get("voiced")), len(L), len(frames), total, res,
            "FINISHED" if done else "not finished"))
    if not numbers():
        print("no episodes yet: the first one will be 001")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["new", "voices", "store", "check", "preview", "final", "status"])
    ap.add_argument("n", nargs="?", help="episode number")
    ap.add_argument("--script")
    ap.add_argument("--text")
    ap.add_argument("--title", default="")
    ap.add_argument("--replace", action="store_true", help="final: replace an already finished episode (a redo Maki asked for)")
    a = ap.parse_args()
    if a.cmd not in ("new", "status") and not a.n:
        ap.error("give the episode number")
    if a.n and not os.path.isdir(folder(a.n)):
        sys.exit("there is no episode %s in %s" % (a.n, brand.EPISODES))
    if a.cmd == "final" and not a.replace and os.path.isfile(os.path.join(folder(a.n), os.path.basename(folder(a.n)) + ".mp4")):
        sys.exit("episode %s is finished already (--replace only for a redo Maki asked for)" % a.n)
    f = dict(new=cmd_new, voices=cmd_voices, store=cmd_store, status=cmd_status).get(a.cmd, cmd_build)
    sys.exit(f(a) or 0)


if __name__ == "__main__":
    main()
