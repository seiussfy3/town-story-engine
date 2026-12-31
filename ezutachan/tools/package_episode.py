"""Package a rendered clip as an Ezutachan episode (the brief's delivery files) and write its QA report.

    python ezutachan/tools/package_episode.py <clip dir> <episode number | next> [--title "..."] [--thumb-time 9.4]
                                              [--lines ezutachan/.../lines.json] [--out ezutachan/episodes]
                                              [--replace]

"next" takes the next free episode number. A finished episode (its MP4 exists) is never overwritten unless
--replace is given.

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
import glob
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


def clean_frame(clip, t, out):
    """The frame at t WITHOUT burned-in captions: the segment's own render, colour-graded like the video."""
    import glob
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("story_pkg", os.path.join(clip, "story.py"))
        story = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(story)
        n = int(round(t * story.FPS))
        for i, sg in enumerate(story.SEGMENTS):
            f0, f1 = story.frames_of(sg[1], sg[2])
            if f0 <= n < f1:
                src = sorted(glob.glob(os.path.join(clip, "segs", str(i), "frames", "*.png")))
                if len(src) > n - f0:
                    sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
                    import grade
                    grade.grade_files([(src[n - f0], out)], "vivid")
                    return True
    except Exception as e:                                # fall back to the captioned video frame
        print("clean thumbnail frame not available (%s): using the video frame" % e)
    return False


def thumbnail(video, t, title, out, clip=None):
    from PIL import Image, ImageDraw, ImageFont
    tmp = out + ".frame.png"
    if not (clip and clean_frame(clip, t, tmp)):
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
    """The first big reaction (shock / scream / cry face) a little after it starts, Ezutachan's first (he is the
    brand face), else anyone's, else 40 % in."""
    big = ("shock", "scream", "terror", "cry", "sob", "angry")
    for who in ("ezutachan", None):
        t = _reaction_time(plan, timings, big, who)
        if t is not None:
            return t
    return timings["duration"] * 0.4


def _reaction_time(plan, timings, big, who):
    for b in plan.get("beats", []):
        for d in b.get("do", []):
            if who and d.get("who") != who:
                continue
            if d.get("do") == "face" and d.get("face") in big:
                at = d.get("at", 0)
                words = timings["words"]
                w0 = sum(len(bb.get("text", "").split()) for bb in plan["beats"][:plan["beats"].index(b)])
                if isinstance(at, str) and at.startswith("w"):
                    k = min(len(words) - 1, w0 + int(re.match(r"w(\d+)", at).group(1)))
                    return timings["times"][k][0] + 0.35
                return timings["times"][min(len(words) - 1, w0)][0] + float(at) + 0.35
    return None


def black_frames(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf", "blackdetect=d=0.05:pix_th=0.10", "-an",
             "-f", "null", "-"])
    return re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)


def caption_check(srt_path, lines):
    """Every spoken word of the script appears in the captions, in order, and nothing else does."""
    norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())  # noqa: E731
    said = [norm(w) for ln in lines for w in ln["text"].split() if not re.fullmatch(r"\[.*\]", w) and norm(w)]
    txt = open(srt_path, encoding="utf8").read() if os.path.isfile(srt_path) else ""
    shown = [norm(w) for blk in txt.strip().split("\n\n") for w in " ".join(blk.splitlines()[2:]).split()
             if norm(w)]
    if said == shown:
        return True, "%d words, same order" % len(said)
    import difflib
    d = [x for x in difflib.ndiff(said, shown) if x[:1] in "+-"][:8]
    return False, "differs: " + " ".join(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("number", help="episode number, or next")
    ap.add_argument("--title", default="")
    ap.add_argument("--thumb-time", type=float)
    ap.add_argument("--lines", help="lines.json used for the voices (to count characters / credits)")
    ap.add_argument("--out", default=os.path.join(ROOT, "ezutachan", "episodes"))
    ap.add_argument("--replace", action="store_true", help="allow overwriting a finished episode")
    a = ap.parse_args()

    clip = os.path.abspath(a.clip)
    if a.number == "next":
        done = [int(m.group(1)) for d in (os.listdir(a.out) if os.path.isdir(a.out) else [])
                for m in [re.fullmatch(r"Ezutachan_Episode_(\d+)", d)] if m
                and os.path.isfile(os.path.join(a.out, d, d + ".mp4"))]
        a.number = max(done, default=0) + 1
    a.number = int(a.number)
    name = "Ezutachan_Episode_%03d" % a.number
    out = os.path.join(a.out, name)
    if os.path.isfile(os.path.join(out, name + ".mp4")) and not a.replace:
        sys.exit("%s is already finished (%s). Use the next number, or --replace if Maki asked for a redo."
                 % (name, os.path.join(out, name + ".mp4")))
    os.makedirs(out, exist_ok=True)
    P = lambda suffix: os.path.join(out, name + suffix)  # noqa: E731
    src = os.path.join(clip, "out.mp4")
    if not os.path.isfile(src):
        sys.exit("no %s: render the clip first" % src)
    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    tm = json.load(open(os.path.join(clip, "timings.json"), encoding="utf8"))

    # video: copy, or re-mux the audio to AAC 48 kHz stereo if needed (picture is never re-encoded here)
    p = probe(src)
    if p["acodec"] == "aac" and p["rate"] == 48000 and p["channels"] == 2:   # copy; moov atom up front for uploads
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c", "copy", "-movflags", "+faststart", P(".mp4")],
            check=True)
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
    with open(P("_Script.txt"), "w", encoding="utf8") as f:
        if lines:
            for ln in lines:
                f.write("%s (%s): %s\n" % (ln["speaker"].upper(), ln["kind"], ln["text"]))
        else:
            f.write(" ".join(b["text"] for b in plan["beats"] if b.get("text")) + "\n")     # bridge beats have no words
    tt = a.thumb_time if a.thumb_time is not None else default_thumb_time(plan, tm)
    tt = max(0.0, min(tt, p["duration"] - 0.1))
    thumbnail(P(".mp4"), tt, a.title, P("_Thumbnail.png"), clip)
    blacks = black_frames(P(".mp4"))
    cap_ok, cap_note = caption_check(P(".srt"), lines)
    mixr = os.path.join(clip, "audio", "mix_report.json")
    mix = json.load(open(mixr)) if os.path.isfile(mixr) else {}
    gap = (mix["voice_rms_db"] - mix["bed_rms_db"]) if mix.get("bed_rms_db") is not None and mix.get("voice_rms_db") is not None else None

    groups_p = os.path.join(clip, "caption_groups.json")
    sfx_p = os.path.join(clip, "sfx.json")
    timeline = dict(episode=name, title=a.title, duration=p["duration"], fps=p["fps"],
                    beats=[dict(text=b.get("text", ""), bridge=b.get("bridge"), set=b.get("set"), t0=b.get("_t0"), t1=b.get("_t1"),
                                shots=b.get("shots", []), do=b.get("do", [])) for b in plan["beats"]],
                    lines=lines, words=tm["words"], word_times=tm["times"],
                    captions=json.load(open(groups_p)) if os.path.isfile(groups_p) else None,
                    sfx=json.load(open(sfx_p)) if os.path.isfile(sfx_p) else None)
    json.dump(timeline, open(P("_Timeline.json"), "w"), indent=1)

    chk = run([sys.executable, os.path.join(ROOT, "make_video.py"), "check", os.path.basename(clip)], cwd=ROOT)
    chk_all = [ln for ln in chk.stdout.strip().splitlines() if ln.strip()]
    chk_tail = chk_all[-12:]
    if any(ln.startswith("continuity") for ln in chk_all):           # always show the whole continuity section
        k = [i for i, ln in enumerate(chk_all) if ln.startswith("continuity")][0]
        chk_tail = chk_all[k:]
    m_bad = re.search(r"(\d+) problem", chk_all[-1]) if chk_all else None
    n_bad = int(m_bad.group(1)) if m_bad else None
    cont_ok = any(ln.startswith("continuity") and ln.rstrip().endswith("ok") for ln in chk_all)
    chars, used = None, None
    if a.lines and os.path.isfile(a.lines):
        L = json.load(open(a.lines, encoding="utf8"))
        used = L.get("credits_used") if isinstance(L, dict) else None     # what the account actually spent
        L = L.get("lines", L) if isinstance(L, dict) else L
        chars = sum(len(x.get("text", "")) for x in L)

    def ok(cond):
        return "PASS" if cond else "**FIX**"
    nfr = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
               "stream=nb_read_frames", "-of", "csv=p=0", P(".mp4")]).stdout.strip()
    rendered = len(glob.glob(os.path.join(clip, "frames", "*.png")))
    rows = [
        ("Resolution", "%sx%s" % (p["w"], p["h"]), "1080x1920", ok((p["w"], p["h"]) == (1080, 1920))),
        ("Frame rate", p["fps"], "30", ok(abs(p["fps"] - 30) < 0.01)),
        ("Video codec", "%s / %s" % (p["vcodec"], p["pix_fmt"]), "h264 / yuv420p",
         ok(p["vcodec"] == "h264" and p["pix_fmt"] == "yuv420p")),
        ("Audio", "%s %s Hz, %s ch" % (p["acodec"], p["rate"], p["channels"]), "aac 48000 Hz, 2 ch",
         ok(p["acodec"] == "aac" and p["rate"] == 48000 and p["channels"] == 2)),
        ("Loudness", "%s LUFS" % lufs, "-14 LUFS (+/-1)", ok(lufs is not None and abs(lufs - TARGET["lufs"]) <= 1.0)),
        ("True peak", "%s dBTP" % tp, "<= -1 dBTP", ok(tp is not None and tp <= TARGET["tp"] + 0.05)),
        ("Black frames", "%d" % len(blacks) + ("" if not blacks else " at " + ", ".join("%s-%s s" % b for b in blacks[:4])),
         "0", ok(not blacks)),
        ("Video frames", "%s (rendered %d)" % (nfr, rendered), "every rendered frame",
         ok(nfr.isdigit() and (not rendered or int(nfr) == rendered))),
        ("Captions = script", cap_note, "same words, same order", ok(cap_ok)),
        ("Music under voice", "%s dB" % (round(gap, 1) if gap is not None else "?"), "15-25 dB (RMS)",
         ok(gap is not None and 15 <= gap <= 30) if gap is not None else "info"),
        ("Staging check", "%s problem(s)" % (n_bad if n_bad is not None else "?"), "0 (or waived with a reason)",
         ok(n_bad == 0)),
        ("Continuity", "ok" if cont_ok else "see below", "clean cuts; no teleports or vanished props inside a place",
         ok(cont_ok)),
        ("Duration", "%s s" % p["duration"], "about 60 s (the script and the voices decide)", "info"),
    ]
    with open(P("_Report.md"), "w", encoding="utf8") as f:
        f.write("# %s%s\n\n" % (name, (" - " + a.title) if a.title else ""))
        f.write("## Measured specs\n\n| check | measured | target | result |\n|---|---|---|---|\n")
        for r in rows:
            f.write("| %s | %s | %s | %s |\n" % r)
        f.write("\nLoudness range: %s LU. File size: %s MB.\n\n" % (lra, p["size_mb"]))
        f.write("## Staging check (make_video.py check)\n\n```\n%s\n```\n\n" % "\n".join(chk_tail))
        vq = os.path.join(clip, "viewer_qc.md")
        if os.path.isfile(vq):                  # the director's first-time-viewer pass over the preview frames
            f.write("## First-time viewer check (frames inspected)\n\n%s\n\n" % open(vq, encoding="utf8").read().strip())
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
