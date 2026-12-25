"""World 4, the big pieces: a whale, a harbour master, seven gates, a lighthouse, the ferry that takes you on."""
from harbour import *
from harbour import _match

RED2 = "#c9543f"


def curved(p, name, x, R, h, on, cy=0.0, cz=0.0, up=0.0, rows=7, off=0.05, w=None):
    """A printed label wrapped round something lying along X: x = its middle, up = degrees above the waist."""
    before = p._begin()
    u0, v0, u1, v1, asp = DECALS[name]
    w = h * asp if w is None else w
    a = h / R
    a0 = math.radians(up)
    at = lambda t: (cy - math.cos(a0 + (t - 0.5) * a) * (R + off), cz + math.sin(a0 + (t - 0.5) * a) * (R + off))
    for i in range(rows):
        t0, t1 = i / rows, (i + 1) / rows
        (ya, za), (yb, zb) = at(t0), at(t1)
        p._quad((x - w / 2, ya, za), (w, 0, 0), (0, yb - ya, zb - za), on, PRINT, uv=((u0, v0 + (v1 - v0) * t0), (u1, v0 + (v1 - v0) * t0), (u1, v0 + (v1 - v0) * t1), (u0, v0 + (v1 - v0) * t1)))
    return p._end(before)


# --- the whale ---------------------------------------------------------------------------------------------------------------
# Blow-hole at x = 0, facing right, the middle of the bottle at z = 0. Tail and fin are their own pieces: joints at the origin.
WH, WH2 = "#4b93bf", "#3b7aa6"
WR = 3.75


def hc_whale():
    """Two thousand litres of fizzy drink, long gone. What is left breathes."""
    p = Piece(501)
    prof = [(-14.6, 1.30), (-13.4, 1.36), (-13.2, 1.62), (-12.9, 1.62), (-12.7, 1.38), (-11.8, 1.45), (-10.6, 1.95), (-9.2, 2.75), (-7.8, 3.35), (-6.4, 3.66)]
    for i in range(3):
        x = -5.9 + i * 0.95
        prof += [(x, WR), (x + 0.55, WR), (x + 0.68, WR * 0.955), (x + 0.82, WR * 0.955)]
    prof += [(-2.9, WR), (3.4, WR)]
    for i in range(3):
        x = 3.6 + i * 0.9
        prof += [(x, WR * 0.965), (x + 0.12, WR), (x + 0.6, WR)]
    prof += [(6.8, WR * 0.99), (7.9, WR * 0.94), (8.7, WR * 0.80), (9.1, WR * 0.55), (9.0, WR * 0.25), (8.8, 0.0)]
    n = 24

    def tone(i, j):
        a = 360.0 * (i + 0.5) / n                     # 0 below, 180 on top
        belly = min(a, 360 - a) < 62
        x = (prof[j][0] + prof[min(j + 1, len(prof) - 1)][0]) / 2
        if x < -12.8:
            return CORAL if x > -13.45 else "#6fb1d4"
        return ("#cfe2e6" if i % 2 else "#bcd5dc") if belly else (WH if (prof[j][1] >= WR * 0.985 or x < -6) else WH2)
    lathe(p, prof, n, WH, PLASTIC, axis="X", paint=tone)
    # the label
    lathe(p, [(-2.85, WR + 0.06), (2.3, WR + 0.06)], n, "#23a08e", PAPER, axis="X", a0=0, a1=360)
    for x in (-2.75, 2.2):
        lathe(p, [(x - 0.13, WR + 0.09), (x + 0.13, WR + 0.09)], n, "#e9e4d2", PAPER, axis="X")
    curved(p, "fizz", -0.3, WR + 0.06, 4.3, "#23a08e", up=16, w=4.6)
    # blow-hole: the ring of a cap, and a nostril
    lathe(p, [(0, 1.05), (0.5, 0.95), (0.55, 0.62), (0.2, 0.55)], 14, "#e9e4d2", PLASTIC, smooth_=False).move(0, 0, WR - 0.12)
    p.tube(0.6, 0.02, NIGHT, 12, mat=PLASTIC).move(0, 0, WR + 0.12)
    # face: a bottle top with an eye in it, a zip for a mouth
    m = p.mark()
    cap(p, 0, 0, 1.12, "#efe9da", 0)
    p.eye(0, 0, 0.70, -0.46, iris="#e8892b", n=18, rim="#27324a")
    p.poly([(-1.0, -0.50, 0.62), (0.75, -0.50, 0.98), (0.80, -0.50, 0.70), (-0.95, -0.50, 0.30)], WH2, PLASTIC)
    p.group(m).turn(-14, "X").move(5.6, -WR * 0.955, 0.95)
    q = [(3.7, -0.10), (4.6, -0.75), (5.6, -1.12), (6.7, -1.22), (7.7, -1.02), (8.5, -0.60)]
    surf = lambda x, z: -math.sqrt(max((WR * (1.0 if x < 6.8 else 0.985 - (x - 6.8) ** 2 * 0.055)) ** 2 - z * z, 0.1))
    pts = [(x, surf(x, z) - 0.05, z) for x, z in q]
    p.wire(pts, 0.17, "#27324a", PLASTIC, k=5)
    for i in range(22):
        t = i / 21 * (len(q) - 1)
        k = min(int(t), len(q) - 2)
        a, b = Vector(pts[k]), Vector(pts[k + 1])
        c = a.lerp(b, t - k)
        p.box(0.17, 0.22, 0.30, "#d6dfe2", mat=TIN).move(c.x, c.y - 0.12, c.z - 0.04 + (0.10 if i % 2 else -0.24))
    p.sheet(rrect(0.42, 0.95, 0.2, 0, -0.95), BRASS, t=0.10, mat=TIN, holes=[circle(0.10, 8, 0, -0.72)]).move(pts[0][0], pts[0][1] - 0.22, pts[0][2] + 0.1)
    # barnacles are buttons
    for x, a, r, c in ((7.6, 66, 0.42, "#e9e4d2"), (6.9, 82, 0.30, "#d99a5e"), (7.2, 48, 0.26, CORAL), (2.9, 74, 0.36, "#e9e4d2"), (-7.2, 60, 0.44, "#d99a5e"), (-7.9, 38, 0.30, "#e9e4d2"), (-6.6, 42, 0.24, "#8a72e0")):
        rr = WR if x > -6 else 3.45
        m = p.mark()
        p.disc(r, 0.12, c, 12, PLASTIC, hole=0)
        for hx, hz in ((-0.28, 0.28), (0.28, 0.28), (-0.28, -0.28), (0.28, -0.28)):
            p.sheet(circle(r * 0.13, 6, hx * r, hz * r), NIGHT, t=0, mat=PLASTIC).move(0, -0.02, 0)
        p.group(m).turn(-a, "X").move(x, -math.cos(math.radians(a)) * (rr + 0.10), math.sin(math.radians(a)) * (rr + 0.10))
    p.tape((-9.6, 1.0), (-7.2, 1.5), 0.8, "#d8c79a", y=-3.18)
    # lights along the waist, the way deep things have them
    for i in range(9):
        x = -10.4 + i * 0.95 if i < 5 else 2.9 + (i - 5) * 0.55 - 0.2
        r = 2.1 + (x + 10.4) * 0.52 if x < -7.4 else WR
        r = min(r, WR)
        p.ball(0.15, AQUA, 7, 4, NEON).move(x, -r * 0.955 - 0.03, 0.30 * r - (0.0 if i < 5 else 1.35))
    return p


def hc_whale_fin():
    """Pectoral fin, corrugated. Joint at the origin, points down and back."""
    p = Piece(502)
    o = smooth([(0.9, 0.7), (-1.0, 0.8), (-3.6, -1.4), (-5.6, -4.6), (-4.3, -4.7), (-1.4, -2.9), (0.8, -1.0)], 1)
    p.sheet(o, "#33747f", t=0.55, layers=1, bevel=0.10).move(0, -0.3, 0)
    p.stitch(offset(o, -0.42), -0.34, "#e9e4d2", 0.45, 0.35, 0.09)
    p.bolt(0, 0, 0.34, -0.3, BRASS)
    return p


def hc_whale_fluke():
    """The tail, turned so that you see it. Joint at the origin: the bottle's neck."""
    p = Piece(503)
    lathe(p, [(0, 1.60), (1.2, 1.66), (1.3, 1.45), (1.35, 0.0)], 20, CORAL, PLASTIC, axis="X", paint=lambda i, j: shade(CORAL, 0.85) if i % 2 else CORAL, smooth_=False).turn(180, "Z")
    stock = [(-0.6, -0.85), (-0.6, 0.85), (-2.6, 1.15), (-3.9, 2.2), (-3.0, 0.4)]
    p.sheet(stock, "#33747f", t=0.7, layers=1, bevel=0.10).move(0, -0.35, 0)
    half = [(0.0, 0.0), (0.7, 1.9), (2.3, 3.1), (4.9, 3.4), (4.0, 2.5), (3.2, 1.0), (1.6, 0.05)]
    m = p.mark()
    for s in (-1, 1):
        o = smooth([(s * q[0], q[1]) for q in half][::s], 1)
        p.sheet(o, "#3f8a93" if s > 0 else "#37808c", t=0.55, layers=1, bevel=0.10).move(0, -0.15 * s, 0)
        p.stitch(offset(o, -0.4), -0.15 * s - 0.04, "#e9e4d2", 0.45, 0.35, 0.09)
    p.bolt(0, 0.75, 0.34, -0.2, BRASS)
    p.group(m).turn(-38, "Y").move(-3.5, -0.55, 1.2)
    return p


# --- seven gates ------------------------------------------------------------------------------------------------------------
def _torii(lit, seed):
    """A gate of two floats and two beams, square to the audience; the game turns it. Opening 7.4 m wide and high."""
    p = Piece(seed)
    red, red2 = "#d9523c", "#b8412f"

    def tube_(pts, c, r=0.11, y=0.0, glow=5.0):
        if lit:
            p.neon(pts, c, r=r, y=y, glow=glow)
        else:
            p.wire([(q[0], y, q[1]) if len(q) == 2 else q for q in pts], r, "#6f8c96", PLASTIC, k=5)
    for s in (-1, 1):
        x = s * 4.15
        lathe(p, [(-3.0, 0.44), (9.0, 0.34)], 10, red, WOOD).move(x, 0, 0)
        lathe(p, [(-1.6, 0.80), (-1.2, 1.12), (0.35, 1.16), (0.75, 0.95), (0.78, 0.45)], 12, CORKY, CORK).move(x, 0, 0)
        lathe(p, [(-0.55, 1.17), (-0.2, 1.20), (0.05, 1.18)], 12, "#e9e4d2", PLASTIC).move(x, 0, 0)
        lathe(p, [(1.9, 0.46), (2.0, 0.52), (2.5, 0.52), (2.6, 0.46)], 10, NIGHT, PLASTIC).move(x, 0, 0)
        for k in range(3):
            p.wire([(x + math.cos(math.tau * j / 9) * 0.46, math.sin(math.tau * j / 9) * 0.46, 6.2 + k * 0.20) for j in range(9)], 0.10, CREAM, PAPER, True, 4)
        tube_([(x + s * 0.02, 2.8), (x + s * 0.02, 5.9)], AQUA, y=-0.52)
        p.bolt(x, 7.95, 0.24, -0.62, BRASS)
    # the lower beam: a lolly stick. The upper one: a bent board with a lid
    p.sheet(rrect(10.6, 0.72, 0.34, 0, 7.6), red2, t=0.55, mat=WOOD, bevel=0.10).move(0, -0.36, 0)
    top, bot = [], []
    for i in range(13):
        u = i / 12 * 2 - 1
        top.append((u * 6.6, 9.75 + 0.95 * abs(u) ** 2.4))
        bot.append((u * 6.1, 8.95 + 0.80 * abs(u) ** 2.4))
    p.sheet(bot + top[::-1], red, t=0.9, layers=1, bevel=0.10).move(0, -0.45, 0)
    p.strip([(q[0] * 1.02, q[1] + 0.02) for q in top], 1.5, NIGHT, 0.24, CARD, y=-0.75)
    tube_([(q[0] * 0.97, q[1] - 0.20) for q in bot], CORAL, 0.12, -0.55)
    p.sheet(rrect(1.0, 1.0, 0.12, 0, 8.05), NIGHT, t=0.2, mat=PLASTIC, bevel=0.05).move(0, -0.62, 0)
    p.printed("anchor", 0, 8.55, 0.78, -0.66, 0, NIGHT)
    rope(p, (-4.0, -0.55, 7.5), (4.0, -0.55, 7.5), 0.62, 0.13, CREAM, 10)
    for i, x in enumerate((-2.6, -0.9, 0.9, 2.6)):                       # paper streamers
        z = 7.5 - 0.62 * 4 * ((x + 4) / 8) * (1 - (x + 4) / 8)
        o = [(0, 0), (0.42, 0), (0.42, -0.34), (0.62, -0.34), (0.62, -0.74), (0.2, -0.74), (0.2, -0.36), (0.0, -0.36)]
        p.sheet([(x - 0.25 + q[0], z + q[1]) for q in o][::-1], "#f3f1e6", t=0, mat=PAPER).move(0, -0.62, 0)
    # seven sockets: the game puts the lamps in
    for i in range(7):
        p.tube(0.17, 0.16, STEEL, 8, mat=TIN).move((i - 3) * 1.05, -0.1, 9.98 + 0.95 * abs((i - 3) * 1.05 / 6.6) ** 2.4)
    return p


def hc_torii():
    return _torii(False, 511)


def hc_torii_lit():
    return _torii(True, 511)


def hc_lamp():
    """One of the lamps that count the gates."""
    p = Piece(512)
    return p.ball(0.30, SNOW, 9, 6, NEON, squash=1.15).move(0, 0, 0.32)


def hc_lamp_off():
    p = Piece(512)
    return p.ball(0.30, "#7f98a0", 9, 6, PLASTIC, squash=1.15).move(0, 0, 0.32)


# --- the lighthouse ------------------------------------------------------------------------------------------------------------
def hc_light():
    """Six paper cups on a sponge. The lamp room is at 38 m; the beam belongs to the game."""
    p = Piece(521)
    r = random.Random(5)
    Y = "#c9a763"
    for i, (x, y, z, a, b) in enumerate(((0.0, 1.0, -4.0, 10.5, 9.4), (-1.6, -1.6, -4.0, 7.6, 7.6), (4.4, -1.4, -4.0, 6.0, 6.4), (-6.6, 0.6, -4.0, 4.6, 6.0))):
        o = []
        for k in range(17):
            t = math.pi * k / 16
            o.append((x + math.cos(t) * a * r.uniform(0.94, 1.05), z + (math.sin(t) ** 0.55) * (b + 4.0) * r.uniform(0.95, 1.04)))
        p.sheet(o, shade(Y, (0.72, 1.0, 0.92, 0.85)[i]), t=6.0 - i * 0.6, mat=CORK, bevel=0.55, side_mat=CORK, edge_col=shade(Y, 0.8)).move(0, y, 0)
        for _ in range((0, 13, 9, 6)[i]):
            hx, hz, s = x + r.uniform(-a * 0.75, a * 0.75), r.uniform(-1.5, b - 1.6), r.uniform(0.28, 0.85)
            if (hx - x) ** 2 / (a * 0.85) ** 2 + (hz - z) ** 2 / ((b + 4) * 0.86) ** 2 < 1:
                p.sheet([(hx + math.cos(math.tau * q / 9) * s * r.uniform(0.8, 1.15), hz + math.sin(math.tau * q / 9) * s * 0.8 * r.uniform(0.75, 1.1)) for q in range(9)], shade(Y, 0.30), t=0, mat=CORK).move(0, y - 0.03, 0)
    for x, z, s in ((-5.2, 0.7, 1.7), (3.2, 0.4, 1.4), (7.4, 1.4, 1.2)):
        for k in range(5):
            l = s * (1.6 + 0.4 * math.sin(k * 2.1))
            p.sheet([(0, 0), (0.24, l * 0.4), (0.0, l), (-0.24, l * 0.4)], ("#2f8f6d", "#37a58a")[k % 2], t=0.0, mat=KNIT).turn(-40 + 20 * k, "Y").move(x, -2.3 - 0.04 * k, z)
    # steps up to the door
    for i in range(6):
        p.box(2.6, 1.1, 1.0, DRIFT, mat=WOOD).move(4.4 - i * 0.78, -1.9 + i * 0.10, 0.4 + i * 0.86)
    y = 4.0
    z = 5.2
    R = 5.0
    cups = (("#ece7d8", CORAL), (CORAL, "#ece7d8"), ("#ece7d8", "#2aa7a4"), (CORAL, "#ece7d8"), ("#ece7d8", CORAL), (CORAL, "#ece7d8"))
    for i, (a, b) in enumerate(cups):
        h = 5.5 - i * 0.12
        r0, r1 = R - i * 0.42, R - i * 0.42 - 0.72
        lathe(p, [(0.0, r0 + 0.05), (0.18, r0 + 0.22), (0.42, r0 + 0.18), (0.50, r0 - 0.05)], 22, shade(a, 1.06), PAPER).move(0, y, z)
        lathe(p, [(0.50, r0 - 0.06), (h * 0.36, r0 - 0.28), (h * 0.66, r0 - 0.50), (h, r1)], 22, a, PAPER,
              paint=(lambda i_, j, a=a, b=b: b if j == 1 else a) if i != 2 else (lambda i_, j, a=a, b=b: b if (i_ + j) % 2 else a)).move(0, y, z)
        p.tube(r1, 0.02, shade(a, 0.7), 22, mat=PAPER).move(0, y, z + h - 0.02)
        for k, ang in enumerate((-24, 26) if i % 2 else (4,)):
            q = math.radians(ang)
            rr = r0 - 0.42
            m = p.mark()
            port(p, 0, 0, 0.62, (HOME, "#8fe7ff")[(i + k) % 3 == 1], STEEL, bolts=0)
            p.group(m).turn(ang, "Z").move(math.sin(q) * (rr + 0.06), y - math.cos(q) * (rr + 0.06), z + h * 0.52)
        z += h
    # door at the bottom
    m = p.mark()
    p.sheet([(-1.0, 0), (1.0, 0), (1.0, 2.4)] + [(math.cos(math.radians(a)), 2.4 + math.sin(math.radians(a))) for a in (30, 60, 90, 120, 150)] + [(-1.0, 2.4)], NIGHT, t=0.35, mat=WOOD, bevel=0.08, turned=True)
    p.group(m).move(0.0, y - R - 0.32, 5.7)
    p.bulb(0.0, 9.6, 0.26, HOME, y - R - 0.5, 7)
    # gallery: a jar lid; lamp room: the jar
    lathe(p, [(0, 3.4), (0.35, 3.75), (1.0, 3.75), (1.15, 3.3), (1.15, 0.0)], 22, "#33747f", TIN, smooth_=False).move(0, y, z)
    for i in range(12):
        a = math.radians(180 + 180 * (i + 0.5) / 12)
        p.stick((math.cos(a) * 3.6, y + math.sin(a) * 3.6, z + 1.1), (math.cos(a) * 3.6, y + math.sin(a) * 3.6, z + 2.2), 0.07, FROST, 4, PLASTIC)
    p.wire([(math.cos(math.radians(a)) * 3.6, y + math.sin(math.radians(a)) * 3.6, z + 2.2) for a in range(180, 361, 18)], 0.09, FROST, PLASTIC, k=5)
    p.neon([(math.cos(math.radians(a)) * 3.95, y + math.sin(math.radians(a)) * 3.95, z + 0.65) for a in range(180, 361, 15)], AQUA, r=0.13, glow=5.5)
    p.ball(1.15, "#fff3cf", 14, 9, NEON, squash=1.25).move(0, y, z + 2.9)
    p.halo(0, z + 2.9, 7.5, "#ffe9b0", y - 2.6, 22, 0.55)
    for a in (200, 235, 270, 305, 340):
        q = (math.cos(math.radians(a)) * 2.3, y + math.sin(math.radians(a)) * 2.3)
        p.stick((q[0], q[1], z + 1.1), (q[0], q[1], z + 4.7), 0.10, NIGHT, 4, TIN)
    lathe(p, [(0, 2.95), (0.12, 3.05), (0.3, 2.95), (1.6, 1.55), (2.5, 0.35), (2.55, 0.0)], 20, CORAL, PAPER, paint=lambda i, j: CORAL if (i // 2) % 2 else "#f0e4d2", smooth_=False).move(0, y, z + 4.7)
    p.ball(0.42, BRASS, 9, 6, TIN).move(0, y, z + 7.5)
    return p


# --- the way on --------------------------------------------------------------------------------------------------------------------
GW, GH = 70.0, 41.0


def hc_gate():
    """The Tide Gate: a ferry folded from one enormous milk carton, bow open, sea inside. Its near side is left out for you."""
    p = Piece(531)
    H, D = GH, 15.0
    INN, INN2 = "#2f6d79", "#275f6d"
    # far wall: boards between the ribs
    n = 7
    for i in range(n):
        w = GW / n
        p.sheet(rect(w - 0.14, H + 6, w * (i + 0.5), -6), (INN, INN2)[i % 2], t=0.7).move(0, D, 0)
    p._quad((0, D + 0.9, -6), (GW, 0, 0), (0, 0, H + 6), DEEP, CARD)
    for i in range(3):
        patch(p, (17, 33, 58)[i], (30, 5.5, 27)[i], 3.4, INN, D)
    # upper deck, seen from below, and its cut edge
    f = p._quad((0, -2.6, H), (GW, 0, 0), (0, D + 4, 0), shade(INN2, 0.62), CARD)
    f.normal_flip()
    p.slab(GW, D + 4, 2.4, "#d9d5c2", layers=2, top="#9db0a6").move(GW / 2, -2.6, H)
    # the ribs of the ship: driftwood frames with a line of light in each
    cols = (AQUA, SNOW, LILAC, AQUA, SNOW, LILAC, CORAL)
    for i in range(n):
        x = GW / n * i + 4.2
        q = [(D - 0.5, -3.0), (D - 0.5, 20.0)] + [(D - 0.5 - 13.6 * (1 - math.cos(math.radians(a))), 20.0 + (H - 21.0) * math.sin(math.radians(a))) for a in range(12, 91, 13)]
        for k, ((y0, z0), (y1, z1)) in enumerate(zip(q, q[1:])):
            d = Vector((0, y1 - y0, z1 - z0))
            nr = Vector((0, -d.z, d.y)).normalized() * 0.9
            a, b = Vector((0, y0, z0)), Vector((0, y1, z1))
            for sx in (-0.8, 0.8):
                vs = [Vector((x + sx, *q_)) for q_ in ((a.y, a.z), (b.y, b.z), ((b + nr).y, (b + nr).z), ((a + nr).y, (a + nr).z))]
                fc = p.bm.faces.new([p.bm.verts.new(v) for v in vs])
                fc.normal_update()
                if fc.normal.x * sx < 0:
                    fc.normal_flip()
                p._paint((fc,), shade(DRIFT, 0.8), WOOD)
            o = a + nr
            fc = p._quad((x - 0.8, o.y, o.z), (1.6, 0, 0), d, shade(DRIFT, 0.96), WOOD)
        nq = [(x, y - 1.15 if z < 20.5 else y - 0.7, z - (0.0 if z < 20.5 else 1.0)) for y, z in q[1:]]
        gl = 2.2 if cols[i] == SNOW else 4.6
        if 12 < x < 60:                                        # it steps aside for the sign
            p.neon([(x, D - 1.7, 1.2), nq[0], (x, nq[0][1] - 0.14, 23.0)], cols[i], r=0.25, glow=gl)
            p.neon([v for v in nq if v[2] > 33.0], cols[i], r=0.25, glow=gl)
        else:
            p.neon([(x, D - 1.7, 1.2)] + nq, cols[i], r=0.25, glow=gl)
    # a gallery along the wall: crates, matchboxes, somebody's bicycle lamp
    p.slab(GW - 6, 3.6, 1.0, DRIFT2, layers=1).move(GW / 2 + 2, D - 4.2, 8.6)
    rail(p, 6.5, GW - 2.5, 9.6, D - 4.0, 1.5, 3.4, FROST)
    for x in range(12, 68, 10):
        lolly(p, (x, -3), (x, 8.6), 1.0, shade(DRIFT, 0.85), y=D - 2.8, bolt=False)
    for x, z, w, h, c, lab in ((13.0, 9.6, 5.6, 3.6, "#c9543f", "matchbox"), (25.2, 9.6, 5.2, 3.2, "#2d5f8a", None), (26.0, 12.8, 4.4, 2.8, MIST, "recycle"), (45.0, 9.6, 6.2, 3.8, "#e6b85a", None), (62.4, 9.6, 5.4, 3.4, "#7a5ac4", None)):
        m = p.mark()
        p.box(w - 0.1, 2.0, h, shade(c, 0.8), side=shade(c, 0.85)).move(0, 1.2, 0)
        p.sheet(rect(w, h), c, t=0.25, bevel=0.09, side_mat=PAPER)
        p.decal(rect(w - 0.5, h * 0.2, 0, 0.2), "#4a2f2b", CORK, y=-0.03)
        if lab:
            p.printed(lab, 0, h * 0.60, h * 0.62, -0.04, 0, c)
        p.group(m).move(x, D - 3.2, z)
    lamps(p, (6.0, D - 3.6, 19.0), (36.0, D - 3.6, 18.6), 2.6, (HOME, CORAL, HOME), 13, 0.26)
    lamps(p, (36.0, D - 3.6, 18.6), (66.0, D - 3.6, 19.0), 2.6, (HOME, AQUA, HOME), 13, 0.26)
    # what it says on the wall
    bent(p, "ALL ABOARD", 5.8, SNOW, 37.0, D - 5.0, 25.4, r=0.31, glow=3.4, gap=0.22)
    for z in (26.6, 30.2):
        p.box(48.0, 0.3, 0.42, shade(DRIFT2, 0.6), mat=WOOD, bottom=True).move(37.0, D - 4.35, z)
    for x in (15.0, 29.0, 45.0, 59.0):
        p.stick((x, D - 4.3, 26.0), (x, D - 4.3, H), 0.12, STEEL, 5, TIN)
    p.sheet(shift(arrow(18, 5.6, 0, 0), 54.0, 19.6), CORAL, t=0.7, bevel=0.2).move(0, D - 2.7, 0)
    marquee(p, shift(offset(arrow(18, 5.6, 0, 0), -0.5), 54.0, 19.6), "#fff0d0", 1.7, 0.28, D - 2.9, 1.5)
    p.printed("poster_ferry", 19.2, 17.4, 11.0, D - 0.08, -3, INN)
    p.printed("tides", 29.2, 16.6, 8.0, D - 0.08, 3, INN)
    p.printed("lost_cat", 39.4, 17.4, 5.2, D - 0.08, -4, INN2)
    for x in (9.2, 49.2):
        port(p, x, 22.6 if x < 20 else 14.9, 1.9, "#8fe7ff" if x < 20 else HOME, STEEL, y=D - 0.05)
    # far end: a bulkhead with a door full of light
    p._quad((GW - 0.4, D + 1, -6), (0, -(D + 3.6), 0), (0, 0, H + 6), shade(INN, 0.8), CARD)
    for i, (k, c) in enumerate(((1.0, "#d9713f"), (0.80, "#ffab62"), (0.58, "#ffe3b0"))):
        w, h = 7.4 * k, 14.0 + 4.6 * k
        x0 = GW - 0.5
        p.sheet([(x0 - w, -5), (x0, -5), (x0, h)] + [(x0 - w * math.sin(math.radians(a)), h - w * 0.8 * (1 - math.cos(math.radians(a)))) for a in (18, 36, 54, 72, 90)], c, t=0, mat=PULSE).move(0, D - 0.30 - 0.12 * i, 0)
    p.neon([(GW - 8.2, 0.5), (GW - 8.2, 12.6)] + [(GW - 0.5 - 7.7 * math.sin(math.radians(a)), 19.0 - 6.4 * (1 - math.cos(math.radians(a)))) for a in (75, 60, 45, 30, 15, 2)], HOME, r=0.2, y=D - 0.9, glow=6)
    # --- outside: the hull goes up and over at the bow
    C = "#e2dfcf"
    p.sheet([(-1.0, H + 2.4), (GW + 1.0, H + 2.4), (GW + 1.0, H + 5.2), (4.0, H + 5.2), (-4.6, H + 6.6)], "#2c78b0", t=D + 4.4, layers=1, bevel=0.2, side_mat=CARD, edge_col="#2a6a9c").move(0, -2.4, 0)
    p.band([(-3.4, H + 5.3), (4.4, H + 4.2), (GW + 0.6, H + 4.2)], 0.35, "#e9e4d2", y=-2.45, closed=False)
    p.printed("ship_name", 17.5, H + 3.75, 2.2, -2.47, 0, "#2c78b0")
    # visor: the front of the ship, swung up on its hinge and held by two chains
    m = p.mark()
    o = [(0.6, 1.2)] + smooth([(0.0, 1.2), (-9.0, 1.9), (-20.0, 4.4), (-18.6, 0.6), (-14.6, -9.0), (-9.4, -21.0), (0.6, -21.0)], 1)[1:-1] + [(0.6, -21.0)]
    p.sheet(o, C, t=D + 2.0, layers=16, bevel=0.25, side_mat=CARD, edge_col=shade(C, 0.82))
    p.decal([(0.4, -20.8), (0.4, -11.4), (-13.4, -11.4), (-9.3, -20.8)], RED2, CARD, y=-0.04)
    p.decal([(0.4, -11.4), (0.4, -10.5), (-13.8, -10.5), (-13.4, -11.4)], "#2c78b0", PAPER, y=-0.05)
    p.printed("anchor", -9.2, -4.6, 5.4, -0.07, 0, C)
    for i in range(3):
        port(p, -4.4, -3.2 - i * 2.9, 0.85, (HOME, "#8fe7ff", HOME)[i], STEEL, y=-0.02, bolts=0)
    p.neon([(-18.2, -0.6), (-14.2, -10.2), (-9.4, -21.4)], CORAL, r=0.20, y=-0.3, glow=5.5)
    p.group(m).turn(63, "Y").move(0.4, -1.6, H + 3.4)
    p.bolt(0.4, H + 3.6, 1.0, -2.7, BRASS)
    for yy in (0.0, 10.0):
        links(p, (-13.6, yy, H + 9.6), (4.6, yy + 0.2, H + 15.6), 0.42)
    # the ramp: planks, cork, and arrows for those who are new to this
    m = p.mark()
    p.slab(17.0, D + 1.0, 0.9, DRIFT2, layers=1, top=shade(DRIFT, 0.9)).move(-8.5, -1.6, 0)
    for i in range(3):
        x = -13.6 + i * 4.6
        p.poly([(x, 0.4, 0.94), (x + 1.4, 0.4, 0.94), (x + 3.0, 5.6, 0.94), (x + 1.4, 10.8, 0.94), (x, 10.8, 0.94), (x + 1.6, 5.6, 0.94)], CORAL, PAPER)
    p.neon([(-16.8, 0.55), (-0.2, 0.55)], CORAL, r=0.15, y=-1.75, glow=6)
    p.group(m).turn(-5, "Y").move(0.6, 0, 0.2)
    # stem: where the cut runs down to the water, with lights to steer by
    p.sheet([(-1.6, -5), (0.8, -5), (0.8, H), (-1.0, H)], C, t=2.6, layers=2, bevel=0.2).move(0, D - 1.6, 0)
    for i in range(6):
        p.bulb(-0.3, 5.0 + i * 6.4, 0.42, (CORAL, SNOW)[i % 2], D - 2.0, 4)
    # superstructure
    z0 = H + 5.2
    for i, (x0, x1, h) in enumerate(((9.0, 52.0, 5.2), (13.0, 40.0, 4.6))):
        planking(p, x1 - x0, h, 3, C, (x0 + x1) / 2, z0, 1.4 + i)
        p.box(x1 - x0 - 0.3, 8.0, h, shade(C, 0.6), side=shade(C, 0.85)).move((x0 + x1) / 2, 6.2 + i, z0)
        k = int((x1 - x0) / 4.4)
        for j in range(k):
            port(p, x0 + 2.4 + j * (x1 - x0 - 4.4) / max(k - 1, 1), z0 + h * 0.52, 0.95, (HOME, HOME, "#8fe7ff", HOME, "#ffb27a")[(j * 3 + i) % 5], STEEL, y=1.36 + i, bolts=0)
        z0 += h
        p.slab(x1 - x0 + 2.0, 9.6, 0.7, DRIFT2, layers=1).move((x0 + x1) / 2, 0.4 + i, z0)
        z0 += 0.7
        rail(p, x0, x1, z0, 0.7 + i, 1.3, 3.0, FROST)
    p.neon([(9.0, H + 5.9), (52.0, H + 5.9)], AQUA, r=0.18, y=1.0, glow=6)
    p.box(9.0, 5.0, 4.4, C).move(18.5, 6.0, z0)
    p.panel(8.0, 2.0, WINDOW, HOME, 18.5, 3.45, z0 + 1.5, ((33, 0), (37, 0), (37, 1), (33, 1)))
    # funnels: what is left when the kitchen roll is finished
    for x, l in ((29.0, 9.0), (36.4, 7.6)):
        m = p.mark()
        lathe(p, [(0, 2.35), (l * 0.42, 2.32), (l * 0.42, 2.34), (l * 0.72, 2.30), (l * 0.72, 2.28), (l, 2.26), (l, 1.9), (l - 1.2, 1.9)], 18, "#c9a877", CARD, paint=lambda i, j: {2: CORAL, 3: CORAL, 4: NIGHT, 5: NIGHT, 6: "#5d4a3a", 7: "#3b2f2a"}.get(j, "#c9a877"))
        p.group(m).turn(-9, "Y").move(x, 5.4, z0 - 0.1)
        p.neon([(x - 2.0 + 0.55, z0 + l * 0.42), (x + 2.0 + 0.35, z0 + l * 0.42 + 0.6)], SNOW, r=0.12, y=2.95, glow=5)
    p.stick((8.0, 4.0, H + 5.0), (5.0, 4.0, H + 16.4), 0.32, DRIFT, 7, WOOD)
    p.bulb(5.0, H + 17.0, 0.7, CORAL, 4.0, 6)
    return p


def hc_gate_front():
    """The near edge: the rim of the deck, hanging a little lower where the cut was careless."""
    p = Piece(532)
    p.slab(GW + 0.6, 1.9, 2.4, "#d9d5c2", layers=2).move(GW / 2, -4.4, GH)
    p.neon([(0.4, GH - 0.5), (GW - 0.4, GH - 0.5)], AQUA, r=0.26, y=-4.0, glow=6)
    for x in (GW * 0.25, GW * 0.5, GW * 0.75):
        tyre(p, x, GH - 0.6, 1.9, -5.0, chain=1.4)
    return p


# --- the harbour master ----------------------------------------------------------------------------------------------------------------
def hc_crab():
    """A hermit crab in a washing-up bottle. Fifty metres of patience. Feet at z = 0, middle at x = 0."""
    p = Piece(541)
    SH, SH2 = "#a3c3cb", "#86aab6"
    C, C2 = "#e0604a", "#b9452f"
    # the house: a bottle, lid up, a little tilted
    m = p.mark()
    o = smooth([(-11.0, 1.2), (-9.8, 0.0), (9.8, 0.0), (11.0, 1.2), (11.4, 12.0), (10.6, 21.0), (8.4, 26.4), (4.6, 29.4), (4.2, 31.0), (-4.2, 31.0), (-4.6, 29.4), (-8.4, 26.4), (-10.6, 21.0), (-11.4, 12.0)], 1)
    grip = smooth([(4.6, 16.0), (8.0, 15.4), (8.8, 19.8), (7.2, 24.6), (4.9, 25.2), (4.0, 20.6)], 1)
    p.sheet(o, SH, t=10.5, mat=PLASTIC, bevel=1.35, holes=[grip], edge_col=SH2)
    p.sheet(offset(o, -0.6), shade("#2c78b0", 0.5), t=0, mat=PLASTIC, holes=[offset(grip, 0.5)]).move(0, 10.6, 0)
    lathe(p, [(0, 4.4), (0.8, 4.6), (4.2, 4.2), (4.4, 2.7), (5.6, 2.4), (8.4, 1.2), (8.7, 0.9), (8.7, 0.0)], 22, "#2c78b0", PLASTIC, smooth_=False, paint=lambda i, j: shade("#2c78b0", 0.82) if (i % 2 and j < 2) else "#2c78b0").move(0, 5.2, 30.8)
    lab = rrect(13.4, 10.0, 1.5, -1.5, 15.8)
    p.sheet(lab, "#2c78b0", t=0.3, mat=PAPER, bevel=0.1).move(0, -0.3, 0)
    p.band(offset(lab, -0.7), 0.28, "#e9e4d2", y=-0.34)
    p.printed("anchor", -4.4, 20.8, 6.0, -0.36, 0, "#2c78b0")
    for k, (x, z) in enumerate(((0.5, 22.4), (3.2, 22.4), (0.5, 18.9), (3.2, 18.9))):
        port(p, x, z, 0.95, (HOME, "#8fe7ff", HOME, "#ffb27a")[k], STEEL, y=-0.34, bolts=0)
    p.neon(offset(lab, 0.45), AQUA, r=0.20, y=-0.6, closed=True, glow=5.5)
    p.neon([(4.2, 15.2), (8.7, 14.6), (9.7, 19.8), (7.9, 25.4)], LILAC, r=0.16, y=0.9, glow=5)
    p.box(4.0, 2.2, 0.4, DRIFT, mat=WOOD, bottom=True).move(6.3, 0.6, 15.7)                                   # somebody's balcony in the handle
    plant(p, 7.0, 16.1, 0.3, 1.3, CORAL)
    p.group(m).turn(7, "Y").move(1.0, 3.0, 8.0)
    # legs: rulers, bent at the knee
    for s in (-1, 1):
        for i, (hx, kx, kz, fx, y) in enumerate(((8.5, 15.5, 13.2, 19.0, -1.6), (7.0, 12.6, 11.2, 14.2, -2.4), (5.0, 8.6, 9.0, 9.4, -3.2))):
            c = shade("#e3c07a", 1.0 - 0.10 * i)
            lolly(p, (s * hx, 8.4), (s * kx, kz), 1.9 - 0.15 * i, shade(C, 0.95 - 0.08 * i), y + 0.3, 0.8)
            q = [(s * (kx - 0.95), kz + 0.2), (s * (kx + 0.95), kz + 0.2), (s * (fx + 0.35), 0.0), (s * (fx - 0.35), 0.0)]
            p.sheet(q if s > 0 else q[::-1], C2, t=0.8, mat=WOOD, bevel=0.14, turned=True).move(0, y - 0.6, 0)
            pin(p, s * kx, kz, 0.66, y - 1.35, BRASS)
    # the crab: a shell of layered board, wide as a tram
    for i, (k, y, c) in enumerate(((1.0, 0.6, C2), (0.93, -1.2, C), (0.80, -2.6, shade(C, 1.10)))):
        o = smooth([(-13.0 * k, 11.5), (-11.8 * k, 7.2 + i * 0.5), (-5.0 * k, 5.4 + i * 0.7), (5.0 * k, 5.4 + i * 0.7), (11.8 * k, 7.2 + i * 0.5), (13.0 * k, 11.5), (10.8 * k, 15.6 - i * 0.5), (4.4 * k, 18.2 - i * 0.7), (-4.4 * k, 18.2 - i * 0.7), (-10.8 * k, 15.6 - i * 0.5)], 2)
        p.sheet(o, c, t=1.9 if i else 4.0, layers=2 if i else 5, bevel=0.28).move(0, y, 0)
        if i == 2:
            p.stitch(offset(o, -0.75), y - 0.05, "#f3dcc0", 0.9, 0.7, 0.18)
    for x, z, r in ((-7.6, 13.4, 0.75), (-6.0, 14.6, 0.5), (7.2, 13.8, 0.65), (8.4, 12.2, 0.45)):
        p.decal(circle(r, 14, x, z), "#f0a98a", PAPER, y=-2.65)
    # a moustache that was a washing-up brush, and what it is hiding
    p.mouth(0, 8.9, 6.8, 2.6, -2.65, 6)
    for s in (-1, 1):
        for i in range(9):
            a = 10 + i * 9.5
            l = 6.8 - i * 0.42
            p.sheet([(0, -0.34), (l * 0.6, -0.42), (l, 0.0), (l * 0.6, 0.42), (0, 0.34)], ("#efe9da", "#d9d3c0")[i % 2], t=0.16, mat=KNIT, bevel=0.0).turn(a - 26 if s > 0 else 180 - (a - 26), "Y").move(s * 0.5, -3.5 - 0.10 * (i % 3), 11.0)
    p.ball(1.15, C2, 12, 8, KNIT, squash=0.85).move(0, -3.7, 11.6)
    for s in (-1, 1):                                                       # shoulders
        p.sheet(circle(2.3, 22, s * 11.4, 12.4), C2, t=1.0, mat=PLASTIC, bevel=0.3).move(0, -2.6, 0)
        p.bolt(s * 11.4, 12.4, 0.95, -2.7, BRASS)
    # epaulettes: scouring pads
    for s in (-1, 1):
        p.sheet(rrect(5.0, 1.5, 0.6, s * 10.2, 15.2), "#e6b85a", t=2.2, mat=KNIT, bevel=0.3, side_mat=KNIT).move(0, -2.4, 0)
        for i in range(6):
            p.stick((s * 10.2 - 2.0 + i * 0.8, -2.6, 15.3), (s * 10.2 - 2.0 + i * 0.8, -2.7, 14.0), 0.16, "#e6b85a", 5, KNIT)
    return p


def hc_crab_stalk():
    """An eye on a bendy straw. The joint is at the origin; two of these."""
    p = Piece(542)
    straw(p, (0, 0, -0.6), (0, 0, 5.2), 0.62, "#e0604a", k=10)
    p.ball(2.05, "#b9452f", 16, 9, PLASTIC).move(0, 0.9, 7.2)
    p.eye(0, 7.2, 1.85, -0.35, iris="#2fa58f", n=26, rim="#f3e4d0")
    p.sheet(smooth([(-2.3, 8.0), (-0.4, 9.7), (2.2, 9.2), (2.5, 8.5), (0.2, 8.7), (-2.0, 7.4)], 1), "#efe9da", t=0.4, mat=KNIT, bevel=0.1).move(0, -1.9, 0)          # an eyebrow
    return p


def hc_crab_hat():
    """The cap of the harbour master: half a carton, folded. Joint at the origin: the top of his head."""
    p = Piece(543)
    W = "#eae6d8"
    p.box(9.6, 6.0, 3.0, NIGHT, side=shade(NIGHT, 0.8)).move(0, 0, 0)
    p.sheet([(-4.8, 0), (4.8, 0), (4.8, 3.0), (-4.8, 3.0)], NIGHT, t=0.3, bevel=0.1).move(0, -3.3, 0)
    p.band([(-4.7, 0.75), (4.7, 0.75)], 0.5, "#e6b85a", -3.34, False)
    o = [(-4.9, 2.9), (4.9, 2.9), (7.2, 5.6), (6.4, 6.6), (-6.4, 7.6), (-7.2, 6.4)]
    p.sheet(o, W, t=6.4, layers=5, bevel=0.3).move(0, -3.5, 0)
    p.printed("anchor", 0, 4.9, 2.9, -3.56, 0, W)
    p.sheet(smooth([(-5.4, 0.7), (5.4, 0.7), (6.2, -0.9), (3.0, -1.6), (-3.0, -1.6), (-6.2, -0.9)], 1), "#222e4e", t=0.8, mat=PLASTIC, bevel=0.2).move(0, -5.0, 0)
    p.bulb(0, 8.0, 0.55, CORAL, -0.5, 6)
    return p


def hc_crab_arm():
    """Upper arm, shoulder at the origin, 16 m to the elbow."""
    p = Piece(544)
    p.sheet(rrect(19.0, 2.5, 1.2, 8.0, -1.25), "#e3c07a", t=0.8, mat=WOOD, bevel=0.18)
    for i in range(29):
        p.decal(rect(0.12, 0.62 if i % 5 else 1.10, -0.2 + i * 0.58, 1.05 - (0.62 if i % 5 else 1.10)), INK, PAPER, y=-0.03)
    p.sheet(rrect(17.0, 1.2, 0.5, 8.0, -0.6), "#b9452f", t=0.5, mat=PLASTIC, bevel=0.1).move(0, 0.9, 0)
    p.bolt(0, 0, 0.8, 0, BRASS)
    return p


def hc_crab_fore():
    """Forearm: a table-tennis bat with a grip like that is a claw. Elbow at the origin, 17 m to the middle of the bat."""
    p = Piece(545)
    p.sheet(rrect(12.5, 2.2, 1.0, 5.2, -1.1), "#d3a262", t=0.9, mat=WOOD, bevel=0.2)
    for i in range(5):
        p.sheet(rect(0.5, 2.36, 7.2 + i * 0.95, -1.18), "#2c78b0", t=1.1, mat=TAPE, bevel=0.0).move(0, -0.1, 0)
    o = smooth([(11.0, -1.0), (12.6, -3.4), (15.6, -5.0), (19.2, -4.7), (21.6, -2.4), (22.4, 0.0), (21.6, 2.4), (19.2, 4.7), (15.6, 5.0), (12.6, 3.4), (11.0, 1.0)], 1)
    p.sheet(o, "#d3a262", t=0.8, mat=WOOD, bevel=0.15).move(0, 0.0, 0)
    face = [q for q in offset(o, -0.35) if q[0] > 12.8]
    p.sheet(face, "#e0483a", t=0.35, mat=PLASTIC, bevel=0.10).move(0, -0.38, 0)
    p.neon(offset(o, 0.45)[3:-3], CORAL, r=0.20, y=0.2, glow=5)
    p.bolt(0, 0, 0.7, 0, BRASS)
    return p


def hc_smile():
    """What is painted on the bats. A piece of its own, because a smile ought to stay the right way up."""
    p = Piece(546)
    p.sheet(circle(2.65, 20), CORKY, t=0.14, mat=CORK, bevel=0.05).move(0, -0.14, 0)
    p.printed("smiley", 0.0, 0.0, 4.9, -0.17, 0, CORKY)
    return p


# --- weather ------------------------------------------------------------------------------------------------------------------------
def hc_cloud():
    """A rain cloud: bubble wrap and cotton wool round a shower head. 32 m wide, rain comes out at z = 0."""
    p = Piece(551)
    a = [(-11.0, 4.6, 4.6), (-5.0, 7.4, 6.2), (2.4, 8.4, 6.8), (9.0, 6.2, 5.6), (13.0, 3.8, 3.4), (-14.0, 3.2, 2.6)]
    for i, (k, c, mt, y) in enumerate(((1.0, "#5d7f9c", BUBBLE, 3.0), (0.93, "#87a9bf", BUBBLE, 1.4), (0.80, "#a9c3d2", KNIT, 0.0))):
        o = dome([(x * k + (0.7 * i), z * (0.96 - 0.06 * i) + 0.6 * i, r * (1 - 0.10 * i)) for x, z, r in a], 54, base=1.0 + 0.9 * i, foot=0.3)
        p.sheet(o, c, t=1.4, mat=mt, bevel=0.35, scale=1.5, side_mat=mt).move(0, y, 0)
        if i == 2:
            p.stitch(offset(o, -0.8), -0.05, "#eef4f4", 0.8, 0.6, 0.16)
    r = random.Random(4)
    for i in range(15):
        x = -12.5 + 25.0 * i / 14
        p.ball(r.uniform(1.0, 1.75), "#dfe9ea", 8, 4, KNIT, squash=0.8).move(x, -1.0 + r.uniform(-0.4, 0.6), 1.9 + 0.7 * math.sin(i * 1.9) + 1.0 * (1 - abs(x) / 13))
    # the rose of a shower, on its bent pipe
    lathe(p, [(0.0, 7.4), (0.35, 7.6), (0.7, 7.3), (1.8, 3.0), (2.6, 1.2), (3.4, 1.0)], 24, "#b8c9cf", TIN, smooth_=False).move(0.6, 1.0, 0.0)
    p.neon([(0.6 + math.cos(math.radians(q)) * 7.7, 1.0 + math.sin(math.radians(q)) * 7.7, 0.35) for q in range(180, 361, 12)], AQUA, r=0.16, glow=5.5)
    pipe(p, [(0.6, 1.6, 3.0), (0.6, 2.2, 7.0), (1.4, 3.0, 13.0), (4.0, 3.4, 16.4), (8.0, 3.6, 17.0)], 0.75, "#b8c9cf", TIN, 9)
    p.sheet(cog(1.6, 6, 0.6, 8.4, 17.0), CORAL, t=0.8, mat=PLASTIC, bevel=0.15).move(0, 2.6, 0)
    p.eye(-3.6, 7.6, 1.05, -0.35, iris="#7a8ea6", n=18, rim="#486177")
    p.eye(0.6, 8.0, 1.28, -0.35, iris="#7a8ea6", n=18, rim="#486177")
    p.sheet(smooth([(-3.4, 4.7), (-1.5, 5.5), (0.6, 5.0), (0.4, 4.5), (-1.5, 4.9), (-3.1, 4.2)], 1), "#33475c", t=0.14, mat=PAPER, bevel=0).move(0, -0.2, 0)
    for x, z in ((-9.0, 9.4), (9.6, 10.6)):
        p.stick((x, 2.0, z), (x, 2.0, z + 46), 0.07, CREAM, 4, PAPER)
    return p


def hc_heater():
    """An immersion heater on two corks: somebody wants the sea a little warmer. z = 0 is the water."""
    p = Piece(552)
    n = 9 * 14
    q = [(-8.2 + 16.4 * i / n, math.cos(i / 14 * math.tau) * 1.5 * -1, 0.9 + math.sin(i / 14 * math.tau) * 2.0) for i in range(n + 1)]
    p.neon(q, "#ff5a34", r=0.34, glow=0, core="#ff6a3c")
    p.halo(0, 1.2, 9.5, "#ff5a34", -2.4, 24, 0.40)
    for s in (-1, 1):
        x = s * 9.6
        lathe(p, [(-1.8, 1.9), (-1.2, 2.4), (1.0, 2.35), (1.6, 1.9), (1.62, 0.0)], 14, CORKY, CORK).move(x, 0.4, 0)
        lathe(p, [(-0.1, 2.42), (0.5, 2.40)], 14, CORAL, PLASTIC).move(x, 0.4, 0)
        p.stick((x, 0.4, 1.5), (x, 0.4, 6.4), 0.32, STEEL, 9, TIN)
        p.stick((x, 0.2, 2.6), (s * 8.2, 0.0, 0.9), 0.30, STEEL, 7, TIN)
    p.box(19.6, 1.0, 1.0, "#33747f", mat=PLASTIC, bottom=True).move(0, 0.6, 6.0)
    p.sheet(rrect(5.6, 3.8, 0.6, 0, 4.8), NIGHT, t=0.8, mat=PLASTIC, bevel=0.15).move(0, -0.4, 0)
    p.printed("gauge", -1.2, 6.7, 2.7, -0.45, 0, NIGHT)
    p.bulb(1.6, 7.4, 0.34, CORAL, -0.5, 6)
    p.bulb(1.6, 5.9, 0.26, AQUA, -0.5, 6)
    p.wire([(2.8, 0.2, 6.4), (6.0, 0.4, 9.2), (12.0, 1.4, 9.0), (17.0, 3.4, 5.0), (22.0, 7.0, 3.6)], 0.24, "#e9e4d2", PLASTIC, k=6)
    p.neon([(-9.4, 7.25), (-3.2, 7.25)], AQUA, r=0.12, y=0.0, glow=5)
    p.neon([(3.4, 7.25), (9.4, 7.25)], AQUA, r=0.12, y=0.0, glow=5)
    return p


# --- scenery ------------------------------------------------------------------------------------------------------------------------------
def hc_jelly():
    """An umbrella that got away. 13 m across, its light hangs down to z = -15."""
    p = Piece(561)
    tips = brolly(p, 6.6, 0.0, 0.0, "#8f7be0", "#cfd8f0", "#2a2450", sag=0.62, cut=0.24)
    r = random.Random(9)
    for k, t in enumerate(tips):
        if t.y > 4.5:
            continue
        l = r.uniform(6.0, 11.0)
        q = [(t.x * (1 - 0.03 * i) + 0.42 * math.sin(i * 0.8 + k * 1.7) * min(i / 3, 1), t.y, t.z - 0.2 - l * i / 11) for i in range(12)]
        p.neon(q, (LILAC, SNOW, AQUA)[k % 3], r=0.12, glow=5)
    for i, (x, y, l) in enumerate(((-1.7, -0.8, 13.0), (0.2, -1.4, 15.0), (1.8, -0.6, 11.5))):
        q = [(x + 0.6 * math.sin(j * 0.7 + i * 2), y, 0.6 - l * j / 13) for j in range(14)]
        p.neon(q, SNOW if i == 1 else LILAC, r=0.17, glow=5)
    p.ball(1.25, "#c9b6ff", 12, 8, NEON).move(0, 0, 1.3)
    p.halo(0, 1.0, 7.0, LILAC, -2.0, 20, 0.45)
    return p


def hc_wreck():
    """The S.S. Carton the First, resting. Lights still on: nobody told her."""
    p = Piece(562)
    C = "#cfc9b4"
    m = p.mark()
    hull = [(-15.5, 7.2), (-14.8, -4.0), (11.0, -4.0), (15.0, 2.8), (17.6, 9.4)]
    hole = smooth([(-7.4, 0.8), (-4.6, 0.2), (-2.2, 1.2), (-1.6, 3.6), (-3.4, 4.6), (-6.0, 4.4), (-7.8, 3.0)], 1)
    p.sheet(hull, C, t=7.0, layers=8, bevel=0.25, holes=[hole])
    p.decal([(-14.95, 0.0), (-14.85, -3.9), (11.0, -3.9), (13.3, 0.0)], RUST, CARD, y=-0.04)
    p.sheet([(q[0], q[1]) for q in offset(hole, 0.4)], shade(DEEP, 0.5), t=0, mat=CARD).move(0, 5.2, 0)
    p.neon([(-7.4, 1.0), (-2.0, 1.0)], LILAC, r=0.15, y=3.4, glow=5)
    fish(p, -4.6, 2.6, 2.6, "#8fb4c4", 2.4, 8)
    for i in range(7):
        a = math.tau * i / 7 + 0.3
        p.tape((-4.7 + math.cos(a) * 3.0, 2.5 + math.sin(a) * 2.2), (-4.7 + math.cos(a) * 4.3, 2.5 + math.sin(a) * 3.2), 0.55, "#d8c79a", y=-0.08)
    p.sheet([(-16.2, 8.0), (-15.8, 6.9), (17.2, 9.2), (18.4, 10.6)], "#2c5f8a", t=7.6, mat=WOOD, bevel=0.12).move(0, -0.3, 0)
    p.printed("ship_name", 5.6, 5.2, 2.5, -0.09, 0, C)
    for i, x in enumerate((1.0, 5.0, 9.0, 12.6)):
        port(p, x, 2.2 + i * 0.12, 0.82, (HOME, "#8fe7ff", HOME, "#ffb27a")[i], RUST, bolts=6)
    planking(p, 9.5, 5.0, 4, "#9fb8ae", -8.6, 8.0, 1.0)
    p.box(9.2, 4.6, 5.0, shade(SEA, 0.55), side=shade(MIST, 0.8)).move(-8.6, 3.8, 8.0)
    window(p, -10.6, 9.8, 2.6, 2.0, HOME, DRIFT, y=1.0)
    window(p, -6.6, 9.8, 2.6, 2.0, "#8fe7ff", DRIFT, y=1.0)
    p.slab(10.6, 6.0, 0.7, DRIFT2, layers=1).move(-8.6, 0.4, 13.0)
    straw(p, (-6.6, 3.6, 13.6), (-6.2, 3.6, 18.4), 0.9, CORAL, k=10, knee=((-1, 0, 0.4), 1.4))
    p.stick((4.5, 3.0, 9.0), (4.5, 3.0, 26.0), 0.38, DRIFT, 8, WOOD, r2=0.24)
    p.stick((4.5, 2.8, 14.0), (13.0, 2.8, 20.0), 0.26, shade(DRIFT, 0.9), 7, WOOD)
    rope(p, (4.5, 2.9, 25.4), (13.0, 2.8, 20.0), 0.4, 0.06)
    rope(p, (4.5, 2.9, 25.4), (17.0, 2.8, 10.0), 0.5, 0.06)
    rope(p, (4.5, 2.9, 25.4), (-14.8, 2.8, 8.2), 1.6, 0.06)
    p.sheet([(5.0, 24.6), (5.0, 15.6), (11.6, 19.6), (8.0, 21.2)][::-1], "#d9d2bd", t=0, mat=KNIT).move(0, 2.7, 0)
    p.bulb(4.5, 26.5, 0.42, CORAL, 3.0, 7)
    lamps(p, (4.5, 2.6, 24.0), (-13.6, 2.6, 9.6), 1.8, (HOME, AQUA, HOME), 9, 0.22)
    links(p, (15.6, -0.4, 5.4), (17.4, -0.6, -3.0), 0.34)
    p.group(m).turn(-7, "Y")
    weed(p, -15.4, 11.0, 0.6, -0.30, "#2c6a52", 1.3)
    return p


def hc_crane():
    """A gantry of rulers. Feet at z = 0, the trolley runs along z = 33 from x = -16 to 24."""
    p = Piece(563)
    R1, R2 = "#e3c07a", "#c9a15c"
    H = 32.0
    for y, d in ((5.0, 0.68), (0.0, 1.0)):
        for x, lean in ((-9.0, 1.4), (9.0, -1.4)):
            for s in (-1, 1):
                q = [(x + s * 2.6 - 0.75, 0), (x + s * 2.6 + 0.75, 0), (x + lean * 0.4 + s * 0.9 + 0.65, H), (x + lean * 0.4 + s * 0.9 - 0.65, H)]
                p.sheet(q, shade(R1, d), t=0.45, mat=WOOD, bevel=0.10, turned=True).move(0, y, 0)
            for k in range(4):
                z = 4.0 + k * 7.0
                w0, w1 = 2.6 - 1.7 * z / H, 2.6 - 1.7 * (z + 6.4) / H
                a = 1 if k % 2 else -1
                bar(p, (x + lean * 0.4 * z / H + a * w0, z), (x + lean * 0.4 * (z + 6) / H - a * w1, z + 6.0), 0.6, shade(R2, d * 0.92), y + 0.56)
        lolly(p, (-9.0, 9.0), (9.0, 9.0), 0.9, shade(R2, d), y - 0.15, bolt=y == 0)
    p.sheet(rect(48, 2.2, 4.0, H), R1, t=0.6, mat=WOOD, bevel=0.14).move(0, -0.4, 0)
    p.sheet(rect(48, 2.2, 4.0, H), shade(R1, 0.7), t=0.6, mat=WOOD, bevel=0.14).move(0, 5.0, 0)
    for i in range(48):
        p.decal(rect(0.12, 0.6 if i % 5 else 1.15, -19.5 + i, H + 2.15 - (0.6 if i % 5 else 1.15)), INK, PAPER, y=-0.43)
    for i in range(0, 48, 10):
        p.digits(i // 10 if i else 0, -19.5 + i + 0.7, H + 0.55, 0.85, -0.44, R1)
    p.slab(49, 6.4, 0.8, DRIFT2, layers=1).move(4.0, -0.6, H + 2.2)
    planking(p, 6.0, 4.2, 3, CORAL, -9.0, H + 3.0, 0.4, mat=PLASTIC)
    p.box(5.8, 3.6, 4.2, shade(CORAL, 0.6), side=shade(CORAL, 0.8), mat=PLASTIC).move(-9.0, 2.7, H + 3.0)
    window(p, -9.0, H + 4.1, 3.6, 2.0, HOME, "#e9e4d2", y=0.4)
    lolly(p, (0, H + 3.0), (0, H + 13.0), 1.0, R1, 1.0)
    for x in (-18.5, 14.0, 26.0):
        p.stick((0, 0.9, H + 12.6), (x, 0.9, H + 3.0), 0.12, CREAM, 5, PAPER)
    p.neon([(-19.6, H - 0.35), (27.6, H - 0.35)], AQUA, r=0.17, y=-0.55, glow=6)
    p.bulb(0, H + 14.0, 0.55, CORAL, 1.0, 6)
    p.bulb(27.6, H + 3.8, 0.42, CORAL, 1.0, 6)
    for x in (-9.0, 9.0):
        p.box(7.0, 7.4, 1.0, "#2d5f8a", mat=PLASTIC).move(x, 2.4, 0)
        for s in (-1, 1):
            wheel(p, x + s * 2.2, 0.75, 0.75, NIGHT, -1.3)
    return p


def hc_peg():
    """The grabber: a clothes peg on two strings. Joint where the strings meet the trolley."""
    p = Piece(564)
    p.box(3.4, 3.0, 1.0, NIGHT, mat=TIN).move(0, 1.0, -0.5)
    for s in (-1, 1):
        wheel(p, s * 1.1, 0.5, 0.5, "#a9b0bf", -0.5)
        p.stick((s * 1.0, 0.6, -0.4), (s * 0.6, 0.6, -10.4), 0.09, CREAM, 4, PAPER)
    m = p.mark()
    for s in (-1, 1):
        o = [(0.05 * s, 0.4), (0.3 * s, -1.2), (0.75 * s, -4.2), (1.5 * s, -4.2), (1.45 * s, 0.4), (1.9 * s, 3.8), (0.75 * s, 3.8), (0.1 * s, 1.0)]
        p.sheet(o if s > 0 else o[::-1], shade(DRIFT, 1.0 if s < 0 else 0.86), t=1.2, mat=WOOD, bevel=0.12, turned=True)
    for i in range(4):
        p.box(3.6, 0.35, 0.34, STEEL, mat=TIN).move(0, -0.2, -0.5 + i * 0.5)
    p.group(m).move(0, 0.0, -13.2)
    p.bulb(0, -9.0, 0.24, CORAL, -0.2, 6)
    return p


def hc_box_a():
    """A matchbox under way. Hangs from the origin."""
    p = Piece(565)
    _match(p, 0, -4.4, 11.0, 4.4, RED2, "matchbox", 0.0, 4.6)
    p.poly([(-5.3, 0.4, 0.0), (5.3, 0.4, 0.0), (0.4, 0.8, 2.0), (-0.4, 0.8, 2.0)], NIGHT, PLASTIC)
    return p


def hc_box_b():
    p = Piece(566)
    _match(p, 0, 0, 11.0, 4.4, "#2d5f8a", "star_chart", 0.0, 5.0)
    _match(p, 0.8, 4.45, 10.4, 4.2, MIST, "recycle", 0.3, 5.0)
    p.neon([(-5.4, 4.42), (5.4, 4.42)], AQUA, r=0.09, y=0.0, glow=5)
    return p


def hc_mast():
    """One end of a line of signal flags: 30 m of lolly sticks lashed together, foot below the water."""
    p = Piece(567)
    z = -3.0
    for i in range(4):
        lolly(p, (0.35 * (i % 2), z), (0.35 * (1 - i % 2) * 0.5, z + 10.5), 1.35 - 0.18 * i, shade(DRIFT, 1.0 - 0.08 * (i % 2)), y=0.35 * (i % 2), bolt=False)
        z += 8.8
        if i < 3:
            for k in range(4):
                p.box(1.75 - 0.2 * i, 1.2, 0.26, shade(CREAM, 0.95 - 0.1 * (k % 2)), mat=PAPER).move(0.1, 0.25, z + 0.35 * k + 0.1)
    lathe(p, [(-1.6, 1.3), (-1.1, 1.8), (0.7, 1.8), (1.2, 1.3), (1.22, 0.0)], 14, CORKY, CORK).move(0.1, 0.3, 0)
    p.tube(0.5, 0.4, NIGHT, 10, mat=PLASTIC).move(0.1, 0.4, 33.6)
    p.ball(0.62, CORAL, 10, 7, NEON).move(0.1, 0.4, 34.6)
    p.halo(0.1, 34.6, 4.0, CORAL, -0.6, 16, 0.5)
    return p


def hc_line():
    """The rope between two masts, 54 m apart, hanging through by 5.2. Origin in the middle, at the height of its ends."""
    p = Piece(568)
    p.cable((-27.0, 0, 0), (27.0, 0, 0), 5.2, 0.075, CREAM, 24, PAPER)
    for i in range(5):
        k = (i + 0.5) / 5
        x, z = -27.0 + 54.0 * k, -4 * 5.2 * k * (1 - k)
        c = (HOME, CORAL, HOME, AQUA, HOME)[i]
        p.ball(0.28, c, 7, 4, NEON, squash=1.15).move(x, 0, z - 0.42)
        p.halo(x, z - 0.42, 1.3, c, -0.3, 12)
    return p


def _flag(seed, kind, a, b):
    p = Piece(seed)
    if kind == 0:
        p.sheet([(-1.9, 0), (1.9, 0), (1.9, -3.5), (-1.9, -3.5)][::-1], a, t=0, mat=KNIT)
        for i in range(8):                                                              # a chessboard that ran away to sea
            x, z = -1.9 + 0.95 * ((i * 2 + i // 2) % 4), -0.875 * (i // 2)
            p.sheet([(x, z), (x + 0.95, z), (x + 0.95, z - 0.875), (x, z - 0.875)][::-1], b, t=0, mat=PAPER).move(0, -0.03, 0)
    elif kind == 1:
        p.sheet([(-1.9, 0), (1.9, 0), (0.1, -4.4)][::-1], a, t=0, mat=KNIT)
        p.sheet([(-1.1, -0.0), (1.1, -0.0), (0.06, -2.5)][::-1], b, t=0, mat=PAPER).move(0, -0.03, 0)
    else:
        p.sheet([(-1.9, 0), (1.9, 0), (1.9, -3.5), (-1.9, -3.5)][::-1], a, t=0, mat=KNIT)
        p.sheet([(-1.9, 0.0), (1.9, -3.5), (-1.9, -3.5)][::-1], b, t=0, mat=PAPER).move(0, -0.03, 0)
    for s in (-1, 1):
        peg(p, s * 1.45, 0.25, 1.5, -0.15, 4 * s)
    return p


def hc_flag_a():
    return _flag(571, 0, "#e9e4d2", "#2b62a8")


def hc_flag_b():
    return _flag(572, 1, "#2aa7a4", "#e9e4d2")


def hc_flag_c():
    return _flag(573, 2, "#e6b85a", CORAL)


def hc_fish():
    """A sardine of the wilder sort: kitchen foil over card. Head to the right, 5 m."""
    p = Piece(574)
    l, h = 5.2, 1.6
    o = smooth([(l * 0.50, 0.05), (l * 0.40, h * 0.40), (l * 0.12, h * 0.62), (-l * 0.18, h * 0.42), (-l * 0.36, h * 0.12), (-l * 0.54, h * 0.72), (-l * 0.46, 0.0), (-l * 0.54, -h * 0.70), (-l * 0.36, -h * 0.12), (-l * 0.18, -h * 0.42), (l * 0.12, -h * 0.58), (l * 0.40, -h * 0.36)], 1)
    p.sheet(o, "#9cc4d6", t=0.5, mat=FOIL, bevel=0.16, side_mat=FOIL, scale=2.0).move(0, -0.25, 0)
    p.decal([(q[0] * 0.92, q[1] * 0.9) for q in o if q[1] > 0.02] + [(-l * 0.30, 0.10), (l * 0.40, 0.12)][::1], "#3f7fae", FOIL, 2.0, y=-0.29)
    p.sheet([(l * 0.14, h * 0.5), (-l * 0.02, h * 1.0), (-l * 0.14, h * 0.8), (-l * 0.10, h * 0.4)], CORAL, t=0, mat=PAPER).move(0, 0.0, 0)
    p.sheet([(l * 0.10, -0.1), (-l * 0.10, -h * 0.50), (-l * 0.02, -0.12)], CORAL, t=0.0, mat=PAPER).move(0, -0.34, 0)
    p.band([(l * 0.25 + math.cos(math.radians(a)) * 0.34, math.sin(math.radians(a)) * 0.62) for a in (110, 145, 180, 215, 250)], 0.08, "#27506e", -0.33, False)
    p.eye(l * 0.36, 0.22, 0.30, -0.27, iris="#e6b85a", n=12, rim="#27506e")
    return p


def hc_scope():
    """A periscope. It is only looking."""
    p = Piece(575)
    straw(p, (0, 0, -9.0), (0, 0, 4.2), 0.62, "#2aa7a4", k=10)
    q = [(0, 0, 4.2), (0.02, -0.05, 4.8), (0.0, -0.32, 5.3), (0.0, -0.75, 5.55), (0.0, -1.25, 5.6)]
    pipe(p, q, [0.62, 0.74, 0.62, 0.74, 0.66], "#e9f0ea", k=10, paint=lambda i, j: "#2aa7a4" if i % 2 else "#e9f0ea")
    p.sheet(circle(1.15, 22, 0, 5.6), "#33747f", t=0.7, mat=PLASTIC, bevel=0.2).move(0, -1.7, 0)
    p.eye(0, 5.6, 0.86, -1.72, iris="#8a5cff", n=20, rim=NIGHT)
    lathe(p, [(-1.6, 1.7), (-1.1, 2.3), (0.25, 2.3), (0.6, 1.8), (0.62, 0.0)], 16, "#33747f", TIN, smooth_=False).move(0, 0.2, -1.0)
    return p


def hc_mile():
    """A float with an enamel plate: how far the letter has come. The number is painted on by the game. z = 0 is the water."""
    p = Piece(577)
    lathe(p, [(-0.9, 0.9), (-0.5, 1.30), (0.25, 1.38), (0.46, 1.2), (0.5, 0.0)], 16, CORAL, PLASTIC, smooth_=False, paint=lambda i, j: "#e9e2d0" if (i // 2) % 2 else CORAL)
    p.sheet(rrect(0.46, 3.7, 0.22, 0, 0.3), DRIFT, t=0.24, mat=WOOD, bevel=0.05, turned=True)
    o = rrect(3.5, 1.5, 0.26, 0, 1.7)
    p.sheet(o, "#1d4b96", t=0.18, mat=PLASTIC, bevel=0.07).move(0, -0.26, 0)
    p.band(offset(o, -0.17), 0.075, "#e9e4d2", y=-0.275)
    for s_ in (-1, 1):
        pin(p, s_ * 1.42, 2.45, 0.085, -0.26, BRASS)
    p.ball(0.20, AQUA, 7, 4, NEON).move(0, 0.1, 4.15)
    return p


def hc_plug():
    """The plug of the sea. Chain goes up to z = 70; whoever hung it there knew what they were doing."""
    p = Piece(576)
    lathe(p, [(-5.0, 4.2), (-1.6, 5.4), (-0.8, 6.2), (0.7, 6.3), (1.3, 5.7), (1.7, 2.6), (2.0, 2.2), (2.1, 0.0)], 24, "#2b3040", PLASTIC, smooth_=False, paint=lambda i, j: "#3a4054" if j == 3 else "#2b3040")
    p.wire([(math.cos(math.tau * i / 14) * 1.5, 0, 3.1 + math.sin(math.tau * i / 14) * 1.7) for i in range(14)], 0.30, "#cfd9dc", TIN, True, 7)
    for i in range(30):
        p.ball(0.66, "#c3ced2", 6, 3, TIN).move(0, 0, 5.4 + i * 2.2)
        if i < 29:
            p.stick((0, 0, 5.9 + i * 2.2), (0, 0, 7.1 + i * 2.2), 0.18, "#8d9aa1", 3, TIN)
    m = p.mark()
    p.sheet(rrect(8.6, 4.6, 0.5, 0, -2.3), "#e9e4d2", t=0.35, mat=PAPER, bevel=0.1)
    p.band(offset(rrect(8.6, 4.6, 0.5, 0, -2.3), -0.35), 0.18, RED2, y=-0.04)
    p.text("PLEASE DO", 1.35, INK, 0.0, "BarlowCondensed-Bold", 0, -0.05, 0.42, 1)
    p.text("NOT PULL", 1.9, RED2, 0.0, "BarlowCondensed-Bold", 0, -0.05, -1.55, 1)
    p.group(m).turn(-5, "Y").move(0.3, -1.4, 11.2)
    p.stick((-2.6, -1.3, 13.4), (0, -0.4, 16.2), 0.07, CREAM, 4, PAPER)
    p.stick((3.0, -1.3, 13.0), (0, -0.4, 16.2), 0.07, CREAM, 4, PAPER)
    p.neon([(math.cos(math.radians(a)) * 6.5, math.sin(math.radians(a)) * 6.5, 0.9) for a in range(180, 361, 12)], CORAL, r=0.15, glow=5)
    return p


NEON_POWER = 20.0
TWO_SIDED = ("hc_whale_fluke",)
PROPS = [
    ("hc_whale", hc_whale, 0.95), ("hc_whale_fin", hc_whale_fin, 0.9), ("hc_whale_fluke", hc_whale_fluke, 0.9),
    ("hc_torii", hc_torii, 1.0), ("hc_torii_lit", hc_torii_lit, 1.0), ("hc_lamp", hc_lamp, 0.8), ("hc_lamp_off", hc_lamp_off, 0.8),
    ("hc_light", hc_light, 0.7), ("hc_gate", hc_gate, 0.42), ("hc_gate_front", hc_gate_front, 0.4),
    ("hc_crab", hc_crab, 0.6), ("hc_crab_stalk", hc_crab_stalk, 0.8), ("hc_crab_hat", hc_crab_hat, 0.75), ("hc_crab_arm", hc_crab_arm, 0.6), ("hc_smile", hc_smile, 0.8), ("hc_crab_fore", hc_crab_fore, 0.6),
    ("hc_cloud", hc_cloud, 0.55), ("hc_heater", hc_heater, 0.8), ("hc_jelly", hc_jelly, 0.75), ("hc_wreck", hc_wreck, 0.7),
    ("hc_crane", hc_crane, 0.5), ("hc_peg", hc_peg, 0.8), ("hc_box_a", hc_box_a, 0.7), ("hc_box_b", hc_box_b, 0.7), ("hc_mast", hc_mast, 0.7), ("hc_line", hc_line, 0.5), ("hc_mile", hc_mile, 1.0),
    ("hc_flag_a", hc_flag_a, 0.8), ("hc_flag_b", hc_flag_b, 0.8), ("hc_flag_c", hc_flag_c, 0.8), ("hc_fish", hc_fish, 1.1), ("hc_scope", hc_scope, 1.0), ("hc_plug", hc_plug, 0.6),
]
AIRBORNE = ("hc_whale", "hc_whale_fin", "hc_whale_fluke", "hc_torii", "hc_torii_lit", "hc_lamp", "hc_lamp_off", "hc_gate_front", "hc_crab_stalk", "hc_crab_hat", "hc_crab_arm", "hc_crab_fore",
            "hc_cloud", "hc_heater", "hc_jelly", "hc_wreck", "hc_peg", "hc_box_a", "hc_flag_a", "hc_flag_b", "hc_flag_c", "hc_fish", "hc_scope", "hc_plug", "hc_smile", "hc_mile", "hc_mast", "hc_line", "hc_light", "hc_gate")
