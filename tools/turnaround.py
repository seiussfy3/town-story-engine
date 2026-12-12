"""A turnaround picture of one character: front, 3/4, side and back, side by side.

    python tools/turnaround.py ezutachan
    python tools/turnaround.py ezutachan --out ezutachan/characters/ezutachan/turnaround.jpg

Uses Cycles on the CPU by default, so it also works on computers whose graphics driver can't run EEVEE.
Default output: bounce/out/thumbs/<name>_turnaround.jpg
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
import thumb  # noqa: E402  (bake + run_blender)

VIEWS = [("FRONT", 0), ("3/4", 35), ("SIDE", 90), ("BACK", 180)]   # body yaw in degrees (camera stays in front)
BG = (233, 237, 243)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--out")
    ap.add_argument("--res", type=int, default=1100, help="height of each view render (px)")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--engine", default="cycles", choices=["cycles", "eevee"])
    a = ap.parse_args()
    name = a.name.lower()
    if not os.path.exists(os.path.join(ROOT, "assets", "avatars_classic", name, "avatar.json")):
        sys.exit("No built character called %r (assets/avatars_classic/%s/)" % (name, name))

    keys = ["%s_tv%d" % (name, i) for i in range(len(VIEWS))]
    specs = {k: dict(avatar=name, pose="rest", yaw=float(yaw)) for k, (_, yaw) in zip(keys, VIEWS)}
    st, order = thumb.bake(specs)
    thumb.run_blender(dict(mode="render", chars=st, joint_order=order, out=thumb.OUT, res=a.res,
                           samples=a.samples, engine=a.engine))

    # crop every view to the character and scale all to the same height, so they line up
    crops = []
    for k in keys:
        im = Image.open(os.path.join(thumb.OUT, k + "_full.png")).convert("RGBA")
        crops.append(im.crop(im.getchannel("A").getbbox()))
    h = int(a.res * 0.78)
    crops = [c.resize((max(1, round(c.width * h / c.height)), h), Image.LANCZOS) for c in crops]
    cell = max(c.width for c in crops) + int(h * 0.12)
    top, label_h = int(h * 0.06), int(h * 0.12)
    sheet = Image.new("RGBA", (cell * len(crops), top + h + label_h), BG + (255,))
    font_path = os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf")
    font = ImageFont.truetype(font_path, int(label_h * 0.42)) if os.path.exists(font_path) else ImageFont.load_default()
    dr = ImageDraw.Draw(sheet)
    for i, (c, (label, _)) in enumerate(zip(crops, VIEWS)):
        x0 = i * cell
        sheet.alpha_composite(c, (x0 + (cell - c.width) // 2, top))
        tw = dr.textlength(label, font=font)
        dr.text((x0 + (cell - tw) / 2, top + h + label_h * 0.25), label, fill=(40, 44, 52), font=font)
    out = a.out or os.path.join(thumb.OUT, name + "_turnaround.jpg")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.convert("RGB").save(out, quality=92)
    print("turnaround saved ->", out)


if __name__ == "__main__":
    main()
