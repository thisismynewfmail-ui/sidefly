"""Prints of No. 41, the roof and the plaza: a party's paperwork, warnings on roofs, and the stamps, posters and plaques of an opera house for post."""
from printing import *
import printing

take("fragile", "this_way_up", "barcode", "postmark", "disc_a", "mouth_grin", "mouth_ooh")
house("env_a", "env_b", "env_c", "stamp_here", "mind_scissors", "too_late", "drip", "chalk_this_way")

def draw(name, w, h, bg=None, round_=0, k=1.0, **finish):
    """Drawn in comfortable numbers, printed k times that size: a clock ten metres across is never seen from near."""
    def deco(fn):
        a = printing._run(name, fn, w, h, bg, round_, finish)
        printing._want.append((name, resize(a, k) if k != 1.0 else a))
        return fn
    return deco


def sm(pts, times=2):
    """Corners cut off twice: a curve."""
    for _ in range(times):
        pts = [q for a, b in zip(pts, pts[1:] + pts[:1]) for q in ((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))]
    return pts


MID, PLUM_, SAND_, ROSE_, TEAL_, MUST_ = "#232c62", "#4e2a5c", "#e4c99a", "#c8606f", "#2f9aa0", "#dba53a"


def frame(c, w, h, m, col, width=4, gap=0):
    c.rect(m, m, w - m, h - m, None, col, width)
    if gap:
        c.rect(m + gap, m + gap, w - m - gap, h - m - gap, None, col, width * 0.4)


def perforated(c, w, h, bg, r=6.5):
    """The white rim of a stamp with its teeth, and the picture's ground."""
    c.rect(r, r, w - r, h - r, "#f4ead2")
    nx, ny = round((w - 2 * r) / (r * 2.6)), round((h - 2 * r) / (r * 2.6))
    for i in range(nx + 1):
        for y in (r, h - r):
            c.circ(r + (w - 2 * r) * i / nx, y, r * 0.86, "#f4ead2")
    for i in range(ny + 1):
        for x in (r, w - r):
            c.circ(x, r + (h - 2 * r) * i / ny, r * 0.86, "#f4ead2")
    c.rect(22, 22, w - 22, h - 22, bg)


# --- No. 41 ------------------------------------------------------------------------------------------------------------------------------
@draw("wall_rose", 440, 440)
def _(c):
    """Damask, if one does not look too closely: letters, party hats and balloons."""
    hi, lo = "#e3a3a0", "#a34c5e"
    for ox, oy, flip in ((110, 110, 1), (330, 330, 1), (330, 110, -1), (110, 330, -1)):
        if flip > 0:                                        # an envelope with leaves
            c.rr(ox - 40, oy - 26, ox + 40, oy + 28, 6, None, hi, 5).line([(ox - 38, oy - 24), (ox, oy + 8), (ox + 38, oy - 24)], hi, 4)
            for s in (-1, 1):
                for k in range(3):
                    a = math.radians(90 + s * (24 + 34 * k))
                    x, y = ox + math.cos(a) * (74 - 6 * k), oy - math.sin(a) * (74 - 6 * k)
                    c.line([(ox + math.cos(a) * 44, oy - math.sin(a) * 42), (x, y)], hi, 4).circ(x, y, 9 - k, hi)
                    y2 = oy + math.sin(a) * (74 - 6 * k)
                    c.line([(ox + math.cos(a) * 44, oy + math.sin(a) * 42), (x, y2)], lo, 4).circ(x, y2, 7, lo)
        else:                                                # a paper hat over two balloons
            c.poly([(ox, oy - 76), (ox + 32, oy + 4), (ox - 32, oy + 4)], hi).circ(ox, oy - 80, 10, hi)
            c.line([(ox - 24, oy - 16), (ox + 24, oy - 16)], ROSE_, 5, False).line([(ox - 15, oy - 38), (ox + 15, oy - 38)], ROSE_, 5, False)
            for s in (-1, 1):
                c.circ(ox + s * 30, oy + 40, 17, lo, ry=21).line([(ox + s * 30, oy + 61), (ox + s * 12, oy + 92)], lo, 3.5)
    for x, y in ((0, 0), (220, 220), (440, 0), (0, 440), (440, 440), (220, 0), (0, 220), (440, 220), (220, 440)):
        c.star(x, y, 13, lo, 4, 0.34)


@draw("party_up", 620, 330, "#f5e8cb", 6, k=0.8, scuff=0.35)
def _(c):
    frame(c, 620, 330, 16, MUST_, 7)
    for i, ch in enumerate("PARTY"):
        c.text(96 + i * 84, 104 + (-9 if i % 2 else 5), ch, "show", 118, (RED, BLUE, MINT, VIOLET, ORANGE)[i], turn=(-6, 4, -3, 6, -4)[i])
    c.text(258, 222, "UPSTAIRS!", "show", 88, INK, fit=420)
    c.line([(500, 252), (548, 246), (560, 190), (556, 92)], RED, 17).line([(516, 138), (556, 84), (594, 142)], RED, 17)
    c.text(250, 288, "(yes, you)", "hand", 36, "#7a6a86")


for _nm, _s, _col, _t in (("say_came", "you came!", BLUE, -3), ("say_steps", "nearly there", VIOLET, 2), ("say_cake", "we have cake", RED, -2)):
    def _say(c, s=_s, col=_col, t=_t):
        c.poly([(8, 14), (322, 6), (326, 122), (4, 130)], "#f5e8cb")
        c.text(165, 58, s, "hand", 62, col, fit=280, turn=t).line([(60, 102), (110, 96), (170, 103), (262, 95)], col, 5)
    draw(_nm, 330, 136, scuff=0.25)(_say)


@draw("mirror_note", 440, 250, k=0.75)
def _(c):
    c.text(220, 58, "you look", "hand", 78, "#d2215a", turn=4).text(220, 134, "lovely", "hand", 104, "#d2215a", turn=4)
    c.text(214, 210, "go on in", "hand", 56, "#d2215a", turn=3).line([(330, 214), (398, 206)], "#d2215a", 7).line([(374, 188), (402, 206), (380, 228)], "#d2215a", 7)


@draw("hats_card", 330, 190, "#f5e8cb", 5, scuff=0.3)
def _(c):
    c.text(165, 46, "HATS", "show", 62, RED).text(165, 102, "one each, please", "hand", 40, INK, fit=290).text(165, 150, "(20 left of 20)", "hand", 34, "#8a7a98")


@draw("guests", 600, 430, k=0.78)
def _(c):
    """Chalk on slate: the arithmetic of the evening."""
    w = "#f1efe6"
    c.text(300, 46, "TONIGHT", "hand", 66, "#ffd977").line([(170, 82), (430, 78)], "#ffd977", 5)
    for i, (a, b, col) in enumerate((("invited", "20", w), ("said yes", "0", w), ("said no", "0", w), ("said maybe", "0", w))):
        y = 130 + i * 58
        c.text(60, y, a, "hand", 50, col, "lm").text(520, y, b, "hand", 56, col, "rm")
        for k in range(14):
            x = 60 + 30 * 8 + k * 14
            if x < 440:
                c.circ(x, y + 14, 2.4, "#9aa7a8")
    c.text(300, 382, "any minute now", "hand", 58, "#ff9fb8").line([(120, 414), (480, 408)], "#ff9fb8", 4)


@draw("pin_game", 400, 560, SAND_, 4, k=0.75, scuff=0.5)
def _(c):
    c.text(200, 44, "PIN THE STAMP", "mono", 40, INK, fit=350).text(200, 88, "ON THE LETTER", "mono", 40, INK, fit=350)
    c.rr(40, 150, 360, 372, 6, "#f8f0dc", "#8a6a45", 4).line([(44, 154), (200, 280), (356, 154)], "#cbb48c", 4)
    c.rect(286, 168, 342, 236, None, "#b9a27c", 3)                                      # where it should have gone
    c.text(314, 202, "here", "hand", 24, "#b9a27c")
    for x, y, t in ((86, 452, "19:00"), (240, 420, "21:30"), (150, 500, "again"), (326, 486, "0:15")):
        c.circ(x, y, 6, RED).text(x + 4, y + 22, t, "hand", 24, "#7a5a4a")
    c.text(200, 540, "one player so far", "hand", 27, INK)


@draw("present_card", 360, 220, "#f8f0dc", 10, scuff=0.2)
def _(c):
    c.circ(32, 110, 11, "#7a5a3a").circ(32, 110, 20, None, RED, 5)
    c.text(198, 60, "for", "hand", 50, INK).text(202, 122, "WHOEVER", "show", 62, RED, fit=280).text(204, 178, "comes", "hand", 58, INK)


for _i, _s in enumerate(("whoever", "a friend", "his friend", "the postman?", "YOU")):
    def _place(c, s=_s):
        c.rect(4, 4, 166, 72, None, MUST_, 4).text(85, 38, s, "hand", 38, INK, fit=140)
    draw("place_%d" % _i, 170, 76, "#f8f0dc", 3)(_place)


@draw("gift", 320, 320, "#2f9aa0")
def _(c):
    """Gift paper. It is a pity about it."""
    for i in range(-4, 9):
        c.poly([(i * 80, 0), (i * 80 + 36, 0), (i * 80 + 36 + 320, 320), (i * 80 + 320, 320)], "#38aeb0")
    for i in range(4):
        for j in range(4):
            x, y = 40 + i * 80, 40 + j * 80
            if (i + j) % 2:
                c.star(x, y, 25, "#ffd76a", 5, 0.45)
            else:
                c.circ(x, y, 17, "#f6e7c6").circ(x, y, 9, "#e2566c")


@draw("letters_plate", 420, 104, "#c99a3f", 8, scuff=0.2)
def _(c):
    c.rr(8, 8, 412, 96, 6, None, "#6d4a1c", 4).text(210, 54, "LETTERS", "type", 66, "#4a3014", fit=330, space=8)


@draw("no_post", 210, 260, "#f8f0dc", 3, scuff=0.3)
def _(c):
    c.rect(0, 0, 210, 58, RED).text(105, 30, "TODAY", "bar", 42, WHITE).text(105, 126, "no post", "hand", 56, INK, fit=180).text(105, 186, "same as", "hand", 32, "#8a7a98").text(105, 218, "yesterday", "hand", 32, "#8a7a98")


@draw("notes", 260, 190, "#f8f0dc", 2, scuff=0.2)
def _(c):
    c.text(130, 26, "Happy Birthday", "show", 25, INK).text(130, 48, "for one finger", "hand", 20, INK)
    r = random.Random(2)
    for k in range(3):
        y = 72 + k * 38
        for i in range(5):
            c.line([(18, y + i * 5), (242, y + i * 5)], INK, 1.3, False)
        for i in range(9):
            x, n = 34 + i * 24, y + r.choice((2, 7, 12, 17))
            c.circ(x, n, 4.4, INK, ry=3.4).line([(x + 4, n), (x + 4, n - 18)], INK, 1.8, False)


# --- the roof ------------------------------------------------------------------------------------------------------------------------------------
@draw("not_a_floor", 860, 170, k=0.66, worn=0.5)
def _(c):
    c.text(430, 90, "NOT A FLOOR", "sten", 178, "#e9d9b4", fit=820)


@draw("sign_label", 420, 250, "#c7ccd6", 8, k=0.72, scuff=0.35)
def _(c):
    c.rr(8, 8, 412, 242, 5, None, INK, 4).rect(8, 8, 412, 58, INK).text(210, 34, "GREAT SIGN No. 1", "bar", 38, "#e9edf5", fit=370)
    for i, (a, b) in enumerate((("height", "30 m, if standing"), ("weight", "no idea"), ("bulbs", "many"), ("may be used as a bridge", "NO"))):
        c.text(24, 86 + i * 42, a, "semi", 27, INK, "lm").text(396, 86 + i * 42, b, "hand", 30, "#8d2c32" if i == 3 else INK, "rm")


@draw("thin_ice", 330, 230, MUST_, 8, scuff=0.6)
def _(c):
    frame(c, 330, 230, 10, INK, 6)
    c.text(165, 58, "MIND THE ROOF", "bar", 50, INK, fit=280).text(165, 116, "it is two sheets", "hand", 40, INK).text(165, 156, "and a bit of hope", "hand", 40, INK).text(165, 200, "- the caretaker", "hand", 26, "#6b4a1a")


@draw("bridge", 330, 210, "#f0dfb8", 5, k=0.85, scuff=0.5)
def _(c):
    frame(c, 330, 210, 10, MID, 5)
    c.text(165, 58, "BRIDGE", "show", 68, MID, fit=280).text(165, 114, "is planned", "hand", 46, "#8d2c32").text(165, 158, "please wait here", "hand", 34, INK)
    c.poly([(230, 178), (276, 178), (276, 170), (304, 184), (276, 198), (276, 190), (230, 190)], MID)


@draw("reel_label", 420, 420, k=0.92)
def _(c):
    c.circ(210, 210, 204, "#efdcae").circ(210, 210, 204, None, "#8d2c32", 10).circ(210, 210, 176, None, "#8d2c32", 3)
    c.text(210, 86, "NIGHT THREAD", "show", 46, "#8d2c32", fit=250).text(210, 324, "40", "show", 76, "#8d2c32").text(210, 376, "200 m, or water", "hand", 30, INK)
    c.circ(210, 206, 66, INK).circ(210, 206, 66, None, "#c99a3f", 6)


@draw("loft_sign", 330, 150, "#f5e8cb", 4, scuff=0.4)
def _(c):
    c.text(165, 48, "CRANES", "show", 60, BLUE, fit=280).text(165, 108, "please knock softly", "hand", 36, INK, fit=290)


@draw("scope_card", 270, 190, "#f5e8cb", 4, scuff=0.4)
def _(c):
    c.moon(58, 60, 38).text(178, 44, "MOON", "show", 54, INK, fit=150).text(176, 92, "one look: free", "hand", 28, INK, fit=160).text(135, 148, "she looks back", "hand", 38, RED)


@draw("chads", 420, 420, k=0.72)
def _(c):
    """What a hole punch leaves behind: the gravel of these roofs, and confetti where there is a party."""
    r = random.Random(11)
    for i in range(170):
        c.circ(r.uniform(10, 410), r.uniform(10, 410), r.uniform(5, 8.5), r.choice(("#e8dcc0", "#cdbf9f", "#b9a88c", "#f0e6cf", "#9fb0c8", "#d9a59c", "#a79a86")), ry=r.uniform(3.5, 8))


@draw("confetti", 420, 420, k=0.72)
def _(c):
    r = random.Random(5)
    for i in range(120):
        x, y, a, w, h = r.uniform(14, 406), r.uniform(14, 406), r.uniform(0, 3.1), r.uniform(6, 11), r.uniform(4, 7)
        k, s = math.cos(a), math.sin(a)
        c.poly([(x + u * k - v * s, y + u * s + v * k) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))], r.choice(("#f3b21d", "#e2566c", "#2fb5a5", "#4a78d0", "#8b4fe0", "#f8f0dc")))


# --- the plaza: ten stamps nobody could afford ------------------------------------------------------------------------------------------------------
def stamp(name, bg, words, value, ink="#f4ead2"):
    def deco(fn):
        def go(c):
            perforated(c, 270, 330, bg)
            fn(c)
            c.text(135, 288, words, "bar", 25, ink, fit=214, space=1).text(238, 48, value, "show", 38, ink, "rm")
        draw(name, 270, 330, k=0.63, scuff=0.22)(go)
        return fn
    return deco


@stamp("st_cap", MID, "FOUR WINKS", "4")
def _(c):
    c.moon(130, 178, 74).poly([(66, 140), (196, 128), (222, 66)], "#c8606f").circ(222, 64, 13, "#f4ead2").line([(62, 146), (200, 132)], "#f4ead2", 17)


@stamp("st_crane", "#c8606f", "FIRST CLASS (FOLDED)", "7")
def _(c):
    w, s = "#f8f5ee", "#e9cfc4"
    c.poly([(135, 190), (60, 84), (120, 200)], w).poly([(135, 190), (214, 92), (150, 204)], s).poly([(120, 200), (150, 204), (135, 246), (104, 226)], w)
    c.poly([(150, 204), (226, 214), (138, 236)], s).poly([(112, 214), (58, 170), (44, 188), (60, 184), (106, 232)], w)


@stamp("st_snail", "#2f8f86", "EXPRESS", "9")
def _(c):
    c.poly(sm([(40, 244), (60, 226), (190, 226), (214, 190), (232, 196), (228, 236), (206, 250), (44, 250)]), "#e8c07a")
    c.circ(126, 176, 62, "#d9643c")
    for r_, a0 in ((62, 0), (44, 20), (27, 60)):
        c.arc(126, 176, r_ - 6, a0 + 20, a0 + 330, "#7c2f22", 8)
    for x in (216, 234):
        c.line([(x, 196), (x + 6, 160)], "#e8c07a", 6).circ(x + 6, 156, 9, "#f8f5ee").circ(x + 8, 156, 4, INK)
    c.rr(98, 96, 158, 132, 3, "#f8f5ee").line([(100, 98), (128, 118), (156, 98)], "#a99a7c", 3)


@stamp("st_wings", "#4a78c8", "RETURNED BY ITSELF", "2")
def _(c):
    for s in (-1, 1):
        for k in range(4):
            c.poly([(135 + s * 40, 176 + k * 6), (135 + s * (112 - k * 14), 112 + k * 28), (135 + s * (100 - k * 16), 136 + k * 27), (135 + s * 40, 194 + k * 6)], ("#f8f5ee", "#dfe6f2")[k % 2])
    c.rr(80, 138, 190, 216, 5, "#f4e6c8").line([(84, 142), (135, 186), (186, 142)], "#b89c6a", 5).circ(135, 186, 15, "#c8303a")


@stamp("st_lion", "#c98f30", "THE GUARD", "5", INK)
def _(c):
    for i in range(16):
        a = math.tau * i / 16
        c.poly([(135 + math.cos(a - 0.2) * 52, 160 + math.sin(a - 0.2) * 52), (135 + math.cos(a) * 88, 160 + math.sin(a) * 88), (135 + math.cos(a + 0.2) * 52, 160 + math.sin(a + 0.2) * 52)], "#8d3a24" if i % 2 else "#a8482c")
    c.circ(135, 160, 56, "#eccb86")
    for s in (-1, 1):
        c.circ(135 + s * 22, 148, 11, WHITE).circ(135 + s * 20, 149, 5.5, INK)
    c.rr(96, 178, 174, 194, 6, "#8f98ab").rr(96, 200, 174, 212, 5, "#6d7488").poly([(122, 164), (148, 164), (135, 178)], INK)


@stamp("st_tea", "#6b3a72", "WAITING", "3 h")
def _(c):
    c.rr(70, 172, 176, 244, 18, "#f4ead2").arc(182, 204, 24, -90, 90, "#f4ead2", 10).rr(56, 244, 192, 254, 5, "#d9c49c").rect(70, 196, 176, 206, "#c8606f")
    for k in range(3):
        c.line([(98 + k * 26 + math.sin(i * 0.7 + k) * 7, 160 - i * 8) for i in range(9)], "#c9a9cf", 6)


@stamp("st_hand", "#e0b04c", "HANDED OVER", "1", INK)
def _(c):
    c.poly([(40, 236), (40, 168), (112, 150), (196, 166), (200, 180), (150, 184), (204, 190), (204, 204), (152, 206), (194, 214), (190, 228), (120, 244)], "#f0c9a0")
    c.rect(30, 158, 62, 246, BLUE)
    c.poly([(150, 90), (236, 116), (212, 186), (128, 160)], "#f8f5ee").line([(152, 94), (176, 142), (232, 120)], "#a99a7c", 4)


@stamp("st_house", "#28405f", "NO. 41, WAITING", "20")
def _(c):
    c.rect(84, 130, 186, 250, "#c8606f").poly([(70, 134), (135, 76), (200, 134)], "#8d3a4a").rect(120, 196, 150, 250, "#5a2a34")
    for x, y in ((98, 150), (150, 150)):
        c.rect(x, y, x + 22, y + 28, "#ffd97a")
    for i, col in enumerate(("#f3b21d", "#2fb5a5", "#e8604c")):
        c.circ(40 + i * 22, 150 - i * 26, 15, col, ry=18).line([(40 + i * 22, 168 - i * 26), (84, 214)], "#f4ead2", 2)


@stamp("st_key", "#31635a", "FOUND", "8")
def _(c):
    c.circ(96, 148, 42, None, "#e8c25c", 18).line([(128, 174), (206, 238)], "#e8c25c", 18).line([(186, 222), (204, 202)], "#e8c25c", 14).line([(166, 206), (180, 190)], "#e8c25c", 14)


@stamp("st_boat", "#7fb7bd", "BY SEA, PROBABLY", "6", INK)
def _(c):
    c.poly([(54, 190), (216, 190), (186, 232), (84, 232)], "#f8f5ee").poly([(135, 82), (90, 190), (180, 190)], "#f4e3c4").poly([(135, 82), (135, 190), (180, 190)], "#dcc59c")
    for k in range(2):
        c.line([(30 + i * 10, 240 + k * 14 + math.sin(i * 0.8 + k) * 5) for i in range(22)], "#2c6f86", 6)


@draw("dial", 760, 760, k=0.56)
def _(c):
    """The Office's clock. It is always the same time by it."""
    m = 380
    c.circ(m, m, 376, "#f0dfb8").circ(m, m, 376, None, "#232c62", 14).circ(m, m, 352, None, "#232c62", 3).circ(m, m, 232, None, "#232c62", 5)
    for i in range(60):
        a = math.radians(i * 6)
        r0 = 324 if i % 5 else 306
        c.line([(m + math.cos(a) * r0, m + math.sin(a) * r0), (m + math.cos(a) * 346, m + math.sin(a) * 346)], "#232c62", 4 if i % 5 else 10, False)
    for i, s in enumerate(("LATE", "LATE", "LATER", "LATE", "LATE", "TOO LATE", "LATE", "LATE", "MUCH TOO LATE", "LATE", "LATE", "TOO LATE")):
        a = i * 30 + 30
        x, y = m + math.sin(math.radians(a)) * 270, m - math.cos(math.radians(a)) * 270
        big = i % 3 == 2
        up = -a if a <= 90 or a >= 270 else 180 - a
        words = {"MUCH TOO LATE": ("MUCH", "TOO LATE"), "TOO LATE": ("TOO", "LATE")}.get(s, (s,))
        for k, w in enumerate(words):
            dy = (k - (len(words) - 1) / 2) * 38
            t = math.radians(up)
            c.text(x + math.sin(t) * dy, y + math.cos(t) * dy, w, "show" if big else "type", 42 if big else 32, "#8d2c32" if big else "#232c62", turn=up, space=0.01)


@draw("plaque", 640, 230, k=0.75)
def _(c):
    c.text(320, 62, "THE FIRST DISPENSER", "type", 54, "#f3dc9c", fit=560).line([(120, 102), (520, 102)], "#f3dc9c", 4).text(320, 162, "IT HELD.", "show", 96, "#f3dc9c")


@draw("hours", 330, 470, "#f0dfb8", 5, k=0.8, scuff=0.3)
def _(c):
    frame(c, 330, 470, 12, MID, 5, 8)
    c.text(165, 58, "OPENING HOURS", "bar", 42, MID, fit=270)
    for i, (a, b) in enumerate((("Mon", "no"), ("Tue", "no"), ("Wed", "at lunch"), ("Thu", "no"), ("Fri", "nearly"), ("Sat", "no"), ("Night", "ring twice"))):
        c.text(38, 116 + i * 40, a, "type", 28, MID, "lm").text(292, 116 + i * 40, b, "hand", 34, "#8d2c32" if i == 6 else INK, "rm")
    c.line([(60, 392), (270, 392)], MID, 3).text(165, 428, "letters: always", "hand", 38, MID)


@draw("letters_only", 380, 110, "#c99a3f", 8, scuff=0.2)
def _(c):
    c.rr(8, 8, 372, 102, 6, None, "#5a3a14", 4).text(190, 57, "LETTERS ONLY", "type", 54, "#3f2810", fit=320)


@draw("banner_moon", 330, 820, k=0.52)
def _(c):
    """For the long cloths beside the door."""
    g = "#e3b44c"
    c.moon(165, 150, 92, "#f3dfa6", "#d9b768").arc(165, 150, 118, 0, 360, g, 5)
    for i in range(24):
        a = math.radians(i * 15)
        c.line([(165 + math.cos(a) * 126, 150 + math.sin(a) * 126), (165 + math.cos(a) * (150 if i % 2 else 140), 150 + math.sin(a) * (150 if i % 2 else 140))], g, 6)
    c.arc(150, 420, 62, 0, 360, g, 19).line([(150, 358), (56, 350)], g, 17).poly([(186, 468), (280, 430), (280, 508), (190, 490)], g).circ(50, 350, 15, g)
    for i, w in enumerate(("DEAD", "LETTER", "OFFICE")):
        c.text(165, 590 + i * 62, w, "show", 62, g, fit=250)
    for i in range(3):
        c.star(105 + i * 60, 776, 17, g)


POST = 340, 480


@draw("po_opera", *POST, "#3b1f4c", 3, k=0.84, scuff=0.55)
def _(c):
    g = "#e8bf5a"
    frame(c, *POST, 14, g, 5, 9)
    c.text(170, 58, "TONIGHT", "bar", 32, g, space=8).text(170, 104, "THE", "show", 32, CREAM).text(170, 152, "UNDELIVERED", "show", 60, CREAM, fit=286)
    c.rr(80, 208, 260, 326, 4, "#f0dfb8").line([(84, 212), (170, 282), (256, 212)], "#a98a55", 5)
    c.circ(134, 262, 11, INK).circ(206, 262, 11, INK).arc(170, 304, 22, 180, 360, INK, 5)
    c.poly([(204, 276), (212, 292), (198, 292)], "#8fc3e8").circ(205, 293, 7, "#8fc3e8")
    c.text(170, 366, "an opera in nine envelopes", "hand", 28, g, fit=280).text(170, 404, "the ending has not arrived", "hand", 25, CREAM, fit=280).text(170, 444, "BRING A HANDKERCHIEF", "bar", 23, g)


@draw("po_lick", *POST, "#e0b04c", 3, k=0.84, scuff=0.7)
def _(c):
    c.text(170, 60, "LICK", "mono", 72, INK, fit=220).text(170, 122, "RESPONSIBLY", "mono", 40, INK, fit=290)
    c.circ(170, 262, 88, "#c8303a").rect(70, 162, 270, 252, "#e0b04c").rr(108, 236, 232, 372, 60, "#e8788a").line([(170, 262), (170, 340)], "#b8485c", 6)
    c.rect(146, 300, 194, 356, "#f8f5ee").rect(152, 306, 188, 350, BLUE)
    c.text(170, 424, "a stamp is for life", "hand", 36, INK, fit=290).text(170, 456, "The Office, Dept. of Glue", "med", 20, "#6b4a1a")


@draw("po_quiet", *POST, "#28405f", 3, k=0.84, scuff=0.6)
def _(c):
    c.text(170, 62, "QUIET", "show", 84, CREAM, fit=270).text(170, 126, "LETTERS SLEEPING", "bar", 36, "#9fc4dc", fit=280)
    c.rr(60, 200, 280, 340, 6, "#f0dfb8").line([(64, 204), (170, 284), (276, 204)], "#b39a68", 5)
    for s in (-1, 1):
        c.arc(170 + s * 44, 268, 18, 10, 170, INK, 5)
    for i in range(3):
        c.text(236 + i * 26, 184 - i * 26, "z", "show", 34 + i * 12, "#9fc4dc")
    c.text(170, 396, "some since before you", "hand", 32, CREAM, fit=280).text(170, 436, "were posted", "hand", 32, CREAM)


@draw("po_held", *POST, "#b9ad92", 3, k=0.84, scuff=0.7)
def _(c):
    c.text(170, 50, "100 YEARS", "bar", 58, "#3a4f48", fit=280).text(170, 98, "OF HOLDING ON", "bar", 36, "#3a4f48", fit=280)
    o = [(50, 344), (290, 344), (290, 300), (262, 280), (238, 292), (214, 262), (186, 208), (130, 184), (76, 206), (52, 256)]
    c.poly(sm(o), "#4f7d6c").circ(134, 262, 52, "#e8c98a").circ(134, 262, 24, "#4f7d6c")
    c.line([(134, 210), (210, 196), (268, 232), (280, 282)], "#e8c98a", 9)
    c.text(170, 400, "The First Dispenser", "hand", 36, INK, fit=280).text(170, 438, "please do not pull", "hand", 30, "#8d2c32")


@draw("po_lost", *POST, "#f0dfb8", 3, k=0.84, scuff=0.5)
def _(c):
    c.text(170, 60, "LOST", "show", 92, "#8d2c32").text(170, 126, "one answer", "hand", 48, INK)
    c.rr(70, 170, 270, 296, 4, None, INK, 4)
    for i in range(9):
        c.line([(70 + i * 25, 170), (82 + i * 25, 170)], "#f0dfb8", 6, False)
    c.text(170, 234, "?", "show", 96, "#c9b48c")
    c.text(170, 336, "to a question I have", "hand", 30, INK).text(170, 366, "forgotten by now", "hand", 30, INK).text(170, 424, "REWARD: TEA", "bar", 42, "#8d2c32")


@draw("collection", 330, 170, "#f0dfb8", 6, scuff=0.35)
def _(c):
    c.rect(8, 8, 322, 50, "#8d2c32").text(165, 30, "NEXT COLLECTION", "bar", 32, CREAM, fit=280).text(165, 92, "eventually", "hand", 62, INK).text(165, 142, "it has eaten before", "hand", 27, "#7a6a86")


@draw("sleep_small", 520, 84)
def _(c):
    c.text(260, 44, "a reminder from the Night, est. always", "hand", 40, "#f3dfc0", fit=490)


@draw("guest_book", 280, 180, "#f8f0dc", 3)
def _(c):
    c.line([(140, 6), (140, 174)], "#c9b48c", 5).text(70, 32, "Guests", "show", 28, INK).text(210, 32, "Kind words", "show", 24, INK, fit=110)
    for i in range(5):
        c.line([(18, 66 + i * 24), (126, 66 + i * 24)], "#c9b48c", 2, False).line([(154, 66 + i * 24), (262, 66 + i * 24)], "#c9b48c", 2, False)
    c.text(24, 58, "me", "hand", 24, BLUE, "lm").text(160, 58, "nice cake", "hand", 22, BLUE, "lm")
