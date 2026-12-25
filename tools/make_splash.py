"""The first picture of the desktop version: the box, still shut, the way scripts/ui/curtain.gd lays it out.

python3 tools/make_splash.py        flap_l.webp + flap_r.webp  ->  game/assets/ui/splash.png
"""
import os

from PIL import Image

UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "ui")
W, H = 1920, 1080
box = Image.new("RGB", (W, H))
for i, name in enumerate(("flap_l", "flap_r")):
    im = Image.open(os.path.join(UI, name + ".webp")).convert("RGB")
    w, h = W // 2 + 2, H + 40
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x, y, x + w, y + h))
    if i == 0:
        im = im.point(lambda v: int(v * 0.9))
    box.paste(im, (0 if i == 0 else W // 2 - 1, -20))
box = box.resize((1600, 900), Image.LANCZOS).quantize(256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)
box.save(os.path.join(UI, "splash.png"), optimize=True)
