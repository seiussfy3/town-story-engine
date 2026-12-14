"""Paint Washington's clothes (classic Roblox shirt + pants templates, 585x559) from bundled engine clothes.

    python ezutachan/characters/washington/make_clothes.py

shirt.png: forest-green pullover hoodie, white drawstrings, kangaroo pocket, ribbed cuffs, white T-shirt at the
           neck and peeking out under the hem. Recoloured from the blue hoodie worn by `jax` (catalog 18454240818).
pants.png: beige cargo pants with flap pockets on the outer thighs, black sneakers with white soles and laces.
           Fabric detail taken from the pants worn by `theo` (catalog 9343030936), like Ezutachan's jeans.
Colours sampled from Washington's reference image (ezutachan/assets/references/washington/).
"""
import io
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))     # repo folder
sys.path.insert(0, ROOT)
from rbx import fetch, rbxm  # noqa: E402

GREEN = np.array([52, 92, 40]) / 255.0          # hoodie at full brightness (renders like the reference #27401E)
BEIGE = np.array([0.78, 0.63, 0.46])            # cargo pants (reference lit #C49B76)
SHOE = np.array([0.12, 0.11, 0.115])            # black sneakers
SOLE = np.array([0.93, 0.93, 0.92])
TEE = np.array([0.95, 0.95, 0.94])

# classic template faces (x0, y0, x1, y1)
TORSO = dict(front=(231, 74, 359, 202), right=(165, 74, 229, 202), left=(361, 74, 425, 202),
             back=(427, 74, 555, 202), top=(231, 8, 359, 72), bottom=(231, 204, 359, 268))
LEG_ROW = (355, 483)                                # y range of the four side faces of each leg / arm
RIGHT_COLS = [(19, 83), (85, 149), (151, 215), (217, 281)]   # inner side, back, OUTER side, front
LEFT_COLS = [(308, 372), (374, 438), (440, 504), (506, 570)]  # front, OUTER side, back, inner side
LIMB_BOTTOM = [(217, 485, 281, 549), (308, 485, 372, 549)]


def template(asset, key):
    root = rbxm.load(fetch.fetch(asset))[0]
    return Image.open(io.BytesIO(fetch.fetch(root.props[key]))).convert("RGBA")


def shirt():
    im = template(18454240818, "ShirtTemplate")
    a = np.array(im).astype(float) / 255.0
    rgb, al = a[..., :3], a[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    v = rgb.max(-1)
    sat = np.where(v > 0, (v - rgb.min(-1)) / np.maximum(v, 1e-6), 0)
    fabric = (al > 0.02) & (b > r + 0.12) & (sat > 0.35)
    k = np.clip(v / 0.99, 0, 1.1)[..., None]
    out = rgb.copy()
    out[fabric] = (GREEN * k)[fabric]
    strings = (al > 0.02) & (sat < 0.25) & (v > 0.35)                 # grey drawstrings -> white
    out[strings] = np.clip(0.55 + 0.45 * v[strings], 0, 1)[:, None] * np.array([1, 1, 1])
    out = np.clip(out, 0, 1)
    # neck hole (transparent on the torso top and front) -> white T-shirt collar with a soft shadow ring
    hole = np.zeros(al.shape, bool)
    for f in ("top", "front"):
        x0, y0, x1, y1 = TORSO[f]
        hole[y0:y1, x0:x1] = al[y0:y1, x0:x1] < 0.5
    ring = ndimage.binary_dilation(hole, iterations=3) & ~hole
    out[hole] = TEE
    al = np.where(hole, 1.0, al)
    out[ring & (al > 0.5)] = out[ring & (al > 0.5)] * 0.7
    # white T-shirt hem peeking out under the hoodie on all four sides
    for f in ("front", "right", "left", "back"):
        x0, y0, x1, y1 = TORSO[f]
        out[y1 - 7:y1, x0:x1] = TEE * np.linspace(0.97, 0.9, 7)[:, None, None]
        out[y1 - 8, x0:x1] = TEE * 0.72
        al[y1 - 8:y1, x0:x1] = 1.0
    res = np.dstack([out, al])
    return Image.fromarray((res * 255).round().astype(np.uint8), "RGBA")


def pants():
    src = template(9343030936, "PantsTemplate")
    a = np.array(src).astype(float) / 255.0
    lum = a[..., :3] @ np.array([0.3, 0.59, 0.11])
    out = np.zeros(a.shape[:2] + (3,))
    al = np.zeros(a.shape[:2])
    y0, y1 = LEG_ROW
    faces = [(c, "right", i) for i, c in enumerate(RIGHT_COLS)] + [(c, "left", i) for i, c in enumerate(LEFT_COLS)]
    for (x0, x1), leg, i in faces:
        L = lum[y0:y1, x0:x1]
        med = np.median(L[: 90])
        detail = np.clip(ndimage.median_filter(L, 3) - med, -0.12, 0.12) * 0.35       # fabric folds, soft
        yy = np.linspace(0, 1, y1 - y0)[:, None]
        xx = np.linspace(-1, 1, x1 - x0)[None, :]
        shade = 0.04 * (1 - xx ** 2) - 0.05 * yy - 0.03 * (np.abs(xx) > 0.9)              # rounded, darker low
        col = BEIGE[None, None, :] * (1 + shade[..., None]) + detail[..., None]
        outer = (leg == "right" and i == 2) or (leg == "left" and i == 1)
        front = (leg == "right" and i == 3) or (leg == "left" and i == 0)
        if outer:                                                     # cargo pocket with a flap
            px0, px1 = int(0.18 * (x1 - x0)), int(0.82 * (x1 - x0))
            col[38:82, px0:px1] *= 0.93
            col[38:82, px0:px0 + 2] *= 0.72
            col[38:82, px1 - 2:px1] *= 0.72
            col[80:82, px0:px1] *= 0.72
            col[33:46, px0 - 2:px1 + 2] = BEIGE * 0.97
            col[44:47, px0 - 2:px1 + 2] *= 0.70
            col[33:35, px0 - 2:px1 + 2] *= 0.78
            col[47:50, px0:px1] *= 0.88                                # shadow under the flap
        if front:                                                     # slanted front pocket opening
            for yy_ in range(0, 22):
                xa = int((x1 - x0) * (0.80 - 0.012 * yy_)) if leg == "right" else int((x1 - x0) * (0.20 + 0.012 * yy_))
                col[2 + yy_, max(0, xa - 1):xa + 1] *= 0.75
        # black sneakers with a white sole; laces on the front
        sh0, so0 = 103, 121
        col[sh0:so0] = SHOE
        col[sh0:sh0 + 2] = SHOE * 0.6
        col[so0:] = SOLE
        col[so0, :] = SOLE * 0.8
        if front:
            for ly in (106, 110, 114):
                col[ly:ly + 2, int(0.3 * (x1 - x0)):int(0.7 * (x1 - x0))] = np.array([0.92, 0.92, 0.92])
            col[sh0:so0, int(0.28 * (x1 - x0))] = SHOE * 0.5
            col[sh0:so0, int(0.72 * (x1 - x0))] = SHOE * 0.5
        out[y0:y1, x0:x1] = np.clip(col, 0, 1)
        al[y0:y1, x0:x1] = 1.0
    for (x0, y_0, x1, y_1) in LIMB_BOTTOM:                             # sole underneath
        out[y_0:y_1, x0:x1] = SOLE * 0.9
        al[y_0:y_1, x0:x1] = 1.0
    for (x0, x1) in (RIGHT_COLS[3], LEFT_COLS[0]):                     # leg tops (hidden by the torso)
        out[289:353, x0:x1] = BEIGE
        al[289:353, x0:x1] = 1.0
    res = np.dstack([out, al])
    return Image.fromarray((res * 255).round().astype(np.uint8), "RGBA")


if __name__ == "__main__":
    shirt().save(os.path.join(HERE, "shirt.png"))
    pants().save(os.path.join(HERE, "pants.png"))
    print("saved shirt.png + pants.png ->", HERE)
