"""Prints of the Moon post: rows of letters, brass labels, the clock on the tube, what is written on stairs, floor and sky."""
from printing import *

take("stamp_moon", "par_avion")
house("env_b", "env_d", "env_e", "unknown", "too_late", "stamp_here", "postmark_big")

NIGHT, BRASS, WALNUT, SEPIA = "#17204f", "#c9973c", "#3a2418", "#4a3524"
PAPERS = ("#d3b67b", "#c5a266", "#dcc48e", "#ba9457", "#c9ab73", "#ab8751", "#c39878", "#a0a596", "#bfa67f", "#e0ca98")


# --- letters on their shelves: what one sees of a row of them is their edges -----------------------------------------------------
def _row(c, w, h, seed, slim=(5, 17), low=0.70, tabs=0.10, ties=2):
    r = random.Random(seed)
    x = 2.0
    k = 0
    while x < w - 6:
        b = min(r.uniform(*slim), w - 2 - x)
        top = h * (1 - r.uniform(low, 0.985))
        lean = r.choice((0, 0, 0, 1, -1)) * r.uniform(1, 5)
        col = r.choice(PAPERS)
        n = [int(col[i:i + 2], 16) for i in (1, 3, 5)]
        f = r.uniform(0.80, 1.04)
        col = "#%02x%02x%02x" % tuple(int(min(255, v * f)) for v in n)
        dark = "#%02x%02x%02x" % tuple(int(v * f * 0.52) for v in n)
        pale = "#%02x%02x%02x" % tuple(int(min(255, v * f * 1.16)) for v in n)
        c.poly([(x + lean, top), (x + b + lean, top + r.uniform(-2, 2)), (x + b, h), (x, h)], col)
        c.line([(x + 0.8 + lean, top + 1), (x + 0.8, h)], pale, 1.3, False)
        c.line([(x + b + lean, top + 1), (x + b, h)], dark, 2.0, False)
        what = r.random()
        if what < 0.12 and b > 7:                                  # striped rim of an airmail letter
            for i in range(int((h - top) / 9)):
                y = top + 3 + i * 9
                c.rect(x + 1.5, y, x + b - 1.5, y + 4.2, ("#a8413a", "#43608f")[i % 2])
        elif what < 0.24 and b > 8:                                 # the flap
            c.line([(x + b * 0.5 + lean, top + 4), (x + b * 0.5, h - 4)], dark, 1.0, False)
        elif what < 0.30 and b > 9:
            c.circ(x + b / 2 + lean * 0.6, top + (h - top) * 0.4, 3.6, "#933a34")
        if r.random() < tabs and k:                                 # a tab sticks out
            tw = r.uniform(16, 24)
            c.rr(x - 2 + lean, max(0, top - 13), x - 2 + tw + lean, top + 5, 3, r.choice(("#d9c08a", "#b8c0ae", "#caa08c")))
            c.text(x - 2 + tw / 2 + lean, max(6, top - 4), r.choice("ABCDEFGHKLMNPRSTW"), "semi", 12, SEPIA)
        x += b + (r.uniform(4, 16) if r.random() < 0.05 else r.uniform(0, 1.4))
        k += 1
    for i in range(ties):                                           # string holds some of them together
        a = r.uniform(0.02, 0.7) * w
        b = a + r.uniform(0.12, 0.28) * w
        y = h * r.uniform(0.50, 0.62)
        c.line([(a, y), ((a + b) / 2, y + 2.5), (b, y)], "#efe2c0", 2.4, False)
        c.line([(a, y + 3), ((a + b) / 2, y + 5.5), (b, y + 3)], "#6b4d2e", 1.4, False)


@draw("row_a", 500, 196)
def _(c):
    _row(c, 500, 196, 3)


@draw("row_b", 500, 196)
def _(c):
    _row(c, 500, 196, 8, (4, 13), 0.62, 0.05, 3)


@draw("row_c", 500, 196)
def _(c):
    _row(c, 500, 196, 21, (7, 24), 0.74, 0.14, 1)


@draw("row_d", 380, 196)
def _(c):                                                          # a loose lot: some have been taken out
    _row(c, 380, 196, 34, (6, 20), 0.55, 0.12, 0)


def _pile(c, w, h, seed, slim=(6, 15)):
    r = random.Random(seed)
    y = h - 1.0
    while y > 8:
        b = min(r.uniform(*slim), y - 2)
        x0, x1 = r.uniform(0, 0.10) * w, w * (1 - r.uniform(0, 0.10))
        col = r.choice(PAPERS)
        k = r.uniform(0.78, 1.02)
        n = [int(col[i:i + 2], 16) * k for i in (1, 3, 5)]
        hx = lambda f: "#%02x%02x%02x" % tuple(int(min(255, v * f)) for v in n)
        c.rect(x0, y - b, x1, y, hx(1))
        c.rect(x0, y - b, x1, y - b + 1.6, hx(1.18)).rect(x0, y - 2.2, x1, y, hx(0.45))
        if r.random() < 0.16:
            for i in range(int((x1 - x0) / 11)):
                c.rect(x0 + i * 11, y - b + 2, x0 + i * 11 + 5, y - 2.5, ("#a8413a", "#43608f")[i % 2])
        y -= b
    for x in (0.36, 0.64):
        c.rect(x * w - 1.5, 9, x * w + 1.5, h, "#efe2c0").rect(x * w + 1.5, 9, x * w + 3, h, "#6b4d2e")


@draw("pile_a", 270, 190)
def _(c):
    _pile(c, 270, 190, 5)


@draw("pile_b", 270, 120)
def _(c):
    _pile(c, 270, 120, 12, (8, 19))


# --- letters face to face: nobody has written such an address in years ------------------------------------------------------------------
for i, (lines, bg, ink, corner, mark) in enumerate(((("The girl", "on the 4:15"), "#dcc695", "#33406e", "stamp", "round"), (("Whoever", "finds this"), "#cdb07c", "#4a3524", "bottle", None),
                                                    (("Me,", "but later"), "#d8c9a4", "#5b3b5f", "stamp", "wave"), (("The lighthouse", "keeper"), "#c9b795", "#27405c", "stamp", "round"))):
    @draw("old_%d" % i, 300, 196, bg, 3, scuff=0.25)
    def _(c, lines=lines, ink=ink, corner=corner, mark=mark):
        c.rect(0, 0, 300, 5, "#efe0b8").rect(0, 190, 300, 196, "#a98c5c")
        c.text(96, 96, lines[0], "hand", 38, ink, "lm", fit=180).text(112, 136, lines[1], "hand", 38, ink, "lm", fit=170)
        if corner == "stamp":
            c.rect(238, 14, 284, 70, "#efe6cc").rect(243, 19, 279, 65, "#6b3a35").moon(261, 42, 13, "#ead9ae", "#c4a570", False)
        else:
            c.text(20, 28, "no stamp, sorry", "hand", 20, ink, "lm")
        if mark == "round":
            c.circ(214, 46, 30, None, "#4a4660", 3).circ(214, 46, 20, None, "#4a4660", 2).line([(196, 46), (232, 46)], "#4a4660", 2)
        elif mark == "wave":
            for k in range(4):
                c.line([(150 + j * 5, 24 + k * 13 + math.sin(j * 0.8) * 3) for j in range(17)], "#4a4660", 2.4)


# --- brass labels -------------------------------------------------------------------------------------------------------------------------
def label(name, body, small=None, w=236, h=72, hand=False):
    @draw(name, w, h, "#8d6426", 6)
    def _(c):
        c.rr(2, 2, w - 2, h - 3, 5, BRASS).rr(3, 3, w - 3, h * 0.42, 4, "#e2b659").rr(8, 8, w - 8, h - 8, 3, "#6d4b1c").rr(10, 11, w - 10, h - 9, 2, "#ead9ae")
        c.rect(10, 11, w - 10, 15, "#c7b283")
        for x in (6, w - 6):
            c.circ(x, h / 2, 3.4, "#6d4b1c").line([(x - 2, h / 2 - 1.5), (x + 2, h / 2 + 1.5)], "#f0cf7c", 1.2)
        c.text(w / 2, h / 2 + 1 if not small else 27, body, "hand" if hand else "bar", 36 if not small else 27, WALNUT, fit=w - 34)
        if small:
            c.text(w / 2, 50, small, "hand", 20, "#7b2f2a", fit=w - 34)


LABELS = {
    "any": (("BILLS", "paid in sighs"), ("CHAIN LETTERS", "broken"), ("TO WHOM IT CONCERNS", None), ("NORTH POLE", "wrong queue"), ("NO STAMP", None), ("WRONG PLANET", None),
            ("POSTCARDS: RAIN", None), ("POSTCARDS: MORE RAIN", None), ("TO MYSELF, IN TEN YEARS", None), ("ANSWERS", "without questions"), ("INVITATIONS", "yesterday"),
            ("ILLEGIBLE", "but heartfelt"), ("TO THE SEA", None), ("ONE GLOVE", None)),
    "sorry": (("SORRY, A - F", None), ("SORRY, G - Z", None), ("SORRY", "again"), ("SORRY, BUT", None), ("ABOUT THE VASE", None), ("I WAS WRONG", "1 letter"), ("IT WAS THE DOG", None)),
    "thanks": (("THANKS", "for the socks"), ("THANKS, LATE", None), ("THANKS, VERY LATE", None), ("FOR THE SOUP", None), ("TO MY OLD TEACHER", None), ("BUS DRIVER, LINE 4", None), ("FOR WAITING", None)),
    "love": (("LOVE, UNSIGNED", None), ("LOVE", "signed, torn up"), ("LOVE", "glued again"), ("YOU KNOW WHO", None), ("UPSTAIRS NEIGHBOUR", None), ("TWO TICKETS", None), ("P. S.", "the important part")),
    "moon": (("TO THE MOON", None), ("MOON", "general delivery")),
}
for kind, rows in LABELS.items():
    for i, (big_, small_) in enumerate(rows):
        label("l_%s_%d" % (kind, i), big_, small_)


@draw("gold_digits", 420, 66)
def _(c):
    for i in range(10):
        c.text(21 + i * 42, 34, str(i), "bar", 70, "#f0c55a", fit=38)


# --- boards and plates ---------------------------------------------------------------------------------------------------------------------
@draw("directory", 400, 520, NIGHT, 8, scuff=0.18)
def _(c):
    c.rr(8, 8, 392, 512, 5, None, "#d9a83f", 3).rr(15, 15, 385, 505, 3, None, "#8d6426", 2)
    c.text(200, 56, "Shelved", "show", 58, "#f0c55a", fit=330).text(200, 104, "by weight", "show", 46, "#f0c55a", fit=300)
    c.line([(46, 134), (354, 134)], "#d9a83f", 3).star(200, 134, 11, "#f0c55a")
    for i, (a, b) in enumerate((("TOP", "Love, unsigned"), ("5", "Thank you"), ("4", "Wishes"), ("3", "Invitations"), ("2", "Sorry"), ("1", "Bills"))):
        y = 172 + i * 44
        c.text(70, y, a, "bar", 34, "#f0c55a", fit=62).text(116, y, b, "semi", 35, "#efe2c0", "lm", fit=240)
        c.line([(46, y + 22), (354, y + 22)], "#3b4680", 2)
    c.text(200, 446, "The lighter the heart,", "hand", 30, "#efe2c0", fit=330).text(200, 478, "the higher the shelf.", "hand", 30, "#efe2c0", fit=330)


@draw("rules", 370, 500, "#ead9ae", 6, scuff=0.35)
def _(c):
    c.rr(10, 10, 360, 490, 4, None, WALNUT, 3)
    c.text(185, 52, "House rules", "show", 50, "#7b2f2a", fit=300).line([(60, 84), (310, 84)], WALNUT, 3)
    for i, (a, b) in enumerate((("Whisper.", "They have waited long enough."), ("No scissors.", None), ("No reading.", "(All right. One.)"), ("One letter, one sigh.", None), ("The tube takes everybody.", "Nobody pushes."))):
        y = (118, 190, 238, 312, 364)[i]
        c.circ(42, y, 15, WALNUT).text(42, y + 1, str(i + 1), "bar", 24, "#ead9ae")
        c.text(70, y, a, "bar", 32, WALNUT, "lm", fit=276)
        if b:
            c.text(70, y + 32, b, "hand", 26, "#5b3b5f", "lm", fit=276)
    c.text(185, 448, "The Management", "hand", 27, "#5b3b5f").text(185, 472, "(asleep)", "hand", 20, "#5b3b5f")


@draw("quiet", 280, 150, NIGHT, 10, scuff=0.2)
def _(c):
    c.rr(6, 6, 274, 144, 7, None, "#d9a83f", 3)
    c.text(140, 52, "Quiet, please", "show", 42, "#f0c55a", fit=230).text(140, 104, "they are only resting", "hand", 28, "#efe2c0", fit=230)


@draw("shh", 210, 250, "#ead9ae", 8, scuff=0.3)
def _(c):
    c.rr(8, 8, 202, 242, 5, None, NIGHT, 4)
    c.moon(105, 92, 62)
    c.rr(97, 92, 113, 146, 8, "#c98f62").line([(97, 126), (113, 126)], "#8a5a38", 2)
    c.text(105, 200, "SHHH", "bar", 60, NIGHT, fit=150)


@draw("reserved", 380, 120, "#8d6426", 6)
def _(c):
    c.rr(3, 3, 377, 116, 5, BRASS).rr(4, 4, 376, 50, 5, "#e2b659").rr(12, 12, 368, 108, 3, NIGHT)
    c.text(190, 40, "RESERVED", "bar", 42, "#f0c55a", space=4).text(190, 80, "for one paper plane, any day now", "hand", 28, "#efe2c0", fit=330)


def _dial(c, x, y, r, bg="#ead9ae"):
    c.circ(x, y, r, "#6d4b1c").circ(x, y, r - 3, BRASS).circ(x, y, r - 10, "#8d6426").circ(x, y, r - 13, bg)


@draw("dial_departure", 400, 400)
def _(c):
    _dial(c, 200, 200, 199, "#efe2c0")
    # four fields, from NOT YET round to NOW
    for i, (body, col, ink) in enumerate((("NOT YET", "#8e9ab8", NIGHT), ("SOON", "#5f7bb5", "#f3ead2"), ("ALMOST", "#2f4b97", "#f3ead2"), ("NOW", "#e8b440", NIGHT))):
        a = -105 + 70 * i
        pts = lambda k: [(200 + math.sin(math.radians(a - 33 + 66 * j / 14)) * k, 200 - math.cos(math.radians(a - 33 + 66 * j / 14)) * k) for j in range(15)]
        c.poly(pts(178) + pts(112)[::-1], col)
        c.text(200 + math.sin(math.radians(a)) * 146, 200 - math.cos(math.radians(a)) * 146, body, "bar", 46, ink, fit=104, turn=-a)
    for i in range(29):
        a = math.radians(-140 + 10 * i)
        c.line([(200 + math.sin(a) * 104, 200 - math.cos(a) * 104), (200 + math.sin(a) * (92 if i % 7 else 84), 200 - math.cos(a) * (92 if i % 7 else 84))], WALNUT, 3)
    c.text(200, 274, "Departure", "show", 34, NIGHT, fit=122).text(200, 310, "all letters", "hand", 26, "#5b3b5f").text(200, 336, "to the Moon", "hand", 26, "#5b3b5f")


@draw("dial_heart", 300, 300)
def _(c):
    _dial(c, 150, 150, 149)
    for i in range(41):
        a = math.radians(-100 + 5 * i)
        k = 118 if i % 5 else 108
        c.line([(150 + math.sin(a) * 128, 150 - math.cos(a) * 128), (150 + math.sin(a) * k, 150 - math.cos(a) * k)], WALNUT, 2.5 if i % 5 else 4)
    for a, body in ((-82, "FEATHER"), (-28, "LETTER"), (28, "PARCEL"), (82, "PIANO")):
        c.text(150 + math.sin(math.radians(a)) * 88, 150 - math.cos(math.radians(a)) * 88, body, "bar", 23, WALNUT, turn=-a)
    c.text(150, 200, "weight", "show", 27, "#7b2f2a").text(150, 226, "of heart", "show", 27, "#7b2f2a")
    c.poly([(150, 268), (137, 254), (140, 246), (147, 246), (150, 251), (153, 246), (160, 246), (163, 254)], "#7b2f2a")


for nm, body in (("hope", "HOPE"), ("draught", "DRAUGHT"), ("longing", "LONGING")):
    @draw("gauge_" + nm, 150, 150)
    def _(c, body=body):
        _dial(c, 75, 75, 74)
        for i in range(23):
            a = math.radians(-130 + 260 * i / 22)
            c.line([(75 + math.sin(a) * 58, 75 - math.cos(a) * 58), (75 + math.sin(a) * (50 if i % 2 else 45), 75 - math.cos(a) * (50 if i % 2 else 45))], WALNUT, 2.4)
        c.arc(75, 75, 59, -2, 40, "#a8413a", 5)
        c.text(75, 106, body, "bar", 19, WALNUT, fit=56)

for nm, body in (("thanks", "Thank you"), ("sorry", "Sorry"), ("love", "I love you")):
    @draw("name_" + nm, 440, 126, NIGHT, 12, scuff=0.16)
    def _(c, body=body):
        c.rr(6, 6, 434, 120, 9, None, "#d9a83f", 4).text(220, 62, body, "show", 88, "#f3e3b4", fit=370)
        for s in (-1, 1):
            c.circ(220 + s * 200, 63, 5, "#d9a83f")


def _book(c, w, h, seed, title, left):
    r = random.Random(seed)
    c.text(w / 2, 28, title, "show", 24, "#7b2f2a", fit=w - 60).line([(20, 46), (w - 20, 46)], SEPIA, 2)
    for i, (a, b) in enumerate(left):
        y = 70 + i * 28
        c.text(20, y, a, "hand", 21, "#27305c", "lm", fit=w * 0.44).text(w - 18, y, b, "hand", 21, "#27305c", "rm", fit=w * 0.40)
        c.line([(18, y + 13), (w - 18, y + 13)], "#b9a57a", 1)


@draw("page_l", 250, 330, "#ead9ae", 3, scuff=0.25)
def _(c):
    _book(c, 250, 330, 1, "Received", (("the last one", "9,131"), ("Aunt Ida's soup", "9,132"), ("a sigh", "9,133"), ("half a map", "9,134"), ("tin whistle", "9,135"), ("two tickets", "9,136"), ("the reply", "9,137"), ("one glove", "9,138"), ("P. S.", "9,139")))


@draw("page_r", 250, 330, "#ead9ae", 3, scuff=0.25)
def _(c):
    _book(c, 250, 330, 2, "Delivered", (("", ""),) * 7)
    c.text(125, 120, "(not yet)", "hand", 34, "#7a6a8a")


@draw("note_back", 200, 140, "#e6cf8e", 3, scuff=0.3)
def _(c):
    c.text(100, 46, "back in", "hand", 34, "#27305c").text(100, 82, "5 minutes", "hand", 38, "#27305c", fit=170).text(150, 118, "(1987)", "hand", 21, "#7b2f2a")


@draw("tag_unknown", 210, 104, "#cfa268", 10, scuff=0.4)
def _(c):
    c.circ(20, 52, 8, WALNUT).text(120, 36, "CONTENTS", "bar", 32, WALNUT, fit=150).text(120, 72, "unknown", "hand", 34, "#7b2f2a", fit=150)


@draw("tag_guess", 210, 104, "#cfa268", 10, scuff=0.4)
def _(c):
    c.circ(20, 52, 8, WALNUT).text(120, 36, "no idea", "hand", 34, "#7b2f2a", fit=150).text(120, 72, "WHAT THIS IS", "bar", 27, WALNUT, fit=150)


@draw("frag", 270, 110, worn=0.45)
def _(c):
    c.rr(4, 4, 266, 106, 7, None, "#a8322c", 5).text(135, 42, "FRAGILE", "sten", 54, "#a8322c", fit=230).text(135, 84, "(so am I)", "hand", 27, "#a8322c")


@draw("doormat", 330, 170, "#6a4a2c", 5, scuff=0.2)
def _(c):
    c.rr(9, 9, 321, 161, 3, None, "#c9a35e", 4)
    c.text(165, 56, "Wipe your feet", "show", 42, "#e2c27a", fit=276).text(165, 112, "and your eyes, if you must", "hand", 31, "#e2c27a", fit=276)


@draw("ticket", 170, 84, "#c98f7c", 4, scuff=0.3)
def _(c):
    c.rr(6, 6, 164, 78, 3, None, "#7b2f2a", 2).text(70, 30, "ADMIT ONE", "bar", 25, "#5b2320", fit=112).text(70, 56, "row 7, by the sea", "hand", 18, "#5b2320", fit=112)
    for i in range(9):
        c.circ(134, 11 + i * 8, 1.8, "#7b2f2a")
    c.star(150, 42, 9, "#7b2f2a")


@draw("plate_lever", 200, 96, "#8d6426", 6)
def _(c):
    c.rr(3, 3, 197, 93, 5, BRASS).rr(4, 4, 196, 42, 5, "#e2b659")
    c.text(100, 36, "PULL", "bar", 44, WALNUT, space=5).text(100, 72, "(not yet)", "hand", 27, "#5b2f22")


@draw("plate_tube", 440, 110, "#8d6426", 6)
def _(c):
    c.rr(3, 3, 437, 106, 5, BRASS).rr(4, 4, 436, 46, 5, "#e2b659").rr(14, 14, 426, 95, 3, NIGHT)
    c.text(220, 42, "TUBE No. 1", "bar", 40, "#f0c55a", space=3).text(220, 76, "non-stop to the Moon", "hand", 28, "#efe2c0", fit=360)


@draw("to_sort", 340, 190, worn=0.45)
def _(c):
    c.text(170, 62, "TO SORT", "sten", 84, "#33211a", fit=310).rect(20, 108, 320, 114, "#33211a").text(170, 150, "since Tuesday", "hand", 44, "#33211a", fit=280)


# --- a ruler that measures the way up: the uprights of the shelves -------------------------------------------------------------------------------
@draw("ruler", 92, 500)
def _(c):
    for i in range(50):
        y = 500 - 5 - i * 10
        l = 46 if i % 10 == 0 else (32 if i % 5 == 0 else 18)
        c.line([(4, y), (4 + l, y)], "#d9a83f", 3.2 if i % 5 == 0 else 2.2, False)
        if i % 10 == 5:
            c.text(66, y, str((i // 10 + 1) % 10), "bar", 40, "#d9a83f")


# --- books --------------------------------------------------------------------------------------------------------------------------------------------
for i, body in enumerate(("How to Fold a Map Back", "Addresses of the Sea", "1001 Knots for Parcels", "Waiting: a History", "The Long Way Round", "Dictionary of Sighs", "Who Lives at No. 12?", "Moon Codes, A - Z")):
    @draw("spine_%d" % i, 400, 52)
    def _(c, body=body):
        c.text(200, 26, body, "show", 34, "#f0c55a", fit=330)
        for s in (-1, 1):
            c.rect(200 + s * 188 - 3, 3, 200 + s * 188 + 3, 49, "#d9a83f").rect(200 + s * 180 - 1, 3, 200 + s * 180 + 1, 49, "#d9a83f")

STEPS = {"a": "Dear you, I meant to write sooner. How are you? I am fine. Yours,".split(), "b": "Dear you, it never came. I waited by the door. No hard feelings. Yours,".split()}
_seen = set()
for words in STEPS.values():                                        # a letter one climbs, and the answer on the other side. Every word once
    for body in words:
        nm = "w_" + "".join(q for q in body if q.isalnum()) + ("_" if body[-1] in ",.?" else "")
        if nm in _seen:
            continue
        _seen.add(nm)

        @draw(nm, 24 + 22 * len(body), 60)
        def _(c, body=body):
            c.text(12 + 11 * len(body), 29, body, "hand", 58, "#f0c55a", fit=20 + 22 * len(body))

for i, body in enumerate(("Things We Meant to Say, A - L", "Things We Meant to Say, M - Z", "How to Begin", "A Short History of Later")):
    @draw("tome_%d" % i, 560, 92)
    def _(c, body=body):
        c.text(280, 46, body, "show", 58, "#f0c55a", fit=430)
        for s in (-1, 1):
            c.rect(280 + s * 262 - 6, 4, 280 + s * 262 + 6, 88, "#d9a83f").rect(280 + s * 244 - 2, 4, 280 + s * 244 + 2, 88, "#d9a83f")


# --- on the floor: the Moon. On the ceiling: the sky ---------------------------------------------------------------------------------------------------
for i, body in enumerate(("Sea of Soon", "Ocean of Maybe", "Bay of Second Thoughts", "Lake of Lost Gloves", "Sea of No Reply", "Marsh of Small Talk", "Crater Postscript", "Cape Forwarding")):
    @draw("sea_%d" % i, 20 + 13 * len(body), 46)
    def _(c, body=body):
        c.text(10 + 6.5 * len(body), 23, body, "show", 32, "#2b2f52", fit=6 + 13 * len(body))

for body in "NESW":
    @draw("wind_" + body, 104, 110)
    def _(c, body=body):
        c.text(52, 55, body, "show", 104, "#f0c55a", fit=92)

for i, body in enumerate(("The Open Envelope", "The Paper Plane", "The Lost Glove", "The Stapler", "The Umbrella", "The Ladder")):
    @draw("sign_%d" % i, 16 + 13 * len(body), 42)
    def _(c, body=body):
        c.text(8 + 6.5 * len(body), 21, body, "show", 30, "#f3dc98", fit=4 + 13 * len(body))
