"""Everything printed in the city: stamps, labels, posters, stickers, scribbles.   python3 tools/make_decals.py [preview.png]

decals.webp       2048 x 2048, rgb = ink, a = 0.06 + 0.94 x coverage (never 0: importers throw colour away under clear pixels)
art/decals.json   name -> [u0, v0, u1, v1, width / height]   (v runs up, as in Blender)
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = [os.path.join(HERE, "..", "game", "assets", "fonts"), os.path.join(HERE, "..", "art", "fonts")]
SIZE, SS, PAD = 2048, 3, 6
INK, WHITE, CREAM, RED, BLUE, GOLD, MINT, VIOLET = "#17142b", "#f8f5ee", "#f3e6cc", "#d9322b", "#1f5fbf", "#f3b21d", "#18b295", "#7a45d6"
PINK, CYAN, KRAFT, DARK, ORANGE, SKY = "#ff3f94", "#24d3ee", "#c2935a", "#2a2440", "#f07a24", "#8fd6e8"
FN = {"show": "Shrikhand-Regular", "bar": "BarlowCondensed-Bold", "semi": "BarlowCondensed-SemiBold", "med": "BarlowCondensed-Medium", "hand": "GochiHand-Regular",
      "sten": "SairaStencilOne-Regular", "neon": "TiltNeon-Regular", "bun": "Bungee-Regular", "mono": "RubikMonoOne-Regular", "type": "SpecialElite-Regular", "lines": "Monoton-Regular"}
ALL = []


def font(k, size):
    for d in FONTS:
        p = os.path.join(d, FN[k] + ".ttf")
        if os.path.exists(p):
            return ImageFont.truetype(p, max(4, int(size * SS)))
    raise FileNotFoundError(k)


class C:
    """A little canvas in atlas pixels."""

    def __init__(self, w, h, bg=None, round_=0):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        if bg:
            self.rr(0, 0, w, h, round_, bg)

    def rr(self, x0, y0, x1, y1, r, fill=None, line=None, width=2):
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS - 1, y1 * SS - 1], r * SS, fill=fill, outline=line, width=int(width * SS))
        return self

    def rect(self, x0, y0, x1, y1, fill=None, line=None, width=2):
        self.d.rectangle([x0 * SS, y0 * SS, x1 * SS - 1, y1 * SS - 1], fill=fill, outline=line, width=int(width * SS))
        return self

    def circ(self, x, y, r, fill=None, line=None, width=2, ry=None):
        ry = r if ry is None else ry
        self.d.ellipse([(x - r) * SS, (y - ry) * SS, (x + r) * SS, (y + ry) * SS], fill=fill, outline=line, width=int(width * SS))
        return self

    def poly(self, pts, fill):
        self.d.polygon([(p[0] * SS, p[1] * SS) for p in pts], fill=fill)
        return self

    def line(self, pts, fill, width=3, round_=True):
        q = [(p[0] * SS, p[1] * SS) for p in pts]
        self.d.line(q, fill=fill, width=max(1, int(width * SS)), joint="curve")
        if round_:
            k = width * SS / 2
            for p in (q[0], q[-1]):
                self.d.ellipse([p[0] - k, p[1] - k, p[0] + k, p[1] + k], fill=fill)
        return self

    def arc(self, x, y, r, a0, a1, fill, width=3, ry=None):
        ry = r if ry is None else ry
        self.d.arc([(x - r) * SS, (y - ry) * SS, (x + r) * SS, (y + ry) * SS], a0, a1, fill=fill, width=int(width * SS))
        return self

    def text(self, x, y, s, f, size, fill, anchor="mm", fit=None, turn=0.0, space=0.0):
        ft = font(f, size)
        if fit:
            w = self.d.textlength(s, font=ft) / SS + space * max(0, len(s) - 1)
            if w > fit:
                size *= fit / w
                ft = font(f, size)
        if turn or space:
            tw = sum(self.d.textlength(c, font=ft) for c in s) + space * SS * max(0, len(s) - 1)
            t = Image.new("RGBA", (int(tw + size * SS), int(size * SS * 1.8)), (0, 0, 0, 0))
            td = ImageDraw.Draw(t)
            if space:
                px = size * SS / 2
                for c in s:
                    td.text((px, t.size[1] / 2), c, font=ft, fill=fill, anchor="lm")
                    px += self.d.textlength(c, font=ft) + space * SS
            else:
                td.text((t.size[0] / 2, t.size[1] / 2), s, font=ft, fill=fill, anchor="mm")
            t = t.rotate(turn, expand=True, resample=Image.BICUBIC)
            ox = {"l": -size * SS / 2, "m": -t.size[0] / 2, "r": -t.size[0] + size * SS / 2}[anchor[0]]
            layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            layer.paste(t, (int(x * SS + ox), int(y * SS - t.size[1] / 2)))
            self.im.alpha_composite(layer)
        else:
            self.d.text((x * SS, y * SS), s, font=ft, fill=fill, anchor=anchor)
        return self

    def barcode(self, x, y, w, h, seed=1, fill=INK):
        r = random.Random(seed)
        px = x
        while px < x + w:
            b = r.choice((1.5, 1.5, 3, 4.5))
            if px + b <= x + w:
                self.rect(px, y, px + b, y + h, fill)
            px += b + r.choice((1.5, 1.5, 3))
        return self

    def moon(self, x, y, r, fill="#fdf3d0", dark="#e3cf9a", face=True):
        self.circ(x, y, r, fill)
        for dx, dy, k in ((-0.45, -0.35, 0.20), (0.35, -0.52, 0.13), (0.52, 0.30, 0.17), (-0.20, 0.60, 0.12), (-0.62, 0.22, 0.10)):
            self.circ(x + dx * r, y + dy * r, k * r, dark)
        if face:
            for s in (-1, 1):
                self.arc(x + s * r * 0.30, y + r * 0.02, r * 0.14, 10, 170, INK, r * 0.05)
            self.arc(x, y + r * 0.22, r * 0.16, 20, 160, INK, r * 0.05)
        return self

    def plane(self, x, y, s, fill=INK, turn=0.0):
        c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for pts, f in (([(1, -0.10), (-1, -0.62), (-0.55, 0.02)], fill), ([(1, -0.10), (-0.42, 0.10), (-0.50, 0.62)], fill)):
            self.poly([(x + (px * c - py * k) * s, y + (px * k + py * c) * s) for px, py in pts], f)
        return self

    def star(self, x, y, r, fill, n=5, inner=0.45, a0=-90):
        self.poly([(x + math.cos(math.radians(a0 + 180 * i / n)) * (r if i % 2 == 0 else r * inner), y + math.sin(math.radians(a0 + 180 * i / n)) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)], fill)
        return self

    # --- finishing
    def done(self, name, worn=0.0, sticker=0.0, scuff=0.0, seed=0):
        im = self.im
        if sticker:
            im = outline(im, sticker, WHITE)
        a = np.asarray(im).astype(np.float32)
        h, w = a.shape[:2]
        r = np.random.default_rng(seed + len(ALL))
        if worn:                                    # a rubber stamp or stencil: patchy ink
            n = gaussian_filter(r.normal(size=(h, w)), 1.6 * SS)
            n2 = gaussian_filter(r.normal(size=(h, w)), 14 * SS)
            v = n / n.std() * 0.55 + n2 / n2.std() * 0.6
            a[..., 3] *= np.clip(1.25 - worn * (0.55 + 0.55 * v), 0, 1)
        if scuff:                                   # print rubbed off a sheet
            n = gaussian_filter(r.normal(size=(h, w)), 1.2 * SS)
            n2 = gaussian_filter(r.normal(size=(h, w)), 20 * SS)
            v = np.clip((n / n.std() * 0.5 + n2 / n2.std() * 0.8 - 1.5) * 2, 0, 1)[..., None] * scuff
            a[..., :3] = a[..., :3] * (1 - v) + np.array([236, 226, 206]) * v
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        ALL.append((name, down(im, (im.size[0] // SS, im.size[1] // SS))))


def down(im, size):
    """Shrink without dark fringes."""
    a = np.asarray(im).astype(np.float32) / 255
    p = a.copy()
    p[..., :3] *= a[..., 3:]
    ch = [np.asarray(Image.fromarray(p[..., i]).resize(size, Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1)
    rgb = np.stack(ch[:3], 2) / np.maximum(al[..., None], 1e-3)
    return np.dstack([np.clip(rgb, 0, 1), al])


def outline(im, px, col):
    """The white rim of a die-cut sticker."""
    k = int(px * SS)
    a = im.split()[3]
    big = Image.new("L", (im.size[0] + 2 * k, im.size[1] + 2 * k), 0)
    big.paste(a, (k, k))
    m = np.asarray(big).astype(np.float32) / 255
    from scipy.ndimage import distance_transform_edt
    d = distance_transform_edt(m < 0.5)
    rim = np.clip(k - d, 0, 1)
    base = Image.new("RGBA", big.size, col)
    base.putalpha(Image.fromarray((rim * 255).astype(np.uint8)))
    base.alpha_composite(im, (k, k))
    return base


# =============================================================== shipping
c = C(420, 150)
c.rr(6, 6, 414, 144, 10, None, RED, 7)
c.text(262, 76, "FRAGILE", "sten", 92, RED, fit=270)
c.poly([(38, 24), (98, 24), (90, 72), (74, 88), (62, 88), (46, 72)], RED).rect(65, 86, 71, 118, RED).rr(44, 116, 92, 126, 4, RED)
c.poly([(72, 24), (64, 44), (76, 54), (66, 76), (70, 76), (82, 53), (72, 43), (79, 24)], (0, 0, 0, 0))
c.done("fragile", worn=0.55)
c = C(230, 260)
for x in (68, 162):
    c.poly([(x, 10), (x + 52, 78), (x + 20, 78), (x + 20, 176), (x - 20, 176), (x - 20, 78), (x - 52, 78)], INK)
c.rect(12, 190, 218, 204, INK)
c.text(115, 232, "THIS WAY UP", "sten", 40, INK, fit=206)
c.done("this_way_up", worn=0.55)
c = C(150, 170)
c.d.pieslice([10 * SS, 14 * SS, 140 * SS, 144 * SS], 180, 360, fill=INK)
for i in range(3):
    c.circ(10 + 21.7 + i * 43.3, 80, 21.7, (0, 0, 0, 0), ry=10)
c.line([(75, 14), (75, 136)], INK, 6).arc(62, 136, 13, 0, 180, INK, 6)
for i in range(4):
    c.line([(24 + i * 32, 2), (18 + i * 32, 14)], INK, 4)
c.done("keep_dry", worn=0.5)
c = C(330, 230, WHITE, 8)
c.rect(0, 0, 330, 46, INK).text(14, 24, "PRIORITY: MOON", "bar", 34, WHITE, "lm").text(318, 24, "1/1", "bar", 30, GOLD, "rm")
c.text(14, 64, "FROM", "bar", 15, "#8a8496", "lm").text(14, 86, "A window, third floor", "hand", 25, INK, "lm")
c.text(14, 114, "TO", "bar", 15, "#8a8496", "lm").text(14, 142, "THE MOON", "mono", 34, INK, "lm").text(14, 170, "(you can't miss it)", "hand", 22, INK, "lm")
c.barcode(14, 186, 210, 34, 5).circ(284, 178, 34, None, RED, 4).text(284, 172, "BY", "bar", 17, RED).text(284, 189, "THROW", "bar", 20, RED)
c.done("ship_label", scuff=0.5)
c = C(300, 150, WHITE, 6)
c.barcode(16, 12, 268, 100, 11).text(150, 130, "0 238 855 000 M", "bar", 26, INK, space=2)
c.done("barcode", scuff=0.4)
c = C(150, 150)
for k in range(3):
    a = math.radians(-90 + 120 * k)
    p = lambda ang, r: (75 + math.cos(a + ang) * r, 78 + math.sin(a + ang) * r)
    c.poly([p(-0.62, 60), p(0.10, 62), p(0.42, 74), p(0.62, 44), p(0.98, 66) if False else p(0.80, 34), p(0.30, 38), p(-0.42, 34)], INK)
c.done("recycle", worn=0.5)
c = C(300, 160)
c.circ(78, 80, 70, None, INK, 5).circ(78, 80, 46, None, INK, 3)
c.text(78, 70, "GATE", "bar", 24, INK).text(78, 94, "1", "bar", 28, INK)
for i in range(12):
    a = math.radians(i * 30)
    c.star(78 + math.cos(a) * 58, 80 + math.sin(a) * 58, 6, INK)
for k in range(5):
    c.line([(150 + i * 5, 36 + k * 22 + math.sin(i * 0.55) * 6) for i in range(29)], INK, 4)
c.done("postmark", worn=0.75)
c = C(260, 92, WHITE, 10)
for i in range(18):
    x = -20 + i * 18
    c.poly([(x, 92), (x + 9, 92), (x + 21, 78), (x + 12, 78)], RED if i % 2 else BLUE)
    c.poly([(x, 14), (x + 9, 14), (x + 21, 0), (x + 12, 0)], RED if i % 2 else BLUE)
c.text(130, 47, "PAR AVION", "show", 42, BLUE, fit=232)
c.done("par_avion", scuff=0.3)
c = C(380, 84, "#e8452f", 6)
c.text(190, 43, "HANDLE WITH CARE", "sten", 46, WHITE, fit=350)
c.done("handle", scuff=0.8)
c = C(150, 180)
r_ = 5
c.rect(8, 8, 142, 172, WHITE)
for i in range(11):
    for (x, y) in ((8 + i * 13.4, 8), (8 + i * 13.4, 172)):
        c.circ(x, y, r_ - 1, WHITE)
for i in range(13):
    for (x, y) in ((8, 8 + i * 13.7), (142, 8 + i * 13.7)):
        c.circ(x, y, r_ - 1, WHITE)
c.rect(18, 18, 132, 162, "#20305f").moon(75, 78, 36).text(75, 141, "1 WISH", "bar", 32, WHITE)
c.done("stamp_moon", scuff=0.3)
nums = C(700, 110)
for i in range(10):
    nums.text(35 + i * 70, 55, str(i), "sten", 104, INK)
nums.done("digits", worn=0.45)
c = C(230, 300, GOLD, 4)
c.circ(115, 112, 84, WHITE).plane(112, 118, 58, INK, -14).circ(115, 112, 84, None, RED, 17).line([(58, 55), (172, 169)], RED, 17, False)
c.text(115, 232, "NO THROWING", "bar", 47, INK, fit=205).text(115, 272, "(except you)", "hand", 28, INK)
c.done("no_throwing", scuff=0.8)
c = C(220, 290, "#fbf6e6", 2)
c.text(110, 30, "LOST CAT", "mono", 36, INK, fit=196)
c.circ(110, 130, 62, DARK).poly([(56, 112), (58, 48), (96, 78)], DARK).poly([(164, 112), (162, 48), (124, 78)], DARK)
for s in (-1, 1):
    c.circ(110 + s * 24, 122, 14, "#ffe15a").circ(110 + s * 24 + 3, 122, 6, INK)
    c.line([(110 + s * 26, 150), (110 + s * 62, 144)], "#8a8496", 2).line([(110 + s * 26, 155), (110 + s * 62, 158)], "#8a8496", 2)
c.poly([(104, 142), (116, 142), (110, 150)], PINK)
c.text(110, 214, "answers to 'Tape'", "hand", 26, INK).text(110, 240, "last seen: on a roof,", "hand", 22, INK).text(110, 262, "Night Market, 1.6 km", "hand", 22, INK)
c.done("lost_cat", scuff=0.6)
c = C(230, 330, "#1d1a4a", 3)
for i in range(26):
    r = random.Random(i * 7 + 3)
    c.star(r.uniform(10, 220), r.uniform(10, 200), r.uniform(2, 5), "#8f86ff", 4, 0.3)
c.moon(115, 132, 78)
c.text(115, 38, "TONIGHT", "bar", 40, "#ffd75e", space=6).text(115, 246, "THE MOON", "show", 47, WHITE, fit=212).text(115, 284, "one night only (again)", "hand", 23, "#c9c3ff").text(115, 312, "doors: always open", "med", 20, "#8f86ff")
c.done("poster_moon", scuff=0.7)
c = C(230, 330, "#e84b35", 3)
c.rect(14, 14, 216, 316, None, CREAM, 4).text(115, 58, "VOTE", "mono", 60, CREAM, fit=186).text(115, 106, "BOX", "mono", 66, INK, fit=186)
c.poly([(56, 176), (115, 150), (174, 176), (115, 204)], "#e6b87a").poly([(56, 176), (115, 204), (115, 270), (56, 240)], "#b9834b").poly([(174, 176), (115, 204), (115, 270), (174, 240)], "#d09c61")
c.poly([(56, 176), (115, 204), (98, 218), (40, 190)], "#f0ca92").poly([(174, 176), (115, 204), (132, 218), (190, 190)], "#f5d6a4")
c.text(115, 294, "there's room for everyone", "hand", 21, CREAM)
c.done("vote_box", scuff=0.9)
c = C(120, 120)
c.circ(60, 60, 54, GOLD).circ(42, 46, 8, INK, ry=11).circ(78, 46, 8, INK, ry=11).arc(60, 62, 31, 15, 165, INK, 7)
c.done("smiley", sticker=5, scuff=0.4)
# mouths: painted stickers, all our own monsters
def mouth(name, w, h, shape, teeth_up, teeth_dn, tongue=None, fill="#b8182f"):
    m = C(w, h)
    cx, cy = w / 2, h / 2
    pts = []
    for i in range(80):
        a = math.tau * i / 80
        x, y = math.cos(a), math.sin(a)
        pts.append((cx + x * (w / 2 - 12), cy + shape(x, y) * (h / 2 - 12)))
    mask = Image.new("L", m.im.size, 0)
    ImageDraw.Draw(mask).polygon([(p[0] * SS, p[1] * SS) for p in pts], fill=255)
    m.poly(pts, fill)
    m.d.ellipse([(cx - w * 0.30) * SS, (cy + h * 0.10) * SS, (cx + w * 0.30) * SS, (cy + h * 0.75) * SS], fill="#5c0c22")
    if tongue:
        m.d.ellipse([(cx - w * 0.22) * SS, (cy + h * 0.12) * SS, (cx + w * 0.22) * SS, (cy + h * 0.62) * SS], fill=tongue)
    for n, up in ((teeth_up, True), (teeth_dn, False)):
        for i in range(n):
            u = (i + 0.5) / n * 2 - 1
            tx = cx + u * (w / 2 - 14)
            tw = (w - 28) / n
            edge = max([p[1] for p in pts], key=lambda y: 0) if False else None
            col = [p for p in pts if abs(p[0] - tx) < tw * 0.75]
            if not col:
                continue
            y0 = min(p[1] for p in col) if up else max(p[1] for p in col)
            th = h * (0.30 if up else 0.24) * (1 - 0.25 * abs(u))
            box = [(tx - tw / 2 + 1.5) * SS, (y0 - 20) * SS, (tx + tw / 2 - 1.5) * SS, (y0 + th) * SS] if up else [(tx - tw / 2 + 1.5) * SS, (y0 - th) * SS, (tx + tw / 2 - 1.5) * SS, (y0 + 20) * SS]
            m.d.rounded_rectangle(box, 7 * SS, fill="#f4f0da")
            m.d.rounded_rectangle([box[0] + 3 * SS, box[1], box[0] + 7 * SS, box[3] - 8 * SS if up else box[3]], 2 * SS, fill="#ffffff")
    m.im.putalpha(ImageChops.multiply(m.im.split()[3], mask))
    m.d = ImageDraw.Draw(m.im)
    m.line(pts + pts[:2], INK, 11)
    m.done(name, scuff=0.35)


mouth("mouth_scream", 260, 170, lambda x, y: y * 0.98 if y < 0 else (y * 0.98 - 0.42 * (1 - abs(x)) * y if abs(x) < 1 else y), 6, 6)
mouth("mouth_grin", 280, 130, lambda x, y: (y * 0.35 - 0.55 + 0.30 * (x * x)) if False else (-0.55 - 0.35 * x * x + 0.0 * y if y < 0 else 0.98 * math.sqrt(max(0, 1 - x * x)) - 0.55 * x * x * 1.6 if y >= 0 else 0), 8, 0, "#e8506a")
mouth("mouth_ooh", 130, 150, lambda x, y: y, 3, 0, "#e8506a")
mouth("mouth_zig", 280, 110, lambda x, y: y * 0.8 + 0.12 * math.sin(x * 11), 9, 9)
c = C(190, 190)
r = random.Random(4)
for k in range(7):
    ph, ex, ey = r.uniform(0, 6), r.uniform(74, 88), r.uniform(74, 88)
    c.line([(95 + math.cos(ph + i * 0.16) * (ex + 2 * math.sin(i * 0.9 + k)), 95 + math.sin(ph + i * 0.16) * (ey + 2 * math.cos(i * 0.7 + k))) for i in range(46)], INK, 2.6)
c.done("scribble", worn=0.15)
c = C(300, 200)
r = random.Random(9)
for i in range(330):
    x, y = r.uniform(8, 292), r.uniform(6, 194)
    k = 1 - (y / 200) ** 1.6
    if r.random() > k + 0.12:
        continue
    a = math.radians(38 + (x - 150) * 0.10 + r.uniform(-9, 9))
    l = r.uniform(7, 13)
    c.line([(x, y), (x - math.cos(a) * l, y + math.sin(a) * l)], INK, 2.8)
c.done("hair", worn=0.1)
for nm, fn in {
    "chalk_star": lambda c: c.line([(60 + math.cos(math.radians(-90 + 144 * i)) * 48, 62 + math.sin(math.radians(-90 + 144 * i)) * 48) for i in range(6)], WHITE, 5),
    "chalk_plane": lambda c: c.line([(110, 36), (10, 22), (40, 56), (46, 96), (62, 66), (110, 36), (40, 56)], WHITE, 5),
    "chalk_arrow": lambda c: c.line([(10, 86), (34, 60), (60, 72), (98, 34)], WHITE, 6).line([(70, 32), (100, 32), (102, 62)], WHITE, 6),
    "chalk_moon": lambda c: c.arc(60, 60, 46, 40, 320, WHITE, 6).arc(84, 60, 36, 70, 290, WHITE, 5),
}.items():
    c = C(120, 120)
    fn(c)
    c.done(nm, worn=0.95)
c = C(200, 84)
for i in range(4):
    c.line([(20 + i * 20, 14), (16 + i * 20, 70)], WHITE, 5)
c.line([(6, 62), (92, 20)], WHITE, 5)
for i in range(3):
    c.line([(120 + i * 20, 14), (117 + i * 20, 70)], WHITE, 5)
c.done("chalk_tally", worn=0.95)
for nm, cols in {"flower_a": ("#ff4f8b", "#ffd24a"), "flower_b": ("#ffb01f", "#7a3b12"), "flower_c": ("#f7f3ea", "#ffb01f")}.items():
    c = C(130, 130)
    for i in range(6):
        a = math.radians(i * 60)
        c.circ(65 + math.cos(a) * 34, 65 + math.sin(a) * 34, 24, cols[0]).line([(65, 65), (65 + math.cos(a) * 46, 65 + math.sin(a) * 46)], "#00000040", 3)
    c.circ(65, 65, 19, cols[1])
    c.done(nm)
c = C(100, 100)
c.circ(50, 50, 46, "#e0a24c").circ(50, 50, 46, None, "#a86a24", 6).circ(50, 50, 33, None, "#b87a30", 3)
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    c.circ(50 + sx * 10, 50 + sy * 10, 6, "#4a2a10")
c.line([(40, 40), (60, 60)], CREAM, 4).line([(60, 40), (40, 60)], CREAM, 4)
c.done("button")
c = C(250, 120, WHITE, 60)
c.rr(6, 6, 244, 114, 54, "#14a673").text(125, 60, "RECYCLED CITY", "bar", 40, WHITE, fit=200)
c.done("green_dot", scuff=0.5)
c = C(200, 200, "#f7d23e", 4)
c.poly([(100, 22), (182, 168), (18, 168)], INK).poly([(100, 46), (162, 156), (38, 156)], "#f7d23e").text(100, 122, "!", "mono", 74, INK)
c.text(100, 184, "LOW FLYING LETTERS", "bar", 19, INK, fit=180)
c.done("warning", scuff=0.8)

# =============================================================== Mixtape Mile
def cassette(name, bg, a, b, side):
    c = C(330, 150, bg, 8)
    c.rect(0, 26, 330, 32, a).rect(0, 36, 330, 42, b).rect(0, 118, 330, 150, a)
    c.rr(10, 50, 320, 112, 6, WHITE)
    for y in (76, 102):
        c.line([(20, y), (310, y)], "#b9b3c6", 1.5, False)
    c.circ(26, 14, 9, a).text(26, 14, side, "bar", 16, WHITE)
    return c


c = cassette("a", "#f6efdf", PINK, CYAN, "A")
c.text(24, 63, "songs for going up", "hand", 28, INK, "lm").text(24, 90, "(play loud)", "hand", 25, INK, "lm").text(165, 134, "C-90  NIGHT FERRIC", "bar", 24, WHITE, space=2)
c.done("tape_a", scuff=0.4)
c = cassette("b", "#1f1b3a", GOLD, VIOLET, "B")
c.text(24, 63, "what the Moon hums", "hand", 28, INK, "lm").text(24, 90, "C C G G A A G", "hand", 26, VIOLET, "lm").text(165, 134, "C-60  CHROME", "bar", 24, INK, space=2)
c.done("tape_b", scuff=0.4)
for nm, bg, fg in (("disc_a", PINK, INK), ("disc_b", GOLD, INK), ("disc_c", CYAN, INK)):
    c = C(170, 170)
    c.circ(85, 85, 82, bg).circ(85, 85, 82, None, INK, 3).circ(85, 85, 62, None, fg, 2).circ(85, 85, 9, INK)
    c.text(85, 46, {"disc_a": "SIDE UP", "disc_b": "33 1/3", "disc_c": "LOOP"}[nm], "mono", 21, fg).text(85, 122, {"disc_a": "THE CREASES", "disc_b": "ORIGAMI FM", "disc_c": "DJ FLAP"}[nm], "bar", 22, fg)
    c.done(nm)
c = C(200, 200, "#ff3f94", 2)
for i in range(9):
    c.circ(100, 200, 180 - i * 20, ("#1d1a4a", "#ffb02e")[i % 2])
c.text(100, 26, "SUNSET ON B-SIDE", "bar", 25, WHITE, fit=184)
c.done("album_a", scuff=0.5)
c = C(200, 200, "#12b7a6", 2)
for i in range(7):
    c.line([(0, 40 + i * 24), (60, 40 + i * 24 - 16 * math.sin(i)), (130, 40 + i * 24 + 20 * math.cos(i)), (200, 40 + i * 24)], INK, 6)
c.circ(140, 72, 34, "#ffd24a").text(14, 184, "WAVES", "mono", 26, WHITE, "lm")
c.done("album_b", scuff=0.5)
c = C(200, 200, "#f3e6cc", 2)
c.star(100, 92, 76, RED, 12, 0.72).circ(100, 92, 40, WHITE).circ(100, 92, 24, BLUE).circ(100, 92, 11, INK).text(100, 184, "I SEE YOU TOO", "bar", 25, INK)
c.done("album_c", scuff=0.5)
c = C(200, 200, "#231c4d", 2)
for i in range(5):
    for j in range(5):
        c.rr(16 + i * 35, 16 + j * 35, 44 + i * 35, 44 + j * 35, 5, (PINK, CYAN, GOLD, VIOLET, MINT)[(i * 2 + j * 3) % 5])
c.done("album_d", scuff=0.4)
c = C(240, 130, "#fff3c9", 6)
c.arc(120, 128, 92, 208, 332, INK, 3).arc(120, 128, 92, 300, 332, RED, 8)
for i in range(11):
    a = math.radians(208 + i * 12.4)
    c.line([(120 + math.cos(a) * 92, 128 + math.sin(a) * 92), (120 + math.cos(a) * 104, 128 + math.sin(a) * 104)], INK, 3)
a = math.radians(292)
c.line([(120, 128), (120 + math.cos(a) * 88, 128 + math.sin(a) * 88)], INK, 4).text(120, 104, "VU", "bar", 28, INK)
c.done("vu_meter")
c = C(250, 60)
c.poly([(10, 8), (10, 52), (48, 30)], WHITE).rect(72, 8, 84, 52, WHITE).rect(94, 8, 106, 52, WHITE).rect(130, 8, 174, 52, WHITE).circ(216, 30, 23, RED)
c.done("transport")
c = C(230, 330, "#14122e", 3)
for i in range(14):
    c.line([(115, 150), (115 + math.cos(i * 0.4488) * 200, 150 + math.sin(i * 0.4488) * 200)], (PINK, "#5b2bd6")[i % 2], 10, False)
c.rect(0, 236, 230, 330, "#14122e").rr(48, 96, 182, 206, 10, INK).circ(82, 152, 26, CYAN).circ(148, 152, 26, CYAN).circ(82, 152, 10, INK).circ(148, 152, 10, INK).rr(74, 106, 156, 118, 3, PINK)
c.text(115, 40, "DJ BOX", "mono", 48, WHITE, fit=206).text(115, 262, "ALL NIGHT", "bun", 32, GOLD, fit=200).text(115, 300, "bring batteries", "hand", 27, WHITE)
c.done("poster_dj", scuff=0.7)
c = C(230, 330, "#f7e9c8", 3)
c.text(115, 50, "PUT", "show", 58, RED).text(115, 104, "YOUR EAR", "show", 42, INK, fit=206).text(115, 150, "TO THE WALL", "show", 36, INK, fit=206)
for i in range(4):
    c.arc(115, 330, 40 + i * 32, 180, 360, (RED, INK)[i % 2], 9)
c.done("poster_ear", scuff=0.9)

# =============================================================== Night Market
c = C(230, 330, "#fff7df", 3)
c.rect(0, 0, 230, 54, "#c62a2a").text(115, 28, "MENU", "bun", 40, "#ffe08a")
for i, (a_, b_) in enumerate((("star dumplings", "6"), ("long noodles", "8"), ("longer noodles", "9"), ("soup of the night", "7"), ("fried moon", "12"), ("one (1) bean", "1"), ("a nice sit down", "0"))):
    y = 80 + i * 34
    c.text(14, y, a_, "hand", 26, INK, "lm").text(216, y, b_, "bar", 28, "#c62a2a", "rm").line([(14, y + 16), (216, y + 16)], "#d9c9a0", 1.5, False)
c.done("menu", scuff=0.6)
c = C(340, 220, "#d92b22", 0)
c.rect(0, 0, 340, 22, "#ffcf4a").rect(0, 198, 340, 220, "#ffcf4a")
c.text(170, 74, "LUCKY", "bun", 58, "#ffe9a8", fit=300).text(170, 134, "NOODLE", "bun", 62, WHITE, fit=310)
c.line([(20 + i * 6, 176 + math.sin(i * 0.7) * 8) for i in range(51)], "#ffcf4a", 6)
c.done("noodle", scuff=0.4)
c = C(340, 150, "#1f5fbf", 0)
c.rect(0, 0, 340, 12, "#ffcf4a").rect(0, 138, 340, 150, "#ffcf4a")
c.d.ellipse([110 * SS, 42 * SS, 290 * SS, 108 * SS], fill="#dfe9f5")
c.poly([(276, 75), (326, 46), (326, 104)], "#dfe9f5").circ(144, 68, 7, INK)
for i in range(4):
    c.arc(176 + i * 24, 75, 15, 100, 260, "#8fa9c9", 3)
c.text(170, 26, "SARDINES IN STARLIGHT", "bar", 25, WHITE, fit=310).text(170, 126, "they have had worse", "hand", 20, "#cfe3ff")
c.done("sardines", scuff=0.4)
c = C(220, 260, "#f5ecd6", 0)
c.rect(0, 0, 220, 110, "#b3202c").text(110, 50, "SOUP", "show", 62, "#f8e6b8").text(110, 92, "of the night", "hand", 28, "#f8e6b8").circ(110, 150, 34, "#f3b21d").circ(110, 150, 34, None, "#b3202c", 4).text(110, 152, "NO. 9", "bar", 26, INK).text(110, 222, "CONTAINS: SOUP", "bar", 24, INK)
c.done("soup", scuff=0.4)
c = C(220, 260, "#18b295", 0)
for i in range(16):
    r = random.Random(i + 40)
    c.circ(r.uniform(10, 210), r.uniform(10, 250), r.uniform(4, 15), "#6fe0c9")
c.text(110, 130, "FIZZ", "show", 80, WHITE, fit=164, turn=12).text(110, 226, "opens itself", "hand", 26, INK)
c.done("fizz", scuff=0.4)
c = C(140, 140)
c.star(70, 70, 68, RED, 14, 0.80).text(70, 58, "99", "bun", 46, WHITE).text(70, 96, "folds", "hand", 24, WHITE)
c.done("price")
c = C(210, 210)
c.circ(105, 118, 82, "#f8f5ee").poly([(34, 88), (40, 14), (92, 46)], "#f8f5ee").poly([(176, 88), (170, 14), (118, 46)], "#f8f5ee").poly([(48, 68), (52, 34), (78, 50)], "#e8506a").poly([(162, 68), (158, 34), (132, 50)], "#e8506a")
for s in (-1, 1):
    c.arc(105 + s * 34, 112, 17, 190, 350, INK, 7)
    for k in (-1, 0, 1):
        c.line([(105 + s * 50, 136 + k * 6), (105 + s * 84, 134 + k * 13)], INK, 3)
c.poly([(96, 128), (114, 128), (105, 138)], "#e8506a").arc(94, 138, 11, 0, 180, INK, 5).arc(116, 138, 11, 0, 180, INK, 5).circ(105, 62, 13, GOLD)
c.done("cat", sticker=4)
c = C(230, 330, "#2b1036", 3)
c.circ(115, 128, 86, "#ff8a1f").circ(115, 128, 66, "#ffd24a")
for i in range(9):
    c.line([(52 + i * 16, 96 + 10 * math.sin(i)), (56 + i * 15, 130), (50 + i * 16, 164 + 8 * math.cos(i))], "#ff8a1f", 5)
c.line([(20, 40), (150, 150)], "#c62a2a", 8).line([(44, 30), (162, 142)], "#c62a2a", 8)
c.text(115, 246, "EAT", "mono", 40, WHITE).text(115, 290, "SOMETHING", "mono", 34, PINK, fit=206)
c.done("poster_eat", scuff=0.7)
c = C(110, 110)
c.circ(55, 55, 50, "#ffe08a").circ(55, 55, 50, None, "#c62a2a", 6).text(55, 46, "RIPE", "bar", 32, "#c62a2a").text(55, 74, "-ISH", "bar", 24, INK)
c.done("fruit")

# =============================================================== Cellophane Harbour
c = C(130, 150)
c.circ(65, 22, 14, None, WHITE, 7).line([(65, 36), (65, 130)], WHITE, 9).line([(36, 56), (94, 56)], WHITE, 8).arc(65, 84, 48, 15, 165, WHITE, 9)
c.poly([(10, 98), (30, 82), (28, 110)], WHITE).poly([(120, 98), (100, 82), (102, 110)], WHITE)
c.done("anchor", worn=0.4)
c = C(220, 290, "#eaf6fb", 0)
c.rect(0, 200, 220, 290, "#2f7bff").text(110, 62, "WHOLE", "show", 48, "#1f5fbf").text(110, 112, "MOON MILK", "show", 40, "#1f5fbf", fit=200).moon(110, 190, 44).text(110, 264, "best before dawn", "hand", 25, WHITE)
c.done("milk", scuff=0.4)
c = C(330, 60)
c.text(165, 31, "S.S. CARTON", "bun", 46, WHITE, fit=316)
c.done("ship_name", worn=0.4)
c = C(230, 330, "#0f4c63", 3)
for k in range(6):
    c.line([(i * 6, 170 + k * 22 + math.sin(i * 0.45 + k) * 7) for i in range(40)], ("#24d3ee", "#eaf6fb")[k % 2], 6)
c.poly([(70, 130), (160, 130), (144, 162), (86, 162)], "#f3e6cc").poly([(112, 60), (112, 124), (156, 124)], "#ff7a59").line([(110, 54), (110, 130)], "#f3e6cc", 4)
c.text(115, 32, "FERRY 7", "mono", 34, WHITE, fit=206).text(115, 306, "sinks slightly", "hand", 27, WHITE)
c.done("poster_ferry", scuff=0.8)
c = C(220, 300, "#f3e6cc", 0)
c.text(110, 34, "TIDE TABLE", "bar", 40, "#0f4c63", fit=196)
for i, (a_, b_) in enumerate((("HIGH", "20:15"), ("LOW", "02:40"), ("SIDEWAYS", "04:04"), ("HIGH", "08:55"), ("FOLDED", "11:30"))):
    c.text(16, 84 + i * 42, a_, "type", 25, INK, "lm").text(204, 84 + i * 42, b_, "type", 25, RED if b_ == "04:04" else INK, "rm")
c.done("tides", scuff=0.6)
c = C(190, 80)
c.line([(30, 40), (150, 40)], WHITE, 6)
for i in range(5):
    k = 26 - i * 4
    c.line([(60 + i * 20, 40 - k), (54 + i * 20, 40), (60 + i * 20, 40 + k)], WHITE, 5)
c.poly([(150, 40), (184, 14), (176, 40), (184, 66)], WHITE).circ(28, 40, 22, WHITE).circ(22, 34, 5, (0, 0, 0, 0))
c.done("fishbone", worn=0.4)

# =============================================================== The Clockworks
c = C(250, 250)
c.circ(125, 125, 122, "#f7ecd0").circ(125, 125, 122, None, INK, 7).circ(125, 125, 108, None, INK, 2)
for i, n in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
    a = math.radians(i * 30 - 90)
    c.text(125 + math.cos(a) * 86, 125 + math.sin(a) * 86, n, "type", 29, INK)
for i in range(60):
    a = math.radians(i * 6)
    c.line([(125 + math.cos(a) * 103, 125 + math.sin(a) * 103), (125 + math.cos(a) * 108, 125 + math.sin(a) * 108)], INK, 3 if i % 5 == 0 else 1.2)
c.done("clock", scuff=0.4)
c = C(180, 180)
c.circ(90, 90, 88, "#f7f3e2").circ(90, 90, 88, None, "#7b5a2a", 8).arc(90, 90, 62, 135, 300, INK, 4).arc(90, 90, 62, 300, 405, RED, 9)
for i in range(10):
    a = math.radians(135 + i * 30)
    c.line([(90 + math.cos(a) * 54, 90 + math.sin(a) * 54), (90 + math.cos(a) * 66, 90 + math.sin(a) * 66)], INK, 4)
c.text(90, 128, "PUFF", "bar", 25, INK)
c.done("gauge")
c = C(270, 130, "#f3b21d", 4)
c.rect(8, 8, 262, 122, None, INK, 5).text(135, 44, "MIND THE", "bar", 38, INK).text(135, 86, "GEARS", "mono", 44, INK, fit=230)
c.done("mind_gears", scuff=0.9)
c = C(260, 190, "#c9382a", 3)
c.rect(8, 8, 252, 182, None, "#ffe08a", 4).text(130, 40, "NORTH STAR", "bar", 36, "#ffe08a", space=2).star(130, 98, 40, "#ffe08a", 8, 0.5).text(130, 158, "SAFETY MATCHES-ISH", "bar", 24, WHITE, fit=226)
c.done("matchbox", scuff=0.8)
c = C(330, 150, "#ecd9ae", 6)
r = random.Random(77)
for i in range(30):
    for j in range(7):
        if r.random() < 0.42:
            c.rect(14 + i * 10.2, 30 + j * 16, 19 + i * 10.2, 41 + j * 16, INK)
        else:
            c.text(16.5 + i * 10.2, 36 + j * 16, str(j), "bar", 9, "#a08a58")
c.text(14, 14, "DO NOT FOLD (sorry)", "type", 17, INK, "lm")
c.done("punchcard", scuff=0.4)
c = C(230, 330, "#0f3b33", 3)
c.text(115, 44, "YOUR SHIFT", "bar", 42, "#f3b21d", fit=206)
c.circ(115, 160, 82, "#f3b21d").circ(115, 160, 60, "#0f3b33")
for i in range(10):
    a = math.radians(i * 36)
    c.line([(115 + math.cos(a) * 78, 160 + math.sin(a) * 78), (115 + math.cos(a) * 96, 160 + math.sin(a) * 96)], "#f3b21d", 20, False)
c.line([(115, 160), (115, 112)], WHITE, 7).line([(115, 160), (150, 176)], WHITE, 7)
c.text(115, 286, "ENDS EVENTUALLY", "bar", 32, WHITE, fit=206).text(115, 314, "- the Foreman", "hand", 22, "#f3b21d")
c.done("poster_shift", scuff=0.9)
c = C(60, 60)
c.circ(30, 30, 29, "#f4eeda").circ(30, 30, 29, None, "#222", 4).text(30, 31, "M", "type", 32, INK)
c.done("key_m")

# =============================================================== Skyhook
c = C(190, 190)
c.circ(95, 95, 93, "#ffb01f").circ(95, 95, 86, "#141a4a").moon(128, 64, 26, face=False).plane(86, 110, 46, WHITE, -28)
c.arc(95, 95, 70, 120, 250, CYAN, 4).text(95, 166, "SKYHOOK", "bar", 24, WHITE)
c.done("patch", scuff=0.2)
c = C(560, 90)
c.text(280, 46, "SKYHOOK", "sten", 96, WHITE, fit=540, space=6)
c.done("skyhook", worn=0.45)
c = C(170, 170, "#191922", 6)
c.circ(24, 24, 8, "#3a3a4a").text(85, 72, "MOON-555", "bar", 36, "#d9dbe6", fit=140).text(85, 106, "0404 42", "bar", 26, "#8b8da0")
c.done("chip")
c = C(250, 250, "#0f1440", 125)
r = random.Random(5)
pts = [(r.uniform(40, 210), r.uniform(40, 210)) for _ in range(16)]
for a_, b_ in zip(pts, pts[1:6]):
    c.line([a_, b_], "#6f7bff", 2)
for p in pts:
    c.star(p[0], p[1], r.uniform(4, 9), "#fff3c9", 4, 0.35)
c.circ(125, 125, 122, None, GOLD, 5).circ(125, 125, 84, None, "#6f7bff", 1.5)
c.done("star_chart")
c = C(220, 290, "#fdfdf6", 3)
c.text(110, 30, "CHECKLIST", "mono", 28, INK, fit=190)
for i, t in enumerate(("fold", "aim", "breathe", "throw", "believe", "land (opt.)")):
    y = 72 + i * 36
    c.rect(18, y - 11, 40, y + 11, None, INK, 3).text(54, y, t, "hand", 29, INK, "lm")
    if i < 4:
        c.line([(20, y), (28, y + 8), (44, y - 14)], RED, 4)
c.done("checklist", scuff=0.4)
c = C(230, 330, "#0e1236", 3)
c.moon(115, 76, 50)
c.line([(115, 126), (115, 236)], GOLD, 4)
for i in range(7):
    c.circ(115, 138 + i * 15, 5, None, GOLD, 3)
c.poly([(84, 236), (146, 236), (156, 262), (74, 262)], "#c2935a").text(115, 290, "PULL FOR MOON", "bar", 34, WHITE, fit=206).text(115, 316, "gently!!", "hand", 24, "#ffd75e")
c.done("poster_pull", scuff=0.5)
c = C(300, 70)
c.text(150, 36, "^ ^ v v < > < >", "mono", 32, WHITE, fit=280)
c.done("arrows_code", worn=0.7)

# =============================================================== pack
items = sorted(ALL, key=lambda t: (-t[1].shape[0], t[0]))
sheet = np.zeros((SIZE, SIZE, 4), np.float32)
x = y = PAD
row = 0
where = {}
for name, a in items:
    h, w = a.shape[:2]
    if x + w + PAD > SIZE:   # next shelf
        x = PAD
        y += row + PAD * 2
        row = 0
    assert y + h + PAD <= SIZE, "decal sheet is full at " + name
    sheet[y:y + h, x:x + w] = a
    where[name] = [round(x / SIZE, 6), round(1 - (y + h) / SIZE, 6), round((x + w) / SIZE, 6), round(1 - y / SIZE, 6), round(w / h, 4)]
    x += w + PAD * 2
    row = max(row, h)
print(len(items), "decals, rows used", round((y + row) / SIZE, 3))
# bleed colour outwards under the transparent parts, so mipmaps stay clean
a = sheet[..., 3]
rgb = sheet[..., :3]
fill = rgb * a[..., None]
w = a.copy()
for r in (2, 6, 18):
    f = np.stack([gaussian_filter(rgb[..., i] * a, r) for i in range(3)], 2)
    g = gaussian_filter(a, r)
    miss = w < 0.02
    fill[miss] = (f / np.maximum(g[..., None], 1e-4))[miss] * np.minimum(1, g[miss] * 1e4)[:, None]
    w = np.where(miss, np.minimum(1, g * 1e4), w)
rgb = np.where(a[..., None] > 0.02, rgb, np.clip(fill, 0, 1))
out = Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).astype(np.uint8), "RGBA")
p = os.path.join(HERE, "..", "game", "assets", "tex", "decals.webp")
lifted = np.asarray(out).copy()
lifted[..., 3] = (255 * 0.06 + 0.94 * lifted[..., 3].astype(float) + 0.5).astype(np.uint8)
Image.fromarray(lifted, "RGBA").save(p, quality=88, method=6, exact=True)
json.dump(where, open(os.path.join(HERE, "..", "art", "decals.json"), "w"), indent=0, sort_keys=True)
print(os.path.getsize(p) // 1024, "KB")
if len(sys.argv) > 1:
    bg = Image.new("RGBA", out.size, "#a97b46")
    bg.alpha_composite(out)
    bg.convert("RGB").resize((1700, 1700), Image.LANCZOS).save(sys.argv[1])
