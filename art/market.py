"""World 3, Night Market: a street kitchen stacked up to the clouds. Tins, noodle cups, takeaway boxes, chopsticks, lanterns."""
from parts import *

# boards: lacquer-red card, rice-cream card, soy-brown card, bamboo, jade enamel, tin
LACQ, OX, RICE, STRAW, SOY, TEA = "#c03a24", "#7c211a", "#e6cb92", "#c9a366", "#43271b", "#74492c"
JADE, PINE, BAMB, HONEY, TINC, TIND = "#2f9f7e", "#1c5f4d", "#dcab5c", "#bb8439", "#b3b6b6", "#7f8284"
# light: hot red, amber, jade
HOT, AMB, MINT = "#ff3018", "#ffa024", "#24ff9a"
EMBER = "#ff5a14"


# --- shaping -------------------------------------------------------------------------------------------------------
def lathe(p, prof, n=24, color=TINC, mat=TIN, a0=0.0, a1=360.0, crease=40.0, scale=1.0, blend=False, stripes=None, smooth_=True, phase=None):
    """Turned like a pot. prof = [(r, z, colour, material), ...] from the foot up the outside, over the rim, down the inside;
    colour and material (optional) belong to the band that starts there. blend: colours flow from ring to ring (for light)."""
    bm = p.bm
    before = p._begin()
    full = abs(a1 - a0) > 359.9
    m = n if full else n + 1
    ang = [math.radians(a0 + (a1 - a0) * (i + (0.5 if full else 0.0)) / n) for i in range(m)]
    big = max(q[0] for q in prof)
    step = math.radians(a1 - a0) * big / n
    rows, run = [], [0.0]
    for q in prof:
        rows.append([bm.verts.new((0, 0, q[1]))] if q[0] < 1e-4 else [bm.verts.new((math.cos(a) * q[0], math.sin(a) * q[0], q[1])) for a in ang])
    for a, b in zip(prof, prof[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def at(k, i, d):
        return prof[k][i] if len(prof[k]) > i and prof[k][i] is not None else d
    phase = p.rng.random() if phase is None else phase
    for k in range(len(prof) - 1):
        if prof[k][:2] == prof[k + 1][:2] or (prof[k][0] < 1e-4 and prof[k + 1][0] < 1e-4):
            continue                                       # a joint: the next band has its own colour
        mt = at(k, 3, mat)
        ca = lin(at(k, 2, color))
        cb = lin(at(k + 1, 2, color)) if blend and mt in EMIT and at(k + 1, 3, mat) == mt or (blend and mt == mat and k + 2 < len(prof) and prof[k + 1][:2] != prof[k + 2][:2]) else ca
        s = scale / METRES.get(mt, 1.0) * (0.5 if mt == TIN and big > 1.5 else 1.0)      # big tins: a coarser brush, or it blurs from afar
        A, B = rows[k], rows[k + 1]
        for i in range(n):
            j = (i + 1) % m
            if len(A) == 1:
                q = ((A[0], 0, i + 0.5), (B[j], 1, i + 1), (B[i], 1, i))
            elif len(B) == 1:
                q = ((A[i], 0, i), (A[j], 0, i + 1), (B[0], 1, i + 0.5))
            else:
                q = ((A[i], 0, i), (A[j], 0, i + 1), (B[j], 1, i + 1), (B[i], 1, i))
            f = bm.faces.new([v[0] for v in q])
            f.smooth = smooth_
            f[p.edge] = 2 if mt in OWN_LIGHT else 0
            sc = lin(stripes[i % len(stripes)]) if stripes else None
            for l, v in zip(f.loops, q):
                c = sc or (cb if v[1] else ca)
                l[p.col] = (c[0], c[1], c[2], mt / 32.0)
                l[p.uv].uv = (v[2] * step * s, run[k + v[1]] * s)
                if mt in EMIT:
                    l[p.aux].uv = (phase, 0.5)
    for k in range(1, len(prof) - 1):
        a, b = Vector((prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1])), Vector((prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1]))
        if len(rows[k]) > 1 and a.length > 1e-6 and b.length > 1e-6 and math.degrees(a.angle(b)) > crease:
            for i in range(n):
                e = bm.edges.get((rows[k][i], rows[k][(i + 1) % m]))
                if e:
                    e.smooth = False
    return p._end(before)


def ext(p, prof, x0, x1, color=TINC, mat=TIN, crease=35.0, scale=1.0, ends=True, turned=False):
    """A length of something: prof = [(y, z, colour, material), ...] from its foot up the front and over the top, drawn from x0 to x1."""
    bm = p.bm
    before = p._begin()
    L = [bm.verts.new((x0, q[0], q[1])) for q in prof]
    R = [bm.verts.new((x1, q[0], q[1])) for q in prof]
    run = 0.0
    for k in range(len(prof) - 1):
        c = lin(prof[k][2] if len(prof[k]) > 2 and prof[k][2] else color)
        mt = prof[k][3] if len(prof[k]) > 3 else mat
        s = scale / METRES.get(mt, 1.0) * (0.5 if mt == TIN else 1.0)
        l = math.hypot(prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1])
        f = bm.faces.new((L[k], R[k], R[k + 1], L[k + 1]))
        f.smooth = True
        f[p.edge] = 0
        for lo, q in zip(f.loops, ((x0, run), (x1, run), (x1, run + l), (x0, run + l))):
            lo[p.col] = (c[0], c[1], c[2], mt / 32.0)
            lo[p.uv].uv = (q[1] * s, q[0] * s) if turned else (q[0] * s, q[1] * s)
        run += l
    for k in range(1, len(prof) - 1):
        a, b = Vector((prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1])), Vector((prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1]))
        if a.length > 1e-6 and b.length > 1e-6 and math.degrees(a.angle(b)) > crease:
            e = bm.edges.get((L[k], R[k]))
            if e:
                e.smooth = False
    if ends:
        for vs, x in ((L, x0), (R[::-1], x1)):
            f = bm.faces.new([bm.verts.new(v.co) for v in vs])
            p._paint((f,), shade(color, 0.85), mat, scale)
    return p._end(before)


def worm(p, pts, rad, color=LACQ, mat=KNIT, k=10, cols=None, scale=1.0, caps=True, blend=False):
    """A knitted, rubber or paper tube along 3D points, rad = thickness at each. cols: one colour per length, repeated."""
    bm = p.bm
    before = p._begin()
    P = [Vector(q) for q in pts]
    n = len(P)
    tang = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 1, 0))
    big = max(rad)
    rows, run = [], [0.0]
    for i, (q, d) in enumerate(zip(P, tang)):
        s = d.cross(ref)
        s = s.normalized() if s.length > 0.05 else Vector((1, 0, 0))
        u = s.cross(d).normalized()
        ref = u
        rows.append([bm.verts.new(q + (u * math.cos(math.tau * j / k) + s * math.sin(math.tau * j / k)) * max(rad[i], 0.002)) for j in range(k)])
        if i:
            run.append(run[-1] + (P[i] - P[i - 1]).length)
    sc = scale / METRES.get(mat, 1.0)
    phase = p.rng.random()
    for i in range(n - 1):
        ca = lin((cols[i % len(cols)]) if cols else color)
        cb = lin((cols[(i + 1) % len(cols)]) if cols else color) if blend else ca
        for j in range(k):
            m = (j + 1) % k
            q = ((rows[i][j], j, i), (rows[i][m], j + 1, i), (rows[i + 1][m], j + 1, i + 1), (rows[i + 1][j], j, i + 1))
            f = bm.faces.new([v[0] for v in q])
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - (P[i] + P[i + 1]) / 2) < 0:
                f.normal_flip()
            f.smooth = True
            f[p.edge] = 2 if mat in OWN_LIGHT else 0
            at = {v[0]: v for v in q}
            for l in f.loops:
                v = at[l.vert]
                c = cb if v[2] > i else ca
                l[p.col] = (c[0], c[1], c[2], mat / 32.0)
                l[p.uv].uv = (v[1] * math.tau * big / k * sc, run[v[2]] * sc)
                if mat in EMIT:
                    l[p.aux].uv = (phase, 0.5)
    if caps:
        for ring, d, i in ((rows[0], -tang[0], 0), (rows[-1], tang[-1], -1)):
            if rad[i] > 0.02:
                f = bm.faces.new(ring)
                f.normal_update()
                if f.normal.dot(d) < 0:
                    f.normal_flip()
                p._paint((f,), (cols[0 if i == 0 else (n - 2) % len(cols)]) if cols else color, mat, scale)
    return p._end(before)


def wrapped(p, name, x, y, z, r, h, mid=-90.0, w=None, r2=None, n=8, on=RICE, out=0.05):
    """A print glued around a tin or a cup. z is its middle; r and r2 the radius at its lower and upper edge."""
    before = p._begin()
    u0, v0, u1, v1, asp = DECALS[name]
    w = h * asp if w is None else w
    r2 = r if r2 is None else r2
    half = w / (r + r2)
    P = []
    for i in range(n + 1):
        a = math.radians(mid) - half + 2 * half * i / n
        P.append([p.bm.verts.new((x + math.cos(a) * (q + out), y + math.sin(a) * (q + out), z + s * h / 2)) for q, s in ((r, -1), (r2, 1))])
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        p._face((P[i][0], P[i + 1][0], P[i + 1][1], P[i][1]), on, PRINT, ((a, v0), (b, v0), (b, v1), (a, v1))).smooth = True
    return p._end(before)


def soft(p):
    """Round off the last thing added: its sides are shaded as one curve, its lids stay flat."""
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = len(f.verts) <= 4
    return p


# --- the market's own hardware ---------------------------------------------------------------------------------------
def chop(p, a, b, r=0.32, r2=None, color=BAMB, tip=None, n=6, tip_at=0.80):
    """A chopstick from a to b, grain along it, thin end first. tip: colour of its lacquered end."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    r2 = r if r2 is None else r2
    at = [(0.0, color)] + ([(tip_at, shade(STRAW, 1.1)), (tip_at + 0.025, tip)] if tip else []) + [(1.0, tip or color)]
    before = p._begin()
    rows = [[p.bm.verts.new(a + q @ Vector((math.cos(math.tau * (i + 0.5) / n) * (r + (r2 - r) * u), math.sin(math.tau * (i + 0.5) / n) * (r + (r2 - r) * u), L * u))) for i in range(n)] for u, _ in at]
    s = 0.9 / METRES[WOOD]
    v0 = 0.02 + 0.333 * p.rng.randint(0, 2)
    o = p.rng.random()
    for k in range(len(at) - 1):
        c = lin(at[k][1])
        mt = PLASTIC if (tip and k > 0) else WOOD
        for i in range(n):
            j = (i + 1) % n
            f = p.bm.faces.new((rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]))
            f.smooth = True
            f[p.edge] = 0
            for l, (u, w) in zip(f.loops, ((at[k][0], i), (at[k][0], i + 1), (at[k + 1][0], i + 1), (at[k + 1][0], i))):
                l[p.col] = (c[0], c[1], c[2], mt / 32.0)
                l[p.uv].uv = (o + u * L * s, v0 + min(0.29, math.tau * max(r, r2) * s) * w / n)
    f = p.bm.faces.new([p.bm.verts.new(v.co) for v in rows[-1]])
    p._paint((f,), shade(tip or color, 1.1), PLASTIC if tip else WOOD, 1.0)
    return p._end(before)


def lash(p, x, y, z, r=0.45, h=0.55, color=LACQ, axis="Z", n=6):
    """String wound round a joint."""
    soft(p.tube(r, h, color, n, mat=KNIT, open_=True, scale=1.6, axis=axis))
    return p.move(x if axis != "X" else x - h / 2, y if axis != "Y" else y + h / 2, z - h / 2 if axis == "Z" else z)


def paperlight(col, f, warm=0.0):
    """Lamp light through tissue paper: f how bright, warm how close the bulb is. Darker means deeper, never muddy."""
    c = lin(col)
    top = max(c)
    red, green = c[0] == top, c[1] == top
    g = c[1]
    c = [k * (f ** 0.60 if k == top else f ** 1.5) for k in c]
    c[1] += (0.21 * (1 - g) ** 2 + 0.62 * g) * warm if red else 0.0
    c[2] += (0.016 + 0.14 * g) * warm if red else 0.0
    c[0] += 0.34 * warm if green else 0.0
    return "#%02x%02x%02x" % tuple(int(255 * min(1.0, max(0.0, 1.055 * max(q, 0.0031) ** (1 / 2.4) - 0.055))) for q in c)


def lantern(p, x, z, r=0.8, col=HOT, y=-1.4, h=None, n=None, pleats=None, glow=2.5, shape=0.80, wire=0.0, tassel=True, deep=0.24, cap_=SOY, mat=PULSE):
    """A tissue-paper lantern, pleated like a concertina, lit from inside. (x, z) is its middle. It breathes with the beat."""
    h = r * 1.7 if h is None else h
    n = n or (7 if r < 0.62 else (9 if r < 1.4 else (12 if r < 2.0 else 16)))
    pleats = pleats or (2 if r < 0.62 else (3 if r < 1.4 else (4 if r < 2.0 else 7)))
    m = p.mark()
    k = pleats * 2
    prof = []
    for i in range(k + 1):
        u = i / k * 2 - 1
        body = math.sqrt(max(1 - (abs(u) * shape) ** 2.4, 0.05))
        rr = r * body * (1.0 if i % 2 else 1.0 - min(deep, 1.0 * h / k / r))
        warm = max(0.0, 1.0 - ((u + 0.16) * 1.20) ** 2)
        prof.append((rr, u * h / 2, paperlight(col, (0.20 + 0.80 * warm) * (1.0 if i % 2 else 0.58), warm * warm * (1.0 if i % 2 else 0.45))))
    q, e = prof[0][0], h * 0.09
    lathe(p, [(q * 0.90, -h / 2 - e, cap_, PLASTIC), (q, -h / 2, cap_, PLASTIC)] + prof + [(q, h / 2, cap_, PLASTIC), (q * 0.78, h / 2 + e, cap_, PLASTIC)], n, col, mat, blend=True, smooth_=False)
    if tassel:
        p._quad((-r * 0.09, 0, -h / 2 - e - r * 0.85), (r * 0.18, 0, 0), (0, 0, r * 0.85), shade(col, 0.75), KNIT, 1.5)
    if wire:
        p._quad((-0.05, 0, h * 0.55), (0.10, 0, 0), (0, 0, h * 0.04 + wire), SOY, PLASTIC)
    p.halo(0, -h * 0.05, r * glow, col, -r * 0.6, 12 if r > 1.4 else 7, 0.85)
    return p.group(m).move(x, y, z)


def line(p, a, b, sag, n=8, w=0.10, color=SOY):
    """A hanging wire, flat: thin enough that nobody can tell."""
    A, B = Vector(a), Vector(b)
    before = p._begin()
    pts = [A.lerp(B, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    vs = [(p.bm.verts.new(q - Vector((0, 0, w / 2))), p.bm.verts.new(q + Vector((0, 0, w / 2)))) for q in pts]
    fs = []
    for u, v in zip(vs, vs[1:]):
        f = p.bm.faces.new((u[0], v[0], v[1], u[1]))
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        fs.append(f)
    p._paint(fs, color, PLASTIC)
    return p._end(before)


def garland(p, a, b, sag, n=6, r=0.42, cols=(HOT, AMB), wire=SOY, glow=2.6):
    """Little lanterns along a wire."""
    m = p.mark()
    line(p, a, b, sag, n + 1, 0.10, wire)
    A, B = Vector(a), Vector(b)
    for i in range(n):
        t = (i + 1) / (n + 1)
        q = A.lerp(B, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        lantern(p, q.x, q.z - r * 1.15, r, cols[i % len(cols)], q.y, tassel=False, glow=glow)
    return p.group(m)


def bcap(p, x, z, r=0.9, color=LACQ, y=0.0, n=16, top=None):
    """A bottle cap seen from above, crimped edge towards the board."""
    k = r * 0.30
    m = p.mark()
    rows = [(r, 0.0), (r * 0.80, k), (r * 0.66, k * 1.12), (r * 0.60, k * 0.95), (0.0, k * 0.95)]
    vs = []
    for q, d in rows:
        if q == 0:
            vs.append([p.bm.verts.new((x, y - d, z))])
        else:
            vs.append([p.bm.verts.new((x + math.cos(math.tau * i / n) * q * (0.91 if (q == r and i % 2) else 1.0), y - d, z + math.sin(math.tau * i / n) * q * (0.91 if (q == r and i % 2) else 1.0))) for i in range(n)])
    for j in range(len(vs) - 1):
        fs = []
        for i in range(n):
            o = (i + 1) % n
            f = p.bm.faces.new((vs[j][i], vs[j][o], vs[j + 1][0]) if len(vs[j + 1]) == 1 else (vs[j][i], vs[j][o], vs[j + 1][o], vs[j + 1][i]))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            f.smooth = j == 1
            fs.append(f)
        p._paint(fs, (top or shade(color, 1.15)) if j == 3 else (color if j else shade(color, 0.86)), PLASTIC, 1.0)
    return p.group(m)


def mcap(p, x, z, r, color, y=0.0, n=9):
    """The same, plain enough to use by the hundred."""
    fs = []
    c = p.bm.verts.new((x, y - r * 0.26, z))
    a = [p.bm.verts.new((x + math.cos(math.tau * i / n) * r * 0.72, y - r * 0.24, z + math.sin(math.tau * i / n) * r * 0.72)) for i in range(n)]
    b = [p.bm.verts.new((x + math.cos(math.tau * i / n) * r, y - 0.01, z + math.sin(math.tau * i / n) * r)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        fs += [p.bm.faces.new((c, a[i], a[j])), p.bm.faces.new((a[i], b[i], b[j], a[j]))]
    for f in fs:
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    p._paint(fs[0::2], shade(color, 1.12), PLASTIC)
    p._paint(fs[1::2], shade(color, 0.90), PLASTIC)
    return p


def card(p, w, d, z, color=LACQ, over=0.9, h=LEDGE, y=0.0, x=0.0, layers=2, flute=None, frame=0.15):
    """The market's floors: corrugated board, lacquered. z is its top. Same size as a ledge()."""
    m = p.mark()
    W, D = w + over * 1.6, d + over
    n = max(1, round(W / 13))
    fc = flute or mix(CORE, color, 0.30)
    face = shade(color, 1.05)
    f = min(frame, h * 0.13)
    if n > 1:
        p._quad((-W / 2, 0.4, 0), (W, 0, 0), (0, 0, h), shade(color, 0.12), CARD)
    for i in range(n):
        x0, x1 = -W / 2 + W * i / n + (0.05 if i else 0), -W / 2 + W * (i + 1) / n - (0.05 if i < n - 1 else 0)
        p._quad((x0, 0, h - f), (x1 - x0, 0, 0), (0, 0, f), face, PAPER)
        p._quad((x0, 0, 0), (x1 - x0, 0, 0), (0, 0, f), shade(face, 0.8), PAPER)
        for a in (x0, x1 - f * 1.3):
            p._quad((a, 0, f), (f * 1.3, 0, 0), (0, 0, h - 2 * f), shade(face, 0.9), PAPER)
        k = FLUTES / ((h - 2 * f) / layers)
        o, rv = p.rng.random(), p.rng.randint(0, 5) * FLUTES
        a, b = x0 + f * 1.3, x1 - f * 1.3
        p._quad((a, 0.06, f), (b - a, 0, 0), (0, 0, h - 2 * f), fc, EDGE, uv=((o + a * k, rv), (o + b * k, rv), (o + b * k, rv + layers * FLUTES), (o + a * k, rv + layers * FLUTES)))
    p._quad((-W / 2, 0, h), (W, 0, 0), (0, D, 0), shade(color, 1.1), CARD)
    p._quad((-W / 2, D, 0), (W, 0, 0), (0, -D, 0), shade(color, 0.7), CARD)
    k = FLUTES / (h / layers)
    for s in (-1, 1):
        p._quad((W / 2, 0, 0) if s > 0 else (-W / 2, D, 0), (0, D * s, 0), (0, 0, h), fc, EDGE, uv=((0, 0), (D * k, 0), (D * k, layers * FLUTES), (0, layers * FLUTES)))
    return p.group(m).move(x, y - over, z - h)


def tray(p, w, d, z, color=TINC, over=0.9, h=1.3, y=0.0, x=0.0, band=None):
    """A floor made of a tin tray: rolled rim, sunken front, a painted band if you like."""
    W, D = w + over * 1.6, d + over
    m = p.mark()
    ext(p, [(0.35, 0.0), (0.05, 0.05), (0.0, 0.20), (0.22, 0.34, band or shade(color, 0.92), PLASTIC if band else TIN), (0.22, h - 0.42), (0.0, h - 0.30), (-0.06, h - 0.14), (0.06, h - 0.01), (0.30, h), (D, h)], -W / 2, W / 2, color, TIN, crease=70, ends=False)
    for s in (-1, 1):
        p._quad((W / 2, 0.22, 0) if s > 0 else (-W / 2, D, 0), (0, (D - 0.22) * s, 0), (0, 0, h), shade(color, 0.8), TIN)
    p._quad((-W / 2, D, 0.0), (W, 0, 0), (0, -(D - 0.35), 0), shade(color, 0.45), TIN)
    return p.group(m).move(x, y - over, z - h)


def raft(p, w, d, z, color=BAMB, over=0.9, h=1.0, y=0.0, x=0.0, n=None, tie=LACQ):
    """A floor of chopsticks lashed side by side: a row of round ends."""
    W = w + over * 1.6
    n = n or round(W / 0.90)
    s = W / n
    m = p.mark()
    r = s * 0.51
    p._quad((-W / 2, 0.55, 0.06), (W, 0, 0), (0, 0, h - 0.12), shade(color, 0.16), WOOD)
    for i in range(n):
        q = p.rng.uniform(-0.22, 0.22)
        c = shade(color, p.rng.uniform(0.84, 1.08))
        cx = -W / 2 + s * (i + 0.5)
        ring = circle(r, 6, cx, h / 2, a0=0.52, sq=h / s)
        f = p.bm.faces.new([p.bm.verts.new((a, q, b)) for a, b in ring])
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        p._paint((f,), shade(c, 1.16), WOOD, 0.6)
        inn = p.bm.faces.new([p.bm.verts.new((cx + (a - cx) * 0.42, q - 0.02, h / 2 + (b - h / 2) * 0.42)) for a, b in ring])
        inn.normal_update()
        if inn.normal.y > 0:
            inn.normal_flip()
        p._paint((inn,), (LACQ if i % 7 == 3 else shade(c, 0.62)), PAPER)
        for j in range(6):
            a, b = ring[j], ring[(j + 1) % 6]
            if abs(a[0] - b[0]) < r * 0.2:
                continue                                   # where they touch
            g = p._quad((a[0], q, a[1]), (0, 0.75, 0), (b[0] - a[0], 0, b[1] - a[1]), c, WOOD, 0.8)
            g.normal_update()
            if g.normal.z * ((a[1] + b[1]) / 2 - h / 2) < 0:
                g.normal_flip()
    p._quad((-W / 2, 0.3, h * 0.93), (W, 0, 0), (0, d + over - 0.3, 0), shade(color, 0.92), WOOD, 0.8)
    p._quad((-W / 2, d + over, h * 0.08), (W, 0, 0), (0, -(d + over - 0.3), 0), shade(color, 0.4), WOOD, 0.8)
    for sx in (-1, 1):
        p._quad((W / 2, 0.3, 0.05) if sx > 0 else (-W / 2, d + over, 0.05), (0, (d + over - 0.3) * sx, 0), (0, 0, h * 0.9), shade(color, 0.75), WOOD, 0.8)
    return p.group(m).move(x, y - over, z - h)


def rail_(p, x0, x1, z, y=0.0, h=1.15, step=1.5, color=BAMB):
    """Railing: thin sticks between two rods."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        p.stick((x, y, z), (x, y, z + h), 0.075, shade(color, 0.85), 4, WOOD)
    for k in (h, h * 0.45):
        p.stick((x0 - 0.1, y - 0.06, z + k), (x1 + 0.1, y - 0.06, z + k), 0.09, color, 4, WOOD)
    return p


def bottle(p, x, y, z, h=2.0, color=JADE, r=None, cap_=LACQ, n=7, mat=GLASS):
    r = h * 0.19 if r is None else r
    lathe(p, [(r * 0.94, 0), (r, h * 0.52), (r * 0.40, h * 0.76), (r * 0.36, h * 0.91), (r * 0.46, h * 0.91, cap_, PLASTIC), (r * 0.42, h, cap_, PLASTIC), (0, h)], n, color, mat)
    return p.move(x, y, z)


def bowl(p, x, y, z, r=0.8, color=RICE, food=AMB, n=9, band=LACQ):
    lathe(p, [(r * 0.46, 0), (r * 0.80, r * 0.42, band), (r * 0.92, r * 0.62), (r, r * 0.82), (r * 0.88, r * 0.74, food, KNIT), (0, r * 0.76, food, KNIT)], min(n, 9), color, PLASTIC, scale=2.0)
    return p.move(x, y, z)


def pan(p, x, y, z, r=0.8, color="#3a3432", deg=0.0, n=11):
    """A frying pan hanging by its handle from (x, z)."""
    m = p.mark()
    L = r * 1.5
    p.box(0.26 * r + 0.08, 0.10, L, TEA, mat=WOOD).move(0, 0, -L)
    lathe(p, [(r * 0.80, -0.30 * r), (r, 0.0, shade(color, 1.5)), (r * 0.91, 0.0), (r * 0.78, -0.2 * r, shade(color, 0.8)), (0, -0.2 * r)], n, color, TIN)
    p.turn(90, "X").move(0, 0, -L - r * 0.9)
    return p.group(m).turn(deg, "Y").move(x, y, z)


def ladle(p, x, y, z, L=2.4, r=0.42, color=TINC):
    m = p.mark()
    p.stick((0, 0, -L), (0, 0, 0), 0.07, color, 4, TIN)
    lathe(p, [(0.02, -r * 0.8), (r * 0.7, -r * 0.62), (r, 0.0), (r * 0.9, 0.0), (0, -r * 0.5)], 9, color, TIN).move(0, -r * 0.7, -L)
    return p.group(m).move(x, y, z)


def cork(p, x, y, z, s=1.0, top=LACQ, coat=None, n=7):
    """Somebody from the neighbourhood: a cork with a bead for a head, usually hungry, usually with his back to us."""
    m = p.mark()
    p.tube(0.46, 0.75, coat or "#b98a58", n, r2=0.40, mat=CORK if not coat else KNIT, scale=1.6)
    p.tube(0.40, 0.42, "#c99c68", n, r2=0.30, mat=CORK, scale=1.6).move(0, 0, 0.75)
    p.ball(0.36, "#e0b67c", 7, 4, WOOD).move(0, 0, 1.42)
    if top and int(abs(x) * 7 + s * 10) % 2:               # a bobble hat
        p.tube(0.42, 0.17, shade(top, 0.8), n, r2=0.40, mat=KNIT, scale=1.6).move(0, 0, 1.44)
        p.tube(0.385, 0.28, top, n, r2=0.17, mat=KNIT, scale=1.6).move(0, 0, 1.61)
        p.ball(0.14, RICE, 5, 3, KNIT).move(0, 0, 1.95)
    soft(p.group(m))
    if top and not int(abs(x) * 7 + s * 10) % 2:           # a cap, what else
        k = p.mark()
        p.tube(0.485, 0.20, shade(top, 0.86), 10, r2=0.40, mat=PLASTIC, open_=True)
        p.tube(0.40, 0.06, top, 10, r2=0.32, mat=PLASTIC).move(0, 0, 0.20)
        p.group(k).turn(-8, "Y").move(0.02, 0, 1.53)
    return p.group(m).size(s).move(x, y, z)


def stool(p, x, y, z=0.0, h=1.7, r=0.72, color=LACQ):
    """A bottle cap on a leg."""
    p.stick((x, y, z), (x, y, z + h - 0.2), 0.10, TIND, 5, TIN)
    lathe(p, [(r * 0.94, 0.0), (r, 0.10), (r * 0.80, 0.30), (0, 0.32)], 12, color, PLASTIC).move(x, y, z + h - 0.3)
    p.tube(r * 0.55, 0.12, TIND, 8, r2=0.12, mat=TIN).move(x, y, z)
    return p


def steam(p, x, z, h=2.6, n=3, gap=0.8, color="#ffe2b0", y=-0.3, r=0.09, glow=5.5, seg=6, sway=0.28):
    """Three wavy lines: the sign for hot."""
    for i in range(n):
        o = (i - (n - 1) / 2) * gap
        k = h * (1.0 if i == n // 2 else 0.78)
        p.neon([(x + o + math.sin(math.tau * j / seg * 0.95 + i) * sway, z + k * j / seg) for j in range(seg + 1)], color, r=r, y=y, glow=glow)
    return p


def umbrella(p, x, y, z, r=3.0, h=1.4, a=LACQ, b=RICE, n=14, pole=3.0, tilt=0.0, seed=0):
    """A cocktail umbrella: folded paper, sticks underneath, a bead on top."""
    m = p.mark()
    lathe(p, [(r, 0.0), (r * 0.55, h * 0.52), (0.10, h)], n, a, PAPER, stripes=(a, b) if b else None, smooth_=False)
    lathe(p, [(0.05, h * 0.80), (r * 0.97, 0.02)], n, shade(a, 0.45), PAPER, smooth_=False)
    for i in range(n // 2, n + 1, 2):
        t = math.tau * i / n
        p.stick((0, 0, h * 0.25), (math.cos(t) * r * 0.8, math.sin(t) * r * 0.8, h * 0.17), 0.04, BAMB, 3, WOOD)
    p.stick((0, 0, -pole), (0, 0, h + 0.25), 0.11, BAMB, 5, WOOD)
    p.ball(0.20, a, 7, 4, PLASTIC).move(0, 0, h + 0.3)
    p.group(m)
    if tilt:
        p.turn(tilt, "Y")
    return p.move(x, y, z)


def awn(p, x, z, w, d=2.6, drop=1.3, n=8, a=LACQ, b=RICE, y=0.0, mat=PAPER, hem=0.55):
    """A striped awning: every stripe one strip of cloth with a round end, its own sag."""
    m = p.mark()
    s = w / n
    for i in range(n):
        x0 = x - w / 2 + s * i
        c = a if i % 2 == 0 else b
        k = 3
        rows = []
        for j in range(k + 1):
            t = j / k
            yy, zz = y - d * t, z - drop * (0.75 * t + 0.25 * t * t)
            rows.append((p.bm.verts.new((x0, yy, zz)), p.bm.verts.new((x0 + s, yy, zz))))
        fs = [p.bm.faces.new((rows[j + 1][0], rows[j + 1][1], rows[j][1], rows[j][0])) for j in range(k)]
        for f in fs:
            f.smooth = True
        p._paint(fs, c, mat)
        q = [(x0, 0.0)] + [(x0 + s * (0.5 - 0.5 * math.cos(math.pi * g / 5)), -hem * math.sin(math.pi * g / 5) ** 0.7) for g in range(1, 5)] + [(x0 + s, 0.0)]
        p.sheet(q, shade(c, 0.94), t=0.0, mat=mat).move(0, y - d - 0.01, z - drop)
        under = p.bm.faces.new([p.bm.verts.new(v) for v in ((x0, y, z - 0.03), (x0 + s, y, z - 0.03), (x0 + s, y - d, z - drop - 0.03), (x0, y - d, z - drop - 0.03))])
        p._paint((under,), shade(c, 0.5), mat)
    for sx in (-1, 1):
        p.stick((x + sx * w / 2, y - d, z - drop), (x + sx * w / 2, y, z - drop - 0.6), 0.07, TIND, 4, TIN)
    return p.group(m)


def crate(p, x, y, z, w=3.0, h=1.5, d=2.0, color=JADE, bottles=4, glass=JADE, caps=LACQ, tall=2.1):
    """A plastic crate, empties sticking out."""
    m = p.mark()
    n = max(2, round(w / 1.1))
    p.box(w - 0.06, d, h * 0.96, shade(color, 0.62), mat=PLASTIC, top=shade(color, 0.3)).move(0, d / 2 + 0.10, 0)
    p.sheet(rect(w, h), color, t=0.12, mat=PLASTIC, bevel=0.05)
    for i in range(n):
        p.decal(rrect(w / n * 0.62, h * 0.34, 0.14, -w / 2 + w / n * (i + 0.5), h * 0.42, n=1), shade(color, 0.36), PLASTIC, y=-0.015)
    p.decal(rect(w * 0.94, h * 0.07, 0, h * 0.18), shade(color, 1.25), PLASTIC, y=-0.015)
    for i in range(bottles):
        bottle(p, -w / 2 + w * (i + 0.5) / bottles, d * (0.35 if i % 2 else 0.6), h * 0.35, tall, glass, r=min(0.32, w / bottles * 0.42), cap_=caps, n=7)
    return p.group(m).move(x, y, z)


def win(p, x, z, w, h, glow="#ffb04a", frame=RICE, y=0.0, n=1, sill=True, k=None, soft_=0.22, t=0.30):
    """A lit window, thrifty: card frame with clipped corners, the room behind it is the shader's."""
    k = p.rng.randint(0, 60) if k is None else k
    p.sheet(rrect(w + 0.62, h + 0.62, soft_ + 0.2, x, z - 0.31, n=1), frame, t=t, holes=[rrect(w, h, soft_, x, z, n=1)], mat=PAPER, bevel=0.07).move(0, y - t, 0)
    p.panel(w, h, WINDOW, glow, x, y - 0.03, z, ((k, 0), (k + n, 0), (k + n, 1), (k, 1)))
    if sill:
        p.box(w + 1.1, 0.75, 0.26, shade(frame, 0.95), mat=PAPER, bottom=True).move(x, y - 0.5, z - 0.55)
    return p


def hung(p, x, z, w, h, arm=1, y=-1.1, color=SOY, rim=LACQ):
    """A sign on a stick, out over the street. (x, z) is the middle of its lower edge, arm the side the stick comes from (-1 left)."""
    p.sheet(chamfer(w + 0.4, h + 0.4, 0.5, x, z - 0.2), rim, t=0.14, bevel=0.0).move(0, y + 0.10, 0)
    p.sheet(chamfer(w, h, 0.4, x, z), color, t=0.22, bevel=0.06).move(0, y - 0.12, 0)
    a, b = x - w * 0.5 - 0.6, x + w * 0.5 + 0.6
    if arm < 0:
        a -= 1.6
    else:
        a, b = b + 1.6, a
    chop(p, (a, y + 0.1, z + h + 0.75), (b, y + 0.1, z + h + 0.95), 0.13, 0.16, BAMB, LACQ, n=5)
    for s_ in (-1, 1):
        p.stick((x + s_ * w * 0.3, y, z + h - 0.05), (x + s_ * w * 0.3, y, z + h + 0.9), 0.06, SOY, 4, PLASTIC)
    return p


def tin(p, r, h, color=TINC, label=None, print_=None, n=20, lid=True, ribs=0, ph=None, mid=-90.0, trim=None, wall=None):
    """An upright tin: rolled rims, a paper label with a coloured edge, something printed on it."""
    e = 0.10 * min(r, 3.0) ** 0.5
    if r < 1.35:                                           # small ones: just the outline
        c, mt = (label, PAPER) if label else (wall or color, TIN if not wall else PLASTIC)
        prof = [(r + e, 0.0), (r + e, e * 1.5), (r, e * 2.2, c, mt), (r, h - e * 2.2), (r + e, h - e * 1.5), (r + e, h)] + ([(r - e, h - e * 1.5), (0.0, h - e * 1.5)] if lid else [])
        return lathe(p, prof, min(n, 12), color, TIN, crease=50)
    a, b = h * 0.13, h * 0.87
    prof = [(r + e, 0.0), (r + e * 1.3, e), (r + e, e * 2), (r, e * 2.4)]
    if label:
        t = trim or shade(label, 0.55)
        prof += [(r + 0.05, a, t, PAPER), (r + 0.05, a + (b - a) * 0.09, label, PAPER), (r + 0.05, b - (b - a) * 0.09, t, PAPER), (r + 0.05, b)]
    for i in range(ribs):
        c = h * (i + 1) / (ribs + 1)
        prof += [(r, c - e * 1.6), (r - e * 1.2, c), (r, c + e * 1.6)]
    prof += [(r, h - e * 2.4), (r + e, h - e * 2), (r + e * 1.3, h - e), (r + e, h)]
    if lid:
        prof += [(r - e * 0.4, h), (r - e, h - e * 2.2), (0.0, h - e * 2.2)]
    lathe(p, prof, n, wall or color, TIN if not wall else PLASTIC, crease=50)
    if print_:
        m = p.last
        wrapped(p, print_, 0, 0, h * 0.5, r + 0.05, ph or h * 0.52, mid, on=label or color)
        p.last = m + p.last
    return p


# --- ground floors ------------------------------------------------------------------------------------------------------
def nm_stall():
    """Ground floor: the noodle bar. A counter, bottle-cap stools, the biggest pot in the street."""
    p = Piece(101)
    w, h = 21, 15
    top = h - LEDGE
    p.sheet(rect(w, top), LACQ, t=0.8, holes=[rrect(17.0, 8.3, 0.6, 0, 0.32)], bevel=0.12)
    p.box(w - 0.5, 1.6, top, shade(OX, 0.5), side=OX).move(0, 8.0, 0)
    for s in (-1, 1):
        p.box(1.7, 7.0, top, shade(OX, 0.8), side=shade(OX, 0.9)).move(s * (w / 2 - 1.1), 4.2, 0)
    p.box(w - 0.5, 7.0, top - 8.8, shade(OX, 0.7), bottom=True).move(0, 4.3, 8.8)
    p.panel(17.4, 8.8, WOOD, TEA, 0, 7.1, 0)
    p.neon([(-7.8, 8.0), (7.8, 8.0)], AMB, r=0.12, y=6.4, glow=5)
    for z, x0, x1 in ((4.7, -8.0, 1.6), (6.5, -6.8, 7.6)):                       # shelves with everything on them
        p.box(x1 - x0, 1.1, 0.22, HONEY, mat=WOOD, bottom=True).move((x0 + x1) / 2, 6.4, z)
        x = x0 + 0.7
        i = 0
        while x < x1 - 0.5:
            k = (i * 5 + int(z)) % 6
            if k in (0, 3):
                bottle(p, x, 6.3, z + 0.22, 1.35, (JADE, "#c9641e")[k // 3], n=6)
                x += 0.72
            elif k in (1, 4):
                tin(p, 0.42, 0.95, TINC, (LACQ, RICE)[k // 3 % 2], n=8, lid=True)
                p.move(x + 0.1, 6.3, z + 0.22)
                x += 1.15
            else:
                bowl(p, x + 0.15, 6.3, z + 0.22, 0.48, RICE, SOY, 8)
                x += 1.25
            i += 1
    p.printed("menu", 5.2, 4.55, 2.9, 7.05, 2, TEA)
    # stove and pot
    p.box(4.6, 2.4, 3.4, TIND, mat=TIN).move(5.4, 3.4, 0)
    tin(p, 1.55, 2.3, "#d9553a", n=14, lid=False, wall="#d9553a")
    p.move(5.4, 3.3, 3.4)
    p.ball(1.38, RICE, 9, 3, KNIT, z1=0.5, squash=0.5).move(5.4, 3.3, 5.5)
    p.panel(3.6, 0.5, PULSE, EMBER, 5.4, 2.17, 2.7, "unit")
    # a rail of pans
    p.stick((-8.2, 1.0, 8.2), (2.2, 1.0, 8.2), 0.09, TINC, 5, TIN)
    for x, r, c in ((-7.3, 0.80, "#3a3432"), (-5.4, 0.62, "#8a5a34"), (-3.9, 0.72, "#3a3432"), (0.9, 0.62, "#a9a196")):
        pan(p, x, 1.0, 8.2, r, c)
    ladle(p, -2.2, 1.0, 8.2, 1.9, 0.42)
    ladle(p, -1.1, 1.0, 8.2, 2.2, 0.36, "#b9793a")
    # counter
    p.sheet(rect(16.8, 3.2), JADE, t=0.5, mat=PLASTIC, bevel=0.10).move(0, -0.9, 0)
    p.box(16.8, 2.0, 3.2, PINE).move(0, 0.6, 0)
    p.decal(rect(16.8, 0.32, 0, 2.5), RICE, PAPER, y=-0.92)
    p.printed("fishbone", 5.2, 1.35, 1.25, -0.94, 0, JADE)
    p.box(18.4, 2.9, 0.36, BAMB, mat=WOOD, bottom=True).move(0, -0.3, 3.2)
    for x, f in ((-6.2, AMB), (-1.0, "#d9482a"), (3.6, AMB)):
        bowl(p, x, -1.1, 3.56, 0.56, RICE, f, 10)
    bottle(p, -4.3, -1.0, 3.56, 1.0, "#c9641e", n=6)
    bottle(p, -3.8, -0.8, 3.56, 0.8, JADE, n=6)
    tin(p, 0.32, 0.6, TINC, LACQ, n=7)
    p.move(1.4, -0.9, 3.56)
    for a in (-0.16, 0.0, 0.14):
        p.stick((1.4, -0.9, 3.9), (1.4 + a * 1.6, -0.9 - abs(a), 5.0), 0.035, BAMB, 3, WOOD)
    for i, x in enumerate((-6.4, -3.4, -0.6, 2.6, 6.0)):
        stool(p, x, -2.75, 0, 1.75, 0.74, (LACQ, AMB, LACQ, JADE, LACQ)[i])
    cork(p, -6.4, -2.75, 1.78, 1.15, OX)
    cork(p, -0.6, -2.75, 1.78, 1.05, JADE, "#d9b27a")
    cork(p, 2.6, -2.75, 1.78, 1.2, "#e0b13c", "#3f6f64")
    awn(p, 0, 10.6, 19.4, 3.5, 1.7, 13)
    # lanterns and a round sign
    for i in range(5):
        lantern(p, -2.6 + i * 2.55, 12.05, 0.72, HOT if i % 2 == 0 else AMB, -1.0, wire=0.35, tassel=False)
    m = p.mark()
    p.disc(2.25, 0.5, SOY, 26, PLASTIC)
    p.neon(arc(1.30, 180, 360, 10, 0, 0.05), HOT, r=0.13, y=-0.32, closed=True, glow=5.5)
    p.neon([(-0.5, -1.42), (0.5, -1.42)], HOT, r=0.13, y=-0.32, glow=4)
    steam(p, 0, 0.45, 1.15, 3, 0.62, AMB, -0.32, 0.085, 5, 5, 0.14)
    p.group(m).move(-7.2, -0.9, 11.9)
    card(p, w, 8.4, h, RICE, 1.0)
    return p


def nm_grill():
    """Ground floor: skewers. Tin walls, a bed of coals, a curtain of drinking straws."""
    p = Piece(102)
    w, h = 18, 14
    top = h - 1.3
    p.sheet(rect(w, top), TINC, t=0.5, mat=TIN, scale=0.5, turned=True, holes=[rrect(9.0, 5.2, 0.3, -3.3, 3.4), rrect(4.4, 7.95, 0.4, 5.6, 0.26)], bevel=0.08)
    p.box(w - 0.4, 1.4, top, shade(TIND, 0.4), mat=TIN).move(0, 7.6, 0)
    for s in (-1, 1):
        p.box(0.9, 6.8, top, shade(TIND, 0.8), mat=TIN).move(s * (w / 2 - 0.6), 3.9, 0)
    p.box(w - 0.4, 6.6, top - 8.7, shade(TIND, 0.5), mat=TIN, bottom=True).move(0, 3.9, 8.7)
    p.box(9.4, 6.0, 3.3, shade(TIND, 0.6), mat=TIN).move(-3.3, 3.6, 0)
    p.panel(9.4, 5.4, TIN, "#6b3a22", -3.3, 5.4, 3.3)
    p.panel(5.0, 8.4, WINDOW, "#ff8f3a", 5.6, 4.2, 0, ((11, 0), (13, 0), (13, 2), (11, 2)))
    # coals, grid, skewers
    p.box(8.8, 3.2, 0.7, "#2b2322", mat=TIN).move(-3.3, 0.3, 3.4)
    p._quad((-7.5, -1.2, 4.12), (8.4, 0, 0), (0, 3.0, 0.25), EMBER, PULSE)
    r = p.rng
    for i in range(9):
        p.ball(r.uniform(0.30, 0.46), ("#2a1a18", EMBER)[i % 3 == 0], 6, 3, CORK if i % 3 else PULSE, z1=0.6).move(-7.0 + i * 0.92, -0.9 + r.uniform(-0.2, 0.6), 4.0)
    for i in range(4):
        p.stick((-7.4, -1.15 + i * 0.55, 4.55), (0.8, -1.15 + i * 0.55, 4.55), 0.05, TINC, 4, TIN)
    for i in range(6):
        x = -6.8 + i * 1.35
        p.stick((x, -2.7, 4.72), (x + 0.1, 0.9, 4.95), 0.05, BAMB, 4, WOOD)
        for k, c in enumerate((("#c9502a", "#e0a04a", "#6f8f3a"), ("#8f4326", "#c9502a", "#e0a04a"))[i % 2]):
            soft(p.ball(0.36, c, 6, 4, PLASTIC)).move(x + 0.02 * k, -1.7 + k * 0.72, 4.8 + k * 0.04)
    p.neon([(-7.4, 8.1), (0.8, 8.1)], AMB, r=0.12, y=1.0, glow=5)
    p.box(9.8, 1.5, 0.3, HONEY, mat=WOOD, bottom=True).move(-3.3, -0.7, 3.25)
    p.sheet(rect(9.0, 3.1, -3.3, 0), LACQ, t=0.3, bevel=0.1).move(0, -0.35, 0)
    p.printed("poster_eat", -6.1, 1.62, 2.7, -0.39, -3, LACQ)
    p.printed("price", -2.2, 1.65, 2.3, -0.39, 6, LACQ)
    # chimney up the front
    p.tube(0.62, top - 9.0, TIND, 12, mat=TIN, open_=True)
    soft(p).move(-7.4, -0.75, 9.0)
    p.tube(0.95, 0.35, TINC, 12, mat=TIN).move(-7.4, -0.75, 9.0)
    # curtain
    for i in range(9):
        c = (LACQ, RICE, LACQ, JADE, RICE)[i % 5]
        p.tube(0.17, 5.4 - 0.5 * (i % 2), c, 5, mat=PLASTIC, open_=True).move(3.75 + i * 0.46, 0.2 + 0.12 * (i % 2), 2.8 + 0.5 * (i % 2))
    awn(p, -3.3, 9.9, 9.6, 2.8, 1.25, 7, JADE, RICE)
    # skewer sign
    m = p.mark()
    p.sheet(rrect(5.6, 3.6, 0.5, 0, -1.8), SOY, t=0.35, bevel=0.1)
    p.neon([(-2.3, -0.9), (2.3, 0.9)], BAMB, r=0.08, y=-0.22, glow=5)
    for i, c in enumerate((HOT, AMB, MINT)):
        p.neon(circle(0.62, 9, (i - 1) * 1.35, (i - 1) * 0.53), c, r=0.13, y=-0.34, closed=True, glow=4.5)
    p.group(m).move(5.4, -0.5, 10.6)
    lantern(p, 2.3, 7.6, 0.85, HOT, -1.5, wire=0.6)
    lantern(p, 8.7, 7.4, 0.70, AMB, -1.0, wire=0.6)
    cork(p, 1.9, -2.2, 0, 1.35, LACQ, "#4c6f8a")
    tray(p, w, 8.0, h, TINC, 0.9, 1.3, band=LACQ)
    return p


def nm_bottles():
    """Ground floor: everything with a cork in it, lit from behind."""
    p = Piece(103)
    w, h = 20, 14.5
    top = h - 1.2
    arch = lambda x, ww, z0, z1: [(x - ww / 2, z0), (x + ww / 2, z0)] + [(x + math.cos(math.radians(a)) * ww / 2, z1 + math.sin(math.radians(a)) * ww / 2) for a in range(0, 181, 30)]
    hs = [arch(-6.3, 5.2, 2.6, 7.0), arch(6.3, 5.2, 2.6, 7.0), arch(0, 4.6, 0.32, 6.4)]
    p.sheet(rect(w, top), "#a97a48", t=0.7, mat=CORK, holes=hs, side_mat=CORK, bevel=0.12)
    p.box(w - 0.4, 1.4, top, shade(SOY, 0.6)).move(0, 7.6, 0)
    for s in (-1, 1):
        p.box(1.0, 6.6, top, shade(TEA, 0.8)).move(s * (w / 2 - 0.7), 3.9, 0)
        p.panel(5.6, 7.6, PULSE, "#0d8f58", s * 6.3, 3.0, 2.4, "unit")
        for k, z in enumerate((2.9, 5.9)):
            p.box(5.4, 1.9, 0.2, SOY, mat=WOOD).move(s * 6.3, 1.8, z)
            for i in range(5):
                hh = (2.3, 2.7, 2.0, 2.5, 2.2)[(i * 2 + k) % 5] * (1.0 if k == 0 else 0.92)
                bottle(p, s * 6.3 - 2.0 + i * 1.0, 1.7, z + 0.2, hh, ("#2f9e6e", "#d98a2a", "#7fbf9a", "#c9502a", "#e0c890")[(i + k * 2 + (s > 0)) % 5], cap_=(LACQ, RICE)[i % 2], n=7)
        p.sheet(offset(arch(s * 6.3, 5.2, 2.6, 7.0), 0.42), PINE, t=0.35, mat=PLASTIC, holes=[arch(s * 6.3, 5.2, 2.6, 7.0)], bevel=0.1).move(0, -0.35, 0)
        p.box(6.6, 1.0, 0.35, HONEY, mat=WOOD, bottom=True).move(s * 6.3, -0.6, 2.2)
    # the door
    p.panel(4.8, 9.2, WINDOW, "#ffb347", 0, 2.4, 0, ((5, 0), (7, 0), (7, 3), (5, 3)))
    p.decal(rect(0.16, 9.0, 0, 0.1), SOY, PLASTIC, y=2.34)
    for z in (3.07, 6.13):
        p.decal(rect(4.8, 0.16, 0, z - 0.08), SOY, PLASTIC, y=2.33)
    p.sheet(offset(arch(0, 4.6, 0.01, 6.4), 0.4), LACQ, t=0.4, mat=PLASTIC, holes=[arch(0, 4.6, 0.02, 6.4)], bevel=0.1).move(0, -0.4, 0)
    p.box(4.4, 1.6, 0.35, TIND, mat=TIN).move(0, -1.1, 0)
    cork(p, 0.9, 0.6, 0.0, 1.45, RICE, "#8a3a2a")
    awn(p, 0, 10.7, 7.0, 2.4, 1.1, 1, WHITE, None, mat=TARTAN)
    # the bottle and its bubbles
    m = p.mark()
    b = [(-1.0, 0), (1.0, 0), (1.0, 2.6), (0.42, 3.5), (0.42, 4.7), (-0.42, 4.7), (-0.42, 3.5), (-1.0, 2.6)]
    p.sheet(offset(b, 0.7), SOY, t=0.4, bevel=0.1)
    p.neon(b, MINT, r=0.12, y=-0.3, closed=True, glow=5.5)
    for x, z, r in ((0.35, 0.7, 0.26), (-0.35, 1.5, 0.34), (0.25, 2.3, 0.20)):
        p.neon(circle(r, 7, x, z), AMB, r=0.07, y=-0.3, closed=True, glow=5)
    p.group(m).turn(62, "Y").move(-9.0, -0.75, 10.0)
    for i in range(4):
        lantern(p, 4.6 + i * 1.55, 11.6, 0.55, MINT if i % 2 else AMB, -0.95, wire=0.5, tassel=False)
    crate(p, -7.9, -2.7, 0, 3.2, 1.5, 1.9, LACQ, 4, "#2f9e6e")
    crate(p, -4.9, -2.4, 0, 2.2, 1.4, 1.7, JADE, 3, "#d98a2a")
    crate(p, -7.4, -2.5, 1.55, 2.8, 1.3, 1.7, "#d9962e", 0)
    bcap(p, 8.6, 1.1, 0.85, LACQ, -0.02)
    bcap(p, 7.0, 1.0, 0.60, JADE, -0.02)
    raft(p, w, 8.4, h, BAMB, 1.0, 1.2)
    return p


# --- storeys ----------------------------------------------------------------------------------------------------------------
def peel(p, x, z, r, color=TINC, y=0.0, curl=235.0, start=-18.0, rows=9, inside=HONEY):
    """The lid of a tin, bent outwards and up by whoever was hungry. Hinged at (x, z)."""
    s0, s1 = 0.30 * r, 2.0 * r
    yy, zz = y, z
    pts = []
    for i in range(rows + 1):
        s = s0 + (s1 - s0) * i / rows
        pts.append((yy, zz, math.sqrt(max(r * r - (s - r) ** 2, 0.02))))
        a = math.radians(start + curl * ((i + 0.5) / rows) ** 1.25)
        d = (s1 - s0) / rows
        yy -= math.cos(a) * d
        zz += math.sin(a) * d
    m = p.mark()
    for side in (0, 1):
        v = [(p.bm.verts.new((x - q[2], q[0], q[1])), p.bm.verts.new((x + q[2], q[0], q[1]))) for q in pts]
        fs = []
        for a, b in zip(v, v[1:]):
            f = p.bm.faces.new((a[0], a[1], b[1], b[0]) if side == 0 else (a[0], b[0], b[1], a[1]))
            f.smooth = True
            fs.append(f)
        p._paint(fs, inside if side else color, TIN, 0.5)
    p.group(m)
    return pts[-1]


def nm_can():
    """A tin lying on its side. Somebody lives behind the lid, and left the lid on for shade."""
    p = Piece(111)
    w, h = 17.5, 16.5
    R, c = 6.9, 7.65
    m = p.mark()
    lathe(p, [(R, -7.6, LACQ, PAPER), (R, -5.4, RICE, PAPER), (R, -4.9, LACQ, PAPER), (R, -1.9, RICE, PAPER), (R, -1.45, TINC), (R - 0.05, -0.55), (R + 0.30, -0.36), (R + 0.32, 0.05), (R + 0.06, 0.22), (R - 0.28, 0.05),
              (R - 0.36, -0.80), (R - 0.85, -0.90), (R - 1.10, -0.50), (5.42, -0.50), (5.05, -0.68), (4.70, -0.5), (4.2, -0.5), (4.2, -1.6)], 34, TINC, TIN, crease=50)
    p.turn(90, "X").move(0, 0, c)
    k = 7
    p.panel(8.4, 8.4, WINDOW, "#ffa63c", 0, 1.5, c - 4.2, ((k, 0), (k + 2, 0), (k + 2, 2), (k, 2)))
    lathe(p, [(4.62, -0.5), (4.58, -0.12), (4.22, 0.0), (4.05, -0.2), (4.05, -1.3)], 26, JADE, PLASTIC, crease=60)
    p.turn(90, "X").move(0, 0, c)
    p.box(0.42, 0.3, 8.2, JADE, mat=PLASTIC).move(0, 1.0, c - 4.1)
    p.box(8.2, 0.3, 0.42, JADE, mat=PLASTIC).move(0, 1.02, c - 0.2)
    p.neon(circle(5.05, 24, 0, c), AMB, r=0.15, y=0.22, closed=True, glow=5.5)
    q = peel(p, 0, c + 4.05, 4.1, TINC, 0.2)
    p.wire([(0.62 * math.cos(a), q[0] - 0.05, q[1] - 0.55 + 0.80 * math.sin(a)) for a in [math.tau * i / 12 for i in range(12)]], 0.10, TIND, TIN, closed=True, k=5)
    # balcony
    lathe(p, [(0.0, -0.45), (4.0, -0.45, TIND), (4.5, -0.10), (4.62, 0.1), (4.5, 0.25), (4.3, 0.1), (0, 0.05)], 12, TINC, TIN, a0=180, a1=360)
    p.size(1, 0.74, 1).move(0, -0.1, c - 4.1)
    for z in (1.15, 0.6):
        p.wire([(math.cos(math.radians(a)) * 4.5, -0.1 + math.sin(math.radians(a)) * 3.33, c - 3.9 + z) for a in range(180, 361, 20)], 0.085, BAMB, WOOD, k=4)
    for a in range(190, 360, 20):
        x, y = math.cos(math.radians(a)) * 4.5, -0.1 + math.sin(math.radians(a)) * 3.33
        p.stick((x, y, c - 3.95), (x, y, c - 2.75), 0.07, HONEY, 4, WOOD)
    plant(p, -2.9, c - 4.0, -1.5, 1.15, LACQ, "#5f9f3a")
    plant(p, 3.0, c - 4.0, -1.4, 0.9, JADE, "#7fb04a")
    cork(p, 0.9, -1.7, c - 4.0, 1.25, "#e0b13c", "#9a3524")
    p.group(m).turn(20, "Z", (0, 3.8, 0)).move(0.3, 1.1, 0)
    # what keeps it from rolling
    for s in (-1, 1):
        o = [(2.4, 0), (7.4, 0), (7.4, 3.3), (6.2, 4.35), (5.2, 3.0), (4.0, 1.95), (2.4, 1.12)]
        p.sheet([(s * a, b) for a, b in o][::s], TEA, t=6.5, mat=WOOD, bevel=0.14).move(0, 0.9, 0)
        chop(p, (s * 8.1, 0.5, 0), (s * 8.1, 0.5, h - 1.2), 0.40, 0.46, BAMB, LACQ)
        chop(p, (s * 8.0, 6.8, 0), (s * 8.0, 6.8, h - 1.2), 0.40, 0.46, shade(BAMB, 0.75))
        lash(p, s * 8.1, 0.5, 2.6, 0.55, 0.8, OX)
        lantern(p, s * 6.7, 12.9, 0.88, HOT, -0.6, wire=0.9)
    raft(p, w, 8.4, h, BAMB, 0.9, 1.3)
    return p


def cup(p, r0, r1, H, color=RICE, band=LACQ, n=24, lid=None, foot=0.25, upside=False, zone=(0.60, 0.80)):
    """A noodle cup: paper, a painted band, a rolled rim."""
    r = lambda t: r0 + (r1 - r0) * t
    a, b = zone
    prof = [(r0 - 0.05, 0.0), (r(0.03), H * 0.03), (r(a), H * a, band, PAPER), (r(b), H * b), (r(b + 0.03), H * (b + 0.03), band, PAPER), (r(b + 0.05), H * (b + 0.05)), (r(0.965), H * 0.965),
            (r1 + 0.20, H * 0.97), (r1 + 0.26, H * 0.985), (r1 + 0.18, H)]
    if lid:
        prof[-1] = (r1 + 0.18, H, lid, PAPER)
        prof += [(r1 - 0.2, H + 0.02, lid, PAPER), (0, H + 0.02)]
    if upside:
        prof = [(q[0], H - q[1]) + tuple(q[2:]) for q in prof]
        prof = [(prof[i][0], prof[i][1]) + tuple(prof[i - 1][2:] if i else ()) for i in range(len(prof) - 1, -1, -1)]
    return lathe(p, prof, n, color, PAPER, crease=50, scale=1.4)


def hatch(p, x, y, z, w, h, lean=0.0, glow="#ffae45", frame=RICE, n=1, sill=True, turn=0.0, round_=0.3, shade_=None):
    """A window on something round: leaning with its wall."""
    m = p.mark()
    win(p, 0, 0, w, h, glow, frame, n=n, sill=sill)
    if shade_:
        awn(p, 0, h + 0.75, w + 1.3, 1.25, 0.65, 4, shade_, RICE, y=-0.2, hem=0.3)
    p.group(m)
    if lean:
        p.turn(lean, "X")
    if turn:
        p.turn(turn, "Z")
    return p.move(x, y, z)


def nm_cups():
    """Noodle cups, stacked while still warm, with balconies where the lids were."""
    p = Piece(112)
    w, h = 18, 17
    top = h - 1.3
    cup(p, 3.7, 4.9, top, RICE, LACQ, 24, zone=(0.70, 0.84))
    p.move(4.0, 4.2, 0)
    wrapped(p, "noodle", 4.0, 4.2, 9.0, 4.42, 3.6, -96, r2=4.70, n=9, on=RICE)
    for x, z, t in ((2.4, 1.4, 14), (5.7, 1.4, -14)):
        hatch(p, x, 4.2 - math.sqrt(3.85 ** 2 - (x - 4) ** 2) + 0.12, z, 1.9, 2.5, 4.5, turn=-t)
    # balcony round the big one
    lathe(p, [(3.9, -0.5), (5.3, -0.4), (5.6, -0.1), (5.6, 0.1), (5.4, 0.12), (4.0, 0.1)], 16, LACQ, PLASTIC, a0=185, a1=355).move(4.0, 4.2, 5.4)
    for z in (1.1, 0.55):
        p.wire([(4.0 + math.cos(math.radians(a)) * 5.45, 4.2 + math.sin(math.radians(a)) * 5.45, 5.5 + z) for a in range(190, 351, 16)], 0.08, BAMB, WOOD, k=4)
    for a in range(190, 351, 16):
        x, y = 4.0 + math.cos(math.radians(a)) * 5.45, 4.2 + math.sin(math.radians(a)) * 5.45
        p.stick((x, y, 5.4), (x, y, 6.65), 0.07, HONEY, 4, WOOD)
    plant(p, 1.6, 5.5, -0.5, 1.0, JADE, "#6fae3f")
    plant(p, 6.3, 5.5, -0.4, 0.8, "#d99a2e", "#4f9f55")
    # two small ones, foot to foot
    m = p.mark()
    cup(p, 2.55, 3.45, 7.1, LACQ, RICE, 20, upside=True, zone=(0.16, 0.30))
    cup(p, 2.55, 3.45, 7.1, JADE, RICE, 20, zone=(0.70, 0.84)).move(0, 0, 8.6)
    p.tube(2.2, 1.6, shade(SOY, 0.6), 14, open_=True).move(0, 0, 7.05)
    lathe(p, [(2.4, -0.45), (4.0, -0.35), (4.25, -0.1), (4.25, 0.1), (4.05, 0.12), (2.4, 0.1)], 16, BAMB, WOOD, a0=170, a1=370).move(0, 0, 7.7)
    p.neon([(math.cos(math.radians(a)) * 2.6, math.sin(math.radians(a)) * 2.6, 8.35) for a in range(190, 351, 20)], AMB, r=0.12, glow=6)
    p.group(m).move(-5.2, 3.6, 0)
    p.printed("fruit", -5.6, 3.4, 1.7, 0.18, 8, LACQ)
    hatch(p, -5.2, 3.6 - 2.75, 10.4, 2.2, 2.6, 7.0, glow="#ffd27a", frame=RICE)
    for z in (1.1, 0.55):
        p.wire([(-5.2 + math.cos(math.radians(a)) * 4.1, 3.6 + math.sin(math.radians(a)) * 4.1, 7.8 + z) for a in range(180, 361, 20)], 0.08, BAMB, WOOD, k=4)
    for a in range(180, 361, 20):
        x, y = -5.2 + math.cos(math.radians(a)) * 4.1, 3.6 + math.sin(math.radians(a)) * 4.1
        p.stick((x, y, 7.7), (x, y, 8.95), 0.07, HONEY, 4, WOOD)
    # a straw for a drainpipe
    for i in range(12):
        p.tube(0.36, top / 12, (LACQ, RICE)[i % 2], 8, mat=PLASTIC, open_=True)
        soft(p).move(-0.75, 1.0, top / 12 * i)
    laundry(p, (-1.0, 0.2, 13.4), (-8.4, 1.4, 13.0), 0.5, 3)
    p.neon([(4.0 + math.cos(math.radians(a)) * 5.25, 4.2 + math.sin(math.radians(a)) * 5.25, top - 0.9) for a in range(186, 355, 14)], HOT, r=0.16, glow=5.5)
    lantern(p, -8.2, 14.2, 0.75, HOT, 0.0, wire=0.6)
    lantern(p, -2.2, 14.4, 0.62, AMB, -0.6, wire=0.5)
    card(p, w, 8.6, h, LACQ, 0.8, 1.3)
    return p


def nm_egg():
    """The front of an egg carton, a lantern in every cup. One of them has hatched into a tenant."""
    p = Piece(113)
    nx, nz, s = 5, 3, 3.75
    w, h = 20, 15
    pulp = "#a7a78c"
    z0 = 0.85
    grid = {}

    def v(x, y, z):
        k = (round(x, 2), round(y, 2), round(z, 2))
        if k not in grid:
            grid[k] = p.bm.verts.new((x, y, z))
        return grid[k]
    fs = []
    for i in range(nx):
        for j in range(nz):
            cx, cz = (i - (nx - 1) / 2) * s, z0 + (j + 0.5) * s
            rings = []
            out = []
            for k in range(8):
                a = math.pi / 4 * k
                dx, dz = round(math.cos(a)), round(math.sin(a))
                corner = dx and dz
                edge = abs(cx + dx * s / 2) > nx * s / 2 - 0.1 and dx or abs(cz + dz * s / 2 - z0 - nz * s / 2) > nz * s / 2 - 0.1 and dz
                y = -0.10 if edge else (-1.25 if corner else -0.25)
                out.append(v(cx + dx * s / 2, y, cz + dz * s / 2))
            rings.append(out)
            for r, y in ((0.405 * s, 0.35), (0.33 * s, 1.55)):
                rings.append([v(cx + math.cos(math.pi / 4 * k) * r, y, cz + math.sin(math.pi / 4 * k) * r) for k in range(8)])
            c = v(cx, 1.7, cz)
            for a, b in zip(rings, rings[1:]):
                for k in range(8):
                    o = (k + 1) % 8
                    fs.append(p.bm.faces.new((a[k], a[o], b[o], b[k])))
            for k in range(8):
                fs.append(p.bm.faces.new((rings[-1][k], rings[-1][(k + 1) % 8], c)))
    for f in fs:
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        f.smooth = True
    p._paint(fs, pulp, CORK, 0.8, "xz")
    W, H = nx * s, nz * s
    p.sheet(rect(w, h - 1.4), shade(pulp, 0.9), t=0.8, mat=CORK, holes=[rect(W - 0.1, H - 0.1, 0, z0 + 0.05)], side_mat=CORK, scale=0.8)
    p.box(w - 0.4, 7.4, h - 1.4, shade(pulp, 0.45), side=shade(pulp, 0.75), mat=CORK).move(0, 5.4, 0)
    p.box(w - 0.4, 0.6, h - 1.4, shade(pulp, 0.5), mat=CORK).move(0, 2.1, 0)
    lamps = "RAR.G" "A.RAE" "RGA.R"
    for i in range(nx):
        for j in range(nz):
            cx, cz = (i - (nx - 1) / 2) * s, z0 + (j + 0.5) * s
            k = lamps[(nz - 1 - j) * nx + i]
            if k in "RAG":
                lantern(p, cx, cz - 0.05, 0.98, {"R": HOT, "A": AMB, "G": MINT}[k], -0.1, h=1.9, n=9, pleats=3, tassel=False, glow=2.2)
            elif k == ".":
                win(p, cx, cz - 0.95, 1.7, 1.9, "#ffc065", HONEY, y=1.35, sill=False, soft_=0.5)
                plant(p, cx + 0.5, cz - 1.25, 0.2, 0.55, LACQ, "#6fae3f")
            else:
                p.ball(1.15, SOY, 12, 7, PLASTIC, squash=1.0).move(cx, 0.75, cz)
                p.eye(cx + 0.06, cz + 0.05, 0.62, -0.28, iris="#ffb02e")
                for up in (0, 1):                                            # the shell it came out of
                    zig = [(math.cos(math.radians(a)) * 1.24, math.sin(math.radians(a)) * 1.32) for a in range(200 - 180 * up, 341 - 180 * up, 20)]
                    teeth = [(1.05 - 2.1 * t / 6, (0.52 if up else -0.42) * (1 if up else 1) + (0.24 if t % 2 else -0.04) * (-1 if up else 1)) for t in range(7)]
                    p.sheet((zig + (teeth[::-1] if up else teeth)), "#efe0c0", t=0.1, mat=PAPER, bevel=0.04).move(cx, -0.42, cz)
    p.neon([(-w / 2 + 0.5, h - 1.75), (w / 2 - 0.5, h - 1.75)], HOT, r=0.12, y=-0.55, glow=8)
    card(p, w, 8.6, h, OX, 0.9, 1.4)
    return p


def dumpling(p, x, z, w=4.0, col=AMB, y=-0.3, r=0.13, glow=5):
    """Neon sign: a dumpling. A fat belly and six pinched pleats."""
    top, notch = [], []
    k = 6
    for i in range(k):
        for j in range(3):
            t = math.radians(172 - 164 * (i + j / 3) / k)
            q = 1.0 + 0.13 * math.sin(math.pi * j / 3)
            top.append((x + math.cos(t) * w * 0.5 * q, z + math.sin(t) * w * 0.42 * q))
            if j == 0 and i:
                notch.append(t)
    belly = [(x + math.cos(math.radians(t)) * w * 0.5, z + math.sin(math.radians(t)) * w * 0.20) for t in range(8, -189, -28)]
    p.neon(top + belly, col, r=r, y=y, closed=True, glow=glow)
    for t in notch:
        a, b = (x + math.cos(t) * w * 0.46, z + math.sin(t) * w * 0.385), (x + math.cos(t) * w * 0.34 , z + math.sin(t) * w * 0.17)
        p.neon([a, ((a[0] + b[0]) / 2 + math.cos(t) * 0.05 * w, (a[1] + b[1]) / 2), b], col, r=r * 0.75, y=y, glow=glow)
    return p


def nm_takeaway():
    """A takeaway box, tongue in its slot, wire handle hanging down. Dinner for two hundred."""
    p = Piece(114)
    h = 15.5
    W0, W1, D0, D1 = 11.6, 17.4, 5.6, 8.6
    f = lambda z: (W0 + (W1 - W0) * z / h) / 2
    fy = lambda z: 1.7 - 2.3 * z / h
    paper, red = "#e3cfa2", LACQ
    lean = math.degrees(math.atan2(2.3, h))
    m = p.mark()
    q = lambda t: h * t
    k = h / math.cos(math.radians(lean))
    p.sheet([(-f(0), 0), (f(0), 0), (f(h), k), (-f(h), k)], paper, t=0.45, side_mat=PAPER, bevel=0.10, mat=PAPER, holes=[rrect(2.2, 3.0, 0.35, -4.0, 1.7, n=1), rrect(2.2, 3.0, 0.35, 4.0, 1.7, n=1), rrect(2.6, 4.2, 1.3, 0, 0.6, n=3)])
    p.panel(11.0, 5.0, WINDOW, "#ffb04a", 0, 0.5, 0.4, ((21, 0), (25, 0), (25, 1), (21, 1)))
    for a, b, c, ww in ((0.60, 2.0, red, 1.0), (k - 1.35, k - 0.75, red, 1.0)):
        pass
    p.decal([(-f(5.6) + 0.05, 5.65), (f(5.6) - 0.05, 5.65), (f(6.3) - 0.05, 6.35), (-f(6.3) + 0.05, 6.35)], red, PAPER, y=-0.02)
    # the round sign
    p.sheet(circle(3.35, 30, 0, 10.4), SOY, t=0.35, mat=PAPER, bevel=0.10).move(0, -0.35, 0)
    p.band(circle(3.62, 30, 0, 10.4), 0.34, red, -0.03)
    dumpling(p, 0, 9.7, 4.7, HOT, -0.62, 0.15, 5.5)
    steam(p, 0, 11.55, 1.5, 3, 0.95, AMB, -0.62, 0.10, 5, 5, 0.20)
    # chalked up by hand
    p.printed("price", 6.0, 8.6, 1.9, -0.05, -8, paper)
    # tongue
    p.sheet([(-2.2, k - 0.02), (-2.0, k - 1.25), (-1.3, k - 1.75), (1.3, k - 1.75), (2.0, k - 1.25), (2.2, k - 0.02)][::1], shade(paper, 1.12), t=0.14, mat=PAPER, bevel=0.05).move(0, -0.16, 0)
    p.group(m).turn(lean, "X").move(0, 1.7, 0)
    # sides, folded in
    for s in (-1, 1):
        a = [(s * f(0), 1.9, 0), (s * f(0), 1.7 + D0, 0), (s * f(h), -0.4 + D1, h), (s * f(h), -0.35, h)]
        c = [(s * (f(0) - 0.9), 4.4, 0), (s * (f(h) - 1.6), 3.8, h)]
        for v in ((a[0], c[0], c[1], a[3]), (c[0], a[1], a[2], c[1])):
            g = p.bm.faces.new([p.bm.verts.new(t) for t in v])
            g.normal_update()
            if g.normal.x * s < 0:
                g.normal_flip()
            p._paint((g,), shade(paper, 0.86), PAPER)
    p.box(W1, D1, 0.5, paper, mat=PAPER, bottom=True).move(0, D1 / 2 - 0.55, h - 0.5)
    p.sheet([(-f(0), 0), (f(0), 0), (f(h), h - 0.4), (-f(h), h - 0.4)], shade(paper, 0.45), t=0, mat=PAPER).move(0, 7.0, 0)
    # handle
    hz = 12.6
    arc_ = [(f(hz) + 0.5, 1.8, hz)] + [(math.cos(math.radians(t)) * (f(hz) + 0.35), fy(hz) - 0.5 - 1.2 * math.sin(math.radians(-t)), hz + math.sin(math.radians(t)) * 7.2) for t in range(-6, -175, -14)] + [(-f(hz) - 0.5, 1.8, hz)]
    p.wire(arc_, 0.12, TINC, TIN, k=5)
    for s in (-1, 1):
        p.tube(0.42, 0.3, TIND, 9, mat=TIN, axis="X").move(s * (f(hz) + 0.12) - (0.3 if s < 0 else 0), 1.8, hz)
    lantern(p, 0, 3.9, 1.0, HOT, fy(5.4) - 1.75, wire=0.4)
    awn(p, 0, 5.0, 3.6, 1.2, 0.6, 3, JADE, RICE, y=1.05, hem=0.3)
    # clothes line for napkins
    plant(p, -4.0, 1.35, 0.7, 0.75, LACQ, "#6fae3f")
    return p


def cell(p, x0, x1, z0, z1, y, color=STRAW):
    """A woven mat tied into the scaffold."""
    w, h = x1 - x0, z1 - z0
    p.sheet(rect(w, h, (x0 + x1) / 2, z0), color, t=0.12, mat=KNIT, scale=0.7, bevel=0.05, turned=True).move(0, y, 0)
    return p


def nm_scaffold():
    """Chopsticks and string, a kitchen on every floor, noodles drying in the draught. You can see right through."""
    p = Piece(115)
    w, h = 20, 18
    X = (-9.0, -3.1, 3.4, 9.0)
    r = p.rng
    for y, c in ((6.6, shade(BAMB, 0.62)), (0.0, BAMB)):
        for i, x in enumerate(X):
            chop(p, (x + r.uniform(-0.3, 0.3), y, 0.0), (x + r.uniform(-0.3, 0.3), y, h - (0.9 if y else 0.9)), 0.34, 0.42, shade(c, r.uniform(0.92, 1.08)), LACQ if y == 0 and i % 2 == 0 else None)
    for z in (7.4, 15.6):
        chop(p, (-11.6, -0.65, z + 0.2), (11.2, -0.65, z - 0.1), 0.30, 0.36, shade(BAMB, 0.95), JADE if z < 9 else None)
        for x in X:
            lash(p, x, -0.1, z, 0.62, 0.75, LACQ)
    chop(p, (-10.6, -1.15, 0.9), (4.4, -1.15, 8.6), 0.24, 0.30, shade(BAMB, 1.05))
    chop(p, (10.8, -1.1, 7.6), (-0.6, -1.1, 17.0), 0.24, 0.30, HONEY, LACQ)
    # floors
    p.box(18.8, 6.8, 0.35, HONEY, mat=WOOD, bottom=True).move(0, 3.1, 7.45)
    p.box(18.8, 6.8, 0.30, shade(HONEY, 0.7), mat=WOOD, bottom=False).move(0, 3.1, 0)
    cell(p, -8.7, -3.4, 0.4, 7.0, 6.2)
    cell(p, 3.7, 8.8, 8.0, 14.6, 6.2, "#a8542f")
    # downstairs: fire
    p.box(5.6, 3.0, 2.9, TIND, mat=TIN).move(0.2, 3.6, 0.3)
    p.panel(4.6, 0.75, PULSE, EMBER, 0.2, 2.05, 1.6, "unit")
    for s in (-1, 1):
        p.disc(0.28, 0.2, LACQ, 9, PLASTIC).move(0.2 + s * 1.9, 1.98, 2.7)
    lathe(p, [(0.5, 0), (1.5, 0.35), (2.05, 1.15, "#4a4442"), (1.95, 1.15), (1.4, 0.7, "#d98a2c", KNIT), (0, 0.95)], 14, "#2c2827", TIN).move(0.2, 3.2, 3.5)
    for a in (-0.9, -0.3, 0.35, 0.95):
        p.sheet([(a - 0.28, 3.2), (a + 0.28, 3.2), (a + 0.1, 4.0 + 0.5 * (1 - abs(a)))], "#ff7a1c", t=0, mat=PULSE).move(0.2, 1.7, 0)
    p.halo(0.2, 3.9, 3.0, EMBER, 1.4, 12, 0.7)
    cork(p, -2.0, 1.2, 0.3, 1.5, RICE, "#8a3a2a")
    p.stick((-1.5, 0.9, 2.1), (-0.4, 1.8, 4.7), 0.07, TINC, 4, TIN)
    cork(p, 2.6, 1.0, 0.3, 1.35, RICE, "#3f6f64")
    tin(p, 1.25, 2.9, TINC, JADE, n=12, lid=True)
    p.move(6.6, 3.0, 0.35)
    tin(p, 0.95, 1.6, TINC, RICE, n=10, lid=True)
    p.move(6.4, 3.0, 3.25)
    p.box(3.4, 2.4, 2.3, TEA, mat=WOOD).move(-6.4, 3.6, 0.3)
    for i in range(3):
        bowl(p, -7.3 + i * 0.95, 2.9, 2.6, 0.45, RICE, SOY, 7)
    for x, rr in ((4.6, 0.62), (6.0, 0.5), (7.3, 0.66)):
        pan(p, x, 0.2, 7.1, rr, ("#3a3432", "#8a5a34", "#3a3432")[int(x) % 3], n=9)
    # upstairs: noodles hung up to dry
    for k, (x0, x1) in enumerate(((-8.4, -3.7), (-2.5, 2.9))):
        p.stick((x0 - 0.2, 1.6, 14.4), (x1 + 0.2, 1.6, 14.4), 0.12, BAMB, 5, WOOD)
        n = round((x1 - x0) / 0.36)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            l = 4.7 + 0.35 * math.sin(i * 1.9) + (0.5 if k else 0)
            c = shade("#f0c878", r.uniform(0.86, 1.06))
            p.poly([(x - 0.11, 1.45, 14.5), (x + 0.11, 1.45, 14.5), (x + 0.12, 1.45 + 0.1 * math.sin(i), 14.5 - l), (x - 0.10, 1.45 + 0.1 * math.sin(i), 14.5 - l)], c, PLASTIC)
    p.neon([(-8.3, 15.0), (2.8, 15.0)], AMB, r=0.12, y=2.6, glow=6)
    cork(p, 0.2, 0.4, 7.8, 1.3, "#e0b13c", "#c03a24")
    win(p, 6.3, 9.4, 2.6, 2.8, "#ffb04a", RICE, y=6.1)
    p.printed("menu", 5.0, 11.6, 0.1, 6.0)
    garland(p, (-9.0, -0.8, 15.4), (9.0, -0.8, 15.2), 1.5, 6, 0.46)
    lantern(p, -10.6, 5.9, 0.85, HOT, -0.7, wire=0.5)
    lantern(p, 10.9, 13.6, 0.85, AMB, -0.7, wire=1.0)
    raft(p, w - 0.6, 7.6, h, BAMB, 0.7, 0.95)
    return p


def fishy(p, L=9.0, r=1.35, color=TINC, belly="#d9c9a0", mat=FOIL, k=10):
    """A sardine, head to the left, lying along x, resting at z = 0."""
    prof = [(0.0, 0.10), (0.05, 0.52), (0.13, 0.82), (0.26, 1.0), (0.45, 0.98), (0.66, 0.74), (0.83, 0.36), (0.91, 0.24)]
    m = p.mark()
    worm(p, [(-L / 2 + L * a, 0, 0) for a, _ in prof], [r * b for _, b in prof], color, mat, k)
    p.sheet([(L * 0.40, -0.16 * r), (L * 0.53, -0.95 * r), (L * 0.49, 0), (L * 0.54, 0.95 * r), (L * 0.40, 0.16 * r)], shade(color, 0.7), t=0.14, mat=PLASTIC, bevel=0.04)
    p.wire([(-L * 0.375 + 0.30 * r * math.cos(math.radians(a)), -r * 0.93, 0.95 * r * math.sin(math.radians(a)) * 0.8) for a in range(-70, 71, 20)], 0.05 * r, shade(color, 0.42), PLASTIC, k=4)
    return p.group(m)


def nm_sardine():
    """A sardine tin, rolled open. Everybody is in bed, one can't sleep."""
    p = Piece(116)
    w, h = 21.5, 15.5
    o = rrect(w, h, 3.2, 0, 0, n=7)
    i_ = rrect(w - 1.7, h - 1.7, 2.5, 0, 0.85, n=7)
    gold = "#c98f3c"
    p.sheet(o, TINC, t=8.4, mat=TIN, scale=0.5, holes=[i_], side_mat=TIN, bevel=0.22, edge_col=TINC)
    p.band(rrect(w - 0.75, h - 0.75, 2.9, 0, 0.375, n=7), 0.16, shade(TINC, 0.55), -0.012, mat=PLASTIC)
    p.sheet(offset(i_, -0.1), shade(gold, 0.85), t=0, mat=FOIL).move(0, 5.2, 0)
    # inside walls, gold lacquer
    n = len(i_)
    for a in range(n):
        q, s = i_[a], i_[(a + 1) % n]
        f = p._face([p.bm.verts.new(v) for v in ((q[0], 0.24, q[1]), (q[0], 5.2, q[1]), (s[0], 5.2, s[1]), (s[0], 0.24, s[1]))], gold, FOIL, ((0, 0), (0.7, 0), (0.7, 0.3), (0, 0.3)))
        f.normal_update()
        c = ((q[0] + s[0]) / 2, (q[1] + s[1]) / 2 - h / 2)
        if f.normal.x * c[0] + f.normal.z * c[1] > 0:
            f.normal_flip()
    # four sardines, one blanket each
    cloth = ((TARTAN, WHITE), (KNIT, "#c8452f"), (DENIM, "#5f86a8"), (KNIT, "#2f9f7e"))
    for j in range(4):
        z = 2.35 + j * 2.42
        L = 17.6
        flip = j % 2
        m = p.mark()
        fishy(p, L, 1.22, shade(TINC, (1.0, 0.92, 1.06, 0.96)[j]), mat=FOIL)
        ex = -L * 0.45
        if j == 2:
            p.eye(ex + 0.25, 0.22, 0.52, -0.95, iris="#ffb02e", n=16)
        else:
            p.wire([(ex + 0.25 + 0.46 * math.cos(math.radians(a)), -1.02, 0.28 + 0.34 * math.sin(math.radians(a))) for a in range(180, 361, 30)], 0.075, INK, PLASTIC, k=5)
        p.poly([(-L * 0.478, -0.62, -0.42), (-L * 0.40, -1.0, -0.62), (-L * 0.40, -1.02, -0.50), (-L * 0.478, -0.64, -0.30)], INK, PLASTIC)
        # blanket: a half pipe over the body with a folded hem
        mt, c = cloth[j]
        bl = [(1.62 * math.cos(math.radians(a)) - 0.1, 1.40 * math.sin(math.radians(a))) for a in range(250, 79, -19)]
        ext(p, [(q[0] if True else 0, q[1], c, mt) for q in bl], -L * 0.20, L * 0.36, c, mt, ends=False, crease=80)
        p.warp(lambda x, y, z_: (x, y, z_))
        ext(p, [(q[0] * 1.06, q[1] * 1.06, RICE, KNIT) for q in bl], -L * 0.235, -L * 0.16, RICE, KNIT, ends=False, crease=80)
        p.group(m)
        if flip:
            p.turn(180, "Z").warp(lambda x, y, z_: (x, y, z_))
            p.turn(180, "Y").turn(180, "X")
        p.move(0.0, 2.1, z)
        p.box(3.0, 2.2, 0.9, (RICE, "#e8b04a", RICE, "#d98a6a")[j], mat=KNIT, taper=0.82, bottom=True).move((-1 if not flip else 1) * L * 0.44, 2.6, z - 1.45)
    # the lid, rolled up on its key
    ro = h - 1.55
    sp = []
    for a in range(0, 541, 30):
        rr = 0.95 + 0.62 * a / 540
        sp.append((-rr * math.sin(math.radians(a)) * 1.0, rr * math.cos(math.radians(a))))
    sp = sp[::-1]
    ext(p, [(q[0], q[1], None, TIN) for q in sp], -w / 2 + 2.0, w / 2 - 2.0, TINC, TIN, ends=False, crease=60)
    p.move(0, -0.75, ro - 0.75)
    for s in (-1, 1):
        q = [(0.0, 0.0)] + sp[:13]
        f = p.bm.faces.new([p.bm.verts.new((s * (w / 2 - 2.0), a - 0.75, b + ro - 0.75)) for a, b in sp[:13]])
        f.normal_update()
        if f.normal.x * s < 0:
            f.normal_flip()
        p._paint((f,), shade(TINC, 0.35), TIN)
    p.stick((w / 2 - 3.0, -0.75, ro - 0.75), (w / 2 + 1.0, -0.75, ro - 0.75), 0.20, TIND, 6, TIN)
    p.wire([(w / 2 + 1.55 + 0.75 * math.cos(math.radians(a)), -0.75, ro - 0.75 + 1.05 * math.sin(math.radians(a))) for a in range(180, 540, 36)], 0.17, TIND, TIN, closed=True, k=6)
    p.neon([(-w / 2 + 2.4, ro - 2.65), (w / 2 - 2.4, ro - 2.65)], AMB, r=0.13, y=0.9, glow=6)
    # neighbours
    chop(p, (-w / 2 - 0.3, -0.6, 0.0), (-w / 2 - 0.3, -0.6, 11.4), 0.26, 0.32, BAMB, LACQ)
    lantern(p, -w / 2 - 0.3, 9.4, 0.95, HOT, -1.5, wire=0.6)
    return p


def nm_caps():
    """A picture made of bottle caps: a red sun going down behind jade hills. Three of the caps are windows."""
    p = Piece(117)
    nx, nz, s = 12, 8, 1.55
    w, h = 20, 15.5
    top = h - 1.1
    W, H = nx * s, nz * s * 0.90
    p.sheet(rect(w - 0.6, top), SOY, t=0.6, bevel=0.1)
    p.box(w - 1.2, 7.4, top, shade(SOY, 0.55), side=shade(TEA, 0.8)).move(0, 4.3, 0)
    pal = {"R": LACQ, "O": "#e0892c", "C": RICE, "J": JADE, "P": PINE, "T": "#b9bcbb", "H": "#d9a94c"}
    sun = (0.8, 4.5)
    port = {(2, 5): 1, (9, 2): 1, (4, 1): 1}
    r = p.rng
    for j in range(nz):
        n = nx - (j % 2)
        for i in range(n):
            x = (i - (n - 1) / 2) * s
            z = 1.05 + (j + 0.5) * s * 0.90
            hill = 1.1 + 2.0 * math.sin(i * 0.62 + 0.6) + 0.8 * math.sin(i * 1.3)
            hill2 = 2.6 + 1.7 * math.sin(i * 0.5 + 2.6)
            d = math.hypot((x - sun[0]) / s, (j - sun[1]) * 0.9)
            k = "J" if j < hill else ("P" if j < hill2 else ("R" if d < 2.35 else ("O" if d < 3.3 else "C")))
            if r.random() < 0.05:
                k = r.choice("THO")
            if (i, j) in port:
                p.panel(s * 1.5, s * 1.5, WINDOW, "#ffb04a", x, -0.02, z - s * 0.75, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
                p.sheet(circle(s * 0.98, 14, x, z), "#d9a94c", t=0.36, mat=TIN, holes=[circle(s * 0.70, 12, x, z)], bevel=0.08).move(0, -0.40, 0)
                continue
            mcap(p, x + r.uniform(-0.03, 0.03), z, s * 0.485, shade(pal[k], r.uniform(0.86, 1.12)), y=-0.02, n=8)
    # a frame of chopsticks, crossed at the corners
    for z in (0.75, top - 0.45):
        chop(p, (-w / 2 - 0.6, -0.45, z), (w / 2 + 0.6, -0.45, z + 0.1), 0.30, 0.36, BAMB, LACQ if z > 3 else None, tip_at=0.9)
    for x in (-w / 2 + 0.35, w / 2 - 0.35):
        chop(p, (x, -0.75, 0.0), (x, -0.75, top + 0.1), 0.30, 0.34, HONEY)
        for z in (0.75, top - 0.45):
            lash(p, x, -0.6, z, 0.52, 0.6, LACQ, axis="Y")
    # picture lights
    for x in (-5.6, 0.2, 6.0):
        p.wire([(x, 0.2, top - 0.2), (x, -1.5, top + 0.1), (x, -1.9, top - 0.45)], 0.08, TIND, TIN, k=4)
        p.tube(0.5, 0.5, TIND, 8, r2=0.18, mat=TIN).move(x, -1.9, top - 0.95)
        p.ball(0.26, "#ffc46a", 7, 3, NEON, z0=0.4).move(x, -1.9, top - 0.9)
        p.halo(x, top - 1.3, 1.6, "#ffb04a", -1.7, 9, 0.6)
    hung(p, w / 2 + 1.9, 5.6, 2.7, 6.6, -1, -1.3)
    X = w / 2 + 1.9
    p.neon([(X - 0.75, 11.3), (X + 0.75, 11.3), (X + 0.35, 9.6), (X - 0.35, 9.6)], AMB, r=0.09, y=-1.75, closed=True, glow=5)       # a glass
    p.neon([(X + 0.15, 10.4), (X + 0.62, 11.95)], AMB, r=0.07, y=-1.80, glow=4)
    for q, z in ((0.42, 8.55), (0.30, 7.55), (0.20, 6.75)):                                                                             # and what comes up in it
        p.neon(circle(q, 7, X + (0.25 if q == 0.30 else -0.12), z), HOT, r=0.085, y=-1.75, closed=True, glow=4.5)
    card(p, w, 8.0, h, RICE, 0.8, 1.1, layers=1)
    return p


def nm_fish():
    """The fishmonger's: enamel tiles, a counter under the roof, and a fish bone nobody can miss."""
    p = Piece(118)
    w, h = 18, 12
    top = h - 1.2
    p.sheet(rect(w, top), "#17443a", t=0.5, mat=PLASTIC, holes=[rrect(2.4, 2.2, 0.3, x, 1.1, n=1) for x in (-6.4, -3.2, 0, 3.2, 6.4)], bevel=0.08)
    p.panel(16.0, 2.6, WINDOW, "#ffb04a", 0, 0.45, 0.9, ((31, 0), (36, 0), (36, 1), (31, 1)))
    p.box(w - 0.4, 7.2, top, shade(PINE, 0.35), side=shade(PINE, 0.8), mat=PLASTIC).move(0, 4.2, 0)
    for x in [i * 1.5 for i in range(-5, 6)]:                      # tile joints
        p.decal(rect(0.07, top - 4.4, x, 4.2), "#0d2c26", PLASTIC, y=-0.015)
    for z in (4.2, 5.7, 7.2, 8.7):
        p.decal(rect(w - 0.4, 0.07, 0, z), "#0d2c26", PLASTIC, y=-0.018)
    p.decal(rect(w - 0.2, 0.5, 0, 3.6), LACQ, PLASTIC, y=-0.03)
    # the bone
    m = p.mark()
    y = -1.15
    c = MINT
    head = [(-9.6, -0.35), (-8.6, 1.5), (-6.9, 2.35), (-5.6, 2.1), (-5.1, 0.0), (-5.6, -2.0), (-7.0, -2.3), (-8.4, -1.7), (-9.4, -0.75), (-8.2, -0.55)]
    p.neon(head, c, r=0.19, y=y, closed=True, glow=5.5)
    p.neon(circle(0.55, 9, -7.4, 0.75), AMB, r=0.13, y=y, closed=True, glow=5)
    p.neon([(-5.1, 0.0), (0.5, 0.25), (7.3, 0.0)], c, r=0.19, y=y, glow=5.5)
    for i, l in enumerate((2.25, 2.4, 2.1, 1.65, 1.15)):
        x = -3.5 + i * 2.15
        p.neon([(x + 0.75, l), (x + 0.12, l * 0.55), (x, 0.12), (x + 0.12, -l * 0.5), (x + 0.75, -l * 0.92)], c, r=0.16, y=y, glow=5.5)
    p.neon([(7.3, 0.0), (9.9, 2.3), (9.2, 0.0), (9.9, -2.3)], c, r=0.19, y=y, closed=True, glow=5.5)
    for x, z in ((-6.9, 2.35), (-6.9, -2.3), (-1.35, 0.2), (2.95, 0.15), (7.3, 0.0)):
        p.stick((x, y + 0.1, z), (x, 0.0, z), 0.09, TIND, 4, TIN)
    p.group(m).move(0, 0, 7.05)
    # under the roof
    awn(p, 0, 4.0, 15.4, 1.9, 0.8, 11, JADE, RICE, hem=0.35)
    for i, x in enumerate((-8.2, 8.3)):
        lantern(p, x, 2.6 + i * 0.5, 0.72, (HOT, AMB)[i], -1.0, wire=0.7, tassel=False)
    tray(p, w, 8.0, h, TINC, 0.8, 1.2, band=JADE)
    return p


def basket(p, r, h, color=BAMB, x=0.0, y=0.0, z=0.0, n=26, a0=174, a1=366, lit=AMB):
    """One ring of a bamboo steamer: slats, two hoops, light leaking out underneath."""
    m = p.mark()
    sl = [shade(color, 0.94), shade(color, 1.04), shade(color, 0.82), shade(color, 1.0), shade(color, 0.90)]
    lathe(p, [(r - 0.10, 0.42), (r - 0.10, h - 0.30)], n, color, WOOD, a0, a1, stripes=sl, smooth_=False)
    for z0, k in ((0.30, 0.70), (h - 0.95, 0.65)):
        lathe(p, [(r - 0.1, z0), (r + 0.16, z0 + 0.03), (r + 0.16, z0 + k - 0.03), (r - 0.1, z0 + k)][0 if z0 < 1 else 0:], n, shade(color, 0.86), WOOD, a0, a1, scale=1.4)
    lathe(p, [(r - 0.75, 0.0), (r - 0.75, 0.34)], n // 2, lit, PULSE, a0, a1)
    lathe(p, [(r + 0.02, h - 0.28), (r - 0.1, h), (0.0, h)], n // 2, shade(color, 0.92), WOOD, a0, a1)
    for a in range(int(a0) + 20, int(a1) - 10, 52):
        t = math.radians(a)
        p._quad((math.cos(t - 0.055) * (r + 0.19), math.sin(t - 0.055) * (r + 0.19), 0.30), (-math.sin(t) * 0.11 * r, math.cos(t) * 0.11 * r, 0), (0, 0, h - 0.6), LACQ, KNIT, 1.4)
    return p.group(m).move(x, y, z)


def nm_steamer():
    """Three bamboo steamers, one on the other. The middle one stands open, supper is ready."""
    p = Piece(119)
    h = 16
    basket(p, 8.6, 4.6, BAMB, -0.3, 6.6, 0.0)
    basket(p, 7.7, 5.2, shade(BAMB, 0.92), 0.8, 6.4, 4.75)
    basket(p, 8.3, 4.6, shade(BAMB, 1.04), -0.4, 6.6, 10.1)
    lathe(p, [(8.75, 0.0), (8.9, 0.18), (8.9, 0.75), (8.75, 0.95), (0, 1.02)], 30, HONEY, WOOD, 172, 368, stripes=None)
    p.move(-0.4, 6.6, 14.8)
    # the open one: a hatch with dumplings
    m = p.mark()
    R = 7.75
    a0, a1 = 236, 304
    pts = [(math.cos(math.radians(a)) * (R + 0.10), math.sin(math.radians(a)) * (R + 0.10)) for a in range(a0, a1 + 1, 17)]
    for a, b in zip(pts, pts[1:]):
        f = p._face([p.bm.verts.new(v) for v in ((a[0], a[1], 1.1), (b[0], b[1], 1.1), (b[0], b[1], 4.0), (a[0], a[1], 4.0))], "#5a2f16", WOOD, ((0, 0), (1, 0), (1, 1), (0, 1)))
    p.panel(7.4, 2.7, PULSE, "#c9560e", 0, -R + 0.62, 1.15, "unit")
    for i, x in enumerate((-2.7, -0.9, 0.9, 2.7)):
        lathe(p, [(0.62, 0.0), (0.92, 0.28), (0.86, 0.72), (0.40, 1.14), (0.12, 1.32), (0.0, 1.22)], 9, "#f0dcae", PAPER, smooth_=True)
        p.move(x, -R + 0.05 + 0.06 * abs(x), 1.25)
    p.neon([(-3.7, -R - 0.25, 4.05), (3.7, -R - 0.25, 4.05)], AMB, r=0.12, glow=6)
    p.box(8.2, 1.4, 0.24, HONEY, mat=WOOD, bottom=True).move(0, -R - 0.15, 0.95)
    p.group(m).move(0.8, 6.4, 4.75)
    # doors downstairs
    for x, t in ((-3.9, -26), (3.4, 25)):
        hatch(p, x - 0.3, 6.6 - math.sqrt(8.55 ** 2 - x * x) - 0.05, 1.35, 1.9, 2.1, 0, glow="#ffb04a", frame=LACQ, turn=t * 1.02, sill=False)
    steam(p, 0.2, 11.1, 2.9, 3, 1.5, HOT, 6.6 - 8.3 - 0.42, 0.13, 5.5, 6, 0.30)
    for s in (-1, 1):
        lantern(p, s * 8.1, 7.7 if s > 0 else 8.0, 1.0, HOT if s < 0 else AMB, 0.6, wire=1.2)
    return p


def nm_drawers():
    """A spice cabinet, sixteen drawers. Some of them are let as balconies."""
    p = Piece(120)
    w, h = 18.5, 17
    top = h - 1.2
    nx, nz = 4, 4
    cw, ch = (w - 1.0) / nx, (top - 1.0) / nz
    wood = "#9a3a24"
    p.box(w, 7.8, top, shade(wood, 0.62), side=shade(wood, 0.7), mat=WOOD).move(0, 4.25, 0)
    p._quad((-w / 2, 0.30, 0), (w, 0, 0), (0, 0, top), shade(wood, 0.24), WOOD)
    for i in range(nx + 1):
        p.box(0.34, 0.5, top, shade(wood, 1.12), mat=WOOD).move(-w / 2 + 0.5 + cw * i, 0.25, 0)
    for j in range(nz + 1):
        p.box(w, 0.5, 0.32, shade(wood, 1.12), mat=WOOD, bottom=True).move(0, 0.22, 0.34 + ch * j)
    out = {(1, 2): 2.4, (3, 1): 2.9, (0, 0): 0.9, (2, 3): 1.5}
    lit = {(3, 3): 1, (0, 2): 1, (1, 0): 1}
    labels = ("#d9962e", JADE, RICE, "#c9502a", PINE, "#e0b13c")
    r = p.rng
    for i in range(nx):
        for j in range(nz):
            x, z = -w / 2 + 0.5 + cw * (i + 0.5), 0.72 + ch * j
            a, b = cw - 0.62, ch - 0.62
            if (i, j) in lit:
                win(p, x, z + 0.42, a - 0.9, b - 0.75, "#ffb04a", BAMB, y=0.25, sill=True)
                continue
            d = out.get((i, j), 0.0)
            if d:
                p._quad((x - a / 2 + 0.1, -0.02, z + b), (a - 0.2, 0, 0), (0, 0, 0.02), INK, WOOD)
                p.box(a - 0.16, d + 0.2, b * 0.72, shade(wood, 0.8), mat=WOOD, top="#2a130c", bottom=True).move(x, 0.2 - d / 2, z + 0.02)
                p.panel(a, b, WOOD, "#1c0d08", x, 0.22, z)
            hh = b * (0.80 if d else 1.0)
            p.sheet(rrect(a, hh, 0.12, x, z, n=2), shade(wood, r.uniform(0.90, 1.22)), t=0.34, mat=WOOD, bevel=0.10, turned=True).move(0, -d - 0.02, 0)
            lc = labels[(i * 5 + j * 3) % 6]
            p.sheet(rect(1.5, 0.95, x, z + hh * 0.60 - 0.2), lc, t=0.06, mat=PAPER, bevel=0.0).move(0, -d - 0.08, 0)
            p.tube(0.24, 0.42, "#d9a94c", 8, r2=0.30, mat=TIN, axis="Y").move(x, -d - 0.02, z + hh * 0.24)
            if d > 1:
                k = (i + j) % 3
                if k == 0:
                    plant(p, x - 0.8, z + b * 0.60, -d * 0.45, 1.05, LACQ, "#6fae3f")
                    cork(p, x + 0.9, -d * 0.5, z + b * 0.30, 1.35, RICE, "#3f6f64")
                elif k == 1:
                    for q in range(3):
                        p.ball(0.55, ("#d9482a", "#e0a030", "#8fae3a")[q], 8, 5, PLASTIC).move(x - 1.0 + q * 0.95, -d * 0.5, z + b * 0.78)
                else:
                    plant(p, x + 0.6, z + b * 0.6, -d * 0.45, 0.9, JADE, "#4f9f55")
    # chilli string and lanterns
    for k in range(7):
        z = top - 1.3 - k * 0.62
        for s in (-1, 1):
            p.tube(0.17, 0.80, (LACQ, "#e0531e")[(k + s) % 2], 5, r2=0.03, mat=PLASTIC).turn(180 - s * 32, "Y").move(-w / 2 - 0.35 + s * 0.12, -0.35, z)
    p.stick((-w / 2 - 0.35, -0.3, top - 5.6), (-w / 2 - 0.35, -0.3, top), 0.06, STRAW, 4, KNIT)
    lantern(p, w / 2 + 0.6, 12.4, 0.95, HOT, -0.9, wire=1.0)
    lantern(p, w / 2 + 0.5, 9.9, 0.70, AMB, -0.9, wire=0.6)
    p.neon([(-w / 2 + 0.4, h - 1.5), (w / 2 - 0.4, h - 1.5)], MINT, r=0.11, y=-0.5, glow=7)
    card(p, w, 8.2, h, JADE, 0.9, 1.2)
    return p


def fan_box(p, x, z, w=2.2, h=1.7, y=0.0, color=TINC):
    """Somebody's cooling."""
    p.box(w, 1.0, h, color, mat=TIN, bottom=True).move(x, y - 0.5, z)
    p.sheet(circle(h * 0.40, 14, x + w * 0.12, z + h / 2), "#1c1a1e", t=0, mat=PLASTIC).move(0, y - 1.02, 0)
    for i in range(3):
        a = math.tau * i / 3 + 0.4
        cx, cz = x + w * 0.12, z + h / 2
        p.poly([(cx, y - 1.05, cz), (cx + math.cos(a) * h * 0.36, y - 1.05, cz + math.sin(a) * h * 0.36), (cx + math.cos(a + 0.75) * h * 0.36, y - 1.05, cz + math.sin(a + 0.75) * h * 0.36)], shade(color, 0.7), PLASTIC)
    return p


def nm_flats():
    """Tin sheets, patched and painted. Eleven people, four awnings, one washing line."""
    p = Piece(121)
    w, h = 17, 17.5
    top = h - 1.3
    cols = ("#a34a2e", TINC, "#2d8a70", "#8f8a80")
    parts_ = ((-w / 2, 6.0, 0, 9.0, cols[0]), (-w / 2 + 6.0, 11.0, 0, 5.6, cols[3]), (-w / 2 + 6.0, 5.4, 5.6, top, cols[1]), (-w / 2, 6.0, 9.0, top, cols[2]), (-w / 2 + 11.4, 5.6, 5.6, top, cols[2]))
    for i, (x0, ww, z0, z1, c) in enumerate(parts_):
        p.sheet(rect(ww + 0.25, z1 - z0 + 0.2, x0 + ww / 2, z0), c, t=0.22, mat=TIN, scale=0.5, bevel=0.05, turned=i != 1).move(0, -0.08 * (i % 3), 0)
        for k in range(3):
            p.tube(0.10, 0.12, shade(c, 0.6), 6, mat=TIN, axis="Y").move(x0 + 0.4 + (ww - 0.8) * k / 2, -0.08 * (i % 3), z1 - 0.35)
    p.box(w - 0.3, 7.6, top, shade(TIND, 0.45), side="#7a3a28", mat=TIN).move(0, 4.1, 0)
    # windows, all different
    win(p, -5.6, 1.6, 2.6, 2.8, "#ffb04a", RICE, y=-0.1)
    awn(p, -5.6, 5.3, 3.9, 1.5, 0.75, 4, JADE, RICE, y=-0.2, hem=0.3)
    win(p, -5.4, 10.6, 3.0, 2.3, "#ff9a3a", LACQ, y=-0.2, n=2)
    awn(p, -5.4, 13.8, 4.3, 1.5, 0.75, 1, WHITE, None, y=-0.2, mat=TARTAN, hem=0.3)
    win(p, 0.1, 7.6, 2.2, 3.2, "#ffc46a", BAMB, y=-0.1)
    win(p, 5.7, 11.6, 2.2, 2.4, "#9affc8", RICE, y=-0.2)
    win(p, 2.7, 1.3, 1.6, 2.2, "#ffb04a", LACQ, y=-0.1, sill=False)
    win(p, 5.8, 1.3, 1.6, 2.2, "#ff9a3a", LACQ, y=-0.1, sill=False)
    awn(p, 4.2, 4.5, 6.2, 1.3, 0.6, 6, LACQ, RICE, y=-0.1, hem=0.3)
    # balcony on the right
    p.box(6.4, 2.6, 0.35, HONEY, mat=WOOD, bottom=True).move(5.3, -1.1, 5.9)
    rail_(p, 2.3, 8.3, 6.25, -2.3, 1.2, 1.2)
    win(p, 5.6, 6.7, 1.9, 3.0, "#ffb04a", RICE, y=-0.1, sill=False)
    cork(p, 3.4, -1.3, 6.25, 1.3, LACQ, "#e0b13c")
    plant(p, 7.6, 6.25, -1.5, 1.0, LACQ, "#6fae3f")
    fan_box(p, -1.0, 12.6, 2.4, 1.8, -0.1)
    fan_box(p, -7.4, 7.0, 2.2, 1.6, -0.1, "#c9c2ae")
    # pipe and washing
    p.tube(0.28, 11.8, "#c98a3a", 7, mat=TIN, open_=True)
    soft(p).move(-2.0, -0.5, 0)
    p.tube(0.28, 5.0, "#c98a3a", 7, mat=TIN, open_=True, axis="X")
    soft(p).move(-2.1, -0.5, 11.8)
    laundry(p, (-8.6, -1.6, 9.9), (1.6, -1.6, 9.5), 0.6, 5)
    lantern(p, 1.6, 13.3, 0.8, HOT, -0.8, wire=1.6)
    hung(p, w / 2 + 2.0, 9.3, 2.9, 4.6, -1, -1.2)
    X, Z = w / 2 + 1.95, 11.9
    out = [(X + 0.15 + math.cos(math.radians(a)) * 1.05, Z + math.sin(math.radians(a)) * 1.05) for a in range(62, 299, 34)]
    inn = [(X + 0.62 + math.cos(math.radians(a)) * 0.86, Z + math.sin(math.radians(a)) * 0.86) for a in range(262, 97, -41)]
    p.neon(out + inn, AMB, r=0.09, y=-1.65, closed=True, glow=5)
    p.neon([(X + 0.35, Z + 0.32), (X + 0.95, Z + 0.32), (X + 0.35, Z - 0.42), (X + 0.95, Z - 0.42)], HOT, r=0.075, y=-1.65, glow=4)
    p.neon([(X - 0.9, 9.95), (X + 0.9, 9.95)], HOT, r=0.075, y=-1.65, glow=4)
    card(p, w, 8.2, h, RICE, 0.9, 1.3)
    return p


# --- crowns -------------------------------------------------------------------------------------------------------------------
def nm_crown_can():
    """A water tower. It used to be soup, on warm days it still is."""
    p = Piece(131)
    for s in (-1, 1):
        for y, c in ((6.4, shade(BAMB, 0.6)), (0.6, BAMB)):
            chop(p, (s * 5.8, y, 0.0), (s * 3.7, y + (0.3 if y < 3 else -0.3), 7.0), 0.34, 0.40, c, LACQ if y < 3 else None)
    chop(p, (-6.4, 0.25, 1.4), (5.0, 0.25, 6.2), 0.20, 0.24, HONEY)
    chop(p, (6.4, 0.15, 1.4), (-5.0, 0.15, 6.2), 0.20, 0.24, HONEY)
    lash(p, 0, 0.2, 4.0, 0.5, 0.6, LACQ, axis="Y")
    for s in (-1, 1):
        lash(p, s * 4.4, 0.7, 5.1, 0.55, 0.6, LACQ)
    m = p.mark()
    raft(p, 10.4, 8.0, 7.7, BAMB, 0.8, 0.95)
    tin(p, 4.15, 9.6, TINC, "#b52e1e", n=28, lid=False, trim=RICE)
    q = p.last
    p.move(0, 4.2, 7.7)
    wrapped(p, "soup", 0, 4.2, 12.6, 4.22, 5.0, -90, n=10, on="#b52e1e")
    # the lid, bent up, and a funnel for a hat
    lathe(p, [(4.9, 0.0), (4.7, 0.12), (1.0, 3.0), (0.8, 3.15), (0.72, 5.1), (0.62, 5.1), (0.62, 3.6)], 22, "#a9adae", TIN, crease=50).move(0.2, 4.3, 17.2)
    p.turn(4, "Y", (0, 0, 17))
    p.bulb(-0.15, 22.75, 0.42, HOT, 4.2, glow=6)
    # ladder and pipe
    for x in (5.0, 5.9):
        p.stick((x, 1.4, 1.0), (x - 0.5, 1.6, 16.8), 0.09, HONEY, 4, WOOD)
    for k in range(11):
        z = 1.8 + k * 1.4
        u = (z - 1.0) / 15.8 * 0.5
        p.stick((4.95 - u, 1.35, z), (5.95 - u, 1.35, z), 0.07, BAMB, 4, WOOD)
    p.tube(0.32, 7.4, JADE, 8, mat=PLASTIC, open_=True)
    soft(p).move(-1.4, 3.0, 0)
    p.tube(0.45, 0.4, TIND, 8, mat=TIN, open_=True).move(-1.4, 3.0, 3.0)
    # tap, dripping light
    p.tube(0.22, 1.1, TIND, 7, mat=TIN, axis="Y").move(2.0, 0.9, 9.2)
    lantern(p, -5.6, 5.2, 0.95, HOT, 0.3, wire=0.8)
    lantern(p, 5.4, 5.6, 0.75, AMB, -0.4, wire=0.5)
    garland(p, (-5.7, -0.5, 7.4), (5.7, -0.5, 7.4), 1.5, 5, 0.40)
    return p


def nm_crown_lanterns():
    """The three big ones. When they go out, it is morning."""
    p = Piece(132)
    chop(p, (-0.6, 3.0, 0), (0.5, 3.0, 22.5), 0.50, 0.34, BAMB, LACQ, tip_at=0.93)
    chop(p, (-4.6, 4.2, 0), (0.3, 3.4, 17.0), 0.32, 0.30, shade(BAMB, 0.75))
    chop(p, (5.0, 4.2, 0), (0.0, 3.4, 13.0), 0.32, 0.30, shade(BAMB, 0.75))
    chop(p, (-8.6, 2.4, 19.0), (6.2, 2.4, 20.6), 0.26, 0.30, HONEY, JADE)
    chop(p, (9.4, 2.4, 12.5), (-4.0, 2.4, 13.9), 0.26, 0.30, HONEY)
    for x, z in ((0.32, 20.0), (0.1, 13.4)):
        lash(p, x, 2.7, z, 0.72, 0.9, LACQ)
    lantern(p, -4.7, 13.6, 3.7, HOT, 1.8, h=6.6, glow=2.1, wire=0.9, cap_=SOY)
    lantern(p, 5.3, 7.4, 2.9, AMB, 1.6, h=5.4, n=16, pleats=7, glow=2.1, wire=1.9)
    lantern(p, 5.0, 17.4, 1.55, MINT, 1.9, h=2.7, glow=2.4, wire=0.9)
    lantern(p, -2.4, 5.4, 1.5, AMB, 1.0, h=2.6, glow=2.4, wire=2.6)
    lantern(p, 8.6, 10.6, 0.8, HOT, 1.9, wire=1.0)
    lantern(p, -8.2, 16.9, 0.8, AMB, 2.2, wire=1.0)
    tin(p, 1.9, 2.2, TINC, LACQ, n=16)
    p.move(-0.4, 3.4, 0)
    tin(p, 1.2, 1.5, TINC, RICE, n=12)
    p.move(3.7, 2.4, 0)
    crate(p, -4.4, 1.6, 0, 3.0, 1.5, 2.0, JADE, 3, "#d98a2a")
    return p


def nm_crown_bowl():
    """The biggest helping in town."""
    p = Piece(133)
    R = 7.4
    p.tube(3.6, 1.2, TEA, 16, r2=3.2, mat=WOOD).move(0, 5.0, 0)
    lathe(p, [(3.0, 1.2, SOY), (3.0, 1.9, LACQ), (5.6, 3.3, LACQ), (6.75, 5.0, RICE), (7.05, 5.9, LACQ), (R, 7.9, "#e0b050"), (R + 0.14, 8.1, "#e0b050"), (R, 8.3, SOY), (R - 0.35, 8.1, SOY), (R - 0.7, 7.3, "#8a3a14", PULSE), (0, 7.3)], 36, LACQ, PLASTIC, crease=50)
    p.move(0, 5.0, 0)
    for k in range(9):                                           # a key pattern round the belly, cut from card
        a = math.radians(205 + k * 16.2)
        rr, zz = 6.93, 5.46
        p.sheet(circle(0.30, 6), LACQ, t=0, mat=PAPER).turn(math.degrees(a) + 90, "Z").move(math.cos(a) * rr, 5.0 + math.sin(a) * rr, zz)
    p.neon([(math.cos(math.radians(a)) * (R + 0.25), 5.0 + math.sin(math.radians(a)) * (R + 0.25), 8.15) for a in range(178, 364, 13)], HOT, r=0.15, glow=6)
    r = p.rng
    # noodles
    ncol = ("#f2c566", "#e8b352", "#f7d587")
    for i in range(9):                                            # a tangle in the bowl
        a = r.uniform(0, 6.28)
        c = (r.uniform(-4.0, 2.0), 3.4 + r.uniform(-1.6, 2.0))
        q = r.uniform(1.3, 2.4)
        worm(p, [(c[0] + math.cos(a + t * 0.85) * q, c[1] + math.sin(a + t * 0.85) * q * 0.7, 7.8 + 0.6 * math.sin(t * 1.3 + i) + 0.12 * i) for t in range(7)], [0.24] * 7, ncol[i % 3], PLASTIC, 5, caps=False)
    for i in range(3):                                            # one or two over the side
        x = -5.2 + i * 0.75
        yy = 5.0 - math.sqrt(max((R + 0.2) ** 2 - x * x, 0))
        worm(p, [(x + 1.2, yy + 2.2, 8.0), (x + 0.4, yy + 0.7, 8.75), (x, yy - 0.2, 8.4), (x - 0.05, yy + 0.05, 7.0), (x + 0.1, yy + 0.45, 5.6 - i * 0.7)], [0.23] * 5, ncol[i], PLASTIC, 5)
    for i in range(8):                                            # and a mouthful on its way up
        u = (i - 3.5) / 3.5
        worm(p, [(1.0 + u * 2.3, 3.4 + (i % 3) * 0.4, 7.4), (1.6 + u * 1.25, 3.2 + (i % 2) * 0.3, 10.4), (2.2 + u * 0.95, 3.0 + (i % 3) * 0.25, 13.4), (2.6 + u * 0.85, 2.9 + (i % 2) * 0.25, 15.5), (2.9 + u * 0.8, 3.3, 16.1)], [0.25] * 5, ncol[(i * 2) % 3], PLASTIC, 5)
    chop(p, (0.6, 2.5, 14.4), (12.2, 0.9, 21.2), 0.22, 0.46, LACQ, "#e0b050", tip_at=0.9)
    chop(p, (0.9, 3.7, 15.7), (11.0, 3.3, 22.6), 0.22, 0.46, LACQ, "#e0b050", tip_at=0.9)
    # egg, greens, something round
    lathe(p, [(0.0, -0.2), (1.35, 0.35, "#f3e6cc"), (1.55, 1.0, "#f3e6cc"), (1.2, 1.12, "#f3e6cc"), (0.95, 1.05, "#ff9a1c", PULSE), (0.0, 1.35)], 14, "#f3e6cc", PLASTIC).turn(38, "X").move(-3.4, 0.9, 8.4)
    p.halo(-3.4, 9.3, 1.8, AMB, 0.2, 10, 0.6)
    for i in range(5):
        o = [(0, 0), (0.42, 1.0), (0.30, 2.1), (0, 2.7), (-0.30, 2.1), (-0.42, 1.0)]
        p.sheet(o, shade("#5faa3a", 0.8 + 0.1 * i), t=0.08, mat=KNIT).turn(-48 + i * 17, "Y").move(-5.1 + i * 0.2, 2.2, 8.2)
    steam(p, -3.6, 12.6, 6.2, 3, 2.0, AMB, 3.6, 0.17, 6, 7, 0.55)
    return p


def nm_crown_teapot():
    """Tea is on. It has been on since Tuesday."""
    p = Piece(134)
    en = "#2a9b7c"
    # stove
    lathe(p, [(3.4, 0.0), (3.6, 0.3), (3.4, 2.4), (3.7, 2.7), (3.5, 2.9), (0, 2.9)], 16, TIND, TIN, a0=170, a1=370).move(0, 4.6, 0)
    p.panel(3.0, 1.1, PULSE, EMBER, 0, 1.1, 0.8, "unit")
    p.halo(0, 1.4, 2.6, EMBER, 0.9, 12, 0.7)
    lathe(p, [(3.9, 3.0, "#e0b050"), (4.1, 3.25), (5.35, 5.6), (5.7, 7.2, RICE), (5.66, 7.7), (5.25, 9.2), (4.1, 10.7), (2.9, 11.4, "#e0b050"), (2.95, 11.7, "#e0b050"), (2.7, 11.85), (1.6, 12.6), (0.55, 12.95, "#e0b050"), (0.5, 13.3, "#e0b050"), (0.85, 13.7, "#e0b050"), (0.6, 14.2, "#e0b050"), (0, 14.35)], 30, en, PLASTIC, crease=45)
    p.move(0, 4.6, 0)
    wrapped(p, "flower_c", 0, 4.6, 9.0, 5.32, 2.6, -104, r2=4.75, n=5, on=en)
    wrapped(p, "flower_b", 0, 4.6, 5.8, 5.2, 1.9, -70, r2=5.6, n=4, on=en)
    worm(p, [(-4.4, 4.0, 5.6), (-6.4, 3.8, 6.4), (-7.7, 3.6, 8.2), (-8.4, 3.5, 10.2), (-9.5, 3.4, 11.4)], [1.35, 1.05, 0.80, 0.68, 0.74], en, PLASTIC, 11)
    p.wire([(-9.2 - 0.5, 3.4, 11.5), (-9.35, 2.6, 11.0), (-9.0, 3.4, 10.7)], 0.12, "#e0b050", PLASTIC, k=4)
    # bail handle, wound with string
    a = [(math.cos(math.radians(t)) * 5.0, 4.4, 10.6 + math.sin(math.radians(t)) * 7.3) for t in range(180, -1, -15)]
    p.wire(a, 0.26, "#e0b050", TIN, k=6)
    worm(p, a[4:9], [0.48] * 5, BAMB, KNIT, 7)
    steam(p, -10.2, 12.6, 5.6, 3, 1.15, "#ffe0b0", 3.4, 0.14, 6, 7, 0.5)
    # cups and company
    for x in (5.6, 8.0):
        lathe(p, [(0.55, 0), (1.05, 0.5), (1.15, 1.5), (1.02, 1.5), (0.95, 1.2, "#c9701e"), (0, 1.2)], 12, en if x < 7 else LACQ, PLASTIC).move(x, 1.9, 0)
    cork(p, 7.0, 3.6, 0, 1.4, LACQ, "#e0b13c")
    chop(p, (9.7, 3.0, 0), (9.4, 3.0, 10.4), 0.16, 0.20, BAMB, LACQ)
    chop(p, (10.0, 2.7, 9.0), (6.6, 2.7, 9.6), 0.12, 0.14, HONEY)
    lantern(p, 7.0, 7.3, 0.95, HOT, 2.6, wire=1.4)
    return p


def nm_crown_umbrellas():
    """Roof terrace. Paper umbrellas, in case of soup."""
    p = Piece(135)
    rail_(p, -10.2, 10.2, 0.0, 0.0, 1.3, 1.7)
    p.stick((-6.0, 3.6, 0), (-6.0, 3.6, 6.0), 0.12, BAMB, 5, WOOD)
    umbrella(p, -5.8, 3.4, 9.0, 5.4, 2.4, LACQ, RICE, 18, 9.0, -7)
    umbrella(p, 3.9, 4.4, 12.2, 4.7, 2.2, JADE, "#e8dcb8", 16, 12.2, 5)
    umbrella(p, 8.0, 2.2, 6.2, 3.3, 1.5, "#e0a03a", RICE, 14, 6.2, 9)
    for x, c in ((-5.6, 0), (4.0, 1), (8.4, 0)):
        p.disc(1.25, 0.18, BAMB, 12, WOOD).turn(-90, "X").move(x + 0.9, 1.6, 1.5)
        p.stick((x + 0.9, 1.6, 0), (x + 0.9, 1.6, 1.35), 0.12, TIND, 5, TIN)
        cork(p, x - 0.9, 1.5, 0.0, 1.35, (LACQ, "#e0b13c")[c], ("#3f6f64", "#a3402a")[c])
        bowl(p, x + 0.8, 1.2, 1.55, 0.42, RICE, AMB, 7)
    cork(p, -2.6, 1.4, 0.0, 1.5, JADE, "#c9793a")
    garland(p, (-6.0, 1.4, 7.7), (3.9, 2.4, 10.9), 2.2, 6, 0.55)
    garland(p, (3.9, 2.4, 10.7), (8.3, 1.0, 5.6), 0.8, 3, 0.45)
    lantern(p, -9.4, 6.2, 0.95, HOT, 1.6, wire=1.7)
    plant(p, -9.4, 0.1, 0.6, 1.5, LACQ, "#5f9f3a")
    plant(p, 1.0, 0.1, 0.5, 1.2, JADE, "#6fae3f")
    return p


_o = [(math.cos(math.radians(a)) * 0.86, math.sin(math.radians(a))) for a in range(0, 360, 30)]
LETTERS = {"S": [([(0.72, 0.62), (0.42, 0.95), (-0.10, 1.0), (-0.60, 0.80), (-0.72, 0.42), (-0.40, 0.12), (0.35, -0.10), (0.72, -0.42), (0.60, -0.80), (0.10, -1.0), (-0.42, -0.95), (-0.72, -0.62)], False)],
           "O": [(_o, True)],
           "U": [([(-0.74, 1.0), (-0.74, -0.35), (-0.50, -0.84), (0.0, -1.0), (0.50, -0.84), (0.74, -0.35), (0.74, 1.0)], False)],
           "P": [([(-0.62, -1.0), (-0.62, 1.0), (0.20, 1.0), (0.66, 0.74), (0.72, 0.35), (0.50, 0.0), (0.10, -0.12), (-0.62, -0.12)], False)]}


def nm_crown_soup():
    """Four bottle caps and the only word that matters."""
    p = Piece(136)
    for x in (-10.2, -3.4, 3.4, 10.2):
        chop(p, (x, 2.6, 0), (x + 0.2, 2.2, 9.4), 0.26, 0.30, shade(BAMB, 0.72))
        chop(p, (x + 1.8, 6.0, 0), (x + 0.2, 2.6, 7.4), 0.22, 0.24, shade(BAMB, 0.55))
    chop(p, (-12.2, 1.9, 2.3), (12.4, 1.9, 2.1), 0.28, 0.34, BAMB, LACQ, tip_at=0.93)
    chop(p, (12.0, 1.9, 7.6), (-12.4, 1.9, 7.9), 0.28, 0.34, BAMB)
    for x in (-10.1, -3.3, 3.5, 10.3):
        lash(p, x, 2.0, 2.2, 0.5, 0.6, LACQ)
    cols = ("#5e1712", "#123f33", "#5e1712", "#4a2a14")
    for i, (ch, x, dz) in enumerate(zip("SOUP", (-9.0, -3.0, 3.0, 9.0), (0.25, -0.25, 0.2, -0.1))):
        m = p.mark()
        bcap(p, 0, 0, 3.05, cols[i], 0, n=26, top=shade(cols[i], 1.05))
        p.group(m).turn((-5, 4, -3, 6)[i], "Y").move(x, 1.6, 5.4 + dz)
        for pts, cl in LETTERS[ch]:
            p.neon([(x + a * 1.55, 5.4 + dz + b * 1.55) for a, b in pts], (HOT, AMB, HOT, HOT)[i], r=0.21, y=0.26, closed=cl, glow=5)
    steam(p, -3.0, 9.2, 3.4, 3, 1.3, AMB, 1.6, 0.13, 5.5, 6, 0.36)
    for s in (-1, 1):
        lantern(p, s * 12.4, 5.6, 0.85, HOT if s < 0 else AMB, 1.4, wire=1.1)
    return p


# --- the street ----------------------------------------------------------------------------------------------------------------
def straw(p, x, y, z0, z1, r=0.24, a=LACQ, b=RICE, n=8, step=0.62):
    """A striped drinking straw, standing."""
    k = max(2, round((z1 - z0) / step))
    prof = [(r, z0 + (z1 - z0) * i / k, (a, b)[i % 2], PLASTIC) for i in range(k + 1)]
    return lathe(p, prof, n, a, PLASTIC).move(x, y, 0)


def nm_lamp():
    """Street lamp: a bendy straw and two lanterns."""
    p = Piece(141)
    lathe(p, [(1.0, 0), (1.05, 0.12), (0.84, 0.42), (0.4, 0.5), (0, 0.5)], 16, JADE, PLASTIC)
    straw(p, 0, 0, 0.45, 6.6, 0.22)
    a = [(0, 0, 6.6), (0.08, 0, 7.0), (0.35, 0, 7.35), (0.8, 0, 7.55), (1.35, 0, 7.62)]
    worm(p, a, [0.27, 0.23, 0.27, 0.23, 0.26], RICE, PLASTIC, 8, cols=(LACQ, RICE))
    worm(p, [(1.35, 0, 7.62), (2.0, 0, 7.66), (2.6, 0, 7.70)], [0.22] * 3, LACQ, PLASTIC, 8, cols=(RICE, LACQ))
    lantern(p, 2.3, 5.75, 0.92, HOT, 0, wire=1.0)
    p.stick((-1.1, 0, 5.4), (0.2, 0, 5.5), 0.08, BAMB, 4, WOOD)
    lantern(p, -1.0, 4.3, 0.62, AMB, 0, wire=0.4)
    p.printed("lost_cat", 0.02, 2.3, 1.15, -0.27, -4, RICE)
    return p


def nm_tree():
    """Broccoli. The closest thing to a park."""
    p = Piece(142)
    tin(p, 1.05, 1.7, TINC, "#c9502a", n=14, lid=True)
    g = "#7fae58"
    worm(p, [(0, 0, 1.5), (-0.1, 0, 2.8), (0.1, 0, 4.0)], [0.50, 0.38, 0.42], g, PAPER, 8)
    for a in ((-1.25, -0.1, 4.6), (1.15, 0.1, 4.8), (0.1, -0.3, 5.6)):
        worm(p, [(0, 0, 3.3), (a[0] * 0.6, a[1], 3.9), a], [0.32, 0.26, 0.24], g, PAPER, 6, caps=False)
    r = p.rng
    for x, y, z, q in ((-1.75, 0.1, 4.9, 0.95), (-0.75, -0.3, 5.75, 1.0), (0.6, -0.35, 5.9, 1.08), (1.65, 0.1, 5.2, 0.92), (0.0, 0.2, 6.75, 0.95), (-0.3, -0.75, 4.95, 0.70), (0.95, -0.7, 5.0, 0.62)):
        p.ball(q, shade("#2f7d3c", r.uniform(0.85, 1.25)), 9, 6, KNIT, scale=1.4, squash=0.88)
        for v in p.last:
            v.co *= r.uniform(0.92, 1.08)
        soft(p).move(x, y, z)
    lantern(p, 1.75, 3.45, 0.42, AMB, -0.4, wire=0.9, tassel=False)
    lantern(p, -1.65, 3.0, 0.42, HOT, -0.4, wire=1.0, tassel=False)
    return p


def nm_wires():
    """Lanterns across the front of the houses, two poles, one evening's work."""
    p = Piece(149)
    chop(p, (-10.4, 0, 0), (-10.7, 0, 12.6), 0.24, 0.30, BAMB, LACQ, tip_at=0.90)
    chop(p, (10.4, 0, 0), (10.6, 0, 11.8), 0.24, 0.30, BAMB, JADE, tip_at=0.90)
    lash(p, -10.6, 0, 10.6, 0.42, 0.5, JADE)
    lash(p, 10.5, 0, 10.2, 0.42, 0.5, LACQ)
    a, b = Vector((-10.6, -0.3, 11.2)), Vector((10.5, -0.3, 10.6))
    line(p, a, b, 1.5, 12, 0.09)
    line(p, a - Vector((0, 0, 0.5)), b - Vector((0, 0, 0.5)), 2.6, 12, 0.07)
    for i in range(9):
        t = (i + 0.75) / 9.5
        q = a.lerp(b, t) - Vector((0, 0, 1.5 * 4 * t * (1 - t)))
        r = (0.70, 0.56, 0.62)[i % 3]
        lantern(p, q.x, q.z - r * 1.25, r, (HOT, AMB, HOT, HOT, AMB, HOT, MINT, HOT, AMB)[i], -0.35, n=8, pleats=2, glow=2.6, wire=0.25)
    return p


def nm_cart():
    """Soup on wheels."""
    p = Piece(143)
    p.box(4.0, 1.5, 1.7, JADE, mat=PLASTIC, side=PINE).move(0, 0.2, 1.0)
    p.decal(rect(4.0, 0.42, 0, 2.05), RICE, PAPER, y=-0.58)
    p.decal(rect(4.0, 0.14, 0, 1.75), LACQ, PAPER, y=-0.58)
    p.printed("fishbone", 0.2, 1.4, 0.55, -0.60, 0, JADE)
    p.box(4.6, 2.0, 0.2, BAMB, mat=WOOD, bottom=True).move(0, 0.1, 2.7)
    for x in (-1.15, 1.25):
        bcap(p, x, 0.75, 0.75, LACQ, -0.62, n=16)
    chop(p, (-3.9, -0.2, 1.5), (-1.8, -0.2, 2.5), 0.10, 0.10, BAMB, LACQ)
    tin(p, 0.72, 1.1, TINC, None, n=12, lid=False, wall="#d9553a")
    p.move(-1.0, 0.2, 2.9)
    p.ball(0.62, "#e8b24a", 8, 3, KNIT, z1=0.5, squash=0.5).move(-1.0, 0.2, 3.85)
    for i in range(3):
        bowl(p, 0.35, 0.0, 2.9 + i * 0.22, 0.42, RICE, SOY, 9)
    bottle(p, 1.15, -0.2, 2.9, 0.95, "#c9501e", n=7)
    bottle(p, 1.55, 0.0, 2.9, 0.75, JADE, n=7)
    umbrella(p, 0.4, 0.4, 5.6, 2.7, 1.1, LACQ, RICE, 14, 2.7, 4)
    lantern(p, -2.0, 4.65, 0.45, HOT, -0.5, wire=0.7, tassel=False)
    lantern(p, 2.55, 4.5, 0.45, AMB, -0.5, wire=0.7, tassel=False)
    cork(p, 2.9, 0.4, 0, 1.45, RICE, "#8a3a2a")
    return p


def nm_table():
    """Two bowls, four elbows."""
    p = Piece(144)
    lathe(p, [(1.45, 1.55), (1.5, 1.68), (1.25, 1.95), (0, 1.97)], 18, LACQ, PLASTIC)
    p.stick((0, 0, 0.1), (0, 0, 1.6), 0.16, TIND, 6, TIN)
    p.tube(0.85, 0.16, TIND, 12, r2=0.2, mat=TIN)
    for x, c, t in ((-2.35, "#3f6f64", LACQ), (2.35, "#d9a03a", JADE)):
        stool(p, x, 0.1, 0, 1.25, 0.66, JADE if x < 0 else "#e0a03a")
        cork(p, x * 0.97, 0.1, 1.3, 1.25, t, c)
    bowl(p, -0.7, -0.35, 1.97, 0.55, RICE, AMB, 10)
    bowl(p, 0.75, -0.3, 1.97, 0.55, RICE, "#c9502a", 10)
    chop(p, (-1.0, -0.6, 2.35), (-0.1, -0.7, 3.35), 0.05, 0.06, BAMB, n=4)
    bottle(p, 0.1, 0.25, 1.97, 1.1, JADE, n=7)
    straw(p, -3.6, 0.5, 0, 5.0, 0.16)
    chop(p, (-3.9, 0.5, 4.8), (0.3, 0.5, 5.4), 0.09, 0.09, BAMB)
    lantern(p, -0.4, 4.2, 0.62, HOT, 0.3, wire=0.35)
    return p


def nm_menu():
    """The menu. It is long. The answer is number four."""
    p = Piece(145)
    m = p.mark()
    p.sheet(rect(2.5, 3.5), SOY, t=0.25, mat=WOOD, bevel=0.07)
    p.printed("menu", 0, 1.85, 3.1, -0.03, 0, SOY)
    p.group(m).turn(8, "X").move(0, 0, 0.35)
    for s in (-1, 1):
        chop(p, (s * 1.32, -0.28, 0), (s * 1.24, 0.35, 4.6), 0.12, 0.13, BAMB, LACQ, tip_at=0.88)
    p.stick((-1.0, 0.3, 0.1), (-0.7, 1.4, 3.0), 0.09, HONEY, 4, WOOD)
    chop(p, (-1.7, 0.1, 4.15), (1.7, 0.1, 4.25), 0.10, 0.10, BAMB)
    lantern(p, 1.65, 3.4, 0.40, HOT, 0.0, wire=0.3, tassel=False)
    p.neon([(-1.0, 5.0), (0.9, 5.0)], AMB, r=0.07, y=0.0, glow=5)
    p.neon([(0.4, 5.4), (0.95, 5.0), (0.4, 4.6)], AMB, r=0.07, y=0.0, glow=5)
    for x in (-0.8, 0.5):
        p.stick((x, 0.05, 4.2), (x, 0.05, 5.0), 0.04, TIND, 4, TIN)
    return p


def nm_crates():
    """Empties."""
    p = Piece(146)
    crate(p, -1.4, 0, 0, 3.0, 1.5, 1.7, LACQ, 4, "#2f9e6e")
    crate(p, 1.7, 0.1, 0, 2.7, 1.5, 1.7, JADE, 3, "#d98a2a", caps=RICE)
    m = p.mark()
    crate(p, 0, 0, 0, 2.8, 1.4, 1.6, "#d9962e", 4, "#c9502a", caps=RICE)
    p.group(m).turn(-4, "Y").move(-1.0, 0.1, 2.05)
    bottle(p, 3.6, 0.4, 0, 2.0, "#7fbf9a", n=8)
    bottle(p, 4.1, 0.0, 0, 1.6, "#d98a2a", n=8, cap_=JADE)
    return p


def nm_sauce():
    """Hot, hotter, sorry."""
    p = Piece(147)
    for x, y, c, h, t, k in ((-1.2, 0.2, "#c42e18", 3.0, LACQ, 1.0), (0.4, -0.2, "#e0a020", 2.5, "#e0a020", 0.92), (1.7, 0.2, "#4f8f2e", 2.1, "#e8dcb8", 0.80)):
        r = 0.62 * k
        lathe(p, [(r * 0.9, 0), (r, 0.12), (r, h * 0.45), (r * 0.88, h * 0.52), (r, h * 0.60), (r, h * 0.84), (r * 0.62, h * 0.90, shade(c, 0.6)), (r * 0.62, h * 0.97, shade(c, 0.6)), (r * 0.42, h * 0.97, t), (0.06, h * 1.32), (0, h * 1.32)], 12, c, PLASTIC).move(x, y, 0)
    wrapped(p, "green_dot", -1.2, 0.2, 2.15, 0.62, 0.55, -85, n=3, on="#c42e18")
    p.sheet(circle(0.36, 8, -1.2, 1.0), RICE, t=0, mat=PAPER).move(0, -0.45, 0)
    return p


def nm_dishes():
    """Washing up. Later."""
    p = Piece(148)
    x = 0.0
    r = p.rng
    z = 0.0
    p.tube(1.35, 0.35, TEA, 12, mat=WOOD)
    z = 0.35
    for i in range(8):
        q = 1.30 - i * 0.05 + r.uniform(-0.1, 0.1)
        x += r.uniform(-0.13, 0.17)
        c = (RICE, LACQ, RICE, JADE, "#e0b050", RICE, LACQ, RICE)[i]
        lathe(p, [(q * 0.45, 0), (q * 0.45, 0.12), (q * 0.92, 0.42, (LACQ, RICE)[i % 2]), (q, 0.62), (q * 0.93, 0.62), (0, 0.55)], 10, c, PLASTIC)
        p.turn(r.uniform(-4, 4), "Y").move(x, 0, z)
        z += 0.47
    chop(p, (x - 0.4, -0.2, z), (x + 0.9, 0.1, z + 1.6), 0.07, 0.08, BAMB, LACQ, n=5)
    chop(p, (x + 0.1, 0.2, z), (x - 0.7, 0.1, z + 1.7), 0.07, 0.08, BAMB, LACQ, n=5)
    lathe(p, [(0.75, 0), (0.95, 0.25), (1.0, 1.1), (0.9, 1.1), (0, 0.9)], 12, "#d9962e", PLASTIC).move(2.1, 0.2, 0)
    for k in range(4):
        p.ball(0.34 - 0.04 * k, "#dfeee6", 7, 4, BUBBLE).move(1.75 + 0.28 * k, 0.0, 1.15 + 0.12 * (k % 2))
    return p


# --- traffic ----------------------------------------------------------------------------------------------------------------------
def nm_trike():
    """Noodle cup on three wheels, still steaming. It drives to the right."""
    p = Piece(151)
    p.box(5.2, 1.7, 0.28, BAMB, mat=WOOD, bottom=True).move(0, 0, 0.75)
    for x, r in ((-1.55, 0.62), (1.95, 0.55)):
        bcap(p, x, r, r, SOY, -0.86, n=16, top="#3b9a80")
    cup(p, 0.95, 1.30, 2.5, RICE, LACQ, 20, zone=(0.62, 0.80))
    p.move(-1.35, 0.1, 1.03)
    wrapped(p, "noodle", -1.35, 0.1, 1.95, 1.08, 0.78, -88, r2=1.16, n=6, on=RICE)
    m = p.mark()
    p.tube(1.42, 0.10, "#e0b050", 16, mat=FOIL)
    p.group(m).turn(-24, "Y").move(-1.65, 0.1, 3.85)
    for i in range(5):
        worm(p, [(-1.7 + i * 0.32, -0.55, 3.35), (-1.85 + i * 0.32, -1.05, 3.72), (-1.9 + i * 0.32, -1.22, 3.15 - 0.2 * (i % 2))], [0.10] * 3, "#f2c566", PLASTIC, 4)
    # driver under a canopy
    p.box(1.0, 1.2, 0.7, LACQ, mat=PLASTIC).move(0.75, 0, 1.03)
    cork(p, 0.85, 0.0, 1.55, 1.05, LACQ, "#3f6f64")
    p.stick((2.0, 0, 1.0), (1.65, 0, 2.6), 0.07, TINC, 5, TIN)
    p.stick((1.35, -0.5, 2.65), (1.75, 0.5, 2.55), 0.06, SOY, 4, PLASTIC)
    for x in (0.05, 2.15):
        p.stick((x, -0.6, 1.0), (x + 0.02, -0.6, 4.1), 0.06, BAMB, 4, WOOD)
    awn(p, 1.1, 4.45, 2.7, 1.5, 0.45, 5, JADE, RICE, y=0.75, hem=0.25)
    p.bulb(2.62, 1.45, 0.20, "#ffe0a0", -0.35, glow=5)
    lantern(p, -2.85, 1.75, 0.36, HOT, -0.4, wire=0.2, tassel=False)
    return p


def nm_bus():
    """Sardine express. Standing room only."""
    p = Piece(152)
    L, H = 8.6, 2.9
    o = rrect(L, H, 0.95, 0, 0.75, n=4)
    hs = [rrect(1.0, 0.95, 0.16, -3.0 + i * 1.32, 2.25, n=2) for i in range(5)]
    p.sheet(o, TINC, t=2.2, mat=TIN, holes=hs, side_mat=TIN, bevel=0.14, edge_col=TINC).move(0, -1.1, 0)
    p.panel(6.6, 1.1, WINDOW, "#ffb04a", -0.35, -0.95, 2.2, ((3, 0), (8, 0), (8, 1), (3, 1)))
    p.decal([(-L / 2 + 0.05, 1.05), (L / 2 - 0.05, 1.05), (L / 2 - 0.05, 2.0), (-L / 2 + 0.05, 2.0)], LACQ, PAPER, y=-1.12)
    p.printed("fishbone", -1.0, 1.52, 0.72, -1.15, 0, LACQ)
    p.decal(rect(L - 0.1, 0.10, 0, 0.98), RICE, PAPER, y=-1.13)
    # the windscreen looks where it drives
    p.sheet(rrect(1.15, 1.25, 0.25, 3.45, 2.0, n=2), "#2b3a40", t=0, mat=GLASS).move(0, -1.13, 0)
    for x in (-2.7, 2.5):
        bcap(p, x, 0.72, 0.72, SOY, -1.05, n=18, top="#b9bcbb")
    # rolled lid, luggage
    sp = [(0.42 * (1 - a / 500) * math.cos(math.radians(a)) , 0.42 * (1 - a / 500) * math.sin(math.radians(a))) for a in range(-90, 271, 30)]
    m = p.mark()
    p.tube(0.46, 2.0, TINC, 12, mat=TIN, axis="Y")
    soft(p).move(-3.6, 1.0, 4.0)
    p.group(m)
    crate(p, -1.6, -0.7, 3.65, 1.9, 0.8, 1.2, JADE, 3, "#d98a2a", tall=1.15)
    p.box(1.3, 1.1, 0.8, "#c9793a").move(0.3, 0, 3.65)
    tin(p, 0.45, 0.85, TINC, LACQ, n=9)
    p.move(1.45, 0, 3.65)
    garland(p, (-3.6, -0.9, 4.7), (3.6, -0.9, 3.9), 0.35, 4, 0.22)
    p.bulb(4.28, 1.35, 0.22, "#ffe0a0", -0.75, glow=5)
    p.bulb(-4.3, 1.35, 0.15, HOT, -0.75, glow=4)
    return p


def nm_delivery():
    """It came by umbrella."""
    p = Piece(153)
    umbrella(p, 0, 0, 3.6, 2.5, 1.15, LACQ, RICE, 14, 2.0, 0)
    m = p.mark()
    a, b, h = 0.85, 1.2, 1.75
    p.box(2 * a, 1.3, h, RICE, mat=PAPER, taper=b / a, side=shade(RICE, 0.8), bottom=True)
    p.sheet(circle(0.52, 14, 0, 0.95), LACQ, t=0, mat=PAPER).turn(9, "X").move(0, -0.86, 0)
    dumpling(p, 0, 0.88, 0.75, AMB, -0.93, 0.035, 5)
    p.wire([(-1.2, 0, 1.5), (-0.9, 0, 2.3), (0, 0, 2.7), (0.9, 0, 2.3), (1.2, 0, 1.5)], 0.05, TINC, TIN, k=4)
    p.group(m).turn(6, "Y").move(0.1, 0, -0.35)
    lantern(p, 1.7, 1.7, 0.32, HOT, 0, wire=1.6, tassel=False)
    p.bulb(-1.35, 0.95, 0.13, MINT, -0.6, glow=5)
    return p


def nm_sky():
    """A paper lantern let go on somebody's birthday. Red, so that nobody takes it for a coin."""
    p = Piece(154)
    c = lambda f, w: paperlight(HOT, f, w)
    lathe(p, [(0.60, 0.0, c(1.0, 1.0)), (0.88, 0.55, c(1.0, 0.92)), (1.12, 1.35, c(0.80, 0.52)), (1.14, 1.95, c(0.55, 0.20)), (0.92, 2.55, c(0.36, 0.04)), (0.48, 2.95, c(0.24, 0)), (0.0, 3.02, c(0.20, 0))], 8, HOT, PULSE, blend=True, smooth_=False)
    p.tube(0.58, 0.10, SOY, 8, mat=PLASTIC).move(0, 0, -0.10)
    p.ball(0.20, "#ffd890", 6, 4, NEON).move(0, 0, 0.16)
    p.halo(0, 0.7, 2.7, "#ff5a20", -0.7, 10, 0.55)
    return p


# --- the street itself, and the kitchens under it --------------------------------------------------------------------------------
def street(p, kind):
    """24 m of market street: chopping boards on a tin tray. Its edge is a paper label, so that the distances can be read on it."""
    L = 24.0
    r = p.rng
    x0, x1 = -L / 2, L / 2
    # surface
    n = 6
    p._quad((x0, -2.8, 0), (L, 0, 0), (0, 7.4, 0), "#8a5a32", WOOD, 0.55)
    p._quad((x0, 4.6, 0.0), (L, 0, 0), (0, 2.6, 0), "#5d3420", WOOD, 0.7)
    for i in range(n):                                             # seams between the boards
        p._quad((x0 + L / n * (i + 0.5) - 0.06, -2.8, 0.02), (0.12, 0, 0), (0, 7.4, 0), "#2b160d", PAPER)
    ext(p, [(7.2, 0.0), (7.2, 0.40), (7.3, 0.50), (8.1, 0.50), (8.2, 0.02)], x0, x1, "#d6bb86", PLASTIC, ends=False, crease=30)
    p._quad((x0, 8.2, 0.02), (L, 0, 0), (0, 10.6, 0), "#4a1a16", PLASTIC, 0.8)
    for i in range(4):                                             # chopsticks for lane markings
        p._quad((x0 + 1.2 + i * 6.0, 13.2, 0.05), (3.6, 0, 0), (0, 0.34, 0), "#e2c78e", PAPER)
    for y in (8.7, 18.1):
        p._quad((x0, y, 0.05), (L, 0, 0), (0, 0.22, 0), "#d9a94c", PAPER)
    ext(p, [(18.8, 0.0), (18.8, 0.40), (18.9, 0.50), (19.9, 0.50), (20.0, 0.02)], x0, x1, "#d6bb86", PLASTIC, ends=False, crease=30)
    p._quad((x0, 20.0, 0.0), (L, 0, 0), (0, 14.0, 0), "#5d3420", WOOD, 0.6)
    # the edge: rolled rim, label, board
    y = -3.0
    ext(p, [(y + 0.36, -0.42), (y + 0.02, -0.38), (y - 0.13, -0.24), (y - 0.13, -0.08), (y + 0.02, 0.04), (y + 0.3, 0.04)], x0, x1, TINC, TIN, ends=False, crease=80)
    lab = [(y, -2.02), (y, -1.86), (y, -1.78), (y, -0.60), (y, -0.52), (y, -0.38)]
    ext(p, [(q[0], q[1], c, PAPER) for q, c in zip(lab, (LACQ, RICE, RICE, RICE, LACQ, LACQ))], x0, x1, RICE, PAPER, ends=False)
    k = FLUTES / 0.62
    p._quad((x0, y + 0.10, -2.72), (L, 0, 0), (0, 0, 0.70), CORE, EDGE, uv=((0, 0), (L * k, 0), (L * k, FLUTES * 1.0), (0, FLUTES * 1.0)))
    p._quad((x0, y + 0.02, -2.86), (L, 0, 0), (0, 0, 0.14), "#e8c890", PAPER)
    p._quad((x0, y + 4.0, -2.86), (L, 0, 0), (0, -4.0, 0), shade(TEA, 0.6), CARD)
    # below: a wall set back, a floor, pillars
    top, z1, y0 = -2.86, -9.0, -1.9
    wh = top - z1
    if kind == "a":
        hs = [rrect(3.5, 1.9, 0.25, x, z1 + 2.3, n=2) for x in (-9.0, -3.0, 3.0, 9.0)]
        p.sheet(rect(L, wh, 0, z1), "#6a2f22", t=0.5, mat=TIN, holes=hs, bevel=0.06, turned=True).move(0, y0, 0)
        for i, x in enumerate((-9.0, -3.0, 3.0, 9.0)):              # basement kitchens
            j = 40 + i * 3
            p.panel(3.6, 2.0, WINDOW, ("#ffb04a", "#ff9a3a", "#ffc46a", "#ffb04a")[i], x, y0 + 0.5, z1 + 2.25, ((j, 0), (j + 2, 0), (j + 2, 1), (j, 1)))
            p.box(4.1, 0.9, 0.22, HONEY, mat=WOOD, bottom=True).move(x, y0 - 0.35, z1 + 2.02)
            if i % 2:
                awn(p, x, z1 + 5.3, 4.4, 1.0, 0.55, 4, JADE, RICE, y=y0, hem=0.28)
        plant(p, -10.0, z1 + 2.25, y0 - 0.5, 0.8, LACQ, "#6fae3f")
        for x, q in ((-3.6, 0.42), (-2.7, 0.34)):
            tin(p, q, 0.8, TINC, LACQ if q > 0.4 else RICE, n=8)
            p.move(x, y0 - 0.4, z1 + 2.24)
        bottle(p, 8.4, y0 - 0.4, z1 + 2.24, 1.1, "#d98a2a", n=6)
        bottle(p, 9.0, y0 - 0.3, z1 + 2.24, 0.9, JADE, n=6)
        for x, z, c in ((-6.0, z1 + 4.4, HOT), (0.0, z1 + 4.2, AMB), (6.0, z1 + 4.4, HOT)):
            lantern(p, x, z, 0.72, c, y0 - 0.9, wire=0.8)
    if kind == "b":
        hs = [circle(2.05, 20, x, z1 + 3.2) for x in (-6.0, 6.0)]
        p.sheet(rect(L, wh, 0, z1), "#1d5f4e", t=0.5, mat=PLASTIC, holes=hs, bevel=0.06).move(0, y0, 0)
        for x in (-6.0, 6.0):                                      # drains
            lathe(p, [(2.02, -1.6, "#241a18"), (2.02, 0.0, TIND), (2.10, 0.42, TINC), (2.44, 0.42, TINC), (2.40, 0.0)], 20, TIND, TIN, crease=50)
            p.turn(90, "X").move(x, y0, z1 + 3.2)
            p.sheet(circle(2.1, 18, x, z1 + 3.2), "#150c0c", t=0, mat=PLASTIC).move(0, y0 + 1.6, 0)
            for q in (-1.1, -0.37, 0.37, 1.1):
                l = math.sqrt(2.0 ** 2 - q * q)
                p.stick((x + q, y0 + 0.2, z1 + 3.2 - l), (x + q, y0 + 0.2, z1 + 3.2 + l), 0.10, TIND, 5, TIN)
            p.neon(circle(1.35, 12, x, z1 + 3.2), MINT if x < 0 else AMB, r=0.12, y=y0 + 1.3, closed=True, glow=8)
        ext(p, [(-3.25, -0.28), (-3.45, -0.1), (-3.45, 0.14), (-3.25, 0.30), (-3.05, 0.30)], x0, x1, "#c98a3a", TIN, ends=False).move(0, 0, top - 0.75)
        for x in (-10.5, -1.6, 1.6, 10.5):
            p.box(0.5, 1.7, 0.75, TIND, mat=TIN, bottom=True).move(x, -2.65, top - 1.1)
        crate(p, -1.3, -3.0, z1, 2.4, 1.3, 1.3, LACQ, 3, "#2f9e6e")
        crate(p, 1.3, -3.0, z1, 2.4, 1.3, 1.3, "#d9962e", 3, "#c9502a", caps=RICE)
        crate(p, 0.1, -2.9, z1 + 2.05, 2.2, 1.1, 1.2, JADE, 0)
        p.printed("this_way_up", 9.9, z1 + 1.6, 1.3, y0 - 0.02, 2, "#1d5f4e")
    if kind == "c":
        p.sheet(rect(L, wh, 0, z1), "#4b2a1b", t=0.5, bevel=0.06).move(0, y0 + 1.2, 0)
        for i, x in enumerate((-11.9, -5.6, 0.2, 6.3, 11.9)):      # chopstick props
            chop(p, (x, y0 - 0.2, z1), (x, y0 - 0.2, top), 0.28, 0.28, shade(BAMB, (1, 0.9, 1.06, 0.95, 1)[i]))
        p.box(L, 1.5, 0.25, HONEY, mat=WOOD, bottom=True).move(0, y0 + 0.4, z1 + 3.0)
        for i in range(8):                                          # stores
            x = -10.6 + i * 2.9 + (0.4 if i > 1 else 0)
            q = i % 4
            if q == 0:
                tin(p, 0.95, 2.1, TINC, (LACQ, "#d9962e")[i // 4], n=12)
                p.move(x, y0 + 0.3, z1 + 3.25)
            elif q == 1:
                for k in range(3):
                    bottle(p, x - 0.75 + k * 0.72, y0 + 0.2, z1 + 3.25, 2.0, (JADE, "#d98a2a", "#7fbf9a")[k], n=7)
            elif q == 2:
                p.ball(0.62, "#d9702a", 9, 5, PLASTIC, squash=0.8).move(x - 0.4, y0 + 0.2, z1 + 3.7)
                p.ball(0.55, "#8fae3a", 9, 5, PLASTIC, squash=0.8).move(x + 0.6, y0 + 0.1, z1 + 3.65)
            else:
                for k in range(3):
                    bowl(p, x, y0 + 0.2, z1 + 3.25 + k * 0.3, 0.72, (RICE, JADE, RICE)[k], SOY, 9)
        for x, c in ((-8.8, LACQ), (3.3, JADE), (9.2, "#c9502a")):
            p.ball(1.25, "#b98a52" if c != JADE else "#a87a44", 10, 6, KNIT, squash=0.95).move(x, y0 + 0.1, z1 + 1.0)    # sacks
            p.tube(0.34, 0.5, c, 7, r2=0.55, mat=KNIT).move(x, y0 + 0.1, z1 + 2.05)
        cork(p, -2.8, y0 - 0.3, z1, 1.55, RICE, "#a3402a")
        win(p, -2.6, z1 + 0.5, 1.5, 1.7, "#ffb04a", BAMB, y=y0 + 1.2, sill=False)
        garland(p, (x0, y0 - 1.0, top - 0.35), (x1, y0 - 1.0, top - 0.35), 1.1, 6, 0.42)
    # floor under it: a tin tray, then stacked tins all the way down
    ext(p, [(-3.35, -1.15), (-3.55, -1.02), (-3.55, -0.86), (-3.35, -0.76, "#a8321f", PLASTIC), (-3.35, -0.34), (-3.55, -0.24), (-3.58, -0.08), (-3.44, 0.0), (0.0, 0.0)], x0, x1, TINC, TIN, ends=False, crease=60).move(0, 0, z1)
    p._quad((x0, 0, z1 - 1.15), (L, 0, 0), (0, -3.3, 0), shade(TIND, 0.5), TIN)
    z2 = z1 - 1.15
    p.box(L, 1.0, 20, "#24100d").move(0, 5.4, z2 - 20)
    cols = (LACQ, RICE, JADE, "#d9962e")
    for i, x in enumerate((-8.0, 0.0, 8.0)):
        prof = []
        for k in range(3):
            b = z2 - 20 + k * 6.6
            prof += [(1.70, b), (1.70, b + 0.26), (1.50, b + 0.34, cols[(i * 2 + k + (kind == "b")) % 4], PAPER), (1.50, b + 6.30), (1.70, b + 6.38)]
        lathe(p, prof, 7, TINC, TIN, crease=50, a0=178, a1=362).move(x, -0.4, 0)
        for k, nm, q in {"a": ((1, "noodle", 1.7), (2, "soup", 3.4), (1, "noodle", 1.7)), "b": ((2, "fizz", 1.9), (1, "soup", 3.4), (2, "fruit", 2.6)), "c": ((0, "soup", 3.4), (1, "fruit", 2.6), (1, "milk", 2.8))}[kind][i:i + 1]:
            wrapped(p, nm, x, -0.4, z2 - 20 + k * 6.6 + 3.35, 1.55, q, -90, n=6, on=cols[(i * 2 + k + (kind == "b")) % 4], out=0.04)
    garland(p, (-12.0, -2.4, z2 - 0.6), (0.0, -2.4, z2 - 0.6), 1.8, 3, 0.45, (AMB, HOT) if kind != "b" else (HOT, MINT))
    for v in p.bm.verts:                                           # exactly 24 m, whatever hangs at the ends
        v.co.x = min(max(v.co.x, x0), x1)
    return p.cut_x(3.0)


def nm_deck_a():
    return street(Piece(161), "a")


def nm_deck_b():
    return street(Piece(162), "b")


def nm_deck_c():
    return street(Piece(163), "c")


NEON_POWER = 16.0
PROPS = [("nm_stall", nm_stall, 1.0), ("nm_grill", nm_grill, 1.0), ("nm_bottles", nm_bottles, 1.0), ("nm_can", nm_can, 1.0), ("nm_cups", nm_cups, 1.0), ("nm_egg", nm_egg, 1.0), ("nm_takeaway", nm_takeaway, 1.0), ("nm_scaffold", nm_scaffold, 1.0), ("nm_sardine", nm_sardine, 1.0), ("nm_caps", nm_caps, 1.0), ("nm_fish", nm_fish, 1.0), ("nm_steamer", nm_steamer, 1.0), ("nm_drawers", nm_drawers, 1.0), ("nm_flats", nm_flats, 1.0), ("nm_crown_can", nm_crown_can, 1.0), ("nm_crown_lanterns", nm_crown_lanterns, 0.8), ("nm_crown_bowl", nm_crown_bowl, 1.0), ("nm_crown_teapot", nm_crown_teapot, 1.0), ("nm_crown_umbrellas", nm_crown_umbrellas, 1.0), ("nm_crown_soup", nm_crown_soup, 0.9), ("nm_lamp", nm_lamp, 1.25), ("nm_tree", nm_tree, 1.25), ("nm_wires", nm_wires, 0.8), ("nm_cart", nm_cart, 1.25), ("nm_table", nm_table, 1.25), ("nm_menu", nm_menu, 1.25), ("nm_crates", nm_crates, 1.25), ("nm_sauce", nm_sauce, 1.25), ("nm_dishes", nm_dishes, 1.25), ("nm_trike", nm_trike, 1.25), ("nm_bus", nm_bus, 1.25), ("nm_delivery", nm_delivery, 1.25), ("nm_sky", nm_sky, 0.6), ("nm_deck_a", nm_deck_a, 0.8), ("nm_deck_b", nm_deck_b, 0.8), ("nm_deck_c", nm_deck_c, 0.8)]
AIRBORNE = ("nm_delivery", "nm_sky")
