"""What one carries on the night shift: two hands of turned beech in a postman's cuffs, the stapler Old Faithful, the double popper The Anniversary and
the big rubber stamp.

All of it is on the screen all the time, half a metre from the nose. So here one unit is 10 cm of the game (SCALE), round things are round, every edge
is soft and catches the light, and what is printed, chipped, burnt or scratched lies on the surface itself (Fine.cling).

Forward, the way a shot goes, is +y, right is +x, up is +z. The origin of a piece is its joint. RIG at the end says where everything belongs and how the
hands hold it: that is for the game.
"""
import numpy as np
from mathutils import geometry

from night import *

use_prints("night_arms")
SCALE = 0.1
for _k in kit.METRES:
    if _k != EDGE:
        kit.METRES[_k] *= 1.6

BEECH, HEART, WALNUT = "#dba463", "#a96f3a", "#70412a"
JEANS, JEANS_LIGHT, MUSTARD, THREAD = "#2d4a86", "#5f80bd", "#f0b638", "#f2c274"
TOMATO, CHROME, NICKEL, GUNMETAL = "#d8392a", "#e9edf4", "#b9c0cc", "#4a4d5a"
GOLDEN, TWINE, TEAL = "#d9a441", "#ecd8ae", "#1c7f88"
MIRROR = (0.02597, 0.79375)                                  # at this one spot foil is as smooth as a mirror
# The picture of wood has the joints of its planks in it, and the shader lays the same picture over it once more, 3.7 times finer. These are the stretches
# between all those joints: what is turned or carved from one piece must not have any.
STAVES = ((0.365, 0.446), (0.455, 0.536), (0.545, 0.626), (0.725, 0.806), (0.815, 0.896), (0.905, 0.986), (0.095, 0.175), (0.185, 0.265))
SNAP = {KNIT: 16, DENIM: 8, STRIPE: 4, TARTAN: 2}           # so many repeats a tile: patterns that run round have to meet themselves


# ======================================================================= the tools of a model maker
def ease(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def curve(pts, n=6, closed=False):
    """A soft line through points in space, n steps from one to the next."""
    P = [Vector(p) for p in pts]
    k = len(P)
    out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = (P[(i + j - 1) % k] if closed else P[min(max(i + j - 1, 0), k - 1)] for j in range(4))
        for s in range(n):
            t = s / n
            out.append(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t * t * t) * 0.5)
    return out if closed else out + [P[-1]]


def rounded(pts, r, n=3):
    """An outline with round corners. r: one number or one for every corner."""
    out = []
    k = len(pts)
    for i in range(k):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % k])
        q = r[i] if isinstance(r, (list, tuple)) else r
        u, v = (a - b), (c - b)
        q = min(q, u.length * 0.48, v.length * 0.48)
        if q < 1e-4:
            out.append(tuple(b))
            continue
        u, v = u.normalized() * q, v.normalized() * q
        for s in range(n + 1):
            t = s / n
            p = (b + u) * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + v) * t * t
            out.append((p.x, p.y))
    return out


def inward(pts, d):
    """offset() by -d for corners that are rounder than d allows: where the line would tie itself into a knot its points run together instead."""
    n = len(pts)
    q = offset(pts, -d)
    P = [Vector(a) for a in pts]
    for _ in range(4):
        bad = [(Vector(q[(i + 1) % n]) - Vector(q[i])).dot(P[(i + 1) % n] - P[i]) < -1e-12 for i in range(n)]
        if not any(bad) or all(bad):
            break
        i = next(i for i in range(n) if bad[i] and not bad[i - 1])
        k = 0
        while bad[(i + k) % n]:
            k += 1
        a, b = Vector(q[i]), Vector(q[(i + k) % n])           # the last sound point before the knot and the first one after it
        u, v = (P[i] - P[i - 1]), (P[(i + k + 1) % n] - P[(i + k) % n])
        w = u.x * v.y - u.y * v.x
        x = a + u * (((b.x - a.x) * v.y - (b.y - a.y) * v.x) / w) if abs(w) > 1e-9 else (a + b) / 2
        for j in range(k + 1):
            q[(i + j) % n] = (x.x, x.y)
    return q


def helix(r, y0, y1, turns, per=10, a0=0.0, sq=1.0):
    """A coil along y."""
    n = max(3, round(turns * per))
    return [Vector((math.cos(a0 + math.tau * turns * i / n) * r, y0 + (y1 - y0) * i / n, math.sin(a0 + math.tau * turns * i / n) * r * sq)) for i in range(n + 1)]


def clip_line(w, h, inner=0.62, n=5, up=0.72):
    """The line a paper clip is bent along, in (x, z): w wide, h high, standing on 0. up: how high its inner loop goes."""
    r, q = w / 2, w / 2 * inner
    out = [(-r, h * 0.30)]
    out += [(math.cos(math.radians(180 - 180 * i / n)) * r, h - r + math.sin(math.radians(180 - 180 * i / n)) * r) for i in range(n + 1)]
    m = r - q
    out += [(m + math.cos(math.radians(-180 * i / n)) * q, q + math.sin(math.radians(-180 * i / n)) * q) for i in range(n + 1)]
    out += [(m - q + (0 if i else 0) + q * 0.86 * (1 - math.cos(math.radians(180 * i / n))), h * up + math.sin(math.radians(180 * i / n)) * q * 0.86) for i in range(n + 1)]
    out.append((out[-1][0], h * (up - 0.2)))
    return out


POLISH = ((-1.0, -0.6, -0.25, -0.08, 0.05, 0.18, 0.34, 0.60, 1.0), (0.42, 0.60, 0.74, 0.60, 0.40, 0.34, 0.78, 1.04, 0.95))


def stave(w, mid, first=0):
    """The grain at w staves across the wood, for a face whose middle is at mid."""
    q = math.floor(mid)
    lo, hi = STAVES[(q + first) % len(STAVES)]
    return 1 - (lo + (hi - lo) * max(0.0, min(1.0, w - q))) / 3


def mirror_at(a, b):
    """Almost the same spot everywhere: without any slope at all the shader cannot tell left from right, and it sparkles."""
    return MIRROR[0] + 3e-4 * (a % 2), MIRROR[1] + 3e-4 * (b % 2)


def brushed(t):
    """Between two ribs of the picture of tin, t from 0 to 1."""
    return 1 - (0.242 + 0.055 * max(0.0, min(1.0, t))) / 3


class Skin:
    """A net of points laid over something: rows one behind the other, each running round it. It can say where it is, so seams lie on it."""

    def __init__(self, rows, closed):
        self.rows, self.closed, self.n = rows, closed, len(rows[0])

    def at(self, j, i):
        """Place and front at column j and row i, in between too."""
        k = len(self.rows)
        i = max(0.0, min(k - 1.001, i))
        a, t = int(i), i - int(i)
        if self.closed:
            j %= self.n
        else:
            j = max(0.0, min(self.n - 1.001, j))
        b, s = int(j), j - int(j)
        c = (b + 1) % self.n
        p, q, u, v = self.rows[a][b], self.rows[a][c], self.rows[a + 1][b], self.rows[a + 1][c]
        x = p.lerp(q, s).lerp(u.lerp(v, s), t)
        nn = (u.lerp(v, s) - p.lerp(q, s)).cross(q.lerp(v, t) - p.lerp(u, t))
        return x, (nn.normalized() if nn.length > 1e-9 else Vector((0, 0, 1)))


class Fine(Round):
    """A piece for the hand: whoever holds it looks at it for the whole night."""

    @staticmethod
    def _mesh():
        q = Round._mesh()
        q[0].loops.layers.float_vector.new("custom_normal")
        return q

    # --- which way a surface shines ---------------------------------------------------------------------------------------
    def _settle(self, crisp=50.0):
        """Give every corner that has none yet the way it faces: large faces count more than small ones. So flat sides stay flat right up to
        a rounded edge, and one single slanted strip is enough to make that edge look round."""
        la = self.bm.loops.layers.float_vector["custom_normal"]
        limit = math.radians(crisp)
        todo = [f for f in self.bm.faces if f.loops[0][la].length < 0.5]
        boss = {}

        def head(q):
            while boss[q] is not q:
                boss[q] = boss[boss[q]]
                q = boss[q]
            return q
        for f in todo:
            f.normal_update()
            for l in f.loops:
                boss[l] = l
        edges = {e for f in todo if f.smooth for e in f.edges}
        for e in edges:
            if len(e.link_faces) != 2 or not e.smooth:
                continue
            f, g = e.link_faces
            if not (f.smooth and g.smooth) or f.loops[0] not in boss or g.loops[0] not in boss or f.normal.angle(g.normal, 0.0) > limit:
                continue
            a, b = e.link_loops
            for q, r in (((a, b.link_loop_next), (a.link_loop_next, b)) if a.vert is not b.vert else ((a, b), (a.link_loop_next, b.link_loop_next))):
                boss[head(q)] = head(r)
        # a flat side cut into slivers is still one large face
        flat = {f: f for f in todo}

        def whole(f):
            while flat[f] is not f:
                flat[f] = flat[flat[f]]
                f = flat[f]
            return f
        for e in edges:
            if len(e.link_faces) == 2 and all(f in flat for f in e.link_faces) and e.link_faces[0].normal.dot(e.link_faces[1].normal) > 0.99995:
                flat[whole(e.link_faces[0])] = whole(e.link_faces[1])
        area = {}
        for f in todo:
            area[whole(f)] = area.get(whole(f), 0.0) + f.calc_area()
        total = {}
        for l in boss:
            h = head(l)
            w = l.calc_angle()
            total[h] = total.get(h, Vector()) + l.face.normal * (area[whole(l.face)] * (w if w > 0.02 else 0.02))       # (a corner without any width has no angle)
        for l in boss:
            v = total[head(l)]
            l[la] = v.normalized() if v.length > 1e-12 else l.face.normal if l.face.normal.length > 0.5 else (0, 0, 1)

    def _polish(self):
        """Metal shows the world: bright above, a dark line where the horizon is, something warm from below. The world of the shader is too calm for
        that, so it is painted on."""
        la = self.bm.loops.layers.float_vector["custom_normal"]
        for f in self.bm.faces:
            if round(f.loops[0][self.col][3] * 32) == FOIL:
                for l in f.loops:
                    n, c = l[la], l[self.col]
                    k = float(np.interp(n.z, *POLISH)) - 0.12 * n.x * (1 - abs(n.z))
                    l[self.col] = (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k), c[3])

    def build(self, name, weight=1.0, cull=False):
        self._settle()
        self._polish()
        if self.gm.faces:                                    # its light looks after itself
            self.gm.loops.layers.float_vector.remove(self.gm.loops.layers.float_vector["custom_normal"])
        return super().build(name, weight, cull)

    def _fronts(self, fn):
        la = self.bm.loops.layers.float_vector["custom_normal"]
        for v in self.last:
            for l in v.link_loops:
                n = l[la]
                if n.length > 0.5:
                    l[la] = fn(n).normalized()

    def turn(self, deg, axis="Z", about=(0, 0, 0)):
        super().turn(deg, axis, about)
        m = Matrix.Rotation(math.radians(deg), 3, axis)
        self._fronts(lambda n: m @ n)
        return self

    def size(self, sx=1, sy=None, sz=None, about=(0, 0, 0)):
        super().size(sx, sy, sz, about)
        a, b, c = sx, sx if sy is None else sy, sx if sz is None else sz
        self._fronts(lambda n: Vector((n.x / a, n.y / b, n.z / c)))
        return self

    def other_hand(self):
        """The mirror image of everything so far, its faces turned round again so they look outwards."""
        la = self.bm.loops.layers.float_vector["custom_normal"]
        for v in self.bm.verts:
            v.co.x = -v.co.x
        bmesh.ops.reverse_faces(self.bm, faces=list(self.bm.faces))
        for f in self.bm.faces:
            for l in f.loops:
                n = l[la]
                l[la] = (-n.x, n.y, n.z)
        return self

    def place(self, m):
        """Put the last thing somewhere: a matrix."""
        r = m.to_3x3()
        for v in self.last + self.glast:
            v.co = m @ v.co
        self._fronts(lambda n: r @ n)
        return self

    # --- surfaces ---------------------------------------------------------------------------------------------------------------
    def _put(self, vs, cols, mat, uvs, edge=0, smooth=True):
        f = self.bm.faces.new(vs)
        f.smooth = smooth
        f[self.edge] = 2 if mat in OWN_LIGHT else edge
        for l, c, q in zip(f.loops, cols, uvs):
            l[self.col] = (c[0], c[1], c[2], mat / 32.0)
            l[self.uv].uv = q
        return f

    def skin(self, rows, color, mat=PLASTIC, lay=None, closed=True, tile=1.0, staves=0, out=None, edge=0, skip=None, shift=None, stitches=0):
        """Draw a skin over a net of points. A row whose points all lie in one spot is a pole.
        color: one, or one for every row, or a function of (point, row, column). lay: how the pattern runs: 'round' along the rows, 'along' across them
        (the grain of a turned stick), 'one' the same spot of it everywhere: a mirror. staves: how much of the picture of wood lies across it.
        stitches: so many run round a knitted one. out: where the front is, if not away from the middle. skip(row, column): leave a hole."""
        before = self._begin()
        rows = [[Vector(q) for q in r] for r in rows]
        k, n = len(rows), len(rows[0])
        vs = []
        for r in rows:
            if max((q - r[0]).length for q in r) < 1e-5:
                vs.append([self.bm.verts.new(r[0])] * n)
            else:
                vs.append([self.bm.verts.new(q) for q in r])
        lay = lay or ("one" if mat == FOIL else "along" if mat in (WOOD, TIN) else "round")
        run, girth = [0.0], []
        for a, b in zip(rows, rows[1:]):
            run.append(run[-1] + sum((q - p).length for p, q in zip(a, b)) / n)
        for r in rows:
            girth.append(sum((r[(j + 1) % n] - r[j]).length for j in range(n if closed else n - 1)))
        s = tile / METRES.get(mat, 1.0)
        around = sum(girth) / k * s
        if closed and mat in SNAP:
            around = stitches / 48.0 if stitches else max(1, round(around * SNAP[mat])) / SNAP[mat]
        m = n if closed else n - 1
        ox, oy = shift if shift else (self.rng.random(), self.rng.randint(0, 7))
        across = staves or max(1, int(sum(girth) / k * (0.5 if closed else 1.0) * s * 3 / 0.09 + 0.2))

        def uv(i, j, mid):
            if lay == "one":
                return mirror_at(i, j)
            t = j / m
            if lay == "along" and mat == WOOD:
                w, wm = ((1 - abs(2 * q - 1) if closed else q) * across for q in (t, mid))
                return run[i] * s + ox, stave(w, wm, oy)
            if lay == "along" and mat == TIN:
                return run[i] * s + ox, brushed(1 - abs(2 * t - 1) if closed else t)
            if lay == "along":
                return run[i] * s + ox, t * around
            return t * around + (0.5 / 48 if stitches else 0.0), run[i] * s
        tone = color if callable(color) else (lambda p, i, j: color[i]) if isinstance(color, (list, tuple)) else (lambda p, i, j: color)
        memo = {}

        def dye(i, j):
            c = tone(rows[i][j % n], i, j % n)
            if isinstance(c, str):
                if c not in memo:
                    memo[c] = lin(c)
                c = memo[c]
            return c
        faces = []
        for i in range(k - 1):
            for j in range(m):
                if skip and skip(i, j):
                    continue
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if vs[i][0] is vs[i][-1] and n > 1 and vs[i][0] is vs[i][1 % n]:
                    q = [(i, j + 0.5), (i + 1, j), (i + 1, j + 1)]
                elif vs[i + 1][0] is vs[i + 1][1 % n]:
                    q = [(i, j), (i + 1, j + 0.5), (i, j + 1)]
                corner = [vs[a][int(b) % n] for a, b in q]
                if len(set(corner)) < 3:
                    continue
                faces.append(self._put(corner, [dye(a, int(b)) for a, b in q], mat, [uv(a, b, (j + 0.5) / m) for a, b in q], edge))
        self._end(before)
        total = 0.0
        for f in faces:
            f.normal_update()
            if callable(out):
                total += f.normal.dot(out(f.calc_center_median())) * f.calc_area()
            elif out is not None:
                total += f.normal.dot(Vector(out)) * f.calc_area()
        if out is None:
            mids = [sum(r, Vector()) / n for r in rows]
            for f in faces:
                c = f.calc_center_median()
                near = min(mids, key=lambda q: (q - c).length_squared)
                total += f.normal.dot(c - near) * f.calc_area()
        if total < 0:
            bmesh.ops.reverse_faces(self.bm, faces=faces)
        self.net = Skin(rows, closed)
        return self

    def lathe(self, prof, n=16, color=BEECH, mat=WOOD, squash=1.0, bend=None, a0=0.0, **kw):
        """Something turned, lying along y. prof: (y, radius, colour, material) from back to front, the last two only where they change.
        bend(point) moves single points about afterwards."""
        before = self._begin()
        run, part = [], []
        c, m = color, mat
        for q in prof:
            c = q[2] if len(q) > 2 and q[2] else c
            if len(q) > 3 and q[3] is not None and q[3] != m:
                if len(part) > 1:
                    run.append((m, part))
                m, part = q[3], ([(part[-1][0], part[-1][1], c)] if part else [])
            part.append((q[0], q[1], c))
        run.append((m, part))
        for m, part in run:
            if len(part) < 2:
                continue
            rows = [[Vector((math.cos(a0 + math.tau * j / n) * r, y, math.sin(a0 + math.tau * j / n) * r * squash)) for j in range(n)] for y, r, _ in part]
            if bend:
                rows = [[Vector(bend(v)) for v in r] for r in rows]
            shut = part[0][1] < 1e-5 and part[-1][1] < 1e-5
            out = kw.pop("out", None) if "out" in kw else None
            if out is None:                                      # going forward the outside is outside, going back it is the inside of a cup
                out = self._lathe_out(part)
            self.skin(rows, [q[2] for q in part], m, out=out if not shut else None, **kw)
        return self.group(before)

    @staticmethod
    def _lathe_out(part):
        def way(c):
            best = None
            for (y0, r0, _), (y1, r1, _) in zip(part, part[1:]):
                r = math.hypot(c.x, c.z)
                d = abs((y0 + y1) / 2 - c.y) + abs((r0 + r1) / 2 - r)
                if best is None or d < best[0]:
                    best = (d, y1 - y0, r1 - r0)
            k = math.hypot(c.x, c.z) or 1.0
            return Vector((c.x / k * best[1], -best[2], c.z / k * best[1]))
        return way

    def rod(self, pts, r, color=CHROME, mat=FOIL, k=6, closed=False, ends=True, lay=None, edge=0, tile=1.0):
        """Bent wire, string, rubber: r may differ from point to point. Its ends are round."""
        P = [Vector(p) for p in pts]
        n = len(P)
        tang = []
        for i in range(n):
            a = P[(i - 1) % n] if (closed or i > 0) else P[i]
            b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
            tang.append((b - a).normalized())
        ref = Vector((0, 0, 1)) if abs(tang[0].z) < 0.8 else Vector((1, 0, 0))
        side = [(ref - tang[0] * ref.dot(tang[0])).normalized()]
        for a, b in zip(tang, tang[1:]):
            q = a.rotation_difference(b) @ side[-1]
            side.append((q - b * q.dot(b)).normalized())
        twist = 0.0
        if closed:
            q = tang[-1].rotation_difference(tang[0]) @ side[-1]
            twist = math.atan2(q.cross(side[0]).dot(tang[0]), q.dot(side[0]))
        rows = []
        rad = r if isinstance(r, (list, tuple)) else [r] * n
        for i, (p, t, s) in enumerate(zip(P, tang, side)):
            u = t.cross(s)
            a0 = twist * i / n
            rows.append([p + (s * math.cos(a0 + math.tau * j / k) + u * math.sin(a0 + math.tau * j / k)) * rad[i] for j in range(k)])
        if closed:
            rows.append(rows[0])
        elif ends:
            for at, way in ((0, -1), (-1, 1)):
                c, q = P[at], tang[at] * way * rad[at]
                ring = [c + (v - c) * 0.62 + q * 0.6 for v in rows[at]]
                pole = [c + q * 0.85] * k
                rows = [pole, ring] + rows if way < 0 else rows + [ring, pole]
        before = self._begin()
        self.skin(rows, color, mat, lay=lay, edge=edge, tile=tile)
        if closed:
            bmesh.ops.remove_doubles(self.bm, verts=self.last, dist=1e-6)
        return self._end(before)

    def block(self, outline, thick, color, mat=PLASTIC, plane="yz", at=0.0, bevel=0.06, steps=1, holes=(), side=None, worn=None, back=None, lay=None, tile=1.0, grain=0, backs=True):
        """A board, a plate, a block: an outline with a thickness, whole on every side, its edges rounded. plane: the two axes the outline lives in, the third
        is the thickness, its middle at `at`. worn: another colour along the edges. side: colour of the narrow sides, back: of the far face."""
        ax = {"yz": (1, 2, 0), "xz": (0, 2, 1), "xy": (0, 1, 2)}[plane]
        before = self._begin()
        s = tile / METRES.get(mat, 1.0)
        lay = lay or ("one" if mat == FOIL else "flat")
        ox, oy = self.rng.random(), self.rng.randint(0, 7)
        b0, b1 = min(p[1 - grain] for p in outline), max(p[1 - grain] for p in outline)

        def put(a, b, c):
            v = [0, 0, 0]
            v[ax[0]], v[ax[1]], v[ax[2]] = a, b, c
            return Vector(v)

        def flat(p):
            u, v = p[grain], p[1 - grain]
            if lay == "one":
                return MIRROR[0] + 3e-4 * (u - b0) / max(b1 - b0, 1.0), MIRROR[1] + 3e-4 * (v - b0) / max(b1 - b0, 1.0)
            if mat == WOOD:                                      # as fine as it is, but never over the joint of two planks
                k = min(3 * s, 0.29 / max(b1 - b0, 1e-6))
                return u * s + ox, 1 - (oy % 3 / 3 + 0.02 + (v - b0) * k) / 3
            if mat == TIN:
                return u * s + ox, brushed((v - b0) / max(b1 - b0, 1e-6))
            return u * s + ox, v * s
        loops = [list(outline)] + [list(h) for h in holes]
        h = thick / 2
        bevel = min(bevel, h * 0.98)
        cols = [lin(color), lin(side or color), lin(worn or side or color), lin(back or color)]
        caps = {-1: [], 1: []}
        flip = put(1, 0, 0).cross(put(0, 1, 0)).dot(put(0, 0, 1))       # does the outline run left round when one looks at its front?
        for q, pts in enumerate(loops):
            area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
            if (area > 0) != (q == 0):
                pts = pts[::-1]
            n = len(pts)
            prof = []
            for i in range(steps + 1):
                a = math.pi / 2 * i / steps
                prof.append((bevel * (1 - math.sin(a)), bevel * (1 - math.cos(a))))
            rings = []
            step_in = [pts if d < 1e-6 else inward(pts, d) if q == 0 else offset(pts, d) for d, _ in prof]      # a hole gets wider towards its rim
            for o, (_, dep) in zip(step_in, prof):                    # from the back face forward ...
                rings.append((o, -h + dep))
            for o, (_, dep) in zip(step_in[::-1], prof[::-1]):        # ... to the front one
                rings.append((o, h - dep))
            net = [[self.bm.verts.new(put(p[0], p[1], at + c)) for p in ring] for ring, c in rings]
            caps[-1].append((net[0], rings[0][0]))
            caps[1].append((net[-1], rings[-1][0]))
            run = [0.0]
            for i in range(n):
                run.append(run[-1] + (Vector(pts[(i + 1) % n]) - Vector(pts[i])).length)
            for r in range(len(net) - 1):
                c = cols[1] if r == steps else cols[2]
                if not backs and r < steps:
                    continue
                for i in range(n):
                    j = (i + 1) % n
                    f4 = (net[r][i], net[r][j], net[r + 1][j], net[r + 1][i])
                    if (f4[0].co - f4[1].co).length < 1e-6 and (f4[2].co - f4[3].co).length < 1e-6:
                        continue
                    z0, z1 = rings[r][1], rings[r + 1][1]
                    if lay == "one":
                        uvs = [mirror_at(0, 0), mirror_at(1, 0), mirror_at(1, 1), mirror_at(0, 1)]
                    elif mat in (WOOD, TIN):
                        g = (lambda z: stave((z + h) / thick, 0.5, oy + 3)) if mat == WOOD else (lambda z: brushed((z + h) / thick))
                        uvs = [(run[i] * s + ox, g(z0)), (run[i + 1] * s + ox, g(z0)), (run[i + 1] * s + ox, g(z1)), (run[i] * s + ox, g(z1))]
                    else:
                        uvs = [(run[i] * s, z0 * s), (run[i + 1] * s, z0 * s), (run[i + 1] * s, z1 * s), (run[i] * s, z1 * s)]
                    if flip < 0:
                        f4, uvs = f4[::-1], uvs[::-1]
                    self._put(f4, [c] * 4, mat, uvs)
        for way in (-1, 1):
            if way < 0 and not backs:
                continue
            vs = [v for ring, _ in caps[way] for v in ring]
            flatp = [p for _, ring in caps[way] for p in ring]
            for t in geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in ring] for _, ring in caps[way]]):
                a, b, c = (Vector(flatp[i]) for i in t)
                ar = (b - a).cross(c - a)
                if abs(ar) < 1e-9:
                    continue
                if (ar > 0) != (way * flip > 0):
                    t = t[::-1]
                self._put([vs[i] for i in t], [cols[0] if way > 0 else cols[3]] * 3, mat, [flat(flatp[i]) for i in t])
        return self._end(before)

    def carve(self, solid, lo, hi, step, tris, color, mat=WOOD, lay=None, polish=3):
        """Carve something out of a block. solid(points) says how far each point is from the surface, less than 0 inside. The skin found on a grid is thinned
        out to so many triangles, put back onto the true surface, and shines like the true surface.
        color, lay: functions of all points and their fronts at once: linear colours, places in the pattern (in wood: along the grain, staves across)."""
        ax = [np.arange(lo[i], hi[i] + step, step) for i in range(3)]
        G = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
        D = solid(G.reshape(-1, 3)).reshape(G.shape[:3])
        In = D < 0
        nx, ny, nz = D.shape
        acc, cnt = np.zeros((nx - 1, ny - 1, nz - 1, 3)), np.zeros((nx - 1, ny - 1, nz - 1))
        cuts = []
        for a in range(3):
            sl0 = [slice(None)] * 3
            sl1 = [slice(None)] * 3
            sl0[a], sl1[a] = slice(0, -1), slice(1, None)
            d0, d1 = D[tuple(sl0)], D[tuple(sl1)]
            hit = np.argwhere((d0 < 0) != (d1 < 0))
            i0 = tuple(hit.T)
            t = d0[i0] / (d0[i0] - d1[i0])
            p = G[tuple(sl0)][i0].copy()
            p[:, a] += t * step
            cuts.append((a, hit, (d0 < 0)[i0]))
            b, c = (a + 1) % 3, (a + 2) % 3
            for u in (0, 1):
                for v in (0, 1):
                    q = hit.copy()
                    q[:, b] -= u
                    q[:, c] -= v
                    ok = ((q >= 0) & (q < np.array(acc.shape[:3]))).all(1)
                    np.add.at(acc, tuple(q[ok].T), p[ok])
                    np.add.at(cnt, tuple(q[ok].T), 1)
        num = -np.ones(cnt.shape, int)
        num[cnt > 0] = np.arange((cnt > 0).sum())
        V = acc[cnt > 0] / cnt[cnt > 0][:, None]
        quads = []
        for a, hit, inside in cuts:
            b, c = (a + 1) % 3, (a + 2) % 3
            q = np.repeat(hit[:, None, :], 4, 1)
            for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                q[:, i, b] -= u
                q[:, i, c] -= v
            ok = ((q >= 0) & (q < np.array(cnt.shape))).all((1, 2))
            f = num[q[ok][..., 0], q[ok][..., 1], q[ok][..., 2]]
            s = inside[ok]
            f[~s] = f[~s][:, ::-1]
            quads.append(f)
        quads = np.concatenate(quads)

        def front(P):
            e = step * 0.25
            g = np.stack([solid(P + np.eye(3)[i] * e) - solid(P - np.eye(3)[i] * e) for i in range(3)], 1)
            return g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]

        def back_on(P):
            for _ in range(polish):
                P = P - front(P) * solid(P)[:, None] * 0.9
            return P
        me = bpy.data.meshes.new("rough")
        me.from_pydata(back_on(V).tolist(), [], quads.tolist())
        ob = bpy.data.objects.new("rough", me)
        bpy.context.scene.collection.objects.link(ob)
        dm = ob.modifiers.new("thin", "DECIMATE")
        dm.ratio = min(1.0, tris / (len(quads) * 2))
        thin = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        P = np.zeros(len(thin.vertices) * 3)
        thin.vertices.foreach_get("co", P)
        P = back_on(P.reshape(-1, 3))
        N = front(P)
        F = [tuple(p.vertices) for p in thin.polygons]
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        before = self._begin()
        la = self.bm.loops.layers.float_vector["custom_normal"]
        vs = [self.bm.verts.new(p) for p in P]
        tone = color(P, N) if callable(color) else [lin(color)] * len(P)
        s = 1.0 / METRES.get(mat, 1.0)
        spots = lay(P, N) if lay else [(p[1] * s, p[0] * s) for p in P]
        for t in F:
            a, b, c = (Vector(P[i]) for i in t[:3])
            w = (b - a).cross(c - a)
            if w.dot(Vector(N[t[0]] + N[t[1]] + N[t[2]])) < 0:
                t = t[::-1]
            at = [spots[i] for i in t]
            if mat == WOOD and lay:
                mid = sum(q[1] for q in at) / len(at)
                at = [(q[0], stave(q[1], mid)) for q in at]
            try:
                f = self._put([vs[i] for i in t], [tone[i] for i in t], mat, at)
            except ValueError:                                    # the same three corners twice
                continue
            fn = w.normalized() if w.length > 1e-12 else Vector(N[t[0]])
            for l, i in zip(f.loops, t):
                n = Vector(N[i])
                l[la] = n if abs(n.dot(fn)) > 0.2 else fn
        return self._end(before)

    # --- what lies on them -------------------------------------------------------------------------------------------------------------
    def cling(self, name, at, right, up, w=None, h=None, lift=0.012, onto=None, cos=0.2, deep=0.9):
        """Something from the sheet of prints, thrown onto whatever stands there as if by a projector: it follows every round and dent.
        right and up: how it lies, its front looks the way of right x up. w or h: how big, the other follows. onto: only these points (a list of vertices)."""
        if name not in kit.DECALS:
            return self
        u0, v0, u1, v1, asp = kit.DECALS[name]
        if w is None and h is None:
            h = 1.0
        w, h = w or h * asp, h or w / asp
        at, right = Vector(at), Vector(right).normalized()
        up = Vector(up)
        up = (up - right * up.dot(right)).normalized()
        out = right.cross(up)
        self.bm.normal_update()
        self._settle()
        la = self.bm.loops.layers.float_vector["custom_normal"]
        before = self._begin()
        mine = set(onto) if onto is not None else None
        made = {}
        for f in list(self.bm.faces):
            if mine is not None and f.verts[0] not in mine:
                continue
            l0 = f.loops[0]
            if round(l0[self.col][3] * 32) == PRINT or f.normal.dot(out) < cos:
                continue
            poly = []
            for l in f.loops:
                d = l.vert.co - at
                poly.append((d.dot(right) / w + 0.5, d.dot(up) / h + 0.5, d.dot(out), l.vert.co, l[la]))
            if min(abs(q[2]) for q in poly) > deep or max(q[0] for q in poly) < 0 or min(q[0] for q in poly) > 1 or max(q[1] for q in poly) < 0 or min(q[1] for q in poly) > 1:
                continue
            for a, lo in ((0, True), (0, False), (1, True), (1, False)):
                cut = []
                for i in range(len(poly)):
                    p, q = poly[i], poly[(i + 1) % len(poly)]
                    ip, iq = (p[a] >= 0) if lo else (p[a] <= 1), (q[a] >= 0) if lo else (q[a] <= 1)
                    if ip:
                        cut.append(p)
                    if ip != iq:
                        t = ((0.0 if lo else 1.0) - p[a]) / (q[a] - p[a])
                        cut.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t, p[3].lerp(q[3], t), p[4].lerp(q[4], t)))
                poly = cut
                if len(poly) < 3:
                    break
            if len(poly) < 3:
                continue
            vs, keep = [], []
            for q in poly:
                n = Vector(q[4])
                n = n.normalized() if n.length > 1e-6 else f.normal.copy()
                c = q[3] + n * lift
                key = (round(c.x, 4), round(c.y, 4), round(c.z, 4), round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in made:
                    made[key] = self.bm.verts.new(c)
                if made[key] in vs:
                    continue
                vs.append(made[key])
                keep.append((q, n))
            if len(vs) < 3:
                continue
            try:
                g = self.bm.faces.new(vs)
            except ValueError:
                continue
            g.smooth = True
            for l, (q, n) in zip(g.loops, keep):
                l[self.col] = (0.5, 0.5, 0.5, PRINT / 32.0)
                l[self.uv].uv = (u0 + (u1 - u0) * max(0.0, min(1.0, q[0])), v0 + (v1 - v0) * max(0.0, min(1.0, q[1])))
                l[la] = n
        return self._end(before)

    def sash(self, name, rows, times=1, closed=True, lift=0.012, turned=False):
        """A print that runs round something, so many times: a band of rows whose number of points can be divided by that."""
        if name not in kit.DECALS:
            return self
        u0, v0, u1, v1, _ = kit.DECALS[name]
        before = self._begin()
        n, k = len(rows[0]), len(rows)
        m = n if closed else n - 1
        each = m // times
        run = [0.0]
        for a, b in zip(rows, rows[1:]):
            run.append(run[-1] + (Vector(b[0]) - Vector(a[0])).length)
        net = Skin([[Vector(q) for q in r] for r in rows], closed)
        mid = sum((q for r in net.rows for q in r), Vector()) / (n * k)
        for i in range(k - 1):
            for j in range(m):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                pts = [net.rows[a][b % n] for a, b in q]
                nor = (pts[1] - pts[0]).cross(pts[3] - pts[0]).normalized()
                own = sum(net.rows[i], Vector()) / n if closed else mid
                if nor.dot(sum(pts, Vector()) / 4 - own) < 0:
                    q, pts, nor = q[::-1], pts[::-1], -nor
                uvs = []
                for a, b in q:
                    s, t = (b - (j // each) * each) / each, run[a] / run[-1]
                    if turned:
                        s, t = t, s
                    uvs.append((u0 + (u1 - u0) * s, v0 + (v1 - v0) * t))
                self._put([self.bm.verts.new(p + nor * lift) for p in pts], [(0.5, 0.5, 0.5)] * 4, PRINT, uvs)
        self._end(before)
        bmesh.ops.remove_doubles(self.bm, verts=self.last, dist=0.004)
        return self._end(before)

    def seam(self, pts, fronts, color=THREAD, dash=0.13, gap=0.085, w=0.042, high=0.022, closed=True):
        """A running stitch, every stitch a little roof of thread. pts: the line, fronts: which way the cloth faces there."""
        before = self._begin()
        P, N = [Vector(p) for p in pts], [Vector(q) for q in fronts]
        n = len(P)
        total = sum((P[(i + 1) % n] - P[i]).length for i in range(n if closed else n - 1))
        count = max(1, round(total / (dash + gap)))
        step = total / count
        c = lin(color)
        la = self.bm.loops.layers.float_vector["custom_normal"]

        def spot(s):
            for i in range(n if closed else n - 1):
                l = (P[(i + 1) % n] - P[i]).length
                if s <= l or (not closed and i == n - 2):
                    t = s / max(l, 1e-9)
                    return P[i].lerp(P[(i + 1) % n], t), N[i].lerp(N[(i + 1) % n], t).normalized()
                s -= l
            return P[0], N[0]
        for q in range(count):
            s = q * step + gap * 0.5
            (a, _), (b, _), (_, nm) = spot(s), spot(s + step * dash / (dash + gap)), spot(s + step * dash / (dash + gap) / 2)
            x = (b - a).cross(nm).normalized()
            q, o = (b - a) * 0.05, nm * 0.004
            v = [self.bm.verts.new(k) for k in (a - x * w / 2 - o, b - x * w / 2 - o, b - q + nm * high, a + q + nm * high, b + x * w / 2 - o, a + x * w / 2 - o)]
            way = [(nm * 0.55 - x).normalized()] * 2 + [nm] * 2 + [(nm * 0.55 + x).normalized()] * 2
            tone = tuple(k * self.rng.uniform(0.86, 1.08) for k in c)
            for t in ((0, 1, 2, 3), (3, 2, 4, 5)):
                f = self._put([v[i] for i in t], [tone] * 4, PAPER, [(v[i].co.x * 0.3, v[i].co.y * 0.3) for i in t], edge=1)
                f.normal_update()
                if f.normal.dot(way[t[0]] + way[t[2]]) < 0:
                    bmesh.ops.reverse_faces(self.bm, faces=[f])
                for l in f.loops:
                    l[la] = way[v.index(l.vert)]
        return self._end(before)

    def screw(self, at, out, r=0.15, color=CHROME, mat=FOIL, slot=20.0, n=10, high=0.45, dark=INK):
        """A domed screw with a slot, sunk into whatever it holds."""
        before = self._begin()
        o = Vector(out).normalized()
        self.lathe([(-0.02, r * 1.02), (r * high * 0.55, r * 0.84), (r * high, r * 0.42), (r * high * 1.06, 0.0)], n, color, mat)
        if slot is not None:
            m = self._begin()
            for w_, h_, c in ((0.24, r * high * 1.02 + 0.012, dark),):
                a = [Vector((x * r * 0.80, 0, z * r * w_ / 2)) for x, z in ((-1, -1), (-0.45, -1), (0.45, -1), (1, -1), (1, 1), (0.45, 1), (-0.45, 1), (-1, 1))]
                hh = [r * high * (0.56 if abs(p.x) > r * 0.6 else 1.0) + 0.012 for p in a]
                vs = [self.bm.verts.new((p.x, y, p.z)) for p, y in zip(a, hh)]
                for t in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):
                    f = self._put([vs[i] for i in t], [lin(c)] * 4, PLASTIC, [(0, 0)] * 4, edge=1, smooth=False)
                    f.normal_update()
                    if f.normal.y < 0:
                        bmesh.ops.reverse_faces(self.bm, faces=[f])
            self._end(m)
            self.turn(slot, "Y")
        self._end(before)
        return self.place(Matrix.Translation(Vector(at)) @ Vector((0, 1, 0)).rotation_difference(o).to_matrix().to_4x4())


def blend(a, b, t):
    """Many linear colours between two, one for every number in t."""
    a, b, t = np.array(lin(a) if isinstance(a, str) else a), np.array(lin(b) if isinstance(b, str) else b), np.clip(np.asarray(t), 0, 1)[..., None]
    return a * (1 - t) + b * t


# --- solids to carve: how far a point is from the surface ----------------------------------------------------------------------------------
def melt(a, b, k):
    """Two solids that flow into each other."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def cut(a, b, k):
    """The first without the second, the edge k soft."""
    return -melt(-a, b, k)


def bone(P, a, b, ra, rb, flat=1.0):
    a, b = np.array(a, float), np.array(b, float)
    s = np.array((1.0, 1.0, flat))
    P, a, b = P * s, a * s, b * s
    t = np.clip(((P - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)
    return (np.linalg.norm(P - a - t[:, None] * (b - a), axis=1) - (ra + (rb - ra) * t)) / max(1.0, flat)


def egg_(P, c, r):
    q = P - np.array(c)
    r = np.array(r)
    k0, k1 = np.linalg.norm(q / r, axis=1), np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def brick(P, c, h, r):
    q = np.abs(P - np.array(c)) - np.array(h) + r
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


# ======================================================================= the hands
FINGER = {"index": 1.0, "middle": 1.08, "ring": 1.0, "little": 0.82}
KNUCKLE = {"index": (-0.645, 1.50, 0.02), "middle": (-0.215, 1.60, 0.06), "ring": (0.215, 1.54, 0.04), "little": (0.60, 1.38, -0.03)}
LONG = {"f1": 0.82, "f2": 0.56, "f3": 0.46, "t1": 0.80, "t2": 0.62}
THUMB = (-0.74, 0.62, -0.20)
CUFF_ENDS = 58                                               # where the cuff is buttoned, in degrees: 0 at the little finger, 90 on the back of the hand


def _thumb_turn():
    """The thumb at rest points forwards and outwards, and bends in towards the fingers. As angles about x, y, z, in that order."""
    y = Vector((-0.62, 0.74, -0.26)).normalized()
    c = Vector((0.80, 0.15, -0.58))
    z = -(c - y * c.dot(y)).normalized()
    return [round(math.degrees(a), 2) for a in Matrix((y.cross(z), y, z)).transposed().to_euler("XYZ")]


def pin(p, r, x, color=GOLDEN):
    """The two ends of a brass pin through a joint at the origin."""
    m = p.mark()
    for s in (-1, 1):
        p.lathe([(x - 0.02, r), (x + r * 0.26, r * 0.80), (x + r * 0.42, 0.0)], 8, color, FOIL).turn(-90 * s, "Z")
    return p.group(m)


def ball_joint(p, r, color=WALNUT, n=14, upto=132, x=None):
    prof = [(-r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (0, 28, 56, 84, 110, upto)]
    p.lathe(prof, n, color, WOOD)
    pin(p, r * 0.36, x or r * 0.93)
    return p


def limb(p, long, ball, r, cup=None, n=14, seed=0.0, tip=False):
    """One limb of a finger: the walnut ball it turns on, and a turned stick of beech that ends in the cup for the next ball (cup: how big that is),
    or in a finger tip, lighter where the varnish has gone."""
    ball_joint(p, ball)
    a, b, dark, light = mix(BEECH, HEART, 0.15), BEECH, mix(HEART, WALNUT, 0.75), mix(BEECH, "#f7dcab", 0.75)
    prof = [(ball * 0.60, ball * 0.78, dark), (ball * 0.65, r * 0.91, dark), (ball * 0.84, r * 1.01, a), (ball * 1.26, r * 1.03, b)]
    prof += [(ball * 1.36, r * 0.975, dark), (ball * 1.50, r * 0.975, dark), (ball * 1.60, r * 1.01, b)]
    if tip:
        prof += [(long * 0.66, r * 0.98, mix(b, light, 0.5)), (long * 0.80, r * 0.90, light), (long * 0.90, r * 0.74, light), (long * 0.97, r * 0.44, light), (long, 0.0, light)]
    else:
        prof += [(long * 0.54, r * 0.93, b), (long - cup * 1.05, r * 1.03, mix(b, light, 0.5)), (long - cup * 0.74, r * 0.99, mix(b, light, 0.3)),
                 (long - cup * 0.64, r * 0.88, a), (long - cup * 0.86, r * 0.74, dark)]

    def shape(v):
        low = max(0.0, -v.z) / r
        y, z = v.y, v.z
        y += low ** 1.5 * ball * 0.45 * (1 - ease(ball * 0.6, ball * 2.0, v.y))        # room to bend: both ends are cut back on the inside
        if tip:
            z *= 1 - 0.16 * ease(0.35, 0.8, v.y / long) * (1 if v.z < 0 else 0.35)
        else:
            y -= low ** 1.5 * cup * 0.55 * ease(long - cup * 2.2, long - cup * 0.75, v.y)
        return v.x, y, z
    p.lathe(prof, n, BEECH, WOOD, bend=shape, shift=(seed, int(seed * 10) % 8), staves=2)
    return p


def palm_solid(P):
    """The palm of the right hand, back up."""
    K, S = np.array([KNUCKLE[q] for q in KNUCKLE]), list(FINGER.values())
    d = None
    for (x, y, z), s in zip(K, S):
        k = bone(P, (x * 0.60, 0.50, 0.03), (x * 0.99, y - 0.08, z + 0.02), 0.250, 0.272 * (0.50 + 0.50 * s))
        d = k if d is None else melt(d, k, 0.12)
    d = melt(d, brick(P, (0.0, 0.90, -0.07), (0.62, 0.56, 0.20), 0.16), 0.12)
    d = melt(d, egg_(P, (0.02, 0.46, -0.04), (0.56, 0.34, 0.31)), 0.16)
    d = melt(d, bone(P, (0.40, 0.48, -0.15), (0.55, 1.00, -0.13), 0.24, 0.22), 0.16)
    t = np.array(Vector((-0.62, 0.74, -0.26)).normalized())
    root = np.array(THUMB)
    d = melt(d, bone(P, (-0.28, 0.40, -0.14), root + t * 0.05, 0.27, 0.315), 0.22)
    d = melt(d, bone(P, (0.0, 0.10, 0.0), (0.0, 0.40, 0.0), 0.33, 0.36), 0.10)
    d = cut(d, egg_(P, (0.08, 1.04, -0.60), (0.40, 0.46, 0.30)), 0.18)
    # in front a groove for the four balls, open at both ends, and cut back below so that the fingers can bend
    front, kz = np.interp(P[:, 0], K[:, 0], K[:, 1]), np.interp(P[:, 0], K[:, 0], K[:, 2])
    d = cut(d, front + 0.03 - 0.24 * np.clip((kz + 0.12 - P[:, 2]) / 0.34, 0, 1) - P[:, 1], 0.05)
    line = [K[0] - (0.5, 0.12, 0.0)] + list(K) + [K[3] + (0.5, -0.18, -0.03)]
    for a, b in zip(line, line[1:]):
        d = cut(d, bone(P, a, b, 0.192, 0.192), 0.03)
    d = cut(d, np.maximum((root + t * 0.06 - P) @ t, np.linalg.norm(P - root, axis=1) - 0.42), 0.05)       # the thumb: a round seat, cut off straight
    d = cut(d, np.linalg.norm(P - root, axis=1) - 0.212, 0.03)
    return cut(d, (0.36 + (P[:, 1] - 0.16) * 1.3 - np.hypot(P[:, 0], P[:, 2])) * 0.61, 0.10)          # and slim at the wrist


def grain_of_hand(P, N):
    """A palm glued together from four staves of wood, one behind every finger. The grain runs from the wrist to the knuckles."""
    w = np.interp(P[:, 1], [0.0, 0.4, 1.0, 1.6], [0.45, 0.66, 0.86, 0.90])
    a = np.degrees(np.abs(np.arctan2((P[:, 2] + 0.03) / 0.34, P[:, 0] / w)))
    return np.stack([P[:, 1] / METRES[WOOD] + 0.31, np.interp(a, [0, 60, 90, 121, 180], [0.05, 2, 4, 6, 7.95])], 1)


def bent(solid, P, N, e=0.09):
    """How round the surface is: more than 0 on ridges, less in hollows."""
    t = np.cross(N, np.where(np.abs(N[:, 2:]) < 0.8, [[0, 0, 1]], [[1, 0, 0]]))
    t /= np.linalg.norm(t, axis=1)[:, None]
    b = np.cross(N, t)
    return sum(solid(P + q * e) for q in (t, -t, b, -b)) / (4 * e)


def palm(p):
    ball_joint(p, 0.345, n=20, upto=138, x=0.33)

    def paint(P, N):
        k = bent(palm_solid, P, N)
        c = blend(BEECH, HEART, np.clip(-k * 5.0, 0, 0.9))
        c = c * (1 - np.clip(k * 2.6 - 0.35, 0, 0.75))[:, None] + np.array(lin("#f2d19c")) * np.clip(k * 2.6 - 0.35, 0, 0.75)[:, None]
        c *= (0.80 + 0.20 * np.clip((P[:, 1] - 0.05) / 0.35, 0, 1))[:, None]
        return c
    p.carve(palm_solid, (-1.25, 0.08, -0.75), (1.05, 1.85, 0.55), 0.04, 1400, paint, WOOD, grain_of_hand)
    dark = mix(HEART, WALNUT, 0.7)
    p.lathe([(0.20, 0.27, dark), (0.105, 0.335, dark), (0.10, 0.37, BEECH), (0.13, 0.405), (0.20, 0.42), (0.225, 0.405, dark), (0.255, 0.405, dark), (0.28, 0.42, BEECH), (0.40, 0.36)], 18, BEECH, WOOD, squash=0.97)
    return p


def cuff(p):
    away = lambda c: Vector((c.x, 0, c.z))
    # the end of the arm, a wooden cup for the wrist
    dark = mix(HEART, WALNUT, 0.7)
    p.lathe([(-0.85, 0.36, BEECH), (-0.50, 0.375), (-0.47, 0.365, dark), (-0.42, 0.365), (-0.39, 0.385, BEECH), (-0.28, 0.40), (-0.19, 0.385), (-0.165, 0.33, dark), (-0.24, 0.27)], 18, BEECH, WOOD)
    # what grandmother knitted: ribs all round, the edge rolled
    ribs = 18
    prof = ((-0.60, 0.40), (-0.49, 0.45), (-0.47, 0.52), (-0.57, 0.575), (-1.10, 0.575), (-1.80, 0.67))
    rows = []
    for i, (y, q) in enumerate(prof):
        ring = []
        for j in range(ribs * 2):
            a, rr = math.tau * j / (ribs * 2), q + (0.026 if j % 2 else -0.016) * (1 if i > 3 else 0.5)
            ring.append(Vector((math.cos(a) * rr, y + 0.02 * math.sin(j * 0.9), math.sin(a) * rr)))
        rows.append(ring)
    p.skin(rows, lambda v, i, j: mix(MUSTARD, "#8a5a12", (0.30 if j % 2 == 0 else 0.0) + (0.4 if i in (0, 5) else 0)), KNIT, tile=1.3, stitches=ribs * 2)
    # the cuff: a band of denim laid once round, its end buttoned down over its beginning
    a0, over = math.radians(CUFF_ENDS), 0.07

    def band(t, q):
        """Place on the cuff: t once round, q = (y, radius)."""
        a = a0 + math.tau * t
        rr = q[1] * (1 + 0.025 * math.cos(2 * a + 0.6)) + over * ease(0.70, 0.99, t)
        return Vector((math.cos(a) * rr, q[0] + 0.03 * math.sin(a * 2 + 1), math.sin(a) * rr))
    prof = ((-1.80, 0.66), (-1.52, 0.71), (-1.46, 0.74), (-1.43, 0.78), (-1.47, 0.815), (-1.60, 0.83), (-2.2, 0.845), (-2.86, 0.87), (-2.98, 0.862), (-3.04, 0.82))
    n = 34
    rows = [[band(j / n, q) for j in range(n + 1)] for q in prof]
    edge = lambda i: JEANS_LIGHT if i in (2, 3, 4) else shade(JEANS, 0.5) if i in (0, 9) else mix(JEANS, JEANS_LIGHT, 0.3 if i in (5, 8) else 0.04)
    p.skin(rows[2:], lambda v, i, j: edge(i + 2), DENIM, closed=False, out=away)
    outer = p.net
    p.skin(rows[:3], lambda v, i, j: edge(i), DENIM, closed=False, out=lambda c: -away(c))
    lip = [[band(1.0, q), band(1.0, (q[0], q[1] - over * 0.98))] for q in prof[2:]]
    p.skin(lip, JEANS_LIGHT, DENIM, closed=False, out=Vector((-math.sin(a0), 0, math.cos(a0))))
    # an airmail ribbon, sewn on
    cols, k = ("#d8392a", "#f4efe2", "#2f62b8", "#f4efe2"), 28
    for i in range(-2, k):
        t = [[max(0.004, min(0.996, (i + d + lean) / k)) for d in (0, 1)] for lean in (0.0, 0.6, 1.2)]
        if any(b - a > 1e-4 for a, b in t):
            p.skin([[band(q, w) for q in pair] for pair, w in zip(t, ((-2.44, 0.881), (-2.24, 0.875), (-2.04, 0.869)))], cols[i % 4], DENIM, closed=False, out=away, tile=1.4)

    def sew(y, rr, color, dash, gap, w):
        q = [band(i / 60, (y, rr)) for i in range(61)]
        p.seam(q, [away(v).normalized() for v in q], color, dash, gap, w, closed=False)
    sew(-2.40, 0.886, "#fff3d6", 0.11, 0.075, 0.030)
    sew(-2.08, 0.876, "#fff3d6", 0.11, 0.075, 0.030)
    sew(-1.63, 0.834, THREAD, 0.16, 0.09, 0.040)
    sew(-2.84, 0.873, THREAD, 0.16, 0.09, 0.040)
    q = [outer.at(n - 0.7, i * 0.25) for i in range(9, 23)]
    p.seam([v for v, _ in q], [away(v).normalized() for v, _ in q], THREAD, 0.16, 0.09, 0.040, closed=False)
    for y in (-1.84, -2.65):
        v = band(0.93, (y, 0.848))
        button(p, v, away(v), 0.155)
    # the sleeve: gathered where it goes into the cuff, folds where the elbow works

    def cloth(a, y):
        q = -y - 2.92
        rr = 0.80 + 0.17 * ease(0.0, 0.30, q) + 0.062 * q
        rr += 0.028 * math.sin(11 * a + 2.0 * math.sin(2 * a + 1)) * ease(0.0, 0.1, q) * math.exp(-q / 0.5)
        f = abs(math.sin(1.5 * a + 1.55 * q + 0.8 * math.sin(2 * a + 0.5))) ** 0.75
        g = abs(math.sin(a - 1.05 * q + 1.7 + 0.6 * math.sin(3 * a))) ** 0.8
        return rr + (0.14 * (f - 0.6) + 0.085 * (g - 0.6)) * ease(0.05, 0.9, q), f * 0.6 + g * 0.4
    n, seamed = 28, 10
    ys = [-2.88, -2.97, -3.08, -3.24] + [-3.46 - 0.27 * i for i in range(11)] + [-6.7, -7.6, -9.2]
    rows, folds = [], []
    for y in ys:
        q = [cloth(math.tau * j / n + a0, y) for j in range(n)]
        rows.append([Vector((math.cos(math.tau * j / n + a0) * rr, y, math.sin(math.tau * j / n + a0) * rr)) for j, rr in ((j, rr + (0.02 if j in (seamed, seamed + 1) else 0)) for j, (rr, _) in enumerate(q))])
        folds.append([f for _, f in q])
    p.skin(rows, lambda v, i, j: mix(shade(JEANS, 0.62), mix(JEANS, JEANS_LIGHT, 0.35), max(0, min(1, folds[i][j] * 1.25 - 0.1))) if i > 1 else shade(JEANS, 0.4), DENIM)
    net = p.net
    for s in (0.12, 0.88):
        q = [net.at(seamed + s, i * 0.5) for i in range(4, 26)]
        p.seam([v for v, _ in q], [away(v).normalized() for v, _ in q], THREAD, 0.16, 0.09, 0.038, closed=False)
    return p


def button(p, at, out, r, color=GOLDEN):
    """A postman's button: a brass dome with a rim, the horn of the night post stamped on it."""
    m = p.mark()
    p.lathe([(-0.02, r * 0.90), (0.05, r), (0.085, r * 0.92), (0.075, r * 0.74), (0.105, r * 0.48), (0.12, 0.0)], 14, color, FOIL)
    p.cling("horn_button", (0, 0.10, 0), (-1, 0, 0), (0, 0, 1), w=r * 1.30, cos=0.5, deep=0.1, onto=p.last, lift=0.006)
    p.group(m)
    o = Vector(out).normalized()
    up = Vector((0, 1, 0))
    return p.place(Matrix.Translation(Vector(at)) @ Matrix((o.cross(up), o, up)).transposed().to_4x4())


def back_of_hand(x, y):
    """How high the back of the right hand is there."""
    z = np.linspace(0.6, 0.0, 121)
    d = palm_solid(np.stack([np.full(121, x), np.full(121, y), z], 1))
    return float(z[np.argmax(d < 0)])


def tag(p, name, deg, y=-2.24):
    """A cloth label with a name on it, sewn over the ribbon, as for children."""
    w, h, r = 0.90, 0.45, 0.935
    rows = [[Vector((math.cos(math.radians(deg) + x / r) * r, y + z, math.sin(math.radians(deg) + x / r) * r)) for x in np.linspace(-w / 2, w / 2, 7)] for z in (-h / 2, 0.0, h / 2)]
    p.skin(rows, "#f4ead2", DENIM, closed=False, out=lambda c: Vector((c.x, 0, c.z)), tile=1.6)
    a = math.radians(deg)
    o = Vector((math.cos(a), 0, math.sin(a)))
    return p.cling(name, o * r + Vector((0, y, 0)), Vector((0, 1, 0)).cross(o), (0, 1, 0), w=w, h=h, cos=0.3, deep=0.4, lift=0.008, onto=p.last)


def cuff_r():
    return tag(cuff(Fine(3)), "tag_r", 128)


def cuff_l():
    return tag(cuff(Fine(4)).other_hand(), "tag_l", 52)


def palm_r():
    """The right one was branded when it was new."""
    p = palm(Fine(5))
    p.cling("brand", (0.02, 0.98, 0.35), (1, 0, 0), (0, 1, 0), w=0.80, cos=0.2)
    p.cling("nicks", (0.50, 0.72, 0.2), (0, 1, 0), (-0.8, 0, 0.6), w=0.75, cos=0.2)
    return p.cling("nicks", (-0.62, 0.75, 0.0), (0, 1, 0), (0.5, 0, 0.85), w=0.7, cos=0.2)


def palm_l():
    """The left one has split once, and somebody has stapled it. It is also the one that holds the stamp."""
    p = palm(Fine(6)).other_hand()
    p.cling("crack", (0.12, 1.00, 0.35), (0.12, 1, 0), (-1, 0.12, 0), w=1.05, cos=0.2)
    for y, t in ((0.82, 8), (1.14, -9)):
        q = [Vector((x * math.cos(math.radians(t)), y + x * math.sin(math.radians(t)), 0)) + Vector((0.12, 0, 0)) for x in (-0.15, -0.15, -0.05, 0.05, 0.15, 0.15)]
        for i, v in enumerate(q):
            v.z = back_of_hand(-v.x, v.y) + (0.024 if 0 < i < 5 else -0.03)
        p.rod(q, 0.021, "#f4f7ff", FOIL, 5, ends=False)
    p.cling("ink_blot", (0.66, 0.60, 0.05), (0, 1, 0), (-0.55, 0, 0.83), w=0.72, cos=0.15)
    return p.cling("nicks", (-0.50, 0.72, 0.2), (0, 1, 0), (0.7, 0, 0.7), w=0.75, cos=0.2)


def plaster(p):
    """A paper plaster round a limb. The post has its own."""
    n, a0 = 16, math.radians(125 - 180)
    rows = [[Vector((math.cos(a0 + math.tau * j / n) * r, y, math.sin(a0 + math.tau * j / n) * r)) for j in range(n)] for y, r in ((0.255, 0.236), (0.275, 0.247), (0.565, 0.247), (0.585, 0.232))]
    p.skin(rows, "#f3d9b4", PAPER)
    return p.sash("plaster", rows[1:3], 1, lift=0.006)


def f1(seed):
    return limb(Fine(seed), LONG["f1"], 0.186, 0.205, 0.178, seed=seed * 0.37 % 1)


def f2(seed):
    return limb(Fine(seed), LONG["f2"], 0.178, 0.197, 0.170, seed=seed * 0.37 % 1)


def f3(seed):
    return limb(Fine(seed), LONG["f3"], 0.170, 0.190, tip=True, seed=seed * 0.37 % 1)


def t1(seed):
    return limb(Fine(seed), LONG["t1"], 0.200, 0.232, 0.195, seed=seed * 0.37 % 1)


def t2(seed):
    return limb(Fine(seed), LONG["t2"], 0.195, 0.222, tip=True, seed=seed * 0.37 % 1)


# ======================================================================= Old Faithful
SLOPE = 6.2                                                  # the lower jaw hangs down by so much, the arm comes down by nearly as much when it bites
RAIL_TOP, STICK = 0.42, 0.70                                 # the staples ride on this height, one stick of five is so long
FIRST = 10.36                                                # where the foremost staple waits
WINDOW = (3.95, 9.55)


def along(y, keys):
    return float(np.interp(y, [k[0] for k in keys], [k[1] for k in keys]))


def hood(y):
    """The arm's cross section at y: top, half width, lower edge, radius of the shoulder."""
    return (along(y, ((-1.02, 0.12), (-0.98, 0.36), (-0.84, 0.60), (-0.55, 0.80), (-0.1, 0.94), (0.4, 1.0), (3.0, 1.0), (6.5, 0.94), (9.8, 0.85))),
            along(y, ((-1.02, 0.40), (-0.98, 0.56), (-0.84, 0.67), (-0.55, 0.735), (0.0, 0.76), (9.8, 0.75))),
            along(y, ((-1.02, -0.02), (-0.98, -0.18), (-0.84, -0.30), (-0.55, -0.38), (0.0, -0.42), (9.8, -0.42))),
            along(y, ((-1.02, 0.08), (-0.98, 0.18), (-0.84, 0.26), (-0.4, 0.33), (9.8, 0.34))))


SILL, SPINE = 0.04, 0.27                                     # the windows: how low they reach, how wide the bridge between them is


def rib(y, inner=0.0):
    """The points of that cross section from the left lower edge over the top to the right one."""
    t, w, b, r = hood(y)
    t, w, r = t - inner, w - inner, max(r - inner * 0.6, 0.05)
    sill = max(b + 0.04, min(SILL, t - r - 0.02))
    left = [(-w, b), (-w, sill), (-w, t - r)] + [(-w + r - math.cos(math.radians(a)) * r, t - r + math.sin(math.radians(a)) * r) for a in (30, 60, 90)] + [(-min(SPINE, w - r), t)]
    return [Vector((x, y, z)) for x, z in left + [(0.0, t)] + [(-x, z) for x, z in left[::-1]]]


def over(y, f, lift=0.0, side=-1):
    """A place on the left (or right) shoulder of the arm: f = 0 at the sill of the window, 1 where the bridge begins."""
    P = rib(y)[1:7]
    l = [(b - a).length for a, b in zip(P, P[1:])]
    d = f * sum(l)
    for a, b, q in zip(P, P[1:], l):
        if d <= q + 1e-9:
            v, n = a.lerp(b, d / max(q, 1e-9)), Vector((-(b.z - a.z), 0, b.x - a.x)).normalized()
            break
        d -= q
    v = v + n * lift
    return (v, n) if side < 0 else (Vector((-v.x, v.y, v.z)), Vector((-n.x, n.y, n.z)))


def st_arm():
    p = Fine(31)
    ys = [-1.02, -0.98, -0.84, -0.55, -0.1, 0.4, 3.0, WINDOW[0], 5.8, 7.2, 8.6, WINDOW[1], 9.8]
    first, last = ys.index(WINDOW[0]), ys.index(WINDOW[1])
    hole = lambda i, j: first <= i < last and (1 <= j < 6 or 8 <= j < 13)
    worn = mix(TOMATO, "#ff8a6a", 0.35)
    red = lambda v: mix(shade(TOMATO, 0.66), TOMATO, ease(-0.45, 0.75, v.z) * (0.75 + 0.25 * ease(-1.0, 0.0, v.y)))
    p.skin([rib(y) for y in ys], lambda v, i, j: worn if j in (0, 14) or i in (first, last) and j in (1, 6, 8, 13) else red(v), PLASTIC, closed=False,
           out=lambda c: Vector((c.x, 0 if c.y > -0.9 else -0.5, c.z)), skip=hole)
    body = list(p.last)
    p.skin([rib(y, 0.09) for y in ys[1:]], shade(TOMATO, 0.42), PLASTIC, closed=False, out=lambda c: -Vector((c.x, 0, c.z)), skip=lambda i, j: hole(i + 1, j))
    for s in (0, 14):                                        # the lower edge is folded sheet: it has a thickness
        p.skin([[rib(y)[s], rib(y, 0.09)[s] + Vector((0, 0, 0))] for y in ys[1:]], worn, PLASTIC, closed=False, out=(0, 0, -1))
    back = rib(ys[0])
    p.skin([back, [Vector((0, -1.02, 0.05))] * len(back)], shade(TOMATO, 0.8), PLASTIC, closed=False, out=(0, -1, 0))
    # both windows with a chrome bead round them, and a bar for every ten staples
    for s in (-1, 1):
        frame = rounded([(WINDOW[0], 0.0), (WINDOW[1], 0.0), (WINDOW[1], 1.0), (WINDOW[0], 1.0)], [0.16, 0.16, 0.16, 0.16], 3)
        path = []
        for (y0, f0), (y1, f1) in zip(frame, frame[1:] + frame[:1]):
            k = 5 if abs(f1 - f0) > 0.3 else 3 if abs(y1 - y0) > 1 else 1
            path += [over(y0 + (y1 - y0) * i / k, f0 + (f1 - f0) * i / k, 0.012, s)[0] for i in range(k)]
        p.rod(path, 0.052, CHROME, FOIL, 5, closed=True)
        for y in (5.8, 7.2, 8.6):
            p.rod([over(y, f, 0.0, s)[0] for f in (0.0, 0.25, 0.5, 0.75, 1.0)], 0.036, CHROME, FOIL, 5, ends=False)
        t, w, b, r = hood(4.0)                               # a line of chrome along each side, like on the cars of that year
        p.rod([(s * (hood(y)[1] + 0.004), y, -0.215) for y in (-0.30, -0.1, 0.4, 3.0, 6.0, 9.7)], [0.012, 0.03, 0.036, 0.036, 0.036, 0.036], CHROME, FOIL, 6)
    p.rod([(0, y, hood(y)[0] - 0.01) for y in (3.42, 3.6, 5.5, 7.5, 9.7)], [0.02, 0.05, 0.05, 0.05, 0.05], CHROME, FOIL, 7)
    # the nose
    nose = rounded([(9.42, -0.50), (11.02, -0.62), (11.24, -0.30), (11.20, 0.28), (10.82, 0.78), (9.42, 0.90)], [0.05, 0.12, 0.10, 0.22, 0.30, 0.05], 3)
    p.block(nose, 1.62, CHROME, FOIL, "yz", bevel=0.17, steps=2, worn="#ffffff")
    p.block(rrect(1.10, 0.30, 0.09, 0, -0.17, n=2), 0.10, INK, PLASTIC, "xz", at=11.21, bevel=0.01)
    p.rod([(x, 11.255, z) for x, z in rrect(1.18, 0.38, 0.12, 0, -0.21, n=2)], 0.045, CHROME, FOIL, 5, closed=True)
    for s in (-1, 1):
        for y, z in ((9.78, 0.50), (9.78, -0.22)):
            p.screw((s * 0.80, y, z), (s, 0, 0), 0.115, CHROME, slot=30 + 70 * z)
    p.block(rounded([(9.36, -0.52), (9.50, -0.52), (9.50, 0.93), (9.36, 0.93)], 0.03, 1), 1.70, NICKEL, FOIL, "yz", bevel=0.05)
    # the maker's plate
    p.block(rounded([(-0.44, 0.52), (0.44, 0.52), (0.44, 2.72), (-0.44, 2.72)], 0.10, 2), 0.07, GOLDEN, FOIL, "xy", at=1.02, bevel=0.025, worn="#ffe9a8")
    plate = list(p.last)
    p.cling("maker", (0, 1.62, 1.06), (0, -1, 0), (1, 0, 0), h=0.84, onto=plate)
    for x, y in ((-0.36, 0.62), (0.36, 0.62), (-0.36, 2.62), (0.36, 2.62)):
        p.lathe([(0.0, 0.045), (0.018, 0.036), (0.026, 0.0)], 6, "#fff0c0", FOIL).turn(90, "X").move(x, y, 1.055)
    # sights: one looks through the eye of a paper clip at a pin
    z0 = hood(3.2)[0]
    p.rod([(x, 3.2, z0 - 0.05 + z) for x, z in clip_line(0.44, 0.86, up=0.36, n=8)], 0.034, CHROME, FOIL, 7)
    p.block(rounded([(-0.17, -0.02), (0.17, -0.02), (0.13, 0.13), (-0.13, 0.13)], 0.03, 1), 0.17, NICKEL, FOIL, "xz", at=3.2, bevel=0.025).move(0, 0, z0)
    y, z0 = 10.35, 0.80
    p.rod(curve([(-0.16, y - 0.42, z0 + 0.07), (-0.15, y + 0.05, z0 + 0.06), (-0.08, y + 0.12, z0 + 0.10), (-0.02, y + 0.05, z0 + 0.32), (0.0, y, z0 + 0.66)], 3), 0.034, CHROME, FOIL, 5)
    p.rod(curve([(0.16, y - 0.42, z0 + 0.07), (0.15, y + 0.05, z0 + 0.06), (0.08, y + 0.12, z0 + 0.10), (0.02, y + 0.05, z0 + 0.32)], 3), 0.034, CHROME, FOIL, 5)
    p.ball(0.085, "#fff6df", 10, 7, PLASTIC).move(0, y, z0 + 0.74)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    # the seat of the button that opens it
    p.lathe([(-1.10, 0.27), (-1.13, 0.30), (-1.13, 0.345), (-1.08, 0.365), (-0.90, 0.365)], 28, CHROME, FOIL, out=lambda c: Vector((c.x, -0.3, c.z))).move(0, 0, 0.30)
    # what the years have done
    for name, y, f, w, deg, s in (("chip_a", -0.35, 0.62, 0.62, 100, -1), ("chip_b", 3.52, 0.70, 0.46, -30, -1), ("chip_c", 3.55, 0.02, 0.34, 80, -1), ("chip_b", -0.2, 0.55, 0.5, 200, 1), ("chip_a", 3.45, 0.35, 0.46, 40, 1)):
        v, n = over(y, f, 0, s)
        up = Vector((0, 0, 1)) if abs(n.z) < 0.7 else Vector((-s, 0, 0))
        r = up.cross(n)
        m = Matrix.Rotation(math.radians(deg), 3, n)
        p.cling(name, v, m @ r, m @ up, w=w, cos=0.1, deep=0.4)
    p.cling("deco_top", (0, 1.25, 0.95), (0, -1, 0), (1, 0, 0), h=1.42, cos=0.12, deep=0.5, onto=body)
    p.cling("scratch_a", over(1.6, 0.62)[0], (0, -1, 0), (0.7, 0, 0.7), w=1.9, cos=0.1, deep=0.4, onto=body)
    p.cling("scratch_b", (0.12, 0.12, 0.95), (1, 0, 0), (0, 1, 0.1), w=0.9, cos=0.3, deep=0.4, onto=body)
    for s in (-1, 1):
        p.cling("faithful", (s * 0.76, 1.68, 0.24), (0, s, 0), (0, 0, 1), w=3.0, cos=0.35, deep=0.4, onto=body)
        p.cling("horn_steel", (s * 0.81, 10.42, 0.12), (0, s, 0), (0, 0, 1), w=0.78, cos=0.8, deep=0.2)
    return p


def st_latch():
    """The button at the back. Pushed in, it lets the arm go."""
    p = Fine(32)
    p.lathe([(-0.16, 0.0, "#f4ecd8"), (-0.155, 0.17, "#f4ecd8"), (-0.17, 0.195, CHROME, FOIL), (-0.185, 0.23), (-0.165, 0.258), (0.05, 0.255)], 28, "#f4ecd8", PLASTIC, out=lambda c: Vector((c.x, -0.6, c.z)))
    p.cling("open", (0, -0.16, 0), (1, 0, 0), (0, 0, 1), w=0.33)
    return p


def st_channel():
    """The rail, a saddle the staples ride on, between two low walls."""
    p = Fine(33)
    o = [(-0.60, -0.52), (0.60, -0.52), (0.60, -0.10), (0.535, -0.10), (0.535, -0.44), (0.31, -0.44), (0.31, RAIL_TOP), (-0.31, RAIL_TOP), (-0.31, -0.44), (-0.535, -0.44), (-0.535, -0.10), (-0.60, -0.10)]
    p.block(o, 10.62, NICKEL, FOIL, "xz", at=5.79, bevel=0.022, worn="#ffffff")
    p.block(rounded([(-0.26, -0.18), (0.10, -0.26), (0.60, -0.52), (0.60, -0.40), (0.26, 0.10), (0.10, 0.26), (-0.18, 0.24)], 0.09, 2), 0.96, NICKEL, FOIL, "yz", bevel=0.04)
    for s in (-1, 1):                                        # stops at the front, so that only one staple leaves at a time
        p.block(rounded([(10.42, -0.46), (10.98, -0.46), (10.98, 0.40), (10.42, 0.30)], 0.05, 1), 0.09, CHROME, FOIL, "yz", at=s * 0.575, bevel=0.02)
    p.block(rounded([(0.62, 0.40), (0.82, 0.40), (0.82, 0.76), (0.62, 0.76)], 0.05, 2), 0.50, GOLDEN, FOIL, "yz", bevel=0.03)        # what the spring pushes against
    return p


STAPLE = ((-0.5, -0.62), (-0.5, -0.07), (-0.43, 0.0), (0.43, 0.0), (0.5, -0.07), (0.5, -0.62), (0.365, -0.62), (0.365, -0.135), (-0.365, -0.135), (-0.365, -0.62))


def st_strip():
    """Five staples, still glued together. Its origin is on the crown of the foremost one, the others lie behind it."""
    p = Fine(34)
    w = STICK / 5
    ys = [0.0]
    for i in range(5):
        ys += [-(i * w) - 0.022, -(i * w) - w + 0.022] + ([-(i * w) - w] if i == 4 else [-(i * w) - w])
    rows, cols = [], []
    for i, y in enumerate(ys):
        dip = i % 3 == 0
        k = 0.022 if dip else 0.0
        rows.append([Vector((x - k * (1 if x > 0 else -1) * (1 if abs(x) > 0.45 else 0), y, z - (k if z > -0.1 else 0))) for x, z in STAPLE])
        cols.append("#6f7788" if dip else "#f4f7ff")
    p.skin(rows, cols, FOIL, lay="one")
    for y, q, o in ((0.0, rows[0], 1), (ys[-1], rows[-1], -1)):
        for t in ((0, 1, 8, 9), (1, 2, 7, 8), (2, 3, 7), (3, 4, 7), (4, 5, 6, 7)):
            f = p._put([p.bm.verts.new(q[i]) for i in t], [lin("#dfe5f0")] * len(t), FOIL, [mirror_at(0, 0), mirror_at(1, 0), mirror_at(1, 1), mirror_at(0, 1)][:len(t)], smooth=False)
            f.normal_update()
            if f.normal.y * o < 0:
                bmesh.ops.reverse_faces(p.bm, faces=[f])
    return p


def st_pusher():
    """It pushes the staples forward. Its flag shows how many are left."""
    p = Fine(35)
    yellow = "#ffc12e"
    p.block([(x * 0.985, z + (0.0 if z < -0.3 else 0.01)) for x, z in STAPLE], 0.50, yellow, PLASTIC, "xz", at=-0.25, bevel=0.03, worn="#fff0b0")
    p.block(rounded([(-0.50, 0.0), (0.0, 0.0), (-0.06, 0.13), (-0.44, 0.20)], 0.04, 2), 0.46, yellow, PLASTIC, "yz", bevel=0.03, worn="#fff0b0")
    p.cling("flag", (-0.49, -0.25, -0.30), (0, -1, 0), (0, 0, 1), h=0.5, cos=0.4).cling("flag", (0.49, -0.25, -0.30), (0, 1, 0), (0, 0, 1), h=0.5, cos=0.4)
    p.cling("flag_top", (0, -0.25, 0.1), (1, 0, 0), (0, 1, 0), w=0.8, cos=0.5)
    return p


def st_spring():
    """One unit long; the game stretches it to three and more, so its wire is built that much too flat."""
    p = Fine(36)
    p.rod(helix(0.135, 0.0, 6.0, 10, 6), 0.030, CHROME, FOIL, 4, ends=False)
    return p.size(1, 1 / 6, 1)


def on_base(y, z=0.0, x=0.0):
    """A place seen from the lower jaw: y along it, z above its middle."""
    a = math.radians(SLOPE)
    return Vector((x, y * math.cos(a) + z * math.sin(a), -0.86 - y * math.sin(a) + z * math.cos(a)))


GRIP_AT, GRIP_RAKE = (1.72, -1.06), 13.0                      # where the peg hangs from the base, and how far it leans back


def on_peg(s, t, x=0.0):
    """A place seen from the peg: s down along it, t towards its front."""
    a = math.radians(GRIP_RAKE)
    return Vector((x, GRIP_AT[0] - s * math.sin(a) + t * math.cos(a), GRIP_AT[1] - s * math.cos(a) - t * math.sin(a)))


def peg_half(long=4.9, coil=3.35, t0=0.10, t1=0.40, t2=0.52):
    """One half of a clothes peg in (along, across): its inside looks at 0, thin end first, the jaw last."""
    seat = [(coil + 0.29 * math.cos(math.radians(a)), 0.29 * math.sin(math.radians(a))) for a in range(180, -1, -30)]
    notch = [(long - 0.62 + 0.15 * math.cos(math.radians(a)), 0.01 + 0.15 * math.sin(math.radians(a))) for a in range(180, -1, -45)]
    return [(0.0, t0), (coil * 0.5, t0 * 0.55 + 0.01), (coil - 0.42, 0.012)] + seat + [(coil + 0.42, 0.012)] + notch + [(long - 0.10, 0.012), (long, 0.09), (long - 0.03, 0.24), (long - 0.30, 0.38), (coil + 0.62, t2),
            (coil + 0.24, t2 + 0.005), (coil + 0.19, t2 - 0.075), (coil - 0.19, t2 - 0.075), (coil - 0.24, t2 + 0.005), (coil * 0.62, t2 - 0.01), (0.22, t1 + 0.03), (0.05, t1 - 0.03), (0.0, t1 - 0.12)]


def peg(p, put, wide, coil, long, color):
    """A whole clothes peg. put(s, t, x) says where it goes."""
    m = p.mark()
    for side in (1, -1):
        o = peg_half(long, coil)
        before = p._begin()
        p.block([(a, b * side) for a, b in o], wide, color, WOOD, "yz", bevel=0.05, worn=mix(color, "#fff2d0", 0.45), side=shade(color, 0.96 if side > 0 else 0.90))
        p._end(before)
    p.group(m)
    for v in p.last:
        v.co = put(v.co.y, v.co.z, v.co.x)
    return p.group(m)


def st_base():
    p = Fine(37)
    dark = shade(TOMATO, 0.86)
    # the lower jaw: enamelled plate, its rim worn down to the steel
    o = rounded([(-0.84, -0.62), (0.84, -0.62), (0.90, 3.0), (0.97, 11.45), (-0.97, 11.45), (-0.90, 3.0)], [0.30, 0.30, 0.5, 0.42, 0.42, 0.5], 3)
    m = p.mark()
    p.block(o, 0.21, dark, PLASTIC, "xy", at=-0.03, bevel=0.06, worn="#e8a08e", side=shade(TOMATO, 0.78), back="#3a3b46")
    # the anvil
    p.block(rounded([(-0.62, 9.82), (0.62, 9.82), (0.62, 11.05), (-0.62, 11.05)], 0.14, 3), 0.22, CHROME, FOIL, "xy", at=0.13, bevel=0.06, steps=2, worn="#ffffff")
    p.cling("anvil", (0, 10.42, 0.25), (1, 0, 0), (0, 1, 0), w=1.1, cos=0.8)
    for x, y in ((-0.60, 0.35), (0.60, 0.35), (-0.70, 10.95), (0.70, 10.95)):               # rubber feet, still on it
        p.lathe([(-0.32, 0.0), (-0.31, 0.17), (-0.13, 0.24), (0.0, 0.24)], 12, RUBBER, PLASTIC, out=lambda c: Vector((c.x, -0.4, c.z))).turn(90, "X").move(x, y, 0)
    # an eraser for the left hand, tied on with string
    p.block(rounded([(5.25, -0.80), (7.62, -0.80), (7.22, -0.06), (5.25, -0.06)], [0.20, 0.02, 0.02, 0.06], 3), 1.34, "#e8798a", PLASTIC, "yz", bevel=0.13, steps=2, worn="#f3a3ab")
    p.block(rounded([(7.63, -0.80), (8.75, -0.80), (8.75, -0.06), (7.23, -0.06)], [0.02, 0.20, 0.06, 0.02], 3), 1.34, "#3a66b4", PLASTIC, "yz", bevel=0.13, steps=2, worn="#6f95d6")
    for s in (-1, 1):
        p.cling("oops", (s * 0.67, 6.56, -0.42), (0, s, 0), (0, 0, 1), w=1.12, cos=0.7, deep=0.3)
    for y in (5.72, 8.22):
        loop = rounded([(-0.70, -0.83), (0.70, -0.83), (0.99, 0.0), (0.93, 0.105), (-0.93, 0.105), (-0.99, 0.0)], [0.14, 0.14, 0.05, 0.05, 0.05, 0.05], 1)
        rows = []
        for i in range(7):
            k = 0.055 if i % 2 else 0.0
            rows.append([Vector((q[0], y + (i - 3) * 0.052 + 0.02 * math.sin(q[0] * 2), q[1])) for q in offset(loop, k + 0.004)])
        p.skin(rows, lambda v, i, j: shade(TWINE, 0.55) if i % 2 == 0 else TWINE if (j + i // 2) % 2 else shade(TWINE, 0.82), PAPER)
    knot = Vector((-0.96, 8.22, -0.06))
    p.rod(curve([knot + Vector(q) for q in ((0.02, -0.10, 0.10), (-0.07, 0.0, 0.02), (-0.03, 0.12, -0.06), (-0.08, 0.02, -0.12), (0.0, -0.08, -0.02))], 2), 0.05, TWINE, PAPER, 5)
    for a, b in (((-0.10, 0.10, -0.42), (-0.06, 0.22, -0.72)), ((-0.12, -0.14, -0.36), (-0.02, -0.26, -0.55))):
        p.rod(curve([knot, knot + Vector((-0.08, a[1] * 0.4, -0.14)), knot + Vector(a), knot + Vector(b)], 2), [0.035] * 6 + [0.05], TWINE, PAPER, 5)
    p.group(m)
    for v in p.last:
        v.co = on_base(v.co.y, v.co.z, v.co.x)
    p._fronts(lambda n: Matrix.Rotation(math.radians(-SLOPE), 3, "X") @ n)
    # the cheeks that hold the hinge
    cheek = rounded([(-0.66, -1.02), (1.72, -1.14), (1.30, -0.62), (0.52, 0.05), (0.26, 0.36), (-0.26, 0.36), (-0.50, 0.02), (-0.64, -0.60)], [0.06, 0.06, 0.4, 0.2, 0.24, 0.24, 0.2, 0.3], 3)
    for s in (-1, 1):
        p.block(cheek, 0.10, NICKEL, TIN, "yz", at=s * 0.865, bevel=0.03, worn="#ffffff")
        p.lathe([(0.0, 0.30), (0.05, 0.30), (0.075, 0.27), (0.075, 0.0)], 18, CHROME, FOIL).turn(-90 * s, "Z").move(s * 0.905, 0, 0)
        p.screw((s * 0.915, 1.10, -0.86), (s, 0, 0), 0.10, CHROME, slot=70)
        p.screw((s * 0.915, -0.34, -0.80), (s, 0, 0), 0.10, CHROME, slot=-25)
    p.screw((-0.97, 0, 0), (-1, 0, 0), 0.245, GOLDEN, slot=38, n=20, high=0.40)                 # the one that does not match
    p.block(circle(0.21, 6), 0.16, CHROME, FOIL, "yz", at=1.05, bevel=0.03, worn="#ffffff")
    p.rod([(-0.86, 0, 0), (0.86, 0, 0)], 0.13, NICKEL, FOIL, 10, ends=False)
    # the spring that keeps the jaws open
    leaf = [(1.05, -1.02), (1.6, -0.93), (2.4, -0.72), (3.1, -0.60), (3.5, -0.60), (3.72, -0.66)]
    p.block(leaf + [(y, z - 0.05) for y, z in leaf[::-1]], 0.62, STEEL, FOIL, "yz", bevel=0.012)
    # the grip: a clothes peg upside down, its thin ends screwed to a steel tongue, tape where the hand goes
    peg(p, on_peg, 0.94, 3.35, 4.9, "#dcb478")
    for s in (-1, 1):
        rows = []
        for i, x in enumerate((0.40, 0.475, 0.50, 0.55, 0.57, 0.60)):
            rows.append([on_peg(3.35 + math.cos(math.tau * j / 14) * (0.255 if i % 2 else 0.235), math.sin(math.tau * j / 14) * (0.255 if i % 2 else 0.235), s * x) for j in range(14)])
        rows += [[on_peg(3.35 + math.cos(math.tau * j / 14) * q, math.sin(math.tau * j / 14) * q, s * 0.60) for j in range(14)] for q in (0.15,)] + [[on_peg(3.35 + math.cos(math.tau * j / 14) * 0.15, math.sin(math.tau * j / 14) * 0.15, s * 0.45) for j in range(14)]]
        p.skin(rows, [NICKEL if i % 2 else "#7d8494" for i in range(6)] + [NICKEL, INK], FOIL, lay="one", out=(s, 0, 0))
    for t in (1, -1):
        p.rod([on_peg(3.35 + 0.10 * t, 0.24 * t, -0.545), on_peg(3.35 + 0.02 * t, 0.40 * t, -0.545), on_peg(3.35, 0.49 * t, -0.50), on_peg(3.35, 0.49 * t, 0.50), on_peg(3.35 + 0.02 * t, 0.40 * t, 0.545), on_peg(3.35 + 0.10 * t, 0.24 * t, 0.545)], 0.052, NICKEL, FOIL, 6)
    rows, cols, turns = [], [], 8
    for i in range(turns * 2):
        a = 0.90 + 2.05 * ((i + 1) // 2) / turns - (0.012 if i % 2 else 0.0)
        fat = 0.024 if i % 2 else 0.056
        th = float(np.interp(a, [0, 2.1, 3.1], [0.40, 0.505, 0.525])) + fat
        ring = rounded([(-0.47 - fat, -th), (0.47 + fat, -th), (0.47 + fat, th), (-0.47 - fat, th)], 0.12, 2)
        rows.append([on_peg(a + 0.13 * (q[0] / 0.5) * (1 if q[1] > 0 else -1) * (0 if i in (0, turns * 2 - 1) else 1), q[1], q[0]) for q in ring])
        cols.append(shade(TEAL, 0.72) if i % 2 else mix(TEAL, "#8fd0cf", 0.22))
    p.skin(rows, cols, DENIM, tile=1.5)
    for s in (-1, 1):                                        # two straps of tin hold it to the base
        o = rounded([on2(0.62, -0.36), on2(0.62, 0.36), (2.62, -1.16), (0.86, -0.98)], 0.10, 2)
        p.block(o, 0.07, NICKEL, TIN, "yz", at=s * 0.51, bevel=0.022, worn="#ffffff")
        p.screw((s * 0.54, *on2(0.36, 0.17)), (s, 0, 0), 0.10, CHROME, slot=15 * s)
        p.screw((s * 0.54, *on2(0.36, -0.20)), (s, 0, 0), 0.10, CHROME, slot=80)
    # the trigger hangs in here
    p.block(rounded([(2.12, -1.18), (2.90, -1.24), (2.84, -1.56), (2.22, -1.53)], 0.10, 2), 0.52, NICKEL, TIN, "yz", bevel=0.04, worn="#ffffff")
    # round it a guard bent from one giant paper clip, open at the back
    side = lambda q: [(q * 0.16, 3.78, -1.32), (q * 0.17, 3.88, -1.75), (q * 0.17, 3.84, -2.30), (q * 0.17, 3.50, -2.74), (q * 0.17, 2.95, -2.90)]
    p.rod(curve(side(-1) + [(-0.12, 2.68, -2.92), (0.0, 2.60, -2.92), (0.12, 2.68, -2.92)] + side(1)[::-1] + [(0.0, 3.76, -1.28)], 2, closed=True), 0.062, NICKEL, FOIL, 6, closed=True)
    # an eye for the charm
    q = on_base(9.45, 0.0, -1.03)
    p.rod([q + Vector((math.cos(a) * 0.10 - 0.02, 0, math.sin(a) * 0.10)) for a in (math.tau * i / 10 for i in range(10))], 0.026, GOLDEN, FOIL, 5, closed=True)
    p.cling("chip_c", on_base(4.6, 0.08, -0.72), (0, 1, 0), (-1, 0, 0), w=0.6, cos=0.6, deep=0.2)
    p.cling("chip_a", on_base(9.3, 0.08, 0.72), (0, 1, 0), (-1, 0, 0), w=0.8, cos=0.6, deep=0.2)
    return p


def on2(s, t):
    v = on_peg(s, t)
    return v.y, v.z


TRIGGER = (0.0, 2.48, -1.38)


def st_trigger():
    p = Fine(38)
    o = rounded([(-0.14, 0.12), (-0.13, -0.30), (-0.06, -0.72), (0.00, -1.06), (0.13, -1.34), (0.27, -1.34), (0.21, -1.02), (0.135, -0.62), (0.17, -0.22), (0.15, 0.12)], [0.1, 0.2, 0.3, 0.3, 0.06, 0.06, 0.3, 0.4, 0.2, 0.1], 2)
    p.block(o, 0.30, GOLDEN, FOIL, "yz", bevel=0.075, steps=2, worn="#ffe9a8")
    p.rod([(-0.30, 0, 0), (0.30, 0, 0)], 0.075, CHROME, FOIL, 8)
    return p


def staple():
    p = Fine(39)
    o = [(-0.5, 0.60), (-0.5, 0.05), (-0.45, 0.0), (0.45, 0.0), (0.5, 0.05), (0.5, 0.60), (0.43, 0.68), (0.37, 0.60), (0.37, 0.13), (-0.37, 0.13), (-0.37, 0.60), (-0.43, 0.68)]
    return p.block(o, 0.13, "#f6f9ff", FOIL, "xy", bevel=0.03, worn="#ffffff")


def st_charm():
    """The Moon, stamped from tin, on three paper clips. It swings from its origin."""
    p = Fine(40)
    z = 0.05
    for i, c in enumerate((NICKEL, "#e0465a", NICKEL)):
        line = clip_line(0.20, 0.62, n=3)
        q = [(x, 0.0, z - 0.62 + h) if i % 2 == 0 else (0.0, x, z - 0.62 + h) for x, h in line]
        p.rod(q, 0.024, c, FOIL if i % 2 == 0 else PLASTIC, 4, ends=False)
        z -= 0.53
    m = p.mark()
    p.block(circle(0.46, 22), 0.075, "#f6dfa0", PLASTIC, "xz", bevel=0.03, worn="#c9b27a", side=NICKEL)
    p.rod([(math.cos(a) * 0.455, 0, math.sin(a) * 0.455) for a in (math.tau * i / 22 for i in range(22))], 0.034, NICKEL, FOIL, 4, closed=True)
    p.cling("tin_moon", (0, -0.04, 0), (1, 0, 0), (0, 0, 1), w=0.86, cos=0.8).cling("tin_moon_back", (0, 0.04, 0), (-1, 0, 0), (0, 0, 1), w=0.86, cos=0.8)
    p.rod([(math.cos(a) * 0.085, 0, 0.53 + math.sin(a) * 0.085) for a in (math.tau * i / 9 for i in range(9))], 0.024, NICKEL, FOIL, 5, closed=True)
    p.group(m).move(0, 0, z - 0.45)
    return p


def st_empty():
    """What is left when they are all gone: the card they were stuck to."""
    p = Fine(41)
    long = STICK * 8
    o = [(-0.46, -0.50), (-0.46, -0.06), (-0.40, 0.0), (0.40, 0.0), (0.46, -0.06), (0.46, -0.50), (0.42, -0.50), (0.42, -0.08), (0.38, -0.04), (-0.38, -0.04), (-0.42, -0.08), (-0.42, -0.50)]
    p.block(o, long, "#c9a36b", CARD, "xz", at=-long / 2, bevel=0.006)
    p.cling("all_gone", (0, -long / 2, 0.0), (0, 1, 0), (-1, 0, 0), w=long * 0.92, cos=0.8)
    return p


def st_box():
    """A carton of refills, open. Its origin is where fingers and thumb meet: in the middle."""
    p = Fine(42)
    w, d, h, t = 1.44, 2.5, 0.86, 0.06
    red, cream = "#c8372b", "#f3e6cc"
    p.block(rect(w, d, 0, -d / 2), t, cream, PAPER, "xy", at=-h / 2, bevel=0.015)
    for s in (-1, 1):
        p.block(rect(d, h, 0, -h / 2), t, red, PAPER, "yz", at=s * (w / 2 - t / 2), bevel=0.015, worn=CORE)
        p.block(rect(w - 2 * t, h, 0, -h / 2), t, red, PAPER, "xz", at=s * (d / 2 - t / 2), bevel=0.015, worn=CORE)
        p.cling("refills", (s * w / 2, 0, 0), (0, s, 0), (0, 0, 1), w=d * 0.94, cos=0.9, deep=0.1)
    p.cling("refills_end", (0, -d / 2, 0), (1, 0, 0), (0, 0, 1), h=h * 0.9, cos=0.9, deep=0.1).cling("refills_end", (0, d / 2, 0), (-1, 0, 0), (0, 0, 1), h=h * 0.9, cos=0.9, deep=0.1)
    # rows of staples inside
    for x in (-0.33, 0.33):
        rows = []
        for i in range(17):
            rows.append([Vector((x + q * 0.60, -d / 2 + 0.12 + i * 0.14, 0.24 + (0.0 if i % 2 else -0.05) + (0.0 if abs(q) < 0.46 else -0.10))) for q in (-0.5, -0.42, 0.42, 0.5)])
        p.skin(rows, ["#8d95a6" if i % 2 == 0 else "#f4f7ff" for i in range(17)], FOIL, lay="one", closed=False, out=(0, 0, 1))
    m = p.mark()                                             # the lid stands open at the back, on its paper hinge
    p.block(rect(w, d * 0.98, 0, 0), t, red, PAPER, "xy", at=t / 2, bevel=0.015, worn=CORE, back=cream)
    for s in (-1, 1):
        p.block(rect(d * 0.98, 0.24, d * 0.49, -0.24), 0.05, red, PAPER, "yz", at=s * (w / 2 - 0.025), bevel=0.012, worn=CORE)
    p.block(rect(w - 0.1, 0.24, 0, -0.24), 0.05, red, PAPER, "xz", at=d * 0.98 - 0.03, bevel=0.012, worn=CORE)
    p.cling("refills_lid", (0, d * 0.49, t), (0, -1, 0), (1, 0, 0), h=w * 0.94, cos=0.9, deep=0.1)
    p.group(m).turn(-112, "X").turn(180, "Z").move(0, d / 2, h / 2)
    return p


# ======================================================================= The Anniversary
APART, HIGH = 0.92, 0.95                                     # the two poppers: so far from the middle, so high above the hinge
SEAT = 0.52                                                  # where their rims lie
PINK_, SEA, CREAMY, GILDED = "#e5407c", "#1fa3a8", "#fbeed2", "#ffc63a"
PEG_WOOD = "#dfb67c"


def stadium(r, d, n=10, z=0.0, lift=0.0):
    """A strap round two tubes that lie side by side: the outline, in (x, z)."""
    r += lift
    return [(d + math.cos(math.radians(-90 + 180 * i / n)) * r, z + math.sin(math.radians(-90 + 180 * i / n)) * r) for i in range(n + 1)] + \
           [(-d + math.cos(math.radians(90 + 180 * i / n)) * r, z + math.sin(math.radians(90 + 180 * i / n)) * r) for i in range(n + 1)]


def strap(p, y0, y1, r, d, z, color, mat=TIN, thick=0.05, n=10):
    """A tin band round both, its rims folded over."""
    k = ((y0, -0.01), (y0 + 0.01, thick + 0.02), (y0 + 0.065, thick + 0.005), (y1 - 0.065, thick + 0.005), (y1 - 0.01, thick + 0.02), (y1, -0.01))
    rows = [[Vector((x, y, h)) for x, h in stadium(r, d, n, z, l)] for y, l in k]
    return p.skin(rows, [shade(color, 0.7), "#ffffff", shade(color, 0.88), shade(color, 0.88), "#ffffff", shade(color, 0.7)], mat, lay="along", closed=True)


def pp_barrels():
    p = Fine(51)
    r0, r1, y0, y1 = 0.80, 0.895, 0.62, 4.30
    card = "#c79a58"
    for s in (-1, 1):
        # a sleeve of rolled board: one sees on its ends how often it goes round
        tone = card if s > 0 else shade(card, 0.92)
        lip = [(0.0, r0, shade(card, 0.5)), (-0.012, r0 + 0.022, CORE), (-0.004, r0 + 0.044, shade(CORE, 0.5)), (-0.010, r0 + 0.066, CORE), (0.022, r1, mix(card, CORE, 0.5))]
        p.lathe([(y0 + 0.9, r0, shade(card, 0.22)), (y0 + 0.25, r0, shade(card, 0.45))] + [(y0 + a, r, c) for a, r, c in lip], 24, tone, PAPER, out=lambda c: Vector((-c.x if math.hypot(c.x, c.z) < r0 + 0.01 else 0, -1, -c.z if math.hypot(c.x, c.z) < r0 + 0.01 else 0)), lay="round").move(s * APART, 0, HIGH)
        p.lathe([(y0 + 0.022, r1, mix(card, CORE, 0.5)), (y0 + 0.05, r1, tone), (y1 - 0.05, r1, tone), (y1 - 0.022, r1, mix(card, CORE, 0.5))], 24, tone, CARD, lay="along").move(s * APART, 0, HIGH)
        p.lathe([(y1 - a, r, c) for a, r, c in lip[::-1]] + [(y1 - 0.25, r0, shade(card, 0.45))], 24, tone, PAPER, out=lambda c: Vector((0, 1, 0)), lay="round").move(s * APART, 0, HIGH)
        # the seam where the board winds round it
        q = [Vector((s * APART + math.cos(a) * (r1 + 0.004), y0 + 0.15 + 3.35 * i / 22, HIGH + math.sin(a) * (r1 + 0.004))) for i, a in ((i, math.radians(195 - 330 * i / 22)) for i in range(23))]
        for a, b in zip(q, q[1:]):
            mid = (a + b) / 2 - Vector((s * APART, (a.y + b.y) / 2, HIGH))
            w = Vector((0, 0.035, 0))
            f = p._put([p.bm.verts.new(v) for v in (a - w, b - w, b + w, a + w)], [lin(shade(tone, 0.55))] * 4, PAPER, [(0, 0), (0.1, 0), (0.1, 0.02), (0, 0.02)], edge=1)
            f.normal_update()
            if f.normal.dot(mid) < 0:
                bmesh.ops.reverse_faces(p.bm, faces=[f])
    # somebody has wrapped the left one in gift paper, as far as it went
    r = p.rng
    n, rg = 24, r1 + 0.022
    jag = [[r.uniform(-0.07, 0.07) for _ in range(n)] for _ in range(2)]
    ring = lambda y, rr, j: Vector((-APART + math.cos(math.tau * j / n) * rr, y, HIGH + math.sin(math.tau * j / n) * rr))
    ends = (1.42, 3.42)
    rows = [[ring(ends[0] + jag[0][j] - 0.045, r1 + 0.004, j) for j in range(n)], [ring(ends[0] + jag[0][j], rg, j) for j in range(n)], [ring(ends[0] + 0.12, rg + 0.004, j) for j in range(n)],
            [ring(ends[1] - 0.12, rg + 0.004, j) for j in range(n)], [ring(ends[1] + jag[1][j], rg, j) for j in range(n)], [ring(ends[1] + jag[1][j] + 0.045, r1 + 0.004, j) for j in range(n)]]
    p.skin(rows, ["#ffffff", "#ffffff", SEA, SEA, "#ffffff", "#ffffff"], PAPER)
    p.sash("gift", rows[2:4], 2, lift=0.008, turned=True)
    for y, a, d, l in ((1.52, 118, 12, 0.62), (3.30, 78, -18, 0.55)):       # and it is held by tape
        c = ring(y, rg + 0.01, n * a / 360)
        o = (c - Vector((-APART, y, HIGH))).normalized()
        t = Vector((0, 1, 0)).cross(o)
        m = Matrix.Rotation(math.radians(d), 3, o)
        p.cling("tape_bit", c, m @ Vector((0, 1, 0)), m @ -t, w=l, cos=0.2, deep=0.3)
    # tin bands round both, and between them the screws that pull them tight
    for a, b in ((0.86, 1.22), (3.66, 4.02)):
        strap(p, a, b, r1 + 0.012, APART, HIGH, "#c3c9d4")
        for z, o in ((HIGH + r1 + 0.03, 1), (HIGH - r1 - 0.03, -1)):
            p.screw((0.0, (a + b) / 2, z), (0, 0, o), 0.115, GOLDEN, slot=35)
    # a ruler below holds everything in line
    p.block(rounded([(-0.46, 0.18), (0.46, 0.18), (0.46, 4.72), (-0.46, 4.72)], 0.08, 2), 0.13, "#e2b45e", WOOD, "xy", at=HIGH - r1 - 0.135, bevel=0.03, worn="#f6dca2", grain=1)
    p.cling("ruler", (0, 2.45, -0.2), (0, 1, 0), (1, 0, 0), h=0.86, cos=0.8, deep=0.4)
    # two plates lead to the hinge
    plate = rounded([(-0.42, 0.10), (-0.20, 0.40), (0.24, 0.40), (0.62, 0.16), (1.55, 0.12), (1.55, -0.14), (0.40, -0.34), (0.10, -0.42), (-0.30, -0.32)], [0.2, 0.2, 0.2, 0.2, 0.08, 0.08, 0.2, 0.2, 0.2], 3)
    for s in (-1, 1):
        p.block(plate, 0.075, "#b9c0cc", TIN, "yz", at=s * 0.80, bevel=0.022, worn="#ffffff", holes=[circle(0.17, 12)])
        p.screw((s * 0.835, 1.30, 0.0), (s, 0, 0), 0.095, CHROME, slot=20 * s)
        p.block(rounded([(0.86, -0.10), (1.45, -0.10), (1.45, 0.10), (0.86, 0.10)], 0.03, 1), 0.36, "#b9c0cc", TIN, "yz", at=s * 0.62, bevel=0.02)
    # sights: a birthday candle in front, two map pins behind
    y, z = 3.84, HIGH + r1 + 0.06
    p.lathe([(0.0, 0.0), (0.0, 0.14), (0.05, 0.14), (0.09, 0.10), (0.11, 0.085)], 12, GOLDEN, FOIL).turn(90, "X").move(0, y, z)
    k, rows = 10, []
    for i in range(6):
        rows.append([Vector((math.cos(math.tau * (j + i * 0.8) / k) * 0.068, y + math.sin(math.tau * (j + i * 0.8) / k) * 0.068, z + 0.08 + 0.088 * i)) for j in range(k)])
    p.skin(rows, lambda v, i, j: "#ffffff" if j % 5 < 2 else PINK_, PLASTIC, lay="one")
    p.skin([[Vector((q.x, q.y, q.z)) for q in rows[-1]], [Vector((0, y, rows[-1][0].z + 0.01))] * k], "#ffe9ef", PLASTIC, out=(0, 0, 1), lay="one")
    p.rod([(0, y, z + 0.52), (0.008, y, z + 0.58), (0.0, y, z + 0.63)], 0.013, INK, PAPER, 4)
    for s in (-1, 1):
        p.rod([(s * 0.15, 1.04, HIGH + r1 + 0.03), (s * 0.15, 1.04, HIGH + r1 + 0.44)], 0.018, CHROME, FOIL, 5)
        p.ball(0.066, GILDED, 10, 6, PLASTIC).move(s * 0.15, 1.04, HIGH + r1 + 0.47)
        for f in {f for v in p.last for f in v.link_faces}:
            f.smooth = True
    # what somebody wrote on the bare one
    p.cling("not_at_cake", (APART + 0.18, 2.55, HIGH + 0.9), (0, -1, 0), (1, 0, 0.35), w=2.0, cos=0.1, deep=0.8)
    p.cling("fragile", (APART + 0.8, 1.9, HIGH - 0.05), (0, 1, 0), (0, 0, 1), w=1.15, cos=0.3, deep=0.5)
    a = math.radians(128)
    rosette(p, (-APART + math.cos(a) * (r1 + 0.26), 2.20, HIGH + math.sin(a) * (r1 + 0.26)), (math.cos(a) * 0.80, -0.55, math.sin(a) * 0.85))
    # the eye for the tassel, and glitter that nobody will ever get off again
    p.rod([Vector((-APART - r1 - 0.10 + math.cos(a) * 0.075, 3.84, HIGH + math.sin(a) * 0.075)) for a in (math.tau * i / 9 for i in range(9))], 0.022, GOLDEN, FOIL, 5, closed=True)
    glitter(p, lambda: (lambda a, s, y: (Vector((s * APART + math.cos(a) * (r1 + 0.03), y, HIGH + math.sin(a) * (r1 + 0.03))), Vector((math.cos(a), 0, math.sin(a)))))(r.uniform(0.2, 2.9), r.choice((-1, 1)), r.uniform(0.75, 4.2)), 40)
    return p


def glitter(p, where, n):
    """Specks of foil, each tilted its own way, so that they flash one after the other when it moves."""
    r = p.rng
    m = p.mark()
    for i in range(n):
        v, o = where()
        t = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        t = (t - o * t.dot(o)).normalized()
        b = o.cross(t)
        k = r.uniform(0.020, 0.036)
        n_ = (o + t * r.uniform(-0.5, 0.5) + b * r.uniform(-0.5, 0.5)).normalized()
        f = p._put([p.bm.verts.new(v + o * 0.034 + t * k * x + b * k * y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [lin(r.choice(("#ffd75e", "#ff6fa6", "#7fe6ee", "#fff6d0", "#c79bff")))] * 4, FOIL,
                   [mirror_at(0, 0), mirror_at(1, 0), mirror_at(1, 1), mirror_at(0, 1)], edge=1)
        f.normal_update()
        if f.normal.dot(o) < 0:
            bmesh.ops.reverse_faces(p.bm, faces=[f])
        for l in f.loops:
            l[p.bm.loops.layers.float_vector["custom_normal"]] = n_
    return p.group(m)


def rosette(p, at, out):
    """A prize ribbon, pleated. It is pinned on so that whoever carries the thing can read it."""
    m = p.mark()
    blue, k = "#2f63cf", 20
    for rr, r0, y, c, z in ((0.66, 0.34, 0.0, blue, 0.060), (0.50, 0.26, 0.085, "#fff3da", 0.050)):
        rows = [[Vector((math.cos(math.tau * j / (2 * k)) * q, y + (z if j % 2 else -z * 0.3) * f, math.sin(math.tau * j / (2 * k)) * q)) for j in range(2 * k)] for q, f in ((r0, 0.35), (rr, 1.0))]
        p.skin(rows, lambda v, i, j: c if j % 2 else shade(c, 0.66), PAPER, out=(0, 1, 0))
        if y == 0.0:
            p.skin(rows, shade(c, 0.5), PAPER, out=(0, -1, 0))
    p.lathe([(0.02, 0.335, GILDED, FOIL), (0.14, 0.345), (0.165, 0.31), (0.150, 0.275, "#fff3da", PAPER), (0.166, 0.0)], 18, CREAMY, PAPER)
    disc = list(p.last)
    p.block(circle(0.40, 16), 0.03, "#c9a36b", PAPER, "xz", at=-0.03, bevel=0.0)
    p.rod([(0.0, -0.02, -0.12), (0.0, -0.34, -0.30)], 0.03, CHROME, FOIL, 5)
    for s in (-1, 1):                                        # two tails, notched
        q = [(-0.14, -0.30), (0.14, -0.30), (0.15, -1.12), (0.0, -0.98), (-0.15, -1.12)]
        w = p.mark()
        p.block(q, 0.02, shade(blue, 0.88), PAPER, "xz", at=-0.02, bevel=0.0, worn=blue)
        p.group(w).turn(-19 * s, "Y").move(0.06 * s, 0.0, 0)
    p.cling("forty_one", (0, 0.16, 0), (-1, 0, 0), (0, 0, 1), w=0.56, cos=0.8, onto=disc)
    p.group(m)
    o = Vector(out).normalized()
    up = Vector((0.10, 0.75, 0.66))
    up = (up - o * o.dot(up)).normalized()
    return p.place(Matrix.Translation(Vector(at)) @ Matrix((o.cross(up), o, up)).transposed().to_4x4())


STOCK_RAKE = 42.0
RINGS = (0.98, 1.58)                                         # where the two triggers come out below: that of the left popper, that of the right one


def on_stock(s, t, x=0.0):
    """A place seen from the stock: s back along it, t upwards, from the middle of the coil."""
    a = math.radians(STOCK_RAKE)
    return Vector((x, -s * math.cos(a) - t * math.sin(a), -s * math.sin(a) + t * math.cos(a)))


def coil_end(p, put, x0, s, r=0.30, turns=3, wire=0.052):
    """The end of a peg's steel spring, as one sees it from the side: a few turns close together. put(a, b, x)."""
    rows = []
    prof = []
    for i in range(turns):
        prof += [(x0 + i * wire * 2, r - wire * 0.35), (x0 + (i + 0.5) * wire * 2, r + wire * 0.55)]
    prof += [(x0 + turns * wire * 2, r - wire * 0.2), (x0 + turns * wire * 2, r - wire * 1.9), (x0 + turns * wire, r - wire * 1.9)]
    for x, q in prof:
        rows.append([put(math.cos(math.tau * j / 14) * q, math.sin(math.tau * j / 14) * q, s * x) for j in range(14)])
    p.skin(rows, [shade(NICKEL, 0.55) if i % 2 == 0 and i < turns * 2 else NICKEL for i in range(turns * 2 + 2)] + [INK], FOIL, lay="one", out=(s, 0, 0))
    return p


def pp_stock():
    """Two giant clothes pegs, sawn off in front below, so that the barrels can drop."""
    p = Fine(52)
    coil = 0.33
    seat = lambda a0, a1, n=6: [(math.cos(math.radians(a0 + (a1 - a0) * i / n)) * coil, math.sin(math.radians(a0 + (a1 - a0) * i / n)) * coil) for i in range(n + 1)]
    upper = [(-0.36, 0.05), (-0.44, 0.16), (-0.42, 0.36), (-0.22, 0.50), (0.10, 0.575), (0.16, 0.50), (0.52, 0.50), (0.58, 0.58), (2.4, 0.56), (4.3, 0.47), (4.95, 0.39), (5.08, 0.27), (5.0, 0.19), (3.2, 0.13), (1.3, 0.02), (0.46, 0.012)] + seat(2, 178) 
    lower = [(0.46, -0.012), (1.3, -0.02), (3.2, -0.13), (4.86, -0.19), (4.96, -0.27), (4.84, -0.39), (4.2, -0.47), (2.4, -0.56), (0.58, -0.58), (0.52, -0.50), (0.18, -0.50), (0.10, -0.56), (0.02, -0.54), (0.0, -0.34)] + seat(-84, -4, 4)
    for s in (-1, 1):
        for o, c in ((upper, PEG_WOOD), (lower, shade(PEG_WOOD, 0.93))):
            m = p.mark()
            p.block(o, 0.64, c if s < 0 else shade(c, 0.95), WOOD, "yz", at=0.0, bevel=0.055, worn="#f7e2b8", side=shade(c, 0.97))
            p.group(m)
            for v in p.last:
                v.co = on_stock(v.co.y, v.co.z, -v.co.x + s * 0.355)
        # the steel: its coil is what the barrels turn on, its arms lie in the grooves
        coil_end(p, on_stock, 0.67, s, 0.27)
        for t in (1, -1):
            p.rod([on_stock(0.02, 0.22 * t, s * 0.74), on_stock(0.20, 0.44 * t, s * 0.74), on_stock(0.33, 0.545 * t, s * 0.70), on_stock(0.34, 0.555 * t, s * 0.36), on_stock(0.34, 0.555 * t, s * 0.02)], 0.055, NICKEL, FOIL, 6)
    p.rod([(-0.72, 0, 0), (0.72, 0, 0)], 0.20, "#7d8494", FOIL, 12, ends=False)
    p.rod([(-0.95, 0, 0), (0.95, 0, 0)], 0.10, GOLDEN, FOIL, 10)
    # both pegs are screwed together
    for y in (1.05, 3.9):
        for s in (-1, 1):
            p.screw(on_stock(y, 0.27 if y < 2 else 0.31, s * 0.675), (s, 0, 0), 0.10, CHROME if (y, s) != (3.9, -1) else GOLDEN, slot=40 * s + y * 30)
    for s in (-1, 1):                                        # brass eyes for the strings of the poppers
        q = Vector((s * (APART), SEAT - 0.945, HIGH - 0.50))
        p.rod([(s * 0.64, q.y, q.z - 0.05), (s * 0.80, q.y, q.z)], 0.030, GOLDEN, FOIL, 6)
        p.rod([q + Vector((math.cos(a) * 0.115, math.sin(a) * 0.115, 0)) for a in (math.tau * i / 10 for i in range(10))], 0.030, GOLDEN, FOIL, 5, closed=True)
    # what held the presents together is wound round the place for the hand
    rows, cols, turns = [], [], 7
    for i in range(turns * 2):
        a = 1.92 + 1.95 * ((i + 1) // 2) / turns - (0.012 if i % 2 else 0.0)
        fat = 0.018 if i % 2 else 0.046
        th = float(np.interp(a, [0.58, 2.4, 4.3], [0.58, 0.56, 0.47])) + fat
        ring = rounded([(-0.68 - fat, -th), (0.68 + fat, -th), (0.68 + fat, th), (-0.68 - fat, th)], 0.13, 2)
        rows.append([on_stock(a + 0.12 * (q[0] / 0.7) * (1 if q[1] > 0 else -1) * (0 if i in (0, turns * 2 - 1) else 1), q[1], q[0]) for q in ring])
        cols.append(shade(PINK_, 0.68) if i % 2 else mix(PINK_, "#ffc0d6", 0.18))
    p.skin(rows, cols, DENIM, tile=1.6)
    o = (Vector(on_stock(0, 1)) - Vector(on_stock(0, 0))).normalized()
    b = (Vector(on_stock(1, 0)) - Vector(on_stock(0, 0))).normalized()
    p.cling("candles", on_stock(4.12, 0.5, -0.02), (1, 0, 0), -b, w=1.18, cos=0.7, deep=0.3)
    p.cling("nicks", on_stock(0.95, 0.58, 0.0), (0, -1, 0), (1, 0, 0), w=0.9, cos=0.7, deep=0.3)
    r = p.rng
    glitter(p, lambda: (on_stock(r.uniform(0.6, 1.35), 0.56, r.uniform(-0.62, 0.62)), o), 14)
    # the hook of the latch grips in here
    p.block(rounded([(-0.20, 0.30), (0.16, 0.36), (0.18, 0.74), (-0.14, 0.74)], 0.06, 2), 0.34, NICKEL, TIN, "yz", bevel=0.03, worn="#ffffff")
    return p


def popper_tail(p, col, trim, name):
    """The back of a popper: the brass eye its string comes out of, its neck, and a flat cone in stripes. All of it looks at whoever carries it."""
    n = 28
    p.lathe([(-0.60, 0.0, INK, PLASTIC), (-0.60, 0.06, INK), (-0.60, 0.06, GILDED, FOIL), (-0.63, 0.10), (-0.60, 0.145), (-0.48, 0.15), (-0.48, 0.17, trim, PLASTIC), (-0.41, 0.20), (-0.23, 0.225), (-0.17, 0.34),
             (-0.17, 0.34, CREAMY, PAPER), (-0.04, 0.80, CREAMY), (-0.03, 0.845, GILDED, FOIL), (0.02, 0.885), (0.09, 0.875), (0.105, 0.765)], n, col, PLASTIC)
    ring = lambda y, r: [Vector((math.cos(math.tau * j / n) * r, y, math.sin(math.tau * j / n) * r)) for j in range(n)]
    p.sash(name, [ring(-0.17, 0.34), ring(-0.04, 0.80)], 2, lift=0.006)
    p.rod(curve([(0, -0.56, 0), (0, -0.72, -0.01), (0, -0.87, -0.12), (0, -0.93, -0.32), (0, -0.945, -0.56)], 2), 0.030, CREAMY, PAPER, 5)
    p.lathe([(-0.06, 0.0), (-0.03, 0.055), (0.03, 0.055), (0.06, 0.0)], 7, CREAMY, PAPER).turn(90, "X").move(0, -0.945, -0.57)


def popper(p, col, trim, dots, lid):
    n = 20
    popper_tail(p, col, trim, "fan" + dots[-2:])
    p.lathe([(0.105, 0.765, col), (4.0, 0.765, col), (4.0, 0.765, trim), (4.18, 0.765, trim), (4.18, 0.765, col), (4.62, 0.765, col)], n, col, PLASTIC)
    ring = lambda y, r, k: [Vector((math.cos(math.tau * j / k) * r, y, math.sin(math.tau * j / k) * r)) for j in range(k)]
    p.sash(dots, [ring(0.3, 0.766, n), ring(3.9, 0.766, n)], 2)
    # crepe paper round the mouth
    k = 40
    rows = []
    for i, (y, r, z) in enumerate(((4.48, 0.775, 0.0), (4.62, 0.79, 0.020), (4.84, 0.845, 0.036), (5.02, 0.875, 0.050))):
        rows.append([Vector((math.cos(math.tau * j / k) * (r + (z if j % 2 else -z)), y + (0.03 * math.sin(j * 2.4) if i == 3 else 0), math.sin(math.tau * j / k) * (r + (z if j % 2 else -z)))) for j in range(k)])
    p.skin(rows, lambda v, i, j: (mix(trim, "#ffffff", 0.18 * (i > 1)) if i else shade(trim, 0.7)) if j % 2 else shade(trim, 0.66), PAPER)
    p.skin([rows[3], ring(4.80, 0.735, k)], lambda v, i, j: trim if i == 0 else shade(trim, 0.5), PAPER, out=lambda c: Vector((-c.x, 0.5, -c.z)))
    p.block(circle(0.75, 20), 0.03, "#fff3d8", PAPER, "xz", at=4.80, bevel=0.0, backs=False)
    p.cling(lid, (0, 4.82, 0), (-1, 0, 0), (0, 0, 1), w=1.46, cos=0.8, deep=0.1)
    return p


def pp_popper_a():
    return popper(Fine(53), PINK_, GILDED, "dots_a", "lid_a")


def pp_popper_b():
    return popper(Fine(54), "#2d62c4", "#ff7fa8", "dots_b", "lid_b")


def spent(p, col, trim, dots):
    """Over in a second: burst open, black at the edges, a streamer it forgot."""
    n = 20
    popper_tail(p, col, trim, "fan" + dots[-2:])
    p.lathe([(0.105, 0.765, col), (4.0, 0.765, col), (4.0, 0.765, trim), (4.18, 0.765, trim), (4.18, 0.765, col), (4.40, 0.765, shade(col, 0.45)), (4.46, 0.765, "#2a1d1c")], n, col, PLASTIC)
    ring = lambda y, r, k: [Vector((math.cos(math.tau * j / k) * r, y, math.sin(math.tau * j / k) * r)) for j in range(k)]
    p.sash(dots, [ring(0.3, 0.766, n), ring(3.9, 0.766, n)], 2)
    p.skin([ring(4.46, 0.765, n), ring(4.40, 0.73, n), ring(3.2, 0.72, n), [Vector((0, 3.2, 0))] * n], ["#2a1d1c", "#3a2a26", "#120c10", "#0a070a"], PAPER, out=lambda c: Vector((-c.x, 0.6, -c.z)))
    r = p.rng
    k = 11
    for i in range(k):                                       # the torn paper stands out in petals
        a0, a1 = math.tau * (i + 0.06) / k, math.tau * (i + 0.94) / k
        l, w = r.uniform(0.42, 0.72), r.uniform(-0.12, 0.12)
        am = (a0 + a1) / 2 + w
        out = r.uniform(0.16, 0.52)
        q = [Vector((math.cos(a) * rr, y, math.sin(a) * rr)) for a, y, rr in ((a0, 4.44, 0.76), (a1, 4.44, 0.76), (a1 * 0.7 + am * 0.3, 4.44 + l * 0.55, 0.78 + out * 0.4), (am, 4.44 + l, 0.80 + out), (a0 * 0.7 + am * 0.3, 4.44 + l * 0.55, 0.78 + out * 0.4))]
        c = [mix(trim, "#201513", 0.55), mix(trim, "#201513", 0.55), trim, "#241614", trim]
        o = Vector((math.cos(am), 0, math.sin(am)))
        for d in (1, -1):
            vs = [p.bm.verts.new(v + o * 0.008 * d) for v in q]
            f = p._put(vs, [lin(x if d > 0 else mix(x, "#201513", 0.45)) for x in c], PAPER, [(v.x * 0.1, v.y * 0.1) for v in q], edge=0, smooth=False)
            f.normal_update()
            if f.normal.dot(o) * d < 0:
                bmesh.ops.reverse_faces(p.bm, faces=[f])
    for c, x, a, l, tw in ((GILDED, 0.25, -30, 2.5, 1), ("#ff7fa8", -0.3, -75, 1.7, -1), ("#7fe0e6", 0.05, -120, 1.3, 1)):
        pts = []
        for i in range(27):                                  # a streamer, curled
            t = i / 26
            q = 0.10 + 0.16 * t
            pts.append(Vector((x + math.cos(math.radians(a)) * 1.1 * t ** 1.2 + math.cos(tw * t * 19) * q, 4.0 + 1.0 * t ** 0.6 + math.sin(tw * t * 19) * q * 0.6, -0.35 + 0.35 * math.sin(t * 3) - l * t ** 1.7)))
        w = 0.075
        for d in (1, -1):
            rows = [[v + Vector((0, 0, w)) + Vector((0, 0.004 * d, 0)), v - Vector((0, 0, w)) + Vector((0, 0.004 * d, 0))] for v in pts]
            before = p._begin()
            p.skin(rows, c if d > 0 else shade(c, 0.7), PAPER, closed=False, out=(0, 1, 0))
            if d < 0:
                bmesh.ops.reverse_faces(p.bm, faces=list({f for v in p.last for f in v.link_faces}))
            p._end(before)
    return p


def pp_spent():
    return spent(Fine(55), PINK_, GILDED, "dots_a")


def pp_spent_b():
    return spent(Fine(56), "#2d62c4", "#ff7fa8", "dots_b")


STRING = 0.24


def pp_ring():
    """A trigger: a string that comes out between the pegs, and the brass ring one pulls. It goes straight back from its origin, and a good bit the other way, into
    the wood, so that it can be pulled. The ring stands upright: a finger goes through it from the side."""
    p = Fine(57)
    p.rod([(0.012 * math.sin(i * 1.9), 0.62 - (0.62 + STRING) * i / 7, 0.012 * math.cos(i * 1.9)) for i in range(8)], 0.032, CREAMY, PAPER, 5)
    p.lathe([(-0.07, 0.0), (-0.035, 0.062), (0.035, 0.062), (0.07, 0.0)], 8, CREAMY, PAPER).move(0, -STRING - 0.01, 0)
    p.rod([(0.0, -STRING - 0.29 + math.sin(a) * 0.27, math.cos(a) * 0.27) for a in (math.tau * i / 18 for i in range(18))], 0.050, GOLDEN, FOIL, 6, closed=True)
    return p


def pp_latch():
    """A brass hook that reaches up between the poppers and holds the band of the barrels, with a long tail: the thumb pushes that down, and the barrels drop."""
    p = Fine(58)
    p.block(rounded([(-1.10, -0.32), (-1.00, -0.42), (-0.62, -0.26), (-0.14, -0.10), (0.12, -0.08), (0.24, 0.10), (0.27, 0.46), (0.34, 0.74), (0.56, 0.90), (0.84, 0.90), (0.92, 0.99), (0.82, 1.06), (0.46, 1.04), (0.18, 0.84), (0.09, 0.48),
                     (0.02, 0.18), (-0.20, 0.08), (-0.66, -0.10), (-0.98, -0.23)], [0.05, 0.05, 0.2, 0.1, 0.1, 0.1, 0.2, 0.15, 0.15, 0.05, 0.05, 0.05, 0.2, 0.2, 0.2, 0.15, 0.1, 0.2, 0.05], 2), 0.17, GOLDEN, FOIL, "yz", bevel=0.045, worn="#ffe9a8")
    p.lathe([(-0.02, 0.17), (0.02, 0.19), (0.06, 0.17), (0.075, 0.0)], 14, GOLDEN, FOIL).turn(90, "X").turn(-18, "X").move(0, -1.00, -0.29)
    p.rod([(-0.17, 0, 0.02), (0.17, 0, 0.02)], 0.07, CHROME, FOIL, 8)
    return p


def pp_tassel():
    """It swings from its origin."""
    p = Fine(59)
    red = "#c9314f"
    p.rod(curve([(0.0, 0, 0.0), (-0.055, 0, -0.10), (-0.05, 0, -0.34), (0.0, 0, -0.46), (0.05, 0, -0.34), (0.055, 0, -0.10), (0.0, 0, 0.0)], 2), 0.026, GILDED, PAPER, 5)
    m = p.mark()
    p.lathe([(0.0, 0.0), (0.03, 0.10), (0.12, 0.155), (0.22, 0.13), (0.27, 0.075)], 12, GILDED, KNIT, tile=0.7)
    k, rows = 26, []
    for i, (y, r, z) in enumerate(((0.25, 0.075, 0.0), (0.33, 0.15, 0.012), (0.46, 0.175, 0.016), (0.50, 0.15, 0.010), (0.60, 0.19, 0.020), (1.0, 0.235, 0.026), (1.42, 0.26, 0.030))):
        rows.append([Vector((math.cos(math.tau * j / k) * (r + (z if j % 2 else -z)), y + (0.05 * math.sin(j * 1.7) if i == 6 else 0), math.sin(math.tau * j / k) * (r + (z if j % 2 else -z)))) for j in range(k)])
    p.skin(rows, lambda v, i, j: (mix(red, "#ff9db0", 0.35) if j % 2 else shade(red, 0.62)) if i != 3 else GILDED, KNIT, tile=0.6)
    p.skin([rows[-1], [Vector((0, 1.32, 0))] * k], shade(red, 0.35), KNIT, out=(0, 1, 0))
    p.lathe([(0.44, 0.165), (0.45, 0.195), (0.52, 0.195), (0.53, 0.165)], 12, GILDED, FOIL)
    p.group(m).turn(-90, "X").move(0, 0, -0.40)
    return p


# ======================================================================= RETURN TO SENDER
def rb_stamp():
    """The big stamp, held like a torch: its rubber looks forward."""
    p = Fine(61)
    dark, glow = "#5c2f1c", "#8a4a28"
    # turned from one piece, polished by forty years of hands
    p.lathe([(-2.62, 0.0, glow), (-2.60, 0.24, glow), (-2.50, 0.46, glow), (-2.28, 0.62, dark), (-2.02, 0.66, dark), (-1.78, 0.60, dark), (-1.56, 0.42, dark), (-1.46, 0.36, shade(dark, 0.6)), (-1.36, 0.42, dark), (-1.26, 0.44, dark),
             (-1.16, 0.41, dark), (-0.80, 0.385, glow), (-0.20, 0.42, glow), (0.35, 0.445, glow), (1.08, 0.40, dark), (1.16, 0.45, dark), (1.26, 0.47, dark), (1.36, 0.45, dark), (1.42, 0.41, shade(dark, 0.6))], 22, dark, WOOD, staves=3)
    p.lathe([(1.40, 0.44), (1.41, 0.52), (1.46, 0.55), (1.52, 0.52), (1.56, 0.50), (1.76, 0.50), (1.80, 0.53), (1.86, 0.62), (1.93, 0.64), (1.96, 0.60)], 24, GOLDEN, FOIL)
    p.screw((0, 1.66, 0.50), (0, 0, 1), 0.085, CHROME, slot=60)
    # the block
    w, h = 4.5, 1.92
    p.block(rrect(w, h, 0.16, 0, -h / 2, n=3), 0.86, "#a9683a", WOOD, "xz", at=2.38, bevel=0.10, steps=2, worn="#d49a63", grain=0)
    wood = list(p.last)
    p.cling("rts_label", (0, 1.95, 0), (1, 0, 0), (0, 0, 1), w=4.05, cos=0.8, deep=0.2, onto=wood)
    p.lathe([(1.90, 0.60), (1.962, 0.64), (1.968, 0.70), (1.95, 0.74)], 24, GOLDEN, FOIL)
    # rubber, and what is on it
    p.block(rrect(w - 0.16, h - 0.16, 0.12, 0, -(h - 0.16) / 2, n=3), 0.16, "#7a1d22", PLASTIC, "xz", at=2.87, bevel=0.03, side="#54121a")
    p.block(rrect(w - 0.34, h - 0.34, 0.08, 0, -(h - 0.34) / 2, n=2), 0.10, "#b52a30", PLASTIC, "xz", at=2.98, bevel=0.02, worn="#d8565a", side="#6b141b")
    p.cling("rts_rubber", (0, 3.03, 0), (-1, 0, 0), (0, 0, 1), w=w - 0.40, cos=0.8, deep=0.2)
    # it has been dipped a little too deep, for a long time
    for z in (1, -1):
        for x, n_ in ((-1.15, "ink_a"), (1.15, "ink_b")):
            p.cling(n_, (x, 2.50, z * 0.96), (z, 0, 0), (0, 1, 0), w=2.3, cos=0.3, deep=0.3, onto=wood)
    for x in (1, -1):
        p.cling("ink_a", (x * 2.25, 2.52, 0.0), (0, 0, -x), (0, 1, 0), w=1.95, h=0.6, cos=0.3, deep=0.3, onto=wood)
    p.cling("ink_prints", (-1.05, 1.95, -0.56), (1, 0.0, 0.25), (-0.25, 0, 1), w=0.80, cos=0.5, deep=0.2, onto=wood, lift=0.024)
    p.cling("ink_prints", (0.0, 0.45, 0.42), (0, 1, 0), (-1, 0, 0), w=0.75, cos=0.2, deep=0.4)
    p.cling("nicks", (0, -2.3, 0.6), (1, 0, 0), (0, 1, 0), w=0.8, cos=0.2, deep=0.4)
    return p


def inky(p):
    """The thumb that knows the ink pad."""
    return p.cling("ink_blot", (0.05, 0.42, -0.15), (0, 1, 0), (0.75, 0, -0.65), w=0.55, cos=0.05)


PROPS = [
    ("cuff_r", cuff_r, 1.0), ("palm_r", palm_r, 1.0), ("f1_r", lambda: f1(11), 1.0), ("f2_r", lambda: f2(12), 1.0), ("f3_r", lambda: f3(13), 1.0), ("t1_r", lambda: plaster(t1(14)), 1.0), ("t2_r", lambda: t2(15), 1.0),
    ("cuff_l", cuff_l, 1.0), ("palm_l", palm_l, 1.0), ("f1_l", lambda: f1(21), 1.0), ("f2_l", lambda: f2(22), 1.0), ("f3_l", lambda: f3(23), 1.0), ("t1_l", lambda: t1(24), 1.0), ("t2_l", lambda: inky(t2(25)), 1.0),
    ("st_base", st_base, 1.0), ("st_arm", st_arm, 1.1), ("st_channel", st_channel, 0.8), ("st_strip", st_strip, 0.8), ("st_pusher", st_pusher, 0.8), ("st_spring", st_spring, 0.4), ("st_trigger", st_trigger, 0.8),
    ("st_latch", st_latch, 0.8), ("st_charm", st_charm, 0.8), ("staple", staple, 0.6), ("st_empty", st_empty, 0.5), ("st_box", st_box, 0.7),
    ("pp_stock", pp_stock, 0.9), ("pp_barrels", pp_barrels, 1.0), ("pp_popper_a", pp_popper_a, 0.7), ("pp_popper_b", pp_popper_b, 0.7), ("pp_spent", pp_spent, 0.7), ("pp_spent_b", pp_spent_b, 0.7),
    ("pp_ring", pp_ring, 0.6), ("pp_latch", pp_latch, 0.6), ("pp_tassel", pp_tassel, 0.7), ("rb_stamp", rb_stamp, 0.9),
]

_v = lambda q: [round(float(c), 4) for c in q]
# How the hands hold things. It was found by closing the fingers round the finished pieces until every one of them touches.
#   wrist   where the wrist joint is, in the space of the thing that is held
#   turn    how the palm is turned: degrees about x, then about y, then about z
#   sleeve  the same for the cuff: where the arm comes from
#   curl    every joint of every finger, degrees, more is more closed: a limb is turned about its x by minus that. The thumb has first the angle by which it swings
#           out of the palm (about its z, for the left hand the other way round), then its two joints
# The left hand is the mirror image: x of its knuckles and of its thumb, and the second and third angle of thumb_turn, change their signs.
HOLDS = {
    "stapler.grip_r": {"wrist": [0.278, 0.059, -2.943], "turn": [177.8, 84.3, 152.5], "sleeve": [66, 76.5, 89.2],
     "curl": {"index": [48, 18, 4], "middle": [36, 79.2, 51.4], "ring": [36, 80.9, 54.6], "little": [33, 77.6, 48.3], "thumb": [58, 0, 0]}},
    "stapler.grip_l": {"wrist": [-1.151, 6.078, -2.766], "turn": [176, 6.5, 107.8], "sleeve": [162.7, 7.6, 139.7],
     "curl": {"index": [6, 50, 30], "middle": [15, 54.9, 34.2], "ring": [15, 56.6, 35.2], "little": [12, 53.3, 38.4], "thumb": [58, 6, 6.6]}},
    "stapler.strip_l": {"wrist": [-1.344, -3.918, 0.468], "turn": [2.5, -14.4, -88.4], "sleeve": [11.9, -13.5, -55.4],
     "curl": {"index": [24, 84, 8], "middle": [20, 100, 0], "ring": [24, 72.6, 52.5], "little": [15, 66, 44.1], "thumb": [76, 22, 66]}},
    "stapler.box_l": {"wrist": [-1.245, -0.15, -0.688], "turn": [-174.4, -0.2, 113.4], "sleeve": [156.5, -1.9, 131.2],
     "curl": {"index": [6, 43.3, 67], "middle": [24, 56.5, 41.8], "ring": [27, 59.8, 36.6], "little": [24, 49.9, 59.7], "thumb": [44, 9, 6.6]}},
    "stapler.shut_l": {"wrist": [-1.014, 5.178, 1.517], "turn": [-7.3, -5.4, -48.7], "sleeve": [11.1, -3.8, -37.2],
     "curl": {"index": [45, 31.7, 24.1], "middle": [39, 25.1, 24.1], "ring": [12, 33.3, 25.1], "little": [0, 2, 24.1], "thumb": [-12, 0, 82.5]}},
    "popper.grip_r": {"wrist": [0.821, -3.165, -1.121], "turn": [-85.9, 61.7, -94], "sleeve": [46.7, 73.7, 75.7],
     "curl": {"index": [20, 40, 16], "middle": [21, 71, 48.3], "ring": [24, 72.6, 47.2], "little": [21, 71, 44.1], "thumb": [44, 12, 9.9]}},
    "popper.open_r": {"wrist": [0.95, -2.211, -0.324], "turn": [-74, 61.6, -76.1], "sleeve": [48.9, 67.2, 71.4],
     "curl": {"index": [12, 66, 43], "middle": [24, 72.6, 46.2], "ring": [27, 72.6, 47.2], "little": [21, 71, 50.4], "thumb": [50, -32, 56]}},
    "popper.grip_l": {"wrist": [-0.745, 1.865, -0.696], "turn": [170.6, 8, 95.9], "sleeve": [145.3, 11.2, 121.2],
     "curl": {"index": [12, 28.2, 21.5], "middle": [18, 29.9, 18.3], "ring": [15, 29.9, 17.3], "little": [6, 26.6, 19.4], "thumb": [-12, 0, 0]}},
    "popper.shell_l": {"wrist": [-1.155, 1.412, -0.733], "turn": [-168.7, -18.3, 134.1], "sleeve": [157, -19.5, 141.1],
     "curl": {"index": [0, 20, 22.5], "middle": [15, 38.1, 34.1], "ring": [33, 39.8, 37.2], "little": [39, 43.1, 29.9], "thumb": [2, 0, 0]}},
    "stamp.grip_l": {"wrist": [-1.387, -0.26, -0.612], "turn": [46.8, -2.7, -82.5], "sleeve": [36.4, -32.9, -47.7],
     "curl": {"index": [27, 84.2, 53.5], "middle": [36, 79.2, 51.4], "ring": [27, 74.3, 50.4], "little": [12, 66, 42], "thumb": [58, 48, 82.5]}},
}
RIG = {
    "scale": SCALE,
    # places in the palm's space. thumb_turn is the thumb at rest. len: how long the limbs are; size: the game scales the three limbs of a finger with it
    "hand": {**{k: list(v) for k, v in KNUCKLE.items()}, "thumb": list(THUMB), "thumb_turn": _thumb_turn(), "len": LONG, "size": FINGER},
    "stapler": {
        "hinge": [0, 0, 0], "muzzle": [0, 11.35, -0.02], "eject": [0, 7.0, 0.7],
        "arm_fire": -6.0, "arm_open": 70.0,                    # st_arm about x. The rail (st_channel and what rides on it) goes along when it fires, and stays down when it is opened
        "strip_at": [0, FIRST, RAIL_TOP + 0.135], "strip_len": STICK, "strips": 8,      # the foremost stick; the others lie behind it, strip_len apart
        "pusher_at": [0, FIRST, RAIL_TOP + 0.135], "pusher_long": 0.5,                  # with no staple left; every staple keeps it strip_len / 5 further back
        "spring_at": [0, 0.82, RAIL_TOP + 0.17],               # it is stretched from here to the back of the pusher
        "trigger_at": list(TRIGGER), "trigger_go": -13.0,      # about x
        "latch_at": [0, -0.98, 0.30], "latch_go": 0.13,        # forward, seen from the arm
        "charm_at": _v(on_base(9.45, -0.10, -1.05)),
        "aim": [[0, 3.2, 1.56], [0, 10.35, 1.54]],
        # where it is held before the eye: x, y, z of the hinge, then degrees about z, x, y: move * turn z * turn x * turn y
        "hold": [2.15, 7.2, -3.45, 2.5, 1.5, -4], "sight": [0, 3.6, -1.56, 0, 0, 0],
    },
    "popper": {
        "hinge": [0, 0, 0], "open": -50.0,                     # pp_barrels about x, and with it the poppers, their rings and the tassel's eye
        "muzzles": [[-APART, 5.4, HIGH], [APART, 5.4, HIGH]], "seats": [[-APART, SEAT, HIGH], [APART, SEAT, HIGH]],
        "rings": [_v(on_stock(s, -0.55)) for s in RINGS], "ring_turn": [180 - STOCK_RAKE - 6, 0, 0], "ring_go": [0, -0.02, -0.28], "ring_long": STRING,      # they hang from the stock
        "latch_at": [0, 0.02, 0.74], "latch_go": 15.0,         # about x
        "tassel_at": [-APART - 0.895 - 0.10, 3.84, HIGH - 0.075],
        "aim": [[0, 1.04, HIGH + 1.36], [0, 3.84, HIGH + 1.38]],
        "hold": [2.25, 7.4, -3.9, 3, 1.5, -3], "sight": [0, 4.5, -2.32, 0, 0, 0],
    },
    "stamp": {"plate": [0, 3.03, 0]},
}
for _k, _q in HOLDS.items():
    _w, _n = _k.split(".")
    RIG[_w][_n] = _q
