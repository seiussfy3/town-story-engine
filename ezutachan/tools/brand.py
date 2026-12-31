"""Reads ezutachan/config/*.json, so the settings files are what the tools really use (not only documentation).

    import brand
    brand.load("voice-registry")                 one config file
    brand.render_args("final")                   arguments for bounce/tools/story_render.py (preview | final)
    brand.music()                                full path of the official background music
    brand.voice("washington")                    {"voice_id", "model_id", "settings"} for a speaker
"""
import json
import os
import sys

os.environ["PYTHONUTF8"] = "1"                 # every step started from here reads and writes UTF-8 (curly quotes etc.)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EZU = os.path.join(ROOT, "ezutachan")
EPISODES = os.path.join(EZU, "episodes")


def load(name):
    return json.load(open(os.path.join(EZU, "config", name + ".json"), encoding="utf8"))


def music():
    return os.path.join(EZU, *load("audio-settings")["official_music"]["file"].split("/"))


def local():
    """This computer's own settings.json (machine_role, preview_jobs...)."""
    sys.path.insert(0, ROOT)
    import settings
    return settings.load()


def render_args(mode):
    r, a = dict(load("render-settings")[mode]), load("audio-settings")
    mine = local()
    r["jobs"] = mine.get(mode + "_jobs", r["jobs"])        # an upper limit: story_render.py lowers it to the memory
    if mode == "final" and mine.get("final_samples"):      # only where Maki agreed to it (laptop 2: 8, 2026-12-25)
        r["samples"] = int(mine["final_samples"])
    out = ["--res", r["res"], "--samples", str(r["samples"]), "--jobs", str(r["jobs"]),
           "--music-db", str(a["music_db_under_voice"])]
    if r.get("quality"):
        out += ["--quality", r["quality"]]
    amb = a.get("ambience", {})
    if amb.get("enabled"):
        out += ["--ambience", "--ambience-db", str(amb.get("extra_db_quieter", 0))]
    return out


def voice(speaker):
    """The registered voice of a speaker, or None (supporting characters join voice-registry.json "supporting")."""
    reg = load("voice-registry")
    v = reg.get(speaker) if isinstance(reg.get(speaker), dict) else reg.get("supporting", {}).get(speaker)
    if not v or not v.get("voice_id"):
        return None
    return dict(voice_id=v["voice_id"], model_id=v.get("model_id", "eleven_v4"), settings=v.get("settings", {}))


def cast_voices():
    reg = load("voice-registry")
    names = [k for k, v in reg.items() if isinstance(v, dict) and v.get("voice_id")]
    return names + [k for k, v in reg.get("supporting", {}).items() if isinstance(v, dict) and v.get("voice_id")]
