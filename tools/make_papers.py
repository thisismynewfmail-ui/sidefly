"""The sheets a plane can be folded from: front and back of each, 21 x 29.7.   python3 tools/make_papers.py [preview.png]"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "game", "assets", "fonts")
OUT = os.path.join(HERE, "..", "game", "assets", "papers")
os.makedirs(OUT, exist_ok=True)
W, H = 1024, 1448
RED, BLUE, INK, PAPER = "#e8392e", "#1f5fbf", "#1b2a49", "#fbfaf5"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)


HAND = lambda s: font("GochiHand-Regular", s)
DISP = lambda s: font("Shrikhand-Regular", s)
COND = lambda s: font("BarlowCondensed-Bold", s)
pat = Image.open(os.path.join(HERE, "..", "art", "patterns.webp"))
SHEET_INK = np.asarray(pat).astype(np.float32) / 255


def printed(base, idx, tile=360, amount=1.0):
    """Print one of the shared patterns on a coloured sheet."""
    s = SHEET_INK.shape[0] // 4
    t = SHEET_INK[(idx // 4) * s:(idx // 4 + 1) * s, (idx % 4) * s:(idx % 4 + 1) * s]
    # colour and white ink apart: a joint resize would weigh the colour by the ink
    rgb = Image.fromarray((t[..., :3] * 255).astype(np.uint8)).resize((tile, tile), Image.LANCZOS)
    ink = Image.fromarray((t[..., 3] * 255).astype(np.uint8)).resize((tile, tile), Image.LANCZOS)
    a = np.dstack([np.asarray(rgb), np.asarray(ink)]).astype(np.float32) / 255
    a = np.tile(a, (H // tile + 1, W // tile + 1, 1))[:H, :W]
    c = np.array([int(base[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
    rgb = c * (1 - amount * (1 - a[..., :3]))
    rgb = rgb * (1 - a[..., 3:] * amount) + a[..., 3:] * amount
    return Image.fromarray((rgb * 255).astype(np.uint8))


def airmail(d, w=46, step=74, cols=(RED, "#ffffff", BLUE, "#ffffff")):
    """The border: slanted red and blue, on every edge."""
    def run(horizontal, far):
        n = (W if horizontal else H) // step + 3
        for i in range(-1, n):
            a, b = i * step, (i + 1) * step
            k = 34
            if horizontal:
                y0, y1 = (H - w, H) if far else (0, w)
                d.polygon([(a, y1), (b, y1), (b + k, y0), (a + k, y0)], fill=cols[i % len(cols)])
            else:
                x0, x1 = (W - w, W) if far else (0, w)
                d.polygon([(x0, a), (x0, b), (x1, b + k), (x1, a + k)], fill=cols[i % len(cols)])
    for far in (0, 1):
        run(True, far)
        run(False, far)


def new(col=PAPER):
    return Image.new("RGB", (W, H), col)


def moon_doodle(d, x, y, r, col="#e0a92e"):
    rng = random.Random(3)
    for k in range(3):
        pts = [(x + math.cos(a / 20 * math.tau) * (r + rng.uniform(-3, 3)), y + math.sin(a / 20 * math.tau) * (r + rng.uniform(-3, 3))) for a in range(21)]
        d.line(pts, fill=col, width=7, joint="curve")
    d.arc([x - r * .45, y - r * .1, x + r * .45, y + r * .5], 20, 160, fill=col, width=7)
    for s in (-1, 1):
        d.ellipse([x + s * r * .32 - 6, y - r * .2 - 9, x + s * r * .32 + 6, y - r * .2 + 9], fill=col)


def blank():
    f = printed(PAPER, 1, 420, 0.9)
    ImageDraw.Draw(f).line([(128, 0), (128, H)], fill="#f2a59c", width=4)
    return f


def letter():
    f = blank()
    d = ImageDraw.Draw(f)
    d.text((168, 92), "Dear Moon,", font=HAND(104), fill=BLUE)
    y = 262
    for t in ("how are you? I am fine.", "I can see you from my bed.", "Can you see me too?", "Is it cold up there?", "I drew you a blanket.", "If you get this letter", "please write back.", "I will leave the", "window open."):
        d.text((168, y), t, font=HAND(76), fill="#33466b")
        y += 105
    moon_doodle(d, 810, 1210, 96)
    d.text((168, 1258), "love, me", font=HAND(92), fill=RED)
    b = printed("#cfe2f7", 1, 420, 0.4)
    d = ImageDraw.Draw(b)
    airmail(d, 78, 84)
    d.text((W / 2, H * .40), "PAR AVION", font=DISP(120), fill=BLUE, anchor="mm")
    d.text((W / 2, H * .49), "to: the Moon", font=HAND(96), fill=RED, anchor="mm")
    return f, b


def homework():
    f = printed("#fdfdfa", 2, 420, 1.0)
    d = ImageDraw.Draw(f)
    d.line([(120, 0), (120, H)], fill="#f2a59c", width=4)
    y = 110
    for a, ok in (("7 x 8 = 56", 1), ("12 x 12 = 144", 1), ("9 x 7 = 62", 0), ("100 - 58 = 42", 1), ("a paper plane", 1), ("  flies because", 1), ("  it wants to", 0)):
        d.text((160, y), a, font=HAND(100), fill="#33466b")
        c = "#d8402f"
        x = 800
        if ok:
            d.line([(x, y + 60), (x + 30, y + 96), (x + 92, y + 10)], fill=c, width=11)
        else:
            d.line([(x, y + 20), (x + 74, y + 92)], fill=c, width=11)
            d.line([(x + 74, y + 20), (x, y + 92)], fill=c, width=11)
        y += 156
    d.ellipse([700, 1200, 930, 1400], outline="#d8402f", width=12)
    d.text((815, 1296), "B+", font=HAND(150), fill="#d8402f", anchor="mm")
    b = printed("#ffe08a", 0)
    d = ImageDraw.Draw(b)
    for i in range(16):
        d.text((90 + (i % 4) * 230, 130 + (i // 4) * 330), ("+", "=", "x", "?")[(i * 7 + i // 4) % 4], font=HAND(210), fill="#f0bf4d")
    return f, b


def kraft():
    f = printed("#c89a66", 6, 420, 1.0)
    d = ImageDraw.Draw(f)
    for y in (240, 1010):
        d.rectangle([0, y, W, y + 118], fill="#dcb98a")
        d.line([(0, y), (W, y)], fill="#b58750", width=3)
        d.line([(0, y + 118), (W, y + 118)], fill="#b58750", width=3)
    d.text((W / 2, 640), "FRAGILE", font=COND(270), fill="#b3382c", anchor="mm")
    d.text((W / 2, 830), "THIS WAY UP", font=COND(130), fill="#b3382c", anchor="mm")
    for x in (170, 854):
        d.polygon([(x, 440), (x + 62, 520), (x + 26, 520), (x + 26, 590), (x - 26, 590), (x - 26, 520), (x - 62, 520)], fill="#b3382c")
    b = printed("#b98852", 5, 420, 1.0)
    return f, b


def news():
    f = printed("#efeadd", 3, 1024, 1.0)
    d = ImageDraw.Draw(f)
    d.rectangle([0, 0, W, 330], fill="#efeadd")
    d.text((W / 2, 110), "The Daily Fold", font=DISP(140), fill=INK, anchor="mm")
    d.line([(60, 200), (W - 60, 200)], fill=INK, width=6)
    d.text((W / 2, 262), "PLANE SEEN OVER TOWN", font=COND(104), fill=INK, anchor="mm")
    b = printed("#e3ddcd", 3, 900, 0.8)
    return f, b


def washi():
    f = printed("#2f4f94", 7, 330, 1.0)
    d = ImageDraw.Draw(f)
    for x, y, r in ((300, 420, 90), (760, 760, 120), (330, 1130, 70)):
        for k in range(5):
            a = k * math.tau / 5
            cx, cy = x + math.cos(a) * r * .55, y + math.sin(a) * r * .55
            d.ellipse([cx - r * .5, cy - r * .5, cx + r * .5, cy + r * .5], fill="#f7b9c4")
        d.ellipse([x - r * .22, y - r * .22, x + r * .22, y + r * .22], fill="#f6d06a")
    b = printed("#e8564a", 8, 330, 0.9)
    return f, b


def blueprint():
    f = printed("#1c5daf", 9, 512, 1.0)
    d = ImageDraw.Draw(f)
    w = "#eaf4ff"
    d.polygon([(W / 2, 210), (W / 2 + 270, 980), (W / 2, 900), (W / 2 - 270, 980)], outline=w, width=7)
    d.line([(W / 2, 210), (W / 2, 1080)], fill=w, width=4)
    d.arc([W / 2 - 160, 120, W / 2 + 160, 440], 60, 120, fill=w, width=5)
    d.text((W / 2 + 130, 420), "22.5°", font=COND(66), fill=w)
    d.line([(150, 1080), (874, 1080)], fill=w, width=4)
    for x in (150, 874):
        d.line([(x, 1055), (x, 1105)], fill=w, width=4)
    d.text((W / 2, 1140), "DRAWING NO. 5", font=COND(90), fill=w, anchor="mm")
    b = printed("#164a92", 9, 512, 0.8)
    return f, b


def starmap():
    rng = random.Random(5)
    f = printed("#1a1f45", 10, 700, 1.0)
    d = ImageDraw.Draw(f)
    g = "#f2cf7c"
    for r in (190, 330, 470):
        d.ellipse([W / 2 - r, H * .46 - r, W / 2 + r, H * .46 + r], outline="#7f86b8", width=3)
    pts = [(W / 2 + math.cos(a) * r, H * .46 + math.sin(a) * r) for a, r in ((0.3, 330), (1.1, 250), (1.9, 380), (2.8, 300), (3.9, 420), (4.8, 280), (5.6, 360))]
    d.line(pts, fill=g, width=5)
    for x, y in pts:
        d.polygon([(x + math.cos(math.pi * k / 4) * (30 if k % 2 == 0 else 8), y + math.sin(math.pi * k / 4) * (30 if k % 2 == 0 else 8)) for k in range(8)], fill=g)
    b = printed("#4b3a86", 10, 520, 0.9)
    return f, b


TUNE = [0, 0, 4, 4, 5, 5, 4, 3, 3, 2, 2, 1, 1, 0]


def sheet():
    f = printed("#fdf9ec", 0)
    d = ImageDraw.Draw(f)
    ink = "#33353f"
    d.text((W / 2, 96), "Lettre à la Lune", font=DISP(92), fill=ink, anchor="mm")
    y = 230
    n = 0
    for s in range(5):
        for k in range(5):
            d.line([(70, y + k * 26), (W - 70, y + k * 26)], fill="#6d6f7a", width=4)
        for i in range(7):
            step = TUNE[n % 14]
            n += 1
            x = 180 + i * 116
            ny = y + 104 - step * 13 + 13
            d.ellipse([x - 21, ny - 15, x + 21, ny + 15], fill=ink)
            d.line([(x + 18, ny), (x + 18, ny - 92)], fill=ink, width=6)
        y += 236
    b = printed("#f1c8c4", 12, 512, 0.7)
    return f, b


def pixel():
    cols = {"r": "#e8392e", "w": "#fbfaf5", "b": "#1f5fbf", "k": "#1b2a49", "s": "#6fc2f0", "y": "#f6b71e"}
    n = 16
    rng = random.Random(8)
    im = Image.new("RGB", (n, 22), cols["s"])
    px = im.load()
    for x in range(n):
        for y in range(22):
            if y > 17:
                px[x, y] = (111, 194, 72) if y == 18 else (150, 96, 55)
            elif (x * 7 + y * 3) % 29 == 0:
                px[x, y] = (255, 255, 255)
    heart = ["..rr.rr.", ".rrrrrrr", ".rrrrrrr", "..rrrrr.", "...rrr..", "....r..."]
    for j, r in enumerate(heart):
        for i, c in enumerate(r):
            if c == "r":
                px[4 + i, 6 + j] = (232, 57, 46)
    f = im.resize((W, H), Image.NEAREST)
    im2 = Image.new("RGB", (n, 22))
    p2 = im2.load()
    for x in range(n):
        for y in range(22):
            p2[x, y] = (246, 183, 30) if (x + y) % 2 else (232, 57, 46)
    return f, im2.resize((W, H), Image.NEAREST)


def treasure():
    f = printed("#ecd6a4", 6, 420, 0.8)
    d = ImageDraw.Draw(f)
    br = "#7b5230"
    d.polygon([(160, 1160), (120, 860), (260, 640), (220, 420), (480, 250), (760, 330), (900, 560), (840, 860), (900, 1100), (620, 1290), (360, 1240)], outline=br, width=8)
    pts = [(250, 1060), (360, 900), (330, 760), (500, 690), (610, 560), (700, 470)]
    for a, b_ in zip(pts, pts[1:]):
        for k in range(0, 5):
            t0, t1 = k / 5, k / 5 + 0.11
            d.line([(a[0] + (b_[0] - a[0]) * t0, a[1] + (b_[1] - a[1]) * t0), (a[0] + (b_[0] - a[0]) * t1, a[1] + (b_[1] - a[1]) * t1)], fill="#c8322a", width=11)
    x, y = 720, 440
    d.line([(x - 44, y - 44), (x + 44, y + 44)], fill="#c8322a", width=20)
    d.line([(x + 44, y - 44), (x - 44, y + 44)], fill="#c8322a", width=20)
    b = printed("#c79a5b", 6, 420, 1.0)
    return f, b


def banknote():
    f = printed("#cfe6d2", 0)
    d = ImageDraw.Draw(f)
    g = "#2f7d5b"
    for k in range(14):
        r = 60 + k * 30
        d.ellipse([W / 2 - r, H * .45 - r * 1.1, W / 2 + r, H * .45 + r * 1.1], outline="#8cc6a2", width=4)
    d.rectangle([54, 54, W - 54, H - 54], outline=g, width=10)
    d.rectangle([78, 78, W - 78, H - 78], outline=g, width=3)
    moon_doodle(d, W / 2, H * .45, 170, g)
    for x, y in ((170, 170), (W - 170, 170), (170, H - 170), (W - 170, H - 170)):
        d.text((x, y), "100", font=DISP(110), fill=g, anchor="mm")
    b = printed("#7fbf9a", 8, 300, 0.6)
    return f, b


def gift():
    f = printed("#c9352c", 13, 420, 0.35)
    d = ImageDraw.Draw(f)
    rng = random.Random(4)
    for i in range(26):
        x, y, r = rng.randint(60, W - 60), rng.randint(60, H - 60), rng.randint(26, 52)
        for k in range(6):
            a = k * math.tau / 6
            d.line([(x, y), (x + math.cos(a) * r, y + math.sin(a) * r)], fill="#fbeee4", width=6)
    d.rectangle([W / 2 - 62, 0, W / 2 + 62, H], fill="#2f8f5f")
    d.rectangle([W / 2 - 46, 0, W / 2 + 46, H], fill="#39a56f")
    b = printed("#2f8f5f", 13, 420, 0.35)
    return f, b


def foil():
    yy, xx = np.mgrid[0:H, 0:W]
    g = 0.5 + 0.5 * np.sin(xx * .004 + yy * .006)
    a = np.array([246, 183, 30]) * (1 - g[..., None]) + np.array([255, 226, 138]) * g[..., None]
    f = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(f, "RGBA")
    for k in range(-H, W, 90):
        d.line([(k, 0), (k + H, H)], fill=(255, 255, 255, 46), width=22)
    b = Image.fromarray((a * 0.86).astype(np.uint8))
    return f, b


def reply():
    f = printed("#2b2f5e", 10, 620, 0.8)
    d = ImageDraw.Draw(f)
    c = "#fff0c4"
    d.text((110, 90), "Dear you,", font=HAND(112), fill=c)
    y = 260
    for t in ("your letter arrived.", "I read it twice.", "It is cold up here,", "but not tonight.", "Keep the window open."):
        d.text((110, y), t, font=HAND(82), fill=c)
        y += 122
    d.ellipse([560, 960, 930, 1330], fill="#fff3cf")
    d.text((110, 1210), "yours,", font=HAND(92), fill=c)
    b = printed("#f3e3b4", 0)
    d = ImageDraw.Draw(b)
    airmail(d, 78, 84, ("#5a4aa0", "#fff7dc", "#e0a92e", "#fff7dc"))
    return f, b


def madame():
    """Her own paper: diamonds in the four colours of her face, each with the print of its corner, gold thread between them."""
    f = new("#4a2a92")
    d = ImageDraw.Draw(f, "RGBA")
    dw, dh = 256, 362
    cols = ("#e8443a", "#2f7fd6", "#eeb033", "#2bb79a")
    dark = ("#ff8a63", "#9cc9ff", "#d9772a", "#c9f5e2")
    def inside(x, y, cx, cy, k=0.86):
        return abs(x - cx) / (dw / 2) + abs(y - cy) / (dh / 2) < k
    for j in range(-1, H // (dh // 2) + 2):
        for i in range(-1, W // dw + 2):
            cx, cy = i * dw + (dw // 2 if j % 2 else 0), j * dh // 2
            q = (i * 2 + (j % 2) + (j // 2) * 2) % 4 if j % 2 == 0 else (i * 2 + 1 + (j // 2) * 2) % 4
            d.polygon([(cx, cy - dh / 2), (cx + dw / 2, cy), (cx, cy + dh / 2), (cx - dw / 2, cy)], fill=cols[q])
            for a in range(-5, 6):
                for b in range(-7, 8):
                    x, y = cx + a * 27 + (13 if b % 2 else 0), cy + b * 25
                    if not inside(x, y, cx, cy, 0.80):
                        continue
                    if q == 0:
                        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=dark[0])
                    elif q == 1 and (a + b) % 2 == 0:
                        d.polygon([(x + math.cos(math.pi * k / 5 - math.pi / 2) * (12 if k % 2 == 0 else 5), y + math.sin(math.pi * k / 5 - math.pi / 2) * (12 if k % 2 == 0 else 5)) for k in range(10)], fill=dark[1])
                    elif q == 3 and (a + b) % 2 == 0:
                        d.polygon([(x - 9, y + 8), (x + 9, y + 8), (x, y - 9)], fill=dark[3])
            if q == 2:
                for k in range(-9, 10):
                    pts = [(cx + k * 26 + t * 0.55, cy + t) for t in range(-190, 191, 4)]
                    run = [p for p in pts if inside(p[0], p[1], cx, cy, 0.86)]
                    if len(run) > 2:
                        d.line(run, fill=dark[2], width=9)
    for j in range(-1, H // (dh // 2) + 2):                      # gold thread, and a button where it crosses
        for i in range(-1, W // dw + 2):
            cx, cy = i * dw + (dw // 2 if j % 2 else 0), j * dh // 2
            for sx in (-1, 1):
                d.line([(cx, cy - dh / 2), (cx + sx * dw / 2, cy)], fill="#3a1f74", width=13)
                n = 12
                for k in range(n):
                    a, b = k / n + 0.015, k / n + 0.06
                    d.line([(cx + sx * dw / 2 * a, cy - dh / 2 + dh / 2 * a), (cx + sx * dw / 2 * b, cy - dh / 2 + dh / 2 * b)], fill="#ffd873", width=6)
    for j in range(-1, H // (dh // 2) + 2):
        for i in range(-1, W // dw + 2):
            cx, cy = i * dw + (dw // 2 if j % 2 else 0), j * dh // 2 - dh // 2
            d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill="#ffd873", outline="#8a5a12", width=4)
    b = new("#3d2282")
    d = ImageDraw.Draw(b)
    r = 74
    for j in range(H * 4 // (r * 2) + 6):                        # waves on waves
        for i in range(W // (r * 2) + 2):
            cx, cy = i * r * 2 + (r if j % 2 else 0), j * r // 2
            for k, c in ((1.0, "#ffd873"), (0.88, "#4b2c9a"), (0.68, "#ffd873"), (0.58, "#4b2c9a"), (0.38, "#ffd873"), (0.28, "#4b2c9a")):
                d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k], fill=c)
    return f, b


made = []
for name, fn in (("letter", letter), ("homework", homework), ("kraft", kraft), ("news", news), ("washi", washi), ("blueprint", blueprint), ("stars", starmap),
                 ("sheet", sheet), ("pixel", pixel), ("treasure", treasure), ("banknote", banknote), ("gift", gift), ("foil", foil), ("reply", reply), ("madame", madame)):
    f, b = fn()
    # the back is stored as you see it from behind
    for side, im in (("front", f), ("back", b)):
        im.convert("RGB").resize((724, 1024), Image.LANCZOS).save(os.path.join(OUT, "%s_%s.webp" % (name, side)), quality=88, method=6)
    made.append((f, b))
blank().convert("RGB").resize((724, 1024), Image.LANCZOS).save(os.path.join(OUT, "letter_blank.webp"), quality=88, method=6)
print("papers", len(made), sum(os.path.getsize(os.path.join(OUT, x)) for x in os.listdir(OUT) if x.endswith(".webp")) // 1024, "KB")
if len(sys.argv) > 1:
    pv = Image.new("RGB", (len(made) * 130, 2 * 184))
    for i, (f, b) in enumerate(made):
        pv.paste(f.resize((128, 181), Image.LANCZOS), (i * 130, 0))
        pv.paste(b.resize((128, 181), Image.LANCZOS), (i * 130, 184))
    pv.save(sys.argv[1])
