"""The icon of the game: a window cut into a cardboard tile, the Moon behind it, the letter on its way.

python3 tools/make_icon.py [preview.png]     ->  game/assets/ui/icon.png (256 x 256) and icon.ico for Windows
Takes the large portraits of art/icons.py if they are there, otherwise the ones the game uses.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(HERE, "..", "game", "assets", "ui")
BIG = os.path.join(HERE, "..", "art", "out", "icons")
N = 1024


def pic(name):
    p = os.path.join(BIG, name + ".png")
    im = Image.open(p if os.path.exists(p) else os.path.join(UI, name + ".webp")).convert("RGBA")
    return im.crop(im.getbbox())


def rrect(box, r, blur=0.0):
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m


def put(to, im, mask, xy=(0, 0)):
    layer = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    layer.paste(im, xy)
    a = ImageChops.multiply(layer.getchannel("A"), mask)
    layer.putalpha(a)
    to.alpha_composite(layer)


def flat(color, a=255):
    return Image.new("RGBA", (N, N), tuple(color) + (a,))


kraft = Image.open(os.path.join(UI, "flap_l.webp")).convert("RGB").crop((440, 140, 940, 640)).resize((N, N), Image.LANCZOS).convert("RGBA")
icon = Image.new("RGBA", (N, N), (0, 0, 0, 0))

# the tile lies on a second one; between them runs the corrugated board
face, base = (26, 14, 998, 946), (26, 90, 998, 1010)
put(icon, flat((58, 34, 20)), rrect(base, 210))
wave = Image.new("RGBA", (N, N), (0, 0, 0, 0))
d = ImageDraw.Draw(wave)
pts = [(x, 962 + 26 * math.sin(x / 1024 * math.tau * 13)) for x in range(-10, 1040, 4)]
d.line(pts, fill=(222, 164, 96, 255), width=15, joint="curve")
put(icon, wave, rrect((40, 100, 984, 1000), 200))
rim = ImageChops.subtract(rrect(base, 210), rrect((26, 74, 998, 990), 210))
put(icon, flat((205, 146, 82)), rim)
put(icon, kraft, rrect(face, 210))
edge = ImageChops.subtract(rrect(face, 210), rrect((26, 26, 998, 958), 210))
put(icon, flat((255, 224, 168), 190), edge)

# a window into the evening
win = (92, 78, 932, 882)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
night = np.zeros((N, N, 4), np.uint8)
top, low = np.array([38, 24, 92]), np.array([186, 52, 150])
f = np.clip((yy - 0.10) / 0.78, 0, 1)[..., None] ** 1.35
glow = np.exp(-(((xx - 0.60) / 0.42) ** 2 + ((yy - 0.40) / 0.42) ** 2) * 1.6)[..., None]
night[..., :3] = np.clip(top + (low - top) * f + np.array([96, 40, 120]) * glow, 0, 255)
night[..., 3] = 255
hole = rrect(win, 150)
put(icon, Image.fromarray(night, "RGBA"), hole)
scene = Image.new("RGBA", (N, N), (0, 0, 0, 0))
rnd = np.random.default_rng(4)
d = ImageDraw.Draw(scene)
for i in range(46):
    x, y, r = rnd.uniform(110, 910), rnd.uniform(96, 620), rnd.uniform(1.6, 4.6)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 244, 222, 220))
# towers of boxes at the lower edge, one lit window here and there
for x, w, h, c in ((92, 150, 250, (70, 34, 104)), (232, 110, 170, (88, 40, 118)), (690, 130, 190, (88, 40, 118)), (806, 140, 290, (70, 34, 104))):
    d.rectangle((x, 882 - h, x + w, 890), fill=c + (255,))
    for q in range(2):
        for k in range(int(h // 74)):
            if rnd.random() < 0.72:
                d.rounded_rectangle((x + 24 + q * 56, 882 - h + 24 + k * 66, x + 52 + q * 56, 882 - h + 60 + k * 66), 5, fill=(255, 196, 92, 255) if rnd.random() < 0.7 else (92, 224, 236, 255))
moon = pic("moon_awake")
k = 640 / moon.width
moon = moon.resize((640, round(moon.height * k)), Image.LANCZOS)
at = (296, 22)
halo = Image.new("L", (N, N), 0)
halo.paste(moon.getchannel("A"), at)
soft = halo.filter(ImageFilter.GaussianBlur(46))
put(scene, flat((255, 214, 236), 200), soft)
scene.alpha_composite(moon, at)
put(icon, scene, hole)

# the way it came, in the colours of air mail
way = Image.new("RGBA", (N, N), (0, 0, 0, 0))
d = ImageDraw.Draw(way)


def curve(t):
    a, b, c = (40, 872), (230, 880), (430, 730)
    u = 1 - t
    return tuple(u * u * a[i] + 2 * u * t * b[i] + t * t * c[i] for i in (0, 1))


colors = ((232, 57, 46), (251, 250, 245), (31, 95, 191), (251, 250, 245))
M = 13
for i in range(M):
    a, b = i / M, (i + 1.04) / M
    seg = [curve(a + (b - a) * j / 8) for j in range(9)]
    d.line(seg, fill=colors[i % 4] + (255,), width=int(16 + 20 * a), joint="curve")
put(icon, way.filter(ImageFilter.GaussianBlur(0.8)), hole)

# a neon tube runs along the cut
tube = ImageChops.subtract(rrect((78, 64, 946, 896), 162), rrect((98, 84, 926, 876), 146))
put(icon, flat((255, 70, 170), 235), tube.filter(ImageFilter.GaussianBlur(26)))
put(icon, flat((255, 70, 170), 255), tube.filter(ImageFilter.GaussianBlur(7)))
put(icon, flat((255, 232, 244)), ImageChops.subtract(rrect((82, 68, 942, 892), 160), rrect((94, 80, 930, 880), 150)).filter(ImageFilter.GaussianBlur(1.2)))

# the letter flies out in front of everything
p = pic("plane_letter")
k = 690 / p.width
p = p.resize((690, round(p.height * k * 1.12)), Image.LANCZOS).rotate(9, Image.BICUBIC, expand=True)
at = (176, 486)
sh = Image.new("L", (N, N), 0)
sh.paste(p.getchannel("A"), (at[0] + 14, at[1] + 34))
put(icon, flat((26, 8, 40), 150), sh.filter(ImageFilter.GaussianBlur(16)))
line = Image.new("L", (N, N), 0)
line.paste(p.getchannel("A"), at)
put(icon, flat((27, 42, 73)), line.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.5)))
icon.alpha_composite(p, at)

small = icon.resize((256, 256), Image.LANCZOS)
small.save(os.path.join(UI, "icon.png"), optimize=True)
sizes = (256, 128, 64, 48, 32, 24, 16)
small.save(os.path.join(UI, "icon.ico"), sizes=[(s, s) for s in sizes], append_images=[icon.resize((s, s), Image.LANCZOS) for s in sizes[1:]])
if len(sys.argv) > 1:
    o = Image.new("RGB", (1500, 1040), (236, 236, 240))
    ImageDraw.Draw(o).rectangle((1060, 520, 1500, 1040), fill=(32, 33, 36))
    o.paste(icon, (8, 8), icon)
    for y in (20, 540):
        x = 1080
        for s in (128, 64, 48, 32, 16):
            q = icon.resize((s, s), Image.LANCZOS)
            o.paste(q, (x, y), q)
            x += s + 16
        q = icon.resize((256, 256), Image.LANCZOS)
        o.paste(q, (1080, y + 160), q)
    o.save(sys.argv[1])
