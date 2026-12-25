"""Cut the material sheets into single tiles, for Blender's portrait studio (art/beauty.py runs this)."""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "game", "assets", "tex")
TMP = os.path.join(HERE, "..", "art", "out", "tiles")
os.makedirs(TMP, exist_ok=True)
for sheet, tag in (("mat_a", "a"), ("mat_d", "d")):
    src, mark = os.path.join(TEX, sheet + ".webp"), os.path.join(TMP, "%s_15.png" % tag)
    if os.path.exists(mark) and os.path.getmtime(mark) > os.path.getmtime(src):
        continue
    im = Image.open(src).convert("RGBA")
    s = im.width // 4
    for i in range(16):
        t = im.crop(((i % 4) * s, (i // 4) * s, (i % 4 + 1) * s, (i // 4 + 1) * s))
        r, g, b, a = t.split()
        if tag == "a":
            t.convert("RGB").save(os.path.join(TMP, "a_%d.png" % i))
            a.point(lambda v: min(255, round((255 - v) / 0.9))).save(os.path.join(TMP, "ink_%d.png" % i))
        else:
            Image.merge("RGB", (r, g, Image.new("L", t.size, 235))).save(os.path.join(TMP, "d_%d.png" % i))
            b.save(os.path.join(TMP, "gloss_%d.png" % i))
src, d = os.path.join(TEX, "decals.webp"), os.path.join(TMP, "decals.png")
if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(src):
    im = Image.open(src).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: max(0, round((v - 255 * 0.06) / 0.94))))
    im.save(d)
