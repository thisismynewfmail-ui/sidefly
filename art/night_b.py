"""Loading Street, the second half: No. 41, where everything has been ready for a hundred years and nobody came; the roof, where one sees how
big the city is and how thin the thing is one walks on; and the plaza in front of the Dead Letter Office, an opera house for post.

Every chunk is a function that yields small pieces, in the metres of art/night_plan.py. Walls are built facing the audience, from x = 0 to
the right, and then stood up along a line: whole(p).stand(...). What moves is at the end: PROPS, and AMBIENT says where it hangs.
"""
from mathutils.kdtree import KDTree

from night import *
from wheels import spun

use_prints("night_b")

B1 = plan.B1
UP = plan.UP
MUST, MUST2, MUST3 = "#d9a548", "#c48d33", "#9c6a24"          # the hall: mustard, three goes at it
ROSE, ROSE3 = "#cb8088", "#8f4a5e"                            # the party
OAK, OAK2, OAK3 = "#bd8450", "#9a6638", "#6b4327"             # stairs, doors, floors
MAGN = "#ead9b4"                                              # painted wood that was white once
GOLD, GOLD2 = "#dba63c", "#a97722"
MIDN, MIDN2 = "#27336f", "#1b2350"                            # the Office's blue
STONE, STONE2, STONE3 = "#e2cda0", "#cbb184", "#a98f66"       # board painted like stone
PLUM = "#8a4f9c"
RUNNER = "#4fb0a8"                                            # felt on the stairs of No. 41
TEALB = "#2f8c92"
TAR, TAR2 = "#3b3745", "#2b2834"
SLATE = "#2c4148"
FIVE = ("#f3b21d", "#e2566c", "#2fb5a5", "#4a78d0", "#8f5be0")   # party colours: balloons, hats, flags
WARM, CANDLE = "#ffb45a", "#ffc46b"


class Round(Round):
    """In the city a box has no back. In here somebody will walk round it."""

    def box(self, w, d, h, color=KRAFT, mat=CARD, scale=1.0, side=None, top=None, taper=1.0, trim=0.0, bottom=False, back=True):
        before = self._begin()
        super().box(w, d, h, color, mat, scale, side, top, taper, trim, bottom)
        if back:
            x, y, k = w / 2, d / 2, taper
            f = self.bm.faces.new([self.bm.verts.new(q) for q in ((x, y, 0), (-x, y, 0), (-x * k, y * k, h), (x * k, y * k, h))])
            self._paint((f,), shade(color, 0.94), mat, scale)
        return self._end(before)

    def tube(self, *a, mat=CARD, **kw):
        super().tube(*a, mat=mat, **kw)
        if mat == WOOD:                                     # the grain runs along a pole, not round it
            for f in {f for v in self.last for f in v.link_faces}:
                if len(f.verts) == 4:
                    for l in f.loops:
                        u = l[self.uv].uv
                        l[self.uv].uv = (u.y, u.x)
        return self


# --- a few tools of our own ---------------------------------------------------------------------------------------------------------------
def whole(p):
    """Everything in this piece, to be moved as one."""
    p.last, p.glast = list(p.bm.verts), list(p.gm.verts)
    return p


def fresh(seed=1):
    return Round(seed)


def grid(p, xs, zs, pick, y=0.0, scale=1.0, edge=False):
    """One sheet in many colours: stripes, tiles, walls with openings. zs is a list of heights, or gives one for every x.
    pick(x, z, i, j) -> colour, (colour, material) or None for a hole. All of it is one island in the light map."""
    before = p._begin()
    high = zs if callable(zs) else (lambda x: zs)
    vs = {}

    def at(i, j):
        if (i, j) not in vs:
            z = high(xs[i])[j]
            vs[i, j] = p.bm.verts.new((xs[i], y(xs[i], z) if callable(y) else y, z))
        return vs[i, j]
    for i in range(len(xs) - 1):
        a, b = high(xs[i]), high(xs[i + 1])
        for j in range(len(a) - 1):
            if a[j + 1] - a[j] < 1e-4 and b[j + 1] - b[j] < 1e-4:
                continue
            c = pick((xs[i] + xs[i + 1]) / 2, (a[j] + a[j + 1] + b[j] + b[j + 1]) / 4, i, j)
            if c is None:
                continue
            col, mat = c if isinstance(c, tuple) else (c, PAPER)
            q = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
            if a[j + 1] - a[j] < 1e-4:
                q = q[:3]
            elif b[j + 1] - b[j] < 1e-4:
                q = (q[0], q[1], q[3])
            k = scale / METRES.get(mat, 1.0)
            p._face(q, col, mat, [(v.co.x * k, v.co.z * k) for v in q], edge=edge)
    return p._end(before)


def papered(p, xs, zs, name, tile, y=-0.012, skip=None, on=KRAFT):
    """A print repeated all over a wall. tile: metres a print covers. skip(x, z): not here."""
    before = p._begin()
    u0, v0, u1, v1, _ = kit.DECALS[name]
    cut = lambda vals: sorted(set([round(v, 4) for v in vals] + [round(tile * k, 4) for k in range(math.floor(min(vals) / tile), math.ceil(max(vals) / tile) + 1) if min(vals) < tile * k < max(vals)]))
    X, Z = cut(xs), cut(zs)
    vs = {}

    def at(i, j):
        if (i, j) not in vs:
            vs[i, j] = p.bm.verts.new((X[i], y, Z[j]))
        return vs[i, j]
    for i in range(len(X) - 1):
        for j in range(len(Z) - 1):
            mx, mz = (X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
            if skip and skip(mx, mz):
                continue
            bx, bz = math.floor(mx / tile) * tile, math.floor(mz / tile) * tile
            uv = [(u0 + (u1 - u0) * (X[a] - bx) / tile, v0 + (v1 - v0) * (Z[b] - bz) / tile) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            p._face((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)), on, PRINT, uv)
    return p._end(before)


def ribbon(p, path, low, high, color, mat=PAPER, scale=1.0, both=False, closed=False, soft=False, edge=False):
    """A band standing on its edge along a way over the ground: fronts of balconies, folds of cloth, icing. path: (x, y) points, its good side
    looks to the right of the way. low, high: heights, or what a point's share of the way (0 .. 1) gives. color: one, or pick(i)."""
    before = p._begin()
    P = [Vector(q) for q in path]
    n = len(P)
    run = [0.0]
    for a, b in zip(P, P[1:] + ([P[0]] if closed else [])):
        run.append(run[-1] + (b - a).length)
    lo = low if callable(low) else (lambda s: low)
    hi = high if callable(high) else (lambda s: high)
    k = scale / METRES.get(mat, 1.0)
    for flip in ((False, True) if both else (False,)):
        rows = [(p.bm.verts.new((q.x, q.y, lo(run[i] / run[-1]))), p.bm.verts.new((q.x, q.y, hi(run[i] / run[-1])))) for i, q in enumerate(P)]
        for i in range(n if closed else n - 1):
            a, b = rows[i], rows[(i + 1) % n]
            c = color(i) if callable(color) else color
            q, r = [a[0], b[0], b[1], a[1]], [run[i], run[i + 1], run[i + 1], run[i]]
            if flip:
                q, r, c = q[::-1], r[::-1], shade(c, 0.86)
            f = p._face(q, c, mat, [(s * k, v.co.z * k) for v, s in zip(q, r)], edge=edge)
            f.smooth = soft
    return p._end(before)


def carpet(p, pts, w, col, rim, y0=0.0, mat=KNIT, border=0.16):
    """A runner that follows a line in XZ, stairs and all; its good side is up when the line goes to the right. y0: its near edge."""
    before = p._begin()
    ys = [y0, y0 + border, y0 + w - border, y0 + w]
    k = 1.0 / METRES[mat]
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    rows = [[p.bm.verts.new((x, y, z)) for y in ys] for x, z in pts]
    for i in range(len(pts) - 1):
        for j in range(3):
            q = (rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1])
            p._face(q, rim if j != 1 else col, mat, ((run[i] * k, ys[j] * k), (run[i + 1] * k, ys[j] * k), (run[i + 1] * k, ys[j + 1] * k), (run[i] * k, ys[j + 1] * k)))
    return p._end(before)


def bar(p, a, b, w, t, color=OAK, mat=WOOD, back=True, bevel=0.015, y=0.0, over=0.0):
    """A straight board from a to b (XZ), w wide and t thick, its middle at y."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    a, b = a - d * over, b + d * over
    n = Vector((-d.y, d.x)) * w / 2
    p.sheet([tuple(q) for q in (a - n, b - n, b + n, a + n)], color, t=t, mat=mat, bevel=bevel, back=back)
    return p.move(0, y - t / 2, 0)


def reveal(p, x0, x1, z0, z1, d, color, mat=PAPER, sill=False, top=True, arch=0):
    """The inside faces of an opening in a wall: its cheeks, its head and, if one can see it, its sill. The wall's face is y = 0."""
    before = p._begin()
    p._quad((x0, 0, z0), (0, d, 0), (0, 0, z1 - z0), shade(color, 0.92), mat)
    p._quad((x1, d, z0), (0, -d, 0), (0, 0, z1 - z0), shade(color, 0.92), mat)
    if top:
        p._quad((x0, 0, z1), (0, d, 0), (x1 - x0, 0, 0), shade(color, 0.85), mat)
    if sill:
        p._quad((x0, 0, z0), (x1 - x0, 0, 0), (0, d, 0), shade(color, 1.1), mat)
    return p._end(before)


def casing(p, x0, x1, z0, z1, w=0.32, t=0.10, color=MAGN, mat=WOOD, sides=(1, 1, 1, 0), y=0.0):
    """A frame of boards around an opening. sides: left, top, right, bottom."""
    m = p.mark()
    if sides[0]:
        p.sheet(rect(w, z1 - z0, x0 - w / 2, z0), color, t=t, mat=mat, bevel=0.03, turned=True)
    if sides[2]:
        p.sheet(rect(w, z1 - z0, x1 + w / 2, z0), shade(color, 0.97), t=t, mat=mat, bevel=0.03, turned=True)
    if sides[1]:
        p.sheet(rect(x1 - x0 + 2 * w + 0.12, w * 1.15, (x0 + x1) / 2, z1), shade(color, 1.04), t=t * 1.3, mat=mat, bevel=0.03).move(0, -t * 0.3, 0)
    if sides[3]:
        p.sheet(rect(x1 - x0 + 2 * w + 0.2, w * 0.8, (x0 + x1) / 2, z0 - w * 0.8), shade(color, 1.04), t=t * 1.8, mat=mat, bevel=0.03).move(0, -t * 0.8, 0)
    return p.group(m).move(0, y - t, 0)


def planted(p, r, h, color, mat=PAPER, n=10, x=0.0, y=0.0, z=0.0, r2=None, lid=None):
    """Something round and short, whole from all sides one can see: a cup, a post, a tin."""
    return p.tube(r, h, color, n, r2=r2, mat=mat, lid=lid).move(x, y, z)


def hat(p, col, col2, r=0.26, h=0.62, pom=CREAM, n=11):
    """A paper hat, standing on its rim."""
    m = p.mark()
    spun(p, [(r, 0), (r * 0.70, h * 0.30, col, PAPER), (r * 0.40, h * 0.60, col2, PAPER), (0, h, col, PAPER)], n, sharp=80)
    p.ball(r * 0.32, pom, 10, 7, PAPER).move(0, 0, h + 0.01)
    soft(p)
    borrow(p)
    ribbon(p, [(math.cos(math.tau * i / n) * (r + 0.012), math.sin(math.tau * i / n) * (r + 0.012)) for i in range(n)], 0.0, h * 0.14, shade(col2, 1.1), closed=True)
    return p.group(m)


def cord(p, a, b, sag, r=0.022, color="#5d4a3a", n=9, mat=PLASTIC):
    """A string that hangs through."""
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    return p.wire(pts, r, color, mat, k=4)


def along(a, b, sag, t):
    return Vector(a).lerp(Vector(b), t) - Vector((0, 0, sag * 4 * t * (1 - t)))


def bulbs(p, a, b, sag, n, cols=(WARM,), r=0.085, glow=4.0, wire="#3a3036", drop=0.10):
    """A string of bulbs."""
    m = p.mark()
    cord(p, a, b, sag, 0.02, wire, max(6, n))
    for i in range(n):
        q = along(a, b, sag, (i + 0.5) / n)
        pea(p, q.x, q.y, q.z - drop, r, cols[i % len(cols)], glow)
        p.box(0.055, 0.055, 0.10, wire, mat=PLASTIC).move(q.x, q.y, q.z - drop + r * 0.6)
    return p.group(m)


def pea(p, x, y, z, r, color, glow=4.0, power=0.8, n=8, rings=5):
    """One small lamp."""
    m = p.mark()
    ph = p.rng.random()
    p.ball(r, color, n, rings, NEON).move(x, y, z)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
        for l in f.loops:
            l[p.aux].uv = (ph, 0.5)
    if glow:
        p.halo(x, z, r * glow, color, y, power=power, phase=ph)
    return p.group(m)


def bunting(p, a, b, sag, n, cols=FIVE, w=0.42, h=0.55, r=0.02, seed=0):
    """Little flags on a string, printed on both sides."""
    m = p.mark()
    cord(p, a, b, sag, r, CREAM, max(8, n // 2))
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    for i in range(n):
        q = along(a, b, sag, (i + 0.5) / n)
        c = cols[(i + seed) % len(cols)]
        u = d * w / 2
        lean = Vector((d.y, -d.x, 0)) * p.rng.uniform(-0.12, 0.12)
        tri = (q - u, q + u, q - Vector((0, 0, h)) + lean)
        for k, vs in enumerate((tri, tri[::-1])):
            p._face([p.bm.verts.new(v) for v in vs], c if k == 0 else shade(c, 0.8), PAPER, ((0, 0), (0.1, 0), (0.05, 0.1)), edge=False)
    return p.group(m)


def paperchain(p, a, b, sag, cols=FIVE, r=0.17, w=0.10, k=8, seed=0):
    """Rings of coloured paper, one through the other."""
    m = p.mark()
    A, B = Vector(a), Vector(b)
    n = max(3, round((B - A).length * 1.04 / (r * 1.55)))
    for i in range(n):
        q = along(a, b, sag, (i + 0.5) / n)
        e = along(a, b, sag, min((i + 1) / n, 1.0)) - along(a, b, sag, i / n)
        z = p.mark()
        c = cols[(i + seed) % len(cols)]
        ring = [(math.cos(math.tau * j / k) * r, math.sin(math.tau * j / k) * r * 0.82) for j in range(k)]
        ribbon(p, ring, -w / 2, w / 2, c, both=True, closed=True, soft=True, edge=True)
        p.group(z)
        if i % 2 == 0:
            p.turn(90, "X")
        p.turn(-math.degrees(math.atan2(e.z, math.hypot(e.x, e.y))), "Y").turn(math.degrees(math.atan2(e.y, e.x)), "Z").move(q.x, q.y, q.z)
    return p.group(m)


def fluted(p, x0, x1, z, h, d, color=KRAFT, layers=1, top=None, bottom=True, frame=0.06, y=0.0, ends=True):
    """A length of corrugated board lying on its side, flutes to the front: cornices, ledges, plinths. Its front stands at y - d.
    Like Piece.slab, but its frame and its ends take their light from flutes and top: two islands in the light map instead of nine."""
    before = p._begin()
    f = min(frame, h * 0.14)
    e = f * 1.3
    ya, yb = y - d, y
    k = FLUTES / ((h - 2 * f) / layers)
    o, rv = p.rng.random(), p.rng.randint(0, 5) * FLUTES
    out = [p.bm.verts.new(q) for q in ((x0, ya, z), (x1, ya, z), (x1, ya, z + h), (x0, ya, z + h))]
    inn = [p.bm.verts.new(q) for q in ((x0 + e, ya + 0.02, z + f), (x1 - e, ya + 0.02, z + f), (x1 - e, ya + 0.02, z + h - f), (x0 + e, ya + 0.02, z + h - f))]
    w = x1 - x0 - 2 * e
    p._face(inn, CORE, EDGE, ((o, rv), (o + w * k, rv), (o + w * k, rv + layers * FLUTES), (o, rv + layers * FLUTES)))
    for j, c in enumerate((mix(color, CORE, 0.45), mix(color, CORE, 0.6), mix(color, CORE, 0.75), mix(color, CORE, 0.6))):
        q = (j + 1) % 4
        p._paint((p.bm.faces.new((out[j], out[q], inn[q], inn[j])),), c, PAPER, 1.0, "xz", edge=True)
    t = [p.bm.verts.new(q) for q in ((x0, ya, z + h), (x1, ya, z + h), (x1, yb, z + h), (x0, yb, z + h))]
    p._paint((p.bm.faces.new(t),), top or mix(color, CORE, 0.55), WOOD, 0.55)
    if bottom:
        p._quad((x0, yb, z), (x1 - x0, 0, 0), (0, -d, 0), shade(color, 0.86), CARD)
    if ends:
        kk = FLUTES / (h / layers)
        for a, b in ((t[1], t[2]), (t[3], t[0])):
            lo = [p.bm.verts.new((v.co.x, v.co.y, z)) for v in (a, b)]
            p._face((lo[0], lo[1], b, a), CORE, EDGE, ((0, 0), (d * kk, 0), (d * kk, layers * FLUTES), (0, layers * FLUTES)), edge=True)
    return p._end(before)


def under(p, x0, x1, y0, y1, z, color="#1d1822"):
    """Darkness below the gaps of a floor of boards."""
    p.sheet(rect(x1 - x0, y1 - y0, (x0 + x1) / 2, y0), color, t=0, mat=PAPER).lay(0, 0, z - 0.10)
    return borrow(p)


def oval(rx, rz, n=24, x=0.0, z=0.0):
    return [(x + math.cos(math.tau * i / n) * rx, z + math.sin(math.tau * i / n) * rz) for i in range(n)]


def archway(w, h, x=0.0, z=0.0, n=10, flat=1.0):
    """The outline of a round-headed opening, h to its crown."""
    r = w / 2
    return [(x - r, z), (x + r, z)] + [(x + math.cos(math.pi * i / n) * r, z + h - r * flat + math.sin(math.pi * i / n) * r * flat) for i in range(n + 1)]


def words(p, body, size, color, x=0.0, y=0.0, z=0.0, font="SairaStencilOne-Regular", mat=PAPER, res=1, lim=14, deg=0.0, wide=None):
    """Flat letters with only as many corners as one can see. wide: squeeze or stretch the line to this width."""
    m = p.mark()
    p.text(body, size, color, 0, font, 0, 0, 0, res=res, mat=mat)
    for f in [f for f in {f for v in p.last for f in v.link_faces} if f.normal.y > 0.5]:
        p.bm.faces.remove(f)
    p.group(m)
    bmesh.ops.dissolve_limit(p.bm, angle_limit=math.radians(lim), use_dissolve_boundaries=False, verts=p.last, edges=list({e for v in p.last for e in v.link_edges}))
    p.group(m)
    if wide:
        xs = [v.co.x for v in p.last]
        k = wide / (max(xs) - min(xs))
        p.move(-(max(xs) + min(xs)) / 2, 0, 0).size(k, 1, 1)
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def pulse(p, phase=0.137):
    """What was added last glows in its own colour and breathes with the music, instead of burning out to white."""
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            c = l[p.col]
            l[p.col] = (c[0], c[1], c[2], PULSE / 32.0)
            l[p.aux].uv = (phase, 0.5)
    return p


def borrow(p):
    """What was added last has no room of its own in the light map; thrifty() finds somebody who lends it light."""
    for f in {f for v in p.last for f in v.link_faces}:
        if f[p.edge] == 0:
            f[p.edge] = 1
    return p


def thrifty(fn, lim=0.34, reach=2.5, least=0.10):
    """The light map has room for large things. Every loose part smaller than lim borrows the light of the nearest big face of its piece
    (least: how many square metres it has to have): a thread, an edge without a face, runs to it, and the bake lets light walk along edges."""
    def make():
        make.res = res = fn()
        for p in ([res] if isinstance(res, Piece) else res):
            bm = p.bm
            col = bm.loops.layers.float_color["Color"]
            seen, parts = set(), []
            for v in bm.verts:
                if v in seen:
                    continue
                seen.add(v)
                part, todo = [], [v]
                while todo:
                    a = todo.pop()
                    part.append(a)
                    for e in a.link_edges:
                        b = e.other_vert(a)
                        if b not in seen:
                            seen.add(b)
                            todo.append(b)
                parts.append(part)
            small, big = [], []
            for part in parts:
                fs = {f for v in part for f in v.link_faces}
                kinds_ = {round(f.loops[0][col][3] * 32) for f in fs}
                lit_ = [f for f in fs if f[p.edge] == 0]
                size = max(max(v.co[i] for v in part) - min(v.co[i] for v in part) for i in range(3))
                if lit_ and (size >= lim or PRINT in kinds_):
                    if PRINT not in kinds_:
                        big += [v for f in lit_ if f.calc_area() > least for v in f.verts]
                elif PRINT not in kinds_ and any(f[p.edge] < 2 for f in fs):
                    small.append((part, fs))
            if big and small:
                tree = KDTree(len(big))
                for i, v in enumerate(big):
                    tree.insert(v.co, i)
                tree.balance()
                for part, fs in small:
                    c = sum((v.co for v in part), Vector()) / len(part)
                    _, i, far = tree.find(c)
                    if i is None or far > reach:
                        continue
                    for f in fs:
                        if f[p.edge] == 0:
                            f[p.edge] = 1
                    a = min(part, key=lambda v: (v.co - big[i].co).length_squared)
                    if bm.edges.get((a, big[i])) is None:
                        bm.edges.new((a, big[i]))
            yield p
    make.__name__ = fn.__name__
    return make


def soft(p):
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    return p


# =================================================================================================================================
# No. 41, the hall: mustard stripes, wainscot, a family of parcels in oval frames, and a string of flags that knows the way
# =================================================================================================================================
TOP = 12.4                                                    # the ceiling of the whole house


def rise_a(x):
    return UP + max(0.0, min(8.0, -4.0 - x)) * (3.2 - UP) / 8.0


def rise_b(x):
    return 3.2 + max(0.0, min(8.0, x + 12.0)) * (B1 - 3.2) / 8.0


def stripes(p, x0, x1, zs, cuts=(), hole=None):
    """The hall's wallpaper. zs(x) gives its heights, cuts are places where it has to end exactly."""
    kinds_ = ((0.46, MUST), (0.05, MUST3), (0.20, MUST2), (0.05, MUST3))
    xs, cols = [x0], []
    i = 0
    stops = sorted(c for c in cuts if x0 < c < x1) + [x1]
    left = kinds_[0][0]
    while xs[-1] < x1 - 1e-4:
        c = kinds_[i % 4][1]
        to = min(xs[-1] + left, stops[0])
        cols.append(shade(c, 1 + p.rng.uniform(-0.025, 0.025)))
        left -= to - xs[-1]
        xs.append(to)
        if abs(to - stops[0]) < 1e-6:
            stops.pop(0)
        if left < 1e-5:
            i += 1
            left = kinds_[i % 4][0]
        if not stops:
            break
    return grid(p, xs, zs, lambda x, z, i, j: None if hole and hole(x, z) else cols[i])


def wainscot(p, pts, h=1.25, color=OAK2, step=0.95, mat=WOOD):
    """Panelled wood along the foot of a wall, up the stairs with everybody else. pts: (x, height of the floor)."""
    m = p.mark()
    for (x0, a), (x1, b) in zip(pts, pts[1:]):
        if x1 - x0 < 0.05:
            continue
        f = lambda x: a + (b - a) * (x - x0) / (x1 - x0)
        q = lambda u0, u1, v0, v1: [(u0, f(u0) + v0), (u1, f(u1) + v0), (u1, f(u1) + v1), (u0, f(u0) + v1)]
        deep = 0.30 if abs(b - a) > 0.1 else 0.0                      # beside stairs it goes down behind the steps
        p.sheet(q(x0, x1, -deep, h), color, t=0, mat=mat, turned=True).move(0, -0.03, 0)
        p.sheet(q(x0, x1, -0.02 - deep * 0.6, 0.24), shade(color, 0.78), t=0.06, mat=mat, bevel=0.015).move(0, -0.09, 0)
        p.sheet(q(x0, x1, h - 0.03, h + 0.10), shade(color, 1.25), t=0.10, mat=mat, bevel=0.025).move(0, -0.13, 0)
        n = max(1, round((x1 - x0) / step))
        for i in range(n):
            u0, u1 = x0 + (x1 - x0) * (i + 0.11) / n, x0 + (x1 - x0) * (i + 0.89) / n
            p.sheet(q(u0, u1, 0.36, h - 0.14), shade(color, 1.14 + p.rng.uniform(-0.05, 0.05)), t=0.035, mat=mat, bevel=0.032, turned=True).move(0, -0.065, 0)
    return p.group(m)


def stair(p, id, n, color=KRAFT, tread=OAK, runner=None, w=1.9):
    """A flight of corrugated board with wooden treads for a ramp of the plan. The steps lie half above, half below the ramp one really walks on."""
    q = plan.P.solids[id]
    (cx, cy, cz), (sx, sy, h), up = q["at"], q["size"], q["up"]
    run, wide = (sx, sy) if up[1] == "x" else (sy, sx)
    m = p.mark()
    pts = []
    for i in range(n):
        lo, hi = (h * (i - 0.4) / n if i else -0.02), h * (i + 0.6) / n
        a = run * i / n
        k = p.mark()
        d = run / n + 0.06
        fluted(p, -wide / 2, wide / 2, 0, hi - lo, d, color, 1, bottom=False, frame=0.055, y=d, ends=False)
        for f in [f for f in {f for v in p.last for f in v.link_faces} if f.normal.z > 0.9]:
            p.bm.faces.remove(f)
        before = p._begin()                                          # the tread, its nose and a lighter line along it
        c, zz = shade(tread, p.rng.uniform(0.92, 1.08)), hi - lo + 0.02
        V = [[p.bm.verts.new((s * wide / 2, yy, z_)) for s in (-1, 1)] for yy, z_ in ((-0.055, zz - 0.085), (-0.055, zz - 0.014), (-0.041, zz), (0.07, zz), (d, zz))]
        for (q0, q1), cc, ed in zip(zip(V, V[1:]), (shade(tread, 1.22), shade(tread, 1.4), shade(tread, 1.18), c), (True, True, False, False)):
            p._paint((p.bm.faces.new((q0[0], q0[1], q1[1], q1[0])),), cc, WOOD, edge=ed)
        p._end(before)
        p.group(k).turn(-90, "Z").move(a, 0, lo)                  # they climb to the right
        pts += [(a - 0.075, lo + (0.0 if i == 0 else 0.035)), (a - 0.075, hi + 0.035)]
    pts.append((run, h * (n - 0.4) / n + 0.035))
    p.sheet(rect(wide, h * 0.4 / n + 0.02), shade(tread, 1.1), t=0.04, mat=WOOD, bevel=0.0).turn(-90, "Z").move(run - 0.02, 0, h * (n - 0.4) / n)
    if runner:
        carpet(p, pts, w, runner[0], runner[1], -w / 2)
        for i in range(n):                                          # brass rods hold it in the corners
            z = h * (i - 0.4) / n if i else 0.0
            p.stick((run * i / n - 0.10, -w / 2 - 0.10, z + 0.06), (run * i / n - 0.10, w / 2 + 0.10, z + 0.06), 0.022, GOLD, 5, TIN)
            borrow(p)
    p.group(m).move(-run / 2, 0, 0).turn({"+x": 0, "+y": 90, "-x": 180, "-y": -90}[up], "Z")
    return p.move(cx, cy, cz - h / 2)


def banister(p, a, b, h=1.18, step=0.46, color="#dcae6c", rail=OAK2):
    """Ice-lolly sticks with a handrail, from a to b (XZ), whole from both sides."""
    m = p.mark()
    n = max(2, round((b[0] - a[0]) / step))
    for i in range(n):
        x = a[0] + (b[0] - a[0]) * (i + 0.5) / n
        z = a[1] + (b[1] - a[1]) * (i + 0.5) / n
        p.sheet(rrect(0.20, h + 0.12, 0.095, x, z - 0.10, n=2), shade(color, p.rng.uniform(0.86, 1.1)), t=0.07, mat=WOOD, bevel=0.015, back=True, turned=True).move(0, -0.035, 0)
    bar(p, (a[0], a[1] + h * 0.52), (b[0], b[1] + h * 0.52), 0.09, 0.12, shade(color, 0.85), y=-0.02)
    bar(p, (a[0] - 0.05, a[1] + h), (b[0] + 0.05, b[1] + h), 0.15, 0.24, rail, bevel=0.04)
    return p.group(m)


def newel(p, x, y, z, h, cols=None):
    """The post at a corner of the stairs. Each of them has dressed for the evening."""
    m = p.mark()
    p.box(0.30, 0.30, h, OAK3, mat=WOOD)
    p.box(0.38, 0.38, 0.10, OAK2, mat=WOOD, bottom=True).move(0, 0, h)
    spun(p, [(0.10, 0), (0.12, 0.08, OAK, WOOD), (0.20, 0.20, OAK, WOOD), (0.20, 0.32, OAK, WOOD), (0.10, 0.44, OAK, WOOD), (0, 0.46, OAK, WOOD)], 10, 0, 0, h + 0.09)
    if cols:
        k = p.mark()
        hat(p, *cols, r=0.18, h=0.46)
        p.group(k).turn(p.rng.uniform(4, 12), "Y").move(0, 0, h + 0.44)
    return p.group(m).move(x, y, z)


def picture(p, ground, rx=0.56, rz=0.74, gold=GOLD):
    """An oval frame of turned board and what is behind its glass. Its middle is the origin."""
    p.sheet(oval(rx + 0.02, rz + 0.02, 24), ground, t=0, mat=PAPER).move(0, -0.03, 0)
    p.sheet(oval(rx + 0.23, rz + 0.23, 24), gold, t=0.13, mat=WOOD, bevel=0.06, holes=[oval(rx + 0.04, rz + 0.04, 24)]).move(0, -0.13, 0)
    p.sheet(oval(rx + 0.07, rz + 0.07, 24), shade(gold, 1.35), t=0.05, mat=FOIL, bevel=0.02, holes=[oval(rx, rz, 24)]).move(0, -0.155, 0)
    for s in (-1, 1):                                                # a paper leaf on either side of a button
        p.sheet(smooth([(0, 0), (s * 0.18, 0.10), (s * 0.40, 0.06), (s * 0.20, -0.04)], 1)[::s], shade(gold, 1.12), t=0.04, mat=WOOD, bevel=0.012).move(0, -0.17, rz + 0.20)
    p.sheet(circle(0.085, 10, 0, rz + 0.23), shade(gold, 1.3), t=0.06, mat=WOOD, bevel=0.02).move(0, -0.20, 0)
    p.wire([(-0.3, -0.02, rz + 0.12), (0, -0.02, rz + 0.62), (0.3, -0.02, rz + 0.12)], 0.012, "#4a3a2c", PLASTIC, k=3)
    return p


def sitter(p, k):
    """The family. All of them are boxes, and all of them look at whoever comes up the stairs."""
    cut = lambda o, c, t=0.035, y=-0.05, mat=PAPER: p.sheet(o, c, t=t, mat=mat, bevel=min(0.012, t * 0.3)).move(0, y - t, 0)
    if k == 0:                                                       # great-grandfather was a crate
        cut(rrect(0.86, 0.80, 0.03, 0, -0.62), OAK, mat=WOOD)
        for z in (-0.40, -0.14):
            cut(rect(0.88, 0.03, 0, z), OAK3, 0.01, -0.085)
        cut(rrect(0.50, 0.30, 0.03, 0.03, 0.26), "#2b2530", 0.05, -0.06, DENIM)
        cut(rrect(0.74, 0.07, 0.03, 0.03, 0.20), "#2b2530", 0.06, -0.08, DENIM)
        p.eye(-0.17, 0.02, 0.105, -0.085, "#5aa0c8", n=14)
        p.eye(0.19, 0.03, 0.125, -0.085, "#5aa0c8", n=14)
        p.wire([(0.19 + math.cos(a * 0.45) * 0.185, -0.20, 0.03 + math.sin(a * 0.45) * 0.185) for a in range(14)], 0.014, GOLD, TIN, closed=True, k=4)
        cut(smooth([(0, -0.16), (0.30, -0.13), (0.42, -0.24), (0.24, -0.26), (0, -0.22), (-0.24, -0.26), (-0.42, -0.24), (-0.30, -0.13)], 1), "#efe6d2", 0.05, -0.10, KNIT)
    elif k == 1:                                                     # grandmother came with a hat in her
        cut(rrect(0.80, 0.66, 0.10, 0, -0.62), "#e58f9c")
        for x in (-0.28, 0, 0.28):
            cut(rect(0.10, 0.62, x, -0.62), "#f6dcc6", 0.008, -0.085)
        cut(rrect(0.92, 0.17, 0.05, 0, 0.02), "#c4566c", 0.06, -0.05)
        for i in range(7):
            a = math.tau * i / 7
            cut(circle(0.095, 8, 0.22 + math.cos(a) * 0.12, 0.30 + math.sin(a) * 0.12), "#fbe6b0", 0.03, -0.10)
        cut(circle(0.075, 9, 0.22, 0.30), GOLD, 0.05, -0.13)
        p.eye(-0.18, -0.16, 0.10, -0.085, "#8a5ad0", n=14)
        p.eye(0.17, -0.15, 0.115, -0.085, "#8a5ad0", n=14)
        for s in (-1, 1):
            cut(circle(0.075, 10, s * 0.31, -0.34), "#d8455a", 0.01, -0.09)
        cut(smooth([(-0.12, -0.38), (0, -0.33), (0.12, -0.38), (0, -0.47)], 1), "#b3213f", 0.03, -0.09)
    elif k == 2:                                                     # an uncle from the sardines
        cut(rrect(0.88, 0.72, 0.18, 0, -0.66), "#aab2c2", 0.05, mat=TIN)
        cut(rrect(0.70, 0.30, 0.08, 0, -0.56), "#2c62b0", 0.01, -0.10)
        cut(smooth([(-0.24, -0.41), (0.10, -0.33), (0.26, -0.41), (0.10, -0.49)], 1), "#dfe8f2", 0.012, -0.11, FOIL)
        p.strip([(-0.36, 0.08), (-0.12, 0.18), (0.10, 0.40), (0.02, 0.52), (-0.12, 0.44), (-0.06, 0.34)], 0.10, "#c9d0dc", 0.03, TIN, y=-0.16)
        p.eye(-0.17, -0.08, 0.12, -0.10, "#e0902a", n=14)
        p.eye(0.18, -0.09, 0.10, -0.10, "#e0902a", n=14)
    elif k == 3:                                                     # a cousin who was never opened
        cut(rect(0.92, 0.62, 0, -0.60), "#f3e2bd")
        cut([(-0.46, 0.02), (0, -0.34), (0.46, 0.02)], "#e6cf9f", 0.02, -0.08)
        cut(circle(0.075, 12, 0, -0.33), "#b3213f", 0.04, -0.10, PLASTIC)
        p.eye(-0.19, -0.07, 0.105, -0.10, "#2fa37a", n=14)
        p.eye(0.19, -0.07, 0.105, -0.10, "#2fa37a", n=14)
        for s in (-1, 1):
            for j in range(3):
                a = math.radians(90 - s * (18 + 26 * j))
                c = (s * 0.19, -0.07)
                p.wire([(c[0] + math.cos(a) * 0.12, -0.19, c[1] + math.sin(a) * 0.12), (c[0] + math.cos(a) * 0.215, -0.22, c[1] + math.sin(a) * 0.215 + 0.02)], 0.012, INK, PLASTIC, k=3)
        cut(smooth([(-0.09, -0.46), (0, -0.42), (0.09, -0.46), (0, -0.53)], 1), "#d2334f", 0.02, -0.09)
    elif k == 4:                                                     # the twins, matchboxes both
        for s, c in ((-1, "#d9823c"), (1, "#3f8f8a")):
            cut(rrect(0.42, 0.60 + 0.08 * s, 0.02, s * 0.23, -0.62), c)
            cut(rect(0.42, 0.10, s * 0.23, -0.44), "#4a3630", 0.01, -0.085, CORK)
            for d in (-1, 1):
                p.eye(s * 0.23 + d * 0.09, -0.16 + 0.05 * s, 0.072, -0.085, "#4a78d0", n=12)
        cut(smooth([(0.05, 0.02), (0.22, 0.20), (0.40, 0.06), (0.30, 0.10), (0.22, 0.08), (0.14, 0.12)], 1), "#e2566c", 0.02, -0.07)
    return p


def h41_hall():
    """Walls, floor and stairs."""
    r = random.Random(41)
    # --- the south wall, all the way up beside the first flight
    p = fresh(1)
    floor_ = lambda s: rise_a(-1.0 - s)
    stripes(p, 0, 15, lambda s: [floor_(s) + 1.2, TOP], cuts=(3, 11))
    yield whole(p).stand(-1, 64, -16, 64)
    p = fresh(2)
    wainscot(p, [(0, UP), (3, UP), (11, 3.2), (15, 3.2)])
    yield whole(p).stand(-1, 64, -16, 64)
    # --- the wall at the end, where the stairs turn
    p = fresh(3)
    stripes(p, 0, 8, lambda s: [4.4, TOP])
    wainscot(p, [(0, 3.2), (8, 3.2)])
    yield whole(p).stand(-16, 64, -16, 72)
    # --- north: beside the second flight, up to the party's door
    p = fresh(4)
    floor_b = lambda s: rise_b(s - 16.0)
    stripes(p, 0, 15, lambda s: [floor_b(s) + 1.2, 10.4, TOP], cuts=(4, 12, 12.2), hole=lambda x, z: x > 12.2 and z < 10.4)
    yield whole(p).stand(-16, 72, -1, 72)
    p = fresh(5)
    wainscot(p, [(0, 3.2), (4, 3.2), (12, B1)])
    reveal(p, 12.2, 15.2, B1, 10.4, 0.6, MAGN, WOOD)
    casing(p, 12.2, 15.2, B1, 10.4, 0.22, 0.09, sides=(1, 1, 0, 0))
    yield whole(p).stand(-16, 72, -1, 72)
    # --- the front door's side, seen when one turns round on the landing
    p = fresh(6)
    gap = lambda x, z: 4.4 < x < 7.6 and z < 4.6
    stripes(p, 0, 8, lambda s: [UP, 4.6, B1, TOP], cuts=(4, 4.4, 7.6), hole=lambda x, z: gap(x, z) or (x < 4 and z < B1))
    wainscot(p, [(0, B1), (4, B1)])
    casing(p, 4.4, 7.6, UP, 4.6, 0.26, 0.09)
    reveal(p, 4.4, 7.6, UP, 4.6, 1.04, OAK2, WOOD)
    fluted(p, 0, 8, TOP - 0.42, 0.42, 0.3, MUST2)
    yield whole(p).stand(-1.04, 72, -1.04, 64)
    yield from _hall_window()
    # --- under the top landing: hooks for hats and coats
    p = fresh(7)
    stripes(p, 0, 3.0, lambda s: [UP, 5.8])
    wainscot(p, [(0, UP), (3.0, UP)])
    p.sheet(rect(2.62, 0.26, 1.5, 2.78), OAK2, t=0.07, mat=WOOD, bevel=0.02).move(0, -0.07, 0)
    for i in range(6):
        x = 0.36 + i * 0.456
        p.wire([(x, -0.06, 2.96), (x, -0.20, 2.94), (x, -0.25, 3.04)], 0.022, GOLD, TIN, k=5)
        k = p.mark()
        hat(p, FIVE[i % 5], FIVE[(i + 2) % 5], 0.17, 0.44)
        p.group(k).turn(28 + 5 * math.sin(i * 2.1), "X").turn(9 * math.sin(i * 1.7), "Y").move(x, -0.17, 2.86)
    p.printed("hats_card", 1.5, 2.36, 0.52, -0.03, 2, MUST)
    yield whole(p).stand(-4, 68, -1, 68)
    # --- the wall between the flights, and the string board of the upper one
    p = fresh(8)
    lo, hi = (lambda s: rise_a(s - 12.0)), (lambda s: rise_b(s - 12.0) - 0.30)
    stripes(p, 0, 8, lambda s: [min(lo(s) + 1.2, max(lo(s), hi(s))), max(lo(s), hi(s))], cuts=(1.2, 2.2))
    q = [(s, lo(s)) for s in (2.35, 8.0)]
    wainscot(p, [q[0], q[1]])
    p.sheet([(0, lo(0)), (2.35, lo(2.35)), (2.35, hi(2.35) + 0.02), (0, hi(0) + 0.2)], OAK2, t=0, mat=WOOD).move(0, -0.03, 0)
    p.sheet([(-0.1, rise_b(-12.1) - 0.36), (8.0, B1 - 0.36), (8.0, B1 + 0.16), (-0.1, rise_b(-12.1) + 0.16)], OAK3, t=0.42, mat=WOOD, bevel=0.03, back=True).move(0, -0.10, 0)
    for i in range(16):                                         # a row of brads
        u = 0.35 + i * 0.49
        p.sheet(circle(0.045, 6, u, rise_b(u - 12.0) - 0.10), GOLD, t=0.03, mat=TIN, bevel=0.01).move(0, -0.13, 0)
        borrow(p)
    yield whole(p).stand(-12, 67.8, -4, 67.8)
    p = fresh(9)
    banister(p, (-11.7, rise_b(-11.7) + 0.12), (-4.2, rise_b(-4.2) + 0.12))
    yield whole(p).move(0, 68.0, 0)
    # --- the top landing: a floor of board one sees from its edge, and its rail
    p = fresh(11)
    planks(p, -4, -1, 68, 72, B1, "x", 0.8, OAK)
    under(p, -4, -1, 68, 72, B1)
    k = p.mark()
    fluted(p, -4.05, -1, B1 - 0.42, 0.32, 0.12, KRAFT)
    p.sheet(rect(3.05, 0.13, -2.52, B1 - 0.11), OAK3, t=0.18, mat=WOOD, bevel=0.03).move(0, -0.18, 0)
    p.group(k).move(0, 68, 0)
    banister(p, (-3.75, B1 + 0.05), (-1.0, B1 + 0.05), 1.2)
    p.move(0, 68, 0)
    p.sheet(rect(4, 0.5, 2), OAK3, t=0, mat=WOOD).stand(-4, 72, -4, 68, B1 - 0.42)
    yield p
    # --- stairs and floors
    p = fresh(12)
    stair(p, "house.stairs_a", 12, KRAFT, OAK, (RUNNER, GOLD2))
    yield p
    p = fresh(13)
    stair(p, "house.stairs_b", 12, KRAFT, OAK, (RUNNER, GOLD2))
    yield p
    p = fresh(14)
    planks(p, -4, 0, 64, 68, UP, "y", 0.72, OAK2)
    under(p, -4, 0, 64, 68, UP)
    planks(p, -16, -12, 64, 72, 3.2, "x", 0.8, OAK2)
    under(p, -16, -12, 64, 72, 3.2)
    carpet(p, [(1.0, 0), (4.0, 0)], 1.9, RUNNER, GOLD2, -0.95)
    p.turn(180, "Z").move(0, 66, UP + 0.022)
    # the landing's piece of the runner goes round the corner
    k = p.mark()
    carpet(p, [(0, 0), (2.95, 0)], 1.9, RUNNER, GOLD2, -0.95)
    p.turn(180, "Z").move(-12.0, 66, 3.222)
    carpet(p, [(-2.95, 0), (2.95, 0)], 1.9, RUNNER, GOLD2, -0.95)
    p.turn(90, "Z").move(-14.0, 68, 3.234)
    carpet(p, [(0, 0), (2.0, 0)], 1.9, RUNNER, GOLD2, -0.95)
    p.move(-14.0, 70, 3.246)
    p.group(k)
    p.sheet(rrect(1.7, 0.95, 0.08, 0, 0), "#7d6a4a", t=0.05, mat=CORK, bevel=0.02).lay(-1.12, 66, UP + 0.075, 90)
    words(p, "WIPE", 0.44, "#3a2c20", 0, 0, 0, res=0).lay(-1.44, 66.0, UP + 0.09, 90)
    yield p
    # --- posts, each with a hat
    p = fresh(15)
    p.box(0.26, 0.42, 5.6, OAK3, mat=WOOD).move(-4.0, 67.9, UP)              # the corner post carries the landing
    newel(p, -3.80, 67.62, UP, 1.45, (FIVE[3], FIVE[0]))
    newel(p, -12.0, 68.0, 3.2, 1.35, (FIVE[1], FIVE[2]))
    newel(p, -3.95, 68.0, B1, 1.30, (FIVE[4], FIVE[0]))
    yield p
    # --- the ceiling, a long way up
    p = fresh(16)
    for i in range(4):
        p.sheet(rect(3.77, 8.3, -16 + 3.75 * (i + 0.5), -72.15), shade("#d9c39a", 1 + r.uniform(-0.05, 0.05)), t=0.0).hang(0, 0, TOP)
    for x in (-13, -9, -5):
        p.box(0.4, 8.2, 0.34, OAK3, mat=WOOD, bottom=True).move(x, 68, TOP - 0.34)
    for a, b in (((-1, 64), (-16, 64)), ((-16, 64), (-16, 72)), ((-16, 72), (-1, 72))):
        k = p.mark()
        fluted(p, 0, math.hypot(b[0] - a[0], b[1] - a[1]), TOP - 0.42, 0.42, 0.3, MUST2)
        p.group(k).stand(*a, *b)
    yield p
    yield from _hall_things()


def _hall_window():
    """Over the front door a round window of sweet papers: the street in five colours."""
    p = fresh(20)
    c = (6.0, 8.3)
    R = 1.25
    for i in range(10):
        a0, a1 = math.tau * i / 10, math.tau * (i + 1) / 10
        for r0, r1, k in ((0.34, 0.80, 0), (0.80, R, 1)):
            q = [(c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr) for rr, a in ((r0, a0), (r1, a0), (r1, (a0 + a1) / 2), (r1, a1), (r0, a1))]
            p.sheet(q, shade(("#c8606f", "#c98f30", "#2f8c92", "#3f62ad", "#7a4bb8")[(i + 2 * k) % 5], 0.62 + 0.12 * ((i * 7 + k) % 3)), t=0, mat=PULSE).move(0, -0.02, 0)
            pulse(p, 0.21 + 0.07 * ((i + k) % 4))
    p.sheet(circle(0.34, 14, *c), "#b98a3c", t=0, mat=PULSE).move(0, -0.02, 0)
    pulse(p, 0.3)
    p.sheet(circle(R + 0.26, 30, *c), MAGN, t=0.14, mat=WOOD, bevel=0.05, holes=[circle(R - 0.02, 30, *c)]).move(0, -0.14, 0)
    p.sheet(circle(0.40, 16, *c), MAGN, t=0.10, mat=WOOD, bevel=0.02, holes=[circle(0.30, 16, *c)]).move(0, -0.05, 0)
    p.sheet(circle(0.85, 24, *c), MAGN, t=0.08, mat=WOOD, bevel=0.0, holes=[circle(0.76, 24, *c)]).move(0, -0.03, 0)
    for i in range(10):
        a = math.tau * i / 10
        d = Vector((math.cos(a), math.sin(a)))
        bar(p, tuple(Vector(c) + d * 0.36), tuple(Vector(c) + d * (R + 0.02)), 0.07, 0.08, MAGN, back=False, bevel=0.0)
    yield whole(p).stand(-1.04, 72, -1.04, 64)


def _hall_things():
    r = random.Random(7)
    # --- the family on the wall, up the stairs
    for k, x in enumerate((-5.3, -7.05, -8.8, -10.55, -13.2)):
        p = fresh(30 + k)
        picture(p, ("#4a3a5e", "#3c5a55", "#6d4438", "#33456e", "#5d3b52")[k], gold=(GOLD, "#b9863a", GOLD, "#c99a3f", GOLD2)[k])
        sitter(p, k)
        whole(p).size(1.0 if k != 4 else 1.05).turn(r.uniform(-3, 3), "Y")
        yield whole(p).face(0, x, 64.0, rise_a(x) + 2.72)
    p = fresh(36)                                               # and a frame that is still free
    picture(p, "#e8d9b6", 0.50, 0.62, "#b9863a")
    words(p, "you,", 0.30, "#a4908a", 0, -0.04, 0.04, "GochiHand-Regular", res=1)
    words(p, "soon", 0.36, "#a4908a", 0, -0.04, -0.28, "GochiHand-Regular", res=1)
    whole(p).turn(3, "Y")
    yield whole(p).face(0, -15.0, 64.0, 5.9)
    # --- the sign one sees from the front door
    p = fresh(37)
    w, h = 4.1, 2.2
    p.sheet(rrect(w + 0.36, h + 0.36, 0.14, 0, -h / 2 - 0.18), "#8d3a48", t=0.12, bevel=0.04).move(0, -0.12, 0)
    p.printed("party_up", 0, 0, h, -0.14, 0, "#f5e8cb", w=w)
    o = rrect(w + 0.18, h + 0.18, 0.08, 0, -h / 2 - 0.09)
    marquee(p, o, CANDLE, 0.40, 0.062, y=-0.13, glow=4.2)
    p.wire([(-1.5, -0.03, h / 2), (0, -0.03, h / 2 + 0.7), (1.5, -0.03, h / 2)], 0.02, "#4a3a2c", PLASTIC, k=4)
    yield whole(p).turn(-2.0, "Y").face(-90, -15.97, 66.1, 6.35)
    # --- a mirror of tin foil, with a word from the house
    p = fresh(38)
    p.sheet(archway(1.7, 3.3, 0, 0), "#cfd6e2", t=0, mat=FOIL).move(0, -0.04, 0)
    p.sheet(archway(2.06, 3.62, 0, -0.18), GOLD, t=0.12, mat=WOOD, bevel=0.05, holes=[archway(1.66, 3.28, 0, 0.02)]).move(0, -0.12, 0)
    p.sheet(star(0.24, 0.11, 5, 0, 3.62), shade(GOLD, 1.3), t=0.05, mat=FOIL, bevel=0.015).move(0, -0.17, 0)
    p.printed("mirror_note", 0.02, 2.05, 0.86, -0.058, -3, "#cfd6e2")
    yield whole(p).face(-90, -16.0, 69.9, 4.62)
    # --- cards for those who hesitate
    for name, x, up, deg in (("say_came", -10.8, 2.7, 4), ("say_steps", -8.2, 2.75, -5), ("say_cake", -5.6, 2.7, 3)):
        p = fresh(40 + len(name))
        p.sheet(rrect(1.44, 0.62, 0.05, 0, -0.31), "#b98a4c", t=0.04, bevel=0.012).move(0, -0.04, 0)
        p.printed(name, 0, 0, 0.56, -0.055, 0, "#f5e8cb")
        p.sheet(circle(0.05, 7, 0, 0.25), "#d9322b", t=0.05, mat=PLASTIC, bevel=0.015).move(0, -0.10, 0)
        yield whole(p).turn(deg, "Y").face(180, x, 72.0, rise_b(x) + up)
    # --- pencils in the umbrella stand
    p = fresh(47)
    planted(p, 0.24, 0.78, "#9aa4b6", TIN, 14, r2=0.27, lid="#2a2632")
    for z in (0.10, 0.62):
        p.tube(0.285, 0.05, GOLD, 14, mat=TIN, open_=True).move(0, 0, z)
    for i, c in enumerate(("#d9a02a", "#3f62ad", "#c8453a", "#2f8c6a", "#d9a02a")):
        a = i * 1.3
        q = Vector((math.cos(a) * 0.13, math.sin(a) * 0.13, 0.30))
        e = q + Vector((math.cos(a) * 0.10, math.sin(a) * 0.10, 1.02 + 0.12 * (i % 3)))
        p.stick(q, e, 0.036, c, 6, PLASTIC)
        borrow(p)
        p.stick(e, e + (e - q).normalized() * 0.13, 0.036, "#e6c48e", 6, WOOD, r2=0.004)
        borrow(p)
    yield whole(p).move(-1.38, 67.60, UP)
    # --- the flags that lead the way, and a few bulbs with them
    p = fresh(48)
    way = [(-1.15, 65.6, 5.35), (-6.0, 64.35, 6.9), (-11.2, 64.35, 8.5), (-15.65, 64.7, 9.3), (-15.7, 71.4, 9.7), (-10.5, 71.7, 9.9), (-4.2, 71.7, 11.4)]
    for i, (a, b) in enumerate(zip(way, way[1:])):
        bunting(p, a, b, 0.35, max(5, round((Vector(b) - Vector(a)).length / 0.62)), seed=i)
    bulbs(p, (-1.1, 67.2, 5.45), (-11.8, 67.95, 7.9), 0.55, 9, (CANDLE, "#ff9a6a", CANDLE, "#ffd58a"))
    bulbs(p, (-11.8, 67.95, 7.9), (-1.1, 68.3, 11.2), 0.7, 9, (CANDLE, "#ff9a6a", CANDLE, "#ffd58a"))
    yield p


# =================================================================================================================================
# No. 41, upstairs: a birthday party nobody came to
# =================================================================================================================================
PX0, PX1, PY0, PY1 = -18.0, -1.04, 72.6, 87.6                # the inside of the room
TX, TY, TZ = -9.2, 80.0, B1 + 1.35                             # the middle of the table's top
SKYL = (-14.4, -10.0, 74.6, 77.6)                              # a roof light: through it the big lamp looks in, the only one who came


def panels(p, x0, x1, h=1.3, color=ROSE3, step=1.12):
    wainscot(p, [(x0, B1), (x1, B1)], h, color, step, PAPER)
    return p


def rosewall(p, w, hole=None, xs=(), zs=(), low=B1 + 1.25):
    """Rose paper with a damask of letters, hats and balloons."""
    X, Z = sorted(set([0.0, w] + list(xs))), sorted(set([low, 11.95] + list(zs)))
    grid(p, X, Z, lambda x, z, i, j: None if hole and hole(x, z) else ROSE)
    papered(p, X, Z, "wall_rose", 2.1, -0.011, hole, ROSE)
    return p


def h41_party():
    """The room itself."""
    # --- west: the view, the hearth, the letter flap
    win, fire, nook, flap = (0.75, 3.55, B1 + 1.0, 11.3), (4.9, 7.1, B1, B1 + 1.95), (4.55, 7.45, B1 + 2.95, B1 + 5.05), (11.0, 12.6, B1 + 1.7, B1 + 2.6)
    inside = lambda x, z: any(a < x < b and c < z < d for a, b, c, d in (win, fire, nook, flap))
    p = fresh(50)
    rosewall(p, 15, inside, [v for q in (win, fire, nook, flap) for v in q[:2]], [v for q in (win, nook, flap) for v in q[2:] if v > B1 + 1.25] + [B1 + 1.95])
    grid(p, [flap[0] - 0.4, flap[0], flap[1], flap[1] + 0.4], [B1 + 1.2, B1 + 1.3], lambda x, z, i, j: ROSE)
    for a, b in ((0, win[0] - 0.25), (win[0] - 0.25, win[1] + 0.25), (win[1] + 0.25, 4.0), (8.0, 15)):
        if b - a > 0.3:
            panels(p, a, b, 0.98 if a == win[0] - 0.25 else 1.3)
    yield whole(p).stand(PX0, PY0, PX0, PY1)
    yield from _view(win)
    yield from _hearth(fire, nook)
    yield from _flap(flap)
    # --- south, beside the door one comes in by
    p = fresh(51)
    d = lambda x, z: x < 2.76 and z < 10.4
    rosewall(p, 17, d, (2.76,), (10.4,))
    panels(p, 3.05, 13.18)                                       # somebody small has cut a door into the skirting
    panels(p, 14.02, 17)
    p.sheet(rect(0.84, 1.40, 13.6, B1), ROSE3, t=0.05, mat=PAPER, bevel=0.02, holes=[archway(0.64, 0.57, 13.6, B1 + 0.05, 8)]).move(0, -0.08, 0)
    reveal(p, -0.24, 2.76, B1, 10.4, 0.1, MAGN, WOOD)
    casing(p, -0.24, 2.76, B1, 10.4, 0.25, 0.09, sides=(0, 1, 1, 0))
    yield whole(p).stand(PX1, PY0, PX0, PY0)
    # --- north, the balcony's door
    p = fresh(52)
    d = lambda x, z: 10.6 < x < 14.2 and z < 10.6
    rosewall(p, 17, d, (10.6, 14.2), (10.6,))
    panels(p, 0, 10.35)
    panels(p, 14.45, 17)
    reveal(p, 10.6, 14.2, B1, 10.6, 0.8, MAGN, WOOD)
    casing(p, 10.6, 14.2, B1, 10.6, 0.25, 0.09, sides=(1, 1, 1, 0))
    yield whole(p).stand(PX0, PY1, PX1, PY1)
    # --- east, towards the street
    p = fresh(53)
    rosewall(p, 15)
    panels(p, 0, 15)
    yield whole(p).stand(PX1, PY1, PX1, PY0)
    # --- cornice and picture rail
    p = fresh(54)
    for a, b in (((PX0, PY0), (PX0, PY1)), ((PX0, PY1), (PX1, PY1)), ((PX1, PY1), (PX1, PY0)), ((PX1, PY0), (PX0, PY0))):
        k = p.mark()
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        fluted(p, 0, L, TOP - 0.44, 0.44, 0.32, "#d9a9a0", top=ROSE)
        p.sheet(rect(L, 0.10, L / 2, TOP - 0.62), MAGN, t=0.09, mat=WOOD, bevel=0.03).move(0, -0.09, 0)
        p.group(k).stand(*a, *b)
    yield p
    # --- the floor: honey-coloured boards, and a round rug under the table
    p = fresh(55)
    planks(p, PX0, PX1, PY0 - 0.6, PY1, B1, "x", 0.94, "#d29c62", tones=0.12)
    under(p, PX0, PX1, PY0 - 0.6, PY1 + 0.8, B1)
    planks(p, -7.4, -3.8, PY1, PY1 + 0.8, B1, "x", 0.8, OAK2)                 # the balcony door's threshold
    yield p
    p = fresh(56)
    rim = oval(5.9, 3.35, 40)
    for k, (s, c) in enumerate(((1.0, PLUM), (0.955, GOLD2), (0.92, "#8a4a78"), (0.80, PLUM), (0.77, "#d08a7a"))):
        p.sheet([(x * s, z * s) for x, z in rim], c, t=0.0, mat=KNIT).lay(0, 0, 0.012 + 0.009 * k)
    for i in range(0, 80):                                       # its fringe
        a = math.tau * (i + 0.5) / 80
        u, v = Vector((math.cos(a) * 5.88, math.sin(a) * 3.33, 0.011)), Vector((math.cos(a) * 6.12, math.sin(a) * 3.55, 0.011))
        t = Vector((-(v - u).y, (v - u).x, 0)).normalized() * 0.06
        p._face([p.bm.verts.new(q) for q in (u - t, v - t, v + t, u + t)], CREAM, KNIT, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
    yield whole(p).move(TX, TY, B1)
    p = fresh(57)                                                # confetti that somebody has tried out
    for x, y, d in ((-4.6, 76.2, 0), (-16.3, 77.0, 90), (-6.2, 84.2, 180), (-14.4, 83.6, 40)):
        p.printed("confetti", 0, 0, 2.3, 0, 0, OAK)
        p.lay(x, y, B1 + 0.016, d)
    yield p
    # --- the ceiling, with a hole for the lamp
    p = fresh(58)
    x0, x1, y0, y1 = SKYL
    cut = lambda a, b, c, d, k: p.sheet(rect(b - a, d - c, (a + b) / 2, -d), shade("#e2c7ae", k), t=0).hang(0, 0, TOP)
    cut(PX0 - 0.3, x0, PY0 - 0.3, PY1 + 0.3, 0.98)
    cut(x1, -5.6, PY0 - 0.3, PY1 + 0.3, 1.0)
    cut(-5.6, PX1 + 0.3, PY0 - 0.3, PY1 + 0.3, 0.96)
    cut(x0, x1, PY0 - 0.3, y0, 1.02)
    cut(x0, x1, y1, PY1 + 0.3, 1.02)
    for x in (x0 - 0.2, x1 + 0.2, -5.6):                          # beams
        p.box(0.34, PY1 - PY0, 0.32, OAK3, mat=WOOD, bottom=True).move(x, (PY0 + PY1) / 2, TOP - 0.32)
    for y in (y0 - 0.15, y1 + 0.15):
        p.box(x1 - x0, 0.30, 0.26, OAK3, mat=WOOD, bottom=True).move((x0 + x1) / 2, y, TOP - 0.26)
    for (ax, ay), (bx, by) in (((x0, y0), (x0, y1)), ((x1, y1), (x1, y0)), ((x0, y1), (x1, y1)), ((x1, y0), (x0, y0))):     # its shaft
        p.sheet(rect(math.hypot(bx - ax, by - ay), 1.0, math.hypot(bx - ax, by - ay) / 2), MAGN, t=0, mat=WOOD).stand(ax, ay, bx, by, TOP - 0.05)
    for i in range(1, 4):
        p.box(0.09, y1 - y0, 0.12, MAGN, mat=WOOD, bottom=True).move(x0 + (x1 - x0) * i / 4, (y0 + y1) / 2, TOP + 0.62)
    p.box(x1 - x0, 0.09, 0.12, MAGN, mat=WOOD, bottom=True).move((x0 + x1) / 2, (y0 + y1) / 2, TOP + 0.60)
    yield p
    yield from _table()
    yield from _piano()
    yield from _party_things()


def _view(win):
    """The window is a box with a lamp in it: roofs cut from paper, one behind the other. One sees it is not the city. One looks anyway."""
    x0, x1, z0, z1 = win
    w, h = x1 - x0, z1 - z0
    p = fresh(60)
    reveal(p, x0, x1, z0, z1, 0.86, "#3a3a7a", sill=True)
    dusk = ("#ff9a6e", "#f07f7a", "#c9628c", "#8c4f9c", "#58439a", "#37357f", "#262a66")
    grid(p, [x0, x1], [z0 + h * (k / 7) ** 0.9 for k in range(8)], lambda x, z, i, j: dusk[j], y=0.85)
    r = random.Random(3)
    for i in range(16):
        x, z = r.uniform(x0 + 0.15, x1 - 0.15), z0 + h * r.uniform(0.62, 0.97)
        p.decal(star(r.uniform(0.03, 0.06), 0.018, 4, x, z), "#ffeec2", FOIL, y=0.84)
    c = (x0 + w * 0.68, z0 + h * 0.74)                              # her portrait, by somebody who only knew her from afar
    p.sheet(circle(0.40, 22, *c), "#f7e8c2", t=0.03, mat=PAPER, bevel=0.01).move(0, 0.72, 0)
    for s in (-1, 1):
        p.wire([(c[0] + s * 0.14 + 0.07 * math.cos(a), 0.70, c[1] + 0.04 - 0.05 * math.sin(a)) for a in (0.2, 0.9, 1.57, 2.24, 2.94)], 0.012, INK, PLASTIC, k=3)
    p.wire([(c[0] + 0.12 * math.cos(a), 0.70, c[1] - 0.10 - 0.07 * math.sin(a)) for a in (0.3, 1.0, 1.57, 2.14, 2.84)], 0.012, INK, PLASTIC, k=3)
    p.cable((c[0], 0.74, z1), (c[0], 0.74, c[1] + 0.40), 0, 0.012, GOLD, 1)
    for row, (y, c, top) in enumerate(((0.62, "#7a4a94", 0.56), (0.42, "#4b3a7c", 0.42), (0.22, "#2a2a5c", 0.30))):
        x = x0 - 0.05
        o = [(x, z0)]
        while x < x1 + 0.05:
            ww = r.uniform(0.28, 0.6)
            zz = z0 + h * top * r.uniform(0.55, 1.0)
            kind = r.random()
            e = min(x + ww, x1 + 0.05)
            if kind < 0.4:
                o += [(x, zz), (e, zz)]
            elif kind < 0.7:
                o += [(x, zz - 0.12), ((x + e) / 2, zz + 0.14), (e, zz - 0.12)]
            else:
                o += [(x, zz), (x + ww * 0.3, zz), (x + ww * 0.3, zz + 0.14), (min(x + ww * 0.6, e), zz + 0.14), (min(x + ww * 0.6, e), zz), (e, zz)]
            for _ in range(3 if row else 1):
                wx, wz = r.uniform(x + 0.05, max(x + 0.06, e - 0.12)), z0 + (zz - z0) * r.uniform(0.35, 0.82)
                p.decal(rect(0.075, 0.10, wx + 0.04, wz), r.choice(("#ffb84a", "#ffcf7a", "#ff9a5a")), PULSE, y=y - 0.012)
                pulse(p, r.random())
            x += ww
        o += [(x1 + 0.05, z0)]
        o = [q for i, q in enumerate(o) if i == 0 or math.hypot(q[0] - o[i - 1][0], q[1] - o[i - 1][1]) > 1e-3]
        p.sheet(o[::-1], c, t=0.02, mat=PAPER, bevel=0.0).move(0, y, 0)
    casing(p, x0, x1, z0, z1, 0.24, 0.10, MAGN, sides=(1, 1, 1, 1))
    for u in (1 / 3, 2 / 3):
        p.sheet(rect(0.07, h, x0 + w * u, z0), MAGN, t=0.07, mat=WOOD, bevel=0.015).move(0, 0.02, 0)
    p.sheet(rect(w, 0.07, (x0 + x1) / 2, z0 + h * 0.66), MAGN, t=0.07, mat=WOOD, bevel=0.015).move(0, 0.01, 0)
    # curtains, tied back, and what they hang on
    bar(p, (x0 - 0.55, z1 + 0.42), (x1 + 0.55, z1 + 0.42), 0.07, 0.07, GOLD, TIN, y=-0.22)
    for s, xa in ((1, x0 - 0.45), (-1, x1 + 0.45)):
        _curtain(p, xa, z0 - 0.75, z1 + 0.42, s, 1.05, "#3f6a86")
        p.ball(0.10, GOLD, 9, 6, TIN).move(xa - s * 0.12, -0.22, z1 + 0.42)
    yield whole(p).stand(PX0, PY0, PX0, PY1)


def _curtain(p, x, z0, z1, s, w, color, mat=KNIT, rows=7, folds=5, y=-0.10, tie=0.42):
    """Half a curtain, gathered by a cord at a share of its height. x: its outer edge, s: which way it goes from there."""
    before = p._begin()
    n = folds * 5
    k = 1.0 / METRES[mat]
    V = []
    for j in range(rows + 1):
        t = j / rows                                                  # 0 above, 1 below
        z = z1 + (z0 - z1) * t
        q = math.exp(-((t - (1 - tie)) / 0.16) ** 2)
        ww = w * (1.0 - 0.62 * q - 0.18 * (t > 1 - tie) * (1 - q))
        V.append([p.bm.verts.new((x + s * ww * i / n, y - 0.055 * (1 - 0.5 * q) * math.cos(math.tau * folds * i / n) - 0.03 * q, z)) for i in range(n + 1)])
    for j in range(rows):
        for i in range(n):
            q = [V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]]
            uv = [(i / n * w * 1.3 * k, -j / rows * (z1 - z0) * k), (i / n * w * 1.3 * k, -(j + 1) / rows * (z1 - z0) * k), ((i + 1) / n * w * 1.3 * k, -(j + 1) / rows * (z1 - z0) * k), ((i + 1) / n * w * 1.3 * k, -j / rows * (z1 - z0) * k)]
            if s < 0:
                q, uv = q[::-1], uv[::-1]
            f = p._face(q, color, mat, uv)
            f.smooth = True
    zt = z0 + (z1 - z0) * tie
    p.wire([(x - s * 0.05, y + 0.06, zt + 0.10), (x + s * w * 0.18, y - 0.11, zt), (x + s * w * 0.42, y - 0.02, zt + 0.04)], 0.035, GOLD, KNIT, k=5)
    return p._end(before)


def _hearth(fire, nook):
    """The fireplace: painted board, two rolls for columns, a paper fire. On it a clock that stopped when the guests should have come."""
    x0, x1, z0, z1 = fire
    cx = (x0 + x1) / 2
    p = fresh(61)
    soot = "#2a2028"
    reveal(p, x0, x1, z0, z1, 0.8, "#6d4038", CORK)
    grid(p, [x0, x1], [z0, z0 + 0.9, z1], lambda x, z, i, j: (("#5a3230", CORK), (soot, CORK))[j], y=0.8)
    p._quad((x0, 0.0, z0 + 0.012), (x1 - x0, 0, 0), (0, 0.8, 0), "#4a3a3a", CORK)
    # bricks of matchboxes around the mouth
    r = random.Random(8)
    brick = lambda x, z, w, h: p.sheet(rrect(w - 0.03, h - 0.03, 0.02, x, z, n=1), shade(r.choice(("#b8604a", "#c97a52", "#a8503f", "#d08c5c")), r.uniform(0.9, 1.08)), t=0.07, bevel=0.015, mat=PAPER).move(0, -0.07, 0)
    for j in range(9):
        z = z0 + 0.235 * j
        off = 0.0 if j % 2 else 0.14
        for s in (-1, 1):
            a = x0 if s < 0 else x1
            brick(a + s * (0.14 + off / 2), z, 0.28 + off, 0.235)
            brick(a + s * (0.42 + off / 2 - 0.0 + 0.07), z, 0.28 - off + 0.14, 0.235)
    for i in range(9):
        brick(x0 + (x1 - x0) * (i + 0.5) / 9, z1 + 0.0, (x1 - x0) / 9, 0.42)
    # rolls of board on both sides, a plinth, a lintel
    for s in (-1, 1):
        x = cx + s * 1.80
        p.sheet(rect(0.44, 2.30, x, z0), "#e6d3aa", t=0.10, bevel=0.03).move(0, -0.10, 0)
        for k in range(3):
            p.sheet(rrect(0.075, 1.50, 0.035, x - 0.12 + 0.12 * k, z0 + 0.42, n=2), "#c9ab74", t=0.05, bevel=0.02, mat=PAPER).move(0, -0.14, 0)
        p.sheet(rect(0.52, 0.30, x, z0), "#d9c291", t=0.15, bevel=0.03, mat=PAPER).move(0, -0.15, 0)
        p.sheet(rect(0.52, 0.16, x, z0 + 2.02), "#d9c291", t=0.15, bevel=0.03, mat=PAPER).move(0, -0.15, 0)
    p.sheet(rect(4.05, 0.40, cx, z0 + 2.30), "#e6d3aa", t=0.13, bevel=0.03).move(0, -0.13, 0)
    for i in range(7):
        p.sheet(circle(0.085, 12, cx - 1.5 + 0.5 * i, z0 + 2.50), FIVE[i % 5], t=0.05, mat=PLASTIC, bevel=0.02).move(0, -0.18, 0)
        borrow(p)
    fluted(p, cx - 2.12, cx + 2.12, z0 + 2.70, 0.13, 0.20, "#caa56a")
    p.box(4.36, 0.24, 0.07, OAK2, mat=WOOD, bottom=True).move(cx, -0.10, z0 + 2.83)
    # the niche above it: slate with tonight's figures, the clock before it, candles
    a0, a1, b0, b1 = nook
    reveal(p, a0, a1, b0, b1, 0.55, "#a06a6a", sill=True)
    p.sheet(rect(a1 - a0, b1 - b0, (a0 + a1) / 2, b0), SLATE, t=0, mat=PAPER).move(0, 0.55, 0)
    p.printed("guests", (a0 + a1) / 2 + 0.08, b0 + 1.12, 1.62, 0.535, 0, SLATE)
    casing(p, a0, a1, b0, b1, 0.20, 0.09, "#e6d3aa", CARD, sides=(1, 1, 1, 0))
    yield whole(p).stand(PX0, PY0, PX0, PY1)
    p = fresh(62)
    zc = b0
    m = p.mark()                                                     # the clock: a round of cheese with hands
    p.tube(0.36, 0.30, OAK2, 20, mat=WOOD, axis="Y").move(0, 0, 0.50)
    p.sheet(circle(0.36, 22, 0, 0.50), GOLD, t=0.05, mat=TIN, bevel=0.02, holes=[circle(0.29, 22, 0, 0.50)]).move(0, -0.35, 0)
    p.sheet(circle(0.30, 20, 0, 0.50), "#f5e8cb", t=0, mat=PAPER).move(0, -0.315, 0)
    for i in range(12):
        a = math.tau * i / 12
        p.decal(shift(rect(0.02 if i % 3 else 0.035, 0.05), math.sin(a) * 0.225, 0.50 + math.cos(a) * 0.225, 1, -math.degrees(a)), INK, y=-0.325)
    for a, l, w in ((210, 0.14, 0.035), (0, 0.21, 0.022)):
        d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a))))
        bar(p, (0, 0.50), (d.x * l, 0.50 + d.y * l), w, 0.012, INK, PAPER, back=False, bevel=0, y=-0.34)
    p.sheet([(-0.44, 0), (0.44, 0), (0.30, 0.16), (-0.30, 0.16)], OAK3, t=0.34, mat=WOOD, bevel=0.03).move(0, -0.33, 0)
    p.group(m).move(4.95, 0.42, zc)
    for x, y, h, c in ((5.62, 0.36, 0.34, "#e8d3c0"), (7.0, 0.30, 0.52, "#c9506a"), (7.22, 0.40, 0.30, "#e8d3c0"), (5.45, 0.22, 0.20, "#c9506a")):
        planted(p, 0.13, 0.05, GOLD, TIN, 10, x, y, zc, r2=0.15)
        planted(p, 0.055, h, c, PLASTIC, 8, x, y, zc + 0.05)
        p.stick((x, y, zc + h + 0.05), (x, y, zc + h + 0.11), 0.008, INK, 3, PLASTIC)
        borrow(p)
    yield whole(p).stand(PX0, PY0, PX0, PY1)
    # what burns: rolled letters on a grate, paper flames that are props
    p = fresh(63)
    for i in range(6):
        p.stick((cx - 0.62 + 0.25 * i, 0.30, z0 + 0.02), (cx - 0.62 + 0.25 * i, 0.62, z0 + 0.20), 0.018, IRON, 4, TIN)
    for (a, ya, za), (b, yb, zb), c in (((-0.72, 0.42, 0.24), (0.70, 0.50, 0.26), "#d9c29a"), ((-0.60, 0.62, 0.27), (0.62, 0.34, 0.31), "#cbb189"), ((-0.42, 0.36, 0.44), (0.52, 0.56, 0.46), "#e6d3b0")):
        p.stick((cx + a, ya, z0 + za), (cx + b, yb, z0 + zb), 0.10, c, 9, PAPER)
        p.sheet(circle(0.10, 9), shade(c, 0.8), t=0, mat=PAPER).move(cx + a, ya, z0 + za)
    for k in range(5):
        p.ball(0.06 + 0.02 * (k % 2), "#ff7a2a", 6, 4, NEON).move(cx - 0.45 + 0.22 * k, 0.45 + 0.08 * (k % 2), z0 + 0.10)
        pulse(p, 0.137 + 0.11 * k)
    pts = [(cx - 1.20 + 0.10 * i, -0.02 - 0.16 * math.sin(math.pi * i / 24)) for i in range(25)]
    for z in (0.06, 0.62):                                           # a guard of brass wire
        p.wire([(x, y, z0 + z) for x, y in pts], 0.022, GOLD, TIN, k=4)
    for i in range(0, 25, 2):
        p.stick((pts[i][0], pts[i][1], z0 + 0.02), (pts[i][0], pts[i][1], z0 + 0.72), 0.013, GOLD, 4, TIN)
        borrow(p)
    yield whole(p).stand(PX0, PY0, PX0, PY1)


def _flap(flap):
    """The letter flap. Its frame has been polished every day."""
    x0, x1, z0, z1 = flap
    cx = (x0 + x1) / 2
    p = fresh(64)
    reveal(p, x0, x1, z0, z1, 0.9, "#1c1620", sill=True)
    p.sheet(rect(x1 - x0, z1 - z0, cx, z0), "#0d0a10", t=0).move(0, 0.9, 0)
    p.sheet(rrect(2.36, 1.62, 0.16, cx, z0 - 0.34), GOLD, t=0.10, mat=TIN, bevel=0.04, holes=[rect(x1 - x0 + 0.02, z1 - z0 + 0.02, cx, z0 - 0.01)]).move(0, -0.10, 0)
    p.sheet(rrect(2.52, 1.78, 0.2, cx, z0 - 0.42), OAK3, t=0.06, mat=WOOD, bevel=0.02, holes=[rect(x1 - x0 + 0.1, z1 - z0 + 0.1, cx, z0 - 0.05)]).move(0, -0.05, 0)
    p.printed("letters_plate", cx, z0 - 0.17, 0.25, -0.112, 0, GOLD)
    for s in (-1, 1):
        for z in (z0 - 0.2, z1 + 0.14):
            p.bolt(cx + s * 1.04, z, 0.045, -0.10, "#e9c777")
            borrow(p)
    # above it: who is meant
    p.sheet([(-1.0, 0), (0.98, 0.03), (1.02, 0.56), (-0.98, 0.52)], "#f0dfb8", t=0.05, bevel=0.015).turn(-2, "Y").move(cx, -0.05, z1 + 0.62)
    words(p, "answers here", 0.40, "#b3213f", cx, -0.065, z1 + 0.79, "GochiHand-Regular", res=2, deg=-2)
    # below: a tray for the flood, a calendar
    p.printed("no_post", cx + 1.75, z0 + 0.42, 0.86, -0.045, 3, ROSE)
    p.sheet(rrect(0.70, 0.86, 0.02, cx + 1.75, z0 - 0.01), "#cbb48a", t=0.03, mat=PAPER, bevel=0.0).move(0, -0.03, 0)
    ribbon(p, [(cx - 0.95, 0.0), (cx - 0.95, -0.19), (cx + 0.95, -0.19), (cx + 0.95, 0.0)], z0 - 0.98, z0 - 0.66, "#a98247", WOOD, both=True)
    p._quad((cx - 0.95, -0.19, z0 - 0.94), (1.9, 0, 0), (0, 0.19, 0), "#c9a468", WOOD)
    for i, a in enumerate((8, -14)):                                # two of the house's own, to make it look used
        p.sheet(rect(0.52, 0.34, cx - 0.4 + 0.75 * i, z0 - 0.86), ("#f3e6cc", "#e3c2bb")[i], t=0.02, mat=PAPER, bevel=0).turn(a, "Y", (cx - 0.4 + 0.75 * i, 0, z0 - 0.7)).move(0, -0.10 - 0.03 * i, 0)
    yield whole(p).stand(PX0, PY0, PX0, PY1)


def _table():
    """Laid for twenty. Every chair has a hat on, every place a name on it, and all of the names are guesses."""
    hx, hy = 4.0, 0.86                                              # half of the top; the chairs stand inside the plan's box
    p = fresh(70)
    top = rrect(2 * hx, 2 * hy, 0.10, 0, -hy, n=3)
    p.sheet(top, WHITE, t=0, mat=TARTAN, scale=1.3).lay(0, 0, 0)
    path = [(x, z) for x, z in rrect(2 * hx, 2 * hy, 0.12, 0, -hy, n=3)]
    fine = []
    for a, b in zip(path, path[1:] + path[:1]):
        k = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.17))
        fine += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    before = p._begin()
    n = len(fine)
    rows = []
    for j, (out, z) in enumerate(((0.0, 0.0), (0.02, -0.06), (0.05, -0.55), (0.09, -1.33))):
        o = offset(fine, out)
        rows.append([p.bm.verts.new((q[0] * (1 + 0.0), q[1], z)) for q in o])
        if j > 1:
            for i, v in enumerate(rows[-1]):
                nx = Vector((o[i][0] - fine[i][0], o[i][1] - fine[i][1], 0)).normalized()
                v.co += nx * 0.055 * (j - 1) * 0.6 * math.sin(i * 1.25) - nx * 0.02
    k = 1.3 / METRES[TARTAN]
    for j in range(3):
        for i in range(n):
            q = (rows[j + 1][i], rows[j + 1][(i + 1) % n], rows[j][(i + 1) % n], rows[j][i])
            f = p._face(q, WHITE, TARTAN, [(u * 0.17 * k, v.co.z * k) for v, u in zip(q, (i, i + 1, i + 1, i))])
            f.smooth = True
    p._end(before)
    p.sheet(rect(2 * hx + 0.3, 0.50, 0, -0.25), "#f3e6cc", t=0, mat=PAPER).lay(0, 0, 0.012)       # a paper runner
    yield whole(p).move(TX, TY, TZ)
    r = random.Random(12)
    seats = [(-3.52 + 0.88 * i, s) for i in range(9) for s in (-1, 1)] + [(-hx - 0.02, 0), (hx + 0.02, 0)]
    for k, (x, s) in enumerate(seats):
        p = fresh(700 + k)
        yaw = 0 if s < 0 else 180
        end = s == 0
        # --- the chair, pushed in: only what is not under the cloth
        c = (OAK, "#5f8f8c", "#b5554f", "#c99a3f", "#6a6aa8")[(k * 3) % 5] if k % 4 else OAK
        for d in (-0.27, 0.27):
            p.sheet(rrect(0.10, 1.98, 0.045, d, 0, n=2), c, t=0.09, mat=WOOD, bevel=0.02, back=True, turned=True)
        for z, hh in ((1.18, 0.20), (1.50, 0.20)):
            p.sheet(rrect(0.50, hh, 0.05, 0, z, n=2), shade(c, 1.12), t=0.04, mat=WOOD, bevel=0.012, back=True).move(0, 0.025, 0)
        p.sheet(rrect(0.70, 0.13, 0.05, 0, 1.84, n=2), shade(c, 0.9), t=0.10, mat=WOOD, bevel=0.02, back=True).move(0, -0.005, 0)
        p.box(0.62, 0.40, 0.08, shade(c, 0.85), mat=WOOD, bottom=True).move(0, 0.27, 0.78)
        m = p.mark()
        hat(p, FIVE[(k * 2 + 1) % 5], FIVE[(k * 2 + 3) % 5], 0.215, 0.56)
        p.group(m).turn(r.uniform(-14, 14), "Y").turn(r.uniform(-8, 8), "X").move(r.uniform(-0.05, 0.05), 0.05, 1.95)
        whole(p)
        if end:
            p.turn(-90 if x < 0 else 90, "Z").move(TX + x * 1.0 - (0.10 if x < 0 else -0.10) * 0, TY, B1)
        else:
            p.turn(yaw, "Z").move(TX + x, TY + s * 1.28, B1)
        # --- the place: plate, cup with a straw, a card
        ox, oy = (TX + x, TY + s * 0.56) if not end else (TX + (hx - 0.40) * (-1 if x < 0 else 1), TY)
        turn = yaw if not end else (-90 if x < 0 else 90)
        m = p.mark()
        col = FIVE[(k + 2) % 5]
        spun(p, [(0.15, 0.0), (0.235, 0.028, shade(col, 0.9), PAPER), (0.225, 0.034, shade(col, 1.2), PAPER), (0.155, 0.012, col, PAPER), (0, 0.010, "#f8f0dc", PAPER)], 14, sharp=30)
        p.sheet([(-0.13, -0.09), (0.13, -0.09), (0.0, 0.14)], FIVE[(k + 4) % 5], t=0, mat=PAPER).lay(0.0, 0.0, 0.030, 20 * (k % 5))
        planted(p, 0.058, 0.17, FIVE[(k + 1) % 5], PAPER, 8, 0.27, 0.20, 0, r2=0.074, lid="#5a3040")
        p.wire([(0.27, 0.20, 0.03), (0.29, 0.20, 0.26), (0.36, 0.20, 0.31)], 0.010, CREAM, PLASTIC, k=4)
        borrow(p)
        p.printed("place_%d" % (4 if k == 18 else (k * 7) % 4), 0, 0, 0.115, -0.004, 0, "#f8f0dc")
        p.turn(-20, "X").move(-0.02, 0.30, 0.066)
        p.group(m).turn(turn, "Z").move(ox, oy, TZ)
        yield p
    # --- down the middle: crackers, bottles of fizz, a bowl, and the cake
    p = fresh(71)
    for i, x in enumerate((-3.0, -2.15, -1.35, 1.45, 2.3, 3.05)):
        m = p.mark()
        c = FIVE[(i * 2) % 5]
        spun(p, [(0.075, 0), (0.03, 0.08, c, FOIL), (0.055, 0.12, c, FOIL), (0.055, 0.40, shade(c, 1.15), FOIL), (0.03, 0.44, c, FOIL), (0.075, 0.52, c, FOIL)], 8, sharp=60)
        p.group(m).turn(90, "Y").move(-0.26, 0, 0.075).turn((-24, 14, 35, -12, 28, -30)[i], "Z").move(TX + x, TY + (0.08, -0.10, 0.05, -0.05, 0.1, -0.06)[i], TZ)
    for x, y, c in ((-2.55, 0.12, "#2f8f6a"), (-0.98, -0.02, "#a8522c"), (2.68, -0.08, "#2f8f6a"), (1.02, 0.10, "#5a6ab8")):
        spun(p, [(0.075, 0), (0.08, 0.30, c, PLASTIC), (0.035, 0.42, c, PLASTIC), (0.030, 0.54, shade(c, 1.2), PLASTIC), (0.040, 0.545, GOLD, TIN), (0.040, 0.58, GOLD, TIN), (0, 0.58, GOLD, TIN)], 9, TX + x, TY + y, TZ, sharp=40)
        p.tube(0.083, 0.13, CREAM, 9, mat=PAPER, open_=True).move(TX + x, TY + y, TZ + 0.09)
        borrow(p)
    yield p
    yield cake()
    # --- the present's stool, at the head of the table
    p = fresh(72)
    x0, x1, y0, y1, z0, _ = solid("house.stool")
    k = p.mark()
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.stick((sx * 0.72, sy * 0.72, 0), (sx * 0.52, sy * 0.52, 0.86), 0.075, OAK3, 6, WOOD, r2=0.095)
    for z, d in ((0.34, 0.64),):
        for a, b in (((-d, -d), (d, -d)), ((d, -d), (d, d)), ((d, d), (-d, d)), ((-d, d), (-d, -d))):
            p.stick((*a, z), (*b, z), 0.045, OAK2, 5, WOOD)
    p.sheet(rrect(1.58, 1.58, 0.30, 0, -0.79, n=4), OAK2, t=0.10, mat=WOOD, bevel=0.03, back=True).lay(0, 0, 0.94)
    spun(p, [(0.66, 0), (0.75, 0.03, "#4a78a0", KNIT), (0.72, 0.09, "#4a78a0", KNIT), (0, 0.075, "#5a88b0", KNIT)], 20, 0, 0, 0.935, sharp=50)
    p.group(k).move((x0 + x1) / 2, (y0 + y1) / 2, z0)
    yield p


def cake():
    """Three tiers of corrugated board with icing. Nobody knows how old anybody is, so the candle asks."""
    p = fresh(73)
    z = 0.0
    p.sheet(scallop(0.80, 18, 0.05, per=4), "#f6ead0", t=0.02, mat=PAPER, bevel=0).lay(0, 0, 0.026)
    for k, (R, h, c, ice) in enumerate(((0.68, 0.46, "#c98a4a", "#f6e3e0"), (0.50, 0.38, "#b5723a", "#f2c3c0"), (0.31, 0.30, "#c98a4a", "#f8efd8"))):
        n = 28 - 4 * k
        way = [(math.cos(math.tau * i / n) * R, -math.sin(math.tau * i / n) * R) for i in range(n)][::-1]
        ribbon(p, way, z + 0.03, z + h, lambda i: CORE, EDGE, scale=1.0, closed=True)
        p.sheet(scallop(R + 0.03, 12 - 2 * k, 0.035, per=4), ice, t=0.06, mat=PLASTIC, bevel=0.025).lay(0, 0, z + h + 0.055)
        drip = lambda s, kk=k, hh=h: hh * (0.42 + 0.22 * math.sin(s * math.tau * (9 - 2 * kk)) + 0.16 * math.sin(s * math.tau * (14 - 3 * kk) + 1.0))
        m2 = 48 - 8 * k
        ribbon(p, [(math.cos(math.tau * i / m2) * (R + 0.022), math.sin(math.tau * i / m2) * (R + 0.022)) for i in range(m2)], lambda s, zz=z, hh=h, d=drip: zz + hh - d(s), z + h + 0.04, ice, PLASTIC, closed=True, soft=True)
        for i in range(10 - 2 * k):                                                  # buttons and beads on the rim
            a = math.tau * (i + 0.5 * k) / (10 - 2 * k)
            p.ball(0.045, FIVE[i % 5], 7, 5, PLASTIC).move(math.cos(a) * (R - 0.07), math.sin(a) * (R - 0.07), z + h + 0.085)
            borrow(p)
        z += h + 0.03
    m = p.mark()
    p.text("?", 0.62, "#d8455a", t=0.09, font="Shrikhand-Regular", res=3, mat=PLASTIC, edge_col="#f4a8b0")
    p.group(m).move(0, 0.045, z + 0.04)
    p.stick((0.02, 0, z + 0.47), (0.02, 0, z + 0.55), 0.008, INK, 3, PLASTIC)
    for i in range(6):
        a = math.tau * (i + 0.25) / 6
        x, y = math.cos(a) * 0.40, math.sin(a) * 0.40
        c = FIVE[i % 5]
        spun(p, [(0.022, 0), (0.022, 0.09, c, PLASTIC), (0.022, 0.18, CREAM, PLASTIC), (0.022, 0.27, c, PLASTIC), (0, 0.27, CREAM, PLASTIC)], 6, x, y, 0.94, sharp=60)
        borrow(p)
    # a card, leaning on it
    p.sheet(rrect(0.40, 0.26, 0.02), "#f8f0dc", t=0.012, mat=PAPER, bevel=0, back=True).turn(-14, "X").move(0.0, -0.86, 0.03)
    words(p, "still warm (-ish)", 0.075, INK, 0, -0.012, 0.11, "GochiHand-Regular", res=1).turn(-14, "X").move(0, -0.862, 0.03)
    return whole(p).move(TX, TY, TZ + 0.012)


CAKE_FLAMES = [(TX + math.cos(math.tau * (i + 0.25) / 6) * 0.40, TY + math.sin(math.tau * (i + 0.25) / 6) * 0.40, TZ + 0.012 + 0.94 + 0.27) for i in range(6)] + [(TX + 0.02, TY, TZ + 0.012 + 1.23 + 0.55)]


def _piano():
    """An upright piano out of a crate. Its keys are lolly sticks, it plays one tune, for one finger."""
    x0, x1, y0, _, z0, _ = solid("house.piano")
    w = x1 - x0
    p = fresh(75)
    body = "#7a3f3a"
    # the back half, up to its lid
    p.box(w, 1.05, 2.18, body, mat=WOOD, side=shade(body, 0.8)).move(0, 1.25, 0)
    p.box(w + 0.12, 1.20, 0.12, shade(body, 0.75), mat=WOOD, bottom=True, top=shade(body, 1.1)).move(0, 1.20, 2.18)
    p.sheet(rrect(w - 0.36, 0.86, 0.04, 0, 1.24), shade(body, 1.25), t=0.05, mat=WOOD, bevel=0.03).move(0, 0.675, 0)
    for s in (-1, 1):
        p.sheet(rrect(0.95, 0.60, 0.03, s * 1.15, 1.37), shade(body, 0.85), t=0.03, mat=WOOD, bevel=0.02).move(0, 0.65, 0)
        p.sheet(star(0.20, 0.09, 6, s * 1.15, 1.67), GOLD, t=0.03, mat=TIN, bevel=0.01).move(0, 0.62, 0)
        # candle arms
        p.wire([(s * 0.55, 0.66, 1.62), (s * 0.55, 0.42, 1.56), (s * 0.55, 0.36, 1.70)], 0.022, GOLD, TIN, k=5)
        planted(p, 0.09, 0.03, GOLD, TIN, 9, s * 0.55, 0.36, 1.70)
        planted(p, 0.04, 0.26, CREAM, PLASTIC, 7, s * 0.55, 0.36, 1.73)
    p.sheet(rrect(w - 0.36, 0.84, 0.04, 0, 0.14), shade(body, 1.12), t=0.05, mat=WOOD, bevel=0.03).move(0, 0.70, 0)
    p.printed("this_way_up", 1.45, 0.56, 0.62, 0.685, 180, body)
    p.printed("fragile", -0.9, 0.56, 0.30, 0.685, -3, body)
    # the shelf with the keys
    for s in (-1, 1):
        p.box(0.16, 0.78, 0.36, shade(body, 0.9), mat=WOOD, bottom=True).move(s * (w / 2 - 0.08), 0.41, 0.94)
        p.stick((s * (w / 2 - 0.12), 0.14, 0), (s * (w / 2 - 0.12), 0.14, 0.94), 0.05, shade(body, 0.8), 7, WOOD, r2=0.085)
    p.box(w, 0.80, 0.14, shade(body, 0.8), mat=WOOD, bottom=True).move(0, 0.42, 0.90)
    n = 28
    kw = (w - 0.40) / n
    for i in range(n):
        x = -(w - 0.40) / 2 + kw * (i + 0.5)
        dip = 0.035 if i in (9, 13) else 0.0
        p.sheet(rrect(kw - 0.012, 0.52, 0.03, 0, 0, n=2), shade("#f0e2c2", p.rng.uniform(0.88, 1.03)), t=0.05, mat=WOOD, bevel=0.012, turned=True).lay(x, 0.07, 1.115 - dip)
        if i % 7 in (0, 1, 3, 4, 5):
            p.box(kw * 0.50, 0.32, 0.055, "#2a2230", mat=WOOD, top="#4a3f4c").move(x + kw / 2, 0.44, 1.112)
    p.box(w - 0.36, 0.05, 0.10, shade(body, 0.8), mat=WOOD).move(0, 0.64, 1.10)
    # music, on a rest
    p.sheet(rect(1.2, 0.05, 0, 1.20), GOLD, t=0.10, mat=TIN, bevel=0.01).move(0, 0.56, 0)
    p.sheet(rect(0.82, 0.60), "#f8f0dc", t=0.01, mat=PAPER, bevel=0).turn(-10, "X").move(0.05, 0.56, 1.25)
    p.printed("notes", 0, 0.30, 0.58, -0.014, 0, "#f8f0dc").turn(-10, "X").move(0.05, 0.56, 1.25)
    yield whole(p).move((x0 + x1) / 2, y0, z0)
    # on top of it the gramophone, whose record goes round without anybody
    p = fresh(76)
    p.box(0.95, 0.80, 0.30, OAK2, mat=WOOD, side=OAK3, top=OAK)
    p.box(1.05, 0.90, 0.06, OAK3, mat=WOOD, bottom=True).move(0, 0, 0)
    p.printed("post_horn" if "post_horn" in kit.DECALS else "disc_a", 0, 0.17, 0.20, -0.412, 0, OAK2)
    p.stick((0.47, 0, 0.16), (0.62, 0, 0.16), 0.018, STEEL, 5, TIN)
    p.stick((0.62, 0, 0.16), (0.62, -0.16, 0.10), 0.018, STEEL, 5, TIN)
    tail = [(0.34, 0.26, 0.30), (0.36, 0.30, 0.62), (0.22, 0.30, 0.86), (0.02, 0.22, 0.92)]
    p.wire(tail, 0.045, GOLD, TIN, k=7, r2=0.075)
    m = p.mark()                                                   # the horn: a paper flower
    k = 12
    prof = [(0.07, 0.0), (0.12, 0.22), (0.24, 0.46), (0.46, 0.66), (0.72, 0.78)]
    before = p._begin()
    rows = [[p.bm.verts.new((math.cos(math.tau * i / k) * q * (1.0 if i % 2 else 0.90 + 0.1 * (j < 2)), math.sin(math.tau * i / k) * q * (1.0 if i % 2 else 0.90 + 0.1 * (j < 2)), z)) for i in range(k)] for j, (q, z) in enumerate(prof)]
    for flip in (0, 1):
        if flip:
            rows = [[p.bm.verts.new(v.co) for v in row] for row in rows]
        for j in range(len(rows) - 1):
            for i in range(k):
                q = [rows[j][i], rows[j][(i + 1) % k], rows[j + 1][(i + 1) % k], rows[j + 1][i]]
                c = ("#c8506a", "#e58f7c")[i % 2] if flip else ("#a83e58", "#c4706a")[i % 2]
                p._face(q[::-1] if flip else q, c, PAPER, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
    p._end(before)
    p.group(m).turn(-62, "X").turn(24, "Z").move(0.02, 0.20, 0.92)
    p.stick((0.24, 0.20, 0.40), (-0.10, 0.02, 0.40), 0.018, STEEL, 5, TIN)        # the arm
    p.box(0.07, 0.07, 0.06, STEEL, mat=TIN, bottom=True).move(-0.10, 0.02, 0.36)
    yield whole(p).turn(8, "Z").move(-11.7, 86.95, B1 + 2.30)


RECORD_AT = [-11.72, 86.93, B1 + 2.645]


def _other_party():
    """In the skirting board of the south wall, by the window: some guests did come. Nobody has noticed yet."""
    p = fresh(95)
    w, h, d = 0.62, 0.56, 0.62
    o = archway(w, h, 0, 0.02, 8)
    p.sheet(offset(o, 0.055), GOLD2, t=0.03, mat=WOOD, bevel=0.01, holes=[o]).move(0, -0.165, 0)
    before = p._begin()                                          # a room lined with a stamp and a bit of tartan
    rows = [(p.bm.verts.new((u, -0.15, v)), p.bm.verts.new((u, d - 0.15, v))) for u, v in o[1:] + [o[0]]]
    for a, b in zip(rows, rows[1:]):
        p._face((a[0], b[0], b[1], a[1]), "#c98a5a", PAPER, ((0, 0), (0, 0.1), (0.1, 0.1), (0.1, 0)))
    p._end(before)
    p.sheet(o, "#d9a27a", t=0, mat=PAPER).move(0, d - 0.15, 0)
    p.printed("st_house", 0.02, 0.32, 0.26, d - 0.165, 3, CREAM)
    p._quad((-w / 2, -0.15, 0.022), (w, 0, 0), (0, d, 0), WHITE, TARTAN, 2.2)
    bunting(p, (-0.27, 0.05, 0.46), (0.27, 0.05, 0.46), 0.05, 7, w=0.055, h=0.07, r=0.004)
    pea(p, 0.0, 0.10, 0.47, 0.022, "#ffc070", 5, n=7, rings=4)
    planted(p, 0.10, 0.05, "#f3e6cc", PAPER, 10, 0.0, 0.10, 0.022, r2=0.13)                                  # a bottle cap for a table
    p.sheet([(-0.07, 0), (0.07, 0), (0.07, 0.07), (-0.07, 0.07)], "#c98a4a", t=0.06, mat=PAPER, bevel=0.004, back=True).move(0.0, 0.07, 0.074)       # the missing slice
    p.box(0.15, 0.07, 0.022, "#f2c3c0", mat=PLASTIC).move(0.0, 0.10, 0.144)
    p.stick((0, 0.10, 0.165), (0, 0.10, 0.215), 0.006, "#4a78d0", 5, PLASTIC)
    for x, y, c, e, k in ((-0.17, 0.06, "#8f98ab", "#e0902a", 0), (0.175, 0.08, "#b5554f", "#5aa0c8", 1), (0.04, 0.27, "#6a5ab8", "#2fa37a", 2)):
        planted(p, 0.052, 0.13, c, TIN, 9, x, y, 0.022, r2=0.042)                                              # thimbles, in their best hats
        for s in (-1, 1):
            p.eye(x + s * 0.026, 0.108, 0.021, y - 0.046, e, n=9)
        q = p.mark()
        hat(p, FIVE[k], FIVE[k + 2], 0.038, 0.09, n=7)
        p.group(q).turn((-9, 11, 3)[k], "Y").move(x, y, 0.150)
    yield whole(p).face(0, PX1 - 13.6, PY0, B1)


def _party_things():
    # --- the banner, and an afterthought
    p = fresh(80)
    a, b, sag = Vector((-16.6, 78.6, 11.9)), Vector((-3.4, 84.0, 11.75)), 0.45
    say = "HAPPY BIRTHDAY"
    cord(p, a, b, sag, 0.02, CREAM, 14)
    d = (b - a).normalized()
    yaw = math.degrees(math.atan2(d.y, d.x))
    for i, ch in enumerate(say):
        if ch == " ":
            continue
        t = (i + 0.8) / (len(say) + 0.6)
        q = along(a, b, sag, t)
        k = p.mark()
        col = FIVE[i % 5]
        p.sheet([(-0.40, 0.04), (0.40, 0.04), (0.42, -0.90), (0, -1.12), (-0.42, -0.90)], col, t=0.02, mat=PAPER, bevel=0, back=True)
        words(p, ch, 0.92, "#fbf1da", 0, -0.013, -0.80, "Shrikhand-Regular", res=2, lim=8)
        for s in (-1, 1):
            p.box(0.05, 0.06, 0.16, "#e0b878", mat=WOOD, bottom=True).move(s * 0.28, 0, -0.05)
            borrow(p)
        p.group(k).turn(p.rng.uniform(-4, 4), "Y").turn(yaw, "Z").move(q.x, q.y, q.z)
    yield p
    p = fresh(81)
    a, b, sag = Vector((-14.4, 79.45, 10.35)), Vector((-5.2, 83.2, 10.15)), 0.25          # it hangs under the other one
    say = "whoever you are"
    cord(p, a, b, sag, 0.02, CREAM, 14)
    d = (b - a).normalized()
    yaw = math.degrees(math.atan2(d.y, d.x))
    for i, ch in enumerate(say):
        if ch == " ":
            continue
        q = along(a, b, sag, (i + 0.8) / (len(say) + 0.6))
        k = p.mark()
        p.sheet([(-0.25, 0.03), (0.25, 0.03), (0.24, -0.62), (-0.26, -0.60)], "#f5e8cb", t=0.015, mat=PAPER, bevel=0, back=True)
        words(p, ch, 0.66, "#8d2c4a", 0, -0.012, -0.47, "GochiHand-Regular", res=2, lim=8)
        p.group(k).turn(p.rng.uniform(-9, 9), "Y").turn(yaw, "Z").move(q.x, q.y, q.z)
    yield p
    # --- chains of paper rings from the corners to the lamp
    for i, (q, s) in enumerate((((-17.7, 72.9, 11.6), 0.9), ((-1.3, 72.9, 11.6), 1.0), ((-1.3, 87.3, 11.6), 0.9), ((-17.7, 87.3, 11.6), 1.0))):
        p = fresh(82 + i)
        paperchain(p, q, (TX + (q[0] - TX) * 0.07, TY + (q[1] - TY) * 0.07, 11.95), s, seed=i)
        yield p
    # --- a game for many, played by one
    p = fresh(90)
    p.sheet(rrect(1.94, 2.68, 0.04, 0, -1.34), "#a97c48", t=0.06, bevel=0.02).move(0, -0.06, 0)
    p.printed("pin_game", 0, 0, 2.52, -0.075, 0, STONE)
    for x, z in ((-0.80, 1.20), (0.80, 1.20)):
        p.sheet(circle(0.05, 7, x, z), "#d9322b", t=0.05, mat=PLASTIC, bevel=0.015).move(0, -0.12, 0)
    for x, z, dg in ((-0.52, -0.80, 12), (0.20, -0.62, -20), (-0.22, -1.02, 6), (0.62, -0.95, -8)):
        p.sheet(rrect(0.17, 0.22, 0.01, x, z - 0.11, n=1), "#f4ead2", t=0.012, mat=PAPER, bevel=0).turn(dg, "Y", (x, 0, z)).move(0, -0.10, 0)
        p.sheet(rect(0.12, 0.16, x, z - 0.08), "#c8606f", t=0, mat=PAPER).turn(dg, "Y", (x, 0, z)).move(0, -0.115, 0)
    yield whole(p).turn(1.5, "Y").face(0, -7.2, PY0, B1 + 2.92)
    yield from _other_party()
    # --- the wall in the east: twenty invitations' worth of names, and a shelf of prizes nobody has won
    p = fresh(91)
    p.sheet(rrect(3.4, 0.12, 0.03, 0, 0), OAK2, t=0.19, mat=WOOD, bevel=0.02).move(0, -0.19, 0)
    words(p, "PRIZES", 0.40, MAGN, 0, -0.03, 1.02, "Shrikhand-Regular", res=2)
    for i, x in enumerate((-1.35, -0.62, 0.10, 0.82, 1.40)):
        c = FIVE[(i + 3) % 5]
        if i % 2 == 0:                                             # cups made of tins
            spun(p, [(0.10, 0), (0.09, 0.05, GOLD2, TIN), (0.03, 0.09, GOLD, TIN), (0.04, 0.20, GOLD, TIN), (0.15, 0.32, GOLD, TIN), (0.17, 0.52, GOLD, TIN), (0.13, 0.48, GOLD2, TIN), (0, 0.36, GOLD2, TIN)], 10, x, -0.10, 0.12, sharp=40)
        else:                                                       # a parcel each
            p.box(0.34, 0.17, 0.28, c, mat=PAPER, bottom=False).move(x, -0.095, 0.12)
            p.box(0.06, 0.18, 0.285, "#fbf1da", mat=PAPER).move(x, -0.095, 0.12)
            p.box(0.35, 0.18, 0.05, "#fbf1da", mat=PAPER).move(x, -0.095, 0.23)
    yield whole(p).face(90, PX1, 77.2, B1 + 2.1)
    # --- strings of bulbs along three walls
    p = fresh(92)
    warm = (CANDLE, "#ff8f6a", "#ffd58a", "#ff9fb0")
    for a, b in (((-17.7, 72.95, 11.35), (-9.4, 72.95, 11.35)), ((-9.4, 72.95, 11.35), (-1.35, 72.95, 11.35)), ((-1.35, 72.95, 11.35), (-1.35, 80.1, 11.35)), ((-1.35, 80.1, 11.35), (-1.35, 87.25, 11.35)),
                 ((-1.35, 87.25, 11.35), (-9.4, 87.25, 11.35)), ((-9.4, 87.25, 11.35), (-17.7, 87.25, 11.35)), ((-17.7, 87.25, 11.35), (-17.7, 80.1, 11.35)), ((-17.7, 80.1, 11.35), (-17.7, 77.0, 11.35))):
        n = round(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.0)
        bulbs(p, a, b, 0.55, n, warm, 0.075, 4.2)
    yield p


# =================================================================================================================================
# Tubes: letters of one stroke, the way a glass bender would do them
# =================================================================================================================================
def _round(pts, times=1):
    """An open line with its corners bent softly."""
    for _ in range(times):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        pts = out + [pts[-1]]
    return pts


def _bow(cx, cz, rx, rz, a0, a1, n=8):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * rx, cz + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * rz) for i in range(n + 1)]


STROKES = {
    "A": (0.66, [[(0, 0), (0.33, 1), (0.66, 0)], [(0.13, 0.36), (0.53, 0.36)]]),
    "C": (0.62, [_bow(0.34, 0.5, 0.34, 0.5, 48, 312, 14)]),
    "D": (0.62, [[(0, 0), (0, 1)] + _bow(0.24, 0.5, 0.38, 0.5, 90, -90, 10) + [(0, 0)]]),
    "E": (0.52, [[(0.52, 1), (0, 1), (0, 0), (0.52, 0)], [(0, 0.52), (0.42, 0.52)]]),
    "F": (0.50, [[(0.52, 1), (0, 1), (0, 0)], [(0, 0.52), (0.42, 0.52)]]),
    "H": (0.60, [[(0, 0), (0, 1)], [(0.60, 0), (0.60, 1)], [(0, 0.5), (0.60, 0.5)]]),
    "I": (0.04, [[(0.02, 0), (0.02, 1)]]),
    "K": (0.58, [[(0, 0), (0, 1)], [(0.55, 1), (0.0, 0.42)], [(0.20, 0.62), (0.58, 0)]]),
    "L": (0.50, [[(0, 1), (0, 0), (0.50, 0)]]),
    "M": (0.80, [[(0, 0), (0.07, 1), (0.40, 0.30), (0.73, 1), (0.80, 0)]]),
    "N": (0.62, [[(0, 0), (0, 1), (0.62, 0), (0.62, 1)]]),
    "O": (0.72, [_bow(0.36, 0.5, 0.36, 0.5, 90, 450, 20)]),
    "P": (0.56, [[(0, 0), (0, 1)] + _bow(0.28, 0.73, 0.28, 0.27, 90, -90, 8) + [(0, 0.46)]]),
    "R": (0.60, [[(0, 0), (0, 1)] + _bow(0.28, 0.73, 0.28, 0.27, 90, -90, 8) + [(0, 0.46)], [(0.26, 0.46), (0.60, 0)]]),
    "S": (0.58, [_round([(0.55, 0.84), (0.46, 0.97), (0.28, 1.02), (0.10, 0.97), (0.02, 0.78), (0.10, 0.61), (0.29, 0.52), (0.48, 0.42), (0.58, 0.24), (0.49, 0.04), (0.28, -0.02), (0.10, 0.02), (0.0, 0.16)])]),
    "T": (0.62, [[(0, 1), (0.62, 1)], [(0.31, 1), (0.31, 0)]]),
    "?": (0.54, [_round([(0.0, 0.78), (0.07, 0.95), (0.27, 1.02), (0.47, 0.95), (0.55, 0.76), (0.46, 0.58), (0.30, 0.46), (0.27, 0.27)]), [(0.27, 0.10), (0.27, 0.0)]]),
    ".": (0.04, [[(0.02, 0.10), (0.02, 0.0)]]),
    "Z": (0.52, [[(0, 1), (0.52, 1), (0, 0), (0.52, 0)]]),
    " ": (0.34, []),
}


def tubes(p, body, h, color, x=0.0, z=0.0, y=0.0, r=0.05, wide=1.0, gap=0.17, glow=5.0, twin=None, clip=True, phase=None):
    """A word in tubes, h high, its middle at x, standing on z. wide stretches the letters; twin: colour of a second tube beside the first."""
    m = p.mark()
    total = sum(STROKES[c][0] * wide for c in body) + gap * (len(body) - 1)
    at = -total / 2
    for c in body:
        w, lines = STROKES[c]
        for l in lines:
            q = [(x + (at + u * wide) * h, z + v * h) for u, v in l]
            p.neon(q, color, r=r, y=y - 0.10, glow=glow)
            if phase is not None:
                for f in {f for v in p.last for f in v.link_faces}:
                    for lo in f.loops:
                        lo[p.aux].uv = (phase, lo[p.aux].uv.y)
                for f in {f for v in p.glast for f in v.link_faces}:
                    for lo in f.loops:
                        lo[p.gaux].uv = (phase, lo[p.gaux].uv.y)
            if twin:
                mx, mz = x + (at + w * wide / 2) * h, z + h / 2
                k = 1 - 0.24 / max(1.0, h)
                p.neon([(mx + (a - mx) * k, mz + (b - mz) * k) for a, b in q], twin, r=r * 0.55, y=y - 0.09, glow=0)
            if clip:
                for a, b in ((q[0], q[1]), (q[-1], q[-2])):                         # every end sits in a socket
                    d = (Vector(a) - Vector(b)).normalized() * 0.02
                    p.box(r * 3.2, 0.12, r * 3.2, "#8b90a0", mat=TIN, bottom=True).move(a[0] + d.x, y - 0.06, a[1] + d.y - r * 1.6)
                    borrow(p)
        at += w * wide + gap
    return p.group(m)


def lit(p, x, z, w, h, glow=AMBER, frame=MAGN, y=0.0, n=1, m_=1, round_=0.0, deep=0.10, sill=True, bars=True):
    """A window with somebody's life behind it; what is in there is made by the shader. x: its middle, z: its lower edge."""
    k = p.rng.randint(0, 60)
    b = p.mark()
    if round_ >= 1.0:
        o, i_ = archway(w + 0.36, h + 0.26, x, z - 0.08), archway(w, h, x, z + 0.02)
    else:
        o, i_ = rrect(w + 0.36, h + 0.36, max(0.05, round_), x, z - 0.18), rrect(w, h, max(0.03, round_ - 0.15), x, z)
    p.panel(w, h, WINDOW, glow, x, y - 0.02, z, ((k, 0), (k + n, 0), (k + n, m_), (k, m_)))
    p.sheet(o, frame, t=deep, holes=[i_], mat=PAPER, bevel=0.025).move(0, y - deep - 0.02, 0)
    if bars:
        for i in range(1, n if n > 1 else 2):
            p.sheet(rect(0.055, h, x - w / 2 + w * i / max(n, 2), z), shade(frame, 0.96), t=0.04, mat=PAPER, bevel=0.0).move(0, y - 0.07, 0)
        p.sheet(rect(w, 0.055, x, z + h * 0.62), shade(frame, 0.96), t=0.04, mat=PAPER, bevel=0.0).move(0, y - 0.08, 0)
    if sill:
        p.box(w + 0.6, 0.26, 0.09, shade(frame, 0.95), mat=PAPER, bottom=True).move(x, y - 0.13, z - 0.24)
    return p.group(b)


def hoarding(p, w, z0, z1, color, n=4, t=0.10, holes=(), tones=(1.0, 0.94, 1.05, 0.97), mat=CARD, scale=1.0, x=0.0):
    """A wall of big upright boards, their edges pressed, from x to the right. holes: (from, to, low, high)."""
    m = p.mark()
    cuts = [x + w * i / n for i in range(n + 1)]
    for a, b, lo, hi in holes:                                       # a board ends at every opening
        cuts = [c for c in cuts if not a - 0.4 < c < b + 0.4] + [a, b]
    cuts.sort()
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        spans = [(z0, z1)]
        for ha, hb, lo, hi in holes:
            if a >= ha - 1e-6 and b <= hb + 1e-6:
                spans = [(z0, lo), (hi, z1)]
        for lo, hi in spans:
            if hi - lo > 0.05:
                p.sheet(rect(b - a - 0.02, hi - lo, (a + b) / 2, lo), shade(color, tones[(i + p.rng.randint(0, 2)) % len(tones)]), t=t, mat=mat, bevel=0.03, scale=scale, side_mat=PAPER)
                if i:                                                    # a lath behind the joint, or one sees the sky in it
                    p.sheet(rect(0.16, hi - lo, a, lo), "#241d28", t=0, mat=PAPER).move(0, t * 0.8, 0)
                    borrow(p)
    return p.group(m)


def lowwall(p, x0, x1, y0, y1, z0, z1, inner, outer, cap=KRAFT, up=0.12):
    """A parapet: boards on both sides, corrugated board laid on top."""
    m = p.mark()
    p.box(x1 - x0, y1 - y0, z1 - z0 - up, inner, side=outer).move((x0 + x1) / 2, (y0 + y1) / 2, z0)
    if x1 - x0 >= y1 - y0:
        fluted(p, x0 - 0.02, x1 + 0.02, z1 - up, up, y1 - y0 + 0.16, cap, 1, frame=0.025, y=y1 + 0.08)
        p.sheet(rect(x1 - x0 + 0.04, up), mix(cap, CORE, 0.5), t=0, mat=PAPER).turn(180, "Z").move((x0 + x1) / 2, y1 + 0.081, z1 - up)      # the other cut edge
    else:
        L, D = y1 - y0 + 0.04, x1 - x0 + 0.16
        fluted(p, -L / 2, L / 2, 0, up, D, cap, 1, frame=0.025, y=D)                                # flutes to whoever stands on the roof
        p.turn(90, "Z").move(x1 + 0.08, (y0 + y1) / 2, z1 - up)
        p.sheet(rect(y1 - y0 + 0.04, up), mix(cap, CORE, 0.5), t=0, mat=PAPER).turn(-90, "Z").move(x0 - 0.081, (y0 + y1) / 2, z1 - up)
    return p.group(m)


def flower(p, x, y, z, h, col, kind=0, lean=0.0, way=0.0):
    """A paper flower on a drinking straw."""
    m = p.mark()
    p.stick((0, 0, 0), (0, 0, h), 0.018, "#5f9a5a", 4, PLASTIC)
    borrow(p)
    if kind == 0:                                                       # a daisy
        p.sheet(scallop(0.15, 7, 0.06, per=3), col, t=0.012, mat=PAPER, bevel=0, back=True).move(0, -0.03, h)
        p.sheet(circle(0.05, 7, 0, h), GOLD, t=0.03, mat=PAPER, bevel=0.01).move(0, -0.06, 0)
    elif kind == 1:                                                     # a tulip
        spun(p, [(0.02, -0.02), (0.085, 0.05, shade(col, 0.85), PAPER), (0.095, 0.13, col, PAPER), (0.06, 0.22, shade(col, 1.15), PAPER)], 6, 0, 0, h, sharp=80)
    else:                                                               # one that folds up at night
        p.sheet(star(0.17, 0.07, 6, 0, h), col, t=0.012, mat=PAPER, bevel=0, back=True).move(0, -0.03, 0)
        p.sheet(circle(0.04, 6, 0, h), "#fbe6b0", t=0.03, mat=PAPER, bevel=0.0).move(0, -0.06, 0)
    p.sheet([(0, h * 0.25), (0.10, h * 0.45), (0.13, h * 0.62), (0.03, h * 0.45)], "#6fae5f", t=0, mat=PAPER, back=False)
    return p.group(m).turn(lean, "X").turn(way, "Z").move(x, y, z)


def bed(p, x0, x1, y0, y1, z, n, seed=0, wood="#8a6a4a"):
    """A bed of paper flowers in a tray that was a drawer."""
    r = random.Random(seed)
    m = p.mark()
    w, d = x1 - x0, y1 - y0
    p.box(w, d, 0.34, wood, mat=WOOD, top="#3c2f2c").move((x0 + x1) / 2, (y0 + y1) / 2, z)
    for (a, b, c, e) in ((x0, x1, y0, y0 + 0.05), (x0, x1, y1 - 0.05, y1), (x0, x0 + 0.05, y0, y1), (x1 - 0.05, x1, y0, y1)):
        p.box(b - a, e - c, 0.05, shade(wood, 1.2), mat=WOOD).move((a + b) / 2, (c + e) / 2, z + 0.34)
        borrow(p)
    for i in range(n):
        u = (i + 0.5) / n
        x, y = (x0 + 0.12 + (w - 0.24) * u, r.uniform(y0 + 0.15, y1 - 0.15)) if w > d else (r.uniform(x0 + 0.15, x1 - 0.15), y0 + 0.12 + (d - 0.24) * u)
        flower(p, x, y, z + 0.32, r.uniform(0.32, 0.78), r.choice(("#f08aa0", "#f3b84a", "#f2e6cf", "#7fb4e0", "#c58ae0", "#f07a5a")), r.randint(0, 2), r.uniform(-14, 14), r.uniform(0, 360))
    return p.group(m)


def streamer(p, x, y, z, l, way, color, r=0.13, w=0.075, turns=5):
    """A paper streamer lying where the draught has left it."""
    n = turns * 6
    a = math.radians(way)
    pts = []
    for i in range(n + 1):
        t = i / n
        u, v = l * t + r * (1 - 0.6 * t) * math.cos(math.tau * turns * t), r * (1 - 0.6 * t) * math.sin(math.tau * turns * t)
        pts.append((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)))
    return ribbon(p, pts, z + 0.005, z + w, color, both=True, soft=True, edge=True)


# =================================================================================================================================
# The balcony of No. 41
# =================================================================================================================================
def balcony():
    r = random.Random(9)
    p = fresh(100)
    planks(p, -9.4, 0, 88.4, 95.0, B1, "x", 0.82, "#a58462", tones=0.13)
    under(p, -9.4, 0, 88.4, 95.0, B1)
    p._quad((-0.55, 89.65, B1 + 0.012), (0.5, 0, 0), (0, 4.1, 0), "#c99a1f", STRIPE, 1.4)            # here the floor ends
    yield p
    # --- the back of the house
    p = fresh(101)
    hoarding(p, 9.4, B1, 13.2, TEALB, 5, holes=[(3.8, 7.4, B1, 10.6)])
    casing(p, 3.8, 7.4, B1, 10.6, 0.28, 0.12, MAGN, sides=(0, 1, 0, 0))              # no boards beside the door: its leaves swing back flat against the wall
    fluted(p, -0.3, 9.4, 13.2, 0.55, 0.75, KRAFT, 1)
    lit(p, 1.12, B1 + 1.75, 1.12, 2.3, "#ffb45a", MAGN, n=1, sill=False)
    p.box(1.46, 0.36, 0.32, "#a8503f", mat=WOOD, bottom=True, top="#3c2f2c").move(1.12, -0.28, B1 + 1.24)
    for i in range(4):
        flower(p, 0.64 + 0.32 * i, -0.28, B1 + 1.52, r.uniform(0.25, 0.5), ("#f08aa0", "#f3b84a", "#f2e6cf")[i % 3], i % 3, r.uniform(-10, 10), r.uniform(0, 360))
    for k, (w, z) in enumerate(((9.2, 13.75), (6.4, 15.6), (3.4, 17.2))):          # a stepped gable
        p.sheet(rect(w, 1.9 if k < 2 else 1.5, 4.7, z), shade("#e0906a", 1 - 0.05 * k), t=0.5, bevel=0.05, layers=2).move(0, -0.1, 0)
        p.sheet(rect(w + 0.2, 0.16, 4.7, z + (1.9 if k < 2 else 1.5) - 0.02), MAGN, t=0.75, mat=WOOD, bevel=0.03).move(0, -0.25, 0)
    p.sheet(circle(1.02, 24, 4.7, 15.7), MAGN, t=0.12, mat=PAPER, bevel=0.04, holes=[circle(0.80, 24, 4.7, 15.7)]).move(0, -0.24, 0)
    p.sheet(circle(0.82, 20, 4.7, 15.7), "#2b1f34", t=0, mat=PAPER).move(0, -0.115, 0)
    p.eye(4.42, 15.66, 0.24, -0.12, "#e0902a", n=16)                             # the house itself is still up
    p.eye(5.02, 15.70, 0.30, -0.12, "#e0902a", n=16)
    pipe = [(0.15, -0.14, 17.0), (0.15, -0.14, 14.2), (0.15, -0.9, 13.9), (0.15, -0.9, 13.3), (0.15, -0.14, 12.8), (0.15, -0.14, B1 + 0.5), (0.15, -0.45, B1 + 0.16)]
    p.wire(pipe, 0.10, "#d8d0c0", PLASTIC, k=8)
    for z in (12.4, 10.2, 8.0):
        p.box(0.34, 0.16, 0.07, IRON, mat=TIN, bottom=True).move(0.17, -0.09, z)
    warm = (CANDLE, "#ff8f6a", "#ffd58a")
    for k in range(3):                                                            # three swags of bulbs over it, high enough for everybody
        bulbs(p, (3.2 + 1.6 * k, -0.42, 11.75), (4.8 + 1.6 * k, -0.42, 11.75), 0.42, 5, warm, 0.075)
        p.ball(0.11, FIVE[k], 8, 6, PAPER).move(3.2 + 1.6 * k, -0.40, 11.80)
    p.ball(0.11, FIVE[3], 8, 6, PAPER).move(8.0, -0.40, 11.80)
    p.sheet(rrect(1.0, 0.72, 0.05, 2.75, 11.0), "#28405f", t=0.05, mat=TIN, bevel=0.02).move(0, -0.06, 0)
    words(p, "41 b", 0.52, CREAM, 2.75, -0.07, 11.2, "Shrikhand-Regular", res=2)
    yield whole(p).stand(0, 88.4, -9.4, 88.4)
    # --- the wall in the west: an old advertisement, painted, nearly gone
    p = fresh(102)
    hoarding(p, 6.6, B1, 13.7, "#d2a469", 3)
    p.sheet(circle(1.72, 34, 3.3, 11.4), "#e8cf9a", t=0, mat=PAPER).move(0, -0.045, 0)
    for dx, dz, rr in ((-0.7, 0.55, 0.30), (0.65, 0.8, 0.20), (0.85, -0.35, 0.26), (-0.35, -0.95, 0.18)):
        p.sheet(circle(rr, 14, 3.3 + dx, 11.4 + dz), "#d4b67c", t=0, mat=PAPER).move(0, -0.058, 0)
    for s in (-1, 1):
        p.band(_bow(3.3 + s * 0.52, 11.45, 0.30, 0.20, 190, 350, 8), 0.07, "#6a4a30", y=-0.062, closed=False)
    p.band(_bow(3.3, 11.0, 0.34, 0.20, 200, 340, 8), 0.07, "#6a4a30", y=-0.062, closed=False)
    words(p, "MOONLIGHT", 1.02, "#a8394c", 3.3, -0.05, 8.72, "Shrikhand-Regular", res=2, wide=5.5)
    words(p, "free of charge, like always", 0.50, "#5d3f2c", 3.3, -0.05, 8.12, "GochiHand-Regular", res=1, wide=5.0)
    fluted(p, 0, 6.6, 13.7, 0.32, 0.35, KRAFT)
    wainscot(p, [(0, B1), (6.6, B1)], 0.42, OAK3, 3.4)
    p.printed("drip", 5.6, 12.6, 1.9, -0.04, 0, KRAFT)
    for x in (1.8, 4.8):                                                  # two lamps still care for it
        p.wire([(x, -0.02, 13.45), (x, -0.55, 13.62), (x, -0.86, 13.40)], 0.028, IRON, TIN, k=5)
        spun(p, [(0.05, 0.20), (0.10, 0.17, "#b5405a", TIN), (0.26, 0.0, "#b5405a", TIN), (0.24, 0.0, "#f3e6c8", TIN), (0.08, 0.14, "#f3e6c8", TIN)], 12, x, -0.86, 13.18, sharp=40)
        pea(p, x, -0.86, 13.21, 0.085, WARM, 5)
    yield whole(p).stand(-9.4, 88.4, -9.4, 95)
    # --- rails, with the floor's cut edge below them; from the plaza this is the royal box
    p = fresh(103)
    fluted(p, -10.4, 0.02, B1 - 0.62, 0.56, 0.02, KRAFT, 1)
    whole(p).turn(180, "Z").move(-10.4, 95.4, 0)
    k = p.mark()
    banister(p, (-9.35, B1), (-0.35, B1), 1.12, 0.42, "#dcae6c", OAK2)
    p.move(0, 95.2, 0)
    p.box(10.3, 0.42, 0.09, OAK2, mat=WOOD, bottom=True).move(-5.2, 95.2, B1 + 1.16)
    for x in (-9.3, -6.3, -3.2, -0.2):
        p.box(0.26, 0.36, 1.30, OAK3, mat=WOOD).move(x, 95.2, B1)
        spun(p, [(0.09, 0), (0.15, 0.10, GOLD, TIN), (0.13, 0.24, GOLD, TIN), (0, 0.30, GOLD, TIN)], 9, x, 95.2, B1 + 1.30)
    p.group(k)
    yield p
    p = fresh(104)
    for i in range(3):                                                    # drapes over its front
        x = -9.0 + 3.0 * i
        n = 14
        z = lambda t: B1 - 0.42 - 0.72 * (1 - (2 * t - 1) ** 2) ** 0.8
        ribbon(p, [(x + 3.0 * (1 - j / n), 95.46 + 0.05 * math.sin(j * 1.9)) for j in range(n + 1)], lambda t: z(t) - 0.10, B1 - 0.18, PLUM, KNIT, soft=True)
        ribbon(p, [(x + 3.0 * (1 - j / n), 95.475 + 0.05 * math.sin(j * 1.9)) for j in range(n + 1)], lambda t: z(t) - 0.22, lambda t: z(t) - 0.08, GOLD, KNIT, soft=True)
        p.ball(0.12, GOLD, 8, 6, KNIT).move(x, 95.52, B1 - 0.36)
        spun(p, [(0.10, 0.0), (0.03, 0.40, GOLD, KNIT)], 8, x, 95.52, B1 - 0.86)
    yield p
    p = fresh(105)
    for a, b in ((88.4, 89.6), (93.8, 95.0)):
        k = p.mark()
        banister(p, (0.05, B1), (b - a - 0.05, B1), 1.12, 0.38, "#dcae6c", OAK2)
        p.box(b - a, 0.40, 0.09, OAK2, mat=WOOD, bottom=True).move((b - a) / 2, 0, B1 + 1.16)
        p.group(k).turn(90, "Z").move(-0.2, a, 0)
    for y in (89.6, 93.8):
        p.box(0.36, 0.26, 1.42, OAK3, mat=WOOD).move(-0.2, y + (0.13 if y > 90 else -0.13), B1)
        spun(p, [(0.09, 0), (0.15, 0.10, GOLD, TIN), (0.13, 0.24, GOLD, TIN), (0, 0.30, GOLD, TIN)], 9, -0.2, y + (0.13 if y > 90 else -0.13), B1 + 1.42)
    k = p.mark()
    fluted(p, 0, 6.6, B1 - 0.62, 0.56, 0.02, KRAFT, 1)
    p.sheet(rect(6.6, 1.3, 3.3, B1 - 1.9), "#2a2230", t=0, mat=PAPER)
    p.group(k).stand(0, 88.4, 0, 95.0)
    k = p.mark()                                                            # a notice, older than the gap
    p.sheet(rrect(1.24, 0.86, 0.04, 0, 0), OAK3, t=0.06, mat=WOOD, bevel=0.02, back=True)
    p.printed("bridge", 0, 0.43, 0.78, -0.015, 0, CREAM)
    p.group(k).turn(-7, "X").turn(-90, "Z").move(-0.18, 94.5, B1 + 1.30)
    yield p
    # --- a telescope of cardboard rolls, clamped to the rail
    p = fresh(106)
    d = Vector((-0.10, 1.0, 0.44)).normalized()
    c = Vector((-6.9, 95.05, B1 + 1.72))
    for a, b, rr, col in ((-0.95, -0.35, 0.10, "#8a5a3a"), (-0.45, 0.55, 0.14, "#c49c56"), (0.45, 1.75, 0.185, "#3f62ad")):
        p.stick(c + d * a, c + d * b, rr, col, 14, CARD)
        p.stick(c + d * (a + 0.05), c + d * (a - 0.05), rr + 0.02, GOLD, 14, TIN)
        p.stick(c + d * (b - 0.05), c + d * (b + 0.05), rr + 0.02, GOLD, 14, TIN)
    p.stick(c + d * 1.76, c + d * 1.82, 0.16, "#cfe3f2", 14, GLASS)
    p.stick(c - d * 0.96, c - d * 1.02, 0.07, "#1c1820", 10, PLASTIC)
    p.stick(c - Vector((0, 0, 0.12)), (c.x, 95.2, B1 + 1.22), 0.05, IRON, 7, TIN)
    p.box(0.30, 0.52, 0.22, IRON, mat=TIN, bottom=True).move(c.x, 95.2, B1 + 1.06)
    k = p.mark()
    p.sheet(rrect(0.86, 0.60, 0.03, 0, -0.60), "#d8c39a", t=0.02, mat=PAPER, bevel=0.0)
    p.printed("scope_card", 0, -0.30, 0.56, -0.012, 0, CREAM)
    p.wire([(-0.3, 0, 0), (0, 0.05, 0.16), (0.3, 0, 0)], 0.012, INK, PLASTIC, k=3)
    p.group(k).turn(3, "Y").move(-5.6, 94.90, B1 + 1.06)
    yield p
    # --- two deck chairs and two cups. One of them waits for the other
    for i, (x, y, w1, col, col2) in enumerate(((-8.35, 90.2, -135, "#e8c987", "#c8553f"), (-8.3, 92.6, -121, "#e8c987", "#3f7f8c"))):
        p = fresh(107 + i)
        for s in (-1, 1):
            bar(p, (-0.72, 0.02), (0.62, 1.42), 0.09, 0.07, OAK, y=s * 0.52)
            bar(p, (0.72, 0.02), (-0.55, 0.62), 0.09, 0.07, OAK2, y=s * 0.44)
        for a in ((-0.70, 0.60), (0.60, 1.40), (0.68, 0.06)):
            p.stick((a[0], -0.56, a[1]), (a[0], 0.56, a[1]), 0.035, OAK2, 6, WOOD)
        cur = [(-0.55 + 1.15 * t, 0.60 + 0.80 * t - 0.42 * math.sin(math.pi * t) * (1 - 0.35 * t)) for t in [j / 9 for j in range(10)]]
        for q in range(6):
            carpet(p, cur, 0.15, (col, col2)[q % 2], (col, col2)[q % 2], -0.45 + 0.15 * q, DENIM, 0.02)
            carpet(p, cur[::-1], 0.15, shade((col, col2)[q % 2], 0.8), shade((col, col2)[q % 2], 0.8), -0.45 + 0.15 * q, DENIM, 0.02)
        whole(p).turn(w1, "Z").move(x, y, B1)
        yield p
    p = fresh(109)
    parcel(p, -8.7, 91.45, B1, 0.72, 0.62, 0.55, "#c79a5c", 12, labels=(("e", "this_way_up", 0, 0, 0.32),))
    for x, y in ((-8.82, 91.38), (-8.52, 91.56)):
        spun(p, [(0.05, 0), (0.075, 0.10, "#e9e0cc", PLASTIC), (0.08, 0.13, "#e9e0cc", PLASTIC), (0.065, 0.10, "#8a5a30", PLASTIC), (0, 0.10, "#8a5a30", PLASTIC)], 10, x, y, B1 + 0.555, sharp=40)
    yield p
    # --- what the draught has carried out of the door
    p = fresh(110)
    for i, (x, y, l, way) in enumerate(((-6.6, 88.7, 2.3, 72), (-5.4, 88.6, 3.1, 96), (-4.6, 88.8, 2.4, 60), (-6.0, 90.9, 2.0, 40), (-3.6, 91.8, 1.9, 20), (-7.2, 92.2, 1.6, 130))):
        streamer(p, x, y, B1, l, way, FIVE[i % 5], turns=4 + i % 3)
    for i, x in enumerate((-8.4, -5.0, -2.1, -1.5)):                       # and over the rail
        n = 16
        pts = [(x + 0.05 * math.sin(j * 0.9), 95.0 - 0.10 * math.cos(j * 1.0), B1 + 1.30 - j * 0.075) for j in range(n)]
        pts = [(x + 0.02, 95.45, B1 + 0.75), (x, 95.4, B1 + 1.24), (x, 95.2, B1 + 1.31)] + pts
        for q0, q1 in zip(pts, pts[1:]):
            for flip in (0, 1):
                a, b = Vector(q0), Vector(q1)
                w = Vector((0.04, 0, 0))
                vs = (a - w, b - w, b + w, a + w)
                p._face([p.bm.verts.new(v) for v in (vs[::-1] if flip else vs)], FIVE[(i + 1) % 5], PAPER, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)), edge=True)
    p.printed("confetti", 0, 0, 2.2, 0, 0, OAK).lay(-5.2, 90.0, B1 + 0.016, 30)
    p.stick((-0.2, 95.2, B1 + 1.3), (-0.2, 95.2, B1 + 4.5), 0.045, OAK, 7, WOOD)
    p.ball(0.09, GOLD, 8, 6, TIN).move(-0.2, 95.2, B1 + 4.55)
    warm = (CANDLE, "#ff8f6a", "#ffd58a")
    bulbs(p, (-0.2, 95.2, B1 + 4.4), (-0.4, 88.6, B1 + 6.3), 0.5, 8, warm, 0.075)
    bulbs(p, (-0.2, 95.2, B1 + 4.4), (-9.2, 94.8, B1 + 5.4), 0.9, 11, warm, 0.075)
    yield p


# =================================================================================================================================
# The roof across the street: tar paper on two sheets of corrugated board
# =================================================================================================================================
def roof_floor():
    r = random.Random(31)
    p = fresh(120)
    ys = [78.0]
    while ys[-1] < 99.99:
        ys += [min(100, ys[-1] + 1.12), min(100, ys[-1] + 1.18)]
    xs = [30.0, 33.5, 37.0, 41.5, 45.0, 48.2, 52.0]
    tones = {}

    def tar(x, y, i, j):
        if j % 2:
            return TAR2, PAPER
        return tones.setdefault((i + j // 2 * 3) // 4 * 100 + j, shade(r.choice((TAR, "#403a46", "#37343f", "#45404d")), r.uniform(0.94, 1.08))), PAPER
    grid(p, xs, ys, tar)
    yield whole(p).lay(0, 0, B1)
    p = fresh(121)
    for x, y, w, d, a, c in ((40.2, 90.6, 2.2, 1.6, 8, "#5a5260"), (46.4, 88.2, 1.7, 1.7, 41, "#6b5a4a"), (34.0, 96.4, 1.9, 1.3, -12, "#5a5260"), (43.0, 98.0, 1.4, 1.4, 45, "#8a6a42"), (50.2, 93.2, 1.5, 2.1, 5, "#554d5c"), (38.6, 80.6, 2.6, 1.7, -5, "#5f5664")):
        p.sheet(rrect(w, d, 0.06, 0, -d / 2, n=2), c, t=0.02, mat=CARD if c in ("#6b5a4a", "#8a6a42") else PAPER, bevel=0.008).lay(x, y, B1 + 0.022, a)
        for s in (-1, 1):
            p.tape((s * w * 0.42, -d * 0.62), (s * w * 0.42, d * 0.62), 0.24, "#b99a6a", y=0).lay(x, y, B1 + 0.030, a)
    for x, y, s, a in ((32.4, 88.6, 2.6, 0), (41.6, 96.8, 3.0, 40), (48.6, 86.6, 2.8, 200), (35.2, 82.2, 3.0, 120), (50.4, 80.6, 2.4, 70), (37.6, 98.2, 2.6, 160), (43.2, 86.6, 2.2, 300)):
        p.printed("chads", 0, 0, s, 0, 0, TAR).lay(x, y, B1 + 0.016, a)
    yield p
    # --- where the paper has torn one sees what one stands on
    p = fresh(122)
    hole = [(1.25 * math.cos(a) * k, 0.80 * math.sin(a) * k) for a, k in ((math.tau * i / 13, r.uniform(0.78, 1.18)) for i in range(13))]
    p.sheet(hole, "#3a2a1c", t=0, mat=PAPER).lay(0, 0, 0.010)
    for i in range(-7, 8):                                                  # the flutes, bare
        x = i * 0.17
        half = 0.62 * math.sqrt(max(0, 1 - (x / 1.25) ** 2)) + 0.04
        p.sheet(rect(0.075, 2 * half, x, -half), CORE, t=0, mat=PAPER).lay(0, 0, 0.022)
    for i in range(0, 13):                                                   # and curls of tar paper round it
        a, b = Vector(hole[i]), Vector(hole[(i + 1) % 13])
        m = (a + b) / 2
        out = m.normalized() * r.uniform(0.10, 0.22)
        vs = [(a.x, a.y, 0.014), (b.x, b.y, 0.014), (m.x + out.x, m.y + out.y, 0.10)]
        f = p._face([p.bm.verts.new(v) for v in vs], "#57505f", PAPER, ((0, 0), (0.1, 0), (0.1, 0.1)))
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    yield whole(p).turn(12, "Z").move(33.4, 85.2, B1)
    p = fresh(123)
    p.sheet(rrect(1.16, 0.84, 0.04, 0, 0.72), OAK3, t=0.05, mat=WOOD, bevel=0.015, back=True)
    p.printed("thin_ice", 0, 1.14, 0.76, -0.015, -2, MUST)
    yield whole(p).turn(90, "Z").move(30.46, 86.6, B1 - 0.45)                # screwed to the parapet
    # --- parapets
    p = fresh(124)
    for id in ("roof.rail_w1", "roof.rail_w2", "roof.rail_n1", "roof.rail_n2"):
        x0, x1, y0, y1, z0, z1 = solid(id)
        lowwall(p, x0, x1, y0, y1, z0, z1, "#8d7f8a", "#a9845a")
    yield p
    p = fresh(125)                                                          # the ends at the two gaps, and lamps on them
    for x, y in ((30.2, 89.45), (30.2, 93.95), (33.85, 99.8), (38.15, 99.8)):
        p.box(0.52, 0.52, 1.34, OAK3, mat=WOOD).move(x, y, B1)
        p.box(0.62, 0.62, 0.08, OAK2, mat=WOOD, bottom=True).move(x, y, B1 + 1.34)
        planted(p, 0.11, 0.08, GOLD, TIN, 9, x, y, B1 + 1.42)
        pea(p, x, y, B1 + 1.62, 0.13, WARM, 4.5, 0.9, 10, 6)
    yield p
    # --- the edge of all this, seen from the street and the plaza: two sheets of board, and a line of light under them
    p = fresh(126)
    k = p.mark()
    fluted(p, 0, 22, B1 - 0.62, 0.62, 0.06, KRAFT, 1)
    p.neon([(0.3, B1 - 0.80), (10.8, B1 - 0.80)], CYAN, r=0.05, y=-0.16, glow=6)
    p.neon([(11.2, B1 - 0.80), (21.7, B1 - 0.80)], CYAN, r=0.05, y=-0.16, glow=6)
    clips(p, [(x, B1 - 0.80) for x in (0.3, 3.8, 7.3, 10.8, 11.2, 14.7, 18.2, 21.7)], y=-0.1)
    p.group(k).stand(30, 100, 30, 78)
    k = p.mark()
    fluted(p, 0, 22, B1 - 0.62, 0.62, 0.06, KRAFT, 1)
    p.neon([(18.2, B1 - 0.80), (21.8, B1 - 0.80)], CYAN, r=0.05, y=-0.16, glow=6)
    p.neon([(12.8, B1 - 0.80), (13.9, B1 - 0.80)], CYAN, r=0.05, y=-0.16, glow=6)
    p.group(k).stand(52, 100, 30, 100)
    yield p


def roof_walls():
    # --- south: the back of a house full of people who want to sleep
    p = fresh(130)
    hoarding(p, 22, B1, 19.4, "#3f4c86", 6, tones=(1.0, 0.93, 1.07))
    fluted(p, 0, 22, 19.4, 0.6, 0.5, KRAFT, 1)
    fluted(p, 0, 22, 12.7, 0.34, 0.24, KRAFT, 1)
    wainscot(p, [(0, B1), (22, B1)], 0.5, "#5d4a5a", 3.6, PAPER)
    for x, z, g, n in ((19.6, 8.6, "#ffb45a", 2), (10.4, 13.9, "#ffcf7a", 2), (19.8, 14.0, "#8fd6ff", 1), (3.0, 14.2, "#ff9a5a", 2)):
        lit(p, x, z, 1.35 * n, 2.7, g, ("#d8c49a", "#c9a06a")[n % 2], n=n)
    # the one who has had enough
    p.sheet(rrect(2.5, 3.0, 0.08, 15.2, 13.9), "#2a2140", t=0, mat=PAPER).move(0, -0.02, 0)
    p.sheet(rrect(2.94, 3.44, 0.12, 15.2, 13.68), "#d8c49a", t=0.12, mat=PAPER, bevel=0.03, holes=[rrect(2.5, 3.0, 0.08, 15.2, 13.9)]).move(0, -0.14, 0)
    p.sheet(rrect(1.7, 1.55, 0.12, 15.2, 13.9), "#c49c56", t=0.10, bevel=0.03).move(0, -0.12, 0)
    p.eye(14.86, 14.9, 0.24, -0.13, "#5aa0c8", n=16)
    p.eye(15.52, 14.86, 0.20, -0.13, "#5aa0c8", n=16)
    p.sheet([(14.4, 15.36), (16.0, 15.36), (15.9, 15.62), (16.5, 16.35), (15.0, 16.02), (14.5, 15.62)], "#b5405a", t=0.09, mat=KNIT, bevel=0.02).move(0, -0.15, 0)   # a nightcap
    p.ball(0.15, CREAM, 8, 6, KNIT).move(16.5, -0.14, 16.32)
    p.sheet(rrect(2.9, 0.78, 0.04, 15.2, 12.86), "#f0dfb8", t=0.05, bevel=0.012).turn(-3, "Y", (15.2, 0, 13.2)).move(0, -0.30, 0)
    words(p, "some of us sleep", 0.58, "#8d2c4a", 15.2, -0.315, 13.04, "GochiHand-Regular", res=2, wide=2.6).turn(-3, "Y", (15.2, 0, 13.2))
    # the caretaker's door
    x, h = 15.4, 3.5
    p.sheet(rrect(1.7, h, 0.05, x, B1), "#7a3f3a", t=0.08, mat=WOOD, bevel=0.02, turned=True).move(0, -0.10, 0)
    for z in (0.4, 1.9):
        p.sheet(rrect(1.2, 1.2, 0.03, x, B1 + z), "#8f4d44", t=0.04, mat=WOOD, bevel=0.03, turned=True).move(0, -0.13, 0)
    casing(p, x - 0.85, x + 0.85, B1, B1 + h, 0.2, 0.14, "#d8c49a", y=-0.02)
    p.ball(0.07, GOLD, 9, 6, TIN).move(x + 0.62, -0.18, B1 + 1.65)
    p.sheet(rrect(1.3, 0.5, 0.04, x, B1 + 2.86 + 0.95), "#28405f", t=0.04, mat=TIN, bevel=0.012).move(0, -0.18, 0)
    words(p, "CARETAKER", 0.26, CREAM, x, -0.19, B1 + 4.02, "BarlowCondensed-Bold", res=1, wide=1.02)
    words(p, "knock, then wait", 0.17, CREAM, x, -0.19, B1 + 3.87, "GochiHand-Regular", res=1)
    # a lamp over it, on an arm
    p.wire([(x, -0.02, B1 + 5.2), (x, -0.5, B1 + 5.35), (x, -0.8, B1 + 5.1)], 0.035, IRON, TIN, k=6)
    spun(p, [(0.06, 0.24), (0.14, 0.20, "#2f8c6a", TIN), (0.34, 0.0, "#2f8c6a", TIN), (0.32, 0.0, "#f3e6c8", TIN), (0.10, 0.17, "#f3e6c8", TIN)], 14, x, -0.8, B1 + 4.85, sharp=40)
    pea(p, x, -0.8, B1 + 4.90, 0.10, WARM, 5)
    # pipes of straw
    p.wire([(17.7, -0.12, B1), (17.7, -0.12, 11.2), (17.9, -0.12, 11.5), (21.6, -0.12, 11.5), (21.8, -0.12, 11.8), (21.8, -0.12, 19.2)], 0.11, "#c7685a", PLASTIC, k=8)
    p.wire([(12.6, -0.12, B1), (12.6, -0.12, 19.2)], 0.085, "#d8d0c0", PLASTIC, k=8)
    for z in (7.4, 9.6, 12.2, 15.0, 17.6):
        p.box(0.26, 0.16, 0.08, IRON, mat=TIN, bottom=True).move(12.6, -0.09, z)
    p.printed("po_quiet", 10.0, B1 + 2.1, 2.0, -0.045, -2, "#3f4c86")
    p.printed("po_lost", 20.9 - 12.6, B1 + 2.15, 2.0, -0.045, 1.5, "#3f4c86")
    vent(p, 6.0, 9.4, 1.3, 0.9, y=0.45)
    yield whole(p).stand(52, 78, 30, 78)
    # --- east: the wall with the reminder on it
    p = fresh(131)
    hoarding(p, 22, B1, 19.4, "#c08a5a", 5, tones=(1.0, 0.94, 1.04))
    fluted(p, 0, 22, 19.4, 0.6, 0.5, KRAFT, 1)
    wainscot(p, [(0, B1), (22, B1)], 0.5, "#6d4a3a", 3.6, PAPER)
    for i in range(3):                                                        # strips of something flutter in the vents
        x = 5.2 + 2.3 * i
        p.sheet(rrect(1.9, 1.5, 0.1, x, B1 + 2.0), IRON, t=0.12, mat=TIN, bevel=0.03, holes=[rrect(1.62, 1.22, 0.05, x, B1 + 2.14)]).move(0, -0.12, 0)
        p.sheet(rect(1.7, 1.3, x, B1 + 2.1), "#1c1820", t=0, mat=PAPER).move(0, -0.045, 0)
        for j in range(5):
            p.sheet(rect(1.62, 0.17, x, B1 + 2.17 + 0.245 * j), shade(STEEL, 0.8), t=0.02, mat=TIN, bevel=0).turn(28, "X", (0, 0, B1 + 2.26 + 0.245 * j)).move(0, -0.06, 0)
    p.printed("po_lick", 1.6, B1 + 2.1, 2.0, -0.045, 2, "#c08a5a")
    p.printed("po_opera", 13.4, B1 + 2.2, 2.0, -0.045, -1.5, "#c08a5a")
    yield whole(p).stand(52, 100, 52, 78)
    yield from _reminder()
    yield from _anchor()


def _reminder():
    """SLEEP. IT IS LATE. The first thing one sees from the other side of the street."""
    p = fresh(132)
    w, h = 14.4, 7.7
    x, z = 8.0, 11.5
    for a in (1.2, 5.6, 10.4, 14.8):                                            # what holds it
        p.box(0.22, 0.6, 0.22, IRON, mat=TIN, bottom=True).move(a, -0.25, z + 0.8)
        p.box(0.22, 0.6, 0.22, IRON, mat=TIN, bottom=True).move(a, -0.25, z + h - 1.0)
    p.sheet(rrect(w, h, 0.7, x, z, n=5), KRAFT, t=0.34, bevel=0.06, layers=1).move(0, -0.80, 0)
    p.sheet(rrect(w - 0.44, h - 0.44, 0.55, x, z + 0.22, n=5), "#33265c", t=0.06, mat=PAPER, bevel=0.03).move(0, -0.85, 0)
    f = -0.86
    p.neon([(a, b) for a, b in rrect(w - 0.9, h - 0.9, 0.42, x, z + 0.45, n=4)], "#ff5fa8", r=0.045, y=f - 0.10, closed=True, glow=5)
    c = (x - 4.75, z + 3.65)
    p.sheet(circle(1.72, 34, *c), "#f3dfa8", t=0.14, mat=PAPER, bevel=0.04).move(0, f - 0.14, 0)
    for dx, dz, rr in ((-0.85, 0.15, 0.24), (0.95, 0.25, 0.20), (0.75, -0.95, 0.26), (-0.55, -1.15, 0.16)):
        p.sheet(circle(rr, 12, c[0] + dx, c[1] + dz), "#dcc182", t=0, mat=PAPER).move(0, f - 0.155, 0)
    p.neon(circle(1.86, 36, *c), "#ffe0a0", r=0.05, y=f - 0.12, closed=True, glow=5)
    for s in (-1, 1):
        p.neon(_bow(c[0] + s * 0.58, c[1] - 0.05, 0.32, 0.22, 195, 345, 7), "#8d4bff", r=0.045, y=f - 0.24, glow=4)
    p.neon(_bow(c[0], c[1] - 0.62, 0.36, 0.24, 200, 340, 7), "#ff5fa8", r=0.045, y=f - 0.24, glow=4)
    cap = [(-1.62, 0.72), (1.50, 1.00), (1.42, 1.36), (2.55, 2.05), (2.62, 1.30), (2.86, 1.30), (2.86, 2.46), (0.35, 2.80), (-1.25, 1.86), (-1.70, 1.10)]
    cap = [(c[0] + a * 0.92, c[1] + b * 0.92) for a, b in cap]
    p.sheet(cap, "#b5405a", t=0.12, mat=KNIT, bevel=0.03).move(0, f - 0.28, 0)
    p.neon(cap[2:] + cap[:1], "#ff3f7c", r=0.045, y=f - 0.34, glow=5)
    p.sheet(shift(rrect(3.1, 0.44, 0.2, 0, -0.22), c[0] - 0.05, c[1] + 0.86 * 0.92 + 0.02, 1, 5.2), "#f6ead0", t=0.10, mat=KNIT, bevel=0.03).move(0, f - 0.36, 0)
    p.ball(0.24, "#f6ead0", 10, 7, KNIT).move(c[0] + 2.52, f - 0.34, c[1] + 1.02)
    for dx, dz, s in ((2.45, 2.00, 0.42), (3.05, 2.50, 0.56), (3.85, 2.87, 0.72)):
        tubes(p, "Z", s, CYAN, c[0] + dx, c[1] + dz, f, 0.035, glow=5)
    tubes(p, "SLEEP.", 2.3, "#ff3f8e", x + 2.45, z + 3.45, f, 0.07, 0.95, 0.20, 4.6, "#ffb3d2", phase=0.11)
    tubes(p, "IT IS LATE.", 1.12, "#ffb45a", x + 2.35, z + 1.55, f, 0.05, 0.95, 0.20, 5, phase=0.23)
    p.printed("sleep_small", x + 2.35, z + 0.98, 0.62, f - 0.02, 0, "#33265c")
    p.wire([(14.6, -0.82, z + 0.4), (14.6, -0.5, z - 0.3), (14.55, -0.12, z - 0.9), (14.55, -0.10, B1 + 2.2)], 0.035, INK, PLASTIC, k=5)
    p.box(0.7, 0.34, 1.0, "#8f98ab", mat=TIN, bottom=True).move(14.55, -0.17, B1 + 1.4)
    p.box(0.10, 0.16, 0.34, "#c8453a", mat=PLASTIC, bottom=True).move(14.55, -0.42, B1 + 1.75)
    yield whole(p).stand(52, 100, 52, 78)


# where the great sign's rope runs: from its back over a pulley on the wall in the east, down to a winch
SIGN_ROPE = [(30.72, 91.7, B1 + 24.6), (51.25, 91.7, 20.72)]


def _anchor():
    p = fresh(133)
    y = 91.7
    p.box(2.6, 0.34, 0.34, OAK3, mat=WOOD, bottom=True).move(52.1, y, 20.1)
    p.box(0.30, 0.30, 1.5, OAK3, mat=WOOD, bottom=True).move(52.7, y, 20.0)
    p.stick((51.0, y, 20.3), (52.6, y, 21.4), 0.07, OAK2, 6, WOOD)
    m = p.mark()
    p.sheet(circle(0.36, 18), GOLD2, t=0.14, mat=TIN, bevel=0.03, holes=[circle(0.10, 10)], back=False)
    p.both(0.14)
    p.group(m).move(51.25, y - 0.07, 20.72)
    p.box(0.16, 0.34, 0.5, IRON, mat=TIN, bottom=True).move(51.25, y, 20.42)
    # down the wall to the winch: a cotton reel with a handle
    rope = [(51.62, y, 20.72), (51.62, y, 20.2), (51.60, 85.0, 11.0), (51.45, 84.6, 10.45)]
    p.wire(rope, 0.045, "#cdb07c", KNIT, k=6)
    m = p.mark()
    for s in (-1, 1):
        p.sheet(circle(0.62, 20), OAK, t=0.12, mat=WOOD, bevel=0.03, back=True).move(0, -0.06 + s * 0.42, 0)
        p.sheet([(-0.26, -0.95), (0.26, -0.95), (0.12, 0.12), (-0.12, 0.12)], IRON, t=0.10, mat=TIN, bevel=0.02, back=True).move(0, -0.05 + s * 0.56, 0)
    p.tube(0.44, 0.78, "#cdb07c", 16, mat=KNIT, axis="Y", open_=True).move(0, 0.39, 0)
    p.stick((0, -0.62, 0), (0, -1.0, 0), 0.05, IRON, 6, TIN)
    p.stick((0, -0.95, 0), (0.42, -0.95, 0.22), 0.05, IRON, 6, TIN)
    p.stick((0.42, -0.95, 0.22), (0.42, -1.35, 0.22), 0.06, "#c8453a", 7, WOOD)
    p.box(0.8, 1.5, 0.10, OAK3, mat=WOOD, bottom=True).move(0, 0, -1.02)
    p.group(m).move(51.35, 84.6, 10.2)
    for yy in (84.0, 85.2):
        p.box(0.9, 0.12, 0.12, IRON, mat=TIN, bottom=True).move(51.6, yy, 9.06)
    yield p


def roof_things():
    # --- the roof light: somebody is down there, and awake
    x0, x1, y0, y1, z0, z1 = solid("roof.skylight")
    p = fresh(140)
    w, d = x1 - x0, y1 - y0
    p.box(w, d, 0.62, "#b98a5c", mat=WOOD, side="#a87a4e")
    p.box(w + 0.12, d + 0.12, 0.10, MAGN, mat=WOOD, bottom=True).move(0, 0, 0.60)
    for s in (-1, 1):
        run, rise = d / 2, 0.56
        k = p.mark()
        L = math.hypot(run, rise)
        p.panel(w - 0.16, L - 0.10, WINDOW, "#ffb45a", 0, 0, 0.05, ((3 + s, 0), (7 + s, 0), (7 + s, 1), (3 + s, 1)))
        for i in range(5):
            p.sheet(rect(0.08, L, -w / 2 + 0.04 + (w - 0.08) * i / 4, 0), MAGN, t=0.05, mat=WOOD, bevel=0.012).move(0, -0.05, 0)
        p.sheet(rect(w, 0.08, 0, 0), MAGN, t=0.05, mat=WOOD, bevel=0.012).move(0, -0.05, 0)
        if s > 0:                                                              # somebody walks about down there, with a cup; a cat waits
            dark = "#6b4128"
            p.sheet(smooth([(-1.62, 0.10), (-0.86, 0.10), (-0.90, 0.78), (-1.02, 1.02), (-0.98, 1.24), (-1.10, 1.42), (-1.36, 1.42), (-1.48, 1.24), (-1.44, 1.02), (-1.58, 0.78)], 1), dark, t=0, mat=PAPER).move(0, -0.012, 0)
            p.sheet([(-1.62, 1.30), (-0.84, 1.36), (-0.86, 1.46), (-1.06, 1.45), (-1.08, 1.66), (-1.38, 1.64), (-1.40, 1.42), (-1.62, 1.40)][::-1], dark, t=0, mat=PAPER).move(0, -0.012, 0)
            p.sheet([(-0.92, 0.62), (-0.52, 0.70), (-0.52, 0.94), (-0.72, 0.94), (-0.72, 0.80), (-0.92, 0.78)], dark, t=0, mat=PAPER).move(0, -0.012, 0)
            p.sheet(smooth([(1.02, 0.10), (1.52, 0.10), (1.50, 0.42), (1.36, 0.66), (1.40, 0.92), (1.30, 0.80), (1.14, 0.80), (1.06, 0.93), (1.05, 0.62), (1.02, 0.42)], 1), dark, t=0, mat=PAPER).move(0, -0.012, 0)
            p.wire([(1.50, -0.014, 0.16), (1.74, -0.014, 0.20), (1.80, -0.014, 0.46), (1.70, -0.014, 0.62)], 0.03, dark, PAPER, k=4)
        p.group(k).turn(-math.degrees(math.atan2(run, rise)), "X").move(0, -run, 0.70)
        if s > 0:
            p.turn(180, "Z")
    for s in (-1, 1):
        q = [(s * w / 2, -d / 2, 0.70), (s * w / 2, d / 2, 0.70), (s * w / 2, 0, 1.26)]
        f = p._face([p.bm.verts.new(v) for v in (q if s > 0 else q[::-1])], MAGN, WOOD, ((0, 0), (0.3, 0), (0.15, 0.1)))
    p.stick((-w / 2 - 0.05, 0, 1.27), (w / 2 + 0.05, 0, 1.27), 0.06, GOLD2, 7, TIN)
    p.printed("fragile", 1.4, 0.32, 0.34, -d / 2 - 0.015, 2, "#b98a5c")
    yield whole(p).move((x0 + x1) / 2, (y0 + y1) / 2, z0)
    yield from _tank()
    yield from _fan()
    yield from _loft()
    # --- flowers, aerials
    p = fresh(144)
    bed(p, 30.5, 31.3, 79.0, 83.6, B1, 10, 1)
    bed(p, 39.2, 43.0, 98.75, 99.5, B1, 9, 2)
    yield p
    p = fresh(145)
    bed(p, 31.4, 33.6, 78.12, 78.9, B1, 6, 3, "#5f7f8c")
    bed(p, 51.2, 51.95, 86.2, 90.2, B1, 9, 4)
    yield p
    p = fresh(146)
    antenna(p, 33.5, 20.0, 5.2, 77.6, STEEL, REDN, 3)
    antenna(p, 41.2, 20.0, 3.6, 77.4, STEEL, REDN, 2)
    yield p
    # --- the lines the washing hangs on (the washing itself moves)
    p = fresh(147)
    p.stick((30.5, 83.8, B1 + 1.1), (30.5, 83.8, B1 + 5.0), 0.05, OAK, 7, WOOD)
    p.ball(0.08, GOLD, 8, 5, TIN).move(30.5, 83.8, B1 + 5.05)
    for a, b, sag in WASH_LINES:
        cord(p, a, b, sag, 0.02, CREAM, 14)
    yield p


WASH_LINES = [((30.5, 83.8, B1 + 4.95), (44.9, 83.9, B1 + 4.75), 0.35), ((36.6, 78.2, 12.4), (44.9, 79.8, B1 + 4.75), 0.3)]


def _tank():
    """The water tank is a cotton reel. It holds two hundred metres of thread, or water."""
    p = fresh(141)
    for id in range(4):
        q = plan.P.solids["roof.tank_leg_%d" % id]
        x, y, _ = q["at"]
        p.stick((x, y, B1), (x, y, B1 + 5.2), 0.30, OAK3, 10, WOOD, r2=0.24)
        p.tube(0.40, 0.24, IRON, 10, mat=TIN).move(x, y, B1)
    for z in (B1 + 3.4,):
        for a, b in (((45, 79.6), (49.6, 79.6)), ((49.6, 79.6), (49.6, 84)), ((49.6, 84), (45, 84)), ((45, 84), (45, 79.6))):
            p.stick((*a, z + 1.4), (*b, z), 0.06, OAK2, 6, WOOD)
            p.stick((*a, z), (*b, z + 1.4), 0.06, OAK2, 6, WOOD)
    for x in (45.0, 49.6):                                                  # the cradle
        p.box(0.5, 5.4, 0.4, OAK2, mat=WOOD, bottom=True).move(x, 81.8, B1 + 5.1)
        for s in (-1, 1):
            p.sheet([(s * 0.9, 0), (s * 2.6, 0), (s * 2.6, 1.1)][::s], OAK2, t=0.4, mat=WOOD, bevel=0.03, back=True).turn(90, "Z").move(x + 0.2, 81.8, B1 + 5.5)
    yield p
    p = fresh(142)
    R, L = 2.62, 5.0
    m = p.mark()
    spun(p, [(2.0, 0), (2.10, 0.9, "#3d6a9c", KNIT), (2.16, 2.0, "#4576a8", KNIT), (2.10, 3.2, "#3d6a9c", KNIT), (2.02, L - 0.7, "#4576a8", KNIT)], 34, 0, 0, 0.35, sharp=60)
    for z0_, s in ((0.0, -1), (L - 0.35, 1)):                               # two rims of turned wood
        prof = [(0, 0), (R - 0.10, 0, "#d9b070", WOOD), (R, 0.08, "#c4955a", WOOD), (R, 0.27, "#c4955a", WOOD), (R - 0.10, 0.35, "#c4955a", WOOD), (1.9, 0.35, "#c4955a", WOOD)]
        if s > 0:
            prof = [(1.9, 0), (R - 0.10, 0, "#c4955a", WOOD), (R, 0.08, "#c4955a", WOOD), (R, 0.27, "#c4955a", WOOD), (R - 0.10, 0.35, "#c4955a", WOOD), (0, 0.35, "#d9b070", WOOD)]
        spun(p, prof, 34, 0, 0, z0_, sharp=30)
    p.group(m).turn(90, "Y").move(-L / 2, 0, 0)
    m = p.mark()
    p.printed("reel_label", 0, 0, 4.3, -0.02, 0, "#d9b070")
    p.sheet(circle(0.62, 20), "#1c1820", t=0, mat=PAPER).move(0, -0.035, 0)
    p.sheet(circle(0.80, 24), GOLD2, t=0.10, mat=TIN, bevel=0.03, holes=[circle(0.60, 20)]).move(0, -0.10, 0)
    p.group(m).turn(-90, "Z").move(-L / 2 - 0.0, 0, 0)
    ring = [(-L / 2 + 0.16, math.cos(math.tau * i / 36) * (R + 0.10), math.sin(math.tau * i / 36) * (R + 0.10)) for i in range(36)]
    p.neon(ring, CYAN, r=0.05, closed=True, glow=6)
    for i in range(0, 36, 6):
        p.box(0.14, 0.14, 0.14, STEEL, mat=TIN, bottom=True).move(ring[i][0], ring[i][1] * 0.985, ring[i][2] * 0.985 - 0.07)
    # the end of the thread has come loose, a tap at the bottom
    p.wire([(0.6, -2.12, 0.1), (0.7, -2.5, -0.9), (0.4, -2.45, -2.1), (0.9, -2.7, -3.2), (0.7, -2.6, -4.1)], 0.045, "#5a8fc4", KNIT, k=5)
    p.stick((1.0, 0, -2.0), (1.0, 0, -3.1), 0.10, STEEL, 8, TIN)
    p.stick((1.0, 0, -3.1), (1.0, -0.5, -3.1), 0.08, STEEL, 8, TIN)
    p.ball(0.13, "#c8453a", 8, 6, PLASTIC).move(1.0, -0.2, -2.92)
    yield whole(p).move(47.3, 81.8, B1 + 5.45 + R)
    p = fresh(143)
    planted(p, 0.34, 0.38, "#8f98ab", TIN, 14, 48.3, 81.25, B1, r2=0.40, lid="#2b4a66")
    yield p


FAN = (44.9, 95.3, B1 + 1.7 + 1.72)                                          # its hub; the blades turn there


def _fan():
    """It keeps the street cool. Nobody has asked it to."""
    x0, x1, y0, y1, z0, z1 = solid("roof.fan")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    p = fresh(148)
    p.box(x1 - x0, y1 - y0, z1 - z0 - 0.10, "#5f8f94", mat=TIN, side="#527d84")
    p.box(x1 - x0 + 0.14, y1 - y0 + 0.14, 0.12, "#3d6068", mat=TIN, bottom=True, top="#7fb0b4").move(0, 0, z1 - z0 - 0.12)
    for yaw in (0, 90, 180, 270):
        m = p.mark()
        p.sheet(rrect(1.9, 0.9, 0.06, 0, 0.45), "#22303a", t=0, mat=PAPER).move(0, -0.012, 0)
        for j in range(4):
            p.sheet(rect(1.86, 0.13, 0, 0.50 + 0.215 * j), "#7fb0b4", t=0.02, mat=TIN, bevel=0).turn(30, "X", (0, 0, 0.56 + 0.215 * j)).move(0, -0.05, 0)
        p.sheet(rect(2.5, 0.20, 0, 0.10), "#c99a1f", t=0, mat=STRIPE, scale=1.6).move(0, -0.014, 0)
        p.group(m).move(0, -(y1 - y0) / 2, 0).turn(yaw, "Z")
    p.box(0.34, 0.5, 0.42, IRON, mat=TIN, bottom=True).move(0, 0.42, z1 - z0)
    p.stick((0, 0.42, z1 - z0 + 0.4), (0, 0.42, FAN[2] - z0), 0.13, IRON, 9, TIN)
    m = p.mark()                                                               # the motor and the cage; it looks west
    spun(p, [(0, 0), (0.36, 0.05, "#5f8f94", TIN), (0.42, 0.25, "#5f8f94", TIN), (0.40, 0.62, "#527d84", TIN), (0.20, 0.78, "#527d84", TIN), (0, 0.80, "#527d84", TIN)], 16, sharp=40)
    p.group(m).turn(-90, "X").move(0, 0.10, 0)
    R = 1.62
    rings = [(R, -0.20), (R, 0.12), (R * 0.72, -0.34), (R * 0.40, -0.40)]
    for rr, yy in rings:
        p.wire([(math.cos(math.tau * i / 26) * rr, yy, math.sin(math.tau * i / 26) * rr) for i in range(26)], 0.030, "#d9dde6", TIN, closed=True, k=4)
    for i in range(16):
        a = math.tau * i / 16
        u = Vector((math.cos(a), 0, math.sin(a)))
        p.wire([tuple(u * 0.16 + Vector((0, -0.42, 0))), tuple(u * R * 0.72 + Vector((0, -0.34, 0))), tuple(u * R + Vector((0, -0.20, 0))), tuple(u * R + Vector((0, 0.12, 0)))] + ([tuple(u * 0.36 + Vector((0, 0.26, 0)))] if i % 2 == 0 else []), 0.014, "#c3c8d4", TIN, k=3)
        borrow(p)
    p.sheet(circle(0.20, 14), "#c8453a", t=0.06, mat=PLASTIC, bevel=0.02).move(0, -0.48, 0)
    p.group(m).move(0, 0, FAN[2] - z0)
    yield whole(p).turn(-90, "Z").move(cx, cy, z0)


def _loft():
    """A loft for paper cranes on the chimney: warm feet all winter."""
    x0, x1, y0, y1, z0, z1 = solid("roof.chimney")
    w, h = x1 - x0, z1 - z0
    p = fresh(149)
    r = random.Random(4)
    tones = [shade(r.choice(("#a8604c", "#b9704e", "#9a5344", "#c07e58")), r.uniform(0.92, 1.08)) for _ in range(40)]
    for yaw in (0, 90, 180, 270):
        m = p.mark()
        rows = 11
        for j in range(rows):
            off = 0.0 if j % 2 else 0.275
            xs = sorted({-w / 2, w / 2} | {-w / 2 + off + 0.55 * i for i in range(1, 5) if -w / 2 + 0.05 < -w / 2 + off + 0.55 * i < w / 2 - 0.05})
            hh = (h - 0.3) / rows
            X, k = [], []
            for a, b in zip(xs, xs[1:]):
                X += [a + 0.012, b - 0.012]
            grid(p, X, [j * hh + 0.012, (j + 1) * hh - 0.012], lambda x, z, i, jj, j=j: tones[(i * 7 + j * 5 + yaw // 90) % 40] if i % 2 == 0 else None, y=-0.03)
        p.sheet(rect(w, h - 0.3), "#5d4038", t=0, mat=PAPER)
        p.group(m).move(0, -w / 2, 0).turn(yaw, "Z")
    p.box(w + 0.36, w + 0.36, 0.30, "#8a6a4a", mat=WOOD, bottom=True, top="#a98458").move(0, 0, h - 0.30)
    # the house: round doors, a perch at each, a roof of teal shingles
    m = p.mark()
    p.box(1.9, 1.9, 1.5, "#e2cda0", mat=WOOD, side="#d6bf90")
    for yaw in (0, 90, 180, 270):
        k = p.mark()
        for x, z in ((-0.5, 0.95), (0.5, 0.95), (0, 0.42)) if yaw != 90 else ((-0.5, 0.95), (0.5, 0.95), (-0.5, 0.36), (0.5, 0.36)):
            p.sheet(circle(0.19, 14, x, z), "#241a20", t=0, mat=PAPER).move(0, -0.012, 0)
            p.sheet(circle(0.25, 14, x, z), "#b5554f", t=0.04, mat=PAPER, bevel=0.01, holes=[circle(0.185, 14, x, z)]).move(0, -0.05, 0)
            p.stick((x, 0.02, z - 0.27), (x, -0.30, z - 0.27), 0.022, OAK, 5, WOOD)
            borrow(p)
        p.group(k).move(0, -0.95, 0).turn(yaw, "Z")
    for s in (-1, 1):
        k = p.mark()
        for j in range(4):
            p.sheet(scallop_row(2.5, 0.42, 7), shade(TEALB, 1.05 - 0.06 * j), t=0.03, mat=PAPER, bevel=0.008, back=True).move(0, -0.02 * j, 0.32 * j - 0.12)
        p.group(k).turn(-52, "X").move(0, -1.12, 1.42)
        if s > 0:
            p.turn(180, "Z")
    for s in (-1, 1):
        q = [(s * 0.95, -0.95, 1.5), (s * 0.95, 0.95, 1.5), (s * 0.95, 0, 2.24)]
        p._face([p.bm.verts.new(v) for v in (q if s > 0 else q[::-1])], "#d6bf90", WOOD, ((0, 0), (0.3, 0), (0.15, 0.1)))
    p.stick((-1.3, 0, 2.30), (1.3, 0, 2.30), 0.07, OAK3, 7, WOOD)
    p.stick((0, 0, 2.3), (0, 0, 3.3), 0.03, IRON, 5, TIN)
    p.sheet(arrow(0.9, 0.36, 0, 3.12), GOLD, t=0.03, mat=TIN, bevel=0.008, back=True)
    p.group(m).move(0, 0, h)
    k = p.mark()
    p.sheet(rrect(1.52, 0.74, 0.04, 0, 0), OAK3, t=0.05, mat=WOOD, bevel=0.015, back=True)
    p.printed("loft_sign", 0, 0.37, 0.66, -0.015, 0, CREAM)
    p.group(k).turn(-90, "Z").move(-w / 2 - 0.10, 0, h * 0.62)
    yield whole(p).move((x0 + x1) / 2, (y0 + y1) / 2, z0)


def scallop_row(w, h, n):
    """A row of shingles."""
    out = [(-w / 2, h), (-w / 2, 0.1)]
    for i in range(n):
        a = -w / 2 + w * i / n
        out += [(a + w / n * 0.2, 0.02), (a + w / n * 0.5, -0.02), (a + w / n * 0.8, 0.02), (a + w / n, 0.1)]
    return (out + [(w / 2, h)])[::-1]


# =================================================================================================================================
# The slide: an awning, let down into the plaza
# =================================================================================================================================
def slide():
    x0, x1, y0, y1, z0, z1 = solid("roof.slide")
    dn = lambda t: Vector((0, y0 + (y1 - y0) * t, z1 + (z0 - z1) * t))
    red, cream = "#c23f38", "#f0dfb8"
    p = fresh(160)
    n = 9
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    before = p._begin()
    k = 1.0 / METRES[DENIM]
    m = 14
    rows = []
    for j in range(m + 1):
        q = dn(j / m)
        rows.append([p.bm.verts.new((x, q.y, q.z - 0.035 * math.sin(math.pi * (i / n)))) for i, x in enumerate(xs)])
    for j in range(m):
        for i in range(n):
            f = p._face((rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1])[::-1], (red, cream)[i % 2], DENIM, [(v.co.x * k, v.co.y * k) for v in (rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1])[::-1]])
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
    p._end(before)
    yield p
    # --- its rails of poles, and the hem with scallops outside them
    p = fresh(161)
    for s, x in ((-1, x0 - 0.10), (1, x1 + 0.10)):
        a, b = dn(-0.01), dn(1.0)
        off = Vector((x, 0, 0))
        p.stick(a + off + Vector((0, 0, 0.86)), b + off + Vector((0, 0, 0.72)), 0.065, "#e0b26c", 8, WOOD)
        p.stick(a + off + Vector((0, 0, 0.04)), b + off + Vector((0, 0, 0.02)), 0.075, "#caa05c", 8, WOOD)
        for i in range(7):
            q = dn(0.02 + 0.96 * i / 6) + off
            p.stick((q.x, q.y, 0), q + Vector((0, 0, 0.88 - 0.12 * i / 6)), 0.055, OAK2, 7, WOOD)
            p.ball(0.085, GOLD, 8, 5, TIN).move(q.x, q.y, q.z + 0.92 - 0.12 * i / 6)
            borrow(p)
        c = 13                                                          # the hem
        for i in range(c):
            q0, q1 = dn(i / c), dn((i + 1) / c)
            d = q1 - q0
            col = (red, cream)[i % 2]
            pts = [q0, q1] + [q0 + d * (1 - u) - Vector((0, 0, 0.34 * math.sin(math.pi * u) ** 0.6)) for u in (0.12, 0.32, 0.5, 0.68, 0.88)]
            for flip in (0, 1):
                vs = [p.bm.verts.new((x + s * 0.05, v.y, v.z)) for v in pts]
                f = p._face(vs[::-1] if flip else vs, shade(col, 0.85 if flip else 1.0), DENIM, [(v.co.y * k, v.co.z * k) for v in (vs[::-1] if flip else vs)])
    yield p
    # --- what carries it: poles and crosses, and somebody who lives underneath
    p = fresh(162)
    for s, x in ((-1, x0 - 0.02), (1, x1 + 0.02)):
        for i in range(5):
            a, b = dn(0.02 + 0.16 * i), dn(0.02 + 0.16 * (i + 1))
            m = p.mark()
            la, lb = a.y - y0, b.y - y0
            bar(p, (la, 0.05), (lb, b.z - 0.1), 0.12, 0.05, "#caa05c", y=0.0)
            if a.z > 1.6:
                bar(p, (la, a.z - 0.1), (lb, 0.05), 0.12, 0.05, "#b98d4c", y=0.05)
            p.group(m).turn(90, "Z").move(x, y0, 0)
    p.sheet(rect(x1 - x0, 6.0), "#2b2434", t=0, mat=PAPER).turn(180, "Z").move((x0 + x1) / 2, y0 + 0.12, 0)
    yield p
    p = fresh(163)                                                       # a mattress, a lamp, and two eyes
    m = p.mark()
    p.sheet(rrect(1.5, 2.4, 0.2, 0, -1.2), "#6a86a8", t=0.22, mat=DENIM, bevel=0.06).lay(0, 0, 0.24)
    p.group(m).move(36.6, 102.2, 0)
    parcel(p, 36.6, 101.4, 0.24, 1.0, 0.75, 0.85, "#c49c56", 100, labels=())
    m = p.mark()
    p.eye(-0.2, 0.55, 0.14, -0.40, "#2fa37a", n=14)
    p.eye(0.2, 0.57, 0.16, -0.40, "#2fa37a", n=14)
    p.sheet(rect(1.5, 0.62, 0, 0.02), WHITE, t=0.06, mat=TARTAN, bevel=0.02).move(0, -0.50, 0)
    p.group(m).turn(100, "Z").move(36.6, 101.4, 0.24)
    p.stick((36.4, 103.6, 4.4), (36.4, 103.6, 2.6), 0.012, INK, 4, PLASTIC)
    pea(p, 36.4, 103.6, 2.5, 0.11, WARM, 5)
    yield p
    # --- the gate above: this way down, sitting
    p = fresh(164)
    for x in (x0 + 0.12 - 0.27, x1 - 0.12 + 0.27):
        p.stick((x, 99.8, B1 + 1.3), (x, 99.8, B1 + 4.5), 0.075, "#e0b26c", 8, WOOD)
        p.ball(0.12, GOLD, 9, 6, TIN).move(x, 99.8, B1 + 4.6)
    yy = 99.8
    m = p.mark()
    p.sheet(rrect(4.7, 1.24, 0.14, 0, 0), KRAFT, t=0.12, bevel=0.03, back=True).move(0, -0.06, 0)
    p.sheet(rrect(4.46, 1.0, 0.1, 0, 0.12), MIDN, t=0.03, mat=PAPER, bevel=0.012).move(0, -0.09, 0)
    words(p, "PLAZA", 0.86, CREAM, -0.75, -0.105, 0.36, "Shrikhand-Regular", res=2)
    words(p, "please sit", 0.42, "#ffd58a", 1.35, -0.105, 0.44, "GochiHand-Regular", res=2)
    p.sheet([(1.0, 0.36), (1.75, 0.36), (1.375, 0.16)][::-1], "#ffd58a", t=0, mat=PAPER).move(0, -0.105, 0)
    marquee(p, rrect(4.6, 1.14, 0.12, 0, 0.05), CANDLE, 0.36, 0.055, y=-0.10, glow=4.5)
    p.group(m).move((x0 + x1) / 2, yy, B1 + 3.35)
    yield p
    # --- where one lands
    p = fresh(165)
    p.sheet(rrect(4.6, 2.3, 0.4, 0, -1.15), "#4a6fa0", t=0.13, mat=DENIM, bevel=0.05).lay(36, 114.1, 0.14)
    p.stitch([(x + 36, z + 114.1) for x, z in rrect(4.2, 1.9, 0.3, 0, -0.95)], 0, CREAM, 0.16, 0.12, 0.03).lay(0, 0, 0.155)
    words(p, "WELL DONE", 0.62, CREAM, 0, 0, 0, "Shrikhand-Regular", res=1).lay(36, 113.9, 0.157)
    yield p


# =================================================================================================================================
# The great sign. It stands for eighty years, and then it is a bridge
# =================================================================================================================================
SIGN_H, SIGN_W, SIGN_T = 30.4, 4.2, 0.5


def sign():
    """Thirty metres of LOST? ASK THE MOON. Its front looks at the audience, its back is what one walks on once it has fallen, face down.
    Origin in the middle of its lower edge; the back is flat at y = 0.25, what lies on it sticks out 8 cm at most."""
    p = fresh(300)
    H, W, t = SIGN_H, SIGN_W, SIGN_T / 2
    yf = -t
    # --- the board, its frame and its edges
    p.sheet(rect(W, H), "#241c4c", t=0.06, mat=PAPER, bevel=0).move(0, yf + 0.06, 0)
    for s in (-1, 1):
        p.sheet(rect(0.26, H, s * (W / 2 - 0.13), 0), "#b5405a", t=0.10, mat=CARD, bevel=0.03, side_mat=PAPER).move(0, yf - 0.02, 0)
    for z in (0, H - 0.26, 26.24, 16.0, 13.10, 4.86):
        p.sheet(rect(W - 0.52, 0.26 if z in (0, H - 0.26) else 0.10, 0, z), "#b5405a" if z in (0, H - 0.26) else GOLD2, t=0.10, mat=CARD, bevel=0.03, side_mat=PAPER).move(0, yf - 0.02, 0)
    for s in (-1, 1):                                                   # the cut edge all round: two sheets of board
        k = p.mark()
        fluted(p, 0, H, 0, SIGN_T - 0.02, 0.05, KRAFT, 2, bottom=False, frame=0.03)
        p.group(k).turn(-90, "Y").turn(90 * s, "Z").move(s * (W / 2 - 0.04), s * (t - 0.01), 0)
    p._quad((-W / 2, -t, 0), (0, SIGN_T, 0), (W, 0, 0), OAK3, WOOD)
    p._quad((-W / 2, -t, H), (W, 0, 0), (0, SIGN_T, 0), OAK2, WOOD)
    # --- the Moon, as the sign painter remembered her
    c = (0, 28.16)
    p.sheet(circle(1.66, 34, *c), "#f3dfa8", t=0.10, mat=PAPER, bevel=0.03).move(0, yf - 0.10, 0)
    for dx, dz, rr in ((-0.95, 0.75, 0.24), (0.85, 0.95, 0.18), (1.1, -0.35, 0.22), (-0.75, -1.0, 0.16)):
        p.sheet(circle(rr, 12, c[0] + dx, c[1] + dz), "#dcc182", t=0, mat=PAPER).move(0, yf - 0.112, 0)
    p.eye(-0.52, 28.24, 0.32, yf - 0.11, "#4a78d0", n=18)
    p.eye(0.55, 28.28, 0.36, yf - 0.11, "#4a78d0", n=18)
    p.neon(_bow(0.02, 27.52, 0.52, 0.34, 200, 340, 8), "#ff5fa8", r=0.05, y=yf - 0.20, glow=4)
    p.neon(circle(1.80, 36, *c), "#ffe0a0", r=0.05, y=yf - 0.12, closed=True, glow=5)
    # --- the letters, one below the other and as wide as the board: from down the street one sees them from the side
    h, pitch, wide = 1.72, 2.02, 2.55
    for i, ch in enumerate("LOST?"):
        w = STROKES[ch][0]
        tubes(p, ch, h, "#ff3f8e", 0, 24.30 - pitch * i, yf - 0.02, 0.075, wide / h / w, 0, 4.4, "#ffc0da", phase=0.05 + 0.03 * i)
    tubes(p, "ASK", 1.06, "#ffb03a", 0, 14.72, yf - 0.02, 0.06, 1.25, 0.26, 4.6, phase=0.23)
    tubes(p, "THE", 1.06, "#ffb03a", 0, 13.38, yf - 0.02, 0.06, 1.25, 0.26, 4.6, phase=0.23)
    for i, ch in enumerate("MOON"):
        w = STROKES[ch][0]
        tubes(p, ch, h, "#8fe9ff", 0, 11.12 - pitch * i + 0.02, yf - 0.02, 0.075, wide / h / w, 0, 4.4, "#e8fbff", phase=0.31 + 0.03 * i)
    # --- an arrow of bulbs, down and round the corner, to where the plaza is
    o = [(0.35, 4.55), (0.35, 2.75), (-0.55, 2.75), (-0.55, 3.45), (-1.62, 2.10), (-0.55, 0.75), (-0.55, 1.45), (1.65, 1.45), (1.65, 4.55)]
    p.sheet(o, "#e8a42a", t=0.08, bevel=0.03, side_mat=PAPER).move(0, yf - 0.08, 0)
    marquee(p, inset(o[::-1], 0.16), "#fff0c0", 0.42, 0.075, y=yf - 0.09, glow=3.8)
    # --- two rows of bulbs along its edges: a frame while it stands, a runway once it lies
    n = 30
    for i in range(n):
        z = H - 0.5 - (H - 1.0) * i / (n - 1)
        for s in (-1, 1):
            m = p.mark()
            ph = 2.0 + (i % 5) / 5.0
            p.ball(0.085, CANDLE, 7, 4, NEON).move(s * (W / 2 + 0.12), 0.12, z)
            for f in {f for v in p.last for f in v.link_faces}:
                for l in f.loops:
                    l[p.aux].uv = (ph, 0.5)
            p.halo(s * (W / 2 + 0.12), z, 0.42, CANDLE, 0.12, power=0.8, phase=ph)
            p.box(0.13, 0.07, 0.07, "#5d6170", mat=TIN, bottom=True).move(s * (W / 2 + 0.04), 0.12, z - 0.035)
            borrow(p)
            p.group(m)
    # --- behind the letters, or above them: slats, boards, cables, whatever was at hand
    k = p.mark()
    r = random.Random(77)
    # the tubes shine up through the cracks: pink, amber, blue, as the words go
    grid(p, [-W / 2 + 0.12, W / 2 - 0.12], [0.1, 4.6, 14.2, 17.2, H - 0.1], lambda x, z, i, j: ("#7a5a2a", "#a03468", "#a8762c", "#2f7f9c")[j], y=0.0)
    p.lay(0, 0, -0.06)
    pulse(p, 0.137)
    for i, (x, w, col) in enumerate(((-1.62, 0.92, "#b98a55"), (-0.72, 0.86, "#a97b4a"), (0.14, 0.84, "#c29560"), (0.98, 0.82, "#ad8050"), (1.70, 0.76, "#b98a55"))):
        cuts = [0.0]
        while cuts[-1] < H - 4.5:
            cuts.append(cuts[-1] + r.uniform(3.6, 6.8))
        cuts = cuts[:-1] + [H] if H - cuts[-1] < 2.5 else cuts + [H]
        for a, b in zip(cuts, cuts[1:]):
            p.sheet(rect(b - a - 0.03, w - 0.03, (a + b) / 2, -w / 2), shade(col, r.uniform(0.86, 1.1)), t=0.03, mat=WOOD, bevel=0.012).lay(0, 0, 0)
            p.turn(90, "Z").move(x, 0, 0)
    for i in range(13):                                                # slats across
        y = 1.1 + 2.36 * i
        p.sheet(rrect(3.96, 0.24, 0.05, 0, -0.12, n=2), shade("#7a5636", r.uniform(0.9, 1.12)), t=0.045, mat=WOOD, bevel=0.015).lay(0, y, 0.045)
        for x in (-1.75, -0.35, 1.1, 1.8):
            p.sheet(circle(0.032, 6, x, y), "#c9ced8", t=0, mat=TIN).lay(0, 0, 0.048)
    # tin plates over the worst places
    for x, y, w, d, a in ((-0.9, 5.3, 1.3, 0.9, 7), (1.15, 11.6, 1.1, 1.3, -5), (-1.1, 17.6, 1.5, 1.0, 3), (0.8, 24.1, 1.2, 0.9, -8)):
        p.sheet(rrect(w, d, 0.05, 0, -d / 2, n=2), "#98a1b2", t=0.02, mat=TIN, bevel=0.008).lay(x, y, 0.066, a)
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.sheet(circle(0.035, 6, sx * (w / 2 - 0.09), sy * (d / 2 - 0.09)), "#5d6170", t=0.012, mat=TIN, bevel=0).lay(x, y, 0.08, a)
    # a socket behind every letter, and the cable that feeds them all
    socks = [2.2] + [H - 24.30 - h / 2 + pitch * i for i in range(5)] + [15.2, 16.5] + [H - 11.14 - h / 2 + pitch * i for i in range(4)] + [28.2]
    for i, y in enumerate(socks):
        p.box(0.34, 0.24, 0.075, "#3b3a4a", mat=PLASTIC).move(-1.30, y, 0.0)
        p.box(0.16, 0.10, 0.09, "#c8453a", mat=PLASTIC).move(-1.30, y, 0.0)
        borrow(p)
    for a, b in zip(socks, socks[1:]):
        p.wire([(-1.30, a + 0.1, 0.035), (-1.22 + 0.10 * math.sin(a * 3), (a + b) / 2, 0.05), (-1.30, b - 0.1, 0.035)], 0.030, INK, PLASTIC, k=4)
    p.wire([(-1.30, socks[-1], 0.035), (-1.0, socks[-1] + 0.8, 0.05), (-1.1, H - 0.1, 0.04)], 0.030, INK, PLASTIC, k=4)
    # words for whoever gets up here
    p.printed("not_a_floor", 0.36, 3.05, 0.62, 0, 0, OAK).lay(0, 0, 0.036)
    p.printed("not_a_floor", 0.36, 20.4, 0.62, 0, 0, OAK).lay(0, 0, 0.036)
    p.printed("chalk_this_way", 0, 0, 0.62, 0, 0, OAK).lay(0.75, 8.7, 0.036, 90)
    p.printed("chalk_this_way", 0, 0, 0.62, 0, 0, OAK).lay(0.55, 14.6, 0.036, 90)
    p.sheet(rrect(1.16, 0.72, 0.04, 0, -0.36, n=2), "#c7ccd6", t=0.015, mat=TIN, bevel=0.0).lay(0.7, 26.6, 0.065, -4)
    p.printed("sign_label", 0, 0, 0.66, 0, 0, STEEL).lay(0.7, 26.6, 0.08, -4)
    for x in (-1.93, 1.93):                                             # here it ends, on both sides
        p._quad((x - 0.14, 0.02, 0.058), (0.28, 0, 0), (0, H - 0.04, 0), "#c99a1f", STRIPE, 1.4)
    p.group(k).turn(-90, "X").move(0, t, H)
    return p


def sign_rope():
    """A metre of the rope that has held it, origin on top. It is laid from three strands."""
    p = fresh(301)
    n = 10
    for s in range(3):
        a0 = math.tau * s / 3
        p.wire([(math.cos(a0 + math.tau * i / n) * 0.032, math.sin(a0 + math.tau * i / n) * 0.032, -i / n) for i in range(n + 1)], 0.034, ("#d8bb84", "#cdae76", "#c4a36a")[s], KNIT, k=5)
    return p


# =================================================================================================================================
# The plaza: a floor like the back of a parcel, stamped once, enormously; houses like the boxes of a theatre
# =================================================================================================================================
MX, MY = 15.0, 117.8                                          # the monument, and the middle of the postmark
PAVE, INKED = "#a8917a", "#4b4470"


def annulus(p, r0, r1, n, color, a0=0.0, a1=360.0, z=0.0, mat=PAPER, every=1):
    """A ring lying on the ground, or a part of one. every: only each so many of its pieces."""
    before = p._begin()
    k = 1.0 / METRES[mat]
    full = abs(a1 - a0) >= 359.9
    pt = lambda r, i: (math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r)
    rows = [[p.bm.verts.new((*pt(r, i), z)) for r in (r0, r1)] for i in range(n if full else n + 1)]
    for i in range(n):
        if i % every:
            continue
        a, b = rows[i], rows[(i + 1) % len(rows)]
        q = (a[0], a[1], b[1], b[0])
        p._face(q, color(i) if callable(color) else color, mat, [(v.co.x * k, v.co.y * k) for v in q])
    return p._end(before)


def plaza_floor():
    r = random.Random(61)
    p = fresh(400)
    # flagstones of board, four metres square, a darker walk along the houses
    x0, x1, y0, y1 = -9.0, 39.0, 95.0, 146.0
    nx, ny = 12, 13
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            c, d = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            if a > 4 and b < 26 and c > 139.5:
                continue                                          # the porch stands there
            rim = i in (0, nx - 1) or j == ny - 1
            p.sheet(rect(b - a - 0.03, d - c - 0.03, (a + b) / 2, c + 0.015), shade("#85738a" if rim else PAVE, r.uniform(0.95, 1.05)), t=0.08, bevel=0.022, turned=(i + j) % 2 == 1)
        yield whole(p).lay(0, 0, 0)
        p = fresh(401 + i)
    under(p, x0, x1, y0, y1, 0.02, "#2b2434")
    yield p
    # --- the postmark
    p = fresh(420)
    annulus(p, 17.3, 17.85, 72, INKED, z=0.012)
    annulus(p, 12.35, 12.62, 60, INKED, z=0.012)
    annulus(p, 8.7, 11.7, 96, INKED, z=0.012, every=4)             # rays
    annulus(p, 8.1, 8.35, 48, INKED, z=0.012)
    yield whole(p).move(MX, MY, 0)
    p = fresh(421)
    say = "DEAD LETTER OFFICE * BOXTOWN NIGHT POST * "
    for i, ch in enumerate(say):
        if ch == " ":
            continue
        a = 90 + 360.0 * (8.5 - i) / len(say)
        k = p.mark()
        if ch == "*":
            p.sheet(star(1.15, 0.50, 5, 0, 1.2), INKED, t=0, mat=PAPER)
        else:
            words(p, ch, 3.5, INKED, 0, 0, 0, "BarlowCondensed-Bold", res=1, lim=20)
        p.group(k).lay(0, 13.72, 0.012).turn(a - 90, "Z").move(MX, MY, 0)
    yield p
    # --- puddles: cellophane somebody dropped, letters somebody dropped
    p = fresh(422)
    for x, y, s, a in ((-5.4, 113.4, 1.5, 20), (24.6, 103.6, 1.7, -30), (31.6, 127.4, 1.4, 70), (3.6, 103.0, 1.3, 10), (-3.2, 128.2, 1.6, 140), (20.4, 129.8, 1.2, 100)):
        o = smooth([(math.cos(math.tau * i / 9) * s * r.uniform(0.7, 1.25), math.sin(math.tau * i / 9) * s * 0.62 * r.uniform(0.7, 1.25)) for i in range(9)], 2)
        p.sheet(o, "#3a3560", t=0, mat=GLASS).lay(x, y, 0.016, a)
    yield p
    p = fresh(423)
    for i in range(26):
        x, y = r.uniform(-8, 38), r.uniform(97, 144)
        if 3 < x < 27 and y > 134.5 or 9 < x < 21 and 113 < y < 122.5 or 33.4 < x < 38.6 and y < 116.5:
            continue
        w, d = r.choice(((0.62, 0.40), (0.70, 0.46), (0.54, 0.54)))
        c = r.choice(("#f0e2c4", "#e2c9a0", "#e5b9b0", "#c6d5e2"))
        nm = r.choice(("env_a", "env_b", "env_c", None, None))
        a = r.uniform(0, 360)
        p.sheet(rect(w, d, 0, -d / 2), c, t=0.01, mat=PAPER, bevel=0).lay(x, y, 0.028, a)
        if nm:
            p.printed(nm, 0, 0, d * 0.97, 0, 0, c, w=w * 0.97).lay(x, y, 0.040, a)
    # a lid in the ground: the short way up
    p.sheet(circle(0.95, 26), "#5d6170", t=0.03, mat=TIN, bevel=0.012).lay(-1.6, 126.2, 0.034)
    for i in range(3):
        annulus(p, 0.24 + 0.22 * i, 0.34 + 0.22 * i, 20, "#8b90a0", z=0.042, mat=TIN)
        p.move(-1.6, 126.2, 0)
    yield p


# --- everybody who has a seat ------------------------------------------------------------------------------------------------------------------
def guest(p, k, r):
    """Somebody in a box of the theatre: whatever has eyes and could get a ticket. Stands on z = 0, about 1.3 m wide."""
    m = p.mark()
    iris = ("#5aa0c8", "#e0902a", "#2fa37a", "#8a5ad0", "#c8453a")[r.randint(0, 4)]
    kind = k % 6
    if kind == 0:                                                       # a parcel with a bow
        c = r.choice(("#c49c56", "#b98a55", "#d0a866"))
        p.box(1.15, 0.7, 1.25, c, back=False)
        p.box(0.16, 0.74, 1.27, "#c8606f", mat=PAPER, back=False)
        for s in (-1, 1):
            p.sheet(smooth([(0, 0), (s * 0.34, 0.30), (s * 0.46, 0.05)], 2)[::s], "#c8606f", t=0.06, mat=PAPER, bevel=0).move(0, -0.1, 1.25)
        e, z, d = 0.25, 0.86, -0.36
    elif kind == 1:                                                     # a tin in a top hat
        c = r.choice(("#aab2c2", "#d9b45a", "#7fa7a4"))
        p.tube(0.52, 1.3, c, 12, mat=TIN)
        p.tube(0.53, 0.5, r.choice(("#b5405a", "#2f6ea8", "#3f8f6a")), 12, mat=PAPER, open_=True).move(0, 0, 0.18)
        p.tube(0.56, 0.05, "#2a2436", 12, mat=DENIM).move(0, 0, 1.32)
        p.tube(0.34, 0.5, "#2a2436", 10, mat=DENIM).move(0, 0, 1.36)
        e, z, d = 0.21, 0.96, -0.53
    elif kind == 2:                                                     # a letter who dressed up
        p.sheet(rect(1.35, 0.95, 0, 0.25), "#f0dfb8", t=0.08, mat=PAPER, bevel=0.02)
        p.sheet([(-0.66, 1.18), (0, 0.66), (0.66, 1.18)], "#dcc593", t=0.03, mat=PAPER, bevel=0).move(0, -0.03, 0)
        p.sheet(star(0.15, 0.07, 5, 0.45, 0.46), GOLD, t=0.02, mat=FOIL, bevel=0).move(0, -0.03, 0)
        p.ball(0.10, "#c8606f", 7, 5, KNIT).move(-0.4, 0, 1.28)
        e, z, d = 0.27, 0.88, -0.07
    elif kind == 3:                                                     # a lady: a bottle with a boa
        c = r.choice(("#3f8f6a", "#a8522c", "#6a5ab8"))
        spun(p, [(0.40, 0), (0.44, 0.7, c, PLASTIC), (0.20, 1.12, c, PLASTIC), (0.17, 1.5, shade(c, 1.2), PLASTIC), (0.22, 1.52, GOLD, TIN), (0.20, 1.66, GOLD, TIN), (0, 1.68, GOLD, TIN)], 12, sharp=40)
        for i in range(8):
            a = math.pi * (1.08 + 0.84 * i / 7)
            p.ball(0.14, "#e58f9c", 6, 4, KNIT).move(math.cos(a) * 0.42, math.sin(a) * 0.42, 0.62 + 0.05 * (i % 2))
        e, z, d = 0.19, 0.93, -0.36
    elif kind == 4:                                                     # twins again; they get in everywhere
        for s, c in ((-1, "#d9823c"), (1, "#3f8f8a")):
            p.box(0.50, 0.4, 0.95 + 0.16 * s, c, mat=PAPER, back=False).move(s * 0.31, 0, 0)
            p.eye(s * 0.31, 0.66 + 0.12 * s, 0.17, -0.20, iris, n=12)
        e = 0
    else:                                                                # a cushion with an opinion
        p.ball(0.62, r.choice(("#8a5a9c", "#c98f3a", "#4a78a0")), 12, 8, KNIT, squash=0.86).move(0, 0, 0.55)
        p.sheet(smooth([(-0.34, 0), (0.34, 0), (0.12, 0.42), (-0.12, 0.42)], 1), "#2a2436", t=0.2, mat=DENIM, bevel=0.03).move(0, -0.1, 1.05)
        e, z, d = 0.24, 0.66, -0.56
    if e:
        q = r.uniform(0.16, 0.21)
        p.eye(-e, z, q, d, iris, n=12)
        p.eye(e, z + r.uniform(-0.04, 0.04), q * r.uniform(0.85, 1.2), d, iris, n=12)
        if r.random() < 0.35:                                           # opera glasses
            p.stick((e + 0.55, d + 0.1, 0.2), (e + 0.30, d - 0.30, z - 0.1), 0.03, GOLD, 5, TIN)
    return p.group(m)


def cheeks(p, o, y0, y1, color, mat=PAPER):
    """The inside of an arch whose outline is o (archway()): from its right foot over the top to its left one."""
    before = p._begin()
    k = 1.0 / METRES[mat]
    rows = [(p.bm.verts.new((u, y0, v)), p.bm.verts.new((u, y1, v))) for u, v in o[1:] + [o[0]]]
    run = 0.0
    for a, b in zip(rows, rows[1:]):
        l = (b[0].co - a[0].co).length
        f = p._face((a[0], b[0], b[1], a[1]), color, mat, ((y0 * k, run * k), (y0 * k, (run + l) * k), (y1 * k, (run + l) * k), (y1 * k, run * k)))
        f.smooth = True
        run += l
    return p._end(before)


def theatre_box(p, x, z, w, h, C, r, who=None, out=1.25):
    """One box: an arch in the wall with a warm room behind it, drapes, a bulging front. x: its middle, z: its floor. p faces the plaza."""
    m = p.mark()
    d = 0.85
    o = archway(w, h, x, z, 8, 0.55)
    # the room: dark red paper, a lamp somewhere above
    p.sheet(rect(w + 0.1, h, x, z), C["room"], t=0, mat=PAPER).move(0, d, 0)
    cheeks(p, o, -0.02, d, shade(C["room"], 0.9))
    p.sheet(offset(o, 0.24), C["trim"], t=0.14, mat=PAPER, bevel=0.03, holes=[o]).move(0, -0.14, 0)
    p.sheet(rrect(0.42, 0.52, 0.08, x, z + h - 0.02, n=2), C["gold"], t=0.10, mat=PAPER, bevel=0.04).move(0, -0.22, 0)
    # drapes
    for s in (-1, 1):
        a, b = x + s * w / 2, x + s * (w / 2 - 0.30 * w)
        n = 7
        top = z + h * 0.93
        V = []
        for t, k in ((0, 1.0), (0.30, 0.86), (0.55, 0.42), (0.68, 0.30), (1.0, 0.52)):
            V.append([(a + (b - a) * k * i / n, 0.10 - 0.07 * math.cos(i * 2.7), top + (z - top) * t) for i in range(n + 1)])
        bf = p._begin()
        R = [[p.bm.verts.new(v) for v in row] for row in V]
        for j in range(4):
            for i in range(n):
                q = [R[j][i], R[j + 1][i], R[j + 1][i + 1], R[j][i + 1]]
                if s > 0:
                    q = q[::-1]
                f = p._face(q, C["cloth"], KNIT, [(v.co.x * 0.4, v.co.z * 0.4) for v in q])
                f.smooth = True
        p._end(bf)
        p.ball(0.10, C["gold"], 6, 4, KNIT).move(x + s * (w / 2 - 0.10 * w), 0.0, z + h * 0.30)
        borrow(p)
    # a pelmet of scallops
    k = 3
    hem = [(x + w / 2, z + h * 0.99), (x - w / 2, z + h * 0.99)]
    for i in range(k):
        a, b = x - w / 2 + w * i / k, x - w / 2 + w * (i + 1) / k
        hem += [(a + (b - a) * u, z + h * 0.80 - 0.26 * math.sin(math.pi * u)) for u in (0.0, 0.25, 0.5, 0.75)]
    hem.append((x + w / 2, z + h * 0.80))
    p.sheet([(a, min(b, z + h - 0.10)) for a, b in hem][::-1], shade(C["cloth"], 1.15), t=0, mat=KNIT).move(0, 0.02, 0)
    p.ball(0.09, "#ffc070", 6, 3, NEON).move(x, 0.42, z + h - 0.42)                       # its lamp
    pulse(p, 0.2)
    if isinstance(who, int):                                                            # those with a letter for a name move: PROPS guest_a ..
        q = p.mark()
        guest(p, who, r)
        p.group(q).size(r.uniform(0.92, 1.08)).move(x + r.uniform(-0.35, 0.35), -out * 0.55, z + 0.62)              # leaning out as far as one may
    # the front, swollen with importance
    n = 8
    way = [(x - w / 2 - 0.30 + (w + 0.60) * i / n, -0.10 - out * math.sin(math.pi * i / n) ** 0.62) for i in range(n + 1)]
    ribbon(p, way, z - 0.10, z + 0.94, C["front"], PAPER, soft=True)
    ribbon(p, [(a, b * 1.0 - 0.05) for a, b in way], z + 0.86, z + 1.04, C["trim"], PAPER, soft=True)
    ribbon(p, [(a, b * 1.0 - 0.05) for a, b in way], z - 0.16, z + 0.06, C["gold"], PAPER, soft=True)
    before = p._begin()                                                     # its rail and its underside
    a_ = [p.bm.verts.new((q[0], q[1] - 0.05, z + 1.04)) for q in way]
    b_ = [p.bm.verts.new((q[0], min(-0.02, q[1] + 0.22), z + 1.04)) for q in way]
    for i in range(n):
        q = (a_[i], a_[i + 1], b_[i + 1], b_[i])
        p._face(q, C["trim"], PAPER, [(v.co.x * 0.2, v.co.y * 0.2) for v in q])
    c_ = [p.bm.verts.new((q[0], q[1], z - 0.16)) for q in way]
    f = p.bm.faces.new(c_[::-1])
    p._paint((f,), shade(C["front"], 0.8), PAPER)
    if f.normal.z > 0:
        f.normal_flip()
    d_ = [p.bm.verts.new((q[0], q[1] + 0.03, z + 0.60)) for q in way] + [p.bm.verts.new((x + s * w / 2, d, z + 0.60)) for s in (1, -1)]      # and its floor, for those who look down on it
    f = p.bm.faces.new(d_)
    p._paint((f,), shade(C["cloth"], 0.9), KNIT)
    if f.normal.z < 0:
        f.normal_flip()
    p._end(before)
    spun(p, [(0, -0.55), (0.14, -0.48, C["gold"], PAPER), (0.34, -0.20, C["trim"], PAPER), (0.60, 0.0, C["trim"], PAPER)], 8, x, -out * 0.42, z - 0.16, sharp=60)
    fine = [(x - w / 2 - 0.30 + (w + 0.60) * i / 16, -0.125 - out * math.sin(math.pi * i / 16) ** 0.62) for i in range(17)]        # a garland, in four swags
    dip = lambda t: z + 0.76 - 0.34 * abs(math.sin(math.pi * t * 4)) ** 0.8
    ribbon(p, fine, lambda t: dip(t) - 0.10, dip, C["gold"], KNIT, soft=True)
    p.sheet(circle(0.17, 9), C["gold"], t=0.06, mat=PAPER, bevel=0.02).move(x, -0.10 - out - 0.10, z + 0.44)
    return p.group(m)


HOUSES = {
    "sand": {"wall": "#d8bd8c", "trim": "#ecd9ae", "gold": "#cf9a3a", "front": "#ead4a2", "cloth": "#7a3560", "room": "#5a2a3c"},
    "cream": {"wall": "#e6d3a8", "trim": "#f3e4c0", "gold": "#d8a43c", "front": "#f0dfb6", "cloth": "#34407e", "room": "#4a2f52"},
    "blue": {"wall": "#4a5a96", "trim": "#e2cda0", "gold": "#d8a43c", "front": "#dcc496", "cloth": "#a34a5c", "room": "#3c2440"},
    "rose": {"wall": "#c98f7c", "trim": "#f0dcb4", "gold": "#d8a43c", "front": "#ecd3a8", "cloth": "#2f6f74", "room": "#43283f"},
}


def arcade(p, x, w, what, C, r):
    """The ground floor of one bay: an arch with something in it. x: its middle."""
    a, h, d = 3.5, 4.75, 0.72
    m = p.mark()
    o = archway(a, h, x, 0.0, 14)
    cheeks(p, o, -0.02, d, shade(C["trim"], 0.82))
    p._quad((x - a / 2, -0.02, 0.012), (a, 0, 0), (0, d + 0.02, 0), "#85738a", CARD)
    p.sheet(offset(o, 0.26), C["trim"], t=0.10, mat=PAPER, bevel=0.03, holes=[[(u, v if v > 0.01 else -0.05) for u, v in o]]).move(0, -0.10, 0)
    p.sheet(rrect(0.5, 0.62, 0.08, x, h - 0.12, n=2), C["gold"], t=0.09, mat=PAPER, bevel=0.04).move(0, -0.17, 0)
    y = d
    if what == "shut":                                                      # a shop, rolled down for the night
        for i in range(11):
            p.sheet(rect(a - 0.06, 0.40, x, 0.04 + 0.42 * i), shade("#8f98ab", 0.9 + 0.12 * (i % 2)), t=0.06, mat=TIN, bevel=0.03).move(0, y - 0.10, 0)
    else:
        p.sheet(rect(a, h, x, 0), shade(C["wall"], 0.72), t=0, mat=PAPER).move(0, y, 0)
    if what == "door":
        c = r.choice(("#7a3f3a", "#2f6f74", "#3a4a86"))
        p.sheet(rrect(1.9, 3.6, 0.06, x, 0.1), c, t=0.10, mat=WOOD, bevel=0.03, turned=True).move(0, y - 0.12, 0)
        for z in (0.45, 2.0):
            p.sheet(rrect(1.4, 1.3, 0.04, x, z), shade(c, 1.18), t=0.05, mat=WOOD, bevel=0.035, turned=True).move(0, y - 0.17, 0)
        p.ball(0.09, GOLD, 8, 5, TIN).move(x + 0.70, y - 0.22, 1.72)
        lit(p, x, 3.86, 1.7, 0.62, r.choice(("#ffb45a", "#ffcf7a")), C["trim"], y - 0.02, 1, sill=False, bars=False)
        p.box(2.4, 0.5, 0.12, STONE3, mat=PAPER).move(x, y - 0.32, 0)
    elif what == "window":
        lit(p, x, 1.25, 2.5, 2.6, r.choice(("#ffb45a", "#ffcf7a", "#ff9a5a")), C["trim"], y - 0.02, 2)
    elif what == "posters":
        names = ["po_opera", "po_lick", "po_quiet", "po_held", "po_lost"]
        r.shuffle(names)
        for i, (u, v, s, g) in enumerate(((-0.82, 1.35, 1.9, -2), (0.78, 1.45, 2.0, 1.5), (0.0, 3.15, 1.2, -4))):
            p.printed(names[i], x + u, 0.3 + v, s, y - 0.03 - 0.012 * i, g, C["wall"])
    elif what == "letters":                                                 # slots for every kind of trouble
        p.sheet(rrect(2.9, 2.7, 0.12, x, 0.7), "#7a3f3a", t=0.14, mat=WOOD, bevel=0.04).move(0, y - 0.16, 0)
        for i, w_ in enumerate(("LOST", "LATE", "LONELY", "OTHER")):
            z = 2.86 - 0.58 * i
            p.sheet(rrect(1.5, 0.16, 0.05, x + 0.42, z, n=2), "#120e14", t=0, mat=PAPER).move(0, y - 0.175, 0)
            p.sheet(rrect(1.7, 0.36, 0.05, x + 0.42, z - 0.10, n=2), GOLD, t=0.04, mat=TIN, bevel=0.015, holes=[rrect(1.5, 0.16, 0.05, x + 0.42, z, n=2)]).move(0, y - 0.20, 0)
            words(p, w_, 0.30, CREAM, x - 0.90, y - 0.17, z - 0.02, "BarlowCondensed-Bold", res=1)
        p.sheet(rect(0.6, 0.34, x + 0.3, 1.72 + 0.06), "#f0dfb8", t=0.02, mat=PAPER, bevel=0).turn(-14, "Y", (x + 0.3, 0, 1.8)).move(0, y - 0.24, 0)
    elif what == "bench":
        for z in (0.55, 0.95, 1.3):
            p.box(2.9, 0.10 if z > 0.6 else 0.42, 0.10 if z < 0.6 else 0.26, OAK2, mat=WOOD, bottom=True).move(x, y - (0.28 if z < 0.6 else 0.08), z)
        for s in (-1, 1):
            p.box(0.12, 0.38, 0.55, IRON, mat=TIN).move(x + s * 1.2, y - 0.26, 0)
        p.printed("po_held", x, 2.9, 1.7, y - 0.03, 1, C["wall"])
    # a lamp in the crown of the arch
    pea(p, x, 0.30, h - 0.62, 0.11, WARM, 4.5)
    p.stick((x, 0.30, h - 0.55), (x, 0.30, h + 0.02), 0.012, INK, 4, PLASTIC)
    return p.group(m)


def houses(line, plan_, seed):
    """A row of houses along one side of the plaza. line: from .. to; plan_: (colour, bays, height, extras) from the left."""
    (ax, ay), (bx, by) = line
    L = math.hypot(bx - ax, by - ay)
    total = sum(q[1] for q in plan_)
    r = random.Random(seed)
    at = 0.0
    n_ = 0
    for h_i, (key, bays, top, grounds, guests, extra) in enumerate(plan_):
        C = HOUSES[key]
        W = L * bays / total
        bw = W / bays
        # --- the wall, an opening for the arch and one for each box
        p = fresh(seed * 10 + h_i)
        r2 = random.Random(seed + h_i)
        for i in range(bays):
            x = at + bw * (i + 0.5)
            for z0, z1, o in ((0, 5.2, archway(3.5, 4.75, x, 0.0, 14)), (5.2, 10.1, archway(3.2, 3.35, x, 6.0, 8, 0.55)), (10.1, top - 0.4, archway(3.2, 3.35, x, 11.0, 8, 0.55))):
                p.sheet(rect(bw, z1 - z0, x, z0), shade(C["wall"], r2.uniform(0.94, 1.05)), t=0, holes=[o])
        yield whole(p).stand(ax, ay, bx, by)
        # --- cornices, pilasters
        p = fresh(seed * 10 + h_i + 100)
        fluted(p, at, at + W, 5.05, 0.42, 0.55, KRAFT, 1)
        p.sheet(rect(W, 0.16, at + W / 2, 4.90), C["gold"], t=0.22, mat=PAPER, bevel=0.03).move(0, -0.22, 0)
        fluted(p, at, at + W, 10.0, 0.30, 0.30, KRAFT, 1)
        fluted(p, at - 0.1, at + W + 0.1, top - 0.75, 0.75, 1.0, KRAFT, 2)
        p.sheet(rect(W, 0.30, at + W / 2, top - 1.10), C["trim"], t=0.5, mat=PAPER, bevel=0.05).move(0, -0.5, 0)
        nd = round(W / 0.62)
        for i in range(nd):
            p.box(0.26, 0.34, 0.26, C["trim"], mat=PAPER, bottom=True, back=False).move(at + W * (i + 0.5) / nd, -0.62, top - 1.02)
            borrow(p)
        for i in range(bays + 1):
            x = at + bw * i + (0.28 if i == 0 else (-0.28 if i == bays else 0))
            p.sheet(rect(0.56, 4.4, x, 0.5), C["trim"], t=0.13, mat=PAPER, bevel=0.03).move(0, -0.13, 0)
            p.box(0.72, 0.19, 0.5, shade(C["trim"], 0.86), mat=PAPER).move(x, -0.095, 0)
            p.sheet(rect(0.44, top - 1.1 - 5.5, x, 5.5), C["trim"], t=0.16, mat=PAPER, bevel=0.04).move(0, -0.16, 0)
            for z in (5.5, 9.4, top - 1.6):
                p.sheet(rect(0.62, 0.40, x, z), C["gold"] if z != 5.5 else C["trim"], t=0.24, mat=PAPER, bevel=0.05).move(0, -0.24, 0)
        yield whole(p).stand(ax, ay, bx, by)
        # --- ground floor, two rows of boxes, small round windows under the roof
        for i in range(bays):
            x = at + bw * (i + 0.5)
            p = fresh(seed * 1000 + n_)
            arcade(p, x, bw, grounds[i], C, r)
            yield whole(p).stand(ax, ay, bx, by)
            for t, z in enumerate((6.0, 11.0)):
                p = fresh(seed * 1000 + n_ + 500 + 50 * t)
                theatre_box(p, x, z, 3.2, 3.35, C, r, guests[(i * 2 + t) % len(guests)], 1.25 if t == 0 else 1.05)
                yield whole(p).stand(ax, ay, bx, by)
            n_ += 1
        p = fresh(seed * 10 + h_i + 200)
        for i in range(bays):
            x = at + bw * (i + 0.5)
            z = 15.0 + (top - 1.1 - 15.0) / 2
            if z + 1.0 < top - 1.0:
                p.sheet(circle(1.06, 20, x, z), C["trim"], t=0.12, mat=PAPER, bevel=0.04, holes=[circle(0.80, 20, x, z)]).move(0, -0.12, 0)
                if (i + h_i) % 3 == 1:
                    p.sheet(circle(0.82, 16, x, z), "#2b1f34", t=0, mat=PAPER).move(0, -0.02, 0)
                    p.eye(x + r.uniform(-0.1, 0.1), z, 0.42, -0.03, ("#e0902a", "#5aa0c8")[i % 2], n=16)
                else:
                    k = r.randint(0, 60)
                    p.sheet(circle(0.82, 16, x, z), "#ffb45a", t=0, mat=WINDOW)
                    for f in {f for v in p.last for f in v.link_faces}:
                        for l in f.loops:
                            l[p.uv].uv = (k + 0.5 + (l.vert.co.x - x) / 1.7, 0.5 + (l.vert.co.z - z) / 1.7)
                    p.move(0, -0.02, 0)
        yield whole(p).stand(ax, ay, bx, by)
        # --- what stands on the roof
        p = fresh(seed * 10 + h_i + 300)
        extra(p, at, W, top, C, r)
        if p.bm.verts:
            yield whole(p).stand(ax, ay, bx, by)
        at += W


def _attic(p, at, W, top, C, r):
    """A balustrade of thread reels."""
    n = round(W / 1.15)
    for i in range(n):
        x = at + W * (i + 0.5) / n
        spun(p, [(0.22, 0), (0.22, 0.10, C["trim"], PAPER), (0.11, 0.14, C["trim"], PAPER), (0.13, 0.55, ("#b5554f", "#3f7f8c", "#c99a3f")[i % 3], KNIT), (0.22, 0.60, C["trim"], PAPER), (0.22, 0.70, C["trim"], PAPER)], 7, x, -0.45, top, sharp=30)
        borrow(p)
    p.box(W, 0.5, 0.14, C["trim"], mat=PAPER, bottom=True).move(at + W / 2, -0.45, top + 0.70)
    for u in (0.02, 0.98):
        x = at + W * u
        p.box(0.7, 0.7, 1.0, C["trim"], mat=PAPER).move(x, -0.45, top)
        spun(p, [(0.22, 0), (0.42, 0.25, C["gold"], PAPER), (0.30, 0.7, C["gold"], PAPER), (0.10, 1.0, C["gold"], PAPER), (0, 1.5, C["gold"], PAPER)], 9, x, -0.45, top + 1.0, sharp=40)


def _gable(p, at, W, top, C, r):
    """A round gable with a scroll of paper on either side and somebody's initials."""
    x = at + W / 2
    o = [(x - W * 0.36, top), (x + W * 0.36, top), (x + W * 0.36, top + 0.9)] + [(x + math.cos(math.pi * i / 14) * W * 0.27, top + 0.9 + math.sin(math.pi * i / 14) * W * 0.17) for i in range(15)] + [(x - W * 0.36, top + 0.9)]
    p.sheet(o, C["wall"], t=0.5, bevel=0.06, back=True).move(0, -0.7, 0)
    p.sheet(offset(o, 0.02), C["trim"], t=0.12, mat=PAPER, bevel=0.04, holes=[offset(o, -0.34)]).move(0, -0.80, 0)
    for s in (-1, 1):
        q = [(x + s * W * 0.36 + s * math.cos(a) * rr, top + 0.62 + math.sin(a) * rr) for a, rr in ((0.45 * i, 0.60 - 0.035 * i) for i in range(16))]
        p.wire([(a, -0.45, b) for a, b in q], 0.12, C["gold"], PAPER, k=6, r2=0.05)
    p.sheet(circle(W * 0.10, 22, x, top + 1.25), C["gold"], t=0.10, mat=PAPER, bevel=0.03).move(0, -0.90, 0)
    p.sheet(circle(W * 0.082, 22, x, top + 1.25), MIDN, t=0.02, mat=PAPER, bevel=0).move(0, -0.92, 0)
    p.wire([(x + math.cos(a) * W * 0.036, -0.95, top + 1.22 + math.sin(a) * W * 0.036) for a in [math.tau * i / 12 for i in range(12)]], 0.06, "#f0d890", PAPER, closed=True, k=5)


def _clutter(p, at, W, top, C, r):
    """Chimneys, a dish, an aerial: a roof people live on."""
    for i in range(2):
        x = at + W * (0.22 + 0.5 * i)
        p.box(0.9, 0.9, 1.7 + 0.5 * i, "#a8604c", mat=PAPER, top="#5d4038").move(x, 0.6, top)
        p.box(1.06, 1.06, 0.16, "#c9a77a", mat=PAPER, bottom=True).move(x, 0.6, top + 1.7 + 0.5 * i)
        for s in (-1, 1):
            p.tube(0.14, 0.5, "#c07850", 8, mat=PAPER, open_=True).move(x + s * 0.22, 0.6, top + 1.86 + 0.5 * i)
    antenna(p, at + W * 0.55, top, 2.6, 0.5, STEEL, REDN, 3)
    n = round(W / 0.9)
    for i in range(n):
        p.box(0.10, 0.10, 0.7, C["trim"], mat=PAPER, back=False).move(at + W * (i + 0.5) / n, -0.7, top)
        borrow(p)
    p.box(W, 0.14, 0.12, C["trim"], mat=PAPER, bottom=True).move(at + W / 2, -0.7, top + 0.68)


WEST = ((-9, 95.4), (-9, 146)), [
    ("sand", 3, 19.4, ("posters", "shut", "door"), ("a", None, 3, "b", "c", 5), _attic),
    ("cream", 4, 21.6, ("letters", "window", "bench", "door"), (2, "b", "c", 4, None, 0, 3, "a"), _gable),
    ("blue", 3, 18.6, ("window", "shut", "posters"), ("c", 1, 5, None, 0, 2), _clutter)]
EAST = ((39, 146), (39, 100)), [
    ("blue", 3, 18.6, ("shut", "door", "window"), (1, 5, 2, None, "b", 0), _clutter),
    ("cream", 3, 21.6, ("posters", "bench", "letters"), ("a", 3, None, 5, "c", 1), _gable),
    ("rose", 3, 19.4, ("door", "window", "shut"), (4, None, "b", 2, 0, 1), _attic)]


def seats():
    """Where the guests sit who cannot sit still: (piece, x, y, z, yaw)."""
    out = []
    for (line, plan_), yaw in ((WEST, -90), (EAST, 90)):
        (ax, ay), (_, by) = line
        s = 1 if by > ay else -1
        bw = abs(by - ay) / sum(q[1] for q in plan_)
        at = 0.0
        for _, bays, _, _, guests, _ in plan_:
            for i in range(bays):
                for t, z in enumerate((6.0, 11.0)):
                    who = guests[(i * 2 + t) % len(guests)]
                    if isinstance(who, str):
                        out.append(("guest_" + who, ax + s * (1.25, 1.05)[t] * 0.55, ay + s * (at + bw * (i + 0.5)), z + 0.62, yaw))
            at += bw * bays
    return out


def plaza_west():
    yield from houses(*WEST, 7)
    # the end of the wall, seen from the balcony
    p = fresh(498)
    hoarding(p, 1.45, B1 - 0.6, 19.4, "#c9a877", 1)
    yield whole(p).stand(-10.45, 94.0, -9.0, 94.0)
    p = fresh(499)
    p.sheet(rect(1.4, 19.4, 0.7, 0), "#d8bd8c", t=0).stand(-9, 94.0, -9, 95.4)
    yield p


def plaza_east():
    yield from houses(*EAST, 8)


def plaza_back():
    """What one sees from the corner of the terrace: the plaza is scenery, and this is its back. Kraft on battens, and nobody has painted it."""
    r = random.Random(17)
    tops = lambda y: 18.6 if y > 130.7 else (21.6 if y > 115.3 else 19.4)
    p = fresh(520)
    n, L = 9, 48.4 / 9
    for i in range(n):
        y0 = 100.0 + L * i
        hi = tops(y0 + L / 2)
        for z0, z1 in ((-8.0, 1.0), (1.0, 10.4), (10.4, hi)):
            p.sheet(rect(L - 0.05, z1 - z0 - 0.05, y0 + L / 2, z0), shade("#cda368", r.uniform(0.90, 1.08)), t=0.0, turned=r.random() < 0.3)
    for i in range(n + 1):                                                       # battens
        y = 100.0 + L * i
        hi = max(tops(y - 1), tops(y + 1)) if 0 < i < n else tops(y + (1 if i == 0 else -1))
        p.sheet(rect(0.26, hi + 8.0, min(max(y, 100.2), 148.2), -8.0), shade(OAK, r.uniform(0.85, 1.05)), t=0.16, mat=WOOD, bevel=0.0).move(0, -0.18, 0)
        if i < n:
            for z in (0.86, 10.26, tops(y + L / 2) - 0.34):
                p.sheet(rect(L, 0.26, y + L / 2, z), shade(OAK2, r.uniform(0.95, 1.15)), t=0.12, mat=WOOD, bevel=0.0).move(0, -0.14, 0)
    for i in range(1, n):                                                         # tape where two sheets meet, where somebody thought of it
        if r.random() < 0.75:
            y, z, l = 100.0 + L * i + 0.32, r.uniform(2, 12), r.uniform(3.0, 6.0)
            p.tape((y, z), (y, z + l), 0.52, "#c9a56c", y=-0.02)
    yield whole(p).stand(40.02, 0, 40.02, 1)
    p = fresh(521)                                                                # props that keep it from falling over
    for y, z in ((100.0 + L / 2, 10.5), (100.0 + 3 * L, 15.5), (100.0 + 5 * L, 16.5), (100.0 + 7 * L, 14.5)):
        bar(p, (0.16, z), (4.3, -8.0), 0.30, 0.22, OAK, y=y)
        bar(p, (0.16, z * 0.36), (0.16 + 4.14 * 0.64 * z / (z + 8.0), z * 0.36), 0.22, 0.18, OAK2, y=y)
    yield whole(p).move(40.0, 0, 0)
    p = fresh(522)
    k = p.mark()
    bay = lambda i: L * (i + 0.5)
    words(p, "BACK", 2.6, "#5d3f20", bay(1), -0.03, 7.4, "SairaStencilOne-Regular", res=0, wide=4.5)
    for i, w in enumerate(("THIS SIDE", "TOWARDS", "NOBODY")):
        words(p, w, 1.25, "#5d3f20", bay(2), -0.03, 8.2 - 1.35 * i, "SairaStencilOne-Regular", res=0, wide=4.4)
    words(p, "SCENE 1", 1.5, "#5d3f20", bay(4), -0.03, 7.4, "SairaStencilOne-Regular", res=0, wide=4.4)
    words(p, "a plaza, evening", 1.1, "#5d3f20", bay(4), -0.03, 6.2, "GochiHand-Regular", res=0, wide=4.2)
    p.sheet([(bay(6) + x, 7.6 + z) for x, z in shift(arrow(3.0, 1.7), 0, 0, 1, 90)], "#5d3f20", t=0, mat=PAPER).move(0, -0.03, 0)
    p.group(k).stand(40.02, 100, 40.02, 148.4)
    # somebody has left a lamp on
    p.box(0.9, 0.12, 0.12, IRON, mat=TIN, bottom=True).move(40.6, 109.0, 13.0)
    p.stick((41.0, 109.0, 13.0), (41.0, 109.0, 12.2), 0.03, INK, 4, PLASTIC)
    spun(p, [(0.10, 0.42), (0.20, 0.36, "#d9843c", TIN), (0.52, 0.0, "#d9843c", TIN), (0.48, 0.0, "#f3e6c8", TIN), (0.14, 0.30, "#f3e6c8", TIN)], 10, 41.0, 109.0, 11.8, sharp=40)
    pea(p, 41.0, 109.0, 11.86, 0.17, WARM, 5, n=7, rings=4)
    yield p
    # the Office is as thick as a wall and no thicker
    p = fresh(523)
    for z0, z1 in ((-8.0, 6.0), (6.0, 17.3), (17.3, RIM - 0.3)):
        p.sheet(rect(6.0, z1 - z0 - 0.04, 3.0, z0), shade("#c09560", r.uniform(0.94, 1.06)), t=0)
    for u in (0.14, 5.8):
        p.sheet(rect(0.26, RIM + 7.6, u, -8.0), OAK, t=0.14, mat=WOOD, bevel=0.0).move(0, -0.15, 0)
    for z in (5.9, 17.2):
        p.sheet(rect(6.0, 0.26, 3.0, z), OAK2, t=0.10, mat=WOOD, bevel=0.0).move(0, -0.11, 0)
    yield whole(p).stand(39.12, 146.0, 39.12, 152.0)


def plaza_south():
    """What one sees looking back: the royal box on its arch, the house below the terrace."""
    p = fresh(500)
    hoarding(p, 10.0, 0, 5.6, "#d8bd8c", 4)
    C = HOUSES["cream"]
    for x in (0.4, 9.6):
        p.sheet(rect(0.66, 5.0, x, 0), C["trim"], t=0.16, mat=PAPER, bevel=0.03).move(0, -0.16, 0)
        p.sheet(rect(0.86, 0.36, x, 4.9), C["gold"], t=0.26, mat=PAPER, bevel=0.04).move(0, -0.26, 0)
        p.box(0.84, 0.19, 0.6, shade(C["trim"], 0.86), mat=PAPER).move(x, -0.095, 0)
    x = 3.4
    p.sheet(offset(archway(4.0, 4.5, x, 0, 12), 0.3), C["trim"], t=0.14, mat=PAPER, bevel=0.04).move(0, -0.14, 0)
    p.sheet(archway(4.0, 4.5, x, 0, 12), "#5d4a56", t=0, mat=PAPER).move(0, -0.155, 0)
    for i in range(6):                                                     # a gate of boards that has not been opened for years
        p.sheet(rect(0.60, 4.3 - 0.9 * abs((i - 2.5) / 2.5) ** 2, x - 1.62 + 0.65 * i, 0.05), shade("#7a4a3a", 0.9 + 0.06 * (i % 3)), t=0.03, mat=WOOD, bevel=0.015, turned=True).move(0, -0.19, 0)
    for z in (0.9, 2.7):
        p.sheet(rect(3.8, 0.24, x, z), IRON, t=0.02, mat=TIN, bevel=0.008).move(0, -0.21, 0)
    p.sheet(rrect(2.7, 1.1, 0.06, x, 1.55), "#f0dfb8", t=0.03, bevel=0.01).turn(3, "Y", (x, 0, 2)).move(0, -0.25, 0)
    words(p, "to Loading Street", 0.42, MIDN, x, -0.26, 2.12, "GochiHand-Regular", res=1).turn(3, "Y", (x, 0, 2))
    words(p, "CLOSED FOR LOADING", 0.36, "#8d2c32", x, -0.26, 1.72, "BarlowCondensed-Bold", res=1, wide=2.35).turn(3, "Y", (x, 0, 2))
    p.printed("po_opera", 7.6, 2.5, 2.3, -0.13, 1.5, "#d8bd8c")
    yield whole(p).stand(0, 95.4, -10, 95.4)
    p = fresh(503)
    p.sheet(rect(1.6, 5.6, 0.8, 0), "#c9ac7c", t=0).stand(0, 93.8, 0, 95.4)
    yield p
    # --- under the terrace
    p = fresh(501)
    hoarding(p, 22, 0, 5.6, "#a8756a", 6)
    p.sheet(rect(22, 0.6, 11, 0), "#6d5a62", t=0.14, mat=PAPER, bevel=0.03).move(0, -0.14, 0)
    for i in range(9):
        p.sheet(rect(3.4, 0.42, 2.6, 0.62 + 0.43 * i), shade("#8f98ab", 0.9 + 0.12 * (i % 2)), t=0.05, mat=TIN, bevel=0.025).move(0, -0.08, 0)
    casing(p, 0.9, 4.3, 0.6, 4.55, 0.22, 0.14, "#e2cda0", PAPER)
    words(p, "SPARE STAIRS", 0.46, "#4a4458", 2.6, -0.10, 2.86, "SairaStencilOne-Regular", res=1, wide=2.9)
    yield whole(p).stand(30, 100, 30, 78)
    p = fresh(502)
    hoarding(p, 13.2, 0, 5.6, "#a8756a", 4, holes=[])
    p.sheet(rect(13.2, 0.6, 6.6, 0), "#6d5a62", t=0.14, mat=PAPER, bevel=0.03).move(0, -0.14, 0)
    x = 11.6
    p.sheet(rrect(1.8, 3.5, 0.06, x, 0.1), "#2f6f74", t=0.08, mat=WOOD, bevel=0.02, turned=True).move(0, -0.10, 0)
    for z in (0.45, 1.95):
        p.sheet(rrect(1.3, 1.25, 0.04, x, z), "#3f8a8c", t=0.04, mat=WOOD, bevel=0.03, turned=True).move(0, -0.14, 0)
    casing(p, x - 0.9, x + 0.9, 0.1, 3.6, 0.2, 0.15, "#e2cda0", PAPER)
    p.ball(0.08, GOLD, 8, 5, TIN).move(x + 0.66, -0.2, 1.7)
    p.wire([(9.35, -0.12, 0), (9.35, -0.12, 5.2)], 0.10, "#d8d0c0", PLASTIC, k=8)
    yield whole(p).stand(39 + 4.2, 100, 30, 100)


# =================================================================================================================================
# The Dead Letter Office. An envelope nobody ever shut: its flap stands up for a gable, its letters look over the edge, and in the
# middle of the flap sits a clock that keeps an eye on people
# =================================================================================================================================
CX = 15.0
RIM = 26.0                                                    # the envelope's edge
EYE_AT = (CX, 34.0)                                            # the middle of the clock


def pilaster(p, x, z0, z1, w=1.0, color=STONE, gold=GOLD, y=0.0, d=0.18):
    """Half a column, flat, fluted with drinking straws; folded paper on top."""
    m = p.mark()
    p.sheet(rect(w, z1 - z0, x, z0), color, t=d, mat=PAPER, bevel=0.03).move(0, -d, 0)
    for i in range(3):
        p.sheet(rrect(w * 0.15, z1 - z0 - 2.0, w * 0.07, x + (i - 1) * w * 0.27, z0 + 0.8, n=2), shade(color, 0.80), t=0.04, mat=PAPER, bevel=0.03).move(0, -d - 0.04, 0)
    p.box(w * 1.3, d * 2 + 0.1, 0.62, shade(color, 0.9), mat=PAPER, back=False).move(x, 0, z0)
    n = 7
    for i in range(n):                                              # a fan of folded card
        a = math.radians(-54 + 108 * i / (n - 1))
        q = [(x + math.sin(a) * 0.12 * w - 0.10 * w, z1 - 0.82), (x + math.sin(a) * 0.12 * w + 0.10 * w, z1 - 0.82), (x + math.sin(a) * 0.80 * w + 0.12 * w, z1 - 0.06 - 0.26 * abs(math.sin(a))), (x + math.sin(a) * 0.80 * w - 0.12 * w, z1 - 0.06 - 0.26 * abs(math.sin(a)))]
        p.sheet(q, gold if i % 2 else shade(gold, 1.25), t=0.05, mat=PAPER, bevel=0.012).move(0, -d - 0.06 - 0.03 * (i % 2), 0)
    p.box(w * 1.7, d * 2 + 0.3, 0.24, color, mat=PAPER, bottom=True, back=False).move(x, 0, z1 - 0.02)
    return p.group(m).move(0, y, 0)


def column(p, x, y, z0, h, r=0.9):
    """A roll of cardboard, as they come from the printer's, with a hat of folded paper."""
    m = p.mark()
    c = "#d6b47c"
    n = 26
    spun(p, [(r, 0.9), (r * 1.0, 0.5 * h, c, CARD), (r * 0.93, h - 2.1, c, CARD)], n, sharp=60)
    seam = []                                                      # the spiral seam
    k = 60
    for i in range(k + 1):
        t = i / k
        a = math.tau * 3.2 * t
        rr = r * (1.0 - 0.07 * max(0, (t - 0.35) / 0.65)) + 0.014
        seam.append((math.cos(a) * rr, math.sin(a) * rr, 1.0 + (h - 3.3) * t))
    before = p._begin()
    V = [(p.bm.verts.new(q), p.bm.verts.new((q[0], q[1], q[2] + 0.17))) for q in seam]
    for a, b in zip(V, V[1:]):
        p._face((a[0], b[0], b[1], a[1]), shade(c, 0.70), PAPER, ((0, 0), (0.1, 0), (0.1, 0.03), (0, 0.03))).smooth = True
    p._end(before)
    p.box(r * 2.7, r * 2.7, 0.34, STONE2, mat=PAPER)
    spun(p, [(r * 1.28, 0.34), (r * 1.34, 0.50, STONE, PAPER), (r * 1.22, 0.66, STONE, PAPER), (r * 1.10, 0.74, STONE2, PAPER), (r * 1.16, 0.84, STONE, PAPER), (r * 1.0, 0.94, STONE, PAPER)], n, sharp=35)
    p.tube(r * 1.02, 0.16, GOLD, n, mat=PAPER, open_=True).move(0, 0, h - 2.16)
    # the capital: a pleated collar that opens upwards, four rolled corners, a slab
    q = 32
    before = p._begin()
    prof = [(0.96, 0.98, h - 2.0), (0.98, 1.22, h - 1.35), (1.12, 1.62, h - 0.72)]
    R = [[p.bm.verts.new((math.cos(math.tau * i / q) * r * (a if i % 2 else b), math.sin(math.tau * i / q) * r * (a if i % 2 else b), z)) for i in range(q)] for a, b, z in prof]
    for j in range(2):
        for i in range(q):
            v = (R[j][i], R[j][(i + 1) % q], R[j + 1][(i + 1) % q], R[j + 1][i])
            p._face(v, ("#f0dfb4", "#dcc28c")[i % 2], PAPER, ((0, 0), (0.05, 0), (0.05, 0.1), (0, 0.1)))
    p._end(before)
    for s in (-1, 1):
        for t in (-1, 1):
            k = p.mark()
            cur = [(0.42 * math.cos(0.5 * i) * (1 - 0.055 * i), 0.42 * math.sin(0.5 * i) * (1 - 0.055 * i)) for i in range(15)]
            ribbon(p, cur, -0.16, 0.16, GOLD, PAPER, both=True, soft=True)
            p.group(k).turn(90, "X").turn(45 if s * t > 0 else -45, "Z").move(s * r * 1.12, t * r * 1.12, h - 0.62)
    p.box(r * 3.2, r * 3.2, 0.36, STONE, mat=PAPER, bottom=True).move(0, 0, h - 0.36)
    p.box(r * 3.4, r * 3.4, 0.10, GOLD, mat=PAPER, bottom=True).move(0, 0, h - 0.10)
    return p.group(m).move(x, y, z0)


def tall_window(p, x, z, w, h, glow, C=STONE, y=0.0, who=None):
    """An arched window with a lamp behind it, a sill on two brackets, a stamp for a keystone."""
    m = p.mark()
    o = archway(w, h, x, z, 10)
    k = p.rng.randint(0, 60)
    p.sheet(o, glow, t=0, mat=WINDOW)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = (k + 0.5 + (l.vert.co.x - x) / w * 0.99, (l.vert.co.z - z) / h * 0.99)
    p.move(0, -0.03, 0)
    p.sheet(offset(o, 0.30), shade(C, 1.12), t=0.20, mat=PAPER, bevel=0.05, holes=[o]).move(0, -0.20, 0)
    p.sheet(offset(o, 0.02), GOLD, t=0.05, mat=PAPER, bevel=0.0, holes=[offset(o, -0.10)]).move(0, -0.10, 0)
    for i in (-1, 1):
        p.sheet(rect(0.07, h - 0.3, x + i * w / 6, z), C, t=0.05, mat=PAPER, bevel=0).move(0, -0.09, 0)
    for u in (0.32, 0.64):
        p.sheet(rect(w, 0.07, x, z + h * u), C, t=0.05, mat=PAPER, bevel=0).move(0, -0.10, 0)
    out = 0.55 if z > 4 else 0.30                                      # nobody shall bump his head
    p.box(w + 1.0, out + 0.15, 0.18, shade(C, 1.1), mat=PAPER, bottom=True, back=False).move(x, (0.15 - out) / 2, z - 0.24)
    for s in (-1, 1):
        p.sheet([(0, 0), (0.12, 0), (out - 0.08, 0.50), (out - 0.08, 0.62), (0, 0.62)], GOLD2, t=0.22, mat=PAPER, bevel=0.03, back=True).turn(90, "Z").turn(180, "Z").move(x + s * (w / 2 + 0.12) + 0.11, 0, z - 0.86)
    p.sheet(rrect(0.62, 0.80, 0.05, x, z + h - 0.08, n=2), "#f4ead2", t=0.12, mat=PAPER, bevel=0.03).move(0, -0.30, 0)
    p.printed(("stamp_moon" if "stamp_moon" in kit.DECALS else "st_cap"), x, z + h + 0.32, 0.72, -0.315, 0, CREAM)
    return p.group(m).move(0, y, 0)


def statue(p, k):
    """Two from the Office's history. Papier-mache, painted like stone; the eyes were somebody's idea. About 3.4 m high with their plinth."""
    m = p.mark()
    c, c2 = "#e0cfa8", "#c8b488"
    p.box(1.7, 0.9, 0.34, c2, mat=PAPER, back=False)
    p.box(1.4, 0.8, 0.56, c, mat=PAPER, back=False).move(0, 0, 0.34)
    words(p, ("THE UNKNOWN ADDRESSEE", "THE LAST STAMP")[k], 0.17, "#6d4a1c", 0, -0.412, 0.54, "BarlowCondensed-Bold", res=0, wide=1.18)
    b = 0.90
    # a coat like a bell, arms, a head
    spun(p, [(0.50, 0), (0.52, 0.10, c2, PAPER), (0.40, 0.75, c, PAPER), (0.34, 1.20, c, PAPER), (0.30, 1.42, c, PAPER), (0.12, 1.55, c, PAPER), (0.12, 1.64, c, PAPER)], 12, 0, 0, b, sharp=50)
    if k == 0:                                                        # nobody knows the face
        p.text("?", 1.35, c, t=0.30, font="Shrikhand-Regular", res=2, mat=PAPER, edge_col=c2)
        p.move(0, 0.15, b + 1.60)
        for s in (-1, 1):
            p.wire([(s * 0.30, 0, b + 1.36), (s * 0.52, -0.16, b + 1.02), (s * 0.20, -0.44, b + 0.96)], 0.10, c, PAPER, k=7)
        p.sheet(rect(0.72, 0.48), "#f3ead0", t=0.05, mat=PAPER, bevel=0.012, back=True).turn(-24, "X").move(0, -0.58, b + 0.80)
        p.sheet([(-0.36, 0.48), (0, 0.18), (0.36, 0.48)], c2, t=0, mat=PAPER).turn(-24, "X").move(0, -0.605, b + 0.80)
    else:                                                               # he licked eleven thousand
        p.ball(0.36, c, 14, 9, PAPER).move(0, 0, b + 1.92)
        p.eye(-0.14, b + 1.98, 0.095, -0.31, "#8a7a5a", n=12)
        p.eye(0.15, b + 1.99, 0.105, -0.31, "#8a7a5a", n=12)
        p.sheet(rrect(0.20, 0.42, 0.095, 0, b + 1.44, n=3), "#d8909a", t=0.05, mat=PAPER, bevel=0.015).move(0, -0.38, 0)      # his tongue
        p.tube(0.40, 0.10, c2, 14, mat=PAPER).move(0, 0, b + 2.18)
        p.tube(0.26, 0.26, c2, 14, mat=PAPER).move(0, 0, b + 2.26)
        p.wire([(-0.30, 0, b + 1.36), (-0.60, -0.10, b + 1.00), (-0.50, -0.30, b + 0.72)], 0.10, c, PAPER, k=7)
        p.wire([(0.30, 0, b + 1.36), (0.66, -0.16, b + 1.30), (0.42, -0.46, b + 1.60)], 0.10, c, PAPER, k=7)
        p.sheet(rect(0.42, 0.50), "#f4ead2", t=0.03, mat=PAPER, bevel=0, back=True).turn(8, "Y").move(0.34, -0.50, b + 1.48)
        p.printed("st_lion", 0, 0.25, 0.46, -0.012, 0, CREAM).turn(8, "Y").move(0.34, -0.50, b + 1.48)
    return p.group(m)


def lion(s):
    """The guards of the stairs. Lions, says the Office. Staplers, says everybody else. s: which side of the stairs."""
    p = fresh(620 + s)
    c, c2 = "#d9c190", "#b89c66"
    # its pedestal: solid plaza.lion_*, if the plan has it
    p.box(2.7, 4.2, 0.36, STONE2, mat=PAPER)
    p.box(2.4, 3.9, 1.05, STONE, mat=PAPER).move(0, 0, 0.36)
    p.box(2.66, 4.16, 0.20, STONE2, mat=PAPER, bottom=True).move(0, 0, 1.41)
    p.sheet(rrect(1.5, 0.62, 0.05, 0, 0.58), GOLD2, t=0.05, mat=TIN, bevel=0.015).move(0, -2.0, 0)
    words(p, ("STAPLES", "CLIPS")[s > 0], 0.40, "#4a3014", 0, -2.015, 0.74, "SpecialElite-Regular", res=1)
    m = p.mark()
    # base plate and paws, body, the arm that is its head
    p.box(1.5, 3.4, 0.22, c2, mat=PAPER)
    for a in (-0.52, 0.52):
        p.sheet(rrect(0.50, 0.42, 0.18, a, 0.0, n=3), "#c98a8a", t=0.80, mat=PAPER, bevel=0.10, back=True).move(0, -2.02, 0)      # erasers for paws
        p.box(0.46, 1.3, 0.34, c, mat=PAPER).move(a, -0.75, 0.10)
        p.box(0.5, 1.2, 0.8, c, mat=PAPER).move(a, 1.05, 0.10)
    side = [(-1.75, 0.55), (1.35, 0.30), (1.72, 0.62), (1.72, 1.02), (1.30, 1.36), (-0.6, 1.98), (-1.55, 2.02), (-1.86, 1.60), (-1.90, 0.95)]
    k = p.mark()
    p.sheet(smooth(side, 1), c, t=1.04, mat=PAPER, bevel=0.10, back=True)
    p.group(k).turn(90, "Z").move(0.52, 0, 0.10)
    p.box(0.72, 2.6, 0.16, "#8f98ab", mat=TIN, bottom=True).move(0, -0.4, 0.46)                    # the row of staples between its jaws
    p.sheet([(-0.42, 0.60), (0.42, 0.60), (0.36, 0.40), (0.24, 0.52), (0.12, 0.38), (0, 0.52), (-0.12, 0.38), (-0.24, 0.52), (-0.36, 0.40)][::-1], "#c9d0dc", t=0.05, mat=TIN, bevel=0, back=True).move(0, -1.96, 0.12)
    # the mane: strips of card in two rows
    for row, (n, rr, l, yy) in enumerate(((17, 0.74, 0.62, -1.28), (15, 0.66, 0.50, -1.44))):
        for i in range(n):
            a = math.radians(-32 + 244 * i / (n - 1))
            u = Vector((math.cos(a), 0, math.sin(a)))
            w = Vector((-u.z, 0, u.x)) * 0.13
            o = Vector((0, yy, 1.42))
            tip = o + u * (rr + l) + Vector((0, 0.34, 0))
            for flip in (0, 1):
                q = [o + u * rr * 0.6 - w, o + u * rr * 0.6 + w, tip + w * 0.4, tip - w * 0.4]
                p._face([p.bm.verts.new(v) for v in (q[::-1] if flip else q)], ("#a8683c", "#8d5230")[(i + row) % 2] if not flip else "#7a4628", PAPER, ((0, 0), (0.05, 0), (0.05, 0.1), (0, 0.1)))
    p.eye(-0.27, 1.62, 0.19, -1.93, "#e0902a", n=16)
    p.eye(0.27, 1.62, 0.19, -1.93, "#e0902a", n=16)
    for a in (-1, 1):                                                  # heavy brows, whiskers of wire
        p.sheet([(a * 0.06, 1.84), (a * 0.50, 1.92), (a * 0.50, 2.02), (a * 0.06, 1.95)][::a], c2, t=0.10, mat=PAPER, bevel=0.02).move(0, -2.02, 0.0)
        for i in range(3):
            p.wire([(a * 0.22, -1.96, 1.16 - 0.06 * i), (a * 0.62, -2.12, 1.20 - 0.10 * i), (a * 0.95, -2.02, 1.12 - 0.14 * i)], 0.014, "#c9d0dc", TIN, k=3)
    p.sheet([(-0.15, 1.38), (0.15, 1.38), (0, 1.20)][::-1], "#5a3a34", t=0.08, mat=PAPER, bevel=0.02).move(0, -2.04, 0)
    tail = [(0.1, 1.70, 0.7), (0.5, 2.05, 0.9), (0.95, 1.95, 1.4), (0.9, 1.6, 1.8)]
    p.wire(tail, 0.07, c, PAPER, k=6)
    p.ball(0.20, "#8d5230", 9, 6, KNIT).move(0.9, 1.55, 1.92)
    p.group(m).move(0, 0.05, 1.61)
    return p


def front_wall():
    """Ground to letters: wings with lamps behind their windows, the wall behind the porch."""
    r = random.Random(71)
    p = fresh(600)
    y = 146.0
    # --- the plinth, in blocks
    for a, b in ((-9.0, 4.0), (26.0, 39.0)):
        n = 6
        for j in range(2):
            cuts = [a] + [a + (b - a) * (i + (0.5 if j else 0.0)) / n for i in range(0 if j else 1, n)] + [b]
            for u, v in zip(cuts, cuts[1:]):
                p.sheet(rect(v - u - 0.03, 0.77, (u + v) / 2, 0.8 * j), shade(STONE3, r.uniform(0.92, 1.08)), t=0.16, bevel=0.04, side_mat=PAPER).move(0, -0.16, 0)
        fluted(p, a, b, 1.58, 0.18, 0.19, STONE2, 1, bottom=True)
    yield whole(p).move(0, y, 0)
    # --- walls
    p = fresh(601)
    hoarding(p, 13.0, 1.7, 17.4, STONE, 3, tones=(1.0, 0.96, 1.03), x=-9.0)
    hoarding(p, 13.0, 1.7, 17.4, STONE, 3, tones=(1.0, 0.96, 1.03), x=26.0)
    hoarding(p, 7.0, 1.6, 14.2, "#d8b98a", 3, x=4.0)
    hoarding(p, 7.0, 1.6, 14.2, "#d8b98a", 3, x=19.0)
    p.sheet(rect(8.0, 2.4, CX, 11.98), "#d8b98a", t=0.1, bevel=0.03, side_mat=PAPER)
    yield whole(p).move(0, y, 0)
    # --- pilasters and windows
    p = fresh(602)
    for x in (-8.3, -2.5, 3.25, 26.75, 31.2, 35.4):
        pilaster(p, x, 1.72, 17.3)
    yield whole(p).move(0, y, 0)
    for i, (x, w) in enumerate(((-5.4, 2.5), (0.38, 2.3), (28.97, 2.0), (33.3, 2.0))):
        p = fresh(610 + i)
        if i in (1, 2):                                                   # one niche on either side of the stairs
            o = archway(2.3 if i == 1 else 2.0, 4.9, x, 2.0, 10)
            p.sheet(offset(o, 0.30), shade(STONE, 1.1), t=0.22, mat=PAPER, bevel=0.05, holes=[o]).move(0, -0.22, 0)
            p.sheet(o, "#4a4a86", t=0, mat=PAPER).move(0, -0.025, 0)
            for a in range(5):                                             # a shell of folded paper behind its head
                a0, a1 = math.pi * a / 5, math.pi * (a + 1) / 5
                ww = 1.15 if i == 1 else 1.0
                zz = 2.0 + 4.9 - ww
                p.sheet([(x, zz), (x + math.cos(a0) * ww * 0.96, zz + math.sin(a0) * ww * 0.96), (x + math.cos((a0 + a1) / 2) * ww * 0.88, zz + math.sin((a0 + a1) / 2) * ww * 0.88), (x + math.cos(a1) * ww * 0.96, zz + math.sin(a1) * ww * 0.96)], ("#f0dfb4", "#dcc28c")[a % 2], t=0.03, mat=PAPER, bevel=0).move(0, -0.07, 0)
            p.box((2.3 if i == 1 else 2.0) + 0.7, 0.36, 0.26, shade(STONE, 1.1), mat=PAPER, bottom=True, back=False).move(x, -0.18, 1.74)
            q = p.mark()
            statue(p, i - 1)
            p.group(q).size(1.0, 0.42, 1.0).move(x, -0.22, 2.0)
        else:
            tall_window(p, x, 3.0, w, 4.9, "#ffb45a", STONE)
        tall_window(p, x, 9.7, w, 4.6, ("#ffcf7a", "#ffb45a", "#ffb45a", "#ff9a5a")[i], STONE)
        yield whole(p).move(0, y, 0)


def front_porch():
    """Stairs, four rolls of cardboard, ten stamps, and a ceiling with stars."""
    r = random.Random(72)
    p = fresh(630)
    stair(p, "plaza.steps", 8, KRAFT, "#d8bd8c", (PLUM, GOLD2), 7.4)
    yield p
    p = fresh(631)
    for i in range(6):                                                       # the porch: big slabs, a carpet up to the door
        for j in range(2):
            p.sheet(rect(22 / 6 - 0.03, 3.0 - 0.03, 4 + 22 / 6 * (i + 0.5), 140 + 3.0 * j + 0.015), shade("#cdb284", r.uniform(0.94, 1.06)), t=0.08, bevel=0.02, turned=(i + j) % 2 == 1).lay(0, 0, 1.6)
    under(p, 4, 26, 140, 146, 1.6)
    carpet(p, [(140.0, 0), (146.6, 0)], 7.4, PLUM, GOLD2, -3.7, KNIT, 0.4)
    p.turn(90, "Z").move(CX, 0, 1.624)
    for x in (4.0, 26.0):                                                     # its cheeks
        s = -1 if x < CX else 1
        m = p.mark()
        p.sheet(rect(6.0, 1.6, 3.0, 0), STONE2, t=0, mat=CARD)
        p.group(m).stand(*((4.0, 146, 4.0, 140) if s < 0 else (26.0, 140, 26.0, 146)))
        m = p.mark()
        p.sheet([(0, 0), (4.0, 0), (4.0, 1.6), (0, 0.10)], STONE2, t=0, mat=CARD)
        p.group(m)
        if s < 0:
            p.warp(lambda a, b, c: (4.0 - a, b, c))
            bmesh.ops.reverse_faces(p.bm, faces=list({f for v in p.last for f in v.link_faces}))
            p.stand(4.0, 140, 4.0, 136)
        else:
            p.stand(26.0, 136, 26.0, 140)
    yield p
    for i in range(4):
        x, yy, _ = plan.P.solids["plaza.column_%d" % i]["at"]
        p = fresh(632 + i)
        column(p, x, yy, 1.6, 12.5)
        yield p
    # --- the beam: board, stamps, board
    p = fresh(640)
    a, b, d = 3.3, 26.7, 5.2
    fluted(p, a, b, 14.1, 0.62, d, STONE2, 1, top=STONE, bottom=False)
    p.sheet(rect(b - a - 0.3, 2.3, CX, 14.72), MIDN, t=0.0, mat=PAPER).move(0, -d + 0.16, 0)
    n = 9
    for i in range(n):
        x = a + 1.5 + (b - a - 3.0) * i / (n - 1)
        nm = ("st_snail", "st_cap", "st_key", "st_crane", "st_lion", "st_wings", "st_hand", "st_boat", "st_tea")[i]
        q = p.mark()
        p.sheet(rect(1.70, 2.06, 0, -1.03), "#f4ead2", t=0.06, mat=PAPER, bevel=0.015).move(0, -0.06, 0)
        p.printed(nm, 0, 0, 2.02, -0.075, 0, CREAM)
        p.group(q).turn(r.uniform(-2.5, 2.5), "Y").move(x, -d + 0.14, 15.86)
        if i < n - 1:                                                          # three pencils between two stamps
            u = x + (b - a - 3.0) / (n - 1) / 2
            for j in range(3):
                p.sheet(rect(0.13, 1.72, u - 0.18 + 0.18 * j, 15.24), ("#d9a02a", "#c8606f", "#2f8c92")[(i + j) % 3], t=0.10, mat=WOOD, bevel=0.03).move(0, -d + 0.06, 0)
                p.sheet([(u - 0.245 + 0.18 * j, 15.24), (u - 0.18 + 0.18 * j, 14.96), (u - 0.115 + 0.18 * j, 15.24)][::-1], "#ecd0a0", t=0.08, mat=PAPER, bevel=0).move(0, -d + 0.07, 0)
                borrow(p)
    for s in (-1, 1):                                                         # its ends
        q = p.mark()
        p.sheet(rect(d, 3.4, d / 2, 14.1), STONE, t=0, mat=CARD)
        p.group(q).stand(*((a, 0, a, -d) if s < 0 else (b, -d, b, 0)))
    fluted(p, a - 0.5, b + 0.5, 17.0, 0.55, d + 0.55, KRAFT, 1, top=STONE2)
    p.sheet(rect(b - a + 0.4, 0.22, CX, 16.82), GOLD, t=0.30, mat=PAPER, bevel=0.04).move(0, -d - 0.26, 0)
    for i in range(38):
        p.box(0.28, 0.34, 0.24, STONE, mat=PAPER, bottom=True, back=False).move(a + 0.3 + (b - a - 0.6) * i / 37, -d - 0.06, 16.62)
        borrow(p)
    p.neon([(a + 0.1, 14.02), (CX - 0.1, 14.02)], VIOLET, r=0.06, y=-d - 0.10, glow=6)
    p.neon([(CX + 0.1, 14.02), (b - 0.1, 14.02)], VIOLET, r=0.06, y=-d - 0.10, glow=6)
    yield whole(p).move(0, 146, 0)
    # --- the ceiling of the porch: the night sky, folded up and put away here
    p = fresh(641)
    p.sheet(rect(b - a, d, CX, -146), MIDN, t=0, mat=PAPER).hang(0, 0, 14.1)
    for i in range(34):
        x, yy = r.uniform(a + 0.5, b - 0.5), r.uniform(141.2, 145.6)
        p.sheet(star(r.uniform(0.14, 0.32), 0.09, r.choice((4, 5, 6)), x, -yy), "#ffd76a", t=0, mat=FOIL).hang(0, 0, 14.085)
    for x in (4.2, 7.5, 11.2, 18.8, 22.5, 25.8):
        p.box(0.36, d - 0.2, 0.30, STONE2, mat=PAPER, bottom=True).move(x, 143.4, 13.8)
    yield p


def front_door():
    """What the doors stand in, and what is behind them: nothing. A slide."""
    p = fresh(645)
    a, b, z0, z1 = 11.0, 19.0, 1.6, 12.0
    reveal(p, a, b, z0, z1, 1.0, GOLD2, PAPER)
    for s, x in ((-1, a), (1, b)):
        p.sheet(rect(0.92, z1 - z0 + 0.3, x + s * 0.46, z0), STONE, t=0.14, mat=PAPER, bevel=0.04).move(0, -0.14, 0)
        for i in range(6):                                                    # drawers for things that are too small
            z = z0 + 0.7 + 1.62 * i
            p.sheet(rrect(0.70, 1.30, 0.05, x + s * 0.46, z, n=2), ("#7a3f5c", "#34407e")[i % 2], t=0.06, mat=WOOD, bevel=0.03).move(0, -0.20, 0)
            p.sheet(circle(0.085, 8, x + s * 0.46, z + 0.65), GOLD, t=0.05, mat=TIN, bevel=0.02).move(0, -0.25, 0)
            borrow(p)
    p.sheet(rect(b - a + 2.3, 0.62, CX, z1 - 0.02), GOLD, t=0.26, mat=PAPER, bevel=0.05).move(0, -0.26, 0)
    q = [(a - 0.02, z0 + 0.1), (a - 0.02, z1 + 0.02), (b + 0.02, z1 + 0.02), (b + 0.02, z0 + 0.1)]
    p.neon(q, VIOLET, r=0.07, y=-0.30, glow=6)
    clips(p, [(a, 5), (a, 9), (b, 5), (b, 9), (13, z1), (17, z1)], y=-0.24)
    # the Office's mouth, over the door: the only opening that is always open
    p.sheet(rrect(5.6, 1.16, 0.3, CX, 12.78), GOLD, t=0.16, mat=TIN, bevel=0.05, holes=[rrect(4.8, 0.46, 0.18, CX, 13.13)]).move(0, -0.18, 0)
    p.sheet(rrect(4.9, 0.54, 0.18, CX, 13.09), "#140f1c", t=0, mat=PAPER).move(0, -0.03, 0)
    for i, (x, dg, c) in enumerate(((13.1, 9, "#f0e2c4"), (14.6, -13, "#e5b9b0"), (16.4, 6, "#c6d5e2"), (17.2, -21, "#f0dfb8"))):
        p.sheet(rect(0.95, 0.66, 0, -0.30), c, t=0.02, mat=PAPER, bevel=0, back=True).turn(-20, "X").turn(dg, "Y").move(x, -0.26 - 0.03 * i, 13.30)
    p.printed("letters_only", CX, 12.93, 0.24, -0.20, 0, GOLD)
    # opening hours, in a frame
    p.sheet(rrect(1.62, 2.24, 0.06, 20.45 - 10.6 + 0.0, 3.0), OAK3, t=0.10, mat=WOOD, bevel=0.03).move(0, -0.10, 0)
    p.printed("hours", 9.85, 4.12, 2.0, -0.115, 0, CREAM)
    # the bracket for the pad of paper beside the door
    x, _, z, _ = mark_at("plaza.plate")
    p.box(1.9, 0.42, 0.10, OAK3, mat=WOOD, bottom=True, back=False).move(x, -0.10, z - 0.80)
    p.sheet(rect(1.96, 1.52, x, z - 0.76), OAK2, t=0.26, mat=WOOD, bevel=0.03).move(0, -0.28, 0)
    yield whole(p).move(0, 146, 0)
    # --- behind the doors
    p = fresh(646)
    for (ax, ay), (bx, by) in (((a, 147), (a, 160)), ((b, 160), (b, 147))):
        L = 13.0
        m = p.mark()
        for i in range(9):                                                     # velvet
            p.sheet(rect(L / 9, z1 + 6, L * (i + 0.5) / 9, z0 - 6), ("#5a1f3c", "#471830")[i % 2], t=0, mat=KNIT)
        p.group(m).stand(ax, ay, bx, by)
    p.sheet(rect(b - a, 13, CX, -160), "#2a1226", t=0, mat=PAPER).hang(0, 0, z1)
    p.sheet(rect(b - a, z1 + 6, CX, z0 - 6), "#120a18", t=0, mat=PAPER).move(0, 160, 0)
    m = p.mark()                                                                  # the slide begins, and it is steep
    p.sheet(rect(4.6, 1.6, CX, 0), "#8f98ab", t=0, mat=TIN).lay(0, 147.0, z0)
    p.group(m)
    for i, c in enumerate((CYAN, PINK, CYAN, PINK)):
        rr = 3.6 - 0.35 * i
        p.neon([(CX + math.cos(math.tau * j / 28) * rr, 149.4 + 2.6 * i, 6.4 - 1.5 * i + math.sin(math.tau * j / 28) * rr) for j in range(28)], c, r=0.07, closed=True, glow=5)
    yield p
    # the doors themselves are movable. For the light they are shut, so here stand two that nobody can see: they look the other way
    p = fresh(647)
    p.sheet(rect(b - a, z1 - z0, CX, z0), MIDN2, t=0, mat=PAPER).turn(180, "Z").move(2 * CX, 146.55, 0)
    yield p


def outlines(body, size, font, res=1):
    """The outer contours of every letter of a word set on x = 0: [[(x, z), ...], ...]"""
    ob = kit._text_object(body, size, font, res, 0.0, fill="NONE")
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    nxt = {}
    for e in me.edges:
        a, b = e.vertices
        nxt.setdefault(a, []).append(b)
        nxt.setdefault(b, []).append(a)
    seen, out = set(), []
    for s in list(nxt):
        if s in seen:
            continue
        loop, cur = [s], s
        seen.add(s)
        while True:
            step = [q for q in nxt[cur] if q not in seen]
            if not step:
                break
            cur = step[0]
            seen.add(cur)
            loop.append(cur)
        out.append([(me.vertices[i].co.x, me.vertices[i].co.y) for i in loop])
    bpy.data.meshes.remove(me)
    keep = []
    for i, o in enumerate(out):                                                      # drop the holes in A, D, O ...
        if not any(j != i and kit._within(o[0], q) for j, q in enumerate(out)):
            keep.append(o)
    return keep


def simple(pts, tol=0.03):
    """The same line with fewer corners."""
    pts = list(pts)
    k = 0
    while k < len(pts) and len(pts) > 6:
        a, b, c = Vector(pts[k - 1]), Vector(pts[k]), Vector(pts[(k + 1) % len(pts)])
        d = c - a
        if d.length > 1e-6 and abs(d.x * (b.y - a.y) - d.y * (b.x - a.x)) / d.length < tol and (b - a).length < 1.1:
            pts.pop(k)
        else:
            k += 1
    return pts


def front_name():
    """DEAD LETTER OFFICE, in letters as tall as people, and the band they stand on."""
    p = fresh(650)
    y = 146.0
    fluted(p, -9.6, 39.6, 17.4, 0.85, 1.1, KRAFT, 2, top=STONE2)
    p.sheet(rect(49.0, 0.26, CX, 17.16), GOLD, t=0.75, mat=PAPER, bevel=0.05).move(0, -0.75, 0)
    for i in range(16):
        for x in (-8.9 + 0.8 * i, 26.9 + 0.8 * i):
            if x < 3.0 or x > 27.0:
                p.box(0.30, 0.40, 0.30, STONE, mat=PAPER, bottom=True, back=False).move(x, -0.36, 16.88)
                borrow(p)
    yield whole(p).move(0, y, 0)
    p = fresh(651)
    hoarding(p, 48.0, 18.2, RIM, MIDN, 8, tones=(1.0, 0.94, 1.06), mat=PAPER, x=-9.0)
    for i in range(15):                                           # an attic: here they sit who read the addresses
        x = -6.6 + 43.2 * i / 14
        lit(p, x, 18.95, 1.15, 1.25, ("#ffb45a", "#ffcf7a", "#ff9a5a")[i % 3], STONE, n=1, sill=False)
    p.sheet(rect(48.6, 0.20, CX, 20.72), GOLD, t=0.20, mat=PAPER, bevel=0.04).move(0, -0.20, 0)
    yield whole(p).move(0, y, 0)
    p = fresh(652)
    body, size, zz = "DEAD LETTER OFFICE", 3.72, 21.75
    obs = outlines(body, size, "Shrikhand-Regular", 1)
    xs = [q[0] for o in obs for q in o]
    k = min(1.0, 41.0 / (max(xs) - min(xs)))
    mid = (max(xs) + min(xs)) / 2
    p.text(body, size, "#f2c65c", t=0.34, font="Shrikhand-Regular", res=1, mat=PAPER, edge_col="#a06a1c")
    p.move(-mid, 0, 0).size(k, 1, k).move(CX - 0.6, -0.72, zz)
    yield whole(p).move(0, y, 0)
    p = fresh(653)
    for i, o in enumerate(obs):
        q = simple(offset(simple(o, 0.02), 0.17), 0.035)
        p.neon([((a - mid) * k + CX - 0.6, b * k + zz) for a, b in q], "#a45cff", r=0.055, y=-0.42, closed=True, glow=6.5)
    yield whole(p).move(0, y, 0)


def front_flap():
    """The gable is the flap of the envelope. Its lining is a night sky, as in the good ones."""
    y = 146.0
    p = fresh(660)
    base, tip = 25.2, 48.6                                               # half its width, its height
    flap = [(CX - base, RIM - 0.4), (CX + base, RIM - 0.4), (CX + base, RIM + 0.5)] + [(CX + q[0], q[1]) for q in ((2.6, tip - 1.9), (1.5, tip - 1.1), (0, tip - 0.75), (-1.5, tip - 1.1), (-2.6, tip - 1.9))] + [(CX - base, RIM + 0.5)]
    p.sheet(flap, "#ead7ac", t=0.5, bevel=0.08).move(0, 3.0, 0)
    p.sheet(offset(flap, -1.25), MIDN, t=0.10, mat=PAPER, bevel=0.03).move(0, 2.9, 0)
    for s in (-1, 1):                                                       # a gold line and an airmail edge along both slopes
        a, b = Vector((CX + s * base, RIM + 0.5)), Vector((CX + s * 2.6, tip - 1.9))
        d = (b - a).normalized()
        n = Vector((-d.y, d.x)) * (1 if s > 0 else -1)
        n = n if n.y < 0 else -n
        L = (b - a).length
        m = int(L / 0.95)
        for i in range(m):
            u, v = a + d * (L * (i + 0.18) / m) + n * 0.22, a + d * (L * (i + 0.72) / m) + n * 0.22
            sk = d * 0.30
            q = [(u.x, u.y), (v.x, v.y), ((v + n * 0.62 + sk).x, (v + n * 0.62 + sk).y), ((u + n * 0.62 + sk).x, (u + n * 0.62 + sk).y)]
            p.sheet(q if s < 0 else q[::-1], ("#b5405a", "#3f62ad")[i % 2], t=0, mat=PAPER).move(0, 2.97, 0)
        bar(p, tuple(a + n * 1.2), tuple(b + n * 1.2), 0.20, 0.16, GOLD, PAPER, back=False, y=2.86)
    yield whole(p).move(0, y, 0)
    p = fresh(661)
    inner = offset(flap, -2.2)                                                # stars and post horns, printed in gold
    for i in range(10):
        for j in range(26):
            x, z = CX - 25.0 + 2.0 * j + (1.0 if i % 2 else 0), RIM + 1.7 + 2.1 * i
            if not kit._within((x, z), inner) or math.hypot(x - EYE_AT[0], z - EYE_AT[1]) < 7.6:
                continue
            if (i + j) % 3 == 0:
                m = p.mark()
                p.sheet(circle(0.44, 12), GOLD, t=0, mat=PAPER, holes=[circle(0.26, 10)])
                p.sheet([(0.30, -0.30), (0.95, -0.62), (0.95, 0.02)], GOLD, t=0, mat=PAPER)
                p.sheet([(-0.80, 0.36), (0.02, 0.28), (0.02, 0.44), (-0.80, 0.48)], GOLD, t=0, mat=PAPER)
                p.group(m).move(x, 2.88, z)
            else:
                p.sheet(star(0.40 if (i + j) % 3 == 1 else 0.24, 0.13, 4 if j % 2 else 5, x, z), "#ffe08a" if j % 2 else GOLD, t=0, mat=FOIL if j % 2 else PAPER).move(0, 2.88, 0)
    yield whole(p).move(0, y, 0)
    # --- letters that look over the edge of the envelope
    prints = ("env_a", "env_c", "env_b", "env_a", "env_c", "env_b", "env_a", "env_c", "env_b")
    for i, (x, w, up, dg, yy, c) in enumerate(((-5.6, 5.4, 1.9, -9, 0.9, "#f0e2c4"), (-0.9, 6.0, 3.2, 6, 1.6, "#cfa268"), (3.9, 5.0, 2.2, -4, 0.7, "#f6efe0"), (8.9, 6.4, 1.5, 10, 1.3, "#e5b9b0"), (21.4, 6.0, 1.6, -8, 1.3, "#c6d5e2"), (26.0, 5.6, 3.0, 5, 0.8, "#f0e2c4"), (30.4, 6.2, 2.4, -7, 1.7, "#cfa268"), (34.9, 5.0, 1.4, 8, 0.8, "#f6efe0"))):
        p = fresh(670 + i)
        h = w * 0.65
        p.sheet(rect(w, h, 0, -h), c, t=0.10, mat=PAPER, bevel=0.02)
        if i in (0, 1, 2, 5, 6, 7):
            p.printed(prints[i], 0, -h / 2, h * 0.98, -0.02, 0, c, w=w * 0.98)
        else:
            p.sheet([(-w / 2 + 0.1, -0.12), (0, -h * 0.55), (w / 2 - 0.1, -0.12), (w / 2 - 0.3, -0.12), (0, -h * 0.50), (-w / 2 + 0.3, -0.12)][::-1], shade(c, 0.8), t=0, mat=PAPER).move(0, -0.02, 0)
            p.sheet(circle(0.42, 14, 0, -h * 0.50), "#b5405a", t=0.08, mat=PLASTIC, bevel=0.03).move(0, -0.09, 0)
        whole(p).turn(dg, "Y").move(x, y + yy, RIM + up)
        yield p
    p = fresh(680)                                                               # the edge itself, scalloped like good notepaper
    n = 34
    o = [(39.6, RIM - 0.35), (39.6, RIM + 0.35)]
    for i in range(n):
        a = 39.6 - 49.2 * i / n
        w = 49.2 / n
        o += [(a - w * u, RIM + 0.35 + 0.30 * math.sin(math.pi * u)) for u in (0.12, 0.3, 0.5, 0.7, 0.88, 1.0)]
    o.append((-9.6, RIM - 0.35))
    p.sheet(o, "#ead7ac", t=0.34, bevel=0.04, side_mat=PAPER).move(0, -0.42, 0)
    p.sheet(rect(49.2, 0.16, CX, RIM - 0.18), GOLD, t=0.12, mat=PAPER, bevel=0.03).move(0, -0.52, 0)
    for s in (-1, 1):                                                              # an urn at either end
        spun(p, [(0.5, 0), (0.62, 0.16, STONE, PAPER), (0.24, 0.40, STONE, PAPER), (0.78, 1.25, STONE, PAPER), (0.82, 1.5, GOLD, PAPER), (0.5, 1.62, GOLD, PAPER), (0.20, 2.1, GOLD, PAPER), (0, 2.6, GOLD, PAPER)], 12, CX + s * 23.7, 0.2, RIM + 0.4, sharp=35)
    yield whole(p).move(0, y, 0)


def front_eye():
    """The clock. It is late by it, whenever one looks. It looks back."""
    y = 146.0
    x, z = EYE_AT
    R = 5.0
    p = fresh(690)
    p.sheet(circle(R + 1.0, 56, x, z), OAK3, t=0.8, mat=WOOD, bevel=0.10).move(0, 1.9, 0)
    p.sheet(circle(R + 0.86, 56, x, z), GOLD, t=0.34, mat=PAPER, bevel=0.12, holes=[circle(R - 0.06, 48, x, z)]).move(0, 1.60, 0)
    p.sheet(circle(R, 40, x, z), "#f0dfb8", t=0, mat=PAPER).move(0, 1.86, 0)
    p.printed("dial", x, z, 2 * R - 0.1, 1.835, 0, CREAM)
    for i in range(36):
        a = math.tau * (i + 0.5) / 36
        bulb_phase(p, x + math.cos(a) * (R + 0.42), z + math.sin(a) * (R + 0.42), 0.13, "#ffdf9a", 1.56, 3.4, (i % 4) / 4.0)
    p.neon(circle(R + 1.12, 60, x, z), VIOLET, r=0.08, y=1.75, closed=True, glow=6)
    p.sheet(circle(3.02, 40, x, z), MIDN2, t=0.40, mat=PLASTIC, bevel=0.12).move(0, 1.45, 0)
    p.eye(x, z, 2.35, 1.46, "#3f9fd8", n=40)
    yield whole(p).move(0, y, 0)
    # --- lids of felt above and below would be a face. It has a brow of folded paper instead
    p = fresh(691)
    n = 11
    for i in range(n):
        a = math.radians(28 + 124 * i / (n - 1))
        u = Vector((math.cos(a), math.sin(a)))
        t = Vector((-u.y, u.x))
        c = Vector((x, z)) + u * (R + 1.0)
        l = 1.5 + 0.9 * math.sin(math.pi * i / (n - 1))
        q = [c - t * 0.62, c + u * l - t * 0.25, c + u * (l + 0.35), c + u * l + t * 0.25, c + t * 0.62]
        p.sheet([tuple(v) for v in q], ("#f0dfb4", "#d9bd84")[i % 2], t=0.10, mat=PAPER, bevel=0.03).move(0, 2.5 - 0.06 * (i % 2), 0)
    yield whole(p).move(0, y, 0)


# three glass pipes from the wall up past the gable and off towards the Moon. What rides in them is in AMBIENT
def _pipe(k):
    d = 1.12 * k
    pts = [(36.2 + d, 146.2, 4.6), (36.2 + d, 144.3, 5.2), (36.2 + d, 144.0, 7.0), (36.2 + d, 144.0, 20.0), (36.0 + d, 144.4, 25.0), (34.6 + d, 146.6, 31.5), (31.6 + d, 151.0, 38.5), (27.0 + d, 160.0, 47.0), (20.5 + d, 178.0, 59.0), (12.5 + d, 206.0, 74.0), (4.0 + d, 240.0, 91.0)]
    out = []
    P = [Vector(q) for q in pts]
    for i in range(len(P) - 1):                                                # through all of them, softly
        a, b, c, e = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(4):
            t = j / 4
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    out.append(P[-1])
    return out


def front_pipes():
    for k in range(3):
        P = _pipe(k)
        p = fresh(695 + k)
        r = 0.46
        run, nxt = 0.0, 0.0
        for i, (a, b) in enumerate(zip(P, P[1:])):
            l = (b - a).length
            u = (b - a).normalized()
            s = u.cross(Vector((0, 1, 0)) if abs(u.y) < 0.9 else Vector((0, 0, 1))).normalized()
            t = s.cross(u)
            for j in range(3):                                                  # strips of light where the glass bends
                an = math.radians((200, 262, 330)[j])
                o = (s * math.cos(an) + t * math.sin(an)) * r
                w = (t * math.cos(an) - s * math.sin(an)) * (0.05 if j else 0.09)
                q = [a + o - w, b + o - w, b + o + w, a + o + w]
                f = p._face([p.bm.verts.new(v) for v in q], ("#dff6ff", "#a8dcf0", "#8fb8e0")[j], GLASS, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
                f.normal_update()
                if f.normal.dot(o) < 0:
                    f.normal_flip()
            while nxt < run + l:                                                 # collars
                c = a + u * (nxt - run)
                p.stick(c - u * 0.11, c + u * 0.11, r * 1.16, GOLD, 10 if nxt < 45 else 7, TIN)
                if nxt < 45:
                    p.sheet(circle(r * 1.16, 10), "#7a5a2c", t=0, mat=TIN)                         # its underside, towards the plaza
                    q = Vector((0, -1, 0)).rotation_difference(-u).to_matrix()
                    for v in p.last:
                        v.co = q @ v.co + c - u * 0.112
                nxt += 2.35 if nxt < 45 else 5.0
            run += l
        yield p
        p = fresh(698 + k)
        tang = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
        p._glow(P, tang, [v * 0.30 for v in lin("#7fe0ff")], 1.05, False, 0.137, sum((b - a).length for a, b in zip(P, P[1:])))
        p.box(0.02, 0.02, 0.02, STEEL).move(*P[4])
        yield p
    p = fresh(699)
    for z in (9.0, 14.5, 19.0):                                                      # brackets
        p.box(3.7, 0.24, 0.24, IRON, mat=TIN, bottom=True).move(37.3, 144.65, z)
        for x in (35.8, 38.8):
            p.box(0.2, 1.4, 0.2, IRON, mat=TIN, bottom=True).move(x, 145.3, z)
    for k in range(3):
        p.sheet(circle(0.78, 18), GOLD2, t=0.14, mat=TIN, bevel=0.04, holes=[circle(0.45, 14)]).move(36.2 + 1.12 * k, 145.86, 4.62)
    yield p


# =================================================================================================================================
# What stands about on the plaza
# =================================================================================================================================
BRONZE, PATINA, PATINA2 = "#a06f3c", "#5f9482", "#4b7a6e"


def monument():
    """The First Dispenser. It stood on a counter for eleven years and never let go of anything."""
    r = random.Random(81)
    x0, x1, y0, y1, _, _ = solid("plaza.monument_foot")
    p = fresh(800)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    p.box(x1 - x0, y1 - y0, 0.55, STONE3, mat=CARD).move(cx, cy, 0)
    p.box(x1 - x0 - 0.5, y1 - y0 - 0.5, 0.42, STONE2, mat=CARD).move(cx, cy, 0.55)
    p.box(x1 - x0 - 0.2, y1 - y0 - 0.2, 0.13, STONE, mat=CARD, bottom=True).move(cx, cy, 0.97)
    yield p
    bx0, _, by0, by1, bz0, _ = solid("plaza.monument")
    at = lambda pts: [(bx0 + u, bz0 + v) for u, v in pts]
    # --- two cheeks of board, painted bronze, with the reel between them
    cheek = at(smooth([(0.25, 0.42), (6.9, 0.42), (7.55, 0.50), (7.62, 1.35), (7.25, 2.05), (6.55, 1.95), (5.85, 1.72), (5.35, 2.05), (5.12, 3.0), (4.55, 4.3), (3.4, 5.15), (2.1, 5.2), (0.85, 4.4), (0.10, 2.9), (0.0, 1.2)], 2))
    hub = (bx0 + 2.62, bz0 + 3.05)
    for s in (-1, 1):                                                      # built facing the audience; the one in the north is mirrored first, then turned
        flip = (lambda u: u) if s < 0 else (lambda u: 2 * hub[0] - u)
        o = [(flip(u), v) for u, v in cheek]
        mx = flip(bx0 + 4.1)
        p = fresh(801 + s)
        p.sheet(o, PATINA, t=0.62, mat=CARD, bevel=0.09, layers=3, holes=[circle(1.05, 30, *hub)], edge_col="#cfae7a")
        p.sheet(offset(o, -0.30), PATINA2, t=0.05, mat=TIN, bevel=0.03, holes=[circle(1.32, 30, *hub)]).move(0, -0.05, 0)
        p.sheet(circle(1.34, 30, *hub), BRONZE, t=0.10, mat=TIN, bevel=0.04, holes=[circle(1.04, 30, *hub)]).move(0, -0.10, 0)
        p.sheet(rrect(3.5, 1.30, 0.08, mx, bz0 + 0.62), BRONZE, t=0.07, mat=TIN, bevel=0.025).move(0, -0.12, 0)
        p.printed("plaque", mx, bz0 + 1.27, 1.16, -0.135, 0, BRONZE)
        for a in (-1.58, 1.58):
            for b in (0.80, 1.74):
                p.bolt(mx + a, bz0 + b, 0.06, -0.12, GOLD)
                borrow(p)
        p.printed("drip", flip(bx0 + 1.1), bz0 + 1.9, 1.7, -0.065, 0, PATINA)
        p.sheet(circle(1.02, 30, *hub), "#e8c274", t=0, mat=PAPER).move(0, 0.20, 0)
        for k in range(6):
            p.sheet(circle(0.98 - 0.11 * k, 26, *hub), shade("#e8c274", 0.90 if k % 2 else 1.0), t=0, mat=PLASTIC).move(0, 0.19 - 0.01 * k, 0)
        p.sheet(circle(0.40, 20, *hub), BRONZE, t=0.24, mat=TIN, bevel=0.06).move(0, -0.06, 0)
        whole(p)
        if s < 0:
            p.move(0, by0, 0)
        else:
            p.turn(180, "Z", (hub[0], 0, 0)).move(0, by1, 0)
        yield p
    yield from _dispenser_body(cheek, hub, by0, by1, bx0, bz0)
    yield from _wave(bx0, bz0, (by0 + by1) / 2)
    p = fresh(808)                                                                # a request, on the step below the loose end
    p.sheet(rrect(2.3, 0.34, 0.04, bx0 + 6.6, 0.60), BRONZE, t=0.03, mat=TIN, bevel=0.01).move(0, y0 + 0.21, 0)
    words(p, "please do not pull", 0.30, "#f3dc9c", bx0 + 6.6, y0 + 0.20, 0.69, "GochiHand-Regular", res=1, wide=2.0)
    yield p
    # --- lamps in pairs on the corners of the foot
    for i, (x, y) in enumerate(((x0 + 0.55, y0 + 0.55), (x1 - 0.55, y0 + 0.55), (x0 + 0.55, y1 - 0.55), (x1 - 0.55, y1 - 0.55))):
        p = fresh(810 + i)
        lamppost(p, x, y, 1.10, 4.3)
        yield p
    # --- flowers from all who were ever held together
    p = fresh(815)
    m = p.mark()
    for i in range(16):
        a = math.tau * i / 16
        p.sheet(scallop(0.17, 6, 0.06, per=3, cx=math.cos(a) * 0.62, cz=math.sin(a) * 0.62 + 0.8), r.choice(("#f08aa0", "#f3b84a", "#f2e6cf", "#7fb4e0")), t=0.05, mat=PAPER, bevel=0.0).move(0, -0.10 - 0.03 * (i % 2), 0)
    p.wire([(math.cos(math.tau * i / 16) * 0.62, 0, math.sin(math.tau * i / 16) * 0.62 + 0.8) for i in range(16)], 0.10, "#4f8a55", KNIT, closed=True, k=6)
    p.sheet([(-0.24, 0.26), (0.02, 0.26), (-0.10, -0.24), (-0.34, -0.16)][::-1], "#6a3a78", t=0.02, mat=DENIM, bevel=0).move(0, -0.14, 0)
    p.sheet([(0.24, 0.26), (-0.02, 0.26), (0.12, -0.20), (0.36, -0.12)], "#6a3a78", t=0.02, mat=DENIM, bevel=0).move(0, -0.13, 0)
    p.group(m).turn(-16, "X").move(12.6, y0 + 0.36, 1.10)
    for i, x in enumerate((13.9, 14.3, 14.75)):
        planted(p, 0.07, 0.16 + 0.05 * (i % 2), "#f0dfb8", PLASTIC, 8, x, y0 + 0.42 + 0.1 * (i % 2), 1.10)
    yield p


def _dispenser_body(cheek, hub, y0, y1, bx0, bz0):
    """What is between the cheeks: a belly of board, the reel, the roller, the teeth."""
    p = fresh(805)
    path = list(cheek)
    a_ = sum(path[i][0] * path[(i + 1) % len(path)][1] - path[(i + 1) % len(path)][0] * path[i][1] for i in range(len(path)))
    if a_ < 0:
        path = path[::-1]
    before = p._begin()                                                       # a skin round the outline, from cheek to cheek
    k = 1.0 / METRES[CARD]
    V = [(p.bm.verts.new((u, y0 + 0.30, v)), p.bm.verts.new((u, y1 - 0.30, v))) for u, v in inset(path, 0.34)]
    run = 0.0
    for i in range(len(V)):
        a, b = V[i], V[(i + 1) % len(V)]
        l = (b[0].co - a[0].co).length
        f = p._face((a[0], a[1], b[1], b[0]), PATINA2, CARD, ((run * k, 0), (run * k, 0.4), ((run + l) * k, 0.4), ((run + l) * k, 0)))
        f.smooth = True
        run += l
    p._end(before)
    p.tube(2.05, y1 - y0 - 1.5, "#e3b65e", 40, mat=PLASTIC, axis="Y", lid="#c99544").move(hub[0], y1 - 0.75, hub[1])
    p.tube(2.05, 0.02, "#c99544", 40, mat=PLASTIC, axis="Y", lid="#c99544").turn(180, "Z", (0, 0, 0)).move(hub[0], y1 - 0.76, hub[1])
    p.tube(0.42, y1 - y0 - 1.3, BRONZE, 18, mat=TIN, axis="Y").move(bx0 + 5.62, y1 - 0.65, bz0 + 2.42)            # the roller
    n = 13                                                                       # the teeth
    w = (y1 - y0 - 0.9) / n
    m = p.mark()
    o = [(-(y1 - y0 - 0.9) / 2, 0)] + [((y1 - y0 - 0.9) / 2, 0)]
    for i in range(n):
        x = (y1 - y0 - 0.9) / 2 - w * i
        o += [(x, 0.55), (x - w / 2, 0.86)]
    o.append((-(y1 - y0 - 0.9) / 2, 0.55))
    p.sheet(o, "#c9d0dc", t=0.08, mat=TIN, bevel=0.015, back=True)
    p.group(m).turn(90, "Z").move(bx0 + 7.45, (y0 + y1) / 2, bz0 + 1.72)
    yield p


WAVE = [(2.62, 5.12), (3.9, 4.75), (5.0, 3.85), (5.9, 2.98), (7.0, 2.68), (8.2, 2.72), (9.4, 3.15), (10.35, 4.05), (10.85, 5.25), (10.75, 6.55), (10.05, 7.55), (8.95, 7.95), (7.95, 7.65), (7.45, 6.85), (7.70, 6.10), (8.40, 5.90)]


def _wave(bx0, bz0, cy):
    """The tape, frozen in the moment it was needed most."""
    p = fresh(806)
    P = [Vector(q) for q in WAVE]
    line = []
    for i in range(len(P) - 1):
        a, b, c, e = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(3):
            t = j / 3
            line.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    line.append(P[-1])
    line = [Vector((bx0 + q.x, bz0 + q.y)) for q in line]
    n = len(line)
    nor = []
    for i in range(n):
        d = (line[min(i + 1, n - 1)] - line[max(i - 1, 0)]).normalized()
        nor.append(Vector((-d.y, d.x)))
    width = lambda t: 1.28 + 0.10 * math.sin(t * 5.0)
    k = 1.0 / METRES[PLASTIC]
    ys = 5
    for side, col in ((0.05, "#efc266"), (-0.05, "#d99f3c")):
        before = p._begin()
        run = 0.0
        rows = []
        for i, q in enumerate(line):
            t = i / (n - 1)
            u = q + nor[i] * side
            rows.append(([p.bm.verts.new((u.x, cy - width(t) + 2 * width(t) * j / ys, u.y)) for j in range(ys + 1)], run))
            if i < n - 1:
                run += (line[i + 1] - q).length
        for (a, ra), (b, rb) in zip(rows, rows[1:]):
            for j in range(ys):
                q = [a[j], b[j], b[j + 1], a[j + 1]]
                uv = [(ra * k, j * 0.05), (rb * k, j * 0.05), (rb * k, j * 0.05 + 0.05), (ra * k, j * 0.05 + 0.05)]
                if side < 0:
                    q, uv = q[::-1], uv[::-1]
                f = p._face(q, col, PLASTIC, uv)
                f.smooth = True
        p._end(before)
    for s in (-1, 1):                                                            # the cut edges, and a line of light along them
        for i in range(n - 1):
            y = cy + s * width(i / (n - 1))
            y2 = cy + s * width((i + 1) / (n - 1))
            a, b = line[i] - nor[i] * 0.05, line[i + 1] - nor[i + 1] * 0.05
            c, d = line[i + 1] + nor[i + 1] * 0.05, line[i] + nor[i] * 0.05
            q = [(a.x, y, a.y), (b.x, y2, b.y), (c.x, y2, c.y), (d.x, y, d.y)]
            f = p._face([p.bm.verts.new(v) for v in (q if s < 0 else q[::-1])], "#fbe3a4", PLASTIC, ((0, 0), (0.1, 0), (0.1, 0.01), (0, 0.01)), edge=True)
        tube = [(q.x, cy + s * (width(i / (n - 1)) + 0.06), q.y) for i, q in enumerate(line) if i >= 9 and i % 2 == 1]
        p.neon(tube, "#ffc24a", r=0.05, glow=6)
    e, d = line[-1], (line[-1] - line[-2]).normalized()                          # torn off with teeth
    for j in range(6):
        w = 2 * width(1) / 6
        y = cy - width(1) + w * (j + 0.5)
        q = [(e.x, y - w / 2, e.y), (e.x, y + w / 2, e.y), (e.x + d.x * 0.30, y, e.y + d.y * 0.30)]
        for flip in (0, 1):
            p._face([p.bm.verts.new(v) for v in (q[::-1] if flip else q)], "#e8b04e", PLASTIC, ((0, 0), (0.1, 0), (0.05, 0.1)))
    yield p
    p = fresh(807)                                                               # what it still holds
    r = random.Random(4)
    for i, (at, dy, c, w, h) in enumerate(((17, -0.5, "#f0e2c4", 1.3, 0.85), (21, 0.55, "#e5b9b0", 1.1, 0.75), (25, -0.35, "#c6d5e2", 1.2, 0.8), (29, 0.45, "#f0e2c4", 1.0, 0.7), (33, -0.2, "#cfa268", 1.2, 0.75))):
        q = line[at]
        nn = nor[at]
        m = p.mark()
        p.sheet(rect(w, h, 0, -h / 2), c, t=0.02, mat=PAPER, bevel=0, back=True)
        if i % 2 == 0:
            p.printed(("env_a", "env_c", "env_b")[i // 2], 0, 0, h * 0.98, -0.012, 0, c, w=w * 0.98)
        p.group(m).turn(r.uniform(-25, 25), "Y").turn(-90, "Z")
        # it looks out of the wave's hollow
        a = math.degrees(math.atan2(nn.y, nn.x))
        p.turn(-(a - 180), "Y").move(q.x + nn.x * 0.09, cy + dy, q.y + nn.y * 0.09)
    yield p


def lamppost(p, x, y, z, h, arm=0.62):
    """Two globes on a post of drinking straws."""
    m = p.mark()
    spun(p, [(0.26, 0), (0.26, 0.10, IRON, TIN), (0.12, 0.34, IRON, TIN), (0.085, 0.40, IRON, TIN)], 10, sharp=40)
    p.stick((0, 0, 0.36), (0, 0, h), 0.075, "#2f3a66", 8, PLASTIC, r2=0.055)
    for zz in (0.9, h * 0.62):
        p.tube(0.11, 0.09, GOLD, 8, mat=TIN).move(0, 0, zz)
        borrow(p)
    spun(p, [(0.055, h), (0.13, h + 0.08, GOLD, TIN), (0.05, h + 0.24, GOLD, TIN), (0, h + 0.50, GOLD, TIN)], 8, sharp=40)
    for s in (-1, 1):
        p.wire([(0, 0, h - 0.30), (s * arm * 0.55, 0, h - 0.42), (s * arm, 0, h - 0.16), (s * arm, 0, h + 0.02)], 0.035, GOLD, TIN, k=6)
        p.tube(0.10, 0.10, GOLD, 9, mat=TIN).move(s * arm, 0, h)
        pea(p, s * arm, 0, h + 0.31, 0.22, "#ffcf86", 4.2, 0.9, 12, 8)
    return p.group(m).move(x, y, z)


def wrapped(p, name, R, deg, z, h, on=KRAFT, n=6, lift=0.012, tilt=0.0):
    """A poster round a pillar. deg: which way it looks, 0 is towards the audience."""
    u0, v0, u1, v1, asp = kit.DECALS[name]
    w = h * asp
    before = p._begin()
    a = w / R
    rows = []
    for i in range(n + 1):
        t = i / n
        an = math.radians(deg - 90) + a * (t - 0.5)
        dz = tilt * (t - 0.5)
        rows.append([p.bm.verts.new((math.cos(an) * (R + lift), math.sin(an) * (R + lift), z + dz + s * h / 2)) for s in (-1, 1)])
    for i in range(n):
        ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        f = p._face((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]), on, PRINT, ((ua, v0), (ub, v0), (ub, v1), (ua, v1)))
        f.smooth = True
    return p._end(before)


def kiosk():
    """The pillar for posters. Under the posters there are more posters."""
    q = plan.P.solids["plaza.kiosk"]
    x, y, _ = q["at"]
    p = fresh(820)
    n = 30
    spun(p, [(2.0, 0), (2.0, 0.55, "#4a4f86", PAPER), (1.92, 0.62, GOLD, PAPER), (1.86, 0.70, GOLD, PAPER), (1.86, 4.35, "#c9ab7a", CARD), (1.95, 4.42, GOLD, PAPER), (1.95, 4.62, GOLD, PAPER)], n, sharp=30)
    names = ("po_opera", "po_lick", "po_quiet", "po_held", "po_lost")
    r = random.Random(82)
    k = 0
    for row, (z, h, m) in enumerate(((2.90, 2.35, 7), (1.55, 1.55, 9))):
        for i in range(m):
            wrapped(p, names[(k * 3 + row) % 5], 1.86, 360.0 * i / m + 26 * row + r.uniform(-4, 4), z + r.uniform(-0.1, 0.12), h * r.uniform(0.94, 1.04), "#c9ab7a", lift=0.014 + 0.010 * ((k + row) % 3), tilt=r.uniform(-0.09, 0.09))
            k += 1
    for i in range(12):                                                              # a hat with a scalloped brim
        a0, a1 = math.tau * i / 12, math.tau * (i + 1) / 12
        c = ("#2f7f86", "#e8d3a2")[i % 2]
        P = lambda a, rr, z: (math.cos(a) * rr, math.sin(a) * rr, z)
        for q in ((P(a0, 2.45, 4.72), P(a1, 2.45, 4.72), P(a1, 0.32, 5.75), P(a0, 0.32, 5.75)), (P(a0, 2.45, 4.72), P((a0 + a1) / 2, 2.48, 4.46), P(a1, 2.45, 4.72)), (P(a1, 2.45, 4.72), P((a0 + a1) / 2, 2.47, 4.46), P(a0, 2.45, 4.72)), (P(a1, 2.45, 4.71), P(a0, 2.45, 4.71), P(a0, 1.8, 4.62), P(a1, 1.8, 4.62))):
            p._face([p.bm.verts.new(v) for v in q], c, DENIM, [(v[0] * 0.2, v[1] * 0.2) for v in q])
    spun(p, [(0.40, 5.70), (0.42, 5.84, GOLD, PAPER), (0.16, 5.96, GOLD, PAPER), (0.34, 6.22, GOLD, PAPER), (0.12, 6.52, GOLD, PAPER), (0, 6.95, GOLD, PAPER)], 12, sharp=40)
    ring = [(math.cos(math.tau * i / 30) * 2.06, math.sin(math.tau * i / 30) * 2.06, 4.52) for i in range(30)]
    p.neon(ring, "#ffb83c", r=0.045, closed=True, glow=6)
    yield whole(p).turn(20, "Z").move(x, y, 0)


def letterbox():
    """It is as large as a lorry and asleep on its feet. It has eaten before."""
    x0, x1, y0, y1, z0, _ = solid("plaza.letterbox")
    red = "#c8392f"
    p = fresh(825)
    n = 28
    spun(p, [(1.30, 0), (1.30, 0.42, "#2b2834", PLASTIC), (1.16, 0.56, "#2b2834", PLASTIC), (1.12, 0.62, red, PLASTIC), (1.12, 3.30, red, PLASTIC), (1.28, 3.40, red, PLASTIC), (1.30, 3.56, shade(red, 1.15), PLASTIC), (1.20, 3.66, red, PLASTIC), (1.05, 4.05, red, PLASTIC), (0.62, 4.34, red, PLASTIC), (0.16, 4.44, red, PLASTIC), (0.16, 4.56, GOLD, TIN), (0, 4.62, GOLD, TIN)], n, sharp=28)
    # its face
    m = p.mark()
    p.sheet(rrect(1.50, 0.62, 0.20, 0, 1.98), "#1a1016", t=0.04, mat=PAPER, bevel=0).move(0, -1.14, 0)
    p.sheet(rrect(1.74, 0.86, 0.28, 0, 1.86), GOLD, t=0.16, mat=TIN, bevel=0.05, holes=[rrect(1.44, 0.56, 0.17, 0, 2.01)]).move(0, -1.28, 0)
    for i in range(7):                                                               # teeth
        x = -0.58 + 0.194 * i
        p.sheet([(x - 0.085, 2.57), (x + 0.085, 2.57), (x + 0.06, 2.37), (x - 0.06, 2.37)][::-1], "#efe6cc", t=0.08, mat=PLASTIC, bevel=0.02).move(0, -1.25, 0)
        if i % 2:
            p.sheet([(x - 0.08, 2.01), (x + 0.08, 2.01), (x + 0.05, 2.17), (x - 0.05, 2.17)], "#efe6cc", t=0.08, mat=PLASTIC, bevel=0.02).move(0, -1.24, 0)
    p.sheet(rect(0.80, 0.55, 0, 0), "#f0e2c4", t=0.02, mat=PAPER, bevel=0, back=True).turn(-62, "X").turn(9, "Y").move(0.10, -1.50, 2.02)       # a corner of the last one
    p.eye(-0.40, 3.02, 0.25, -1.08, "#4a78d0", n=20)
    p.eye(0.40, 3.02, 0.25, -1.08, "#4a78d0", n=20)
    for s in (-1, 1):                                                                 # heavy lids
        p.sheet([(s * 0.40 + math.cos(a) * 0.35, 3.03 + math.sin(a) * 0.35) for a in [math.radians(4 + 172 * i / 10) for i in range(11)]], shade(red, 0.82), t=0.14, mat=PLASTIC, bevel=0.03).move(0, -1.42, 0.02)
    p.printed("collection", 0, 1.28, 0.78, -1.165, 0, red)
    p.sheet(rrect(1.62, 0.90, 0.05, 0, 0.83), GOLD, t=0.03, mat=TIN, bevel=0.01).move(0, -1.150, 0)
    p.group(m)
    yield whole(p).turn(-28, "Z").move((x0 + x1) / 2, (y0 + y1) / 2, z0)


def benches():
    """Matches, matchboxes. Please do not strike."""
    for i, id in enumerate(("plaza.bench_a", "plaza.bench_b")):
        q = plan.P.solids[id]
        (x, y, _), (w, d, _) = q["at"], q["size"]
        p = fresh(830 + i)
        for s in (-1, 1):
            p.box(0.9, d - 0.16, 0.60, "#d9823c" if i else "#3f6fa8", mat=PAPER).move(s * 1.6, 0, 0)
            p.box(0.92, d - 0.10, 0.20, "#4a3630", mat=CORK).move(s * 1.6, 0, 0.20)
        for s in (-1, 1):
            for j in range(3):
                yy = s * (0.20 + 0.195 * j)
                p.stick((-w / 2 + 0.05, yy, 0.70), (w / 2 - 0.35, yy, 0.70), 0.095, shade("#e3bf82", 0.94 + 0.05 * j), 7, WOOD)
                p.stick((-w / 2 + 0.06, yy, 0.70), (-w / 2 + 0.03, yy, 0.70), 0.094, "#c9a468", 7, WOOD)
                p.ball(0.15, ("#b5405a", "#c8503a")[j % 2], 9, 6, PAPER, squash=0.9).move(w / 2 - 0.22, yy, 0.70)
        p.box(4.5, 0.10, 0.74, ("#c8503a", "#2f7f86")[i], mat=PAPER, bottom=True).move(-0.1, 0, 0.78)
        for yaw in (0, 180):
            m = p.mark()
            p.sheet(rect(4.2, 0.50, 0, 0.90), CREAM, t=0, mat=PAPER).move(0, -0.062, 0)
            words(p, ("SAFETY LETTERS", "DO NOT STRIKE")[i], 0.44, ("#8d2c32", "#28405f")[i], -0.5, -0.074, 0.98, "Bungee-Regular", res=1, wide=2.7)
            p.sheet(star(0.18, 0.08, 8, 1.55, 1.15), GOLD, t=0, mat=PAPER).move(0, -0.074, 0)
            p.group(m).turn(yaw, "Z").move(-0.1, 0, 0)
        yield whole(p).turn(q["yaw"], "Z").move(x, y, 0)


def planters():
    """Two trees of paper, each in a drawer from the Office."""
    r = random.Random(83)
    for i, id in enumerate(("plaza.planter_a", "plaza.planter_b")):
        q = plan.P.solids[id]
        (x, y, _), (w, d, _) = q["at"], q["size"]
        p = fresh(840 + i)
        c = ("#7a4a3a", "#8a5a3c")[i]
        p.box(w - 0.1, d - 0.1, 1.42, c, mat=WOOD, top="#3c2f2c")
        for (a, b, e, f) in ((-w / 2, w / 2, -d / 2, -d / 2 + 0.12), (-w / 2, w / 2, d / 2 - 0.12, d / 2), (-w / 2, -w / 2 + 0.12, -d / 2, d / 2), (w / 2 - 0.12, w / 2, -d / 2, d / 2)):
            p.box(b - a, f - e, 0.14, shade(c, 1.25), mat=WOOD).move((a + b) / 2, (e + f) / 2, 1.42)
        for yaw, ww in ((0, w), (180, w)):
            m = p.mark()
            for s in (-1, 1):
                p.sheet(rrect(ww / 2 - 0.35, 1.05, 0.05, s * ww / 4, 0.20), shade(c, 1.16), t=0.05, mat=WOOD, bevel=0.03).move(0, -0.05, 0)
                p.sheet(rrect(0.86, 0.36, 0.04, s * ww / 4, 0.72), GOLD, t=0.03, mat=TIN, bevel=0.01).move(0, -0.08, 0)
                words(p, (("TREES", "SMALL"), ("LEAVES", "SOME"))[i][s > 0], 0.24, "#3f2810", s * ww / 4, -0.092, 0.82, "SpecialElite-Regular", res=0)
                p.ball(0.09, GOLD, 8, 5, TIN).move(s * ww / 4, -0.12, 0.45)
            p.group(m).move(0, -(d - 0.1) / 2, 0).turn(yaw, "Z")
        # a trunk of rolled newspaper, a crown of crumpled green
        p.wire([(0, 0, 1.3), (0.12, 0.05, 2.5), (-0.10, 0, 3.6), (0.05, 0, 4.7)], 0.24, "#cfc6b4", NEWS, k=10, r2=0.15)
        p.wire([(-0.08, 0, 3.3), (-0.7, 0.1, 4.1), (-1.0, 0.1, 4.8)], 0.11, "#cfc6b4", NEWS, k=7)
        p.wire([(0.0, 0, 3.6), (0.7, -0.2, 4.4), (0.9, -0.2, 5.0)], 0.10, "#cfc6b4", NEWS, k=7)
        leafy = ("#58b48a", "#74b866")[i]
        for (a, b, z, rr, n) in ((-1.05, 0.1, 5.1, 1.0, 9), (1.0, -0.2, 5.3, 1.05, 9), (0.05, 0.0, 6.0, 1.45, 12), (0.1, -0.75, 4.9, 0.85, 8), (0.0, 0.85, 5.0, 0.85, 8)):
            for k in range(3):                                                       # clouds of felt, three through each other, stitched
                m = p.mark()
                c = shade(leafy, (1.0, 0.86, 1.14)[k] * r.uniform(0.95, 1.05))
                p.sheet(scallop(rr, n, rr * 0.22, per=3, rng=r), c, t=0.09, mat=KNIT, bevel=0, back=True, scale=0.7).move(0, -0.045, 0)
                p.stitch(circle(rr * 0.82, 20), -0.065, "#e3efc8", 0.13, 0.13, 0.026)
                p.group(m).turn(60 * k + r.uniform(-10, 10), "Z").move(a, b, z)
            p.ball(rr * 0.60, shade(leafy, 0.85), 8, 5, KNIT).move(a, b, z)
        for k in range(9):                                                          # blossoms that are buttons
            a, e = r.uniform(0, math.tau), r.uniform(-0.3, 1.1)
            u = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            cc = Vector((0.05, 0, 5.6)) + Vector((u.x * 1.6, u.y * 1.0, u.z * 1.5))
            p.ball(0.13, r.choice(("#f08aa0", "#f3b84a", "#f2e6cf")), 7, 5, PLASTIC, squash=0.6).move(*cc)
            borrow(p)
        flower(p, -w / 2 + 0.5, 0.2, 1.4, 0.5, "#f3b84a", 1)
        flower(p, w / 2 - 0.6, -0.3, 1.4, 0.6, "#f08aa0", 0, 6, 200)
        flower(p, w / 2 - 0.4, 0.4, 1.4, 0.4, "#7fb4e0", 2, -5, 40)
        yield whole(p).turn(q["yaw"], "Z").move(x, y, 0)


def plaza_things():
    p = fresh(850)
    crate(p, "plaza.crates_a", "#c79a5c", labels=(("s", "this_way_up", -0.45, 0.1, 1.1), ("s", "fragile", 0.45, 0.35, 0.42, 4), ("e", "env_c", 0.1, 0.2, 0.9), ("w", "barcode", 0.0, -0.2, 0.6), ("n", "too_late", 0, 0.3, 0.42, -5), ("t", "stamp_here", 0.2, 0.0, 1.0, 12)))
    yield p
    p = fresh(851)
    crate(p, "plaza.crates_b", "#b98a4e", tape="#8d4a4a", labels=(("s", "fragile", 0.0, 0.3, 0.45, -3), ("s", "env_a", 0.4, -0.35, 0.8, 3), ("w", "this_way_up", 0.1, 0.0, 1.1, 180), ("n", "this_way_up", -0.4, 0.1, 1.0), ("e", "postmark", 0.0, 0.2, 0.7, 14)))
    yield p
    p = fresh(852)                                                                  # little flags, left over from a celebration nobody was told about
    bunting(p, (-0.2, 95.2, B1 + 4.3), (30.1, 99.5, B1 + 2.6), 2.3, 44, ("#c8606f", "#e8d3a2", "#4a5a96", "#d8a43c"), 0.50, 0.68, 0.018)
    bunting(p, (-3.4, 100.6, 6.7), (-9.0, 106.2, 9.6), 0.8, 10, ("#c8606f", "#e8d3a2", "#4a5a96", "#d8a43c"), 0.50, 0.68, 0.018)
    bunting(p, (-3.4, 100.6, 6.7), (-6.3, 95.35, B1 + 1.5), 0.5, 8, ("#c8606f", "#e8d3a2", "#4a5a96", "#d8a43c"), 0.50, 0.68, 0.018, seed=2)
    bunting(p, (38.15, 99.8, B1 + 4.5), (39.0, 110.2, 9.6), 0.9, 14, ("#c8606f", "#e8d3a2", "#4a5a96", "#d8a43c"), 0.50, 0.68, 0.018, seed=1)
    yield p
    yield from kiosk()
    yield from letterbox()
    yield from benches()
    yield from planters()
    for s, x in ((0, 2.5), (1, 27.5)):
        p = lion(s)
        yield whole(p).move(x, 137.7, 0)



# =================================================================================================================================
# What moves. Every piece is built around its own joint and looks at the audience
# =================================================================================================================================
def leaf(p, w, h, color, t=0.12, rows=((0.10, 0.42), (0.46, 0.94)), cols=2, trim=None, mat=WOOD):
    """A panelled door, alike on both sides, its hinge at the origin, standing along +x."""
    m = p.mark()
    p.sheet(rect(w - 0.03, h - 0.03, 0, 0.015), color, t=t, mat=mat, bevel=0.02, back=True, turned=True).move(0, 0, 0)
    for f in [f for f in {f for v in p.last for f in v.link_faces} if f.normal.y > 0.9]:
        for l in f.loops:
            c = lin(color)
            l[p.col] = (c[0], c[1], c[2], mat / 32.0)
    for lo, hi in rows:
        for i in range(cols):
            cw = (w - 0.34) / cols
            x = -w / 2 + 0.17 + cw * (i + 0.5)
            p.sheet(rrect(cw - 0.16, (hi - lo) * h - 0.16, 0.04, x, lo * h + 0.08, n=2), trim or shade(color, 1.18), t=0.035, mat=mat, bevel=0.032, turned=True).move(0, -0.035, 0)
            p.both(t / 2)
    p.group(m).move(w / 2, 0, 0)
    return p


def door_41():
    p = fresh(900)
    w, h, c = 3.2, 4.35, "#8a4234"
    leaf(p, w, h, c, rows=((0.05, 0.36), (0.50, 0.95)))
    # the number, a knocker that is a paper clip, and a peephole that peeps back
    p.text("41", 0.86, GOLD, t=0.06, font="Shrikhand-Regular", res=2, mat=TIN).move(1.62, -0.06, 3.02)
    p.eye(1.62, 2.62, 0.13, -0.02, "#4a9a6a", n=14)
    p.sheet(rrect(1.10, 0.30, 0.05, 1.6, 1.78, n=2), GOLD, t=0.05, mat=TIN, bevel=0.018, holes=[rrect(0.84, 0.10, 0.03, 1.6, 1.88, n=2)]).move(0, -0.05, 0)
    p.sheet(rrect(0.88, 0.14, 0.03, 1.6, 1.86, n=2), "#1a1216", t=0, mat=PAPER).move(0, -0.012, 0)
    p.sheet(rrect(1.10, 0.30, 0.05, 1.6, 1.78, n=2), GOLD, t=0.05, mat=TIN, bevel=0.018).turn(180, "Z").move(3.2, 0.17, 0)
    for y, s in ((-0.10, 1), (0.22, 1)):
        p.ball(0.095, GOLD, 10, 7, TIN).move(2.86, y, 1.95)
        p.stick((2.86, 0, 1.95), (2.86, y, 1.95), 0.03, GOLD, 6, TIN)
    # a wreath: somebody had time
    for i in range(15):
        a = math.tau * i / 15
        cc = FIVE[i % 5]
        p.sheet(circle(0.13, 8, 0.78 + math.cos(a) * 0.36, 3.15 + math.sin(a) * 0.36), cc, t=0.05, mat=PAPER, bevel=0.015).move(0, -0.09 - 0.02 * (i % 2), 0)
        borrow(p)
    for s in (-1, 1):
        p.sheet(smooth([(0.78, 2.80), (0.78 + s * 0.28, 2.95), (0.78 + s * 0.34, 2.70)], 2)[::s], "#c8606f", t=0.03, mat=DENIM, bevel=0).move(0, -0.13, 0)
    return p


def door_party():
    p = fresh(901)
    w, h = 3.0, 4.2
    leaf(p, w, h, "#e6cfa6", rows=((0.05, 0.38), (0.44, 0.95)), trim="#f1dfba")
    p.sheet(rrect(1.7, 0.72, 0.04, 1.5, 2.22), "#f5e8cb", t=0.04, mat=PAPER, bevel=0.01).turn(-3, "Y", (1.5, 0, 2.5)).move(0, -0.08, 0)
    words(p, "come in!", 0.52, "#c8303a", 1.5, -0.09, 2.50, "GochiHand-Regular", res=2).turn(-3, "Y", (1.5, 0, 2.5))
    words(p, "it is open", 0.26, "#7a6a86", 1.5, -0.09, 2.30, "GochiHand-Regular", res=1).turn(-3, "Y", (1.5, 0, 2.5))
    for y in (-0.10, 0.22):
        p.ball(0.095, GOLD, 10, 7, TIN).move(2.68, y, 1.95)
        p.stick((2.68, 0, 1.95), (2.68, y, 1.95), 0.03, GOLD, 6, TIN)
    paperchain(p, (0.18, -0.10, 3.86), (2.82, -0.10, 3.86), 0.42, r=0.12, w=0.08, k=6)
    paperchain(p, (0.18, 0.22, 3.86), (2.82, 0.22, 3.86), 0.42, r=0.12, w=0.08, k=6, seed=2)
    return p


def door_balcony():
    """One leaf with eight panes. The other one is the same, turned round: its hinge runs through the middle of its thickness."""
    p = fresh(902)
    w, h, t = 1.8, 4.4, 0.12
    c = MAGN
    holes = [rrect(0.62, 0.72, 0.03, 0.52 + 0.76 * i, 1.10 + 0.80 * j, n=1) for i in range(2) for j in range(4)]
    m = p.mark()
    p.sheet(rect(w - 0.03, h - 0.03, w / 2, 0.015), c, t=t, mat=WOOD, bevel=0.018, holes=holes, turned=True)
    p.both(t / 2)
    p.group(m)
    for v in p.last:                                       # both() has turned it about the origin: bring the back over the front
        if v.co.x < 0:
            v.co.x += w
    for y, s in ((0.050, 0), (0.070, 180)):
        for i in range(2):
            for j in range(4):
                x = 0.52 + 0.76 * i
                p.sheet(rect(0.62, 0.72), shade("#5a6fa8", 0.85 + 0.1 * ((i + j) % 3)), t=0, mat=GLASS).turn(s, "Z").move(x, y, 1.10 + 0.80 * j)
    for y0, s in ((-0.03, 0), (t + 0.03, 180)):
        p.sheet(rrect(1.34, 0.72, 0.04, 0, 0.20, n=2), shade(c, 1.08), t=0.03, mat=WOOD, bevel=0.028, turned=True).turn(s, "Z").move(w / 2, y0, 0)
        p.box(0.09, 0.05, 0.34, GOLD, mat=TIN, bottom=True).move(w - 0.12, y0 + (0.0 if s == 0 else 0.0), 1.86)
        p.wire([(w - 0.12, y0, 2.02), (w - 0.12, y0 + (-0.09 if s == 0 else 0.09), 2.02), (w - 0.30, y0 + (-0.09 if s == 0 else 0.09), 2.02)], 0.022, GOLD, TIN, k=5)
    return whole(p).move(0, -t / 2, 0)


def letter_flap():
    """The flap of the letter slot, hanging from its upper edge."""
    p = fresh(903)
    p.sheet(rrect(1.58, 0.88, 0.05, 0, -0.89, n=2), GOLD, t=0.05, mat=TIN, bevel=0.018, back=True).move(0, -0.025, 0)
    p.sheet(rrect(1.36, 0.66, 0.05, 0, -0.78, n=2), shade(GOLD, 1.15), t=0.025, mat=TIN, bevel=0.02).move(0, -0.045, 0)
    p.wire([(math.cos(a) * 0.15 - 0.05, -0.06, -0.47 + math.sin(a) * 0.15) for a in [math.tau * i / 14 for i in range(14)]], 0.028, GOLD2, TIN, closed=True, k=5)
    p.wire([(-0.05, -0.06, -0.32), (-0.36, -0.06, -0.30)], 0.024, GOLD2, TIN, k=5)
    p.sheet([(0.06, -0.60), (0.40, -0.70), (0.40, -0.46)], GOLD2, t=0.03, mat=TIN, bevel=0.01).move(0, -0.075, 0)
    p.stick((-0.80, 0, 0), (0.80, 0, 0), 0.032, GOLD2, 7, TIN)
    return p


def flame():
    """A candle's flame, standing on its wick."""
    p = fresh(904)
    spun(p, [(0, -0.01), (0.030, 0.035, "#ffb347", NEON), (0.026, 0.07, "#ffd98a", NEON), (0, 0.15, "#fff0c0", NEON)], 7, sharp=90)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(0, 0.055, 0.34, "#ffa640", 0, power=0.9, phase=0.137)
    return p


def flame_big():
    """Fire of tissue paper, for a hearth nobody has to be afraid of."""
    p = fresh(905)
    for k, (c, s, y) in enumerate((("#e8461e", 1.0, 0.03), ("#ff8a24", 0.74, 0.0), ("#ffd05a", 0.46, -0.03))):
        o = [(-0.17, 0), (-0.21, 0.16), (-0.13, 0.30), (-0.15, 0.44), (-0.05, 0.36), (0.02, 0.62), (0.08, 0.40), (0.15, 0.50), (0.14, 0.30), (0.21, 0.15), (0.16, 0)]
        for yaw in (0, 90):
            p.sheet([(x * s, z * s) for x, z in o][::-1], c, t=0, mat=PULSE).move(0, y, 0)
            p.both(y)
            p.turn(yaw + 25 * k, "Z")
            pulse(p, 0.137 + 0.05 * k)
    p.halo(0, 0.26, 0.85, "#ff7a2a", 0, power=0.55, phase=0.137)
    return p


def _balloon(seed, prof, string=1.7, eyes=False):
    p = fresh(seed)
    spun(p, [(0.0, 0.02)] + [(a, b, "#f4f1ea", PLASTIC) for a, b in prof], 16, sharp=90)
    p.tube(0.045, 0.06, "#e6e2d8", 7, r2=0.02, mat=PLASTIC).move(0, 0, -0.035)
    n = 9
    p.wire([(0.03 * math.sin(i * 1.3), 0.02 * math.cos(i * 1.7), -string * i / n) for i in range(n + 1)], 0.007, "#d9d2c2", PLASTIC, k=3)
    if eyes:
        p.eye(-0.13, 0.62, 0.115, -0.375, "#5a4a8a", n=12)
        p.eye(0.14, 0.63, 0.13, -0.365, "#5a4a8a", n=12)
    return p


def balloon_a():
    return _balloon(906, [(0.06, 0.05), (0.24, 0.20), (0.39, 0.46), (0.43, 0.70), (0.37, 0.92), (0.22, 1.06), (0, 1.12)])


def balloon_b():
    return _balloon(907, [(0.05, 0.04), (0.16, 0.18), (0.25, 0.46), (0.27, 0.86), (0.25, 1.22), (0.16, 1.42), (0, 1.50)])


def balloon_c():
    """This one has seen what you have in your hand."""
    return _balloon(908, [(0.06, 0.05), (0.25, 0.20), (0.40, 0.46), (0.44, 0.70), (0.38, 0.92), (0.22, 1.06), (0, 1.12)], eyes=True)


def record():
    p = fresh(909)
    spun(p, [(0.36, -0.012), (0.37, 0.0, "#1c1a22", PLASTIC), (0.36, 0.012, "#2a2733", PLASTIC), (0.33, 0.016, "#1c1a22", PLASTIC), (0.29, 0.012, "#34303e", PLASTIC), (0.25, 0.016, "#1c1a22", PLASTIC), (0.21, 0.012, "#34303e", PLASTIC), (0.16, 0.016, "#1c1a22", PLASTIC), (0, 0.016, "#d8456a", PAPER)], 24, sharp=20)
    p.printed("disc_a", 0, 0, 0.28, 0, 0, "#d8456a").lay(0, 0, 0.024)
    p.stick((0, 0, 0), (0, 0, 0.07), 0.012, GOLD, 6, TIN)
    return p


def piano_lid():
    """The lid over the keys: its hinge is the origin, it lies shut towards the audience."""
    p = fresh(910)
    body = "#7a3f3a"
    p.sheet(rrect(3.44, 0.60, 0.05, 0, -0.60, n=2), shade(body, 1.05), t=0.05, mat=WOOD, bevel=0.018, back=True).lay(0, 0, 0.05)
    p.sheet(rrect(1.2, 0.26, 0.04, 0, -0.43, n=2), GOLD, t=0.012, mat=TIN, bevel=0.0).lay(0, 0, 0.062)
    words(p, "one finger only", 0.17, "#4a3014", 0, 0, -0.36, "GochiHand-Regular", res=1).lay(0, 0, 0.068)
    p.stick((-1.72, 0, 0.02), (1.72, 0, 0.02), 0.03, GOLD2, 7, TIN)
    return p


def present():
    """A box of 1.3 m in gift paper, open at the top. Origin in the middle of its underside."""
    p = fresh(911)
    w, h = 1.30, 1.12
    for yaw in (0, 90, 180, 270):
        m = p.mark()
        p.sheet(rect(w, h), "#2f9aa0", t=0, mat=PAPER)
        p.printed("gift", 0, h / 2, h, -0.008, 0, "#2f9aa0", w=w)
        p.sheet(rect(0.22, h), "#c8453a", t=0.01, mat=DENIM, bevel=0).move(0, -0.022, 0)
        p.sheet(rect(w - 0.06, h - 0.03, 0, 0.03), "#e8d3a6", t=0, mat=CARD).turn(180, "Z").move(0, 0.05, 0)       # the inside
        p.sheet(rect(w, 0.05, 0, 0), CORE, t=0, mat=PAPER).lay(0, 0, h)
        p.group(m).move(0, -w / 2, 0).turn(yaw, "Z")
    p.sheet(rect(w - 0.08, w - 0.08, 0, -(w - 0.08) / 2), "#8a5a4a", t=0, mat=PAPER).lay(0, 0, 0.04)
    r = random.Random(9)
    for i in range(9):                                                 # tissue paper
        a = math.tau * i / 9
        q = Vector((math.cos(a) * 0.42, math.sin(a) * 0.42, 0.55))
        o = [q + Vector((r.uniform(-0.26, 0.26), r.uniform(-0.26, 0.26), z)) for z in (-0.3, -0.1, 0.38, 0.30)]
        for flip in (0, 1):
            p._face([p.bm.verts.new(v) for v in (o[::-1] if flip else o)], ("#f3c3c8", "#fbe6d8")[i % 2], PAPER, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
    m = p.mark()                                                        # the card on its string
    p.sheet(rrect(0.98, 0.60, 0.06, 0.0, -0.60, n=2), "#f8f0dc", t=0.015, mat=PAPER, bevel=0, back=True)
    p.printed("present_card", 0, -0.30, 0.58, -0.012, 0, "#f8f0dc")
    p.wire([(-0.40, 0, -0.30), (-0.2, 0, 0.10), (0.05, 0.05, 0.42)], 0.010, "#c8453a", KNIT, k=4)
    p.group(m).turn(6, "Y").turn(-6, "X").move(0.12, -w / 2 - 0.05, 0.72)
    return p


def present_lid():
    """Its lid, with a bow as large as an armchair. Origin in the middle of the lid's underside."""
    p = fresh(912)
    w, h = 1.42, 0.26
    for yaw in (0, 90, 180, 270):
        m = p.mark()
        p.sheet(rect(w, h), "#38aeb0", t=0, mat=PAPER)
        p.sheet(rect(0.24, h), "#c8453a", t=0.008, mat=DENIM, bevel=0).move(0, -0.012, 0)
        p.sheet(rect(w - 0.04, h - 0.02), "#e8d3a6", t=0, mat=CARD).turn(180, "Z").move(0, 0.02, 0)
        p.group(m).move(0, -w / 2, 0).turn(yaw, "Z")
    p.sheet(rect(w, w, 0, -w / 2), "#2f9aa0", t=0, mat=PAPER).lay(0, 0, h)
    p.printed("gift", 0, 0, w, 0, 0, "#2f9aa0", w=w).lay(0, 0, h + 0.008)
    p.sheet(rect(w - 0.04, w - 0.04, 0, -(w - 0.04) / 2), "#e8d3a6", t=0, mat=CARD).hang(0, 0, h - 0.02)
    for a in (0, 90):
        p.sheet(rect(w, 0.24, 0, -0.12), "#c8453a", t=0, mat=DENIM).lay(0, 0, h + 0.018 + 0.002 * (a > 0), a)
    for i, (a, l, up) in enumerate(((20, 0.62, 0.34), (160, 0.62, 0.34), (90, 0.50, 0.42), (200, 0.60, 0.30), (-20, 0.60, 0.30), (270, 0.50, 0.40))):     # loops
        n = 12
        c = shade("#c8453a", (1.0, 1.12, 0.9)[i % 3])
        pts = [(math.sin(math.pi * t / n) * l * (0.55 + 0.45 * math.sin(math.pi * t / n)), up * (1 - math.cos(math.tau * t / n)) * 0.55) for t in range(n + 1)]
        pts = [(u, v) for u, v in pts]
        m = p.mark()
        for flip in (0, 1):
            before = p._begin()
            R = [[p.bm.verts.new((u * (0.6 if t > n / 2 else 1.0), s * 0.15, v + (0.10 if t > n / 2 else 0.0))) for s in (-1, 1)] for t, (u, v) in enumerate(pts)]
            for x0, x1 in zip(R, R[1:]):
                q = [x0[0], x1[0], x1[1], x0[1]]
                f = p._face(q[::-1] if flip else q, shade(c, 0.78) if flip else c, DENIM, ((0, 0), (0.05, 0), (0.05, 0.05), (0, 0.05)))
                f.smooth = True
            p._end(before)
        p.group(m).turn(a, "Z").move(0, 0, h + 0.03)
    p.ball(0.14, "#d8554a", 10, 7, DENIM, squash=0.8).move(0, 0, h + 0.14)
    return p


def chandelier():
    """Bottles, a hoop and candle ends. Origin at the hook in the ceiling."""
    p = fresh(913)
    z = -1.75
    p.stick((0, 0, 0), (0, 0, z + 0.7), 0.022, "#4a3a2c", 5, PLASTIC)
    p.tube(0.16, 0.08, GOLD2, 12, mat=TIN).move(0, 0, -0.08)
    R = 0.92
    hoop = [(math.cos(math.tau * i / 24) * R, math.sin(math.tau * i / 24) * R, z) for i in range(24)]
    p.wire(hoop, 0.045, OAK2, WOOD, closed=True, k=6)
    for i in range(3):
        a = math.tau * i / 3 + 0.2
        p.stick((math.cos(a) * R, math.sin(a) * R, z), (0, 0, z + 0.7), 0.014, "#6a5a4a", 4, PLASTIC)
    for i in range(8):
        a = math.tau * i / 8
        x, y = math.cos(a) * R, math.sin(a) * R
        c = ("#3f8f5a", "#b5702c", "#4a78b8", "#3f8f5a")[i % 4]
        spun(p, [(0, -0.54), (0.105, -0.53, c, PLASTIC), (0.11, -0.22, c, PLASTIC), (0.045, -0.06, c, PLASTIC), (0.042, 0.06, shade(c, 1.2), PLASTIC), (0.052, 0.07, shade(c, 1.2), PLASTIC), (0.052, 0.10, shade(c, 1.2), PLASTIC), (0, 0.10, CREAM, PLASTIC)], 9, x, y, z + 0.02, sharp=40)
        p.tube(0.030, 0.15, CREAM, 6, mat=PLASTIC).move(x, y, z + 0.11)
        spun(p, [(0, 0), (0.026, 0.03, "#ffb347", NEON), (0, 0.12, "#fff0c0", NEON)], 6, x, y, z + 0.27, sharp=90)
        for f in {f for v in p.last for f in v.link_faces}:
            f[p.edge] = 2
            for l in f.loops:
                l[p.aux].uv = (0.137, 0.5)
        p.halo(x, z + 0.32, 0.34, "#ffa640", y, power=0.75, phase=0.137)
    p.ball(0.13, GOLD, 10, 7, TIN).move(0, 0, z + 0.62)
    for i in range(8):                                                 # corks and buttons on threads
        a = math.tau * (i + 0.5) / 8
        p.stick((math.cos(a) * R, math.sin(a) * R, z), (math.cos(a) * R, math.sin(a) * R, z - 0.22 - 0.1 * (i % 2)), 0.006, CREAM, 3, PLASTIC)
        borrow(p)
        p.ball(0.045, FIVE[i % 5], 7, 5, PLASTIC).move(math.cos(a) * R, math.sin(a) * R, z - 0.24 - 0.1 * (i % 2))
        borrow(p)
    return p


def lamp_fringe():
    """The lamp in the hall, with its fringe. Origin at the ceiling."""
    p = fresh(914)
    z = -5.9
    p.stick((0, 0, 0), (0, 0, z + 0.75), 0.018, "#4a3a2c", 5, PLASTIC)
    p.tube(0.10, 0.12, GOLD, 9, mat=TIN).move(0, 0, z + 0.66)
    n = 16
    cols = ("#b5455a", "#d9a548")
    prof = [(0.62, 0.0), (0.56, 0.26), (0.34, 0.54), (0.10, 0.70)]
    for flip in (0, 1):
        before = p._begin()
        V = [[p.bm.verts.new((math.cos(math.tau * i / n) * (r - 0.012 * flip) * (1.0 if i % 2 else 0.955), math.sin(math.tau * i / n) * (r - 0.012 * flip) * (1.0 if i % 2 else 0.955), z + q)) for i in range(n)] for r, q in prof]
        for j in range(3):
            for i in range(n):
                q = [V[j][i], V[j][(i + 1) % n], V[j + 1][(i + 1) % n], V[j + 1][i]]
                p._face(q[::-1] if flip else q, "#f6dcae" if flip else cols[(i // 2) % 2], DENIM, ((0, 0), (0.05, 0), (0.05, 0.05), (0, 0.05)))
        p._end(before)
    for i in range(32):                                                 # the fringe
        a = math.tau * (i + 0.5) / 32
        t = Vector((-math.sin(a), math.cos(a), 0)) * 0.035
        o = Vector((math.cos(a) * 0.605, math.sin(a) * 0.605, z + 0.02))
        q = [o - t, o + t, o + t * 0.5 - Vector((0, 0, 0.20)), o - t * 0.5 - Vector((0, 0, 0.20))]
        for flip in (0, 1):
            p._face([p.bm.verts.new(v) for v in (q if flip else q[::-1])], GOLD, KNIT, ((0, 0), (0.02, 0), (0.02, 0.06), (0, 0.06)), edge=True)
    pea(p, 0, 0, z + 0.12, 0.16, "#ffc070", 4.6, 0.9, 12, 8)
    p.stick((0, 0, z + 0.26), (0, 0, z + 0.68), 0.03, GOLD, 6, TIN)
    return p


def fan_blades():
    """Five blades cut from bottle plastic. The hub is the origin, it turns about y."""
    p = fresh(915)
    for i in range(5):
        a = 72 * i
        o = smooth([(0.10, -0.06), (0.55, -0.34), (1.25, -0.40), (1.46, -0.10), (1.30, 0.22), (0.60, 0.16), (0.12, 0.10)], 1)
        m = p.mark()
        p.sheet(o, ("#e8c25c", "#d96a5a", "#4aa3a0", "#e8c25c", "#4a78b8")[i], t=0.03, mat=PLASTIC, bevel=0.008, back=True)
        p.group(m).turn(24, "X").turn(-a, "Y")
    p.tube(0.17, 0.24, IRON, 12, mat=TIN, axis="Y").move(0, 0.12, 0)
    p.tube(0.17, 0.02, IRON, 12, mat=TIN, axis="Y").turn(180, "Z").move(0, 0.10, 0)
    return p


def bird():
    """A paper crane at rest: body, neck, tail. Origin between its shoulders."""
    p = fresh(916)
    w, s, d = "#f4efe2", "#dcd3c2", "#c3b8a6"

    def tri(pts, c):
        for flip in (0, 1):
            p._face([p.bm.verts.new(v) for v in (pts[::-1] if flip else pts)], c if not flip else shade(c, 0.86), PAPER, [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)][:len(pts)])
    k = [(0, -0.30, -0.02), (0.11, 0, 0.0), (0, 0.32, 0.0), (-0.11, 0, 0.0)]                 # seen from above
    low, top = (0, 0.0, -0.24), (0, 0.02, 0.10)
    for a, b in zip(k, k[1:] + k[:1]):
        tri([low, b, a], s)
        tri([top, a, b], w)
    tri([(0.05, -0.22, -0.04), (-0.05, -0.22, -0.04), (0, -0.52, 0.36)], w)                      # neck
    tri([(0.05, -0.22, -0.04), (0, -0.52, 0.36), (0, -0.16, -0.12)], s)
    tri([(-0.05, -0.22, -0.04), (0, -0.16, -0.12), (0, -0.52, 0.36)], d)
    tri([(0.022, -0.51, 0.36), (-0.022, -0.51, 0.36), (0, -0.70, 0.27)], "#d8606a")                  # beak
    tri([(0, -0.51, 0.40), (0.022, -0.51, 0.35), (0, -0.70, 0.27)], w)
    tri([(0, -0.51, 0.40), (0, -0.70, 0.27), (-0.022, -0.51, 0.35)], s)
    tri([(0.05, 0.24, -0.02), (-0.05, 0.24, -0.02), (0, 0.66, 0.30)], w)                           # tail
    tri([(0.05, 0.24, -0.02), (0, 0.66, 0.30), (0, 0.18, -0.10)], s)
    tri([(-0.05, 0.24, -0.02), (0, 0.18, -0.10), (0, 0.66, 0.30)], d)
    for x in (0.05, -0.05):
        p.stick((x, 0.0, -0.18), (x, 0.0, -0.36), 0.008, "#c8803a", 3, PLASTIC)
    return p


def bird_wing():
    """One wing, going out along +x."""
    p = fresh(917)
    for pts, c in (([(0.03, -0.17, 0.03), (0.46, -0.10, 0.06), (0.46, 0.05, 0.08), (0.03, 0.02, 0.07)], "#f4efe2"), ([(0.03, 0.02, 0.07), (0.46, 0.05, 0.08), (0.40, 0.15, 0.05), (0.03, 0.20, 0.03)], "#e2d9c8"),
                   ([(0.46, -0.10, 0.06), (0.86, 0.02, 0.0), (0.46, 0.05, 0.08)], "#f4efe2"), ([(0.46, 0.05, 0.08), (0.86, 0.02, 0.0), (0.40, 0.15, 0.05)], "#dcd3c2")):
        for flip in (0, 1):
            p._face([p.bm.verts.new(v) for v in (pts[::-1] if flip else pts)], c if not flip else shade(c, 0.85), PAPER, [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)][:len(pts)])
    return p


def _cloth(p, o, color, mat=KNIT, fold=0.05, step=0.22, y=0.0):
    """Something on a washing line: an outline (hung from z = 0) with folds in it, both sides."""
    for flip in (0, 1):
        p.sheet(o, shade(color, 0.88) if flip else color, t=0, mat=mat)
        known = set(p.bm.verts) - set(p.last)
        xs, zs = [q[0] for q in o], [q[1] for q in o]
        for axis, lo, hi, st in ((0, min(xs), max(xs), step), (2, min(zs), max(zs), 0.5)):
            k = lo + st
            while k < hi - 0.03:
                vs = [v for v in p.bm.verts if v not in known]
                at, no = [0, 0, 0], [0, 0, 0]
                at[axis], no[axis] = k, 1
                bmesh.ops.bisect_plane(p.bm, geom=vs + list({e for v in vs for e in v.link_edges}) + list({f for v in vs for f in v.link_faces}), dist=1e-4, plane_co=at, plane_no=no)
                k += st
        p.last = [v for v in p.bm.verts if v not in known]
        for v in p.last:
            t = max(0.0, -v.co.z)
            v.co.y = y + fold * math.sin(v.co.x * 9.0 + 1.0) * min(1.0, 0.3 + t) + 0.02 * t * math.sin(v.co.z * 4)
        fs = list({f for v in p.last for f in v.link_faces})
        for f in fs:
            f.smooth = True
        if flip:
            bmesh.ops.reverse_faces(p.bm, faces=fs)
            for v in p.last:
                v.co.y += 0.006
    return p


def _pegs(p, xs):
    for x in xs:
        p.box(0.055, 0.10, 0.20, "#e0b878", mat=WOOD, bottom=True).move(x, 0.0, -0.10)
        borrow(p)
    return p


def wash_shirt():
    """A shirt for somebody with a square chest."""
    p = fresh(918)
    _cloth(p, [(-0.40, 0.0), (-0.16, 0.0), (0, -0.10), (0.16, 0.0), (0.40, 0.0), (0.86, -0.42), (0.66, -0.66), (0.46, -0.50), (0.46, -1.44), (-0.46, -1.44), (-0.46, -0.50), (-0.66, -0.66), (-0.86, -0.42)][::-1], "#efe0c0", DENIM)
    for i in range(4):
        p.sheet(circle(0.035, 7, 0, -0.32 - 0.28 * i), "#b5405a", t=0.012, mat=PLASTIC, bevel=0).move(0, -0.075, 0)
    p.sheet(rect(0.24, 0.24, 0.22, -0.62), "#7fa7c8", t=0.012, mat=TARTAN, bevel=0).move(0, -0.075, 0)
    return _pegs(p, (-0.34, 0.34))


def wash_sheet():
    p = fresh(919)
    _cloth(p, [(-1.0, 0), (-1.0, -1.62), (1.0, -1.62), (1.0, 0)], "#7f9ac8", DENIM, 0.07, 0.25)
    p.sheet(star(0.30, 0.14, 5, 0.42, -0.9), "#f0dfb8", t=0, mat=PAPER).move(0, -0.09, 0)
    p.stitch(star(0.25, 0.115, 5, 0.42, -0.9), -0.10, "#b5405a", 0.08, 0.05, 0.016)
    return _pegs(p, (-0.92, 0, 0.92))


def wash_socks():
    """Three socks. The fourth is a subject one does not raise in this house."""
    p = fresh(920)
    for i, c in enumerate(("#c8503a", "#3f8f8a", "#d9a548")):
        x = -0.62 + 0.62 * i
        o = smooth([(x - 0.13, 0), (x - 0.13, -0.66), (x - 0.30, -0.80), (x - 0.30, -0.98), (x + 0.05, -0.98), (x + 0.15, -0.76), (x + 0.13, 0)], 1)
        _cloth(p, o, c, KNIT, 0.03, 0.14)
        p.sheet(rect(0.27, 0.12, x, -0.13), CREAM, t=0.01, mat=KNIT, bevel=0).move(0, -0.045, 0)
    return _pegs(p, (-0.62, 0, 0.62))


def wash_tartan():
    p = fresh(921)
    _cloth(p, [(-0.62, 0), (-0.86, -1.5), (0.86, -1.5), (0.62, 0)], WHITE, TARTAN, 0.09, 0.18)
    p.sheet(rect(1.26, 0.13, 0, -0.12), "#2a2436", t=0.012, mat=DENIM, bevel=0).move(0, -0.075, 0)
    return _pegs(p, (-0.5, 0.5))


def capsule():
    """What rides in the pneumatic post: a brass bullet with felt rings and a letter behind its window. It flies towards the audience."""
    p = fresh(922)
    spun(p, [(0, -0.72), (0.12, -0.68, GOLD, TIN), (0.24, -0.54, GOLD, TIN), (0.27, -0.40, GOLD, TIN), (0.35, -0.38, "#b5405a", KNIT), (0.35, -0.24, "#b5405a", KNIT), (0.27, -0.22, GOLD2, TIN), (0.27, 0.24, "#f0d8a4", PLASTIC), (0.35, 0.26, "#b5405a", KNIT), (0.35, 0.40, "#b5405a", KNIT), (0.27, 0.42, GOLD, TIN), (0.24, 0.56, GOLD, TIN), (0, 0.62, GOLD, TIN)], 12, sharp=35)
    p.turn(90, "X")
    p.halo(0, 0, 0.75, "#ffc46b", -0.2, power=0.45, phase=0.137)
    return p


def banner_long():
    """The Office's colours, hung from their upper edge."""
    p = fresh(923)
    _cloth(p, [(-1.10, 0), (-1.10, -5.0), (0, -5.75), (1.10, -5.0), (1.10, 0)], "#34407e", DENIM, 0.07, 0.30)
    p.printed("banner_moon", 0, -2.72, 4.7, -0.14, 0, MIDN)
    for s in (-1, 1):
        p.sheet(rect(0.09, 4.9, s * 0.98, -4.95), GOLD, t=0, mat=KNIT).move(0, -0.11, 0)
    p.stick((-1.35, 0, 0.03), (1.35, 0, 0.03), 0.055, OAK3, 7, WOOD)
    for s in (-1, 1):
        p.ball(0.10, GOLD, 8, 6, TIN).move(s * 1.38, 0, 0.03)
        p.stick((s * 1.0, 0, 0.05), (0, 0.02, 0.62), 0.016, GOLD, 4, KNIT)
    p.ball(0.13, GOLD, 7, 5, KNIT).move(0, 0, -5.82)
    return p


def pennant():
    """A long flag with two tails, on its pole; the pole stands on the origin."""
    p = fresh(924)
    p.stick((0, 0, 0), (0, 0, 4.2), 0.06, OAK2, 7, WOOD, r2=0.045)
    p.ball(0.13, GOLD, 9, 6, TIN).move(0, 0, 4.26)
    n = 9
    for flip in (0, 1):
        before = p._begin()
        R = []
        for i in range(n + 1):
            t = i / n
            hh = 1.10 * (1 - 0.35 * t)
            R.append([p.bm.verts.new((0.06 + 3.1 * t, 0.16 * math.sin(t * 7.0) * t + 0.006 * flip, 3.45 + hh * (v - 0.5) - 0.12 * t)) for v in (0, 0.5, 1)])
        for i in range(n):
            for j in range(2):
                q = [R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]]
                if i == n - 1:                                                   # the notch between the tails
                    q = [R[i][j], R[i + 1][0], R[i][j + 1]] if j == 0 else [R[i][j], R[i + 1][2], R[i][j + 1]]
                f = p._face(q[::-1] if flip else q, ("#7a3560", "#d8a43c")[(i // 2) % 2] if j == 0 else ("#d8a43c", "#7a3560")[(i // 2) % 2], DENIM, [(v.co.x * 0.2, v.co.z * 0.2) for v in (q[::-1] if flip else q)])
                f.smooth = True
        p._end(before)
    return p


def gargoyle():
    """A bulldog clip with a bad conscience. Origin at its neck, where the wall holds it; it turns its head after people."""
    p = fresh(925)
    c = "#4a5070"
    for s in (-1, 1):                                                        # two jaws of a clip, open a hand wide
        m = p.mark()
        o = [(-0.62, 0), (0.62, 0), (0.50, 0.92), (-0.50, 0.92)]
        p.sheet(o, c, t=0.08, mat=TIN, bevel=0.03, back=True)
        for i in range(7):
            x = -0.51 + 0.17 * i
            p.sheet([(x - 0.07, 0.02), (x + 0.07, 0.02), (x, -0.13)][::-1], "#d9dde6", t=0.05, mat=TIN, bevel=0, back=True).move(0, 0.01, 0)
        p.group(m).turn(-90 - s * 17, "X").move(0, -0.95, 0.32 * s)
    p.stick((-0.60, -0.10, 0), (0.60, -0.10, 0), 0.17, "#363b58", 10, TIN)
    p.stick((0.60, -0.10, 0), (0.62, -0.10, 0), 0.17, "#363b58", 10, TIN)
    p.stick((-0.60, -0.10, 0), (-0.62, -0.10, 0), 0.17, "#363b58", 10, TIN)
    for s in (-1, 1):                                                         # ears of wire
        p.wire([(s * 0.12, -0.05, 0.12), (s * 0.16, 0.10, 0.62), (s * 0.42, 0.14, 0.66), (s * 0.46, 0.0, 0.12)], 0.035, "#c9ced8", TIN, k=5)
    p.eye(-0.24, 0.37, 0.19, -0.42, "#e0902a", n=16)
    p.eye(0.24, 0.37, 0.19, -0.42, "#e0902a", n=16)
    p.box(0.30, 0.55, 0.30, GOLD2, mat=PAPER, bottom=True).move(0, 0.16, -0.15)
    return p


def dlo_hand(long=True):
    """One hand of the great clock. The middle of the eye is the origin; it only shows itself on the dial, never in front of the pupil."""
    p = fresh(926 + long)
    a, b, w = (3.05, 4.75, 0.34) if long else (3.05, 4.10, 0.46)
    p.sheet([(-w / 2, a), (w / 2, a), (w * 0.36, b - 0.62), (w * 0.95, b - 0.62), (0, b), (-w * 0.95, b - 0.62), (-w * 0.36, b - 0.62)], "#232c62" if long else "#8d2c32", t=0.10, mat=PAPER, bevel=0.03)
    p.sheet(circle(0.24, 12, 0, a + 0.02), GOLD, t=0.08, mat=TIN, bevel=0.03).move(0, -0.08, 0)
    return p


def dlo_hand_long():
    return dlo_hand(True)


def dlo_hand_short():
    return dlo_hand(False)


def guest_a():
    """Three from the audience who cannot sit still. Origin at their feet."""
    p = fresh(936)
    return guest(p, 0, random.Random(5))


def guest_b():
    p = fresh(937)
    return guest(p, 1, random.Random(8))


def guest_c():
    p = fresh(938)
    return guest(p, 5, random.Random(4))


def searchlight():
    """A tin with a lamp in it, looking up at 38 degrees, and its beam. Origin at its foot."""
    p = fresh(928)
    p.tube(0.42, 0.24, IRON, 12, mat=TIN)
    for s in (-1, 1):
        p.sheet([(-0.10, 0), (0.10, 0), (0.07, 0.95), (-0.07, 0.95)], IRON, t=0.06, mat=TIN, bevel=0.01, back=True).turn(90, "Z").move(s * 0.55 + 0.03, 0, 0.2)
    m = p.mark()
    spun(p, [(0, -0.42), (0.36, -0.40, "#8f98ab", TIN), (0.46, -0.10, "#8f98ab", TIN), (0.46, 0.42, "#a9b2c4", TIN), (0.52, 0.44, GOLD, TIN), (0.52, 0.56, GOLD, TIN), (0.45, 0.56, GOLD, TIN), (0.42, 0.40, "#4a4a5a", TIN)], 16, sharp=35)
    p.sheet(circle(0.42, 16, 0, 0), "#fff2cc", t=0, mat=NEON).lay(0, 0, 0.42)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    # the beam: a ribbon that widens, always turned to whoever looks
    L, n = 46.0, 6
    ax = p.gm.loops.layers.float_vector["axis"]
    col = lin("#ffe2a0")
    rows = []
    for i in range(n + 1):
        t = i / n
        g = 0.42 + 3.4 * t
        k = 0.20 * (1 - t) ** 1.4
        o = Vector((0, 0, 0.5 + L * t))
        s = Vector((0, 0, 1)).cross(Vector((1, 0, 0))).normalized()
        rows.append(([p.gm.verts.new(o + s * g * q) for q in (-1, 0, 1)], g, k))
    for (a, ga, ka), (b, gb, kb) in zip(rows, rows[1:]):
        for j in (0, 1):
            f = p.gm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
            for l in f.loops:
                first = l.vert in a
                g, k = (ga, ka) if first else (gb, kb)
                e = (a if first else b).index(l.vert) - 1
                l[p.gcol] = (col[0] * k, col[1] * k, col[2] * k, 1.0)
                l[p.guv].uv = (g, e)
                l[p.gaux].uv = (0.137, 0.5)
                l[ax] = (0, 0, 1)
    p.group(m).turn(52, "X").move(0, 0, 0.98)
    return p


def beacon():
    """A red lamp that turns. It is dark until the Inspector comes. Origin at its foot."""
    p = fresh(929)
    spun(p, [(0.34, 0), (0.34, 0.10, IRON, TIN), (0.27, 0.16, IRON, TIN), (0.27, 0.22, IRON, TIN)], 14, sharp=30)
    for i in range(3):                                                        # a cage
        a = math.tau * i / 3 + 0.4
        p.wire([(math.cos(a) * 0.28, math.sin(a) * 0.28, 0.2), (math.cos(a) * 0.29, math.sin(a) * 0.29, 0.48), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.70), (0, 0, 0.72)], 0.016, IRON, TIN, k=4)
        borrow(p)
    spun(p, [(0.23, 0.20), (0.23, 0.46, "#ff2a1c", NEON), (0.17, 0.60, "#ff2a1c", NEON), (0, 0.66, "#ff4a34", NEON)], 14, sharp=50)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(0, 0.42, 1.5, "#ff2a1c", 0, power=0.9, phase=0.137)
    P = [Vector((0, -0.3 - 1.4 * i, 0.42)) for i in range(4)]                       # two arms of light that go round
    for s in (1, -1):
        p._glow([Vector((q.x, q.y * s, q.z)) for q in P], [Vector((0, -s, 0))] * 4, [v * 0.35 for v in lin("#ff3a24")], 0.55, False, 0.137, 4.2)
    return p


def plate():
    """STAMP HERE: a pad of paper in a frame, a lamp above it. Origin in the middle of its back."""
    p = fresh(930)
    w, h = 1.7, 1.25
    p.sheet(rrect(w, h, 0.05, 0, -h / 2, n=2), OAK2, t=0.12, mat=WOOD, bevel=0.03, back=False).move(0, -0.12, 0)
    for i in range(4):
        p.sheet(rect(w - 0.22, h - 0.22, 0.004 * i, -(h - 0.22) / 2 + 0.004 * i), shade("#f7f3ea", 0.86 + 0.045 * i), t=0.014, mat=PAPER, bevel=0).move(0, -0.134 - 0.014 * i, 0)
    p.printed("stamp_here", 0.012, 0.012, h - 0.26, -0.186, 0, "#f7f3ea", w=w - 0.26)
    for s in (-1, 1):
        for t in (-1, 1):
            p.bolt(s * (w / 2 - 0.055), t * (h / 2 - 0.055), 0.026, -0.12, GOLD)
            borrow(p)
    p.wire([(0, -0.04, h / 2), (0, -0.08, h / 2 + 0.24), (0, -0.36, h / 2 + 0.30), (0, -0.46, h / 2 + 0.20)], 0.022, GOLD, TIN, k=6)
    spun(p, [(0.05, 0.14), (0.09, 0.12, "#2f8c6a", TIN), (0.24, 0.0, "#2f8c6a", TIN), (0.225, 0.0, "#f3e6c8", TIN), (0.07, 0.10, "#f3e6c8", TIN)], 12, 0, -0.46, h / 2 + 0.05, sharp=40)
    pea(p, 0, -0.46, h / 2 + 0.08, 0.07, "#ffd58a", 4.5, 0.9, 9, 6)
    return p


def _office_door(s):
    """One leaf, 4 x 10.4, going along x from its hinge: s = 1 to the right, -1 to the left. A wall of drawers that are only painted on, almost."""
    p = fresh(932 + (s > 0))
    w, h, t = 4.0, 10.4, 0.28
    r = random.Random(12)
    c = "#2b3672"
    p.sheet(rect(w - 0.03, h - 0.04, w / 2, 0.02), c, t=t, mat=WOOD, bevel=0.04, back=True, turned=True).move(0, -t / 2, 0)
    f = -t / 2
    p.sheet(rect(w - 0.12, h - 0.16, w / 2, 0.08), GOLD2, t=0.04, mat=TIN, bevel=0.015, holes=[rect(w - 0.36, h - 0.40, w / 2, 0.20)]).move(0, f - 0.04, 0)
    cols, rows = 3, 6
    cw, rh = (w - 0.52) / cols, 1.18
    for i in range(cols):
        for j in range(rows):
            x, z = 0.26 + cw * (i + 0.5), 2.72 + rh * j
            col = shade(("#3a478c", "#34407e", "#414f98")[(i * 2 + j) % 3], r.uniform(0.94, 1.08))
            p.sheet(rrect(cw - 0.09, rh - 0.09, 0.05, x, z + 0.045, n=2), col, t=0.07, mat=WOOD, bevel=0.035).move(0, f - 0.07, 0)
            p.sheet(rrect(0.50, 0.24, 0.03, x, z + 0.62, n=2), "#f0dfb8", t=0.015, mat=PAPER, bevel=0).move(0, f - 0.085, 0)
            p.sheet(rect(0.30, 0.035, x, z + 0.72), "#8a7a6a", t=0, mat=PAPER).move(0, f - 0.09, 0)
            p.ball(0.075, GOLD, 8, 5, TIN).move(x, f - 0.13, z + 0.34)
            borrow(p)
    p.sheet(rrect(w - 0.62, 2.10, 0.06, w / 2, 0.42, n=2), GOLD2, t=0.05, mat=TIN, bevel=0.02).move(0, f - 0.05, 0)       # a kicking plate, kicked
    # half an eye of brass over both leaves: shut, together they are a post horn
    ring = (w - 0.10, 6.2)
    a0, a1 = 90, 270
    q = [(ring[0] + math.cos(math.radians(a)) * 1.06, f - 0.16, ring[1] + math.sin(math.radians(a)) * 1.06) for a in range(a0, a1 + 1, 15)]
    p.wire(q, 0.13, GOLD, TIN, k=8)
    if s > 0:
        p.wire([(ring[0], f - 0.16, ring[1] + 1.06), (ring[0] - 1.1, f - 0.16, ring[1] + 1.40), (ring[0] - 2.5, f - 0.16, ring[1] + 1.45)], 0.12, GOLD, TIN, k=8, r2=0.08)
        p.ball(0.20, GOLD, 9, 6, TIN).move(ring[0] - 2.5, f - 0.16, ring[1] + 1.45)
    else:
        m = p.mark()
        spun(p, [(0.12, 0), (0.18, 0.5, GOLD, TIN), (0.36, 1.1, GOLD, TIN), (0.72, 1.6, GOLD, TIN), (0.66, 1.58, GOLD2, TIN), (0, 1.0, "#3a2a18", TIN)], 14, sharp=40)
        p.group(m).turn(-104, "Y").size(1, 0.5, 1).move(ring[0] - 0.4, f - 0.22, ring[1] - 1.0)
    p.sheet(rrect(0.36, 1.10, 0.10, w - 0.42, 3.55, n=2), GOLD, t=0.06, mat=TIN, bevel=0.02).move(0, f - 0.10, 0)           # the handle
    p.wire([(w - 0.42 + math.cos(math.tau * i / 16) * 0.34, f - 0.24, 3.55 + math.sin(math.tau * i / 16) * 0.34) for i in range(16)], 0.055, GOLD, TIN, closed=True, k=6)
    p.ball(0.11, GOLD, 8, 6, TIN).move(w - 0.42, f - 0.22, 3.90)
    for z in (1.2, 5.2, 9.2):                                                # hinges
        p.stick((0.03, f - 0.02, z - 0.28), (0.03, f - 0.02, z + 0.28), 0.09, GOLD2, 8, TIN)
        p.sheet([(0, z - 0.16), (0.9, z - 0.05), (1.06, z), (0.9, z + 0.05), (0, z + 0.16)], GOLD2, t=0.04, mat=TIN, bevel=0.015).move(0, f - 0.09, 0)
    # inside it is velvet
    p.sheet(rect(w - 0.4, h - 0.5, 0, 0.25), "#5a1f3c", t=0, mat=KNIT).turn(180, "Z").move(w / 2, t / 2 + 0.012, 0)
    if s < 0:
        for bm in (p.bm, p.gm):
            for v in bm.verts:
                v.co.x = -v.co.x
        bmesh.ops.reverse_faces(p.bm, faces=list(p.bm.faces))
    return p


def dlo_door():
    return _office_door(1)


def dlo_door_r():
    return _office_door(-1)


def lantern():
    """Hangs in the porch, on a chain. Origin at the ceiling."""
    p = fresh(935)
    z = -3.1
    p.chain((0, 0, 0), (0, 0, z + 0.9), 0.07, GOLD2)
    spun(p, [(0.05, 0.95), (0.20, 0.90, GOLD, TIN), (0.62, 0.58, GOLD, TIN), (0.62, 0.50, GOLD, TIN)], 6, 0, 0, z, sharp=20)
    spun(p, [(0.56, 0.50), (0.42, -0.62, "#ffd58a", PULSE)], 6, 0, 0, z, sharp=20)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        f.smooth = False
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    for i in range(6):
        a = math.tau * i / 6
        p.stick((math.cos(a) * 0.57, math.sin(a) * 0.57, z + 0.52), (math.cos(a) * 0.43, math.sin(a) * 0.43, z - 0.64), 0.035, GOLD, 5, TIN)
    spun(p, [(0.46, -0.62), (0.46, -0.70, GOLD, TIN), (0.16, -0.86, GOLD, TIN), (0, -1.05, GOLD, TIN)], 6, 0, 0, z, sharp=20)
    p.halo(0, z, 1.7, "#ffb850", 0, power=0.7, phase=0.137)
    return p


# =================================================================================================================================
CHUNKS = [(name, thrifty(fn, lim), weight) for name, fn, weight, lim in (
    ("h41_hall", h41_hall, 1.0, 0.30), ("h41_party", h41_party, 1.0, 0.30), ("balcony", balcony, 1.0, 0.36), ("roof_floor", roof_floor, 1.0, 0.4), ("roof_walls", roof_walls, 1.0, 0.5),
    ("roof_things", roof_things, 1.0, 0.42), ("slide", slide, 1.0, 0.42), ("plaza_floor", plaza_floor, 0.9, 0.4), ("plaza_west", plaza_west, 0.9, 0.75), ("plaza_east", plaza_east, 0.9, 0.75),
    ("plaza_south", plaza_south, 0.9, 0.6), ("plaza_back", plaza_back, 0.7, 1.0), ("front_wall", front_wall, 1.0, 0.7), ("front_porch", front_porch, 1.0, 0.6), ("front_door", front_door, 1.0, 0.5), ("front_name", front_name, 0.9, 1.0),
    ("front_flap", front_flap, 0.8, 1.0), ("front_eye", front_eye, 0.9, 1.2), ("front_pipes", front_pipes, 0.5, 1.6), ("monument", monument, 1.0, 0.42), ("plaza_things", plaza_things, 1.0, 0.42))]

PROPS = [("door_41", door_41, 1.0), ("door_party", door_party, 1.0), ("door_balcony", door_balcony, 1.0), ("letter_flap", letter_flap, 1.0), ("piano_lid", piano_lid, 1.0),
         ("present", present, 1.2), ("present_lid", present_lid, 1.2), ("flame", flame, 0.6), ("flame_big", flame_big, 0.6), ("balloon_a", balloon_a, 1.0), ("balloon_b", balloon_b, 1.0),
         ("balloon_c", balloon_c, 1.0), ("record", record, 0.8), ("chandelier", chandelier, 0.9), ("lamp_fringe", lamp_fringe, 0.9), ("sign", sign, 1.6), ("sign_rope", sign_rope, 0.6),
         ("fan_blades", fan_blades, 0.8), ("bird", bird, 0.8), ("bird_wing", bird_wing, 0.8), ("wash_shirt", wash_shirt, 0.8), ("wash_sheet", wash_sheet, 0.8), ("wash_socks", wash_socks, 0.8),
         ("wash_tartan", wash_tartan, 0.8), ("capsule", capsule, 0.6), ("banner_long", banner_long, 0.9), ("pennant", pennant, 0.7), ("gargoyle", gargoyle, 0.9), ("dlo_hand_long", dlo_hand_long, 0.6),
         ("dlo_hand_short", dlo_hand_short, 0.6), ("searchlight", searchlight, 0.7), ("guest_a", guest_a, 0.8), ("guest_b", guest_b, 0.8), ("guest_c", guest_c, 0.8), ("beacon", beacon, 0.7), ("plate", plate, 1.0), ("dlo_door", dlo_door, 1.3), ("dlo_door_r", dlo_door_r, 1.3),
         ("lantern", lantern, 0.8)]


def _r(v):
    return [round(float(q), 3) for q in v]


# Where the game finds what it moves itself. at and yaw as in the plan; a piece built facing the audience has yaw 180
RIG = {"places": {
    "door_41": {"at": [-0.1, 64.4, UP], "yaw": -90}, "door_party": {"at": [-3.8, 72.24, B1], "yaw": 180},
    "door_balcony": [{"at": [-7.4, 88.47, B1], "yaw": 180, "opens": 171}, {"at": [-3.8, 88.47, B1], "yaw": 0, "opens": -171}],      # in front of the wall, so that they can swing back flat
    "letter_flap": {"at": [-17.90, 84.4, B1 + 2.6], "yaw": -90}, "piano_lid": {"at": [-10.7, 86.40, B1 + 1.19], "yaw": 180},
    "present": {"at": [-15.6, 80.0, B1 + 1.02], "yaw": -90}, "present_lid": {"at": [-15.6, 80.0, B1 + 1.02 + 0.88], "yaw": -90},
    "sign": {"at": [30.4, 91.7, B1 - 0.25], "yaw": 90, "falls": "towards its front; its back is the bridge, 0.25 behind the origin"},
    "sign_rope": {"from": _r(SIGN_ROPE[0]), "to": _r(SIGN_ROPE[1])},
    "plate": {"at": [20.4, 145.70, 4.0], "yaw": 180},
    "dlo_door": {"at": [11.0, 146.5, 1.6], "yaw": 180}, "dlo_door_r": {"at": [19.0, 146.5, 1.6], "yaw": 180}}}


def _on_line(k, t, drop=0.0):
    a, b, sag = WASH_LINES[k]
    q = along(a, b, sag, t)
    return _r((q.x, q.y, q.z - drop))


def _ambient():
    out = []
    add = lambda piece, at, yaw=180, how="still", **kw: out.append({"piece": piece, "at": _r(at), "yaw": yaw, "how": how, **kw})
    # --- No. 41
    add("lamp_fringe", (-2.5, 66.0, 12.38), 180, "swing", amount=2.4, period=4.4, shot="swing")
    add("chandelier", (TX, TY, 12.36), 200, "swing", amount=2.0, period=3.3, shot="swing")
    add("record", RECORD_AT, 180, "spin", axis="z", speed=0.55, shot="spin")
    for i, q in enumerate(CAKE_FLAMES):
        add("flame", q, 180, "flicker", amount=0.35, phase=i * 0.13, scale=1.0 if i < 6 else 1.25, shot="spark")
    for s in (-1, 1):
        add("flame", (-10.7 + s * 0.55, 86.16, B1 + 1.995), 180, "flicker", amount=0.35, phase=0.4 + 0.2 * s, shot="spark")
    for i, (d, sc) in enumerate(((-0.42, 1.25), (0.02, 1.75), (0.44, 1.35))):
        add("flame_big", (-18.42 - 0.07 * (i % 2), 78.6 + d, B1 + 0.14), -90 + 25 * i, "pump", axis="z", amount=0.06, period=0.34 + 0.09 * i, phase=0.3 * i, scale=sc)
    # balloons: at chairs, under the ceiling, one that watches you
    five = FIVE
    seat = lambda i, s: (TX - 3.52 + 0.88 * i, TY + s * 1.33, B1 + 3.45)
    for k, (piece, at, c, sc) in enumerate((("balloon_a", seat(0, -1), 0, 1.0), ("balloon_b", seat(3, 1), 1, 0.95), ("balloon_a", seat(2, -1), 2, 0.95), ("balloon_c", seat(8, 1), 3, 0.95), ("balloon_a", seat(6, 1), 4, 0.95),
                                            ("balloon_a", (-16.7, 74.4, 11.16), 1, 1.05), ("balloon_b", (-15.9, 75.0, 10.85), 0, 1.0), ("balloon_c", (-3.0, 86.4, 11.15), 4, 1.05), ("balloon_a", (-2.1, 85.7, 11.16), 2, 1.0),
                                            ("balloon_a", (-16.6, 86.5, 11.16), 3, 1.05), ("balloon_b", (-2.0, 79.3, 10.85), 1, 1.0), ("balloon_a", (-13.2, 73.6, 11.2), 4, 0.95),
                                            ("balloon_a", (-9.3, 95.2, B1 + 3.0), 1, 1.0), ("balloon_c", (-0.55, 88.75, B1 + 3.1), 0, 1.0))):
        add(piece, at, 180 + 37 * k % 90 - 45, "watch" if piece == "balloon_c" else "bob", tint=five[c], phase=k * 0.17, shot="pop", **({"limit": 170, "speed": 2.0} if piece == "balloon_c" else {"amount": 0.05, "period": 2.6 + 0.3 * (k % 4)}))
    # --- the roof
    add("fan_blades", (FAN[0] - 0.12, FAN[1], FAN[2]), 90, "spin", axis="y", speed=0.75, shot="spin")
    for i, (x, y, z, yaw) in enumerate(((48.75, 96.45, 9.82, 120), (50.6, 98.0, 9.82, 210), (46.0, 81.9, 16.90, 70), (42.2, 99.8, 7.42, 20), (46.6, 99.8, 7.42, -30), (30.2, 81.2, 7.42, 100), (51.25, 89.4, 19.2, 90))):
        add("bird", (x, y, z + 0.36), yaw, "bird", wing="bird_wing", scale=1.0, phase=i * 0.21, shy=6.5)
    for i, (piece, k, t) in enumerate((("wash_shirt", 0, 0.16), ("wash_sheet", 0, 0.36), ("wash_socks", 0, 0.57), ("wash_tartan", 0, 0.76), ("wash_shirt", 1, 0.30), ("wash_socks", 1, 0.62))):
        a, b, _ = WASH_LINES[k]
        add(piece, _on_line(k, t), 180 + math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), "sway", amount=6.0, period=2.4 + 0.3 * i, shot="swing", **({"tint": "#9fc4e8"} if i == 4 else {}))
    # --- the plaza
    for k in range(3):
        out.append({"piece": "capsule", "path": [_r(q) for q in _pipe(k)[1:]], "how": "ride", "speed": 9.0 + 1.2 * k, "count": 6, "upright": False, "phase": 0.31 * k})
    add("banner_long", (-2.46, 145.30, 16.7), 180, "sway", amount=2.2, period=4.2, shot="swing")
    add("banner_long", (31.14, 145.30, 16.7), 180, "sway", amount=2.2, period=4.5, scale=0.92, shot="swing")
    add("pennant", (CX - 23.7, 146.2, RIM + 2.7), 200, "turn", amount=9, period=5.0)
    add("pennant", (CX + 23.7, 146.2, RIM + 2.7), 165, "turn", amount=9, period=5.6)
    for i, x in enumerate((-8.3, 3.25, 26.75, 35.4)):
        add("gargoyle", (x, 145.05, 16.45), 180, "watch", limit=70, reach=60, speed=1.6, shot="ring")
    add("dlo_hand_long", (EYE_AT[0], 147.62, EYE_AT[1]), 180, "spin", axis="y", speed=0.016)
    add("dlo_hand_short", (EYE_AT[0], 147.74, EYE_AT[1]), 180, "spin", axis="y", speed=-0.005)
    for i, (piece, x, y, z, yaw) in enumerate(seats()):               # the audience: some bounce in their seats, some look about
        add(piece, (x, y, z), yaw, *(("bob",) if i % 3 else ("turn",)), phase=i * 0.29, period=(0.9 + 0.23 * (i % 5)) if i % 3 else 5.0 + 0.4 * i, amount=0.07 if i % 3 else 24, shot="swing",
            tint=("#ffffff", "#ffe2c4", "#d8ecff", "#ffd4d4")[i % 4], scale=(0.98, 1.08, 0.92)[i % 3])
    for i, (x, y, z, yaw) in enumerate(((-9.7, 141.0, 18.6, -78), (39.7, 141.0, 18.6, 78), (-9.7, 103.0, 20.2, -40), (39.7, 104.0, 20.2, 40))):
        add("searchlight", (x, y, z), yaw, "turn", amount=20, period=9.0 + 1.7 * i, shot="spark")
    for x, y, z in BEACONS:
        add("beacon", (x, y, z), 180, "spin", axis="z", speed=0.8, shot="spark")
    add("lantern", (CX, 143.3, 13.95), 180, "swing", amount=2.5, period=3.7, shot="swing")
    # --- what the game moves itself: doors, the present, the great sign. They stand here until it takes them over
    for name, q in RIG["places"].items():
        for one in (q if isinstance(q, list) else [q]):
            if "at" in one:
                add(name, one["at"], one["yaw"])
    return out


BEACONS = [(4.5, 140.9, 17.56), (25.5, 140.9, 17.56), (-8.72, 111.0, 5.48), (-8.72, 131.0, 5.48), (38.72, 116.0, 5.48), (38.72, 131.3, 5.48)]
AMBIENT = _ambient()

LIGHTS = [
    # the hall: one lamp that swings, a light on the sign, one where the stairs turn, one before the party's door
    lamp(-2.5, 66.0, 6.3, "#ffdcae", 190, 0.15), spot(-13.2, 66.4, 9.6, -16.0, 66.2, 6.2, "#ffe2b8", 230, 80), lamp(-13.4, 69.6, 8.8, "#ffcf9c", 150, 0.2), lamp(-2.8, 69.9, 10.6, "#ffd8ac", 170, 0.2),
    lamp(-8.0, 66.4, 9.4, "#ffd8ac", 220, 0.3),
    # the party: the chandelier, the hearth, the present in a light of its own, the view
    lamp(TX, TY, 10.35, "#ffdeb0", 560, 0.5), lamp(-14.6, 84.4, 10.4, "#ffc49c", 210, 0.3), lamp(-3.6, 75.9, 10.4, "#ffd6ac", 240, 0.3), lamp(-4.0, 84.6, 10.4, "#ffd6ac", 170, 0.3), lamp(-14.8, 75.0, 10.4, "#ffcfa4", 130, 0.3),
    lamp(-18.35, 78.6, B1 + 0.75, "#ff8034", 60, 0.2),
    spot(-17.2, 78.6, B1 + 0.9, -13.0, 78.4, B1, "#ff9448", 170, 120), spot(-12.6, 77.6, 12.1, -15.6, 80.0, B1 + 1.6, "#fff0d0", 640, 38), lamp(-18.3, 73.75, 8.0, "#ff9a7a", 30, 0.1), lamp(-18.3, 75.8, 10.2, "#7a7ae8", 16, 0.1),
    # the balcony and the roof
    spot(-5.6, 89.6, 12.6, -5.4, 90.6, B1, "#ffd09a", 260, 100), spot(-8.4, 90.2, 13.1, -9.4, 90.6, 9.0, "#ffd8a4", 230, 130), spot(-8.4, 93.2, 13.1, -9.4, 92.8, 9.0, "#ffd8a4", 230, 130), spot(-0.4, 95.0, 10.8, -3.6, 92.6, B1, "#ffd29a", 150, 100), lamp(38.5, 86.0, 7.9, "#ffc070", 60, 0.4), spot(36.6, 80.2, 10.9, 36.6, 80.6, B1, "#ffd29a", 240, 110),
    spot(36.0, 98.6, 11.6, 36.0, 98.4, B1, "#ffd89c", 330, 90), spot(36.0, 102.0, 12.0, 36.0, 106.0, 3.2, "#ffd89c", 380, 80), lamp(31.2, 91.7, 8.0, "#ffc070", 60, 0.3),
    # the plaza: gold in the porch, a pool of light on the stairs, the lamp somebody forgot behind the scenery
    lamp(15.0, 143.4, 9.9, "#ffc878", 420, 0.5), spot(15.0, 141.0, 13.4, 15.0, 136.0, 0.0, "#ffd49a", 700, 100), spot(41.6, 109.0, 11.7, 40.2, 109.6, 4.0, "#ffcf90", 1400, 140), spot(44.0, 128.0, 2.0, 40.0, 126.0, 9.0, "#8a7ae0", 900, 120)]
for _x in (5.6, 9.4, 20.6, 24.4):                                # from below, along the columns
    LIGHTS.append(spot(_x, 139.6, 1.9, _x, 143.4, 14.0, "#ffbc62", 420, 46))
for _x in (-5.4, 0.4, 29.0, 33.3):                               # and along the wings
    LIGHTS.append(spot(_x, 142.6, 0.5, _x, 146.0, 12.0, "#ffc070", 480, 52))
for _x in (2.0, 28.0):                                           # violet on the blue band behind the name
    LIGHTS.append(spot(_x, 141.6, 18.3, _x + (6 if _x < CX else -6), 147.0, 25.0, "#a45cff", 700, 90))
for _x, _y in ((10.5, 114.6), (19.5, 114.6), (10.5, 121.0), (19.5, 121.0)):      # the lamps on the monument's foot
    LIGHTS.append(lamp(_x, _y, 5.9, "#ffd08c", 330, 0.25))
for _y in (99.0, 108.0, 118.0, 128.0, 138.0):                    # the houses in the west turn their backs to the lamp of the night: footlights
    LIGHTS.append(spot(-5.8, _y, 0.4, -9.4, _y, 11.0, "#ffc888", 420, 80))
LIGHTS += [spot(CX - 9, 138.6, 18.4, CX - 1.5, 147.0, 34.0, "#ffdc9c", 1000, 50), spot(CX + 9, 138.6, 18.4, CX + 1.5, 147.0, 34.0, "#ffdc9c", 1000, 50)]     # the clock

ALARMS = []
for _x, _y, _z in BEACONS:                                      # red over everything, the middle most of all
    ALARMS.append(lamp(_x + (0.6 if _x < 0 else (-0.6 if _x > 30 else 0)), _y - (0.6 if _y > 140 else 0), _z + 0.9, "#ff2a1c", 1000, 0.3))
    ALARMS.append(spot(_x + (0.8 if _x < 0 else (-0.8 if _x > 30 else 0)), _y - (0.8 if _y > 140 else 0), _z + 1.2, CX + (_x - CX) * 0.25, 122 + (_y - 122) * 0.3, 0, "#ff2a1c", 4600, 95))
