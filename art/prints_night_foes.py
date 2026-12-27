"""Prints of everybody who is out there: Jack's labels and gift paper, what is engraved on Snips, the figures on the Inspector's rulers."""
from printing import *

take("this_way_up", "fragile", "barcode")
house("tear", "too_late", "postmark_big", "void")

STEEL_INK = "#23273a"                                       # engraved lines are full of old oil
MUST = "#e2a233"
TEAL = "#1f8f8c"


def _rough(c, pts, amount, seed, fill):
    """A shape torn by hand."""
    r = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 7))
        for i in range(n):
            t = i / n
            out.append((x0 + (x1 - x0) * t + r.uniform(-amount, amount), y0 + (y1 - y0) * t + r.uniform(-amount, amount)))
    c.poly(out, fill)
    return out


# --- Jack ------------------------------------------------------------------------------------------------------------------------
@draw("jk_label", 330, 236, WHITE, 6, scuff=0.35)
def _(c):
    c.rr(0, 0, 330, 50, 6, "#20305f").rect(0, 30, 330, 50, "#20305f")
    c.text(165, 26, "SORRY WE MISSED YOU", "bar", 33, WHITE, fit=300)
    for i, (a, b) in enumerate((("Mon", "nobody home"), ("Tue", "nobody home"), ("Wed", "still nobody"), ("since", "same"))):
        y = 78 + i * 38
        c.text(18, y, a, "bar", 25, "#6d6a86", "lm").text(98, y - 1, b, "hand", 33, BLUE, "lm").line([(16, y + 19), (314, y + 19)], "#cfc8b6", 2)
    c.rr(238, 178, 320, 226, 5, None, RED, 4).text(279, 202, "4,012 x", "sten", 24, RED, fit=70)


@draw("jk_bend", 430, 130, worn=0.5)
def _(c):
    c.rr(6, 6, 424, 124, 12, None, RED, 8).text(215, 67, "DO NOT BEND", "sten", 84, RED, fit=380)


@draw("jk_tag", 250, 150, "#f4e4bd", 8, scuff=0.25)
def _(c):
    c.text(142, 34, "OPEN ME!", "show", 40, RED, fit=190)
    c.line([(52, 58), (232, 58)], "#cdb98a", 2)
    c.text(120, 84, "please?", "hand", 36, BLUE).text(168, 122, "FINE.", "hand", 44, INK, turn=5)
    c.circ(24, 75, 13, "#b98a4a").circ(24, 75, 7, "#3a2a20")


def _wrap(c, w, h, seed, quiet=None):
    """Gift paper: confetti, streamers and small parcels. quiet: a box where nothing is printed."""
    r = random.Random(seed)
    c.rect(0, 0, w, h, MUST)
    cols = (RED, WHITE, TEAL, RED, WHITE)
    spots = []
    for _ in range(900):
        x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(0.7, 1.15)
        if quiet and quiet[0] - 14 < x < quiet[2] + 14 and quiet[1] - 14 < y < quiet[3] + 14:
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 46 ** 2 for a, b in spots):
            continue
        spots.append((x, y))
        k, a, col = r.choice("dddssspw"), r.uniform(0, 360), r.choice(cols)
        if k == "d":
            c.circ(x, y, 9 * s, col)
        elif k == "s":
            c.star(x, y, 17 * s, col, a0=a)
        elif k == "p":                                      # a parcel with a bow
            q = 15 * s
            c.rect(x - q, y - q * 0.8, x + q, y + q * 0.8, col).line([(x, y - q * 0.8), (x, y + q * 0.8)], "#3a2a4a" if col == WHITE else GOLD, 4)
            c.circ(x - q * 0.35, y - q, q * 0.36, None, col, 4).circ(x + q * 0.35, y - q, q * 0.36, None, col, 4)
        else:                                               # a streamer
            p = [(i * 4.4 - 22, math.sin(i * 0.95) * 8) for i in range(11)]
            t = math.radians(a)
            c.line([(x + (u * math.cos(t) - v * math.sin(t)) * s, y + (u * math.sin(t) + v * math.cos(t)) * s) for u, v in p], col, 5)


@draw("jk_in", 460, 440, MUST, scuff=0.4)
def _(c):
    _wrap(c, 460, 440, 5)


@draw("jk_in_a", 460, 440, MUST, scuff=0.35)
def _(c):
    _wrap(c, 460, 440, 11, (36, 96, 424, 344))
    for d, col in ((7, RED), (0, WHITE)):
        c.text(230 + d, 150 + d, "MANY", "show", 128, col, fit=360).text(230 + d, 284 + d, "HAPPY", "show", 128, col, fit=390)


@draw("jk_in_b", 460, 440, MUST, scuff=0.35)
def _(c):
    _wrap(c, 460, 440, 23, (22, 60, 438, 204))                # the foot of this wall is torn: the words keep to the top
    for d, col in ((7, RED), (0, WHITE)):
        c.text(230 + d, 128 + d, "RETURNS", "show", 128, col, fit=412)


@draw("jk_news", 300, 150)
def _(c):
    """A torn strip of newspaper that shows through the paint."""
    r = random.Random(4)
    _rough(c, [(12, 14), (288, 9), (290, 138), (9, 141)], 5, 3, "#e9ddc3")
    c.text(150, 34, "NOTHING HAPPENED", "bar", 27, "#4c4757", fit=246)
    for col in range(3):
        for i in range(9):
            x, y = 24 + col * 88, 60 + i * 8.6
            c.line([(x, y), (x + r.uniform(56, 78), y)], "#8d8697", 2.4, False)


@draw("jk_brush", 170, 330)
def _(c):
    """Where the red ends: one sees the bristles."""
    r = random.Random(31)
    y = 0
    while y < 330:
        h = r.uniform(16, 38)
        end = r.uniform(70, 158)
        for i in range(int(h / 2.4) + 1):
            e = end - abs(i - h / 4.8) * r.uniform(1.0, 5.0) - r.uniform(0, 14)
            c.rect(0, y + i * 2.4, max(30, e), y + i * 2.4 + 2.6, "#d63a2a")
        y += h * 0.92


@draw("jk_dots", 256, 64, "#f6ecd6")
def _(c):
    for i in range(16):
        for j in range(2):
            c.circ(8 + i * 16, 16 + j * 32 + (0 if i % 2 else 8), 5.2, (RED, TEAL)[(i + j) % 2])


@draw("grime", 512, 110)
def _(c):
    """What stands on a wet street for years looks like this along its foot."""
    r = random.Random(9)
    a = np.zeros((110 * SS, 512 * SS, 4), np.uint8)
    x = np.arange(512 * SS) / SS
    for k, (hi, al) in enumerate(((78, 70), (52, 70), (30, 60))):
        top = 110 - hi - 16 * np.sin(x * 0.021 * (k + 1) + k * 2.1) - 9 * np.sin(x * 0.057 + k) - 5 * np.sin(x * 0.19 + k * 3)
        y = np.arange(110 * SS)[:, None] / SS
        a[..., 3] += (np.clip((y - top[None, :]) / 5.0, 0, 1) * al).astype(np.uint8)
    a[..., :3] = (62, 40, 38)
    c.im.alpha_composite(Image.fromarray(a, "RGBA"))
    for i in range(40):
        c.circ(r.uniform(0, 512), r.uniform(20, 100), r.uniform(1.5, 4.5), (62, 40, 38, r.randint(60, 150)))


# --- Snips -------------------------------------------------------------------------------------------------------------------------
@draw("sn_scale", 720, 64)
def _(c):
    """Inches, more or less. It has opinions about the last ones."""
    for i in range(0, 91):
        x = 8 + i * 7.8
        l = 40 if i % 10 == 0 else (28 if i % 5 == 0 else 17)
        c.rect(x, 0, x + (3.4 if i % 10 == 0 else 2.2), l, STEEL_INK)
        if i % 10 == 0 and i < 90:
            c.text(x + 9, 46, str(i // 10), "bar", 31, STEEL_INK, "lm") if i // 10 < 8 else c.text(x + 9, 46, "ouch", "hand", 32, STEEL_INK, "lm")
    c.rect(8, 0, 713, 2.6, STEEL_INK)


@draw("sn_motto", 640, 72)
def _(c):
    c.text(320, 37, "DO NOT RUN WITH ME", "sten", 62, STEEL_INK, fit=628)


@draw("sn_maker", 230, 104)
def _(c):
    c.text(115, 28, "CUTTING REMARKS", "bar", 34, STEEL_INK, fit=224).text(115, 68, "finest steel, sharp tongue", "hand", 24, STEEL_INK, fit=220)
    c.line([(6, 92), (224, 92)], STEEL_INK, 3)


@draw("sn_scratch", 420, 200)
def _(c):
    r = random.Random(12)
    for i in range(34):
        x, y, l, a = r.uniform(20, 400), r.uniform(12, 188), r.uniform(26, 150), r.gauss(0.10, 0.28)
        col = (240, 244, 252, r.randint(120, 210)) if i % 3 else (30, 32, 48, r.randint(90, 160))
        c.line([(x, y), (x + l * math.cos(a) * 0.5, y + l * math.sin(a) * 0.5 + r.uniform(-3, 3)), (x + l * math.cos(a), y + l * math.sin(a))], col, r.uniform(1.2, 3.0))
    for i in range(9):                                      # rust
        x, y = r.uniform(30, 390), r.uniform(20, 180)
        for _ in range(7):
            c.circ(x + r.gauss(0, 7), y + r.gauss(0, 5), r.uniform(1.5, 5), (150, 78, 40, r.randint(60, 130)))


@draw("sn_chips", 640, 120)
def _(c):
    """Where the enamel has come off: first the dark undercoat, then bare steel."""
    r = random.Random(21)
    for i in range(30):
        x, y = r.uniform(20, 620), r.uniform(14, 106)
        s = r.choice((5, 7, 9, 14, 20)) * r.uniform(0.7, 1.2)
        n = r.randint(6, 9)
        k = [r.uniform(0.6, 1.15) for _ in range(n)]
        w = r.uniform(1.0, 1.9)
        p = [(math.cos(math.tau * j / n) * s * k[j] * w, math.sin(math.tau * j / n) * s * k[j]) for j in range(n)]
        c.poly([(x + a * 1.28, y + b * 1.28) for a, b in p], "#3b1a1f").poly([(x + a + 1, y + b + 1.5) for a, b in p], "#8d93a5")
        if s > 10:
            c.poly([(x + a * 0.55 + 2, y + b * 0.55 + 2) for a, b in p], "#b9becb")


@draw("sn_tag_a", 210, 330, "#dcae6b", 6, scuff=0.35)
def _(c):
    c.circ(105, 32, 20, "#c4582f").circ(105, 32, 9, "#2a2036")
    c.text(105, 86, "PROPERTY", "bar", 44, INK, fit=176).text(105, 120, "OF THE", "bar", 26, INK)
    c.text(105, 164, "DEAD", "show", 58, INK).text(105, 218, "LETTER", "show", 54, INK, fit=184).text(105, 268, "OFFICE", "show", 46, INK, fit=170)
    c.line([(24, 304), (186, 304)], INK, 4)


@draw("sn_tag_b", 210, 330, "#dcae6b", 6, scuff=0.35)
def _(c):
    c.circ(105, 32, 20, "#c4582f").circ(105, 32, 9, "#2a2036")
    c.text(105, 112, "if found:", "hand", 50, BLUE, fit=176).text(105, 176, "stand", "hand", 72, BLUE, turn=3).text(105, 242, "still", "hand", 72, BLUE, turn=3)
    c.line([(40, 282), (100, 288), (172, 278)], BLUE, 4)


@draw("plaster", 220, 84, "#eebb92", 30)
def _(c):
    c.rr(66, 8, 154, 76, 6, "#f7dcc4")
    for i in range(5):
        for j in range(4):
            c.circ(78 + i * 16, 19 + j * 15.4, 2.6, "#d99a70")
    for s in (0, 1):
        for i in range(3):
            for j in range(4):
                c.circ((16 if not s else 172) + i * 16, 19 + j * 15.4, 2.6, "#cf9068")


# --- the Inspector --------------------------------------------------------------------------------------------------------------------
@draw("in_plate", 600, 124)
def _(c):
    c.text(300, 64, "INSPECTION", "bar", 112, "#2c1c14", fit=560, space=4)


@draw("in_dial", 300, 300)
def _(c):
    """The scales no longer say how heavy something is, but what they think of it."""
    c.circ(150, 150, 148, "#f4ead2")
    for i in range(41):
        a = math.radians(-120 + 240 * i / 40 - 90)
        l = 24 if i % 10 == 0 else 13
        c.line([(150 + math.cos(a) * (136 - l), 150 + math.sin(a) * (136 - l)), (150 + math.cos(a) * 136, 150 + math.sin(a) * 136)], RED if i > 29 else INK, 5 if i % 10 == 0 else 2.6, False)
    for i, s in enumerate(("fine", "hm", "tsk", "oh no", "VOID")):
        a = math.radians(-120 + 60 * i - 90)
        c.text(150 + math.cos(a) * 84, 150 + math.sin(a) * 84, s, "bar", 31 if i < 4 else 34, RED if i > 2 else INK)
    c.text(150, 226, "OPINION", "bar", 26, "#7a7390").text(150, 250, "not to scale", "hand", 21, "#7a7390")


def _figures(c, w, h, first, seed):
    """One limb of a folding rule: lines along both edges, figures in the middle, worn where the joints rub."""
    r = random.Random(seed)
    x0, x1 = 74, w - 74
    step = (x1 - x0) / 50
    for i in range(51):
        x = x0 + i * step
        l = 30 if i % 10 == 0 else (22 if i % 5 == 0 else 13)
        c.rect(x - 1.5, 0, x + 1.5, l, INK).rect(x - 1.5, h - l, x + 1.5, h, INK)
    for i in range(5):
        s = str(first + i)
        c.text(x0 + (i * 10 + 5) * step, h / 2 + 1, s, "bar", 74 if i != 2 else 78, RED if (first + i) % 10 == 0 else INK)
    for i in range(24):                                     # paint that has gone
        x = r.choice((r.gauss(60, 26), r.gauss(w - 60, 26), r.uniform(20, w - 20)))
        c.line([(x, r.uniform(8, h - 8)), (x + r.uniform(-16, 16), r.uniform(8, h - 8))], (150, 104, 46, r.randint(60, 150)), r.uniform(1.4, 3.4))


@draw("in_rule_a", 640, 104)
def _(c):
    _figures(c, 640, 104, 6, 1)


@draw("in_rule_b", 640, 104)
def _(c):
    _figures(c, 640, 104, 27, 2)


@draw("in_receipt", 230, 340, "#fbf7ee", 0, scuff=0.12)
def _(c):
    for i, (n, what, much) in enumerate((("1", "standing there", "2.00"), ("1", "looking", "1.50"), ("1", "looking away", "3.00"), ("2", "running", "9.99"), ("1", "sorry", "0.10"))):
        y = 28 + i * 33
        c.text(12, y, n, "type", 20, INK, "lm").text(36, y, what, "type", 20, INK, "lm", fit=126).text(220, y, much, "type", 20, INK, "rm")
    c.line([(12, 188), (218, 188)], INK, 2.5)
    c.text(12, 214, "SUM", "bar", 32, INK, "lm").text(218, 214, "too much", "bar", 32, RED, "rm")
    c.barcode(16, 246, 200, 56, 7)
    for i in range(12):
        c.rect(4 + i * 19.4, 327, 13 + i * 19.4, 330, "#8f8a9c")


@draw("in_tag_a", 340, 190, "#ff7a1f", 0, scuff=0.2)
def _(c):
    c.text(196, 48, "REDUCED", "bun", 47, WHITE, fit=240).text(196, 96, "TO CLEAR", "bun", 40, INK, fit=200)
    c.text(168, 150, "9.99", "bar", 44, INK).line([(126, 160), (210, 138)], RED, 6).text(268, 148, "0.50", "bar", 56, WHITE)


@draw("in_tag_b", 340, 190, "#ff7a1f", 0, scuff=0.2)
def _(c):
    c.text(148, 60, "NEXT!", "bun", 66, WHITE, fit=210)
    c.barcode(44, 104, 200, 52, 31, INK).text(144, 172, "0 000 000", "type", 17, INK)


@draw("in_belly", 480, 230, GOLD, 10, scuff=0.5)
def _(c):
    c.rr(14, 14, 466, 216, 6, None, INK, 6)
    c.text(240, 62, "NOT TO BE", "bar", 58, INK, fit=400).text(240, 128, "INSPECTED", "bar", 84, INK, fit=420).text(240, 188, "(by you)", "hand", 38, RED)


@draw("in_ok", 180, 180, "#f8f5ee", 90, scuff=0.35)
def _(c):
    c.circ(90, 90, 82, None, TEAL, 9).text(90, 56, "CALIBRATED", "bar", 27, TEAL, fit=126).text(90, 96, "30 FEB", "sten", 42, INK, fit=140).text(90, 132, "honest", "hand", 27, TEAL)


@draw("in_glare", 400, 170)
def _(c):
    """A pane of glass one only sees by what it mirrors."""
    a = np.zeros((170 * SS, 400 * SS, 4), np.float32)
    y, x = np.mgrid[0:170 * SS, 0:400 * SS] / SS
    u = x + y * 0.62
    a[..., 3] = np.clip(np.minimum(u - 96, 190 - u) / 5, 0, 1) * 66 + np.clip(np.minimum(u - 206, 232 - u) / 4, 0, 1) * 52
    a[..., 3] *= np.clip(1.15 - y / 210, 0, 1)
    a[..., :3] = (222, 232, 255)
    c.im.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))


@draw("in_percent", 190, 150, "#f8f5ee", 12, scuff=0.3)
def _(c):
    c.rr(8, 8, 182, 142, 8, None, RED, 7).text(95, 72, "-50%", "bar", 78, RED, fit=150).text(95, 122, "of you", "hand", 28, INK)


@draw("in_keys", 230, 180)
def _(c):
    for i, s in enumerate(("1", "2", "3", "4", "5", "6", "NO", "0", "NO")):
        x, y = 40 + (i % 3) * 74, 32 + (i // 3) * 58
        c.rr(x - 31, y - 23, x + 31, y + 24, 8, "#c9bfa6").rr(x - 31, y - 25, x + 31, y + 19, 8, "#f4ead2" if s != "NO" else RED)
        c.text(x, y - 3, s, "bar", 32, INK if s != "NO" else WHITE)


@draw("in_queue", 220, 164)
def _(c):
    c.text(110, 32, "PLEASE", "bar", 34, WHITE).text(110, 76, "QUEUE HERE", "bar", 52, WHITE, fit=208)
    c.poly([(96, 104), (124, 104), (124, 128), (144, 128), (110, 160), (76, 128), (96, 128)], GOLD)


@draw("in_date", 230, 100, "#a8262c", 5, worn=0.12)
def _(c):
    c.rr(10, 10, 220, 90, 4, None, "#d9534f", 5).text(115, 51, "30 FEB", "sten", 62, "#e4615c", fit=180)


# --- bits ----------------------------------------------------------------------------------------------------------------------------------
@draw("gib_letter", 220, 220, "#f3e8cf")
def _(c):
    r = random.Random(17)
    for i in range(6):
        y, x = 30 + i * 33, 18
        end = 202 - (80 if i == 5 else r.uniform(0, 26))
        while x < end:
            l = min(r.uniform(20, 52), end - x)
            k = max(3, int(l / 5))
            c.line([(x + l * j / k, y + math.sin(j * 1.9 + r.random()) * 6 * r.uniform(0.5, 1.0)) for j in range(k + 1)], "#3a3f78", 3.2)
            x += l + 12
