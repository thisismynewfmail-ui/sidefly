"""Skyhook, the things there is only one of: planets on chains, a rose, a rocket, the lamplighter, and the winch that holds the Moon.

Everything here hangs from the sky on hooks. Do not ask what the hooks hang from."""
from skyhook import *

MOSS, ROSE = "#5d8a3c", "#c8324a"


def own_light(p):
    """For things that turn round: no baked light. The shader lights them the way they stand at the moment."""
    for f in p.bm.faces:
        if f[p.edge] == 0:
            f[p.edge] = 1
    return p


def on_ball(p, r, a, tilt=0.0, about=0.0):
    """Puts what was built upright onto a ball: a = degrees clockwise from the top, tilt = towards the audience."""
    if about:
        p.turn(about, "Z")
    return p.move(0, 0, r).turn(tilt, "X").turn(a, "Y")


def links(p, a, b, r=0.5, color=SILVER):
    """A chain that costs little: rings from the front, rings from the side."""
    before = p._begin()
    a, b = Vector(a), Vector(b)
    n = max(2, round((b - a).length / (r * 2.35)))
    for i in range(n):
        c = a.lerp(b, (i + 0.5) / n)
        if i % 2 == 0:
            o = [(math.cos(math.tau * k / 8) * r * 0.82, math.sin(math.tau * k / 8) * r * 1.42) for k in range(8)]
            p.wire([(c.x + q[0], c.y, c.z + q[1]) for q in o], r * 0.24, color, TIN, True, 4)
        else:
            p.box(r * 0.44, r * 1.5, r * 2.8, shade(color, 0.85), mat=TIN).move(c.x, c.y, c.z - r * 1.4)
    return p._end(before)


def globe(p, r, look, n=30, rings=17, bump=None, cut=0.42, tint=None, stagger=0.5):
    """A ball as a grid. look(direction) gives (colour, material) of each face; bump(direction) moves the surface, tint(direction) shades it softly."""
    before = p._begin()
    rows = []
    for j in range(rings + 1):
        th = math.pi * j / rings
        row = []
        for i in range(n if 0 < j < rings else 1):
            fi = math.tau * (i + stagger * (j % 2)) / n
            d = Vector((math.sin(th) * math.cos(fi), math.sin(th) * math.sin(fi), math.cos(th)))
            row.append(p.bm.verts.new(d * r * (1.0 + (bump(d) if bump else 0.0))))
        rows.append(row)
    for j in range(rings):
        for i in range(n):
            a, b = rows[j], rows[j + 1]
            k = (i + 1) % n
            if len(a) == 1:
                vs = (a[0], b[i], b[k])
            elif len(b) == 1:
                vs = (a[i], b[0], a[k])
            else:
                vs = (a[i], b[i], b[k], a[k])
            mid = sum((v.co for v in vs), Vector()) / len(vs)
            d = mid.normalized()
            if d.y > cut:
                continue
            c, mt = look(d)
            f = p.bm.faces.new(vs)
            k_ = 1.0 / METRES.get(mt, 6.0)
            f.normal_update()
            if f.normal.dot(d) < 0:
                f.normal_flip()
            p._paint((f,), c, mt, 1.0)
            for l in f.loops:                                   # wrap the pattern round the ball
                q = l.vert.co.normalized()
                l[p.uv].uv = (math.atan2(q.x, -q.y) * r * k_, math.asin(max(-1, min(1, q.z))) * r * k_)
                if tint:
                    t, o = tint(q), l[p.col]
                    l[p.col] = (min(1, o[0] * t), min(1, o[1] * t), min(1, o[2] * t), o[3])
            f.smooth = True
    loose = [v for v in p.bm.verts if not v.link_faces and v not in before[0]]
    for v in loose:
        p.bm.verts.remove(v)
    return p._end(before)


def patch_at(p, r, lon, lat, w, h, spin, color, mat, lift=0.05, nx=3, nz=2, scale=1.0):
    """A strip of paper stuck to a ball. lon to the right, lat up, both in degrees as the audience sees them."""
    before = p._begin()
    off = (p.rng.random(), p.rng.random())
    k = scale / METRES.get(mat, 6.0)
    ca, sa = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    grid = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = (i / nx - 0.5) * w * (1 + p.rng.uniform(-0.06, 0.06)), (j / nz - 0.5) * h * (1 + p.rng.uniform(-0.10, 0.10))
            x, z = u * ca - v * sa, u * sa + v * ca
            d = Vector((x / r, -1, z / r)).normalized()
            row.append((p.bm.verts.new(d * (r + lift)), (u, v)))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            f = p._face([v for v, _ in q], color, mat, [(off[0] + s[0] * k, off[1] + s[1] * k) for _, s in q])
            f.smooth = True
    p._end(before)
    return p.turn(-lat, "X").turn(lon, "Z")


def crater(p, r, lon, lat, q, color, dark, mat=PAPER, n=12):
    """A dent with a rim."""
    m = p.mark()
    lathe(p, [(q * 1.28, -0.12), (q, 0.46), (q * 0.80, 0.40), (q * 0.55, 0.12), (0.01, 0.10)], color, mat, n, cols=[color, color, dark, dark])
    return p.group(m).turn(90, "X").move(0, -r * math.cos(q / r * 0.6), 0).turn(-lat, "X").turn(lon, "Z")


def hut(p, w=1.5, h=1.3, wall=K, roof=RED, glow=GOLD, d=1.2, chimney=True):
    """A house for somebody very small."""
    m = p.mark()
    p.box(w, d, h, wall, mat=CARD, side=shade(wall, 0.75))
    for s in (-1, 1):
        face(p, [(s * w * 0.62, -d * 0.62, h * 0.86), (0, -d * 0.62, h * 1.62), (0, d * 0.62, h * 1.62), (s * w * 0.62, d * 0.62, h * 0.86)], (s, 0, 1), roof, PAPER)
    face(p, [(-w / 2, -d / 2 - 0.01, h), (w / 2, -d / 2 - 0.01, h), (0, -d / 2 - 0.01, h * 1.55)], (0, -1, 0), wall, CARD)
    p._quad((-w * 0.30, -d / 2 - 0.03, h * 0.34), (w * 0.34, 0, 0), (0, 0, h * 0.42), glow, NEON)
    p._quad((w * 0.14, -d / 2 - 0.03, 0.0), (w * 0.26, 0, 0), (0, 0, h * 0.62), shade(roof, 0.55), PAPER)
    p.halo(-w * 0.13, h * 0.55, w * 0.7, glow, -d / 2 - 0.2, 8, 0.5)
    if chimney:
        p.box(w * 0.16, w * 0.16, h * 0.6, shade(wall, 0.6), mat=CARD).move(w * 0.26, 0.1, h * 1.1)
    return p.group(m)


def fir(p, h=1.6, color="#2f7a55"):
    m = p.mark()
    p.stick((0, 0, 0), (0, 0, h * 0.35), h * 0.05, "#8a5a30", 5, WOOD)
    p.tube(h * 0.30, h * 0.55, color, 7, r2=0.0, mat=KNIT).move(0, 0, h * 0.25)
    p.tube(h * 0.22, h * 0.45, shade(color, 1.2), 7, r2=0.0, mat=KNIT).move(0, 0, h * 0.58)
    return p.group(m)


def post(p, h=2.0, color=INK, glow=GOLD):
    m = p.mark()
    p.stick((0, 0, 0), (0, 0, h), h * 0.03, color, 5, TIN)
    p.ball(h * 0.10, glow, 7, 4, NEON).move(0, 0, h * 1.06)
    p.halo(0, h * 1.06, h * 0.55, glow, -0.3, 10, 0.8)
    return p.group(m)


# --- planets, radius nine -------------------------------------------------------------------------------------------------
def sz_planet():
    """Papier-mache over a balloon. The knot still shows."""
    p = Piece(301)
    r = random.Random(3)
    sea, land, coast = "#d9c7a0", "#cf4a33", "#f0dcae"
    f = lambda d: math.sin(d.x * 2.3 + 0.7) * math.sin(d.z * 2.9 + 0.9) + 0.45 * math.sin(d.x * 4.9 - d.z * 3.4 + 2.0) + 0.2 * math.sin(d.y * 9 + d.x * 7)
    globe(p, 8.86, lambda d: (sea, NEWS), 28, 16)
    strips = []
    for i in range(68):                                              # torn strips: land where the noise is high, newsprint elsewhere
        lon, lat = r.uniform(-84, 84), math.degrees(math.asin(r.uniform(-0.96, 0.96)))
        d = Vector((math.sin(math.radians(lon)) * math.cos(math.radians(lat)), -math.cos(math.radians(lon)) * math.cos(math.radians(lat)), math.sin(math.radians(lat))))
        strips.append((f(d) + r.uniform(-0.08, 0.08), lon, lat))
    down = []                                                          # what lies there already: (direction, size, layer)
    for v, lon, lat in sorted(strips):
        if v > 0.26:
            c, mt, big = r.choice((land, "#e0713a", "#b83a3a", land, "#2f8f8a")), PAPER, 1.25
        elif v > 0.10:
            c, mt, big = r.choice((coast, shade(coast, 0.88))), PAPER, 1.0
        else:
            c, mt, big = r.choice((sea, "#e4d6b4", "#c4b08a")), NEWS, 1.05
        w, h = r.uniform(2.4, 3.6) * big, r.uniform(1.3, 2.0) * big
        d = Vector((math.sin(math.radians(lon)) * math.cos(math.radians(lat)), -math.cos(math.radians(lon)) * math.cos(math.radians(lat)), math.sin(math.radians(lat)))) * 9.0
        layer = 1 + max([l for o, q, l in down if (o - d).length < (q + w) * 0.46], default=0)
        down.append((d, w, layer))
        patch_at(p, 8.82, lon, lat, w, h, r.uniform(-40, 40), c, mt, 0.034 * layer, nx=3, nz=2)
    for lon, lat, q in ((-38, 26, 1.7), (22, -30, 1.35), (48, 34, 1.05), (-12, -52, 0.9), (4, 12, 0.75)):
        crater(p, 9.16, lon, lat, q, coast, "#6a2430")
    for a, t, s, w, ro in ((-62, 16, 1.15, K, RED), (-49, 10, 0.85, CARDW, "#5a3fb0"), (28, 14, 1.2, CARDW, RED), (128, 12, 1.0, K, "#2f7a8c")):
        m = p.mark()
        hut(p, 1.6 * s, 1.35 * s, w, ro)
        on_ball(p.group(m), 8.85, a, t)
    for a, t, h in ((-74, 14, 1.8), (-38, 12, 1.5), (12, 12, 1.9), (18, 16, 1.4), (112, 10, 1.7), (142, 14, 1.9), (-128, 12, 1.7), (-118, 10, 1.4)):
        m = p.mark()
        fir(p, h)
        on_ball(p.group(m), 8.85, a, t)
    for a, t in ((44, 12), (-24, 14), (-150, 12)):
        m = p.mark()
        post(p, 2.2)
        on_ball(p.group(m), 8.85, a, t)
    m = p.mark()                                                      # the balloon's knot, tied off with string
    lathe(p, [(1.0, -0.1), (0.45, 0.5), (0.30, 0.8), (0.75, 1.5), (0.62, 1.55)], RED, PLASTIC, 9)
    p.wire([(math.cos(math.tau * i / 9) * 0.40, math.sin(math.tau * i / 9) * 0.40, 0.72) for i in range(9)], 0.09, CREAM, PAPER, True, 4)
    on_ball(p.group(m), 8.8, 176, 14)
    return own_light(p)


def sz_planet_b():
    """A ball of rubber bands, wound by somebody patient."""
    p = Piece(302)
    r = random.Random(11)
    globe(p, 7.86, lambda d: ("#4a3060", PLASTIC), 20, 11)
    cols = ("#c8342c", "#2c56b8", "#d8b487", "#6a4fb8", "#2f8f78", "#d8ceb4", "#c8342c", "#3a3f8f", "#d98a2e", "#8f3f9f")
    N = 32                                                            # with fewer, the bands sag through one another
    for k in range(17):
        while True:
            ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            if abs(ax.y) < 0.90:
                break
        u = ax.cross(Vector((0.3, 0.2, 0.9))).normalized()
        v = ax.cross(u)
        w = r.uniform(1.5, 2.6)
        R = 7.97 + 0.063 * k
        c = cols[k % len(cols)]
        wob, ph = r.uniform(0.1, 0.5), r.uniform(0, 6.3)
        ring = []
        for i in range(N):
            a = math.tau * i / N
            d = u * math.cos(a) + v * math.sin(a)
            s = ax * (wob * math.sin(2 * a + ph) * 0.5)
            ring.append([(d * (R + h) + ax * o + s) for o, h in ((-w / 2, -0.10), (-w * 0.36, 0.03), (w * 0.36, 0.03), (w / 2, -0.10))])
        for i in range(N):
            a, b = ring[i], ring[(i + 1) % N]
            mid = (a[1] + b[2]) / 2
            if mid.y > 3.4:
                continue
            for j, t in ((0, 0.72), (1, 1.0), (2, 0.62)):
                fc = face(p, [a[j], b[j], b[j + 1], a[j + 1]], mid, shade(c, t), PLASTIC)
                fc.smooth = True
    m = p.mark()                                                      # a button, a paper clip, a flag, one address
    p.sheet(circle(1.25, 16), CREAM, t=0.24, mat=PLASTIC, bevel=0.10, holes=[circle(0.16, 6, x, z) for x in (-0.33, 0.33) for z in (-0.33, 0.33)])
    p.group(m).move(0, -9.12, 0).turn(-24, "X").turn(-33, "Z")
    m = p.mark()
    p.wire([(-0.35, 0, 1.4), (-0.35, 0, -1.2), (0.0, 0, -1.6), (0.35, 0, -1.2), (0.35, 0, 1.2), (0.0, 0, 1.6), (-0.1, 0, 1.1), (-0.1, 0, -0.7)], 0.09, SILVER, k=5)
    p.group(m).turn(35, "Y").move(0, -9.12, 0).turn(24, "X").turn(30, "Z")
    for a, t, s, w, ro in ((-34, 12, 1.25, CARDW, "#5a3fb0"), (74, 10, 1.0, K, RED), (170, 14, 1.0, K, "#2f7a8c")):
        m = p.mark()
        hut(p, 1.6 * s, 1.4 * s, w, ro)
        on_ball(p.group(m), 8.85, a, t)
    m = p.mark()
    p.stick((0, 0, 0), (0, 0, 3.0), 0.08, "#e6c48a", 5, WOOD)
    p.poly([(0.05, 0, 3.0), (1.9, 0, 2.55), (0.05, 0, 2.0)], RED, PAPER)
    on_ball(p.group(m), 8.8, 6, 12)
    m = p.mark()
    ladder(p, (0, 0, 0), (0, 0, 3.0), 0.8, SILVER, 0.6, 0.12)
    on_ball(p.group(m), 8.8, -88, 10)
    for a, t in ((38, 10), (-60, 12), (122, 12)):
        m = p.mark()
        post(p, 2.2, INK, (ICEW, GOLD)[a > 0])
        on_ball(p.group(m), 8.8, a, t)
    return own_light(p)


def sz_planet_c():
    """Circuit board and foil, sewn together with copper wire. Somebody has put up an aerial."""
    p = Piece(303)
    r = random.Random(5)
    tone = {}

    def cell(d):
        lat = math.asin(max(-1, min(1, d.z)))
        row = int((lat / math.pi + 0.5) * 5.999)
        cnt = (4, 7, 9, 9, 7, 4)[row]
        col = int(((math.atan2(d.x, -d.y) / math.tau + 0.5 + 0.13 * row) % 1.0) * cnt)
        if (row, col) not in tone:
            tone[(row, col)] = r.choice(((GREEN, PCB), (GREEN, PCB), (shade(GREEN, 0.8), PCB), (NIGHT, PCB), (NIGHT, PCB), (SILVER, FOIL), (SILVER, FOIL), ("#8d96aa", TIN), ("#8f7fd0", FOIL), (COPPER, FOIL)))
        return tone[(row, col)]
    globe(p, 8.96, cell, 36, 18, stagger=0.0, tint=lambda d: 1.0 + 0.10 * math.sin(d.x * 5) * math.sin(d.z * 6 + 1))
    for row in range(1, 6):                                          # seams along the parallels, and stitches across
        lat = (row / 6 - 0.5) * math.pi
        rr, z = math.cos(lat) * 9.0, math.sin(lat) * 9.0
        pts = [(math.sin(math.radians(a)) * rr, -math.cos(math.radians(a)) * rr, z) for a in range(-100, 101, 20)]
        p.wire(pts, 0.07, COPPER, k=4)
    for i in range(18):
        lat = (r.randint(1, 5) / 6 - 0.5) * 180
        m = p.mark()
        p.box(0.16, 0.10, 0.95, "#d8a545", mat=TIN).move(0, 0, -0.47)
        p.group(m).turn(r.uniform(-14, 14), "Y").move(0, -9.05, 0).turn(-lat, "X").turn(r.uniform(-80, 80), "Z")
    for lon, lat, w, h in ((-30, 8, 3.4, 2.0), (20, 24, 2.3, 2.3), (34, -22, 3.2, 1.7), (-8, -36, 2.0, 1.4)):
        m = p.mark()
        p.sheet(rect(w, h, 0, -h / 2), SOOT, t=0.6, mat=PLASTIC, bevel=0.12)
        n = max(2, int(w / 0.8))
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.8
            p._quad((x - 0.14, 0.15, h / 2), (0.28, 0, 0), (0, 0.45, 0.42), "#c3cad6", TIN)
            p._quad((x - 0.14, 0.60, -h / 2 - 0.42), (0.28, 0, 0), (0, -0.45, 0.42), "#9098a8", TIN)
        for i in range(max(1, int(w / 1.3))):
            x = (i - (max(1, int(w / 1.3)) - 1) / 2) * 1.15
            p._quad((x - 0.36, -0.03, -0.36), (0.72, 0, 0), (0, 0, 0.72), GOLD if (i + int(lon)) % 3 else ICEW, NEON)
        p.halo(0, 0, w * 0.75, GOLD, -0.4, 10, 0.4)
        p.group(m).move(0, -9.35, 0).turn(-lat, "X").turn(lon, "Z")
    crater(p, 8.98, -46, -28, 1.5, SILVER, "#3a3f55", TIN)
    crater(p, 8.98, 4, 56, 1.2, SILVER, "#3a3f55", TIN)
    m = p.mark()                                                      # aerial with a lamp
    for x in (-0.7, 0.7):
        bar(p, (x, 0, 0), (x * 0.2, 0, 4.4), 0.14, 0.14, SILVER)
    for z in (0.9, 1.9, 2.9):
        bar(p, (-0.6 * (1 - z / 5.2), 0, z), (0.6 * (1 - z / 5.2), 0, z), 0.12, 0.12, SILVER)
    p.bulb(0, 4.8, 0.24, REDN, 0, 6)
    on_ball(p.group(m), 8.8, 22, 10)
    m = p.mark()
    dish(p, 1.7, 0.6, SILVER, 8, seed=4, ribs=False)
    p.group(m)
    aim(p, (0.4, -0.5, 0.7)).move(0, 0, 1.5)
    p.stick((0, 0, 0), (0, 0, 1.4), 0.12, SILVER, 5, TIN)
    on_ball(p.group(m), 8.8, -52, 12)
    for a, t, s, w, ro in ((-14, 12, 1.2, K, RED), (86, 12, 1.05, CARDW, "#5a3fb0"), (-134, 12, 1.0, K, RED)):
        m = p.mark()
        hut(p, 1.6 * s, 1.4 * s, w, ro)
        on_ball(p.group(m), 8.85, a, t)
    for a, h, c in ((112, 2.2, NIGHT), (118, 1.6, RED), (150, 2.0, NIGHT), (-92, 1.8, RED)):
        m = p.mark()
        lathe(p, [(0.5, 0), (0.5, h), (0.35, h + 0.05), (0.01, h + 0.06)], c, PLASTIC, 9, cols=[c, SILVER, SILVER])
        on_ball(p.group(m), 8.8, a, 10)
    return own_light(p)


def sz_ring():
    """An orbit: a paper plate without its middle, lamps along the edge. Hangs askew round a planet."""
    p = Piece(304)
    n = 44
    bands = ((11.4, 12.0, K), (12.0, 12.35, SOOT), (12.35, 13.6, "#6f5fb0"), (13.6, 13.95, SOOT), (13.95, 15.2, "#9a90c2"))
    m = p.mark()
    for r0, r1, c in bands:
        for up in (1, -1):
            before = p._begin()
            a = [p.bm.verts.new((math.cos(math.tau * i / n) * r0, math.sin(math.tau * i / n) * r0, 0.06 * up)) for i in range(n)]
            b = [p.bm.verts.new((math.cos(math.tau * i / n) * r1, math.sin(math.tau * i / n) * r1, 0.06 * up + (0.22 * (i % 2) if r1 > 15 else 0))) for i in range(n)]
            for i in range(n):
                j = (i + 1) % n
                f = p.bm.faces.new((a[i], b[i], b[j], a[j]) if up > 0 else (a[j], b[j], b[i], a[i]))
                p._paint((f,), c if up > 0 else shade(c, 0.7), PAPER, 1.0)
            p._end(before)
    p.group(m)
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        q = p.mark()
        p.ball(0.22, GOLD if i % 2 else ICEW, 6, 4, NEON).move(math.cos(a) * 15.3, math.sin(a) * 15.3, 0.1)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.aux].uv = (2.0 + (i % 4) / 4.0, 0.5)
        p.group(q)
    q = p.mark()
    for a, s, c in ((250, 1.0, SILVER), (318, 0.75, "#8f7fd0"), (205, 0.7, SILVER)):
        t = math.radians(a)
        fstar(p, s, math.cos(t) * 13.0, 0.85 * s, math.sin(t) * 13.0, c, FOIL, 0.25, both=True)
    p.group(q)
    p.last = list(p.bm.verts)
    p.turn(21, "X").turn(-13, "Y")
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        v = Matrix.Rotation(math.radians(-13), 3, "Y") @ (Matrix.Rotation(math.radians(21), 3, "X") @ Vector((math.cos(a) * 15.3, math.sin(a) * 15.3, 0.1)))
        p.halo(v.x, v.z, 1.0, GOLD if i % 2 else ICEW, v.y - 0.3, 8, 0.9, 2.0 + (i % 4) / 4.0)
    return p


def sz_chain():
    """Twenty-four metres of chain, hook at the bottom. Put several on top of one another and it comes from nowhere."""
    p = Piece(305)
    links(p, (0, 0, 0), (0, 0, 24.0), 0.52)
    return p


# --- a very small planet ----------------------------------------------------------------------------------------------------
def sz_rose():
    """Seven metres across: a pie tin, some moss, a lamp, a stool, and one thing to look after."""
    p = Piece(311)
    r = random.Random(2)
    lathe(p, [(0.01, -2.75), (1.9, -2.75), (2.15, -2.6), (3.35, -0.35)], "#a3acbe", TIN, 32, flute=0.012)
    lathe(p, [(3.35, -0.35), (3.78, -0.28), (3.86, -0.12), (3.74, 0.04), (3.2, 0.06)], "#c6cdda", TIN, 28)
    lump = lambda d: 0.03 * math.sin(d.x * 7 + 1) * math.sin(d.z * 6) + 0.02 * math.sin(d.x * 15 + d.y * 11)
    m = p.mark()
    globe(p, 3.42, lambda d: (MOSS, CORK), 26, 14, lump, 0.6, tint=lambda d: 1.0 + 0.22 * math.sin(d.x * 6.1 + 1) * math.sin(d.z * 5.3 + d.y * 4) + 0.12 * math.sin(d.x * 17 + d.z * 13))
    p.group(m)
    gone = [v for v in p.last if v.co.z < -0.15]
    bmesh.ops.delete(p.bm, geom=gone, context="VERTS")
    p.last = []
    for i in range(16):                                              # tufts and daisies
        a, t = r.uniform(-74, 74), r.uniform(4, 52)
        if abs(a - 14) < 16 and t < 24:
            continue
        m = p.mark()
        if i % 4 == 0:
            p.sheet(star(0.26, 0.13, 7), CREAM, t=0.0, mat=PAPER)
            p.sheet(circle(0.09, 6), GOLD, t=0.0, mat=PAPER).move(0, -0.03, 0)
            p.group(m).turn(-60, "X").move(0, 0, 0.12)
        else:
            for k in (-22, 4, 26):
                p.sheet([(-0.07, 0), (0.07, 0), (0, 0.55)], shade(MOSS, r.uniform(0.9, 1.5)), t=0.0, mat=KNIT).turn(k, "Y")
            p.group(m)
        on_ball(p, 3.42, a, t)
    m = p.mark()                                                      # flower pot, stem, leaves (the petals are pieces of their own)
    lathe(p, [(0.52, -0.1), (0.74, 0.72), (0.84, 0.74), (0.84, 0.95), (0.70, 0.96)], "#b8623c", PLASTIC, 12)
    lid(p, 0.72, 0.86, "#4a3324", CORK, 12)
    p.wire([(0, 0, 0.8), (0.07, 0, 1.5), (-0.04, 0, 2.2), (0.02, 0, 2.75)], 0.085, "#2f7a4a", PAPER, k=5)
    for a, z, s in ((62, 1.45, 1.0), (-58, 1.75, 0.85)):
        p.sheet([(0, 0), (0.26 * s, 0.40 * s), (0.20 * s, 0.85 * s), (0, 1.15 * s), (-0.20 * s, 0.85 * s), (-0.26 * s, 0.40 * s)], "#3f9a5c", t=0.04, mat=KNIT, bevel=0.0).turn(a, "Y").move(0, -0.06, z)
    p.group(m)
    on_ball(p, 3.40, 14, 6)
    m = p.mark()                                                      # street lamp, stool, mailbox
    post(p, 2.4, INK, GOLD)
    on_ball(p.group(m), 3.38, 58, 10)
    m = p.mark()
    p.sheet(circle(0.42, 14), ROSE, t=0.14, mat=PLASTIC, holes=[circle(0.07, 5, x, z) for x in (-0.12, 0.12) for z in (-0.12, 0.12)], bevel=0.04)
    p.group(m).turn(-78, "X").move(0, 0, 0.5)
    for x in (-0.2, 0.2):
        p.stick((x, 0, 0), (x * 0.8, 0, 0.45), 0.04, SILVER, 4, TIN)
    on_ball(p.group(m), 3.38, 38, 18)
    # three strings to a ring; the hook does the rest
    for x, y in ((-3.6, 0.6), (3.6, 0.6), (0.3, 3.2)):
        string(p, (x, y, 0.0), (0, 0, 12.0), 0.035, CREAM)
    p.wire([(math.cos(math.tau * i / 10) * 0.55, 0, 12.5 + math.sin(math.tau * i / 10) * 0.55) for i in range(10)], 0.11, SILVER, TIN, True, 5)
    p.neon([(math.cos(math.tau * i / 26) * 3.90, math.sin(math.tau * i / 26) * 3.90, -0.42) for i in range(26)], UV, r=0.07, closed=True, glow=8)
    # it has brought its own night along: a round board with stars on it
    m = p.mark()
    p.sheet(circle(7.7, 36), K, t=0.6)
    p.sheet(circle(7.25, 36), "#1c2766", t=0.2, mat=PAPER, bevel=0.07).move(0, -0.16, 0)
    p.group(m).move(0, 4.7, 2.5)
    for q, w, c in ((6.55, 0.05, "#7f8fd0"), (4.95, 0.04, "#5a68b0")):
        p.band(circle(q, 36, 0, 2.5), w, c, y=4.42)
    k = 0
    while k < 30:
        x, z = r.uniform(-6.8, 6.8), r.uniform(-6.8, 6.8)
        if not 9 < x * x + z * z < 44 or z < -3.6:
            continue
        if k % 5 == 0:
            fstar(p, r.uniform(0.28, 0.55), x, z + 2.5, 4.42, (SILVER, "#c6cdda", "#8f7fd0")[k % 3], FOIL, 0.25, a0=r.uniform(70, 110))
        else:
            p.sheet(circle(r.uniform(0.045, 0.10), 5, x, z + 2.5), (ICEW, GOLD, ICEW)[k % 3], t=0.0, mat=NEON).move(0, 4.42, 0)
        k += 1
    marquee(p, circle(7.5, 36, 0, 2.5), GOLD, 2.1, 0.13, 4.3, 5.0)
    for x in (-4.4, 4.4):
        string(p, (x, 4.6, 8.6), (0, 0.1, 12.0), 0.04, CREAM)
    return p


def sz_petal():
    """One petal of crepe paper, hinged at the bottom."""
    p = Piece(312)
    rows = ((0.0, 0.10, 0.0), (0.42, 0.40, -0.16), (0.88, 0.52, -0.14), (1.22, 0.34, 0.06), (1.36, 0.05, 0.20))
    for side in (0, 1):
        for (z0, w0, y0), (z1, w1, y1) in zip(rows, rows[1:]):
            for s in (-1, 1):
                q = [(0, y0 + 0.02 * side, z0), (s * w0, y0 + 0.10 + 0.02 * side, z0), (s * w1, y1 + 0.10 + 0.02 * side, z1), (0, y1 + 0.02 * side, z1)]
                f = face(p, q, (0, -1 if side == 0 else 1, 0), shade(ROSE, (0.92 if s < 0 else 1.08) * (1.0 if side == 0 else 0.86)), PAPER)
                f.smooth = True
    return own_light(p)


def sz_jar():
    """A jam jar, upside down. Looks like glass only in the game."""
    p = Piece(313)
    lathe(p, [(1.36, 0.0), (1.42, 0.06), (1.30, 0.18), (1.42, 0.30), (1.30, 0.42), (1.38, 0.55), (1.62, 0.85), (1.66, 1.2), (1.66, 4.0), (1.56, 4.35), (1.30, 4.52), (0.9, 4.50), (0.01, 4.42)], "#bfe6f2", GLASS, 28)
    return own_light(p)


def sz_gardener():
    """Thimble, watering can, two pins. It has one job."""
    p = Piece(314)
    can, rim = "#2f7fa8", CREAM
    for s in (-1, 1):                                                 # legs: pins in buttons
        p.stick((s * 0.34, 0, 0.12), (s * 0.30, 0, 0.75), 0.06, SILVER, 5, TIN)
        lathe(p, [(0.24, 0), (0.26, 0.10), (0.01, 0.12)], RED, PLASTIC, 10).move(s * 0.38, -0.05, 0)
    lathe(p, [(0.62, 0.70), (0.68, 0.76), (0.68, 1.70), (0.60, 1.86), (0.42, 1.92)], can, TIN, 18, cols=[rim, can, rim, can])
    for z in (0.98, 1.50):
        lathe(p, [(0.69, z), (0.70, z + 0.03), (0.69, z + 0.06)], rim, TIN, 18)
    p.wire([(0.62, 0, 0.95), (1.10, 0, 1.15), (1.50, 0, 1.75), (1.72, 0, 2.05)], 0.13, can, TIN, k=7, r2=0.09)          # spout
    m = p.mark()
    lathe(p, [(0.09, 0), (0.30, 0.22), (0.31, 0.27), (0.01, 0.30)], BRASS, TIN, 12)
    p.group(m).turn(58, "Y").move(1.70, 0, 2.02)
    p.wire([(-0.60, 0, 1.70), (-1.05, 0, 1.85), (-1.20, 0, 1.45), (-1.0, 0, 1.0), (-0.64, 0, 0.92)], 0.075, can, TIN, k=6)
    p.wire([(-0.42, -0.45, 1.55), (-0.55, -0.75, 1.25), (-0.15, -0.88, 1.20)], 0.06, SILVER, k=5)                        # a hand on the hip
    # thimble
    n = 18
    lathe(p, [(0.70, 1.86), (0.74, 1.92), (0.74, 2.06), (0.66, 2.10), (0.56, 2.80), (0.48, 2.98), (0.30, 3.06), (0.01, 3.08)], SILVER, TIN, n, cols=[BRASS, BRASS, SILVER, SILVER, SILVER, SILVER, SILVER])
    for j, z in enumerate((2.62, 2.76, 2.88)):
        for i in range(9):
            a = math.radians(196 + 168 * (i + 0.5 * (j % 2)) / 8.5)
            q = 0.60 - 0.13 * (z - 2.45)
            p.sheet(circle(0.035, 5), "#5d6478", t=0, mat=TIN).turn(math.degrees(a) + 90, "Z").move(math.cos(a) * q, math.sin(a) * q - 0.012, z)
    p.eye(-0.20, 2.42, 0.19, -0.56, iris="#2c9a6a", n=16)
    p.eye(0.24, 2.44, 0.22, -0.56, iris="#2c9a6a", n=16)
    p.sheet([(-0.10, 3.0), (0.10, 3.0), (0.02, 3.42)], RED, t=0.03, mat=PAPER, bevel=0.0).move(0.1, -0.05, 0)
    return p


# --- the rocket beside the road --------------------------------------------------------------------------------------------
LAMPS_Z = (7.0, 12.6, 18.2, 23.8, 29.4)


def sz_pad():
    """Fifty metres of ladders lashed together, a hut, and five lamps that count."""
    p = Piece(321)
    p.slab(13.5, 6.2, 1.0, K, layers=1).move(0.6, -2.6, 0)
    for x, y, d in ((-4.6, 1.8, 0.62), (-1.0, 1.8, 0.55), (-4.6, -0.9, 1.0), (-1.0, -0.9, 0.96)):
        for i in range(3):
            z0, z1 = 0.9 + i * 16.2, 0.9 + (i + 1) * 16.2 + (0.9 if i < 2 else 0)
            ladder(p, (x, y + 0.16 * (i % 2), z0), (x, y + 0.16 * (i % 2), z1), 1.25, shade(SILVER, d), 1.45 if d > 0.9 else 5.4, 0.26)
            if i and d > 0.9:
                p.wire([(x - 0.8, y - 0.25, z0 + 0.3), (x + 0.8, y - 0.25, z0 + 0.55), (x + 0.8, y - 0.25, z0 + 0.9), (x - 0.8, y - 0.25, z0 + 0.65)], 0.09, CREAM, PAPER, True, 4)
    for i in range(8):
        z = 3.5 + i * 5.6
        a, b = (-4.6, -1.0) if i % 2 else (-1.0, -4.6)
        bar(p, (a, -0.75, z), (b, -0.75, z + 5.6), 0.26, 0.2, DULL)
        bar(p, (b, 1.9, z), (a, 1.9, z + 5.6), 0.26, 0.2, shade(DULL, 0.6))
        bar(p, (-5.2, -0.8, z), (-0.4, -0.8, z), 0.30, 0.3, SILVER)
    for i, z in enumerate(LAMPS_Z):                                   # sockets and numbers
        p.sheet(chamfer(3.0, 2.5, 0.3, -2.8, z - 1.25), SOOT, t=0.3, mat=PLASTIC, bevel=0.0).move(0, -1.50, 0)
        p.sheet(circle(0.85, 12, -2.05, z), SILVER, t=0.25, mat=TIN, bevel=0.0, holes=[circle(0.62, 12, -2.05, z)]).move(0, -1.72, 0)
        p.text(str(5 - i), 1.7, CREAM, 0.0, "BarlowCondensed-Bold", -3.65, -1.55, z - 0.62, res=1)
    # shelf the rocket stands on: a pie tin, a spoon to turn the flame away
    z = 33.6
    m = p.mark()
    lathe(p, [(2.0, 0), (2.9, 0.75), (3.2, 0.8), (3.2, 1.0), (2.8, 1.02)], SILVER, TIN, 26, flute=0.012)
    p.group(m).move(3.3, -0.2, z)
    lid(p, 2.75, z + 0.9, SOOT, TIN, 18, 3.3, -0.2)
    for y in (-0.9, 0.9):
        bar(p, (-0.6, y, z - 3.6), (2.6, y, z + 0.1), 0.34, 0.3, SILVER)
        bar(p, (-0.6, y, z + 0.1), (3.0, y, z + 0.1), 0.34, 0.3, SILVER)
    p.box(5.0, 3.6, 0.25, WOODY, mat=WOOD, bottom=True).move(-2.8, 0.4, z)
    rail2(p, -5.2, -0.4, z + 0.25, -1.3, 1.1, 1.6)
    # hoist
    bar(p, (-3.4, 0.2, 49.4), (4.4, 0.2, 51.6), 0.6, 0.6, SILVER, ends=True)
    bar(p, (-2.8, 0.2, 46.0), (1.0, 0.2, 50.6), 0.3, 0.3, DULL)
    p.sheet(circle(0.8, 14, 3.3, 50.8), RED, t=0.5, mat=PLASTIC, bevel=0.12).move(0, -0.35, 0)
    p.bolt(3.3, 50.8, 0.25, -0.36, BRASS)
    p.bulb(-3.4, 50.2, 0.40, REDN, 0.0, 7)
    # flight control
    p.box(4.6, 4.2, 3.6, NIGHT, mat=PCB, side=shade(NIGHT, 0.7)).move(4.2, 0.4, 1.0)
    pane(p, 4.2, 2.2, 2.7, 1.5, GOLD, CARDW, -1.74, n=2, sill=False)
    p.box(5.2, 4.8, 0.35, SILVER, mat=FOIL, bottom=True).move(4.2, 0.4, 4.6)
    m = p.mark()
    dish(p, 1.3, 0.5, SILVER, 8, seed=6, ribs=False)
    p.group(m)
    aim(p, (0.5, -0.5, 0.7)).move(5.2, 0.2, 6.2)
    p.stick((5.2, 0.3, 4.9), (5.2, 0.3, 6.1), 0.12, SILVER, 5, TIN)
    p.printed("poster_pull", -2.8, 3.6, 3.4, -1.20, 3, SOOT)
    p.neon([(-5.55, 2.0), (-5.55, 32.6)], UV, r=0.12, y=-1.1, glow=8)
    for i in range(7):
        dot(p, -0.2, 4.0 + i * 4.3, 0.15, GOLD, -1.2, 5, i / 7)
    return p


def sz_rocket():
    """Made by children, tested by nobody."""
    p = Piece(322)
    bottle_rocket(p, 0, 0, 0, 1.12, "#8fbfd2", RED, RED)
    p.wire([(math.cos(math.tau * i / 8) * 0.32, 0, 11.9 + math.sin(math.tau * i / 8) * 0.32) for i in range(8)], 0.07, SILVER, TIN, True, 4)
    return p


def sz_lamp():
    """One of the lamps that count."""
    p = Piece(323)
    p.ball(0.60, GOLD, 12, 5, NEON, z1=0.5).turn(90, "X")
    p.halo(0, 0, 4.2, GOLD, -0.7, 16, 1.0)
    return p


def sz_flame():
    """Tissue paper with a light behind it. Points up; origin where it burns."""
    p = Piece(324)
    for s, c, y in ((1.0, "#ff6a1a", 0.0), (0.66, "#ffb52e", -0.14), (0.34, "#fff0c0", -0.26)):
        o = smooth([(-0.55 * s, 0.35 * s), (-0.62 * s, 1.0 * s), (-0.22 * s, 2.0 * s), (0.10 * s, 3.1 * s), (0.30 * s, 1.9 * s), (0.62 * s, 1.1 * s), (0.50 * s, 0.35 * s), (0, 0)][::-1], 1)
        p.sheet(o, c, t=0.0, mat=NEON).move(0, y, 0)
    p.halo(0, 1.2, 3.4, "#ff8a2a", -0.4, 16, 0.9)
    return p


# --- stars to join ------------------------------------------------------------------------------------------------------------
def sz_dome():
    """The observatory: a mixing bowl, a cardboard tube, a chart of everything."""
    p = Piece(331)
    cy, R = 9.0, 12.0
    # drum of circuit board on a corrugated step
    p.slab(38, 14, 1.4, K, layers=1).move(3.0, -1.5, 0)
    lathe(p, [(R, 0), (R, 9.0), (R + 0.7, 9.2), (R + 0.7, 10.4), (R, 10.6)], NIGHT, PCB, 32, 176, 364, cols=[NIGHT, SILVER, SILVER, SILVER], scale=0.8).move(0, cy + 1.5, 1.4)
    glazing(p, R + 0.05, 5.0, 3.0, 5, 205, 250, GOLD, 0, cy + 1.5, SILVER, 0.4)
    glazing(p, R + 0.05, 5.0, 3.0, 5, 290, 335, "#ff9a5a", 0, cy + 1.5, SILVER, 0.4)
    q = p.mark()
    p.sheet(dome_door(3.6, 6.0), SOOT, t=0.8, mat=PLASTIC, bevel=0.2)
    p.panel(2.4, 4.2, WINDOW, ICEW, 0, -0.05, 0.3, ((12, 0), (13, 0), (13, 1), (12, 1)))
    p.group(q).move(0, cy + 1.5 - R - 0.6, 1.4)
    # the bowl, with a slit
    z0 = 12.0
    prof = [(R * math.cos(math.radians(a)) * 0.99, z0 + R * 0.98 * math.sin(math.radians(a))) for a in (0, 14, 28, 42, 56, 70, 82)] + [(0.01, z0 + R * 0.98)]
    m = p.mark()
    lathe(p, prof, SILVER, TIN, 28, 176, 284, cols=[SILVER, shade(SILVER, 0.95), SILVER, shade(SILVER, 0.96), SILVER, shade(SILVER, 0.95), SILVER])
    lathe(p, prof, SILVER, TIN, 8, 316, 364, cols=[SILVER, shade(SILVER, 0.95), SILVER, shade(SILVER, 0.96), SILVER, shade(SILVER, 0.95), SILVER])
    lathe(p, [(q_[0] * 0.95, z0 + (q_[1] - z0) * 0.95) for q_ in prof], "#241f4a", TIN, 10, 270, 330, flip=False)
    for a in (284, 316):                                              # rails of the slit
        t = math.radians(a)
        p.wire([(math.cos(t) * q_[0] * 1.015, math.sin(t) * q_[0] * 1.015, z0 + (q_[1] - z0) * 1.015) for q_ in prof[:-1]], 0.24, DULL, TIN, k=5)
    p.group(m).move(0, cy + 1.5, 0)
    p.neon([(math.cos(t) * (R + 0.9), cy + 1.5 + math.sin(t) * (R + 0.9), 11.3) for t in [math.radians(184 + 172 * k / 17) for k in range(18)]], UV, r=0.16, glow=7)
    # telescope: kitchen roll and a jam-jar lid
    m = p.mark()
    lathe(p, [(1.7, -2.0), (1.7, 9.0)], K, CARD, 16, scale=0.6)
    lathe(p, [(1.95, 8.6), (2.25, 8.8), (2.25, 13.6), (2.1, 13.8), (2.0, 13.4), (2.0, 12.2)], SOOT, PLASTIC, 18)
    lathe(p, [(2.0, 12.6), (1.2, 12.95), (0.01, 13.05)], "#4a2fae", GLASS, 18)
    for z in (1.0, 4.0, 7.0):
        lathe(p, [(1.76, z), (1.76, z + 0.5)], shade(K, 0.62), CARD, 16)
    lathe(p, [(2.32, 9.6), (2.32, 10.3)], RED, PLASTIC, 18)
    d = Vector((0.50, -0.46, 0.74)).normalized()
    p.group(m)
    aim(p, d).move(0.4, cy - 1.0, z0 + 2.0)
    tip = Vector((0.4, cy - 1.0, z0 + 2.0)) + d * 13.4
    p.halo(tip.x + 0.2, tip.z + 0.2, 4.0, UV, tip.y - 1.0, 16, 0.8)
    # chart on two lolly sticks
    for x in (15.6, 21.0):
        lolly(p, (x, 1.4), (x, 14.6), 0.8, y=1.6, bolt=False)
    p.sheet(rect(10.6, 9.0, 18.3, 5.0), "#1c2350", t=0.4, mat=PAPER, bevel=0.12).move(0, 1.2, 0)
    p.band([(13.5, 5.5), (23.1, 5.5), (23.1, 13.5), (13.5, 13.5)], 0.14, "#8f9bd0", y=1.16)
    pts = [(14.4 + 7.8 * x / 94, 7.0 + (z - 14) * 0.30) for x, z in ((0, 14), (14, 20), (30, 23), (46, 19), (60, 24), (78, 30), (94, 26))]
    p.band(pts, 0.10, "#aeb8e6", y=1.15, closed=False)
    for i, (x, z) in enumerate(pts):
        fstar(p, 0.42, x, z, 1.12, "#d9dfee", FOIL, 0.2)
        p.text(str(i + 1), 1.0, "#aeb8e6", 0.0, "BarlowCondensed-Bold", x + 0.1, 1.14, z - 1.35, res=1)
    for x in (14.2, 22.4):
        p.stick((x, 1.0, 14.0), (x, -0.4, 15.2), 0.08, SILVER, 4, TIN)
        p.bulb(x, 14.9, 0.24, GOLD, -0.6, 7)
    ladder(p, (-12.6, 1.2, 1.4), (-9.4, 3.8, 13.6), 1.3, SILVER, 0.95, 0.2)
    return p


def sz_thread():
    """Ten metres of light, pulled from star to star."""
    p = Piece(332)
    p.neon([(0, 0), (2.5, 0), (5, 0), (7.5, 0), (10, 0)], ICEW, r=0.10, glow=9)
    return p


# --- the wind machine ---------------------------------------------------------------------------------------------------------
FAN_YAW = 34.0                                                        # degrees; the game turns the blades the same way


def sa_fan():
    """A biscuit tin that learned to breathe out. Mouth at the origin, looking to the right and a little at us."""
    p = Piece(341)
    R = 8.4
    m = p.mark()                                                      # built upright, mouth up
    lathe(p, [(3.0, -8.2), (4.6, -8.0), (6.9, -6.2), (R - 0.3, -5.6), (R, -5.2), (R, -1.2), (R + 0.6, -0.9), (R + 0.9, -0.3), (R + 0.7, 0.1), (R + 0.1, 0.1)], NIGHT, TIN, 32,
          cols=[SOOT, SILVER, SILVER, SILVER, NIGHT, SILVER, SILVER, SILVER, SILVER])
    lathe(p, [(R - 0.2, -5.0), (R - 0.1, 0.0)], "#39406a", TIN, 28, flip=True)
    lid(p, R - 0.2, -4.9, "#1a1c34", TIN, 24)
    for i in range(16):
        a = math.tau * i / 16
        fstar(p, 0.75, 0, 0, 0, SILVER, FOIL, 0.2)
        p.turn(90 + math.degrees(a), "Z").move(math.cos(a) * (R + 0.03), math.sin(a) * (R + 0.03), -3.2)
    for q in (2.6, 5.2, 7.6):                                         # guard
        p.wire([(math.cos(math.tau * i / 26) * q, math.sin(math.tau * i / 26) * q, 0.25 + 0.5 * (1 - q / 8.4)) for i in range(26)], 0.10, SILVER, TIN, True, 4)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        p.stick((math.cos(a) * 1.0, math.sin(a) * 1.0, 0.75), (math.cos(a) * R, math.sin(a) * R, 0.1), 0.09, SILVER, 4, TIN)
    lathe(p, [(1.3, 0.45), (1.3, 0.8), (1.0, 0.95), (0.01, 1.0)], RED, PLASTIC, 14)
    p.neon([(math.cos(math.tau * i / 34) * (R + 1.0), math.sin(math.tau * i / 34) * (R + 1.0), -0.45) for i in range(34)], ICEW, r=0.14, closed=True, glow=8)
    p.group(m).turn(90, "Y")
    for x in (-5.0, -1.6):                                            # straps to the hook
        p.stick((x, 0, R - 0.1), (-3.3, 0, R + 7.0), 0.16, DULL, 5, TIN)
    p.wire([(-3.3 + math.cos(math.tau * i / 10) * 0.8, 0, R + 7.6 + math.sin(math.tau * i / 10) * 0.8) for i in range(10)], 0.18, SILVER, TIN, True, 5)
    p.last = list(p.bm.verts)
    return p.turn(-FAN_YAW, "Z")


def sa_blades():
    """Six wooden spoons round a cork. Axis along +Y, spun by the game."""
    p = Piece(342)
    for i in range(6):
        o = [(0.5, -0.45), (3.6, -0.5), (4.6, -1.5), (6.4, -1.75), (7.3, -0.8), (7.4, 0.5), (6.4, 1.35), (4.6, 1.1), (3.6, 0.45), (0.5, 0.45)]
        m = p.mark()
        p.sheet(smooth(o, 1), (WOODY, "#c98f4e")[i % 2], t=0.22, mat=WOOD, bevel=0.06)
        p.group(m).turn(24, "X").turn(i * 60, "Y")
    p.sheet(circle(1.5, 16), RED, t=1.0, mat=PLASTIC, bevel=0.25).move(0, -0.6, 0)
    return own_light(p)


def sa_ribbon():
    """Tissue tied to the guard. Shows which way it blows."""
    p = Piece(343)
    n = 8
    for i in range(n):
        x0, x1 = i * 0.9, (i + 1) * 0.9
        z0, z1 = 0.30 * math.sin(i * 1.3) * min(1, i / 2), 0.30 * math.sin((i + 1) * 1.3) * min(1, (i + 1) / 2)
        w = 0.34 * (1 - 0.35 * i / n)
        p.poly([(x0, 0, z0 - w), (x1, 0, z1 - w), (x1, 0, z1 + w), (x0, 0, z0 + w)], shade("#8f7fd0", 1.0 + 0.25 * (i % 2)), PAPER, both=False)
    return own_light(p)


# --- the end of the journey ---------------------------------------------------------------------------------------------------
def lace(p, a, b, w, n, color, y=0.0, r=0.5, t=0.3):
    """A girder: two rails with a zigzag between them."""
    a, b = v3(a, y), v3(b, y)
    u = (b - a).normalized()
    s = Vector((u.z, 0, -u.x)).normalized() * w / 2
    for k in (-1, 1):
        bar(p, a + s * k, b + s * k, r, r, color)
    for i in range(n):
        k = 1 if i % 2 else -1
        q0, q1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        bar(p, q0 + s * k, q1 - s * k, t, t, shade(color, 0.86))
    return p


def room(p, x, y, z, w, h, d, color, mat, panes, seed=1):
    """A little house stuck into the ironwork."""
    r = random.Random(seed)
    p.box(w - 0.3, d, h, shade(color, 0.7), mat=mat, bottom=True).move(x, y + d / 2 + 0.3, z)
    p.sheet(rect(w, h, x, z), color, t=0.5, mat=mat).move(0, y, 0)
    pw = (w - 1.0) / panes
    for i in range(panes):
        pane(p, x - w / 2 + 0.5 + pw * (i + 0.5), z + h * 0.30, pw * 0.62, h * 0.42, r.choice((GOLD, GOLD, "#ff9a5a", ICEW)), CARDW, y, sill=False)
    shelf(p, w, d, z + h + 0.9, over=0.6, h=0.9, x=x, y=y)
    return p


def sm_tower():
    """The winch. It takes all afternoon, and then it is evening. x = 0 is fourteen metres left of the gate, the Moon hangs 84 m to the right."""
    p = Piece(401)
    F, B = 0.0, 22.0
    left = lambda z: -21.0 + 12.0 * (z + 40) / 160
    right = lambda z: 13.0 - 12.0 * (z + 40) / 160
    yf = lambda z: F + 5.0 * (z + 40) / 160
    yb = lambda z: B - 7.0 * (z + 40) / 160
    top = 118.0
    lace(p, (left(-40), yf(-40), -40), (left(top), yf(top), top), 2.6, 25, SILVER, r=0.62, t=0.36)
    lace(p, (right(-40), yf(-40), -40), (right(top), yf(top), top), 2.6, 25, SILVER, r=0.62, t=0.36)
    for q in (left, right):
        bar(p, (q(-40), yb(-40), -40), (q(top), yb(top), top), 1.6, 1.0, shade(DULL, 0.62))
    lv = (-14, 14, 38, 60, 80, 100, 118)
    for z0, z1 in zip(lv, lv[1:]):
        bar(p, (left(z1), yf(z1), z1), (right(z1), yf(z1), z1), 1.0, 0.9, SILVER)
        bar(p, (left(z1), yb(z1), z1), (right(z1), yb(z1), z1), 0.9, 0.6, shade(DULL, 0.55))
        for a, b in ((left, right), (right, left)):
            if z0 not in (14, -14):
                bar(p, (a(z0), yf(z0) + 0.4, z0), (b(z1), yf(z1) + 0.4, z1), 0.55, 0.4, DULL)
            bar(p, (a(z0), yb(z0), z0), (b(z1), yb(z1), z1), 0.55, 0.4, shade(DULL, 0.5))
    for z in (38, 60, 80, 100):
        for q in (left, right):
            p.sheet(circle(1.7, 8, q(z), z), DULL, t=0.35, mat=TIN, bevel=0.0).move(0, yf(z) - 1.0, 0)
            rivet(p, q(z), z, 0.55, yf(z) - 1.0, COPPER)
    # the floor of the winch; the reel stands in the middle and is a piece of its own
    shelf(p, 40, 15, 14.4, over=1.4, h=1.7, x=-4.0, y=0.4)
    rail2(p, -23.4, 15.4, 14.5, -0.9, 1.2, 3.0)
    for x in (-4.0,):                                                 # trestle for the axle
        for k in (-1, 1):
            bar(p, (x + k * 7.6, 9.6, 14.5), (x, 9.6, 26.0), 1.1, 1.0, "#8a5a30", WOOD)
    # sign on two chains
    p.sheet(rrect(27.0, 7.2, 0.8, -4.0, 4.0), SOOT, t=0.9, mat=PLASTIC, bevel=0.2).move(0, -0.6, 0)
    p.neon_text("THE MOON", 11.0, GOLD, -4.0, -0.9, 5.3, r=0.24, font="Bungee-Regular", glow=5.5, res=1, solid=False)
    marquee(p, rrect(26.0, 6.2, 0.6, -4.0, 4.5), ICEW, 3.2, 0.24, -0.7, 4.4)
    for x in (-15.0, 7.0):
        links(p, (x, -0.2, 11.0), (x, -0.2, 13.2), 0.40)
    # winch driver's cabin, and the shed with the thermos
    m = p.mark()
    p.box(6.4, 6.0, 7.4, RED, mat=TIN, bottom=True, side=shade(RED, 0.6)).move(0, 3.4, 0)
    p.sheet(rect(6.8, 7.4), RED, t=0.5, mat=TIN, holes=[rrect(4.8, 3.2, 0.4, 0, 3.0)], bevel=0.12)
    p.panel(5.0, 3.4, PULSE, "#d98a1e", 0, 0.44, 2.9, "unit")
    for x in (-1.5, 0.0, 1.5):
        p.stick((x, 0.15, 2.9), (x, 0.15, 6.3), 0.11, CARDW, 4, TIN)
    matchman(p, 3.6, "#4a68b8").move(-0.6, 0.55, 1.9)
    p.box(7.6, 7.4, 0.5, SILVER, mat=FOIL, bottom=True).move(0, 3.2, 7.4)
    p.sheet(rect(6.2, 0.7, 0, 0.7), "#d9a23a", t=0.0, mat=STRIPE).move(0, -0.04, 0)
    p.group(m).move(-18.4, 1.8, 14.4)
    m = p.mark()
    dish(p, 1.9, 0.7, SILVER, 8, seed=14, ribs=False)
    p.group(m)
    aim(p, (0.6, -0.5, 0.6)).move(-19.6, 4.0, 23.8)
    p.stick((-19.6, 4.2, 22.0), (-19.6, 4.2, 23.8), 0.16, SILVER, 5, TIN)
    m = p.mark()
    room(p, 11.6, 2.4, 14.4, 6.2, 5.4, 6, NIGHT, PCB, 2, 2)
    room(p, -9.0, 3.0, 38.4, 11.0, 6.0, 7, SILVER, FOIL, 3, 3)
    room(p, 2.4, 3.0, 38.4, 8.0, 4.6, 7, "#5a4aa8", CARD, 2, 4)
    room(p, -6.5, 3.4, 60.4, 12.0, 6.0, 7, GREEN, PCB, 3, 5)
    room(p, -1.4, 3.8, 80.4, 8.0, 5.6, 7, K, CARD, 2, 6)
    p.group(m)
    for a, b, n in (((left(60), 0.0, 60), (right(38), 0.0, 39.0), 8), ((-23.0, -0.6, 21.5), (15.0, -0.6, 21.0), 11), ((right(100), 1.6, 100), (left(80), 1.6, 80), 6)):
        prev = Vector(a)
        for i in range(n + 1):                                        # warm lamps on a wire
            t = i / n
            q = Vector(a).lerp(Vector(b), t) - Vector((0, 0, math.sin(t * math.pi) * 3.0))
            if i:
                p.stick(prev, q, 0.06, INK, 3, PLASTIC)
                if i < n:
                    dot(p, q.x, q.z - 0.35, 0.34, GOLD, q.y - 0.1, 5)
            prev = q
    # head: machine house, mast, jib, counterweights
    p.box(15.5, 13, 9.5, "#5a4aa8", mat=TIN, bottom=True, side="#43367e").move(-4.0, 9.0, 118.5)
    glazing_row(p, -10.8, 2.8, 2.46, 121.5, 3.6, 6, GOLD)
    p.box(17.0, 14.2, 1.0, SILVER, mat=FOIL, bottom=True).move(-4.0, 9.0, 128.0)
    m = p.mark()
    lace(p, (0, 0, 0), (0, 0, 24), 2.4, 6, SILVER, r=0.5, t=0.3)
    p.group(m).move(-4.0, 6.5, 129)
    p.bulb(-4.0, 154.4, 1.0, REDN, 6.0, 7)
    jt = lambda x: 131.0 + 0.09 * x
    for z, y in ((0.0, 4.2), (5.0, 6.4)):
        bar(p, (1.0, y, jt(1) + z), (86.0 if z == 0 else 78.0, y, jt(86 if z == 0 else 78) + z * (1 if z == 0 else 0.55)), 0.9, 0.8, SILVER, ends=True)
    top_ = lambda x: jt(x) + 5.0 - 2.25 * x / 78
    for i in range(11):
        x0, x1 = 2.0 + i * 6.9, 5.45 + i * 6.9
        bar(p, (x0, 4.4, jt(x0)), (x1, 6.2, top_(x1)), 0.45, 0.4, DULL)
        bar(p, (x1, 6.2, top_(x1)), (x0 + 6.9, 4.4, jt(x0 + 6.9)), 0.45, 0.4, DULL)
        dot(p, x0 + 1.5, jt(x0 + 1.5) - 0.8, 0.30, GOLD, 3.7, 5, i / 11)
    for x in (38.0, 76.0):
        p.stick((-4.0, 6.5, 152.0), (x, 6.0, jt(x) + 4.0), 0.22, SILVER, 4, TIN)
    p.stick((-4.0, 6.5, 152.0), (-30.0, 6.0, 132.0), 0.22, SILVER, 4, TIN)
    bar(p, (-11.0, 5.4, 129.5), (-33.0, 5.4, 131.0), 1.2, 1.2, SILVER, ends=True)
    for i, c in enumerate((RED, NIGHT, "#c9a263")):
        lathe(p, [(3.2, 0), (3.3, 0.2), (3.3, 7.0), (3.2, 7.2)], c, TIN, 12, 180, 360, cols=[SILVER, c, SILVER]).move(-19.5 - i * 5.6, 5.4, 122.0 - i * 0.6)
        p.stick((-19.5 - i * 5.6, 3.4, 129.0), (-19.5 - i * 5.6, 3.4, 131), 0.2, SILVER, 4, TIN)
    for x, z in ((5.0, 125.0), (80.7, 135.8)):                       # wheels the chain runs over
        p.sheet(circle(3.6, 20, x, z), WOODY, t=1.2, mat=WOOD, bevel=0.25).move(0, 1.6, 0)
        p.band(circle(2.9, 20, x, z), 0.3, shade(WOODY, 0.6), y=1.56, mat=WOOD)
        rivet(p, x, z, 0.8, 0.4, BRASS)
    return p


def glazing_row(p, x, y, w, z, h, n, glow):
    """A straight band of windows."""
    k = p.rng.randint(0, 40)
    p.panel(w * n, h, WINDOW, glow, x + w * n / 2, y - 0.4, z, ((k, 0), (k + n, 0), (k + n, 1), (k, 1)))
    for i in range(n + 1):
        bar(p, (x + i * w, y - 0.55, z - 0.2), (x + i * w, y - 0.55, z + h + 0.2), 0.36, 0.3, SILVER)
    for q in (z - 0.2, z + h + 0.2):
        bar(p, (x - 0.2, y - 0.6, q), (x + n * w + 0.2, y - 0.6, q), 0.4, 0.4, SILVER)
    return p


def sm_drum():
    """The reel, ten metres in radius, teeth on the rim. Axis along Y, turned by the game."""
    p = Piece(402)
    m = p.mark()
    p.sheet(cog(10.2, 40, 0.75), "#8d96aa", t=0.7, mat=TIN, bevel=0.0).move(0, 0.9, 0)
    p.sheet(circle(9.2, 32), WOODY, t=1.1, mat=WOOD, holes=[circle(1.5, 10, math.cos(math.tau * i / 6 + 0.5) * 5.6, math.sin(math.tau * i / 6 + 0.5) * 5.6) for i in range(6)], bevel=0.30)
    for q, w, c in ((8.2, 0.45, "#a86e35"), (3.3, 0.35, "#a86e35")):
        p.band(circle(q, 32), w, c, y=-0.03, mat=WOOD)
    for i in range(6):
        a = math.tau * i / 6
        p.sheet(shift(rrect(5.4, 1.1, 0.4, 5.5, -0.55, 3), 0, 0, 1, math.degrees(a)), "#c98f4e", t=0.4, mat=WOOD, bevel=0.0).move(0, -0.4, 0)
        rivet(p, math.cos(a) * 7.5, math.sin(a) * 7.5, 0.36, -0.42, SILVER)
    p.sheet(circle(2.6, 18), RED, t=0.8, mat=PLASTIC, bevel=0.2).move(0, -0.8, 0)
    p.bolt(0, 0, 1.0, -0.8, BRASS)
    p.group(m)
    for i in range(2):                                                # rope, seen through the holes
        p.wire([(math.cos(math.tau * k / 18) * 7.6, 2.0 + i * 1.2, math.sin(math.tau * k / 18) * 7.6) for k in range(18)], 0.60, (SILVER, DULL)[i % 2], TIN, True, 4)
    return own_light(p)


def sm_pinion():
    """The small wheel that does the work, with its crank."""
    p = Piece(406)
    p.sheet(cog(2.55, 10, 0.75), RED, t=0.9, mat=PLASTIC, bevel=0.0, holes=[circle(0.5, 7, math.cos(math.tau * i / 5) * 1.3, math.sin(math.tau * i / 5) * 1.3) for i in range(5)])
    p.bolt(0, 0, 0.55, 0.0, BRASS)
    p.sheet(rrect(0.8, 4.2, 0.38, 0, -0.4, 3), SILVER, t=0.3, mat=TIN, bevel=0.08).move(0, -0.75, 0)
    p.stick((0, -0.8, 3.4), (0, -2.2, 3.4), 0.36, WOODY, 7, WOOD)
    return own_light(p)


def sm_hook():
    """What holds the Moon. Origin at its upper edge."""
    p = Piece(403)
    p.sheet(rrect(7.0, 4.4, 1.0, 0, -4.2, 3), DULL, t=0.8, mat=TIN, bevel=0.2).move(0, -0.8, 0)
    for x in (-2.4, 2.4):
        for z in (-3.0, -1.0):
            rivet(p, x, z, 0.55, -0.8, COPPER)
    p.wire([(math.cos(math.tau * i / 18) * 2.3, -0.6, 1.8 + math.sin(math.tau * i / 18) * 2.3) for i in range(18)], 0.42, SILVER, TIN, True, 6)
    ctl = [(0.2, 11.4), (0.2, 9.4), (0.7, 8.2), (2.0, 7.2), (2.9, 5.6), (2.7, 3.9), (1.4, 2.7), (-0.3, 2.5), (-1.7, 3.3), (-2.3, 4.7), (-2.35, 5.4)]
    pts = []
    for i in range(len(ctl) - 1):                                     # a hook has no corners
        a, b, c, d = ctl[max(i - 1, 0)], ctl[i], ctl[i + 1], ctl[min(i + 2, len(ctl) - 1)]
        for t in (0.0, 0.5):
            pts.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    pts.append(ctl[-1])
    p.wire([(x, -0.6, z) for x, z in pts], 0.95, RED, PLASTIC, k=8, r2=0.36)
    p.sheet(chamfer(6.4, 7.0, 1.4, 0.2, 10.6), RED, t=2.0, mat=PLASTIC, bevel=0.3).move(0, -1.6, 0)
    p.sheet(rect(5.0, 0.8, 0.2, 11.2), "#d9a23a", t=0.0, mat=STRIPE).move(0, -1.64, 0)
    for z in (13.0, 16.0):
        p.sheet(circle(1.4, 16, 0.2, z), SILVER, t=0.4, mat=TIN, bevel=0.14).move(0, -2.0, 0)
        rivet(p, 0.2, z, 0.55, -2.0, BRASS)
    return p


def pillow(p, w, h, d, color, mat, n=8, button=None):
    """Stuffed cloth."""
    before = p._begin()
    grid = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / n * 2 - 1
            t = max(0.0, (1 - u * u) * (1 - v * v)) ** 0.38
            pinch = 1 - 0.10 * (1 - (1 - v * v) ** 0.5) * abs(u) - 0.02 * math.sin(v * 9)
            row.append(((u * w / 2 * (1 - 0.09 * (1 - v * v)), -t * d / 2, h / 2 + v * h / 2 * (1 - 0.09 * (1 - u * u))), (u * w / 2, v * h / 2)))
        grid.append(row)
    k = 1.0 / METRES.get(mat, 6.0)
    V = [[p.bm.verts.new(q[0]) for q in row] for row in grid]
    for j in range(n):
        for i in range(n):
            f = p._face((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]), color, mat, [(grid[a][b][1][0] * k, grid[a][b][1][1] * k) for a, b in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))])
            f.smooth = True
    if button:
        p.sheet(circle(w * 0.07, 10, 0, h / 2), button, t=0.1, mat=PLASTIC, bevel=0.03).move(0, -d / 2 - 0.03, 0)
    return p._end(before)


def sm_stage():
    """Where the street ends. x = 0 is the gate: a pier from 16 to 74 m, a nest to land in, a post box, a ladder against the sky."""
    p = Piece(404)
    x0, x1, yf, yb = 16.0, 62.0, -3.0, 22.0
    cy, R = (yf + yb) / 2, (yb - yf) / 2
    prow = [(x1 + math.cos(a) * R, cy + math.sin(a) * R) for a in [math.radians(-90 + 180 * i / 14) for i in range(15)]]
    out = [(x0, yf)] + prow + [(x0, yb)]

    def flat(pts, z, color, mat, scale=1.0):
        vs = [p.bm.verts.new((q[0], q[1], z)) for q in pts]
        f = p.bm.faces.new(vs)
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
        p._paint((f,), color, mat, scale)
    flat(out, 0.02, "#a3acc0", FOIL, 0.7)
    inner = [(x0, yf + 1.6)] + [(x1 + math.cos(math.radians(-90 + 180 * i / 14)) * (R - 1.6), cy + math.sin(math.radians(-90 + 180 * i / 14)) * (R - 1.6)) for i in range(15)] + [(x0, yb - 1.6)]
    flat(inner, 0.05, "#1b2764", PLASTIC, 0.7)
    lane = [(q[0] + (0.0 if i in (0, len(inner) - 1) else (cy - q[1]) * 0 - 0.9 * (q[0] - x1) / R), q[1] + (0.9 if q[1] < cy else -0.9) * abs(q[1] - cy) / R) for i, q in enumerate(inner)]
    trace(p, lane, 0.42, z=0.065)
    for i in range(7):                                                # this way to the nest, and on to the Moon
        for y, x in ((13.6, 20.0 + i * 6.6), (3.0, 17.4 + i * 1.7)):
            if y < 5 and i > 1:
                continue
            for k in (-1, 1):
                face(p, [(x, y + k * 2.6, 0.07), (x + 1.0, y + k * 2.6, 0.07), (x + 2.6, y, 0.07), (x + 1.6, y, 0.07)], (0, 0, 1), "#c9a14a", TIN, None, 0.6)
    # edge: foil lip, tin, raw board, light
    run = 0.0
    edge = [(x0, yf)] + prow
    for a, b in zip(edge, edge[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        d = Vector((b[0] - a[0], b[1] - a[1], 0))
        if (d.x, d.y) != (0, 0) and d.x > -0.98 * l:
            n = Vector((d.y, -d.x, 0)).normalized()
            if n.y < 0.34:
                u0, u1 = run, run + l
                for z0, z1, c, mt, push in ((-0.32, 0.03, SILVER, FOIL, 0.06), (-1.72, -0.28, "#8a93a8", TIN, 0.0), (-2.70, -1.72, CORE, EDGE, -0.05)):
                    o = Vector((a[0], a[1], z0)) + n * push
                    k = 1.0 / METRES[mt]
                    uv = ((u0 * k, 0), (u1 * k, 0), (u1 * k, (z1 - z0) * k), (u0 * k, (z1 - z0) * k)) if mt != EDGE else ((u0 * FLUTES, 0), (u1 * FLUTES, 0), (u1 * FLUTES, FLUTES), (u0 * FLUTES, FLUTES))
                    p._quad(o, d, (0, 0, z1 - z0), c, mt, 1.0, uv)
        run += l
    p.neon([(q[0] + (0.1 if q[0] > x1 + 5 else 0), q[1] - 0.08, -1.95) for q in edge[:11]], GOLD, r=0.13, glow=8)
    n = 13
    for i in range(n):                                                # lamps along both edges, running towards the Moon
        x = x0 + 1.5 + i * (x1 - x0 - 1.0) / (n - 1)
        for y in (yf + 0.7, yb - 0.8):
            lathe(p, [(0.34, 0), (0.24, 0.35)], SILVER, TIN, 6, 180, 360).move(x, y, 0.05)
            dot(p, x, 0.62, 0.26, GOLD if i % 3 else ICEW, y, 6, i / 5)
    for i in range(1, 8):
        a = math.radians(-90 + 180 * i / 8)
        dot(p, x1 + math.cos(a) * (R - 0.8), 0.6, 0.26, GOLD, cy + math.sin(a) * (R - 0.8), 6, i / 5)
    # the nest: rolled foil round cotton, cushions
    c, a_, b_, by = 39.0, 17.0, 5.6, 3.3
    rim = [(c + math.cos(t) * a_, by + math.sin(t) * b_, 0.42 + 0.75 * max(0.0, math.sin(t)) ** 1.7) for t in [math.tau * i / 30 for i in range(30)]]
    p.wire(rim, 0.52, SILVER, FOIL, True, 6)
    m = p.mark()
    r = random.Random(7)
    balls = [(c + (i / 8 * 2 - 1) * 13.6, by + 2.4 + r.uniform(-0.4, 0.4), 0.5 + r.uniform(-0.1, 0.4), r.uniform(1.75, 2.35)) for i in range(9)]
    balls += [(c + (i / 9 * 2 - 1) * 14.6, by - 1.6 + r.uniform(-0.3, 0.3), -0.50 + r.uniform(-0.1, 0.1), r.uniform(1.55, 1.85)) for i in range(10)]
    cotton(p, balls, "#cbc6de", 41, 0.05, fine=0.68, fuzz=0.35, lamps=[(c - 9, by + 0.4, 1.4, 3.4, GOLD), (c + 8, by + 0.4, 1.4, 3.4, GOLD), (c, by + 0.8, 1.8, 3.0, UV)])
    p.group(m)
    for x, y, z, w, h, col, mt, tilt, sp, bt in ((-11.5, 0.9, 0.9, 3.4, 2.7, WHITE, TARTAN, -24, 8, RED), (-6.4, 1.5, 1.2, 3.8, 3.0, "#4a68b8", DENIM, -20, -10, CREAM), (0.6, 1.9, 1.5, 3.3, 3.0, "#8f4fd0", KNIT, -18, 6, GOLD),
                                                 (6.4, 1.4, 1.1, 3.9, 2.8, RED, KNIT, -22, -7, CREAM), (12.0, 0.7, 0.8, 3.0, 2.6, WHITE, TARTAN, -26, 12, NIGHT)):
        m = p.mark()
        pillow(p, w, h, 1.5, col, mt, 7, bt)
        p.group(m).turn(tilt, "X").turn(sp, "Y").move(c + x, by + y, z)
    for x, y, z, w, h, col, mt, sp in ((-3.0, -1.2, 0.35, 3.0, 2.2, "#4fa08c", KNIT, 10), (9.4, -1.0, 0.35, 2.8, 2.0, "#4a68b8", DENIM, -14)):
        m = p.mark()
        pillow(p, w, h, 1.3, col, mt, 6)
        p.group(m).turn(-66, "X").turn(sp, "Z").move(c + x, by + y, z)
    # a target for anybody who can aim, painted
    m = p.mark()
    # post box, and a lamp to find it by
    bx, bz = 66.2, 0.0
    lathe(p, [(0.75, 0), (0.75, 0.25), (0.32, 0.45), (0.28, 1.5)], SOOT, TIN, 10).move(bx, 2.0, 0)
    p.box(2.5, 1.9, 2.2, RED, mat=PLASTIC, bottom=True, side=shade(RED, 0.7)).move(bx, 2.0, 1.5)
    q = p.mark()
    lathe(p, [(1.25, 0), (1.25, 1.9)], RED, PLASTIC, 14, 0, 180).turn(90, "X").move(bx, 2.95, 3.7)
    p.sheet([(bx - 1.25, 3.7), (bx + 1.25, 3.7)] + arc(1.25, 0, 180, 10, bx, 3.7)[1:-1], RED, t=0.0, mat=PLASTIC).move(0, 1.04, 0)
    p.sheet(rrect(1.7, 0.30, 0.1, bx, 3.35), INK, t=0.0, mat=PAPER).move(0, 1.01, 0)
    p.sheet(rrect(2.0, 0.16, 0.06, bx, 3.70), SILVER, t=0.12, mat=TIN, bevel=0.03).move(0, 0.92, 0)
    p.printed("stamp_moon", bx, 2.45, 1.35, 1.0, -3, RED)
    p.stick((bx + 1.35, 1.9, 2.6), (bx + 1.35, 1.9, 4.6), 0.07, SILVER, 5, TIN)
    p.poly([(bx + 1.36, 1.85, 4.6), (bx + 2.5, 1.85, 4.25), (bx + 1.36, 1.85, 3.9)], GOLD, PAPER)
    p.halo(bx, 3.1, 3.0, GOLD, 0.6, 14, 0.35)
    post_ = p.mark()
    p.wire([(bx - 2.6, 2.6, 0), (bx - 2.6, 2.6, 5.6), (bx - 2.3, 2.5, 6.6), (bx - 1.5, 2.3, 6.9), (bx - 0.9, 2.2, 6.4)], 0.13, SILVER, k=6)
    lathe(p, [(0.85, 0), (0.30, 0.65), (0.16, 0.85)], "#6b55b8", FOIL, 16, flute=0.05).move(bx - 0.9, 2.2, 5.6)
    p.ball(0.34, GOLD, 9, 6, NEON).move(bx - 0.9, 2.2, 5.6)
    p.halo(bx - 0.9, 5.5, 2.4, GOLD, 1.4, 14, 0.8)
    # two chairs that were put out to watch
    for x, col, mt in ((x1 - 1.0, WHITE, TARTAN), (x1 - 4.6, "#4a68b8", DENIM)):
        for sy in (-0.9, 0.9):
            bar(p, (x - 1.3, 15 + sy, 0.05), (x + 1.2, 15 + sy, 2.7), 0.2, 0.2, WOODY, WOOD)
            bar(p, (x + 1.2, 15 + sy, 0.05), (x - 0.6, 15 + sy, 1.5), 0.2, 0.2, WOODY, WOOD)
        p.strip([(x - 1.1, 1.0), (x - 0.4, 0.75), (x + 0.3, 1.1), (x + 1.2, 2.6)], 1.7, col, 0.06, mt, y=14.2)
    # what holds the pier
    yt = -1.4
    bar(p, (x0, yt, -3.05), (72.0, yt, -3.05), 0.7, 0.6, SILVER)
    bar(p, (x0, yt, -7.7), (60.0, yt, -7.7), 0.8, 0.7, SILVER)
    bar(p, (60.0, yt, -7.7), (72.6, yt, -3.2), 0.8, 0.7, SILVER)
    for i in range(4):
        xa = x0 + 2.0 + i * 12.0
        ladder(p, (xa + 6, yt + 0.1, -7.7), (xa, yt + 0.1, -3.05), 1.15, shade(SILVER, 0.92), 0.95, 0.26)
        ladder(p, (xa + 6, yt + 0.1, -7.7), (xa + 12, yt + 0.1, -3.05), 1.15, shade(SILVER, 0.92), 0.95, 0.26)
        p.sheet(circle(0.95, 6, xa + 6, -7.7), DULL, t=0.14, mat=TIN, bevel=0.05).move(0, yt - 0.45, 0)
        rivet(p, xa + 6, -7.7, 0.3, yt - 0.45, COPPER)
    m = p.mark()                                                      # the far side of it, in the light of the clouds
    bar(p, (x0, 20.0, -7.7), (62.0, 20.0, -7.7), 0.8, 0.6, DULL)
    for f in {f for v in p.group(m).last for f in v.link_faces}:
        f[p.edge] = 1
    for i, (x, l, s) in enumerate(((58.0, 6.0, 1.2), (66.0, 9.5, 1.6), (71.0, 4.8, 1.0))):
        string(p, (x, 0.6, -7.0 if x < 60 else -3.0), (x, 0.6, -7.0 - l), 0.05)
        fstar(p, s, x, -7.0 - l - s, 0.5, (SILVER, "#8f7fd0", SILVER)[i], FOIL, 0.25)
    return p


def sm_ladder():
    """It leans against the sky. Origin at the foot."""
    p = Piece(407)
    a, b = Vector((0, 0, 0)), Vector((13.4, 8.0, 57.2))
    ladder(p, a, b, 2.4, WOODY, 2.0, 0.42)
    fstar(p, 1.7, b.x + 0.7, b.z + 2.6, b.y - 0.6, SILVER, FOIL, 0.25, a0=78)
    at = lambda t: a.lerp(b, t)
    q = at(0.62)
    m = p.mark()                                                      # one of the lodgers, with a bucket of silver polish
    matchman(p, 4.0, "#8f4fd0")
    p.group(m).turn(8, "Y").move(q.x - 0.1, q.y - 0.8, q.z)
    lathe(p, [(0.62, 0), (0.86, 1.35), (0.92, 1.4)], RED, TIN, 10, 180, 360).move(q.x + 1.9, q.y - 0.7, q.z + 0.5)
    p.wire([(q.x + 1.1, q.y - 0.8, q.z + 1.9), (q.x + 1.4, q.y - 0.8, q.z + 2.8), (q.x + 1.9, q.y - 0.8, q.z + 3.1), (q.x + 2.4, q.y - 0.8, q.z + 2.8), (q.x + 2.7, q.y - 0.8, q.z + 1.9)], 0.07, SILVER, k=4)
    return p


def sm_string():
    """Forty-eight metres of warm lamps on a wire."""
    p = Piece(405)
    pts = [(48.0 * i / 16, 0, -6.0 * math.sin(math.pi * i / 16)) for i in range(17)]
    p.wire(pts, 0.07, INK, PLASTIC, k=3)
    for x, _, z in pts[1:-1]:
        lathe(p, [(0.12, 0), (0.20, -0.35)], SOOT, PLASTIC, 5).move(x, 0, z)
        dot(p, x, z - 0.62, 0.34, GOLD, -0.05, 6, n=8)
    return p


# --- the lamplighter: sixty metres, two step-ladders, one good heart -------------------------------------------------------------
def stitched(p, pts, color, mat, y, scale=1.0):
    p.decal(pts, color, mat, scale, y)
    return p.stitch(inset(pts, 0.32), y - 0.03, CREAM, 0.8, 0.55, 0.16)


def sl_legs():
    """Street to hips, 27 m."""
    p = Piece(411)
    for s in (-1, 1):
        ladder(p, (s * 7.6, 2.6), (s * 3.2, 27.0), 3.2, SILVER, 1.7, 0.52, 0.0)
        ladder(p, (s * 8.6, 7.6, 2.2), (s * 3.2, 1.8, 26.5), 3.0, shade(DULL, 0.62), 2.4, 0.48)
        for z in (9.0,):                                              # the hinge strap of a step-ladder
            t = (z - 2.6) / 24.4
            bar(p, (s * (7.6 - 4.4 * t), 0.1, z), (s * (8.4 - 4.4 * t), 5.6, z + 0.6), 0.3, 0.3, DULL)
        # turned-up trousers
        m = p.mark()
        lathe(p, [(2.7, 0), (3.1, 0.3), (3.2, 1.5), (2.8, 1.7), (2.9, 5.0), (3.3, 9.6), (3.4, 12.4)], "#5a4aa8", KNIT, 18, 170, 370, cols=[CREAM, CREAM, CREAM, "#5a4aa8", "#5a4aa8", "#5a4aa8"], flute=0.02)
        p.group(m).turn(s * -10.2, "Y").move(s * 5.35, 1.4, 14.9)
        # boots
        m = p.mark()
        p.ball(3.9, SOOT, 16, 6, PLASTIC, squash=0.80, z1=0.5)
        p.size(1.0, 1.25, 1.0)
        p.group(m).move(s * 8.0, 0.4, 0.9)
        p.box(8.0, 9.6, 0.95, "#8a5a30", mat=WOOD).move(s * 8.0, 0.3, 0)
        for i in range(3):
            p.wire([(s * 8.0 - 1.5, -1.6 + i * 1.0, 3.2 + i * 0.42), (s * 8.0, -2.4 + i * 1.05, 3.05 + i * 0.5), (s * 8.0 + 1.5, -1.6 + i * 1.0, 3.2 + i * 0.42)], 0.20, RED, KNIT, k=5)
    p.box(11.0, 6.0, 3.4, "#5a4aa8", mat=KNIT, bottom=True, side="#43367e").move(0, 1.6, 24.8)
    stitched(p, shift(rect(3.4, 3.6, 0, -1.8), 5.5, 20.4, 1, 8), WHITE, TARTAN, -2.0)
    return p


def crimped(p, x, z, r, color, y=0.0):
    """A bottle cap for a button, seen from far away: twelve crimps will do."""
    p.sheet([(x + math.cos(math.tau * i / 24) * r * (0.88 if i % 2 else 1.0), z + math.sin(math.tau * i / 24) * r * (0.88 if i % 2 else 1.0)) for i in range(24)], color, t=r * 0.4, mat=PLASTIC, bevel=0.0).move(0, y - r * 0.4, 0)
    return p.sheet(circle(r * 0.66, 12, x, z), shade(color, 1.25), t=0.0, mat=PLASTIC).move(0, y - r * 0.4 - 0.03, 0)


def sl_body():
    """Coat of kitchen foil, three bottle caps, a scarf. Origin at the hips."""
    p = Piece(412)
    r = random.Random(3)
    m = p.mark()
    prof = [(8.2, -4.6), (8.0, -2.4), (6.6, 2.0), (5.7, 6.0), (6.0, 10.0), (7.0, 14.0), (6.6, 16.6), (4.6, 18.2), (2.6, 19.0)]
    lathe(p, prof, SILVER, FOIL, 26, 168, 372, flute=0.03, scale=0.55, cols=[SILVER, SILVER, "#b4bccb", SILVER, "#9fa8bb", SILVER, "#b4bccb", SILVER])
    p.size(1.12, 0.72, 1.0)
    for v in p.last:                                                  # crumple
        v.co += Vector((r.uniform(-1, 1), r.uniform(-0.6, 0.6), r.uniform(-1, 1))) * 0.20
    p.group(m).move(0, 1.0, 0)
    front = -4.3
    for s in (-1, 1):                                                 # lapels, pockets
        p.sheet([(s * 0.3, 7.6), (s * 3.9, 13.4), (s * 4.4, 17.6), (s * 2.0, 17.2)][::s], NIGHT, t=0.3, mat=DENIM, bevel=0.08).turn(-5, "X").move(0, front - 1.9, 0.0)
        p.sheet(rrect(3.6, 3.2, 0.4, s * 4.0, -1.2), "#98a1b5", t=0.25, mat=FOIL, bevel=0.08).move(0, front - 1.15, 0)
        p.sheet(rrect(3.9, 0.9, 0.3, s * 4.0, 1.4), NIGHT, t=0.25, mat=DENIM, bevel=0.06).move(0, front - 1.35, 0)
    for x, z, q in ((3.1, 2.6, 0.95), (4.7, 3.0, 1.15), (5.6, 2.4, 0.8)):
        fstar(p, q, x, z, front - 1.0, ("#c6cdda", "#8f7fd0", SILVER)[int(q * 10) % 3], FOIL, 0.24)
    for z in (-2.0, 2.0, 6.0):
        crimped(p, 0, z, 0.95, RED, front - 0.55 if z > 0 else front - 0.95)
    stitched(p, shift(rect(3.2, 3.0, 0, -1.5), -3.0, 6.0, 1, -9), WHITE, TARTAN, front - 0.62)
    # ladder on his back, for the high ones
    ladder(p, (-7.4, 5.0, 0), (-11.6, 5.0, 31.0), 2.2, WOODY, 1.7, 0.42)
    for s in (-1, 1):                                                 # shoulders: pie tins
        q = p.mark()
        lathe(p, [(3.4, 0), (3.2, 0.7), (2.0, 1.7), (0.01, 1.9)], SILVER, TIN, 22, flute=0.015)
        p.group(q).turn(90, "X").move(s * 8.2, -1.6, 14.8)
    # scarf
    p.wire([(math.cos(math.tau * i / 16) * 4.4, 1.0 + math.sin(math.tau * i / 16) * 3.8, 18.6 + 0.3 * math.sin(i * 2.1)) for i in range(16)], 1.25, WHITE, TARTAN, True, 8)
    fl = [(-3.0, 18.4), (-5.4, 16.8), (-8.0, 17.0), (-10.8, 15.6), (-13.0, 16.4)]
    for (xa, za), (xb, zb), k in zip(fl, fl[1:], range(4)):
        p.poly([(xa, front - 0.2 + 0.4 * (k % 2), za - 1.5), (xb, front - 0.2 + 0.4 * ((k + 1) % 2), zb - 1.6), (xb, front - 0.2 + 0.4 * ((k + 1) % 2), zb + 1.6), (xa, front - 0.2 + 0.4 * (k % 2), za + 1.5)], shade(WHITE, 1.0 if k % 2 else 0.86), TARTAN)
    # a bird box on the belt, let to somebody
    q = p.mark()
    hut(p, 2.6, 2.4, K, RED, GOLD, 2.0)
    p.group(q).move(-6.2, front - 1.2, -5.2)
    p.stick((-6.2, front - 1.0, -1.4), (-6.2, front - 0.8, 0.6), 0.10, CREAM, 4, PAPER)
    p.box(16.4, 8.4, 1.3, "#8a5a30", mat=DENIM, bottom=True).move(0, 1.0, -0.2)
    p.sheet(rrect(2.6, 2.2, 0.3, 0, -0.65), BRASS, t=0.4, mat=TIN, bevel=0.1, holes=[rrect(1.5, 1.1, 0.2, 0, -0.1)]).move(0, front + 0.6 - 0.3, 0)
    return p


def sl_head():
    """The street lamp itself. Origin where it sits on the collar."""
    p = Piece(413)
    p.stick((0, 0.8, -1.5), (0, 0.8, 2.6), 0.95, SOOT, 10, TIN)
    for z in (0.6, 1.7):
        lathe(p, [(1.0, 0), (1.45, 0.15), (1.45, 0.5), (1.0, 0.65)], BRASS, TIN, 14).move(0, 0.8, z)
    # lantern, six sides: we see three of them
    r0, r1, z0, z1, cy = 3.5, 5.3, 2.9, 10.4, 2.4
    P0 = [(math.cos(math.radians(a)) * r0, cy + math.sin(math.radians(a)) * r0, z0) for a in (180, 240, 300, 360)]
    P1 = [(math.cos(math.radians(a)) * r1, cy + math.sin(math.radians(a)) * r1, z1) for a in (180, 240, 300, 360)]
    for i in range(3):
        mid = math.radians(210 + 60 * i)
        o = (math.cos(mid), math.sin(mid), -0.2)
        face(p, [P0[i], P0[i + 1], P1[i + 1], P1[i]], o, "#ffa93a", PULSE, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for a, b in zip(P0, P1):
        bar(p, (a[0], a[1] - 0.1, a[2] - 0.2), (b[0], b[1] - 0.1, b[2] + 0.2), 0.62, 0.6, SOOT, PLASTIC)
    for Q, w in ((P0, 0.7), (P1, 0.8)):
        for a, b in zip(Q, Q[1:]):
            bar(p, (a[0], a[1] - 0.1, a[2]), (b[0], b[1] - 0.1, b[2]), w, 0.7, SOOT, PLASTIC)
    lathe(p, [(1.4, 2.3), (3.4, 2.8)], SOOT, PLASTIC, 12).move(0, cy, 0)
    # hat
    m = p.mark()
    lathe(p, [(6.4, 10.5), (6.7, 10.7), (6.5, 11.1), (3.6, 12.9), (1.5, 13.6), (1.3, 14.4), (1.7, 14.7), (1.2, 15.2), (0.01, 15.5)], NIGHT, TIN, 12, cols=[SILVER, SILVER, NIGHT, NIGHT, NIGHT, BRASS, BRASS, BRASS])
    p.group(m).move(0, cy, 0)
    p.neon([(math.cos(math.radians(a)) * 6.6, cy + math.sin(math.radians(a)) * 6.6, 10.45) for a in range(180, 361, 15)], GOLD, r=0.14, glow=8)
    yf = cy - r1 * 0.80
    p.eye(-1.35, 7.4, 1.12, yf + 0.10, iris="#2c7be0")
    p.eye(1.40, 7.5, 1.28, yf + 0.10, iris="#2c7be0")
    for s, a in ((-1, -15), (1, 11)):                                 # eyebrows: lolly sticks, a little worried
        q = p.mark()
        p.sheet(rrect(2.4, 0.5, 0.24, 0, -0.25), WOODY, t=0.24, mat=WOOD, bevel=0.06)
        p.group(q).turn(a, "Y").move(s * 1.45, yf - 0.75, 9.45)
    p.ball(0.78, "#ffd98a", 12, 8, NEON).move(0.05, yf - 0.15, 5.35)     # a bulb for a nose
    p.halo(0.05, 5.35, 3.6, GOLD, yf - 1.1, 16, 0.8)
    p.wire([(-1.0, yf + 0.25, 4.35), (-0.4, yf + 0.22, 4.0), (0.4, yf + 0.22, 3.98), (1.1, yf + 0.25, 4.4)], 0.13, SOOT, PLASTIC, k=5)
    p.halo(0, 6.8, 15.0, GOLD, yf - 1.6, 22, 0.42)
    return p


def sl_arm():
    """Upper arm, 16 m, pointing right."""
    p = Piece(414)
    m = p.mark()
    lathe(p, [(2.5, -0.6), (2.6, 1.0), (2.2, 5.0), (2.4, 8.6), (2.0, 11.4), (2.2, 12.0)], SILVER, FOIL, 18, flute=0.03, scale=0.55, cols=[SILVER, "#9fa8bb", SILVER, "#b4bccb", NIGHT])
    r = random.Random(5)
    for v in p.last:
        v.co += Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 0.14
    p.group(m).turn(90, "Y")
    ladder(p, (10.0, 0, 0), (16.0, 0, 0), 2.0, SILVER, 1.4, 0.42)
    p.sheet(circle(1.9, 18, 16.0, 0), DULL, t=0.6, mat=TIN, bevel=0.16).move(0, -0.9, 0)
    p.bolt(16.0, 0, 0.7, -0.9, BRASS)
    stitched(p, shift(rect(2.6, 2.4, 0, -1.2), 5.2, 0.2, 1, 6), "#4a68b8", DENIM, -2.6)
    return p


def sl_fore():
    """Forearm and mitten, 16 m to the palm, pointing right."""
    p = Piece(415)
    ladder(p, (-0.6, 0, 0), (12.0, 0, 0), 1.9, SILVER, 1.5, 0.42)
    m = p.mark()
    lathe(p, [(1.5, 10.6), (2.0, 10.8), (2.1, 12.6), (1.6, 12.9), (1.9, 14.0), (2.3, 15.6), (2.2, 17.4), (1.4, 18.8), (0.01, 19.3)], RED, KNIT, 14, cols=[CREAM, CREAM, CREAM, RED, RED, RED, RED, RED], scale=0.8)
    p.size(1.0, 0.72, 1.0)
    p.group(m).turn(90, "Y")
    m = p.mark()
    p.ball(1.0, RED, 10, 7, KNIT, squash=1.9)
    p.group(m).turn(38, "Y").move(15.4, -0.5, 2.4)
    return p


def sl_cloth():
    """The polishing cloth. Held at the top, in the middle."""
    p = Piece(416)
    nx, nz, w, h = 12, 7, 13.0, 10.0
    V = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx * 2 - 1, j / nz
            sag = 2.6 * abs(u) ** 1.4 * (1 - 0.35 * v)
            x = u * w / 2 * (0.62 + 0.38 * v ** 0.7)
            y = math.sin(u * 8.5 + v * 1.5) * (0.30 + 0.8 * v) - 0.6 * v
            row.append((p.bm.verts.new((x, y, 0.6 - v * h - sag * (1 - v) - 0.5 * math.sin(u * 7) * v)), (u * w / 2 / 6.0, v * h / 6.0)))
        V.append(row)
    for j in range(nz):
        for i in range(nx):
            q = (V[j + 1][i], V[j + 1][i + 1], V[j][i + 1], V[j][i])
            f = p._face([a for a, _ in q], WHITE, TARTAN, [b for _, b in q])
            f.smooth = True
    p.last = list(p.bm.verts)
    return p


def sl_match():
    """A very long match. Origin where it is held."""
    p = Piece(417)
    p.box(0.75, 0.75, 27.0, "#e6c48a", mat=WOOD, bottom=True).move(0, 0, -8.0)
    p.box(0.80, 0.80, 2.6, "#3a2a24", mat=WOOD).move(0, 0, 16.6)
    p.ball(0.95, "#7a1f1a", 10, 7, PLASTIC, squash=1.5).move(0, 0, 19.6)
    return p


# --- on the way ---------------------------------------------------------------------------------------------------------------
def matchman(p, h=2.3, scarf=RED, seed=0):
    """A citizen: a match with a scarf on."""
    m = p.mark()
    p.box(h * 0.13, h * 0.13, h * 0.86, "#e6c48a", mat=WOOD).move(0, 0, 0)
    p.ball(h * 0.115, "#c03028", 8, 6, PLASTIC, squash=1.35).move(0, 0, h * 0.94)
    p.box(h * 0.19, h * 0.19, h * 0.09, scarf, mat=KNIT, bottom=True).move(0, 0, h * 0.68)
    p.sheet(rect(h * 0.08, h * 0.24, h * 0.05, h * 0.46), scarf, t=0.0, mat=KNIT).move(0, -h * 0.10, 0)
    return p.group(m)


def sv_pylon():
    """Cable car, stop number whatever: ladders, a wheel, a queue."""
    p = Piece(421)
    H = 40.0
    p.slab(17, 8, 1.2, K, layers=1).move(0, -1.0, 0)
    for s in (-1, 1):
        ladder(p, (s * 6.0, 1.0, 1.2), (s * 0.9, 1.6, H), 2.0, SILVER, 1.7, 0.36)
        bar(p, (s * 5.4, 6.0, 1.2), (s * 0.8, 3.0, H), 0.6, 0.5, shade(DULL, 0.6))
    for z in (9.0, 18.0, 27.0):
        w = 6.0 - 5.1 * z / H
        bar(p, (-w, 0.8, z), (w, 0.8, z), 0.5, 0.4, SILVER)
        w1 = 6.0 - 5.1 * (z + 9) / H
        bar(p, (-w, 0.9, z), (w1, 1.3, z + 9), 0.3, 0.25, DULL)
        bar(p, (w, 0.9, z), (-w1, 1.3, z + 9), 0.3, 0.25, DULL)
    p.box(7.4, 1.6, 0.9, SILVER, mat=TIN, bottom=True).move(0, 1.4, H)
    for x in (-3.2, 3.2):
        p.sheet(circle(1.35, 18, x, H + 1.2), RED, t=0.7, mat=PLASTIC, bevel=0.18).move(0, 0.2, 0)
        p.bolt(x, H + 1.2, 0.36, 0.2, BRASS)
    p.bulb(0, H + 2.4, 0.42, REDN, 1.0, 7)
    # ticket office and the queue
    p.box(5.0, 4.4, 4.6, NIGHT, mat=PCB, side=shade(NIGHT, 0.7)).move(-0.4, 2.6, 1.2)
    pane(p, -0.4, 2.9, 2.6, 1.7, GOLD, CARDW, 0.38)
    p.box(5.6, 5.2, 0.35, SILVER, mat=FOIL, bottom=True).move(-0.4, 2.6, 5.8)
    p.sheet(rrect(9.6, 2.2, 0.3, -0.4, 6.4), SOOT, t=0.4, mat=PLASTIC, bevel=0.10).move(0, 0.2, 0)
    p.text("TO THE MOON", 1.75, GOLD, 0.0, "BarlowCondensed-Bold", -0.4, 0.14, 6.9, res=1, mat=NEON)
    for i, (x, h, c) in enumerate(((3.6, 2.5, "#4a68b8"), (4.9, 2.1, RED), (6.0, 2.7, "#8f4fd0"), (7.3, 1.6, "#4fa08c"))):
        m = p.mark()
        matchman(p, h, c)
        p.group(m).turn((-3, 4, -2, 5)[i], "Y").move(x, -0.2 + 0.2 * (i % 2), 1.2)
    return p


def sv_cabin():
    """Matchbox cabin, passengers standing. Origin on the cable."""
    p = Piece(422)
    z0, w, h, d = -8.6, 9.2, 4.6, 4.2
    p.box(w, d, h, K, side=shade(K, 0.6), bottom=True).move(0, d / 2, z0)
    p.sheet(rect(w, h, 0, z0), "#c9a263", t=0.2, bevel=0.05, side_mat=PAPER, holes=[rrect(2.0, 2.0, 0.3, x, z0 + 1.7) for x in (-3.3, 3.3)]).move(0, -0.2, 0)
    p.printed("matchbox", 0, z0 + 2.4, 3.1, -0.24, 0, "#c9a263")
    for x in (-3.3, 3.3):
        p.panel(2.2, 2.2, PULSE, "#d98a1e", x, -0.02, z0 + 1.6, "unit")
        p.sheet(rrect(2.5, 2.5, 0.4, x, z0 + 1.45), CARDW, t=0.12, mat=PAPER, holes=[rrect(1.95, 1.95, 0.3, x, z0 + 1.72)], bevel=0.03).move(0, -0.32, 0)
    for x, q, c in ((-3.8, 2.6, RED), (-2.9, 2.2, "#4a68b8"), (3.1, 2.5, "#8f4fd0")):
        m = p.mark()
        matchman(p, q, c)
        p.group(m).move(x, -0.12, z0 + 0.9)
    p.box(2.4, d - 0.5, 3.4, CARDW, mat=PAPER, side="#8f94a6", bottom=True).move(w / 2 + 1.0, d / 2, z0 + 0.4)   # the drawer, a little open
    for i, (y, q) in enumerate(((0.7, 1.0), (1.5, 1.5), (2.6, 1.2))):
        m = p.mark()
        matchman(p, 2.6, ("#4fa08c", RED, "#4a68b8")[i])
        p.group(m).move(w / 2 + 0.6 + i * 0.6, y, z0 + 2.2 + q * 0.5)
    for s in (-1, 1):
        p.stick((s * 3.6, 1.6, z0 + h), (s * 0.7, 1.2, -0.9), 0.14, SILVER, 5, TIN)
    p.box(2.6, 1.0, 0.9, SILVER, mat=TIN, bottom=True).move(0, 1.0, -1.1)
    for x in (-0.9, 0.9):
        p.sheet(circle(0.62, 12, x, 0.42), RED, t=0.4, mat=PLASTIC, bevel=0.10).move(0, 0.2, 0)
    p.neon([(-w / 2 + 0.2, z0 - 0.15), (w / 2 - 0.2, z0 - 0.15)], UV, r=0.11, y=-0.2, glow=8)
    dot(p, -w / 2 + 0.3, z0 + h + 0.2, 0.2, REDN, 0.2, 6)
    return p


def sv_cable():
    """Ten metres of wire."""
    p = Piece(423)
    p.stick((0, 0, 0), (10, 0, 0), 0.13, DULL, 5, TIN)
    return own_light(p)


def sp_puppet():
    """The astronaut. Never been up; somebody up there holds the strings. Origin in the chest."""
    p = Piece(431)
    W = "#c4c8d4"
    m = p.mark()
    p.ball(2.6, W, 16, 9, KNIT, squash=1.22, scale=0.8)
    p.size(1.0, 0.74, 1.0)
    p.group(m)
    p.box(4.6, 2.0, 5.0, "#8d96aa", mat=TIN, bottom=True).move(0, 1.9, -1.9)
    p.sheet(rrect(2.7, 2.0, 0.3, 0, -1.2), "#8d96aa", t=0.7, mat=TIN, bevel=0.14).move(0, -2.45, 0)
    p.printed("gauge", -0.62, -0.1, 1.0, -2.49, 0, SILVER)
    for i in range(3):
        dot(p, 0.35 + i * 0.42, 0.25, 0.13, (REDN, GOLD, ICEW)[i], -2.45, 3.5)
        p.box(0.28, 0.2, 0.34, SOOT, mat=PLASTIC, bottom=True).move(0.35 + i * 0.42, -2.52, -0.75)
    p.printed("patch", 1.45, 1.45, 1.05, -1.72, -8, W)
    p.wire([(-0.9, -2.3, -1.0), (-1.9, -2.5, -1.9), (-2.7, -1.2, -1.4), (-2.6, 0.6, -0.4)], 0.20, "#d9a23a", PLASTIC, k=6)
    lathe(p, [(1.75, 2.35), (2.0, 2.5), (2.0, 2.95), (1.75, 3.1)], "#8d96aa", TIN, 18)
    # helmet
    p.ball(2.35, W, 18, 11, PLASTIC).move(0, 0.1, 4.9)
    m = p.mark()
    p.ball(2.42, "#4a2fae", 18, 8, GLASS, z1=0.5)
    p.size(0.80, 0.62, 1.0)
    p.group(m).turn(90, "X").move(0, -0.35, 4.95)
    p.wire([(math.cos(math.tau * i / 20) * 1.96, -0.42, 4.95 + math.sin(math.tau * i / 20) * 1.52) for i in range(20)], 0.17, SILVER, TIN, True, 5)
    p.band(arc(1.35, 112, 158, 6, 0.1, 4.85), 0.24, "#cdd8ff", y=-2.12, closed=False)
    fstar(p, 0.34, 0.75, 4.35, -2.35, "#e8d9a8", FOIL, 0.2)
    for s in (-1, 1):
        p.sheet(circle(0.75, 12, 0, 0), RED, t=0.4, mat=PLASTIC, bevel=0.10).turn(90 * s, "Z").move(s * 2.35, 0.1, 4.9)
    return p


def sp_limb():
    """One arm or leg, hanging down from its joint."""
    p = Piece(432)
    W = "#c4c8d4"
    m = p.mark()
    lathe(p, [(0.62, -5.0), (0.98, -4.7), (0.95, -3.6), (0.85, -3.4), (1.0, -3.2), (0.82, -2.7), (0.92, -2.2), (0.95, -0.9), (0.7, 0.1), (0.01, 0.35)], W, KNIT, 12, cols=[RED, RED, RED, SILVER, W, W, W, W, W], scale=0.8)
    p.group(m)
    p.ball(0.92, RED, 10, 6, PLASTIC, squash=0.8).move(0.10, -0.25, -5.2)
    return own_light(p)


def sp_cross():
    """The wooden cross somebody holds. Nobody has seen who."""
    p = Piece(433)
    lolly(p, (-6.0, 0), (6.0, 0), 1.2, y=0.0, t=0.5)
    m = p.mark()
    p.box(1.1, 8.0, 0.5, "#cf9c58", mat=WOOD, bottom=True).move(0, 0.4, 0.62)
    p.group(m)
    p.wire([(math.cos(math.tau * i / 10) * 0.6, 0.2, 1.7 + math.sin(math.tau * i / 10) * 0.6) for i in range(10)], 0.14, SILVER, TIN, True, 5)
    return p


def sq_airship():
    """Chocolate wrappers over a frame of wire. Forty-six metres, one gondola, no hurry."""
    p = Piece(441)
    r = random.Random(9)
    prof = [(0.4, -23.0), (2.6, -21.6), (5.0, -17.8), (6.9, -12.0), (7.9, -4.0), (8.0, 4.0), (7.2, 11.0), (5.6, 16.6), (3.4, 20.6), (1.2, 22.6)]
    n = 16
    m = p.mark()
    for i in range(n // 2, n):                                        # the half that shows
        a0, a1 = 360 * i / n, 360 * (i + 1) / n
        c = (SILVER, "#7a64c4", "#c0c7d4", "#5563b8")[(i * 3) % 4]
        lathe(p, prof, c, FOIL, 1, a0, a1, scale=0.7, cols=[RED, RED] + [shade(c, r.uniform(0.86, 1.12)) for _ in range(7)])
    for i in range(8, 17, 2):
        a = math.radians(360 * i / n)
        p.wire([(math.cos(a) * q * 1.008, math.sin(a) * q * 1.008, z) for q, z in prof], 0.09, DULL, TIN, k=4)
    p.group(m).turn(90, "Y")
    for a, k in ((0, 1), (0, -1), (62, 1), (-62, -1)):                # fins of board
        m = p.mark()
        p.sheet([(-22.5, 1.5 * k), (-13.0, 6.2 * k), (-15.0, 11.0 * k), (-22.0, 11.6 * k)][::-k], K, t=0.35, bevel=0.08)
        p.band([(-21.2, 9.6 * k), (-15.2, 9.2 * k)], 0.9, RED, y=-0.03, closed=False)
        p.group(m).turn(a, "X")
    # gondola
    p.sheet(rrect(13.0, 3.6, 1.0, 1.0, -12.6), "#98a2b6", t=3.6, mat=TIN, bevel=0.16, side_mat=TIN).move(0, -1.8, 0)
    glazing_row(p, -4.0, -1.55, 1.9, -11.4, 1.5, 5, GOLD)
    for x in (-3.6, 5.6):
        p.stick((x, -1.2, -9.0), (x * 1.2, -1.5, -7.4), 0.14, SILVER, 5, TIN)
        p.stick((x, 1.2, -9.0), (x * 1.2, 1.5, -7.4), 0.14, DULL, 5, TIN)
    for x, y in ((-7.4, -3.0), (9.4, -3.0)):
        q = p.mark()
        lathe(p, [(0.4, -1.4), (0.9, -1.1), (1.0, 0.9), (0.5, 1.3)], RED, TIN, 12)
        p.group(q).turn(90, "Y").move(x, y, -9.6)
        p.stick((x, y, -9.0), (x * 0.92, -2.4, -7.2), 0.16, DULL, 5, TIN)
    string_lights(p, (-14.0, -3.4, -6.0), (15.0, -3.4, -5.4), 1.8, (GOLD, ICEW, UV), 5, 0.28, glow=5)
    p.sheet(rrect(19.4, 4.6, 0.4, 0.4, -2.3), "#1c2350", t=0.2, mat=PAPER, bevel=0.06).move(0, -8.35, 0)
    p.text("PULL FOR MOON", 3.0, CREAM, 0.0, "Shrikhand-Regular", 0.4, -8.42, -1.2, res=1)
    p.bulb(22.9, 0, 0.35, REDN, 0, 7)
    return p


def sr_mount():
    """Under the big ear: a paint tin, a ladder, a kettle."""
    p = Piece(451)
    p.slab(11, 8, 1.0, K, layers=1, joints=False).move(0, -1.0, 0)
    m = p.mark()
    lathe(p, [(3.6, 0), (3.8, 0.2), (3.8, 6.4), (4.0, 6.6), (4.0, 7.0), (3.5, 7.1), (3.3, 7.6)], "#5563b8", TIN, 20, 178, 362, cols=[SILVER, "#5563b8", SILVER, SILVER, SILVER, DULL])
    glazing(p, 3.86, 3.6, 1.8, 4, 236, 304, GOLD, post=SILVER)
    p.group(m).move(0, 3.4, 1.0)
    lid(p, 3.3, 8.6, DULL, n=20, y=3.4)
    p.neon([(math.cos(t) * 4.1, 3.4 + math.sin(t) * 4.1, 7.75) for t in [math.radians(186 + 168 * k / 16) for k in range(17)]], UV, r=0.11, glow=7)
    for s in (-1, 1):
        bar(p, (s * 1.7, 3.4, 8.5), (s * 1.7, 3.4, 14.0), 0.9, 1.1, SILVER, ends=True)
    ladder(p, (4.6, -0.2, 1.0), (3.6, 0.3, 8.6), 0.9, SILVER, 0.8, 0.14)
    return p


def sr_dish():
    """Ten metres of tray foil, listening. Origin at the hinge, looks along -Y and a little up."""
    p = Piece(452)
    dish(p, 9.6, 3.0, "#dde3ee", 12, seed=8, foil=0.4)
    p.last = list(p.bm.verts)
    p.move(0, 0, 0.9)
    for i in range(3):
        a = math.tau * (i / 3 + 0.08)
        p.stick((math.cos(a) * 7.2, math.sin(a) * 7.2, 2.7), (0, 0, 8.4), 0.14, DULL, 5, TIN)
    lathe(p, [(0.6, 7.6), (1.0, 8.0), (1.0, 9.0), (0.5, 9.4), (0.01, 9.45)], RED, PLASTIC, 12)
    p.neon([(math.cos(math.tau * i / 30) * 9.65, math.sin(math.tau * i / 30) * 9.65, 4.15) for i in range(30)], ICEW, r=0.12, closed=True, glow=0)
    p.last = list(p.bm.verts)
    p.turn(90, "X")
    p.halo(0, 0, 3.0, UV, -8.2, 14, 0.9)
    return own_light(p)


def sf_factory():
    """Fresh stars daily: kitchen foil goes in on the left, stars go up on the right."""
    p = Piece(461)
    p.slab(40, 13, 1.4, K, layers=1).move(0, -1.5, 0)
    # the roll of foil
    m = p.mark()
    lathe(p, [(3.7, 0), (3.7, 8.4)], SILVER, FOIL, 24)
    p.group(m).turn(-90, "X").move(-14.6, 1.0, 8.4)
    p.sheet(circle(3.7, 26, -14.6, 8.4), "#c3cad6", t=0, mat=FOIL).move(0, 0.98, 0)
    q = [(-14.6 + math.cos(a) * (1.1 + 2.5 * a / 25), 8.4 + math.sin(a) * (1.1 + 2.5 * a / 25)) for a in [25.0 * i / 46 for i in range(47)]]
    p.band(q, 0.10, "#6d7590", y=0.94, closed=False, mat=TIN)
    p.sheet(circle(1.15, 16, -14.6, 8.4), K, t=0.6, holes=[circle(0.8, 14, -14.6, 8.4)], bevel=0.1).move(0, 0.4, 0)
    for s in (-1, 1):
        bar(p, (-14.6 + s * 2.6, 0.4, 1.4), (-14.6, 0.4, 8.6), 0.7, 0.6, WOODY, WOOD)
    p.poly([(-14.6, 1.2, 12.1), (-8.2, 1.2, 10.7), (-8.2, 8.6, 10.7), (-14.6, 8.6, 12.1)], "#c3cad6", FOIL)
    # the works
    boards(p, 21, 15.5, NIGHT, 3, x=2.2, z=1.4, y=1.6, mat=PCB, patches=0, back=8.4)
    p.sheet(rect(10.0, 7.6, 0.0, 2.8), SOOT, t=0.7, mat=PLASTIC, holes=[rect(8.6, 6.2, 0.0, 3.5)], bevel=0.18).move(0, 1.0, 0)
    p.panel(8.8, 6.4, PULSE, "#d98a1e", 0.0, 1.54, 3.4, "unit")
    p.box(9.0, 2.2, 0.7, SILVER, mat=TIN, bottom=True).move(0, 0.4, 2.8)
    fstar(p, 1.5, 0.0, 4.6, 0.3, SILVER, FOIL, 0.16)
    p.printed("checklist", 7.9, 6.2, 3.6, 1.55, 4, NIGHT)
    p.sheet(rrect(18.6, 3.2, 0.4, 2.2, 12.4), SOOT, t=0.4, mat=PLASTIC, bevel=0.10).move(0, 1.0, 0)
    p.text("FRESH STARS", 6.2, ICEW, 0.0, "Bungee-Regular", 2.2, 0.94, 13.05, res=1, mat=NEON)
    shelf(p, 21, 9.0, 18.0, x=2.2, y=1.6)
    for x, h, c in ((-4.6, 7.0, RED), (-1.4, 5.0, "#c9a263")):         # chimneys: tins
        lathe(p, [(1.25, 0), (1.3, 0.15), (1.3, h), (1.45, h + 0.15), (1.45, h + 0.6), (1.2, h + 0.65)], c, TIN, 14, 180, 360, cols=[SILVER, c, SILVER, SILVER, SILVER]).move(x, 6.0, 18.0)
        lid(p, 1.2, 18.6 + h, "#ff9a3a", NEON, 12, x, 6.0)
        p.halo(x, 19.0 + h, 2.6, GOLD, 4.4, 12, 0.6)
    ladder(p, (11.9, 0.6, 1.4), (11.4, 1.0, 17.6), 1.1, SILVER, 0.95, 0.18)
    # the line that takes them up
    for y in (0.6, 2.6):
        bar(p, (15.2, y, 1.4), (17.4, y, 26.0), 0.5, 0.5, SILVER)
    p.sheet(circle(1.3, 18, 17.4, 26.2), RED, t=0.6, mat=PLASTIC, bevel=0.16).move(0, 0.2, 0)
    p.bolt(17.4, 26.2, 0.36, 0.2, BRASS)
    p.sheet([(12.7, 3.0), (17.6, 3.0), (17.6, 5.4), (12.7, 7.4)], WOODY, t=2.6, mat=WOOD, bevel=0.12).move(0, 0.4, 0)
    for x, z, s in ((13.6, 6.9, 0.8), (14.9, 6.3, 1.0), (16.4, 5.8, 0.85)):
        fstar(p, s, x, z, 0.8, SILVER, FOIL, 0.25)
    p.neon([(-7.9, 1.8), (12.4, 1.8)], UV, r=0.13, y=1.2, glow=7)
    return p


def sf_press():
    """The cutter. Goes up, thinks, comes down."""
    p = Piece(462)
    p.box(1.2, 1.2, 3.4, SILVER, mat=TIN).move(0, 0.4, 1.6)
    p.box(7.6, 2.4, 1.7, RED, mat=PLASTIC, bottom=True).move(0, 0.2, 0)
    p.sheet(rect(7.6, 0.45, 0, 0.6), "#d9a23a", t=0.0, mat=STRIPE).move(0, -1.04, 0)
    fstar(p, 1.6, 0, -0.5, -0.4, "#d9dfee", TIN, 0.2)
    return p


def sf_star():
    """A star, both sides, for hanging up and flying about."""
    p = Piece(463)
    fstar(p, 1.5, 0, 0, 0, "#c6cdda", FOIL, 0.26, both=True)
    return own_light(p)


NEON_POWER = 20.0
PROPS = [
    ("sz_planet", sz_planet, 1.0), ("sz_planet_b", sz_planet_b, 1.0), ("sz_planet_c", sz_planet_c, 1.0), ("sz_ring", sz_ring, 0.6), ("sz_chain", sz_chain, 0.5),
    ("sz_rose", sz_rose, 1.6), ("sz_petal", sz_petal, 1.0), ("sz_jar", sz_jar, 1.0), ("sz_gardener", sz_gardener, 2.2),
    ("sz_pad", sz_pad, 0.6), ("sz_rocket", sz_rocket, 0.9), ("sz_lamp", sz_lamp, 1.0), ("sz_flame", sz_flame, 1.0),
    ("sz_dome", sz_dome, 0.8), ("sz_thread", sz_thread, 1.0), ("sa_fan", sa_fan, 0.7), ("sa_blades", sa_blades, 1.0), ("sa_ribbon", sa_ribbon, 1.0),
    ("sm_tower", sm_tower, 0.42), ("sm_drum", sm_drum, 1.0), ("sm_pinion", sm_pinion, 1.0), ("sm_hook", sm_hook, 0.5), ("sm_stage", sm_stage, 0.75), ("sm_ladder", sm_ladder, 0.5), ("sm_string", sm_string, 0.5),
    ("sl_legs", sl_legs, 0.6), ("sl_body", sl_body, 0.6), ("sl_head", sl_head, 0.8), ("sl_arm", sl_arm, 0.6), ("sl_fore", sl_fore, 0.6), ("sl_cloth", sl_cloth, 0.6), ("sl_match", sl_match, 0.5),
    ("sv_pylon", sv_pylon, 0.7), ("sv_cabin", sv_cabin, 1.0), ("sv_cable", sv_cable, 1.0), ("sp_puppet", sp_puppet, 0.9), ("sp_limb", sp_limb, 1.0), ("sp_cross", sp_cross, 0.5),
    ("sq_airship", sq_airship, 0.55), ("sr_mount", sr_mount, 0.8), ("sr_dish", sr_dish, 1.0), ("sf_factory", sf_factory, 0.8), ("sf_press", sf_press, 0.8), ("sf_star", sf_star, 1.0),
]
TWO_SIDED = ("sz_petal", "sa_ribbon", "sr_dish", "sf_star")
AIRBORNE = tuple(n for n, _, _ in PROPS if n not in ("sz_pad", "sz_dome", "sl_legs", "sv_pylon", "sr_mount", "sf_factory"))
