"""Who is out there tonight: Jack, Snips and the Inspector (docs/NIGHT.md, section 5). Puppets: stiff pieces on joints, the game moves them.

Everything is built 2.5 times as large as it is in the game (SCALE), where the kit's sizes suit it best. Everybody looks at -y, up is +z, their left
is +x. The origin of a piece is its joint. RIG says where the joints are, in the same units; turns are degrees about x, y, z, in that order.

  Jack       a parcel nobody unwrapped, and it hurts. His arms are crackers: they bend where the paper is pinched.
  Snips      tailor's scissors. Two halves on a rivet, one lies behind the other, an eye in each handle.
  Inspector  a barcode scanner on the body of an old pair of scales, on four folding rulers. When folded he is a parcel himself.
"""
from mathutils import noise

from night import *
from wheels import pillow
from wheels import spun as spun_
from wheels import turned as turned_

use_prints("night_foes")

SCALE = 0.4
TOMATO, MUSTARD, TEAL, PAPERW = "#d63a2a", "#e3a02c", "#1d8f8b", "#f6ecd8"
STEEL2, DARKTIN, OLDBRASS, ENAMEL = "#b3bac9", "#3d4152", "#c8973a", "#efe2c4"


# --- small helpers -------------------------------------------------------------------------------------------------------------------
def last_faces(p):
    return {f for v in p.last for f in v.link_faces}


def small(p):
    """What was added last is too small for light of its own. It takes the same as everything around it, and leaves room in the atlas."""
    for f in last_faces(p):
        if f[p.edge] == 0:
            f[p.edge] = 1
    return p


def tone(p, fn):
    """Go over what was added last with a wide brush: fn(place) says how dark a corner is, 1 leaves it as it was."""
    for f in last_faces(p):
        for l in f.loops:
            k = fn(l.vert.co)
            c = l[p.col]
            if isinstance(k, tuple):                        # (colour, how much of it)
                q = lin(k[0])
                l[p.col] = (*(c[i] * (1 - k[1]) + q[i] * k[1] for i in range(3)), c[3])
            else:
                l[p.col] = (c[0] * k, c[1] * k, c[2] * k, c[3])
    return p


def whole(p):
    """Take hold of everything there is so far."""
    p.last, p.glast = list(p.bm.verts), list(p.gm.verts)
    return p


def soft(p, deg=50):
    """What was added last is round: no facets, but an edge stays where it turns by more than deg."""
    fs = [f for f in last_faces(p) if f[p.edge] != 2]
    for f in fs:
        f.smooth = True
        f.normal_update()
    for e in {e for f in fs for e in f.edges}:
        if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) > math.radians(deg):
            e.smooth = False
    return p


def steel(p, along="z", s=0.08):
    """Brushed the long way and without the rolled ribs of the tin: blades."""
    a, b = {"z": (2, 0), "x": (0, 2), "y": (1, 0)}[along]
    for f in last_faces(p):
        for l in f.loops:
            l[p.uv].uv = (l.vert.co[a] * s, l.vert.co[b] * 0.010)
    return p


def surf(p, fn, us, vs, color, mat=PAPER, scale=1.0, closed=False, smooth=True, mid=None):
    """A skin over a shape that is given by a formula: fn(u, v) is a place in space. color may be a function of (u, v), so may mat.
    It looks away from mid (its own middle, if nothing is said)."""
    before = p._begin()
    bm = p.bm
    n = len(us) - 1
    P = [[Vector(fn(u, v)) for u in us] for v in vs]
    cols = n if closed else n + 1
    net = [[bm.verts.new(q) for q in row[:cols]] for row in P]
    U, V = [], [0.0]
    for row in P:
        run = [0.0]
        for a, b in zip(row, row[1:]):
            run.append(run[-1] + (b - a).length)
        U.append(run)
    for a, b in zip(P, P[1:]):
        V.append(V[-1] + sum((x - y).length for x, y in zip(a, b)) / len(a))
    widest = max(r[-1] for r in U) or 1.0
    U = [[q / (r[-1] or 1.0) * (r[-1] * 0.35 + widest * 0.65) for q in r] for r in U]      # a pattern may not shrink to nothing at a pole
    faces = []
    for j in range(len(vs) - 1):
        for i in range(n):
            k = (i + 1) % cols if closed else i + 1
            m = mat((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) if callable(mat) else mat
            c = lin(color((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) if callable(color) else color)
            f = bm.faces.new((net[j][i], net[j][k], net[j + 1][k], net[j + 1][i]))
            f.smooth = smooth
            f[p.edge] = 0
            s = scale / METRES.get(m, 1.0)
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[p.col] = (c[0], c[1], c[2], m / 32.0)
                l[p.uv].uv = (U[b][a] * s, V[b] * s)
            faces.append(f)
    p._end(before)
    bmesh.ops.remove_doubles(bm, verts=p.last, dist=1e-5)
    p._end(before)
    faces = [f for f in faces if f.is_valid]
    c = Vector(mid) if mid else sum((v.co for v in p.last), Vector()) / max(len(p.last), 1)
    for f in faces:
        f.normal_update()
    if sum(f.normal.dot(f.calc_center_median() - c) * f.calc_area() for f in faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=faces)
    return p


def lay_on(p, name, fn, u0, u1, v0, v1, nu=5, nv=3, lift=0.02, mid=(0, 0, 0), part=(0, 0, 1, 1)):
    """A print that follows a skin, from u0 (its left edge) to u1 and from v0 (its foot) to v1."""
    before = p._begin()
    a0, b0, a1, b1, _ = kit.DECALS[name]
    a0, a1 = a0 + (a1 - a0) * part[0], a0 + (a1 - a0) * part[2]
    b0, b1 = b0 + (b1 - b0) * part[1], b0 + (b1 - b0) * part[3]
    mid = Vector(mid)
    e = 1e-3
    net = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u, v = u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv
            q = Vector(fn(u, v))
            n = (Vector(fn(u + e, v)) - q).cross(Vector(fn(u, v + e)) - q)
            n = n.normalized() if n.length > 1e-12 else (q - mid).normalized()
            if n.dot(q - mid) < 0:
                n = -n
            row.append((p.bm.verts.new(q + n * lift), (a0 + (a1 - a0) * i / nu, b0 + (b1 - b0) * j / nv)))
        net.append(row)
    for j in range(nv):
        for i in range(nu):
            q = (net[j][i], net[j][i + 1], net[j + 1][i + 1], net[j + 1][i])
            f = p._face([v for v, _ in q], WHITE, PRINT, [t for _, t in q])
            f.smooth = True
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - mid) < 0:
                f.normal_flip()
    return p._end(before)


def lathe_marks(p, x=0.0, z=0.0, s=0.10):
    """Brushed in circles, like everything that came off a lathe."""
    for f in last_faces(p):
        m = f.calc_center_median()
        a0 = math.atan2(m.z - z, m.x - x)
        for l in f.loops:
            c = l.vert.co
            a = math.atan2(c.z - z, c.x - x)
            a = a0 + (a - a0 + math.pi) % math.tau - math.pi
            l[p.uv].uv = (a * s, math.hypot(c.x - x, c.z - z) * 0.014 + c.y * 0.02)
    return p


def turned(p, prof, n=24, x=0.0, z=0.0, y=0.0, sharp=16.0):
    """Off the lathe, facing the audience, and it shows on the metal."""
    turned_(p, prof, n, x, z, y, 0.0, sharp)
    if any(q[3] == TIN for q in prof[1:]):
        lathe_marks(p, x, z)
    return p


def spun(p, prof, n=24, x=0.0, y=0.0, z=0.0, a0=0.0, sharp=16.0):
    """The same standing upright."""
    spun_(p, prof, n, x, y, z, a0, sharp)
    for f in last_faces(p):
        if round(f.loops[0][p.col][3] * 32) == TIN:
            m = f.calc_center_median()
            b = math.atan2(m.y - y, m.x - x)
            for l in f.loops:
                c = l.vert.co
                a = (math.atan2(c.y - y, c.x - x) - b + math.pi) % math.tau - math.pi + b
                l[p.uv].uv = (a * 0.10, (math.hypot(c.x - x, c.y - y) + c.z) * 0.014)
    return p


def clip(pts, by):
    """What of the outline pts lies inside the outline by, which bulges nowhere inwards."""
    area = sum(by[i][0] * by[(i + 1) % len(by)][1] - by[(i + 1) % len(by)][0] * by[i][1] for i in range(len(by)))
    by = by if area > 0 else by[::-1]
    out = list(pts)
    for (ax, az), (bx, bz) in zip(by, by[1:] + by[:1]):
        side = lambda q: (bx - ax) * (q[1] - az) - (bz - az) * (q[0] - ax)
        src, out = out, []
        for i, q in enumerate(src):
            r = src[i - 1]
            a, b = side(r), side(q)
            if (a >= 0) != (b >= 0):
                t = a / (a - b)
                out.append((r[0] + (q[0] - r[0]) * t, r[1] + (q[1] - r[1]) * t))
            if b >= 0:
                out.append(q)
        if not out:
            break
    return out


def print_in(p, name, x, z, h, y, deg, by, w=None):
    """A print turned by deg, its middle at x and z, cut off where the outline by ends."""
    a0, b0, a1, b1, asp = kit.DECALS[name]
    w = h * asp if w is None else w
    c, k = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    o = clip([(x + a * c - b * k, z + a * k + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], by)
    if len(o) < 3:
        return p
    p.sheet(o, WHITE, t=0, mat=PRINT)
    for f in last_faces(p):
        for l in f.loops:
            a, b = l.vert.co.x - x, l.vert.co.z - z
            l[p.uv].uv = (a0 + (a1 - a0) * ((a * c + b * k) / w + 0.5), b0 + (b1 - b0) * ((-a * k + b * c) / h + 0.5))
    return p.move(0, y, 0)


def cut_print(p, name, x, z, w, h, outline=None, holes=(), y=-0.02):
    """A print with a hole in it, or one that is not a rectangle. Its middle is at x and z."""
    a0, b0, a1, b1, _ = kit.DECALS[name]
    p.sheet(outline or rect(w, h, x, z - h / 2), WHITE, t=0, holes=holes, mat=PRINT)
    for f in last_faces(p):
        for l in f.loops:
            l[p.uv].uv = (a0 + (a1 - a0) * ((l.vert.co.x - x) / w + 0.5), b0 + (b1 - b0) * ((l.vert.co.z - z) / h + 0.5))
    return p.move(0, y, 0)


def loft(p, loops, color, mat=PLASTIC, scale=1.0, caps=(True, True), sharp=None, smooth=True):
    """A skin over a row of outlines with the same number of corners. sharp: corners where it has an edge."""
    before = p._begin()
    bm = p.bm
    rows = [[bm.verts.new(q) for q in loop] for loop in loops]
    n = len(rows[0])
    fs = []
    s = scale / METRES.get(mat, 1.0)
    c = lin(color)
    run = 0.0
    for j in range(len(rows) - 1):
        a, b = rows[j], rows[j + 1]
        l_ = sum((x.co - y.co).length for x, y in zip(a, b)) / n
        at = [0.0]
        for i in range(n):
            at.append(at[-1] + (a[(i + 1) % n].co - a[i].co).length)
        for i in range(n):
            k = (i + 1) % n
            f = bm.faces.new((a[i], a[k], b[k], b[i]))
            f.smooth = smooth
            f[p.edge] = 0
            for l, t in zip(f.loops, ((at[i], run), (at[i + 1], run), (at[i + 1], run + l_), (at[i], run + l_))):
                l[p.col] = (c[0], c[1], c[2], mat / 32.0)
                l[p.uv].uv = (t[0] * s, t[1] * s)
            fs.append(f)
        run += l_
    for on, row in zip(caps, (rows[0], rows[-1])):
        if on:
            f = bm.faces.new(row)
            p._paint((f,), color, mat, scale)
            fs.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    if sharp is not None:
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                if sharp is True or i in sharp:
                    e = bm.edges.get((a[i], b[i]))
                    if e:
                        e.smooth = False
        for row in (rows[0], rows[-1]):
            for i in range(n):
                e = bm.edges.get((row[i], row[(i + 1) % n]))
                if e:
                    e.smooth = False
    return p._end(before)


def ribbon(p, pts, side, color, mat=PAPER, t=0.02):
    """A strip of paper or cloth along pts, seen from both sides. side: half its width, one vector for all or one for each point."""
    m = p.mark()
    P = [Vector(q) for q in pts]
    S = [Vector(side)] * len(P) if not isinstance(side[0], (tuple, list, Vector)) else [Vector(q) for q in side]
    run = 0.0
    k = 1.0 / METRES.get(mat, 1.0)
    for (a, sa), (b, sb) in zip(zip(P, S), list(zip(P, S))[1:]):
        l = (b - a).length
        n = (b - a).cross(sa).normalized() * t / 2
        for q, w in ((n, 1), (-n, -1)):
            vs = [a - sa + q, b - sb + q, b + sb + q, a + sa + q]
            f = p._face([p.bm.verts.new(v) for v in (vs if w > 0 else vs[::-1])], color if w > 0 else shade(color, 0.86), mat)
            f.normal_update()
            if f.normal.dot(q) < 0:
                f.normal_flip()
            f[p.edge] = 1
            for lo in f.loops:
                u = run if (lo.vert.co - a).length < (lo.vert.co - b).length else run + l
                lo[p.uv].uv = (u * k, (lo.vert.co - a).dot(sa.normalized()) * k)
        run += l
    p.group(m)
    bmesh.ops.remove_doubles(p.bm, verts=p.last, dist=1e-6)
    return p.group(m)


def button(p, x, z, r, y, color, thread=PAPERW):
    """Four holes, sewn on with whatever was there."""
    m = p.mark()
    turned(p, [(r, 0.0), (r, -r * 0.22, shade(color, 0.75), PLASTIC), (r * 0.86, -r * 0.34, color, PLASTIC), (r * 0.62, -r * 0.24, shade(color, 0.85), PLASTIC), (0, -r * 0.24, shade(color, 0.92), PLASTIC)], 12, x, z, y)
    for a in (45, 135, 225, 315):
        k = math.radians(a)
        p.sheet(circle(r * 0.13, 5, x + math.cos(k) * r * 0.28, z + math.sin(k) * r * 0.28), "#1b1418", t=0).move(0, y - r * 0.27, 0)
    for a in (45, 135):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * r * 0.28
        q = Vector((-d.y, d.x)).normalized() * r * 0.08
        p.poly([(x + v.x, y - r * 0.31, z + v.y) for v in (-d - q, d - q, d + q, -d + q)], thread)
    return small(p.group(m))


def screw(p, x, z, r, y=0.0, color=OLDBRASS, deg=None, n=12):
    """A round head with a slot, facing the audience."""
    m = p.mark()
    turned(p, [(r, 0.0), (r, -r * 0.18, shade(color, 0.7), TIN), (r * 0.72, -r * 0.46, color, TIN), (0, -r * 0.55, shade(color, 1.12), TIN)], n, x, z, y, sharp=50)
    a = math.radians(p.rng.uniform(0, 180) if deg is None else deg)
    d, q = Vector((math.cos(a), math.sin(a))) * r * 0.74, Vector((-math.sin(a), math.cos(a))) * r * 0.13
    p.poly([(x + v.x, y - r * 0.575, z + v.y) for v in (-d - q, d - q, d + q, -d + q)], "#241a22")
    return small(p.group(m))


def grid(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def curve(pts, x):
    """A soft line through (x, y) points."""
    if x <= pts[0][0]:
        return pts[0][1]
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        if x <= x2:
            x0, y0 = pts[i - 1] if i else (2 * x1 - x2, 2 * y1 - y2)
            x3, y3 = pts[i + 2] if i + 2 < len(pts) else (2 * x2 - x1, 2 * y2 - y1)
            t = (x - x1) / (x2 - x1)
            m1, m2 = (y2 - y0) / (x2 - x0) * (x2 - x1), (y3 - y1) / (x3 - x1) * (x2 - x1)
            return (2 * t ** 3 - 3 * t * t + 1) * y1 + (t ** 3 - 2 * t * t + t) * m1 + (-2 * t ** 3 + 3 * t * t) * y2 + (t ** 3 - t * t) * m2
    return pts[-1][1]


def ragged(cx, cz, rx, rz, n, seed, rough=0.16):
    """The outline of a hole somebody has torn."""
    r = random.Random(seed)
    return [(cx + math.cos(math.tau * i / n) * rx * (1 + r.uniform(-rough, rough)), cz + math.sin(math.tau * i / n) * rz * (1 + r.uniform(-rough, rough))) for i in range(n)]


# === Jack =============================================================================================================================
JW, JH, JT = 5.25, 5.0, 0.22                                # the box: as wide as deep, its walls, how thick the board is
PEEP = (1.12, 3.02)                                          # where the front is torn, and somebody looks out
K1 = "#c79f5a"


def folded(p, z, color):
    """The edge at this height is a fold and not a cut: paper runs over it, one sees no flutes."""
    c = lin(color)
    for f in last_faces(p):
        if all(abs(v.co.z - z) < 1e-4 for v in f.verts):
            for l in f.loops:
                l[p.col] = (c[0], c[1], c[2], PAPER / 32.0)
                l[p.uv].uv = (l.vert.co.x * 0.2, l.vert.co.y * 0.2)
    return p


def wall(inside, seed, hole=None, deg=0):
    """One side of the box: kraft outside, gift paper inside. Its ends are cut slanting, so that neighbours share a corner.
    deg: 180 for the front: once it has fallen towards you, one can read what it says."""
    p = Round(seed)
    b = 0.055
    c = shade(K1, p.rng.uniform(0.95, 1.04))
    p.sheet(rect(JW, JH), c, t=JT, bevel=b, holes=[hole] if hole else ())
    folded(p, JH, shade(c, 0.9))
    p.warp(lambda x, y, z: (x - math.copysign(max(0.0, y - b), x) if abs(x) > JW / 2 - 0.2 else x, y, z))
    w = JW - 2 * (JT - b)
    p.sheet(rect(w, JH), MUSTARD, t=0, mat=PAPER, holes=[[(-x, z) for x, z in hole]] if hole else ()).turn(180, "Z").move(0, JT, 0)
    at = [(x, JH - z) if deg else (-x, z) for x, z in hole or ()]                  # where the hole is on the picture, which may stand on its head
    cut_print(p, inside, 0, JH / 2, w - 0.1, JH - 0.1, holes=[offset(at, 0.05)] if hole else ())
    if deg:
        p.turn(180, "Y", about=(0, 0, JH / 2))
    p.turn(180, "Z").move(0, JT, 0)
    p.printed("grime", 0, 0.42, 0.84, -0.016, 0, w=JW - 0.12)
    return p


def tape_end(p, long=1.35, w=0.82, x=0.0):
    """The end of the tape that ran over the lid."""
    return p.tape((x, JH - long), (x + 0.03, JH - 0.01), w, "#dcb786", y=-0.024)


def jk_front():
    hole = ragged(PEEP[0], PEEP[1], 0.62, 0.47, 13, 5)
    p = wall("jk_in_b", 501, hole, 180)
    tape_end(p)
    cut_print(p, "tear", PEEP[0] + 0.02, PEEP[1] - 0.02, 2.0, 1.5, holes=[offset(hole, 0.07)], y=-0.03)
    for i, out in ((2, 0.34), (6, 0.26), (10, 0.42)):        # the paper that was torn away still hangs on
        a, b = Vector(hole[i]), Vector(hole[i + 1 if i < 12 else 0])
        o = ((a + b) / 2 - Vector(PEEP)).normalized()
        a, b = a - o * 0.02 + (a - b) * 0.25, b - o * 0.02 + (b - a) * 0.25
        m1, m2 = a.lerp(b, 0.2) + o * out * 0.45, a.lerp(b, 0.8) + o * out * 0.45
        t = a.lerp(b, 0.6) + o * out * 0.62
        p.poly([(a.x, -0.035, a.y), (b.x, -0.035, b.y), (m2.x, -0.16, m2.y), (m1.x, -0.16, m1.y)], "#ead0a2", PAPER, both=True)
        p.poly([(m1.x, -0.16, m1.y), (m2.x, -0.16, m2.y), (t.x, -0.34, t.y)], "#d9b87f", PAPER, both=True)
    p.printed("jk_label", -1.50, 3.30, 1.50, -0.034, 3)
    p.printed("this_way_up", -1.52, 1.30, 1.62, -0.028, 180)
    p.printed("jk_bend", 1.05, 1.18, 0.86, -0.032, 5)
    return stuffed(p, (-1.85, 4.15, 0.50, "#f7eee0"), (1.95, 0.42, 0.44, "#f3c9c0"))


def jk_side_l():
    p = wall("jk_in", 502)
    tape_end(p, 1.2)
    p.printed("fragile", -0.95, 3.0, 0.88, -0.030, -4)
    p.printed("postmark_big", 1.15, 3.35, 1.45, -0.032, 12)
    p.printed("too_late", 0.75, 1.55, 0.66, -0.034, -7)
    p.printed("this_way_up", -1.60, 1.35, 1.35, -0.028, 180)
    return stuffed(p, (0.9, 0.48, 0.52, "#bfe0da"), (-1.6, 3.7, 0.40, "#f7eee0"))


def jk_side_r():
    p = wall("jk_in", 503)
    tape_end(p, 1.5)
    p.sheet(rrect(1.62, 0.58, 0.28, 0.75, 3.30, 4), shade(K1, 1.22), t=0, mat=PAPER).move(0, -0.016, 0)                  # to carry it by. Nobody did
    p.sheet(rrect(1.46, 0.44, 0.21, 0.75, 3.36, 4), "#1c1214", t=0, mat=PAPER).move(0, -0.028, 0)
    p.printed("barcode", -1.20, 2.30, 1.0, -0.032, -5)
    p.printed("this_way_up", 1.65, 1.45, 1.25, -0.028, 90)
    return stuffed(p, (-1.1, 0.50, 0.50, "#f7eee0"), (1.4, 1.9, 0.36, "#f3c9c0"))


def jk_back():
    p = wall("jk_in_a", 504)
    tape_end(p, 1.1)
    p.printed("barcode", -1.45, 3.45, 1.0, -0.030, 2)
    p.printed("fragile", 0.95, 1.7, 0.95, -0.030, 176)
    p.printed("postmark_big", 1.25, 3.55, 1.25, -0.034, -9)
    return stuffed(p, (-1.95, 0.45, 0.46, "#f3c9c0"), (1.7, 0.40, 0.40, "#bfe0da"))


def flap(w, d, seed, start, tape=False):
    """Lies shut, going towards +y. Outside it is kraft, inside gift paper. The origin is in the middle of the crease, half the board deep:
    turned by 90 degrees it goes on where its wall ends, turned by 180 it lies on the wall's edge. start: where it begins behind the crease."""
    p = Round(seed)
    c = shade(K1, 1.05)
    p.sheet(rect(w, d), c, t=JT, bevel=0.055)
    folded(p, 0.0, shade(c, 0.93))
    if tape:
        p.decal([(-w / 2 + 0.02, d - 0.40)] + [(-w / 2 + 0.1 + (w - 0.2) * i / 26, d - 0.40 + (0.05 if i % 2 else 0.0)) for i in range(27)] + [(w / 2 - 0.02, d - 0.40), (w / 2 - 0.02, d - 0.05), (-w / 2 + 0.02, d - 0.05)], "#dcb786", TAPE, 1.0, -0.018)
    p.sheet(rect(w, d), MUSTARD, t=0, mat=PAPER).turn(180, "Z").move(0, JT, 0)
    q = d / (w * 440 / 460)
    b0, b1 = kit.DECALS["jk_in"][1], kit.DECALS["jk_in"][3]
    cut_print(p, "jk_in", 0, d / 2, w - 0.1, d - 0.1)
    for f in last_faces(p):
        for l in f.loops:
            u, v = l[p.uv].uv
            l[p.uv].uv = (u, b0 + (v - b0) * q)
    p.turn(180, "Z").move(0, JT, 0)
    return whole(p).lay(0, start, JT / 2)


def jk_flap_long():
    return flap(JW - 0.05, JW / 2 - 0.015, 505, -JT / 2, tape=True)


def jk_flap_short():
    return flap(JW - 2 * JT - 0.08, JW / 2 - JT - 0.12, 506, JT / 2 + 0.01)


def tissue(p, x, y, z, r, color, seed):
    """A ball of the thin paper that rustles."""
    m = p.mark()
    q = random.Random(seed)
    o = Vector((q.uniform(-9, 9), q.uniform(-9, 9), q.uniform(-9, 9)))

    def f(u, v):
        d = Vector((math.cos(u) * math.sin(v), math.sin(u) * math.sin(v), math.cos(v)))
        k = r * (0.92 + 0.42 * noise.noise(d * 2.1 + o) + 0.30 * abs(noise.noise(d * 4.3 - o)))
        return d.x * k, d.y * k, max(d.z * k * 0.62, -0.02)
    surf(p, f, [math.tau * i / 8 for i in range(9)], [math.pi * j / 4 for j in range(5)], color, PAPER, closed=True, smooth=False)
    return p.group(m).move(x, y, z)


def stuffed(p, *bits):
    """Tissue that clings to the inside of a wall: (x, z, size, colour)."""
    for i, (x, z, r, c) in enumerate(bits):
        tissue(p, 0, 0, 0, r, c, 30 + i * 7 + int(x * 10)).turn(-90, "X").move(x, JT, z)
    return p


def jk_floor():
    p = Round(507)
    w = JW - 2 * JT - 0.03
    p.sheet(rect(JW - 0.14, JW - 0.14, 0, -(JW - 0.14) / 2), shade(K1, 0.62), t=0, mat=CARD).lay(0, 0, 0.055)       # the crease the walls fold along
    p.sheet(rect(JW - 0.14, JW - 0.14, 0, -(JW - 0.14) / 2), shade(K1, 0.8), t=0, mat=CARD).hang(0, 0, 0.012)       # seen when he hops
    p.sheet(rect(w, w, 0, -w / 2), MUSTARD, t=JT, mat=PAPER, bevel=0.03, edge_col=CORE).lay(0, 0, JT)
    p.printed("jk_in", 0, 0, w - 0.1, -0.012, w=w - 0.1).lay(0, 0, JT)
    spun(p, [(1.24, 0.0), (1.24, 0.08, shade(STEEL2, 0.6), TIN), (1.16, 0.13, STEEL2, TIN), (0.80, 0.13, shade(STEEL2, 0.85), TIN), (0.72, 0.07, shade(STEEL2, 0.6), TIN), (0, 0.07, shade(STEEL2, 0.7), TIN)], 22, 0, 0, JT, sharp=30)
    for a in (45, 135, 225, 315):
        k = math.radians(a)
        screw(p, 0, 0, 0.12).turn(-90, "X").move(math.cos(k) * 0.99, math.sin(k) * 0.99, JT + 0.13)
    for i, (x, y, r, c) in enumerate(((-1.7, -1.65, 0.62, "#f7eee0"), (1.75, -1.5, 0.52, "#f3c9c0"), (1.55, 1.75, 0.66, "#f7eee0"), (-1.8, 1.55, 0.5, "#bfe0da"), (-0.2, -1.95, 0.40, "#f3c9c0"), (0.1, 1.98, 0.42, "#f7eee0"))):
        tissue(p, x, y, JT, r, c, i + 3)
    return p


def jk_peep():
    """An eye on a bit of dark board. The game puts it behind the tear while the lid is shut."""
    p = Round(508)
    p.sheet(rrect(1.75, 1.45, 0.2, 0, -0.72, 2), "#2a1c1a", t=0.06, mat=PAPER, back=True).move(0, 0.02, 0)
    return soft(p.eye(0.05, 0.0, 0.40, 0.0, iris="#f0a11c", n=18))


RR, RP, RW = 0.92, 0.60, 0.105                              # the spring: how wide, how much a winding climbs, how thick the wire is


def jk_ring():
    """One winding. It climbs by RP: strung that far apart its ends meet. The seam is at the side, where a spring that bows to the front or the back neither opens nor shuts."""
    p = Round(509)
    n, over = 20, 3.0
    pts = []
    for i in range(n + 1):
        a = -over + (360 + 2 * over) * i / n
        pts.append((math.cos(math.radians(a)) * RR, math.sin(math.radians(a)) * RR, RP * (a / 360 - 0.5)))
    p.wire(pts, RW, STEEL2, TIN, k=6)
    for f in last_faces(p):                                 # drawn wire, smooth along its way
        a0 = math.atan2(f.calc_center_median().y, f.calc_center_median().x)
        for l in f.loops:
            a = (math.atan2(l.vert.co.y, l.vert.co.x) - a0 + math.pi) % math.tau - math.pi + a0
            l[p.uv].uv = (a * 0.06, l.vert.co.z * 0.004)
    return p


# --- the puppet ----------------------------------------------------------------------------------------------------------------------------
TORSO = [(0.0, 0.70), (0.18, 0.94), (0.55, 1.18), (0.95, 1.22), (1.35, 1.06), (1.68, 0.80), (1.92, 0.46), (2.05, 0.34)]
BODY_H = 2.0                                                  # from the spring to the neck
SHOULDER = (1.02, 0.02, 1.47)


def torso(u, z, more=0.0):
    r = curve(TORSO, z) + more
    return math.sin(u) * r, -math.cos(u) * r * 0.86 - 0.05 * math.sin(math.pi * min(1, z / 1.9)), z


def pleats(p, r0, r1, z, up, n, a, b, tilt=0.0, turn=0.0, drop=0.0):
    """A collar of folded paper, both sides of it."""
    m = p.mark()
    ring = []
    for i in range(2 * n):
        t = math.tau * i / (2 * n) + turn
        s = 1 if i % 2 else -1
        q = p.rng.uniform(0.95, 1.05)
        ring.append(((math.cos(t) * r0, math.sin(t) * r0, z + s * up * 0.35), (math.cos(t) * r1 * q, math.sin(t) * r1 * q, z + s * up - drop)))
    for i in range(2 * n):
        (i0, o0), (i1, o1) = ring[i], ring[(i + 1) % (2 * n)]
        c = a if i % 2 else b
        for w in (1, -1):
            q = [i0, o0, o1, i1]
            f = p._face([p.bm.verts.new((v[0], v[1], v[2] + 0.006 * w)) for v in (q if w > 0 else q[::-1])], c if w > 0 else shade(c, 0.80), PAPER)
            p._paint((f,), c if w > 0 else shade(c, 0.80), PAPER)
    small(p.group(m))                                       # baked shade on paper this thin only looks like dirt: it gets its own
    tone(p, lambda c_: 0.52 + 0.50 * min(1.0, max(0.0, (math.hypot(c_.x, c_.y) - r0) / (r1 - r0))) ** 0.7)
    if tilt:
        p.turn(tilt, "X", about=(0, 0, z))
    return p


def jk_body():
    """Belly, waistcoat and ruff. Sits on the spring with a tin cup."""
    p = Round(510)
    spun(p, [(0, -0.06), (0.98, -0.06, shade(STEEL2, 0.6), TIN), (1.03, 0.0, STEEL2, TIN), (1.03, 0.14, STEEL2, TIN), (0.90, 0.18, shade(STEEL2, 0.8), TIN)], 20, sharp=30)
    surf(p, torso, [math.tau * i / 16 for i in range(17)], [0.1, 0.36, 0.8, 1.15, 1.52, 1.8, 2.05], PAPERW, PAPER, closed=True)
    for i in range(3):                                      # his shirt: gift paper too
        z = 1.02 + 0.27 * i
        lay_on(p, "jk_dots", torso, -0.80, 0.80, z, z + 0.27, 6, 2, 0.02, (0, 0, 1))
    spun(p, [(0.36, 2.04), (0.0, 2.10, "#6d2a22", PAPER)], 14, 0, -0.04, 0)
    # the waistcoat: shut over the belly, open above
    lap = [(0.12, 0.42), (0.35, 0.18), (0.62, 0.06), (0.98, 0.07), (1.25, 0.28), (1.5, 0.50), (1.82, 0.72)]
    vest = lambda s, z: torso(curve(lap, z) + s * (math.tau - 2 * curve(lap, z)), z, 0.075 + 0.05 * max(0.0, 0.35 - z))
    zs = [0.12, 0.24, 0.40, 0.62, 0.80, 0.98, 1.15, 1.32, 1.5, 1.68, 1.82]
    surf(p, vest, grid(0, 1, 26), zs, WHITE, TARTAN, mid=(0, 0, 0.9), scale=0.72)
    for s in (0, 1):
        p.wire([Vector(vest(s, z)) for z in zs], 0.05, MUSTARD, PAPER, k=5)
        small(p)
    p.wire([Vector(vest(s, 0.12)) for s in grid(0, 1, 26)], 0.05, MUSTARD, PAPER, k=4)
    small(p)
    for z, r, c in ((0.66, 0.17, TEAL), (0.98, 0.15, MUSTARD)):
        q = torso(0.0, z, 0.10)
        button(p, q[0], q[2], r, q[1], c)
    q = torso(0.02, 1.27, 0.03)                             # the third one is gone, only the thread is left
    small(p.wire([(q[0] - 0.05, q[1], 1.29), (q[0], q[1] - 0.05, 1.27), (q[0] + 0.02, q[1] - 0.09, 1.16), (q[0] + 0.07, q[1] - 0.08, 1.08)], 0.02, TOMATO, KNIT, k=4))
    # pockets
    for s in (-1, 1):
        o = [Vector(torso(s * (0.52 + 0.36 * i / 4), 0.70 + 0.03 * i, 0.10)) for i in range(5)]
        small(p.wire(o, 0.055, MUSTARD, PAPER, k=5))
    for s in (-1, 1):                                       # sleeve holes
        ring = [(s * (SHOULDER[0] - 0.02), SHOULDER[1] + math.cos(math.tau * i / 12) * 0.33, SHOULDER[2] + math.sin(math.tau * i / 12) * 0.33) for i in range(12)]
        p.wire(ring, 0.07, MUSTARD, PAPER, closed=True, k=5)
        p.ball(0.24, "#5b2a22", 8, 5, PAPER).move(s * (SHOULDER[0] - 0.05), SHOULDER[1], SHOULDER[2])
    # the tag nobody has read
    m = p.mark()
    p.sheet([(-0.56, -0.17), (-0.40, -0.33), (0.58, -0.33), (0.58, 0.33), (-0.40, 0.33), (-0.56, 0.17)], "#f0dcae", t=0.035, mat=PAPER, bevel=0.01, back=True)
    p.printed("jk_tag", 0.02, 0, 0.64, -0.014)
    p.group(m).turn(62, "Y").turn(-13, "X").turn(16, "Z")
    q = Vector(torso(0.36, 0.92, 0.22))
    p.move(q.x + 0.10, q.y - 0.05, q.z - 0.42)
    a = Vector(torso(0.02, 0.98, 0.14))
    small(p.wire([a, a.lerp(q, 0.5) + Vector((0, -0.05, -0.05)), (q.x + 0.32 - 0.48, q.y - 0.10, q.z + 0.02)], 0.022, TOMATO, KNIT, k=4))
    # the ruff
    pleats(p, 0.34, 1.62, 1.90, 0.17, 17, TEAL, shade(TEAL, 0.72), tilt=7, drop=0.10)
    pleats(p, 0.30, 1.34, 2.02, 0.16, 15, PAPERW, "#e9b9a0", tilt=7, turn=0.1, drop=0.02)
    return p


# --- his head
HZ, HA, HB, HH = 1.27, 1.17, 1.06, 1.14                     # the middle, half its width, depth and height
JAW = (0.20, 0.70)                                           # y and z of the hinge


def skull(u, t, more=0.0):
    """Papier-mache over a small box. u: round it, 0 is the nose; t: from the crown (0) down to the chin (pi)."""
    su, cu = math.sin(u), math.cos(u)
    st, ct = max(math.sin(t), 0.0) ** 0.72, math.copysign(abs(math.cos(t)) ** 0.80, math.cos(t))
    low = 0.5 - 0.5 * ct                                     # 0 crown, 1 chin
    a = HA * (0.90 + 0.20 * math.sin(math.pi * min(1.0, low * 1.25)) * low + 0.02)
    b = HB * (0.95 + 0.07 * low)
    n = 3.1
    r = ((abs(su) / a) ** n + (abs(cu) / b) ** n) ** (-1 / n)
    cheek = math.exp(-((abs(u) - 0.86) / 0.34) ** 2 - ((low - 0.62) / 0.13) ** 2) * 0.15
    chin = math.exp(-(u / 0.55) ** 2 - ((low - 0.90) / 0.10) ** 2) * 0.16
    brow = math.exp(-(u / 0.9) ** 2 - ((low - 0.20) / 0.10) ** 2) * 0.05
    q = Vector((su * r * st, -cu * r * st, HH * ct))
    k = 1 + (cheek + chin + brow + more) / max(q.length, 0.3) + 0.022 * noise.noise(q * 1.7) + 0.012 * noise.noise(q * 4.1)
    return q.x * k, q.y * k, HZ + q.z * k


def at_z(u, z, more=0.0):
    """The place on the skull that far round and that high."""
    lo, hi = 0.0, math.pi
    for _ in range(22):
        t = (lo + hi) / 2
        if skull(u, t, more)[2] > z:
            lo = t
        else:
            hi = t
    return skull(u, (lo + hi) / 2, more)


def lip(u):
    """The line of his mouth. The corners go down."""
    return 0.93 - 0.115 * u * u


JW2 = 1.42                                                  # how far round the jaw goes


def upper(u, s):
    """The head above the mouth. s: 0 the crown, 1 the rim."""
    a = abs(u)
    rim = lip(min(a, JW2)) if a < JW2 else lip(JW2) - (lip(JW2) - 0.30) * min(1.0, (a - JW2) / 0.16)
    top = HZ + HH
    z = top - (top - rim) * s
    return at_z(u, z) if s > 0.0 else skull(u, 0.0)


def jk_head():
    """Origin in the neck. The lower jaw is a piece of its own."""
    p = Round(511)
    us = [-math.pi + math.tau * i / 34 for i in range(35)]
    ss = [0.0, 0.05, 0.13, 0.22, 0.31, 0.40, 0.49, 0.58, 0.67, 0.76, 0.85, 0.93, 1.0]
    # whoever painted him ran out of red behind the ears: there he is still newspaper
    surf(p, upper, us, ss, lambda u, s: TOMATO if abs(u) < 2.0 else "#e8dcc2", lambda u, s: PAPER if abs(u) < 2.0 else NEWS, closed=True, mid=(0, 0, 1.4), scale=1.5)
    tone(p, lambda c: (1.0 - 0.30 * max(0.0, min(1.0, (0.75 - c.z) / 0.5))) * (1.0 + 0.10 * noise.noise(c * 2.6) + 0.07 * noise.noise(c * 6.0)))
    for s in (-1, 1):
        for k in range(3):
            lay_on(p, "jk_brush", upper, s * 1.72, s * (2.62 + 0.14 * k), 0.04 + 0.32 * (k + 1), 0.04 + 0.32 * k, 4, 3, 0.016, (0, 0, 1.4), (0, k / 3, 1, (k + 1) / 3))
    # the roof of his mouth, and the dark behind it
    rim = [Vector(upper(u, 1.0)) for u in us[:-1]]
    before = p._begin()
    vs = [p.bm.verts.new(q * 0.985) for q in rim]
    c = p.bm.verts.new((0, 0.0, 0.98))
    for i in range(len(vs)):
        p._face((vs[i], vs[(i + 1) % len(vs)], c), "#5c1420", PAPER)
    p._end(before)
    for f in last_faces(p):
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
    spun(p, [(0.0, -0.14), (0.34, -0.14, "#6d2a22", PAPER), (0.40, 0.10, "#6d2a22", PAPER), (0.62, 0.34, "#6d2a22", PAPER), (0.78, 0.72, "#3a0f18", PAPER), (0.80, 0.98, "#3a0f18", PAPER)], 14, 0, 0.14, 0)
    # upper teeth: a strip of paper, cut with the scissors
    n = 9
    for i in range(n):
        u0, u1 = -1.02 + 2.04 * i / n, -1.02 + 2.04 * (i + 1) / n
        um = (u0 + u1) / 2
        long = (0.30, 0.25, 0.33, 0.28, 0.34, 0.26, 0.33, 0.24, 0.29)[i]
        a, b, m_ = Vector(at_z(u0, lip(u0) + 0.03, -0.07)), Vector(at_z(u1, lip(u1) + 0.03, -0.07)), Vector(at_z(um, lip(um) - 0.02, -0.09))
        tooth(p, a, b, m_ - Vector((0, 0, long)), ("#f8f0dc", "#efe4c8")[i % 2])
    # the upper lip: a roll of paper
    small(p.wire([Vector(at_z(u, lip(u) + 0.01, 0.02)) for u in grid(-JW2 + 0.04, JW2 - 0.04, 18)], 0.075, shade(TOMATO, 0.72), PAPER, k=5))
    # his nose is the cork of a better party, and it is up in the air
    m = p.mark()
    spun(p, [(0.17, -0.25), (0.18, 0.14, "#c08748", CORK), (0.265, 0.23, "#cf9654", CORK), (0.295, 0.36, "#d9a162", CORK), (0.255, 0.49, "#e3b073", CORK), (0.13, 0.565, "#e8b97e", CORK), (0, 0.575, "#e8b97e", CORK)], 14, sharp=70)
    p.group(m).turn(60, "X")
    q = at_z(0.02, 1.26)
    p.move(q[0], q[1] + 0.08, q[2])
    # eyes: one of them is bigger, and does not believe a word
    for x, z, rr, ir, tz, tx in ((0.51, 1.66, 0.475, "#f0a11c", 13, 4), (-0.54, 1.60, 0.34, "#28a59c", -13, 3)):
        m = p.mark()
        soft(p.eye(0, 0, rr, 0, iris=ir, n=20))
        turned(p, [(rr * 1.16, 0.42), (rr * 1.27, 0.34, "#3a3444", PLASTIC), (rr * 1.27, -rr * 0.12, "#2c2836", PLASTIC), (rr * 1.10, -rr * 0.20, "#4a4456", PLASTIC)], 20, sharp=50)
        p.group(m).turn(tx, "X").turn(tz, "Z")
        q = at_z(math.atan2(x, 1.02), z)
        p.move(x, q[1] - 0.05, z)
    # eyebrows: felt, cut with pinking shears
    for pts, w in ((((0.02, 2.08), (0.30, 2.30), (0.66, 2.36), (1.02, 2.20)), 0.25), (((-1.00, 2.02), (-0.72, 2.05), (-0.40, 1.98), (-0.10, 1.84)), 0.24)):
        brow_(p, pts, w)
    # ears: the cord handles of a gift bag
    for s in (-1, 1):
        q = Vector(at_z(s * 1.62, 1.62))
        ear = [(q.x + s * d, q.y + e, q.z + f) for d, e, f in ((-0.06, 0.12, 0.22), (0.14, 0.14, 0.32), (0.36, 0.16, 0.24), (0.44, 0.16, 0.0), (0.36, 0.14, -0.26), (0.12, 0.10, -0.36), (-0.06, 0.08, -0.26))]
        small(p.wire(smooth_line(ear), 0.062, "#c89a58", KNIT, k=5))
    # the ribbon nobody pulled. It goes on over his chin
    for mid_, end in ((0.0, lip(0.0) + 0.05), (math.pi, 0.36)):
        surf(p, lambda u, v: at_z(mid_ + u, HZ + HH - 0.002 - (HZ + HH - end) * v, 0.032), [-0.135, 0.135], grid(0, 1, 9), TEAL, PAPER, mid=(0, 0, 1.2))
    # newspaper that shows through the paint
    lay_on(p, "jk_news", skull, 1.02, 1.56, 1.52, 1.16, 5, 3, 0.022, (0, 0, HZ), (0, 0.25, 0.55, 0.96))
    lay_on(p, "jk_news", skull, -1.56, -1.02, 1.28, 0.90, 5, 3, 0.022, (0, 0, HZ), (0.42, 0.05, 1, 0.7))
    # paper fasteners hold the jaw
    for s in (-1, 1):
        m = p.mark()
        screw(p, 0, 0, 0.17, 0, OLDBRASS)
        p.group(m).turn(90 * s, "Z")
        q = at_z(s * math.pi / 2, JAW[1])
        p.move(s * (abs(q[0]) + 0.02), JAW[0], JAW[1])
    return p


def smooth_line(pts, times=1):
    """Round the corners of an open line in space."""
    P = [Vector(q) for q in pts]
    for _ in range(times):
        out = [P[0]]
        for a, b in zip(P, P[1:]):
            out += [a.lerp(b, 0.25), a.lerp(b, 0.75)]
        P = out + [P[-1]]
    return P


def tooth(p, a, b, tip, color, t=0.05):
    """A triangle of card with a little thickness, from the gum a b to its tip."""
    n = (b - a).cross(tip - a).normalized()
    if n.y > 0:
        n = -n
    before = p._begin()
    f_ = [a + n * t / 2, b + n * t / 2, tip + n * t / 4]
    k_ = [a - n * t / 2, b - n * t / 2, tip - n * t / 4]
    fv, kv = [p.bm.verts.new(q) for q in f_], [p.bm.verts.new(q) for q in k_]
    fs = [p._face(fv, color, PAPER), p._face(kv[::-1], shade(color, 0.8), PAPER)]
    for i in (1, 2):
        j = (i + 1) % 3
        fs.append(p._face((fv[i], kv[i], kv[j], fv[j]), shade(color, 0.7), PAPER))
    bmesh.ops.recalc_face_normals(p.bm, faces=fs)
    for f in fs:
        f[p.edge] = 1
    return p._end(before)


def brow_(p, pts, w, color="#1d1a30"):
    """A felt eyebrow that lies on his forehead."""
    c = [(q[0], q[1]) for q in smooth_line([(x, z, 0) for x, z in pts], 2)]
    n = len(c)
    top, low = [], []
    for i, (x, z) in enumerate(c):
        s = i / (n - 1)
        k = w * (0.55 + 0.45 * math.sin(math.pi * min(1, max(0, s * 0.86 + 0.10))))
        top.append((x, z + k / 2))
        low.append((x, z - k / 2 + (0.05 if i % 2 else 0.0)))
    before = p._begin()
    rows = []
    for out in (0.10, 0.0):
        for line in (top, low):
            row = []
            for x, z in line:
                q = at_z(math.atan2(x, 0.98), min(z, HZ + HH * 0.93))
                row.append(p.bm.verts.new((x, q[1] - 0.05 - out, z)))
            rows.append(row)
    a, b, c_, d = rows                                       # front top, front low, back top, back low
    fs = []
    for i in range(n - 1):
        fs.append(p._face((a[i], b[i], b[i + 1], a[i + 1]), color, KNIT))
        fs.append(p._face((a[i], a[i + 1], c_[i + 1], c_[i]), shade(color, 1.3), KNIT))
        fs.append(p._face((b[i], d[i], d[i + 1], b[i + 1]), shade(color, 0.7), KNIT))
    for i in (0, n - 1):
        fs.append(p._face((a[i], c_[i], d[i], b[i]) if i else (a[i], b[i], d[i], c_[i]), color, KNIT))
    p._paint(fs, color, KNIT, 1.6)
    bmesh.ops.recalc_face_normals(p.bm, faces=fs)
    for f in fs:
        f[p.edge] = 1
    return p._end(before)


def jk_jaw():
    """Chin, lower teeth, tongue. Origin in the line through both fasteners; it opens by turning about x, about 30 degrees."""
    p = Round(512)
    gap = 0.19
    us = grid(-JW2, JW2, 20)

    def out(u, s, more=0.0):
        top = lip(u) - gap
        return at_z(u, top - (top - (HZ - HH + 0.02)) * s, more)
    ss = [0, 0.16, 0.34, 0.52, 0.70, 0.84, 0.94]
    surf(p, lambda u, s: out(u, s, 0.02), us, ss, TOMATO, PAPER, mid=(0, 0.2, 0.7), scale=1.5)
    tone(p, lambda c: (1.0 - 0.32 * max(0.0, min(1.0, (0.45 - c.z) / 0.35))) * (1.0 + 0.10 * noise.noise(c * 2.6) + 0.07 * noise.noise(c * 6.0)))
    surf(p, lambda u, s: out(u, s * 0.80, -0.13), us, [0, 0.35, 0.7, 1.0], "#4a1220", PAPER, mid=(0, 0.2, 0.7))
    bmesh.ops.reverse_faces(p.bm, faces=list(last_faces(p)))              # we look into it
    surf(p, lambda u, s: Vector(out(u, 0.94, 0.02)).lerp(Vector((0, 0.05, 0.24)), s), us, [0, 1], shade(TOMATO, 0.7), PAPER, mid=(0, 0, 1.0))
    surf(p, lambda u, s: Vector(out(u, 0.80, -0.13)).lerp(Vector((0, 0.05, 0.36)), s), us, [0, 1], "#3a0f18", PAPER, mid=(0, 0, -1.0))
    # lower lip and the cut ends of the paper
    small(p.wire([Vector(at_z(u, lip(u) - gap - 0.02, -0.03)) for u in us], 0.070, shade(TOMATO, 0.78), PAPER, k=6))
    for i in (0, -1):
        A = [Vector(out(us[i], s, 0.02)) for s in ss]
        B = [Vector(out(us[i], s * 0.80, -0.13)) for s in ss]
        for j in range(len(ss) - 1):
            p.poly([A[j], A[j + 1], B[j + 1], B[j]], "#8c2a22", PAPER, both=True)
    small(p)
    n = 8
    for i in range(n):
        u0, u1 = -0.92 + 1.84 * i / n, -0.92 + 1.84 * (i + 1) / n
        um = (u0 + u1) / 2
        long = (0.24, 0.30, 0.22, 0.28, 0.25, 0.31, 0.22, 0.27)[i]
        a, b, m_ = (Vector(at_z(q, lip(q) - gap - 0.04, -0.13)) for q in (u0, u1, um))
        tooth(p, a, b, m_ + Vector((0, 0.02, long)), ("#efe4c8", "#f8f0dc")[i % 2])
    surf(p, lambda u, v: out(u, v, 0.052), [-0.135, 0.135], [0.02, 0.2, 0.4, 0.6, 0.8, 0.94], TEAL, PAPER, mid=(0, 0.2, 0.7))
    # tongue: a bit of ribbon
    ribbon(p, [(0.05, 0.30, 0.50), (0.02, -0.10, 0.58), (0.0, -0.45, 0.56), (0.0, -0.72, 0.50), (0.0, -0.80, 0.44)], (0.26, 0, 0), "#e8727c", KNIT, 0.05)
    return whole(p).move(0, -JAW[0], -JAW[1])


def loop_(p, long, w, puff, color, deg, up=0.0, lean=0.0, n=9):
    """One loop of a bow, from the knot out to its left and back. The ribbon stands on its edge, so one sees its broad side; lean tips it over."""
    m = p.mark()
    pts, side = [], []
    for i in range(n + 1):
        a = math.tau * i / n
        x = long * (0.5 - 0.5 * math.cos(a)) ** 0.8
        pts.append((x, puff * math.sin(a) * (0.30 + 0.70 * x / long), 0.05 * math.sin(a)))
        k = w * (0.32 + 0.68 * min(1.0, x / long * 1.5))
        side.append((0.0, 0.0, k))
    ribbon(p, pts, side, color, PAPER, 0.03)
    return p.group(m).turn(lean, "X").turn(-up, "Y").turn(deg, "Z")


def jk_hat():
    """A present on the head of a present. It has been sat on. Origin where it touches his head."""
    p = Round(513)
    w, h = 0.62, 0.86
    lean = lambda x, y, z: (x + 0.26 * (z / h) ** 1.4, y + 0.04 * z, z + 0.09 * x * (z / h))
    m = p.mark()
    for i, (a, b) in enumerate((((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w)))):
        n = 6
        for k in range(n):                                  # striped paper
            q0, q1 = Vector(a).lerp(Vector(b), k / n), Vector(a).lerp(Vector(b), (k + 1) / n)
            for j in range(2):
                p._quad((q0.x, q0.y, h * j / 2), (q1.x - q0.x, q1.y - q0.y, 0), (0, 0, h / 2), (MUSTARD, PAPERW)[k % 2], PAPER)
    p._quad((-w, w, 0), (2 * w, 0, 0), (0, -2 * w, 0), shade(MUSTARD, 0.6), PAPER)
    p.group(m)
    bmesh.ops.remove_doubles(p.bm, verts=p.last, dist=1e-5)
    p.group(m)
    # the lid, and the ribbon across
    k = w + 0.09
    p.box(2 * k, 2 * k, 0.24, TOMATO, mat=PAPER, side=shade(TOMATO, 0.92), top=shade(TOMATO, 1.05), bottom=True).move(0, 0, h - 0.10)
    for q in (0, 90, 180, 270):
        p.panel(0.26, h - 0.10, PAPER, TEAL, 0, -w - 0.02, 0.0).turn(q, "Z")
        p.panel(0.28, 0.25, PAPER, TEAL, 0, -k - 0.02, h - 0.105).turn(q, "Z")
    for q in (0, 90):
        p.box(0.28, 2 * k + 0.02, 0.02, TEAL, mat=PAPER).turn(q, "Z").move(0, 0, h + 0.14 + q * 0.0001)
    p.group(m).warp(lean)
    top = Vector(lean(0, 0, h + 0.17))
    m = p.mark()
    loop_(p, 1.22, 0.42, 0.40, TEAL, 6, 26, -24)
    loop_(p, 1.10, 0.40, 0.38, TEAL, 174, 34, 24)
    loop_(p, 0.80, 0.32, 0.28, shade(TEAL, 1.16), 78, 38, -20)
    loop_(p, 0.76, 0.32, 0.28, shade(TEAL, 1.16), -100, 38, -20)
    for a, l in ((-34, 0.95), (-150, 0.85)):                # tails, their ends cut to points
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ribbon(p, [(c * l * q, s * l * q, z) for q, z in ((0, 0.04), (0.35, 0.14), (0.7, 0.04), (1.0, -0.16))], [(-s * u, c * u, 0) for u in (0.08, 0.13, 0.15, 0.17)], shade(TEAL, 0.9), PAPER, 0.03)
    p.ball(0.17, shade(TEAL, 0.85), 9, 6, PAPER, squash=0.8).move(0, 0, 0.04)
    p.group(m).turn(12, "Y").move(top.x, top.y, top.z)
    return p


# --- arms: two crackers each. They bend where the paper is pinched
ARM, FORE = 1.28, 1.22


def cracker(p, L, r, color, band, frill):
    """From the joint at 0 down to the joint at -L."""
    n = 14
    prof = [(0.0, 0.11), (-0.10, 0.12), (-0.24, r * 0.80), (-0.33, r), (-L * 0.5, r * 1.04), (-L + 0.33, r), (-L + 0.24, r * 0.80), (-L + 0.10, 0.12), (-L, 0.11)]
    before = p._begin()
    rows = [[p.bm.verts.new((math.cos(math.tau * i / n) * rr, math.sin(math.tau * i / n) * rr, z)) for i in range(n)] for z, rr in prof]
    fs = []
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            stripe = color if (i // 2) % 2 else (PAPERW if 2 <= j <= 5 else shade(color, 0.80))
            f = p._face((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]), stripe, PAPER)
            f.smooth = 2 <= j <= 5
            fs.append(f)
    fs += [p._face(rows[0], shade(color, 0.6), PAPER), p._face(rows[-1][::-1], shade(color, 0.6), PAPER)]
    p._end(before)
    for f in fs:
        for l in f.loops:
            l[p.uv].uv = (math.atan2(l.vert.co.y, l.vert.co.x) * 0.06, l.vert.co.z * 0.2)
    # a ribbon round its middle
    spun(p, [(r * 1.04, -L * 0.5 - 0.15), (r * 1.12, -L * 0.5 - 0.13, shade(band, 0.8), PAPER), (r * 1.12, -L * 0.5 + 0.13, band, PAPER), (r * 1.04, -L * 0.5 + 0.15, shade(band, 0.8), PAPER)], n, sharp=30)
    for z, up in ((-0.13, 1), (-L + 0.13, -1)):              # frills at both ends, a string where it is tied
        k = 9
        for w in (1, -1):
            ring = []
            for i in range(2 * k):
                a = math.tau * i / (2 * k)
                o = r * (1.12 if i % 2 else 0.86)
                ring.append(((math.cos(a) * 0.12, math.sin(a) * 0.12, z), (math.cos(a) * o, math.sin(a) * o, z + up * (0.31 if i % 2 else 0.25))))
            for i in range(2 * k):
                (i0, o0), (i1, o1) = ring[i], ring[(i + 1) % (2 * k)]
                v = [p.bm.verts.new(t) for t in (i0, o0, o1, i1)]
                f = p._face(v, frill if i % 2 else shade(frill, 0.88), PAPER)
                f.normal_update()
                c = f.calc_center_median()
                if (f.normal.dot(Vector((c.x, c.y, -up * 0.2))) < 0) == (w > 0):
                    f.normal_flip()
                if w < 0:
                    for l in f.loops:
                        l[p.col] = (*(v_ * 0.62 for v_ in l[p.col][:3]), l[p.col][3])
                f[p.edge] = 1
        spun(p, [(0.10, z - 0.05), (0.155, z, TOMATO, KNIT), (0.10, z + 0.05, TOMATO, KNIT)], 8)
        small(p)
    return whole(p)


def jk_arm():
    return cracker(Round(514), ARM, 0.27, MUSTARD, TOMATO, PAPERW)


def jk_fore():
    return cracker(Round(515), FORE, 0.29, MUSTARD, TEAL, PAPERW)


def mitten(s, seed):
    """s = 1: his left hand. Hangs from the wrist, the palm looks back (+y): once the arm is up, it looks at you."""
    p = Round(seed)
    L = 1.06
    wool, wool2 = "#35c2b6", "#f7eedd"

    def hand(u, v):                                          # v: 0 the cuff, 1 the finger tips
        w = curve([(0, 0.24), (0.14, 0.30), (0.36, 0.44), (0.62, 0.47), (0.80, 0.42), (0.92, 0.29), (0.98, 0.14), (1.0, 0.0)], v)
        t = curve([(0, 0.21), (0.14, 0.21), (0.36, 0.22), (0.62, 0.19), (0.80, 0.16), (0.92, 0.12), (0.98, 0.06), (1.0, 0.0)], v)
        c, q = math.cos(u), math.sin(u)
        c, q = math.copysign(abs(c) ** 0.8, c), math.copysign(abs(q) ** 0.8, q)
        return s * 0.06 * v + c * w, q * t + 0.30 * v * v - 0.03, -L * v
    surf(p, hand, [math.tau * i / 16 for i in range(17)], [0, 0.12, 0.26, 0.38, 0.47, 0.56, 0.68, 0.80, 0.88, 0.95, 1.0], lambda u, v: wool2 if 0.38 < v < 0.56 else wool, KNIT, closed=True, scale=1.1)
    a, b = Vector((-s * 0.20, 0.04, -0.30)), Vector((-s * 0.74, 0.22, -0.70))
    d = (b - a).normalized()
    e1 = Vector((0, 1, 0)).cross(d).normalized()
    e2 = d.cross(e1)

    def thumb(u, v):
        w = curve([(0, 0.17), (0.3, 0.19), (0.65, 0.185), (0.86, 0.13), (0.96, 0.06), (1, 0.0)], v)
        return a.lerp(b, v) + (e1 * math.cos(u) + e2 * math.sin(u) * 0.86) * w
    surf(p, thumb, [math.tau * i / 10 for i in range(11)], [0, 0.3, 0.6, 0.8, 0.93, 1.0], shade(wool, 0.94), KNIT, closed=True, scale=1.1)
    # the cuff, turned over, in ribs
    n = 24
    k = lambda i, r: r + (0.016 if i % 2 else -0.016)
    rows = [[(math.cos(math.tau * i / n) * k(i, r), math.sin(math.tau * i / n) * k(i, r), z) for i in range(n)] for z, r in ((0.05, 0.20), (0.07, 0.29), (0.01, 0.365), (-0.10, 0.385), (-0.20, 0.365), (-0.27, 0.29), (-0.26, 0.20))]
    loft(p, rows, "#f0b443", DENIM, caps=(False, False), scale=1.5)
    tone(p, lambda c: 1.08 if round(math.atan2(c.y, c.x) / math.tau * n) % 2 else 0.66)
    small(spun(p, [(0.28, 0.05), (0.0, 0.03, "#8a5f1e", PAPER)], 12))
    if s > 0:                                               # somebody has mended it
        lay_on(p, "plaster", hand, -math.pi / 2 - 0.62, -math.pi / 2 + 0.62, 0.80, 0.64, 5, 2, 0.02, (0, 0.05, -0.5))
    return p


def jk_hand_l():
    return mitten(1, 516)


def jk_hand_r():
    return mitten(-1, 517)


BALL = 0.90


def jk_ball():
    """Rubber bands, wound round nothing at all. Every band lies on the ones before it."""
    p = Round(518)
    cols = ("#c9925a", "#2c6fc4", "#e9d6a8", "#1d8f8b", "#d63a2a", "#e3a02c", "#e8727c", "#e9d6a8", "#d63a2a")
    r = p.rng
    small(p.ball(BALL * 0.83, "#8a5f38", 12, 7, PLASTIC))
    n, axes = 20, []
    for i, c in enumerate(cols):
        for _ in range(80):                                 # no two of them the same way round
            ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            if all(abs(ax.dot(q)) < 0.78 for q in axes):
                break
        axes.append(ax)
        a = ax.orthogonal().normalized()
        b = ax.cross(a)
        R = BALL * (0.845 + 0.0195 * i)
        off, w = r.uniform(-0.26, 0.26) * BALL, (0.30, 0.30, 0.26, 0.26, 0.24, 0.20, 0.17, 0.15, 0.13)[i]
        ring = []
        for k in range(n):
            d = a * math.cos(math.tau * k / n) + b * math.sin(math.tau * k / n)
            top = [ax * o + d * math.sqrt(R * R - o * o) for o in (off - w, off + w)]
            ring.append([top[0] * 0.90, top[0], top[1], top[1] * 0.90])
        for k in range(n):
            u, v = ring[k], ring[(k + 1) % n]
            for j in range(3):
                f = p._face([p.bm.verts.new(q) for q in (u[j], u[j + 1], v[j + 1], v[j])], c if j == 1 else shade(c, 0.58), PLASTIC)
                p._paint((f,), c if j == 1 else shade(c, 0.58), PLASTIC, edge=True)
                m = f.calc_center_median()
                if f.normal.dot(m if j == 1 else ax * (j - 1)) < 0:
                    f.normal_flip()
    bmesh.ops.remove_doubles(p.bm, verts=list(p.bm.verts), dist=1e-5)
    for f in p.bm.faces:
        f.smooth = True
    for e in p.bm.edges:
        if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) > 0.8:
            e.smooth = False
    return p


# === Snips ============================================================================================================================
TIP, RING, HOLE = 5.2, (1.46, 2.90), 0.95                      # rivet to tip, the middle of the big handle, how wide it is inside
RING2, SMALLER = (1.27, 2.72), 0.82                            # the other handle and how much smaller it is
Y0, Y1 = -0.02, -0.24                                          # one half lies between these two; the other is the same, turned round
SPINE = [(-5.2, -0.03), (-5.0, -0.15), (-4.6, -0.28), (-4.0, -0.40), (-3.2, -0.50), (-2.4, -0.57), (-1.6, -0.62), (-0.7, -0.68)]
KEEN = [(-5.2, 0.03), (-5.0, 0.10), (-4.6, 0.21), (-4.0, 0.32), (-3.2, 0.43), (-2.4, 0.50), (-1.6, 0.55), (-0.7, 0.60)]
GRIND = [(-5.2, 0.0), (-5.0, 0.0), (-4.6, 0.02), (-4.0, 0.05), (-3.2, 0.09), (-2.4, 0.12), (-1.6, 0.15), (-0.7, 0.18)]


def bow(big, at, u, v, more=0.0, k=1.0):
    """A handle: u goes round the ring, v round the bar it is bent from. 0 of v looks outwards, a quarter turn on looks at you."""
    r0 = HOLE * k + 0.02
    a = (0.235 + 0.055 * math.cos(u - 0.9)) * (0.6 + 0.4 * k) + more
    b = 0.275 * (0.7 + 0.3 * k) + more
    r = r0 + (a - more) + a * math.cos(v)
    return at[0] + math.cos(u) * r, -b * math.sin(v), at[1] + math.sin(u) * r


def snip_half(seed, at, k, left):
    """One half, its handle to its left, its outside looking at you. The other one is turned round afterwards."""
    p = Round(seed)
    # one plate: blade, the wide place round the rivet, the root of the shank
    o = [(x, z) for z, x in SPINE]
    o += [(math.cos(math.radians(a)) * 0.98, math.sin(math.radians(a)) * 0.98) for a in range(222, 118, -13)]
    o += [(0.05, 1.12), (0.60, 1.12)]
    o += [(math.cos(math.radians(a)) * 0.98, math.sin(math.radians(a)) * 0.98) for a in range(38, -42, -13)]
    o += [(x, z) for z, x in GRIND[::-1]]
    p.sheet(o[::-1], STEEL2, t=Y0 - Y1, mat=TIN, bevel=0.045, back=True).move(0, Y1, 0)
    steel(p)
    tone(p, lambda c: (0.80 if c.y > Y0 - 0.01 else 0.90) * (1.0 - 0.22 * math.exp(-(math.hypot(c.x, c.z) / 1.3) ** 4)))
    # the ground edge: a little hollow, so a light runs along it
    rows = []
    for z in (-0.72, -1.0, -1.6, -2.2, -2.8, -3.4, -4.0, -4.5, -4.85, -5.05, -5.19):
        a, b = curve(GRIND, z), curve(KEEN, z)
        rows.append([(a, Y1 + 0.045, z), (a + (b - a) * 0.34, Y1 + 0.112, z), (a + (b - a) * 0.70, Y1 + 0.158, z), (b, Y0 - 0.02, z), (b, Y0, z), (a, Y0, z)])
    loft(p, rows, "#dfe5ef", TIN, sharp=(0, 3, 4, 5))
    steel(p, s=0.05)
    # turned rings round the rivet
    turned(p, [(0.95, 0.0), (0.93, -0.035, shade(STEEL2, 0.7), TIN), (0.83, -0.035, STEEL2, TIN), (0.81, -0.012, shade(STEEL2, 0.6), TIN), (0.66, -0.012, shade(STEEL2, 0.75), TIN)], 28, 0, 0, Y1, sharp=30)
    # shank: flat at the root, round where the handle begins. Enamel, thick and old
    c = Vector((at[0], 0, at[1]))
    d = Vector((0.40 - at[0], 0, 1.05 - at[1])).normalized()
    end = c + d * (HOLE * k + 0.22)
    path = [(Vector((0.33, -0.135, 0.93)), 0.345, 0.128), (Vector((0.35, -0.125, 1.12)), 0.335, 0.145), (Vector((0.35, 0, 1.12)).lerp(end, 0.42) + Vector((-0.02, -0.045, 0)), 0.285, 0.215),
            (Vector((0.35, 0, 1.12)).lerp(end, 0.78), 0.285, 0.255), (end + d * 0.05, 0.37, 0.262), (end - d * 0.10, 0.50, 0.225)]
    loops = []
    for i, (q, w, h) in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0])
        t = Vector((t.x, 0, t.z)).normalized()
        across = Vector((t.z, 0, -t.x))
        e = 0.45 if i < 2 else 0.8
        loops.append([q + across * w * math.copysign(abs(math.cos(math.tau * j / 14)) ** e, math.cos(math.tau * j / 14)) + Vector((0, 1, 0)) * h * math.copysign(abs(math.sin(math.tau * j / 14)) ** e, math.sin(math.tau * j / 14)) for j in range(14)])
    paint = lambda c: 1.0 + 0.07 * noise.noise(c * 1.9) - 0.16 * max(0.0, min(1.0, (1.5 - c.z) / 0.8))
    loft(p, loops, TOMATO, PLASTIC)
    tone(p, paint)
    # the handle
    ring = lambda u, v: bow(1, at, u, v, 0, k)
    surf(p, ring, [math.tau * i / 30 for i in range(31)], [math.tau * j / 10 for j in range(11)], TOMATO, PLASTIC, closed=True, mid=(at[0], 0, at[1]))
    seam(p)
    tone(p, paint)
    # rubber inside, polished by a hundred years of thumbs
    r0 = HOLE * k
    lining = lambda u, v: (at[0] + math.cos(u) * (r0 - 0.055 * math.cos(v) + 0.03), 0.20 * math.sin(v), at[1] + math.sin(u) * (r0 - 0.055 * math.cos(v) + 0.03))
    surf(p, lining, [math.tau * i / 26 for i in range(27)], [-math.pi / 2, -0.8, 0, 0.8, math.pi / 2], lambda u, v: "#35303f" if 3.4 < u < 5.4 else RUBBER, PLASTIC, closed=True, mid=(at[0] + 9, 0, at[1]))
    fix_out(p, lambda c: Vector((at[0] - c.x, 0, at[1] - c.z)))
    # chips in the enamel
    mid = (at[0], 0, at[1])
    q = random.Random(seed)
    for u, l, v, w, a in ((0.4, 1.5, 1.35, 1.5, 0.0), (2.3, 1.3, 1.7, 1.4, 0.3), (4.4, 1.2, 1.2, 1.5, 0.1), (0.9, 1.6, -1.5, 1.5, 0.2), (3.3, 1.4, -1.6, 1.4, 0.0), (5.6, 1.0, 0.2, 1.3, 0.35), (2.0, 1.1, 0.1, 1.2, 0.05)):
        centre = lambda u_, v_, m=mid: ring(u_, v_)
        chips(p, centre, u, u + l, v - w / 2, v + w / 2, at, (a, 0.04, a + 0.62, 0.96))
    if left:                                                # a string round it, for the tag
        u = -0.62
        t = Vector((-math.sin(u), 0, math.cos(u)))
        for j in range(4):
            pts = [Vector(bow(1, at, u, math.tau * i / 10, 0.035, k)) + t * (0.075 * (j - 1.5) + 0.03 * math.sin(math.tau * i / 10)) for i in range(10)]
            p.wire(pts, 0.045, "#d8b27a", KNIT, closed=True, k=5)
            small(p)
        p.ball(0.11, "#d8b27a", 7, 5, KNIT).move(*(Vector(bow(1, at, u, 0.0, 0.10, k))))
        small(p)
        lay_on(p, "plaster", ring, 2.15, 1.42, 0.55, 2.35, 6, 5, 0.02, mid)
    return p


def seam(p):
    """Close what a formula leaves open where it meets itself."""
    bmesh.ops.remove_doubles(p.bm, verts=[v for v in p.last if v.is_valid], dist=1e-4)
    p.last = [v for v in p.last if v.is_valid]
    return p


def fix_out(p, fn):
    """Turn the faces added last to where fn(their middle) points."""
    for f in last_faces(p):
        f.normal_update()
        if f.normal.dot(fn(f.calc_center_median())) < 0:
            f.normal_flip()
    return p


def chips(p, fn, u0, u1, v0, v1, at, part):
    """Chipped enamel on the bar of a handle. Its middle is the bar, not the ring."""
    before = p._begin()
    a0, b0, a1, b1, _ = kit.DECALS["sn_chips"]
    a0, a1 = a0 + (a1 - a0) * part[0], a0 + (a1 - a0) * part[2]
    nu, nv = 7, 4
    rows = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u, v = u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv
            q, o = Vector(fn(u, v)), (Vector(fn(u, 0)) + Vector(fn(u, math.pi))) / 2
            row.append((p.bm.verts.new(q + (q - o).normalized() * 0.014), (a0 + (a1 - a0) * i / nu, b0 + (b1 - b0) * j / nv), o))
        rows.append(row)
    for j in range(nv):
        for i in range(nu):
            q = (rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])
            f = p._face([t[0] for t in q], TOMATO, PRINT, [t[1] for t in q])
            f.smooth = True
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - q[0][2]) < 0:
                f.normal_flip()
    return p._end(before)


_Z = (-4.85, -4.4, -3.8, -3.2, -2.4, -1.6, -0.95)
FLAT = [(curve(SPINE, z) + 0.05, z) for z in _Z] + [(curve(GRIND, z) - 0.05, z) for z in _Z[::-1]]            # where one may engrave: the outside
INNER = [(-curve(SPINE, z) - 0.03, z) for z in _Z] + [(-curve(KEEN, z) + 0.03, z) for z in _Z[::-1]]         # and the inside, seen from there


def engraved(p, more):
    """What stands on a blade: outside the good advice, inside a scale. more: scratches (x, z, size, degrees), outside and inside."""
    o, i = Y1 - 0.014, Y0 + 0.012
    print_in(p, "sn_maker", -0.24, -1.16, 0.31, o, 0, FLAT)
    print_in(p, "sn_motto", -0.22, -2.78, 0.33, o, 90, FLAT, w=2.75)
    for x, z, h, deg in more[0]:
        print_in(p, "sn_scratch", x, z, h, o, deg, FLAT)
    m = p.mark()
    print_in(p, "sn_scale", 0.40, -2.72, 0.33, 0, 87.5, INNER, w=3.7)
    for x, z, h, deg in more[1]:
        print_in(p, "sn_scratch", x, z, h, 0.002, deg, INNER)
    return p.group(m).turn(180, "Z").move(0, i, 0)


def sn_left():
    p = snip_half(521, RING, 1.0, True)
    engraved(p, (((-0.1, -3.7, 1.1, 78), (0.0, -1.2, 0.9, 24)), ((-0.1, -2.0, 1.1, 96), (0.0, -3.9, 0.9, 70))))
    return p


def sn_right():
    p = snip_half(522, RING2, SMALLER, False)
    engraved(p, (((-0.1, -3.3, 1.2, 100), (0.0, -1.5, 0.9, 150)), ((0.05, -1.6, 1.0, 84), (-0.1, -3.4, 1.1, 100))))
    return whole(p).turn(180, "Z")


RIVET = 0.68


def sn_rivet():
    """As large as a plate. The place to aim at: it is the only brass on him."""
    p = Round(523)
    for s in (0, 1):
        m = p.mark()
        turned(p, [(RIVET, 0.03), (RIVET, -0.07, shade(OLDBRASS, 0.55), TIN), (RIVET - 0.04, -0.11, shade(OLDBRASS, 0.75), TIN), (0, -0.11, "#3a2618", TIN)], 26, sharp=40)
        g = 0.085
        for w in (1, -1):                                   # two halves, the slot between them is a real one
            r = RIVET - 0.05
            a0 = math.degrees(math.asin(g / r))
            o = arc(r, a0, 180 - a0, 16)
            p.sheet([(x, z * w) for x, z in o], "#dba644", t=0.12, mat=TIN, bevel=0.05).move(0, -0.225, 0)
            lathe_marks(p, 0, 0, 0.06)
        for w in (1, -1):                                   # punched in by whoever made him
            p.sheet(circle(0.035, 6, w * 0.33, 0.32), "#5a3a16", t=0, mat=PAPER).move(0, -0.232, 0)
        turned(p, [(0.42, 0.0), (0.42, -0.30, shade(OLDBRASS, 0.8), TIN)], 14)                # it goes through both halves: one sees that when it jumps out
        p.move(0, 0.30, 0)
        turned(p, [(RIVET, 0.0), (0.40, 0.0, shade(OLDBRASS, 0.5), TIN)], 26)
        p.move(0, 0.03, 0)
        fix_out(p, lambda c: Vector((0, 1, 0)))
        p.group(m).turn(24 - 57 * s, "Y").move(0, Y1 - 0.01, 0)
        if s:
            p.turn(180, "Z")
    return p


EYE_R = 0.54


def sn_eye():
    """Hangs in its handle on three wires, which end in a hoop: so it can turn there like a wheel."""
    p = Round(524)
    soft(p.eye(0, 0, EYE_R, 0.10, iris="#27b4e6", n=22))
    turned(p, [(EYE_R * 1.2, 0.0), (0.60, -0.10, "#4a4456", PLASTIC), (0.46, -0.27, "#2c2836", PLASTIC), (0.22, -0.36, "#2c2836", PLASTIC), (0.0, -0.375, "#3a3444", PLASTIC)], 20, sharp=60)
    p.turn(180, "Z").move(0, 0.10, 0)
    m = p.mark()
    screw(p, 0, 0, 0.13)
    p.group(m).turn(180, "Z").move(0, 0.47, 0)
    hoop = HOLE - 0.055
    p.wire([(math.cos(math.tau * i / 26) * hoop, 0.0, math.sin(math.tau * i / 26) * hoop) for i in range(26)], 0.042, STEEL2, TIN, closed=True, k=5)
    for i in range(3):                                       # each wire has a curl in it, that makes them soft
        a = math.radians(90 + 120 * i)
        out, side = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        pts = [out * 0.60 + Vector((0, 0.08, 0))]
        for j in range(9):
            b = math.tau * j / 8 - math.pi / 2
            pts.append(out * (0.745 + 0.02 * (j - 4)) + side * 0.065 * math.cos(b) + Vector((0, 0.03 + 0.065 * math.sin(b), 0)))
        pts.append(out * hoop)
        p.wire(pts, 0.036, STEEL2, TIN, k=5)
        small(p)
        p.ball(0.07, OLDBRASS, 7, 4, TIN).move(*(out * hoop))
        small(p)
    return p


def sn_tag():
    """Origin at the top of its string."""
    p = Round(525)
    l = 0.62
    w, h = 0.98, 1.54
    o = [(-w / 2, -h), (w / 2, -h), (w / 2, -0.26), (w / 2 - 0.26, 0), (-w / 2 + 0.26, 0), (-w / 2, -0.26)]
    m = p.mark()
    p.sheet(o, "#dcae6b", t=0.04, mat=PAPER, bevel=0.012, holes=[circle(0.055, 8, 0, -0.15)]).move(0, -0.02, 0)
    p.sheet(o, "#d3a35f", t=0, mat=PAPER, holes=[circle(0.055, 8, 0, -0.15)]).turn(180, "Z").move(0, 0.02, 0)
    for s, name in ((0, "sn_tag_a"), (1, "sn_tag_b")):
        cut_print(p, name, 0, -h / 2, w, h, offset(o, -0.015), [circle(0.06, 8, 0, -0.15)], y=-0.032)
        if s:
            p.turn(180, "Z")
    p.group(m).move(0, 0, -l + 0.15)
    for s in (-1, 1):
        small(p.wire([(0, 0, 0), (s * 0.03, s * 0.05, -l * 0.5), (0, s * 0.055, -l + 0.06), (0, 0, -l)], 0.026, "#d8b27a", KNIT, k=4))
    return p


# === the Inspector =====================================================================================================================
YELLOW, GREENV, WAX = "#f2bd2b", "#1f8f5e", "#a81e2a"
BX, BY = 4.4, 2.5                                            # half the body, to its left and to its back
HIPS = (4.6, 2.5, 1.0)                                       # where the hips turn
LIMB, STEP, RULE_T, RULE_W = 3.8, 0.20, 0.15, 0.74           # a limb from pivot to pivot, how far neighbours lie apart, how thick and wide it is
NECK_AT, NECK_L = (0.0, -1.55, 0.80), 2.0
LENS = (0.0, -1.72, 1.305)                                   # the eye, seen from where the head sits on its neck
LID_R = 0.80
DIAL = (-3.24, 1.32)                                          # x and z on the front of its right shoulder
GUN_AT, REEL_AT, STAMP_AT = (3.24, -2.50, 1.02), (4.96, 0.15, 1.42), (-3.2, 1.45, 2.74)
RECEIPT, FOOT = 1.36, 0.80                                    # one length of paper; from the last pivot to the ground


def rr_loop(w, h, r, z0=0.0, n=3):
    """A rounded rectangle as places in the plane y = 0, for loft()."""
    return [(x, z) for x, z in rrect(w, h, min(r, w * 0.49, h * 0.49), 0, z0, n)]


def tube_y(p, sections, color, mat=PLASTIC, caps=(True, True), n=3, sharp=None):
    """A shell along y: sections (y, half width, foot, top, radius)."""
    return loft(p, [[(x, y, z) for x, z in rr_loop(2 * w, z1 - z0, r, z0, n)] for y, w, z0, z1, r in sections], color, mat, caps=caps, sharp=sharp)


def cheek(s):
    """The side view of one shoulder of the body: (y, z). An old cash register had such cheeks."""
    o = [(-2.45, 0.40), (2.38, 0.40), (2.38, 1.55), (2.20, 2.05), (1.72, 2.30), (0.9, 2.38), (-1.30, 2.38), (-1.90, 2.34), (-2.28, 2.16), (-2.45, 1.80)]
    return [(s * y, z) for y, z in o]


def shoulder(p, s):
    """s = 1: on its left. Cream enamel with a red line, a soft edge outside."""
    o = cheek(s)
    m = p.mark()
    pillow(p, o, ENAMEL, 2.05, r=0.26, steps=3, mat=PLASTIC)
    p.band(offset(o if s > 0 else o[::-1], -0.40), 0.055, TOMATO, y=-0.014)
    p.group(m)
    p.turn(90 * s, "Z").move(s * 4.3, 0, 0)
    p.sheet([(-y, z) for y, z in o], shade(ENAMEL, 0.72), t=0, mat=PLASTIC).turn(-90 * s, "Z").move(s * 2.25, 0, 0)
    return p


def in_body():
    """Old scales that learned to stamp. Origin in the middle of its underside."""
    p = Round(541)
    # the plate everything stands on. One sees it from below most of the time
    p.sheet(rrect(2 * BX, 2 * BY, 0.45, 0, -BY, 3), DARKTIN, t=0.42, mat=TIN, bevel=0.07, back=True).hang()
    p.sheet(rrect(6.9, 3.6, 0.3, 0, -1.8, 2), shade(DARKTIN, 1.35), t=0.06, mat=TIN, bevel=0.03).hang(0, 0, -0.06)
    p.printed("in_belly", 0, 0, 1.80, -0.012).hang(0, -0.62, -0.06)
    for i in range(5):
        p.sheet(rrect(2.1, 0.11, 0.05, 0, 0, 1), "#15131c", t=0, mat=PAPER).hang(1.75, 1.45 - i * 0.22, -0.075)
    p.sheet(rrect(1.7, 0.95, 0.12, 0, -0.47, 2), shade(DARKTIN, 1.1), t=0.05, mat=TIN, bevel=0.02).hang(-1.95, 1.02, -0.06)
    m = p.mark()
    for x, z in ((-3.2, -1.55), (3.2, -1.55), (-3.2, 1.55), (3.2, 1.55), (0, 1.62), (0, -1.62)):
        screw(p, x, z, 0.11, 0, STEEL2)
    p.group(m).hang(0, 0, -0.06)
    for x in (-1, 1):
        for y in (-1, 1):
            spun(p, [(0, -0.26), (0.26, -0.25, "#2b2833", PLASTIC), (0.30, -0.16, "#35313e", PLASTIC), (0.33, 0.01, "#2b2833", PLASTIC)], 12, x * 3.72, y * 1.92, 0, sharp=50)
            small(p)
    for s in (-1, 1):
        shoulder(p, s)
    # between the shoulders: an apron with the plate, behind it the well the head sinks into
    p.sheet(rrect(4.56, 0.86, 0.10, 0, 0.36, 2), DARKTIN, t=0.22, mat=TIN, bevel=0.05, back=True).move(0, -BY + 0.02, 0)
    p.box(4.5, 0.05, 0.36, shade(DARKTIN, 0.7), mat=TIN).move(0, 1.12, 0.40)
    p.sheet(rrect(3.55, 0.60, 0.10, 0, 0.50, 2), "#d3a24a", t=0.07, mat=TIN, bevel=0.03).move(0, -BY - 0.05, 0)
    steel(p, "x", 0.05)
    p.printed("in_plate", 0, 0.80, 0.52, -BY - 0.066, w=2.75)
    for x in (-1.58, 1.58):
        screw(p, x, 0.80, 0.085, -BY - 0.05, shade(OLDBRASS, 0.8))
    spun(p, [(0.62, 0.42), (0.62, 0.50, shade(OLDBRASS, 0.7), TIN), (0.50, 0.58, OLDBRASS, TIN), (0.40, 0.60, shade(OLDBRASS, 0.8), TIN), (0.33, 0.50, "#2a1c14", TIN)], 18, NECK_AT[0], NECK_AT[1], 0, sharp=40)
    for s in (-1, 1):                                       # the fork the neck turns in
        p.sheet([(-0.34, 0.42), (0.34, 0.42), (0.24, 0.86), (0.12, 1.04), (-0.12, 1.04), (-0.24, 0.86)], OLDBRASS, t=0.12, mat=TIN, bevel=0.03, back=True).turn(90, "Z").move(s * 0.52 + 0.06, NECK_AT[1], 0)
    # right shoulder: the scales
    dx, dz = DIAL
    turned(p, [(0.90, 0.02), (0.90, -0.10, shade(OLDBRASS, 0.75), TIN), (0.84, -0.17, "#dba644", TIN), (0.76, -0.12, OLDBRASS, TIN), (0.74, -0.03, shade(OLDBRASS, 0.6), TIN), (0, -0.03, "#f4ead2", PAPER)], 28, dx, dz, -2.45, sharp=40)
    p.printed("in_dial", dx, dz, 1.48, -2.45 - 0.042)
    cut_print(p, "in_glare", dx - 0.05, dz, 1.75, 1.45, circle(0.74, 20, dx, dz), y=-2.45 - 0.15)
    # left shoulder: the hatch the gun comes out of
    gx, gz = GUN_AT[0], GUN_AT[2]
    p.sheet(rrect(1.42, 1.34, 0.24, gx, gz - 0.67, 3), shade(DARKTIN, 1.25), t=0.10, mat=TIN, bevel=0.04, holes=[rrect(1.10, 1.02, 0.16, gx, gz - 0.51, 3)]).move(0, -2.55, 0)
    p.sheet(rrect(1.12, 1.04, 0.16, gx, gz - 0.52, 3), "#0f0c14", t=0, mat=PAPER).move(0, -2.462, 0)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        screw(p, gx + a * 0.62, gz + b * 0.58, 0.06, -2.55, STEEL2)
    # on its left, outside: where the reel turns
    turned(p, [(0.52, 0.0), (0.52, -0.10, shade(DARKTIN, 1.2), TIN), (0.40, -0.16, shade(DARKTIN, 1.5), TIN), (0.24, -0.16, DARKTIN, TIN), (0.0, -0.16, DARKTIN, TIN)], 18, 0, 0, 0, sharp=40)
    p.turn(90, "Z").move(4.3, REEL_AT[1], REEL_AT[2])
    ribbon(p, [(REEL_AT[0], -0.62, 2.18), (REEL_AT[0] - 0.05, -1.10, 2.20), (REEL_AT[0] - 0.22, -1.48, 2.06), (4.22, -1.70, 1.86)], [(0.26, 0, 0), (0.26, 0, 0), (0.24, 0.04, 0.05), (0.02, 0.05, 0.25)], "#ff7a1f", PAPER, 0.03)
    # on its right, outside: a sticker nobody believes, a crank nobody turns
    p.printed("in_ok", 0.72, 1.28, 1.15, 0, 9).turn(-90, "Z").move(-4.3 - 0.018, 0, 0)
    m = p.mark()
    turned(p, [(0.36, 0.0), (0.36, -0.08, shade(OLDBRASS, 0.7), TIN), (0.22, -0.20, OLDBRASS, TIN), (0, -0.20, OLDBRASS, TIN)], 14, sharp=40)
    p.sheet(shift(rrect(0.26, 1.05, 0.12, 0, -0.12, 2), 0, 0, 1, 34), STEEL2, t=0.08, mat=TIN, bevel=0.02, back=True).move(0, -0.28, 0)
    spun(p, [(0.09, 0), (0.17, 0.06, TOMATO, PLASTIC), (0.19, 0.28, TOMATO, PLASTIC), (0.10, 0.42, TOMATO, PLASTIC), (0, 0.44, TOMATO, PLASTIC)], 10, sharp=60)
    p.turn(90, "X").move(-0.46, -0.30, 0.68)
    p.group(m).turn(-90, "Z").move(-4.3, 0.95, 1.18)
    # on top of the right shoulder: the ink pad the stamp lies on, and its bearing
    x, y, z = STAMP_AT
    p.box(1.30, 1.30, 0.10, shade(DARKTIN, 1.2), mat=TIN).move(x, -0.72, 2.36)
    p.sheet(rrect(1.10, 1.10, 0.08, 0, -0.55, 2), "#5a2a92", t=0.03, mat=KNIT, bevel=0.01, scale=2.0).lay(x, -0.72, 2.49)
    for s in (-1, 1):
        p.sheet([(-0.24, -0.34), (0.24, -0.34), (0.14, 0.12), (0, 0.18), (-0.14, 0.12)], DARKTIN, t=0.10, mat=TIN, bevel=0.02, back=True).turn(90, "Z").move(x + s * 0.30 + 0.05, y, z)
    # and on the left one, a pigeonhole for complaints. It is shut
    p.sheet(rrect(1.36, 0.92, 0.12, 0, -0.46, 2), shade(ENAMEL, 0.86), t=0.05, mat=PLASTIC, bevel=0.02).lay(3.2, 0.35, 2.43)
    p.sheet(rrect(0.96, 0.13, 0.06, 0, -0.06, 2), "#15131c", t=0, mat=PAPER).lay(3.2, 0.40, 2.437)
    # the printer in its back, with a roll of paper on it
    tube_y(p, ((1.15, 1.62, 0.42, 1.78, 0.12), (2.20, 1.62, 0.42, 1.78, 0.12), (2.44, 1.50, 0.46, 1.62, 0.10)), ENAMEL)
    p.sheet(rrect(1.34, 0.26, 0.08, 0, 1.06, 2), "#15131c", t=0.03, mat=PLASTIC, bevel=0.01).turn(180, "Z").move(0, 2.47, 0)
    p.sheet(rrect(1.44, 0.10, 0.04, 0, 0.92, 1), STEEL2, t=0.16, mat=TIN, bevel=0.03).turn(180, "Z").move(0, 2.60, 0)
    p.printed("in_keys", 0, 0, 0.62, 0).turn(180, "Z").move(1.02, 2.455, 1.26)
    # where to stand, for everybody who comes after you
    p.sheet(rrect(1.62, 1.22, 0.10, 0, 0, 2), "#20305f", t=0.05, mat=TIN, bevel=0.02).turn(180, "Z").move(3.16, 2.43, 0.62)
    p.printed("in_queue", 0, 0.61, 1.12, -0.012).turn(180, "Z").move(3.16, 2.43, 0.62)
    for i in range(6):                                      # and where the hot air comes out
        p.sheet(rrect(1.30, 0.13, 0.05, 0, 0, 1), "#15131c", t=0, mat=PAPER).turn(180, "Z").move(-3.16, 2.392, 0.62 + i * 0.19)
        p.sheet(rrect(1.34, 0.05, 0.02, 0, 0, 1), shade(ENAMEL, 0.8), t=0.05, mat=PLASTIC, bevel=0.01).turn(180, "Z").move(-3.16, 2.44, 0.755 + i * 0.19)
        small(p)
    for s in (-1, 1):
        p.sheet([(1.30, 1.70), (2.24, 1.70), (1.92, 2.50), (1.62, 2.50)], DARKTIN, t=0.10, mat=TIN, bevel=0.02, back=True).turn(90, "Z").move(s * 1.42 + 0.05, 0, 0)
    turned(p, [(0.56, 2.60), (0.56, 0.0, PAPERW, PAPER), (0.16, 0.0, "#e6dcc8", PAPER), (0.13, 0.02, "#8a5a30", CARD), (0.0, 0.03, "#3a2618", CARD)], 20, sharp=40)
    p.turn(90, "Z").move(1.30, 1.78, 2.36)
    p.sheet(circle(0.56, 20), "#e6dcc8", t=0, mat=PAPER).turn(-90, "Z").move(-1.30, 1.78, 2.36)
    # hinges for the hips at the four corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            m = p.mark()
            for z in (0.56, 1.36):
                p.box(0.52, 0.50, 0.16, shade(OLDBRASS, 0.85), mat=TIN, bottom=True).move(-0.24, 0.02, z - 0.08)
            p.group(m)
            p.move(HIPS[0], -HIPS[1] + 0.02, 0)
            if sx < 0:
                p.size(-1, 1, 1)
                bmesh.ops.reverse_faces(p.bm, faces=list(last_faces(p)))
            if sy > 0:
                p.size(1, -1, 1)
                bmesh.ops.reverse_faces(p.bm, faces=list(last_faces(p)))
    return p


def in_needle():
    """Points up. Turns about y: -120 is fine, 120 is void."""
    p = Round(542)
    p.sheet([(-0.07, -0.18), (0.07, -0.18), (0.022, 0.60), (-0.022, 0.60)], TOMATO, t=0.025, mat=PLASTIC, bevel=0)
    turned(p, [(0.10, 0.0), (0.10, -0.05, OLDBRASS, TIN), (0, -0.07, OLDBRASS, TIN)], 10)
    return small(whole(p))


def in_neck():
    """The grip of the scanner. Origin in the fork below, the head sits NECK_L further up. The trigger hangs at its throat like a tie."""
    p = Round(543)
    p.tube(0.24, 1.16, OLDBRASS, 12, mat=TIN, axis="X").move(-0.58, 0, 0)
    p.sheet(circle(0.24, 12), OLDBRASS, t=0, mat=TIN).turn(-90, "Z").move(-0.58, 0, 0)
    rows = []
    for z, w, y0, y1 in ((-0.20, 0.20, -0.16, 0.16), (-0.02, 0.36, -0.30, 0.30), (0.22, 0.42, -0.35, 0.36), (0.62, 0.42, -0.33, 0.40), (1.05, 0.41, -0.36, 0.37), (1.45, 0.43, -0.44, 0.38), (1.74, 0.50, -0.56, 0.42), (1.90, 0.52, -0.58, 0.44)):
        rows.append([(math.copysign(abs(math.cos(math.tau * i / 16)) ** 0.75, math.cos(math.tau * i / 16)) * w, (y0 + y1) / 2 + math.copysign(abs(math.sin(math.tau * i / 16)) ** 0.75, math.sin(math.tau * i / 16)) * (y1 - y0) / 2, z) for i in range(16)])
    loft(p, rows, ENAMEL, PLASTIC)
    tone(p, lambda c: 0.86 + 0.14 * min(1.0, max(0.0, c.z / 1.2)))
    for i in range(6):                                      # rubber where the thumb went
        z = 0.30 + i * 0.19
        for s in (-1, 1):
            p.sheet(rrect(0.50, 0.11, 0.05, 0, 0, 1), "#2c2836", t=0.07, mat=PLASTIC, bevel=0.025).turn(90 * s, "Z").move(s * (0.43 + 0.045), 0.03, z)
            small(p)
    o = [(-0.20, 0.0), (0.20, 0.0), (0.25, -0.30), (0.17, -0.62), (0.0, -0.76), (-0.17, -0.62), (-0.25, -0.30)]
    p.sheet(o[::-1], TOMATO, t=0.16, mat=PLASTIC, bevel=0.05, back=True).turn(9, "X").move(0, -0.60, 1.60)
    p.sheet(rrect(0.54, 0.20, 0.08, 0, -0.06, 2), shade(TOMATO, 0.8), t=0.22, mat=PLASTIC, bevel=0.05).move(0, -0.68, 1.58)
    spun(p, [(0.46, 1.84), (0.60, 1.88, shade(DARKTIN, 1.2), TIN), (0.60, 2.02, shade(DARKTIN, 1.4), TIN), (0.30, 2.08, DARKTIN, TIN), (0, 2.08, DARKTIN, TIN)], 16, 0, -0.06, 0, sharp=40)
    return p


def visor(u, v):
    """An eyeshade, the kind clerks wear against the lamp: u from ear to ear, v from the forehead to the rim. It follows the outline of the head."""
    w, top, r = 2.16, 2.40, 0.52
    flat, bend, down = w - r, r * math.pi / 2, 0.16
    s = abs(u) * (flat + bend + down)
    if s < flat:
        x, z = s, top
    elif s < flat + bend:
        a = (s - flat) / r
        x, z = flat + math.sin(a) * r, top - r + math.cos(a) * r
    else:
        x, z = w, top - r - (s - flat - bend)
    x = math.copysign(x, u)
    k = max(0.0, 1 - abs(u) ** 2.4)
    out = 1.30 * k ** 0.62
    return x * (1 - 0.07 * v), -2.02 - 0.14 * min(1.0, 3.0 * v) - out * v, z - v * (0.40 * k + 0.05) - 0.10 * v * v * k


def in_head():
    """A hand scanner, as large as a wardrobe. Origin where it sits on the neck. The eye, its lids and the beacon are pieces of their own."""
    p = Round(544)
    z0, z1 = 0.38, 2.23
    # the front: dark tin, a window cut into it
    hole = rrect(3.32, 1.29, 0.24, 0, 0.66, 3)
    p.sheet(rrect(4.0, z1 - z0, 0.42, 0, z0, 4), DARKTIN, t=0.32, mat=PLASTIC, bevel=0.08, holes=[hole]).move(0, -2.56, 0)
    # the shell behind it
    tube_y(p, ((-2.30, 2.05, z0 - 0.04, z1 + 0.04, 0.46), (-2.05, 2.09, z0 - 0.06, z1 + 0.07, 0.48), (-1.2, 2.04, z0 - 0.05, z1 + 0.06, 0.50), (-0.45, 1.86, z0, z1 + 0.0, 0.52), (0.08, 1.52, z0 + 0.10, z1 - 0.14, 0.50), (0.40, 1.08, z0 + 0.28, z1 - 0.38, 0.42), (0.52, 0.66, z0 + 0.48, z1 - 0.62, 0.30)), ENAMEL, caps=(False, True), n=4)
    tone(p, lambda c: 0.80 + 0.20 * min(1.0, max(0.0, (c.z - 0.3) / 0.9)))
    # what is behind the window: nothing one could see. The open lids lie under its floor and above its ceiling
    m = p.mark()
    a, b = [(x, -2.30, z) for x, z in hole], [(x * 0.99, -1.05, 1.305 + (z - 1.305) * 1.02) for x, z in hole]
    loft(p, [a, b], "#12070b", PAPER, caps=(False, True), smooth=False)
    bmesh.ops.reverse_faces(p.bm, faces=list(last_faces(p)))
    p.group(m)
    # a mouth: five slots it beeps through
    for i in range(7):
        k = 0.10 - 0.012 * abs(i - 3)
        p.sheet(rrect(0.13, k + 0.02, 0.04, (i - 3) * 0.21, 0.50 - k / 2, 1), "#0f0c14", t=0, mat=PAPER).move(0, -2.575, 0)
    # the button on top, for whoever dares
    turned(p, [(0.40, 0.03), (0.40, -0.06, shade(DARKTIN, 1.2), TIN), (0.32, -0.09, DARKTIN, TIN), (0.28, -0.09, shade(TOMATO, 0.7), PLASTIC), (0.26, -0.17, TOMATO, PLASTIC), (0, -0.20, TOMATO, PLASTIC)], 16, sharp=40)
    p.turn(-90, "X").move(-0.95, -0.95, z1 + 0.055)
    # socket on the neck
    spun(p, [(0.36, 0.06), (0.62, 0.12, shade(DARKTIN, 1.3), TIN), (0.66, 0.24, shade(DARKTIN, 1.3), TIN), (0.90, 0.44, DARKTIN, TIN)], 18, 0, -0.06, 0, sharp=40)
    # screws in the front, and a sticker on the side
    for x in (-1.83, 1.83):
        for z in (0.60, 2.02):
            screw(p, x, z, 0.075, -2.56, STEEL2)
    # the eyeshade: green celluloid, a band round the head
    us, vs = grid(-1, 1, 18), [0, 0.3, 0.65, 1.0]
    surf(p, visor, us, vs, GREENV, PLASTIC, mid=(0, -2.4, 0.6))
    surf(p, lambda u, v: Vector(visor(u, v)) - Vector((0, 0, 0.045)), us, vs, "#3fd792", PLASTIC, mid=(0, -2.4, 4.0))
    p.wire([Vector(visor(u, 1.0)) - Vector((0, 0, 0.02)) for u in us], 0.055, "#0f5a3a", PLASTIC, k=5)
    small(p)
    for s in (-1, 1):
        pts = [(s * 2.115, -2.08, 1.62), (s * 2.10, -1.2, 1.62), (s * 1.93, -0.45, 1.60), (s * 1.58, 0.10, 1.56), (s * 1.12, 0.44, 1.50), (0, 0.56, 1.46)]
        ribbon(p, pts, [(0, 0, 0.17), (0, 0, 0.17), (s * -0.02, 0, 0.17), (0, 0, 0.16), (0, 0, 0.15), (0, 0, 0.14)], "#0f5a3a", DENIM, 0.05)
        turned(p, [(0.17, 0.0), (0.17, -0.07, shade(OLDBRASS, 0.8), TIN), (0, -0.09, OLDBRASS, TIN)], 12, sharp=40)
        small(p)
        p.turn(90 * s, "Z").move(s * 2.12, -1.98, 1.62)
    p.printed("in_percent", 0, 0, 0.62, 0, -6).turn(-90, "Z").move(-2.075, -1.05, 0.98)
    # a pane one only sees by what it mirrors
    p.printed("in_glare", 0, 1.305, 1.25, -2.50, w=3.25)
    return p


def in_eye():
    """Only what glows, and the black ball it glows on. Who reads barcodes all day ends up with one in the eye. The game lets it flare up and go out."""
    p = Round(545)
    red, hot = "#f01208", "#ff3a20"
    R, flat = 0.61, 0.80
    p.ball(R - 0.015, "#0b0709", 18, 10, PLASTIC).size(1, flat, 1)
    small(p)
    on = lambda x, z, k=1.0: (x, -math.sqrt(max(R * R - x * x - z * z, 0.0)) * flat * k, z)
    bars = ((-0.545, 0.05), (-0.455, 0.03), (-0.37, 0.07), (-0.265, 0.035), (-0.18, 0.05), (0.0, 0.17), (0.165, 0.035), (0.245, 0.06), (0.35, 0.03), (0.43, 0.06), (0.54, 0.045))
    for x, w in bars:
        wide = w > 0.1
        h = math.sqrt(R * R - x * x) * (0.80 if wide else 0.985)
        n = 6
        for i in range(n):
            q0, q1 = -h * 0.96 + 1.92 * h * i / n, -h * 0.96 + 1.92 * h * (i + 1) / n
            for c, d, kc, kd in (((x - w / 2, x, 1.02, 1.20), (x, x + w / 2, 1.20, 1.02)) if wide else ((x - w / 2, x + w / 2, 1.02, 1.02),)):    # the pupil is a ridge, so it burns red and not white
                p._face([p.bm.verts.new(on(e, z, k)) for e, z, k in ((c, q0, kc), (d, q0, kd), (d, q1, kd), (c, q1, kc))], hot if wide else red, NEON if wide else PULSE)
    whole(p)
    for f in last_faces(p):
        f.normal_update()
        if f[p.edge] == 2 and f.normal.y > 0:
            f.normal_flip()
    live(p, 0.137)
    p.halo(0, 0, 1.15, red, -0.36, power=0.85, phase=0.137)
    p.halo(0, 0, 0.42, hot, -0.46, power=0.8, phase=0.137)
    return p


def live(p, phase):
    """A light that never stutters: this number is not among the tired tubes."""
    for f in last_faces(p):
        for l in f.loops:
            l[p.aux].uv = (phase, l[p.aux].uv.y)
    for f in {f for v in p.glast for f in v.link_faces}:
        for l in f.loops:
            l[p.gaux].uv = (phase, l[p.gaux].uv.y)
    return p


def lid(top):
    """Shut as it is built: the upper one covers from 60 degrees down to 4 below the middle. Origin in the line both turn about."""
    p = Round(546 + top)
    a0, a1 = (62, -4) if top else (-62, -4)
    n, w = 5, 1.60
    col = shade(ENAMEL, 0.94)
    for r, out in ((LID_R, 1), (LID_R - 0.055, -1)):
        for i in range(n):
            q0, q1 = math.radians(a0 + (a1 - a0) * i / n), math.radians(a0 + (a1 - a0) * (i + 1) / n)
            pts = [(-w, -math.cos(q0) * r, math.sin(q0) * r), (w, -math.cos(q0) * r, math.sin(q0) * r), (w, -math.cos(q1) * r, math.sin(q1) * r), (-w, -math.cos(q1) * r, math.sin(q1) * r)]
            f = p._face([p.bm.verts.new(v) for v in pts], (col if i % 2 else shade(col, 0.90)) if out > 0 else "#3a1a20", PLASTIC)
            p._paint((f,), (col if i % 2 else shade(col, 0.90)) if out > 0 else "#3a1a20", PLASTIC)
            if (f.normal.y < 0) != (out > 0):
                f.normal_flip()
    q = math.radians(a1)
    p.wire([(-w, -math.cos(q) * (LID_R - 0.02), math.sin(q) * (LID_R - 0.02)), (w, -math.cos(q) * (LID_R - 0.02), math.sin(q) * (LID_R - 0.02))], 0.062, "#1b1822", PLASTIC, k=6)
    return small(whole(p))


def in_lid_top():
    return lid(1)


def in_lid_low():
    return lid(0)


def in_beacon():
    """Red glass, half of it lit. Turns about z. Origin at its foot."""
    p = Round(548)
    spun(p, [(0.40, 0.0), (0.40, 0.10, shade(DARKTIN, 1.2), TIN), (0.32, 0.17, DARKTIN, TIN)], 16, sharp=40)
    n = 14
    for i in range(n):
        lit = math.cos(math.tau * (i + 0.5) / n + math.pi / 2) > 0.45
        prof = [(0.29, 0.16), (0.30, 0.42), (0.24, 0.60), (0.12, 0.68), (0.0, 0.70)]
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            vs = [(math.cos(a) * r0, math.sin(a) * r0, y0), (math.cos(b) * r0, math.sin(b) * r0, y0), (math.cos(b) * r1, math.sin(b) * r1, y1)] + ([(math.cos(a) * r1, math.sin(a) * r1, y1)] if r1 > 0.01 else [])
            f = p._face([p.bm.verts.new(v) for v in vs], "#ff2414" if lit else "#7a1016", PULSE if lit else PLASTIC)
            for l in f.loops:
                l[p.aux].uv = (0.137, 0.5) if lit else (0, 0)
    small(whole(p))
    p.halo(0, 0.44, 1.5, "#ff2a18", -0.32, power=0.9, phase=0.137)
    return p


def in_cord():
    """The scanner's old cable. It wears it as a pigtail. Origin where it leaves the head."""
    p = Round(549)
    n, per = 7, 8
    pts = [(0, -0.05, 0.02), (0, 0.10, 0.0), (0, 0.16, -0.12)]
    for i in range(n * per + 1):
        a = math.tau * i / per
        pts.append((math.cos(a) * 0.17, 0.16 + math.sin(a) * 0.17, -0.20 - 1.25 * i / (n * per)))
    pts += [(0, 0.16, -1.52), (0, 0.16, -1.66)]
    p.wire(pts, 0.052, "#2c2836", PLASTIC, k=4)
    small(p)
    p.box(0.30, 0.20, 0.36, ENAMEL, mat=PLASTIC, bottom=True).move(0, 0.16, -2.0)
    for i in range(4):
        p.panel(0.035, 0.12, TIN, OLDBRASS, -0.09 + i * 0.06, 0.045, -1.97)
    return p


def in_gun():
    """Shoots price tags. Origin in its joint, looks at -y."""
    p = Round(550)
    p.ball(0.34, STEEL2, 12, 8, TIN)
    tube_y(p, ((0.02, 0.24, -0.24, 0.24, 0.10), (-0.22, 0.42, -0.42, 0.40, 0.14), (-0.50, 0.46, -0.48, 0.46, 0.14), (-1.18, 0.46, -0.44, 0.44, 0.14), (-1.46, 0.45, -0.28, 0.28, 0.10)), TOMATO)
    tone(p, lambda c: 0.84 + 0.16 * min(1.0, max(0.0, (c.z + 0.45) / 0.5)))
    for s in (-1, 1):                                       # the lips it peels them off with
        p.sheet([(-0.44, 0), (0.44, 0), (0.36, 0.55), (-0.36, 0.55)], shade(DARKTIN, 1.3), t=0.09, mat=TIN, bevel=0.03, back=True)
        p.turn(90, "X").turn(s * 9, "X").move(0, -1.40, s * 0.17 + 0.045)
        small(p)
    m = p.mark()                                            # the next one looks out
    p.sheet([(-0.34, 0), (0.34, 0), (0.34, 0.62), (0.18, 0.80), (-0.18, 0.80), (-0.34, 0.62)], "#ff7a1f", t=0.03, mat=PAPER, bevel=0, back=True)
    small(p.group(m)).turn(90, "X").move(0, -1.42, 0.02)
    p.tube(0.20, 0.56, DARKTIN, 12, mat=TIN, axis="X").move(-0.28, -0.62, 0.52)       # a roller, the strip runs over it
    p.sheet(circle(0.20, 12), DARKTIN, t=0, mat=TIN).turn(-90, "Z").move(-0.28, -0.62, 0.52)
    ribbon(p, [(0, -1.20, 0.40), (0, -0.95, 0.56), (0, -0.70, 0.735), (0, -0.50, 0.72), (0, -0.30, 0.56), (0, 0.05, 0.42)], (0.26, 0, 0), "#ff7a1f", PAPER, 0.025)
    for s in (-1, 1):
        p.printed("in_percent", 0, 0, 0.56, 0, 4 * s).turn(90 * s, "Z").move(s * (0.46 + 0.016), -0.84, 0.0)
        screw(p, 0, 0, 0.09, 0, STEEL2).turn(90 * s, "Z").move(s * 0.44, -0.36, 0.02)
    return p


def in_reel():
    """A reel of price tags. Turns about x. Origin in its middle."""
    p = Round(551)
    R, w = 1.02, 0.34
    for s in (-1, 1):
        hs = [circle(0.19, 8, math.cos(math.tau * i / 5) * 0.62, math.sin(math.tau * i / 5) * 0.62) for i in range(5)]
        m = p.mark()
        p.sheet(circle(R, 26), shade(DARKTIN, 1.3), t=0.05, mat=PLASTIC, bevel=0.02, holes=hs)
        p.sheet(circle(R, 26), shade(DARKTIN, 0.9), t=0, mat=PLASTIC, holes=[[(-x, z) for x, z in h] for h in hs]).turn(180, "Z").move(0, 0.05, 0)
        turned(p, [(0.30, 0.0), (0.30, -0.06, OLDBRASS, TIN), (0.12, -0.10, shade(OLDBRASS, 1.1), TIN), (0, -0.10, "#3a2618", TIN)], 14, sharp=40)
        small(p)
        p.sheet(circle(0.90, 20), "#c9601a", t=0, mat=PAPER).move(0, 0.055, 0)              # the edge of all the tags, seen through the holes
        p.group(m).turn(90 * s, "Z").move(s * w, 0, 0)
    n = 26
    for i in range(n):                                      # tag beside tag beside tag
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        r = 0.90 + 0.012 * (i % 3)
        c = PAPERW if i % 13 == 0 else ("#ff7a1f" if i % 2 else "#f06a12")
        vs = [(-w, math.cos(a) * r, math.sin(a) * r), (w, math.cos(a) * r, math.sin(a) * r), (w, math.cos(b) * r, math.sin(b) * r), (-w, math.cos(b) * r, math.sin(b) * r)]
        f = p._face([p.bm.verts.new(v) for v in vs], c, PAPER)
        p._paint((f,), c, PAPER)
        if f.normal.dot(f.calc_center_median()) < 0:
            f.normal_flip()
        f[p.edge] = 1
    return p


def in_stamp():
    """Today's date, more or less. Origin in its hinge; it lies on its pad towards -y and is lifted about x."""
    p = Round(552)
    p.tube(0.15, 0.62, STEEL2, 10, mat=TIN, axis="X").move(-0.31, 0, 0)
    p.sheet(circle(0.15, 10), STEEL2, t=0, mat=TIN).turn(-90, "Z").move(-0.31, 0, 0)
    o = [(-0.20, 0.10), (0.20, 0.10), (0.15, -1.60), (0.30, -2.62), (-0.30, -2.62), (-0.15, -1.60)]
    p.sheet([(x, -z) for x, z in o], OLDBRASS, t=0.14, mat=TIN, bevel=0.04, back=True).turn(90, "X").move(0, 0, 0.10)
    p.box(1.02, 1.02, 0.15, "#8a5a30", mat=WOOD, bottom=True).move(0, -2.17, -0.20)
    p.box(0.92, 0.92, 0.07, "#a8262c", mat=PLASTIC, bottom=True).move(0, -2.17, -0.265)
    m = p.mark()
    p.printed("in_date", 0, 0, 0.40, 0, w=-0.86)
    p.group(m).hang(0, -2.17, -0.28)
    for f in last_faces(p):
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
    spun(p, [(0.16, 0.08), (0.14, 0.34, "#7a4a26", WOOD), (0.26, 0.50, "#a56a34", WOOD), (0.28, 0.68, "#a56a34", WOOD), (0.16, 0.82, "#b87a3e", WOOD), (0, 0.84, "#b87a3e", WOOD)], 14, 0, -2.17, 0, sharp=70)
    return p


def paper(seed, void=False):
    """One length of paper. Origin at its upper edge, its lower edge RECEIPT below. The printed side looks at -y, the copy for the files at +y."""
    p = Round(seed)
    w, L, n = 0.92, RECEIPT, 4
    y = lambda t: 0.05 * math.sin(math.pi * t)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        for s in (1, -1):
            vs = [(-w / 2, y(t0) - 0.006 * s, -L * t0), (w / 2, y(t0) - 0.006 * s, -L * t0), (w / 2, y(t1) - 0.006 * s, -L * t1), (-w / 2, y(t1) - 0.006 * s, -L * t1)]
            f = p._face([p.bm.verts.new(v) for v in vs], "#fbf7ee", PAPER)
            p._paint((f,), "#fbf7ee" if s > 0 else "#e4ddcd", PAPER)
            if (f.normal.y < 0) != (s > 0):
                f.normal_flip()
    for s in (1, -1):
        sheet_ = lambda u, t: (u, y(t) - 0.010 * s, -L * t)
        lay_on(p, "in_receipt", sheet_, -s * w / 2, s * w / 2, 1, 0, 1, n, 0.012, (0, 5 * s, -L / 2))
        if void:                                            # stamped across, for good
            k, c, q = 0.60, math.cos(math.radians(62)), math.sin(math.radians(62))
            at = lambda a, b: sheet_(s * (a * c - b * q) * k, 0.46 - (a * q + b * c) * k / L)
            lay_on(p, "void", at, -1.0, 1.0, -0.45, 0.45, 5, 2, 0.022, (0, 5 * s, -L / 2))
    return p


def in_receipt():
    return paper(553)


def in_void():
    """The last thing it prints."""
    return paper(563, True)


def in_hip():
    """Brass, between body and leg. Turns about z in the hinge at the corner; the leg turns on the pin that sticks out towards -y."""
    p = Round(554)
    spun(p, [(0.0, -0.36), (0.30, -0.36, shade(OLDBRASS, 0.7), TIN), (0.34, -0.31, OLDBRASS, TIN), (0.34, 0.31, OLDBRASS, TIN), (0.30, 0.36, shade(OLDBRASS, 1.1), TIN), (0, 0.36, OLDBRASS, TIN)], 14, sharp=40)
    for z in (-0.62, 0.62):
        spun(p, [(0.0, -0.09), (0.20, -0.09, STEEL2, TIN), (0.22, 0.0, STEEL2, TIN), (0.20, 0.09, STEEL2, TIN), (0, 0.09, STEEL2, TIN)], 10, 0, 0, z, sharp=40)
        small(p)
    p.box(0.52, 0.34, 0.52, shade(OLDBRASS, 0.92), mat=TIN, bottom=True).move(0, -0.13, -0.26)
    turned(p, [(0.36, 0.05), (0.36, -0.02, shade(OLDBRASS, 0.75), TIN), (0.0, -0.02, shade(OLDBRASS, 0.75), TIN)], 14, 0, 0, -0.31, sharp=40)
    p.tube(0.12, 0.24, STEEL2, 8, mat=TIN, axis="Y").move(0, -0.28, 0)
    return p


def rule(name, seed):
    """One limb of a carpenter's rule: from its pivot down to the next one. Numbers on both sides."""
    p = Round(seed)
    y = RULE_T / 2
    o = rrect(RULE_W, LIMB + RULE_W, RULE_W * 0.49, 0, -LIMB - RULE_W / 2, 4)
    p.sheet(o, YELLOW, t=RULE_T, mat=WOOD, bevel=0.022, back=True, edge_col="#c9923e", turned=True).move(0, -y, 0)
    for f in last_faces(p):                                 # the paint on its back is as good as in front
        if f.normal.y > 0.9:
            for l in f.loops:
                l[p.col] = (*lin(YELLOW), l[p.col][3])
    tone(p, lambda c: 1.0 - 0.16 * math.exp(-((abs(c.z + LIMB / 2) - LIMB / 2) / 0.35) ** 2))
    for side in (0, 1):
        m = p.mark()
        p.printed(name, 0, -LIMB / 2, RULE_W - 0.02, -y - 0.010, 90 - 180 * side, w=LIMB + RULE_W - 0.02)
        for z in (0, -LIMB):
            p.sheet(circle(0.235, 9, 0, z), OLDBRASS, t=0.018, mat=TIN, bevel=0.0).move(0, -y - 0.018, 0)
            lathe_marks(p, 0, z)
            p.sheet(circle(0.09, 6, 0, z), "#8a6224", t=0, mat=TIN).move(0, -y - 0.022, 0)
        p.group(m)
        if side:
            p.turn(180, "Z")
    for f in p.bm.faces:                                    # brass this small takes the light of what it lies on
        if f[p.edge] == 0 and len(f.verts) in (6, 9):
            f[p.edge] = 1
    return p


def in_rule_a():
    return rule("in_rule_a", 555)


def in_rule_b():
    return rule("in_rule_b", 556)


def in_foot():
    """A rubber ferrule in a brass fork. Origin in the pivot, the ground is FOOT below."""
    p = Round(557)
    for s in (-1, 1):
        o = [(-0.30, -0.42), (0.30, -0.42), (0.30, -0.05), (0.21, 0.21), (0.0, 0.30), (-0.21, 0.21), (-0.30, -0.05)]
        p.sheet(o, OLDBRASS, t=0.045, mat=TIN, bevel=0.012, back=True).move(0, -0.125 if s < 0 else 0.08, 0)
        small(p)
        turned(p, [(0.13, 0.0), (0.13, -0.04, STEEL2, TIN), (0, -0.05, STEEL2, TIN)], 8, 0, 0, -0.125, sharp=40)
        small(p)
        if s > 0:
            p.turn(180, "Z")
    spun(p, [(0, -FOOT), (0.44, -FOOT, "#2b2833", PLASTIC), (0.42, -0.70, "#4a4456", PLASTIC), (0.34, -0.62, "#35313e", PLASTIC), (0.37, -0.56, "#4a4456", PLASTIC), (0.30, -0.50, "#35313e", PLASTIC), (0.30, -0.44, shade(OLDBRASS, 0.7), TIN),
             (0.32, -0.36, OLDBRASS, TIN), (0.18, -0.33, OLDBRASS, TIN), (0, -0.32, OLDBRASS, TIN)], 14, sharp=30)
    return p


def in_tag():
    """What it shoots: 0.7 m of price tag, flying towards -y, its string behind it."""
    p = Round(558)
    L, w, n, d = 1.75, 0.98, 7, 0.022
    cuts = [0, 0.10, 0.20, 0.36, 0.52, 0.68, 0.84, 1.0]
    half = lambda t: w / 2 if t >= 0.2 else 0.17 + (w / 2 - 0.17) * t / 0.2
    up = lambda t: 0.13 * math.sin(math.pi * t)
    at = lambda k, t, z=0.0: Vector((k * half(t), -L / 2 + L * t, up(t) + z))
    for s in (1, -1):
        for t0, t1 in zip(cuts, cuts[1:]):
            f = p._face([p.bm.verts.new(q) for q in (at(-1, t0, d * s), at(1, t0, d * s), at(1, t1, d * s), at(-1, t1, d * s))], "#ff7a1f", PAPER)
            p._paint((f,), "#ff7a1f", PAPER)
            if (f.normal.z > 0) != (s > 0):
                f.normal_flip()
        a0, b0, a1, b1, _ = kit.DECALS["in_tag_a" if s > 0 else "in_tag_b"]
        for t0, t1 in zip(cuts, cuts[1:]):                  # the words begin at the point and run to the tail
            q = [(k, t) for k, t in ((-1, t0), (1, t0), (1, t1), (-1, t1))]
            f = p._face([p.bm.verts.new(at(k, t, (d + 0.012) * s)) for k, t in q], "#ff7a1f", PRINT, [(a0 + (a1 - a0) * t, b0 + (b1 - b0) * (0.5 - s * k * half(t) / w)) for k, t in q])
            f.normal_update()
            if (f.normal.z > 0) != (s > 0):
                f.normal_flip()
    rim = [at(-1, t) for t in cuts] + [at(1, t) for t in cuts[::-1]]
    z = Vector((0, 0, d))
    for a, b in zip(rim, rim[1:] + rim[:1]):
        f = p._face([p.bm.verts.new(q) for q in (a - z, b - z, b + z, a + z)], PAPERW, PAPER, edge=True)
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - Vector((0, 0, 0.06))) < 0:
            f.normal_flip()
    hole = at(0, 0.085)
    for s in (1, -1):
        p.sheet(circle(0.10, 10), "#c4381f", t=0.02, mat=PLASTIC, bevel=0, holes=[circle(0.045, 6)]).turn(-90 * s, "X").move(hole.x, hole.y, hole.z + (d + 0.02) * s)
        small(p)
    for s in (1, -1):
        small(p.wire(smooth_line([hole + Vector((0, 0, 0.05 * s)), hole + Vector((s * 0.20, -0.16, 0.10 * s)), hole + Vector((s * 0.50, 0.30, 0.16)), hole + Vector((s * 0.34, 1.10, 0.30)), hole + Vector((s * 0.10, 1.85, 0.22)), hole + Vector((0, 2.05, 0.18))], 1), 0.026, PAPERW, KNIT, k=4))
    p.ball(0.06, PAPERW, 6, 4, KNIT).move(0, hole.y + 2.05, hole.z + 0.18)
    return small(p)


def wax(seed, side=0):
    """Wax, as large as a wheel, with a sign everybody respects and nobody can read out. side: -1 or 1 is one half of it, broken."""
    p = Round(seed)
    edge = lambda a: 1.10 * (1 + 0.045 * math.sin(3 * a + 1.0) + 0.030 * math.sin(7 * a + 2.0) + 0.05 * max(0.0, math.sin(2 * a + 4.2)) ** 3)
    if not side:                                            # the ends of the red tape it holds together
        for s, l in ((-1, 1.55), (1, 1.30)):
            ribbon(p, [(s * 0.20, 0.03, -0.55), (s * 0.34, -0.02, -1.0), (s * 0.46, -0.06, -1.0 - l * 0.45), (s * 0.50, 0.0, -1.0 - l * 0.72)], [(0.17, 0.0, 0.03 * s)] * 4, "#d2282e", DENIM, 0.03)
    m = p.mark()
    prof = [(1.0, 0.0), (1.02, -0.08), (0.99, -0.19), (0.90, -0.255), (0.80, -0.25), (0.745, -0.19), (0.72, -0.12), (0.0, -0.115)]
    n = 26
    rows = []
    for k, y in prof:
        rows.append([p.bm.verts.new((math.cos(math.tau * i / n) * (edge(math.tau * i / n) if k > 0.85 else 1.10) * k, y, math.sin(math.tau * i / n) * (edge(math.tau * i / n) if k > 0.85 else 1.10) * k)) for i in range(n)] if k else [p.bm.verts.new((0, y, 0))])
    fs = [p.bm.faces.new(rows[0])]
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            fs.append(p.bm.faces.new((a[i], a[j], b[j], b[i]) if len(b) > 1 else (a[i], a[j], b[0])))
    p._paint(fs, WAX, PLASTIC, 1.0, "xz")
    for f in fs[1:]:
        f.smooth = True
    bmesh.ops.recalc_face_normals(p.bm, faces=fs)
    p.group(m)
    tone(p, lambda c: 1.0 + 0.10 * noise.noise(c * 2.2))
    p.text("\u00a7", 1.55, shade(WAX, 1.10), t=0.14, font="Shrikhand-Regular", res=2, mat=PLASTIC, edge_col=shade(WAX, 0.75))
    xs, zs = [v.co.x for v in p.last], [v.co.z for v in p.last]
    p.move(-(min(xs) + max(xs)) / 2, -0.15, -(min(zs) + max(zs)) / 2)
    for i in range(12):                                     # a ring of dots round it
        a = math.tau * i / 12
        p.sheet(circle(0.045, 6, math.cos(a) * 0.68, math.sin(a) * 0.68), shade(WAX, 1.15), t=0.04, mat=PLASTIC, bevel=0).move(0, -0.155, 0)
        small(p)
    if side:
        crack = lambda z: 0.10 * math.sin(z * 5.1) + 0.07 * math.sin(z * 11.0 + 1.0)
        bm = p.bm
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-5, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(abs(v.co.x) < 1e-4 for v in e.verts)]
        new = bmesh.ops.holes_fill(bm, edges=rim, sides=0)["faces"]
        p._paint(new, shade(WAX, 1.35), PLASTIC)
        for v in {v for e in rim for v in e.verts}:
            v.co.x += crack(v.co.z)
    return p


def in_tape():
    """Red tape round the folded parcel, once over its head and under its belly. It goes when the seal goes. Origin in the middle of its underside."""
    p = Round(562)
    pts = [(-3.90, 0.02), (-3.93, 1.05), (-3.86, 1.45), (-3.62, 2.52), (-3.30, 2.86), (-2.10, 3.22), (-0.20, 3.24), (0.90, 3.02), (1.80, 3.02), (2.60, 2.72), (3.84, 1.46), (3.90, 1.05), (3.88, 0.02), (3.50, -0.32), (-3.50, -0.32), (-3.90, 0.02)]
    ribbon(p, [(0, y, z) for y, z in pts], (0.42, 0, 0), "#d2282e", DENIM, 0.05)
    for s in (-1, 1):
        ribbon(p, [(s * 0.31, y * 1.004, z + (0.034 if z > 1.2 else 0.0) - (0.034 if z < 0 else 0)) for y, z in pts], (0.035, 0, 0), "#f3c9b8", DENIM, 0.05)
    return p


def in_seal():
    return wax(559)


def in_seal_a():
    return wax(560, 1)


def in_seal_b():
    return wax(561, -1)


# === bits: what flies about when something breaks =========================================================================================
def gib_card(seed, n, w, h, inner):
    """A torn corner of a box: kraft outside, something else inside, flutes where it was cut, paper where it was torn."""
    p = Round(seed)
    r = p.rng
    o = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2 - 0.03, -h / 2 + 0.16)]
    for i in range(1, n):                                   # the torn side
        t = i / n
        k = (0.10 if i % 2 else -0.06) + r.uniform(-0.04, 0.04)
        o.append((w / 2 - w * 0.92 * t + k, -h / 2 + 0.16 + (h - 0.16) * t + k))
    o.append((-w / 2, h / 2))
    p.sheet(o, K1, t=JT, bevel=0.03).move(0, -JT / 2, 0)
    p.sheet([(-x, z) for x, z in o], inner, t=0, mat=PAPER if inner != K1 else CARD).turn(180, "Z").move(0, JT / 2, 0)
    if inner != K1:                                         # a bit of tape still holds on to it
        p.sheet([(-w / 2 + 0.02, -h / 2 + 0.24), (w / 2 - 0.45, -h / 2 + 0.24), (w / 2 - 0.62, -h / 2 + 0.60), (-w / 2 + 0.02, -h / 2 + 0.60)], "#dcb786", t=0, mat=TAPE).move(0, -JT / 2 - 0.016, 0)
    return whole(p).warp(lambda x, y, z: (x, y + 0.22 * x * x, z))


def gib_card_a():
    return gib_card(571, 6, 1.35, 1.05, MUSTARD)


def gib_card_b():
    return gib_card(572, 5, 0.95, 1.25, K1)


def gib_spring():
    """Everything has one of these inside."""
    p = Round(573)
    n, turns = 20, 2.6
    pts = [(math.cos(math.tau * turns * i / n) * (0.26 + 0.05 * i / n), math.sin(math.tau * turns * i / n) * (0.26 + 0.05 * i / n), -0.42 + 0.84 * i / n) for i in range(n + 1)]
    return small(p.wire(pts, 0.052, STEEL2, TIN, k=3))


def gib_screw():
    """Too short, too thick, and the slot is worn."""
    p = Round(574)
    spun(p, [(0.0, -0.46), (0.05, -0.40, shade(OLDBRASS, 0.6), TIN), (0.12, -0.18, shade(OLDBRASS, 0.75), TIN), (0.13, 0.24, shade(OLDBRASS, 0.9), TIN), (0.27, 0.30, OLDBRASS, TIN), (0.24, 0.42, "#dba644", TIN), (0.0, 0.45, "#dba644", TIN)], 8, sharp=30)
    p._quad((-0.22, -0.045, 0.452), (0.44, 0, 0), (0, 0.09, 0), "#2a1c14", PAPER)
    return small(whole(p))


def gib_scrap():
    """A crumpled bit of a letter. One can still read that somebody was sorry."""
    p = Round(575)
    n = 4
    h = lambda x, z: 0.17 * noise.noise(Vector((x * 2.3 + 3, z * 2.3, 1.7))) + 0.13 * x * x - 0.09 * z
    r = [[(-0.5 + i / n + p.rng.uniform(-0.03, 0.03), -0.5 + j / n + p.rng.uniform(-0.03, 0.03)) for i in range(n + 1)] for j in range(n + 1)]
    a0, b0, a1, b1, _ = kit.DECALS["gib_letter"]
    for s in (1, -1):
        for j in range(n):
            for i in range(n):
                q = [r[j][i], r[j][i + 1], r[j + 1][i + 1], r[j + 1][i]]
                f = p._face([p.bm.verts.new((x, h(x, z) * 1.6 - 0.006 * s, z)) for x, z in q], "#f3e8cf", PAPER)
                p._paint((f,), "#f3e8cf" if s > 0 else "#d8c9a8", PAPER, edge=True)
                if (f.normal.y < 0) != (s > 0):
                    f.normal_flip()
                if s > 0:
                    f = p._face([p.bm.verts.new((x, h(x, z) * 1.6 - 0.018, z)) for x, z in q], "#f3e8cf", PRINT, [(a0 + (a1 - a0) * (x + 0.5) * 0.98, b0 + (b1 - b0) * (z + 0.5) * 0.98) for x, z in q])
                    f.normal_update()
                    if f.normal.y > 0:
                        f.normal_flip()
    return p


PROPS = [
    ("jk_floor", jk_floor, 0.7), ("jk_front", jk_front, 1.0), ("jk_side_l", jk_side_l, 0.8), ("jk_side_r", jk_side_r, 0.8), ("jk_back", jk_back, 0.8), ("jk_flap_long", jk_flap_long, 0.7),
    ("jk_flap_short", jk_flap_short, 0.6), ("jk_peep", jk_peep, 0.5), ("jk_ring", jk_ring, 0.7), ("jk_body", jk_body, 1.3), ("jk_head", jk_head, 1.8), ("jk_jaw", jk_jaw, 1.5), ("jk_hat", jk_hat, 1.1),
    ("jk_arm", jk_arm, 0.8), ("jk_fore", jk_fore, 0.8), ("jk_hand_l", jk_hand_l, 1.0), ("jk_hand_r", jk_hand_r, 1.0), ("jk_ball", jk_ball, 0.7),
    ("in_body", in_body, 1.0), ("in_needle", in_needle, 0.5), ("in_neck", in_neck, 0.9), ("in_head", in_head, 1.5), ("in_eye", in_eye, 0.3), ("in_lid_top", in_lid_top, 0.6), ("in_lid_low", in_lid_low, 0.6),
    ("in_beacon", in_beacon, 0.6), ("in_cord", in_cord, 0.5), ("in_gun", in_gun, 1.1), ("in_reel", in_reel, 0.8), ("in_stamp", in_stamp, 0.8), ("in_receipt", in_receipt, 0.6), ("in_void", in_void, 0.6), ("in_hip", in_hip, 0.9),
    ("in_rule_a", in_rule_a, 1.0), ("in_rule_b", in_rule_b, 1.0), ("in_foot", in_foot, 0.9), ("in_tag", in_tag, 0.8), ("in_seal", in_seal, 0.9), ("in_seal_a", in_seal_a, 0.6), ("in_seal_b", in_seal_b, 0.6),
    ("in_tape", in_tape, 0.4),
    ("sn_left", sn_left, 1.6), ("sn_right", sn_right, 1.6), ("sn_rivet", sn_rivet, 1.2), ("sn_eye", sn_eye, 0.8), ("sn_tag", sn_tag, 0.8),
    ("gib_card_a", gib_card_a, 0.4), ("gib_card_b", gib_card_b, 0.4), ("gib_spring", gib_spring, 0.4), ("gib_screw", gib_screw, 0.4), ("gib_scrap", gib_scrap, 0.4),
]

# Joints, lengths and places. "at" is where the origin of a piece sits in the space of the one it hangs on, "turn" how it is turned there: about z
# if it is one number, about x, y and z in that order if it is three. Children follow their parents. All of it is in the units of this file.
RIG = {
    "scale": SCALE,
    # floor > walls (they fall outwards about x, 90 is flat) > flaps (0 is shut, 90 goes on where the wall ends, 180 lies on its edge).
    # The spring is an arc from foot to body: count windings, each turned with the arc and made taller or flatter to way / pitch.
    # body > head > jaw and hat; body > arm > fore > hand > ball, everything straight down when its turn is 0. Elbows bend with a negative x.
    "jack": {
        "box": [JW, JW, JH + JT],
        "floor": {"piece": "jk_floor", "at": [0, 0, 0]},
        "walls": [
            {"piece": "jk_front", "at": [0, -JW / 2, 0], "turn": 0}, {"piece": "jk_side_l", "at": [JW / 2, 0, 0], "turn": 90},
            {"piece": "jk_back", "at": [0, JW / 2, 0], "turn": 180}, {"piece": "jk_side_r", "at": [-JW / 2, 0, 0], "turn": -90}],
        "flaps": [                                          # in the space of the wall they hang on
            {"piece": "jk_flap_long", "on": "jk_front", "at": [0, JT / 2, JH + JT / 2]}, {"piece": "jk_flap_long", "on": "jk_back", "at": [0, JT / 2, JH + JT / 2]},
            {"piece": "jk_flap_short", "on": "jk_side_l", "at": [0, JT / 2, JH - JT / 2 - 0.015]}, {"piece": "jk_flap_short", "on": "jk_side_r", "at": [0, JT / 2, JH - JT / 2 - 0.015]}],
        "peep": {"piece": "jk_peep", "on": "jk_front", "at": [PEEP[0], 0.42, PEEP[1]]},
        "spring": {"piece": "jk_ring", "foot": [0, 0, JT + 0.10], "count": 11, "pitch": RP, "radius": RR, "out": 6.2, "shut": 0.5},
        "body": {"piece": "jk_body", "neck": [0, -0.02, BODY_H], "shoulder_l": list(SHOULDER), "shoulder_r": [-SHOULDER[0], SHOULDER[1], SHOULDER[2]]},
        "head": {"piece": "jk_head", "jaw": [0, JAW[0], JAW[1]], "hat": [-0.12, 0.06, HZ + HH - 0.17], "hat_turn": [6, -13, 8]},
        "jaw": {"piece": "jk_jaw", "open": 30}, "hat": {"piece": "jk_hat"},
        "arm": {"piece": "jk_arm", "length": ARM}, "fore": {"piece": "jk_fore", "length": FORE},
        "hand": {"left": "jk_hand_l", "right": "jk_hand_r", "length": 0.98, "ball": [0, 1.02, -0.62]},
        "ball": {"piece": "jk_ball", "radius": BALL},
        # tried and looked at: flaps front back left right, how long the spring is, how far it leans to the front and to his left, then the turns
        "poses": {
            "out": {"flaps": [158, 128, 146, 152], "len": 6.4, "lean": 7, "side": 5, "head": [2, -5, -8], "jaw": 3, "arm_r": [[-16, 44, 0], [-98, 0, -26], [-12, 0, 0]], "arm_l": [[-8, -40, 0], [-104, 0, 30], [-12, 0, 0]]},
            "throw": {"flaps": [163, 126, 150, 141], "len": 6.6, "lean": -30, "side": 0, "head": [16, 0, 14], "jaw": 24, "arm_r": [[-172, 26, 0], [-74, 0, 0], [-16, 0, 0]], "arm_l": [[-84, -22, 0], [-14, 0, 0], [0, 0, 0]]},
            "lurch": {"flaps": [170, 124, 150, 140], "len": 7.6, "lean": 58, "side": -8, "head": [-34, 0, 0], "jaw": 31, "arm_r": [[-62, 20, 0], [-10, 0, 0], [10, 0, 0]], "arm_l": [[44, -34, 0], [-24, 0, 0], [0, 0, 0]]}},
    },
    # Everything turns about y in the rivet: the left half by +a, the right one by -b, a + b is how far they are open. The tips are (0, 0, -tip) in each half.
    # An eye turned back by the same angle stays level. Rolled inwards (left +14, right -14) it is cross, outwards it is sorry.
    "snips": {
        "tip": TIP, "max": 75, "cross": 14,
        "rivet": {"piece": "sn_rivet", "radius": RIVET}, "eye": {"piece": "sn_eye"}, "tag": {"piece": "sn_tag"},
        "halves": [
            {"name": "left", "piece": "sn_left", "plane": (Y0 + Y1) / 2, "eye": [RING[0], 0, RING[1]], "eye_scale": 1.0, "top": RING[1] + HOLE + 0.5, "tag": [round(v, 3) for v in bow(1, RING, -0.62, 0.0, 0.16)]},
            {"name": "right", "piece": "sn_right", "plane": -(Y0 + Y1) / 2, "eye": [-RING2[0], 0, RING2[1]], "eye_scale": SMALLER, "top": RING2[1] + HOLE * SMALLER + 0.45}],
    },
    # body > neck > head > eye, lids, beacon, cord. Lids: 0 is shut, the upper one opens with a negative x, the lower one with a positive one.
    # Forward and down is a positive x for neck, head and gun. The arm of the stamp lies on its pad at 0 and is lifted with a negative x, by "open" degrees.
    # A leg: hip (turns about z) > five limbs in one upright plane, each STEP further towards the leg's -y than the one before > foot. With d from the first
    # pivot to the last and q = d / length: cos(b) = sqrt((q * q - 1) / 24), the limbs stand at +b, -b, +b, -b, +b to a line that lies atan(tan(b) / 5) off the way to the foot.
    "inspector": {
        "stand": 13.6, "feet": [[8.4, -6.6], [-8.8, -5.6], [-8.0, 7.6], [8.8, 6.2]],
        "body": {"piece": "in_body"}, "neck": {"piece": "in_neck", "at": list(NECK_AT), "length": NECK_L}, "head": {"piece": "in_head"},
        "eye": {"piece": "in_eye", "at": list(LENS), "radius": 0.61},
        "lids": {"top": {"piece": "in_lid_top", "at": list(LENS)}, "low": {"piece": "in_lid_low", "at": list(LENS)}, "open": 58},
        "beacon": {"piece": "in_beacon", "at": [1.12, -0.55, 2.24]}, "cord": {"piece": "in_cord", "at": [0, 0.50, 1.30]},
        "gun": {"piece": "in_gun", "at": list(GUN_AT), "muzzle": [0, -1.95, 0.02]}, "tag": {"piece": "in_tag", "length": 1.75},
        "reel": {"piece": "in_reel", "at": list(REEL_AT)}, "stamp": {"piece": "in_stamp", "at": list(STAMP_AT), "open": 75}, "needle": {"piece": "in_needle", "at": [DIAL[0], -2.52, DIAL[1]], "from": -120, "to": 120},
        "receipt": {"piece": "in_receipt", "last": "in_void", "at": [0, 2.72, 1.04], "turn": [0, 0, 180], "length": RECEIPT},
        "hips": [                                           # turn: the leg's own frame; its neighbours lie beside each other towards its -y. fold: which way limb 1 points along its x when folded
            {"at": [HIPS[0], -HIPS[1], HIPS[2]], "turn": 0, "fold": -1}, {"at": [-HIPS[0], -HIPS[1], HIPS[2]], "turn": 0, "fold": 1},
            {"at": [-HIPS[0], HIPS[1], HIPS[2]], "turn": 180, "fold": -1}, {"at": [HIPS[0], HIPS[1], HIPS[2]], "turn": 180, "fold": 1}],
        "hip": {"piece": "in_hip", "pivot": [0, -0.43, 0]},
        "rule": {"a": "in_rule_a", "b": "in_rule_b", "length": LIMB, "step": STEP, "count": 5},
        "foot": {"piece": "in_foot", "length": FOOT},
        "seal": {"piece": "in_seal", "halves": ["in_seal_a", "in_seal_b"]}, "tape": {"piece": "in_tape"},
        "fold": {"neck_turn": [-90, 0, 0], "head_turn": [90, 0, 0], "lids": [0, 0], "beacon": [1.12, -0.55, 1.45], "gun": [GUN_AT[0], -0.40, GUN_AT[2]], "gun_turn": [0, 0, 0], "cord_turn": [0, 82, 0],
                 "seal": [0, -3.92, 1.0], "size": [10.4, 7.8, 3.1]},
    },
}
