"""World 4, Cellophane Harbour: a flooded city of tins, bottles, corks and straws. Everything here has been in the water."""
import kit

kit.CORE = "#d5d3b4"            # the sea has bleached every cut edge
from parts import *

SEA, SEA2, DEEP, MIST = "#2f9694", "#1f788c", "#143f5e", "#84c8be"
DRIFT, DRIFT2 = "#d6c6a2", "#a8977a"                    # wood that has been to sea
CORKY, RUST, RUST2 = "#b98f64", "#a5532f", "#7e3d2a"
NIGHT, FROST = "#14233f", "#dbeaec"
CORAL, AQUA, SNOW, LILAC = "#ff6a55", "#27efd9", "#d3f4ff", "#8f5bff"      # coral is the accent: a little goes a long way
HOME = "#ffcf8e"                # somebody is in
ROOF = 0.55


# --- small hardware -----------------------------------------------------------------------------------------------------
# The kit's bolts, rails and chains are made for close-ups. A harbour needs thousands of them, so here they are cut leaner.
_lolly = lolly


def pin(p, x, z, r, y=0.0, color=COPPER):
    """A domed nail, facing the audience."""
    return p.ball(r, color, 7, 2, TIN, z1=0.5).turn(90, "X").move(x, y, z)


def lolly(p, a, b, w=0.8, color=DRIFT, y=0.0, t=0.3, bolt=True):
    _lolly(p, a, b, w, color, y, t, False)
    if bolt:
        for q in (a, b):
            pin(p, q[0], q[1], w * 0.24, y)
    return p


def bar(p, a, b, w=0.7, color=DRIFT, y=0.0, d=0.25):
    """A plain batten from a to b, for the places nobody looks at twice."""
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    return p.box(w, d, l, color, mat=WOOD, bottom=True).turn(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), "Y").move(a[0], y, a[1])


def wheel(p, x, z, r, color=NIGHT, y=0.0):
    """A bottle top that has to carry something."""
    p.sheet(circle(r, 14, x, z), color, t=r * 0.6, mat=PLASTIC, bevel=r * 0.14).move(0, y - r * 0.6, 0)
    return pin(p, x, z, r * 0.42, y - r * 0.6, STEEL)


def rail(p, x0, x1, z, y=0.0, h=1.2, step=2.2, color=DRIFT):
    """Posts, a bar, and a rope that gives a little."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        p.box(0.24, 0.16, h + 0.2, shade(color, p.rng.uniform(0.90, 1.08)), mat=WOOD).move(x0 + (x1 - x0) * i / n, y, z)
    p.box(x1 - x0 + 0.4, 0.12, 0.20, color, mat=WOOD, bottom=True).move((x0 + x1) / 2, y - 0.12, z + h * 0.92)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        q = [(a, z + h * 0.50), ((a + b) / 2, z + h * 0.36), (b, z + h * 0.50)]
        p.band(q, 0.09, "#cdbb94", y - 0.10, False, PAPER)
    return p


def links(p, a, b, r=0.3, color="#9aa0ad"):
    """A chain: every other link seen flat."""
    a, b = Vector(a), Vector(b)
    before = p._begin()
    n = max(2, int((b - a).length / (r * 2.3)))
    d = (b - a).normalized()
    deg = math.degrees(math.atan2(d.x, d.z))
    for i in range(n):
        c = a.lerp(b, (i + 0.5) / n)
        if i % 2 == 0:
            p.sheet(circle(r * 1.45, 10, sq=1.0), color, t=r * 0.3, mat=TIN, bevel=0, holes=[circle(r * 0.80, 6)]).size(0.70, 1, 1).turn(deg, "Y").move(c.x, c.y, c.z)
        else:
            p.box(r * 0.40, r * 1.1, r * 2.7, shade(color, 0.86), mat=TIN).move(0, 0, -r * 1.35).turn(deg, "Y").move(c.x, c.y - r * 0.2, c.z)
    return p._end(before)


def lamps(p, a, b, sag, colors=(HOME,), n=8, r=0.24, glow=4.5):
    """Bulbs on a hanging wire, at a third of the usual price."""
    m = p.mark()
    p.cable(a, b, sag, 0.06, NIGHT, n + 1)
    A, B = Vector(a), Vector(b)
    for i in range(1, n + 1):
        t = i / (n + 1)
        q = A.lerp(B, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        c = colors[i % len(colors)]
        ph = p.rng.random()
        p.ball(r, c, 7, 4, NEON, squash=1.15).move(q.x, q.y, q.z - 0.34)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.aux].uv = (ph, 0.5)
        p.halo(q.x, q.z - 0.34, r * glow, c, q.y - r, 12, phase=ph)
        p.box(0.18, 0.18, 0.2, NIGHT, mat=PLASTIC).move(q.x, q.y, q.z - 0.16)
    return p.group(m)


# Letters the way a glass-blower thinks of them: one tube, bent. Height 1, strokes as polylines.
def _bow(cx, cz, rx, rz, a0, a1, n=7):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


BENT = {
    "A": (0.66, [[(0, 0), (0.25, 0.86)] + _bow(0.33, 0.86, 0.08, 0.14, 160, 20, 3) + [(0.41, 0.86), (0.66, 0)], [(0.12, 0.34), (0.54, 0.34)]]),
    "B": (0.60, [[(0, 0), (0, 1), (0.30, 1)] + _bow(0.30, 0.765, 0.25, 0.235, 75, -90, 6) + [(0.05, 0.53)], [(0.30, 0.53)] + _bow(0.30, 0.265, 0.30, 0.265, 75, -90, 6) + [(0.05, 0)]]),
    "D": (0.66, [[(0, 0), (0, 1), (0.24, 1)] + _bow(0.24, 0.5, 0.42, 0.5, 75, -90, 9) + [(0.05, 0)]]),
    "E": (0.54, [[(0.54, 1), (0.05, 1), (0, 0.95), (0, 0.05), (0.05, 0), (0.54, 0)], [(0.02, 0.52), (0.44, 0.52)]]),
    "F": (0.54, [[(0.54, 1), (0.05, 1), (0, 0.95), (0, 0)], [(0.02, 0.52), (0.44, 0.52)]]),
    "H": (0.62, [[(0, 0), (0, 1)], [(0.62, 0), (0.62, 1)], [(0.04, 0.52), (0.58, 0.52)]]),
    "I": (0.05, [[(0.02, 0), (0.02, 1)]]),
    "L": (0.50, [[(0, 1), (0, 0.05), (0.05, 0), (0.50, 0)]]),
    "N": (0.62, [[(0, 0), (0, 0.97), (0.04, 0.97), (0.58, 0.03), (0.62, 0.03), (0.62, 1)]]),
    "O": (0.74, [_bow(0.37, 0.5, 0.37, 0.5, 100, 445, 15)]),
    "P": (0.56, [[(0, 0), (0, 1), (0.28, 1)] + _bow(0.28, 0.74, 0.28, 0.26, 75, -90, 6) + [(0.05, 0.48)]]),
    "R": (0.60, [[(0, 0), (0, 1), (0.30, 1)] + _bow(0.30, 0.745, 0.27, 0.255, 75, -90, 6) + [(0.05, 0.49)], [(0.27, 0.46), (0.60, 0)]]),
    "S": (0.56, [_bow(0.29, 0.75, 0.27, 0.25, 20, 270, 8) + _bow(0.28, 0.25, 0.28, 0.25, 75, -160, 8)]),
    "T": (0.60, [[(0, 1), (0.60, 1)], [(0.30, 0.96), (0.30, 0)]]),
    "U": (0.62, [[(0, 1), (0, 0.30)] + _bow(0.31, 0.30, 0.31, 0.30, 200, 340, 6) + [(0.62, 0.30), (0.62, 1)]]),
    "Y": (0.62, [[(0, 1), (0.31, 0.46), (0.62, 1)], [(0.31, 0.42), (0.31, 0)]]),
}


def bent(p, body, h, color, x=0.0, y=0.0, z=0.0, r=0.15, glow=5.0, gap=0.24, lean=0.0):
    """A neon word, x = its middle, z = its foot, h = height of the letters. color may be a list, one per letter."""
    m = p.mark()
    w = sum((BENT[c][0] if c != " " else 0.34) + gap for c in body) - gap
    u = -w / 2
    for i, c in enumerate(body):
        if c == " ":
            u += 0.34 + gap
            continue
        k, strokes = BENT[c]
        col = color[i % len(color)] if isinstance(color, (list, tuple)) else color
        for s in strokes:
            p.neon([(x + (u + q[0] + q[1] * lean) * h, z + q[1] * h) for q in s], col, r=r, y=y, glow=glow)
        for q in (strokes[0][0], strokes[0][-1]):                                     # it goes through the board
            p.box(r * 2.1, 0.5, r * 2.1, "#3a4a6c", mat=PLASTIC).move(x + (u + q[0]) * h, y + 0.20, z + q[1] * h - r * 1.05)
        u += k + gap
    return p.group(m)


# --- shapes the kit does not know ------------------------------------------------------------------------------------
def lathe(p, prof, n, color, mat=PLASTIC, scale=1.0, axis="Z", paint=None, skip=None, a0=0.0, a1=360.0, inside=False, smooth_=True):
    """Something turned: prof = [(height, radius)]. paint(i, j) colours column i of ring j, skip(i, j) leaves it out."""
    before = p._begin()
    full = abs(a1 - a0) > 359.9
    m = n if full else n + 1
    k = scale / METRES.get(mat, 1.0)
    rows = []
    for h, r in prof:
        if r < 1e-4:
            rows.append([p.bm.verts.new((0, 0, h))])
        else:
            rows.append([p.bm.verts.new((math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r, h)) for i in range(m)])
    run = 0.0
    big = max(r for _, r in prof)
    for j in range(len(prof) - 1):
        l = math.hypot(prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1])
        A, B = rows[j], rows[j + 1]
        for i in range(n):
            if skip and skip(i, j):
                continue
            q = (i + 1) % n if full else i + 1
            u0, u1 = i * big * math.radians(a1 - a0) / n * k, (i + 1) * big * math.radians(a1 - a0) / n * k
            if len(A) == 1:
                vs, uv = [A[0], B[q], B[i]], [((u0 + u1) / 2, run * k), (u1, (run + l) * k), (u0, (run + l) * k)]
            elif len(B) == 1:
                vs, uv = [A[i], A[q], B[0]], [(u0, run * k), (u1, run * k), ((u0 + u1) / 2, (run + l) * k)]
            else:
                vs, uv = [A[i], A[q], B[q], B[i]], [(u0, run * k), (u1, run * k), (u1, (run + l) * k), (u0, (run + l) * k)]
            if inside:
                vs, uv = vs[::-1], uv[::-1]
            f = p._face(vs, paint(i, j) if paint else color, mat, uv)
            f.smooth = smooth_
        run += l
    for r_ in rows:
        for v in [v for v in r_ if not v.link_faces]:
            p.bm.verts.remove(v)
    p._end(before)
    if axis == "X":
        p.turn(90, "Y")
    elif axis == "Y":
        p.turn(90, "X")
    return p


def pipe(p, pts, r, color, mat=PLASTIC, k=8, closed=False, paint=None, scale=1.0, caps=True, smooth_=True, twist=0.0, uv=None):
    """A bent tube with its own colours: straws, tyres, lifebelts. r may be a list. uv = (across per facet, along per metre)."""
    before = p._begin()
    P = [Vector((q[0], 0.0, q[1])) if len(q) == 2 else Vector(q) for q in pts]
    n = len(P)
    ref = None
    rings = []
    for i in range(n):
        a = P[(i - 1) % n] if (closed or i > 0) else P[i]
        b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
        d = (b - a).normalized()
        if ref is None:
            ref = Vector((0, -1, 0)) if abs(d.y) < 0.9 else Vector((0, 0, 1))
        s = d.cross(ref).normalized()
        q = s.cross(d).normalized()
        ref = q
        rr = r[i] if isinstance(r, (list, tuple)) else r
        tw = twist[i] if isinstance(twist, (list, tuple)) else twist * i
        rings.append(([p.bm.verts.new(P[i] + (s * math.cos(math.tau * j / k + tw) + q * math.sin(math.tau * j / k + tw)) * rr) for j in range(k)], rr))
    u = scale / METRES.get(mat, 1.0)
    run = 0.0
    for i in range(n if closed else n - 1):
        (a, ra), (b, rb) = rings[i], rings[(i + 1) % n]
        l = (P[(i + 1) % n] - P[i]).length
        for j in range(k):
            m = (j + 1) % k
            w0, w1 = j * math.tau * ra / k * u, (j + 1) * math.tau * ra / k * u
            v0, v1 = run * u, (run + l) * u
            if uv:
                w0, w1, v0, v1 = j * uv[0], (j + 1) * uv[0], run * uv[1], (run + l) * uv[1]
            f = p._face([a[j], b[j], b[m], a[m]], paint(i, j) if paint else color, mat, [(w0, v0), (w0, v1), (w1, v1), (w1, v0)])
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - (P[i] + P[(i + 1) % n]) / 2) < 0:
                f.normal_flip()
            f.smooth = smooth_
        run += l
    if caps and not closed:
        for (ring, _), d in ((rings[0], P[0] - P[1]), (rings[-1], P[-1] - P[-2])):
            f = p.bm.faces.new(ring)
            f.normal_update()
            if f.normal.dot(d) < 0:
                f.normal_flip()
            p._paint((f,), shade(color, 0.35), mat, scale)
    return p._end(before)


def straw(p, a, b, r, c1, k=8, knee=None):
    """A paper drinking straw from a to b, two stripes going round. knee = (direction, length) bends the end over."""
    a, b = Vector(a), Vector(b)
    pts, rr = [a, b], [r, r]
    if knee:
        d = (b - a).normalized()
        e = Vector(knee[0]).normalized()
        q = b
        folds = 5 if r < 0.5 else 7
        for i in range(folds):                          # the concertina
            q = q + d.lerp(e, (i + 1) / (folds + 1)).normalized() * r * (0.85 if r < 0.5 else 0.55)
            pts.append(q)
            rr.append(r * (1.14 if i % 2 == 0 else 0.94))
        pts.append(q + e * knee[1])
        rr.append(r)
    return pipe(p, pts, rr, c1, STRIPE, k, uv=(0.5 / k, 0.25 / (math.pi * r * 1.9)))


def tyre(p, x, z, r=1.0, y=0.0, chain=0.0, sq=1.0):
    """Every quay needs them."""
    q = [(x + math.cos(math.tau * i / 16) * r * 0.70, y, z + math.sin(math.tau * i / 16) * r * 0.70 * sq) for i in range(16)]
    pipe(p, q, r * 0.32, "#2b2c38", PLASTIC, 8, True, paint=lambda i, j: "#23242f" if (i + j) % 2 else "#343645")
    if chain:
        links(p, (x, y - 0.1, z + r * 0.9), (x, y - 0.1, z + r * 0.9 + chain), 0.15)
    return p


def lifebelt(p, x, z, r=0.9, y=0.0, rope=True):
    q = [(x + math.cos(math.tau * i / 16) * r * 0.76, y, z + math.sin(math.tau * i / 16) * r * 0.76) for i in range(16)]
    pipe(p, q, r * 0.25, FROST, PLASTIC, 6, True, paint=lambda i, j: CORAL if i % 4 < 2 else "#f1efe4")
    if rope:
        p.wire([(x + math.cos(math.tau * i / 12) * r * (1.12 if i % 3 else 0.98), y - r * 0.12, z + math.sin(math.tau * i / 12) * r * (1.12 if i % 3 else 0.98)) for i in range(12)], r * 0.045, CREAM, PAPER, True, 4)
    return p


def port(p, x, z, r, glow=HOME, rim=STEEL, y=0.0, on=1.0, bolts=6):
    """A porthole with somebody behind it."""
    k = p.rng.randint(0, 60)
    before = p.mark()
    p.sheet(circle(r * 1.05, 14, x, z), glow, t=0, mat=WINDOW).move(0, y - 0.03, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            c = l.vert.co
            l[p.uv].uv = (k + 0.5 + (c.x - x) / (2.1 * r), 0.5 + (c.z - z) / (2.1 * r))
    lathe(p, [(0.0, r * 1.36), (r * 0.26, r * 1.30), (r * 0.30, r * 1.06), (0.03, r * 0.98)], 18, rim, TIN, axis="Y").move(x, y, z)
    for i in range(bolts):
        a = math.tau * (i + 0.5) / bolts
        p.ball(r * 0.075, shade(rim, 1.3), 5, 2, TIN, z1=0.5).turn(90, "X").move(x + math.cos(a) * r * 1.18, y - r * 0.28, z + math.sin(a) * r * 1.18)
    return p.group(before)


def fish(p, x, z, l, color, y=0.0, deg=0.0, left=False, fin=None, mat=PAPER, eye=True, t=0.16):
    """A fish cut from one piece, fins glued on."""
    m = p.mark()
    h = l * 0.34
    fin = fin or shade(color, 0.72)
    o = [(l * 0.50, 0.0), (l * 0.40, h * 0.34), (l * 0.18, h * 0.60), (-l * 0.06, h * 0.56), (-l * 0.26, h * 0.26), (-l * 0.36, h * 0.12), (-l * 0.52, h * 0.62), (-l * 0.45, 0.0),
         (-l * 0.52, -h * 0.62), (-l * 0.36, -h * 0.12), (-l * 0.26, -h * 0.26), (-l * 0.06, -h * 0.56), (l * 0.18, -h * 0.60), (l * 0.40, -h * 0.34)]
    p.sheet([(l * 0.16, h * 0.50), (-l * 0.02, h * 1.04), (-l * 0.18, h * 0.86), (-l * 0.16, h * 0.36)], fin, t=0.0, mat=mat).move(0, 0.05, 0)
    p.sheet(o, color, t=t, mat=mat, bevel=0.0)
    p.decal([(l * 0.04, h * 0.02), (-l * 0.12, -h * 0.40), (-l * 0.02, -h * 0.44), (l * 0.10, -h * 0.12)], fin, mat, y=-0.05)
    p.band([(l * 0.27 + math.cos(math.radians(a)) * h * 0.42, math.sin(math.radians(a)) * h * 0.50) for a in (120, 150, 180, 210, 240)], l * 0.018, shade(color, 1.7), -0.04, False)
    if eye:
        p.decal(circle(h * 0.17, 9, l * 0.34, h * 0.14), "#f4efe0", mat, y=-0.04)
        p.decal(circle(h * 0.09, 7, l * 0.35, h * 0.14), INK, mat, y=-0.07)
    p.group(m)
    if left:
        for v in p.last:
            v.co.x = -v.co.x
        for f in {f for v in p.last for f in v.link_faces}:
            f.normal_flip()
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def peg(p, x, z, l=1.6, y=0.0, deg=0.0, color=DRIFT):
    """A clothes peg: jaws down."""
    m = p.mark()
    w = l * 0.13
    for s in (-1, 1):
        o = [(0.02 * s, 0), (0.05 * s, -l * 0.10), (w * 0.5 * s, -l * 0.5), (w * 1.05 * s, -l * 0.5), (w * 1.0 * s, l * 0.02), (w * 1.25 * s, l * 0.5), (w * 0.55 * s, l * 0.5), (0.04 * s, l * 0.10)]
        p.sheet(o, shade(color, 1.0 if s < 0 else 0.86), t=l * 0.16, mat=WOOD, bevel=0.03, turned=True)
    for i in range(3):
        p.box(w * 2.5, l * 0.05, l * 0.05, STEEL, mat=TIN).move(0, -l * 0.03, -l * 0.02 + (i - 1) * l * 0.075)
    p.group(m)
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def gull(p, x, y, z, s=1.0, left=False, iris="#f3b21d"):
    """Folded from one sheet, opinionated."""
    m = p.mark()
    W, G, D = "#f3f1ea", "#c3cdd2", "#5f7180"
    p.poly([(-1.25, 0.0, 0.92), (-0.10, -0.42, 0.62), (0.62, -0.10, 1.10), (0.30, 0.0, 1.34)], W)
    p.poly([(-1.25, 0.0, 0.92), (-0.55, -0.20, 0.42), (0.28, -0.24, 0.34), (0.62, -0.10, 1.10), (-0.10, -0.42, 0.62)], G)
    p.poly([(-1.62, -0.10, 0.98), (-0.92, -0.34, 0.68), (0.18, -0.46, 0.82), (-0.25, -0.40, 1.16)], shade(G, 0.86))
    p.poly([(-1.95, -0.12, 0.92), (-1.62, -0.12, 0.98), (-0.92, -0.36, 0.68), (-1.2, -0.30, 0.66)], D)
    p.poly([(0.24, -0.05, 1.22), (0.60, -0.16, 0.98), (0.98, -0.12, 1.62), (0.74, -0.02, 1.86), (0.44, 0.0, 1.72)], W)
    p.poly([(0.94, -0.10, 1.70), (0.98, -0.12, 1.52), (1.42, -0.06, 1.50)], "#ff9a4a")
    p.decal(circle(0.085, 7, 0.76, 1.66), INK, PLASTIC, y=-0.20)
    for k in (0.02, 0.24):
        p.stick((k, -0.14, 0.42), (k + 0.03, -0.14, 0.0), 0.035, "#ff9a4a", 4, PLASTIC)
    p.group(m)
    if left:
        for v in p.last:
            v.co.x = -v.co.x
        for f in {f for v in p.last for f in v.link_faces}:
            f.normal_flip()
    if s != 1.0:
        p.size(s)
    return p.move(x, y, z)


def rope(p, a, b, sag=0.4, r=0.10, color="#cdbb94", n=8):
    return p.cable(a, b, sag, r, color, n, PAPER)


def coil(p, x, y, z, r=0.7, color="#cdbb94"):
    for i in range(3):
        rr = r * (1 - 0.10 * i)
        p.wire([(x + math.cos(math.tau * j / 12) * rr, y + math.sin(math.tau * j / 12) * rr, z + 0.11 + i * 0.19) for j in range(12)], 0.12, shade(color, 1 - 0.07 * (i % 2)), PAPER, True, 5)
    return p


def planking(p, w, h, n, color, x=0.0, z=0.0, y=0.0, t=0.35, lap=0.10, tones=(1.0, 0.92, 1.07, 0.96), mat=WOOD, sides=None):
    """Clapboard: long planks one above the other, each a little proud of the next."""
    ph = h / n
    for i in range(n):
        c = shade(color, tones[(i * 3 + p.rng.randint(0, 1)) % len(tones)])
        d = p.rng.uniform(-0.12, 0.12)
        p.sheet(rect(w + d, ph - 0.05, x + d / 2, z + i * ph), c, t=t, mat=mat, scale=0.8, bevel=0.07).move(0, y + (lap if i % 2 else 0.0), 0)
    return p


def lath(p, w, h, n, color, x=0.0, z=0.0, y=0.0, t=0.4, tones=(1.0, 0.90, 1.08, 0.95), rough=0.0):
    """Lolly sticks side by side, standing up."""
    pw = w / n
    for i in range(n):
        c = shade(color, tones[(i * 5 + p.rng.randint(0, 1)) % len(tones)])
        d = p.rng.uniform(0, rough)
        p.sheet(rect(pw - 0.10, h - d, x - w / 2 + pw * (i + 0.5), z), c, t=t, mat=WOOD, scale=0.8, bevel=0.07, turned=True).move(0, y, 0)
    return p


def doored(w, h, doors, x=0.0, z=0.0):
    """Outline of a front whose doorways reach the floor. Each door runs from its left foot over the top to its right foot."""
    o = [(x - w / 2, z)]
    for d in doors:
        o += [(d[0][0], z)] + d[1:-1] + [(d[-1][0], z)]
    return o + [(x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)]


def arched(cx, half, spring, rise, n=12):
    """A round-topped doorway for doored()."""
    return [(cx - half, 0)] + [(cx - half * math.cos(math.radians(180 * i / n)), spring + rise * math.sin(math.radians(180 * i / n))) for i in range(n + 1)] + [(cx + half, 0)]


def shell(p, w, d, h, color, y=0.8, dark=0.55, mat=CARD, x=0.0, z=0.0):
    """The rest of a storey behind its front."""
    return p.box(w - 0.4, d, h, shade(color, dark), side=shade(color, 0.82), mat=mat).move(x, y + d / 2, z)


def floor(p, w, d, z, kind="card", color=SEA, over=0.9, y=0.0, x=0.0):
    """What the next storey stands on. z is its top. Corrugated board, a cork mat, driftwood sleepers or the rim of a tin."""
    if kind == "card":
        return ledge(p, w, d, z, color, over, y=y, x=x)
    W, D = w + over * 1.6, d + over
    before = p.mark()
    if kind == "cork":
        p.sheet(rrect(W, 1.05, 0.22, 0, -1.05, 2), CORKY, t=D, mat=CORK, bevel=0.16, side_mat=CORK, edge_col=shade(CORKY, 0.9))
        p._quad((-W / 2 + 0.2, 0.16, 0.0), (W - 0.4, 0, 0), (0, D - 0.2, 0), shade(CORKY, 1.12), CORK)
        p.box(W - 1.4, D - 1.0, 0.45, DEEP, mat=PLASTIC).move(0, D / 2 + 0.3, -LEDGE)
    elif kind == "wood":
        n = max(3, round(W / 1.9))
        p.box(W, D, 0.42, DRIFT, mat=WOOD, top=shade(DRIFT, 1.05), side=shade(DRIFT, 0.8)).move(0, D / 2, -0.42)
        for i in range(n):
            q = -W / 2 + W * (i + 0.5) / n
            p.box(0.85, D - 0.4, 0.72, shade(DRIFT2, p.rng.uniform(0.82, 1.05)), mat=WOOD).move(q, D / 2 + 0.05, -1.14)
        p.box(W - 0.8, D - 0.9, 0.40, shade(DRIFT2, 0.7), mat=WOOD).move(0, D / 2 + 0.35, -LEDGE)
    elif kind == "tin":
        pipe(p, [(-W / 2 + 0.2, 0.1, -0.28), (W / 2 - 0.2, 0.1, -0.28)], 0.28, "#b9c6cb", TIN, 7)
        p.box(W - 0.3, D - 0.2, 0.9, "#8fa3ab", mat=TIN, top="#9db0b6").move(0, D / 2 + 0.1, -1.0)
        p.box(W - 1.2, D - 0.8, 0.55, DEEP, mat=TIN).move(0, D / 2 + 0.3, -LEDGE)
        for i in range(max(4, round(W / 2.4))):
            q = -W / 2 + 1.0 + (W - 2.0) * i / (max(4, round(W / 2.4)) - 1)
            p.ball(0.17, "#d7e2e4", 6, 2, TIN, z1=0.5).turn(90, "X").move(q, 0.0, -0.72)
    p.group(before)
    return p.move(x, y - over, z)


# --- the quays --------------------------------------------------------------------------------------------------------
# The sea is three metres below, give or take a wave: whatever is under -4.5 nobody will ever see.
TOP, WALL, WALL2 = "#93a79f", "#37747b", "#2d6370"


def weed(p, x0, x1, z, y, color="#2c6a52", drop=1.0):
    """Felt that grows where the tide goes up and down."""
    n = max(2, round((x1 - x0) / 0.8))
    pts = [(x0, z + 0.2), (x1, z + 0.2)][::-1]
    hem = []
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        d = drop * p.rng.uniform(0.45, 1.25)
        hem += [(a, z), ((a * 0.7 + b * 0.3), z + d * 0.7), ((a + b) / 2, z + d), (a * 0.3 + b * 0.7, z + d * 0.7)]
    o = [(q[0], q[1]) for q in hem] + [(x1, z), (x1, z - 5.0), (x0, z - 5.0)]
    return p.sheet(o, color, t=0.10, mat=KNIT, bevel=0.0).move(0, y, 0)


def ladder(p, x, y, z0, z1, color=FROST):
    for s in (-0.42, 0.42):
        p.stick((x + s, y, z0), (x + s, y, z1), 0.075, color, 5, PLASTIC)
    n = round((z1 - z0) / 0.62)
    for i in range(1, n):
        p.box(0.84, 0.10, 0.10, shade(color, 0.9), mat=PLASTIC).move(x, y, z0 + (z1 - z0) * i / n)
    return p


def bollard(p, x, y=-1.9, color=NIGHT, top=FROST):
    lathe(p, [(0, 0.62), (0.22, 0.60), (0.30, 0.38), (0.95, 0.36), (1.10, 0.60), (1.42, 0.60), (1.58, 0.40), (1.60, 0.0)], 10, color, PLASTIC, paint=lambda i, j: top if j in (4, 5) else color).move(x, y, 0)
    return p


def straw_lamp(p, x, y, h=6.4, color="#2aa7a4", glow=SNOW, lean=1.0):
    p.tube(0.55, 0.45, NIGHT, 10, r2=0.45, mat=PLASTIC).move(x, y, 0)
    straw(p, (x, y, 0.4), (x, y, h - 1.0), 0.17, color, k=6, knee=((lean, 0, 0.12), 0.7))
    q = x + lean * 1.55
    lathe(p, [(0.0, 1.0), (0.55, 0.42), (0.72, 0.18), (0.95, 0.0)], 12, shade(color, 0.72), TIN).move(q, y, h - 0.62)
    p.ball(0.42, glow, 10, 6, NEON).move(q, y, h - 0.72)
    p.halo(q, h - 0.8, 3.0, glow, y - 0.5, 16, 0.55)
    return p


def crate(p, x, y, z, w=1.9, d=1.5, h=1.1, color=DRIFT, load=None):
    """A fish crate: slats, dark between them."""
    p.box(w - 0.15, d - 0.15, h - 0.12, shade(DEEP, 0.5)).move(x, y + d / 2, z)
    for i in range(3):
        p.box(w, 0.12, h * 0.25, shade(color, p.rng.uniform(0.85, 1.08)), mat=WOOD).move(x, y, z + i * h * 0.36)
        p._quad((x + w / 2, y, z + i * h * 0.36), (0, d, 0), (0, 0, h * 0.25), shade(color, 0.8), WOOD)
        p._quad((x - w / 2, y + d, z + i * h * 0.36), (0, -d, 0), (0, 0, h * 0.25), shade(color, 0.8), WOOD)
    for s in (-1, 1):
        p.box(0.16, 0.10, h, shade(color, 0.8), mat=WOOD).move(x + s * (w / 2 - 0.2), y - 0.09, z)
    if load:
        for i in range(3):
            fish(p, x + (i - 1) * w * 0.24, z + h + 0.12, w * 0.62, load, y + 0.25 + i * 0.2, deg=62 + 14 * i, left=bool(i % 2), t=0.0, eye=i == 1)
    return p


def quay_wall(p, x0, x1, y, c1, c2, z0=-13.0, z1=-1.6):
    w = (x1 - x0) / 2
    for i in range(2):
        p.sheet(rect(w - 0.08, z1 - z0, x0 + w * (i + 0.5), z0), (c1, c2)[i], t=0.6).move(0, y, 0)
    p._quad((x0, y + 0.7, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), DEEP, CARD)
    return p


def hb_deck_a():
    """A length of quay: tyres, a ladder, a lamp made of a straw, a line of light along the edge."""
    p = Piece(401)
    L = 24.0
    p.slab(L, 37, 1.6, SEA, layers=2, top=TOP, bottom=False).move(0, -3, -1.6)
    p._quad((-L / 2, -1.55, 0.03), (L, 0, 0), (0, 0.36, 0), "#d9e4dc", PAPER)
    for i in range(6):                                                           # a kerb of driftwood
        p.box(3.86, 0.62, 0.42, shade(DRIFT, (0.9, 0.8, 0.96)[i % 3]), mat=WOOD, top=shade(DRIFT, 1.05)).move(-10 + 4 * i, -2.62, 0)
        p.ball(0.11, STEEL, 5, 2, TIN, z1=0.5).turn(90, "X").move(-11.5 + 4 * i, -2.94, 0.21)
        p.ball(0.11, STEEL, 5, 2, TIN, z1=0.5).turn(90, "X").move(-8.5 + 4 * i, -2.94, 0.21)
    quay_wall(p, -L / 2, L / 2, -2.2, WALL, WALL2)
    patch(p, -3.2, -2.9, 1.5, WALL, -2.2)
    weed(p, -12, 12, -3.9, -2.32, drop=0.9)
    for x in (-10.6, -4.0, 4.4, 10.9):
        lolly(p, (x, -0.9), (x, -9.0), 0.85, DRIFT2, y=-3.32, bolt=False)
        pin(p, x, -1.05, 0.22, -3.32, RUST)
    p.neon([(-L / 2 + 0.1, -1.92), (L / 2 - 0.1, -1.92)], AQUA, r=0.12, y=-2.62, glow=7)
    for x, z in ((-7.3, -1.35), (0.2, -1.6), (7.7, -1.25)):
        tyre(p, x, z, 1.02, -3.5, chain=abs(z) if z < -1.3 else 1.1)
    ladder(p, 2.5, -3.42, -6.0, 1.05)
    bollard(p, -8.6)
    bollard(p, 6.2, color=RUST2, top=CORAL)
    coil(p, -6.4, -1.4, 0, 0.75)
    rope(p, (-8.6, -2.3, 0.75), (6.2, -2.3, 0.75), 0.62)
    straw_lamp(p, 9.4, -1.0, 6.6)
    crate(p, -2.0, -0.6, 0, 2.0, 1.5, 1.1)
    crate(p, -1.7, -0.5, 1.12, 1.8, 1.4, 1.0, shade(DRIFT, 0.86), load="#8fb4c4")
    crate(p, 0.6, 0.3, 0, 1.9, 1.4, 1.1, SEA)
    return p


def hb_deck_b():
    """A pier on piles. Light under the boards, a tunnel in the wall behind, a little crane on top."""
    p = Piece(402)
    L = 24.0
    p.slab(L, 37, 0.8, DRIFT2, layers=1, top=shade(DRIFT, 0.92), bottom=True, joints=False).move(0, -2.6, -0.8)
    n = 22
    for i in range(n):                                                           # the ends of the planks
        o = p.rng.uniform(0.0, 0.35)
        p.box(L / n - 0.09, 1.6, 0.36, shade(DRIFT, p.rng.uniform(0.80, 1.06)), mat=WOOD).move(-L / 2 + L / n * (i + 0.5), -2.4 + o * 0.5, -0.02)
    for y, c in ((-2.05, 1.0), (4.6, 0.6)):
        pipe(p, [(-L / 2, y, -1.35), (L / 2, y, -1.35)], 0.46, shade(CORKY, 0.85 * c), CORK, 8, caps=False)
    for i, x in enumerate((-10.4, -6.2, -2.0, 2.2, 6.4, 10.6)):
        up = (0.0, 1.35, 0.0, 0.0, 1.35, 0.0)[i]
        p.tube(0.46, 12 + up, shade(DRIFT2, (0.95, 0.8, 1.0)[i % 3]), 9, mat=WOOD, open_=not up).move(x, -2.62 if up else -1.95, -12)
        if up:
            p.tube(0.56, 0.30, (CORAL, FROST)[i > 2], 12, mat=PLASTIC).move(x, -2.62, up)
        p.tube(0.38, 11, shade(DRIFT2, 0.55), 7, mat=WOOD, open_=True).move(x + 0.8, 4.4, -12)
    lolly(p, (-10.4, -1.5), (-6.2, -5.4), 0.55, shade(DRIFT2, 0.85), y=-2.3, bolt=False)
    lolly(p, (2.2, -5.4), (6.4, -1.5), 0.55, shade(DRIFT2, 0.8), y=-2.3, bolt=False)
    p.sheet(rect(L, 12, 0, -13), WALL2, t=0.6, holes=[circle(1.75, 20, -4.0, -2.75), circle(1.75, 20, 7.6, -2.75)]).move(0, 8.0, 0)
    p.box(L, 1, 12, shade(NIGHT, 0.6)).move(0, 11.2, -13)
    for x in (-4.0, 7.6):
        lamp_ring(p, x, -2.75, 1.98, LILAC, 7.75, 0.12, 6.5, 22)
        p.sheet(circle(1.7, 18, x, -2.75), shade(LILAC, 0.45), t=0, mat=PULSE).move(0, 10.4, 0)
    p.neon([(-11.5, -1.15), (11.5, -1.15)], SNOW, r=0.12, y=1.2, glow=6)
    rail(p, 0.8, 8.0, 0.34, -2.0, 1.15, 1.8, DRIFT)
    lifebelt(p, 4.4, 0.95, 0.62, -2.35)
    for i, (x, y, z) in enumerate(((-3.4, 0.2, 0.3), (-1.7, 0.4, 0.3), (-2.5, 0.3, 1.32))):            # lobster pots
        o = [(x - 0.72, z), (x + 0.72, z), (x + 0.72, z + 0.45)] + [(x + math.cos(math.radians(a)) * 0.72, z + 0.45 + math.sin(math.radians(a)) * 0.5) for a in (30, 60, 90, 120, 150)] + [(x - 0.72, z + 0.45)]
        p.sheet(o, shade(DRIFT, 0.5), t=1.3, mat=KNIT, bevel=0.0, side_mat=KNIT, edge_col=shade(DRIFT, 0.62)).move(0, y, 0)
        for k in (0.02, 0.62, 1.24):
            p.wire([(q[0], y + k, q[1]) for q in o], 0.05, DRIFT, WOOD, True, 4)
    return p


def hb_deck_c():
    """A basin where the quay steps back: stairs into the water, a boat garage, a rowing boat on davits."""
    p = Piece(403)
    L = 24.0
    p.slab(L, 26, 1.6, SEA, layers=2, top=TOP, bottom=False).move(0, 8, -1.6)
    arch = [(4.0 * math.cos(math.radians(a)), -2.9 + 1.0 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    p.sheet([(-9.45, -13.0), (-4.0, -13.0)] + arch[::-1] + [(4.0, -13.0), (9.45, -13.0), (9.45, -1.6), (-9.45, -1.6)], WALL2, t=0.6).move(0, 8.7, 0)
    p.box(11, 0.6, 11, shade(NIGHT, 0.5)).move(0, 14.0, -13)
    p.neon([(q[0] * 1.07, -2.9 + (q[1] + 2.9) * 1.28) for q in arch], LILAC, r=0.13, y=8.35, glow=6.5)
    p.neon([(-3.6, -2.55), (3.6, -2.55)], AQUA, r=0.10, y=13.4, glow=6)
    weed(p, -9.4, 9.4, -3.9, 8.55, drop=0.7)
    for s in (-1, 1):
        x = s * 10.72
        p.slab(2.56, 11.0, 1.6, SEA, layers=2, top=TOP, joints=False, bottom=False).move(x, -3, -1.6)
        p.sheet(rect(2.4, 11.4, x, -13), WALL, t=0.6).move(0, -2.2, 0)
        q = s * 9.5
        p._quad((q, 8.8, -13) if s > 0 else (q, -2.3, -13), (0, -11.1 * s, 0), (0, 0, 11.4), shade(WALL, 0.95), CARD)
        p.neon([(q - s * 0.25, -2.4, -1.95), (q - s * 0.25, 8.2, -1.95)], AQUA, r=0.11, glow=6)
        p.neon([(x - 1.2, -1.95), (x + 1.2, -1.95)], AQUA, r=0.11, y=-2.6, glow=6)
        p.box(2.5, 0.62, 0.42, DRIFT, mat=WOOD).move(x, -2.62, 0)
        tyre(p, x - 0.1 * s, -1.4, 0.95, -3.45, chain=1.1)
    for i in range(7):                                                           # steps down to the boats
        p.box(3.0, 1.0, 6.0, shade(DRIFT, 0.95 - 0.05 * (i % 2)), mat=WOOD, top=shade(DRIFT, 1.05)).move(7.4, 8.1 - i * 0.82, -6.0 - i * 0.55)
    for x in (-7.4, -1.4):                                                       # davits
        p.wire([(x, 9.0, 0), (x, 9.0, 3.4), (x, 8.4, 4.4), (x, 7.2, 4.8), (x, 5.8, 4.7)], 0.15, FROST, PLASTIC, k=6)
        rope(p, (x, 5.8, 4.6), (x, 5.8, 1.6), 0, 0.05)
    m = p.mark()
    p.sheet([(-4.2, 1.5), (-3.3, 0.0), (3.0, 0.0), (4.6, 1.7)], CORAL, t=2.0, mat=CARD, layers=3, bevel=0.10, edge_col="#e9d9b4")
    p.sheet([(-4.3, 1.72), (-4.2, 1.42), (4.5, 1.62), (4.7, 1.95)], DRIFT, t=2.1, mat=WOOD, bevel=0.05).move(0, -0.08, 0)
    p.printed("matchbox", 0.1, 0.80, 1.15, -0.05, 0, CORAL)
    p.group(m).move(-4.4, 4.8, -0.1)
    rail(p, -11.4, 2.6, 0.0, 8.5, 1.1, 1.9, DRIFT)
    straw_lamp(p, 10.9, 9.4, 6.4, lean=-1.0)
    return p


# --- what stands about on the quay ------------------------------------------------------------------------------------
# The game puts these where two lengths of quay meet: there the ground is solid whatever lies on either side.
# x within 2.4 or so, y = 0 is the edge, the kerb ends at y = 1.
def soul(p, x, y, z, coat, hat, s=1.0, deg=0.0):
    """One of the locals: a dolly peg in a jumper."""
    m = p.mark()
    for q in (-1, 1):
        p.box(0.26, 0.34, 1.2, DRIFT, mat=WOOD).turn(5 * q, "Y").move(0.22 * q, 0, 0)
    lathe(p, [(0.98, 0.50), (1.25, 0.52), (1.95, 0.42), (2.14, 0.24)], 9, coat, KNIT)
    lathe(p, [(2.08, 0.24), (2.32, 0.40), (2.60, 0.43), (2.80, 0.36)], 9, shade(DRIFT, 1.04), WOOD)
    lathe(p, [(2.58, 0.48), (2.74, 0.50), (2.84, 0.44), (3.08, 0.32), (3.20, 0.0)], 9, hat, KNIT)
    p.ball(0.15, shade(hat, 1.5), 6, 4, KNIT).move(0, 0, 3.26)
    p.group(m)
    if s != 1.0:
        p.size(s)
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def hb_q_hoist():
    """Two lolly sticks and a rope: the oranges have come in."""
    p = Piece(471)
    p.tube(0.92, 0.45, NIGHT, 12, mat=PLASTIC).move(-1.2, 2.2, 0)
    lolly(p, (-1.2, 0.4), (-1.2, 7.4), 0.74, DRIFT, y=2.05)
    lolly(p, (-1.2, 4.4), (3.0, 8.3), 0.62, shade(DRIFT, 0.9), y=1.70)
    lolly(p, (-1.2, 7.1), (2.0, 7.1), 0.42, shade(DRIFT, 0.8), y=2.34, bolt=False)
    p.wire([(-1.2, 1.5, 1.2), (-0.2, 1.5, 5.0), (2.95, 1.5, 8.2), (2.95, 1.5, 5.3)], 0.06, "#cdbb94", PAPER, k=4)
    wheel(p, 2.95, 8.15, 0.34, NIGHT, 1.55)
    p.bulb(-1.2, 7.95, 0.24, CORAL, 1.8, 7)
    m = p.mark()
    for i, (x, y, z) in enumerate(((0, 0, 0), (0.66, 0.1, 0.12), (-0.64, 0.1, 0.16), (0.30, -0.22, 0.66), (-0.36, -0.18, 0.70), (0.02, 0.0, 1.24))):
        p.ball(0.50, ("#ff9a2e", "#f58520", "#ffb045")[i % 3], 7, 5, PLASTIC).move(x, y, z)
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        p.wire([(math.cos(a) * r_, -0.05 + math.sin(a) * r_, z) for z, r_ in ((-0.55, 0.05), (-0.30, 0.82), (0.25, 1.18), (0.9, 0.95), (1.55, 0.48), (2.15, 0.06))], 0.035, CORAL, PLASTIC, k=3)
    for z, r_ in ((0.25, 1.18), (1.0, 0.92)):
        p.wire([(math.cos(math.tau * (i + 0.5) / 6) * r_, -0.05 + math.sin(math.tau * (i + 0.5) / 6) * r_, z) for i in range(6)], 0.035, CORAL, PLASTIC, True, 3)
    p.group(m).move(2.95, 1.5, 3.2)
    return p


def hb_q_fisher():
    """Has been here since Tuesday. Nothing yet."""
    p = Piece(472)
    lathe(p, [(0, 0.62), (0.9, 0.56), (0.95, 0.0)], 12, CORKY, CORK).move(-1.5, 2.5, 0)
    soul(p, -0.3, 2.1, 0, "#d8a13a", "#c8503f", 1.0, 3)
    for k in (-1, 1):
        p.stick((-0.3 + 0.42 * k, 2.0, 1.92), (0.62 + 0.16 * k, 1.35, 1.52), 0.13, "#d8a13a", 5, KNIT)
    p.stick((0.3, 1.5, 1.35), (3.4, -0.7, 5.9), 0.075, DRIFT2, 5, WOOD, r2=0.03)
    p.wire([(3.4, -0.7, 5.9), (3.46, -0.75, 2.0), (3.42, -0.75, -4.6)], 0.028, "#e9f2f2", PLASTIC, k=3)
    lathe(p, [(0, 0.46), (0.85, 0.60), (0.92, 0.64), (0.92, 0.54), (0.6, 0.48)], 11, "#b9c6cb", TIN).move(1.5, 1.9, 0)
    m = p.mark()
    fish(p, 0, 0, 1.7, "#7fb2c9", t=0.12, eye=False)
    p.group(m).turn(82, "Y").move(1.5, 1.9, 1.05)
    m = p.mark()                                                                        # a lantern: it gets late
    p.box(0.5, 0.5, 0.14, NIGHT, mat=PLASTIC)
    p.ball(0.24, HOME, 7, 5, NEON, squash=1.2).move(0, 0, 0.42)
    p.box(0.56, 0.56, 0.12, NIGHT, mat=PLASTIC).move(0, 0, 0.72)
    p.halo(0, 0.42, 1.7, HOME, -0.4, 14, 0.6)
    p.group(m).move(-1.5, 2.4, 0.95)
    return p


def hb_q_soup():
    """Soup of the night, straight from the tin."""
    p = Piece(473)
    R, H, n = 1.95, 4.7, 18
    lathe(p, [(0, R), (0.16, R + 0.10), (0.32, R), (0.5, R - 0.03), (2.2, R - 0.03), (4.0, R - 0.03), (4.3, R), (H - 0.16, R + 0.10), (H, R)], n, "#b9c6cb", TIN,
          paint=lambda i, j: "#c23a30" if j == 4 else ("#efe4cc" if j == 3 else "#b9c6cb"), skip=lambda i, j: j == 4 and i in (11, 12, 13, 14, 15)).move(0, 3.2, 0)
    p.tube(R - 0.02, 0.05, shade(NIGHT, 0.7), n).move(0, 3.2, H - 0.35)
    u0, v0, u1, v1, asp = DECALS["soup"]                                                 # the label goes round
    k = 5
    for i in range(k):
        a, b = math.radians(-90 - 38 + 76 * i / k), math.radians(-90 - 38 + 76 * (i + 1) / k)
        A, B = Vector((math.cos(a), math.sin(a), 0)) * (R + 0.03), Vector((math.cos(b), math.sin(b), 0)) * (R + 0.03)
        a_, b_ = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k
        vm = v0 + (v1 - v0) * 0.0
        p._quad((A.x, A.y + 3.2, 0.42), (B.x - A.x, B.y - A.y, 0), (0, 0, 2.05), "#efe4cc", PRINT, uv=((a_, vm), (b_, vm), (b_, v1), (a_, v1)))
    # the hatch, a shelf, the lid for a roof
    p.sheet(rrect(2.9, 1.5, 0.2, 0, 2.62), NIGHT, t=0.25, mat=PLASTIC, bevel=0.06, holes=[rrect(2.5, 1.12, 0.12, 0, 2.81)]).move(0, 0.98, 0)
    p.sheet(rect(2.9, 1.5, 0, 2.62), "#eaa24a", t=0, mat=PULSE).move(0, 2.75, 0)                 # a warm galley, with a cook in it
    p.box(2.9, 1.6, 0.14, NIGHT, mat=PLASTIC, bottom=True).move(0, 2.02, 4.02)
    for x in (-1.4, 1.4):
        p.box(0.10, 1.6, 1.45, NIGHT, mat=PLASTIC).move(x, 2.02, 2.60)
    soul(p, -0.35, 2.05, 0.72, "#efe4cc", "#f2efe4", 0.96)
    p.box(3.3, 0.8, 0.16, DRIFT, mat=WOOD, bottom=True).move(0, 0.62, 2.48)
    lathe(p, [(0, 0.20), (0.24, 0.30), (0.26, 0.24)], 8, FROST, PLASTIC).move(-0.9, 0.62, 2.64)
    lathe(p, [(0, 0.20), (0.24, 0.30), (0.26, 0.24)], 8, CORAL, PLASTIC).move(0.75, 0.62, 2.64)
    m = p.mark()
    p.sheet(circle(R + 0.05, 20), "#cfdadd", t=0.10, mat=TIN, bevel=0.03)
    for r_ in (R * 0.82, R * 0.6):
        p.band(circle(r_, 20), 0.07, "#8fa3ab", y=-0.02, mat=TIN)
    p.group(m).turn(-22, "X").move(0, 3.8, H + R - 0.35)
    p.neon([(-1.35, 4.42), (1.35, 4.42)], CORAL, r=0.10, y=0.92, glow=6)
    for x in (-1.35, 1.35):                                                               # corks to sit on
        lathe(p, [(0, 0.40), (0.85, 0.46), (0.90, 0.0)], 9, CORKY, CORK).move(x, 0.4 + 0.75, 0)
    soul(p, 1.4, 1.15, 0.0, "#3f7f9f", "#e9e2d0", 0.94, -4)
    return p


def hb_q_stack():
    """Yesterday's catch, today's furniture."""
    p = Piece(474)
    crate(p, -1.2, 1.7, 0, 2.1, 1.6, 1.15, DRIFT)
    crate(p, 1.0, 1.9, 0, 2.0, 1.5, 1.1, SEA2)
    crate(p, -0.3, 1.9, 1.16, 2.0, 1.5, 1.1, shade(DRIFT, 0.86), load="#8fb4c4")
    lifebelt(p, 1.75, 0.80, 0.78, 1.6)
    coil(p, -2.2, 1.5, 0, 0.55)
    gull(p, 1.35, 2.4, 1.12, 1.0)
    lolly(p, (-2.45, 0), (-1.9, 4.4), 0.42, shade(DRIFT, 0.9), y=2.9, bolt=False)
    p.sheet(rrect(1.5, 0.75, 0.12, -1.75, 3.5), "#1d4b96", t=0.10, mat=PLASTIC, bevel=0.03).move(0, 2.75, 0)
    p.text("FISH", 0.55, "#efe9da", t=0.05, x=-1.75, z=3.66, y=2.70, res=1)
    return p


def hb_q_lamp():
    """Two lamps on one straw, for corners where people wait."""
    p = Piece(475)
    y = 2.2
    lathe(p, [(0, 0.85), (0.35, 0.80), (0.45, 0.42), (1.0, 0.36)], 12, NIGHT, PLASTIC).move(0, y, 0)
    straw(p, (0, y, 0.9), (0, y, 7.6), 0.20, CORAL, k=7)
    for q in (-1, 1):
        pipe(p, [(0, y, 7.2), (0.55 * q, y, 7.75), (1.25 * q, y, 7.85), (1.75 * q, y, 7.55)], 0.13, "#efe9da", PLASTIC, 6)
        lathe(p, [(0.0, 0.95), (0.50, 0.42), (0.68, 0.16), (0.85, 0.0)], 12, shade("#2aa7a4", 0.75), TIN).move(1.75 * q, y, 6.75)
        p.ball(0.40, HOME, 9, 6, NEON).move(1.75 * q, y, 6.66)
        p.halo(1.75 * q, 6.6, 3.2, HOME, y - 0.5, 16, 0.55)
    p.ball(0.26, FROST, 8, 5, PLASTIC).move(0, y, 7.8)
    p.printed("poster_ferry", 0.0, 2.6, 1.5, y - 0.36, 3, FROST)
    p.box(1.12, 0.06, 1.58, FROST, mat=PAPER).move(0, y - 0.31, 1.81)
    bollard(p, -1.9, 1.5)
    return p


def hb_q_post():
    """The letterbox. A tin with a slot in it, emptied whenever the wind is right."""
    p = Piece(476)
    R = 0.95
    lathe(p, [(0, R + 0.12), (0.35, R + 0.12), (0.42, R), (2.9, R), (2.95, R + 0.16), (3.2, R + 0.12), (3.5, R * 0.62), (3.62, 0.0)], 16, "#d9473a", TIN,
          paint=lambda i, j: NIGHT if j == 0 else "#d9473a").move(0, 2.4, 0)
    p.box(1.25, 0.10, 0.20, INK).move(0, 2.4 - R - 0.03, 2.36)
    p.box(1.5, 0.20, 0.10, shade("#d9473a", 1.15), mat=TIN).move(0, 2.4 - R - 0.08, 2.60)
    p.sheet(rrect(1.05, 0.72, 0.04), "#f1ead8", t=0.03, mat=PAPER, bevel=0).turn(14, "Y").move(0.05, 2.4 - R - 0.10, 2.10)
    p.printed("stamp_moon", 0.30, 2.62, 0.30, 2.4 - R - 0.15, 14, "#f1ead8")
    p.printed("par_avion", 0, 1.35, 0.52, 2.4 - R - 0.04, 0, "#f1ead8")
    p.neon([(-0.62, 4.75), (-0.62, 5.75), (0.62, 5.75), (0.62, 4.75), (-0.62, 4.75)], SNOW, r=0.07, y=2.1, glow=5)          # an envelope, so that nobody has to ask
    p.neon([(-0.62, 5.72), (0.0, 5.18), (0.62, 5.72)], SNOW, r=0.07, y=2.1, glow=4)
    p.sheet(rrect(1.9, 1.6, 0.2, 0, 4.45), NIGHT, t=0.16, mat=PLASTIC, bevel=0.05).move(0, 2.35, 0)
    p.stick((0, 2.45, 3.4), (0, 2.45, 4.6), 0.10, STEEL, 5, TIN)
    soul(p, -1.95, 2.0, 0, LILAC, "#2f79a8", 0.62, -3)                                     # too small to reach the slot
    return p


# --- ground floors ------------------------------------------------------------------------------------------------------
def hb_shop():
    """The fishmonger's: striped awning, fish on ice, a neon fish that is only resting."""
    p = Piece(411)
    w, h = 19.5, 14
    top = h - LEDGE
    front = [(-3.2, 2.5), (8.4, 2.5), (8.4, 6.4), (-3.2, 6.4)]
    door = [(-8.3, 0), (-8.3, 6.0), (-7.8, 6.7), (-5.2, 6.7), (-4.7, 6.0), (-4.7, 0)]
    p.sheet(doored(w - 0.1, 7.6, [door]), SEA, t=0.7, holes=[front])
    planking(p, w, top - 7.6, 5, MIST, 0, 7.6, 0.1)
    p.box(w - 0.6, 5.5, top, shade(SEA, 0.5), side=shade(SEA, 0.85)).move(0, 5.6, 0)
    p.box(w - 0.6, 2.2, 0.4, shade(DEEP, 0.7)).move(0, 1.8, 7.2)
    for x in (-w / 2 + 0.3, w / 2 - 0.3, -3.9):
        p.box(0.5, 2.4, 7.4, shade(SEA, 0.8)).move(x, 1.9, 0)
    p.panel(11.8, 4.0, WINDOW, HOME, 2.6, 2.7, 2.45, ((3, 0), (6, 0), (6, 1), (3, 1)))
    p.panel(3.6, 6.8, WINDOW, "#8fe0e6", -6.5, 2.2, 0, ((14, 0), (15, 0), (15, 1.2), (14, 1.2)))
    p.sheet(rrect(3.3, 3.4, 0.3, -6.5, 0.05), CORAL, t=0.25, mat=WOOD, turned=True).move(0, 0.9, 0)              # a half door
    p.ball(0.13, BRASS, 6, 4, TIN).move(-5.3, 0.75, 2.4)
    # the slab: bubble wrap for ice, today's catch
    p._quad((-3.4, -1.9, 1.5), (12.0, 0, 0), (0, 2.1, 1.25), "#c9e6ea", BUBBLE, 1.6)
    p.sheet(rect(12.2, 1.55, 2.6, 0), DRIFT, t=0.3, mat=WOOD, bevel=0.08).move(0, -1.95, 0)
    for i in range(9):
        p.box(0.10, 0.06, 1.45, DRIFT2, mat=WOOD).move(-2.6 + i * 1.3, -1.97, 0.05)
    for i, (c, l) in enumerate((("#7fb2c9", 2.5), (CORAL, 2.0), ("#7fb2c9", 2.6), ("#b9a5e6", 2.1), ("#e9e2cf", 2.4))):
        m = p.mark()
        fish(p, 0, 0, l, c, t=0.12, left=i % 2 == 0)
        p.group(m).turn(-58, "X").move(-1.9 + i * 2.3, -0.80, 2.35)
    awning(p, 2.6, 8.7, 12.8, 2.9, 1.7, PAPER, "#e8f1ea", -0.15, 9, "#2fa39f")
    # the resting fish
    f = smooth([(5.6, 10.3), (4.0, 11.4), (1.2, 11.5), (-0.6, 10.55), (-2.2, 11.5), (-1.8, 10.3), (-2.2, 9.1), (-0.6, 10.05), (1.2, 9.2), (4.0, 9.25)], 1)
    p.sheet(offset(f, 0.75), NIGHT, t=0.3, mat=PLASTIC, bevel=0.08).move(0, -0.32, 0)
    p.neon(f, CORAL, r=0.15, y=-0.62, closed=True, glow=5.5)
    p.neon(arc(1.0, 130, 230, 8, 4.0, 10.35), SNOW, r=0.10, y=-0.62, glow=4)
    for a in (45, -45):
        p.neon([(4.5 + 0.3 * math.cos(math.radians(a)), 10.72 + 0.3 * math.sin(math.radians(a))), (4.5 - 0.3 * math.cos(math.radians(a)), 10.72 - 0.3 * math.sin(math.radians(a)))], SNOW, r=0.07, y=-0.62, glow=3.5)
    p.neon([(q[0], q[1]) for q in arc(2.15, 0, 180, 10, -6.5, 6.7)], AQUA, r=0.12, y=-0.35, glow=5.5)
    for i, (x, r_, c) in enumerate(((-9.2, 0.55, CORAL), (-9.0, 0.42, FROST), (-9.4, 0.48, "#e6b85a"))):           # floats on a rope
        p.ball(r_, c, 10, 7, PLASTIC, stripes=None).move(x, -0.6, 6.4 - i * 1.25)
    rope(p, (-9.2, -0.6, 7.6), (-9.2, -0.6, 3.2), 0, 0.06)
    p.printed("lost_cat", 9.0, 9.9, 2.3, 0.02, 4, MIST)
    crate(p, 9.6, -1.8, 0, 1.7, 1.4, 1.2, DRIFT, load="#8fb4c4")
    floor(p, w, 8.4, h, "card", SEA2, 1.0)
    return p


def hb_boathouse():
    """A boathouse: an arch, ribs of light going back, a carton boat in slings."""
    p = Piece(412)
    w, h = 22, 16
    top = h - LEDGE
    cx = 1.6
    p.sheet(doored(w - 0.1, top, [arched(cx, 6.0, 5.6, 6.2, 15)]), SEA2, t=0.8)
    p.box(w - 0.6, 0.8, top, shade(NIGHT, 0.55)).move(0, 9.0, 0)
    for s in (-1, 1):
        p.box(0.7, 8.0, top, shade(SEA2, 0.75), side=shade(SEA2, 0.85)).move(s * (w / 2 - 0.4), 4.8, 0)
    for i, (y, k, c) in enumerate(((2.4, 0.93, shade(SEA2, 0.8)), (5.0, 0.84, shade(SEA2, 0.6)))):
        p.sheet(doored(15, top, [arched(cx, 6.0 * k, 5.6 * k, 6.2 * k, 12)], cx), c, t=0.7).move(0, y, 0)
        p.neon([(cx + math.cos(math.radians(a)) * 6.0 * (k + 0.035), 5.6 * k + math.sin(math.radians(a)) * 6.2 * (k + 0.03)) for a in range(0, 181, 12)], (LILAC, AQUA)[i], r=0.12, y=y - 0.35, glow=5)
    p.panel(9.5, 9.5, WINDOW, "#a58cff", cx, 8.5, 0.4, ((30, 0), (32, 0), (32, 2), (30, 2)))
    p.neon([(cx + 6.45, 0.4)] + [(cx + 6.45 * math.cos(math.radians(a)), 5.6 + 6.65 * math.sin(math.radians(a))) for a in range(0, 181, 10)] + [(cx - 6.45, 0.4)], SNOW, r=0.16, y=-0.35)
    clips(p, [(cx + 6.45, 3.0), (cx - 6.45, 3.0), (cx, 12.25)], y=-0.2)
    # the slip, with rollers
    p._quad((cx - 4.4, -2.0, -0.05), (8.8, 0, 0), (0, 8.0, 1.0), shade(DRIFT, 0.85), WOOD)
    p.box(8.8, 0.4, 0.28, DRIFT2, mat=WOOD).move(cx, -2.0, -0.06)
    for i in range(4):
        pipe(p, [(cx - 3.6, -1.3 + i * 1.7, 0.30 + i * 0.21), (cx + 3.6, -1.3 + i * 1.7, 0.30 + i * 0.21)], 0.24, CORKY, CORK, 7)
    # the boat: a juice carton on its side
    m = p.mark()
    hull = [(-4.6, 2.7), (-4.0, 0.3), (-3.2, 0.0), (3.0, 0.0), (4.8, 1.4), (5.3, 2.9)]
    p.sheet(hull, "#e8e3d2", t=2.6, layers=4, bevel=0.14)
    p.decal([(-4.05, 0.5), (-3.2, 0.03), (3.0, 0.03), (4.05, 0.85)], CORAL, PAPER, y=-0.03)
    p.sheet([(-4.8, 3.0), (-4.7, 2.6), (5.2, 2.8), (5.5, 3.2)], SEA, t=2.8, mat=WOOD, bevel=0.06).move(0, -0.1, 0)
    p.box(3.2, 1.8, 1.7, MIST, mat=CARD).move(-1.6, 1.3, 2.9)
    port(p, -1.6, 3.8, 0.48, HOME, y=0.40, bolts=0)
    p.printed("ship_name", 1.1, 1.75, 0.95, -0.05, 0, "#e8e3d2")
    p.group(m).move(cx - 0.1, 1.4, 2.6)
    for x in (cx - 3.4, cx + 3.2):
        p.stick((x, 1.2, 2.55), (x, 1.2, 11.2), 0.10, CREAM, 5, PAPER)
        p.stick((x, 4.1, 2.55), (x, 4.1, 11.2), 0.08, shade(CREAM, 0.6), 5, PAPER)
    # outside: oars, a belt, the number
    for i, d in enumerate((7, -6)):
        m = p.mark()
        p.sheet(rrect(0.24, 6.4, 0.1, 0, 0), DRIFT, t=0.18, mat=WOOD, turned=True, bevel=0.04)
        p.sheet(rrect(0.75, 2.1, 0.34, 0, 6.0), (CORAL, FROST)[i], t=0.14, mat=PLASTIC, bevel=0.04).move(0, -0.05, 0)
        p.group(m).turn(d, "Y").move(-7.7 + i * 1.0 - 0.4, -0.35 - i * 0.2, 0.6)
    lifebelt(p, 9.6, 7.0, 0.95, -0.35)
    p.digits(41, -8.0, 11.6, 2.2, -0.03, SEA2)
    p.printed("anchor", 9.6, 11.4, 2.7, -0.03, 0, SEA2)
    p.bulb(-8.0, 13.6, 0.26, HOME, -0.8, 7)
    p.stick((-8.0, 0.1, 13.4), (-8.0, -0.8, 13.9), 0.06, INK, 4, PLASTIC)
    floor(p, w, 8.6, h, "wood", over=0.9)
    return p


def hb_ticket():
    """The ferry hall: a clock, three gates, a canopy like a wave, and times you should not trust."""
    p = Piece(413)
    w, h = 21, 13
    top = h - LEDGE
    p.sheet(doored(w - 0.1, top, [arched(x, 1.9, 4.1, 1.0, 9) for x in (-3.0, 2.0, 7.0)]), "#c9c3a8", t=0.7)
    p.box(w - 0.6, 6.4, top, shade(SEA, 0.45), side=shade("#c9c3a8", 0.8)).move(0, 6.0, 0)
    for i, x in enumerate((-3.0, 2.0, 7.0)):
        p.panel(4.0, 5.2, WINDOW, (HOME, "#9fe9ea", HOME)[i], x, 2.6, 0, ((50 + i, 0), (51 + i, 0), (51 + i, 1), (50 + i, 1)))
        p.box(0.34, 1.0, 1.7, SEA2, mat=PLASTIC).move(x - 1.2, 0.2, 0)                                           # turnstiles
        for a in (0, 120, 240):
            p.stick((x - 1.0, -0.1, 1.35), (x - 1.0 + 1.5 * math.cos(math.radians(a + 18 * i)), -0.1, 1.35 + 1.1 * math.sin(math.radians(a + 18 * i))), 0.07, FROST, 5, TIN)
    for s, x in ((1, -10.4), (1, 10.4), (1, -5.5), (1, -0.5), (1, 4.5)):
        p.sheet(rect(0.55, 5.9, x, 0), SEA2, t=0.35, mat=WOOD, turned=True).move(0, -0.35, 0)
    # canopy: one sheet of plastic, folded like a wave
    pts = [(-11.6 + 23.2 * i / 24, 6.7 + 0.55 * math.sin(i / 24 * math.tau * 3.0)) for i in range(25)]
    p.strip(pts, 3.6, "#3aa39f", 0.22, PLASTIC, y=-3.2)
    p.neon([(q[0], q[1] - 0.18) for q in pts], AQUA, r=0.12, y=-3.35, glow=5.5)
    for x in (-9.8, 0.2, 9.8):
        p.stick((x, -2.9, 0), (x, -2.9, 6.4), 0.16, FROST, 7, PLASTIC)
        p.tube(0.36, 0.35, NIGHT, 8, mat=PLASTIC).move(x, -2.9, 0)
    # upstairs
    p.sheet(circle(2.3, 26, 6.7, 9.4), NIGHT, t=0.22, mat=PLASTIC, bevel=0.07).move(0, -0.24, 0)
    lamp_ring(p, 6.7, 9.4, 1.93, SNOW, -0.52, 0.09, 5, 28)
    p.printed("clock", 6.7, 9.4, 3.3, -0.29, 0, "#c9c3a8")
    p.box(0.16, 0.05, 1.05, INK).move(6.7, -0.33, 9.4)
    p.sheet(shift(rect(0.16, 1.35), 6.7, 9.4, 1, -100), INK, t=0.04, mat=PAPER, bevel=0).move(0, -0.37, 0)
    p.sheet(rrect(11.6, 3.7, 0.5, -3.4, 7.6), NIGHT, t=0.4, mat=PLASTIC, bevel=0.1).move(0, -0.42, 0)
    bent(p, "FERRY", 2.12, CORAL, -4.75, -0.72, 8.40, r=0.13, glow=5)
    p.sheet(arrow(2.3, 1.7, 0.95, 9.45), SNOW, t=0.12, mat=NEON).move(0, -0.62, 0)
    p.halo(0.95, 9.45, 2.6, SNOW, -0.85, 14, 0.5)
    p.printed("tides", -7.7, 3.3, 3.5, -0.04, -3, "#c9c3a8")
    p.printed("poster_ferry", 9.7, 9.5, 3.1, -0.04, 3, "#c9c3a8")
    p.slab(4.4, 1.2, 0.35, DRIFT, layers=1, joints=False).move(-7.9, -1.4, 0.95)
    for x in (-9.6, -6.2):
        p.box(0.3, 0.9, 0.95, NIGHT, mat=PLASTIC).move(x, -0.9, 0)
    floor(p, w, 8.6, h, "card", SEA, 0.8)
    return p


# --- storeys --------------------------------------------------------------------------------------------------------------
def hb_suds():
    """The launderette. Somebody was generous with the powder."""
    p = Piece(414)
    w, h = 20.5, 14
    top = h - LEDGE
    E, E2 = "#86b9bf", "#6aa2ac"                                                                     # enamel
    door = [(-9.0, 0), (-9.0, 6.2), (-8.6, 6.7), (-5.9, 6.7), (-5.5, 6.2), (-5.5, 0)]
    p.sheet(doored(w - 0.1, 7.9, [door]), DEEP, t=0.6)
    planking(p, w, top - 7.9, 3, SEA2, 0, 7.9, 0.1, tones=(0.94, 1.05, 0.98), mat=CARD)
    p.box(w - 0.6, 6.0, top, shade(DEEP, 0.7), side=shade(SEA2, 0.85)).move(0, 5.4, 0)
    for x in (-w / 2 + 0.3, w / 2 - 0.3, -5.1):
        p.box(0.5, 2.2, 7.8, shade(DEEP, 0.9)).move(x, 1.8, 0)
    p.panel(3.6, 6.8, WINDOW, "#ffd9a6", -7.25, 2.2, 0, ((7, 0), (8, 0), (8, 1.4), (7, 1.4)))
    p.sheet(rrect(3.2, 2.7, 0.3, -7.25, 0.05), LILAC, t=0.25, mat=WOOD, turned=True).move(0, 0.9, 0)
    # three machines, one of them busy
    for i, (x, ring, felt) in enumerate(((-2.4, AQUA, (CORAL, "#efe4c8", "#3f63a6", "#2fb5a5")), (2.9, LILAC, ("#e6b85a", "#3f63a6", CORAL, "#efe4c8")), (8.0, AQUA, ("#2fb5a5", CORAL, "#e9e2cf", "#8a5cff")))):
        m = p.mark()
        p.sheet(rrect(4.7, 7.1, 0.45, 0, 0.0), E if i % 2 == 0 else E2, t=1.3, mat=PLASTIC, bevel=0.16, holes=[circle(1.62, 20, 0, 2.95)], edge_col=shade(E, 0.7))
        p.decal(circle(1.7, 16, 0, 2.95), NIGHT, PLASTIC, y=0.9)
        for k in range(6):                                                                           # socks, going round
            a = math.radians(60 * k + 17 * i)
            q = [(math.cos(a + d) * r_, 2.95 + math.sin(a + d) * r_) for d, r_ in ((0.0, 0.25), (0.15, 1.35), (0.55, 1.55), (0.85, 1.25), (0.75, 0.55))]
            p.sheet(q, felt[k % 4], t=0.16, mat=(KNIT, PAPER, DENIM)[k % 3], bevel=0.0).move(0, 0.62 - 0.05 * (k % 2), 0)
        pipe(p, [(math.cos(math.tau * k / 16) * 1.74, -0.10, 2.95 + math.sin(math.tau * k / 16) * 1.74) for k in range(16)], 0.20, STEEL, TIN, 5, closed=True)
        p.neon([(math.cos(math.tau * k / 16) * 2.10, 2.95 + math.sin(math.tau * k / 16) * 2.10) for k in range(16)], ring, r=0.10, y=-0.22, closed=True, glow=4.5)
        p.box(0.5, 0.3, 0.9, NIGHT, mat=PLASTIC).move(1.86, -0.24, 2.5)
        p.sheet(rect(4.1, 1.15, 0, 5.55), NIGHT, t=0.12, mat=PLASTIC, bevel=0.0).move(0, -0.13, 0)
        for k, c in enumerate(("#efe4c8", CORAL)):
            p.sheet(circle(0.36, 10, -1.35 + k * 1.05, 6.12), c, t=0.2, mat=PLASTIC, bevel=0.06).move(0, -0.33, 0)
        p.panel(1.3, 0.55, WINDOW, SNOW, 1.15, -0.15, 5.86, ((22, 0.4), (22.2, 0.4), (22.2, 0.5), (22, 0.5)))
        p.group(m).move(x, -1.5, 0)
    p.box(16.2, 1.7, 0.5, "#e6dcc4", side=shade(DRIFT, 0.8), mat=WOOD, bottom=True).move(2.8, -0.85, 7.15)                      # a shelf with powder
    for x, c, a in ((-3.6, CORAL, 5), (5.4, "#2d5f8a", -4), (6.7, "#e6b85a", 3)):
        p.box(1.0, 0.7, 1.5, c, side=shade(c, 0.7)).turn(a, "Z").move(x, -0.8, 7.65)
    # the name of the place, in its own bubbles
    b = rrect(9.4, 3.5, 0.5, 2.3, 8.75)
    p.sheet(b, NIGHT, t=0.35, mat=PLASTIC, bevel=0.1).move(0, -0.75, 0)
    for x in (-1.6, 6.2):
        p.box(0.4, 0.8, 0.4, STEEL, mat=TIN).move(x, -0.3, 10.2)
    bent(p, "SUDS", 2.2, CORAL, 2.0, -1.05, 9.4, r=0.16, glow=5)
    for x, z, r_, c in ((6.4, 9.9, 0.62, SNOW), (7.5, 11.2, 0.95, AQUA), (8.5, 9.8, 0.40, LILAC), (-2.7, 11.9, 0.55, SNOW), (8.9, 12.6, 0.34, SNOW)):
        n = 13 if r_ > 0.6 else 9
        p.neon([(x + math.cos(math.tau * k / n) * r_, z + math.sin(math.tau * k / n) * r_) for k in range(n)], c, r=0.08, y=-1.0, closed=True, glow=4)
    laundry(p, (-9.8, -0.9, 11.9), (-3.3, -0.9, 11.3), 0.7, seed=8)
    # foam: out of the third machine, over the sill and off to sea
    for i, (x, z, y, rr) in enumerate(((7.5, 1.95, -1.55, 0.62), (8.4, 2.05, -1.60, 0.72), (9.1, 1.7, -1.75, 0.50), (8.0, 1.2, -2.0, 0.80), (8.9, 0.75, -2.3, 0.90), (7.3, 0.55, -2.3, 0.62), (9.9, 0.45, -2.5, 0.62), (10.6, 0.30, -2.3, 0.42), (6.6, 0.28, -2.7, 0.40))):
        p.ball(rr, ("#b4d3d8", "#9cc4cc", "#c0bce4")[i % 3], 8, 5, PLASTIC, squash=0.94).move(x, y, z)
    floor(p, w, 8.4, h, "tin", SEA2, 0.9)
    return p


def hb_tin():
    """A sardine tin with the lid rolled back. The tenants are in bed."""
    p = Piece(421)
    w, h = 21, 14
    H = 12.3
    out, inn = rrect(w, H, 2.9, 0, 0.1, 6), rrect(w - 2.0, H - 2.9, 2.2, 0, 1.0, 6)
    p.sheet(out, "#9fb4bb", t=7.6, mat=TIN, bevel=0.32, holes=[inn], edge_col="#8aa1aa")
    p.wire([(q[0], -0.10, q[1]) for q in offset(inn, 0.22)], 0.22, "#d2e0e3", TIN, True, 6)
    p.sheet(offset(inn, 0.3), "#27506a", t=0, mat=FOIL, scale=1.4).move(0, 6.2, 0)
    p.neon([(q[0], q[1]) for q in offset(inn, -0.45)], AQUA, r=0.13, y=2.6, closed=True, glow=4.5)
    # pillow, four sleepers, one blanket
    p.sheet(rrect(5.6, 8.4, 1.0, -5.9, 1.25, 4), "#2b3f78", t=1.0, mat=KNIT, bevel=0.42, side_mat=KNIT).move(0, 4.6, 0)
    irs = ("#27b7a4", "#ff8a3a", "#7a6bff", "#27b7a4")
    for i in range(4):
        z = 2.35 + i * 2.06
        l = 14.0 - 0.6 * (i % 2)
        x = 0.9 + 0.5 * (i % 2)
        o = smooth([(-l / 2, z), (-l / 2 + 1.4, z + 0.92), (-l / 2 + 4.0, z + 1.04), (l / 2 - 3.0, z + 0.62), (l / 2, z + 1.0), (l / 2 - 0.6, z), (l / 2, z - 1.0), (l / 2 - 3.0, z - 0.62), (-l / 2 + 4.0, z - 1.0), (-l / 2 + 1.4, z - 0.90)], 1)
        c = ("#c3dbe0", "#dce9e6", "#b4cfdc", "#d3e4e4")[i]
        p.sheet([(q[0] + x, q[1]) for q in o], c, t=0.7, mat=TIN, bevel=0.22, side_mat=TIN).move(0, 3.5 - 0.12 * i, 0)
        p.eye(-l / 2 + x + 1.75, z + 0.22, 0.50, 3.45 - 0.12 * i, iris=irs[i], n=14, rim="#35506a")
        p.band([(-l / 2 + x + 3.35 - math.cos(math.radians(a)) * 0.35, z + math.sin(math.radians(a)) * 0.78) for a in (-70, -35, 0, 35, 70)], 0.10, "#46708c", 3.44 - 0.12 * i, False)
    q = []
    for i in range(13):
        q.append((0.4 + 0.35 * math.sin(i * 1.05), 1.3 + 8.1 * i / 12))
    p.sheet([(9.2, 1.3)] + [(9.2, 9.4)] + q[::-1], WHITE, t=0.5, mat=TARTAN, bevel=0.16, side_mat=TARTAN).move(0, 2.5, 0)
    p.sheet([(q_[0] - 0.75, q_[1]) for q_ in q] + [(q_[0] + 0.55, q_[1]) for q_ in q[::-1]], "#e7efe8", t=0.3, mat=KNIT, bevel=0.12, side_mat=KNIT).move(0, 2.2, 0)
    # the lid, rolled up on its key
    lathe(p, [(-8.3, 0.75), (-8.3, 1.02), (7.9, 1.02), (7.9, 0.75)], 14, "#b7c8cd", TIN, axis="X", smooth_=False).move(0, -0.75, 10.9)
    p.wire([(7.4, -0.75, 10.9), (9.2, -0.75, 10.9), (9.7, -0.75, 11.5), (10.7, -0.75, 11.5), (10.9, -0.75, 10.9), (10.7, -0.75, 10.3), (9.7, -0.75, 10.3), (9.2, -0.75, 10.9)], 0.13, STEEL, TIN, k=6)
    p._quad((-8.2, -1.70, 9.6), (16.0, 0, 0), (0, 0.25, 1.1), "#2f66c4", PAPER)
    p.printed("sardines", -5.4, 10.3, 1.35, -1.78, 0, "#2f66c4")
    floor(p, w - 1.5, 7.6, h, "tin", over=0.7)
    return p


def _match(p, x, z, w, h, color, label=None, y=0.0, d=8.0, kind="side", out=0.0, lamp=None):
    """A matchbox the size of a container."""
    m = p.mark()
    if kind == "side":
        p.sheet(rect(w, h), color, t=0.35, bevel=0.12)
        p.box(w - 0.1, d, h, shade(color, 0.7), side=shade(color, 0.9)).move(0, d / 2 + 0.3, 0)
        p.sheet(rect(w - 0.5, h * 0.24, 0, 0.22), "#4a2f2b", t=0.0, mat=CORK).move(0, -0.03, 0)
        for i in range(4):                                                       # container locks
            p.stick((w / 2 - 0.75 - i * 0.62, -0.10, 0.3), (w / 2 - 0.75 - i * 0.62, -0.10, h - 0.3), 0.07, shade(color, 1.5), 4, TIN)
        if label:
            p.printed(label, -w * 0.18, h * 0.62, h * 0.60, -0.04, 0, color)
    else:
        rim = 0.28
        p.sheet(rect(w, h), shade(color, 1.05), t=d, bevel=0.08, holes=[rect(w - 2 * rim, h - 2 * rim, 0, rim)], edge_col=color, side_mat=CARD)
        p.sheet(rect(w - 2 * rim - 0.1, h * 0.60, 0, rim), "#dccfab", t=1.0, layers=2, bevel=0.06).move(0, -out, 0)
        if out > 0:
            for s in (-1, 1):
                p._quad((s * (w / 2 - rim - 0.05), -out if s > 0 else 1.0, rim), (0, (out + 1.0) * s, 0), (0, 0, h * 0.60), "#c9bb95", CARD)
            p._quad((-w / 2 + rim, 1.0, rim + h * 0.5), (w - 2 * rim, 0, 0), (0, 3.0, 0), shade(NIGHT, 0.8), CARD)
        k, n = p.rng.randint(0, 50), max(1, round(w / h))
        p.panel(w - 2 * rim, h - 2 * rim, WINDOW, lamp or HOME, 0, 3.0, rim, ((k, 0), (k + n, 0), (k + n, 1), (k, 1)))
    p.group(m)
    return p.move(x, y, z)


def hb_match():
    """Containers: matchboxes, stacked the way a crane driver on his break would stack them."""
    p = Piece(422)
    _match(p, -3.4, 0.0, 12.4, 4.1, "#2d5f8a", "anchor", 0.2)
    _match(p, 6.4, 0.0, 6.6, 4.1, SEA, None, -0.3, kind="end", out=1.7, lamp="#8fe7ff")
    _match(p, -6.0, 4.15, 6.9, 4.0, "#d8cba6", None, -0.5, kind="end", out=0.9)
    _match(p, 4.0, 4.15, 12.6, 4.0, "#c9543f", "matchbox", 0.4)
    _match(p, -2.2, 8.2, 13.0, 4.1, MIST, "star_chart", 0.1)
    _match(p, 7.9, 8.2, 5.8, 4.1, "#7a5ac4", None, -0.4, kind="end", out=0.0, lamp=HOME)
    for i, x in enumerate((4.6, 5.5, 6.5, 7.3, 8.2)):                            # matches
        z = 2.45 + 0.3 * (i % 2)
        p.box(0.34, 0.34, 1.5, DRIFT, mat=WOOD).move(x, -1.0, z - 0.7)
        p.ball(0.36, CORAL, 7, 5, PLASTIC, squash=1.3).move(x, -1.0, z + 0.95)
    p.neon([(-9.8, 4.12), (10.0, 4.12)], AQUA, r=0.10, y=0.05, glow=6)
    p.neon([(-8.8, 8.18), (10.8, 8.18)], LILAC, r=0.10, y=0.05, glow=6)
    p.neon([(-9.85, 0.5), (-9.85, 8.0)], SNOW, r=0.13, y=0.0, glow=5)
    floor(p, 20.0, 8.0, 13.8, "card", SEA2, 0.8)
    return p


def hb_bottle():
    """A ship in a bottle. The ship is somebody's address."""
    p = Piece(423)
    w, h = 23, 14
    top = h - LEDGE
    R = 4.75
    cz, cy = 5.9, 4.4
    ribs = []
    for i in range(4):
        x = -9.6 + i * 0.9
        ribs += [(x, R), (x + 0.55, R), (x + 0.72, R * 0.955), (x + 0.9, R)]
    prof = [(-10.6, R * 0.70), (-10.5, R * 0.90), (-9.9, R * 0.99)] + ribs + [(4.0, R), (5.0, R * 0.97), (6.6, R * 0.84), (8.0, R * 0.60), (8.9, R * 0.42), (9.6, R * 0.40)]
    n = 26
    a_of = lambda i: 360.0 * (i + 0.5) / n
    first = next(j for j, q in enumerate(prof) if q[0] > -6.2)

    def gone(i, j):
        if not (first <= j < len(prof) - 6):
            return False
        return 205 < a_of(i) % 360 < 318
    # split the long smooth part so that the cut edge is straight
    long_ = [q for q in prof if q[0] <= -6.0] + [(-5.6, R), (3.4, R)] + [q for q in prof if q[0] >= 4.0]
    j0 = next(j for j, q in enumerate(long_) if q[0] == -5.6)
    lathe(p, long_, n, "#bfe0e2", PLASTIC, axis="X", skip=lambda i, j: (j == j0 and 200 < a_of(i) < 322),
          paint=lambda i, j: "#d5eef0" if (j % 4 == 1 and j < 18) else "#a9d3d6").move(0, cy, cz)
    # the cut edge: thick, pale, a little melted
    e0, e1 = 360.0 * math.ceil(200 / 360 * n - 0.5) / n, 360.0 * math.floor(322 / 360 * n + 0.5) / n
    at = lambda x, a, k=1.0: (x, cy + math.sin(math.radians(a)) * R * k, cz - math.cos(math.radians(a)) * R * k)
    m = 9
    rim = [at(-5.6, e0 + (e1 - e0) * i / m) for i in range(m + 1)] + [at(3.4, e1 + (e0 - e1) * i / m) for i in range(m + 1)]
    pipe(p, rim, 0.17, "#eaf6f5", PLASTIC, 6, True)
    # inside: night sky, sea, the ship
    lathe(p, [(-6.0, R * 0.93), (3.8, R * 0.93)], 16, "#1d3f63", FOIL, axis="X", a0=20, a1=180, inside=True, scale=1.6).move(0, cy, cz)
    for x, s in ((-5.75, 1), (3.55, -1)):
        o = [(cy + math.cos(math.tau * i / 18) * R * 0.95, cz + math.sin(math.tau * i / 18) * R * 0.95) for i in range(18)]
        f = p.bm.faces.new([p.bm.verts.new((x, q[0], q[1])) for q in (o if s > 0 else o[::-1])])
        p._paint((f,), "#234a6b", PLASTIC)
        f.normal_update()
        if f.normal.x * s < 0:
            f.normal_flip()
    for i, (y, z, c) in enumerate(((cy + 1.6, 4.4, "#1f6d8c"), (cy + 0.2, 3.7, "#2a8fa4"), (cy - 1.6, 3.0, "#45b6bd"))):
        o = [(-5.7, z - 2.0), (3.5, z - 2.0)]
        for k in range(17):
            u = 1 - k / 16
            o.append((-5.7 + 9.2 * u, z + 0.34 * math.sin(u * math.tau * 2.5 + i * 1.7) + 0.12 * math.sin(u * 40)))
        p.sheet(o, c, t=0.3, mat=FOIL, bevel=0.0, side_mat=FOIL, scale=1.6).move(0, y, 0)
    sh = p.mark()
    p.sheet([(-2.5, 1.1), (-2.0, 0.0), (1.6, 0.0), (2.9, 1.5), (1.9, 1.15), (-1.6, 0.95)], RUST, t=0.9, mat=WOOD, bevel=0.10)
    for x, k in ((-1.1, 0.85), (0.9, 1.0)):
        p.stick((x, 0.45, 0.8), (x, 0.45, 1.0 + 4.0 * k), 0.08, DRIFT, 5, WOOD)
        for j in range(2):
            z0, z1 = 1.5 + j * 1.65 * k, 1.5 + j * 1.65 * k + 1.45 * k
            ww = (1.05 - 0.22 * j) * k
            p.sheet(smooth([(x - ww, z0), (x + ww, z0), (x + ww * 1.12 + 0.2, (z0 + z1) / 2), (x + ww * 0.85, z1), (x - ww * 0.85, z1), (x - ww * 0.8 + 0.2, (z0 + z1) / 2)], 1), "#f0ead8", t=0.0, mat=PAPER).move(0, 0.25 - 0.05 * j, 0)
    for x in (-1.5, -0.4, 0.7):
        p.bulb(x, 0.62, 0.13, HOME, -0.08, 5)
    p.group(sh).move(-1.0, cy - 0.9, 3.35)
    p.neon([(-5.2, cz + 3.6), (3.0, cz + 3.6)], AQUA, r=0.13, y=cy + 0.8, glow=5)
    # a cork in the neck, a cradle under the belly
    lathe(p, [(0.0, 2.05), (0.15, 2.2), (1.7, 2.2), (1.8, 1.8)], 16, "#e6f3f1", PLASTIC, axis="X").move(9.0, cy, cz)
    lathe(p, [(0.0, 1.55), (1.7, 1.75), (1.85, 1.5), (1.86, 0.0)], 14, CORKY, CORK, axis="X").move(10.6, cy, cz)
    p.slab(w - 1.0, 8.4, 0.9, DRIFT2, layers=1).move(0, -0.2, 0)
    for x in (-8.3, 5.6):
        r = R + 0.05 if x < 0 else R * 0.93
        o = [(cy - 4.6, 0.9), (cy + 4.0, 0.9)]
        q = [(-3.6, 0.0), (3.6, 0.0), (3.6, 2.6)] + [(r * math.sin(math.radians(a)), cz - 0.9 - r * math.cos(math.radians(a))) for a in range(40, -41, -10)] + [(-3.6, 2.6)]
        md = p.mark()
        p.sheet(q, DRIFT, t=0.9, mat=WOOD, bevel=0.12)
        p.group(md).turn(90, "Z").move(x + 0.45, cy, 0.9)
    for x in (-10.7, 10.7):
        lolly(p, (x, 0.6), (x, top - 0.2), 1.0, DRIFT, y=-0.1)
        lolly(p, (x, 0.6), (x, top - 0.2), 1.0, shade(DRIFT, 0.6), y=7.2, bolt=False)
    p.printed("star_chart", -8.0, 7.6, 2.3, cy - R - 0.12, 0, "#bfe0e2")
    floor(p, w - 1.0, 8.0, h, "card", SEA, 0.6)
    return p


def hb_sponge():
    """A sponge. Caves in it, lamps in the caves, felt growing out of the damp ones."""
    p = Piece(424)
    w, h = 17.5, 13.5
    top = h - LEDGE
    Y = "#c9a763"
    r = random.Random(12)
    caves = [(-5.0, 3.0, 1.9, 1.7), (0.6, 2.5, 1.5, 1.35), (5.4, 3.7, 2.0, 1.9), (-2.4, 6.6, 1.75, 1.5), (2.6, 6.9, 1.3, 1.2), (-6.3, 7.4, 1.1, 1.0), (6.6, 7.5, 1.0, 0.9)]
    holes = []
    for x, z, a, b in caves:
        holes.append([(x + math.cos(math.tau * i / 14) * a * r.uniform(0.86, 1.10), z + math.sin(math.tau * i / 14) * b * r.uniform(0.86, 1.10)) for i in range(14)])
    small = []
    for _ in range(400):
        x, z, s = r.uniform(-w / 2 + 0.8, w / 2 - 0.8), r.uniform(0.7, 8.7), r.uniform(0.18, 0.46)
        if all(math.hypot(x - c[0], (z - c[1])) > c[2] + s + 0.25 for c in caves) and all(math.hypot(x - q[0], z - q[1]) > q[2] + s + 0.22 for q in small):
            small.append((x, z, s))
        if len(small) >= 34:
            break
    o = [(-w / 2 + 0.3, 0.0), (w / 2 - 0.2, 0.0), (w / 2, 1.2), (w / 2 - 0.25, 4.6), (w / 2 + 0.1, 7.6), (w / 2 - 0.3, 9.4), (-w / 2 + 0.2, 9.4), (-w / 2 - 0.1, 6.6), (-w / 2 + 0.25, 3.2), (-w / 2, 1.0)]
    p.sheet(o, Y, t=2.2, mat=CORK, holes=holes, bevel=0.30, side_mat=CORK, edge_col=shade(Y, 0.80))
    for x, z, s in small:
        p.sheet([(x + math.cos(math.tau * i / 8) * s * r.uniform(0.8, 1.15), z + math.sin(math.tau * i / 8) * s * r.uniform(0.7, 1.1)) for i in range(8)], shade(Y, 0.34), t=0, mat=CORK).move(0, -0.025, 0)
    p.box(w - 0.5, 6.0, 9.4, shade(Y, 0.28), side=shade(Y, 0.85), mat=CORK).move(0, 5.3, 0)
    for i, c in ((0, AQUA), (2, LILAC), (3, AQUA)):
        x, z = caves[i][:2]
        p.neon([(x + (q[0] - x) * 1.17, z + (q[1] - z) * 1.17) for q in holes[i]], c, r=0.10, y=-0.26, closed=True, glow=4.5)
    for i, (x, z, a, b) in enumerate(caves):
        if i in (0, 2, 3):
            port(p, x + 0.1, z + 0.1, min(a, b) * 0.62, (HOME, "#8fe7ff", HOME)[i % 3], CORKY, y=2.0, bolts=0)
        elif i in (1, 4):
            p.ball(0.42, (AQUA, CORAL)[i == 4], 9, 6, NEON).move(x, 1.6, z)
            p.halo(x, z, 2.0, (AQUA, CORAL)[i == 4], 0.9, 14, 0.7)
    for x, z, s in ((-5.6, 1.9, 0.8), (5.0, 2.3, 0.9), (-2.8, 5.6, 0.6)):
        for k in range(5):
            l = s * (1.5 + 0.5 * math.sin(k * 2.1))
            p.sheet([(0, 0), (0.17, l * 0.4), (0.0, l), (-0.17, l * 0.4)], ("#2f8f6d", "#37a58a")[k % 2], t=0.0, mat=KNIT).turn(-44 + 22 * k, "Y").move(x, -0.20 - 0.03 * k, z)
    # the scouring side
    p.sheet([(-w / 2, 9.35), (w / 2 - 0.1, 9.35), (w / 2 + 0.05, 10.8), (w / 2 - 0.2, top), (-w / 2 + 0.1, top), (-w / 2 - 0.05, 10.6)], "#1f7f6c", t=8.2, mat=KNIT, bevel=0.22, side_mat=KNIT, scale=1.7).move(0, 0.1, 0)
    p.neon([(-w / 2 + 0.4, 9.36), (w / 2 - 0.4, 9.36)], SNOW, r=0.10, y=-0.12, glow=5)
    floor(p, w, 8.0, h, "wood", over=0.6)
    return p


def hb_tank():
    """An aquarium. Nobody remembers which side of the glass was the outside."""
    p = Piece(425)
    w, h = 21, 15
    top = h - LEDGE
    W, z0, z1 = 17.4, 1.9, top - 1.3
    win = rrect(W, z1 - z0, 0.7, 0, z0, 3)
    p.sheet(rect(w, top), "#2b5f74", t=1.0, mat=CARD, holes=[win], bevel=0.2)
    p.wire([(q[0], -0.06, q[1]) for q in offset(win, 0.18)], 0.20, NIGHT, PLASTIC, True, 6)
    for s in (-1, 1):
        p.box(0.8, 7.2, top, shade(SEA2, 0.6), side=shade(SEA2, 0.9)).move(s * (w / 2 - 0.45), 4.5, 0)
        p._quad((s * W / 2, 6.6, z0) if s < 0 else (W / 2, 1.0, z0), (0, -5.6, 0) if s < 0 else (0, 5.6, 0), (0, 0, z1 - z0), "#1c6b94", FOIL)
    for i in range(3):                                                           # the water gets lighter upwards
        zz = z0 + (z1 - z0) * i / 3
        p._quad((-W / 2 - 0.4, 6.4 - i * 0.02, zz), (W + 0.8, 0, 0), (0, 0, (z1 - z0) / 3), ("#164a78", "#1b6a96", "#2590ae")[i], FOIL, 0.7)
    p._quad((-W / 2, 1.0, z0 + 0.9), (W, 0, 0), (0, 5.6, 0.7), "#d9c08c", CORK)                      # sand
    p._quad((-W / 2, 0.95, z0), (W, 0, 0), (0, 0, 0.9), "#bfa474", CORK)
    p.neon([(-W / 2 + 0.6, z1 - 0.35), (W / 2 - 0.6, z1 - 0.35)], SNOW, r=0.15, y=2.4, glow=6)
    p.neon([(-W / 2 + 0.6, z0 + 1.75), (W / 2 - 0.6, z0 + 1.75)], LILAC, r=0.11, y=6.0, glow=6)
    for x, y, n, s, c in ((-7.0, 3.6, 5, 5.4, "#2aa37e"), (-5.3, 2.2, 3, 3.6, "#1f8574"), (6.9, 3.0, 5, 6.2, "#2f9f8f"), (3.4, 5.0, 3, 4.0, "#1d7a78")):
        for k in range(n):                                                       # weed
            l = s * (0.7 + 0.3 * math.sin(k * 2.3 + x))
            q = [(0.24 * math.sin(j * 1.3 + k), l * j / 7) for j in range(8)]
            o = [(a - 0.20 * (1 - j / 8), b) for j, (a, b) in enumerate(q)] + [(a + 0.20 * (1 - j / 8), b) for j, (a, b) in reversed(list(enumerate(q)))]
            p.sheet(o[::-1], shade(c, 1.0 + 0.10 * (k % 3)), t=0.0, mat=KNIT).move(x + (k - n / 2) * 0.42, y - 0.08 * k, z0 + 1.0)
    for i, (x, z, l, c, y, left) in enumerate(((-1.6, 8.4, 4.4, CORAL, 2.6, False), (4.7, 9.3, 2.5, "#e8e2d0", 3.6, True), (-6.2, 9.9, 2.1, "#b79bff", 4.6, False),
                                              (1.9, 5.6, 2.8, "#8fd0dd", 3.4, True), (6.4, 6.4, 1.7, "#b79bff", 4.8, True), (-4.2, 5.4, 1.8, "#e8e2d0", 4.4, False))):
        fish(p, x, z, l, c, y, (-6, 4, 0, 8, -5, 6)[i], left)
        p.stick((x, y + 0.05, z + l * 0.16), (x, y + 0.05, z1), 0.022, FROST, 3, PAPER)
    for i in range(9):                                                           # bubbles
        rr = 0.12 + 0.035 * i
        p.ball(rr, "#cfeff2", 7, 5, PLASTIC).move(-7.6 + 0.5 * math.sin(i * 1.7), 1.7, z0 + 1.6 + i * 0.82)
    # somebody's front door on the sea bed: a milk bottle top with a light in it
    lathe(p, [(0, 1.45), (1.25, 1.35), (1.7, 0.75), (1.75, 0.0)], 14, "#e6e0cf", PLASTIC).move(-1.2, 4.4, z0 + 1.2)
    port(p, -1.2, z0 + 1.95, 0.46, HOME, STEEL, y=3.0, bolts=0)
    p.printed("recycle", 8.9, 1.0, 1.1, -0.03, 0, "#2b5f74")
    for x in (-9.5, 9.5):
        for z in (0.9, top - 0.9):
            pin(p, x, z, 0.42, 0, STEEL)
    floor(p, w, 8.2, h, "cork", over=0.7)
    return p


def hb_net():
    """An open frame with a net hung out to dry, and lamps in the net."""
    p = Piece(426)
    w, h = 19, 16
    top = h - LEDGE
    p.box(12.5, 5.6, top - 0.2, shade(SEA2, 0.62), side=shade(SEA2, 0.7)).move(0.8, 6.4, 0)
    for i, (x, z) in enumerate(((-3.0, 2.0), (1.0, 2.0), (5.0, 2.0), (-3.0, 7.6), (5.0, 7.6))):
        k = p.rng.randint(0, 60)
        p.panel(2.4, 3.0, WINDOW, (HOME, "#8fe7ff", HOME, "#ffb27a", HOME)[i], x, 3.50, z, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        for dx, dz, w_, h_ in ((0, -0.4, 3.2, 0.4), (0, 3.0, 3.2, 0.36), (-1.38, 0, 0.42, 3.0), (1.38, 0, 0.42, 3.0)):
            p.box(w_, 0.34, h_, DRIFT, mat=PAPER, bottom=dz > 1).move(x + dx, 3.42, z + dz)
    p.slab(16.0, 3.4, 0.6, DRIFT2, layers=1).move(0.4, 0.6, 5.9)
    rail(p, -7.0, 8.0, 6.5, 0.7, 1.15, 2.5, DRIFT)
    for y, k in ((7.0, 0.6), (0.0, 1.0)):
        for x in (-8.4, 8.4):
            lolly(p, (x, 0.4), (x, top - 0.2), 0.95, shade(DRIFT, k), y, bolt=k == 1.0)
    lolly(p, (-8.4, top - 1.2), (8.4, top - 1.2), 0.75, shade(DRIFT, 0.93), y=-0.35)
    # the net: diagonals on a surface that sags
    X0, X1, Z1 = -8.2, 8.0, top - 1.3

    def at(u, v):
        bot = 3.6 - 2.2 * math.sin(u * math.pi) - 0.9 * math.sin(u * 5.2)
        return Vector((X0 + (X1 - X0) * u, -0.75 - 1.5 * math.sin(v * math.pi * 0.62) * (0.5 + 0.5 * math.sin(u * math.pi)), Z1 + (bot - Z1) * v))
    nu, nv = 15, 9
    for fam in (1, -1):
        for i in range(-nv, nu + nv + 1):
            q = []
            for j in range(nv + 1):
                u = (i + fam * j) / nu
                if 0 <= u <= 1:
                    q.append(at(u, j / nv))
            for a, b in zip(q, q[1:]):
                d = (b - a)
                s = Vector((-d.z, 0, d.x)).normalized() * 0.055
                p._quad(a - s, d, s * 2, "#d8cfb0" if fam > 0 else "#bfb596", PAPER)
    for j in range(0, nv + 1, nv):
        p.wire([at(i / 20, j / nv) for i in range(21)], 0.09, CREAM, PAPER, k=4)
    for i in range(8):
        q = at((i + 0.5) / 8, 0)
        lathe(p, [(-0.45, 0.16), (-0.42, 0.34), (0.42, 0.34), (0.45, 0.16)], 8, CORKY, CORK, axis="X").move(q.x, q.y, q.z)
    for u, v, c in ((0.18, 0.55, AQUA), (0.52, 0.86, SNOW), (0.80, 0.42, AQUA), (0.40, 0.30, LILAC)):
        q = at(u, v)
        p.ball(0.52, c, 8, 5, NEON).move(q.x, q.y - 0.3, q.z)
        p.halo(q.x, q.z, 2.0, c, q.y - 0.9, 14, 0.55)
    q = at(0.62, 0.62)
    fish(p, q.x, q.z, 2.3, "#8fb4c4", q.y - 0.25, 28, True)
    fish(p, q.x + 1.0, q.z - 1.6, 1.8, CORAL, q.y - 0.3, -24)
    lifebelt(p, -8.4, 5.0, 0.85, -0.55)
    floor(p, w, 8.0, h, "wood", over=0.6)
    return p


def hb_hull():
    """Half a freighter that was too good to throw away."""
    p = Piece(427)
    h = 15
    top = h - LEDGE
    d = 7.0
    keel = [(-10.6, 2.0), (-9.4, 1.0), (6.2, 1.0), (9.6, 4.6), (12.4, 9.6), (-10.9, 8.6)]
    p.sheet(keel, "#e2dcc6", t=d, layers=9, bevel=0.22)
    low = [(-10.55, 2.1), (-9.4, 1.05), (6.15, 1.05), (9.5, 4.6), (9.62, 4.8), (-10.7, 4.5)]
    p.decal(low, RUST, CARD, y=-0.03)
    p.decal([(-10.72, 4.5), (9.62, 4.8), (9.95, 5.4), (-10.75, 5.05)], SEA, PAPER, y=-0.05)
    p.sheet([(-11.3, 9.1), (-11.1, 8.3), (12.0, 9.2), (12.9, 10.2)], SEA2, t=d + 0.6, mat=WOOD, bevel=0.10).move(0, -0.3, 0)
    for i in range(5):
        port(p, -8.4 + i * 3.1, 6.75, 0.72, (HOME, HOME, "#8fe7ff", HOME, "#ffb27a")[i], STEEL, bolts=0)
    p.printed("ship_name", 0.6, 3.0, 1.75, -0.06, 0, RUST)
    p.printed("anchor", 9.2, 7.4, 2.0, -0.06, -8, "#e2dcc6")
    patch(p, -6.6, 3.0, 1.9, RUST, -0.04)
    p.tape((-9.8, 6.9), (-6.9, 8.4), 0.9, "#c9c2a4", y=-0.06)
    # cabin
    planking(p, 14.5, top - 9.3, 4, MIST, -2.6, 9.3, 0.7)
    p.box(14.2, 5.0, top - 9.3, shade(SEA, 0.55), side=shade(MIST, 0.8)).move(-2.6, 3.7, 9.3)
    p.sheet(rrect(12.6, 2.2, 0.5, -2.6, 10.1), NIGHT, t=0.25, mat=PLASTIC, bevel=0.06, holes=[rrect(2.7, 1.6, 0.3, -2.6 + 3.05 * k, 10.4) for k in (-1.5, -0.5, 0.5, 1.5)]).move(0, 0.42, 0)
    p.panel(12.4, 2.0, WINDOW, HOME, -2.6, 0.64, 10.2, ((21, 0), (25, 0), (25, 1), (21, 1)))
    p.neon([(-9.7, 13.1), (4.5, 13.1)], AQUA, r=0.12, y=0.2, glow=5.5)
    lolly(p, (8.2, 9.8), (8.2, top), 0.8, DRIFT, y=1.0, bolt=False)
    lolly(p, (6.2, 9.8), (6.2, top), 0.8, shade(DRIFT, 0.7), y=5.0, bolt=False)
    rail(p, 5.4, 11.6, 9.75, 0.0, 1.0, 1.6, FROST)
    lifebelt(p, 7.0, 11.6, 0.7, 0.4)
    # wedges and a chain
    p.slab(17, 7.4, 0.75, DRIFT2, layers=1).move(-1.6, 0.2, 0)
    for x, s in ((-8.6, 1), (3.8, 1), (7.4, -1)):
        o = [(x - 1.4, 0.75), (x + 1.4, 0.75), (x + (1.2 if s < 0 else -1.2), 2.4)] if x < 7 else [(6.4, 0.75), (8.9, 0.75), (8.4, 3.0), (7.2, 1.9)]
        p.sheet(o, DRIFT, t=6.0, mat=WOOD, bevel=0.10).move(0, -0.35, 0)
    p.neon([(-9.4, 0.92), (5.4, 0.92)], LILAC, r=0.11, y=0.75, glow=6)
    links(p, (10.4, -0.2, 6.2), (10.4, -0.2, 0.6), 0.30)
    p.bulb(12.2, 10.9, 0.26, CORAL, -0.2, 7)
    floor(p, 18.5, 7.4, h, "card", SEA, 0.7, x=-1.4)
    return p


def hb_ports():
    """Flats with portholes. Washing out, belts on the rail, geraniums."""
    p = Piece(428)
    w, h = 21.5, 15.5
    top = h - LEDGE
    planking(p, w, top, 12, "#6fa9a6", 0, 0, 0.0)
    shell(p, w, 7.0, top, SEA)
    p.slab(w + 1.2, 2.1, 0.7, DRIFT, layers=1).move(0, -1.5, 6.3)
    glows = (HOME, "#ffb27a", HOME, "#8fe7ff", HOME, HOME)
    for i, x in enumerate((-7.0, 0.2, 7.2)):
        port(p, x, 10.4, 1.45, glows[i], (BRASS, STEEL, BRASS)[i], y=-0.02, bolts=6)
        p.neon([(x + math.cos(math.tau * k / 18) * 2.34, 10.4 + math.sin(math.tau * k / 18) * 2.34) for k in range(18)], (AQUA, LILAC, AQUA)[i], r=0.11, y=-0.30, closed=True, glow=5)
        if i != 1:
            port(p, x + (0.4 if i else -0.4), 3.2, 1.35, glows[i + 3], STEEL, y=-0.02, bolts=6)
    # a round-topped door in the middle, a lamp above it
    dr = [(-1.6, 0.05), (1.6, 0.05), (1.6, 3.4)] + [(1.6 * math.cos(math.radians(a)), 3.4 + 1.5 * math.sin(math.radians(a))) for a in range(20, 161, 20)] + [(-1.6, 3.4)]
    p.sheet(offset(dr, 0.35), DRIFT, t=0.25, mat=WOOD, bevel=0.08).move(0.2, -0.24, 0)
    p.sheet(dr, CORAL, t=0.2, mat=WOOD, bevel=0.06, turned=True).move(0.2, -0.38, 0)
    port(p, 0.2, 3.3, 0.62, HOME, BRASS, y=-0.40, bolts=0)
    p.ball(0.15, BRASS, 6, 4, TIN).move(1.3, -0.5, 1.9)
    p.neon(arc(2.25, 15, 165, 12, 0.2, 3.3), AQUA, r=0.11, y=-0.5, glow=5)
    rail(p, -10.4, 10.4, 7.0, -1.35, 1.2, 1.9, FROST)
    lifebelt(p, -3.4, 7.75, 0.72, -1.75)
    plant(p, 3.0, 7.0, -0.9, 1.0, CORAL, "#2f9f7f")
    plant(p, 9.6, 7.0, -0.9, 0.9, "#e6b85a", "#48b08a")
    plant(p, -9.6, 7.0, -0.9, 1.05, SEA, "#3aa98e")
    laundry(p, (-10.6, -1.75, 5.7), (10.6, -1.75, 5.8), 0.45, 9)
    straw(p, (-10.0, -0.35, 0.2), (-10.0, -0.35, top - 0.4), 0.22, "#2aa7a4", k=6)
    vent(p, 3.7, 11.0, 1.9, 1.5, y=-0.1)
    p.digits(8, 3.7, 4.7, 1.6, -0.16, "#6fa9a6")
    floor(p, w, 8.0, h, "wood", over=0.8)
    return p


def hb_straws():
    """A bundle of drinking straws with a rubber band round it. Light runs down between them."""
    p = Piece(429)
    h = 17
    top = h - LEDGE
    cols = ("#2aa7a4", "#ff7d68", "#2f79a8", "#2aa7a4", "#8a72e0", "#2aa7a4", "#2f79a8")
    p.box(15.4, 5.4, top, shade(DEEP, 0.7)).move(0, 5.2, 0)
    for i in range(7):
        x = -6.75 + 2.25 * i
        y = 0.9 + (0.55 if i % 2 else 0.0)
        straw(p, (x, y, 0.0), (x, y, top), 1.06, cols[i], k=12)
    for i, c in enumerate((SNOW, AQUA, SNOW, AQUA, LILAC, SNOW)):
        x = -5.62 + 2.25 * i
        p.neon([(x, 0.6), (x, top - 0.6)], c, r=0.12, y=0.42, glow=4.5)
    for z, c, t in ((4.0, "#c9543f", 0.75), (11.6, "#c9543f", 0.75)):
        q = [(-8.05, 0.9, z), (-7.6, 0.05, z), (-6.75, -0.24, z), (6.75, -0.24, z), (7.6, 0.05, z), (8.05, 0.9, z)]
        for a, b in zip(q, q[1:]):
            d = Vector(b) - Vector(a)
            p._quad(Vector(a) - Vector((0, 0, t / 2)), d, (0, 0, t), c, PLASTIC)
    m = p.mark()
    p.sheet(rrect(4.6, 3.0, 0.4, 0, -1.5), "#e9e3cf", t=0.3, mat=PAPER, bevel=0.08)
    p.printed("green_dot", 0, 0, 1.7, -0.04, 0, "#e9e3cf")
    p.group(m).turn(-5, "Y").move(1.4, -0.75, 7.9)
    p.stick((0.4, -0.5, 9.3), (0.4, -0.3, 11.3), 0.05, CREAM, 4, PAPER)
    p.stick((2.4, -0.5, 9.5), (2.4, -0.3, 11.3), 0.05, CREAM, 4, PAPER)
    floor(p, 16.0, 7.6, h, "card", SEA2, 0.7)
    return p


def hb_wrap():
    """A house under wraps: bubble wrap pegged over the scaffolding, somebody still at home behind it."""
    p = Piece(430)
    w, h = 19.5, 13
    top = h - LEDGE
    shell(p, w, 6.6, top, "#33546f", y=2.0)
    p.neon([(-w / 2 + 0.6, 0.6), (-w / 2 + 0.6, top - 0.5), (w / 2 - 0.6, top - 0.5), (w / 2 - 0.6, 0.6)], LILAC, r=0.14, y=1.2, glow=5)
    n = 9
    pw = (w - 1.6) / n
    hem = [1.4, 0.9, 1.6, 1.1, 0.5, 0.9, 1.7, 2.9, 4.2]
    ys = [0.4 + (0.55 if i % 2 else 0.0) + 0.15 * math.sin(i * 1.9) for i in range(n + 1)]
    for i in range(n):
        x0, x1 = -w / 2 + 0.8 + pw * i, -w / 2 + 0.8 + pw * (i + 1)
        zb0, zb1 = hem[i], hem[min(i + 1, n - 1)]
        vs = [p.bm.verts.new(q) for q in ((x0, ys[i] - 0.8, zb0), (x1, ys[i + 1] - 0.8, zb1), (x1, ys[i + 1] - 0.1, top - 0.45), (x0, ys[i] - 0.1, top - 0.45))]
        f = p.bm.faces.new(vs)
        p._paint((f,), ("#a9c3dd", "#bcd3e6")[i % 2], BUBBLE, 1.35, "xz")
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    p.sheet(rrect(w - 0.8, 0.5, 0.2, 0, top - 0.75), DRIFT, t=0.35, mat=WOOD, bevel=0.06).move(0, -0.42, 0)
    for i in range(6):
        peg(p, -7.8 + i * 3.1, top - 0.6, 1.5, -0.5, p.rng.uniform(-8, 8))
    window(p, 7.0, 0.9, 2.6, 2.7, HOME, FROST, y=1.95)
    for x, z, c in ((-6.3, 8.6, HOME), (-1.0, 8.7, "#8fe7ff"), (3.9, 8.5, HOME), (-1.2, 3.4, HOME)):
        p.halo(x, z, 2.5, c, -0.75, 14, 0.62)
    p.tape((-9.0, 6.2), (-5.4, 7.4), 1.1, "#e8d9b0", y=-0.72)
    p.printed("handle", -3.4, 6.3, 1.7, -0.75, -4, "#b4cbe2")
    floor(p, w, 8.0, h, "cork", over=0.6)
    return p


def hb_waves():
    """The theatre of the harbour. Every night the sea is played by cardboard, and the real one comes to watch."""
    p = Piece(431)
    w, h = 20.0, 13.6
    top = h - LEDGE
    shell(p, w, 6.4, top, "#27406f", y=2.9)
    p.sheet(rect(w, top, 0, 0), "#2b6a84", t=1.1, holes=[rrect(w - 2.6, top - 2.0, 0.7, 0, 1.0)], bevel=0.12)
    p.sheet(rect(w - 2.0, top - 1.4, 0, 0.7), "#241f52", t=0, mat=PAPER).move(0, 2.85, 0)
    p.box(w - 2.4, 1.9, 0.5, DRIFT2, mat=WOOD, top=DRIFT).move(0, 1.9, 0.75)
    for x, z, r_ in ((-6.4, 10.0, 0.10), (-3.9, 9.4, 0.14), (-1.3, 10.2, 0.09), (3.6, 9.9, 0.12), (5.6, 9.2, 0.09), (7.2, 10.1, 0.13)):
        p.ball(r_, SNOW, 5, 3, NEON).move(x, 2.75, z)
    wave = ((0.0, 0.05), (0.20, 0.06), (0.40, 0.17), (0.60, 0.42), (0.78, 0.74), (0.93, 0.95), (1.07, 1.0), (0.98, 0.76), (0.94, 0.48), (0.96, 0.20))
    rows = ((6.9, 2.30, 4.40, 1.9, -0.6, "#4a4fae", LILAC), (5.5, 1.92, 4.05, 1.8, -2.5, "#3b74b8", None), (4.0, 1.54, 4.40, 1.9, -1.4, "#2f98a8", AQUA), (2.6, 1.16, 3.75, 1.7, -3.1, "#4fb3b4", None), (1.0, 0.78, 4.40, 1.7, -0.2, "#86c9cc", SNOW))
    L = w / 2 - 1.15
    for i, (z, y, P, A, x0, c, g) in enumerate(rows):
        o = []
        x = -L - P + (x0 % P)
        while x < L:
            o += [(x + u * P, z + v * A) for u, v in wave]
            x += P
        o = [q for q in o if -L < q[0] < L]
        o = [(-L, o[0][1])] + o + [(L, o[-1][1])]
        p.sheet([(-L, max(z - 2.2, 0.1)), (L, max(z - 2.2, 0.1))] + o[::-1], c, t=0.26, bevel=0.05, mat=CARD).move(0, y, 0)
        if g:
            p.neon(o[1:-1], g, r=0.085, y=y - 0.12, glow=1.5 if g == SNOW else 3.4)
    # the hero of the play
    m = p.mark()
    for a, b, c_, d_, k in (((-1.9, 1.25), (-0.95, 0.0), (0.0, 0.0), (0.0, 0.85), 1.0), ((0.0, 0.85), (0.0, 0.0), (0.95, 0.0), (1.9, 1.25), 0.78)):
        p.sheet([a, b, c_, d_], shade("#efe9da", k), t=0, mat=NEWS)
    p.sheet([(-0.95, 0.9), (0.0, 0.8), (0.0, 2.5)], "#efe9da", t=0, mat=NEWS).move(0, 0.08, 0)
    p.sheet([(0.0, 0.8), (0.95, 0.9), (0.0, 2.5)], shade("#efe9da", 0.78), t=0, mat=NEWS).move(0, 0.08, 0)
    p.group(m).turn(-9, "Y").move(2.6, 1.72, 5.3)
    p.bulb(2.95, 8.0, 0.17, CORAL, 1.62, 5)
    p.stick((2.6, 1.75, 5.5), (2.6, 1.95, 1.2), 0.07, DRIFT, 4, WOOD)
    # curtain, footlights
    for s_ in (-1, 1):
        p.sheet([(s_ * 8.9, 11.2), (s_ * 5.7, 11.2), (s_ * 6.9, 8.6), (s_ * 7.9, 6.4), (s_ * 8.0, 1.3), (s_ * 8.9, 1.3)][::s_], "#b4443e", t=0.0, mat=KNIT).move(0, 0.42, 0)
        p.box(1.3, 0.25, 0.30, "#e0b45c", mat=PLASTIC).move(s_ * 8.25, 0.35, 6.3)
    for i in range(7):
        x = -6.6 + 2.2 * i
        p.ball(0.13, HOME, 6, 3, NEON).move(x, -0.10, 1.10)
        p.halo(x, 1.25, 1.1, HOME, -0.16, 10, 0.4)
    p.box(w - 3.0, 0.5, 0.36, NIGHT, mat=WOOD).move(0, -0.05, 0.62)
    p.neon([(-L - 0.35, 0.9), (-L - 0.35, top - 0.45), (L + 0.35, top - 0.45), (L + 0.35, 0.9)], CORAL, r=0.11, y=-0.28, glow=4.0)
    floor(p, w, 8.4, h, "wood", over=0.7)
    return p


def hb_coat():
    """A raincoat, hung out to dry in the spring. Somebody has moved in: the buttons are lit."""
    p = Piece(432)
    w, h = 17.6, 17.0
    top = h - LEDGE
    Y = "#dd9827"
    shell(p, w, 6.0, top, "#2a5570", y=2.5)
    planking(p, w - 0.4, top, 8, "#3f7f8b", z=0.0, y=2.2, t=0.3)
    for x in (-w / 2 + 0.55, w / 2 - 0.55):
        p.box(0.85, 0.85, top, shade(DRIFT, 0.9), mat=WOOD).move(x, 0.55, 0)
    p.box(w, 0.6, 0.6, DRIFT, mat=WOOD, bottom=True).move(0, 0.55, top - 0.75)
    # the hanger
    p.wire([(0.0, 0.2, 13.2), (0.0, 0.2, 14.0), (0.55, 0.2, 14.45), (0.35, 0.2, 15.0), (-0.25, 0.2, 15.05)], 0.13, STEEL, TIN, k=5)
    # the coat: two sleeves, two flaps, a hood
    for s_ in (-1, 1):
        o = [(s_ * q[0], q[1]) for q in ((3.3, 11.7), (5.3, 10.9), (6.5, 9.0), (7.9, 3.9), (7.5, 3.3), (5.9, 3.0), (5.3, 3.4), (4.5, 8.4))]
        p.sheet(o[::-s_], shade(Y, 0.92), t=1.0, mat=PLASTIC, bevel=0.30, side_mat=PLASTIC, edge_col=shade(Y, 0.8)).move(0, 0.65, 0)
        a, b = (s_ * 7.42, 5.7), (s_ * 5.02, 5.1)
        p.sheet([(a[0], a[1] + 0.32), (b[0], b[1] + 0.32), (b[0], b[1] - 0.32), (a[0], a[1] - 0.32)][::s_], "#c8d8dc", t=0, mat=FOIL).move(0, 0.62, 0)
        p.neon([(a[0], a[1] + 0.42), (b[0], b[1] + 0.42)], SNOW, r=0.08, y=0.50, glow=3.4)
        f = [(s_ * q[0], q[1]) for q in ((-0.25, 12.0), (3.4, 11.8), (4.7, 10.6), (4.5, 7.0), (5.4, 1.2), (3.4, 0.75), (1.5, 0.95), (0.05, 5.0))]
        p.sheet(f[::-s_], Y if s_ < 0 else shade(Y, 1.06), t=0.55, mat=PLASTIC, bevel=0.20, side_mat=PLASTIC, edge_col=shade(Y, 0.8)).move(0, 0.10 if s_ < 0 else 0.30, 0)
        q = [(s_ * 5.05, 2.75), (s_ * 1.35, 2.35)]
        p.sheet([(q[0][0], q[0][1] + 0.32), (q[1][0], q[1][1] + 0.32), (q[1][0], q[1][1] - 0.32), (q[0][0], q[0][1] - 0.32)][::s_], "#c8d8dc", t=0, mat=FOIL).move(0, 0.06 if s_ < 0 else 0.26, 0)
        p.neon([(q[0][0], q[0][1] + 0.42), (q[1][0], q[1][1] + 0.42)], SNOW, r=0.08, y=-0.06 if s_ < 0 else 0.14, glow=3.4)
        window(p, s_ * 2.95, 4.15, 2.3, 1.9, HOME, shade(Y, 0.7), y=0.02 if s_ < 0 else 0.22)
        p.sheet([(s_ * 1.55, 6.35), (s_ * 4.35, 6.35), (s_ * 4.35, 5.85), (s_ * 2.95, 5.55), (s_ * 1.55, 5.85)][::-s_], shade(Y, 0.86), t=0.3, mat=PLASTIC, bevel=0.08).move(0, -0.30 if s_ < 0 else -0.10, 0)
    p.sheet(rrect(1.7, 6.5, 0.4, 0.0, 5.3), shade(Y, 0.9), t=0.3, mat=PLASTIC, bevel=0.09).move(0, -0.22, 0)
    for i, z in enumerate((6.2, 7.9, 9.6, 11.2)):
        port(p, 0.0, z, 0.56, (HOME, "#8fe7ff", HOME, CORAL)[i], BRASS, y=-0.42, bolts=0)
    # hood: the attic
    p.sheet(circle(2.9, 22, 0, 12.6), Y, t=1.5, holes=[circle(1.95, 18, 0, 12.35)], mat=PLASTIC, bevel=0.35, side_mat=PLASTIC, edge_col=shade(Y, 0.75)).move(0, -0.45, 0)
    p.sheet(circle(2.0, 18, 0, 12.35), NIGHT, t=0, mat=PAPER).move(0, 0.55, 0)
    window(p, 0.0, 11.5, 1.9, 1.8, HOME, DRIFT, y=0.45)
    # the way in, between the flaps
    p.sheet(rrect(2.3, 3.6, 0.3, 0, 0.0), "#b4443e", t=0.3, mat=WOOD, bevel=0.08, turned=True).move(0, 1.7, 0)
    pin(p, 0.7, 1.7, 0.13, 1.65, BRASS)
    p.bulb(0.0, 4.1, 0.20, HOME, 1.45, 6)
    r = random.Random(4)
    for x in (-6.7, -4.2, -2.4, 3.6, 7.1):                                      # still dripping
        p.ball(0.15, "#9fe9f4", 5, 3, NEON, squash=1.7).move(x, 0.2, r.uniform(0.35, 0.65) if abs(x) < 5.5 else r.uniform(1.4, 2.6))
    floor(p, w, 8.2, h, "card", SEA2, over=0.8)
    return p


# --- crowns -----------------------------------------------------------------------------------------------------------------
def brolly(p, R, z, y, c1, c2, under="#2a3f63", ribs=8, sag=0.42, cut=0.20, tilt=0.0):
    """An open umbrella seen from the street: we look up into it. Tip at z + R * sag, points hang down between the ribs."""
    m = p.mark()
    n = ribs * 4
    rows = 5
    top = R * sag

    def at(i, j, k=1.0):
        a = math.tau * i / n
        t = j / rows
        f = abs(((i % 4) / 4.0) - 0.5) * 2                                        # 1 on a rib, 0 between two
        r = R * math.sin(t * 1.32) / math.sin(1.32) * (1 - 0.07 * (1 - f) * t)
        zz = top * (math.cos(t * 1.32) - math.cos(1.32)) / (1 - math.cos(1.32)) + (1 - f) * cut * R * 0.55 * t ** 3 - 0.05 * R * t ** 4 * f
        return Vector((math.cos(a) * r, math.sin(a) * r, zz * k))
    for inner in (0, 1):
        vs = [[p.bm.verts.new(at(i, j) - Vector((0, 0, 0.10 * inner))) for i in range(n)] if j else [p.bm.verts.new(at(0, 0) - Vector((0, 0, 0.10 * inner)))] for j in range(rows + 1)]
        for j in range(rows):
            for i in range(n):
                q = (i + 1) % n
                f = (vs[j][0], vs[j + 1][i], vs[j + 1][q]) if j == 0 else (vs[j][i], vs[j + 1][i], vs[j + 1][q], vs[j][q])
                f = p.bm.faces.new(f[::-1] if inner else f)
                c = (c1, c2)[((i // 4)) % 2]
                p._paint((f,), under if inner else c, PLASTIC if not inner else PAPER, 1.0)
                f.smooth = False
    for k in range(ribs):                                                         # the wire ribs
        a = math.tau * k / ribs
        q = [at(k * 4, j) - Vector((0, 0, 0.16)) for j in range(1, rows + 1)]
        p.wire(q, 0.055 * R / 6, STEEL, TIN, k=4)
        e = at(k * 4, rows)
        p.ball(0.13 * R / 6, FROST, 6, 4, PLASTIC).move(e.x, e.y, e.z - 0.12)
        p.stick(at(k * 4, 3) - Vector((0, 0, 0.18)), (0, 0, top * 0.38), 0.045 * R / 6, STEEL, 4, TIN)
    p.stick((0, 0, top - 0.1), (0, 0, top + R * 0.16), 0.10 * R / 6, STEEL, 6, TIN, r2=0.04)
    p.group(m)
    if tilt:
        p.turn(tilt, "Y")
    p.move(0, y, z)
    return [Vector((math.cos(math.tau * k / ribs) * R * 0.98, y + math.sin(math.tau * k / ribs) * R * 0.98, z - 0.12)) for k in range(ribs)]


def hb_crown_brolly():
    """An umbrella that believes it is a jellyfish."""
    p = Piece(441)
    planking(p, 10.5, 4.2, 4, MIST, 0, 0, 0.0)
    shell(p, 10.5, 6.6, 4.2, SEA)
    for x in (-2.6, 2.6):
        port(p, x, 2.15, 0.95, (HOME, "#8fe7ff")[x > 0], STEEL, y=-0.02)
    p.slab(11.8, 7.8, 0.8, DRIFT2, layers=1, joints=False).move(0, -0.7, 4.2)
    rail(p, -5.4, 5.4, 5.0, -0.5, 1.1, 1.8, FROST)
    y = 3.4
    p.stick((0, y, 5.0), (0, y, 18.4), 0.26, DRIFT, 9, WOOD)
    p.tube(0.7, 0.8, NIGHT, 10, r2=0.4, mat=PLASTIC).move(0, y, 5.0)
    tips = brolly(p, 9.2, 13.4, y, "#8f7be0", "#dfe3f6", "#3a2f6e", sag=0.60, cut=0.26)
    r = random.Random(3)
    for k, t in enumerate(tips):                                                   # ribbons of light
        if t.y > y + 4.0:
            continue
        l = (6.2, 4.2, 7.4, 5.2, 6.8, 4.6, 5.8, 5.0)[k]
        q = [(t.x + 0.34 * math.sin(i * 0.9 + k * 1.7) * min(i / 3, 1), t.y, t.z - 0.3 - l * i / 9) for i in range(10)]
        p.neon(q, (SNOW, LILAC, AQUA, SNOW)[k % 4], r=0.13, glow=4.5)
    p.ball(0.85, "#ff9c86", 12, 8, NEON).move(0, y, 14.6)
    p.halo(0, 14.6, 7.0, CORAL, y - 1.0, 20, 0.42)
    for i, (x, dy, z) in enumerate(((-1.6, -0.8, 11.0), (1.4, -1.0, 9.4), (0.4, -0.7, 12.4))):
        p.neon([(x + 0.26 * math.sin(j * 1.1 + i), y + dy, z + 2.2 - 3.4 * j / 7) for j in range(8)], LILAC, r=0.09, glow=4.5)
    return p


def hb_crown_bottle():
    """A washing-up bottle, retired, now a block of flats with a view."""
    p = Piece(442)
    B, B2 = "#2f9fa8", "#247f8c"
    o = [(-6.0, 0.6), (-5.4, 0.0), (5.4, 0.0), (6.0, 0.6), (6.2, 7.0), (5.9, 11.2), (4.9, 14.0), (2.6, 15.6), (2.4, 16.6), (-2.4, 16.6), (-2.6, 15.6), (-4.9, 14.0), (-5.9, 11.2), (-6.2, 7.0)]
    o = smooth(o, 1)
    grip = smooth([(2.3, 8.3), (4.2, 8.0), (4.7, 10.4), (3.8, 12.9), (2.5, 13.2), (2.0, 10.8)], 1)
    p.sheet(o, B, t=5.8, mat=PLASTIC, bevel=0.75, holes=[grip], edge_col=B2)
    p.sheet([(q[0], q[1]) for q in offset(o, -0.4)], shade(B, 0.42), t=0, mat=PLASTIC, holes=[offset(grip, 0.3)]).move(0, 5.9, 0)
    for z in (0.9, 1.5):
        p.band([(-5.4, z), (5.4, z)], 0.16, shade(B, 1.45), -0.03, False, PLASTIC)
    lab = rrect(7.6, 6.3, 0.9, -1.7 + 0.5, 1.9 + 0.3)
    p.sheet(lab, "#f1ede0", t=0.18, mat=PAPER, bevel=0.05).move(0, -0.18, 0)
    p.printed("fizz", -1.2, 5.35, 5.6, -0.22, 0, "#f1ede0", w=6.8)
    p.neon(offset(lab, 0.32), AQUA, r=0.14, y=-0.45, closed=True, glow=5.5)
    for x, z in ((-3.4, 10.3), (-0.4, 10.3), (-1.9, 12.9)):
        port(p, x, z, 0.72, (HOME, "#ffb27a", HOME)[int(x + 4) % 3], FROST, y=-0.02, bolts=0)
    lathe(p, [(0, 2.5), (0.5, 2.62), (2.6, 2.4), (2.7, 1.5), (3.4, 1.35), (5.0, 0.62), (5.2, 0.5), (5.2, 0.0)], 18, CORAL, PLASTIC, smooth_=False, paint=lambda i, j: shade(CORAL, 0.86) if (i % 2 and j < 2) else CORAL).move(0, 2.9, 16.5)
    p.bulb(0, 22.0, 0.34, SNOW, 2.9, 7)
    # a balcony in the handle
    p.box(2.7, 1.6, 0.25, DRIFT, mat=WOOD, bottom=True).move(3.4, 0.3, 8.6)
    plant(p, 3.7, 8.85, 0.0, 0.7, CORAL)
    p.neon([(4.55, 9.0), (4.75, 10.4), (4.0, 12.6)], LILAC, r=0.10, y=0.9, glow=4.5)
    return p


def hb_crown_milk():
    """The top of a milk carton: the finest roof there is."""
    p = Piece(443)
    W, D, H = 12.5, 9.0, 11.0
    C, C2 = "#ccd6d0", "#b3c1bf"
    p.box(W, D, H, C, side=C2, mat=CARD).move(0, D / 2 + 0.2, 0)
    p.sheet(rect(W, H), C, t=0.2, bevel=0.10, side_mat=PAPER)
    p.decal([(-W / 2 + 0.05, 0.05), (W / 2 - 0.05, 0.05), (W / 2 - 0.05, 2.6)] + [(W / 2 - 0.05 - (W - 0.1) * i / 16, 2.7 + 0.42 * math.sin(i / 16 * math.tau * 2.5)) for i in range(17)], "#2c78b0", PAPER, y=-0.03)
    # the gable: a slope towards us, folded-in triangles at the sides, a fin on top
    rz, ry = H + 5.4, D / 2 + 0.2
    p.poly([(-W / 2, 0.1, H), (W / 2, 0.1, H), (W / 2 - 0.3, ry - 0.2, rz), (-W / 2 + 0.3, ry - 0.2, rz)], "#2c78b0", CARD)
    for s in (-1, 1):
        f = p.bm.faces.new([p.bm.verts.new(q) for q in ((s * W / 2, 0.1, H), (s * W / 2, D + 0.2, H), (s * (W / 2 - 1.6), ry, rz - 0.6))])
        f.normal_update()
        if f.normal.x * s < 0:
            f.normal_flip()
        p._paint((f,), shade("#2c78b0", 0.7), CARD)
    p.sheet(rect(W - 0.5, 2.6, 0, rz - 0.15), C, t=0.5, layers=1, bevel=0.10).move(0, ry - 0.4, 0)
    for i in range(16):
        p.box(0.16, 0.06, 2.0, C2, mat=PAPER).move(-5.6 + i * 0.75, ry - 0.42, rz + 0.1)
    p.neon([(-W / 2 + 0.4, rz + 2.75), (W / 2 - 0.4, rz + 2.75)], SNOW, r=0.15, y=ry - 0.3, glow=6)
    # skylight in the slope
    for x in (-3.2, 3.2):
        m = p.mark()
        p.sheet(rrect(3.0, 2.6, 0.3), FROST, t=0.3, mat=PLASTIC, bevel=0.07, holes=[rrect(2.4, 2.0, 0.2, 0, 0.3)])
        k = p.rng.randint(0, 50)
        p.panel(2.5, 2.1, WINDOW, (HOME, "#8fe7ff")[x > 0], 0, 0.16, 0.25, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        p.group(m).turn(-39, "X").move(x, 0.92, H + 1.45)
    p.printed("milk", -2.2, 6.2, 6.8, -0.06, 0, C)
    for z in (2.35, 10.15):
        p.neon([(-5.2, z), (0.8, z)], AQUA, r=0.09, y=-0.45, glow=4)
    for z in (4.0, 7.4):
        window(p, 3.7, z, 2.3, 2.2, HOME, "#2c78b0")
    p.stick((3.0, 1.6, rz - 2.0), (5.0, 1.0, rz + 4.2), 0.42, "#f0ede2", 9, PLASTIC)
    pipe(p, [(5.0, 1.0, rz + 4.2), (5.35, 0.9, rz + 5.1), (6.1, 0.8, rz + 5.6), (7.6, 0.7, rz + 5.9)], 0.42, CORAL, k=9)
    antenna(p, -4.6, rz - 0.5, 5.4, 3.6, tip=AQUA)
    return p


def hb_crown_mast():
    """A mast with everything a mast should have: nest, yards, washing-line of flags, a light nobody can miss."""
    p = Piece(444)
    lath(p, 9.0, 4.4, 9, "#6fa9a6", 0, 0, 0)
    shell(p, 9.0, 6.0, 4.4, SEA)
    p.slab(10.4, 7.2, 0.8, DRIFT2, layers=1, joints=False).move(0, -0.6, 4.4)
    window(p, 0, 1.2, 4.4, 2.0, HOME, DRIFT, n=2)
    y = 2.8
    lathe(p, [(0, 0.62), (17.0, 0.36), (18.4, 0.22)], 10, DRIFT, WOOD).move(0, y, 5.2)
    for z, l, d in ((11.4, 6.6, 3.0), (17.0, 4.6, -2.0)):
        m = p.mark()
        pipe(p, [(-l, 0, 0), (-l * 0.5, 0, 0), (l * 0.5, 0, 0), (l, 0, 0)], [0.16, 0.28, 0.28, 0.16], shade(DRIFT, 0.92), WOOD, 7)
        p.group(m).turn(d, "Y").move(0, y - 0.55, z)
    # the nest is half a yoghurt pot
    lathe(p, [(0, 1.15), (1.9, 1.55), (2.05, 1.72), (2.2, 1.72), (2.2, 1.4)], 14, "#eae4d2", PLASTIC, paint=lambda i, j: CORAL if j in (1, 2) else "#eae4d2").move(0, y - 0.1, 18.6)
    p.neon([(1.75 * math.cos(math.radians(a)), y - 0.1 + 1.75 * math.sin(math.radians(a)), 18.75) for a in range(180, 361, 20)], AQUA, r=0.10, glow=5)
    p.stick((0, y, 20.4), (0, y, 23.2), 0.12, STEEL, 6, TIN)
    p.bulb(0, 23.4, 0.46, CORAL, y, 7)
    for s in (-1, 1):                                                             # rigging
        rope(p, (s * 5.0, 0.4, 5.2), (s * 0.3, y, 18.6), 0, 0.055)
        rope(p, (s * 5.0, 4.6, 5.2), (s * 0.3, y, 18.6), 0, 0.045, shade(CREAM, 0.6))
        for k in range(1, 9):
            t = k / 9.5
            a, b = Vector((s * 5.0, 0.4, 5.2)).lerp(Vector((s * 0.3, y, 18.6)), t), Vector((s * 0.45, y - 0.3, 5.2)).lerp(Vector((s * 0.3, y, 18.6)), t)
            if k < 7:
                p.stick(a, a.lerp(b, 0.55), 0.04, CREAM, 4, PAPER)
    cols = (CORAL, "#f0ead8", "#2f6fb8", "#e6b85a", "#2aa7a4", "#f0ead8", "#8a72e0", CORAL)
    for s, k0 in ((-1, 0), (1, 3)):
        a, b = Vector((s * 6.4, y - 0.8, 11.5)), Vector((s * 0.6, y - 0.7, 19.0))
        p.cable(a, b, 0.5, 0.045, CREAM, 6, PAPER)
        for i in range(6):
            t = (i + 0.5) / 6
            q = a.lerp(b, t) - Vector((0, 0, 0.5 * 4 * t * (1 - t)))
            c = cols[(i + k0) % 8]
            if i % 3 == 1:
                p.sheet([(q.x - 0.62, q.z), (q.x + 0.62, q.z), (q.x, q.z - 1.35)][::-1], c, t=0, mat=PAPER).move(0, q.y - 0.03, 0)
            else:
                p.sheet([(q.x - 0.60, q.z), (q.x + 0.60, q.z), (q.x + 0.56, q.z - 1.15), (q.x - 0.64, q.z - 1.15)][::-1], c, t=0, mat=PAPER).move(0, q.y - 0.03, 0)
                if i % 3 == 2:
                    p.sheet(circle(0.27, 10, q.x - 0.02, q.z - 0.58), cols[(i + k0 + 2) % 8], t=0, mat=PAPER).move(0, q.y - 0.06, 0)
    p.neon([(0.0, y - 0.75, 5.6), (0.0, y - 0.6, 11.0)], AQUA, r=0.12, glow=5.5)
    p.neon([(0.0, y - 0.6, 11.9), (0.0, y - 0.5, 18.2)], SNOW, r=0.11, glow=5.5)
    return p


def hb_crown_duck():
    """The harbour's oldest resident. Does not talk about the bath."""
    p = Piece(445)
    Y = "#eeb63a"
    p.slab(15, 8, 1.0, DRIFT2, layers=1, joints=False).move(0, 0, 0)
    lathe(p, [(0, 6.0), (0.3, 6.6), (2.4, 7.0), (2.8, 7.2), (3.0, 7.2), (3.0, 6.7)], 22, "#d5e6e8", TIN, smooth_=False).move(0, 4.6, 1.0)
    p.neon([(7.35 * math.cos(math.radians(a)), 4.6 + 7.35 * math.sin(math.radians(a)), 3.1) for a in range(180, 361, 12)], AQUA, r=0.13, glow=5)
    r = random.Random(8)
    for i in range(17):                                                           # foam
        a = math.radians(180 + 180 * (i + 0.5) / 17)
        p.ball(r.uniform(0.75, 1.25), "#eaf4f4", 7, 4, PLASTIC).move(math.cos(a) * 5.9, 4.6 + math.sin(a) * 5.6, 4.0 + r.uniform(-0.2, 0.4))
    m = p.mark()
    p.ball(5.0, Y, 18, 11, PLASTIC, squash=0.74)
    for v in p.last:                                                              # a tail and a chest
        if v.co.x < -2.0:
            v.co.z += (-v.co.x - 2.0) ** 2 * 0.30
            v.co.y *= 0.92
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    p.group(m).move(0, 0, 3.0)
    p.ball(3.15, Y, 18, 11, PLASTIC, squash=0.95).move(2.4, -0.5, 8.4)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    w = smooth([(-3.6, 3.4), (-0.4, 1.5), (1.5, 2.6), (1.0, 4.2), (-1.4, 5.0), (-4.2, 5.4)], 2)
    p.sheet(w, shade(Y, 0.9), t=0.7, mat=PLASTIC, bevel=0.3).move(-0.4, -4.95, 0)
    b = p.mark()
    lathe(p, [(0, 1.15), (0.7, 1.05), (1.5, 0.75), (1.9, 0.30), (2.0, 0.0)], 12, "#ff7d45", PLASTIC, axis="X").size(1, 1.0, 0.42)
    p.group(b).turn(-52, "Z").move(4.1, -2.9, 8.0)
    p.eye(1.6, 9.35, 0.72, -3.35, iris="#2b2f45", n=16, rim="#3a3550")
    p.eye(4.15, 9.35, 0.60, -2.85, iris="#2b2f45", n=16, rim="#3a3550")
    # his cap: a jam-jar lid
    c = p.mark()
    lathe(p, [(0, 2.3), (0.7, 2.35), (1.0, 3.0), (1.5, 2.9), (1.75, 1.7), (1.8, 0.0)], 18, "#f2eee2", PLASTIC, paint=lambda i, j: NIGHT if j == 0 else "#f2eee2", smooth_=False)
    p.sheet([(-1.7, 0.05), (1.7, 0.05), (1.4, -0.35), (-1.4, -0.35)], NIGHT, t=1.2, mat=PLASTIC, bevel=0.1).move(0, -3.0, 0)
    p.printed("anchor", 0, 1.05, 1.0, -2.98, 0, "#f2eee2")
    p.group(c).turn(-8, "Y").move(2.3, -0.5, 10.9)
    p.group(m).move(0, 4.6, 2.6)
    return p


def hb_crown_glove():
    """A washing-up glove full of wind. It greets everyone, and it means it."""
    p = Piece(447)
    C = "#e2503c"
    p.slab(13, 7.4, 0.9, DRIFT2, layers=1, joints=False).move(0, 0.2, 0)
    m = p.mark()
    lathe(p, [(0.0, 3.35), (0.35, 3.75), (0.8, 3.6), (1.1, 3.1), (3.4, 2.75), (5.2, 3.0), (7.4, 4.0), (9.6, 4.35), (11.2, 3.9), (12.0, 2.6), (12.2, 0.0)], 18, C, PLASTIC, paint=lambda i, j: "#f0e4d6" if j < 3 else C).size(1.0, 0.62, 1.0)
    for x0, x1, z0, z1, r_ in ((-3.1, -4.4, 10.2, 15.6, 1.05), (-1.1, -1.5, 11.0, 18.0, 1.12), (1.05, 1.35, 11.0, 17.6, 1.10), (3.0, 4.1, 10.2, 15.0, 0.98)):
        q = [(x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t) for t in (0.0, 0.45, 0.85, 0.97, 1.02)]
        pipe(p, q, [r_, r_ * 1.03, r_ * 0.98, r_ * 0.62, r_ * 0.15], C, k=10)
    pipe(p, [(1.6, 0.2, 4.6), (4.9, 0, 8.0), (6.9, 0, 10.4), (7.6, 0, 11.3), (7.8, 0, 11.6)], [1.5, 1.32, 1.12, 0.70, 0.15], C, k=10)
    port(p, -0.1, 7.6, 1.15, HOME, "#f0e4d6", y=-2.62, bolts=0)
    p.group(m).turn(-7, "Y").move(-0.6, 3.6, 1.0)
    p.neon([(math.cos(math.radians(a)) * 3.45 - 0.2, 3.6 + math.sin(math.radians(a)) * 2.35, 4.6) for a in range(176, 366, 14)], AQUA, r=0.15, glow=5.5)
    for x in (-5.4, 5.4):
        p.stick((x, 1.0, 0.8), (x * 0.52, 2.6, 5.4), 0.06, "#cdbb94", 3, PAPER)
        pin(p, x, 1.0, 0.22, 0.95, STEEL)
    gull(p, -4.0, 3.2, 18.75, 0.85)
    p.bulb(3.0, 1.35, 0.24, HOME, 0.2, 6)
    return p


def hb_crown_boat():
    """Yesterday's paper, folded by a child, left on a roof by last year's flood."""
    p = Piece(448)
    N = "#ece6d6"
    for x in (-3.4, 3.4):
        p.sheet([(-1.7, 0), (1.7, 0), (1.1, 1.5), (-1.1, 1.5)], CORKY, t=4.6, mat=CORK, bevel=0.2, side_mat=CORK).move(x, 1.2, 0)
    m = p.mark()
    D = 2.7                                                                                    # the fold in the middle comes towards us
    far = [((-10.6, 0, 6.9), (-5.0, 0.6, 0.0), (0, D, 0.0), (0, D, 4.3)), ((0, D, 4.3), (0, D, 0.0), (5.0, 0.6, 0.0), (10.6, 0, 6.9))]
    for i, q in enumerate(far):
        p.poly(q, shade(N, 0.62), NEWS, 1.3, True)
    p.poly([(-5.3, 0.1, 4.6), (0, -1.2, 4.0), (0, -0.2, 12.4)], N, NEWS, 1.3, True)
    p.poly([(0, -1.2, 4.0), (5.3, 0.1, 4.6), (0, -0.2, 12.4)], shade(N, 0.80), NEWS, 1.3, True)
    near = [((-10.6, 0, 6.9), (-5.0, -0.6, 0.0), (0, -D, 0.0), (0, -D, 4.1)), ((0, -D, 4.1), (0, -D, 0.0), (5.0, -0.6, 0.0), (10.6, 0, 6.9))]
    for i, q in enumerate(near):
        p.poly(q, shade(N, (1.0, 0.84)[i]), NEWS, 1.3, True)
    p.neon([(-10.0, -0.20, 6.75), (-5.0, -1.05, 5.40), (0, -D - 0.18, 4.05), (5.0, -1.05, 5.40), (10.0, -0.20, 6.75)], AQUA, r=0.12, glow=4.6)
    port(p, 0.0, 7.4, 0.95, HOME, BRASS, y=-1.35, bolts=6)
    p.group(m).turn(4, "Y").move(0, 3.4, 1.35)
    p.ball(0.34, CORAL, 7, 4, NEON).move(0.86, 3.2, 14.0)
    p.halo(0.86, 14.0, 3.0, CORAL, 2.6, 14, 0.6)
    lamps(p, (-10.0, 3.0, 9.1), (0.8, 3.2, 13.9), 1.0, (HOME, "#8fe7ff", HOME), 6, 0.20, 3.6)
    ladder(p, 4.6, 0.7, 0.0, 3.6)
    return p


def hb_sign():
    """On the roofs: which town this is, for anyone arriving from above."""
    p = Piece(446)
    w = 24
    for x in (-8.5, 0, 8.5):
        lolly(p, (x - 1.4, 0), (x, 5.6), 0.75, DRIFT, y=1.6)
        lolly(p, (x + 1.4, 0), (x, 5.6), 0.75, shade(DRIFT, 0.85), y=2.0)
    p.slab(w, 3.0, 0.9, DRIFT2, layers=1).move(0, 0.4, 4.7)
    pts = [(-w / 2, 5.7), (w / 2, 5.7), (w / 2, 11.4)]
    n = 26
    for i in range(n + 1):
        u = 1 - i / n
        pts.append((-w / 2 + w * u, 12.6 + 1.25 * math.sin(u * math.tau * 1.5 + 0.4)))
    pts.append((-w / 2, 11.4))
    p.sheet(pts, NIGHT, t=0.9, bevel=0.2)
    top = [q for q in pts[3:-1]]
    p.neon([(q[0], q[1] + 0.42) for q in top], AQUA, r=0.17, y=0.3, glow=5.5)
    bent(p, "HARBOUR", 3.7, SNOW, 0.0, -0.50, 7.65, r=0.19, glow=5, gap=0.21)
    p.neon([(-w / 2 + 1.0 + (w - 2.0) * i / 30, 6.55 + 0.22 * math.sin(i * 1.05)) for i in range(31)], LILAC, r=0.12, y=-0.35, glow=5)
    p.neon([(9.4, 14.6), (8.3, 15.4), (6.6, 15.5), (5.3, 14.8), (4.2, 15.6), (4.5, 14.6), (4.2, 13.7), (5.3, 14.5), (6.6, 13.9), (8.3, 13.9)], CORAL, r=0.15, y=0.0, closed=True, glow=5.5)
    p.stick((6.8, 0.4, 12.6), (6.8, 0.4, 14.0), 0.10, STEEL, 5, TIN)
    return p


# --- afloat ----------------------------------------------------------------------------------------------------------------------
# z = 0 is the waterline: whatever is below it is seen through the cellophane.
def hb_buoy():
    """A buoy: two bottle tops and a sieve of straws with a lamp in it."""
    p = Piece(451)
    n = 24
    lathe(p, [(-1.0, 1.4), (-0.7, 1.95), (0.55, 2.1), (0.8, 1.9), (0.85, 0.0)], n, CORAL, PLASTIC, smooth_=False, paint=lambda i, j: shade(CORAL, 0.84) if (i % 2 and j < 3) else CORAL)
    p.tube(1.35, 0.35, "#efe9da", 18, mat=PLASTIC).move(0, 0, 0.85)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        p.stick((math.cos(a) * 1.15, math.sin(a) * 1.15, 1.1), (math.cos(a) * 0.42, math.sin(a) * 0.42, 4.1), 0.09, "#efe9da" if i % 2 else FROST, 5, PLASTIC)
    for z, r_ in ((2.2, 0.92), (3.2, 0.68)):
        p.wire([(math.cos(math.tau * i / 10) * r_, math.sin(math.tau * i / 10) * r_, z) for i in range(10)], 0.06, STEEL, TIN, True, 4)
    p.sheet([(-0.72, 1.7), (0.72, 1.7), (0.55, 3.1), (-0.55, 3.1)], NIGHT, t=0.12, mat=PLASTIC, bevel=0).move(0, -0.92, 0)
    p.digits(4, 0, 2.42, 1.15, -0.97, "#efe9da")
    p.tube(0.6, 0.22, NIGHT, 12, mat=PLASTIC).move(0, 0, 4.1)
    p.ball(0.42, CORAL, 10, 7, NEON, squash=1.15).move(0, 0, 4.7)
    p.tube(0.5, 0.35, NIGHT, 12, r2=0.1, mat=PLASTIC).move(0, 0, 5.1)
    return p


def hb_cork():
    """A champagne cork, promoted to mooring. The gull came with it."""
    p = Piece(452)
    m = p.mark()
    lathe(p, [(-1.3, 0.95), (-0.9, 1.2), (0.5, 1.12), (0.85, 1.02), (1.05, 1.42), (1.9, 1.40), (2.12, 1.1), (2.15, 0.0)], 14, CORKY, CORK)
    lathe(p, [(0.12, 1.19), (0.42, 1.19)], 14, CORAL, PLASTIC)
    p.wire([(math.cos(math.tau * i / 12) * 1.18, math.sin(math.tau * i / 12) * 1.18, 0.78) for i in range(12)], 0.07, STEEL, TIN, True, 5)
    p.wire([(0.55, -1.15, 0.78), (0.85, -1.4, 0.4), (0.65, -1.45, -0.1), (0.35, -1.4, 0.3), (0.5, -1.18, 0.75)], 0.07, STEEL, TIN, k=5)
    gull(p, -0.1, -0.1, 2.12, 1.05, left=True)
    p.group(m).turn(9, "Y")
    return p


def hb_lily():
    """Water lilies: paper plates, cake cases, and in every flower a light that somebody forgot to switch off."""
    p = Piece(456)
    r = random.Random(3)
    for i, (x, y, R, c) in enumerate(((-2.9, 0.2, 1.55, "#2f8f6d"), (0.3, -0.5, 1.85, "#37a58a"), (3.3, 0.3, 1.45, "#2b7f66"), (1.9, 1.5, 1.2, "#2f8f6d"), (-1.2, 1.6, 1.3, "#37a58a"))):
        k = 16
        rim = [(math.cos(math.tau * j / k + i) * R, math.sin(math.tau * j / k + i) * R * 0.9) for j in range(k)]
        gap = r.randrange(k)                                                                # every plate has its slice missing
        for j in range(k):
            if j == gap:
                continue
            a, b = rim[j], rim[(j + 1) % k]
            f = p.bm.faces.new([p.bm.verts.new(q) for q in ((x, y, 0.10), (x + a[0] * 0.82, y + a[1] * 0.82, 0.12), (x + b[0] * 0.82, y + b[1] * 0.82, 0.12))])
            p._paint((f,), c, PAPER)
            f = p.bm.faces.new([p.bm.verts.new(q) for q in ((x + a[0] * 0.82, y + a[1] * 0.82, 0.12), (x + a[0], y + a[1], 0.42), (x + b[0], y + b[1], 0.42), (x + b[0] * 0.82, y + b[1] * 0.82, 0.12))])
            p._paint((f,), shade(c, 1.25 if j % 2 else 1.05), PAPER)
            f = p.bm.faces.new([p.bm.verts.new(q) for q in ((x + b[0], y + b[1], 0.42), (x + a[0], y + a[1], 0.42), (x + a[0] * 0.78, y + a[1] * 0.78, -0.25), (x + b[0] * 0.78, y + b[1] * 0.78, -0.25))])
            p._paint((f,), shade(c, 0.7), PAPER)
    for x, y, s_, c, c2, g in ((0.35, -0.4, 1.0, "#f7cdbf", "#fdeee2", CORAL), (-2.8, 0.3, 0.74, "#dcd2f6", "#f4effc", LILAC), (2.0, 1.5, 0.62, "#f7cdbf", "#fdeee2", CORAL)):
        m = p.mark()
        n = 20                                                                              # a cake case is a zigzag
        for lo, hi, h, col in ((0.42, 1.18, 0.95, c), (0.30, 0.80, 1.20, c2)):
            for j in range(n):
                a, b = math.tau * j / n, math.tau * (j + 1) / n
                q = lambda t, rad, w: (math.cos(t) * rad * w, math.sin(t) * rad * w)
                wa, wb = (1.0, 0.86) if j % 2 else (0.86, 1.0)
                A, B, C, D = q(a, lo, wa), q(b, lo, wb), q(b, hi, wb), q(a, hi, wa)
                p.poly([(A[0], A[1], 0.0), (B[0], B[1], 0.0), (C[0], C[1], h), (D[0], D[1], h)], shade(col, 1.0 if j % 2 else 0.86), PAPER, both=True)
        p.ball(0.46, g, 9, 6, NEON).move(0, 0, 1.12)                                          # no halo: those do not ride the waves
        p.group(m).size(s_).move(x, y, 0.16)
    return p


def hb_reeds():
    """Reeds are drinking straws that nobody came back for."""
    p = Piece(453)
    r = random.Random(7)
    cols = ("#2aa7a4", "#3f8f6e", "#2aa7a4", CORAL, "#2f79a8", "#3f8f6e", "#8a72e0")
    for i in range(10):
        x, y = -2.2 + 4.4 * i / 9 + r.uniform(-0.2, 0.2), r.uniform(-0.7, 0.9)
        h = (4.4, 6.6, 3.4, 7.6, 5.2, 8.3, 4.0, 6.2, 3.0, 4.8)[i]
        lean = r.uniform(-0.8, 0.8) + (x * 0.24)
        a, b = Vector((x, y, -1.8)), Vector((x + lean, y, h))
        kn = ((1 if x > 0 else -1, 0, 0.25), 1.1) if i in (1, 5, 8) else None
        straw(p, a, b, 0.19 + 0.05 * (i % 3), cols[i % 7], k=6, knee=kn)
        if i in (3, 7):
            p.ball(0.30, (AQUA, LILAC)[i == 7], 8, 6, NEON).move(b.x, b.y, b.z + 0.2)
    for i in range(6):                                                               # felt leaves among them
        x = -2.4 + i * 0.95
        l = r.uniform(1.8, 3.2)
        p.sheet([(0, -1.0), (0.22, l * 0.4), (0.10 + 0.4 * (i % 2 - 0.5), l), (-0.20, l * 0.4)], ("#2f8f6d", "#236f5c")[i % 2], t=0.0, mat=KNIT).turn(r.uniform(-16, 16), "Y").move(x, -0.9, 0)
    return p


def hb_moor():
    """A juice carton with a lantern and someone's fishing rod. Back in five minutes."""
    p = Piece(454)
    O = "#e8e1cc"
    hull = [(-3.5, 1.35), (-3.2, -0.5), (2.7, -0.5), (3.7, 0.55), (3.9, 1.5)]
    p.sheet(hull, O, t=2.3, layers=3, bevel=0.10)
    p.decal([(-3.42, 0.95), (-3.27, -0.05), (3.1, -0.05), (3.75, 0.75), (3.84, 1.15)], "#2c78b0", PAPER, y=-0.03)
    p.printed("postmark", -1.9, 0.47, 0.8, -0.06, 0, "#2c78b0")
    p.sheet([(-3.7, 1.6), (-3.6, 1.28), (3.85, 1.42), (4.05, 1.75)], DRIFT, t=2.5, mat=WOOD, bevel=0.05).move(0, -0.1, 0)
    p._quad((-3.3, 0.2, 1.48), (6.6, 0, 0.1), (0, 1.9, 0), shade(NIGHT, 0.9), PLASTIC)
    m = p.mark()                                                                       # a tent of wrapping paper
    for a, b, c in (((-2.9, 0.15, 1.5), (-1.7, 0.15, 3.5), 1.0), ((-1.7, 0.15, 3.5), (-0.2, 0.15, 1.5), 0.8)):
        pass
    p.poly([(-2.9, 0.0, 1.55), (-0.3, 0.0, 1.55), (-1.6, 0.5, 3.45)], MIST, CARD)
    p.poly([(-1.95, -0.03, 1.55), (-1.25, -0.03, 1.55), (-1.6, 0.42, 3.1)], HOME, PULSE)
    p.group(m)
    p.stick((2.6, 0.6, 1.5), (2.6, 0.6, 4.3), 0.09, DRIFT, 5, WOOD)
    p.stick((2.6, 0.6, 4.2), (1.75, 0.5, 4.35), 0.06, DRIFT, 4, WOOD)
    p.ball(0.36, HOME, 9, 6, NEON, squash=1.15).move(1.72, 0.45, 3.75)
    p.tube(0.30, 0.14, NIGHT, 8, mat=PLASTIC).move(1.72, 0.45, 4.08)
    pipe(p, [(0.6, 0.9, 1.6), (1.6, 0.9, 3.4), (3.2, 0.9, 5.2), (4.6, 0.9, 5.9)], [0.10, 0.08, 0.05, 0.03], shade(DRIFT, 0.8), WOOD, 5)
    p.stick((4.6, 0.9, 5.9), (4.8, 0.9, 0.0), 0.02, CREAM, 3, PAPER)
    p.ball(0.20, CORAL, 7, 5, PLASTIC).move(4.8, 0.9, 0.12)
    lifebelt(p, 1.0, 0.55, 0.48, -0.16, rope=False)
    return p


def hb_post():
    """Three piles tied together, a gull on duty."""
    p = Piece(455)
    for x, y, h, d in ((-0.55, 0.1, 5.2, 2.5), (0.5, 0.25, 5.9, -2.0), (0.0, -0.45, 4.7, 0.0)):
        m = p.mark()
        p.tube(0.46, h + 2.2, shade(DRIFT2, 0.95 + 0.1 * (x > 0)), 9, mat=WOOD, lid=shade(DRIFT, 1.05)).move(0, 0, -2.2)
        lathe(p, [(-2.2, 0.48), (0.9, 0.475)], 9, "#2f6a52", KNIT)
        p.group(m).turn(d, "Y").move(x, y, 0)
    for i in range(4):
        z = 3.0 + i * 0.24
        p.wire([(math.cos(math.tau * j / 12) * 1.02, -0.05 + math.sin(math.tau * j / 12) * 0.92, z + 0.05 * math.sin(j)) for j in range(12)], 0.13, shade(CREAM, 0.95 - 0.08 * (i % 2)), PAPER, True, 5)
    lifebelt(p, 0.1, 1.75, 0.72, -1.15)
    p.stick((0.1, -1.1, 2.4), (0.1, -0.9, 3.1), 0.05, CREAM, 4, PAPER)
    gull(p, 0.5, 0.25, 5.88, 1.15)
    p.tube(0.10, 1.6, NIGHT, 6, mat=PLASTIC).move(-0.62, 0.0, 5.1)
    p.ball(0.30, AQUA, 9, 6, NEON).move(-0.62, 0.0, 6.85)
    return p


def hb_channel():
    """Rules of the water."""
    p = Piece(456)
    p.tube(0.24, 9.0, FROST, 9, mat=PLASTIC).move(0, 0.3, -2.0)
    for i in range(4):
        p.tube(0.255, 0.7, CORAL, 9, mat=PLASTIC, open_=True).move(0, 0.3, 0.2 + i * 1.4)
    lathe(p, [(-0.7, 0.7), (-0.4, 1.0), (0.35, 1.0), (0.6, 0.7), (0.62, 0.0)], 12, CORKY, CORK).move(0, 0.3, 0)
    m = p.mark()
    p.sheet(rrect(3.5, 3.5, 0.3, 0, -1.75), NIGHT, t=0.2, mat=PLASTIC, bevel=0.05)
    p.printed("warning", 0, 0, 3.2, -0.04, 0, NIGHT)
    p.group(m).turn(-4, "Y").move(0, -0.05, 5.2)
    p.sheet(shift(arrow(2.9, 1.0, 0, 0), 0.1, 2.75, 1, 4), "#e9e3cf", t=0.16, mat=WOOD, bevel=0.04).move(0, -0.08, 0)
    p.ball(0.30, SNOW, 9, 6, NEON).move(0, 0.3, 7.35)
    p.tube(0.36, 0.14, NIGHT, 9, mat=PLASTIC).move(0, 0.3, 6.95)
    return p


# --- under way ------------------------------------------------------------------------------------------------------------------
def hb_freighter():
    """S.S. Carton, eleven metres of milk."""
    p = Piece(461)
    C = "#e6e4d6"
    hull = [(-5.6, 2.35), (-5.2, -0.9), (3.9, -0.9), (5.3, 0.9), (6.2, 2.9)]
    p.sheet(hull, C, t=2.9, layers=4, bevel=0.14)
    p.decal([(-5.33, 0.35), (-5.2, -0.86), (3.88, -0.86), (4.86, 0.40)], "#c04a38", CARD, y=-0.03)
    p.decal([(-5.36, 0.35), (4.86, 0.40), (5.06, 0.68), (-5.40, 0.62)], "#2c78b0", PAPER, y=-0.05)
    p.sheet([(-5.8, 2.65), (-5.7, 2.2), (6.1, 2.75), (6.4, 3.25)], "#2c78b0", t=3.1, mat=WOOD, bevel=0.07).move(0, -0.1, 0)
    p.printed("ship_name", 0.6, 1.50, 1.05, -0.06, 0, C)
    p.printed("anchor", 5.05, 2.05, 0.85, -0.06, 0, C)
    # the wheelhouse is the carton's own gable
    p.box(3.0, 2.2, 2.3, C, side=shade(C, 0.85)).move(-3.4, 1.4, 2.35)
    p.panel(2.4, 1.0, WINDOW, HOME, -3.4, 0.27, 3.25, ((11, 0), (13, 0), (13, 1), (11, 1)))
    p.poly([(-4.95, 0.22, 4.65), (-1.85, 0.22, 4.65), (-2.0, 1.4, 5.95), (-4.8, 1.4, 5.95)], "#2c78b0", CARD)
    p.sheet(rect(2.8, 0.7, -3.4, 5.9), C, t=0.2, bevel=0.05).move(0, 1.35, 0)
    straw(p, (-1.3, 1.5, 2.5), (-1.3, 1.5, 6.2), 0.36, CORAL, k=8, knee=((-1, 0, 0.6), 0.5))
    # cargo: matchboxes
    for x, z, w_, c, lab in ((0.9, 2.55, 2.5, "#2f9f98", None), (3.4, 2.75, 2.2, "#c9543f", "matchbox"), (1.4, 3.95, 2.3, "#e6b85a", None), (3.55, 4.05, 1.9, "#7a5ac4", None)):
        p.box(w_ - 0.05, 2.0, 1.3, c, side=shade(c, 0.8)).move(x, 1.45, z)
        p.sheet(rect(w_ - 0.05, 1.3, x, z), c, t=0.12, bevel=0.05, side_mat=PAPER).move(0, 0.35, 0)
        p.decal(rect(w_ - 0.35, 0.28, x, z + 0.12), "#4a2f2b", CORK, y=0.33)
        if lab:
            p.printed(lab, x, z + 0.80, 0.78, 0.31, 0, c)
    p.stick((5.2, 1.4, 2.9), (5.2, 1.4, 5.6), 0.08, STEEL, 5, TIN)
    p.bulb(5.2, 5.75, 0.20, SNOW, 1.4, 7)
    p.bulb(-3.4, 6.85, 0.17, CORAL, 1.4, 7)
    p.neon([(-5.3, 2.05), (5.4, 2.42)], AQUA, r=0.07, y=-0.16, glow=6)
    rope(p, (5.2, 1.4, 5.5), (-3.2, 1.4, 6.6), 0.7, 0.03)
    return p


def hb_sardine():
    """A sardine tin that went to sea after all. Its lid makes a decent sail."""
    p = Piece(462)
    p.sheet([(-3.0, 1.1), (-2.7, -0.4), (2.5, -0.4), (3.1, 1.1)], "#2f66c4", t=2.4, mat=TIN, bevel=0.10)
    p.printed("sardines", -0.1, 0.38, 1.12, -0.04, 0, "#2f66c4")
    pipe(p, [(-3.1, -0.02, 1.12), (3.2, -0.02, 1.12)], 0.12, "#c8d6da", TIN, 6)
    p._quad((-2.9, 0.2, 1.05), (5.9, 0, 0), (0, 2.0, 0), shade(NIGHT, 0.9), PLASTIC)
    p.stick((0.1, 0.9, 0.9), (0.1, 0.9, 7.2), 0.12, DRIFT, 6, WOOD)
    # the lid: curls at the top
    q = [(-1.9, 1.9), (-2.2, 3.4), (-2.05, 5.2), (-1.7, 6.3)]
    rows = [(1.8, 0.15), (3.0, -0.22), (4.4, -0.38), (5.7, -0.15), (6.4, 0.22)]
    for (z0, y0), (z1, y1) in zip(rows, rows[1:]):
        p._quad((-2.2, y0 + 0.4, z0), (4.6, 0, 0), (0, y1 - y0, z1 - z0), "#b9c9cf", TIN)
    pipe(p, [(-2.3, 0.72, 6.55), (2.5, 0.72, 6.55)], 0.26, "#d3e0e3", TIN, 8)
    p.printed("fishbone", 0.1, 4.0, 1.3, -0.08, 0, "#b9c9cf")
    p.box(1.0, 0.8, 0.9, MIST, mat=CARD).move(-2.0, 0.9, 1.0)
    p.bulb(-2.0, 2.15, 0.20, HOME, 0.6, 7)
    p.bulb(0.1, 7.35, 0.16, CORAL, 0.9, 7)
    p.sheet([(0.2, 7.1), (1.4, 6.85), (0.2, 6.6)][::-1], CORAL, t=0, mat=PAPER).move(0, 0.85, 0)
    return p


def hb_tug():
    """Half a cork with a thimble for a funnel. Strongest boat in the harbour, ask it."""
    p = Piece(463)
    o = [(-2.9, 1.1), (-2.6, -0.7), (2.3, -0.7), (3.0, 0.5), (3.1, 1.5), (1.6, 1.2)]
    p.sheet(smooth(o, 1), CORKY, t=2.6, mat=CORK, bevel=0.28, side_mat=CORK)
    p.decal([(-2.7, 0.15), (-2.55, -0.45), (2.3, -0.45), (2.62, 0.15)], RUST, PLASTIC, y=-0.03)
    p.box(2.3, 1.9, 1.6, "#eae4d2", side="#c9c3b0", mat=PLASTIC).move(-0.4, 1.3, 1.0)
    p.box(2.7, 2.2, 0.22, CORAL, mat=PLASTIC, bottom=True).move(-0.4, 1.3, 2.6)
    p.panel(1.8, 0.8, WINDOW, HOME, -0.4, 0.32, 1.55, ((8, 0), (10, 0), (10, 1), (8, 1)))
    lathe(p, [(0, 0.52), (1.3, 0.42), (1.35, 0.50), (1.5, 0.50), (1.5, 0.36)], 12, "#c8d6da", TIN, paint=lambda i, j: "#c8d6da" if j else ("#c8d6da", "#b4c4ca")[i % 2]).move(-1.7, 1.3, 1.1)
    tyre(p, -1.3, 0.25, 0.46, -0.16)
    tyre(p, 0.5, 0.25, 0.46, -0.16)
    tyre(p, 2.85, 0.55, 0.42, 0.9)
    p.stick((0.9, 1.3, 2.7), (0.9, 1.3, 4.0), 0.06, STEEL, 5, TIN)
    p.bulb(0.9, 4.15, 0.18, SNOW, 1.3, 7)
    p.bulb(-0.4, 3.0, 0.14, AQUA, 0.5, 7)
    return p


def hb_gull():
    """Folded on Tuesday, has not landed since."""
    p = Piece(464)
    W, G, D = "#f3f1ea", "#bccad0", "#56697a"
    p.poly([(-1.0, 0.0, 0.10), (0.0, -0.22, -0.16), (0.9, -0.05, 0.06), (0.2, 0.0, 0.30)], W, both=True)
    p.poly([(-1.0, 0.0, 0.10), (-1.62, -0.24, 0.16), (-1.55, 0.20, 0.10)], G, both=True)
    p.poly([(0.9, -0.05, 0.06), (1.26, -0.02, 0.20), (0.62, 0.0, 0.30)], W, both=True)
    p.poly([(1.24, -0.03, 0.22), (1.24, -0.03, 0.10), (1.66, -0.02, 0.08)], "#ff9a4a", both=True)
    for s in (-1, 1):
        a, b, c, d = Vector((0.55, -0.12 * s, 0.10)), Vector((-0.55, -0.12 * s, 0.10)), Vector((-0.55, -1.25 * s, 0.86)), Vector((0.32, -1.30 * s, 0.90))
        e = Vector((-1.05, -2.6 * s, 0.42))
        p.poly([a, b, c, d], G if s > 0 else shade(G, 0.86), both=True)
        p.poly([d, c, e], shade(G, 0.92) if s > 0 else shade(G, 0.78), both=True)
        p.poly([c.lerp(e, 0.66), e, d.lerp(e, 0.66)], D, both=True).move(0, -0.012 * s, 0.012)
    p.decal(circle(0.055, 6, 1.06, 0.21), INK, PLASTIC, y=-0.09)
    return p


NEON_POWER = 20.0
TWO_SIDED = ("hb_gull",)
PROPS = [
    ("hb_deck_a", hb_deck_a, 0.75), ("hb_deck_b", hb_deck_b, 0.75), ("hb_deck_c", hb_deck_c, 0.75),
    ("hb_q_hoist", hb_q_hoist, 1.0), ("hb_q_fisher", hb_q_fisher, 1.3), ("hb_q_soup", hb_q_soup, 1.2), ("hb_q_stack", hb_q_stack, 1.1), ("hb_q_lamp", hb_q_lamp, 1.0), ("hb_q_post", hb_q_post, 1.3),
    ("hb_shop", hb_shop, 1.0), ("hb_boathouse", hb_boathouse, 0.9), ("hb_ticket", hb_ticket, 1.0), ("hb_suds", hb_suds, 1.0),
    ("hb_tin", hb_tin, 1.0), ("hb_match", hb_match, 0.9), ("hb_bottle", hb_bottle, 0.9), ("hb_sponge", hb_sponge, 0.9), ("hb_tank", hb_tank, 1.0),
    ("hb_net", hb_net, 0.9), ("hb_hull", hb_hull, 0.9), ("hb_ports", hb_ports, 1.0), ("hb_straws", hb_straws, 0.8), ("hb_wrap", hb_wrap, 0.8),
    ("hb_waves", hb_waves, 0.9), ("hb_coat", hb_coat, 0.9),
    ("hb_crown_brolly", hb_crown_brolly, 0.9), ("hb_crown_bottle", hb_crown_bottle, 0.9), ("hb_crown_milk", hb_crown_milk, 0.9), ("hb_crown_mast", hb_crown_mast, 0.9),
    ("hb_crown_duck", hb_crown_duck, 0.9), ("hb_crown_glove", hb_crown_glove, 0.9), ("hb_crown_boat", hb_crown_boat, 0.9), ("hb_sign", hb_sign, 0.8),
    ("hb_buoy", hb_buoy, 1.3), ("hb_cork", hb_cork, 1.3), ("hb_reeds", hb_reeds, 1.2), ("hb_lily", hb_lily, 1.2), ("hb_moor", hb_moor, 1.3), ("hb_post", hb_post, 1.3), ("hb_channel", hb_channel, 1.2),
    ("hb_freighter", hb_freighter, 1.2), ("hb_sardine", hb_sardine, 1.2), ("hb_tug", hb_tug, 1.3), ("hb_gull", hb_gull, 1.3),
]
AIRBORNE = ("hb_gull", "hb_deck_a", "hb_deck_b", "hb_deck_c", "hb_buoy", "hb_cork", "hb_reeds", "hb_lily", "hb_moor", "hb_post", "hb_channel", "hb_freighter", "hb_sardine", "hb_tug")
