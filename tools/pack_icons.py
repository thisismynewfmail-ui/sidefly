"""Shrink the rendered icons and give the ones that lie on a scene a rim of cream paper.   python3 tools/pack_icons.py [names...]"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC, OUT = os.path.join(ROOT, "art", "out", "icons"), os.path.join(ROOT, "game", "assets", "ui")
SIZE = 192
RIM = {"pw": 5.0, "ch": 5.0, "plane": 4.5, "crane": 5.0, "ft": 5.0, "res": 4.0, "moon": 4.0}          # in final pixels; the rest stays bare
LIGHT = {"coin_foil": 1.75, "up_foil": 1.6, "crane_gold": 1.6, "up_clip": 1.3, "up_gyro": 1.35, "up_ink": 1.3, "pw_gear": 1.25, "coin_ink": 1.2, "star": 1.3}   # foil reads darker than it is
only = sys.argv[1:]


def shrink(a, s):
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:]
    ch = [np.asarray(Image.fromarray(pm[..., i]).resize((s, s), Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1)
    return np.clip(np.stack(ch[:3], 2) / np.maximum(al, 1e-3)[..., None], 0, 1), al


NAMES = {"pw_crane": "pw_cranes"}
total = 0
n = 0
for f in sorted(os.listdir(SRC)):
    name = f[:-4]
    if not f.endswith(".png") or (only and not any(name.startswith(o) for o in only)):
        continue
    im = Image.open(os.path.join(SRC, f)).convert("RGBA")
    a = np.asarray(im, dtype=np.float32) / 255
    ys, xs = np.where(a[..., 3] > 0.03)
    if len(xs) == 0:
        print("empty:", name)
        continue
    # the picture fills its square: crop to what is there
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = max(x1 - x0, y1 - y0)
    rim = RIM.get(name.split("_")[0], 0.0)
    pad = int(side * (rim + 2.0) / (SIZE - 2 * rim - 4)) + 1
    side += pad * 2
    q = np.zeros((side, side, 4), np.float32)
    oy, ox = (side - (y1 - y0)) // 2, (side - (x1 - x0)) // 2
    q[oy:oy + y1 - y0, ox:ox + x1 - x0] = a[y0:y1, x0:x1]
    rgb, al = shrink(q, SIZE)
    if name in LIGHT:
        rgb = 1 - (1 - rgb) ** LIGHT[name]
    if rim > 0:
        d = distance_transform_edt(al < 0.5)
        r = np.clip(rim - d + 0.5, 0, 1)
        paper = np.array([0.985, 0.955, 0.875])[None, None]
        col = rgb * al[..., None] + paper * (1 - al[..., None])
        rgb = np.where(np.maximum(al, r)[..., None] > 0.01, col, paper)
        al = np.maximum(al, r)
    else:
        i = distance_transform_edt(al < 0.02, return_distances=False, return_indices=True)     # empty pixels borrow their neighbour's colour
        rgb = np.where(al[..., None] > 0.02, rgb, rgb[i[0], i[1]])
    out = Image.fromarray((np.dstack([rgb, al]) * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA")
    p = os.path.join(OUT, NAMES.get(name, name) + ".webp")
    out.save(p, quality=88, method=4)
    total += os.path.getsize(p)
    n += 1
print(n, "icons,", total // 1024, "KB")
