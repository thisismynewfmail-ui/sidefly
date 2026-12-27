"""Prints of the dock, the alley and Loading Street."""
import printing
from printing import *

take("fragile", "this_way_up", "postmark", "par_avion", "stamp_moon", "digits", "lost_cat", "chalk_tally", "clock", "mouth_grin")
house("env_a", "env_b", "env_c", "env_d", "stamp_here", "chalk_this_way", "chalk_moon_post", "tear", "unknown", "mind_scissors")


def smaller(k, *names):
    """Room on the sheet is dear: whatever is only seen in passing gets less of it."""
    for i, (n, a) in enumerate(printing._want):
        if n in names:
            printing._want[i] = (n, resize(a, k))


smaller(0.62, "digits", "mouth_grin", "tear")
smaller(0.72, "fragile", "clock", "postmark", "this_way_up", "unknown", "mind_scissors")
smaller(0.84, "env_a", "env_b", "env_c", "env_d", "lost_cat", "chalk_moon_post")

NAVY, TEAL, CORAL, SAND, PLUM, ROSE, MUST = "#222a56", "#1f8f94", "#dd5a45", "#e8cc98", "#5a2a56", "#d9708a", "#e6a532"


def moon_shape(c, x, y, r, fill, cut=None):
    """A crescent. Without cut the bite is taken out of whatever lies below."""
    c.circ(x, y, r, fill).circ(x + r * 0.42, y - r * 0.16, r * 0.80, cut or (0, 0, 0, 0))
    return c


def scissors(c, x, y, s, fill, hole, open_=16):
    """A pair of scissors, points down, s high."""
    for k in (-1, 1):
        a = math.radians(open_ * k)
        q = lambda u, v: (x + (u * math.cos(a) - v * math.sin(a)) * s, y + (u * math.sin(a) + v * math.cos(a)) * s)
        c.poly([q(-0.055, -0.10), q(0.055, -0.10), q(0.045 * k, 0.60), q(-0.05 * k, 0.10)], fill)
        c.poly([q(-0.035, -0.12), q(0.035, -0.12), q(0.045 + 0.07 * k, -0.32), q(-0.045 + 0.07 * k, -0.32)], fill)
        h = q(0.07 * k, -0.42)
        c.circ(h[0], h[1], 0.145 * s, fill).circ(h[0], h[1], 0.085 * s, hole)
    return c.circ(x, y - 0.03 * s, 0.03 * s, hole)


def small(c, x0, x1, y0, n, step, ink="#5a5468", seed=1, w=3.0):
    """Lines of small print."""
    r = random.Random(seed)
    for i in range(n):
        x = x0
        end = x1 - (r.uniform(0.2, 0.6) * (x1 - x0) if i == n - 1 else 0)
        while x < end:
            l = min(r.uniform(8, 30), end - x)
            c.rect(x, y0 + i * step, x + l, y0 + i * step + w, ink)
            x += l + 5
    return c


# --- the night post itself --------------------------------------------------------------------------------------------------------
@draw("night_post", 700, 200, worn=0.30)
def _(c):
    moon_shape(c, 96, 100, 86, NAVY).star(134, 76, 21, NAVY).text(436, 74, "Night Post", "show", 118, NAVY, fit=500)
    c.rect(200, 134, 676, 140, NAVY).text(438, 168, "WE COME WHEN EVERYBODY SLEEPS", "bar", 36, NAVY, fit=470, space=2)


@draw("night_post_light", 560, 150, worn=0.12)
def _(c):
    moon_shape(c, 72, 75, 62, GOLD).star(100, 58, 15, GOLD).text(344, 72, "Night Post", "show", 100, CREAM, fit=410)


@draw("address", 400, 270, "#fbf6e8", 6, scuff=0.35)
def _(c):
    for i in range(24):
        x = -10 + i * 18
        for y in (0, 256):
            c.poly([(x, y + 14), (x + 9, y + 14), (x + 21, y), (x + 12, y)], RED if i % 2 else BLUE)
    c.text(22, 44, "TO", "bar", 20, "#8a8496", "lm").text(22, 84, "THE NIGHT POST", "mono", 38, INK, "lm", fit=290)
    c.text(22, 122, "Loading Street, round the back", "hand", 27, INK, "lm", fit=290)
    c.text(22, 160, "FROM", "bar", 20, "#8a8496", "lm").text(22, 188, "the Moon", "hand", 34, INK, "lm")
    c.rect(330, 32, 386, 100, "#20305f").moon(358, 66, 21)
    c.rect(200, 158, 384, 212, RED).text(292, 176, "HANDLE WITH", "bar", 24, WHITE, fit=160).text(292, 198, "CARE", "bar", 24, WHITE)
    c.barcode(22, 216, 170, 30, 4)


for nm, t, bg, fg in (("on_time", "ON TIME", TEAL, CREAM), ("late", "LATE", MUST, INK), ("very_late", "VERY LATE", CORAL, CREAM)):
    @draw(nm, 330, 84, bg, 10, scuff=0.55)
    def _(c, t=t, fg=fg):
        c.rr(8, 8, 322, 76, 6, None, fg, 3).text(165, 43, t, "sten", 56, fg, fit=280, space=3)


@draw("staff", 250, 110, "#f4ead2", 6, scuff=0.4)
def _(c):
    c.text(125, 40, "STAFF", "sten", 56, INK, fit=210).text(125, 82, "(both of us)", "hand", 32, INK)


@draw("poster_hands", 330, 460, "#f0c667", 3, scuff=0.8)
def _(c):
    c.rect(14, 14, 316, 446, None, NAVY, 5)
    c.text(165, 62, "NIGHT POST", "sten", 58, NAVY, fit=270).text(165, 112, "NEEDS", "bar", 44, NAVY, space=8)
    # a hand, and what it could do
    c.rr(128, 238, 214, 330, 22, CREAM)
    for i, (x, y) in enumerate(((132, 166), (155, 150), (178, 156), (199, 176))):
        c.rr(x, y, x + 19, 262, 9, CREAM).line([(x + 2, 214), (x + 17, 214)], "#c9a77a", 2, False)
    c.line([(140, 290), (104, 252)], CREAM, 24)
    c.rr(120, 324, 222, 352, 6, BLUE).rect(120, 332, 222, 338, WHITE).rect(120, 342, 222, 347, RED)
    c.text(165, 387, "HANDS", "mono", 60, CORAL, fit=280).text(165, 424, "both, if possible", "hand", 28, NAVY)


@draw("poster_stamp", 320, 440, "#f7ecd2", 3, scuff=0.6)
def _(c):
    c.rect(0, 0, 320, 66, TEAL).text(160, 35, "HOW TO STAMP", "bar", 50, CREAM, fit=290)
    for i, (t, q) in enumerate((("1", "stand in front"), ("2", "mean it"), ("3", "THUMP"))):
        y = 134 + i * 122
        c.circ(40, y - 28, 22, CORAL).text(40, y - 27, t, "bar", 34, WHITE)
        # block and handle
        dy = (-34, -44, 4)[i]
        x = 250
        c.rr(x - 38, y + dy - 4, x + 38, y + dy + 22, 3, "#7a4a26").rect(x - 38, y + dy + 20, x + 38, y + dy + 28, RED).rr(x - 9, y + dy - 34, x + 9, y + dy, 6, "#a8683a").circ(x, y + dy - 36, 15, "#a8683a")
        c.rect(x - 56, y + 34, x + 56, y + 40, INK)
        for s in (-1, 1):
            for k in range((0, 2, 3)[i]):
                c.line([(x + s * (46 + k * 3), y + 24 - k * 20), (x + s * (62 + k * 5), y + 20 - k * 28)], CORAL, 5)
        c.text(74, y - 27, q.upper() if i == 2 else q, "bar" if i == 2 else "hand", 46 if i == 2 else 31, INK, "lm", fit=112)


# --- what hangs in the alley ----------------------------------------------------------------------------------------------------------
@draw("poster_sea", 330, 470, "#17485c", 3, scuff=0.7)
def _(c):
    c.text(165, 52, "THE SEA", "show", 74, "#ffe7b0", fit=290).text(165, 104, "a tragedy in one wave", "hand", 31, "#ffe7b0")
    c.circ(244, 176, 40, "#ffd06a")
    for k in range(6):
        y = 262 + k * 32
        pts = [(i * 11, y + math.sin(i * 0.55 + k * 1.3) * 11) for i in range(31)]
        c.poly(pts + [(330, 470), (0, 470)], ("#2aa3a8", "#f1e3c0", "#1f7f92", "#e9d6ac", "#1b6b82", "#155468")[k])
        if k == 0:
            c.poly([(92, 236), (212, 236), (186, 278), (116, 278)], WHITE).poly([(150, 160), (150, 230), (204, 230)], WHITE).poly([(142, 176), (142, 230), (106, 230)], "#d8cdb6")
    c.rect(0, 414, 330, 470, "#122a44").text(165, 442, "THE ONE METRE THEATRE", "bar", 34, "#ffe7b0", fit=300)


@draw("poster_pair", 270, 370, "#f5ecd8", 2, scuff=0.6)
def _(c):
    c.text(135, 42, "MISSING", "sten", 62, RED, fit=236).text(135, 82, "one pair", "hand", 34, INK)
    scissors(c, 135, 196, 158, "#3a3f52", "#f5ecd8", 20)
    c.text(135, 306, "3.6 m tall. Steel.", "hand", 28, INK).text(135, 334, "Last seen WALKING.", "hand", 28, INK, fit=240)


@draw("poster_party", 270, 350, "#f3a6b4", 2, scuff=0.6)
def _(c):
    c.text(135, 48, "PARTY", "show", 76, WHITE, fit=230).text(135, 104, "at No. 41", "hand", 42, "#7a2247")
    for i, (x, y, k) in enumerate(((78, 196, MUST), (135, 172, WHITE), (194, 200, TEAL))):
        c.circ(x, y, 34, k, ry=41).poly([(x - 6, y + 40), (x + 6, y + 40), (x, y + 32)], k).line([(x, y + 42), (x + (135 - x) * 0.4, y + 84), (135, 288)], "#7a2247", 2.4)
    c.text(135, 312, "do come. please.", "hand", 31, "#7a2247")


@draw("poster_glove", 230, 300, "#dfe8d6", 2, scuff=0.7)
def _(c):
    c.text(115, 36, "FOUND", "mono", 42, "#2b5a4c", fit=190).text(115, 74, "one glove (left)", "hand", 27, INK)
    c.rr(78, 138, 154, 218, 20, CORAL)
    for x, y in ((80, 100), (99, 92), (118, 94), (136, 106)):
        c.rr(x, y, x + 17, 170, 8, CORAL)
    c.line([(88, 186), (56, 156)], CORAL, 20).rect(80, 214, 152, 232, "#f3e6cc").line([(84, 223), (148, 223)], CORAL, 3)
    c.text(115, 264, "ALSO FOUND", "bar", 25, INK).text(115, 286, "the hand. it is fine.", "hand", 21, INK, fit=205)


@draw("poster_soap", 250, 330, "#7a3f7c", 2, scuff=0.9)
def _(c):
    r = random.Random(5)
    for i in range(26):
        c.circ(r.uniform(10, 240), r.uniform(80, 250), r.uniform(6, 24), None, "#c99ad0", 2.5)
    c.text(125, 46, "Sleep", "show", 78, "#ffe7b0", fit=210).text(125, 160, "NOW IN", "bar", 34, WHITE, space=4).text(125, 206, "BOXES", "mono", 52, WHITE, fit=210).text(125, 292, "keep away from mornings", "hand", 24, "#ffe7b0", fit=220)


@draw("bricks", 420, 280, worn=0.55)
def _(c):
    """Bricks out of a cut potato."""
    r = random.Random(8)
    for j in range(8):
        for i in range(-1, 7):
            x = i * 66 + (33 if j % 2 else 0) + r.uniform(-2, 2)
            y = 4 + j * 35 + r.uniform(-1.5, 1.5)
            e = min(1.0, max(0.0, 1.35 - 1.5 * math.hypot((x + 30 - 210) / 210, (y + 14 - 140) / 140)))
            if r.random() < e * 1.6:
                c.rr(x, y, x + 60, y + 29, 5, "#5c2430")


@draw("chalk_door", 330, 440, worn=0.85)
def _(c):
    c.line([(40, 436), (38, 40), (290, 34), (294, 436)], WHITE, 7).line([(76, 90), (250, 86), (252, 210), (78, 214), (76, 90)], WHITE, 5).line([(78, 250), (252, 246), (254, 392), (80, 396), (78, 250)], WHITE, 5)
    c.circ(266, 238, 13, None, WHITE, 6).text(160, 152, "out", "hand", 62, WHITE)


@draw("chalk_moon_face", 220, 220, worn=0.85)
def _(c):
    c.arc(110, 110, 92, 0, 360, WHITE, 7).arc(76, 96, 17, 15, 165, WHITE, 6).arc(144, 96, 17, 15, 165, WHITE, 6).arc(110, 126, 34, 20, 160, WHITE, 6)
    for x, y, q in ((60, 150, 11), (150, 56, 9), (164, 148, 7)):
        c.circ(x, y, q, None, WHITE, 4)


smaller(0.7, "chalk_door", "bricks")


@draw("chalk_mind", 330, 120, worn=0.8)
def _(c):
    c.text(150, 38, "somebody is", "hand", 48, WHITE).text(150, 86, "looking at you", "hand", 48, WHITE)
    for x in (288, 312):
        c.circ(x, 60, 10, None, WHITE, 4).circ(x + 2, 62, 3, WHITE)


@draw("mat", 270, 110, "#7d6a4a", 5, scuff=0.35)
def _(c):
    c.rr(9, 9, 261, 101, 3, None, "#3c2f22", 5).text(135, 38, "WIPE YOUR", "sten", 30, "#2e241a", fit=180).text(135, 71, "CORNERS", "sten", 34, "#2e241a", fit=180)


@draw("unclaimed", 470, 96, "#23294f", 6, scuff=0.5)
def _(c):
    c.text(235, 38, "PARCELS NOBODY COLLECTS", "bar", 44, CREAM, fit=440).text(235, 76, "collect here", "hand", 30, GOLD)


@draw("fizz_front", 260, 330, "#1c9f95", 8, scuff=0.15)
def _(c):
    r = random.Random(3)
    for i in range(34):
        x, y, q = r.uniform(8, 252), r.uniform(100, 322), r.uniform(4, 20)
        c.circ(x, y, q, "#4fc9ba").circ(x - q * 0.3, y - q * 0.3, q * 0.3, "#c9f3ea")
    c.text(130, 58, "Fizz", "show", 100, WHITE, fit=210, turn=8).text(130, 236, "OPENS", "mono", 40, INK, fit=180).text(130, 276, "ITSELF", "mono", 40, INK, fit=180)


# --- shop signs --------------------------------------------------------------------------------------------------------------------------------
def fascia(name, w, h, bg, line, fn, scuff=0.35):
    @draw(name, w, h, bg, 5, scuff=scuff)
    def _(c):
        if line:
            c.rr(8, 8, w - 8, h - 8, 4, None, line, 3)
        fn(c, w, h)


fascia("shop_noodle", 640, 118, "#7d2030", None, lambda c, w, h: c.rect(0, 0, w, 9, GOLD).rect(0, h - 9, w, h, GOLD).text(w / 2, 48, "THE LONG NOODLE", "bun", 62, "#ffe9b8", fit=580)
       .line([(24 + i * 6, 92 + math.sin(i * 0.55) * 7) for i in range(100)], GOLD, 4))
fascia("shop_sock", 600, 112, "#f3dfc4", None, lambda c, w, h: c.text(w / 2, 46, "The Other Sock", "show", 70, "#a02c5a", fit=540).text(w / 2, 93, "SINGLES ONLY. NO QUESTIONS.", "bar", 27, "#5a2a56", space=2))
fascia("shop_clock", 520, 116, "#2a1a14", "#caa050", lambda c, w, h: c.text(w / 2, 46, "SECOND HAND", "type", 60, "#f0d49a", fit=460).text(w / 2, 89, "clocks mended while you age", "hand", 33, "#f0d49a", fit=440))
fascia("shop_grind", 660, 116, "#f2dcb0", "#8f2f28", lambda c, w, h: scissors(c.text(w / 2 + 40, 47, "SNIP & DAUGHTERS", "mono", 50, "#8f2f28", fit=500).text(w / 2 + 40, 91, "GRINDERS. SHARP SINCE TUESDAY.", "bar", 29, INK, space=2), 62, 64, 84, "#8f2f28", "#f2dcb0", 22))
fascia("shop_print", 560, 110, "#f4f0e4", None, lambda c, w, h: c.rect(0, 0, 14, h, "#12b5d6").rect(14, 0, 28, h, "#e0408f").rect(28, 0, 42, h, "#f0c020").rect(42, 0, 56, h, INK).text(w / 2 + 28, 44, "THE EVENING SCRAP", "type", 52, INK, fit=460).text(w / 2 + 28, 86, "yesterday's news, tomorrow", "hand", 32, INK))
fascia("shop_env", 600, 104, "#c9d8e2", None, lambda c, w, h: c.text(w / 2, 40, "Lickwell's Envelopes", "show", 56, "#33507a", fit=540).text(w / 2, 82, "ALL SIZES. ONE FLAVOUR.", "bar", 27, "#33507a", space=2), 0.95)
fascia("shop_box", 420, 110, "#8c2447", "#ffd98a", lambda c, w, h: c.text(w / 2, 45, "BOX OFFICE", "bun", 52, "#ffe7b0", fit=370).text(w / 2, 86, "it is a box", "hand", 31, "#ffe7b0"))


@draw("bank_name", 720, 100, worn=0.10)
def _(c):
    c.text(360, 52, "FIRST BANK OF TAPE", "type", 84, "#7a5320", fit=700)


@draw("bank_motto", 430, 60, worn=0.15)
def _(c):
    c.text(215, 31, "your savings stick with us", "hand", 44, "#7a5320", fit=415)


@draw("bank_poster", 270, 370, "#1f6f78", 3, scuff=0.5)
def _(c):
    c.circ(135, 150, 92, "#e9c98a").circ(135, 150, 92, None, "#caa056", 8).circ(135, 150, 54, "#1f6f78").circ(135, 150, 54, None, "#a87a3c", 9).poly([(135, 242), (252, 242), (262, 232), (252, 222), (135, 222)], "#e9c98a")
    c.text(135, 36, "OPEN AN", "bar", 34, CREAM, space=3).text(135, 288, "ACCOUNT", "mono", 40, CREAM, fit=236).text(135, 332, "(find the end first)", "hand", 28, "#ffe08a")


@draw("on_foot", 260, 200, "#fbf4e0", 3, scuff=0.35)
def _(c):
    c.text(130, 34, "NOTICE", "sten", 40, RED).text(130, 82, "Our largest pair", "hand", 32, INK).text(130, 114, "has left.", "hand", 32, INK).text(130, 158, "ON FOOT.", "hand", 44, RED)


@draw("closed", 260, 190, "#f7f0dc", 3, scuff=0.35)
def _(c):
    c.text(130, 38, "CLOSED", "sten", 56, INK, fit=210).text(130, 84, "for good.", "hand", 34, INK).text(130, 126, "We have licked", "hand", 30, "#4a5a80").text(130, 156, "the last one.", "hand", 30, "#4a5a80")


@draw("menu_long", 240, 330, "#fff3d2", 3, scuff=0.4)
def _(c):
    c.rect(0, 0, 240, 50, "#7d2030").text(120, 27, "TONIGHT", "bun", 32, "#ffe08a")
    for i, (a, b) in enumerate((("one noodle", "3 m"), ("one noodle", "9 m"), ("one noodle", "40 m"), ("soup, folded", "7"), ("the end", "sold out"))):
        y = 82 + i * 46
        c.text(16, y, a, "hand", 31, INK, "lm").text(226, y, b, "bar", 27, "#a02c2c", "rm").line([(16, y + 20), (226, y + 20)], "#dcc79a", 2, False)
    c.text(120, 312, "please do not cut it", "hand", 22, "#7a5a3a")


@draw("front_page", 320, 430, "#efe9da", 0, scuff=0.2)
def _(c):
    c.text(160, 28, "The Evening Scrap", "show", 38, INK, fit=296).rect(12, 50, 308, 53, INK)
    c.text(160, 84, "LETTERS LOOSE", "mono", 40, INK, fit=296).text(160, 116, "in Loading Street", "type", 26, INK)
    c.rect(12, 138, 200, 270, "#3a4570").moon(106, 204, 46)
    small(c, 212, 306, 140, 13, 10.4, seed=2)
    small(c, 12, 104, 284, 13, 10.6, seed=3)
    small(c, 114, 206, 284, 13, 10.6, seed=4)
    c.rect(216, 288, 308, 420, "#e0408f").text(262, 330, "BUY", "mono", 34, WHITE).text(262, 372, "GLUE", "mono", 32, "#f0e020", fit=84)


smaller(0.8, "front_page")


@draw("programme", 300, 400, "#2b1740", 6, scuff=0.3)
def _(c):
    c.rr(10, 10, 290, 390, 5, None, "#ffd98a", 4).text(150, 52, "TONIGHT", "bun", 40, "#ffd98a", fit=240)
    for i, (a, b) in enumerate((("The Sea", "a tragedy"), ("The Sea", "again, with fish"), ("The Sea", "by popular request"))):
        y = 116 + i * 82
        c.text(150, y, a, "show", 46, WHITE).text(150, y + 34, b, "hand", 27, "#e3b8ff")
    c.text(150, 360, "bring a towel", "hand", 30, "#ffd98a")


# --- the street ------------------------------------------------------------------------------------------------------------------------------------
@draw("road_closed", 800, 176, "#f2b32a", 8, scuff=0.7)
def _(c):
    c.rr(10, 10, 790, 166, 5, None, INK, 7).text(400, 90, "ROAD CLOSED", "sten", 142, INK, fit=720)


@draw("closed_why", 330, 110, "#f7f0dc", 3, scuff=0.4)
def _(c):
    c.text(165, 34, "due to post", "hand", 48, INK).text(165, 80, "(all of it)", "hand", 40, "#8a2c3a")


@draw("mind_lorries", 400, 270, "#f2b32a", 10, scuff=0.7)
def _(c):
    c.rr(9, 9, 391, 261, 6, None, INK, 6).text(200, 58, "MIND THE", "bar", 60, INK, space=4).text(200, 126, "LORRIES", "mono", 72, INK, fit=350)
    c.rr(44, 176, 178, 232, 4, INK).rr(184, 192, 236, 232, 6, INK).rect(208, 198, 230, 212, "#f2b32a")
    for x in (74, 152, 210):
        c.circ(x, 234, 15, INK).circ(x, 234, 6, "#f2b32a")
    c.text(314, 194, "they do", "hand", 34, INK).text(314, 226, "not mind", "hand", 34, INK)


@draw("clearance", 210, 210, WHITE, 105, scuff=0.3)
def _(c):
    c.circ(105, 105, 101, None, "#c0392f", 20).text(105, 92, "4 m", "bar", 78, INK).text(105, 146, "or duck", "hand", 34, INK)


@draw("timetable", 250, 350, "#fdfbf2", 3, scuff=0.3)
def _(c):
    c.rect(0, 0, 250, 54, TEAL).text(125, 28, "NIGHT BUS", "bar", 44, WHITE, fit=220)
    for i, (a, b) in enumerate((("41", "soon"), ("41", "sooner or later"), ("7", "ask the 41"), ("N", "never"), ("M", "to the Moon: walk"))):
        y = 86 + i * 44
        c.rr(12, y - 16, 48, y + 16, 5, (CORAL, CORAL, MUST, INK, NAVY)[i]).text(30, y + 1, a, "bar", 27, WHITE).text(60, y, b, "hand", 29, INK, "lm", fit=180)
    c.text(125, 312, "we promise nothing", "type", 21, INK, fit=226).text(125, 334, "and keep it", "type", 21, INK)


@draw("led_bus", 460, 92)
def _(c):
    c.text(230, 50, "41   SOON-ISH", "bar", 108, "#ffb02a", fit=440)


for nm, bg, fg, rows in (
        ("c_echo", "#f6eeda", "#8f2f28", (("1 ECHO", "mono", 50), ("do not open", "hand", 32), ("(open) (open)", "hand", 27))),
        ("c_tuesday", "#cfe3dc", "#1f5f58", (("SPARE", "bar", 44), ("TUESDAYS", "mono", 48))),
        ("c_long", "#f6eeda", "#33406e", (("A LONG STORY", "mono", 50), ("this side is the beginning", "hand", 32))),
        ("c_noodle", "#f2c24e", "#7d2030", (("NOODLE", "bun", 54), ("one. 400 m. coiled.", "hand", 33))),
        ("c_piano", "#e9dfc8", "#2a2440", (("PIANO", "mono", 58), ("(probably)", "hand", 36))),
        ("c_not", "#e9dfc8", "#2a2440", (("NOT THE", "bar", 44), ("PIANO", "mono", 52))),
        ("c_left", "#e6b9ae", "#7a2430", (("SCISSORS", "mono", 46), ("left-handed", "hand", 34), ("do not run with crate", "hand", 27))),
        ("c_thunder", "#c3cfe6", "#2f3a78", (("THUNDER", "mono", 50), ("1 dozen, small", "hand", 34)))):
    @draw(nm, 290, 160, bg, 4, scuff=0.45)
    def _(c, fg=fg, rows=rows):
        c.rr(7, 7, 283, 153, 3, None, fg, 3)
        h = sum(q[2] for q in rows) + 8 * (len(rows) - 1)
        y = 80 - h / 2
        for t, f, s in rows:
            c.text(145, y + s / 2, t, f, s, fg, fit=254)
            y += s + 8


@draw("big_letter", 640, 256, "#f6ecd4", 3, scuff=0.35)
def _(c):
    for i in range(32):
        x = -12 + i * 22
        for y in (0, 240):
            c.poly([(x, y + 16), (x + 11, y + 16), (x + 26, y), (x + 15, y)], RED if i % 2 else BLUE)
    c.text(250, 108, "To you", "hand", 92, INK).text(262, 176, "wherever you are", "hand", 50, INK).line([(110, 206), (408, 202)], INK, 4)
    c.rect(508, 32, 606, 148, WHITE).rect(516, 40, 598, 140, "#2b3a86").moon(557, 90, 32)
    c.circ(500, 128, 46, None, "#3a3560", 5).text(500, 118, "LAST", "bar", 22, "#3a3560").text(500, 140, "WEEK", "bar", 22, "#3a3560")
    for k in range(4):
        c.line([(388 + i * 5, 56 + k * 18 + math.sin(i * 0.6) * 5) for i in range(14)], "#3a3560", 4)


@draw("tape_label", 190, 190)
def _(c):
    c.circ(95, 95, 93, TEAL).circ(95, 95, 93, None, CREAM, 5).text(95, 62, "STICKS", "mono", 34, CREAM, fit=140).text(95, 128, "100 m of", "hand", 25, CREAM).text(95, 152, "holding on", "hand", 25, CREAM)


@draw("hazard", 512, 52, "#f0b429", 0, scuff=0.8)
def _(c):
    for i in range(-1, 9):
        x = i * 64
        c.poly([(x, 52), (x + 32, 52), (x + 74, 0), (x + 42, 0)], "#1d1a2c")


@draw("worn_yellow", 512, 40, worn=0.75)
def _(c):
    c.rect(0, 5, 512, 35, "#f2b83a")


@draw("worn_white", 512, 64, worn=0.62)
def _(c):
    c.rect(0, 6, 512, 58, "#efe4cc")


@draw("tyres", 512, 80, worn=0.8)
def _(c):
    for i in range(42):
        x = i * 12.4
        for y in (4, 44):
            c.poly([(x, y), (x + 7, y), (x + 13, y + 16), (x + 6, y + 16)], "#1c1830").poly([(x + 6, y + 17), (x + 13, y + 17), (x + 7, y + 32), (x, y + 32)], "#1c1830")


def _clear(name, w, h, tint, veil, streaks, seed=1):
    """Cellophane: a thin veil and a few long lights in it. Drawn by hand, because it needs half-clear ink."""
    @draw(name, w, h)
    def _(c):
        im = Image.new("RGBA", c.im.size, (*tint, veil))
        d = ImageDraw.Draw(im)
        W, H = im.size
        for x, k, a in streaks:
            x0 = x * W
            d.polygon([(x0, H), (x0 + k * W, H), (x0 + k * W + H * 0.42, 0), (x0 + H * 0.42, 0)], fill=(255, 255, 255, a))
        im = im.filter(ImageFilter.GaussianBlur(1.6 * SS))
        c.im.alpha_composite(im)


_clear("glass", 250, 250, (196, 226, 240), 20, ((-0.30, 0.10, 92), (-0.15, 0.04, 70), (0.42, 0.16, 58), (0.62, 0.03, 80)))
_clear("cello", 100, 560, (176, 222, 236), 84, ((-1.9, 0.18, 120), (-1.2, 0.35, 70), (-0.2, 0.12, 130), (0.3, 0.30, 60)))
smaller(0.6, "glass", "cello")                                # nothing in them but soft light
smaller(0.8, "big_letter", "night_post", "road_closed", "mind_lorries", "programme")
smaller(0.9, "shop_noodle", "shop_sock", "shop_clock", "shop_grind", "shop_print", "shop_env", "shop_box", "bank_name", "timetable", "poster_soap", "poster_glove")
