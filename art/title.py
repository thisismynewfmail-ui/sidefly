"""Front of house: the Moon, the eight letters of the title, name boards, the pop-up map, the wind tunnel.

Each letter is made of something else and hangs on its own chain.
"""
import numpy as np
from mathutils import noise

from kit import _text_object
from parts import *

SHRIK = "Shrikhand-Regular"
IVORY = "#efe4c8"


# --- smooth outlines: a distance field around the letters, cut at any distance ------------------------------------------------
class Field:
    """Outline of a text, offset by any amount with round corners. at(d) gives loops: outlines turn left, holes turn right."""

    def __init__(self, body, size, font=SHRIK, cell=None, reach=1.4):
        ob = _text_object(body, size, font, 5, 0.0, fill="NONE")
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
        v = np.array([(q.co.x, q.co.y) for q in me.vertices], dtype=np.float32)
        e = np.array([tuple(q.vertices) for q in me.edges])
        bpy.data.meshes.remove(me)
        v[:, 0] -= (v[:, 0].min() + v[:, 0].max()) / 2
        self.top, self.low = float(v[:, 1].max()), float(v[:, 1].min())
        v[:, 1] -= self.top
        self.h = cell or size * 0.011
        x0, y0 = v.min(0) - reach
        x1, y1 = v.max(0) + reach
        self.xs, self.ys = np.arange(x0, x1, self.h, dtype=np.float32), np.arange(y0, y1, self.h, dtype=np.float32)
        X, Y = np.meshgrid(self.xs, self.ys)
        best, inside = np.full(X.shape, 1e9, np.float32), np.zeros(X.shape, bool)
        for i, j in e:
            (ax, ay), (bx, by) = v[i], v[j]
            dx, dy = bx - ax, by - ay
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1)
            best = np.minimum(best, (X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2)
            if ay != by:
                inside ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        self.f = np.sqrt(best) * np.where(inside, -1, 1)
        self.w = float(v[:, 0].max())

    def at(self, d, tol=0.012):
        f, xs, ys = self.f - d, self.xs, self.ys
        s = f < 0
        n = s[:-1, :-1].astype(int) + 2 * s[:-1, 1:] + 4 * s[1:, 1:] + 8 * s[1:, :-1]
        nxt, pos = {}, {}

        def cross(kind, j, i):
            k = (kind, j, i)
            if k not in pos:
                a, b = f[j, i], (f[j, i + 1] if kind == 0 else f[j + 1, i])
                t = a / (a - b)
                pos[k] = (xs[i] + t * self.h, ys[j]) if kind == 0 else (xs[i], ys[j] + t * self.h)
            return k
        for j, i in zip(*np.nonzero((n > 0) & (n < 15))):
            c = n[j, i]
            B, R, T, L = (0, j, i), (1, j, i + 1), (0, j + 1, i), (1, j, i)
            for a, b in {1: ((L, B),), 2: ((B, R),), 4: ((R, T),), 8: ((T, L),), 3: ((L, R),), 6: ((B, T),), 12: ((R, L),), 9: ((T, B),), 7: ((L, T),), 14: ((B, L),), 13: ((R, B),), 11: ((T, R),),
                         5: ((L, B), (R, T)), 10: ((B, R), (T, L))}[c]:
                nxt[cross(*b)] = cross(*a)
        out = []
        while nxt:
            s0, cur = next(iter(nxt.items()))
            del nxt[s0]
            loop = [pos[s0]]
            while cur != s0 and cur in nxt:
                loop.append(pos[cur])
                cur = nxt.pop(cur)
            if len(loop) > 6:
                q = self._thin(loop, self.h * 0.35 + tol)
                if len(q) > 3:
                    out.append(q)
        return sorted([q for q in out if _area(q) > 0.05], key=lambda q: -_area(q)), [q for q in out if _area(q) < -0.05]

    @staticmethod
    def _thin(p, tol):
        """Keep only the points a line needs."""
        def rec(a, b):
            (ax, ay), (bx, by) = p[a], p[b % len(p)]
            dx, dy = bx - ax, by - ay
            l = math.hypot(dx, dy) or 1e-9
            far, k = 0.0, -1
            for i in range(a + 1, b):
                e = abs((p[i][0] - ax) * dy - (p[i][1] - ay) * dx) / l if l > 1e-6 else math.hypot(p[i][0] - ax, p[i][1] - ay)
                if e > far:
                    far, k = e, i
            return rec(a, k) + rec(k, b) if far > tol else [p[a]]
        m = len(p) // 2
        return [(float(x), float(y)) for x, y in rec(0, m) + rec(m, len(p))]


def _area(q):
    return sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) / 2


# --- letters: origin at the top edge, in the middle, where the chain holds them -----------------------------------------------
def letter(ch, seed, color, mat, tube, size=17.0, extra=None, side=None, solid=False):
    """Cream backing of thick corrugated board, a glowing line, and the letter itself on top."""
    p = Piece(seed)
    g = Field(ch, size)
    drop = [] if solid else None
    o, h = g.at(0.92)
    p.sheet(o[0], IVORY, t=1.7, holes=drop if solid else [q[::-1] for q in h], layers=2, bevel=0.16)
    o, h = g.at(0.24)
    p.neon(o[0], tube, r=0.17, y=-0.32, closed=True, glow=6)
    for q in ([] if solid else h):
        p.neon(q, tube, r=0.12, y=-0.32, closed=True, glow=5)
    o, h = g.at(-0.10)
    hs = [] if solid else [q[::-1] for q in h]
    p.sheet(o[0], color, t=0.55, holes=hs, mat=mat, bevel=0.14, side_mat=side).move(0, -0.55, 0)
    if extra:
        extra(p, g, -0.55)
    top = [q[0] for q in o[0] if q[1] > -1.0]
    x = (min(top) + max(top)) / 2
    p.sheet(circle(0.62, 16, x, 1.25), BRASS, t=0.35, mat=TIN, holes=[circle(0.34, 12, x, 1.25)], bevel=0.07).move(0, 0.3, 0)
    return p


def walk(q, step):
    """Points at even distances along a closed line."""
    n = len(q)
    ls = [math.hypot(q[(i + 1) % n][0] - q[i][0], q[(i + 1) % n][1] - q[i][1]) for i in range(n)]
    k = max(3, round(sum(ls) / step))
    out, i, run = [], 0, 0.0
    for j in range(k):
        want = sum(ls) * j / k
        while run + ls[i] < want:
            run += ls[i]
            i += 1
        t = (want - run) / max(ls[i], 1e-9)
        a, b = q[i], q[(i + 1) % n]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _bulbs(p, g, d, step, col, r, y):
    for q in g.at(d)[0]:
        for i, (x, z) in enumerate(walk(q, step)):
            m = p.mark()
            p.ball(r, col, n=12, rings=4, mat=NEON, z1=0.62).turn(90, "X").move(x, y, z)
            for f in {f for v in p.last for f in v.link_faces}:
                for l in f.loops:
                    l[p.aux].uv = (2.0 + (i % 4) / 4.0, 0.5)
            p.halo(x, z, r * 3.2, col, y - r, n=9, phase=2.0 + (i % 4) / 4.0)
            p.group(m)


def _inside(g, x, z):
    i, j = int((x - g.xs[0]) / g.h), int((z - g.ys[0]) / g.h)
    return g.f[j, i] if 0 <= j < g.f.shape[0] and 0 <= i < g.f.shape[1] else 9.0


def ti_p():
    def more(p, g, y):
        _bulbs(p, g, -1.25, 1.5, AMBER, 0.26, y)
    return letter("P", 101, K_, CARD, PINK, extra=more)


def ti_a():
    def more(p, g, y):
        for q in g.at(-0.62)[0]:
            p.stitch(q, y - 0.03, "#dfe9ff", 0.62, 0.42, 0.13)
        p.printed("button", 2.7, -10.4, 1.9, y - 0.05, 12, "#2d4a86")
    return letter("A", 102, "#3f63ad", DENIM, PINK, extra=more)


def ti_r():
    def more(p, g, y):
        for q in g.at(-0.42)[0]:
            p.band(q, 0.16, "#f6f1e4", y - 0.03)
        for x, z in ((-1.3, -1.5), (-3.6, -10.6), (3.9, -10.8)):
            p.bolt(x, z, 0.42, y)
    return letter("R", 103, "#c98d4a", WOOD, PINK, extra=more)


def ti_a2():
    def more(p, g, y):
        for q in g.at(-0.52)[0]:
            p.stitch(q, y - 0.03, "#ffe08a", 0.5, 0.36, 0.12)
        p.printed("flower_a", -3.2, -10.3, 2.3, y - 0.06, -10, "#a02630")
    return letter("A", 104, WHITE, TARTAN, CYAN, extra=more)


def ti_v():
    def more(p, g, y):
        for q in g.at(-0.72)[0]:
            run, last = 0.9, q[0]
            for a in q[1:]:
                l = math.hypot(a[0] - last[0], a[1] - last[1])
                while l > 0 and run + l > 1.7:
                    t = (1.7 - run) / l
                    last = (last[0] + (a[0] - last[0]) * t, last[1] + (a[1] - last[1]) * t)
                    l = math.hypot(a[0] - last[0], a[1] - last[1])
                    run = 0.0
                    p.ball(0.21, "#e8eef8", 8, 5, TIN).move(last[0], y - 0.03, last[1])
                run += l
                last = a
    return letter("V", 105, "#8fb7c4", TIN, CYAN, extra=more)


def ti_i():
    def more(p, g, y):
        z, i = -7.6, 0
        while z < -1.2:                                                # airmail stripes, cut to the stem
            x = [q for q in np.arange(-4, 4, 0.05) if _inside(g, q, z + 0.55) < -0.42]
            if x:
                a, b = min(x), max(x)
                p.decal([(a - 0.05, z), (b - 0.45, z), (b + 0.10, z + 1.1), (a + 0.50, z + 1.1)], ("#d9382c", "#2a5db4")[i % 2], PAPER, y=y - 0.03)
            z += 1.72
            i += 1
    return letter("I", 106, "#f3ecda", PAPER, CYAN, extra=more)


def ti_o():
    def more(p, g, y):
        p.sheet(circle(2.55, 34, 0.05, -4.05), "#30283a", t=0.4, mat=PLASTIC, bevel=0.12).move(0, y - 0.4, 0)
        p.neon(circle(2.62, 30, 0.05, -4.05), PINK, r=0.13, y=y - 0.12, closed=True, glow=5)
        p.eye(0.05, -4.05, 1.9, y - 0.45, iris="#f3b21d", n=30)
        _bulbs(p, g, -0.78, 1.75, AMBER, 0.22, y)
    return letter("O", 107, "#d8402f", PLASTIC, CYAN, extra=more, solid=True)


def ti_n():
    def more(p, g, y):
        for q in g.at(-0.40)[0]:
            p.band(q, 0.22, "#d8402f", y - 0.03)
        p.printed("chalk_star", 0.4, -4.4, 1.7, y - 0.05, 14, "#cfc8b8")
    return letter("N", 108, "#efe9dc", NEWS, CYAN, extra=more)


def ti_chain():
    """24 m of chain, going up from the origin."""
    p = Piece(109)
    p.chain((0, 0, 0.2), (0, 0, 24), 0.42, "#a8adb8")
    return p


def ti_plate():
    """A small board for the line under the title."""
    p = Piece(110)
    p.sheet(rrect(27, 3.7, 0.7, 0, -3.7), "#20244a", t=0.5, mat=CARD, bevel=0.14)
    p.band(rrect(26, 2.8, 0.45, 0, -3.25), 0.12, "#e8e2d2", y=-0.03)
    for x in (-12.6, 12.6):
        p.bolt(x, -1.85, 0.26, 0.0, BRASS)
    return p


# --- the Moon: radius 10, origin in the middle -----------------------------------------------------------------------------------
R = 10.0
CRATERS = [(-0.62, 0.42, 0.30, 0.55), (0.70, 0.22, 0.24, 0.50), (0.10, 0.74, 0.22, 0.45), (-0.30, -0.78, 0.26, 0.50), (0.52, -0.60, 0.20, 0.42),
           (-0.80, -0.22, 0.17, 0.36), (0.42, 0.62, 0.10, 0.24), (-0.16, 0.44, 0.09, 0.20), (0.86, -0.20, 0.13, 0.28), (-0.52, 0.76, 0.12, 0.26), (0.05, -0.93, 0.12, 0.24)]


def _shape(d):
    """Radius of the papier-mache in direction d."""
    r = R + 0.16 * noise.noise(d * 2.3) + 0.09 * noise.noise(d * 6.1 + Vector((3, 1, 7)))
    for x, z, s, h in CRATERS:
        c = Vector((x, -math.sqrt(max(0.0, 1 - x * x - z * z)), z))
        a = math.acos(max(-1.0, min(1.0, d.dot(c))))
        if a < s * 1.7:
            u = a / s
            r += -h * 1.5 * max(0.0, 1 - u * u) ** 0.8 + h * 0.62 * math.exp(-((u - 1.05) / 0.20) ** 2)
    return r


def _on(x, z, lift=0.0):
    """The point of the surface in front of (x, z)."""
    l = min(math.hypot(x, z) / R, 0.995)
    k = 1.0 if math.hypot(x, z) < 1e-6 else l * R / math.hypot(x, z)
    d = Vector((x * k, -math.sqrt(R * R - (l * R) ** 2), z * k)).normalized()
    return d * (_shape(d) + lift)


def _hug(p, cx, cz, w, h, deg, color, mat, lift, nu=7, nv=3, torn=0.0):
    """A strip of paper glued onto the ball."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    r = p.rng
    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u, v = (i / nu - 0.5) * w, (j / nv - 0.5) * h
            if j in (0, nv):
                v += r.uniform(-torn, torn)
            if i in (0, nu):
                u += r.uniform(-torn, torn)
            row.append((p.bm.verts.new(_on(cx + u * c - v * s, cz + u * s + v * c, lift)), u, v))
        grid.append(row)
    k = 1.0 / METRES[mat]
    for j in range(nv):
        for i in range(nu):
            q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            f = p._face([a[0] for a in q], color, mat, [(a[1] * k, a[2] * k) for a in q])
            f.smooth = True


def mo_ball():
    p = Piece(120)
    n, m = 128, 34
    prev = None
    fs = []
    for j in range(m + 1):
        a = (j / m) * math.radians(104)
        ring = []
        for i in range(n if j else 1):
            t = math.tau * i / n
            d = Vector((math.sin(a) * math.cos(t), -math.cos(a), math.sin(a) * math.sin(t)))
            ring.append(p.bm.verts.new(d * _shape(d)))
        if prev:
            for i in range(n):
                k = (i + 1) % n
                vs = (prev[0], ring[i], ring[k]) if len(prev) == 1 else (prev[i], ring[i], ring[k], prev[k])
                fs.append(p.bm.faces.new(vs))
        prev = ring
    p._paint(fs, "#efe3c4", PAPER, 1.0, "xz")
    for f in fs:
        f.smooth = True
        f.normal_update()
    r = random.Random(8)
    for i in range(46):                                                # layers of torn paper, some of it newsprint
        a, l = r.uniform(0, math.tau), math.sqrt(r.uniform(0.02, 0.86)) * R
        x, z = math.cos(a) * l, math.sin(a) * l
        if abs(x) < 5.4 and -5.6 < z < 4.4:
            if i % 3:
                continue
        if 3.6 < abs(x) < 8.0 and -4.4 < z < 1.2:
            continue
        news = i % 4 == 0
        _hug(p, x, z, r.uniform(2.4, 4.6), r.uniform(1.0, 1.9), r.uniform(0, 180), ("#e2d6b6", "#f6ecd0", "#d9cba8")[i % 3], NEWS if news else PAPER, 0.045 + 0.012 * (i % 5), torn=0.16)
    # a bottle cap and a button pressed into two of the craters, a plaster where it once got hurt
    q = _on(0.70 * R, 0.22 * R, -0.1)
    p.printed("button", q.x, q.z, 2.3, q.y - 0.05, 20, "#d9cba8")
    q = _on(-0.62 * R, 0.42 * R, 0.0)
    cap(p, q.x, q.z, 1.25, "#b9c6d8", q.y + 0.25)
    _hug(p, 4.9, -5.6, 3.4, 1.1, 38, "#d9a07a", TAPE, 0.16, 8, 2)
    _hug(p, 4.9, -5.6, 1.1, 1.0, 38, "#f0dcc0", KNIT, 0.20, 3, 2)
    # cheeks, nose, a stitched smile
    for s in (-1, 1):
        o = circle(1.25, 18)
        c = p.bm.verts.new(_on(s * 5.4, -1.6, 0.12))
        ring = [p.bm.verts.new(_on(s * 5.4 + a, -1.6 + b, 0.10)) for a, b in o]
        for i in range(len(ring)):
            f = p._face((c, ring[i], ring[(i + 1) % len(ring)]), "#e89a8e", KNIT, ((0, 0), (o[i][0] / 6, o[i][1] / 6), (o[(i + 1) % len(o)][0] / 6, o[(i + 1) % len(o)][1] / 6)))
            f.smooth = True
    q = _on(0, -0.2, 0.0)
    p.ball(0.85, "#e8d7ae", 26, 16, PAPER).move(q.x, q.y + 0.25, q.z)
    mouth = [(x, -3.7 - 1.35 * (1 - (x / 3.6) ** 2)) for x in [-3.6 + 7.2 * i / 14 for i in range(15)]]
    p.wire([_on(x, z, 0.10) for x, z in mouth], 0.17, "#8c3b3f", KNIT)
    for i in (1, 4, 7, 10, 13):
        x, z = mouth[i]
        t = Vector((mouth[i + 1][0] - mouth[i - 1][0], mouth[i + 1][1] - mouth[i - 1][1])).normalized() if 0 < i < 14 else Vector((1, 0))
        nx, nz = -t.y * 0.55, t.x * 0.55
        p.wire([_on(x - nx, z - nz, 0.06), _on(x, z, 0.24), _on(x + nx, z + nz, 0.06)], 0.09, "#8c3b3f", KNIT, k=5)
    # eyes; the lids are drawn by the shader
    for s in (-1, 1):
        q = _on(s * 3.0, 1.9, 0.0)
        p.sheet(circle(2.02, 36, s * 3.0, 1.9), "#4a3f58", t=2.4, mat=PLASTIC, bevel=0.22).move(0, q.y - 0.55, 0)
        p.eye(s * 3.0, 1.9, 1.62, q.y - 0.42, iris="#3f7fd0", rim="#4a3f58", n=34)
    return p


def mo_ring():
    """What it hangs from: a brass ring and a hook."""
    p = Piece(121)
    p.tube(0.9, 1.0, BRASS, 16, mat=TIN).move(0, 0, 9.6)
    p.sheet(circle(1.5, 26, 0, 11.7), BRASS, t=0.5, mat=TIN, holes=[circle(1.0, 22, 0, 11.7)], bevel=0.12).move(0, -0.25, 0)
    p.chain((0, 0, 12.9), (0, 0, 40), 0.62, "#c3b083")
    return p


def mo_cap():
    """A knitted nightcap. Origin where it sits on the head."""
    p = Piece(122)
    m = p.mark()
    prof = [(5.2, 0.0), (5.35, 0.5), (5.2, 1.1), (4.7, 2.6), (3.7, 4.6), (2.6, 6.2), (1.5, 7.4)]
    n = 26
    prev = None
    for i, (r, z) in enumerate(prof):
        bend = (z / 7.4) ** 2 * 3.4
        ring = [p.bm.verts.new((math.cos(math.tau * k / n) * r + bend, math.sin(math.tau * k / n) * r * 0.9, z - bend * 0.25)) for k in range(n)]
        if prev:
            for k in range(n):
                q = (k + 1) % n
                u = 0.09
                c = ("#c8414a", "#f0e6d0")[(i // 2) % 2]
                f = p._face((prev[k], prev[q], ring[q], ring[k]), c, KNIT, ((k * u, prof[i - 1][1] / 6), (k * u + u, prof[i - 1][1] / 6), (k * u + u, z / 6), (k * u, z / 6)))
                f.smooth = True
        prev = ring
    p.group(m)
    for k in range(18):                                                # the fluffy brim
        a = math.tau * k / 18
        p.ball(0.85, "#f4eddc", 9, 6, KNIT).move(math.cos(a) * 5.2, math.sin(a) * 4.7, 0.3)
    p.ball(1.5, "#f4eddc", 14, 9, KNIT).move(5.4, -0.6, 5.6)
    return p


K_ = "#c49c56"
NAVY = "#232a55"


# --- names of the districts, cut out of board. Origin in the middle of the lower edge ------------------------------------------------
def name(body, seed, color, back=IVORY, size=6.0, mat=CARD):
    p = Piece(seed)
    m = p.mark()
    g = Field(body, size, cell=size * 0.014, reach=1.0)
    o, _ = g.at(0.62)
    for q in o:
        p.sheet(q, back, t=1.1, layers=1, bevel=0.10)
    o, h = g.at(-0.02)
    for q in o:
        hs = [k[::-1] for k in h if _within(k[0], q)]
        p.sheet(q, color, t=0.5, holes=hs, mat=mat, bevel=0.11, edge_col=shade(color, 0.55), side_mat=PAPER).move(0, -0.5, 0)
    p.group(m)
    return p.move(0, 0, g.top - g.low + 0.62)


def _within(pt, poly):
    x, z = pt
    hit = False
    for i in range(len(poly)):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % len(poly)]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
            hit = not hit
    return hit


NAMES = [("Boxtown", "#e8902c", CARD), ("Mixtape Mile", "#e3367d", CARD), ("Night Market", "#d5342c", CARD), ("Cellophane Harbour", "#1f9fb8", CARD),
         ("The Clockworks", "#b9782c", CARD), ("Skyhook", "#7a52d6", CARD), ("Beyond the Map", "#2f57b5", CARD)]


# --- the map: a pop-up book standing on a table. One page is 30 wide -----------------------------------------------------------------
def _deckle(w, h, z, seed, d=0.10, step=0.8):
    """Edge of handmade paper."""
    r = random.Random(seed)
    out = []
    for a, b in (((-w / 2, z), (w / 2, z)), ((w / 2, z), (w / 2, z + h)), ((w / 2, z + h), (-w / 2, z + h)), ((-w / 2, z + h), (-w / 2, z))):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / step)
        for i in range(n):
            t = (i + r.uniform(-0.25, 0.25)) / n if i else 0.0
            out.append((a[0] + (b[0] - a[0]) * t + r.uniform(-d, d), a[1] + (b[1] - a[1]) * t + r.uniform(-d, d)))
    return out


def mp_page():
    p = Piece(130)
    p.sheet(rect(30, 21), K_, t=1.0, layers=2, bevel=0.12)
    p.sheet(_deckle(28.4, 19.4, 0.8, 5), "#2a3568", t=0.10, mat=PAPER, bevel=0.02).move(0, -0.10, 0)
    for k in range(1, 6):                                              # the sky of the map: rings of chalk around the Moon to come
        a = arc(6.0 * k, math.radians(96), math.radians(178), 26, 16, 21.5)
        q = [v for v in a if -13.7 < v[0] < 13.7 and 1.6 < v[1] < 19.6]
        if len(q) > 3:
            p.stitch(q, -0.13, "#6f7fc0", 0.45, 0.55, 0.055, closed=False)
    p.band(rrect(27.0, 18.0, 0.5, 0, 1.5), 0.09, "#cfd8ff", y=-0.13)
    p.printed("chalk_star", -11.6, 17.6, 1.5, -0.14, 10, "#2a3568")
    p.printed("chalk_star", 4.5, 18.2, 1.0, -0.14, -20, "#2a3568")
    for x, z, a in ((-14.2, 20.3, 45), (14.2, 20.3, -45), (-14.2, 0.9, -45), (14.2, 0.9, 45)):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * 1.7
        p.tape((x - d.x, z - d.y), (x + d.x, z + d.y), 1.3, "#e2cf9c", y=-0.16)
    return p


def mp_ledge():
    """Shelf in front of a page. The glass tube that shows how far you are lies along its front edge."""
    p = Piece(131)
    m = p.mark()
    p.slab(30, 7, 1.9, K_, layers=2)
    p.group(m)
    p.move(0, -7.0, -1.9)
    r = random.Random(4)
    for i in range(16):                                                # a tailor's tape along the top edge
        x = -14.2 + i * 1.9
        p.box(0.10, 0.9 if i % 5 else 1.7, 0.02, "#3a3030", mat=PAPER).move(x, -6.5 if i % 5 else -6.1, 0.0)
    return p


def mp_hinge():
    p = Piece(132)
    p.sheet(_deckle(2.0, 21.4, -0.2, 9, 0.05, 0.6), "#ffffff", t=0.08, mat=TARTAN, bevel=0.0)
    for s in (-1, 1):
        p.stitch([(s * 0.78, 0.2), (s * 0.78, 20.8)], -0.03, CREAM, 0.6, 0.4, 0.10, closed=False)
    return p


def mp_pin():
    p = Piece(133)
    p.stick((0, 0, 0), (0, 0, 1.9), 0.07, "#cfd4de", 6, TIN)
    p.ball(0.42, "#d9322b", 16, 10, PLASTIC).move(0, 0, 2.1)
    return p


def mp_flag():
    """The furthest landing."""
    p = Piece(134)
    p.stick((0, 0, 0), (0, 0, 4.2), 0.09, "#d8b070", 7, WOOD)
    p.sheet([(0.05, 4.1), (3.3, 3.5), (0.05, 2.5)], "#d9322b", t=0.10, mat=TARTAN, bevel=0.0).move(0, -0.05, 0)
    p.ball(0.2, BRASS, 10, 7, TIN).move(0, 0, 4.25)
    return p


def mp_lock():
    p = Piece(135)
    p.wire([(-1.35, 3.0), (-1.35, 4.6), (-1.1, 5.4), (-0.5, 5.9), (0, 6.0), (0.5, 5.9), (1.1, 5.4), (1.35, 4.6), (1.35, 3.0)], 0.32, "#c9ced8", TIN)
    p.sheet(rrect(4.8, 3.9, 0.7), K_, t=1.1, layers=1, bevel=0.14).move(0, -0.5, 0)
    p.sheet(rrect(3.9, 3.0, 0.5, 0, 0.45), BRASS, t=0.25, mat=TIN, bevel=0.08).move(0, -0.75, 0)
    p.sheet(circle(0.52, 18, 0, 2.2), INK, t=0, mat=PLASTIC).move(0, -0.78, 0)
    p.decal([(-0.26, 2.0), (0.26, 2.0), (0.42, 0.95), (-0.42, 0.95)], INK, PLASTIC, y=-0.78)
    return p


def medal(kind):
    """Postal classes: third, second, express."""
    col, ink, rib = ((KRAFT, "#5a3d1c", "#8a5a34"), ("#c9d2e2", "#33415f", "#2f57b5"), ("#f2b52a", "#6d3b05", "#d9322b"))[kind - 1]
    p = Piece(140 + kind)
    for s in (-1, 1):
        p.sheet([(s * 0.3, 1.0), (s * 2.4, -4.0), (s * 1.5, -3.6), (s * 0.9, -4.5), (s * -0.7, 0.4)][::s], rib, t=0.14, mat=DENIM if kind == 2 else TARTAN if kind == 3 else CARD, bevel=0.0).move(0, 0.4, 0)
    p.sheet(cog(3.35, 22, 0.34, 0, 0), shade(rib, 1.0), t=0.3, mat=PAPER, bevel=0.05).move(0, 0.05, 0)
    p.sheet(cog(2.95, 18, 0.26, 0, 0, 0.1), CREAM, t=0.25, mat=PAPER, bevel=0.05).move(0, -0.2, 0)
    p.sheet(circle(2.3, 40), col, t=0.5, mat=TIN if kind > 1 else CARD, bevel=0.14).move(0, -0.65, 0)
    p.band(circle(1.95, 40), 0.08, ink, y=-0.68)
    m = p.mark()
    p.text(str(4 - kind), 4.6, ink, t=0.16, font=SHRIK, y=-0.72, mat=PLASTIC)
    p.group(m)
    xs, zs = [v.co.x for v in p.last], [v.co.z for v in p.last]
    p.move(-(min(xs) + max(xs)) / 2, 0, -(min(zs) + max(zs)) / 2)
    return p


# --- the workshop: a mailing tube as a wind tunnel. The tube runs along x, its middle at the origin -----------------------------------------
TR = 9.4


def wk_tunnel():
    p = Piece(150)
    L, a0, a1, n = 50.0, math.radians(-38), math.radians(218), 34          # the front is cut away
    ring = lambda r: [(-math.sin(a0 + (a1 - a0) * i / n - math.pi / 2) * r * -1, math.cos(a0 + (a1 - a0) * i / n - math.pi / 2) * r) for i in range(n + 1)]
    pts = []
    for i in range(n + 1):                                             # from the lower lip, around the back, to the upper lip
        a = math.radians(-128) + math.radians(256) * i / n
        pts.append((math.cos(a), math.sin(a)))                         # y (away from us), z
    for r, inner in ((TR, True), (TR + 1.1, False)):
        run = 0.0
        for i in range(n):
            (y1, z1), (y2, z2) = pts[i], pts[i + 1]
            l = math.hypot((y2 - y1) * r, (z2 - z1) * r)
            cuts = 10
            for k in range(cuts):
                x1, x2 = -L / 2 + L * k / cuts, -L / 2 + L * (k + 1) / cuts
                vs = [p.bm.verts.new((x1, y1 * r, z1 * r)), p.bm.verts.new((x2, y1 * r, z1 * r)), p.bm.verts.new((x2, y2 * r, z2 * r)), p.bm.verts.new((x1, y2 * r, z2 * r))]
                u = 1.0 / METRES[CARD]
                uv = ((x1 * u, run * u), (x2 * u, run * u), (x2 * u, (run + l) * u), (x1 * u, (run + l) * u))
                f = p._face(vs if inner else vs[::-1], K_ if not inner else "#b98f4c", CARD, uv if inner else uv[::-1])
                f.normal_update()
                c = f.calc_center_median()
                toward = f.normal.y * c.y + f.normal.z * c.z
                if (toward > 0) == inner:
                    f.normal_flip()
                f.smooth = True
            run += l
    for i in (0, n):                                                   # the cut lips show their flutes
        y, z = pts[i]
        k = FLUTES / 0.55
        vs = [p.bm.verts.new(v) for v in ((-L / 2, y * TR, z * TR), (L / 2, y * TR, z * TR), (L / 2, y * (TR + 1.1), z * (TR + 1.1)), (-L / 2, y * (TR + 1.1), z * (TR + 1.1)))]
        f = p._face(vs, CORE, EDGE, ((0, 0), (L * k, 0), (L * k, 2 * FLUTES), (0, 2 * FLUTES)), edge=True)
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    lo, up = pts[0], pts[n]
    p.neon([(-L / 2 + 0.6, lo[0] * TR + 0.5, lo[1] * TR + 0.35), (L / 2 - 0.6, lo[0] * TR + 0.5, lo[1] * TR + 0.35)], CYAN, r=0.22, glow=7)
    p.neon([(-L / 2 + 0.6, up[0] * TR + 0.5, up[1] * TR - 0.35), (L / 2 - 0.6, up[0] * TR + 0.5, up[1] * TR - 0.35)], PINK, r=0.22, glow=7)
    for x in (-24.4, -8.2, 8.2, 24.4):                                 # tin bands hold the back
        for i in range(n):
            (y1, z1), (y2, z2) = pts[i], pts[i + 1]
            r = TR - 0.12
            vs = [p.bm.verts.new(v) for v in ((x - 0.7, y1 * r, z1 * r), (x + 0.7, y1 * r, z1 * r), (x + 0.7, y2 * r, z2 * r), (x - 0.7, y2 * r, z2 * r))]
            f = p._face(vs, "#aab2c0", TIN, ((0, i * 0.2), (0.25, i * 0.2), (0.25, i * 0.2 + 0.2), (0, i * 0.2 + 0.2)))
            f.normal_update()
            c = f.calc_center_median()
            if f.normal.y * c.y + f.normal.z * c.z > 0:
                f.normal_flip()
            f.smooth = True
    p.printed("par_avion", -12.5, 1.0, 4.6, TR - 0.35, -3, "#b98f4c")
    p.printed("chalk_arrow", 13.0, 0.4, 5.6, TR - 0.4, 0, "#b98f4c")
    return p


def wk_stand():
    """A foot of double board under the tube."""
    p = Piece(151)
    p.sheet([(-6.4, -15.5), (6.4, -15.5), (4.6, -9.0), (-4.6, -9.0)], K_, t=1.4, layers=2, bevel=0.14)
    p.printed("this_way_up", 0, -12.7, 2.8, -0.04, 0, K_)
    return p


def wk_fan():
    """A desk fan of scrap. Its axis points at us; the workshop turns it into the tube."""
    p = Piece(152)
    p.sheet(circle(7.6, 40), "#c9ced8", t=0.5, mat=TIN, holes=[circle(7.0, 40)], bevel=0.12).move(0, -0.9, 0)
    p.sheet(circle(7.6, 40), "#9aa3b2", t=0.4, mat=TIN, holes=[circle(7.1, 40)], bevel=0.10).move(0, 2.0, 0)
    for k in range(18):
        a = math.tau * k / 18
        c, s = math.cos(a), math.sin(a)
        p.wire([(c * 1.3, -1.5, s * 1.3), (c * 5.2, -1.7, s * 5.2), (c * 7.3, -0.7, s * 7.3)], 0.07, "#c9ced8", TIN, k=5)
    p.tube(2.6, 5.6, "#ffffff", 26, mat=TIN, axis="Y", lid="#d9dde6").move(0, 2.4, 0)
    p.sheet(circle(2.62, 26), "#d9322b", t=3.2, mat=PAPER, bevel=0.0).move(0, 3.4, 0)
    p.box(1.8, 1.6, 10.0, "#c9924e", mat=WOOD).move(0, 4.4, -13.0)
    p.sheet(circle(4.6, 34, sq=0.42), "#2c2a3c", t=1.4, mat=PLASTIC, bevel=0.2).turn(90, "X").move(0, 4.4, -13.6)
    return p


def wk_blades():
    """Five paper blades and a bottle cap."""
    p = Piece(153)
    cols = ("#d9322b", "#f0b429", "#1f9fb8", "#efe6cc", "#e3367d")
    for k in range(5):
        a = math.tau * k / 5
        m = p.mark()
        o = smooth([(-0.5, 0.8), (0.6, 0.8), (2.5, 3.2), (2.7, 5.6), (1.3, 6.5), (-0.4, 5.4), (-0.7, 3.0)], 2)
        p.sheet(o, cols[k], t=0.14, mat=PAPER, bevel=0.0, back=True)
        p.turn(22, "Z")
        p.turn(math.degrees(a), "Y")
        p.group(m)
    cap(p, 0, 0, 1.15, "#d9322b", -0.5)
    return p


def wk_wall():
    """Pegboard with chalk drawings. Origin in the middle."""
    p = Piece(154)
    p.sheet(rect(110, 62, 0, -31), NAVY, t=0.8, bevel=0.1)
    for i in range(27):
        for j in range(15):
            p.decal(circle(0.24, 7, -52 + i * 4.0, -28 + j * 4.0), "#0d1130", PAPER, y=-0.02)
    p.printed("chalk_plane", -33, 17, 11, -0.05, 8, NAVY)
    p.printed("chalk_moon", 30, 20, 8, -0.05, -8, NAVY)
    p.printed("chalk_tally", -6, 22, 5, -0.05, 0, NAVY)
    p.printed("checklist", 46, 5, 11, -0.05, 4, NAVY)
    p.printed("star_chart", -48, -2, 12, -0.05, -5, NAVY)
    return p


def _scissor_half(p, k, big, y):
    """One half, pivot at the origin, blade up, its handle on the side k. big: the loop for the fingers, else the one for the thumb."""
    m = p.mark()
    f = lambda pts: [(q[0] * k, q[1]) for q in pts][::k]
    # the blade, ground on the side that cuts: a darker back, a bright edge
    p.sheet(f([(-0.50, -0.9), (0.42, -0.9), (0.46, 0.6), (0.36, 3.6), (0.05, 7.5), (-0.10, 7.4), (-0.42, 3.4), (-0.54, 0.6)]), "#aab2c1", t=0.22, mat=TIN, bevel=0.06)
    p.decal(f([(0.40, 0.75), (0.31, 3.6), (0.03, 7.1), (0.02, 3.5), (0.10, 0.75)]), "#e6ebf2", TIN, y=-0.02)
    # the tang runs over to the other side and into the handle
    p.sheet(f([(0.42, -0.8), (-0.50, -0.8), (-0.28, -1.5), (0.45, -3.0), (1.15, -2.7), (0.62, -1.5)][::-1]), "#99a1b1", t=0.22, mat=TIN, bevel=0.06)
    # the loop: thick plastic, a lighter ridge all round
    w, h = (1.42, 2.15) if big else (1.22, 1.55)
    cx, cz = (1.72, -4.75) if big else (1.55, -4.20)
    n = 34
    o, i = circle(w, n, cx, cz, sq=h / w), circle(w - 0.52, n, cx, cz, sq=(h - 0.52) / (w - 0.52))
    p.sheet(f(o), "#d1291f", t=0.66, mat=PLASTIC, holes=[f(i)], bevel=0.20).move(0, -0.26, 0)
    p.sheet(f(circle(w - 0.17, n, cx, cz, sq=(h - 0.17) / (w - 0.17))), "#f0543f", t=0.10, mat=PLASTIC, holes=[f(circle(w - 0.33, n, cx, cz, sq=(h - 0.33) / (w - 0.33)))], bevel=0.04).move(0, -0.33, 0)
    p.sheet(f(smooth([(0.10, -1.55), (0.72, -1.35), (1.55, -2.55), (1.45, -3.4), (0.60, -3.2)], 2)), "#d1291f", t=0.60, mat=PLASTIC, bevel=0.16).move(0, -0.22, 0)
    p.group(m)
    return p.turn(-k * 14, "Y").move(0, y, 0)


def _peg(p, x, z, y, r=0.34):
    """A wooden peg in the board, for hanging things on."""
    p.tube(r, 1.5, "#c98d4a", 12, mat=WOOD, axis="Y").move(x, y, z)
    return p.sheet(circle(r * 1.45, 16, x, z), "#e0ab66", t=0.3, mat=WOOD, bevel=0.09).move(0, y - 1.75, 0)


def _scissors(p, x, z, s, deg, y):
    m = p.mark()
    _scissor_half(p, 1, True, 0.0)
    _scissor_half(p, -1, False, -0.24)
    p.bolt(0, 0, 0.34, -0.26, BRASS)
    p.decal(rect(0.42, 0.09, 0, -0.045), INK, PAPER, y=-0.66)
    p.group(m)
    return p.size(s).turn(deg, "Y").move(x, y, z)


def wk_tools():
    """What hangs on the wall."""
    p = Piece(155)
    # they hang by the big loop, so their weight lies under the peg
    size_, deg = 1.18, 203.0
    c, k = math.cos(math.radians(deg - 14)) * size_, math.sin(math.radians(deg - 14)) * size_
    lx, lz = 1.72 * c - 4.75 * k, -1.72 * k - 4.75 * c
    _scissors(p, -16.8 - lx, 10.2 - lz, size_, deg, -0.7)
    _peg(p, -16.8, 10.2 + 1.36, -0.1, 0.40)
    p.sheet(rect(26, 3.0, 0, -1.5), "#e8b04a", t=0.4, mat=WOOD, bevel=0.08).move(6, -0.4, -7)
    for i in range(27):
        p.box(0.12, 0.03, (1.4 if i % 5 == 0 else 0.8), INK, mat=PAPER).move(6 - 12.6 + i * 0.97, -0.43, -5.55 - (1.4 if i % 5 == 0 else 0.8))
    for x, c, z in ((-6, "#d9a24a", 6), (1.5, "#2f8fd0", 5.0), (9.5, "#d9322b", 6.4)):
        p.sheet(circle(2.9, 34, x, z), c, t=1.6, mat=TAPE, holes=[circle(1.75, 26, x, z)], bevel=0.1).move(0, -1.6, 0)
        p.sheet(circle(1.8, 26, x, z), KRAFT, t=1.7, holes=[circle(1.45, 22, x, z)], bevel=0.05).move(0, -1.7, 0)
        _peg(p, x, z + 1.06, -0.4)
    return p


def wk_bench():
    """The table in front. Origin on its upper front edge."""
    p = Piece(156)
    p.box(110, 26, 3.2, "#c08a4c", mat=WOOD).move(0, 13, -3.2)
    p.box(46, 15, 0.4, "#1f7f6a", mat=PLASTIC).move(-6, 8.6, 0)
    for i in range(12):
        p.box(0.10, 14.4, 0.03, "#bfe8dc", mat=PAPER).move(-6 - 22 + i * 4, 8.6, 0.40)
    for j in range(4):
        p.box(45, 0.10, 0.03, "#bfe8dc", mat=PAPER).move(-6, 2.6 + j * 4, 0.40)
    return p


def wk_jar():
    p = Piece(157)
    r = random.Random(3)
    for k, c in enumerate(("#f0b429", "#d9322b", "#2f8fd0", "#1fa98a", "#efe6cc")):
        a = math.tau * k / 5
        b = Vector((math.cos(a) * 0.9, math.sin(a) * 0.7, 0.6))
        t = Vector((math.cos(a) * 2.5, math.sin(a) * 1.2, 9.2 + r.uniform(-1.2, 1.6)))
        p.stick(b, t, 0.36, c, 6, PAPER)
        d = (t - b).normalized()
        p.stick(t, t + d * 1.1, 0.36, "#e3c08c", 6, WOOD, r2=0.05)
    p.tube(2.5, 5.4, "#ffffff", 26, mat=TIN)
    p.tube(2.56, 3.6, "#d9322b", 26, mat=PAPER, lid=None).move(0, 0, 0.9)
    p.printed("soup", 0, 2.7, 3.0, -2.62, 0, "#d9322b")
    return p


def wk_spool():
    p = Piece(158)
    p.tube(2.0, 0.5, "#c98d4a", 24, mat=WOOD, lid="#d9a35c")
    p.tube(1.55, 3.2, "#e3367d", 24, mat=KNIT).move(0, 0, 0.5)
    p.tube(2.0, 0.5, "#c98d4a", 24, mat=WOOD, lid="#d9a35c").move(0, 0, 3.7)
    p.sheet(rrect(5.6, 3.6, 0.2), "#1f6fb0", t=2.2, mat=CARD, bevel=0.06).move(5.2, -1.0, 0)
    p.printed("matchbox", 5.2, 1.8, 3.2, -1.05, 0, "#1f6fb0")
    return p


def wk_lamp():
    """Hangs from above. Origin at the bulb."""
    p = Piece(159)
    p.wire([(0, 0, 3.4), (0, 0, 40)], 0.09, INK, PLASTIC)
    p.tube(5.4, 4.4, "#1f9f8a", 30, r2=1.3, mat=CARD, open_=True).move(0, 0, -0.6)
    p.bulb(0, -0.4, 1.15, AMBER, y=-0.4, glow=6.0)
    return p


NEON_POWER = 16.0
PROPS = [
    ("ti_p", ti_p, 1.3), ("ti_a", ti_a, 1.3), ("ti_r", ti_r, 1.3), ("ti_a2", ti_a2, 1.3), ("ti_v", ti_v, 1.3), ("ti_i", ti_i, 1.3), ("ti_o", ti_o, 1.3), ("ti_n", ti_n, 1.3),
    ("ti_chain", ti_chain, 0.5), ("ti_plate", ti_plate, 0.9), ("mo_ball", mo_ball, 1.7), ("mo_ring", mo_ring, 0.5), ("mo_cap", mo_cap, 1.0),
    ("mp_page", mp_page, 0.75), ("mp_ledge", mp_ledge, 0.7), ("mp_hinge", mp_hinge, 0.7), ("mp_pin", mp_pin, 0.9), ("mp_flag", mp_flag, 0.8), ("mp_lock", mp_lock, 1.0),
    ("wk_tunnel", wk_tunnel, 0.6), ("wk_stand", wk_stand, 0.5), ("wk_fan", wk_fan, 0.7), ("wk_blades", wk_blades, 0.8), ("wk_wall", wk_wall, 0.28), ("wk_tools", wk_tools, 0.6),
    ("wk_bench", wk_bench, 0.35), ("wk_jar", wk_jar, 0.8), ("wk_spool", wk_spool, 0.8), ("wk_lamp", wk_lamp, 0.7),
]
PROPS += [("nm_%d" % i, (lambda b=b, c=c, m=m, i=i: name(b, 160 + i, c, mat=m)), 0.9) for i, (b, c, m) in enumerate(NAMES)]
PROPS += [("md_%d" % k, (lambda k=k: medal(k)), 1.0) for k in (1, 2, 3)]
AIRBORNE = tuple(q[0] for q in PROPS)
