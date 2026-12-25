"""World 2, vehicles: what drives down Mixtape Mile at night. Tape decks, boomboxes, records, a grand piano, a radio with two floors,
and the 4:15, which is a train of cassettes."""
from wheels import *
import mixtape as M

PLUM, NIGHT, SOOT, GRAPH, MILK = M.PLUM, M.NIGHT, M.SOOT, M.GRAPH, M.MILK
MAG, VIO, BLU, LIM = M.MAG, M.VIO, M.BLU, M.LIM
WARM, CONE, TAPE_ = M.WARM, M.CONE, M.TAPE_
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
    lower = [(-3.72, zb + 0.10)] + arch(-ax, r, 1.10, zb) + arch(ax, r, 1.10, zb) + [(3.80, zb + 0.06), (4.16, 0.92), (4.10, 1.30), (3.55, 1.62), (1.75, 1.98), (-2.05, 2.06), (-3.70, 2.10), (-4.02, 1.72), (-3.94, 1.02)]
    deck = rrect(2.86, 0.92, 0.42, -0.02, 0.86, n=5)
    floor_(p, -3.5, 3.7, 0.52, 0.34, 2.1, y=0.45)
    pillow(p, lower, blue, 2.7, 0.30, 4, PLASTIC, holes=[deck], crown=0.10, hole_deep=0.30)
    # the deck in the door: tape between two reels, a lit slot behind them
    inside(p, offset(deck, 0.05), "#e9b45a", 0.52)
    for x, rr in ((-0.72, 0.50), (0.72, 0.36)):
        p.sheet([(max(-1.36, min(1.36, q[0])), max(0.90, min(1.74, q[1]))) for q in circle(rr, 20, x, 1.32)], shade(TAPE_, 1.15), t=0, mat=PLASTIC).move(0, 0.40, 0)
    p.band([(-1.30, 1.02), (-0.72, 0.935), (0.72, 0.935), (1.30, 1.02)], 0.06, TAPE_, 0.38, False, PLASTIC)
    p.band(rrect(2.86, 0.92, 0.42, -0.02, 0.86, n=5), 0.07, MILK, -0.115)
    p.printed("vu_meter", 0.0, 1.34, 0.36, 0.36, 0, INK)
    # cream sill, pinstripe, door
    pillow(p, [(-1.18, 0.40), (1.18, 0.40), (1.22, 0.80), (-1.22, 0.80)], MILK, 0.30, 0.08, 2, PLASTIC).move(0, -0.20, 0)
    p.wire([(-1.15, -0.24, 0.62), (1.15, -0.24, 0.62)], 0.05, CHROME, TIN)
    p.band([(-3.62, 1.90), (-1.9, 1.86), (1.7, 1.80), (3.62, 1.44)], 0.07, MAG, -0.135, False)
    p.band([(-3.58, 1.79), (-1.9, 1.75), (1.7, 1.69), (3.50, 1.36)], 0.035, MILK, -0.135, False)
    for x in (-1.62, 1.62):
        groove(p, [(x, 0.62), (x * 1.02, 1.86)], -0.135, 0.05)
    p.box(0.34, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(-1.36, -0.16, 1.62)
    # play, wind, stop: the gills on the bonnet
    for i, c in enumerate((MILK, MILK, MAG, MILK)):
        p.box(0.34, 1.7, 0.15, c, mat=PLASTIC).turn(12, "Y").move(2.02 + i * 0.42, 1.35, 1.90 - i * 0.085)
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
    fender(p, -ax, r, 1.06, 6, 176, 0.62, deep, 0.10, -0.22)
    fender(p, ax, r, 1.06, 4, 172, 0.62, deep, 0.10, -0.22)
    headlamp(p, 4.02, 1.14, 0.25, 1, -0.02, long=9.5)
    p.neon([(3.60, 0.74), (4.10, 0.98)], CYAN, r=0.045, y=-0.02, glow=6)
    taillamp(p, -3.86, 1.36, 0.14, 0.42, -0.08)
    bumper(p, 4.18, 0.66, 2.2, 0.13, y=0.2)
    p.printed("disc_b", 3.55, 1.16, 0.40, -0.14, 12, blue)
    p.text("A", 0.55, MILK, 0.03, "Shrikhand-Regular", -3.66, -0.15, 1.22, res=2)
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


NEON_POWER = 14.0
PROPS = [
    ("mv_w_reel", mv_w_reel, 1.3), ("mv_w_record", mv_w_record, 1.3), ("mv_w_gold", mv_w_gold, 1.3), ("mv_w_cd", mv_w_cd, 1.3), ("mv_w_knob", mv_w_knob, 1.3),
    ("mv_reel", mv_reel, 1.2), ("mv_dj", mv_dj, 1.4), ("mv_sock", mv_sock, 1.4), ("mv_peg", mv_peg, 1.4), ("mv_spool", mv_spool, 1.4), ("mv_dice", mv_dice, 1.0),
    ("mv_aerial", mv_aerial, 0.8), ("mv_aerial2", mv_aerial2, 0.8), ("mv_cone", mv_cone, 1.2), ("mv_brake", mv_brake, 0.3),
    ("mv_coupe", mv_coupe, 1.5), ("mv_van", mv_van, 1.4),
]
AIRBORNE = tuple(q[0] for q in PROPS if q[0] not in ("mv_coupe", "mv_van"))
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
}
