"""Shrink the rendered interface parts and note where the front of each lies.   python3 tools/pack_ui.py

art/out/ui/*.png (twice the size)  ->  game/assets/ui/<name>.webp  and  game/assets/ui/parts.json
parts.json: name -> [front width, front height, padding, depth below, texture pixels per design pixel]
"""
import json
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC, OUT = os.path.join(ROOT, "art", "out", "ui"), os.path.join(ROOT, "game", "assets", "ui")
os.makedirs(OUT, exist_ok=True)
info = json.load(open(os.path.join(SRC, "parts.json")))
RES = {"board": 1.5, "card": 1.5, "paper": 1.0, "receipt_end": 1.5, "flap_l": 1.0, "flap_r": 1.0, "ribbon": 1.5, "stick": 1.0, "medal": 1.4}


def small(im, k):
    """Colour and alpha shrink separately, or the edges go dark."""
    w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
    a = np.asarray(im.convert("RGBA"), dtype=np.float32) / 255
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:]
    ch = [np.asarray(Image.fromarray(pm[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1)
    rgb = np.stack(ch[:3], 2) / np.maximum(al, 1e-3)[..., None]
    out = np.dstack([np.clip(rgb, 0, 1), al])
    # colour under the empty pixels comes from their neighbours, so filtering never drags in black
    img = Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA")
    solid = img.getchannel("A").point(lambda v: 255 if v > 8 else 0)
    fill = img.convert("RGB")
    for r in (1, 2, 4, 8):
        b = Image.composite(fill, Image.new("RGB", img.size), solid).filter(ImageFilter.BoxBlur(r))
        m = solid.filter(ImageFilter.BoxBlur(r))
        bn, mn = np.asarray(b, dtype=np.float32), np.asarray(m, dtype=np.float32)[..., None] / 255
        g = Image.fromarray(np.clip(bn / np.maximum(mn, 1e-3), 0, 255).astype(np.uint8))
        grow = m.point(lambda v: 255 if v > 0 else 0)
        fill = Image.composite(fill, Image.composite(g, fill, grow), solid)
        solid = grow
    fill.putalpha(img.getchannel("A"))
    return fill


parts = {}
total = 0
for name, (w, h, pad, depth, res) in sorted(info.items()):
    want = RES.get(name, RES.get(name.split("_")[0], 1.5))
    im = small(Image.open(os.path.join(SRC, name + ".png")), want / res)
    if name.startswith("flap"):
        im = im.convert("RGB")
    p = os.path.join(OUT, name + ".webp")
    im.save(p, quality=90, method=6)
    total += os.path.getsize(p)
    parts[name] = [w, h, pad, depth, want]

# soft shadow, cut in nine
S = 96
a = Image.new("L", (S * 3, S * 3), 0)
a.paste(255, (S // 2 + 12, S // 2 + 12, S * 3 - S // 2 - 12, S * 3 - S // 2 - 12))
a = a.filter(ImageFilter.GaussianBlur(17))
im = Image.new("RGBA", a.size, (10, 6, 26, 0))
im.putalpha(a)
im.save(os.path.join(OUT, "shadow.webp"), quality=90)
# darkness in the corners of the screen
y, x = np.mgrid[0:256, 0:256] / 255.0 * 2 - 1
v = np.clip((np.sqrt((x * 0.92) ** 2 + (y * 1.02) ** 2) - 0.55) / 0.95, 0, 1) ** 1.7
im = Image.fromarray(np.dstack([np.full((256, 256), 8), np.full((256, 256), 5), np.full((256, 256), 26), v * 235]).astype(np.uint8), "RGBA")
im.save(os.path.join(OUT, "vignette.webp"), quality=92)
# a soft round light
r = np.sqrt(x * x + y * y)
g = np.clip(1 - r, 0, 1) ** 2.2
Image.fromarray(np.dstack([np.full((256, 256, 3), 255), g * 255]).astype(np.uint8), "RGBA").save(os.path.join(OUT, "glow.webp"), quality=92)
json.dump(parts, open(os.path.join(OUT, "parts.json"), "w"), separators=(",", ":"))
print("%d parts, %d KB" % (len(parts), total // 1024))
