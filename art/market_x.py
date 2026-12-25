"""Night Market's set pieces: the cat, the kitchen, the colossus, the lantern fish, the last bar before the road out."""
from market import *

FUR, FUR2, SOCK = "#51447a", "#3b3159", "#f0dcb4"
EN = "#c63a22"                                                     # red enamel


# --- skins ----------------------------------------------------------------------------------------------------------------
def skin(p, fn, nu, nv, paint, closed_v=True, scale=1.0, lu=6.0, lv=6.0, smooth_=True):
    """Any soft shape: fn(u, v) gives the point, paint(i, j) the colour and cloth of each patch. u runs along, v around."""
    before = p._begin()
    mv = nv if closed_v else nv + 1
    V = [[p.bm.verts.new(fn(i / nu, j / nv)) for j in range(mv)] for i in range(nu + 1)]
    fs = []
    for i in range(nu):
        for j in range(nv):
            q = paint(i, j)
            if q is None:
                continue
            k = (j + 1) % mv
            f = p.bm.faces.new((V[i][j], V[i][k], V[i + 1][k], V[i + 1][j]))
            f.smooth = smooth_
            c, mt = lin(q[0]), q[1]
            s = scale / METRES.get(mt, 1.0)
            f[p.edge] = 2 if mt in OWN_LIGHT else 0
            for l, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                l[p.col] = (c[0], c[1], c[2], mt / 32.0)
                l[p.uv].uv = (b / nv * lv * s, a / nu * lu * s)
                if mt in EMIT:
                    l[p.aux].uv = (0.3, 0.5)
            fs.append(f)
    mid = sum((v.co for r in V for v in r), Vector()) / sum(len(r) for r in V)
    out = 0.0
    for f in fs:
        f.normal_update()
        out += f.normal.dot(f.calc_center_median() - mid) * f.calc_area()
    if out < 0:
        bmesh.ops.reverse_faces(p.bm, faces=fs)
    bmesh.ops.remove_doubles(p.bm, verts=[v for r in V for v in r], dist=1e-4)
    return p._end(before)


def sew(p, pts, color=SOCK, w=0.10, dash=0.42, gap=0.30, lift=0.04, up=(0, -1, 0)):
    """Running stitch along 3D points, laid on whatever is under it. up = roughly away from the cloth."""
    before = p._begin()
    P = [Vector(q) for q in pts]
    run, s = 0.0, 0.0
    for a, b in zip(P, P[1:]):
        l = (b - a).length
        if l < 1e-6:
            continue
        d = (b - a) / l
        u = Vector(up)
        u = (u - d * u.dot(d))
        u = u.normalized() if u.length > 1e-3 else Vector((0, -1, 0))
        m = d.cross(u) * (w / 2)
        t = s
        while t < l:
            e = min(t + dash, l)
            q0, q1 = a + d * t + u * lift, a + d * e + u * lift
            f = p.bm.faces.new([p.bm.verts.new(v) for v in (q0 - m, q1 - m, q1 + m, q0 + m)])
            f.normal_update()
            if f.normal.dot(u) < 0:
                f.normal_flip()
            p._paint((f,), color, PAPER)
            t += dash + gap
        s = t - l
    return p._end(before)


def live(p):
    """For things that turn over in the game: no baked light, the lamp stays where it is however they lie."""
    for f in p.bm.faces:
        if f[p.edge] == 0:
            f[p.edge] = 1
    return p


def lump(p, x, y, z, rx, ry, rz, color, n=12, rings=7, mat=KNIT, scale=1.0, z0=0.0, z1=1.0):
    """An egg of cloth."""
    p.ball(1.0, color, n, rings, mat, scale * 1.0, z0=z0, z1=z1)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
        for l in f.loops:
            l[p.uv].uv = l[p.uv].uv * ((rx + rz) / 2)
    return p.size(rx, ry, rz).move(x, y, z)


# --- Tape, the cat --------------------------------------------------------------------------------------------------------------
_spine = [(-3.9, 0.50, 0.95), (-3.2, 1.35, 1.30), (-2.0, 1.78, 1.62), (-0.5, 1.92, 1.72), (1.1, 2.12, 1.86), (2.6, 2.10, 1.80), (3.7, 1.50, 1.30), (4.25, 0.45, 0.85)]


def _cat(u, v):
    k = u * (len(_spine) - 1)
    i = min(int(k), len(_spine) - 2)
    t = k - i
    t = t * t * (3 - 2 * t) if 0 < i < len(_spine) - 2 else t
    a, b = _spine[i], _spine[i + 1]
    x, r, c = (a[q] + (b[q] - a[q]) * (k - i if q == 0 else t) for q in range(3))
    return Vector((x, -math.sin(math.tau * v) * r * 0.86, max(c - math.cos(math.tau * v) * r, 0.02)))


def no_cat():
    """Nine metres of cat, asleep. Origin: under the middle of her, on the awning."""
    p = Piece(201)
    cloth = {}
    for i in (9, 10):
        for j in (5, 6):
            cloth[(i, j)] = (WHITE, TARTAN)
    for i in (4, 5):
        for j in (4, 5):
            cloth[(i, j)] = ("#d9a94c", CORK)
    cloth[(7, 7)] = cloth[(8, 7)] = ("#5f86a8", DENIM)
    paint = lambda i, j: cloth.get((i, j), (SOCK if j in (1,) and 2 < i < 9 else (FUR2 if (i // 2) % 2 and j in (6, 7, 8) else FUR), KNIT))
    skin(p, _cat, 14, 14, paint, scale=0.8, lu=8.5, lv=11.5)
    at = lambda u, v: _cat(u, v) + Vector((0, -0.03, 0.02))
    for (i0, i1, j0, j1) in ((9, 11, 5, 7), (4, 6, 4, 6), (7, 9, 7, 8)):
        ring = [(i0, j0), (i1, j0), (i1, j1), (i0, j1), (i0, j0)]
        pts = []
        for (a, b), (c, d) in zip(ring, ring[1:]):
            for t in range(4):
                pts.append(at((a + (c - a) * t / 4) / 14, (b + (d - b) * t / 4) / 14))
        sew(p, pts, SOCK, 0.11, 0.36, 0.24, up=(0, -0.75, 0.6))
    sew(p, [at(i / 28, 3.0 / 14) for i in range(5, 18)], SOCK, 0.09, 0.40, 0.36)
    # haunch and paws
    lump(p, 2.35, -1.25, 1.42, 1.75, 0.80, 1.55, FUR, 14, 8, scale=0.8)
    sew(p, [(2.35 + 1.50 * math.cos(math.radians(a)), -1.25 - 0.55, 1.42 + 1.30 * math.sin(math.radians(a))) for a in range(20, 215, 15)], SOCK, 0.10, 0.38, 0.28)
    worm(p, [(2.6, -1.35, 0.42), (1.6, -1.75, 0.40), (0.75, -1.85, 0.38)], [0.46, 0.46, 0.44], FUR, KNIT, 9)
    worm(p, [(0.80, -1.85, 0.38), (0.35, -1.88, 0.40), (0.02, -1.90, 0.38), (-0.12, -1.90, 0.38)], [0.46, 0.55, 0.42, 0.1], SOCK, KNIT, 9)
    for s, y in ((0.0, -1.15), (0.55, -1.75)):
        worm(p, [(-2.2 + s, y + 0.4, 0.55), (-3.6 + s * 0.6, y, 0.45), (-4.7 + s * 0.6, y - 0.15, 0.42)], [0.55, 0.50, 0.46], FUR, KNIT, 9)
        worm(p, [(-4.65 + s * 0.6, y - 0.15, 0.42), (-5.15 + s * 0.6, y - 0.18, 0.46), (-5.55 + s * 0.6, y - 0.18, 0.42), (-5.68 + s * 0.6, y - 0.18, 0.42)], [0.48, 0.58, 0.44, 0.1], SOCK, KNIT, 9)
    return p


def no_cathead():
    """Her head, chin on her paws. Origin: the neck."""
    p = Piece(202)
    lump(p, -0.35, -0.35, 0.05, 1.95, 1.50, 1.62, FUR, 18, 11, scale=0.8)
    for s in (-1, 1):                                                  # ears
        o = [(-0.62, 0.0), (0.62, 0.0), (0.10 * s, 1.45)]
        p.sheet(smooth(o, 1), FUR, t=0.35, mat=KNIT, bevel=0.10).turn(s * 24, "Y").move(-0.35 + s * 1.12, -0.55, 1.05)
        p.sheet([(a * 0.58, b * 0.62 + 0.18) for a, b in o], "#e8788e", t=0, mat=KNIT).turn(s * 24, "Y").move(-0.35 + s * 1.12, -0.58, 1.05)
    p.sheet(rect(0.55, 0.9), "#d9b382", t=0, mat=TAPE).turn(-12, "Y").move(0.98, -0.62, 1.55)      # mended ear
    lump(p, -0.35, -1.50, -0.58, 0.98, 0.52, 0.66, SOCK, 14, 8, scale=0.8)
    p.sheet([(-0.26, 0.16), (0.26, 0.16), (0.0, -0.16)][::-1], "#f0708c", t=0.14, mat=PLASTIC, bevel=0.05).move(-0.35, -2.10, -0.30)
    p.wire([(-0.35 + a, -2.04 + abs(a) * 0.12, z) for a, z in ((-0.55, -0.70), (-0.32, -0.86), (-0.06, -0.72), (0.0, -0.44))], 0.045, INK, PLASTIC, k=4)
    p.wire([(-0.35 + a, -2.04 + abs(a) * 0.12, z) for a, z in ((0.55, -0.70), (0.32, -0.86), (0.06, -0.72), (0.0, -0.44))], 0.045, INK, PLASTIC, k=4)
    for s in (-1, 1):
        for k in range(3):
            p.stick((-0.35 + s * 0.75, -1.80, -0.45 - k * 0.14), (-0.35 + s * 2.65, -1.95, -0.05 - k * 0.42), 0.032, SOCK, 3, PLASTIC)
    sew(p, [(-0.35, -1.45 - 0.42 * math.sin(math.radians(t)), 0.05 + 1.50 * math.cos(math.radians(t))) for t in range(12, 72, 12)], SOCK, 0.10, 0.26, 0.20)
    p.eye(-1.18, 0.16, 0.50, -1.48, iris="#ffd92e", n=16)
    p.eye(0.48, 0.16, 0.50, -1.48, iris="#ffd92e", n=16)
    return p


def no_catlid():
    """A shut eye. Turned over it is a happy one. Origin: the middle of the eye."""
    p = Piece(203)
    p.ball(1.0, FUR, 14, 4, KNIT, scale=0.8, z1=0.5).turn(90, "X").size(0.70, 0.50, 0.70)
    soft(p)
    p.wire([(0.46 * math.cos(math.radians(a)), -0.44, 0.14 + 0.34 * math.sin(math.radians(a))) for a in range(190, 351, 32)], 0.062, SOCK, PLASTIC, k=5)
    return p


def no_cattail():
    """One link of her tail, 1.45 m, pointing right."""
    p = Piece(204)
    worm(p, [(-0.32, 0, 0), (-0.1, 0, 0), (0.7, 0, 0), (1.5, 0, 0), (1.72, 0, 0)], [0.18, 0.40, 0.42, 0.40, 0.18], FUR, KNIT, 10, scale=0.8, cols=(FUR, FUR, FUR2, FUR))
    return p


def no_cattip():
    p = Piece(205)
    worm(p, [(-0.32, 0, 0), (-0.1, 0, 0), (0.8, 0, 0), (1.35, 0, 0), (1.62, 0, 0)], [0.18, 0.40, 0.46, 0.34, 0.08], SOCK, KNIT, 10, scale=0.8)
    return p


def no_zzz():
    p = Piece(206)
    p.neon([(-0.42, 0.45), (0.42, 0.45), (-0.42, -0.45), (0.42, -0.45)], AMB, r=0.085, glow=5)
    return p


def no_catbase():
    """An awning on four long chopsticks. It has given up being flat. Top of the cloth in the middle: 14.7 m."""
    p = Piece(207)
    W, D, H = 14.6, 5.0, 15.9
    y0 = 2.3
    for s in (-1, 1):
        chop(p, (s * 7.6, y0 + D, 0), (s * 6.9, y0 + D - 0.2, H + 0.3), 0.30, 0.34, shade(BAMB, 0.62))
        chop(p, (s * 7.9, y0 + 0.2, 0), (s * 7.05, y0 + 0.2, H + 1.4), 0.34, 0.40, BAMB, LACQ, tip_at=0.9)
        lash(p, s * 7.3, y0 + 0.2, 7.4, 0.55, 0.7, LACQ)
        lash(p, s * 7.08, y0 + 0.2, H - 0.1, 0.60, 0.8, JADE)
    chop(p, (-8.8, y0 - 0.2, 7.2), (8.6, y0 - 0.2, 7.6), 0.24, 0.28, HONEY)
    chop(p, (-7.6, y0 + 0.5, 0.6), (4.6, y0 + 0.5, 7.4), 0.20, 0.22, shade(HONEY, 0.9))
    # the cloth
    n, k = 12, 4
    z = lambda x, v: H - 1.15 * (1 - (x / (W / 2)) ** 2) - 0.28 * math.sin(math.pi * v) + 0.35 * v
    G = [[p.bm.verts.new((-W / 2 + W * i / n, y0 - 0.5 + (D + 0.6) * j / k, z(-W / 2 + W * i / n, j / k))) for j in range(k + 1)] for i in range(n + 1)]
    U = [[p.bm.verts.new(v.co - Vector((0, 0, 0.06))) for v in r] for r in G]
    for i in range(n):
        c = (LACQ, RICE)[i % 2]
        for j in range(k):
            f = p.bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
            g = p.bm.faces.new((U[i][j + 1], U[i + 1][j + 1], U[i + 1][j], U[i][j]))
            p._paint((f,), c, PAPER)
            p._paint((g,), shade(c, 0.6), PAPER)
            f.smooth = g.smooth = True
        x0, x1 = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n
        q = [(x0, z(x0, 0))] + [(x0 + (x1 - x0) * (0.5 - 0.5 * math.cos(math.pi * t / 5)), (z(x0, 0) + z(x1, 0)) / 2 - 0.15 - 0.75 * math.sin(math.pi * t / 5) ** 0.7) for t in range(1, 5)] + [(x1, z(x1, 0))]
        p.sheet(q, shade(c, 0.95), t=0, mat=PAPER).move(0, y0 - 0.52, 0)
    for i in range(5):
        x = -5.4 + i * 2.7
        lantern(p, x, z(x, 0) - 2.0 - 0.3 * (i % 2), 0.72, (HOT, AMB)[i % 2], y0 - 0.3, wire=0.6)
    # downstairs: a fish stall, closed; the cat had a word with them
    p.box(9.0, 3.4, 3.2, JADE, mat=PLASTIC, side=PINE, top=shade(PINE, 0.7)).move(-0.4, y0 + 2.4, 0)
    p.decal(rect(9.0, 0.5, -0.4, 2.35), RICE, PAPER, y=y0 + 0.67)
    p.printed("fishbone", -0.4, 1.25, 1.3, y0 + 0.66, 0, JADE)
    p.box(10.0, 4.2, 0.3, BAMB, mat=WOOD, bottom=True).move(-0.4, y0 + 2.2, 3.2)
    awn(p, -0.4, 7.2, 11.0, 2.0, 1.0, 8, JADE, RICE, y=y0 + 1.2, hem=0.45)
    for x, q in ((-3.6, 0.7), (-2.0, 0.55)):
        tin(p, q, 1.3, TINC, (LACQ, "#d9962e")[q < 0.6], n=10)
        p.move(x, y0 + 1.4, 3.5)
    crate(p, 2.2, y0 + 0.9, 3.5, 2.8, 1.2, 1.5, "#d9962e", 3, "#2f9e6e", tall=1.7)
    m = p.mark()                                                       # her dream, in neon
    p.sheet(rrect(5.6, 2.9, 0.5, 0, -1.45, n=2), SOY, t=0.3, bevel=0.1)
    f = [(-2.0, 0.0), (-1.1, 0.72), (0.1, 0.78), (1.1, 0.22), (1.9, 0.75), (1.7, 0.0), (1.9, -0.75), (1.1, -0.22), (0.1, -0.78), (-1.1, -0.72)]
    p.neon(f, MINT, r=0.11, y=-0.28, closed=True, glow=5.5)
    p.neon(circle(0.14, 6, -1.25, 0.18), MINT, r=0.07, y=-0.28, closed=True, glow=5)
    p.group(m).move(0.2, y0 - 0.5, 9.6)
    for x in (-1.8, 2.2):
        p.stick((x, y0 - 0.4, 11.0), (x, y0 - 0.2, 14.4), 0.05, SOY, 4, PLASTIC)
    return p


# --- the night shift: a kitchen you can fly through ----------------------------------------------------------------------------------
def no_kitchen():
    """Kitchen on chopsticks, cut open towards us. The two window frames are pieces of their own. Floor at 10.1 m, ceiling at 16.5 m."""
    p = Piece(211)
    F, C = 10.1, 16.5
    B = 8.7
    bay = lambda y0, y1, g=0.0: [(-10.6 - g, y1), (-10.6 - g, 5.7), (-6.9 - g * 0.4, y0), (6.9 + g * 0.4, y0), (10.6 + g, 5.7), (10.6 + g, y1)]

    def plate(o, z, c, mt, up=True, scale=1.0):
        f = p.bm.faces.new([p.bm.verts.new((x, y, z)) for x, y in o])
        f.normal_update()
        if (f.normal.z > 0) != up:
            f.normal_flip()
        p._paint((f,), c, mt, scale)

    def edge(o, z0, z1, c, mt, n0=0):
        for a, b in zip(o, o[1:]):
            q = [p.bm.verts.new(v) for v in ((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1))]
            f = p.bm.faces.new(q)
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            p._paint((f,), c, mt)
            if mt == EDGE:
                k = FLUTES / (z1 - z0) * 2
                for lo, uv in zip(f.loops, ((0, 0), (l * k, 0), (l * k, 2 * FLUTES), (0, 2 * FLUTES))):
                    lo[p.uv].uv = uv
    o = bay(1.6, B)
    # floor and roof
    plate(o, F, "#8a5a32", WOOD)
    plate(o, F - 1.2, shade(TEA, 0.6), CARD, False)
    edge(o, F - 1.2, F, mix(CORE, LACQ, 0.25), EDGE)
    edge([(x, y - 0.03) for x, y in o], F - 0.16, F, LACQ, PAPER)
    edge([(x, y - 0.03) for x, y in o], F - 1.2, F - 1.04, shade(LACQ, 0.8), PAPER)
    q = bay(1.2, B, 0.4)
    plate(q, C + 1.3, "#7a2a1e", CARD)
    plate(q, C, "#3a1d14", WOOD, False)
    edge(q, C, C + 1.3, TINC, TIN)
    for z in (C + 0.08, C + 1.12):
        edge([(x, y - 0.06) for x, y in q], z, z + 0.16, shade(TINC, 1.2), TIN)
    for i in range(9):                                                # chasing bulbs along the cut
        bulb_phase(p, -6.4 + i * 1.6, C + 0.65, 0.20, AMB, 1.12, 4.0, (i % 4) / 4)
    for i in range(6):                                                # floor tiles
        for j in range(3):
            if (i + j) % 2:
                p._quad((-6.6 + i * 2.2, 1.9 + j * 2.2, F + 0.02), (2.2, 0, 0), (0, 2.2, 0), "#d9b98a", PLASTIC)
    # back wall: tiles below, soot above
    p.panel(21.2, 3.4, PLASTIC, "#d8bd8c", 0, B, F)
    p.panel(21.2, C - F - 3.4, PLASTIC, "#8f3a28", 0, B, F + 3.4)
    p.panel(21.2, 0.35, PLASTIC, JADE, 0, B - 0.03, F + 3.3)
    for i in range(1, 11):
        p.decal(rect(0.06, 3.3, -10.6 + i * 1.93, F), "#a88a5c", PLASTIC, y=B - 0.02)
    for z in (1.1, 2.2):
        p.decal(rect(21.2, 0.06, 0, F + z), "#a88a5c", PLASTIC, y=B - 0.02)
    for s in (-1, 1):
        a = [(s * 10.6, 5.7), (s * 10.6, B)]
        f = p.bm.faces.new([p.bm.verts.new(v) for v in ((a[0][0], a[0][1], F), (a[1][0], a[1][1], F), (a[1][0], a[1][1], C), (a[0][0], a[0][1], C))])
        f.normal_update()
        if f.normal.x * s > 0:
            f.normal_flip()
        p._paint((f,), "#a8432e", PLASTIC)
    # stove, hood, fire
    p.box(5.2, 2.6, 2.3, TINC, mat=TIN, top="#2c2827").move(4.0, 6.9, F)
    p.panel(3.9, 0.9, PULSE, EMBER, 4.0, 5.57, F + 0.6, "unit")
    for x in (2.1, 3.3, 4.7, 5.9):
        p.tube(0.16, 0.2, LACQ, 7, mat=PLASTIC, axis="Y").move(x, 5.6, F + 1.9)
    tin(p, 1.15, 1.5, TINC, None, n=12, lid=False, wall="#d9553a")
    p.move(2.9, 6.8, F + 2.3)
    p.ball(1.02, "#e8b24a", 9, 3, KNIT, z1=0.5, squash=0.5).move(2.9, 6.8, F + 3.65)
    lathe(p, [(0.4, 0), (1.15, 0.30), (1.45, 0.85, "#4a4442"), (1.35, 0.85), (0.9, 0.5, "#d98a2c", KNIT), (0, 0.65)], 12, "#2c2827", TIN).move(5.4, 6.6, F + 2.45)
    for a in (-0.8, -0.25, 0.3, 0.85):
        p.sheet([(a - 0.24, 0), (a + 0.24, 0), (a + 0.08, 0.7)], "#ff7a1c", t=0, mat=PULSE).move(5.4, 5.4, F + 2.3)
    hood = [(1.2, 0.0), (6.9, 0.0), (5.4, 1.7), (2.9, 1.7)]
    p.sheet(hood, TINC, t=2.4, mat=TIN, side_mat=TIN, bevel=0.12).move(0, 5.6, C - 1.75)
    p.panel(5.0, 0.12, NEON, "#ffd27a", 4.05, 5.55, C - 1.85, "unit")
    p.halo(4.05, C - 1.9, 3.4, AMB, 5.4, 12, 0.6)
    # shelves
    for x0, x1, z in ((-6.0, 0.4, 3.9), (-5.2, 0.4, 5.1)):
        p.box(x1 - x0, 1.0, 0.18, HONEY, mat=WOOD, bottom=True).move((x0 + x1) / 2, B - 0.55, F + z)
        n = round((x1 - x0) / 1.05)
        for i in range(n):
            x, y = x0 + 0.55 + i * 1.05, B - 0.6
            k = (i * 3 + round(z)) % 4
            if k == 0:
                bottle(p, x, y, F + z + 0.18, 1.0, (JADE, "#d98a2a")[i % 2], n=6)
            elif k == 1:
                tin(p, 0.36, 0.72, TINC, (LACQ, "#d9962e", JADE)[i % 3], n=8)
                p.move(x, y, F + z + 0.18)
            else:
                bowl(p, x, y, F + z + 0.18, 0.42, (RICE, JADE)[k % 2], SOY, 8)
    # fridge with things stuck on it
    p.box(3.0, 2.4, 4.6, "#d2c39c", mat=PLASTIC, side="#a8996f").move(-8.6, 7.2, F)
    p.panel(2.9, 0.08, PLASTIC, SOY, -8.6, 5.97, F + 3.1)
    p.box(0.16, 0.3, 1.1, TIND, mat=TIN).move(-7.5, 5.9, F + 1.7)
    p.printed("menu", -8.9, F + 2.0, 1.5, 5.95, -4, "#d2c39c")
    p.printed("lost_cat", -8.0, F + 3.8, 0.9, 5.95, 6, "#d2c39c")
    p.printed("fruit", -9.3, F + 3.8, 0.6, 5.95, 0, "#d2c39c")
    # table
    p.box(5.4, 1.9, 0.42, BAMB, mat=WOOD, bottom=True).move(-2.4, 3.6, F + 1.75)
    for x in (-4.7, -0.1):
        p.box(0.4, 1.5, 1.75, TEA, mat=WOOD).move(x, 3.6, F)
    p.sheet(rect(4.4, 0.7, -2.4, F + 1.0), LACQ, t=0, mat=TARTAN).move(0, 2.62, 0)
    for i in range(4):
        lathe(p, [(0.26, 0.0), (0.38, 0.13), (0.34, 0.32), (0.05, 0.56), (0, 0.52)], 7, "#f0dcae", PAPER).move(-4.4 + i * 0.72, 3.3 + 0.3 * (i % 2), F + 2.17)
    bowl(p, -0.6, 3.4, F + 2.17, 0.62, LACQ, "#7fae3a", 9, RICE)
    bottle(p, 0.1, 3.8, F + 2.17, 1.0, "#c9501e", n=6)
    # what hangs from the ceiling
    p.stick((-6.4, 3.4, C - 0.55), (1.2, 3.4, C - 0.55), 0.08, TIND, 5, TIN)
    for x, r, c in ((-6.2, 0.62, "#3a3432"), (-3.0, 0.50, "#8a5a34"), (0.5, 0.55, "#3a3432")):
        pan(p, x, 3.4, C - 0.55, r, c, n=10)
    ladle(p, -2.2, 3.4, C - 0.55, 1.2, 0.30)
    ladle(p, 1.0, 3.4, C - 0.55, 1.3, 0.28, "#b9793a")
    p.stick((-4.4, 3.8, C - 1.0), (-4.4, 3.8, C), 0.05, SOY, 4, PLASTIC)
    lathe(p, [(1.15, 0.0), (0.35, 0.75), (0.18, 0.95), (0, 0.95)], 14, JADE, PLASTIC).move(-4.4, 3.8, C - 1.9)
    lathe(p, [(0.0, 0.06), (0.95, 0.06)], 12, "#ffd890", NEON).move(-4.4, 3.8, C - 1.95)
    p.ball(0.42, "#ffd890", 9, 5, NEON).move(-4.4, 3.8, C - 1.95)
    p.halo(-4.4, C - 2.1, 3.6, "#ffb04a", 3.0, 14, 0.8)
    for x in (-8.3, 8.4):
        lantern(p, x, C - 1.5, 0.72, HOT, 4.6, wire=0.3)
    p.neon([(-10.0, B - 0.3, C - 0.35), (10.0, B - 0.3, C - 0.35)], AMB, r=0.12, glow=6)
    # legs
    for x in (-9.6, -4.4, 4.4, 9.6):
        chop(p, (x * 1.04, 6.9, 0), (x, 6.9, F - 1.1), 0.32, 0.36, shade(BAMB, 0.55))
    for x in (-6.4, 6.4):
        chop(p, (x * 1.18, 2.2, 0), (x, 2.2, F - 1.1), 0.36, 0.42, BAMB, LACQ if x < 0 else JADE, tip_at=0.86)
        lash(p, x * 1.09, 2.2, 5.0, 0.6, 0.7, LACQ)
    chop(p, (-9.4, 2.0, 4.6), (9.4, 2.0, 5.3), 0.26, 0.30, HONEY)
    chop(p, (-7.4, 2.7, 0.4), (5.8, 2.7, 8.6), 0.22, 0.24, shade(HONEY, 0.85))
    garland(p, (-6.4, 1.9, F - 1.3), (6.4, 1.9, F - 1.3), 1.5, 6, 0.46)
    m = p.mark()
    p.sheet(rrect(4.6, 2.7, 0.4, 0, -1.35, n=1), SOY, t=0.3, bevel=0.1)
    p.neon(arc(1.0, 180, 360, 8, 0, 0.0), HOT, r=0.11, y=-0.28, closed=True, glow=5.5)
    p.neon([(-1.7, 1.0), (1.35, 0.25)], AMB, r=0.09, y=-0.28, glow=5)
    p.neon([(-1.7, 0.6), (1.45, 0.05)], AMB, r=0.09, y=-0.42, glow=5)
    p.group(m).move(1.6, 1.75, 3.4)
    # roof: chimney, a tank, washing
    p.tube(0.7, 3.4, TIND, 10, mat=TIN, open_=True)
    soft(p).move(4.1, 6.6, C + 1.3)
    lathe(p, [(1.15, 0), (0.2, 0.7), (0, 0.72)], 10, TINC, TIN).move(4.1, 6.6, C + 5.0)
    for x in (-0.5, 0.5):
        p.stick((4.1 + x, 6.4, C + 4.6), (4.1 + x, 6.4, C + 5.1), 0.06, TIND, 4, TIN)
    tin(p, 1.7, 3.4, TINC, "#b52e1e", "soup", n=16, trim=RICE)
    p.move(-6.6, 5.4, C + 1.3)
    p.stick((-3.6, 4.4, C + 1.3), (-3.6, 4.4, C + 4.6), 0.10, BAMB, 4, WOOD)
    p.stick((2.0, 4.4, C + 1.3), (2.0, 4.4, C + 4.2), 0.10, BAMB, 4, WOOD)
    laundry(p, (-3.6, 4.4, C + 4.4), (2.0, 4.4, C + 4.0), 0.5, 3)
    plant(p, 8.2, C + 1.3, 5.2, 1.5, LACQ, "#6fae3f")
    return p


def _frame(s):
    """A window standing across the flight path. Origin: where the letter goes through, middle of the opening. s: which way the room is."""
    p = Piece(212 if s < 0 else 213)
    a, b, H = 1.75, 6.55, 4.2                                         # near and far end, clear height
    c, t = RICE, 0.42
    x = lambda q: -s * -q if False else s * q
    m = p.mark()
    out = [(-a - t, -H / 2 - t), (b + t, -H / 2 - t), (b + t, H / 2 + t), (-a - t, H / 2 + t)]
    p.sheet(out, c, t=0.55, mat=PAPER, holes=[rect(3.15 + a, H, (3.15 - a) / 2, -H / 2), rect(b - 3.5, H, (b + 3.5) / 2, -H / 2)], bevel=0.10, side_mat=PAPER, back=False)
    p.sheet(offset(out, 0.30), LACQ, t=0.30, mat=PLASTIC, holes=[offset(out, -0.02)], bevel=0.08).move(0, 0.12, 0)
    p.box(0.16, 0.2, H, c, mat=PAPER).move((b + 3.5) / 2, 0.25, -H / 2)          # the far pane keeps its bars
    p.box(b - 3.5, 0.2, 0.16, c, mat=PAPER, bottom=True).move((b + 3.5) / 2, 0.26, 0.2)
    # sill with plants, curtain blown outwards
    p.box(b + a + 1.6, 1.3, 0.32, HONEY, mat=WOOD, bottom=True).move((b - a) / 2, -0.35, -H / 2 - t - 0.3)
    for k, (q, l) in enumerate(((4.2, 0.62), (5.0, 0.75), (5.8, 0.58))):
        plant(p, q, -H / 2 - t + 0.02, -0.55, l, (LACQ, JADE, LACQ)[k], ("#6fae3f", "#4f9f55", "#7fb04a")[k])
    for q in (3.65, 6.25):
        pts = [(q, 0.05, H / 2), (q + 0.05, -0.15, 0.8), (q - 0.1, -0.35, -0.6), (q + 0.1, -0.2, -1.5)]
        for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
            f = p.bm.faces.new([p.bm.verts.new(v) for v in ((x1 - 0.42, y1, z1), (x1 + 0.42, y1 + 0.1, z1), (x0 + 0.42, y0 + 0.1, z0), (x0 - 0.42, y0, z0))])
            f.smooth = True
            p._paint((f,), WHITE, TARTAN)
    p.neon([(-a - 0.1, H / 2 + t + 0.55), (b + 0.1, H / 2 + t + 0.55)], (HOT, MINT)[s > 0], r=0.13, y=0.0, glow=5.5)
    for q in (-a + 0.2, b - 0.2):
        p.stick((q, 0.15, H / 2 + t), (q, 0.05, H / 2 + t + 0.5), 0.07, TIND, 4, TIN)
    p.box(b + a + t * 2, 0.5, 0.4, c, mat=PAPER, bottom=True).move((b - a) / 2, 0.55, -H / 2 - t - 0.35)
    p.group(m)
    if s < 0:
        before = set(p.bm.faces)
        for v in p.last + p.glast:
            v.co.x = -v.co.x
        bmesh.ops.reverse_faces(p.bm, faces=list(p.bm.faces))
        bmesh.ops.reverse_faces(p.gm, faces=list(p.gm.faces))
    return p


def no_frame_l():
    return _frame(-1)


def no_frame_r():
    return _frame(1)


def no_cook():
    """Night shift: a cork with an apron and strong opinions. Feet at the origin."""
    p = Piece(214)
    lathe(p, [(0.86, 0.0), (0.98, 0.12), (0.98, 1.0), (0.90, 1.9), (0.62, 2.05), (0, 2.05)], 14, "#b98a58", CORK, scale=1.4)
    ap = [[p.bm.verts.new((math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, z)) for a in range(228, 313, 14)] for r, z in ((1.03, 0.15), (1.03, 1.0), (0.97, 1.55))]
    for u, v in zip(ap, ap[1:]):
        for i in range(len(u) - 1):
            f = p.bm.faces.new((u[i], u[i + 1], v[i + 1], v[i]))
            p._paint((f,), "#eadab0", KNIT, 1.5)
            f.smooth = True
    p.ball(0.78, "#e0b67c", 14, 9, WOOD).move(0, 0, 2.72)
    soft(p)
    p.eye(-0.27, 2.86, 0.20, -0.64, iris="#8a4a1c", n=12)
    p.eye(0.27, 2.86, 0.20, -0.64, iris="#8a4a1c", n=12)
    p.ball(0.15, LACQ, 8, 5, PLASTIC).move(0, -0.82, 2.66)
    worm(p, [(-0.62, -0.62, 2.62), (-0.34, -0.82, 2.46), (0, -0.84, 2.52), (0.34, -0.82, 2.46), (0.62, -0.62, 2.62)], [0.03, 0.13, 0.10, 0.13, 0.03], SOY, KNIT, 6)
    lash(p, 0, 0, 2.04, 0.68, 0.24, LACQ)
    return p


def no_cookhat():
    """Paper cup of a cake, worn upside down."""
    p = Piece(215)
    n = 16
    lathe(p, [(0.62, 0.0), (0.66, 0.42), (0.98, 0.78), (0.86, 1.18), (0.4, 1.36), (0, 1.38)], n, "#f1e3bf", PAPER, stripes=("#f1e3bf", "#d9c79c"), smooth_=False)
    return p


def no_cookarm():
    """Arm with a frying pan. Pivot at the shoulder, pointing right."""
    p = Piece(216)
    worm(p, [(0, 0, 0), (0.55, -0.1, -0.22), (1.05, -0.2, 0.0)], [0.20, 0.17, 0.15], "#eadab0", KNIT, 7)
    p.ball(0.20, "#e0b67c", 7, 5, WOOD).move(1.1, -0.2, 0.02)
    p.stick((1.1, -0.2, 0.05), (1.95, -0.2, 0.12), 0.07, TEA, 5, WOOD)
    lathe(p, [(0.46, 0.0), (0.66, 0.20), (0.60, 0.20), (0.42, 0.06), (0, 0.06)], 12, "#3a3432", TIN).move(2.5, -0.2, 0.06)
    return p


def no_cake():
    """The pancake."""
    p = Piece(217)
    lathe(p, [(0.0, 0.0), (0.42, 0.0), (0.50, 0.05), (0.42, 0.10), (0.0, 0.10)], 10, "#e0a040", CORK)
    return live(p)


# --- the colossus ------------------------------------------------------------------------------------------------------------------------
SQUID, SQUID2, SUCK = "#36a88e", "#23806c", "#ecd3a0"


def pillar(p, x, y, z0, z1, r, n=10, k=6, cols=(LACQ, RICE, JADE, "#d9962e"), o=0):
    """Tins on tins on tins."""
    prof = []
    h = (z1 - z0) / k
    for i in range(k):
        b = z0 + i * h
        e = 0.12 * r ** 0.5
        prof += [(r + e, b), (r + e, b + e * 1.6), (r, b + e * 2.2, cols[(i + o) % len(cols)], PAPER), (r, b + h - e * 1.4), (r + e, b + h - e)]
    return lathe(p, prof, n, TINC, TIN, crease=50, a0=170, a1=370).move(x, y, 0)


def no_cantower():
    """Four stacks of tins and a tray, 24 m up. The road runs through underneath."""
    p = Piece(221)
    H = 24.0
    for s in (-1, 1):
        pillar(p, s * 9.4, 6.0, 0, H - 1.6, 1.30, 8, 6, o=0 if s < 0 else 2)
        pillar(p, s * 7.6, 23.6, 0, H - 1.6, 3.0, 9, 4, o=1 if s < 0 else 3)
        lash(p, s * 9.4, 6.0, 15.9, 1.55, 0.8, LACQ, n=9)
        a, b = (H - 1.6) / 6, (H - 1.6) / 4
        for k, nm in (((1, "soup"), (4, "sardines")) if s < 0 else ((0, "fruit"), (2, "milk"), (5, "soup"))):
            wrapped(p, nm, s * 9.4, 6.0, a * (k + 0.5), 1.32, (2.2, 1.0, 2.2, 1.2)[("soup", "sardines", "milk", "fruit").index(nm)], -90, n=5, on=RICE, out=0.04)
        for k, nm in (((1, "fizz"), (3, "soup")) if s < 0 else ((0, "soup"), (2, "noodle"))):
            wrapped(p, nm, s * 7.6, 23.6, b * (k + 0.5), 3.02, 3.4 if nm != "noodle" else 2.4, -90 + s * 12, n=6, on=RICE, out=0.05)
    chop(p, (-12.4, 4.55, 16.4), (12.4, 4.55, 15.6), 0.34, 0.40, BAMB, LACQ)
    chop(p, (-9.0, 5.2, 1.2), (8.6, 5.2, 14.8), 0.24, 0.28, shade(HONEY, 0.8))
    tray(p, 23.0, 21.0, H, TINC, 0.9, 1.7, y=5.3, band=LACQ)
    for x in (-7.6, 0, 7.6):
        chop(p, (x, 4.6, H - 2.1), (x, 27.0, H - 2.1), 0.32, 0.32, shade(HONEY, 0.7))
    garland(p, (-12.2, 4.2, 16.0), (0.0, 4.2, 15.7), 2.0, 5, 0.55)
    garland(p, (0.0, 4.2, 15.7), (12.2, 4.2, 15.4), 2.0, 5, 0.55)
    for s in (-1, 1):
        lantern(p, s * 12.6, 13.4, 1.15, HOT if s < 0 else AMB, 4.4, wire=1.0)
        lantern(p, s * 11.6, 20.2, 0.85, AMB if s < 0 else HOT, 4.3, wire=1.6)
    # a warning, for what it is worth
    m = p.mark()
    p.sheet(rrect(8.6, 4.2, 0.6, 0, -2.1, n=1), SOY, t=0.4, bevel=0.12)
    p.neon([(-1.5 + math.cos(math.radians(a)) * 1.15, 0.25 + math.sin(math.radians(a)) * 1.25) for a in range(-25, 206, 23)], HOT, r=0.13, y=-0.32, glow=5.5)
    for s_, k in ((-1, 0.45), (-1, 1.15), (1, 0.45), (1, 1.15)):       # a head, four legs, no doubt about it
        p.neon([(-1.5 + s_ * k * 0.80, -0.35), (-1.5 + s_ * k * 0.95, -0.95), (-1.5 + s_ * (k * 1.25 + 0.15), -1.40), (-1.5 + s_ * (k * 1.5 + 0.55), -1.25)], HOT, r=0.11, y=-0.32, glow=5)
    for s_ in (-1, 1):
        p.neon(circle(0.17, 6, -1.5 + s_ * 0.45, 0.35), AMB, r=0.08, y=-0.32, closed=True, glow=5)
    p.neon([(2.0, 0.0), (3.4, 0.0)], AMB, r=0.12, y=-0.32, glow=5)
    p.neon([(2.9, 0.6), (3.5, 0.0), (2.9, -0.6)], AMB, r=0.12, y=-0.32, glow=5)
    p.group(m).move(0.6, 4.1, 11.6)
    for x in (-2.6, 3.8):
        p.stick((x, 4.2, 13.6), (x, 4.3, 15.8), 0.07, SOY, 4, PLASTIC)
    # tenants on the tray
    crate(p, -10.2, 4.7, H, 3.0, 1.4, 1.8, "#d9962e", 4, "#2f9e6e")
    cork(p, 10.6, 5.6, H, 1.5, LACQ, "#e0b13c")
    return p


def no_octopot():
    """His pot. Origin: the middle of the bottom; the rim is 8.8 m up."""
    p = Piece(222)
    lathe(p, [(7.2, 0.0, "#6b1f16"), (7.9, 0.5, EN), (8.35, 2.4, EN), (8.4, 4.4, RICE), (8.4, 4.8, EN), (8.4, 5.9, RICE), (8.4, 6.3, EN), (8.2, 8.2, TINC, TIN), (8.75, 8.45, TINC, TIN), (8.75, 8.85, TINC, TIN), (8.25, 8.95, TINC, TIN), (7.95, 8.3, "#c9560e", PULSE), (0, 8.3)], 34, EN, PLASTIC, crease=50)
    for s in (-1, 1):
        p.wire([(s * (8.2 + 2.0 * math.sin(math.radians(t))), -1.5 * math.cos(math.radians(t)), 6.9) for t in range(10, 171, 20)], 0.36, SOY, PLASTIC, k=7)
        for y in (-1.5, 1.5):
            p.box(0.5, 0.8, 1.2, TINC, mat=TIN, bottom=True).move(s * 8.35, y, 6.3)
    for i in range(7):                                               # a row of bottle caps on the band
        a = math.radians(-90 + (i - 3) * 19)
        m = p.mark()
        mcap(p, 0, 0, 0.46, (JADE, "#d9962e")[i % 2], 0, n=10)
        p.group(m).turn(math.degrees(a) + 90, "Z").move(math.cos(a) * 8.42, math.sin(a) * 8.42, 5.35)
    p.neon([(math.cos(math.radians(a)) * 8.95, math.sin(math.radians(a)) * 8.95, 8.65) for a in range(184, 357, 13)], AMB, r=0.16, glow=6)
    r = p.rng
    for i in range(9):                                               # rolling boil
        a = r.uniform(3.3, 6.1)
        q = r.uniform(6.6, 7.6)
        p.ball(r.uniform(0.35, 0.75), "#e8a040", 8, 4, GLASS, z1=0.55).move(math.cos(a) * q, math.sin(a) * q, 8.3)
    return p


def _mantle(u, v):
    a = math.tau * v
    k = [(0.0, 5.3), (0.14, 5.0), (0.30, 5.15), (0.48, 5.9), (0.64, 6.2), (0.80, 5.4), (0.92, 3.4), (1.0, 0.05)]
    z = [(-1.4), (0.8), (2.8), (5.3), (7.7), (10.0), (11.5), (12.2)]
    for i in range(len(k) - 1):
        if u <= k[i + 1][0] or i == len(k) - 2:
            t = (u - k[i][0]) / (k[i + 1][0] - k[i][0])
            t2 = t * t * (3 - 2 * t)
            r = k[i][1] + (k[i + 1][1] - k[i][1]) * t2
            zz = z[i] + (z[i + 1] - z[i]) * t
            break
    return Vector((math.sin(a) * -r + zz * 0.10, -math.cos(a) * r * 0.92, zz))


def no_octo():
    """The head. Origin: the middle of the rim of the pot."""
    p = Piece(223)
    nu, nv = 14, 18
    patch_ = {}
    for i in (8, 9):
        for j in (3, 4):
            patch_[(i, j)] = (WHITE, TARTAN)
    for i in (10, 11):
        for j in (15, 16):
            patch_[(i, j)] = ("#d9a94c", CORK)
    skin(p, _mantle, nu, nv, lambda i, j: patch_.get((i, j), ((SQUID, SQUID2)[(i // 2) % 2], KNIT)), scale=0.45, lu=15, lv=36)
    at = lambda i, j: _mantle(i / nu, j / nv)
    for i0, i1, j0, j1 in ((8, 10, 3, 5), (10, 12, 15, 17)):
        ring = [(i0, j0), (i1, j0), (i1, j1), (i0, j1), (i0, j0)]
        sew(p, [at(a + (c - a) * t / 4, b + (d - b) * t / 4) for (a, b), (c, d) in zip(ring, ring[1:]) for t in range(4)], SUCK, 0.22, 0.7, 0.45, 0.08, up=((-0.5 if j0 < 9 else 0.5), -1, 0.2))
    for s in (-1, 1):                                                # eyes on their own little hills
        lump(p, s * 2.75 + 0.3, -4.25, 3.1, 2.1, 1.6, 2.1, SQUID2, 14, 8, scale=0.45)
        p.eye(s * 2.75 + 0.3, 3.2, 1.52, -5.45, iris="#ffb42e", n=24)
        p.wire([(s * 2.75 + 0.3 + 1.55 * math.cos(math.radians(a)), -5.3, 5.35 + 0.55 * math.sin(math.radians(a)) + s * -0.10) for a in range(25, 156, 26)], 0.24, SOY, KNIT, k=6)      # eyebrows
    p.wire([(0.3 + x, -5.05 + abs(x) * 0.16, 0.95 + 0.20 * x * x) for x in (-1.5, -1.0, -0.4, 0.4, 1.0, 1.5)], 0.13, INK, PLASTIC, k=5)
    r = p.rng
    for x, z, q in ((-4.4, 7.4, 0.55), (-3.4, 8.8, 0.38), (4.9, 6.5, 0.5), (4.0, 5.6, 0.34), (0.6, 7.2, 0.42)):
        m = p.mark()
        y = -math.sqrt(max(6.0 ** 2 - x * x, 0)) * 0.93
        mcap(p, 0, 0, q, SUCK, 0, 10)
        p.group(m).turn(math.degrees(math.atan2(x, -y)), "Z").move(x + z * 0.1, y + 0.1, z)
    return p


def no_octolid():
    """The lid, worn as a hat. Origin: the middle of its rim."""
    p = Piece(224)
    lathe(p, [(5.0, 0.35, "#6b1f16"), (6.7, 0.0, TINC, TIN), (6.9, 0.2, TINC, TIN), (6.7, 0.45, EN), (5.6, 1.5, RICE), (5.3, 1.7, EN), (3.0, 2.7, EN), (1.0, 3.05, SOY), (0.7, 3.3, SOY), (1.15, 3.9, SOY), (0.95, 4.5, SOY), (0, 4.65)], 28, EN, PLASTIC, crease=50)
    return p


def tentacle(p, L, r0, r1, caps, tip=False, n=5, k=10):
    """One length of arm, pointing right, suckers of bottle caps towards us."""
    if tip:                                                          # curls up at the end
        path, rad = [], []
        x, z, a = 0.0, 0.0, 0.0
        N = 11
        for i in range(N + 1):
            path.append((x, z))
            rad.append(r0 + (0.13 - r0) * (i / N) ** 0.8)
            d = L * 1.35 / N
            x += math.cos(math.radians(a)) * d
            z += math.sin(math.radians(a)) * d
            a += 5 + 58 * (i / N) ** 1.6
        n = N
    else:
        path = [(L * i / n, 0.0) for i in range(n + 1)]
        rad = [r0 + (r1 - r0) * i / n for i in range(n + 1)]
        path = [(-r0 * 0.75, 0.0)] + path + [(L + r1 * 0.55, 0.0)]
        rad = [r0 * 0.55] + rad + [r1 * 0.70]
        n += 2

    def f(u, v):
        i = min(int(u * n + 1e-6), n - 1)
        t = u * n - i
        x = path[i][0] + (path[i + 1][0] - path[i][0]) * t
        z = path[i][1] + (path[i + 1][1] - path[i][1]) * t
        a, b = path[max(i - (t < 0.5), 0)], path[min(i + 1 + (t > 0.5), n)]
        d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
        q = rad[i] + (rad[i + 1] - rad[i]) * t
        s = Vector((-d.z, 0, d.x))
        w = math.tau * v
        return Vector((x, 0, z)) + (Vector((0, -1, 0)) * math.cos(w) + s * math.sin(w)) * q
    skin(p, f, n, k, lambda i, j: (SUCK if j in (0, k - 1) else (SQUID, SQUID2)[i % 2], KNIT), scale=0.55, lu=L, lv=math.tau * r0)
    for i in range(caps):
        u = (i + 0.6) / caps * (0.86 if tip else (n - 2) / n) + (0 if tip else 1.0 / n)
        c = f(u, 0.0)
        q = abs(c.y) * 0.56
        mcap(p, c.x, c.z, q, LACQ if i % 3 == 1 else "#f2e2ba", c.y + q * 0.10, 9)
    return live(p)


def no_tent_a():
    return tentacle(Piece(225), 4.4, 1.50, 1.24, 4)


def no_tent_b():
    return tentacle(Piece(226), 4.0, 1.24, 0.98, 4)


def no_tent_c():
    return tentacle(Piece(227), 3.6, 0.98, 0.72, 4)


def no_tent_d():
    return tentacle(Piece(228), 3.6, 0.72, 0.13, 6, tip=True)


def no_stick():
    """One of his chopsticks, 13 m. Held a third of the way down."""
    p = Piece(229)
    chop(p, (-9.0, 0, 0), (4.4, 0, 0), 0.24, 0.52, LACQ, "#e0b050", n=8, tip_at=0.86)
    for x in (0.4, 0.9, 1.4):
        p.tube(0.50, 0.24, "#e0b050", 8, mat=PLASTIC, open_=True, axis="X").move(x + 0.6, 0, 0)
    return live(p)


def no_cup():
    """His supper. Origin: where he holds it."""
    p = Piece(230)
    m = p.mark()
    cup(p, 1.75, 2.45, 5.4, RICE, LACQ, 22, zone=(0.60, 0.80))
    wrapped(p, "noodle", 0, 0, 2.0, 1.95, 1.7, -90, r2=2.15, n=7, on=RICE)
    lathe(p, [(2.4, 5.1, "#c9560e", PULSE), (0, 5.1)], 14, AMB, PULSE)
    r = p.rng
    for i in range(7):
        a = r.uniform(0, 6.28)
        q = r.uniform(0.5, 1.4)
        worm(p, [(math.cos(a + t * 0.9) * q, math.sin(a + t * 0.9) * q, 5.3 + 0.35 * math.sin(t * 1.4 + i)) for t in range(5)], [0.15] * 5, ("#f2c566", "#e8b352")[i % 2], PLASTIC, 4, caps=False)
    chop(p, (0.4, 0.5, 5.0), (2.6, 0.9, 8.6), 0.10, 0.15, LACQ, "#e0b050")
    chop(p, (0.1, 0.8, 5.0), (1.9, 1.2, 8.9), 0.10, 0.15, LACQ, "#e0b050")
    steam(p, -0.9, 6.3, 2.6, 3, 0.95, AMB, -0.5, 0.10, 5.5, 5, 0.25)
    return p.group(m).move(0, 0, -2.6)


# --- the lantern fish ------------------------------------------------------------------------------------------------------------------------
def fan(p, pts, root, y=0.0, a=LACQ, b=RICE, fold=0.35, rib=HONEY):
    """Folded paper between ribs: root to each of pts (XZ)."""
    for i, (u, v) in enumerate(zip(pts, pts[1:])):
        mid = ((u[0] + v[0]) / 2 * 0.97 + root[0] * 0.03, (u[1] + v[1]) / 2 * 0.97 + root[1] * 0.03)
        for q0, q1, c in ((u, mid, a), (mid, v, b)):
            p.poly([(root[0], y, root[1]), (q0[0], y - (fold if q0 is mid else 0), q0[1]), (q1[0], y - (fold if q1 is mid else 0), q1[1])], c, PAPER, both=True)
    for u in pts:
        p.stick((root[0], y, root[1]), (u[0] * 1.03 - root[0] * 0.03, y, u[1] * 1.03 - root[1] * 0.03), 0.10, rib, 4, WOOD, r2=0.05)
    return p


def paper(p, fn, nu, nv, col):
    """Lit tissue over a frame: fn(i, j) gives the points, col(i, j) the light in them."""
    before = p._begin()
    V = [[p.bm.verts.new(fn(i, j)) for j in range(nv)] for i in range(nu + 1)]
    C = [[lin(col(i, j)) for j in range(nv)] for i in range(nu + 1)]
    for i in range(nu):
        axis = sum((v.co for v in V[i] + V[i + 1]), Vector()) / (2 * nv)
        for j in range(nv):
            k = (j + 1) % nv
            at = {V[i][j]: C[i][j], V[i][k]: C[i][k], V[i + 1][k]: C[i + 1][k], V[i + 1][j]: C[i + 1][j]}
            f = p.bm.faces.new(list(at))
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - axis) < 0:
                f.normal_flip()
            f[p.edge] = 2
            for l in f.loops:
                c = at[l.vert]
                l[p.col] = (c[0], c[1], c[2], PULSE / 32.0)
                l[p.aux].uv = (0.4, 0.5)
    return p._end(before)


HEAD = "#a8301f"


def _jaw(p, up):
    """Half a head, teeth and all; the hinge is at the origin, the mouth opens to the left."""
    big = 0.0 if up > 0 else 0.8
    m = p.mark()
    sh = [(3.55, 0.0), (3.35, 1.2), (2.70, 2.6), (1.60, 3.7 + big), (0.05, 4.2 + big)]
    a0, a1 = (0, 180) if up > 0 else (180, 360)
    lathe(p, sh, 12, HEAD if up > 0 else shade(HEAD, 0.85), PAPER, a0=a0, a1=a1, crease=70)
    lathe(p, [(q[0] * 0.90, q[1] * 0.94) for q in sh][::-1], 12, "#c9450e", PULSE, a0=a0, a1=a1, crease=70)
    p.group(m)
    for v in p.last:                                                  # turned lying down
        x, y, z = v.co
        v.co = Vector((-z, -x * 0.80, y))
    for i in range(6):
        t = (i + 0.4) / 6
        q = 0.35 + t * 3.4
        r = 3.55 * math.sqrt(max(0.02, 1 - (q / (4.25 + big)) ** 2))
        l = 0.95 - 0.35 * abs(t - 0.6)
        o = [(-q - 0.34, 0.0), (-q + 0.34, 0.0), (-q, -l * up)]
        p.sheet(o if up < 0 else o[::-1], "#f0dfb8", t=0.12, mat=PAPER, bevel=0.0).move(0, -r * 0.80 + 0.02, 0)
    return p.group(m)


def no_fish():
    """Lantern fish, 13 m without her tail. She swims to the left. Origin: her middle."""
    p = Piece(231)
    N, K = 18, 18

    def rr(i):
        return 4.25 * math.sin(math.pi * (0.30 + 0.62 * i / N)) ** 0.8 * (1.0 if i % 2 else 0.88)

    def at(i, j):
        a = math.tau * (j + 0.5) / K
        return Vector((-5.4 + 11.6 * i / N, -math.cos(a) * rr(i) * 0.80, math.sin(a) * rr(i)))

    def light(i, j):
        s = math.sin(math.tau * (j + 0.5) / K)                         # 1 on her back, -1 on her belly
        u = i / N
        w = max(0.0, 1.0 - ((u - 0.36) * 1.75) ** 2) * max(0.0, 1.0 - ((s + 0.15) * 0.95) ** 2)
        k = 1.0 if i % 2 else 0.60
        return paperlight("#ff4a18" if (i // 2) % 2 else HOT, (0.16 + 0.84 * w) * k, w * w * (1.0 if i % 2 else 0.5))
    m = p.mark()
    paper(p, at, N, K, light)
    for q in (0, N):
        x, r = -5.4 + 11.6 * q / N, rr(q)
        lathe(p, [(r + 0.02, x - 0.18), (r + 0.22, x - 0.18), (r + 0.22, x + 0.18), (r + 0.02, x + 0.18)], 18, HONEY, WOOD)
        p.turn(90, "Y").size(1, 0.80, 1)
    p.group(m)
    p.halo(-1.2, 0.0, 8.5, HOT, 3.5, 18, 0.7)
    _jaw(p, 1).turn(13, "Y").move(-5.3, 0, 0.15)
    p.eye(-6.7, 2.1, 1.02, -2.35, iris="#ffd23a", n=20)
    # fins
    fan(p, [(-3.6, 5.6), (-2.2, 6.7), (-0.4, 7.0), (1.4, 6.4), (3.0, 5.2)], (0.2, 2.6), 0.3, JADE, RICE)
    fan(p, [(1.2, -4.6), (2.6, -5.0), (3.9, -4.3), (4.8, -3.2)], (2.6, -1.4), 0.3, JADE, RICE)
    # passengers
    m = p.mark()
    p.box(3.4, 1.8, 1.7, RICE, mat=PAPER, taper=1.25, side=shade(RICE, 0.8), bottom=True)
    p.decal(rect(3.6, 0.35, 0, 0.8), LACQ, PAPER, y=-1.04)
    cork(p, -0.7, -0.1, 0.9, 1.1, LACQ, "#3f6f64")
    cork(p, 0.8, 0.0, 0.9, 1.0, JADE, "#d9a03a")
    for x in (-1.7, 1.7):
        p.stick((x, 0, 1.6), (x * 1.3, 0, 4.2), 0.05, SOY, 4, PLASTIC)
    lantern(p, 2.5, 0.9, 0.42, AMB, -0.3, wire=0.5, tassel=False)
    p.group(m).move(-0.9, 0.0, -7.6)
    return p


def no_fishjaw():
    """Her lower jaw. Hinge at the origin."""
    return _jaw(Piece(235), -1)


def no_fishtail():
    """Her tail. Pivot where it joins, pointing right."""
    p = Piece(232)
    fan(p, [(4.4, 4.6), (5.0, 2.9), (4.4, 1.4), (4.3, 0.0), (4.4, -1.4), (5.0, -2.9), (4.2, -4.4)], (-0.2, 0.0), 0.0, LACQ, RICE)
    lathe(p, [(0.62, -0.35), (0.80, 0.0), (0.62, 0.4)], 10, HONEY, WOOD).turn(90, "Y")
    p.neon([(4.75, 4.6), (5.35, 2.9), (4.75, 1.4), (4.65, 0.0), (4.75, -1.4), (5.35, -2.9), (4.55, -4.4)], HOT, r=0.11, y=-0.15, glow=6)
    return p


def no_fishfin():
    """Side fin. Pivot at its root, pointing right and down."""
    p = Piece(233)
    fan(p, [(0.6, -3.0), (1.9, -2.9), (3.0, -2.2), (3.6, -1.0)], (0.0, 0.0), 0.0, JADE, RICE, 0.25)
    return p


def no_fishlure():
    """The light she carries in front of her. Pivot on her forehead."""
    p = Piece(234)
    worm(p, [(0, 0, 0), (-1.2, 0, 1.9), (-3.0, 0, 3.0), (-4.9, 0, 2.9), (-6.2, 0, 1.9), (-6.7, 0, 0.9)], [0.30, 0.24, 0.20, 0.16, 0.13, 0.10], "#a8301f", KNIT, 6, scale=0.8)
    lantern(p, -6.75, -0.75, 1.05, MINT, 0, h=1.9, n=12, pleats=4, glow=4.5, wire=0.2)
    return p


# --- last orders: the bar at the end of the road ---------------------------------------------------------------------------------------------
def lightbox(p, x0, x1, z0, z1, y, bulbs, reach, col=AMB, nx=8, nz=5, low=0.16):
    """Back-lit paper: brightest where the bulbs behind it are."""
    before = p._begin()
    V = [[p.bm.verts.new((x0 + (x1 - x0) * i / nx, y, z0 + (z1 - z0) * j / nz)) for j in range(nz + 1)] for i in range(nx + 1)]

    def c(v):
        w = max((max(0.0, 1.0 - math.hypot(v.co.x - bx, v.co.z - bz) / reach) for bx, bz in bulbs), default=0.0)
        return lin(paperlight(col, low + (1 - low) * w, w * w))
    for i in range(nx):
        for j in range(nz):
            f = p.bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            f[p.edge] = 2
            f.smooth = True
            for l in f.loops:
                q = c(l.vert)
                l[p.col] = (q[0], q[1], q[2], PULSE / 32.0)
                l[p.aux].uv = (0.2, 0.5)
    return p._end(before)


_d = [(-0.62, -1.0), (-0.62, 1.0), (0.05, 1.0), (0.52, 0.72), (0.74, 0.25), (0.74, -0.25), (0.52, -0.72), (0.05, -1.0)]
STROKES = dict(LETTERS, L=[([(-0.55, 1.0), (-0.55, -1.0), (0.62, -1.0)], False)],
               A=[([(-0.78, -1.0), (0.0, 1.0), (0.78, -1.0)], False), ([(-0.50, -0.30), (0.50, -0.30)], False)],
               T=[([(-0.76, 1.0), (0.76, 1.0)], False), ([(0.0, 1.0), (0.0, -1.0)], False)],
               R=[([(-0.62, -1.0), (-0.62, 1.0), (0.20, 1.0), (0.66, 0.74), (0.72, 0.38), (0.50, 0.04), (0.10, -0.08), (-0.62, -0.08)], False), ([(0.10, -0.08), (0.74, -1.0)], False)],
               D=[(_d, True)],
               E=[([(0.62, 1.0), (-0.58, 1.0), (-0.58, -1.0), (0.62, -1.0)], False), ([(-0.58, 0.02), (0.40, 0.02)], False)])


def word(p, body, x, y, z, size, color, r=0.2, gap=2.15, glow=5.5, every=None):
    """Neon handwriting: each letter bent from one or two tubes. (x, z) is the middle of the word, size half its height."""
    w = (len(body) - 1) * gap * size
    for i, ch in enumerate(body):
        if ch == " ":
            continue
        c = every[i % len(every)] if every else color
        for pts, cl in STROKES[ch]:
            p.neon([(x - w / 2 + i * gap * size + a * size, z + b * size) for a, b in pts], c, r=r, y=y, closed=cl, glow=glow)
    return p


def shade_(p, x, y, z, r, h, color, top, cord=SOY):
    """A big enamel lampshade, bulb and all. (x, z) is the middle of its rim; it hangs from `top`."""
    m = p.mark()
    lathe(p, [(r, 0.0, RICE), (r + 0.12, 0.25, RICE), (r * 0.96, 0.55), (r * 0.42, h * 0.72), (r * 0.20, h * 0.86), (r * 0.20, h), (0, h)], 18, color, PLASTIC)
    lathe(p, [(0.0, h * 0.62), (r * 0.40, h * 0.60), (r * 0.94, 0.05)], 18, "#ffd9a0", PLASTIC)
    p.ball(r * 0.24, "#ffe0a0", 10, 6, NEON).move(0, 0, h * 0.12)
    p.halo(0, -0.2, r * 1.9, "#ffb860", -r * 0.7, 16, 0.8)
    p.stick((0, 0, h), (0, 0, top - z), 0.12, cord, 5, PLASTIC)
    return p.group(m).move(x, y, z)


def no_gate():
    """Origin: the middle of the mouth at street level. The bar runs from x = 0 to 64, open towards us."""
    p = Piece(251)
    W, H, B = 64, 47.5, 20.0
    r = p.rng
    # back wall
    for i in range(4):
        p.sheet(rect(W / 4 - 0.16, H, W / 8 * (i * 2 + 1), 0), ("#5c1f18", "#52190f")[i % 2], t=0.6, bevel=0.15).move(0, B, 0)
    p._quad((-7, -3, H), (W + 7, 0, 0), (0, B + 3, 0), "#3a1812", CARD)                      # ceiling, seen from below
    for f in {f for v in p.last for f in v.link_faces}:
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
    for i in range(6):                                                                        # beams
        p.box(0.9, B + 2, 1.1, TEA, mat=WOOD, bottom=True).move(4 + i * 11.4, B / 2 - 1, H - 1.1)
    p.slab(W + 8, B + 3, 2.4, LACQ, layers=2, bottom=False).move(W / 2 - 3, -2.9, H)
    # the counter, and everybody who lives in it
    y0 = 16.8
    p.box(W, B - y0, 8.0, JADE, mat=PLASTIC, top=TEA).move(W / 2, (B + y0) / 2, 0)
    p.decal(rect(W, 0.9, W / 2, 6.6), RICE, PAPER, y=y0 - 0.03)
    p.decal(rect(W, 0.55, W / 2, 0.0), SOY, PLASTIC, y=y0 - 0.03)
    for i in range(12):
        x = 3.0 + i * 5.27
        k = i % 4
        if k == 2:                                                                            # a door
            p.sheet(rrect(2.5, 4.1, 0.5, x, 0.0, n=1), LACQ, t=0.25, mat=PLASTIC, bevel=0.08).move(0, y0 - 0.25, 0)
            p.sheet(circle(0.5, 10, x, 2.9), "#ffb04a", t=0, mat=PULSE).move(0, y0 - 0.29, 0)
            lantern(p, x + 2.0, 4.6, 0.42, (HOT, AMB)[i % 3 == 0], y0 - 0.7, tassel=False, wire=0.4)
            p.box(3.4, 1.4, 0.4, HONEY, mat=WOOD).move(x, y0 - 0.7, 0)
        else:
            win(p, x, 2.6, 2.3, 2.5, ("#ffb04a", "#ff9a3c", "#ffc06a")[k % 3], RICE, y0, n=2, soft_=0.4)
            if i in (1, 7, 9):
                awn(p, x, 6.2, 3.8, 1.3, 0.7, 5, LACQ, RICE, y=y0, hem=0.3)
    raft(p, W - 1.4, B - y0 + 0.4, 9.0, BAMB, 1.1, 1.0, y=y0 - 0.3, x=W / 2, n=34)
    # stools for somebody very tall
    for i, x in enumerate((10.5, 20.5, 43.0, 52.5)):
        c = (LACQ, JADE, "#d9962e", LACQ)[i]
        lathe(p, [(1.7, 0.0), (1.8, 0.3), (0.55, 0.8), (0.42, 4.6), (0.9, 5.3)], 10, TINC, TIN).move(x, 5.0, 0)
        m = p.mark()
        bcap(p, 0, 0, 2.35, c, 0, n=14)
        p.group(m).turn(-90, "X").move(x, 5.0, 5.2)
    # back bar: two light boxes with bottles, a clock in between
    for side, x0 in enumerate((8.2, 44.6)):
        x1 = x0 + 18.0
        z0, z1 = 12.0, 25.0
        lightbox(p, x0, x1, z0, z1, B - 0.12, [(x0 + 4.2, z0 + 5.5), (x0 + 13.8, z0 + 5.5)], 9.5, AMB if side == 0 else "#ff8a24")
        p.box(x1 - x0 + 1.6, 3.8, 0.8, HONEY, mat=WOOD, bottom=True).move((x0 + x1) / 2, B - 1.9, z0 - 0.8)
        p.sheet(rrect(x1 - x0 + 1.4, z1 - z0 + 1.0, 0.5, (x0 + x1) / 2, z0 - 0.3, n=1), HONEY, t=0.5, mat=WOOD, holes=[rect(x1 - x0, z1 - z0 - 0.2, (x0 + x1) / 2, z0)], bevel=0.12).move(0, B - 0.55, 0)
        x = x0 + 1.85
        for i, (h, rr, c, cc) in enumerate(((10.4, 1.55, JADE, LACQ), (8.2, 1.75, "#c8641c", RICE), (11.2, 1.30, "#a8261a", "#e0b050"), (9.0, 1.65, "#d9962e", JADE), (10.6, 1.4, PINE, "#e0b050"))[:: 1 if side == 0 else -1]):
            bottle(p, x, B - 2.3, z0, h, c, rr, cc, 10)
            lab = (RICE, LACQ, RICE, SOY, "#d9962e")[i]
            lathe(p, [(rr + 0.05, h * 0.16), (rr + 0.05, h * 0.44)], 10, lab, PAPER, a0=190, a1=350).move(x, B - 2.3, z0)
            if i in (0, 3):
                wrapped(p, ("fruit", "flower_b")[i == 3], x, B - 2.3, z0 + h * 0.30, rr + 0.06, h * 0.20, -90, n=4, on=lab)
            x += 3.58
        tin(p, 1.05, 1.9, TINC, (LACQ, JADE)[side], n=9)
        p.move(x0 + (x1 - x0) * (0.24, 0.78)[side], B - 1.6, z1 + 0.8)
    # the clock. Its hands are pieces of their own
    cx, cz = 35.4, 18.4
    m = p.mark()
    lathe(p, [(6.4, 0.0), (6.6, 0.5), (6.3, 1.0), (5.9, 1.05), (5.7, 0.55, "#e2c48a", PAPER), (0, 0.55)], 30, TINC, TIN).turn(90, "X")
    p.sheet(circle(3.5, 24), "#edd6a2", t=0, mat=PAPER).move(0, -0.59, 0)
    for i in range(12):
        a = math.tau * i / 12
        mcap(p, math.sin(a) * 4.7, math.cos(a) * 4.7, 0.62 if i % 3 == 0 else 0.36, LACQ if i % 3 == 0 else SOY, -0.6, 10)
    p.printed("fishbone", 0, -2.1, 0.9, -0.62, 0, "#b98a52")
    p.neon(circle(6.95, 30), AMB, r=0.17, y=-0.55, closed=True, glow=6)
    p.group(m).move(cx, B - 0.1, cz)
    # the word
    p.sheet(rrect(49.6, 10.4, 1.0, 36, 30.6, n=1), "#2a120d", t=0.7, bevel=0.2).move(0, B - 0.8, 0)
    word(p, "LAST ORDERS", 36, B - 1.3, 35.8, 2.3, HOT, 0.28, 1.86, 5.5)
    marquee(p, rrect(47.8, 8.8, 0.6, 36, 31.4, n=1), AMB, 3.4, 0.36, B - 0.95, 4)
    # lamps over the bar
    for x, c, z in ((16.6, JADE, 28.4), (35.4, LACQ, 27.4), (54.4, JADE, 28.4)):
        shade_(p, x, 9.5, z, 3.9, 3.8, c, H - 0.8)
    # on the counter
    bowl(p, 27.6, y0 + 0.9, 9.0, 2.3, LACQ, "#e8b352", 9, RICE)
    steam(p, 27.4, 12.0, 4.2, 3, 1.1, AMB, y0 + 0.6, 0.13, 6, 6, 0.36)
    for x, c in ((42.6, "#c9501e"), (44.1, "#5faa3a")):
        lathe(p, [(0.75, 0), (0.8, 2.3), (0.5, 2.6, RICE), (0.12, 3.6, RICE), (0, 3.6)], 10, c, PLASTIC).move(x, y0 + 0.8, 9.0)
    cork(p, 32.0, y0 + 0.6, 9.0, 1.9, LACQ, "#eadab0")
    cork(p, 39.2, y0 + 0.6, 9.0, 1.7, JADE, "#d9a03a")
    p.neon([(1.0, 7.75), (W - 1.0, 7.75)], MINT, r=0.13, y=y0 - 0.6, glow=6)
    # the far end: a bead curtain, and the light of the next town behind it
    before = p._begin()
    for i, (y, w) in enumerate(((2.0, 6.0), (8.0, 6.0))):
        for k in range(6):
            a, b = 5.8 * k, 5.8 * (k + 1)
            f = p.bm.faces.new([p.bm.verts.new(v) for v in ((W - 0.7, y + w, a), (W - 0.7, y, a), (W - 0.7, y, b), (W - 0.7, y + w, b))])
            f[p.edge] = 2
            for l, q in zip(f.loops, (k, k, k + 1, k + 1)):
                w_ = max(0.0, 1.0 - abs(q - 2.2) / 4.0)
                c = lin(paperlight(AMB, 0.2 + 0.8 * w_, w_ * w_))
                l[p.col] = (c[0], c[1], c[2], PULSE / 32.0)
                l[p.aux].uv = (0.2, 0.5)
    p._end(before)
    p.box(1.0, 7.5, H, "#521a12").move(W, 17.6, 0)
    p.box(1.0, 5.6, H, "#521a12").move(W, -0.6, 0)
    p.box(1.0, 14, H - 34.8, "#5c1f18", bottom=True).move(W, 8.4, 34.8)
    p.box(1.4, 14.6, 0.9, HONEY, mat=WOOD, bottom=True).move(W - 0.3, 8.4, 34.4)
    for i in range(9):
        y = 2.4 + i * 1.42
        l = 30.5 - 5.5 * math.sin(math.pi * i / 8)
        c = (LACQ, RICE, JADE)[i % 3]
        n = 7
        for k in range(n):
            z = 34.2 - l * (k + 0.5) / n
            q = l / n
            p.poly([(W - 1.1, y + 0.30, z), (W - 1.2, y, z - q * 0.46), (W - 1.1, y - 0.30, z), (W - 1.2, y, z + q * 0.46)], c if k % 2 else shade(c, 0.8), PLASTIC, both=True)
    # by the door: the frame of the shutter, its roll, a chain
    m = p.mark()
    L = 26.0
    ext(p, [(3.0, 0.0), (0.6, 0.0), (0.0, 0.7), (-0.5, 2.6, RICE, PLASTIC), (-0.5, 3.3, LACQ, PLASTIC), (0.0, 5.2), (0.9, 6.3), (3.0, 6.6)], -L / 2, L / 2, LACQ, PLASTIC, crease=60, ends=False)
    p._quad((-L / 2, 3.0, 0), (L, 0, 0), (0, -2.4, 0), SOY, PLASTIC)
    for f in {f for v in p.last for f in v.link_faces}:
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
    for i in range(13):
        bulb_phase(p, -L / 2 + 1.0 + i * 2.0, 0.62, 0.30, AMB, -0.25, 4.5, (i % 4) / 4)
    p.group(m)
    for s in (-1, 1):
        lathe(p, [(3.3, 0.0), (3.4, 0.35), (3.0, 0.5, RICE), (0.8, 0.5, LACQ), (0, 0.7, LACQ)], 16, LACQ, PLASTIC).turn(s * 90, "Y").move(s * L / 2, 2.7, 3.2)
    chop(p, (-L / 2 + 0.4, 1.4, -42.9), (-L / 2 + 0.4, 1.4, 0.2), 0.50, 0.62, BAMB, LACQ, n=8, tip_at=0.86)
    chop(p, (L / 2 - 0.4, 1.4, -42.9), (L / 2 - 0.4, 1.4, 0.2), 0.28, 0.40, BAMB, LACQ, n=8, tip_at=0.86)
    p.group(m).turn(-60, "Z").move(0, 8.5, 43.0)
    return p


def no_gatefront():
    """The near edge of the roof: cut board, an awning's worth of stripes, a row of lanterns."""
    p = Piece(252)
    W, H = 64, 47.5
    p.slab(W + 1, 1.8, 2.4, LACQ, layers=2, bottom=True).move(W / 2 + 0.5, -4.5, H)
    n = 20
    s = (W + 1) / n
    for i in range(n):
        x0 = i * s
        q = [(x0, 0.0)] + [(x0 + s * (0.5 - 0.5 * math.cos(math.pi * g / 5)), -1.0 - 1.5 * math.sin(math.pi * g / 5) ** 0.7) for g in range(0, 6)] + [(x0 + s, 0.0)]
        p.sheet(q, (LACQ, RICE)[i % 2], t=0.0, mat=PAPER).move(0, -4.62, H + 0.1)
    p.neon([(0.5, -4.8, H + 2.7), (W + 0.5, -4.8, H + 2.7)], HOT, r=0.22, glow=6)
    for i in range(5):
        lantern(p, 17.0 + i * 11.0, H - 5.0 - 0.7 * (i % 2), 1.6, (HOT, AMB)[i % 2], -3.6, wire=1.6)
    return p


def _slat(p, color, last=False):
    L, h = 24.6, 3.0
    ext(p, [(0.42, 0.0), (0.04, 0.06), (0.0, 0.35), (0.0, h * 0.62), (0.16, h * 0.70, shade(color, 0.55)), (0.16, h * 0.76), (0.0, h * 0.84), (0.05, h - 0.02), (0.42, h)], -L / 2, L / 2, color, PLASTIC, crease=50, ends=True)
    p._quad((L / 2, 0.42, 0), (-L, 0, 0), (0, 0, h), shade(color, 0.5), PLASTIC)
    if last:
        p.box(L, 0.7, 0.55, RICE, mat=PLASTIC, bottom=True).move(0, 0.2, -0.5)
        for x in (-7.0, 7.0):
            p.wire([(x - 1.0, 0.0, 0.8), (x - 0.9, -0.6, 1.0), (x + 0.9, -0.6, 1.0), (x + 1.0, 0.0, 0.8)], 0.13, TINC, TIN, k=5)
        p.wire([(0, 0.2, -0.4), (0.05, 0.2, -2.4)], 0.09, RICE, KNIT, k=4)
        p.wire([(0.05 + 0.45 * math.cos(math.radians(a)), 0.2, -2.9 + 0.5 * math.sin(math.radians(a))) for a in range(90, 450, 45)], 0.11, LACQ, PLASTIC, closed=True, k=4)
    else:
        for x in (-10.5, -3.5, 3.5, 10.5):
            mcap(p, x, h * 0.36, 0.42, RICE, 0.0, 8)
    return p


def no_slat():
    """One slat of the shutter, 24.6 m wide, 3 m high. Origin: middle of its lower edge."""
    return _slat(Piece(253), JADE)


def no_slatend():
    return _slat(Piece(254), JADE, True)


def no_hand():
    """A clock hand. It was a chopstick before it had responsibilities. Points up."""
    p = Piece(255)
    chop(p, (0, 0, -1.4), (0, 0, 5.0), 0.42, 0.20, SOY, LACQ, n=6, tip_at=0.86)
    lathe(p, [(0.62, 0.0), (0.66, 0.25), (0, 0.45)], 10, TINC, TIN).turn(90, "X").move(0, -0.2, 0)
    return p


def no_bell():
    """Last orders, please. Hangs from the origin."""
    p = Piece(256)
    p.wire([(0.5 * math.cos(math.radians(a)), 0, -0.5 + 0.5 * math.sin(math.radians(a))) for a in range(0, 360, 45)], 0.16, SOY, PLASTIC, closed=True, k=5)
    lathe(p, [(0.0, -1.0), (0.9, -1.15), (1.5, -1.9), (1.75, -3.2, LACQ, PLASTIC), (1.82, -3.5), (2.5, -4.5), (2.55, -4.8), (2.2, -4.7, SOY), (1.2, -2.2, SOY), (0, -1.6)][::-1], 18, "#c98a36", TIN)
    p.stick((0, 0, -2.0), (0, 0, -5.0), 0.13, SOY, 5, TIN)
    p.ball(0.5, "#c98a36", 9, 6, TIN).move(0, 0, -5.2)
    p.wire([(0, 0, -5.6), (0.1, 0, -8.4)], 0.10, RICE, KNIT, k=4)
    p.tube(0.32, 1.0, LACQ, 7, r2=0.22, mat=KNIT).move(0.1, 0, -9.3)
    return p


# --- weather, home-made ----------------------------------------------------------------------------------------------------------------
def no_pot():
    """The pot that breathes. Stands on the street; its rim is 4.3 m up."""
    p = Piece(261)
    for i in range(3):                                                 # gas ring
        a = math.radians(-90 + i * 120)
        p.box(0.7, 0.7, 0.9, TIND, mat=TIN).move(math.cos(a) * 2.0, math.sin(a) * 2.0, 0)
    lathe(p, [(2.5, 0.75), (2.7, 0.85), (2.5, 1.0), (0, 1.0)], 16, TIND, TIN)
    for i in range(7):
        a = math.radians(-160 + i * 23.3)
        m = p.mark()
        p.sheet([(-0.26, 0), (0.26, 0), (0.07, 0.75 + 0.2 * (i % 2))], (EMBER, "#ffb030")[i % 2], t=0, mat=PULSE)
        p.group(m).turn(math.degrees(a) + 90, "Z").move(math.cos(a) * 2.35, math.sin(a) * 2.35, 0.62)
    p.halo(0, 0.9, 3.4, EMBER, -2.5, 14, 0.7)
    lathe(p, [(2.1, 1.05, "#241d1c"), (2.65, 1.35), (2.85, 2.2), (2.86, 2.9, RICE), (2.86, 3.15), (2.80, 3.9, TINC, TIN), (3.0, 4.05, TINC, TIN), (3.0, 4.25, TINC, TIN), (2.75, 4.3, TINC, TIN), (2.62, 3.95, "#c9560e", PULSE), (0, 3.95)], 26, JADE, PLASTIC, crease=50)
    m = p.mark()
    p.sheet(circle(0.98, 18), SOY, t=0.0, mat=PAPER)
    steam(p, 0, -0.55, 1.25, 3, 0.45, HOT, -0.16, 0.055, 5, 5, 0.12)
    p.group(m).turn(5, "X").move(0, -2.93, 2.2)
    for s in (-1, 1):
        p.wire([(s * (2.8 + 0.85 * math.sin(math.radians(t))), -0.6 * math.cos(math.radians(t)), 3.35) for t in range(0, 181, 30)], 0.17, SOY, PLASTIC, k=6)
    for i, x in enumerate((-1.9, -1.45, 1.65)):                          # it boils over a bit
        y = -math.sqrt(2.9 ** 2 - x * x)
        worm(p, [(x * 0.8, y * 0.75, 4.1), (x, y * 0.98, 4.45), (x * 1.04, y * 1.05, 4.1), (x * 1.02, y * 1.03, 3.3 - 0.5 * (i % 2))], [0.13] * 4, "#f2c566", PLASTIC, 5)
    for i in range(5):
        a = i * 1.26 + 0.4
        dumpling_(p, math.cos(a) * 1.5, math.sin(a) * 1.5, 3.95, 0.72)
    return p


def dumpling_(p, x, y, z, r=0.7, color="#f0dcae", n=9):
    lathe(p, [(0, 0), (r * 0.72, 0.0), (r, r * 0.34), (r * 0.86, r * 0.80), (r * 0.12, r * 1.35), (r * 0.22, r * 1.55), (0, r * 1.5)], n, color, PAPER, stripes=(color, shade(color, 0.86)), smooth_=False)
    return p.move(x, y, z)


def no_potlid():
    """Its lid. Never quite shut. Origin: the middle of the rim."""
    p = Piece(262)
    lathe(p, [(0, 0.02, "#7a4a20"), (2.7, 0.0), (3.05, 0.05), (3.05, 0.25), (2.2, 0.75, RICE), (2.05, 0.82), (0.9, 1.22), (0.35, 1.3, SOY), (0.3, 1.6, SOY), (0.62, 1.85, SOY), (0.55, 2.2, SOY), (0, 2.3)], 26, LACQ, PLASTIC, crease=50)
    return p


def no_grill():
    """Charcoal. Half a tin, a night's worth of heat."""
    p = Piece(263)
    L = 5.3
    for x in (-3.9, 3.9):
        chop(p, (x - 0.9, -1.0, 0), (x + 0.5, -1.0, 2.2), 0.17, 0.19, BAMB)
        chop(p, (x + 0.9, -0.95, 0), (x - 0.5, -0.95, 2.2), 0.17, 0.19, shade(BAMB, 0.8))
        lash(p, x, -1.0, 1.35, 0.32, 0.35, LACQ)
    a = [(-1.55 * math.cos(math.radians(t)), 2.75 - 1.55 * math.sin(math.radians(t))) for t in range(90, -1, -18)]
    ext(p, a[::1] + [(-1.62, 2.86), (-1.45, 2.92)], -L, L, "#57504c", TIN, crease=70, ends=False)
    p.sheet([(q[0], q[1]) for q in [(1.55, 2.75)] + [(1.55 * math.cos(math.radians(t)), 2.75 - 1.55 * math.sin(math.radians(t))) for t in range(18, 180, 18)] + [(-1.55, 2.75)]][::-1], "#4a4340", t=0, mat=TIN)
    for v in p.last:
        v.co = Vector((-L, v.co.x, v.co.z))
    p.sheet([(q[0], q[1]) for q in [(1.55, 2.75)] + [(1.55 * math.cos(math.radians(t)), 2.75 - 1.55 * math.sin(math.radians(t))) for t in range(18, 180, 18)] + [(-1.55, 2.75)]], "#4a4340", t=0, mat=TIN)
    for v in p.last:
        v.co = Vector((L, v.co.x, v.co.z))
    p.decal(rect(7.6, 0.55, 0, 1.9), LACQ, PAPER, y=-1.42)
    # embers
    before = p._begin()
    r = p.rng
    n = 14
    for i in range(n):
        x = -L + 2 * L * (i + 0.5) / n
        q = r.uniform(0.42, 0.62)
        p.ball(q, ("#ff5a14", "#ff8a1c", "#3a2420", "#ff4210")[i % 4], 6, 3, PULSE if i % 4 != 2 else CORK, z1=0.55).move(x, r.uniform(-0.7, 0.1), 2.55)
    p._quad((-L, -1.4, 2.66), (2 * L, 0, 0), (0, 2.8, 0), "#d9430c", PULSE)
    for i in range(9):
        x = -4.6 + i * 1.15
        p.sheet([(x - 0.30, 2.8), (x + 0.30, 2.8), (x + 0.12 * (-1) ** i, 3.45 + 0.35 * (i % 3))], (EMBER, "#ffa62a")[i % 2], t=0, mat=PULSE).move(0, 0.2, 0)
    p.halo(0, 3.1, 6.0, EMBER, -1.8, 18, 0.9)
    for z in (3.35,):
        for y in (-1.2, 1.2):
            p.stick((-L - 0.3, y, z), (L + 0.3, y, z), 0.09, TIND, 5, TIN)
        for x in (-L, L):
            p.stick((x, -1.2, 2.8), (x, -1.2, z), 0.08, TIND, 4, TIN)
    for i in range(5):                                                  # skewers
        x = -4.0 + i * 2.0
        p.stick((x, -2.5, 3.52), (x + 0.1, 1.9, 3.62), 0.06, BAMB, 4, WOOD)
        for k in range(3):
            c, mt = (("#6fae3f", KNIT), ("#d9a94c", CORK), (LACQ, KNIT))[(i + k) % 3]
            y = -1.5 + k * 0.95
            if (i + k) % 3 == 1:
                p.box(0.72, 0.70, 0.62, c, mat=mt, bottom=True).move(x + 0.03, y, 3.24)
            else:
                p.ball(0.42, c, 7, 5, mt).move(x + 0.03, y, 3.56)
    return p


def bolt_(p, x, z, r, y=0.0, color=TINC):
    """A hex bolt on its washer, for less."""
    p.sheet(circle(r * 1.6, 10, x, z), shade(color, 0.6), t=r * 0.25, mat=TIN, bevel=0).move(0, y - r * 0.25, 0)
    p.sheet(circle(r, 6, x, z, a0=p.rng.uniform(0, 1)), color, t=r * 0.6, mat=TIN, bevel=r * 0.14).move(0, y - r * 0.85, 0)


def no_ac():
    """The neighbourhood's cold air. Hangs from four sky lanterns; the origin is where it comes out."""
    p = Piece(264)
    W, H, D = 17.0, 6.0, 4.6
    c = "#93b5a6"
    p.box(W, D, H, c, mat=PLASTIC, side=shade(c, 0.75), top=shade(c, 1.05)).move(0, 0.4, 0.6)
    p.sheet(rrect(W + 0.4, H + 0.3, 0.7, 0, 0.45, n=2), c, t=0.4, mat=PLASTIC, holes=[circle(2.25, 20, 4.6, 3.75)], bevel=0.12).move(0, -2.3, 0)
    p.sheet(circle(2.3, 20, 4.6, 3.75), "#1d1614", t=0, mat=TIN).move(0, -1.93, 0)
    p.sheet(circle(2.65, 24, 4.6, 3.75), TINC, t=0.25, mat=TIN, holes=[circle(2.2, 24, 4.6, 3.75)], bevel=0.08).move(0, -2.5, 0)
    for k in range(4):                                                  # vents
        p.decal(rrect(7.4, 0.42, 0.2, -3.6, 4.1 + k * 0.62 - 0.6, n=1), "#1d1614", PLASTIC, y=-2.33)
    p.decal(rect(W + 0.3, 0.5, 0, 1.15), LACQ, PAPER, y=-2.33)
    m = p.mark()                                                       # a snowflake, for those who cannot feel it
    p.sheet(circle(1.45, 20), SOY, t=0.15, bevel=0.05)
    for a in (0, 60, 120):
        x, z = math.cos(math.radians(a + 30)) * 1.0, math.sin(math.radians(a + 30)) * 1.0
        p.neon([(-x, -z), (x, z)], MINT, r=0.075, y=-0.25, glow=6)
    p.group(m).move(-5.4, -2.5, 2.6)
    p.printed("barcode", -1.9, 1.95, 0.8, -2.36, 0, c)
    for x in (-7.9, 7.9):
        bolt_(p, x, 5.9, 0.28, -2.32, TIND)
        bolt_(p, x, 1.9, 0.28, -2.32, TIND)
    # the mouth: flaps and icicles
    p._quad((-W / 2 + 0.5, 2.4, 0.5), (W - 1, 0, 0), (0, -4.4, 0), "#141a1a", PLASTIC)
    for i in range(4):
        y = -1.9 + i * 1.2
        p._quad((-W / 2 + 0.6, y, 0.65), (W - 1.2, 0, 0), (0, -0.5, -0.75), shade(c, 0.9), PLASTIC)
    r = p.rng
    for i in range(16):
        x = -W / 2 + 0.6 + i * (W - 1.2) / 15 + r.uniform(-0.2, 0.2)
        l = r.uniform(0.7, 2.3)
        lathe(p, [(0.0, -l), (0.10, -l * 0.6), (0.24, 0.0)], 5, "#a9e0cf", GLASS).move(x, -2.35, 0.55)
    # what holds it up
    for i, (x, z, q) in enumerate(((-7.0, 13.2, 2.1), (-2.4, 16.4, 2.4), (2.6, 14.0, 2.2), (7.2, 16.0, 2.0))):
        p.stick((x * 0.95, 0.2, 6.5), (x, 0.4, z - q * 1.2), 0.07, SOY, 4, PLASTIC)
        u = lambda f, w: paperlight(AMB if i % 2 else HOT, f, w)
        lathe(p, [(q * 0.55, 0.0, u(1.0, 1.0)), (q * 0.86, q * 0.7, u(0.85, 0.7)), (q, q * 1.5, u(0.55, 0.3)), (q * 0.86, q * 2.1, u(0.36, 0.1)), (q * 0.45, q * 2.5, u(0.26, 0)), (0, q * 2.55, u(0.22, 0))], 9, AMB, PULSE, blend=True, smooth_=False).move(x, 0.4, z - q * 1.25)
        p.halo(x, z, q * 2.4, AMB if i % 2 else HOT, -q * 0.8, 12, 0.55)
    return p


def no_fan():
    """Six blades. Turns about the axis towards us."""
    p = Piece(265)
    for i in range(6):
        m = p.mark()
        o = [(0.25, -0.16), (1.9, -0.55), (2.05, 0.05), (1.7, 0.45), (0.25, 0.20)]
        p.poly([(x, -0.12 + z * 0.55, z) for x, z in o], TINC, TIN, both=False)
        p.group(m).turn(i * 60, "Y")
    p.ball(0.42, LACQ, 10, 6, PLASTIC).move(0, -0.2, 0)
    return p


# --- things that wave, pour, toss and dance ----------------------------------------------------------------------------------------------------
def canarm(p, L, r0, r1, k, cols, hand=None):
    """An arm of tins on a string, pointing right, joint at the origin."""
    m = p.mark()
    h = L / k
    for i in range(k):
        r = r0 + (r1 - r0) * i / max(1, k - 1)
        e = 0.10
        lathe(p, [(r * 0.5, h * i + 0.05), (r + e, h * i + 0.08), (r + e, h * i + 0.26), (r, h * i + 0.32, cols[i % len(cols)], PAPER), (r, h * (i + 1) - 0.32), (r + e, h * (i + 1) - 0.26), (r + e, h * (i + 1) - 0.08), (r * 0.5, h * (i + 1) - 0.05)], 11, TINC, TIN, crease=50)
    p.group(m).turn(90, "Y")
    p.ball(r0 * 0.75, SOY, 9, 6, PLASTIC)
    return p.group(m)


def no_lucky():
    """The doorman of the quarter: six tins and a lemonade for a hat, glad to see you. Origin: between his feet. The arm that waves is separate; its shoulder is at (-4.9, 15.4)."""
    p = Piece(271)
    tray(p, 13.5, 7.0, 2.2, TINC, 0.6, 2.2, y=0.6, band=LACQ)
    p.printed("sardines", 0, 1.05, 1.15, 0.12, 0, LACQ)
    for s in (-1, 1):
        tin(p, 1.75, 4.6, TINC, (JADE, "#d9962e")[s > 0], n=14, trim=RICE)
        p.move(s * 2.35, 3.8, 2.2)
    tin(p, 4.5, 9.6, TINC, "#d8b26a", "noodle", n=26, trim=LACQ, ph=4.6)
    p.move(0, 4.4, 6.9)
    p.tube(1.5, 0.9, TIND, 12, mat=TIN).move(0, 4.2, 16.4)
    tin(p, 3.35, 5.6, TINC, PINE, n=22, trim=JADE)
    p.move(0, 4.0, 17.2)
    on = lambda x, z, d=0.34: (x, 4.0 - math.sqrt(max(3.4 ** 2 - x * x, 0.1)) - d, z)
    for s in (-1, 1):                                                  # a happy face, in lights
        p.neon([on(s * 1.42 + 0.66 * math.cos(math.radians(a)), 20.45 + 0.62 * math.sin(math.radians(a))) for a in range(15, 166, 30)], AMB, r=0.13, glow=5)
        m = p.mark()
        mcap(p, 0, 0, 0.42, LACQ, 0, 10)
        p.group(m).turn(s * 46, "Z").move(s * 2.45, 4.0 - 2.38, 19.15)
        lathe(p, [(1.05, 0.0), (1.10, 0.3), (0.85, 0.55), (0, 0.6)], 14, LACQ, PLASTIC).turn(s * 90, "Y").move(s * 3.3, 4.0, 20.0)
    p.neon([on(1.35 * math.cos(math.radians(a)), 19.35 + 0.95 * math.sin(math.radians(a))) for a in range(200, 341, 20)], AMB, r=0.13, glow=5)
    m = p.mark()                                                       # his hat: a lemonade to go
    lathe(p, [(3.9, 0.0, RICE), (4.0, 0.25, RICE), (2.5, 0.45), (2.1, 4.0), (2.45, 4.0, RICE), (2.5, 4.5, RICE), (2.1, 4.75, RICE), (0, 4.75, RICE)], 20, LACQ, PLASTIC, crease=50)
    for i in range(6):
        a = math.radians(-160 + i * 28)
        p._quad((math.cos(a - 0.10) * 2.47, math.sin(a - 0.10) * 2.47, 0.55), (math.cos(a + 0.10) * 2.47 - math.cos(a - 0.10) * 2.47, math.sin(a + 0.10) * 2.47 - math.sin(a - 0.10) * 2.47, 0), (-math.cos(a) * 0.36, -math.sin(a) * 0.36, 3.4), RICE, PAPER)
    worm(p, [(0.4, 0, 4.7), (0.55, 0, 6.6), (0.7, 0, 7.9), (1.2, 0, 8.7), (2.2, 0, 9.1), (3.5, 0, 9.3)], [0.30] * 6, JADE, PLASTIC, 8, cols=(JADE, RICE))
    p.group(m).turn(-9, "Y").move(-0.3, 4.0, 22.7)
    # the arm that carries supper
    canarm(p, 4.4, 1.05, 0.95, 2, (LACQ, RICE)).turn(38, "Y").move(5.0, 4.2, 15.2)
    canarm(p, 4.6, 0.92, 0.80, 2, (JADE, RICE)).turn(-62, "Y").move(8.5, 4.0, 12.5)
    lathe(p, [(0.6, 0.0), (3.1, 0.12), (3.35, 0.42), (3.2, 0.42), (3.0, 0.28), (0, 0.28)], 20, TINC, TIN).move(11.0, 3.6, 16.7)
    lathe(p, [(0.9, 0.3), (1.6, 0.9, RICE), (1.8, 1.3), (1.95, 1.75), (1.72, 1.6, "#e8a03a", PULSE), (0, 1.6)], 14, LACQ, PLASTIC).move(10.8, 3.4, 16.7)
    steam(p, 10.8, 18.9, 2.8, 3, 0.85, AMB, 3.0, 0.11, 5.5, 5, 0.26)
    bottle(p, 13.0, 3.6, 17.0, 2.0, JADE, n=7)
    # around his feet
    lantern(p, -7.6, 4.6, 0.95, HOT, 1.6)
    lantern(p, 7.6, 3.9, 0.75, AMB, 1.6)
    p.stick((-7.6, 1.6, 2.2), (-7.6, 1.6, 3.8), 0.07, SOY, 4, PLASTIC)
    p.stick((7.6, 1.6, 2.2), (7.6, 1.6, 3.2), 0.07, SOY, 4, PLASTIC)
    return p


def no_luckyarm():
    return live(canarm(Piece(272), 5.0, 1.08, 0.98, 2, (LACQ, RICE)))


def no_luckyhand():
    """Forearm and a hand made of a bottle cap and straws. Elbow at the origin, pointing right."""
    p = Piece(273)
    canarm(p, 4.6, 0.95, 0.80, 2, (JADE, RICE))
    bcap(p, 5.9, 0, 1.45, LACQ, -0.2, n=14)
    p.tube(1.35, 0.5, LACQ, 12, mat=PLASTIC, axis="Y").move(5.9, 0.35, 0)
    for i, a in enumerate((-52, -20, 12, 44)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        worm(p, [(5.9 + c * 1.1, 0.1, s * 1.1), (5.9 + c * 2.0, 0.1, s * 2.0), (5.9 + c * 2.9, 0.1, s * 2.9)], [0.27] * 3, RICE, PLASTIC, 7, cols=(RICE, LACQ))
    return live(p)


def no_ladlestand():
    """A gallows for a spoon, and the bowl it fills. The spoon hangs from (-1.0, 30.5)."""
    p = Piece(274)
    for s in (-1, 1):
        chop(p, (s * 14.6, 6.4, 0), (s * 12.0, 5.2, 33.0), 0.42, 0.50, shade(BAMB, 0.7))
        chop(p, (s * 14.0, 3.4, 0), (s * 11.8, 4.4, 34.2), 0.52, 0.62, BAMB, LACQ if s < 0 else JADE, tip_at=0.90)
        lash(p, s * 12.05, 4.6, 31.4, 0.95, 1.3, LACQ, n=8)
        lash(p, s * 13.2, 4.4, 14.0, 0.95, 1.1, JADE, n=8)
    chop(p, (-15.0, 3.7, 31.3), (15.2, 3.7, 32.0), 0.46, 0.56, HONEY, LACQ, tip_at=0.92)
    chop(p, (-14.6, 3.9, 13.6), (15.0, 3.9, 14.4), 0.34, 0.40, HONEY)
    garland(p, (-12.6, 3.2, 31.0), (-1.4, 3.2, 31.3), 1.7, 4, 0.55)
    garland(p, (0.0, 3.2, 31.3), (12.8, 3.2, 31.4), 1.7, 4, 0.55)
    # the bowl on its tins
    for x, y, c in ((2.6, 4.0, LACQ), (10.0, 4.0, "#d9962e"), (6.2, 8.4, JADE)):
        tin(p, 1.9, 3.4, TINC, c, n=12, trim=RICE)
        p.move(x, y, 0)
    lathe(p, [(2.6, 3.4, SOY), (2.8, 4.1, JADE), (5.4, 5.4, JADE), (6.6, 7.4, RICE), (6.8, 8.1, JADE), (7.1, 9.9, "#e0b050"), (7.25, 10.1, "#e0b050"), (7.0, 10.3, SOY), (6.4, 9.4, "#ff8a24", PULSE), (0, 9.4, )], 28, JADE, PLASTIC, crease=50)
    p.move(6.4, 5.6, 0)
    p.neon([(6.4 + math.cos(math.radians(a)) * 7.3, 5.6 + math.sin(math.radians(a)) * 7.3, 10.2) for a in range(184, 357, 17)], AMB, r=0.14, glow=6)
    m = p.mark()
    p.sheet(rrect(4.4, 2.3, 0.5, 0, -1.15, n=2), LACQ, t=0.1, mat=PAPER, bevel=0.03)
    p.printed("fishbone", 0, 0, 1.25, -0.04, 0, LACQ)
    p.group(m).turn(-12, "X").turn(-5, "Y").move(6.4, -1.05, 6.7)
    # an audience with spoons
    for x, s, c in ((-10.4, 1.9, "#eadab0"), (-7.6, 1.6, "#3f6f64"), (-4.8, 1.8, "#d9a03a")):
        cork(p, x, 2.6, 0, s, (LACQ, JADE, LACQ)[int(x) % 3], c)
    crate(p, -9.0, 4.6, 0, 3.4, 1.7, 2.2, "#d9962e", 4, "#2f9e6e")
    return p


def no_ladle():
    """Nineteen metres of ladle. Hangs by the origin: handle to the upper left, cup to the right."""
    p = Piece(275)
    p.wire([(0, 0.0, 1.2), (0.0, 0, 0.0)], 0.16, SOY, KNIT, k=5)
    lash(p, 0, 0, 0.0, 0.62, 0.8, LACQ, axis="X", n=8)
    a = [(-11.8, 0, 9.6), (-10.8, 0, 10.0), (-9.6, 0, 9.0), (-6.0, 0, 5.4), (0.0, 0, 0.0), (3.4, 0, -3.2), (5.0, 0, -4.4), (6.0, 0, -4.6)]
    worm(p, a, [0.30, 0.36, 0.42, 0.44, 0.44, 0.44, 0.44, 0.44], TINC, PLASTIC, 8, cols=(LACQ, LACQ, LACQ, "#c4c8c6", "#c4c8c6", "#c4c8c6", "#c4c8c6"))
    lathe(p, [(0.0, -2.9), (1.5, -2.6), (2.7, -1.5), (3.2, 0.0), (3.4, 0.1), (3.4, 0.35), (3.0, 0.3), (2.7, -0.55, "#ff8a24", PULSE), (0, -0.55)], 22, TINC, TIN, crease=50).move(8.8, 0, -4.6)
    p.neon([(8.8 + math.cos(math.radians(t)) * 3.5, math.sin(math.radians(t)) * 3.5, -4.25) for t in range(190, 351, 20)], AMB, r=0.11, glow=6)
    return p


def no_pour():
    """Neon soup on its way down: 12 m of it, hanging from the origin."""
    p = Piece(276)
    for i, (x, l, r, c) in enumerate(((-0.9, 11.0, 0.22, AMB), (-0.3, 12.0, 0.30, HOT), (0.35, 12.0, 0.30, AMB), (0.95, 10.6, 0.20, HOT))):
        p.neon([(x * (1 - 0.35 * t / 8) + 0.14 * math.sin(t * 1.3 + i * 2), -0.2 * (i % 2), -l * t / 8) for t in range(9)], c, r=r, glow=5)
    return p


def no_bridge():
    """Twenty-five metres of footbridge, chopsticks and string lights. The deck is at z = 0; one pair of legs, on the left."""
    p = Piece(277)
    L = 25.0
    p.box(L, 3.6, 0.5, shade(BAMB, 0.75), mat=WOOD, bottom=True, top=shade(BAMB, 0.9)).move(L / 2, 1.8, -0.5)
    p._quad((0, -0.12, -0.62), (L, 0, 0), (0, 0, 0.74), LACQ, PLASTIC)
    for i in range(6):
        x = i * L / 5
        p.stick((x, -0.1, -0.5), (x, -0.1, 3.4), 0.16, BAMB, 5, WOOD)
        if i < 5:
            a, b = (0.0, 3.3) if i % 2 else (3.3, 0.0)
            p.stick((x, -0.05, a), (x + L / 5, -0.05, b), 0.13, shade(BAMB, 0.85), 5, WOOD)
    chop(p, (-0.8, -0.2, 3.3), (L + 0.8, -0.2, 3.4), 0.19, 0.22, BAMB, LACQ, tip_at=0.94)
    chop(p, (L, 3.5, 3.3), (0, 3.5, 3.4), 0.16, 0.18, shade(BAMB, 0.7))
    garland(p, (0, -0.5, -0.4), (L / 2, -0.5, -0.4), 2.4, 5, 0.50)
    garland(p, (L / 2, -0.5, -0.4), (L, -0.5, -0.4), 2.4, 5, 0.50)
    line(p, (0, -0.4, 6.9), (L, -0.4, 6.9), 2.0, 10, 0.10, SOY)
    for i in range(1, 12):                                             # bulbs overhead
        t = i / 12
        bulb_phase(p, L * t, 6.72 - 8.0 * t * (1 - t), 0.19, (AMB, HOT, AMB, MINT)[i % 4], -0.45, 4.5, 0.0)
    for y in (0.4, 3.2):
        chop(p, (0, y, -34), (0, y, 7.0), 0.46, 0.34, shade(BAMB, 0.95 if y < 1 else 0.65), LACQ if y < 1 else None, tip_at=0.94)
    lash(p, 0, 0.4, 0.0, 0.72, 0.9, LACQ, n=8)
    lash(p, 0, 0.4, -14.0, 0.72, 0.8, JADE, n=8)
    lantern(p, 0, -5.6, 1.05, HOT, -0.5, wire=1.4)
    return p


def no_walker():
    """On his way home with a lantern."""
    p = Piece(278)
    cork(p, 0, 0, 0, 1.55, LACQ, "#3f6f64")
    p.stick((0.5, -0.3, 1.5), (1.5, -0.3, 2.9), 0.06, BAMB, 4, WOOD)
    lantern(p, 1.5, 1.9, 0.42, AMB, -0.3, wire=0.3, tassel=False)
    return p


def _eel(p, x0, x1, r0, r1, n=6, k=14, tip=False):
    """A length of paper eel along x, lit from inside, jade with an amber belly."""
    before = p._begin()
    rows = []
    for i in range(n + 1):
        u = i / n
        r = (r0 + (r1 - r0) * u) * (1.0 if i % 2 else 0.90)
        rows.append([p.bm.verts.new((x0 + (x1 - x0) * u, -math.sin(math.tau * j / k) * r * 0.86, -math.cos(math.tau * j / k) * r)) for j in range(k)])
    for i in range(n):
        for j in range(k):
            m = (j + 1) % k
            f = p.bm.faces.new((rows[i][j], rows[i][m], rows[i + 1][m], rows[i + 1][j]))
            f.normal_update()
            mid = Vector((f.calc_center_median().x, 0, 0))
            if f.normal.dot(f.calc_center_median() - mid) < 0:
                f.normal_flip()
            f[p.edge] = 2
            for l in f.loops:
                h = -l.vert.co.z / max(r0, r1)                          # 1 below, -1 above
                ring = [v for v in rows[i + 1]]
                w = max(0.0, 1.0 - abs(h) * 0.9)
                lit = 1.0 if (l.vert in ring) == (i % 2 == 0) else 0.45
                c = lin(paperlight(MINT if h < 0.45 else AMB, (0.22 + 0.62 * w) * lit, w * w * 0.7 * lit))
                l[p.col] = (c[0], c[1], c[2], PULSE / 32.0)
                l[p.aux].uv = (0.4, 0.5)
    return p._end(before)


def no_eelhead():
    """A paper eel, the pride of the fire brigade. Head: joint at the origin, looking right."""
    p = Piece(279)
    _eel(p, -0.3, 3.2, 1.75, 2.15, 4)
    _eel(p, 3.2, 6.4, 2.15, 1.15, 4)
    p.ball(1.16, "#1f7a52", 12, 6, PAPER, squash=1.0).move(6.35, 0, 0)
    p.wire([(7.1, -0.9, -0.55), (6.0, -1.36, -0.72), (4.8, -1.70, -0.50), (3.7, -1.86, 0.05)], 0.12, SOY, PLASTIC, k=5)
    p.eye(4.75, 0.72, 0.72, -1.72, iris="#ffb42e", n=16)
    for x, z in ((1.2, 0.9), (2.3, 1.35), (1.7, -0.1)):
        mcap(p, x, z, 0.26, RICE, -1.55, 8)
    fan(p, [(-0.2, 3.0), (1.0, 3.7), (2.3, 3.7), (3.4, 3.0)], (1.7, 1.5), 0.0, LACQ, RICE, 0.2)
    p.stick((1.6, 0.2, -6.5), (1.6, 0.2, -1.6), 0.11, BAMB, 5, WOOD)
    return p


def no_eelseg():
    """3.4 m of eel, joint at the origin, on a stick."""
    p = Piece(280)
    _eel(p, -3.55, 0.15, 1.70, 1.75, 4)
    fan(p, [(-3.0, 2.7), (-1.7, 3.0), (-0.4, 2.7)], (-1.7, 1.4), 0.0, LACQ, RICE, 0.18)
    mcap(p, -1.7, 0.35, 0.34, RICE, -1.44, 8)
    p.stick((-1.7, 0.2, -6.5), (-1.7, 0.2, -1.6), 0.11, BAMB, 5, WOOD)
    return p


def no_eeltail():
    p = Piece(281)
    _eel(p, -4.6, 0.15, 0.30, 1.70, 5)
    fan(p, [(-6.6, 2.0), (-7.0, 0.8), (-6.7, -0.5), (-6.2, -1.5)], (-4.4, 0.0), 0.0, LACQ, RICE, 0.2)
    p.stick((-1.2, 0.2, -6.5), (-1.2, 0.2, -1.3), 0.11, BAMB, 5, WOOD)
    return p


def no_bearer():
    """Fire brigade, off duty. Holds a stick."""
    p = Piece(282)
    cork(p, 0, 0.3, 0, 1.75, LACQ, "#a3402a")
    p.stick((0.0, -0.5, 1.1), (0.0, -0.3, 2.2), 0.20, "#e0b67c", 5, WOOD)
    return p


def no_wokstove():
    """Wok station. The pan swings from (-1.5, 11.0)."""
    p = Piece(283)
    lathe(p, [(5.6, 0.0), (5.8, 0.5), (5.5, 0.9), (5.5, 1.6, "#b8402a", PAPER), (5.5, 5.6), (5.5, 6.0), (6.0, 6.5), (6.0, 7.1), (5.2, 7.2), (4.4, 6.2, "#c9430c", PULSE), (0, 6.2)], 24, TIND, TIN, crease=50).move(0, 6.0, 0)
    p.sheet(rrect(3.8, 2.9, 0.5, 0, 1.9), "#1d1210", t=0, mat=PLASTIC).move(0, 0.42, 0)
    p.panel(3.2, 2.3, PULSE, EMBER, 0, 0.36, 2.2, "unit")
    for i in range(4):
        x = -1.2 + i * 0.8
        p.sheet([(x - 0.34, 2.2), (x + 0.34, 2.2), (x + 0.1 * (-1) ** i, 3.5 + 0.5 * (i % 2))], "#ffb52e", t=0, mat=PULSE).move(0, 0.30, 0)
    p.halo(0, 3.2, 4.4, EMBER, 0.0, 14, 0.8)
    for i in range(9):                                                 # flames round the wok
        a = math.radians(-172 + i * 20.5)
        m = p.mark()
        p.sheet([(-0.85, 0), (0.85, 0), (0.15 * (-1) ** i, 2.3 + 0.9 * (i % 2))], (EMBER, "#ffa62a", HOT)[i % 3], t=0, mat=PULSE)
        p.group(m).turn(math.degrees(a) + 90, "Z").move(math.cos(a) * 4.7, 6.0 + math.sin(a) * 4.7, 6.6)
    p.halo(0, 8.0, 8.0, EMBER, 0.6, 18, 0.8)
    # side table: sauces, a tower of steamers, the queue
    p.box(8.6, 4.4, 0.7, BAMB, mat=WOOD, bottom=True).move(11.0, 5.0, 5.0)
    for x in (7.6, 14.4):
        p.box(0.8, 3.4, 5.0, TEA, mat=WOOD).move(x, 5.0, 0)
    for x, h, c in ((8.2, 3.6, "#c9501e"), (9.5, 4.2, SOY), (10.7, 3.2, "#5faa3a")):
        bottle(p, x, 4.4, 5.7, h, c, 0.62, RICE, 9)
    for k in range(3):
        lathe(p, [(1.75, 0.0), (1.8, 0.1), (1.75, 1.05), (1.85, 1.1), (1.85, 1.35), (0, 1.35)], 14, shade(BAMB, 1.0 - 0.1 * k), WOOD).move(13.0, 5.0, 5.7 + k * 1.36)
    steam(p, 13.0, 10.3, 3.0, 3, 0.95, AMB, 4.4, 0.12, 5.5, 5, 0.28)
    p.sheet(rect(7.0, 2.6, 11.0, 1.5), LACQ, t=0.0, mat=TARTAN).move(0, 2.7, 0)
    cork(p, -8.4, 3.0, 0, 1.9, LACQ, "#eadab0")
    cork(p, -10.6, 3.6, 0, 1.6, JADE, "#c9793a")
    chop(p, (-7.4, 7.2, 0), (-6.6, 7.0, 21.0), 0.36, 0.42, BAMB, LACQ, tip_at=0.93)
    chop(p, (-9.4, 6.6, 18.6), (8.0, 6.6, 19.6), 0.30, 0.34, HONEY)
    for x, z in ((-4.4, 17.2), (0.2, 16.8), (4.8, 17.6)):
        lantern(p, x, z, 0.95, (HOT, AMB, HOT)[int(x > -2) + int(x > 2)], 5.8, wire=0.5)
    return p


def no_wok():
    """The pan. Its handle is held at the origin; the bowl of it is 1.5 m to the right and wide enough for a bus."""
    p = Piece(284)
    lathe(p, [(0.0, -3.6), (2.6, -3.2), (4.9, -1.5), (6.3, 0.6), (6.55, 0.7), (6.5, 0.95), (6.1, 0.8, "#4a4442"), (4.6, -1.1, "#4a4442"), (3.3, -2.0, "#d98a2c", KNIT), (0, -1.9)], 26, "#2f2a29", TIN, crease=50).move(1.5, 0, 0)
    chop(p, (-4.2, 0, 0.5), (-10.4, 0, 2.4), 0.40, 0.55, TEA, LACQ, n=7, tip_at=0.86)
    lash(p, -4.9, 0, 0.72, 0.62, 0.9, LACQ, axis="X", n=8)
    p.wire([(7.8, -0.9, 0.8), (8.8, -0.8, 1.2), (8.8, 0.8, 1.2), (7.8, 0.9, 0.8)], 0.2, TIND, TIN, k=5)
    for x, y in ((-0.6, -1.6), (2.0, -2.2), (3.8, -0.6), (0.4, 0.8)):
        dumpling_(p, x, y, -1.7, 1.15)
    return p


def no_dumpling():
    """One of many. Origin: its middle."""
    p = Piece(285)
    return live(dumpling_(p, 0, 0, -0.85, 1.25, n=11))


# --- the lazy Susan -----------------------------------------------------------------------------------------------------------------
TABLE = 11.0                                                       # height of the table top, 10.5 m from its middle to its edge


def ring(r, z, a0, a1, n):
    return [(math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r, z) for i in range(n + 1)]


def no_susan():
    """The restaurant that goes round: what stands still. Origin: on the street under the middle; the front of it is 12.6 m nearer."""
    p = Piece(286)
    tin(p, 5.0, 3.6, TINC, LACQ, "soup", n=18, mid=-46.0)
    pillar(p, 0, 0, 3.7, 26.2, 1.25, n=10, k=5, o=1)
    for i, a in enumerate((-172, -140, -106, -74, -40, -8)):           # an umbrella the wrong way up
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        chop(p, (c * 4.3, s_ * 4.3, 3.3), (c * 8.9, s_ * 8.9, TABLE - 0.9), 0.22, 0.30, shade(BAMB, (1.0, 0.86)[i % 2]), LACQ if i % 2 else None, n=5)
    p.wire(ring(9.0, TABLE - 0.95, 180, 360, 14), 0.20, TIND, TIN, k=5)
    p.neon(ring(10.62, TABLE - 0.86, 183, 357, 16), MINT, r=0.12, y=0.0, glow=6)
    # the lamp in the middle, threaded on the pole
    lantern(p, 0, 20.6, 2.5, AMB, 0.0, n=16, glow=2.9, tassel=False)
    p.halo(0, 17.0, 9.0, AMB, -1.5, 18, 0.32)
    # which way round
    m = p.mark()
    p.sheet(circle(1.75, 16), SOY, t=0.2, bevel=0.06)
    p.neon([(math.cos(math.radians(a)) * 1.05, math.sin(math.radians(a)) * 1.05) for a in range(75, -206, -28)], HOT, r=0.11, y=-0.28, glow=5)
    p.neon([(-1.42, 0.62), (-0.93, 0.50), (-0.62, 0.02)][::-1], HOT, r=0.11, y=-0.28, glow=3)
    p.group(m).move(0, -5.1, 2.0)
    # up by the ladder, down by the pole
    m = p.mark()
    for x in (-0.62, 0.62):
        p.stick((x, 0, 0), (x, 0, 12.6), 0.13, BAMB, 5, WOOD)
    for k in range(11):
        p.stick((-0.62, -0.05, 0.9 + k * 1.05), (0.62, -0.05, 0.9 + k * 1.05), 0.09, shade(BAMB, 0.8), 4, WOOD)
    p.group(m).turn(-13, "X").turn(9, "Y").move(-9.6, -12.0, 0)
    cork(p, -8.55, -10.6, 5.6, 1.25, LACQ, "#3f6f64")
    for x, y, q, c, k in ((-12.0, -10.6, 1.45, JADE, "#c9793a"), (-13.9, -10.0, 1.3, LACQ, "#eadab0")):
        cork(p, x, y, 0, q, c, k)
    for x, y in ((4.4, -9.6), (8.0, -8.6)):
        stool(p, x, y, 0, 1.7, 0.95, (LACQ, JADE)[x > 5])
    bottle(p, 6.2, -9.4, 0, 2.6, JADE, 0.42, RICE, 7)
    return p


def no_susantop():
    """The table. It turns. Origin: the middle of its top."""
    p = Piece(287)
    lathe(p, [(1.4, -0.75), (9.7, -0.70)], 24, "#3a1c14", WOOD, scale=2.0)
    lathe(p, [(9.7, -0.70), (10.5, -0.52), (10.5, 0.10), (10.2, 0.22)], 36, LACQ, PLASTIC, stripes=(LACQ, RICE), crease=30)
    lathe(p, [(10.2, 0.22, HONEY, WOOD), (9.7, 0.0, "#a33722", KNIT), (5.2, 0.0, BAMB, WOOD), (0, 0.0)], 24, HONEY, WOOD, scale=2.0)
    for i in range(12):
        m = p.mark()
        mcap(p, 0, 0, 0.30, (RICE, "#d9962e", JADE)[i % 3], 0.0, 8)
        p.group(m).turn(i * 30 + 15, "Z")
        a = math.radians(i * 30 + 15 - 90)
        p.move(math.cos(a) * 10.52, math.sin(a) * 10.52, -0.21)
    return live(p)


def no_parasol():
    """A cocktail umbrella for forty. It turns the other way. Origin: the middle of its edge."""
    p = Piece(288)
    n = 20

    def at(u, v, low=0.0):
        k = (1 - u) ** 0.9
        fold = 0.5 - 0.5 * math.cos(math.tau * v * n)
        r = 12.6 * k * (1 - 0.02 * fold) + 0.12
        return Vector((math.cos(math.tau * v) * r, math.sin(math.tau * v) * r, 5.6 * (1 - (1 - u) ** 1.7) - 0.55 * fold * k - low))
    skin(p, at, 3, n * 2, lambda i, j: ((LACQ, RICE)[((j + 1) // 2) % 2], PAPER), smooth_=False, lu=12, lv=70)
    skin(p, lambda u, v: at(u, v, 0.14), 3, n * 2, lambda i, j: (("#8a2c1c", "#b98a5c")[((j + 1) // 2) % 2], PAPER), smooth_=False, lu=12, lv=70)
    bmesh.ops.reverse_faces(p.bm, faces=list({f for v in p.last for f in v.link_faces}))
    for j in range(n):                                                 # the hem
        a, b = math.tau * (j - 0.5) / n, math.tau * (j + 0.5) / n
        R = lambda t, k: (math.cos(a + (b - a) * t) * k, math.sin(a + (b - a) * t) * k)
        (x0, y0), (x1, y1), (x2, y2) = R(0, 12.42), R(1, 12.42), R(0.5, 12.66)
        p.poly([(x0, y0, -0.52), (x0, y0, -1.15), R(0.28, 12.55) + (-1.62,), R(0.72, 12.55) + (-1.62,), (x1, y1, -1.15), (x1, y1, -0.52), (x2, y2, 0.02)], (LACQ, RICE)[j % 2], PAPER, both=True)
    for v0, u0, u1, c, mt in ((0.152, 0.20, 0.48, "#2f6f9f", TARTAN), (0.652, 0.10, 0.34, JADE, KNIT)):   # mended
        q = [at(u, v0 + k, -0.06) for u, k in ((u0, -0.012), (u0, 0.013), (u1, 0.016), (u1, -0.015))]
        p.poly([tuple(k) for k in q], c, mt, both=False)
        f = list(p.last[0].link_faces)[0]
        if f.normal.z < 0:
            f.normal_flip()
    for i in range(10):
        c, s_ = math.cos(math.tau * i / 10), math.sin(math.tau * i / 10)
        p.stick((c * 1.2, s_ * 1.2, 3.9), (c * 12.1, s_ * 12.1, -0.25), 0.13, BAMB, 4, WOOD)
    lathe(p, [(1.9, 3.1), (1.9, 4.1), (0, 4.2)], 10, HONEY, WOOD)
    p.ball(0.75, JADE, 10, 6, PLASTIC).move(0, 0, 6.0)
    return live(p)


def no_susanlamp():
    """One of eight that go round with the umbrella. Hangs from the origin."""
    p = Piece(289)
    lantern(p, 0, -2.4, 1.0, HOT, 0.0, wire=0.75, n=9)
    return p


def _plate(p, r, c, rim):
    return lathe(p, [(r * 0.5, 0.0), (r * 0.62, 0.12), (r * 0.97, 0.42, rim), (r, 0.52, rim), (r * 0.94, 0.52), (r * 0.6, 0.24), (0, 0.24)], 14, c, PLASTIC)


def no_dish_a():
    """Two regulars on a plate, going home the long way."""
    p = Piece(290)
    _plate(p, 2.15, RICE, LACQ)
    cork(p, -0.85, -0.2, 0.26, 1.12, LACQ, "#3f6f64")
    cork(p, 0.55, 0.1, 0.26, 1.22, JADE, "#c9793a")
    umbrella(p, 0.0, 0.5, 2.95, 1.75, 0.8, LACQ, RICE, 10, 2.7, 6)
    return p


def no_dish_b():
    """Pudding. It has right of way because nobody can stop it."""
    p = Piece(291)
    _plate(p, 1.9, JADE, RICE)
    lathe(p, [(1.42, 0.0), (1.36, 0.5), (1.18, 1.25), (1.06, 1.45, "#6a2a14"), (1.0, 1.72, "#6a2a14"), (0.8, 1.84, "#7a3418"), (0, 1.86, "#7a3418")], 14, "#eda63c", GLASS).move(0, 0, 0.26)
    p.ball(0.42, HOT, 9, 6, PLASTIC).move(0.05, 0, 2.42)
    p.wire([(0.05, 0, 2.8), (0.2, 0, 3.15), (0.55, 0, 3.4)], 0.05, "#5a7a2a", PLASTIC, k=4)
    return p


def no_dish_c():
    """A steamer, lid ajar, three dumplings looking out."""
    p = Piece(292)
    basket(p, 1.9, 1.5, BAMB, n=16, a0=170, a1=370)
    for x in (-0.95, 0.0, 0.95):
        dumpling_(p, x, -0.75, 1.35, 0.62, n=8)
    m = p.mark()
    lathe(p, [(1.95, 0.0), (2.0, 0.1), (2.0, 0.34), (1.85, 0.42), (0, 0.5)], 16, shade(BAMB, 0.9), WOOD)
    p.group(m).turn(-16, "Y").move(0.2, 0.5, 2.35)
    return p


def no_dish_d():
    """Number nine, large. With an egg."""
    p = Piece(293)
    lathe(p, [(0.95, 0.0), (0.92, 0.25), (1.65, 0.75, LACQ), (1.98, 1.25), (2.12, 1.75), (1.95, 1.62, "#e0a040", KNIT), (0, 1.72, "#e0a040", KNIT)], 14, RICE, PLASTIC, scale=1.5)
    p.ball(0.55, "#f3e6c4", 9, 5, PLASTIC, squash=0.7).move(-0.75, -0.7, 1.85)
    p.ball(0.26, "#ff9a24", 7, 4, PLASTIC, squash=0.7).move(-0.75, -0.95, 2.12)
    chop(p, (0.2, -0.2, 1.8), (2.3, 0.3, 4.2), 0.09, 0.13, BAMB, LACQ, n=5)
    chop(p, (0.5, 0.0, 1.8), (2.7, 0.5, 3.9), 0.09, 0.13, BAMB, LACQ, n=5)
    cork(p, 1.2, 0.2, 1.55, 0.85, LACQ, "#eadab0")
    return p


NEON_POWER = 16.0
PROPS = [("no_catbase", no_catbase, 0.8), ("no_cat", no_cat, 1.0), ("no_cathead", no_cathead, 1.3), ("no_catlid", no_catlid, 1.2), ("no_cattail", no_cattail, 1.1), ("no_cattip", no_cattip, 1.1), ("no_zzz", no_zzz, 1.0),
         ("no_kitchen", no_kitchen, 0.9), ("no_frame_l", no_frame_l, 1.0), ("no_frame_r", no_frame_r, 1.0), ("no_cook", no_cook, 1.4), ("no_cookhat", no_cookhat, 1.4), ("no_cookarm", no_cookarm, 1.4), ("no_cake", no_cake, 1.4),
         ("no_cantower", no_cantower, 0.6), ("no_octopot", no_octopot, 0.7), ("no_octo", no_octo, 0.8), ("no_octolid", no_octolid, 0.8), ("no_tent_a", no_tent_a, 0.8), ("no_tent_b", no_tent_b, 0.8), ("no_tent_c", no_tent_c, 0.8), ("no_tent_d", no_tent_d, 0.8), ("no_stick", no_stick, 0.8), ("no_cup", no_cup, 0.9),
         ("no_fish", no_fish, 0.8), ("no_fishjaw", no_fishjaw, 0.8), ("no_fishtail", no_fishtail, 0.8), ("no_fishfin", no_fishfin, 0.8), ("no_fishlure", no_fishlure, 0.8),
         ("no_gate", no_gate, 0.42), ("no_gatefront", no_gatefront, 0.42), ("no_slat", no_slat, 0.45), ("no_slatend", no_slatend, 0.45), ("no_hand", no_hand, 0.7), ("no_bell", no_bell, 0.8),
         ("no_pot", no_pot, 1.1), ("no_potlid", no_potlid, 1.1), ("no_grill", no_grill, 1.0), ("no_ac", no_ac, 0.7), ("no_fan", no_fan, 0.8),
         ("no_lucky", no_lucky, 0.7), ("no_luckyarm", no_luckyarm, 0.8), ("no_luckyhand", no_luckyhand, 0.8), ("no_ladlestand", no_ladlestand, 0.6), ("no_ladle", no_ladle, 0.7), ("no_pour", no_pour, 0.5),
         ("no_bridge", no_bridge, 0.7), ("no_walker", no_walker, 1.0), ("no_eelhead", no_eelhead, 0.9), ("no_eelseg", no_eelseg, 0.8), ("no_eeltail", no_eeltail, 0.8), ("no_bearer", no_bearer, 1.0),
         ("no_wokstove", no_wokstove, 0.6), ("no_wok", no_wok, 0.7), ("no_dumpling", no_dumpling, 0.8),
         ("no_susan", no_susan, 0.7), ("no_susantop", no_susantop, 0.6), ("no_parasol", no_parasol, 0.6), ("no_susanlamp", no_susanlamp, 0.8), ("no_dish_a", no_dish_a, 1.1), ("no_dish_b", no_dish_b, 1.1), ("no_dish_c", no_dish_c, 1.1), ("no_dish_d", no_dish_d, 1.1)]
AIRBORNE = ("no_cat", "no_cathead", "no_catlid", "no_cattail", "no_cattip", "no_zzz", "no_kitchen", "no_frame_l", "no_frame_r", "no_cook", "no_cookhat", "no_cookarm", "no_cake",
            "no_octopot", "no_octo", "no_octolid", "no_tent_a", "no_tent_b", "no_tent_c", "no_tent_d", "no_stick", "no_cup", "no_fish", "no_fishjaw", "no_fishtail", "no_fishfin", "no_fishlure",
            "no_gatefront", "no_slat", "no_slatend", "no_hand", "no_bell", "no_potlid", "no_ac", "no_fan",
            "no_luckyarm", "no_luckyhand", "no_ladle", "no_pour", "no_bridge", "no_walker", "no_eelhead", "no_eelseg", "no_eeltail", "no_wok", "no_dumpling",
            "no_susantop", "no_parasol", "no_susanlamp", "no_dish_a", "no_dish_b", "no_dish_c", "no_dish_d")
TWO_SIDED = ("no_cathead", "no_cattail", "no_cattip", "no_frame_l", "no_frame_r", "no_cookarm", "no_cake", "no_fishtail", "no_fishfin", "no_slat", "no_slatend", "no_bell",
             "no_luckyarm", "no_luckyhand", "no_eelhead", "no_eelseg", "no_eeltail", "no_dumpling", "no_susantop", "no_parasol")
