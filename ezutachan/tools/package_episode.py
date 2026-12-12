"""Package a rendered clip as an Ezutachan episode (the brief's delivery files) and write its QA report.

    python ezutachan/tools/package_episode.py <clip dir> <episode number> [--title "..."] [--thumb-time 9.4]
                                              [--lines ezutachan/.../lines.json] [--out ezutachan/episodes]

Writes ezutachan/episodes/Ezutachan_Episode_NNN/ (gitignored, private):
    Ezutachan_Episode_NNN.mp4             the video (re-muxed only if the audio is not AAC 48 kHz stereo)
    Ezutachan_Episode_NNN.srt             subtitles (the same word groups as the burned-in captions)
    Ezutachan_Episode_NNN_Thumbnail.png   1080x1920 frame + title in the caption style
    Ezutachan_Episode_NNN_Voiceover.mp3   the voice track alone (narration + dialogue, no music)
    Ezutachan_Episode_NNN_Script.txt      the spoken lines, speaker by speaker
    Ezutachan_Episode_NNN_Timeline.json   beats, shots, lines, captions and sound effects with times
    Ezutachan_Episode_NNN_Report.md       measured specs, loudness, staging check, credit use, review notes

Everything in the report is measured from the files (ffprobe / ffmpeg ebur128). Claude cannot watch or listen,
so the report always ends with what a person still has to check by eye and ear.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TARGET = dict(w=1080, h=1920, fps=30, vcodec="h264", pix_fmt="yuv420p", acodec="aac", rate=48000, lufs=-14.0,
              tp=-1.0)
CREDITS_PER_CHAR = 0.5            # eleven_v3 / v4, measured 2026-12-12 (budget-settings.json)


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    info = json.loads(r.stdout or "{}")
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})
    num, den = (v.get("r_frame_rate", "0/1").split("/") + ["1"])[:2]
    return dict(w=v.get("width"), h=v.get("height"), fps=round(float(num) / float(den or 1), 3),
                vcodec=v.get("codec_name"), pix_fmt=v.get("pix_fmt"), acodec=a.get("codec_name"),
                rate=int(a.get("sample_rate", 0) or 0), channels=a.get("channels"),
                duration=round(float(info.get("format", {}).get("duration", 0)), 2),
                size_mb=round(int(info.get("format", {}).get("size", 0)) / 1e6, 2))


def loudness(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    txt = r.stderr.split("Summary:")[-1]
    i = re.search(r"I:\s*(-?[\d.]+) LUFS", txt)
    tp = re.search(r"Peak:\s*(-?[\d.]+) dBFS", txt)
    lra = re.search(r"LRA:\s*(-?[\d.]+) LU", txt)
    return (float(i.group(1)) if i else None, float(tp.group(1)) if tp else None,
            float(lra.group(1)) if lra else None)


def thumbnail(video, t, title, out):
    from PIL import Image, ImageDraw, ImageFont
    tmp = out + ".frame.png"
    run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t, "-i", video, "-frames:v", "1", tmp], check=True)
    im = Image.open(tmp).convert("RGB").resize((TARGET["w"], TARGET["h"]), Image.LANCZOS)
    os.remove(tmp)
    if title:
        d = ImageDraw.Draw(im)
        font = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"), 112)
        words, lines, cur = title.upper().split(), [], ""
        for w in words:                                   # wrap to ~86 % of the width
            test = (cur + " " + w).strip()
            if d.textlength(test, font=font) > TARGET["w"] * 0.86 and cur:
                lines.append(cur)
                cur = w
            else:
                cur = test
        lines.append(cur)
        y = int(TARGET["h"] * 0.13)
        for k, ln in enumerate(lines[:3]):
            x = (TARGET["w"] - d.textlength(ln, font=font)) / 2
            fill = (255, 212, 0) if k == len(lines[:3]) - 1 else (255, 255, 255)
            d.text((x + 6, y + 8), ln, font=font, fill=(0, 0, 0))                 # drop shadow
            d.text((x, y), ln, font=font, fill=fill, stroke_width=11, stroke_fill=(0, 0, 0))
            y += 130
    im.save(out)


def default_thumb_time(plan, timings):
    """The first big reaction (shock / scream / cry face) a little after it starts, else 40 % in."""
    for b in plan.get("beats", []):
        for d in b.get("do", []):
            if d.get("do") == "face" and d.get("face") in ("shock", "scream", "terror", "cry", "sob", "angry"):
                at = d.get("at", 0)
                words = timings["words"]
                w0 = sum(len(bb["text"].split()) for bb in plan["beats"][:plan["beats"].index(b)])
                if isinstance(at, str) and at.startswith("w"):
                    k = min(len(words) - 1, w0 + int(re.match(r"w(\d+)", at).group(1)))
                    return timings["times"][k][0] + 0.35
                return timings["times"][min(len(words) - 1, w0)][0] + float(at) + 0.35
    return timings["duration"] * 0.4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("number", type=int)
    ap.add_argument("--title", default="")
    ap.add_argument("--thumb-time", type=float)
    ap.add_argument("--lines", help="lines.json used for the voices (to count characters / credits)")
    ap.add_argument("--out", default=os.path.join(ROOT, "ezutachan", "episodes"))
    a = ap.parse_args()

    clip = os.path.abspath(a.clip)
    name = "Ezutachan_Episode_%03d" % a.number
    out = os.path.join(a.out, name)
    os.makedirs(out, exist_ok=True)
    P = lambda suffix: os.path.join(out, name + suffix)  # noqa: E731
    src = os.path.join(clip, "out.mp4")
    if not os.path.isfile(src):
        sys.exit("no %s: render the clip first" % src)
    plan = json.load(open(os.path.join(clip, "plan.json")))
    tm = json.load(open(os.path.join(clip, "timings.json")))

    # video: copy, or re-mux the audio to AAC 48 kHz stereo if needed (picture is never re-encoded here)
    p = probe(src)
    if p["acodec"] == "aac" and p["rate"] == 48000 and p["channels"] == 2:
        shutil.copyfile(src, P(".mp4"))
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-ac", "2", "-movflags", "+faststart", P(".mp4")], check=True)
    p = probe(P(".mp4"))
    lufs, tp, lra = loudness(P(".mp4"))

    srt = os.path.join(clip, "out.srt")
    if os.path.isfile(srt):
        shutil.copyfile(srt, P(".srt"))
    vo = os.path.join(clip, "audio", "vo.wav")
    if os.path.isfile(vo):
        run(["ffmpeg", "-v", "error", "-y", "-i", vo, "-ar", "48000", "-b:a", "192k", P("_Voiceover.mp3")],
            check=True)
    lines = tm.get("lines", [])
    with open(P("_Script.txt"), "w") as f:
        if lines:
            for ln in lines:
                f.write("%s (%s): %s\n" % (ln["speaker"].upper(), ln["kind"], ln["text"]))
        else:
            f.write(" ".join(b["text"] for b in plan["beats"]) + "\n")
    tt = a.thumb_time if a.thumb_time is not None else default_thumb_time(plan, tm)
    tt = max(0.0, min(tt, p["duration"] - 0.1))
    thumbnail(P(".mp4"), tt, a.title, P("_Thumbnail.png"))

    groups_p = os.path.join(clip, "caption_groups.json")
    sfx_p = os.path.join(clip, "sfx.json")
    timeline = dict(episode=name, title=a.title, duration=p["duration"], fps=p["fps"],
                    beats=[dict(text=b["text"], set=b.get("set"), t0=b.get("_t0"), t1=b.get("_t1"),
                                shots=b.get("shots", []), do=b.get("do", [])) for b in plan["beats"]],
                    lines=lines, words=tm["words"], word_times=tm["times"],
                    captions=json.load(open(groups_p)) if os.path.isfile(groups_p) else None,
                    sfx=json.load(open(sfx_p)) if os.path.isfile(sfx_p) else None)
    json.dump(timeline, open(P("_Timeline.json"), "w"), indent=1)

    chk = run([sys.executable, os.path.join(ROOT, "make_video.py"), "check", os.path.basename(clip)], cwd=ROOT)
    chk_tail = [ln for ln in chk.stdout.strip().splitlines() if ln.strip()][-12:]
    chars, used = None, None
    if a.lines and os.path.isfile(a.lines):
        L = json.load(open(a.lines))
        used = L.get("credits_used") if isinstance(L, dict) else None     # what the account actually spent
        L = L.get("lines", L) if isinstance(L, dict) else L
        chars = sum(len(x.get("text", "")) for x in L)

    def ok(cond):
        return "PASS" if cond else "**FIX**"
    rows = [
        ("Resolution", "%sx%s" % (p["w"], p["h"]), "1080x1920", ok((p["w"], p["h"]) == (1080, 1920))),
        ("Frame rate", p["fps"], "30", ok(abs(p["fps"] - 30) < 0.01)),
        ("Video codec", "%s / %s" % (p["vcodec"], p["pix_fmt"]), "h264 / yuv420p",
         ok(p["vcodec"] == "h264" and p["pix_fmt"] == "yuv420p")),
        ("Audio", "%s %s Hz, %s ch" % (p["acodec"], p["rate"], p["channels"]), "aac 48000 Hz, 2 ch",
         ok(p["acodec"] == "aac" and p["rate"] == 48000 and p["channels"] == 2)),
        ("Loudness", "%s LUFS" % lufs, "-14 LUFS (+/-1)", ok(lufs is not None and abs(lufs - TARGET["lufs"]) <= 1.0)),
        ("True peak", "%s dBTP" % tp, "<= -1 dBTP", ok(tp is not None and tp <= TARGET["tp"] + 0.05)),
        ("Duration", "%s s" % p["duration"], "30-150 s (benchmark 8-15 s)", "info"),
    ]
    with open(P("_Report.md"), "w") as f:
        f.write("# %s%s\n\n" % (name, (" - " + a.title) if a.title else ""))
        f.write("## Measured specs\n\n| check | measured | target | result |\n|---|---|---|---|\n")
        for r in rows:
            f.write("| %s | %s | %s | %s |\n" % r)
        f.write("\nLoudness range: %s LU. File size: %s MB.\n\n" % (lra, p["size_mb"]))
        f.write("## Staging check (make_video.py check)\n\n```\n%s\n```\n\n" % "\n".join(chk_tail))
        f.write("## Voice lines\n\n")
        for ln in lines:
            f.write("- %.2f-%.2f s  %s (%s): %s\n" % (ln["t0"], ln["t1"], ln["speaker"], ln["kind"], ln["text"]))
        if used is not None:
            f.write("\nElevenLabs: %s credits spent (from the account), %d characters of script.\n" % (used, chars))
        elif chars is not None:
            f.write("\nElevenLabs: %d characters, about %d credits for one take of every line "
                    "(estimate at %.1f credits per character; voice tags add a little).\n"
                    % (chars, round(chars * CREDITS_PER_CHAR), CREDITS_PER_CHAR))
        f.write("\n## Files\n\n")
        for fn in sorted(os.listdir(out)):
            f.write("- %s\n" % fn)
        f.write("\n## Still to check by a person (Claude cannot watch or listen)\n\n"
                "- Voices: right words, natural delivery, no glitches.\n"
                "- Music level under the voices, and that the official theme is the one playing.\n"
                "- Lip sync looks in time on dialogue lines; narration lines keep mouths still.\n"
                "- Captions are readable on a phone and match what is said.\n")
    print("episode ->", out)
    for r in rows:
        print("  %-12s %-28s %s" % (r[0], r[1], r[3]))


if __name__ == "__main__":
    main()
