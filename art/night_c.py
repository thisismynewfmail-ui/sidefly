"""Stage two, first half, all of it inside the Dead Letter Office.

The chute: you have been posted. Eighty metres of polished tin, and through the gaps one sees how the Office works.
The sorting hall: a cathedral of post. A machine that has forgotten what it is for, and does it beautifully.

Metres as in night_plan.py. Everything is built in many small pieces: the bake joins what a function yields.
"""
import numpy as np

from night import *
from market import ext, lathe, soft, worm, wrapped

use_prints("night_c")

TEAL, PETROL, MINT = "#2b868c", "#1a4754", "#86c8ba"          # machines
TILE, TILE2, JOINT = "#e8d8b8", "#dcc8a0", "#a58d68"          # card tiles on the walls
OAK, WALNUT, PINE = "#8a5738", "#55342e", "#bb8650"
PLUM, NAVY, MUST, CORAL, ROSE = "#5a2d52", "#222c54", "#d29a36", "#dc6350", "#e9a596"
VELVET, GOLD, WIRE = "#8c1c30", "#d8a83c", "#2a2233"
WARN = "#efb52c"
UPW = Vector((0, 0, 1))

F1 = plan.F1
CLOCK = (0.0, 41.35, 17.15)                                    # the axle of the big clock


# =================================================================================================================================
# Small tools. The whole place shares one map of light, so everything here is made to take few and large patches of it: what belongs
# together shares its corners, and what is thin borrows from its broadest side.
# =================================================================================================================================
class Round(Round):
    """Thin wires, rods and tubes take one narrow strip of light, along the side that looks at the big lamp (or where look says)."""
    THIN = 0.17

    def _thrift(self, k, look=None):
        vs = self.last
        n = len(vs) // k
        at = {v: i for i, v in enumerate(vs[:n * k])}
        lamp_ = Vector(look or (-0.5, -0.6, 0.62))
        fs = {f for v in vs for f in v.link_faces}
        sides = {}
        for f in fs:
            js = {at[v] % k for v in f.verts if v in at}
            if len(f.verts) == 4 and len(js) == 2:
                a, b = sorted(js)
                f.normal_update()
                sides.setdefault(b if (a, b) == (0, k - 1) and k > 2 else a, []).append(f)
        if not sides:
            return self
        best = max(sides, key=lambda j: sum(f.normal.dot(lamp_) for f in sides[j]))
        keep = set(sides[best])
        for f in fs:
            if f not in keep and f[self.edge] == 0:
                f[self.edge] = 1
        return self

    def wire(self, pts, r, color=STEEL, mat=TIN, closed=False, k=7, r2=None, look=None):
        super().wire(pts, r, color, mat, closed, k, r2)
        return self._thrift(k, look) if max(r, r2 or 0) <= self.THIN and mat not in OWN_LIGHT else self

    def tube(self, r, h, color=KRAFT, n=12, r2=None, mat=CARD, scale=1.0, lid=None, axis="Z", open_=False, smooth_uv=True):
        super().tube(r, h, color, n, r2, mat, scale, lid, axis, open_, smooth_uv)
        return self._thrift(n) if max(r, r2 or 0) <= self.THIN and (r2 is None or r2 > 1e-4) and mat not in OWN_LIGHT else self


def ribbon(p, A, B, color, mat=CARD, to=(0, 0, 1), scale=1.0, layers=0, smooth_=False, lit=True):
    """A strip between two lines of points, all in one piece. to: the way it looks, or a function of the middle of a stretch.
    layers: it is a cut edge of board with so many layers."""
    VA, VB = [p.bm.verts.new(q) for q in A], [p.bm.verts.new(q) for q in B]
    c = lin(color)
    run = p.rng.random()
    o = p.rng.random()
    h = max((Vector(B[0]) - Vector(A[0])).length, (Vector(B[-1]) - Vector(A[-1])).length, 1e-4)
    m = EDGE if layers else mat
    k = layers / h * FLUTES if layers else scale / METRES[mat]
    v = p.rng.randint(0, 5) * FLUTES if layers else o
    for i in range(len(A) - 1):
        l = ((Vector(A[i + 1]) - Vector(A[i])).length + (Vector(B[i + 1]) - Vector(B[i])).length) / 2
        q = (VA[i], VA[i + 1], VB[i + 1], VB[i])
        uv = ((run, v), (run + l * k, v), (run + l * k, v + h * k), (run, v + h * k))
        mid = (VA[i].co + VB[i + 1].co) / 2
        d = to(mid) if callable(to) else Vector(to)
        n = (VA[i + 1].co - VA[i].co).cross(VB[i].co - VA[i].co)
        if n.length < 1e-9:
            n = (VB[i + 1].co - VA[i + 1].co).cross(VA[i + 1].co - VA[i].co) * -1
        if n.dot(d) < 0:
            q, uv = q[::-1], uv[::-1]
        f = p.bm.faces.new(q)
        f.smooth = smooth_
        f[p.edge] = 0 if lit else 1
        for lo, t in zip(f.loops, uv):
            lo[p.col] = (c[0], c[1], c[2], m / 32.0)
            lo[p.uv].uv = t
        run += l * k
    p.last, p.glast = VA + VB, []
    return p


def quad(p, a, b, c, d, color, mat=CARD, to=None, scale=1.0, uv=None, edge=False, off=None, smooth_=False):
    """A face with these four corners. The material runs along a-b. to: roughly where its front looks."""
    q = [Vector(v) for v in (a, b, c, d)]
    n = (q[1] - q[0]).cross(q[3] - q[0])
    if n.length < 1e-9:
        n = (q[2] - q[1]).cross(q[3] - q[1])
    n.normalize()
    if uv is None:
        u = (q[1] - q[0]) if (q[1] - q[0]).length > 1e-6 else (q[2] - q[3])
        u = u.normalized()
        v = n.cross(u)
        k = scale / METRES.get(mat, 1.0)
        o = off or (p.rng.random(), p.rng.random())
        uv = [((r - q[0]).dot(u) * k + o[0], (r - q[0]).dot(v) * k + o[1]) for r in q]
    uv = list(uv)
    if to is not None and n.dot(Vector(to)) < 0:
        q.reverse()
        uv.reverse()
    keep, uvs = [], []
    for r, w in zip(q, uv):
        if not keep or (r - keep[-1]).length > 1e-6 and (r - keep[0]).length > 1e-6:
            keep.append(r)
            uvs.append(w)
    if len(keep) < 3:
        return None
    f = p.bm.faces.new([p.bm.verts.new(r) for r in keep])
    c = lin(color)
    f[p.edge] = 2 if mat in OWN_LIGHT else (1 if edge else 0)
    f.smooth = smooth_
    for l, w in zip(f.loops, uvs):
        l[p.col] = (c[0], c[1], c[2], mat / 32.0)
        l[p.uv].uv = w
    return f


def flute(p, a, b, c, d, layers=1, to=None, color=CORE, edge=False):
    """A cut edge of corrugated board; a-b runs along it, b-c across its layers."""
    l, h = (Vector(b) - Vector(a)).length, max((Vector(c) - Vector(b)).length, 1e-4)
    k = layers / h * FLUTES
    o, v = p.rng.random(), p.rng.randint(0, 5) * FLUTES
    return quad(p, a, b, c, d, color, EDGE, to, uv=((o, v), (o + l * k, v), (o + l * k, v + layers * FLUTES), (o, v + layers * FLUTES)), edge=edge)


SIDES = {"s": ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), "n": ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)), "e": ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
         "w": ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), "t": ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), "b": ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))}


def block(p, x0, x1, y0, y1, z0, z1, color, mat=CARD, show="nsewt", lit=None, top=None, side=None, scale=1.0, cut="", layers=1, small=0.34):
    """A box between six planes. Its corners are shared, so that narrow faces can borrow the light of their neighbours (lit: those that
    have light of their own). cut: the sides that show their flutes. front and back: color, the others: side, top."""
    X, Y, Z = (x0, x1), (y0, y1), (z0, z1)
    v = {}
    span = {"s": (x1 - x0, z1 - z0), "n": (x1 - x0, z1 - z0), "e": (y1 - y0, z1 - z0), "w": (y1 - y0, z1 - z0), "t": (x1 - x0, y1 - y0), "b": (x1 - x0, y1 - y0)}
    if lit is None:
        lit = [s for s in show if min(span[s]) >= small] or [max(show, key=lambda s: span[s][0] * span[s][1])]
    o = (p.rng.random(), p.rng.random())
    for s in show:
        vs = []
        for i, j, k in SIDES[s]:
            if (i, j, k) not in v:
                v[i, j, k] = p.bm.verts.new((X[i], Y[j], Z[k]))
            vs.append(v[i, j, k])
        f = p.bm.faces.new(vs)
        col = (top or shade(color, 1.10)) if s == "t" else ((side or shade(color, 0.94)) if s in "ew" else (shade(color, 0.72) if s == "b" else color))
        m = mat
        if s in cut:
            m, col = EDGE, CORE
        c = lin(col)
        f[p.edge] = 2 if m in OWN_LIGHT else (0 if s in lit else 1)
        w, h = span[s]
        k = scale / METRES.get(m, 1.0)
        if m == EDGE:
            q = layers / h * FLUTES
            r = p.rng.randint(0, 5) * FLUTES
            uv = ((o[0], r), (o[0] + w * q, r), (o[0] + w * q, r + layers * FLUTES), (o[0], r + layers * FLUTES))
        else:
            uv = ((o[0], o[1]), (o[0] + w * k, o[1]), (o[0] + w * k, o[1] + h * k), (o[0], o[1] + h * k))
        for l, t in zip(f.loops, uv):
            l[p.col] = (c[0], c[1], c[2], m / 32.0)
            l[p.uv].uv = t
    p.last, p.glast = list(v.values()), []
    return p


def bar(p, a, b, w, h, color, mat=WOOD, up=UPW, ends=False, cut=False, layers=1, scale=1.0):
    """A squared timber from a to b: w wide, h high. cut: its two broad sides show flutes."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s = d.cross(Vector(up))
    s = s.normalized() if s.length > 1e-5 else Vector((1, 0, 0))
    u = s.cross(d).normalized()
    R = [[p.bm.verts.new(q + s * i * w / 2 + u * j * h / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q in (a, b)]
    l = (b - a).length
    o = (p.rng.random(), p.rng.random())
    for n, (i, j, wide) in enumerate(((0, 1, w), (1, 2, h), (2, 3, w), (3, 0, h))):
        f = p.bm.faces.new((R[0][i], R[1][i], R[1][j], R[0][j]))
        f.normal_update()
        mid = (R[0][i].co + R[1][j].co) / 2
        if f.normal.dot(mid - (a + b) / 2) < 0:
            f.normal_flip()
        m = EDGE if cut and n in (1, 3) else mat
        c = lin(CORE if m == EDGE else shade(color, (0.8, 0.95, 1.1, 0.95)[n]))
        f[p.edge] = 0 if wide >= 0.40 or n == (1 if h > w else 0) else 1
        k = scale / METRES.get(m, 1.0)
        q = layers / wide * FLUTES
        for lo in f.loops:
            at = l if lo.vert in R[1] else 0.0
            ac = wide if lo.vert in (R[0][j], R[1][j]) else 0.0
            lo[p.col] = (c[0], c[1], c[2], m / 32.0)
            lo[p.uv].uv = (o[0] + at * q, ac / wide * layers * FLUTES) if m == EDGE else (o[0] + at * k, o[1] + ac * k)
    if ends:
        for r, n in ((R[0], -d), (R[1], d)):
            f = p.bm.faces.new(r)
            f.normal_update()
            if f.normal.dot(n) < 0:
                f.normal_flip()
            p._paint((f,), color, mat, edge=min(w, h) < 0.2)
    p.last, p.glast = R[0] + R[1], []
    return p


def stud(p, at, n, r=0.09, color=BRASS, k=6, h=None, mat=TIN):
    """The head of a bolt on any surface; n is the way it looks."""
    at, n = Vector(at), Vector(n).normalized()
    s = n.cross(UPW)
    s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
    u = s.cross(n)
    h = h or r * 0.6
    a0 = p.rng.random()
    A, B = ([p.bm.verts.new(at + n * z + (s * math.cos(a0 + math.tau * i / k) + u * math.sin(a0 + math.tau * i / k)) * q) for i in range(k)] for q, z in ((r, 0), (r * 0.72, h)))
    fs = [p.bm.faces.new((A[i], A[(i + 1) % k], B[(i + 1) % k], B[i])) for i in range(k)] + [p.bm.faces.new(B)]
    for i, f in enumerate(fs):
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - at) < 0:
            f.normal_flip()
        p._paint((f,), shade(color, 1.25) if i == k else color, mat, edge=i < k)
    return p


class Wall:
    """A wall one stands in front of. u runs along it as the world's own x or y, z up, d from its face into the room."""

    def __init__(s, axis, plane, out):
        s.axis, s.plane, s.out = axis, plane, out
        s.n = Vector((0, out, 0)) if axis == "x" else Vector((out, 0, 0))
        s.right = (-s.n).cross(UPW)                            # to the right for whoever looks at it
        s.r = s.right.x + s.right.y
        s.yaw = {(0, 1): 0, (1, 0): -90, (0, -1): 180, (-1, 0): 90}[(round(s.n.x), round(s.n.y))]

    def at(s, u, z, d=0.0):
        return Vector((u, s.plane + s.out * d, z)) if s.axis == "x" else Vector((s.plane + s.out * d, u, z))

    def put(s, p, u, z=0.0, d=0.0):
        """What was just built facing the audience goes up here."""
        return p.face(s.yaw, *s.at(u, z, d))

    def flat(s, p, u0, u1, z0, z1, color, mat=CARD, d=0.0, scale=1.0, off=None):
        a, b = (u0, u1) if s.r > 0 else (u1, u0)
        return quad(p, s.at(a, z0, d), s.at(b, z0, d), s.at(b, z1, d), s.at(a, z1, d), color, mat, s.n, scale, off=off)

    def box(s, p, u0, u1, z0, z1, d0, d1, color, mat=CARD, show="fudlr", **kw):
        """A box on the wall: f its front, u d l r its other sides."""
        q0, q1 = sorted((s.plane + s.out * d0, s.plane + s.out * d1))
        name = {"x": {"f": "s" if s.out < 0 else "n", "l": "w", "r": "e"}, "y": {"f": "w" if s.out < 0 else "e", "l": "s", "r": "n"}}[s.axis]
        sh = "".join({"u": "t", "d": "b"}.get(c) or name[c] for c in show)
        kw = {k: ("".join({"u": "t", "d": "b"}.get(c) or name[c] for c in v) if k in ("cut", "lit") and v else v) for k, v in kw.items()}
        if s.axis == "x":
            return block(p, u0, u1, q0, q1, z0, z1, color, mat, sh, **kw)
        col, side = color, kw.pop("side", None) or shade(color, 0.94)
        return block(p, q0, q1, u0, u1, z0, z1, side, mat, sh, side=col, **kw)

    def print(s, p, name, u, z, h, d=0.018, deg=0.0, w=None):
        r = Matrix.Rotation(math.radians(deg), 3, -s.n)
        return stick_print(p, name, s.at(u, z, d), r @ s.right, r @ UPW, h, w)


def stick_print(p, name, at, right, up, h, w=None):
    """A print anywhere: its middle, where its right and its upper edge point."""
    u0, v0, u1, v1, asp = kit.DECALS[name]
    w = w or h * asp
    at, r, u = Vector(at), Vector(right).normalized() * w / 2, Vector(up).normalized() * h / 2
    return quad(p, at - r - u, at + r - u, at + r + u, at - r + u, KRAFT, PRINT, uv=((u0, v0), (u1, v0), (u1, v1), (u0, v1)))


N, S, E, W = Wall("x", 42.0, -1), Wall("x", 0.0, 1), Wall("y", 23.0, -1), Wall("y", -23.0, 1)


def calm(p, phase=None):
    """The tubes just added never flicker."""
    ph = 0.137 if phase is None else phase
    for bm, aux, vs in ((p.bm, p.aux, p.last), (p.gm, p.gaux, p.glast)):
        for f in {f for v in vs for f in v.link_faces}:
            for l in f.loops:
                u = l[aux].uv
                l[aux].uv = (ph, u.y)
    return p


def calm_faces(p):
    """The same for a glowing face without a tube."""
    for f in p.bm.faces:
        if round(f.loops[0][p.col][3] * 32) == NEON:
            for l in f.loops:
                l[p.aux].uv = (0.137, 0.5)


def sunbeam(p, a, b, wide, color="#ffdca8", power=0.05, fade=0.25, n=5):
    """Light that hangs in the dust between two points: a broad soft ribbon and nothing else. It fades towards its lower end."""
    ax = p.gm.loops.layers.float_vector["axis"]
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    s = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    s = t.cross(s).normalized()
    c = lin(color)
    rows = []
    for i in range(n + 1):
        u = i / n
        k = power * min(1.0, u / 0.12) * (1 - u) ** 0.5 * (1 + fade * (1 - u)) if i else 0.0
        rows.append(([p.gm.verts.new(a.lerp(b, u) + s * wide * q) for q in (-1, 0, 1)], k, u))
    for (A, ka, ua), (B, kb, ub) in zip(rows, rows[1:]):
        for j in (0, 1):
            f = p.gm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
            for l in f.loops:
                first = l.vert in A
                k = ka if first else kb
                l[p.gcol] = (c[0] * k, c[1] * k, c[2] * k, 1.0)
                l[p.guv].uv = (wide, (A if first else B).index(l.vert) - 1)
                l[p.gaux].uv = (0.137, ua if first else ub)
                l[ax] = t
    return p


# =================================================================================================================================
# The chute
# =================================================================================================================================
class Way:
    """The curve one slides along (Catmull-Rom through the points of the plan, its ends doubled: the game rides the same one), and a calmer
    one for the tube round it, because the curve turns more sharply than any tube could. The floor of the tube carries the curve everywhere."""
    STEP = 0.1

    def __init__(w):
        P = [Vector(q) for q in plan.CHUTE]
        P = [P[0]] + P + [P[-1]]
        pts = []
        for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
            for k in range(200):
                t = k / 200
                pts.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        pts.append(P[-1])
        A = np.array([tuple(q) for q in pts])
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))])
        w.long = float(run[-1])
        S = np.arange(-9.0, w.long + 9.0, w.STEP)
        X = np.stack([np.interp(S, run, A[:, k]) for k in range(3)], 1)
        t0 = (A[4] - A[0]) / np.linalg.norm(A[4] - A[0])
        X[S < 0] = A[0] + t0 * S[S < 0][:, None]
        X[S > w.long] = A[-1] + np.array([0, 0.95, -0.31]) * (S[S > w.long] - w.long)[:, None]
        k = np.exp(-0.5 * (np.arange(-80, 81) * w.STEP / 2.0) ** 2)
        k /= k.sum()
        pad = lambda v: np.concatenate([np.full(80, v[0]), v, np.full(80, v[-1])])
        Y = np.stack([np.convolve(pad(X[:, i]), k, "valid") for i in range(2)], 1)
        Y[S > w.long - 3.4, 0] *= np.clip((w.long - 2.2 - S[S > w.long - 3.4]) / 1.2, 0, 1)     # straight through the middle of the wall
        H = np.gradient(Y, axis=0)
        H /= np.linalg.norm(H, axis=1)[:, None]
        yaw = np.unwrap(np.arctan2(H[:, 1], H[:, 0]))
        turn = np.convolve(pad(-np.gradient(yaw) / w.STEP), k, "valid")                          # to the right: positive
        bank = np.clip(turn * 95.0, -15, 15) * np.clip((S - 5) / 5, 0, 1) * np.clip((w.long - 6 - S) / 6, 0, 1)
        w.S, w.Y, w.H, w.bank = S, Y, H, np.radians(bank)
        R = np.stack([H[:, 1], -H[:, 0]], 1)
        Z = np.zeros(len(S))
        for i in range(len(S)):
            lo, hi = max(0, i - 40), min(len(S), i + 41)
            d = ((X[lo:hi, :2] - Y[i]) * H[i]).sum(1)
            j = lo + int(np.argmin(abs(d)))
            Z[i] = X[j, 2] + float(((X[j, :2] - Y[i]) * R[i]).sum()) * math.tan(w.bank[i])
        w.Z = np.convolve(pad(Z), k[60:101] / k[60:101].sum(), "same")[80:-80]

    def at(w, s, x=0.0, z=0.0):
        """A point in the tube: s metres along it, x to the right of its middle, z above its floor. Its slices stand upright."""
        f = (s - w.S[0]) / w.STEP
        i = min(max(int(f), 0), len(w.S) - 2)
        u = min(max(f - i, 0.0), 1.0)
        q = lambda a: a[i] * (1 - u) + a[i + 1] * u
        y, h, b = q(w.Y), q(w.H), float(q(w.bank))
        r = Vector((h[1], -h[0], 0)).normalized()
        c, k = math.cos(b), math.sin(b)
        return Vector((y[0], y[1], float(q(w.Z)))) + r * (x * c + z * k) + UPW * (z * c - x * k)

    def ahead(w, s):
        return (w.at(s + 0.3) - w.at(s - 0.3)).normalized()

    def right(w, s):
        a = w.ahead(s)
        return Vector((a.y, -a.x, 0)).normalized()


WAY = Way()
END = WAY.long - 3.05                                          # here it comes through the wall of the hall
VEL = 5.7                                                       # so far the velvet goes
PIPE = ((1.15, 0.0), (1.62, 0.10), (2.02, 0.42), (2.27, 0.95), (2.35, 1.6), (2.35, 2.25))
WALL = ((2.35, 2.25), (2.35, 3.2), (2.20, 3.95))
TOP = ((2.20, 3.95), (1.72, 4.62), (0.95, 5.05), (0.0, 5.20))
RIBS = [6.0 + 3.0 * i for i in range(25)]


def squeeze(s, z):
    """Towards the hall the roof comes down, to fit through the wall."""
    k = 1.0 - 0.375 * min(1.0, max(0.0, (s - WAY.long + 10.0) / 5.0))
    return z if z <= 2.25 else 2.25 + (z - 2.25) * k


def tp(s, x, z, out=0.0):
    """A point of the tube's skin, out metres further from its middle."""
    if out:
        d = Vector((x, (z - 2.3) * 0.9)).normalized() * out if z > 0.02 or abs(x) > 1.2 else Vector((0, -out))
        x, z = x + d.x, z + d.y
    return WAY.at(s, x, squeeze(s, z))


def skin(p, s0, s1, prof, side, color, mat=TIN, ds=0.75, inside=True, out=0.0, scale=1.0, soft_=True, tone=None):
    """A stretch of the tube's skin. prof: points (x, z) from its floor up; side 1 right, -1 left."""
    n = max(1, round((s1 - s0) / ds))
    c = lin(color)
    k = scale / METRES[mat]
    run = [0.0]
    for a, b in zip(prof, prof[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    S_ = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    V = [[p.bm.verts.new(tp(q, side * x, z, out)) for x, z in prof] for q in S_]
    o = p.rng.random()
    for i in range(n):
        mid = WAY.at((S_[i] + S_[i + 1]) / 2, 0, 2.3)
        for j in range(len(prof) - 1):
            f = p.bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            f.normal_update()
            if (f.normal.dot(mid - f.calc_center_median()) > 0) != inside:
                f.normal_flip()
            f.smooth = soft_
            f[p.edge] = 0
            at = {V[i][j]: (S_[i], j), V[i + 1][j]: (S_[i + 1], j), V[i + 1][j + 1]: (S_[i + 1], j + 1), V[i][j + 1]: (S_[i], j + 1)}
            cc = lin(shade(color, tone[j])) if tone else c
            for l in f.loops:
                a, b = at[l.vert]
                l[p.col] = (cc[0], cc[1], cc[2], mat / 32.0)
                l[p.uv].uv = (o + a * k, run[b] * k)
    p.last, p.glast = [v for q in V for v in q], []
    return p


def along(prof, v):
    """The point v metres up a profile."""
    for a, b in zip(prof, prof[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if v <= l:
            return a[0] + (b[0] - a[0]) * v / l, a[1] + (b[1] - a[1]) * v / l
        v -= l
    return prof[-1]


FULL = PIPE + WALL[1:] + TOP[1:]


def skin_print(p, name, s, v, h, side, d=0.05, w=None, nu=None, nv=4, prof=FULL):
    """A print on the inside of the tube: its middle s metres along, v metres up the skin. It reads the way one travels."""
    u0, v0, u1, v1, asp = kit.DECALS[name]
    w = w or h * asp
    nu = nu or max(4, round(w / 0.3))
    P = []
    for i in range(nu + 1):
        q = s + side * (-1) * (i / nu - 0.5) * w
        P.append([])
        for j in range(nv + 1):
            x, z = along(prof, v + (j / nv - 0.5) * h)
            P[-1].append(tp(q, side * x, z, -d))
    for i in range(nu):
        for j in range(nv):
            a, b, c_, e = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu, v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv
            quad(p, P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1], KRAFT, PRINT, uv=((a, c_), (b, c_), (b, e), (a, e)))
    return p


def cello(p, s0, s1, prof, side, name, both=True):
    """Cellophane between two ribs."""
    u0, v0, u1, v1, _ = kit.DECALS[name]
    long = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:]))
    flip = p.rng.random() < 0.5
    n = 2
    for i in range(n):
        run = 0.0
        for a, b in zip(prof, prof[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            sa, sb = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            ua, ub = (i / n, (i + 1) / n) if not flip else ((i + 1) / n, i / n)
            U = lambda t: u0 + (u1 - u0) * t
            T = lambda t: v0 + (v1 - v0) * t
            bulge = 0.06 if i == 0 else 0.0
            q = [tp(sa, side * a[0], a[1], 0.02), tp(sb, side * a[0], a[1], 0.02 + bulge), tp(sb, side * b[0], b[1], 0.02 + bulge), tp(sa, side * b[0], b[1], 0.02)]
            uv = ((U(ua), T(run / long)), (U(ub), T(run / long)), (U(ub), T((run + l) / long)), (U(ua), T((run + l) / long)))
            mid = WAY.at((sa + sb) / 2, 0, 2.3) - (q[0] + q[2]) / 2
            quad(p, *q, CREAM, PRINT, mid, uv=uv)
            if both:
                quad(p, *q, CREAM, PRINT, -mid, uv=uv)
            run += l
    return p


def rib(s, k, color, open_=(), low=False):
    """A slice of board round the tube, and the ring of neon on it."""
    p = Round(int(s * 10) + 3)
    t = 0.17
    half = list(WALL) + list(TOP[1:])
    arch_ = [(-x, z) for x, z in half] + [(x, z) for x, z in half[::-1][1:]]
    for sg in (-1, 1):
        q = s + sg * t
        ribbon(p, [tp(q, *a, -0.10) for a in arch_], [tp(q, *a, 0.34) for a in arch_], CORE, to=WAY.ahead(s) * sg, layers=1)
    mid = WAY.at(s, 0, 2.3)
    ribbon(p, [tp(s - t, *a, -0.10) for a in arch_], [tp(s + t, *a, -0.10) for a in arch_], color, CARD, lambda q: mid - q)
    ribbon(p, [tp(s - t, *a, 0.34) for a in arch_], [tp(s + t, *a, 0.34) for a in arch_], shade(color, 0.8), CARD, lambda q: q - mid)
    # below, the seam of the tin: a strap with rivets and a strip of light let into it
    for side in (-1, 1):
        skin(p, s - 0.20, s + 0.20, PIPE, side, STEEL, TIN, 0.4, out=-0.014)
        for i, (x, z) in enumerate(PIPE[1:]):
            for sg in (-1, 1):
                q = tp(s + sg * 0.14, side * x, z * 0.96 + 0.03, -0.016)
                if i % 2 == 0:
                    stud(p, q, WAY.at(s, 0, 2.0) - q, 0.035, BRASS, 5)
    c = lin(color)
    neon = (PINK, CYAN)[k % 2]
    full = [(-x, z) for x, z in PIPE[::-1]] + list(PIPE)
    ph = p.rng.random()
    cn = lin(neon)
    P = [tp(s, x, z, -0.03) for x, z in full]
    for a, b in zip(full, full[1:]):
        q = [tp(s - 0.055, *a, -0.026), tp(s - 0.055, *b, -0.026), tp(s + 0.055, *b, -0.026), tp(s + 0.055, *a, -0.026)]
        f = quad(p, *q, neon, NEON, WAY.at(s, 0, 2.3) - q[0])
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    tg = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
    p._glow([q + UPW * 0.02 for q in P], tg, [v * 0.45 for v in cn], 0.40, False, 0.137, 1.0)
    pts = [tp(s, x, z, -0.155) for x, z in arch_]
    pts = [tp(s, -2.35, 1.98, -0.10)] + pts + [tp(s, 2.35, 1.98, -0.10)]
    p.neon(pts, neon, r=0.058, glow=8, clips=False)
    calm(p)
    for i in (0, -1):
        d = (pts[1] - pts[0]).normalized() if i == 0 else (pts[-2] - pts[-1]).normalized()
        p.stick(pts[i] - d * 0.14, pts[i] + d * 0.12, 0.085, WIRE, 7, PLASTIC)
    for i in (2, 4, 6, 8):
        q = pts[i]
        e = WAY.at(s, 0, 2.3) - q
        p.stick(q - e.normalized() * 0.09, q + e.normalized() * 0.01, 0.075, STEEL, 6, TIN)
    return p


# what is between two ribs: left, right, roof. t tin, k board, c cellophane, - nothing (then there is something to see), h board with holes
BAYS_ = ("t c a", "c t t", "- p t", "- t c", "p c t", "t t a", "h c t", "t - p", "p - t", "t - t", "a t c", "c c t", "t p t", "t - a", "k - t", "c c t", "- k p", "t c t", "c t a", "t t t", "p t c", "k t t", "t t p", "t t t")
CEL = {"c": "cello_c", "p": "cello_p", "a": "cello_a"}


def chute_floor(p, s0, s1):
    """Paper with the border of an airmail letter: you are the letter. One piece, the stripes are only colours."""
    step = 0.31
    k0, k1 = math.floor(s0 / step), math.ceil(s1 / step)
    clip = lambda v: min(max(v, s0), s1)
    lean = ((-1.16, 0.0), (-1.10, 0.0), (-0.78, 0.17), (0.78, 0.17), (1.10, 0.0), (1.16, 0.0))
    V = [[p.bm.verts.new(tp(clip(k * step + e), x, 0)) for x, e in lean] for k in range(k0, k1 + 1)]
    paper, red, blue = (lin(q) for q in ("#e4d3ae", "#c4392f", "#2a5cc0"))
    for i, k in enumerate(range(k0, k1)):
        for j in range(5):
            q = (V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j])
            if len({tuple(round(x, 5) for x in v.co) for v in q}) < 4:
                q = tuple(v for n, v in enumerate(q) if all((v.co - w.co).length > 1e-4 for w in q[:n]))
                if len(q) < 3:
                    continue
            f = p.bm.faces.new(q)
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
            c = paper if j in (0, 2, 4) or k % 2 else (red if k % 4 == 0 else blue)
            f[p.edge] = 0
            for lo in f.loops:
                a = lo.vert.co
                lo[p.col] = (c[0], c[1], c[2], CARD / 32.0)
                lo[p.uv].uv = (V[i].index(lo.vert) * 0.05 if lo.vert in V[i] else V[i + 1].index(lo.vert) * 0.05, (k + (lo.vert in V[i + 1])) * step / 8)


def chevron(p, s, color, w=0.62, l=0.75, t=0.34, z=0.014):
    for sd in (-1, 1):
        quad(p, WAY.at(s + l, 0, z), WAY.at(s + l - t, 0, z), WAY.at(s - t, sd * w, z), WAY.at(s, sd * w, z), color, PAPER, UPW)


def big_arrow(p, s, v, side, l=2.0, h=0.62, color=CREAM):
    """Painted on the tin: this way, as if there were another."""
    out = arrow(l, h, 0, 0, 0.42, 0.46)
    n = 5
    prof = FULL
    pts = lambda u, w: tp(s + u, side * along(prof, v + w)[0], along(prof, v + w)[1], -0.055)
    hd = l * 0.42
    a = -l / 2
    b = l / 2 - hd
    k = h * 0.23
    mid = lambda u: WAY.at(s + u, 0, 2.3)
    for i in range(n):
        u0, u1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        q = [pts(u0, -k), pts(u1, -k), pts(u1, k), pts(u0, k)]
        quad(p, *q, color, PAPER, mid(u0) - q[0])
    for i in range(3):
        u0, u1 = b + hd * i / 3, b + hd * (i + 1) / 3
        w0, w1 = h / 2 * (1 - i / 3), h / 2 * (1 - (i + 1) / 3)
        q = [pts(u0, -w0), pts(u1, -w1), pts(u1, w1), pts(u0, w0)]
        quad(p, *q, color, PAPER, mid(u0) - q[0])


def chute_tube(first, last):
    """From rib to rib."""
    for i in range(first, last):
        s0, s1 = RIBS[i], RIBS[i + 1]
        what = BAYS_[i].split()
        p = Round(2000 + i)
        r = p.rng
        chute_floor(p, s0, s1)
        if i % 2 == 0:
            chevron(p, s0 + 1.0, TEAL)
            chevron(p, s0 + 1.55, shade(TEAL, 1.2))
        for side, w in ((-1, what[0]), (1, what[1])):
            tin = shade("#a9b6bb", r.uniform(0.94, 1.05))
            prof = PIPE if w != "-" else PIPE[:-1]
            skin(p, s0, s1, prof, side, tin, TIN, scale=0.8)
            skin(p, s0, s1, prof, side, "#5e7480", TIN, 1.5, inside=False, out=0.12)
            rim = [tp(s0 + (s1 - s0) * k / 4, side * prof[-1][0], prof[-1][1], 0.03) for k in range(5)]
            p.wire(rim, 0.075, BRASS, TIN, k=6, look=WAY.right(s0 + 1.5) * -side + UPW * 0.5)
            if w == "t":
                skin(p, s0, s1, WALL, side, shade(r.choice((TEAL, TEAL, PETROL)), r.uniform(0.95, 1.1)), CARD, 0.375, soft_=False)
                skin(p, s0, s1, WALL, side, PETROL, CARD, 1.5, inside=False, out=0.12, soft_=False)
            elif w in "kh":
                skin(p, s0, s1, WALL, side, KRAFT, CARD, 0.375, soft_=False)
                skin(p, s0, s1, WALL, side, KRAFT2, CARD, 1.5, inside=False, out=0.12, soft_=False)
                if w == "h":
                    portholes(p, s0, s1, side)
                else:
                    skin_print(p, "this_way_up", s0 + 1.5, 4.05, 1.2, side)
            elif w in CEL:
                cello(p, s0 + 0.15, s1 - 0.15, WALL, side, CEL[w])
        w = what[2]
        for side in (-1, 1):
            if w == "t":
                skin(p, s0, s1, TOP, side, shade(PETROL, 1.15), CARD, 1.5, soft_=False)
                skin(p, s0, s1, TOP, side, PETROL, CARD, 1.5, inside=False, out=0.12, soft_=False)
            elif w in CEL:
                cello(p, s0 + 0.15, s1 - 0.15, TOP, side, CEL[w])
        yield p
        yield rib(s0, i, (NAVY, TEAL, PLUM)[i % 3])


def portholes(p, s0, s1, side):
    """Round windows with somebody's evening behind them."""
    for k in (0.27, 0.73):
        s = s0 + (s1 - s0) * k
        c = tp(s, side * 2.35, 2.98, -0.02)
        n = (WAY.at(s, 0, 2.98) - c).normalized()
        u = UPW
        a = u.cross(n).normalized()
        q = [c + (a * math.cos(math.tau * i / 16) + u * math.sin(math.tau * i / 16)) * 0.50 for i in range(16)]
        f = p.bm.faces.new([p.bm.verts.new(v) for v in q])
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
        kk = p.rng.randint(0, 50)
        cc = lin(AMBER)
        f[p.edge] = 2
        for l in f.loops:
            d = l.vert.co - c
            l[p.col] = (cc[0], cc[1], cc[2], WINDOW / 32.0)
            l[p.uv].uv = (kk + 0.5 + d.dot(a) / 1.05, 0.5 + d.dot(u) / 1.05)
        p.wire([c + n * 0.03 + (a * math.cos(math.tau * i / 16) + u * math.sin(math.tau * i / 16)) * 0.54 for i in range(16)], 0.07, BRASS, TIN, closed=True, k=6)


def chute_words():
    """What the Office has to say to those who fall past."""
    p = Round(2100)
    skin_print(p, "no_returns", RIBS[0] + 1.5, 4.05, 0.80, -1)
    big_arrow(p, RIBS[1] + 1.5, 3.95, 1)
    skin_print(p, "do_not_bend", RIBS[3] + 1.5, 4.0, 0.95, 1)
    big_arrow(p, RIBS[5] + 1.5, 3.95, -1)
    skin_print(p, "posted", RIBS[5] + 1.5, 3.95, 0.66, 1, w=2.6)
    skin_print(p, "lean", RIBS[7] + 1.5, 4.0, 1.25, -1)
    big_arrow(p, RIBS[9] + 1.5, 3.95, -1)
    big_arrow(p, RIBS[10] + 1.5, 3.95, 1)
    skin_print(p, "do_not_bend", RIBS[12] + 1.5, 4.0, 0.95, -1)
    big_arrow(p, RIBS[13] + 1.5, 3.95, -1)
    big_arrow(p, RIBS[17] + 1.5, 3.95, -1)
    skin_print(p, "no_returns", RIBS[18] + 1.5, 4.05, 0.80, 1)
    big_arrow(p, RIBS[19] + 1.5, 3.95, -1)
    big_arrow(p, RIBS[19] + 1.5, 3.95, 1)
    skin_print(p, "rts", RIBS[20] + 1.5, 3.95, 0.9, 1)
    skin_print(p, "lean", RIBS[22] + 1.3, 3.75, 1.0, 1)
    yield p
    # letters that got stuck in the joints
    r = random.Random(12)
    for part in range(3):
        p = Round(2101 + part)
        for i in range(11):
            s = RIBS[(part * 11 + i) % 24] + r.uniform(-0.05, 0.25)
            side = r.choice((-1, 1))
            x, z = along(FULL, r.uniform(1.4, 3.3))
            at = tp(s + 0.28, side * x, z, -0.13)
            up = (WAY.at(s, 0, 2.3) - at).normalized()
            f = WAY.ahead(s)
            rt = f.cross(up).normalized()
            t = r.uniform(-0.6, 0.6)
            a = (f * math.cos(t) + rt * math.sin(t)).normalized()
            n = (up * 0.8 - f * 0.55).normalized()
            b = n.cross(a).normalized()
            a = b.cross(n).normalized()
            name = r.choice(("env_a", "env_b", "env_c", "env_d", "env_e"))
            w = r.uniform(0.62, 0.85)
            h = w / kit.DECALS[name][4]
            quad(p, at - a * w / 2 - b * h / 2, at + a * w / 2 - b * h / 2, at + a * w / 2 + b * h / 2, at - a * w / 2 + b * h / 2, CREAM, PAPER, n)
            quad(p, at - a * w / 2 - b * h / 2, at + a * w / 2 - b * h / 2, at + a * w / 2 + b * h / 2, at - a * w / 2 + b * h / 2, shade(CREAM, 0.8), PAPER, -n)
            stick_print(p, name, at + n * 0.012, a, b, h, w)
        yield p


# --- the first metres: velvet and gold -------------------------------------------------------------------------------------------------
def velvet():
    s0 = -2.7
    p = Round(2200)
    n = 11
    for i in range(n):                                          # a carpet with gold edges
        a, b = s0 + (VEL - s0) * i / n, s0 + (VEL - s0) * (i + 1) / n
        quad(p, tp(a, -1.75, 0.01), tp(a, 1.75, 0.01), tp(b, 1.75, 0.01), tp(b, -1.75, 0.01), VELVET, KNIT, UPW, off=(0.1, a / 6), scale=1.3)
        for sd in (-1, 1):
            quad(p, tp(a, sd * 1.75, 0.012), tp(a, sd * 2.0, 0.012), tp(b, sd * 2.0, 0.012), tp(b, sd * 1.75, 0.012), GOLD, KNIT, UPW, scale=1.3)
            quad(p, tp(a, sd * 2.0, 0.0), tp(a, sd * 2.45, 0.0), tp(b, sd * 2.45, 0.0), tp(b, sd * 2.0, 0.0), WALNUT, WOOD, UPW)
    a, b = 1.2, 2.55
    u0, v0, u1, v1, _ = kit.DECALS["mat"]
    quad(p, tp(a, -1.45, 0.05), tp(a, 1.45, 0.05), tp(b, 1.45, 0.05), tp(b, -1.45, 0.05), "#6d4a2c", CORK, UPW)
    quad(p, tp(a, -1.45, 0.065), tp(a, 1.45, 0.065), tp(b, 1.45, 0.065), tp(b, -1.45, 0.065), "#6d4a2c", PRINT, UPW, uv=((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    yield p
    for sd in (-1, 1):                                           # curtains
        p = Round(2202 + sd)
        k = 8
        n = round((VEL - s0) / 0.62) * k
        x = lambda i: 2.42 + 0.15 * math.sin(math.tau * i / k) + 0.04 * math.sin(math.tau * i / k * 2 + 1.0) + 0.03 * math.sin(i * 0.31)
        Z_ = (0.16, 1.4, 2.8, 4.25)
        V = [[p.bm.verts.new(tp(s0 + (VEL - s0) * i / n, sd * (x(i) + 0.03 * (j == 0) - 0.05 * (j == 3)), z)) for j, z in enumerate(Z_)] for i in range(n + 1)]
        c = lin(VELVET)
        for i in range(n):
            for j in range(3):
                f = p.bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
                f.normal_update()
                if f.normal.dot(WAY.at(s0 + (VEL - s0) * i / n, 0, 2) - f.calc_center_median()) < 0:
                    f.normal_flip()
                f.smooth = True
                for l in f.loops:
                    q = l.vert.co
                    l[p.col] = (c[0], c[1], c[2], DENIM / 32.0)
                    l[p.uv].uv = (i * 0.052 / 6 * 1.5 + (0.0 if l.vert in V[i] else 0.013), q.z / 6 * 1.5)
        for z0, z1, d, col, mat in ((0.0, 0.17, 0.10, WALNUT, WOOD), (4.15, 4.42, 0.14, GOLD, FOIL)):          # skirting and cornice
            m = 9
            for i in range(m):
                a, b = s0 + (VEL - s0) * i / m, s0 + (VEL - s0) * (i + 1) / m
                xx = sd * (2.36 - d)
                quad(p, tp(a, xx, z0), tp(b, xx, z0), tp(b, xx, z1), tp(a, xx, z1), col, mat, WAY.right(a) * -sd)
                quad(p, tp(a, xx, z1), tp(b, xx, z1), tp(b, sd * 2.5, z1), tp(a, sd * 2.5, z1), shade(col, 1.1), mat, UPW)
                quad(p, tp(a, xx, z0), tp(b, xx, z0), tp(b, sd * 2.5, z0), tp(a, sd * 2.5, z0), shade(col, 0.8), mat, -UPW)
        for i in range(32):                                     # a fringe under the cornice
            a = s0 + (VEL - s0) * (i + 0.5) / 32
            l = 0.24 + 0.06 * math.sin(i * 2.2)
            quad(p, tp(a - 0.09, sd * 2.21, 4.16 - l), tp(a + 0.09, sd * 2.21, 4.16 - l), tp(a + 0.11, sd * 2.21, 4.16), tp(a - 0.11, sd * 2.21, 4.16), GOLD, KNIT, WAY.right(a) * -sd, 1.5)
        yield p
        p = Round(2206 + sd)                                    # a picture of the founder
        s = 3.75
        c = tp(s, sd * 2.20, 2.72)
        n_ = WAY.right(s) * -sd
        a = UPW.cross(n_).normalized()
        pts = [c + a * math.cos(math.tau * i / 22) * 0.62 + UPW * math.sin(math.tau * i / 22) * 0.80 for i in range(22)]
        f = p.bm.faces.new([p.bm.verts.new(q) for q in pts])
        f.normal_update()
        if f.normal.dot(n_) < 0:
            f.normal_flip()
        p._paint((f,), NAVY, PAPER)
        p.wire([q + n_ * 0.03 for q in pts], 0.09, GOLD, TIN, closed=True, k=7)
        stick_print(p, "moon_face" if sd < 0 else "stamp_moon", c + n_ * 0.03, a, UPW, 0.92 if sd < 0 else 0.98)
        p.wire([c + UPW * 0.80 + n_ * 0.05, c + UPW * 1.40 + n_ * 0.02], 0.02, GOLD, TIN, k=4)
        yield p
    p = Round(2210)                                             # a quilted ceiling, like the lid of a jewel box
    nu, nv = 24, 12
    f_ = lambda j: ((-2.4 + 4.8 * j / nv), 4.42 + 0.62 * math.cos(math.pi / 2 * (2 * j / nv - 1)))
    V = []
    for i in range(nu + 1):
        q = s0 + (VEL - s0) * i / nu
        row = []
        for j in range(nv + 1):
            x, z = f_(j)
            seam = 0.16 * (1 - min(abs(math.sin(math.pi * (i + j) / 4)), abs(math.sin(math.pi * (i - j) / 4))))
            row.append(p.bm.verts.new(tp(q, x, z - 0.10 + seam)))
        V.append(row)
    c = lin(shade(VELVET, 1.05))
    for i in range(nu):
        for j in range(nv):
            f = p.bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
            f.normal_update()
            if f.normal.z > 0:
                f.normal_flip()
            f.smooth = True
            for l in f.loops:
                q = l.vert.co
                l[p.col] = (c[0], c[1], c[2], DENIM / 32.0)
                l[p.uv].uv = (q.x / 6 * 1.5, q.y / 6 * 1.5)
    for i in range(0, nu + 1, 2):
        for j in range(2 if (i // 2) % 2 else 0, nv + 1, 4):
            if 0 < j < nv:
                stud(p, V[i][j].co - UPW * 0.02, (0, 0, -1), 0.075, GOLD, 7, 0.05, TIN)
    yield p
    p = Round(2215)
    c = tp(1.7, 0, 3.95)
    p.wire([c + Vector((math.cos(math.tau * i / 14) * 0.52, math.sin(math.tau * i / 14) * 0.52, 0)) for i in range(14)], 0.04, GOLD, TIN, closed=True, k=6)
    p.stick(c + UPW * 0.95, c + UPW * 0.42, 0.03, GOLD, 6, TIN)
    p.ball(0.12, GOLD, 10, 6, TIN).move(c.x, c.y, c.z + 0.42)
    for i in range(6):
        a = math.tau * i / 6
        q = c + Vector((math.cos(a) * 0.52, math.sin(a) * 0.52, 0))
        if i % 2 == 0:
            p.wire([c + UPW * 0.42, q], 0.018, GOLD, TIN, k=4)
        p.tube(0.045, 0.16, CREAM, 7, mat=PAPER).move(q.x, q.y, q.z + 0.02)
        p.bulb(q.x, q.z + 0.25, 0.06, "#ffb95e", q.y, 5.5)
    yield p
    yield from front_door(s0)
    yield from gilded_arch()


def front_door(s):
    """What one came in by. It is shut."""
    p = Round(2220)
    h = WAY.ahead(s)
    yaw = math.degrees(math.atan2(-h.x, h.y))
    c = WAY.at(s)
    m = p.mark()
    for sd in (-1, 1):
        p.sheet(rect(2.38, 4.95, sd * 1.21, -0.2), "#6b3a30", t=0.12, mat=WOOD, bevel=0.04, turned=True)
        for z, hh in ((0.45, 1.25), (3.0, 1.25)):
            p.sheet(rect(1.55, hh, sd * 1.21, z), "#7d4638", t=0.08, mat=WOOD, bevel=0.05, turned=True).move(0, -0.08, 0)
        p.ball(0.11, GOLD, 10, 6, TIN).move(sd * 0.20, -0.14, 2.3)
        p.sheet(circle(0.40, 20, sd * 1.21, 3.62), GOLD, t=0.10, mat=TIN, holes=[circle(0.31, 16, sd * 1.21, 3.62)], bevel=0.03).move(0, -0.17, 0)
        p.sheet(circle(0.32, 16, sd * 1.21, 3.62), "#ff7fae", t=0, mat=WINDOW).move(0, -0.13, 0)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.uv].uv = (3.5 + sd + (l.vert.co.x - sd * 1.21) / 0.66, 0.5 + (l.vert.co.z - 3.62) / 0.66)
    p.sheet(rrect(1.0, 0.30, 0.05, 0, 1.95), GOLD, t=0.06, mat=TIN, holes=[rrect(0.78, 0.12, 0.03, 0, 2.04)], bevel=0.02).move(0, -0.12, 0)
    p.panel(0.8, 0.14, NEON, "#ffc777", 0, -0.07, 2.03)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(0, 2.1, 0.8, "#ffb860", -0.25, power=0.5, phase=0.137)
    p.sheet(rect(5.2, 0.5, 0, 4.7), GOLD, t=0.10, mat=FOIL, bevel=0.03).move(0, -0.10, 0)
    p.group(m).face(yaw, c.x, c.y, c.z)
    yield p


def gilded_arch():
    """From the square room into the round tube: a stage arch, and no stage."""
    p = Round(2230)
    s = VEL
    inner = [(-x, z) for x, z in FULL] + [(x, z) for x, z in FULL[::-1][1:]]
    n = len(inner)
    outer = []
    for x, z in inner:                                          # from the middle to the frame of the room
        d = Vector((x, z - 2.4))
        k = 9.0
        if abs(d.x) > 1e-6:
            k = min(k, 2.62 / abs(d.x))
        if abs(d.y) > 1e-6:
            k = min(k, (2.95 if d.y > 0 else 2.55) / abs(d.y))
        outer.append((d.x * k, 2.4 + d.y * k))
    A = [tp(s, x, z) for x, z in inner]
    B = [tp(s, x, z) for x, z in outer]
    A2 = [tp(s + 0.32, x, z) for x, z in inner]
    back = -WAY.ahead(s)
    for i in range(n - 1):
        quad(p, A[i], A[i + 1], B[i + 1], B[i], "#b8862e", FOIL, back, 0.6)
        quad(p, A[i], A[i + 1], A2[i + 1], A2[i], GOLD, FOIL, WAY.at(s, 0, 2.3) - A[i], 0.6)
    p.wire([q + back * 0.04 for q in A], 0.085, GOLD, TIN, k=7)
    for i in range(1, n - 1):
        for t in (0.0, 0.5):
            q = A[i].lerp(A[i + 1], t) if i + 1 < n else A[i]
            x, z = inner[i]
            if z > 0.8:
                o = q.lerp(B[i].lerp(B[min(i + 1, n - 1)], t), 0.0) + (q - WAY.at(s, 0, 2.3)).normalized() * 0.20
                p.bulb(0, 0, 0.055, AMBER, 0, 4.5)
                for f in {f for v in p.last for f in v.link_faces}:
                    for l in f.loops:
                        l[p.aux].uv = (2.0 + ((i * 2 + (t > 0)) % 4) / 4.0, 0.5)
                for v in {v for v in p.glast}:
                    for f in v.link_faces:
                        for l in f.loops:
                            l[p.gaux].uv = (2.0 + ((i * 2 + (t > 0)) % 4) / 4.0, HALO)
                p.move(*(o + back * 0.10))
    # the board over it, a little askew
    h = WAY.ahead(s)
    yaw = math.degrees(math.atan2(h.x, -h.y))
    m = p.mark()
    p.sheet(rect(2.35, 0.98, 0, -0.49), OAK, t=0.08, mat=WOOD, bevel=0.03)
    p.printed("mind_drop", 0, 0, 0.90, -0.02, 0, BUFF_)
    p.group(m).turn(-3, "Y")
    c = tp(s, 0.05, 4.30) + back * 0.20
    p.face(yaw, c.x, c.y, c.z)
    for x in (-0.95, 0.95):
        a = tp(s, x, 5.0) + back * 0.16
        p.stick(a, a - UPW * 0.30, 0.02, GOLD, 5, TIN)
    # fringe where the carpet stops
    for i in range(16):
        x = -1.9 + 3.8 * (i + 0.5) / 16
        quad(p, tp(s, x - 0.10, 0.015), tp(s, x + 0.10, 0.015), tp(s + 0.28 + 0.06 * (i % 2), x + 0.05, 0.02), tp(s + 0.28 + 0.06 * (i % 2), x - 0.05, 0.02), GOLD, KNIT, UPW, 1.5)
    # the first of the tube, up to its first rib
    chute_floor(p, s, RIBS[0])
    for side in (-1, 1):
        skin(p, s, RIBS[0], PIPE, side, STEEL, TIN)
        skin(p, s, RIBS[0], WALL, side, PETROL, CARD, soft_=False)
        skin(p, s, RIBS[0], TOP, side, PETROL, CARD, soft_=False)
    yield p


BUFF_ = "#efe0bd"


# =================================================================================================================================
# What one sees through the gaps: the yard of the Office
# =================================================================================================================================
YARD = (-30.0, 18.0, -56.0, -1.0, -3.0, 36.0)                  # x0 x1 y0 y1, floor and top. It is open to the sky


def yard_window(p, W_, u, z, w, h, d, glow, frame):
    """A lit window and its frame, for somebody who falls past."""
    W_.flat(p, u - w / 2 - 0.22, u + w / 2 + 0.22, z - 0.22, z + h + 0.22, frame, PAPER, d + 0.03)
    k = p.rng.randint(0, 60)
    a, b = (u - w / 2, u + w / 2) if W_.r > 0 else (u + w / 2, u - w / 2)
    quad(p, W_.at(a, z, d + 0.06), W_.at(b, z, d + 0.06), W_.at(b, z + h, d + 0.06), W_.at(a, z + h, d + 0.06), glow, WINDOW, W_.n, uv=((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
    W_.box(p, u - w / 2 - 0.4, u + w / 2 + 0.4, z - 0.42, z - 0.22, d, d + 0.45, shade(frame, 0.9), PAPER, "fulrd", lit="f")


def yard():
    x0, x1, y0, y1, z0, z1 = YARD
    r = random.Random(77)
    glows = (AMBER, "#ffb866", "#ff9a5a", "#8fe0f0", AMBER, "#ffd37a")
    walls_ = (Wall("y", x0, 1), y0, y1, 31), (Wall("x", y0, 1), x0, x1, 32), (Wall("y", x1, -1), y0, y1, 33)
    storey = (z1 - z0) / 6
    for W_, a, b, sd in walls_:
        for j in range(6):
            p = Round(sd * 100 + j)
            zz = z0 + storey * j
            tone = ((TEAL, NAVY, "#3f6f86", PLUM, PETROL, "#4a4a86"), (NAVY, PLUM, TEAL, "#7a4a5e", NAVY, PETROL), ("#7a4a5e", TEAL, NAVY, PETROL, PLUM, "#3f6f86"))[sd - 31][j]
            n = round((b - a) / 8)
            w = (b - a) / n
            for i in range(n):
                W_.flat(p, a + w * i + 0.03, a + w * (i + 1) - 0.03, zz, zz + storey, shade(tone, r.uniform(0.85, 1.12)), CARD, 0, 0.6)
            kind = r.choice(("windows", "windows", "windows", "pipes", "wide"))
            if kind == "windows":
                m = round((b - a) / 4.4)
                for i in range(m):
                    if r.random() < 0.88:
                        yard_window(p, W_, a + (b - a) * (i + 0.5) / m, zz + 1.6, 2.2, 3.0, 0, r.choice(glows), r.choice((CREAM, "#c79a5e", CREAM)))
            elif kind == "wide":
                m = round((b - a) / 9)
                for i in range(m):
                    for k in range(3):
                        yard_window(p, W_, a + (b - a) * (i + 0.5) / m + (k - 1) * 2.35, zz + 1.7, 2.0, 2.6, 0, glows[(i + j) % 6], CREAM)
            else:
                for k, (h, rr, c) in enumerate(((1.1, 0.42, "#b4683a"), (2.2, 0.30, TEAL), (3.1, 0.55, "#8b98a0"), (4.4, 0.25, MUST))):
                    A, B = W_.at(a, zz + h, 0.7), W_.at(b, zz + h, 0.7)
                    p.wire([A, B], rr, c, PLASTIC, k=8)
                    for i in range(1, round((b - a) / 7)):
                        q = A.lerp(B, i * 7 / (b - a))
                        d_ = (B - A).normalized()
                        p.stick(q - d_ * 0.2, q + d_ * 0.2, rr * 1.25, shade(c, 0.6), 8, TIN)
            m = round((b - a) / 9)
            for i in range(m):
                u0, u1 = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
                W_.box(p, u0 + 0.03, u1 - 0.03, zz + storey - 0.95, zz + storey - 0.05, 0, 0.9, KRAFT, CARD, "fudlr", cut="flr", layers=1)
            if j in (1, 3, 4):
                A, B = W_.at(a + 2, zz + storey - 1.15, 0.6), W_.at(b - 2, zz + storey - 1.15, 0.6)
                p.neon([A, B], (PINK, CYAN, AMBER)[(j + sd) % 3], r=0.09, glow=9, clips=False)
            yield p
    # the outside of the hall: its windows, and the end of the chute
    N_ = Wall("x", y1, -1)
    p = Round(3700)
    holes = [[(u - 1.7, 8.6), (u + 1.7, 8.6)] + arc(1.7, 0, 180, 10, u, 12.9) for u in (-19.7, -13.3, -6.9, 6.9, 13.3, 19.7)]
    out = [(-30, z0), (-2.75, z0), (-2.75, 7.6), (2.75, 7.6), (2.75, z0), (24, z0), (24, 16)] + [(23 - 46 * i / 12, vault(23 - 46 * i / 12) + 0.6) for i in range(13)] + [(-30, 16)]
    p.sheet(out, "#6a4a5a", t=0, mat=CARD, holes=holes, scale=0.6).move(0, y1, 0)
    for h in holes:
        m = p.mark()
        p.sheet(offset(h, 0.35), CREAM, t=0.2, mat=PAPER, holes=[h], bevel=0.05).move(0, y1 - 0.2, 0)
        p.group(m)
    for i in range(6):
        N_.box(p, -30 + 9 * i, -21.05 + 9 * i, 15.4, 16.2, 0, 0.8, KRAFT, CARD, "fudlr", cut="f")
        if i != 3:
            N_.box(p, -30 + 9 * i, -21.05 + 9 * i, 6.2, 7.0, 0, 0.8, KRAFT, CARD, "fudlr", cut="f")
    yield p
    # its roof from above, and the ground far below
    p = Round(3701)
    for i in range(8):
        for j, (ya, yb) in enumerate(BAY):
            if (i, j) not in OPEN:
                a, b = FACET[i], FACET[i + 1]
                quad(p, (a, ya, vault(a) + 0.6), (b, ya, vault(b) + 0.6), (b, yb, vault(b) + 0.6), (a, yb, vault(a) + 0.6), shade("#3a4a5e", r.uniform(0.85, 1.1)), CARD, UPW, 0.6)
    for i in range(6):
        for j in range(6):
            a, b, c, d = x0 + 8 * i, x0 + 8 * (i + 1), y0 + 55 / 6 * j, y0 + 55 / 6 * (j + 1)
            quad(p, (a, c, z0), (b, c, z0), (b, d, z0), (a, d, z0), shade("#4a4668", r.uniform(0.85, 1.1)), CARD, UPW, 0.6)
    block(p, -29.6, 17.6, -23.4, -20.6, z0, z0 + 1.3, TEAL, TIN, "nst", top="#3b3346")
    for i in range(16):
        block(p, -29.6 + 2.95 * i, -27.0 + 2.95 * i, -23.5, -23.38, z0 + 1.2, z0 + 1.4, WARN if i % 2 else WIRE, PAPER, "nst")
    yield p
    # other chutes, busier than ours
    for k, pts in enumerate(GUTTERS):
        yield gutter(pts, 3710 + k)
    # legs for our own
    p = Round(3720)
    for i in range(1, 24, 3):
        for sd in (-1, 1):
            a = tp(RIBS[i], sd * 2.35, 1.2, 0.3)
            o = a - WAY.at(RIBS[i])
            b = Vector((a.x + o.x * 0.35, a.y + o.y * 0.35, z0))
            bar(p, a, b, 0.42, 0.18, "#b98350", WOOD, WAY.ahead(RIBS[i]))
        a, b = tp(RIBS[i], -2.35, 1.2, 0.3), tp(RIBS[i], 2.35, 1.2, 0.3)
        bar(p, a + Vector((0, 0, -1.6)), b + Vector((0, 0, -1.6)), 0.34, 0.14, "#a5713f", WOOD, WAY.ahead(RIBS[i]))
    yield p


GUTTERS = (
    [(17.6, -3.6, 19.5), (6, -3.6, 17.2), (-8, -3.6, 14.8), (-29.6, -3.6, 11.2)],
    [(-29.6, -36, 27.5), (-19, -30, 23.0), (-14.6, -22, 19.6), (-14.4, -12, 16.6), (-19, -5.2, 14.4), (-29.6, -5.0, 11.6)],
    [(17.6, -46, 27.0), (9, -44, 23.6), (0, -45, 20.6), (-8, -40, 17.4), (-12, -31, 14.2), (-22, -24, 10.6), (-29.6, -22, 8.0)],
)


def flowing(pts, n=7):
    """The same curve through any points."""
    P = [Vector(q) for q in pts]
    P = [P[0]] + P + [P[-1]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def gutter(pts, seed):
    """Half a pipe of tin on brackets."""
    p = Round(seed)
    P = flowing(pts)
    A = [math.pi * (1.0 + i / 6) for i in range(7)]
    rows = []
    for i, q in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        rt = Vector((d.y, -d.x, 0)).normalized()
        rows.append([q + rt * math.cos(a) * 0.75 + UPW * (math.sin(a) * 0.62 + 0.55) for a in A])
    for R0, R1, q in zip(rows, rows[1:], P):
        for j in range(6):
            quad(p, R0[j], R1[j], R1[j + 1], R0[j + 1], "#9fb0b8", TIN, q + UPW * 1.2 - R0[j], smooth_=True)
            quad(p, R0[j], R1[j], R1[j + 1], R0[j + 1], "#5e7480", TIN, R0[j] - q - UPW * 1.2, smooth_=True)
    for e in (0, 6):
        p.wire([R[e] for R in rows], 0.07, BRASS, TIN, k=5)
    return p


# --- three shoe boxes ---------------------------------------------------------------------------------------------------------------------
def aside(p, m, s, side, d=0.15, z=0.0):
    """Everything since m stands beside the tube, its front towards those who slide past."""
    o = WAY.at(s, 0, 0) + WAY.right(s) * side * (2.45 + d)
    f = WAY.right(s) * -side
    p.group(m)
    return p.face(math.degrees(math.atan2(-f.x, f.y)), o.x, o.y, WAY.at(s).z + z)


def beside(s, side, x, d, z):
    """The same for a single point: x to the right for whoever looks at it, d away from the tube."""
    rt = WAY.ahead(s)
    rt = Vector((rt.x, rt.y, 0)).normalized() * (-side)
    o = WAY.at(s, 0, 0) + WAY.right(s) * side * (2.45 + d) + rt * x
    return [round(o.x, 3), round(o.y, 3), round(o.z + z, 3)], round(math.degrees(math.atan2(WAY.right(s).x * side, -WAY.right(s).y * side)), 1)


def shoe_box(p, w, h, d, paper, paper2, floor_):
    """An open box, its cut edge towards us, papered inside."""
    n = 9
    for i in range(n):                                          # striped wallpaper
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        quad(p, (a, d, 0), (b, d, 0), (b, d, h), (a, d, h), paper if i % 2 else paper2, PAPER, (0, -1, 0))
    for sx in (-1, 1):
        quad(p, (sx * w / 2, 0, 0), (sx * w / 2, d, 0), (sx * w / 2, d, h), (sx * w / 2, 0, h), shade(paper2, 0.85), PAPER, (-sx, 0, 0))
        a, b = sorted((sx * w / 2, sx * (w / 2 + 0.26)))
        flute(p, (a, -0.01, -0.26), (a, -0.01, h + 0.26), (b, -0.01, h + 0.26), (b, -0.01, -0.26), 1, (0, -1, 0))
        quad(p, (sx * (w / 2 + 0.26), 0, -0.26), (sx * (w / 2 + 0.26), d, -0.26), (sx * (w / 2 + 0.26), d, h + 0.26), (sx * (w / 2 + 0.26), 0, h + 0.26), KRAFT, CARD, (sx, 0, 0))
    quad(p, (-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, d, 0), (-w / 2, d, 0), floor_, WOOD, UPW)
    quad(p, (-w / 2, 0, h), (w / 2, 0, h), (w / 2, d, h), (-w / 2, d, h), shade(CREAM, 0.8), PAPER, (0, 0, -1))
    for z0, z1, to in ((-0.26, 0.0, -1), (h, h + 0.26, 1)):
        flute(p, (-w / 2, -0.01, z0), (w / 2, -0.01, z0), (w / 2, -0.01, z1), (-w / 2, -0.01, z1), 1, (0, -1, 0))
        z = z0 if to < 0 else z1
        quad(p, (-w / 2 - 0.26, 0, z), (w / 2 + 0.26, 0, z), (w / 2 + 0.26, d, z), (-w / 2 - 0.26, d, z), KRAFT, CARD, (0, 0, to))
    quad(p, (w / 2 + 0.26, d + 0.02, -0.26), (-w / 2 - 0.26, d + 0.02, -0.26), (-w / 2 - 0.26, d + 0.02, h + 0.26), (w / 2 + 0.26, d + 0.02, h + 0.26), KRAFT, CARD, (0, 1, 0))
    return p


READ = (15.0, -1, 1.55)                                         # where it is: metres along the chute, side, height of its floor
WHEEL = (31.4, 1, 3.4)
HATCH = (55.5, -1, 1.7)


def reading_room():
    """PLEASE DO NOT READ THE LETTERS, says the sign. He has got to page two."""
    p = Round(3800)
    m = p.mark()
    shoe_box(p, 6.4, 3.7, 3.0, "#8f5a2c", "#a86f34", "#7a4a30")
    p.sheet(rect(3.5, 1.72, 0.55, 1.78), OAK, t=0.08, mat=WOOD, bevel=0.03).move(0, 2.90, 0)
    p.printed("no_read", 0.55, 2.64, 1.58, 2.875, 0)
    # an armchair with somebody in it
    p.box(1.5, 1.2, 0.55, "#3f7a5a", KNIT).move(-1.25, 1.75, 0.10)
    p.box(1.5, 0.30, 1.25, "#3f7a5a", KNIT).move(-1.25, 2.35, 0.45)
    for sx in (-1, 1):
        p.box(0.30, 1.25, 0.98, shade("#3f7a5a", 1.1), KNIT).move(-1.25 + sx * 0.75, 1.72, 0.10)
    lathe(p, [(0.30, 0.0, "#c9ced6", TIN), (0.34, 0.05, "#c9ced6", TIN), (0.34, 0.80, "#c9ced6", TIN), (0.36, 0.84, BRASS, TIN), (0.30, 0.90, BRASS, TIN), (0.10, 0.95, BRASS, TIN), (0.08, 1.02)], 14).move(-1.25, 1.75, 0.62)
    wrapped(p, "stamp_moon", -1.25, 1.75, 1.05, 0.345, 0.42)
    for sx in (-1, 1):                                          # legs up on a parcel
        p.wire([(-1.25 + sx * 0.16, 1.62, 0.74), (-1.05 + sx * 0.18, 1.05, 0.98), (-0.72 + sx * 0.16, 0.62, 0.86)], 0.07, NAVY, DENIM, k=6)
        p.box(0.20, 0.16, 0.36, WIRE, PLASTIC).move(-0.70 + sx * 0.16, 0.52, 0.80)
        p.wire([(-1.25 + sx * 0.36, 1.70, 1.36), (-1.25 + sx * 0.52, 1.42, 1.12), (-1.25 + sx * 0.30, 1.10, 1.30)], 0.06, "#c9ced6", TIN, k=6)
        p.ball(0.10, "#f3e7cb", 8, 5, KNIT).move(-1.25 + sx * 0.30, 1.08, 1.30)
    p.group(m)
    parcel(p, -0.66, 0.62, 0.0, 0.9, 0.7, 0.78, "#c79a58", labels=(("s", "stamp_moon", 0.4, 0.2, 0.32, 6),))
    # a lamp, tea, and what he has read already
    lathe(p, [(0.30, 0, BRASS, TIN), (0.28, 0.06, BRASS, TIN), (0.035, 0.12, BRASS, TIN), (0.035, 2.0)], 10).move(-2.55, 2.1, 0)
    lathe(p, [(0.46, 1.86, "#e0803a", PAPER), (0.24, 2.36, "#e0803a", PAPER), (0.22, 2.36, "#ffd99a", PAPER), (0.44, 1.86)], 14).move(-2.55, 2.1, 0)
    p.bulb(-2.55, 1.98, 0.12, AMBER, 2.1, 9)
    mug(p, -2.1, 1.0, 0.62)
    p.tube(0.32, 0.60, OAK, 12, mat=WOOD).move(-2.1, 1.0, 0)
    r = random.Random(4)
    for i in range(34):
        a, q = r.uniform(0, math.tau), math.sqrt(r.random())
        envelope(p, 1.75 + math.cos(a) * q * 1.15, 1.7 + math.sin(a) * q * 1.0, 0.04 + 0.62 * (1 - q) * r.uniform(0.3, 1), 0.6, None, r.uniform(0, 360), (r.gauss(0, 14), r.gauss(0, 14)), r)
    aside(p, m, READ[0], READ[1], 0.15, READ[2])
    yield p


def clerk():
    """The head of somebody who has been caught. Origin in his neck, looks at -y."""
    p = Round(3810)
    lathe(p, [(0.09, -0.04, "#c9ced6", TIN), (0.09, 0.06, "#c9ced6", TIN), (0.36, 0.10, "#c9ced6", TIN), (0.40, 0.16, "#c9ced6", TIN), (0.40, 0.72, "#c9ced6", TIN), (0.36, 0.78, "#c9ced6", TIN), (0.0, 0.80)], 16)
    for sx in (-1, 1):
        m = p.mark()
        p.eye(0, 0, 0.17, 0.0, iris="#d29a36", n=14)
        p.group(m).turn(sx * 20, "Z").move(sx * 0.17, -0.37, 0.46)
    ext(p, [(-0.36, 0.60), (-0.80, 0.56), (-0.80, 0.585), (-0.36, 0.65)], -0.40, 0.40, "#3f9a6a", PLASTIC)          # an eyeshade
    p.wire([(math.cos(math.tau * i / 16) * 0.42, math.sin(math.tau * i / 16) * 0.42, 0.64) for i in range(16)], 0.04, "#2f7a52", PLASTIC, closed=True, k=5)
    p.sheet([(-0.16, 0.20), (0.16, 0.20), (0.10, 0.145), (-0.10, 0.145)][::-1], WIRE, t=0, mat=PAPER).move(0, -0.405, 0)
    p.stick((0.15, 0.1, 0.78), (0.28, 0.12, 1.06), 0.025, MUST, 5, PLASTIC)
    return p


def page():
    """The letter he is reading. Origin where he holds it."""
    p = Round(3811)
    w, h = 0.72, 0.95
    p.sheet([(-w / 2, -0.2), (w / 2, -0.2), (w / 2, h - 0.2), (-w / 2, h - 0.2)], "#f7f0dc", t=0.0, mat=PAPER, back=False)
    for i in range(6):
        p._quad((-0.27, -0.006, 0.60 - i * 0.12), (0.54 - (i * 0.13) % 0.2, 0, 0), (0, 0, 0.022), "#4a4668", PAPER)
    p.sheet([(-w / 2, -0.2), (w / 2, -0.2), (w / 2, h - 0.2), (-w / 2, h - 0.2)], "#f0e4c8", t=0.0, mat=PAPER).turn(180, "Z").move(0, 0.01, 0)
    p.printed("env_d", 0, 0.28, 0.42, 0, 0).turn(180, "Z").move(0, 0.02, 0)
    return p


def wheel_stand():
    """What holds the wheel that lifts letters out of one chute into another."""
    p = Round(3820)
    m = p.mark()
    for y in (-0.75, 0.75):
        for sx in (-1, 1):
            bar(p, (sx * 0.2, y, 0.3), (sx * 2.6, y, -26.0), 0.6, 0.24, OAK, WOOD, (0, 1, 0))
        block(p, -0.5, 0.5, y - 0.18, y + 0.18, -0.5, 0.5, TEAL, TIN, "nsewtb")
    p.tube(0.24, 2.0, BRASS, 10, mat=TIN, axis="Y").move(0, 1.0, 0)
    aside(p, m, WHEEL[0], WHEEL[1], 4.7, WHEEL[2])
    yield p


def wheel():
    """Ten scoops, ten bulbs, and nobody remembers which way is up. Origin in its axle, turns round y."""
    p = Round(3830)
    R = 4.3
    n = 10
    ring_ = [(math.cos(math.tau * i / 40) * R, math.sin(math.tau * i / 40) * R) for i in range(40)]
    for y0, sg in ((-0.5, -1), (0.5, 1)):
        for i in range(40):
            a, b = ring_[i], ring_[(i + 1) % 40]
            k = (R - 0.45) / R
            for s_ in (-1, 1):
                q = [(a[0], y0 + s_ * 0.05, a[1]), (b[0], y0 + s_ * 0.05, b[1]), (b[0] * k, y0 + s_ * 0.05, b[1] * k), (a[0] * k, y0 + s_ * 0.05, a[1] * k)]
                quad(p, *q, CORAL if i % 4 < 2 else CREAM, CARD, (0, s_, 0))
            quad(p, (a[0], y0 - 0.05, a[1]), (b[0], y0 - 0.05, b[1]), (b[0], y0 + 0.05, b[1]), (a[0], y0 + 0.05, a[1]), KRAFT, CARD, (a[0], 0, a[1]))
        for i in range(n):
            t = math.tau * i / n
            bar(p, (0, y0, 0), (math.cos(t) * (R - 0.2), y0, math.sin(t) * (R - 0.2)), 0.34, 0.09, "#d9a868", WOOD, (0, 1, 0))
    r = p.rng
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        c = Vector((math.cos(t), 0, math.sin(t))) * (R - 0.1)
        tg = Vector((-math.sin(t), 0, math.cos(t)))
        o = Vector((math.cos(t), 0, math.sin(t)))
        for y in (-0.45, 0.45):
            quad(p, c + UPW * 0 - tg * 0.6 + Vector((0, y, 0)), c + tg * 0.6 + Vector((0, y, 0)), c + tg * 0.45 + o * 0.75 + Vector((0, y, 0)), c - tg * 0.3 + o * 0.75 + Vector((0, y, 0)), TEAL, TIN, (0, y, 0))
        a, b = c - tg * 0.3 + o * 0.75, c + tg * 0.45 + o * 0.75
        quad(p, a + Vector((0, -0.45, 0)), b + Vector((0, -0.45, 0)), b + Vector((0, 0.45, 0)), a + Vector((0, 0.45, 0)), TEAL, TIN, o)
        a, b = c - tg * 0.6, c - tg * 0.3 + o * 0.75
        quad(p, a + Vector((0, -0.45, 0)), b + Vector((0, -0.45, 0)), b + Vector((0, 0.45, 0)), a + Vector((0, 0.45, 0)), shade(TEAL, 0.8), TIN, -tg)
        for k in range(3):
            q = c + tg * r.uniform(-0.1, 0.5) + o * 0.2
            nm = r.choice(("env_a", "env_b", "env_d"))
            u = (tg * 0.5 + o * -0.2 + Vector((0, r.uniform(-0.3, 0.3), 0))).normalized()
            stick_print(p, nm, q + Vector((0, -0.38 - 0.02 * k, 0)), u, u.cross(Vector((0, 1, 0))) * -1, 0.55)
        q = Vector((math.cos(math.tau * i / n), 0, math.sin(math.tau * i / n))) * (R - 0.22)
        p.bulb(q.x, q.z, 0.12, AMBER if i % 2 else PINK, -0.62, 6)
    p.sheet(circle(0.75, 20), BRASS, t=0.14, mat=TIN, bevel=0.05).move(0, -0.72, 0)
    return p


def hatch():
    """Somebody has heard you coming."""
    p = Round(3840)
    m = p.mark()
    hole = rrect(1.9, 1.15, 0.10, 0.0, 0.95)
    p.sheet(rect(2.86, 2.75, 0, 0.02), "#b98a4e", t=0.26, mat=CARD, holes=[hole], bevel=0.05)
    for a, b, c, d, to in (((-1.0, 0.95), (1.0, 0.95), 0.2, 1.5, UPW),):
        quad(p, (a[0], c, a[1]), (b[0], c, b[1]), (b[0], d, b[1]), (a[0], d, a[1]), "#2a2036", PAPER, to)
    quad(p, (-1.1, 1.5, 0.8), (1.1, 1.5, 0.8), (1.1, 1.5, 2.3), (-1.1, 1.5, 2.3), "#1a1426", PAPER, (0, -1, 0))
    for sx in (-1, 1):
        quad(p, (sx * 1.0, 0.2, 0.9), (sx * 1.0, 1.5, 0.9), (sx * 1.0, 1.5, 2.2), (sx * 1.0, 0.2, 2.2), "#241a30", PAPER, (-sx, 0, 0))
    p.eye(-0.42, 1.52, 0.34, 0.75, iris="#a8ff3a", n=18)
    p.eye(0.44, 1.60, 0.40, 0.70, iris="#a8ff3a", n=18)
    q = p.mark()                                                # the flap, propped open with a pencil
    p.sheet(rrect(1.86, 1.12, 0.08, 0, -1.12), "#c99a5a", t=0.10, mat=CARD, bevel=0.03, back=True)
    p.group(q).turn(-68, "X").move(0, -0.02, 2.12)
    p.stick((0.78, -0.02, 0.98), (0.82, -0.85, 1.78), 0.035, MUST, 6, PLASTIC)
    for sx in (-1, 1):                                          # and its owner's gloves
        for k in range(4):
            worm(p, [(sx * 0.62 + (k - 1.5) * 0.125, 0.10, 1.02), (sx * 0.62 + (k - 1.5) * 0.125, -0.07, 1.04), (sx * 0.62 + (k - 1.5) * 0.12, -0.10, 0.86)], [0.065, 0.068, 0.055], "#f3e7cb", KNIT, 6)
    p.printed("complaints", 0, 0.52, 0.62, -0.02, -2)
    for x, z in ((-1.25, 0.2), (1.25, 0.2), (-1.25, 2.55), (1.25, 2.55)):
        stud(p, (x, 0, z), (0, -1, 0), 0.08)
    aside(p, m, HATCH[0], HATCH[1], -0.12, HATCH[2])
    yield p


def slip():
    """One letter on its way down. Lies flat, origin in its middle."""
    p = Round(3850)
    return envelope(p, 0, 0, 0.02, 1.0, "env_b", under=True)


def glimpses():
    yield from reading_room()
    yield from wheel_stand()
    yield from hatch()


# =================================================================================================================================
# The Usher: the end of the chute is his mouth
# =================================================================================================================================
def chute_end():
    """The last metres, through the wall."""
    p = Round(2300)
    s0, s1 = RIBS[24], END + 0.05
    chute_floor(p, s0, END - 0.62)
    for side in (-1, 1):
        skin(p, s0, s1, PIPE, side, STEEL, TIN, 0.45)
        skin(p, s0, s1, WALL, side, SHAWL, CARD, 0.45, soft_=False)
        skin(p, s0, s1, TOP, side, SHAWL, CARD, 0.45, soft_=False)
        skin(p, s0, s1, PIPE + WALL[1:] + TOP[1:], side, PETROL, CARD, 0.45, inside=False, out=0.12)
    yield p
    yield rib(s0, 24, PLUM)


def tongue():
    """It comes out of his mouth, and so do you."""
    p = Round(2310)
    P = []
    for s, w in ((END - 0.9, 2.02), (END - 0.3, 2.10), (END + 0.3, 2.14), (END + 0.9, 2.12), (END + 1.5, 2.02), (END + 2.1, 1.82), (END + 2.65, 1.45), (END + 3.05, 1.05)):
        P.append((WAY.at(s), w))
    a = P[-1][0]
    P += [(a + Vector((0, 0.24, -0.13)), 0.66), (a + Vector((0, 0.36, -0.30)), 0.10)]
    m = 12
    top, low = [], []
    for q, w in P:
        A, B = [], []
        for j in range(m + 1):
            v = 2 * j / m - 1
            h = 0.02 + 0.20 * abs(v) ** 3 - 0.05 * math.exp(-(v / 0.10) ** 2) * (len(top) > 1)
            A.append(p.bm.verts.new(q + Vector((v * w, 0, h))))
            B.append(p.bm.verts.new(q + Vector((v * w * 0.94, -0.06, h - 0.34 * (1 - abs(v) ** 4) - 0.06))))
        top.append(A)
        low.append(B)
    c, c2 = lin("#c93a55"), lin("#8f2a42")
    for i in range(len(P) - 1):
        for j in range(m):
            for V, up, col in ((top, 1, c), (low, -1, c2)):
                f = p.bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
                f.normal_update()
                if f.normal.z * up < 0:
                    f.normal_flip()
                f.smooth = True
                for l in f.loops:
                    l[p.col] = (col[0], col[1], col[2], PLASTIC / 32.0)
                    l[p.uv].uv = (l.vert.co.x / 8, l.vert.co.y / 8)
        for j in (0, m):
            f = p.bm.faces.new((top[i][j], top[i + 1][j], low[i + 1][j], low[i][j]))
            f.normal_update()
            if f.normal.x * (1 if j else -1) < 0:
                f.normal_flip()
            f.smooth = True
            p._paint((f,), "#a83048", PLASTIC)
    f = p.bm.faces.new(top[-1] + low[-1][::-1])
    p._paint((f,), "#a83048", PLASTIC)
    yield p
    # what it rests on
    r = random.Random(8)
    for i, (x, y, z, k, yaw) in enumerate(((-1.25, 0.85, 0.62, 1.0, 10), (1.30, 0.80, 0.62, 1.0, 170), (0.05, 0.75, 0.70, 0.95, 80), (-0.95, 2.0, 0.45, 0.8, 30), (1.0, 2.05, 0.46, 0.82, 150), (0.1, 1.1, 1.62, 0.9, 5))):
        p = Round(2320 + i)
        p.ball(1.0, ("#8f9ab0", "#a79a7a", "#7f8aa6")[i % 3], 14, 8, DENIM).size(1.18 * k, 0.86 * k, 0.70 * k)
        for v in p.last:
            v.co += Vector((math.sin(v.co.y * 5 + i), math.cos(v.co.x * 4 + i), 0)) * 0.03
        soft(p)
        p.last = list(p.bm.verts)
        worm(p, [(1.10 * k, 0, 0.0), (1.25 * k, 0, 0.02), (1.42 * k, 0, 0.05)], [0.22 * k, 0.15 * k, 0.30 * k], ("#8f9ab0", "#a79a7a", "#7f8aa6")[i % 3], DENIM, 9)
        p.wire([(1.24 * k, math.cos(math.tau * j / 9) * 0.19 * k, math.sin(math.tau * j / 9) * 0.19 * k) for j in range(9)], 0.03, SHAWL, KNIT, closed=True, k=5)
        p.last = list(p.bm.verts)
        p.turn(yaw, "Z").move(x, y, z)
        yield p


def bristles(pts_top, pts_low, n, rag, rnd):
    """The outline of a brush: a smooth back and a ragged edge."""
    def on(P, t):
        t *= len(P) - 1
        i = min(int(t), len(P) - 2)
        u = t - i
        return P[i][0] * (1 - u) + P[i + 1][0] * u, P[i][1] * (1 - u) + P[i + 1][1] * u
    up = [on(pts_top, i / 12) for i in range(13)]
    lo = []
    for i in range(n + 1):
        x, z = on(pts_low, i / n)
        lo.append((x, z + (rag if i % 2 else -rag * 0.4) * rnd.uniform(0.6, 1.2)))
    return up + lo[::-1]


def usher():
    """An old letterbox with a moustache. He has seen everybody arrive and nobody leave."""
    p = Round(2330)
    o = [(-3.1, 0.0), (3.1, 0.0), (4.0, 1.5), (4.65, 4.2), (4.75, 7.4), (4.45, 10.2), (3.5, 12.4), (-3.5, 12.4), (-4.45, 10.2), (-4.75, 7.4), (-4.65, 4.2), (-4.0, 1.5)]
    hole = [(-1.7, 2.35), (1.7, 2.35), (2.42, 3.2), (2.42, 5.7), (1.75, 6.85), (0.0, 7.05), (-1.75, 6.85), (-2.42, 5.7), (-2.42, 3.2)]
    hole = smooth(hole, 2)
    m = p.mark()
    p.sheet(smooth(o, 2), MUST, t=0.24, mat=CARD, holes=[hole], bevel=0.06)
    p.group(m)
    S.put(p, 0, 0, 0.20)
    yield p
    p = Round(2331)
    m = p.mark()
    lip = [(x * 1.05, 0.0, 4.7 + (z - 4.7) * 1.05) for x, z in hole]
    n = len(lip)
    worm(p, lip + lip[:2], [0.30 + 0.05 * math.sin(math.tau * i / n * 2 + 0.8) for i in range(n)] + [0.30 + 0.05 * math.sin(0.8), 0.30], "#c04a5e", PLASTIC, 9, caps=False)
    p.group(m)
    S.put(p, 0, 0, 0.30)
    m = p.mark()
    p.neon([(x * 1.20, 4.7 + (z - 4.7) * 1.18) for x, z in hole], PINK, r=0.065, closed=True, glow=9)
    calm(p)
    p.group(m)
    S.put(p, 0, 0, 0.42)
    for x in (-0.62, 0.62):                                      # his two teeth
        m = p.mark()
        p.sheet(rrect(1.06, 0.95, 0.16, 0, -0.95), "#efe3c4", t=0.16, mat=PLASTIC, bevel=0.05, back=True)
        p.group(m).turn(x * 6, "Y")
        S.put(p, x, 7.05, 0.10)
    yield p
    r = random.Random(6)
    p = Round(2332)
    for k, (c, d, g) in enumerate((("#6f6480", 0.55, 1.06), ("#938aa4", 0.78, 0.94), ("#b9b1c6", 1.00, 0.78))):
        for sx in (-1, 1):
            tp_ = [(0.02, 8.02), (0.9, 8.62), (2.0, 8.55), (3.1, 7.95), (4.0, 7.62), (4.75, 7.95)]
            lw = [(0.02, 7.05), (0.9, 6.62), (2.0, 6.42), (3.2, 6.55), (4.2, 7.05), (4.75, 7.92)]
            q = bristles([(x * g, 7.6 + (z - 7.6) * g) for x, z in tp_], [(x * g, 7.6 + (z - 7.6) * g) for x, z in lw], 26, 0.17, r)
            q = [(sx * x, z) for x, z in q]
            m = p.mark()
            p.sheet(q, c, t=0.14, mat=CARD, bevel=0.03, scale=1.6)
            p.group(m)
            S.put(p, 0, 0, d)
            m = p.mark()
            p.sheet(q[::-1], shade(c, 0.8), t=0, mat=CARD)
            p.group(m).turn(180, "Z").size(-1, 1, 1)
            bmesh.ops.reverse_faces(p.bm, faces=list({f for v in p.last for f in v.link_faces}))
            S.put(p, 0, 0, d - 0.15)
    yield p
    p = Round(2333)
    lathe(p, [(0.62, 0.0, BRASS, TIN), (0.66, 0.10, BRASS, TIN), (0.34, 0.30, BRASS, TIN), (0.36, 0.55, BRASS, TIN), (0.72, 0.85, BRASS, TIN), (0.78, 1.15, BRASS, TIN), (0.60, 1.45, BRASS, TIN), (0.0, 1.55)], 20).turn(90, "X")
    S.put(p, 0, 8.75, 0.42)
    for x, rr, c in ((-1.72, 0.98, "#2f7bb0"), (1.72, 1.12, "#b0762f")):
        m = p.mark()
        p.eye(0, 0, rr, 0.0, iris=c, n=26)
        p.group(m)
        S.put(p, x, 10.35, 0.20)
    m = p.mark()                                                # a monocle on a chain
    p.wire([(math.cos(math.tau * i / 26) * 1.50, 0, math.sin(math.tau * i / 26) * 1.50) for i in range(26)], 0.10, GOLD, TIN, closed=True, k=7)
    p.group(m)
    S.put(p, 1.72, 10.35, 0.95)
    p.wire([S.at(3.2, 10.2, 0.95), S.at(3.75, 8.9, 0.8), S.at(4.1, 7.2, 0.5), S.at(4.25, 5.6, 0.45), S.at(4.05, 4.3, 0.42)], 0.045, GOLD, TIN, k=5)
    for sx, t in ((-1, 14), (1, -26)):
        m = p.mark()
        q = bristles([(-1.05, 0.10), (-0.4, 0.42), (0.4, 0.42), (1.05, 0.10)], [(-1.05, 0.05), (-0.4, -0.05), (0.4, -0.05), (1.05, 0.05)], 14, 0.14, r)
        p.sheet(q, "#938aa4", t=0.14, mat=CARD, bevel=0.03, scale=1.6)
        p.group(m).turn(t, "Y")
        S.put(p, sx * 1.72, 11.62 + (0.45 if sx > 0 else 0.0), 0.62)
    for x in (-3.55, 3.55):
        m = p.mark()
        p.sheet(circle(0.62, 18), "#d9705a", t=0.05, mat=PAPER, bevel=0.015)
        p.group(m)
        S.put(p, x, 8.75, 0.24)
    for i in range(14):
        a = (-3.7 + 7.4 * i / 13)
        stud(p, S.at(a * 0.93, 1.0 + 0.012 * a * a, 0.20), S.n, 0.11, BRASS, 8)
    yield p
    # his cap
    p = Round(2334)
    for q, z0, z1, d0, d1, c, mt in ((3.75, 12.25, 13.05, 0.1, 0.75, GOLD, FOIL),):
        S.box(p, -q, q, z0, z1, d0, d1, c, mt, "fudlr")
    m = p.mark()
    p.sheet(smooth([(-3.8, 0.0), (3.8, 0.0), (4.7, 1.3), (3.6, 2.35), (0.0, 2.9), (-3.6, 2.35), (-4.7, 1.3)], 2), NAVY, t=0.7, mat=DENIM, bevel=0.15, side_mat=DENIM, edge_col=shade(NAVY, 0.7))
    p.group(m)
    S.put(p, 0, 12.95, 0.85)
    n = 16                                                      # the peak
    V = [S.at(-math.cos(math.pi * i / n) * 3.9, 12.30 - 0.42 * math.sin(math.pi * i / n), 0.6 + 1.35 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for a, b in zip(V, V[1:]):
        for z, to in ((0.0, 1), (-0.06, -1)):
            A0, B0 = Vector((a.x, 0.6, 12.32)), Vector((b.x, 0.6, 12.32))
            quad(p, A0 + UPW * z, B0 + UPW * z, b + UPW * z, a + UPW * z, "#241d33", PLASTIC, (0, 0, to), smooth_=True)
    p.wire(V, 0.06, GOLD, TIN, k=5)
    lathe(p, [(0.86, 0, GOLD, TIN), (0.86, 0.10, GOLD, TIN), (0.74, 0.14, NAVY, PAPER), (0.0, 0.14)], 20).turn(90, "X")
    S.put(p, 0, 13.85, 0.86)
    S.print(p, "post_horn", 0, 13.85, 0.95, 1.03)
    yield p
    # ARRIVALS
    p = Round(2335)
    S.box(p, -4.0, 4.0, 16.35, 18.35, 0.35, 0.60, NAVY, CARD, "fudlr", cut="udlr")
    m = p.mark()
    p.neon_text("ARRIVALS", 1.72, PINK, 0, 0, -0.62, r=0.05, glow=4.6, res=2)
    p.group(m)
    calm(p)
    S.put(p, 0, 17.35, 0.80)
    q = rrect(7.7, 1.72, 0.2, 0, -0.86)
    m = p.mark()
    p.neon(q, AMBER, r=0.05, closed=True, glow=8)
    calm(p)
    p.group(m)
    S.put(p, 0, 17.35, 0.70)
    for u in (-3.2, 3.2):
        p.stick(S.at(u, 18.35, 0.45), S.at(u, 19.6, 0.05), 0.07, STEEL, 6, TIN)
    yield p


def mound(p, x, y, rx, ry, h, color="#cdbb95"):
    """What a heap of letters looks like where no letter lies."""
    n = 14
    V = [[p.bm.verts.new((x + math.cos(math.tau * i / n) * rx * q, y + math.sin(math.tau * i / n) * ry * q, h * (1 - q ** 1.7) - 0.02)) for i in range(n)] for q in (1.0, 0.72, 0.4)]
    t = p.bm.verts.new((x, y, h))
    fs = []
    for A, B in zip(V, V[1:]):
        for i in range(n):
            fs.append(p.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])))
    for i in range(n):
        fs.append(p.bm.faces.new((V[-1][i], V[-1][(i + 1) % n], t)))
    p._paint(fs, color, NEWS)
    return p


def arrivals():
    """Where one lands. Many have landed here before."""
    p = Round(2340)
    mound(p, 0, 4.9, 3.6, 2.3, 0.26)
    mound(p, -3.7, 1.5, 2.0, 1.4, 0.72)
    mound(p, 3.8, 1.4, 2.0, 1.3, 0.62)
    yield p
    yield from drift(2341, 0, 4.9, 4.6, 3.0, 0.42, 170)
    yield from drift(2345, -3.8, 1.5, 2.4, 1.7, 0.95, 80, keep=lambda x, y: y > 0.35)
    yield from drift(2348, 3.9, 1.4, 2.4, 1.6, 0.82, 80, keep=lambda x, y: y > 0.35)


def south():
    yield from chute_end()
    yield from tongue()
    yield from usher()
    yield from arrivals()


# =================================================================================================================================
# The sorting hall: the shell
# =================================================================================================================================
RIB = (8.4, 16.8, 25.2, 33.6)                                  # where the arches stand
BAY = ((0.0, 8.4), (8.4, 16.8), (16.8, 25.2), (25.2, 33.6), (33.6, 42.0))
FACET = [-23.0 + 5.75 * i for i in range(9)]
OPEN = ((1, 0), (1, 1), (2, 2), (1, 3))                        # facet and bay of the four roof lights


def vault(x):
    return 22.0 - 6.0 * (x / 23.0) ** 2


def floor():
    """Boards, laid towards the Sorter. One piece: where a board ends is only a matter of colour."""
    p = Round(3)
    r = p.rng
    nx, ny = 40, 24
    w, l = 46.0 / nx, 42.0 / ny
    V = [[p.bm.verts.new((-23 + w * i, l * j, 0)) for j in range(ny + 1)] for i in range(nx + 1)]
    k = 1 / (3 * w)                                             # one board of the picture is one board of the floor
    for i in range(nx):
        left, tone, o, row = 0, 1.0, 0.0, 0
        for j in range(ny):
            if left == 0:
                left = min(r.choice((2, 3, 3, 4)), ny - j)
                tone, o, row = r.uniform(0.84, 1.14), r.random(), r.randint(0, 2) / 3
                first = True
            f = p.bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            c = lin(shade("#9a6644", tone))
            f[p.edge] = 0
            for lo, (a, b) in zip(f.loops, ((0, j), (1, j), (1, j + 1), (0, j + 1))):
                lo[p.col] = (c[0], c[1], c[2], WOOD / 32.0)
                lo[p.uv].uv = (o + b * l * k, row + a / 3)
            if first and j:                                     # the joint
                y, x0 = l * j, -23 + w * i
                quad(p, (x0 + 0.02, y - 0.012, 0.004), (x0 + w - 0.02, y - 0.012, 0.004), (x0 + w - 0.02, y + 0.012, 0.004), (x0 + 0.02, y + 0.012, 0.004), "#2a1a16", PAPER, UPW)
            first = False
            left -= 1
    yield p


def roof():
    """A vault of painted board on four arches; in the south-west it lets the evening in."""
    p = Round(20)
    r = p.rng
    Y = [21 * k / 5 for k in range(11)]                         # two boards to a bay
    V = [[p.bm.verts.new((x, y, vault(x))) for y in Y] for x in FACET]
    for i in range(8):
        for k in range(10):
            if (i, k // 2) in OPEN:
                continue
            f = p.bm.faces.new((V[i][k], V[i][k + 1], V[i + 1][k + 1], V[i + 1][k]))
            f.normal_update()
            if f.normal.z > 0:
                f.normal_flip()
            c = lin(shade("#2a5a68", r.uniform(0.84, 1.16)))
            o = (r.random(), r.random())
            f[p.edge] = 0
            for lo in f.loops:
                q = lo.vert.co
                lo[p.col] = (c[0], c[1], c[2], CARD / 32.0)
                lo[p.uv].uv = (q.y * 0.7 / 8 + o[0], q.x * 0.7 / 8 + o[1])
    yield p
    p = Round(21)
    for i, j in OPEN:
        light_well(p, FACET[i], FACET[i + 1], vault(FACET[i]), vault(FACET[i + 1]), *BAY[j])
    for x in FACET[1:-1]:                                      # purlins
        bar(p, (x, 0, vault(x) - 0.16), (x, 42, vault(x) - 0.16), 0.30, 0.34, OAK, WOOD)
    yield p
    for y in RIB:
        yield arch(y)
    yield from pipes()
    yield from shafts()


def light_well(p, xa, xb, za, zb, y0, y1):
    """An opening in the roof: a frame, bars, and no glass left to speak of."""
    nrm = Vector((za - zb, 0, xb - xa)).normalized()
    a, b = Vector((xa, 0, za)), Vector((xb, 0, zb))
    u = (b - a).normalized()
    l = (b - a).length
    f = 0.42
    ya, yb = y0 + 0.62, y1 - 0.62

    def at(s, y, h=0.0):
        q = a + u * s + nrm * h
        return Vector((q.x, y, q.z))
    for s0, s1, c0, c1 in ((0, f, y0, y1), (l - f, l, y0, y1), (f, l - f, y0, ya), (f, l - f, yb, y1)):
        quad(p, at(s0, c0), at(s0, c1), at(s1, c1), at(s1, c0), "#2e6470", CARD, (0, 0, -1))
    for q0, q1, to in ((at(f, ya), at(f, yb), u), (at(l - f, ya), at(l - f, yb), -u), (at(f, ya), at(l - f, ya), (0, 1, 0)), (at(f, yb), at(l - f, yb), (0, -1, 0))):
        quad(p, q0, q1, q1 + nrm * 0.9, q0 + nrm * 0.9, "#c79a5e", CARD, to)
    m = l / 2
    bar(p, at(m, ya, 0.45), at(m, yb, 0.45), 0.20, 0.30, PINE, WOOD, nrm)
    for k in (1, 2):
        y = ya + (yb - ya) * k / 3
        bar(p, at(f, y, 0.4), at(l - f, y, 0.4), 0.16, 0.22, PINE, WOOD, nrm)


def arch(y):
    """One rib of the roof: a slice of corrugated board forty-six metres long, held up by lolly sticks."""
    p = Round(int(y * 10))
    n = 18
    X = [-23 + 46 * i / n for i in range(n + 1)]
    top = [Vector((x, y, vault(x) - 0.30)) for x in X]
    low = [Vector((x, y, vault(x) - 1.45)) for x in X]
    t = 0.42
    for s in (-1, 1):
        q = Vector((0, s * t, 0))
        ribbon(p, [a + q for a in low], [a + q for a in top], CORE, to=(0, s, 0), layers=2)
    q = Vector((0, t, 0))
    ribbon(p, [a - q for a in low], [a + q for a in low], TEAL, CARD, (0, 0, -1))
    # the lower chord and its web
    deep = [Vector((x, y, vault(x) - 1.45 - 2.3 * (1 - (x / 23) ** 2) - 0.1)) for x in X]
    for i in range(1, n - 1):
        bar(p, deep[i], deep[i + 1], 0.5, 0.34, PINE, WOOD)
    for i in range(1, n):
        a, b = low[i], deep[i]
        if (a - b).length > 0.5:
            bar(p, a, b, 0.14, 0.34, "#d9a868", WOOD, (1, 0, 0))
        if 1 < i < n - 1:
            e = deep[i + 1] if i < n / 2 else deep[i - 1]
            bar(p, low[i] + Vector((0, 0.1, 0)), e + Vector((0, 0.1, 0)), 0.12, 0.30, "#cf9b5b", WOOD, (1, 0, 0))
        for s in (-1, 1):
            stud(p, deep[i] + Vector((0, s * 0.25, 0)), (0, s, 0), 0.16, COPPER)
    return p


def wall_top(W_, u0, u1, z0, win=None, color=WALNUT, seed=1, cut=None):
    """The dark boards above the tiles, up to the roof. win: (middle, width, foot, head) of a tall window with a round top. cut: a door, as a rectangle."""
    p = Round(seed)
    r = p.rng
    along_ = W_.axis == "x"
    top = (lambda u: vault(u)) if along_ else (lambda u: 16.0)
    lo, hi = min(u0 * W_.r, u1 * W_.r), max(u0 * W_.r, u1 * W_.r)
    m = 6 if along_ else 1
    out = [(lo, z0), (hi, z0)] + [(hi + (lo - hi) * i / m, top((hi + (lo - hi) * i / m) * W_.r)) for i in range(m + 1)]
    holes = []
    if win:
        u, w, za, zb = win
        u *= W_.r
        holes = [[(u - w / 2, za), (u + w / 2, za)] + arc(w / 2, 0, 180, 10, u, zb - w / 2)]
    if cut:
        ca, cb = sorted((cut[0] * W_.r, cut[1] * W_.r))
        holes.append([(ca, cut[2]), (cb, cut[2]), (cb, cut[3]), (ca, cut[3])])
    q = p.mark()
    p.sheet(out, color, t=0, mat=WOOD, holes=holes, scale=0.6, turned=True)
    p.group(q).face(W_.yaw, *W_.at(0, 0, 0))
    n = round((hi - lo) / 1.15)
    for i in range(n + 1):                                      # battens
        a = lo + (hi - lo) * i / n
        zt, zb_ = top(a * W_.r) - 0.2, z0
        if win and abs(a - u) < w / 2 + 0.35:
            continue
        if cut and ca - 0.2 < a < cb + 0.2:
            zb_ = cut[3] + 0.1
        W_.box(p, a * W_.r - 0.09, a * W_.r + 0.09, zb_, zt, 0, 0.09, shade(color, r.uniform(0.75, 0.9)), WOOD, "flr", lit="f")
    if win:
        window_frame(p, W_, win)
    yield p


def window_frame(p, W_, win):
    """A deep opening with a sill, a frame of pale wood and bars."""
    u, w, za, zb = win
    prof = [(-w / 2, za), (w / 2, za)] + arc(w / 2, 0, 180, 10, 0, zb - w / 2)
    n = len(prof)
    for i in range(n):
        a, b = prof[i], prof[(i + 1) % n]
        if math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-6:
            continue
        mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        inw = W_.at(u + 0, (za + zb) / 2) - W_.at(u + mid.x, mid.y)
        quad(p, W_.at(u + a[0], a[1], 0.0), W_.at(u + b[0], b[1], 0.0), W_.at(u + b[0], b[1], -1.0), W_.at(u + a[0], a[1], -1.0), "#caa06a" if i else "#e2c08a", CARD, inw)
    q = p.mark()
    p.sheet(offset(prof, 0.30), PINE, t=0.16, holes=[prof], mat=WOOD, bevel=0.05)
    p.group(q)
    W_.put(p, u, 0, 0.16)
    W_.box(p, u - w / 2 - 0.55, u + w / 2 + 0.55, za - 0.42, za - 0.12, 0, 0.55, CREAM, CARD, "fudlr", cut="f")
    for k in (-1, 1):
        x = k * w / 6
        zt = zb - w / 2 + math.sqrt((w / 2) ** 2 - x * x)
        W_.box(p, u + x - 0.07, u + x + 0.07, za, zt, -0.55, -0.43, PINE, WOOD, "flr")
    k = za + 1.7
    while k < zb - 0.8:
        half = w / 2 if k < zb - w / 2 else math.sqrt((w / 2) ** 2 - (k - zb + w / 2) ** 2)
        W_.box(p, u - half, u + half, k - 0.06, k + 0.06, -0.55, -0.40, PINE, WOOD, "fud")
        k += 1.7


def tiles(p, W_, u0, u1, z0=0.5, rows=5, high=0.82, wide=1.14):
    """Tiles of thick card, pressed at the rim, and the joints between them: one relief from end to end."""
    r = p.rng
    n = max(1, round((u1 - u0) / wide))
    w = (u1 - u0) / n
    g, k = 0.022, 0.055

    def cuts(a, step, m):
        out = []
        for i in range(m):
            b = a + step * i
            out += [(b + g, 0), (b + g + k, 1), (b + step - g - k, 1), (b + step - g, 0)]
        return out
    U, Z = [(u0, 0)] + cuts(u0, w, n) + [(u1, 0)], [(z0 - 0.06, 0)] + cuts(z0, high, rows) + [(z0 + high * rows + 0.03, 0)]
    V = [[p.bm.verts.new(W_.at(u, z, 0.045 if a and b else 0.008)) for z, b in Z] for u, a in U]
    tone = [[None] * rows for _ in range(n)]
    for i in range(n):
        for j in range(rows):
            col = shade(TILE if r.random() < 0.8 else TILE2, r.uniform(0.94, 1.05))
            if j == rows - 1:
                col = shade(TEAL if (i + round(u0)) % 4 else MUST, r.uniform(0.92, 1.08))
            tone[i][j] = (lin(col), r.random(), r.random())
    joint = lin(JOINT)
    for i in range(len(U) - 1):
        for j in range(len(Z) - 1):
            f = p.bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            f.normal_update()
            if f.normal.dot(W_.n) < 0:
                f.normal_flip()
            f[p.edge] = 0
            gap = i % 4 == 0 or j % 4 == 0
            c, oa, ob = tone[min(max(i - 1, 0) // 4, n - 1)][min(max(j - 1, 0) // 4, rows - 1)]
            c = joint if gap else c
            for lo in f.loops:
                q = lo.vert.co
                lo[p.col] = (c[0], c[1], c[2], PAPER / 32.0)
                lo[p.uv].uv = ((q.x if W_.axis == "x" else q.y) * 0.2 + oa, q.z * 0.2 + ob)


def pressed(p, W_, u0, u1, z0, z1, color, mat=TIN, rim=0.10, high=0.05, d=0.0, rimcol=None, scale=1.0):
    """A panel of tin with a pressed field, in one piece."""
    L = [[W_.at(u, z, d + e) for u, z in ((u0 + i, z0 + i), (u1 - i, z0 + i), (u1 - i, z1 - i), (u0 + i, z1 - i))] for i, e in ((0, 0), (rim, 0), (rim + high * 0.7, high))]
    R = [[p.bm.verts.new(q) for q in row] for row in L]
    o = (p.rng.random(), p.rng.random())
    k = scale / METRES[mat]
    fs = [(R[2], color)] + [((R[a][e], R[a][(e + 1) % 4], R[a + 1][(e + 1) % 4], R[a + 1][e]), rimcol or shade(color, 0.72) if a == 0 else shade(color, 0.92)) for a in (0, 1) for e in range(4)]
    for vs, col in fs:
        f = p.bm.faces.new(vs)
        f.normal_update()
        if f.normal.dot(W_.n) < 0:
            f.normal_flip()
        c = lin(col)
        f[p.edge] = 0
        for lo in f.loops:
            q = lo.vert.co
            lo[p.col] = (c[0], c[1], c[2], mat / 32.0)
            lo[p.uv].uv = ((q.x if W_.axis == "x" else q.y) * k + o[0], q.z * k + o[1])
    p.last, p.glast = [v for row in R for v in row], []
    return p


def wainscot(W_, u0, u1, seed, doors=(), lamp_=AMBER):
    """Skirting, five rows of tiles, a ledge of board with a line of light under it. doors: where a belt comes through."""
    p = Round(seed)
    cuts = [u0] + sorted(v for d in doors for v in d) + [u1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        if b - a > 0.05:
            W_.box(p, a, b, 0, 0.48, 0, 0.07, PETROL, CARD, "fulr")
            tiles(p, W_, a, b)
    yield p
    p = Round(seed + 1)
    for a, b in zip(cuts[::2], cuts[1::2]):
        if b - a > 0.05:
            W_.box(p, a, b, 4.6, 4.98, 0, 0.12, PETROL, CARD, "fd")
    n = max(1, round((u1 - u0) / 7))
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        W_.box(p, a + 0.02, b - 0.02, 5.0, 5.5, 0, 0.72, KRAFT, CARD, "fudlr", cut="flr", layers=2, top="#caa268")
    for a, b in zip(cuts[::2], cuts[1::2]):
        n = max(1, round((b - a) / 6.5))
        for i in range(n):
            u, l = a + (b - a) * (i + 0.5) / n, (b - a) / n / 2 - 0.45
            if l < 0.4:
                continue
            k = W_.at(u, 4.82, 0.42)
            d = W_.right
            p.neon([k - d * l, k + d * l], lamp_, r=0.055, glow=7, clips=False)
            calm(p)
            for t in (-1, 1):
                W_.box(p, u + t * l - 0.1, u + t * l + 0.1, 4.7, 5.0, 0.32, 0.52, BRASS, TIN, "fdlr")
    yield p


def pilaster(W_, u, z1, seed=1, foot=True):
    """Boards glued on top of each other, up to where the arch begins."""
    p = Round(seed)
    W_.box(p, u - 0.55, u + 0.55, 0 if foot else 5.4, z1, 0, 0.17, OAK, WOOD, "flr", cut="lr")
    W_.box(p, u - 0.38, u + 0.38, 5.5, z1 - 0.6, 0.17, 0.46, "#a56c44", WOOD, "flr", cut="lr")
    W_.box(p, u - 0.8, u + 0.8, z1 - 0.75, z1, 0, 0.95, KRAFT, CARD, "fdlr", cut="flr", layers=2)
    if foot:
        W_.box(p, u - 0.62, u + 0.62, 0, 0.5, 0, 0.2, PETROL, CARD, "fulr")
    yield p


def walls():
    """South, east and west."""
    k = 60
    for sg in (-1, 1):
        for c in (6.9, 13.3, 19.7):
            a, b = (sg * (c - 3.2), sg * (c + 3.2))
            yield from wall_top(S, min(a, b), max(a, b), 5.4, (sg * c, 3.4, 8.6, 14.6), seed=k)
            k += 3
        for u in (10.1, 16.5):
            yield from pilaster(S, sg * u, vault(u) - 1.4, k)
            k += 3
        yield from wainscot(S, *sorted((sg * 2.7, sg * 23.0)), k)
        k += 3
    yield from wall_top(S, -3.7, 3.7, 7.4, seed=k)                # behind the Usher
    for i, (a, b) in enumerate(BAY):
        for W_ in (E, W):
            k += 3
            last = W_ is E and i == 4
            yield from wall_top(W_, a, b, 5.4, None if last else ((a + b) / 2, 3.4, 8.6, 14.4), seed=k, cut=(38.0, 41.6, F1, F1 + 4.6) if last else None)
            if i:
                k += 3
                yield from pilaster(W_, a, 15.4, k, foot=not (W_ is W and i in (2, 3)))
    yield from wainscot(E, 0, 37.6, 300, ((11.55, 16.45), COUNTER, (24.55, 29.45)))
    foot = solid("hall.shutter")[2]
    yield from wainscot(W, 0, foot, 310, ((11.55, 16.45),))
    p = Round(330)
    E.flat(p, 37.6, 42, 0, 6.5, TILE2, CARD)                     # under the gallery
    tiles(p, W, 30.0, 41.7)
    W.box(p, 30.0, 41.7, 0, 0.48, 0, 0.07, PETROL, CARD, "fu")
    W.flat(p, 30.0, 42, 4.6, 6.5, WALNUT, WOOD, 0.01)
    tiles(p, W, foot, 30.0)                                       # up the stairs
    W.box(p, foot, 30.0, 4.6, 5.4, 0, 0.12, PETROL, CARD, "fud")
    yield p


# =================================================================================================================================
# The north wall: pigeonholes, a clock, an organ of mailing tubes
# =================================================================================================================================
COL, ROW = 2.875, 2.15


def hole_at(c, r):
    return -23 + COL * (c + 0.5), ROW * r


def rooms():
    """The inside of every pigeonhole, a department to every colour."""
    inner = (("#1f6066", "#2f7f80", "#195058"), ("#5a2d52", "#7a3f62", "#472444"), ("#8c5a1e", "#a8752c", "#6f4a20"), ("#27356a", "#3a4c86", "#1d2850"))
    for c in range(16):
        p = Round(420 + c)
        q = p.rng
        for r in range(6):
            x, z = hole_at(c, r)
            w, h0, h1 = 2.36, 0.34, 2.02
            col = q.choice(inner[c // 4])
            x0, x1, z0, z1 = x - w / 2 - 0.02, x + w / 2 + 0.02, z + h0, z + h1 + 0.02
            V = {(a, b, d): p.bm.verts.new((X, y, Z)) for a, X in ((0, x0), (1, x1)) for b, Z in ((0, z0), (1, z1)) for d, y in ((0, 41.95), (1, 42.86))}
            for vs, cc, mat, ax in ((((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), col, CARD, "xz"), (((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), shade(col, 0.85), CARD, "yz"), (((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)), shade(col, 0.85), CARD, "yz"),
                                    (((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), "#c79058", WOOD, "xy"), (((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)), shade(col, 0.7), CARD, "xy")):
                f = p.bm.faces.new([V[k] for k in vs])
                f.normal_update()
                if f.normal.dot(Vector((x, 42.2, (z0 + z1) / 2)) - f.calc_center_median()) < 0:
                    f.normal_flip()
                p._paint((f,), cc, mat, 1.0, ax)
        yield p


def pigeonholes():
    for c in range(16):
        p = Round(400 + c)
        q = p.rng
        for r in range(6):
            x, z = hole_at(c, r)
            w, h0, h1 = 2.36, 0.34, 2.02
            o = [(x - w / 2, z + h0), (x + w / 2, z + h0)] + [(x + a, z + b) for a, b in ((w / 2, h1 - 0.62), (w / 2 - 0.10, h1 - 0.26), (w / 2 - 0.36, h1 - 0.04), (w / 2 - 0.72, h1), (-w / 2 + 0.72, h1), (-w / 2 + 0.36, h1 - 0.04), (-w / 2 + 0.10, h1 - 0.26), (-w / 2, h1 - 0.62))]
            m = p.mark()
            p.sheet(rect(COL, ROW, x, z), shade(OAK, q.uniform(0.9, 1.08)), t=0.10, mat=WOOD, holes=[o], bevel=0.03, scale=0.8)
            p.group(m).move(0, 41.9, 0)
        yield p
    for r in range(7):                                          # shelves, their flutes towards you
        p = Round(430 + r)
        z = ROW * r
        for c in range(0, 16, 4):
            a, b = -23 + COL * c, -23 + COL * (c + 4)
            block(p, a + 0.02, b - 0.02, 41.80, 41.9, z + (0.02 if r else 0.0), z + 0.32, KRAFT, CARD, "stb", cut="s", top="#d9ac6c")
        yield p
    p = Round(440)
    for c in range(17):
        x = -23 + COL * c
        block(p, x - 0.13, x + 0.13, 41.83, 41.9, 0, 12.9, WALNUT, WOOD, "sew")
    yield p


def busy(c, r):
    """What lives in this hole, or None if only letters do. Nothing may roll out of a hole somebody lives in."""
    return CURIOS.get((c, r))


# (column, row): row 1 is at eye level on the floor, row 4 on the gallery
CURIOS = {(1, 1): "bottle", (4, 1): "house", (7, 1): "cactus", (10, 1): "eyes", (13, 1): "clock", (14, 0): "boots", (2, 0): "ball",
          (1, 4): "fish", (3, 4): "bear", (6, 4): "plane", (9, 4): "globe", (11, 4): "eyes2", (13, 4): "horn", (5, 3): "nest", (12, 5): "nest", (8, 5): "ladder", (0, 5): "umbrella"}


def hole_life():
    """Labels, letters, and what else has been waiting here."""
    r = random.Random(21)
    order = list(range(29))
    for c in range(16):
        p = Round(480 + c)
        for row in range(6):
            x, z = hole_at(c, row)
            f = z + 0.34                                        # the board everything stands on
            u = x + r.uniform(-0.1, 0.1)
            m = p.mark()
            p.sheet(rect(1.16, 0.30, u, z + 0.02), BRASS, t=0.02, mat=TIN, bevel=0.006).move(0, 41.780, 0)
            p.printed("hole_%02d" % LABEL.get((c, row), (c * 11 + row * 7) % 29), u, z + 0.17, 0.245, 41.764, 0)
            what = busy(c, row)
            if what:
                curio(p, what, x, f, r)
                continue
            # one side stays free: there letters roll out
            s_ = r.choice((-1, 1))
            k = r.random()
            if k < 0.55:
                letter_pile(p, x + s_ * r.uniform(0.55, 0.72), 42.42, f, 0.78, 0.55, r.randint(3, 11), r, 0.0)
            if 0.35 < k < 0.8:                                   # leaning against the side
                nm = r.choice(("env_a", "env_b", "env_c", "env_d", "env_e"))
                a = Vector((x - s_ * 0.80, 42.60, f + 0.36))
                stick_print(p, nm, a + Vector((0, -0.012, 0)), (1, 0, 0.12 * s_), (-0.12 * s_, 0.25, 1), 0.60)
                quad(p, a + Vector((-0.42, 0.09, 0.30)), a + Vector((0.42, 0.09, 0.30)), a + Vector((0.42, -0.06, -0.30)), a + Vector((-0.42, -0.06, -0.30)), CREAM, PAPER, (0, -1, 0))
            if k > 0.7:
                w = r.uniform(0.5, 0.8)
                q = r.uniform(0.35, 0.6)
                parcel(p, x + s_ * 0.55, 42.45, f, w, 0.5, q, shade(KRAFT, r.uniform(0.9, 1.15)), r.uniform(-14, 14), labels=(("s", r.choice(("stamp_moon", "barcode", "env_d")), 0.2, 0.1, q * 0.5, 4),))
        yield p


LABEL = {(1, 1): 6, (4, 1): 11, (7, 1): 27, (10, 1): 26, (13, 1): 13, (1, 4): 6, (3, 4): 7, (6, 4): 19, (9, 4): 12, (11, 4): 20, (13, 4): 24, (5, 3): 20, (12, 5): 21, (4, 4): 22, (4, 2): 23, (8, 4): 3, (10, 4): 4, (2, 4): 2, (14, 4): 25, (15, 4): 28, (7, 4): 15, (12, 4): 14, (5, 4): 8, (0, 4): 0}


def curio(p, what, x, z, r):
    y = 42.42
    if what == "bottle":                                        # a letter in a bottle: arrived, unopened
        m = p.mark()
        lathe(p, [(0.30, 0, "#5fb59a", GLASS), (0.32, 0.05, "#5fb59a", GLASS), (0.32, 0.72, "#5fb59a", GLASS), (0.13, 0.98, "#5fb59a", GLASS), (0.12, 1.22, "#5fb59a", GLASS), (0.0, 1.22)], 14)
        p.tube(0.10, 0.16, "#a5713f", 8, mat=CORK).move(0, 0, 1.18)
        wrapped(p, "env_e", 0, 0, 0.42, 0.325, 0.36, -90, on=CREAM)
        p.group(m).turn(12, "X").move(x + 0.1, y, z)
        quad(p, (x - 1.1, 42.05, z + 0.01), (x + 1.1, 42.05, z + 0.01), (x + 1.1, 42.85, z + 0.01), (x - 1.1, 42.85, z + 0.01), "#d8c08a", CORK, UPW)
    elif what == "house":                                       # the address was found. The house was lost
        p.box(1.05, 0.62, 0.72, "#c9566f", CARD).move(x, y, z)
        for s_ in (-1, 1):
            quad(p, (x + s_ * 0.66, y - 0.40, z + 0.64), (x + s_ * 0.66, y + 0.40, z + 0.64), (x, y + 0.40, z + 1.18), (x, y - 0.40, z + 1.18), TEAL, CARD, (s_, 0, 1))
        p.poly([(x - 0.52, y - 0.31, z + 0.72), (x + 0.52, y - 0.31, z + 0.72), (x, y - 0.31, z + 1.14)], "#c9566f", CARD)
        for u in (-0.27, 0.27):
            p.sheet(rect(0.34, 0.36, x + u, z + 0.26), CREAM, t=0, mat=PAPER).move(0, y - 0.318, 0)
            k = r.randint(0, 40)
            p.panel(0.26, 0.28, WINDOW, AMBER, x + u, y - 0.326, z + 0.30, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        p.box(0.14, 0.14, 0.36, KRAFT2, CARD).move(x + 0.30, y + 0.1, z + 0.92)
    elif what == "cactus":
        lathe(p, [(0.22, 0, "#b4603a", PLASTIC), (0.30, 0.30, "#b4603a", PLASTIC), (0.33, 0.30, "#b4603a", PLASTIC), (0.33, 0.38, "#b4603a", PLASTIC), (0.20, 0.40, "#5a4030", CORK), (0.24, 0.62, "#3f8f5a", KNIT), (0.23, 0.95, "#3f8f5a", KNIT), (0.13, 1.14, "#3f8f5a", KNIT), (0.0, 1.18)], 12, crease=60).move(x, y, z)
        worm(p, [(x + 0.2, y, z + 0.66), (x + 0.42, y, z + 0.68), (x + 0.46, y, z + 0.98)], [0.10, 0.10, 0.07], "#3f8f5a", KNIT, 7)
        p.ball(0.08, "#e58e9b", 7, 4, PAPER).move(x, y, z + 1.20)
        p.printed("spikes", x - 0.62, z + 0.30, 0.34, y - 0.1, -8)
    elif what in ("eyes", "eyes2"):                             # do not put your hand in
        quad(p, (x - 1.16, 42.7, z), (x + 1.16, 42.7, z), (x + 1.16, 42.7, z + 1.66), (x - 1.16, 42.7, z + 1.66), "#120e18", PAPER, (0, -1, 0))
        for u, h, rr in ((-0.30, 0.62, 0.20), (0.24, 0.70, 0.26)):
            p.eye(x + u, z + h, rr, 42.62, iris="#f0a02c" if what == "eyes" else "#e8609a", n=16)
        for u in (-0.55, 0.52):
            for k in range(3):
                worm(p, [(x + u + 0.09 * k, 42.30, z + 0.10), (x + u + 0.09 * k, 42.10, z + 0.12), (x + u + 0.085 * k, 42.02, z + 0.02)], [0.05, 0.05, 0.035], "#6a4a7a", KNIT, 6)
    elif what == "clock":
        m = p.mark()
        p.tube(0.42, 0.34, CORAL, 18, mat=PLASTIC, axis="Y", open_=True).move(0, 0.17, 0.52)
        p.sheet(circle(0.40, 18, 0, 0.52), CREAM, t=0, mat=PAPER).move(0, -0.165, 0)
        p.wire([(math.cos(math.tau * i / 18) * 0.41, -0.17, 0.52 + math.sin(math.tau * i / 18) * 0.41) for i in range(18)], 0.035, BRASS, TIN, closed=True, k=5)
        for a, l in ((20, 0.30), (150, 0.20)):
            t = math.radians(a)
            p.poly([(math.cos(t) * l, -0.18, 0.52 + math.sin(t) * l), (-math.sin(t) * 0.02, -0.18, 0.52 + math.cos(t) * 0.02), (math.sin(t) * 0.02, -0.18, 0.52 - math.cos(t) * 0.02)], INK)
        for s_ in (-1, 1):
            p.ball(0.17, BRASS, 10, 5, TIN, z1=0.5).turn(s_ * 28, "Y").move(s_ * 0.24, 0, 0.92)
            p.stick((s_ * 0.2, 0, 0.14), (s_ * 0.32, 0, 0), 0.03, BRASS, 5, TIN)
        p.group(m).turn(-14, "Z").move(x + 0.2, y, z)
    elif what == "boots":                                       # they walked here by themselves
        for u, yaw in ((-0.28, 8), (0.22, -14)):
            m = p.mark()
            ext(p, [(-0.52, 0.0), (-0.54, 0.16), (-0.30, 0.30), (-0.02, 0.36), (0.0, 0.86), (0.30, 0.86), (0.32, 0.0)], -0.15, 0.15, "#5a3426", PLASTIC)
            p.box(0.36, 0.95, 0.07, WIRE, PLASTIC).move(0, -0.10, -0.01)
            p.box(0.34, 0.36, 0.07, "#8a5a3a", KNIT).move(0, 0.15, 0.82)
            p.group(m).turn(yaw, "Z").move(x + u, y, z)
    elif what == "ball":
        p.ball(0.42, CORAL, 14, 10, PLASTIC, stripes=CREAM).move(x + 0.35, y, z + 0.42)
        letter_pile(p, x - 0.55, y, z, 0.7, 0.5, 6, r)
    elif what == "fish":                                        # TO: THE SEA
        lathe(p, [(0.22, 0, "#7fc0cf", GLASS), (0.42, 0.18, "#7fc0cf", GLASS), (0.48, 0.42, "#7fc0cf", GLASS), (0.40, 0.70, "#bfe3ea", GLASS), (0.32, 0.80, "#bfe3ea", GLASS), (0.35, 0.84, "#dff0f2", GLASS)], 16).move(x, y, z)
        lathe(p, [(0.0, 0.62), (0.44, 0.62, "#3f8fa8", PLASTIC)][::-1], 16).move(x, y, z)
        m = p.mark()
        p.sheet([(-0.22, 0), (-0.05, 0.12), (0.14, 0.03), (0.28, 0.13), (0.26, -0.10), (0.14, -0.03), (-0.05, -0.12)][::-1], "#ef8a3c", t=0.04, mat=FOIL, back=True)
        p.eye(-0.10, 0.03, 0.035, -0.01, iris="#17142b", n=8)
        p.group(m).turn(20, "Z").move(x - 0.02, y - 0.50, z + 0.40)
    elif what == "bear":                                        # to: me
        c = "#a5713f"
        p.ball(0.30, c, 12, 8, KNIT).size(1, 0.9, 1.1, about=(0, 0, 0)).move(x, y, z + 0.32)
        p.ball(0.25, c, 12, 8, KNIT).move(x, y - 0.03, z + 0.78)
        p.ball(0.10, shade(c, 1.35), 8, 5, KNIT).move(x, y - 0.24, z + 0.73)
        for s_ in (-1, 1):
            p.ball(0.09, c, 8, 5, KNIT).move(x + s_ * 0.18, y, z + 0.98)
            p.ball(0.12, c, 8, 5, KNIT).move(x + s_ * 0.20, y - 0.28, z + 0.12)
            p.ball(0.09, c, 8, 5, KNIT).move(x + s_ * 0.30, y - 0.10, z + 0.42)
            p.ball(0.028, INK, 6, 4, PLASTIC).move(x + s_ * 0.085, y - 0.255, z + 0.83)
        p.ball(0.035, INK, 6, 4, PLASTIC).move(x, y - 0.335, z + 0.76)
        p.printed("stamp_moon", x + 0.62, z + 0.34, 0.55, 42.55, 8)
    elif what == "plane":                                       # somebody has thrown this from a window, a long time ago
        m = p.mark()
        for s_ in (-1, 1):
            quad(p, (0, -0.62, 0.0), (s_ * 0.46, 0.55, 0.12), (s_ * 0.03, 0.52, 0.02), (s_ * 0.03, 0.52, 0.02), "#f8f5ee", PAPER, UPW)
            quad(p, (0, -0.62, 0.0), (s_ * 0.46, 0.55, 0.12), (s_ * 0.03, 0.52, 0.02), (s_ * 0.03, 0.52, 0.02), "#d9d3c4", PAPER, -UPW)
            quad(p, (0, -0.62, 0.0), (s_ * 0.03, 0.52, 0.02), (0, 0.45, -0.20), (0, 0.45, -0.20), "#efe9da", PAPER, (s_, 0, 0))
            for k in range(3):
                a, b = 0.55 + 0.13 * k, 0.61 + 0.13 * k
                e = lambda t: Vector((s_ * 0.46 * t, -0.62 + 1.17 * t, 0.12 * t + 0.006))
                i_ = lambda t: Vector((s_ * (0.46 * t - 0.07), -0.62 + 1.17 * t, 0.12 * t - 0.012))
                quad(p, i_(a), e(a), e(b), i_(b), (RED_, BLUE_)[k % 2], PAPER, UPW)
        p.group(m).turn(18, "X").turn(-38, "Z").move(x + 0.1, y - 0.05, z + 0.36)
        p.box(0.10, 0.10, 0.22, OAK, WOOD).move(x + 0.12, y, z)
    elif what == "globe":                                       # snow over a town one could mail in one piece
        p.tube(0.42, 0.22, OAK, 14, mat=WOOD, r2=0.36).move(x, y, z)
        p.ball(0.42, "#a9d5e6", 16, 9, GLASS).move(x, y, z + 0.58)
        for u, h, c in ((-0.16, 0.34, TEAL), (0.02, 0.48, CORAL), (0.18, 0.28, MUST)):
            p.box(0.14, 0.05, h, c, PAPER).move(x + u, y - 0.40, z + 0.36)
    elif what == "horn":                                        # music, by weight
        p.box(0.62, 0.56, 0.30, OAK, WOOD).move(x - 0.2, y, z)
        lathe(p, [(0.04, 0, GOLD, TIN), (0.05, 0.35, GOLD, TIN), (0.12, 0.62, GOLD, TIN), (0.36, 0.86, GOLD, TIN), (0.34, 0.86, "#7c1f2c", TIN), (0.0, 0.40)], 14).turn(42, "Y").turn(-20, "Z").move(x - 0.28, y, z + 0.32)
        p.tube(0.26, 0.03, WIRE, 14, mat=PLASTIC).move(x - 0.2, y, z + 0.30)
    elif what == "nest":                                        # a pigeon's idea of a pigeonhole
        for i in range(22):
            a = r.uniform(0, math.tau)
            q = r.uniform(0.30, 0.52)
            b = a + r.uniform(0.7, 1.3)
            p.stick((x + math.cos(a) * q, y - 0.05 + math.sin(a) * q * 0.6, z + r.uniform(0.02, 0.18)), (x + math.cos(b) * q, y - 0.05 + math.sin(b) * q * 0.6, z + r.uniform(0.02, 0.18)), 0.018, r.choice((CREAM, "#c9a062", "#e9d3b0")), 3, PAPER)
        for u in (-0.10, 0.10):
            p.ball(0.09, "#f4efe0", 8, 6, PAPER, squash=1.25).move(x + 0.75 + u, y - 0.12, z + 0.11)
    elif what == "ladder":
        for s_ in (-1, 1):
            bar(p, (x - 0.55 + s_ * 0.16, 42.10, z), (x - 0.20 + s_ * 0.16, 42.80, z + 1.55), 0.06, 0.05, PINE, WOOD, (1, 0, 0))
        for i in range(6):
            t = (i + 0.6) / 6.4
            p.stick((x - 0.55 + 0.35 * t - 0.16, 42.10 + 0.7 * t, z + 1.55 * t), (x - 0.55 + 0.35 * t + 0.16, 42.10 + 0.7 * t, z + 1.55 * t), 0.025, PINE, 5, WOOD)
        letter_pile(p, x + 0.6, y, z, 0.75, 0.5, 16, r)
    elif what == "umbrella":
        p.stick((x - 0.7, 42.15, z), (x + 0.35, 42.72, z + 1.35), 0.03, OAK, 6, WOOD)
        lathe(p, [(0.03, 0.30, PLUM, DENIM), (0.13, 0.70, PLUM, DENIM), (0.10, 1.25, PLUM, DENIM), (0.03, 1.5, PLUM, DENIM)], 9)
        d = (Vector((x + 0.35, 42.72, z + 1.35)) - Vector((x - 0.7, 42.15, z))).normalized()
        q = UPW.rotation_difference(d).to_matrix()
        for v in p.last:
            v.co = q @ v.co + Vector((x - 0.7, 42.15, z))


def north_top():
    """Above the pigeonholes."""
    p = Round(450)
    out = [(-23, 12.9), (23, 12.9)] + [(23 - 46 * i / 16, vault(23 - 46 * i / 16)) for i in range(17)]
    p.sheet(out, WALNUT, t=0, mat=WOOD, turned=True, scale=0.6).move(0, 42.0, 0)
    block(p, -23, 23, 41.2, 42, 12.95, 14.55, PETROL, CARD, "stb", top="#2f6a74")
    for i in range(8):
        a, b = FACET[i], FACET[i + 1]
        block(p, a + 0.03, b - 0.03, 40.95, 42, 14.55, 14.85, KRAFT, CARD, "stb", cut="s")
        block(p, a + 0.03, b - 0.03, 41.05, 42, 12.80, 13.0, BRASS, TIN, "sb")
    for x, nm in ((-17.25, "lost"), (-7.6, "very_lost"), (7.6, "never_was"), (17.25, "whom")):       # the four departments
        h = 1.42
        w = min(6.6, h * kit.DECALS[nm][4])
        block(p, x - w / 2 - 0.06, x + w / 2 + 0.06, 41.02, 41.2, 13.0, 14.52, BRASS, TIN, "sewtb")
        p.printed(nm, x, 13.76, h, 41.0, 0, TEAL, w=w)
        for s_ in (-1, 1):
            q = Vector((x + s_ * w * 0.3, 40.3, 14.75))
            p.wire([(q.x, 41.0, 14.9), (q.x, 40.6, 15.05), (q.x, 40.3, 14.85)], 0.035, BRASS, TIN, k=5)
            lathe(p, [(0.05, 0.10, TEAL, PLASTIC), (0.20, -0.06, TEAL, PLASTIC), (0.18, -0.06, CREAM, PLASTIC), (0.0, 0.05)][::-1], 10).turn(-38, "X").move(*q)
            p.bulb(q.x, q.z - 0.07, 0.07, AMBER, q.y + 0.05, 5)
    yield p
    yield organ()
    yield clock()


def organ():
    p = Round(460)
    r = p.rng
    for s in (-1, 1):
        for i in range(10):
            x = s * (4.7 + 1.12 * i)
            h = (4.6, 5.4, 5.9, 5.6, 4.9, 4.2, 3.6, 3.1, 2.7, 2.4)[i]
            rr = (0.44, 0.46, 0.46, 0.44, 0.42, 0.40, 0.38, 0.36, 0.34, 0.32)[i]
            col, mat = ((BRASS, TIN), (KRAFT, CARD), ("#9fb0b8", TIN), (KRAFT, CARD))[(i + (s > 0)) % 4]
            y = 41.35
            z = 14.85
            h = min(h, vault(x) - 0.9 - z)
            p.tube(rr * 0.45, 0.7, col, 12, r2=rr, mat=mat, open_=True).move(x, y, z)
            soft(p)
            p.tube(rr, h - 0.7, col, 12, mat=mat, lid=shade(col, 0.4)).move(x, y, z + 0.7)
            soft(p)
            p.tube(rr * 1.12, 0.28, WHITE if mat == CARD else shade(col, 0.7), 12, mat=PLASTIC if mat == CARD else TIN, lid=shade(col, 0.4)).move(x, y, z + h - 0.02)
            soft(p)
            p.sheet([(-rr * 0.55, 0), (rr * 0.55, 0), (rr * 0.40, 0.34), (-rr * 0.40, 0.34)], "#1c141c", t=0, mat=PAPER).move(x, y - rr * 0.985, z + 0.78)          # its mouth
            p.box(rr * 1.2, 0.10, 0.06, shade(col, 1.2), mat).move(x, y - rr * 0.99, z + 0.72)
    return p


def clock():
    p = Round(470)
    x, y, z = CLOCK
    m = p.mark()
    p.sheet(circle(3.95, 40, 0, 0), WALNUT, t=0.2, mat=WOOD, bevel=0.08).move(0, 0.30, 0)
    p.sheet(circle(3.35, 40, 0, 0), "#f1e4c4", t=0.1, mat=PAPER, bevel=0.03).move(0, 0.18, 0)
    p.wire([(math.cos(math.tau * i / 40) * 3.5, 0.1, math.sin(math.tau * i / 40) * 3.5) for i in range(40)], 0.22, BRASS, TIN, closed=True, k=8)
    p.neon([(math.cos(math.tau * i / 48) * 3.82, math.sin(math.tau * i / 48) * 3.82) for i in range(48)], AMBER, r=0.07, y=0.0, closed=True, glow=8)
    calm(p)
    for i in range(12):
        a = math.tau * i / 12
        l = 0.42 if i % 3 else 0.0
        if l:
            q = p.mark()
            p.sheet(rect(0.16, l, 0, 2.55), INK, t=0, mat=PAPER)
            p.group(q).turn(math.degrees(a), "Y").move(0, 0.16, 0)
    for body, u, v, size in (("SOON", 0, 2.02, 0.86), ("LATE", 2.12, -0.30, 0.78), ("TOO LATE", 0, -2.62, 0.78), ("EARLY", -2.02, -0.30, 0.78)):
        p.text(body, size, "#3a2430", 0, "Shrikhand-Regular", u, 0.165, v, res=1)
    p.sheet(circle(0.62, 20), "#e6cf98", t=0, mat=PAPER).move(0, 0.17, 0)
    p.group(m).move(x, y, z)
    return p


# =================================================================================================================================
# The machines: belts, stampers, bridges
# =================================================================================================================================
def turn_grain(p):
    """The material of what was added last runs the other way."""
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            u = l[p.uv].uv
            l[p.uv].uv = (u.y, u.x)
    return p


def hazard(p, W_, u0, u1, z, h, d, step=0.34, dark=WIRE, light=WARN):
    """Yellow and black, for those who have to be told."""
    if light:
        W_.flat(p, u0, u1, z, z + h, light, PAPER, d)
    n = max(1, round((u1 - u0) / (2 * step)))
    w = (u1 - u0) / (2 * n)
    k = h * 0.5
    c = lambda v: max(u0, min(u1, v))
    for i in range(-1 - int(k / w / 2), n + 1 + int(k / w / 2)):
        a = u0 + (2 * i + 0.5) * w
        if a + w + k <= u0 or a - k >= u1:
            continue
        quad(p, W_.at(c(a - k), z, d + 0.012), W_.at(c(a + w - k), z, d + 0.012), W_.at(c(a + w + k), z + h, d + 0.012), W_.at(c(a + k), z + h, d + 0.012), dark, PAPER, W_.n)
    return p


def dial(p, W_, u, z, r, d=0.06, needle=40, face=CREAM, rim=BRASS):
    """A round instrument with an opinion."""
    m = p.mark()
    p.sheet(circle(r, 16), rim, t=0.07, mat=TIN, bevel=0.025)
    p.sheet(circle(r * 0.80, 14), face, t=0, mat=PAPER).move(0, -0.012, 0)
    for i in range(7):
        a = math.radians(-120 + 40 * i)
        q = p.mark()
        p.sheet(rect(r * 0.06, r * 0.18, 0, r * 0.55), INK, t=0, mat=PAPER)
        p.group(q).turn(math.degrees(a), "Y").move(0, -0.02, 0)
    q = p.mark()
    p.sheet([(-r * 0.05, -r * 0.18), (r * 0.05, -r * 0.18), (r * 0.02, r * 0.66), (-r * 0.02, r * 0.66)], CORAL, t=0, mat=PAPER)
    p.group(q).turn(needle, "Y").move(0, -0.03, 0)
    p.group(m)
    return W_.put(p, u, z, d + 0.07)


def lamp_dot(p, W_, u, z, r, color, d=0.06, glow=4.0):
    """A signal lamp in a collar."""
    m = p.mark()
    p.sheet(circle(r * 1.5, 10), WIRE, t=0.05, mat=PLASTIC, bevel=0.015)
    p.ball(r, color, 8, 3, NEON, z1=0.5).turn(90, "X").move(0, -0.045, 0)
    ph = p.rng.uniform(0.0, 0.8)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (ph, 0.5)
    p.halo(0, 0, r * glow, color, -0.12, phase=ph, power=0.8)
    p.group(m)
    return W_.put(p, u, z, d)


def belt(id, seed, stamps=()):
    """The case of a belt from wall to wall. The moving top is laid by the game."""
    x0, x1, y0, y1, _, top = solid(id)
    r = random.Random(seed)
    n = 20
    w = (x1 - x0) / n
    kinds_ = ["plain", "vent", "dials", "oil", "hatch", "vent", "plain", "buttons", "label", "eyes"]
    for side, W_ in enumerate((Wall("x", y0, -1), Wall("x", y1, 1))):
        for i in range(n):
            p = Round(seed + i + 40 * side)
            a, b = x0 + w * i, x0 + w * (i + 1)
            u = (a + b) / 2
            hot = any(abs(u - s) < 2.2 for s in stamps)
            col = shade(TEAL, r.uniform(0.90, 1.10))
            W_.box(p, a, b, 0, 0.16, -0.20, -0.14, WIRE, PLASTIC, "f")
            pressed(p, W_, a, b, 0.16, 1.03, col)
            W_.box(p, a, b, 0.15, 0.16, -0.2, 0.0, PETROL, TIN, "d")
            for z in (0.21, 0.985):
                for uu in (a + 0.09, b - 0.09):
                    stud(p, W_.at(uu, z, 0.0), W_.n, 0.045)
            kind = "warn" if hot else kinds_[(i * 7 + 3 * side + seed) % 10]
            if kind == "warn":
                hazard(p, W_, a + 0.10, b - 0.10, 0.36, 0.44, 0.062)
            elif kind == "vent":
                for k in range(5):
                    q = u + (k - 2) * 0.33
                    W_.box(p, q - 0.10, q + 0.10, 0.34, 0.84, 0.05, 0.11, PETROL, TIN, "fudlr", lit="f")
                    W_.flat(p, q - 0.07, q + 0.07, 0.38, 0.78, "#0f1c24", PLASTIC, 0.118)
            elif kind == "dials":
                dial(p, W_, u - 0.55, 0.60, 0.27, 0.05, r.uniform(-90, 90))
                dial(p, W_, u + 0.12, 0.60, 0.27, 0.05, r.uniform(-90, 90))
                lamp_dot(p, W_, u + 0.72, 0.74, 0.055, CYAN, 0.05)
                lamp_dot(p, W_, u + 0.72, 0.48, 0.055, AMBER, 0.05)
            elif kind == "buttons":
                for k in range(8):
                    q = W_.at(u - 0.60 + 0.40 * (k % 4), 0.45 + 0.30 * (k // 4), 0.05)
                    stud(p, q, W_.n, 0.10, (CORAL, CREAM, MUST, CREAM)[(k * 3 + i) % 4], 10, 0.06, PLASTIC)
            elif kind == "label":
                W_.print(p, "no_riding", u, 0.60, 0.42, 0.07)
            elif kind == "oil":
                W_.print(p, "oil", u + 0.5, 0.60, 0.52, 0.07, r.uniform(-12, 12))
            elif kind == "eyes":                                # somebody has to do it
                W_.box(p, u - 0.60, u + 0.60, 0.36, 0.86, 0.05, 0.08, BRASS, TIN, "fudlr", lit="f")
                W_.flat(p, u - 0.52, u + 0.52, 0.42, 0.80, "#120e18", PAPER, 0.085)
                for k, rr in ((-0.20, 0.13), (0.17, 0.15)):
                    m = p.mark()
                    p.eye(0, 0, rr, 0.0, iris=("#ffb23a", "#5fd0c0")[i % 2], n=14)
                    p.group(m)
                    W_.put(p, u + k, 0.61, 0.07)
            elif kind == "hatch":
                W_.box(p, u - 0.62, u + 0.62, 0.32, 0.88, 0.05, 0.09, shade(MUST, 0.95), TIN, "fudlr", lit="f")
                W_.box(p, u + 0.36, u + 0.44, 0.48, 0.72, 0.09, 0.15, WIRE, PLASTIC, "fudlr", lit="f")
                for z in (0.42, 0.78):
                    W_.box(p, u - 0.70, u - 0.56, z - 0.05, z + 0.05, 0.09, 0.12, BRASS, TIN, "fudlr", lit="f")
            yield p
        p = Round(seed + 90 + side)
        ya, yb = (y0, y0 + 0.12) if side == 0 else (y1 - 0.12, y1)
        for i in range(8):
            a, b = x0 + (x1 - x0) * i / 8, x0 + (x1 - x0) * (i + 1) / 8
            block(p, a + 0.01, b - 0.01, ya - (0.05 if side == 0 else 0), yb + (0.05 if side else 0), 1.03, 1.12, BRASS, TIN, "nst", lit="t")
        q = [W_.at(x0 + 0.4, 0.09, -0.10), W_.at(x1 - 0.4, 0.09, -0.10)]
        for i in range(6):
            a, b = q[0].lerp(q[1], i / 6 + 0.006), q[0].lerp(q[1], (i + 1) / 6 - 0.006)
            p.neon([a, b], CYAN, r=0.032, glow=9, clips=False)
            calm(p)
        yield p
    p = Round(seed + 99)                                        # the bed below the slats: one narrow strip of it is enough to know how dark it is
    V = [[p.bm.verts.new((x, y, 0.985)) for x in (x0 - 0.95, x1 + 0.95)] for y in (y0 + 0.12, y0 + 0.40, y1 - 0.12)]
    for k in (0, 1):
        f = p.bm.faces.new((V[k][0], V[k][1], V[k + 1][1], V[k + 1][0]))
        p._paint((f,), "#17131c", PLASTIC, edge=k == 1)
    yield p


def portal(W_, u0, u1, seed, zt=4.0, deep=0.95, name=None, hood=0.96):
    """Where a belt goes through a wall: a hood of tin with a dark mouth."""
    p = Round(seed)
    s = 0.12
    for a, b, to in (((u0, 0), (u0, 1), 1), ((u1, 0), (u1, 1), -1)):
        quad(p, W_.at(a[0], 0.9, 0), W_.at(a[0], 0.9, -deep), W_.at(a[0], zt, -deep), W_.at(a[0], zt, 0), PETROL, TIN, W_.right * W_.r * to)
    quad(p, W_.at(u0, zt, 0), W_.at(u1, zt, 0), W_.at(u1, zt, -deep), W_.at(u0, zt, -deep), PETROL, TIN, (0, 0, -1))
    W_.flat(p, u0, u1, 0.9, zt, "#120f18", PLASTIC, -deep)
    W_.box(p, u0 - 0.45, u0 - 0.02, 0.0, zt + 0.02, 0, 0.18, TEAL, TIN, "fulr")
    W_.box(p, u1 + 0.02, u1 + 0.45, 0.0, zt + 0.02, 0, 0.18, TEAL, TIN, "fulr")
    hazard(p, W_, u0 - 0.42, u0 - 0.05, 1.2, 1.5, 0.19, 0.2)
    hazard(p, W_, u1 + 0.05, u1 + 0.42, 1.2, 1.5, 0.19, 0.2)
    W_.box(p, u0 - 0.6, u1 + 0.6, zt + 0.02, zt + 0.02 + hood, 0, 0.55, TEAL, TIN, "fudlr")
    W_.box(p, u0 - 0.7, u1 + 0.7, zt + 0.02 + hood, zt + 0.20 + hood, 0, 0.68, KRAFT, CARD, "fudlr", cut="flr")
    for u in (u0 - 0.24, u1 + 0.24):
        for z in (0.5, zt - 0.5):
            stud(p, W_.at(u, z, 0.18), W_.n, 0.09)
    lamp_dot(p, W_, (u0 + u1) / 2 - 1.75, zt + 0.02 + hood / 2, 0.13, AMBER, 0.55, 5)
    lamp_dot(p, W_, (u0 + u1) / 2 + 1.75, zt + 0.02 + hood / 2, 0.13, AMBER, 0.55, 5)
    if name:
        W_.print(p, name, (u0 + u1) / 2, zt + 0.02 + hood / 2, hood * 0.62, 0.572)
    return p


def stamper_frame(k):
    """Four legs over the belt and a house on top, out of which it comes."""
    x, y, _, _ = mark_at("hall.stamper_%d" % k)
    p = Round(700 + k)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx, ly = x + sx * 1.96, y + sy * 2.28
            block(p, lx - 0.24, lx + 0.24, ly - 0.22, ly + 0.22, 0, 0.30, WIRE, TIN, "nsewt")
            block(p, lx - 0.15, lx + 0.15, ly - 0.15, ly + 0.15, 0.30, 8.9, TEAL, CARD, "nsew", side=shade(TEAL, 0.86))
            L = Wall("x", ly + sy * 0.15, sy)
            hazard(p, L, lx - 0.15, lx + 0.15, 1.25, 1.35, 0.012, 0.15)
            for z in (3.3, 6.1):
                block(p, lx - 0.19, lx + 0.19, ly - 0.19, ly + 0.19, z, z + 0.22, BRASS, TIN, "nsewtb", lit="ns")
            for s_ in (-1, 1):                                   # brackets where it meets the house
                bar(p, (lx + s_ * 0.12 if s_ == -sx else lx, ly, 7.55), (lx + s_ * 0.95 if s_ == -sx else lx, ly, 8.78), 0.13, 0.20, PINE, WOOD, (0, 1, 0)) if s_ == -sx else None
    yield p
    p = Round(710 + k)
    # the ring beam at nine metres and the house
    for s_ in (-1, 1):
        yy = y + s_ * 2.28
        block(p, x - 2.5, x + 2.5, yy - 0.26, yy + 0.26, 8.75, 9.4, KRAFT, CARD, "nsewtb", cut="nsew", layers=2)
        xx = x + s_ * 1.96
        block(p, xx - 0.22, xx + 0.22, y - 2.02, y + 2.02, 8.75, 9.4, OAK, WOOD, "ewtb")
    for W_ in (Wall("x", y - 2.36, -1), Wall("x", y + 2.36, 1)):
        W_.box(p, x - 2.2, x + 2.2, 9.4, 12.0, -0.12, 0.0, TEAL, CARD, "flr")
        for a_ in (x - 2.2, x + 2.08):
            W_.box(p, a_, a_ + 0.12, 9.4, 12.0, 0.0, 0.05, BRASS, TIN, "flr", lit="f")
        # its number, and lamps that beat with the music
        m = p.mark()
        p.text(("I", "II", "III")[k], 1.75, CREAM, 0.10, "Bungee-Regular", 0, 0, -0.62, res=1)
        p.group(m)
        W_.put(p, x, 10.72, 0.05)
        for u in (x - 1.55, x + 1.55):
            m = p.mark()
            p.sheet(circle(0.36, 16), WIRE, t=0.08, mat=TIN, bevel=0.025)
            p.sheet(circle(0.27, 14), "#ff7a2c", t=0, mat=PULSE).move(0, -0.012, 0)
            for f in {f for v in p.last for f in v.link_faces}:
                for l in f.loops:
                    l[p.aux].uv = (0.137, 0.5)
            p.halo(0, 0, 0.8, "#ff7a2c", -0.10, power=0.35, phase=0.137)
            p.group(m)
            W_.put(p, u, 10.70, 0.08)
    for W_ in (Wall("y", x - 2.2, -1), Wall("y", x + 2.2, 1)):
        W_.box(p, y - 2.26, y + 2.26, 9.4, 12.0, -0.12, 0.0, shade(TEAL, 0.9), CARD, "f")
    block(p, x - 2.45, x + 2.45, y - 2.62, y + 2.62, 12.0, 12.35, KRAFT, CARD, "nsewtb", cut="nsew")
    lathe(p, [(0.75, 12.35, shade(BRASS, 0.7), TIN), (0.75, 12.55, shade(BRASS, 0.7), TIN), (0.52, 12.62, BRASS, TIN), (0.46, 13.25, BRASS, TIN), (0.52, 13.3, BRASS, TIN), (0.52, 13.42, BRASS, TIN), (0.24, 13.45)], 16).move(x, y, 0)
    yield p


def bridge(id, seed):
    """A footbridge: steps, a deck, and lamps that say so."""
    x0, x1, y0, y1, z0, z1 = solid(id)
    lo, hi = solid(id + "_up"), solid(id + "_down")
    p = Round(seed)
    steps(p, id + "_up", 6, OAK, "#c08a55")
    p.last = []
    yield p
    p = Round(seed + 1)
    steps(p, id + "_down", 6, OAK, "#c08a55")
    yield p
    p = Round(seed + 2)
    planks(p, x0, x1, y0, y1, z1, "x", 0.6, "#b9824e", t=0.10)
    for x, W_ in ((x0, Wall("y", x0, -1)), (x1, Wall("y", x1, 1))):
        W_.box(p, y0 - 0.02, y1 + 0.02, z0 - 0.12, z1 - 0.05, -0.14, 0.02, KRAFT, CARD, "fbudlr".replace("b", ""), cut="f")
        W_.box(p, y0, y1, z1 - 0.05, z1 + 0.22, -0.12, 0.0, WARN, CARD, "fulr")
        B = Wall("y", x + (0.12 if x == x0 else -0.12), 1 if x == x0 else -1)
        B.box(p, y0, y1, z1 - 0.05, z1 + 0.22, -0.01, 0.0, WARN, CARD, "f")
        hazard(p, W_, y0, y1, z1 - 0.03, 0.22, 0.012, 0.30, light=None)
        hazard(p, B, y0, y1, z1, 0.20, 0.012, 0.30, light=None)
    quad(p, (x0, y0, z0 - 0.02), (x1, y0, z0 - 0.02), (x1, y1, z0 - 0.02), (x0, y1, z0 - 0.02), shade(OAK, 0.6), WOOD, (0, 0, -1))
    for i in range(4):                                          # trestles
        for x in (x0 + 0.3, x1 - 0.3):
            y = (y0 + 0.5, y1 - 0.5)[i % 2]
            if i < 2:
                block(p, x - 0.13, x + 0.13, y - 0.13, y + 0.13, 0, z0, WALNUT, WOOD, "nsew")
    yield p
    p = Round(seed + 3)
    for x in (x0 + 0.06, x1 - 0.06):
        for y in (lo[2] + 0.1, y0 + 0.1, y1 - 0.1, hi[3] - 0.1):
            z = 0.0 if y in (lo[2] + 0.1, hi[3] - 0.1) else z1
            post_lamp(p, x, y, z, 1.75)
    yield p


def post_lamp(p, x, y, z, h, color=AMBER):
    m = p.mark()
    p.tube(0.075, h, BRASS, 8, mat=TIN, open_=True)
    soft(p)
    p.tube(0.13, 0.12, shade(BRASS, 0.7), 8, mat=TIN).move(0, 0, 0)
    p.tube(0.15, 0.10, WIRE, 8, mat=PLASTIC).move(0, 0, h)
    p.group(m).move(x, y, z)
    p.bulb(x, z + h + 0.24, 0.17, color, y, 4.5)
    return p


def reel_column(i):
    """Thread reels, eight on top of each other. Somebody was going to mend something."""
    x0, x1, y0, y1, _, _ = solid("hall.column_%d" % i)
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    cols = ("#2f8f93", "#d29a36", "#b4506a", "#e6cfa0", "#5a4a8c", "#c9683f", "#4f9a6a", "#8c3a52")
    p = Round(800 + i)
    h = 2.55
    top = vault(x) - 0.3
    k = 0
    z = 0.0
    while z < top - 0.4:
        e = min(z + h, top)
        c = shade(cols[(k * 3 + i * 5) % 8], p.rng.uniform(0.92, 1.06))
        w = shade(PINE, p.rng.uniform(0.9, 1.08))
        lathe(p, [(0.95, z, w, WOOD), (0.95, z + 0.20, w, WOOD), (0.88, z + 0.28, c, CARD), (0.91, (z + e) / 2, c, CARD), (0.88, e - 0.28, w, WOOD), (0.95, e - 0.20, w, WOOD), (0.95, e - 0.01, w, WOOD)], 18)
        for f in {f for v in p.last for f in v.link_faces}:       # thread is wound, not stood up
            if round(f.loops[0][p.col][3] * 32) == CARD:
                for l in f.loops:
                    u = l[p.uv].uv
                    l[p.uv].uv = (u.y * 1.4, u.x * 1.4)
        p.last = []
        z = e
        k += 1
    p.move(0, 0, 0)
    for v in p.bm.verts:
        v.co += Vector((x, y, 0))
    block(p, x - 1.25, x + 1.25, y - 1.25, y + 1.25, top - 0.02, top + 0.5, KRAFT, CARD, "nsewb", cut="nsew")
    a = math.radians((-60, 200, 20, 230)[i])                     # a needle, and the end of the thread
    o = Vector((math.cos(a), math.sin(a), 0))
    t = Vector((-o.y, o.x, 0))
    z0 = (4.1, 6.6, 6.7, 4.1)[i]
    A, B = Vector((x, y, z0)) + o * 0.93 - t * 1.25 - UPW * 0.75, Vector((x, y, z0)) + o * 0.93 + t * 1.45 + UPW * 0.95
    p.stick(A, B, 0.012, "#d6dbe2", 7, TIN, r2=0.055)
    d = (B - A).normalized()
    p.wire([B, B + d * 0.14 + o * 0.05, B + d * 0.34, B + d * 0.14 - o * 0.05, B], 0.03, "#d6dbe2", TIN, k=5)
    c = cols[(1 * 3 + i * 5) % 8]
    q = B + d * 0.2
    p.wire([q, q + Vector((0.05, 0, -0.5)), q + Vector((-0.05, 0.05, -1.6)), Vector((q.x + 0.1, q.y, 0.9)), Vector((q.x + 0.25, q.y - 0.1, 0.03)), Vector((q.x + 0.7, q.y - 0.3, 0.03)), Vector((q.x + 0.8, q.y - 0.7, 0.03))], 0.035, c, KNIT, k=5)
    return p


# =================================================================================================================================
# Stairs and gallery
# =================================================================================================================================
_s = solid("hall.stairs")
STAIR = (_s[2], _s[3])                                         # from its foot to the gallery


def stairs():
    """Up to the gallery. Below the steps: drawers, for what falls out of letters."""
    y0, y1, n = STAIR[0], STAIR[1], 21
    p = Round(900)
    for i in range(n):
        a, z0, z1 = y0 + (y1 - y0) * i / n, F1 * i / n, F1 * (i + 1) / n
        b = y0 + (y1 - y0) * (i + 1) / n
        flute(p, (-23, a, z0 - 0.02), (-19.4, a, z0 - 0.02), (-19.4, a, z1 - 0.05), (-23, a, z1 - 0.05), 1, (0, -1, 0))
        block(p, -23, -19.4, a - 0.07, b, z1 - 0.06, z1, "#c08a55", WOOD, "st", top=shade("#c08a55", p.rng.uniform(0.92, 1.08)), lit="t")
        block(p, -22.6, -19.8, a + 0.02, b - 0.10, z1, z1 + 0.012, shade(SHAWL, p.rng.uniform(0.92, 1.06)), KNIT, "st", top=shade(SHAWL, p.rng.uniform(0.92, 1.06)), lit="t", scale=1.6)
    yield p
    x = -19.1
    R = Wall("y", x, 1)
    top = lambda y: 1.2 + F1 * (y - y0) / (y1 - y0)
    p = Round(901)
    # the board everything is let into, with a tunnel for the belt
    out = [(y0, 0), (24.7, 0), (24.7, 2.95), (29.3, 2.95), (29.3, 0), (y1, 0), (y1, top(y1)), (y0, top(y0))]
    p.sheet(out, WALNUT, t=0, mat=WOOD, scale=0.7).face(R.yaw, x, 0, 0)
    quad(p, (-19.4, y0, 0.0), (-19.4, y1, 6.9), (-19.4, y1, top(y1)), (-19.4, y0, top(y0)), OAK, WOOD, (-1, 0, 0))
    a, b = Vector((-19.25, y0 - 0.12, top(y0) + 0.05)), Vector((-19.25, y1 + 0.05, top(y1) + 0.05))
    bar(p, a, b, 0.52, 0.16, "#c08a55", WOOD, ends=True)
    block(p, -19.60, -18.92, y0 - 0.30, y0 + 0.02, 0, 1.75, OAK, WOOD, "nsewt")
    p.ball(0.3, BRASS, 12, 8, TIN).move(-19.25, y0 - 0.14, 2.0)
    yield p
    # the drawers
    r = random.Random(5)
    z = 0.18
    row = 0
    k = 0
    while z < 8.0:
        p = Round(902 + row)
        h = (0.62, 0.62, 0.86, 0.62, 0.74)[row % 5]
        y = y0 + 0.12
        while y < y1 - 0.2:
            w = r.choice((0.9, 1.25, 1.25, 1.7))
            e = min(y + w, y1 - 0.12)
            if e - y > 0.5 and top(y) - 0.28 > z + h and not (e > 24.0 and y < 30.0 and z < 4.0):
                drawer(p, R, y, e, z, z + h, r, k)
                k += 1
            y = e + 0.07
        z += h + 0.07
        row += 1
        yield p
    p = Round(924)                                              # the cupboard under the stairs
    B = Wall("x", y1, 1)
    B.flat(p, -23, -19.1, 0, 6.5, WALNUT, WOOD, 0.0, 0.7)
    for u in (-22.9, -21.95, -19.75, -19.2):
        B.box(p, u - 0.07, u + 0.07, 0, 6.45, 0, 0.07, OAK, WOOD, "flr", lit="f")
    B.box(p, -21.85, -19.85, 0, 3.0, 0, 0.09, OAK, WOOD, "fulr")
    B.box(p, -21.68, -20.02, 0.05, 2.84, 0.09, 0.14, TEAL, WOOD, "f")
    for z0, z1 in ((0.25, 1.15), (1.35, 2.65)):
        B.box(p, -21.5, -20.2, z0, z1, 0.14, 0.17, shade(TEAL, 1.12), WOOD, "fudlr", lit="f")
    B.flat(p, -21.66, -20.04, 0.0, 0.05, "#ffb347", NEON, 0.10)     # somebody has left the light on
    calm_faces(p)
    stud(p, B.at(-20.28, 1.25, 0.14), B.n, 0.08, BRASS, 10, 0.10)
    m = p.mark()
    p.sheet(rect(1.12, 0.34, 0, -0.17), CREAM, t=0.02, mat=PAPER, bevel=0.004)
    p.text("BROOMS (TIRED)", 0.20, INK, 0, "SpecialElite-Regular", 0, -0.008, -0.07, res=0)
    p.group(m)
    B.put(p, -20.85, 2.02, 0.19)
    yield p
    p = Round(925)                                              # bulbs up the wall, for whoever climbs
    for i in range(6):
        y = y0 + 0.9 + i * 1.65
        z = F1 * (y - y0) / (y1 - y0) + 3.3
        W.box(p, y - 0.14, y + 0.14, z - 0.2, z + 0.2, 0, 0.06, BRASS, TIN, "fudlr", lit="f")
        q = W.at(y, z, 0.2)
        p.stick(W.at(y, z, 0.05), q, 0.03, WIRE, 5, PLASTIC)
        p.bulb(q.x + 0.05, q.z, 0.12, AMBER, q.y, 5)
    yield p


def drawer(p, W_, a, b, z0, z1, r, k=0):
    c = shade(r.choice(("#a56c44", "#935c3a", "#b07a4a", "#a56c44", TEAL, MUST)), r.uniform(0.92, 1.08))
    d = r.choice((0.05, 0.05, 0.05, 0.07, 0.16)) if z0 < 3.0 else r.choice((0.05, 0.07, 0.3))
    W_.box(p, a, b, z0, z1, 0.0, d, c, WOOD, "fudlr", lit="f")
    u, z = (a + b) / 2, (z0 + z1) / 2
    W_.print(p, "drawer_%d" % (k % 8), u, z + 0.11, 0.20, d + 0.018)
    stud(p, W_.at(u, z - 0.13, d), W_.n, 0.065, BRASS, 8, 0.07)


UNDER = [(-20.125 + 5.75 * i, 39.9) for i in range(8)] + [(-21.0, 33.6)]


def gallery():
    """A floor of tin along the pigeonholes, six and a half metres up."""
    w0, w1, v0, v1, _, z = solid("hall.gallery_w")
    x0, x1, y0, y1, _, _ = solid("hall.gallery_n")
    k = 0
    for i in range(16):                                          # north: a plate, a grating, a plate
        a = -23 + COL * i
        p = Round(950 + i)
        r = p.rng
        lo = y0
        block(p, a + 0.02, a + COL - 0.02, 38.7, 41.0, z - 0.06, z, shade("#7f929a", r.uniform(0.92, 1.08)), BUBBLE, "t", top=shade("#7f929a", r.uniform(0.92, 1.08)), scale=1.6)
        for y in (y0 + 0.02, 41.02):
            for j in range(7):
                q = y + 0.15 * j
                if q + 0.1 < 42.0:
                    block(p, a, a + COL, q + 0.02, q + 0.10, z - 0.10, z, "#8b98a0", TIN, "tns", lit="t")
        for q in (a + 0.05, a + COL / 2):
            block(p, q - 0.05, q + 0.05, y0, y1, z - 0.32, z - 0.10, PETROL, TIN, "ewb", lit="ew")
        yield p
    p = Round(970)
    for i in range(6):                                           # west
        a, b = 30.0 + 7.6 * i / 6, 30.0 + 7.6 * (i + 1) / 6
        block(p, -23, -19, a + 0.02, b - 0.02, z - 0.06, z, "#7f929a", BUBBLE, "t", top=shade("#7f929a", p.rng.uniform(0.92, 1.08)), scale=1.6)
    for y in (30.1, 32.6, 35.1, 37.5):
        block(p, -23, -19, y - 0.08, y + 0.08, z - 0.5, z - 0.08, PETROL, TIN, "nsb")
    yield p
    G = Wall("x", y0, -1)
    H = Wall("y", w1, 1)
    p = Round(971)
    for W_, u0, u1, n in ((G, -19.0, 23.0, 6), (H, 30.0, 37.6, 1)):
        for i in range(n):
            a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            W_.box(p, a, b, z - 0.55, z - 0.05, -0.10, 0.10, KRAFT, CARD, "fud", cut="f")
            W_.box(p, a, b, z - 0.05, z + 0.06, -0.10, 0.14, BRASS, TIN, "fud", lit="u")
    yield p
    p = Round(972)
    for x, y in UNDER:
        p.tube(0.16, 0.10, WIRE, 10, mat=TIN).move(x, y, z - 0.62)
        p.bulb(x, z - 0.70, 0.12, AMBER, y, 6)
        for i in range(4):
            a = math.tau * i / 4 + 0.4
            p.wire([(x + math.cos(a) * 0.15, y + math.sin(a) * 0.15, z - 0.60), (x + math.cos(a) * 0.17, y + math.sin(a) * 0.17, z - 0.76), (x, y, z - 0.88)], 0.014, STEEL, TIN, k=4)
    yield p
    yield from railing(G, -19.0, 23.0, z, 20, 980)
    yield from railing(H, 30.0, 37.6, z, 4, 990)
    p = Round(996)                                              # a word about the key
    m = p.mark()
    p.sheet(rrect(1.25, 0.60, 0.05, 0, -0.30), BRASS, t=0.04, mat=TIN, bevel=0.012, back=True)
    p.printed("wind", 0, 0, 0.53, -0.016, 0)
    p.group(m).turn(-38, "X").face(0, 0.0, y0 + 0.26, z + 1.42)
    for s in (-0.4, 0.4):
        p.stick((s, y0 + 0.10, z + 1.2), (s, y0 + 0.22, z + 1.36), 0.022, BRASS, 5, TIN)
    yield p
    p = Round(999)
    for i in range(4):
        x = (-10, 0, 10, 20)[i]
        lathe(p, [(0.55, 0, WIRE, TIN), (0.55, 0.12, WIRE, TIN), (0.36, 0.3, TEAL, TIN), (0.34, 5.6, TEAL, TIN), (0.36, 5.6, BRASS, TIN), (0.62, 6.35, BRASS, TIN), (0.62, 6.5, BRASS, TIN)], 14).move(x, 38, 0)
        for y in (-1, 1):
            bar(p, (x + y * 0.2, 38, 5.2), (x + y * 1.4, 38, 6.45), 0.16, 0.2, TEAL, TIN, (0, 1, 0))
    yield p


def railing(W_, u0, u1, z, n, seed):
    """Panels of tin with an envelope cut into each."""
    w = (u1 - u0) / n
    for i in range(n):
        p = Round(seed + i)
        a, b = u0 + w * i, u0 + w * (i + 1)
        u = (a + b) / 2
        c = shade(TEAL if i % 2 else PETROL, p.rng.uniform(0.95, 1.08))
        ew, eh, zz = w * 0.27, 0.27, 0.62
        tri_up = [(-ew, zz - eh), (ew, zz - eh), (0, zz - 0.02)]
        flap = [(-ew, zz + eh), (0, zz + 0.06), (ew, zz + eh)]
        for s in (1, -1):
            m = p.mark()
            p.sheet(rect(w - 0.16, 1.0, 0, 0.10), c, t=0.05, mat=TIN, holes=[tri_up, flap], bevel=0.015)
            p.group(m).face(W_.yaw if s > 0 else W_.yaw + 180, *W_.at(u, z, -0.05 if s > 0 else -0.15))
        W_.box(p, a - 0.06, a + 0.06, z, z + 1.16, -0.17, 0.0, BRASS, TIN, "fudlr".replace("d", ""), lit="f")
        W_.box(p, a, b, z + 1.12, z + 1.24, -0.20, 0.03, "#c08a55", WOOD, "fud", lit="u")
        yield p


# =================================================================================================================================
# The Sorter
# =================================================================================================================================
SO = Vector((0.0, 34.0, 0.0))
SHAWL, SHAWL2, SILVER = "#a8455f", "#e9c9a0", "#a79fb4"
UPPER, FORE = 4.6, 4.6                                          # her arms, metres
NECK = (0.0, 34.0, 8.9)
SHOULDERS = []
for _a, _z in ((-30, 7.05), (30, 7.05), (-66, 6.35), (66, 6.35), (-104, 7.05), (104, 7.05), (-142, 6.35), (142, 6.35)):
    _t = math.radians(_a)
    SHOULDERS.append([round(math.sin(_t) * 2.52, 3), round(34.0 - math.cos(_t) * 2.52, 3), _z, round(180.0 + _a, 1)])


def ring(a, r, z):
    """A point round her middle; a counts from her front, to her left (east) in degrees."""
    t = math.radians(a)
    return Vector((SO.x + math.sin(t) * r, SO.y - math.cos(t) * r, z))


def shell(p, a0, a1, n, rows, color, mat=CARD, scale=1.0, smooth_=True, back=False, hem=None):
    """A skin round her from angle a0 to a1. rows: (radius, z) from top to foot; hem(a) moves the last row."""
    V, run = [], [0.0]
    for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
        run.append(run[-1] + math.hypot(r1 - r0, z1 - z0))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        V.append([p.bm.verts.new(ring(a, r, z - (hem(a) if hem and k == len(rows) - 1 else (hem(a) * 0.45 if hem and k == len(rows) - 2 else 0)))) for k, (r, z) in enumerate(rows)])
    c = lin(color)
    k = scale / METRES[mat]
    rm = sum(q[0] for q in rows) / len(rows)
    for i in range(n):
        for j in range(len(rows) - 1):
            f = p.bm.faces.new((V[i][j + 1], V[i + 1][j + 1], V[i + 1][j], V[i][j]))
            f.smooth = smooth_
            f[p.edge] = 0
            for l, (u, v) in zip(f.loops, ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j))):
                l[p.col] = (c[0], c[1], c[2], mat / 32.0)
                l[p.uv].uv = (math.radians(a1 - a0) * u / n * rm * k, -run[v] * k)
    p.last, p.glast = [v for q in V for v in q], []
    return V


def sorter_body():
    x, y = SO.x, SO.y
    p = Round(1000)
    lathe(p, [(2.64, 0.0, BRASS, TIN), (2.64, 0.26, BRASS, TIN), (2.54, 0.36, TEAL, CARD), (2.50, 3.05, TEAL, CARD), (2.40, 3.12, BRASS, TIN), (2.46, 3.20, BRASS, TIN), (2.46, 3.38, BRASS, TIN), (2.34, 3.44, CREAM, CARD),
              (2.36, 5.2, CREAM, CARD), (2.20, 6.4, CREAM, CARD), (1.70, 7.4, CREAM, CARD), (1.0, 8.1, CREAM, CARD), (0.62, 8.35, CREAM, CARD), (0.55, 8.6)], 32, a0=0, a1=360).move(x, y, 0)
    yield p
    p = Round(1001)
    for i in range(30):                                          # pleats
        a = i * 12 + 6
        if abs((a + 180) % 360 - 180) < 40:
            continue
        bar(p, ring(a, 2.53, 0.38), ring(a, 2.50, 3.04), 0.10, 0.20, shade(TEAL, 1.12), CARD, ring(a + 90, 1, 0) - ring(a - 90, 1, 0))
    for i in range(20):                                          # a hem of paper lace
        a = i * 18 + 9
        m = p.mark()
        p.sheet([(-0.40, 0.34), (0.40, 0.34)] + [(math.cos(t) * 0.40, 0.34 + math.sin(t) * -0.0 + 0.0) for t in ()] + [(q[0], q[1]) for q in arc(0.40, 0, 180, 6, 0, 0.42)], "#f0e2c2", t=0, mat=PAPER)
        p.group(m).move(0, -2.58, 0).turn(a, "Z").move(x, y, 0)
    yield p
    yield from apron()
    yield from switchboard()
    # the heart: it beats with the music
    p = Round(1010)
    m = p.mark()
    p.sheet(circle(0.62, 20), BRASS, t=0.16, mat=TIN, holes=[circle(0.46, 16)], bevel=0.05).move(0, -0.10, 0)
    p.sheet(circle(0.47, 16), "#ff8a2c", t=0, mat=PULSE)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    for k in (-1, 0, 1):
        h = math.sqrt(0.46 ** 2 - (k * 0.23) ** 2)
        p.box(0.07, 0.06, 2 * h, BRASS, TIN).move(k * 0.23, -0.06, -h)
    p.halo(0, 0, 1.5, "#ff8a2c", -0.25, power=0.55, phase=0.137)
    p.group(m).turn(-6, "X").move(x, y - 2.34, 5.35)
    for z in (6.15, 6.55):
        lathe(p, [(0.13, 0, MUST, PLASTIC), (0.13, 0.04, MUST, PLASTIC), (0.08, 0.06, shade(MUST, 0.8), PLASTIC), (0.0, 0.05)], 10).turn(90, "X").move(x, y - (2.30 if z < 6.3 else 2.16), z)
    yield p
    yield from shawl()
    p = Round(1025)                                             # collar: the paper of a cake, and a drinking straw for a neck
    n = 44
    rows = []
    for i in range(n):
        a = 360 * i / n
        o = 0.13 if i % 2 else -0.10
        rows.append((p.bm.verts.new(ring(a, 0.66, 8.46 + o * 0.3)), p.bm.verts.new(ring(a, 1.52, 8.22 + o))))
    for i in range(n):
        a, b = rows[i], rows[(i + 1) % n]
        for q in ((a[1], b[1], b[0], a[0]), (a[0], b[0], b[1], a[1])):
            f = p.bm.faces.new([p.bm.verts.new(v.co) for v in q])
            p._paint((f,), "#f4e8cc" if q[0] is a[1] else "#d9c7a0", PAPER)
    prof = []
    for i in range(5):
        prof += [(0.46, 8.42 + i * 0.12, WHITE if i % 2 else TEAL, PLASTIC), (0.56, 8.48 + i * 0.12, WHITE if i % 2 else TEAL, PLASTIC)]
    lathe(p, prof + [(0.44, 9.02)], 14, crease=20).move(x, y, 0)
    yield p
    p = Round(1026)
    for sx, sy, sz, yaw in SHOULDERS:                            # sockets
        d = Vector((sx - x, sy - y, 0)).normalized()
        lathe(p, [(0.52, -0.32, BRASS, TIN), (0.52, -0.02, BRASS, TIN), (0.40, 0.06, shade(BRASS, 0.7), TIN), (0.30, 0.02, WIRE, PLASTIC), (0.0, 0.0)], 12)
        q = UPW.rotation_difference(d).to_matrix()
        for v in p.last:
            v.co = q @ v.co + Vector((sx, sy, sz)) - d * 0.02
    # the socket of the key in her back
    lathe(p, [(0.42, 0, BRASS, TIN), (0.42, 0.25, BRASS, TIN), (0.16, 0.32, BRASS, TIN), (0.13, 1.15, BRASS, TIN), (0.0, 1.15)], 12).turn(-90, "X").move(x, y + 2.05, 7.55)
    yield p


def apron():
    x, y = SO.x, SO.y
    p = Round(1002)
    n = 14
    lo = lambda a: 0.75 + 0.55 * max(0, (abs(a) - 22) / 14) ** 2
    V = []
    for i in range(n + 1):
        a = -36 + 72 * i / n
        z0 = lo(a)
        V.append([p.bm.verts.new(ring(a, 2.575 + 0.035 * math.sin(a * 0.42) * (1 - k / 4), z0 + (3.2 - z0) * k / 4)) for k in range(5)])
    c = lin("#efe0bd")
    for i in range(n):
        for k in range(4):
            f = p.bm.faces.new((V[i][k], V[i + 1][k], V[i + 1][k + 1], V[i][k + 1]))
            f.smooth = True
            for l in f.loops:
                l[p.col] = (c[0], c[1], c[2], DENIM / 32.0)
                q = l.vert.co
                l[p.uv].uv = (math.atan2(q.x - x, y - q.y) * 2.6 / 6 * 1.3, q.z / 6 * 1.3)
    rim = [v[0].co for v in V] + [V[-1][k].co for k in range(1, 5)]
    rim = [V[0][k].co for k in range(4, 0, -1)] + rim
    p.wire([q + (q - Vector((x, y, q.z))).normalized() * 0.01 for q in rim], 0.05, SHAWL, KNIT, k=5)
    wrapped(p, "apron", x, y, 2.52, 2.59, 0.38)
    # the pocket, and what is in it
    pr = [ring(a, 2.63, z) for z in (1.12, 1.98) for a in (-17, -8.5, 0, 8.5, 17)]
    for i in range(4):
        quad(p, pr[i], pr[i + 1], pr[i + 6], pr[i + 5], "#d9c08e", DENIM, (0, -1, 0), 1.3)
    p.wire([pr[5], pr[0], pr[1], pr[2], pr[3], pr[4], pr[9]], 0.03, SHAWL, KNIT, k=4)
    p.wire(pr[5:], 0.045, SHAWL, KNIT, k=4)
    r = p.rng
    for i, name in enumerate(("env_b", "env_a", "env_d", "env_e")):
        a = -11.5 + 7.4 * i
        at = ring(a, 2.60 - 0.008 * i, 1.98 + (0.10, 0.22, 0.06, 0.16)[i])
        d = (at - Vector((x, y, at.z))).normalized()
        rt = UPW.cross(d) * 1.0
        t = math.radians((-10, 6, -4, 12)[i])
        u = UPW * math.cos(t) + rt * math.sin(t)
        stick_print(p, name, at, rt * math.cos(t) - UPW * math.sin(t), u, 0.62)
        quad(p, at - rt * 0.45 - u * 0.3 - d * 0.012, at + rt * 0.45 - u * 0.3 - d * 0.012, at + rt * 0.45 + u * 0.3 - d * 0.012, at - rt * 0.45 + u * 0.3 - d * 0.012, CREAM, PAPER, d)
    yield p
    p = Round(1003)                                             # the bow behind
    for s in (-1, 1):
        for k in (0, 1):
            o = [(0, 0), (s * 0.55, 0.34 - k * 0.5), (s * 0.95, 0.20 - k * 0.9), (s * 0.80, -0.12 - k * 1.0), (s * 0.3, -0.16 - k * 0.2)]
            m = p.mark()
            p.sheet(o if s > 0 else o[::-1], "#efe0bd", t=0.05, mat=DENIM, bevel=0.015)
            p.group(m).turn(180, "Z").move(x, y + 2.52 + 0.04 * k, 3.25)
    yield p


def switchboard():
    """Her lap: three rows of sockets, and everybody connected to somebody."""
    x, y = SO.x, SO.y
    A = 72
    p = Round(1004)
    shell(p, -A, A, 12, [(2.34, 4.62), (2.42, 4.60)], BRASS, TIN)
    shell(p, -A, A, 12, [(2.42, 4.60), (3.34, 3.72)], PETROL, CARD, smooth_=False)
    shell(p, -A, A, 12, [(3.34, 3.72), (3.36, 3.76), (3.54, 3.76), (3.58, 3.70), (3.58, 3.46), (3.52, 3.40)], OAK, WOOD)
    shell(p, -A, A, 12, [(3.52, 3.40), (2.4, 3.30)], WALNUT, WOOD)
    for s in (-1, 1):
        q = [ring(s * A, r, z) for r, z in ((2.3, 3.32), (3.52, 3.40), (3.58, 3.58), (3.54, 3.76), (3.34, 3.72), (2.42, 4.60), (2.3, 4.62))]
        f = p.bm.faces.new([p.bm.verts.new(v) for v in q])
        f.normal_update()
        if f.normal.dot(ring(s * (A + 90), 1, 0) - Vector((x, y, 0))) < 0:
            f.normal_flip()
        p._paint((f,), OAK, WOOD)
    yield p
    p = Round(1005)
    at = lambda a, t: ring(a, 2.42 + 0.92 * t, 4.60 - 0.88 * t)
    nr = lambda a: (ring(a, 0.69, 0.72) - Vector((x, y, 0)))
    jacks = []
    for row, t in enumerate((0.30, 0.52, 0.74)):
        for i in range(15):
            a = -A + 9 + (2 * A - 18) * i / 14
            stud(p, at(a, t), nr(a), 0.075, BRASS, 8, 0.03)
            m = p.mark()
            jacks.append((a, t))
    r = random.Random(9)
    for i in range(15):                                         # a lamp for everybody who is waiting
        a = -A + 9 + (2 * A - 18) * i / 14
        q = at(a, 0.10) + nr(a) * 0.05
        c = (AMBER, CYAN, AMBER, AMBER, CORAL)[(i * 3) % 5]
        m = p.mark()
        p.ball(0.06, c, 6, 3, NEON, z1=0.6)
        ph = r.uniform(0, 0.8)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.aux].uv = (ph, 0.5)
        p.halo(0, 0, 0.24, c, 0, phase=ph, power=0.6)
        p.group(m).move(*q)
    yield p
    p = Round(1006)
    cols = (CORAL, MUST, "#e9d9b4", "#4fb0a4", "#c9566f", "#e9d9b4", MUST, "#6f86c8")
    left = jacks[:]
    r.shuffle(left)
    for i in range(9):
        (a, t), (b, u) = left[2 * i], left[2 * i + 1]
        if abs(a - b) > 75:
            b = a + (45 if b > a else -45)
        A0, B0 = at(a, t), at(b, u)
        n0, n1 = nr(a), nr(b)
        P0, P3 = A0 + n0 * 0.28, B0 + n1 * 0.28
        mid = (a + b) / 2
        drop = ring(mid, 3.75 + 0.1 * (i % 3), 3.62 - 0.22 * (i % 4))
        pts = []
        for k in range(9):
            w = k / 8
            q = (1 - w) ** 2 * P0 + 2 * w * (1 - w) * drop * 1.0 + w ** 2 * P3
            if w in (0.0, 1.0):
                q = P0 if w == 0 else P3
            d = q - Vector((x, y, q.z))
            if d.length < 3.70 and 0.1 < w < 0.9:
                q = Vector((x, y, q.z)) + d.normalized() * max(d.length, 2.62 + (4.45 - q.z) if q.z > 3.75 else 3.68)
            pts.append(q)
        p.wire([A0 + n0 * 0.02] + pts + [B0 + n1 * 0.02], 0.035, cols[i % 8], PLASTIC, k=5)
        for q, n in ((A0, n0), (B0, n1)):
            p.stick(q, q + n * 0.24, 0.055, WIRE, 6, PLASTIC)
    yield p
    p = Round(1007)
    m = p.mark()
    p.sheet(rrect(1.7, 0.30, 0.06, 0, -0.15), BRASS, t=0.03, mat=TIN, bevel=0.01)
    p.group(m).move(x, y - 3.60, 3.58)
    p.text("THE SORTER", 0.21, WIRE, 0.02, "BarlowCondensed-Bold", x, y - 3.635, 3.51, res=1)
    for s in (-1, 1):
        stud(p, (x + s * 0.78, y - 3.61, 3.58), (0, -1, 0), 0.035, COPPER)
    yield p


def shawl():
    x, y = SO.x, SO.y
    p = Round(1020)
    hem = lambda a: 1.75 * math.exp(-((a - 180) / 42.0) ** 2) + 0.30 * math.exp(-((a - 24) / 16.0) ** 2) + 0.30 * math.exp(-((a - 336) / 16.0) ** 2)
    rows = [(0.86, 8.24), (1.42, 7.96), (2.02, 7.52), (2.50, 6.86), (2.68, 6.18), (2.70, 5.72)]
    n = 40
    V = shell(p, 13, 347, n, rows, SHAWL, KNIT, 1.5, hem=hem)
    yield p
    p = Round(1021)                                             # a fringe, and stripes knitted in
    rim = [v[-1].co.copy() for v in V]
    p.wire([q + (q - Vector((x, y, q.z))).normalized() * 0.02 for q in rim], 0.07, SHAWL2, KNIT, k=5)
    for i in range(n):
        for t in (0.25, 0.75):
            q = rim[i].lerp(rim[i + 1], t)
            d = (q - Vector((x, y, q.z))).normalized()
            s = UPW.cross(d) * 0.045
            e = q - UPW * p.rng.uniform(0.26, 0.36) + d * 0.02
            quad(p, e - s, e + s, q + s, q - s, SHAWL2, KNIT, d, 1.5)
    for s in (0, -1):                                           # its two ends cross under a big button
        e = [v.co.copy() for v in V[s]]
        p.wire([q + (q - Vector((x, y, q.z))).normalized() * 0.02 for q in e], 0.06, SHAWL2, KNIT, k=5)
    m = p.mark()
    lathe(p, [(0.34, 0, MUST, PLASTIC), (0.34, 0.06, MUST, PLASTIC), (0.27, 0.10, shade(MUST, 0.85), PLASTIC), (0.25, 0.06, MUST, PLASTIC), (0.0, 0.06)], 16)
    for i in range(4):
        p.tube(0.045, 0.02, WIRE, 6, mat=PLASTIC).move(math.cos(math.pi / 4 + i * math.pi / 2) * 0.10, math.sin(math.pi / 4 + i * math.pi / 2) * 0.10, 0.055)
    p.group(m).turn(118, "X").move(x, y - 1.62, 7.52)
    yield p


def sorter():
    yield from sorter_body()


# --- what of her moves: props ------------------------------------------------------------------------------------------------------
def so_head():
    """Origin in her neck. She looks at -y."""
    p = Round(1100)
    lathe(p, [(0.50, -0.12, BRASS, TIN), (0.64, 0.0, BRASS, TIN), (0.64, 0.14, BRASS, TIN), (0.9, 0.22, CREAM, PLASTIC), (1.34, 0.46, CREAM, PLASTIC), (1.60, 1.0, CREAM, PLASTIC), (1.62, 1.6, CREAM, PLASTIC),
              (1.44, 2.25, CREAM, PLASTIC), (1.02, 2.72, CREAM, PLASTIC), (0.5, 2.98, CREAM, PLASTIC), (0.0, 3.05)], 28, crease=60)
    p.size(1.0, 0.86, 1.0)
    face = lambda a, z, r=0.0: Vector((math.sin(math.radians(a)) * (1.0 + r), -math.cos(math.radians(a)) * (1.0 + r) * 0.86, z))
    for s in (-1, 1):                                           # rosy cheeks
        m = p.mark()
        p.sheet(circle(0.33, 16), ROSE, t=0.03, mat=PAPER, bevel=0.01)
        p.group(m).turn(-6, "X").turn(s * 40, "Z").move(s * 1.05, -1.09, 0.93)
        m = p.mark()
        p.eye(0, 0, 0.40, 0.0, iris="#3f8f8a", n=20)
        p.group(m).turn(s * 14, "Z").move(s * 0.56, -1.36, 1.66)
        # a brow
        worm(p, [(s * (0.22 + 0.17 * i), -1.62 + 0.035 * i * i, 2.34 + (0.10, 0.17, 0.18, 0.11, 0.0)[i]) for i in range(5)], [0.03, 0.07, 0.08, 0.06, 0.02], SILVER, KNIT, 6)
    # spectacles, a little down the nose
    for s in (-1, 1):
        c = Vector((s * 0.60, -1.86, 1.53))
        t = math.radians(s * 10)
        pts = [c + Vector((math.cos(math.tau * i / 22) * 0.56 * math.cos(t), math.cos(math.tau * i / 22) * 0.56 * math.sin(t), math.sin(math.tau * i / 22) * 0.56)) for i in range(22)]
        p.wire(pts, 0.05, GOLD, TIN, closed=True, k=7)
        e = c + Vector((s * 0.56 * math.cos(t), abs(math.sin(t)) * 0.56, 0.05))
        p.wire([e, e + Vector((s * 0.25, 0.10, 0.05)), Vector((s * 1.72, -0.9, 1.72)), Vector((s * 1.74, -0.1, 1.80))], 0.035, GOLD, TIN, k=5)
        stick_print(p, "lens", c + Vector((0, 0.02, 0)), (math.cos(t), math.sin(t), 0), UPW, 1.06)
    p.wire([(-0.10, -1.92, 1.65), (0.0, -1.96, 1.75), (0.10, -1.92, 1.65)], 0.045, GOLD, TIN, k=6)
    # a bell push for a nose, a letter flap for a mouth
    lathe(p, [(0.21, 0, BRASS, TIN), (0.20, 0.08, BRASS, TIN), (0.13, 0.11, "#e07a62", PLASTIC), (0.12, 0.20, "#e07a62", PLASTIC), (0.0, 0.24)], 14).turn(90, "X").move(0, -1.40, 1.20)
    m = p.mark()
    smile = smooth([(-0.62, 0.13), (-0.40, -0.10), (0.0, -0.18), (0.40, -0.10), (0.62, 0.13), (0.40, 0.09), (0.0, 0.04), (-0.40, 0.09)], 1)
    p.sheet(offset(smile, 0.07), "#c4536a", t=0.09, mat=PLASTIC, bevel=0.03)
    p.sheet(smile, "#2a1420", t=0, mat=PAPER).move(0, -0.02, 0)
    p.group(m).turn(-14, "X").move(0, -1.42, 0.66)
    m = p.mark()                                                # she licks them all herself
    p.sheet(rect(0.30, 0.34, 0.20, -0.42), WHITE, t=0.012, mat=PAPER, back=True)
    p.printed("stamp_moon", 0.20, -0.25, 0.35, -0.012, 0)
    p.group(m).turn(-10, "X").turn(8, "Y").move(0, -1.50, 0.72)
    yield p
    p = Round(1101)                                             # hair: old cables, all of them going to the bun
    n = 24
    top = Vector((0, 0.34, 3.02))
    cols = (SILVER, "#8f86a2", "#bdb6c6", "#7a6f92", SILVER, "#9aa9a8")
    prof = [(0.9, 0.22), (1.34, 0.46), (1.60, 1.0), (1.62, 1.6), (1.44, 2.25), (1.02, 2.72), (0.5, 2.98), (0.0, 3.05)]

    def skull(a, z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z <= z1:
                r = r0 + (r1 - r0) * max(0, (z - z0) / (z1 - z0))
                break
        else:
            r = 0.0
        return Vector((math.sin(a) * r, -math.cos(a) * r * 0.86, z))
    for i in range(n):
        d = -180 + 360 * (i + 0.5) / n
        a = math.radians(d)
        k = abs(d)
        z0 = 2.42 if k < 50 else (2.42 - (k - 50) / 30 * 0.45 if k < 80 else max(0.55, 1.97 - (k - 80) / 45 * 1.45))
        pts = []
        for j in range(6):
            z = z0 + (2.93 - z0) * j / 5
            q = skull(a, z)
            q = q + Vector((q.x, q.y / 0.86, 0)).normalized() * 0.10
            q = q.lerp(top, (j / 5) ** 3 * 0.8)
            pts.append(q)
        worm(p, pts, [0.10, 0.155, 0.165, 0.16, 0.15, 0.12], cols[i % 6], PLASTIC, 6)
    pts, rad = [], []
    for i in range(46):                                         # the bun
        u = i / 45
        a = u * math.tau * 3.3
        r = 0.66 * (1 - u) ** 0.65 + 0.06
        pts.append((math.cos(a) * r, 0.34 + math.sin(a) * r, 3.10 + 0.86 * u ** 1.1))
        rad.append(0.20 - 0.06 * u)
    worm(p, pts, rad, SILVER, PLASTIC, 7, cols=[SILVER] * 7 + ["#8f86a2"] * 4)
    p.wire([pts[-1], (0.10, 0.30, 4.16), (0.30, 0.20, 4.12), (0.40, 0.14, 3.96)], 0.05, WIRE, PLASTIC, k=5)
    lathe(p, [(0.0, -0.02), (0.09, 0.0, WIRE, PLASTIC), (0.11, 0.20, WIRE, PLASTIC), (0.05, 0.24, BRASS, TIN), (0.05, 0.40, BRASS, TIN), (0.0, 0.43)], 8).turn(160, "X").move(0.42, 0.14, 3.98)
    for a, b, c in (((-1.15, -0.15, 3.75), (0.95, 0.75, 3.30), MUST), ((-0.85, 0.95, 3.20), (1.05, -0.25, 3.85), CORAL)):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        p.stick(a, b, 0.075, c, 6, PLASTIC)
        p.stick(b, b + d * 0.24, 0.075, "#e8c896", 6, WOOD, r2=0.02)
        p.stick(a - d * 0.13, a, 0.08, "#e58e9b", 6, PLASTIC)
    yield p
    p = Round(1102)                                             # the headset
    band = [(math.cos(math.radians(a)) * 1.80, 0.02, 1.62 + math.sin(math.radians(a)) * 1.62) for a in range(0, 181, 15)]
    p.wire(band, 0.075, WIRE, PLASTIC, k=6)
    for s in (-1, 1):
        lathe(p, [(0.0, 0.34), (0.30, 0.34, BRASS, TIN), (0.36, 0.26, WIRE, PLASTIC), (0.52, 0.22, WIRE, PLASTIC), (0.54, 0.06, "#3a3048", PLASTIC), (0.46, -0.10, "#3a3048", PLASTIC)][::-1], 16).turn(90 * s, "Y").move(s * 1.60, 0.0, 1.55)
        p.wire([(s * 1.72, 0.05, 1.02), (s * 1.74, 0.05, 0.72)], 0.02, GOLD, TIN, k=4)
        lathe(p, [(0.17, 0, GOLD, TIN), (0.15, 0.10, GOLD, TIN), (0.08, 0.20, GOLD, TIN), (0.0, 0.24)], 10).move(s * 1.74, 0.05, 0.48)
    p.wire([(1.80, -0.12, 1.30), (1.80, -0.75, 0.75), (1.35, -1.42, 0.42), (0.85, -1.72, 0.38)], 0.04, WIRE, PLASTIC, k=6)
    p.ball(0.13, WIRE, 10, 6, PLASTIC).move(0.78, -1.74, 0.38)
    yield p


def coil(p, a, b, r, turns, wire_, color=STEEL, per=8):
    """A spring between two points."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s = d.orthogonal().normalized()
    u = d.cross(s)
    n = int(turns * per)
    return p.wire([a.lerp(b, i / n) + (s * math.cos(math.tau * i / per) + u * math.sin(math.tau * i / per)) * r for i in range(n + 1)], wire_, color, TIN, k=4)


def so_arm():
    """From the shoulder down to the elbow."""
    p = Round(1110)
    p.ball(0.38, BRASS, 14, 8, TIN)
    lathe(p, [(0.30, -0.10, TEAL, DENIM), (0.60, -0.42, TEAL, DENIM), (0.68, -0.80, TEAL, DENIM), (0.56, -1.22, TEAL, DENIM), (0.36, -1.42, "#efe0bd", KNIT), (0.38, -1.60, "#efe0bd", KNIT), (0.30, -1.66)][::-1], 14)
    for s in (-1, 1):
        p.stick((s * 0.18, 0, -1.5), (s * 0.18, 0, -UPPER + 0.05), 0.075, GOLD if s > 0 else TEAL, 7, TIN)
        soft(p)
    for z in (-1.9, -3.0, -4.1):
        p.box(0.52, 0.16, 0.12, WIRE, PLASTIC, bottom=True).move(0, 0, z)
    coil(p, (0, 0.02, -1.95), (0, 0.02, -4.0), 0.10, 11, 0.022, "#c9ced6", 6)
    for s in (-1, 1):
        lathe(p, [(0.34, 0, BRASS, TIN), (0.34, 0.10, BRASS, TIN), (0.14, 0.13, COPPER, TIN), (0.12, 0.20, COPPER, TIN), (0.0, 0.21)], 14).turn(90 * s, "Y").move(s * 0.20, 0, -UPPER)
    return p


def so_fore():
    """From the elbow down to the wrist, with the oversleeve of somebody who works with ink."""
    p = Round(1111)
    p.tube(0.22, 0.40, WIRE, 12, mat=TIN, axis="X").move(-0.20, 0, 0)
    for s in (-1, 1):
        p.stick((s * 0.13, 0, 0), (s * 0.13, 0, -2.2), 0.065, TEAL if s > 0 else GOLD, 7, TIN)
        soft(p)
    p.box(0.42, 0.15, 0.12, WIRE, PLASTIC, bottom=True).move(0, 0, -1.2)
    lathe(p, [(0.20, -1.92, "#2f3d68", DENIM), (0.31, -2.02, "#2f3d68", DENIM), (0.36, -2.14, "#2f3d68", DENIM), (0.44, -2.75, "#2f3d68", DENIM), (0.42, -3.5, "#2f3d68", DENIM), (0.33, -3.92, "#2f3d68", DENIM), (0.35, -4.06, "#efe0bd", PAPER),
              (0.36, -4.42, "#efe0bd", PAPER), (0.26, -4.44)][::-1], 14)
    stud(p, (0, -0.36, -4.22), (0, -1, 0), 0.06, GOLD, 8)
    p.ball(0.20, BRASS, 10, 6, TIN).move(0, 0, -FORE)
    return p


def so_hand():
    """A glove, hanging from the wrist; thumb and fingers hold something thin just below it."""
    p = Round(1112)
    G = "#f3e7cb"
    lathe(p, [(0.24, 0.06, G, KNIT), (0.27, -0.06, SHAWL, KNIT), (0.25, -0.16, G, KNIT), (0.24, -0.20)][::-1], 12)
    p.ball(1.0, G, 14, 8, KNIT, 0.8).size(0.36, 0.22, 0.36).move(0, 0, -0.48)
    for i in range(4):
        x = -0.27 + 0.18 * i
        l = (0.40, 0.50, 0.48, 0.38)[i]
        worm(p, [(x * 0.8, -0.04, -0.55), (x, -0.15, -0.78), (x * 1.05, -0.13, -0.78 - l * 0.5), (x, -0.045, -0.78 - l)], [0.09, 0.10, 0.095, 0.075], G, KNIT, 7, scale=0.8)
    worm(p, [(0.18, 0.08, -0.42), (0.24, 0.20, -0.66), (0.14, 0.17, -0.95), (0.05, 0.075, -1.10)], [0.09, 0.105, 0.10, 0.08], G, KNIT, 7, scale=0.8)
    return p


def so_letter():
    """Held at the origin, by its upper edge."""
    p = Round(1113)
    w, h = 1.55, 1.0
    p.sheet([(-w / 2, 0.12), (w / 2, 0.12), (w / 2, 0.12 - h), (-w / 2, 0.12 - h)][::-1], CREAM, t=0.02, mat=PAPER, bevel=0.006, back=True)
    p.printed("env_b", 0, 0.12 - h / 2, h * 0.99, -0.012, 0, CREAM, w=w * 0.99)
    p.printed("env_d", 0, 0.12 - h / 2, h * 0.99, 0, 0, CREAM, w=w * 0.99).turn(180, "Z").move(0, 0.034, 0)
    return p


def so_key():
    """The key in her back. Origin in its axle, turns round y."""
    p = Round(1114)
    m = p.mark()
    for s in (-1, 1):
        o = circle(0.55, 18, s * 0.62, 0)
        p.sheet(o, BRASS, t=0.14, mat=TIN, holes=[circle(0.30, 12, s * 0.62, 0)], bevel=0.04, back=False)
        p.sheet(o, BRASS, t=0.0, mat=TIN, holes=[circle(0.30, 12, s * 0.62, 0)]).turn(180, "Z").move(0, 0.14, 0)
    p.sheet(rrect(0.5, 0.44, 0.1, 0, -0.22), BRASS, t=0.2, mat=TIN, bevel=0.04).move(0, -0.03, 0)
    p.sheet(rrect(0.5, 0.44, 0.1, 0, -0.22), BRASS, t=0.0, mat=TIN).turn(180, "Z").move(0, 0.17, 0)
    p.group(m).move(0, -0.07, 0)
    return p



# =================================================================================================================================
# Doors: the gate at the foot of the stairs, the way to the Moon post
# =================================================================================================================================
def gate():
    p = Round(1300)
    x0, x1, y0, y1, _, zt = solid("hall.shutter")
    for a, b in ((x0, x0 + 0.13), (x1 - 0.02, x1 + 0.28)):       # rails
        block(p, a, b, y0 - 0.14, y0 + 0.02, 0, zt, BRASS, TIN, "sew")
        block(p, a, b, y1 + 0.02, y1 + 0.14, 0, zt, BRASS, TIN, "new")
    block(p, x0, x1 + 0.32, y0 - 0.45, y1 + 0.35, zt, zt + 0.95, TEAL, TIN, "nsetb")
    block(p, x0, x1 + 0.45, y0 - 0.58, y1 + 0.45, zt + 0.95, zt + 1.12, KRAFT, CARD, "nsetb", cut="nse")
    G = Wall("x", y0 - 0.45, -1)
    hazard(p, G, x0, x1 + 0.32, zt + 0.03, 0.22, 0.012, 0.24)
    for x in (x0 + 0.25, x1 + 0.1):
        for z in (0.4, 0.78):
            stud(p, G.at(x, zt + z, 0), (0, -1, 0), 0.07)
    G.print(p, "staff", (x0 + x1) / 2 + 0.1, zt + 0.60, 0.56, 0.018)
    yield p
    # the sign on top, turned to where people come from
    p = Round(1301)
    m = p.mark()
    p.sheet(rrect(3.9, 1.62, 0.12, 0, -0.81), NAVY, t=0.16, mat=CARD, bevel=0.05)
    p.printed("arrow_moon", 0, 0, 1.36, -0.02, 0, NAVY)
    marquee(p, rrect(3.78, 1.5, 0.10, 0, -0.75), AMBER, 0.42, 0.055, -0.03, 4.2)
    p._quad((1.95, 0.17, -0.81), (-3.9, 0, 0), (0, 0, 1.62), WALNUT, WOOD)
    for x in (-1.3, 1.3):
        block(p, x - 0.07, x + 0.07, 0.17, 0.30, -1.35, 0.6, WIRE, TIN, "nsew")
    p.group(m).face(-140, x0 + 1.75, y0 - 0.35, zt + 2.28)
    yield p
    # the post the plate hangs on, turned the way the plate looks
    p = Round(1302)
    x, y, z, yaw = mark_at("hall.plate")
    m = p.mark()
    block(p, -0.13, 0.13, 0.05, 0.27, 0, 3.3, BRASS, TIN, "nsewt")
    block(p, -0.36, 0.36, -0.12, 0.44, 0, 0.12, WIRE, TIN, "nsewt")
    block(p, -0.55, 0.55, 0.012, 0.07, z - 0.42, z + 0.42, PETROL, TIN, "nsewtb")
    p.wire([(0.17, 0.16, 0.1), (0.17, 0.16, 1.9), (0.05, 0.12, 2.2)], 0.04, WIRE, PLASTIC, k=6)
    p.group(m).face(yaw, x, y, 0)
    yield p


def moon_door():
    """On the gallery's eastern end: a vault door with the Moon on it, and one of neon over it."""
    p = Round(1310)
    yc, z0 = 39.8, F1
    U = -1                                                      # to the right of whoever looks east is south
    hole = [(-1.8, 0.0), (1.8, 0.0), (1.8, 2.8)] + arc(1.8, 0, 180, 14, 0, 2.8)[1:-1] + [(-1.8, 2.8)]
    m = p.mark()
    out = [(-1.86, 0), (2.62, 0), (2.62, 2.8)] + arc(2.62, 0, 90, 8, 0, 2.8)[1:] + [(-0.8, 5.38), (-1.86, 4.9)]
    p.sheet(out, TEAL, t=0.18, mat=TIN, holes=[hole], bevel=0.05)
    p.group(m).face(E.yaw, 23.0 - 0.18, yc, z0)
    # the threshold, and the sides of the opening
    quad(p, (22.95, 38.0, z0 - 0.005), (24.0, 38.0, z0 - 0.005), (24.0, 41.6, z0 - 0.005), (22.95, 41.6, z0 - 0.005), "#7f929a", BUBBLE, UPW, 1.6)
    for y, to in ((38.0, 1), (41.6, -1)):
        quad(p, (23.0, y, z0), (24.0, y, z0), (24.0, y, z0 + 4.6), (23.0, y, z0 + 4.6), PETROL, TIN, (0, to, 0))
    quad(p, (23.0, 38.0, z0 + 4.6), (24.0, 38.0, z0 + 4.6), (24.0, 41.6, z0 + 4.6), (23.0, 41.6, z0 + 4.6), PETROL, TIN, (0, 0, -1))
    # what the round top leaves of the square opening
    for s in (-1, 1):
        o = [(s * 1.8, 2.8)] + [(s * 1.8, 4.6), (0, 4.6)] + [(s * math.cos(math.radians(a)) * 1.8, 2.8 + math.sin(math.radians(a)) * 1.8) for a in range(80, 0, -10)]
        m = p.mark()
        p.sheet(o if s < 0 else o[::-1], PETROL, t=0, mat=TIN)
        p.group(m).face(E.yaw, 23.08, yc, z0)
    for i in range(15):
        a = math.radians(-4 + 184 / 14 * i)
        y = yc + U * math.cos(a) * 2.2
        z = z0 + 2.8 + math.sin(a) * 2.2
        if y < 41.7:
            stud(p, (22.82, y, z), (-1, 0, 0), 0.10, BRASS, 8)
    for i in range(4):
        stud(p, (22.82, yc - 2.2, z0 + 0.35 + 0.68 * i), (-1, 0, 0), 0.10, BRASS, 8)
    pts = [(22.70, yc + U * math.cos(math.radians(a)) * 1.95, z0 + 2.8 + math.sin(math.radians(a)) * 1.95) for a in range(0, 166, 11)]
    p.neon([(22.70, yc - 1.95, z0 + 0.4), (22.70, yc - 1.95, z0 + 1.6)] + pts, "#ffd98a", r=0.055, glow=9, clips=False)
    calm(p)
    yield p
    # the neon Moon
    p = Round(1311)
    cy, cz = 38.3, 14.25
    R = 1.75
    a0 = 58
    outer = [(math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R) for a in range(a0, 361 - a0 + 1, 12)]
    d = 0.95
    r2 = math.hypot(math.cos(math.radians(a0)) * R - d, math.sin(math.radians(a0)) * R)
    b0 = math.degrees(math.atan2(math.sin(math.radians(a0)) * R, math.cos(math.radians(a0)) * R - d))
    inner = [(d + math.cos(math.radians(a)) * r2, math.sin(math.radians(a)) * r2) for a in [360 - b0 - (360 - 2 * b0) * i / 14 for i in range(15)]]
    cres = outer + inner[1:-1]
    m = p.mark()
    p.sheet(offset(cres, 0.16), NAVY, t=0.16, mat=CARD, bevel=0.05).move(0, -0.45, 0)
    p.sheet(cres, "#f0d68c", t=0.05, mat=PAPER, bevel=0.02).move(0, -0.50, 0)
    p.neon([(a, b) for a, b in cres], "#ffe2a0", r=0.05, y=-0.60, closed=True, glow=9)
    calm(p)
    p.neon([(-1.16, 0.22), (-1.02, 0.08), (-0.86, 0.06), (-0.72, 0.16)], "#ffb43c", r=0.04, y=-0.62, glow=6, clips=False)
    calm(p)
    p.neon([(-0.98, -0.50), (-0.80, -0.62), (-0.60, -0.60)], "#ff8a6a", r=0.04, y=-0.62, glow=6, clips=False)
    calm(p)
    for x, z, s in ((1.0, 0.75, 0.30), (1.7, -0.25, 0.20), (0.75, -0.7, 0.16)):
        p.neon(star(s, s * 0.45, 5, x, z), "#ffe2a0", r=0.028, y=-0.42, closed=True, glow=7)
        calm(p)
        p.sheet(star(s, s * 0.45, 5, x, z), "#d8a83c", t=0.05, mat=FOIL, bevel=0).move(0, -0.38, 0)
    for z in (-1.1, 1.1):
        p.stick((-0.6, 0.0, z), (-0.6, -0.32, z), 0.06, STEEL, 6, TIN)
    p.stick((1.0, 0, 0.75), (1.0, -0.36, 0.75), 0.04, STEEL, 6, TIN)
    p.stick((1.7, 0, -0.25), (1.7, -0.36, -0.25), 0.04, STEEL, 6, TIN)
    p.stick((0.75, 0, -0.7), (0.75, -0.36, -0.7), 0.04, STEEL, 6, TIN)
    p.group(m)
    E.put(p, cy, cz, 0)
    yield p
    p = Round(1312)                                             # the bracket of the plate beside the railing
    x, y, z, _ = mark_at("hall.post_plate")
    block(p, x + 0.012, 23.0, y - 0.6, y + 0.6, z - 0.45, z + 0.45, PETROL, TIN, "nswtb")
    yield p


# =================================================================================================================================
# Counters, notices, warning lamps
# =================================================================================================================================
COUNTER = (17.0, 24.2)                                          # that much of the east wall


def counters():
    """Three windows for the public. The queue has been waiting since the seventies."""
    p = Round(1350)
    r = p.rng
    u0, u1 = COUNTER
    mid = (u0 + u1) / 2
    wins = [(mid + 2.38 * k, nm) for k, nm in ((-1, "closed"), (0, "back_soon"), (1, "also_closed"))]
    lo = lambda u: u * E.r
    m = p.mark()
    p.sheet([(lo(u1), 0), (lo(u0), 0), (lo(u0), 5.05), (lo(u1), 5.05)], OAK, t=0, mat=WOOD, holes=[rect(1.96, 2.25, lo(y), 1.22) for y, _ in wins], turned=True)
    p.group(m)
    E.put(p, 0, 0, 0.05)
    E.box(p, u0, u1, 0, 0.42, 0.05, 0.12, PETROL, CARD, "fulr")
    E.box(p, u0, u1, 4.42, 4.62, 0.0, 0.14, BRASS, TIN, "fud", lit="f")
    for i, (y, nm) in enumerate(wins):
        a, b = y - 0.98, y + 0.98
        for u in (a, b):                                        # the sides of the opening, its head and its sill
            quad(p, E.at(u, 1.2, 0.05), E.at(u, 1.2, -0.45), E.at(u, 3.47, -0.45), E.at(u, 3.47, 0.05), WALNUT, WOOD, E.at(y, 0) - E.at(u, 0))
        quad(p, E.at(a, 3.47, 0.05), E.at(b, 3.47, 0.05), E.at(b, 3.47, -0.45), E.at(a, 3.47, -0.45), WALNUT, WOOD, (0, 0, -1))
        E.box(p, a - 0.14, b + 0.14, 1.08, 1.22, -0.45, 0.19, "#b27445", WOOD, "fudlr", lit="fu")
        for u in (a - 0.13, b + 0.01):
            E.box(p, u, u + 0.12, 1.22, 3.60, 0.05, 0.12, "#a5663c", WOOD, "flr", lit="f")
        E.box(p, a - 0.13, b + 0.13, 3.47, 4.22, 0.05, 0.14, PETROL, CARD, "fudlr", lit="f")
        if i == 1:                                              # a room behind the glass, and nobody in it
            k = 17
            quad(p, E.at(b, 1.22, -0.44), E.at(a, 1.22, -0.44), E.at(a, 3.47, -0.44), E.at(b, 3.47, -0.44), AMBER, WINDOW, E.n, uv=((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
            for u in (a + 0.5, y, b - 0.5):
                E.box(p, u - 0.03, u + 0.03, 1.22, 3.47, -0.38, -0.33, BRASS, TIN, "flr", lit="f")
            E.print(p, nm, y - 0.12, 2.45, 0.84, -0.30, 5)
        else:                                                   # a shutter, down
            for k in range(9):
                E.box(p, a, b, 1.23 + 0.25 * k, 1.23 + 0.25 * k + 0.23, -0.40, -0.35, shade(TEAL, r.uniform(0.9, 1.06)), TIN, "fu", lit="f")
            E.print(p, nm, y, 2.35, 0.54, -0.325, -4 if i else 3)
        m = p.mark()
        p.text(str(i + 1), 0.62, CREAM, 0.03, "Bungee-Regular", 0, 0, -0.22, res=1)
        p.group(m)
        E.put(p, y, 3.85, 0.15)
    yield p
    p = Round(1351)                                             # NOW SERVING
    E.box(p, mid - 1.85, mid + 1.85, 5.72, 6.95, 0.0, 0.28, WIRE, TIN, "fudlr")
    E.print(p, "serving", mid, 6.33, 1.05, 0.30)
    for u in (mid - 1.7, mid + 1.7):
        lamp_dot(p, E, u, 6.33, 0.07, AMBER, 0.28, 5)
    yield p


def notices():
    """What the walls have to say."""
    p = Round(1360)
    r = p.rng
    for W_, nm, u, z, h, deg in ((W, "employee", 10.2, 2.75, 1.9, -2), (W, "rules", 8.4, 2.65, 1.9, 2), (S, "missing", -8.2, 2.7, 1.9, -3), (S, "form", -9.75, 2.55, 1.35, 4), (S, "days", 8.9, 2.75, 1.9, 1), (S, "employee", 12.4, 2.75, 1.9, 2),
                                 (S, "missing", 13.95, 2.6, 1.8, -4), (E, "rules", 8.4, 2.7, 1.9, 2), (E, "form", 6.9, 2.5, 1.3, -5), (E, "form", 5.9, 2.75, 1.3, 3), (E, "days", 35.7, 2.75, 1.7, -1), (E, "form", 30.15, 2.5, 1.3, 4)):
        w = h * kit.DECALS[nm][4]
        m = p.mark()
        p.sheet(rect(w, h, 0, -h / 2), CREAM, t=0.03, mat=PAPER, bevel=0.008)
        p.printed(nm, 0, 0, h * 0.99, -0.016, 0, CREAM, w=w * 0.99)
        if nm in ("days",):
            p.sheet(offset(rect(w, h, 0, -h / 2), 0.09), OAK, t=0.05, mat=WOOD, holes=[rect(w, h, 0, -h / 2)], bevel=0.02).move(0, -0.03, 0)
        p.group(m).turn(deg, "Y")
        W_.put(p, u, z, 0.085)
    yield p
    p = Round(1361)                                             # SILENCE IS SORTED
    E.print(p, "silence", 4.35, 6.95, 2.25, 0.11)
    yield p


def lockers():
    """One for each of her arms."""
    p = Round(1362)
    r = p.rng
    u0, w = 17.12, 0.72
    S.box(p, u0 - 0.08, u0 + 8 * w + 0.08, 0.0, 0.16, 0, 0.17, WIRE, PLASTIC, "fulr")
    S.box(p, u0 - 0.08, u0 + 8 * w + 0.08, 3.72, 3.84, 0, 0.19, BRASS, TIN, "fudlr", lit="f")
    for i in range(8):
        a, b = u0 + w * i, u0 + w * (i + 1)
        c = shade((TEAL, "#3f8f93", PETROL)[(i * 2) % 3], r.uniform(0.94, 1.08))
        if i == 2:                                              # somebody is in
            S.flat(p, a + 0.02, b - 0.02, 0.18, 3.72, "#1b2a33", PAPER, 0.06)
            for x in (a + 0.02, b - 0.02):
                S.box(p, min(x, x + (0.03 if x < b - 0.1 else -0.03)), max(x, x + (0.03 if x < b - 0.1 else -0.03)), 0.18, 3.72, 0.05, 0.17, PETROL, TIN, "flr", lit="f")
            S.box(p, a + 0.02, b - 0.02, 2.62, 2.68, 0.06, 0.16, STEEL, TIN, "fu", lit="f")
            q = S.at((a + b) / 2, 2.62, 0.11)
            m = p.mark()                                        # a glove on a hook
            p.box(0.24, 0.05, 0.30, "#f3e7cb", KNIT).move(0, 0, -0.72)
            for k in range(4):
                p.box(0.05, 0.045, 0.26, "#f3e7cb", KNIT).move(-0.09 + 0.06 * k, 0, -0.97 + 0.02 * abs(k - 1.5))
            p.box(0.26, 0.06, 0.10, SHAWL, KNIT).move(0, 0, -0.44)
            p.wire([(0, 0, -0.34), (0, 0, -0.16), (0.03, 0, -0.10), (0, 0, -0.04)], 0.014, STEEL, TIN, k=4)
            p.group(m).face(S.yaw, q.x, q.y, q.z)
            S.box(p, b + 0.02, b + w - 0.02, 0.18, 3.72, 0.155, 0.195, shade(c, 0.8), TIN, "flrud", lit="f")         # its door, folded back
            S.print(p, "stamp_moon", b + w / 2, 2.55, 0.62, 0.21, 4)
        else:
            S.box(p, a + 0.02, b - 0.02, 0.18, 3.72, 0, 0.15, c, TIN, "flr", lit="f")
            if i == 3:
                continue
            for k in range(4):
                S.flat(p, a + 0.20, b - 0.20, 3.16 + 0.10 * k, 3.20 + 0.10 * k, "#0f1c24", PLASTIC, 0.156)
            S.box(p, a + 0.09, a + 0.15, 1.72, 2.02, 0.15, 0.19, BRASS, TIN, "fudlr", lit="f")
        m = p.mark()
        p.sheet(rect(0.50, 0.24, 0, -0.12), CREAM, t=0.012, mat=PAPER, bevel=0.003)
        p.text("ARM %d" % (i + 1), 0.20, INK, 0.0, "BarlowCondensed-Bold", 0, -0.008, -0.07, res=0)
        p.group(m)
        S.put(p, (a + b) / 2, 2.86 if i != 2 else 3.56, 0.17)
    yield p
    p = Round(1363)                                             # a radiator, and what dries on it
    for i in range(15):
        a = 2.0 + 0.27 * i
        W.box(p, a, a + 0.20, 0.30, 1.55, 0.02, 0.17, "#e6dcc2", PLASTIC, "fulr", lit="f")
    for z in (0.36, 1.40):
        W.box(p, 1.9, 6.1, z, z + 0.10, 0.04, 0.13, "#d9cdb0", PLASTIC, "fud", lit="f")
    p.wire([W.at(1.95, 0.42, 0.10), W.at(1.6, 0.42, 0.10), W.at(1.6, 0.0, 0.10)], 0.05, "#d9cdb0", PLASTIC, k=6)
    lathe(p, [(0.10, 0, CORAL, PLASTIC), (0.10, 0.10, CORAL, PLASTIC), (0.0, 0.12)], 8).face(-90, *W.at(1.85, 0.42, 0.13))
    A, B = W.at(1.9, 3.05, 0.14), W.at(6.2, 3.02, 0.14)
    p.cable(A, B, 0.10, 0.014, CREAM, 8, KNIT)
    for i in range(8):                                          # eight gloves
        t = (i + 0.5) / 8
        q = A.lerp(B, t) - UPW * (0.10 * 4 * t * (1 - t))
        m = p.mark()
        d = r.uniform(-7, 7)
        p.sheet([(-0.16, -0.62), (0.16, -0.62), (0.18, -0.10), (-0.18, -0.10)], "#f3e7cb", t=0.05, mat=KNIT, bevel=0.012)
        for k in range(4):
            p.sheet(rrect(0.075, 0.30, 0.03, -0.12 + 0.08 * k, -0.90 + 0.05 * abs(k - 1.5), n=1), "#f3e7cb", t=0.045, mat=KNIT, bevel=0)
        p.sheet(rrect(0.085, 0.26, 0.03, 0.23, -0.56, n=1), "#f3e7cb", t=0.045, mat=KNIT, bevel=0)
        p.sheet(rect(0.38, 0.12, 0, -0.12), (SHAWL, TEAL, MUST, SHAWL)[i % 4], t=0.06, mat=KNIT, bevel=0.01).move(0, -0.005, 0)
        p.box(0.05, 0.07, 0.16, "#d9a868", WOOD).move(0, 0.02, -0.08)
        p.group(m).turn(d, "Y").face(-90, q.x, q.y, q.z)
    yield p


def tea_door():
    """Behind it there is tea. It was at four."""
    p = Round(1364)
    y = 32.6
    E.box(p, y - 1.62, y + 1.62, 0, 4.55, 0, 0.10, OAK, WOOD, "fulr")
    E.box(p, y - 1.34, y + 1.34, 0.06, 4.28, 0.10, 0.15, "#7d2f3a", WOOD, "f")
    for z0, z1 in ((0.4, 1.7), (1.95, 2.35)):
        for u in (-0.65, 0.65):
            E.box(p, y + u - 0.52, y + u + 0.52, z0, z1, 0.15, 0.19, "#8c3a45", WOOD, "fudlr", lit="f")
    c = E.at(y, 3.25, 0.17)
    m = p.mark()
    p.sheet(circle(0.62, 22), BRASS, t=0.07, mat=TIN, holes=[circle(0.50, 18)], bevel=0.02)
    p.sheet(circle(0.51, 18), "#ffc070", t=0, mat=WINDOW).move(0, 0.03, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = (9.5 + l.vert.co.x / 1.06, 0.5 + l.vert.co.z / 1.06)
    p.group(m)
    E.put(p, y, 3.25, 0.21)
    stud(p, E.at(y + 1.08, 2.15, 0.15), E.n, 0.11, BRASS, 12, 0.12)
    m = p.mark()                                                # a teapot for a sign
    pot = smooth([(-0.42, 0.0), (0.42, 0.0), (0.60, 0.30), (0.98, 0.62), (0.86, 0.70), (0.54, 0.48), (0.40, 0.66), (0.12, 0.74), (0.12, 0.86), (-0.12, 0.86), (-0.12, 0.74), (-0.40, 0.66), (-0.62, 0.34)], 1)
    p.sheet(rrect(2.5, 1.12, 0.12, 0.1, -0.14), PETROL, t=0.06, mat=CARD, bevel=0.02)
    p.neon([(x - 0.1, z) for x, z in pot], "#ffb347", r=0.03, y=-0.05, closed=True, glow=6)
    calm(p)
    p.neon([(-0.68, 0.52), (-0.92, 0.50), (-0.98, 0.26), (-0.72, 0.10)], "#ffb347", r=0.03, y=-0.05, glow=6, clips=False)
    calm(p)
    for k in range(2):
        p.neon([(1.02 + 0.13 * k, 0.72 + 0.03 * k), (0.96 + 0.13 * k, 0.82), (1.06 + 0.13 * k, 0.90)], CYAN, r=0.018, y=-0.05, glow=6, clips=False)
        calm(p)
    p.group(m)
    E.put(p, y, 5.78, 0.30)
    yield p


def found():
    """The shelf for everything that has been found. It is not a large shelf."""
    x, y, _, _ = mark_at("hall.secret")
    p = Round(1365)
    S.box(p, x - 1.0, x + 1.0, 0.0, 0.16, 0.0, 0.17, WALNUT, WOOD, "fulr")
    E.box(p, y - 1.15, y + 1.15, 1.55, 1.63, 0, 0.19, PINE, WOOD, "fudlr", lit="fu")
    for u in (y - 0.85, y + 0.85):
        E.box(p, u - 0.03, u + 0.03, 1.30, 1.55, 0, 0.13, BRASS, TIN, "flrd", lit="f")
    E.print(p, "found", y, 2.60, 0.72, 0.085, -2)
    q = E.at(y, 3.32, 0.0)
    p.wire([q, q + Vector((-0.20, 0, 0.10)), q + Vector((-0.42, 0, 0.02))], 0.03, BRASS, TIN, k=5)
    lathe(p, [(0.05, 0.12, TEAL, PLASTIC), (0.24, -0.06, TEAL, PLASTIC), (0.22, -0.06, CREAM, PLASTIC), (0.0, 0.06)][::-1], 12).move(q.x - 0.44, q.y, q.z - 0.06)
    p.bulb(q.x - 0.44, q.z - 0.10, 0.075, AMBER, q.y, 6)
    # one spider lives here: its web says how often somebody comes
    c = E.at(y + 1.15, 1.66, 0.02)
    for i in range(5):
        a = math.radians(90 * i / 4)
        p.wire([c, c + Vector((0, -math.cos(a) * 0.75, math.sin(a) * 0.75))], 0.006, "#d9dde4", KNIT, k=3)
    for k in range(4):
        r = 0.18 + 0.17 * k
        p.wire([c + Vector((0, -math.cos(math.radians(90 * i / 4)) * r, math.sin(math.radians(90 * i / 4)) * r)) for i in range(5)], 0.005, "#d9dde4", KNIT, k=3)
    yield p


def guide():
    """Follow the yellow line. The green one is lost itself."""
    p = Round(1366)

    def line_(pts, w, c, z=0.014):
        P = [Vector((a, b)) for a, b in pts]
        n = len(P)
        side = []
        for i in range(n):
            a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
            d = (b - a).normalized()
            m = Vector((-d.y, d.x)) * w / 2
            side.append((P[i] - m, P[i] + m))
        for (a, b), (c_, d) in zip(side, side[1:]):
            quad(p, (a.x, a.y, z), (c_.x, c_.y, z), (d.x, d.y, z), (b.x, b.y, z), c, PAPER, UPW, off=(0, 0))

    def tip(x, y, deg, c, z=0.016, k=1.0):
        a = math.radians(deg)
        f, r_ = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        o = Vector((x, y))
        q = [o + f * 0.62 * k, o - f * 0.22 * k + r_ * 0.50 * k, o - f * 0.22 * k - r_ * 0.50 * k]
        quad(p, (*q[0], z), (*q[1], z), (*q[2], z), (*q[2], z), c, PAPER, UPW)
    Y = "#d9a232"
    line_([(-3.6, 6.3), (-6.0, 6.0), (-11.6, 6.0), (-12.6, 6.3), (-13.0, 7.2), (-13.0, 8.0)], 0.30, Y)
    for x in (-5.2, -7.6, -10.0):
        tip(x, 6.0 if x < -5.5 else 6.1, 180, Y)
    tip(-13.0, 7.3, 90, Y)
    line_([(-13.0, 11.1), (-13.0, 16.9)], 0.30, Y, 2.012)
    tip(-13.0, 13.8, 90, Y, 2.014)
    line_([(-13.0, 20.1), (-13.2, 20.6), (-13.9, 20.7), (-15.0, 19.6), (-16.2, 18.5), (-17.2, 18.1), (-20.2, 18.0), (-21.0, 18.3), (-21.2, 19.2)], 0.30, Y)
    tip(-15.4, 19.24, 222, Y)
    tip(-18.6, 18.05, 180, Y)
    tip(-21.2, 19.05, 90, Y)
    G = "#3f9a86"
    c = Vector((8.6, 22.4))
    spiral = [(-10.2, 21.6), (-7.0, 22.9), (-3.0, 23.3), (2.0, 23.2), (6.0, 23.9)] + [(c.x + math.cos(math.radians(90 - 24 * i)) * (1.75 - 0.042 * i), c.y + math.sin(math.radians(90 - 24 * i)) * (1.60 - 0.040 * i)) for i in range(38)]
    line_(spiral, 0.20, G)
    tip(-6.0, 23.05, 12, G, k=0.75)
    tip(1.0, 23.2, 0, G, k=0.75)
    for body, x, y, z, size in (("MOON POST", -7.6, 4.75, 0.014, 0.85), ("sorry", 8.62, 22.18, 0.016, 0.44)):
        m = p.mark()
        p.text(body, size, Y if size > 0.5 else G, 0, "BarlowCondensed-Bold" if size > 0.5 else "GochiHand-Regular", 0, 0, 0, res=1)
        p.group(m).lay(x, y, z)
    yield p


def litter():
    """Letters that did not make it to a hole. Not one of them has given up."""
    p = Round(1367)
    r = random.Random(31)
    solids = [solid(k) for k in plan.belongs("night_c") if k.startswith("hall.") and k != "hall.floor"]
    k = 0
    while k < 58:
        x, y = r.uniform(-22.2, 22.2), r.uniform(0.7, 41.2)
        if any(a - 0.75 < x < b + 0.75 and c - 0.75 < y < d + 0.75 and z0 < 1.0 for a, b, c, d, z0, _ in solids) or (abs(x) < 6.5 and y < 8.2) or r.random() < 0.35 * (17 < y < 24):
            continue
        envelope(p, x, y, 0.018 + 0.0007 * k, r.choice((0.75, 0.9, 1.0)), None, r.uniform(0, 360), (0.0, 0.0), r)
        k += 1
    yield p


def pipes():
    """Under the arches: what the Office breathes and drinks."""
    low = lambda x: vault(x) - 1.55 - 2.3 * (1 - (x / 23) ** 2) - 0.17
    p = Round(1390)
    for x, r_, c, mt in ((4.1, 0.46, "#8f3f4a", PLASTIC), (5.15, 0.30, "#d8c79c", PLASTIC), (5.75, 0.17, "#b8683a", TIN)):
        z = low(5.0) - r_ - 0.05
        p.wire([(x, 0.0, z), (x, 41.0, z)], r_, c, mt, k=10)
        for y in (2.4,) + RIB + (38.6,):
            p.stick((x, y - 0.22, z), (x, y + 0.22, z), r_ * 1.2, shade(c, 0.6), 10, TIN)
        for y in RIB:
            p.stick((x, y, z + r_), (x, y, low(x) + 0.1), 0.05, WIRE, 5, TIN)
    yield p
    p = Round(1391)                                             # an air duct with grilles
    x, z = 14.4, low(14.4) - 1.05
    for i in range(10):
        a, b = 41.0 * i / 10, 41.0 * (i + 1) / 10
        block(p, x - 0.85, x + 0.85, a + 0.03, b - 0.03, z, z + 1.0, shade("#8b98a0", p.rng.uniform(0.92, 1.06)), TIN, "ewbns", lit="ewb")
        block(p, x - 0.92, x + 0.92, b - 0.08, b + 0.08, z - 0.06, z + 1.06, shade("#8b98a0", 0.7), TIN, "ewbns", lit="ewb")
        if i % 3 == 1:
            for k in range(6):
                block(p, x - 0.55, x + 0.55, a + 1.0 + 0.32 * k, a + 1.16 + 0.32 * k, z - 0.05, z - 0.01, WIRE, PLASTIC, "bns", lit="b")
    for y in RIB:
        for s_ in (-0.7, 0.7):
            p.stick((x + s_, y, z + 1.0), (x + s_, y, low(x) + 0.1), 0.05, WIRE, 5, TIN)
    yield p


SUNWAY = Vector((0.52, 0.74, -0.96)).normalized()               # the way the big lamp shines


def shafts():
    """The evening, standing in the dust under every opening."""
    p = Round(1395)
    for i, j in OPEN:
        xm, ym = (FACET[i] + FACET[i + 1]) / 2, (BAY[j][0] + BAY[j][1]) / 2
        for dy in (-2.3, 0.0, 2.3):
            for dx in (-1.2, 1.2):
                a = Vector((xm + dx, ym + dy, vault(xm + dx) + 0.4))
                t = min((a.z - 0.4) / -SUNWAY.z, (41.8 - a.y) / SUNWAY.y)
                sunbeam(p, a, a + SUNWAY * t, 2.3, "#ffdba6", 0.040, 0.7)
    for y0, y1 in BAY[:4]:
        for dy in (-0.75, 0.75):
            a = Vector((-23.4, (y0 + y1) / 2 + dy, 11.6))
            sunbeam(p, a, a + SUNWAY * min((a.z - 0.3) / -SUNWAY.z, (41.8 - a.y) / SUNWAY.y), 1.7, "#ffd59a", 0.055, 0.7)
    for x in (-19.7, -13.3, -6.9, 6.9, 13.3):
        a = Vector((x, -0.4, 11.6))
        sunbeam(p, a, a + SUNWAY * min((a.z - 0.3) / -SUNWAY.z, (22.6 - a.x) / SUNWAY.x), 1.9, "#ffd59a", 0.055, 0.7)
    yield p


BEACONS = [(-9.6, 16.06, 1.12), (3.6, 16.06, 1.12), (12.4, 16.06, 1.12), (20.4, 11.94, 1.12), (-14.0, 24.94, 1.12), (3.4, 24.94, 1.12), (19.6, 24.94, 1.12), (-15.5, 37.7, 8.24), (-6.5, 37.7, 8.24), (6.5, 37.7, 8.24), (15.5, 37.7, 8.24)]


def beacons():
    """Cages for the lamps nobody wants to see lit."""
    p = Round(1370)
    for x, y, z in BEACONS:
        p.tube(0.05, 0.42, BRASS, 7, mat=TIN).move(x, y, z - 0.03)
        lathe(p, [(0.20, 0.38, WIRE, TIN), (0.21, 0.46, WIRE, TIN), (0.0, 0.46)], 10).move(x, y, z)
        for i in range(5):
            a = math.tau * i / 5
            p.wire([(x + math.cos(a) * 0.20, y + math.sin(a) * 0.20, z + 0.45), (x + math.cos(a) * 0.21, y + math.sin(a) * 0.21, z + 0.72), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, z + 0.88), (x, y, z + 0.92)], 0.016, STEEL, TIN, k=4)
        p.wire([(x + math.cos(math.tau * i / 10) * 0.215, y + math.sin(math.tau * i / 10) * 0.215, z + 0.66) for i in range(10)], 0.016, STEEL, TIN, closed=True, k=4)
    yield p


# the wire over everybody's heads: once round the hall
LINE_Z = 12.6
LINE = [(-20.4, 5.2), (-18.0, 2.6), (18.0, 2.6), (20.4, 5.2), (20.4, 37.0), (18.0, 39.6), (-18.0, 39.6), (-20.4, 37.0)]


COGS = ((E, 13.3, 6.95), (E, 26.3, 6.95), (W, 13.3, 6.95))       # wall, along it, height of the larger wheel


def overhead():
    p = Round(1379)
    for W_, y, z in COGS:                                       # what the cogs sit on, and the shaft down to the belt
        for u, v in ((y, z), (y + 1.62, z - 0.72)):
            p.stick(W_.at(u, v, 0), W_.at(u, v, 0.30), 0.12, WIRE, 8, TIN)
        W_.box(p, y - 0.09, y + 0.09, 5.5, z, 0.02, 0.10, BRASS, TIN, "flr", lit="f")
    yield p
    p = Round(1380)
    L = [Vector((x, y, LINE_Z)) for x, y in LINE]
    for a, b in zip(L, L[1:] + L[:1]):
        p.wire([a, b], 0.035, STEEL, TIN, k=5)
    for i, q in enumerate(L):                                   # a wheel at every bend, hung from the roof
        c = Vector((0, 21, LINE_Z)) - Vector((q.x * 0, 0, 0))
        d = (Vector((0, 21, 0)) - Vector((q.x, q.y, 0))).normalized()
        o = q + d * 0.42
        lathe(p, [(0.42, -0.05, BRASS, TIN), (0.36, 0.0, BRASS, TIN), (0.42, 0.05, BRASS, TIN), (0.10, 0.07, BRASS, TIN), (0.0, 0.07)], 14).move(o.x, o.y, LINE_Z)
        p.stick((o.x, o.y, LINE_Z), (o.x, o.y, vault(o.x) - 0.2), 0.045, WIRE, 5, TIN)
    yield p


# =================================================================================================================================
# Furniture
# =================================================================================================================================
def letter_pile(p, x, y, z, w, d, n, r, lean=0.0):
    """Letters stacked by somebody who meant to come back."""
    cols = ("#f3e6cc", "#f8f1e0", "#e9d3b0", "#f1c9c2", "#c9dbe8", "#d8c39a")
    rows = []
    zz = z
    tones = []
    for i in range(n):
        a = math.radians(r.uniform(-7, 7))
        ox, oy = x + r.uniform(-0.03, 0.03) + lean * i, y + r.uniform(-0.03, 0.03)
        ring_ = [(ox + u * math.cos(a) - v * math.sin(a), oy + u * math.sin(a) + v * math.cos(a)) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
        h = r.uniform(0.022, 0.05)
        rows += [[(*q, zz) for q in ring_], [(*q, zz + h) for q in ring_]]
        tones += [r.choice(cols), "#6a4a36"]
        zz += h
    V = [[p.bm.verts.new(q) for q in row] for row in rows]
    for i in range(len(V) - 1):
        c = lin(shade(tones[i], 0.92))
        for e in range(4):
            f = p.bm.faces.new((V[i][e], V[i][(e + 1) % 4], V[i + 1][(e + 1) % 4], V[i + 1][e]))
            f[p.edge] = 0
            for lo in f.loops:
                lo[p.col] = (c[0], c[1], c[2], PAPER / 32.0)
                lo[p.uv].uv = (lo.vert.co.x * 0.2, lo.vert.co.z * 0.2)
    f = p.bm.faces.new(V[-1])
    p._paint((f,), tones[-2], PAPER)
    p.last, p.glast = [v for row in V for v in row], []
    return zz


def envelope(p, x, y, z, w=0.95, name=None, yaw=0.0, tip=(0.0, 0.0), r=None, under=False):
    """One letter lying about: a sheet with a print, both sides."""
    r = r or p.rng
    name = name or r.choice(("env_a", "env_b", "env_c", "env_d", "env_e"))
    asp = kit.DECALS[name][4]
    h = w / asp
    c = {"env_a": "#f3e6cc", "env_b": "#f8f5ee", "env_c": "#cfa268", "env_d": "#f0a9a4", "env_e": "#dfe9ea"}[name]
    m = p.mark()
    quad(p, (-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), c, PAPER, UPW)
    if under:
        quad(p, (-w / 2, -h / 2, -0.006), (w / 2, -h / 2, -0.006), (w / 2, h / 2, -0.006), (-w / 2, h / 2, -0.006), shade(c, 0.88), PAPER, (0, 0, -1))
    stick_print(p, name, (0, 0, 0.010), (1, 0, 0), (0, 1, 0), h, w)
    p.group(m)
    if tip[0]:
        p.turn(tip[0], "X")
    if tip[1]:
        p.turn(tip[1], "Y")
    return p.turn(yaw, "Z").move(x, y, z)


def drift(seed, x, y, rx, ry, h, n, flat=0.35, keep=None):
    """A heap of letters nobody could deliver: soft, wide, no edge. h: how high in the middle."""
    r = random.Random(seed)
    k = 0
    for part in range(0, n, 60):
        p = Round(seed + part)
        for i in range(min(60, n - part)):
            a, q = r.uniform(0, math.tau), math.sqrt(r.random())
            px, py = x + math.cos(a) * q * rx, y + math.sin(a) * q * ry
            if keep and not keep(px, py):
                continue
            z = 0.02 + h * max(0.0, 1 - q ** 1.7) * r.uniform(0.35, 1.0)
            t = min(1.0, z / 0.25)
            envelope(p, px, py, z + 0.02 + 0.12 * flat * t, r.choice((0.8, 0.95, 1.05, 1.2)), None, r.uniform(0, 360), (r.gauss(0, 13) * t, r.gauss(0, 13) * t), r)
        yield p


def desk(id, seed, front, side=1):
    """A desk somebody left a while ago. front: the wall-like way its front looks."""
    x0, x1, y0, y1, _, zt = solid(id)
    p = Round(seed)
    block(p, x0, x1, y0, y1, zt - 0.13, zt, "#a5663c", WOOD, "nsewtb", top="#b27445")
    block(p, x0 + 0.5, x1 - 0.5, y0 + 0.35, y1 - 0.35, zt, zt + 0.015, PETROL, DENIM, "t", top="#1f5a62")
    for a, b in ((x0 + 0.08, x0 + 1.05), (x1 - 1.05, x1 - 0.08)):
        block(p, a, b, y0 + 0.08, y1 - 0.08, 0.10, zt - 0.13, OAK, WOOD, "nsew")
        block(p, a + 0.05, b - 0.05, y0 + 0.13, y1 - 0.13, 0, 0.10, WIRE, PLASTIC, "nsew")
    yb = y1 - 0.12 if front.out > 0 else y0 + 0.12
    if front.axis == "x":
        block(p, x0 + 1.05, x1 - 1.05, min(yb, yb - 0.08 * front.out), max(yb, yb - 0.08 * front.out), 0.25, zt - 0.13, "#7a4a30", WOOD, "ns")
    B = Wall("x", y0 + 0.08 if front.out > 0 else y1 - 0.08, -front.out)
    for a in (x0 + 0.08, x1 - 1.05):
        for i, (c, d) in enumerate(((0.14, 0.50), (0.54, 0.90), (0.94, 1.28))):
            B.box(p, a + 0.06, a + 0.91, c, d, 0, 0.05, shade("#b27445", p.rng.uniform(0.9, 1.08)), WOOD, "fudlr", lit="f")
            stud(p, B.at(a + 0.485, (c + d) / 2, 0.05), B.n, 0.05, BRASS, 8, 0.06)
    return p


def typewriter(p, x, y, z, yaw):
    """It goes on typing by itself: the carriage is a prop."""
    m = p.mark()
    ext(p, [(-0.62, 0.0), (-0.62, 0.10), (-0.10, 0.34), (-0.06, 0.52), (0.42, 0.52), (0.48, 0.40), (0.48, 0.0)], -0.62, 0.62, "#2f3d4a", PLASTIC)
    for row in range(4):
        for i in range(10):
            k = p.rng.random()
            u, v = -0.50 + 0.108 * i + 0.02 * row, -0.55 + 0.115 * row
            p.tube(0.042, 0.07, CREAM if k > 0.08 else CORAL, 6, mat=PLASTIC, lid="#f3e8cf" if k > 0.08 else CORAL).move(u, v, 0.115 + 0.062 * row)
    for s in (-1, 1):
        p.tube(0.16, 0.10, WIRE, 12, mat=TIN).move(s * 0.30, 0.12, 0.52)
    p.sheet(rect(0.62, 0.10, 0, 0.36), BRASS, t=0.02, mat=TIN, bevel=0.005).move(0, -0.12, 0)
    p.group(m).turn(yaw - 180, "Z")
    return p.move(x, y, z)


def desk_lamp(p, x, y, z, yaw=0.0, color="#1f7a6a"):
    """Brass, with a long green shade."""
    m = p.mark()
    lathe(p, [(0.28, 0, BRASS, TIN), (0.28, 0.05, BRASS, TIN), (0.08, 0.12, BRASS, TIN), (0.04, 0.2, BRASS, TIN), (0.04, 0.86)], 12)
    ext(p, [(-0.24, 0.78), (-0.20, 0.92), (-0.10, 1.02), (0.0, 1.05), (0.10, 1.02), (0.20, 0.92), (0.24, 0.78)][::-1], -0.52, 0.52, color, PLASTIC)
    ext(p, [(-0.23, 0.78), (-0.19, 0.90), (0.0, 1.02), (0.19, 0.90), (0.23, 0.78)], -0.51, 0.51, "#ffe9b0", PLASTIC, ends=False)
    p.neon([(-0.38, 0.0, 0.88), (0.38, 0.0, 0.88)], "#ffc060", r=0.055, glow=7, clips=False)
    calm(p)
    p.group(m).turn(yaw, "Z")
    return p.move(x, y, z)


def mug(p, x, y, z, color=CORAL):
    """Tea. Cold."""
    m = p.mark()
    lathe(p, [(0.15, 0, color, PLASTIC), (0.17, 0.03, color, PLASTIC), (0.18, 0.36, color, PLASTIC), (0.155, 0.36, color, PLASTIC), (0.15, 0.29, "#6b4326", PLASTIC), (0.0, 0.29)], 14)
    p.wire([(0.17, 0, 0.28), (0.28, 0, 0.26), (0.29, 0, 0.12), (0.17, 0, 0.08)], 0.03, color, PLASTIC, k=6)
    p.stick((0.02, 0.02, 0.26), (0.05, 0.10, 0.62), 0.018, STEEL, 5, TIN)
    p.wire([(-0.15, 0.0, 0.36), (-0.20, -0.02, 0.30), (-0.21, -0.03, 0.16)], 0.008, CREAM, KNIT, k=3)
    p.sheet(rect(0.09, 0.09, -0.21, 0.06), MUST, t=0.0, mat=PAPER, back=True).move(0, -0.035, 0)
    return p.group(m).move(x, y, z)


def chair(p, x, y, yaw):
    m = p.mark()
    p.tube(0.55, 0.12, SHAWL, 16, mat=KNIT, lid=SHAWL).move(0, 0, 0.92)
    p.tube(0.09, 0.8, STEEL, 8, mat=TIN).move(0, 0, 0.14)
    for i in range(5):
        a = math.tau * i / 5
        bar(p, (0, 0, 0.16), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.10), 0.09, 0.08, WIRE, TIN)
    bar(p, (0, 0.45, 0.95), (0, 0.62, 1.6), 0.12, 0.05, BRASS, TIN, (0, 1, 0))
    p.sheet(rrect(1.0, 0.62, 0.18, 0, 1.50), "#a5663c", t=0.10, mat=WOOD, bevel=0.04, back=True).move(0, 0.58, 0)
    return p.group(m).turn(yaw - 180, "Z").move(x, y, 0)


def desks():
    x0, x1, y0, y1, _, z = solid("hall.desk_a")
    F = Wall("x", y1 - 0.12, 1)
    p = desk("hall.desk_a", 1400, F)
    F.print(p, "complaints", (x0 + x1) / 2, 0.78, 0.66, 0.02)
    yield p
    p = Round(1401)
    typewriter(p, -18.5, 4.75, z, 180)
    r = random.Random(3)
    letter_pile(p, -17.35, 4.35, z + 0.05, 0.62, 0.42, 34, r, 0.004)
    for u, body in ((-17.35, "IN"), (-19.85, "OUT")):               # one tray is full, the other has a spider
        block(p, u - 0.42, u + 0.42, 4.04, 4.66, z, z + 0.05, BRASS, TIN, "nsewt", lit="t")
        m = p.mark()
        p.sheet(rect(0.42, 0.2, 0, 0), CREAM, t=0.015, mat=PAPER, bevel=0)
        p.text(body, 0.19, INK, 0, "BarlowCondensed-Bold", 0, -0.006, 0.03, res=0)
        p.group(m).face(0, u, 4.70, z + 0.02)
    desk_lamp(p, -19.7, 5.5, z, 8)
    mug(p, -18.95, 5.55, z)
    chair(p, -18.6, 4.22, 0)
    yield p
    x0, x1, y0, y1, _, z = solid("hall.desk_b")
    F = Wall("x", y0 + 0.12, -1)
    p = desk("hall.desk_b", 1410, F)
    F.print(p, "thinks", (x0 + x1) / 2, 0.78, 0.62, 0.02)
    yield p
    p = Round(1411)
    desk_lamp(p, 19.6, 20.7, z, -12, MUST)
    letter_pile(p, 17.05, 20.6, z, 0.62, 0.42, 22, r)
    letter_pile(p, 17.0, 19.75, z, 0.62, 0.42, 9, r)
    telephone(p, 18.5, 20.0, z)
    mug(p, 19.7, 19.7, z, TEAL)
    chair(p, 18.4, 20.78, 180)
    yield p


def telephone(p, x, y, z):
    """Off the hook. Somebody is still explaining something."""
    m = p.mark()
    ext(p, [(-0.40, 0.0), (-0.38, 0.12), (-0.06, 0.34), (0.16, 0.36), (0.34, 0.10), (0.34, 0.0)], -0.36, 0.36, "#8c1c30", PLASTIC)
    q = p.mark()
    lathe(p, [(0.21, 0, GOLD, TIN), (0.21, 0.03, GOLD, TIN), (0.08, 0.03, CREAM, PAPER), (0.0, 0.035)], 14)
    for i in range(9):
        a = math.radians(-50 + 32 * i)
        p.tube(0.03, 0.012, WIRE, 6, mat=PLASTIC).move(math.cos(a) * 0.145, math.sin(a) * 0.145, 0.028)
    p.group(q).turn(34, "X").move(0, -0.22, 0.25)
    for s in (-1, 1):
        block(p, s * 0.27 - 0.03, s * 0.27 + 0.03, -0.02, 0.18, 0.34, 0.46, GOLD, TIN, "nsewt", lit="t")
    p.group(m).turn(12, "Z").move(x, y, z)
    m = p.mark()
    p.wire([(-0.30, 0, 0.05), (-0.18, 0, 0.12), (0.18, 0, 0.12), (0.30, 0, 0.05)], 0.05, "#8c1c30", PLASTIC, k=7)
    for s in (-1, 1):
        lathe(p, [(0.0, -0.03), (0.11, -0.03, "#8c1c30", PLASTIC), (0.11, 0.05, "#8c1c30", PLASTIC), (0.05, 0.08, "#8c1c30", PLASTIC), (0.0, 0.08)], 10).move(s * 0.30, 0, 0)
    p.group(m).turn(62, "Z").move(x + 0.72, y - 0.12, z + 0.04)
    pts = [(x + 0.34 + 0.02 * i, y + 0.10 + 0.05 * math.sin(i * 2.1), z + 0.05 + 0.05 * abs(math.cos(i * 2.1))) for i in range(12)]
    p.wire(pts, 0.022, WIRE, PLASTIC, k=4)
    return p


# --- parcels, trunks and other things to hide behind ---------------------------------------------------------------------------------------------
def rope(p, x, y, z, w, d, h, color=CREAM, r=0.028, bow=True):
    """String round a parcel, both ways, and a bow."""
    o = 0.02
    p.wire([(x, y - d / 2 - o, z), (x, y - d / 2 - o, z + h + o), (x, y + d / 2 + o, z + h + o), (x, y + d / 2 + o, z)], r, color, KNIT, k=5)
    p.wire([(x - w / 2 - o, y, z), (x - w / 2 - o, y, z + h + o), (x + w / 2 + o, y, z + h + o), (x + w / 2 + o, y, z)], r, color, KNIT, k=5)
    if bow:
        for s in (-1, 1):
            p.wire([(x, y, z + h + 0.05), (x + s * 0.18, y + 0.08, z + h + 0.20), (x + s * 0.36, y + 0.10, z + h + 0.10), (x + s * 0.22, y + 0.02, z + h + 0.04), (x, y, z + h + 0.05)], r * 0.9, color, KNIT, k=5)
            p.wire([(x, y, z + h + 0.05), (x + s * 0.12, y - 0.18, z + h + 0.05), (x + s * 0.20, y - 0.34, z + h + 0.03)], r * 0.9, color, KNIT, k=5)
    return p


def crates():
    # a sack on wheels: number nine of eight
    x0, x1, y0, y1, _, zt = solid("hall.crate_a")
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    p = Round(1500)
    w, d = x1 - x0, y1 - y0
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.tube(0.24, 0.14, WIRE, 12, mat=PLASTIC, axis="X").move(x + sx * (w / 2 - 0.28) - 0.07, y + sy * (d / 2 - 0.30), 0.24)
            p.tube(0.055, zt - 0.34, BRASS, 8, mat=TIN).move(x + sx * (w / 2 - 0.06), y + sy * (d / 2 - 0.06), 0.34)
    block(p, x0, x1, y0, y1, 0.34, 0.46, WIRE, TIN, "nsewb")
    rows = [(0.46, 0.94), (0.75, 1.0), (1.2, 0.985), (1.7, 0.97), (2.0, 1.0)]
    n = 6
    sides = []
    for k, (z, f) in enumerate(rows):
        a, b = w / 2 * f - 0.02, d / 2 * f - 0.02
        pts = [(-a + 2 * a * i / n, -b) for i in range(n)] + [(a, -b + 2 * b * i / n) for i in range(n)] + [(a - 2 * a * i / n, b) for i in range(n)] + [(-a, b - 2 * b * i / n) for i in range(n)]
        o = [math.sin(i * 2.6 + k) * 0.035 if 0 < k < len(rows) - 1 else 0 for i in range(4 * n)]
        sides.append([p.bm.verts.new((x + u * (1 + o[i] * 0.5), y + v * (1 + o[i] * 0.5), z + (0.05 * math.sin(i * 1.7) if k == len(rows) - 1 else 0))) for i, (u, v) in enumerate(pts)])
    c = lin("#d3b27c")
    for A, B in zip(sides, sides[1:]):
        for i in range(4 * n):
            j = (i + 1) % (4 * n)
            f = p.bm.faces.new((A[i], A[j], B[j], B[i]))
            f.smooth = True
            for l in f.loops:
                q = l.vert.co
                l[p.col] = (c[0], c[1], c[2], DENIM / 32.0)
                l[p.uv].uv = ((q.x if i // n in (0, 2) else q.y) / 6, q.z / 6)
    p.wire([v.co + Vector((0, 0, 0.02)) for v in sides[-1]], 0.06, SHAWL, KNIT, closed=True, k=6)
    p.wire([(x0 + 0.06, y0 + 0.06, zt), (x1 - 0.06, y0 + 0.06, zt), (x1 - 0.06, y1 - 0.06, zt), (x0 + 0.06, y1 - 0.06, zt)], 0.055, BRASS, TIN, closed=True, k=7)
    stick_print(p, "sack", (x0 - 0.025, y, 1.25), (0, -1, 0), UPW, 1.0)
    stick_print(p, "sack", (x, y1 + 0.03, 1.25), (-1, 0, 0), UPW, 1.0)
    stick_print(p, "sack", (x, y0 - 0.03, 1.25), (1, 0, 0), UPW, 1.0)
    yield p
    p = Round(1501)
    r = p.rng
    for i in range(46):
        a, q = r.uniform(0, math.tau), math.sqrt(r.random())
        envelope(p, x + math.cos(a) * q * (w / 2 - 0.3), y + math.sin(a) * q * (d / 2 - 0.3), 1.92 + 0.42 * (1 - q * q) * r.uniform(0.4, 1.0), r.choice((0.85, 1.0, 1.1)), None, r.uniform(0, 360), (r.gauss(0, 16), r.gauss(0, 16)))
    yield p
    # the most travelled parcel in town, and who is with it
    p = Round(1510)
    x0, x1, y0, y1, _, h = solid("hall.crate_b")
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    crate(p, "hall.crate_b", "#c8a05e", labels=(
        ("s", "forwarded", -0.35, 0.22, 1.15, -4), ("s", "rts", 0.42, 0.55, 0.52, 8), ("s", "too_late", 0.50, -0.30, 0.30, -6), ("s", "together", 0.62, -0.70, 0.34, 2), ("s", "stamp_moon", 0.80, 0.10, 0.50, 5), ("s", "fragile", -0.35, -0.62, 0.42, 3),
        ("w", "ship_label", 0.15, 0.30, 0.95, 5), ("w", "unknown", -0.30, -0.35, 0.34, -9), ("w", "this_way_up", 0.62, -0.45, 0.85, 180), ("w", "too_late", -0.45, 0.70, 0.28, 12),
        ("e", "this_way_up", -0.35, 0.25, 1.1, 0), ("e", "rts", 0.30, -0.45, 0.55, -7), ("e", "stamp_moon", 0.62, 0.55, 0.5, -4),
        ("n", "barcode", -0.40, 0.45, 0.55, 2), ("n", "fragile", 0.30, 0.10, 0.60, -5), ("n", "unknown", -0.2, -0.45, 0.40, 6), ("t", "postmark_big", 0.35, 0.45, 0.8, 20)))
    rope(p, x, y, 0.0, x1 - x0, y1 - y0, h, "#f0e2c0", 0.035)
    yield p
    p = Round(1511)
    x0, x1, y0, y1, _, h = solid("hall.crate_c")
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    crate(p, "hall.crate_c", "#d9b071", tape="#b98a50", labels=(("e", "barcode", 0.35, -0.5, 0.30, 4), ("n", "this_way_up", 0.3, 0.0, 0.7, 0), ("s", "together", 0.05, -0.62, 0.30, -3)))
    p.eye(x - 0.30, 0.92, 0.23, y0 - 0.01, iris="#2f9f7e")
    p.eye(x + 0.32, 0.98, 0.29, y0 - 0.01, iris="#d29a36")
    rope(p, x, y, 0.0, x1 - x0, y1 - y0, h, SHAWL, 0.03)
    yield p
    # a cabinet of cards: who wrote to whom, and what came of it
    yield from cabinet()
    yield from trunk()


def cabinet():
    x0, x1, y0, y1, _, h = solid("hall.crate_d")
    p = Round(1520)
    block(p, x0, x1, y0, y1, 0, 0.16, WALNUT, WOOD, "nsew")
    block(p, x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, 0.16, h - 0.12, OAK, WOOD, "nsew")
    block(p, x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, h - 0.12, h, "#a5663c", WOOD, "nsewtb")
    for W_ in (Wall("x", y0 + 0.05, -1), Wall("y", x0 + 0.05, -1)):
        a0, a1 = (x0, x1) if W_.axis == "x" else (y0, y1)
        n = 5
        w = (a1 - a0 - 0.2) / n
        for j in range(5):
            for i in range(n):
                a = a0 + 0.1 + w * i
                z = 0.24 + 0.42 * j
                pull = 0.55 if (i, j) in ((1, 3), (3, 1)) and W_.axis == "x" else 0.03
                W_.box(p, a + 0.025, a + w - 0.025, z, z + 0.38, 0, pull, shade("#b27445", p.rng.uniform(0.88, 1.1)), WOOD, "flrud" if pull < 0.1 else "flrd", lit="f")
                W_.box(p, a + 0.12, a + w - 0.12, z + 0.20, z + 0.31, pull, pull + 0.015, "#f0e2c0", PAPER, "f")
                stud(p, W_.at(a + w / 2, z + 0.10, pull), W_.n, 0.04, BRASS, 6, 0.05)
                if pull > 0.1:
                    for k in range(7):
                        W_.box(p, a + 0.05, a + w - 0.05, z + 0.12, z + 0.40 + 0.03 * (k % 3), 0.05 + 0.07 * k, 0.06 + 0.07 * k, (CREAM, "#f1c9c2", "#c9dbe8")[k % 3], PAPER, "fu")
    yield p
    p = Round(1521)
    letter_pile(p, x0 + 0.7, y0 + 0.8, h, 0.7, 0.5, 14, p.rng)
    p.ball(0.34, "#3f7f9a", 14, 10, PLASTIC, stripes=None).move(x0 + 1.9, y0 + 0.9, h + 0.62)
    p.wire([(x0 + 1.9 + math.cos(math.radians(a)) * 0.40, y0 + 0.9, h + 0.62 + math.sin(math.radians(a)) * 0.40) for a in range(-80, 101, 20)], 0.03, BRASS, TIN, k=5)
    lathe(p, [(0.24, 0, BRASS, TIN), (0.22, 0.05, BRASS, TIN), (0.05, 0.10, BRASS, TIN), (0.04, 0.26)], 10).move(x0 + 1.9, y0 + 0.9, h)
    for a, t, s in ((20, 30, 0.13), (110, -10, 0.16), (200, 20, 0.12), (290, -25, 0.10), (330, 45, 0.09)):
        q = Vector((math.cos(math.radians(a)) * math.cos(math.radians(t)), math.sin(math.radians(a)) * math.cos(math.radians(t)), math.sin(math.radians(t))))
        stud(p, Vector((x0 + 1.9, y0 + 0.9, h + 0.62)) + q * 0.32, q, s, "#c9a55c", 7, 0.03, CORK)
    yield p


def trunk():
    """It was going to be away for a week."""
    x0, x1, y0, y1, _, h = solid("hall.crate_e")
    p = Round(1530)
    c = "#7a3f3a"
    block(p, x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, 0.05, h * 0.62, c, DENIM, "nsew")
    block(p, x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, h * 0.64, h, shade(c, 1.1), DENIM, "nsewt")
    for z in (0.05, h * 0.60, h - 0.13):
        for W_, a, b in ((Wall("x", y0 + 0.03, -1), x0, x1), (Wall("x", y1 - 0.03, 1), x0, x1), (Wall("y", x0 + 0.03, -1), y0, y1), (Wall("y", x1 - 0.03, 1), y0, y1)):
            W_.box(p, a, b, z, z + 0.13, 0, 0.035, PINE, WOOD, "fud", lit="f")
    for x in (x0 + 0.5, x1 - 0.5):
        block(p, x - 0.09, x + 0.09, y0 - 0.01, y1 + 0.01, h, h + 0.02, "#c9a062", DENIM, "nst", lit="t")
        for W_ in (Wall("x", y0 + 0.03, -1), Wall("x", y1 - 0.03, 1)):
            W_.box(p, x - 0.09, x + 0.09, 0.05, h, 0.03, 0.05, "#c9a062", DENIM, "flr", lit="f")
            W_.box(p, x - 0.13, x + 0.13, h * 0.52, h * 0.72, 0.05, 0.08, BRASS, TIN, "fudlr", lit="f")
    for x in (x0 + 0.03, x1 - 0.03):
        for y in (y0 + 0.03, y1 - 0.03):
            for z in (0.1, h - 0.05):
                p.ball(0.11, BRASS, 8, 5, TIN).move(x, y, z)
    for name, u, z, s, d in (("env_d", x0 + 1.2, 0.72, 0.42, -8), ("postmark_big", x1 - 1.1, 1.50, 0.40, 9), ("stamp_moon", x0 + 1.15, 1.48, 0.40, 12)):
        Wall("x", y0 + 0.03, -1).print(p, name, u, z, s, 0.02, d)
    Wall("y", x1 - 0.03, 1).print(p, "forwarded", (y0 + y1) / 2, 0.75, 0.75, 0.02, 5)
    Wall("y", x0 + 0.03, -1).print(p, "ship_label", (y0 + y1) / 2, 0.75, 0.70, 0.02, -5)
    yield p


# =================================================================================================================================
# What moves: props of the hall
# =================================================================================================================================
def belt_slat():
    """One length of the belt. Origin in the middle of its top."""
    p = Round(1600)
    block(p, -0.47, 0.47, -1.88, 1.88, -0.06, -0.002, "#443a50", DENIM, "tew", top="#4c4159", lit="t")
    for s in (-1, 1):
        block(p, -0.475, 0.475, s * 1.74 - 0.10, s * 1.74 + 0.10, -0.05, 0.010, "#9aa2ae", TIN, "tns", lit="t")
        block(p, -0.10, 0.10, s * 1.74 - 0.10, s * 1.74 + 0.10, 0.0, 0.014, WARN, PAPER, "t")
    for x in (-0.40, 0.40):
        block(p, x - 0.035, x + 0.035, -1.62, 1.62, -0.01, 0.018, "#2d2638", PLASTIC, "tew", lit="t")
    return p


def pk_a():
    p = Round(1610)
    parcel(p, 0, 0, 0, 1.55, 1.25, 0.95, "#c99d58", labels=(("s", "ship_label", -0.1, 0.1, 0.55, 3), ("n", "fragile", 0, 0, 0.35, -4), ("e", "barcode", 0, 0, 0.35), ("w", "env_e", 0, 0, 0.5, 5), ("t", "stamp_moon", 0.55, 0.5, 0.4, 8)))
    return rope(p, 0, 0, 0, 1.55, 1.25, 0.95)


def pk_b():
    """By air."""
    p = Round(1611)
    s = 1.15
    parcel(p, 0, 0, 0, s, s, s, "#f0e4c8", tape=None, labels=(("s", "env_a", 0, 0, 0.55, 4), ("n", "too_late", 0, 0, 0.24, -6), ("e", "env_c", 0, 0, 0.5, -3), ("w", "fragile", 0, 0, 0.3)))
    for W_ in (Wall("x", -s / 2, -1), Wall("x", s / 2, 1), Wall("y", -s / 2, -1), Wall("y", s / 2, 1)):
        for z in (0.03, s - 0.15):
            for i in range(9):
                a = -s / 2 + 0.03 + i * 0.122
                quad(p, W_.at(a, z, 0.012), W_.at(a + 0.07, z, 0.012), W_.at(a + 0.12, z + 0.12, 0.012), W_.at(a + 0.05, z + 0.12, 0.012), "#c9382f" if i % 2 else "#2a5cc0", PAPER, W_.n)
    return p


def pk_c():
    """A hat, going somewhere without its head."""
    p = Round(1612)
    lathe(p, [(0.66, 0, TEAL, CARD), (0.68, 0.62, TEAL, CARD), (0.74, 0.62, CREAM, CARD), (0.74, 0.86, CREAM, CARD), (0.70, 0.90, CREAM, CARD), (0.0, 0.92)], 22)
    for s in (0, 90):
        m = p.mark()
        p.wire([(-0.76, 0, 0), (-0.77, 0, 0.90), (0, 0, 0.95), (0.77, 0, 0.90), (0.76, 0, 0)], 0.035, CORAL, KNIT, k=5)
        p.group(m).turn(s, "Z")
    for s in (-1, 1):
        worm(p, [(0, 0, 0.98), (s * 0.18, 0.05, 1.14), (s * 0.34, 0.05, 1.06), (s * 0.18, 0.0, 0.98), (0, 0, 0.98)], [0.05, 0.06, 0.06, 0.05, 0.04], CORAL, KNIT, 5)
    wrapped(p, "env_d", 0, 0, 0.32, 0.67, 0.42, on=TEAL)
    return p


def pk_d():
    """A tube with a map of a place that has moved."""
    p = Round(1613)
    p.tube(0.36, 1.7, "#c2935a", 16, mat=CARD, axis="X", open_=True).move(-0.85, 0, 0.44)
    soft(p)
    for s in (-1, 1):
        p.tube(0.385, 0.16, "#f3efe4", 16, mat=PLASTIC, axis="X", open_=True).move(s * 0.79 - 0.08, 0, 0.44)
        soft(p)
        p.sheet(circle(0.385, 16), "#f3efe4", t=0, mat=PLASTIC).turn(90 * s, "Z").move(s * 0.87, 0, 0.44)
        block(p, s * 0.5 - 0.07, s * 0.5 + 0.07, -0.42, 0.42, 0, 0.16, PINE, WOOD, "nsewt")
    m = p.mark()
    wrapped(p, "fragile", 0, 0, 0, 0.36, 0.95, on="#c2935a", w=0.42)
    p.group(m).turn(90, "Y").turn(-50, "X").move(0, 0, 0.44)
    return p


def pk_e():
    """Whoever packed this was very careful, and it did not help."""
    p = Round(1614)
    K = "#c99f5c"
    lathe(p, [(0.34, 0, K, CARD), (0.46, 0.44, K, CARD), (0.50, 0.44, K, CARD), (0.50, 0.56, K, CARD), (0.30, 0.60, K, CARD), (0.33, 0.95, K, CARD), (0.32, 1.35, K, CARD), (0.20, 1.62, K, CARD), (0.0, 1.70)], 12, crease=70)
    worm(p, [(0.26, 0, 0.92), (0.52, 0, 0.94), (0.62, 0, 1.08), (0.62, 0, 1.36)], [0.15, 0.15, 0.15, 0.10], K, CARD, 8)
    worm(p, [(-0.26, 0, 1.10), (-0.48, 0, 1.12), (-0.56, 0, 1.24), (-0.56, 0, 1.46)], [0.13, 0.13, 0.13, 0.09], K, CARD, 8)
    r = p.rng
    for i in range(26):
        a, z = r.uniform(0, math.tau), r.uniform(0.75, 1.5)
        q = Vector((math.cos(a), math.sin(a), r.uniform(-0.2, 0.3))).normalized()
        b = Vector((q.x * 0.30, q.y * 0.30, z))
        p.stick(b, b + q * 0.14, 0.014, "#3f8f5a", 4, PLASTIC, r2=0.003)
    for z in (0.98, 1.22):
        p.wire([(math.cos(math.tau * i / 12) * 0.35, math.sin(math.tau * i / 12) * 0.35, z) for i in range(12)], 0.022, CREAM, KNIT, closed=True, k=4)
    p.printed("spikes", 0, 0.28, 0.30, -0.50, -4, K)
    p.printed("spikes", 0, 0.28, 0.30, 0, 4, K).turn(180, "Z").move(0, 0.50, 0)
    return p


def stamper():
    """A rubber stamp for giants. Origin in the middle of the plate's underside."""
    p = Round(1620)
    m = p.mark()
    p.text("LOST", 1.62, "#a8323c", 0.10, "SairaStencilOne-Regular", 0, 0, -0.56, res=1, mat=PLASTIC)
    p.group(m).lay(0, 0, 0.05)
    block(p, -1.6, 1.6, -1.6, 1.6, 0.10, 0.42, "#5a2030", PLASTIC, "nsewb")
    block(p, -1.52, 1.52, -1.52, 1.52, 0.42, 1.25, OAK, WOOD, "nsewt")
    for W_ in (Wall("x", -1.52, -1), Wall("x", 1.52, 1), Wall("y", -1.52, -1), Wall("y", 1.52, 1)):
        hazard(p, W_, -1.5, 1.5, 0.46, 0.26, 0.015, 0.22)
        W_.box(p, -1.55, 1.55, 1.02, 1.16, 0, 0.05, BRASS, TIN, "fud", lit="f")
        for u in (-1.3, 1.3):
            stud(p, W_.at(u, 1.09, 0.05), W_.n, 0.06, COPPER)
        W_.print(p, "thinks", 0, 0.87, 0.26, 0.02) if W_.axis == "x" else None
    yield p
    p = Round(1621)
    lathe(p, [(1.15, 1.25, BRASS, TIN), (1.15, 1.36, BRASS, TIN), (0.86, 1.42, SHAWL, PLASTIC), (0.52, 1.72, SHAWL, PLASTIC), (0.46, 1.95, SHAWL, PLASTIC), (0.74, 2.22, SHAWL, PLASTIC), (0.72, 2.44, SHAWL, PLASTIC), (0.40, 2.58, BRASS, TIN), (0.22, 2.62, BRASS, TIN),
              (0.20, 10.6, BRASS, TIN), (0.30, 10.6, WIRE, TIN), (0.30, 10.78, WIRE, TIN), (0.0, 10.80)], 16)
    yield p


def hole_lamp():
    """A bulb for one pigeonhole. Origin where it hangs from the board above it."""
    p = Round(1630)
    p.tube(0.10, 0.07, BRASS, 7, mat=TIN, r2=0.10).move(0, 0, -0.07)
    p.bulb(0, -0.16, 0.085, "#ffb347", 0, 11.0)
    return p


def shutter_slat():
    """One of the gate's fifteen slats. Origin in the middle of its lower edge."""
    p = Round(1640)
    ext(p, [(-0.03, 0.0), (-0.06, 0.04), (-0.078, 0.18), (-0.06, 0.32), (-0.03, 0.36)], -1.8, 1.8, TEAL, TIN, ends=False)
    p._quad((1.8, 0.012, 0.0), (-3.6, 0, 0), (0, 0, 0.36), PETROL, TIN)
    F = Wall("x", -0.055, -1)
    for s in (-1, 1):
        u0, u1 = sorted((s * 1.78, s * 1.42))
        quad(p, (u0, -0.085, 0.03), (u1, -0.085, 0.03), (u1, -0.085, 0.33), (u0, -0.085, 0.33), WARN, PAPER, (0, -1, 0))
        quad(p, (u0, -0.095, 0.03), (u0 + 0.18, -0.095, 0.03), (u1, -0.095, 0.33), (u1 - 0.18, -0.095, 0.33), WIRE, PAPER, (0, -1, 0))
        quad(p, (s * 0.55 - 0.05, -0.086, 0.02), (s * 0.55 + 0.05, -0.086, 0.02), (s * 0.55 + 0.05, -0.086, 0.34), (s * 0.55 - 0.05, -0.086, 0.34), CREAM, PAPER, (0, -1, 0))
    return p


def plate():
    """STAMP HERE. A pad of paper in a frame, a lamp on top. Origin in the middle of its back."""
    p = Round(1650)
    p.sheet(rect(1.7, 1.25, 0, -0.625), OAK, t=0.14, mat=WOOD, holes=[rect(1.46, 1.02, 0, -0.51)], bevel=0.04).move(0, -0.14, 0)
    p.sheet(rect(1.5, 1.06, 0, -0.53), "#f7f3ea", t=0.05, mat=PAPER, bevel=0.01).move(0, -0.11, 0)
    p.printed("stamp_here", 0, 0, 1.0, -0.128, 0, "#f7f3ea", w=1.42)
    p._quad((0.85, 0, -0.625), (-1.7, 0, 0), (0, 0, 1.25), WALNUT, WOOD)
    for s in (-1, 1):
        for z in (-0.56, 0.56):
            stud(p, (s * 0.79, -0.14, z), (0, -1, 0), 0.045)
    p.stick((0, -0.04, 0.60), (0, -0.04, 0.80), 0.03, BRASS, 6, TIN)
    p.wire([(0, -0.04, 0.80), (0, -0.10, 0.92), (0, -0.24, 0.94)], 0.03, BRASS, TIN, k=6)
    lathe(p, [(0.05, 0.12, TEAL, PLASTIC), (0.09, 0.08, TEAL, PLASTIC), (0.21, -0.06, TEAL, PLASTIC), (0.19, -0.06, CREAM, PLASTIC), (0.05, 0.05)][::-1], 14).turn(-24, "X").move(0, -0.28, 0.92)
    p.bulb(0, 0.86, 0.075, AMBER, -0.30, 7)
    return p


def iris(s):
    """Half of the vault door, s = -1 the left one. The Moon on it sleeps as long as it is shut. Origin in the middle of its lower edge."""
    def make():
        p = Round(1660 + s)
        p.sheet(rect(1.8, 4.6), TEAL, t=0.16, mat=TIN, bevel=0.03).move(0, -0.02, 0)
        p._quad((0.9, 0.14, 0), (-1.8, 0, 0), (0, 0, 4.6), PETROL, TIN)
        c = -s * 0.9                                            # the seam
        z = 2.55
        half = lambda r, n=14: [(c + s * r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in [-90 + 180 * i / n for i in range(n + 1)]]
        o = half(1.72)
        p.sheet(o if s > 0 else o[::-1], BRASS, t=0.08, mat=TIN, bevel=0.03).move(0, -0.10, 0)
        for i in range(5):                                      # blades
            a0 = -90 + 36 * i
            q = [(c + s * r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for r, a in ((1.58, a0), (1.58, a0 + 18), (1.58, a0 + 36), (1.06, a0 + 52), (1.02, a0 + 16))]
            q = [(max(c, u) if s > 0 else min(c, u), v) for u, v in q]
            p.sheet(q if s > 0 else q[::-1], shade(PETROL if i % 2 else TEAL, 1.15), t=0.05, mat=TIN, bevel=0.015).move(0, -0.14 - 0.012 * (i % 2), 0)
        o = half(1.12)
        p.sheet(o if s > 0 else o[::-1], "#e9cf8a", t=0.06, mat=PAPER, bevel=0.02).move(0, -0.20, 0)
        u0, v0, u1, v1, _ = kit.DECALS["moon_face"]
        um = (u0 + u1) / 2
        a, b = (um, u1) if s > 0 else (u0, um)
        x0, x1 = (c, c + 1.08) if s > 0 else (c - 1.08, c)
        quad(p, (x0, -0.222, z - 1.08), (x1, -0.222, z - 1.08), (x1, -0.222, z + 1.08), (x0, -0.222, z + 1.08), "#e9cf8a", PRINT, uv=((a, v0), (b, v0), (b, v1), (a, v1)))
        for zz in (0.35, 4.25):
            for x in (-0.65, 0.0, 0.65):
                stud(p, (x, -0.02, zz), (0, -1, 0), 0.08)
        return p
    return make


def clock_big():
    """A pen for a hand. Origin in the axle."""
    p = Round(1670)
    p.sheet([(-0.13, -0.7), (0.13, -0.7), (0.17, 0.4), (0.15, 1.75), (-0.15, 1.75), (-0.17, 0.4)], "#7c1f2c", t=0.10, mat=PLASTIC, bevel=0.04)
    p.sheet([(-0.16, 1.70), (0.16, 1.70), (0.16, 1.88), (-0.16, 1.88)], GOLD, t=0.12, mat=TIN, bevel=0.03).move(0, -0.01, 0)
    p.sheet([(-0.13, 1.86), (0.13, 1.86), (0.22, 2.25), (0.02, 3.05), (-0.02, 3.05), (-0.22, 2.25)], GOLD, t=0.06, mat=TIN, bevel=0.02)
    p.sheet([(-0.012, 2.2), (0.012, 2.2), (0.006, 2.95), (-0.006, 2.95)], INK, t=0, mat=PAPER).move(0, -0.012, 0)
    p.sheet(circle(0.05, 8, 0, 2.2), INK, t=0, mat=PAPER).move(0, -0.012, 0)
    p.sheet(circle(0.30, 16), BRASS, t=0.14, mat=TIN, bevel=0.05).move(0, -0.04, 0)
    return p.move(0, -0.16, 0)


def clock_small():
    """And what is left of a pencil."""
    p = Round(1671)
    p.sheet([(-0.17, -0.45), (0.17, -0.45), (0.17, 1.45), (-0.17, 1.45)], MUST, t=0.12, mat=PLASTIC, bevel=0.05)
    p.sheet([(-0.17, 1.43), (0.17, 1.43), (0.05, 1.88), (-0.05, 1.88)], "#e8c896", t=0.10, mat=WOOD, bevel=0.03)
    p.sheet([(-0.055, 1.86), (0.055, 1.86), (0.0, 2.05)], INK, t=0.08, mat=PLASTIC, bevel=0.01)
    p.sheet(rect(0.36, 0.16, 0, -0.60), STEEL, t=0.13, mat=TIN, bevel=0.03)
    p.sheet(rrect(0.34, 0.26, 0.08, 0, -0.84), "#e58e9b", t=0.12, mat=PLASTIC, bevel=0.04)
    return p


CORD = 7.4


def lamp_prop():
    """Enamel, on a long cord. Origin under the roof."""
    p = Round(1680)
    p.stick((0, 0, 0), (0, 0, -CORD), 0.028, WIRE, 4, PLASTIC)
    m = p.mark()
    lathe(p, [(0.0, 0.36), (0.07, 0.34, BRASS, TIN), (0.12, 0.10, TEAL, PLASTIC), (0.34, -0.04, TEAL, PLASTIC), (0.80, -0.30, TEAL, PLASTIC), (0.92, -0.42, CREAM, PLASTIC), (0.94, -0.48, CREAM, PLASTIC), (0.90, -0.46, "#fff1cf", PLASTIC), (0.34, -0.10, "#fff1cf", PLASTIC), (0.0, -0.05)][::-1], 20)
    p.bulb(0, -0.34, 0.19, AMBER, 0, 7.5)
    return p.group(m).move(0, 0, -CORD)


def beacon():
    """Turns in its cage and gets on everybody's nerves."""
    p = Round(1690)
    lathe(p, [(0.16, 0, WIRE, TIN), (0.16, 0.05, WIRE, TIN), (0.05, 0.07)], 12)
    lathe(p, [(0.12, 0.06, REDN, NEON), (0.13, 0.22, REDN, NEON), (0.09, 0.32, REDN, NEON), (0.0, 0.35)], 8, a0=-100, a1=100)
    lathe(p, [(0.13, 0.05, "#c9ced6", TIN), (0.145, 0.22, "#c9ced6", TIN), (0.10, 0.34, "#c9ced6", TIN), (0.0, 0.37)], 6, a0=80, a1=280)
    p.halo(0, 0.2, 1.1, REDN, 0, power=1.0, phase=0.137)
    return p


def strips():
    """Half a curtain for a belt: three tongues of old rubber. Hangs from its upper edge."""
    p = Round(1700)
    for i in range(3):
        x = -0.66 + 0.66 * i
        o = [(x - 0.35, 0), (x + 0.35, 0), (x + 0.34, -2.35), (x + 0.22, -2.72), (x - 0.24, -2.72), (x - 0.34, -2.35)][::-1]
        c = ("#5a4a5e", "#6a5668", "#524257")[i]
        for s in (0, 1):
            p.sheet(o, c, t=0, mat=PLASTIC)
            if s:
                p.turn(180, "Z").move(0, 0.004, 0)
            p.move(0, 0.05 * (i % 2), 0)
        for z in (-1.7, -2.0):
            p._quad((x - 0.33, 0.05 * (i % 2) - 0.014, z), (0.66, 0, 0), (0, 0, 0.10), WARN, PAPER)
    p.stick((-1.05, 0.02, 0.03), (1.05, 0.02, 0.03), 0.05, STEEL, 6, TIN)
    return p


def board_sign(name, h, chain=1.6, back=None, frame=BRASS):
    """A sign on two chains, to be read from both sides. Origin where it hangs from."""
    def make():
        p = Round(1710)
        w = h * kit.DECALS[name][4]
        z = -chain - h - 0.12
        block(p, -w / 2 - 0.10, w / 2 + 0.10, -0.06, 0.06, z - 0.10, z + h + 0.10, frame, WOOD if frame == OAK else TIN, "nsewtb")
        p.printed(name, 0, z + h / 2, h, -0.075, 0, frame)
        p.printed(back or name, 0, z + h / 2, h, 0, 0, frame).turn(180, "Z").move(0, 0.075, 0)
        for s in (-1, 1):
            x = s * w * 0.36
            p.stick((x, 0, 0), (x, 0, z + h + 0.1), 0.035, STEEL, 5, TIN)
            p.wire([(x + math.cos(math.tau * i / 8) * 0.10, 0, z + h + 0.17 + math.sin(math.tau * i / 8) * 0.10) for i in range(8)], 0.025, BRASS, TIN, closed=True, k=4)
        return p
    return make


def pigeon():
    """A pigeon folded out of an envelope. Lives in a hole, where else. Origin between its feet."""
    p = Round(1720)
    P_, D = "#eef0ee", "#c9d3da"
    body = [(0.0, -0.44, 0.30), (0.0, -0.10, 0.62), (0.0, 0.55, 0.42), (0.0, 0.05, 0.10)]
    for s in (-1, 1):
        w = Vector((s * 0.20, 0.0, 0.34))
        for a, b, c in ((body[0], body[1], P_), (body[1], body[2], shade(P_, 0.94)), (body[2], body[3], D), (body[3], body[0], shade(D, 1.05))):
            quad(p, a, b, w, w, c, PAPER, (s, 0, 0.1))
        quad(p, (0, -0.40, 0.34), (0, -0.42, 0.80), (s * 0.10, -0.40, 0.72), (s * 0.09, -0.34, 0.40), P_, PAPER, (s, -0.4, 0))   # neck
        quad(p, (0, -0.42, 0.80), (0, -0.20, 0.66), (s * 0.09, -0.34, 0.40), (s * 0.10, -0.40, 0.72), shade(P_, 0.92), PAPER, (s, 0.6, 0.2))
        quad(p, (0, -0.42, 0.80), (0, -0.70, 0.66), (s * 0.05, -0.44, 0.64), (s * 0.10, -0.40, 0.72), MUST, PAPER, (s, -0.4, 0.2))  # beak
        quad(p, (0, 0.40, 0.42), (s * 0.18, 0.92, 0.50), (0, 0.98, 0.52), (0, 0.98, 0.52), (RED_, BLUE_)[s > 0], PAPER, (0, 0, 1))
        m = p.mark()
        p.eye(0, 0, 0.045, 0.0, iris="#d29a36", n=10)
        p.group(m).turn(s * 78, "Z").move(s * 0.112, -0.40, 0.71)
        p.stick((s * 0.07, 0.0, 0.0), (s * 0.06, 0.02, 0.16), 0.018, CORAL, 4, PLASTIC)
        p.stick((s * 0.07, 0.0, 0.01), (s * 0.08, -0.12, 0.01), 0.018, CORAL, 4, PLASTIC)
    return p


RED_, BLUE_ = "#c9382f", "#2a5cc0"


def pigeon_wing():
    """One wing, from the shoulder outwards along x."""
    p = Round(1721)
    for z, to in ((0.004, 1), (0.0, -1)):
        quad(p, (0.10, -0.22, 0.44 + z), (0.80, -0.10, 0.50 + z), (0.62, 0.32, 0.46 + z), (0.12, 0.34, 0.42 + z), "#f4f4f0" if to > 0 else "#d5dde2", PAPER, (0, 0, to))
    for i in range(3):
        a = 0.62 - 0.17 * i
        quad(p, (a, -0.13 + 0.42, 0.468 + 0.01), (a + 0.09, -0.12 + 0.42, 0.470 + 0.01), (a + 0.03, 0.01 + 0.42 - 0.10, 0.476), (a + 0.12, 0.31 - 0.22, 0.482), RED_ if i % 2 else BLUE_, PAPER, UPW)
    return p


def peg(p, x, z):
    for s in (-1, 1):
        bar(p, (x, s * 0.035, z - 0.26), (x, s * 0.02, z + 0.12), 0.09, 0.05, "#d9a868", WOOD, (0, 1, 0))


def ln_letter():
    """Travels along the wire over everybody's heads. Origin on the wire."""
    p = Round(1730)
    w, h = 1.35, 0.90
    p.sheet([(-w / 2, -0.1 - h), (w / 2, -0.1 - h), (w / 2, -0.1), (-w / 2, -0.1)], CREAM, t=0.02, mat=PAPER, bevel=0, back=True)
    p.printed("env_b", 0, -0.1 - h / 2, h, -0.012, 0, CREAM, w=w)
    p.printed("env_a", 0, -0.1 - h / 2, h, 0, 0, CREAM, w=w).turn(180, "Z").move(0, 0.032, 0)
    for x in (-0.45, 0.45):
        peg(p, x, 0)
    return p.turn(90, "Z")


def ln_bag():
    p = Round(1731)
    lathe(p, [(0.0, -1.75), (0.40, -1.72, "#8f9ab0", DENIM), (0.55, -1.40, "#8f9ab0", DENIM), (0.48, -0.85, "#8f9ab0", DENIM), (0.24, -0.52, SHAWL, KNIT), (0.26, -0.42, "#8f9ab0", DENIM), (0.36, -0.24, "#8f9ab0", DENIM), (0.0, -0.40)], 14, crease=70)
    wrapped(p, "post_horn", 0, 0, -1.22, 0.52, 0.5, on="#8f9ab0")
    wrapped(p, "post_horn", 0, 0, -1.22, 0.52, 0.5, 90, on="#8f9ab0")
    p.wire([(0, 0, -0.45), (0, 0, 0.0), (0.10, 0, 0.10), (0.0, 0, 0.18), (-0.08, 0, 0.08)], 0.035, STEEL, TIN, k=5)
    return p.turn(90, "Z")


def ln_box():
    p = Round(1732)
    parcel(p, 0, 0, -1.35, 0.95, 0.8, 0.75, "#c99d58", labels=(("s", "stamp_moon", 0.4, 0.2, 0.35, 5), ("n", "fragile", 0, 0, 0.25), ("e", "env_d", 0, 0, 0.4, 4), ("w", "barcode", 0, 0, 0.3)))
    rope(p, 0, 0, -1.35, 0.95, 0.8, 0.75, CREAM, 0.022, bow=False)
    p.wire([(0, 0, -0.58), (0, 0, -0.1), (0.08, 0, 0.08), (0.0, 0, 0.16), (-0.08, 0, 0.06)], 0.03, STEEL, TIN, k=5)
    return p.turn(90, "Z")


def cogwheel(teeth, m, color, seed):
    """It turns something that turns something that turns this. Origin in the axle."""
    def make():
        p = Round(seed)
        R = teeth * m / 2
        o = []
        for i in range(teeth):
            for k, rr in ((-0.32, R - m * 0.6), (-0.17, R + m * 0.4), (0.17, R + m * 0.4), (0.32, R - m * 0.6)):
                a = math.tau * (i + k) / teeth
                o.append((math.cos(a) * rr, math.sin(a) * rr))
        holes = []
        for i in range(5):
            a0, a1 = 72 * i + 14, 72 * i + 58
            holes.append([(math.cos(math.radians(a)) * R * 0.72, math.sin(math.radians(a)) * R * 0.72) for a in (a0, (a0 + a1) / 2, a1)] + [(math.cos(math.radians(a)) * R * 0.36, math.sin(math.radians(a)) * R * 0.36) for a in (a1 - 4, a0 + 4)])
        p.sheet(o, color, t=0.24, mat=CARD, holes=holes, bevel=0.03)
        p.sheet(circle(R * 0.24, 14), BRASS, t=0.10, mat=TIN, bevel=0.03).move(0, -0.10, 0)
        p.bolt(0, 0, R * 0.09, -0.10)
        return p
    return make


def typer():
    """The carriage of the typewriter, and a page it has been at for years."""
    p = Round(1740)
    p.tube(0.09, 1.5, WIRE, 10, mat=PLASTIC, axis="X").move(-0.75, 0, 0)
    for s in (-1, 1):
        p.tube(0.12, 0.08, BRASS, 10, mat=TIN, axis="X").move(s * 0.79 - 0.04, 0, 0)
    p.wire([(-0.70, 0.0, 0.05), (-0.86, -0.12, 0.12), (-0.90, -0.24, 0.10)], 0.02, STEEL, TIN, k=5)
    m = p.mark()
    p.sheet(rect(0.78, 0.85, 0, 0.02), "#f7f3ea", t=0.0, mat=PAPER, back=True)
    p.printed("form", 0, 0.45, 0.82, -0.008, 0, w=0.76)
    p.sheet(rect(0.78, 0.85, 0, 0.02), "#e9e2d0", t=0.0, mat=PAPER).turn(180, "Z").move(0, 0.006, 0)
    p.group(m).turn(-14, "X").move(0, 0.08, 0.03)
    return p


def bell():
    """RING FOR SERVICE."""
    p = Round(1741)
    lathe(p, [(0.24, 0, WIRE, PLASTIC), (0.24, 0.05, WIRE, PLASTIC), (0.20, 0.07, GOLD, TIN), (0.19, 0.16, GOLD, TIN), (0.11, 0.24, GOLD, TIN), (0.03, 0.27, STEEL, TIN), (0.03, 0.32, STEEL, TIN), (0.0, 0.33)], 16)
    return p



def belts():
    yield from belt("hall.belt_a", 500, (-7.0, 0.0, 7.0))
    yield from belt("hall.belt_b", 600)
    yield portal(E, 12, 16, 640, name="belt_a")
    yield portal(W, 12, 16, 641, name="belt_a")
    yield portal(E, 25, 29, 642, name="belt_b")
    yield portal(Wall("y", -19.1, 1), 25, 29, 643, 2.9, 0.95, hood=0.72)
    yield from bridge("hall.over_a", 650)
    yield from bridge("hall.over_b", 660)


def stampers():
    for k in range(3):
        yield from stamper_frame(k)


def columns():
    for i in range(4):
        yield reel_column(i)


# =================================================================================================================================
def chute_a():
    yield from velvet()
    yield from chute_tube(0, 9)


def chute_b():
    yield from chute_tube(9, 24)
    yield from chute_words()


def furniture():
    yield from desks()
    yield from crates()


def doors():
    yield from gate()
    yield from moon_door()
    yield from counters()
    yield from notices()
    yield from lockers()
    yield from tea_door()
    yield from found()
    yield from guide()
    yield from litter()
    yield from beacons()
    yield from overhead()


CHUNKS = [
    ("c_chute_a", chute_a, 1.0),
    ("c_chute_b", chute_b, 1.0),
    ("c_glimpses", glimpses, 1.0),
    ("c_yard", yard, 0.3),
    ("c_south", south, 1.0),
    ("c_floor", floor, 1.0),
    ("c_roof", roof, 0.5),
    ("c_walls", walls, 0.8),
    ("c_holes", pigeonholes, 0.9),
    ("c_rooms", rooms, 0.5),
    ("c_life", hole_life, 0.7),
    ("c_north", north_top, 0.6),
    ("c_belts", belts, 1.0),
    ("c_stampers", stampers, 0.8),
    ("c_stairs", stairs, 0.8),
    ("c_gallery", gallery, 0.9),
    ("c_columns", columns, 0.9),
    ("c_sorter", sorter, 1.0),
    ("c_doors", doors, 1.0),
    ("c_things", furniture, 1.0),
]

PROPS = [
    ("so_head", so_head, 1.6), ("so_arm", so_arm, 1.0), ("so_fore", so_fore, 1.0), ("so_hand", so_hand, 1.0), ("so_letter", so_letter, 1.0), ("so_key", so_key, 1.0),
    ("belt_slat", belt_slat, 0.8), ("pk_a", pk_a, 1.0), ("pk_b", pk_b, 1.0), ("pk_c", pk_c, 1.0), ("pk_d", pk_d, 1.0), ("pk_e", pk_e, 1.0),
    ("stamper", stamper, 1.4), ("hole_lamp", hole_lamp, 0.5), ("shutter_slat", shutter_slat, 0.8), ("plate", plate, 1.2), ("iris_l", iris(-1), 1.2), ("iris_r", iris(1), 1.2),
    ("clock_big", clock_big, 0.8), ("clock_small", clock_small, 0.8), ("lamp", lamp_prop, 1.4), ("beacon", beacon, 0.6), ("strips", strips, 0.8),
    ("sign_read", board_sign("no_read", 2.1, 5.4, frame=OAK), 1.0), ("pigeon", pigeon, 0.8), ("pigeon_wing", pigeon_wing, 0.8),
    ("clerk", clerk, 1.0), ("page", page, 0.8), ("wheel", wheel, 1.2), ("slip", slip, 0.8),
    ("ln_letter", ln_letter, 0.8), ("ln_bag", ln_bag, 0.8), ("ln_box", ln_box, 0.8), ("typer", typer, 0.8), ("bell", bell, 0.8),
    ("cog_a", cogwheel(14, 0.156, MUST, 1750), 0.8), ("cog_b", cogwheel(9, 0.156, TEAL, 1751), 0.8),
]
# what the game has to know about the pieces it moves itself. hole_lamp: from the middle of a hole's lower front edge (x, y, z);
# busy: holes somebody lives in (column, row): no letters roll out of these
RIG = {
    "sorter": {"shoulders": SHOULDERS, "upper": UPPER, "fore": FORE, "neck": list(NECK), "grip": [0.0, -0.005, -1.13]},
    "stamper": {"up": 9.0, "down": 1.1},
    "hole_lamp": [0.0, 0.42, 1.98],
    "busy": sorted([list(q) for q in CURIOS]),
}

LAMPS = [(x, y) for x in (-11.5, 11.5) for y in (4.2, 12.6, 21.0, 29.4, 37.8)] + [(-17.25, 4.2), (-17.25, 21.0), (17.25, 4.2), (17.25, 21.0), (17.25, 29.4)]
AMBIENT = [
    {"piece": "clock_big", "at": list(CLOCK), "yaw": 180, "how": "spin", "axis": "y", "speed": 0.03},
    {"piece": "clock_small", "at": list(CLOCK), "yaw": 180, "how": "spin", "axis": "y", "speed": -0.011, "phase": 0.3},
    {"piece": "so_key", "at": [0.0, 37.2, 7.55], "yaw": 180, "how": "spin", "axis": "y", "speed": 0.12, "shot": "spin"},
    {"piece": "so_head", "at": list(NECK), "yaw": 180, "how": "watch", "limit": 178, "reach": 70, "speed": 2.0, "tilt": True},
    {"piece": "sign_read", "at": [9.4, 25.2, 17.4], "yaw": 180, "how": "swing", "amount": 1.2, "period": 5.6, "shot": "swing"},
    {"piece": "typer", "at": [-18.5, 4.97, 2.10], "yaw": 180, "how": "pump", "axis": "x", "amount": 0.34, "period": 1.7},
    {"piece": "bell", "at": [23.12, 18.55, 1.22], "yaw": 90, "how": "still", "shot": "ring"},
    {"piece": "bell", "at": [23.12, 23.45, 1.22], "yaw": 90, "how": "still", "shot": "ring"},
]
for _id in ("hall.plate", "hall.post_plate"):
    _m = mark_at(_id)
    AMBIENT.append({"piece": "plate", "at": list(_m[:3]), "yaw": _m[3], "how": "still"})
for _x, _y in LAMPS:
    AMBIENT.append({"piece": "lamp", "at": [_x, _y, round(vault(_x) - 0.33, 2)], "yaw": 180, "how": "swing", "amount": 1.6, "period": 5.2, "shot": "spark"})
for _x, _y0, _yaw in ((22.72, 14.0, 90), (-22.72, 14.0, -90), (22.72, 27.0, 90)):
    for _d in (-1.0, 1.0):
        AMBIENT.append({"piece": "strips", "at": [_x, _y0 + _d, 3.92], "yaw": _yaw, "how": "sway", "amount": 7, "period": 2.3})
for _d in (-1.32, 0.0, 1.32):
    AMBIENT.append({"piece": "strips", "at": [-19.9, 27.0 + _d, 2.84], "yaw": -90, "how": "sway", "amount": 6, "period": 1.9, "scale": 0.63})
for _x, _y, _z in BEACONS:
    AMBIENT.append({"piece": "beacon", "at": [_x, _y, round(_z + 0.46, 2)], "yaw": 180, "how": "spin", "axis": "z", "speed": 1.1})
for _x, _y, _z, _yaw in ((-16.9, 37.7, 8.24, 170), (-12.4, 37.7, 8.24, 200), (9.6, 37.7, 8.24, 160), (18.4, 37.7, 8.24, 190), (2.3, 0.5, 15.5, 20), (-8.1, 11.6, 12.35, 180), (6.2, 12.0, 12.35, 150), (-1.6, 41.72, 20.74, 96),
                         (round(hole_at(5, 3)[0] + 0.1, 2), 42.30, round(hole_at(5, 3)[1] + 0.36, 2), 180), (round(hole_at(12, 5)[0] - 0.1, 2), 42.30, round(hole_at(12, 5)[1] + 0.36, 2), 180)):
    AMBIENT.append({"piece": "pigeon", "wing": "pigeon_wing", "at": [_x, _y, _z], "yaw": _yaw, "how": "bird", "shy": 6.5})
_loop = [[x, y, LINE_Z] for x, y in LINE]
for _p, _n, _f in (("ln_letter", 10, 0.0), ("ln_bag", 5, 0.05), ("ln_box", 5, 0.15)):
    AMBIENT.append({"piece": _p, "how": "ride", "path": _loop, "closed": True, "speed": 1.7, "count": _n, "phase": _f, "shot": "swing"})
for _w, _y, _z in COGS:                                         # they drive the belts
    for _p, _dy, _dz, _v in (("cog_a", 0.0, 0.0, 0.11), ("cog_b", 1.62, -0.72, -0.171)):
        AMBIENT.append({"piece": _p, "at": [round(c, 3) for c in _w.at(_y + _dy, _z + _dz, 0.38)], "yaw": _w.yaw, "how": "spin", "axis": "y", "speed": _v if _w is E else -_v, "shot": "spin"})
for _x, _z in ((-6.94, 20.9), (8.06, 20.7), (-13.66, 17.9), (12.54, 18.3)):
    AMBIENT.append({"how": "steam", "at": [_x, 41.3, _z], "to": [0.2, -0.6, 2.4], "rate": 1.6, "size": 0.8, "color": "#d8c9d8"})
_at, _yaw = beside(READ[0], READ[1], -1.25, 1.90, READ[2] + 1.62)
AMBIENT.append({"piece": "clerk", "at": _at, "yaw": _yaw, "how": "watch", "limit": 95, "reach": 13, "speed": 7, "tilt": True})
_at, _yaw = beside(READ[0], READ[1], -1.25, 1.10, READ[2] + 0.98)
AMBIENT.append({"piece": "page", "at": _at, "yaw": _yaw + 180, "how": "bob", "amount": 0.03, "period": 1.9})
_at, _yaw = beside(WHEEL[0], WHEEL[1], 0, 4.7, WHEEL[2])
AMBIENT.append({"piece": "wheel", "at": _at, "yaw": _yaw, "how": "spin", "axis": "y", "speed": 0.09, "shot": "spin"})
for _g, _n, _v in ((0, 9, 7.5), (1, 11, 8.5), (2, 10, 8.0)):
    AMBIENT.append({"piece": "slip", "how": "ride", "path": [[round(c, 2) for c in (q + Vector((0, 0, 0.12)))] for q in flowing(GUTTERS[_g], 4)], "speed": _v, "count": _n, "upright": False})

for _p, _f in (("pk_b", 0.0), ("pk_c", 0.12), ("pk_a", 0.21)):
    AMBIENT.append({"piece": _p, "how": "ride", "path": [[-29.0, -22.0, -1.7], [17.0, -22.0, -1.7]], "speed": 2.4, "count": 3, "phase": _f, "scale": 1.5})

# --- light ----------------------------------------------------------------------------------------------------------------------------------------------
WARMTH, COOL = "#ffbe78", "#8a9be4"
LIGHTS = [spot(x, y, vault(x) - 0.33 - CORD - 0.55, x, y, 0, WARMTH, 1900, 138, 1.0, 0.3) for x, y in LAMPS]
LIGHTS += [
    screen_light(0, 21, 15.4, 0, 21, 0, COOL, 2300, 42, 38),                       # what the evening leaves under the roof
    screen_light(0, 21, 7.5, 0, 21, 20, "#c0907c", 1500, 42, 38),
    spot(-5.5, 21, 14.5, 0, 34, 7.6, "#ffdca8", 5200, 38, 0.7, 0.5),               # on the Sorter
    spot(-4.5, 36.0, 13.6, 0, 41.8, 17.4, "#ffd99a", 1100, 80, 0.8, 0.3), spot(4.5, 36.0, 13.6, 0, 41.8, 17.4, "#ffd99a", 1100, 80, 0.8, 0.3),
    spot(-16.4, 15.0, 9.0, -21.2, 20.0, 2.4, "#ffc070", 2100, 62, 0.7, 0.3),       # the gate
    spot(18.6, 38.6, 13.0, 23.0, 39.8, 9.0, "#ffd98a", 1100, 62, 0.8, 0.3),        # the door to the Moon post
    spot(0, 9.0, 6.4, 0, 0, 9.6, "#ffb878", 1700, 78, 0.8, 0.4),                   # the Usher
    lamp(21.4, 20.6, 5.0, "#ffb566", 220, 0.2),
]
LIGHTS += [lamp(hole_at(c, r)[0], 42.36, hole_at(c, r)[1] + 1.76, "#ffa845", 13, 0.07) for c in range(16) for r in range(6)]
LIGHTS += [lamp(x, y, F1 - 0.95, "#ffb05a", 260, 0.12) for x, y in UNDER]
LIGHTS += [
    lamp(*(WAY.at(1.7, 0, 3.75)), "#ffb060", 210, 0.35),
    lamp(*beside(READ[0], READ[1], -2.55, 2.0, READ[2] + 1.75)[0], "#ffb256", 130, 0.15), lamp(*beside(READ[0], READ[1], 1.2, 1.0, READ[2] + 3.1)[0], "#ffb256", 60, 0.2),
    lamp(*beside(WHEEL[0], WHEEL[1], -2.0, 2.6, WHEEL[2] + 2.0)[0], "#ffb878", 700, 0.4),
    lamp(*beside(HATCH[0], HATCH[1], 0, 0.55, HATCH[2] + 2.05)[0], "#d8ff8a", 16, 0.1),
    screen_light(-6, -28, 34, -6, -28, 0, "#7f7fe0", 4200, 44, 50),
]
ALARMS = [lamp(x, y, z + 0.66, "#ff2a1c", 620, 0.12) for x, y, z in BEACONS]
