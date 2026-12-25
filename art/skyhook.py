"""World 6, Skyhook: the top of the city, above the clouds, where they winch the Moon up every evening.

Tin foil, pie tins, circuit boards, ladders, cans, light bulbs, and a great many stars on strings."""
from parts import *

SILVER, DULL, CARDW = "#a9b2c4", "#6d7590", "#bcc1ce"
GREEN, NIGHT, SOOT = "#23805a", "#2b3f92", "#2a2636"
GOLD, UV, ICEW = "#ffb52e", "#7d2bff", "#cfefff"
RED, WOODY = "#d63a2f", "#e2b26e"
COTTON = "#a7a3c4"
WICK = 0.31                                                           # all the light in one cloud flickers together
METRES[FOIL] = 12.0                                                   # our foil was crumpled by big hands
K = KRAFT


# --- tools of this district ------------------------------------------------------------------------------------------
def lathe(p, prof, color, mat=TIN, n=28, a0=0.0, a1=360.0, flute=0.0, flip=False, cols=None, scale=1.0, soft=True):
    """Turned on a wheel. prof = [(radius, height)] from the bottom up and over; 270 degrees looks at the audience."""
    before = p._begin()
    full = a1 - a0 > 359.9
    m = n if full else n + 1
    k = scale / METRES.get(mat, 6.0)
    rings = []
    for r, z in prof:
        ring = []
        for i in range(m):
            a = math.radians(a0 + (a1 - a0) * i / n)
            q = max(r, 0.004) * (1.0 + (flute if i % 2 else -flute))
            ring.append(p.bm.verts.new((math.cos(a) * q, math.sin(a) * q, z)))
        rings.append(ring)
    arc_ = math.radians(a1 - a0) * max(q[0] for q in prof)
    run = 0.0
    for j in range(len(prof) - 1):
        l = math.hypot(prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1])
        for i in range(n):
            i2 = (i + 1) % m
            vs = [rings[j][i], rings[j][i2], rings[j + 1][i2], rings[j + 1][i]]
            u0, u1 = arc_ * i / n * k, arc_ * (i + 1) / n * k
            uv = [(u0, run * k), (u1, run * k), (u1, (run + l) * k), (u0, (run + l) * k)]
            if flip:
                vs.reverse()
                uv.reverse()
            f = p._face(vs, cols[j] if cols else color, mat, uv)
            f.smooth = soft and not flute
        run += l
    return p._end(before)


def lid(p, r, z, color, mat=TIN, n=24, x=0.0, y=0.0, scale=1.0):
    """A round top."""
    before = p._begin()
    f = p.bm.faces.new([p.bm.verts.new((x + math.cos(math.tau * i / n) * r, y + math.sin(math.tau * i / n) * r, z)) for i in range(n)])
    p._paint((f,), color, mat, scale)
    return p._end(before)


def face(p, pts, out, color, mat, uv=None, scale=1.0, edge=False):
    """One polygon through 3D points, turned so that it looks towards `out`."""
    q = [Vector(a) for a in pts]
    n = Vector((0, 0, 0))
    for i in range(len(q)):
        n += q[i].cross(q[(i + 1) % len(q)])
    if n.dot(Vector(out)) < 0:
        q.reverse()
        uv = uv[::-1] if uv else None
    vs = [p.bm.verts.new(a) for a in q]
    if uv:
        return p._face(vs, color, mat, uv, edge=edge)
    f = p.bm.faces.new(vs)
    p._paint((f,), color, mat, scale, edge=edge)
    return f


def v3(a, y=0.0):
    return Vector(a) if len(a) == 3 else Vector((a[0], y, a[1]))


def bar(p, a, b, w=0.4, d=0.4, color=SILVER, mat=TIN, y=0.0, scale=1.0, ends=False):
    """A flat bar from a to b: w across in the picture, d deep. Aluminium, unless told otherwise."""
    before = p._begin()
    a, b = v3(a, y), v3(b, y)
    t = b - a
    L = t.length
    t.normalize()
    s = Vector((t.z, 0, -t.x))
    s = s.normalized() if s.length > 0.05 else Vector((1, 0, 0))
    n = t.cross(s).normalized()
    if n.y > 0:
        n = -n
    s, n = s * w / 2, n * d / 2
    k = scale / METRES.get(mat, 6.0)
    o = p.rng.random()
    for u, v, ww, c in ((n, s, w, 1.0), (s, n, d, 0.9), (-s, n, d, 0.9), (-n, s, w, 0.7)):
        uv = [(o, o), (o, o + ww * k), (o + L * k, o + ww * k), (o + L * k, o)]
        face(p, [a + u - v, a + u + v, b + u + v, b + u - v], u, shade(color, c), mat, uv)
    if ends:
        for q, dd in ((a, -t), (b, t)):
            face(p, [q + s + n, q + s - n, q - s - n, q - s + n], dd, color, mat)
    return p._end(before)


def ladder(p, a, b, w=1.7, color=SILVER, rung=1.05, r=0.32, y=0.0, feet=None):
    """An aluminium ladder from a to b, seen from the front."""
    before = p._begin()
    a, b = v3(a, y), v3(b, y)
    t = (b - a).normalized()
    s = Vector((t.z, 0, -t.x)).normalized()
    L = (b - a).length
    n = max(2, round(L / rung))
    for i in range(n):
        c = a + t * L * (i + 0.5) / n
        bar(p, c - s * w / 2, c + s * w / 2, r * 0.66, r * 0.7, shade(color, 1.12))
    for k in (-1, 1):
        bar(p, a + s * k * w / 2, b + s * k * w / 2, r, r * 1.35, color, ends=True)
        if feet:
            bar(p, a + s * k * w / 2 - t * 0.05, a + s * k * w / 2 + t * r * 1.7, r * 1.35, r * 1.8, feet, PLASTIC, ends=True)
    return p._end(before)


def rivet(p, x, z, r=0.16, y=0.0, color=SILVER):
    p.ball(r, color, n=6, rings=2, mat=TIN, z1=0.5).turn(90, "X")
    return p.move(x, y, z)


def dot(p, x, z, r, color, y=0.0, glow=4.5, phase=None, n=8):
    """A small round bulb facing us. phase 0..1 lets it run along a row."""
    m = p.mark()
    p.ball(r, color, n=n, rings=2, mat=NEON, z1=0.5).turn(90, "X").move(x, y, z)
    ph = p.rng.random() if phase is None else 2.0 + phase % 1.0
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (ph, 0.5)
    if glow:
        p.halo(x, z, r * glow, color, y - r, n=8, phase=ph)
    return p.group(m)


def fstar(p, r, x=0.0, z=0.0, y=0.0, color=SILVER, mat=FOIL, deep=0.24, n=5, a0=90.0, inner=0.44, both=False):
    """A star folded from foil: ten facets around a raised middle."""
    before = p._begin()
    pts = star(r, r * inner, n, 0, 0, math.radians(a0))
    for s in ((-1, 1) if both else (-1,)):
        c = p.bm.verts.new((x, y + s * r * deep, z))
        rim = [p.bm.verts.new((x + q[0], y, z + q[1])) for q in pts]
        fs = []
        for i in range(len(rim)):
            t = (c, rim[i], rim[(i + 1) % len(rim)])
            fs.append(p.bm.faces.new(t if s < 0 else t[::-1]))
        p._paint(fs, color, mat, 0.8, "xz")
    return p._end(before)


def string(p, a, b, r=0.05, color=CREAM):
    """A taut thread."""
    return p.stick(a, b, r, color, 4, PAPER)


def torn(p, x0, x1, z, h, y, color=SILVER, step=1.2, mat=FOIL):
    """Foil folded over an edge, torn off by hand: hangs h down from z."""
    n = max(3, round((x1 - x0) / step))
    low = [(x0 + (x1 - x0) * (i + (p.rng.uniform(-0.25, 0.25) if 0 < i < n else 0)) / n, z - h * p.rng.uniform(0.65, 1.35)) for i in range(n + 1)]
    p.sheet([(x1, z), (x0, z)] + low, color, t=0.0, mat=mat)
    return p.move(0, y, 0)


def shelf(p, w, d, z, over=0.8, h=1.15, y=0.0, x=0.0, color=K, top=SILVER):
    """The floor of this district: a board wrapped in foil, with its raw kraft edge looking out. z is its top."""
    m = p.mark()
    ww = w + over * 1.6
    p.slab(ww, d + over, h, color, layers=1).move(x, y - over, z - h)
    torn(p, x - ww / 2 - 0.04, x + ww / 2 + 0.04, z + 0.05, 0.30, y - over - 0.06, top)
    p._quad((x - ww / 2 - 0.04, y - over - 0.06, z + 0.05), (ww + 0.08, 0, 0), (0, d + over, 0), top, FOIL, 0.8)
    for s in (-1, 1):
        face(p, [(x + s * (ww / 2 + 0.05), y - over - 0.06, z + 0.05), (x + s * (ww / 2 + 0.05), y + d, z + 0.05), (x + s * (ww / 2 + 0.05), y + d, z - 0.28), (x + s * (ww / 2 + 0.05), y - over - 0.06, z - 0.34)], (s, 0, 0), top, FOIL)
    return p.group(m)


def fingers(p, w, d, z, over=0.5, h=0.9, y=0.0, x=0.0, color=GREEN):
    """The other kind of floor: a circuit board lying down, gold contacts along its edge."""
    m = p.mark()
    ww = w + over * 1.6
    p.box(ww, d + over, h, color, mat=PCB, side=shade(color, 0.8), top=color, bottom=True).move(x, y - over + (d + over) / 2, z - h)
    p._quad((x - ww / 2, y - over - 0.02, z - h), (ww, 0, 0), (0, 0, 0.13), "#c9bb8c", PAPER)
    p._quad((x - ww / 2, y - over - 0.02, z - 0.13), (ww, 0, 0), (0, 0, 0.13), "#c9bb8c", PAPER)
    n = int(ww / 0.92)
    for i in range(n):
        if i == n // 3:
            continue
        p._quad((x - ww / 2 + (i + 0.5) * ww / n - 0.28, y - over - 0.04, z - h + 0.20), (0.56, 0, 0), (0, 0, h - 0.40), "#d8a545", TIN)
    return p.group(m)


def pane(p, x, z, w, h, glow=GOLD, frame=CARDW, y=0.0, n=1, f=0.26, sill=True):
    """A lit window in a plain card frame."""
    k = p.rng.randint(0, 60)
    p.sheet(rect(w + 2 * f, h + 2 * f, x, z - f), frame, t=0.24, holes=[rect(w, h, x, z)], mat=PAPER, bevel=0.06).move(0, y - 0.24, 0)
    p.panel(w, h, WINDOW, glow, x, y - 0.03, z, ((k, 0), (k + n, 0), (k + n, 1), (k, 1)))
    if sill:
        p.box(w + 0.9, 0.7, 0.2, shade(frame, 0.95), mat=PAPER, bottom=True).move(x, y - 0.45, z - f - 0.15)
    return p


def porthole(p, x, z, r, glow=GOLD, y=0.0, rim=SILVER, n=16, t=0.34):
    """A round window in a tin ring."""
    k = p.rng.randint(0, 60)
    p.sheet(circle(r * 1.28, n + 4, x, z), rim, t=t, holes=[circle(r, n, x, z)], mat=TIN, bevel=0.10).move(0, y - t, 0)
    vs = [p.bm.verts.new((x + math.cos(math.tau * i / n) * r * 1.02, y - 0.03, z + math.sin(math.tau * i / n) * r * 1.02)) for i in range(n)]
    p._face(vs, glow, WINDOW, [(k + 0.5 + 0.5 * math.cos(math.tau * i / n), 0.5 + 0.5 * math.sin(math.tau * i / n)) for i in range(n)])
    return p


def glazing(p, r, z, h, n, a0, a1, glow, cx=0.0, cy=0.0, post=DULL, w=0.24):
    """A curved row of windows, one room behind each pane."""
    k = p.rng.randint(0, 40)
    for i in range(n + 1):
        b0 = math.radians(a0 + (a1 - a0) * i / n)
        q0 = (cx + math.cos(b0) * r, cy + math.sin(b0) * r)
        if i < n:
            b1 = math.radians(a0 + (a1 - a0) * (i + 1) / n)
            q1 = (cx + math.cos(b1) * r, cy + math.sin(b1) * r)
            face(p, [(q0[0], q0[1], z), (q1[0], q1[1], z), (q1[0], q1[1], z + h), (q0[0], q0[1], z + h)], (math.cos(b0), math.sin(b0), 0), glow, WINDOW, [(k + i, 0), (k + i + 1, 0), (k + i + 1, 1), (k + i, 1)])
        bar(p, (q0[0], q0[1] - 0.04, z), (q0[0], q0[1] - 0.04, z + h), w, 0.22, post)
    return p


def rail2(p, x0, x1, z, y=0.0, h=1.15, step=2.0, color=SILVER):
    """A tin handrail."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        bar(p, (x, y, z), (x, y, z + h), 0.13, 0.13, color)
    for k in (1.0, 0.55):
        bar(p, (x0, y, z + h * k), (x1, y, z + h * k), 0.14 if k == 1 else 0.09, 0.14, color)
    return p


def chip(p, x, z, w, h, y=0.0, d=1.3, color=SOOT, dent=True):
    """An integrated circuit: black block, two rows of silver legs. People live in it."""
    p.box(w, d, h, color, mat=PLASTIC, bottom=True, side=color, top=shade(color, 1.6)).move(x, y - d / 2 + 0.05, z)
    p.sheet(rect(w, h, x, z), shade(color, 1.10), t=0.3, mat=PLASTIC, bevel=0.16).move(0, y - d - 0.12, 0)
    n = max(2, int((w - 0.5) / 1.05))
    for i in range(n):
        lx = x + (i - (n - 1) / 2) * 1.05
        p._quad((lx - 0.21, y - d * 0.62, z + h), (0.42, 0, 0), (0, d * 0.58, 0.78), "#c3cad6", TIN)
        p._quad((lx - 0.21, y - 0.05, z - 0.78), (0.42, 0, 0), (0, -d * 0.57, 0.78), "#9098a8", TIN)
    if dent:
        p.decal(arc(0.42, -90, 90, 8, x - w / 2 + 0.05, z + h / 2), shade(color, 0.45), PLASTIC, y=y - d - 0.14)
        p.decal(circle(0.20, 8, x - w / 2 + 0.75, z + 0.55), "#8f8aa0", PAPER, y=y - d - 0.14)
    return p


def capacitor(p, x, z, r, h, color=NIGHT, y=0.0):
    """An electrolytic can: the water tank of the block."""
    lathe(p, [(r, 0), (r, h * 0.12), (r * 0.93, h * 0.15), (r, h * 0.19), (r, h * 0.95), (r * 0.9, h), (r * 0.7, h)], color, PLASTIC, 14, 180, 360, cols=[color, shade(color, 0.8), shade(color, 0.8), color, SILVER, SILVER]).move(x, y, z)
    lid(p, r * 0.9, z + h, SILVER, n=14, x=x, y=y)
    p._quad((x + r * 0.42, y - r * 0.93, z + h * 0.24), (r * 0.36, r * 0.16, 0), (0, 0, h * 0.66), "#c9d3ea", PAPER)
    return p


def cotton(p, balls, color=COTTON, seed=1, fluff=0.045, lamps=(), crease="#7f70b8", floor=None, fine=1.0, fuzz=0.9):
    """Cotton-wool balls, pushed together. balls = [(x, y, z, radius)], lamps = [(x, y, z, reach, colour)] shine through them from inside.
    Only the half that shows; the shader lights them live, the shade between them is painted on. Where you look past a ball
    there is no hard edge: light hangs in the loose fibres (fuzz: how much, 0 leaves them out)."""
    r = random.Random(seed)
    base, dark = Vector(lin(color)), Vector(lin(crease))
    big = max(b[3] for b in balls)
    low = min(b[2] - b[3] for b in balls) if floor is None else floor
    top = max(b[2] + b[3] for b in balls)
    before = p._begin()
    k_ = 1.0 / METRES[PAPER]
    all_ = [(Vector(b[:3]), b[3]) for b in balls]

    def lit(c, col, deep=0.0, much=0.74):
        for lx, ly, lz, reach, lc in lamps:
            k = math.exp(-((c - Vector((lx, ly, lz))).length / reach) ** 2)
            col = col.lerp(Vector(lin(lc)) * (0.80 + 0.42 * deep), much * k)
        return col

    def front(cc, cr, c):                                              # how far a ball comes forward at this place in the picture
        h = cr * cr - (c.x - cc.x) ** 2 - (c.z - cc.z) ** 2
        return cc.y - math.sqrt(h) if h > 0 else None

    def paint(faces, o, q, near):
        for l in (l for g in faces for l in g.loops):
            c = l.vert.co
            deep = 0.0
            for cc, cr in near:                                        # shade where it meets the others
                h = ((c - cc).length - cr) / (0.42 * min(q, cr))
                deep = max(deep, math.exp(-max(0.0, h) ** 2 * 2.2))
            under = max(0.0, (o.z - c.z) / q)
            mix_ = min(1.0, 0.72 * deep + 0.38 * under + 0.30 * (1 - (c.z - low) / max(top - low, 0.1)) ** 2)
            l[p.col] = tuple(min(1.0, max(0.0, v)) for v in lit(c, base.lerp(dark, mix_), deep)) + (PAPER / 32.0,)

    for bi, (o, q) in enumerate(all_):
        n = max(10, min(21, int((9 + 11 * (q / big) ** 0.8) * fine)))
        rings = max(3, min(6, int(round((2.4 + 2.6 * (q / big) ** 0.8) * fine))))
        ph = r.uniform(0, math.tau)
        w = [r.uniform(0, 9) for _ in range(3)]
        turn = r.uniform(-0.9, 0.9)
        ca, sa = math.cos(turn) * k_, math.sin(turn) * k_
        near = [(c, cr) for bj, (c, cr) in enumerate(all_) if bj != bi and (c - o).length < q + cr]

        def uv(c):
            return (c.x - o.x) * ca - (c.z - o.z) * sa + bi * 0.37, (c.x - o.x) * sa + (c.z - o.z) * ca + bi * 0.61

        def skin(t, u):                                                # t from the pole that looks at the audience, u around it
            d = Vector((math.sin(t) * math.cos(u), -math.cos(t), math.sin(t) * math.sin(u)))
            e = 1 + fluff * (math.sin(d.x * 2.5 + w[0]) + math.sin(d.z * 3.1 + w[1]) + 0.8 * math.sin((d.x - d.z) * 5.0 + w[2]))
            return d, o + d * q * e
        rows = [[p.bm.verts.new(skin(math.radians(108) * j / rings, ph + math.tau * (i + 0.5 * (j % 2)) / n)[1]) for i in range(n if j else 1)] for j in range(rings + 1)]
        made = []
        for j in range(rings):
            for i in range(n):
                k = (i + 1) % n
                A, B = rows[j], rows[j + 1]
                if len(A) == 1:
                    tri = ((A[0], B[i], B[k]),)
                elif j % 2 == 0:
                    tri = ((A[i], B[i], A[k]), (A[k], B[i], B[k]))
                else:
                    tri = ((A[i], B[i], B[k]), (A[i], B[k], A[k]))
                for vs in tri:
                    if any(all((v.co - c).length < cr * 0.93 for v in vs) for c, cr in near):
                        continue                                       # inside a neighbour: nobody will see it
                    made.append(p._face(vs, color, PAPER, [uv(v.co) for v in vs]))
        for v in [v for row in rows for v in row if not v.link_faces]:
            p.bm.verts.remove(v)
        for g in made:
            g.smooth = True
            g[p.edge] = 1
        paint(made, o, q, near)
        if fuzz > 0:                                                   # a strip that begins under the edge and fades out, here further, there less far
            m = max(11, min(20, int(8 + 12 * q / big)))
            ring = []
            for i in range(m):
                d, e0 = skin(math.radians(90), ph + math.tau * i / m)
                e0 = o + (e0 - o) * 0.965 + Vector((0, 0.04 * q, 0))
                c = lit(e0, base, 0.0, 0.85) * (fuzz * (0.64 + 0.36 * d.z) * r.uniform(0.7, 1.25))
                e1 = e0 + d * q * r.uniform(0.15, 0.40) - Vector((0, 0.04 * q, 0))
                over = False
                for cc, cr in near:
                    y0, y1 = front(cc, cr, e0), front(cc, cr, e1)
                    if y0 is not None and y0 < e0.y - 0.02 * q:        # this one stands in front
                        c = c * 0.0
                    elif y1 is not None and y1 < e1.y + 0.06 * q:      # this one is behind: the fibres lie on it
                        e1.y, over = y1 - 0.06 * q, True
                ring.append((e0, e1, c * (0.34 if over else 1.0)))
            for (a0, a1, c0), (b0, b1, c1) in zip(ring, ring[1:] + ring[:1]):
                if c0.length + c1.length < 1e-4:
                    continue
                vs = [p.gm.verts.new(v) for v in (a0, b0, b1, a1)]
                g = p.gm.faces.new(vs)
                g.normal_update()
                info = dict(zip(vs, ((c0, 0), (c1, 0), (c1, 1), (c0, 1))))
                if g.normal.y > 0:
                    g.normal_flip()
                for l in g.loops:
                    c, v = info[l.vert]
                    l[p.gcol] = (c.x, c.y, c.z, 1.0)
                    l[p.guv].uv = (0, v)
                    l[p.gaux].uv = (WICK, 0.5)
    return p._end(before)


def wrap(p, x0, w, y0, y1, z, seed):
    """Foil folded over the edge of a board, torn off by hand: from y0 (the edge) to about y1."""
    n = 12
    r = random.Random(seed)
    e = [y1 + (y1 - y0) * r.uniform(-0.22, 0.22) for _ in range(n)]
    e.append(e[0])                                                    # the next piece goes on where this one ends
    for i in range(n):
        a, b = x0 + w * i / n, x0 + w * (i + 1) / n
        face(p, [(a, y0, z), (b, y0, z), (b, e[i + 1], z - 0.02), (a, e[i], z - 0.02)], (0, 0, 1), "#a3acc0", FOIL, None, 0.7)
    return p


def trace(p, pts, w=0.36, color="#c3b48a", z=0.055):
    """A copper track across the board, lying down."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d = Vector((bx - ax, by - ay, 0))
        s = Vector((d.y, -d.x, 0)).normalized() * w / 2
        a, b = Vector((ax, ay, z)), Vector((bx, by, z))
        face(p, [a + s, b + s, b - s, a - s], (0, 0, 1), color, PAPER)
    return p


def via(p, x, y, r=0.62, z=0.06):
    """Where a track goes through the board."""
    o = [(x + math.cos(math.tau * i / 8) * r * 0.8, y + math.sin(math.tau * i / 8) * r, z) for i in range(8)]
    face(p, o, (0, 0, 1), "#c3b48a", PAPER)
    face(p, [(x + (a - x) * 0.45, y + (b - y) * 0.45, z + 0.01) for a, b, _ in o], (0, 0, 1), "#0f1638", PAPER)
    return p


def flake(p, x, y, r, z):
    """Paint gone, board showing."""
    q = p.rng
    n = 7
    o = [(x + math.cos(math.tau * i / n) * r * q.uniform(0.6, 1.5), y + math.sin(math.tau * i / n) * r * q.uniform(0.6, 1.2), z) for i in range(n)]
    face(p, o, (0, 0, 1), "#a08254", CARD, None, 0.9)
    return p


def gantry(p, kind):
    """24 m of street: foil over board, a road of circuit board, a truss under it with rooms in it, and nothing below."""
    L = 24.0
    r = p.rng
    x0 = -L / 2
    # front: foil folded over, a tin fascia (the distances are stencilled on it), then the raw edge of the board
    p._quad((x0, -3.0, -0.02), (L, 0, 0), (0, 0.9, 0.05), SILVER, FOIL, 0.8)
    torn(p, x0, x0 + L, -0.02, 0.26, -3.05, SILVER, 1.0)
    p._quad((x0, -3.0, -1.72), (L, 0, 0), (0, 0, 1.70), "#8a93a8", TIN, 1.0)
    for i in range(8):
        rivet(p, x0 + 1.5 + i * 3.0, -1.48, 0.13, -3.02, "#bcc4d2")
    p.slab(L, 36, 0.95, K, layers=1, bottom=False).move(0, -2.72, -2.70)
    p._quad((x0, -2.2, 0.02), (L, 0, 0), (0, 6.5, 0), "#9aa0b8", CARD, 0.8)
    wrap(p, x0, L, -3.0, -1.55, 0.06, 1)
    for x in {"a": (-6.0, 6.0), "b": (0.0,), "c": (-9.0, 3.0)}[kind]:  # joints, taped
        p._quad((x - 0.55, -1.7, 0.05), (1.1, 0, 0), (0, 6.0, 0), "#aab3c8", TIN, 0.5)
    for i in range(2):                                                # where the paint has come off
        flake(p, r.uniform(-10.5, 10.5), r.uniform(-0.6, 3.6), r.uniform(0.35, 0.8), 0.055)
    # kerb, road, kerb, back walk
    for y, h in ((4.3, 0.42), (17.6, 0.5)):
        p.box(L, 0.8, h, SILVER, mat=TIN).move(0, y + 0.4, 0)
    p._quad((x0, 5.1, 0.04), (L, 0, 0), (0, 12.5, 0), "#1b2764", PLASTIC, 0.7)
    for y in (5.9, 16.6):
        trace(p, [(x0, y), (x0 + L, y)], 0.42)
    runs = {"a": ([(-12, 7.6), (-7.5, 7.6), (-5.9, 9.2), (1.5, 9.2)], [(-2.0, 14.6), (3.4, 14.6), (5.0, 13.0), (12, 13.0)], [(-9.0, 13.0), (-3.6, 13.0)], [(4.6, 7.6), (12, 7.6)]),
            "b": ([(-12, 7.6), (-1.0, 7.6)], [(-12, 13.0), (-9.4, 13.0), (-7.8, 14.6), (2.0, 14.6)], [(2.4, 9.2), (6.4, 9.2), (8.0, 7.6), (12, 7.6)], [(5.4, 13.0), (12, 13.0)]),
            "c": ([(-12, 7.6), (-9.6, 7.6)], [(-12, 13.0), (-9.6, 13.0)], [(9.6, 7.6), (12, 7.6)], [(9.6, 13.0), (12, 13.0)])}[kind]
    for q in runs:
        trace(p, q, 0.36, "#a99a72")
        for x, y in (q[0], q[-1]):
            if abs(x) < 11.9:
                via(p, x, y)
    if kind == "c":                                                   # a crossing: gold contacts
        for i in range(7):
            p._quad((-7.4 + i * 2.2, 6.6, 0.065), (1.25, 0, 0), (0, 9.5, 0), "#c9a14a", TIN, 0.6)
    else:
        for i in range(4):
            p._quad((x0 + 1.4 + i * 6.0, 11.0, 0.065), (3.2, 0, 0), (0, 0.46, 0), "#c3b48a", PAPER)
    p._quad((x0, 18.4, 0.03), (L, 0, 0), (0, 15.6, 0), "#858ca6", CARD, 0.8)
    wrap(p, x0, L, 34.0, 30.6, 0.07, 2)
    p._quad((-3.0 if kind == "a" else 5.0, 18.4, 0.05), (1.1, 0, 0), (0, 13.0, 0), "#98a0b8", TIN, 0.5)
    for i in range(4):
        dot(p, x0 + 3.0 + i * 6.0, 0.62, 0.15, ICEW, 4.2, 5.0, i / 4)
    # the light under the edge
    if kind != "b":
        p.neon([(x0 + 0.05, -1.92), (x0 + L - 0.05, -1.92)], UV, r=0.11, y=-3.02, glow=8)
    # the truss: ladders for diagonals
    zt, zb, yt = -3.05, -7.7, -1.6
    bar(p, (x0, yt, zt), (x0 + L, yt, zt), 0.7, 0.6, SILVER)
    bar(p, (x0, yt, zb), (x0 + L, yt, zb), 0.8, 0.7, SILVER)
    for a, b in (((-12, zt), (-6, zb)), ((0, zt), (-6, zb)), ((0, zt), (6, zb)), ((12, zt), (6, zb))):
        ladder(p, b, a, 1.15, shade(SILVER, 0.92), 0.95, 0.26, yt + 0.1)
    for x in (-6, 6):
        bar(p, (x, yt - 0.05, zt), (x, yt - 0.05, zb), 0.42, 0.42, SILVER)
        p.sheet(circle(0.95, 6, x, zb), DULL, t=0.14, mat=TIN, bevel=0.05).move(0, yt - 0.55, 0)
        rivet(p, x, zb, 0.3, yt - 0.55, COPPER)
        p.box(0.6, 32, 0.6, shade(DULL, 0.6), mat=TIN).move(x, 15, zb - 0.3)
    p.sheet(circle(0.85, 6, 0, zt), DULL, t=0.14, mat=TIN, bevel=0.05).move(0, yt - 0.5, 0)
    rivet(p, 0, zt, 0.26, yt - 0.5, COPPER)
    for y, d in ((15.5, 0.55), (32.0, 0.42)):
        c = shade(SILVER, d)
        bar(p, (x0, y, zb), (x0 + L, y, zb), 0.8, 0.5, c)
        for a, b in (((-12, zt), (-6, zb)), ((0, zt), (-6, zb)), ((0, zt), (6, zb)), ((12, zt), (6, zb))):
            bar(p, (a[0], y, a[1]), (b[0], y, b[1]), 0.5, 0.4, c)
    p._quad((x0, 33.2, -2.7), (L, 0, 0), (0, 0, 2.7), shade(DULL, 0.6), TIN)
    if kind == "a":
        p.cable((-12, -1.7, zb + 0.1), (-1, -1.8, zb + 0.2), 1.0, 0.07, INK, 7)
        p.cable((-2, -1.7, zb + 0.1), (12, -1.8, zb + 0.1), 1.6, 0.09, INK, 9)
    if kind == "b":
        # rooms in the truss: a sardine tin, a can, a matchbox
        lathe(p, [(1.75, 0), (1.85, 0.15), (1.85, 3.3), (1.75, 3.45)], RED, TIN, 16, 180, 360, cols=[SILVER, RED, SILVER]).move(0.2, -0.2, zb + 0.4)
        lid(p, 1.75, zb + 3.85, SILVER, n=16, x=0.2, y=-0.2)
        glazing(p, 1.89, zb + 1.35, 1.35, 4, 222, 318, GOLD, 0.2, -0.2)
        p.box(3.4, 3, 2.6, K).move(-10.2, 0.2, zb + 0.4)
        p.sheet(rect(3.4, 2.6, -10.2, zb + 0.4), K, t=0.3).move(0, -1.5, 0)
        pane(p, -10.2, zb + 1.1, 1.6, 1.25, ICEW, CARDW, -1.5, sill=False)
        p.box(3.4, 3, 2.4, NIGHT, mat=PCB).move(9.9, 0.2, zb + 0.4)
        p.sheet(rect(3.4, 2.4, 9.9, zb + 0.4), NIGHT, t=0.3, mat=PCB).move(0, -1.5, 0)
        pane(p, 9.9, zb + 1.0, 1.7, 1.15, GOLD, CARDW, -1.5, sill=False)
        p.neon([(-5.3, zb + 0.62), (-1.9, zb + 0.62)], GOLD, r=0.08, y=-1.9, glow=8)
        p.neon([(2.4, zb + 0.62), (5.3, zb + 0.62)], GOLD, r=0.08, y=-1.9, glow=8)
    if kind == "c":
        for z, rr, c in ((zb + 1.35, 0.42, "#8d97ab"), (zb + 2.35, 0.24, COPPER)):
            lathe(p, [(rr, 0), (rr, L)], c, TIN, 8, scale=1.0).turn(90, "Y").move(x0, -1.0, z)
            for x in (-9.2, -2.4, 3.2, 9.4):
                lathe(p, [(rr * 1.22, 0), (rr * 1.22, 0.45)], DULL, TIN, 8).turn(90, "Y").move(x, -1.0, z)
        string_lights(p, (-12, -2.1, zt - 0.2), (12, -2.1, zt - 0.2), 1.5, (GOLD,), 11, 0.13, glow=5)
        # one leg of it, going down into the white
        for x, y, d in ((-2.6, -1.4, 1.0), (2.6, -1.4, 1.0), (0.0, 6.0, 0.6)):
            bar(p, (x, y, zb), (x * 1.3, y, -34), 0.7, 0.6, shade(SILVER, d * 0.9))
        for i in range(4):
            z = zb - 1.0 - i * 6.2
            bar(p, (-2.7, -1.3, z), (2.9, -1.3, z - 5.8), 0.4, 0.35, DULL)
            bar(p, (2.7, -1.1, z), (-2.9, -1.1, z - 5.8), 0.4, 0.35, shade(DULL, 0.8))
    for x, nx in ((x0, -1), (-x0, 1)):
        for bm in (p.bm, p.gm):
            if bm.faces:
                bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-4, plane_co=(x, 0, 0), plane_no=(nx, 0, 0), clear_outer=True)
    return p.cut_x(3.0)


def sk_deck_a():
    return gantry(Piece(151), "a")


def sk_deck_b():
    return gantry(Piece(152), "b")


def sk_deck_c():
    return gantry(Piece(153), "c")


# --- cotton wool -----------------------------------------------------------------------------------------------------------
def _cloud(seed, h, back, front, lamps):
    """A bank of cotton-wool balls with fairy lights pushed into it. back, front = (x, z, r) of the two layers, h = its height."""
    p = Piece(seed)
    r = random.Random(seed)
    B = [(x, 0.30 * h - 0.62 * q + r.uniform(-0.3, 0.3), z, q) for x, z, q in back]
    B += [(x, -0.10 * h - 0.55 * q + r.uniform(-0.3, 0.3), z, q) for x, z, q in front]
    L = [(x, -h * 0.26, z, c) for x, z, c in lamps]
    cotton(p, B, COTTON, seed, 0.045, [(x, y, z, h * 0.42, c) for x, y, z, c in L], floor=0.0)
    near = min(v.co.y for v in p.last) - 0.1
    for x, y, z, c in L:
        hit = min((v.co.y for v in p.last if abs(v.co.x - x) < h * 0.10 and abs(v.co.z - z) < h * 0.10), default=y)
        m_ = p.mark()
        p.ball(h * 0.034, c, n=8, rings=5, mat=NEON).move(x, hit - h * 0.01, z)
        p.halo(x, z, h * 0.85, c, near, 16, 0.34, WICK)                # in front of the whole bank, or the balls would cut it to pieces
        p.halo(x, z, h * 0.22, c, near - 0.1, 10, 0.50, WICK)
        p.group(m_)
    return p


def sk_cloud_a():
    return _cloud(161, 13, ((-13.2, 3.2, 3.5), (-8.0, 5.5, 4.4), (-1.8, 7.3, 5.4), (4.9, 6.1, 4.7), (10.6, 4.2, 3.8), (15.2, 2.3, 2.7), (-5.2, 9.9, 2.8), (1.7, 10.4, 3.0), (7.4, 8.8, 2.3), (-11.2, 7.4, 2.3)),
                  ((-16.8, 1.3, 2.1), (-12.2, 1.9, 2.9), (-6.6, 2.4, 3.4), (0.4, 2.6, 3.7), (6.8, 2.0, 3.1), (12.2, 1.5, 2.6), (16.8, 0.9, 1.7), (-9.4, 4.7, 1.9), (3.8, 5.0, 2.1), (-3.2, 5.6, 1.8)),
                  ((-7.8, 6.4, GOLD), (1.6, 7.0, UV), (10.0, 4.9, GOLD)))


def sk_cloud_b():
    return _cloud(162, 10, ((-8.6, 2.8, 3.0), (-3.7, 4.8, 4.1), (2.3, 5.3, 4.4), (7.9, 3.2, 3.2), (-1.0, 7.8, 2.3), (4.8, 7.8, 2.1), (-6.7, 6.1, 1.9)),
                  ((-10.6, 1.0, 1.8), (-6.8, 1.5, 2.5), (-1.5, 1.9, 2.9), (4.0, 1.6, 2.6), (8.6, 1.1, 2.1), (11.6, 0.6, 1.3), (-4.3, 3.7, 1.5), (1.3, 4.0, 1.7)),
                  ((-4.6, 4.9, UV), (4.4, 4.6, GOLD)))


def sk_cloud_c():
    return _cloud(164, 6, ((-3.4, 2.0, 2.1), (0.3, 2.8, 2.7), (3.9, 1.7, 1.9), (-1.6, 4.4, 1.4), (1.9, 4.3, 1.3)),
                  ((-5.2, 0.6, 1.1), (-2.5, 0.9, 1.6), (1.2, 1.0, 1.7), (4.7, 0.6, 1.2)), ((0.3, 2.7, ICEW),))


# --- ground floors ----------------------------------------------------------------------------------------------------------
def sk_airlock():
    """The way in: a biscuit-tin lid rolled aside, rings of light going back and back."""
    p = Piece(171)
    w, h = 22, 14
    top = h - 1.15
    c = (-4.4, 5.9)
    boards(p, w, top, CARDW, 1, holes=[circle(4.3, 32, *c)], back=0, patches=2)
    for s in (-1, 1):
        p.box(0.6, 7.8, top, shade(CARDW, 0.75)).move(s * (w / 2 - 0.35), 4.4, 0)
    for i, (y, r, col, g) in enumerate(((1.9, 3.95, GOLD, "#59627d"), (3.9, 3.55, UV, "#444a66"), (5.9, 3.15, ICEW, "#333852"))):
        p.sheet(rect(w - 1.0, top), g, t=0.5, mat=TIN, holes=[circle(r, 26, *c)], bevel=0.12).move(0, y, 0)
        lamp_ring(p, c[0], c[1], r + 0.22, col, y=y - 0.22, tube=0.10, glow=6, n=26)
    p.box(w - 1.0, 0.6, top, "#1b1a30", mat=TIN).move(0, 8.3, 0)
    fstar(p, 1.5, c[0], c[1] + 0.3, 7.8, SILVER)
    # the ring it closes on
    p.sheet(circle(5.35, 36, *c), SILVER, t=0.8, mat=TIN, holes=[circle(4.25, 32, *c)], bevel=0.26).move(0, -0.78, 0)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        rivet(p, c[0] + math.cos(a) * 4.82, c[1] + math.sin(a) * 4.82, 0.22, -0.76, "#d5dbe6")
    # the lid on its rail
    lx, lz = 5.6, 5.55
    p.box(21.4, 0.7, 0.45, DULL, mat=TIN, bottom=True).move(0, -1.35, 0.35)
    m = p.mark()
    p.sheet(cog(4.75, 26, 0.32), "#8f98ad", t=0.75, mat=TIN, bevel=0.2)
    p.sheet(circle(3.75, 30), "#a4adc0", t=0.25, mat=TIN, bevel=0.2).move(0, -0.25, 0)
    p.band(circle(2.75, 28), 0.20, shade(SILVER, 0.62), y=-0.28, mat=TIN)
    p.wire([(math.cos(math.tau * i / 14) * 1.5, -0.95, math.sin(math.tau * i / 14) * 1.5) for i in range(14)], 0.19, RED, PLASTIC, True, 6)
    for i in range(3):
        a = math.tau * i / 6
        bar(p, (math.cos(a) * 1.45, -0.9, math.sin(a) * 1.45), (-math.cos(a) * 1.45, -0.9, -math.sin(a) * 1.45), 0.26, 0.2, RED, PLASTIC)
    rivet(p, 0, 0, 0.4, -1.0, SILVER)
    p.group(m).turn(17, "Y").move(lx, -1.35, lz)
    for i, (ww, d) in enumerate(((8.4, 3.6), (7.4, 2.7), (6.4, 1.9))):
        p.slab(ww, d, 0.62, K, layers=1, joints=False).move(c[0], -d, i * 0.62)
    # beside it: a sign and a red lamp
    p.sheet(rrect(10.2, 1.7, 0.3, 5.2, 10.75), SOOT, t=0.3, mat=PLASTIC).move(0, -0.4, 0)
    p.text("MIND THE DROP", 1.5, ICEW, 0.08, "BarlowCondensed-Bold", 5.5, -0.46, 11.12, res=1, mat=NEON)
    dot(p, 0.85, 11.6, 0.28, RED, -0.3, 5)
    shelf(p, w, 8.4, h)
    return p


def sk_sardine():
    """A sardine tin on its side, lid rolled down into a counter. Open all night."""
    p = Piece(172)
    w, h = 23, 13
    zt = 11.2
    o = rrect(w - 1.6, zt - 0.4, 2.6, 0, 0.2, n=5)
    p.sheet(o, "#98a2b6", t=8.2, mat=TIN, holes=[inset(o, 0.55)], bevel=0.18, side_mat=TIN).move(0, -0.4, 0)
    p.sheet(inset(o, 0.4), "#9a7a4c", t=0, mat=TIN, scale=0.8).move(0, 7.0, 0)
    for z in (4.2, 7.2):
        p.box(15.6, 1.5, 0.3, "#c98f4e", mat=WOOD, bottom=True).move(-0.6, 6.0, z)
    r = random.Random(8)
    x = -7.6
    while x < 6.2:
        for z in (4.5, 7.5):
            kind = r.random()
            if kind < 0.35:
                p.box(0.95, 0.9, 1.5, "#dfe6f2", mat=PAPER).move(x, 5.7, z)
                p.printed("milk", x, z + 0.75, 1.42, 5.2, 0, WHITE, w=0.9)
            elif kind < 0.75:
                lathe(p, [(0.45, 0), (0.45, 1.25)], r.choice((RED, NIGHT, GREEN, "#d9a23a")), TIN, 10, 180, 360).move(x, 5.7, z)
            elif kind < 0.9:
                p.printed("fizz", x, z + 0.8, 1.5, 5.3, 0, WHITE)
        x += 1.45
    # counter: the lid itself, rolled up with its key
    p.box(w - 3.0, 0.5, 1.7, "#8d97ab", mat=TIN).move(0, -0.9, 0.2)
    lathe(p, [(1.15, 0), (1.15, w - 3.4)], SILVER, TIN, 14).turn(90, "Y").move(-(w - 3.4) / 2, -1.3, 2.7)
    for s in (-1, 1):
        q = [(math.cos(a) * (0.25 + 0.90 * a / 12.6), math.sin(a) * (0.25 + 0.90 * a / 12.6)) for a in [12.6 * i / 26 for i in range(27)]]
        m = p.mark()
        p.sheet(circle(1.15, 18), DULL, t=0, mat=TIN)
        p.band(q, 0.10, "#dfe5ee", y=-0.02, closed=False, mat=TIN)
        p.group(m).turn(90 * s, "Z").move(s * (w - 3.4) / 2 + s * 0.02, -1.3, 2.7)
    p.wire([(9.9, -1.3, 2.7), (11.6, -1.3, 2.7), (12.1, -1.3, 3.5), (12.9, -1.3, 3.9), (13.4, -1.3, 3.2), (13.2, -1.3, 2.1), (12.4, -1.3, 1.6), (11.8, -1.3, 2.3)], 0.17, SILVER, k=6)
    for x in (-7.2, -4.4, 4.8):
        p.tube(0.16, 1.5, DULL, 6, mat=TIN).move(x, -3.0, 0)
        lathe(p, [(0.75, 0), (0.85, 0.12), (0.85, 0.42), (0.6, 0.55), (0.004, 0.56)], RED, PLASTIC, 12).move(x, -3.0, 1.5)
    # lamps under the roof, cups, and the cook
    for x in (-6.4, 0.4, 7.0):
        p.stick((x, 1.4, zt - 0.6), (x, 1.4, 8.8), 0.05, INK, 4, PLASTIC)
        lathe(p, [(1.05, 0), (0.95, 0.12), (0.30, 0.75), (0.18, 0.95)], NIGHT, TIN, 14, 180, 360).move(x, 1.4, 7.9)
        p.ball(0.42, GOLD, 8, 5, NEON).move(x, 1.4, 7.8)
        p.halo(x, 7.6, 2.8, GOLD, 0.4, 14, 0.9)
    m = p.mark()
    p.sheet(smooth([(-1.5, 0), (1.5, 0), (1.55, 2.0), (1.1, 3.6), (0.0, 4.5), (-1.1, 3.6), (-1.55, 2.0)], 1), "#8fa2bd", t=0.6, mat=TIN, bevel=0.2)
    p.eye(-0.62, 2.95, 0.42, -0.02, iris="#2c7be0")
    p.eye(0.58, 3.0, 0.50, -0.02, iris="#2c7be0")
    p.sheet(smooth([(-0.7, 1.75), (0.7, 1.75), (0.45, 1.45), (-0.45, 1.45)], 1), INK, t=0, mat=PAPER).move(0, -0.03, 0)
    for s in (-1, 1):
        p.sheet([(0, 0.95), (s * 0.95, 1.45), (s * 0.95, 0.45)], RED, t=0.18, mat=KNIT, bevel=0.0).move(0, -0.2, 0)
    p.group(m).move(2.4, 0.6, 2.4)
    for x in (-3.2, -2.3, 6.4):
        lathe(p, [(0.26, 0), (0.36, 0.62)], CARDW, PLASTIC, 8, 180, 360).move(x, -1.5, 3.82)
    p.printed("sardines", -4.6, 10.2, 2.9, -0.62, 1.5, SILVER)
    p.neon([(-9.4, 1.95), (9.4, 1.95)], UV, r=0.12, y=-1.35, glow=6)
    for x in (-8.6, 8.6):
        p.box(1.6, 5.0, 0.7, DULL, mat=TIN).move(x, 3.6, zt - 0.2)
    shelf(p, w - 2.0, 8.0, h)
    return p


def sk_reel():
    """Every ground floor helps to pull: a cotton reel of chain behind the workshop door."""
    p = Piece(173)
    w, h = 18, 14
    top = h - 1.15
    hole = [(-7.0, 0.22), (4.2, 0.22), (4.2, 8.6), (2.6, 10.4), (-5.4, 10.4), (-7.0, 8.6)]
    boards(p, w, top, K, 1, holes=[hole], back=0, patches=3)
    p.box(w - 0.6, 0.6, top, shade(K, 0.34)).move(0, 8.4, 0)
    for s in (-1, 1):
        p.box(0.6, 7.6, top, shade(K, 0.72)).move(s * (w / 2 - 0.35), 4.4, 0)
    # the reel: two wooden cheeks, chain in between
    cx, cz = -1.6, 4.9
    m = p.mark()
    lathe(p, [(3.9, 0), (4.1, 0.15), (4.1, 0.85), (3.9, 1.0), (0.01, 1.0)], WOODY, WOOD, 24)
    p.group(m).turn(90, "X").move(cx, 6.6, cz)
    lathe(p, [(2.7, 0), (2.7, 3.2)], "#767f94", TIN, 20).turn(90, "X").move(cx, 5.8, cz)
    p.sheet(circle(4.1, 26, cx, cz), WOODY, t=0.9, mat=WOOD, holes=[circle(0.62, 10, cx, cz)], bevel=0.24).move(0, 1.7, 0)
    p.band(circle(3.2, 26, cx, cz), 0.16, "#a86e35", y=1.68, mat=WOOD)
    for i in range(5):
        a = math.tau * i / 5 + 0.3
        p.sheet(circle(0.62, 12, cx + math.cos(a) * 2.2, cz + math.sin(a) * 2.2), "#5b3a1c", t=0, mat=WOOD).move(0, 1.67, 0)
    p.bolt(cx, cz, 0.62, 1.7, BRASS)
    p.chain((cx + 2.95, 4.0, cz + 0.4), (cx + 2.95, 4.0, 13.0), 0.44)
    # crank
    bar(p, (cx, 1.1, cz), (cx - 2.2, 0.5, cz - 2.9), 0.5, 0.3, SILVER)
    lathe(p, [(0.26, 0), (0.32, 0.8), (0.26, 1.6)], RED, PLASTIC, 8).turn(90, "X").move(cx - 2.2, 0.5, cz - 2.9)
    p.printed("poster_pull", 6.5, 6.6, 5.2, -0.05, 2.5, K)
    p.digits(6, 6.6, 2.0, 2.2, -0.03, K)
    p.neon([(-7.3, 0.4), (-7.3, 8.75), (-5.55, 10.72), (2.75, 10.72), (4.5, 8.75), (4.5, 0.4)], GOLD, r=0.15, y=-0.32, glow=6)
    clips(p, [(-7.3, 4.0), (4.5, 4.0), (-1.4, 10.72)], y=-0.2)
    p.stick((-4.6, 3.0, 12.2), (-4.6, 3.0, 9.4), 0.05, INK, 4, PLASTIC)
    p.bulb(-4.6, 9.0, 0.42, GOLD, 3.0, 6)
    speck_box(p, 2.4, 0, 2.4, 1.9, shade(K, 0.95), y=0.4, label="recycle")
    shelf(p, w, 8.2, h)
    return p


# --- storeys -----------------------------------------------------------------------------------------------------------------
def sk_chips():
    """A circuit board stood on end: every chip a floor of flats, the traces between them lit."""
    p = Piece(201)
    w, h = 20, 16
    top = h - 0.9
    p.box(w - 0.5, 7.6, top, shade(GREEN, 0.40), side=shade(GREEN, 0.60), mat=PCB).move(0, 4.5, 0)
    p.sheet(chamfer(w, top, 0.7), GREEN, t=0.7, mat=PCB, scale=0.75, bevel=0.12)
    for s in (-1, 1):
        for z in (0.95, top - 0.75):
            p.band(circle(0.44, 14, s * (w / 2 - 0.95), z), 0.24, "#d8a545", y=-0.03, mat=TIN)
            rivet(p, s * (w / 2 - 0.95), z, 0.30, -0.02, SILVER)
    chip(p, -4.5, 10.75, 8.6, 2.8)
    chip(p, 5.3, 10.75, 6.8, 2.8, d=1.0)
    chip(p, -6.3, 5.9, 5.2, 2.7)
    chip(p, 3.4, 5.9, 11.2, 2.7, d=1.6)
    chip(p, -3.7, 1.0, 11.0, 2.7)
    f = "#7d8496"
    for x, z, ww, g, y in ((-6.9, 11.3, 1.7, GOLD, -1.44), (-4.3, 11.3, 1.7, "#ff9a5a", -1.44), (-1.7, 11.3, 1.7, GOLD, -1.44),
                           (3.9, 11.3, 1.7, ICEW, -1.14), (6.7, 11.3, 1.7, GOLD, -1.14),
                           (-1.2, 6.4, 1.7, GOLD, -1.74), (1.3, 6.4, 1.7, GOLD, -1.74), (3.8, 6.4, 1.7, "#ff9a5a", -1.74),
                           (-8.0, 1.5, 1.6, "#ff9a5a", -1.44), (-5.6, 1.5, 1.6, GOLD, -1.44), (0.6, 1.5, 1.6, ICEW, -1.44)):
        pane(p, x, z, ww, 1.6, g, f, y, f=0.18, sill=False)
    pane(p, -6.1, 6.4, 3.4, 1.6, GOLD, f, -1.44, n=2, f=0.18, sill=False)
    p.printed("chip", 7.0, 7.25, 2.3, -1.78, 0, SOOT)
    p.sheet(rect(1.7, 2.3, -2.6, 1.0), RED, t=0.16, mat=PLASTIC, bevel=0.05).move(0, -1.62, 0)          # somebody's front door
    porthole(p, -2.6, 2.5, 0.34, GOLD, -1.60, SILVER, 10, 0.08)
    p.box(2.6, 1.0, 0.18, SILVER, mat=TIN, bottom=True).move(-2.6, -1.95, 0.85)
    ladder(p, (-1.0, -1.75, 0.0), (-1.0, -1.75, 1.7), 0.8, DULL, 0.6, 0.14)
    capacitor(p, 5.0, 0.35, 1.35, 3.9, NIGHT, -1.1)
    capacitor(p, 8.1, 0.35, 1.15, 3.1, RED, -1.1)
    # traces of light
    p.neon([(9.2, 4.95), (-2.6, 4.95), (-3.0, 5.35), (-3.0, 9.4), (-3.4, 9.8), (-9.2, 9.8)], UV, r=0.10, y=-0.35, glow=7)
    p.neon([(9.2, 9.8), (1.3, 9.8), (0.9, 10.2), (0.9, 14.3)], ICEW, r=0.08, y=-0.35, glow=6)
    for x, z in ((9.2, 4.95), (-9.2, 9.8), (9.2, 9.8)):
        p.sheet(circle(0.32, 8, x, z), "#d8a545", t=0.4, mat=TIN, bevel=0.05).move(0, -0.55, 0)
    fingers(p, w, 8.4, h)
    return p


def sk_pies():
    """Pie tins lip to lip with a glazed ring in between: three saucers to live in."""
    p = Piece(202)
    cy = 5.45
    z = 0.0
    floors = ((8.5, 0.0, UV, GOLD), (7.4, 0.8, GOLD, ICEW), (8.9, -0.5, UV, "#ff9a5a"))
    for i, (r, off, tube, glow) in enumerate(floors):
        m = p.mark()
        lathe(p, [(r * 0.60, 0), (r * 0.78, 0.06), (r * 0.985, 1.55)], "#a3acbe", TIN, 34, 178, 362, flute=0.013)
        lathe(p, [(r * 0.985, 1.55), (r + 0.42, 1.66), (r + 0.50, 1.82), (r + 0.40, 1.96), (r * 0.9, 1.98)], "#c6cdda", TIN, 26, 178, 362)
        lathe(p, [(r * 0.84, 1.9), (r * 0.84, 3.7)], SOOT, PLASTIC, 20, 178, 362)
        glazing(p, r * 0.865, 2.12, 1.45, 11, 192, 348, glow, post="#8089a0", w=0.34)
        lathe(p, [(r * 0.9, 3.62), (r + 0.40, 3.64), (r + 0.50, 3.78), (r + 0.42, 3.94), (r * 0.985, 4.05)], "#c6cdda", TIN, 26, 178, 362)
        lathe(p, [(r * 0.985, 4.05), (r * 0.78, 5.15), (r * 0.60, 5.2)], "#a3acbe", TIN, 34, 178, 362, flute=0.013)
        p.neon([(math.cos(a) * (r + 0.32), math.sin(a) * (r + 0.32), 1.34) for a in [math.radians(186 + 168 * k / 20) for k in range(21)]], tube, r=0.13, glow=7)
        p.group(m).move(off, cy, z)
        z += 5.2
        if i < 2:
            lathe(p, [(4.2, 0), (4.2, 0.62)], DULL, TIN, 18, 180, 360).move(off, cy, z)
            z += 0.62
    lid(p, 5.4, z, "#a3acbe", n=22, x=-0.5, y=cy)
    # a ladder down to the neighbours, a flag
    ladder(p, (6.1, -2.7, 6.3), (6.9, -3.1, 3.4), 1.0, SILVER, 0.7, 0.18)
    return p


def sk_radar():
    """The radar room. Something small and white is coming."""
    p = Piece(203)
    w, h = 20, 15
    top = h - 1.15
    c = (-2.6, 6.9)
    boards(p, w, top, CARDW, 1, holes=[circle(5.3, 36, *c)], back=0, patches=2)
    p.box(w - 0.5, 7.0, top, shade(CARDW, 0.5), side=shade(CARDW, 0.72)).move(0, 4.6, 0)
    p.sheet(circle(6.15, 40, *c), SOOT, t=0.9, mat=PLASTIC, holes=[circle(5.15, 36, *c)], bevel=0.26).move(0, -0.85, 0)
    p.sheet(circle(5.4, 36, *c), "#160d33", t=0, mat=PLASTIC).move(0, 0.25, 0)
    for r, col in ((1.55, UV), (3.10, UV), (4.65, UV)):
        p.band(circle(r, 34, *c), 0.10, shade(col, 0.8), y=0.10, mat=NEON)
    for a in (0, 90):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * 5.1
        p.band([(c[0] - d.x, c[1] - d.y), (c[0] + d.x, c[1] + d.y)], 0.07, shade(UV, 0.6), y=0.12, closed=False, mat=NEON)
    sweep(p, c[0], c[1], 5.1, 38, 128, ICEW, 0.02)
    p.neon([c, (c[0] + math.cos(math.radians(38)) * 5.05, c[1] + math.sin(math.radians(38)) * 5.05)], ICEW, r=0.07, y=-0.02, glow=8)
    for a, r, k in ((70, 3.4, 0.1), (118, 2.3, 0.35), (200, 4.0, 0.6), (305, 2.7, 0.85)):
        dot(p, c[0] + math.cos(math.radians(a)) * r, c[1] + math.sin(math.radians(a)) * r, 0.20, GOLD, 0.05, 5, k)
    p.printed("chalk_plane", c[0] - 2.2, c[1] - 1.7, 1.8, 0.04, -14, "#160d33")
    for i in range(24):
        a = math.tau * i / 24
        p.band([(c[0] + math.cos(a) * 5.42, c[1] + math.sin(a) * 5.42), (c[0] + math.cos(a) * (5.95 if i % 6 == 0 else 5.70), c[1] + math.sin(a) * (5.95 if i % 6 == 0 else 5.70))], 0.12, "#cfd6e2", y=-0.88, closed=False)
    # the desk: dials, knobs, the night shift
    p.sheet(rrect(4.9, 7.6, 0.5, 6.9, 1.3), "#8d96aa", t=0.5, mat=TIN, bevel=0.12).move(0, -0.45, 0)
    p.printed("gauge", 5.8, 7.4, 1.8, -0.48, 0, SILVER)
    p.printed("gauge", 8.0, 7.4, 1.8, -0.48, 25, SILVER)
    for i, col in enumerate((RED, SOOT, SOOT)):
        lathe(p, [(0.52, 0), (0.58, 0.1), (0.50, 0.5), (0.004, 0.55)], col, PLASTIC, 12, flute=0.03).turn(90, "X").move(5.5 + i * 1.4, -0.45, 5.4)
    for i in range(8):
        dot(p, 5.0 + (i % 4) * 1.27, 4.05 - (i // 4) * 0.8, 0.17, (ICEW, GOLD, ICEW, RED, GOLD, ICEW, RED, ICEW)[i], -0.45, 3.5)
    p.box(4.2, 0.8, 0.3, SOOT, mat=PLASTIC, bottom=True).move(6.9, -0.7, 2.0)
    pane(p, 6.9, 10.0, 2.9, 2.2, GOLD, SILVER)
    shelf(p, w, 8.4, h)
    return p


def sweep(p, x, z, r, a0, a1, color, y, n=10, power=0.55):
    """The fading fan of light behind a radar beam. Bright at a0, gone at a1."""
    c = [v * power for v in lin(color)]
    before = p._begin()
    pts = [(x + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, z + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r) for i in range(n + 1)]
    for i in range(n):
        tri = [((x, z), (i + 0.5) / n), (pts[i], i / n), (pts[i + 1], (i + 1) / n)]
        f = p.gm.faces.new([p.gm.verts.new((q[0], y, q[1])) for q, _ in tri])
        f.normal_update()
        look = {v: d for v, (_, d) in zip(f.verts, tri)}
        if f.normal.y > 0:
            f.normal_flip()
        for l in f.loops:
            l[p.gcol] = (c[0], c[1], c[2], 1.0)
            l[p.guv].uv = (0, 0.12 + 0.88 * look[l.vert])
            l[p.gaux].uv = (0.0, 0.5)
    return p._end(before)


def leaf_tuft(p, x, y, z, s, color, n=6, spread=78, seed=0):
    """Long leaves out of one point."""
    r = random.Random(seed)
    for i in range(n):
        a = -spread + 2 * spread * i / (n - 1) + r.uniform(-7, 7)
        l = s * r.uniform(0.8, 1.15) * (1.0 - 0.25 * abs(a) / 90)
        o = [(0, 0), (0.13 * s, l * 0.35), (0.10 * s, l * 0.72), (0, l), (-0.10 * s, l * 0.72), (-0.13 * s, l * 0.35)]
        p.sheet(o, shade(color, r.uniform(0.75, 1.2)), t=0.05, mat=KNIT, bevel=0.0).turn(a, "Y").move(x, y + 0.12 * (i % 3), z)
    return p


def sk_bulb():
    """A light bulb hung in a frame, with a garden in it. The filament is the sun."""
    p = Piece(204)
    w, h = 16, 17.5
    p.slab(w - 0.6, 8.2, 0.95, K, layers=1)
    p._quad((-w / 2 + 0.3, 0.0, 0.98), (w - 0.6, 0, 0), (0, 8.2, 0), DULL, FOIL)
    ztop = h - 1.15
    for y, d in ((7.3, 0.55), (0.6, 1.0)):
        for s in (-1, 1):
            ladder(p, (s * 7.0, 0.95), (s * 7.0, ztop), 1.15, shade(SILVER, d), 0.95, 0.24, y)
        bar(p, (-7.0, y, 1.2), (7.0, y, 1.2), 0.3, 0.3, shade(DULL, d))
    cy, cz, R = 4.4, 7.0, 5.35
    prof = [(R * math.cos(math.radians(a)), cz + R * math.sin(math.radians(a))) for a in (-86, -70, -52, -34, -16, 2, 18, 33, 46)] + [(2.75, 11.9), (2.05, 12.9), (1.75, 13.9)]
    m = p.mark()
    lathe(p, prof, "#54757e", GLASS, 20, 0, 180, flip=True)                          # the far half of the glass, seen from inside
    p.group(m).move(0, cy, 0)
    edge = [(q[0], cy, q[1]) for q in prof]
    p.wire(edge[::-1] + [(-q[0], cy, q[2]) for q in edge], 0.13, "#d9eef4", PLASTIC, k=5)
    # socket and thread
    lathe(p, [(1.70, 13.4), (1.92, 13.6), (1.72, 13.85), (1.92, 14.1), (1.72, 14.35), (1.92, 14.6), (1.70, 14.8)], BRASS, TIN, 16, 180, 360).move(0, cy, 0)
    lathe(p, [(2.15, 14.75), (2.35, 14.95), (2.35, 16.4)], SOOT, PLASTIC, 16, 180, 360).move(0, cy, 0)
    # filament
    for s in (-1, 1):
        p.stick((s * 0.55, cy, 13.4), (s * 1.75, cy, 9.9), 0.07, SILVER, 4, TIN)
    fil = [(-1.75, cy, 9.9)] + [(-1.75 + 3.5 * i / 14, cy, 9.9 + (0.42 if i % 2 else -0.42)) for i in range(1, 14)] + [(1.75, cy, 9.9)]
    p.neon(fil, GOLD, r=0.09, glow=9)
    p.halo(0, 9.7, 4.6, GOLD, cy - 0.6, 18, 0.55)
    # the garden
    fr = math.sqrt(R * R - (cz - 4.3) ** 2) - 0.1
    lathe(p, [(fr * 0.55, 0), (fr * 0.94, 0.75), (fr, 1.1), (0.004, 1.15)], "#4a3324", CORK, 22, 180, 360).move(0, cy, 3.25)
    p.sheet(rect(fr * 1.98, 0.5, 0, 4.0), "#3b7a45", t=0, mat=KNIT).move(0, cy + 0.02, 0)
    leaf_tuft(p, -2.7, cy - 1.4, 4.3, 3.2, "#2f9a5c", 7, 70, 3)
    leaf_tuft(p, 2.9, cy - 1.0, 4.3, 3.7, "#49b36a", 7, 62, 5)
    leaf_tuft(p, 0.4, cy + 1.6, 4.4, 4.3, "#1f7a4e", 6, 48, 8)
    leaf_tuft(p, 1.2, cy - 2.6, 4.2, 1.5, "#7cc46a", 6, 80, 9)
    p.stick((-0.9, cy - 1.6, 4.3), (-0.7, cy - 1.6, 6.9), 0.07, "#2f9a5c", 4, PAPER)
    p.printed("flower_c", -0.7, 7.2, 1.7, cy - 1.7, 8, "#54757e")
    p.printed("flower_a", 3.9, 6.6, 1.2, cy - 1.8, -8, "#54757e")
    p.stick((3.9, cy - 1.5, 4.3), (3.9, cy - 1.5, 6.4), 0.06, "#2f9a5c", 4, PAPER)
    for x, z, q in ((-3.3, 5.2, 0.32), (-2.2, 5.9, 0.30), (-2.9, 6.5, 0.26)):
        p.ball(q, RED, 8, 5, PLASTIC).move(x, cy - 1.9, z)
    # light sliding over the glass
    for a0, a1, k, ww in ((112, 158, 0.86, 0.50), (164, 176, 0.86, 0.42), (-52, -28, 0.90, 0.26)):
        pts = arc(R * k, a0, a1, 7, 0, cz)
        yy = cy - math.sqrt(max(R * R - (R * k) ** 2, 0))
        p.band(pts, ww, "#dcf0f6", y=yy, closed=False, mat=PLASTIC)
    p.neon([(-7.7, 1.3), (-7.7, ztop - 0.4)], UV, r=0.12, y=0.2, glow=7)
    p.neon([(7.7, 1.3), (7.7, ztop - 0.4)], UV, r=0.12, y=0.2, glow=7)
    shelf(p, w, 8.4, h)
    return p


def bottle_rocket(p, x, y, z, s, body="#b9dbe8", fin=RED, cone=RED, seed=1):
    """A drinks bottle, nose down in its youth, nose up now. Stands on z, about 10 s high."""
    m = p.mark()
    lathe(p, [(0.42, 0.55), (0.42, 1.0), (0.55, 1.02), (0.55, 1.2), (0.42, 1.22), (0.55, 1.5), (1.15, 2.25), (1.42, 2.9), (1.45, 3.3)], body, GLASS, 16, 175, 365,
          cols=[SOOT, RED, RED, RED, body, body, body, body])
    lathe(p, [(1.45, 3.3), (1.47, 3.32), (1.47, 6.0), (1.45, 6.02), (1.45, 6.6), (1.38, 6.75), (1.45, 6.9), (1.45, 7.3)], CREAM, PAPER, 16, 175, 365,
          cols=[CREAM, CREAM, CREAM, body, body, body, body])
    lathe(p, [(1.52, 7.25), (1.05, 8.4), (0.5, 9.5), (0.02, 10.3)], cone, PAPER, 16, 175, 365, cols=[cone, CREAM, cone])
    fstar(p, 0.95, 0, 4.66, -1.50, cone, PAPER, 0.16)
    for a in (-10, 190, -66):
        o = [(0, 1.1), (0, 4.0), (1.55, 1.7), (1.95, 0.0), (1.35, 0.35)]
        q = p.mark()
        p.sheet(o[::-1], fin, t=0.14, mat=CARD, bevel=0.0, side_mat=PAPER, back=True).move(0.98, -0.07, 0)
        p.group(q).turn(a, "Z")
    return p.group(m).size(s).move(x, y, z)


def sk_hangar():
    """A drinks can with its doors open. Tomorrow's rocket is inside."""
    p = Piece(205)
    R, h, cy = 7.9, 17.5, 4.4
    m = p.mark()
    a = 30
    out = [(R * 0.95, 0), (R, 0.35), (R, 1.1), (R * 0.985, 1.25), (R * 0.985, 2.3), (R * 0.985, 3.1), (R * 0.985, 13.2), (R * 0.985, 13.9), (R * 0.985, 15.6), (R, 15.8), (R * 0.93, 17.0), (R * 0.95, 17.5)]
    cols = [DULL, SILVER, SILVER, SILVER, CREAM, NIGHT, CREAM, NIGHT, SILVER, SILVER, SILVER]
    for a0, a1 in ((178, 270 - a), (270 + a, 362)):
        lathe(p, out, SILVER, TIN, 11, a0, a1, cols=cols)
    lathe(p, [(R * 0.985, 14.3), (R * 0.985, 15.6), (R, 15.8), (R * 0.93, 17.0), (R * 0.95, 17.5)], SILVER, TIN, 8, 270 - a, 270 + a, cols=[NIGHT, SILVER, SILVER, SILVER])
    lathe(p, [(R * 0.93, 0.35), (R * 0.93, 15.5)], "#3a4058", TIN, 14, 0, 180, flip=True)
    p.group(m).move(0, cy, 0)
    lid(p, R * 0.95, h, SILVER, n=24, y=cy)
    lid(p, R * 0.94, 0.4, "#4a5068", n=22, y=cy)
    x1 = math.sin(math.radians(a)) * R
    y1 = cy - math.cos(math.radians(a)) * R
    p.sheet([(-x1 - 0.5, 0.3), (-x1 + 0.1, 0.3), (-x1 + 0.1, 14.2), (x1 - 0.1, 14.2), (x1 - 0.1, 0.3), (x1 + 0.5, 0.3), (x1 + 0.5, 14.8), (-x1 - 0.5, 14.8)], SOOT, t=0.7, mat=PLASTIC, bevel=0.14).move(0, y1 - 0.25, 0)
    # doors, slid to the sides
    for s in (-1, 1):
        a0 = 270 + s * 45
        q = p.mark()
        lathe(p, [(R + 0.30, 0.0), (R + 0.44, 0.1), (R + 0.44, 13.0), (R + 0.30, 13.1)], SOOT, PLASTIC, 5, a0 - 13, a0 + 13)
        lathe(p, [(R + 0.47, 0.5), (R + 0.47, 2.1)], "#d9a23a", STRIPE, 5, a0 - 13, a0 + 13)
        lathe(p, [(R + 0.47, 11.6), (R + 0.47, 12.6)], SILVER, TIN, 5, a0 - 13, a0 + 13)
        p.group(q).move(0, cy, 0.9)
    p.neon([(-x1 - 0.1, 0.7), (-x1 - 0.1, 14.5), (x1 + 0.1, 14.5), (x1 + 0.1, 0.7)], GOLD, r=0.13, y=y1 - 0.5, glow=7)
    # inside
    bottle_rocket(p, 0, 3.6, 0.7, 1.18, "#9fc6d6", RED, RED)
    for s in (-1, 1):
        ladder(p, (s * 3.3, 0.4), (s * 3.3, 13.6), 0.95, DULL, 0.9, 0.2, 5.2)
        for z in (4.6, 8.8):
            p.box(1.7, 2.0, 0.22, WOODY, mat=WOOD, bottom=True).move(s * 2.75, 3.2, z)
            dot(p, s * 3.2, z + 1.9, 0.2, ICEW, 3.0, 6)
        p.neon([(s * 2.2, 0.9), (s * 2.2, 13.2)], ICEW, r=0.09, y=8.2, glow=8)
    p.printed("patch", 0, 9.4, 3.3, 0, 0, SOOT)
    p.turn(46, "Z").move(math.cos(math.radians(316)) * (R + 0.52), cy + math.sin(math.radians(316)) * (R + 0.52), 0)
    p.digits(7, 0, 9.4, 3.4, 0, SOOT)
    p.turn(-46, "Z").move(math.cos(math.radians(224)) * (R + 0.52), cy + math.sin(math.radians(224)) * (R + 0.52), 0)
    return p


def sk_ladders():
    """Nothing but ladders, planks and somebody camping. You can see right through."""
    p = Piece(206)
    w, h = 17, 16.5
    zt = h - 1.15
    for y, d in ((7.0, 0.5), (0.4, 1.0)):
        for x in (-7.0, 7.0):
            ladder(p, (x, 0.0), (x, zt), 1.6, shade(SILVER, d), 1.0, 0.30, y, RED if d == 1 else None)
        for z in (7.6,):
            p.box(w - 1.2, 1.5, 0.4, shade(WOODY, d), mat=WOOD, bottom=True).move(0, y + (0.4 if d == 1 else 0), z)
    p.box(w - 2.6, 1.8, 0.35, shade(WOODY, 0.8), mat=WOOD, bottom=True).move(0, 3.6, 7.6)
    ladder(p, (-4.9, 0.1), (3.6, 7.6), 1.35, shade(SILVER, 0.92), 0.95, 0.26, -0.5, RED)
    ladder(p, (4.8, 8.0), (-3.8, zt), 1.35, "#c98f4e", 0.95, 0.26, 1.2)
    bar(p, (-6.2, 7.0, 0.4), (6.2, 7.0, 7.4), 0.3, 0.2, shade(DULL, 0.6))
    bar(p, (6.2, 7.0, 8.2), (-6.2, 7.0, zt), 0.3, 0.2, shade(DULL, 0.6))
    # a tent of rescue foil with a lamp in it
    face(p, [(-5.2, 2.4, 8.0), (-1.6, 2.4, 8.0), (-3.4, 2.4, 11.0)], (0, -1, 0), GOLD, WINDOW, [(9.02, 0), (9.98, 0), (9.5, 0.95)])
    face(p, [(-5.9, 0.4, 8.0), (-3.4, 0.4, 11.4), (-3.4, 3.4, 11.4), (-5.9, 3.4, 8.0)], (-1, 0, 1), "#b88a3a", FOIL)
    p.sheet([(-6.0, 8.0), (-4.3, 8.0), (-3.4, 11.4)], "#d3a550", t=0.0, mat=FOIL).move(0, 0.35, 0)
    p.sheet([(-2.5, 8.0), (-0.8, 8.0), (-3.4, 11.4)], "#c1913f", t=0.0, mat=FOIL).move(0, 0.35, 0)
    p.halo(-3.4, 8.9, 2.2, GOLD, 0.1, 12, 0.5)
    # hammock and blanket under it, bucket on a rope
    ham = [(-1.9 + 7.4 * i / 10, 5.6 - 1.7 * 4 * (i / 10) * (1 - i / 10)) for i in range(11)]
    p.strip(ham, 2.2, "#7a3fb8", 0.08, KNIT, y=1.6)
    p.warp(lambda x, y, z: (x, y, z + (y - 2.7) * 0.75))
    p.ball(0.42, "#d9b48f", 9, 6, PAPER).move(-0.7, 1.9, 4.75)          # somebody asleep
    p.strip([(-0.2, 4.35), (1.2, 4.35), (2.6, 4.3), (4.1, 4.7)], 1.3, "#4d78b8", 0.10, TARTAN, y=1.9)
    p.warp(lambda x, y, z: (x, y, z + (y - 2.5) * 0.6 + 0.25))
    for a, b in ((ham[0], (-2.2, 7.5)), (ham[-1], (6.3, 7.4))):
        p.stick((a[0], 2.4, a[1]), (b[0], 2.4, b[1]), 0.06, CREAM, 4, PAPER)
    p.stick((5.0, -0.5, 7.6), (5.0, -0.5, 3.1), 0.05, CREAM, 4, PAPER)
    lathe(p, [(0.55, 0), (0.80, 1.25), (0.86, 1.3)], RED, TIN, 10, 180, 360).move(5.0, -0.5, 1.6)
    p.wire([(4.2, -0.5, 2.9), (4.5, -0.5, 3.5), (5.0, -0.5, 3.7), (5.5, -0.5, 3.5), (5.8, -0.5, 2.9)], 0.05, SILVER, k=4)
    string_lights(p, (-6.8, -0.7, zt - 0.3), (6.8, -0.7, zt - 0.6), 1.7, (GOLD, ICEW, UV), 9, 0.20)
    speck_box(p, 3.0, 8.0, 2.4, 1.9, K, y=0.6, label="stamp_moon", tilt=4)
    p.bulb(-0.6, 6.9, 0.32, GOLD, 0.6, 6)
    p.stick((-0.6, 0.6, 7.6), (-0.6, 0.6, 7.1), 0.04, INK, 4, PLASTIC)
    shelf(p, w, 8.0, h)
    return p


def sk_solar():
    """A bar of chocolate in blue foil, propped up to catch the moonlight. A corner is missing."""
    p = Piece(207)
    w, h = 22, 15
    top = h - 1.15
    boards(p, w - 1.5, top, SOOT, 3, y=2.4, back=6.0, patches=0, mat=CARD)
    for x in (-8.0, -3.2, 1.6, 6.4):
        pane(p, x, 1.0, 2.9, 2.1, (GOLD, "#ff9a5a", GOLD, ICEW)[int((x + 8) / 4.8)], "#6d7488", 2.4)
    m = p.mark()
    cw, ch = 2.86, 2.62
    edge = [(-10.3, 0)] + [(-10.3 + 20.6 * i / 9, (0.0 if i % 9 == 0 else p.rng.uniform(-0.5, 0.1))) for i in range(1, 10)]
    edge += [(10.5, 3.0), (10.2, 6.2), (9.2, 8.3), (7.2, 9.1), (6.2, 11.3), (2.0, 11.6), (-3.0, 11.3), (-8.0, 11.6), (-10.5, 11.4), (-10.6, 6.0)]
    p.sheet(edge, SILVER, t=0.25, mat=FOIL, bevel=0.05, scale=0.8)
    for r_ in range(4):
        for c_ in range(7):
            x, z = (c_ - 3) * cw, 0.42 + r_ * ch * 1.03
            if r_ == 3 and c_ >= 6:
                continue
            choc = (r_ == 3 and c_ == 5) or (r_ == 2 and c_ == 6)
            o = rect(cw - 0.20, ch - 0.18, x, z)
            if r_ == 3 and c_ == 5:
                o = [(x - 1.33, z), (x + 0.6, z), (x + 0.75, z + 0.7), (x + 0.25, z + 1.15), (x + 0.3, z + 1.75), (x - 0.35, z + 2.0), (x - 0.4, z + 2.44), (x - 1.33, z + 2.44)]
            if r_ == 2 and c_ == 6:
                o = [(x - 1.33, z), (x + 1.33, z), (x + 1.33, z + 0.9), (x + 0.75, z + 1.0), (x + 0.55, z + 1.6), (x - 0.1, z + 1.75), (x - 0.25, z + 2.44), (x - 1.33, z + 2.44)]
            p.sheet(o, "#5a3420" if choc else ("#2c3aa0" if (r_ + c_) % 2 else "#34309a"), t=0.62, mat=PLASTIC if choc else FOIL, bevel=0.30, scale=0.6).move(0, -0.62, 0)
            if not choc:
                for k in (-0.55, 0.55):
                    p._quad((x + k - 0.05, -0.65, z + 0.42), (0.10, 0, 0), (0, 0, ch - 1.0), "#aeb8d4", TIN)
    # crumpled wrapper at the open corner
    for q, c in (([(6.0, 8.2), (8.3, 8.1), (9.9, 9.4), (8.6, 10.4), (6.5, 10.9)], SILVER), ([(8.4, 5.3), (10.4, 5.4), (11.6, 7.2), (10.6, 8.4), (9.1, 8.2)], "#c2c9d6")):
        p.sheet(q, c, t=0.0, mat=FOIL).move(0, -0.15, 0)
        for v in p.last:
            v.co.y -= 0.9 * max(0.0, (v.co.x + v.co.z - 15.5) * 0.25)
    p.group(m).turn(-22, "X").move(0, -2.9, 3.9)
    for x in (-8.6, 8.6):
        bar(p, (x, -2.6, 4.4), (x, 2.3, 1.0), 0.4, 0.4, SILVER)
        bar(p, (x, -2.7, 4.2), (x, -2.7, 0), 0.45, 0.45, SILVER)
    p.neon([(-10.2, 3.55), (10.2, 3.55)], UV, r=0.13, y=-2.3, glow=7)
    shelf(p, w - 0.6, 6.6, h, y=2.4)
    return p


def sk_scope():
    """Somebody pushed a telescope through the wall and moved in behind it."""
    p = Piece(208)
    w, h = 18, 15.5
    top = h - 0.9
    c = (1.4, 7.4)
    p.sheet(chamfer(w, top, 0.6), NIGHT, t=0.7, mat=PCB, scale=0.75, holes=[circle(3.6, 28, *c)], bevel=0.12)
    for s in (-1, 1):
        p.box(0.5, 7.6, top, shade(NIGHT, 0.7), mat=PCB).move(s * (w / 2 - 0.3), 4.5, 0)
    p.box(w - 0.6, 0.5, top, "#14142c", mat=PCB).move(0, 8.2, 0)
    p.sheet(circle(4.4, 32, *c), SOOT, t=0.8, mat=PLASTIC, holes=[circle(3.4, 28, *c)], bevel=0.25).move(0, -0.75, 0)
    # the telescope, built upright, then aimed
    m = p.mark()
    lathe(p, [(1.0, -4.2), (1.15, -4.0), (1.15, -2.2), (1.7, -1.8), (1.7, 3.2)], K, CARD, 18, cols=[SOOT, SOOT, BRASS, K], scale=0.7)
    for i in range(3):
        lathe(p, [(1.74, 0), (1.74, 0.34)], shade(K, 0.62), CARD, 18).move(0, 0, -0.6 + i * 1.5)
    lathe(p, [(1.8, 3.0), (2.15, 3.1), (2.15, 7.4), (2.0, 7.5)], SILVER, FOIL, 18)
    lathe(p, [(2.1, 7.2), (2.55, 7.4), (2.55, 10.0), (2.40, 10.1), (2.30, 9.7), (2.28, 8.6)], SOOT, PLASTIC, 20)
    lathe(p, [(2.28, 8.95), (1.6, 9.25), (0.7, 9.42), (0.004, 9.45)], "#4a2fae", GLASS, 20)
    lathe(p, [(2.62, 7.9), (2.62, 8.35)], RED, PLASTIC, 20)
    lathe(p, [(0.42, 1.2), (0.42, 6.2), (0.55, 6.25), (0.55, 6.9)], BRASS, TIN, 8).move(-2.35, 0, 0)          # finder
    p.group(m).turn(56, "Y").turn(-24, "Z").move(c[0] - 0.6, 1.9, c[1] - 0.2)
    ax = Vector((math.sin(math.radians(56)) * math.cos(math.radians(24)), -math.sin(math.radians(56)) * math.sin(math.radians(24)), math.cos(math.radians(56))))
    tip = Vector((c[0] - 0.6, 1.9, c[1] - 0.2)) + ax * 9.6
    p.halo(tip.x + 0.3, tip.z + 0.2, 2.7, UV, tip.y - 0.7, 14, 0.8)
    fstar(p, 0.5, tip.x - 0.2, tip.z + 0.7, tip.y - 0.8, WHITE, PAPER, 0.1, 4, 90, 0.2)
    # fork that carries it
    bar(p, (c[0] + 4.6, -2.6, 9.7), (c[0] + 5.3, 0.0, 5.2), 0.5, 0.5, SILVER)
    bar(p, (c[0] + 5.3, -0.2, 5.4), (c[0] + 5.3, -0.2, 0.2), 0.55, 0.4, SILVER)
    # the wall next to it: star chart, window, a chair on a balcony
    p.printed("star_chart", -5.7, 10.6, 5.0, -0.05, 6, NIGHT)
    pane(p, -5.8, 3.4, 3.2, 2.9, GOLD, CARDW)
    p.box(6.6, 1.8, 0.3, WOODY, mat=WOOD, bottom=True).move(-5.8, -0.9, 2.0)
    rail2(p, -8.9, -2.7, 2.3, -1.65, 1.1, 1.55)
    plant(p, -8.2, 2.3, -0.7, 0.8, RED)
    p.neon([(-8.4, 13.4), (8.4, 13.4)], ICEW, r=0.12, y=-0.35, glow=7)
    clips(p, [(-6.0, 13.4), (0, 13.4), (6.0, 13.4)], y=-0.2)
    for i in range(4):
        dot(p, 6.0 + i * 0.9 - 1.2, 1.0, 0.16, (GOLD, ICEW)[i % 2], -0.05, 4)
    fingers(p, w, 8.4, h, color=NIGHT)
    return p


def sk_ice():
    """An ice-cube tray on its side. Mostly ice. Three tenants, one snowman."""
    p = Piece(209)
    w, h = 21, 14.5
    top = h - 1.15
    blue = "#4d78b8"
    cells = [(-7.35 + 4.9 * i, 0.95 + 4.12 * j) for j in range(3) for i in range(4)]
    o = rrect(w - 0.6, top, 1.1, 0, 0.0, n=4)
    p.sheet(o, blue, t=1.7, mat=PLASTIC, holes=[rrect(4.2, 3.4, 0.75, x, z, n=2) for x, z in cells], bevel=0.26)
    p.box(w - 1.4, 6.0, top - 0.2, shade(blue, 0.5), side=shade(blue, 0.8), mat=PLASTIC).move(0, 5.4, 0)
    tenants = {2: "#ff9a5a", 5: GOLD, 8: GOLD}
    r = random.Random(4)
    for i, (x, z) in enumerate(cells):
        if i in tenants:
            k = r.randint(0, 50)
            p.panel(4.4, 3.6, WINDOW, tenants[i], x, 1.62, z - 0.1, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
            p.box(4.4, 0.7, 0.35, "#dfe9f4", mat=PAPER).move(x, 0.6, z)
        elif i == 3:
            p._quad((x - 2.2, 1.6, z - 0.1), (4.4, 0, 0), (0, 0, 3.6), "#1c2a5c", PLASTIC)
            for q, zz in ((0.85, 0.75), (0.60, 1.95), (0.42, 2.72)):
                p.ball(q, "#d5dcea", 10, 7, PAPER).move(x - 0.2, 0.3, z + zz)
            p.eye(x - 0.34, z + 2.78, 0.10, -0.08, iris="#2c7be0")
            p.eye(x - 0.04, z + 2.78, 0.10, -0.08, iris="#2c7be0")
            p.tube(0.09, 0.55, "#ff8a1f", 5, r2=0.0, mat=PAPER).turn(100, "X").move(x - 0.2, -0.1, z + 2.62)
            p.band([(x - 0.75, z + 2.32), (x - 0.2, z + 2.22), (x + 0.35, z + 2.34)], 0.24, RED, y=-0.28, closed=False, mat=KNIT)
            p.sheet([(x + 0.1, z + 2.3), (x + 0.42, z + 2.28), (x + 0.5, z + 1.6), (x + 0.2, z + 1.55)], RED, t=0, mat=KNIT).move(0, -0.34, 0)
            p.box(4.2, 1.2, 0.3, "#dfe6f2", mat=PAPER).move(x, 0.7, z)
            p.neon([(x - 1.6, z + 3.25), (x + 1.6, z + 3.25)], ICEW, r=0.08, y=0.6, glow=8)
        else:
            c = (ICEW, "#b79bff", ICEW, "#9fd9ff")[i % 4]
            tone = ("#8fc4e6", "#a39ae0", "#a9d6ee", "#86b8ea")[i % 4]
            p._quad((x - 2.2, 1.66, z - 0.1), (4.4, 0, 0), (0, 0, 3.6), "#182452", PLASTIC)
            p.neon([(x - 1.5, z + 2.95), (x + 1.5, z + 2.95)], c, r=0.10, y=1.45, glow=0)
            m = p.mark()
            p.sheet(rrect(3.5, 2.65, 0.55, 0, 0, n=2), tone, t=1.0, mat=GLASS, bevel=0.42)
            p.group(m).turn(r.uniform(-5, 5), "Y").move(x + r.uniform(-0.12, 0.12), 0.15, z + 0.15)
            p.halo(x, z + 1.6, 2.3, c, -0.28, 12, 0.26)
    # frost on top, icicles below the lip
    for i in range(9):
        x = -9.4 + i * 2.35 + r.uniform(-0.5, 0.5)
        l = r.uniform(0.7, 1.9)
        p.tube(0.20, l, "#bfe2f5", 6, r2=0.0, mat=GLASS).turn(180, "X").move(x, -0.75, h - 1.12)
    shelf(p, w, 8.2, h)
    for x, z in cells:
        if (x, z) != cells[3] and r.random() < 0.6:
            sd = r.choice((-1, 1))
            cotton(p, [(x + sd * 1.45, 0.05, z + 0.14, 0.42), (x + sd * 0.80, 0.0, z + 0.08, 0.30)], "#c9cfe0", int(x * 10 + z), 0.05, fine=0.6, fuzz=0)
    return p


def suit(p, x, z, y, s=1.0):
    """A space suit, drying."""
    m = p.mark()
    W = "#d3d7e0"
    p.sheet(smooth([(-0.95, 0), (0.95, 0), (1.05, -1.5), (0.75, -2.2), (-0.75, -2.2), (-1.05, -1.5)][::-1], 1), W, t=0.16, mat=KNIT, bevel=0.04)
    for q in (-1, 1):
        p.sheet(smooth([(q * 0.8, -0.05), (q * 1.25, -0.1), (q * 1.75, -1.75), (q * 1.25, -1.9)][::-q], 1), shade(W, 0.94), t=0.14, mat=KNIT, bevel=0.03).move(0, 0.05, 0)
        p.sheet(smooth([(q * 0.05, -2.1), (q * 0.78, -2.1), (q * 0.85, -4.1), (q * 0.15, -4.1)][::-q], 1), shade(W, 0.97), t=0.14, mat=KNIT, bevel=0.03).move(0, 0.04, 0)
        p.sheet(rrect(0.95, 0.5, 0.2, q * 0.55, -4.55), SOOT, t=0.16, mat=PLASTIC, bevel=0.04)
    p.printed("patch", 0.35, -0.85, 0.8, -0.03, 0, W)
    p.sheet(rrect(0.9, 0.55, 0.1, -0.2, -1.95), "#8d96aa", t=0.2, mat=TIN, bevel=0.05).move(0, -0.12, 0)
    return p.group(m).size(s).move(x, y, z)


def sk_flats():
    """Two floors wrapped in foil. The neighbour's space suit is out to dry."""
    p = Piece(210)
    w, h = 21, 15.5
    top = h - 1.15
    p.box(w - 0.5, 7.4, top, shade(K, 0.34), side=shade(K, 0.74)).move(0, 4.4, 0)                # foil in front, honest cardboard round the corner
    for i in range(3):
        p.sheet(rect(w / 3 - 0.08, top, (i - 1) * w / 3, 0), (SILVER, "#98a1b5", "#b2bac9")[i], t=0.7, mat=FOIL, scale=(0.75, 0.62, 0.7)[i])
    p.box(w + 0.6, 1.9, 0.5, WOODY, mat=WOOD, bottom=True).move(0, -0.8, 6.3)
    p._quad((-w / 2 - 0.3, -1.77, 6.3), (w + 0.6, 0, 0), (0, 0, 0.5), CORE, EDGE, uv=((0, 0), (30, 0), (30, FLUTES), (0, FLUTES)))
    for i, x in enumerate((-7.4, -2.4, 6.9)):
        pane(p, x, 8.3, 2.7, 3.1, (GOLD, "#ff9a5a", ICEW)[i], CARDW)
    p.sheet(rect(2.5, 4.6, 2.6, 6.8), RED, t=0.2, mat=PLASTIC, bevel=0.07).move(0, -0.2, 0)
    porthole(p, 2.6, 9.9, 0.55, GOLD, -0.18, SILVER, 12, 0.14)
    for i, x in enumerate((-7.2, 7.3)):
        pane(p, x, 1.7, 3.2, 3.0, ("#ff9a5a", GOLD)[i], CARDW)
    p.printed("poster_moon", -0.1, 3.1, 4.9, -0.05, 2, SILVER)
    rail2(p, -10.4, 10.4, 6.8, -1.65, 1.15, 2.3)
    a, b = (-10.3, -1.9, 12.9), (10.3, -1.9, 12.9)
    p.cable(a, b, 0.75, 0.05, CREAM, 10)
    zz = lambda x: 12.9 - 0.75 * 4 * ((x + 10.3) / 20.6) * (1 - (x + 10.3) / 20.6)
    suit(p, -4.9, zz(-4.9) + 0.05, -1.95, 1.05)
    for x, c, mt, ww, hh in ((-8.6, NIGHT, KNIT, 1.5, 1.9), (0.2, WHITE, TARTAN, 1.9, 2.2), (5.2, "#7a3fb8", KNIT, 1.3, 1.6)):
        p.sheet([(x - ww / 2, zz(x) - hh), (x + ww / 2, zz(x) - hh * 0.96), (x + ww / 2, zz(x)), (x - ww / 2, zz(x))], c, t=0, mat=mt).move(0, -1.92, 0)
    for x in (7.2, 8.2):
        fstar(p, 0.62, x, zz(x) - 0.75, -1.9, "#c6cdda", FOIL)
    plant(p, 9.6, 6.8, -0.9, 0.9, NIGHT)
    vent(p, 0.1, 0.5, 2.2, 1.0, DULL)
    p.neon([(-w / 2, 5.95), (w / 2, 5.95)], UV, r=0.12, y=-0.4, glow=7)
    shelf(p, w, 8.2, h)
    return p


# --- crowns -------------------------------------------------------------------------------------------------------------------
def aim(p, d):
    """Turns what was built upright (axis +Z) so that it looks along d."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_matrix()
    for v in p.last + p.glast:
        v.co = q @ v.co
    return p


def dish(p, r, deep, color=SILVER, sectors=12, back=True, seed=1, rim=True, ribs=True, foil=0.7):
    """A satellite dish of foil sectors, opening along +Z, its middle at the origin."""
    m = p.mark()
    rr = random.Random(seed)
    prof = [(r * q, deep * q * q) for q in (0.06, 0.30, 0.55, 0.79, 1.0)]
    for i in range(sectors):
        a0, a1 = 360.0 * i / sectors, 360.0 * (i + 1) / sectors
        c = shade(color, rr.choice((0.80, 0.90, 1.0, 1.12)))
        lathe(p, prof, c, FOIL if rr.random() < foil else TIN, 2, a0, a1, flip=True, scale=0.7)
        if ribs:
            a = math.radians(a0)
            for q0, q1 in zip(prof, prof[1:]):
                bar(p, (math.cos(a) * q0[0], math.sin(a) * q0[0], q0[1] + 0.05), (math.cos(a) * q1[0], math.sin(a) * q1[0], q1[1] + 0.05), 0.14, 0.14, shade(color, 0.62))
    if back:
        lathe(p, [(q[0], q[1] - 0.10) for q in prof], shade(color, 0.55), TIN, sectors)
    if rim:
        p.wire([(math.cos(math.tau * i / (sectors * 2)) * r, math.sin(math.tau * i / (sectors * 2)) * r, deep) for i in range(sectors * 2)], r * 0.024 + 0.05, shade(color, 1.2), TIN, True, 5)
    return p.group(m)


def sk_crown_dish():
    """The big ear. It has been listening to the Moon for years; the Moon says hello."""
    p = Piece(221)
    shelf(p, 15, 7.4, 1.0, over=0.5, h=1.0)
    # the operator's tin
    m = p.mark()
    lathe(p, [(3.5, 0), (3.6, 0.2), (3.6, 4.6), (3.75, 4.75), (3.75, 5.1), (3.4, 5.3)], NIGHT, TIN, 20, 178, 362, cols=[SILVER, NIGHT, SILVER, SILVER, SILVER])
    lid(p, 3.4, 5.3, DULL, n=20)
    glazing(p, 3.66, 1.9, 1.7, 5, 212, 292, GOLD, post=SILVER)
    p.group(m).move(-2.6, 4.0, 1.0)
    p.sheet(rrect(1.5, 3.0, 0.2, 5.0, 1.0), RED, t=0.2, mat=PLASTIC, bevel=0.06).move(0, 2.9, 0)
    p.box(4.4, 4, 3.8, CARDW, mat=PAPER).move(5.0, 5.2, 1.0)
    porthole(p, 5.0, 3.1, 0.42, GOLD, 2.86, SILVER, 10, 0.12)
    # yoke
    for s in (-1, 1):
        bar(p, (-2.6 + s * 2.3, 4.4, 6.2), (-2.4 + s * 0.9, 5.2, 11.6), 0.7, 0.8, SILVER)
    lathe(p, [(1.5, 0), (1.5, 1.1)], DULL, TIN, 14).move(-2.6, 4.0, 6.1)
    d = Vector((0.52, -0.66, 0.54)).normalized()
    m = p.mark()
    dish(p, 9.0, 2.9, SILVER, 12, seed=5)
    for i in range(3):
        a = math.tau * (i / 3 + 0.08)
        p.stick((math.cos(a) * 6.8, math.sin(a) * 6.8, 1.7), (0, 0, 7.4), 0.13, DULL, 5, TIN)
    lathe(p, [(0.55, 6.6), (0.95, 7.0), (0.95, 8.0), (0.5, 8.4), (0.01, 8.45)], RED, PLASTIC, 12)
    lathe(p, [(0.05, 6.45), (0.75, 6.75)], UV, NEON, 10, flip=False)
    p.neon([(math.cos(math.tau * i / 30) * 9.05, math.sin(math.tau * i / 30) * 9.05, 3.25) for i in range(30)], ICEW, r=0.12, closed=True, glow=7)
    p.group(m)
    aim(p, d).move(-2.0, 4.9, 12.0)
    f = Vector((-2.0, 4.9, 12.0)) + d * 6.6
    p.halo(f.x, f.z, 3.2, UV, f.y - 0.8, 14, 0.8)
    dot(p, f.x + d.x * 1.9, f.z + d.z * 1.9, 0.22, REDN, f.y + d.y * 1.9, 6)
    p.wire([(1.4, 1.2, 6.8), (3.6, 1.8, 5.0), (4.6, 2.6, 4.8)], 0.12, INK, PLASTIC, k=5)
    antenna(p, 6.4, 4.8, 5.6, 5.0, SILVER)
    return p


def sk_crown_rocket():
    """The launch pad. Cotton steam, lamps, ladders, and nobody quite sure about the direction."""
    p = Piece(222)
    cy = 4.3
    lathe(p, [(8.2, 0), (8.2, 0.35), (7.7, 0.5), (7.7, 1.9), (8.0, 2.0), (8.0, 2.5)], SILVER, TIN, 26, 178, 362, cols=[SILVER, SILVER, SOOT, SILVER, SILVER]).move(0, cy, 0)
    q = p.mark()
    lathe(p, [(7.74, 0.62), (7.74, 1.78)], SOOT, STRIPE, 26, 178, 362)
    p.group(q).move(0, cy, 0)
    lid(p, 8.0, 2.5, "#767f94", FOIL, n=26, y=cy)
    lathe(p, [(3.1, 0), (2.7, 0.9), (2.7, 1.1), (1.9, 1.15)], DULL, TIN, 18).move(0.8, cy - 0.4, 2.5)
    bottle_rocket(p, 0.8, cy - 0.4, 3.2, 1.72, "#8fbfd2", RED, RED)
    for x, y in ((-4.6, 1.8), (-7.0, 1.8), (-5.8, 4.6)):
        bar(p, (x, y, 2.5), (x + (0.35 if x < -6 else -0.35 if x > -5 else 0), y, 21.4), 0.34, 0.34, SILVER)
    for i in range(9):
        z = 3.4 + i * 2.1
        bar(p, (-7.0 + i * 0.04, 1.8, z), (-4.6 - i * 0.04, 1.8, z), 0.24, 0.24, SILVER)
        if i < 8:
            a, b = (-7.0, -4.6) if i % 2 else (-4.6, -7.0)
            bar(p, (a, 1.85, z), (b, 1.85, z + 2.1), 0.2, 0.18, DULL)
            bar(p, (-5.8, 4.6, z), (a, 1.9, z + 1.0), 0.18, 0.18, shade(DULL, 0.7))
        dot(p, -7.05 + i * 0.04, z, 0.17, GOLD, 1.5, 5, i / 9)
    for z, l in ((9.2, 3.0), (15.6, 3.4)):
        bar(p, (-4.8, 2.6, z), (-4.8 + l + 0.6, 2.6, z), 0.5, 0.9, "#c98f4e", WOOD, ends=True)
        rail2(p, -4.6, -4.8 + l, z + 0.2, 2.15, 0.9, 1.5)
    p.wire([(-4.9, 1.8, 13.0), (-3.6, 1.2, 11.6), (-2.2, 1.0, 11.8), (-1.2, 1.4, 12.8)], 0.15, INK, PLASTIC, k=5)
    lid(p, 1.6, 21.4, DULL, n=4, x=-5.8, y=2.8)
    p.bulb(-5.8, 22.2, 0.34, REDN, 2.4, 6)
    cotton(p, [(-2.6, 0.4, 3.3, 1.25), (-0.9, -0.4, 3.1, 1.05), (3.6, 0.2, 3.3, 1.35), (5.2, 0.6, 3.0, 1.0), (1.4, -0.9, 3.0, 0.9), (2.3, 0.2, 3.0, 1.1), (0.1, 0.3, 3.0, 1.1)], "#c4bfd8", 22, 0.04, [(-1.6, -0.6, 3.4, 1.6, GOLD), (2.6, -0.6, 3.4, 1.6, GOLD)], fine=0.85, fuzz=0.55)
    for x in (-1.6, 2.6):
        p.halo(x, 3.5, 2.8, GOLD, -1.4, 12, 0.7)
    p.box(3.0, 2.4, 2.4, K).move(5.6, 1.9, 2.5)
    pane(p, 5.6, 3.0, 1.5, 1.2, GOLD, CARDW, 0.68, sill=False)
    p.neon([(math.cos(a) * 8.12, cy + math.sin(a) * 8.12, 0.42) for a in [math.radians(186 + 168 * k / 20) for k in range(21)]], UV, r=0.12, glow=7)
    return p


def sk_crown_mast():
    """A mast of angle iron with a red lamp, so that the Moon does not bump into it."""
    p = Piece(223)
    p.box(9.5, 6.4, 0.9, K, side=shade(K, 0.7)).move(0, 3.6, 0)
    p.slab(9.6, 6.6, 0.9, K, layers=1, joints=False).move(0, 0.3, 0)
    H = 19.0
    half = lambda z: 3.5 - 2.9 * z / H
    lv = [0.9, 5.6, 9.8, 13.4, 16.4, H]
    for z0, z1 in zip(lv, lv[1:]):
        h0, h1 = half(z0), half(z1)
        for y, k in ((1, 0.55), (-1, 1.0)):
            c = shade(SILVER, k)
            for s in (-1, 1):
                bar(p, (s * h0, 3.6 + y * h0 * 0.8, z0), (s * h1, 3.6 + y * h1 * 0.8, z1), 0.36, 0.36, c)
            bar(p, (-h0, 3.6 + y * h0 * 0.8, z0), (h1, 3.6 + y * h1 * 0.8, z1), 0.20, 0.2, shade(c, 0.86))
            bar(p, (h0, 3.6 + y * h0 * 0.8 + 0.1, z0), (-h1, 3.6 + y * h1 * 0.8 + 0.1, z1), 0.20, 0.2, shade(c, 0.8))
            bar(p, (-h1, 3.6 + y * h1 * 0.8, z1), (h1, 3.6 + y * h1 * 0.8, z1), 0.28, 0.28, c)
        if z1 in (9.8, 16.4):
            p.neon([(-h1 - 0.35, 3.4 - h1 * 0.8, z1 + 0.35), (h1 + 0.35, 3.4 - h1 * 0.8, z1 + 0.35)], UV, r=0.13, glow=8)
    ladder(p, (0.0, 1.6, 1.0), (0.0, 2.9, H), 0.9, DULL, 1.1, 0.16)
    # the watchman's box, half way up
    m = p.mark()
    p.box(3.2, 2.6, 2.8, RED, mat=TIN, bottom=True).move(0, 0, 0)
    p.box(3.8, 3.2, 0.3, SILVER, mat=TIN, bottom=True).move(0, 0, 2.8)
    pane(p, 0, 0.8, 1.9, 1.3, GOLD, CARDW, -1.32, sill=False)
    p.group(m).move(2.6, 1.3, 9.9)
    # arms with drums and a windsock
    bar(p, (-4.6, 2.6, 14.6), (3.8, 2.6, 14.6), 0.34, 0.34, SILVER, ends=True)
    for x, r in ((-4.2, 1.15), (3.4, 0.85)):
        lathe(p, [(r, 0), (r * 1.05, 0.12), (r, 1.0), (0.01, 1.05)], CARDW, PLASTIC, 14).turn(90, "X").move(x, 2.4, 14.6)
    p.wire([(1.0, 2.6, 17.6), (4.4, 2.4, 17.7)], 0.08, SILVER, k=4)
    q = p.mark()
    lathe(p, [(0.75, 0), (0.62, 0.9), (0.62, 0.92), (0.5, 1.8), (0.5, 1.82), (0.36, 2.8)], RED, KNIT, 9, cols=[RED, CREAM, CREAM, RED, RED])
    p.group(q).turn(98, "Y").move(4.4, 2.4, 17.7)
    p.stick((0, 3.6, H), (0, 3.6, H + 3.4), 0.18, SILVER, 6, TIN, r2=0.10)
    p.bulb(0, H + 3.8, 0.55, REDN, 3.4, 7)
    for s in (-1, 1):
        p.stick((s * 0.7, 3.4, H - 0.6), (s * 8.4, 2.4, 0.4), 0.05, SILVER, 4, TIN)
        lathe(p, [(0.8, 0), (0.6, 0.7)], DULL, TIN, 8).move(s * 8.4, 2.4, 0)
        for i in range(3):
            t = 0.25 + i * 0.22
            x, y, z = s * (0.7 + 7.7 * t), 3.4 - t, (H - 0.6) * (1 - t) + 0.4 * t
            p.poly([(x - 0.5, y, z), (x + 0.5, y, z), (x, y, z - 1.1)], (RED, CREAM, NIGHT)[i], PAPER)
    return p


def sk_crown_mobile():
    """A mobile for somebody very large who could not sleep."""
    p = Piece(224)
    m = p.mark()
    p.box(6.4, 5.2, 4.0, K, side=shade(K, 0.75)).move(-6.6, 3.6, 0)
    p.sheet(rect(6.4, 4.0, -6.6, 0), K, t=0.5).move(0, 0.55, 0)
    p.printed("fragile", -6.6, 2.4, 1.7, 0.5, -3, K)
    p.sheet(circle(0.95, 14, -4.6, 0.95), DULL, t=0.2, mat=TIN, bevel=0.06).move(0, 0.4, 0)
    p.group(m)
    arcp = [(-6.6, 3.0, 4.0), (-6.9, 3.0, 9.0), (-6.4, 3.0, 14.0), (-4.6, 3.0, 18.6), (-1.6, 3.0, 21.2), (1.4, 3.0, 21.6), (2.6, 3.0, 20.6), (2.5, 3.0, 19.6)]
    p.wire(arcp, 0.34, COPPER, TIN, k=7, r2=0.20)
    lathe(p, [(0.9, 0), (0.7, 0.5), (0.45, 1.3)], SILVER, TIN, 12).move(-6.6, 3.0, 4.0)
    y = 2.6
    string(p, (2.5, y + 0.3, 19.7), (2.5, y, 17.4))
    bar(p, (-5.4, y, 16.3), (10.2, y, 18.4), 0.34, 0.26, WOODY, WOOD, ends=True)
    string(p, (-5.2, y, 16.3), (-5.2, y, 13.0))
    string(p, (10.0, y, 18.3), (10.0, y, 14.6))
    bar(p, (-9.4, y, 13.6), (-1.6, y, 12.2), 0.28, 0.22, WOODY, WOOD, ends=True)
    bar(p, (6.0, y, 14.1), (12.6, y, 14.9), 0.28, 0.22, WOODY, WOOD, ends=True)
    for x, z0, z1, r, c, mt in ((-9.2, 13.5, 10.6, 1.35, SILVER, FOIL), (-1.8, 12.2, 8.4, 2.3, "#c6cdda", FOIL), (2.3, 17.3, 13.2, 2.7, SILVER, FOIL),
                                (6.2, 14.1, 9.6, 1.7, "#8f7fd0", FOIL), (12.3, 14.8, 11.3, 1.5, "#c6cdda", FOIL)):
        string(p, (x, y, z0), (x, y, z1 + r * 0.95))
        fstar(p, r, x, z1, y, c, mt, 0.26, a0=90 + (x % 7) - 3)
    # one of them is lit, and there is a little paper moon, asleep
    pts = star(2.55, 1.15, 5, 9.2, 5.6, math.radians(96))
    p.neon(pts, GOLD, r=0.14, y=y - 0.1, closed=True, glow=7)          # never white round a small thing: that is what power-ups look like
    fstar(p, 1.9, 9.2, 5.6, y + 0.3, "#5a3fb0", FOIL, 0.2, a0=96)
    string(p, (9.0, y, 14.4), (9.1, y, 8.1))
    cres = arc(2.0, 60, 300, 14, 0, 0) + arc(1.75, 285, 75, 12, 0.85, 0)
    p.sheet([(q[0] + 2.4, q[1] + 6.2) for q in cres], "#c9c4d8", t=0.3, mat=PAPER, bevel=0.1).move(0, y - 0.2, 0)
    p.stick((2.3, y + 0.2, 11.2), (1.9, y, 8.1), 0.05, CREAM, 4, PAPER)
    p.band(arc(0.28, 200, 340, 6, 1.0, 6.45), 0.09, INK, y=y - 0.23, closed=False)
    p.neon([(-9.7, 0.35), (-3.5, 0.35)], UV, r=0.12, y=0.3, glow=7)
    return p


def _strings(seed, hang_, lit):
    """Tonight's stars, hung out to dry. hang_ = (x, z of the lowest star, [radius, metres up to the next, ...])."""
    p = Piece(seed)
    r = random.Random(seed)
    cols = (SILVER, "#c6cdda", "#8f7fd0", "#d8b45a", SILVER, "#7fb0c8")
    k = 0
    for x, z, q in hang_:
        y = r.uniform(-1.0, 1.4)
        string(p, (x, y, z), (x + r.uniform(-0.4, 0.4), y, 58.0), 0.06, "#b9b4cf")
        for i in range(0, len(q), 2):
            a = 90 + r.uniform(-16, 16)
            fstar(p, q[i], x, z, y - 0.12, cols[k % 6], FOIL, 0.26, a0=a)
            if k in lit:
                p.neon(star(q[i] * 1.28, q[i] * 0.60, 5, x, z, math.radians(a)), lit[k], r=0.10, y=y - 0.05, closed=True, glow=8)
            elif k % 3 == 1:
                p.ball(0.20, GOLD, 6, 4, NEON).move(x, y - 0.12, z - q[i] * 1.25)
                p.halo(x, z - q[i] * 1.25, 1.7, GOLD, y - 0.5, 10, 0.6)
            k += 1
            if i + 1 < len(q):
                z += q[i + 1]
    return p


def sk_strings_a():
    return _strings(227, ((-8.2, 6.0, (1.5, 9.0, 0.8, 12.0, 1.1)), (-3.9, 14.0, (0.9, 7.0, 1.9)), (0.4, 0.0, (2.2, 10.0, 0.9, 8.0, 1.3)), (4.6, 9.5, (1.1, 11.0, 0.8)), (8.8, 4.0, (0.8, 8.0, 1.7, 13.0, 0.9))), {5: UV, 11: GOLD})


def sk_strings_b():
    return _strings(228, ((-6.0, 2.0, (1.0, 8.0, 1.8, 14.0, 0.8)), (-1.2, 8.0, (1.4, 12.0, 0.9)), (3.6, 0.0, (0.8, 6.5, 1.1, 9.0, 2.1)), (7.4, 11.0, (1.6, 9.0, 0.8))), {1: UV, 7: GOLD})


def pinhole(p, c, d, r, color, glow=3.2):
    """A round hole with light behind it, lying on a curved wall."""
    d = Vector(d).normalized()
    s = d.cross(Vector((0, 0, 1))).normalized()
    u = s.cross(d)
    c = Vector(c) + d * 0.04
    ph = p.rng.random()
    vs = [p.bm.verts.new(c + (s * math.cos(math.tau * i / 6) + u * math.sin(math.tau * i / 6)) * r) for i in range(6)]
    f = p._face(vs, color, NEON, [(0, 0)] * 6)
    f.normal_update()
    if f.normal.dot(d) < 0:
        f.normal_flip()
    for l in f.loops:
        l[p.aux].uv = (ph, 0.5)
    if glow:
        p.halo(c.x, c.z, r * glow, color, c.y - 0.25, n=7, phase=ph)
    return p


def sk_crown_colander():
    """The planetarium: a colander upside down. The stars are the holes."""
    p = Piece(225)
    cy, R = 7.1, 9.4
    lathe(p, [(9.6, 0), (9.6, 1.1), (10.3, 1.25), (10.3, 1.9), (9.8, 2.0)], K, CARD, 30, 178, 362, cols=[SOOT, SILVER, SILVER, SILVER]).move(0, cy, 0)
    prof = [(R * math.cos(math.radians(a)) + 0.2, 2.0 + R * 1.02 * math.sin(math.radians(a))) for a in (0, 12, 25, 38, 51, 64, 76, 86)] + [(0.01, 2.0 + R * 1.025)]
    lathe(p, prof, SILVER, TIN, 30, 178, 362, cols=[SILVER, shade(SILVER, 0.94), SILVER, shade(SILVER, 0.96), SILVER, shade(SILVER, 0.95), SILVER, SILVER]).move(0, cy, 0)
    for lat, n, off in ((14, 17, 0), (24, 16, 0.5), (45, 12, 0), (55, 10, 0.5), (66, 7, 0)):
        for i in range(n):
            a = math.radians(188 + 164 * (i + 0.5 * (off > 0) * 1.0) / (n - 0.5))
            d = Vector((math.cos(a) * math.cos(math.radians(lat)), math.sin(a) * math.cos(math.radians(lat)), math.sin(math.radians(lat))))
            if lat < 30 and abs(d.x + 0.02) < 0.24:
                continue
            c = Vector((d.x * R + d.x * 0.2, cy + d.y * R + d.y * 0.2, 2.0 + d.z * R * 1.02))
            pinhole(p, c, d, 0.36 if lat != 66 else 0.30, GOLD if (i * 7 + lat) % 5 else ICEW, 2.6)
    # rolled rim, handles, a hatch between the holes
    for s in (-1, 1):
        p.wire([(s * 9.4, cy - 1.8, 3.0), (s * 11.4, cy - 2.2, 3.4), (s * 12.0, cy - 2.0, 4.6), (s * 11.2, cy - 1.6, 5.7), (s * 9.0, cy - 1.4, 5.6)], 0.34, DULL, TIN, k=6)
    a = math.radians(270)
    p.sheet(dome_door(3.0, 4.6), SOOT, t=0.9, mat=PLASTIC, bevel=0.2).move(0, cy - R - 0.55, 1.2)
    p.panel(1.9, 3.1, WINDOW, GOLD, 0, cy - R - 0.62, 1.6, ((3, 0), (4, 0), (4, 1), (3, 1)))
    p.neon([(-1.25, 1.4), (-1.25, 4.2), (-0.9, 5.0), (0, 5.35), (0.9, 5.0), (1.25, 4.2), (1.25, 1.4)], ICEW, r=0.09, y=cy - R - 0.8, glow=7)
    p.slab(4.2, 1.2, 0.6, K, layers=1, joints=False).move(0, cy - R - 1.6, 0.0)
    p.neon([(math.cos(t) * 10.42, cy + math.sin(t) * 10.42, 1.58) for t in [math.radians(186 + 168 * k / 26) for k in range(27)]], UV, r=0.14, glow=7)
    p.stick((0, cy, 2.0 + R), (0, cy, 14.6), 0.16, SILVER, 6, TIN)
    fstar(p, 1.5, 0, 15.6, cy - 0.2, "#d5a64a", FOIL, 0.25)
    return p


def dome_door(w, h):
    """Outline of a door with a round top."""
    r = w / 2
    return [(-r, 0), (r, 0), (r, h - r)] + arc(r, 0, 180, 10, 0, h - r)[1:-1] + [(-r, h - r)]


def sk_sign():
    """The name of the place, on a hook."""
    p = Piece(226)
    y = 1.6
    for x, d in ((-10.6, 1.0), (-8.6, 0.8)):
        ladder(p, (x, y + 1.2, 0), (x + 0.4, y + 1.2, 19.4), 1.2, shade(SILVER, d), 1.1, 0.26)
    # jib
    bar(p, (-12.4, y + 0.6, 18.2), (12.6, y + 0.6, 18.2), 0.5, 0.5, SILVER, ends=True)
    bar(p, (-9.6, y + 0.6, 20.6), (8.8, y + 0.6, 19.8), 0.4, 0.4, SILVER)
    n = 9
    for i in range(n):
        xa, xb = -11.0 + i * 2.5, -9.75 + i * 2.5
        z = 20.55 - i * 0.09
        bar(p, (xa, y + 0.6, 18.2), (xb, y + 0.6, z), 0.24, 0.24, DULL)
        bar(p, (xb, y + 0.6, z), (xb + 1.25, y + 0.6, 18.2), 0.24, 0.24, DULL)
    lathe(p, [(1.5, 0), (1.5, 2.2)], K, CARD, 14).move(-11.4, y + 0.4, 15.9)
    # the hook block
    p.chain((1.0, y, 13.4), (1.0, y, 18.0), 0.36)
    hook = [(1.0, 13.6), (1.0, 12.6), (2.0, 11.9), (2.2, 10.8), (1.4, 9.9), (0.2, 10.0), (-0.3, 10.8)]
    # the board
    w = 23.4
    m = p.mark()
    p.sheet(chamfer(w, 6.6, 0.9, 0, 0), shade(NIGHT, 0.75), t=0.9, mat=PCB, bevel=0.2)
    p.box(w - 1.2, 1.2, 6.0, shade(NIGHT, 0.4), mat=PCB, bottom=True).move(0, 1.4, 0.3)
    p.sheet(chamfer(w - 1.0, 5.6, 0.7, 0, 0.5), "#191a36", t=0.0, mat=PCB, scale=0.6).move(0, -0.03, 0)
    letters = "SKYHOOK"
    p.neon_text(letters, 10.6, ICEW, 0.0, -0.45, 1.42, r=0.15, font="Bungee-Regular", glow=6.0, res=1, solid=False)
    m2 = p.mark()
    marquee(p, chamfer(w - 0.7, 5.9, 0.8, 0, 0.35), GOLD, 1.5, 0.17, -0.1, 4.2)
    p.group(m2)
    p.group(m).move(0, y - 0.3, 4.6)
    p.wire([(0.6 + math.cos(math.tau * i / 14) * 0.95, y - 0.1, 11.75 + math.sin(math.tau * i / 14) * 0.95) for i in range(14)], 0.17, SILVER, TIN, True, 6)
    for x in (-9.0, 9.0):
        p.chain((x, y + 0.2, 11.0), (x, y + 0.2, 18.0), 0.30)
        p.bolt(x, 10.6, 0.36, y - 0.35, SILVER)
    p.wire([(q[0], y - 0.1, q[1] + 1.4) for q in hook], 0.42, RED, PLASTIC, k=8, r2=0.24)
    p.box(1.5, 1.0, 1.5, RED, mat=PLASTIC, bottom=True).move(1.0, y, 14.6)
    p.bulb(12.4, 19.0, 0.36, REDN, y + 0.4, 6)
    fstar(p, 1.0, 11.2, 2.6, y, SILVER)
    string(p, (11.2, y, 4.8), (11.2, y, 3.5))
    fstar(p, 0.7, -10.9, 2.9, y - 0.1, "#8f7fd0")
    string(p, (-10.9, y, 4.8), (-10.9, y, 3.5))
    return p


# --- along the street ----------------------------------------------------------------------------------------------------
def sk_lamp():
    """A baking case on a bent rod."""
    p = Piece(241)
    lathe(p, [(1.05, 0), (1.10, 0.14), (0.85, 0.30), (0.40, 0.42), (0.34, 1.1)], SILVER, TIN, 14)
    p.wire([(0, 0, 0.9), (0, 0, 4.2), (0.05, 0, 5.8), (0.55, 0, 7.0), (1.5, -0.2, 7.5), (2.4, -0.4, 7.2), (2.6, -0.5, 6.7)], 0.17, SILVER, k=7, r2=0.12)
    lathe(p, [(1.45, 0), (0.62, 1.05), (0.30, 1.15), (0.26, 1.4)], "#6b55b8", FOIL, 24, flute=0.05).move(2.6, -0.5, 5.4)
    p.ball(0.52, GOLD, 10, 6, NEON).move(2.6, -0.5, 5.45)
    p.halo(2.6, 5.3, 2.7, GOLD, -1.2, 16, 0.9)
    lathe(p, [(0.24, 0), (0.24, 0.5)], RED, PLASTIC, 8).move(0, 0, 3.2)
    p.neon([(math.cos(math.tau * i / 12) * 0.32, math.sin(math.tau * i / 12) * 0.32, 4.4) for i in range(12)], UV, r=0.07, closed=True, glow=8)
    p.poly([(0.17, -0.05, 6.0), (1.35, -0.05, 5.65), (0.17, -0.05, 5.2)], RED, PAPER)
    return p


def sk_coinscope():
    """Look at the Moon: one button."""
    p = Piece(242)
    p.box(3.4, 2.2, 0.5, K, side=shade(K, 0.7)).move(0, 0, 0)
    p.slab(3.6, 2.4, 0.5, K, layers=1, joints=False).move(0, -1.25, 0)
    lathe(p, [(0.62, 0), (0.62, 0.2), (0.34, 0.5), (0.30, 2.0), (0.5, 2.2), (0.5, 2.5)], RED, PLASTIC, 12).move(0, 0, 0.5)
    p.printed("button", 0, 1.95, 0.62, -0.36, 0, RED)
    m = p.mark()
    lathe(p, [(0.46, -1.7), (0.52, -1.6), (0.52, -1.1), (0.78, -0.8), (0.86, 0.9), (1.02, 1.0), (1.02, 1.7), (0.86, 1.72)], SILVER, TIN, 14, cols=[SOOT, SOOT, SILVER, SILVER, SILVER, RED, RED])
    lathe(p, [(0.86, 1.6), (0.4, 1.72), (0.01, 1.76)], "#5a44c0", GLASS, 14)
    p.group(m).turn(58, "Y").turn(-20, "Z").move(0.1, 0, 3.7)
    bar(p, (0, -0.55, 2.6), (0.02, -1.02, 3.75), 0.62, 0.16, SOOT, PLASTIC)
    p.bolt(0.02, 3.78, 0.26, -1.08, BRASS)
    p.box(1.1, 0.8, 0.5, shade(K, 0.8), bottom=False).move(-2.4, 0.1, 0)
    p.halo(1.8, 4.7, 1.0, UV, -1.0, 10, 0.7)
    return p


def sk_startree():
    """Grows on foil, flowers all winter."""
    p = Piece(243)
    lathe(p, [(1.0, 0), (1.05, 0.12), (1.05, 1.75), (1.12, 1.85), (1.0, 1.9)], RED, TIN, 16, cols=[SILVER, RED, SILVER, SILVER])
    p.sheet(rect(1.3, 1.1, 0, 0.42), CREAM, t=0, mat=PAPER).move(0, -1.09, 0)
    p.printed("soup", 0, 0.98, 1.0, -1.12, 0, CREAM)
    lid(p, 1.0, 1.75, "#4a3324", CORK, 14)
    trunk = [(0, 0, 1.7), (0.15, 0, 3.0), (-0.1, 0, 4.2), (0.1, 0, 5.4), (0.0, 0, 6.6)]
    p.wire(trunk, 0.24, COPPER, k=6, r2=0.10)
    r = random.Random(12)
    for i, (bx, bz, ex, ez) in enumerate(((0.1, 3.0, -2.0, 4.1), (0.0, 3.5, 2.1, 4.6), (-0.1, 4.2, -1.8, 5.7), (0.0, 4.7, 1.7, 6.2), (0.05, 5.6, -0.7, 7.1), (0.0, 6.4, 0.8, 7.5))):
        p.wire([(bx, 0, bz), ((bx + ex) / 2, -0.1, (bz + ez) / 2 - 0.15), (ex, -0.2, ez)], 0.10, COPPER, k=5, r2=0.05)
        fstar(p, r.uniform(0.85, 1.12), ex, ez, -0.3 - 0.05 * i, (SILVER, "#7a62d8", "#4fa08c")[i % 3], FOIL, 0.24, a0=90 + r.uniform(-20, 20))
        fstar(p, r.uniform(0.5, 0.7), (bx + ex) / 2, (bz + ez) / 2 + 0.25, -0.22 - 0.05 * i, ("#4fa08c", SILVER, "#7a62d8")[i % 3], FOIL, 0.24, a0=90 + r.uniform(-20, 20))
    for x, z in ((-1.1, 3.5), (1.3, 5.2), (0.2, 6.2)):
        p.bulb(x, z, 0.17, GOLD, -0.5, 5)
    return p


def sk_stall():
    """Stars, by the piece or by the bag."""
    p = Piece(244)
    p.box(5.0, 1.8, 1.9, NIGHT, mat=PCB, side=shade(NIGHT, 0.7)).move(0, 0.1, 0.8)
    p.sheet(rect(5.0, 1.9, 0, 0.8), "#6b55b8", t=0.12, mat=PLASTIC, bevel=0.04).move(0, -0.95, 0)
    p.text("STARS", 1.15, CREAM, 0.10, "Shrikhand-Regular", 0, -1.02, 1.72, res=1, mat=PAPER)
    for x in (-1.7, 1.7):
        p.sheet(circle(0.78, 16, x, 0.78), SOOT, t=0.24, mat=PLASTIC, bevel=0.06).move(0, -1.24, 0)
        p.sheet(circle(0.52, 12, x, 0.78), SILVER, t=0.10, mat=TIN, bevel=0.04).move(0, -1.32, 0)
        rivet(p, x, 0.78, 0.18, -1.33, RED)
    p.box(5.6, 2.3, 0.2, WOODY, mat=WOOD, bottom=True).move(0, 0, 2.7)
    for x in (-2.5, 2.5):
        bar(p, (x, -0.8, 2.8), (x, -0.8, 5.4), 0.16, 0.16, SILVER)
        bar(p, (x, 0.8, 2.8), (x, 0.8, 5.9), 0.16, 0.16, shade(SILVER, 0.7))
    n = 7
    for i in range(n):
        a, b = -3.0 + 6.0 * i / n, -3.0 + 6.0 * (i + 1) / n
        c = SILVER if i % 2 == 0 else "#5a44c0"
        p._quad((a, -1.3, 5.2), (b - a, 0, 0), (0, 2.3, 0.9), c, FOIL)
        p.sheet([(b, 5.22), (a, 5.22), (a, 4.75), ((a + b) / 2, 4.45), (b, 4.75)], c, t=0, mat=FOIL).move(0, -1.32, 0)
    for s in (-1, 1):
        p.poly([(s * 3.0, -1.3, 5.2), (s * 3.0, 1.0, 6.1), (s * 3.0, 1.0, 5.2)], shade(SILVER, 0.6), FOIL, both=True)
    p.panel(4.6, 2.3, PULSE, "#d98a1e", 0, 0.86, 3.0, "unit")
    for x, z, r, c in ((-1.9, 3.9, 0.45, SILVER), (-0.9, 3.7, 0.55, "#7a62d8"), (0.2, 3.95, 0.45, SILVER), (1.2, 3.65, 0.6, "#4fa08c"), (2.0, 4.0, 0.4, SILVER)):
        string(p, (x, -0.75, z + r * 0.9), (x, -0.75, 5.2), 0.03)
        fstar(p, r, x, z, -0.8, c, FOIL)
    lathe(p, [(0.42, 0), (0.55, 0.5)], CREAM, PAPER, 8).move(-1.4, -0.4, 2.9)
    for i, (x, z) in enumerate(((-1.55, 3.5), (-1.2, 3.55), (-1.4, 3.7))):
        fstar(p, 0.26, x, z, -0.7 - i * 0.04, SILVER, FOIL)
    p.halo(0, 4.0, 2.6, GOLD, -1.1, 14, 0.35)
    return p


def sk_warn():
    """LOW FLYING LETTERS."""
    p = Piece(245)
    lathe(p, [(0.95, 0), (0.95, 0.35), (0.5, 0.5)], SOOT, PLASTIC, 10)
    ladder(p, (0, 0, 0.3), (0, 0, 3.4), 0.7, SILVER, 0.7, 0.14)
    m = p.mark()
    p.sheet(rrect(3.4, 3.4, 0.3, 0, 0), CARDW, t=0.22, mat=PAPER, bevel=0.07)
    p.printed("warning", 0, 1.7, 3.0, -0.03, 0, CARDW)
    for s in (-1, 1):
        p.box(0.7, 0.5, 0.6, SOOT, mat=PLASTIC, bottom=True).move(s * 1.05, 0.1, 3.4)
        p.ball(0.42, "#ff7a1f", 10, 5, NEON).move(s * 1.05, 0.0, 4.25)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.aux].uv = (2.0 + 0.5 * (s > 0), 0.5)
        p.halo(s * 1.05, 4.25, 1.7, "#ff7a1f", -0.5, 12, phase=2.0 + 0.5 * (s > 0))
    p.group(m).turn(3, "Y").move(0, -0.3, 2.9)
    return p


def sk_matches():
    """North Star safety matches, and a rocket in a bottle for after dark."""
    p = Piece(246)
    m = p.mark()
    p.box(3.9, 1.5, 2.85, K, side=shade(K, 0.6)).move(0, 0.9, 0)
    p.sheet(rect(3.9, 2.85), "#c9a263", t=0.10, bevel=0.03, side_mat=PAPER)
    p.printed("matchbox", 0, 1.42, 2.75, -0.03, 0, "#c9a263")
    p._quad((-1.95, 0.15, 2.87), (3.9, 0, 0), (0, 1.5, 0), "#5a3b2a", CORK)
    p.group(m).turn(-3, "Y").move(-1.3, 0, 0.1)
    for i, (x, a) in enumerate(((-2.4, -14), (-1.7, 6), (-0.8, 17))):
        q = p.mark()
        p.box(0.22, 0.22, 3.2, "#e6c48a", mat=WOOD).move(0, 0, 0)
        p.ball(0.26, RED, 8, 6, PLASTIC, squash=1.4).move(0, 0, 3.3)
        p.group(q).turn(a, "Y").move(x, 0.8, 1.4)
    lathe(p, [(0.72, 0), (0.78, 0.1), (0.78, 1.7), (0.35, 2.4), (0.32, 2.9), (0.40, 3.0)], "#4d8a72", GLASS, 14).move(2.0, 0, 0)
    q = p.mark()
    p.stick((0, 0, 0), (0, 0, 4.6), 0.06, "#e6c48a", 5, WOOD)
    lathe(p, [(0.36, 3.2), (0.36, 5.2), (0.44, 5.2), (0.01, 6.1)], RED, PAPER, 10, cols=["#6b55b8", RED, RED])
    fstar(p, 0.26, 0, 4.3, -0.40, CREAM, PAPER, 0.1)
    p.group(q).turn(9, "Y").move(1.8, 0, 1.4)
    p.bulb(0.55, 3.35, 0.15, GOLD, -0.2, 6)
    return p


# --- what moves ------------------------------------------------------------------------------------------------------------
def wheel(p, x, z, r, y=-0.95, color=SOOT):
    """Bottle-top wheel."""
    p.sheet(cog(r, 12, r * 0.07, x, z), color, t=0.4, mat=PLASTIC, bevel=0.07).move(0, y, 0)
    p.sheet(circle(r * 0.62, 12, x, z), SILVER, t=0.08, mat=TIN, bevel=0.03).move(0, y - 0.06, 0)
    p.sheet(star(r * 0.36, r * 0.17, 5, x, z), RED, t=0.05, mat=PLASTIC, bevel=0.0).move(0, y - 0.11, 0)
    return p


def sk_buggy():
    """Moon buggy: sardine tin, four caps, one umbrella."""
    p = Piece(261)
    p.sheet(rrect(5.0, 0.95, 0.35, 0, 0.85), "#98a2b6", t=1.7, mat=TIN, bevel=0.10).move(0, -0.85, 0)
    p._quad((-2.4, -0.8, 1.82), (4.8, 0, 0), (0, 1.6, 0), SOOT, PLASTIC)
    for x in (-1.6, 1.6):
        wheel(p, x, 0.75, 0.75)
        p.box(1.7, 0.7, 0.12, RED, mat=PLASTIC, bottom=True).move(x, -0.95, 1.60)
    for x, c in ((-0.9, RED), (0.35, RED)):
        p.sheet(rrect(0.8, 1.2, 0.2, x - 0.35, 1.8), c, t=1.1, mat=PLASTIC, bevel=0.08).move(0, -0.55, 0)
    # driver: a bulb for a head
    p.ball(0.52, "#dfe3ea", 10, 7, KNIT, squash=1.15).move(0.55, 0, 2.45)
    p.ball(0.46, "#7f97a8", 12, 8, GLASS).move(0.6, 0, 3.3)
    p.wire([(math.cos(math.tau * i / 10) * 0.40 + 0.58, math.sin(math.tau * i / 10) * 0.40, 2.92) for i in range(10)], 0.08, SILVER, closed=True, k=5)
    p.wire([(1.0, -0.3, 2.6), (1.5, -0.3, 2.35), (1.95, -0.2, 2.5)], 0.11, "#dfe3ea", KNIT, k=5)
    p.wire([(2.0, 0, 1.8), (1.95, 0, 2.5)], 0.06, SOOT, PLASTIC, k=4)
    m = p.mark()
    dish(p, 0.95, 0.35, SILVER, 8, seed=2, ribs=False)
    p.group(m)
    aim(p, (0.4, -0.7, 0.6)).move(-1.9, 0, 3.6)
    p.stick((-1.9, 0.1, 1.8), (-1.9, 0.1, 3.5), 0.08, SILVER, 5, TIN)
    p.ball(0.16, UV, 6, 4, NEON).move(-1.72, -0.35, 3.85)
    dot(p, 2.55, 1.35, 0.17, GOLD, -0.3, 7)
    p.halo(3.1, 1.3, 1.3, GOLD, -0.5, 10, 0.6)
    p.stick((-2.3, 0.2, 1.8), (-2.55, 0.2, 4.6), 0.05, SILVER, 4, TIN)
    p.poly([(-2.54, 0.2, 4.6), (-3.5, 0.2, 4.3), (-2.52, 0.2, 4.0)], "#6b55b8", PAPER)
    return p


def sk_van():
    """Moon milk, delivered before dawn."""
    p = Piece(262)
    body = [(-3.0, 0.6), (2.9, 0.6), (3.0, 1.9), (2.5, 2.2), (1.9, 3.3), (1.5, 3.55), (-2.8, 3.55), (-3.0, 3.3)]
    p.sheet(body, "#5b74b4", t=2.0, mat=PLASTIC, bevel=0.14).move(0, -1.0, 0)
    p._quad((-2.9, -1.0, 3.57), (4.4, 0, 0), (0, 2.0, 0), "#7d94cc", PLASTIC)
    p.sheet([(-2.8, 0.75), (2.75, 0.75), (2.8, 1.35), (-2.8, 1.35)], CARDW, t=0, mat=PAPER).move(0, -1.03, 0)
    for x in (-1.75, 1.75):
        wheel(p, x, 0.62, 0.62, -1.2)
    p.panel(1.15, 0.95, WINDOW, GOLD, 1.35, -1.04, 2.05, ((5, 0), (6, 0), (6, 1), (5, 1)))
    p.printed("milk", -1.35, 2.35, 1.7, -1.05, -4, "#5b74b4")
    # the bottle on the roof
    lathe(p, [(0.62, 0), (0.66, 0.1), (0.66, 1.3), (0.32, 1.95), (0.30, 2.25), (0.38, 2.3), (0.38, 2.55), (0.01, 2.6)], "#d7dce8", PLASTIC, 12, cols=["#d7dce8"] * 5 + [RED, RED]).move(-0.9, 0, 3.55)
    dot(p, 3.0, 1.45, 0.17, GOLD, -0.6, 7)
    p.halo(3.6, 1.4, 1.4, GOLD, -0.8, 10, 0.6)
    dot(p, -3.02, 1.45, 0.13, REDN, -0.7, 5)
    p.box(6.2, 2.1, 0.22, SOOT, mat=PLASTIC, bottom=True).move(0, 0, 0.42)
    return p


def sk_sat():
    """A satellite that forgot which way is out."""
    p = Piece(263)
    lathe(p, [(0.7, -1.3), (0.95, -1.15), (0.95, 1.15), (0.7, 1.3)], RED, TIN, 14, cols=[SILVER, RED, SILVER])
    lid(p, 0.7, 1.3, SILVER, n=14)
    p.printed("patch", 0, 0, 1.2, -0.99, 0, RED)
    for s in (-1, 1):
        bar(p, (s * 0.9, 0, 0), (s * 1.6, 0, 0), 0.2, 0.2, SILVER)
        m = p.mark()
        p.sheet(rect(2.9, 1.7, 0, -0.85), SILVER, t=0.12, mat=FOIL, bevel=0.04)
        for i in range(3):
            for j in range(2):
                p.sheet(rect(0.84, 0.74, (i - 1) * 0.94, -0.79 + j * 0.84), "#2c3aa0" if (i + j) % 2 else "#34309a", t=0.10, mat=FOIL, bevel=0.04).move(0, -0.10, 0)
        p.group(m).turn(-20, "X").move(s * 3.05, 0, 0)
    m = p.mark()
    dish(p, 0.9, 0.32, SILVER, 8, seed=3, ribs=False)
    p.group(m)
    aim(p, (0.35, -0.8, 0.45)).move(0.35, -0.4, 1.85)
    p.stick((0, 0, 1.3), (0.35, -0.3, 1.8), 0.08, SILVER, 5, TIN)
    p.stick((-0.4, 0, 1.3), (-0.7, 0, 2.6), 0.04, SILVER, 4, TIN)
    p.bulb(-0.7, 2.7, 0.13, REDN, 0, 7)
    p.ball(0.15, UV, 6, 4, NEON).move(0.55, -0.85, 2.1)
    lathe(p, [(0.35, -1.7), (0.55, -1.3)], SOOT, PLASTIC, 10)
    p.halo(0, -1.8, 1.0, ICEW, -0.3, 10, 0.5)
    return p


NEON_POWER = 20.0
PROPS = [
    ("sk_deck_a", sk_deck_a, 0.75), ("sk_deck_b", sk_deck_b, 0.75), ("sk_deck_c", sk_deck_c, 0.75),
    ("sk_cloud_a", sk_cloud_a, 0.55), ("sk_cloud_b", sk_cloud_b, 0.6), ("sk_cloud_c", sk_cloud_c, 0.8),
    ("sk_airlock", sk_airlock, 1.0), ("sk_sardine", sk_sardine, 1.0), ("sk_reel", sk_reel, 1.0),
    ("sk_chips", sk_chips, 1.0), ("sk_pies", sk_pies, 0.9), ("sk_radar", sk_radar, 1.0), ("sk_bulb", sk_bulb, 1.0), ("sk_hangar", sk_hangar, 0.9),
    ("sk_ladders", sk_ladders, 0.8), ("sk_solar", sk_solar, 0.9), ("sk_scope", sk_scope, 0.9), ("sk_ice", sk_ice, 1.0), ("sk_flats", sk_flats, 1.0),
    ("sk_crown_dish", sk_crown_dish, 0.8), ("sk_crown_rocket", sk_crown_rocket, 0.8), ("sk_crown_mast", sk_crown_mast, 0.7), ("sk_crown_mobile", sk_crown_mobile, 0.8),
    ("sk_crown_colander", sk_crown_colander, 0.8), ("sk_sign", sk_sign, 0.8),
    ("sk_lamp", sk_lamp, 1.3), ("sk_coinscope", sk_coinscope, 1.3), ("sk_startree", sk_startree, 1.3), ("sk_stall", sk_stall, 1.3), ("sk_warn", sk_warn, 1.3), ("sk_matches", sk_matches, 1.3),
    ("sk_buggy", sk_buggy, 1.4), ("sk_van", sk_van, 1.4), ("sk_sat", sk_sat, 1.4),
    ("sk_strings_a", sk_strings_a, 0.8), ("sk_strings_b", sk_strings_b, 0.8),
]
AIRBORNE = ("sk_deck_a", "sk_deck_b", "sk_deck_c", "sk_cloud_a", "sk_cloud_b", "sk_cloud_c", "sk_sat", "sk_strings_a", "sk_strings_b")
