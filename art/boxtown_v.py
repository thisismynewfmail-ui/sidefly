"""World 1, vehicles: what drives through Boxtown at dusk. The post, a roll of tape with a licence, a dozen eggs on an outing,
a soapbox, somebody's whole flat on one lorry, a crane with a passenger, the barcode patrol, and the drone that watches them all."""
from wheels import *

LETTER = "#f3e7cd"                      # writing paper
RED = "#d3342c"
AIR = "#2c5fd0"                         # airmail blue
MARINE = "#2b3a86"
COBALT = "#2c56e2"
MINT = "#8edcbc"
MINT2 = "#4aa88c"
YOLK = "#ffb524"
ORANGE = "#f77a22"
VIOL = "#7450e0"
MUST = "#f2b430"
NIGHT = "#2b2f66"
BROWNT = "#c98a3c"                      # parcel tape
ROSE = "#f26a8d"


# --- small things everybody needs ------------------------------------------------------------------------------------------------
def arch(cx, cz, r, zb, n=12):
    """The cut-out for a wheel, walked from its left foot over the top to its right one."""
    a = math.degrees(math.asin(max(-1.0, min(1.0, (zb - cz) / r))))
    return arc(r, 180 - a, a, n, cx, cz)


def tidy(pts, eps=0.02):
    out = []
    for q in pts:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > eps:
            out.append(q)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def bent(pts, d, n=4):
    """Round the corners of a line, in XZ or in space."""
    out = [tuple(pts[0])]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        u, v = a - b, c - b
        k = min(d, u.length * 0.48, v.length * 0.48)
        s, e = b + u.normalized() * k, b + v.normalized() * k
        for i in range(n + 1):
            t = i / n
            out.append(tuple(s * (1 - t) * (1 - t) + b * 2 * t * (1 - t) + e * t * t))
    return out + [tuple(pts[-1])]


def airmail(p, a, b, w=0.26, y=-0.03, side=1, step=0.36, cols=(RED, AIR)):
    """The border of an airmail envelope along a line in XZ: red, paper, blue, paper."""
    m = p.mark()
    a, b = Vector(a), Vector(b)
    d = b - a
    l = d.length
    d.normalize()
    n = Vector((-d.y, d.x)) * side * w
    sk = w * 0.7
    k = max(1, round((l - sk) / (2 * step) + 0.5))
    s = (l - sk) / (2 * k - 1)
    for i in range(k):
        q = a + d * (2 * i * s)
        p.poly([(v.x, y, v.y) for v in (q, q + d * s, q + d * (s + sk) + n, q + d * sk + n)], cols[i % len(cols)], PAPER)
    return p.group(m)


def hazard(p, x0, x1, z, h, y=-0.03, step=0.42, dark=INK, light=None, s=1):
    """Warning stripes on a bar."""
    m = p.mark()
    if light:
        p.decal(rect(x1 - x0, h, (x0 + x1) / 2, z), light, PAPER, y=y)
    k = max(1, round((x1 - x0) / (2 * step)))
    w = (x1 - x0) / (2 * k)
    for i in range(k):
        a = x0 + (2 * i + 0.5) * w - s * h * 0.25
        q = [(a, z), (a + w, z), (a + w + s * h * 0.5, z + h), (a + s * h * 0.5, z + h)]
        q = [(max(x0, min(x1, u)), v) for u, v in q]
        p.poly([(u, y - 0.012, v) for u, v in q], dark, PAPER)
    return p.group(m)


def look(p, x, z, r, y, iris="#2f7bff", s=1, second=0.84, gap=1.0, n=14):
    """Two eyes; the one in front is a little bigger."""
    p.eye(x + s * gap * r, z, r, y, iris, n=n)
    p.eye(x - s * gap * r * 0.96, z + r * 0.08, r * second, y + 0.02, iris, n=n)
    return p


def parcel(p, x, z, w, h, d, color, y=0.0, tape=None, mat=CARD, tilt=0.0, seam=0.5):
    """A small parcel, standing on z, its front at y."""
    m = p.mark()
    p.box(w - 0.05, d, h - 0.03, shade(color, 0.9), side=shade(color, 0.78), top=shade(color, 1.12), mat=mat).move(0, d / 2 + 0.07, 0)
    p.sheet(rect(w, h), color, t=0.12, mat=mat, bevel=0.05, side_mat=PAPER)
    if tape:
        p.decal(rect(w * 0.15, h * seam, 0, h * (1 - seam)), tape, TAPE, y=-0.015)
        p.poly([(-w * 0.075, 0, h + 0.004), (w * 0.075, 0, h + 0.004), (w * 0.075, d, h + 0.004), (-w * 0.075, d, h + 0.004)], tape, TAPE)
        for f in {f for v in p.last for f in v.link_faces}:                                      # over the top, it looks up
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
    p.group(m)
    if tilt:
        p.turn(tilt, "Y")
    return p.move(x, y, z)


def strap(p, x, z0, z1, w=0.18, color=ORANGE, y=-0.05):
    """One length of webbing down the front of something."""
    p.sheet(rect(w, z1 - z0, x, z0), color, t=0.05, mat=KNIT, bevel=0)
    return p.move(0, y, 0)


def string(p, x, z, w, h, y=-0.03, color=CREAM, bow=True, r=0.03, mid=None):
    """A parcel's string: once down at x, once across the parcel, whose middle is mid, a bow where they meet."""
    m = p.mark()
    c = x if mid is None else mid
    p.wire([(x, y, z + h), (x, y, z)], r, color, KNIT, k=4)
    p.wire([(c - w / 2, y, z + h * 0.55), (c + w / 2, y, z + h * 0.55)], r, color, KNIT, k=4)
    if bow:
        for s in (-1, 1):
            p.wire([(x + q[0] * s, y - 0.03, z + h * 0.55 + q[1]) for q in ((0, 0), (0.13, 0.13), (0.27, 0.09), (0.22, -0.05), (0, 0))], r, color, KNIT, k=4)
            p.wire([(x, y - 0.03, z + h * 0.55), (x + s * 0.13, y - 0.05, z + h * 0.55 - 0.24)], r, color, KNIT, k=4)
    return p.group(m)


def bulgy(p, x, y, z, r0, r1, h, color, mat=CORK, n=14, lip=0.0):
    """A cup of moulded pulp, seen from outside."""
    prof = [(0, 0), (r0 * 0.80, 0.0, shade(color, 0.7), mat), (r0, h * 0.10, shade(color, 0.85), mat), (r0 + (r1 - r0) * 0.55, h * 0.50, color, mat), (r1, h, color, mat)]
    return spun(p, prof, n, x, y, z, sharp=60)


def egg(p, r, h, color, mat=PAPER, n=16, lo=0.0, hi=1.0, dots=None):
    """The best packaging there is. lo..hi keeps a slice of it."""
    pts = []
    k = 9
    for i in range(k + 1):
        u = lo + (hi - lo) * i / k
        a = math.pi * u
        w = math.sin(a) * (1.0 + 0.14 * math.cos(a))                      # the blunt end is down
        pts.append((r * w, h * (0.5 - 0.5 * math.cos(a) * (1.0 - 0.06 * math.sin(a)))))
    prof = [pts[0]] + [(q[0], q[1], color, mat) for q in pts[1:]]
    spun(p, prof, n, sharp=60)
    if dots:
        for i in range(9):
            a, u = -math.pi / 2 + p.rng.uniform(-1.1, 1.1), p.rng.uniform(0.25, 0.8)
            w = math.sin(math.pi * u) * (1.0 + 0.14 * math.cos(math.pi * u)) * r
            zz = h * (0.5 - 0.5 * math.cos(math.pi * u))
            q = p.rng.uniform(0.03, 0.06)
            p.sheet(circle(q, 6), dots, t=0, mat=PAPER).turn(math.degrees(a) + 90, "Z").move(math.cos(a) * (w + 0.012), math.sin(a) * (w + 0.012), zz)
    return p


def crimp(r, n=17, dip=0.90):
    return [(math.cos(math.tau * i / (2 * n)) * r * (1.0 if i % 2 else dip), math.sin(math.tau * i / (2 * n)) * r * (1.0 if i % 2 else dip)) for i in range(2 * n)]


def mirror(p, x, z, s=1, y=0.0, color=CHROME):
    """A wing mirror on its stalk, looking back."""
    m = p.mark()
    p.stick((x, y, z - 0.10), (x + s * 0.22, y - 0.30, z + 0.10), 0.03, CHROME, 5, TIN)
    lying(p, [(0, -0.10), (0.12, -0.08, shade(color, 0.7), PLASTIC), (0.17, 0.0, color, PLASTIC), (0.14, 0.02, CHROME, TIN), (0, 0.02, "#bfe6ff", FOIL)], 10, -s, x + s * 0.24, y - 0.32, z + 0.14)
    return p.group(m)


def pulp(p, k=2.6):
    """Moulded pulp: the same crumbs, much finer. For what was added last."""
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = l[p.uv].uv * k
    return p


def word(p, body, color, x, z, y, wide=None, high=None, font="Bungee-Regular", t=0.0, deg=0.0, res=1, glow=None):
    """Lettering, its middle at x and z, so many metres wide or high. glow: letters of light, with so much of it around them."""
    m = p.mark()
    if glow is None:
        p.text(body, 1.0, color, t, font, 0, 0, 0, res=res)
    else:
        p.neon_text(body, 1.0, color, 0, 0, 0, r=glow, glow=1.0, font=font, res=res)
    p.group(m)
    xs, zs = [v.co.x for v in p.last], [v.co.z for v in p.last]
    k = wide / (max(xs) - min(xs)) if wide else high / (max(zs) - min(zs))
    p.move(-(max(xs) + min(xs)) / 2, 0, -(max(zs) + min(zs)) / 2).size(k, 1, k)
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def pulse(p):
    """What was added last glows in its own colour and beats with the music, instead of burning out to white."""
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            c = l[p.col]
            l[p.col] = (c[0], c[1], c[2], PULSE / 32.0)
            l[p.aux].uv = (0.137, 0.5)
    return p


def helm(p, x, z, s=1, y=0.55, glove="#fffaf0", r=0.36):
    """A steering wheel on its column, and two hands on it."""
    m = p.mark()
    p.stick((x + s * 0.55, y, z - 0.55), (x, y, z), 0.05, CHROME, 6, TIN)
    n = 16
    p.wire([(x + s * 0.10 * math.cos(math.tau * i / n), y + math.sin(math.tau * i / n) * r, z + r * math.cos(math.tau * i / n)) for i in range(n)], 0.055, "#3a3450", PLASTIC, closed=True, k=6)
    for q in (-1, 1):
        p.ball(0.15, glove, 10, 6, PLASTIC).move(x - s * 0.02, y + q * r * 0.85, z + 0.14)
        p.ball(0.07, glove, 7, 4, PLASTIC).move(x - s * 0.13, y + q * r * 0.85 - 0.04, z + 0.20)
    return p.group(m)


def flash(p, color, core=0.30, wide=2.6, power=1.0, y=-0.3):
    """A loose part that is only light: it is laid over a lamp and fades with it, so nothing black is left when it is off."""
    p.box(0.02, 0.02, 0.02, shade(color, 0.5), mat=PLASTIC).move(0, 0.05, -0.01)
    p.halo(0, 0, wide, color, y, 18, 0.9 * power, 0.137)
    p.halo(0, 0, core * 2.4, color, y - 0.02, 14, 2.2 * power, 0.137)
    p.halo(0, 0, core * 1.1, mix(color, "#ffffff", 0.45), y - 0.04, 12, 2.6 * power, 0.137)
    return p


def dome(p, x, y, z, r, color, foot=INK):
    """A coloured glass cap on a dark foot."""
    m = p.mark()
    p.tube(r * 1.22, r * 0.45, foot, 12, mat=PLASTIC)
    spun(p, [(r, r * 0.4), (r, r * 1.35, color, PLASTIC), (r * 0.72, r * 1.95, shade(color, 1.2), PLASTIC), (0, r * 2.15, shade(color, 1.35), PLASTIC)], 12, sharp=50)
    p.group(m)
    return p.move(x, y, z)


def grow(p, k):
    """The whole piece, bigger, about its joint."""
    for v in list(p.bm.verts) + list(p.gm.verts):
        v.co *= k
    return p


# --- what lies under everybody -----------------------------------------------------------------------------------------------------
def bf_shade():
    """The shadow an axle takes along. It lies on the road, not on the springs: how="rod" with rr=0, joint in the hub.

    Dark ink, as thin as the light allows: the print takes its cover from between two pixels of a black label, where it fades."""
    p = Piece(400)
    u0, v0, u1, v1, asp = DECALS["chip"]
    n = 22
    # from the middle outwards: how far, how dark
    rings = [(0.0, 0.965), (0.40, 0.95), (0.62, 0.84), (0.82, 0.52), (1.0, 0.02)]
    a, b = 1.52, 1.86
    y0 = v0 * 2048.0                                                       # the lower rim of the label, in pixels from below
    rows = []
    for q, d in rings:
        rows.append(([p.bm.verts.new((math.cos(math.tau * i / n) * a * q, math.sin(math.tau * i / n) * b * q, 0)) for i in range(n)] if q else [p.bm.verts.new((0, 0, 0))], d))
    before = set(), set()
    for (ra, da), (rb, db) in zip(rows, rows[1:]):
        for i in range(n):
            k = (i + 1) % n
            vs, ds = ((ra[0], rb[i], rb[k]), (da, db, db)) if len(ra) == 1 else ((ra[i], rb[i], rb[k], ra[k]), (da, db, db, da))
            f = p.bm.faces.new(vs)
            p._paint((f,), "#17131f", PRINT)
            for l, d in zip(f.loops, ds):
                l[p.uv].uv = ((u0 + u1) / 2 + 0.002 * l.vert.co.x, (y0 - 0.5 + d) / 2048.0)
    p._end(before)
    p.box(0.02, 0.02, 0.01, "#17131f", mat=PLASTIC).move(0, 0, -0.08)
    return p


# --- wheels ------------------------------------------------------------------------------------------------------------------------
def bf_w_tape():
    """A tyre on a roll of parcel tape. r = 0.92, 0.64 wide."""
    p = Piece(401)
    r, w = 0.92, 0.64
    k = tyre(p, r, w, 0.65, wall="#37324a", n=28, blocks=18)
    turned(p, [(k, -0.14), (k * 0.98, -0.28, "#f0a93e", PLASTIC), (k * 0.88, -0.24, "#c67c26", PLASTIC), (k * 0.84, -0.27, "#eda53a", PLASTIC), (k * 0.70, -0.24, "#c67c26", PLASTIC),
               (k * 0.64, -0.29, "#f3b450", PLASTIC), (k * 0.58, -0.30, KRAFT2, CARD), (k * 0.44, -0.30, CORE, CARD), (k * 0.42, -0.10, KRAFT3, CARD), (0, -0.10, "#1b1626", PLASTIC)], 24)
    for i in range(3):
        p.sheet(shift(rect(0.15, k * 0.88, 0, -k * 0.44), 0, 0, 1, 60 * i), LETTER, t=0.08, mat=WOOD, bevel=0.03).move(0, -0.25 + 0.012 * i, 0)
    turned(p, [(0.15, -0.20), (0.15, -0.34, RED, PLASTIC), (0.09, -0.40, shade(RED, 1.2), PLASTIC), (0, -0.41, shade(RED, 1.3), PLASTIC)], 12)
    p.tape((k * 0.62, 0.20), (k * 0.96, 0.02), 0.13, LETTER, -0.285)
    return p


def bf_w_cap():
    """A whitewall tyre with a bottle cap on. r = 0.74, 0.5 wide."""
    p = Piece(402)
    r, w = 0.74, 0.50
    k = tyre(p, r, w, 0.50, wall="#e6dcc6", n=26, blocks=16)
    turned(p, [(k, -0.05), (k * 0.99, -0.16, "#2a2636", PLASTIC), (0, -0.14, "#2a2636", PLASTIC)], 20)
    p.sheet(crimp(k * 0.97), RED, t=0.16, mat=TIN, bevel=0.055).move(0, -0.28, 0)
    turned(p, [(k * 0.76, -0.27), (k * 0.70, -0.33, shade(RED, 1.15), TIN), (k * 0.62, -0.31, shade(RED, 0.85), TIN), (0, -0.31, RED, TIN)], 20)
    p.decal(star(k * 0.54, k * 0.23), LETTER, PAPER, y=-0.325)
    return p


def bf_w_pan():
    """A frying pan with breakfast in it. r = 0.84, 0.5 wide."""
    p = Piece(403)
    r, w = 0.84, 0.50
    k = tyre(p, r, w, 0.66, wall="#37324a", n=28, blocks=18)
    turned(p, [(k, -0.08), (k * 0.99, -0.27, "#8b86a4", TIN), (k * 0.90, -0.28, "#a9a4c0", TIN), (k * 0.80, -0.14, "#3d3950", TIN), (0, -0.13, "#4a4562", TIN)], 26)
    o = smooth([(0.42, 0.06), (0.30, 0.30), (0.06, 0.36), (-0.14, 0.44), (-0.36, 0.22), (-0.30, -0.02), (-0.44, -0.20), (-0.22, -0.40), (0.04, -0.32), (0.24, -0.42), (0.36, -0.20)], 2)
    p.sheet(o, "#fff6e4", t=0.06, mat=PLASTIC, bevel=0.03).move(0, -0.20, 0)
    p.ball(0.19, YOLK, 14, 4, PLASTIC, z1=0.5, squash=0.8).turn(90, "X").move(-0.02, -0.19, 0.02)
    return p


def bf_w_button():
    """A coat button in a thin tyre. r = 0.7, 0.34 wide."""
    p = Piece(404)
    r, w = 0.70, 0.34
    k = tyre(p, r, w, 0.56, tread="plain", wall="#37324a", n=28)
    c = "#38b6c9"
    turned(p, [(k, -0.03), (k * 0.98, -0.18, shade(c, 0.8), PLASTIC), (k * 0.86, -0.23, c, PLASTIC), (k * 0.74, -0.18, shade(c, 1.15), PLASTIC), (k * 0.68, -0.14, shade(c, 0.75), PLASTIC), (0, -0.14, c, PLASTIC)], 26)
    h = [(0.13 * a, 0.13 * b) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for x, z in h:
        p.sheet(circle(0.065, 9, x, z), "#17131f", t=0, mat=PLASTIC).move(0, -0.152, 0)
    for a, b in ((0, 2), (1, 3)):
        p.wire([(h[a][0], -0.13, h[a][1]), (0, -0.215, 0), (h[b][0], -0.13, h[b][1])], 0.035, LETTER, KNIT, k=5)
    return p


def bf_w_board():
    """Heavy: discs of board, bolted. r = 0.88, 0.72 wide."""
    p = Piece(405)
    r, w = 0.88, 0.72
    k = tyre(p, r, w, 0.60, wall="#37324a", n=28, blocks=16)
    p.sheet(circle(k, 24), MUST, t=0.3, mat=CARD, bevel=0.05).move(0, -0.24, 0)
    p.sheet(circle(k * 0.66, 20), KRAFT, t=0.13, mat=CARD, bevel=0.04, side_mat=PAPER).move(0, -0.36, 0)
    for i in range(5):
        a = math.tau * i / 5
        p.sheet(circle(0.075, 9, math.cos(a) * k * 0.82, math.sin(a) * k * 0.82), "#17131f", t=0, mat=PLASTIC).move(0, -0.255, 0)
    p.sheet(circle(0.17, 6, a0=0.3), COPPER, t=0.12, mat=TIN, bevel=0.03).move(0, -0.47, 0)
    p.decal(shift(rect(0.11, k * 0.34, 0, k * 0.24), 0, 0, 1, 25), RED, PAPER, y=-0.375)
    return p


# --- people --------------------------------------------------------------------------------------------------------------------------
def bf_postie():
    """The postman: a small parcel with a moustache and a cap he is proud of."""
    p = Piece(411)
    p.box(1.16, 0.7, 0.52, MARINE, mat=KNIT).move(-0.04, 0.12, -0.50)
    p.sheet([(-0.10, 0.02), (0.05, -0.44), (0.20, 0.02)][::1], LETTER, t=0.04, mat=PAPER, bevel=0).move(0, -0.28, 0)
    p.sheet([(0.0, 0.0), (0.10, 0.0), (0.12, -0.30), (0.05, -0.38), (-0.02, -0.30)][::-1], RED, t=0.05, mat=KNIT, bevel=0).move(0, -0.33, 0)
    parcel(p, 0, 0, 1.0, 0.92, 0.72, "#dca763", -0.34)
    look(p, 0.09, 0.62, 0.215, -0.36, "#2f7bff")
    for s in (-1, 1):
        o = smooth([(0.0, 0.33), (s * 0.16, 0.38), (s * 0.36, 0.30), (s * 0.50, 0.38), (s * 0.44, 0.20), (s * 0.24, 0.14), (s * 0.02, 0.20)][::s], 1)
        p.sheet(o, "#5a3320", t=0.10, mat=KNIT, bevel=0.035).move(0.08, -0.45, 0)
    m = p.mark()
    p.tube(0.55, 0.20, MARINE, 16, r2=0.58, mat=KNIT, open_=True)
    p.tube(0.565, 0.08, RED, 16, mat=KNIT, open_=True)
    p.tube(0.70, 0.12, MARINE, 16, r2=0.62, mat=KNIT, lid=shade(MARINE, 1.25)).move(0.04, 0, 0.20)
    p.sheet(circle(0.40, 14, 0, 0, sq=0.55), INK, t=0.06, mat=PLASTIC, bevel=0.02).turn(70, "X").move(0.30, -0.46, 0.03)
    p.sheet(star(0.12, 0.06), "#ffd052", t=0.04, mat=TIN, bevel=0.01).move(0.14, -0.62, 0.15)
    p.group(m).size(1, 0.72, 1).turn(-5, "Y").move(0, 0, 0.90)
    return p


def bf_quiff():
    """At the wheel of the tape: an eraser with a quiff of insulating tape."""
    p = Piece(412)
    p.box(1.0, 0.66, 0.42, "#2a2747", mat=DENIM).move(0, 0.1, -0.40)
    p.sheet([(-0.12, 0.02), (0.10, -0.40), (0.30, 0.02)], LETTER, t=0.04, mat=PAPER, bevel=0).move(0, -0.26, 0)
    p.sheet(rrect(0.88, 1.12, 0.24), "#ff86ac", t=0.66, mat=PLASTIC, bevel=0.10).move(0, -0.33, 0)
    p.sheet(rect(0.92, 0.36, 0, 0.0), AIR, t=0.70, mat=PAPER, bevel=0.03).move(0, -0.36, 0)
    for z in (0.09, 0.24):
        p.decal(rect(0.90, 0.05, 0, z), LETTER, PAPER, y=-0.375)
    look(p, 0.10, 0.68, 0.205, -0.34, "#19a37a")
    p.wire([(q[0], -0.36, q[1]) for q in ((-0.02, 0.43), (0.12, 0.39), (0.26, 0.41), (0.34, 0.48))], 0.028, "#7a1f3c", PLASTIC, k=4)
    q = [(-0.46, 1.02), (-0.36, 1.24), (-0.10, 1.38), (0.22, 1.42), (0.48, 1.34), (0.58, 1.18), (0.50, 1.06), (0.38, 1.10), (0.38, 1.20)]
    p.wire([(a, -0.02, b) for a, b in q], 0.26, "#28243c", PLASTIC, k=8, r2=0.10)
    return p


def bf_hen():
    """Drives the bus. They are all hers."""
    p = Piece(413)
    c = "#fff8ea"
    p.ball(0.78, c, 18, 9, PAPER, squash=0.92).move(-0.10, 0.10, 0.08)
    for k in range(3):                                                                                          # feathers on her chest
        for i in range(3):
            x = -0.10 + (i - 1) * 0.36 + (0.18 if k % 2 else 0)
            p.sheet(smooth([(-0.17, 0.26), (0.17, 0.26), (0.16, 0.04), (0, -0.12), (-0.16, 0.04)][::-1], 1), shade(c, (0.90, 0.96, 0.92)[(i + k) % 3]), t=0.04, mat=PAPER, bevel=0.015).move(x, -0.66 - 0.03 * k + abs(i - 1) * 0.06, 0.02 + 0.20 * k)
    p.ball(0.53, c, 18, 10, PAPER, squash=1.12).move(0.12, -0.05, 0.98)
    for i, (x, z, r) in enumerate(((-0.24, 1.50, 0.16), (0.03, 1.64, 0.21), (0.32, 1.56, 0.17))):              # comb
        p.sheet(circle(r, 12, x, z, sq=1.35), RED, t=0.18, mat=PLASTIC, bevel=0.06).move(0, -0.10, 0)
    lying(p, [(0, -0.05), (0.20, 0.0, shade(YOLK, 0.8), PLASTIC), (0.16, 0.15, YOLK, PLASTIC), (0.0, 0.46, shade(YOLK, 1.2), PLASTIC)], 10, 1, 0.56, -0.22, 0.88, 0.8)
    p.ball(0.13, RED, 9, 6, PLASTIC, squash=1.4).move(0.56, -0.26, 0.62)
    look(p, 0.21, 1.08, 0.21, -0.48, "#8d4dff", gap=1.02)
    for i, x in enumerate((0.36, 0.48, -0.05, -0.15)):                                                           # lashes
        p.wire([(x, -0.60, 1.30), (x + (0.09 if i < 2 else -0.09), -0.66, 1.42 - 0.03 * (i % 2))], 0.022, INK, PLASTIC, k=4)
    for k in range(3):                                                                                          # a wing on the wheel
        o = smooth([(-0.10, 0.34 - k * 0.05), (0.50, 0.24 - k * 0.12), (0.82 - k * 0.06, 0.06 - k * 0.14), (0.44, -0.08 - k * 0.10), (-0.10, 0.02 - k * 0.04)][::-1], 1)
        p.sheet(o, shade(c, 0.97 - 0.05 * k), t=0.08, mat=PAPER, bevel=0.03).move(0, -0.74 - 0.05 * k, 0.02)
    return p


def bf_ace():
    """Straight out of the bottle, straight into the lead. Goggles, a leather cap."""
    p = Piece(414)
    r, h = 0.44, 1.02
    c = "#f2c98a"
    spun(p, [(0, 0.0), (r * 0.86, 0.0, shade(c, 0.7), CORK), (r * 0.92, 0.05, c, CORK), (r, h * 0.92, c, CORK), (r * 0.93, h, shade(c, 1.15), CORK), (0, h, shade(c, 1.2), CORK)], 16)
    p.ball(r * 1.15, "#c0663a", 16, 5, PLASTIC, z1=0.5, squash=0.86).move(0, 0, h * 0.74)
    p.tube(r * 1.18, 0.10, "#8a4526", 16, mat=PLASTIC, open_=True).move(0, 0, h * 0.70)
    for s in (-1, 1):
        p.wire([(s * r * 0.94, -0.16, h * 0.76), (s * r * 0.90, -0.24, h * 0.30), (0.02, -r * 1.02, 0.08)], 0.045, "#8a4526", PLASTIC, k=5)
    look(p, 0.10, h * 0.60, 0.215, -r * 0.94, "#ff8a1f", gap=0.98)
    for x, q in ((0.311, 0.262), (-0.106, 0.225)):
        p.wire([(x + math.cos(a) * q, -r * 1.02, h * 0.60 + math.sin(a) * q) for a in [math.tau * i / 16 for i in range(16)]], 0.05, "#e8b13e", TIN, closed=True, k=5)
    p.printed("mouth_grin", 0.10, h * 0.23, 0.22, -r * 1.02, 0, c)
    p.tube(r * 1.12, 0.24, RED, 14, r2=r * 1.02, mat=PLASTIC, open_=True).move(0, 0, -0.12)
    return grow(p, 1.08)


def bf_peg():
    """The one who drives while the other one sleeps."""
    p = Piece(415)
    peg_man(p, 1.30, "#2f7bff", -1, scarf=MINT2)
    flat_cap(p, 1.26, 0.36, "#d9654a", -1, KNIT)
    return grow(p, 1.12)


def bf_bag():
    """A paper bag in a yellow helmet, very serious about loads."""
    p = Piece(416)
    c = "#d8a566"
    p.box(1.02, 0.7, 0.44, ORANGE, mat=KNIT).move(0, 0.10, -0.42)
    for x in (-0.26, 0.26):
        p.decal(rect(0.12, 0.42, x, -0.42), "#f4f0c0", PAPER, y=-0.27)
    o = [(-0.40, 0.0), (0.40, 0.0), (0.46, 0.30), (0.42, 0.62), (0.45, 0.98), (-0.45, 0.98), (-0.41, 0.60), (-0.46, 0.34)]
    p.sheet(o, c, t=0.62, mat=CARD, bevel=0.07, side_mat=CARD).move(0, -0.30, 0)
    p.poly([(-0.40, -0.31, 0.02), (-0.28, -0.31, 0.30), (-0.38, -0.31, 0.60)], shade(c, 0.8), CARD)
    look(p, -0.09, 0.60, 0.205, -0.32, "#e23b2e", s=-1)
    p.printed("mouth_zig", -0.08, 0.22, 0.22, -0.325, 0, c)
    m = p.mark()
    p.ball(0.58, YOLK, 16, 5, PLASTIC, z1=0.5, squash=0.78)
    p.tube(0.70, 0.07, shade(YOLK, 0.9), 18, mat=PLASTIC)
    p.wire([(0, q[0], q[1]) for q in arc(0.50, 0, 180, 8, 0, 0.03)], 0.06, shade(YOLK, 1.2), PLASTIC, k=5)
    p.group(m).size(1, 0.8, 1).turn(4, "Y").move(-0.03, 0, 0.86)
    return grow(p, 1.08)


def bf_stamp():
    """The officer: a rubber stamp. Approves of very little."""
    p = Piece(417)
    w = "#f6c78e"
    spun(p, [(0, -0.42), (0.52, -0.42, NIGHT, KNIT), (0.50, -0.12, NIGHT, KNIT), (0.30, 0.0, NIGHT, KNIT), (0.24, 0.02, shade(w, 0.7), PAPER), (0.22, 0.14, w, PAPER), (0.40, 0.34, w, PAPER),
             (0.47, 0.60, shade(w, 1.08), PAPER), (0.42, 0.88, w, PAPER), (0.20, 1.04, w, PAPER), (0, 1.06, w, PAPER)], 18, sharp=40)
    look(p, -0.09, 0.62, 0.19, -0.42, "#19a37a", s=-1)
    p.wire([(q[0], -0.44, q[1]) for q in ((0.02, 0.31), (-0.12, 0.29), (-0.26, 0.33))], 0.03, "#5a2a16", PLASTIC, k=4)
    m = p.mark()
    p.tube(0.46, 0.16, NIGHT, 16, r2=0.48, mat=KNIT, open_=True)
    p.tube(0.62, 0.13, NIGHT, 16, r2=0.54, mat=KNIT, lid=shade(NIGHT, 1.3)).move(-0.03, 0, 0.16)
    p.sheet(circle(0.36, 14, 0, 0, sq=0.5), "#17142b", t=0.06, mat=PLASTIC, bevel=0.02).turn(70, "X").move(-0.22, -0.42, 0.02)
    p.sheet(star(0.13, 0.06), "#ffd052", t=0.04, mat=TIN, bevel=0.01).move(-0.12, -0.60, 0.15)
    p.group(m).size(1, 0.8, 1).turn(5, "Y").move(0, 0, 0.86)
    return grow(p, 1.06)


# --- loose things -----------------------------------------------------------------------------------------------------------------------
def bf_box_b():
    """Second parcel of the pile on the post van."""
    p = Piece(421)
    parcel(p, 0, 0, 1.80, 0.84, 1.5, "#e0a457", 0, RED, tilt=1.5)
    p.printed("fragile", -0.40, 0.42, 0.32, -0.03, 2, "#e0a457")
    strap(p, 0.24, -0.02, 0.88)
    return p


def bf_box_c():
    """The one on top."""
    p = Piece(422)
    parcel(p, 0, 0, 1.24, 0.66, 1.2, "#38b6c9", 0, None, PAPER, tilt=-2.5)
    string(p, -0.22, 0, 1.22, 0.66, -0.03, LETTER, mid=0.0)
    strap(p, 0.18, -0.02, 0.70)
    p.poly([(0.09, -0.05, 0.69), (0.27, -0.05, 0.69), (0.27, 1.2, 0.71), (0.09, 1.2, 0.71)], ORANGE, KNIT, both=True)
    return p


def bf_peep():
    """Lives in a parcel. Has heard there is a letter about."""
    p = Piece(423)
    p.ball(0.42, ROSE, 14, 8, KNIT, squash=0.95).move(0, 0, 0.36)
    look(p, 0.05, 0.50, 0.21, -0.32, "#19a37a")
    for s in (-1, 1):
        p.wire([(s * 0.12, 0, 0.70), (s * 0.20, 0, 0.92)], 0.03, "#5a2a3c", PLASTIC, k=4)
        p.ball(0.07, YOLK, 7, 5, PLASTIC).move(s * 0.21, 0, 0.96)
    return p


def bf_tag():
    """A luggage label on its string."""
    p = Piece(424)
    p.wire([(0, 0, 0), (0, 0, -0.34)], 0.022, LETTER, KNIT, k=4)
    p.sheet([(-0.22, -0.98), (0.22, -0.98), (0.22, -0.50), (0.10, -0.34), (-0.10, -0.34), (-0.22, -0.50)], MUST, t=0.05, mat=CARD, bevel=0.015, side_mat=PAPER).move(0, -0.025, 0)
    p.sheet(circle(0.05, 8, 0, -0.44), RED, t=0, mat=PAPER).move(0, -0.04, 0)
    p.printed("key_m", 0, -0.74, 0.34, -0.045, 0, MUST)
    return p


def bf_flag():
    """An aerial with the flag of the post."""
    p = aerial(Piece(425), 1.9, ball=RED)
    p.sheet([(-0.95, 1.36), (-0.02, 1.36), (-0.02, 1.86), (-0.95, 1.86)], LETTER, t=0.03, mat=PAPER, bevel=0).move(0, -0.04, 0)
    airmail(p, (-0.93, 1.38), (-0.04, 1.38), 0.10, -0.055, 1, 0.13)
    airmail(p, (-0.93, 1.74), (-0.04, 1.74), 0.10, -0.055, 1, 0.13)
    return p


def bf_whip():
    """A plain aerial with a cork on it."""
    p = aerial(Piece(426), 1.7, ball=None)
    p.tube(0.10, 0.22, "#d2a264", 8, r2=0.08, mat=CORK).move(0, 0, 1.62)
    return p


def bf_brake():
    return flash(Piece(427), "#ff2416", 0.20, 2.2)


def bf_roll():
    """The engine, the cargo and the point of the whole car: a roll of tape, 1.42 in radius."""
    p = Piece(431)
    c, c2 = "#e2382f", "#b0231f"
    R = 1.42
    turned(p, [(R, 1.50), (R, 0.06, c, TAPE), (R * 0.985, 0.0, shade(c, 1.2), PLASTIC), (R * 0.90, 0.02, c, PLASTIC), (R * 0.885, 0.0, shade(c, 1.15), PLASTIC), (R * 0.78, 0.02, c2, PLASTIC),
               (R * 0.765, 0.0, shade(c, 1.2), PLASTIC), (R * 0.66, 0.02, c, PLASTIC), (R * 0.645, 0.0, shade(c, 1.15), PLASTIC), (R * 0.57, 0.02, c2, PLASTIC),
               (R * 0.56, -0.05, KRAFT2, CARD), (R * 0.45, -0.05, CORE, CARD), (R * 0.44, 0.30, KRAFT3, CARD), (0, 0.30, "#1b1626", PLASTIC)], 40)
    for i in range(5):                                                         # its spokes
        a = 72 * i
        p.sheet(shift([(-0.10, 0.0), (0.10, 0.0), (0.14, R * 0.45), (-0.14, R * 0.45)], 0, 0, 1, a), LETTER, t=0.16, mat=PLASTIC, bevel=0.04).move(0, 0.03, 0)
    for i in range(3):                                                         # arrows printed on the side: this way round
        a = 120 * i
        o = shift([(-0.26, -0.05), (0.10, -0.05), (0.10, -0.13), (0.28, 0.0), (0.10, 0.13), (0.10, 0.05), (-0.26, 0.05)], 0, R * 0.835, 1, 0)
        p.decal(shift(o, 0, 0, 1, -a), LETTER, PAPER, y=-0.012)
    p.printed("price", 0.0, -R * 0.70, 0.62, -0.03, 0, c)
    p.sheet(circle(0.24, 16), CHROME, t=0.14, mat=TIN, bevel=0.05).move(0, -0.10, 0)
    return p


def bf_loose():
    """The loose end. Joint where it leaves the roll, lying flat; then it turns its face to us and streams away to the left."""
    p = Piece(432)
    c = "#ec3b30"
    n, L, h = 20, 3.75, 0.72
    droop = Matrix.Rotation(math.radians(-38), 3, "Y")                             # as it hangs at rest; the wind lifts it
    rows = []
    for i in range(n + 1):
        u = i / n
        f = min(u / 0.26, 1.0)
        f = f * f * (3 - 2 * f) * math.pi / 2
        at = Vector((-L * u, 0.17 * math.sin(u * 8.0 + 0.5) * u, 0.26 * math.sin(math.pi * min(u * 1.9, 1.0)) - 0.62 * u + 0.10 * math.sin(u * 10.5) * u))
        up = Vector((0, math.cos(f), math.sin(f))) * h / 2
        rows.append((droop @ (at - up), droop @ (at + up), u))
    m = p.mark()
    u0, v0, u1, v1, asp = DECALS["handle"]
    a0 = 0.27                                                                      # the words begin where the tape faces us
    V = [(p.bm.verts.new(a), p.bm.verts.new(b)) for a, b, _ in rows]
    o = Vector((0, -0.03, 0))
    W = [(p.bm.verts.new(a.lerp(b, 0.03) + o), p.bm.verts.new(a.lerp(b, 0.97) + o)) if u >= a0 - 0.01 else None for a, b, u in rows]
    for i in range(n):
        f = p.bm.faces.new((V[i + 1][0], V[i][0], V[i][1], V[i + 1][1]))
        p._paint((f,), c, TAPE, 1.0, "xz")
        f.smooth = True
        if W[i]:
            f = p.bm.faces.new((W[i + 1][0], W[i][0], W[i][1], W[i + 1][1]))
            p._paint((f,), c, PRINT)
            f.smooth = True
            s0, s1 = [1 - (rows[k][2] - a0) / (1 - a0) for k in (i, i + 1)]
            for l, q in zip(f.loops, ((s1, v0), (s0, v0), (s0, v1), (s1, v1))):
                l[p.uv].uv = (u0 + (u1 - u0) * q[0], q[1])
    a, b, _ = rows[-1]
    k = 6                                                                      # torn on the teeth
    p.poly([tuple(b), tuple(a)] + [tuple(a.lerp(b, j / k) + Vector((-0.02 if j % 2 == 0 else -0.16, 0, 0))) for j in range(k + 1)], c, TAPE)
    return p.group(m)


def bf_egg_a():
    """Passenger, free range."""
    p = Piece(441)
    egg(p, 0.54, 1.46, "#fbeed6")
    look(p, 0.05, 0.98, 0.20, -0.40, "#2f7bff", gap=0.98)
    p.wire([(q[0], -0.50, q[1]) for q in ((-0.10, 0.70), (0.04, 0.65), (0.18, 0.70))], 0.026, "#7a4a30", PLASTIC, k=4)
    return p


def bf_egg_b():
    """Passenger, brown, not used to travelling."""
    p = Piece(442)
    egg(p, 0.52, 1.36, "#e2a06a", dots="#a8683a")
    look(p, -0.03, 0.92, 0.215, -0.38, "#19a37a", second=0.92, gap=0.96)
    p.sheet(circle(0.075, 10, 0.0, 0.60, sq=1.3), "#5a2416", t=0, mat=PAPER).move(0, -0.515, 0)
    return p


def zigzag(p, z, up, r_, n):
    """Break the rim of what was added last: every second corner goes up."""
    for v in p.last:
        if abs(v.co.z - z) < 1e-3:
            a = math.atan2(v.co.y, v.co.x) / math.tau * n
            if round(a) % 2:
                v.co.z += up
    return p


def bf_chick():
    """Number six was not hard-boiled. Its hat is the top of the egg; the joint is the foot of the egg."""
    p = Piece(443)
    c = "#fbeed6"
    egg(p, 0.54, 1.46, c, n=16, lo=0.60)
    lo = min(v.co.z for v in p.last)
    zigzag(p, lo, -0.13, 0.5, 16)
    p.ball(0.40, "#ffe04a", 14, 8, PAPER).move(0, 0, 0.66)
    look(p, 0.05, 0.74, 0.150, -0.31, "#e23b2e", gap=1.0)
    lying(p, [(0, -0.05), (0.10, 0.0, shade(ORANGE, 0.9), PLASTIC), (0.0, 0.19, ORANGE, PLASTIC)], 8, 1, 0.12, -0.38, 0.55).turn(-45, "Z", (0.12, -0.38, 0.55))
    return p


def bf_whisk():
    """The aerial of the egg bus. In rather poor taste."""
    p = Piece(444)
    p.tube(0.10, 0.70, RED, 8, r2=0.075, mat=PLASTIC)
    p.stick((0, 0, 0.7), (0, 0, 0.95), 0.045, CHROME, 6, TIN)
    for i, a in enumerate((0, 45, 90, 135)):
        q = [(0, 0.95), (0.16, 1.25), (0.27, 1.62), (0.20, 1.93), (0, 2.05), (-0.20, 1.93), (-0.27, 1.62), (-0.16, 1.25), (0, 0.95)]
        p.wire([(x * math.cos(math.radians(a)), x * math.sin(math.radians(a)), z) for x, z in q], 0.022, CHROME, TIN, k=4)
    return p


def bf_scarf():
    """One end of a red scarf. Joint at the neck; it wants to hang down behind."""
    p = Piece(451)
    d = math.radians(238)
    n = 5
    L, w = 1.25, 0.27
    pts = [(math.cos(d) * L * i / n, math.sin(d) * L * i / n) for i in range(n + 1)]
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        s = Vector((-math.sin(d), math.cos(d))) * w / 2 * (1 + 0.12 * i)
        o = [(a[0] - s.x, a[1] - s.y), (a[0] + s.x, a[1] + s.y), (b[0] + s.x, b[1] + s.y), (b[0] - s.x, b[1] - s.y)]
        p.sheet(o, RED if i % 2 == 0 else LETTER, t=0.06, mat=KNIT, bevel=0).move(0, 0.04 * (i % 2), 0)
    e = Vector(pts[-1])
    for k in range(4):
        q = e + Vector((-math.sin(d), math.cos(d))) * w * 1.3 * ((k + 0.5) / 4 - 0.5)
        p.stick((q.x, 0.02, q.y), (q.x + math.cos(d) * 0.16, 0.02, q.y + math.sin(d) * 0.16), 0.022, RED, 4, KNIT)
    return p


def bf_pennant():
    return aerial(Piece(452), 1.5, flag=MUST, ball=AIR, r=0.03)


def bf_match():
    """One of a boxful. Joint at its foot, a good metre below the rim of the box."""
    p = Piece(454)
    p.box(0.17, 0.17, 2.30, "#f6dca4", mat=WOOD)
    p.ball(0.20, "#e2382f", 9, 6, PLASTIC, squash=1.35).move(0, 0, 2.36)
    p.box(0.175, 0.175, 0.30, "#d9a05a", mat=WOOD).move(0, 0, 1.98)
    return p


def bf_can():
    """A tin can on a string: it comes along whether it wants to or not."""
    p = Piece(453)
    p.wire([(0, 0, 0), (0, 0, -0.42)], 0.02, LETTER, KNIT, k=4)
    p.tube(0.15, 0.34, "#c9ccd8", 12, mat=TIN).move(0, 0, -0.78)
    p.tube(0.155, 0.18, MINT2, 12, mat=PAPER, open_=True).move(0, 0, -0.70)
    return p


def bf_chair():
    """The armchair, and the mover whose break it is. Joint under its feet."""
    p = Piece(461)
    c = "#ff5f86"
    for x in (-0.76, 0.76):
        p.box(0.16, 0.16, 0.24, "#8a4f28", mat=WOOD).move(x, 0.12, 0)
    pillow(p, rrect(2.05, 0.60, 0.20, 0, 0.20), c, 1.3, 0.12, 2, KNIT).move(0, 0.10, 0)
    pillow(p, rrect(1.66, 1.62, 0.46, 0.10, 0.58), shade(c, 0.84), 0.5, 0.16, 2, KNIT).move(0, 0.95, 0)
    for x in (-0.88, 0.88):
        pillow(p, rrect(0.46, 0.62, 0.22, x, 0.58), shade(c, 1.12), 1.2, 0.14, 2, KNIT).move(0, 0.0, 0)
    # somebody with his boots up and his cap over one ear
    skin = "#ffd9a6"
    p.ball(0.45, skin, 14, 8, PAPER, squash=0.95).move(0.16, 0.50, 1.52)
    p.ball(0.13, "#f2836b", 9, 6, PLASTIC).move(0.10, 0.06, 1.48)
    for x in (-0.05, 0.31):
        p.wire([(x - 0.12, 0.09, 1.66), (x, 0.05, 1.59), (x + 0.12, 0.09, 1.66)], 0.032, "#3a2030", PLASTIC, k=4)
    p.sheet(circle(0.085, 10, 0.12, 1.28), "#5a2030", t=0, mat=PAPER).move(0, 0.10, 0)
    P = bent([(0.14, 0.49, 1.68), (0.26, 0.49, 2.20), (0.62, 0.48, 2.42), (0.96, 0.46, 2.02), (0.98, 0.44, 1.72)], 0.24, 3)
    p.wire(P, 0.45, "#3f7bff", PLASTIC, k=11, r2=0.06)
    p.ball(0.15, WHITE, 9, 6, PLASTIC).move(0.98, 0.42, 1.62)
    p.tube(0.485, 0.15, WHITE, 14, r2=0.47, mat=PLASTIC, open_=True).turn(12, "Y").move(0.14, 0.50, 1.68)
    p.ball(0.50, "#5c86d8", 12, 7, DENIM, squash=0.85).move(0.10, 0.42, 1.00)
    for i, x in enumerate((-0.50, -0.12)):
        p.stick((0.0, 0.20, 0.94), (x - 0.42, -0.12, 0.98 + 0.06 * i), 0.15, "#5c86d8", 7, DENIM)
        p.ball(0.22, "#a85f30", 10, 6, PLASTIC, squash=1.25).move(x - 0.50, -0.14, 1.06 + 0.06 * i)
    return p


def bf_lamp():
    """The standard lamp nobody dared to pack. Still plugged in, somehow."""
    p = Piece(462)
    p.tube(0.34, 0.12, "#8a4f28", 14, r2=0.28, mat=WOOD)
    p.stick((0, 0, 0.1), (0, 0, 2.65), 0.06, BRASS, 7, TIN)
    p.tube(0.80, 0.90, "#ffc65a", 16, r2=0.44, mat=PULSE, open_=True).move(0, 0, 2.45)
    p.tube(0.83, 0.10, RED, 16, r2=0.82, mat=KNIT, open_=True).move(0, 0, 2.42)
    p.tube(0.47, 0.08, RED, 16, r2=0.46, mat=KNIT, open_=True).move(0, 0, 3.30)
    p.halo(0, 2.85, 2.5, "#ffb84a", -0.9, 18, 0.75, 0.137)
    p.wire([(0.30, -0.45, 2.44), (0.30, -0.45, 2.12)], 0.018, LETTER, KNIT, k=4)
    p.ball(0.05, YOLK, 7, 5, PLASTIC).move(0.30, -0.45, 2.09)
    return p


def bf_stool():
    """A kitchen chair that found no other place. It hangs from its own leg and knows it."""
    p = Piece(463)
    c = "#55c1f0"
    p.wire([(0, 0, 0), (0, 0, -0.34)], 0.032, LETTER, KNIT, k=4)
    p.wire([(q[0], 0, q[1]) for q in arc(0.11, 60, 420, 10, 0.0, -0.44)], 0.032, LETTER, KNIT, k=4)
    m = p.mark()
    for y, d in ((0.60, 0.62), (0.0, 1.0)):                                        # the far pair of legs first
        k = shade(c, d)
        p.sheet([(-0.44, 0.0), (-0.32, 0.0), (-0.28, 0.80), (-0.42, 0.80)], k, t=0.11, mat=WOOD, bevel=0.03, turned=True).move(0, y, 0)
        p.sheet([(0.30, 0.0), (0.42, 0.0), (0.44, 0.86), (0.56, 1.72), (0.43, 1.74), (0.30, 0.90)], shade(k, 1.0), t=0.11, mat=WOOD, bevel=0.03, turned=True).move(0, y, 0)
        p.sheet(rect(0.70, 0.08, 0.0, 0.34), shade(k, 0.9), t=0.08, mat=WOOD, bevel=0.02).move(0, y + 0.02, 0)
    p.box(0.96, 0.84, 0.13, shade(c, 1.12), mat=WOOD, bottom=True).move(0.0, 0.35, 0.78)
    for z in (1.18, 1.52):
        p.box(0.09, 0.62, 0.18, shade(c, 1.05), mat=WOOD, bottom=True).move(0.46 + (z - 1.18) * 0.13, 0.35, z)
    p.group(m).turn(196, "Y", (-0.37, 0, 0.12)).move(0.37, 0, -0.62)
    return p


def bf_plant():
    """The plant always travels last."""
    p = Piece(464)
    p.tube(0.34, 0.56, "#e8604c", 12, r2=0.44, mat=PLASTIC)
    p.tube(0.48, 0.12, shade("#e8604c", 1.2), 12, mat=PLASTIC).move(0, 0, 0.54)
    for i in range(6):
        a = -66 + 26 * i
        l = 1.45 + 0.35 * ((i * 7) % 3) / 2
        o = [(0, 0), (0.20, l * 0.35), (0.15, l * 0.75), (0, l), (-0.15, l * 0.75), (-0.20, l * 0.35)]
        p.sheet(o, shade("#2fae7a", 0.85 + 0.12 * (i % 3)), t=0.07, mat=KNIT, bevel=0).turn(a, "Y").move(0, -0.08 + 0.07 * (i % 2), 0.58)
    return p


def bf_load():
    """What the crane is carrying, or whom. Joint at the tip of the ruler."""
    p = Piece(471)
    p.wire([(0, 0, 0), (0, 0, -0.78)], 0.035, LETTER, KNIT, k=5)
    q = [(0.0, -0.74), (0.13, -0.80), (0.16, -0.98), (0.07, -1.14), (-0.10, -1.12), (-0.14, -0.98)]
    p.wire([(x, 0, z) for x, z in q], 0.045, CHROME, TIN, k=6)
    for s in (-1, 1):
        p.wire([(0.02, 0, -1.10), (s * 0.70, 0, -1.62)], 0.03, LETTER, KNIT, k=4)
    m = p.mark()
    w, h, d = 1.78, 1.42, 1.5
    c = "#e8a24a"
    p.box(w - 0.10, 0.1, h - 0.1, "#1a1422", mat=PAPER).move(0, 0.40, 0.05)
    p.box(w - 0.04, d, h - 0.06, shade(c, 0.75), mat=WOOD).move(0, 0.55 + d / 2, 0.03)
    look(p, -0.10, 0.70, 0.205, 0.30, "#ff8a1f", s=-1, gap=1.05)
    for z, hh in ((0.0, 0.40), (1.00, 0.42)):
        p.sheet(rect(w, hh, 0, z), shade(c, 1.0 if z else 0.94), t=0.14, mat=WOOD, bevel=0.04)
    for x in (-w / 2 + 0.13, w / 2 - 0.13):
        p.sheet(rect(0.26, h, x, 0), shade(c, 1.12), t=0.14, mat=WOOD, bevel=0.04, turned=True).move(0, -0.10, 0)
    for x in (-0.72, 0.72):
        for z in (0.2, 1.2):
            p.sheet(circle(0.045, 6, x, z), STEEL, t=0, mat=TIN).move(0, -0.115, 0)
    p.printed("keep_dry", 0.36, 0.21, 0.32, -0.02, 0, c)
    p.printed("this_way_up", -0.30, 1.21, 0.34, -0.02, 180, c)
    p.group(m).move(0, -0.55, -3.02)
    return p


def bf_cones():
    """Three traffic cones, one inside the other."""
    p = Piece(472)
    p.box(0.92, 0.80, 0.09, ORANGE, mat=PLASTIC).move(0, 0, 0)
    for i in range(3):
        z = 0.09 + i * 0.26
        p.tube(0.34, 0.90, ORANGE if i != 1 else shade(ORANGE, 1.12), 12, r2=0.07, mat=PLASTIC, open_=i < 2).move(0, 0, z)
        p.tube(0.265, 0.16, LETTER, 12, r2=0.22, mat=PAPER, open_=True).move(0, 0, z + 0.24)
    return p


def bf_beacon():
    """Light only, for the lamp on the roof of the crane."""
    return flash(Piece(473), "#ff8a14", 0.34, 3.4, 1.1)


def bf_blue():
    """The same in blue, for the patrol."""
    return flash(Piece(481), "#2a6bff", 0.32, 3.0, 1.2)


def bf_pink():
    return flash(Piece(482), "#ff2464", 0.32, 3.0, 1.1)


def bf_scanner():
    """The gun on the roof. Joint at its foot; it reads everything in front of it."""
    p = Piece(483)
    g = "#fff3dc"
    p.stick((0, 0, 0), (0.06, 0, 0.36), 0.12, CHROME, 8, TIN)
    p.ball(0.17, "#2a2636", 10, 6, PLASTIC).move(0.05, 0, 0.32)
    pillow(p, [(-0.18, 0.34), (0.34, 0.30), (0.74, 1.04), (0.06, 1.08)], AIR, 0.50, 0.10, 2, PLASTIC).move(0, -0.25, 0)       # the grip
    for i in range(3):
        p.decal(shift(rect(0.40, 0.06, 0.20 + 0.10 * i, 0.50 + 0.17 * i), 0, 0), shade(AIR, 0.6), PLASTIC, y=-0.262)
    p.wire(bent([(-0.10, 0, 1.02), (-0.34, 0, 0.86), (-0.22, 0, 0.62), (-0.02, 0, 0.60)], 0.08), 0.045, RED, PLASTIC, k=5)        # its trigger
    head = [(-1.40, 0.86), (-0.20, 0.98), (0.62, 1.00), (0.98, 1.22), (0.98, 1.52), (0.62, 1.74), (-0.80, 1.90), (-1.46, 1.88)]
    pillow(p, head, g, 0.92, 0.17, 3, PLASTIC).move(0, -0.46, 0)
    p.sheet([(-1.74, 0.72), (-1.38, 0.78), (-1.38, 1.98), (-1.74, 2.02)], AIR, t=1.04, mat=PLASTIC, bevel=0.07).move(0, -0.52, 0)
    p.decal([(-1.24, 1.34), (0.72, 1.30), (0.80, 1.42), (-1.24, 1.50)], RED, PAPER, y=-0.475)
    p.printed("barcode", -0.20, 1.64, 0.30, -0.475, 2, g)
    p.printed("price", 0.66, 1.18, 0.0001, -0.475, 0, g)
    p.neon([(-1.77, 0.92), (-1.77, 1.82)], "#ff1c1c", r=0.075, y=-0.10, glow=5)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.sheet(circle(0.085, 10, -1.02, 1.70), LIME, t=0.05, mat=PULSE, bevel=0).move(0, -0.50, 0)
    beam(p, -1.80, 1.36, 9.4, 0.46, 2.1, "#ff1c1c", -1, -0.05, 1.0, 0.0)                                                          # what it reads by: a fan, and a line in it
    beam(p, -1.80, 1.36, 9.4, 0.05, 0.08, "#ff4a3a", -1, -0.09, 2.6, 0.0)
    return p


def bf_tree():
    """A little tree that smells of new car."""
    p = Piece(484)
    p.wire([(0, 0, 0), (0, 0, -0.20)], 0.012, LETTER, KNIT, k=4)
    o = [(0, -0.18), (0.13, -0.38), (0.07, -0.38), (0.18, -0.56), (0.04, -0.56), (0.04, -0.66), (-0.04, -0.66), (-0.04, -0.56), (-0.18, -0.56), (-0.07, -0.38), (-0.13, -0.38)]
    p.sheet(o[::-1], "#2fd08a", t=0.03, mat=PAPER, bevel=0).move(0, -0.015, 0)
    return p


def bf_parcel():
    """What the drone delivers. Joint at the hook."""
    p = Piece(491)
    p.wire([(0, 0, 0), (0, 0, -1.05)], 0.028, LETTER, KNIT, k=5)
    for s in (-1, 1):
        p.wire([(0, 0, -1.0), (s * 0.62, 0, -1.42)], 0.024, LETTER, KNIT, k=4)
    m = p.mark()
    parcel(p, 0, 0, 1.70, 1.22, 1.2, LETTER, -0.6, None, PAPER)
    airmail(p, (-0.80, 0.05), (0.80, 0.05), 0.15, -0.63, 1, 0.20)
    airmail(p, (-0.80, 1.02), (0.80, 1.02), 0.15, -0.63, 1, 0.20)
    p.printed("stamp_moon", 0.50, 0.62, 0.62, -0.63, 4, LETTER)
    p.printed("fragile", -0.32, 0.62, 0.36, -0.63, -4, LETTER)
    string(p, -0.02, 0, 1.68, 1.22, -0.66, RED, bow=True, r=0.028)
    p.group(m).move(0, 0, -2.64)
    return p


ROTOR = 2.05                            # how far the drone's propellers are from its middle


def _blur(p, w, h, x, z, power, color="#e8f4ff"):
    """What is left of a propeller at full speed: only light, thin and wide."""
    before = p._begin()
    c = [q * power for q in lin(color)]
    n = 10
    rows = []
    for i in range(n + 1):
        u = i / n * 2 - 1
        t = math.sqrt(max(1 - u * u, 0.0))
        rows.append([p.gm.verts.new((x + u * w / 2, -0.02, z + k * h * (0.35 + 0.65 * t))) for k in (-1, 0, 1)])
    for a, b in zip(rows, rows[1:]):
        for j in (0, 1):
            f = p.gm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            for l in f.loops:
                k = (a if l.vert in a else b).index(l.vert)
                l[p.gcol] = (c[0], c[1], c[2], 1.0)
                l[p.guv].uv = (0, k - 1)
                l[p.gaux].uv = (0.137, 0.5)
    p._end(before)
    return p


def bf_spin_a():
    """One blade of each propeller, seen broadside: it flickers."""
    p = Piece(492)
    for x in (-ROTOR, ROTOR):
        _blur(p, 3.1, 0.15, x, 0, 1.5)
    p.box(0.02, 0.02, 0.02, STEEL, mat=TIN)
    p.group((set(), set()))
    return p.turn(6, "Y")


def bf_spin_b():
    """The other one, coming towards us."""
    p = Piece(493)
    for x in (-ROTOR, ROTOR):
        _blur(p, 1.5, 0.20, x, 0, 1.7)
    p.box(0.02, 0.02, 0.02, STEEL, mat=TIN)
    p.group((set(), set()))
    return p.turn(6, "Y")


# --- 1: the post -------------------------------------------------------------------------------------------------------------------------
def bf_post():
    """A van out of two parcels: airmail behind, pillar-box red in front. It has a slot, stamps, and taped doors."""
    p = Piece(501)
    r, ax = 0.92, 2.55
    zb = 0.92
    floor_(p, -4.15, 4.02, 0.58, 0.40, 2.3, y=0.30)
    leaf(p, -ax, 0.62, y=0.25)
    cargo = [(-4.24, zb)] + arch(-ax, r, 1.13, zb) + [(1.30, zb), (1.32, 3.96), (1.20, 4.10), (-4.12, 4.10), (-4.26, 3.96)]
    pillow(p, cargo, LETTER, 2.55, 0.14, 3, PAPER, side=shade(LETTER, 0.86))
    p.slab(5.80, 2.85, 0.26, KRAFT, layers=1, joints=False).move(-1.46, -0.10, 4.08)
    airmail(p, (-4.06, 3.70), (1.16, 3.70), 0.27, -0.03)
    airmail(p, (-1.22, 1.02), (1.16, 1.02), 0.27, -0.03)
    airmail(p, (-3.86, 1.36), (-3.86, 3.62), 0.24, -0.03)
    p.printed("par_avion", -2.10, 2.98, 1.06, -0.035, -3, LETTER)
    # the paper has been through a few hands: at the corners the box looks out
    for o in ([(-4.23, 0.94), (-3.72, 0.94), (-3.78, 1.09), (-3.90, 1.05), (-3.97, 1.24), (-4.10, 1.19), (-4.23, 1.40)], [(1.30, 4.08), (0.86, 4.08), (0.93, 3.98), (1.05, 3.99), (1.10, 3.84), (1.21, 3.80), (1.31, 3.62)]):
        p.decal([(q[0] * 1.0 + (0.05 if q[0] < 0 else -0.05), q[1] + (0.04 if q[1] < 2 else -0.04)) for q in o], "#fffaf0", PAPER, y=-0.012)
        p.decal(o, KRAFT, CARD, y=-0.022)
    # the side door, held shut by what there was
    groove(p, rect(1.46, 2.30, 0.36, 1.36), -0.005, 0.045, True, "#6b4a30")
    p.printed("stamp_moon", 0.62, 3.10, 0.92, -0.04, 5, LETTER)
    p.printed("postmark", -0.10, 3.22, 0.72, -0.05, -8, LETTER)
    for z, d in ((2.62, 0.05), (2.02, -0.07), (1.58, 0.04)):
        p.tape((-0.70, z), (0.02, z + d), 0.26, BROWNT, -0.045)
    p.printed("this_way_up", -1.04, 1.80, 0.72, -0.035, 180, LETTER)
    # the slot in the door, and a letter that nearly made it
    p.sheet(rrect(0.98, 0.40, 0.08, 0.50, 1.98), "#e2a93c", t=0.10, mat=TIN, bevel=0.035).move(0, -0.09, 0)
    p.decal(rect(0.78, 0.12, 0.50, 2.12), "#17131f", PLASTIC, y=-0.10)
    m = p.mark()
    p.sheet(rect(0.62, 0.44, 0, -0.38), WHITE, t=0.03, mat=PAPER, bevel=0)
    airmail(p, (-0.30, -0.36), (0.30, -0.36), 0.08, -0.015, 1, 0.10)
    p.printed("stamp_moon", 0.20, -0.10, 0.17, -0.015, 0, WHITE)
    p.group(m).turn(-14, "X").turn(5, "Y").move(0.46, -0.13, 2.20)
    # the cab
    cab = tidy(arch(ax, r, 1.12, zb) + [(4.04, zb), (4.20, 1.18), (4.22, 1.92), (4.04, 2.18), (3.72, 2.34), (3.22, 3.48), (2.88, 3.72), (1.36, 3.76), (1.36, zb), (ax - 1.14, zb)])
    w1 = [(1.74, 2.38), (3.34, 2.32), (2.94, 3.32), (1.74, 3.36)]
    pillow(p, cab, RED, 2.45, 0.22, 4, PLASTIC, holes=[w1], hole_deep=0.18, hole_col="#5a1a1c").move(0, 0.05, 0)
    p.band(offset(w1, 0.07), 0.10, LETTER, 0.035)
    inside(p, offset(w1, 0.10), "#241c38", 1.7)
    p.sheet(offset(w1, -0.14), "#4d6fc0", t=0, mat=PAPER).move(0.10, 1.65, 0.04)
    p.box(0.42, 0.7, 0.9, shade(RED, 0.6), mat=KNIT).move(1.72, 1.1, 2.1)
    helm(p, 2.94, 2.50, 1, 0.70, MARINE)
    groove(p, [(1.50, 1.30), (1.50, 3.52), (2.86, 3.50), (3.40, 2.26), (3.62, 2.04)], 0.035, 0.045)
    p.box(0.30, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(1.80, 0.0, 2.18)
    p.decal([(1.42, 1.92), (1.52, 1.92), (1.52, 2.10), (1.42, 2.10)], CHROME, TIN, y=0.03)
    airmail(p, (3.42, 2.06), (4.02, 1.86), 0.20, 0.025, 1, 0.16, (LETTER, LETTER))
    mirror(p, 3.12, 2.92, 1, 0.02)
    # the lamp on the roof says what it is, the horn says it again
    p.sheet(rrect(1.62, 0.62, 0.12, 2.18, 3.86), MARINE, t=0.6, mat=PLASTIC, bevel=0.06).move(0, 0.50, 0)
    pulse(word(p, "POST", "#ffc02a", 2.18, 4.17, 0.42, wide=1.26, glow=0.05))
    for x in (1.62, 2.74):
        p.box(0.10, 0.4, 0.16, CHROME, mat=TIN).move(x, 0.8, 3.72)
    ring = [(2.62 + math.cos(a) * 0.17, 0.30, 4.78 + math.sin(a) * 0.17) for a in [math.radians(200 + 400 * i / 14) for i in range(15)]]
    p.wire([(2.30, 0.30, 4.62)] + ring + [(3.02, 0.30, 4.66)], 0.045, "#e8b13e", TIN, k=6)
    lying(p, [(0.05, 0.0), (0.07, 0.10, "#e8b13e", TIN), (0.20, 0.30, "#f6c95c", TIN), (0.15, 0.28, "#8a5a18", TIN)], 12, 1, 3.0, 0.30, 4.66)
    p.stick((2.62, 0.45, 4.46), (2.62, 0.32, 4.62), 0.03, CHROME, 5, TIN)
    # what goes on the roof: the lowest parcel, a strap, and the open box of somebody curious
    parcel(p, -2.32, 4.34, 2.30, 0.94, 1.8, "#3f74e0", 0.30, None, PAPER)
    string(p, -2.92, 4.34, 2.28, 0.94, 0.27, LETTER, bow=False, mid=-2.32)
    p.printed("ship_label", -1.62, 4.80, 0.56, 0.265, 3, "#3f74e0")
    strap(p, -2.16, 4.32, 5.30, y=0.25)
    p.box(0.30, 0.10, 0.20, STEEL, mat=TIN).move(-2.16, 0.22, 4.62)
    m = p.mark()                                                              # the open one
    parcel(p, 0, 0, 1.22, 0.86, 1.1, "#ff9a4a", 0, None, CARD)
    p.poly([(-0.55, 0.13, 0.875), (0.55, 0.13, 0.875), (0.55, 1.08, 0.875), (-0.55, 1.08, 0.875)], "#1b1420", PAPER)
    for f in {f for v in p.last for f in v.link_faces}:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    p.sheet(rect(1.16, 0.40, 0, -0.40), "#ffb06a", t=0.07, mat=CARD, bevel=0.02).turn(-24, "X").move(0, -0.01, 0.87)
    for s in (-1, 1):
        p.sheet([(0, 0), (0.52, 0.0), (0.52, 0.07), (0, 0.07)], shade("#ff9a4a", 0.9), t=1.0, mat=CARD, bevel=0.0).turn(-s * 38 if s > 0 else 180 + 38, "Y").move(s * 0.60, 0.10, 0.85)
    p.printed("smiley", 0.34, 0.36, 0.34, -0.02, -8, "#ff9a4a")
    p.group(m).move(-0.36, 0.34, 4.34)
    # wings, lamps, bumpers
    fender(p, -ax, r, 1.10, 2, 178, 0.72, MARINE, 0.11, -0.24)
    fender(p, ax, r, 1.10, 2, 176, 0.72, MARINE, 0.11, -0.22)
    p.slab(2.70, 0.55, 0.24, KRAFT, layers=1, joints=False).move(0.0, -0.20, 0.66)
    headlamp(p, 4.14, 1.60, 0.31, 1, -0.10, long=10.0)
    taillamp(p, -4.22, 1.46, 0.15, 0.46, -0.03)
    bumper(p, 4.38, 0.86, 2.4, 0.15)
    bumper(p, -4.38, 0.86, 2.4, 0.13, s=-1)
    pipe(p, [(-3.62, 0.66), (-4.10, 0.64), (-4.44, 0.70)], 0.09, y=0.30)
    underglow(p, -1.36, 1.38, CYAN, 0.46, 0.20)
    return p


def bf_cart():
    """What the post van pulls when there is too much of everything: a matchbox on buttons. The same from both sides, so it goes behind anybody."""
    p = Piece(509)
    ax, r = 1.0, 0.70
    c, c2 = "#e9b32e", "#26479c"
    floor_(p, -1.75, 1.75, 0.60, 0.30, 2.0, y=0.30)
    # the box: four walls of thin card, open at the top
    W, H, D, z = 3.30, 2.30, 2.2, 0.96
    pillow(p, rrect(W, H, 0.10, 0, z), c, D, 0.09, 2, PAPER, side=shade(c, 0.8)).move(0, 0.05, 0)
    p.box(W - 0.16, D - 0.16, 0.06, "#1b1420", mat=PAPER).move(0, 0.05 + D / 2, z + H - 0.03)
    for y in (0.05, D - 0.06):                                                      # its rim, so one sees that it is a box
        p.box(W + 0.04, 0.12, 0.20, LETTER, top=WHITE, mat=PAPER).move(0, y + 0.06, z + H - 0.06)
    for s in (-1, 1):
        p.box(0.12, D, 0.20, LETTER, top=WHITE, mat=PAPER).move(s * W / 2, 0.05 + D / 2, z + H - 0.06)
    p.sheet(rrect(2.62, 1.52, 0.12, 0, z + 0.66), c2, t=0.05, mat=PAPER, bevel=0.02).move(0, 0.0, 0)
    p.printed("matchbox", 0, z + 1.42, 1.38, -0.02, 0, "#c8322c", w=2.44)
    # the side that lights them, worn
    p.decal(rect(W - 0.20, 0.15, 0, z + 0.03), "#5a3540", CORK, y=0.035)
    for x0 in (-1.1, 0.35):
        p.decal([(x0, z + 0.05), (x0 + 0.7, z + 0.13), (x0 + 0.7, z + 0.16), (x0, z + 0.08)], "#e8c9b0", PAPER, y=0.03)
    # wings, a light at each end, a bar to pull it by
    for x in (-ax, ax):
        p.stick((x, 0.10, r), (x, 1.9, r), 0.08, CHROME, 7, TIN)
        fender(p, x, r, 0.82, 10, 170, 0.50, c2, 0.08, -0.14, n=9)
    for s in (-1, 1):
        p.stick((s * 1.70, 0.9, 0.74), (s * 2.30, 0.9, 0.74), 0.07, CHROME, 7, TIN)
        p.sheet(circle(0.10, 10, s * 1.50, z + 0.30), "#ff3b30", t=0.05, mat=PULSE, bevel=0).move(0, -0.02, 0)
    return p


# --- 2: the roll of tape --------------------------------------------------------------------------------------------------------------------
def bf_tape():
    """A tape dispenser with a licence: the roll sits where the engine should be, the nose runs up to the cutter, and the cutter is its bumper."""
    p = Piece(502)
    shell = [(-3.40, 0.68), (3.02, 0.64), (3.62, 0.86), (3.98, 1.28), (4.10, 1.92), (4.08, 2.58), (3.82, 2.70), (3.30, 2.46), (2.66, 2.20), (1.96, 2.06), (1.46, 2.04), (1.26, 1.96),
             (1.10, 1.38), (0.08, 1.38), (-0.06, 1.80), (-0.62, 1.88), (-1.60, 1.86), (-2.40, 1.92), (-2.92, 2.22), (-3.40, 2.40), (-3.80, 2.34), (-3.96, 1.80), (-3.88, 1.08)]
    dark = "#1d3fb4"
    floor_(p, -3.3, 3.1, 0.48, 0.32, 1.6, y=0.75)
    pillow(p, shell, COBALT, 1.95, 0.28, 4, PLASTIC, crown=0.08, side=shade(COBALT, 1.05)).move(0, 0.42, 0)
    # the light flash along its side, with the only words it knows
    flash_ = [(-1.36, 0.90), (1.34, 0.86), (1.66, 1.10), (1.46, 1.40), (-1.10, 1.48), (-1.48, 1.20)]
    p.sheet(flash_, LETTER, t=0.05, mat=PAPER, bevel=0.02).move(0, 0.29, 0)
    p.band(offset(flash_, 0.03), 0.055, CHROME, 0.28)
    p.printed("fragile", 0.04, 1.16, 0.50, 0.275, 1, LETTER)
    # the lines run up the nose
    for a, w, c in ((0.0, 0.10, LETTER), (0.17, 0.06, "#ff8a3a")):
        p.band([(1.72, 1.72 - a), (2.60, 1.86 - a), (3.26, 2.12 - a), (3.84, 2.52 - a * 1.2)], w, c, 0.27, False)
    p.band([(-3.76, 1.92), (-3.30, 2.12), (-2.86, 1.98), (-2.30, 1.72)], 0.08, LETTER, 0.27, False)
    for i in range(3):
        x = 1.64 + 0.17 * i
        p.decal([(x, 1.44), (x + 0.07, 1.44), (x + 0.12, 1.62), (x + 0.05, 1.62)], "#14182f", PLASTIC, y=0.27)
    # what holds the roll: a tin arm on each side, a pin through the middle
    p.sheet([(-1.94, 1.60), (-0.62, 1.60), (-1.06, 2.32), (-1.16, 2.44), (-1.40, 2.44), (-1.50, 2.32)], CHROME, t=0.09, mat=TIN, bevel=0.03).move(0, 0.36, 0)
    p.bolt(-1.28, 2.24, 0.16, 0.36, BRASS)
    rivets(p, [(-1.68, 1.70), (-0.88, 1.70)], 0.36, 0.06)
    # cockpit
    p.sheet([(0.06, 1.34), (1.10, 1.34), (1.14, 1.92), (-0.04, 1.80)], "#1b1630", t=0, mat=PAPER).move(0, 1.72, 0)
    p.box(0.26, 1.1, 0.66, RED, mat=PLASTIC).move(0.14, 1.35, 1.34)
    helm(p, 1.14, 2.02, 1, 0.92, "#ff86ac")
    p.wire(bent([(1.34, 0.58, 2.00), (1.14, 0.58, 2.58), (1.14, 2.00, 2.58), (1.34, 2.00, 2.00)], 0.12), 0.05, CHROME, TIN, k=6)
    p.poly([(1.32, 0.59, 2.04), (1.14, 0.59, 2.54), (1.14, 1.98, 2.54), (1.32, 1.98, 2.04)], "#9fd8ff", GLASS)
    # the cutter, folded over the nose
    k = 7
    teeth = []
    for i in range(k):
        z = 1.00 + 1.98 * i / k
        teeth += [(4.24 + 0.02 * i, z), (4.50 + 0.02 * i, z + 0.14)]
    p.sheet([(4.02, 0.92)] + teeth + [(4.38, 3.00), (3.72, 2.84), (3.74, 2.74), (4.10, 2.66), (4.14, 1.90), (4.02, 1.24)], CHROME, t=2.0, mat=TIN, bevel=0.03).move(0, 0.42, 0)
    rivets(p, [(4.15, 1.34), (4.21, 1.90), (4.23, 2.44)], 0.42, 0.05, "#8d88a6")
    # pipes, sweeping back to the rear wheel
    for i in range(3):
        x = 1.98 - i * 0.30
        c = shade(CHROME, 1.0 - 0.06 * i)
        P = [(x, 0.42, 1.52), (x - 0.05, 0.12, 1.50), (x - 0.30, 0.10, 0.80)]
        p.wire(bent(P + [(-1.34, 0.12, 0.66)] if i == 0 else P, 0.20), 0.07, c, TIN, k=6)
    lying(p, [(0.07, 0), (0.12, 0.14, CHROME, TIN), (0.09, 0.13, "#17131f", PLASTIC)], 9, -1, -1.30, 0.12, 0.66)
    # axles and little wings
    for x, rr in ((-2.5, 0.92), (2.5, 0.74)):
        p.stick((x, 0.30, rr), (x, 1.2, rr), 0.12, CHROME, 7, TIN)
    fender(p, -2.5, 0.92, 1.05, 14, 166, 0.60, dark, 0.09, -0.26)
    fender(p, 2.5, 0.74, 0.86, 18, 152, 0.46, dark, 0.08, -0.20)
    headlamp(p, 3.42, 2.06, 0.27, 1, 0.02, long=9.0)
    p.stick((3.26, 0.24, 2.02), (3.08, 0.50, 1.82), 0.04, CHROME, 5, TIN)
    taillamp(p, -3.88, 1.72, 0.13, 0.42, 0.30)
    bumper(p, -3.98, 0.86, 1.9, 0.11, y=0.45, s=-1)
    p.neon([(-1.24, 0.40), (1.50, 0.40)], "#ff3b4a", r=0.06, y=0.40, glow=9)
    return p


# --- 3: a dozen, minus three ------------------------------------------------------------------------------------------------------------------
EGGS = [(-3.52 + 1.34 * i) for i in range(5)]


def bf_eggs():
    """An egg carton that takes its lid off when the evening is warm."""
    p = Piece(503)
    ax, r = 2.65, 0.84
    c, c2 = "#aef3d8", "#5cbf9f"
    floor_(p, -4.25, 4.10, 0.60, 0.36, 2.0, y=0.55)
    # the lower half of the carton: a row of cups under a pressed rim
    pulp(p.box(7.10, 1.5, 0.94, c2, mat=CORK).move(-0.82, 1.66, 1.04))
    for x in EGGS:
        pulp(bulgy(p, x, 1.0, 0.98, 0.40, 0.665, 1.12, c, n=16))
    pulp(p.box(7.10, 2.25, 0.13, c, mat=CORK, top=c).move(-0.84, 1.33, 2.08))
    pulp(p.wire([(-4.40, 0.20, 2.15), (2.72, 0.20, 2.15)], 0.085, shade(c, 1.2), CORK, k=6))
    for i in range(6):
        pulp(p.tube(0.30, 0.62, c, 8, r2=0.09, mat=CORK).move(-4.19 + 1.34 * i, 0.52, 2.18))
    # the lid, folded back: a wall of shallow hollows, and over them the line it serves
    lid = rrect(7.34, 3.02, 0.60, -0.82, 2.12, n=4)
    pillow(p, lid, c, 0.40, 0.14, 2, CORK, side=shade(c, 1.1), scale=2.6).move(0, 2.44, 0)
    pulp(p.sheet(offset(lid, -0.26), c2, t=0, mat=CORK).move(0, 2.41, 0))
    for x in EGGS:
        pulp(turned(p, [(0.60, 0.0), (0.58, -0.05, shade(c2, 1.25), CORK), (0.50, -0.05, shade(c2, 1.12), CORK), (0.36, -0.012, shade(c2, 0.72), CORK), (0, -0.006, shade(c2, 0.80), CORK)], 18, x, 3.18, 2.41))
    p.sheet(rrect(6.78, 1.02, 0.22, -0.82, 3.96), "#c22a3c", t=0.10, mat=PAPER, bevel=0.035).move(0, 2.31, 0)
    pulse(word(p, "EGGSPRESS", "#ffc61e", -0.82, 4.47, 2.24, wide=6.20, glow=0.045))
    # her cab
    nose = [(2.72, 1.00), (4.02, 1.00), (4.28, 1.20), (4.42, 1.62), (4.36, 2.02), (4.06, 2.30), (3.50, 2.42), (2.72, 2.44)]
    pillow(p, nose, YOLK, 1.95, 0.26, 4, PLASTIC, crown=0.05).move(0, 0.38, 0)
    p.band([(2.80, 1.84), (3.60, 1.84), (4.30, 1.70)], 0.10, LETTER, 0.27, False)
    p.wire(bent([(4.06, 0.55, 2.28), (3.78, 0.55, 3.36), (3.78, 2.15, 3.36), (4.06, 2.15, 2.28)], 0.16), 0.055, CHROME, TIN, k=6)
    p.poly([(4.02, 0.56, 2.32), (3.78, 0.56, 3.30), (3.78, 2.10, 3.30), (4.02, 2.10, 2.32)], "#bfe9ff", GLASS)
    helm(p, 3.56, 2.90, 1, 1.05, "#fff8ea")
    p.printed("flower_c", 3.90, 1.36, 0.46, 0.25, 0, YOLK)
    # number six
    egg(p, 0.54, 1.46, "#fbeed6", n=16, hi=0.60)
    zigzag(p, max(v.co.z for v in p.last), -0.13, 0.5, 16)
    p.move(EGGS[2], 1.0, 1.72)
    # a sign, taped on, that everybody has read
    p.printed("handle", -0.10, 1.38, 0.58, 0.02, -1.5, c)
    for x in (-1.36, 1.16):
        p.tape((x - 0.18, 1.56), (x + 0.18, 1.68), 0.16, LETTER, 0.0)
    fender(p, -ax, r, 1.02, 4, 176, 0.72, YOLK, 0.10, -0.20)
    fender(p, ax, r, 1.02, 4, 176, 0.72, YOLK, 0.10, -0.20)
    p.slab(2.90, 0.7, 0.20, KRAFT, layers=1, joints=False).move(0.0, -0.05, 0.66)
    headlamp(p, 4.34, 1.78, 0.28, 1, 0.26, long=9.5)
    taillamp(p, -4.36, 1.44, 0.14, 0.42, 0.55)
    bumper(p, 4.44, 0.86, 2.0, 0.13, y=0.35)
    bumper(p, -4.46, 0.86, 2.0, 0.13, y=0.35, s=-1)
    # stairs at the back, where they get on
    for i in range(3):
        p.box(0.34, 0.5, 0.07, CHROME, mat=TIN, bottom=True).move(-4.42, 0.60, 1.00 + 0.40 * i)
    p.wire([(-4.58, 0.38, 0.90), (-4.58, 0.38, 2.50), (-4.44, 0.38, 2.72)], 0.04, CHROME, TIN, k=5)
    p.neon([(-1.42, 0.46), (1.42, 0.46)], LIME, r=0.06, y=0.30, glow=9)
    return p


# --- 4: the soapbox ---------------------------------------------------------------------------------------------------------------------------
def bf_soap():
    """A fruit crate with ambitions."""
    p = Piece(504)
    ax, r = 1.62, 0.70
    c = "#ff9a30"
    floor_(p, -2.0, 2.0, 0.62, 0.20, 1.3, y=0.45)
    y, d = 0.32, 1.30
    low = [(-2.10, 0.80), (2.06, 0.80), (2.20, 1.15), (-2.34, 1.15)]
    mid = [(-2.36, 1.19), (2.20, 1.19), (2.18, 1.52), (-2.30, 1.52)]
    tail = [(-2.22, 1.56), (-0.92, 1.56), (-0.98, 2.00), (-1.36, 2.02), (-2.02, 1.80)]
    hood = [(0.42, 1.56), (2.14, 1.56), (2.04, 1.80), (0.50, 1.92)]
    for i, o in enumerate((low, mid, tail, hood)):
        p.sheet(o, shade(c, (0.96, 1.04, 1.0, 1.05)[i]), t=d, mat=WOOD, bevel=0.05, side_mat=WOOD).move(0, y, 0)
    p.box(4.0, d - 0.2, 0.7, "#2a1a18", mat=PAPER).move(-0.05, y + d / 2 + 0.05, 0.84)
    for x in (-0.86, 0.40):
        p.box(0.13, 0.10, 0.78, "#e9c07a", mat=WOOD).move(x, y - 0.03, 0.78)
        for z in (0.96, 1.36):
            p.sheet(circle(0.035, 6, x, z), "#4a4358", t=0, mat=TIN).move(0, y - 0.085, 0)
    # nose: the cap of a bottle of something strong. tail: a party hat
    prof = [(0.0, -0.02), (0.50, 0.0, "#d8d2c4", PLASTIC)]
    prof += [(0.52, 0.10, LETTER, PLASTIC), (0.50, 0.28, LETTER, PLASTIC), (0.40, 0.42, shade(LETTER, 1.2), PLASTIC), (0.30, 0.40, "#3a3550", PLASTIC), (0, 0.38, "#3a3550", PLASTIC)]
    lying(p, prof, 18, 1, 2.16, y + d / 2, 1.30)
    for i in range(7):
        a = math.radians(200 + 23 * i)
        p.box(0.22, 0.05, 0.05, shade(LETTER, 0.8), mat=PLASTIC).move(2.36, y + d / 2 + math.sin(a) * 0.53, 1.30 + math.cos(a) * 0.53 - 0.02)
    prof = [(0.0, -0.02), (0.52, 0.0, AIR, PAPER), (0.40, 0.20, AIR, PAPER), (0.30, 0.37, LETTER, PAPER), (0.18, 0.55, AIR, PAPER), (0.0, 0.84, LETTER, PAPER)]
    lying(p, prof, 14, -1, -2.24, y + d / 2, 1.28)
    # a leather strap, and four straws for a voice
    p.sheet(rect(0.13, 1.12, 1.62, 0.80), "#6b3a22", t=0.04, mat=KNIT, bevel=0).move(0, y - 0.04, 0)
    p.sheet(rrect(0.24, 0.20, 0.04, 1.62, 1.52), BRASS, t=0.05, mat=TIN, bevel=0.015).move(0, y - 0.08, 0)
    for i in range(4):
        x = 1.40 - 0.24 * i
        P = [(x, y + 0.05, 1.68), (x - 0.02, y - 0.18, 1.66), (x - 0.30, y - 0.26, 1.34), (x - 0.46, y - 0.28, 1.24)]
        p.wire(bent(P, 0.10, 3), 0.062, LETTER if i % 2 == 0 else ROSE, PLASTIC, k=6)
        p.stick((x - 0.46, y - 0.28, 1.24), (x - 0.50, y - 0.284, 1.215), 0.05, "#17131f", 6, PLASTIC)
    # its number
    p.sheet(circle(0.40, 22, -0.24, 1.18), LETTER, t=0.04, mat=PAPER, bevel=0.012).move(0, y - 0.05, 0)
    p.digits(7, -0.24, 1.18, 0.60, y - 0.06, LETTER, 4)
    p.printed("fruit", -1.52, 1.72, 0.30, y - 0.012, -6, c)
    # cockpit
    p.box(0.20, d - 0.3, 0.50, "#b8342c", mat=KNIT).move(-0.84, y + d / 2, 1.50)
    helm(p, 0.24, 1.98, 1, 0.80, "#c0663a", 0.30)
    p.wire(bent([(0.60, y + 0.10, 1.90), (0.44, y + 0.10, 2.26), (0.44, y + d - 0.1, 2.26), (0.60, y + d - 0.1, 1.90)], 0.12), 0.035, BRASS, TIN, k=5)
    p.poly([(0.58, y + 0.11, 1.92), (0.44, y + 0.11, 2.23), (0.44, y + d - 0.12, 2.23), (0.58, y + d - 0.12, 1.92)], "#bfe9ff", GLASS)
    # springs and axles, all of it outside
    for x in (-ax, ax):
        p.stick((x, 0.10, r), (x, 1.9, r), 0.07, CHROME, 7, TIN)
        p.wire([(x - 0.62, y - 0.10, 0.98), (x, y - 0.10, 0.80), (x + 0.62, y - 0.10, 0.98)], 0.045, STEEL, TIN, k=5)
        p.wire([(x - 0.46, y - 0.10, 0.91), (x, y - 0.10, 0.73), (x + 0.46, y - 0.10, 0.91)], 0.045, shade(STEEL, 0.8), TIN, k=5)
    headlamp(p, 2.10, 1.86, 0.20, 1, 0.24, long=7.0)
    p.stick((2.02, 0.42, 1.52), (2.02, 0.42, 1.80), 0.035, BRASS, 5, TIN)
    taillamp(p, -2.28, 1.32, 0.10, 0.24, 0.24, glow=1.0)
    return p


# --- 5: a whole flat on one lorry (it drives to the left) ---------------------------------------------------------------------------------------------
def bf_move():
    """Everything they own and one of them asleep on top."""
    p = Piece(505)
    ax, r = 2.75, 0.88
    zb = 0.86
    c = VIOL
    floor_(p, -4.1, 4.4, 0.60, 0.40, 2.3, y=0.35)
    leaf(p, ax, 0.66, y=0.30)
    cab = [(-4.36, zb), *arch(-ax, r, 1.08, zb), (-1.42, zb), (-1.42, 3.36), (-1.66, 3.58), (-3.26, 3.58), (-3.62, 3.38), (-4.08, 2.18), (-4.40, 1.92), (-4.48, 1.12)]
    w1 = [(-3.72, 2.18), (-1.90, 2.18), (-1.90, 3.20), (-3.30, 3.20)]
    pillow(p, tidy(cab), c, 2.5, 0.24, 4, TIN, holes=[w1], hole_deep=0.18, hole_col="#2c1c60")
    p.band(offset(w1, 0.07), 0.10, LETTER, -0.012)
    inside(p, offset(w1, 0.10), "#1f1838", 1.7)
    p.sheet(offset(w1, -0.14), "#c06a9a", t=0, mat=PAPER).move(-0.10, 1.65, 0.03)
    helm(p, -3.10, 2.40, -1, 0.72, MINT)
    groove(p, [(-1.60, 1.10), (-1.60, 3.36), (-3.20, 3.38), (-3.74, 2.08), (-3.86, 1.86)], -0.012, 0.045)
    p.box(0.30, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(-1.96, -0.04, 1.98)
    p.decal([(-4.36, 1.66), (-3.88, 1.90), (-1.44, 1.96), (-1.44, 2.08), (-3.95, 2.02), (-4.34, 1.80)], YOLK, PAPER, y=-0.03)
    for i in range(3):                                                          # three small lamps on its brow
        p.box(0.26, 0.20, 0.12, INK, mat=PLASTIC).move(-3.10 + 0.52 * i, 0.55, 3.56)
        p.bulb(-3.10 + 0.52 * i, 3.76, 0.10, AMBER, 0.52, 3.6)
    mirror(p, -3.44, 2.78, -1, -0.02)
    # the bed: two layers of board and a promise
    p.slab(5.95, 2.6, 0.40, KRAFT, layers=1, joints=False).move(1.60, -0.10, 1.84)
    p.sheet(rect(5.70, 0.58, 1.58, 1.27), LETTER, t=0.08, mat=PAPER, bevel=0.02).move(0, 0.06, 0)
    word(p, "HEAVE & HO", NIGHT, 0.24, 1.56, 0.045, wide=2.66)
    # tank and tools under it
    p.tube(0.25, 1.20, MINT2, 14, mat=TIN, axis="X", lid=shade(MINT2, 1.2)).move(-1.10, 0.30, 0.94)
    for x in (-0.84, -0.18):
        p.tube(0.265, 0.10, CHROME, 14, mat=TIN, axis="X", open_=True).move(x, 0.30, 0.94)
    p.box(1.05, 0.7, 0.44, "#ff9a4a", mat=WOOD).move(0.92, 0.40, 0.76)
    p.box(0.20, 0.06, 0.12, BRASS, mat=TIN).move(0.92, 0.02, 0.98)
    B = 2.24
    # the wardrobe, with a poster nobody could get off
    w = "#ef6a4c"
    m = p.mark()
    p.box(1.66, 1.6, 2.86, shade(w, 0.7), side=shade(w, 0.62), mat=WOOD).move(0, 0.92, 0)
    for s in (-1, 1):
        p.sheet(rect(0.80, 2.46, s * 0.415, 0.22), w, t=0.14, mat=WOOD, bevel=0.05, turned=True)
        p.sheet(rect(0.52, 1.02, s * 0.415, 1.44), shade(w, 0.88), t=0.05, mat=WOOD, bevel=0.03, turned=True).move(0, -0.05, 0)
        p.ball(0.06, BRASS, 8, 5, TIN).move(s * 0.09, -0.08, 1.36)
    p.sheet([(-0.94, 2.72), (0.94, 2.72), (1.02, 2.92), (0.60, 2.98), (0, 3.14), (-0.60, 2.98), (-1.02, 2.92)], shade(w, 1.12), t=1.7, mat=WOOD, bevel=0.05).move(0, -0.10, 0)
    p.box(1.80, 1.7, 0.20, shade(w, 0.8), mat=WOOD).move(0, 0.80, 0)
    p.printed("lost_cat", -0.42, 0.82, 0.86, -0.03, -5, w)
    p.group(m).turn(-2.0, "Y").move(-0.36, 0.15, B)
    # chest of drawers, one of them did not want to stay shut
    w = "#f6dfa6"
    m = p.mark()
    p.box(1.84, 1.5, 1.42, shade(w, 0.8), mat=WOOD).move(0, 0.85, 0)
    for i in range(3):
        out = 0.34 if i == 1 else 0.0
        p.sheet(rect(1.70, 0.40, 0, 0.06 + 0.45 * i), (MINT, w, ROSE)[i], t=0.14 + out, mat=WOOD, bevel=0.04, side_mat=WOOD).move(0, -0.02 - out, 0)
        for x in (-0.45, 0.45):
            p.ball(0.065, BRASS, 8, 5, TIN).move(x, -0.08 - out, 0.27 + 0.45 * i)
    p.sheet(smooth([(0.30, 0.94), (0.62, 0.94), (0.60, 0.52), (0.80, 0.36), (0.66, 0.20), (0.34, 0.34)][::-1], 1), AIR, t=0.05, mat=KNIT, bevel=0).move(0, -0.44, 0)
    p.box(1.96, 1.6, 0.10, shade(w, 0.95), mat=WOOD).move(0, 0.80, 1.42)
    p.group(m).move(1.52, 0.15, B)
    # a mattress on its edge, a rolled carpet across the tail
    m = p.mark()
    pillow(p, rrect(0.50, 2.75, 0.20, 0, 0), "#5f8fe0", 1.9, 0.14, 3, STRIPE, scale=1.6)
    p.group(m).turn(3, "Y").move(2.78, 0.20, B)
    p.tube(0.36, 1.35, "#c23a5a", 16, mat=TARTAN, lid="#f3dcb0").turn(90, "X").move(4.02, 1.5, B + 0.36)
    spiral = [(math.cos(a) * (0.05 + 0.29 * a / 16), math.sin(a) * (0.05 + 0.29 * a / 16)) for a in [i * 0.5 for i in range(33)]]
    p.wire([(4.02 + q[0], 0.14, B + 0.36 + q[1]) for q in spiral], 0.022, "#8a2a3c", KNIT, k=4)
    # string, round everything, twice
    for P in ([(-1.24, 0.05, B - 0.02), (-0.30, -0.10, B + 1.55), (0.56, 0.02, B + 2.35), (1.52, -0.02, B + 1.54), (2.86, 0.06, B + 2.10), (4.40, 0.02, B - 0.02)],
              [(-1.24, 0.05, B + 2.70), (0.56, -0.04, B + 1.30), (1.50, -0.44, B + 0.92), (2.60, 0.0, B + 0.86), (4.40, -0.02, B + 0.30)]):
        p.wire(P, 0.035, LETTER, KNIT, k=5)
    for s in (-1, 1):
        p.wire([(0.56 + s * q[0], -0.10, B + 1.30 + q[1]) for q in ((0, 0), (0.20, 0.20), (0.40, 0.14), (0.32, -0.08), (0, 0))], 0.035, LETTER, KNIT, k=5)
    fender(p, -ax, r, 1.06, 2, 178, 0.74, shade(c, 0.72), 0.11, -0.24)
    fender(p, ax, r, 0.98, 14, 166, 0.60, shade(c, 0.72), 0.09, -0.24)
    headlamp(p, -4.44, 1.46, 0.31, -1, -0.10, long=9.5)
    bumper(p, -4.62, 0.86, 2.5, 0.16, s=-1)
    taillamp(p, 4.52, 1.36, 0.14, 0.40, 0.0)
    pipe(p, [(4.10, 0.66), (4.50, 0.62), (4.74, 0.70)], 0.09, y=0.40)
    underglow(p, -1.5, 1.7, "#b06aff", 0.42, 0.25)
    return p


# --- 6: the crane (to the left) ---------------------------------------------------------------------------------------------------------------------------
def bf_lift():
    """A lorry with a ruler on it. Whatever hangs from it has opinions."""
    p = Piece(506)
    ax, r = 2.30, 0.88
    zb = 0.86
    c = MUST
    floor_(p, -3.8, 3.9, 0.60, 0.42, 2.3, y=0.35)
    cab = [(-3.96, zb), *arch(-ax, r, 1.08, zb), (-0.98, zb), (-0.98, 3.30), (-1.16, 3.46), (-3.34, 3.46), (-3.62, 3.28), (-3.86, 2.10), (-4.02, 1.90)]
    w1 = [(-3.52, 2.10), (-1.40, 2.10), (-1.40, 3.12), (-3.30, 3.12)]
    pillow(p, tidy(cab), c, 2.5, 0.16, 3, CARD, holes=[w1], hole_deep=0.16, hole_col="#6b4a14", side=shade(c, 1.05))
    p.band(offset(w1, 0.06), 0.09, INK, -0.012)
    inside(p, offset(w1, 0.10), "#1f1838", 1.7)
    p.sheet(offset(w1, -0.14), "#3a8fb0", t=0, mat=PAPER).move(-0.06, 1.65, 0.03)
    helm(p, -3.12, 2.22, -1, 0.75, "#ffb06a")
    groove(p, [(-1.18, 1.10), (-1.18, 3.26)], -0.012, 0.045)
    p.box(0.10, 0.10, 0.30, CHROME, mat=TIN).move(-1.42, -0.04, 1.62)
    hazard(p, -3.92, -1.02, 1.90, 0.15, -0.02, 0.24, INK, None, -1)
    p.printed("warning", -1.32, 1.42, 0.52, -0.03, -4, c)
    # roof: the lamp's foot
    dome(p, -2.90, 0.70, 3.42, 0.24, "#ff8a14")
    # bed
    p.slab(4.95, 2.6, 0.40, KRAFT, layers=1, joints=False).move(1.52, -0.08, 1.84)
    hazard(p, -0.90, 3.98, 1.58, 0.26, 0.02, 0.36, INK, c, -1)
    p.box(4.9, 0.2, 0.28, shade(c, 0.8), mat=CARD).move(1.54, 0.16, 1.57)
    B = 2.24
    # the turntable: a tin
    p.tube(0.78, 0.62, RED, 20, mat=TIN, lid=shade(RED, 0.8)).move(0.08, 1.10, B)
    p.tube(0.82, 0.09, CHROME, 20, mat=TIN).move(0.08, 1.10, B + 0.60)
    p.tube(0.81, 0.09, CHROME, 20, mat=TIN, open_=True).move(0.08, 1.10, B)
    p.printed("sardines", 0.08, B + 0.32, 0.40, 0.29, 0, RED)
    # its foot and the ruler
    p.sheet([(-0.44, B + 0.62), (0.64, B + 0.62), (0.40, B + 1.32), (0.02, B + 1.32)], c, t=0.7, mat=CARD, bevel=0.05).move(0, 0.66, 0)
    a = Vector((-0.16, B + 0.86))
    b = Vector((2.92, B + 4.62))
    L = (b - a).length
    deg = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
    m = p.mark()
    p.sheet(rect(L, 0.52, L / 2, -0.26), "#ffe08a", t=0.22, mat=WOOD, bevel=0.05)
    n = 21
    for i in range(n):
        x = 0.35 + (L - 0.6) * i / (n - 1)
        h = 0.26 if i % 5 == 0 else 0.14
        p.decal(rect(0.045, h, x, 0.24 - h), INK, PAPER, y=-0.012)
    for i, q in enumerate("1234"):
        p.digits(q, 0.35 + (L - 0.6) * (i * 5 + 2.5) / (n - 1), -0.10, 0.22, -0.014, "#ffe08a")
    p.group(m).turn(-deg, "Y").move(a.x, 0.62, a.y)
    p.bolt(a.x + 0.10, a.y + 0.10, 0.15, 0.60, COPPER)
    # a straw for a ram, a string for a cable
    p.stick((0.72, 0.95, B + 0.66), (1.36, 0.95, B + 2.10), 0.13, ROSE, 8, PLASTIC)
    p.stick((1.36, 0.95, B + 2.10), (1.70, 0.95, B + 2.84), 0.07, LETTER, 8, PLASTIC)
    p.wire([(-0.36, 0.72, B + 1.30), (0.6, 0.72, B + 2.56), (b.x - 0.10, 0.72, b.y + 0.24)], 0.028, LETTER, KNIT, k=4)
    turned(p, [(0.26, 0.50), (0.26, -0.02, "#c98d4a", WOOD), (0.20, -0.02, shade("#c98d4a", 1.2), WOOD), (0, -0.02, LETTER, KNIT)], 14, -0.40, B + 1.18, 0.66)
    turned(p, [(0.17, 0.30), (0.17, -0.05, CHROME, TIN), (0.12, -0.05, shade(CHROME, 0.7), TIN), (0, -0.05, RED, TIN)], 12, b.x - 0.04, b.y + 0.02, 0.56)
    # feet for a firm stand, folded up; a box for the sandwiches
    for x in (-0.62, 3.66):
        p.box(0.26, 0.26, 0.86, CHROME, mat=TIN).move(x, 0.12, 0.94)
        p.box(0.56, 0.5, 0.10, INK, mat=PLASTIC, bottom=True).move(x, 0.12, 0.84)
    p.box(0.95, 0.6, 0.50, AIR, mat=TIN).move(0.62, 0.40, 0.98)
    p.box(0.30, 0.06, 0.10, CHROME, mat=TIN).move(0.62, 0.06, 1.28)
    # tail board
    p.box(0.12, 2.3, 0.62, shade(c, 0.95), mat=CARD).move(3.92, 1.2, B)
    fender(p, -ax, r, 1.06, 2, 178, 0.72, INK, 0.10, -0.22)
    fender(p, ax, r, 0.98, 14, 166, 0.60, INK, 0.09, -0.22)
    headlamp(p, -3.98, 1.42, 0.30, -1, -0.08, long=9.5)
    p.box(0.34, 2.4, 0.34, c, mat=CARD, bottom=True).move(-4.10, 1.1, 0.72)
    hazard(p, -4.27, -3.93, 0.72, 0.34, -0.12, 0.085, INK, c, -1)
    taillamp(p, 4.04, 1.40, 0.14, 0.38, 0.0)
    pipe(p, [(-0.84, 1.0), (-0.80, 1.2), (-0.80, 4.3)], 0.11, y=2.05)
    underglow(p, -1.1, 1.2, "#ff9a2a", 0.42, 0.25)
    return p


# --- 7: the barcode patrol (to the left) ----------------------------------------------------------------------------------------------------------------------
def bf_cop():
    """They only want to know what you cost."""
    p = Piece(507)
    ax, r = 2.15, 0.74
    zb = 0.56
    c = NIGHT
    top = bent([(3.40, 0.62), (3.84, 0.72), (3.90, 1.52), (3.62, 1.92), (1.90, 2.00), (-1.50, 1.98), (-3.36, 1.82), (-3.96, 1.44), (-3.92, 0.76), (-3.50, 0.70)], 0.62, 5)
    body_ = [*arch(-ax, r, 0.94, zb), *arch(ax, r, 0.94, zb), *top]
    floor_(p, -3.3, 3.3, 0.48, 0.32, 2.1, y=0.45)
    pillow(p, tidy(body_), c, 2.5, 0.28, 4, PLASTIC, crown=0.08)
    # two doors, one enormous price label
    lab = [(-1.10, 0.66), (1.08, 0.66), (1.20, 1.90), (-1.24, 1.90)]
    p.sheet(lab, "#f6efe0", t=0.06, mat=PAPER, bevel=0.02).move(0, -0.13, 0)
    rr = random.Random(5)
    x = -0.98
    k = 0
    while x < 0.90:
        w = rr.choice((0.05, 0.05, 0.09, 0.14))
        if x + w < 0.98:
            p.decal(rect(w, 0.80, x + w / 2, 0.98), INK, PAPER, y=-0.145)
        x += w + rr.choice((0.055, 0.055, 0.10))
    p.digits("0110112", -0.02, 0.83, 0.22, -0.145, "#f6efe0")
    groove(p, [(-0.02, 0.62), (0.0, 1.92)], -0.15, 0.04)
    for x in (-0.24, 0.92):
        p.box(0.24, 0.08, 0.07, CHROME, mat=TIN, bottom=True).move(x, -0.18, 1.84)
    p.band([(-3.70, 1.36), (-2.60, 1.62), (-1.30, 1.72)], 0.06, ROSE, -0.10, False)
    p.band([(1.30, 1.72), (2.90, 1.70), (3.70, 1.42)], 0.06, ROSE, -0.10, False)
    p.sheet(star(0.27, 0.12, 5, -1.62, 1.28), "#ffd052", t=0.05, mat=TIN, bevel=0.015).move(0, -0.13, 0)
    # cabin
    cab = [(-1.66, 1.90), (1.98, 1.92), (1.56, 3.02), (1.22, 3.24), (-0.52, 3.26), (-0.88, 3.10)]
    w1 = [(-1.16, 2.04), (0.10, 2.04), (0.10, 3.00), (-0.62, 3.00)]
    w2 = [(0.34, 2.04), (1.62, 2.04), (1.26, 3.00), (0.34, 3.00)]
    pillow(p, cab, "#f6efe0", 2.05, 0.15, 3, PLASTIC, holes=[w1, w2], hole_deep=0.15, hole_col="#4a4560").move(0, 0.26, 0)
    inside(p, [(-1.3, 1.95), (1.7, 1.95), (1.35, 3.1), (-0.7, 3.1)], "#1c1734", 1.65)
    for w in (w1, w2):
        p.sheet(offset(w, -0.10), "#5a62b8", t=0, mat=PAPER).move(-0.04, 1.62, 0.02)
    p.box(0.40, 0.6, 0.7, "#8a7ae0", mat=KNIT).move(0.56, 1.0, 1.92)
    helm(p, -0.72, 2.36, -1, 0.85, LETTER, 0.32)
    # on the roof: two lamps, the scanner's foot, a horn
    p.box(1.10, 1.0, 0.13, "#2a2636", mat=PLASTIC).move(0.76, 1.05, 3.23)
    for x, q in ((0.46, "#ff2464"), (1.08, "#2a6bff")):
        dome(p, x, 0.75, 3.33, 0.24, q, "#c9c6d6")
    p.tube(0.24, 0.12, "#2a2636", 12, mat=PLASTIC).move(-0.26, 0.90, 3.22)
    # the cable, coiled, from the scanner to the boot
    way = bent([(-0.06, 0.90, 3.52), (0.10, 0.36, 3.44), (1.50, 0.34, 3.34), (2.05, 0.34, 2.30), (2.62, 0.55, 1.98)], 0.35, 6)
    run = [0.0]
    for a, b in zip(way, way[1:]):
        run.append(run[-1] + (Vector(b) - Vector(a)).length)
    n = 52
    pts = []
    for i in range(n + 1):
        d = run[-1] * i / n
        k = max(j for j in range(len(way) - 1) if run[j] <= d + 1e-6)
        q = Vector(way[k]).lerp(Vector(way[k + 1]), (d - run[k]) / max(run[k + 1] - run[k], 1e-6))
        w = 0.075 * min(i, n - i, 4) / 4
        pts.append((q.x + math.cos(i * 1.25) * w, q.y - 0.06, q.z + math.sin(i * 1.25) * w))
    p.wire(pts, 0.028, "#2f2b45", PLASTIC, k=4)
    # fins, bumpers, lamps
    fender(p, -ax, r, 0.92, 4, 176, 0.62, shade(c, 1.35), 0.09, -0.20)
    fender(p, ax, r, 0.92, 4, 176, 0.62, shade(c, 1.35), 0.09, -0.20)
    pillow(p, [(2.30, 1.90), (3.96, 1.98), (4.06, 2.24), (3.30, 2.12)], "#f6efe0", 0.3, 0.06, 2, PLASTIC).move(0, 0.05, 0)
    headlamp(p, -3.80, 1.26, 0.27, -1, -0.06, long=9.5)
    taillamp(p, 3.86, 1.40, 0.13, 0.36, -0.04)
    bumper(p, -4.00, 0.72, 2.3, 0.14, s=-1)
    bumper(p, 3.98, 0.72, 2.3, 0.13)
    underglow(p, -1.15, 1.15, "#4f7dff", 0.34, 0.25)
    return p


# --- the one that watches -------------------------------------------------------------------------------------------------------------------------------------
def bf_drone():
    """An eye with propellers. x = 0 is the middle, z = 0 its hook."""
    p = Piece(508)
    c = "#f4efe4"
    # two ice-lolly arms, on each a reel with a propeller
    for s, col in ((-1, RED), (1, AIR)):
        lolly(p, (s * 0.60, 1.02), (s * (ROTOR + 0.06), 1.44), 0.40, "#ffcf7a", 0.10, 0.20, bolt=False)
        lolly(p, (s * 0.70, 0.62), (s * (ROTOR - 0.15), 1.24), 0.20, "#e2a94e", 0.24, 0.14, bolt=False)
        m = p.mark()
        spun(p, [(0, 0), (0.32, 0.0, shade(col, 0.7), PLASTIC), (0.34, 0.12, col, PLASTIC), (0.25, 0.17, col, PLASTIC), (0.25, 0.48, LETTER, PLASTIC), (0.34, 0.53, col, PLASTIC), (0.32, 0.65, shade(col, 1.2), PLASTIC), (0, 0.66, shade(col, 1.2), PLASTIC)], 16)
        p.stick((0, 0, 0.64), (0, 0, 0.92), 0.06, CHROME, 6, TIN)
        p.ball(0.13, CHROME, 8, 5, TIN).move(0, 0, 0.94)
        p.group(m).move(s * ROTOR, 0.18, 1.20)
        p.sheet(circle(0.12, 10, s * ROTOR, 1.06), (REDN, LIME)[s > 0], t=0.05, mat=PULSE, bevel=0).move(0, -0.14, 0)
        p.halo(s * ROTOR, 1.06, 1.0, (REDN, LIME)[s > 0], -0.20, 12, 1.0)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.aux].uv = (0.137, 0.5)
    # the ball, its lid with a peak, its ring
    spun(p, [(0, 0.10), (0.50, 0.16, shade(c, 0.7), PLASTIC), (0.92, 0.52, c, PLASTIC), (1.05, 1.04, c, PLASTIC), (0.96, 1.48, c, PLASTIC), (0.66, 1.86, shade(c, 1.1), PLASTIC), (0.0, 2.02, shade(c, 1.1), PLASTIC)], 22, 0, 0.50, 0, sharp=60)
    p.eye(0.06, 1.04, 0.76, -0.40, "#ffb31e", n=26)
    m = p.mark()
    p.ball(1.03, "#ff4d78", 22, 6, PLASTIC, z1=0.5, squash=0.74)
    p.tube(1.07, 0.10, shade("#ff4d78", 0.75), 22, mat=PLASTIC, open_=True).move(0, 0, -0.04)
    p.group(m).size(1.03, 1.08, 1).turn(18, "X").move(0.0, 0.44, 1.34)
    p.sheet(circle(0.16, 14, 0.30, 0), LETTER, t=0.04, mat=PAPER, bevel=0.012).turn(-28, "X").move(0, -0.66, 1.92)
    p.tube(0.10, 0.20, CHROME, 8, mat=TIN).move(0, 0.4, 2.08)
    airmail(p, (-1.00, 0.42), (-0.62, 0.20), 0.20, -0.02, 1, 0.12)
    # its hook, and the light it lands by
    p.tube(0.22, 0.16, CHROME, 12, mat=TIN).move(0, 0.10, 0.0)
    p.neon([(-0.56, 0.12), (0.56, 0.12)], CYAN, r=0.055, y=-0.12, glow=9)
    # it leans into its flight, that is how it gets anywhere
    p.group((set(), set()))
    return p.turn(6, "Y", (0, 0, 1.0))


# --- for the conveyors: where the parcels come from, what turns under them, where they end up ---------------------------------------------------
def bf_hatch():
    """The packing room at the head of a conveyor. Origin: the beginning of the belt, whose deck lies at z = 1.6. Parcels come out on the right."""
    p = Piece(521)
    W, H, x0 = 9.6, 9.0, -3.7
    K = KRAFT
    p.box(W - 0.2, 5.4, H, shade(K, 0.62), side=shade(K, 0.80)).move(x0, 3.2, -1.3)
    p.sheet(rect(W, H, x0, -1.3), shade(K, 0.98), t=0.5, bevel=0.12).move(0, 0.0, 0)
    for x, z, q in ((-7.3, 0.6, 1.7), (-0.6, 5.9, 1.5)):
        p.decal(shift(rect(q, q, 0, -q / 2), x, z, 1, 41), shade(K, 0.70), CARD, y=-0.02)
    # the hole, with rubber strips that let nobody look in
    e = x0 + W / 2
    p.box(0.10, 3.9, 4.7, "#17131f", side="#17131f", mat=PLASTIC).move(e - 0.05, 2.9, 1.2)
    for i in range(5):
        p.box(0.07, 0.66, 4.6 - 0.12 * (i % 2), "#4a4660", side="#5d5878", mat=PLASTIC).move(e + 0.06, 1.35 + 0.78 * i, 1.32 + 0.12 * (i % 2))
    p.box(0.22, 4.5, 0.34, "#e8604c", side="#e8604c", mat=PLASTIC).move(e + 0.10, 2.9, 5.86)
    # roof and floor
    p.slab(W + 1.2, 6.8, 1.2, K, layers=2).move(x0, -0.9, H - 1.3)
    p.slab(W + 0.8, 6.4, 0.8, K, layers=1).move(x0, -0.7, -2.1)
    # what it says
    p.sheet(rrect(7.4, 2.5, 0.5, x0 - 0.3, 4.3), "#2c3358", t=0.35, mat=PLASTIC, bevel=0.10).move(0, -0.35, 0)
    pulse(word(p, "OUT", "#ffb52a", x0 - 2.0, 5.55, -0.42, wide=3.2, glow=0.06))
    ar = shift([(-1.1, -0.26), (0.35, -0.26), (0.35, -0.72), (1.3, 0.0), (0.35, 0.72), (0.35, 0.26), (-1.1, 0.26)], x0 + 1.75, 5.55)
    p.neon(ar, "#ff2f8e", r=0.11, y=-0.50, closed=True, glow=5)
    # somebody is in there
    p.sheet(rrect(3.7, 3.1, 0.4, x0 - 1.7, 0.15), "#f0dfc0", t=0.30, holes=[rrect(3.0, 2.4, 0.2, x0 - 1.7, 0.50)], mat=PAPER, bevel=0.07).move(0, -0.30, 0)
    p.panel(3.0, 2.4, WINDOW, "#ffa51f", x0 - 1.7, -0.03, 0.50, ((11, 0), (12, 0), (12, 1), (11, 1)))
    p.printed("this_way_up", x0 + 2.4, 1.9, 2.5, -0.03, 90, K)
    # its legs reach the street, wherever that is
    for x, c in ((-7.2, "#e2b26e"), (-0.6, "#cf9c58")):
        p.sheet(rrect(1.2, 25.0, 0.55, x, -26.6), c, t=0.3, mat=WOOD, bevel=0.07, turned=True).move(0, 1.6, 0)
    for z0, z1 in ((-25.0, -14.0), (-14.0, -3.2)):
        for s in (-1, 1):
            a, b = Vector((-3.9 - s * 3.2, z0)), Vector((-3.9 + s * 3.2, z1))
            L = (b - a).length
            m = p.mark()
            p.sheet(rrect(L, 0.8, 0.38, 0, -0.4), "#cf9c58" if s < 0 else "#b98548", t=0.3, mat=WOOD, bevel=0.07)
            p.group(m).turn(-math.degrees(math.atan2(b.y - a.y, b.x - a.x)), "Y").move((a.x + b.x) / 2, 2.0 + 0.2 * s, (a.y + b.y) / 2)
    return p


def bf_roller():
    """A bottle cap with a star on it, 0.5 in radius: the conveyor runs on them. Hub at the origin."""
    p = Piece(522)
    c = "#f7c52e"
    p.sheet(crimp(0.50, 15), c, t=0.14, mat=PLASTIC, bevel=0.045).move(0, -0.14, 0)
    p.sheet(circle(0.36, 16), shade(c, 1.2), t=0.04, mat=PLASTIC, bevel=0.02).move(0, -0.18, 0)
    p.decal(star(0.28, 0.12), RED, PAPER, y=-0.20)
    return p


def bf_foam():
    """Packing peanuts, 14 m of them. Origin: the middle of the front rim of the box they fill."""
    p = Piece(523)
    r = random.Random(12)
    cols = ("#ffd2bb", "#ffb9c6", "#c9ecd9", "#f3e2c4", "#ffdccb")
    k = 0
    for row in range(4):
        n = 11 - row % 2
        for i in range(n):
            x = -7.2 + 14.4 * (i + 0.5) / n + r.uniform(-0.3, 0.3)
            q = r.uniform(0.62, 0.95)
            p.ball(q, cols[(k * 3 + row) % 5], 7, 4, PAPER, squash=0.8).turn(r.uniform(-30, 30), "Y").move(x, 1.1 + 1.75 * row + r.uniform(-0.3, 0.3), 0.10 + 0.22 * row + r.uniform(-0.15, 0.25))
            k += 1
    return p


def bf_tub():
    """Where the conveyor ends: a box with its lid open, 17 m wide, 9 high, ready for anything. Stands on the street."""
    p = Piece(525)
    W, H, D = 17.0, 9.0, 8.6
    K = KRAFT
    p.sheet(rect(W, H), K, t=0.7, bevel=0.14)
    for s in (-1, 1):
        p.box(0.7, D - 0.7, H, shade(K, 0.62), side=shade(K, 0.82), top=CORE).move(s * (W / 2 - 0.35), 0.7 + (D - 0.7) / 2, 0)
    p.box(W, 0.7, H + 0.4, shade(K, 0.8), top=CORE).move(0, D, 0)                      # the far wall, a little higher
    p.box(W - 1.4, D - 1.4, 0.4, shade(K, 0.45)).move(0, D / 2, H - 1.4)                # as deep as one ever sees
    for x, z, q in ((-6.6, 1.5, 2.0), (6.3, 6.3, 2.3)):
        p.decal(shift(rect(q, q, 0, -q / 2), x, z, 1, 48), shade(K, 0.70), CARD, y=-0.02)
    # flaps: left and right stand open, the one in front hangs down over the edge
    for s in (-1, 1):
        m = p.mark()
        p.slab(4.8, D, 0.75, K, layers=1, joints=False, frame=0.07)
        p.group(m).move(s * 2.4, 0, -0.75).turn(-s * 40, "Y").move(s * (W / 2 - 0.1), 0, H)
    m = p.mark()
    p.sheet(rect(W * 0.95, 3.5, 0, -3.5), shade(K, 1.07), t=0.45, bevel=0.10)
    p.printed("handle", 3.6, -1.75, 1.7, -0.03, 0, K)
    p.decal(rect(W * 0.95, 0.18, 0, -0.30), shade(K, 0.78), CARD, y=-0.015)
    p.group(m).turn(-13, "X").move(0, -0.52, H + 0.02)
    p.box(W * 0.95, 1.0, 0.10, shade(K, 1.12), top=shade(K, 1.15)).move(0, 0.05, H - 0.02)
    # its sign answers the one at the other end
    p.sheet(rrect(6.4, 2.6, 0.5, -4.2, 5.75), "#2c3358", t=0.35, mat=PLASTIC, bevel=0.10).move(0, -1.65, 0)
    pulse(word(p, "IN", "#ffb52a", -5.6, 7.05, -1.72, wide=2.2, glow=0.06))
    ar = shift([(-1.0, -0.26), (0.30, -0.26), (0.30, -0.70), (1.15, 0.0), (0.30, 0.70), (0.30, 0.26), (-1.0, 0.26)], -2.6, 7.05, 1, -90)
    p.neon(ar, "#19e3ff", r=0.11, y=-1.80, closed=True, glow=5)
    p.printed("ship_label", -4.0, 2.8, 3.6, -0.03, -3, K)
    p.printed("postmark", 0.9, 2.6, 2.2, -0.03, -8, K)
    p.printed("this_way_up", 6.2, 2.7, 3.2, -0.03, 3, K)
    # the warm light in it
    p.neon([(-7.4, H + 0.55), (7.4, H + 0.55)], AMBER, r=0.13, y=D - 0.5, glow=9)
    p.halo(0, H + 0.4, 7.0, AMBER, 5.0, 20, 0.5)
    return p


def bf_step():
    """One step of board, 20 m wide, 0.8 high. Laid under a house wherever the street dips away from it. Origin: middle of its upper front edge."""
    p = Piece(524)
    p.slab(20.0, 10.5, 0.8, KRAFT, layers=2, frame=0.07).move(0, 0, -0.8)
    return p


NEON_POWER = 14.0
PROPS = [
    ("bf_shade", bf_shade, 0.4), ("bf_w_tape", bf_w_tape, 1.3), ("bf_w_cap", bf_w_cap, 1.3), ("bf_w_pan", bf_w_pan, 1.3), ("bf_w_button", bf_w_button, 1.3), ("bf_w_board", bf_w_board, 1.3),
    ("bf_postie", bf_postie, 1.4), ("bf_quiff", bf_quiff, 1.4), ("bf_hen", bf_hen, 1.4), ("bf_ace", bf_ace, 1.4), ("bf_peg", bf_peg, 1.3), ("bf_bag", bf_bag, 1.3), ("bf_stamp", bf_stamp, 1.3),
    ("bf_box_b", bf_box_b, 1.2), ("bf_box_c", bf_box_c, 1.2), ("bf_peep", bf_peep, 1.2), ("bf_tag", bf_tag, 1.0), ("bf_flag", bf_flag, 0.9), ("bf_whip", bf_whip, 0.8), ("bf_brake", bf_brake, 0.3),
    ("bf_roll", bf_roll, 1.3), ("bf_loose", bf_loose, 1.0), ("bf_egg_a", bf_egg_a, 1.3), ("bf_egg_b", bf_egg_b, 1.3), ("bf_chick", bf_chick, 1.3), ("bf_whisk", bf_whisk, 0.8),
    ("bf_scarf", bf_scarf, 1.0), ("bf_pennant", bf_pennant, 0.8), ("bf_can", bf_can, 1.0), ("bf_match", bf_match, 1.0),
    ("bf_chair", bf_chair, 1.3), ("bf_lamp", bf_lamp, 1.0), ("bf_stool", bf_stool, 1.0), ("bf_plant", bf_plant, 1.0),
    ("bf_load", bf_load, 1.3), ("bf_cones", bf_cones, 1.0), ("bf_beacon", bf_beacon, 0.3), ("bf_blue", bf_blue, 0.3), ("bf_pink", bf_pink, 0.3), ("bf_scanner", bf_scanner, 1.2), ("bf_tree", bf_tree, 0.8),
    ("bf_parcel", bf_parcel, 1.3), ("bf_spin_a", bf_spin_a, 0.3), ("bf_spin_b", bf_spin_b, 0.3),
    ("bf_hatch", bf_hatch, 0.9), ("bf_roller", bf_roller, 1.0), ("bf_foam", bf_foam, 0.7), ("bf_tub", bf_tub, 0.8), ("bf_step", bf_step, 0.6),
    ("bf_post", bf_post, 1.5), ("bf_cart", bf_cart, 1.3), ("bf_tape", bf_tape, 1.4), ("bf_eggs", bf_eggs, 1.4), ("bf_soap", bf_soap, 1.5), ("bf_move", bf_move, 1.4), ("bf_lift", bf_lift, 1.4), ("bf_cop", bf_cop, 1.4), ("bf_drone", bf_drone, 1.5),
]
BODIES = ("bf_tub", "bf_post", "bf_cart", "bf_tape", "bf_eggs", "bf_soap", "bf_move", "bf_lift", "bf_cop")
AIRBORNE = tuple(q[0] for q in PROPS if q[0] not in BODIES)


def shades(*axles):
    """Under every axle the shadow it drags along. axles: radius, first and second axle."""
    return [("bf_shade", (0.0, 1.15, 0.075 - r), "rod", dict(rr=0.0, axle=i)) for i, r in enumerate(axles)]



RIGS = {
    # to the right: the near lane
    "post": dict(body="bf_post", nose=4.55, tail=-4.55, high=4.5, axles=[(-2.55, 0.92), (2.55, 0.92)], wheels="bf_w_tape", track=(0.08, 2.30),
                 hz=1.5, damp=0.26, cg=1.5, pull=1.75, top=1.0, belly=0.56, belly_nose=0.70, belly_tail=0.62, puff=(-4.55, 0.3, 0.72),
                 parts=shades(0.92, 0.92) + [("bf_postie", (2.30, 0.98, 2.34), "bob", dict(hz=1.45, damp=0.15, far=0.16, lean=1.5, nod=0.05)),
                        ("bf_box_b", (-2.40, 0.42, 5.28), "bob", dict(hz=1.35, damp=0.12, far=0.16, lean=0.5)),
                        ("bf_box_c", (-2.34, 0.55, 6.10), "bob", dict(hz=1.10, damp=0.11, far=0.30, lean=0.6)),
                        ("bf_peep", (-0.36, 0.80, 4.36), "peep", dict(up=0.72, off=0.4)),
                        ("bf_tag", (-4.10, -0.16, 3.40), "hang", dict(len=0.7, damp=2.4, wind=0.10)),
                        ("bf_flag", (1.05, 1.9, 4.30), "whip", dict(hz=1.5, damp=0.07, len=1.5, wind=0.018)),
                        ("bf_brake", (-4.22, -0.10, 1.69), "brake")]),
    "cart": dict(body="bf_cart", nose=2.05, tail=-2.05, high=3.2, axles=[(-1.0, 0.70), (1.0, 0.70)], wheels="bf_w_button", track=(0.06, 2.15),
                 hz=1.9, damp=0.18, cg=1.4, pull=6.0, belly=0.58,
                 parts=shades(0.70, 0.70) + [("bf_match", (-1.22, 0.62, 2.05), "whip", dict(hz=0.98, damp=0.045, len=1.7, wind=0.002)), ("bf_match", (-0.74, 1.35, 2.20), "whip", dict(hz=1.14, damp=0.045, len=1.7, wind=0.002)),
                         ("bf_match", (-0.26, 0.55, 2.12), "whip", dict(hz=0.90, damp=0.045, len=1.7, wind=0.002)), ("bf_match", (0.28, 1.30, 2.24), "whip", dict(hz=1.08, damp=0.045, len=1.7, wind=0.002)),
                         ("bf_match", (0.72, 0.60, 2.02), "whip", dict(hz=0.94, damp=0.045, len=1.7, wind=0.002)), ("bf_match", (1.22, 1.20, 2.16), "whip", dict(hz=1.20, damp=0.045, len=1.7, wind=0.002))]),
    "tape": dict(body="bf_tape", nose=4.60, tail=-4.05, high=3.4, axles=[(-2.50, 0.92), (2.50, 0.74)], wheels=["bf_w_tape", "bf_w_cap"], track=(0.0, 2.55),
                 hz=1.95, damp=0.22, cg=0.8, pull=2.9, top=1.14, belly=0.48, belly_nose=0.80, belly_tail=0.70, puff=(-1.45, 0.12, 0.66),
                 parts=shades(0.92, 0.74) + [("bf_roll", (-1.28, 0.52, 2.24), "spin", dict(gear=0.112)),
                        ("bf_loose", (-2.30, 0.18, 3.02), "whip", dict(hz=1.3, damp=0.26, len=1.9, dir=228.0, wind=0.29)),
                        ("bf_quiff", (0.54, 1.05, 1.56), "bob", dict(hz=1.55, damp=0.15, far=0.16, lean=1.7, nod=0.08)),
                        ("bf_whip", (-3.62, 1.7, 2.38), "whip", dict(hz=1.25, damp=0.05, len=1.2, wind=0.014)),
                        ("bf_brake", (-3.88, 0.22, 1.93), "brake")]),
    "eggs": dict(body="bf_eggs", nose=4.50, tail=-4.62, high=4.8, axles=[(-2.65, 0.84), (2.65, 0.84)], wheels="bf_w_pan", track=(0.10, 2.40),
                 hz=1.35, damp=0.24, cg=1.6, pull=1.5, top=0.94, belly=0.58, belly_nose=0.72, belly_tail=0.72,
                 parts=shades(0.84, 0.84) + [("bf_egg_b", (EGGS[0] + 0.67, 1.95, 1.98), "bob", dict(hz=1.12, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_egg_a", (EGGS[1] + 0.67, 1.95, 1.98), "bob", dict(hz=1.26, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_egg_a", (EGGS[2] + 0.67, 1.95, 1.98), "bob", dict(hz=1.18, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_egg_b", (EGGS[3] + 0.67, 1.95, 1.98), "bob", dict(hz=1.32, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_egg_a", (EGGS[0], 1.0, 1.72), "bob", dict(hz=1.16, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_egg_b", (EGGS[1], 1.0, 1.72), "bob", dict(hz=1.30, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_chick", (EGGS[2], 1.0, 1.72), "peep", dict(up=0.62, off=1.0)),
                        ("bf_egg_b", (EGGS[3], 1.0, 1.72), "bob", dict(hz=1.10, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_egg_a", (EGGS[4], 1.0, 1.72), "bob", dict(hz=1.24, damp=0.09, far=0.17, lean=1.9)),
                        ("bf_hen", (3.05, 1.25, 2.30), "bob", dict(hz=1.35, damp=0.15, far=0.18, lean=1.4, nod=0.08)),
                        ("bf_whisk", (-4.05, 2.6, 5.10), "whip", dict(hz=1.1, damp=0.05, len=1.4, wind=0.010)),
                        ("bf_brake", (-4.36, 0.47, 1.65), "brake")]),
    "soap": dict(body="bf_soap", nose=2.62, tail=-3.05, high=2.3, axles=[(-1.62, 0.70), (1.62, 0.70)], wheels="bf_w_button", track=(0.05, 1.95),
                 hz=2.4, damp=0.20, cg=0.8, pull=2.3, top=1.22, belly=0.60, belly_nose=0.80, belly_tail=1.0, puff=(0.55, 0.0, 1.2),
                 parts=shades(0.70, 0.70) + [("bf_ace", (-0.36, 0.86, 1.74), "bob", dict(hz=1.60, damp=0.14, far=0.17, lean=2.0, nod=0.07)),
                        ("bf_scarf", (-0.74, 0.42, 1.88), "whip", dict(hz=1.35, damp=0.26, len=1.0, dir=238.0, wind=0.22)),
                        ("bf_scarf", (-0.72, 0.62, 1.92), "whip", dict(hz=1.60, damp=0.24, len=0.8, dir=238.0, wind=0.17)),
                        ("bf_pennant", (-1.70, 1.4, 1.86), "whip", dict(hz=1.6, damp=0.06, len=1.1, wind=0.018)),
                        ("bf_can", (-2.62, 0.60, 1.10), "hang", dict(len=0.6, damp=2.0, wind=0.35)),
                        ("bf_brake", (-2.28, 0.18, 1.44), "brake")]),
    # to the left: the far lane
    "move": dict(body="bf_move", nose=4.75, tail=-4.78, high=5.2, axles=[(-2.75, 0.88), (2.75, 0.88)], wheels="bf_w_board", track=(0.10, 2.40),
                 hz=1.15, damp=0.22, cg=2.3, pull=1.25, top=0.92, belly=0.58, belly_nose=0.60, belly_tail=0.70, puff=(4.80, 0.4, 0.72),
                 parts=shades(0.88, 0.88) + [("bf_peg", (-2.62, 0.98, 1.94), "bob", dict(hz=1.40, damp=0.15, far=0.16, lean=1.4, nod=0.05)),
                        ("bf_chair", (1.44, 0.30, 3.78), "bob", dict(hz=1.15, damp=0.12, far=0.26, lean=0.40)),
                        ("bf_lamp", (3.52, 0.62, 2.24), "whip", dict(hz=0.64, damp=0.08, len=2.6, wind=0.004)),
                        ("bf_plant", (-0.42, 0.85, 5.24), "whip", dict(hz=1.6, damp=0.12, len=1.2, wind=0.010)),
                        ("bf_stool", (4.46, -0.10, 3.94), "hang", dict(len=1.0, damp=1.7, wind=0.10)),
                        ("bf_brake", (4.52, -0.06, 1.56), "brake")]),
    "lift": dict(body="bf_lift", nose=4.15, tail=-4.32, high=4.0, axles=[(-2.30, 0.88), (2.30, 0.88)], wheels="bf_w_board", track=(0.10, 2.40),
                 hz=1.45, damp=0.26, cg=1.6, pull=1.55, top=0.98, belly=0.58, belly_nose=0.70, belly_tail=0.70, puff=(-0.80, 2.3, 4.5), chimney=True,
                 parts=shades(0.88, 0.88) + [("bf_bag", (-2.26, 1.0, 1.92), "bob", dict(hz=1.45, damp=0.15, far=0.16, lean=1.4, nod=0.05)),
                        ("bf_load", (2.88, 0.62, 6.70), "hang", dict(len=1.9, damp=1.7, wind=0.06)),
                        ("bf_cones", (1.60, 1.5, 2.24), "bob", dict(hz=1.25, damp=0.12, far=0.12, lean=1.8)),
                        ("bf_beacon", (-2.90, 0.70, 3.78), "beacon", dict(hz=1.1)),
                        ("bf_whip", (-1.20, 2.0, 3.46), "whip", dict(hz=1.2, damp=0.05, len=1.2, wind=0.012)),
                        ("bf_brake", (4.04, -0.06, 1.58), "brake")]),
    "cop": dict(body="bf_cop", nose=4.12, tail=-4.14, high=3.3, axles=[(-2.15, 0.74), (2.15, 0.74)], wheels="bf_w_cap", track=(0.12, 2.20),
                hz=1.75, damp=0.22, cg=0.9, pull=2.6, top=1.10, belly=0.48, belly_nose=0.52, belly_tail=0.52, puff=(4.05, 0.6, 0.55),
                parts=shades(0.74, 0.74) + [("bf_stamp", (-0.20, 1.0, 1.90), "bob", dict(hz=1.50, damp=0.15, far=0.14, lean=1.5, nod=0.05)),
                       ("bf_scanner", (-0.26, 0.80, 3.30), "wag", dict(amp=0.12, hz=0.32, mid=0.27)),
                       ("bf_pink", (0.46, 0.75, 3.65), "beacon", dict(hz=1.7)),
                       ("bf_blue", (1.08, 0.75, 3.65), "beacon", dict(hz=1.35)),
                       ("bf_tree", (-0.70, 0.55, 2.96), "hang", dict(len=0.4, damp=2.4)),
                       ("bf_whip", (3.20, 1.8, 1.92), "whip", dict(hz=1.25, damp=0.05, len=1.2, wind=0.014)),
                       ("bf_brake", (3.86, -0.10, 1.58), "brake")]),
    # in the air
    "drone": dict(body="bf_drone", nose=3.4, tail=-3.4, high=2.1, axles=[(-1.72, 0.3), (1.72, 0.3)], wheels="", track=(0.0,), floats=True,
                  hz=0.7, damp=0.30, cg=0.35, pull=2.0,
                  parts=[("bf_parcel", (-0.10, 0.10, 0.02), "hang", dict(len=2.1, damp=0.55, wind=0.5)),
                         ("bf_spin_a", (0.11, 0.10, 2.14), "beacon", dict(hz=8.3)), ("bf_spin_b", (0.11, 0.08, 2.15), "beacon", dict(hz=11.7)),
                         ("bf_whip", (0.12, 0.55, 2.10), "whip", dict(hz=1.3, damp=0.06, len=1.2, wind=0.016))]),
}
