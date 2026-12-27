"""Prints of the hands and the weapons: brands, scratches, gold lines on enamel, labels, gift paper. Nothing in the game is looked at from nearer: 200 pixels
for every 10 cm."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from printing import *

BURN, GILT, GILT_DARK, PRIMER, BARE, VIOLET_INK = "#3d1e0c", "#f0c65a", "#a8752a", "#7a2a22", "#aab0bd", "#3a2a86"


# --- a few more pens ----------------------------------------------------------------------------------------------------------------------
def brush(c, pts, w0, w1, fill, bulge=0.0):
    """A stroke that gets thinner or thicker along its way."""
    n = len(pts)
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = run[-1] or 1.0
    steps = max(8, int(total * 1.2))
    k = 0
    for i in range(steps + 1):
        d = total * i / steps
        while k < n - 2 and run[k + 1] < d:
            k += 1
        t = (d - run[k]) / max(run[k + 1] - run[k], 1e-6)
        u = i / steps
        r = (w0 + (w1 - w0) * u + bulge * math.sin(math.pi * u)) / 2
        c.circ(pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t, max(r, 0.3), fill)
    return c


def lying(c):
    """Turned on its side, so that it fits better on the sheet: what was up is on the left. Stick it on with right = down and up = right."""
    c.im = c.im.transpose(Image.ROTATE_90)
    c.d = ImageDraw.Draw(c.im)
    return c


def melted(c, r):
    """Corners run together, like ink."""
    a = np.asarray(c.im.filter(ImageFilter.GaussianBlur(r * SS))).astype(np.float32)
    al = np.clip((a[..., 3] - 118) * 9, 0, 255)
    solid = np.asarray(c.im).astype(np.float32)
    k = np.asarray(c.im.split()[3].filter(ImageFilter.GaussianBlur(r * SS))).astype(np.float32)[..., None] / 255
    pre = Image.fromarray((solid[..., :3] * (solid[..., 3:] / 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * SS))
    rgb = np.asarray(pre).astype(np.float32) / np.maximum(k, 0.02)
    c.im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), "RGBA")
    c.d = ImageDraw.Draw(c.im)
    return c


def snail(x, y, r, a0, turns, way=1, n=40, end=0.12):
    """The line of a scroll: it comes in from outside and rolls itself up."""
    return [(x + math.cos(math.radians(a0) + way * math.tau * turns * i / n) * r * (1 - (1 - end) * (i / n) ** 0.8), y + math.sin(math.radians(a0) + way * math.tau * turns * i / n) * r * (1 - (1 - end) * (i / n) ** 0.8)) for i in range(n + 1)]


def scrolls(c, x, y, s, sx=1, sy=1, fill=GILT):
    """The ornament old sewing machines have in their corners. (x, y) is the corner, it grows inwards."""
    f = lambda pts: [(x + sx * p[0] * s, y + sy * p[1] * s) for p in pts]
    brush(c, f([(0, 0.0)] + [(0.10 + 0.55 * t, 0.10 * math.sin(t * 3)) for t in np.linspace(0, 1, 8)]), 2.2, 4.2, fill)
    brush(c, f([(0.02 + 0.10 * math.sin(t * 3), 0.10 + 0.55 * t) for t in np.linspace(0, 1, 8)]), 4.2, 2.2, fill)
    brush(c, f(snail(0.36, 0.30, 0.20, -90, 1.35)), 5.0, 1.6, fill)
    brush(c, f(snail(0.70, 0.20, 0.13, -110, 1.2)), 4.0, 1.4, fill)
    brush(c, f(snail(0.18, 0.66, 0.13, -60, 1.2, -1)), 4.0, 1.4, fill)
    for px, py, a, l in ((0.56, 0.42, 35, 0.20), (0.42, 0.58, 58, 0.20), (0.90, 0.10, 0, 0.18), (0.08, 0.92, 90, 0.18), (0.60, 0.60, 46, 0.15)):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        brush(c, f([(px, py), (px + d[0] * l, py + d[1] * l)]), 1.0, 1.0, fill, 7.0 * s / 110)
    return c


def halo(c, r, col, k=0.6):
    """Something soft round everything drawn so far, below it: a burnt edge, a shadow, a stain."""
    a = c.im.split()[3].filter(ImageFilter.GaussianBlur(r * 3))
    under = Image.new("RGBA", c.im.size, col)
    under.putalpha(a.point(lambda v: int(min(255, v * k * 1.6))))
    under.alpha_composite(c.im)
    c.im.paste(under)
    c.d = ImageDraw.Draw(c.im)
    return c


def ragged(x, y, rx, ry, seed, n=26, rough=0.28):
    r = random.Random(seed)
    ph = [r.uniform(0, math.tau) for _ in range(3)]
    return [(x + math.cos(math.tau * i / n) * rx * (1 + rough * (0.5 * math.sin(2 * math.tau * i / n + ph[0]) + 0.35 * math.sin(5 * math.tau * i / n + ph[1])) + rough * r.uniform(-0.45, 0.45)),
             y + math.sin(math.tau * i / n) * ry * (1 + rough * (0.5 * math.sin(3 * math.tau * i / n + ph[2]) + 0.35 * math.sin(5 * math.tau * i / n + ph[0])) + rough * r.uniform(-0.45, 0.45))) for i in range(n)]


def smooth_(pts, times=2):
    for _ in range(times):
        pts = [q for a, b in zip(pts, pts[1:] + pts[:1]) for q in ((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))]
    return pts


def ring_text(c, x, y, r, s, f, size, fill, mid=-90, space=1.0, inward=False):
    """Letters round a circle, their middle at the angle mid."""
    w = [c.d.textlength(q, font=font(f, size)) / SS * space for q in s]
    a = math.radians(mid) - (1 if not inward else -1) * sum(w) / 2 / r
    for q, l in zip(s, w):
        k = (1 if not inward else -1)
        a += k * l / 2 / r
        c.text(x + math.cos(a) * r, y + math.sin(a) * r, q, f, size, fill, turn=-math.degrees(a) - 90 if not inward else -math.degrees(a) + 90)
        a += k * l / 2 / r
    return c


def engraved(c, fn, light="#fff2c4", dark="#4a2f0c", d=1.3):
    """Cut into metal: a bright edge below, a dark one above."""
    e = C(c.w, c.h)
    fn(e, light)
    c.im.alpha_composite(e.im, (0, int(d * SS)))
    e = C(c.w, c.h)
    fn(e, dark)
    c.im.alpha_composite(e.im)
    c.d = ImageDraw.Draw(c.im)
    return c


# =============================================================== the hands
@draw("brand", 300, 300)
def _(c):
    c.circ(150, 150, 138, None, BURN, 9).circ(150, 150, 86, None, BURN, 5)
    ring_text(c, 150, 150, 111, "BOXTOWN", "sten", 44, BURN, -90, 1.12)
    ring_text(c, 150, 150, 112, "NIGHT POST", "sten", 34, BURN, 90, 1.10, True)
    for x in (38, 262):
        c.circ(x, 150, 7, BURN)
    # a letter, and the Moon coming up behind it
    c.circ(150, 126, 33, BURN).circ(139, 119, 6, (0, 0, 0, 0)).circ(161, 113, 4, (0, 0, 0, 0)).circ(157, 129, 4, (0, 0, 0, 0))
    c.rr(98, 128, 202, 200, 8, (0, 0, 0, 0)).rr(103, 133, 197, 197, 6, BURN)
    c.line([(107, 139), (150, 171), (193, 139)], (0, 0, 0, 0), 5).line([(107, 192), (133, 163)], (0, 0, 0, 0), 4).line([(193, 192), (167, 163)], (0, 0, 0, 0), 4)
    halo(c, 5, "#6b3512", 0.75)


@draw("ink_blot", 280, 240)
def _(c):
    c.poly(ragged(132, 118, 88, 66, 5, 34, 0.34), VIOLET_INK)
    r = random.Random(3)
    for i in range(16):
        a, d = r.uniform(0, math.tau), r.uniform(84, 118)
        c.circ(134 + math.cos(a) * d, 118 + math.sin(a) * d * 0.8, r.uniform(1.5, 7), VIOLET_INK)
    brush(c, [(190, 96), (236, 70), (262, 52)], 26, 3, VIOLET_INK)
    melted(c, 3.0)
    c.poly(smooth_(ragged(120, 112, 58, 40, 9, 22, 0.3)), "#241a5e")
    halo(c, 4, "#5a48b8", 0.5)


@draw("crack", 460, 80)
def _(c):
    r = random.Random(12)
    pts = [(6 + i * 15, 40 + r.uniform(-4, 4) + 9 * math.sin(i * 0.33)) for i in range(31)]
    brush(c, [(x, y + 3) for x, y in pts], 2, 2, "#f6d49a", 4)
    brush(c, pts, 1.2, 1.2, "#1c0d06", 7)
    brush(c, [pts[11], (pts[11][0] + 34, pts[11][1] - 15), (pts[11][0] + 76, pts[11][1] - 20)], 4, 0.8, "#1c0d06")
    brush(c, [pts[19], (pts[19][0] + 30, pts[19][1] + 14), (pts[19][0] + 58, pts[19][1] + 17)], 3.5, 0.8, "#1c0d06")


def nicks(c, seed, n, lo, hi, light, dark, tilt=12, spread=20, fat=2.6):
    r = random.Random(seed)
    for i in range(n):
        x, y, l = r.uniform(12, c.w - 12), r.uniform(10, c.h - 10), r.uniform(lo, hi)
        a = math.radians(tilt + r.gauss(0, spread))
        q = [(x - math.cos(a) * l / 2, y - math.sin(a) * l / 2), (x + r.uniform(-2, 2), y + r.uniform(-2, 2)), (x + math.cos(a) * l / 2, y + math.sin(a) * l / 2)]
        w = r.uniform(0.3 * fat, fat)
        brush(c, [(px + 0.8, py + 1.3) for px, py in q], 0.6, 0.6, light, w)
        brush(c, q, 0.5, 0.5, dark, w)
    return c


@draw("nicks", 300, 240)
def _(c):
    nicks(c, 8, 17, 16, 70, "#ffe2b0", "#5b3014", 10, 26)
    c.poly(ragged(212, 62, 15, 9, 4, 14), "#6b3a18").poly(ragged(214, 65, 11, 6, 5, 14), "#ffdca4")


@draw("plaster", 560, 150)
def _(c):
    c.rr(0, 18, 560, 132, 0, "#f3d9b4")
    for i in range(-1, 42):                                  # a plaster in airmail colours: the post has its own
        x = i * 27
        for y0, y1, q in ((18, 32, 1), (118, 132, 1)):
            c.poly([(x, y1), (x + 13, y1), (x + 13 + 12, y0), (x + 12, y0)], ("#d9322b", "#2f62b8")[i % 2])
    for i in range(38):
        for j in range(4):
            if not 214 < 8 + i * 15 + (j % 2) * 7 < 350:
                c.circ(8 + i * 15 + (j % 2) * 7, 46 + j * 19, 2.6, "#c69f72")
    c.rr(214, 34, 350, 116, 10, "#fbf0dc", "#d8b88a", 3)
    c.text(282, 76, "ouch", "hand", 52, "#b8433a")


@draw("tag_r", 340, 170, "#f4ead2", 6, scuff=0.35)
def _(c):
    c.rr(9, 9, 331, 161, 4, None, "#d9322b", 4)
    c.text(170, 62, "RIGHT", "sten", 78, "#d9322b", fit=270).text(170, 126, "NIGHT POST, SIZE 9", "bar", 28, INK, fit=280)


@draw("tag_l", 340, 170, "#f4ead2", 6, scuff=0.35)
def _(c):
    c.rr(9, 9, 331, 161, 4, None, "#2f62b8", 4)
    c.text(170, 58, "THE OTHER", "sten", 62, "#2f62b8", fit=290).text(170, 116, "ONE", "sten", 62, "#2f62b8")


@draw("horn_button", 130, 130)
def _(c):
    def cut_(e, col):
        e.arc(58, 60, 26, 0, 360, col, 7).line([(58, 34), (18, 30)], col, 6).poly([(72, 80), (112, 62), (112, 98), (75, 90)], col).circ(17, 30, 6, col)
    engraved(c, cut_, "#fff4cf", "#5d3b0c", 1.2)


@draw("horn_steel", 130, 130)
def _(c):
    def cut_(e, col):
        e.arc(58, 60, 26, 0, 360, col, 7).line([(58, 34), (18, 30)], col, 6).poly([(72, 80), (112, 62), (112, 98), (75, 90)], col).circ(17, 30, 6, col)
    engraved(c, cut_, "#ffffff", "#3c4150", 1.2)


# =============================================================== Old Faithful
@draw("maker", 290, 730)
def _(c):
    def cut_(e, col):
        e.rr(12, 12, 278, 718, 20, None, col, 4).rr(22, 22, 268, 708, 13, None, col, 1.6)
        e.text(145, 92, "THE GENUINE", "bar", 38, col, fit=200)
        e.line([(60, 124), (230, 124)], col, 2.4)
        e.text(145, 196, "Old", "show", 128, col, fit=180)
        e.text(145, 306, "Faithful", "show", 96, col, fit=238)
        e.line([(40, 372), (104, 372)], col, 2.4).line([(186, 372), (250, 372)], col, 2.4).star(145, 372, 17, col)
        e.text(145, 426, "NEVER JAMMED", "bar", 42, col, fit=228).text(145, 470, "MORE THAN TWICE", "bar", 42, col, fit=228)
        e.text(145, 560, "No. 7", "sten", 88, col, fit=190)
        e.text(145, 646, "EST. TUESDAY", "bar", 44, col, fit=220)
    lying(engraved(c, cut_))


@draw("deco_top", 300, 780)
def _(c):
    """Gold lines round the plate, thicker and thinner, worn where a sleeve has rubbed over them for years."""
    for d, w in ((14, 5.0), (25, 1.8)):
        c.rr(d, d, 300 - d, 780 - d, 44 - d * 0.6, None, GILT, w)
    for sx, x in ((1, 32), (-1, 268)):
        scrolls(c, x, 34, 100, sx, 1)
        scrolls(c, x, 746, 100, sx, -1)
    c.star(150, 78, 15, GILT).star(150, 702, 15, GILT)
    lying(halo(c, 1.2, GILT_DARK, 0.55))


@draw("faithful", 960, 210)
def _(c):
    c.text(484, 108, "Old Faithful", "show", 150, "#5c120d", fit=690).text(480, 102, "Old Faithful", "show", 150, "#f7e9c8", fit=690)
    for s in (-1, 1):
        x = 480 + s * 372
        brush(c, [(x, 104), (x + s * 40, 104), (x + s * 92, 104)], 5, 1.4, GILT)
        brush(c, snail(x + s * 26, 76, 24, 90, 1.3, s), 5, 1.6, GILT)
        brush(c, snail(x + s * 26, 132, 24, -90, 1.3, -s), 5, 1.6, GILT)
        c.star(x + s * 104, 104, 9, GILT)


def chip(c, x, y, rx, ry, seed):
    """Enamel knocked off: a pale rim, the brown primer, then bare steel."""
    out, steel = ragged(0, 0, rx, ry, seed, 22, 0.42), ragged(0, 0, rx * 0.70, ry * 0.66, seed + 1, 18, 0.40)
    for pts, k, dx, dy, col in ((out, 1.0, 0, 0, "#ffb6a0"), (out, 0.93, 0.8, 1.2, PRIMER), (steel, 1.0, 1.0, 1.6, "#5d6270"), (steel, 0.80, 1.6, 2.6, BARE)):
        c.poly(smooth_([(x + dx + px * k, y + dy + py * k) for px, py in pts], 1), col)
    return c


@draw("chip_a", 230, 130)
def _(c):
    chip(c, 92, 66, 62, 32, 3)
    chip(c, 178, 50, 20, 13, 8)
    chip(c, 190, 92, 9, 7, 12)
    chip(c, 28, 100, 8, 6, 13)


@draw("chip_b", 170, 150)
def _(c):
    chip(c, 74, 80, 40, 46, 21)
    chip(c, 130, 42, 17, 13, 25)
    chip(c, 138, 98, 8, 9, 27)


@draw("chip_c", 200, 90)
def _(c):
    chip(c, 60, 48, 36, 18, 31)
    chip(c, 124, 40, 22, 12, 35)
    chip(c, 168, 52, 12, 8, 38)


@draw("scratch_a", 420, 150)
def _(c):
    nicks(c, 21, 11, 40, 150, "#f07a62", "#a82a1e", 6, 7, 1.7)
    nicks(c, 24, 5, 20, 60, "#f49a86", "#a82a1e", -30, 12, 1.5)


@draw("scratch_b", 260, 200)
def _(c):
    nicks(c, 33, 9, 20, 80, "#f07a62", "#a82a1e", 72, 16, 1.6)


@draw("open", 170, 170)
def _(c):
    c.circ(85, 85, 82, None, "#c9b48a", 3)
    c.text(85, 66, "OPEN", "bar", 62, INK, fit=122).text(85, 118, "WIDE", "bar", 44, INK, fit=84)


@draw("anvil", 300, 260)
def _(c):
    for y in (92, 176):
        for x in (92, 208):
            s = 1 if x < 150 else -1
            for d, col in ((4, "#ffffff"), (0, "#3b3f4c")):
                pts = [(x - s * 36 + s * 72 * t, y + d - 20 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 9)]
                brush(c, pts, 12, 12, col, 14)
    c.text(150, 226, "FINGERS ELSEWHERE", "bar", 27, "#4a4f5e", fit=230)


@draw("oops", 440, 180)
def _(c):
    c.text(214, 76, "OOPS", "bun", 128, "#fff4e6", fit=350)
    c.text(214, 150, "ERASES NEARLY EVERYTHING", "bar", 34, "#fff4e6", fit=360)
    a = np.asarray(c.im).copy()
    r = np.random.default_rng(4)
    from scipy.ndimage import gaussian_filter
    n = gaussian_filter(r.normal(size=a.shape[:2]), 5)
    n = n / n.std()
    a[..., 3] = (a[..., 3] * np.clip(1.5 - np.maximum(n, 0) * 0.9, 0.0, 1)).astype(np.uint8)
    c.im.paste(Image.fromarray(a, "RGBA"))


@draw("flag", 90, 110)
def _(c):
    c.poly([(16, 12), (74, 55), (16, 98)], INK)


@draw("flag_top", 170, 110)
def _(c):
    c.poly([(85, 12), (152, 92), (18, 92)], INK)


def tin_face(c):
    c.circ(165, 165, 160, "#f3dc9b")
    for x, y, r in ((74, 92, 30), (246, 72, 20), (262, 226, 28), (110, 262, 22), (60, 200, 14), (196, 34, 11), (214, 280, 12)):
        c.circ(x, y, r, "#d8b76b").circ(x + 2.5, y + 3, r - 3, "#ecd08a")
    return c


@draw("tin_moon", 330, 330, scuff=0.5)
def _(c):
    tin_face(c)
    for s in (-1, 1):
        c.arc(165 + s * 52, 148, 27, 15, 165, INK, 8)
        for a in (35, 90, 145):
            c.line([(165 + s * 52 + math.cos(math.radians(a)) * 28, 148 + math.sin(math.radians(a)) * 28), (165 + s * 52 + math.cos(math.radians(a)) * 40, 148 + math.sin(math.radians(a)) * 40)], INK, 5)
        c.circ(165 + s * 92, 202, 21, "#e88a76")
    c.arc(165, 196, 40, 25, 155, INK, 8)


@draw("tin_moon_back", 330, 330, scuff=0.5)
def _(c):
    c.circ(165, 165, 160, "#b9bfca").circ(165, 165, 146, None, "#7d8494", 4)
    c.text(165, 88, "IF FOUND", "bar", 48, INK).text(165, 142, "please", "hand", 46, INK).text(165, 196, "LOOK UP", "sten", 66, INK, fit=250).text(165, 250, "it is still there", "hand", 34, INK)


@draw("all_gone", 640, 97)
def _(c):
    c.text(320, 49, "THAT WAS ALL. SORRY.", "sten", 66, "#7a4a1e", fit=600)


@draw("refills", 620, 200)
def _(c):
    c.rect(0, 0, 620, 200, "#c8372b").rect(0, 26, 620, 174, "#f6e8c9").rect(0, 32, 620, 36, "#c8372b").rect(0, 164, 620, 168, "#c8372b")
    c.text(228, 104, "Bites", "show", 118, "#c8372b", fit=250)
    c.text(478, 76, "REFILLS FOR", "bar", 36, INK, fit=230).text(478, 122, "OLD FAITHFUL", "bar", 48, INK, fit=236)
    c.line([(48, 82), (48, 138), (62, 146)], "#6d7484", 9).line([(48, 82), (92, 82), (92, 138), (78, 146)], "#6d7484", 9)


@draw("refills_end", 260, 170)
def _(c):
    c.rect(0, 0, 260, 170, "#c8372b").rr(14, 14, 246, 156, 8, "#f6e8c9")
    c.text(130, 66, "5000", "sten", 82, INK, fit=200).text(130, 124, "(about 40)", "hand", 40, "#c8372b")


@draw("refills_lid", 330, 560)
def _(c):
    c.rect(0, 0, 330, 560, "#c8372b").rr(18, 18, 312, 542, 10, None, "#f6e8c9", 4)
    c.circ(165, 170, 112, "#f6e8c9").text(165, 160, "Bites", "show", 84, "#c8372b", fit=196).text(165, 214, "since Tuesday", "hand", 34, INK)
    c.text(165, 338, "STAPLES", "sten", 74, "#f6e8c9", fit=262).text(165, 398, "SHARP AT BOTH ENDS", "bar", 34, "#f6e8c9", fit=250)
    c.text(165, 470, "Do not feed", "hand", 40, "#ffd98a").text(165, 508, "after midnight", "hand", 40, "#ffd98a")
    lying(c)


# =============================================================== The Anniversary
take("fragile")


@draw("gift", 420, 560)
def _(c):
    """Gift paper: moons, stars and paper hats. Its left and right side meet."""
    def put(fn, x, y):
        for dx in (-420, 0, 420):
            fn(x + dx, y)

    def hat(x, y, col, t):
        q = lambda px, py: (x + px * math.cos(t) - py * math.sin(t), y + px * math.sin(t) + py * math.cos(t))
        c.poly([q(0, -42), q(28, 30), q(-28, 30)], col)
        for k in (-0.30, 0.18, 0.62):
            c.line([q(-6 - 16 * (k + 0.4), k * 36 + 2), q(6 + 16 * (k + 0.4), k * 36 - 7)], "#fbeed2", 5)
        c.circ(*q(0, -44), 9, "#fbeed2")

    def moon(x, y, r, col, t):
        pts = [(x + math.cos(math.radians(a) + t) * r, y + math.sin(math.radians(a) + t) * r) for a in range(50, 311, 13)]
        pts += [(x + math.cos(t) * r * 0.42 + math.cos(math.radians(a) + t) * r * 0.80, y + math.sin(t) * r * 0.42 + math.sin(math.radians(a) + t) * r * 0.80) for a in range(296, 63, -13)]
        c.poly(pts, col)
    for x, y, t in ((70, 80, -0.3), (290, 220, 0.4), (90, 372, 0.25), (300, 500, -0.35)):
        put(lambda a, b: hat(a, b, "#ff6a94", t), x, y)
    for x, y, t in ((214, 76, 0.5), (76, 226, 2.4), (246, 366, -0.6), (80, 512, 1.9)):
        put(lambda a, b: moon(a, b, 38, "#ffd257", t), x, y)
    r = random.Random(6)
    for x, y in ((140, 150), (352, 62), (180, 256), (380, 330), (170, 452), (12, 300), (380, 440), (20, 150), (200, 540), (390, 150)):
        put(lambda a, b: c.star(a, b, 14, "#fbeed2", a0=r.uniform(0, 90)), x, y)
    for x, y in ((350, 130), (150, 30), (30, 440), (226, 160), (150, 318), (330, 400), (400, 250), (240, 470), (20, 20), (330, 290)):
        put(lambda a, b: c.circ(a, b, 6, "#0f6f78"), x, y)
    lying(c)


@draw("tape_bit", 230, 110)
def _(c):
    pts = [(12, 10)] + [(218 + (8 if i % 2 else 0), 10 + i * 9) for i in range(11)] + [(12 - (8 if i % 2 else 0), 100 - i * 9) for i in range(11)]
    c.poly(pts, (250, 240, 205, 150))
    for x in (40, 95, 150, 190):
        c.line([(x, 14), (x + 7, 96)], (255, 255, 255, 120), 4)


@draw("dots_a", 380, 380)
def _(c):
    for i in range(-3, 12):                                  # a barber's stripe
        x = i * 63.333
        c.poly([(x, 380), (x + 17, 380), (x + 17 + 190, 0), (x + 190, 0)], "#ffd257" if i % 2 else "#fbeed2")
    for y in (176, 204):
        c.rect(0, y - 4, 380, y + 4, "#e5407c")
    c.rect(0, 116, 380, 266, "#fbeed2").rect(0, 124, 380, 128, "#e5407c").rect(0, 254, 380, 258, "#e5407c")
    c.text(190, 184, "HURRAH", "show", 88, "#e5407c", fit=330).text(190, 234, "ONE USE. NO REFUNDS.", "bar", 27, INK, fit=300)


@draw("dots_b", 380, 380)
def _(c):
    for j in range(7):
        for i in range(-1, 8):
            c.circ(i * 54.286 + (27 if j % 2 else 0), 27 + j * 54, 13, "#fbeed2" if (i + j) % 3 else "#ffd257")
    c.rect(0, 116, 380, 266, "#fbeed2").rect(0, 124, 380, 128, "#2d62c4").rect(0, 254, 380, 258, "#2d62c4")
    c.text(190, 184, "HOORAY", "show", 88, "#2d62c4", fit=330).text(190, 234, "BEST BEFORE THE PARTY", "bar", 27, INK, fit=300)


for _n, _a in (("fan_a", "#e5407c"), ("fan_b", "#2d62c4")):
    @draw(_n, 360, 130)
    def _(c, a=_a):
        """Stripes that run together at the eye: laid round a flat cone, twice."""
        for i in range(5):
            c.rect(i * 72, 0, i * 72 + 36, 130, a)
        c.rect(0, 112, 360, 130, GILT)


for _n, _a, _b, _t in (("lid_a", "#e5407c", "#ffd257", ("THIS END", "TOWARDS", "GUESTS")), ("lid_b", "#2d62c4", "#ff7fa8", ("PLEASE", "STAND", "BACK"))):
    @draw(_n, 280, 280)
    def _(c, a=_a, b=_b, t=_t):
        for i in range(12):
            g = [math.radians(30 * i + q) for q in (0, 15)]
            c.poly([(140, 140)] + [(140 + math.cos(q) * 136, 140 + math.sin(q) * 136) for q in g], a)
        c.circ(140, 140, 88, "#fbeed2", b, 7)
        for i, w in enumerate(t):
            c.text(140, 100 + i * 41, w, "sten", 38, INK, fit=138)


@draw("forty_one", 200, 200)
def _(c):
    c.text(100, 104, "41", "show", 150, "#2553b0", fit=150)


@draw("candles", 330, 190)
def _(c):
    c.text(165, 58, "41 candles", "hand", 62, "#1f2c5c", fit=290).text(165, 122, "0 guests", "hand", 62, "#1f2c5c", fit=240)
    c.line([(98, 150), (150, 156), (232, 148)], "#1f2c5c", 4)


@draw("not_at_cake", 460, 190)
def _(c):
    c.text(230, 62, "NOT AT", "hand", 92, "#241b2e", fit=330).text(230, 138, "THE CAKE!", "hand", 92, "#241b2e", fit=420)


@draw("ruler", 860, 170)
def _(c):
    for i in range(0, 87):
        x = 16 + i * 9.6
        l = 58 if i % 10 == 0 else 42 if i % 5 == 0 else 26
        c.rect(x, 0, x + 2.6, l, INK)
        if i % 10 == 0:
            c.text(x + 2 if i else x + 8, 84, str(i // 10), "bar", 42, INK)
    c.text(430, 134, "GOOD FOR MEASURING PARTIES", "bar", 32, "#8a4a1e")


# =============================================================== RETURN TO SENDER
def _rts(c, col, mirrored=False):
    c.text(516, 122, "RETURN", "sten", 176, col, fit=536).text(516, 290, "TO SENDER", "sten", 160, col, fit=536)
    c.rr(24, 168, 150, 206, 19, col).rr(92, 160, 196, 312, 26, col).rr(204, 150, 232, 322, 6, col)          # a hand that points back
    for i in range(3):
        c.rr(74 + i * 5, 212 + i * 33, 150, 241 + i * 33, 14, col)
    for i in range(3):
        c.line([(80 + i * 5, 209 + i * 33), (148, 209 + i * 33)], (0, 0, 0, 0), 5, False)
    c.line([(112, 158), (150, 146), (176, 160)], col, 22)
    if mirrored:
        c.im = c.im.transpose(Image.FLIP_LEFT_RIGHT)
        c.d = ImageDraw.Draw(c.im)
    return c


@draw("rts_rubber", 660, 314)
def _(c):
    c.rr(5, 5, 655, 309, 18, None, "#f0777a", 13).rr(8, 9, 652, 311, 18, None, "#5a0f16", 4)
    for col, d in (("#5a0f16", 7), ("#f0777a", 0)):
        e = _rts(C(820, 390), col, True).im.resize((660 * SS, 314 * SS), Image.LANCZOS)
        c.im.alpha_composite(e, (0, d * SS))
    c.d = ImageDraw.Draw(c.im)


@draw("rts_label", 740, 290, "#f4e8cc", 8, scuff=0.55)
def _(c):
    red = "#c8322b"
    c.rr(12, 12, 728, 278, 6, None, red, 7).rr(26, 26, 714, 264, 4, None, red, 2)
    c.text(158, 122, "RETURN", "sten", 96, red, fit=228).text(158, 196, "press like", "hand", 42, "#3a2a86")
    c.text(582, 86, "TO", "sten", 70, red).text(582, 146, "SENDER", "sten", 92, red, fit=228).text(582, 210, "you mean it", "hand", 42, "#3a2a86")


for _n, _s in (("ink_a", 41), ("ink_b", 47)):
    @draw(_n, 440, 130)
    def _(c, s=_s):
        """Dipped too deep, for years: the edge is soaked, and the ink has crept along the grain."""
        r = random.Random(s)
        edge = [(x * 22, 34 + 13 * math.sin(x * 0.7 + s) + r.uniform(-5, 5)) for x in range(21)]
        c.poly([(0, 0), (440, 0)] + smooth_(edge[::-1], 0), "#d9382f")
        for i in range(30):
            x, l = r.uniform(-20, 440), r.uniform(26, 120)
            y = 30 + abs(r.gauss(0, 24))
            brush(c, [(x, y), (x + l / 2, y + r.uniform(-2, 2)), (x + l, y)], 0.8, 0.8, "#d9382f", r.uniform(3, 9))
        halo(c, 2.0, "#b02c2a", 0.35)


@draw("ink_prints", 230, 190, worn=0.35)
def _(c):
    """Two of a wooden thumb: it has grain where others have lines."""
    for x, y, t, k in ((72, 98, -14, 1.0), (162, 86, 12, 0.9)):
        q = lambda px, py: (x + (px * math.cos(math.radians(t)) - py * math.sin(math.radians(t))) * k, y + (px * math.sin(math.radians(t)) + py * math.cos(math.radians(t))) * k)
        for i in range(-5, 6):
            h = 66 * math.sqrt(max(0.0, 1 - (i / 5.6) ** 2))
            brush(c, [q(i * 8 + 2.5 * math.sin(v * 5 + i), -h + 2 * h * v) for v in np.linspace(0, 1, 12)], 4, 4, "#d23a32", 1.5)


