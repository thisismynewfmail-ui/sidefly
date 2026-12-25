"""Things to fly into, things to find, things glued to the plane. No baked light: they turn, so the game lights them.

One metre here is one metre in the game. The plane is 2.2 long, a pick-up ring about 4.4 across."""
from parts import *

MINT, RED, GOLD, VIOLET_, BLUE = "#1fc7a6", "#e8392e", "#f6b71e", "#8b4fe0", "#1f5fbf"
CREASE = "#f4efe2"


# --- shared bits -----------------------------------------------------------------------------------------------------
def crane(p, color, mat=PAPER, wings=True, s=1.0, up=1.0):
    """An origami crane flying right."""
    m = p.mark()
    d, l, ll = shade(color, 0.80), shade(color, 1.18), shade(color, 1.4)
    B, C, A = (-0.55, 0, 0.05), (0.60, 0, 0.05), (0.02, -0.03, -0.55)
    R = (0.0, -0.22, 0.22)
    p.poly([B, A, R], d, mat)
    p.poly([A, C, R], color, mat)
    p.poly([C, (1.30, -0.02, 1.02), (0.22, -0.20, 0.24)], l, mat)
    p.poly([(0.60, 0.0, 0.05), (0.86, 0.0, 0.18), (1.30, -0.02, 1.02)], d, mat)
    p.poly([(1.30, -0.02, 1.02), (1.20, -0.05, 0.80), (1.72, -0.03, 0.70)], color, mat)
    p.poly([B, (-1.62, -0.02, 1.02), (-0.18, -0.20, 0.24)], color, mat)
    p.poly([B, (-0.90, 0.02, 0.18), (-1.62, -0.02, 1.02)], d, mat)
    if wings:
        crane_wing(p, color, mat, 1, up)
        crane_wing(p, color, mat, -1, up)
    p.group(m)
    return p.size(s)


def crane_wing(p, color, mat=PAPER, side=1, up=1.0):
    m = p.mark()
    d, l = shade(color, 0.86 if side > 0 else 0.7), shade(color, 1.25 if side > 0 else 0.95)
    y = -1.55 * side
    p.poly([(-0.46, -0.10 * side, 0.12), (0.02, -0.10 * side, 0.20), (-0.34, y, 1.05 * up)], d, mat, both=True)
    p.poly([(0.02, -0.10 * side, 0.20), (0.50, -0.10 * side, 0.12), (-0.34, y, 1.05 * up)], l, mat, both=True)
    return p.group(m)


def curl(p, x0, z, length, r, turns, sgn, color, t=0.15, depth=0.55, y=0.0):
    """A strip of paper that runs along and rolls itself up: how you draw wind with scissors."""
    pts = [(x0 + length * i / 5, z + 0.05 * math.sin(i)) for i in range(5)]
    n = int(turns * 16)
    for i in range(n + 1):
        a = -math.pi / 2 + math.tau * turns * i / n
        k = r * (1 - 0.80 * i / n)
        pts.append((x0 + length + math.cos(a) * k, z + sgn * (r + math.sin(a) * k)))
    if sgn < 0:
        pts = pts[::-1]
    return p.strip(pts, depth, color, t, PAPER, y=y)


def pencil(p, a, b, r=0.16, color="#f0b52a"):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    p.stick(a, b, r, color, 6, WOOD)
    p.stick(b, b + d * r * 3.2, r, "#ecd3a4", 6, WOOD, r2=r * 0.28)
    p.stick(b + d * r * 3.0, b + d * r * 4.2, r * 0.30, INK, 6, PLASTIC, r2=0.01)
    p.stick(a - d * r * 1.6, a, r * 1.02, STEEL, 8, TIN)
    return p.stick(a - d * r * 3.4, a - d * r * 1.6, r * 0.95, "#f08a9a", 8, PLASTIC)


def ribbon_bow(p, x, z, s, color, y=0.0):
    for k in (-1, 1):
        p.sheet(smooth([(x, z - 0.10 * s), (x + k * 0.55 * s, z - 0.42 * s), (x + k * 0.95 * s, z), (x + k * 0.55 * s, z + 0.42 * s), (x, z + 0.10 * s)][::k], 1), color, t=0.08 * s, mat=PAPER, bevel=0.02 * s).move(0, y, 0)
    return p.ball(0.20 * s, shade(color, 1.2), 8, 5).move(x, y - 0.06 * s, z)


# --- money --------------------------------------------------------------------------------------------------------------
def _coin(p, r, face, rim, mat, emblem=True, crimps=22):
    pts = []
    for i in range(crimps * 2):
        a = math.tau * i / (crimps * 2)
        k = r * (1.0 if i % 2 else 0.945)
        pts.append((math.cos(a) * k, math.sin(a) * k))
    side = EDGE if mat == CARD else mat
    for back in (0, 1):
        m = p.mark()
        p.sheet(pts, rim, t=0.11, mat=mat, bevel=0.05, side_mat=side)
        p.sheet(circle(r * 0.80, 26), shade(rim, 0.62), t=0.0, mat=mat).move(0, -0.012, 0)
        p.sheet(circle(r * 0.77, 26), face, t=0.05, mat=mat, bevel=0.035).move(0, -0.05, 0)
        if emblem:
            moon = [(math.cos(a) * r * 0.50, math.sin(a) * r * 0.50) for a in [math.radians(60 + 240 * i / 14) for i in range(15)]]
            moon += [(math.cos(a) * r * 0.44 + r * 0.20, math.sin(a) * r * 0.44) for a in [math.radians(282 - 204 * i / 12) for i in range(13)]]
            p.sheet(moon, shade(face, 1.45), t=0.05, mat=mat, bevel=0.03).move(-r * 0.02, -0.10, 0)
            p.sheet(star(r * 0.17, r * 0.075, 5, r * 0.27, r * 0.02), shade(face, 1.45), t=0.05, mat=mat, bevel=0.02).move(0, -0.10, 0)
        p.group(m).move(0, -0.11, 0)
        if back:
            p.turn(180, "Z")
    return p


def it_coin():
    """A chocolate-coin blank cut from card, before anyone has wrapped it."""
    return _coin(Piece(1), 0.80, "#f3ac1c", "#d98f12", CARD)


def it_coin_foil():
    return _coin(Piece(2), 0.80, "#ffb714", "#ffa000", FOIL)


def it_coin_ink():
    """Golden ink: bigger, with a star and a ring of light."""
    p = Piece(3)
    _coin(p, 1.02, "#ffc53a", "#ff9f0a", FOIL, False, 18)
    for k in (0, 1):
        m = p.mark()
        p.sheet(star(0.62, 0.28, 5), "#fff0b8", t=0.08, mat=FOIL, bevel=0.05).move(0, -0.20, 0)
        p.neon(circle(0.93, 22), "#ffb52a", r=0.055, y=-0.14, closed=True, glow=7)
        p.group(m)
        if k:
            p.turn(180, "Z")
    return p


# --- the ring every power sits in (white here, tinted by what the power does) ------------------------------------------------
def it_ring():
    p = Piece(4)
    n = 30
    o = []
    for i in range(n):
        a0 = math.tau * i / n
        for u in (0.0, 0.18, 0.34, 0.5, 0.66, 0.82):
            k = 2.42 - 0.13 * (math.sin(math.pi * min(u / 0.5, 1.0)) if u < 0.5 else 0.0)
            o.append((math.cos(a0 + math.tau / n * u) * k, math.sin(a0 + math.tau / n * u) * k))
    p.sheet(o, "#ffffff", t=0.22, mat=CARD, bevel=0.05, holes=[circle(1.90, 40)], side_mat=PAPER, edge_col="#d8d8d8").move(0, 0.10, 0)
    p.neon(circle(2.10, 44), "#ffffff", r=0.085, y=-0.02, closed=True, glow=8)
    return p


# --- powers ----------------------------------------------------------------------------------------------------------------
def it_gust():
    p = Piece(10)
    curl(p, -2.1, 0.55, 2.0, 0.62, 1.55, 1, "#8df2de", 0.17)
    curl(p, -2.4, -0.05, 3.2, 0.52, 1.35, 1, "#ffffff", 0.17, y=-0.25)
    curl(p, -1.9, -0.55, 1.7, 0.46, 1.4, -1, MINT, 0.17, y=0.1)
    return p


def it_wave():
    p = Piece(11)
    body = smooth([(-2.4, -1.5), (2.4, -1.5), (2.3, -0.9), (1.2, -0.75), (0.35, -0.2), (0.25, 0.55), (0.75, 0.95), (1.25, 0.75), (1.35, 0.35), (1.75, 0.85), (1.45, 1.65), (0.45, 1.95), (-0.75, 1.35), (-1.6, 0.0)], 2)
    p.sheet(body, "#0f8d9d", t=0.30, mat=CARD, bevel=0.07)
    p.sheet(shift(body, 0.12, -0.12, 0.80), "#1fb7b4", t=0.18, mat=CARD, bevel=0.05).move(0, -0.18, 0)
    p.sheet(shift(body, 0.10, -0.32, 0.56), "#7fe6d6", t=0.14, mat=PAPER, bevel=0.04).move(0, -0.32, 0)
    for x, z, r in ((1.55, 0.42, 0.34), (1.72, 0.95, 0.30), (1.42, 1.50, 0.33), (0.85, 1.88, 0.30), (0.25, 1.92, 0.27), (-0.35, 1.66, 0.24), (1.18, 0.10, 0.24)):
        p.sheet(scallop(r, 6, r * 0.34, 4, x, z, p.rng), WHITE, t=0.12, mat=KNIT, bevel=0.03).move(0, -0.42, 0)
    return p


def it_puff():
    """A dandelion of cotton buds."""
    p = Piece(12)
    p.wire([(-0.5, 0.05, -2.3), (-0.28, 0.05, -1.5), (0.0, 0.0, -0.8), (0.0, 0.0, -0.1)], 0.10, "#35c997", PLASTIC)
    p.ball(0.30, "#f3d9a0", 12, 8, CORK)
    n = 34
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        d = Vector((math.cos(a) * r, math.sin(a) * r, z))
        if d.y > 0.45:
            continue
        L = 1.42 + 0.14 * math.sin(i * 1.7)
        p.stick(d * 0.25, d * L, 0.030, "#bfeee2", 4, PLASTIC)
        m = p.mark()
        p.ball(0.15, WHITE, 7, 5, KNIT, squash=1.7)
        q = Vector((0, 0, 1)).rotation_difference(d).to_matrix()
        for v in p.group(m).last:
            v.co = q @ v.co + d * (L + 0.10)
    return p


def it_pinwheel():
    """Blades only: the game spins them. The pencil is it_pinstick."""
    p = Piece(13)
    for i in range(4):
        m = p.mark()
        c = (RED, "#fff3df")[i % 2]
        p.poly([(0, -0.06, 0), (1.55, 0.02, 0.10), (1.10, 0.05, 1.10), (0.10, 0.06, 0.95)], shade(c, 0.86), PAPER)
        p.poly([(0, -0.10, 0), (1.10, -0.05, 1.10), (0.72, -0.42, 0.55)], shade(c, 1.1), PAPER)
        p.poly([(0, -0.10, 0), (0.72, -0.42, 0.55), (0.10, 0.06, 0.95)], shade(c, 0.72), PAPER)
        p.poly([(1.10, -0.05, 1.10), (0.10, 0.06, 0.95), (0.72, -0.42, 0.55)], c, PAPER)
        p.group(m).turn(90 * i, "Y")
    p.bolt(0, 0, 0.20, -0.36, BRASS)
    return p


def it_pinstick():
    p = Piece(14)
    return pencil(p, (0, 0.25, -2.5), (0, 0.25, -0.1), 0.13)


def it_cracker():
    p = Piece(15)
    m = p.mark()
    p.tube(0.62, 2.3, RED, 18, mat=PAPER, lid="#f3d9a0").move(0, 0, -1.15)
    for z in (-1.05, -0.80, 0.82, 1.02):
        p.tube(0.635, 0.08, "#ffd36a", 18, mat=FOIL, open_=True).move(0, 0, z)
    p.sheet(star(0.40, 0.18, 5), "#ffd36a", t=0.05, mat=FOIL, bevel=0.02).move(0, -0.66, 0)
    p.wire([(0, 0, 1.15), (0.05, 0, 1.45), (0.26, 0, 1.66), (0.50, 0, 1.68)], 0.055, "#efe2c4", KNIT)
    p.bulb(0.55, 1.68, 0.16, "#ffd27a", 0, 7)
    for i in range(7):
        a = math.tau * i / 7
        p.stick((0.55 + math.cos(a) * 0.20, -0.05, 1.68 + math.sin(a) * 0.20), (0.55 + math.cos(a) * 0.46, -0.05, 1.68 + math.sin(a) * 0.46), 0.035, "#ffb03a", 4, NEON)
    return p.group(m).turn(32, "Y")


def it_kite():
    p = Piece(16)
    top, bot, l, r = (0.55, 1.75), (-0.65, -1.45), (-1.15, 0.55), (1.25, 0.25)
    c = (0.12, 0.42)
    for a, b, col in ((top, l, MINT), (l, bot, "#fff3df"), (bot, r, MINT), (r, top, "#fff3df")):
        p.poly([(c[0], -0.16, c[1]), (a[0], 0, a[1]), (b[0], 0, b[1])], col, NEWS if col != MINT else PAPER)
    p.stick((top[0], -0.02, top[1]), (bot[0], -0.02, bot[1]), 0.045, "#e2b26e", 5, WOOD)
    p.stick((l[0], -0.02, l[1]), (r[0], -0.02, r[1]), 0.045, "#e2b26e", 5, WOOD)
    tail = [(bot[0], 0, bot[1]), (-0.95, 0, -1.75), (-0.85, 0, -2.1), (-1.3, 0, -2.35), (-1.75, 0, -2.25)]
    p.wire(tail, 0.03, WHITE, KNIT, k=5)
    for (x, _, z), col in zip(tail[1:], (RED, GOLD, BLUE, RED)):
        ribbon_bow(p, x, z, 0.34, col, -0.04)
    return p


def it_headline():
    p = Piece(17)
    m = p.mark()
    p.sheet(rect(2.9, 2.1, 0, -1.05), "#f3ead3", t=0.10, mat=NEWS, bevel=0.03).turn(4, "Y").move(0.05, 0.10, -0.05)
    p.sheet(rect(2.9, 2.2, 0, -1.10), "#fbf4e2", t=0.10, mat=NEWS, bevel=0.03)
    p.decal(rect(2.66, 0.86, 0, 0.12), GOLD, PAPER, y=-0.02)
    p.text("EXTRA!", 0.98, INK, 0.05, "BarlowCondensed-Bold", 0, -0.06, 0.24)
    p.group(m).turn(-8, "Y")
    p.strip([(-1.75, 0.10), (1.75, -0.38)], 0.25, RED, 0.18, PLASTIC, y=-0.10)
    return p


def it_magnet():
    p = Piece(18)
    m = p.mark()
    ro, ri = 1.45, 0.66
    o = [(-ro, -1.35), (-ri, -1.35)] + arc(ri, 180, 0, 14) + [(ri, -1.35), (ro, -1.35)] + arc(ro, 0, 180, 22)
    p.sheet(o, GOLD, t=0.50, mat=PLASTIC, bevel=0.10)
    for s in (-1, 1):
        p.sheet(rect(ro - ri + 0.02, 0.62, s * (ro + ri) / 2, -1.36), "#dfe4ee", t=0.54, mat=TIN, bevel=0.10).move(0, -0.03, 0)
        for i in range(3):
            a = -40 * s + 40 * s * i
            z = -1.75 - 0.18 * (i % 2)
            p.stick((s * (ro + ri) / 2 + (i - 1) * 0.26, -0.1, -1.55), (s * (ro + ri) / 2 + (i - 1) * 0.36, -0.1, z - 0.16), 0.035, "#ffe08a", 4, NEON)
    return p.group(m).turn(-24, "Y").move(0, 0, 0.15)


def it_crane():
    p = Piece(19)
    return crane(p, "#7feadb").size(1.25)


def it_crane_body():
    p = Piece(20)
    return crane(p, "#f7fffb", wings=False)


def it_crane_wing():
    p = Piece(21)
    p.poly([(-0.46, 0, 0), (0.02, 0, 0.05), (-0.34, 0, 1.75)], "#cfeee6", PAPER, both=True)
    return p.poly([(0.02, 0, 0.05), (0.50, 0, 0), (-0.34, 0, 1.75)], "#ffffff", PAPER, both=True)


def it_crane_gold():
    p = Piece(22)
    crane(p, "#ffb71e", FOIL).size(1.35)
    return p


def it_lantern():
    p = Piece(23)
    n = 16
    for j in range(7):
        a, b = j / 7, (j + 1) / 7
        ra, rb = 0.62 + 0.55 * math.sin(math.pi * (0.10 + 0.80 * a)), 0.62 + 0.55 * math.sin(math.pi * (0.10 + 0.80 * b))
        p.tube(ra, 2.5 / 7, mix("#ffb25a", "#ff7a4a", j / 6), n, r2=rb, mat=PULSE, open_=True).move(0, 0, -1.25 + 2.5 * a)
        p.wire([(math.cos(math.tau * i / 20) * rb, math.sin(math.tau * i / 20) * rb, -1.25 + 2.5 * b) for i in range(20)], 0.032, "#fff0d0", PAPER, closed=True, k=4)
    for z in (-1.40, 1.22):
        p.tube(0.74, 0.18, MINT, n, mat=PAPER).move(0, 0, z)
    p.wire([(0, 0, 1.4), (0, 0, 2.2)], 0.03, INK, PLASTIC, k=4)
    p.halo(0, 0.0, 2.3, "#ff9a4a", -0.9, 18, 0.55)
    for i in range(5):
        p.stick((-0.24 + 0.12 * i, -0.1, -1.4), (-0.30 + 0.15 * i, -0.1, -2.1), 0.028, MINT, 4, KNIT)
    return p


def it_bolt():
    p = Piece(24)
    o = [(0.35, 2.0), (-1.05, -0.15), (-0.18, -0.15), (-0.62, -1.95), (1.10, 0.42), (0.20, 0.42), (1.05, 2.0)]
    p.sheet(o, "#ffd23a", t=0.34, mat=CARD, bevel=0.09)
    p.sheet(shift(o, 0.0, 0.0, 0.70), "#fff3c0", t=0.10, mat=PAPER, bevel=0.03).move(0.0, -0.10, 0.0)
    p.neon(offset(o, 0.14)[::-1], RED, r=0.06, y=0.05, closed=True, glow=8)
    return p


def it_gear():
    p = Piece(25)
    p.sheet(cog(1.55, 11, 0.34), BRASS, t=0.32, mat=TIN, bevel=0.08, holes=[circle(0.34, 14)])
    p.sheet(circle(1.0, 26), shade(BRASS, 0.75), t=0.10, mat=TIN, bevel=0.04, holes=[circle(0.34, 14)]).move(0, -0.09, 0)
    for i in range(5):
        a = math.tau * i / 5
        p.bolt(math.cos(a) * 0.70, math.sin(a) * 0.70, 0.11, -0.10, COPPER)
    # the key
    p.stick((0, -0.9, 0), (0, 0.2, 0), 0.20, STEEL, 10, TIN)
    m = p.mark()
    for s in (-1, 1):
        p.sheet(circle(0.42, 18, s * 0.46, 0), RED, t=0.14, mat=PLASTIC, bevel=0.04, holes=[circle(0.18, 12, s * 0.46, 0)])
    p.sheet(rect(0.5, 0.26, 0, -0.13), RED, t=0.14, mat=PLASTIC, bevel=0.04)
    return p.group(m).move(0, -0.98, 0) and p.turn(28, "Y")


def it_comet():
    p = Piece(26)
    for i, (a, L, c) in enumerate(((196, 3.0, RED), (180, 3.4, "#ff8a3a"), (166, 3.1, GOLD), (208, 2.2, "#ff5a8a"), (154, 2.2, "#ffd98a"))):
        r = math.radians(a)
        d, n = (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))
        w = 0.30
        p.sheet([(0.6 + n[0] * w, 0.1 + n[1] * w), (0.6 + d[0] * L, 0.1 + d[1] * L), (0.6 - n[0] * w, 0.1 - n[1] * w)], c, t=0.06, mat=FOIL, bevel=0.0).move(0, 0.05 * i, 0)
    p.sheet(star(1.05, 0.55, 7, 0.75, 0.1), GOLD, t=0.20, mat=FOIL, bevel=0.06).move(0, -0.12, 0)
    p.ball(0.52, "#fff0c0", 14, 9, NEON).move(0.75, -0.28, 0.1)
    p.halo(0.75, 0.1, 1.9, "#ff9a3a", -0.85, 18, 0.9)
    return p


def it_punch():
    """A hole. Stars on the other side."""
    p = Piece(27)
    p.sheet(circle(1.86, 40), "#120a2c", t=0, mat=PLASTIC).move(0, 0.06, 0)
    for k in range(3):
        pts = []
        for i in range(22):
            a = math.tau * (i / 21 * 0.85 + k / 3)
            r = 0.18 + 1.55 * i / 21
            pts.append((math.cos(a) * r, math.sin(a) * r))
        p.neon(pts, ("#a45cff", "#6a4dff", "#ff5ad0")[k], r=0.045, y=0.0, glow=7)
    for i in range(16):
        a, r = p.rng.random() * math.tau, 0.3 + 1.4 * p.rng.random() ** 0.6
        p.sheet(star(0.10, 0.04, 4, math.cos(a) * r, math.sin(a) * r), "#fff6d8", t=0, mat=NEON).move(0, -0.02, 0)
    for i in range(9):
        a = math.tau * i / 9 + 0.2
        r = 2.55 + 0.35 * p.rng.random()
        p.sheet(circle(0.17, 12, math.cos(a) * r, math.sin(a) * r), (VIOLET_, WHITE, "#c79aff")[i % 3], t=0.05, mat=PAPER, bevel=0.015).move(0, -0.1, 0)
    return p


def it_parcel():
    p = Piece(28)
    m = p.mark()
    p.box(2.3, 1.6, 1.9, KRAFT).move(0, 0.85, 0)
    p.sheet(rect(2.3, 1.9), KRAFT, t=0.14, bevel=0.06, side_mat=PAPER)
    p.decal(rect(0.36, 1.9), VIOLET_, PAPER, y=-0.03)
    p.decal(rect(2.3, 0.36, 0, 0.78), VIOLET_, PAPER, y=-0.05)
    p.printed("stamp_moon", 0.75, 1.48, 0.72, -0.04, 6, KRAFT)
    p.printed("fragile", -0.70, 0.40, 0.44, -0.04, -5, KRAFT)
    ribbon_bow(p, 0, 2.1, 1.0, VIOLET_, -0.1)
    return p.group(m).turn(-10, "Y").move(0.1, 0, -1.15)


# --- secrets ---------------------------------------------------------------------------------------------------------------
def it_letter():
    """A torn piece of a page with a child's handwriting on it."""
    p = Piece(29)
    r = random.Random(4)
    o = []
    for a, b in (((-1.5, -1.05), (1.35, -1.2)), ((1.35, -1.2), (1.55, 1.05)), ((1.55, 1.05), (-1.35, 1.25)), ((-1.35, 1.25), (-1.5, -1.05))):
        for i in range(9):
            t = i / 9
            o.append((a[0] + (b[0] - a[0]) * t + r.uniform(-0.08, 0.08), a[1] + (b[1] - a[1]) * t + r.uniform(-0.08, 0.08)))
    p.sheet(o, "#fffdf4", t=0.05, mat=PAPER, bevel=0.0, edge_col="#ffffff")
    for k in range(4):
        z = 0.70 - 0.45 * k
        p.decal(rect(2.6, 0.03, 0, z - 0.17), "#9cc0ee", PAPER, y=-0.015)
        pts = []
        x = -1.15
        while x < (0.95 if k < 3 else 0.1):
            pts.append((x, z + r.uniform(-0.10, 0.13)))
            x += 0.10
        p.band(pts, 0.05, "#2b4a9a", y=-0.03, closed=False)
    p.decal(rect(0.03, 2.2, -1.12, -1.05), "#f08a9a", PAPER, y=-0.02)
    p.tape((0.4, 1.35), (1.75, 0.75), 0.42, "#c9a4ff", y=-0.05)
    return p.turn(-7, "Y")


def it_star():
    p = Piece(30)
    p.sheet(star(1.35, 0.62, 5), "#fff6d8", t=0.18, mat=PAPER, bevel=0.05)
    p.sheet(star(1.10, 0.50, 5), GOLD, t=0.14, mat=FOIL, bevel=0.05).move(0, -0.12, 0)
    p.neon(star(1.50, 0.72, 5)[::-1], "#ffe9a8", r=0.05, y=0.10, closed=True, glow=8)
    return p


def it_flag():
    """Cocktail stick with a pennant: your best throw. Stands on z = 0, room for a label between x 0.3 and 3.9, z 6.2 and 8.2."""
    p = Piece(31)
    p.stick((0, 0, -0.4), (0, 0, 8.5), 0.09, "#e2b26e", 8, WOOD)
    p.ball(0.24, RED, 12, 8, PLASTIC).move(0, 0, 8.65)
    o = [(0.05, 6.1), (4.5, 6.25), (3.95, 7.2), (4.5, 8.12), (0.05, 8.25)]
    p.sheet(o, BLUE, t=0.12, mat=DENIM, bevel=0.03).move(0, -0.06, 0)
    p.stitch(inset(o, 0.16), -0.10, WHITE, 0.20, 0.13, 0.045)
    p.sheet(circle(0.52, 18), "#c9a26a", t=0.16, mat=CORK, bevel=0.05).turn(90, "X").move(0, 0, 0.08)
    return p


def it_peg():
    """Where the letter came down before: a pin with a paper dot."""
    p = Piece(32)
    p.stick((0, 0, -0.2), (0, 0, 1.5), 0.045, STEEL, 6, TIN)
    p.sheet(circle(0.46, 20, 0, 1.62), WHITE, t=0.08, mat=PAPER, bevel=0.03).move(0, -0.05, 0)
    p.sheet(circle(0.34, 18, 0, 1.62), RED, t=0.05, mat=PAPER, bevel=0.02).move(0, -0.10, 0)
    return p


# --- charms (the compass is also out there in the world; all twelve are pictures in the logbook) -----------------------------
def ch_stamp():
    p = Piece(40)
    p.sheet(scallop(1.5, 28, 0.16, 4, 0, 0, sq=1.12), WHITE, t=0.10, mat=PAPER, bevel=0.03)
    p.decal(rect(2.0, 2.3, 0, -1.15), RED, PAPER, y=-0.02)
    p.sheet(shift(arrow(1.5, 1.1), 0, 0.1, 1, 180), WHITE, t=0.08, mat=PAPER, bevel=0.03).move(0, -0.10, 0)
    p.text("RETURN", 0.46, WHITE, 0.04, "BarlowCondensed-Bold", 0, -0.05, -0.95)
    return p.turn(8, "Y")


def ch_clover():
    p = Piece(41)
    p.wire([(0.1, 0.05, -0.2), (0.25, 0.05, -1.0), (0.75, 0.05, -1.7)], 0.09, "#1c8a56", KNIT)
    for i in range(4):
        a = 45 + 90 * i
        o = smooth([(0, 0), (0.62, 0.30), (0.80, 0.95), (0.36, 1.25), (0, 0.98), (-0.36, 1.25), (-0.80, 0.95), (-0.62, 0.30)], 2)
        p.sheet(o, ("#2fb46a", "#28a45e")[i % 2], t=0.16, mat=KNIT, bevel=0.04).turn(a, "Y")
        p.band([(0, 0.15), (0, 0.85)], 0.06, "#a6f0c4", y=-0.03, closed=False).turn(a, "Y")
    p.printed("button", 0, 0, 0.62, -0.05, 0, "#2fb46a")
    p.sheet(circle(0.28, 18), "#ffd36a", t=0.10, mat=PLASTIC, bevel=0.04, holes=[circle(0.05, 8, -0.1, 0), circle(0.05, 8, 0.1, 0)]).move(0, -0.12, 0)
    return p


def ch_feather():
    p = Piece(42)
    m = p.mark()
    o = smooth([(0, -1.7), (0.42, -0.9), (0.66, 0.2), (0.46, 1.2), (0, 1.85), (-0.40, 1.25), (-0.60, 0.2), (-0.36, -0.9)], 2)
    p.sheet(o, "#fff3df", t=0.10, mat=PAPER, bevel=0.04)
    for i in range(9):
        z = -1.0 + i * 0.27
        for s in (-1, 1):
            p.band([(0, z), (s * 0.42 * math.sin(math.pi * (i + 2) / 12), z + 0.30)], 0.04, "#8fd8cf", y=-0.03, closed=False)
    p.wire([(0, -0.05, -2.2), (0, -0.05, 1.6)], 0.055, "#3aa79a", PLASTIC, r2=0.02)
    return p.group(m).turn(34, "Y")


def ch_compass():
    p = Piece(43)
    p.sheet(circle(1.55, 34), BRASS, t=0.34, mat=TIN, bevel=0.10)
    p.sheet(circle(1.28, 32), CREAM, t=0.05, mat=PAPER, bevel=0.03).move(0, -0.06, 0)
    p.sheet(star(1.12, 0.24, 4), BLUE, t=0.06, mat=PAPER, bevel=0.02).move(0, -0.12, 0)
    p.sheet(star(0.70, 0.22, 4, a0=math.pi / 4), "#7fb0ee", t=0.04, mat=PAPER, bevel=0.02).move(0, -0.09, 0)
    p.sheet([(-0.17, 0), (0.17, 0), (0, 1.08)], RED, t=0.08, mat=PLASTIC, bevel=0.03).move(0, -0.20, 0).turn(38, "Y")
    p.sheet([(-0.17, 0), (0, -1.08), (0.17, 0)], WHITE, t=0.08, mat=PLASTIC, bevel=0.03).move(0, -0.20, 0).turn(38, "Y")
    p.bolt(0, 0, 0.12, -0.20, BRASS)
    p.wire(circle(0.26, 14, 0, 1.78), 0.08, BRASS, TIN, closed=True)
    return p


def ch_ticket():
    p = Piece(44)
    m = p.mark()
    o = [(-1.7, -0.95), (1.7, -0.95)] + arc(0.26, 270, 90, 8, 1.7, 0.0)[::-1][0:0] + [(1.7, -0.28)] + [(1.7 - 0.26 * math.sin(math.pi * i / 8), -0.28 + 0.56 * i / 8) for i in range(1, 8)] + [(1.7, 0.28), (1.7, 0.95), (-1.7, 0.95), (-1.7, 0.28)] + [(-1.7 + 0.26 * math.sin(math.pi * i / 8), 0.28 - 0.56 * i / 8) for i in range(1, 8)] + [(-1.7, -0.28)]
    p.sheet(o, "#ff9d4a", t=0.12, mat=CARD, bevel=0.03, side_mat=PAPER)
    p.band(rect(2.7, 1.46, 0, -0.73), 0.05, INK, y=-0.02)
    p.text("ADMIT ONE", 0.62, INK, 0.03, "BarlowCondensed-Bold", 0, -0.04, 0.02)
    p.text("4:15  TAPE TRAIN", 0.36, INK, 0.03, "BarlowCondensed-Bold", 0, -0.04, -0.52)
    p.sheet(circle(0.11, 10, 1.05, 0.55), INK, t=0, mat=PLASTIC).move(0, -0.03, 0)
    return p.group(m).turn(-14, "Y")


def ch_whisker():
    p = Piece(45)
    p.sheet(smooth([(-1.25, -0.9), (1.25, -0.9), (1.45, 0.2), (1.25, 1.5), (0.62, 0.95), (-0.62, 0.95), (-1.25, 1.5), (-1.45, 0.2)], 1), "#3b3550", t=0.20, mat=KNIT, bevel=0.05)
    for s in (-1, 1):
        p.sheet([(s * 0.70, 0.92), (s * 1.22, 1.32), (s * 1.12, 0.52)][::s], "#f08a9a", t=0, mat=KNIT).move(0, -0.03, 0)
        p.eye(s * 0.55, 0.22, 0.30, -0.02, iris="#9be23a")
        for k in range(3):
            p.wire([(s * 0.35, -0.10, -0.28 - 0.05 * k), (s * 1.2, -0.25, -0.12 - 0.22 * k), (s * 1.95, -0.2, 0.05 - 0.34 * k)], 0.03, WHITE, PLASTIC, k=4, r2=0.01)
    p.sheet([(-0.16, -0.16), (0.16, -0.16), (0, -0.36)][::-1], "#f08a9a", t=0.06, mat=PLASTIC, bevel=0.02).move(0, -0.08, 0)
    return p


def ch_matchbook():
    p = Piece(46)
    m = p.mark()
    p.sheet(rect(2.3, 1.5, 0, -1.4), RED, t=0.22, mat=PAPER, bevel=0.04)
    p.decal(rect(2.3, 0.26, 0, -1.34), "#4a3038", CORK, y=-0.02)
    p.printed("matchbox", 0, -0.45, 0.92, -0.03, 0, RED)
    for i in range(7):
        x = -0.90 + 0.30 * i
        p.sheet(rect(0.17, 1.5, x, 0.05), "#ecd3a4", t=0.08, mat=WOOD, bevel=0.02).move(0, 0.10, 0)
        p.ball(0.145, RED if i != 3 else "#ffd27a", 8, 6, PLASTIC if i != 3 else NEON, squash=1.35).move(x, 0.12, 1.62)
    p.halo(0.0, 1.8, 0.95, "#ffa63a", -0.1, 14, 0.9)
    return p.group(m).turn(7, "Y")


def ch_shell():
    p = Piece(47)
    n = 9
    for i in range(n):
        a0, a1 = math.radians(158 - 136 * i / n), math.radians(158 - 136 * (i + 1) / n)
        am = (a0 + a1) / 2
        p.poly([(0, 0, -1.25), (math.cos(a0) * 1.75, 0.10, -0.55 + math.sin(a0) * 1.95), (math.cos(am) * 1.85, -0.34, -0.55 + math.sin(am) * 2.08)], shade("#ffb7a0", 0.86), PAPER)
        p.poly([(0, 0, -1.25), (math.cos(am) * 1.85, -0.34, -0.55 + math.sin(am) * 2.08), (math.cos(a1) * 1.75, 0.10, -0.55 + math.sin(a1) * 1.95)], "#ffd9c4", PAPER)
    p.sheet(smooth([(-0.62, -1.60), (0.62, -1.60), (0.42, -1.0), (-0.42, -1.0)], 1), "#ffc7b0", t=0.24, mat=PAPER, bevel=0.06).move(0, -0.16, 0)
    p.ball(0.24, "#f4fbff", 12, 8, FOIL).move(0, -0.34, -1.12)
    return p


def ch_spout():
    p = Piece(48)
    p.sheet(smooth([(-1.7, -0.9), (-0.9, -1.45), (0.8, -1.45), (1.65, -0.8), (1.55, 0.05), (0.8, 0.42), (-0.4, 0.30), (-1.15, -0.25), (-1.5, 0.45), (-2.05, 0.75), (-2.0, 0.1), (-1.75, -0.3)], 2), "#2c7be0", t=0.30, mat=CARD, bevel=0.07)
    p.sheet(smooth([(-0.7, -1.40), (0.8, -1.40), (1.55, -0.80), (0.9, -0.62), (-0.3, -0.85)], 1), "#dff1ff", t=0.10, mat=PAPER, bevel=0.03).move(0, -0.08, 0)
    p.eye(0.85, -0.18, 0.20, -0.04, iris="#1b2a49")
    for s in (-1, 1):
        curl(p, 0.55, 0.45, 0.05, 0.42, 1.2, 1, "#9fe6ff", 0.09, 0.25).turn(0, "Y")
        if s < 0:
            p.size(-1, 1, 1, (0.55, 0, 0))
            bmesh.ops.reverse_faces(p.bm, faces=list({f for v in p.last for f in v.link_faces}))
    p.wire([(0.55, -0.1, 0.4), (0.55, -0.1, 1.1)], 0.07, "#9fe6ff", PAPER)
    return p


def ch_eraser():
    p = Piece(49)
    m = p.mark()
    p.sheet([(-1.7, -0.7), (0.9, -0.7), (1.7, 0.7), (-0.9, 0.7)], "#f08a9a", t=0.7, mat=PLASTIC, bevel=0.10)
    p.sheet([(-1.75, -0.72), (-0.1, -0.72), (0.70, 0.72), (-0.95, 0.72)], BLUE, t=0.76, mat=PAPER, bevel=0.04).move(0, -0.04, 0)
    p.band([(-0.35, -0.72), (0.45, 0.72)], 0.12, WHITE, y=-0.06, closed=False)
    p.text("ERASER", 0.46, WHITE, 0.03, "BarlowCondensed-Bold", -0.62, -0.08, -0.18)
    for i in range(5):
        p.ball(0.07 + 0.03 * (i % 2), "#f08a9a", 6, 4, PLASTIC).move(1.35 + 0.16 * i, -0.1, -0.95 - 0.10 * (i % 3))
    return p.group(m).turn(-9, "Y")


def ch_rose():
    p = Piece(50)
    p.wire([(0.0, 0.05, 0.0), (-0.08, 0.05, -0.9), (0.10, 0.05, -1.9)], 0.08, "#1c8a56", PLASTIC)
    for x, z, a in ((0.38, -1.05, -50), (-0.42, -1.35, 52)):
        p.sheet(shift(smooth([(0, -0.5), (0.26, 0), (0, 0.55), (-0.26, 0)], 2), x, z, 1, a), "#2fb46a", t=0.07, mat=KNIT, bevel=0.02)
    pts = []
    for i in range(70):
        t = i / 69
        a = t * math.tau * 3.6
        r = 0.10 + 1.10 * t ** 0.85
        pts.append((math.cos(a) * r * (1 + 0.06 * math.sin(a * 2.3)), 0.75 + math.sin(a) * r * 0.92))
    p.sheet(circle(1.15, 26, 0, 0.75, sq=0.94), "#a3152e", t=0.12, mat=PAPER, bevel=0.03).move(0, 0.12, 0)
    p.strip(pts, 0.55, "#ff3b56", 0.10, PAPER, y=-0.45)
    return p


def ch_pebble():
    p = Piece(51)
    p.ball(1.35, "#d9dbe6", 20, 13, PAPER, squash=0.86)
    r = random.Random(5)
    for v in p.last:
        k = 1 + 0.07 * math.sin(v.co.x * 3.1 + 1) * math.sin(v.co.z * 2.7) + 0.03 * math.sin(v.co.x * 7 + v.co.z * 5)
        v.co *= k
    for x, z, s in ((-0.45, 0.35, 0.34), (0.45, -0.25, 0.26), (0.30, 0.62, 0.17), (-0.35, -0.55, 0.20), (0.82, 0.28, 0.13)):
        y = -math.sqrt(max(0.0, 1.35 ** 2 - x * x - (z / 0.86) ** 2)) - 0.02
        p.sheet(circle(s, 16, x, z), "#aeb2c6", t=0.05, mat=PAPER, bevel=0.03).move(0, y, 0)
    p.halo(0, 0, 2.2, "#cfe0ff", 0.4, 20, 0.35)
    return p


# --- glued to the plane. 1 cm of paper = 0.0735 m -----------------------------------------------------------------------------
CM = 0.0735


def _clip_path(l, w, x=0.0, z=0.0):
    r1, r2, r3 = w * 0.5, w * 0.36, w * 0.40
    pts = [(x - l * 0.18, z + r2 * 0.9), (x + l * 0.42, z + r2 * 0.9)]
    pts += [(x + l * 0.42 + math.sin(math.pi * i / 8) * r2, z + math.cos(math.pi * i / 8) * r2 * 0.9) for i in range(1, 9)]
    pts += [(x - l * 0.40, z - r2 * 0.9)]
    pts += [(x - l * 0.40 - math.sin(math.pi * i / 8) * r1, z + 0.05 * w - math.cos(math.pi * i / 8) * r1) for i in range(1, 9)]
    pts += [(x + l * 0.34, z + r1 + 0.05 * w)]
    return pts


def pt_clip():
    p = Piece(60)
    return p.wire(_clip_path(3.4 * CM, 1.0 * CM), 0.07 * CM * 1.6, "#e9edf5", TIN, k=6)


def pt_eraser():
    p = Piece(61)
    p.sheet([(-1.7 * CM, -0.75 * CM), (0.7 * CM, -0.55 * CM), (1.1 * CM, 0.0), (0.7 * CM, 0.55 * CM), (-1.7 * CM, 0.75 * CM)], "#f08a9a", t=1.1 * CM, mat=PLASTIC, bevel=0.22 * CM).move(0, -0.55 * CM, 0)
    return p.sheet(rect(0.8 * CM, 1.56 * CM, -1.25 * CM, -0.78 * CM), BLUE, t=1.2 * CM, mat=PAPER, bevel=0.05 * CM).move(0, -0.60 * CM, 0)


def pt_band():
    p = Piece(62)
    pts = []
    for i in range(26):
        a = math.tau * i / 26
        pts.append((math.cos(a) * 4.2 * CM, -0.35 * CM * math.sin(a) - 0.1 * CM, math.sin(a) * 1.25 * CM + 0.16 * CM * math.sin(a * 3)))
    p.wire(pts, 0.16 * CM, "#ff8a4a", PLASTIC, closed=True, k=6)
    return p


def pt_nib():
    p = Piece(63)
    p.sheet([(1.9 * CM, 0), (0.6 * CM, 0.62 * CM), (-1.1 * CM, 0.52 * CM), (-1.1 * CM, -0.52 * CM), (0.6 * CM, -0.62 * CM)], "#ffc53a", t=0.3 * CM, mat=FOIL, bevel=0.10 * CM)
    p.sheet(circle(0.16 * CM, 10, 0.35 * CM, 0), INK, t=0, mat=PLASTIC).move(0, -0.02 * CM, 0)
    return p.band([(0.35 * CM, 0), (1.8 * CM, 0)], 0.07 * CM, INK, y=-0.03 * CM, closed=False)


def pt_match():
    """Match rocket: burns at the back, fins of card."""
    p = Piece(64)
    m = p.mark()
    p.tube(0.62 * CM, 5.4 * CM, "#ecd3a4", 10, mat=WOOD)
    p.tube(0.66 * CM, 1.3 * CM, "#dfe4ee", 10, mat=FOIL, open_=True).move(0, 0, 0.1 * CM)
    p.ball(0.92 * CM, RED, 10, 7, PLASTIC, squash=1.25).move(0, 0, 5.6 * CM)
    p.group(m).turn(90, "Y")
    p.move(-2.7 * CM, 0, 0)
    for s in (-1, 1):
        p.sheet([(-2.7 * CM, s * 0.5 * CM), (-1.2 * CM, s * 0.5 * CM), (-2.9 * CM, s * 1.6 * CM)][::s], RED, t=0.14 * CM, mat=PAPER, bevel=0.0)
    return p


def pt_gyro():
    p = Piece(65)
    r = 1.35 * CM
    p.wire([(math.cos(math.tau * i / 22) * r, 0, math.sin(math.tau * i / 22) * r) for i in range(22)], 0.13 * CM, BRASS, TIN, closed=True, k=6)
    p.wire([(math.cos(math.tau * i / 22) * r * 0.9, math.sin(math.tau * i / 22) * r * 0.9, 0) for i in range(22)], 0.10 * CM, "#ffd98a", TIN, closed=True, k=6)
    p.stick((0, 0, -r * 1.25), (0, 0, r * 1.25), 0.09 * CM, STEEL, 6, TIN)
    return p.disc(r * 0.68, 0.32 * CM, COPPER, 18, TIN).turn(74, "X").move(0, 0, 0.1 * CM)


def pt_sail():
    p = Piece(66)
    p.stick((0, 0, 0), (0, 0, 6.2 * CM), 0.10 * CM, "#e9edf5", 6, TIN)
    for i, (a, b) in enumerate((((-3.6, 0.9), (-2.4, 3.4)), ((-2.4, 3.4), (-0.2, 6.0)))):
        p.poly([(0, -0.02, (0.6 if i == 0 else 3.0) * CM), (a[0] * CM, 0.10, a[1] * CM), (b[0] * CM, 0.12, b[1] * CM), (0, -0.02, (3.0 if i == 0 else 6.0) * CM)], ("#cfe0ff", "#a9c4ff")[i], FOIL, both=True)
    return p.sheet(star(0.75 * CM, 0.33 * CM, 5, -1.25 * CM, 3.2 * CM), GOLD, t=0.05 * CM, mat=FOIL, bevel=0.0).move(0, -0.03, 0)


def pt_crane():
    p = Piece(67)
    return crane(p, "#ffffff").size(0.13)


# --- pictures for the shop: one for every upgrade ---------------------------------------------------------------------------------
def dart(p, s=1.0, color="#fffdf6", stripes=True):
    """The letter, folded, seen from above at an angle: for icons only."""
    m = p.mark()
    n = (2.1, -0.1, 0.55)
    p.poly([n, (-1.9, -1.35, -0.55), (-1.65, -0.18, -0.12)], color, PAPER)
    p.poly([n, (-1.65, -0.18, -0.12), (-1.85, 0.0, -0.72)], shade(color, 0.72), PAPER)
    p.poly([n, (-1.65, -0.10, -0.12), (-1.55, 1.25, 0.92)], shade(color, 0.90), PAPER)
    if stripes:
        for k in range(5):
            a, b = 0.12 + 0.17 * k, 0.20 + 0.17 * k
            A, B = Vector(n), Vector((-1.9, -1.35, -0.55))
            u, v = A.lerp(B, a), A.lerp(B, b)
            w = (Vector((-1.65, -0.18, -0.12)) - B).normalized() * 0.16
            p.poly([u + Vector((0, -0.02, 0.0)), v + Vector((0, -0.02, 0.0)), v + w * (0.4 + b) + Vector((0, -0.02, 0)), u + w * (0.4 + a) + Vector((0, -0.02, 0))], (RED, BLUE)[k % 2], PAPER)
    p.group(m)
    return p.size(s)


def ic_arm():
    """A cardboard arm, wound up."""
    p = Piece(80)
    m = p.mark()
    p.sheet(rrect(2.5, 0.95, 0.42, 0, -0.47), KRAFT, t=0.55, bevel=0.10).turn(62, "Y").move(-0.95, 0, -0.75)
    p.sheet(rrect(2.3, 0.80, 0.36, 0, -0.40), shade(KRAFT, 1.08), t=0.50, bevel=0.10).turn(-38, "Y").move(-0.55, -0.35, 0.95)
    p.bolt(-1.38, 0.32, 0.30, -0.40, BRASS)
    h = smooth([(-0.55, -0.45), (0.35, -0.55), (0.75, -0.1), (0.72, 0.55), (0.1, 0.72), (-0.5, 0.45)], 2)
    p.sheet(h, RED, t=0.5, mat=KNIT, bevel=0.10).move(0.62, -0.45, 1.68)
    p.stitch(shift(offset(h, -0.13), 0.62, 1.68), -0.48, WHITE, 0.16, 0.12, 0.05)
    p.sheet(shift(smooth([(-0.2, -0.1), (0.35, -0.16), (0.42, 0.14), (-0.1, 0.24)], 1), 1.18, 2.22, 1, 30), shade(RED, 0.88), t=0.3, mat=KNIT, bevel=0.06).move(0, -0.55, 0)
    dart(p, 0.62).turn(-18, "Y").move(1.35, -0.75, 2.62)
    p.group(m).move(-0.2, 0, -0.85)
    for i in range(3):
        p.wire([(math.cos(math.radians(a)) * (2.35 - 0.0 * i) + 0.0, 0.2, math.sin(math.radians(a)) * 2.2 - 0.2 - 0.30 * i) for a in range(128 + 8 * i, 168 - 4 * i, 8)], 0.05, WHITE, PAPER, k=4)
    return p


def ic_crease():
    """A sheet, a sharp fold, a ruler pressing it."""
    p = Piece(81)
    p.poly([(-1.9, 0.15, -1.3), (0.0, -0.35, -1.5), (0.0, -0.35, 1.5), (-1.9, 0.15, 1.7)], "#fffdf6", PAPER)
    p.poly([(0.0, -0.35, -1.5), (1.9, 0.25, -1.1), (1.9, 0.25, 1.9), (0.0, -0.35, 1.5)], "#d9e6fb", PAPER)
    for k in range(6):
        p.band([(0.0, -1.35 + 0.5 * k), (0.0, -1.10 + 0.5 * k)], 0.08, BLUE, y=-0.37, closed=False)
    m = p.mark()
    p.sheet(rect(0.72, 3.9, 0, -1.95), "#f3c45a", t=0.16, mat=WOOD, bevel=0.04, turned=True)
    for k in range(15):
        w = 0.34 if k % 5 == 0 else 0.20
        p.decal(rect(w, 0.045, 0.36 - w / 2, -1.75 + 0.25 * k), INK, PAPER, y=-0.02)
    return p.group(m).turn(24, "Y").move(0.95, -0.62, 0.0)


def ic_steer():
    """Four keys."""
    p = Piece(82)
    for ch, x, z, c in (("W", 0, 0.68, RED), ("A", -1.3, -0.68, WHITE), ("S", 0, -0.68, RED), ("D", 1.3, -0.68, WHITE)):
        m = p.mark()
        p.sheet(rrect(1.22, 1.22, 0.24, 0, -0.61), shade(c, 0.72), t=0.5, mat=PLASTIC, bevel=0.06)
        p.sheet(rrect(0.98, 0.98, 0.22, 0, -0.44), c, t=0.22, mat=PLASTIC, bevel=0.07).move(0, -0.20, 0)
        p.text(ch, 0.92, WHITE if c == RED else INK, 0.03, "BarlowCondensed-Bold", 0, -0.225, -0.24)
        p.group(m).move(x, 0, z)
    return p


def ic_foil():
    p = Piece(83)
    q = it_coin_foil()
    for x, z, s, r, y in ((-0.75, -0.55, 1.25, 26, 0.2), (0.80, -0.35, 1.35, -20, 0.05), (0.0, 0.85, 1.5, 8, -0.2)):
        p.add(q, x, y, z, s, rz=r)
    return p


def ic_wax():
    p = Piece(84)
    p.tube(0.70, 2.3, "#fff0d2", 18, mat=PLASTIC).move(0, 0, -1.7)
    for i, (a, l) in enumerate(((200, 0.9), (235, 1.4), (270, 0.7), (300, 1.15), (335, 0.6))):
        x, y = math.cos(math.radians(a)) * 0.70, math.sin(math.radians(a)) * 0.70
        p.stick((x, y, 0.6), (x, y, 0.6 - l), 0.14, "#fff8e8", 7, PLASTIC)
        p.ball(0.17, "#fff8e8", 8, 5, PLASTIC).move(x, y, 0.6 - l)
    p.wire([(0, 0, 0.55), (0.03, 0, 0.95)], 0.05, INK, KNIT)
    p.sheet(smooth([(0, 0.75), (0.36, 1.20), (0.16, 1.75), (0, 2.15), (-0.20, 1.70), (-0.36, 1.20)], 2), "#ffb03a", t=0.12, mat=NEON, bevel=0.0)
    p.sheet(smooth([(0, 0.85), (0.17, 1.15), (0, 1.55), (-0.17, 1.15)], 2), "#fff0c0", t=0.05, mat=NEON, bevel=0.0).move(0, -0.08, 0)
    p.halo(0, 1.35, 1.6, "#ff9a3a", -0.3, 18, 0.8)
    p.sheet(circle(1.15, 26, 0, 0, sq=0.30), BLUE, t=0.12, mat=TIN, bevel=0.04).move(0, 0.2, -1.75)
    return p


def ic_band():
    p = Piece(85)
    r = random.Random(8)
    cols = ("#ff8a4a", RED, "#ffd36a", "#2fb5a5", "#f08a9a", BLUE)
    for i in range(11):
        n = Vector((r.uniform(-1, 1), r.uniform(-1, 0.4), r.uniform(-1, 1))).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        k = 1.20 + 0.035 * i
        p.wire([u * math.cos(math.tau * j / 26) * k + v * math.sin(math.tau * j / 26) * k for j in range(26)], 0.13, cols[i % 6], PLASTIC, closed=True, k=6)
    p.ball(1.12, "#a3452a", 16, 10, PLASTIC)
    p.wire([(0.7, -0.6, 1.2), (1.35, -0.6, 1.75), (1.85, -0.6, 1.5), (1.65, -0.6, 0.9), (1.05, -0.7, 0.7)], 0.10, RED, PLASTIC)
    return p


def ic_clip():
    p = Piece(86)
    p.wire(_clip_path(3.6, 1.35), 0.13, "#ffc53a", TIN, k=8).turn(-38, "Y")
    q = it_coin_foil()
    p.add(q, 1.25, -0.3, 1.0, 0.95, rz=-20)
    p.add(q, -1.35, -0.2, -0.95, 0.8, rz=24)
    return p


def ic_eraser():
    return ch_eraser()


def ic_press():
    p = Piece(87)
    m = p.mark()
    p.tube(0.80, 3.4, "#f3ead3", 18, mat=NEWS, scale=1.2, lid="#d9ccb0").turn(90, "Y").move(-1.7, 0, 0)
    p.tube(0.83, 0.5, RED, 18, mat=PLASTIC, open_=True).turn(90, "Y").move(-0.25, 0, 0)
    p.wire([(1.72, math.cos(a) * r, math.sin(a) * r) for a, r in [(i * 0.55, 0.12 + 0.034 * i) for i in range(20)]], 0.03, "#8a7a5a", PAPER, k=4)
    p.group(m).turn(24, "Y")
    p.sheet(star(0.95, 0.60, 12, 0.95, 1.05), GOLD, t=0.14, mat=PAPER, bevel=0.04).move(0, -0.95, 0)
    p.text("x2", 0.80, INK, 0.04, "Shrikhand-Regular", 0.95, -1.0, 0.78)
    return p


def ic_wings():
    p = Piece(88)
    dart(p, 1.0).move(0, 0, 0)
    for s in (-1, 1):
        y, z = (-1.35, -0.55) if s < 0 else (1.25, 0.92)
        p.poly([(-1.9 if s < 0 else -1.55, y, z), (-0.2, y * 0.62, z * 0.62 + 0.10), (-1.0, y * 1.35, z * 1.25), (-2.2, y * 1.45, z * 1.35)], "#7fb0ee", PAPER)
    return p.size(1.05).move(0.1, 0, 0)


def ic_scoop():
    """A hand fan, open."""
    p = Piece(89)
    n = 11
    for i in range(n):
        a0, a1 = math.radians(160 - 140 * i / n), math.radians(160 - 140 * (i + 1) / n)
        am = (a0 + a1) / 2
        c = (MINT, "#dffcf4")[i % 2]
        P = lambda a, r, y: (math.cos(a) * r, y, -1.35 + math.sin(a) * r)
        p.poly([P(a0, 1.15, 0.05), P(a0, 3.0, 0.10), P(am, 3.05, -0.16), P(am, 1.15, -0.05)], shade(c, 0.82), PAPER)
        p.poly([P(am, 1.15, -0.05), P(am, 3.05, -0.16), P(a1, 3.0, 0.10), P(a1, 1.15, 0.05)], c, PAPER)
        p.stick(P(am, 0.0, 0.05), P(am, 1.25, -0.02), 0.06, "#c98f4e", 5, WOOD)
    p.bolt(0, -1.35, 0.17, -0.02, BRASS)
    return p.move(0, 0, -0.05)


def ic_crane():
    p = Piece(90)
    return crane(p, "#7feadb").size(1.35).move(0, 0, -0.35)


def ic_ink():
    p = Piece(91)
    p.sheet(smooth([(-1.25, -1.6), (1.25, -1.6), (1.35, -0.2), (0.75, 0.35), (-0.75, 0.35), (-1.35, -0.2)], 1), "#26304f", t=0.8, mat=PLASTIC, bevel=0.12)
    p.sheet(rrect(1.7, 0.85, 0.12, 0, -1.25), "#fff0d2", t=0.06, mat=PAPER, bevel=0.02).move(0, -0.06, 0)
    p.sheet(star(0.32, 0.14, 5, 0, -0.83), GOLD, t=0.04, mat=FOIL, bevel=0.01).move(0, -0.10, 0)
    p.sheet(rrect(1.0, 0.42, 0.08, 0, 0.32), GOLD, t=0.7, mat=FOIL, bevel=0.06)
    for x, z, s in ((0.95, 1.25, 0.34), (0.35, 1.75, 0.22), (1.45, 0.75, 0.18)):
        p.ball(s, "#ffc53a", 12, 8, FOIL).move(x, -0.2, z)
    m = p.mark()
    p.sheet([(0, -0.9), (0.30, -0.15), (0.22, 0.6), (-0.22, 0.6), (-0.30, -0.15)][::1], "#ffc53a", t=0.16, mat=FOIL, bevel=0.05)
    p.stick((0, 0.08, 0.5), (0, 0.08, 2.0), 0.16, RED, 8, PLASTIC, r2=0.10)
    p.group(m).turn(-32, "Y").move(-0.55, -0.25, 1.15)
    return p


def ic_rocket():
    p = Piece(92)
    m = p.mark()
    p.tube(0.42, 2.7, "#ecd3a4", 12, mat=WOOD).move(0, 0, -1.2)
    p.ball(0.64, RED, 14, 9, PLASTIC, squash=1.2).move(0, 0, 1.75)
    p.tube(0.46, 0.7, "#dfe4ee", 12, mat=FOIL, open_=True).move(0, 0, -1.2)
    for s in (-1, 1):
        p.sheet([(s * 0.38, -1.1), (s * 0.38, -0.2), (s * 1.10, -1.5)][::-s], RED, t=0.14, mat=PAPER, bevel=0.04)
    p.sheet([(-0.13, -1.3), (0.13, -1.3), (0.13, -0.4), (-0.13, -0.4)], shade(RED, 0.8), t=0.1, mat=PAPER, bevel=0.0).move(0, -0.55, 0)
    p.sheet(smooth([(0, -1.2), (0.40, -1.55), (0.22, -2.1), (0, -2.75), (-0.22, -2.1), (-0.40, -1.55)][::-1], 2), "#ffb03a", t=0.10, mat=NEON, bevel=0.0)
    p.sheet(smooth([(0, -1.25), (0.20, -1.55), (0, -2.1), (-0.20, -1.55)][::-1], 2), "#fff0c0", t=0.05, mat=NEON, bevel=0.0).move(0, -0.08, 0)
    p.halo(0, -1.85, 1.5, "#ff8a2a", -0.2, 18, 0.9)
    return p.group(m).turn(38, "Y").move(0.05, 0, 0.2)


def ic_gyro():
    p = Piece(93)
    for r, a, b, c in ((1.65, 0, 0, BRASS), (1.45, 62, 18, "#ffd98a"), (1.25, -28, 70, COPPER)):
        p.wire(circle(r, 34), 0.11, c, TIN, closed=True, k=7).turn(a, "Z").turn(b, "X")
    p.stick((0, 0, -1.95), (0, 0, 1.95), 0.10, STEEL, 8, TIN).turn(16, "Y")
    p.disc(0.92, 0.30, COPPER, 28, TIN).turn(68, "X").turn(16, "Y")
    p.ball(0.24, RED, 10, 7, PLASTIC).move(0, 0, 0)
    return p


def ic_sail():
    p = Piece(94)
    p.stick((0.1, 0, -1.9), (0.1, 0, 2.1), 0.09, "#e9edf5", 8, TIN)
    for i, (a, b, c, d) in enumerate((((0.1, 1.95), (-0.35, 0.65), (-1.55, 0.35), (-0.9, 1.45)), ((0.1, 0.6), (-0.3, -0.85), (-2.0, -1.15), (-1.5, 0.25)), ((0.2, 1.8), (1.75, -0.9), (0.2, -0.9), (0.2, 0.4)))):
        p.poly([(a[0], -0.05, a[1]), (b[0], -0.05, b[1]), (c[0], -0.40, c[1]), (d[0], -0.40, d[1])], ("#cfe0ff", "#a9c4ff", "#ffe0a0")[i], FOIL)
    p.sheet(star(0.36, 0.16, 5, -0.95, -0.40), GOLD, t=0.05, mat=FOIL, bevel=0.0).move(0, -0.40, 0)
    p.sheet(smooth([(-1.5, -1.35), (1.6, -1.35), (1.2, -2.0), (-1.1, -2.0)][::-1], 1), KRAFT, t=0.5, bevel=0.08)
    return p


def ic_comet():
    return it_comet().move(0.75, 0, -0.1)


# --- wild cranes and fortunes ------------------------------------------------------------------------------------------
def bird(p, paper="#a8a8a8", light="#d2d2d2", dots="#ffffff", mat=PAPER, strips=7, wings=True):
    """A crane folded from washi, flying right, its wings flat out to either side in thin strips so that they can bend."""
    d = shade(paper, 0.78)

    def put(vs, color, out, both=False):
        p.poly(vs, color, mat, both=both)
        if not both:
            for f in {g for v in p.last for g in v.link_faces}:
                f.normal_update()
                if f.normal.dot(Vector(out)) < 0:
                    f.normal_flip()

    for s in (-1, 1):
        o = lambda x, y, z: (x, y * s, z)
        up, low = (0, s, 0.8), (0, s, -0.6)
        side_ = (0, s, 0.1)
        ridge, keel = o(0.0, 0.04, 0.30), o(0.02, 0.02, -0.46)
        B, C, S = o(-0.56, 0.03, 0.06), o(0.60, 0.03, 0.06), o(0.0, 0.17, 0.10)
        put((B, keel, S), d, low)
        put((keel, C, S), paper, low)
        put((B, S, ridge), light, up)
        put((S, C, ridge), light, up)
        # neck, head and tail
        N0, N1, H0, H1 = o(0.44, 0.07, 0.10), o(0.80, 0.04, 0.12), o(1.22, 0.035, 1.02), o(1.33, 0.02, 0.90)
        put((N0, N1, H1, H0), paper, side_)
        put((H0, o(1.16, 0.045, 0.82), o(1.40, 0.03, 0.86), o(1.78, 0.0, 0.66)), light, side_)
        put((o(1.62, 0.014, 0.735), o(1.60, 0.014, 0.785), o(1.82, 0.0, 0.645)), "#ff8a5c", side_)
        put([o(1.315 + 0.045 * math.cos(math.tau * i / 8), 0.055, 0.895 + 0.045 * math.sin(math.tau * i / 8)) for i in range(8)], INK, side_)
        put((o(-0.42, 0.07, 0.10), o(-1.62, 0.015, 1.06), o(-0.84, 0.03, 0.12)), d, side_)
        put((o(-0.42, 0.07, 0.10), o(-0.20, 0.05, 0.27), o(-1.62, 0.015, 1.06)), paper, side_)
        if not wings:
            continue
        # the wing, one crease along its middle
        y0, y1 = 0.12, 2.0
        rows = []
        for k in range(strips + 1):
            t = k / strips
            y = y0 + (y1 - y0) * t
            w = 1 - t * 0.93
            x = -0.02 - 0.42 * t ** 1.3
            rows.append((o(x - 0.52 * w, y, 0.17 - 0.035 * w), o(x + 0.02, y, 0.17 + 0.05 * w), o(x + 0.54 * w, y, 0.17 - 0.035 * w)))
        for k in range(strips):
            a, b = rows[k], rows[k + 1]
            tip = k >= strips - 2
            for u in (0.0, -0.014):                                     # upper and lower face of the paper
                L = lambda v: (v[0], v[1], v[2] + u)
                out = (0, 0, 1) if u == 0.0 else (0, 0, -1)
                put((L(a[0]), L(b[0]), L(b[1]), L(a[1])), dots if tip else paper, out)
                put((L(a[1]), L(b[1]), L(b[2]), L(a[2])), dots if tip else light, out)
            if k < strips - 2:                                          # printed dots
                w = 1 - (k + 0.5) / strips * 0.93
                mid = [(a[1][i] + b[1][i]) / 2 for i in range(3)]
                r = 0.085 * (0.5 + 0.5 * w)
                for c in (0.27, -0.25):
                    for u, out in ((0.016, (0, 0, 1)), (-0.030, (0, 0, -1))):
                        put([(mid[0] + c * w + r * math.cos(math.tau * i / 8), mid[1] + r * math.sin(math.tau * i / 8), mid[2] - 0.085 * w * abs(c) / 0.52 + u) for i in range(8)], dots, out)
    p.last = list(p.bm.verts)
    return p


def it_bird():
    """In greys: the game gives every bird a paper of its own."""
    return bird(Piece(100))


def ic_bird():
    """The money of the house: a white crane with violet dots."""
    p = Piece(101)
    bird(p, "#f3eeff", "#ffffff", "#9a5cf0")
    p.warp(lambda x, y, z: (x, (0.12 + (abs(y) - 0.12) * 0.62) * (1 if y > 0 else -1), z + (abs(y) - 0.12) * 0.80) if abs(y) > 0.12 else (x, y, z))
    return p


def ch_whistle():
    """A bird whistle, turned from wood, with a red ribbon. Blow, and they all come."""
    p = Piece(102)
    m = p.mark()
    p.sheet(smooth([(-1.55, 0.10), (-0.9, -0.62), (0.2, -0.85), (1.05, -0.45), (1.25, 0.25), (0.95, 0.80), (0.35, 0.62), (-0.35, 0.28), (-1.0, 0.42), (-1.9, 0.95), (-2.05, 0.62)], 2), "#e6b878", t=0.55, mat=WOOD, bevel=0.14)
    p.sheet(smooth([(0.95, 0.62), (1.25, 0.25), (2.0, 0.38), (1.95, 0.62)], 1), RED, t=0.42, mat=PLASTIC, bevel=0.10).move(0, -0.02, 0)
    p.sheet(circle(0.24, 18, -0.10, -0.18), "#3a1c10", t=0.05, mat=PLASTIC, bevel=0.0).move(0, -0.04, 0)
    p.band(circle(0.34, 20, -0.10, -0.18), 0.07, RED, y=-0.05)
    for x, z in ((-0.72, -0.20), (0.46, -0.42)):
        p.sheet(circle(0.12, 12, x, z), "#3a1c10", t=0.04, mat=PLASTIC, bevel=0.0).move(0, -0.04, 0)
    p.sheet(circle(0.13, 12, 0.82, 0.32), INK, t=0.05, mat=PLASTIC, bevel=0.02).move(0, -0.05, 0)
    p.band([(-1.35, 0.32), (-1.1, 0.0), (-0.9, -0.42)], 0.16, RED, y=-0.04, closed=False)
    p.wire([(-1.75, 0.0, 0.62), (-2.1, -0.1, 0.1), (-1.8, -0.2, -0.7), (-2.0, -0.2, -1.4)], 0.07, RED, KNIT)
    p.group(m).turn(-14, "Y")
    for k, (x, z, r) in enumerate(((2.35, 1.0, 0.36), (2.0, 1.55, 0.52))):
        curl(p, x - 0.35, z, 0.30, r * 0.5, 0.9, 1, "#8ff0d8", 0.10, 0.25)
    return p


def ch_wishbone():
    """Ivory, wrapped in tape where it once broke."""
    p = Piece(103)
    m = p.mark()
    L = [(-1.55, -1.7), (-1.62, -0.7), (-1.15, 0.35), (-0.35, 0.98), (0, 1.12)]
    R = [(-x, z) for x, z in L]
    for q in (L, R):
        P = smooth(q, 0)
        p.wire([(x, 0, z) for x, z in P], 0.27, "#fff1d6", PLASTIC, k=10, r2=0.24)
        p.ball(0.37, "#fff1d6", 14, 9, PLASTIC).move(q[0][0], 0, q[0][1])
    p.sheet(smooth([(-0.34, 0.9), (0.34, 0.9), (0.44, 1.5), (0.22, 2.0), (-0.22, 2.0), (-0.44, 1.5)], 2), "#fff1d6", t=0.36, mat=PLASTIC, bevel=0.12).move(0, -0.18, 0)
    t = p.mark()                                                         # the tape
    p.sheet(rect(1.05, 0.62, 0, -0.31), "#8b4fe0", t=0.66, mat=TAPE, bevel=0.06).move(0, -0.33, 0)
    p.band([(-0.5, -0.12), (0.5, -0.12)], 0.05, "#d9c2ff", y=-0.36, closed=False)
    p.band([(-0.5, 0.12), (0.5, 0.12)], 0.05, "#d9c2ff", y=-0.36, closed=False)
    p.group(t).turn(40, "Y").move(-1.38, 0, -0.15)
    p.group(m)
    for x, z, r in ((1.85, 1.35, 0.30), (-1.75, 1.45, 0.22), (1.25, 2.0, 0.16)):
        p.sheet(star(r, r * 0.3, 4, x, z, math.pi / 4), GOLD, t=0.05, mat=FOIL, bevel=0.0).move(0, -0.2, 0)
    return p


def ch_tooth():
    """A tooth folded out of paper, on a string with two beads."""
    p = Piece(104)
    p.sheet([(-1.05, 0.95), (0, -1.75), (0, 1.15)], "#fff4dc", t=0.18, mat=PAPER, bevel=0.03)
    p.sheet([(0, -1.75), (1.05, 0.95), (0, 1.15)], "#e6d6b4", t=0.18, mat=PAPER, bevel=0.03)
    p.sheet([(-1.15, 1.0), (1.15, 1.0), (0.85, 0.28), (-0.85, 0.28)][::-1], "#ffffff", t=0.12, mat=PAPER, bevel=0.03).move(0, -0.10, 0)
    p.band([(-0.72, 0.62), (0.72, 0.62)], 0.10, VIOLET_, y=-0.13, closed=False)
    p.sheet(circle(0.17, 14, 0, 0.86), BRASS, t=0.05, mat=TIN, bevel=0.02, holes=[circle(0.08, 10, 0, 0.86)]).move(0, -0.13, 0)
    for s in (-1, 1):
        p.wire([(0, -0.16, 0.86), (s * 0.45, -0.1, 1.45), (s * 1.35, 0.0, 1.95)], 0.055, "#7a4a2c", KNIT)
        p.ball(0.24, (RED, MINT)[s > 0], 12, 8, PLASTIC).move(s * 0.62, -0.08, 1.58)
    return p


def ic_bone():
    """A bone folder on a crease: the oldest tool of the trade."""
    p = Piece(105)
    p.poly([(-1.9, 0.10, -1.35), (1.55, 0.10, -1.35), (1.55, 0.10, 0.55), (-1.9, 0.10, 0.55)], "#cdb4ff", PAPER)
    p.poly([(-1.9, 0.02, -1.35), (1.55, -0.10, -1.35), (1.75, -0.36, 0.25), (-1.7, -0.24, 0.25)], "#f1e8ff", PAPER)
    p.sheet(rect(3.45, 0.10, -0.175, -1.40), "#ffffff", t=0.1, mat=PAPER, bevel=0.02).move(0, -0.05, 0)
    m = p.mark()
    p.sheet(smooth([(-0.30, -2.1), (0.02, -2.35), (0.34, -2.0), (0.42, 1.1), (0.26, 1.75), (-0.26, 1.75), (-0.42, 1.1)], 2), "#fff0cf", t=0.24, mat=PLASTIC, bevel=0.10)
    p.sheet(circle(0.13, 14, 0, 1.30), "#7a4a2c", t=0.03, mat=PLASTIC, bevel=0.0).move(0, -0.02, 0)
    p.band([(-0.20, 0.75), (0.20, 0.75)], 0.07, VIOLET_, y=-0.03, closed=False)
    p.band([(-0.21, 0.58), (0.21, 0.58)], 0.07, VIOLET_, y=-0.03, closed=False)
    p.group(m).turn(48, "Y").move(0.30, -0.62, 0.15)
    return p


def ft_golden():
    """The sun with the hands of a clock."""
    p = Piece(106)
    p.sheet(cog(1.95, 14, 0.62), "#ff9d2e", t=0.16, mat=PAPER, bevel=0.04)
    p.sheet(cog(1.72, 14, 0.42, 0, 0), "#ffd04a", t=0.12, mat=FOIL, bevel=0.03).turn(360 / 28, "Y").move(0, -0.12, 0)
    p.sheet(circle(1.16, 34), "#fff3cf", t=0.12, mat=PAPER, bevel=0.05).move(0, -0.24, 0)
    p.wire(circle(1.16, 36), 0.10, BRASS, TIN, closed=True).move(0, -0.26, 0)
    for i in range(12):
        a = math.tau * i / 12
        p.sheet(circle(0.075 if i % 3 else 0.12, 10, math.cos(a) * 0.90, math.sin(a) * 0.90), INK if i % 3 else RED, t=0.03, mat=PLASTIC, bevel=0.0).move(0, -0.26, 0)
    p.sheet([(-0.08, -0.12), (0.08, -0.12), (0.05, 0.72), (-0.05, 0.72)], INK, t=0.05, mat=PLASTIC, bevel=0.01).turn(-52, "Y").move(0, -0.31, 0)
    p.sheet([(-0.09, -0.12), (0.09, -0.12), (0.06, 0.52), (-0.06, 0.52)], INK, t=0.05, mat=PLASTIC, bevel=0.01).turn(28, "Y").move(0, -0.33, 0)
    p.bolt(0, 0, 0.12, -0.34, BRASS)
    return p


def ft_tail():
    """A cloud with full cheeks, as on old maps."""
    p = Piece(107)
    o = smooth([(-2.0, -0.55), (-1.75, -1.15), (-0.7, -1.35), (0.35, -1.20), (0.95, -0.75), (1.05, 0.0), (0.7, 0.75), (-0.1, 1.35), (-1.0, 1.25), (-1.6, 0.75), (-2.05, 0.3)], 2)
    p.sheet(o, "#e8f7ff", t=0.45, mat=KNIT, bevel=0.14)
    p.stitch(inset(o, 0.16), -0.02, "#69b9d8", 0.16, 0.12, 0.05)
    p.eye(-0.62, 0.42, 0.30, -0.06, iris="#1f5fbf")
    p.eye(0.16, 0.46, 0.30, -0.06, iris="#1f5fbf")
    p.sheet(circle(0.36, 18, -0.55, -0.42), "#ff9d8f", t=0.10, mat=KNIT, bevel=0.03).move(0, -0.06, 0)
    p.sheet(circle(0.27, 18, 0.78, -0.42, sq=1.1), "#ff7f86", t=0.20, mat=PLASTIC, bevel=0.08).move(0, -0.10, 0)
    p.sheet(circle(0.13, 14, 0.86, -0.42), "#5a1422", t=0.03, mat=PLASTIC, bevel=0.0).move(0, -0.24, 0)
    for z, l, r, s in ((0.02, 0.75, 0.30, 1), (-0.45, 1.05, 0.22, 1), (-0.88, 0.7, 0.26, -1)):
        curl(p, 1.05, z, l, r, 1.05, s, "#3ed3b4", 0.12, 0.34, y=-0.2)
    return p


def ft_offer():
    """A price tag, crossed out."""
    p = Piece(108)
    m = p.mark()
    o = [(-1.35, -1.9), (1.35, -1.9), (1.35, 0.85), (0.72, 1.65), (-0.72, 1.65), (-1.35, 0.85)]
    p.sheet(o, RED, t=0.18, mat=CARD, bevel=0.05, holes=[circle(0.22, 16, 0, 1.10)])
    p.band(inset(o, 0.17), 0.06, "#ffd7cc", y=-0.02)
    for x, z in ((-0.52, 0.18), (0.52, -1.10)):
        p.sheet(circle(0.44, 24, x, z), WHITE, t=0.08, mat=PAPER, bevel=0.02, holes=[circle(0.21, 18, x, z)]).move(0, -0.08, 0)
    p.sheet([(-0.80, -1.28), (-0.56, -1.44), (0.80, 0.36), (0.56, 0.52)], WHITE, t=0.08, mat=PAPER, bevel=0.02).move(0, -0.09, 0)
    p.wire(circle(0.27, 18, 0, 1.10), 0.08, BRASS, TIN, closed=True).move(0, -0.03, 0)
    p.wire([(0, -0.05, 1.10), (0.35, -0.2, 1.75), (0.15, -0.1, 2.35), (-0.45, 0, 2.6)], 0.07, "#fff0d2", KNIT)
    return p.group(m).turn(16, "Y")


def ft_secret():
    """A keyhole with light behind it, and the bird that told."""
    p = Piece(109)
    p.sheet(circle(1.55, 36, 0, -0.35, sq=1.08), "#5a2fb0", t=0.30, mat=CARD, bevel=0.10)
    p.wire(circle(1.45, 36, 0, -0.35, sq=1.08), 0.11, BRASS, TIN, closed=True).move(0, -0.05, 0)
    p.sheet(circle(1.18, 30, 0, -0.35, sq=1.08), "#8b4fe0", t=0.06, mat=PAPER, bevel=0.02).move(0, -0.06, 0)
    k = [(math.cos(math.radians(a)) * 0.42, 0.05 + math.sin(math.radians(a)) * 0.42) for a in range(-60, 241, 20)] + [(-0.44, -1.15), (0.44, -1.15)]
    p.sheet(k, "#ffe9a8", t=0.05, mat=NEON, bevel=0.0).move(0, -0.11, 0)
    p.halo(0, -0.25, 1.5, "#ffc94a", -0.2, 18, 0.7)
    q = bird(Piece(110), "#efeaff", "#ffffff", "#9a5cf0")
    q.warp(lambda x, y, z: (x, (0.12 + (abs(y) - 0.12) * 0.55) * (1 if y > 0 else -1), z + (abs(y) - 0.12) * 0.85) if abs(y) > 0.12 else (x, y, z))
    p.add(q, 0.15, -0.35, 1.52, 0.66)
    return p


ITEMS = [(n, globals()[n]) for n in (
    "it_coin", "it_coin_foil", "it_coin_ink", "it_ring", "it_gust", "it_wave", "it_puff", "it_pinwheel", "it_pinstick", "it_cracker", "it_kite",
    "it_headline", "it_magnet", "it_crane", "it_crane_body", "it_crane_wing", "it_crane_gold", "it_lantern", "it_bolt", "it_gear", "it_comet",
    "it_punch", "it_parcel", "it_letter", "it_star", "it_flag", "it_peg", "it_bird", "ch_compass",
    "pt_clip", "pt_eraser", "pt_band", "pt_nib", "pt_match", "pt_gyro", "pt_sail", "pt_crane")]
POWER_ICONS = ["gust", "wave", "puff", "pinwheel", "cracker", "kite", "headline", "magnet", "crane", "lantern", "bolt", "gear", "comet", "punch", "parcel"]
CHARM_ICONS = ["stamp", "clover", "feather", "compass", "ticket", "whisker", "matchbook", "shell", "spout", "eraser", "rose", "pebble", "whistle", "wishbone", "tooth"]
UPGRADE_ICONS = ["arm", "crease", "steer", "foil", "wax", "band", "clip", "eraser", "press", "wings", "scoop", "crane", "ink", "rocket", "gyro", "sail", "comet", "bone"]
FORTUNE_ICONS = ["golden", "tail", "offer", "secret"]
