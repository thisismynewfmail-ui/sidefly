"""Madame Crease and her booth: a folded paper mouth that tells fortunes from a shoebox theatre on the workbench.

The head is a real cootie catcher, four pockets meeting in one point. Each pocket is a prop of its own that turns about the
hinge behind the mouth (its origin), so the game can snap it open both ways. Everything else is what she needs around her:
gloves, a table with a folding board, a light bulb for a crystal ball, and the theatre.
"""
import numpy as np
from mathutils import noise

from parts import *

SHRIK = "Shrikhand-Regular"
PLUM, WINE, GOLDC, LILAC = "#4b2a63", "#8e1f3f", "#f0b32c", "#8b4fe0"
A = 8.5                                            # half the width of the closed mouth
G = 0.10                                           # half the gap between two pockets
COLS = {"red": "#d8382e", "blue": "#2563b8", "gold": "#efae28", "mint": "#1fae92"}


# --- folded paper: triangles in space with a little life in them ------------------------------------------------------------------
class Fold:
    """One flat of folded paper, a triangle in space, slightly puffed and creased. out: the way it looks."""

    def __init__(self, a, b, c, out, puff=0.35, crumple=0.10, seed=0.0):
        self.a, self.b, self.c = Vector(a), Vector(b), Vector(c)
        self.n = (self.b - self.a).cross(self.c - self.a).normalized()
        if self.n.dot(Vector(out)) < 0:
            self.n = -self.n
        self.puff, self.crumple, self.seed = puff, crumple, seed

    def bary(self, q):
        v0, v1, v2 = self.b - self.a, self.c - self.a, q - self.a
        d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01
        v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        return 1 - v - w, v, w

    def raised(self, q):
        """Where the paper really is above the flat triangle at q."""
        u, v, w = self.bary(q)
        m = max(min(u, v, w), 0.0)
        k = max(27 * u * v * w, 0.0) ** 0.8 if min(u, v, w) > 0 else 0.0
        h = self.puff * k
        if self.crumple:
            h += self.crumple * min(m * 9, 1.0) * (noise.noise(q * 0.42 + Vector((self.seed, 0, 0))) + 0.6 * noise.noise(q * 1.1 + Vector((0, self.seed, 0))))
        return h

    def skin(self, p, color, mat=PAPER, n=9, scale=1.0, rim=CREAM, thick=0.16, both=None):
        """Lay the paper itself. both: colour of the back, if it can be seen."""
        before = p._begin()
        e1 = (self.b - self.a).normalized()
        e2 = self.n.cross(e1)
        k = scale / METRES.get(mat, 1.0)
        rows = []
        for i in range(n + 1):
            rows.append([])
            for j in range(n + 1 - i):
                q = self.a + (self.b - self.a) * (i / n) + (self.c - self.a) * (j / n)
                rows[-1].append(p.bm.verts.new(q + self.n * self.raised(q)))
        uv = lambda v: ((v.co - self.a).dot(e1) * k, (v.co - self.a).dot(e2) * k)
        for i in range(n):
            for j in range(n - i):
                for t in ((rows[i][j], rows[i + 1][j], rows[i][j + 1]), (rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]) if j < n - i - 1 else None):
                    if t is None:
                        continue
                    f = p._face(t, color, mat, [uv(v) for v in t])
                    f.normal_update()
                    if f.normal.dot(self.n) < 0:
                        f.normal_flip()
                    f.smooth = True
        # the cut edge of the paper all around
        ring = [rows[i][0] for i in range(n + 1)] + [rows[n - j][j] for j in range(1, n + 1)] + [rows[0][n - j] for j in range(1, n)]
        low = [p.bm.verts.new(v.co - self.n * thick) for v in ring]
        mid = (self.a + self.b + self.c) / 3
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            f = p._face((ring[i], ring[j], low[j], low[i]), rim, PAPER, ((0, 0), (0.1, 0), (0.1, 0.05), (0, 0.05)), edge=True)
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - mid) < 0:
                f.normal_flip()
        if both:
            vs = [p.bm.verts.new(q - self.n * thick) for q in (self.a, self.b, self.c)]
            f = p._face(vs, both, mat, [uv(v) for v in vs])
            f.normal_update()
            if f.normal.dot(self.n) > 0:
                f.normal_flip()
        return p._end(before)

    def lay(self, p, lift=0.0):
        """What was added last was drawn on the front plane: press it onto this paper, seen from the audience."""
        ny = self.n.y

        def on(x, y, z):
            t = (self.n.dot(self.a) - self.n.x * x - self.n.z * z) / ny        # the plane's y at this x, z
            q = Vector((x, t, z))
            return q.x, t - self.raised(q) / max(-ny, 0.2) - lift + y, q.z
        return p.warp(on)


def cut(p, outline, color, mat=PAPER, step=0.7, scale=1.0):
    """A flat shape with enough points inside to follow a curved paper: rows of quads clipped to a convex-ish outline."""
    p.decal(outline, color, mat, scale, y=0.0)
    xs, zs = [q[0] for q in outline], [q[1] for q in outline]
    if max(max(xs) - min(xs), max(zs) - min(zs)) < step * 1.6:
        return p
    known = set(p.bm.verts) - set(p.last)
    for axis, lo, hi in ((0, min(xs), max(xs)), (2, min(zs), max(zs))):
        k = math.ceil(lo / step) * step
        while k < hi:
            if lo + 1e-3 < k < hi - 1e-3:
                vs = [v for v in p.bm.verts if v not in known]
                fs = {f for v in vs for f in v.link_faces}
                es = {e for v in vs for e in v.link_edges}
                at, no = [0, 0, 0], [0, 0, 0]
                at[axis], no[axis] = k, 1
                bmesh.ops.bisect_plane(p.bm, geom=vs + list(es) + list(fs), dist=1e-4, plane_co=at, plane_no=no)
            k += step
    p.last = [v for v in p.bm.verts if v not in known]
    return p


# --- the head -------------------------------------------------------------------------------------------------------------------------
def pocket(sx, sz, name):
    """One of the four. sx, sz: which side of the face. Its hinge line goes through the origin."""
    col = COLS[name]
    p = Piece(200 + hash_(name))
    top = sz > 0
    T = (sx * G, -8.8, sz * G)
    S1 = (sx * A, -1.4, sz * G)
    S2 = (sx * G, -1.4, sz * A)
    C = (sx * (A + 0.55), -3.3, sz * (A + 0.55))
    O = (sx * G, 1.6, sz * G)
    low = Fold(T, S1, C, (0, -1, 0), 0.42, 0.13, 3.0 * sx + sz)          # beside the lips
    side = Fold(T, C, S2, (0, -1, 0), 0.42, 0.13, 7.0 * sx + 2 * sz)     # beside the middle seam
    low.skin(p, col, scale=1.3)
    side.skin(p, shade(col, 0.90), scale=1.3)
    # inside: pink paper with the numbers everybody remembers
    roof = Fold(T, S1, O, (0, 0, -sz), 0.0, 0.05, 1.0)
    wall = Fold(T, S2, O, (-sx, 0, 0), 0.0, 0.05, 2.0)
    roof.skin(p, "#f3c9bd", n=5)
    wall.skin(p, "#f6e2c4", n=5)
    # print on the outside, a different one on each
    r = p.rng
    inside = lambda f, x, z, m: min(f.bary(Vector((x, f.a.y, z)) if False else _on(f, x, z))) > m
    if name == "red":
        for i in range(12):
            for j in range(12):
                x, z = sx * (0.7 + i * 0.95 + (0.47 if j % 2 else 0)), sz * (0.8 + j * 0.82)
                for f in (low, side):
                    if inside(f, x, z, 0.045):
                        cut(p, circle(0.10 + 0.020 * (i + j), 9, x, z), "#ff8a63", PAPER)
                        f.lay(p, 0.035)
    elif name == "blue":
        for i in range(8):
            for j in range(8):
                x, z = sx * (1.0 + i * 1.3 + (0.65 if j % 2 else 0)), sz * (1.0 + j * 1.15)
                for f in (low, side):
                    if inside(f, x, z, 0.06):
                        cut(p, star(0.40, 0.17, 5, x, z, r.uniform(0, 1)), "#ffe39a" if (i + j) % 3 == 0 else "#9cc9ff", PAPER)
                        f.lay(p, 0.035)
    elif name == "gold":
        for k in range(-3, 15):                                          # slanted stripes, cut off at the folds
            for f in (low, side):
                q = _stripe(f, sx, sz, 0.55 + k * 1.15, 0.42)
                if q:
                    cut(p, q, "#d9772a", PAPER, 0.6)
                    f.lay(p, 0.03)
    else:
        for i in range(9):
            for j in range(9):
                x, z = sx * (0.9 + i * 1.02), sz * (0.9 + j * 1.02)
                if (i + j) % 2 == 0:
                    for f in (low, side):
                        if inside(f, x, z, 0.055):
                            cut(p, [(x - 0.36, z - 0.3), (x + 0.36, z - 0.3), (x, z + 0.36)], "#c9f5e2", PAPER)
                            f.lay(p, 0.035)
    # creases: the paper has gone white where it was folded
    for a, b, f in ((T, C, low), (T, C, side)):
        a, b = Vector(a), Vector(b)
        w = 0.13
        q = [(a.x, a.z), (b.x, b.z)]
        d = Vector((q[1][0] - q[0][0], q[1][1] - q[0][1])).normalized()
        m = Vector((-d.y, d.x)) * w
        inner = Vector((f.b.x + f.c.x + f.a.x, f.b.z + f.c.z + f.a.z)) / 3 - Vector(q[0])
        if m.dot(inner) < 0:
            m = -m
        o = [(q[0][0] + d.x * 0.4, q[0][1] + d.y * 0.4), (q[1][0] - d.x * 0.3, q[1][1] - d.y * 0.3)]
        cut(p, [o[0], o[1], (o[1][0] + m.x, o[1][1] + m.y), (o[0][0] + m.x, o[0][1] + m.y)], mix(col, "#ffffff", 0.62), PAPER, 0.7)
        f.lay(p, 0.05)
    # lipstick along the mouth line
    if top:
        lip = [(0.05, 0.10), (6.6, 0.10), (6.9, 0.30), (5.4, 0.95), (3.6, 1.62), (2.1, 1.85), (1.0, 1.55), (0.05, 1.05)]
    else:
        lip = [(0.05, 0.10), (6.6, 0.10), (6.8, 0.30), (5.6, 1.10), (3.9, 1.85), (2.0, 2.25), (0.05, 2.30)]
    lip = [(sx * x, sz * z) for x, z in smooth_open(lip)]
    cut(p, lip, "#c4123a", PLASTIC, 0.5)
    low.lay(p, 0.10)
    shine = [(1.4, 1.0), (3.2, 0.95), (4.6, 0.62), (3.2, 1.18), (1.6, 1.32)] if top else [(1.0, 1.3), (3.0, 1.15), (4.8, 0.7), (3.2, 1.42), (1.2, 1.62)]
    cut(p, [(sx * x, sz * z) for x, z in shine], "#ff8fa6", PLASTIC, 0.5)
    low.lay(p, 0.13)
    if top:
        # one eye, sunk into the fold, with a painted lid and real lashes
        ex, ez, er = sx * 4.55, 4.75, 2.25
        y = -7.0
        p.tube(er * 1.22, 3.4, "#2b2140", 26, r2=er * 1.55, mat=PLASTIC, axis="Y", open_=True).turn(180, "Z").move(ex, y + 0.1, ez)
        lid = [(ex + math.cos(math.radians(a)) * er * 1.62, ez + math.sin(math.radians(a)) * er * 1.58) for a in range(4, 177, 8)]
        p.sheet(lid + [(ex - er * 1.40, ez - 0.35), (ex + er * 1.40, ez - 0.35)], LILAC, t=0.45, mat=KNIT, bevel=0.12).move(0, y + 0.42, 0)
        p.sheet(arc(er * 1.42, 14, 166, 18, ex, ez + 0.05), "#ffd34d", t=0.12, mat=FOIL, bevel=0.0).move(0, y + 0.28, 0)
        p.eye(ex, ez, er, y, iris="#e8a02a" if sx < 0 else "#18b7a0")
        for k in range(5):
            a = math.radians(90 + sx * (-46 + k * 21))
            c, s = math.cos(a), math.sin(a)
            r0, r1 = er * 1.14, er * (1.75 + 0.10 * (k % 2))
            bend = -sx * 0.30
            pts = [(ex + c * r0, y - 0.5, ez + s * r0), (ex + c * (r0 + r1) / 2 + bend * 0.3, y - 1.25, ez + s * (r0 + r1) / 2 + 0.12), (ex + c * r1 + bend, y - 1.55, ez + s * r1 + 0.55)]
            p.wire(pts, 0.17, INK, PLASTIC, k=6, r2=0.05)
    else:
        cut(p, circle(1.30, 22, sx * 6.75, -2.75), "#ff8a7c", PAPER, 0.5)                                      # rouge
        low.lay(p, 0.07)
        if sx > 0:                                                        # beauty spot: a trouser button
            p.sheet(circle(0.62, 20, 5.0, -4.1), INK, t=0.3, mat=PLASTIC, bevel=0.12).move(0, -6.35, 0)
            for dx, dz in ((-0.16, -0.16), (0.16, -0.16), (-0.16, 0.16), (0.16, 0.16)):
                p.sheet(circle(0.085, 8, 5.0 + dx, -4.1 + dz), CREAM, t=0, mat=PAPER).move(0, -6.37, 0)
    # numbers in the mouth
    n = {"red": (1, 2), "blue": (4, 3), "gold": (7, 8), "mint": (6, 5)}[name]
    m = p.mark()
    p.text(str(n[0]), 2.6, WINE, t=0.05, font=SHRIK, mat=PAPER)
    p.group(m).turn(90 if top else -90, "X")
    p.move(sx * 3.0, -2.2 - (1.0 if top else -0.9), sz * (G + 0.06) * 1.0)
    return p


def chin(sx):
    """Her name, glued to her chin. It moves with the lower lip."""
    p = Piece(208 + (sx > 0))
    p.text("MADAME" if sx < 0 else "CREASE", 1.62, CREAM, t=0.26, font=SHRIK, mat=PAPER, edge_col=shade(COLS["gold" if sx < 0 else "mint"], 0.45))
    return p.turn(sx * -4, "Y").move(sx * 4.65, -4.75, -7.55)


def hash_(s):
    return sum(ord(c) for c in s) % 50


def _on(f, x, z):
    t = (f.n.dot(f.a) - f.n.x * x - f.n.z * z) / f.n.y
    return Vector((x, t, z))


def _stripe(f, sx, sz, at, w):
    """The part of a slanted stripe that lies on this fold, in front view."""
    tri = [(f.a.x, f.a.z), (f.b.x, f.b.z), (f.c.x, f.c.z)]
    c = (sum(q[0] for q in tri) / 3, sum(q[1] for q in tri) / 3)
    tri = [(c[0] + (q[0] - c[0]) * 0.93, c[1] + (q[1] - c[1]) * 0.93) for q in tri]
    d = lambda q: q[0] * sx * 0.86 + q[1] * sz * 0.52
    out = tri
    for lim, s in ((at, 1), (at + w, -1)):
        new = []
        for i in range(len(out)):
            a, b = out[i], out[(i + 1) % len(out)]
            da, db = (d(a) - lim) * s, (d(b) - lim) * s
            if da >= 0:
                new.append(a)
            if da * db < 0:
                t = da / (da - db)
                new.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        out = new
        if len(out) < 3:
            return None
    area = abs(sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))) / 2
    return out if area > 0.05 else None


def smooth_open(pts, times=2):
    """Rounds the corners of a lip but keeps its straight side on the mouth line."""
    a, b, rest = pts[0], pts[1], pts[1:] + [pts[0]]
    for _ in range(times):
        out = [rest[0]]
        for i in range(len(rest) - 1):
            p, q = rest[i], rest[i + 1]
            out.append((p[0] * 0.75 + q[0] * 0.25, p[1] * 0.75 + q[1] * 0.25))
            out.append((p[0] * 0.25 + q[0] * 0.75, p[1] * 0.25 + q[1] * 0.75))
        out.append(rest[-1])
        rest = out
    return [a] + rest[:-1] + ([] if rest[-1] == a else [rest[-1]])


def throat():
    """What you see behind the folds: rings of dark paper, going down."""
    p = Piece(210)
    for i, c in enumerate(("#3a1030", "#5a1838", "#7c2040", "#2a0b26", "#12040f")):
        o = [(x * (8.2 - i * 1.45), z * (8.2 - i * 1.45)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p.sheet(o, c, t=0.3, mat=PAPER, bevel=0.06, edge_col=shade(c, 1.6)).turn(0, "Y").move(0, 1.8 + i * 0.25 - i * 0.5, 0)
    return p


def hat():
    """A turban wound from tartan, with a bottle cap and a feather. It sits on the upper lip and tips back with it."""
    p = Piece(211)
    for k, (w, z, c, m) in enumerate(((15.6, 8.2, PLUM, KNIT), (14.6, 10.3, GOLDC, KNIT), (12.6, 12.2, PLUM, KNIT), (9.0, 13.8, "#6d3f92", KNIT))):
        q = p.mark()
        n = 26
        r = 1.65 - 0.12 * k
        pts = [(math.sin(math.pi * (i / n - 0.5)) * w / 2, 2.4 - math.cos(math.pi * (i / n - 0.5)) * 3.6, z + 0.55 * math.sin(math.pi * i / n) + 0.25 * math.sin(i * 0.9 + k)) for i in range(n + 1)]
        p.wire(pts, r, c, m, k=12)
        p.group(q)
    p.sheet(circle(1.9, 26, 0, 10.6), BRASS, t=0.6, mat=TIN, bevel=0.2).move(0, -3.5, 0)
    p.sheet(circle(1.45, 24, 0, 10.6), "#e3367d", t=0.7, mat=PLASTIC, bevel=0.5).move(0, -3.9, 0)
    # the feather is a leaf of newspaper
    q = p.mark()
    leaf = [(0, 0), (1.5, 1.6), (2.1, 4.2), (1.7, 7.0), (0.2, 9.6), (-1.0, 7.4), (-1.5, 4.4), (-1.0, 1.8)]
    p.sheet(smooth(leaf, 2), "#fff4dc", t=0.10, mat=NEWS, bevel=0.0, scale=1.2)
    for i in range(7):
        z = 2.0 + i * 1.0
        for s in (-1, 1):
            p.band([(0.05, z), (s * (0.95 - abs(i - 2.0) * 0.10), z + 0.85)], 0.07, "#6b5a86", y=-0.02, closed=False)
    p.wire([(0, -0.05, -0.6), (0.1, -0.08, 4.0), (0.2, -0.05, 9.2)], 0.10, "#d8b070", WOOD, k=5, r2=0.03)
    p.group(q).turn(52, "Y").move(1.3, -2.8, 11.2)
    return p


def hoop():
    """An earring: a brass curtain ring with bottle caps. Hangs from the origin."""
    p = Piece(212)
    p.wire([(math.sin(math.tau * i / 26) * 2.3, 0, -2.5 - math.cos(math.tau * i / 26) * -2.3) for i in range(26)], 0.26, BRASS, TIN, closed=True, k=8)
    p.wire([(0, 0, 0.3), (0, 0, -0.3)], 0.12, BRASS, TIN)
    for s, c in ((-1, "#1fae92"), (0, "#d8382e"), (1, "#2563b8")):
        p.ball(0.52, c, 12, 8, PLASTIC).move(s * 1.15, 0, -5.0 + abs(s) * 0.55)
        p.wire([(s * 1.10, 0, -4.6 + abs(s) * 0.45), (s * 1.15, 0, -4.4 + abs(s) * 0.5)], 0.10, BRASS, TIN)
    return p


def inside():
    """The mouth folded right open: a square with four fields, one under each flap."""
    p = Piece(213)
    w = 9.0
    p.sheet([(-w, -w), (w, -w), (w, w), (-w, w)], "#efe0bf", t=0.35, mat=PAPER, bevel=0.10, edge_col=CREAM)
    for k in range(4):
        a = math.radians(90 * k)
        turn = lambda q: [(x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)) for x, z in q]
        p.decal(turn([(-7.6, 8.35), (7.6, 8.35), (0, 0.75)]), "#2b1a4a", PAPER, y=-0.03)
        o = turn([(-6.5, 7.9), (6.5, 7.9), (0, 1.4)])
        p.band(o, 0.13, GOLDC, y=-0.05)
        for x, z, s in ((-4.6, 7.1, 0.34), (4.6, 7.1, 0.34), (-3.0, 5.4, 0.22), (3.0, 5.4, 0.22), (0, 2.5, 0.26)):
            q = turn([(x, z)])[0]
            p.decal(star(s, s * 0.42, 4, q[0], q[1], 0.4), "#ffe39a", PAPER, y=-0.05)
    for s in (-1, 1):
        p.band([(-w + 0.2, s * (w - 0.2)), (w - 0.2, -s * (w - 0.2))], 0.10, "#c9b58c", y=-0.02, closed=False)
    return p


def flap(k):
    """One of the four doors, closed. Its hinge is the origin; it hangs, stands or swings from the outer edge of the square."""
    name = ("red", "blue", "mint", "gold")[k]                          # top, right, bottom, left
    p = Piece(220 + k)
    a = math.radians(-90 * k)
    rot = lambda x, z: (x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a))
    q = [rot(-8.55, 0), rot(8.55, 0), rot(0, -8.55)]
    f = Fold(*[(x, 0, z) for x, z in q], (0, -1, 0), 0.30, 0.10, k * 5.0)
    f.skin(p, "#fbf3df", n=10, thick=0.14, both="#f7e7c4", scale=1.2)
    band_ = [rot(-7.7, -0.35), rot(7.7, -0.35), rot(6.6, -1.45), rot(-6.6, -1.45)]
    cut(p, band_, COLS[name], PAPER, 0.7)
    f.lay(p, 0.04)
    for i in range(9):
        x = -5.6 + i * 1.4
        cut(p, [rot(x - 0.42, -0.62), rot(x + 0.42, -0.62), rot(x, -1.22)], "#fff4dc", PAPER, 0.7)
        f.lay(p, 0.06)
    for s in (-1, 1):
        x, z = rot(s * 3.9, -2.6)
        cut(p, star(0.55, 0.22, 5, x, z, 0.3 * s + math.pi / 2), COLS[name], PAPER, 0.5)
        f.lay(p, 0.04)
    x, z = rot(0, -3.55)
    m = p.mark()
    p.text(str(k + 1 if k < 2 else k + 3), 3.9, COLS[name], t=0.30, font=SHRIK, mat=PAPER, edge_col=shade(COLS[name], 0.45))
    p.group(m)
    xs, zs = [v.co.x for v in p.last], [v.co.z for v in p.last]
    p.move(x - (min(xs) + max(xs)) / 2, -0.62, z - (min(zs) + max(zs)) / 2)
    return p


# --- the rest of her ---------------------------------------------------------------------------------------------------------------------
def finger(p, a, b, c, r, color, mat=KNIT, n=10):
    """A stuffed finger: two bones and a round tip."""
    a, b, c = Vector(a), Vector(b), Vector(c)
    pts = []
    for i in range(9):
        t = i / 8
        pts.append(a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t)
    p.wire([tuple(q) for q in pts], r, color, mat, k=n, r2=r * 0.92)
    p.ball(r * 0.98, color, n, 8, mat).move(*c)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    return p


def glove(side=1):
    """A stuffed glove seen from the back of the hand, fingers down. The wrist is the origin."""
    p = Piece(214)
    skin, m = "#f4ead2", PAPER
    b = p.mark()
    p.ball(2.35, skin, 22, 14, m, scale=0.8)
    p.size(1.02, 0.56, 1.02).move(0, 0, -3.0)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    for x, z, dx, l in ((-1.45, -4.3, -0.35, 2.5), (0.05, -4.75, 0.0, 2.9), (1.5, -4.3, 0.35, 2.5)):
        finger(p, (x, 0.0, z), (x + dx * 0.6, -0.35, z - l * 0.55), (x + dx, 0.1, z - l), 0.82, skin, m)
    finger(p, (-1.7, 0.0, -2.2), (-3.2, -0.4, -2.8), (-3.7, -0.2, -4.4), 0.80, skin, m)
    p.group(b)
    for x in (-1.0, 0.05, 1.1):                                        # three seams on the back of the hand
        p.wire([(x * 0.9, -1.22 + abs(x) * 0.10, -1.9), (x, -1.40 + abs(x) * 0.10, -3.0), (x * 1.08, -1.20 + abs(x) * 0.10, -4.1)], 0.10, "#6b4a86", PLASTIC, k=5)
    p.tube(2.0, 2.2, PLUM, 22, r2=2.35, mat=KNIT, open_=True).size(1, 0.72, 1).move(0, 0, -1.3)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    p.wire([(math.cos(math.tau * i / 24) * 2.42, math.sin(math.tau * i / 24) * 1.74, 0.9) for i in range(24)], 0.34, GOLDC, KNIT, closed=True, k=8)
    p.sheet(circle(0.62, 18, 0, -0.2), "#e3367d", t=0.3, mat=PLASTIC, bevel=0.12).move(0, -1.85, 0)
    p.wire([(math.cos(math.tau * i / 14) * 0.92, math.sin(math.tau * i / 14) * 0.92, -6.05) for i in range(14)], 0.17, BRASS, TIN, closed=True, k=6)
    p.sheet(circle(0.48, 14, 0.05, -6.05), "#19e3ff", t=0.4, mat=PLASTIC, bevel=0.2).move(0, -1.25, 0)
    if side < 0:
        q = Piece(214)
        q.add(p, mirror=True)
        return q
    return p


def link():
    """One square of the folded strip her arms and neck are made of."""
    p = Piece(215)
    p.sheet([(-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25)], "#f0b32c", t=0.22, mat=PAPER, bevel=0.06, back=True, edge_col=CREAM)
    p.band([(-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95)], 0.12, "#8e1f3f", y=-0.02)
    return p


def link2():
    p = Piece(216)
    p.sheet([(-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25)], "#7a4bb8", t=0.22, mat=PAPER, bevel=0.06, back=True, edge_col=CREAM)
    p.band([(-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95)], 0.12, "#ffe39a", y=-0.02)
    return p


def bust():
    """Her shoulders: a bell of knitted shawls over a lampshade. Stands on the origin, neck at z = 13."""
    p = Piece(217)

    def bell(r0, r1, z0, z1, color, mat, folds, deep, trim, scale=1.0):
        n, m = 72, 8
        rows = []
        for j in range(m + 1):
            t = j / m
            z = z1 + (z0 - z1) * t
            r = r1 + (r0 - r1) * (t ** 0.85)
            row = []
            for i in range(n + 1):
                a = math.pi * (1.06 * i / n - 0.03) + math.pi
                w = 1 + deep * t * math.sin(folds * a)
                row.append(p.bm.verts.new((math.cos(a) * r * w, math.sin(a) * r * 0.62 * w, z + (0.55 * abs(math.sin(folds * a / 2)) * -1 if j == m else 0))))
            rows.append(row)
        k = scale / METRES[mat]
        for j in range(m):
            for i in range(n):
                q = (rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1])
                l = math.pi * r0 / n
                uv = ((i * l * k, -j * k * (z1 - z0) / m), (i * l * k, -(j + 1) * k * (z1 - z0) / m), ((i + 1) * l * k, -(j + 1) * k * (z1 - z0) / m), ((i + 1) * l * k, -j * k * (z1 - z0) / m))
                f = p._face(q, color, mat, uv)
                f.normal_update()
                if f.normal.y > 0 and abs(f.normal.y) > 0.02 or f.normal.dot(Vector((q[0].co.x, q[0].co.y, 0))) < 0:
                    f.normal_flip()
                f.smooth = True
        pts = [tuple(v.co + Vector((0, -0.05, 0))) for v in rows[-1]]
        p.wire(pts, 0.30, trim, KNIT, k=6)
        for i in range(2, n - 1, 3):                                   # tassels
            v = rows[-1][i].co
            p.stick((v.x, v.y - 0.1, v.z - 0.1), (v.x * 1.01, v.y - 0.15, v.z - 1.5), 0.20, trim, 5, KNIT, r2=0.28)
    bell(14.5, 7.0, 0.5, 8.0, "#7c2350", KNIT, 14, 0.035, GOLDC, 1.4)
    bell(11.5, 3.2, 4.5, 11.8, "#ffffff", TARTAN, 12, 0.035, "#1fae92", 1.1)
    # a necklace of bottle caps and a brooch
    for i in range(9):
        a = math.radians(205 + i * 16.2)
        x, z = math.cos(a) * 5.4, 10.4 + math.sin(a) * 2.6
        y = -6.4 + abs(x) * 0.42 + 0.5
        p.sheet(cog(0.82, 14, 0.14, x, z), (BRASS, "#d8382e", "#c9ced8", "#1fae92")[i % 4], t=0.35, mat=TIN, bevel=0.12).move(0, y - 0.2, 0)
    p.tube(3.4, 1.6, GOLDC, 26, r2=3.0, mat=KNIT, open_=True).move(0, 0.3, 11.2)
    return p


# --- the table -------------------------------------------------------------------------------------------------------------------------------
def table():
    """A round table under a cloth, origin in the middle of its top. The cloth hides the rest."""
    p = Piece(230)
    R, sq = 19.0, 0.45
    n = 96
    top = [p.bm.verts.new((math.cos(math.tau * i / n) * R, math.sin(math.tau * i / n) * R * sq, 0)) for i in range(n)]
    f = p.bm.faces.new(top)
    f.normal_update()
    if f.normal.z < 0:
        f.normal_flip()
    p._paint((f,), "#6d2f86", KNIT, 1.3)
    prev = None
    rows = 7
    for j in range(rows + 1):
        t = j / rows
        row = []
        for i in range(n + 1):
            a = math.pi + math.pi * i / n
            w = 1 + 0.045 * t * math.sin(a * 22) + 0.02 * t * math.sin(a * 9 + 1)
            row.append(p.bm.verts.new((math.cos(a) * R * w, math.sin(a) * R * sq * w - 0.4 * t, -9.0 * t - (0.8 * abs(math.sin(a * 11)) if j == rows else 0))))
        if prev:
            k = 1.3 / METRES[KNIT]
            l = math.pi * R / n
            for i in range(n):
                q = (prev[i], row[i], row[i + 1], prev[i + 1])
                f = p._face(q, "#5d2674", KNIT, ((i * l * k, -(j - 1) * 1.3 * k), (i * l * k, -j * 1.3 * k), ((i + 1) * l * k, -j * 1.3 * k), ((i + 1) * l * k, -(j - 1) * 1.3 * k)))
                f.normal_update()
                if f.normal.dot(Vector((q[0].co.x, q[0].co.y, 0))) < 0:
                    f.normal_flip()
                f.smooth = True
        prev = row
    p.wire([tuple(v.co) for v in prev], 0.36, GOLDC, KNIT, k=6)
    p.wire([(math.cos(math.pi + math.pi * i / 60) * R, math.sin(math.pi + math.pi * i / 60) * R * sq - 0.1, 0.0) for i in range(61)], 0.26, GOLDC, KNIT, k=6)
    for i in range(13):                                                # moons and stars cut from felt
        a = math.pi + math.pi * (i + 0.5) / 13
        x, y, z = math.cos(a) * R * 1.02, math.sin(a) * R * sq * 1.03 - 0.55, -4.4 - 0.7 * (i % 2)
        m = p.mark()
        if i % 2:
            p.sheet(star(1.35, 0.58, 5), "#ffe39a", t=0.14, mat=KNIT, bevel=0.0)
        else:
            c1 = [(math.cos(math.radians(b)) * 1.35, math.sin(math.radians(b)) * 1.35) for b in range(50, 311, 20)]
            c2 = [(0.62 + math.cos(math.radians(b)) * 1.02, math.sin(math.radians(b)) * 1.02) for b in range(290, 69, -20)]
            p.sheet(c1 + c2, "#f4ead2", t=0.14, mat=KNIT, bevel=0.0)
        p.group(m).turn(math.degrees(a) + 90 if abs(math.cos(a)) < 0.96 else math.copysign(60, math.cos(a)), "Z").move(x, y, z)
    return p


def easel():
    """The folding board: a green cutting mat on double-wall board, with a ruler for a ledge. Origin in the middle of the
    ledge; it stands upright here, the game leans it back or lays it flat."""
    p = Piece(231)
    p.sheet(rrect(22, 14.6, 0.6), K_, t=1.0, layers=2, bevel=0.12)
    p.sheet(rrect(20.8, 13.3, 0.4, 0, 0.75), "#17806c", t=0.25, mat=PLASTIC, bevel=0.08).move(0, -0.25, 0)
    for i in range(21):
        p.decal(rect(0.05 if i % 5 else 0.11, 12.7, -10 + i, 1.0), "#7fd6c0", PAPER, y=-0.27)
    for j in range(13):
        p.decal(rect(20.2, 0.05 if j % 5 else 0.11, 0, 1.2 + j), "#7fd6c0", PAPER, y=-0.27)
    p.sheet(rect(22.6, 1.1, 0, -0.35), "#d9a35c", t=1.7, mat=WOOD, bevel=0.12).move(0, -1.7, 0)
    for i in range(23):
        p.decal(rect(0.07, 0.62 if i % 5 == 0 else 0.36, -11 + i, 0.13 if i % 5 else -0.13), INK, PAPER, y=-1.73)
    return p


def ball():
    """A light bulb on a cushion does for a crystal ball. Origin under the cushion."""
    p = Piece(232)
    p.ball(3.4, "#a8234f", 26, 14, KNIT, scale=1.2).size(1.12, 0.9, 0.40).move(0, 0, 1.3)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    p.wire([(math.cos(math.tau * i / 30) * 3.85, math.sin(math.tau * i / 30) * 3.1, 1.3) for i in range(30)], 0.24, GOLDC, KNIT, closed=True, k=6)
    for s in (-1, 1):
        p.tube(0.5, 1.3, GOLDC, 10, r2=0.75, mat=KNIT).turn(180, "X").move(s * 3.9, -0.6, 1.2)
    p.tube(1.35, 1.7, "#c9ced8", 20, mat=TIN).move(0, 0, 2.2)
    for k in range(3):
        p.wire([(math.cos(math.tau * i / 20) * 1.42, math.sin(math.tau * i / 20) * 1.42, 2.55 + k * 0.45 + 0.02 * i) for i in range(21)], 0.13, "#9aa3b2", TIN, k=5)
    return p


def glass():
    """The bulb itself, white: the game lets it glow in the colour of the risk. Origin in its middle."""
    p = Piece(233)
    n, rings = 28, 14
    rows = []
    prof = [(0.0, 3.1), (0.9, 2.95), (1.8, 2.5), (2.55, 1.75), (2.95, 0.75), (3.0, -0.3), (2.7, -1.35), (2.1, -2.3), (1.55, -3.1), (1.3, -3.9)]
    for r, z in prof:
        rows.append([p.bm.verts.new((math.cos(math.tau * i / n) * r, math.sin(math.tau * i / n) * r, z)) for i in range(n)] if r > 0 else [p.bm.verts.new((0, 0, z))])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            k = (i + 1) % n
            f = p._face((a[0], b[i], b[k]) if len(a) == 1 else (a[i], b[i], b[k], a[k]), "#ffffff", NEON, None)
            f.normal_update()
            if f.normal.dot(f.calc_center_median()) < 0:
                f.normal_flip()
            f.smooth = True
            for l in f.loops:
                l[p.aux].uv = (0.05, 0.5)
    return p


def candle():
    """In a bottle cap. The flame is its own piece."""
    p = Piece(234)
    p.tube(2.1, 0.8, "#d8382e", 22, r2=1.9, mat=TIN)
    p.tube(1.15, 5.2, "#f6edd8", 18, mat=PLASTIC).move(0, 0, 0.5)
    r = p.rng
    for k in range(7):
        a = math.radians(200 + k * 24)
        l = r.uniform(0.9, 2.6)
        p.stick((math.cos(a) * 1.12, math.sin(a) * 1.12, 5.6), (math.cos(a) * 1.2, math.sin(a) * 1.2, 5.6 - l), 0.24, "#fff6e4", 7, PLASTIC, r2=0.32)
        p.ball(0.34, "#fff6e4", 8, 6, PLASTIC).move(math.cos(a) * 1.2, math.sin(a) * 1.2, 5.6 - l)
    p.stick((0, 0, 5.6), (0.1, 0, 6.5), 0.09, INK, 5, PLASTIC)
    return p


def flame():
    p = Piece(235)
    o = smooth([(0, 0), (0.62, 0.7), (0.72, 1.5), (0.3, 2.5), (0.05, 3.4), (-0.35, 2.4), (-0.7, 1.5), (-0.6, 0.7)], 2)
    p.sheet(o, "#ffb02e", t=0.3, mat=NEON, bevel=0.1)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.05, 0.5)
    p.halo(0, 1.4, 5.5, "#ff9a2a", y=-0.3, power=0.8, phase=0.05)
    return p


def card():
    """A tent card on the table."""
    p = Piece(236)
    p.sheet(rrect(9.4, 5.0, 0.3), "#fbf3df", t=0.12, mat=PAPER, bevel=0.03)
    p.band(rrect(8.7, 4.3, 0.2, 0, 0.35), 0.10, GOLDC, y=-0.03)
    p.text("the house", 1.35, INK, t=0.05, font=SHRIK, z=2.75, mat=PAPER)
    p.text("always folds", 1.35, "#c4123a", t=0.05, font=SHRIK, z=0.95, mat=PAPER)
    p.last = list(p.bm.verts)
    p.turn(-14, "X")
    return p


def paper_hat():
    """The Snapper wears a hat folded from the sports pages. Sits on the upper lip."""
    p = Piece(237)
    f = Fold((-9.6, -0.8, 8.4), (9.6, -0.8, 8.4), (0, 1.0, 17.6), (0, -1, 0), 0.7, 0.12, 4.0)
    f.skin(p, "#fff4dc", NEWS, n=12, scale=0.9, both="#fff4dc")
    g = Fold((-10.4, -2.0, 8.0), (10.4, -2.0, 8.0), (8.0, -1.7, 11.3), (0, -1, 0), 0.12, 0.10, 5.0)
    h = Fold((-10.4, -2.0, 8.0), (8.0, -1.7, 11.3), (-8.0, -1.7, 11.3), (0, -1, 0), 0.12, 0.10, 6.0)
    g.skin(p, "#ffe9c4", NEWS, n=8, scale=1.1, both="#ffe9c4")
    h.skin(p, "#ffe9c4", NEWS, n=8, scale=1.1, both="#ffe9c4")
    p.sheet(star(1.7, 0.75, 5, 3.4, 11.0, 0.3 + math.pi / 2), "#d8382e", t=0.2, mat=KNIT, bevel=0.0).move(0, -2.3, 0)
    return p


def stake():
    """The tag that hangs from the Snapper's chin; the game writes on it. Hangs from the origin."""
    p = Piece(238)
    p.wire([(0, 0, 0.6), (0.15, 0, -1.6), (0, 0, -3.2)], 0.12, "#cbbd9c", PAPER, k=5)
    o = [(-4.6, -9.4), (4.6, -9.4), (4.6, -4.6), (2.8, -2.8), (-2.8, -2.8), (-4.6, -4.6)]
    p.sheet(o, "#f4e6c4", t=0.35, mat=PAPER, bevel=0.10, holes=[circle(0.42, 14, 0, -3.6)], back=True)
    p.band([(x * 0.90, (z + 6.1) * 0.90 - 6.1) for x, z in o], 0.16, LILAC, y=-0.04)
    p.wire([(math.cos(math.tau * i / 14) * 0.52, -0.05, -3.6 + math.sin(math.tau * i / 14) * 0.52) for i in range(14)], 0.14, BRASS, TIN, closed=True, k=5)
    return p


def cross():
    """The wooden cross in the Snapper's strings: two slats lashed together, a ring to hang from. Origin where they meet."""
    p = Piece(251)
    m = p.mark()
    p.sheet(rrect(19.2, 1.9, 0.7), "#c08a4a", t=1.1, mat=WOOD, scale=0.8, bevel=0.22, back=True)
    p.group(m).move(0, -0.55, -0.95)
    m = p.mark()
    p.sheet(rrect(12.8, 1.7, 0.6), "#a87238", t=1.0, mat=WOOD, scale=0.8, bevel=0.22, back=True)
    p.group(m).move(0, 0, -0.85).turn(90, "Z").move(0, 0, -1.35)
    for s in (-1, 1):                                              # notches with a turn of string, where the strings go down
        for dx in (0.0, 0.34):
            p.wire([(s * (8.7 - dx), -0.55 + math.cos(math.tau * i / 12) * 0.78, math.sin(math.tau * i / 12) * 1.12) for i in range(12)], 0.13, "#efe3c8", PAPER, closed=True, k=5)
    for i in range(6):                                             # the lashing, crosswise: over the front, under the lower slat
        k, c = -1.05 + 0.42 * i, "#e8443a" if i in (1, 4) else "#f3e7cc"
        for d in (-1, 1):
            p.wire([(d * (k - 0.75), -0.45, 1.08), (d * (k - 0.62), -1.22, 0.92), (d * k, -1.30 - 0.05 * (d + 1), 0.0), (d * (k + 0.62), -1.22, -0.92), (d * (k + 0.75), -0.45, -1.08)], 0.115, c, PAPER, k=5)
    p.wire([(math.cos(math.tau * i / 16) * 1.0, -0.5, 2.0 + math.sin(math.tau * i / 16) * 1.0) for i in range(16)], 0.24, BRASS, TIN, closed=True, k=6)
    p.printed("no_throwing", 5.3, 0.0, 1.35, y=-1.13, on="#c08a4a")
    return p


# --- the theatre: a shoebox stood on end -----------------------------------------------------------------------------------------------------
W, H = 25.0, 33.0                                    # half the width and the height of the opening


def opening(grow=0.0, n=30):
    """A flat arch, standing on z = 0."""
    a = W + grow
    pts = [(a, 0.0), (a, H * 0.62)]
    for i in range(1, n):
        t = math.pi * i / n
        pts.append((math.cos(t) * a, H * 0.62 + math.sin(t) ** 0.75 * (H * 0.38 + grow)))
    pts += [(-a, H * 0.62), (-a, 0.0)]
    return pts[::-1] if False else pts


def sockets(n=18, grow=2.05):
    """Where the bulbs sit: evenly along the arch, bottom left over the top to bottom right."""
    o = opening(grow, 60)[::-1]
    run, L = [0.0], 0.0
    for a, b in zip(o, o[1:]):
        L += math.hypot(b[0] - a[0], b[1] - a[1])
        run.append(L)
    out = []
    for i in range(n):
        s = L * (i + 0.62) / (n + 0.24)
        for k in range(len(o) - 1):
            if run[k + 1] >= s:
                t = (s - run[k]) / (run[k + 1] - run[k])
                out.append((o[k][0] + (o[k + 1][0] - o[k][0]) * t, o[k][1] + (o[k + 1][1] - o[k][1]) * t))
                break
    return out


def curtain(s):
    """One half of the curtain, closed: from the outer edge (the origin) to the middle. The shader draws it aside."""
    p = Piece(239)
    w, h = W + 1.6, H + 1.5
    nu, nv, folds = 72, 26, 8
    k = 1.2 / METRES[KNIT]
    rows = []
    for j in range(nv + 1):
        z = h * (1 - j / nv)
        rows.append([p.bm.verts.new((-s * w * i / nu, -0.55 * math.cos(math.tau * folds * i / nu) - 0.14 * math.sin(3.1 * i / nu * math.tau + j * 0.22), z)) for i in range(nu + 1)])
    for j in range(nv):
        for i in range(nu):
            q = (rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1])
            u0, u1, v0, v1 = i / nu * w * 1.25 * k, (i + 1) / nu * w * 1.25 * k, -j / nv * h * k, -(j + 1) / nv * h * k
            f = p._face(q, "#c2203f", KNIT, ((u0, v0), (u0, v1), (u1, v1), (u1, v0)))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            f.smooth = True
    p.wire([(v.co.x, v.co.y - 0.12, v.co.z + 0.45) for v in rows[-1]], 0.34, GOLDC, KNIT, k=6)
    p.wire([(v.co.x, v.co.y - 0.12, v.co.z + 1.7) for v in rows[-1]], 0.16, GOLDC, KNIT, k=5)
    return p


def tie():
    """The rope that holds a curtain back. Origin where it is knotted."""
    p = Piece(247)
    p.wire([(4.2, 0.9, 0.7), (2.0, -0.9, 0.0), (0, -1.5, -0.4), (-2.0, -0.9, 0.0), (-4.2, 0.9, 0.7)], 0.46, GOLDC, KNIT, k=8)
    p.wire([(4.2, 0.9, 0.0), (2.0, -0.8, -0.8), (0, -1.35, -1.1), (-2.0, -0.8, -0.8), (-4.2, 0.9, 0.0)], 0.40, GOLDC, KNIT, k=8)
    p.ball(0.95, GOLDC, 12, 8, KNIT).move(0, -1.5, -0.8)
    p.tube(0.7, 2.6, GOLDC, 14, r2=1.15, mat=KNIT).turn(180, "X").move(0, -1.5, -1.2)
    return p


def back():
    """The inside of the box: night-blue board with what she has chalked on it."""
    p = Piece(240)
    p.sheet(rect(2 * W + 10, H + 9, 0, -2), "#2a1b4d", t=0.8, bevel=0.1).move(0, 13.0, 0)
    for s in (-1, 1):
        p.box(1.0, 15, H + 8, "#a77f42").move(s * (W + 3.4), 5.8, -1.5)
    p.box(2 * W + 8, 15, 1.0, "#876230", bottom=True).move(0, 5.8, H + 4.5)
    r = random.Random(5)
    for i in range(46):
        x, z = r.uniform(-W, W), r.uniform(6, H + 2)
        p.decal(star(r.uniform(0.16, 0.42), 0.09, 4, x, z, r.uniform(0, 1)), "#ffe9b0" if i % 3 else "#b89cff", PAPER, y=12.95)
    # a hand with an eye in it, drawn in one line
    for s in (-1, 1):
        o = []
        for k in range(5):
            cx = -2.6 + k * 1.3
            tip = (3.8, 5.6, 6.2, 5.6, 2.4)[k]
            o += [(cx - 0.55, 1.6), (cx - 0.55, tip), (cx, tip + 0.7), (cx + 0.55, tip), (cx + 0.55, 1.6)]
        o += [(3.4, -1.0), (2.0, -4.2), (-2.0, -4.2), (-3.4, -1.0)]
        p.band([(s * 15.5 + x * 0.9, 21 + z * 0.9) for x, z in o], 0.20, "#ffd98a", y=12.95)
        p.band([(s * 15.5 + x, 20.4 + z) for x, z in smooth([(-2, 0), (0, 1.3), (2, 0), (0, -1.3)], 2)], 0.20, "#ff8fb3", y=12.94)
        p.decal(circle(0.62, 16, s * 15.5, 20.4), "#ff8fb3", PAPER, y=12.94)
    p.band(circle(13.5, 60, 0, 20), 0.18, "#8d74d8", y=12.95)
    p.band(circle(14.6, 60, 0, 20), 0.10, "#8d74d8", y=12.95)
    for i in range(24):
        a = math.tau * i / 24
        p.band([(math.cos(a) * 13.5, 20 + math.sin(a) * 13.5), (math.cos(a) * (15.8 if i % 2 else 17.6), 20 + math.sin(a) * (15.8 if i % 2 else 17.6))], 0.14, "#8d74d8", y=12.94, closed=False)
    p.box(2 * W + 9, 15.5, 1.2, "#876230", mat=WOOD).move(0, 5.6, -1.2)
    # light from the wings, out of sight behind the front
    p.neon([(-W - 2.4, 3.0), (-W - 2.4, H - 6)], "#ff3f9a", r=0.5, y=3.4, glow=0, clips=False)
    p.neon([(W + 2.4, 3.0), (W + 2.4, H - 6)], "#5a7bff", r=0.5, y=3.4, glow=0, clips=False)
    p.neon([(-W * 0.6, H + 2.4), (W * 0.6, H + 2.4)], "#ffb45a", r=0.5, y=3.4, glow=0, clips=False)
    return p


def front():
    """The proscenium: board with a painted face, felt scallops, curtains, and the sockets for eighteen bulbs."""
    p = Piece(241)
    o = chamfer(2 * W + 12.5, H + 9.5, 2.6, 0, -1.5)
    hole = opening()
    p.sheet(o, K_, t=1.8, layers=2, holes=[hole], bevel=0.18)
    p.sheet([(x * 0.985, z) for x, z in inset(o, 0.9)], "#7a2149", t=0.35, holes=[opening(1.0)], bevel=0.10).move(0, -0.35, 0)
    p.sheet(inset(o, 1.35), "#8e2750", t=0.0, mat=PAPER, holes=[opening(3.1)]).move(0, -0.37, 0)
    # a gold paper rim around the hole
    p.sheet(opening(1.15) + opening(0.05)[::-1], GOLDC, t=0.3, mat=PAPER, bevel=0.08).move(0, -0.72, 0)
    for x, z in sockets():
        p.sheet(circle(0.98, 18, x, z), "#3a1030", t=0.22, mat=PLASTIC, bevel=0.07).move(0, -0.60, 0)
        p.sheet(circle(0.62, 14, x, z), "#7b7466", t=0.62, mat=PLASTIC, bevel=0.28).move(0, -1.15, 0)
    for x, z in ((-W - 4.2, 1.2), (W + 4.2, 1.2), (-W - 4.2, H + 5.6), (W + 4.2, H + 5.6)):
        p.bolt(x, z, 0.62, -0.4, BRASS)
    for s in (-1, 1):
        for k in range(3):
            p.decal(star(1.05 - 0.2 * (k % 2), 0.42, 5, s * (W + 3.9), 9.0 + k * 6.2, 0.3 + math.pi / 2), GOLDC, FOIL, y=-0.42)
    # felt scallops hang from the arch
    n = 11
    top = opening(0.3, 40)[2:-2]
    for i in range(n):
        x0, x1 = -W * 0.92 + 2 * W * 0.92 * i / n, -W * 0.92 + 2 * W * 0.92 * (i + 1) / n
        cx = (x0 + x1) / 2
        z = lambda x: H * 0.62 + (max(1 - (x / (W + 0.3)) ** 2, 0) ** 0.5) ** 0.75 * (H * 0.38 + 0.3)
        w = (x1 - x0) / 2 + 0.25
        z0 = min(z(x0), z(x1)) + 0.4
        q = [(cx + w, z0), (cx - w, z0)] + [(cx - math.cos(math.pi * k / 12) * w, z0 - 1.6 - math.sin(math.pi * k / 12) * 2.6) for k in range(13)]
        p.sheet(q[::-1], ("#5b2a86", "#6d3aa0")[i % 2], t=0.22, mat=KNIT, bevel=0.05).move(0, 0.9 + 0.12 * (i % 2), 0)
        p.stitch([(cx - math.cos(math.pi * k / 12) * (w - 0.5), z0 - 1.5 - math.sin(math.pi * k / 12) * 2.1) for k in range(13)], 0.86 + 0.12 * (i % 2), "#ffd98a", 0.4, 0.3, 0.09, closed=False)
        p.ball(0.42, GOLDC, 10, 7, KNIT).move(cx, 0.9, z0 - 4.6)
    return p


def sign():
    """Hangs over the arch. Origin in the middle of its lower edge."""
    p = Piece(242)
    p.sheet(chamfer(38, 9.2, 1.8), KRAFT, t=1.4, layers=2, bevel=0.16)
    p.sheet(chamfer(36, 7.4, 1.3, 0, 0.9), "#241542", t=0.3, bevel=0.08).move(0, -0.3, 0)
    p.neon_text("Fortunes", 7.0, "#ff4fa0", x=0, y=-0.7, z=2.35, font="Pacifico-Regular" if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Pacifico-Regular.ttf")) else "TiltNeon-Regular", glow=4.0)
    p.neon([(-13.5, 1.75), (-6, 1.5), (0, 1.62), (6, 1.5), (13.5, 1.75)], CYAN, r=0.16, y=-0.6, glow=5)
    for s in (-1, 1):                                                  # a neon crane on either side
        at = lambda q: [(s * (14.9 + x * 0.92), 2.5 + z * 0.92) for x, z in q]
        p.neon(at([(-3.1, 2.5), (-2.3, 3.3), (-1.0, 0.8), (0.2, 0.0), (1.2, 0.9), (3.0, 3.2)]), "#ffe39a", r=0.15, y=-0.6, glow=5)
        p.neon(at([(-1.0, 0.8), (0.5, 4.7), (1.2, 0.9)]), "#ffe39a", r=0.15, y=-0.6, glow=5)
        p.wire([(s * 14, 0.3, 8.6), (s * 13.6, 0.3, 40)], 0.10, "#8a8f9c", TIN)
        p.bolt(s * 14, 8.1, 0.42, -0.1, BRASS)
    return p


def bulb_():
    """One lit bulb for the arch: a golden crane has been found. Its middle is the origin."""
    p = Piece(243)
    p.ball(0.72, "#ffc24a", 12, 8, NEON)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
        for l in f.loops:
            l[p.aux].uv = (0.05, 0.5)
    p.halo(0, 0, 3.6, "#ffa51f", y=-0.5, power=0.8, phase=0.05)
    return p


def tooth(row):
    """A comb of paper teeth for the Snapper's jaws: ivory, not quite straight."""
    p = Piece(244 + row)
    r = p.rng
    n = 6
    for s in (-1, 1):
        for i in range(n):
            t = (i + 0.5) / n
            x, y = s * (G + 0.2 + (A - 0.6) * t), -8.8 + (7.4) * t
            h = (2.5 - 1.2 * t) * r.uniform(0.85, 1.12)
            w = 0.62
            m = p.mark()
            p.sheet([(-w, 0), (w, 0), (r.uniform(-0.15, 0.15), -h)][::-1], "#f4ead2", t=0.35, mat=PLASTIC, bevel=0.10, back=True)
            p.group(m).turn(s * 41, "Z").move(x, y - 0.15, 0)
    if row:
        p.last = list(p.bm.verts)
        p.turn(180, "Y").turn(0)
    return p


K_ = "#c49c56"
NEON_POWER = 16.0
PROPS = [
    ("fo_red", lambda: pocket(-1, 1, "red"), 1.5), ("fo_blue", lambda: pocket(1, 1, "blue"), 1.5),
    ("fo_gold", lambda: pocket(-1, -1, "gold"), 1.5), ("fo_mint", lambda: pocket(1, -1, "mint"), 1.5),
    ("fo_chin0", lambda: chin(-1), 1.6), ("fo_chin1", lambda: chin(1), 1.6), ("fo_throat", throat, 0.7), ("fo_hat", hat, 1.3), ("fo_hoop", hoop, 1.0), ("fo_in", inside, 1.0),
    ("fo_f0", lambda: flap(0), 1.1), ("fo_f1", lambda: flap(1), 1.1), ("fo_f2", lambda: flap(2), 1.1), ("fo_f3", lambda: flap(3), 1.1),
    ("fo_glove", glove, 1.5), ("fo_glove2", lambda: glove(-1), 1.5), ("fo_link", link, 1.0), ("fo_link2", link2, 1.0), ("fo_bust", bust, 1.0),
    ("fo_table", table, 0.9), ("fo_easel", easel, 0.9), ("fo_ball", ball, 1.1), ("fo_glass", glass, 0.2), ("fo_candle", candle, 1.0), ("fo_flame", flame, 0.2),
    ("fo_card", card, 1.1), ("fo_back", back, 0.6), ("fo_front", front, 0.95), ("fo_sign", sign, 0.8), ("fo_bulb", bulb_, 0.2),
    ("fo_cur0", lambda: curtain(-1), 0.7), ("fo_cur1", lambda: curtain(1), 0.7), ("fo_tie", tie, 0.9),
    ("fo_t0", lambda: tooth(0), 0.6), ("fo_t1", lambda: tooth(1), 0.6), ("fo_news", paper_hat, 0.8), ("fo_stake", stake, 0.8), ("fo_cross", cross, 0.7),
]
AIRBORNE = tuple(q[0] for q in PROPS)
TWO_SIDED = ("fo_red", "fo_blue", "fo_gold", "fo_mint", "fo_f0", "fo_f1", "fo_f2", "fo_f3", "fo_glove", "fo_glove2", "fo_link", "fo_link2", "fo_hoop",
             "fo_t0", "fo_t1", "fo_news", "fo_stake", "fo_cross", "fo_cur0", "fo_cur1", "fo_hat", "fo_easel")
