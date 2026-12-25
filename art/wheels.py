"""Everything that rolls: the garage all vehicles of the city come out of.

A vehicle is a body, wheels and loose parts, each a piece of its own; the game puts them together (game/scripts/world/rig.gd):
axles follow the road, the body sits on springs, heads nod, aerials whip, loads swing.

  * The body stands on the road at z = 0, x = 0 is the middle between the axles, y = 0 the front of its flank, depth goes to +y.
  * It is built the way it drives: to the right in the near lane, to the left in the far one. Nothing is mirrored by the game.
  * A wheel has its hub at the origin and its outer face at y = -w / 2. Every other loose part has its joint at the origin.
  * RIGS says how it all belongs together; write_rigs() hands that to the game.
"""
from parts import *

SOOT2 = "#2c2838"                       # tyres: never quite black, or they drown in the street
SHINE = "#6a6480"
CHROME = "#c9c6d6"
LAMP_ = "#fff0c4"


# --- the lathe -------------------------------------------------------------------------------------------------------------
def turned(p, prof, n=32, x=0.0, z=0.0, y=0.0, a0=0.0, sharp=16.0):
    """A round thing seen from the front, turned on a lathe. prof runs from the back of the rim to the middle:
    (radius, y, colour, material); colour and material belong to the band that ends here."""
    before = p._begin()
    rows = []
    for q in prof:
        if q[0] < 1e-4:
            rows.append([p.bm.verts.new((x, y + q[1], z))])
        else:
            rows.append([p.bm.verts.new((x + math.cos(a0 + math.tau * i / n) * q[0], y + q[1], z + math.sin(a0 + math.tau * i / n) * q[0])) for i in range(n)])
    _bands(p, prof, rows, n, sharp, lambda v: (v.co.x, v.co.z))
    return p._end(before)


def spun(p, prof, n=24, x=0.0, y=0.0, z=0.0, a0=0.0, sharp=16.0):
    """The same standing upright. prof runs from the middle of the foot, out, up and back in: (radius, z, colour, material)."""
    before = p._begin()
    rows = []
    for q in prof:
        if q[0] < 1e-4:
            rows.append([p.bm.verts.new((x, y, z + q[1]))])
        else:
            rows.append([p.bm.verts.new((x + math.cos(a0 + math.tau * i / n) * q[0], y + math.sin(a0 + math.tau * i / n) * q[0], z + q[1])) for i in range(n)])
    _bands(p, prof, rows, n, sharp, None)
    return p._end(before)


def lying(p, prof, n, s, x, y, z, sy=1.0):
    """A turned thing with its axis along the street: s = 1 opens to the right, -1 to the left. sy flattens it front to back."""
    m = p.mark()
    spun(p, prof, n)
    p.group(m).turn(90 * s, "Y").size(1, sy, 1)
    return p.move(x, y, z)


def _bands(p, prof, rows, n, sharp, flat):
    run = [0.0]
    for a, b in zip(prof, prof[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    dirs = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(prof, prof[1:])]
    for j in range(1, len(prof)):
        a, b = rows[j - 1], rows[j]
        r0, r1 = prof[j - 1][0], prof[j][0]
        col, mat = prof[j][2], prof[j][3]
        c = lin(col)
        s = 1.0 / METRES.get(mat, 1.0)
        rm = max(r0, r1) * 0.72 + 0.1
        fibre = mat in (CARD, KNIT, DENIM, WOOD, CORK, EDGE)        # these have a grain: let it run round, or in towards the middle
        for i in range(n):
            k = (i + 1) % n
            if len(a) == 1:
                vs, us = (a[0], b[k], b[i]), ((i + 0.5, 0), (i + 1, 1), (i, 1))
            elif len(b) == 1:
                vs, us = (a[i], a[k], b[0]), ((i, 0), (i + 1, 0), (i + 0.5, 1))
            else:
                vs, us = (a[i], a[k], b[k], b[i]), ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))
            f = p.bm.faces.new(vs)
            f.smooth = True
            f[p.edge] = 2 if mat in OWN_LIGHT else 0
            for l, (u, v) in zip(f.loops, us):
                l[p.col] = (c[0], c[1], c[2], mat / 32.0)
                if flat and not fibre:
                    q = flat(l.vert)
                    l[p.uv].uv = (q[0] * s, q[1] * s)
                else:
                    l[p.uv].uv = (u / n * math.tau * rm * s, run[j - 1 + v] * s)
        if j < len(dirs) and len(b) > 1:                             # a crisp fold between bands that turn
            d = abs((dirs[j] - dirs[j - 1] + math.pi) % math.tau - math.pi)
            if d > math.radians(sharp) or prof[j][3] != prof[j + 1][3]:
                for i in range(n):
                    e = p.bm.edges.get((b[i], b[(i + 1) % n]))
                    if e:
                        e.smooth = False


# --- bodywork ----------------------------------------------------------------------------------------------------------------
def pillow(p, outline, color, depth, r=0.35, steps=3, mat=PLASTIC, holes=(), side=None, crown=0.0, scale=1.0, hole_deep=None, hole_col=None):
    """A pressed shape with soft shoulders, like a tin toy or a moulded shell: outline in XZ, front at y = 0, depth to the back.
    The shoulder is r wide and catches the lamp. crown bulges the flank towards us. side: another colour for roof and bonnet."""
    before = p._begin()
    area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1] for i in range(len(outline)))
    pts = list(outline) if area > 0 else list(outline)[::-1]
    n = len(pts)
    rings = []
    if crown > 0:
        rings.append((r + max(r * 0.9, crown * 2.5), -crown))
    for j in range(steps + 1):
        f = math.pi / 2 * j / steps
        rings.append((r * (1 - math.sin(f)), r * (1 - math.cos(f))))
    rows = []
    for ins, y in rings:
        q = offset(pts, -ins) if ins > 1e-6 else pts
        rows.append([p.bm.verts.new((a[0], y, a[1])) for a in q])
    rows.append([p.bm.verts.new((a[0], depth, a[1])) for a in pts])
    # the flank
    edges = [p.bm.edges.new((rows[0][i], rows[0][(i + 1) % n])) for i in range(n)]
    hv = []
    y0 = rings[0][1]
    for h in holes:
        vs = [p.bm.verts.new((q[0], y0, q[1])) for q in h]
        hv.append(vs)
        edges += [p.bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    res = bmesh.ops.triangle_fill(p.bm, use_beauty=True, use_dissolve=False, edges=edges, normal=(0, -1, 0))
    faces = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
    if holes:
        faces = p._drop_holes(faces, [list(h) for h in holes])
    for f in faces:
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        f.smooth = crown > 0
    p._paint(faces, color, mat, scale, "xz")
    # shoulders and depth
    k = scale / METRES.get(mat, 1.0)
    run = [0.0]
    for i in range(n):
        run.append(run[-1] + math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]))
    for j in range(len(rows) - 1):
        a, b = rows[j], rows[j + 1]
        last = j == len(rows) - 2
        c = lin(side or color) if last or j >= len(rows) - 2 else lin(color)
        for i in range(n):
            m = (i + 1) % n
            f = p.bm.faces.new((a[i], b[i], b[m], a[m]))
            f.normal_update()
            f.smooth = True
            f[p.edge] = 0
            for l in f.loops:
                l[p.col] = (c[0], c[1], c[2], mat / 32.0)
                if last:
                    u = run[i + 1] if l.vert in (a[m], b[m]) else run[i]
                    l[p.uv].uv = (u * k, l.vert.co.y * k)
                else:
                    l[p.uv].uv = (l.vert.co.x * k, l.vert.co.z * k)
    # corners of the outline stay corners
    for i in range(n):
        d0 = Vector((pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        d1 = Vector((pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]))
        if d0.length > 1e-6 and d1.length > 1e-6 and d0.angle(d1) > math.radians(38):
            for j in range(len(rows) - 1):
                e = p.bm.edges.get((rows[j][i], rows[j + 1][i]))
                if e:
                    e.smooth = False
    # the reveal of a window: how thick the shell is
    if holes:
        t = hole_deep or 0.22
        hc = lin(hole_col or shade(color, 0.55))
        for vs in hv:
            ar = sum(vs[i].co.x * vs[(i + 1) % len(vs)].co.z - vs[(i + 1) % len(vs)].co.x * vs[i].co.z for i in range(len(vs)))
            idx = vs if ar < 0 else vs[::-1]
            bk = [p.bm.verts.new((v.co.x, v.co.y + t, v.co.z)) for v in idx]
            for i in range(len(idx)):
                m = (i + 1) % len(idx)
                f = p.bm.faces.new((idx[i], bk[i], bk[m], idx[m]))
                f.normal_update()
                f[p.edge] = 0
                for l in f.loops:
                    l[p.col] = (hc[0], hc[1], hc[2], mat / 32.0)
                    l[p.uv].uv = (l.vert.co.x * k, (l.vert.co.z + l.vert.co.y) * k)
    return p._end(before)


def inside(p, outline, color="#1b1626", y=0.9, mat=PAPER):
    """The dark behind an open window."""
    return p.sheet(outline, color, t=0, mat=mat).move(0, y, 0)


def groove(p, pts, y=-0.01, w=0.055, closed=False, dark="#15111f", light=None):
    """The gap round a door: a dark line, and beside it the edge that catches the lamp."""
    m = p.mark()
    p.band(pts, w, dark, y - 0.012, closed)
    if light:
        p.band([(a + w * 0.9, b - w * 0.9) for a, b in pts], w * 0.6, light, y - 0.010, closed)
    return p.group(m)


def rivets(p, pts, y=0.0, r=0.07, color=CHROME):
    m = p.mark()
    for x, z in pts:
        turned(p, [(r, 0.02), (r, -r * 0.4, shade(color, 0.8), TIN), (r * 0.6, -r * 0.8, color, TIN), (0, -r * 0.9, shade(color, 1.3), TIN)], 8, x, z, y)
    return p.group(m)


def underglow(p, x0, x1, color, z=0.32, y=0.35, r=0.07):
    return p.neon([(x0, z), (x1, z)], color, r=r, y=y, glow=9)


def floor_(p, x0, x1, z=0.62, h=0.42, d=2.4, color=KRAFT2, y=0.25, layers=1):
    """The frame everything is screwed to: one thickness of board, flutes towards us."""
    return p.slab(x1 - x0, d, h, color, layers=layers, joints=False, frame=0.06).move((x0 + x1) / 2, y, z)


def fender(p, x, z, r, a0=8, a1=172, wid=1.1, color="#d9322b", t=0.10, y=-0.35, mat=PLASTIC, lip=True, n=12):
    """A mudguard: an arch over the wheel, wid deep, with a rolled lip towards us."""
    m = p.mark()
    A = arc(r, a0, a1, n, x, z)
    B = arc(r + t, a0, a1, n, x, z)
    vs = []
    for (ax, az), (bx, bz) in zip(A, B):
        vs.append((p.bm.verts.new((ax, y, az)), p.bm.verts.new((bx, y, bz)), p.bm.verts.new((bx, y + wid, bz)), p.bm.verts.new((ax, y + wid, az))))
    c, c2 = lin(color), lin(shade(color, 0.5))
    k = 1.0 / METRES.get(mat, 1.0)
    run = 0.0
    for i in range(n):
        a, b = vs[i], vs[i + 1]
        l_ = (b[1].co - a[1].co).length
        for q, col in (((a[1], a[2], b[2], b[1]), c), ((a[0], a[1], b[1], b[0]), c), ((a[3], a[0], b[0], b[3]), c2)):
            f = p.bm.faces.new(q)
            f.normal_update()
            f.smooth = True
            f[p.edge] = 0
            for lo in f.loops:
                lo[p.col] = (col[0], col[1], col[2], mat / 32.0)
                lo[p.uv].uv = ((run + (l_ if lo.vert in b else 0)) * k, lo.vert.co.y * k)
        run += l_
    mid = Vector((x, 0, z))
    for v in vs:                                                   # normals must look away from the wheel
        for f in v[1].link_faces:
            c_ = f.calc_center_median()
            if abs(f.normal.y) < 0.3 and (c_ - mid).length > r + t * 0.6 and f.normal.dot(c_ - mid) < 0:
                f.normal_flip()
    if lip:
        p.wire([(q[0], y, q[1]) for q in arc(r + t * 0.5, a0, a1, n, x, z)], t * 0.85, shade(color, 1.18), mat, k=6)
    return p.group(m)


def bumper(p, x, z, d=2.6, r=0.17, color=CHROME, y=0.0, s=1, mat=TIN):
    """A bar across the nose, seen end on, with its bracket."""
    m = p.mark()
    p.box(0.5, 0.5, 0.14, shade(color, 0.6), mat=mat, bottom=True).move(x - s * 0.25, y + 0.55, z - 0.07)
    p.tube(r, d, color, 12, mat=mat, axis="Y", lid=shade(color, 1.2)).move(x, y - 0.12 + d, z)
    return p.group(m)


def pipe(p, pts, r=0.12, color=CHROME, mat=TIN, flare=1.5, y=0.0):
    """An exhaust: bent wire with an open mouth at the last point."""
    m = p.mark()
    P = [(q[0], y, q[1]) for q in pts]
    p.wire(P, r, color, mat, k=8)
    a, b = Vector(P[-2]), Vector(P[-1])
    d = (b - a).normalized()
    p.stick(b, b + d * r * 1.6, r, shade(color, 1.15), 8, mat, r2=r * flare)
    e = b + d * r * 1.62
    p.stick(e - d * 0.02, e, r * flare * 0.8, "#120e18", 8, PLASTIC)
    return p.group(m)


def leaf(p, x, z, w=1.5, color=STEEL, y=0.15):
    """A leaf spring under the frame."""
    m = p.mark()
    for i in range(3):
        k = w * (1 - i * 0.28) / 2
        p.wire([(x - k, y, z + 0.16 - i * 0.09), (x, y, z - i * 0.09 - 0.05), (x + k, y, z + 0.16 - i * 0.09)], 0.055, shade(color, 1.0 - i * 0.12), TIN, k=5)
    p.box(0.22, 0.3, 0.42, shade(color, 0.7), mat=TIN).move(x, y, z - 0.30)
    return p.group(m)


def coil(p, r=0.26, h=1.2, turns=5, w=0.055, color="#e0453a"):
    """A visible spring. Joint at its foot, h high; the game stretches it."""
    n = turns * 10
    pts = [(math.cos(math.tau * turns * i / n) * r, math.sin(math.tau * turns * i / n) * r, h * i / n) for i in range(n + 1)]
    return p.wire(pts, w, color, PLASTIC, k=5)


# --- light -------------------------------------------------------------------------------------------------------------------
def beam(p, x, z, long=9.0, w0=0.22, w1=2.6, color=LAMP_, s=1, y=0.1, power=0.42, drop=0.9):
    """Light in the dust in front of a lamp: a soft cone that fades out."""
    before = p._begin()
    c = [q * power for q in lin(color)]
    n = 5
    phase = 0.137
    rows = []
    for i in range(n + 1):
        u = i / n
        w = w0 + (w1 - w0) * u
        cx, cz = x + s * long * u, z - drop * u * u
        fade = (1 - u) ** 1.7
        rows.append(([p.gm.verts.new((cx, y, cz + q * w)) for q in (-1, 0, 1)], fade))
    for i in range(n):
        (a, fa), (b, fb) = rows[i], rows[i + 1]
        for j in (0, 1):
            f = p.gm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            for l in f.loops:
                in_a = l.vert in a
                k = (a if in_a else b).index(l.vert)
                e = fa if in_a else fb
                l[p.gcol] = (c[0] * e, c[1] * e, c[2] * e, 1.0)
                l[p.guv].uv = (0, k - 1)
                l[p.gaux].uv = (phase, 0.5)
    return p._end(before)


def headlamp(p, x, z, r=0.30, s=1, y=-0.05, color=LAMP_, shell=CHROME, long=9.0, power=0.42, mat=TIN, deep=0.55):
    """A lamp on the nose: a turned shell, a bright lens, its halo and its beam. s: which way it looks."""
    m = p.mark()
    lying(p, [(0.0, -deep * 0.9), (r * 0.45, -deep * 0.82, shade(shell, 0.8), mat), (r * 0.92, -deep * 0.25, shell, mat), (r * 1.10, 0.0, shell, mat), (r * 1.10, r * 0.22, shade(shell, 1.25), mat),
              (r * 0.92, r * 0.24, shade(shell, 0.8), mat)], 14, s, x, y + r * 0.9, z)
    lying(p, [(0.0, 0.0), (r * 0.92, r * 0.20, color, NEON), (r * 0.60, r * 0.46, color, NEON), (0, r * 0.56, color, NEON)], 12, s, x, y + r * 0.9, z)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(x + s * r * 0.4, z, r * 4.2, color, y - 0.05, 14, 0.9, 0.137)
    if long:
        beam(p, x + s * r * 0.3, z, long, r * 0.7, long * 0.24, color, s, y + r * 0.9, power)
    return p.group(m)


def taillamp(p, x, z, w=0.16, h=0.42, y=-0.04, color="#ff2a22", glow=1.4):
    m = p.mark()
    p.sheet(rrect(w * 1.5, h * 1.2, w * 0.5, x, z - h * 0.1, n=2), CHROME, t=0.10, mat=TIN, bevel=0.03).move(0, y - 0.02, 0)
    p.sheet(rrect(w, h, w * 0.4, x, z, n=2), color, t=0.10, mat=NEON, bevel=0.03).move(0, y - 0.07, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(x, z + h / 2, glow, color, y - 0.12, 12, 0.55, 0.137)
    return p.group(m)


def brakelight(p, r=0.16, color="#ff2018", glow=2.6):
    """A loose part, how="brake": only light, laid over the tail lamp when somebody brakes. Joint in its middle."""
    p.ball(r, color, 8, 4, NEON, z1=0.5).turn(90, "X")
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(0, 0, glow, color, -r, 14, 1.0, 0.137)
    return p


# --- wheels ------------------------------------------------------------------------------------------------------------------
def tyre(p, r, w=0.7, inner=None, color=SOOT2, wall=None, tread="block", n=30, blocks=22):
    """The tyre alone. Returns the radius that is left for the hub. tread: block, board (a strip of corrugated board), band (rubber bands), plain."""
    k = inner or r * 0.66
    h = w / 2
    wall = wall or color
    tm = {"board": (CORE, EDGE), "band": (color, KNIT)}.get(tread, (color, PLASTIC))
    s0 = r - r * 0.075
    turned(p, [(s0, h), (r, h * 0.62, shade(color, 0.7), PLASTIC), (r, -h * 0.62, tm[0], tm[1]), (s0, -h, shade(wall, 1.5), PLASTIC), ((s0 + k) / 2, -h * 1.10, wall, PLASTIC),
               (k * 1.05, -h * 1.0, shade(wall, 1.25), PLASTIC), (k, -h * 0.55, shade(wall, 0.6), PLASTIC)], n)
    if tread == "block":
        for i in range(blocks):
            a = math.tau * i / blocks
            m = p.mark()
            p.box(r * 0.13, w * 0.98, r * 0.06, shade(color, 1.35), mat=PLASTIC).move(0, 0, r * 0.985)
            p.group(m).turn(math.degrees(a), "Y")
    elif tread == "band":
        for i in range(3):
            p.wire([(math.cos(q) * r * 1.005, -h * 0.5 + i * h * 0.5, math.sin(q) * r * 1.005) for q in [math.tau * j / 24 for j in range(24)]], w * 0.05, ("#d9322b", "#f0b429", "#2f8fd0")[i], PLASTIC, closed=True, k=5)
    return k


def hub_plate(p, r, w, color, mat=TIN, n=26, dish=0.10, y=None):
    """A plain dished plate that closes the wheel."""
    y = -w * 0.30 if y is None else y
    turned(p, [(r, y + 0.10), (r * 0.98, y, shade(color, 0.7), mat), (r * 0.80, y - dish * 0.3, color, mat), (r * 0.42, y + dish, shade(color, 0.85), mat), (r * 0.30, y + dish * 0.2, shade(color, 1.2), mat), (0, y - dish * 0.2, shade(color, 1.1), mat)], n)
    return p


def nuts(p, r, n=5, y=0.0, size=0.07, color=CHROME):
    for i in range(n):
        a = math.tau * i / n + 0.3
        p.sheet(circle(size, 6, math.cos(a) * r, math.sin(a) * r, a0=a), color, t=size, mat=TIN, bevel=size * 0.25).move(0, y - size, 0)
    return p


# --- people -------------------------------------------------------------------------------------------------------------------
def steering(p, x, z, s=1, y=0.55, color="#2a2636", glove="#efe3c8"):
    """A wheel on its column and two gloves on it."""
    m = p.mark()
    p.stick((x + s * 0.55, y, z - 0.55), (x, y, z), 0.05, CHROME, 6, TIN)
    n = 16
    c = [(x + s * 0.12 * math.cos(math.tau * i / n) * 0.8, y + math.sin(math.tau * i / n) * 0.36, z + 0.36 * math.cos(math.tau * i / n)) for i in range(n)]
    p.wire(c, 0.05, color, PLASTIC, closed=True, k=6)
    for q in (-1, 1):
        p.ball(0.15, glove, 9, 6, KNIT).move(x + s * 0.05, y + q * 0.30, z + 0.14)
    return p.group(m)


def face(p, r, z, y, iris="#2f7bff", gap=1.0, size=0.42, grin=None, look=0.12, s=1):
    """Two eyes of different size, turned a little in driving direction, and maybe a mouth."""
    e1, e2 = r * size, r * size * 0.82
    p.eye(s * (look * r + gap * r * 0.40), z, e1, y, iris)
    p.eye(s * (look * r - gap * r * 0.46), z + r * 0.06, e2, y + 0.02, iris)
    if grin:
        p.printed(grin, s * look * r, z - r * 0.72, r * 0.50, y - 0.03, 0, KRAFT)
    return p


def cork_man(p, r=0.52, h=1.15, iris="#19a37a", s=1, grin="mouth_grin", color="#c79a5e"):
    """Head of cork, straight out of the bottle. Joint at the neck."""
    spun(p, [(0, 0.0), (r * 0.84, 0.0, shade(color, 0.7), CORK), (r * 0.90, 0.05, color, CORK), (r, h * 0.92, color, CORK), (r * 0.93, h, shade(color, 1.15), CORK), (0, h, shade(color, 1.2), CORK)], 18)
    face(p, r, h * 0.62, -r * 0.93, iris, s=s, grin=grin)
    return p


def sock_man(p, r=0.55, h=1.3, iris="#e23b2e", s=1, color="#3b9fb0", heel="#f0b429"):
    """A sock with opinions: rolled neck, a mouth that is the fold of the toe. Joint at the neck."""
    p.tube(r * 0.72, h * 0.55, color, 16, r2=r * 0.80, mat=KNIT, open_=True)
    p.tube(r * 0.80, 0.16, shade(color, 0.7), 16, mat=KNIT, open_=True).move(0, 0, 0.02)
    p.ball(r, color, 18, 11, KNIT, squash=0.92).move(0, 0, h * 0.62)
    p.ball(r * 0.62, shade(color, 1.08), 16, 9, KNIT, squash=0.62).move(s * r * 0.62, -r * 0.18, h * 0.48)
    p.sheet(smooth([(-r * 0.35, 0.02), (r * 0.62, 0.05), (r * 0.60, -0.03), (-r * 0.30, -0.07)], 1), "#b81f38", t=0.06, mat=PAPER).move(s * r * 0.62, -r * 0.80, h * 0.46)
    p.ball(r * 0.34, heel, 12, 7, KNIT).move(-s * r * 0.72, -r * 0.1, h * 0.42)
    face(p, r, h * 0.86, -r * 0.78, iris, gap=0.9, size=0.40, s=s)
    return p


def peg_man(p, h=1.5, iris="#a04dff", s=1, color="#e2b26e", scarf="#d9322b"):
    """A clothes peg: long head, small eyes, a scarf. Joint at the neck."""
    p.sheet([(-0.30, 0), (-0.05, 0), (-0.05, h * 0.42), (0.05, h * 0.42), (0.05, 0), (0.30, 0), (0.32, h * 0.72), (0.20, h), (-0.20, h), (-0.32, h * 0.72)], color, t=0.5, mat=WOOD, bevel=0.09).move(0, -0.25, 0)
    p.wire([(-0.36, -0.28, h * 0.44), (0.36, -0.28, h * 0.44)], 0.045, CHROME, TIN)
    face(p, 0.36, h * 0.70, -0.27, iris, gap=1.0, size=0.46, s=s)
    p.tube(0.40, 0.24, scarf, 14, mat=KNIT).move(0, 0, 0.0)
    return p


def spool_man(p, r=0.5, h=1.05, iris="#ffa51f", s=1, thread="#e3367d", wood="#c98d4a"):
    """An empty reel of thread, not quite empty. Joint at the neck."""
    spun(p, [(0, 0), (r * 0.98, 0.0, shade(wood, 0.7), WOOD), (r, 0.16, wood, WOOD), (r * 0.80, 0.18, shade(wood, 1.2), WOOD), (r * 0.86, h * 0.5, thread, KNIT), (r * 0.80, h - 0.18, thread, KNIT), (r, h - 0.16, shade(wood, 0.8), WOOD), (r * 0.98, h, wood, WOOD), (0, h, shade(wood, 1.2), WOOD)], 18)
    face(p, r, h * 0.52, -r * 0.84, iris, s=s, size=0.44)
    return p


def cup_hat(p, z, r=0.34, h=0.42, color="#d9322b", brim=1.35, mat=PAPER, tilt=8):
    """A paper cup for a hat."""
    m = p.mark()
    p.tube(r * brim, 0.07, shade(color, 1.15), 16, mat=mat)
    p.tube(r, h, color, 16, r2=r * 0.8, mat=mat)
    return p.group(m).turn(tilt, "Y").move(0, 0, z)


def flat_cap(p, z, r=0.56, color="#4d4664", s=1, mat=TARTAN):
    m = p.mark()
    p.ball(r, color, 16, 5, mat, squash=0.55, z1=0.5)
    p.sheet(circle(r * 0.62, 16, s * r * 0.75, 0, sq=0.5), shade(color, 0.7), t=0.10, mat=mat, bevel=0.03).turn(78, "X").move(0, -r * 0.30, 0.04)
    p.ball(0.07, shade(color, 1.3), 8, 5, PLASTIC).move(0, 0, r * 0.55)
    return p.group(m).turn(-s * 6, "Y").move(0, 0, z)


def cans(p, r, z, color=PINK, y=0.0):
    """Headphones on a head of radius r whose ears are at z."""
    m = p.mark()
    p.wire([(q[0], y, q[1]) for q in arc(r * 1.12, 0, 180, 12, 0, z)], 0.07, "#2a2636", PLASTIC, k=6)
    turned(p, [(r * 0.50, 0.2), (r * 0.52, -0.05, "#2a2636", PLASTIC), (r * 0.46, -0.16, color, KNIT), (0, -0.20, shade(color, 0.8), PLASTIC)], 14, 0, 0, 0).turn(-68, "Z").move(-r * 1.02, y - r * 0.12, z)
    turned(p, [(r * 0.50, 0.2), (r * 0.52, -0.05, "#2a2636", PLASTIC), (r * 0.46, -0.16, color, KNIT), (0, -0.20, shade(color, 0.8), PLASTIC)], 14, 0, 0, 0).turn(68, "Z").move(r * 1.02, y - r * 0.12, z)
    return p.group(m)


def aerial(p, h=2.4, color=CHROME, flag=None, ball="#ff3b30", r=0.035):
    """A loose part, how="whip": a rod with something on top. Joint at its foot."""
    p.tube(0.09, 0.14, "#2a2636", 8, mat=PLASTIC)
    p.stick((0, 0, 0.1), (0, 0, h), r, color, 5, TIN, r2=r * 0.6)
    if flag:
        p.sheet([(0.02, h * 0.98), (0.02, h * 0.70), (-0.95, h * 0.86)][::-1], flag, t=0.03, mat=PAPER, bevel=0).move(0, -0.03, 0)
    if ball:
        p.ball(0.10, ball, 9, 6, PLASTIC).move(0, 0, h)
    return p


# --- for the game -----------------------------------------------------------------------------------------------------------------
def write_rigs(district, rigs):
    """RIGS -> game/scripts/world/fleets/<district>.gd. Blender (x, y, z) is Godot (x, z, -y)."""
    def gd(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, (int, float)):
            return ("%.4f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
        if isinstance(v, str):
            return 'Color("%s")' % v if v.startswith("#") else '"%s"' % v
        if isinstance(v, (list, tuple)):
            return "[" + ", ".join(gd(q) for q in v) + "]"
        if isinstance(v, dict):
            return "{" + ", ".join('"%s": %s' % (k, gd(q)) for k, q in v.items()) + "}"
        if isinstance(v, At):
            return "Vector3(%s, %s, %s)" % tuple(("%.3f" % q).rstrip("0").rstrip(".").replace("-0", "0") if abs(q) < 5e-4 else ("%.3f" % q).rstrip("0").rstrip(".") for q in (v.x, v.z, -v.y))
        raise TypeError(v)

    out = ["## Written by art/wheels.py from RIGS in art/%s_v.py. Do not edit: change it there." % district, "const RIGS := {"]
    for name, r in rigs.items():
        q = dict(r)
        parts = q.pop("parts", [])
        q["track"] = [-t for t in q.get("track", (-0.1, 1.9))]
        axles = q.pop("axles")
        wheels = q.pop("wheels", "")
        q["axles"] = [[float(a[0]), float(a[1])] for a in axles]
        q["wheels"] = list(wheels) if isinstance(wheels, (list, tuple)) else [wheels] * len(axles)
        if "puff" in q:
            q["puff"] = At(*q["puff"])
        out.append('\t"%s": {' % name)
        for k, v in q.items():
            out.append('\t\t"%s": %s,' % (k, gd(v)))
        out.append('\t\t"parts": [')
        for piece, at, how, *more in parts:
            d = {"piece": piece, "at": At(*at), "how": how, **(more[0] if more else {})}
            out.append("\t\t\t" + gd(d) + ",")
        out.append("\t\t],")
        out.append("\t},")
    out.append("}")
    here = os.path.dirname(os.path.abspath(__file__))
    folder = os.path.join(here, "..", "game", "scripts", "world", "fleets")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, district + ".gd"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("RIGS", district, len(rigs))


class At:
    """A place on a vehicle, in Blender's axes."""
    def __init__(self, x, y, z):
        self.x, self.y, self.z = float(x), float(y), float(z)
