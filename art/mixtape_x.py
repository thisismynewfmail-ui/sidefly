"""World 2, set pieces: the headphone arch, the 4:15, the DJ, the tape deck at the end of the street, and other residents."""
from mixtape import *

ROSE = "#a02468"                   # knitted ear pads, jackets, curtains
SILVER = "#c3bfcf"


def lying(p, prof, n, s, x, y, z, sy=1.0):
    """A turned thing with its axis along the street: s = 1 opens to the right, -1 to the left. sy flattens it front to back."""
    m = p.mark()
    spun(p, prof, n)
    p.group(m).turn(90 * s, "Y").size(1, sy, 1)
    return p.move(x, y, z)


# --- the arch: headphones, left standing after the loudest night of the year ----------------------------------------------------
def my_arch():
    """Forty metres from pad to pad. People live in the cups; the opening stays free."""
    p = Piece(201)
    X, zc, R, sy = 12.9, 8.3, 8.3, 0.56
    front = lambda z, r=R: -r * sy * math.sqrt(max(0.0, 1 - ((z - zc) / r) ** 2))
    for s in (-1, 1):
        lying(p, [(0, 1.5), (5.3, 1.3, "#3a2c50", KNIT), (5.2, 0.6, shade(ROSE, 0.6), KNIT), (6.4, 0.0, shade(ROSE, 0.8), KNIT), (7.6, 0.35, ROSE, KNIT), (8.05, 1.3, ROSE, KNIT), (7.7, 2.35, ROSE, KNIT), (6.9, 2.6, shade(ROSE, 0.6), KNIT), (6.9, 3.0, INK, PLASTIC), (8.3, 3.05, shade(SOOT, 1.6), PLASTIC), (8.3, 6.3, SOOT, PLASTIC),
                  (7.7, 6.9, shade(SOOT, 1.7), PLASTIC), (5.4, 7.1, GRAPH, PLASTIC), (5.2, 7.4, SILVER, TIN), (4.0, 7.4, MAG, PULSE), (3.8, 7.15, SILVER, TIN), (0, 7.4, GRAPH, PLASTIC)], 32, s, s * X, 0, zc, sy)
        # homes in the shell, one above the other round the bend
        for k, z in enumerate((4.3, 8.3, 12.3)):
            port(p, s * (X + 4.7), z, 0.92, (WARM, "#8fd4ff", "#ff9f6a")[(k + (s > 0)) % 3], n=16, y=front(z) - 0.10)
        # a stitch round the pad
        for i in range(9):
            a = math.radians(-60 + 15 * i)
            x, y, z = s * (X + 1.3), -math.cos(a) * 8.12 * sy, zc + math.sin(a) * 8.12
            p.box(0.12, 0.10, 0.85, MILK, mat=PAPER, bottom=True).move(0, 0, -0.42).turn(-math.degrees(a) * sy, "X").move(x, y - 0.03, z)
        # fork and slider, coming out of the end of the band
        c = s * (X + 4.7)
        p.sheet(rrect(1.7, 9.6, 0.5, c, zc + 0.9, n=3), SILVER, t=0.6, mat=TIN, bevel=0.12).move(0, -3.0, 0)
        p.sheet(shift(rrect(2.7, 5.4, 1.3, 0, 0, n=4), c, zc + 3.4), shade(SILVER, 0.82), t=0.6, mat=TIN, bevel=0.14).move(0, -3.7, 0)
        p.bolt(c, zc + 6.6, 0.62, -4.3, BRASS)
        for i in range(5):
            p._quad((c - 0.45, -3.63, zc + 9.0 + 0.34 * i), (0.9 if i % 2 else 0.55, 0, 0), (0, 0, 0.12), INK, PLASTIC)
        p.sheet(rrect(4.3, 6.6, 1.5, c - s * 0.3, 18.6, n=4), SOOT, t=5.0, mat=PLASTIC, bevel=0.3).move(0, -3.7, 0)
        p.sheet(circle(1.55, 22, c - s * 0.3, 22.0), MILK, t=0.3, mat=PLASTIC, bevel=0.1).move(0, -4.0, 0)
        sign(p, "R" if s > 0 else "L", c - s * 0.3, 21.15, 1.7, (MAG, BLU)[s > 0], y=-4.2, r=0.12, glow=6)
        # a porch
        p.box(2.9, 2.0, 3.2, NIGHT).move(s * (X + 4.7), -3.4, 0)
        p.panel(1.5, 2.4, WINDOW, WARM, s * (X + 4.7), -4.43, 0.15, ((40 + s, 0), (41 + s, 0), (41 + s, 1), (40 + s, 1)))
        p.sheet([(q[0] + s * (X + 4.7), q[1]) for q in ((-1.0, 0), (-0.75, 0), (-0.75, 2.6), (0.75, 2.6), (0.75, 0), (1.0, 0), (1.0, 2.9), (-1.0, 2.9))], MILK, t=0.15, mat=PAPER, bevel=0.04).move(0, -4.56, 0)
        p.slab(3.6, 2.8, 0.5, K, layers=1, joints=False).move(s * (X + 4.7), -4.9, 3.2)
    # the band
    zb, a, b = 19.5, 17.9, 20.0
    E = lambda q, n=30, a0=-3, a1=183: [(math.cos(math.radians(a0 + (a1 - a0) * i / n)) * (a + q), zb + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * (b + q)) for i in range(n + 1)]
    p.sheet(E(0.6) + E(-1.9)[::-1], PLUM, t=0.8, bevel=0.2).move(0, -2.4, 0)
    p.sheet(E(0.2) + E(-1.6)[::-1], SOOT, t=3.8, mat=PLASTIC, bevel=0).move(0, -1.7, 0)
    p.sheet(E(-1.9, 18, 28, 152) + E(-3.5, 18, 28, 152)[::-1], ROSE, t=3.4, mat=KNIT, bevel=0.3).move(0, -1.9, 0)
    at = lambda t: (math.cos(math.radians(t)) * (a - 2.7), zb + math.sin(math.radians(t)) * (b - 2.7))
    mid, t = [at(31.6)], 31.6
    while t < 147.5:                                               # corners a hair less than one stitch apart, so that none is cut short
        while math.dist(at(t), mid[-1]) < 1.195:
            t += 0.002
        mid.append(at(t))
    p.stitch(mid, y=-1.98, color=MILK, dash=0.7, gap=0.5, w=0.16, closed=False)
    p.neon(E(-0.65, 26, 17, 163), MAG, r=0.24, y=-2.75, glow=6)
    clips(p, [(math.cos(math.radians(t)) * (a - 0.65), zb + math.sin(math.radians(t)) * (b - 0.65)) for t in (30, 60, 90, 120, 150)], y=-2.5)
    for i in range(14):
        t = math.radians(20 + 140 * i / 13)
        dot(p, math.cos(t) * (a + 0.9), zb + math.sin(t) * (b + 0.9), 0.30, BLU, -2.0, 4.5, ph=2.0 + (i % 4) / 4)
    lights(p, (-X - 4.0, -2.6, 20.6), (X + 4.0, -2.6, 20.6), 3.4, (MAG, WARM, BLU, WARM), 16, 0.30)
    p.wire([(0, 0, zb + b - 3.4), (0, 0, zb + b - 8.0)], 0.09, SILVER, TIN, k=4)
    cat(p, 5.2, zb + b * 0.955 + 0.3, -0.4, 1.7)
    plant(p, -3.6, zb + b * 0.98 + 0.2, -0.2, 1.9)
    plant(p, -6.2, zb + b * 0.94 + 0.1, 0.4, 1.4, MAG)
    # it is still plugged in
    cable(p, [(-X - 5.0, -1.6, 1.2), (-X - 7.8, -2.6, 0.5), (-X - 9.6, -1.6, 0.35), (-X - 8.4, 0.6, 0.35), (-X - 11.0, 1.2, 0.35), (-X - 13.4, -0.4, 0.4)], 0.34, MAG, 6, 4)
    return p


# --- the 4:15 --------------------------------------------------------------------------------------------------------------------
def my_globe():
    """The mirror ball under the band. All sixteen columns are the same: the game turns it by one tile and starts again,
    so the lamp stays where it is."""
    p = Piece(225)
    R, n, m = 2.25, 16, 9
    for j in range(m):
        a0, a1 = math.pi * j / m, math.pi * (j + 1) / m
        for i in range(n):
            b0, b1 = math.tau * i / n, math.tau * (i + 1) / n
            at = lambda a, b: (math.sin(a) * math.cos(b) * R, math.sin(a) * math.sin(b) * R, -math.cos(a) * R)
            q = [Vector(v) for v in (at(a0, b0), at(a0, b1), at(a1, b1), at(a1, b0))]
            mid = sum(q, Vector()) / 4
            q = [mid + (v - mid) * 0.90 for v in q]                # tiles with gaps, on a dark core
            tone = ("#e4e0f4", "#f0ecff", "#c9d4ff", "#f4f0ff", "#ffd4ee", "#f4f0ff", "#c9d4ff", "#f0ecff", "#e4e0f4")[j]
            f = p.bm.faces.new([p.bm.verts.new(v) for v in (q if 0 < j < m - 1 else (q[1:] if j == 0 else q[:3]))])
            p._paint((f,), tone, FOIL, 1.0)
    p.ball(R * 0.955, "#1c1730", 12, 7, PLASTIC)
    p.tube(0.55, 0.6, SILVER, 10, mat=TIN).move(0, 0, R * 0.96)
    return p


def my_engine():
    """The engine: a pocket cassette player. Its keys are the roof, flat at 3.4 m, five metres long, origin in the middle on the rails."""
    p = Piece(202)
    blue = "#2f62d0"
    p.box(4.7, 2.5, 0.35, SOOT, mat=PLASTIC, bottom=True).move(-0.05, 0.15, 0.62)
    p.sheet(rrect(4.7, 2.2, 0.30, -0.1, 0.9, n=3), blue, t=2.7, mat=TIN, bevel=0.12, side_mat=PLASTIC).move(0, -1.2, 0)
    for i in range(7):
        p.box(0.62, 2.5, 0.32, (MILK, MILK, "#8d87a6", MILK, "#8d87a6", MILK, MAG)[i], mat=PLASTIC).move(-2.08 + 0.66 * i, 0.15, 3.08)
    # the door with a tape in it, and the driver
    p.sheet(rrect(2.7, 1.75, 0.2, -0.75, 1.12, n=2), "#8d87a6", t=0.14, mat=TIN, bevel=0.05, holes=[rrect(2.2, 1.1, 0.12, -0.75, 1.5, n=2)]).move(0, -1.34, 0)
    m = p.mark()
    cassette(p, 2.0, paper="#e8b04c", stripes=(MAG, INK), detail=0, d=0.05, side=None, title=None)
    p.group(m).move(-0.75, -1.24, 1.42)
    p.panel(1.0, 0.95, WINDOW, WARM, 1.35, -1.23, 1.72, ((50, 0), (51, 0), (51, 1), (50, 1)))
    p.sheet(rrect(1.25, 1.2, 0.14, 1.35, 1.6, n=2), MILK, t=0.12, mat=PAPER, holes=[rrect(1.0, 0.95, 0.08, 1.35, 1.72, n=2)], bevel=0.03).move(0, -1.32, 0)
    eq(p, 1.35, 1.08, 1.2, 0.34, 6, -1.24)
    # nose: lamp, whistle, cow-catcher
    p.sheet([(2.2, 0.35), (3.0, 0.22), (2.55, 1.3), (2.2, 1.3)], MAG, t=2.6, mat=PLASTIC, bevel=0.08).move(0, -1.15, 0)
    for i in range(3):
        p.decal([(2.26 + 0.2 * i, 0.42), (2.36 + 0.2 * i, 0.40), (2.32 + 0.12 * i, 1.2), (2.24 + 0.12 * i, 1.2)], MILK, PAPER, y=-1.17)
    lying(p, [(0.0, 0.0), (0.36, 0.0, SILVER, TIN), (0.40, 0.28, SILVER, TIN), (0.33, 0.30, shade(SILVER, 1.3), TIN), (0, 0.34, "#fff0c0", NEON)], 12, 1, 2.22, -0.6, 2.35)
    p.halo(2.75, 2.35, 2.2, "#ffd9a0", -0.7, 12, 1.0, 0.1)
    lying(p, [(0.10, 0), (0.12, 0.35, BRASS, TIN), (0.34, 0.75, BRASS, TIN), (0.30, 0.76, shade(BRASS, 1.5), TIN), (0.08, 0.4, INK, PLASTIC)], 12, 1, 2.2, -1.0, 2.95)
    p.neon([(-2.2, 0.52), (2.0, 0.52)], BLU, r=0.07, y=-1.0, glow=7)
    return p


def my_legs():
    """Two telescopes, for the moment when a train levels itself because somebody has landed on the roof."""
    p = Piece(223)
    for s in (-1, 1):
        p.stick((s * 1.15, 0.2, -3.4), (s * 1.15, 0.2, 0.7), 0.17, SILVER, 6, TIN)
        for i in range(4):
            p.tube(0.24, 0.14, "#8d87a6", 6, mat=TIN).move(s * 1.15, 0.2, -0.4 - 0.7 * i)
    return p


def my_wagon():
    """A wagon: one cassette, four metres long, roof at 3.4 m. Passengers sit between the reels."""
    p = Piece(203)
    p.box(3.7, 2.4, 0.32, SOOT, mat=PLASTIC, bottom=True).move(0, 0.15, 0.62)
    m = p.mark()
    cassette(p, 3.9, body=ROSE, paper=MILK, stripes=(BLU, INK), detail=1, d=2.7, side=None, title="tape_b", pack=(0.7, 0.25))
    p.group(m).move(0, -1.2, 0.904)
    p.sheet(rrect(0.86, 0.52, 0.08, 0, 2.0, n=2), GRAPH, t=0.06, mat=PLASTIC, bevel=0).move(0, -1.24, 0)
    p.panel(0.72, 0.40, WINDOW, WARM, 0, -1.27, 2.06, ((52, 0), (54, 0), (54, 1), (52, 1)))
    for s in (-1, 1):
        p.box(0.4, 0.3, 0.2, SILVER, mat=TIN, bottom=True).move(s * 2.0, 0, 0.78)
    p.neon([(-1.7, 0.52), (1.7, 0.52)], MAG, r=0.06, y=-1.0, glow=7)
    return p


def my_band():
    """24 m of recording tape, seen from its edge, as the rope of a cable car. Light runs along underneath."""
    p = Piece(222)
    L = 24.0
    p.box(L, 1.7, 0.30, "#8a5a3e", mat=PLASTIC, top="#b07a54", bottom=True)
    p.box(L, 0.12, 0.16, "#c9966c", mat=PLASTIC).move(0, -0.86, 0.07)
    p.neon([(-L / 2, -0.12), (L / 2, -0.12)], VIO, r=0.10, y=-0.7, glow=6)
    return p


def my_reel():
    """A reel one metre in radius, for wheels and for everything else that turns in this street."""
    p = Piece(204)
    pts = []
    for i in range(6):
        for u, rr in ((-0.20, 0.50), (-0.13, 0.31), (0.13, 0.31), (0.20, 0.50), (0.5, 0.50)):
            a = math.tau * (i + u) / 6 + math.pi / 2
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
    turned(p, [(1.0, 0.36), (1.0, 0.03, SOOT, PLASTIC), (0.95, -0.03, shade(SOOT, 1.8), PLASTIC), (0.80, -0.03, SOOT, PLASTIC), (0.76, 0.04, shade(SOOT, 0.7), PLASTIC)], 28)
    p.sheet(circle(0.78, 28), MILK, t=0.14, mat=PLASTIC, holes=[pts], bevel=0.035).move(0, -0.03, 0)
    p.sheet(circle(0.52, 12), INK, t=0, mat=PLASTIC).move(0, 0.10, 0)
    for i in range(3):
        a = math.tau * i / 3 + 0.5
        p.sheet(circle(0.07, 8, math.cos(a) * 0.645, math.sin(a) * 0.645), INK, t=0, mat=PLASTIC).move(0, -0.055, 0)
    p.decal(shift(rect(0.18, 0.05, 0.56, -0.025), 0, 0, 1, 90), MAG, PAPER, y=-0.055)
    return p


def my_platform():
    """The station. One clock, one lamp, one passenger, who has been early all their life."""
    p = Piece(205)
    p.slab(11.0, 2.7, 0.95, K, layers=1, joints=False)
    p._quad((-5.5, 0.03, 0.97), (11.0, 0, 0), (0, 0.4, 0), MAG, PAPER)
    for s in (-1, 1):
        m = p.mark()
        jack(p, 5.1, 0.42, (BLU, None, MAG)[s + 1], 10, tip=False, ribs=1)
        p.group(m).move(s * 4.1, 1.7, 0.95)
    p.slab(11.6, 2.9, 0.6, K, layers=1, joints=False).move(0, 0.1, 6.0)
    p.sheet(rect(10.6, 0.75, 0, 5.3), "#5a2f70", t=0.2, bevel=0.06).move(0, 0.35, 0)
    sign(p, "4:15", 0, 7.0, 2.1, MAG, y=1.0, r=0.13, glow=6)
    for x in (-2.4, 2.4):
        p.stick((x, 1.5, 6.6), (x, 1.5, 8.2), 0.08, STEEL, 4, TIN)
    p.box(5.0, 0.14, 0.14, STEEL, mat=TIN).move(0, 1.5, 6.95)
    # back wall with a clock and a timetable
    p.sheet(rect(7.6, 4.0, 0, 0.95), "#4a5fae", t=0.3, bevel=0.08).move(0, 2.2, 0)
    p.printed("clock", -2.6, 3.9, 1.7, 2.1, 0, "#4a5fae")
    for q, l, w in ((127.5, 0.40, 0.11), (90.0, 0.62, 0.07)):          # always a quarter past four
        d, e = (math.sin(math.radians(q)), math.cos(math.radians(q))), w / 2
        p.decal([(-2.6 - d[0] * 0.12 + d[1] * e, 3.9 - d[1] * 0.12 - d[0] * e), (-2.6 + d[0] * l + d[1] * e, 3.9 + d[1] * l - d[0] * e),
                 (-2.6 + d[0] * l - d[1] * e, 3.9 + d[1] * l + d[0] * e), (-2.6 - d[0] * 0.12 - d[1] * e, 3.9 - d[1] * 0.12 + d[0] * e)], INK, PLASTIC, y=2.04)
    p.printed("checklist", 2.7, 3.2, 2.3, 2.1, 3, "#4a5fae")
    p.printed("poster_ear", 0.3, 3.1, 2.8, 2.1, -2, "#4a5fae")
    p.neon([(-3.4, 5.15), (3.4, 5.15)], WARM, r=0.08, y=1.8, glow=6)
    # bench, suitcase, passenger
    p.box(3.2, 0.7, 0.16, "#c98f4e", mat=WOOD, bottom=True).move(-0.4, 1.4, 1.6)
    for x in (-1.6, 0.8):
        p.box(0.18, 0.6, 0.65, INK, mat=PLASTIC).move(x, 1.4, 0.95)
    cat(p, -0.9, 1.76, 1.25, 0.8)
    p.sheet(rrect(1.2, 0.85, 0.12, 0.35, 0.97, n=2), "#b8683a", t=0.4, mat=CORK, bevel=0.05).move(0, 0.55, 0)
    p.box(0.4, 0.1, 0.1, INK, mat=PLASTIC).move(0.35, 0.75, 1.82)
    return p


def my_slot():
    """The way home for a train of cassettes: a slot in the street with its lid up. Origin: where the rails begin to fall. 13 m long."""
    p = Piece(206)
    L, D = 13.0, 4.4
    p._quad((0, -1.9, 0.05), (L, 0, 0), (0, D, 0), "#08070d", PLASTIC)
    for y in (-2.2, D - 1.9):
        p.box(L + 0.6, 0.4, 0.34, "#8d87a6", mat=TIN).move(L / 2, y, 0)
    p.box(0.4, D, 0.34, "#8d87a6", mat=TIN).move(L + 0.1, D / 2 - 1.9, 0)
    p.neon([(0.2, 0.45), (L - 0.1, 0.45)], MAG, r=0.09, y=-2.2, glow=7)
    # the lid
    m = p.mark()
    p.sheet(rrect(L, 6.4, 0.6, L / 2, 0, n=3), SOOT, t=0.45, mat=PLASTIC, bevel=0.14, holes=[rrect(L - 2.4, 2.9, 0.4, L / 2, 2.6, n=3)])
    p._quad((1.0, 0.3, 2.4), (L - 2.0, 0, 0), (0, 0, 3.3), "#241c3c", GLASS)
    p.decal([(2.0, 2.75), (3.2, 2.75), (5.6, 5.35), (4.4, 5.35)], "#5d5590", GLASS, y=0.24)
    sign(p, "EJECT", L / 2, 0.75, 1.15, MAG, y=-0.18, r=0.085, glow=6)
    for x in (0.7, L - 0.7):
        for z in (0.7, 5.7):
            screw(p, x, z, 0.22, 0)
    p.group(m).turn(-14, "X").move(0, D - 1.9, 0.3)
    return p


# --- the end of the street: a tape deck, its door open. You are what gets recorded ---------------------------------------------------
GW, GH, GO = 64, 54, 42            # width, height, height of the opening


def my_gate():
    """Origin: middle of the mouth at street level. The deck runs from x = 0 to 64."""
    p = Piece(207)
    for i in range(3):
        p.sheet(rect(GW / 3 - 0.2, GO + 1, GW / 3 * (i + 0.5), 0), (PLUM, "#5c3a78", PLUM)[i], t=0.8, bevel=0.2).move(0, 20, 0)
    for i in (1, 2):                                                   # no daylight between the boards
        p._quad((GW / 3 * i - 0.6, 20.5, 0), (1.2, 0, 0), (0, 0, GO + 1), "#2b1a40", CARD)
    patch(p, 57, 8, 5, PLUM, 20)
    # ceiling, floor, far end
    p._quad((0, 21, GO), (GW, 0, 0), (0, -23, 0), "#3b2a55", CARD)
    p._quad((0, -2.2, 0.06), (GW, 0, 0), (0, 22.8, 0), "#3a2c50", KNIT)
    p.box(1.4, 23, GH, NIGHT).move(GW - 0.7, 9, 0)
    p.slab(GW + 1.5, 25, 2.4, K, layers=2).move(GW / 2, -3.4, GH)
    # rings of light round the two spindles
    for x, c in ((19.5, MAG), (44.5, BLU)):
        p.sheet(circle(9.0, 40, x, 18.5), "#2b2140", t=0.6, mat=PLASTIC, bevel=0.2).move(0, 19.4, 0)
        p.neon(circle(9.7, 40, x, 18.5), c, r=0.30, y=19.3, closed=True, glow=6)
        for k in range(6):
            a = math.radians(30 + 60 * k)
            screw(p, x + math.cos(a) * 8.2, 18.5 + math.sin(a) * 8.2, 0.42, 19.4)
    sign(p, "SIDE B", 32, 31.4, 7.6, MAG, y=19.2, r=0.36, glow=6)
    # heads and rollers under the tape
    p.box(39, 4.6, 2.0, SOOT, mat=PLASTIC, top="#4d4664").move(32, 17.6, 0)
    for x, w in ((23.5, 4.6), (32, 6.4), (40.5, 4.6)):
        p.sheet(rrect(w, 5.4, 1.2, x, 1.6, n=4), SILVER, t=3.4, mat=TIN, bevel=0.3).move(0, 15.6, 0)
        p.sheet(rect(0.5, 4.2, x, 2.2), INK, t=0, mat=PLASTIC).move(0, 15.55, 0)
    for x in (14.6, 49.4):
        p.tube(2.0, 6.6, "#2b2638", 18, mat=PLASTIC, lid="#4d4664").move(x, 17.2, 0)
        p.tube(0.7, 7.6, SILVER, 10, mat=TIN).move(x, 17.2, 0)
    # the tape itself, with its edge lit
    p.band([(-6, 9.4), (12, 8.6), (14.6, 7.9), (22, 7.7), (42, 7.7), (49.4, 7.9), (52, 8.6), (62.6, 9.4)], 1.7, "#8a5a3e", y=15.2, closed=False, mat=PLASTIC)
    p.neon([(-6, 10.5), (12, 9.7), (14.6, 9.0), (22, 8.8), (42, 8.8), (49.4, 9.0), (52, 9.7), (62.4, 10.5)], VIO, r=0.16, y=15.0, glow=6)
    for i in range(3):                                                 # forward
        x = 57.4 + 1.9 * i
        p.neon(bent([(x - 1.4, 15.6), (x, 18.5), (x - 1.4, 21.4)], 0.5), WARM, r=0.26, y=19.4, glow=6)
        phase(p, 2.0 + i / 4)
    # tubes across the ceiling: the way in
    for i, x in enumerate((5, 18, 31, 44, 57)):
        p.neon([(x, 18.6, GO - 0.5), (x, 8, GO - 0.5), (x, -1.5, GO - 0.5)], (MAG, BLU, VIO)[i % 3], r=0.24, glow=6)
    # the door, swung open at the mouth
    m = p.mark()
    p.sheet(rrect(17, 39, 1.6, -8.5, 0.6, n=3), SOOT, t=1.0, mat=PLASTIC, bevel=0.25, holes=[rrect(12.6, 22, 1.0, -8.5, 9.0, n=3)])
    p._quad((-15.4, 0.6, 8.4), (13.8, 0, 0), (0, 0, 23.2), "#2c2350", GLASS)
    p.decal([(-13.6, 12.0), (-10.6, 12.0), (-3.6, 28.0), (-6.6, 28.0)], "#6a62a4", GLASS, y=0.55)
    p.sheet(chamfer(12.4, 4.2, 0.4, -8.5, 33.2), MILK, t=0.2, mat=PAPER, bevel=0.06).move(0, -0.2, 0)
    snippet(p, "tape_a", (0.03, 0.253, 0.97, 0.667), -8.5, 35.3, 2.25, -0.24, 0, MILK)
    p.sheet(rrect(9.0, 2.6, 0.5, -8.5, 3.4, n=2), GRAPH, t=0.5, mat=PLASTIC, bevel=0.12).move(0, -0.5, 0)
    p.group(m).turn(30, "Z").move(0, 20.4, 0)
    for z in (5, 12, 19, 26, 33, 40):
        dot(p, 0.4, z, 0.5, WARM, 19.0, 4.5, ph=2.0 + (z // 7 % 4) / 4)
    return p


def my_gate_front():
    """The face of the deck over the opening, and the thin lip under it."""
    p = Piece(208)
    f = GH - GO
    face = "#8d87a6"
    p.sheet(rect(GW, f, GW / 2, GO), face, t=1.2, mat=TIN, bevel=0.2).move(0, -2.6, 0)
    p._quad((0, -2.4, GO), (0, 0, f), (0, 24, 0), shade(face, 0.7), TIN)
    p.neon([(0.5, GO + 0.1), (GW - 0.5, GO + 0.1)], MAG, r=0.28, y=-3.0, glow=6)
    clips(p, [(8 + 12 * i, GO + 0.1) for i in range(5)], y=-2.7)
    # meters
    for x in (9.4, 23.4):
        p.sheet(rrect(12.4, 7.4, 0.6, x, GO + 2.4, n=3), SOOT, t=0.5, mat=PLASTIC, bevel=0.15).move(0, -3.1, 0)
        p.sheet(rect(11.2, 6.2, x, GO + 3.0), MILK, t=0, mat=PAPER).move(0, -3.14, 0)
        p.printed("vu_meter", x, GO + 6.1, 6.0, -3.18, 0, MILK)
        p.neon([(x - 5.2, GO + 9.0), (x + 5.2, GO + 9.0)], WARM, r=0.14, y=-3.5, glow=7)
    p.sheet(rrect(15.4, 7.4, 0.6, 39.6, GO + 2.4, n=3), SOOT, t=0.5, mat=PLASTIC, bevel=0.15).move(0, -3.1, 0)
    eq(p, 39.6, GO + 3.0, 14.2, 6.2, 18, -3.14)
    for i, (x, r) in enumerate(((52.3, 2.7), (59.3, 2.7))):
        knob(p, x, GO + 6.1, r, -2.6, SOOT, deg=(-60, 45)[i], n=24)
        for k in range(9):
            a = math.radians(225 - 270 * k / 8)
            p.decal(shift(rect(0.6, 0.16, r * 1.22, -0.08), x, GO + 6.1, 1, math.degrees(a)), MILK, PAPER, y=-2.63)
    for x in (1.3, GW - 1.3):
        for z in (1.3, f - 1.3):
            screw(p, x, GO + z, 0.5, -2.6)
    p.slab(GW + 1.5, 1.4, 2.4, K, layers=2).move(GW / 2, -3.4, GH)
    # the lip, with the keys
    p.slab(GW, 1.0, 0.8, K, layers=1).move(GW / 2, -2.8, 0)
    return p


# --- the DJ: fifty-five metres, two real turntables, one evening that never ends ------------------------------------------------------
def my_dj_body():
    """Desk, chest and shoulders. The records, the head, the arms and the cone in the chest are pieces of their own."""
    p = Piece(209)
    W, H = 54, 15
    # desk
    for i, (x, w, c) in enumerate(((-18, 18, NIGHT), (0, 18, PLUM), (18, 18, NIGHT))):
        p.sheet(rect(w - 0.15, H - 2.4, x, 1.2), c, t=0.8, holes=[circle(3.95, 26, x + (3.2 if x > 0 else -3.2), 7.4)] if x else ()).move(0, 0, 0)
    case(p, W, 11, H - 2.4, NIGHT, z=1.2)
    p._quad((-W / 2, 6.0, 1.2), (W, 0, 0), (0, 0, H - 2.4), "#120f1a", CARD)
    p.slab(W + 2.4, 13, 2.2, K, layers=2).move(0, -1.4, H - 1.6)
    p.slab(W + 1.4, 13, 1.4, K, layers=1).move(0, -0.8, 0)
    for s in (-1, 1):
        speaker(p, s * 21.2, 7.4, 3.98, n=26, cap_=(MAG, None, BLU)[s + 1], ring=(MAG, None, BLU)[s + 1], screws=6)
        pane(p, s * 12.4, 3.2, 2.4, 2.6, (WARM, None, "#ff9f6a")[s + 1])
        pane(p, s * 12.4, 8.4, 2.4, 2.6, ("#8fd4ff", None, WARM)[s + 1])
        balcony(p, s * 12.4, 7.6, 4.0, d=1.6, green=1)
    p.sheet(rrect(16.4, 6.4, 0.7, 0, 5.6, n=3), SOOT, t=0.5, mat=PLASTIC, bevel=0.15).move(0, -0.5, 0)
    eq(p, 0, 6.3, 15.2, 5.0, 20, -0.54)
    p.box(3.4, 0.4, 3.4, "#a02468", mat=WOOD).move(-4.6, -0.1, 1.3)
    screw(p, -3.4, 3.0, 0.2, -0.3, BRASS)
    awning(p, -4.6, 5.3, 4.6, 1.6, 0.7, KNIT, MILK, 0, stripes=5, alt="#c02c78")
    pane(p, 4.4, 1.9, 5.0, 2.2, WARM, n=2)
    p.neon([(-W / 2 - 0.6, H - 1.75), (W / 2 + 0.6, H - 1.75)], MAG, r=0.22, y=-1.75, glow=6)
    # on the desk: two decks tipped towards the street, a mixer between them
    for s in (-1, 1):
        m = p.mark()
        p.sheet(rrect(19.4, 16.6, 1.0, 0, -8.3, n=3), "#5a4a86", t=1.8, mat=PLASTIC, bevel=0.3)
        p.sheet(circle(7.55, 40), "#8d87a6", t=0.5, mat=TIN, bevel=0.16).move(0, -0.5, 0)
        dot(p, -8.4, -7.0, 0.5, REDN, -0.3, 4)
        p.sheet(rrect(1.0, 6.0, 0.3, 8.6, -7.6, n=2), INK, t=0, mat=PLASTIC).move(0, -0.05, 0)
        p.box(1.7, 0.7, 0.9, MILK, mat=PLASTIC, bottom=True).move(8.6, -0.3, -4.2)
        turned(p, [(1.3, 0), (1.3, -0.8, SOOT, PLASTIC), (0.7, -1.0, SILVER, TIN), (0.7, -1.9, SILVER, TIN), (0, -1.9, SOOT, PLASTIC)], 14, 8.3, 6.6)
        cable(p, [(8.3, -1.7, 6.6), (8.0, -1.8, 2.5), (6.8, -1.6, 0.2), (5.0, -1.0, -2.2)], 0.28, SILVER, 6, 3)
        p.box(1.0, 0.5, 1.9, SOOT, mat=PLASTIC, bottom=True).turn(40, "Y").move(4.6, -0.9, -3.4)
        p.group(m).turn(-38, "X").move(s * 15.6, 5.6, H + 6.9)
    m = p.mark()
    p.sheet(rrect(9.6, 13.0, 0.6, 0, -6.5, n=2), SOOT, t=1.6, mat=PLASTIC, bevel=0.2)
    for i in range(3):
        for j in range(3):
            knob(p, -2.9 + 2.9 * i, 4.9 - 2.4 * j, 0.78, 0, (MILK, MAG, BLU)[j], deg=(-80, 20, 60, -10, 95, -45, 30, -60, 80)[i * 3 + j], n=12, mark=INK)
        p.sheet(rect(0.4, 4.6, -2.9 + 2.9 * i, -6.0), INK, t=0, mat=PLASTIC).move(0, -0.05, 0)
        p.box(1.3, 0.8, 0.7, MILK, mat=PLASTIC, bottom=True).move(-2.9 + 2.9 * i, -0.3, (-4.2, -2.6, -5.0)[i])
    p.group(m).turn(-38, "X").move(0, 4.6, H + 5.4)
    # chest: a loudspeaker in a denim jacket
    y, z0 = 9.6, H - 1.0
    p.sheet(rrect(21, 21, 2.4, 0, z0, n=4), PLUM, t=1.0, bevel=0.3, holes=[circle(5.9, 32, 0, z0 + 11.6)]).move(0, y, 0)
    case(p, 20.4, 7.0, 20, NIGHT, y=y + 0.9, z=z0)
    p._quad((-9, y + 5.5, z0), (18, 0, 0), (0, 0, 20), "#120f1a", CARD)
    turned(p, [(6.7, 0.02), (6.7, -0.55, SOOT, PLASTIC), (6.45, -0.75, shade(SOOT, 1.7), PLASTIC), (5.95, -0.75, SOOT, PLASTIC), (5.8, 0.3, shade(SOOT, 0.7), PLASTIC)], 32, 0, z0 + 11.6, y)
    denim = "#3f5fb0"
    for s in (-1, 1):
        o = [(s * 2.2, z0), (s * 11.4, z0), (s * 11.9, z0 + 16.0), (s * 10.6, z0 + 20.6), (s * 5.2, z0 + 21.9), (s * 8.2, z0 + 15.2), (s * 7.4, z0 + 6.4)]
        p.sheet(o[::s], denim, t=0.8, mat=DENIM, bevel=0.2).move(0, y - 1.3, 0)
        lap = [(s * 5.2, z0 + 21.9), (s * 8.2, z0 + 15.2), (s * 10.2, z0 + 13.0), (s * 10.9, z0 + 17.2), (s * 8.6, z0 + 21.4)]
        p.sheet(lap[::-s], shade(denim, 1.25), t=0.5, mat=DENIM, bevel=0.15).move(0, y - 1.8, 0)
        p.stitch([(s * 2.8, z0 + 0.6), (s * 7.9, z0 + 6.6), (s * 8.7, z0 + 14.8)], y=y - 1.36, color="#e8c890", dash=0.8, gap=0.5, w=0.16, closed=False)
        p.stitch([(s * 6.0, z0 + 21.2), (s * 8.7, z0 + 15.6), (s * 10.0, z0 + 13.9), (s * 10.4, z0 + 17.0)], y=y - 1.86, color="#e8c890", dash=0.6, gap=0.4, w=0.13, closed=False)
        for k in range(2):
            cap(p, s * (6.0 + 1.5 * k), z0 + 2.4 + 3.4 * k, 0.75, BRASS, y - 1.35)
        # shoulders: two knobs
        turned(p, [(3.7, 2.4), (3.7, -0.4, denim, DENIM), (3.4, -0.8, shade(denim, 1.2), DENIM), (2.3, -0.8, denim, DENIM), (2.2, -1.4, SOOT, PLASTIC), (1.9, -1.7, shade(SOOT, 1.7), PLASTIC), (0, -1.7, GRAPH, PLASTIC)], 24, s * 12.4, z0 + 17.6, y - 0.6)
    p.printed("smiley", 9.6, z0 + 9.6, 2.6, y - 1.36, -8, denim)
    p.printed("patch", -9.7, z0 + 8.4, 2.8, y - 1.36, 6, denim)
    # chain and medal
    P = [Vector((-6.4 + 12.8 * i / 12, y - 2.3, z0 + 21.2 - 8.0 * (1 - ((i - 6) / 6.0) ** 2) ** 0.8)) for i in range(13)]
    p.wire(P, 0.26, BRASS, TIN, k=5)
    turned(p, [(1.5, 0.3), (1.5, 0, BRASS, TIN), (1.3, -0.12, shade(BRASS, 1.4), TIN), (1.1, 0.0, VINYL, PLASTIC), (0.55, 0.02, VINYL2, PLASTIC), (0, 0.0, MAG, PAPER)], 20, 0, z0 + 12.0, y - 2.6)
    # neck
    p.strip([(-2.8 + (0.9 if i % 2 else 0), z0 + 20.6 + i * 0.6) for i in range(7)], 5, MILK, 0.4, y=y + 0.6)
    p.box(5.2, 4.6, 4.2, shade(K, 0.6)).move(0, y + 3.2, z0 + 20.4)
    return shims(p, W + 5.0, 12, 3, front=2.4, colors=(K, "#a02468", K), t=1.25)


def my_dj_head():
    """The head: a radio with a woollen hat. Pivot at the neck, front at y = 0."""
    p = Piece(210)
    w, h = 20, 13.6
    c = "#d6b888"
    p.sheet(rrect(w, h, 1.6, n=4), c, t=1.0, bevel=0.28, holes=[circle(3.3, 26, s * 5.0, 7.3) for s in (-1, 1)])
    case(p, w - 0.6, 8.4, h - 1.2, shade(c, 0.9), y=0.9)
    p._quad((-9, 2.0, 1), (18, 0, 0), (0, 0, 11), "#120f1a", CARD)
    # eyes: speaker frames, real eyes inside
    for s in (-1, 1):
        turned(p, [(4.1, 0.03), (4.1, -0.5, SOOT, PLASTIC), (3.9, -0.7, shade(SOOT, 1.8), PLASTIC), (3.4, -0.7, SOOT, PLASTIC), (3.25, 0.2, shade(SOOT, 0.7), PLASTIC), (2.6, 0.9, shade(CONE, 0.8), CARD)], 28, s * 5.0, 7.3)
        p.eye(s * 5.0, 7.3, 2.45, 0.9, iris=(MAG, BLU)[s > 0], n=26)
        for k in range(6):
            a = math.radians(30 + 60 * k)
            screw(p, s * 5.0 + math.cos(a) * 3.75, 7.3 + math.sin(a) * 3.75, 0.2, -0.7)
    p.neon([(-8.4, 11.6), (-5.4, 12.6), (-2.6, 12.0)], MAG, r=0.26, y=-0.9, glow=5)
    p.neon([(8.4, 12.3), (5.4, 12.7), (2.6, 11.7)], MAG, r=0.26, y=-0.9, glow=5)
    # mouth: an equaliser; nose: a knob
    p.sheet(rrect(12.4, 3.2, 0.9, 0, 0.75, n=4), SOOT, t=0.5, mat=PLASTIC, bevel=0.15).move(0, -0.5, 0)
    eq(p, 0, 1.2, 11.0, 2.3, 15, -0.54)
    knob(p, 0, 5.4, 0.95, 0, MAG, deg=30, n=14)
    for s in (-1, 1):
        p.sheet(circle(1.15, 16, s * 8.4, 2.9), "#d86a86", t=0, mat=PAPER).move(0, -0.04, 0)
    # hat
    R, zh = 9.6, h - 0.8
    hat = []
    for i in range(13):
        a = math.pi * i / 12
        hat.append((math.cos(a) * R, zh + math.sin(a) * 6.6))
    p.sheet(hat, ROSE, t=0.8, mat=KNIT, bevel=0.5).move(0, 0.6, 0)
    m = p.mark()
    p.ball(1.0, ROSE, 20, 5, KNIT, z1=0.5)
    p.group(m).size(R, 4.6, 6.6).move(0, 4.6, zh)
    p.sheet(rrect(21.4, 2.7, 1.2, 0, zh - 1.1, n=4), shade(ROSE, 1.5), t=1.6, mat=KNIT, bevel=0.5).move(0, -0.7, 0)
    for i in range(11):
        p.decal(rect(0.28, 2.0, -9.0 + 1.8 * i, zh - 0.75), shade(ROSE, 0.8), KNIT, y=-0.74)
    p.ball(1.7, MILK, 10, 6, KNIT).move(0, 4.0, zh + 7.6)
    # headphones over the hat
    zc, ro = 7.4, 13.4
    ring = lambda r, n=26: [(math.cos(math.radians(-2 + 184 * i / n)) * r * 0.99, zc + math.sin(math.radians(-2 + 184 * i / n)) * r * 1.08) for i in range(n + 1)]
    p.sheet(ring(ro) + ring(ro - 1.3)[::-1], SOOT, t=2.6, mat=PLASTIC, bevel=0.25).move(0, 2.6, 0)
    p.neon([(math.cos(math.radians(a)) * (ro - 0.65) * 0.99, zc + math.sin(math.radians(a)) * (ro - 0.65) * 1.08) for a in range(16, 165, 8)], BLU, r=0.2, y=2.2, glow=6)
    for s in (-1, 1):
        lying(p, [(3.9, 0.0), (4.6, 0.4, ROSE, KNIT), (4.7, 1.3, ROSE, KNIT), (4.2, 1.8, shade(ROSE, 0.7), KNIT), (4.2, 2.0, INK, PLASTIC), (5.1, 2.05, SOOT, PLASTIC), (5.1, 3.3, SOOT, PLASTIC), (4.6, 3.8, shade(SOOT, 1.7), PLASTIC), (3.2, 3.9, GRAPH, PLASTIC), (3.0, 4.1, SILVER, TIN), (2.2, 4.1, MAG, PULSE), (0, 4.2, GRAPH, PLASTIC)], 24, s, s * 9.9, 4.2, zc)
    return p


def my_dj_arm():
    """A denim sleeve. Pivot at the shoulder, points right, elbow at 13."""
    p = Piece(211)
    d = "#3f5fb0"
    m = p.mark()
    p.tube(2.5, 12.2, d, 16, r2=2.05, mat=DENIM, open_=True)
    p.tube(2.35, 1.5, shade(d, 1.25), 16, mat=DENIM).move(0, 0, 11.4)
    p.ball(2.5, d, 16, 9, DENIM)
    p.ball(2.0, shade(K, 0.95), 14, 8, CARD).move(0, 0, 13.0)
    p.group(m).turn(90, "Y")
    p.stitch([(0.8, 0.55), (11.2, 0.45)], y=-2.42, color="#e8c890", dash=0.8, gap=0.5, w=0.15, closed=False)
    p.stitch([(11.7, -0.9), (11.7, 0.9)], y=-2.45, color="#e8c890", dash=0.5, gap=0.35, w=0.13, closed=False)
    return p


def my_dj_fore():
    """Forearm and hand. Pivot at the elbow, points right, palm at 13, looking at us."""
    p = Piece(212)
    m = p.mark()
    p.tube(1.75, 10.4, K, 16, r2=1.35, mat=CARD, open_=True)
    p.ball(1.95, shade(K, 0.95), 14, 9, CARD)
    for z, c in ((7.6, MAG), (8.3, MILK), (9.0, BLU)):
        p.tube(1.72, 0.5, c, 14, mat=PLASTIC, open_=True).move(0, 0, z)
    p.tube(1.65, 1.5, ROSE, 14, r2=1.9, mat=KNIT, open_=True).move(0, 0, 10.0)
    p.group(m).turn(90, "Y")
    # felt glove
    o = smooth([(10.9, -1.6), (12.2, -2.3), (15.2, -2.3), (15.9, -1.0), (15.9, 1.2), (15.2, 2.3), (12.2, 2.3), (10.9, 1.6)], 1)
    p.sheet(o, MILK, t=1.8, mat=KNIT, bevel=0.4).move(0, -0.9, 0)
    for a, z, L in ((-19, -1.75, 3.0), (-6, -0.62, 3.8), (6, 0.62, 3.8), (19, 1.75, 3.1)):
        m = p.mark()
        p.sheet(rrect(L + 1.0, 1.12, 0.55, L / 2, -0.56, n=3), MILK, t=1.2, mat=KNIT, bevel=0.3)
        p.group(m).turn(-a, "Y").move(15.2, -0.6, z)
    m = p.mark()
    p.sheet(rrect(3.4, 1.25, 0.6, 1.2, -0.62, n=3), MILK, t=1.2, mat=KNIT, bevel=0.3)
    p.group(m).turn(-62, "Y").move(12.4, -0.8, 1.9)
    p.sheet(circle(1.15, 18, 13.5, 0), MAG, t=0.1, mat=KNIT).move(0, -1.0, 0)
    return p


def my_disc():
    """A record, seven metres in radius, spindle hole at the origin, facing us."""
    p = Piece(213)
    record(p, 0, 0, 7.0, label="disc_a", paper=MAG, n=44, ridges=5, t=0.35)
    for i in range(24):
        a = math.tau * i / 24
        p.decal(shift(rect(0.30, 0.10, 6.62, -0.05), 0, 0, 1, math.degrees(a)), MILK, PAPER, y=-0.10)
    p.decal(shift(rect(1.5, 0.7, 3.9, -0.35), 0, 0, 1, 35), MILK, PAPER, y=-0.12)
    return p


# --- scenery that turns, dances and blows ---------------------------------------------------------------------------------------------
def my_stand():
    """What holds up things that turn: two plugs leaning on each other, axle at 26 m, a kiosk at their feet."""
    p = Piece(214)
    H = 26.0
    boards(p, 17, 5.2, NIGHT, 1, back=6.5, patches=1, y=0)
    ledge(p, 17, 7.2, 6.6, K, h=1.4)
    pane(p, -5.6, 1.6, 2.2, 2.2, WARM)
    pane(p, 5.6, 1.6, 2.2, 2.2, "#ff9f6a")
    p.panel(3.6, 3.4, WINDOW, "#ff86b8", 0, -0.05, 0.6, ((60, 0), (62, 0), (62, 1), (60, 1)))
    p.sheet(rect(4.6, 4.2, 0, 0.2), SOOT, t=0.3, mat=PLASTIC, holes=[rect(3.6, 3.2, 0, 0.7)], bevel=0.06).move(0, -0.3, 0)
    awning(p, 0, 5.4, 5.6, 1.6, 0.7, KNIT, MILK, 0, stripes=6, alt="#c02c78")
    for s, c in ((-1, BLU), (1, MAG)):
        m = p.mark()
        L = math.hypot(9.0, H - 6.6) + 0.4
        jack(p, L, 1.0, c, 12, tip=False, ribs=2)
        p.group(m).turn(math.degrees(math.atan2(-s * 9.0, H - 6.6)), "Y").move(s * 9.0, 2.6, 6.6)
    lolly(p, (-6.6, 12.4), (6.6, 12.4), 0.9, y=1.7, t=0.4, bolt=False)
    turned(p, [(2.1, 2.0), (2.1, -0.4, "#8d87a6", TIN), (1.8, -0.8, SILVER, TIN), (0.9, -0.8, "#8d87a6", TIN), (0.7, -1.4, SILVER, TIN), (0, -1.4, MAG, PULSE)], 20, 0, H, 1.6)
    fence(p, -8.2, 8.2, 6.6, -0.3, 1.1, 1.6)
    return shims(p, 20.0, 7.0, 3, front=3.0, colors=(K, NIGHT, K), t=1.25)


def my_player():
    """A record player standing on its edge, fifty metres high. Its record turns (a piece of its own), so does the talk of its tenants."""
    p = Piece(221)
    W, H, g = 46.0, 50.0, 6.6
    wood = "#a8663c"
    # ground floor
    boards(p, W - 5, g - 1.4, NIGHT, 3, back=6.5, patches=1)
    ledge(p, W - 3, 7.6, g, K, h=1.4)
    for i, x in enumerate((-17.4, -12.6, 12.6, 17.4)):
        pane(p, x, 1.3, 3.0, 2.5, (WARM, "#ff9f6a", "#8fd4ff", WARM)[i])
    p.panel(7.2, 3.6, WINDOW, "#ff86b8", 0, -0.05, 0.6, ((60, 0), (63, 0), (63, 1), (60, 1)))
    p.sheet(rect(8.4, 4.5, 0, 0.2), SOOT, t=0.3, mat=PLASTIC, holes=[rect(7.2, 3.4, 0, 0.7)], bevel=0.06).move(0, -0.3, 0)
    awning(p, 0, 5.5, 9.4, 1.7, 0.8, KNIT, MILK, 0, stripes=9, alt="#c02c78")
    # plinth: a walnut frame round a cream plate
    p.sheet(rrect(W, H - g, 2.0, 0, g, n=3), wood, t=1.4, mat=WOOD, bevel=0.4, holes=[rrect(W - 5.0, H - g - 5.0, 1.0, 0, g + 2.5, n=2)]).move(0, 0, 0)
    p.sheet(rect(W - 4.6, H - g - 4.6, 0, g + 2.3), "#c9b68e", t=0, mat=PAPER).move(0, 0.55, 0)
    case(p, W - 0.8, 6.0, H - g - 1.0, shade(wood, 0.8), y=1.4, z=g + 0.5, mat=WOOD)
    p.slab(W + 1.6, 8.2, 1.4, K, layers=1).move(0, -0.6, H)
    cx, cz = -3.4, 28.4
    p.sheet(circle(16.5, 56, cx, cz), "#8d87a6", t=0.8, mat=TIN, bevel=0.2).move(0, -0.1, 0)
    for i in range(48):
        a = math.tau * i / 48
        p.decal(shift(rect(0.50, 0.42, 15.95, -0.21), cx, cz, 1, math.degrees(a)), INK, PLASTIC, y=-0.13)
    p.neon(circle(17.05, 48, cx, cz), VIO, r=0.24, y=0.2, closed=True, glow=6)
    p.tube(1.5, 1.6, SILVER, 14, mat=TIN).turn(90, "X").move(cx, 0.3, cz)
    # tone arm base
    turned(p, [(3.6, 0.5), (3.6, -0.5, SOOT, PLASTIC), (3.2, -0.8, shade(SOOT, 1.7), PLASTIC), (0, -0.8, GRAPH, PLASTIC)], 24, 17.0, 43.0)
    # speed: 33 is lit, 45 is not
    sign(p, "33", 16.9, 32.4, 2.5, MAG, y=0.15, r=0.16, glow=6)
    for u, c in ((-0.42, "4"), (0.46, "5")):
        for line in STROKES[c][1:]:
            p.wire([(16.9 + (u - 0.28 + q[0]) * 2.0, 0.25, 28.4 + q[1] * 2.0) for q in line], 0.11, "#8d87a6", PLASTIC, k=5)
    knob(p, 17.0, 23.2, 2.1, 0.5, SOOT, deg=-40, n=20)
    for k in range(7):
        a = math.radians(225 - 45 * k)
        p.decal(shift(rect(0.6, 0.18, 2.6, -0.09), 17.0, 23.2, 1, math.degrees(a)), INK, PAPER, y=0.52)
    p.sheet(rrect(1.1, 8.0, 0.5, 17.0, 11.2, n=3), SOOT, t=0.2, mat=PLASTIC, bevel=0.06).move(0, 0.35, 0)
    p.box(3.0, 1.0, 1.3, MILK, mat=PLASTIC, bottom=True).move(17.0, -0.05, 15.4)
    for i in range(7):
        p.decal(rect(0.8, 0.12, 19.0, 11.8 + 1.1 * i), INK, PAPER, y=0.52)
    # tenants in the frame, one lamp, one cat
    for i, (x, z) in enumerate(((-18.3, 11.5), (-18.3, 45.2), (11.6, 11.5))):
        port(p, x, z, 1.25, ("#8fd4ff", WARM, "#ff9f6a")[i], n=18, y=0.5)
    dot(p, 20.4, 47.2, 0.5, REDN, 0.2, 5)
    for x in (-W / 2 + 1.25, W / 2 - 1.25):
        for z in (g + 1.25, H - 1.6):
            screw(p, x, z, 0.55, 0, BRASS)
    p.printed("stamp_moon", -18.6, 40.4, 2.5, 0.5, -8, "#c9b68e")
    plant(p, -17.0, H + 1.4, -0.4, 2.2)
    plant(p, -13.8, H + 1.4, -0.2, 1.6, MAG)
    cat(p, 9.0, H + 1.4, -0.6, 2.0)
    lights(p, (-19.0, -0.4, H + 6.0), (5.0, -0.4, H + 6.0), 2.0, (MAG, WARM, BLU, WARM), 13, 0.26)
    for x in (-19.0, 5.0):
        p.stick((x, -0.2, H + 1.2), (x, -0.4, H + 6.4), 0.14, "#c98f4e", 5, WOOD)
    return shims(p, W, 7.0, 3, front=2.6, colors=(K, PLUM, K), t=1.25)


def my_ferris():
    """The big wheel, a reel of course. Axle at the origin; the cabins are pinned on at 15.4 m."""
    p = Piece(215)
    R = 16.0
    holes = []
    for k in range(3):
        a0 = 90 + 120 * k
        holes.append(arc(R - 2.6, a0 - 38, a0 + 38, 10) + arc(5.6, a0 + 24, a0 - 24, 5))
    p.sheet(circle(R, 48), "#b9b2c8", t=0.7, mat=TIN, holes=holes, bevel=0.2)
    for h in holes:
        p.neon(offset(h, 0.45), BLU, r=0.17, y=-0.25, closed=True, glow=5)
    for k in range(3):
        a = math.radians(30 + 120 * k)
        x, z = math.cos(a), math.sin(a)
        port(p, x * 10.6, z * 10.6, 1.35, (WARM, "#ff9f6a", "#8fd4ff")[k], n=18)
        for q in (-1, 1):
            screw(p, x * 13.0 - z * q * 2.6, z * 13.0 + x * q * 2.6, 0.34, 0)
    turned(p, [(4.4, 0.1), (4.4, -0.6, SOOT, PLASTIC), (4.0, -0.9, shade(SOOT, 1.7), PLASTIC), (2.2, -0.9, SOOT, PLASTIC), (2.0, -1.4, SILVER, TIN), (1.4, -1.6, SILVER, TIN), (1.3, -1.4, MAG, PULSE), (0, -1.4, MAG, PULSE)], 24)
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        screw(p, math.cos(a) * 3.1, math.sin(a) * 3.1, 0.34, -0.9)
    for i in range(24):
        a = math.tau * i / 24
        if i % 3:
            dot(p, math.cos(a) * (R - 0.6), math.sin(a) * (R - 0.6), 0.28, (MAG, WARM)[i % 2], -0.2, 4.5, ph=2.0 + (i % 4) / 4)
        else:                                                      # a pin for a cabin
            p.stick((math.cos(a) * 15.4, 0, math.sin(a) * 15.4), (math.cos(a) * 15.4, -3.55, math.sin(a) * 15.4), 0.17, SILVER, 6, TIN)
            p.sheet(circle(0.42, 10, math.cos(a) * 15.4, math.sin(a) * 15.4), BRASS, t=0.22, mat=TIN, bevel=0.07).move(0, -3.7, 0)
    # what is left on the reel
    turned(p, [(8.8, 1.6), (8.8, 0.8, "#6b4433", PLASTIC), (7.6, 0.75, "#9a6846", PLASTIC), (7.5, 0.85, "#6b4433", PLASTIC), (5.0, 0.8, "#9a6846", PLASTIC)], 40)
    return p


def my_tonearm():
    """The arm of the big record. Pivot at the origin; the needle is 19 m to the left and 6 down. Somebody sits in the head."""
    p = Piece(216)
    turned(p, [(2.4, 1.0), (2.4, -0.6, SOOT, PLASTIC), (2.0, -1.0, shade(SOOT, 1.7), PLASTIC), (1.1, -1.0, SILVER, TIN), (1.0, -1.8, SILVER, TIN), (0, -1.8, shade(SILVER, 1.2), TIN)], 20)
    cable(p, [(3.6, -0.6, 0.9), (0, -0.6, 0), (-7.0, -0.7, -1.2), (-13.0, -0.8, -2.6), (-17.0, -0.8, -5.0)], 0.42, SILVER, 8, 4)
    m = p.mark()
    p.tube(1.5, 3.2, SOOT, 14, mat=PLASTIC).turn(90, "Y")
    p.tube(1.6, 0.5, SILVER, 14, mat=TIN).turn(90, "Y").move(0.9, 0, 0)
    p.group(m).turn(-14, "Y").move(2.4, -0.6, 0.6)
    m = p.mark()
    p.sheet(rrect(2.6, 4.6, 0.5, 0, -4.6, n=2), MAG, t=1.7, mat=PLASTIC, bevel=0.18)
    p.panel(1.5, 1.5, WINDOW, WARM, 0, -0.05, -2.6, ((70, 0), (71, 0), (71, 1), (70, 1)))
    dot(p, 0, -5.0, 0.32, "#fff0c0", 0.4, 7)
    p.group(m).turn(38, "Y").move(-17.4, -1.4, -4.6)
    return p


def limb(p, pts, turn, glove="#e6dcc0", cuff=MAG):
    """A cable for an arm and a stuffed glove at its end."""
    cable(p, pts, 0.26, SOOT, 6, 3)
    m = p.mark()
    s = 1 if pts[-1][0] > 0 else -1
    for a, k in ((-24, 1.0), (0, 1.15), (24, 1.0), (74, 0.8)):
        tip = (math.sin(math.radians(a * -s)) * 1.5 * k, 0, 0.2 + math.cos(math.radians(a)) * 1.5 * k)
        p.stick((0, 0, 0.2), tip, 0.27, glove, 6, PAPER)
        p.ball(0.27, glove, 6, 4, PAPER).move(*tip)
    p.ball(0.72, glove, 10, 6, PAPER)
    p.tube(0.5, 0.4, cuff, 10, mat=KNIT).move(0, 0, -0.9)
    x, y, z = pts[-1]
    p.group(m).turn(turn, "Y").move(x, y, z + 0.5)


def feet(p, x, shoe, sock):
    for s in (-1, 1):
        q = s * x
        for i in range(4):
            p.tube(0.52, 0.5, (sock, MILK)[i % 2], 10, mat=KNIT, open_=True).move(q, 1.6, 0.7 + 0.5 * i)
        p.sheet(smooth([(q - s * 0.6, 0), (q + s * 1.9, 0), (q + s * 2.0, 0.7), (q + s * 0.8, 1.15), (q - s * 0.6, 1.25)][::s], 1), shoe, t=1.5, mat=PLASTIC, bevel=0.15).move(0, 0.7, 0)
        p.sheet(circle(0.36, 10, q + s * 0.05, 0.78), MILK, t=0, mat=PAPER).move(0, 0.67, 0)
        p.sheet(rrect(2.5, 0.26, 0.12, q + s * 0.63, 0, n=2), MILK, t=1.7, mat=PLASTIC, bevel=0.05).move(0, 0.6, 0)


def my_dancer():
    """A speaker that cannot stand still. Ten metres in its socks."""
    p = Piece(217)
    w, h, z0 = 6.6, 8.2, 2.6
    c = "#4a5fae"
    p.sheet(rrect(w, h, 0.5, 0, z0, n=3), c, t=0.6, bevel=0.18, holes=[circle(2.32, 24, 0, z0 + 2.9)])
    case(p, w - 0.1, 3.6, h - 0.5, NIGHT, y=0.6, z=z0 + 0.2)
    p._quad((-w / 2 + 0.3, 0.5, z0 + h - 0.05), (w - 0.6, 0, 0), (0, 3.6, 0), shade(c, 1.3), CARD)
    speaker(p, 0, z0 + 2.9, 2.35, n=24, cap_=MAG, screws=6)
    feet(p, 1.7, MAG, MAG)
    for s in (-1, 1):
        p.eye(s * 1.45, z0 + 6.75, 0.92, 0.0, iris=(BLU, MAG)[s > 0], n=18)
        limb(p, [(s * 3.2, 1.4, z0 + 4.6), (s * 4.5, 1.0, z0 + 4.4), (s * 4.9, 0.6, z0 + 6.2), (s * 5.2, 0.4, z0 + 7.6)], s * 10)
    corners(p, w, h, z=z0, s=1.0)
    return p


def my_dancer_b():
    """Its thin friend, never painted. One hand on the hip."""
    p = Piece(224)
    w, h, z0 = 4.7, 11.6, 2.6
    c = "#c39a66"
    p.sheet(rrect(w, h, 0.5, 0, z0, n=3), c, t=0.6, bevel=0.18, holes=[circle(1.72, 18, 0, z0 + 2.3), circle(1.18, 16, 0, z0 + 5.75)])
    case(p, w - 0.1, 3.4, h - 0.5, shade(c, 0.72), y=0.6, z=z0 + 0.2)
    p._quad((-w / 2 + 0.3, 0.5, z0 + h - 0.05), (w - 0.6, 0, 0), (0, 3.4, 0), shade(c, 1.2), CARD)
    speaker(p, 0, z0 + 2.3, 1.74, n=18, cap_=BLU, screws=4, rim=SOOT)
    speaker(p, 0, z0 + 5.75, 1.2, n=16, cap_=BLU, screws=0, rim=SOOT)
    feet(p, 1.25, BLU, "#8f3f8f")
    for s in (-1, 1):
        p.eye(s * 1.02, z0 + 8.7, 0.80, 0.0, iris="#5fbf3a", n=16)
    p.sheet(rect(1.5, 0.34, 0, z0 + 10.05), MAG, t=0.12, mat=TAPE, bevel=0).move(0, -0.13, 0).move(0, 0, 0)
    limb(p, [(2.3, 1.4, z0 + 6.2), (3.7, 0.9, z0 + 6.4), (4.2, 0.6, z0 + 8.6), (4.0, 0.4, z0 + 10.2)], 6, cuff=BLU)
    cable(p, [(-2.3, 1.4, z0 + 6.2), (-4.6, 1.0, z0 + 6.0), (-4.4, 0.6, z0 + 4.2), (-2.4, 0.2, z0 + 3.9)], 0.26, SOOT, 6, 3)
    p.ball(0.72, "#e6dcc0", 10, 6, PAPER).move(-2.35, -0.1, z0 + 3.9)
    # an aerial for a hat
    p.stick((-1.2, 1.6, z0 + h), (-2.0, 1.6, z0 + h + 2.8), 0.07, SILVER, 5, TIN)
    dot(p, -2.0, z0 + h + 2.9, 0.24, MAG, 1.6, 6)
    return p


def my_bass():
    """A stage monitor: a wedge on the pavement that looks up at whoever performs. Its two cones are pieces of their own;
    they sit at x = -5.4 and 5.4, y = 0.1, z = 4.1, tipped back by 46 degrees."""
    p = Piece(218)
    w, y0, y1, z0, z1 = 21.0, -2.6, 3.0, 1.3, 7.0
    L = math.hypot(y1 - y0, z1 - z0)
    tip = math.degrees(math.atan2(y1 - y0, z1 - z0))
    # front lip with an equaliser, cheeks, back
    p.sheet(rect(w, z0 + 0.1), PLUM, t=0.4, bevel=0.1).move(0, y0, 0)
    eq(p, 0, 0.35, 13.0, 0.72, 26, y0 - 0.04)
    for s in (-1, 1):
        side = [(y0, 0), (y1 + 0.4, 0), (y1 + 0.4, z1 - 0.1), (y1, z1), (y0, z0)]
        x = s * w / 2
        f = [p.bm.verts.new((x, q[0], q[1])) for q in side]
        fc = p.bm.faces.new(f if s > 0 else f[::-1])
        p._paint((fc,), "#5a2f70", CARD)
    # the sloping face
    m = p.mark()
    p.sheet(rrect(w, L, 0.5, 0, 0, n=2), SOOT, t=0.45, mat=PLASTIC, bevel=0.13, holes=[circle(3.35, 28, s * 5.4, L / 2) for s in (-1, 1)])
    p._quad((-w / 2 + 0.3, 2.9, 0.1), (w - 0.6, 0, 0), (0, 0, L - 0.2), INK, CARD)
    for s in (-1, 1):
        turned(p, [(3.75, 0.02), (3.75, -0.3, SOOT, PLASTIC), (3.6, -0.42, shade(SOOT, 1.9), PLASTIC), (3.3, -0.42, SOOT, PLASTIC), (3.2, 0.25, shade(SOOT, 0.7), PLASTIC)], 28, s * 5.4, L / 2)
        p.neon(circle(3.95, 32, s * 5.4, L / 2), (MAG, BLU)[s > 0], r=0.12, y=-0.15, closed=True, glow=6)
        for k in range(6):
            a = math.radians(60 * k)
            screw(p, s * 5.4 + math.cos(a) * 3.45, L / 2 + math.sin(a) * 3.45, 0.17, -0.42)
    for i in range(3):                                             # this way up
        z = 1.7 + 1.55 * i
        p.neon(bent([(-0.85, z), (0, z + 0.95), (0.85, z)], 0.2), WARM, r=0.09, y=-0.15, glow=6)
        phase(p, 2.0 + i / 4)
    corners(p, w, L, s=1.0)
    p.group(m).turn(-tip, "X").move(0, y0, z0)
    p.box(w - 0.4, 0.6, 0.5, K).move(0, y1, z1 - 0.35)
    p._quad((-w / 2 + 0.2, y1 - 0.1, 0), (w - 0.4, 0, 0), (0, 0, z1 - 0.2), INK, CARD)      # the back wall: no looking through over the cones
    cable(p, [(w / 2 - 0.2, 2.4, 1.2), (w / 2 + 1.6, 2.0, 0.8), (w / 2 + 2.6, 1.0, 0.3), (w / 2 + 4.4, 1.6, 0.3), (w / 2 + 6.0, 0.6, 0.3)], 0.2, MAG, 6, 3)
    return p


def my_cone():
    """The part that moves: a paper cone six metres in radius with a dust cap that glows. Faces us."""
    p = Piece(219)
    r = 6.0
    turned(p, [(r * 0.99, 0.5), (r * 0.97, -0.05, shade(SOOT, 1.2), PLASTIC), (r * 0.90, -0.42, shade(SOOT, 1.6), PLASTIC), (r * 0.83, 0.1, shade(SOOT, 0.8), PLASTIC), (r * 0.58, 1.3, CONE, CARD), (r * 0.555, 1.22, shade(CONE, 1.35), CARD), (r * 0.31, 2.4, shade(CONE, 0.8), CARD),
               (r * 0.28, 1.9, shade(CONE, 0.6), PAPER), (r * 0.17, 1.42, MAG, PULSE), (0, 1.2, MAG, PULSE)], 32)
    return p


def my_horn():
    """A gramophone horn hanging from a balloon, mouth down at the origin. What comes out of it is heavy."""
    p = Piece(220)
    n = 28
    before = p._begin()
    rows = []
    prof = [(7.6, 0.0), (7.2, 0.25), (5.4, 1.4), (3.8, 3.4), (2.5, 6.4), (1.5, 10.0), (0.9, 13.0)]
    for j, (r, z) in enumerate(prof):
        f = max(0.0, 1 - j / 4) * 0.10
        rows.append([p.bm.verts.new((math.cos(math.tau * i / n) * r * (1 + f * math.cos(math.tau * i / n * 7)), math.sin(math.tau * i / n) * r * (1 + f * math.cos(math.tau * i / n * 7)), z)) for i in range(n)])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            k = (i + 1) % n
            fc = p.bm.faces.new((a[i], a[k], b[k], b[i]))
            fc.smooth = True
            p._paint((fc,), shade("#d9a441", (1.0, 0.78)[(i // 2) % 2]), TIN)
    p._end(before)
    # the dark throat, seen from below
    spun(p, [(6.95, 0.02), (5.7, 0.7, "#8a5a2a", TIN), (4.4, 1.8, "#5a3a24", TIN), (0.1, 5.0, INK, PLASTIC)], 20)
    for f in {f for v in p.last for f in v.link_faces}:
        f.normal_flip()
    p.wire([(math.cos(math.tau * i / 28) * 7.6 * (1 + 0.1 * math.cos(math.tau * i / 28 * 7)), math.sin(math.tau * i / 28) * 7.6 * (1 + 0.1 * math.cos(math.tau * i / 28 * 7)), 0) for i in range(28)], 0.16, BRASS, TIN, closed=True, k=5)
    p.neon([(math.cos(math.radians(q)) * 7.0, math.sin(math.radians(q)) * 7.0, -0.35) for q in range(180, 361, 15)], BLU, r=0.16, glow=7)
    cable(p, [(0, 0, 12.8), (0, 0, 15.0), (1.2, 0, 16.6), (3.4, 0, 16.8)], 0.9, "#d9a441", 8, 4)
    p.tube(1.05, 0.7, "#c02c78", 12, mat=PLASTIC).move(0, 0, 12.6)
    turned(p, [(1.6, 0.8), (1.6, -0.6, SILVER, TIN), (1.2, -0.9, SILVER, TIN), (0, -0.9, "#8d87a6", TIN)], 16, 4.4, 16.8)
    # the balloon
    for s in (-1, 1):
        p.stick((s * 1.0, -0.3, 13.0), (s * 3.9, -0.6, 21.9), 0.09, MILK, 4, PAPER)
    m = p.mark()
    p.ball(5.2, "#c02c78", 18, 10, KNIT, stripes=MILK)
    p.group(m).size(1, 1, 1.12).move(0, 0, 26.0)
    p.tube(1.1, 1.0, SOOT, 12, mat=PLASTIC).move(0, 0, 19.8)
    dot(p, 0, 21.6, 0.35, REDN, -5.0, 6)
    return p


NEON_POWER = 20.0
PROPS = [
    ("my_globe", my_globe, 0.8),
    ("my_arch", my_arch, 0.6), ("my_engine", my_engine, 1.2), ("my_wagon", my_wagon, 1.2), ("my_reel", my_reel, 1.2), ("my_legs", my_legs, 0.8), ("my_band", my_band, 0.6), ("my_platform", my_platform, 0.9), ("my_slot", my_slot, 0.6),
    ("my_gate", my_gate, 0.45), ("my_gate_front", my_gate_front, 0.5),
    ("my_dj_body", my_dj_body, 0.62), ("my_dj_head", my_dj_head, 0.75), ("my_dj_arm", my_dj_arm, 0.6), ("my_dj_fore", my_dj_fore, 0.7), ("my_disc", my_disc, 0.7),
    ("my_stand", my_stand, 0.6), ("my_ferris", my_ferris, 0.55), ("my_player", my_player, 0.5), ("my_tonearm", my_tonearm, 0.6), ("my_dancer_b", my_dancer_b, 1.0), ("my_dancer", my_dancer, 0.8),
    ("my_bass", my_bass, 0.7), ("my_cone", my_cone, 0.6), ("my_horn", my_horn, 0.6),
]
AIRBORNE = ("my_reel", "my_engine", "my_wagon", "my_dj_head", "my_dj_arm", "my_dj_fore", "my_disc", "my_ferris", "my_tonearm", "my_cone", "my_horn", "my_band", "my_legs")
