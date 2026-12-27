"""Printed scraps for the night shift, one sheet per art module.   python3 tools/night_prints.py night_a [preview.png]

Reads art/prints_<module>.py and writes game/assets/night/<module>_prints.webp (2048 x 2048) and art/decals_<module>.json.
Such a file looks like this:

    from printing import *

    take("fragile", "barcode", "this_way_up")            # from the city's sheet, see tools/make_decals.py
    house("env_a", "stamp_here")                          # from art/prints_house.py, what all the places of the night share

    @draw("lost_letters", 460, 660, "#f7e9c8", scuff=0.6)  # name, size in pixels, paper, wear (worn, sticker, scuff)
    def _(c):
        c.text(230, 90, "LOST", "show", 116, RED).text(230, 220, "one letter", "hand", 60, INK)

The canvas c is tools/make_decals.py's C: rr rect circ poly line arc text barcode moon plane star, coordinates in pixels, y down.
Fonts: show bar semi med hand sten neon bun mono type lines. In the bake a print is placed with p.printed(name, x, z, height).
A metre of wall right in front of you is about 350 pixels wide on a screen: give a poster of 2 x 3 m some 460 x 660.
"""
import importlib
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "art")]
import printing                                            # noqa: E402

SIZE, PAD = 2048, 8
name = sys.argv[1]
importlib.import_module("prints_" + name)
items = sorted(printing.sheet(), key=lambda t: (-t[1].shape[0], t[0]))
for shrink in (1.0, 0.92, 0.85, 0.78, 0.7, 0.62, 0.55):
    sheet = np.zeros((SIZE, SIZE, 4), np.float32)
    x = y = PAD
    row = 0
    where = {}
    ok = True
    for nm, a in items:
        if shrink < 1.0:
            a = printing.resize(a, shrink)
        h, w = a.shape[:2]
        if x + w + PAD > SIZE:
            x, y, row = PAD, y + row + PAD * 2, 0
        if y + h + PAD > SIZE:
            ok = False
            break
        sheet[y:y + h, x:x + w] = a
        where[nm] = [round(x / SIZE, 6), round(1 - (y + h) / SIZE, 6), round((x + w) / SIZE, 6), round(1 - y / SIZE, 6), round(w / h, 4)]
        x += w + PAD * 2
        row = max(row, h)
    if ok:
        break
if not ok:
    sys.exit("the sheet of %s is full: fewer or smaller prints" % name)
a, rgb = sheet[..., 3], sheet[..., :3]
fill, w = rgb * a[..., None], a.copy()
for r in (2, 6, 18):                                       # colour bleeds outwards under the clear parts, so small copies stay clean
    f = np.stack([gaussian_filter(rgb[..., i] * a, r) for i in range(3)], 2)
    g = gaussian_filter(a, r)
    miss = w < 0.02
    fill[miss] = (f / np.maximum(g[..., None], 1e-4))[miss] * np.minimum(1, g[miss] * 1e4)[:, None]
    w = np.where(miss, np.minimum(1, g * 1e4), w)
rgb = np.where(a[..., None] > 0.02, rgb, np.clip(fill, 0, 1))
out = (np.dstack([rgb, 0.06 + 0.94 * a]) * 255 + 0.5).astype(np.uint8)
d = os.path.join(HERE, "..", "game", "assets", "night")
os.makedirs(d, exist_ok=True)
p = os.path.join(d, name + "_prints.webp")
Image.fromarray(out, "RGBA").save(p, quality=88, method=6, exact=True)
json.dump(where, open(os.path.join(HERE, "..", "art", "decals_%s.json" % name), "w"), indent=0, sort_keys=True)
print("%s: %d prints at %.0f%%, %.0f%% of the sheet, %d KB" % (name, len(items), shrink * 100, 100 * (y + row) / SIZE, os.path.getsize(p) // 1024))
if len(sys.argv) > 2:
    bg = Image.new("RGBA", (SIZE, SIZE), "#a97b46")
    bg.alpha_composite(Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).astype(np.uint8), "RGBA"))
    bg.convert("RGB").resize((1700, 1700), Image.LANCZOS).save(sys.argv[2])
