"""World 4, vehicles: what is afloat off Cellophane Harbour tonight. A tug cut from a milk carton with a real funnel and an egg box in
tow, a sardine tin in a hurry, a duck that is pedalled, the snail mail, a ship that is nothing but matches, Ferry 7 (a plimsoll, size
seven, sinks slightly), a teapot under steam, and overhead a rubber glove full of warm air and whatever the gulls got hold of.

z = 0 is the water line. The ones close by are built facing right, the big ones further out facing left. Whoever goes right shows us
a green lamp, whoever goes left a red one: it is the law."""
from wheels import *
import harbour as H
from harbour import DRIFT, NIGHT, CORAL, AQUA, SNOW, LILAC, HOME

RED_, GOLD_, MILK, SKY_ = "#d23a2c", "#f3b32b", "#efeadb", "#2c66c8"
STARBOARD, PORT = "#35ff8f", "#ff3a2e"
ROPE = "#d8c79e"


# --- the boatyard ----------------------------------------------------------------------------------------------------------------
def lerp(a, b, t):
    return a + (b - a) * t


def skin(p, rings, paint, mat=PLASTIC, core=None, closed=False, soft=True, scale=1.0, axes="xz", out=True):
    """A hide drawn over rings of points. paint: a colour or a function (i along, j round) -> colour or (colour, material).
    core(i): a point inside ring i, so that the hide knows its right side; out=False turns it inside out."""
    before = p._begin()
    rows = [[p.bm.verts.new(q) for q in r] for r in rings]
    n = len(rings[0])
    mid = [Vector(core(i)) if core else sum((v.co for v in r), Vector()) / n for i, r in enumerate(rows)]
    heap = {}
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        c = (mid[i] + mid[i + 1]) / 2
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            vs = []
            for v in (a[j], a[k], b[k], b[j]):
                if not any((v.co - w.co).length < 1e-5 for w in vs):
                    vs.append(v)
            if len(vs) < 3:
                continue
            f = p.bm.faces.new(vs)
            f.normal_update()
            if (f.normal.dot(f.calc_center_median() - c) < 0) == out:
                f.normal_flip()
            f.smooth = soft
            q = paint(i, j) if callable(paint) else paint
            if q is None:                                            # a gap, for something with a window in it
                p.bm.faces.remove(f)
                continue
            heap.setdefault(q if isinstance(q, tuple) else (q, mat), []).append(f)
    for (col, m), fs in heap.items():
        p._paint(fs, col, m, scale, axes)
    for r in rows:
        for v in [v for v in r if not v.link_faces]:
            p.bm.verts.remove(v)
    return p._end(before)


def crisp(p, deg=34):
    """Folds stay folds: every edge sharper than this keeps its line. Once, when a piece is done."""
    p.bm.normal_update()
    for e in p.bm.edges:
        if len(e.link_faces) == 2 and (e.link_faces[0].smooth or e.link_faces[1].smooth) and e.calc_face_angle(0.0) > math.radians(deg):
            e.smooth = False
    return p


class Hull:
    """The side of a boat. st: stations from left to right, (x, half width at the rail, rail, half width at the water, half width at
    the keel, keel); c: its middle line. soft: a curve through the stations, otherwise folds."""
    def __init__(self, c, st, flare=1.4, belly=2.0, soft=True):
        self.c, self.st, self.flare, self.belly, self.soft = c, st, flare, belly, soft
        self.x0, self.x1 = st[0][0], st[-1][0]

    def at(self, x):
        s = self.st
        if x <= s[0][0]:
            return s[0][1:]
        if x >= s[-1][0]:
            return s[-1][1:]
        i = next(k for k in range(len(s) - 1) if x <= s[k + 1][0])
        a, b = s[i], s[i + 1]
        h = b[0] - a[0]
        t = (x - a[0]) / h
        out = []
        for k in range(1, 6):
            if not self.soft:
                out.append(lerp(a[k], b[k], t))
                continue
            d = (b[k] - a[k]) / h
            m0 = d if i == 0 else 0.5 * (d + (a[k] - s[i - 1][k]) / (a[0] - s[i - 1][0]))
            m1 = d if i + 2 >= len(s) else 0.5 * (d + (s[i + 2][k] - b[k]) / (s[i + 2][0] - b[0]))
            t2, t3 = t * t, t * t * t
            out.append((2 * t3 - 3 * t2 + 1) * a[k] + (t3 - 2 * t2 + t) * h * m0 + (3 * t2 - 2 * t3) * b[k] + (t3 - t2) * h * m1)
        return out

    def y(self, x, z):
        """The near side of the hull at a place seen from the front."""
        wr, zr, ww, wk, zk = self.at(x)
        if z >= 0:
            w = ww + (wr - ww) * max(0.0, min(1.2, z / max(zr, 0.05))) ** self.flare
        else:
            w = ww - (ww - wk) * min(1.0, z / min(zk, -0.05)) ** self.belly
        return self.c - w

    def rail(self, x):
        return self.at(x)[1]

    def build(self, p, xs, paint, mat=PLASTIC, boot=0.22, fr=(1.0, 0.72, 0.4, 0.0), low=2, ends=(True, True), scale=1.0, at=None):
        """The skin. paint(i, j): j counts the rows from the rail down, the last `low` of them are under the paint line.
        at: heights of the rows between rail and paint line in metres, where fr would let them follow the rail."""
        rings = []
        for x in xs:
            zr, zk = self.at(x)[1], self.at(x)[4]
            if at:
                zs = [zr] + [max(min(q, zr), zk) for q in at] + [max(min(boot, zr), zk)]
                zs += [max(min(boot, zr), zk) + (zk - max(min(boot, zr), zk)) * (j + 1) / low for j in range(low)]
            else:
                zs = [boot + f * (zr - boot) for f in fr] + [boot + (zk - boot) * (j + 1) / low for j in range(low)]
            rings.append([(x, self.y(x, z), z) for z in zs])
        m = p.mark()
        skin(p, rings, paint, mat, core=lambda i: (xs[i], self.c + 0.4, 0.3), scale=scale)
        for e, s in ((0, -1), (-1, 1)):                              # transom, stem
            if ends[e]:
                a = rings[e]
                b = [(q[0], 2 * self.c - q[1], q[2]) for q in a]
                skin(p, [a, b], lambda i, j: paint(0 if e == 0 else len(xs) - 2, j), mat, core=lambda i: (xs[e] - s, self.c, 0.3), axes="yz", soft=False)
        return p.group(m)

    def line(self, xs, up=0.0, out=0.0, far=False, z=None):
        """Points along the rail, or along a height z."""
        pts = []
        for x in xs:
            q = self.rail(x) + up if z is None else z
            y = self.y(x, min(q, self.rail(x))) - out
            pts.append((x, 2 * self.c - y if far else y, q))
        return pts

    def deck(self, p, xs, z, color=DRIFT, t=0.07, mat=WOOD, scale=0.8, inner=None):
        """The deck, and the inside of the far bulwark above it. z: a height or a function of x."""
        zf = z if callable(z) else (lambda x: z)
        m = p.mark()
        a = [[(x, self.c - self.at(x)[0] + t, zf(x)), (x, self.c + self.at(x)[0] - t, zf(x))] for x in xs]
        skin(p, a, color, mat, core=lambda i: (xs[i], self.c, -5), axes="xy", soft=False, scale=scale)
        b = [[(x, self.c + self.at(x)[0] - t, zf(x)), (x, self.c + self.at(x)[0] - t, self.rail(x))] for x in xs]
        skin(p, b, inner or shade(DRIFT, 0.7), PAPER, core=lambda i: (xs[i], self.c + 9, 0.5), soft=True)
        return p.group(m)

    def lay(self, p, eps=0.02):
        """Presses what was just added (flat, at y = 0) onto the hull."""
        return p.warp(lambda x, y, z: (x, self.y(x, z) + y - eps, z))

    def printed(self, p, name, x, z, h, on, deg=0.0, eps=0.03, n=4, w=None):
        """Something from the sheet of scraps, following the curve of the hull."""
        u0, v0, u1, v1, asp = DECALS[name]
        w = h * asp if w is None else w
        m = p.mark()
        for i in range(n):
            a, b = i / n, (i + 1) / n
            p._quad(((a - 0.5) * w, 0, -h / 2), ((b - a) * w, 0, 0), (0, 0, h), on, PRINT, uv=((lerp(u0, u1, a), v0), (lerp(u0, u1, b), v0), (lerp(u0, u1, b), v1), (lerp(u0, u1, a), v1)))
        p.group(m)
        if deg:
            p.turn(-deg, "Y")
        p.move(x, 0, z)
        return self.lay(p, eps)

    def text(self, p, body, size, color, x, z, font="SairaStencilOne-Regular", deg=0.0, eps=0.03, mat=PAPER, res=1):
        p.text(body, size, color, 0.0, font, 0, 0, 0, res, mat)
        for f in {f for v in p.last for f in v.link_faces}:
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
        if deg:
            p.turn(-deg, "Y")
        p.move(x, 0, z)
        return self.lay(p, eps)


def steps(a, b, n):
    return [lerp(a, b, i / n) for i in range(n + 1)]


def hoop(p, x, y, z, R, r, c1, c2=None, n=14, k=6, mat=PLASTIC, per=1):
    """A ring facing us: tyre, lifebelt."""
    q = [(x + math.cos(math.tau * i / n) * R, y, z + math.sin(math.tau * i / n) * R) for i in range(n)]
    return H.pipe(p, q, r, c1, mat, k, True, paint=(lambda i, j: c1 if (i // per) % 2 else c2) if c2 else None)


def belt(p, x, y, z, r=0.42):
    """A lifebelt."""
    return hoop(p, x, y, z, r * 0.76, r * 0.25, CORAL, "#f4f0e4", 16, 6, per=2)


def cabin(p, x0, x1, y0, y1, z0, z1, col, holes, mat=PAPER, t=0.12, inner="#7a4f33", side=None, bulb=HOME, r=0.11, front=True):
    """A deckhouse with real windows: a front with holes, two side walls, a warm room with a bulb under its ceiling."""
    m = p.mark()
    w, d, h = x1 - x0, y1 - y0 - t, z1 - z0
    sc = side or shade(col, 0.88)
    if front:
        p.sheet([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], col, t=t, mat=mat, holes=holes, bevel=0.035, side_mat=mat).move(0, y0, 0)
    p._quad((x1, y0 + t, z0), (0, d, 0), (0, 0, h), sc, mat)
    p._quad((x0, y1, z0), (0, -d, 0), (0, 0, h), sc, mat)
    p._quad((x0, y1 - 0.03, z0), (w, 0, 0), (0, 0, h), inner, PAPER)
    p._quad((x0 + 0.02, y0 + t, z0), (0, d, 0), (0, 0, h), shade(inner, 0.85), PAPER)
    p._quad((x1 - 0.02, y1, z0), (0, -d, 0), (0, 0, h), shade(inner, 0.85), PAPER)
    if bulb:
        q = (x0 + x1) / 2
        p.ball(r, bulb, 7, 4, NEON).move(q, y0 + t + d * 0.55, z1 - 0.28)
        p.stick((q, y0 + t + d * 0.55, z1 - 0.2), (q, y0 + t + d * 0.55, z1), 0.02, NIGHT, 3, PLASTIC)
        p.halo(q, z1 - 0.28, r * 6, bulb, y0 + t + d * 0.45, 12, 0.7, 0.137)
    return p.group(m)


def glim(p, x, y, z, r, color, glow=5.0, socket=NIGHT, power=1.0):
    """A small lamp: socket, bulb, its light. Never flickers: somebody checks them."""
    m = p.mark()
    if socket:
        p.tube(r * 1.05, r * 0.8, socket, 7, mat=PLASTIC).move(x, y, z - r * 1.5)
    p.ball(r, color, 8, 5, NEON, squash=1.1).move(x, y, z)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(x, z, r * glow, color, y - r, 12, power, 0.137)
    return p.group(m)


def looks(p, r, z, y, iris, x=0.0, gap=0.42, size=0.40, s=1, n=13, tilt=0.0):
    """Two eyes of different size, a little ahead of the middle."""
    for q, k in ((s * gap, 1.0), (-s * gap * 1.05, 0.84)):
        p.eye(x + s * r * 0.10 + q * r, z + (0.0 if k == 1.0 else r * 0.05) + tilt * q * r, r * size * k, y + (0.0 if k == 1.0 else 0.02), iris, n=n)
    return p


def skipper(p, z, r, top="#f4f0e6", band=NIGHT, s=1, badge=True, tilt=0.0, y=0.0, x=0.0):
    """A captain's cap for a head of radius r, sitting on z."""
    m = p.mark()
    spun(p, [(r * 0.98, 0.0), (r * 1.0, r * 0.34, band, PAPER), (r * 1.28, r * 0.62, top, PAPER), (r * 1.20, r * 0.80, shade(top, 1.1), PAPER), (0, r * 0.92, top, PAPER)], 14)
    q = [(math.cos(math.radians(a)) * r * 1.02, math.sin(math.radians(a)) * r * 1.02) for a in range(-80, 81, 20)]
    o = [(s * (q_[0] * 1.45 + 0.02 * r), q_[1] * 1.04) for q_ in q]
    a = [p.bm.verts.new((s * q_[0], q_[1], r * 0.06)) for q_ in q]
    b = [p.bm.verts.new((o_[0], o_[1], -r * 0.16)) for o_ in o]
    fs = []
    for i in range(len(q) - 1):
        f = p.bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
        fs.append(f)
    p._paint(fs, "#2a2f4c", PLASTIC)
    if badge:
        p.ball(r * 0.17, GOLD_, 6, 3, TIN, z1=0.5).turn(90, "X").move(s * r * 0.42, -r * 0.95, r * 0.36)
    p.group(m)
    if tilt:
        p.turn(tilt, "Y")
    return p.move(x, y, z)


def rope(p, pts, r=0.045, color=ROPE, k=4):
    return p.wire(pts, r, color, PAPER, k=k)


def everything(p):
    """Takes hold of the whole piece."""
    p.last, p.glast = list(p.bm.verts), list(p.gm.verts)
    return p


# --- loose parts everybody uses --------------------------------------------------------------------------------------------------
def hv_fender():
    """A tyre on a rope. Joint where the rope is tied, middle of the tyre 0.62 below."""
    p = Piece(701)
    rope(p, [(0, 0, 0), (0, 0, -0.30)], 0.03)
    hoop(p, 0, 0, -0.64, 0.30, 0.135, "#33313f", "#262430", 16, 6)
    return p


def hv_mast():
    """A straw with a white lamp and a pennant. Joint at its foot."""
    p = Piece(702)
    p.tube(0.10, 0.14, NIGHT, 7, mat=PLASTIC)
    H.straw(p, (0, 0, 0.1), (0, 0, 1.9), 0.05, CORAL, k=6)
    glim(p, 0, 0, 2.06, 0.10, SNOW, 6.0)
    p.sheet([(0.0, 0.0), (0.0, -0.44), (-0.95, -0.20)], GOLD_, t=0, mat=PAPER).move(-0.05, -0.02, 1.80)
    p.sheet([(-0.10, -0.10), (-0.10, -0.32), (-0.50, -0.205)], RED_, t=0, mat=PAPER).move(-0.05, -0.035, 1.80)
    return p


def hv_lantern():
    """A jam-jar lantern on a hook. Joint at the hook."""
    p = Piece(703)
    p.wire([(0, 0, 0), (0.07, 0, -0.06), (0, 0, -0.14)], 0.02, STEEL, TIN, k=4)
    p.wire([(-0.15, 0, -0.32), (-0.10, 0, -0.18), (0, 0, -0.13), (0.10, 0, -0.18), (0.15, 0, -0.32)], 0.018, STEEL, TIN, k=4)
    spun(p, [(0.0, -0.80), (0.19, -0.80, BRASS, TIN), (0.20, -0.74, BRASS, TIN), (0.15, -0.72, shade(BRASS, 0.7), TIN)], 9)
    p.ball(0.155, "#ffd08a", 9, 5, NEON, squash=1.35).move(0, 0, -0.56)
    spun(p, [(0.15, -0.40), (0.21, -0.38, shade(BRASS, 0.8), TIN), (0.17, -0.31, BRASS, TIN), (0, -0.28, shade(BRASS, 1.2), TIN)], 9)
    p.halo(0, -0.56, 1.0, "#ffb45e", -0.22, 14, 0.85, 0.137)
    return p


# --- 1. S.S. Carton, a tug with a real funnel ---------------------------------------------------------------------------------------
def hv_funnel():
    """It is a funnel. Joint at its foot."""
    p = Piece(711)
    c = "#e2402f"
    spun(p, [(0.74, 0.0), (0.80, 0.02, shade(c, 0.7), PLASTIC), (0.80, 0.14, c, PLASTIC), (0.73, 0.18, shade(c, 1.15), PLASTIC), (0.27, 1.12, c, PLASTIC), (0.24, 1.22, c, PLASTIC), (0.215, 1.62, MILK, PLASTIC),
             (0.20, 1.98, c, PLASTIC), (0.185, 2.30, "#2c2838", PLASTIC), (0.225, 2.33, "#2c2838", PLASTIC), (0.225, 2.42, "#3a3548", PLASTIC), (0.15, 2.42, "#15121c", PLASTIC), (0, 2.30, "#0c0a10", PLASTIC)], 18)
    for a in (-150, -60, -20):                                           # the ribs that let the air out
        q = math.radians(a)
        p.wire([(math.cos(q) * 0.75, math.sin(q) * 0.75, 0.18), (math.cos(q) * 0.29, math.sin(q) * 0.29, 1.12)], 0.028, shade(c, 1.2), PLASTIC, k=4)
    p.sheet(circle(0.17, 12), MILK, t=0.05, mat=PLASTIC, bevel=0.02).move(0.0, -0.85, 0.09)
    p.wire([(math.cos(math.tau * i / 10) * 0.11 - 0.80, -0.05, math.sin(math.tau * i / 10) * 0.11 + 0.10) for i in range(10)], 0.028, c, PLASTIC, True, 4)
    return crisp(p)


def hv_bristle():
    """Captain Bristle used to do the dishes. Joint at the neck."""
    p = Piece(712)
    W = "#d9a866"
    r = 0.44
    p.tube(0.30, 0.20, "#27406e", 12, mat=KNIT).move(0, 0, -0.10)
    p.ball(r, W, 14, 8, WOOD, squash=1.08).move(0, 0, 0.52)
    for ring, (rr, z, l, k) in enumerate(((0.36, 0.44, 0.52, 13), (0.40, 0.56, 0.40, 13), (0.26, 0.34, 0.46, 9))):
        for i in range(k):                                                 # the beard
            a = math.radians(188 + 164 * i / (k - 1))
            d = Vector((math.cos(a), math.sin(a), 0))
            o = d * rr + Vector((0, 0, z))
            p.stick(o, o + d * 0.10 + Vector((0, 0, -l)), 0.070, ("#f4f1e6", "#d5e4ea", "#ffffff")[(i + ring) % 3], 4, PAPER, r2=0.012)
    p.ball(0.115, "#e08a62", 8, 5, WOOD).move(0.10, -r - 0.03, 0.55)
    looks(p, r, 0.72, -r * 0.88, "#2c8f6a", size=0.33, gap=0.40)
    for s in (-1, 1):
        p.box(0.24, 0.10, 0.07, "#ffffff", mat=PAPER, bottom=True).turn(s * 14, "Y").move(0.05 + s * 0.20, -r * 0.95, 0.90)
    skipper(p, 0.88, 0.40, tilt=5)
    return crisp(p)


def hv_tug():
    """Half a milk carton, gable first."""
    p = Piece(713)
    c = 1.25
    h = Hull(c, [(-3.75, 1.14, 1.46, 1.08, 0.95, -0.95), (-3.45, 1.25, 1.42, 1.20, 1.05, -1.0), (-1.2, 1.25, 1.34, 1.22, 1.05, -1.0), (1.9, 1.25, 1.46, 1.22, 1.05, -1.0), (3.85, 0.07, 2.02, 0.07, 0.05, -0.55)], flare=1.0, soft=False)
    xs = [-3.75, -3.45, -2.3, -1.2, 0.35, 1.9, 2.9, 3.85]
    h.build(p, xs, lambda i, j: MILK if j < 2 else RED_, PAPER, boot=0.24, fr=(1.0, 0.5, 0.0), low=2)
    # the wave that runs round every carton
    wave = steps(-3.72, 3.82, 44)
    lo = [(x, 0.80 + 0.30 * smoothstep_(1.9, 3.85, x) + 0.085 * math.sin(x * 4.6) + 0.04 * math.sin(x * 2.1 + 1)) for x in wave]
    for a, b in zip(lo, lo[1:]):
        p.decal([a, b, (b[0], h.rail(b[0]) - 0.01), (a[0], h.rail(a[0]) - 0.01)], SKY_, PAPER, y=0)
        h.lay(p, 0.02)
    p.band([(q[0], q[1] - 0.05) for q in lo], 0.05, "#7db4ee", 0, False)
    h.lay(p, 0.025)
    p.band([(x, 0.25) for x in steps(-3.72, 3.80, 14)], 0.05, "#f7f3e8", 0, False)
    h.lay(p, 0.02)
    h.printed(p, "ship_name", -1.86, 1.12, 0.37, SKY_)
    p.printed("anchor", 0, 0, 0.62, 0, 0, SKY_)
    p.move(2.75, 0, 1.36)
    h.lay(p, 0.03)
    h.printed(p, "this_way_up", -2.52, 0.58, 0.40, MILK, deg=90, n=1)
    h.printed(p, "barcode", 0.62, 0.55, 0.32, MILK, n=1)
    # the crimp that keeps it shut
    p.sheet([(3.80, -0.55), (4.42, -0.35), (4.46, 2.12), (3.80, 2.02)], MILK, t=0.10, mat=PAPER, bevel=0.02).move(0, c - 0.05, 0)
    for i in range(4):
        p.wire([(3.92 + i * 0.13, c - 0.07, -0.4), (3.92 + i * 0.13, c - 0.07, 2.03 + i * 0.02)], 0.026, "#d5e2ee", PAPER, k=4)
    hoop(p, 4.36, c, 1.05, 0.36, 0.17, "#33313f", "#262430", 16, 6)
    # rail, deck, bulwark
    H.pipe(p, h.line(xs), 0.075, ROPE, PAPER, 5)
    H.pipe(p, h.line(xs, far=True), 0.07, shade(ROPE, 0.8), PAPER, 4)
    h.deck(p, xs[:-1], 1.02, inner=shade(MILK, 0.72))
    # the wheelhouse: a small carton of cream that has been promoted
    x0, x1, y0, y1, z0, z1 = -0.35, 1.95, 0.42, 2.06, 1.02, 3.62
    win = rrect(1.42, 0.98, 0.16, 0.84, 2.42, 3)
    cabin(p, x0, x1, y0, y1, z0, z1, MILK, [win], bulb=HOME)
    p.band(win, 0.09, RED_, y0 - 0.02)
    p.wire([(0.13, y0 - 0.02, 2.40), (1.55, y0 - 0.02, 2.40)], 0.06, DRIFT, WOOD, k=5)
    p.box(x1 - x0 - 0.1, 0.02, 0.28, SKY_, mat=PAPER).move((x0 + x1) / 2, y0 - 0.015, 1.10)
    p.printed("milk", 0.34, 1.86, 0.98, y0 - 0.03, 0, MILK)
    p.printed("anchor", 1.36, 1.90, 0.52, y0 - 0.03, 0, MILK)
    steering(p, 1.46, 2.44, 1, 1.0)
    m = p.mark()                                                                                 # its gable
    ym, zt = (y0 + y1) / 2, z1 + 0.88
    p.poly([(x0, y0, z1), (x1, y0, z1), (x1, ym - 0.06, zt), (x0, ym - 0.06, zt)], SKY_, PAPER)
    for q in (x0, x1):
        p._face([p.bm.verts.new(v) for v in (((q, y0, z1), (q, y1, z1), (q - (0.35 if q > 0 else -0.35), ym, zt)) if q > 0 else ((q, y1, z1), (q, y0, z1), (q + 0.35, ym, zt)))], shade(MILK, 0.82), PAPER)
    p.box(x1 - x0, 0.12, 0.46, MILK, mat=PAPER).move((x0 + x1) / 2, ym, zt)
    for i in range(4):
        p.wire([(x0 + 0.04, ym - 0.075, zt + 0.09 + i * 0.095), (x1 - 0.04, ym - 0.075, zt + 0.09 + i * 0.095)], 0.022, "#cfdeec", PAPER, k=4)
    p.group(m)
    k = p.mark()                                                                                 # screw cap: also the siren
    turned(p, [(0.34, 0.02), (0.34, -0.20, RED_, PLASTIC), (0.29, -0.25, shade(RED_, 1.2), PLASTIC), (0.0, -0.25, shade(RED_, 1.1), PLASTIC)], 16)
    for i in range(16):
        a = math.tau * i / 16
        p.box(0.03, 0.17, 0.04, shade(RED_, 0.7), mat=PLASTIC).move(0, -0.10, 0.335).turn(math.degrees(a), "Y")
    p.group(k).turn(-math.degrees(math.atan2(ym - y0, zt - z1)), "X").move(0.42, (y0 + ym) / 2, (z1 + zt) / 2)
    headlamp(p, 2.05, 3.30, 0.17, 1, 0.5, long=7.5, power=0.36, shell=BRASS)
    p.wire([(1.85, 0.62, 3.30), (2.0, 0.62, 3.30)], 0.05, BRASS, TIN, k=5)
    glim(p, x0 - 0.12, y0 + 0.2, 3.35, 0.10, STARBOARD, 6.5)
    belt(p, x0 + 0.02, y0 - 0.14, 2.78, 0.36)
    # aft: funnel stool, towing hook, milk that is still being delivered
    p.box(1.85, 1.7, 0.16, shade(DRIFT, 0.85), mat=WOOD).move(-1.72, c, 1.02)
    p.tube(0.13, 0.62, NIGHT, 9, mat=TIN).move(-3.10, 0.75, 1.02)
    p.tube(0.13, 0.62, NIGHT, 9, mat=TIN).move(-3.10, 1.70, 1.02)
    p.stick((-3.10, 0.45, 1.48), (-3.10, 2.0, 1.48), 0.08, STEEL, 6, TIN)
    for i, (x, y) in enumerate(((-2.72, 0.42), (-2.72, 0.78))):
        spun(p, [(0.13, 0), (0.15, 0.04, "#f6f3ea", PLASTIC), (0.15, 0.36, "#f6f3ea", PLASTIC), (0.065, 0.52, "#f6f3ea", PLASTIC), (0.065, 0.60, (SKY_, CORAL)[i], FOIL), (0, 0.62, (SKY_, CORAL)[i], FOIL)], 10, x, y, 1.02)
    p.neon(h.line(steps(-3.6, 1.86, 8), z=0.36, out=0.07), CORAL, r=0.040, glow=6)
    return crisp(p)


def smoothstep_(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# --- what it pulls: an egg box -------------------------------------------------------------------------------------------------------
PULP = "#b9a4ea"


def egg(p, x, y, z, c, r=0.50, n=14, z0=0.0, z1=1.0, rings=9):
    """z: where its fat end sits."""
    m = p.mark()
    p.ball(r, c, n, rings, PLASTIC, z0=z0, z1=z1)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    p.warp(lambda a, b, h: (a * (1 - 0.14 * (h / r)), b * (1 - 0.14 * (h / r)), h * (1.34 if h > 0 else 1.05)))
    return p.group(m).move(x, y, z + r)


def hv_egg():
    """One of the passengers. Has heard about omelettes. Joint in its cup."""
    p = Piece(721)
    egg(p, 0, 0, -0.10, "#f6efe2")
    looks(p, 0.50, 0.62, -0.42, "#c96a2c", size=0.36, gap=0.40)
    p.sheet(circle(0.075, 10, 0.05, 0.30, sq=1.25), "#5a1d22", t=0, mat=PAPER).move(0, -0.52, 0)
    for s in (-1, 1):                                                       # it holds on
        p.wire([(0.05 + s * 0.36, -0.34, 0.24), (0.05 + s * 0.52, -0.50, 0.12), (0.05 + s * 0.44, -0.62, 0.02)], 0.035, "#e6d9c2", PLASTIC, k=4)
    return crisp(p)


def hv_chick():
    """Hatched on the way. Wears what it has. Joint in the broken shell; comes up when there is something to see."""
    p = Piece(722)
    p.ball(0.40, "#ffdf6e", 12, 8, PAPER).move(0, 0, 0.10)
    looks(p, 0.40, 0.18, -0.34, "#2b2440", size=0.36, gap=0.42)
    p.stick((0.05, -0.36, 0.02), (0.13, -0.60, -0.02), 0.085, "#ff8a2a", 5, PLASTIC, r2=0.01)
    for s in (-1, 1):
        p.ball(0.15, "#ffd45c", 8, 5, PAPER, squash=1.5).turn(s * 28, "Y").move(s * 0.38, -0.05, 0.02)
    m = p.mark()                                                            # the other half of the egg
    egg(p, 0, 0, -0.50, "#f1e5d0", z1=0.42, rings=5)
    p.group(m).turn(-14, "Y").move(-0.08, 0.12, 0.40)
    return crisp(p)


def hv_eggbox():
    """The good ship Nearly A Dozen: papier-mache, eight berths, no engine."""
    p = Piece(723)
    c = 1.25
    cups = [-2.10, -0.70, 0.70, 2.10]
    # the row of cups that is its side
    for i, x in enumerate(cups):
        n = 12
        rings = []
        for z, r, d in ((0.72, 0.70, 0.66), (0.40, 0.68, 0.64), (-0.35, 0.56, 0.52), (-0.95, 0.44, 0.40)):
            rings.append([(x + math.cos(math.radians(180 + 180 * k / n)) * r, 0.72 + math.sin(math.radians(180 + 180 * k / n)) * d, z) for k in range(n + 1)])
        skin(p, rings, lambda a, b: shade(PULP, (1.0, 0.93)[i % 2]), PAPER, core=lambda a, x=x: (x, 0.9, 0))
    p.box(5.5, 1.6, 1.4, shade(PULP, 0.55), mat=PAPER).move(0, 1.62, -0.8)
    # the rim, with a rolled lip
    o = rrect(5.92, 2.56, 0.5, 0, 0, 3)
    top = [(q[0], q[1]) for q in o]
    p.sheet([(q[0], q[1]) for q in top], shade(PULP, 1.12), t=0.14, mat=PAPER, bevel=0.03, holes=[circle(0.56, 14, x, z) for x in cups for z in (0.70, 1.90)]).turn(-90, "X").move(0, -0.02, 0.86)
    for f in {f for v in p.last for f in v.link_faces}:
        f.normal_update()
    H.pipe(p, [(q[0], q[1] - 0.02, 0.79) for q in o if q[1] < 1.4] , 0.085, shade(PULP, 1.15), PAPER, 6)
    for x in cups:                                                           # dark in the cups
        p.tube(0.60, 0.03, shade(PULP, 0.42), 12, mat=PAPER).move(x, 0.70, 0.42)
        p.tube(0.60, 0.03, shade(PULP, 0.42), 12, mat=PAPER).move(x, 1.90, 0.42)
    for i, x in enumerate((-0.70, 0.70, 2.10)):                               # the ones in the back row pretend to be asleep
        egg(p, x, 1.90, 0.42, ("#e3b48c", "#f3ebdc", "#d9a57c")[i], 0.50, 12, rings=7)
    # the lid stands open and takes the wind
    m = p.mark()
    lid = [(-2.86, 0.0), (2.86, 0.0), (2.80, 2.20)]
    for i in range(3, -1, -1):
        lid += [(cups[i] + math.cos(math.radians(a)) * 0.68, 2.20 + math.sin(math.radians(a)) * 0.42) for a in (20, 55, 90, 125, 160)]
    lid += [(-2.80, 2.20)]
    p.sheet(lid, shade(PULP, 0.92), t=0.16, mat=PAPER, bevel=0.05)
    for x in cups:
        p.sheet(circle(0.52, 14, x, 2.10, sq=0.66), shade(PULP, 0.74), t=0, mat=PAPER).move(0, -0.02, 0)
        p.band([(x + math.cos(math.radians(a)) * 0.52, 2.10 + math.sin(math.radians(a)) * 0.345) for a in range(0, 181, 20)], 0.05, shade(PULP, 0.55), -0.03, False)
    p.text("NEARLY A DOZEN", 0.62, "#fff3d6", 0.0, "Shrikhand-Regular", 0.0, -0.04, 1.20, 1)
    p.group(m).turn(-10, "X").move(0, 2.40, 0.86)
    # the broken one: its berth is at the left
    zig = 9
    rr = []
    for k, (z, r) in enumerate(((0.36, 0.30), (0.52, 0.43), (0.78, 0.50), (1.02, 0.50))):
        rr.append([(cups[0] + math.cos(math.tau * i / (zig * 2)) * r, 0.70 + math.sin(math.tau * i / (zig * 2)) * r, z + (0.13 * (i % 2) if k == 3 else 0)) for i in range(zig * 2)])
    skin(p, rr, "#f6efe2", PLASTIC, closed=True)
    skin(p, rr[1:], shade("#f6efe2", 0.6), PLASTIC, closed=True, out=False)
    # paint line, tow eye, small print
    p.printed("fragile", 0.05, 0.36, 0.40, -0.03, -3, PULP)
    p.printed("handle", 2.0, 0.12, 0.20, 0.03, 4, PULP)
    p.wire([(2.90, 0.95, 0.80), (3.22, 1.10, 0.86), (3.28, 1.25, 0.86), (3.22, 1.40, 0.86), (2.90, 1.55, 0.80)], 0.06, STEEL, TIN, k=5)
    p.neon([(-2.72, -0.16, 0.60), (2.72, -0.16, 0.60)], LILAC, r=0.045, glow=6)
    return crisp(p)



# --- 2. seven went into the tin, three came back out ------------------------------------------------------------------------------------
TIN_UP = 4.5                                 # degrees: it rides on its tail


def trim(p, deg, about=(0.0, 0.0, 0.0)):
    """Tips a whole boat: its right end up."""
    m = Matrix.Rotation(math.radians(-deg), 3, "Y")
    c = Vector(about)
    for bm in (p.bm, p.gm):
        for v in bm.verts:
            v.co = c + m @ (v.co - c)
    return p


def tipped(x, y, z, deg):
    """Where a joint of a tipped boat is."""
    a = math.radians(deg)
    return (round(x * math.cos(a) - z * math.sin(a), 3), y, round(x * math.sin(a) + z * math.cos(a), 3))


def fishy(p, spine, rr, back="#234f8e", belly="#f0f4f4", k=10, mat=FOIL, flat=0.86):
    """A fish as a tube: dark on its back, silver below."""
    m = p.mark()
    H.pipe(p, spine, rr, belly, PLASTIC, k, paint=lambda i, j: belly)
    for f in {f for v in p.last for f in v.link_faces}:
        c = f.calc_center_median()
        q = min(range(len(spine)), key=lambda i: (Vector(spine[i]) - c).length)
        a, b = Vector(spine[max(q - 1, 0)]), Vector(spine[min(q + 1, len(spine) - 1)])
        d = (b - a).normalized()
        up = Vector((-d.z, 0, d.x))
        if (c - Vector(spine[q])).dot(up) > rr[q] * 0.22:
            p._paint((f,), back, mat)
        f.smooth = True
    p.group(m)
    return p.warp(lambda x, y, z: (x, y * flat, z))


def hv_ace():
    """At the wheel of the tin: has seen the sea from inside a net and does not intend to again. Joint at its middle."""
    p = Piece(731)
    sp = [(-0.16, 0, -0.35), (-0.15, 0, 0.10), (-0.10, 0, 0.55), (0.02, 0, 0.92), (0.26, 0, 1.18), (0.58, 0, 1.28), (0.86, 0, 1.27), (0.98, 0, 1.25)]
    fishy(p, sp, [0.20, 0.30, 0.35, 0.37, 0.36, 0.30, 0.17, 0.06])
    p.wire([(0.66, -0.20, 1.12), (0.82, -0.13, 1.15), (0.96, -0.02, 1.20)], 0.022, "#27506e", PLASTIC, k=4)
    # helmet, goggles with their strap
    m = p.mark()
    p.ball(0.41, "#7a4526", 12, 5, DENIM, z1=0.52)
    p.group(m).turn(-28, "Y").move(0.12, 0, 1.10)
    p.sheet(smooth([(-0.12, 0.0), (0.14, 0.02), (0.12, -0.34), (-0.06, -0.40)], 1), "#6a3a1f", t=0.05, mat=DENIM).move(-0.02, -0.38, 1.12)
    p.wire([(-0.24, -0.22, 1.20), (-0.02, -0.38, 1.24), (0.22, -0.36, 1.30)], 0.05, "#2a2636", PLASTIC, k=4)
    p.eye(0.36, 1.27, 0.215, -0.24, "#ffb21f", rim="#d9a63a", n=14)
    p.eye(0.70, 1.36, 0.15, -0.12, "#ffb21f", rim="#d9a63a", n=12)
    # gill, fins on the wheel
    p.band([(0.02 + math.cos(math.radians(a)) * 0.14, 0.72 + math.sin(math.radians(a)) * 0.24) for a in (100, 140, 180, 220, 260)], 0.05, "#27506e", -0.335, False)
    p.sheet(smooth([(-0.12, 0.62), (0.02, 0.50), (0.52, 0.42), (0.56, 0.56), (0.20, 0.72)], 1), "#8fc0d6", t=0.06, mat=FOIL, bevel=0.015).move(0, -0.40, 0)
    p.sheet([(-0.44, 0.30), (-0.62, 0.62), (-0.42, 0.95), (-0.30, 0.62)][::-1], CORAL, t=0, mat=PAPER)
    everything(p).size(1.22)
    return crisp(p)


def hv_scarf():
    """Belongs to the one with the goggles. Joint at the knot, streams to the left."""
    p = Piece(732)
    p.ball(0.13, RED_, 8, 5, KNIT)
    for q, (z0, l, c) in enumerate(((0.04, 1.55, RED_), (-0.05, 1.20, shade(RED_, 0.82)))):
        top = [(-l * t, z0 + 0.10 * math.sin(t * 5.0 + q * 1.2) * (0.3 + t) + 0.03 - 0.06 * t * q) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        w = [0.10, 0.20, 0.24, 0.26, 0.27, 0.27]
        o = [(a, b + w_ / 2) for (a, b), w_ in zip(top, w)] + [(a, b - w_ / 2) for (a, b), w_ in list(zip(top, w))[::-1]]
        p.sheet(o[::-1], c, t=0, mat=KNIT, scale=1.6).move(0, 0.03 * q, 0)
        a, b = top[-1]
        for i in range(4):                                           # fringe
            p.sheet([(a, b - 0.12 + i * 0.06), (a - 0.14, b - 0.105 + i * 0.062), (a, b - 0.08 + i * 0.06)], GOLD_, t=0, mat=PAPER).move(0, 0.03 * q - 0.005, 0)
        p.band([(a + 0.16, b - 0.13), (a + 0.16, b + 0.13)], 0.07, "#fff3e0", 0.03 * q - 0.012, False)
    return p


def hv_key():
    """Wound up this morning. Joint in its shaft."""
    p = Piece(733)
    p.tube(0.10, 0.34, BRASS, 8, mat=TIN, axis="Y").move(0, 0.20, 0)
    p.box(0.30, 0.12, 0.20, shade(BRASS, 1.1), mat=TIN, bottom=True).move(0, -0.14, -0.10)
    for s in (-1, 1):
        p.wire([(s * 0.29 + math.cos(math.tau * i / 12) * 0.19, -0.14, math.sin(math.tau * i / 12) * 0.22) for i in range(12)], 0.055, shade(BRASS, 1.15), TIN, True, 6)
    return p


def hv_crewfish():
    """Two of these on the back seat. They have had worse. Joint at the edge of the tin."""
    p = Piece(734)
    sp = [(-0.10, 0, -0.45), (-0.08, 0, 0.0), (0.02, 0, 0.36), (0.24, 0, 0.62), (0.52, 0, 0.72), (0.72, 0, 0.70)]
    fishy(p, sp, [0.24, 0.27, 0.29, 0.27, 0.20, 0.08], "#3a78b4", "#f0f4f4", 9)
    p.eye(0.28, 0.72, 0.155, -0.20, "#3f8a5a", rim="#27506e", n=12)
    p.sheet(circle(0.07, 9, 0.62, 0.60, sq=1.3), "#5a1d22", t=0, mat=PAPER).move(0, -0.14, 0)
    p.sheet(smooth([(-0.05, 0.22), (0.26, 0.10), (0.34, 0.20), (0.08, 0.36)], 1), "#8fc0d6", t=0.05, mat=FOIL, bevel=0.01).move(0, -0.30, 0)
    return crisp(p)


def hv_pick():
    """A cocktail stick with an olive and a flag of its own. Joint at its foot."""
    p = Piece(735)
    p.stick((0, 0, 0), (0, 0, 1.75), 0.032, DRIFT, 5, WOOD, r2=0.018)
    p.ball(0.12, "#7da33c", 8, 5, PLASTIC, squash=1.15).move(0, 0, 0.55)
    p.ball(0.045, RED_, 6, 3, PLASTIC).move(0.03, -0.10, 0.58)
    p.sheet([(0, 1.72), (0, 1.22), (-0.86, 1.24), (-0.66, 1.47), (-0.86, 1.70)], "#1d4b96", t=0, mat=PAPER).move(-0.02, -0.02, 0)
    p.printed("fishbone", -0.40, 1.47, 0.30, -0.04, 0, "#1d4b96")
    return p


def hv_tin():
    """The lid is rolled up, the key is still in it: that is all the engine there is."""
    p = Piece(736)
    c = 1.1
    h = Hull(c, [(-3.30, 0.16, 1.14, 0.12, 0.08, -0.40), (-3.12, 0.72, 1.13, 0.66, 0.5, -0.55), (-2.55, 1.06, 1.11, 1.00, 0.8, -0.62), (-1.0, 1.10, 1.09, 1.05, 0.85, -0.62), (1.5, 1.10, 1.13, 1.05, 0.8, -0.50),
                 (2.60, 0.98, 1.24, 0.88, 0.55, -0.22), (3.22, 0.62, 1.34, 0.50, 0.28, 0.04), (3.46, 0.14, 1.40, 0.08, 0.05, 0.30)], flare=1.0, belly=1.6)
    xs = [-3.30, -3.24, -3.12, -2.88, -2.55, -1.8, -1.0, 0.2, 1.5, 2.1, 2.6, 2.95, 3.22, 3.38, 3.46]
    red = "#d9331f"
    h.build(p, xs, lambda i, j: (GOLD_, TIN) if j in (0, 3) else ((red, PLASTIC) if j < 3 else ("#c3ccd6", TIN)), PLASTIC, boot=0.10, fr=(1.0, 0.90, 0.5, 0.10, 0.0), low=2)
    for f in (False, True):                                                       # the seam of the tin
        H.pipe(p, h.line(xs, up=0.05, out=0.03, far=f), 0.075, "#d6dee6" if not f else "#9aa6b4", TIN, 6 if not f else 4)
    # the inside, and what is still closed
    h.deck(p, [q for q in xs if -1.75 < q < 1.9], 0.42, "#2a3350", mat=TIN, inner="#8593a8")
    fore = [1.60, 2.1, 2.6, 2.95, 3.22, 3.38, 3.46]
    skin(p, [[(x, c - h.at(x)[0] + 0.05, h.rail(x) - 0.02), (x, c + h.at(x)[0] - 0.05, h.rail(x) - 0.02)] for x in fore], "#c9d3dc", TIN, core=lambda i: (fore[i], c, -5), axes="xy")
    aft = [q for q in xs if q < -1.7]
    skin(p, [[(x, c - h.at(x)[0] + 0.05, h.rail(x) - 0.02), (x, c + h.at(x)[0] - 0.05, h.rail(x) - 0.02)] for x in aft], "#b9c4ce", TIN, core=lambda i: (aft[i], c, -5), axes="xy")
    p._quad((1.60, 0.10, 0.42), (0, 2.0, 0), (0, 0, 0.72), "#46527a", TIN)
    p._quad((-1.74, 2.1, 0.42), (0, -2.0, 0), (0, 0, 0.68), "#5a668c", TIN)
    p._quad((-1.70, 0.06, 0.42), (3.3, 0, 0), (0, 0, 0.02), "#1b2034", PLASTIC)
    p.wire([(2.0, 0.55, 1.20), (2.7, 0.62, 1.29), (3.05, 1.1, 1.36)], 0.03, "#eef3f6", TIN, k=4)              # pressed into the lid
    # the lid itself
    sp = [(-1.55, 1.12), (-1.72, 1.16), (-1.84, 1.34)]
    a0, turns, n = -24, 2.35, 30
    for i in range(n + 1):
        a = math.radians(a0 + 360 * turns * i / n)
        r = 0.72 - 0.48 * i / n
        sp.append((-2.55 + math.cos(a) * r, 1.86 + math.sin(a) * r))
    p.strip(sp, 1.86, "#dbe4ea", 0.045, TIN, y=0.16)
    p.tube(0.075, 2.3, BRASS, 8, mat=TIN, axis="Y").move(-2.55, 2.32, 1.86)
    for x in (-3.00, -2.0):
        p.stick((x, 0.20, 1.12), (x + (0.24 if x < -2.5 else -0.12), 0.20, 1.40), 0.05, STEEL, 5, TIN)
    # side: label, number, teeth
    h.printed(p, "sardines", -0.42, 0.60, 0.70, red, n=4)
    p.sheet(circle(0.30, 18), "#f7f1e0", t=0, mat=PAPER)
    p.move(-2.02, 0, 0.62)
    h.lay(p, 0.02)
    p.band(circle(0.30, 18, -2.02, 0.62), 0.05, NIGHT, 0)
    h.lay(p, 0.03)
    p.digits(13, -2.02, 0.62, 0.40, 0, "#f7f1e0")
    h.lay(p, 0.045)
    h.printed(p, "mouth_zig", 2.02, 0.56, 0.50, red, deg=-6, n=6)
    m = p.mark()
    p.eye(0, 0, 0.19, 0, "#e2f04a", rim=NIGHT, n=14)
    p.group(m).turn(18, "Z").move(2.62, h.y(2.62, 1.0) - 0.02, 0.98)
    # windscreen, wheel, back seat, exhausts
    skin(p, [[(1.66, 0.16, 1.16), (1.36, 0.22, 1.74)], [(1.86, 1.1, 1.20), (1.52, 1.1, 1.82)], [(1.66, 2.04, 1.16), (1.36, 1.98, 1.74)]], "#8fe6ee", GLASS, core=lambda i: (3, 1, 1), soft=True)
    p.poly([(1.66, 0.14, 1.16), (1.02, 0.12, 1.14), (1.36, 0.18, 1.70)], "#6fd3e2", GLASS)
    p.wire([(1.02, 0.12, 1.16), (1.37, 0.18, 1.73), (1.53, 1.1, 1.82), (1.37, 2.02, 1.73)], 0.035, "#eef3f6", TIN, k=5)
    steering(p, 1.16, 1.32, 1, 0.95, glove=red)
    p.box(1.30, 1.7, 0.50, "#f2e6cf", mat=KNIT, side=shade("#f2e6cf", 0.8)).move(-0.92, 1.15, 0.42)
    for q in (0, 1):
        a = -2.45 - q * 0.30
        p.wire([(a + 0.36, h.y(a + 0.36, 0.9) + 0.05, 0.88), (a + 0.22, h.y(a + 0.2, 0.9) - 0.07, 0.86), (a - 0.05, h.y(a, 0.8) - 0.09, 0.72), (a - 0.32, h.y(a - 0.3, 0.7) - 0.09, 0.42)], 0.052, "#e6ebf0", TIN, k=6)
    headlamp(p, 3.36, 1.10, 0.15, 1, 0.55, long=8.0, power=0.36, shell="#e6ebf0")
    glim(p, 1.86, 0.36, 1.42, 0.085, STARBOARD, 6.0)
    p.neon([(q[0], q[1], q[2]) for q in h.line(steps(-2.9, 2.5, 9), z=0.22, out=0.07)], AQUA, r=0.04, glow=7)
    return crisp(trim(p, TIN_UP))


# --- 3. pedalo number three -----------------------------------------------------------------------------------------------------------------
DUCK, BEAK = "#f7bf26", "#ff7a2a"


def hv_duckhead():
    """It squeaks, but it is not proud of it. Joint in the neck."""
    p = Piece(741)
    spun(p, [(0.74, -0.16), (0.80, 0.0, DUCK, PLASTIC), (0.72, 0.18, shade(DUCK, 0.92), PLASTIC), (0.62, 0.30, DUCK, PLASTIC)], 18)
    m = p.mark()
    p.ball(1.0, DUCK, 18, 12, PLASTIC, squash=0.96)
    p.warp(lambda x, y, z: (x * 1.02, y - 0.14 * max(0.0, x) * max(0.0, 0.4 - z), z))
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    p.group(m).move(0.10, 0, 1.02)
    b = p.mark()                                                                   # the beak: two spoons
    for up in (1, -1):
        rings = []
        for t in (0.0, 0.25, 0.55, 0.8, 1.0):
            w = [0.44, 0.50, 0.50, 0.42, 0.10][int(round(t * 4)) if t in (0, 1) else {0.25: 1, 0.55: 2, 0.8: 3}[t]]
            q = 0.72 + t * 0.92
            zz = (0.16 * t * t + 0.02) if up > 0 else (-0.05 - 0.10 * t)
            hh = (0.30 * (1 - t) + 0.10) * (1 if up > 0 else -0.62)
            rings.append([(q, math.cos(math.radians(a)) * w, zz + math.sin(math.radians(a)) * hh) for a in range(0, 181, 30)])
        skin(p, rings, BEAK if up > 0 else shade(BEAK, 1.25), PLASTIC if up > 0 else PAPER, core=lambda i: (rings[i][0][0], 0, 0.0), axes=None)
    p._quad((0.74, -0.46, -0.02), (0.75, 0.10, 0.08), (0, 0.8, 0), "#a12a2a", PAPER)
    p.group(b).turn(-34, "Z").move(0.10, 0.0, 0.86)
    for x, y, z, r in ((0.20, -0.86, 1.28, 0.25), (0.92, -0.42, 1.34, 0.19)):
        m = p.mark()
        p.eye(0, 0, r, 0, "#2b2f45", rim="#3a3550", n=16)
        p.group(m).turn(14 if x < 0.5 else 42, "Z").move(x, y, z)
    p.ball(0.15, "#ff9d6a", 9, 3, PLASTIC, z1=0.4).turn(90, "X").turn(8, "Z").move(-0.02, -0.93, 0.80)
    # bobble hat
    k = p.mark()
    spun(p, [(0.92, 0.0), (1.0, 0.06, "#f2efe4", KNIT), (1.0, 0.26, "#f2efe4", KNIT), (0.90, 0.30, "#f2efe4", KNIT), (0.84, 0.46, CORAL, KNIT), (0.62, 0.78, "#f2efe4", KNIT), (0.30, 0.98, CORAL, KNIT), (0, 1.02, CORAL, KNIT)], 18)
    p.ball(0.24, "#f2efe4", 9, 6, KNIT).move(0, 0, 1.14)
    p.group(k).turn(-13, "Y").move(-0.12, 0, 1.52)
    return crisp(p, 40)


def _bather(p, stripe, iris, moustache):
    """A cork in a bathing suit. Joint on the seat."""
    r = 0.36
    spun(p, [(0, -0.05), (r * 0.80, -0.05, "#f4efe2", KNIT), (r * 0.96, 0.02, stripe, KNIT), (r * 0.98, 0.13, "#f4efe2", KNIT), (r, 0.24, stripe, KNIT), (r, 0.35, "#f4efe2", KNIT), (r, 0.46, stripe, KNIT), (r * 1.01, 0.48, "#f4efe2", KNIT),
             (r * 0.99, 0.56, "#e2b47c", CORK), (r * 1.02, 1.16, "#eec08a", CORK), (r * 0.94, 1.24, "#f6d0a0", CORK), (0, 1.24, "#f6d0a0", CORK)], 16)
    looks(p, r, 0.92, -r * 0.90, iris, size=0.40, gap=0.46)
    p.ball(0.075, "#e58a66", 7, 4, CORK).move(0.08, -r - 0.05, 0.78)
    if moustache:
        for s in (-1, 1):
            p.wire([(0.08, -r - 0.03, 0.70), (0.08 + s * 0.12, -r - 0.06, 0.66), (0.08 + s * 0.24, -r * 0.94, 0.72)], 0.042, "#4a2c1c", KNIT, k=5, r2=0.015)
    else:
        p.sheet(smooth([(0.0, 0.69), (0.20, 0.71), (0.10, 0.62)], 1), "#b3202c", t=0, mat=PAPER).move(0, -r - 0.015, 0)
    for s in (-1, 1):                                                      # hands on the bar
        p.wire([(0.12, s * 0.30, 0.42), (0.34, s * 0.34, 0.26), (0.58, s * 0.26, 0.36)], 0.065, "#f0c492", PAPER, k=5)
    p.stick((0.60, -0.34, 0.36), (0.60, 0.34, 0.36), 0.035, STEEL, 5, TIN)
    return p


def hv_bather_a():
    """Pedals. Has been pedalling since noon."""
    p = Piece(742)
    _bather(p, RED_, "#3a7bd0", True)
    m = p.mark()                                                            # a boater: a jar lid with a ribbon
    spun(p, [(0.62, 0.0), (0.64, 0.04, "#f1dca4", WOOD), (0.40, 0.06, "#e8cf90", WOOD), (0.39, 0.14, RED_, PAPER), (0.385, 0.24, "#f1dca4", WOOD), (0, 0.27, "#f7e6b6", WOOD)], 16)
    p.group(m).turn(9, "Y").move(0, 0, 1.20)
    return crisp(p)


def hv_bather_b():
    """Steers. Has opinions about the pedalling."""
    p = Piece(743)
    _bather(p, "#2c66c8", "#7a4bd0", False)
    spun(p, [(r_, z, c, PLASTIC) if i else (r_, z) for i, (r_, z, c) in enumerate(((0.375, 1.02, ""), (0.40, 1.10, "#ff8fb4"), (0.36, 1.28, "#ff8fb4"), (0.20, 1.40, "#ff9fc0"), (0, 1.43, "#ff9fc0")))], 14)
    p.printed("flower_c", -0.16, 1.26, 0.30, -0.40, 0, "#ff8fb4")
    return crisp(p)


def hv_crank():
    """Two pedals. Joint in the bearing."""
    p = Piece(744)
    p.sheet(cog(0.17, 10, 0.04), "#f3b32b", t=0.05, mat=TIN, bevel=0.01).move(0, -0.03, 0)
    p.sheet(circle(0.06, 9), NIGHT, t=0, mat=TIN).move(0, -0.04, 0)
    for s in (-1, 1):
        p.stick((0, s * 0.18, 0), (0, s * 0.18, -s * 0.28), 0.035, "#dfe5ec", 5, TIN)
        p.box(0.24, 0.20, 0.07, "#ff5a34", mat=PLASTIC, bottom=True).move(0, s * 0.27, -s * 0.28 - 0.035)
    p.stick((0, -0.2, 0), (0, 0.2, 0), 0.05, STEEL, 6, TIN)
    return p


def hv_thigh():
    """Half a leg. From the hip at the origin down to the knee at z = -0.56."""
    p = Piece(745)
    p.stick((0, 0, 0.03), (0, 0, -0.56), 0.115, "#f0c492", 7, PAPER, r2=0.092)
    p.ball(0.10, "#f6d0a0", 7, 4, PAPER).move(0, 0, -0.56)
    return p


def hv_shin():
    """The other half, in the socks one wears to such a thing. From the knee at the origin to the sole at z = -0.58."""
    p = Piece(746)
    p.stick((0, 0, 0), (0, 0, -0.16), 0.090, "#f0c492", 7, PAPER, r2=0.082)
    for i in range(4):
        p.stick((0, 0, -0.16 - 0.09 * i), (0, 0, -0.25 - 0.09 * i), 0.092, ("#ffffff", CORAL)[i % 2], 7, PAPER, r2=0.088)
    p.ball(0.115, "#ffffff", 8, 4, PAPER, squash=0.55).size(1.5, 1, 1).move(0.09, 0, -0.52)
    p.box(0.38, 0.19, 0.055, "#7a4526", mat=PAPER, bottom=True).move(0.08, 0, -0.60)
    p.wire([(0.10, -0.11, -0.55), (0.13, 0, -0.43), (0.10, 0.11, -0.55)], 0.028, "#7a4526", PAPER, k=4)
    return p


def hv_paddle():
    """The paddle wheel of the pedalo: ice-lolly sticks. r = 0.74."""
    p = Piece(747)
    for i in range(6):
        a = 60 * i
        m = p.mark()
        p.box(0.10, 0.10, 0.56, shade(DRIFT, 0.95), mat=WOOD).move(0, 0, 0.05)
        p.box(0.09, 0.30, 0.30, (CORAL, "#f4efe2")[i % 2], mat=WOOD, bottom=True).move(0, 0, 0.45)
        p.group(m).turn(a, "Y")
    p.wire([(math.cos(math.tau * i / 18) * 0.48, -0.10, math.sin(math.tau * i / 18) * 0.48) for i in range(18)], 0.035, STEEL, TIN, True, 4)
    cap_ = p.mark()
    p.sheet(cog(0.17, 12, 0.02), RED_, t=0.08, mat=PLASTIC, bevel=0.02).move(0, -0.18, 0)
    p.group(cap_)
    return p


def hv_parasol():
    """Out of somebody's drink. Joint at its foot."""
    p = Piece(748)
    H_ = 3.55
    p.stick((0, 0, 0), (0, 0, H_ + 0.12), 0.045, DRIFT, 6, WOOD)
    ribs, n = 8, 16
    R, top = 1.78, 0.62
    rows = [(0.0, 0.0), (0.30, 0.10), (0.62, 0.34), (0.86, 0.68), (1.0, 1.0)]
    rings = []
    for t, d in rows:
        rings.append([(math.cos(math.tau * i / n) * R * t * (1.0 if i % 2 == 0 else 0.95), math.sin(math.tau * i / n) * R * 0.74 * t * (1.0 if i % 2 == 0 else 0.95), H_ - top * d + (0.0 if i % 2 == 0 else 0.075 * t)) for i in range(n)])
    col = lambda i, j: (CORAL, "#fbf3e2")[(j // 2) % 2]
    skin(p, rings, col, PAPER, core=lambda i: (0, 0, 0), closed=True, axes="xy", soft=False)
    skin(p, [[(x * 0.99, y * 0.99, z - 0.035) for x, y, z in r] for r in rings], lambda i, j: ("#8a2f3a", "#b98f8a")[(j // 2) % 2], PAPER, core=lambda i: (0, 0, 0), closed=True, axes="xy", soft=False, out=False)
    for i in range(ribs):
        q = rings[-1][i * 2]
        p.stick((0, 0, H_ - top * 1.35), (q[0] * 0.62, q[1] * 0.62, H_ - top * 0.40), 0.018, DRIFT, 3, WOOD)
    p.tube(0.10, 0.16, DRIFT, 8, r2=0.06, mat=WOOD).move(0, 0, H_ - 0.02)
    p.tube(0.085, 0.10, "#b9d36a", 8, mat=PLASTIC).move(0, 0, H_ - top * 1.42)
    for i, a in enumerate((205, 250, 295, 340)):                           # flowers painted by somebody in a hurry
        q = math.radians(a)
        p.ball(0.10, ("#ffb21f", "#2aa7a4")[i % 2], 6, 2, PAPER, z1=0.5).move(math.cos(q) * R * 0.70, math.sin(q) * R * 0.74 * 0.70, H_ - top * 0.44)
    return p


def hv_duck():
    """Number three. Its time was up hours ago."""
    p = Piece(749)
    c = 1.3
    h = Hull(c, [(-3.05, 0.20, 1.02, 0.12, 0.08, 0.30), (-2.6, 0.92, 0.80, 0.80, 0.45, -0.45), (-1.4, 1.26, 0.56, 1.18, 0.85, -0.85), (0.3, 1.30, 0.50, 1.25, 0.95, -0.92), (1.9, 1.22, 0.60, 1.14, 0.8, -0.85), (2.80, 0.86, 0.66, 0.70, 0.4, -0.45), (3.16, 0.30, 0.72, 0.20, 0.1, 0.10)], flare=0.8, belly=1.7)
    xs = [-3.05, -2.95, -2.6, -2.0, -1.4, -0.5, 0.3, 1.1, 1.9, 2.4, 2.8, 3.02, 3.16]
    h.build(p, xs, lambda i, j: DUCK if j < 2 else ("#fdf3da" if j == 2 else "#e2932a"), PLASTIC, boot=0.12, fr=(1.0, 0.5, 0.28, 0.0), low=2)
    mid = [x for x in xs if -1.5 < x < 1.6]
    h.deck(p, [-1.45, -0.5, 0.3, 1.1, 1.5], 0.24, "#c98a22", mat=PLASTIC, inner="#d99a26")
    H.pipe(p, h.line([-1.35, -0.5, 0.3, 1.1, 1.45], up=0.03), 0.075, "#fdf3da", PLASTIC, 6)
    H.pipe(p, h.line([-1.35, -0.5, 0.3, 1.1, 1.45], up=0.03, far=True), 0.07, "#d8c9a4", PLASTIC, 4)

    def bun(cx, cz, rx, ry, rz, cut, tail=False):
        m = p.mark()
        p.ball(1.0, DUCK, 20, 13, PLASTIC)
        for f in {f for v in p.last for f in v.link_faces}:
            f.smooth = True
        p.warp(lambda x, y, z: (cx + x * rx, c + y * ry, cz + z * rz))
        if tail:
            def up(x, y, z):
                k = max(0.0, -x - 2.15)
                return (x - 0.25 * k, c + (y - c) * (1 - 0.55 * min(1.0, k)), z + 0.95 * k ** 1.4)
            p.warp(up)
        p.group(m)
        # its flat side towards the seats
        for v in p.last:
            if (v.co.x - cut) * (1 if cx > 0 else -1) < 0:
                v.co.x = cut
        return p
    bun(1.92, 0.92, 1.26, 1.24, 1.52, 1.42)
    bun(-2.02, 0.72, 1.12, 1.18, 1.22, -1.40, True)
    # wing, folded; ruff at the neck
    w = smooth([(-3.0, 1.95), (-2.3, 1.72), (-1.55, 1.55), (-1.46, 1.02), (-1.9, 0.80), (-2.5, 1.02), (-2.75, 1.35)], 1)
    p.sheet(w, shade(DUCK, 0.90), t=0.18, mat=PLASTIC, bevel=0.06).move(0, 0.02, 0)
    for i in range(2):
        p.wire([(-2.62 + i * 0.32, -0.01, 1.62 - i * 0.05), (-2.20 + i * 0.30, -0.03, 1.22), (-1.72 + i * 0.12, -0.01, 1.10 + 0.05 * i)], 0.028, shade(DUCK, 0.70), PLASTIC, k=4)
    # number, price
    m = p.mark()
    p.sheet(circle(0.44, 20), "#fbf6ea", t=0.05, mat=PLASTIC, bevel=0.02)
    p.band(circle(0.37, 20), 0.045, "#1d4b96", -0.02)
    p.digits(3, 0, 0.0, 0.62, -0.03, "#fbf6ea")
    p.group(m).turn(10, "Z").move(2.02, 0.02, 1.32)
    p.printed("price", 0, 0, 0.70, 0, 12, DUCK)
    p.move(-2.05, -0.03, 1.28)
    # seats
    for x in (-0.98, 0.42):
        p.tube(0.07, 0.62, STEEL, 6, mat=TIN).move(x, c, 0.24)
        spun(p, [(0, 0.0), (0.30, 0.0, "#2f9f98", PLASTIC), (0.34, 0.05, "#2f9f98", PLASTIC), (0.34, 0.12, "#38b5ad", PLASTIC), (0, 0.14, "#38b5ad", PLASTIC)], 12, x, c, 0.84)
        p.sheet(rrect(0.40, 0.52, 0.16, 0, 0), DRIFT, t=0.06, mat=WOOD, bevel=0.02).turn(90, "Z").move(x - 0.40, c, 0.98)
        p.stick((x + 0.62, c, 0.24), (x + 0.62, c, 0.66), 0.05, STEEL, 6, TIN)                     # bearing of the pedals
    p.stick((-1.2, c + 0.12, 0.40), (1.2, c + 0.12, 0.40), 0.03, "#8d93a6", 4, TIN)
    # mudguard of the paddle wheel, and its hole
    p.sheet(circle(0.80, 20, -2.05, 0.42), "#7a4a12", t=0, mat=PLASTIC).move(0, 0.155, 0)
    fender(p, -2.05, 0.42, 0.84, 6, 174, 0.50, BEAK, 0.08, -0.30, n=10)
    p.stick((-2.98, c, 2.05), (-3.10, c, 2.62), 0.03, STEEL, 4, TIN)
    glim(p, -3.11, c, 2.78, 0.095, STARBOARD, 6.0)
    p.neon([(q[0], q[1], q[2]) for q in h.line(steps(-1.1, 2.7, 8), z=0.36, out=0.05)], "#ffb648", r=0.04, glow=7)
    return crisp(p, 40)


# --- 4. the snail mail ---------------------------------------------------------------------------------------------------------------------
def hv_snail():
    """The postman. Joint under its foot."""
    p = Piece(751)
    B = "#f0a869"
    H.pipe(p, [(-0.70, 0, 0.05), (-0.52, 0, 0.12), (-0.20, 0, 0.17), (0.30, 0, 0.18), (0.62, 0, 0.26), (0.80, 0, 0.52), (0.84, 0, 0.82), (0.93, 0, 1.02), (1.03, 0, 1.06)], [0.04, 0.14, 0.21, 0.23, 0.24, 0.22, 0.20, 0.19, 0.09], B, PLASTIC, 9)
    p.warp(lambda x, y, z: (x, y * 1.25, max(z, 0.0)))
    p.wire([(-0.60, -0.18, 0.05), (-0.2, -0.30, 0.06), (0.4, -0.31, 0.06), (0.75, -0.26, 0.10)], 0.05, shade(B, 1.25), PLASTIC, k=5)
    p.wire([(0.92, -0.17, 0.90), (1.00, -0.13, 0.86), (1.06, -0.06, 0.90)], 0.022, "#7a3524", PLASTIC, k=4)
    p.ball(0.07, "#ff8f7a", 7, 2, PLASTIC, z1=0.5).turn(90, "X").move(0.86, -0.20, 0.86)
    # the shell: a strip of paper, rolled up
    m = p.mark()
    V, V2 = "#8a5cf0", "#f4e9d2"
    turned(p, [(0.72, 0.30), (0.74, 0.0, shade(V, 0.75), PAPER), (0.70, -0.30, V, PAPER), (0.58, -0.36, V2, PAPER), (0.56, -0.34, shade(V, 0.6), PAPER), (0.44, -0.44, V, PAPER), (0.42, -0.42, shade(V, 0.6), PAPER), (0.30, -0.50, V2, PAPER), (0.28, -0.48, shade(V, 0.6), PAPER), (0.14, -0.55, V, PAPER), (0, -0.56, V, PAPER)], 22)
    p.group(m).move(-0.12, 0, 0.92)
    # the bag, with letters in it
    p.wire([(-0.62, -0.30, 1.42), (-0.30, -0.42, 1.10), (0.10, -0.50, 0.62)], 0.045, "#6a3a1f", DENIM, k=4)
    p.sheet(rrect(0.62, 0.44, 0.08, 0.16, 0.26), "#8a4f2a", t=0.12, mat=DENIM, bevel=0.03).move(0, -0.58, 0)
    p.sheet([(-0.14, 0.72), (0.46, 0.72), (0.42, 0.50), (0.16, 0.42), (-0.10, 0.50)][::-1], "#a5612f", t=0.04, mat=DENIM, bevel=0.01).move(0, -0.63, 0)
    for i, (x, d) in enumerate(((0.02, -10), (0.22, 4), (0.34, 16))):
        p.sheet(rect(0.30, 0.30), ("#fbf6ea", "#e9f0f6", "#fbf0d8")[i], t=0, mat=PAPER).turn(d, "Y").move(x, -0.54 + 0.02 * i, 0.62)
    # and the cap that goes with the job
    k = p.mark()
    skipper(p, 0.0, 0.19, "#2c66c8", "#1d3f86", tilt=0)
    p.group(k).turn(-14, "Y").move(0.86, 0, 1.10)
    everything(p).size(1.12)
    return crisp(p, 40)


def hv_stalk():
    """An eye on a stalk. Joint in the head."""
    p = Piece(752)
    p.wire([(0, 0, 0), (0.02, 0, 0.25), (0.05, 0, 0.46)], 0.050, "#f0a869", PLASTIC, k=6, r2=0.035)
    p.ball(0.13, "#f0a869", 9, 6, PLASTIC).move(0.05, 0.02, 0.56)
    p.eye(0.06, 0.56, 0.135, -0.02, "#2b2440", rim="#c9784a", n=13)
    return p


def hv_letter():
    """Sent to the Sun, by sea, no hurry. Somebody has folded a boat of it."""
    p = Piece(753)
    c = 1.0
    P = "#f3f0e6"
    zr = lambda x: 1.22 + 0.80 * (abs(x) / 3.1) ** 1.15
    Y = lambda x, z: 0.3535 * abs(x) - 0.12 * z + 0.15
    near = lambda x, z: (x, Y(x, z), z)
    lay = lambda e: p.warp(lambda x, y, z: (x, Y(x, z) + y - e, z))
    xe = lambda z: 1.75 + 1.35 * max(0.0, (z + 0.7) / 2.72)                       # how far the side reaches at that height
    for s in (-1, 1):
        for far in (0, 1):
            rings = []
            for u in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
                a, b = 3.1 * u, 1.75 * u
                pts = [(a, zr(a)), (lerp(a, b, 0.5), lerp(zr(a), -0.7, 0.5)), (b, -0.7)]
                rings.append([(s * x, (2 * c - Y(x, z)) if far else Y(x, z), z) for x, z in pts])
            skin(p, rings, (P if s < 0 else shade(P, 0.93)) if not far else "#a9bfe0", PAPER if not far else NEWS, core=(lambda i: (s * 0.5, c, 0.3)) if not far else (lambda i: (0, 9, 0.5)), soft=False)
        q = steps(0, 3.1, 8)                                                               # the fold along the top
        H.pipe(p, [(s * x, Y(x, zr(x)) - 0.015, zr(x)) for x in q], 0.034, "#ffffff", PAPER, 4)
        for i in range(10):                                                                # red, blue, red, blue
            a = 0.10 + i * 0.295
            o = [(s * a, zr(a) - 0.25), (s * (a + 0.15), zr(a + 0.15) - 0.25), (s * (a + 0.27), zr(a + 0.27) - 0.045), (s * (a + 0.12), zr(a + 0.12) - 0.045)]
            if a + 0.27 < 2.95:
                p.sheet(o if s > 0 else o[::-1], (RED_, "#2c5fc0")[i % 2], t=0, mat=PAPER)
                lay(0.018)
    # the peak in the middle: the inside of the envelope
    for s in (-1, 1):
        p.poly([(0, 0.40, 1.02), (s * 1.62, c, 1.36), (0, c - 0.02, 4.02)], "#a9c4ea" if s < 0 else "#88a6d6", NEWS, 1.2)
        p.wire([(s * 1.62, c, 1.36), (0, c - 0.02, 4.02)], 0.032, "#ffffff", PAPER, k=4)
    p.wire([(0, 0.39, 1.02), (0, c - 0.03, 4.02)], 0.024, "#ffffff", PAPER, k=4)
    # address, stamp, how it is sent
    m = p.mark()
    p.sheet(rrect(1.72, 0.42, 0.05, -1.20, 0.66, 2), "#2c5fc0", t=0, mat=PAPER)
    lay(0.022)
    p.text("PAR ESCARGOT", 0.265, "#ffffff", 0.0, "Shrikhand-Regular", -1.20, 0, 0.78, 1)
    lay(0.036)
    p.text("the Sun", 0.38, "#1b2448", 0.0, "GochiHand-Regular", -1.36, 0, 0.33, 1)
    lay(0.03)
    p.text("(no hurry)", 0.21, "#1b2448", 0.0, "GochiHand-Regular", -0.42, 0, 0.36, 1)
    lay(0.03)
    p.printed("stamp_moon", 2.02, 0.86, 0.74, 0, -5, P)
    lay(0.03)
    p.printed("postmark", 1.10, 0.74, 0.62, 0, 8, P)
    lay(0.034)
    p.tape((0.42, 0.42), (1.06, 0.18), 0.24, "#e2c78e", 0)
    lay(0.03)
    # a toothpick for a lantern mast, and somewhere to stand
    p.stick((2.36, c, 1.0), (2.36, c, 3.30), 0.045, DRIFT, 6, WOOD, r2=0.03)
    p.wire([(2.36, c, 3.18), (2.20, c - 0.08, 3.30), (1.96, c - 0.16, 3.30), (1.86, c - 0.20, 3.20)], 0.032, STEEL, TIN, k=5)
    p.ball(0.07, CORAL, 7, 4, PLASTIC).move(2.36, c, 3.34)
    p.box(0.34, 1.16, 0.07, DRIFT, mat=WOOD, bottom=True).move(-1.98, c, 1.54)
    p.box(0.34, 0.96, 0.07, DRIFT, mat=WOOD, bottom=True).move(-1.36, c, 1.54)
    for s in (-1, 1):
        p.neon([near(s * x, zr(x) - 0.31) for x in (0.06, 0.8, 1.6, 2.35)], CORAL, r=0.032, glow=7)
    glim(p, 2.95, c - 0.10, 2.10, 0.075, STARBOARD, 6.0)
    return crisp(p)



# --- 5. the Matchless ----------------------------------------------------------------------------------------------------------------------
STRIKE = "#5a3344"


def match(p, a, b, r=0.075, head=RED_, wood="#e6c88e", burnt=False, k=4):
    """A match from a to b, its head at b."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    m = p.mark()
    p.stick(a, b, r, wood, k, WOOD)
    if burnt:
        p.stick(b - d * r * 9, b, r * 1.02, "#2a2126", k, CORK, r2=r * 0.8)
    n = 7
    p.ball(r * 1.75, "#241c22" if burnt else head, n, 5, CORK, squash=1.35).move(b.x, b.y, b.z)
    return p.group(m)


def box_of_matches(p, w, h, d, c, label=None, open_=0.0, s=1, heads=5, tray="#f3ead4"):
    """A matchbox lying on its long side, standing on z = 0. open_: how far the drawer is out, on side s."""
    m = p.mark()
    p.box(w, d, h, c, mat=PAPER, side=shade(c, 0.8), top=STRIKE).move(0, d / 2, 0)
    p.sheet(rect(w, h), c, t=0.05, mat=PAPER, bevel=0.03).move(0, -0.05, 0)
    p.band(offset(rect(w, h), -0.09), 0.035, "#f7e2a8", -0.065)
    if label:
        k = h * 0.74
        p.printed(label, 0, h / 2, k, -0.075, 0, c)
    if open_ > 0:
        x0 = s * w / 2
        p.box(open_, d - 0.16, h - 0.14, tray, mat=PAPER, side=shade(tray, 0.85)).move(x0 + s * open_ / 2, d / 2, 0.05)
        for i in range(heads):
            y = 0.18 + (d - 0.36) * i / max(heads - 1, 1)
            match(p, (x0 + s * 0.02, y, h * 0.80), (x0 + s * (open_ - 0.10 + 0.05 * (i % 2)), y, h * 0.93), 0.045, (RED_, "#2f79c8", RED_, "#f2a53a", RED_)[i % 5])
    return p.group(m)


def hv_box_a():
    """North Star, safety matches-ish. Slides about. Joint under its middle."""
    p = Piece(761)
    box_of_matches(p, 2.15, 1.02, 2.0, "#c9382a", "matchbox", 0.30, -1)
    return crisp(p)


def hv_box_b():
    p = Piece(762)
    box_of_matches(p, 2.05, 0.98, 1.95, "#2f7fc0", None)
    p.printed("chalk_moon", -0.42, 0.50, 0.70, -0.075, 0, "#2f7fc0")
    p.text("NIGHT", 0.34, "#f7e9c2", 0.0, "Shrikhand-Regular", 0.42, -0.08, 0.50, 1)
    p.text("LIGHTS", 0.30, "#f7e9c2", 0.0, "Shrikhand-Regular", 0.42, -0.08, 0.20, 1)
    return crisp(p)


def hv_box_c():
    """This one says long. They are not."""
    p = Piece(763)
    box_of_matches(p, 1.62, 0.92, 1.9, "#f0b02e", None, 0.26, 1, 5)
    p.sheet(circle(0.30, 9, -0.34, 0.46), "#7a3fc0", t=0, mat=PAPER).move(0, -0.075, 0)
    p.sheet(star(0.24, 0.11, 5, -0.34, 0.46), "#fff3d6", t=0, mat=PAPER).move(0, -0.09, 0)
    p.text("LONG", 0.30, "#4a1f2a", 0.0, "RubikMonoOne-Regular", 0.30, -0.08, 0.36, 1)
    return crisp(p)


def hv_stowaway():
    """Did not buy a ticket. Joint inside the box; has a look when something flies past."""
    p = Piece(764)
    p.box(0.17, 0.17, 0.62, "#e6c88e", mat=WOOD).move(0, 0, -0.62)
    p.ball(0.24, "#e2482f", 10, 6, CORK, squash=1.15).move(0, 0, 0.12)
    looks(p, 0.24, 0.13, -0.20, "#2f8fd0", size=0.42, gap=0.44)
    return p


def hv_matchman():
    """The master of the Matchless. Has been told not to scratch his head. Joint at the neck."""
    p = Piece(765)
    p.box(0.30, 0.30, 0.55, "#2a3a6a", mat=KNIT).move(0, 0, -0.42)
    p.box(0.34, 0.34, 0.10, "#f4efe2", mat=KNIT).move(0, 0, 0.08)
    p.box(0.24, 0.24, 0.22, "#e6c88e", mat=WOOD).move(0, 0, 0.12)
    p.ball(0.42, "#e2482f", 14, 9, CORK, squash=1.10).move(0, 0, 0.66)
    looks(p, 0.42, 0.72, -0.35, "#ffb21f", s=-1, size=0.36)
    p.wire([(-0.22, -0.36, 0.45), (-0.05, -0.42, 0.42), (0.10, -0.39, 0.46)], 0.03, "#5a1a16", PLASTIC, k=4)
    skipper(p, 0.98, 0.34, s=-1, tilt=-6)
    for s in (-1, 1):
        p.wire([(s * 0.16, -0.05, 0.0), (-0.20 + s * 0.12, -0.32, -0.14), (-0.50 + s * 0.06, -0.24, 0.02)], 0.06, "#2a3a6a", KNIT, k=5)
    return crisp(p)


def hv_load():
    """Marked fragile, therefore on the crane. Joint at the end of the jib, 1.5 m of rope."""
    p = Piece(766)
    p.stick((0, 0, 0), (0, 0, -0.62), 0.028, ROPE, 4, PAPER)
    p.wire([(0, 0, -0.56), (0.10, 0, -0.66), (0.02, 0, -0.78), (-0.08, 0, -0.70)], 0.045, STEEL, TIN, k=5)
    for s in (-1, 1):
        rope(p, [(0, -0.02, -0.72), (s * 0.50, -0.42, -1.10)], 0.025)
    m = p.mark()
    p.box(1.04, 0.86, 0.80, "#c99a5c", mat=CARD, side=shade("#c99a5c", 0.8), top="#dcb27a").move(0, 0, 0)
    p.decal(rect(0.16, 0.80), "#ecd3a0", TAPE, y=-0.445)
    p.printed("fragile", 0.0, 0.42, 0.30, -0.46, -4, "#c99a5c")
    p.group(m).turn(5, "Y").move(0, 0, -1.90)
    return p


def fence(p, pts, h=0.62, r=0.028, c="#f1ead8", bars=2, mat=PLASTIC):
    """Railing: posts and wires along points on the deck."""
    m = p.mark()
    for q in pts:
        p.stick(q, (q[0], q[1], q[2] + h), r * 1.25, c, 4, mat)
    for b in range(bars):
        k = h * (1 - b * 0.45)
        p.wire([(q[0], q[1], q[2] + k) for q in pts], r, c, mat, k=4)
    return p.group(m)


def hv_freighter():
    """A ship that is a matchbox, loaded with matchboxes, steaming on matches."""
    p = Piece(767)
    c = 1.4
    R, Y_ = "#d23c2a", "#f3b530"
    st = [(-6.45, 0.05, 3.02, 0.03, 0.03, 2.05), (-6.10, 0.40, 2.94, 0.10, 0.06, 0.75), (-5.65, 0.72, 2.86, 0.34, 0.18, -0.40), (-5.1, 0.98, 2.78, 0.70, 0.42, -0.80), (-4.5, 1.18, 2.72, 1.0, 0.70, -0.95),
          (-4.02, 1.28, 2.68, 1.14, 0.85, -1.0), (-4.0, 1.28, 1.72, 1.14, 0.85, -1.0), (-2.5, 1.38, 1.62, 1.28, 1.0, -1.0), (0.5, 1.40, 1.60, 1.32, 1.05, -1.0), (3.02, 1.38, 1.66, 1.30, 1.0, -1.0), (3.04, 1.38, 2.30, 1.30, 1.0, -1.0),
          (4.8, 1.30, 2.36, 1.12, 0.7, -0.85), (5.6, 1.08, 2.42, 0.80, 0.4, -0.45), (6.05, 0.72, 2.46, 0.46, 0.2, -0.05), (6.22, 0.30, 2.48, 0.20, 0.1, 0.20)]
    h = Hull(c, st, flare=1.3, belly=2.0, soft=False)
    xs = [q[0] for q in st]
    tone = lambda i, j: [(R, PAPER), (R, PAPER), ("#f6e3ae", PAPER), (STRIKE, CORK), ("#f6e3ae", PAPER), ("#3a2a48", PLASTIC), ("#3a2a48", PLASTIC)][min(j, 6)]
    h.build(p, xs, tone, PAPER, boot=0.24, at=[1.72, 1.04, 0.97, 0.33], low=2)
    r_ = random.Random(4)
    for x in steps(-4.6, 5.0, 13):                                                    # where the last ones were struck
        a = r_.uniform(0.40, 0.55)
        q = [(x, a), (x + r_.uniform(0.25, 0.75), a + r_.uniform(0.22, 0.38))]
        p.band(q, 0.03, "#e7cdb0", 0, False)
        h.lay(p, 0.015)
    # what it says
    h.text(p, "MATCHLESS", 0.62, "#fff0c8", -0.75, 1.14, "RubikMonoOne-Regular")
    h.printed(p, "matchbox", -4.62, 1.92, 1.02, R, n=4)
    h.printed(p, "anchor", -5.62, 1.62, 0.55, R, n=1)
    p.printed("price", 0, 0, 0.55, 0, 10, R)
    p.move(4.55, 0, 1.72)
    h.lay(p, 0.03)
    # rail caps, decks
    for a, b in ((0, 6), (6, 10), (10, 15)):
        q = xs[a:b]
        H.pipe(p, h.line([x + (0.001 if x == q[0] else 0) for x in q], up=0.02), 0.07, Y_, PLASTIC, 5)
        H.pipe(p, h.line([x + (0.001 if x == q[0] else 0) for x in q], up=0.02, far=True), 0.06, shade(Y_, 0.7), PLASTIC, 4)
    h.deck(p, xs[6:10], 1.30, "#b9875a", inner="#8f2c22")
    h.deck(p, xs[0:6], lambda x: h.rail(x) - 0.12, "#c9975f", inner="#8f2c22")
    h.deck(p, xs[10:15], lambda x: h.rail(x) - 0.12, "#c9975f", inner="#8f2c22")
    p._quad((-4.0, 0.14, 1.30), (0, 2.5, 0), (0, 0, 1.38), "#b5332a", PAPER)
    p._quad((3.03, 2.7, 1.30), (0, -2.6, 0), (0, 0, 0.95), "#a02c24", PAPER)
    # bridge: a box of matches on end, its drawer pushed up
    x0, x1, y0, y1 = 3.34, 5.30, 0.42, 2.36
    p.box(x1 - x0, y1 - y0, 1.92, Y_, mat=PAPER, side=STRIKE, top=shade(Y_, 0.7)).move((x0 + x1) / 2, (y0 + y1) / 2, 2.22)
    p.sheet(rect(x1 - x0, 1.92, (x0 + x1) / 2, 2.22), Y_, t=0.05, mat=PAPER, bevel=0.03).move(0, y0 - 0.05, 0)
    p.band(offset(rect(x1 - x0, 1.92, (x0 + x1) / 2, 2.22), -0.10), 0.04, RED_, y0 - 0.065)
    p.printed("matchbox", 4.02, 3.36, 0.80, y0 - 0.075, 0, Y_)
    for x in (3.80, 4.45):
        H.port(p, x, 2.62, 0.17, HOME, "#f1ead8", y=y0 - 0.06, bolts=0)
    p.sheet(rrect(0.46, 0.98, 0.10, 4.96, 2.24), "#7a2a22", t=0.04, mat=WOOD, bevel=0.015).move(0, y0 - 0.09, 0)
    p.ball(0.035, BRASS, 6, 3, TIN).move(5.10, y0 - 0.12, 2.72)
    cabin(p, x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 4.12, 5.42, "#f6efdc", [rrect(1.42, 0.84, 0.10, 4.32, 4.40, 2)], inner="#a86a3a")
    p.box(x1 - x0 + 0.18, y1 - y0 + 0.10, 0.12, RED_, mat=PAPER).move((x0 + x1) / 2, (y0 + y1) / 2, 5.42)
    p.box(1.60, 0.10, 0.08, DRIFT, mat=WOOD, bottom=True).move(4.32, y0 + 0.02, 4.32)
    steering(p, 3.86, 4.62, -1, 1.15)
    fence(p, [(x, h.y(x, 2.2) + 0.08, h.rail(x)) for x in (3.12, 3.7, 4.3, 4.9, 5.5, 5.95)], 0.50)
    fence(p, [(x, h.y(x, 2.6) + 0.06, h.rail(x)) for x in (-4.10, -4.7, -5.3, -5.8)], 0.46)
    headlamp(p, x0 - 0.02, 5.72, 0.17, -1, y0 + 0.35, long=9.0, power=0.34, shell=BRASS)
    p.stick((x0 + 0.05, y0 + 0.50, 5.50), (x0 + 0.05, y0 + 0.50, 5.62), 0.05, BRASS, 5, TIN)
    # funnels: three of them have been used
    for i, (x, y, z, dx) in enumerate(((5.52, 1.95, 6.35, 0.22), (5.62, 1.05, 6.95, 0.40), (5.96, 1.5, 5.95, 0.34))):
        q = [(x, y, 2.2), (x + 0.02, y, z - 1.5), (x + dx * 0.35, y, z - 0.7), (x + dx, y, z)]
        H.pipe(p, q, [0.155, 0.155, 0.150, 0.125], "#e9cc92", WOOD, 5, paint=lambda i_, j: "#e9cc92" if i_ == 0 else ("#5e4038" if i_ == 1 else "#241c22"))
        p.ball(0.20, "#2a2024", 8, 6, CORK, squash=1.3).move(x + dx, y, z + 0.05)
        if i < 2:
            p.ball(0.135, ("#ff6a2a", "#ff8a3a")[i], 8, 5, NEON, squash=1.2).move(x + dx + 0.02, y - 0.10, z + 0.14)
            p.halo(x + dx, z + 0.14, 1.15, "#ff6a2a", y - 0.3, 14, 0.9, 0.137)
    p.wire([(5.35, 0.9, 3.35), (5.9, 0.85, 3.35), (6.2, 1.5, 3.35), (5.9, 2.1, 3.35)], 0.05, STEEL, TIN, k=4)
    # the derrick
    p.box(0.34, 0.34, 0.5, "#4a3a5e", mat=TIN).move(-1.42, c, 1.30)
    H.straw(p, (-1.42, c, 1.7), (-1.42, c, 5.55), 0.13, CORAL, k=8)
    glim(p, -1.42, c, 5.78, 0.13, SNOW, 6.5)
    p.stick((-1.55, c - 0.20, 2.10), (-4.35, c - 0.20, 5.35), 0.085, "#f2b02e", 6, WOOD, r2=0.06)
    p.sheet(circle(0.16, 10, -4.38, 5.38), NIGHT, t=0.10, mat=PLASTIC, bevel=0.02).move(0, c - 0.36, 0)
    rope(p, [(-1.42, c - 0.05, 5.45), (-4.32, c - 0.18, 5.45)], 0.026)
    rope(p, [(-1.42, c + 0.05, 5.45), (3.45, c, 5.50)], 0.022)
    rope(p, [(-1.42, c + 0.05, 5.40), (-6.1, c, 3.05)], 0.022)
    p.box(0.55, 0.6, 0.55, "#8d5cf0", mat=TIN).move(-1.36, 0.66, 1.30)
    # lamps: red, because it goes left
    glim(p, x0 - 0.10, y0 + 0.05, 3.95, 0.10, PORT, 6.5)
    glim(p, -6.12, c, 3.30, 0.085, SNOW, 6.0)
    p.neon(h.line([-4.8, -4.02, -2.5, 0.5, 3.02, 4.8], z=0.40, out=0.08), "#ffb648", r=0.034, glow=6)
    return crisp(p)


# --- 6. Ferry 7 --------------------------------------------------------------------------------------------------------------------------------
# A plimsoll is a canvas shoe with a rubber sole. A Plimsoll line is the mark up to which a ship may be loaded. It is loaded further.
SINKS = -3.4                                 # degrees: its heel is lower than its toe
CANVAS, RUBBER_ = "#f98a1e", "#f6f1e3"


def hv_flap():
    """The front end of the sole has come off and has a life of its own. Joint where it still holds."""
    p = Piece(771)
    o = [(0.0, 0.0), (-0.9, 0.02), (-1.42, 0.14), (-1.70, 0.42), (-1.76, 0.36), (-1.52, -0.10), (-1.1, -0.40), (0.0, -0.46)]
    p.sheet(o, RUBBER_, t=2.0, mat=PLASTIC, bevel=0.06, side_mat=PLASTIC, edge_col=shade(RUBBER_, 0.9)).move(0, 0.12, 0)
    p.band([(0, -0.23), (-1.0, -0.20), (-1.40, 0.0), (-1.62, 0.26)], 0.09, RED_, 0.10, False)
    p._quad((-1.44, 0.18, 0.15), (1.44, 0, -0.13), (0, 1.8, 0), "#b9402f", CORK)
    for i in range(6):                                                               # nails, or teeth
        x = -1.36 + i * 0.22
        p.stick((x, 0.24, 0.05 + 0.10 * (i == 0)), (x, 0.24, 0.27 + 0.08 * (i == 0)), 0.055, "#fff7e4", 4, TIN, r2=0.004)
    everything(p).turn(-13, "Y")
    return crisp(p)


def hv_gawker():
    """Season-ticket holder. Joint behind the porthole; comes up to look."""
    p = Piece(772)
    p.tube(0.20, 0.62, "#3f8f9f", 10, r2=0.22, mat=KNIT).move(0, 0, -0.66)
    p.ball(0.29, "#dcae76", 11, 7, WOOD, squash=1.1).move(0, 0, 0.16)
    looks(p, 0.29, 0.22, -0.25, "#7a4bd0", size=0.38, s=-1)
    p.sheet(circle(0.05, 8, -0.04, 0.02, sq=1.3), "#5a1d22", t=0, mat=PAPER).move(0, -0.295, 0)
    spun(p, [(0.27, 0.32), (0.31, 0.36, CORAL, KNIT), (0.30, 0.46, CORAL, KNIT), (0.16, 0.62, shade(CORAL, 0.85), KNIT), (0, 0.66, CORAL, KNIT)], 11)
    p.ball(0.08, "#fff3e0", 7, 4, KNIT).move(0, 0, 0.70)
    return crisp(p)


def hv_bailer():
    """The bilge pump: an arm, a cup, good will. Joint in the shoulder, points left."""
    p = Piece(773)
    p.wire([(0, 0, 0), (-0.30, -0.04, 0.05), (-0.58, -0.06, 0.0)], 0.085, "#2c66c8", KNIT, k=6)
    p.ball(0.11, "#dcae76", 8, 5, WOOD).move(-0.62, -0.06, 0.0)
    m = p.mark()
    spun(p, [(0, 0), (0.15, 0.0, "#f7f1e0", PLASTIC), (0.21, 0.32, "#f7f1e0", PLASTIC), (0.18, 0.32, "#c9d3d8", PLASTIC), (0.14, 0.06, "#7fc6d6", PLASTIC), (0, 0.10, "#7fc6d6", PLASTIC)], 11)
    p.tube(0.185, 0.05, RED_, 11, r2=0.195, mat=PLASTIC, open_=True).move(0, 0, 0.17)
    p.group(m).turn(20, "Y").move(-0.78, -0.08, -0.06)
    return crisp(p)


def hv_lace():
    """The loose end of a shoelace. Joint at the knot."""
    p = Piece(774)
    p.wire([(0, 0, 0), (0.03, -0.02, -0.35), (-0.02, 0, -0.75), (0.02, 0, -1.05)], 0.065, "#fbf6ea", PAPER, k=5)
    p.stick((0.02, 0, -1.02), (0.02, 0, -1.30), 0.055, "#8fe6ee", 6, PLASTIC)
    return p


def hv_shoe():
    """Ferry 7, sails when full, sinks slightly."""
    p = Piece(775)
    c = 1.4
    n = 14
    # --- the sole: heel at the right, toe at the left. The first 1.6 m of it have come off (hv_flap)
    plan = [(-4.55, 1.22), (-3.6, 1.32), (-2.4, 1.32), (-1.0, 1.24), (0.6, 1.20), (2.2, 1.26), (3.6, 1.30), (4.5, 1.16), (5.0, 0.86), (5.22, 0.40)]
    rows = [(0.62, 1.0), (0.56, 1.04), (0.34, 1.05), (0.22, 1.05), (0.02, 1.05), (-0.9, 0.96)]
    rings = [[(x + (0.10 if x > 4 else 0) * (k > 1.0), c - w * k, z) for z, k in rows] for x, w in plan]
    skin(p, rings, lambda i, j: (RUBBER_, PLASTIC) if j != 2 else (RED_, PLASTIC), PLASTIC, core=lambda i: (plan[i][0] - 0.4, c + 0.3, 0))
    p._quad((-4.55, c + 1.2, -0.9), (0, -2.4, 0), (0, 0, 1.5), shade(RUBBER_, 0.55), CORK)
    # --- the canvas: foot, then shaft
    foot = [(-6.02, 0.20, 0.42, 0.66), (-5.92, 0.52, 0.42, 1.10), (-5.62, 0.86, 0.42, 1.62), (-5.1, 1.08, 0.45, 2.02), (-4.45, 1.20, 0.50, 2.30), (-3.5, 1.26, 0.55, 2.62), (-2.5, 1.28, 0.55, 2.98), (-1.55, 1.27, 0.55, 3.42), (-0.9, 1.25, 0.55, 3.85),
            (-0.2, 1.22, 0.55, 4.62), (0.45, 1.18, 0.55, 5.38), (0.95, 1.12, 0.55, 5.98), (1.45, 1.10, 0.55, 6.06), (2.5, 1.12, 0.55, 6.10), (3.5, 1.14, 0.55, 6.16), (4.05, 1.10, 0.55, 6.20), (4.45, 1.02, 0.55, 5.2), (4.78, 0.84, 0.55, 3.4), (4.98, 0.62, 0.55, 2.0), (5.06, 0.34, 0.55, 1.2)]

    def width(x, z):
        """Half width of the canvas at a place."""
        for a, b in zip(foot, foot[1:]):
            if a[0] <= x <= b[0]:
                t = (x - a[0]) / (b[0] - a[0])
                w, lo, hi = (lerp(a[k], b[k], t) for k in (1, 2, 3))
                u = max(0.0, min(1.0, (z - lo) / max(hi - lo, 0.01)))
                # high up the shaft it is as round as a leg, down at the foot as a foot
                top = 0.10 if x < -1.0 else lerp(0.10, 0.90, smoothstep_(-1.0, 1.0, x))
                return w * (1.0 - (1.0 - top) * u ** 2.6)
        return 0.3
    near = lambda x, z: c - width(x, z)
    lay = lambda e: p.warp(lambda x, y, z: (x, near(x, z) + y - e, z))
    rr = []
    for x, w, lo, hi in foot:
        rr.append([(x, near(x, lerp(lo, hi, u)), lerp(lo, hi, u)) for u in (0, 0.16, 0.34, 0.52, 0.70, 0.86, 0.95, 1.0)])
    toe = 4                                                                            # rings of the rubber toe cap
    g0, g1 = next(i for i, q in enumerate(foot) if q[0] == -0.2), next(i for i, q in enumerate(foot) if q[0] == 3.5)
    skin(p, rr, lambda i, j: (RUBBER_, PLASTIC) if i < toe else (None if g0 <= i < g1 and j < 2 else (CANVAS, TAPE)), TAPE, core=lambda i: (foot[i][0], c + 0.3, lerp(foot[i][2], foot[i][3], 0.3)), scale=2.2)
    gap = [(q[0][0], q[0][2]) for q in rr[g0:g1 + 1]] + [(rr[g1][1][0], rr[g1][1][2])] + [(q[2][0], q[2][2]) for q in rr[g0:g1 + 1]][::-1] + [(rr[g0][1][0], rr[g0][1][2])]
    peep = [(0.10, 1.34), (0.98, 1.34), (1.86, 1.34)]
    p.sheet(gap, CANVAS, t=0, mat=TAPE, scale=2.2, holes=[circle(0.34, 14, *q) for q in peep] + [rrect(0.44, 0.62, 0.08, 3.12, 1.00, 2)])
    lay(0.0)
    p.panel(3.7, 1.5, WINDOW, HOME, 1.65, 1.05, 0.56, ((31, 0), (35, 0), (35, 1), (31, 1)))
    p._quad((-0.2, 0.25, 0.60), (3.7, 0, 0), (0, 0.85, 0), "#7a4526", WOOD)
    # the far edge of its top, the bridge of the foot
    skin(p, [[(x, near(x, hi) , hi), (x, 2 * c - near(x, hi), hi)] for x, w, lo, hi in foot[:9]], lambda i, j: (RUBBER_, PLASTIC) if i < toe else (shade(CANVAS, 1.05), TAPE), TAPE, core=lambda i: (foot[i][0], c, -4), axes="xy")
    # heel strip, seams
    for q in ([(-4.42, 0.62), (-4.36, 1.4), (-4.40, 2.28)], [(-1.62, 0.62), (-1.1, 1.6), (-0.3, 2.7), (0.75, 4.2), (1.45, 5.9)], [(3.62, 0.62), (3.80, 2.6), (3.72, 4.6), (3.62, 6.1)]):
        P = []
        for a, b in zip(q, q[1:]):
            P += [(lerp(a[0], b[0], t / 4), lerp(a[1], b[1], t / 4)) for t in range(4)]
        p.stitch(P + [q[-1]], 0, "#fff0d0", 0.17, 0.12, 0.045, False)
        lay(0.02)
    # eyelets and laces: seven, naturally
    eyes = [(-0.98, 3.20), (-0.60, 3.62), (-0.22, 4.06), (0.16, 4.50), (0.54, 4.94), (0.92, 5.38), (1.26, 5.76)]
    edge = [(-1.42, 3.58), (-1.02, 3.86), (-0.62, 4.26), (-0.24, 4.68), (0.14, 5.12), (0.50, 5.52), (0.86, 5.94)]
    for i, (x, z) in enumerate(eyes):
        y = near(x, z)
        p.wire([(x + math.cos(math.tau * k / 9) * 0.10, y - 0.05, z + math.sin(math.tau * k / 9) * 0.10) for k in range(9)], 0.038, "#e9eef2", TIN, True, 4)
        a = edge[i]
        p.wire([(x, y - 0.03, z), (lerp(x, a[0], 0.6), min(y, near(a[0] + 0.1, a[1] - 0.2)) - 0.07, lerp(z, a[1], 0.6)), (a[0], near(a[0] + 0.08, a[1] - 0.1), a[1] + 0.02), (a[0] - 0.02, c, a[1] + 0.10)], 0.062, "#fbf6ea", PAPER, k=5)
        if i < 6:
            b = edge[i + 1]
            p.wire([(x, y - 0.045, z), (lerp(x, b[0], 0.55), near(lerp(x, b[0], 0.55), lerp(z, b[1], 0.55)) - 0.06, lerp(z, b[1], 0.55)), (b[0] - 0.05, near(b[0] + 0.05, b[1] - 0.12), b[1] - 0.05)], 0.055, "#e9e2d0", PAPER, k=4)
    kx, kz = 0.80, 6.10                                                                 # the bow
    for s in (-1, 1):
        q = bend3([(kx, 0.60, kz), (kx + s * 0.30, 0.42, kz + 0.36), (kx + s * 0.74, 0.36, kz + 0.46), (kx + s * 0.96, 0.38, kz + 0.22), (kx + s * 0.70, 0.44, kz - 0.02), (kx + s * 0.28, 0.52, kz - 0.06), (kx, 0.60, kz)], 3)
        p.wire(q, 0.064, "#fbf6ea", PAPER, k=5)
    p.ball(0.15, "#fbf6ea", 8, 5, PAPER).move(kx, 0.46, kz + 0.02)
    # --- lining, and what stands in the opening
    top = [q for q in foot if q[0] >= 0.95 and q[3] > 5.9]
    skin(p, [[(x, 2 * c - near(x, hi), hi + 0.06), (x, 2 * c - near(x, hi) - 0.02, 5.2)] for x, w, lo, hi in top], "#d9f0ea", KNIT, core=lambda i: (2, 9, 5.5))
    H.pipe(p, [(x, near(x, hi) - 0.01, hi + 0.03) for x, w, lo, hi in top], 0.10, "#f7efe0", PAPER, 6)
    H.pipe(p, [(x, 2 * c - near(x, hi), hi + 0.03) for x, w, lo, hi in top], 0.10, "#d9ccb4", PAPER, 5)
    p._quad((0.95, 0.45, 5.72), (3.1, 0, 0.1), (0, 1.9, 0), "#8a5a34", WOOD)
    x0, x1 = 1.30, 2.62                                                                # the bridge
    cabin(p, x0, x1, 0.62, 2.0, 5.75, 7.30, "#fbf5e4", [rrect(0.94, 0.66, 0.08, 1.92, 6.42, 2)], inner="#a86a3a")
    p.box(x1 - x0 + 0.26, 1.70, 0.12, RED_, mat=PLASTIC).move((x0 + x1) / 2, 1.30, 7.30)
    steering(p, 1.72, 6.56, -1, 1.0)
    headlamp(p, x0 - 0.12, 7.60, 0.17, -1, 0.85, long=9.0, power=0.34, shell="#e9eef2")
    p.stick((x0 + 0.02, 1.0, 7.40), (x0 + 0.02, 1.0, 7.52), 0.05, STEEL, 5, TIN)
    lathe_ = [(0.40, 0.0), (0.44, 0.06, "#e6c88e", WOOD), (0.44, 0.22, "#e6c88e", WOOD), (0.30, 0.28, "#e6c88e", WOOD), (0.34, 0.80, CORAL, KNIT), (0.36, 1.10, "#fbf5e4", KNIT), (0.30, 1.56, CORAL, KNIT), (0.42, 1.62, "#e6c88e", WOOD), (0.44, 1.80, "#e6c88e", WOOD), (0.24, 1.82, shade("#e6c88e", 0.6), WOOD), (0.20, 1.60, "#1a141c", PLASTIC), (0, 1.60, "#1a141c", PLASTIC)]
    spun(p, lathe_, 16, 3.38, 1.35, 5.80)                                                # funnel: a reel of thread
    # --- lit windows, three storeys of them
    p_ = lambda x, z, r, g: (H.port(p, x, z, r, g, "#f7efe0", y=near(x, z) + 0.01, bolts=0))
    for i, x in enumerate((-3.62, -2.60, -1.58)):
        p_(x, 1.36, 0.27, (HOME, "#8fe7ff", HOME)[i])
    for x, z, w, k in ((0.95, 2.72, 0.80, 3), (2.10, 2.72, 0.80, 7), (3.22, 2.72, 0.62, 12), (1.78, 4.18, 0.74, 21), (2.84, 4.18, 0.70, 5)):
        m = p.mark()
        o = rrect(w + 0.16, 0.86, 0.10, 0, -0.08, 2)
        p.sheet(o, "#fbf5e4", t=0.09, mat=PAPER, bevel=0.025, holes=[rrect(w, 0.70, 0.06, 0, 0, 1)]).move(0, -0.09, 0)
        p.panel(w, 0.70, WINDOW, HOME if k != 7 else "#8fe7ff", 0, -0.03, 0, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        p.box(w + 0.30, 0.16, 0.06, "#fbf5e4", mat=PAPER, bottom=True).move(0, -0.12, -0.13)
        p.group(m).move(x, near(x, z + 0.3) - 0.02, z)
    # open portholes: here they look out (hv_gawker), and a hatch for the one who bails
    for x, z in peep:
        p.wire([(x + math.cos(math.tau * k / 16) * 0.36, near(x, z) - 0.04, z + math.sin(math.tau * k / 16) * 0.36) for k in range(16)], 0.065, "#f7efe0", PLASTIC, True, 5)
    p.wire([(q[0], near(3.12, 1.3) - 0.03, q[1]) for q in rrect(0.50, 0.68, 0.08, 3.12, 0.97, 2)], 0.045, "#f7efe0", PLASTIC, True, 4)
    p.wire([(4.12, c, 6.10), (4.42, c, 6.45), (4.52, c, 6.20), (4.36, c, 5.75)], 0.07, "#f7efe0", DENIM, k=5)                       # to pull it on with
    # the dark behind the loose sole
    p.sheet([(-5.92, 0.50), (-5.70, 0.10), (-5.1, -0.22), (-4.50, -0.30), (-4.50, 0.50)], "#4a1a22", t=0, mat=PAPER).move(0, 1.0, 0)
    # --- what it is called, how far it may sink, how far it does
    x, r, y = -3.2, 0.27, c - 1.40                                                       # the Plimsoll line, half under water
    p.band(circle(r, 18, x, -0.10), 0.055, NIGHT, y - 0.02)
    p.band([(x - 0.46, -0.10), (x + 0.46, -0.10)], 0.06, NIGHT, y - 0.025, False)
    for dz in (0.22, 0.12, 0.0):
        p.band([(x + 0.62, -0.10 + dz), (x + 0.86, -0.10 + dz)], 0.045, NIGHT, y - 0.022, False)
    p.band([(x + 0.62, -0.16), (x + 0.62, 0.14)], 0.045, NIGHT, y - 0.022, False)
    p.text("FERRY", 0.66, "#fff3dc", 0.0, "RubikMonoOne-Regular", -2.62, 0, 1.86, 1)
    lay(0.03)
    b = p.mark()                                                                     # the big seven
    p.sheet(rrect(1.12, 1.46, 0.16, 0, 0, 3), "#1c2350", t=0.10, mat=PLASTIC, bevel=0.03)
    p.neon([(-0.30, 1.14), (0.30, 1.14), (0.24, 0.94), (-0.02, 0.56), (-0.08, 0.26)], CORAL, r=0.065, y=-0.10, glow=6)
    p.group(b).move(-3.55, 1.30, 2.74)
    for x in (-3.85, -3.25):
        p.stick((x, 1.36, 2.4), (x, 1.36, 2.9), 0.05, STEEL, 5, TIN)
    # promenade on the toe
    # it leaks: plasters, and a pipe over the side
    for x, z, d in ((3.30, 2.02, 24), (-2.10, 0.98, -24)):
        m = p.mark()
        p.sheet(rrect(0.95, 0.30, 0.14, 0, -0.15, 3), "#e8b48c", t=0, mat=PAPER)
        p.sheet(rect(0.30, 0.30, 0, -0.15), "#f6dcc2", t=0, mat=PAPER).move(0, -0.012, 0)
        p.group(m).turn(d, "Y").move(x, 0, z)
        lay(0.022)
    H.pipe(p, [(3.95, near(3.95, 1.5) + 0.2, 1.52), (3.98, near(3.98, 1.5) - 0.18, 1.52), (4.02, near(4.0, 1.5) - 0.30, 1.40), (4.04, near(4.0, 1.5) - 0.34, 1.20)], 0.11, "#c9d3d8", TIN, 7)
    # lamps
    glim(p, x0 - 0.10, 0.70, 7.02, 0.10, PORT, 6.5)
    glim(p, -5.30, c, 2.10, 0.095, SNOW, 6.0)
    p.neon([(x, c - w * 1.05 - 0.05, 0.60) for x, w in plan[1:8]], "#ffb648", r=0.040, glow=6)
    return crisp(trim(p, SINKS), 38)


# --- 7. the four o'clock ----------------------------------------------------------------------------------------------------------------------------
ROSE_, GOLD2 = "#ee5a90", "#e9b94a"


def hv_teabag():
    """Captain of a teapot. Tries not to think about it. Joint at its foot."""
    p = Piece(781)
    o = smooth([(-0.42, 0.0), (0.42, 0.0), (0.50, 0.30), (0.36, 0.98), (0.10, 1.16), (-0.10, 1.16), (-0.36, 0.98), (-0.50, 0.30)], 1)
    p.sheet(o, "#f4ead2", t=0.40, mat=PAPER, bevel=0.14, side_mat=PAPER).move(0, -0.20, 0)
    p.sheet(smooth([(-0.37, 0.05), (0.37, 0.05), (0.43, 0.30), (0.34, 0.50), (0.12, 0.44), (-0.12, 0.52), (-0.34, 0.46), (-0.43, 0.28)], 1), "#b9743a", t=0, mat=CORK).move(0, -0.215, 0)
    p.band(offset(o, -0.055), 0.03, "#d9c8a0", -0.208)
    looks(p, 0.44, 0.74, -0.17, "#3f8f5a", s=-1, size=0.40, gap=0.40)
    p.wire([(-0.18, -0.25, 0.42), (-0.10, -0.26, 0.47), (-0.02, -0.26, 0.42), (0.06, -0.26, 0.47)], 0.026, "#5a2a1c", PLASTIC, k=4)      # not a confident smile
    p.wire([(0.0, 0, 1.12), (0.12, -0.02, 1.36), (0.42, -0.06, 1.30), (0.55, -0.08, 0.95)], 0.018, "#fbf6ea", PAPER, k=3)
    p.sheet(rrect(0.30, 0.34, 0.04, 0.56, 0.60, 1), CORAL, t=0.03, mat=PAPER, bevel=0).move(0, -0.10, 0)
    p.sheet(circle(0.09, 9, 0.56, 0.78), "#fff3d6", t=0, mat=PAPER).move(0, -0.12, 0)
    skipper(p, 1.08, 0.30, s=-1, tilt=-7)
    for s in (-1, 1):
        p.wire([(-0.34, s * 0.10, 0.52), (-0.58, s * 0.26 - 0.05, 0.40), (-0.78, s * 0.22, 0.52)], 0.05, "#f4ead2", PAPER, k=5)
    everything(p).size(1.32)
    return crisp(p)


def hv_sugar():
    """Two lumps, please. Joint at its foot."""
    p = Piece(782)
    p.box(0.56, 0.56, 0.54, "#fbfaf4", mat=PAPER, side="#dfe3ea", top="#ffffff").move(0, 0, 0)
    looks(p, 0.30, 0.33, -0.28, "#4f7ae4", s=-1, size=0.40)
    p.sheet(circle(0.045, 8, -0.05, 0.13), "#8a2f3a", t=0, mat=PAPER).move(0, -0.29, 0)
    for s in (-1, 1):
        p.wire([(s * 0.28, -0.12, 0.22), (s * 0.42, -0.24, 0.32), (s * 0.36, -0.32, 0.42)], 0.032, "#e9ecf2", PAPER, k=4)
    everything(p).size(1.22)
    return p


def hv_lid():
    """Has something to say when the water boils. Joint in the middle of the opening."""
    p = Piece(783)
    m = p.mark()
    spun(p, [(0.94, -0.06), (0.98, 0.02, GOLD2, TIN), (0.92, 0.10, GOLD2, TIN), (0.72, 0.34, ROSE_, PLASTIC), (0.34, 0.50, ROSE_, PLASTIC), (0.16, 0.54, ROSE_, PLASTIC), (0.13, 0.62, GOLD2, TIN), (0.24, 0.74, GOLD2, TIN), (0.22, 0.92, shade(GOLD2, 1.2), TIN), (0, 0.98, shade(GOLD2, 1.2), TIN)], 20)
    p.group(m).size(1, 0.80, 1)
    for a in (-120, -75, -30):
        q = math.radians(a)
        p.ball(0.085, "#fff4ea", 7, 2, PLASTIC, z1=0.5).turn(28, "X").move(math.cos(q) * 0.66, math.sin(q) * 0.66 * 0.80, 0.36)
    return crisp(p)


def hv_spoons():
    """The paddle wheel: eight boards and eight teaspoons. r = 1.6, joint in the axle, seen from its near side."""
    p = Piece(784)
    for s, y in ((1, -0.62), (0, 0.62)):
        p.wire([(math.cos(math.tau * i / 28) * 1.02, y, math.sin(math.tau * i / 28) * 1.02) for i in range(28)], 0.062, "#d99a52" if s else "#8f6236", WOOD, True, 5)
    p.wire([(math.cos(math.tau * i / 16) * 0.42, -0.62, math.sin(math.tau * i / 16) * 0.42) for i in range(16)], 0.055, "#d99a52", WOOD, True, 5)
    for i in range(8):
        m = p.mark()
        p.box(0.07, 1.30, 0.44, shade("#c98d4a", 0.95 + 0.08 * (i % 2)), mat=WOOD, bottom=True).move(0, 0, 1.08)
        p.stick((0, -0.70, 0.10), (0, -0.70, 1.10), 0.042, "#e4eaf0", 5, TIN)
        k = p.mark()
        p.ball(0.205, "#eef3f7", 9, 5, TIN, squash=1.5).size(1, 0.42, 1)
        for f in {f for v in p.last for f in v.link_faces}:
            f.smooth = True
        p.group(k).turn(26, "Z").move(0, -0.72, 1.34)
        p.group(m).turn(45 * i, "Y")
    p.tube(0.20, 1.7, GOLD2, 10, mat=TIN, axis="Y").move(0, 0.80, 0)
    p.sheet(cog(0.24, 10, 0.03), RED_, t=0.08, mat=PLASTIC, bevel=0.02).move(0, -0.98, 0)
    p.ball(0.09, STEEL, 7, 4, TIN).move(0.52, -0.86, 0)                                       # the crank pin
    p.stick((0, -0.80, 0), (0.52, -0.80, 0), 0.075, "#8f6236", 5, WOOD)
    return crisp(p)


def hv_rod():
    """From the crank to the crosshead. Joint at the crank, 2.1 m long, points left."""
    p = Piece(785)
    p.stick((0, 0, 0), (-2.1, 0, 0), 0.065, GOLD2, 6, TIN)
    for x in (0.0, -2.1):
        p.tube(0.12, 0.14, STEEL, 9, mat=TIN, axis="Y").move(x, 0.07, 0)
    return p


def hv_piston():
    """Slides in the cylinder. Joint at the crosshead."""
    p = Piece(786)
    p.stick((0, 0, 0), (-1.35, 0, 0), 0.05, "#eef3f7", 6, TIN)
    p.box(0.22, 0.24, 0.26, STEEL, mat=TIN, bottom=True).move(0, 0, -0.13)
    return p


def hv_teapot():
    """The Four O'Clock: a steamer in the strict sense."""
    p = Piece(787)
    c = 1.4
    WD = "#8c3f34"
    st = [(-5.35, 0.06, 1.72, 0.03, 0.03, 0.95), (-5.1, 0.40, 1.52, 0.18, 0.10, 0.05), (-4.6, 0.82, 1.30, 0.60, 0.35, -0.45), (-3.8, 1.16, 1.12, 1.02, 0.7, -0.75), (-2.4, 1.36, 1.02, 1.28, 0.9, -0.9), (0.2, 1.40, 0.98, 1.32, 1.0, -0.9), (2.2, 1.36, 1.02, 1.26, 0.9, -0.85), (3.0, 1.30, 1.08, 1.18, 0.8, -0.75)]
    h = Hull(c, st, flare=1.2, belly=2.0)
    xs = [-5.35, -5.25, -5.1, -4.85, -4.6, -4.2, -3.8, -3.1, -2.4, -1.1, 0.2, 1.2, 2.2, 3.0]
    h.build(p, xs, lambda i, j: [(GOLD2, TIN), (WD, WOOD), (WD, WOOD), (GOLD2, TIN), ("#5e2740", WOOD), ("#5e2740", WOOD)][min(j, 5)], WOOD, boot=0.20, fr=(1.0, 0.94, 0.5, 0.05, 0.0), low=2)
    # a doily, because this is a proper establishment
    n = 17
    a0, a1 = -4.9, 2.95
    w = (a1 - a0) / n
    for i in range(n):
        x = a0 + w * i
        rl = lambda q: h.rail(q) - 0.03
        o = [(x, rl(x)), (x, rl(x) - 0.24)] + [(x + w * t, rl(x + w * t) - 0.24 - 0.20 * math.sin(math.pi * t)) for t in (0.2, 0.4, 0.6, 0.8)] + [(x + w, rl(x + w) - 0.24), (x + w, rl(x + w))]
        p.sheet(o, "#fdf8ee", t=0, mat=PAPER)
        h.lay(p, 0.022)
        for (dx, dz, r) in ((0.5, -0.25, 0.060), (0.26, -0.14, 0.034), (0.74, -0.14, 0.034)):
            q = x + w * dx
            p.sheet(circle(r, 6, q, rl(q) + dz), WD, t=0, mat=WOOD)
            h.lay(p, 0.034)
    h.text(p, "THE FOUR O'CLOCK", 0.34, "#ffe3a0", -0.85, 0.28, "Shrikhand-Regular")
    H.pipe(p, h.line(xs, up=0.03), 0.065, GOLD2, TIN, 5)
    H.pipe(p, h.line(xs, up=0.03, far=True), 0.06, shade(GOLD2, 0.7), TIN, 4)
    h.deck(p, xs, 0.92, "#c98d5a", inner=shade(WD, 0.8))
    # --- the pot
    cx, cy, sy = -0.72, 1.44, 0.79
    prof = [(1.10, 0.94), (1.18, 1.00, GOLD2, TIN), (1.10, 1.12, GOLD2, TIN), (1.46, 1.42, ROSE_, PLASTIC), (1.72, 1.80, ROSE_, PLASTIC), (1.86, 2.24, ROSE_, PLASTIC), (1.90, 2.68, ROSE_, PLASTIC), (1.82, 3.12, ROSE_, PLASTIC), (1.62, 3.52, ROSE_, PLASTIC), (1.34, 3.86, ROSE_, PLASTIC), (1.08, 4.08, ROSE_, PLASTIC), (1.00, 4.16, GOLD2, TIN), (1.00, 4.25, GOLD2, TIN), (0.80, 4.20, "#6a1f3e", PLASTIC)]
    m = p.mark()
    spun(p, prof, 30, sharp=42)
    p.group(m).size(1, sy, 1).move(cx, cy, 0)

    def R(z):
        for a, b in zip(prof, prof[1:]):
            if a[1] <= z <= b[1]:
                return lerp(a[0], b[0], (z - a[1]) / max(b[1] - a[1], 1e-5))
        return 1.0
    pot = lambda x, z: cy - sy * math.sqrt(max(R(z) ** 2 - (x - cx) ** 2, 0.0))
    on = lambda e: p.warp(lambda x, y, z: (x, pot(x, z) + y - e, z))
    for z, k, off in ((1.55, 5, 0.0), (3.62, 5, 0.0), (3.24, 4, 0.0), (1.94, 6, 0.0)):
        for i in range(k):
            a = math.radians(-90 + (i - (k - 1) / 2) * (150 / k))
            x = cx + math.cos(a) * R(z) * 0.985
            r = 0.135
            p.sheet(circle(r * (1 if abs(x - cx) < R(z) * 0.6 else 0.8), 12, x, z), "#fff4ea", t=0, mat=PLASTIC)
            on(0.02)
    lz = steps(-1.0, 1.0, 16)
    for a in (-52, 0, 52):                                                                # three round windows with somebody at home
        q = math.radians(a)
        z = 2.60
        m = p.mark()
        H.port(p, 0, 0, 0.33, (HOME, "#ffd9a0", HOME)[(a + 52) // 52], GOLD2, bolts=0)
        p.group(m).turn(a * 0.86, "Z").move(cx + math.sin(q) * (R(z) + 0.02), cy - math.cos(q) * (R(z) + 0.02) * sy, z)
    # spout and handle
    sp = bend3([(cx - 1.45, cy, 2.00), (cx - 2.10, cy - 0.05, 2.28), (cx - 2.58, cy - 0.08, 2.95), (cx - 2.88, cy - 0.10, 3.72), (cx - 3.24, cy - 0.10, 4.34), (cx - 3.50, cy - 0.10, 4.56)], 2)
    H.pipe(p, sp, [0.62, 0.58, 0.50, 0.43, 0.37, 0.32, 0.28, 0.25, 0.235, 0.25, 0.29], ROSE_, PLASTIC, 11)
    H.pipe(p, [(cx - 3.42, cy - 0.10, 4.49), (cx - 3.55, cy - 0.10, 4.60)], 0.305, GOLD2, TIN, 11)
    q = bend3([(cx + 1.56, cy, 3.42), (cx + 2.18, cy, 3.92), (cx + 2.78, cy, 3.62), (cx + 2.92, cy, 2.86), (cx + 2.52, cy, 2.10), (cx + 1.70, cy, 1.74)], 4)
    H.pipe(p, q, 0.18, ROSE_, PLASTIC, 9)
    H.pipe(p, q[7:16], 0.215, "#f6e2b8", PAPER, 9)
    # --- engine: cylinder on the deck, beams that hold the wheel
    p.box(1.7, 0.75, 0.22, "#4a3a5e", mat=TIN).move(1.95, 0.72, 0.92)
    p.tube(0.27, 1.15, GOLD2, 12, mat=TIN, axis="X", lid=shade(GOLD2, 1.2)).move(1.10, 0.48, 1.38)
    for x in (1.14, 1.66, 2.20):
        p.tube(0.31, 0.09, "#8f6236", 12, mat=TIN, axis="X", lid="#8f6236").move(x, 0.48, 1.38)
    for y in (0.62, 2.42):
        p.box(2.3, 0.16, 0.26, shade(WD, 1.1), mat=WOOD, bottom=True).move(3.95, y, 0.98)
        p.box(0.30, 0.24, 0.42, GOLD2, mat=TIN, bottom=True).move(4.76, y, 0.94)
    p.stick((3.0, 0.62, 0.45), (4.4, 0.62, 1.02), 0.07, shade(WD, 0.9), 4, WOOD)
    # wheel on the foredeck, bench for the sugar
    p.box(0.10, 0.10, 0.62, GOLD2, mat=TIN).move(-3.98, 0.80, 0.92)
    p.wire([(-3.98 + math.cos(math.tau * i / 12) * 0.10, 0.80 + math.sin(math.tau * i / 12) * 0.30, 1.62 + math.cos(math.tau * i / 12) * 0.30) for i in range(12)], 0.045, "#8f6236", WOOD, True, 5)
    p.box(1.15, 0.62, 0.52, DRIFT, mat=WOOD).move(-4.56, 1.42, 0.92)
    headlamp(p, -5.26, 1.96, 0.15, -1, c - 0.14, long=7.0, power=0.32, shell=GOLD2)
    glim(p, -2.30, 0.16, 1.34, 0.10, PORT, 6.5)
    p.neon([(cx + math.cos(math.radians(a)) * 1.16, cy + math.sin(math.radians(a)) * 1.16 * sy, 1.06) for a in range(180, 361, 15)], "#ff9a4a", r=0.045, glow=7)
    return crisp(p)


def bend3(pts, n=3):
    """A smooth line through 3D points."""
    P = [Vector(q) for q in pts]
    out = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        m0 = (P[i + 1] - P[i - 1]) / 2 if i else b - a
        m1 = (P[i + 2] - P[i]) / 2 if i + 2 < len(P) else b - a
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(a * (2 * t3 - 3 * t2 + 1) + m0 * (t3 - 2 * t2 + t) + b * (3 * t2 - 2 * t3) + m1 * (t3 - t2)))
    return out + [tuple(P[-1])]



# --- overhead: High Five Airways ----------------------------------------------------------------------------------------------------------
GLOVE = "#ffd23e"


def _finger(p, l, r, deg=0.0, c=GLOVE):
    """One finger of a rubber glove, standing on the origin."""
    m = p.mark()
    H.pipe(p, [(0, 0, -0.20), (0, 0, l * 0.30), (0.02, 0, l * 0.62), (0.03, 0, l * 0.86), (0.03, 0, l * 0.97), (0.03, 0, l)], [r * 1.05, r, r * 0.97, r * 0.86, r * 0.52, r * 0.12], c, PLASTIC, 11, caps=False)
    for z in (0.36, 0.64):                                             # it has been used
        p.wire([(math.cos(math.radians(a)) * r * 1.0, math.sin(math.radians(a)) * r * 1.0, l * z + 0.014 * math.sin(a * 0.05)) for a in (200, 235, 270, 305, 340)], 0.016, shade(c, 0.86), PLASTIC, k=3)
    p.group(m).size(1, 0.86, 1)
    return p.turn(deg, "Y") if deg else p


def hv_finger():
    """The two in the middle. Joint in the palm."""
    return _finger(Piece(791), 1.72, 0.37)


def hv_finger_l():
    return _finger(Piece(792), 1.45, 0.35, -13)


def hv_finger_r():
    return _finger(Piece(793), 1.30, 0.32, 15)


def hv_thumb():
    return _finger(Piece(794), 1.42, 0.38, 48)


def hv_glove():
    """A washing-up glove that has seen the world. Its cuff is at z = 0, the candle under it."""
    p = Piece(795)
    c = 1.2
    m = p.mark()
    spun(p, [(0.70, 0.02), (0.74, 0.10, "#fbf4e0", PLASTIC), (0.75, 0.40, "#fbf4e0", PLASTIC), (0.74, 0.46, shade(GLOVE, 0.8), PLASTIC), (0.72, 0.85, GLOVE, PLASTIC), (0.80, 1.25, GLOVE, PLASTIC), (1.05, 1.75, GLOVE, PLASTIC), (1.29, 2.30, GLOVE, PLASTIC), (1.36, 2.85, GLOVE, PLASTIC), (1.24, 3.35, GLOVE, PLASTIC),
             (0.92, 3.72, GLOVE, PLASTIC), (0.45, 3.90, GLOVE, PLASTIC), (0, 3.94, GLOVE, PLASTIC)], 24, sharp=50)
    p.group(m).size(1, 0.76, 1).move(0, c, 0)
    H.pipe(p, [(math.cos(math.tau * i / 22) * 0.75, c + math.sin(math.tau * i / 22) * 0.57, 0.05) for i in range(22)], 0.085, "#fbf4e0", PLASTIC, 6, True)
    rx = [(0.0, 0.72), (0.85, 0.72), (1.25, 0.80), (1.75, 1.05), (2.30, 1.29), (2.85, 1.36), (3.35, 1.24), (3.72, 0.92), (3.94, 0.1)]

    def R(z):
        for a, b in zip(rx, rx[1:]):
            if a[0] <= z <= b[0]:
                return lerp(a[1], b[1], (z - a[0]) / (b[0] - a[0]))
        return 0.1
    on = lambda e: p.warp(lambda x, y, z: (x, c - 0.76 * math.sqrt(max(R(z) ** 2 - x * x, 0.0)) + y - e, z))
    p.text("HIGH", 0.82, "#d9331f", 0.0, "Shrikhand-Regular", 0.02, 0, 2.72, 2)
    on(0.03)
    p.text("FIVE", 0.82, "#d9331f", 0.0, "Shrikhand-Regular", -0.02, 0, 2.02, 2)
    on(0.03)
    p.text("AIRWAYS", 0.27, "#2c5fc0", 0.0, "BarlowCondensed-Bold", 0.0, 0, 1.62, 1)
    on(0.03)
    p.wire([(-0.66, 0, 1.40), (-0.30, 0, 1.28), (0.10, 0, 1.30), (0.52, 0, 1.46)], 0.026, shade(GLOVE, 0.78), PLASTIC, k=4)
    on(0.0)
    # what keeps it up: a candle, held by three wires
    for a in (200, 270, 340):
        q = math.radians(a)
        p.stick((math.cos(q) * 0.70, c + math.sin(q) * 0.53, 0.02), (math.cos(q) * 0.16, c + math.sin(q) * 0.14, -0.62), 0.022, STEEL, 4, TIN)
    spun(p, [(0, -0.74), (0.24, -0.74, BRASS, TIN), (0.26, -0.66, BRASS, TIN), (0.17, -0.66, shade(BRASS, 0.7), TIN), (0.17, -0.34, "#f6efe0", PLASTIC), (0, -0.32, "#fff8ea", PLASTIC)], 12, 0, c, 0)
    p.ball(0.13, "#ffb14a", 9, 7, NEON, squash=1.9).move(0, c, -0.10)
    p.halo(0, -0.08, 1.35, "#ff9a3a", c - 0.62, 16, 1.0, 0.137)
    glim(p, -0.80, c - 0.22, 0.34, 0.075, PORT, 6.0)
    glim(p, 0.80, c - 0.22, 0.34, 0.075, STARBOARD, 6.0)
    return crisp(p, 46)


def hv_basket():
    """First class. Joint in the middle of the cuff; hangs three metres below, with everybody in it."""
    p = Piece(796)
    for x, y in ((-0.50, -0.30), (0.50, -0.30), (-0.46, 0.32), (0.46, 0.32)):
        rope(p, [(x, y, 0.0), (x * 1.16, y * 1.25, -1.0), (x * 1.24, y * 1.35, -2.12)], 0.024)
    W_ = "#b9803f"
    z0, z1 = -2.95, -2.10
    m = p.mark()
    p.box(1.14, 0.84, z1 - z0, "#6e4522", mat=WOOD, taper=1.14, top="#3a2216", bottom=True).move(0, 0, z0)
    n = 5
    for i in range(n):                                                 # wicker
        z = z0 + 0.09 + (z1 - z0 - 0.16) * i / (n - 1)
        k = 1 + 0.14 * (z - z0) / (z1 - z0)
        hw, hd = 0.57 * k + 0.015, 0.42 * k + 0.015
        p.wire([(-hw, hd, z), (-hw, -hd, z), (hw, -hd, z), (hw, hd, z)], 0.062, shade(W_, 1.0 + 0.12 * (i % 2)), WOOD, k=5)
    for x in (-0.50, -0.17, 0.17, 0.50):
        p.stick((x, -0.47, z0 + 0.02), (x * 1.13, -0.53, z1 + 0.02), 0.035, shade(W_, 0.8), 4, WOOD)
    p.wire([(-0.67, 0.48, z1 + 0.02), (-0.67, -0.50, z1 + 0.02), (0.67, -0.50, z1 + 0.02), (0.67, 0.48, z1 + 0.02)], 0.085, "#e2b26e", WOOD, k=6)
    for x, c in ((-0.40, CORAL), (0.02, "#2f9f98"), (0.42, "#8a5cf0")):     # ballast
        p.ball(0.135, c, 8, 5, KNIT, squash=1.25).move(x, -0.62, z1 - 0.36)
        rope(p, [(x, -0.58, z1), (x, -0.62, z1 - 0.20)], 0.02)
    # the pilot, and somebody who came for the view
    k = p.mark()
    r = 0.30
    spun(p, [(0, -0.30), (r * 0.9, -0.30, "#7a4526", DENIM), (r, 0.10, "#7a4526", DENIM), (r * 1.05, 0.16, "#fbf4e0", KNIT), (r * 1.05, 0.26, "#fbf4e0", KNIT), (r * 0.98, 0.28, "#c99a62", CORK), (r, 0.66, "#c99a62", CORK), (r * 1.10, 0.68, "#7a4526", DENIM), (r * 1.06, 0.86, "#7a4526", DENIM), (r * 0.6, 1.02, "#7a4526", DENIM), (0, 1.05, "#7a4526", DENIM)], 14)
    looks(p, r, 0.50, -r * 0.90, "#2f8fd0", size=0.42, gap=0.46)
    p.wire([(-0.22, -0.25, 0.80), (0.0, -0.35, 0.82), (0.22, -0.25, 0.80)], 0.055, "#2a2636", PLASTIC, k=4)
    p.group(k).move(-0.28, -0.02, z1 + 0.08)
    k = p.mark()
    p.ball(0.24, "#cfd6e2", 10, 7, KNIT).move(0, 0, 0.16)
    for s in (-1, 1):
        p.ball(0.12, "#cfd6e2", 8, 4, KNIT).move(s * 0.19, 0.02, 0.38)
        p.ball(0.075, "#f2a6b4", 7, 2, KNIT, z1=0.5).turn(90, "X").move(s * 0.19, -0.08, 0.38)
    p.eye(0.09, 0.22, 0.075, -0.20, "#2b2440", n=10)
    p.eye(-0.07, 0.23, 0.065, -0.21, "#2b2440", n=10)
    p.ball(0.04, "#e0506a", 6, 3, PLASTIC).move(0.02, -0.26, 0.12)
    p.stick((0.16, -0.16, 0.14), (0.62, -0.24, 0.26), 0.055, BRASS, 7, TIN, r2=0.085)
    p.group(k).move(0.26, -0.06, z1 + 0.12)
    p.group(m)
    return crisp(p)


# --- and the gulls -------------------------------------------------------------------------------------------------------------------------------
def hv_gull():
    """Last week's paper, a clothes peg, no manners. Joint in the middle; the wings are pieces of their own."""
    p = Piece(797)
    W_, G = "#f6f4ee", "#c4ced8"
    y = 0.0
    H.pipe(p, [(-1.02, y, 0.10), (-0.72, y, 0.05), (-0.30, y, 0.0), (0.18, y, 0.0), (0.56, y, 0.10), (0.80, y, 0.26), (0.98, y, 0.34)], [0.07, 0.20, 0.30, 0.32, 0.26, 0.22, 0.16], W_, NEWS, 9, scale=2.2)
    p.warp(lambda a, b, d: (a, b * 0.86, d))
    p.ball(0.26, "#fbfaf5", 11, 7, PAPER).move(1.02, y, 0.42)
    # tail: three strips cut with scissors
    for i, d in enumerate((-14, 0, 14)):
        p.poly([(-0.86, -0.10 + 0.10 * i, 0.10), (-0.86, 0.02 + 0.10 * i, 0.10), (-1.62, 0.10 + 0.24 * (i - 1), 0.14), (-1.60, -0.10 + 0.24 * (i - 1), 0.14)], (G, W_, G)[i], NEWS, 2.0, True)
    p.poly([(-0.86, -0.02, 0.12), (-1.58, -0.02, 0.36), (-1.66, -0.02, 0.06), (-0.90, -0.02, 0.0)], "#5f7180", PAPER, 1.0, True)
    # a peg for a beak
    for s in (1, -1):
        p.sheet([(0.0, 0.0), (0.44, s * 0.015), (0.42, s * 0.075), (0.0, s * 0.115)][::s], "#ff9a3a" if s > 0 else "#f0802a", t=0.13, mat=WOOD, bevel=0.015).move(1.20, -0.065, 0.42 + s * 0.012)
    p.wire([(1.30, -0.09, 0.32), (1.30, -0.09, 0.52)], 0.022, STEEL, TIN, k=4)
    p.eye(1.08, 0.50, 0.085, -0.22, "#f3b21d", rim="#3a3550", n=12)
    p.wire([(0.94, -0.25, 0.62), (1.18, -0.24, 0.58)], 0.022, "#3a3550", PLASTIC, k=4)                                       # the eyebrow says it all
    for k in (0.10, -0.12):                                                                                                        # feet tucked in
        p.stick((-0.30, k, -0.22), (-0.74, k, -0.24), 0.028, "#ff9a3a", 4, PLASTIC)
    p.poly([(0.34, -0.29, 0.10), (-0.30, -0.31, 0.12), (-0.66, -0.22, 0.06), (0.10, -0.30, -0.04)], G, NEWS, 2.0)
    return crisp(p, 46)


def hv_wing():
    """From the shoulder to the elbow, 1.1 m towards us."""
    p = Piece(798)
    a = [(0.44, 0.0), (0.52, -1.10), (-0.36, -1.10), (-0.52, 0.0)]
    p.poly([(x, y, 0.02) for x, y in a], "#e9edf0", NEWS, 2.0, True)
    p.poly([(0.10, -0.02, 0.035), (0.14, -1.09, 0.035), (-0.36, -1.09, 0.03), (-0.52, -0.02, 0.03)], "#b9c6d2", NEWS, 2.0, True)
    p.stick((0.44, 0.05, 0.02), (0.52, -1.12, 0.02), 0.042, DRIFT, 5, WOOD)
    p.ball(0.07, COPPER, 7, 3, TIN).move(0.52, -1.10, 0.02)
    return p


def hv_wingtip():
    """From the elbow outwards: long feathers, black ends."""
    p = Piece(799)
    p.stick((0.50, 0.02, 0.02), (0.02, -1.36, 0.02), 0.036, DRIFT, 5, WOOD, r2=0.018)
    for i in range(5):
        t = i / 4
        x0, y0 = lerp(0.42, 0.10, t), lerp(-0.02, -1.02, t)
        l = lerp(0.86, 0.72, t)
        ang = lerp(178, 236, t)
        d = Vector((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0))
        s = Vector((-d.y, d.x, 0)) * 0.15
        o = Vector((x0, y0, 0.03 + 0.006 * i))
        b = o + d * l
        q = o + d * l * 0.66
        p.poly([tuple(o - s), tuple(o + s), tuple(q + s), tuple(q - s)], ("#dfe5ea", "#c9d3dc")[i % 2], NEWS, 2.0, True)
        p.poly([tuple(q - s), tuple(q + s), tuple(b + s * 0.35), tuple(b - s * 0.2)], "#3d4a5c", PAPER, 1.0, True)
    return p


def hv_loot():
    """Somebody's sock. Joint in the beak."""
    p = Piece(790)
    m = p.mark()
    for i in range(7):
        z = -0.12 * i
        p.tube(0.135, 0.12, (CORAL, "#fbf4e6")[i % 2], 9, mat=KNIT, open_=True).move(0, 0, z - 0.14)
    p.group(m).size(1, 0.55, 1)
    H.pipe(p, [(0, 0, -0.86), (0.03, 0, -1.02), (0.16, 0, -1.12), (0.36, 0, -1.12), (0.46, 0, -1.10)], [0.13, 0.145, 0.14, 0.12, 0.05], "#fbf4e6", KNIT, 9)
    p.ball(0.10, "#c99a62", 7, 4, CORK).move(0.44, -0.02, -1.12)                                # a toe hole, and what is in it
    p.stick((0, 0, 0.04), (0, 0, -0.10), 0.05, CORAL, 5, KNIT)
    return p


def hv_flag():
    """One of the flags on the line of the ferry. Joint at the line."""
    p = Piece(789)
    p.sheet([(-0.17, 0), (0.17, 0), (0.17, -0.40), (0, -0.30), (-0.17, -0.40)][::-1], "#fbf4e0", t=0, mat=PAPER)
    p.sheet([(-0.17, -0.10), (0.17, -0.10), (0.17, -0.22), (-0.17, -0.22)][::-1], RED_, t=0, mat=PAPER).move(0, -0.012, 0)
    p.box(0.05, 0.05, 0.10, DRIFT, mat=WOOD).move(0, 0, -0.03)
    return p



# --- what they do to the sea ---------------------------------------------------------------------------------------------------------------------
def _foam(w, h, bumps, seed_, x=0.0, z0=-0.22):
    """The outline of a heap of foam, the way it is cut for the theatre: scallops, higher in the middle."""
    r_ = random.Random(seed_)
    row = []
    for i in range(bumps):
        t = (i + 0.5) / bumps
        k = math.sin(math.pi * t) ** 0.6
        row.append((x - w / 2 + w * t, h * k * r_.uniform(0.35, 0.62), w / bumps * r_.uniform(0.62, 0.86)))
    return dome(row, 5 * bumps, base=z0 + 0.02, foot=0.02)


def _moustache(p, d):
    """Two sheets of cellophane that roll over outwards, foam cut from paper on their lips. d: which way the boat goes."""
    n = 9
    for s in (-1, 1):
        rings = []
        for i in range(n + 1):
            t = i / n
            x = 0.46 - 2.6 * t
            w = 0.05 + 0.98 * t ** 0.75
            h = (0.66 * math.exp(-((t - 0.20) / 0.27) ** 2) + 0.24 * (1 - t)) * (1.0 + 0.14 * math.sin(i * 2.4))
            r = 0.18 + 0.26 * (1 - t) + 0.10 * math.sin(i * 1.7)
            q = [(0.0, -0.12), (0.02, h * 0.55), (r * 0.30, h * 0.95), (r * 0.85, h * 1.0), (r * 1.25, h * 0.70), (r * 1.34, h * 0.42)]
            rings.append([(d * (x - 0.05 * k), s * (w + a), z) for k, (a, z) in enumerate(q)])
        col = lambda i, j: ("#f2feff", PAPER) if j >= 3 else (("#a6ecf0", PLASTIC) if (i + j) % 2 else ("#d6fbfb", PLASTIC))
        skin(p, rings, col, PLASTIC, core=lambda i: (rings[i][0][0], -s * 9, 0.2), soft=False)
        if s > 0:                                                    # of the far one we see the inside
            skin(p, [[(a, b - 0.02, c - 0.012) for a, b, c in r_] for r_ in rings], lambda i, j: ("#dcf9fb", PAPER) if j >= 3 else ("#8fdfe8", PLASTIC), PLASTIC, core=lambda i: (rings[i][0][0], -9, 0.2), soft=False, out=False)
        for i in range(1, n, 2):                                     # drops that have not made up their minds
            a = rings[i][4]
            p.ball(0.05 + 0.02 * (i % 3), "#f2feff", 6, 3, PAPER).move(a[0] - d * 0.08, a[1] + s * (0.16 + 0.05 * (i % 2)), a[2] + 0.14 - 0.02 * i)
    for y, w, h, c, k in ((1.02, 2.0, 0.34, "#a9e6ec", 3), (-1.00, 2.3, 0.44, "#c4f1f4", 7), (-1.16, 2.0, 0.30, "#f2feff", 4)):
        p.sheet(_foam(w, h, 7, k, -0.95 * d + 0.12 * (k % 3) - 0.1), c, t=0.05, mat=PAPER, bevel=0).move(0, y, 0)
    return p


def hv_bow():
    """The moustache of a boat under way. Joint where the stem meets the water; the game makes it as big as he is fast."""
    return _moustache(Piece(801), 1)


def hv_bow_l():
    """The same for those who go left."""
    return _moustache(Piece(805), -1)


def hv_froth():
    """Foam for behind a propeller and under a paddle: four flats, one behind the other, like everything in this theatre. Joint at the
    water line."""
    p = Piece(802)
    for i, (y, w, h, c) in enumerate(((0.72, 1.7, 0.56, "#8fdbe2"), (0.10, 2.2, 0.50, "#b4ebef"), (-0.40, 2.0, 0.40, "#d6f7f9"), (-0.80, 1.7, 0.28, "#f2feff"))):
        p.sheet(_foam(w, h, 7, 21 + i, 0.14 * (i % 2) - 0.07), c, t=0.06, mat=PAPER, bevel=0).move(0, y, 0)
        p.ball(0.06, c, 6, 3, PAPER).move(-0.6 + 0.42 * i, y, h + 0.14)
    return p


def hv_cord():
    """One metre of tow rope, along the street. The game bends it, piece by piece."""
    p = Piece(803)
    p.stick((-0.02, 0, 0), (1.02, 0, 0), 0.048, ROPE, 5, PAPER)
    return p


def hv_plug():
    """The plug of the sea, in the size that leaves the fairway open. Its chain goes up to z = 92; whoever hung it there knew what they
    were doing. z = 0 is the water."""
    p = Piece(804)
    c = "#333a52"
    H.lathe(p, [(-2.4, 2.1), (-1.0, 2.70), (-0.55, 3.08), (0.36, 3.14), (0.68, 2.86), (0.86, 1.36), (1.04, 1.12), (1.10, 0.0)], 26, c, PLASTIC, smooth_=False, paint=lambda i, j: "#454d6a" if j == 3 else c)
    p.wire([(math.cos(math.tau * i / 14) * 0.78, 0, 1.72 + math.sin(math.tau * i / 14) * 0.86) for i in range(14)], 0.15, "#cfd9dc", TIN, True, 6)
    p.stick((0, 0, 2.6), (0, 0, 92.0), 0.085, "#8d9aa1", 4, TIN)
    for i in range(60):
        p.ball(0.34, "#c3ced2", 5, 2, TIN).move(0, 0, 2.85 + i * 1.5)
    m = p.mark()
    o = rrect(6.0, 3.1, 0.35, 0, -1.55, 3)
    p.sheet(o, "#efe9d8", t=0.22, mat=PAPER, bevel=0.07)
    p.band(offset(o, -0.22), 0.12, RED_, y=-0.03)
    p.text("PLEASE DO", 0.92, INK, 0.0, "BarlowCondensed-Bold", 0, -0.04, 0.26, 1)
    p.text("NOT PULL", 1.30, RED_, 0.0, "BarlowCondensed-Bold", 0, -0.04, -1.08, 1)
    p.group(m).turn(-5, "Y").move(0.2, -0.7, 7.6)
    for x, z in ((-2.3, 8.95), (2.4, 8.55)):
        p.stick((x, -0.62, z), (0, -0.2, 11.6), 0.05, "#fbf6ea", 4, PAPER)
    p.neon([(math.cos(math.radians(a)) * 3.26, math.sin(math.radians(a)) * 3.26, 0.46) for a in range(180, 361, 12)], CORAL, r=0.09, glow=6)
    return p


NEON_POWER = 14.0
PROPS = [
    ("hv_fender", hv_fender, 1.1), ("hv_mast", hv_mast, 1.0), ("hv_lantern", hv_lantern, 1.2),
    ("hv_funnel", hv_funnel, 1.2), ("hv_bristle", hv_bristle, 1.4), ("hv_egg", hv_egg, 1.3), ("hv_chick", hv_chick, 1.3),
    ("hv_ace", hv_ace, 1.4), ("hv_scarf", hv_scarf, 1.1), ("hv_key", hv_key, 1.0), ("hv_crewfish", hv_crewfish, 1.2), ("hv_pick", hv_pick, 1.0),
    ("hv_duckhead", hv_duckhead, 1.2), ("hv_bather_a", hv_bather_a, 1.3), ("hv_bather_b", hv_bather_b, 1.3), ("hv_crank", hv_crank, 0.9), ("hv_thigh", hv_thigh, 0.9), ("hv_shin", hv_shin, 0.9), ("hv_paddle", hv_paddle, 1.0), ("hv_parasol", hv_parasol, 1.0),
    ("hv_snail", hv_snail, 1.3), ("hv_stalk", hv_stalk, 1.0),
    ("hv_box_a", hv_box_a, 1.0), ("hv_box_b", hv_box_b, 1.0), ("hv_box_c", hv_box_c, 1.0), ("hv_stowaway", hv_stowaway, 1.1), ("hv_matchman", hv_matchman, 1.3), ("hv_load", hv_load, 1.0),
    ("hv_flap", hv_flap, 1.0), ("hv_gawker", hv_gawker, 1.2), ("hv_bailer", hv_bailer, 1.0), ("hv_lace", hv_lace, 0.9),
    ("hv_teabag", hv_teabag, 1.3), ("hv_sugar", hv_sugar, 1.1), ("hv_lid", hv_lid, 1.1), ("hv_spoons", hv_spoons, 1.1), ("hv_rod", hv_rod, 0.8), ("hv_piston", hv_piston, 0.8),
    ("hv_finger", hv_finger, 0.9), ("hv_finger_l", hv_finger_l, 0.9), ("hv_finger_r", hv_finger_r, 0.9), ("hv_thumb", hv_thumb, 0.9), ("hv_basket", hv_basket, 1.3),
    ("hv_wing", hv_wing, 0.9), ("hv_wingtip", hv_wingtip, 0.9), ("hv_loot", hv_loot, 1.0), ("hv_flag", hv_flag, 0.8), ("hv_bow", hv_bow, 0.9), ("hv_bow_l", hv_bow_l, 0.9), ("hv_froth", hv_froth, 0.8), ("hv_cord", hv_cord, 0.6), ("hv_plug", hv_plug, 0.45),
    ("hv_tug", hv_tug, 1.5), ("hv_eggbox", hv_eggbox, 1.3), ("hv_tin", hv_tin, 1.5), ("hv_duck", hv_duck, 1.4), ("hv_letter", hv_letter, 1.4),
    ("hv_freighter", hv_freighter, 1.4), ("hv_shoe", hv_shoe, 1.4), ("hv_teapot", hv_teapot, 1.4), ("hv_glove", hv_glove, 1.2), ("hv_gull", hv_gull, 1.3),
]
TWO_SIDED = ("hv_wing", "hv_wingtip", "hv_flag")
AIRBORNE = tuple(q[0] for q in PROPS)
RIGS = {
    "tug": dict(body="hv_tug", nose=4.5, tail=-3.8, high=4.9, axles=[(-2.4, 0.0), (2.4, 0.0)], floats=True, track=(0.1, 2.4),
                hz=0.58, damp=0.34, cg=1.2, pull=1.6, top=1.0, hitch=2.6, puff=(-1.72, 1.25, 3.70), chimney=True,
                parts=[("hv_funnel", (-1.72, 1.25, 1.18), "whip", dict(hz=0.80, damp=0.08, len=1.3, wind=0.010)),
                       ("hv_bristle", (0.78, 1.18, 2.30), "bob", dict(hz=1.1, damp=0.14, far=0.14, lean=1.6, nod=0.05)),
                       ("hv_mast", (1.72, 1.24, 4.90), "whip", dict(hz=0.70, damp=0.06, len=1.2)),
                       ("hv_fender", (-3.26, -0.14, 1.38), "hang", dict(len=0.90, damp=0.45, wind=0.0)),
                       ("hv_fender", (-0.42, -0.14, 1.32), "hang", dict(len=0.90, damp=0.40, wind=0.0)),
                       ("hv_fender", (1.55, -0.14, 1.38), "hang", dict(len=0.90, damp=0.50, wind=0.0))]),
    "eggs": dict(body="hv_eggbox", nose=3.2, tail=-3.0, high=2.9, axles=[(-1.9, 0.0), (1.9, 0.0)], floats=True, track=(0.1, 2.4),
                 hz=0.66, damp=0.30, cg=0.8, pull=1.6, top=1.0,
                 parts=[("hv_egg", (-0.70, 0.70, 0.48), "bob", dict(hz=0.62, damp=0.08, far=0.07, lean=4.2)), ("hv_egg", (0.70, 0.70, 0.48), "bob", dict(hz=0.54, damp=0.08, far=0.07, lean=4.0)),
                        ("hv_egg", (2.10, 0.70, 0.48), "bob", dict(hz=0.72, damp=0.08, far=0.07, lean=4.4)), ("hv_chick", (-2.10, 0.70, 0.46), "peep", dict(up=0.78, off=0.0)),
                        ("hv_mast", (-2.75, 2.2, 0.86), "whip", dict(hz=0.66, damp=0.06, len=1.2))]),
    "tin": dict(body="hv_tin", nose=3.55, tail=-3.5, high=2.7, axles=[(-1.7, 0.0), (1.5, 0.0)], floats=True, track=(0.1, 2.1),
                hz=0.95, damp=0.24, cg=0.7, pull=3.4, top=1.0, puff=tipped(-3.55, 0.0, 1.05, TIN_UP),
                parts=[("hv_ace", tipped(0.50, 0.92, 1.02, TIN_UP), "bob", dict(hz=1.25, damp=0.14, far=0.16, lean=1.5, nod=0.05)),
                       ("hv_scarf", tipped(0.40, 0.72, 2.02, TIN_UP), "whip", dict(hz=0.95, damp=0.07, len=1.1, dir=180.0, wind=0.01)),
                       ("hv_key", tipped(-2.55, 0.02, 1.86, TIN_UP), "spin", dict(gear=0.09, idle=0.25)),
                       ("hv_crewfish", tipped(-0.52, 1.15, 0.98, TIN_UP), "bob", dict(hz=1.5, damp=0.10, far=0.14, lean=1.9)),
                       ("hv_crewfish", tipped(-1.22, 1.30, 0.94, TIN_UP), "bob", dict(hz=1.2, damp=0.10, far=0.14, lean=1.8)),
                       ("hv_pick", tipped(-3.02, 1.7, 1.12, TIN_UP), "whip", dict(hz=1.5, damp=0.06, len=1.3))]),
    "duck": dict(body="hv_duck", nose=3.35, tail=-3.6, high=4.6, axles=[(-1.8, 0.0), (1.8, 0.0)], floats=True, track=(0.1, 2.4),
                 hz=0.72, damp=0.26, cg=1.0, pull=0.9, top=1.0,
                 parts=[("hv_duckhead", (2.02, 1.3, 2.30), "bob", dict(hz=0.72, damp=0.11, far=0.15, lean=1.1, nod=0.05)),
                        ("hv_bather_a", (-0.98, 1.3, 1.00), "bob", dict(hz=1.2, damp=0.14, far=0.07, lean=2.2, nod=0.05)),
                        ("hv_bather_b", (0.42, 1.3, 1.00), "bob", dict(hz=1.05, damp=0.14, far=0.07, lean=2.2, nod=-0.05)),
                        ("hv_crank", (-0.36, 1.3, 0.72), "spin", dict(gear=0.30)), ("hv_crank", (1.04, 1.3, 0.72), "spin", dict(gear=0.30)),
                        ("hv_paddle", (-2.05, -0.10, 0.42), "spin", dict(gear=0.215)),
                        ("hv_parasol", (-0.30, 1.95, 0.40), "whip", dict(hz=0.42, damp=0.10, len=1.9, wind=0.016))]),
    "letter": dict(body="hv_letter", nose=3.15, tail=-3.15, high=4.0, axles=[(-1.7, 0.0), (1.7, 0.0)], floats=True, track=(0.1, 1.9),
                   hz=0.85, damp=0.20, cg=0.6, pull=0.7, top=1.0,
                   parts=[("hv_snail", (-1.72, 0.90, 1.62), "bob", dict(hz=0.95, damp=0.14, far=0.08, lean=1.2, nod=0.03)),
                          ("hv_stalk", (-0.80, 0.82, 2.74), "whip", dict(hz=1.15, damp=0.06, len=0.6)), ("hv_stalk", (-0.66, 0.96, 2.74), "whip", dict(hz=1.40, damp=0.06, len=0.6)),
                          ("hv_lantern", (1.86, 0.80, 3.18), "hang", dict(len=0.6, damp=0.55, wind=0.02)),
                          ("hv_pick", (-2.92, 1.0, 1.85), "whip", dict(hz=1.2, damp=0.06, len=1.3))]),
    "freighter": dict(body="hv_freighter", nose=6.25, tail=-6.5, high=5.6, axles=[(-4.7, 0.0), (0.0, 0.0), (4.6, 0.0)], floats=True, track=(0.1, 2.6),
                      hz=0.60, damp=0.52, cg=1.3, pull=0.8, top=1.0, puff=(6.02, 1.05, 7.2), chimney=True,
                      parts=[("hv_box_a", (-2.88, 0.38, 1.32), "bob", dict(hz=1.1, damp=0.20, far=0.10)), ("hv_box_b", (-2.80, 0.42, 2.36), "bob", dict(hz=0.9, damp=0.16, far=0.14, lean=0.10)),
                             ("hv_box_b", (0.10, 0.40, 1.32), "bob", dict(hz=1.2, damp=0.20, far=0.10)), ("hv_box_c", (-0.06, 0.44, 2.32), "bob", dict(hz=0.95, damp=0.16, far=0.14, lean=0.10)),
                             ("hv_box_c", (2.06, 0.42, 1.32), "bob", dict(hz=1.05, damp=0.20, far=0.10)), ("hv_box_a", (1.72, 0.48, 2.26), "bob", dict(hz=0.85, damp=0.16, far=0.13, lean=0.10)),
                             ("hv_stowaway", (0.98, 1.0, 2.75), "peep", dict(up=0.62, off=1.0)),
                             ("hv_load", (-4.36, 1.14, 5.28), "hang", dict(len=1.9, damp=1.0, wind=0.05)),
                             ("hv_matchman", (4.46, 1.30, 4.02), "bob", dict(hz=1.2, damp=0.16, far=0.10, lean=1.0, nod=0.05))]),
    "ferry": dict(body="hv_shoe", nose=5.35, tail=-6.35, high=7.2, axles=[(-4.5, 0.0), (0.1, 0.0), (4.6, 0.0)], floats=True, track=(0.1, 2.6),
                  hz=0.58, damp=0.56, cg=1.5, pull=0.8, top=1.0, puff=tipped(3.38, 1.35, 7.75, SINKS), chimney=True,
                  parts=[("hv_flap", tipped(-4.42, 0.0, 0.44, SINKS), "whip", dict(hz=0.85, damp=0.12, len=1.3, dir=180.0, wind=0.0)),
                         ("hv_gawker", tipped(0.10, 0.62, 0.74, SINKS), "peep", dict(up=0.46, off=0.0)), ("hv_gawker", tipped(0.98, 0.62, 0.70, SINKS), "peep", dict(up=0.50, off=2.0)), ("hv_gawker", tipped(1.86, 0.62, 0.76, SINKS), "peep", dict(up=0.44, off=4.0)),
                         ("hv_bristle", tipped(2.02, 1.32, 6.24, SINKS), "bob", dict(hz=1.2, damp=0.16, far=0.08, lean=1.0, nod=0.04)),
                         ("hv_lace", tipped(0.62, 0.40, 6.04, SINKS), "hang", dict(len=0.9, damp=2.4, wind=0.05)), ("hv_lace", tipped(0.98, 0.42, 6.02, SINKS), "hang", dict(len=0.8, damp=2.2, wind=0.05)),
                         ("hv_mast", tipped(3.95, 1.5, 6.10, SINKS), "whip", dict(hz=1.15, damp=0.07, len=1.6)),
                         ("hv_bailer", tipped(3.18, 0.30, 1.30, SINKS), "wag", dict(amp=0.62, hz=0.42, mid=0.05))]),
    "teapot": dict(body="hv_teapot", nose=6.40, tail=-5.45, high=5.3, axles=[(-4.0, 0.0), (-0.4, 0.0), (3.2, 0.0)], floats=True, track=(0.1, 2.6),
                   hz=0.68, damp=0.46, cg=1.2, pull=0.8, top=1.0, puff=(-4.24, 1.34, 4.72), chimney=True,
                   parts=[("hv_lid", (-0.72, 1.44, 4.24), "bob", dict(hz=1.9, damp=0.05, far=0.14, lean=1.4, nod=0.05)),
                          ("hv_spoons", (4.76, 1.52, 1.14), "spin", dict(gear=0.115)),
                          ("hv_teabag", (-3.02, 0.86, 0.94), "bob", dict(hz=1.1, damp=0.13, far=0.10, lean=1.2, nod=0.05)),
                          ("hv_sugar", (-4.22, 1.30, 1.45), "bob", dict(hz=1.5, damp=0.10, far=0.08, lean=1.6, nod=0.03)), ("hv_sugar", (-4.88, 1.52, 1.45), "bob", dict(hz=1.25, damp=0.10, far=0.08, lean=1.6, nod=-0.03)),
                          ("hv_mast", (2.72, 2.2, 0.95), "whip", dict(hz=1.0, damp=0.06, len=1.6))]),
    "glove": dict(body="hv_glove", nose=1.6, tail=-1.6, high=5.6, axles=[(-1.1, 0.0), (1.1, 0.0)], floats=True, track=(0.1, 2.0),
                  hz=0.35, damp=0.30, cg=-1.2, pull=0.6, top=1.0,
                  parts=[("hv_finger_l", (-0.92, 1.2, 3.02), "whip", dict(hz=0.55, damp=0.07, len=1.2, wind=0.06)), ("hv_finger", (-0.34, 1.2, 3.52), "whip", dict(hz=0.66, damp=0.07, len=1.3, wind=0.06)),
                         ("hv_finger", (0.32, 1.2, 3.50), "whip", dict(hz=0.61, damp=0.07, len=1.3, wind=0.06)), ("hv_finger_r", (0.92, 1.2, 3.02), "whip", dict(hz=0.52, damp=0.07, len=1.2, wind=0.06)),
                         ("hv_thumb", (1.02, 1.2, 1.95), "whip", dict(hz=0.48, damp=0.07, len=1.2, dir=45.0, wind=0.06)),
                         ("hv_basket", (0.0, 1.2, 0.0), "hang", dict(len=2.6, damp=0.06, wind=0.12))]),
    "gull": dict(body="hv_gull", nose=1.7, tail=-1.7, high=0.7, axles=[(-0.7, 0.0), (0.7, 0.0)], floats=True, track=(0.0,),
                 hz=0.8, damp=0.5, cg=0.0, pull=2.0, top=1.0, parts=[]),
    "thief": dict(body="hv_gull", nose=1.7, tail=-1.7, high=0.7, axles=[(-0.7, 0.0), (0.7, 0.0)], floats=True, track=(0.0,),
                  hz=0.8, damp=0.5, cg=0.0, pull=2.0, top=1.0, parts=[("hv_loot", (1.52, -0.02, 0.42), "hang", dict(len=0.9, damp=3.0, wind=0.14))]),
}
