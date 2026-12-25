"""World 3, vehicles: who is still on the road in the Night Market after midnight. Supper, mostly.

Everything runs on something eaten: maki, fish cake, lemon and lotus root for wheels, a peeled lid for a roof, a spoon for a frame.
The street behind them is red and orange, so they are cream, jade, turquoise, tin and deep blue."""
from wheels import *
import market as M
from kit import _within

LACQ, OX, RICE, SOY, TEA, JADE, PINE, BAMB, HONEY, TINC, TIND = M.LACQ, M.OX, M.RICE, M.SOY, M.TEA, M.JADE, M.PINE, M.BAMB, M.HONEY, M.TINC, M.TIND
HOT, AMB, MINT, EMBER = M.HOT, M.AMB, M.MINT, M.EMBER
MILK = "#f6ecd9"                        # paper cups, enamel, porcelain
AQUA, DEEP = "#23b5a6", "#12766f"       # turquoise enamel and its shadow
COBALT, NAVY = "#1f5fc0", "#1d3272"     # the blue of the sardine label
CELA, CELA2 = "#8edccb", "#58b7a6"      # celadon glaze
PETROL = "#166071"
NORI = "#2f3f3a"
CHILI, LEAF = "#dd2f22", "#4f9f3a"


# --- shapes --------------------------------------------------------------------------------------------------------------------
def curve(pts, per=4):
    """A smooth line through a few points of any kind: places, thicknesses, both."""
    out, n = [], len(pts)
    for i in range(n - 1):
        q = (pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)])
        for j in range(per):
            t = j / per
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*q)))
    return out + [tuple(pts[-1])]


def snake(p, rows, color, mat=PLASTIC, k=10, per=3, **kw):
    """A soft tube: rows of (x, y, z, thickness)."""
    q = curve(rows, per)
    return M.worm(p, [a[:3] for a in q], [max(a[3], 0.004) for a in q], color, mat, k, **kw)


def limb(p, rows, paint, k=12, per=3, caps=True):
    """A tube through (x, y, z, thickness) that knows its back from its belly: paint(t, b) gives colour and material,
    t from 0 to 1 along it, b from -1 (belly: right of where it is going) to 1 (back: left of it)."""
    q = curve(rows, per)
    before = p._begin()
    P = [Vector(a[:3]) for a in q]
    n = len(P)
    ref = Vector((0, 1, 0))
    V = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        s = d.cross(ref).normalized()
        u = s.cross(d).normalized()
        V.append([p.bm.verts.new(P[i] + (u * math.cos(math.tau * (j + 0.5) / k) + s * math.sin(math.tau * (j + 0.5) / k)) * max(q[i][3], 0.004)) for j in range(k)])
    run = [0.0]
    for a, b in zip(P, P[1:]):
        run.append(run[-1] + (b - a).length)
    big = max(a[3] for a in q)
    for i in range(n - 1):
        for j in range(k):
            m = (j + 1) % k
            f = p.bm.faces.new((V[i][j], V[i][m], V[i + 1][m], V[i + 1][j]))
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - (P[i] + P[i + 1]) / 2) < 0:
                f.normal_flip()
            f.smooth = True
            c, mt = paint((i + 0.5) / (n - 1), math.sin(math.tau * (j + 1.0) / k))
            c, s_ = lin(c), 1.0 / METRES.get(mt, 1.0)
            f[p.edge] = 0
            for l in f.loops:
                hi, sd = l.vert in V[i + 1], (j + 1 if l.vert in (V[i][m], V[i + 1][m]) else j)
                l[p.col] = (c[0], c[1], c[2], mt / 32.0)
                l[p.uv].uv = (sd * math.tau * big / k * s_, run[i + 1 if hi else i] * s_)
    if caps:
        for ring, d, t in ((V[0], P[0] - P[1], 0.0), (V[-1], P[-1] - P[-2], 1.0)):
            f = p.bm.faces.new(ring)
            f.normal_update()
            if f.normal.dot(d) < 0:
                f.normal_flip()
            c, mt = paint(t, 0.0)
            p._paint((f,), c, mt)
    return p._end(before)


def soften(pts, d=0.2, n=3):
    """Round the corners of a closed outline."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % m])
        u, v = a - b, c - b
        k = min(d, u.length * 0.46, v.length * 0.46)
        s, e = b + u.normalized() * k, b + v.normalized() * k
        for j in range(n + 1):
            t = j / n
            q = s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t
            out.append((q.x, q.y))
    return out


def arch(cx, cz, r, zb, n=12):
    """The cut-out for a wheel, from its left foot over the top to its right one."""
    a = math.degrees(math.asin(max(-1.0, min(1.0, (zb - cz) / r))))
    return arc(r, 180 - a, a, n, cx, cz)


def well(p, xs, r, z, y=0.70, zb=0.84, color="#17131f"):
    """The dark a wheel turns in."""
    o = arc(r, 0, 90, 7, max(xs), z) + arc(r, 90, 180, 7, min(xs), z) + [(min(xs) - r, zb), (max(xs) + r, zb)]
    return p.sheet(o, color, t=0, mat=PLASTIC).move(0, y, 0)


def tub(p, path, prof, color=TINC, mat=TIN, crease=36.0, scale=1.0, cap=False):
    """Pressed tin: a profile (outwards, z, colour, material) drawn round a closed line in plan, from its foot upwards.
    Colour and material belong to the band that starts there."""
    before = p._begin()
    area = sum(path[i][0] * path[(i + 1) % len(path)][1] - path[(i + 1) % len(path)][0] * path[i][1] for i in range(len(path)))
    path = list(path) if area > 0 else list(path)[::-1]
    n = len(path)
    rows = [[p.bm.verts.new((a[0], a[1], q[1])) for a in (offset(path, q[0]) if abs(q[0]) > 1e-6 else path)] for q in prof]
    run, up = [0.0], [0.0]
    for i in range(n):
        run.append(run[-1] + math.hypot(path[(i + 1) % n][0] - path[i][0], path[(i + 1) % n][1] - path[i][1]))
    for a, b in zip(prof, prof[1:]):
        up.append(up[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for k in range(len(prof) - 1):
        mt = prof[k][3] if len(prof[k]) > 3 else mat
        c = lin(prof[k][2] if len(prof[k]) > 2 and prof[k][2] else color)
        s = scale / METRES.get(mt, 1.0)
        for i in range(n):
            j = (i + 1) % n
            f = p.bm.faces.new((rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]))
            f.smooth = True
            f[p.edge] = 2 if mt in OWN_LIGHT else 0
            for l, (u, v) in zip(f.loops, ((run[i], up[k]), (run[i + 1], up[k]), (run[i + 1], up[k + 1]), (run[i], up[k + 1]))):
                l[p.col] = (c[0], c[1], c[2], mt / 32.0)
                l[p.uv].uv = (u * s, v * s)
    for k in range(1, len(prof) - 1):
        a, b = Vector((prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1])), Vector((prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1]))
        if a.length > 1e-6 and b.length > 1e-6 and math.degrees(a.angle(b)) > crease:
            for i in range(n):
                e = p.bm.edges.get((rows[k][i], rows[k][(i + 1) % n]))
                if e:
                    e.smooth = False
    if cap:
        f = p.bm.faces.new([p.bm.verts.new(v.co) for v in rows[-1]])
        p._paint((f,), prof[-1][2] if len(prof[-1]) > 2 else color, prof[-1][3] if len(prof[-1]) > 3 else mat, scale)
    return p._end(before)


def shell(p, outline, color, depth, r=0.30, crown=0.14, mat=PLASTIC, side=None, steps=3, inner=(0.74, 0.44), scale=1.0):
    """A blown shape without a crease: the outline shrinks in rings towards its middle, which stands crown nearer to us."""
    before = p._begin()
    area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1] for i in range(len(outline)))
    pts = list(outline) if area > 0 else list(outline)[::-1]
    n = len(pts)
    rows = [[(a[0], depth, a[1]) for a in pts]]
    for j in range(steps, -1, -1):
        f = math.pi / 2 * j / steps
        ins, y = r * (1 - math.sin(f)), r * (1 - math.cos(f))
        rows.append([(a[0], y, a[1]) for a in (offset(pts, -ins) if ins > 1e-6 else pts)])
    base = rows[-1]
    mx, mz = sum(q[0] for q in base) / n, sum(q[2] for q in base) / n
    for k in inner:
        rows.append([(mx + (q[0] - mx) * k, -crown * (1 - k * k), mz + (q[2] - mz) * k) for q in base])
    V = [[p.bm.verts.new(q) for q in row] for row in rows]
    c = p.bm.verts.new((mx, -crown, mz))
    s = scale / METRES.get(mat, 1.0)
    run = [0.0]
    for i in range(n):
        run.append(run[-1] + math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]))
    ca, cb = lin(color), lin(side or color)
    for j in range(len(V)):
        for i in range(n):
            m = (i + 1) % n
            f = p.bm.faces.new((V[j][m], c, V[j][i]) if j == len(V) - 1 else (V[j][m], V[j + 1][m], V[j + 1][i], V[j][i]))
            f.normal_update()
            f.smooth = True
            f[p.edge] = 0
            q = cb if j == 0 else ca
            for l in f.loops:
                l[p.col] = (q[0], q[1], q[2], mat / 32.0)
                v = l.vert
                l[p.uv].uv = ((run[i + 1] if v in (V[0][m], V[1][m]) else run[i]) * s, v.co.y * s) if j == 0 else (v.co.x * s, v.co.z * s)
    for i in range(n):                                                  # corners of the outline stay corners, on the shoulder
        d0, d1 = Vector((pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])), Vector((pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]))
        if d0.length > 1e-6 and d1.length > 1e-6 and d0.angle(d1) > math.radians(40):
            for j in range(steps + 1):
                e = p.bm.edges.get((V[j][i], V[j + 1][i]))
                if e:
                    e.smooth = False
    return p._end(before)


def pierce(p, outline, deep=9.0):
    """Cut a window (any convex outline) through the front of the last thing added. deep: only what is nearer to us than this."""
    keep, glow = list(p.last), list(p.glast)
    before = p._begin()
    area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1] for i in range(len(outline)))
    pts = list(outline) if area > 0 else list(outline)[::-1]
    x0, x1, z0, z1 = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts), max(q[1] for q in pts)
    fs = set()
    for f in {f for v in keep for f in v.link_faces}:
        f.normal_update()
        co = [v.co for v in f.verts]
        if f.normal.y < 0.05 and min(c.y for c in co) < deep and min(c.x for c in co) < x1 and max(c.x for c in co) > x0 and min(c.z for c in co) < z1 and max(c.z for c in co) > z0:
            fs.add(f)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n = Vector((b[1] - a[1], 0.0, a[0] - b[0]))
        if n.length < 1e-6:
            continue
        geom = list(fs) + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts})
        res = bmesh.ops.bisect_plane(p.bm, geom=geom, dist=1e-5, plane_co=(a[0], 0, a[1]), plane_no=n.normalized())
        fs = {g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)}
    gone = [f for f in fs if _within((f.calc_center_median().x, f.calc_center_median().z), pts)]
    bmesh.ops.delete(p.bm, geom=gone, context="FACES")
    p._end(before)
    p.last = [v for v in keep if v.is_valid] + [v for v in p.last if v.is_valid]
    p.glast = glow
    return p


def port(p, x, z, r, y, color=BRASS, w=0.13, mat=TIN, deep=0.40, dark="#1b1626", back=None, n=20):
    """A round window: a pressed ring stuck into the hole, and the dark behind it. y: how far out the ring sits."""
    turned(p, [(r + w, deep * 0.6), (r + w, 0.0, shade(color, 0.7), mat), (r + w * 0.62, -w * 0.72, color, mat), (r + w * 0.12, -w * 0.30, shade(color, 1.25), mat), (r, deep, shade(color, 0.5), mat)], n, x, z, y)
    if back:
        p.sheet(circle(r * 1.02, n, x, z), back, t=0, mat=PAPER).move(0, y + deep, 0)
    return p


def flap(p, line, half, yc, top, under, mats=(PAPER, FOIL), droop=0.0, nv=6, rim=None, r=0.045, thick=0.05, alt=None):
    """A sheet with a curl: line (x, z) from its hinge to its tip, half its width at each point. droop: how far its long edges hang."""
    m = p.mark()
    P = [Vector(q) for q in line]
    n = len(P)
    nor = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        nor.append(Vector((-d.y, d.x)))
    run = [0.0]
    for a, b in zip(P, P[1:]):
        run.append(run[-1] + (b - a).length)

    def at(i, v, low=0.0):
        w = v * 2 - 1
        q = P[i] - nor[i] * low
        return Vector((q.x, yc + w * half[i], q.y - (droop * w * w * min(1.0, half[i]) if w < 0 else 0.0)))
    for side in (0, 1):
        V = [[p.bm.verts.new(at(i, j / nv, thick * side)) for j in range(nv + 1)] for i in range(n)]
        mt = mats[side]
        s = 1.0 / METRES.get(mt, 1.0)
        for i in range(n - 1):
            c = lin(under if side else (alt if alt and (i // 2) % 2 else top))
            for j in range(nv):
                q = (V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1])
                f = p.bm.faces.new(q if side == 0 else q[::-1])
                f.smooth = True
                f[p.edge] = 0
                for l in f.loops:
                    l[p.col] = (c[0], c[1], c[2], mt / 32.0)
                    l[p.uv].uv = (l.vert.co.x * s, l.vert.co.y * s)
    if rim:
        o = [at(i, 0.0, thick / 2) for i in range(n)] + [at(i, 1.0, thick / 2) for i in range(n - 1, -1, -1)]
        q = [o[0]]
        for v in o[1:]:
            if (v - q[-1]).length > 0.03:
                q.append(v)
        p.wire(q, r, rim, mats[0], k=5)
    return p.group(m)


def bend(p, yc, zc, r):
    """Wrap what was added last (built flat, y near 0) round a tank that lies along the street."""
    return p.warp(lambda x, y, z: (x, yc - math.cos((z - zc) / r) * (r - y), zc + math.sin((z - zc) / r) * (r - y)))


def bent_print(p, name, x, yc, zc, r, h, n=8, w=None, on=MILK, out=0.03):
    """A print glued round a tank that lies along the street."""
    before = p._begin()
    u0, v0, u1, v1, asp = DECALS[name]
    w = h * asp if w is None else w
    rows = []
    for i in range(n + 1):
        t = i / n
        a = (t - 0.5) * h / (r + out)
        rows.append([p.bm.verts.new((x + s * w / 2, yc - math.cos(a) * (r + out), zc + math.sin(a) * (r + out))) for s in (-1, 1)] + [v0 + (v1 - v0) * t])
    for a, b in zip(rows, rows[1:]):
        p._face((a[0], a[1], b[1], b[0]), on, PRINT, ((u0, a[2]), (u1, a[2]), (u1, b[2]), (u0, b[2]))).smooth = True
    return p._end(before)


_o = [(math.cos(math.radians(a)) * 0.62, math.sin(math.radians(a))) for a in range(90, 450, 45)]
TUBES = {"W": [([(-0.92, 1), (-0.46, -1), (0, 0.45), (0.46, -1), (0.92, 1)], False)], "O": [(_o, True)], "K": [([(-0.55, 1), (-0.55, -1)], False), ([(0.60, 1), (-0.50, -0.02), (0.64, -1)], False)],
         "M": [([(-0.72, -1), (-0.72, 1), (0, -0.10), (0.72, 1), (0.72, -1)], False)], "N": [([(-0.60, -1), (-0.60, 1), (0.60, -1), (0.60, 1)], False)],
         "9": [([(0.52, 0.42), (0.30, 0.02), (-0.26, 0.02), (-0.52, 0.42), (-0.30, 0.90), (0.24, 0.96), (0.52, 0.56), (0.42, -0.55), (-0.04, -1.0), (-0.44, -0.86)], False)]}


def tubes(p, body, h, x, z, y, color, r=0.045, gap=1.75, glow=5.0):
    """A word bent from glass tube, h high, its middle at (x, z)."""
    m = p.mark()
    k = h / 2
    w = (len(body) - 1) * gap * k
    for i, c in enumerate(body):
        for pts, closed in TUBES.get(c, ()):
            p.neon([(x - w / 2 + i * gap * k + a * k, z + b * k) for a, b in pts], color, r=r, y=y, closed=closed, glow=glow)
    return p.group(m)


def steering(p, x, z, s=1, y=0.55, color="#2a2636", glove="#efe3c8"):
    """A wheel on its column and two gloves on it."""
    m = p.mark()
    p.stick((x + s * 0.55, y, z - 0.55), (x, y, z), 0.05, CHROME, 5, TIN)
    p.wire([(x + s * 0.12 * math.cos(q) * 0.8, y + math.sin(q) * 0.36, z + 0.36 * math.cos(q)) for q in [math.tau * i / 12 for i in range(12)]], 0.05, color, PLASTIC, closed=True, k=4)
    for q in (-1, 1):
        p.ball(0.15, glove, 8, 4, KNIT).move(x + s * 0.05, y + q * 0.30, z + 0.14)
    return p.group(m)


def lens(p, x, z, r=0.27, s=1, y=2.1, shell=CHROME, mat=TIN, color=LAMP_):
    """The other headlamp, on the far side: no beam of its own."""
    lying(p, [(0.0, -r * 1.3), (r * 0.9, -r * 0.5, shade(shell, 0.9), mat), (r * 1.1, 0.0, shell, mat), (r * 1.1, r * 0.2, shell, mat), (r * 0.9, r * 0.22, shell, mat)], 12, s, x, y, z)
    lying(p, [(r * 0.92, r * 0.14), (r * 0.6, r * 0.40, color, NEON), (0.0, r * 0.5, color, NEON)], 10, s, x, y, z)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    return p


def nose(p, a, b, s=1, y0=0.42, y1=2.24, glass="#34536b", frame="#2a2636", bars=(), bar=CHROME):
    """What a cab shows to those it drives towards: a windscreen from a to b (x, z), and a grille below. s: which way it looks."""
    q = [(a[0] + s * 0.02, y0, a[1]), (a[0] + s * 0.02, y1, a[1]), (b[0] + s * 0.02, y1, b[1]), (b[0] + s * 0.02, y0, b[1])]
    f = p.bm.faces.new([p.bm.verts.new(v) for v in (q if s > 0 else q[::-1])])
    p._paint((f,), glass, GLASS)
    p.wire([(v[0] + s * 0.01, v[1], v[2]) for v in q], 0.05, frame, PLASTIC, closed=True, k=5)
    m = (y0 + y1) / 2
    for u in (-0.42, 0.42):                                             # wipers
        p.stick((a[0] + s * 0.06, m + u, a[1] + 0.02), (a[0] * 0.45 + b[0] * 0.55 + s * 0.06, m + u * 0.35, a[1] * 0.45 + b[1] * 0.55), 0.022, frame, 4, PLASTIC)
    for x, z, w in bars:
        p.box(0.07, w, 0.085, bar, mat=TIN, bottom=True).move(x, m, z)
    return p


def text_(p, body, size, color, x, z, y=-0.02, font="Bungee-Regular", w=None):
    """Lettering for signs, flat; w squeezes it to a width."""
    p.text(body, size, color, t=0.0, font=font, x=0, y=0, z=0, res=1)
    if w:
        xs = [v.co.x for v in p.last]
        k = w / max(max(xs) - min(xs), 1e-3)
        p.size(k, 1, 1)
    return p.move(x, y, z)


def ball_eye(p, x, z, r, y=0.0, iris="#f0b429", n=12, rows=3, rim=RUBBER):
    """The same glossy eye as everywhere, with fewer corners: there are a great many passengers."""
    before = p._begin()
    turned(p, [(r * 1.20, 0.10 * r), (r * 1.20, -r * 0.26, rim, PLASTIC), (r * 0.98, -r * 0.42, shade(rim, 1.3), PLASTIC)], n, x, z, y)
    c, top, prev = lin(iris), 1.36, None
    for j in range(rows + 1):
        a = (j / rows) * top
        rr, yy = r * math.sin(a) / math.sin(top), y - r * 0.30 - r * 0.86 * (math.cos(a) - math.cos(top))
        ring = [p.bm.verts.new((x + math.cos(math.tau * i / n) * rr, yy, z + math.sin(math.tau * i / n) * rr)) for i in range(n)] if j else [p.bm.verts.new((x, yy, z))]
        if prev:
            for i in range(n):
                k = (i + 1) % n
                f = p.bm.faces.new((prev[0], ring[i], ring[k]) if len(prev) == 1 else (prev[i], ring[i], ring[k], prev[k]))
                f[p.edge] = 2
                f.smooth = True
                for l in f.loops:
                    l[p.col] = (c[0], c[1], c[2], EYE / 32.0)
                    l[p.uv].uv = ((l.vert.co.x - x) / r, (l.vert.co.z - z) / r)
        prev = ring
    return p._end(before)


def face(p, r, z, y, iris="#2f7bff", gap=1.0, size=0.42, grin=None, look=0.12, s=1, n=12):
    """Two eyes of different size, turned a little in driving direction, and maybe a mouth."""
    ball_eye(p, s * (look * r + gap * r * 0.42), z, r * size, y, iris, n, 3 if n > 9 else 2)
    ball_eye(p, s * (look * r - gap * r * 0.48), z + r * 0.06, r * size * 0.82, y + 0.02, iris, n, 3 if n > 9 else 2)
    if grin:
        p.printed(grin, s * look * r, z - r * 0.72, r * 0.50, y - 0.03, 0, KRAFT)
    return p


# --- wheels --------------------------------------------------------------------------------------------------------------------
def _naruto(p, r, w):
    """Fish cake: white, scalloped, a pink swirl that shows every turn."""
    k = tyre(p, r, w, r * 0.68, wall="#3a3450", n=22, blocks=15)
    y = -w * 0.30
    p.sheet(scallop(k * 0.95, 9, k * 0.18, per=4), "#fbf3e6", t=0.16, mat=PAPER, bevel=0.05, edge_col="#d8c8b4").move(0, y, 0)
    a = [0.5 + math.tau * 1.45 * i / 20 for i in range(21)]
    p.band([(math.cos(q) * k * (0.10 + 0.56 * i / 20), math.sin(q) * k * (0.10 + 0.56 * i / 20)) for i, q in enumerate(a)], k * 0.17, "#f04f86", y - 0.03, closed=False)
    turned(p, [(k * 0.13, y + 0.02), (k * 0.13, y - 0.09, CHROME, TIN), (0, y - 0.12, shade(CHROME, 1.2), TIN)], 8)
    return p


def nv_w_pair():
    """The two rear wheels of the tuk-tuk on their axle. r = 0.82."""
    p = Piece(401)
    _naruto(p, 0.82, 0.58)
    p.tube(0.10, 1.75, shade(TIND, 0.6), 7, mat=TIN, open_=True, axis="Y").move(0, 2.0, 0)
    turned(p, [(0.74, 0.27), (0.80, 0.2, "#1e1a26", PLASTIC), (0.80, -0.2, "#1e1a26", PLASTIC), (0.74, -0.27, "#2a2536", PLASTIC), (0.52, -0.2, "#2a2536", PLASTIC), (0, -0.12, "#6d6870", PAPER)], 18, y=2.12)
    return p


def nv_w_front():
    """One wheel in the middle, 1.1 m behind the flank: for whoever has only one there. r = 0.72."""
    p = Piece(402)
    _naruto(p, 0.72, 0.46)
    p.group((set(), set())).move(0, 1.1, 0)
    return p


def nv_w_lid():
    """The end of a tin, ring-pull and all. r = 0.92, 0.66 wide."""
    p = Piece(403)
    r, w = 0.92, 0.66
    k = tyre(p, r, w, 0.63, wall="#383248", n=22, blocks=15)
    y = -w * 0.34
    c = "#c9cfd6"
    turned(p, [(k, y + 0.12), (k * 0.99, y - 0.03, shade(c, 0.8), TIN), (k * 0.91, y - 0.05, shade(c, 1.2), TIN), (k * 0.84, y + 0.06, shade(c, 0.6), TIN), (k * 0.62, y + 0.05, c, TIN), (k * 0.56, y - 0.01, shade(c, 1.2), TIN), (k * 0.48, y + 0.05, shade(c, 0.65), TIN), (0, y + 0.05, c, TIN)], 24)
    p.sheet(rrect(0.24, 0.50, 0.115, 0, -0.06, n=3), "#f0f2f4", t=0.05, mat=TIN, holes=[rrect(0.13, 0.22, 0.06, 0, 0.15, n=2)], bevel=0.015).turn(24, "Y").move(0, y - 0.05, 0)
    turned(p, [(0.075, 0.05), (0.075, -0.04, shade(c, 0.7), TIN), (0, -0.06, shade(c, 1.3), TIN)], 8, 0, 0, y - 0.03)
    return p


def nv_w_maki():
    """A slice of sushi roll: seaweed for a tyre, rice for a white wall. r = 0.95, 0.70 wide."""
    p = Piece(404)
    r, w = 0.95, 0.70
    k = tyre(p, r, w, 0.72, color="#2b3834", wall="#33443e", n=22, blocks=15)
    y = -w * 0.36
    turned(p, [(k, y + 0.16), (k * 0.97, y, "#e6e2d6", BUBBLE), (k * 0.80, y - 0.07, "#ffffff", BUBBLE), (k * 0.56, y - 0.04, "#ffffff", BUBBLE), (k * 0.53, y + 0.05, "#d8d4c6", BUBBLE), (0, y + 0.05, NORI, PAPER)], 24)
    for o, c, m in ((soften([(-0.34, 0.02), (0.02, -0.10), (0.14, 0.26), (-0.16, 0.35)], 0.08, 2), "#ff8f6b", PLASTIC), (soften([(0.06, -0.06), (0.36, 0.0), (0.28, 0.26), (0.16, 0.28)], 0.06, 2), "#ffd34a", PLASTIC),
                    (soften([(-0.30, -0.06), (0.30, -0.08), (0.18, -0.35), (-0.16, -0.36)], 0.08, 2), "#6fae4a", PLASTIC)):
        p.sheet(o, c, t=0.12, mat=m, bevel=0.03).move(0, y - 0.05, 0)
    p.band([(-0.22, 0.05), (0.03, -0.03)], 0.035, "#ffd9c8", y - 0.07, False)
    p.band([(-0.20, 0.17), (0.07, 0.08)], 0.035, "#ffd9c8", y - 0.07, False)
    return p


def nv_w_lemon():
    """A slice of lemon. r = 0.86, 0.60 wide."""
    p = Piece(405)
    r, w = 0.86, 0.60
    k = tyre(p, r, w, 0.62, wall="#2f3f5c", n=22, blocks=15)
    y = -w * 0.32
    turned(p, [(k, y + 0.14), (k * 0.98, y, "#f2b71f", PLASTIC), (k * 0.90, y - 0.05, "#ffd23d", PLASTIC), (k * 0.86, y - 0.03, "#fff3cf", PAPER), (0, y - 0.03, "#fff3cf", PAPER)], 24)
    for i in range(8):
        a = math.tau * i / 8
        o = [(0.10, 0.0), (k * 0.62, -k * 0.24), (k * 0.75, -k * 0.16), (k * 0.78, 0.0), (k * 0.75, k * 0.16), (k * 0.62, k * 0.24)]
        p.sheet(shift(o, math.cos(a) * 0.04, math.sin(a) * 0.04, 1, math.degrees(a)), ("#ffc928", "#ffd84f")[i % 2], t=0.05, mat=GLASS, bevel=0.02).move(0, y - 0.07, 0)
    turned(p, [(0.10, y), (0.10, y - 0.12, CHROME, TIN), (0, y - 0.15, shade(CHROME, 1.2), TIN)], 9)
    return p


def nv_w_lotus():
    """A slice of lotus root. Nobody ever drew a better rim. r = 0.92, 0.68 wide."""
    p = Piece(406)
    r, w = 0.92, 0.68
    k = tyre(p, r, w, 0.68, wall="#3b3448", n=22, blocks=15)
    y = -w * 0.34
    hs = [shift([(-0.20, -0.055), (-0.08, -0.125), (0.10, -0.145), (0.19, -0.07), (0.19, 0.07), (0.10, 0.145), (-0.08, 0.125), (-0.20, 0.055)][::1], math.cos(a) * k * 0.62, math.sin(a) * k * 0.62, 1.0, math.degrees(a)) for a in [math.tau * i / 7 for i in range(7)]]
    p.sheet(circle(k * 0.99, 24), "#f3dfbd", t=0.20, mat=PAPER, holes=hs, bevel=0.03, edge_col="#c99a6a").move(0, y, 0)
    p.band(circle(k * 0.92, 24), 0.05, "#c98f5a", y - 0.02)
    p.sheet(circle(k, 14), "#2a1a22", t=0, mat=PLASTIC).move(0, y + 0.19, 0)
    turned(p, [(0.15, y), (0.15, y - 0.08, BRASS, TIN), (0.09, y - 0.13, shade(BRASS, 1.3), TIN), (0, y - 0.13, BRASS, TIN)], 10)
    return p


# --- loose parts -----------------------------------------------------------------------------------------------------------------
def nv_brake():
    return brakelight(Piece(410))


def nv_lamp():
    """A paper lantern on a string. Hangs from its hook."""
    p = Piece(411)
    p.stick((0, 0, -0.30), (0, 0, 0.02), 0.018, SOY, 4, PLASTIC)
    M.lantern(p, 0, -0.60, 0.36, HOT, 0.0, n=9, pleats=3, glow=2.6, tassel=False)
    p.tube(0.05, 0.16, "#d9a94c", 6, mat=PLASTIC).move(0, 0, -1.04)
    p.sheet([(-0.07, -1.43), (0.07, -1.43), (0.035, -1.02), (-0.035, -1.02)], "#d9a94c", t=0.05, mat=KNIT, bevel=0).move(0, -0.02, 0)
    return p


def nv_fork():
    """What holds a single front wheel: two legs and a mudguard. Follows the axle, not the body. Its middle at the origin."""
    p = Piece(412)
    for y in (-0.36, 0.36):
        p.stick((0, y, 0), (-0.06, y, 1.05), 0.060, CHROME, 7, TIN)
        turned(p, [(0.15, 0.04), (0.15, -0.05, TIND, TIN), (0.07, -0.10, CHROME, TIN), (0, -0.11, CHROME, TIN)], 9, 0, 0, y)
    fender(p, 0, 0, 0.80, 14, 158, 0.60, MILK, 0.06, -0.30, PLASTIC, n=10)
    return p


def nv_coil():
    p = Piece(413)
    n = 36
    return p.wire([(math.cos(math.tau * 4 * i / n) * 0.13, math.sin(math.tau * 4 * i / n) * 0.13, i / n) for i in range(n + 1)], 0.036, LACQ, PLASTIC, k=4)


def nv_topping():
    """What floats on the soup: half an egg, a slice of fish cake, seaweed, greens. Joint in the soup."""
    p = Piece(414)
    p.sheet([(0.20, -0.25), (1.02, -0.05), (0.80, 1.12), (0.02, 0.92)], NORI, t=0.05, mat=PAPER, bevel=0).move(0, 0.10, 0)
    p.sheet(scallop(0.50, 9, 0.09, per=3, cx=-0.10, cz=0.42), "#fbf3e6", t=0.12, mat=PAPER, bevel=0.04, edge_col="#d8c8b4").move(0, -0.28, 0)
    a = [0.5 + math.tau * 1.4 * i / 14 for i in range(15)]
    p.band([(-0.10 + math.cos(q) * 0.33 * (0.12 + i / 15), 0.42 + math.sin(q) * 0.33 * (0.12 + i / 15)) for i, q in enumerate(a)], 0.075, "#f04f86", -0.31, closed=False)
    turned(p, [(0.42, 0.20), (0.45, 0.0, "#f3ead8", PLASTIC), (0.38, -0.09, "#fffaf0", PLASTIC), (0.24, -0.10, "#fffaf0", PLASTIC), (0.22, -0.15, "#ff9f1c", PLASTIC), (0, -0.21, "#ffb733", PLASTIC)], 14)
    p.size(0.86, 1, 1.12).turn(14, "Y").move(-0.82, -0.22, 0.36)
    for x, z, c in ((0.52, 0.28, LEAF), (0.70, 0.46, "#8cc152"), (0.40, 0.55, "#8cc152")):
        p.wire([(x + math.cos(q) * 0.13, -0.36, z + math.sin(q) * 0.13) for q in [math.tau * i / 8 for i in range(8)]], 0.04, c, PLASTIC, closed=True, k=4)
    return p


def nv_chili():
    """At the bars of the tuk-tuk. Short temper, good brakes. Joint where he sits."""
    p = Piece(415)
    snake(p, [(-0.62, 0, 0.30, 0.02), (-0.42, 0, 0.02, 0.12), (-0.08, 0, 0.02, 0.24), (0.12, 0, 0.42, 0.37), (0.10, 0, 0.95, 0.47), (0.0, 0, 1.38, 0.46), (-0.05, 0, 1.62, 0.24)], CHILI, PLASTIC, 12, 3)
    M.lathe(p, [(0.38, 1.44), (0.50, 1.40), (0.44, 1.56), (0.18, 1.70), (0.0, 1.70)], 10, LEAF, PLASTIC, crease=60, stripes=(LEAF, shade(LEAF, 0.8))).move(-0.04, 0, 0)
    snake(p, [(-0.05, 0, 1.66, 0.11), (-0.16, 0, 1.92, 0.085), (-0.42, 0, 2.08, 0.10)], shade(LEAF, 0.85), PLASTIC, 7, 2)
    face(p, 0.47, 1.12, -0.44, "#f0b429", gap=1.0, size=0.46, look=0.22)
    p.printed("mouth_zig", 0.18, 0.72, 0.24, -0.50, -6, CHILI)
    for s in (-1, 1):                                                   # brows, and he means it
        p.box(0.30, 0.07, 0.08, "#7c1610", mat=KNIT, bottom=True).turn(s * -20, "Y").move(0.10 + s * 0.22, -0.60, 1.36)
    return p


def _sardine(p, back="#2d62a8", belly="#eef1f4"):
    """A sardine standing up, nose where we are going. Joint at its feet, if it had any."""
    side = "#b9c7d8"
    paint = lambda t, b: ((back, FOIL) if b > 0.62 else ((belly, FOIL) if b < -0.55 else (side, FOIL))) if t < 0.94 else ("#5f7390", PLASTIC)
    limb(p, [(-0.10, 0, -0.25, 0.34), (-0.05, 0, 0.55, 0.43), (0.00, 0, 1.00, 0.44), (0.18, 0, 1.35, 0.45), (0.50, 0, 1.53, 0.36), (0.86, 0, 1.60, 0.22), (1.06, 0, 1.62, 0.12)], paint, 11, 2, False)
    limb(p, [(0.42, 0, 1.22, 0.16), (0.72, -0.02, 1.27, 0.17), (1.00, -0.02, 1.36, 0.13), (1.16, -0.02, 1.44, 0.05)], lambda t, b: (belly if b < 0.3 else "#c2455a", FOIL if b < 0.3 else PLASTIC), 7, 2, False)      # the lower jaw has the last word
    p.wire([(-0.02 + math.cos(math.radians(a)) * 0.40, -0.40 - 0.05 * math.cos(math.radians(a)), 1.08 + math.sin(math.radians(a)) * 0.36) for a in range(-75, 60, 27)], 0.030, "#54698a", PLASTIC, k=4)
    for i, (x, z) in enumerate(((-0.14, 0.66), (-0.13, 0.40), (-0.14, 0.14))):
        p.sheet(circle(0.065 - 0.006 * i, 8, x, z), "#2a3f66", t=0, mat=PAPER).move(0, -0.445, 0)
    p.sheet([(-0.38, 0.60), (-0.74, 0.86), (-0.66, 1.02), (-0.78, 1.18), (-0.60, 1.28), (-0.62, 1.44), (-0.34, 1.34)], shade(back, 0.85), t=0.05, mat=PLASTIC, bevel=0).move(0, 0.05, 0)       # the fin on its back
    ball_eye(p, 0.48, 1.68, 0.215, -0.30, "#f0b429")
    ball_eye(p, 0.12, 1.70, 0.175, -0.35, "#f0b429", 12)
    m = p.mark()                                                        # a fin on the rim
    p.sheet([(-0.10, 0.0), (0.12, 0.0), (0.38, -0.40), (0.24, -0.42), (0.20, -0.54), (0.06, -0.48), (-0.06, -0.54), (-0.14, -0.36)], back, t=0.05, mat=PLASTIC, bevel=0.0)
    p.group(m).turn(-30, "Y").move(0.20, -0.46, 0.80)
    return p


def nv_fish_a():
    """Works nights. Tie and hat."""
    p = Piece(431)
    _sardine(p)
    p.sheet([(-0.07, 0.0), (0.07, 0.0), (0.12, -0.52), (0.0, -0.66), (-0.12, -0.52)], LACQ, t=0.05, mat=KNIT, bevel=0).turn(-10, "Y").move(0.28, -0.44, 1.06)
    spun(p, [(0.0, 0.0), (0.46, 0.0, "#2a2f45", KNIT), (0.48, 0.06, "#39405c", KNIT), (0.30, 0.09, "#2a2f45", KNIT), (0.29, 0.30, "#39405c", KNIT), (0.18, 0.42, "#39405c", KNIT), (0, 0.45, "#39405c", KNIT)], 14).turn(-18, "Y").move(0.10, 0.0, 1.76)
    return p


def nv_fish_b():
    """Just came from the opera. Headscarf and pearls."""
    p = Piece(432)
    _sardine(p, "#1f8a8f")
    p.ball(0.50, "#f0b83a", 14, 6, PAPER, z1=0.5, squash=0.80).turn(-24, "Y").move(0.10, 0.02, 1.58)
    p.sheet([(0, 0), (-0.42, 0.18), (-0.36, -0.16)], "#f0b83a", t=0.06, mat=PAPER, bevel=0).move(-0.38, -0.04, 1.66)
    for i in range(7):
        a = math.radians(200 + i * 23)
        p.ball(0.070, MILK, 5, 3, PLASTIC).move(0.02 + math.cos(a) * 0.46, -0.10 + math.sin(a) * 0.46, 0.96 + 0.05 * math.cos(a))
    return p


def nv_captain():
    """Drives the night bus. Has seen everything, blinks seldom."""
    p = Piece(433)
    _sardine(p)
    spun(p, [(0.0, 0.0), (0.36, 0.0, NAVY, KNIT), (0.37, 0.15, NAVY, KNIT), (0.52, 0.27, MILK, KNIT), (0.40, 0.38, MILK, KNIT), (0, 0.42, MILK, KNIT)], 14).turn(-14, "Y").move(0.14, 0.0, 1.74)
    p.sheet(circle(0.32, 12, 0.0, 0.0, sq=0.55), "#1a2036", t=0.04, mat=PLASTIC, bevel=0.0).turn(82, "X").move(0.56, -0.10, 1.80)
    p.ball(0.07, "#f0b83a", 7, 4, TIN).move(0.44, -0.30, 1.93)
    return p


def nv_key():
    """Winds up the bus, and unrolls its roof. Turns with the wheels. Its shaft at the origin."""
    p = Piece(434)
    p.tube(0.10, 0.40, "#d9a94c", 8, mat=TIN, open_=True, axis="Y").move(0, 0.10, 0)
    for s in (-1, 1):
        p.wire([(s * 0.42 + math.cos(q) * 0.30, -0.30, math.sin(q) * 0.24) for q in [math.tau * i / 16 for i in range(16)]], 0.085, "#e8b95a", TIN, closed=True, k=6)
    turned(p, [(0.19, 0.10), (0.19, -0.08, "#c98f35", TIN), (0.10, -0.13, "#f0c56a", TIN), (0, -0.13, "#e8b95a", TIN)], 10, 0, 0, -0.30)
    return p


def nv_strap():
    """For passengers with hands."""
    p = Piece(435)
    p.sheet(rect(0.09, 0.34, 0, -0.34), "#8a4a2a", t=0.03, mat=DENIM, bevel=0)
    p.wire([(math.cos(q) * 0.13, 0, -0.46 + math.sin(q) * 0.13) for q in [math.tau * i / 12 for i in range(12)]], 0.032, MILK, PLASTIC, closed=True, k=5)
    return p


def _ring(p, z, h=0.92, r=1.42, lit=True, tone=1.0, hole=None):
    """One basket of the steamer, its foot at z."""
    c = shade(BAMB, tone)
    sl = [shade(c, q) for q in (0.94, 1.04, 0.82, 1.0, 0.90)]
    M.lathe(p, [(r - 0.05, z + 0.14), (r - 0.05, z + h - 0.10)], 22, c, WOOD, 176, 364, stripes=sl, smooth_=False)
    if hole:
        pierce(p, hole)
    for z0, k in ((0.07, 0.22), (h - 0.27, 0.22)):
        M.lathe(p, [(r - 0.05, z + z0), (r + 0.05, z + z0 + 0.015), (r + 0.05, z + z0 + k - 0.015), (r - 0.05, z + z0 + k)], 22, shade(c, 0.80), WOOD, 176, 364, scale=1.4)
    if lit:
        M.lathe(p, [(r - 0.16, z - 0.02), (r - 0.16, z + 0.10)], 14, AMB, PULSE, 176, 364)
    M.lathe(p, [(r - 0.02, z + h - 0.08), (r - 0.08, z + h), (0.0, z + h)], 18, shade(c, 0.9), WOOD, 176, 364)
    for a in ((205, 233, 307, 335) if hole else (214, 252, 290, 328)):
        t = math.radians(a)
        p._quad((math.cos(t - 0.045) * (r + 0.065), math.sin(t - 0.045) * (r + 0.065), z + 0.07), (-math.sin(t) * 0.13, math.cos(t) * 0.13, 0), (0, 0, h - 0.12), JADE, KNIT, 1.4)
    return p


def _dumpling(p, x, y, z, r=0.62, color="#f6e7c8", eyes="#7a4a1c", n=14, look=0.14):
    """Somebody made of dough: a belly, pleats, a knot on top."""
    m = p.mark()
    if r > 0.5:
        prof = [(r * 0.40, -r * 0.10), (r * 0.86, r * 0.02), (r, r * 0.42), (r * 0.94, r * 0.86), (r * 0.66, r * 1.24), (r * 0.26, r * 1.50), (r * 0.15, r * 1.60), (r * 0.27, r * 1.80), (0, r * 1.76)]
    else:
        prof = [(r * 0.80, 0.0), (r, r * 0.45), (r * 0.88, r * 0.98), (r * 0.16, r * 1.56), (r * 0.27, r * 1.80), (0, r * 1.74)]
    M.lathe(p, prof, n, color, PAPER, stripes=(color, shade(color, 0.87)), smooth_=False)
    if eyes:
        face(p, r, r * 0.92, -r * 0.93, eyes, size=0.34, look=look, n=12 if r > 0.5 else (10 if r > 0.4 else 8))
        for s in (-1, 1):
            p.sheet(circle(r * 0.15, 9, look * r + s * r * 0.68, r * 0.55, sq=0.7), "#f59a8a", t=0, mat=PAPER).move(0, -r * 0.80 + 0.02, 0)
        p.band([(look * r + math.cos(math.radians(a)) * r * 0.20, r * 0.52 + math.sin(math.radians(a)) * r * 0.13) for a in range(200, 341, 35)], r * 0.075, "#7c2a1c", -r * 1.0, False)
    return p.group(m).move(x, y, z)


def nv_dough():
    """Drives the steamer. Was one of the four once."""
    p = Piece(451)
    _dumpling(p, 0, 0, 0.02, 0.66)
    p.tube(0.70, 0.16, JADE, 14, r2=0.72, mat=KNIT, open_=True).move(0, 0, 0.0)
    p.tube(0.60, 0.13, LACQ, 14, r2=0.52, mat=KNIT, open_=True).move(0, 0, 0.90)              # a headband, for the heat
    return p


def nv_bask_a():
    return _ring(Piece(452), 0.0, tone=0.94)


def nv_bask_b():
    """The one with a view. Supper looks out."""
    p = Piece(453)
    o = [(-0.86, 1.10), (0.86, 1.10), (0.86, 1.62), (-0.86, 1.62)]
    _ring(p, 0.92, tone=1.05, hole=o)
    p.panel(2.0, 0.62, PULSE, "#d0660f", 0, -0.70, 1.06, "unit")
    for x, c in ((-0.55, "#8a4a1c"), (0.02, "#19845f"), (0.57, "#8a4a1c")):
        _dumpling(p, x, -1.05 + abs(x) * 0.16, 1.12, 0.29, eyes=c, n=8, look=0.0)
    p.wire([(q[0], -math.sqrt(1.46 ** 2 - q[0] ** 2) + 0.02, q[1]) for q in [(-0.88, 1.08), (-0.45, 1.08), (0, 1.08), (0.45, 1.08), (0.88, 1.08), (0.88, 1.64), (0.45, 1.64), (0, 1.64), (-0.45, 1.64), (-0.88, 1.64)]], 0.045, LACQ, PLASTIC, closed=True, k=5)
    return p


def nv_bask_c():
    return _ring(Piece(454), 1.84, tone=0.98)


def nv_bask_lid():
    """Never sits still."""
    p = Piece(455)
    sl = [shade(BAMB, q) for q in (0.98, 1.08, 0.88, 1.04)]
    M.lathe(p, [(1.40, 2.76), (1.52, 2.78, shade(BAMB, 0.8), WOOD), (1.52, 2.94, shade(BAMB, 0.8), WOOD), (1.40, 2.98), (1.05, 3.14), (0.40, 3.26), (0, 3.28)], 22, BAMB, WOOD, 176, 364, stripes=sl, smooth_=False)
    M.lathe(p, [(0.10, 3.24), (0.10, 3.40), (0.25, 3.46), (0.25, 3.58), (0, 3.62)], 10, LACQ, PLASTIC)
    return p


def nv_ladle():
    """Hangs from its hook: 1.5 m, and it knows how to swing."""
    p = Piece(456)
    p.wire([(0.0, 0, 0.0), (0.09, 0, 0.06), (0.10, 0, -0.06), (0.0, 0, -0.16), (0.0, 0, -0.94), (0.0, 0.14, -1.13)], 0.040, CHROME, TIN, k=6)
    p.tube(0.055, 0.42, TEA, 7, mat=WOOD).move(0, 0, -0.62)
    M.lathe(p, [(0.0, -1.42), (0.14, -1.40), (0.26, -1.28), (0.30, -1.10), (0.33, -1.09), (0.26, -1.10, "#8a9098"), (0.0, -1.22)], 14, CHROME, TIN).move(0, -0.16, 0)
    return p


def nv_tongs():
    """Two chopsticks on a ring, for whoever is hungry in traffic."""
    p = Piece(457)
    p.wire([(math.cos(q) * 0.09, 0, -0.09 + math.sin(q) * 0.09) for q in [math.tau * i / 9 for i in range(9)]], 0.025, BRASS, TIN, closed=True, k=4)
    for a, c in ((5, LACQ), (-6, JADE)):
        m = p.mark()
        M.chop(p, (0, 0, -1.35), (0, 0, -0.12), 0.035, 0.055, BAMB, c, 5, tip_at=0.72)
        p.group(m).turn(a, "Y")
    return p


def nv_egg():
    """At the wheel of the teapot. Soft inside, does not talk about it."""
    p = Piece(458)
    spun(p, [(0, -0.05), (0.30, 0.0, "#d9b88e", PAPER), (0.47, 0.20, "#eccfa6", PAPER), (0.53, 0.46, "#f0d8b4", PAPER), (0.50, 0.74, "#f0d8b4", PAPER), (0.40, 0.98, "#f0d8b4", PAPER), (0.0, 1.10, "#f0d8b4", PAPER)], 18)
    face(p, 0.53, 0.62, -0.49, "#2f7bff", size=0.42, look=0.16)
    p.printed("mouth_ooh", 0.14, 0.28, 0.20, -0.50, 0, "#f0d8b4")
    M.lathe(p, [(0.51, 0.76, MILK, KNIT), (0.55, 0.80, MILK, KNIT), (0.54, 0.96), (0.46, 1.14, MILK, KNIT), (0.38, 1.24), (0.22, 1.36), (0.0, 1.40)], 16, "#ef6a55", KNIT, crease=60)
    p.ball(0.15, MILK, 9, 6, KNIT).move(0, 0, 1.48)
    return p


def nv_pot_lid():
    """The lid of the teapot. It rattles, that is its job. Origin: the middle of its rim."""
    p = Piece(459)
    M.lathe(p, [(0.62, -0.06), (0.74, 0.0, COBALT), (0.76, 0.07), (0.62, 0.19), (0.34, 0.31), (0.12, 0.36)], 24, CELA, PLASTIC, crease=50).size(1.5, 1, 1)
    M.lathe(p, [(0.12, 0.34), (0.10, 0.46), (0.22, 0.56), (0.25, 0.70), (0.15, 0.83), (0, 0.86)], 14, COBALT, PLASTIC)
    return p


def nv_tag():
    """Darjeeling, somewhat. A tea-bag label on its string."""
    p = Piece(460)
    p.stick((0, 0, -0.46), (0, 0, 0), 0.014, MILK, 4, KNIT)
    p.sheet([(-0.22, -1.06), (0.22, -1.06), (0.22, -0.60), (0.12, -0.46), (-0.12, -0.46), (-0.22, -0.60)], "#f0b83a", t=0.03, mat=PAPER, bevel=0)
    p.printed("chalk_moon", 0, -0.80, 0.36, -0.02, 0, "#f0b83a")
    return p


def nv_tea():
    """The level of the tea in its window: hangs like a pendulum, so it is always level, and slops when somebody brakes."""
    p = Piece(461)
    o = arc(0.52, 180, 360, 14)
    p.sheet(o, "#b8650f", t=0, mat=PULSE)
    p.band([(-0.52, -0.02), (0.52, -0.02)], 0.05, "#ffc24a", -0.02, False, PULSE)
    for x, z, q in ((-0.2, -0.22, 0.05), (0.18, -0.34, 0.035), (0.05, -0.15, 0.03)):
        p.sheet(circle(q, 7, x, z), "#ffd98a", t=0, mat=PULSE).move(0, -0.03, 0)
    return p


def nv_shroom():
    """Shiitake, long-distance driver. The star on his hat is his own work. Joint at the neck."""
    p = Piece(471)
    spun(p, [(0, -0.10), (0.42, -0.05, "#e9d3ae", PAPER), (0.44, 0.35, "#f3e2c4", PAPER), (0.40, 0.72, "#f3e2c4", PAPER), (0.55, 0.86, "#d9bf98", PAPER), (0.84, 0.90, "#c9a77c", PAPER), (0.88, 1.02, "#7a4a2c", CORK), (0.74, 1.30, "#8a5533", CORK), (0.42, 1.50, "#8a5533", CORK), (0, 1.56, "#8a5533", CORK)], 18)
    m = p.mark()
    p.sheet(star(0.36, 0.15, 6), "#f3e2c4", t=0, mat=PAPER)
    p.group(m).turn(-42, "X").move(-0.10, -0.62, 1.24)
    face(p, 0.44, 0.48, -0.40, "#19a37a", size=0.46, look=0.18, s=-1)
    p.wire([(-0.30, -0.47, 0.17), (-0.18, -0.50, 0.24), (-0.07, -0.51, 0.19), (0.04, -0.50, 0.24), (0.15, -0.46, 0.17)], 0.045, "#7a4a2c", KNIT, k=5)
    return p


def nv_soup():
    """What is in the tanker, seen through its glass: a pendulum, so it stays level and slops. Letters, of course."""
    p = Piece(472)
    r = 0.66
    p.sheet(arc(r, 180, 360, 16), "#e8590c", t=0, mat=PULSE)
    p.band([(-r, -0.03), (r, -0.03)], 0.07, "#ffb03a", -0.02, False, PULSE)
    for c, x, z, a in (("S", -0.36, -0.40, 14), ("O", -0.10, -0.58, -10), ("U", 0.28, -0.46, -20), ("P", 0.06, -0.30, 8)):
        text_(p, c, 0.30, "#fff0c8", 0, 0, 0)
        p.turn(a, "Y").move(x, -0.04, z)
    return p


def nv_bigladle():
    """The ladle on its hook. Two metres of it, no brakes of its own."""
    p = Piece(473)
    p.wire([(0.0, 0, -0.02), (0.16, 0, 0.05), (0.20, 0, -0.12), (0.06, 0, -0.30), (0.0, 0, -0.42), (0.0, 0, -1.50), (0.0, 0.24, -1.82)], 0.070, "#c9cfd6", TIN, k=6)
    p.tube(0.095, 0.62, TEA, 8, mat=WOOD).move(0, 0, -1.08)
    for z in (-0.98, -0.58):
        p.tube(0.105, 0.05, BRASS, 8, mat=TIN, open_=True).move(0, 0, z)
    M.lathe(p, [(0.0, -2.36), (0.24, -2.32), (0.44, -2.14), (0.52, -1.84), (0.57, -1.82), (0.57, -1.78), (0.46, -1.80, "#7d838c"), (0.40, -1.96, "#e8590c", PULSE), (0.0, -1.96)], 18, "#c9cfd6", TIN, crease=44).move(0, -0.30, 0)
    return p


def nv_prawn():
    """Delivers. Joint where he sits; leans into everything."""
    p = Piece(474)
    A, B = "#ff8a6b", "#ffe3cf"
    paint = lambda t, b: (B if b < -0.35 or (int(t * 13) % 3 == 1 and t < 0.72) else (A if int(t * 13) % 3 else "#f2684a"), PLASTIC)
    limb(p, [(0.95, 0, -0.42, 0.10), (0.72, 0, -0.18, 0.20), (0.34, 0, -0.02, 0.32), (0.10, 0, 0.36, 0.40), (0.06, 0, 0.86, 0.42), (-0.10, 0, 1.30, 0.40), (-0.50, 0, 1.56, 0.30), (-0.92, 0, 1.54, 0.14), (-1.14, 0, 1.46, 0.04)], lambda t, b: paint(t, -b), 11, 2)
    for a, l in ((-34, 0.50), (-4, 0.56), (26, 0.48)):                     # the tail, folded under
        p.sheet([(0, -0.08), (l * 0.6, -0.19), (l * 1.1, 0.0), (l * 0.6, 0.19), (0, 0.08)], ("#f2684a", B, "#f2684a")[(a + 34) // 30], t=0.06, mat=PLASTIC, bevel=0.0).turn(a - 30, "Y").move(0.96, -0.30, -0.34)
    # helmet: half an egg shell
    n = 9
    o = [(math.cos(math.tau * i / (2 * n)), math.sin(math.tau * i / (2 * n))) for i in range(2 * n)]
    m = p.mark()
    M.lathe(p, [(0.45, 0.0, "#2fb5a5", PLASTIC), (0.47, 0.10, MILK, PLASTIC), (0.44, 0.28), (0.32, 0.46), (0.12, 0.54), (0, 0.55)], 13, MILK, PLASTIC)
    p.group(m).turn(-20, "Y").move(-0.16, 0, 1.52)
    p.wire([(-0.32, -0.38, 1.60), (-0.34, -0.36, 1.32), (-0.22, -0.20, 1.12)], 0.03, "#2a2636", PLASTIC, k=4)
    face(p, 0.42, 1.42, -0.36, "#2f7bff", size=0.52, look=0.62, s=-1)
    # arms to the bars, legs on the board
    for y in (-0.34, 0.34):
        snake(p, [(-0.06, y * 0.9, 0.92, 0.085), (-0.42, y * 1.25, 0.66, 0.075), (-0.86, y * 1.35, 0.74, 0.06)], A, PLASTIC, 6, 2)
        p.ball(0.12, "#2a2636", 7, 4, KNIT).move(-0.90, y * 1.35, 0.75)
        snake(p, [(0.05, y * 0.7, 0.10, 0.12), (-0.42, y * 0.9, -0.02, 0.10), (-0.56, y * 0.9, -0.52, 0.08)], "#f26f52", PLASTIC, 6, 2)
        p.ball(0.15, NAVY, 7, 4, KNIT, squash=0.6).move(-0.64, y * 0.9, -0.58)
    # collar of the scarf
    p.wire([(0.02 + math.cos(q) * 0.38, math.sin(q) * 0.40, 1.02 + math.cos(q) * 0.13) for q in [math.tau * i / 12 for i in range(12)]], 0.09, "#19a37a", KNIT, closed=True, k=5)
    return p


def nv_scarf():
    """Streams behind when he goes, hangs when he waits. Joint at the neck."""
    p = Piece(475)
    q = curve([(0.0, 0.0), (0.05, -0.42), (-0.06, -0.86), (0.06, -1.36)], 4)
    m = p.mark()
    for i, (a, b) in enumerate(zip(q, q[1:])):
        w0, w1 = 0.13 + 0.045 * i / len(q), 0.13 + 0.045 * (i + 1) / len(q)
        c = ("#19a37a", MILK)[(i // 2) % 2]
        for side in (0, 1):
            v = [p.bm.verts.new(z) for z in ((a[0] - w0, -0.02 * i, a[1]), (a[0] + w0, -0.02 * i, a[1]), (b[0] + w1, -0.02 * (i + 1), b[1]), (b[0] - w1, -0.02 * (i + 1), b[1]))]
            f = p.bm.faces.new(v if side else v[::-1])
            p._paint((f,), c, KNIT, 1.4, "xz")
    for i in range(5):
        x = q[-1][0] - 0.14 + 0.07 * i
        p.stick((x, -0.24, q[-1][1]), (x + 0.01, -0.24, q[-1][1] - 0.16), 0.02, MILK, 4, KNIT)
    return p.group(m)


def nv_feeler():
    """An antenna, longer than its owner. Joint on the brow."""
    p = Piece(476)
    q = curve([(0, 0, 0, 0.030), (0.10, 0, 0.62, 0.026), (0.42, 0, 1.24, 0.020), (0.98, 0, 1.74, 0.012)], 4)
    M.worm(p, [a[:3] for a in q], [a[3] for a in q], "#ff8a6b", PLASTIC, 5)
    p.ball(0.05, "#ffe3cf", 6, 4, PLASTIC).move(0.98, 0, 1.74)
    return p


def nv_bag():
    """Order 99, double knotted. Hangs from its hook."""
    p = Piece(477)
    paint = lambda t, b: (MILK, PLASTIC)
    limb(p, [(0, 0, -0.10, 0.03), (0, 0, -0.26, 0.09), (0, 0, -0.42, 0.24), (0, 0, -0.68, 0.38), (0, 0, -0.98, 0.42), (0, 0, -1.18, 0.34), (0, 0, -1.24, 0.12)], paint, 12, 2)
    for s in (-1, 1):
        p.sheet([(0, 0), (s * 0.26, 0.20), (s * 0.10, 0.24)], MILK, t=0.02, mat=PLASTIC, bevel=0).move(0, -0.02, -0.20)
        p.wire([(s * 0.03, 0, -0.18), (s * 0.13, 0, -0.06), (0.0, 0, 0.02)], 0.022, MILK, PLASTIC, k=4)
    p.printed("smiley", 0, -0.84, 0.46, -0.44, 0, MILK)
    return p


def nv_carton():
    """A takeaway box on springs, chopsticks in, lid never quite shut. Origin: the middle of its foot."""
    p = Piece(478)
    a, b, h, d = 0.50, 0.68, 1.06, 0.52
    paper = "#fbf4e6"
    P = lambda u, v, t: ((a + (b - a) * t) * u, (d + 0.14 * t) * v, h * t)
    for q, c in (((P(-1, -1, 0), P(1, -1, 0), P(1, -1, 1), P(-1, -1, 1)), paper), ((P(1, -1, 0), P(1, 1, 0), P(1, 1, 1), P(1, -1, 1)), shade(paper, 0.82)), ((P(-1, 1, 0), P(-1, -1, 0), P(-1, -1, 1), P(-1, 1, 1)), shade(paper, 0.82))):
        f = p.bm.faces.new([p.bm.verts.new(v) for v in q])
        p._paint((f,), c, PAPER)
    p.band([P(-1, -1, 0)[::2], P(1, -1, 0)[::2], P(1, -1, 1)[::2], P(-1, -1, 1)[::2]], 0.045, "#19a37a", -0.60, True)
    p.warp(lambda x, y, z: (x, -(d + 0.14 * z / h) - 0.02, z))
    m = p.mark()
    M.dumpling(p, 0, 0.50, 0.62, HOT, -0.60, 0.028, 4)
    p.group(m)
    for s, t in ((-1, 34), (1, -46)):                                    # flaps
        m = p.mark()
        p.sheet([(-0.30, 0), (0.30, 0), (0.22, 0.42), (-0.22, 0.42)], paper, t=0.03, mat=PAPER, bevel=0)
        p.group(m).turn(90, "Z").turn(t, "Y").move(s * b * 0.98, 0.0, h)
    p.poly([(-b, -0.64, h), (b, -0.64, h), (b * 0.7, -0.50, h + 0.34), (-b * 0.7, -0.50, h + 0.34)], shade(paper, 0.95), PAPER)
    for x, t in ((0.12, 0.34), (0.30, 0.52)):
        M.chop(p, (x - 0.1, 0.1, 0.8), (x + t, 0.14, 1.92), 0.032, 0.046, BAMB, LACQ, 5, tip_at=0.8)
    p.wire([(-0.62, -0.10, 0.74), (-0.72, -0.10, 1.10), (-0.40, -0.10, 1.42), (0.0, -0.10, 1.50), (0.40, -0.10, 1.42), (0.72, -0.10, 1.10), (0.62, -0.10, 0.74)], 0.022, CHROME, TIN, k=4)
    return p


def nv_garlic():
    """The cook. Garlic, with a paper cake case for a hat and an apron. Joint at his feet."""
    p = Piece(481)
    W, V = "#fbf3e8", "#d9b4c9"
    M.lathe(p, [(0.42, 0.0), (0.66, 0.10), (0.74, 0.46), (0.66, 0.92), (0.50, 1.16), (0.44, 1.26)], 14, W, PAPER, stripes=(W, W, V), smooth_=True)
    M.lathe(p, [(0.40, 1.20), (0.62, 1.34), (0.74, 1.68), (0.68, 2.02), (0.44, 2.28), (0.20, 2.40), (0, 2.42)], 14, W, PAPER, stripes=(W, V, W, W), smooth_=True)
    p.sheet(soften([(-0.52, 0.10), (0.52, 0.10), (0.44, 0.98), (-0.44, 0.98)], 0.12, 2), COBALT, t=0.05, mat=DENIM, bevel=0).move(0, -0.76, 0)
    p.printed("price", 0.0, 0.52, 0.44, -0.79, -8, COBALT)
    p.wire([(math.cos(q) * 0.47, math.sin(q) * 0.47, 1.24) for q in [math.tau * i / 12 for i in range(12)]], 0.085, LACQ, KNIT, closed=True, k=5)
    face(p, 0.70, 1.78, -0.66, "#c9640f", size=0.33, look=0.28, s=-1)
    worm_ = [(-0.56, -0.62, 1.52, 0.02), (-0.38, -0.72, 1.44, 0.075), (-0.18, -0.74, 1.50, 0.07), (0.02, -0.74, 1.44, 0.075), (0.22, -0.66, 1.52, 0.02)]
    snake(p, worm_, SOY, KNIT, 6, 2)
    M.lathe(p, [(0.42, 2.18), (0.46, 2.46), (0.72, 2.66), (0.60, 2.94), (0.28, 3.06), (0, 3.08)], 16, MILK, PAPER, stripes=(MILK, "#ddd0b6"), smooth_=False).turn(5, "Y")
    snake(p, [(0.56, -0.20, 0.92, 0.12), (0.92, -0.34, 0.66, 0.10), (0.70, -0.52, 0.42, 0.09)], W, PAPER, 7, 2)
    return p


def nv_spatula():
    """The cook's right arm, spatula first. Joint at the shoulder, reaching to the left."""
    p = Piece(482)
    snake(p, [(0.06, 0, 0.02, 0.13), (-0.36, -0.04, -0.20, 0.11), (-0.72, -0.06, -0.10, 0.10)], "#fbf3e8", PAPER, 8, 2)
    p.ball(0.15, LACQ, 9, 6, KNIT).move(-0.78, -0.06, -0.08)
    p.stick((-0.55, -0.06, 0.02), (-2.35, -0.06, -0.72), 0.05, TEA, 6, WOOD)
    p.stick((-2.05, -0.06, -0.60), (-2.45, -0.06, -0.76), 0.06, CHROME, 6, TIN)
    m = p.mark()
    p.sheet(soften([(-0.30, 0.0), (0.30, 0.0), (0.26, 0.52), (-0.26, 0.52)], 0.08, 2), "#c9cfd6", t=0.05, mat=TIN, holes=[rect(0.05, 0.30, x, 0.10) for x in (-0.12, 0.0, 0.12)], bevel=0.01)
    p.group(m).turn(-112, "Y").move(-2.40, -0.06, -0.74)
    return p


def nv_pan():
    """Hangs from its hook, hits its neighbour."""
    p = Piece(483)
    p.wire([(0.0, 0, 0.02), (0.07, 0, 0.06), (0.07, 0, -0.06), (0, 0, -0.12), (0, 0, -0.24)], 0.028, CHROME, TIN, k=5)
    p.box(0.12, 0.05, 0.50, TEA, mat=WOOD).move(0, 0, -0.74)
    turned(p, [(0.40, 0.12), (0.46, -0.02, "#4b4852", TIN), (0.42, -0.04, "#7b7884", TIN), (0.36, 0.08, "#33303a", TIN), (0, 0.08, "#3d3a45", TIN)], 18, 0, -1.16)
    return p


def nv_lidpan():
    """The lid that belongs to no pot."""
    p = Piece(484)
    p.wire([(0.0, 0, 0.02), (0.07, 0, 0.06), (0.07, 0, -0.06), (0, 0, -0.12)], 0.028, CHROME, TIN, k=5)
    turned(p, [(0.40, 0.02), (0.42, -0.04, COPPER, TIN), (0.34, -0.08, shade(COPPER, 1.3), TIN), (0.12, -0.14, COPPER, TIN), (0.09, -0.24, SOY, PLASTIC), (0, -0.26, SOY, PLASTIC)], 18, 0, -0.52)
    return p


def nv_flame():
    """One tongue of fire, 1 m. Joint at its foot: it leans with the wind and jumps with the drum."""
    p = Piece(485)
    f = [(-0.30, 0.0), (-0.34, 0.24), (-0.18, 0.46), (-0.22, 0.70), (0.02, 1.06), (0.06, 0.76), (0.22, 0.56), (0.33, 0.28), (0.28, 0.0)]
    p.sheet(smooth(f, 1), EMBER, t=0, mat=PULSE)
    p.sheet(smooth([(a * 0.62, b * 0.72) for a, b in f], 1), "#ffb52e", t=0, mat=PULSE).move(0, -0.03, 0)
    p.sheet(smooth([(a * 0.30, b * 0.42) for a, b in f], 1), "#fff0b8", t=0, mat=PULSE).move(0, -0.06, 0)
    p.halo(0, 0.42, 1.0, EMBER, -0.08, 10, 0.7)
    return p


def nv_fried():
    """Fried rice, the lively part: one toss of it. Thrown and caught by the script of the district. Origin: its middle."""
    p = Piece(486)
    r = p.rng
    for i in range(11):
        c = ("#fff3d0", "#ff8f5a", "#8cc152", "#ffd34a", "#fff3d0", "#e8483a")[i % 6]
        a, q = i * 2.4, 0.10 + 0.055 * i
        p.ball(0.095 + 0.03 * (i % 3), c, 6, 4, PLASTIC, squash=0.8).turn(r.uniform(-40, 40), "Y").move(math.cos(a) * q, 0.12 * math.sin(a * 1.7), math.sin(a) * q * 0.75)
    m = p.mark()                                                         # and one prawn that is nobody we know
    limb(p, [(-0.24, 0, 0.0, 0.05), (-0.12, 0, 0.16, 0.10), (0.08, 0, 0.16, 0.11), (0.20, 0, 0.0, 0.08), (0.18, 0, -0.12, 0.03)], lambda t, b: ("#ff9a7a" if int(t * 9) % 2 else "#ffd9c4", PLASTIC), 7, 2)
    p.group(m).move(0.10, -0.20, 0.10)
    return p


def nv_teabag():
    """Ballast. Darjeeling, first flush. Hangs from the edge of the basket."""
    p = Piece(487)
    p.stick((0, 0, -0.74), (0, 0, 0), 0.018, MILK, 4, KNIT)
    pillow(p, soften([(-0.30, -1.36), (0.30, -1.36), (0.30, -0.78), (0.16, -0.62), (-0.16, -0.62), (-0.30, -0.78)], 0.05, 1), "#e6d2ac", 0.24, 0.12, 2, PAPER)
    p.decal([(-0.22, -1.28), (0.22, -1.28), (0.22, -0.98), (-0.22, -1.04)], "#8a5a34", CORK, y=-0.012)
    return p


def nv_box():
    """What the umbrella delivers. Somebody inside is looking forward to it. Hangs from the handle."""
    p = Piece(488)
    a, b, h, d, z0 = 0.74, 1.02, 1.56, 0.62, -2.62
    paper = "#fbf4e6"
    P = lambda u, v, t: ((a + (b - a) * t) * u, (d + 0.20 * t) * v, z0 + h * t)
    for q, c in (((P(-1, -1, 0), P(1, -1, 0), P(1, -1, 1), P(-1, -1, 1)), paper), ((P(1, -1, 0), P(1, 1, 0), P(1, 1, 1), P(1, -1, 1)), shade(paper, 0.80)), ((P(-1, 1, 0), P(-1, -1, 0), P(-1, -1, 1), P(-1, 1, 1)), shade(paper, 0.80)), ((P(-1, 1, 0), P(1, 1, 0), P(1, -1, 0), P(-1, -1, 0)), shade(paper, 0.55)), ((P(-1, 1, 0.8), P(1, 1, 0.8), P(1, 1, 1), P(-1, 1, 1)), shade(paper, 0.6))):
        f = p.bm.faces.new([p.bm.verts.new(v) for v in q])
        p._paint((f,), c, PAPER)
    m = p.mark()
    p.sheet(circle(0.50, 18), JADE, t=0, mat=PAPER)
    M.dumpling(p, 0, -0.03, 0.66, AMB, -0.05, 0.030, 5)
    p.group(m).turn(7, "X").move(0, -0.76, z0 + 0.74)
    _dumpling(p, -0.36, 0.0, z0 + h - 0.20, 0.44, eyes="#19845f", n=10, look=0.1)
    _dumpling(p, 0.46, 0.08, z0 + h - 0.24, 0.36, eyes="#8a4a1c", n=9, look=0.0)
    p.sheet([(-1.0, 0), (1.0, 0), (0.62, 0.52), (-0.62, 0.52)], shade(paper, 0.92), t=0.03, mat=PAPER, bevel=0).turn(-24, "X").move(0, 0.80, z0 + h)
    p.wire([(-0.98, 0, z0 + h - 0.30), (-1.10, 0, z0 + h + 0.10), (-0.70, 0, z0 + h + 0.72), (0, 0, 0.0), (0.70, 0, z0 + h + 0.72), (1.10, 0, z0 + h + 0.10), (0.98, 0, z0 + h - 0.30)], 0.040, CHROME, TIN, k=5)
    return p


def nv_gondola():
    """Half a steamer under a balloon, two on their honeymoon. Hangs from four strings."""
    p = Piece(489)
    top = -1.95
    m = p.mark()
    M.lathe(p, [(0.84, 0.0), (0.98, 0.10), (0.98, 0.74), (1.06, 0.76, shade(BAMB, 0.8), WOOD), (1.06, 0.92, shade(BAMB, 0.8), WOOD), (0.94, 0.94)], 14, BAMB, WOOD, 174, 366, stripes=[shade(BAMB, q) for q in (0.94, 1.06, 0.84, 1.0)], smooth_=False)
    M.lathe(p, [(1.02, 0.06), (1.05, 0.08), (1.05, 0.24), (1.02, 0.26)], 14, shade(BAMB, 0.75), WOOD, 174, 366)
    p.neon([(math.cos(math.radians(a)) * 1.10, math.sin(math.radians(a)) * 1.10, 0.52) for a in range(196, 345, 24)], MINT, r=0.035, glow=6)
    _dumpling(p, -0.38, 0.05, 0.82, 0.44, eyes="#8a4a1c", n=10, look=0.25)
    M.lathe(p, [(0.30, 1.16), (0.31, 1.24), (0.20, 1.46), (0, 1.54)], 12, LACQ, KNIT).move(-0.38, 0.05, 0.33)
    spun(p, [(0, 0.45), (0.33, 0.55, "#eccfa6", PAPER), (0.38, 0.82, "#f0d8b4", PAPER), (0.34, 1.10, "#f0d8b4", PAPER), (0.18, 1.32, "#f0d8b4", PAPER), (0, 1.38, "#f0d8b4", PAPER)], 12, 0.42, 0.0, 0.20)
    face(p, 0.38, 0.0, 0.0, "#2f7bff", size=0.42, look=-0.1, n=11)
    p.move(0.42, -0.34, 1.20)
    p.group(m).move(0, 0, top - 0.90)
    for x, y, u, v in ((-0.98, -0.2, -1.22, -0.28), (0.98, -0.2, 1.22, -0.28), (-0.82, 0.55, -1.02, 0.62), (0.82, 0.55, 1.02, 0.62)):
        p.stick((x, y, top - 0.06), (u, v, 0.02), 0.025, SOY, 4, KNIT)
    return p


# --- 1: the noodle-cup tuk-tuk ----------------------------------------------------------------------------------------------------
def nv_tuktuk():
    """A noodle cup that got impatient. The peeled lid is the roof, two chopsticks hold it up."""
    p = Piece(420)
    cx, cy, z0, H, r0, r1 = -1.52, 1.42, 1.22, 2.95, 1.08, 1.48
    # frame: a raft of chopsticks, a rail, a leg up to the steering head
    M.raft(p, 4.2, 2.1, 1.22, BAMB, 0.0, 0.40, 0.46, -0.85, 10)
    M.chop(p, (1.34, 0.30, 1.02), (-0.98, 0.30, 1.02), 0.075, 0.095, LACQ, None, 6)
    p.stick((0.9, 1.25, 0.94), (1.78, 1.25, 1.86), 0.13, TIND, 8, TIN)
    # the cup
    q = lambda t: r0 + (r1 - r0) * t
    M.lathe(p, [(r0 - 0.10, 0.0), (r0, 0.03), (q(0.05), 0.15, AQUA, PAPER), (q(0.085), 0.25), (q(0.12), 0.35, LACQ, PAPER), (q(0.14), 0.41), (q(0.90), H * 0.90, AQUA, PAPER), (q(0.93), H * 0.93), (q(0.965), H * 0.965),
                (r1 + 0.05, H * 0.968), (r1 + 0.10, H * 0.985), (r1 + 0.05, H), (r1 - 0.06, H * 0.985), (r1 - 0.14, H - 0.35)], 26, MILK, PAPER, crease=50, scale=1.4).move(cx, cy, z0)
    M.wrapped(p, "noodle", cx, cy, z0 + 1.50, q(0.29), 1.30, -86, r2=q(0.73), n=8, on=MILK, out=0.02)
    p.ball(1.36, "#f1c566", 12, 3, KNIT, z1=0.5, squash=0.34)
    M.soft(p).move(cx, cy, z0 + H - 0.42)
    for i, (x, o, l) in enumerate(((-1.02, 0.10, 0.62), (-0.84, -0.10, 0.95), (-0.70, 0.06, 0.50), (0.30, 0.12, 0.66), (0.46, -0.08, 1.15), (0.62, 0.10, 0.84), (0.98, -0.06, 0.46))):       # it boils over a little
        y = -math.sqrt(max((r1 + 0.06) ** 2 - x * x, 0.05))
        snake(p, [(cx + x * 0.70, cy + y * 0.70, z0 + H - 0.08, 0.05), (cx + x * 0.95, cy + y * 0.94, z0 + H + 0.15, 0.05), (cx + x * 1.02, cy + y * 1.05, z0 + H - 0.10, 0.05), (cx + x + o, cy + y * 1.04, z0 + H - l * 0.62, 0.048), (cx + x + o * 0.2, cy + y * 1.03, z0 + H - l, 0.045)], ("#f7d27c", "#eebf62")[i % 2], PLASTIC, 5, 2)
    # the lid, peeled forward: a roof with a sun visor
    L = curve([(-0.62, 4.14), (0.10, 4.50), (0.95, 4.72), (1.75, 4.72), (2.35, 4.62), (2.72, 4.80)], 3)
    n = len(L) - 1
    W = [1.42 * math.sqrt(max(1.0 - ((i / n - 0.34) / 0.70) ** 2, 0.03)) for i in range(n + 1)]
    flap(p, L, W, cy, MILK, "#c9ccd6", (PAPER, FOIL), 0.34, 6, AQUA, 0.05, alt=AQUA)
    p.wire([(2.66, cy, 4.74), (2.86, cy, 4.90), (3.00, cy, 5.08)], 0.05, LACQ, PAPER, k=5)
    p.ball(0.13, LACQ, 9, 6, PLASTIC).move(3.03, cy, 5.13)
    for y in (0.42, 2.15):
        M.chop(p, (1.98, y, 2.45), (1.22, y - 0.04, 5.22), 0.060, 0.105, BAMB, LACQ, 7, tip_at=0.88)
    M.lash(p, 1.74, 0.42, 3.32, 0.12, 0.16, JADE)
    # seat
    p.box(0.86, 1.4, 0.56, shade(BAMB, 0.62), mat=WOOD).move(0.52, 1.35, 1.22)
    pillow(p, rrect(1.05, 0.30, 0.13, 0.50, 1.76, n=3), WHITE, 1.6, 0.10, 2, TARTAN).move(0, 0.50, 0)
    # the nose: enamel, one lamp, a cat for luck
    c = smooth([(1.24, 1.24), (1.62, 1.24), (1.78, 1.66), (2.50, 1.68), (2.86, 1.86), (2.84, 2.24), (2.54, 2.52), (2.06, 2.66), (1.50, 2.66), (1.32, 2.30)], 1)
    shell(p, c, AQUA, 1.72, 0.24, 0.12, steps=2).move(0, 0.44, 0)
    p.printed("cat", 2.02, 2.12, 0.60, 0.29, 6, AQUA)
    p.wire([(2.62, 0.62, 1.66), (2.96, 0.72, 1.62), (3.02, 1.27, 1.60), (2.96, 1.82, 1.62), (2.62, 1.92, 1.66)], 0.06, CHROME, TIN, k=6)
    headlamp(p, 2.82, 2.06, 0.27, 1, 1.02, long=9.0)
    # bars, mirror
    p.stick((1.72, 1.25, 2.55), (1.44, 1.25, 3.05), 0.06, CHROME, 7, TIN)
    p.wire([(1.50, 0.52, 3.10), (1.42, 0.80, 3.06), (1.44, 1.25, 3.05), (1.42, 1.70, 3.06), (1.50, 1.98, 3.10)], 0.050, "#2a2636", PLASTIC, k=6)
    for y in (0.60, 1.90):
        p.ball(0.16, LEAF, 9, 6, KNIT).move(1.44, y, 3.09)
        snake(p, [(0.86, 1.15 + (y - 1.25) * 0.38, 2.98, 0.07), (1.10, 1.15 + (y - 1.25) * 0.85, 2.78, 0.06), (1.42, y, 3.04, 0.06)], CHILI, PLASTIC, 6, 2)
    p.wire([(1.92, 0.46, 2.55), (2.06, 0.30, 2.92), (2.18, 0.26, 3.06)], 0.030, CHROME, TIN, k=5)
    p.ball(0.20, CHROME, 10, 5, TIN, squash=0.35).turn(-62, "Y").move(2.24, 0.26, 3.20)
    # behind: mudguard, lamp, the straw it smokes through
    fender(p, -1.95, 0.82, 0.96, 2, 178, 0.74, AQUA, 0.10, -0.24, n=12)
    taillamp(p, -3.00, 1.24, 0.13, 0.36, 0.40)
    m = p.mark()
    M.straw(p, 0, 0, 0.0, 2.05, 0.115, LACQ, MILK, 8, 0.24)
    M.worm(p, [(0, 0, 2.05), (-0.01, 0, 2.17), (-0.07, 0, 2.30), (-0.18, 0, 2.41), (-0.32, 0, 2.48)], [0.135, 0.11, 0.135, 0.11, 0.135], MILK, PLASTIC, 8, cols=(LACQ, MILK))
    M.worm(p, [(-0.32, 0, 2.48), (-0.52, 0, 2.55), (-0.70, 0, 2.61)], [0.115] * 3, LACQ, PLASTIC, 8, cols=(MILK, LACQ))
    p.group(m).move(-2.78, 0.50, 1.10)
    p.stick((-2.2, 0.62, 3.9), (-3.28, 0.46, 4.72), 0.045, BAMB, 5, WOOD)
    # light
    p.neon([(cx + math.cos(math.radians(a)) * (r0 + 0.14), cy + math.sin(math.radians(a)) * (r0 + 0.14), z0 + 0.10) for a in range(200, 345, 16)], MINT, r=0.045, glow=6)
    p.neon([(-0.86, 0.74), (1.06, 0.74)], MINT, r=0.05, y=0.42, glow=7)
    return p


# --- 2: the sardine bus -----------------------------------------------------------------------------------------------------------
def nv_bus():
    """The night bus. Standing room only; the lid is rolled back because the night is warm."""
    p = Piece(440)
    x0, x1, D = -5.50, 5.45, 2.85
    YEL = "#f3c548"
    cx = (x0 + x1) / 2
    path = rrect(x1 - x0, D, 1.08, cx, 0.0, n=5)
    ax = (-3.85, -1.95, 3.80)
    r = 0.92
    # the tin: foot, label with its stripes, rolled rim, and the inside of the far wall
    tub(p, path, [(-0.50, 0.80), (-0.07, 0.76), (0.02, 0.81), (0.06, 0.92), (0.02, 1.03), (0.0, 1.06, YEL, PAPER), (0.0, 1.20, COBALT, PAPER), (0.0, 3.06, YEL, PAPER), (0.0, 3.20), (0.0, 3.32), (0.055, 3.39), (0.0, 3.46), (0.0, 3.60), (0.10, 3.63), (0.155, 3.74), (0.10, 3.85), (0.0, 3.87), (-0.07, 3.78), (-0.07, 2.5)], "#c3cad3", TIN, crease=44)
    a = arc(1.13, 0, 90, 5, ax[1], r) + arc(1.13, 90, 180, 5, ax[0], r) + [(ax[0] - 1.13, 0.5), (ax[1] + 1.13, 0.5)]
    pierce(p, a, 1.3)
    pierce(p, arc(1.13, 0, 180, 9, ax[2], r) + [(ax[2] - 1.13, 0.5), (ax[2] + 1.13, 0.5)], 1.3)
    well(p, ax[:2], 1.12, r)
    well(p, ax[2:], 1.12, r)
    for xs in (ax[:2], ax[2:]):
        o = [(xs[0] - 1.16, r - 0.12)] + arc(1.16, 180, 90, 7, xs[0], r) + arc(1.16, 90, 0, 7, xs[-1], r) + [(xs[-1] + 1.16, r - 0.12)]
        p.wire([(q[0], -0.02, q[1]) for q in o], 0.075, YEL, PLASTIC, k=6)
    p.box(10.4, 2.2, 0.16, "#2a2c38", mat=TIN, bottom=True).move(cx, 1.55, 0.78)
    p._quad((x0 + 0.5, 0.15, 2.9), (x1 - x0 - 1.0, 0, 0), (0, D - 0.3, 0), "#1c1f2c", PLASTIC)
    # what it says on the tin
    p.printed("sardines", 1.02, 2.13, 1.46, -0.03, 0, COBALT)
    text_(p, "NIGHT BUS", 0.72, MILK, -2.92, 2.34, -0.04, w=3.30)
    p.decal(rect(3.30, 0.07, -2.92, 2.20), YEL, PAPER, y=-0.025)
    # up the ladder, everybody
    for x in (-1.02, -0.62):
        M.chop(p, (x, -0.10, 0.78), (x, 0.0, 4.06), 0.045, 0.055, BAMB, None, 5)
    for i in range(6):
        p.stick((-1.06, -0.10 + i * 0.016, 1.10 + i * 0.50), (-0.58, -0.10 + i * 0.016, 1.10 + i * 0.50), 0.04, HONEY, 5, WOOD)
    # the lid: what is left of it, and the roll
    rear = [q for q in path if q[0] < -4.35]
    lo, hi = min(rear, key=lambda q: q[1]), max(rear, key=lambda q: q[1])
    plan = [q for q in path if q[0] < -4.35] + []
    plan = sorted(plan, key=lambda q: math.atan2(q[1] - D / 2, q[0] + 4.35))
    ring_ = [(-2.80, 0.02), *[(q[0], q[1]) for q in plan if q[1] < D / 2][::-1], *[(q[0], q[1]) for q in plan if q[1] >= D / 2][::-1], (-2.80, D - 0.02)]
    f = p.bm.faces.new([p.bm.verts.new((q[0], q[1], 3.885)) for q in ring_])
    f.normal_update()
    if f.normal.z < 0:
        f.normal_flip()
    p._paint((f,), "#c3cad3", TIN)
    rc, rx, rz = 0.92, -2.62, 3.885 + 0.92
    N, T = 44, 2.45
    sp = [(rx + math.cos(math.radians(-90 + 360 * T * i / N)) * (rc - 0.62 * i / N), rz + math.sin(math.radians(-90 + 360 * T * i / N)) * (rc - 0.62 * i / N)) for i in range(N + 1)]
    k = int(N / T) + 1
    for i in range(k):
        q0, q1 = sp[i], sp[i + 1]
        f = p._quad((q0[0], 0.10, q0[1]), (q1[0] - q0[0], 0, q1[1] - q0[1]), (0, D - 0.24, 0), (YEL if i % 9 in (0, 1) else "#c3cad3"), TIN)
        f.normal_update()
        if f.normal.dot(Vector((q0[0] - rx, 0, q0[1] - rz))) < 0:
            f.normal_flip()
        f.smooth = True
    p.sheet(circle(rc - 0.03, 26, rx, rz), "#20222e", t=0, mat=PLASTIC).move(0, 0.18, 0)
    p.band(sp, 0.095, "#eef1f4", 0.09, closed=False, mat=TIN)
    # the bridge: a tuna tin on four legs, the number on top
    bx = 4.05
    for x, y in ((bx - 0.82, 0.28), (bx + 0.92, 0.45), (bx - 0.82, 2.45), (bx + 0.92, 2.3)):
        p.stick((x + 0.03, y, 2.9), (x - 0.06, y + (0.12 if y < 1 else -0.12), 5.42), 0.055, CHROME, 6, TIN)
    M.lathe(p, [(1.20, 0.0), (1.30, 0.02), (1.30, 0.09), (1.22, 0.12, COBALT, PAPER), (1.22, 0.36), (1.30, 0.39), (1.30, 0.46), (1.14, 0.44), (0.0, 0.44)], 22, "#c3cad3", TIN, crease=44).size(1.0, 0.98, 1).move(bx, 1.42, 5.38)
    m = p.mark()
    p.sheet(rrect(1.86, 0.60, 0.12, 0, 0, n=3), "#1a1c28", t=0.14, mat=PLASTIC, bevel=0.03)
    tubes(p, "9 MOON", 0.34, 0.02, 0.30, -0.08, AMB, 0.028, 1.62, 4.5)
    p.group(m).move(bx, 0.55, 5.94)
    for x in (bx - 0.6, bx + 0.6):
        p.stick((x, 0.65, 5.80), (x, 0.65, 6.0), 0.04, TIND, 5, TIN)
    p.wire([(rx + 0.2, 0.75, rz + 0.86), (rx + 0.75, 0.75, 5.62), (bx - 1.0, 0.75, 5.62)], 0.042, CHROME, TIN, k=6)
    p.stick((1.95, 0.75, 2.9), (1.95, 0.75, 5.62), 0.042, CHROME, 6, TIN)
    # nose and tail
    steering(p, 4.72, 4.36, 1, 0.95)
    headlamp(p, 5.50, 1.92, 0.33, 1, 0.48, long=10.5)
    p.neon([(5.43, 1.30), (5.50, 1.42), (5.43, 1.54)], CYAN, r=0.045, y=0.75, glow=6)
    bumper(p, 5.72, 1.00, 2.3, 0.16, y=0.25)
    bumper(p, -5.66, 1.00, 2.3, 0.14, y=0.25, s=-1)
    taillamp(p, -5.40, 1.66, 0.16, 0.46, 0.48)
    p.wire([(5.05, 0.32, 3.80), (5.42, 0.10, 4.05), (5.63, 0.03, 4.46)], 0.035, CHROME, TIN, k=5)
    p.ball(0.23, CHROME, 10, 5, TIN, squash=0.32).turn(68, "Y").move(5.66, 0.02, 4.58)
    for i in range(4):
        p.box(0.08, 1.15, 0.09, CHROME, mat=TIN, bottom=True).move(5.48, 1.42, 1.36 + 0.18 * i)
    lens(p, 5.50, 1.92, 0.30, 1, 2.26)
    p.neon([(-4.45, 3.33), (4.42, 3.33)], CYAN, r=0.040, y=-0.09, glow=6)
    underglow(p, -0.6, 2.5, CYAN, 0.72, 0.5)
    return p


# --- 3: the dumpling steamer --------------------------------------------------------------------------------------------------------
def nv_steamer():
    """A rice cooker with a flat bed. Three baskets high, which nobody would sign for."""
    p = Piece(470)
    r, ax = 0.95, (-2.45, 2.55)
    J, JD = "#23977a", "#15614f"
    # frame, bed of chopsticks, lockers
    floor_(p, -3.9, 3.9, 1.02, 0.34, 2.1, y=0.50, color=TEA)
    leaf(p, ax[0], 0.98)
    leaf(p, ax[1], 0.98)
    M.raft(p, 5.25, 2.5, 2.42, BAMB, 0.0, 0.42, 0.22, -1.42, 12)
    M.chop(p, (-4.12, 0.16, 2.00), (1.22, 0.16, 2.00), 0.07, 0.085, LACQ, None, 6)
    p.box(5.1, 1.9, 0.72, "#1d1722", mat=TIN).move(-1.42, 1.55, 1.34)
    pillow(p, rrect(1.50, 0.78, 0.14, 0.02, 1.24, n=3), J, 0.5, 0.08, 2, PLASTIC).move(0, 0.24, 0)
    p.box(0.28, 0.08, 0.09, CHROME, mat=TIN, bottom=True).move(0.02, 0.18, 1.66)
    p.printed("green_dot", 0.02, 1.46, 0.28, 0.215, 0, J)
    M.lathe(p, [(0.0, -0.72), (0.30, -0.70), (0.38, -0.58), (0.38, 0.40), (0.30, 0.52), (0.12, 0.56), (0.12, 0.70), (0.0, 0.70)], 14, "#e9b93b", PLASTIC, crease=50).turn(90, "Y").move(-1.12 - 0.30, 0.55, 1.62)
    for x in (-1.72, -1.08):
        p.tube(0.40, 0.09, SOY, 14, mat=TIN, open_=True, axis="X").move(x, 0.55, 1.62)
    # burner, pan with boiling water
    sx, sy = -1.62, 1.46
    M.lathe(p, [(1.30, 2.42), (1.34, 2.50), (1.10, 2.56), (0, 2.56)], 20, "#2c2a33", TIN, 174, 366).move(sx, sy, 0)
    p.neon([(sx + math.cos(math.radians(a)) * 1.16, sy + math.sin(math.radians(a)) * 1.16, 2.63) for a in range(188, 355, 12)], "#4fb6ff", r=0.055, glow=6)
    M.lathe(p, [(0.0, 2.72), (1.30, 2.72), (1.46, 2.80), (1.52, 3.10), (1.60, 3.12), (1.60, 3.20), (1.44, 3.20), (1.40, 3.05), (0, 3.05)], 21, "#b9bfc8", TIN, 174, 366, crease=44).move(sx, sy, 0)
    for s in (-1, 1):
        p.wire([(sx + s * 1.50, sy - 0.62, 3.00), (sx + s * 1.80, sy - 0.66, 3.02), (sx + s * 1.80, sy - 0.20, 3.02), (sx + s * 1.52, sy - 0.16, 3.00)], 0.055, CHROME, TIN, k=6)
    # stakes and a rope, for the look of it
    for x, d in ((-3.72, -0.22), (0.78, 0.16)):
        for y in (0.30, 2.62):
            M.chop(p, (x, y, 2.3), (x + d, y, 6.0), 0.075, 0.105, BAMB, LACQ if y < 1 else JADE, 6, tip_at=0.88)
        M.lash(p, x + d * 0.24, 0.30, 3.18, 0.14, 0.18, JADE)
    p.cable((-3.90, 0.22, 5.45), (0.92, 0.22, 5.45), 0.42, 0.036, MILK, 9, KNIT)
    # the cab: rounded like a rice cooker, lid for a roof
    x = ax[1]
    cab = arch(x, r, 1.18, 0.86) + soften([(3.98, 0.86), (4.18, 1.20), (4.22, 2.28), (4.04, 3.34), (3.86, 3.62), (1.42, 3.62), (1.30, 3.40), (1.30, 0.86)], 0.34, 4)[4:-3] + [(1.30, 0.86)]
    w1 = soften([(1.72, 2.28), (3.78, 2.24), (3.60, 3.36), (1.72, 3.40)], 0.16, 2)
    pillow(p, cab, J, 2.56, 0.30, 3, PLASTIC, holes=[w1], hole_deep=0.20, hole_col=JD).move(0, 0.05, 0)
    pillow(p, soften([(1.24, 3.58), (3.98, 3.58), (3.86, 3.96), (3.40, 4.14), (1.72, 4.14), (1.28, 3.98)], 0.16, 2), MILK, 2.62, 0.15, 2, PLASTIC).move(0, 0.02, 0)
    p.tube(0.17, 0.12, CHROME, 12, r2=0.12, mat=TIN).move(3.05, 1.35, 4.12)
    p.wire([(1.50, 0.42, 3.90), (1.50, 0.42, 4.34), (1.86, 0.42, 4.42), (2.50, 0.42, 4.42), (2.72, 0.42, 4.34), (2.72, 0.42, 4.02)], 0.075, "#2a2636", PLASTIC, k=6)
    inside(p, offset(w1, 0.10), "#2c1a22", 1.7)
    p.sheet(offset(w1, -0.14), "#a86a3c", t=0, mat=PAPER).move(0.10, 1.66, 0.04)
    steering(p, 3.28, 2.62, 1, 0.80)
    groove(p, soften([(1.60, 1.02), (1.60, 2.14), (1.66, 3.50), (3.64, 3.46), (3.84, 2.10), (3.86, 1.70)], 0.1, 1)[1:-1], 0.03, 0.045)
    p.sheet(rrect(1.36, 0.30, 0.14, 2.56, 3.69, n=3), "#2a2636", t=0.05, mat=PLASTIC, bevel=0.02).move(0, -0.02, 0)               # cook, keep warm
    for q, c in ((-0.50, HOT), (0.50, AMB)):
        turned(p, [(0.09, 0.0), (0.075, -0.05, c, NEON), (0, -0.07, c, NEON)], 8, 2.56 + q, 3.84, -0.03)
        p.halo(2.56 + q, 3.84, 0.30, c, -0.12, 10, 0.9)
    text_(p, "COOK", 0.20, MILK, 2.56, 3.77, -0.04, w=0.62)
    fender(p, x, r, 1.13, 0, 180, 0.72, MILK, 0.11, -0.24)
    fender(p, ax[0], r, 1.08, 4, 176, 0.72, MILK, 0.10, -0.24)
    headlamp(p, 4.16, 1.62, 0.30, 1, 0.20, shell=MILK, mat=PLASTIC, long=10.0)
    lens(p, 4.18, 1.62, 0.28, 1, 2.22, MILK, PLASTIC)
    nose(p, (4.24, 2.34), (4.09, 3.30), 1, 0.46, 2.22, bars=[(4.24, 1.36 + 0.17 * i, 0.90) for i in range(4)])
    bumper(p, 4.40, 0.98, 2.3, 0.15, y=0.25)
    bumper(p, -4.10, 1.16, 2.3, 0.13, y=0.25, s=-1)
    taillamp(p, -4.05, 1.62, 0.14, 0.42, 0.42)
    pipe(p, [(1.06, 1.20), (1.12, 1.40), (1.12, 4.55)], 0.085, y=0.24)
    p.wire([(-3.80, 0.28, 3.75), (-3.90, 0.12, 3.77), (-4.18, 0.10, 3.82), (-4.24, 0.10, 3.70)], 0.035, CHROME, TIN, k=5)
    p.neon([(-3.95, 1.98), (1.10, 1.98)], MINT, r=0.040, y=0.0, glow=6)
    underglow(p, -1.2, 1.2, MINT, 0.92, 0.45, 0.055)
    return p


# --- 4: the teapot ----------------------------------------------------------------------------------------------------------------------
def nv_teapot():
    """Goes from hot to very hot in nine seconds. Knitted by an aunt."""
    p = Piece(480)
    cx, cy, k = -0.10, 1.42, 1.50
    r, ax = 0.86, 1.95
    # saucer for a floor
    path = [(cx + math.cos(math.tau * i / 26) * 2.05, cy + math.sin(math.tau * i / 26) * 1.22) for i in range(26)]
    tub(p, path, [(-0.5, 0.62), (0.0, 0.66), (0.16, 0.78), (0.20, 0.90, COBALT, PLASTIC), (0.20, 0.97), (0.10, 0.99), (-0.6, 0.90)], CELA, PLASTIC, crease=50)
    # the pot, its glaze and its cosy, with two windows cut through both
    w1, w2 = circle(0.81, 12, 0.58, 2.36), circle(0.58, 11, -1.16, 2.28)
    pot = [(0.80, 0.92), (0.84, 1.02), (0.76, 1.10), (1.04, 1.30), (1.28, 1.62), (1.40, 2.05), (1.41, 2.45), (1.30, 2.88), (1.08, 3.24), (0.86, 3.44), (0.76, 3.48), (0.76, 3.60), (0.66, 3.62), (0.60, 3.44)]
    M.lathe(p, pot, 26, CELA, PLASTIC, crease=50).size(k, 1, 1).move(cx, cy, 0)
    pierce(p, w1, 1.3)
    pierce(p, w2, 1.3)
    A, B, C = MILK, NAVY, "#ef6a55"
    cosy = [(1.46, 1.98, A, KNIT), (1.49, 2.12, B, KNIT), (1.495, 2.30, A, KNIT), (1.49, 2.52, C, KNIT), (1.44, 2.74, A, KNIT), (1.36, 2.94, B, KNIT), (1.25, 3.12, A, KNIT), (1.10, 3.32, C, KNIT), (0.95, 3.46, A, KNIT), (0.80, 3.53)]
    M.lathe(p, cosy, 26, A, KNIT, crease=70, scale=1.1).size(k, 1, 1).move(cx, cy, 0)
    pierce(p, w1, 1.3)
    pierce(p, w2, 1.3)
    e = lambda q, z, n=26, a0=176, a1=364: [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * q * k, cy + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * q, z) for i in range(n + 1)]
    hem, rims = [], [(0.58, 2.36, 0.86), (-1.16, 2.28, 0.62)]
    for q in e(1.47, 1.98, 40) + [None]:                               # the hem stops at the windows
        if q and all(math.hypot(q[0] - a, q[2] - b) > c for a, b, c in rims):
            hem.append(q)
        else:
            if len(hem) > 1:
                p.wire(hem, 0.095, A, KNIT, k=5)
            hem = []
    p.wire(e(0.84, 3.54, 16), 0.075, C, KNIT, k=6)
    p.neon(e(1.10, 1.24, 22, 200, 340), CYAN, r=0.045, glow=6)
    port(p, 0.58, 2.36, 0.74, -0.06, BRASS, 0.13, deep=0.50)
    port(p, -1.16, 2.28, 0.52, -0.03, BRASS, 0.11, deep=0.34, n=18)
    p.sheet(circle(0.56, 18, -1.16, 2.28), "#2a1608", t=0, mat=PLASTIC).move(0, 0.42, 0)
    p.sheet(circle(1.05, 18, 0.58, 2.36), "#1c1626", t=0, mat=PLASTIC).move(0, 1.9, 0)
    p.box(0.62, 1.1, 0.16, C, mat=KNIT).move(0.40, 1.05, 1.62)
    steering(p, 1.16, 2.16, 1, 0.72)
    # spout, handle
    limb(p, [(1.50, cy, 1.62, 0.58), (2.10, cy, 1.80, 0.46), (2.56, cy, 2.36, 0.34), (2.86, cy, 3.02, 0.27), (3.28, cy, 3.46, 0.235), (3.50, cy, 3.58, 0.25)], lambda t, b: (CELA, PLASTIC) if t < 0.86 else (COBALT, PLASTIC), 12, 3)
    m = p.mark()
    spun(p, [(0.30, -0.10), (0.31, 0.0, COBALT, PLASTIC), (0.22, 0.02, shade(COBALT, 1.3), PLASTIC), (0.20, -0.06, "#141020", PLASTIC), (0, -0.06, "#141020", PLASTIC)], 14)
    p.group(m).turn(61, "Y").move(3.53, cy, 3.60)
    limb(p, [(-1.90, cy, 3.02, 0.15), (-2.62, cy, 3.44, 0.17), (-3.24, cy, 3.10, 0.18), (-3.34, cy, 2.42, 0.18), (-2.86, cy, 1.82, 0.16), (-2.00, cy, 1.56, 0.14)], lambda t, b: (BAMB if int(t * 26) % 2 else shade(BAMB, 0.8), KNIT) if 0.14 < t < 0.86 else (COBALT, PLASTIC), 8, 4)
    # mudguards like half saucers, a stirrer to step on
    for x, a0, a1 in ((-ax, 2, 172), (ax, 8, 178)):
        fender(p, x, r, 1.04, a0, a1, 1.0, CELA, 0.12, -0.26)
        p.wire([(q[0], -0.27, q[1]) for q in arc(1.18, a0, a1, 14, x, r)], 0.045, COBALT, PLASTIC, k=5)
    p.sheet(rrect(1.90, 0.26, 0.12, 0, 0.66, n=3), BAMB, t=0.62, mat=WOOD, bevel=0.05).move(0, -0.14, 0)
    p.stick((2.52, 0.06, 1.66), (2.70, 0.06, 1.98), 0.06, CHROME, 7, TIN)
    headlamp(p, 2.86, 2.06, 0.31, 1, -0.24, long=9.5)
    p.stick((1.95, 1.80, 1.46), (2.72, 2.70, 1.98), 0.06, CHROME, 6, TIN)
    lens(p, 2.88, 2.06, 0.29, 1, 2.74)
    bumper(p, 3.24, 0.86, 2.2, 0.13, y=0.3)
    bumper(p, -3.20, 0.86, 2.2, 0.12, y=0.3, s=-1)
    for s in (-1, 1):
        p.box(1.30, 0.20, 0.10, TIND, mat=TIN, bottom=True).move(s * 2.24, 0.88, 0.81)
    taillamp(p, -2.98, 1.34, 0.12, 0.34, -0.06)
    return p


# --- 5: the soup tanker (to the left) ------------------------------------------------------------------------------------------------------
def nv_tanker():
    """Four thousand litres of number nine. The cab is a mug that was in the way."""
    p = Piece(500)
    r, ax = 0.92, (-3.55, 1.95, 3.85)
    yc, zc, R = 1.42, 2.94, 1.38
    for y in (0.52, 2.10):
        p.box(9.7, 0.16, 0.34, "#3a3a4c", mat=TIN, bottom=True).move(0.25, y, 1.00)
    for x in (-0.95, 1.15, 3.1, 4.75):                                    # cradles
        p.sheet([(x - 0.16, 1.30), (x + 0.16, 1.30), (x + 0.16, 1.92), (x - 0.16, 1.92)], TEA, t=1.7, mat=WOOD, bevel=0.03).move(0, 0.54, 0)
    # the can, its label, the window in its side
    K = [(0.0, -1.36), (1.02, -1.36), (1.10, -1.44), (1.25, -1.38), (1.36, -1.50), (1.47, -1.46), (1.47, -1.32), (1.38, -1.24), (1.38, -1.10), (1.33, -0.98), (1.38, -0.86), (1.40, -0.80, MILK, PAPER), (1.40, -0.62, "#e9b93b", PAPER), (1.40, -0.54, PETROL, PAPER),
         (1.40, 4.22, "#e9b93b", PAPER), (1.40, 4.30, MILK, PAPER), (1.40, 4.48), (1.38, 4.54), (1.33, 4.66), (1.38, 4.78), (1.38, 4.92), (1.47, 5.00), (1.47, 5.14), (1.36, 5.18), (1.25, 5.06), (1.10, 5.12), (1.02, 5.04), (0.0, 5.04)]
    M.lathe(p, K, 22, "#c3cad3", TIN, crease=44).turn(90, "Y").move(0, yc, zc)
    gx, gz = 2.72, 2.90
    pierce(p, circle(0.77, 12, gx, gz), 1.3)
    port(p, gx, gz, 0.70, -0.06, BRASS, 0.13, deep=0.52)
    p.sheet(circle(0.76, 18, gx, gz), "#24100c", t=0, mat=PLASTIC).move(0, 0.58, 0)
    p.neon(circle(0.865, 18, gx, gz), AMB, r=0.040, y=-0.09, closed=True, glow=6)
    bent_print(p, "soup", 0.52, yc, zc + 0.02, 1.40, 2.10, 8, on="#f6ecd6")
    p.sheet(rrect(0.56, 0.66, 0.08, 3.93, 2.60, n=2), MILK, t=0, mat=PAPER).move(0, -0.015, 0)
    p.printed("this_way_up", 3.93, 2.93, 0.54, -0.035, -90, MILK)
    p.wire([(5.16, yc - 0.18 + math.cos(q) * 0.30, zc - 0.42 + math.sin(q) * 0.52) for q in [math.tau * i / 12 for i in range(12)]], 0.075, "#eef1f4", TIN, closed=True, k=4)      # nobody has pulled it yet
    p.box(0.10, 0.34, 0.34, "#c3cad3", mat=TIN).move(5.10, yc - 0.18, zc + 0.02)
    # on top: a hatch, a rail, a whistle
    M.lathe(p, [(0.48, 0.0), (0.52, 0.10), (0.44, 0.22), (0.36, 0.26), (0.0, 0.34)], 16, "#c3cad3", TIN).move(0.10, yc, 4.24)
    p.wire([(0.10 + math.cos(q) * 0.24, yc + math.sin(q) * 0.24, 4.72) for q in [math.tau * i / 10 for i in range(10)]], 0.035, LACQ, PLASTIC, closed=True, k=4)
    p.stick((0.10, yc, 4.5), (0.10, yc, 4.74), 0.045, TIND, 6, TIN)
    p.stick((-0.14, yc, 4.72), (0.34, yc, 4.72), 0.022, LACQ, 4, PLASTIC)
    M.lathe(p, [(0.17, 0.0), (0.17, 0.52), (0.26, 0.58), (0.26, 0.64), (0.10, 0.78), (0, 0.80)], 12, BRASS, TIN, crease=40).move(1.32, 1.2, 4.22)
    p.wire([(-0.85, 0.80, 4.16), (-0.80, 0.80, 4.62), (3.55, 0.80, 4.62), (3.62, 0.80, 4.16)], 0.040, CHROME, TIN, k=6)
    for x in (0.62, 2.10):
        p.stick((x, 0.80, 4.16), (x, 0.80, 4.62), 0.032, CHROME, 5, TIN)
    # the crane, once a coat hook
    p.wire([(4.35, yc - 0.1, 4.10), (4.42, yc - 0.1, 4.72), (4.80, yc - 0.1, 5.22), (5.50, yc - 0.1, 5.42), (6.10, yc - 0.1, 5.36), (6.30, yc - 0.1, 5.10), (6.12, yc - 0.1, 4.94)], 0.095, "#e9b93b", PLASTIC, k=6)
    p.box(0.52, 0.5, 0.10, TIND, mat=TIN).move(4.36, yc - 0.1, 4.28)
    p.wire([(4.44, yc - 0.1, 4.60), (5.05, yc - 0.1, 5.02), (5.40, yc - 0.1, 5.38)], 0.045, "#e9b93b", PLASTIC, k=6)
    # under it: bowls for afterwards, the hose, the tap
    p.box(1.30, 0.9, 0.08, HONEY, mat=WOOD, bottom=True).move(-0.75, 0.42, 1.06)
    for i in range(3):
        M.bowl(p, -1.08, 0.38, 1.12 + i * 0.13, 0.34, (MILK, "#2fb5a5", MILK)[i], SOY, 8)
    for q in (0.0, 0.10):
        p.wire([(-0.30 + math.cos(a) * 0.27, 0.10 + q, 1.42 + math.sin(a) * 0.27) for a in [math.tau * i / 10 for i in range(10)]], 0.055, LACQ, PLASTIC, closed=True, k=5)
    p.wire([(0.55, 0.82, 1.80), (0.55, 0.62, 1.58), (0.55, 0.20, 1.52), (0.55, 0.06, 1.42), (0.55, 0.05, 1.24)], 0.065, BRASS, TIN, k=6)
    p.stick((0.40, 0.16, 1.64), (0.70, 0.16, 1.64), 0.04, BRASS, 6, TIN)
    # the cab
    cx = -3.60
    M.lathe(p, [(1.30, 1.10, COBALT), (1.40, 1.12, COBALT), (1.43, 1.20, COBALT), (1.37, 1.29), (1.32, 1.34), (1.30, 2.4), (1.29, 3.46), (1.24, 3.74), (1.12, 3.96), (0.94, 4.06, COBALT), (0.80, 4.04), (0, 4.04)], 24, MILK, PLASTIC, crease=50).move(cx, yc, 0)
    pierce(p, arc(1.14, 0, 180, 9, ax[0], r) + [(ax[0] - 1.14, 0.5), (ax[0] + 1.14, 0.5)], 1.42)
    w = soften([(-4.62, 2.36), (-2.80, 2.36), (-2.80, 3.58), (-4.46, 3.58)], 0.20, 3)
    pierce(p, w, 1.42)
    on = lambda x, q=0.02: yc - math.sqrt(max(1.30 ** 2 - (x - cx) ** 2, 0.01)) - q
    p.wire([(a, on(a), b) for a, b in w], 0.060, COBALT, PLASTIC, closed=True, k=6)
    p.box(2.3, 0.1, 1.5, "#241a22", mat=PAPER).move(cx, 2.05, 2.2)
    p.sheet(rect(1.7, 0.9, cx, 2.5), "#7a5236", t=0, mat=PAPER).move(0, 1.95, 0)
    steering(p, -4.36, 2.44, -1, 1.05)
    well(p, ax[:1], 1.12, r, 0.92, 0.9)
    limb(p, [(-2.36, yc, 3.52, 0.12), (-1.98, yc, 3.52, 0.14), (-1.72, yc, 3.16, 0.15), (-1.76, yc, 2.62, 0.14), (-2.34, yc, 2.28, 0.12)], lambda t, b: (MILK, PLASTIC), 7, 3)
    # bonnet: a small tin, a grater for a grille
    M.lathe(p, [(0.0, -0.78), (0.52, -0.78), (0.60, -0.84), (0.70, -0.80), (0.70, -0.70), (0.64, -0.64, COBALT, PAPER), (0.64, 0.0)], 22, "#c3cad3", TIN, crease=44).turn(90, "Y").move(-4.62, yc, 1.78)
    m = p.mark()
    p.sheet(rrect(0.86, 0.62, 0.1, 0, -0.31, n=2), "#dfe3e8", t=0.04, mat=TIN, holes=[circle(0.075, 5, -0.27 + 0.18 * i, -0.17 + 0.17 * j) for i in range(4) for j in range(3)], bevel=0.0)
    p.group(m).turn(-90, "Z").move(-5.47, yc, 1.78)
    headlamp(p, -5.28, 2.36, 0.27, -1, 0.42, long=9.5)
    p.stick((-5.16, 2.18, 1.9), (-5.16, 2.18, 2.3), 0.045, CHROME, 6, TIN)
    lens(p, -5.30, 2.36, 0.25, -1, 2.18)
    p.stick((-5.16, 0.66, 1.9), (-5.16, 0.66, 2.3), 0.045, CHROME, 6, TIN)
    fender(p, ax[0], r, 1.10, 2, 178, 0.80, COBALT, 0.11, -0.25)
    for x in ax[1:]:
        fender(p, x, r, 1.03, 16, 164, 0.60, MILK, 0.09, -0.24)
    bumper(p, -5.52, 0.96, 2.2, 0.15, y=0.3, s=-1)
    bumper(p, 5.34, 1.06, 2.2, 0.13, y=0.3)
    taillamp(p, 5.32, 1.44, 0.15, 0.42, 0.42)
    p.box(0.36, 0.14, 0.16, TIND, mat=TIN, bottom=True).move(5.22, 0.50, 1.27)
    underglow(p, -2.2, 0.75, AMB, 0.82, 0.45, 0.055)
    return p


# --- 6: the scooter (to the left) -------------------------------------------------------------------------------------------------------------
def nv_scooter():
    """A porcelain soup spoon with two wheels under it. The saddle is a bun. Do not eat the saddle."""
    p = Piece(510)
    yc, r = 0.80, 0.72
    rows = curve([(-0.92, 3.00, 0.20, 0.02), (-1.04, 2.74, 0.32, 0.03), (-1.15, 2.20, 0.38, 0.05), (-1.10, 1.62, 0.40, 0.08), (-0.82, 1.20, 0.42, 0.10), (-0.28, 1.00, 0.46, 0.14), (0.30, 0.94, 0.58, 0.40), (0.92, 1.00, 0.66, 0.72), (1.54, 1.22, 0.62, 0.70), (2.02, 1.62, 0.44, 0.44), (2.24, 1.98, 0.20, 0.10)], 3)
    nv = 8
    nor = []
    for i in range(len(rows)):
        a, b = rows[max(i - 1, 0)], rows[min(i + 1, len(rows) - 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        nor.append(Vector((-d.y, d.x)))
    at = lambda i, v, low=0.0: Vector((rows[i][0] + nor[i].x * (rows[i][3] * abs(v) ** 2.2 - low), yc + v * (rows[i][2] - low * 0.5), rows[i][1] + nor[i].y * (rows[i][3] * abs(v) ** 2.2 - low)))
    m = p.mark()
    s_ = 1.0 / METRES[PLASTIC]
    for low, flip in ((0.0, False), (0.085, True)):
        V = [[p.bm.verts.new(at(i, j / nv * 2 - 1, low)) for j in range(nv + 1)] for i in range(len(rows))]
        for i in range(len(rows) - 1):
            for j in range(nv):
                q = (V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1])
                f = p.bm.faces.new(q[::-1] if flip else q)
                f.smooth = True
                f[p.edge] = 0
                c = lin(MILK if j != 0 else ("#dfe6f2" if flip else MILK))
                for l in f.loops:
                    l[p.col] = (c[0], c[1], c[2], PLASTIC / 32.0)
                    l[p.uv].uv = (l.vert.co.x * s_, l.vert.co.z * s_)
    for v in (-1, 1):
        p.wire([tuple(at(i, v, 0.04)) for i in range(len(rows))], 0.058, COBALT, PLASTIC, k=6)
    p.group(m)
    # the willow pattern, more or less
    p.printed("flower_c", 1.10, 1.44, 0.44, 0.12, 10, MILK)
    for x, z, a in ((0.68, 1.34, 200), (1.52, 1.62, 20), (0.92, 1.18, 230)):
        for s in (-1, 1):
            p.sheet(shift([(0, 0), (0.12, 0.05), (0.20, 0.0), (0.12, -0.05)], x, z, 1, a + s * 32), COBALT, t=0, mat=PAPER).move(0, 0.13, 0)
    # saddle
    M.lathe(p, [(0.38, 0.0), (0.54, 0.14), (0.52, 0.36), (0.34, 0.56), (0.12, 0.62), (0, 0.60)], 14, "#fbf0dc", PAPER, stripes=("#fbf0dc", "#e8d6b8"), smooth_=False).size(1.12, 0.95, 1).move(0.42, yc, 1.12)
    # column, bars, lamp
    p.stick((-1.44, yc, 1.66), (-0.84, yc, 2.86), 0.070, CHROME, 8, TIN)
    p.wire([(-0.66, yc - 0.62, 2.62), (-0.80, yc - 0.48, 2.72), (-0.84, yc, 2.84), (-0.80, yc + 0.48, 2.72), (-0.66, yc + 0.62, 2.62)], 0.045, CHROME, TIN, k=6)
    headlamp(p, -1.32, 2.62, 0.25, -1, 0.56, shell="#2fb5a5", mat=PLASTIC, long=9.0)
    p.wire([(-0.86, yc - 0.40, 2.74), (-0.98, yc - 0.56, 3.02), (-1.00, yc - 0.60, 3.16)], 0.026, CHROME, TIN, k=5)
    p.ball(0.15, CHROME, 9, 5, TIN, squash=0.35).turn(70, "Y").move(-1.00, yc - 0.60, 3.26)
    # engine, rack
    M.lathe(p, [(0.0, -0.30), (0.26, -0.28), (0.30, -0.20), (0.30, 0.20), (0.26, 0.28), (0, 0.30)], 14, "#c3cad3", TIN).turn(90, "X").move(0.98, yc, 0.86)
    pipe(p, [(0.72, 0.80), (1.10, 0.46), (1.86, 0.48), (2.30, 0.60)], 0.075, y=0.36)
    p.tube(0.12, 0.70, "#b9bfc8", 10, mat=TIN, axis="X").move(1.24, 0.36, 0.48)
    for y in (yc - 0.34, yc + 0.34):
        p.stick((0.55, y, 0.94), (1.42, y, 0.72), 0.055, CHROME, 6, TIN)
    turned(p, [(0.15, 0.04), (0.15, -0.05, TIND, TIN), (0, -0.09, CHROME, TIN)], 9, 1.42, 0.72, yc - 0.36)
    p.wire([(0.98, yc - 0.42, 1.70), (1.02, yc - 0.42, 1.92), (2.20, yc - 0.42, 1.94), (2.62, yc - 0.06, 1.98), (2.20, yc + 0.42, 1.94), (1.02, yc + 0.42, 1.92), (0.98, yc + 0.42, 1.70)], 0.042, CHROME, TIN, k=6)
    p.stick((1.96, yc - 0.40, 1.94), (1.98, yc - 0.34, 1.74), 0.032, CHROME, 5, TIN)
    p.box(1.15, 0.80, 0.05, CHROME, mat=TIN).move(1.52, yc, 1.94)
    taillamp(p, 2.44, 2.02, 0.09, 0.18, yc - 0.40, glow=0.8)
    p.stick((2.36, yc - 0.27, 1.95), (2.44, yc - 0.36, 2.04), 0.035, CHROME, 4, TIN)
    p.stick((-1.38, yc, 1.78), (-1.36, 0.34, 1.80), 0.050, CHROME, 5, TIN)                 # what the spring pushes against
    p.neon([(-0.74, 0.90), (0.62, 0.80)], MINT, r=0.050, y=yc - 0.34, glow=7)
    return p


# --- 7: the wok kitchen (to the left) -------------------------------------------------------------------------------------------------------------
def nv_wok():
    """Cooks while it drives. The matches ride in front, which nobody has thought through."""
    p = Piece(520)
    r, ax = 0.92, (-3.15, 2.85)
    BL, IRON2 = "#24428f", "#3d3a46"
    wx, yc = 0.72, 1.42
    floor_(p, -4.2, 4.5, 1.02, 0.34, 2.1, y=0.50, color=TEA)
    leaf(p, ax[0], 0.98)
    leaf(p, ax[1], 0.98)
    # cab: a matchbox on end, its drawer pulled out for a bonnet
    cab = arch(ax[0], r, 1.16, 1.02) + [(-1.80, 1.02), (-1.80, 4.34), (-4.34, 4.34), (-4.34, 1.02)]
    w = soften([(-4.05, 3.02), (-2.12, 3.02), (-2.12, 3.98), (-3.92, 3.98)], 0.10, 2)
    pillow(p, cab, BL, 2.5, 0.07, 2, PAPER, holes=[w], hole_deep=0.16, hole_col="#141a38").move(0, 0.05, 0)
    p.band([(-4.24, 2.12), (-4.24, 4.24), (-1.90, 4.24), (-1.90, 2.12)], 0.055, MILK, 0.03, False)
    p.box(0.05, 2.1, 2.6, "#5a3a30", mat=CORK).move(-1.78, 1.32, 1.5)
    inside(p, offset(w, 0.1), "#20182c", 1.7)
    p.sheet(offset(w, -0.12), "#94603c", t=0, mat=PAPER).move(-0.08, 1.65, 0.03)
    p.printed("matchbox", -3.06, 2.54, 0.80, 0.03, 0, BL)
    steering(p, -3.60, 3.26, -1, 0.85)
    m = p.mark()                                                          # the drawer, with what burns
    p.sheet(rect(0.92, 0.98, 0, 0), "#f0e2c0", t=0.06, mat=PAPER, bevel=0.0).move(0, 0.34, 0)
    p.sheet(rect(0.92, 1.24, 0, 0), "#cdbb94", t=0.06, mat=PAPER, bevel=0.0).move(0, 2.30, 0)
    p.decal(rect(0.92, 0.07, 0, 0.88), BL, PAPER, y=0.33)
    p._quad((-0.46, 2.36, 0), (0, -2.02, 0), (0, 0, 1.06), "#f6ecd9", PAPER)
    for i, c in enumerate((BL, LACQ)):
        p._quad((-0.48, 1.80 - 0.30 * i, 0.04), (0, -0.20, 0), (0, 0, 0.98), c, PAPER)
    p._quad((-0.46, 0.36, 0.72), (0.92, 0, 0), (0, 1.94, 0), "#8a7450", PAPER)
    for i in range(8):
        y = 0.52 + i * 0.22
        a, b = (-0.30 + 0.10 * (i % 3), y, 1.52 + 0.16 * ((i * 5) % 3)), (0.40, y, 0.55)
        p.stick(b, a, 0.055, "#ecd2a0", 3, WOOD)
        p.ball(0.125, ("#ef4a5a", "#f7707c")[i % 2], 6, 4, PLASTIC).move(*a)
    p.group(m).move(-4.72, 0, 1.36)
    nose(p, (-4.34, 3.02), (-4.34, 3.94), -1, 0.46, 2.18, bars=())
    headlamp(p, -5.10, 1.78, 0.27, -1, 0.20, shell=MILK, mat=PLASTIC, long=9.5)
    lens(p, -5.12, 1.78, 0.25, -1, 2.16, MILK, PLASTIC)
    m = p.mark()                                                          # the sign
    p.sheet(rrect(2.10, 0.98, 0.14, 0, 0, n=3), "#1a1830", t=0.16, mat=PLASTIC, bevel=0.03)
    tubes(p, "WOK", 0.62, 0, 0.49, -0.10, HOT, 0.048, 1.95, 5)
    p.group(m).move(-3.06, 0.55, 4.52)
    for x in (-3.8, -2.3):
        p.stick((x, 0.72, 4.30), (x, 0.72, 4.56), 0.05, TIND, 5, TIN)
    # stove
    M.lathe(p, [(1.18, 1.34), (1.30, 1.38), (1.30, 1.50, MILK, PLASTIC), (1.30, 1.58), (1.30, 2.22, MILK, PLASTIC), (1.30, 2.30), (1.36, 2.36, "#c3cad3", TIN), (1.36, 2.44, "#c3cad3", TIN), (1.16, 2.46)], 24, BL, PLASTIC, crease=44).size(1.42, 1, 1).move(wx, yc, 0)
    d = soften([(wx - 0.80, 1.60), (wx + 0.80, 1.60), (wx + 0.72, 2.18), (wx - 0.72, 2.18)], 0.16, 2)
    pierce(p, d, 1.3)
    p.wire([(q[0], 0.10, q[1]) for q in d], 0.05, "#c3cad3", TIN, closed=True, k=5)
    p.panel(1.9, 0.75, PULSE, EMBER, wx, 0.62, 1.52, "unit")
    for i, x in enumerate((-0.52, -0.18, 0.20, 0.54)):
        p.sheet([(x + wx - 0.17, 1.60), (x + wx + 0.17, 1.60), (x + wx + 0.05 * (-1) ** i, 2.02 + 0.08 * (i % 2))], "#ffc24a", t=0, mat=PULSE).move(0, 0.55, 0)
    p.halo(wx, 1.9, 1.3, EMBER, 0.05, 12, 0.7)
    for x in (wx - 1.62, wx + 1.62):
        rivets(p, [(x, 1.9)], 0.55, 0.09)
    # the wok
    M.lathe(p, [(0.0, 2.52), (0.50, 2.56), (0.92, 2.86), (1.22, 3.36), (1.33, 3.64), (1.42, 3.66, "#8a8894", TIN), (1.44, 3.74, "#8a8894", TIN), (1.36, 3.78), (1.26, 3.54), (1.10, 3.30)], 24, IRON2, TIN, crease=44).size(1.66, 1, 1).move(wx, yc, 0)
    p.ball(1.0, "#ffe7a6", 14, 4, BUBBLE, z1=0.5, squash=0.34, scale=1.6).size(2.10, 1.27, 1).move(wx, yc, 3.46)
    for i in range(8):
        a = i * 2.4
        q = 0.35 + 0.072 * i
        x, y = math.cos(a) * q * 1.9, -abs(math.sin(a)) * q * 1.05
        p.ball(0.10 + 0.02 * (i % 3), ("#ff8f5a", "#8cc152", "#e8483a", "#fff3d0")[i % 4], 6, 4, PLASTIC, squash=0.7).move(wx + x, yc + y, 3.80 - 0.20 * (q / 0.9) ** 2)
    for s in (-1, 1):
        p.wire([(wx + s * 2.28, yc - 0.42, 3.62), (wx + s * 2.62, yc - 0.44, 3.72), (wx + s * 2.62, yc + 0.40, 3.72), (wx + s * 2.28, yc + 0.42, 3.62)], 0.065, "#8a8894", TIN, k=6)
    # the lid, held high by four chopsticks
    for x, y in ((-1.36, 0.28), (2.72, 0.28), (-1.20, 2.50), (2.62, 2.50)):
        M.chop(p, (x, y, 1.36), (x + 0.05, y, 5.42), 0.070, 0.090, BAMB, (LACQ if y < 1 else JADE), 6, tip_at=0.90)
    for x in (-1.31, 2.73):                                                # on these it lies
        p.stick((x, 0.20, 5.31), (x, 2.58, 5.31), 0.060, BAMB, 5, WOOD)
    M.lathe(p, [(1.30, 5.30), (1.45, 5.28), (1.48, 5.36), (1.36, 5.50), (1.12, 5.84), (0.72, 6.10), (0.24, 6.22), (0, 6.23)], 22, "#d3d8de", TIN, crease=44).size(1.70, 1, 1).move(wx, yc, 0)
    M.lathe(p, [(0.0, 5.50), (1.38, 5.34)], 14, "#4a4854", TIN).size(1.70, 1, 1).move(wx, yc, 0)
    M.lathe(p, [(0.10, 6.20), (0.10, 6.34), (0.26, 6.40), (0.28, 6.56), (0.16, 6.66), (0, 6.68)], 12, TEA, WOOD).move(wx, yc, 0)
    p.wire([(-1.60, 0.02, 5.16), (3.02, 0.02, 5.16)], 0.036, CHROME, TIN, k=5)
    for x in (-1.36, 2.72):
        p.stick((x, 0.02, 5.16), (x, 0.30, 5.24), 0.032, CHROME, 5, TIN)
    for x, y in ((-0.36, -0.18), (1.86, 0.18)):
        p.stick((x, 0.02, 5.16), (x, y, 5.155), 0.026, CHROME, 4, TIN)
    # where the cook stands; under him what he cooks with
    p.box(1.62, 2.1, 0.14, BAMB, mat=WOOD, bottom=True).move(3.92, 1.50, 2.72)
    for x, y in ((3.20, 0.52), (4.64, 0.52), (3.20, 2.45), (4.64, 2.45)):
        p.stick((x, y, 1.34), (x, y, 2.74), 0.065, BAMB, 6, WOOD)
    p.wire([(3.16, 0.46, 2.80), (3.16, 0.46, 3.56), (4.70, 0.46, 3.56), (4.70, 0.46, 2.80)], 0.036, CHROME, TIN, k=5)
    M.lathe(p, [(0.0, 1.38), (0.36, 1.40), (0.42, 1.52), (0.42, 2.20), (0.30, 2.42), (0.12, 2.48), (0.12, 2.60), (0, 2.60)], 16, "#e9b93b", PLASTIC, crease=50).move(3.92, 0.95, 0)
    p.printed("warning", 3.92, 1.84, 0.44, 0.515, -6, "#e9b93b")
    p.wire([(3.92, 0.95, 2.56), (3.50, 0.70, 2.46), (3.02, 0.62, 1.98), (2.56, 0.78, 1.72)], 0.05, LACQ, PLASTIC, k=6)
    # and the rest of a lorry
    fender(p, ax[0], r, 1.10, 2, 178, 0.72, MILK, 0.10, -0.24)
    fender(p, ax[1], r, 1.06, 4, 176, 0.72, MILK, 0.10, -0.24)
    bumper(p, -5.12, 0.98, 2.2, 0.15, y=0.3, s=-1)
    for y in (0.72, 2.16):
        p.box(0.98, 0.20, 0.15, TIND, mat=TIN, bottom=True).move(-4.60, y, 1.05)
    bumper(p, 4.78, 1.06, 2.2, 0.13, y=0.3)
    taillamp(p, 4.72, 1.42, 0.14, 0.40, 0.44)
    p.neon([(-1.55, 1.16), (1.70, 1.16)], AMB, r=0.045, y=0.36, glow=6)
    underglow(p, -1.7, 1.5, HOT, 0.84, 0.45, 0.055)
    return p


# --- the air -----------------------------------------------------------------------------------------------------------------------------------------
def nv_umbrella():
    """It comes by umbrella. What it carries hangs from the handle."""
    p = Piece(530)
    yc, n = 1.40, 14
    m = p.mark()
    M.lathe(p, [(1.0, 0.0), (0.80, 0.42), (0.46, 0.80), (0.05, 1.10)], n, AQUA, PAPER, stripes=(AQUA, MILK), smooth_=False)
    M.lathe(p, [(0.05, 1.00), (0.46, 0.70), (0.80, 0.33), (0.98, -0.02)], n, DEEP, PAPER, stripes=(DEEP, "#b9a98a"), smooth_=False)
    p.group(m).size(2.55, 1.55, 1.25).move(0, yc, 3.30)
    for i in range(n):                                                    # the hem
        a, b = math.tau * (i + 0.5) / n, math.tau * (i + 1.5) / n
        q = lambda t, k: (math.cos(a + (b - a) * t) * k * 2.55, yc + math.sin(a + (b - a) * t) * k * 1.55)
        p.poly([q(0, 1) + (3.30,), q(0, 1) + (3.14,), q(0.3, 1.005) + (3.00,), q(0.7, 1.005) + (3.00,), q(1, 1) + (3.14,), q(1, 1) + (3.30,)], (AQUA, MILK)[i % 2], PAPER, both=True)
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        if i % 2 == 0:
            p.stick((0, yc, 3.42), (math.cos(t) * 2.0, yc + math.sin(t) * 1.22, 3.62), 0.030, BAMB, 4, WOOD)
    p.stick((0, yc, 0.55), (0, yc, 4.95), 0.075, BAMB, 7, WOOD)
    p.ball(0.17, LACQ, 9, 6, PLASTIC).move(0, yc, 5.02)
    snake(p, [(0, yc, 0.62, 0.095), (0.0, yc, 0.36, 0.10), (0.14, yc, 0.12, 0.10), (0.40, yc, 0.06, 0.10), (0.60, yc, 0.22, 0.10), (0.62, yc, 0.44, 0.095)], LACQ, PLASTIC, 9, 2)
    p.tube(0.12, 0.22, JADE, 9, mat=KNIT, open_=True).move(0, yc, 0.72)
    # a hand-fan for a tail, so that it knows where front is
    m = p.mark()
    for i in range(7):
        a0, a1 = math.radians(-42 + 12 * i), math.radians(-42 + 12 * (i + 1))
        p.poly([(0, 0, 0), (math.cos(a0) * 1.15, 0.0, math.sin(a0) * 1.15), (math.cos(a1) * 1.15, 0.0, math.sin(a1) * 1.15)], (MILK, LACQ)[i % 2], PAPER)
    p.stick((-0.75, 0, 0), (0, 0, 0), 0.04, BAMB, 5, WOOD)
    p.group(m).move(0.78, yc - 0.06, 1.98)
    p.neon([(math.cos(math.radians(a)) * 2.58, yc + math.sin(math.radians(a)) * 1.58, 3.28) for a in range(188, 353, 11)], MINT, r=0.036, glow=6)
    return p


def nv_balloon():
    """Somebody bought the largest lantern in the shop and did not go home."""
    p = Piece(540)
    yc = 1.45
    m = p.mark()
    M.lantern(p, 0, 0, 1.45, MINT, 0, h=3.5, n=18, pleats=7, glow=2.2, shape=0.86, tassel=False, deep=0.14)
    p.group(m).size(1.42, 1, 1).move(0, yc, 3.35)
    M.lathe(p, [(0.98, 1.20), (1.06, 1.22), (1.06, 1.34), (0.98, 1.36)], 20, BAMB, WOOD).size(1.30, 1, 1).move(0, yc, 0)
    for s in (-1, 1):
        for y in (-0.35, 0.35):
            p.stick((s * 1.28, yc + y, 1.28), (s * 0.98, yc + y * 0.8, 1.72), 0.025, SOY, 4, KNIT)
        p.stick((s * 0.55, yc, 0.52), (s * 1.31, yc, 1.28), 0.022, SOY, 4, KNIT)
    M.lathe(p, [(0.16, 0.44), (0.24, 0.50), (0.24, 0.62), (0.14, 0.66), (0, 0.62)], 10, BRASS, TIN).move(0, yc, 0)
    p.stick((-0.58, yc, 0.54), (0.58, yc, 0.54), 0.035, BRASS, 5, TIN)
    M.lathe(p, [(0.54, 5.38, SOY, PLASTIC), (0.20, 5.46, SOY, PLASTIC), (0.09, 5.52), (0.18, 5.60), (0.18, 5.68), (0, 5.72)], 12, LACQ, PLASTIC).size(1.42, 1, 1).move(0, yc, 0)
    p.printed("poster_moon", 0.0, 3.30, 1.50, -0.02, -4, "#1f7a52")
    return p


# --- what belongs to the road ------------------------------------------------------------------------------------------------------------------------
def nv_zebra():
    """A crossing laid out with flattened chopsticks. Origin: its middle, at the near edge of the road; the road is 10.6 m deep.
    Three thin sticks across each half, 9 m ahead, wake up whoever drives."""
    p = Piece(550)
    r = p.rng
    for i in range(9):
        y = 0.52 + i * 1.10
        a, b, c = r.uniform(-0.12, 0.12), r.uniform(-0.05, 0.05), r.uniform(0.94, 1.03)
        p.poly([(-2.35 + a, y, 0.06), (2.35 + a, y + b, 0.06), (2.35 + a, y + 0.54 + b, 0.06), (-2.35 + a, y + 0.54, 0.06)], shade("#f6e9c6", c), WOOD, 0.7)
    for s, y in ((-1, 0.35), (1, 5.75)):
        p.poly([(s * 4.3 - 0.16, y, 0.055), (s * 4.3 + 0.16, y, 0.055), (s * 4.3 + 0.16, y + 4.5, 0.055), (s * 4.3 - 0.16, y + 4.5, 0.055)], LACQ, PAPER)
        for i in range(3):
            x = s * (9.0 - 0.55 * i)
            p.stick((x, y, 0.035), (x, y + 4.6, 0.035), 0.065, shade(BAMB, 0.95 - 0.1 * (i % 2)), 5, WOOD)
    for f in p.bm.faces:                                                 # it lies on its back: up is where we look from
        f.normal_update()
        if abs(f.normal.z) > 0.9 and f.normal.z < 0:
            f.normal_flip()
    return p


def nv_post():
    """A drinking straw with a mandarin on top, for people on foot. The mandarin is a piece of its own."""
    p = Piece(551)
    M.lathe(p, [(0.50, 0.0), (0.54, 0.10), (0.40, 0.24), (0.16, 0.30)], 14, NAVY, PLASTIC)
    M.straw(p, 0, 0, 0.28, 3.70, 0.105, NAVY, MILK, 8, 0.42)
    p.tube(0.17, 0.10, BRASS, 10, r2=0.13, mat=TIN).move(0, 0, 3.68)
    return p


def nv_globe():
    """Goes on and off. Origin: where it is stuck on the straw."""
    p = Piece(552)
    p.ball(0.36, "#ff9a1f", 12, 8, NEON, squash=0.88).move(0, 0, 0.36)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(0, 0.36, 1.35, "#ff9a1f", -0.40, 14, 0.9, 0.137)
    p.sheet([(0, 0), (0.22, 0.10), (0.34, 0.02), (0.20, -0.06)], LEAF, t=0.03, mat=PLASTIC, bevel=0).turn(-24, "Y").move(0.0, -0.04, 0.68)
    return p


def nv_guard():
    """Sees the little ones across. A radish, retired. Origin: between his feet."""
    p = Piece(553)
    W = "#f7f1e3"
    for s in (-1, 1):
        M.lathe(p, [(0.17, 0.0), (0.19, 0.10), (0.12, 0.40)], 7, NAVY, KNIT).move(s * 0.24, 0, 0)
    M.lathe(p, [(0.22, 0.30), (0.46, 0.42), (0.56, 0.72, "#ffd23d", KNIT), (0.60, 0.92, MILK, PLASTIC), (0.61, 1.04, "#ffd23d", KNIT), (0.59, 1.32, MILK, PLASTIC), (0.57, 1.44, "#ffd23d", KNIT), (0.53, 1.58), (0.54, 1.62), (0.56, 1.98), (0.50, 2.32), (0.34, 2.54), (0.0, 2.60)], 14, W, PAPER, crease=70)
    face(p, 0.54, 1.98, -0.50, "#19845f", size=0.42, look=0.0)
    snake(p, [(-0.30, -0.52, 1.70, 0.02), (-0.15, -0.60, 1.64, 0.07), (0.0, -0.60, 1.70, 0.05), (0.15, -0.60, 1.64, 0.07), (0.30, -0.52, 1.70, 0.02)], "#e6dcc4", KNIT, 6, 2)
    r = p.rng
    for i, a in enumerate((-58, -26, 4, 32, 60)):
        l = 0.72 + 0.12 * (i % 2)
        p.sheet([(0, 0), (0.13, l * 0.4), (0.17, l * 0.75), (0, l), (-0.17, l * 0.75), (-0.13, l * 0.4)], shade(LEAF, r.uniform(0.85, 1.2)), t=0.04, mat=KNIT, bevel=0).turn(a, "Y").move(0.0, -0.06 + 0.05 * (i % 2), 2.50)
    snake(p, [(-0.50, -0.10, 1.42, 0.11), (-0.78, -0.24, 1.12, 0.10), (-0.62, -0.46, 0.92, 0.09)], "#ffd23d", KNIT, 7, 2)
    p.ball(0.12, W, 7, 5, PAPER).move(-0.60, -0.50, 0.92)
    return p


def nv_sign():
    """His other arm and what it holds. Origin: the shoulder; as drawn it is held up."""
    p = Piece(554)
    snake(p, [(0.0, 0, 0.0, 0.11), (0.30, -0.12, -0.12, 0.10), (0.46, -0.22, 0.06, 0.09)], "#ffd23d", KNIT, 7, 2)
    p.ball(0.12, "#f7f1e3", 7, 5, PAPER).move(0.46, -0.24, 0.10)
    M.chop(p, (0.46, -0.24, -0.62), (0.46, -0.24, 2.05), 0.045, 0.055, BAMB, None, 6)
    turned(p, [(0.56, 0.05), (0.60, 0.0, MILK, PLASTIC), (0.56, -0.05, MILK, PLASTIC), (0.50, -0.04, LACQ, PLASTIC), (0.0, -0.05, "#d8371f", PLASTIC)], 20, 0.46, 2.52, -0.28)
    text_(p, "STOP", 0.40, MILK, 0.46, 2.39, -0.36, w=0.78)
    return p


def nv_kid():
    """Smaller than the others, and in a hurry. Can be seen from behind, where the lunch is. Origin: between the feet."""
    p = Piece(555)
    for s in (-1, 1):
        p.stick((s * 0.13, 0, 0.0), (s * 0.12, 0, 0.18), 0.075, NAVY, 6, KNIT, r2=0.05)
    c = "#f8eacd"
    M.lathe(p, [(0.24, 0.12), (0.37, 0.24), (0.38, 0.42), (0.28, 0.64), (0.07, 0.80), (0.12, 0.92), (0, 0.90)], 12, c, PAPER, stripes=(c, shade(c, 0.88)), smooth_=False)
    face(p, 0.38, 0.46, -0.34, "#2f7bff", size=0.36, look=0.0, n=10)
    p.band([(math.cos(math.radians(a)) * 0.08, 0.27 + math.sin(math.radians(a)) * 0.05) for a in range(200, 341, 35)], 0.03, "#7c2a1c", -0.385, False)
    pillow(p, rrect(0.36, 0.34, 0.1, 0, 0.26, n=2), LACQ, 0.18, 0.05, 2, KNIT).turn(180, "Z").move(0, 0.42, 0)
    return p


def nv_poles():
    """Two poles and two wires across the front of the houses. The lanterns are hung by the game, so that they can swing."""
    p = Piece(556)
    M.chop(p, (-10.4, 0, -0.5), (-10.7, 0, 12.6), 0.24, 0.30, BAMB, LACQ, tip_at=0.90)
    M.chop(p, (10.4, 0, -0.5), (10.6, 0, 11.8), 0.24, 0.30, BAMB, JADE, tip_at=0.90)
    M.lash(p, -10.6, 0, 10.6, 0.42, 0.5, JADE)
    M.lash(p, 10.5, 0, 10.2, 0.42, 0.5, LACQ)
    a, b = Vector((-10.6, -0.3, 11.2)), Vector((10.5, -0.3, 10.6))
    M.line(p, a, b, 1.5, 12, 0.09)
    M.line(p, a - Vector((0, 0, 0.5)), b - Vector((0, 0, 0.5)), 2.6, 12, 0.07)
    return p


def _lant(seed, col):
    """A lantern on its string, for the wires over the pavement. Origin: the hook."""
    p = Piece(seed)
    p.stick((0, 0, -0.42), (0, 0, 0.0), 0.022, SOY, 4, PLASTIC)
    M.lantern(p, 0, -0.96, 0.62, col, 0.0, n=9, pleats=3, glow=2.7, tassel=False)
    p._quad((-0.05, 0, -1.98), (0.10, 0, 0), (0, 0, 0.48), "#d9a94c", KNIT, 1.5)
    return p


def nv_lant_r():
    return _lant(557, HOT)


def nv_lant_a():
    return _lant(558, AMB)


def nv_lant_m():
    return _lant(559, MINT)


NEON_POWER = 14.0
PROPS = [
    ("nv_w_pair", nv_w_pair, 1.3), ("nv_w_front", nv_w_front, 1.3), ("nv_w_lid", nv_w_lid, 1.3), ("nv_w_maki", nv_w_maki, 1.3), ("nv_w_lemon", nv_w_lemon, 1.3), ("nv_w_lotus", nv_w_lotus, 1.3),
    ("nv_brake", nv_brake, 0.3), ("nv_lamp", nv_lamp, 0.8), ("nv_fork", nv_fork, 1.0), ("nv_coil", nv_coil, 0.6), ("nv_topping", nv_topping, 1.2), ("nv_chili", nv_chili, 1.4),
    ("nv_fish_a", nv_fish_a, 1.3), ("nv_fish_b", nv_fish_b, 1.3), ("nv_captain", nv_captain, 1.3), ("nv_key", nv_key, 1.0), ("nv_strap", nv_strap, 0.6),
    ("nv_dough", nv_dough, 1.4), ("nv_bask_a", nv_bask_a, 1.1), ("nv_bask_b", nv_bask_b, 1.3), ("nv_bask_c", nv_bask_c, 1.1), ("nv_bask_lid", nv_bask_lid, 1.1), ("nv_ladle", nv_ladle, 0.8), ("nv_tongs", nv_tongs, 0.8),
    ("nv_egg", nv_egg, 1.4), ("nv_pot_lid", nv_pot_lid, 1.2), ("nv_tag", nv_tag, 0.8), ("nv_tea", nv_tea, 0.5),
    ("nv_shroom", nv_shroom, 1.4), ("nv_soup", nv_soup, 0.5), ("nv_bigladle", nv_bigladle, 0.9),
    ("nv_prawn", nv_prawn, 1.4), ("nv_scarf", nv_scarf, 0.8), ("nv_feeler", nv_feeler, 0.5), ("nv_bag", nv_bag, 1.0), ("nv_carton", nv_carton, 1.1),
    ("nv_garlic", nv_garlic, 1.3), ("nv_spatula", nv_spatula, 0.9), ("nv_pan", nv_pan, 0.9), ("nv_lidpan", nv_lidpan, 0.9), ("nv_flame", nv_flame, 0.4), ("nv_fried", nv_fried, 0.8),
    ("nv_box", nv_box, 1.1), ("nv_gondola", nv_gondola, 1.1), ("nv_teabag", nv_teabag, 0.8),
    ("nv_tuktuk", nv_tuktuk, 1.5), ("nv_bus", nv_bus, 1.4), ("nv_steamer", nv_steamer, 1.4), ("nv_teapot", nv_teapot, 1.5), ("nv_tanker", nv_tanker, 1.4), ("nv_scooter", nv_scooter, 1.5), ("nv_wok", nv_wok, 1.4),
    ("nv_umbrella", nv_umbrella, 1.0), ("nv_balloon", nv_balloon, 0.9),
    ("nv_zebra", nv_zebra, 0.6), ("nv_post", nv_post, 0.9), ("nv_globe", nv_globe, 0.3), ("nv_guard", nv_guard, 1.2), ("nv_sign", nv_sign, 1.1), ("nv_kid", nv_kid, 1.2), ("nv_poles", nv_poles, 0.7), ("nv_lant_r", nv_lant_r, 0.5), ("nv_lant_a", nv_lant_a, 0.5), ("nv_lant_m", nv_lant_m, 0.5),
]
GROUND = ("nv_tuktuk", "nv_bus", "nv_steamer", "nv_teapot", "nv_tanker", "nv_scooter", "nv_wok", "nv_zebra", "nv_post", "nv_guard", "nv_kid", "nv_poles")
AIRBORNE = tuple(q[0] for q in PROPS if q[0] not in GROUND)
TWO_SIDED = ("nv_kid",)
RIGS = {
    "tuktuk": dict(body="nv_tuktuk", nose=3.05, tail=-3.35, high=4.9, axles=[(-1.95, 0.82), (2.0, 0.72)], wheels=("nv_w_pair", "nv_w_front"), track=(0.10,),
                   hz=1.6, damp=0.20, cg=2.1, pull=3.8, top=1.05, hop=0.07, belly=0.78, belly_nose=1.5, belly_tail=0.80, puff=(-1.5, 1.2, 4.5), chimney=True, smoke="#f0e0cf",
                   parts=[("nv_fork", (0, 1.2, 0), "rod", dict(rr=0.0, axle=1)), ("nv_coil", (1.90, 0.72, 1.86), "coil", dict(axle=1, long=1.0)),
                          ("nv_topping", (-1.52, 1.0, 4.02), "bob", dict(hz=1.25, damp=0.10, far=0.16, lean=0.7)),
                          ("nv_chili", (0.50, 1.15, 2.06), "bob", dict(hz=2.3, damp=0.16, far=0.13, lean=0.9, nod=0.05)),
                          ("nv_lamp", (2.45, 0.62, 4.37), "hang", dict(len=0.8, damp=0.9)), ("nv_lamp", (-3.27, 0.46, 4.72), "hang", dict(len=0.95, damp=0.8)),
                          ("nv_brake", (-3.00, 0.30, 1.42), "brake")]),
    "bus": dict(body="nv_bus", nose=5.88, tail=-5.80, high=5.85, axles=[(-3.85, 0.92), (-1.95, 0.92), (3.80, 0.92)], wheels="nv_w_lid", track=(0.12, 2.35),
                hz=1.20, damp=0.20, cg=3.6, pull=2.6, top=0.92, hop=0.03, belly=0.70, belly_nose=0.78, belly_tail=0.78, puff=(-5.7, 0.6, 0.80), smoke="#d8d2dc",
                parts=[("nv_key", (-2.62, 0.02, 4.80), "spin", dict(gear=-0.035)),
                       ("nv_captain", (4.02, 1.25, 2.95), "bob", dict(hz=1.7, damp=0.16, far=0.18, lean=0.7, nod=0.04))]
                      + [(("nv_fish_a", "nv_fish_b", "nv_fish_a")[i], (-1.32 + i * 1.92, 1.02, (2.96, 2.90, 2.98)[i]), "bob", dict(hz=(1.35, 1.6, 1.45)[i], damp=0.13, far=0.26, lean=0.75, nod=0.05)) for i in range(3)]
                      + [("nv_fish_b", (-0.40, 1.78, 2.42), "peep", dict(up=0.95, off=0.0)), ("nv_fish_a", (1.56, 1.76, 2.36), "peep", dict(up=1.05, off=1.9))]      # those in the second row stretch when a letter comes by
                      + [("nv_strap", (-0.85 + i * 0.94, 0.72, 5.60), "hang", dict(len=0.42, damp=1.5, wind=0.06)) for i in range(4)]
                      + [("nv_brake", (-5.40, 0.36, 1.88), "brake")]),
    "steamer": dict(body="nv_steamer", nose=4.55, tail=-4.32, high=6.6, axles=[(-2.45, 0.95), (2.55, 0.95)], wheels="nv_w_maki", track=(0.12, 2.35),
                    hz=1.25, damp=0.20, cg=2.9, pull=2.6, top=0.88, hop=0.03, belly=0.95, belly_nose=0.80, belly_tail=1.0, puff=(-1.62, 1.0, 6.7), chimney=True, smoke="#f3e6d8",
                    parts=[(q, (-1.62, 1.46, 3.18), "whip", dict(hz=h, damp=d, len=1.5, wind=w)) for q, h, d, w in (("nv_bask_a", 2.3, 0.16, 0.0), ("nv_bask_b", 1.55, 0.11, 0.0006), ("nv_bask_c", 1.20, 0.09, 0.0014), ("nv_bask_lid", 1.02, 0.065, 0.0030))]
                          + [("nv_dough", (2.52, 1.15, 2.18), "bob", dict(hz=1.9, damp=0.15, far=0.16, lean=0.9, nod=0.05)),
                             ("nv_ladle", (-4.23, 0.10, 3.68), "hang", dict(len=1.1, damp=0.7, wind=0.05)), ("nv_tongs", (-3.98, 0.10, 3.76), "hang", dict(len=0.8, damp=0.9, wind=0.05)),
                             ("nv_lamp", (0.98, 0.20, 5.92), "hang", dict(len=0.8, damp=0.9)),
                             ("nv_brake", (-4.05, 0.30, 1.83), "brake")]),
    "teapot": dict(body="nv_teapot", nose=3.65, tail=-3.55, high=4.4, axles=[(-1.95, 0.86), (1.95, 0.86)], wheels="nv_w_lemon", track=(0.10, 2.30),
                   hz=1.7, damp=0.18, cg=2.1, pull=4.2, top=1.10, hop=0.08, belly=0.60, belly_nose=0.73, belly_tail=0.74, puff=(3.62, 1.4, 3.70), chimney=True, smoke="#f3ece4",
                   parts=[("nv_egg", (0.50, 1.08, 1.80), "bob", dict(hz=2.4, damp=0.16, far=0.13, lean=0.9, nod=0.08)),
                          ("nv_pot_lid", (-0.10, 1.42, 3.62), "bob", dict(hz=3.6, damp=0.05, far=0.09, lean=1.8, nod=0.05)),
                          ("nv_tea", (-1.16, 0.30, 2.26), "hang", dict(len=0.75, damp=2.2, wind=0.0)),
                          ("nv_tag", (-2.98, 1.23, 3.30), "hang", dict(len=0.75, damp=0.7, wind=0.10)),
                          ("nv_brake", (-2.98, -0.16, 1.51), "brake")]),
    "tanker": dict(body="nv_tanker", nose=6.55, tail=-5.72, high=5.4, axles=[(-3.55, 0.92), (1.95, 0.92), (3.85, 0.92)], wheels="nv_w_lid", track=(0.12, 2.35),
                   hz=1.15, damp=0.20, cg=3.0, pull=2.4, top=0.90, hop=0.025, belly=0.98, belly_nose=2.6, belly_tail=0.80, puff=(1.32, 1.2, 5.15), chimney=True, smoke="#f0dcc6",
                   parts=[("nv_shroom", (-3.50, 1.25, 2.20), "bob", dict(hz=1.8, damp=0.15, far=0.15, lean=0.9, nod=0.05)),
                          ("nv_soup", (2.72, 0.42, 2.90), "hang", dict(len=0.95, damp=1.9, wind=0.0)),
                          ("nv_bigladle", (6.16, 1.30, 4.98), "hang", dict(len=1.7, damp=0.65, wind=0.05)),
                          ("nv_brake", (5.32, 0.30, 1.65), "brake")]),
    "scooter": dict(body="nv_scooter", nose=3.05, tail=-2.15, high=3.6, axles=[(-1.42, 0.72), (1.42, 0.72)], wheels="nv_w_front", track=(-0.30,),
                    hz=1.7, damp=0.18, cg=1.7, pull=5.0, top=1.0, hop=0.05, belly=0.62, belly_nose=0.70, belly_tail=1.3, puff=(2.42, 0.36, 0.64), smoke="#d8d2dc",
                    parts=[("nv_fork", (0.0, 0.80, 0.0), "rod", dict(rr=0.0, axle=0)), ("nv_coil", (-1.36, 0.34, 1.80), "coil", dict(axle=0, long=1.0)),
                           ("nv_prawn", (0.24, 0.80, 1.80), "bob", dict(hz=2.2, damp=0.16, far=0.09, lean=1.6)),
                           ("nv_feeler", (-0.70, 0.62, 3.42), "whip", dict(hz=1.25, damp=0.06, len=1.3, dir=62, wind=0.022)), ("nv_feeler", (-0.60, 0.98, 3.44), "whip", dict(hz=1.05, damp=0.06, len=1.3, dir=62, wind=0.030)),
                           ("nv_scarf", (0.52, 0.42, 2.86), "hang", dict(len=0.7, damp=1.6, wind=1.1)),
                           ("nv_carton", (1.52, 0.80, 2.00), "bob", dict(hz=2.6, damp=0.10, far=0.10, lean=1.4)),
                           ("nv_bag", (2.62, 0.74, 1.98), "hang", dict(len=0.8, damp=0.7, wind=0.10)),
                           ("nv_brake", (2.44, 0.32, 2.10), "brake")]),
    "wok": dict(body="nv_wok", nose=4.98, tail=-5.32, high=6.6, axles=[(-3.15, 0.92), (2.85, 0.92)], wheels="nv_w_lotus", track=(0.12, 2.35),
                hz=1.2, damp=0.20, cg=3.0, pull=2.6, top=0.95, hop=0.03, belly=0.95, belly_nose=0.88, belly_tail=0.82, puff=(0.72, 0.8, 4.3), chimney=True, smoke="#e6d3c2",
                parts=[("nv_dough", (-3.10, 1.15, 2.92), "bob", dict(hz=1.9, damp=0.15, far=0.15, lean=0.9, nod=0.05)),
                       ("nv_garlic", (3.92, 1.30, 2.80), "bob", dict(hz=1.5, damp=0.14, far=0.12, lean=0.6, nod=0.04)),
                       ("nv_spatula", (3.44, 0.72, 3.86), "wag", dict(amp=0.17, hz=0.95, mid=-0.20)),
                       ("nv_fried", (0.86, 0.95, 3.86), "fix"), ("nv_fried", (0.20, 1.35, 3.80), "fix")]
                      + [("nv_flame", (0.72 + q, 0.16 + 0.10 * abs(q), 2.42), "whip", dict(hz=2.6 + 0.22 * ((i * 2) % 5), damp=0.12, len=0.55, wind=0.030)) for i, q in enumerate((-1.45, -0.86, -0.28, 0.32, 0.90, 1.45))]
                      + [("nv_pan", (-0.98, 0.0, 5.14), "hang", dict(len=1.0, damp=0.6, wind=0.05)), ("nv_lidpan", (-0.36, -0.16, 5.14), "hang", dict(len=0.6, damp=0.9, wind=0.05)),
                         ("nv_ladle", (1.86, 0.16, 5.14), "hang", dict(len=1.1, damp=0.7, wind=0.05)), ("nv_pan", (2.42, 0.0, 5.14), "hang", dict(len=0.94, damp=0.6, wind=0.05)),
                         ("nv_brake", (4.72, 0.32, 1.62), "brake")]),
    "umbrella": dict(body="nv_umbrella", nose=2.6, tail=-2.6, high=5.0, floats=True, axles=[(-1.6, 0.1), (1.6, 0.1)], wheels="", track=(0.1,),
                     hz=0.42, damp=0.34, cg=-0.55, pull=1.2, belly=0.2,
                     parts=[("nv_box", (0.40, 1.40, 0.10), "hang", dict(len=2.0, damp=0.45, wind=0.10)), ("nv_lamp", (-2.36, 1.10, 3.33), "hang", dict(len=0.8, damp=0.8)), ("nv_lamp", (2.36, 1.10, 3.33), "hang", dict(len=0.8, damp=0.8)),
                            ("nv_brake", (0.0, 1.20, 5.24), "beacon", dict(hz=0.5))]),
    "balloon": dict(body="nv_balloon", nose=2.3, tail=-2.3, high=5.6, floats=True, axles=[(-1.4, 0.1), (1.4, 0.1)], wheels="", track=(0.1,),
                    hz=0.32, damp=0.36, cg=-0.60, pull=0.8, belly=0.2,
                    parts=[("nv_gondola", (0.0, 1.45, 1.26), "hang", dict(len=2.6, damp=0.40, wind=0.05)), ("nv_flame", (0.0, 1.30, 0.62), "whip", dict(hz=2.4, damp=0.12, len=0.6, wind=0.05)),
                           ("nv_teabag", (-1.31, 1.10, 1.28), "hang", dict(len=1.0, damp=0.6)), ("nv_teabag", (1.31, 1.10, 1.28), "hang", dict(len=1.1, damp=0.6))]),
}
