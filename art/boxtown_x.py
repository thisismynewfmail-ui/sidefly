"""World 1, set pieces: the window it all starts from, the Stacker, the parcel gate, and other residents."""
from parts import *
from boxtown import TEAL, CORAL, SAND, NAVY, K, DECK

YELLOW = "#f7c52e"


def bh_home():
    """Third floor, yellow curtain. The street door is open, there is a mat."""
    p = Piece(61)
    w = 25
    z = 0
    # ground floor: door, mat, letter box
    h = 11
    door = [(1.0, 0.01), (7.4, 0.01), (7.4, 8.0), (1.0, 8.0)]
    boards(p, w, h - LEDGE, "#c98a5a", 1, holes=[door], back=0, patches=2)
    p.box(w - 0.6, 7, h - LEDGE, shade(K, 0.30)).move(0, 6.4, 0)
    p.panel(6.4, 8.0, WINDOW, YELLOW, 4.2, 2.6, 0, ((21, 0), (22, 0), (22, 1), (21, 1)))
    p.sheet([(0.5, 0), (1.0, 0), (1.0, 8.0), (7.4, 8.0), (7.4, 0), (7.9, 0), (7.9, 8.6), (0.5, 8.6)], CREAM, t=0.35, mat=WOOD, bevel=0.08).move(0, -0.35, 0)
    m = p.mark()                                                   # the open door
    p.sheet(rect(5.6, 7.7, 2.8, 0.05), CORAL, t=0.4, mat=WOOD, bevel=0.1)
    p.sheet(rect(3.6, 2.4, 2.8, 4.3), shade(CORAL, 0.86), t=0.12, mat=WOOD, bevel=0.05).move(0, -0.12, 0)
    p.sheet(rect(2.0, 0.5, 2.8, 2.9), BRASS, t=0.10, mat=TIN, bevel=0.04).move(0, -0.10, 0)
    p.ball(0.24, BRASS, 8, 6, TIN).move(5.0, -0.25, 3.8)
    p.group(m).turn(-58, "Z").move(7.7, -0.3, 0)
    p.box(7.2, 3.4, 0.16, "#4f8f7a", mat=KNIT).move(4.2, -3.4, 0.0)
    p.string_ = None
    awning(p, 4.2, 10.2, 8.6, 3.0, 1.5, stripes=6, color=WHITE, alt=YELLOW, mat=PAPER)
    window(p, -7.0, 2.4, 5.0, 4.4, AMBER, CREAM, n=2)
    plant(p, -10.6, 0, -1.2, 1.3)
    plant(p, 10.6, 0, -1.2, 1.5, YELLOW)
    p.digits(3, 10.3, 7.4, 1.8, -0.03, K)
    ledge(p, w, 8.2, h, K, 1.1)
    z = h
    # first floor
    boards(p, w - 1.5, 11 - LEDGE, SAND, 2, z=z, patches=2)
    for x in (-6.6, 0.2, 7.0):
        window(p, x, z + 2.6, 3.8, 4.4, "#ff9f5a" if x else "#8fe7ff", CREAM)
    laundry(p, (-11.5, -1.6, z + 9.0), (3.0, -1.6, z + 9.0), 0.5, 9)
    ledge(p, w - 1.5, 8.2, z + 11, K, 1.0)
    z += 11
    # the third floor
    boards(p, w - 3.0, 14 - LEDGE, TEAL, 3, z=z, patches=1)
    window(p, -7.4, z + 3.0, 3.2, 4.6, "#ff9f5a", CREAM)
    window(p, 7.6, z + 3.0, 3.2, 4.6, AMBER, CREAM)
    # her window: wide open, warm, curtains blowing out
    p.sheet(rect(6.4, 7.4, 0, z + 2.0), CREAM, t=0.45, holes=[rect(5.0, 6.2, 0, z + 2.6)], mat=WOOD, bevel=0.10).move(0, -0.45, 0)
    p.panel(5.0, 6.2, WINDOW, "#ffcf5a", 0, -0.05, z + 2.6, ((34, 0), (35, 0), (35, 1), (34, 1)))
    p.box(7.4, 1.7, 0.45, CREAM, mat=WOOD, bottom=True).move(0, -0.95, z + 1.7)
    for s in (-1, 1):
        m = p.mark()                                               # shutters
        p.sheet(rect(2.6, 6.4, 1.3, 0), CORAL, t=0.22, mat=WOOD, bevel=0.06)
        for k in range(6):
            p.box(2.0, 0.14, 0.34, shade(CORAL, 0.8), mat=WOOD).move(1.3, -0.08, 0.6 + k * 0.95)
        p.group(m).turn(-24 if s > 0 else 180 + 24, "Z")
        p.move(s * 3.2, -0.5, z + 2.5)
        c = smooth([(s * 2.55, z + 8.8), (s * 0.5, z + 8.8), (s * 0.9, z + 7.0), (s * 1.9, z + 5.0), (s * 1.6, z + 3.0), (s * 2.6, z + 2.7)][::-s], 1)
        p.sheet(c, YELLOW, t=0.0, mat=KNIT).move(0, -0.62, 0)
    p.halo(0, z + 5.4, 8.5, "#ffb84a", -1.2, 22, 0.5)
    for i, x in enumerate((-2.0, -1.1, 1.6)):                       # practice planes on the sill
        p.poly([(x + 0.7, -1.5, z + 2.45), (x - 0.5, -1.75, z + 2.2), (x - 0.4, -1.45, z + 2.62)], "#fffdf6", PAPER)
        p.poly([(x + 0.7, -1.5, z + 2.45), (x - 0.4, -1.45, z + 2.62), (x - 0.5, -1.2, z + 2.35)], "#cfdcf0", PAPER)
    ledge(p, w - 3.0, 8.2, z + 14, K, 1.2)
    z += 14
    # roof: telescope, water tank, sign
    flaps(p, w - 6, z + 4.0, K, d=7.5, l=4.2, front=False)
    boards(p, w - 6, 4.0, K, 1, z=z, patches=1)
    m = p.mark()
    p.tube(0.62, 4.2, CORAL, 12, mat=PLASTIC, r2=0.82).turn(58, "Y")
    p.tube(0.90, 0.6, BRASS, 12, mat=TIN).turn(58, "Y").move(3.5, 0, 2.2)
    p.group(m).move(-1.4, -0.4, z + 6.0)
    for a in (-1, 0, 1):
        p.stick((0, 0.4, z + 6.5), (a * 1.2, -0.4 - 0.4 * abs(a), z + 4.0), 0.10, "#e2b26e", 5, WOOD)
    antenna(p, 7.2, z + 4.0, 8, 2.0)
    return p


# --- the Stacker: sixty metres of cardboard box, very careful with parcels ------------------------------------------------
def bs_body():
    p = Piece(62)
    # crawler tracks
    for s in (-1, 1):
        x = s * 12
        o = rrect(16, 6.4, 3.1, x, 0)
        p.sheet(o, "#3c3a4a", t=8.0, mat=PLASTIC, bevel=0.35, side_mat=EDGE)
        p.sheet(offset(o, -0.9), shade(K, 0.8), t=0.5, bevel=0.15).move(0, -0.4, 0)
        for k in (-1, 0, 1):
            cap(p, x + k * 4.8, 3.2, 2.0, (CORAL, YELLOW, TEAL)[k + 1], -0.45)
    p.slab(38, 14, 2.4, K, layers=2).move(0, -0.8, 6.4)
    # hips and torso
    p.tube(6.4, 4.4, shade(K, 0.9), 26).move(0, 6.0, 8.8)
    for i in range(3):
        p.tube(6.7, 0.7, CORAL, 26, mat=PLASTIC, open_=True).move(0, 6.0, 9.4 + i * 1.3)
    p.group(p.mark())
    m = p.mark()
    boards(p, 27, 20, K, 1, patches=4, back=13)
    p.sheet(rect(27, 1.4, 0, 18.6), shade(K, 1.12), t=0.4, bevel=0.1).move(0, -0.4, 0)
    p.tape((-13.5, 10.0), (13.5, 10.0), 2.4, "#d9b382")
    # chest: gauge, buttons, slot
    p.sheet(rrect(11.4, 7.8, 1.0, -5.4, 1.3), NAVY, t=0.6, bevel=0.2, mat=PLASTIC).move(0, -0.6, 0)
    p.panel(9.6, 6.0, SCREEN, CYAN, -5.4, -0.66, 2.2, "unit")
    p.neon(rrect(10.4, 6.8, 0.7, -5.4, 1.8), CYAN, r=0.16, y=-0.8, closed=True)
    for i in range(3):
        cap(p, 4.6 + i * 3.4, 7.6, 1.15, (CORAL, YELLOW, TEAL)[i], -0.05)
    vent(p, 8.0, 2.0, 8.0, 3.4, y=-0.05, blades=6)
    p.printed("fragile", -6.2, 15.0, 3.6, -0.05, 5, K)
    p.printed("this_way_up", 7.4, 14.6, 5.4, -0.05, -4, K)
    for s in (-1, 1):
        p.bolt(s * 12.0, 18.6, 0.8, -0.4)
        p.bolt(s * 12.0, 1.4, 0.8, -0.05)
    p.group(m).move(0, -0.8, 13.2)
    # shoulders
    for s in (-1, 1):
        p.tube(3.6, 3.4, CORAL, 22, mat=PLASTIC, axis="X", lid=shade(CORAL, 1.1)).move(s * 13.6 - (3.4 if s < 0 else 0), 5.0, 28.6)
        p.sheet(circle(3.2, 26, s * 15.6, 28.6), CORAL, t=1.2, mat=PLASTIC, bevel=0.3).move(0, 0.2, 0)
        p.bolt(s * 15.6, 28.6, 1.3, 0.2, BRASS)
    # neck: a concertina
    p.strip([(-3.0 + (0.9 if i % 2 else 0), 33.2 + i * 0.62) for i in range(7)], 6, SAND, 0.4, y=2.0)
    p.box(5.6, 5.6, 4.0, shade(K, 0.55)).move(0, 5.2, 33.0)
    return p


def bs_head():
    """Pivot at the neck."""
    p = Piece(63)
    w, h = 21, 14
    boards(p, w, h, K, 1, patches=1, back=11)
    p.sheet(rect(w, 1.0, 0, h - 1.0), shade(K, 1.15), t=0.3, bevel=0.08).move(0, -0.3, 0)
    flaps(p, w, h, K, d=10.5, l=5.5, up=30, front=False)
    p.eye(-5.2, 8.0, 2.35, -0.05, iris="#22b24c")
    p.eye(4.4, 8.6, 3.70, -0.05, iris="#d8201f", scribble=True)
    p.mouth(-0.6, 2.7, 13.0, 3.4, -0.05, 8)
    for s in (-1, 1):
        p.bolt(s * 9.4, 1.4, 0.8)
        p.tube(1.5, 1.6, CORAL, 16, mat=PLASTIC, axis="X").move(s * 10.4 - (1.6 if s < 0 else 0), 4.0, 6.6)
    p.neon([(-9.6, 13.2), (9.6, 13.2)], PINK, r=0.22, y=-0.6)
    antenna(p, -6.6, h, 9.0, 5.0)
    p.bulb(6.8, h + 1.6, 1.0, "#ff6a2a", 4.0, 4)
    p.tube(1.2, 0.8, INK, 12, mat=PLASTIC).move(6.8, 4.0, h)
    return p


def _limb(p, L, w, color):
    """A lattice arm of lolly sticks from the origin to (L, 0)."""
    for s in (-1, 1):
        lolly(p, (0, s * w * 0.5), (L, s * w * 0.36), 1.0, color, 0.0 if s < 0 else 0.5, 0.5, bolt=False)
    n = max(3, int(L / 3.2))
    for i in range(n):
        a, b = L * i / n + 0.4, L * (i + 1) / n - 0.2
        k = 1 if i % 2 else -1
        lolly(p, (a, k * w * 0.46), (b, -k * w * 0.40), 0.55, shade(color, 0.9), 0.85, 0.3, bolt=False)
    p.sheet(circle(w * 0.62, 22), CORAL, t=1.4, mat=PLASTIC, bevel=0.25).move(0, -0.7, 0)
    p.bolt(0, 0, w * 0.26, -0.7, BRASS)
    p.sheet(circle(w * 0.46, 20, L, 0), TEAL, t=1.3, mat=PLASTIC, bevel=0.2).move(0, -0.6, 0)
    return p.bolt(L, 0, w * 0.2, -0.6, BRASS)


def bs_arm():
    """Upper arm: pivot at the shoulder, points right."""
    return _limb(Piece(64), 19, 4.6, "#e2b26e")


def bs_fore():
    """Forearm with a claw: pivot at the elbow, points right."""
    p = Piece(65)
    _limb(p, 17, 3.6, "#d8a35c")
    for s in (-1, 1):
        o = [(17, s * 0.4), (19.6, s * 3.4), (24.0, s * 3.6), (26.2, s * 1.9), (23.4, s * 2.4), (20.4, s * 2.0), (18.4, s * 0.3)]
        p.sheet(smooth(o[::s], 1), STEEL, t=1.2, mat=TIN, bevel=0.2).move(0, -0.3, 0)
    return p


def bs_load():
    """What it is carrying. Hangs from the origin."""
    p = Piece(66)
    p.chain((0, 1.0, -6.0), (0, 1.0, 0.5), 0.7)
    for s in (-1, 1):
        p.stick((0, 1.0, -5.8), (s * 5.6, 1.0, -9.8), 0.18, CREAM, 5, KNIT)
    m = p.mark()
    p.box(12, 9, 9, K, side=shade(K, 0.8)).move(0, 4.6, 0)
    p.sheet(rect(12, 9), K, t=0.6, bevel=0.14)
    p.decal(rect(1.9, 9), shade(K, 1.25), TAPE, y=-0.03)
    p.printed("par_avion", -0.2, 6.4, 2.0, -0.05, -3, K)
    p.printed("ship_label", 3.2, 3.0, 4.2, -0.05, 4, K)
    p.printed("smiley", -3.6, 2.6, 2.8, -0.05, 8, K)
    return p.group(m).move(0, 0, -19)


# --- the gate: a parcel as big as a cathedral, open on the left. You fly in, it closes, you are posted ---------------------
def bg_gate():
    """Origin: middle of the mouth at street level. The box runs from x = 0 to 74."""
    p = Piece(67)
    W, H, D = 74, 52, 30
    # inside: back wall, ceiling, far end, lit from within
    for i in range(3):
        c = shade(K, (0.95, 0.88, 1.0)[i])
        p.sheet(rect(W / 3 - 0.2, H, W / 3 * (i + 0.5), 0), c, t=0.8, bevel=0.2).move(0, 20, 0)
    patch(p, 14, 30, 5, K, 20)
    patch(p, 52, 16, 6, K, 20)
    p._quad((0, -3, H), (W, 0, 0), (0, 24, 0), shade(K, 0.7), CARD)          # ceiling, seen from below
    for f in {f for v in p.bm.verts for f in v.link_faces if abs(v.co.z - H) < 1e-4 and all(abs(q.co.z - H) < 1e-4 for q in f.verts)}:
        f.normal_flip()
    p.slab(W, 25, 2.6, K, layers=2).move(W / 2, -4, H)
    p.box(1.2, 24, H, shade(K, 0.85)).move(W - 0.6, 9, 0)
    p.slab(W, 3.0, 1.6, K, layers=1).move(W / 2, 17, 30)
    # neon ribs: an airstrip into the box
    for i, x in enumerate((6, 20, 34, 48, 62)):
        c = (CYAN, PINK, AMBER, PINK, CYAN)[i]
        p.neon([(x, 19.4, 1.0), (x, 19.4, H - 1.4), (x, 6.0, H - 1.4), (x, -2.0, H - 1.4)], c, r=0.32, glow=6)
        clips(p, [(x, 12), (x, 30), (x, 44)], y=19.7)
    p.neon_text("NEXT TOWN", 9.0, CYAN, 36, 18.6, 34.5, glow=6, r=0.34)
    p.sheet(shift(arrow(26, 9, 0, 0), 37, 24.5), CORAL, t=0.8, bevel=0.25).move(0, 18.8, 0)
    marquee(p, shift(offset(arrow(26, 9, 0, 0), -0.7), 37, 24.5), AMBER, 2.2, 0.42, 18.7, 4)
    p.printed("ship_label", 16, 13, 15, 19.9, -4, K)
    p.printed("fragile", 55, 9.5, 7, 19.9, 5, K)
    # flaps at the mouth
    m = p.mark()
    p.slab(24, 26, 1.8, K, layers=1, joints=False)
    p.group(m).move(-12, -4, 0).turn(38, "Y").move(0, 0, H + 1.0)
    m = p.mark()
    p.sheet(rect(20, H - 2, -10, 0), shade(K, 1.05), t=1.0, bevel=0.2)
    p.printed("this_way_up", -10, 26, 17, -0.05, 3, K)
    p.band(rect(18, H - 5, -10, 1.5), 0.35, WHITE, y=-0.05)
    p.group(m).turn(32, "Z").move(0, 21, 0)
    for z in (6, 14, 22, 30, 38, 46):
        p.bulb(0.2, z, 0.55, AMBER, -4.2 + 24, 5)
    return p


def bg_front():
    """The near edge of the gate: only its cut rim, so we look into the box."""
    p = Piece(68)
    W, H = 74, 52
    p.slab(W, 2.2, 2.6, K, layers=2).move(W / 2, -1.1, H)
    p.neon([(0.5, H - 0.6), (W - 0.5, H - 0.6)], PINK, r=0.26, y=-1.3)
    return p


# --- residents -----------------------------------------------------------------------------------------------------------
def bz_robot():
    """Traffic robot. Keeps something under its hat (the hat is its own piece)."""
    p = Piece(70)
    p.tube(0.95, 0.5, INK, 12, mat=PLASTIC)
    p.stick((0, 0, 0.4), (0, 0, 1.1), 0.28, STEEL, 8, TIN)
    p.box(1.7, 1.1, 1.25, K).move(0, 0.4, 1.0)
    p.sheet(rect(1.7, 1.25, 0, 1.0), K, t=0.14, bevel=0.05, side_mat=PAPER).move(0, -0.18, 0)
    p.sheet([(-0.85, 1.35), (0.85, 1.75), (0.85, 1.98), (-0.85, 1.58)], "#ffb02e", t=0.05, mat=STRIPE, bevel=0.0).move(0, -0.24, 0)
    m = p.mark()
    p.box(1.9, 1.3, 1.35, shade(K, 1.06)).move(0, 0.45, 0)
    p.sheet(rect(1.9, 1.35), shade(K, 1.06), t=0.14, bevel=0.05, side_mat=PAPER).move(0, -0.22, 0)
    p.eye(-0.44, 0.82, 0.30, -0.24, iris="#2c7be0")
    p.eye(0.42, 0.86, 0.38, -0.24, iris="#f3b21d")
    p.printed("mouth_zig", 0, 0.32, 0.32, -0.27, 0, K)
    p.group(m).move(0, 0, 2.3)
    p.sheet(rrect(1.5, 0.30, 0.14, 0.75, -0.15), "#e2b26e", t=0.12, mat=WOOD, bevel=0.03).turn(28, "Y").move(-2.05, -0.2, 2.42)
    p.sheet(circle(0.62, 20, -2.2, 2.75), REDN, t=0.12, mat=PLASTIC, bevel=0.03).move(0, -0.32, 0)
    p.text("STOP", 0.46, WHITE, 0.03, "BarlowCondensed-Bold", -2.2, -0.34, 2.60)
    return p


def bz_hat():
    """Its hat: a yoghurt pot."""
    p = Piece(71)
    p.tube(0.98, 0.12, CORAL, 18, mat=PLASTIC)
    p.tube(0.74, 0.85, CORAL, 18, r2=0.58, mat=PLASTIC).move(0, 0, 0.1)
    p.tube(0.755, 0.2, WHITE, 18, r2=0.74, mat=PLASTIC, open_=True).move(0, 0, 0.14)
    return p


def bz_arm():
    """The waving arm. Pivot at the shoulder."""
    p = Piece(72)
    p.sheet(rrect(1.7, 0.30, 0.14, 0.75, -0.15), "#e2b26e", t=0.12, mat=WOOD, bevel=0.03)
    p.sheet(smooth([(1.4, -0.35), (2.1, -0.38), (2.35, 0.0), (2.1, 0.42), (1.4, 0.35)], 1), WHITE, t=0.16, mat=KNIT, bevel=0.04).move(0, -0.06, 0)
    return p


def bz_ufo():
    """Two paper plates and a plastic cup."""
    p = Piece(73)
    n = 36
    prof = [(0.0, -0.95), (2.0, -0.80), (4.4, -0.15), (4.9, 0.0), (4.4, 0.20), (2.2, 0.85)]
    prev = None
    for r, z in prof:
        ring = [p.bm.verts.new((math.cos(math.tau * i / n) * max(r, 0.01) * (1 + (0.012 if i % 2 else 0)), math.sin(math.tau * i / n) * max(r, 0.01), z)) for i in range(n)]
        if prev:
            fs = [p.bm.faces.new((prev[i], prev[(i + 1) % n], ring[(i + 1) % n], ring[i])) for i in range(n)]
            p._paint(fs, "#eef1f6" if z > 0.05 else "#cfd6e4", PAPER)
        prev = ring
    p.ball(2.05, "#9fe6ff", 20, 8, GLASS, z1=0.5).move(0, 0, 0.75)
    p.eye(-0.55, 1.45, 0.42, -1.65, iris="#8bd43a")
    p.eye(0.55, 1.45, 0.42, -1.65, iris="#8bd43a")
    p.ball(0.95, "#8bd43a", 14, 9, KNIT).move(0, -0.6, 1.15)
    for i in range(9):
        a = math.pi + math.pi * (i + 0.5) / 9
        x, y = math.cos(a) * 4.0, math.sin(a) * 4.0
        bulb_phase(p, x, 0.02, 0.24, (LIME, "#ffffff")[i % 2], y - 0.6, 4.0, (i % 4) / 4)
    p.stick((0, 0, 2.7), (0, 0, 3.7), 0.05, STEEL, 5, TIN)
    p.bulb(0, 3.8, 0.18, REDN, 0, 6)
    return p


# --- machinery ------------------------------------------------------------------------------------------------------------------
def bv_belt():
    """24 m of conveyor on a gantry. Boxes ride along on z = 1.6."""
    p = Piece(74)
    L = 24
    p.box(L, 4.0, 0.5, "#4a4660", mat=PLASTIC).move(0, 2.2, 1.1)
    p.slab(L, 0.6, 1.5, K, layers=1).move(0, -0.2, 0.1)
    for i in range(12):
        cap(p, -11 + i * 2, 0.85, 0.46, (YELLOW, CORAL)[i % 2], -0.2)
    lolly(p, (-6, -26), (-6, 0.4), 1.2, y=1.6)
    lolly(p, (6, -26), (6, 0.4), 1.2, y=1.6)
    lolly(p, (-6, -24), (6, -13), 0.8, "#cf9c58", y=2.2, bolt=False)
    lolly(p, (6, -24), (-6, -13), 0.8, "#cf9c58", y=2.4, bolt=False)
    lolly(p, (-6, -13), (6, -2), 0.8, "#cf9c58", y=2.2, bolt=False)
    lolly(p, (6, -13), (-6, -2), 0.8, "#cf9c58", y=2.4, bolt=False)
    p.neon([(-L / 2 + 0.2, -0.35), (L / 2 - 0.2, -0.35)], AMBER, r=0.14, y=0.0)
    return p


def bv_crate_a():
    p = Piece(75)
    speck_box(p, 0, 0, 3.4, 3.0, K, label="barcode")
    return p


def bv_crate_b():
    p = Piece(76)
    speck_box(p, 0, 0, 2.6, 4.0, SAND, label="stamp_moon")
    return p.eye(-0.5, 0.9, 0.34, -0.02, iris="#2c7be0") and p.eye(0.45, 0.95, 0.42, -0.02, iris="#2c7be0")


def bv_crane():
    """Tower crane of rulers. Origin at its foot, 74 m tall."""
    p = Piece(77)
    H = 62
    for y in (0.0, 5.0):
        d = 1.0 if y == 0 else 0.72
        for s in (-1, 1):
            p.sheet(rect(1.5, H, s * 3.0, 0), shade("#f0c060", d), t=0.4, mat=WOOD, bevel=0.1, turned=True).move(0, y, 0)
        for i in range(8):
            z = i * H / 8
            lolly(p, (-3 * (1 if i % 2 else -1), z + 0.8), (3 * (1 if i % 2 else -1), z + H / 8 - 0.6), 0.8, shade("#e2b26e", d), y + 0.45, bolt=False)
        for i in range(31):
            if y == 0:
                p.decal(rect(0.55 if i % 5 else 0.95, 0.12, -3.3 if i % 5 else -3.1, 1 + i * 2), INK, PAPER, y=-0.03)
    p.slab(11, 8, 1.6, K).move(0, -0.8, H)
    m = p.mark()
    boards(p, 7, 6, CORAL, 1, patches=0, back=5)
    window(p, -0.4, 1.2, 4.2, 3.2, "#ffd37a", CREAM, n=1)
    p.group(m).move(0.4, -0.4, H + 1.6)
    p.sheet(rect(76, 2.0, 18, H + 8.4), "#f0c060", t=0.6, mat=WOOD, bevel=0.14).move(0, 1.0, 0)
    for i in range(75):
        p.decal(rect(0.12, 0.55 if i % 5 else 0.95, -19 + i, H + 8.5), INK, PAPER, y=0.97)
    lolly(p, (0, H + 7), (0, H + 20), 1.4, y=1.0)
    for x in (-18, 24, 50):
        p.stick((0, 1.2, H + 19.4), (x, 1.2, H + 10.3), 0.14, CREAM, 5, KNIT)
    p.box(7, 4, 5, NAVY).move(-16, 3.0, H + 4.0)
    p.neon([(-19.4, H + 8.1), (55.6, H + 8.1)], PINK, r=0.2, y=0.7)
    p.bulb(0, H + 21, 0.8, REDN, 1.0, 5)
    p.bulb(55.5, H + 11.2, 0.6, REDN, 1.0, 5)
    return p


def bv_hook():
    """The load of the crane, 24 m of string."""
    p = Piece(78)
    p.box(2.6, 2.2, 1.2, IRON, mat=TIN).move(0, 1.0, -1.2)
    p.stick((0, 1.0, -1.0), (0, 1.0, -22.0), 0.12, CREAM, 5, KNIT)
    p.sheet(circle(0.9, 16, 0, -22.4), STEEL, t=0.4, mat=TIN, holes=[circle(0.5, 12, 0, -22.4)]).move(0, 0.8, 0)
    for s in (-1, 1):
        p.stick((0, 1.0, -23.0), (s * 3.2, 1.0, -26.4), 0.10, CREAM, 5, KNIT)
    speck_box(p, 0, -32.0, 7.4, 5.8, shade(K, 1.05), y=-1.2, label="recycle")
    return p


NEON_POWER = 20.0
PROPS = [
    ("bh_home", bh_home, 0.9), ("bs_body", bs_body, 0.55), ("bs_head", bs_head, 0.75), ("bs_arm", bs_arm, 0.6), ("bs_fore", bs_fore, 0.6), ("bs_load", bs_load, 0.7),
    ("bg_gate", bg_gate, 0.42), ("bg_front", bg_front, 0.4), ("bz_robot", bz_robot, 1.5), ("bz_hat", bz_hat, 1.4), ("bz_arm", bz_arm, 1.3), ("bz_ufo", bz_ufo, 1.2),
    ("bv_belt", bv_belt, 0.7), ("bv_crate_a", bv_crate_a, 1.1), ("bv_crate_b", bv_crate_b, 1.1), ("bv_crane", bv_crane, 0.42), ("bv_hook", bv_hook, 0.6),
]
AIRBORNE = ("bs_head", "bs_arm", "bs_fore", "bs_load", "bz_hat", "bz_arm", "bz_ufo", "bv_belt", "bv_hook", "bg_front")
