"""Make the face pictures used for expressions and lip sync.

    python ezutachan/tools/make_faces.py                      everyone (ezutachan, washington, classic)
    python ezutachan/tools/make_faces.py washington           just one face set

1. Ezutachan's own face set (from his reference sheets: solid black oval eyes, short dark-brown brows, simple
   black mouth lines, a red open mouth when shocked) -> assets/faces_by_avatar/ezutachan/<expression>.png
2. Lip-sync mouth shapes for every expression, for Ezutachan and for the classic faces everyone else wears:
   <expression>__m1 (small open), __m2 (wide open), __m3 (round "o"); shapes follow the mood (talk_mouth):
   red for shocked faces, an open frown for sad/angry/worried, a plain oval for blank/suspicious ones.
   Classic ones -> assets/generated/faces_classic/<expression>__mK.png

All pictures are 512x512 RGBA decals laid out like the classic 256x256 Roblox faces (eyes ~y 57-93, mouth ~y 150-205
in 256 units), so they sit on the head exactly where the normal face sits.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLASSIC = os.path.join(ROOT, "assets", "generated", "faces_classic")
EZU = os.path.join(ROOT, "assets", "faces_by_avatar", "ezutachan")
SS = 8                 # supersampling: draw on 256*SS, save at 512
OUTPX = 512
BLACK = (18, 18, 20, 255)
BROW = (52, 34, 24, 255)
RED = (196, 38, 46, 255)
DARK = (92, 14, 22, 255)
TONGUE = (232, 110, 120, 255)
WHITE = (250, 250, 250, 255)
TEAR = (120, 185, 255, 235)


def canvas():
    im = Image.new("RGBA", (256 * SS, 256 * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def S(*v):
    return [x * SS for x in v]


def finish(im):
    return im.resize((OUTPX, OUTPX), Image.LANCZOS)


# ------------------------------------------------------------------ parts (coordinates in 256 units)

def eyes(d, kind="open", look=0.0):
    for cx in (105, 151):
        cx += look
        if kind == "open":
            d.ellipse(S(cx - 9.5, 56, cx + 9.5, 94), fill=BLACK)
        elif kind == "wide":
            d.ellipse(S(cx - 11, 52, cx + 11, 96), fill=BLACK)
            d.ellipse(S(cx - 5, 60, cx + 1, 70), fill=WHITE)
        elif kind == "half":
            d.chord(S(cx - 9.5, 56, cx + 9.5, 94), 0, 180, fill=BLACK)
        elif kind == "happy":          # ^ ^
            d.arc(S(cx - 12, 66, cx + 12, 92), 200, 340, fill=BLACK, width=6 * SS)
        elif kind == "closed":
            d.arc(S(cx - 12, 60, cx + 12, 84), 20, 160, fill=BLACK, width=5 * SS)
        elif kind == "blink":          # mid-blink: a short flat lid line where the eye was (3 frames)
            d.rounded_rectangle(S(cx - 10, 74, cx + 10, 79.5), radius=2.5 * SS, fill=BLACK)
        elif kind == "wink":           # viewer's left eye shut (^), the other open: Washington's signature
            if cx - look < 128:
                d.arc(S(cx - 12, 66, cx + 12, 92), 200, 340, fill=BLACK, width=6 * SS)
            else:
                d.ellipse(S(cx - 9.5, 56, cx + 9.5, 94), fill=BLACK)


def brows(d, kind="calm", color=None, width=7):
    # (left inner y, left outer y) mirrored for the right brow
    shapes = {"calm": (44, 44), "up": (36, 38), "angry": (50, 38), "sad": (38, 48), "worried": (36, 46),
              "focused": (46, 40), "cheeky": (42, 34)}
    c = color or BROW
    if kind == "sus":
        d.line(S(93, 46, 117, 46), fill=c, width=width * SS)
        d.line(S(139, 34, 163, 40), fill=c, width=width * SS)
        return
    inner, outer = shapes[kind]
    d.line(S(93, outer, 116, inner), fill=c, width=width * SS)
    d.line(S(140, inner, 163, outer), fill=c, width=width * SS)


def mouth(d, kind):
    if kind == "smile":
        d.arc(S(102, 140, 154, 186), 25, 155, fill=BLACK, width=5 * SS)
    elif kind == "smile_wide":                 # Washington's resting grin: wider and a bit deeper
        d.arc(S(96, 136, 160, 190), 22, 158, fill=BLACK, width=5 * SS)
    elif kind == "open_smile":                 # open D smile with a tongue, no teeth (Washington's reference)
        d.chord(S(100, 140, 156, 200), 0, 180, fill=BLACK)
        d.chord(S(104.5, 144, 151.5, 195.5), 0, 180, fill=DARK)
        d.ellipse(S(114, 178, 142, 198), fill=TONGUE)
        d.chord(S(100, 140, 156, 200), 0, 180, outline=BLACK, width=4 * SS)
    elif kind == "flat":
        d.line(S(112, 172, 144, 172), fill=BLACK, width=5 * SS)
    elif kind == "frown":
        d.arc(S(106, 166, 150, 200), 205, 335, fill=BLACK, width=5 * SS)
    elif kind == "smirk":
        d.arc(S(110, 146, 160, 182), 20, 120, fill=BLACK, width=5 * SS)
    elif kind == "wavy":
        pts = [(108 + i * 2, 174 + 3 * np.sin(i * 0.55)) for i in range(21)]
        d.line([tuple(S(*p)) for p in pts], fill=BLACK, width=5 * SS, joint="curve")
    elif kind == "grin":                       # wide open smile with teeth
        d.chord(S(98, 136, 158, 200), 0, 180, fill=BLACK)
        d.chord(S(103, 140, 153, 194), 0, 180, fill=DARK)
        d.rectangle(S(104, 168, 152, 175), fill=WHITE)
        d.ellipse(S(114, 180, 142, 200), fill=TONGUE)
        d.chord(S(98, 136, 158, 200), 0, 180, outline=BLACK, width=4 * SS)
    elif kind in ("m1", "talk"):              # small open
        d.ellipse(S(115, 162, 141, 184), fill=BLACK)
        d.ellipse(S(119, 166, 137, 181), fill=DARK)
        d.ellipse(S(122, 174, 134, 182), fill=TONGUE)
    elif kind == "m2":                          # wide open
        d.chord(S(104, 148, 152, 196), 0, 180, fill=BLACK)
        d.chord(S(109, 152, 147, 191), 0, 180, fill=DARK)
        d.ellipse(S(116, 178, 140, 192), fill=TONGUE)
    elif kind == "m3":                          # round o
        d.ellipse(S(117, 158, 139, 188), fill=BLACK)
        d.ellipse(S(121, 162, 135, 184), fill=DARK)
    elif kind == "m2o":                         # wide open, plain tall oval (blank / suspicious / tired faces)
        d.ellipse(S(111, 150, 145, 198), fill=BLACK)
        d.ellipse(S(115, 154, 141, 194), fill=DARK)
        d.ellipse(S(119, 181, 137, 194), fill=TONGUE)
    elif kind == "m2f":                         # wide open frown: flat bottom, round top (sad / angry / worried)
        d.chord(S(104, 162, 152, 210), 180, 360, fill=BLACK)
        d.chord(S(109, 167, 147, 205), 180, 360, fill=DARK)
        d.rectangle(S(117, 180, 139, 185), fill=TONGUE)
    elif kind in ("m1r", "m2r", "m3r"):         # red talking mouths for the shocked faces (match the red "o")
        box = {"m1r": (116, 163, 140, 185), "m2r": (111, 150, 145, 200), "m3r": (118, 157, 138, 189)}[kind]
        d.ellipse(S(*box), fill=BLACK)
        x0, y0, x1, y1 = box
        d.ellipse(S(x0 + 3.5, y0 + 3.5, x1 - 3.5, y1 - 3.5), fill=RED)
    elif kind == "shock":                       # red "o" like the reference sheets
        d.ellipse(S(116, 158, 140, 190), fill=BLACK)
        d.ellipse(S(119.5, 161.5, 136.5, 186.5), fill=RED)
    elif kind == "scream":
        d.ellipse(S(108, 150, 148, 200), fill=BLACK)
        d.ellipse(S(112, 154, 144, 196), fill=DARK)
        d.ellipse(S(118, 182, 138, 196), fill=TONGUE)


def tears(d):
    for cx in (105, 151):
        d.rounded_rectangle(S(cx - 4, 92, cx + 4, 150), radius=4 * SS, fill=TEAR)


# expression -> (eyes, brows, mouth, extra)
EZU_SET = {
    "neutral": ("open", "calm", "smile", None),
    "happy": ("happy", "up", "grin", None),
    "joy": ("happy", "up", "grin", None),
    "grin": ("open", "up", "grin", None),
    "talk": ("open", "calm", "talk", None),
    "shock": ("open", "up", "shock", None),
    "surprised": ("wide", "up", "shock", None),
    "scream": ("wide", "up", "scream", None),
    "terror": ("wide", "worried", "scream", None),
    "worried": ("open", "worried", "wavy", None),
    "sad": ("open", "sad", "frown", None),
    "cry": ("closed", "sad", "frown", "tears"),
    "sob": ("closed", "sad", "scream", "tears"),
    "teary": ("open", "sad", "wavy", "tears"),
    "angry": ("open", "angry", "frown", None),
    "furious": ("open", "angry", "scream", None),
    "smug": ("half", "calm", "smirk", None),
    "sus": ("half", "sus", "flat", None),
    "confused": ("open", "sus", "wavy", None),
    "thinking": ("open", "sus", "smirk", None),
    "blank": ("open", "calm", None, None),
    "determined": ("open", "focused", "flat", None),
    "sleep": ("closed", "calm", "flat", None),
    "love": ("happy", "up", "grin", None),
    "evil": ("half", "angry", "smirk", None),
}


# Washington (2026-12-14): same face language as Ezutachan, but cheekier: thin dark brows that lift at the outer
# ends, a wider resting grin, an open smile with a tongue (his reference picture) and a signature wink.
WASH_SET = dict(EZU_SET)
WASH_SET.update({
    "neutral": ("open", "cheeky", "smile_wide", None),
    "happy": ("open", "up", "open_smile", None),
    "joy": ("happy", "up", "open_smile", None),
    "grin": ("open", "cheeky", "grin", None),
    "talk": ("open", "cheeky", "talk", None),
    "wink": ("wink", "cheeky", "open_smile", None),
    "laugh": ("happy", "up", "grin", None),
    "smug": ("half", "cheeky", "smirk", None),
    "love": ("happy", "up", "open_smile", None),
})

# who gets their own face set: expression table, how far below the classic layout the eyes/brows/tears and the
# mouth sit (256 units; their fringes hang over the classic eye line: Ezutachan 26/10 checked on close-up renders
# 2026-12-13, with 0 his fringe hid most of the eyes), brow colour and thickness
PROFILES = {
    "ezutachan": dict(set=EZU_SET, eyes_dy=26, mouth_dy=10, brow=BROW, brow_w=7),
    "washington": dict(set=WASH_SET, eyes_dy=22, mouth_dy=8, brow=(46, 32, 22, 255), brow_w=5),
}


# lip-sync mouths follow the mood: a grin-shaped open mouth on a shocked or sad face reads as laughing
TALK_RED = {"shock", "surprised", "scream", "terror"}
TALK_FROWN = {"sad", "cry", "sob", "teary", "angry", "furious", "worried"}
TALK_OVAL = {"blank", "sus", "confused", "determined", "sleep"}


def talk_mouth(expr, k):
    """Mouth shape name for lip-sync frame k ("m1" small, "m2" wide, "m3" round) on expression expr."""
    if expr in TALK_RED:
        return k + "r"
    if k == "m2" and expr in TALK_FROWN:
        return "m2f"
    if k == "m2" and expr in TALK_OVAL:
        return "m2o"
    return k


# blinking (2026-12-15, Maki: natural blinking): "<expr>__blink" = the same face with the eyes shut flat, for every
# expression whose eyes are open (happy ^ ^ / closed / wink eyes never blink)
NO_BLINK_EYES = {"happy", "closed", "wink"}


def ezu_face(expr, mouth_kind=None, who="ezutachan", blink=False):
    P = PROFILES[who]
    e, b, m, extra = P["set"][expr]
    top, d = canvas()
    eyes(d, "blink" if blink and e not in NO_BLINK_EYES else e)
    brows(d, b, P["brow"], P["brow_w"])
    if extra == "tears":
        tears(d)
    low, d2 = canvas()
    if mouth_kind:
        mouth(d2, mouth_kind)
    elif m:
        mouth(d2, m)
    im, _ = canvas()
    im.alpha_composite(top, (0, P["eyes_dy"] * SS))
    im.alpha_composite(low, (0, P["mouth_dy"] * SS))
    return finish(im)


def classic_without_mouth(path):
    """Classic 256 face -> (face with its mouth removed, at 512). Tears (blue) and eyes stay."""
    im = Image.open(path).convert("RGBA").resize((256, 256), Image.LANCZOS)
    a = np.array(im)
    mask = ndimage.binary_dilation(a[..., 3] > 4, iterations=2)
    lab, n = ndimage.label(mask)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        y0, y1 = sl[0].start, sl[0].stop
        comp = lab == i + 1
        px = a[comp & (a[..., 3] > 60)][:, :3].astype(int)
        blue = len(px) and (px[:, 2] - px[:, 0]).mean() > 60
        if (y0 + y1) / 2 > 128 and not blue:      # below the middle = mouth
            a[comp, 3] = 0
    return Image.fromarray(a).resize((OUTPX, OUTPX), Image.LANCZOS)


def mouth_layer(kind):
    im, d = canvas()
    mouth(d, kind)
    return finish(im)


def main(which=None):
    which = which or list(PROFILES) + ["classic"]
    for who in PROFILES:
        if who not in which:
            continue
        out = os.path.join(ROOT, "assets", "faces_by_avatar", who)
        os.makedirs(out, exist_ok=True)
        for expr in PROFILES[who]["set"]:
            ezu_face(expr, who=who).save(os.path.join(out, expr + ".png"))
            for k in ("m1", "m2", "m3"):
                ezu_face(expr, talk_mouth(expr, k), who).save(os.path.join(out, "%s__%s.png" % (expr, k)))
            if PROFILES[who]["set"][expr][0] not in NO_BLINK_EYES:
                ezu_face(expr, who=who, blink=True).save(os.path.join(out, "%s__blink.png" % expr))
        print("%s faces: %d (+ blinks) -> %s" % (who, len(PROFILES[who]["set"]) * 4, out))
    if "classic" not in which:
        return
    n = 0
    for f in sorted(os.listdir(CLASSIC)):
        if not f.endswith(".png") or "__" in f:
            continue
        base = classic_without_mouth(os.path.join(CLASSIC, f))
        for k in ("m1", "m2", "m3"):
            out = base.copy()
            out.alpha_composite(mouth_layer(talk_mouth(f[:-4], k)))
            out.save(os.path.join(CLASSIC, "%s__%s.png" % (f[:-4], k)))
            n += 1
    print("classic lip-sync faces:", n, "-> " + CLASSIC)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
