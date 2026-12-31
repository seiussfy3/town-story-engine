"""Checks an episode's source files before anything is drawn (no Blender, a second or two).

    python ezutachan/tools/preflight.py <source dir>          (script.txt, lines.json, plan.json, audio/)

Finds what the staging check cannot: a face, prop, sound, character or set the engine does not have (a missing face
or sound is otherwise skipped silently), lines without a voice, a voice id that is not the registered one, spoken
words that differ from Maki's script, plan text that differs from the lines, and wrong output settings.
make_clip.py runs it before every check, preview and final render.
"""
import difflib
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import brand  # noqa: E402

ROOT = brand.ROOT
B = os.path.join(ROOT, "bounce")
for p in ("core", "render", "tools"):
    sys.path.append(os.path.join(B, p))
import propinfo  # noqa: E402
import setinfo  # noqa: E402

A = os.path.join(ROOT, "assets")


def norm(text):
    """Spoken words only: no [tags], no punctuation."""
    return [w for w in (re.sub(r"[^a-z0-9']", "", t.lower().replace("’", "'"))
                        for t in re.sub(r"\[[^\]]*\]", " ", text).split()) if w]


def word_diff(a, b):
    return " ".join([d for d in difflib.ndiff(a, b) if d[:1] in "+-"][:10])


def avatars():
    return {os.path.basename(os.path.dirname(f)) for d in ("avatars_classic", "avatars")
            for f in glob.glob(os.path.join(A, d, "*", "avatar.json"))}


def face_aliases():
    src = open(os.path.join(B, "render", "blender_render.py"), encoding="utf8").read()
    return dict(re.findall(r'"(\w+)": "(\w+)"', src[src.index("FACE_ALIAS = {"):src.index("def face_image")]))


def has_face(face, avatar, alias):
    names = {face, alias.get(face, face)}
    return any(os.path.exists(os.path.join(d, n + ".png")) for n in names for d in (
        os.path.join(A, "faces_by_avatar", avatar), os.path.join(A, "generated", "faces_classic"),
        os.path.join(A, "generated", "faces")))


def sounds():
    src = open(os.path.join(ROOT, "audio_tools", "mix.py"), encoding="utf8").read()
    built = set(re.findall(r"^    '(\w+)': lambda", src, re.M)) | set(re.findall(r'"(\w+)": "\w+"', src))
    for d in (os.path.join(A, "sfx"), os.path.join(brand.EZU, "assets", "audio", "sound-effects")):
        built |= {re.sub(r"_\d+$", "", os.path.basename(f)[:-4]) for f in glob.glob(os.path.join(d, "*.wav"))}
    return built


def check(src):
    """-> (problems, notes)"""
    bad, notes = [], []
    P = lambda *a: os.path.join(src, *a)  # noqa: E731
    try:
        lines = json.load(open(P("lines.json"), encoding="utf8"))["lines"]
        plan = json.load(open(P("plan.json"), encoding="utf8"))
    except (OSError, ValueError, KeyError) as e:
        return ["cannot read the episode files: %s" % e], notes

    # voices
    for ln in lines:
        if ln.get("kind", "narration") not in ("narration", "dialogue", "thought"):
            bad.append("line %s: kind %r is not narration, dialogue or thought" % (ln["id"], ln["kind"]))
        if not os.path.isfile(P(ln["file"])):
            bad.append("line %s has no voice file yet (%s)" % (ln["id"], ln["file"]))
        elif not ln.get("words"):
            bad.append("line %s has no word times: run align_lines.py" % ln["id"])
        else:
            if norm(" ".join(w[0] for w in ln["words"])) != norm(ln["text"]):
                bad.append("line %s: the timed words are not the line's text (text changed after voicing?)" % ln["id"])
            t = [x for w in ln["words"] for x in w[1:3]]
            if any(b < a - 0.02 for a, b in zip(t, t[1:])):
                bad.append("line %s: word times run backwards" % ln["id"])
        reg = brand.voice(ln["speaker"])
        if not reg:
            notes.append("speaker %r is not in voice-registry.json: add them so the voice stays the same next time"
                         % ln["speaker"])
        elif ln.get("voice_id") and ln["voice_id"] != reg["voice_id"]:
            bad.append("line %s uses voice %s, but %s's registered voice is %s"
                       % (ln["id"], ln["voice_id"], ln["speaker"], reg["voice_id"]))
    said = [w for ln in lines for w in norm(ln["text"])]
    if os.path.isfile(P("spoken.txt")):                    # written by episode.py new from Maki's script
        script = norm(open(P("spoken.txt"), encoding="utf8").read())
        if script != said:
            bad.append("the lines are not Maki's exact script: " + word_diff(script, said))
    shown = [w for b in plan["beats"] for w in norm(b.get("text", ""))]
    if shown != said:
        bad.append("the plan's beats are not the spoken lines: " + word_diff(said, shown))

    # plan
    for key, want in (("fps", 30), ("face_style", "classic"), ("caption_style", "group")):
        if plan.get(key) != want:
            bad.append("plan.json %r must be %r (is %r)" % (key, want, plan.get(key)))
    have, cast = avatars(), plan.get("cast", {})
    for role, av in cast.items():
        if av not in have:
            bad.append("cast %s: there is no character %r (python make_video.py cast)" % (role, av))
    for who in brand.load("production-settings")["default_cast"]:
        if who not in cast:
            notes.append("%s is not in this episode's cast (both main characters are, unless the script has no place "
                         "for him)" % who.capitalize())
    if "washington" in cast.values() and "jax" in cast.values():
        bad.append("jax looks like Washington: cast someone else")
    alias, snd = face_aliases(), sounds()
    for i, b in enumerate(plan["beats"]):
        s = b.get("set", "baseplate")
        if s not in setinfo.SETS and s.replace("_night", "") not in setinfo.SETS:
            bad.append("beat %d: there is no set %r" % (i, s))
        for who in list(b.get("place", {})) + [d["who"] for d in b.get("do", []) if d.get("who")]:
            if who not in cast:
                bad.append("beat %d: %r is not in the cast" % (i, who))
        for d in b.get("do", []):
            if d.get("face") and d.get("who") in cast and not has_face(d["face"], cast[d["who"]], alias):
                bad.append("beat %d: there is no face %r for %s" % (i, d["face"], d["who"]))
            if d.get("item") and d["item"] not in propinfo.PROPS:
                bad.append("beat %d: there is no prop %r to hold" % (i, d["item"]))
            if d.get("do") == "sfx" and d.get("name") not in snd:
                bad.append("beat %d: there is no sound %r" % (i, d.get("name")))
        for p in b.get("props", []):
            if p.get("prop") and p["prop"] not in propinfo.PROPS:
                bad.append("beat %d: there is no prop %r" % (i, p["prop"]))
        for x in b.get("sfx", []):
            if x[0] not in snd:
                bad.append("beat %d: there is no sound %r" % (i, x[0]))
    if not os.path.isfile(brand.music()):
        bad.append("the official background music is missing: " + brand.music())
    return list(dict.fromkeys(bad)), list(dict.fromkeys(notes))


def main():
    bad, notes = check(sys.argv[1])
    for m in bad:
        print("  - " + m)
    for m in notes:
        print("  . note: " + m)
    print("preflight: %d problem(s)" % len(bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
