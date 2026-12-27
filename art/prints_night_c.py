"""Prints of the chute and the sorting hall: an office that has been alone for too long, but has kept its manners."""
from printing import *

take("fragile", "this_way_up", "ship_label", "barcode", "stamp_moon")
house("env_a", "env_b", "env_c", "env_d", "env_e", "rts", "unknown", "too_late", "stamp_here", "post_horn", "arrow_moon", "postmark_big", "tear")

DEEP, TEALP, BUFF, BRASSP, ROSEP, BROWN = "#163f4b", "#1f6a73", "#efe0bd", "#d8a83c", "#c4536a", "#4a2c26"


def _enamel(c, w, h, line=BUFF, r=14, gap=9, width=4):
    """The thin line round an enamel sign, and its four screws."""
    c.rr(gap, gap, w - gap, h - gap, r, None, line, width)
    for x in (gap * 2.6, w - gap * 2.6):
        for y in (gap * 2.6, h - gap * 2.6):
            c.circ(x, y, 5, "#00000055").circ(x, y, 4, line)
    return c


# --- the chute -------------------------------------------------------------------------------------------------------------------
@draw("no_returns", 640, 190, "#7c1f2c", 16, scuff=0.5)
def _(c):
    _enamel(c, 640, 190, "#f0d9a4")
    c.text(320, 80, "NO RETURNS", "show", 104, "#f6e6c0", fit=560).text(320, 146, "not in this direction", "hand", 38, "#f0c9a0")


@draw("do_not_bend", 560, 200, "#e3b33c", 12, scuff=0.55)
def _(c):
    c.rr(12, 12, 548, 188, 8, None, INK, 8)
    c.text(280, 74, "DO NOT BEND", "sten", 88, INK, fit=490).text(280, 146, "(the letters. the chute may do as it likes)", "hand", 27, INK, fit=490)


@draw("lean", 520, 260, "#1f6a73", 16, scuff=0.45)
def _(c):
    _enamel(c, 520, 260)
    c.text(180, 78, "LEAN", "bun", 72, BUFF, fit=260).text(182, 142, "INTO THE", "bar", 40, BRASSP).text(180, 198, "CURVE", "bun", 64, BUFF, fit=270)
    c.arc(330, 190, 104, 262, 356, BUFF, 26).poly([(472, 186), (396, 186), (434, 236)], BUFF)


@draw("mind_drop", 460, 180, BUFF, 10, scuff=0.35)
def _(c):
    c.rr(10, 10, 450, 170, 6, None, "#7c1f2c", 6)
    c.text(230, 66, "MIND THE DROP", "bar", 74, "#7c1f2c", fit=390).line([(60, 118), (150, 114)], INK, 3).text(290, 126, "too late, sorry", "hand", 36, INK)


@draw("posted", 660, 150, worn=0.35)
def _(c):
    c.text(330, 50, "YOU HAVE BEEN", "bar", 66, BUFF, fit=560).text(330, 108, "POSTED", "show", 84, "#f3c95a", fit=360)


@draw("mat", 420, 190, "#6d4a2c", 10, scuff=0.3)
def _(c):
    c.rr(12, 12, 408, 178, 6, None, "#2a1a14", 7)
    c.text(210, 82, "WELCOME", "sten", 82, "#1d120f", fit=340).text(210, 144, "(briefly)", "hand", 38, "#1d120f")


def _cello(name, body, light, seed):
    """Cellophane: colour one can look through, with creases that catch the light."""
    @draw(name, 230, 230)
    def _(c):
        r = random.Random(seed)
        c.rect(0, 0, 230, 230, body)
        for i in range(17):
            x, y, a, l = r.uniform(-20, 250), r.uniform(-20, 250), r.uniform(0.3, 2.6), r.uniform(50, 190)
            q = [(x, y), (x + math.cos(a) * l, y + math.sin(a) * l), (x + math.cos(a + 0.12) * l * 0.8, y + math.sin(a + 0.12) * l * 0.8)]
            c.poly(q, light if i % 3 else body[:7] + "88")
        for i in range(9):
            x, y, a, l = r.uniform(0, 230), r.uniform(0, 230), r.uniform(0.3, 2.6), r.uniform(60, 160)
            c.line([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], "#ffffff70", r.uniform(1.0, 2.6))


_cello("cello_c", "#2fc4dc48", "#aef4ff5c", 3)
_cello("cello_p", "#f0468e44", "#ffc0dc58", 5)
_cello("cello_a", "#f2a53a48", "#ffe6a85c", 8)


# --- signs of the hall ------------------------------------------------------------------------------------------------------------------
def _dept(name, big, small, bg=DEEP, ink=BUFF, w=560):
    @draw(name, w, 150, bg, 14, scuff=0.35)
    def _(c):
        _enamel(c, w, 150, BRASSP)
        c.text(w / 2, 64, big, "show", 82, ink, fit=w - 90).text(w / 2, 121, small, "hand", 29, BRASSP, fit=w - 100)


_dept("lost", "LOST", "still hoping", w=420)
_dept("very_lost", "VERY LOST", "less so")
_dept("never_was", "NEVER WAS", "and yet it arrived")
_dept("whom", "RETURN TO WHOM?", "suggestions welcome", w=640)


@draw("no_read", 620, 300, BUFF, 12, scuff=0.35)
def _(c):
    c.rr(12, 12, 608, 288, 8, None, DEEP, 7)
    c.text(310, 72, "PLEASE DO NOT READ", "bar", 72, DEEP, fit=540).text(310, 146, "THE LETTERS", "show", 82, ROSEP, fit=440)
    c.line([(90, 196), (530, 196)], DEEP, 3).text(310, 226, "Not even the good ones.", "type", 28, INK).text(310, 262, "p. 3 is missing anyway", "hand", 27, "#4a4668")


@draw("silence", 600, 190, worn=0.18)
def _(c):
    c.text(300, 66, "SILENCE", "show", 116, BUFF, fit=500).text(300, 152, "IS SORTED", "show", 74, BRASSP, fit=380)


@draw("apron", 520, 100, worn=0.12)
def _(c):
    c.text(260, 50, "home is where the post is", "hand", 60, "#a8455f", fit=500)


# --- papers on the walls -----------------------------------------------------------------------------------------------------------------
def _pins(c, w):
    for x, k in ((18, RED), (w - 18, GOLD)):
        c.circ(x, 16, 8, k).circ(x - 2, 13, 2.5, WHITE)


@draw("employee", 300, 420, "#f7edd6", 4, scuff=0.3)
def _(c):
    c.rect(0, 0, 300, 74, DEEP).text(150, 24, "EMPLOYEE OF THE", "bar", 27, BUFF).text(150, 53, "CENTURY", "show", 34, BRASSP)
    c.rect(48, 92, 252, 322, "#8fb8b4")
    c.circ(150, 214, 74, "#f4ead2").circ(150, 132, 40, "#a79fb4").circ(150, 158, 66, "#a79fb4", ry=36).circ(150, 226, 66, "#f4ead2")
    for s in (-1, 1):
        c.circ(150 + s * 29, 212, 26, "#dff0f2", "#c9952f", 6).circ(150 + s * 27, 214, 9, INK).circ(150 + s * 48, 256, 14, "#eaa79a")
    c.arc(150, 246, 32, 20, 160, ROSEP, 7).line([(92, 118), (212, 150)], "#d29a36", 8)
    _pins(c, 300)
    c.text(150, 346, "THE SORTER", "bar", 36, INK).text(150, 376, "(again. there were", "hand", 22, "#4a4668").text(150, 398, "no other candidates)", "hand", 22, "#4a4668")


@draw("rules", 300, 420, WHITE, 4, scuff=0.35)
def _(c):
    c.text(150, 38, "HOUSE RULES", "show", 38, DEEP, fit=260).line([(26, 64), (274, 64)], DEEP, 3)
    for i, (a, b) in enumerate((("1. Letters are sorted", "   by feeling."), ("2. No folding of", "   colleagues."), ("3. Whoever finds an", "   address: whistle."), ("4. The clock is right.", "   You are early."), ("5. Tea is at four.", "   It was."))):
        c.text(26, 92 + i * 62, a, "type", 21, INK, "lm", fit=250).text(26, 116 + i * 62, b, "type", 21, INK, "lm", fit=250)
    c.text(196, 400, "The Management", "hand", 24, BLUE)
    _pins(c, 300)


@draw("days", 320, 300, BUFF, 6, scuff=0.35)
def _(c):
    c.rr(10, 10, 310, 290, 4, None, ROSEP, 6).text(160, 50, "DAYS SINCE THE LAST", "bar", 31, INK, fit=270).text(160, 82, "ADDRESS WAS FOUND", "bar", 31, INK, fit=270)
    for i, k in enumerate("11204"):
        c.rr(28 + i * 54, 112, 76 + i * 54, 194, 6, INK).text(52 + i * 54, 153, k, "bar", 72, BUFF)
        c.line([(28 + i * 54, 153), (76 + i * 54, 153)], "#3a3550", 2)
    c.text(160, 226, "and that one was", "hand", 29, "#4a4668").text(160, 258, "a restaurant", "hand", 29, "#4a4668")


@draw("missing", 300, 400, "#f3dc9a", 4, scuff=0.45)
def _(c):
    c.text(150, 48, "MISSING", "bun", 56, "#7c1f2c", fit=250).rr(50, 86, 250, 226, 6, WHITE, INK, 4)
    for i in range(3):
        c.line([(76, 118 + i * 34), (224 - i * 26, 118 + i * 34)], "#b9ac90", 5)
    c.text(150, 156, "?", "show", 130, "#7c1f2c")
    c.text(150, 256, "one address", "hand", 38, INK).text(150, 292, "last seen on an", "hand", 26, INK).text(150, 318, "envelope", "hand", 26, INK).text(150, 358, "REWARD: A STAMP", "bar", 32, "#7c1f2c")
    _pins(c, 300)


@draw("form", 230, 310, "#e8ede4", 3, scuff=0.3)
def _(c):
    c.text(115, 28, "FORM 1", "bar", 32, INK).text(115, 54, "to apply for Form 2", "type", 17, INK)
    for i in range(7):
        y = 84 + i * 27
        c.rect(20, y - 9, 36, y + 7, None, INK, 2).line([(48, y), (210 - (i * 37) % 60, y)], "#8f9a92", 3)
    c.line([(22, 88), (28, 96), (40, 76)], ROSEP, 4)
    c.text(115, 286, "in triplicate", "hand", 23, BLUE)


@draw("complaints", 420, 190, DEEP, 12, scuff=0.35)
def _(c):
    _enamel(c, 420, 190, BRASSP)
    c.text(210, 60, "COMPLAINTS", "show", 60, BUFF, fit=350).text(210, 108, "in writing only.", "semi", 32, BUFF).text(210, 146, "We will lose them with care.", "hand", 28, BRASSP, fit=360)


@draw("closed", 300, 96, "#7c1f2c", 8, scuff=0.4)
def _(c):
    c.rr(7, 7, 293, 89, 5, None, "#f0d9a4", 3).text(150, 49, "CLOSED", "bar", 72, "#f6e6c0")


@draw("also_closed", 300, 96, "#7c1f2c", 8, scuff=0.4)
def _(c):
    c.rr(7, 7, 293, 89, 5, None, "#f0d9a4", 3).text(150, 49, "ALSO CLOSED", "bar", 58, "#f6e6c0", fit=266)


@draw("back_soon", 250, 170, "#ead9a6", 3, scuff=0.6)
def _(c):
    c.text(125, 46, "Back in", "hand", 40, "#6a5a3a").text(125, 90, "5 minutes", "hand", 50, "#6a5a3a").text(125, 138, "3rd of March (which?)", "hand", 23, "#8a7a55")


@draw("serving", 420, 130, "#17131c", 10)
def _(c):
    c.text(20, 40, "NOW SERVING", "bar", 40, BUFF, "lm").text(20, 90, "you are 8,412,077", "hand", 29, "#c9b98e", "lm", fit=240)
    for i, k in enumerate("03"):
        c.rr(286 + i * 62, 22, 340 + i * 62, 108, 6, "#3a1a12").text(313 + i * 62, 66, k, "mono", 58, "#ff8a2c")


@draw("found", 260, 110, "#efe0bd", 8, scuff=0.4)
def _(c):
    c.rr(7, 7, 253, 103, 5, None, TEALP, 5).text(130, 56, "FOUND", "show", 62, TEALP, fit=210)


# --- on the machines -----------------------------------------------------------------------------------------------------------------------
@draw("belt_a", 420, 74, BRASSP, 6, scuff=0.35)
def _(c):
    c.text(210, 38, "BELT A: WEST, MOSTLY", "bar", 46, INK, fit=380)


@draw("belt_b", 420, 74, BRASSP, 6, scuff=0.35)
def _(c):
    c.text(210, 38, "BELT B: EAST ON GOOD DAYS", "bar", 46, INK, fit=390)


@draw("no_riding", 360, 80, "#efe0bd", 6, scuff=0.45)
def _(c):
    c.text(180, 28, "NO RIDING ON THE BELT", "bar", 32, "#7c1f2c", fit=330).text(180, 58, "unless addressed", "hand", 27, INK)


@draw("staff", 420, 84, "#efe0bd", 6, scuff=0.45)
def _(c):
    c.text(210, 28, "STAFF ONLY", "bar", 40, "#7c1f2c", fit=380).text(210, 62, "there is no staff. come in", "hand", 28, INK, fit=390)


@draw("thinks", 330, 100, "#efe0bd", 6, scuff=0.4)
def _(c):
    c.text(165, 34, "IT DECIDES.", "bar", 42, INK).text(165, 72, "do not argue with it", "hand", 30, ROSEP)


@draw("oil", 200, 200, "#e3b33c", 100, scuff=0.4)
def _(c):
    c.circ(100, 100, 88, None, INK, 7).text(100, 74, "OIL", "sten", 66, INK).text(100, 124, "with tea", "hand", 32, INK).text(100, 152, "(cold)", "hand", 25, INK)


@draw("sack", 300, 170, worn=0.45)
def _(c):
    c.text(150, 52, "SACK 9", "sten", 78, DEEP, fit=270).text(150, 122, "OF 8", "sten", 66, DEEP)


@draw("wind", 260, 120, BUFF, 6, scuff=0.35)
def _(c):
    c.text(130, 40, "WIND HER UP", "bar", 40, INK, fit=230).text(130, 82, "Fridays. gently.", "hand", 32, ROSEP)


# --- parcels with a past --------------------------------------------------------------------------------------------------------------------------
@draw("forwarded", 340, 260, WHITE, 6, scuff=0.35)
def _(c):
    c.text(20, 30, "TO:", "bar", 30, INK, "lm")
    for i, (t, k) in enumerate((("the blue house", BLUE), ("the green house", "#2f7a4f"), ("the house, any", INK), ("whoever is up", ROSEP), ("the next town", BROWN), ("the Moon?", INK))):
        y = 58 + i * 34
        c.text(36 + (i * 13) % 40, y, t, "hand", 32, k, "lm")
        if i < 5:
            c.line([(28, y + 2), (250 + (i * 31) % 60, y - 3)], RED, 4)
    c.circ(296, 214, 30, None, RED, 4).text(296, 214, "41x", "bar", 28, RED)


@draw("together", 230, 90, "#f0a9a4", 8, scuff=0.3)
def _(c):
    c.text(115, 32, "WE BELONG", "bar", 34, "#7c1f2c").text(115, 64, "together", "hand", 38, "#7c1f2c")


@draw("spikes", 230, 120, "#efb52c", 6, scuff=0.35)
def _(c):
    c.text(115, 38, "HUG", "bun", 48, INK).text(115, 88, "with care", "hand", 38, INK)


@draw("moon_face", 380, 380)
def _(c):
    c.circ(190, 190, 186, "#f6e3a8")
    for x, y, k in ((86, 96, 34), (276, 78, 24), (318, 214, 30), (70, 250, 26), (210, 320, 28), (140, 44, 14)):
        c.circ(x, y, k, "#e2c680")
    for s in (-1, 1):
        c.arc(190 + s * 66, 176, 34, 15, 165, "#4a3524", 11)
        c.circ(190 + s * 112, 226, 24, "#eec08a")
    c.arc(190, 226, 34, 25, 155, "#4a3524", 11)


# --- what lies in the pigeonholes ---------------------------------------------------------------------------------------------------------------------
LABELS = ("A to AB", "KEYS", "SOCKS (1)", "SORRY", "THANK YOU", "TO: MUM", "TO: THE SEA", "LOVE", "LOVE, UNSIGNED", "BILLS", "IOU", "MAPS OF HERE", "RAIN CHECKS", "2ND THOUGHTS", "RSVP: NO", "RSVP: YES!", "XMAS '71",
          "HOLES", "OTHER", "OTHER OTHER", "PIGEONS", "NO PIGEONS", "SEE BELOW", "SEE ABOVE", "POEMS", "GOODBYES", "SPIDERS", "WHO?", "Z")
for _i, _t in enumerate(LABELS):
    def _make(t=_t, i=_i):
        @draw("hole_%02d" % i, 196, 50, ("#f3e6c8", "#ecdcb6", "#f7eed8")[i % 3], 4, scuff=0.3)
        def _(c):
            c.rect(5, 5, 191, 45, None, "#8a6a3a", 2)
            c.text(98, 26, t, "type" if i % 4 else "hand", 31 if i % 4 else 36, INK, fit=172)
    _make()

DRAWERS = ("BUTTONS", "KEYS TO WHAT", "MILK TEETH", "1 GLOVE", "SAND", "TICKETS", "PRESSED LUCK", "CRUMBS")
for _i, _t in enumerate(DRAWERS):
    def _make(t=_t, i=_i):
        @draw("drawer_%d" % i, 120, 46, "#f0e2c0", 3, scuff=0.3)
        def _(c):
            c.text(60, 24, t, "type", 22, INK, fit=106)
    _make()


@draw("lens", 200, 200)
def _(c):
    c.circ(100, 100, 95, (200, 230, 240, 20))
    c.poly([(50, 138), (118, 30), (146, 48), (74, 156)], (255, 255, 255, 80)).poly([(88, 162), (156, 56), (166, 68), (102, 168)], (255, 255, 255, 58))
