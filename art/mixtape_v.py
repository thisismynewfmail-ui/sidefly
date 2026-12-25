"""World 2, vehicles: what drives down Mixtape Mile at night. Tape decks, boomboxes, records, a grand piano, a radio with two floors,
and the 4:15, which is a train of cassettes."""
from wheels import *
import mixtape as M

PLUM, NIGHT, SOOT, GRAPH, MILK = M.PLUM, M.NIGHT, M.SOOT, M.GRAPH, M.MILK
MAG, VIO, BLU, LIM = M.MAG, M.VIO, M.BLU, M.LIM
WARM, CONE, TAPE_ = M.WARM, M.CONE, M.TAPE_
K = KRAFT
ROSE = "#a81f66"
SEA = "#23a596"
CHERRY = "#d8312c"


def arch(cx, cz, r, zb, n=12):
    """The cut-out for a wheel, walked from its left foot over the top to its right one."""
    a = math.degrees(math.asin(max(-1.0, min(1.0, (zb - cz) / r))))
    return arc(r, 180 - a, a, n, cx, cz)


# --- wheels ------------------------------------------------------------------------------------------------------------------
def mv_w_reel():
    """A tyre round the toothed reel of a cassette. r = 0.86, 0.66 wide."""
    p = Piece(301)
    r, w = 0.86, 0.66
    k = tyre(p, r, w, 0.60, wall="#2e2a3d")
    pts = []
    for i in range(6):
        for u, rr in ((-0.20, 0.40), (-0.13, 0.23), (0.13, 0.23), (0.20, 0.40), (0.5, 0.40)):
            a = math.tau * (i + u) / 6
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
    p.sheet(circle(k, 26), "#f0e6cf", t=0.16, mat=PLASTIC, holes=[pts], bevel=0.05).move(0, -0.26, 0)
    p.sheet(circle(0.46, 14), "#17131f", t=0, mat=PLASTIC).move(0, -0.02, 0)
    p.band(circle(0.50, 26), 0.045, MAG, -0.275)
    nuts(p, 0.50, 3, -0.27, 0.06)
    p.decal(shift(rect(0.05, 0.16, 0, 0.42), 0, 0, 1, 40), MAG, PAPER, y=-0.285)
    return p


def mv_w_record():
    """A record with a rubber band round it. r = 0.92, 0.6 wide."""
    p = Piece(302)
    r, w = 0.92, 0.60
    k = tyre(p, r, w, 0.74, tread="band", wall="#231f2e")
    prof = [(k, -0.16)]
    for i in range(6):
        prof.append((k - (i + 1) * 0.062, -0.18 if i % 2 else -0.215, "#2a2534" if i % 2 else "#3b3448", PLASTIC))
    prof += [(0.34, -0.20, "#2a2534", PLASTIC), (0.335, -0.225, shade(MAG, 0.7), PAPER), (0, -0.225, MAG, PAPER)]
    turned(p, prof, 30)
    p.printed("disc_a", 0, 0, 0.66, -0.25, 25, MAG)
    p.sheet(circle(0.05, 8), STEEL, t=0.08, mat=TIN, bevel=0.02).move(0, -0.32, 0)
    p.decal(shift(rect(0.09, 0.30, 0, 0.40), 0, 0, 1, 205), "#d9b382", TAPE, y=-0.245)
    return p


def mv_w_gold():
    """The same with a yellow label, for the heavy ones. r = 1.0, 0.7 wide."""
    p = Piece(303)
    r, w = 1.0, 0.70
    k = tyre(p, r, w, 0.66, wall="#2b2737")
    turned(p, [(k, -0.18), (k * 0.96, -0.30, CHROME, TIN), (k * 0.80, -0.24, shade(CHROME, 0.7), TIN), (k * 0.62, -0.16, "#d7352b", PLASTIC), (0.20, -0.24, "#d7352b", PLASTIC), (0.17, -0.36, CHROME, TIN), (0, -0.40, shade(CHROME, 1.15), TIN)], 26)
    nuts(p, 0.31, 6, -0.22, 0.055)
    for i in range(5):
        a = math.tau * i / 5
        p.sheet(circle(0.075, 10, math.cos(a) * 0.46, math.sin(a) * 0.46), "#15111f", t=0, mat=PLASTIC).move(0, -0.225, 0)
    return p


def mv_w_cd():
    """A silver disc, small and quick. r = 0.66, 0.4 wide."""
    p = Piece(304)
    r, w = 0.66, 0.42
    k = tyre(p, r, w, 0.50, blocks=18, n=26)
    turned(p, [(k, -0.10), (k * 0.98, -0.13, "#cfd3e8", FOIL), (k * 0.72, -0.12, "#b9a7e4", FOIL), (k * 0.52, -0.13, "#a9d9e6", FOIL), (0.15, -0.12, "#e7c6df", FOIL), (0.12, -0.20, CHROME, TIN), (0, -0.21, CHROME, TIN)], 26)
    p.decal([(0.17, 0.02), (k * 0.96, 0.10), (k * 0.96, -0.06)][::-1], "#ffffff", FOIL, y=-0.145)
    p.decal([(-0.17, 0.02), (-k * 0.96, 0.10), (-k * 0.96, -0.06)], "#ffffff", FOIL, y=-0.145)
    return p


def mv_w_knob():
    """A tuning knob off an old radio, ribbed, with a brass cap. r = 1.02, 0.7 wide."""
    p = Piece(305)
    r, w = 1.02, 0.72
    k = tyre(p, r, w, 0.72, tread="plain", wall="#2c2430")
    o = [(math.cos(math.tau * i / 48) * (k if i % 2 else k * 0.93), math.sin(math.tau * i / 48) * (k if i % 2 else k * 0.93)) for i in range(48)]
    p.sheet(o, "#6b3f26", t=0.3, mat=PLASTIC, bevel=0.05).move(0, -0.42, 0)
    turned(p, [(k * 0.72, -0.36), (k * 0.70, -0.47, BRASS, TIN), (k * 0.58, -0.44, shade(BRASS, 1.3), TIN), (0, -0.46, BRASS, TIN)], 24)
    p.decal(rect(0.07, k * 0.62, 0, 0.04), INK, PAPER, y=-0.49)
    return p


# --- loose parts ---------------------------------------------------------------------------------------------------------------
def mv_reel():
    """What turns behind the little window of a deck. 0.4 in radius."""
    p = Piece(310)
    p.sheet(circle(0.40, 22), TAPE_, t=0.1, mat=PLASTIC, bevel=0.02).move(0, 0.02, 0)
    p.sheet(cog(0.24, 6, 0.09), "#f0e6cf", t=0.12, mat=PLASTIC, bevel=0.03).move(0, -0.08, 0)
    p.sheet(circle(0.10, 10), INK, t=0, mat=PLASTIC).move(0, -0.09, 0)
    p.decal(shift(rect(0.05, 0.14, 0, 0.25), 0, 0, 1, 60), MILK, PAPER, y=-0.01)
    return p


def mv_dj():
    """At the wheel of the coupe. Hears nothing but the song."""
    p = Piece(311)
    cork_man(p, 0.46, 1.05, "#2fbf8f")
    cans(p, 0.48, 0.62, MAG, -0.05)
    return p


def mv_sock():
    p = Piece(312)
    sock_man(p, 0.62, 1.45, "#ff8a1f", 1, "#3b9fb0", "#f0b429")
    cup_hat(p, 1.32, 0.33, 0.40, MAG, tilt=-10)
    return p


def mv_peg():
    p = Piece(313)
    peg_man(p, 1.35, "#2f7bff", -1, scarf=MAG)
    flat_cap(p, 1.30, 0.36, "#4d4664", -1, KNIT)
    return p


def mv_spool():
    p = Piece(314)
    spool_man(p, 0.46, 0.98, "#e23b2e", 1, "#e8604c")
    cans(p, 0.46, 0.55, LIM, 0.0)
    return p


def mv_dice():
    """Two soft dice on a string."""
    p = Piece(315)
    p.stick((0, 0, 0), (0, 0, -0.35), 0.015, CREAM, 4, PAPER)
    for i, (x, z, c) in enumerate(((-0.09, -0.52, WHITE), (0.10, -0.46, MAG))):
        p.box(0.19, 0.19, 0.19, c, mat=KNIT, bottom=True).move(x, -0.02 - 0.05 * i, z)
        p.sheet(circle(0.03, 7, x, z + 0.095), INK, t=0, mat=PAPER).move(0, -0.125 - 0.05 * i, 0)
    return p


def mv_aerial():
    return aerial(Piece(316), 2.1, flag=MAG)


def mv_aerial2():
    """Telescopic, off a boombox."""
    p = Piece(317)
    p.ball(0.12, "#2a2636", 10, 6, PLASTIC)
    for i, (a, b, r) in enumerate(((0, 0.9, 0.06), (0.9, 1.7, 0.045), (1.7, 2.5, 0.03))):
        p.stick((0, 0, a), (0, 0, b), r, CHROME, 6, TIN)
    p.ball(0.09, LIM, 9, 6, NEON).move(0, 0, 2.55)
    p.halo(0, 2.55, 0.6, LIM, -0.1, 10, 0.8)
    return p


def mv_cone():
    """The paper of a big speaker, 1.0 in radius. It jumps with the kick."""
    p = Piece(318)
    turned(p, [(1.0, 0.03), (0.94, -0.07, shade(SOOT, 1.4), PLASTIC), (0.87, 0.03, shade(SOOT, 0.8), PLASTIC), (0.42, 0.34, CONE, CARD), (0.40, 0.33, shade(CONE, 1.3), CARD), (0.34, 0.18, shade(MAG, 0.9), PULSE), (0, 0.06, MAG, PULSE)], 26)
    return p


def mv_brake():
    return brakelight(Piece(319))


# --- the coupe: a walkman with a licence -----------------------------------------------------------------------------------------
def mv_coupe():
    p = Piece(320)
    blue, deep = "#2f57c8", "#22357f"
    r, ax = 0.86, 2.38
    zb = 0.56
    lower = [(-3.72, zb + 0.10)] + arch(-ax, r, 1.02, zb) + arch(ax, r, 1.02, zb) + [(3.80, zb + 0.06), (4.14, 0.92), (4.16, 1.30), (3.92, 1.68), (3.50, 1.98), (2.95, 2.17), (2.35, 2.22), (1.80, 2.13),
              (0.9, 2.06), (-1.2, 2.06), (-1.85, 2.14), (-2.40, 2.27), (-3.00, 2.27), (-3.55, 2.13), (-3.92, 1.84), (-4.04, 1.50), (-3.94, 1.02)]
    deck = rrect(2.86, 0.92, 0.42, -0.02, 0.86, n=5)
    floor_(p, -3.5, 3.7, 0.52, 0.34, 2.1, y=0.45)
    pillow(p, lower, blue, 2.7, 0.15, 3, PLASTIC, holes=[deck], hole_deep=0.30)
    # the deck in the door: tape between two reels, a lit slot behind them
    inside(p, offset(deck, 0.05), "#e9b45a", 0.52)
    for x, rr in ((-0.72, 0.50), (0.72, 0.36)):
        p.sheet([(max(-1.36, min(1.36, q[0])), max(0.90, min(1.74, q[1]))) for q in circle(rr, 20, x, 1.32)], shade(TAPE_, 1.15), t=0, mat=PLASTIC).move(0, 0.40, 0)
    p.band([(-1.30, 1.02), (-0.72, 0.935), (0.72, 0.935), (1.30, 1.02)], 0.06, TAPE_, 0.38, False, PLASTIC)
    p.band(rrect(2.86, 0.92, 0.42, -0.02, 0.86, n=5), 0.07, MILK, -0.02)
    p.printed("vu_meter", 0.0, 1.34, 0.36, 0.36, 0, INK)
    # cream sill, pinstripe, door
    pillow(p, [(-1.18, 0.40), (1.18, 0.40), (1.22, 0.80), (-1.22, 0.80)], MILK, 0.30, 0.08, 2, PLASTIC).move(0, -0.20, 0)
    p.wire([(-1.15, -0.24, 0.62), (1.15, -0.24, 0.62)], 0.05, CHROME, TIN)
    p.band([(-3.62, 1.90), (-1.9, 1.86), (1.7, 1.80), (3.62, 1.44)], 0.07, MAG, -0.022, False)
    p.band([(-3.58, 1.79), (-1.9, 1.75), (1.7, 1.69), (3.50, 1.36)], 0.035, MILK, -0.022, False)
    for x in (-1.62, 1.62):
        groove(p, [(x, 0.62), (x * 1.02, 1.98)], -0.02, 0.05)
    p.box(0.34, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(-1.36, -0.06, 1.70)
    # play, wind, stop: the gills on the bonnet
    for c, x, z, t in ((MILK, 1.92, 2.11, -9), (MILK, 2.36, 2.17, 0), (MAG, 2.80, 2.13, 9), (MILK, 3.22, 2.01, 19)):
        p.box(0.34, 1.7, 0.15, c, mat=PLASTIC).turn(t, "Y").move(x, 1.35, z)
    # the cabin: a dark shell with real openings
    cab = [(-2.02, 1.98), (1.62, 1.90), (0.74, 2.98), (0.40, 3.10), (-1.05, 3.12), (-1.45, 3.0)]
    w1 = [(-0.36, 2.10), (1.16, 2.06), (0.58, 2.82), (-0.36, 2.86)]
    w2 = [(-1.62, 2.13), (-0.58, 2.11), (-0.58, 2.87), (-1.20, 2.86)]
    pillow(p, cab, deep, 2.15, 0.16, 3, PLASTIC, holes=[w1, w2], hole_deep=0.16).move(0, 0.28, 0)
    inside(p, [(-1.8, 2.0), (1.4, 1.95), (0.6, 2.95), (-1.2, 2.95)], "#2a2148", 1.75)
    p.sheet(offset(w1, -0.10), "#6a4fa0", t=0, mat=PAPER).move(0.05, 1.72, 0.02)
    p.sheet(offset(w2, -0.10), "#6a4fa0", t=0, mat=PAPER).move(0.05, 1.72, 0.02)
    p.box(0.5, 0.6, 0.62, ROSE, mat=KNIT).move(-0.62, 1.05, 1.95)                 # the seat
    steering(p, 0.72, 2.28, 1, 0.95)
    p.wire([(1.40, 0.42, 1.98), (0.62, 0.42, 2.96)], 0.04, CHROME, TIN)
    # a pencil on the roof, because every tape needs one
    for x in (-0.95, 0.30):
        p.box(0.12, 1.5, 0.22, "#2a2636", mat=PLASTIC).move(x, 1.25, 3.08)
    m = p.mark()
    p.stick((-2.05, 0, 0), (1.45, 0, 0), 0.19, "#f0b429", 6, WOOD)
    p.stick((1.45, 0, 0), (1.98, 0, 0), 0.19, "#e8c792", 6, WOOD, r2=0.055)
    p.stick((1.98, 0, 0), (2.12, 0, 0), 0.055, INK, 6, PAPER, r2=0.01)
    p.stick((-2.30, 0, 0), (-2.05, 0, 0), 0.20, CHROME, 10, TIN)
    p.stick((-2.58, 0, 0), (-2.30, 0, 0), 0.19, "#e8748c", 10, PLASTIC)
    p.group(m).move(-0.20, 0.80, 3.48)
    for x, c in ((-0.95, MAG), (0.30, BLU)):
        p.wire([(x + 0.02, 0.80 + math.cos(a) * 0.23, 3.48 + math.sin(a) * 0.23) for a in [math.tau * i / 10 for i in range(10)]], 0.04, c, PLASTIC, closed=True, k=5)
    # tail: two jack plugs for exhausts, a little wing
    for y in (0.75, 1.55):
        lying(p, [(0, 0), (0.15, 0, SOOT, PLASTIC), (0.15, 0.34, SOOT, PLASTIC), (0.09, 0.36, BRASS, TIN), (0.09, 0.62, BRASS, TIN), (0.05, 0.66, INK, PLASTIC), (0.09, 0.70, BRASS, TIN), (0.0, 0.88, shade(BRASS, 1.3), TIN)], 12, -1, -3.72, y, 0.82)
    pillow(p, [(-4.10, 2.32), (-3.05, 2.42), (-3.05, 2.54), (-4.16, 2.50)], MAG, 2.3, 0.05, 2, PLASTIC).move(0, 0.2, 0)
    for x in (-3.75, -3.30):
        p.box(0.10, 0.12, 0.30, CHROME, mat=TIN).move(x, 0.45, 2.10)
    fender(p, -ax, r, 1.02, 4, 176, 0.62, deep, 0.09, -0.20)
    fender(p, ax, r, 1.02, 4, 174, 0.62, deep, 0.09, -0.20)
    headlamp(p, 4.02, 1.14, 0.25, 1, -0.02, long=9.5)
    p.neon([(3.60, 0.74), (4.10, 0.98)], CYAN, r=0.045, y=-0.02, glow=6)
    taillamp(p, -3.90, 1.34, 0.14, 0.42, -0.03)
    bumper(p, 4.18, 0.66, 2.2, 0.13, y=0.2)
    p.printed("disc_b", 3.55, 1.16, 0.40, -0.03, 12, blue)
    p.text("A", 0.55, MILK, 0.03, "Shrikhand-Regular", -3.66, -0.045, 1.22, res=2)
    underglow(p, -3.2, 3.4, BLU)
    return p


# --- the van: a boombox that got a job ----------------------------------------------------------------------------------------------
def mv_van():
    p = Piece(330)
    c, c2 = ROSE, "#7c164a"
    r, ax = 1.0, 2.75
    zb = 0.70
    floor_(p, -4.3, 4.35, 0.62, 0.42, 2.5, y=0.30, layers=1)
    leaf(p, -ax, 0.72)
    leaf(p, ax, 0.72)
    # the box itself, two big round holes, soft shoulders
    box_ = [(-4.45, zb + 0.35)] + arch(-ax, r, 1.24, zb + 0.35) + [(1.95, zb + 0.35), (1.95, 4.35), (1.62, 4.70), (-4.10, 4.70), (-4.45, 4.35)]
    s1, s2 = (-3.18, 3.02), (0.68, 3.02)
    pillow(p, box_, c, 2.8, 0.26, 4, TIN, holes=[circle(1.02, 26, *s1), circle(1.02, 26, *s2)], hole_deep=0.45, hole_col="#2a1020")
    for s, col in ((s1, MAG), (s2, CYAN)):
        turned(p, [(1.27, 0.02), (1.27, -0.16, shade(SOOT, 1.5), PLASTIC), (1.21, -0.22, shade(SOOT, 2.0), PLASTIC), (1.04, -0.18, SOOT, PLASTIC), (1.0, 0.10, shade(SOOT, 0.6), PLASTIC)], 28, *s)
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            M.screw(p, s[0] + math.cos(a) * 1.13, s[1] + math.sin(a) * 1.13, 0.07, -0.20)
        p.neon(circle(1.40, 26, *s), col, r=0.055, y=-0.14, closed=True, glow=6)
        inside(p, circle(1.02, 20, *s), "#120a14", 0.62)
    # middle: tape door, needles, keys
    pillow(p, rrect(1.10, 1.92, 0.14, -1.25, 1.98), "#2f2a40", 0.3, 0.08, 2, PLASTIC).move(0, -0.18, 0)
    M.cassette(p, 0.92, detail=0, title=None, paper="#e8b04c", stripes=(BLU, MAG), d=0.05, side=None)
    p.move(-1.25, -0.24, 2.62)
    p.band(rrect(1.0, 0.72, 0.08, -1.25, 2.56), 0.05, CHROME, -0.30)
    M.eq(p, -1.25, 2.10, 0.92, 0.34, 7, -0.20)
    for i in range(3):
        M.knob(p, -1.60 + 0.35 * i, 3.62, 0.13, -0.18, CHROME, None, deg=-60 + 50 * i, n=12, tall=0.14)
    p.sheet(rrect(5.4, 0.34, 0.10, -1.25, 4.24, n=2), "#2a2438", t=0.10, mat=PLASTIC, bevel=0.03).move(0, -0.10, 0)
    p.neon([(-3.85, 4.41), (1.35, 4.41)], LIM, r=0.035, y=-0.14, glow=5)
    p.printed("tape_a", -1.25, 1.62, 0.56, -0.06, 0, c, w=1.24)
    # keys on the roof, and the handle everybody hangs things on
    for i in range(7):
        p.box(0.52, 1.5, 0.22, (MILK, MILK, "#8d87a6", MILK, "#8d87a6", MILK, MAG)[i], mat=PLASTIC).move(-3.05 + 0.60 * i, 1.4, 4.66)
    hpts = [(-3.92, 4.55), (-3.86, 5.22), (-3.55, 5.50), (1.05, 5.50), (1.36, 5.22), (1.42, 4.55)]
    p.wire([(q[0], 0.62, q[1]) for q in bent2(hpts, 0.30)], 0.13, "#3b3550", PLASTIC, k=8)
    p.wire([(-2.2, 0.62, 5.50), (-0.3, 0.62, 5.50)], 0.20, SOOT, KNIT, k=8)
    for x in (-3.92, 1.42):
        p.bolt(x, 4.62, 0.12, 0.40, CHROME)
    # the cab
    cab = arch(ax, r, 1.22, zb) + [(4.30, zb), (4.52, 1.10), (4.50, 1.86), (4.24, 2.10), (3.92, 2.30), (3.42, 3.66), (3.05, 3.86), (1.90, 3.86), (1.90, zb), (ax - 1.24, zb)]
    w1 = [(2.18, 2.42), (3.52, 2.38), (3.14, 3.48), (2.18, 3.52)]
    pillow(p, _tidy(cab), "#c9c2dc", 2.6, 0.24, 4, TIN, holes=[w1], hole_deep=0.2, hole_col="#3a3352").move(0, 0.08, 0)
    p.decal([(2.0, 1.96), (4.44, 1.80), (4.40, 1.96), (2.0, 2.14)], c, PAPER, y=0.05)
    inside(p, offset(w1, 0.10), "#2b2142", 1.6)
    p.sheet(offset(w1, -0.16), "#7a5aa8", t=0, mat=PAPER).move(0.12, 1.55, 0.05)
    steering(p, 3.22, 2.62, 1, 0.85)
    groove(p, [(1.98, 1.02), (1.98, 2.20), (2.05, 3.60), (3.12, 3.62), (3.66, 2.28), (3.78, 1.98)], 0.065, 0.05)
    p.box(0.30, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(2.30, 0.02, 1.98)
    p.printed("mouth_zig", 4.02, 1.42, 0.42, 0.045, -4, "#c9c2dc")
    fender(p, -ax, r, 1.18, 4, 176, 0.75, MILK, 0.12, -0.26)
    fender(p, ax, r, 1.18, 2, 178, 0.75, c2, 0.12, -0.22)
    headlamp(p, 4.42, 1.72, 0.32, 1, -0.10, long=10.0)
    taillamp(p, -4.42, 1.42, 0.15, 0.5, -0.02)
    bumper(p, 4.66, 0.92, 2.5, 0.17, y=0.0)
    bumper(p, -4.58, 0.92, 2.5, 0.15, y=0.0, s=-1)
    pipe(p, [(1.62, 0.95), (1.72, 1.10), (1.72, 5.05)], 0.11, y=-0.02)
    p.printed("price", -4.02, 1.62, 0.50, -0.04, 14, c)
    underglow(p, -1.4, 1.4, MAG, 0.42)
    underglow(p, -4.2, -3.9, MAG, 0.42)
    return p


def bent2(pts, d, n=4):
    """Round the corners of a line."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        u, v = (a - b), (c - b)
        k = min(d, u.length * 0.48, v.length * 0.48)
        s, e = b + u.normalized() * k, b + v.normalized() * k
        for i in range(n + 1):
            t = i / n
            q = s * (1 - t) * (1 - t) + b * 2 * t * (1 - t) + e * t * t
            out.append((q.x, q.y))
    return out + [pts[-1]]


def _tidy(pts, eps=0.02):
    out = []
    for q in pts:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > eps:
            out.append(q)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


# --- the 4:15: a train of cassettes behind a battery ---------------------------------------------------------------------------------
# Its roofs are all level at 3.4 m: letters like to land there. Nothing sticks up in the middle of them.
ROOF = 3.4


def mv_w_drive():
    """The driving wheel: a big spool of tape with a weight against the rod. r = 0.80, 0.34 wide."""
    p = Piece(340)
    r, w = 0.80, 0.34
    turned(p, [(r, w / 2), (r, -w * 0.30, STEEL, TIN), (r * 0.96, -w * 0.42, shade(STEEL, 1.35), TIN), (r * 0.80, -w * 0.42, shade(STEEL, 0.7), TIN), (r * 0.78, -w * 0.20, MILK, PLASTIC)], 30)
    slots = []
    for i in range(5):
        a = i * 72 + 36
        slots.append(shift(smooth([(0.27, -0.13), (0.55, -0.16), (0.55, 0.16), (0.27, 0.13)], 1), 0, 0, 1, a))
    p.sheet(circle(r * 0.80, 30), MILK, t=0.10, mat=PLASTIC, holes=slots, bevel=0.03).move(0, -0.09, 0)
    p.sheet(circle(r * 0.78, 20), "#191524", t=0, mat=PLASTIC).move(0, 0.10, 0)
    p.sheet(shift(arc(0.62, 200, 340, 10) + arc(0.36, 340, 200, 8), 0, 0), MAG, t=0.10, mat=TIN, bevel=0.03).move(0, -0.17, 0)
    turned(p, [(0.17, 0.0), (0.17, -0.20, CHROME, TIN), (0.10, -0.24, shade(CHROME, 1.2), TIN), (0, -0.24, CHROME, TIN)], 14)
    turned(p, [(0.09, 0.0), (0.09, -0.24, BRASS, TIN), (0, -0.26, shade(BRASS, 1.3), TIN)], 10, 0.40, 0)
    return p


def mv_w_train():
    """The toothed reel of a cassette on a steel tyre. r = 0.62, 0.32 wide."""
    p = Piece(341)
    r, w = 0.62, 0.32
    turned(p, [(r, w / 2), (r, -w * 0.30, STEEL, TIN), (r * 0.95, -w * 0.44, shade(STEEL, 1.4), TIN), (r * 0.83, -w * 0.44, shade(STEEL, 0.7), TIN), (r * 0.81, -w * 0.25, MILK, PLASTIC)], 26)
    pts = []
    for i in range(6):
        for u, rr in ((-0.20, 0.30), (-0.13, 0.17), (0.13, 0.17), (0.20, 0.30), (0.5, 0.30)):
            a = math.tau * (i + u) / 6
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
    p.sheet(circle(r * 0.82, 26), MILK, t=0.10, mat=PLASTIC, holes=[pts], bevel=0.03).move(0, -0.11, 0)
    p.sheet(circle(0.34, 14), "#17131f", t=0, mat=PLASTIC).move(0, 0.02, 0)
    p.decal(shift(rect(0.05, 0.14, 0, 0.32), 0, 0, 1, 70), MAG, PAPER, y=-0.125)
    nuts(p, 0.40, 3, -0.11, 0.045)
    return p


def mv_rod():
    """Couples the two driving wheels. Joint on the pin of the rear one, 1.84 m to the other."""
    p = Piece(342)
    p.sheet([(-0.02, -0.075), (1.86, -0.075), (1.86, 0.075), (-0.02, 0.075)], CHROME, t=0.09, mat=TIN, bevel=0.025)
    for x in (0.0, 1.84):
        turned(p, [(0.17, 0.09), (0.17, -0.02, CHROME, TIN), (0.13, -0.05, shade(CHROME, 1.2), TIN), (0.08, -0.05, BRASS, TIN), (0, -0.09, shade(BRASS, 1.3), TIN)], 14, x, 0)
    p.decal(rect(1.2, 0.035, 0.92, -0.017), MAG, PAPER, y=-0.012)
    return p


def _coupler(p, x, s):
    """Half a coupling: an arm and a hook, reaching over to the next wagon."""
    p.box(0.42, 0.30, 0.16, STEEL, mat=TIN, bottom=True).move(x + s * 0.16, 1.05, 0.84)
    p.wire([(x + s * 0.34, 1.0, 0.92), (x + s * 0.52, 0.94, 0.98), (x + s * 0.60, 0.92, 0.86), (x + s * 0.50, 0.90, 0.76)], 0.055, CHROME, TIN)
    turned(p, [(0.17, 0.06), (0.17, -0.02, shade(STEEL, 0.7), TIN), (0.12, -0.07, CHROME, TIN), (0, -0.08, CHROME, TIN)], 12, 0, 0).turn(90 * s, "Z").move(x + s * 0.14, 0.45, 1.05)
    return p


def mv_loco():
    """A pocket player for a cab, a battery for a boiler. Nose 3.35, tail -2.75, roof level at 3.4."""
    p = Piece(343)
    blue, deep = "#2f62d0", "#203f8c"
    floor_(p, -2.65, 2.75, 1.02, 0.34, 2.0, y=0.42)
    # running board above the wheels, with a skirt that lets us see them
    p.box(3.9, 2.35, 0.14, SOOT, mat=PLASTIC, bottom=True).move(-0.72, 1.18, 1.66)
    p.wire([(-2.62, -0.02, 1.73), (1.22, -0.02, 1.73)], 0.055, CHROME, TIN)
    # the cab: a walkman standing on its edge
    win = rrect(0.98, 0.86, 0.12, -1.80, 2.18, n=3)
    pillow(p, rrect(1.92, 1.68, 0.20, -1.80, 1.68, n=4), blue, 2.35, 0.14, 3, PLASTIC, holes=[win], hole_deep=0.2)
    inside(p, offset(win, 0.08), "#2b2142", 1.7)
    p.sheet(offset(win, -0.18), "#7a5aa8", t=0, mat=PAPER).move(0.06, 1.6, 0.03)
    p.band(rrect(1.10, 0.98, 0.16, -1.80, 2.12, n=3), 0.07, MILK, -0.02)
    M.eq(p, -1.80, 1.80, 1.2, 0.24, 8, -0.03)
    p.box(2.05, 2.55, 0.12, deep, mat=PLASTIC, bottom=True).move(-1.80, 1.18, 3.28)
    for x in (-2.55, -1.05):
        M.screw(p, x, 3.12, 0.055, -0.02)
    # the boiler: a big battery on its side, plus pole first
    r, cz = 0.80, 2.46
    for a, b, c, m in ((-0.86, 0.50, "#2a2438", PAPER), (0.50, 1.62, "#d98a3c", FOIL), (1.62, 1.86, "#c9c6d6", TIN)):
        m0 = p.mark()
        p.tube(r, b - a, c, 26, mat=m, axis="X", open_=True)
        p.group(m0).move(a, 1.18, cz)
    lying(p, [(r, 0.0), (r, 0.06, CHROME, TIN), (r * 0.90, 0.10, shade(CHROME, 0.8), TIN), (r * 0.42, 0.10, shade(CHROME, 1.1), TIN), (r * 0.40, 0.24, CHROME, TIN), (0, 0.24, shade(CHROME, 1.2), TIN)], 24, 1, 1.86, 1.18, cz)
    for x in (-0.55, 0.46, 1.60):
        p.wire([(x, 1.18 + math.cos(a) * (r + 0.02), cz + math.sin(a) * (r + 0.02)) for a in [math.pi + math.pi * i / 12 - math.pi / 2 for i in range(13)]][::-1], 0.045, CHROME, TIN, k=5)
    p.text("9V", 0.60, "#f0b429", 0.03, "BarlowCondensed-Bold", -0.18, 1.18 - r - 0.035, cz - 0.22, res=2)
    p.text("+", 0.70, "#2a2438", 0.03, "BarlowCondensed-Bold", 1.08, 1.18 - r - 0.035, cz - 0.24, res=1)
    # piano keys for a roof
    for i in range(6):
        p.box(0.46, 2.0, 0.15, (MILK, "#8d87a6", MILK, MILK, "#8d87a6", MAG)[i], mat=PLASTIC, bottom=True).move(-0.62 + 0.49 * i, 1.18, ROOF - 0.15)
    # nose: lamp, funnel, comb
    headlamp(p, 2.12, 2.62, 0.30, 1, 0.55, long=11.0, power=0.5)
    m0 = p.mark()
    spun(p, [(0.20, 0), (0.17, 0.5, "#2a2438", PLASTIC), (0.17, 0.82, "#2a2438", PLASTIC), (0.30, 1.10, "#2a2438", PLASTIC), (0.31, 1.18, MAG, PLASTIC), (0.24, 1.16, "#120e18", PLASTIC), (0.0, 1.0, "#120e18", PLASTIC)], 18)
    p.group(m0).move(2.28, 1.18, 3.05)
    p.box(1.0, 2.2, 0.55, deep, mat=PLASTIC, bottom=True).move(2.28, 1.18, 1.12)
    pillow(p, [(1.76, 1.10), (2.84, 1.10), (2.84, 1.62), (1.76, 1.72)], blue, 0.4, 0.07, 2, PLASTIC).move(0, -0.02, 0)
    for i in range(6):
        y = 0.15 + i * 0.42
        p.stick((2.72, y, 1.18), (3.32, y, 0.26), 0.055, MILK if i % 2 else MAG, 6, PLASTIC)
    p.stick((3.26, 0.05, 0.34), (3.26, 2.35, 0.34), 0.06, CHROME, 6, TIN)
    p.stick((2.86, 0.02, 1.24), (2.86, 2.38, 1.24), 0.08, CHROME, 8, TIN)
    # cylinder the rods come out of, whistle, steps
    lying(p, [(0, 0), (0.24, 0.0, shade(STEEL, 0.8), TIN), (0.24, 0.62, STEEL, TIN), (0.17, 0.66, CHROME, TIN), (0, 0.66, CHROME, TIN)], 14, 1, 1.18, 0.02, 1.32)
    for z in (0.42, 0.78):
        p.box(0.52, 0.34, 0.07, "#c98f4e", mat=WOOD, bottom=True).move(-2.45, 0.02, z)
    p.stick((-2.66, -0.02, 0.44), (-2.66, -0.02, 1.7), 0.035, CHROME, 5, TIN)
    _coupler(p, -2.72, -1)
    taillamp(p, -2.66, 2.0, 0.11, 0.30, 0.02)
    underglow(p, -1.5, 1.9, BLU, 0.50, y=0.9)
    return p


def _wagon(seed, shell, stripe, title, paper):
    """One cassette, four metres long, on two axles. Roof 3.4."""
    p = Piece(seed)
    floor_(p, -1.85, 1.85, 0.92, 0.28, 2.0, y=0.40)
    w, z0 = 3.92, 1.06
    h = ROOF - z0 - 0.07
    pocket = rrect(2.62, 0.78, 0.38, 0, z0 + 0.96, n=5)
    pillow(p, rrect(w, h, 0.20, 0, z0, n=4), shell, 2.42, 0.13, 3, PLASTIC, holes=[pocket], hole_deep=0.26)
    # the sticker, with a hole for the window, lines and handwriting
    p.sheet(rrect(3.50, 1.62, 0.10, 0, z0 + 0.52, n=2), paper, t=0, mat=PAPER, holes=[offset(pocket, 0.05)]).move(0, -0.022, 0)
    p.decal(rect(3.50, 0.15, 0, z0 + 0.60), stripe, PAPER, y=-0.040)
    p.decal(rect(3.50, 0.05, 0, z0 + 0.80), INK, PAPER, y=-0.040)
    p.printed(title, 0.10, z0 + 1.93, 0.40, -0.05, 0, paper, w=2.9)
    # behind the window: a lit room, brown tape, somebody on their way home
    inside(p, offset(pocket, 0.10), "#f0bd6a", 1.1)
    for x, rr in ((-0.80, 0.46), (0.80, 0.30)):
        p.sheet([(max(-1.24, min(1.24, q[0])), max(z0 + 1.0, min(z0 + 1.70, q[1]))) for q in circle(rr, 18, x, z0 + 1.35)], TAPE_, t=0, mat=PLASTIC).move(0, 0.34, 0)
    p.band([(-1.20, z0 + 1.02), (1.20, z0 + 1.02)], 0.05, TAPE_, 0.33, False, PLASTIC)
    trap = [(-1.30, z0 + 0.03), (1.30, z0 + 0.03), (1.18, z0 + 0.44), (-1.18, z0 + 0.44)]
    p.sheet(trap, shade(shell, 1.18), t=0.10, mat=PLASTIC, bevel=0.03).move(0, -0.09, 0)
    for x in (-0.86, 0.86):
        p.sheet(circle(0.075, 10, x, z0 + 0.24), "#17131f", t=0, mat=PLASTIC).move(0, -0.10, 0)
    for sx in (-1.78, 1.78):
        for sz in (z0 + 0.20, z0 + h - 0.20):
            M.screw(p, sx, sz, 0.06, -0.02)
    # roof: corrugated, with a rail on the far side only
    p.slab(w - 0.12, 2.46, 0.12, K_ROOF, layers=1, joints=False, frame=0.02).move(0, 0.02, ROOF - 0.12)
    for x in (-1.7, 0.0, 1.7):
        p.stick((x, 2.35, ROOF), (x, 2.35, ROOF + 0.42), 0.035, CHROME, 5, TIN)
    p.stick((-1.7, 2.35, ROOF + 0.42), (1.7, 2.35, ROOF + 0.42), 0.04, CHROME, 5, TIN)
    # ladder at the end, springs over the axles
    for z in range(5):
        p.stick((-1.98, 0.10, 1.25 + 0.42 * z), (-1.98, 0.62, 1.25 + 0.42 * z), 0.03, CHROME, 5, TIN)
    for x in (-1.2, 1.2):
        leaf(p, x, 1.10, 0.95, y=-0.02)
        p.sheet(rrect(0.34, 0.40, 0.08, x, 0.44, n=2), shade(STEEL, 0.75), t=0.10, mat=TIN, bevel=0.03).move(0, 0.34, 0)
    _coupler(p, -1.95, -1)
    _coupler(p, 1.95, 1)
    underglow(p, -0.45, 0.45, stripe if stripe != INK else MAG, 0.62, y=0.6)
    return p


K_ROOF = "#8a5fa8"


def mv_wag_a():
    return _wagon(344, ROSE, BLU, "tape_b", MILK)


def mv_wag_b():
    return _wagon(345, "#1f8f8a", MAG, "tape_a", "#efe0b8")


def mv_wag_tail():
    """The last one: a matchbox drawer with a veranda, where the conductor stands."""
    p = Piece(346)
    floor_(p, -1.95, 1.85, 0.92, 0.28, 2.0, y=0.40)
    z0 = 1.10
    h = ROOF - 0.16 - z0
    door = rrect(0.78, 1.52, 0.10, -0.32, z0 + 0.06, n=2)
    w1 = rrect(0.86, 0.74, 0.10, 0.92, z0 + 0.86, n=2)
    pillow(p, rrect(2.72, h, 0.14, 0.52, z0, n=3), "#d1452f", 2.36, 0.12, 3, WOOD, holes=[door, w1], hole_deep=0.2)
    inside(p, offset(door, 0.10), "#3a2350", 0.34)          # close behind the opening, or one looks past it and out at the side
    inside(p, offset(w1, 0.12), "#f0bd6a", 0.42)
    p.band(rrect(0.98, 0.86, 0.14, 0.92, z0 + 0.80, n=2), 0.07, MILK, -0.02)
    p.band(rrect(0.90, 1.62, 0.14, -0.32, z0 + 0.02, n=2), 0.06, MILK, -0.02)
    p.wire([(0.92, 0.0, z0 + 0.88), (0.92, 0.0, z0 + 1.58)], 0.03, MILK, WOOD)
    p.decal(rect(2.62, 0.16, 0.52, z0 + 0.10), MILK, PAPER, y=-0.02)
    p.printed("matchbox", 0.98, z0 + 0.47, 0.50, -0.03, 0, "#d1452f")
    # veranda with a rail of matches
    for x in (-1.86, -1.48, -1.10):
        p.stick((x, 0.02, 1.16), (x, 0.02, 1.98), 0.05, "#e3c08c", 6, WOOD)
        p.ball(0.075, "#d9322b", 8, 5, PAPER).move(x, 0.02, 2.02)
    p.stick((-1.92, 0.02, 1.86), (-1.02, 0.02, 1.86), 0.04, "#c98f4e", 6, WOOD)
    for x in (-1.84,):
        for y in (0.12, 2.2):
            p.stick((x, y, 1.16), (x, y, ROOF - 0.12), 0.055, CHROME, 6, TIN)
    p.slab(4.0, 2.56, 0.16, "#5a4a9c", layers=1, joints=False, frame=0.03).move(-0.02, -0.04, ROOF - 0.16)
    for x in (-1.2, 1.2):
        leaf(p, x, 1.10, 0.95, y=-0.02)
        p.sheet(rrect(0.34, 0.40, 0.08, x, 0.44, n=2), shade(STEEL, 0.75), t=0.10, mat=TIN, bevel=0.03).move(0, 0.34, 0)
    _coupler(p, 1.95, 1)
    taillamp(p, -1.96, 1.30, 0.13, 0.34, 0.02)
    marks = p.mark()
    p.neon([(-0.7, ROOF - 0.26), (1.75, ROOF - 0.26)], MAG, r=0.035, y=-0.09, glow=6)
    p.group(marks)
    underglow(p, -0.45, 0.45, MAG, 0.62, y=0.6)
    return p


def mv_conductor():
    """Out on the veranda, whistle in his mouth."""
    p = Piece(347)
    cork_man(p, 0.40, 0.92, "#2f7bff", -1, grin=None)
    flat_cap(p, 0.92, 0.44, "#26336e", -1, KNIT)
    p.stick((-0.36, -0.22, 0.36), (-0.62, -0.26, 0.36), 0.05, BRASS, 6, TIN)
    return p


def mv_rider():
    """Somebody with a window seat."""
    p = Piece(348)
    spool_man(p, 0.34, 0.74, "#19a37a", 1, "#8a5cf0")
    return p


def mv_lantern():
    """A red lantern on a hook. Joint at the hook."""
    p = Piece(349)
    p.wire([(0, 0, 0), (0.05, 0, -0.10), (0, 0, -0.18)], 0.02, CHROME, TIN)
    p.tube(0.15, 0.06, "#2a2438", 12, mat=TIN).move(0, 0, -0.24)
    p.tube(0.12, 0.26, "#ff4a3a", 12, mat=NEON).move(0, 0, -0.50)
    p.tube(0.16, 0.06, "#2a2438", 12, mat=TIN).move(0, 0, -0.56)
    p.halo(0, -0.37, 0.95, "#ff4a3a", -0.16, 14, 0.9, 0.137)
    return p


def mv_rail():
    """24 m of track, level with the pavement: two strips of tape, lolly sticks underneath. Follows the road."""
    p = Piece(350)
    L = 24.0
    p._quad((-L / 2, -0.42, 0.035), (L, 0, 0), (0, 3.2, 0), "#2a2340", PLASTIC)
    n = 14
    for i in range(n):
        x = -L / 2 + L * (i + 0.5) / n
        p._quad((x - 0.27, -0.30, 0.055), (0.54, 0, 0), (0, 2.95, 0), shade("#c9a06a", p.rng.uniform(0.86, 1.08)), WOOD, 1.0)
    for y in (0.12, 2.25):
        p._quad((-L / 2, y - 0.17, 0.075), (L, 0, 0), (0, 0.34, 0), "#4a3a5e", PLASTIC)
        p._quad((-L / 2, y - 0.09, 0.095), (L, 0, 0), (0, 0.16, 0), "#cfc8e0", FOIL)
    p.cut_x(1.5)
    return p


# --- a microphone that wanted to see the world ------------------------------------------------------------------------------------------
def mv_scoot():
    """Three wheels, one seat, a very loud horn."""
    p = Piece(360)
    lying(p, [(0, -1.72), (0.20, -1.70, "#2b2737", PLASTIC), (0.25, -1.2, "#2b2737", PLASTIC), (0.40, 0.70, "#38324a", PLASTIC), (0.46, 0.76, CHROME, TIN), (0.46, 0.92, CHROME, TIN), (0.40, 0.96, shade(CHROME, 0.7), TIN)], 20, 1, 0, 0.75, 1.12)
    m = p.mark()
    p.ball(0.66, "#c9c6da", 22, 12, FOIL, 3.0, stripes="#a9a5c2")
    for z in (-0.02,):
        p.tube(0.70, 0.14, MAG, 24, mat=PLASTIC).move(0, 0, z - 0.07)
    p.group(m).turn(90, "Y").move(1.52, 0.75, 1.20)
    p.sheet(circle(0.16, 14, 0.02, 1.16), LIM, t=0.06, mat=PULSE).move(0, 0.30, 0)
    p.box(0.55, 0.16, 0.12, "#8d87a6", mat=TIN, bottom=True).move(-0.55, 0.38, 1.10)
    # seat, handlebar, mudguards, fork
    pillow(p, smooth([(-1.05, 1.42), (-0.20, 1.42), (-0.14, 1.62), (-0.95, 1.66), (-1.18, 2.02), (-1.34, 1.96)], 2), "#d8312c", 0.9, 0.09, 3, KNIT).move(0, 0.28, 0)
    p.stick((0.92, 0.75, 1.40), (0.52, 0.75, 2.30), 0.055, CHROME, 7, TIN)
    p.stick((0.52, 0.20, 2.30), (0.52, 1.30, 2.30), 0.05, CHROME, 7, TIN)
    for y in (0.16, 1.28):
        p.stick((0.52, y - 0.06, 2.30), (0.52, y + 0.10, 2.30), 0.085, MAG, 8, KNIT)
    fender(p, -1.12, 0.66, 0.78, 20, 170, 0.6, "#d8312c", 0.07, -0.16)
    fender(p, 1.20, 0.66, 0.78, 28, 150, 0.6, "#d8312c", 0.07, -0.16)
    p.stick((1.20, 0.06, 0.66), (0.98, 0.40, 1.24), 0.055, CHROME, 7, TIN)
    p.stick((-1.12, 0.06, 0.66), (-0.62, 0.40, 1.06), 0.055, CHROME, 7, TIN)
    headlamp(p, 0.98, 1.86, 0.20, 1, 0.45, long=8.0)
    taillamp(p, -1.40, 1.44, 0.10, 0.24, 0.40)
    p.digits(7, -0.10, 1.12, 0.36, 0.27, "#38324a")
    underglow(p, -0.5, 0.6, LIM, 0.40, y=0.6)
    return p


def mv_cord():
    """The microphone's cable with a plug on it, dragging along in the wind. Joint at its end; it lies back to the left."""
    p = Piece(361)
    pts = [(0, 0, 0), (-0.45, 0, -0.10), (-0.9, 0, 0.05), (-1.35, 0, -0.06), (-1.75, 0, 0.02)]
    p.wire(bent3(pts), 0.05, "#2b2737", PLASTIC, k=6)
    lying(p, [(0, 0), (0.12, 0, MAG, PLASTIC), (0.12, 0.30, MAG, PLASTIC), (0.06, 0.33, BRASS, TIN), (0.06, 0.52, BRASS, TIN), (0, 0.62, shade(BRASS, 1.3), TIN)], 10, -1, -1.74, 0, 0.02)
    return p


def bent3(P, n=3):
    """A smooth line through 3D points."""
    out = []
    V = [Vector(q) for q in P]
    for i in range(len(V) - 1):
        a, b, c, d = V[max(i - 1, 0)], V[i], V[i + 1], V[min(i + 2, len(V) - 1)]
        for k in range(n):
            t = k / n
            q = 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)
            out.append((q.x, q.y, q.z))
    return out + [tuple(V[-1])]


def mv_racer():
    """Goggles, scarf, no patience."""
    p = Piece(362)
    p.box(0.52, 0.5, 0.75, "#3b57aa", mat=DENIM).move(0, 0, -0.70)
    for y in (-0.30, 0.30):
        p.stick((0.10, y, -0.20), (0.92, y * 1.5, 0.02), 0.085, "#3b57aa", 7, DENIM)
        p.ball(0.12, "#efe3c8", 9, 6, KNIT).move(0.95, y * 1.5, 0.03)
    peg_man(p, 1.10, "#ff8a1f", 1, scarf=LIM)
    p.wire([(-0.34, -0.29, 0.92), (0.36, -0.29, 0.92)], 0.05, "#2a2438", PLASTIC)
    return p


def mv_scarf():
    """The two ends of the scarf. Joint at the neck; they point left."""
    p = Piece(363)
    for i, (d, l) in enumerate(((0.10, 1.05), (-0.12, 0.85))):
        p.sheet([(0, 0.08 + d), (0, -0.08 + d), (-l * 0.5, -0.02 + d * 1.6), (-l, -0.10 + d * 1.2), (-l, 0.12 + d * 1.2), (-l * 0.5, 0.18 + d * 1.6)][::-1], shade(LIM, 0.9 - 0.2 * i), t=0.03, mat=KNIT, bevel=0).move(0, 0.05 * i, 0)
    return p


# --- the turntable truck -------------------------------------------------------------------------------------------------------------------
def mv_turn():
    """A record player on its side goes to the party. Everybody can see what is on."""
    p = Piece(370)
    cream, orange = "#efe0b8", "#e8702a"
    r, ax = 1.0, 2.62
    floor_(p, -4.25, 4.0, 0.72, 0.42, 2.4, y=0.30)
    leaf(p, -ax, 0.78)
    leaf(p, ax, 0.78)
    # the player: plinth, platter well, plinth edge of plywood
    m = p.mark()
    pillow(p, rrect(5.35, 3.62, 0.22, -1.42, 1.16, n=4), orange, 1.7, 0.16, 3, PLASTIC)
    p.sheet(rrect(5.02, 3.28, 0.14, -1.42, 1.33, n=3), cream, t=0.05, mat=WOOD, bevel=0.02).move(0, -0.05, 0)
    turned(p, [(1.52, 0.0), (1.52, -0.12, STEEL, TIN), (1.46, -0.16, shade(STEEL, 1.35), TIN), (1.40, -0.12, shade(STEEL, 0.6), TIN), (0, -0.10, "#2a2438", PLASTIC)], 34, -1.86, 3.14, -0.05)
    for i in range(30):
        a = math.tau * i / 30
        p.sheet(circle(0.028, 6, -1.86 + math.cos(a) * 1.49, 3.14 + math.sin(a) * 1.49), "#ffb35a", t=0, mat=NEON).move(0, -0.215, 0)
    turned(p, [(0.36, 0), (0.36, -0.10, "#2a2438", PLASTIC), (0.30, -0.16, "#4a425e", PLASTIC), (0.16, -0.16, CHROME, TIN), (0, -0.26, CHROME, TIN)], 20, 0.58, 4.02, -0.05)
    M.knob(p, 0.62, 2.62, 0.20, -0.06, "#2a2438", None, deg=30, n=14, tall=0.14)
    M.knob(p, 0.62, 2.10, 0.20, -0.06, "#2a2438", None, deg=-50, n=14, tall=0.14)
    p.sheet(rrect(0.30, 0.18, 0.05, -0.08, 1.52, n=2), "#d8312c", t=0.10, mat=PLASTIC, bevel=0.03).move(0, -0.15, 0)
    p.sheet(rrect(0.30, 0.18, 0.05, 0.30, 1.52, n=2), "#2a2438", t=0.10, mat=PLASTIC, bevel=0.03).move(0, -0.15, 0)
    p.printed("album_a", -0.02, 1.98, 0.62, -0.07, -8, cream)
    p.group(m)
    p.slab(5.5, 2.0, 0.22, K, layers=1, joints=False).move(-1.42, 0.02, 0.96)
    # the cab is an amplifier: valves glow on its roof
    zb = 0.80
    cab = [(1.34, zb + 0.16)] + arch(ax, r, 1.20, zb + 0.16) + [(4.18, zb + 0.10), (4.36, 1.30), (4.30, 2.06), (3.86, 2.24), (3.46, 3.30), (3.20, 3.44), (1.34, 3.44)]
    w1 = [(1.72, 2.22), (3.42, 2.18), (3.08, 3.14), (1.72, 3.16)]
    pillow(p, _tidy(cab), "#57497e", 2.5, 0.20, 4, TIN, holes=[w1], hole_deep=0.2, hole_col="#2a2140").move(0, 0.04, 0)
    inside(p, offset(w1, 0.10), "#2b2142", 1.6)
    p.sheet(offset(w1, -0.16), "#7a5aa8", t=0, mat=PAPER).move(0.12, 1.55, 0.05)
    steering(p, 2.96, 2.44, 1, 0.85)
    p.decal([(1.42, 1.86), (4.28, 1.74), (4.27, 1.90), (1.42, 2.04)], orange, PAPER, y=0.02)
    groove(p, [(1.56, 1.08), (1.56, 2.10), (1.60, 3.26), (3.10, 3.28), (3.56, 2.10), (3.62, 1.96)], 0.035, 0.05)
    p.printed("vu_meter", 3.92, 1.56, 0.34, 0.02, 0, "#57497e")
    p.box(1.9, 1.9, 0.16, STEEL, mat=TIN).move(2.28, 1.3, 3.42)
    for i, x in enumerate((1.72, 2.30, 2.88)):
        h = 0.92 if i != 1 else 1.12
        p.tube(0.25, 0.12, "#2a2438", 14, mat=PLASTIC).move(x, 1.0, 3.58)
        p.tube(0.11, h * 0.62, "#ff9a3a", 10, mat=NEON).move(x, 1.0, 3.72)
        p.halo(x, 3.95, 0.75, "#ff9a3a", 0.70, 14, 0.7, 0.2 + i * 0.2)
        spun(p, [(0.22, 0), (0.24, h * 0.5, "#d9d4ea", GLASS), (0.19, h * 0.86, "#d9d4ea", GLASS), (0.0, h, CHROME, TIN)], 14, x, 1.0, 3.70)
    fender(p, -ax, r, 1.10, 6, 174, 0.75, orange, 0.11, -0.24)
    fender(p, ax, r, 1.18, 2, 178, 0.75, orange, 0.11, -0.24)
    headlamp(p, 4.26, 1.60, 0.30, 1, -0.08, long=10.0)
    taillamp(p, -4.10, 1.40, 0.14, 0.46, -0.02)
    bumper(p, 4.44, 0.92, 2.4, 0.16, y=0.0)
    p.box(0.30, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(1.86, 0.0, 1.82)
    underglow(p, -1.3, 1.3, WARM, 0.44)
    return p


def mv_platter():
    """The record that is on. 1.38 in radius; it turns as fast as a record turns."""
    p = Piece(371)
    M.record(p, 0, 0, 1.38, 0, "disc_b", "#f0b429", n=36, ridges=4, t=0.05, hole=True, spin=20)
    p.decal(shift(rect(0.10, 0.34, 0, 0.86), 0, 0, 1, 35), "#d9b382", TAPE, y=-0.05)
    return p


def mv_tone():
    """Its arm. Joint at the pivot; it points down to the left, onto the record."""
    p = Piece(372)
    pts = [(0, 0, 0), (-0.05, -0.04, -0.55), (-0.34, -0.05, -1.05), (-0.98, -0.05, -1.32)]
    p.wire(bent3(pts), 0.045, CHROME, TIN, k=6)
    p.stick((0, 0, 0), (0.05, 0, 0.36), 0.10, "#2a2438", 10, PLASTIC)
    p.sheet(shift(rrect(0.34, 0.20, 0.05, 0, -0.10, n=2), -1.06, -1.35, 1, 24), MAG, t=0.10, mat=PLASTIC, bevel=0.03).move(0, -0.10, 0)
    return p


# --- the other way: a taxi, a radio with two floors, a grand piano ------------------------------------------------------------------------------
def mv_taxi():
    """A cassette that learned to drive. It is always going the way you are not."""
    p = Piece(380)
    yel, blk = "#f2b61e", "#2a2438"
    r, ax = 0.86, 2.05
    zb = 0.58
    floor_(p, -3.1, 3.1, 0.54, 0.34, 2.1, y=0.42)
    body = [(-3.44, 0.98), (-3.30, zb)] + arch(-ax, r, 1.02, zb) + arch(ax, r, 1.02, zb) + [(3.24, zb), (3.38, 0.90), (3.38, 1.55), (3.20, 1.88), (2.85, 2.10), (2.40, 2.21), (1.62, 2.22), (1.34, 3.28), (1.06, 3.46),
             (-1.12, 3.46), (-1.42, 3.30), (-1.84, 2.22), (-2.45, 2.20), (-2.95, 2.07), (-3.30, 1.84), (-3.48, 1.52)]
    w1 = rrect(1.02, 0.92, 0.42, -0.70, 2.20, n=5)
    w2 = rrect(1.02, 0.92, 0.42, 0.56, 2.20, n=5)
    pillow(p, _tidy(body), yel, 2.6, 0.14, 3, PLASTIC, holes=[w1, w2], hole_deep=0.24)
    inside(p, [(-1.7, 2.05), (1.4, 2.05), (1.1, 3.3), (-1.2, 3.3)], "#2a2148", 1.7)
    for w in (w1, w2):
        p.band(w, 0.09, blk, -0.02)
        p.sheet(offset(w, -0.12), "#6a4fa0", t=0, mat=PAPER).move(-0.05, 1.66, 0.02)
    steering(p, -1.10, 2.36, -1, 0.95)
    p.box(0.5, 0.7, 0.75, "#a81f66", mat=KNIT).move(1.02, 1.05, 2.0)
    # the check stripe, title sticker, screws in the corners
    for i in range(14):
        for j in range(2):
            if (i + j) % 2 == 0:
                x = -1.834 + i * 0.262
                p.decal(rect(0.262, 0.13, x + 0.131, 1.78 + j * 0.13), blk, PAPER, y=-0.02)
    p.sheet(rrect(1.86, 0.62, 0.06, 0.0, 0.92, n=2), MILK, t=0, mat=PAPER).move(0, -0.02, 0)
    p.decal(rect(1.86, 0.09, 0.0, 1.00), MAG, PAPER, y=-0.035)
    p.text("NIGHT FARE", 0.30, INK, 0.02, "BarlowCondensed-Bold", 0.0, -0.045, 1.17, res=1)
    for x, z in ((-3.12, 1.42), (3.10, 1.42)):
        M.screw(p, x, z, 0.075, -0.02)
    groove(p, [(-0.06, 1.62), (-0.06, 3.28)], -0.02, 0.05)
    groove(p, [(1.24, 0.74), (1.24, 2.10)], -0.02, 0.05)
    p.box(0.26, 0.10, 0.08, CHROME, mat=TIN, bottom=True).move(0.18, -0.06, 2.08)
    # the lamp on the roof
    pillow(p, rrect(1.30, 0.50, 0.12, -0.05, 3.52, n=3), blk, 0.7, 0.08, 2, PLASTIC).move(0, 0.8, 0)
    p.neon_text("TAXI", 0.42, WARM, -0.05, 0.74, 3.62, r=0.10, glow=2.2)
    fender(p, -ax, r, 1.02, 4, 178, 0.62, blk, 0.09, -0.20)
    fender(p, ax, r, 1.02, 2, 176, 0.62, blk, 0.09, -0.20)
    headlamp(p, -3.40, 1.40, 0.26, -1, -0.04, long=9.0)
    taillamp(p, 3.30, 1.24, 0.14, 0.40, -0.03)
    bumper(p, -3.56, 0.74, 2.3, 0.14, y=0.1, s=-1)
    bumper(p, 3.48, 0.74, 2.3, 0.13, y=0.1)
    underglow(p, -0.9, 0.9, WARM, 0.36)
    return p


def mv_bus():
    """A radio with two floors. The dial says where it is going, roughly."""
    p = Piece(385)
    wood, dark, cloth = "#a8623a", "#5e3222", "#c98a4e"
    r, ax = 1.02, 2.95
    zb = 0.72
    floor_(p, -4.7, 4.7, 0.62, 0.42, 2.6, y=0.30)
    leaf(p, -ax, 0.74)
    leaf(p, ax, 0.74)
    body = [(-4.92, zb + 0.26)] + arch(-ax, r, 1.22, zb + 0.26) + arch(ax, r, 1.22, zb + 0.26) + [(4.92, zb + 0.26), (4.92, 5.55), (4.55, 6.05), (4.0, 6.25), (-3.7, 6.25), (-4.40, 6.02), (-4.86, 5.35)]
    ups = [rrect(1.22, 1.02, 0.18, x, 4.55, n=3) for x in (-2.75, -1.15, 0.45, 2.05, 3.65)]
    cab = [(-4.50, 2.62), (-3.46, 2.62), (-3.46, 3.80), (-4.44, 3.80)]
    dial = [(0.55 + math.cos(math.radians(a)) * 1.55, 2.32 + math.sin(math.radians(a)) * 1.55) for a in range(180, -1, -12)]
    pillow(p, _tidy(body), wood, 2.8, 0.22, 4, WOOD, holes=ups + [cab], hole_deep=0.2, hole_col=dark, scale=1.0)
    inside(p, rrect(8.3, 1.5, 0.1, 0.4, 4.35, n=2), "#e9b45a", 1.5)
    for i, u in enumerate(ups):
        p.band(u, 0.10, BRASS, -0.02)
    inside(p, offset(cab, 0.08), "#2b2142", 1.7)
    p.sheet(offset(cab, -0.16), "#7a5aa8", t=0, mat=PAPER).move(-0.06, 1.62, 0.04)
    p.band(cab, 0.09, BRASS, -0.02)
    steering(p, -4.16, 2.86, -1, 0.85)
    # grille cloth behind three slats, dial with stations, knobs
    p.sheet(rrect(1.86, 1.46, 0.18, -2.32, 2.46, n=3), cloth, t=0, mat=KNIT).move(0, -0.02, 0)
    for i in range(5):
        p.sheet(rrect(0.12, 1.46, 0.05, -3.04 + 0.36 * i, 2.46, n=2), dark, t=0.10, mat=WOOD, bevel=0.03).move(0, -0.11, 0)
    p.band(rrect(1.94, 1.54, 0.20, -2.32, 2.42, n=3), 0.09, BRASS, -0.05)
    p.sheet(dial, "#ffe2a8", t=0, mat=SCREEN).move(0, 0, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.col] = (*lin("#fff0c8"), PAPER / 32.0)
        f[p.edge] = 0
    p.move(0, -0.02, 0)
    p.band(dial, 0.12, BRASS, -0.05)
    for a in range(20, 161, 14):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.band([(0.55 + c * 1.18, 2.32 + s_ * 1.18), (0.55 + c * 1.40, 2.32 + s_ * 1.40)], 0.05, INK, -0.04, False)
    p.text("moon   rain   home", 0.22, "#a02818", 0.02, "SpecialElite-Regular", 0.55, -0.045, 2.86, res=1)
    p.neon(arc(1.66, 178, 2, 18, 0.55, 2.32), WARM, r=0.045, y=-0.10, glow=6)
    for x, d in ((2.75, 40), (3.75, -60)):
        M.knob(p, x, 2.90, 0.36, -0.03, dark, BRASS, deg=d, n=18, tall=0.20)
    p.band([(-4.80, 4.16), (4.86, 4.16)], 0.10, BRASS, -0.02, False)
    p.band([(-4.82, 2.12), (-4.2, 2.12), (4.86, 2.12)], 0.08, BRASS, -0.02, False)
    p.printed("poster_dj", 3.10, 3.62, 0.72, -0.03, 4, wood)
    p.printed("price", 4.30, 3.62, 0.62, -0.03, -8, wood)
    # roof: a parcel, a suitcase, the socket of the aerial
    p.box(0.6, 0.6, 0.22, "#2a2438", mat=PLASTIC).move(3.4, 1.6, 6.22)
    speck_box(p, -1.9, 6.24, 1.3, 0.85, K, 0.7, 1.2, label="stamp_moon")
    p.sheet(rrect(1.5, 0.95, 0.12, 0.0, 6.24, n=2), "#c2402e", t=0.8, mat=CORK, bevel=0.06).move(0, 0.8, 0)
    p.wire([(-0.25, 0.86, 7.16), (-0.2, 0.86, 7.32), (0.2, 0.86, 7.32), (0.25, 0.86, 7.16)], 0.04, "#2a2438", PLASTIC)
    p.wire([(-2.7, 0.9, 6.26), (-2.0, 0.75, 7.14), (0.7, 0.75, 7.22), (0.95, 0.9, 6.26)], 0.03, CREAM, PAPER, k=5)
    fender(p, -ax, r, 1.20, 2, 178, 0.75, dark, 0.12, -0.24, WOOD)
    fender(p, ax, r, 1.20, 2, 178, 0.75, dark, 0.12, -0.24, WOOD)
    headlamp(p, -4.92, 1.62, 0.32, -1, -0.06, long=10.0)
    taillamp(p, 4.84, 1.42, 0.16, 0.52, -0.03)
    bumper(p, -5.06, 0.92, 2.6, 0.17, y=0.0, s=-1)
    bumper(p, 5.02, 0.92, 2.6, 0.15, y=0.0)
    underglow(p, -1.5, 1.5, WARM, 0.44)
    return p


def mv_needle():
    """The needle of the big dial. Joint at its foot, 1.35 long, straight up."""
    p = Piece(386)
    p.sheet([(-0.045, 0), (0.045, 0), (0.012, 1.30), (-0.012, 1.30)], "#e23b2e", t=0.05, mat=PLASTIC, bevel=0.01)
    p.sheet(circle(0.15, 14), BRASS, t=0.10, mat=TIN, bevel=0.03).move(0, -0.06, 0)
    return p


def mv_limo():
    """A grand piano on its way to a concert. The lid stays open, for the sound."""
    p = Piece(390)
    lac, wine = "#4a2a66", "#c2246c"
    r, ax = 0.92, 3.15
    zb = 0.60
    floor_(p, -4.9, 4.9, 0.56, 0.36, 2.3, y=0.42)
    low_ = [(-5.05, 1.02), (-4.86, zb)] + arch(-ax, r, 1.14, zb) + arch(ax, r, 1.14, zb) + [(4.70, zb), (4.95, 0.94), (4.96, 1.78), (4.60, 2.24), (3.2, 2.46), (0.6, 2.52), (-1.45, 2.48), (-3.20, 2.36), (-4.80, 2.10), (-5.12, 1.68)]
    pillow(p, _tidy(low_), lac, 2.7, 0.15, 3, PLASTIC)
    p.band([(-4.86, 1.84), (-4.30, 2.02)], 0.05, BRASS, -0.02, False)
    p.band([(-1.92, 2.16), (0.4, 2.26), (1.95, 2.24)], 0.05, BRASS, -0.02, False)
    p.band([(4.24, 2.08), (4.78, 1.86)], 0.05, BRASS, -0.02, False)
    # keys along the flank
    kx0, kz, kn = -1.62, 1.02, 26
    pillow(p, rrect(3.62, 0.72, 0.08, 0.02, kz - 0.10, n=2), "#241632", 0.3, 0.06, 2, PLASTIC).move(0, -0.18, 0)
    for i in range(kn):
        p.box(0.120, 0.06, 0.50, MILK, mat=PLASTIC, bottom=True).move(kx0 + 0.06 + i * 0.128, -0.22, kz + 0.02)
        if i % 7 in (0, 1, 3, 4, 5):
            p.box(0.075, 0.08, 0.30, "#17131f", mat=PLASTIC, bottom=True).move(kx0 + 0.124 + i * 0.128, -0.26, kz + 0.22)
    # strings under the lid, lid on its stick
    p.sheet([(0.55, 2.44), (4.20, 2.24), (3.6, 2.60), (0.55, 2.86)], BRASS, t=0.06, mat=TIN, bevel=0.02).move(0, 0.9, 0)
    for i in range(9):
        p.stick((0.70 + 0.10 * i, 0.86, 2.46), (3.9 - 0.18 * i, 0.86, 2.36 + 0.03 * i), 0.012, "#ffe2a8", 4, TIN)
    lid = [(4.55, 2.18), (4.30, 3.10), (3.40, 4.05), (1.90, 4.62), (0.60, 4.55), (0.50, 4.40), (1.80, 4.44), (3.22, 3.90), (4.06, 3.04), (4.36, 2.18)]
    pillow(p, lid, lac, 1.5, 0.05, 2, PLASTIC, side=shade(lac, 1.3)).move(0, 1.0, 0)
    p.sheet([(4.36, 2.24), (4.06, 3.04), (3.22, 3.88), (1.80, 4.42), (0.62, 4.38), (0.62, 2.60)], wine, t=0, mat=KNIT).move(0, 2.45, 0)
    p.stick((1.05, 0.98, 2.56), (1.55, 1.02, 4.44), 0.045, BRASS, 7, TIN)
    # the driver's place, open, with a windscreen and a red seat
    pillow(p, smooth([(-2.02, 2.24), (-1.30, 2.32), (-1.18, 3.06), (-1.44, 3.18), (-1.66, 2.66), (-2.02, 2.56)], 1), wine, 1.5, 0.12, 3, KNIT).move(0, 0.55, 0)
    p.sheet([(-3.36, 2.14), (-3.24, 2.14), (-2.86, 2.92), (-2.98, 2.96)], CHROME, t=1.6, mat=TIN, bevel=0.03).move(0, 0.45, 0)
    steering(p, -2.74, 2.56, -1, 1.1)
    # grille of organ pipes
    for i in range(6):
        p.tube(0.085, 0.72 - 0.05 * i, BRASS, 8, mat=TIN).move(-4.98 + 0.17 * i, 0.06, 1.02)
    fender(p, -ax, r, 1.10, 2, 178, 0.66, wine, 0.10, -0.26)
    fender(p, ax, r, 1.10, 2, 178, 0.66, wine, 0.10, -0.26)
    headlamp(p, -4.98, 1.60, 0.27, -1, -0.10, BRASS and LAMP_, BRASS, long=9.5)
    taillamp(p, 4.88, 1.18, 0.14, 0.44, -0.06)
    bumper(p, -5.24, 0.80, 2.4, 0.13, BRASS, y=0.1, s=-1)
    bumper(p, 5.06, 0.80, 2.4, 0.13, BRASS, y=0.1)
    p.printed("disc_a", 4.36, 1.42, 0.42, -0.11, 0, lac)
    underglow(p, -1.8, 1.8, VIO, 0.36)
    return p


def mv_hammers():
    """A row of felt hammers. They jump with the music. Joint in the middle of their rail."""
    p = Piece(391)
    p.box(2.4, 0.16, 0.12, "#5e3222", mat=WOOD, bottom=True)
    for i in range(9):
        x = -1.08 + i * 0.27
        p.stick((x, 0, 0.08), (x + 0.05, 0, 0.62), 0.028, "#e3c08c", 5, WOOD)
        p.ball(0.095, "#e8604c" if i % 2 else MILK, 9, 6, KNIT, squash=1.3).move(x + 0.05, 0, 0.68)
    return p


def mv_maestro():
    """The chauffeur, who is also the pianist. White tie."""
    p = Piece(392)
    p.box(0.62, 0.62, 0.70, "#2a2438", mat=KNIT).move(0, 0, -0.62)
    p.sheet([(-0.16, 0.02), (-0.02, -0.05), (-0.16, -0.12)][::-1], WHITE, t=0.05, mat=PAPER).move(0, -0.36, 0)
    p.sheet([(0.12, 0.02), (-0.02, -0.05), (0.12, -0.12)], WHITE, t=0.05, mat=PAPER).move(0, -0.36, 0)
    cork_man(p, 0.42, 0.96, "#a04dff", -1, grin="mouth_ooh")
    m = p.mark()
    p.tube(0.52, 0.06, "#2a2438", 18, mat=KNIT)
    p.tube(0.34, 0.52, "#2a2438", 18, r2=0.38, mat=KNIT, lid="#3a3352")
    p.tube(0.35, 0.10, MAG, 18, mat=KNIT, open_=True).move(0, 0, 0.05)
    p.group(m).turn(7, "Y").move(0, 0, 0.95)
    return p


def mv_candles():
    """Three candles on an arm: it is that kind of piano. Joint at the foot."""
    p = Piece(393)
    p.stick((0, 0, 0), (0, 0, 0.55), 0.045, BRASS, 7, TIN)
    p.wire(bent3([(-0.42, 0, 0.62), (-0.36, 0, 0.44), (0, 0, 0.40), (0.36, 0, 0.44), (0.42, 0, 0.62)]), 0.035, BRASS, TIN, k=6)
    for x, z in ((-0.42, 0.62), (0, 0.55), (0.42, 0.62)):
        p.tube(0.10, 0.04, BRASS, 10, mat=TIN).move(x, 0, z)
        p.tube(0.055, 0.34, MILK, 8, mat=PLASTIC).move(x, 0, z + 0.04)
        p.ball(0.06, "#ffc45a", 8, 6, NEON, squash=1.9).move(x, 0, z + 0.48)
        p.halo(x, z + 0.48, 0.55, "#ffb04a", -0.08, 12, 0.8, 0.3 + x)
    return p


# --- in the air -----------------------------------------------------------------------------------------------------------------------------
def mv_ball():
    """A mirror ball with the evening off. It carries its own loudspeaker."""
    p = Piece(395)
    n, rings, r = 18, 10, 1.75
    for j in range(rings):
        for i in range(n):
            a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
            b0, b1 = math.pi * j / rings, math.pi * (j + 1) / rings
            if math.sin((a0 + a1) / 2) > 0.3:
                continue
            P = [Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) * r for a, b in ((a0, b1), (a1, b1), (a1, b0), (a0, b0))]
            cen = sum(P, Vector()) / 4
            P = [cen + (q - cen) * 0.90 for q in P]
            c = ("#d9d3ea", "#b9b2d4", "#8f86b4", "#e8c2e0", "#a9c0ee")[(i * 5 + j * 3 + (i * j) % 7) % 5]
            f = p.bm.faces.new([p.bm.verts.new(q) for q in P])
            f.normal_update()
            if f.normal.dot(cen) < 0:
                f.normal_flip()
            p._paint((f,), c, FOIL, 3.0)
    p.ball(r * 0.965, "#3b3458", 18, 10, PLASTIC)
    p.tube(0.36, 0.36, CHROME, 12, mat=TIN).move(0, 0, r - 0.04)
    p.tube(0.30, 0.24, CHROME, 12, mat=TIN).move(0, 0, -r - 0.16)
    for a in (-52, 52):                                            # two small propellers keep it up
        x, z = math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r
        p.stick((x * 0.95, 0, z * 0.95), (x * 1.25, 0, z * 1.25), 0.06, CHROME, 6, TIN)
    return p


def mv_prop():
    """A propeller seen from the side: a blur would be a lie, so it turns. Joint in its middle."""
    p = Piece(396)
    p.ball(0.12, MAG, 10, 6, PLASTIC)
    for k in (-1, 1):
        p.sheet([(q[0] * k, q[1]) for q in smooth([(0.05, -0.05), (0.85, -0.13), (0.98, 0.02), (0.80, 0.13), (0.05, 0.06)], 1)][::k], MILK, t=0.04, mat=PLASTIC, bevel=0)
    return p


def mv_speaker():
    """The loudspeaker that dangles below. Joint at the top of its cords."""
    p = Piece(397)
    for x in (-1, 1):
        p.stick((0, 0, 0), (x * 0.60, 0, -1.10), 0.03, CHROME, 5, TIN)
    pillow(p, rrect(1.56, 1.66, 0.14, 0, -2.76, n=3), PLUM, 1.1, 0.10, 3, CARD, holes=[circle(0.54, 18, 0, -1.92)], hole_deep=0.3).move(0, -0.5, 0)
    M.speaker(p, 0, -1.92, 0.55, y=-0.5, n=18, cap_=MAG, screws=4, deep=0.3)
    for x in (-0.52, 0.52):
        M.screw(p, x, -2.62, 0.06, -0.52)
    M.dot(p, 0.0, -2.60, 0.07, LIM, -0.54, 6)
    return p


NEON_POWER = 14.0
PROPS = [
    ("mv_w_reel", mv_w_reel, 1.3), ("mv_w_record", mv_w_record, 1.3), ("mv_w_gold", mv_w_gold, 1.3), ("mv_w_cd", mv_w_cd, 1.3), ("mv_w_knob", mv_w_knob, 1.3),
    ("mv_w_drive", mv_w_drive, 1.3), ("mv_w_train", mv_w_train, 1.3), ("mv_rod", mv_rod, 0.8),
    ("mv_reel", mv_reel, 1.2), ("mv_dj", mv_dj, 1.4), ("mv_sock", mv_sock, 1.4), ("mv_peg", mv_peg, 1.4), ("mv_spool", mv_spool, 1.4), ("mv_dice", mv_dice, 1.0),
    ("mv_racer", mv_racer, 1.3), ("mv_conductor", mv_conductor, 1.3), ("mv_rider", mv_rider, 1.2), ("mv_maestro", mv_maestro, 1.3),
    ("mv_aerial", mv_aerial, 0.8), ("mv_aerial2", mv_aerial2, 0.8), ("mv_cone", mv_cone, 1.2), ("mv_brake", mv_brake, 0.3), ("mv_lantern", mv_lantern, 0.8), ("mv_cord", mv_cord, 0.8), ("mv_scarf", mv_scarf, 0.8),
    ("mv_platter", mv_platter, 1.1), ("mv_tone", mv_tone, 0.8), ("mv_needle", mv_needle, 0.8), ("mv_hammers", mv_hammers, 0.9), ("mv_candles", mv_candles, 0.8),
    ("mv_prop", mv_prop, 0.8), ("mv_speaker", mv_speaker, 1.2),
    ("mv_coupe", mv_coupe, 1.5), ("mv_van", mv_van, 1.4), ("mv_scoot", mv_scoot, 1.5), ("mv_turn", mv_turn, 1.3), ("mv_taxi", mv_taxi, 1.4), ("mv_bus", mv_bus, 1.2), ("mv_limo", mv_limo, 1.3), ("mv_ball", mv_ball, 1.1),
    ("mv_loco", mv_loco, 1.5), ("mv_wag_a", mv_wag_a, 1.3), ("mv_wag_b", mv_wag_b, 1.3), ("mv_wag_tail", mv_wag_tail, 1.3), ("mv_rail", mv_rail, 0.5),
]
_BODIES = ("mv_coupe", "mv_van", "mv_scoot", "mv_turn", "mv_taxi", "mv_bus", "mv_limo", "mv_loco", "mv_wag_a", "mv_wag_b", "mv_wag_tail")
AIRBORNE = tuple(q[0] for q in PROPS if q[0] not in _BODIES)
_TRAIN = dict(axles=[(-1.2, 0.62), (1.2, 0.62)], wheels="mv_w_train", track=(0.12, 2.25), hz=4.2, damp=0.45, cg=0.5, rails=True, belly=0.75, nose=2.0, tail=-2.0, high=ROOF)
_PEOPLE = [("mv_reel", (-0.80, 0.30, 2.41), "spin", dict(gear=0.20)), ("mv_reel", (0.80, 0.30, 2.41), "spin", dict(gear=0.26)),
           ("mv_rider", (-0.06, 0.62, 2.02), "bob", dict(hz=2.4, damp=0.2, far=0.12, lean=0.8, nod=0.05))]
RIGS = {
    "coupe": dict(body="mv_coupe", nose=4.35, tail=-4.6, high=3.1, axles=[(-2.38, 0.86), (2.38, 0.86)], wheels="mv_w_reel", track=(0.12, 2.25),
                  hz=1.9, damp=0.24, cg=0.9, pull=4.2, top=1.12, belly=0.52, belly_nose=0.50, puff=(-4.6, 0.7, 0.8),
                  parts=[("mv_reel", (-0.72, 0.30, 1.32), "spin", dict(gear=0.16, idle=0.05)), ("mv_reel", (0.72, 0.30, 1.32), "spin", dict(gear=0.21, idle=0.05)),
                         ("mv_dj", (0.02, 1.05, 1.92), "bob", dict(hz=2.6, damp=0.18, far=0.16, lean=0.9, nod=0.10)),
                         ("mv_dice", (0.72, 0.62, 2.82), "hang", dict(len=0.45, damp=1.2)),
                         ("mv_aerial", (-3.45, 1.6, 2.08), "whip", dict(hz=1.7, damp=0.07, len=1.6)),
                         ("mv_brake", (-3.86, -0.16, 1.57), "brake")]),
    "van": dict(body="mv_van", nose=4.85, tail=-4.75, high=4.9, axles=[(-2.75, 1.0), (2.75, 1.0)], wheels="mv_w_gold", track=(0.10, 2.4),
                hz=1.55, damp=0.30, cg=1.5, pull=3.0, top=0.95, hop=0.16, belly=0.62, belly_nose=0.74, belly_tail=0.74, puff=(1.72, -0.02, 5.35), chimney=True,
                parts=[("mv_cone", (-3.18, 0.02, 3.02), "beat", dict(by=0.16, on=0)), ("mv_cone", (0.68, 0.02, 3.02), "beat", dict(by=0.16, on=0)),
                       ("mv_sock", (2.62, 1.0, 2.02), "bob", dict(hz=2.1, damp=0.16, far=0.24, lean=0.8, nod=0.06)),
                       ("mv_aerial2", (-4.05, 1.9, 4.68), "whip", dict(hz=1.5, damp=0.05, len=1.9)),
                       ("mv_brake", (-4.42, -0.12, 1.67), "brake")]),
    "scoot": dict(body="mv_scoot", nose=2.2, tail=-1.95, high=2.6, axles=[(-1.12, 0.66), (1.20, 0.66)], wheels="mv_w_cd", track=(0.12, 1.35),
                  hz=2.3, damp=0.22, cg=1.0, pull=5.5, top=1.22, belly=0.5, puff=(-1.7, 0.75, 1.0),
                  parts=[("mv_racer", (-0.52, 0.72, 2.20), "bob", dict(hz=2.4, damp=0.2, far=0.14, lean=0.7, nod=0.04)),
                         ("mv_scarf", (-0.72, 0.66, 2.34), "whip", dict(hz=1.3, damp=0.10, len=1.0, dir=180, wind=0.010)),
                         ("mv_cord", (-1.70, 0.75, 1.12), "whip", dict(hz=0.9, damp=0.10, len=1.8, dir=180, wind=0.004)),
                         ("mv_brake", (-1.42, 0.30, 1.56), "brake")]),
    "deck": dict(body="mv_turn", nose=4.65, tail=-4.4, high=4.8, axles=[(-2.62, 1.0), (2.62, 1.0)], wheels="mv_w_gold", track=(0.10, 2.4),
                 hz=1.5, damp=0.24, cg=1.7, pull=2.8, top=0.92, belly=0.70, belly_nose=0.76, belly_tail=0.74, puff=(-4.4, 0.6, 0.9),
                 parts=[("mv_platter", (-1.86, -0.20, 3.14), "spin", dict(idle=0.555)), ("mv_tone", (0.58, -0.30, 4.02), "wag", dict(amp=0.035, hz=0.12, mid=0.04)),
                        ("mv_sock", (2.42, 1.0, 1.82), "bob", dict(hz=2.1, damp=0.16, far=0.24, lean=0.8, nod=0.06)),
                        ("mv_aerial", (3.12, 1.9, 3.44), "whip", dict(hz=1.6, damp=0.06, len=1.7)),
                        ("mv_brake", (-4.10, -0.12, 1.63), "brake")]),
    "taxi": dict(body="mv_taxi", nose=3.62, tail=-3.72, high=3.5, axles=[(-2.05, 0.86), (2.05, 0.86)], wheels="mv_w_reel", track=(0.12, 2.25),
                 hz=1.7, damp=0.20, cg=1.1, pull=3.8, top=1.1, belly=0.54, puff=(3.5, 0.6, 0.7),
                 parts=[("mv_peg", (-0.56, 1.02, 1.98), "bob", dict(hz=2.3, damp=0.18, far=0.18, lean=0.9, nod=0.06)),
                        ("mv_dice", (-1.08, 0.52, 3.10), "hang", dict(len=0.45, damp=1.2)),
                        ("mv_aerial", (2.4, 1.8, 1.98), "whip", dict(hz=1.8, damp=0.07, len=1.6)),
                        ("mv_brake", (3.30, -0.16, 1.44), "brake")]),
    "bus": dict(body="mv_bus", nose=5.15, tail=-5.25, high=6.25, axles=[(-2.95, 1.02), (2.95, 1.02)], wheels="mv_w_knob", track=(0.10, 2.5),
                hz=1.25, damp=0.20, cg=2.4, pull=2.4, top=0.85, belly=0.60, belly_nose=0.74, belly_tail=0.74, puff=(5.1, 0.6, 0.8),
                parts=[("mv_needle", (0.55, -0.06, 2.34), "wag", dict(amp=0.85, hz=0.06)),
                       ("mv_peg", (-3.98, 1.0, 2.42), "bob", dict(hz=2.0, damp=0.18, far=0.2, lean=0.8, nod=0.05)),
                       ("mv_rider", (-2.75, 0.7, 4.02), "peep", dict(up=0.42, off=0.0)), ("mv_rider", (0.45, 0.7, 4.02), "peep", dict(up=0.42, off=2.0)), ("mv_conductor", (2.05, 0.7, 3.92), "peep", dict(up=0.42, off=4.0)),
                       ("mv_aerial2", (3.4, 1.6, 6.42), "whip", dict(hz=1.3, damp=0.05, len=2.0)),
                       ("mv_brake", (4.84, -0.12, 1.68), "brake")]),
    "limo": dict(body="mv_limo", nose=5.2, tail=-5.4, high=2.5, axles=[(-3.15, 0.92), (3.15, 0.92)], wheels="mv_w_record", track=(0.12, 2.35),
                 hz=1.35, damp=0.16, cg=0.9, pull=3.2, top=1.0, belly=0.54, belly_nose=0.62, belly_tail=0.62, puff=(5.0, 0.6, 0.7),
                 parts=[("mv_hammers", (2.25, 0.80, 2.42), "beat", dict(by=0.0, grow=0.22, on=0)),
                        ("mv_maestro", (-1.98, 1.15, 2.86), "bob", dict(hz=2.0, damp=0.16, far=0.2, lean=0.8, nod=0.08)),
                        ("mv_candles", (-0.55, 1.2, 2.44), "whip", dict(hz=2.6, damp=0.10, len=0.9)),
                        ("mv_brake", (4.88, -0.18, 1.40), "brake")]),
    "ball": dict(body="mv_ball", nose=2.4, tail=-2.4, high=2.0, axles=[(-0.9, 0.1), (0.9, 0.1)], wheels="", floats=True, hz=0.8, damp=0.35, cg=0.4, round=2.0, pull=1.2,
                 parts=[("mv_speaker", (0, 0, -1.86), "hang", dict(len=1.9, damp=0.5, wind=0.35)), ("mv_prop", (-1.72, 0, 1.35), "spin", dict(idle=5.3)), ("mv_prop", (1.72, 0, 1.35), "spin", dict(idle=-5.7))]),
    # the 4:15. It does not run in a lane; mixtape.gd takes it out of the station
    "loco": dict(body="mv_loco", nose=3.35, tail=-2.75, high=ROOF, axles=[(-1.72, 0.80), (0.12, 0.80), (2.02, 0.62)], wheels=["mv_w_drive", "mv_w_drive", "mv_w_train"], track=(0.12, 2.25),
                 hz=4.4, damp=0.45, cg=0.35, rails=True, belly=0.95, belly_nose=0.45, puff=(2.28, 1.18, 4.3), chimney=True,
                 parts=[("mv_rod", (0, -0.20, 0), "rod", dict(axle=0, rr=0.40)), ("mv_spool", (-1.72, 0.85, 2.02), "bob", dict(hz=2.2, damp=0.2, far=0.14, lean=0.8, nod=0.06)),
                        ("mv_brake", (-2.66, -0.06, 2.15), "brake")]),
    "wag_a": dict(_TRAIN, body="mv_wag_a", parts=_PEOPLE),
    "wag_b": dict(_TRAIN, body="mv_wag_b", parts=_PEOPLE),
    "wag_tail": dict(_TRAIN, body="mv_wag_tail", parts=[("mv_conductor", (-1.36, 0.70, 1.86), "bob", dict(hz=1.9, damp=0.18, far=0.14, lean=0.7, nod=0.05)),
                                                          ("mv_lantern", (-1.84, -0.10, 3.20), "hang", dict(len=0.6, damp=0.5, wind=0.10)), ("mv_brake", (-1.96, -0.10, 1.47), "brake")]),
}
