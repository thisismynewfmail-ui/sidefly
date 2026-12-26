"""Prints every place of the night shift can use. Taken with house("name", ...), see tools/night_prints.py."""
from printing import *


def _lines(c, x0, x1, y0, n, step, ink=INK, seed=1, width=2.4, size=5):
    """Handwriting nobody can read from here."""
    r = random.Random(seed)
    for i in range(n):
        x, y = x0, y0 + i * step
        end = x1 - (r.uniform(0.1, 0.55) * (x1 - x0) if i == n - 1 else r.uniform(0, 0.08) * (x1 - x0))
        while x < end:
            l = min(r.uniform(18, 58), end - x)
            k = max(3, int(l / 5))
            c.line([(x + l * j / k, y + math.sin(j * 1.9 + r.random()) * size * r.uniform(0.5, 1.0)) for j in range(k + 1)], ink, width)
            x += l + 11
    return c


def _air(c, w, h, d=16):
    """The striped rim of an airmail letter."""
    n = int((w + h) / 26)
    for i in range(-2, int(w / 20) + 2):
        for y, k in ((0, 1), (h - d, 1)):
            x = i * 22
            c.poly([(x, y + d), (x + 11, y + d), (x + 11 + d, y), (x + d, y)], RED if i % 2 else BLUE)
    for i in range(-2, int(h / 20) + 2):
        for x in (0, w - d):
            y = i * 22
            c.poly([(x, y + d), (x, y + d + 11), (x + d, y + 11), (x + d, y)], RED if i % 2 else BLUE)


def _stamp(c, x, y, w, h, bg, what="moon"):
    c.rect(x, y, x + w, y + h, WHITE)
    for i in range(int(w / 9) + 1):
        for yy in (y, y + h):
            c.circ(x + i * w / int(w / 9), yy, 3.2, WHITE)
    c.rect(x + 6, y + 6, x + w - 6, y + h - 6, bg)
    if what == "moon":
        c.moon(x + w / 2, y + h / 2, min(w, h) * 0.30)
    elif what == "plane":
        c.plane(x + w / 2, y + h / 2, min(w, h) * 0.32, WHITE, -20)
    else:
        c.star(x + w / 2, y + h / 2, min(w, h) * 0.32, GOLD)


@draw_house("env_a", 330, 214, "#f3e6cc", 4, scuff=0.35)
def _(c):
    _stamp(c, 256, 16, 56, 66, "#20305f")
    c.text(24, 34, "B. Folder", "hand", 20, "#4a4668", "lm").text(24, 56, "3rd floor", "hand", 20, "#4a4668", "lm")
    c.text(120, 112, "To whom", "hand", 34, INK, "lm").text(120, 146, "it concerns", "hand", 34, INK, "lm").line([(118, 170), (290, 168)], INK, 2)
    c.circ(238, 60, 36, None, "#3a3560", 3).line([(150, 44), (250, 52)], "#3a3560", 3).line([(150, 56), (250, 64)], "#3a3560", 3)


@draw_house("env_b", 330, 214, WHITE, 4, scuff=0.3)
def _(c):
    _air(c, 330, 214)
    _stamp(c, 246, 28, 52, 60, RED, "plane")
    c.text(60, 110, "Grandma", "hand", 38, BLUE, "lm").text(60, 146, "(the blue house)", "hand", 28, BLUE, "lm")


@draw_house("env_c", 330, 200, "#cfa268", 4, scuff=0.5)
def _(c):
    c.rr(38, 92, 196, 160, 10, "#f4efe2").text(50, 112, "MR. O. NOBODY", "type", 16, INK, "lm").text(50, 130, "12 NOWHERE LN", "type", 16, INK, "lm").text(50, 148, "BOXTOWN", "type", 16, INK, "lm")
    c.text(24, 30, "THE OFFICE OF OFFICES", "bar", 19, INK, "lm").rect(24, 44, 200, 47, INK)
    c.rr(236, 20, 308, 62, 4, None, RED, 3).text(272, 41, "URGENT", "bar", 22, RED, fit=60)


@draw_house("env_d", 280, 210, "#f0a9a4", 4, scuff=0.3)
def _(c):
    c.line([(0, 4), (140, 112), (280, 4)], "#d9827c", 3)
    c.circ(140, 108, 26, RED).poly([(140, 124), (122, 106), (126, 96), (136, 96), (140, 102), (144, 96), (154, 96), (158, 106)], "#ff9d92")
    c.text(140, 176, "S.W.A.K.", "hand", 28, "#8d2c32")


@draw_house("env_e", 330, 214, "#dfe9ea", 4, scuff=0.35)
def _(c):
    _stamp(c, 262, 16, 50, 58, VIOLET, "star")
    c.text(96, 110, "The Moon", "hand", 40, INK, "lm").text(96, 148, "Sky", "hand", 34, INK, "lm")
    c.rr(12, 14, 150, 60, 4, None, RED, 4).text(81, 38, "RETURNED", "sten", 25, RED, fit=122)


@draw_house("rts", 620, 250, worn=0.5)
def _(c):
    c.rr(8, 8, 612, 242, 16, None, RED, 10).rr(24, 24, 596, 226, 8, None, RED, 3)
    c.text(366, 76, "RETURN", "sten", 88, RED, fit=420).text(366, 178, "TO SENDER", "sten", 84, RED, fit=420)
    c.rect(166, 122, 570, 128, RED)
    # a hand that points back
    c.poly([(36, 128), (92, 102), (92, 116), (134, 116), (134, 180), (84, 180), (80, 150), (92, 142), (36, 140)], RED)


@draw_house("void", 420, 190, worn=0.55)
def _(c):
    c.rr(8, 8, 412, 182, 14, None, RED, 10).text(210, 98, "VOID", "sten", 150, RED, fit=350)


@draw_house("unknown", 520, 110, worn=0.5)
def _(c):
    c.rect(6, 6, 514, 104, None, VIOLET, 6).text(260, 56, "ADDRESS UNKNOWN", "sten", 58, VIOLET, fit=470)


@draw_house("too_late", 430, 110, worn=0.5)
def _(c):
    c.rect(6, 6, 424, 104, None, BLUE, 6).text(215, 56, "MUCH TOO LATE", "sten", 56, BLUE, fit=380)


@draw_house("stamp_here", 420, 300, "#f7f3ea", 12, scuff=0.4)
def _(c):
    for i in range(16):
        for y in (22, 278):
            c.rect(22 + i * 24, y - 3, 36 + i * 24, y + 3, RED)
    for i in range(11):
        for x in (22, 398):
            c.rect(x - 3, 24 + i * 24, x + 3, 38 + i * 24, RED)
    c.text(210, 104, "STAMP", "sten", 92, RED, fit=320).text(210, 196, "HERE", "sten", 92, RED, fit=320)


@draw_house("dlo", 900, 210)
def _(c):
    c.text(450, 62, "DEAD LETTER", "show", 104, CREAM, fit=860).text(450, 160, "OFFICE", "show", 90, CREAM, fit=600)
    for s in (-1, 1):
        c.line([(450 + s * 300, 162), (450 + s * 430, 162)], GOLD, 6).star(450 + s * 278, 162, 14, GOLD)


@draw_house("post_horn", 200, 170, worn=0.3)
def _(c):
    c.arc(92, 92, 48, 0, 360, GOLD, 15).line([(92, 44), (24, 38)], GOLD, 13).poly([(120, 128), (190, 100), (190, 160), (124, 146)], GOLD).circ(20, 38, 11, GOLD)


@draw_house("arrow_moon", 460, 190, "#20305f", 10, scuff=0.5)
def _(c):
    c.moon(92, 95, 60).text(290, 62, "TO THE MOON", "bar", 50, WHITE, fit=260)
    c.poly([(170, 128), (370, 128), (370, 104), (430, 142), (370, 180), (370, 156), (170, 156)], GOLD)


@draw_house("mind_scissors", 330, 330, GOLD, 8, scuff=0.7)
def _(c):
    c.poly([(165, 26), (308, 276), (22, 276)], INK).poly([(165, 62), (278, 260), (52, 260)], GOLD)
    for s in (-1, 1):
        c.line([(165 + s * 34, 128), (165 - s * 26, 214)], INK, 13).circ(165 - s * 32, 230, 19, None, INK, 9)
    c.text(165, 302, "THEY WALK", "bar", 40, INK, fit=270)


@draw_house("postmark_big", 420, 260, worn=0.7)
def _(c):
    c.circ(130, 130, 118, None, INK, 8).circ(130, 130, 78, None, INK, 5).text(130, 112, "BOXTOWN", "bar", 34, INK).text(130, 152, "NIGHT", "bar", 40, INK)
    for i in range(18):
        a = math.radians(i * 20)
        c.star(130 + math.cos(a) * 98, 130 + math.sin(a) * 98, 9, INK)
    for k in range(6):
        c.line([(258 + i * 5, 50 + k * 32 + math.sin(i * 0.5) * 9) for i in range(31)], INK, 6)


@draw_house("drip", 260, 420, worn=0.25)
def _(c):
    r = random.Random(8)
    for i in range(11):
        x = 16 + i * 23
        l = r.uniform(60, 400)
        c.line([(x, 0), (x + r.uniform(-3, 3), l * 0.6), (x + r.uniform(-5, 5), l)], "#2a2036", r.uniform(3, 9))


@draw_house("tear", 300, 220, worn=0.2)
def _(c):
    r = random.Random(3)
    pts = [(150 + math.cos(math.tau * i / 40) * (128 + r.uniform(-20, 14)), 110 + math.sin(math.tau * i / 40) * (88 + r.uniform(-16, 12))) for i in range(40)]
    c.poly(pts, "#e2bd86")
    for i in range(12):
        x = 40 + i * 20
        c.line([(x, 40 + r.uniform(0, 16)), (x + 2, 184 - r.uniform(0, 20))], "#a77c44", 5)


@draw_house("chalk_this_way", 420, 150, worn=0.9)
def _(c):
    c.text(150, 66, "this way", "hand", 74, WHITE).line([(286, 78), (396, 70)], WHITE, 8).line([(362, 40), (398, 70), (368, 104)], WHITE, 8)


@draw_house("chalk_moon_post", 460, 200, worn=0.9)
def _(c):
    c.arc(80, 100, 62, 40, 320, WHITE, 8).arc(112, 100, 48, 70, 290, WHITE, 7).text(300, 74, "night post", "hand", 66, WHITE).text(300, 142, "needs hands", "hand", 56, WHITE)
