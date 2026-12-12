"""After the Blender render: burn flashes + captions, contact sheets, MP4.

Caption look measured on the references (groceries f150, shower f60, at 540x960):
  title  white semibold (Builder Sans-like; we use Segoe UI Variable Semibold Display, tracked -3.5 %), black
         stroke 3 px, faint soft shadow; cap height 22.5 px (4.17 % of width), first baseline at 20 % of height,
         line pitch 39 px, wrapped at 72 % of width. Never animates.
  sub    speaker line "Name: two words": same style at 0.7x cap height, baseline 33.5 px under the title's last
         baseline (or at the single-line position when there is no title). Hard cuts.
  voice  spoken-word caption (slap video): bold grotesk (Arial Bold), white, pop-in 0.78 -> 1.0 in 3 frames
  scream same, red #e8303a
  big    large centre-low text (legacy)
Flash effects (S.effect(t, "flash", color="#ffffff", half=3, peak=1.0)): one full frame at t, then an exponential
fade with a half-life of `half` 30-fps frames (slap f278: 170 -> 157 -> 147 -> 131 ...).
"""
import glob
import math
import os
import re
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WINF = os.environ.get("WINDIR", r"C:\Windows") + r"\Fonts"
TITLE_FONTS = [(os.path.join(WINF, "SegUIVar.ttf"), "Semibold Display"), (os.path.join(WINF, "seguisb.ttf"), None),
               (os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf"), None)]
VOICE_FONTS = [(os.path.join(WINF, "arialbd.ttf"), None)] + TITLE_FONTS
# sizes relative to frame width (W) / height (H), from the 540x960 measurements
STYLES = {
    "title": dict(fonts=TITLE_FONTS, cap=22.5 / 540, base=192.5 / 960, pitch=39 / 960, stroke=3 / 540,
                  track=-0.035, wrap=0.72, color=(255, 255, 255)),
    "sub": dict(fonts=TITLE_FONTS, cap=16.0 / 540, base=226.0 / 960, below=33.5 / 960, pitch=30 / 960,
                stroke=2.6 / 540, track=-0.03, wrap=0.8, color=(255, 255, 255)),
    "voice": dict(fonts=VOICE_FONTS, cap=30.0 / 540, base=228 / 960, pitch=50 / 960, stroke=2.5 / 540, track=0.0,
                  wrap=0.8, color=(255, 255, 255), pop=True),
    "scream": dict(fonts=VOICE_FONTS, cap=34.0 / 540, base=230 / 960, pitch=54 / 960, stroke=2.5 / 540,
                   track=0.0, wrap=0.8, color=(232, 48, 58), pop=True),
    "big": dict(fonts=TITLE_FONTS, cap=30.0 / 540, base=0.64, pitch=56 / 960, stroke=4 / 540, track=-0.02,
                wrap=0.85, color=(255, 255, 255)),
}
# "word": one spoken word at a time, lowercase, rounded heavy (user reference "nobody", 2026-11-18):
# Fredoka Bold, white, thick black stroke, soft drop shadow, pops in.
WORD_FONTS = [(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"), (700, 100))] + TITLE_FONTS
STYLES["word"] = dict(fonts=WORD_FONTS, cap=34.0 / 540, base=0.61, pitch=56 / 960, stroke=5.0 / 540, track=0.0,
                      wrap=0.9, color=(255, 255, 255), pop=True)
_font_cache = {}


def _setvar(f, var):
    if isinstance(var, (list, tuple)):
        f.set_variation_by_axes(list(var))
    elif var:
        f.set_variation_by_name(var)


def _font(style, cap_px):
    """Font whose capital H is cap_px tall."""
    key = (style, cap_px)
    if key in _font_cache:
        return _font_cache[key]
    for path, var in STYLES[style]["fonts"]:
        if not os.path.exists(path):
            continue
        try:
            f = ImageFont.truetype(path, 100)
            _setvar(f, var)
            b = f.getbbox("H")
            size = max(6, int(round(100 * cap_px / (b[3] - b[1]))))
            f = ImageFont.truetype(path, size)
            _setvar(f, var)
            _font_cache[key] = f
            return f
        except Exception:
            continue
    raise RuntimeError("no caption font found")


def _advances(font, text, track_px):
    """x offset of every character (kerning from prefix lengths) plus tracking."""
    xs = []
    for i in range(len(text)):
        xs.append(font.getlength(text[:i]) + i * track_px)
    width = font.getlength(text) + max(0, len(text) - 1) * track_px
    return xs, width


def _wrap(font, text, track_px, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if cur and _advances(font, t, track_px)[1] > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
    return lines


def _layout(img, text, style, baseline_px=None, scale=1.0):
    """-> list of (line, x, baseline_y, font, track_px, stroke) and the last baseline."""
    W, H = img.size
    st = STYLES[style]
    cap = st["cap"] * W * scale
    font = _font(style, round(cap * 4) / 4)
    track = st["track"] * font.size
    sw = max(1, int(round(st["stroke"] * W * scale)))
    lines = _wrap(font, text, track, st["wrap"] * W)
    y = baseline_px if baseline_px is not None else st["base"] * H
    out = []
    for i, ln in enumerate(lines):
        w = _advances(font, ln, track)[1]
        out.append((ln, (W - w) / 2, y + i * st["pitch"] * H, font, track, sw))
    return out, out[-1][2] if out else y


def _render(img, items, color, shadow=True):
    W, H = img.size
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        for ln, x, y, font, track, sw in items:
            xs, _ = _advances(font, ln, track)
            for ch, cx in zip(ln, xs):
                d.text((x + cx + sw * 0.5, y + sw * 1.2), ch, font=font, anchor="ls", fill=(0, 0, 0, 110),
                       stroke_width=sw, stroke_fill=(0, 0, 0, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1.0, sw * 1.1))))
    d = ImageDraw.Draw(img)
    for pass_ in ("stroke", "fill"):           # all strokes first so neighbouring letters' strokes never cover fills
        for ln, x, y, font, track, sw in items:
            xs, _ = _advances(font, ln, track)
            for ch, cx in zip(ln, xs):
                if pass_ == "stroke":
                    d.text((x + cx, y), ch, font=font, anchor="ls", fill=(0, 0, 0, 255), stroke_width=sw,
                           stroke_fill=(0, 0, 0, 255))
                else:
                    d.text((x + cx, y), ch, font=font, anchor="ls", fill=color + (255,))


def _draw_caps(img, live, t, fps):
    """live: [(t0, t1, text, style)] -> draws title(s) first, then subs under the last title line."""
    last_title_base = None
    order = {"title": 0, "big": 1, "voice": 2, "scream": 2, "sub": 3}
    for t0, t1, text, style in sorted(live, key=lambda c: order.get(c[3], 9)):
        style = style if style in STYLES else "title"
        st = STYLES[style]
        scale = 1.0
        if st.get("pop"):
            k = (t - t0) * 30.0                    # 30-fps frames since the caption appeared
            if k < 3:
                u = min(1.0, max(0.0, k / 3.0))
                scale = 0.78 + 0.22 * (1 - (1 - u) ** 2)
        base = None
        if style == "sub" and last_title_base is not None:
            base = last_title_base + st["below"] * img.size[1]
        items, lb = _layout(img, text, style, base, scale)
        if style == "title":
            last_title_base = lb
        _render(img, items, st["color"])


def _flash_alpha(effects, t):
    a, col = 0.0, (255, 255, 255)
    for e in effects:
        if e.get("kind") != "flash":
            continue
        dt = (t - e["t"]) * 30.0
        if dt < -1e-6:
            continue
        v = e.get("peak", 1.0) * 0.5 ** (dt / max(0.1, e.get("half", 3.0)))
        if dt > e.get("frames", 30):
            v = 0.0
        if v > a:
            a, c = v, e.get("color", "#ffffff").lstrip("#")
            col = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return (a if a >= 0.02 else 0.0), col


def captions(fdir, data):
    """Burn flash effects and captions into the rendered frames (in place)."""
    caps = data.get("captions") or []
    flashes = [e for e in (data.get("effects") or []) if e.get("kind") == "flash"]
    if not caps and not flashes:
        return
    fps = data["fps"]
    for f in sorted(glob.glob(os.path.join(fdir, "*.png"))):
        t = (int(os.path.basename(f)[:-4]) - 1) / fps
        live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
        fa, fcol = _flash_alpha(flashes, t)
        if not live and fa <= 0:
            continue
        img = Image.open(f).convert("RGBA")
        if fa > 0:
            img = Image.blend(img, Image.new("RGBA", img.size, fcol + (255,)), min(1.0, fa))
        if live:
            _draw_caps(img, live, t, fps)
        img.convert("RGB").save(f)


def sheet(fdir, out, fps, per=None, cols=6, w=180):
    files = sorted(glob.glob(os.path.join(fdir, "*.png")))
    per = per or fps
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        tiles = []
        for f in chunk:
            im = cv2.imread(f)
            h = int(im.shape[0] * w / im.shape[1])
            im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
            n = int(os.path.basename(f)[:-4])
            bar = np.zeros((14, w, 3), np.uint8)
            cv2.putText(bar, "%d %.2fs" % (n, (n - 1) / fps), (2, 11), cv2.FONT_HERSHEY_PLAIN, 0.8, (80, 255, 255), 1)
            tiles.append(np.vstack([bar, im]))
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
        cv2.imwrite(os.path.join(out, "sheet_%02d.jpg" % (s // per + 1)), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])


def encode(fdir, mp4, fps):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(fdir, "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", mp4], check=True)


# ------------------------------------------------------------------ grouped captions (Ezutachan default)
# 2-4 words at a time, max 2 lines, UPPERCASE Montserrat ExtraBold, white with a thick black outline and a soft
# shadow, the word being spoken in yellow, a small pop when a new group appears. Middle-lower screen, kept inside
# the 9:16 safe area (clear of the right-side buttons and the bottom description).
GROUP = dict(font=os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf"), cap=27.0 / 540, base=0.635,
             pitch=46.0 / 960, stroke=4.6 / 540, wrap=0.78, color=(255, 255, 255), active=(255, 212, 0),
             max_words=4, max_chars=18, pause=0.35, tail=0.2, upper=True)


def group_captions(words, times, duration, breaks=(), cfg=None):
    """Words + [start, end] times -> [{"t0", "t1", "words": [...], "times": [...]}].
    A group ends at sentence punctuation, a pause, a speaker change (`breaks` = word indexes that start a new
    line), or when it reaches max_words / max_chars. A group shows from its first word until its last word ends
    (+ a short tail), never overlapping the next group and never running past the end."""
    g = dict(GROUP, **(cfg or {}))
    out, cur = [], []
    breaks = set(breaks)

    def flush():
        if cur:
            out.append(cur[:])
            cur.clear()

    for k, w in enumerate(words):
        clean = w.strip()
        if not clean.strip('".,!?;:…'):
            continue
        if cur and (k in breaks or times[k][0] - times[cur[-1]][1] > g["pause"]):
            flush()
        txt = " ".join(words[i] for i in cur + [k])
        if cur and (len(cur) >= g["max_words"] or len(txt) > g["max_chars"] * 2):
            flush()
        cur.append(k)
        if (re.search(r"[.!?…]$", clean) or (clean.endswith(",") and len(cur) >= 2)
                or len(" ".join(words[i] for i in cur)) > g["max_chars"] * 1.6):
            flush()
    flush()
    groups = []
    for n, idx in enumerate(out):
        t0 = times[idx[0]][0]
        t1 = times[idx[-1]][1] + g["tail"]
        if n + 1 < len(out):
            t1 = min(t1, times[out[n + 1][0]][0])
        t1 = min(t1, duration)
        ws = [_cap_word(words[i], g) for i in idx]
        groups.append(dict(t0=round(t0, 3), t1=round(max(t1, t0 + 0.1), 3), words=ws,
                           times=[times[i] for i in idx]))
    return groups


def _cap_word(w, g):
    w = w.strip().strip('",;:')
    w = re.sub(r"\.{2,}|…", "", w)
    w = w.rstrip(".")
    return w.upper() if g["upper"] else w


def _group_font(px):
    key = ("group", px)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(GROUP["font"], px)
    return _font_cache[key]


def draw_group(img, grp, t):
    W, H = img.size
    g = GROUP
    k = (t - grp["t0"]) * 30.0
    scale = 1.0
    if k < 3:
        u = min(1.0, max(0.0, k / 3.0))
        scale = 0.82 + 0.18 * (1 - (1 - u) ** 2)
    # cap height -> font size (Montserrat cap height ~0.70 em)
    px = max(8, int(round(g["cap"] * W * scale / 0.70)))
    font = _group_font(px)
    sw = max(1, int(round(g["stroke"] * W * scale)))
    space = font.getlength(" ")
    widths = [font.getlength(w) for w in grp["words"]]
    lines, cur, cw = [], [], 0.0
    for i, w in enumerate(widths):
        add = w + (space if cur else 0)
        if cur and cw + add > g["wrap"] * W:
            lines.append(cur); cur, cw = [], 0.0
            add = w
        cur.append(i); cw += add
    if cur:
        lines.append(cur)
    lines = lines[:2]
    active = None
    for i, (s, e) in enumerate(grp["times"]):
        if s <= t + 1e-6:
            active = i
    base0 = g["base"] * H - (len(lines) - 1) * g["pitch"] * H / 2
    placed = []
    for li, ln in enumerate(lines):
        lw = sum(widths[i] for i in ln) + space * (len(ln) - 1)
        x = (W - lw) / 2
        y = base0 + li * g["pitch"] * H
        for i in ln:
            placed.append((i, x, y))
            x += widths[i] + space
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    for i, x, y in placed:
        d.text((x + sw * 0.4, y + sw * 1.3), grp["words"][i], font=font, anchor="ls", fill=(0, 0, 0, 120),
               stroke_width=sw, stroke_fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1.0, sw * 1.0))))
    d = ImageDraw.Draw(img)
    for i, x, y in placed:
        d.text((x, y), grp["words"][i], font=font, anchor="ls", fill=(0, 0, 0, 255), stroke_width=sw,
               stroke_fill=(0, 0, 0, 255))
    for i, x, y in placed:
        col = g["active"] if i == active else g["color"]
        d.text((x, y), grp["words"][i], font=font, anchor="ls", fill=col + (255,))


def group_burn(fdir, groups, fps):
    for f in sorted(glob.glob(os.path.join(fdir, "*.png"))):
        t = (int(os.path.basename(f)[:-4]) - 1) / fps
        live = [g for g in groups if g["t0"] <= t + 1e-6 < g["t1"]]
        if not live:
            continue
        img = Image.open(f).convert("RGBA")
        draw_group(img, live[-1], t)
        img.convert("RGB").save(f)


def write_srt(groups, path):
    def ts(s):
        ms = int(round(s * 1000))
        return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
    with open(path, "w", encoding="utf8") as f:
        for n, g in enumerate(groups, 1):
            f.write("%d\n%s --> %s\n%s\n\n" % (n, ts(g["t0"]), ts(g["t1"]), " ".join(g["words"])))
