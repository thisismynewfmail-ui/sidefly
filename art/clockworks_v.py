"""World 5, vehicles: what runs on the rails of The Clockworks.

Near rails, to the right, goods: a kettle that lives on its own steam, a tape measure that cannot keep its tape in, a stapler
somebody is trying to ride, a wagon that knits, and a cuckoo clock whose cuckoo sells the tickets.
Far rails, to the left, the express: a clockwork mouse after a piece of cheese on a rod, towing the rest of the cheese on
the trap it came out of. Behind it whoever is allowed on the line: two corks on a seesaw, a sewing machine in a hurry.
In the air: time, flying.

z = 0 is the top of the rail (0.46 m above the street). The wheels of every vehicle stand on y = 0.22 and y = 3.02: with the
lanes at z = -6.8 and -12.6 that is where the rails are (works_deck in clockworks.py).

Most of what moves here goes with the wheels. "how" is what Rig knows, or one of these, which districts/clockworks.gd adds:
  crank   there and back in time with the wheels: r of the wheel (or gear in turns per metre), phase, by = (x, z), amp = radians
  conrod  from a crank pin to something that slides: axle, rr, phase, long, line = height it slides at; slide: what slides
  seesaw  a beam moved by a crank below it: axle, rr, phase, arm, long; tie: the rod between the two
  load    runs along the deck when the train brakes or climbs: lo, hi, hz, damp
  coil_up a reel that winds up what "load" number of pulls out: r
  jaw     a lid on a hinge that snaps at every rail joint: lo, hi, hz, kick      lid  jumps when there is steam under it
  dial    the needle of a gauge that shows how hard the engine works: lo, hi
  top     turns about an upright pin: gear, idle                                 bogie  follows two axles: axles = (i, j)
  link    the coupling, from hook to hook: long, back = it was built from the hook of the one in front
"on": number of the loose part it sits on; stay = (from, to): it slides on that rather than leave this stretch. hooks=(left, right) says where a vehicle has its hooks. rod knows "to" as well: the
axle its other end is on. Without that script they all stay where they are at rest.
"""
from wheels import *
import clockworks as C
from clockworks_x import links, dot

IR, IR2, IR3, OX, BR, BR2, MANILA, CU = C.IR, C.IR2, C.IR3, C.OX, C.BR, C.BR2, C.MANILA, C.CU
OR, LI, CR, WARM = C.OR, C.LI, C.CR, C.WARM
TEAL, TEAL2 = "#1fa3a6", "#12686f"                      # enamel of the kettle
CREAMY, CREAMY2 = "#ecdcb6", "#cdb98c"
RED, RED2 = "#d8352b", "#8e1f1c"
COB, COB2 = "#2a5bd0", "#1a3a8c"                        # the tape measure
ROSE, ROSE2 = "#ea5f9d", "#a8356c"                      # the stapler
JADE, JADE2 = "#2f9e5c", "#1d6b45"                      # the sewing machine
LILA, LILA2 = "#aab8e8", "#6f7cb6"                      # the mouse
CHEESE, CHEESE2, WAX = "#ffcb3f", "#dd9a20", "#cf3527"
BIRCH, RULER = "#e6c48c", "#f2b93b"
NIGHT = "#23202e"
NEAR, FAR_, MID = 0.22, 3.02, 1.62                      # y of the rails, and of the middle between them
HOOK = 0.98                                             # height of every hook
CLIP = 1.80                                             # from hook to hook


# --- what they all have ----------------------------------------------------------------------------------------------------
def boss(p, x, z, r, y0, y1, color=CHROME, n=10, mat=TIN, dome=0.0):
    """A round bar pointing at us, from y0 (back) to y1 (front)."""
    prof = [(r, 0.0), (r, y1 - y0 + r * 0.25, color, mat), (r * 0.75, y1 - y0, shade(color, 1.2), mat), (0, y1 - y0 - dome, shade(color, 1.1), mat)]
    return turned(p, prof, n, x, z, y0)


def flanged(p, r, w=0.34, rim=0.14, n=30, face="#8f95a6", tread="#d3d7e2"):
    """The tyre of a rail wheel: a bright tread, a flange behind it. Returns the radius left for whatever holds it."""
    h = w / 2
    k = r - rim
    turned(p, [(r + 0.09, h + 0.06), (r + 0.09, h - 0.02, shade(face, 0.8), TIN), (r + 0.005, h - 0.06, tread, TIN), (r, -h + 0.03, tread, TIN), (r - 0.03, -h, shade(face, 1.25), TIN),
               (k, -h, face, TIN), (k - 0.01, h, shade(face, 0.35), TIN)], n, sharp=20)
    return k


def spokes(p, k, n, color, y=-0.10, t=0.14, hub=0.26, rim=0.90, gap=9, mat=PLASTIC, turn=0.0, bevel=0.03):
    """A wheel cut from one sheet. k its radius, hub and rim as shares of it."""
    w = 360 / n
    holes = [C.sector(k * hub * 1.25, k * rim, turn + w * i + gap, turn + w * (i + 1) - gap, 4, soft=gap * 0.9) for i in range(n)]
    return p.sheet(circle(k + 0.02, 28), color, t=t, mat=mat, holes=holes, bevel=bevel).move(0, y, 0)


def tack(p, x, z, s=1, y=NEAR + 0.25, color=RED, long=0.34):
    """A buffer: a drawing pin on a spring. s = 1 looks to the right."""
    m = p.mark()
    lying(p, [(0.055, -0.10), (0.055, long * 0.72, CHROME, TIN)], 6, s, x, y, z)
    q = 9
    p.wire([(x + s * long * 0.62 * i / (3 * q), y + math.cos(math.tau * i / q) * 0.115, z + math.sin(math.tau * i / q) * 0.115) for i in range(3 * q + 1)], 0.022, STEEL, TIN, k=3)
    lying(p, [(0.0, long * 0.55), (0.24, long * 0.62, shade(color, 0.7), PLASTIC), (0.27, long * 0.74, color, PLASTIC), (0.20, long * 0.94, color, PLASTIC), (0, long, shade(color, 1.25), PLASTIC)], 12, s, x, y, z)
    return p.group(m)


def hook(p, x, z=HOOK, s=1, y=-0.10):
    """What a coupling hangs on: a round-headed nail in a plate."""
    m = p.mark()
    p.sheet(rrect(0.50, 0.44, 0.10, x - s * 0.04, z - 0.22, 2), IR2, t=0.08, mat=TIN, bevel=0.02).move(0, y + 0.06, 0)
    boss(p, x, z, 0.075, y + 0.06, y - 0.12, CHROME, 8)
    turned(p, [(0.14, 0.03), (0.14, -0.01, CHROME, TIN), (0.08, -0.06, shade(CHROME, 1.2), TIN), (0, -0.07, shade(CHROME, 1.2), TIN)], 10, x, z, y - 0.12)
    return p.group(m)


def screws(p, pts, y=0.0, r=0.06, color=CHROME):
    """Rows of domes that take their light from the lamp alone: hundreds of them cost no light map."""
    m = p.mark()
    for x, z in pts:
        C.rivet(p, x, z, r, y, color, 5)
    return p.group(m)


def row(x0, x1, z, n):
    return [(x0 + (x1 - x0) * i / max(1, n - 1), z) for i in range(n)]


def sill(p, x0, x1, z=1.10, h=0.36, color=KRAFT2, y=0.02, d=3.2):
    """The floor of a wagon: one thickness of board, flutes towards us, and the dark of its underside."""
    p.slab(x1 - x0, d, h, color, layers=1, joints=False, frame=0.05).move((x0 + x1) / 2, y, z)
    p.box(x1 - x0 - 1.0, 1.7, 0.34, IR3, bottom=True).move((x0 + x1) / 2, MID, z - 0.34)
    return p


def wait_live(p):
    """Turns on an upright pin: lit by the lamp as it goes, not from the light map."""
    for f in p.bm.faces:
        if f[p.edge] == 0:
            f[p.edge] = 1
    return p


def speckle(p, prof, n, color, x=0.0, y=0.0, z=0.0, r=(0.03, 0.07), seed=1):
    """Specks in the enamel of a spun thing: little flat dots lying on its surface, on the side we see."""
    rnd = random.Random(seed)
    for _ in range(n):
        j = rnd.randrange(1, len(prof))
        a, b = prof[j - 1], prof[j]
        t = rnd.random()
        R, h = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        al = -math.pi / 2 + rnd.uniform(-1.25, 1.25)
        nr, nz = (b[1] - a[1]), -(b[0] - a[0])
        l = math.hypot(nr, nz) or 1.0
        N = Vector((math.cos(al) * nr / l, math.sin(al) * nr / l, nz / l))
        c = Vector((x + math.cos(al) * R, y + math.sin(al) * R, z + h)) + N * 0.012
        u = Vector((-math.sin(al), math.cos(al), 0))
        v = N.cross(u)
        q = rnd.uniform(*r)
        f = p.bm.faces.new([p.bm.verts.new(c + (u * math.cos(math.tau * i / 5) + v * math.sin(math.tau * i / 5) * rnd.uniform(0.6, 1.0)) * q) for i in range(5)])
        f.normal_update()
        if f.normal.dot(N) < 0:
            f.normal_flip()
        p._paint((f,), color, PLASTIC, 1.0, edge=True)
    return p


def flame(p, x, z, s, y, deg=0.0):
    """A little flame cut from tissue paper."""
    o = smooth([(-0.16, 0), (0.16, 0), (0.24, 0.24), (0.10, 0.46), (0.02, 0.80), (-0.12, 0.44), (-0.24, 0.22)], 1)
    m = p.mark()
    p.sheet(shift(o, 0, 0, s), "#ff5a10", t=0, mat=PULSE)
    p.sheet(shift(o, 0, 0.02 * s, s * 0.58), "#ffd04a", t=0, mat=NEON).move(0, -0.03, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (0.05, 0.5)
    p.group(m)
    return p.turn(deg, "Y").move(x, y, z)


def shell(p, st, paint, n=16, a0=-88.0, a1=122.0, y=MID, full=0.88):
    """A body blown up like a tin toy. st: stations from left to right, (x, middle, up, down, half as deep). paint(i, a) gives
    (colour, material) for the patch between stations i and i + 1 at the angle a: -90 below, 0 towards us, 90 on top."""
    before = p._begin()
    pw = lambda v: math.copysign(abs(v) ** full, v)
    rows = []
    for x, zc, up, dn, d in st:
        rows.append([p.bm.verts.new((x, y - pw(math.cos(math.radians(a0 + (a1 - a0) * j / n))) * d, zc + pw(math.sin(math.radians(a0 + (a1 - a0) * j / n))) * (up if a0 + (a1 - a0) * j / n > 0 else dn))) for j in range(n + 1)])
    for i in range(len(st) - 1):
        for j in range(n):
            a = a0 + (a1 - a0) * (j + 0.5) / n
            c_, mat = paint(i, a)
            f = p.bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            f.normal_update()
            f.smooth = True
            f[p.edge] = 0
            c = lin(c_)
            k = 1.0 / METRES.get(mat, 1.0)
            for l in f.loops:
                l[p.col] = (c[0], c[1], c[2], mat / 32.0)
                l[p.uv].uv = (l.vert.co.x * k, (l.vert.co.z + l.vert.co.y * 0.6) * k)
    p._end(before)
    mid = Vector((0, y, 0))
    for f in {f for v in p.last for f in v.link_faces}:
        c = f.calc_center_median()
        i = min(range(len(st)), key=lambda q: abs(st[q][0] - c.x))
        if f.normal.dot(c - Vector((c.x, y, st[i][1]))) < 0:
            f.normal_flip()
    return p


def shell_y(st, x, z, y=MID, full=0.88):
    """How far out such a body is at a place."""
    for a, b in zip(st, st[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            _, zc, up, dn, d = [u + (v - u) * t for u, v in zip(a, b)]
            s = min(1.0, abs(z - zc) / (up if z > zc else dn)) ** (1.0 / full)
            return y - max(0.0, 1.0 - s * s) ** (0.5 * full) * d
    return y


# --- pressed shapes with tight corners ------------------------------------------------------------------------------------------
def shrink(pts, d):
    """An outline (counter-clockwise) moved inwards by d, point for point. Where a corner is too tight for that, its points
    meet where the neighbours do, instead of turning inside out."""
    n = len(pts)
    P = [Vector(q) for q in pts]
    if d < 1e-6:
        return P
    way = [(P[(i + 1) % n] - P[i]).normalized() for i in range(n)]
    base = [P[i] + Vector((-way[i].y, way[i].x)) * d for i in range(n)]

    def meet(a, b):
        det = way[a].x * way[b].y - way[a].y * way[b].x
        if abs(det) < 0.02:
            i = (a + 1) % n
            q = way[a] + way[b]
            return P[i] + Vector((-q.y, q.x)).normalized() * d if (a + 1) % n == b else (base[a] + base[b]) / 2
        w = base[b] - base[a]
        return base[a] + way[a] * ((w.x * way[b].y - w.y * way[b].x) / det)

    alive = list(range(n))
    while len(alive) > 3:
        at = [meet(alive[k - 1], alive[k]) for k in range(len(alive))]
        run = [(at[(k + 1) % len(alive)] - at[k]).dot(way[alive[k]]) for k in range(len(alive))]
        k = min(range(len(alive)), key=lambda j: run[j])
        if run[k] > 1e-4:
            break
        alive.pop(k)
    at = {alive[k]: meet(alive[k - 1], alive[k]) for k in range(len(alive))}
    out = []
    for i in range(n):
        j = i
        while j % n not in at:
            j += 1
        out.append(at[j % n])
    return out


def pillow(p, outline, color, depth, r=0.35, steps=3, mat=PLASTIC, holes=(), side=None, crown=0.0, hole_deep=0.22, hole_col=None):
    """wheels.pillow for outlines with tight corners: soft shoulders r wide, crown bulges the flank towards us."""
    before = p._begin()
    area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1] for i in range(len(outline)))
    pts = list(outline) if area > 0 else list(outline)[::-1]
    n = len(pts)
    rings = [(r + max(r * 0.9, crown * 2.5), -crown)] if crown > 0 else []
    rings += [(r * (1 - math.sin(math.pi / 2 * j / steps)), r * (1 - math.cos(math.pi / 2 * j / steps))) for j in range(steps + 1)]
    rows = []
    for ins, y in rings + [(0.0, depth)]:
        rowv = []
        q = shrink(pts, ins)
        for i, c in enumerate(q):
            same = next((v for v in (rowv[-1:] + rowv[:1]) if (v.co.x - c.x) ** 2 + (v.co.z - c.y) ** 2 < 1e-7), None)
            rowv.append(same or p.bm.verts.new((c.x, y, c.y)))
        rows.append(rowv)
    k = 1.0 / METRES.get(mat, 1.0)

    def paint(f, col, uv):
        f.normal_update()
        f[p.edge] = 0
        c = lin(col)
        for l in f.loops:
            l[p.col] = (c[0], c[1], c[2], mat / 32.0)
            l[p.uv].uv = uv(l.vert)

    # the flank
    ring = [v for i, v in enumerate(rows[0]) if v is not rows[0][i - 1]]
    edges = [p.bm.edges.new((ring[i], ring[(i + 1) % len(ring)])) for i in range(len(ring))]
    hv = []
    for h in holes:
        vs = [p.bm.verts.new((q[0], rings[0][1], q[1])) for q in h]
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
        paint(f, color, lambda v: (v.co.x * k, v.co.z * k))
    # shoulders and depth
    run = [0.0]
    for i in range(n):
        run.append(run[-1] + math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]))
    for j in range(len(rows) - 1):
        a, b = rows[j], rows[j + 1]
        last = j == len(rows) - 2
        for i in range(n):
            m = (i + 1) % n
            vs = []
            for v in (a[i], b[i], b[m], a[m]):
                if v not in vs:
                    vs.append(v)
            if len(vs) < 3:
                continue
            f = p.bm.faces.new(vs)
            f.smooth = True
            right = (a[m], b[m])
            paint(f, (side or color) if last else color, (lambda v, i=i, right=right: ((run[i + 1] if v in right else run[i]) * k, v.co.y * k)) if last else (lambda v: (v.co.x * k, v.co.z * k)))
    for i in range(n):                                              # corners of the outline stay corners
        d0, d1 = Vector(pts[i]) - Vector(pts[i - 1]), Vector(pts[(i + 1) % n]) - Vector(pts[i])
        if d0.length > 1e-6 and d1.length > 1e-6 and d0.angle(d1) > math.radians(38):
            for a, b in zip(rows, rows[1:]):
                e = p.bm.edges.get((a[i], b[i])) if a[i] is not b[i] else None
                if e:
                    e.smooth = False
    # how thick the shell is, seen in its holes
    for vs in hv:
        ar = sum(vs[i].co.x * vs[(i + 1) % len(vs)].co.z - vs[(i + 1) % len(vs)].co.x * vs[i].co.z for i in range(len(vs)))
        idx = vs if ar < 0 else vs[::-1]
        bk = [p.bm.verts.new((v.co.x, v.co.y + hole_deep, v.co.z)) for v in idx]
        for i in range(len(idx)):
            m = (i + 1) % len(idx)
            paint(p.bm.faces.new((idx[i], bk[i], bk[m], idx[m])), hole_col or shade(color, 0.55), lambda v: (v.co.x * k, (v.co.z + v.co.y) * k))
    return p._end(before)


def strip(p, pts, width, color, t, mat=CARD, y=0.0):
    """kit.strip with both ends closed: the one at pts[0] is open there, and one sees it when the vehicle is at the edge of the screen."""
    before = p._begin()
    p.strip(pts, width, color, t, mat, y=y)
    a, b = Vector(pts[0]), Vector(pts[1])
    d = (b - a).normalized() * t
    vs = [p.bm.verts.new(q) for q in ((a.x, y, a.y), (a.x - d.y, y, a.y + d.x), (a.x - d.y, y + width, a.y + d.x), (a.x, y + width, a.y))]
    p._paint((p.bm.faces.new(vs),), color, mat, edge=True)
    return p._end(before)


def walls(p, outline, color, y0, y1, mat=PAPER):
    """The room behind a window, from y0 back to y1: what one sees of it from the side. Its faces look in."""
    before = p._begin()
    n = len(outline)
    area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    pts = list(outline) if area > 0 else list(outline)[::-1]
    a, b = ([p.bm.verts.new((q[0], y, q[1])) for q in pts] for y in (y0, y1))
    p._paint([p.bm.faces.new((a[(i + 1) % n], b[(i + 1) % n], b[i], a[i])) for i in range(n)], color, mat)
    return p._end(before)


# --- wheels ------------------------------------------------------------------------------------------------------------------
def cv_w_drive():
    """A driving wheel: seven red spokes, a weight on one side, the crank pin on the other. r = 1.0, pin at 0.46."""
    p = Piece(1001)
    k = flanged(p, 1.0, 0.34, 0.15, 32)
    spokes(p, k, 7, RED, -0.12, 0.17, 0.30, 0.88, 8, turn=360 / 14)
    p.sheet(C.sector(k * 0.50, k * 0.97, 130, 230, 7), shade(RED, 0.72), t=0.10, mat=PLASTIC, bevel=0.03).move(0, -0.18, 0)
    screws(p, [(math.cos(math.radians(a)) * 0.66, math.sin(math.radians(a)) * 0.66) for a in (150, 180, 210)], -0.18, 0.05, BR)
    turned(p, [(0.27, -0.10), (0.27, -0.21, RED, PLASTIC), (0.19, -0.24, BR, TIN), (0.13, -0.29, BR, TIN), (0, -0.30, shade(BR, 1.3), TIN)], 14)
    p.sheet([(-0.10, -0.16), (0.46, -0.15), (0.58, 0), (0.46, 0.15), (-0.10, 0.16)], shade(RED, 0.85), t=0.08, mat=PLASTIC, bevel=0.02).move(0, -0.19, 0)
    boss(p, 0.46, 0, 0.09, -0.15, -0.42, CHROME, 8)
    p.sheet(circle(0.13, 6, 0.46, 0), BR, t=0.07, mat=TIN, bevel=0.02).move(0, -0.49, 0)
    return p


def cv_w_goods():
    """A wheel off a clock in a steel tyre: four crossings of brass, one odd screw. r = 0.66."""
    p = Piece(1002)
    k = flanged(p, 0.66, 0.30, 0.10, 26)
    p.sheet(circle(k, 20), "#1d1a26", t=0, mat=PAPER).move(0, 0.06, 0)
    holes = [C.sector(k * 0.36, k * 0.74, 90 * i + 13, 90 * i + 77, 3, soft=6) for i in range(4)]
    p.sheet(cog(k + 0.01, 16, 0.055), "#e0ab45", t=0.09, mat=TIN, holes=holes, bevel=0.02).move(0, -0.10, 0)
    turned(p, [(0.17, -0.08), (0.16, -0.17, CHROME, TIN), (0.09, -0.21, shade(CHROME, 1.2), TIN), (0, -0.21, shade(CHROME, 1.2), TIN)], 10)
    p.sheet(circle(0.055, 8, 0.0, k * 0.86), "#d8352b", t=0.05, mat=PLASTIC, bevel=0.0).move(0, -0.15, 0)
    return p


def cv_w_button():
    """A coat button with a flange, sewn on. r = 0.70."""
    p = Piece(1003)
    k = flanged(p, 0.70, 0.30, 0.07, 26)
    c = "#ef6a3a"
    turned(p, [(k, -0.06), (k * 0.99, -0.17, shade(c, 0.8), PLASTIC), (k * 0.84, -0.21, c, PLASTIC), (k * 0.70, -0.13, shade(c, 0.85), PLASTIC), (0, -0.11, c, PLASTIC)], 24)
    for a in (45, 135, 225, 315):
        q = (math.cos(math.radians(a)) * 0.17, math.sin(math.radians(a)) * 0.17)
        p.sheet(circle(0.075, 8, *q), "#1b1418", t=0, mat=PLASTIC).move(0, -0.128, 0)
    for a, d in ((45, 0.0), (135, 0.02)):
        q = (math.cos(math.radians(a)) * 0.17, math.sin(math.radians(a)) * 0.17)
        p.wire([(q[0], -0.12, q[1]), (q[0] * 0.5, -0.20 - d, q[1] * 0.5), (-q[0] * 0.5, -0.20 - d, -q[1] * 0.5), (-q[0], -0.12, -q[1])], 0.038, CREAM, PAPER, k=4)
    return p


# --- iron that connects ---------------------------------------------------------------------------------------------------------
def ring_spanner(L, r=0.20, w=0.085):
    """Outline of a flat bar with an eye at both ends, from (0, 0) to (L, 0)."""
    a0 = math.degrees(math.asin(w / r))
    return arc(r, a0, 360 - a0, 11, 0, 0) + arc(r, 180 + a0, 540 - a0, 11, L, 0)


def cv_rod():
    """Coupling rod: a ring spanner, 2.25 from pin to pin."""
    p = Piece(1010)
    L = 2.25
    p.sheet(ring_spanner(L), "#cfd4e0", t=0.09, mat=TIN, holes=[circle(0.10, 12, 0, 0), circle(0.10, 12, L, 0)], bevel=0.025).move(0, -0.045, 0)
    p.sheet(rrect(1.45, 0.075, 0.03, L / 2, -0.037, 1), "#8b90a3", t=0, mat=TIN).move(0, -0.052, 0)
    p.text("25", 0.17, "#4a4e60", 0, "BarlowCondensed-Bold", 0.42, -0.056, -0.06, res=1)
    return p


def cv_conrod():
    """From the middle pin to the piston. Origin at the pin, 2.75 long."""
    p = Piece(1011)
    L = 2.75
    p.sheet([(0.0, -0.12), (L, -0.075), (L, 0.075), (0.0, 0.12)], "#e2e6f0", t=0.08, mat=TIN, bevel=0.02).move(0, -0.04, 0)
    for x, r in ((0.0, 0.23), (L, 0.15)):
        turned(p, [(r, 0.05), (r, -0.05, "#e2e6f0", TIN), (r * 0.6, -0.08, BR, TIN), (0, -0.08, BR, TIN)], 12, x)
    return p


def cv_piston():
    """Crosshead and piston rod. Origin in the middle of the crosshead."""
    p = Piece(1012)
    p.sheet(chamfer(0.42, 0.44, 0.07, 0, -0.22), "#9aa0b2", t=0.20, mat=TIN, bevel=0.03).move(0, -0.06, 0)
    p.sheet(circle(0.09, 8), BR, t=0.05, mat=TIN, bevel=0.01).move(0, -0.11, 0)
    p.tube(0.065, 1.35, "#f0f2f8", 7, mat=TIN, open_=True, axis="X").move(0.18, 0.04, 0)
    return p


def cv_bogie():
    """A link of a bicycle chain with a wheel in each eye. Origin between the two hubs, which are 1.64 apart."""
    p = Piece(1013)
    a = 0.82
    r, w = 0.33, 0.17
    k = math.degrees(math.asin(w / r))
    o = arc(r, k, 360 - k, 12, -a, 0) + [(-0.18, -0.13), (0.18, -0.13)] + arc(r, 180 + k, 540 - k, 12, a, 0) + [(0.18, 0.13), (-0.18, 0.13)]
    p.sheet(o, "#59607a", t=0.12, mat=TIN, bevel=0.035).move(0, -0.06, 0)
    for s in (-1, 1):
        turned(p, [(0.19, -0.04), (0.18, -0.12, CHROME, TIN), (0.11, -0.17, shade(CHROME, 1.15), TIN), (0, -0.17, shade(CHROME, 1.15), TIN)], 10, s * a)
    for s in (-0.13, 0.13):                                     # the spring that carries the wagon
        q = 8
        p.wire([(s + math.cos(math.tau * i / q) * 0.09, 0.05 + math.sin(math.tau * i / q) * 0.09, 0.12 + 0.36 * i / (4 * q)) for i in range(4 * q + 1)], 0.026, OR, PLASTIC, k=3)
    return p


def cv_clip():
    """Coupling: a paper clip from hook to hook, 1.8 apart. Origin at the hook of the wagon behind, points to the right."""
    p = Piece(1014)
    L = CLIP
    w, r = 0.21, 0.048
    path = []
    path += [(0.52, w * 0.42)] + [(L - 0.02 + math.cos(math.radians(a)) * w * 0.62, w * -0.20 + math.sin(math.radians(a)) * w * 0.62) for a in (70, 30, -10, -50, -90)]
    path += [(-0.02 + math.cos(math.radians(a)) * w * 0.98, w * 0.16 + math.sin(math.radians(a)) * w * 0.98) for a in (-90, -130, -170, -210, -250, -270)]
    path += [(L + 0.06 + math.cos(math.radians(a)) * w * 1.02, w * 0.12 + math.sin(math.radians(a)) * w * 1.02) for a in (90, 50, 10, -30, -70, -90)]
    path += [(0.72, -w * 0.90)]
    p.wire([(x, 0.0, z) for x, z in path], r, "#ff5b2e", PLASTIC, k=5)
    return p


# --- people --------------------------------------------------------------------------------------------------------------------------
def small_face(p, r, z, y, iris, s=1, gap=1.0, size=0.44, n=13, look=0.16):
    """Two eyes for those who are seen from further away: a third of the corners."""
    e1, e2 = r * size, r * size * 0.84
    p.eye(s * (look * r + gap * r * 0.42), z, e1, y, iris, n=n)
    p.eye(s * (look * r - gap * r * 0.48), z + r * 0.05, e2, y + 0.02, iris, n=n)
    return p


def cork(p, r, h, color="#cf9f60", n=14):
    return spun(p, [(0, 0.0), (r * 0.84, 0.0, shade(color, 0.7), CORK), (r * 0.90, 0.05, color, CORK), (r, h * 0.92, color, CORK), (r * 0.92, h, shade(color, 1.15), CORK), (0, h, shade(color, 1.2), CORK)], n)


def cv_stoker():
    """Drives the kettle. Takes his tea with coal. Joint at the neck."""
    p = Piece(1020)
    cork(p, 0.48, 1.02)
    small_face(p, 0.48, 0.60, -0.45, "#19a37a", 1)
    p.sheet(smooth([(-0.34, 0.30), (0.02, 0.36), (0.12, 0.36), (0.48, 0.30), (0.34, 0.19), (0.08, 0.25), (-0.20, 0.17)], 1), "#4a2a20", t=0.10, mat=KNIT, bevel=0.03).move(0, -0.57, 0)
    # a striped cap, the peak forward
    spun(p, [(0.50, 0.86), (0.54, 0.94, "#2a55b8", STRIPE), (0.60, 1.16, "#e9e4d6", STRIPE), (0.50, 1.36, "#2a55b8", STRIPE), (0, 1.42, "#2a55b8", STRIPE)], 14)
    p.sheet(circle(0.36, 12, 0.46, 0, sq=0.55), NIGHT, t=0.07, mat=PLASTIC, bevel=0.02).turn(80, "X").move(0, -0.18, 0.95)
    p.ball(0.40, "#ff5a48", 10, 5, KNIT, squash=0.42).move(0, 0, 0.02)
    p.sheet([(-0.30, 0.05), (-0.18, -0.02), (-0.62, -0.42), (-0.80, -0.22)], "#ff5a48", t=0.05, mat=KNIT, bevel=0.0).move(0, -0.34, 0)
    return p


# --- 1. the kettle ------------------------------------------------------------------------------------------------------------------------
KX, KZ = 0.72, 2.98                                      # where the pot stands
POT = [(0, 0.0), (1.20, 0.0, "#2a2f3c", TIN), (1.40, 0.08, TEAL2, PLASTIC), (1.70, 0.36, TEAL, PLASTIC), (1.79, 0.58, TEAL, PLASTIC), (1.815, 0.74, CREAMY, PLASTIC), (1.82, 0.90, TEAL, PLASTIC),
       (1.76, 1.32, TEAL, PLASTIC), (1.56, 1.78, TEAL, PLASTIC), (1.26, 2.12, TEAL, PLASTIC), (1.10, 2.22, TEAL2, PLASTIC), (1.12, 2.36, CREAMY, PLASTIC), (0.98, 2.38, CREAMY2, PLASTIC)]


def cv_kettle():
    """A kettle that lives on its own steam. Stove, pot and cab on a ruler; a comb for a cowcatcher."""
    p = Piece(1030)
    # the frame, seen between the spokes
    p.sheet([(-4.55, 1.18), (-4.2, 0.80), (4.05, 0.80), (4.45, 1.18), (4.45, 1.95), (-4.55, 1.95)], "#39405e", t=0.16, mat=TIN, bevel=0.04).move(0, 0.56, 0)
    p.box(8.4, 1.8, 0.9, IR3, bottom=True).move(0, MID, 0.95)
    screws(p, row(-4.3, 4.2, 1.80, 14), 0.56, 0.055, BR)
    p.neon([(-4.1, 0.62), (2.7, 0.62)], OR, r=0.05, y=0.70, glow=9)
    # the running board is a ruler
    p._quad((-4.62, -0.06, 2.34), (8.98, 0, 0), (0, 3.28, 0), shade(RULER, 0.95), WOOD)
    C.ruler(p, (-4.62, 2.17), (4.36, 2.17), 0.36, RULER, y=-0.14, t=0.13, step=0.28)
    for x in (-4.45, -1.35, 2.62, 4.2):
        C.nut(p, x, 2.12, 0.065, -0.14, STEEL)
    # the stove: an iron ring with its flames
    spun(p, [(1.50, 0.0), (1.56, 0.06, IR2, TIN), (1.50, 0.24, IR, TIN), (1.28, 0.26, IR2, TIN), (1.26, 0.10, "#ff6a12", PULSE), (0, 0.10, "#ff6a12", PULSE)], 24, KX, MID, 2.34)
    for i, a in enumerate((-158, -136, -113, -90, -67, -44, -22)):
        k = math.radians(a)
        flame(p, KX + math.cos(k) * 1.42, 2.52, (0.62, 0.80, 0.70, 0.86, 0.72, 0.84, 0.60)[i], MID + math.sin(k) * 1.60, math.cos(k) * 26)
    p.halo(KX, 2.80, 2.0, OR, -0.10, 16, 0.55)
    for a in (-150, -90, -30):
        k = math.radians(a)
        p.stick((KX + math.cos(k) * 1.40, MID + math.sin(k) * 1.40, 2.52), (KX + math.cos(k) * 1.22, MID + math.sin(k) * 1.22, 3.02), 0.06, IR3, 5, TIN)
    # the pot
    spun(p, POT, 30, KX, MID, KZ)
    speckle(p, POT[3:10], 46, "#d6f3ee", KX, MID, KZ, (0.028, 0.062), 4)
    speckle(p, POT[2:9], 5, "#20303a", KX, MID, KZ, (0.06, 0.10), 9)                  # where the enamel has gone
    for s in (-1, 1):                                                                  # lugs and the handle
        p.sheet(rrect(0.34, 0.46, 0.12, KX + s * 1.22, KZ + 2.00, 2), BR, t=0.16, mat=TIN, bevel=0.04).move(0, MID - 0.08, 0)
        p.wire([(KX + s * 1.24, MID, KZ + 2.32), (KX + s * 1.42, MID, KZ + 2.90), (KX + s * 1.30, MID, KZ + 3.44), (KX + s * 0.86, MID, KZ + 3.74), (KX + s * 0.62, MID, KZ + 3.80)], 0.062, CHROME, TIN, k=6)
    lying(p, [(0.10, -0.74), (0.17, -0.66, "#a8452a", WOOD), (0.20, -0.2, "#c65a34", WOOD), (0.20, 0.2, "#c65a34", WOOD), (0.17, 0.66, "#c65a34", WOOD), (0, 0.74, "#a8452a", WOOD)], 10, 1, KX, MID, KZ + 3.80)
    # the spout is the chimney, a tin bird sits on it and whistles
    path = [(KX + 1.45, MID, KZ + 0.78), (KX + 1.95, MID, KZ + 0.92), (KX + 2.28, MID, KZ + 1.36), (KX + 2.42, MID, KZ + 1.90), (KX + 2.66, MID, KZ + 2.34)]
    q = [Vector(v) for v in path]
    p.wire(C.bend(path, 0.5, 3), 0.40, TEAL, PLASTIC, k=11, r2=0.235)
    d = (q[-1] - q[-2]).normalized()
    p.stick(q[-1] - d * 0.05, q[-1] + d * 0.16, 0.25, CREAMY, 11, PLASTIC, r2=0.33)
    e = q[-1] + d * 0.165
    p.stick(e - d * 0.02, e, 0.26, "#120e18", 10, PLASTIC)
    b = q[-1] + Vector((-0.26, -0.18, 0.40))
    p.ball(0.20, RED, 10, 6, PLASTIC, squash=0.9).move(b.x, b.y, b.z)
    p.ball(0.13, RED, 9, 5, PLASTIC).move(b.x + 0.17, b.y - 0.02, b.z + 0.20)
    p.sheet([(b.x + 0.27, b.z + 0.17), (b.x + 0.46, b.z + 0.21), (b.x + 0.27, b.z + 0.27)], BR, t=0.06, mat=TIN, bevel=0).move(0, b.y - 0.05, 0)
    p.sheet([(b.x - 0.12, b.z + 0.02), (b.x - 0.46, b.z + 0.22), (b.x - 0.40, b.z - 0.04)], shade(RED, 0.8), t=0.05, mat=PLASTIC, bevel=0).move(0, b.y, 0)
    p.sheet(circle(0.035, 6, b.x + 0.20, b.z + 0.24), INK, t=0).move(0, b.y - 0.16, 0)
    # how hot it is. The needle is a part of its own
    gx, gz, gy = KX - 0.55, KZ + 1.05, -0.17
    turned(p, [(0.56, 0.30), (0.56, -0.06, BR2, TIN), (0.52, -0.14, BR, TIN), (0.46, -0.12, shade(BR, 1.3), TIN), (0.44, -0.04, BR2, TIN), (0, -0.04, CREAMY, PAPER)], 20, gx, gz, gy)
    p.printed("gauge", gx, gz, 0.90, gy - 0.055, 0, CREAMY)
    # pipe to the cylinder
    C.pipe(p, [(KX + 1.1, 0.30, 3.06), (KX + 1.75, 0.02, 3.06), (KX + 1.75, -0.02, 2.05)], 0.10, CU, k=7, turn=0.26)
    # cab: a tea tin with a way in at the back
    cab = [(-4.55, 2.36), (-1.42, 2.36), (-1.42, 5.40), (-1.60, 5.56), (-4.55, 5.56), (-4.55, 5.16), (-4.16, 5.06), (-4.02, 4.84), (-4.02, 3.74), (-4.18, 3.50), (-4.55, 3.42)]
    win = rrect(1.62, 1.36, 0.24, -2.62, 3.72, 4)
    pillow(p, cab, CREAMY, 3.0, 0.20, 3, TIN, holes=[win], hole_deep=0.22, hole_col="#a7452f", side="#c9b98c").move(0, 0.02, 0)
    inside(p, [(-4.5, 2.4), (-1.6, 2.4), (-1.6, 5.5), (-4.5, 5.5)], "#33202c", 2.1)
    walls(p, [(-3.96, 2.5), (-1.48, 2.5), (-1.48, 5.3), (-3.96, 5.3)], "#5a3428", 0.25, 2.1)
    p.sheet(rrect(1.9, 1.5, 0.3, -2.5, 3.6, 3), "#8a4a30", t=0, mat=PAPER).move(0, 2.05, 0)
    p.band(rrect(1.78, 1.52, 0.30, -2.62, 3.64, 4), 0.07, RED, 0.005)
    p.band([(-4.36, 3.24), (-4.36, 2.52), (-1.62, 2.52), (-1.62, 5.30)], 0.05, RED, 0.008, False)
    p.box(1.9, 0.30, 0.12, BIRCH, mat=WOOD, bottom=True).move(-2.62, -0.02, 3.56)
    p.sheet(rrect(1.66, 0.66, 0.30, -2.62, 2.70, 4), BR, t=0.09, mat=TIN, bevel=0.03).move(0, -0.06, 0)
    C.words(p, "8:65", 0.66, INK, -2.62, -0.075, 2.80, "SairaStencilOne-Regular")
    for z0, z1 in ((3.46, 5.10),):
        p.wire([(-4.40, 0.02, z0), (-4.46, -0.10, z0 + 0.1), (-4.46, -0.10, z1 - 0.1), (-4.40, 0.02, z1)], 0.035, BR, TIN, k=5)
    # roof of corrugated board
    n = 8
    pts = [(-4.92 + 3.92 * i / n, 5.52 + 0.40 * math.sin(math.pi * (0.10 + 0.80 * i / n))) for i in range(n + 1)]
    strip(p, pts, 3.55, KRAFT, 0.26, y=-0.24)
    p.neon([(-4.6, 5.44), (-1.35, 5.44)], OR, r=0.04, y=-0.14, glow=6)
    # cylinder: a thimble, and the bars its piston runs between
    lying(p, [(0.0, 0.0), (0.33, 0.02, BR2, TIN), (0.35, 0.14, BR, TIN), (0.31, 0.20, BR2, TIN), (0.31, 1.02, BR, TIN), (0.24, 1.22, shade(BR, 1.2), TIN), (0, 1.28, shade(BR, 1.3), TIN)], 14, 1, 2.86, -0.02, 1.76)
    for i in range(3):
        for j in range(4):
            a = math.radians(-128 + 26 * j)
            C.rivet(p, 3.22 + i * 0.24, 1.76 + math.sin(a + math.pi / 2) * 0.20, 0.035, -0.02 - 0.25, BR2, 5)
    for z in (1.50, 2.00):
        p.stick((0.98, -0.20, z), (2.90, -0.20, z), 0.04, CHROME, 5, TIN)
    p.box(0.10, 0.16, 0.62, IR, mat=TIN).move(0.98, -0.16, 1.44)
    # front: beam, comb, lamp
    p.box(0.24, 3.0, 0.62, RED, mat=STRIPE, bottom=True).move(4.44, MID, 1.12)
    tack(p, 4.54, 1.44, 1, 0.45, CREAMY, 0.36)
    tack(p, 4.54, 1.44, 1, 2.80, CREAMY, 0.36)
    teeth = [(4.30, 1.12), (4.30, 0.30)]
    n = 8
    for i in range(n):
        x = 4.30 + i * 0.112
        top = 0.98 - i * 0.085
        teeth += [(x + 0.055, 0.26), (x + 0.06, top - 0.10), (x + 0.108, top - 0.14), (x + 0.112, 0.26 + 0.0 * i)]
    teeth += [(5.24, 0.26), (5.26, 0.42), (4.52, 1.12)]
    for y in (0.10, 1.5, 2.9):
        p.sheet(teeth, "#ff6fa8", t=0.10, mat=PLASTIC, bevel=0.0).move(0, y, 0)
    p.stick((4.05, 0.9, 2.34), (4.05, 0.9, 2.86), 0.07, IR, 6, TIN)
    headlamp(p, 4.18, 3.06, 0.34, 1, 0.56, shell=RED, long=10.0, power=0.40)
    # back: the hook, two buffers, a brush and a bucket
    p.box(0.20, 3.0, 0.52, IR2, bottom=True).move(-4.62, MID, 1.12)
    tack(p, -4.68, 1.36, -1, 0.45, CREAMY, 0.30)
    hook(p, -4.45, HOOK, -1)
    return p


def cv_lid():
    """It never stays on. Joint in the middle of its rim."""
    p = Piece(1031)
    spun(p, [(0.0, 0.0), (1.05, 0.0, CREAMY2, PLASTIC), (1.09, 0.07, CREAMY, PLASTIC), (1.00, 0.13, TEAL, PLASTIC), (0.72, 0.32, TEAL, PLASTIC), (0.36, 0.42, TEAL, PLASTIC), (0.12, 0.45, TEAL2, PLASTIC),
             (0.10, 0.54, CHROME, TIN), (0.24, 0.64, RED, PLASTIC), (0.25, 0.76, RED, PLASTIC), (0.16, 0.88, RED, PLASTIC), (0, 0.91, shade(RED, 1.2), PLASTIC)], 22)
    return p


def cv_tag():
    """The label of the tea bag, swinging on its string."""
    p = Piece(1032)
    p.stick((0, 0, 0), (0, 0, -0.86), 0.014, CREAM, 3, PAPER)
    p.sheet([(-0.22, -1.46), (0.22, -1.46), (0.22, -0.98), (0.12, -0.84), (-0.12, -0.84), (-0.22, -0.98)], "#fff1cf", t=0.03, mat=PAPER, bevel=0.0).move(0, -0.015, 0)
    p.printed("stamp_moon", 0, -1.20, 0.42, -0.03, 0, CREAMY)
    return p


def cv_needle():
    """The needle of a gauge, pointing up."""
    p = Piece(1033)
    p.sheet([(-0.045, -0.12), (0.045, -0.12), (0.012, 0.36), (-0.012, 0.36)], "#c01c28", t=0.0, mat=PLASTIC)
    turned(p, [(0.07, 0.0), (0.06, -0.03, BR, TIN), (0, -0.035, BR, TIN)], 8)
    return p


# --- 2. the tape measure --------------------------------------------------------------------------------------------------------------
WX, WZ = -1.72, 3.42                                    # the little window that shows how much is left


def cv_tape():
    """A tape measure on a flat wagon. The tape, its reel and the one who measures are parts of their own."""
    p = Piece(1040)
    sill(p, -3.95, 3.95, 1.10, 0.36, KRAFT2)
    case = [(-3.06, 1.50), (0.14, 1.50), (0.18, 2.72), (0.06, 3.00)] + arc(1.45, 12, 90, 6, -1.40, 3.72) + arc(1.25, 90, 180, 6, -2.36, 3.92) + [(-3.61, 2.05), (-3.46, 1.66)]
    p.sheet(offset(case, 0.09), NIGHT, t=1.5, mat=PLASTIC, side_mat=PLASTIC, bevel=0.06).move(0, 0.80, 0)
    pillow(p, case, COB, 2.7, 0.44, 4, PLASTIC, holes=[circle(1.00, 26, WX, WZ)], crown=0.10, hole_deep=0.34, hole_col=COB2).move(0, 0.12, 0)
    inside(p, circle(1.26, 20, WX, WZ), "#171225", 0.60)
    turned(p, [(1.26, 0.10), (1.26, -0.07, shade(CHROME, 0.8), TIN), (1.20, -0.13, CHROME, TIN), (1.05, -0.12, shade(CHROME, 1.2), TIN), (1.00, 0.02, shade(CHROME, 0.7), TIN)], 28, WX, WZ, 0.02)
    screws(p, [(WX + math.cos(math.radians(a)) * 1.13, WZ + math.sin(math.radians(a)) * 1.13) for a in range(30, 390, 60)], -0.12, 0.045, IR)
    # what it says on the case
    p.sheet(rrect(2.72, 0.50, 0.12, -1.90, 1.66, 3), RED, t=0.08, mat=PLASTIC, bevel=0.025).move(0, -0.05, 0)
    C.words(p, "MEASURE TWICE", 0.42, CREAMY, -1.90, -0.065, 1.775, "BarlowCondensed-Bold", res=1)
    p.band([(-3.36, 2.2), (-3.36, 3.9)] + arc(1.02, 176, 94, 5, -2.34, 3.90) + [(-1.4, 4.92)] + arc(1.22, 86, 30, 4, -1.40, 3.70), 0.06, "#8fb2ff", -0.045, False)
    # the lock nobody uses, and a clip for a very large belt
    m = p.mark()
    pillow(p, rrect(0.92, 0.26, 0.10, 0, 0, 3), RED, 1.0, 0.07, 2, PLASTIC)
    for i in range(4):
        p.box(0.05, 0.8, 0.06, shade(RED, 0.6), mat=PLASTIC).move(-0.24 + i * 0.16, 0.5, 0.25)
    p.group(m).turn(44, "Y").move(-0.42, 1.0, 4.72)
    # the mouth: two felt lips
    for z in (1.60, 2.56):
        p.box(0.30, 1.1, 0.12, "#2f7a4a" if z > 2 else "#256040", mat=KNIT, bottom=True).move(0.14, 0.85, z)
    p.box(0.10, 1.2, 1.24, CHROME, mat=TIN).move(0.24, 0.92, 1.52)
    p.sheet(rect(0.12, 0.84, 0.24, 1.70), "#0f0c16", t=0).move(0, 0.31, 0)
    # two rollers, and a pincushion that stops it
    for x in (1.0, 2.3):
        for y in (0.30, 0.95):
            p.box(0.10, 0.10, 0.46, IR, mat=TIN).move(x, y, 1.44)
        boss(p, x, 1.60, 0.10, 0.95, 0.28, CREAMY, 8, WOOD)
    p.box(0.26, 1.2, 1.05, IR2, mat=TIN).move(3.62, 0.85, 1.44)
    p.ball(0.44, "#ff6450", 12, 7, KNIT, squash=0.92).move(3.32, 0.80, 2.16)
    for i in range(6):
        a = math.radians(105 + i * 30)
        q = Vector((math.cos(a), -0.35 - 0.1 * (i % 2), math.sin(a))).normalized()
        c0 = Vector((3.32, 0.80, 2.16))
        p.stick(c0 + q * 0.38, c0 + q * (0.66 + 0.07 * (i % 3)), 0.014, CHROME, 3, TIN)
        e = c0 + q * (0.68 + 0.07 * (i % 3))
        p.ball(0.045, (LI, "#ffffff", COB, "#ffd23f")[i % 4], 5, 3, PLASTIC).move(*e)
    p.sheet([(2.96, 2.44), (3.32, 2.76), (3.70, 2.44), (3.58, 2.72), (3.32, 2.62), (3.08, 2.72)], "#4f9a3a", t=0.05, mat=KNIT, bevel=0.0).move(0, 0.55, 0)
    # tool box under the floor
    p.box(2.3, 0.8, 0.52, "#c8452f", mat=TIN, bottom=True).move(-0.1, 0.62, 0.56)
    p.sheet(rect(2.3, 0.10, -0.1, 0.90), shade("#c8452f", 0.6), t=0.03, mat=TIN).move(0, 0.20, 0)
    p.box(0.30, 0.10, 0.14, CHROME, mat=TIN).move(-0.1, 0.19, 0.84)
    p.neon([(-3.5, 0.96), (3.5, 0.96)], LI, r=0.045, y=0.05, glow=8)
    for s in (-1, 1):
        p.box(0.16, 3.0, 0.50, IR2, bottom=True).move(s * 3.98, MID, 1.04)
        tack(p, s * 4.04, 1.36, s, 0.45, RED, 0.30)
        hook(p, s * 3.78, HOOK + 0.02, s)
    return p


def cv_blade():
    """What sticks out of it. Origin at the hook, half way up."""
    p = Piece(1041)
    L, h = 3.1, 0.40
    p.sheet([(-L, -h), (0.02, -h), (0.02, h), (-L, h)], "#ffd23f", t=0.05, mat=PLASTIC, bevel=0.0)
    p._quad((-L, -0.006, h - 0.07), (L, 0, 0), (0, 0, 0.07), "#fff0b0", PLASTIC)
    n = int(L / 0.13)
    for i in range(1, n):
        big = i % 6 == 0
        p._quad((-i * 0.13 - 0.014, -0.012, -h), (0.03 if big else 0.024, 0, 0), (0, 0, 0.44 if big else (0.28 if i % 3 == 0 else 0.17)), INK, PAPER)
        if big:
            C.words(p, str(9 - i // 6), 0.40, "#c8231c", -i * 0.13 + 0.17, -0.014, -0.02, "BarlowCondensed-Bold")
    p.sheet([(-0.02, -0.52), (0.09, -0.56), (0.10, 0.46), (-0.02, 0.46)], CHROME, t=1.0, mat=TIN, bevel=0.02).move(0, -0.42, 0)
    p.sheet(rect(0.46, 0.44, -0.20, -0.20), CHROME, t=0.04, mat=TIN, bevel=0.012).move(0, -0.045, 0)
    screws(p, [(-0.32, 0.10), (-0.32, -0.08), (-0.10, 0.01)], -0.045, 0.045, IR)
    return p


def cv_coil():
    """The rolled-up rest of the tape, seen through the window."""
    p = Piece(1042)
    p.sheet(circle(0.97, 24), "#f0b92f", t=0.06, mat=PLASTIC, bevel=0.0)
    n = 66
    p.band([(math.cos(i * 0.42) * (0.30 + 0.62 * i / n), math.sin(i * 0.42) * (0.30 + 0.62 * i / n)) for i in range(n + 1)], 0.030, "#6a4510", -0.02, False)
    p.sheet(cog(0.34, 6, 0.11), RED, t=0.10, mat=PLASTIC, bevel=0.03).move(0, -0.12, 0)
    p.sheet(circle(0.11, 8), CHROME, t=0.05, mat=TIN, bevel=0.015).move(0, -0.17, 0)
    return p


def cv_worm():
    """The surveyor: an inchworm. Sits on whatever is being measured, looks to the right. Origin at his feet."""
    p = Piece(1043)
    g, g2 = "#d4ff5e", "#aee23c"
    for i, (x, z, r) in enumerate(((-0.86, 0.17, 0.17), (-0.72, 0.46, 0.20), (-0.44, 0.72, 0.22), (-0.08, 0.80, 0.23), (0.24, 0.62, 0.23), (0.40, 0.31, 0.24))):
        p.ball(r, g2 if i % 2 else g, 9, 5, KNIT).move(x, 0, z)
    for x in (-0.92, 0.32, 0.50):
        p.ball(0.07, "#e8602c", 6, 4, PLASTIC).move(x, -0.14, 0.05)
    p.ball(0.33, g, 14, 8, KNIT).move(0.62, -0.02, 0.72)
    m = p.mark()
    small_face(p, 0.33, 0, 0, "#e23b2e", 1, size=0.42, n=12)
    p.group(m).move(0.62, -0.31, 0.78)
    p.wire([(0.52, -0.33, 0.58), (0.66, -0.35, 0.53), (0.80, -0.32, 0.59)], 0.022, "#7a1c24", PLASTIC, k=4)
    p.ball(0.33, "#ffcf33", 12, 4, PLASTIC, squash=0.80, z1=0.5).move(0.60, 0, 0.92)              # hard hat
    p.tube(0.42, 0.05, "#ffcf33", 14, mat=PLASTIC).move(0.62, 0, 0.90)
    p.stick((0.20, -0.24, 1.02), (0.78, -0.30, 1.16), 0.035, RED, 5, WOOD)
    return p


def cv_rag():
    """A red rag on whatever sticks out too far. Hangs from the origin."""
    p = Piece(1044)
    p.sheet([(-0.10, 0.02), (0.12, 0.02), (0.20, -0.34), (0.30, -0.72), (0.06, -0.60), (-0.12, -0.80), (-0.24, -0.58), (-0.16, -0.30)], "#ff4636", t=0.03, mat=KNIT, bevel=0.0)
    p.ball(0.08, "#b01512", 7, 4, KNIT).move(0, -0.03, 0.0)
    return p


# --- 3. the stapler -----------------------------------------------------------------------------------------------------------------------
SHX, SHZ = -3.42, 2.58                                   # its hinge
OPEN = 7.0                                               # degrees its jaw stands open at rest


def cv_stapler():
    """The lower half of it: rail, anvil, hinge, and the forms it has already signed."""
    p = Piece(1050)
    pillow(p, [(-4.35, 1.34), (4.10, 1.34), (4.42, 1.46), (4.42, 1.70), (-4.35, 1.70)], CHROME, 2.9, 0.09, 2, TIN).move(0, 0.10, 0)
    p.box(8.3, 2.2, 0.26, NIGHT, mat=PLASTIC, bottom=True).move(-0.1, MID, 1.10)
    p.sheet(rect(8.0, 0.16, -0.1, 1.16), "#3a3550", t=0.10, mat=PLASTIC, bevel=0.03).move(0, 0.16, 0)
    screws(p, row(-3.9, 3.7, 1.52, 9), 0.09, 0.05, IR)
    # the hinge: two cheeks and a bolt that has seen things
    cheek = smooth([(-4.42, 1.60), (-1.95, 1.60), (-2.20, 2.10), (-2.72, 2.85), (-3.30, 3.16), (-4.05, 3.02), (-4.45, 2.40)], 1)
    pillow(p, cheek, ROSE2, 0.55, 0.12, 2, PLASTIC).move(0, 0.02, 0)
    pillow(p, cheek, ROSE2, 0.40, 0.05, 1, PLASTIC).move(0, 2.55, 0)
    p.band(offset(cheek, -0.16), 0.045, "#ffb7d6", 0.006)
    # anvil and paper
    p.box(1.9, 2.0, 0.14, CHROME, mat=TIN).move(3.20, MID, 1.70)
    p.box(1.0, 1.3, 0.05, IR3, mat=TIN).move(3.30, 1.35, 1.83)
    r = p.rng
    for i in range(7):
        w, c = 2.5 + r.uniform(-0.12, 0.12), ("#fff3d8", "#f6d9e4", "#fff3d8", "#dfe9ff", "#fff3d8", "#ffe9a8", "#fff3d8")[i]
        m = p.mark()
        p.box(w, 2.2, 0.075, c, mat=PAPER, side=shade(c, 0.82), top=shade(c, 1.05)).move(0, 0, 0)
        p.group(m).turn(r.uniform(-3, 3), "Z").move(2.95 + r.uniform(-0.10, 0.10), 1.55, 1.84 + i * 0.078)
    # what fell out of it
    for x, a in ((0.6, 20), (1.15, -34), (-0.5, 65)):
        m = p.mark()
        p.wire([(-0.20, 0, 0.0), (-0.20, 0, 0.22), (0.20, 0, 0.22), (0.20, 0, 0.0)], 0.026, "#eef1f8", TIN, k=4)
        p.group(m).turn(a, "Z").move(x, 0.75, 1.70)
    p.neon([(-1.1, 1.02), (1.1, 1.02)], CR, r=0.05, y=0.25, glow=9)
    for s in (-1, 1):
        tack(p, s * 4.36, 1.50, s, 0.45, CREAMY, 0.32)
        hook(p, s * 4.05, HOOK + 0.02, s, 0.02)
        p.box(0.30, 0.3, 0.30, IR2, mat=TIN).move(s * 4.05, 0.22, 1.10)
    return p


def cv_jaw():
    """The upper half: a crocodile that bites forms. Origin at the hinge; at rest it stands open a little."""
    p = Piece(1051)
    m = p.mark()
    # the magazine and what is in it
    pillow(p, [(0.05, -0.36), (7.35, -0.36), (7.35, 0.20), (0.05, 0.20)], CHROME, 2.0, 0.07, 2, TIN).move(0, 0.32, 0)
    n = 9
    for i in range(n):                                        # staples for teeth
        x = 7.22 - i * 0.33
        l = 0.38 if i % 2 else 0.52
        p.sheet([(x - 0.13, -0.32), (x + 0.13, -0.32), (x, -0.32 - l)][::-1], "#f3f5fb", t=0.05, mat=TIN, bevel=0.0).move(0, 0.26, 0)
    # the shell
    o = [(-0.72, 0.10), (-0.30, -0.18), (5.2, 0.02), (6.1, -0.10), (7.30, -0.10), (7.66, 0.20), (7.70, 0.72), (7.36, 1.16), (6.55, 1.42), (5.2, 1.52), (3.0, 1.76), (1.2, 1.78), (0.0, 1.50), (-0.62, 0.92)]
    pillow(p, smooth(o, 1), ROSE, 2.7, 0.34, 4, PLASTIC, crown=0.12, side=shade(ROSE, 0.9)).move(0, 0.14, 0)
    p.band([(-0.34, 0.12), (5.3, 0.30), (6.3, 0.22), (7.2, 0.26)], 0.10, CHROME, 0.005, False, TIN)
    p.text("OLD BITEY", 0.80, CREAMY, 0.05, "Shrikhand-Regular", 1.92, 0.0, 0.66, res=1)
    turned(p, [(0.40, 0.05), (0.40, -0.10, shade(CHROME, 0.8), TIN), (0.30, -0.17, CHROME, TIN), (0.14, -0.14, IR, TIN), (0, -0.14, IR, TIN)], 14, 0, 0, 0.02)
    p.sheet(rect(0.46, 0.07, 0, -0.035), IR3, t=0).turn(30, "Y").move(0, -0.13, 0)
    # it has an eye on you, and a nostril
    p.eye(6.10, 1.18, 0.40, -0.08, "#ffd21f", n=18)
    p.sheet(smooth([(5.52, 1.42), (6.05, 1.80), (6.62, 1.56), (6.60, 1.38), (6.06, 1.56), (5.60, 1.30)], 1), ROSE2, t=0.22, mat=PLASTIC, bevel=0.05).move(0, -0.18, 0)
    p.sheet(circle(0.09, 8, 7.30, 0.86, sq=1.4), "#5a1430", t=0).move(0, 0.06, 0)
    for x, z, r in ((0.1, 1.24, 0.12), (0.5, 1.46, 0.08), (3.0, 1.46, 0.10), (5.42, 0.78, 0.12), (5.16, 0.54, 0.08), (6.75, 0.62, 0.08)):
        p.sheet(circle(r, 10, x, z), ROSE2, t=0, mat=PLASTIC).move(0, 0.005, 0)
    # a saddle, tied on with string
    strip(p, [(3.62, 1.62), (3.92, 1.76), (4.72, 1.70), (5.06, 1.52)], 2.5, WHITE, 0.10, TARTAN, y=0.16)
    p.sheet([(3.76, 0.74), (4.94, 0.70), (5.04, 1.58), (3.66, 1.68)], WHITE, t=0.06, mat=TARTAN, bevel=0.0).move(0, -0.055, 0)
    p.stitch([(3.82, 0.82), (4.88, 0.78)], y=-0.065, color=CREAM, dash=0.14, gap=0.10, w=0.035, closed=False)
    p.group(m)
    p.turn(-OPEN, "Y")
    return p


def cv_cowboy():
    """A clothes peg who said he could ride anything. Origin where he sits."""
    p = Piece(1052)
    w = "#e9bd78"
    for s in (-1, 1):                                          # legs, one on our side
        p.sheet([(-0.16 + s * 0.03, 0.18), (0.18 + s * 0.03, 0.18), (0.30 + s * 0.10, -0.62), (0.48 + s * 0.10, -0.66), (0.46 + s * 0.10, -0.86), (0.06 + s * 0.10, -0.84)][::-1], shade(w, 0.94), t=0.12, mat=WOOD, bevel=0.03).move(0, -1.34 if s < 0 else 1.0, 0)
        p.sheet([(0.02 + s * 0.10, -0.58), (0.34 + s * 0.10, -0.56), (0.54 + s * 0.10, -0.68), (0.52 + s * 0.10, -0.92), (0.0 + s * 0.10, -0.90)][::-1], "#7a3a22", t=0.18, mat=PLASTIC, bevel=0.04).move(0, -1.38 if s < 0 else 1.0, 0)
    p.box(0.62, 2.2, 0.26, "#3f63a6", mat=DENIM).move(0, -0.15, 0.0)
    m = p.mark()
    peg_man(p, 1.55, "#2f7bff", 1, w, scarf="#d9322b")
    p.group(m).move(0, -0.1, 0.24)
    m = p.mark()                                               # the hat: felt, brim up on both sides
    p.sheet(smooth([(-0.62, 0.16), (-0.42, 0.0), (0.42, 0.0), (0.62, 0.16), (0.40, 0.09), (-0.40, 0.09)], 1), "#cf9450", t=0.62, mat=KNIT, bevel=0.03).move(0, -0.42, 0)
    p.sheet(smooth([(-0.30, 0.06), (0.30, 0.06), (0.27, 0.44), (0.12, 0.38), (0.0, 0.46), (-0.12, 0.38), (-0.27, 0.44)], 1), "#e0a862", t=0.42, mat=KNIT, bevel=0.06).move(0, -0.32, 0)
    p.sheet(rect(0.60, 0.08, 0, 0.09), RED, t=0.03, mat=PAPER, bevel=0).move(0, -0.35, 0)
    p.group(m).turn(-8, "Y").move(0.0, 0, 1.70)
    p.wire([(0.26, -0.20, 0.62), (0.55, -0.42, 0.42), (0.78, -0.30, 0.10)], 0.055, w, WOOD, k=5)            # one hand holds on
    p.wire([(-0.26, -0.20, 0.72), (-0.72, -0.30, 1.02), (-0.86, -0.28, 1.56)], 0.055, w, WOOD, k=5)        # the other one greets
    p.wire([(0.78, -0.30, 0.12), (1.2, -0.25, 0.10), (1.9, -0.1, -0.12), (2.6, -0.05, -0.32)], 0.025, CREAM, PAPER, k=3)
    return p


# --- 4. the wagon that knits -------------------------------------------------------------------------------------------------------------------
THREADS = (("#3fdcff", 0.92, 3.30, 2.86), ("#ff6fb8", 0.80, 2.55, 0.98), ("#ffe04a", 0.70, 1.95, -0.72))        # colour, radius, height, place


def cv_spools():
    """A wagon of ice-lolly sticks. Three reels turn on their nails; at the back somebody turns thread into scarf."""
    p = Piece(1060)
    d = 3.2
    p.box(7.7, 2.9, 0.26, IR3, bottom=True).move(0, MID, 1.08)
    n = 11
    for i in range(n):                                         # planks across, their round ends towards us
        x = -3.85 + 0.35 + i * 0.70
        c = shade(BIRCH, (1.0, 0.90, 1.08, 0.95)[i % 4])
        p.box(0.66, d, 0.13, c, mat=WOOD, side=shade(c, 0.8)).move(x, d / 2, 1.34)
        p.sheet(rrect(0.66, 0.42, 0.20, x, 1.05, 2), c, t=0.10, mat=WOOD, bevel=0.03, turned=True).move(0, -0.08, 0)
        C.rivet(p, x, 1.26, 0.085, -0.08, (COB, RED, "#1f9a6a")[i % 3], 7)
    p.neon([(-3.5, 0.98), (3.5, 0.98)], CR, r=0.045, y=0.10, glow=8)
    # a nail for each reel, and the thread that leaves it
    tops = []
    for c, r, h, x in THREADS:
        p.tube(r * 1.10, 0.07, IR2, 18, mat=TIN).move(x, MID, 1.47)
        p.stick((x, MID, 1.5), (x, MID, 1.62 + h + 0.34), 0.07, CHROME, 6, TIN)
        p.tube(0.15, 0.05, CHROME, 8, mat=TIN).move(x, MID, 1.62 + h + 0.32)
        tops.append((x, 1.62 + h))
    # an arm with three eyes: over it the threads run to the needles
    p.stick((-1.62, MID, 1.45), (-1.62, MID, 5.55), 0.065, IR, 6, TIN)
    p.stick((-1.62, MID, 5.50), (-2.16, MID - 0.4, 5.50), 0.05, IR, 6, TIN)
    for i, ((c, r, h, x), (tx, tz)) in enumerate(zip(THREADS, tops)):
        e = (-1.72 - i * 0.18, MID - 0.10 - 0.12 * i, 5.38 - i * 0.05)
        p.sheet(circle(0.09, 8), CHROME, t=0.03, mat=TIN, holes=[circle(0.055, 6)], bevel=0.0).move(e[0], e[1] - 0.02, e[2])
        s = Vector((tx - r * 0.75, MID - 0.45, 1.62 + h * 0.62))
        t = Vector((-2.42 - 0.05 * i, 0.52, 3.10))
        p.wire([s, s.lerp(Vector(e), 0.5) + Vector((0, 0, 0.35)), Vector(e)], 0.024, c, PAPER, k=3)
        p.wire([Vector(e), Vector(e).lerp(t, 0.55) + Vector((0.14, 0, 0)), t], 0.024, c, PAPER, k=3)
    # her chair is a thimble, next to it a lamp with a button for a shade
    spun(p, [(0.52, 0.0), (0.56, 0.05, shade(CHROME, 0.8), TIN), (0.50, 0.14, CHROME, TIN), (0.42, 0.72, "#aab0c4", TIN), (0.44, 0.80, CHROME, TIN), (0, 0.82, "#f2709f", KNIT)], 16, -3.02, 1.05, 1.47)
    p.sheet(rrect(0.96, 1.05, 0.30, -3.46, 2.28, 3), "#f2709f", t=0.14, mat=KNIT, bevel=0.04).turn(-4, "Y", about=(-3.46, 0, 2.3)).move(0, 1.45, 0)
    p.stick((-3.74, 2.2, 1.45), (-3.74, 2.2, 4.70), 0.045, BR, 6, TIN)
    p.wire([(-3.74, 2.2, 4.68), (-3.66, 2.1, 4.95), (-3.42, 1.9, 5.02), (-3.24, 1.8, 4.86)], 0.04, BR, TIN, k=5)
    spun(p, [(0.42, 0.0), (0.40, 0.05, "#ff8a3a", PLASTIC), (0.12, 0.26, "#ff8a3a", PLASTIC), (0, 0.30, BR, TIN)], 14, -3.24, 1.8, 4.56)
    p.bulb(-3.24, 4.54, 0.12, WARM, 1.8, glow=7)
    # her basket
    p.tube(0.40, 0.44, "#b8793a", 12, r2=0.50, mat=STRIPE).move(-1.95, 0.70, 1.47)
    for i, (x, c) in enumerate(((-2.12, "#3fdcff"), (-1.80, "#ff6fb8"), (-1.95, "#b4ff5c"))):
        p.ball(0.24, c, 9, 6, KNIT).move(x, 0.62 + 0.2 * (i == 2), 1.98 + 0.12 * (i == 2))
    for s in (-1, 1):
        p.box(0.16, 3.0, 0.46, IR2, bottom=True).move(s * 3.92, MID, 1.02)
        tack(p, s * 3.98, 1.30, s, 0.45, "#1f9a6a", 0.32)
        hook(p, s * 3.74, HOOK - 0.02, s, -0.14)
    return p


def reel(seed, c, r, h):
    """A reel of thread on its pin. It turns, so it has a back too."""
    p = Piece(seed)
    w = "#d9a05a"
    f = r * 1.10
    spun(p, [(0, 0.0), (f * 0.92, 0.0, shade(w, 0.7), WOOD), (f, 0.06, w, WOOD), (f, 0.20, w, WOOD), (f * 0.86, 0.30, shade(w, 1.15), WOOD), (r * 0.80, 0.34, shade(c, 0.6), KNIT), (r * 0.98, 0.50, c, KNIT), (r, h * 0.5, c, KNIT),
             (r * 0.98, h - 0.50, c, KNIT), (r * 0.80, h - 0.34, shade(c, 0.6), KNIT), (f * 0.86, h - 0.30, shade(w, 0.7), WOOD), (f, h - 0.20, w, WOOD), (f, h - 0.06, w, WOOD), (f * 0.92, h, shade(w, 1.2), WOOD), (0, h, shade(w, 1.25), WOOD)], 18)
    n = 34                                                    # the thread itself: a barber's pole when it turns
    p.wire([(math.cos(i * 0.62) * (r + 0.012), math.sin(i * 0.62) * (r + 0.012), 0.52 + (h - 1.04) * i / n) for i in range(n + 1)], 0.035, shade(c, 1.7), PAPER, k=3)
    for i in range(5):                                        # nails in the rim
        a = math.tau * i / 5
        for z in (0.13, h - 0.13):
            p.ball(0.055, RED if i == 0 else BR, 5, 3, TIN).move(math.cos(a) * f, math.sin(a) * f, z)
    return wait_live(p)


def cv_reel_a():
    return reel(1061, *THREADS[0][:3])


def cv_reel_b():
    return reel(1062, *THREADS[1][:3])


def cv_reel_c():
    return reel(1063, *THREADS[2][:3])


def cv_granny():
    """A sock with a bun and reading glasses. Joint at the neck, looks to the right at her work."""
    p = Piece(1064)
    c, wool = "#d6c8ff", "#fff6e4"
    p.tube(0.46, 0.76, wool, 12, r2=0.40, mat=KNIT, open_=True).move(0, 0, -0.52)                    # her shawl
    p.sheet([(-0.56, -0.56), (0.02, -0.74), (0.60, -0.56), (0.34, 0.06), (-0.30, 0.06)], wool, t=0.06, mat=KNIT, bevel=0.0).move(0, -0.45, 0)
    p.ball(0.07, RED, 7, 4, PLASTIC).move(0.03, -0.50, -0.06)
    p.tube(0.36, 0.60, c, 12, r2=0.40, mat=KNIT, open_=True)
    p.ball(0.50, c, 14, 8, KNIT, squash=0.92).move(0, 0, 0.70)
    p.ball(0.30, shade(c, 1.2), 11, 6, KNIT, squash=0.66).move(0.34, -0.10, 0.52)                    # nose, or toe
    p.wire([(0.12, -0.46, 0.44), (0.34, -0.40, 0.38), (0.54, -0.28, 0.44)], 0.022, "#b81f38", PLASTIC, k=4)
    m = p.mark()
    small_face(p, 0.50, 0.0, -0.44, "#19a37a", 1, size=0.40, n=14)
    p.group(m).move(0, 0, 0.94)
    p.ball(0.25, "#ffffff", 9, 5, KNIT).move(-0.28, 0.02, 1.22)
    p.stick((-0.60, -0.18, 1.10), (0.04, -0.22, 1.40), 0.024, BR, 4, TIN)
    for x, z, r in ((0.29, 0.94, 0.27), (-0.16, 0.965, 0.23)):
        p.wire([(x + math.cos(math.tau * i / 12) * r, -0.64, z + math.sin(math.tau * i / 12) * r) for i in range(12)], 0.028, "#ff3b30", PLASTIC, closed=True, k=4)
    return p


def cv_needles():
    """Two needles and the end of the scarf between them. Origin where her hands are."""
    p = Piece(1065)
    for a, y, c in ((24, -0.10, "#ffd035"), (-28, 0.02, "#ff4fa0")):
        m = p.mark()
        p.stick((-0.74, 0, 0), (0.62, 0, 0), 0.034, "#e9edf6", 5, TIN)
        p.ball(0.075, c, 7, 4, PLASTIC).move(-0.76, 0, 0)
        p.group(m).turn(a, "Y").move(0, y, 0)
    for s in (-1, 1):
        p.ball(0.15, "#d6c8ff", 8, 5, KNIT).move(s * 0.24 - 0.06, -0.12, -0.10)
    for i, c in enumerate(("#3fdcff", "#ff6fb8")):
        p.sheet([(-0.22, -0.10 - i * 0.26), (0.24, -0.06 - i * 0.26), (0.22, -0.34 - i * 0.26), (-0.24, -0.36 - i * 0.26)][::-1], c, t=0.06, mat=KNIT, bevel=0.0).move(0, -0.06, 0)
    return p


def cv_scarf():
    """What has been knitted so far: over the back of the wagon and out into the wind. Points to the left from the origin."""
    p = Piece(1066)
    cols = ("#3fdcff", "#ff6fb8", "#ffe04a", "#b8a4ff")
    pts = [(0.0, 0.0), (-0.28, 0.10), (-0.55, 0.02), (-0.82, -0.20), (-1.12, -0.32), (-1.42, -0.26), (-1.72, -0.12), (-2.02, -0.10), (-2.30, -0.24)]
    w = 0.60
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        p.sheet([a, (a[0], a[1] - w), (b[0], b[1] - w), b], shade(cols[i % 4], 1.0 if i % 2 else 0.9), t=0.05, mat=KNIT, bevel=0.0)
    e = pts[-1]
    for i in range(5):
        p.stick((e[0], 0.02, e[1] - 0.06 - i * 0.12), (e[0] - 0.24, 0.02, e[1] - 0.10 - i * 0.13), 0.02, CREAM, 3, PAPER)
    return p


# --- 5. the cuckoo clock ----------------------------------------------------------------------------------------------------------------------------
DZ = 2.90                                                # middle of its dial


def cv_cuckoo():
    """The last wagon: a cuckoo clock. The cuckoo sells the tickets."""
    p = Piece(1070)
    sill(p, -3.75, 3.75, 1.10, 0.36, "#8a5a2c")
    red, roof = "#dc3a2c", "#2f8f86"
    # the house: planks, a gable, an arched hole for the cuckoo
    hole = [(-0.62, 4.42), (0.62, 4.42), (0.62, 4.98)] + arc(0.62, 0, 180, 8, 0, 4.98)[1:-1] + [(-0.62, 4.98)]
    p.sheet([(-2.42, 1.46), (2.42, 1.46), (2.42, 3.98), (0, 6.28), (-2.42, 3.98)], red, t=0.20, mat=WOOD, holes=[hole], bevel=0.05, turned=True).move(0, 0.16, 0)
    p.box(4.7, 2.5, 2.5, shade(red, 0.6), mat=WOOD, side=shade(red, 0.72)).move(0, 1.62, 1.46)
    inside(p, offset(hole, 0.12), "#241322", 1.1)
    walls(p, offset(hole, 0.06), "#3a2030", 0.34, 1.1)
    p.sheet(offset(hole, -0.10), "#7a3a5a", t=0, mat=PAPER).move(0.06, 1.05, 0.06)
    p.band(hole, 0.11, CREAMY, 0.145)
    p.box(2.0, 0.30, 0.10, CREAMY, mat=WOOD, bottom=True).move(0, 0.04, 4.36)
    p.sheet(rrect(1.86, 0.31, 0.08, 0, 4.06, 2), CREAMY, t=0.07, mat=WOOD, bevel=0.02).move(0, -0.05, 0)
    C.words(p, "TICKETS", 0.30, "#a3281f", 0, -0.065, 4.115, "RubikMonoOne-Regular")
    # roof: shingles of coloured paper, a board with a carved edge
    for s in (-1, 1):
        a, b = Vector((0, 6.62)), Vector((s * 3.16, 3.62))
        d = (b - a).normalized()
        q = Vector((-d.y, d.x)) * (1 if s < 0 else -1)
        if q.y < 0:
            q = -q
        o = [a + q * 0.12, b + q * 0.12, b - q * 0.24, a - q * 0.24]
        p.sheet([(v.x, v.y) for v in (o if s < 0 else o[::-1])], roof, t=3.3, mat=PLASTIC, bevel=0.05, side_mat=PLASTIC).move(0, -0.18, 0)
        k = 8
        hem = []
        L = (b - a).length
        for i in range(k):                                     # gingerbread
            u0, u1 = L * (0.03 + 0.94 * i / k), L * (0.03 + 0.94 * (i + 1) / k)
            hem += [a + d * (u0 + (u1 - u0) * t) - q * (0.24 + 0.30 * math.sin(math.pi * t) ** 0.7) for t in (0.0, 0.25, 0.5, 0.75)]
        hem = [a - q * 0.20] + hem + [b - q * 0.24, b - q * 0.12]
        pts = [(v.x, v.y) for v in hem]
        p.sheet(pts, CREAMY, t=0.09, mat=WOOD, bevel=0.0).move(0, -0.24, 0)
        for i in range(k):
            c = a + d * (L * (0.03 + 0.94 * (i + 0.5) / k)) - q * 0.33
            p.sheet(circle(0.055, 6, c.x, c.y), red, t=0).move(0, -0.25, 0)
    p.ball(0.16, BR, 9, 5, TIN).move(0, -0.10, 6.72)
    # two carved leaves and a flower over the door
    for s in (-1, 1):
        p.sheet(shift(smooth([(0, 0), (0.36, 0.20), (0.86, 0.16), (1.12, -0.10), (0.80, -0.16), (0.40, -0.12)], 1), s * 0.18, 5.86, 1.0) if s > 0 else [(-x, z) for x, z in shift(smooth([(0, 0), (0.36, 0.20), (0.86, 0.16), (1.12, -0.10), (0.80, -0.16), (0.40, -0.12)], 1), 0.18, 5.86, 1.0)][::-1],
                "#5fae4a", t=0.10, mat=KNIT, bevel=0.03).move(0, 0.02, -0.02)
    p.sheet(smooth([(-0.46, 6.02), (0.0, 5.66), (0.46, 6.02), (0.34, 6.42), (0, 6.62), (-0.34, 6.42)], 1), CREAMY, t=0.10, mat=WOOD, bevel=0.03).move(0, -0.34, 0)
    p.sheet(scallop(0.23, 6, 0.10, 3, 0, 6.14), "#ffd23f", t=0.06, mat=PLASTIC, bevel=0.02).move(0, -0.40, 0)
    p.sheet(circle(0.10, 8, 0, 6.14), red, t=0.05, mat=PLASTIC, bevel=0.0).move(0, -0.45, 0)
    # the dial
    turned(p, [(1.06, 0.10), (1.06, -0.06, BR2, TIN), (1.00, -0.13, BR, TIN), (0.90, -0.11, shade(BR, 1.3), TIN), (0.88, -0.03, BR2, TIN), (0, -0.03, CREAMY, PAPER)], 26, 0, DZ, 0.10)
    p.printed("clock", 0, DZ, 1.74, 0.045, 0, CREAMY)
    # windows with shutters, flower boxes
    for s in (-1, 1):
        x = s * 1.74
        k = p.rng.randint(0, 40)
        p.panel(0.74, 0.92, WINDOW, WARM, x, 0.13, 2.62, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        p.band(rect(0.80, 0.98, x, 2.59), 0.09, CREAMY, 0.12)
        p.band([(x, 2.6), (x, 3.55)], 0.045, CREAMY, 0.118, False)
        p.box(1.0, 0.32, 0.22, "#5a7a2e", mat=WOOD, bottom=True).move(x, 0.02, 2.30)
        for i in range(4):
            p.ball(0.13, ("#ff6fa8", "#ffd23f", "#ffffff", "#ff8a3a")[i], 6, 4, KNIT).move(x - 0.36 + i * 0.24, -0.04, 2.58 + 0.05 * (i % 2))
    # platforms at both ends, one lolly stick after the other
    for s in (-1, 1):
        for i in range(4):
            x = s * (2.66 + i * 0.33)
            p.sheet(rrect(0.15, 1.12, 0.07, x, 1.42, 2), shade(BIRCH, (1.0, 0.9, 1.06, 0.95)[i]), t=0.07, mat=WOOD, bevel=0.0, turned=True).move(0, 0.10, 0)
        p.box(1.24, 0.13, 0.13, BIRCH, mat=WOOD, bottom=True).move(s * 3.14, 0.10, 2.46)
        p.stick((s * 3.66, 0.14, 1.42), (s * 3.66, 0.14, 2.6), 0.06, RED, 6, PLASTIC)
        p.ball(0.10, BR, 7, 4, TIN).move(s * 3.66, 0.14, 2.66)
        p.box(0.16, 3.0, 0.46, IR2, bottom=True).move(s * 3.80, MID, 1.04)
        tack(p, s * 3.86, 1.34, s, 0.45, CREAMY, 0.32)
        hook(p, s * 3.60, HOOK, s)
        p.wire([(s * 2.9, 0.0, 1.10), (s * 2.9, -0.06, 0.58), (s * 3.4, -0.06, 0.58), (s * 3.4, 0.0, 1.10)], 0.04, IR, TIN, k=4)      # a step
    # stove pipe: a pen cap
    p.tube(0.17, 1.25, "#2a55b8", 9, mat=PLASTIC).move(1.55, 2.2, 5.05)
    p.tube(0.26, 0.10, "#2a55b8", 9, mat=PLASTIC).move(1.55, 2.2, 6.38)
    p.stick((1.55, 2.2, 6.28), (1.55, 2.2, 6.42), 0.10, IR3, 6, TIN)
    # an arm for the lantern
    p.wire([(-2.40, 0.30, 3.86), (-3.30, 0.20, 3.92), (-3.46, 0.20, 3.78)], 0.045, IR, TIN, k=5)
    taillamp(p, -3.66, 1.62, 0.13, 0.36, -0.04)
    p.neon([(-3.4, 0.94), (3.4, 0.94)], OR, r=0.045, y=0.06, glow=8)
    return p


def cv_bird():
    """The cuckoo: cap, whistle, no change. Origin at his feet, behind the sill."""
    p = Piece(1071)
    c, c2 = "#8acdff", "#ffe45c"
    p.ball(0.46, c, 13, 8, KNIT, squash=1.0).move(0, 0, 0.34)
    p.ball(0.36, c2, 11, 7, KNIT, squash=0.95).move(0.02, -0.16, 0.26)
    p.ball(0.38, c, 13, 8, KNIT).move(0.02, -0.04, 0.88)
    m = p.mark()
    small_face(p, 0.38, 0, 0, "#e2632a", 1, size=0.42, n=13, look=0.04)
    p.group(m).move(0.02, -0.36, 0.96)
    p.sheet([(0.02, 0.86), (0.46, 0.80), (0.04, 0.70)], "#ff8a1f", t=0.16, mat=PLASTIC, bevel=0.03).move(0, -0.52, 0)
    spun(p, [(0.34, 1.12), (0.36, 1.18, NIGHT, PLASTIC), (0.36, 1.26, RED, PAPER), (0.42, 1.42, COB2, KNIT), (0, 1.46, COB2, KNIT)], 14)
    p.sheet(circle(0.24, 10, 0.18, 0, sq=0.5), NIGHT, t=0.05, mat=PLASTIC, bevel=0.0).turn(78, "X").move(0, -0.28, 1.16)
    p.sheet(circle(0.075, 8, 0.02, 1.32), BR, t=0.04, mat=TIN, bevel=0.0).move(0, -0.42, 0)
    p.sheet([(-0.44, 0.52), (-0.24, 0.62), (-0.40, 0.06), (-0.62, 0.10)], shade(c, 0.75), t=0.08, mat=KNIT, bevel=0.0).move(0, -0.34, 0)
    return p


def cv_brake():
    return brakelight(Piece(1076), 0.13, glow=2.0)


def cv_lantern():
    """Red, for whoever comes after. Hangs from the origin."""
    p = Piece(1072)
    p.wire([(0, 0, 0.02), (0, 0, -0.10), (-0.17, 0, -0.22), (-0.17, 0, -0.38)], 0.02, IR, TIN, k=4)
    p.wire([(0, 0, -0.10), (0.17, 0, -0.22), (0.17, 0, -0.38)], 0.02, IR, TIN, k=4)
    spun(p, [(0.0, -0.44), (0.17, -0.44, RED2, TIN), (0.24, -0.42, RED2, TIN), (0.22, -0.36, RED, TIN), (0.05, -0.20, RED2, TIN), (0, -0.19, RED, TIN)], 10)
    spun(p, [(0.0, -0.86), (0.13, -0.86, "#ff2a1a", NEON), (0.17, -0.66, "#ff2a1a", NEON), (0.14, -0.44, "#ff2a1a", NEON), (0, -0.44, "#ff2a1a", NEON)], 10)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    for a in (-150, -90, -30):
        k = math.radians(a)
        p.stick((math.cos(k) * 0.19, math.sin(k) * 0.19, -0.90), (math.cos(k) * 0.19, math.sin(k) * 0.19, -0.42), 0.014, IR, 3, TIN)
    spun(p, [(0, -0.98), (0.21, -0.98, RED2, TIN), (0.23, -0.90, RED, TIN), (0.12, -0.86, RED2, TIN)], 10)
    p.halo(0, -0.66, 1.25, "#ff2a1a", -0.24, 14, 0.95, 0.137)
    return p


def cv_cone():
    """A fir cone on a chain: what makes a cuckoo clock go. Hangs from the origin."""
    p = Piece(1073)
    links(p, (0, 0, 0), (0, 0, -0.62), 0.085, BR)
    prof = [(0, -1.36)]
    for i in reversed(range(6)):
        r = 0.23 * math.sin(math.pi * (0.20 + 0.72 * i / 5)) ** 0.8
        prof += [(r * 0.74, -0.76 - i * 0.105, "#5a3518" if i == 5 else "#8a5528" if i % 2 else "#a8703a", WOOD), (r * 1.12, -0.70 - i * 0.105, "#5a3518", WOOD)]
    prof += [(0.03, -0.60, "#8a5528", WOOD), (0, -0.60, "#8a5528", WOOD)]
    spun(p, prof, 9)
    return p


def cv_pend():
    """The pendulum of the cuckoo clock: a leaf of brass. Hangs from the origin."""
    p = Piece(1074)
    p.sheet(rect(0.07, 0.92, 0, -0.92), BIRCH, t=0.04, mat=WOOD, bevel=0.0)
    turned(p, [(0.30, 0.02), (0.30, -0.03, BR2, TIN), (0.24, -0.08, BR, TIN), (0, -0.11, shade(BR, 1.25), TIN)], 16, 0, -1.02)
    p.sheet(star(0.17, 0.07, 5, 0, -1.02), RED, t=0.03, mat=PLASTIC, bevel=0.0).move(0, -0.13, 0)
    return p


def cv_minute():
    """A minute hand, pointing up."""
    p = Piece(1075)
    p.sheet([(-0.05, -0.16), (0.05, -0.16), (0.03, 0.52), (0.09, 0.58), (0, 0.78), (-0.09, 0.58), (-0.03, 0.52)], NIGHT, t=0.03, mat=PLASTIC, bevel=0.0)
    turned(p, [(0.09, 0.0), (0.08, -0.06, BR, TIN), (0, -0.07, BR, TIN)], 8)
    return p


# --- 6. the mouse -----------------------------------------------------------------------------------------------------------------------------------
MOUSE = [(-4.28, 1.62, 0.08, 0.08, 0.08), (-4.08, 1.66, 0.36, 0.30, 0.36), (-3.62, 1.78, 0.76, 0.58, 0.72), (-3.00, 1.92, 1.16, 0.78, 1.02), (-2.30, 2.00, 1.54, 0.88, 1.24), (-1.62, 2.04, 1.80, 0.92, 1.37),
         (-1.48, 2.04, 1.84, 0.92, 1.39), (-0.50, 2.05, 2.03, 0.93, 1.48), (0.42, 2.05, 2.09, 0.94, 1.51), (0.56, 2.05, 2.09, 0.94, 1.51), (1.50, 2.02, 2.03, 0.92, 1.50), (2.36, 1.96, 1.82, 0.88, 1.43),
         (3.08, 1.88, 1.44, 0.80, 1.29), (3.66, 1.78, 0.98, 0.70, 1.05), (4.05, 1.68, 0.52, 0.50, 0.70), (4.24, 1.62, 0.10, 0.12, 0.16)]


def cv_mouse():
    """A clockwork mouse, folded from two halves of tin. Has been running after the same piece of cheese since Monday."""
    p = Piece(1080)

    def paint(i, a):
        if a < -22:
            return ("#f3dfe6", PLASTIC)
        if a < -9:
            return (COB2, PLASTIC)
        if i in (6, 7) and a > 20:
            return ("#ff5a48", KNIT)
        if i in (5, 8) and a > 20:
            return ("#ffe45c", KNIT)
        return (LILA, PLASTIC)
    shell(p, MOUSE, paint)
    # the seam between its halves, with tabs
    seam = [(x, shell_y(MOUSE, x, 1.86) - 0.015, 1.86) for x in [-3.95 + i * 0.5 for i in range(17)]]
    p.wire(seam, 0.03, CHROME, TIN, k=4)
    for i in range(1, 16, 2):
        x, y, z = seam[i]
        p.box(0.20, 0.07, 0.15, CHROME, mat=TIN, bottom=True).move(x, y - 0.02, z - 0.075)
    # chassis, mudguards
    p.box(7.0, 2.3, 0.34, RED2, mat=TIN, bottom=True).move(0.0, MID, 0.86)
    p.sheet(rrect(7.4, 0.24, 0.10, 0.0, 0.92, 2), RED, t=0.10, mat=TIN, bevel=0.03).move(0, 0.42, 0)
    for x in (-2.55, 0.05, 2.65):
        fender(p, x, 0.70, 0.84, 12, 168, 0.66, COB, 0.09, -0.12, PLASTIC, n=10)
    p.neon([(-1.75, 0.60), (-0.85, 0.60)], CR, r=0.045, y=0.45, glow=8)
    p.neon([(0.95, 0.60), (1.85, 0.60)], CR, r=0.045, y=0.45, glow=8)
    # face
    ex, ez = -2.94, 2.44
    ey = shell_y(MOUSE, ex, ez) - 0.10
    p.eye(ex, ez, 0.37, ey, "#d8342c", n=18)
    p.eye(-3.60, 2.56, 0.27, shell_y(MOUSE, -3.60, 2.2) + 0.10, "#d8342c", n=13)
    p.sheet(smooth([(-3.30, 2.86), (-2.90, 3.06), (-2.52, 2.90), (-2.56, 2.80), (-2.90, 2.93), (-3.24, 2.76)], 1), COB2, t=0.05, mat=PLASTIC, bevel=0.0).move(0, ey - 0.02, 0)
    p.ball(0.25, "#ff4f8e", 12, 8, NEON).move(-4.36, MID - 0.06, 1.68)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (0.137, 0.5)
    p.halo(-4.40, 1.68, 1.35, "#ff4f8e", MID - 0.40, 14, 0.9, 0.137)
    beam(p, -4.45, 1.66, 9.0, 0.16, 2.1, "#ffc4dc", -1, MID - 0.3, 0.40, 1.0)
    p.wire([(-3.92, shell_y(MOUSE, -3.92, 1.46) - 0.02, 1.46), (-3.55, shell_y(MOUSE, -3.55, 1.36) - 0.02, 1.36), (-3.15, shell_y(MOUSE, -3.15, 1.44) - 0.02, 1.44), (-2.95, shell_y(MOUSE, -2.95, 1.60) - 0.02, 1.60)], 0.032, "#7a1f3a", PLASTIC, k=4)
    for x in (-3.86, -3.68):
        p.sheet(rrect(0.16, 0.30, 0.04, x, 1.12, 1), "#fff4d8", t=0.08, mat=PLASTIC, bevel=0.02).move(0, shell_y(MOUSE, x, 1.4) - 0.04, 0)
    # painted cheek, number, name of the line
    p.sheet(circle(0.27, 14, -2.42, 1.98), "#ff9cc4", t=0, mat=PLASTIC).move(0, shell_y(MOUSE, -2.62, 1.98) - 0.03, 0)
    p.text("EXPRESS", 0.62, "#fff4d8", 0.04, "Shrikhand-Regular", 1.98, 0.075, 2.12, res=1)
    for i, x in enumerate((0.72, 3.24)):
        p.sheet(star(0.17, 0.075, 5, x, 2.32), "#ffd23f", t=0, mat=PLASTIC).move(0, 0.10 + 0.24 * i, 0)
    q = [(2.36, 2.92), (3.02, 2.70), (3.10, 3.06), (2.46, 3.34)]
    c4 = [Vector(v) for v in q]
    for i in range(4):
        for j in range(4):
            at = lambda u, v: (c4[0].lerp(c4[1], u)).lerp(c4[3].lerp(c4[2], u), v)
            p.poly([(v.x, shell_y(MOUSE, v.x, v.y) - 0.10, v.y) for v in (at(i / 4, j / 4), at((i + 1) / 4, j / 4), at((i + 1) / 4, (j + 1) / 4), at(i / 4, (j + 1) / 4))], WHITE, TARTAN)
    for (x0, z0), (x1, z1) in zip(q, q[1:] + q[:1]):
        for t in (0.2, 0.5, 0.8):
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            d = Vector((x - 2.735, z - 3.0)).normalized() * 0.07
            p.stick((x - d.x, shell_y(MOUSE, x, z) - 0.12, z - d.y), (x + d.x, shell_y(MOUSE, x, z) - 0.07, z + d.y), 0.02, CREAM, 3, PAPER)
    # the saddle's button, the collar of the key, a patch on its behind
    for x in (-1.05, -0.05):
        C.nut(p, x, 2.60, 0.10, shell_y(MOUSE, x, 2.60) - 0.02, "#ffd23f", COB2)
    spun(p, [(0.42, 0.0), (0.36, 0.10, BR, TIN), (0.20, 0.16, BR2, TIN), (0, 0.16, BR2, TIN)], 14, 1.78, MID, 3.96)
    # buffers and hooks
    p.box(0.16, 2.6, 0.44, IR2, bottom=True).move(4.22, MID, 0.92)
    tack(p, 4.26, 1.16, 1, 0.50, CREAMY, 0.30)
    hook(p, 4.05, HOOK, 1)
    return p


def cv_ear():
    """An ear of tin, hinged at its lower edge: it flaps when the mouse is in a hurry."""
    p = Piece(1081)
    turned(p, [(0.86, 0.10), (0.88, 0.0, LILA2, PLASTIC), (0.84, -0.08, LILA, PLASTIC), (0.66, -0.03, LILA, PLASTIC), (0.62, 0.02, "#ff8fbc", PLASTIC), (0, 0.07, "#ff9cc4", PLASTIC)], 22, 0, 0.74)
    p.box(0.34, 0.12, 0.22, CHROME, mat=TIN).move(0, 0.02, -0.08)
    return p


def cv_whisk():
    """Three whiskers. Origin at the snout, they point to the right, back along the face."""
    p = Piece(1082)
    for a, l in ((26, 1.05), (4, 1.25), (-20, 1.05)):
        k = math.radians(a)
        p.wire([(0, 0, 0), (math.cos(k) * l * 0.5, -0.34, math.sin(k) * l * 0.5 + 0.03), (math.cos(k) * l, -0.52, math.sin(k) * l - 0.10)], 0.026, "#fff4d8", PLASTIC, k=3, r2=0.012)
    return p


def cv_tail():
    """What is left of a skipping rope. Points to the right."""
    p = Piece(1083)
    p.wire(C.bend([(0, 0, 0), (0.55, 0, 0.55), (1.15, 0, 0.50), (1.30, 0, -0.10), (1.75, 0, -0.12), (1.95, 0, 0.42)], 0.4, 3), 0.085, "#ff8fbc", PLASTIC, k=6, r2=0.035)
    return p


def cv_key():
    """The key. Turns on its shaft, so it has two sides. Origin at the foot of the shaft."""
    p = Piece(1084)
    c = "#ffc93a"
    o = smooth([(-0.16, 0.50), (0.16, 0.50), (0.22, 0.74), (0.62, 0.62), (1.16, 0.80), (1.36, 1.32), (1.14, 1.82), (0.58, 1.94), (0.18, 1.56), (-0.18, 1.56), (-0.58, 1.94), (-1.14, 1.82), (-1.36, 1.32), (-1.16, 0.80), (-0.62, 0.62), (-0.22, 0.74)], 1)
    h = [circle(0.30, 12, s * 0.80, 1.28) for s in (-1, 1)]
    for k in (0, 1):
        p.sheet(o, c, t=0.10, mat=TIN, holes=h, bevel=0.03).move(0, -0.10, 0)
        if k:
            p.turn(180, "Z")
    spun(p, [(0.17, 0.0), (0.17, 0.42, BR, TIN), (0.26, 0.46, BR2, TIN), (0.26, 0.58, BR, TIN), (0.12, 0.64, BR, TIN)], 10)
    return wait_live(p)


def cv_jockey():
    """He holds the rod. Nobody has told the mouse. Origin where he sits; looks to the left."""
    p = Piece(1085)
    for s in (-1, 1):
        p.wire([(0.05, s * 0.45, 0.16), (-0.34, s * 0.78, 0.12), (-0.10, s * 0.92, -0.42), (-0.28, s * 0.94, -0.52)], 0.10, "#f4efe2", KNIT, k=6)
        p.ball(0.14, NIGHT, 7, 4, PLASTIC).move(-0.26, s * 0.96, -0.52)
    spun(p, [(0, 0.0), (0.40, 0.02, "#f4efe2", KNIT), (0.42, 0.18, "#4fdc88", KNIT), (0.36, 0.42, "#ffe45c", KNIT), (0.33, 0.62, "#4fdc88", KNIT), (0.24, 0.78, "#ffe45c", KNIT), (0, 0.80, "#ffe45c", KNIT)], 14)
    m = p.mark()
    cork(p, 0.38, 0.74, "#d9ab6c", 13)
    small_face(p, 0.38, 0.42, -0.35, "#2f7bff", -1, n=13)
    p.sheet(circle(0.05, 6, -0.20, 0.20), "#7a2a1c", t=0.03, mat=PAPER, bevel=0.0).move(0, -0.38, 0)
    p.ball(0.42, "#4fdc88", 14, 4, KNIT, squash=0.92, stripes="#ffe45c", z1=0.5).move(0.02, 0, 0.62)
    p.sheet(circle(0.27, 10, -0.40, 0, sq=0.5), "#ffe45c", t=0.05, mat=KNIT, bevel=0.0).turn(80, "X").move(0, -0.16, 0.66)
    p.ball(0.07, RED, 6, 4, KNIT).move(0.02, 0, 1.02)
    p.group(m).turn(6, "Y").move(-0.04, 0, 0.78)
    p.wire([(-0.12, -0.36, 0.62), (-0.42, -0.42, 0.50), (-0.62, -0.30, 0.74)], 0.075, "#4fdc88", KNIT, k=5)
    p.ball(0.11, "#f4efe2", 7, 5, KNIT).move(-0.64, -0.28, 0.78)
    return p


def cv_rodline():
    """The fishing rod, from his hand forward and up. Points to the left; its tip is at (-4.55, 1.45)."""
    p = Piece(1086)
    p.wire([(0.42, 0, -0.16), (0, 0, 0), (-1.5, 0, 0.62), (-3.1, 0, 1.18), (-4.0, 0, 1.40), (-4.55, 0, 1.45)], 0.055, "#c9803a", WOOD, k=5, r2=0.018)
    for x, z in ((0.10, -0.03), (0.30, -0.11)):
        p.ball(0.085, "#d9ab6c", 7, 4, CORK).move(x, 0, z)
    turned(p, [(0.17, 0.05), (0.17, -0.05, RED, TIN), (0.09, -0.08, CHROME, TIN), (0, -0.08, CHROME, TIN)], 10, -0.24, -0.06)
    p.wire([(-0.24, -0.02, -0.02), (-1.5, -0.03, 0.68), (-3.1, -0.03, 1.24), (-4.55, -0.02, 1.47)], 0.010, CREAM, PAPER, k=3)
    return p


def cv_bait():
    """The piece of cheese everything here runs after. Hangs from the origin."""
    p = Piece(1087)
    p.stick((0, 0, 0), (0, 0, -1.95), 0.012, CREAM, 3, PAPER)
    m = p.mark()
    o = [(-0.52, 0.0), (0.46, 0.0), (0.46, 0.60), (0.40, 0.66), (-0.52, 0.16)]
    pillow(p, o, CHEESE, 0.62, 0.05, 2, PAPER).move(0, -0.31, 0)
    strip(p, [(-0.55, 0.15), (0.40, 0.67), (0.50, 0.60), (0.50, 0.0)], 0.66, WAX, 0.05, PLASTIC, y=-0.33)
    for x, z, r in ((0.22, 0.32, 0.12), (-0.10, 0.16, 0.08), (0.10, 0.12, 0.045), (0.34, 0.12, 0.06)):
        p.sheet(circle(r, 10, x, z), CHEESE2, t=0).move(0, -0.318, 0)
    p.group(m).move(0, 0, -2.52)
    p.halo(0, -2.2, 0.95, "#ffcf5a", 0.4, 12, 0.35)
    return p


# --- 7. the cheese ---------------------------------------------------------------------------------------------------------------------------------------
WINDOWS = ((-1.72, 2.50, 0.44), (-0.44, 2.72, 0.54), (0.98, 2.96, 0.64), (2.06, 4.10, 0.40))


def cv_cheese():
    """The coach: a piece of cheese on the trap it came out of. First class is in the bigger holes."""
    p = Piece(1090)
    # the trap: a board, a spring, a promise
    p.box(8.3, 3.05, 0.30, BIRCH, mat=WOOD, side=shade(BIRCH, 0.75)).move(0, MID, 1.38)
    p.sheet(rect(8.3, 0.32, 0, 1.37), "#efcf98", t=0.08, mat=WOOD, bevel=0.03).move(0, 0.02, 0)
    p.box(7.4, 1.7, 0.30, IR3, bottom=True).move(0, MID, 1.08)
    C.words(p, "SNAP & CO.", 0.24, "#a3281f", -2.72, 0.01, 1.45, "BarlowCondensed-Bold")
    C.words(p, "MIND YOUR HEAD", 0.24, "#a3281f", 0.70, 0.01, 1.45, "BarlowCondensed-Bold")
    # the cheese
    o = [(-3.42, 1.68), (2.72, 1.68), (2.72, 4.74), (2.36, 4.92), (-3.10, 2.86), (-3.42, 2.56)]
    pillow(p, o, CHEESE, 2.8, 0.12, 3, PAPER, holes=[circle(r, 20, x, z) for x, z, r in WINDOWS], hole_deep=0.34, hole_col="#c77f14").move(0, 0.10, 0)
    inside(p, [(-2.4, 1.9), (2.5, 1.9), (2.5, 4.7), (-2.4, 3.0)], "#4a2417", 1.0)
    walls(p, [(-2.4, 1.9), (2.52, 1.9), (2.52, 4.72), (-2.4, 3.0)], "#6e3a1c", 0.42, 1.0)
    for x, z, r in WINDOWS:
        p.sheet(circle(r * 0.86, 16, x + 0.06, z + 0.04), "#a4561f", t=0).move(0, 0.96, 0)
    for x, z, r in ((-2.72, 2.14, 0.20), (-2.52, 2.62, 0.13), (-1.02, 2.10, 0.17), (0.30, 2.22, 0.22), (0.38, 3.52, 0.17), (1.98, 2.24, 0.30), (2.30, 3.22, 0.18), (0.88, 4.02, 0.14), (1.34, 4.12, 0.13), (-1.12, 3.20, 0.11), (1.42, 2.02, 0.10)):
        p.sheet(circle(r, 12, x, z), CHEESE2, t=0, mat=PAPER).move(0, 0.095, 0)
        p.sheet(circle(r * 0.80, 12, x + r * 0.16, z - r * 0.14), "#eeb52e", t=0, mat=PAPER).move(0, 0.088, 0)
    strip(p, [(-3.60, 1.68), (-3.60, 2.60), (-3.20, 3.00), (2.38, 5.08), (2.90, 4.82), (2.90, 1.68)], 3.0, WAX, 0.16, PLASTIC, y=0.04)
    # a stripe of light, a lamp over the way in
    p.neon([(-3.0, 3.24), (2.3, 5.22)], CR, r=0.045, y=0.0, glow=6)
    p.printed("price", 2.24, 2.76, 0.62, 0.06, 12, CHEESE)
    # the spring, and the plate that lets go
    q = 10
    p.wire([(3.40 + math.cos(math.tau * i / q) * 0.26, 0.24 + 2.7 * i / (7 * q), 1.98 + math.sin(math.tau * i / q) * 0.26) for i in range(7 * q + 1)], 0.05, CHROME, TIN, k=4)
    for y in (0.16, 2.98):
        p.box(0.16, 0.10, 0.44, IR, mat=TIN).move(3.40, y, 1.68)
    p.box(0.42, 1.1, 0.06, BR, mat=TIN).move(-3.90, 1.2, 1.69)
    for s in (-1, 1):
        p.box(0.16, 2.8, 0.46, IR2, bottom=True).move(s * 4.14, MID, 0.96)
        tack(p, s * 4.18, 1.24, s, 0.45, COB, 0.30)
        hook(p, s * 3.92, HOOK, s)
    return p


def cv_bar():
    """The bar of the trap, cocked. It trembles. Origin at its spring, stands up."""
    p = Piece(1091)
    H = 2.75
    for y in (0.0, 2.55):
        p.wire([(0, y, 0), (0.06, y, H * 0.5), (0.0, y, H)], 0.055, CHROME, TIN, k=5)
    p.tube(0.055, 2.6, CHROME, 6, mat=TIN, open_=True, axis="Y").move(0, 2.58, H)
    p.ball(0.10, RED, 7, 4, PLASTIC).move(0, -0.04, H)
    return p


def cv_guest_a():
    """A passenger: a thimble who has seen better coaches. Origin at his chin."""
    p = Piece(1092)
    spun(p, [(0, 0.0), (0.33, 0.0, shade(CHROME, 0.7), TIN), (0.36, 0.05, CHROME, TIN), (0.32, 0.12, shade(CHROME, 0.8), TIN), (0.27, 0.52, "#b9c0d4", TIN), (0.20, 0.64, CHROME, TIN), (0, 0.68, shade(CHROME, 1.15), TIN)], 14)
    small_face(p, 0.32, 0.36, -0.27, "#19a37a", -1, n=12)
    p.sheet([(-0.16, 0.13), (0.06, 0.13), (0.03, 0.08), (-0.13, 0.08)], "#7a2a3a", t=0, mat=PAPER).move(0, -0.33, 0)
    p.ball(0.20, "#ff6fa8", 9, 4, KNIT, squash=0.6, z1=0.5).move(0.02, 0, 0.62)
    p.ball(0.07, "#ffd23f", 6, 4, KNIT).move(0.02, 0, 0.78)
    return p


def cv_guest_b():
    """Another one: a cork on its way to a wedding. Origin at his chin."""
    p = Piece(1093)
    cork(p, 0.30, 0.62, "#d9ab6c", 12)
    small_face(p, 0.30, 0.36, -0.27, "#a04dff", -1, n=12)
    spun(p, [(0.34, 0.60), (0.36, 0.64, NIGHT, KNIT), (0.24, 0.66, NIGHT, KNIT), (0.24, 0.72, RED, PAPER), (0.25, 1.0, NIGHT, KNIT), (0, 1.0, "#3a3550", KNIT)], 12)
    for s in (-1, 1):
        p.sheet([(0, 0.0), (s * 0.22, 0.10), (s * 0.22, -0.10)][::s], RED, t=0.05, mat=KNIT, bevel=0.0).move(-0.02, -0.30, 0.02)
    return p


# --- 8. two on a seesaw -----------------------------------------------------------------------------------------------------------------------------------------
def cv_pump():
    """A handcar: a sardine tin, a bolt, a ruler. The two who drive it have not spoken since the last hill."""
    p = Piece(1100)
    blue = "#2f7fd6"
    pillow(p, rrect(5.10, 0.96, 0.30, 0, 0.98, 4), blue, 2.8, 0.14, 3, TIN, side=shade(blue, 0.8)).move(0, 0.06, 0)
    for z in (1.10, 1.82):
        p.wire([(-2.42, 0.03, z), (2.42, 0.03, z)], 0.035, CHROME, TIN, k=4)
    p.box(4.9, 2.6, 0.10, IR3, mat=TIN).move(0, MID - 0.1, 1.90)
    p.printed("sardines", -0.02, 1.46, 0.62, 0.045, 0, blue)
    for s in (-1, 1):
        p.sheet(star(0.15, 0.065, 5, s * 1.18, 1.46), "#ffd23f", t=0, mat=PLASTIC).move(0, 0.045, 0)
    # the lid, rolled up on its key
    n = 30
    strip(p, [(-2.52 - 0.30 + math.cos(a) * r, 2.10 + math.sin(a) * r) for a, r in [(math.radians(-90 + 26 * i), 0.36 - 0.0088 * i) for i in range(n)]][::-1], 2.5, CHROME, 0.02, TIN, y=0.22)
    p.stick((-2.82, 0.30, 2.10), (-2.82, -0.16, 2.10), 0.045, BR, 6, TIN)
    p.sheet(rrect(0.50, 0.24, 0.11, -2.82, 1.98, 3), BR, t=0.05, mat=TIN, bevel=0.0, holes=[rrect(0.28, 0.08, 0.035, -2.82, 2.06, 2)]).move(0, -0.18, 0)
    # the bolt everything turns on
    spun(p, [(0.62, 0.0), (0.62, 0.30, "#8f95a6", TIN), (0.52, 0.36, CHROME, TIN), (0.24, 0.36, IR, TIN), (0.24, 0.94, "#aab0c4", TIN), (0, 0.94, CHROME, TIN)], 6, 0, 1.30, 1.94, 0.4)
    for z in (2.40, 2.52, 2.64, 2.76):
        p.tube(0.265, 0.05, CHROME, 10, mat=TIN).move(0, 1.30, z)
    for y in (0.72, 1.70):
        p.sheet([(-0.30, 2.62), (0.30, 2.62), (0.16, 3.14), (0, 3.22), (-0.16, 3.14)], OR, t=0.10, mat=TIN, bevel=0.03).move(0, y, 0)
    # a torch for the way, a thermos for the pause
    lying(p, [(0, -0.72), (0.15, -0.70, RED, PLASTIC), (0.15, -0.10, RED, PLASTIC), (0.22, 0.05, RED2, PLASTIC)], 10, -1, -1.75, 0.52, 2.16)
    headlamp(p, -1.95, 2.16, 0.19, -1, 0.35, shell=CHROME, long=8.0, power=0.34)
    spun(p, [(0, 0), (0.20, 0.0, "#2f9a5a", STRIPE), (0.20, 0.52, "#2f9a5a", STRIPE), (0.16, 0.58, CREAMY, PLASTIC), (0.17, 0.80, CREAMY, PLASTIC), (0, 0.82, CREAMY, PLASTIC)], 10, 2.05, 2.1, 2.0)
    p.neon([(-0.52, 0.80), (0.52, 0.80)], LI, r=0.045, y=0.30, glow=9)
    return p


def cv_beam():
    """The ruler they sit on. Origin at its bolt."""
    p = Piece(1101)
    C.ruler(p, (-2.55, 0), (2.55, 0), 0.34, "#ffcf4a", y=-0.05, t=0.10, step=0.17)
    p.box(5.1, 0.9, 0.07, "#e0ab36", mat=WOOD, bottom=True).move(0, 0.42, 0.10)
    turned(p, [(0.16, -0.05), (0.16, -0.13, CHROME, TIN), (0.09, -0.18, CHROME, TIN), (0, -0.18, shade(CHROME, 1.2), TIN)], 10)
    for s in (-1, 1):
        p.box(0.72, 0.8, 0.11, RED, mat=KNIT, bottom=True).move(s * 2.10, 0.42, 0.16)                 # cushions
        p.stick((s * 1.50, 0.38, 0.15), (s * 1.50, 0.38, 0.98), 0.045, CHROME, 5, TIN)
        p.tube(0.05, 0.74, "#2a2636", 6, mat=PLASTIC, axis="Y").move(s * 1.50, 0.76, 0.98)
    return p


def cv_tie():
    """The rod between the crank and the ruler: a hairpin. Origin at the crank pin, points up, 2.16 long."""
    p = Piece(1102)
    L = 2.16
    p.wire([(-0.05, 0, 0.10), (-0.05, 0, L * 0.35), (-0.09, 0, L * 0.42), (-0.05, 0, L * 0.50), (-0.05, 0, L - 0.10)], 0.035, "#e9edf6", TIN, k=5)
    p.wire([(0.05, 0, 0.10), (0.05, 0, L * 0.35), (0.09, 0, L * 0.42), (0.05, 0, L * 0.50), (0.05, 0, L - 0.10)], 0.035, "#e9edf6", TIN, k=5)
    for z, r in ((0, 0.15), (L, 0.12)):
        turned(p, [(r, 0.04), (r, -0.04, CHROME, TIN), (r * 0.6, -0.08, RED, TIN), (0, -0.09, RED, TIN)], 10, 0, z)
    return p


def pumper(seed, s, iris, body, hat):
    p = Piece(seed)
    p.wire([(0.0, -0.10, 0.14), (-s * -0.42, -0.16, 0.10), (s * 0.46, -0.14, -0.38)], 0.09, "#8a84c0", DENIM, k=6)          # a leg that dangles
    p.sheet(rrect(0.34, 0.16, 0.06, s * 0.52, -0.50, 2), NIGHT, t=0.18, mat=PLASTIC, bevel=0.03).move(0, -0.24, 0)
    spun(p, [(0, 0.0), (0.34, 0.02, "#8a84c0", DENIM), (0.36, 0.22, body, STRIPE), (0.33, 0.52, body, STRIPE), (0.22, 0.72, body, STRIPE), (0, 0.74, body, STRIPE)], 13)
    p.wire([(s * 0.14, -0.30, 0.56), (s * 0.40, -0.34, 0.44), (s * 0.60, -0.02, 0.82)], 0.07, body, STRIPE, k=5)
    p.ball(0.10, "#d9ab6c", 7, 4, CORK).move(s * 0.60, -0.02, 0.84)
    m = p.mark()
    cork(p, 0.40, 0.80, "#cf9f60", 13)
    small_face(p, 0.40, 0.46, -0.37, iris, s, n=13)
    hat(p, s)
    p.group(m).move(0, 0, 0.70)
    return p


def _bowler(p, s):
    spun(p, [(0.52, 0.76), (0.54, 0.80, NIGHT, KNIT), (0.38, 0.84, NIGHT, KNIT), (0.38, 0.90, RED, PAPER), (0.36, 1.10, NIGHT, KNIT), (0.22, 1.22, "#3a3550", KNIT), (0, 1.25, "#3a3550", KNIT)], 14)
    p.sheet(smooth([(s * -0.20, 0.24), (s * 0.10, 0.30), (s * 0.40, 0.24), (s * 0.44, 0.34), (s * 0.10, 0.20), (s * -0.24, 0.34)][::s], 1), "#3a2418", t=0.06, mat=KNIT, bevel=0.0).move(0, -0.45, 0)


def _hankie(p, s):
    spun(p, [(0.43, 0.70), (0.44, 0.76, "#fff4e0", TARTAN), (0.36, 0.94, "#fff4e0", TARTAN), (0, 1.02, "#fff4e0", TARTAN)], 12)
    for a in (-150, -30, 40, 140):
        k = math.radians(a)
        p.ball(0.09, "#fff4e0", 6, 4, TARTAN).move(math.cos(k) * 0.46, math.sin(k) * 0.46, 0.74)
    p.sheet(smooth([(s * -0.05, 0.20), (s * 0.25, 0.14), (s * 0.27, 0.22), (s * 0.0, 0.27)][::s], 1), "#7a1f2a", t=0, mat=PAPER).move(0, -0.41, 0)


def cv_pump_a():
    """Left end: bowler hat, principles. Looks to the right, at the other one."""
    return pumper(1103, 1, "#e2632a", "#d8352b", _bowler)


def cv_pump_b():
    """Right end: a knotted handkerchief and a stitch in his side."""
    return pumper(1104, -1, "#2f7bff", "#2f9a5a", _hankie)


def cv_flag():
    """A pennant on a stick. Joint at its foot; it streams to the right."""
    p = Piece(1105)
    p.tube(0.08, 0.14, NIGHT, 7, mat=PLASTIC)
    p.stick((0, 0, 0.1), (0, 0, 2.0), 0.03, CHROME, 5, TIN, r2=0.02)
    p.sheet([(0.02, 1.30), (1.05, 1.62), (0.02, 1.94)], "#ff5a48", t=0.03, mat=KNIT, bevel=0.0).move(0, -0.03, 0)
    p.sheet(circle(0.13, 10, 0.30, 1.62), CREAMY, t=0, mat=PAPER).move(0, -0.05, 0)
    p.ball(0.07, "#ffd23f", 7, 4, PLASTIC).move(0, 0, 2.02)
    return p


# --- 9. the sewing machine --------------------------------------------------------------------------------------------------------------------------------------------
def cv_sewing():
    """A sewing machine with a season ticket. It stitches the two rails together, zigzag, and hangs out the flags behind."""
    p = Piece(1110)
    # the table: a drawer full of buttons between the wheels
    p.box(8.3, 3.0, 0.24, "#c87f43", mat=WOOD, side="#8a5228").move(0, MID, 1.46)
    p.sheet(rect(8.3, 0.26, 0, 1.45), "#d9924f", t=0.08, mat=WOOD, bevel=0.03).move(0, 0.02, 0)
    p.box(7.2, 1.8, 0.40, IR3, bottom=True).move(0, MID, 1.06)
    p.box(3.1, 1.6, 0.86, "#8a5228", mat=WOOD, bottom=True).move(0, 1.0, 0.60)
    for i in range(3):
        x = -1.02 + i * 1.02
        p.sheet(rrect(0.94, 0.70, 0.06, x, 0.68, 2), "#d9924f", t=0.07, mat=WOOD, bevel=0.03).move(0, 0.13, 0)
        turned(p, [(0.10, 0.0), (0.12, -0.06, ("#ff4fa0", CREAMY, "#19c3e8")[i], PLASTIC), (0, -0.09, ("#ff4fa0", CREAMY, "#19c3e8")[i], PLASTIC)], 10, x, 1.03, 0.13)
        p.sheet(rect(0.42, 0.11, x, 0.80), CREAMY, t=0, mat=PAPER).move(0, 0.12, 0)
    p.neon([(-3.9, 1.36), (-1.75, 1.36)], LI, r=0.045, y=0.0, glow=7)
    p.neon([(1.75, 1.36), (3.9, 1.36)], LI, r=0.045, y=0.0, glow=7)
    # the bed and the machine
    pillow(p, rrect(7.5, 0.36, 0.14, -0.10, 1.70, 3), JADE2, 2.4, 0.10, 2, PLASTIC, side=JADE).move(0, 0.34, 0)
    p.box(1.5, 1.5, 0.03, CHROME, mat=TIN).move(-2.9, 1.25, 2.06)
    o = [(1.42, 2.02), (3.42, 2.02), (3.60, 2.50), (3.60, 5.20), (3.28, 5.86), (2.50, 6.06), (-1.80, 6.02), (-2.60, 6.20), (-3.36, 6.10), (-3.74, 5.62), (-3.74, 3.62), (-2.30, 3.62), (-2.20, 4.30), (-1.86, 4.66), (0.76, 4.66), (1.22, 4.34), (1.42, 3.74)]
    pillow(p, smooth(o, 1), JADE, 2.1, 0.30, 4, PLASTIC, crown=0.10, side=shade(JADE, 0.92)).move(0, 0.42, 0)
    p.band([(-1.70, 4.90), (0.80, 4.90), (1.50, 4.60), (1.70, 4.0), (1.70, 2.35)], 0.05, "#e9b84a", 0.31, False)
    p.band([(-1.70, 5.84), (2.45, 5.88), (3.10, 5.68), (3.36, 5.14), (3.36, 2.35)], 0.05, "#e9b84a", 0.31, False)
    p.text("ZigZag", 0.98, "#fff4d8", 0.05, "Shrikhand-Regular", -0.10, 0.30, 5.10, res=1)
    for x, z, h, d, a in ((-2.0, 5.42, 0.50, "flower_b", 0), (1.96, 5.42, 0.62, "flower_a", 10), (2.62, 5.58, 0.40, "flower_c", 30), (1.98, 2.52, 0.40, "flower_c", 0)):
        p.printed(d, x, z, h, 0.295, a, JADE)
    # the head: a chrome plate, a dial, the foot
    p.sheet(rrect(0.98, 1.90, 0.16, -3.02, 3.86, 3), CHROME, t=0.06, mat=TIN, bevel=0.02).move(0, 0.26, 0)
    p.sheet(rrect(0.13, 1.05, 0.06, -2.76, 4.50, 2), "#1b1830", t=0).move(0, 0.255, 0)
    turned(p, [(0.21, 0.02), (0.21, -0.07, BR, TIN), (0.13, -0.10, shade(BR, 1.3), TIN), (0.12, -0.20, CHROME, TIN), (0, -0.21, CHROME, TIN)], 12, -3.24, 4.26, 0.26)
    p.tube(0.09, 1.10, CHROME, 7, mat=TIN).move(-2.74, 1.12, 2.55)
    p.sheet([(-3.20, 2.08), (-2.66, 2.08), (-2.62, 2.24), (-2.70, 2.60), (-2.82, 2.60), (-2.86, 2.26), (-3.24, 2.20)], CHROME, t=0.30, mat=TIN, bevel=0.03).move(0, 0.98, 0)
    # the lamp that shines on the work
    p.bulb(-2.02, 4.42, 0.13, WARM, 0.62, glow=8)
    p.tube(0.22, 0.14, CHROME, 10, r2=0.12, mat=TIN).move(-2.02, 0.62, 4.54)
    # belt from the axle up to the flywheel
    for a, b in (((2.98, 0.72), (3.20, 3.46)), ((2.12, 0.72), (1.86, 3.46))):
        p.wire([(a[0], 0.10, a[1]), (b[0], 0.10, b[1])], 0.045, "#5a3526", KNIT, k=4)
    # pins for the thread, and its way to the needle
    p.stick((0.72, 1.3, 5.9), (0.72, 1.3, 7.05), 0.035, CHROME, 5, TIN)
    for x in (-1.2, -2.3):
        p.wire([(x, 0.9, 6.02), (x, 0.9, 6.24), (x - 0.10, 0.9, 6.32), (x - 0.16, 0.9, 6.22)], 0.025, CHROME, TIN, k=4)
    p.wire([(0.46, 1.1, 6.52), (-1.2, 0.9, 6.28), (-2.3, 0.9, 6.28), (-2.74, 0.40, 6.06), (-2.76, 0.16, 5.2)], 0.018, "#ff4fa0", PAPER, k=3)
    # cloth under the foot, over the edge of the bed
    strip(p, [(-3.7, 2.10), (-1.6, 2.10), (0.9, 2.14)], 1.3, WHITE, 0.03, TARTAN, y=0.62)
    hem = [(-3.62, 2.14), (0.86, 2.18)]
    n = 9
    hem += [(0.86 - 4.48 * i / n, 1.60 + (0.10 if i % 2 else 0.0)) for i in range(n + 1)]
    p.sheet(hem[::-1], WHITE, t=0.03, mat=TARTAN, bevel=0.0).move(0, 0.24, 0)
    p.band([(-3.5 + i * 0.12, 1.92 + (0.07 if i % 2 else 0.0)) for i in range(35)], 0.03, "#fff4d8", 0.225, False)
    # stool, lamp in front, beams
    spun(p, [(0.30, 0.0), (0.32, 0.05, "#c98f4e", WOOD), (0.18, 0.12, "#d9a05a", WOOD), (0.18, 0.40, "#ff4fa0", KNIT), (0.30, 0.48, "#c98f4e", WOOD), (0, 0.50, "#d9a05a", WOOD)], 12, 0.42, 1.30, 2.06)
    headlamp(p, -4.02, 1.96, 0.27, -1, 0.52, shell="#ff4fa0", long=9.0, power=0.38)
    for s in (-1, 1):
        p.box(0.16, 2.8, 0.50, RED2, bottom=True).move(s * 4.10, MID, 0.98)
        tack(p, s * 4.14, 1.26, s, 0.45, "#ff4fa0", 0.28)
    taillamp(p, 4.02, 1.76, 0.12, 0.30, 0.20)
    return p


def cv_fly():
    """The flywheel of the sewing machine, driven by a belt. r = 0.80."""
    p = Piece(1111)
    turned(p, [(0.76, 0.10), (0.80, 0.08, IR, TIN), (0.72, 0.02, IR2, TIN), (0.80, -0.04, IR, TIN), (0.78, -0.09, "#e9b84a", TIN), (0.66, -0.09, "#e9b84a", TIN), (0.65, 0.06, BR2, TIN)], 26)
    n = 5
    for i in range(n):
        a = math.tau * i / n
        q = [(0.10, 0.0), (0.26, 0.16), (0.46, 0.10), (0.68, -0.03)]
        p.band([(math.cos(a) * u - math.sin(a) * v, math.sin(a) * u + math.cos(a) * v) for u, v in q], 0.085, "#e9b84a", -0.04, False, TIN)
    turned(p, [(0.17, 0.05), (0.17, -0.08, CHROME, TIN), (0.10, -0.12, RED, PLASTIC), (0, -0.13, RED, PLASTIC)], 12)
    return p


def cv_stitch():
    """The needle bar. Origin at its clamp, half way of its stroke."""
    p = Piece(1112)
    p.tube(0.085, 1.0, "#eef1f8", 7, mat=TIN, open_=True).move(0, 0, 0.0)
    p.box(0.28, 0.26, 0.24, CHROME, mat=TIN, bottom=True).move(0, 0, -0.12)
    boss(p, 0.0, 0.0, 0.07, -0.12, -0.24, RED, 7, PLASTIC)
    p.stick((0, 0, -0.10), (0, 0, -1.05), 0.045, "#ffffff", 5, TIN, r2=0.012)
    p.wire([(0.06, -0.06, 0.8), (0.07, -0.08, 0.0), (0.02, -0.05, -0.95)], 0.014, "#ff4fa0", PAPER, k=3)
    return p


def cv_lever():
    """The take-up lever in its slot."""
    p = Piece(1113)
    p.sheet(rrect(0.34, 0.12, 0.05, -0.08, -0.06, 2), CHROME, t=0.10, mat=TIN, bevel=0.02).move(0, -0.10, 0)
    p.sheet(circle(0.10, 8, -0.24, 0), CHROME, t=0.06, mat=TIN, holes=[circle(0.045, 6, -0.24, 0)], bevel=0.0).move(0, -0.12, 0)
    return p


def cv_bobbin():
    """A small reel on the pin of the machine."""
    p = Piece(1114)
    w = "#d9a05a"
    spun(p, [(0, 0.0), (0.34, 0.0, shade(w, 0.7), WOOD), (0.36, 0.09, w, WOOD), (0.26, 0.14, shade(w, 1.1), WOOD), (0.31, 0.24, "#ff4fa0", KNIT), (0.31, 0.62, "#ff4fa0", KNIT), (0.26, 0.72, shade(w, 0.7), WOOD), (0.36, 0.77, w, WOOD), (0.34, 0.86, shade(w, 1.2), WOOD), (0, 0.86, shade(w, 1.2), WOOD)], 14)
    p.wire([(math.cos(i * 0.7) * 0.318, math.sin(i * 0.7) * 0.318, 0.24 + 0.38 * i / 26) for i in range(27)], 0.018, "#ffb6d8", PAPER, k=3)
    return wait_live(p)


def cv_tailor():
    """A pincushion with opinions and a tape round the neck. Origin at the seat, looks to the left."""
    p = Piece(1115)
    spun(p, [(0, 0.0), (0.40, 0.03, "#8a84c0", DENIM), (0.42, 0.22, "#8fb8ff", KNIT), (0.34, 0.56, "#8fb8ff", KNIT), (0.20, 0.72, "#8fb8ff", KNIT), (0, 0.72, "#8fb8ff", KNIT)], 14)
    p.sheet([(-0.10, 0.70), (0.02, 0.70), (0.10, 0.10), (-0.02, 0.08)], "#ffd23f", t=0.03, mat=PLASTIC, bevel=0.0).move(0, -0.40, 0)
    for s, x0 in ((-1, -0.20), (1, 0.05)):
        p.wire([(x0, -0.28 - 0.05 * s, 0.52), (-0.52, -0.40 - 0.08 * s, 0.24), (-0.92, -0.32 - 0.1 * s, 0.02)], 0.075, "#8fb8ff", KNIT, k=5)
        p.ball(0.12, "#fff4e0", 8, 5, KNIT).move(-0.96, -0.32 - 0.1 * s, 0.0)
    m = p.mark()
    p.ball(0.58, "#ff6a50", 15, 8, KNIT, squash=0.86)
    for i in range(6):                                         # its segments
        a = math.radians(-165 + i * 30)
        p.wire([(math.cos(a) * 0.59 * math.sin(math.radians(t)), math.sin(a) * 0.59 * math.sin(math.radians(t)), 0.59 * 0.86 * math.cos(math.radians(t))) for t in (18, 55, 90, 125, 158)], 0.016, "#a01f18", PAPER, k=3)
    p.sheet(star(0.40, 0.15, 6), "#4f9a3a", t=0.0, mat=KNIT).turn(-70, "X").move(0, -0.08, 0.50)
    small_face(p, 0.52, 0.0, -0.50, "#19a37a", -1, n=14, size=0.40)
    p.sheet(smooth([(-0.30, -0.24), (0.02, -0.18), (0.04, -0.24), (-0.14, -0.34)], 1), "#5a0f14", t=0, mat=PAPER).move(0, -0.55, 0)
    for x, dx, dz, c in ((-0.34, -0.26, 0.34, "#19c3e8"), (-0.08, -0.06, 0.46, "#ffffff"), (0.20, 0.14, 0.42, "#ffd23f"), (0.40, 0.34, 0.26, "#7ad63f")):
        p.stick((x, -0.06, 0.38), (x + dx, -0.10, 0.44 + dz), 0.014, CHROME, 3, TIN)
        p.ball(0.06, c, 6, 4, PLASTIC).move(x + dx, -0.10, 0.44 + dz)
    p.group(m).move(-0.02, 0, 1.12)
    return p


def cv_flags():
    """Bunting, fresh from the needle. Streams to the right from the origin."""
    p = Piece(1116)
    n = 7
    pts = [(i * 0.42, 0, -0.10 * math.sin(math.pi * i / n) - 0.03 * i) for i in range(n + 1)]
    p.wire(pts, 0.018, CREAM, PAPER, k=3)
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        c, mt = (("#ff7cbc", KNIT), ("#ffe45c", KNIT), (WHITE, TARTAN), ("#5fe2ff", KNIT), ("#ff5a48", KNIT), ("#fff8e8", KNIT), ("#b4ff5c", KNIT))[i]
        p.sheet([(a[0] + 0.03, a[2]), ((a[0] + b[0]) / 2, a[2] - 0.52), (b[0] - 0.03, b[2])], c, t=0.03, mat=mt, bevel=0.0).move(0, -0.015, 0)
    return p


def grown(fn, s):
    """The same piece, s times as big."""
    def make():
        p = fn()
        for v in list(p.bm.verts) + list(p.gm.verts):
            v.co *= s
        return p
    return make


# --- time, flying -----------------------------------------------------------------------------------------------------------------------------------------------------------
def cv_watch():
    """A pocket watch with wings: it always gets there before you do. Its middle is at (0, 0, 2.2)."""
    p = Piece(1120)
    c = "#3f8fe0"
    m = p.mark()
    turned(p, [(1.28, 0.55), (1.42, 0.30, shade(c, 0.7), TIN), (1.46, 0.0, c, TIN), (1.38, -0.22, shade(c, 1.1), TIN), (1.24, -0.32, CHROME, TIN), (1.12, -0.28, shade(CHROME, 1.2), TIN), (1.08, -0.14, shade(CHROME, 0.7), TIN), (0, -0.14, CREAMY, PAPER)], 30)
    p.printed("clock", 0, 0, 2.10, -0.17, 0, CREAMY)
    # crown, ring, a little propeller hat for the crown
    p.stick((0, 0.05, 1.40), (0, 0.05, 1.66), 0.13, CHROME, 8, TIN)
    lathe_ = [(0.0, 1.62), (0.24, 1.64, BR2, TIN), (0.27, 1.74, BR, TIN), (0.27, 1.90, BR, TIN), (0.20, 2.0, shade(BR, 1.2), TIN), (0, 2.02, shade(BR, 1.3), TIN)]
    spun(p, lathe_, 12, 0, 0.05)
    p.wire([(math.cos(math.radians(a)) * 0.42, 0.05, 1.86 + math.sin(math.radians(a)) * 0.42) for a in range(-30, 211, 24)], 0.05, CHROME, TIN, k=5)
    p.neon(circle(1.52, 30), LI, r=0.045, y=0.05, closed=True, glow=8)
    # goggles, because of the wind
    for s in (-1, 1):
        turned(p, [(0.30, 0.05), (0.31, -0.06, "#7a3a22", PLASTIC), (0.26, -0.13, "#9a4f2e", PLASTIC), (0.23, -0.05, NIGHT, PLASTIC)], 14, s * 0.32 + 0.10, 0.62, -0.20)
        p.eye(s * 0.32 + 0.10, 0.62, 0.205, -0.13, "#e2632a", n=14)
    p.band([(-1.22, 0.50), (-0.52, 0.60)], 0.11, "#7a3a22", -0.20, False)
    p.band([(0.72, 0.62), (1.24, 0.54)], 0.11, "#7a3a22", -0.20, False)
    p.printed("mouth_grin", 0.12, -0.58, 0.40, -0.20, 0, CREAMY)
    p.group(m).turn(8, "Y").move(0, 0.4, 2.2)
    p.bulb(0.0, 0.62, 0.10, CR, 0.40, glow=6)
    return p


def cv_wing():
    """A wing of envelopes. Origin at the shoulder; it is spread to the left and up."""
    p = Piece(1121)
    n = 5
    for i in range(n):
        a = math.radians(178 - i * 17)
        L = (2.7, 2.65, 2.35, 1.95, 1.5)[i]
        w = 0.34
        k, q = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        o = [q * -w * 0.55, k * L * 0.86 - q * w, k * L, k * L * 0.90 + q * w * 0.7, q * w * 0.55]
        c = ("#fff1cf", "#f3dfae", "#fff1cf", "#f3dfae", "#fff1cf")[i]
        p.sheet([(v.x, v.y) for v in o], c, t=0.04, mat=PAPER, bevel=0.0).move(0, 0.10 - i * 0.045, 0)
        e = k * L * 0.80
        p.sheet(shift(rect(0.22, 0.13, 0, -0.065), e.x, e.y, 1, math.degrees(a)), (RED, COB, RED, COB, RED)[i], t=0, mat=PAPER).move(0, 0.088 - i * 0.045, 0)
    p.sheet(smooth([(0.22, -0.20), (0.24, 0.30), (-0.30, 0.62), (-0.80, 0.42), (-0.70, -0.06), (-0.30, -0.26)], 1), "#ffffff", t=0.08, mat=KNIT, bevel=0.02).move(0, -0.18, 0)
    turned(p, [(0.17, 0.0), (0.16, -0.08, BR, TIN), (0, -0.11, shade(BR, 1.2), TIN)], 10, 0, 0, -0.18)
    return p


def cv_chain():
    """A length of watch chain, 1.05 m. Hangs from the origin."""
    p = Piece(1122)
    links(p, (0, 0, 0.05), (0, 0, -1.10), 0.115, "#ffcf5a")
    return p


def cv_fob():
    """What hangs at the end of it: a key, so that he can wind himself. Hangs from the origin."""
    p = Piece(1123)
    c = "#ffcf5a"
    p.sheet(circle(0.24, 14, 0, -0.28), c, t=0.07, mat=TIN, holes=[circle(0.13, 10, 0, -0.28)], bevel=0.02)
    p.sheet([(-0.045, -1.18), (0.045, -1.18), (0.045, -0.50), (-0.045, -0.50)], c, t=0.07, mat=TIN, bevel=0.0)
    p.sheet([(0.03, -1.16), (0.26, -1.16), (0.26, -1.04), (0.15, -1.04), (0.15, -0.96), (0.26, -0.96), (0.26, -0.86), (0.03, -0.86)], c, t=0.06, mat=TIN, bevel=0.0)
    return p


# --- what the works are levelled with ----------------------------------------------------------------------------------------------------------------------------------------
def cv_wedge():
    """A door stop. 1 wide, 1 high at its right end, its top is level at z = 0; the script stretches it to fit the hill."""
    p = Piece(1130)
    p.sheet([(-0.5, -0.02), (0.5, -1.0), (0.5, 0.0), (-0.5, 0.0)], "#e0ab55", t=2.6, mat=WOOD, bevel=0.0, back=True, side_mat=WOOD)
    return wait_live(p)


def book(seed, title, cloth, gold="#f0c75a"):
    """A fat book lying down, its spine towards us: 4.6 wide, 0.62 thick, 2.6 deep. Stands on z = 0."""
    p = Piece(seed)
    pillow(p, rrect(4.6, 0.62, 0.10, 0, 0, 2), cloth, 0.30, 0.09, 2, KNIT, side=shade(cloth, 0.9))
    for z in (0.0, 0.54):
        p.box(4.56, 2.5, 0.08, cloth, mat=KNIT, bottom=True).move(0, 1.35, z)
    p.box(4.40, 2.2, 0.46, "#efe2c0", mat=PAPER, side="#d9c79c").move(0, 1.35, 0.08)
    for x in (-1.98, -1.72, 1.72, 1.98):
        p.panel(0.07, 0.56, PAPER, gold, x, -0.012, 0.03)
    C.words(p, title, 0.40, gold, 0, -0.014, 0.17, "BarlowCondensed-Bold")
    return p


def cv_leg():
    """A front for the back legs of the alarm clock, which stand behind the rails. 3.8 wide, 11.7 high, on the street."""
    p = Piece(1133)
    p.sheet(rect(3.8, 11.7), IR, t=0.30, bevel=0.10)
    for i, z in enumerate((4.2, 6.9, 9.4)):
        k = p.rng.randint(0, 40)
        p.panel(1.5, 1.5, WINDOW, (WARM, "#ff9550", WARM)[i], 0, -0.03, z, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        p.sheet(rect(2.0, 2.0, 0, z - 0.25), BR2, t=0.16, mat=TIN, holes=[rect(1.5, 1.5, 0, z)], bevel=0.0).move(0, -0.16, 0)
    for s in (-1, 1):
        screws(p, [(s * 1.62, 0.8 + 1.45 * i) for i in range(8)], 0.0, 0.14, "#8a8794")
    p.neon([(-1.5, 3.3), (1.5, 3.3)], OR, r=0.10, y=-0.22, glow=8)
    p.sheet(rect(4.1, 0.8), "#2a2730", t=0.2, mat=STRIPE, bevel=0.05).move(0, -0.2, 0)
    return p


def cv_book_a():
    return book(1131, "WHO IS LATE: A TO K", "#b8322c")


def cv_book_b():
    return book(1132, "EXCUSES, VOL. NINE", "#2f6fae")


NEON_POWER = 14.0
PROPS = [
    ("cv_w_drive", cv_w_drive, 1.3), ("cv_w_goods", cv_w_goods, 1.3), ("cv_w_button", cv_w_button, 1.3),
    ("cv_rod", cv_rod, 1.0), ("cv_conrod", cv_conrod, 1.0), ("cv_piston", cv_piston, 1.0), ("cv_bogie", cv_bogie, 1.1), ("cv_clip", cv_clip, 0.8),
    ("cv_stoker", cv_stoker, 1.4), ("cv_lid", cv_lid, 1.2), ("cv_tag", cv_tag, 1.0), ("cv_needle", cv_needle, 0.6),
    ("cv_blade", cv_blade, 1.2), ("cv_coil", cv_coil, 1.1), ("cv_worm", cv_worm, 1.3), ("cv_rag", cv_rag, 0.9),
    ("cv_jaw", cv_jaw, 1.4), ("cv_cowboy", cv_cowboy, 1.3),
    ("cv_reel_a", cv_reel_a, 1.0), ("cv_reel_b", cv_reel_b, 1.0), ("cv_reel_c", cv_reel_c, 1.0), ("cv_granny", cv_granny, 1.3), ("cv_needles", cv_needles, 0.9), ("cv_scarf", cv_scarf, 1.0),
    ("cv_bird", cv_bird, 1.3), ("cv_lantern", cv_lantern, 0.9), ("cv_brake", cv_brake, 0.3), ("cv_cone", cv_cone, 0.9), ("cv_pend", cv_pend, 0.9), ("cv_minute", cv_minute, 0.7),
    ("cv_ear", cv_ear, 1.0), ("cv_whisk", cv_whisk, 0.6), ("cv_tail", cv_tail, 0.7), ("cv_key", cv_key, 0.8), ("cv_jockey", cv_jockey, 1.3), ("cv_rodline", cv_rodline, 0.6), ("cv_bait", cv_bait, 1.0),
    ("cv_bar", cv_bar, 0.6), ("cv_guest_a", cv_guest_a, 1.2), ("cv_guest_b", cv_guest_b, 1.2),
    ("cv_beam", cv_beam, 1.0), ("cv_tie", cv_tie, 0.7), ("cv_pump_a", cv_pump_a, 1.2), ("cv_pump_b", cv_pump_b, 1.2), ("cv_flag", cv_flag, 0.8),
    ("cv_fly", cv_fly, 1.0), ("cv_stitch", cv_stitch, 0.8), ("cv_lever", cv_lever, 0.6), ("cv_bobbin", cv_bobbin, 0.8), ("cv_tailor", cv_tailor, 1.3), ("cv_flags", cv_flags, 0.9),
    ("cv_wedge", cv_wedge, 0.5), ("cv_leg", cv_leg, 0.8), ("cv_book_a", cv_book_a, 1.0), ("cv_book_b", cv_book_b, 1.0),
    ("cv_wing", grown(cv_wing, 1.35), 1.1), ("cv_chain", grown(cv_chain, 1.35), 0.6), ("cv_fob", grown(cv_fob, 1.35), 0.7),
    ("cv_kettle", cv_kettle, 1.5), ("cv_tape", cv_tape, 1.4), ("cv_stapler", cv_stapler, 1.3), ("cv_spools", cv_spools, 1.3), ("cv_cuckoo", cv_cuckoo, 1.4),
    ("cv_mouse", cv_mouse, 1.5), ("cv_cheese", cv_cheese, 1.4), ("cv_pump", cv_pump, 1.3), ("cv_sewing", cv_sewing, 1.4), ("cv_watch", grown(cv_watch, 1.35), 1.3),
]
TWO_SIDED = ("cv_reel_a", "cv_reel_b", "cv_reel_c", "cv_key", "cv_bobbin", "cv_wedge")
BODIES = ("cv_kettle", "cv_tape", "cv_stapler", "cv_spools", "cv_cuckoo", "cv_mouse", "cv_cheese", "cv_pump", "cv_sewing")
AIRBORNE = tuple(q[0] for q in PROPS if q[0] not in BODIES)
TRACK = (NEAR, FAR_)
GOODS = dict(track=TRACK, rails=True, hitch=0.72, pull=2.4)


def clip(tail):
    """The coupling of a goods wagon whose right hook is at x = tail, to the left hook of whatever goes in front."""
    return ("cv_clip", (tail, -0.24, HOOK), "link", dict(long=CLIP))


RIGS = {
    "kettle": dict(body="cv_kettle", hooks=(-4.45, 4.40), nose=4.95, tail=-4.95, high=6.9, axles=[(-3.0, 1.0), (-0.75, 1.0), (1.5, 1.0), (3.62, 0.66)], wheels=["cv_w_drive", "cv_w_drive", "cv_w_drive", "cv_w_goods"], **GOODS,
                   hz=3.4, damp=0.40, cg=1.2, top=1.0, belly=0.80, belly_nose=0.32, belly_tail=0.80, puff=(KX + 2.75, MID, KZ + 2.6), chimney=True, smoke="#efe6dc",
                   parts=[("cv_rod", (0, -0.08, 0), "rod", dict(axle=0, rr=0.46, to=1)), ("cv_rod", (0, -0.17, 0), "rod", dict(axle=1, rr=0.46, to=2)),
                          ("cv_conrod", (-0.29, -0.27, 1.0), "conrod", dict(axle=1, rr=0.46, long=2.75, line=1.75)), ("cv_piston", (2.36, -0.24, 1.75), "slide", dict(axle=1, rr=0.46, long=2.75, line=1.75)),
                          ("cv_stoker", (-2.55, 0.92, 3.52), "bob", dict(hz=2.3, damp=0.16, far=0.18, lean=0.8, nod=0.05)),
                          ("cv_lid", (KX, MID, KZ + 2.36), "lid", dict(hz=5.0)),
                          ("cv_tag", (KX + 0.72, -0.30, KZ + 2.14), "hang", dict(len=1.1, damp=0.7)),
                          ("cv_needle", (KX - 0.55, -0.24, KZ + 1.05), "dial", dict(lo=2.3, hi=-2.3))]),
    "tape": dict(body="cv_tape", hooks=(-3.78, 3.78), nose=4.3, tail=-4.3, high=5.2, axles=[(-2.45, 0.66), (2.45, 0.66)], wheels="cv_w_goods", **GOODS,
                 hz=4.0, damp=0.42, cg=1.4, belly=0.52, belly_nose=0.9, belly_tail=0.9,
                 parts=[clip(3.78),
                        ("cv_blade", (1.75, 0.50, 2.11), "load", dict(lo=-1.05, hi=1.0, hz=0.30, damp=0.10)), ("cv_coil", (WX, 0.40, WZ), "coil_up", dict(number=1, r=0.62)),
                        ("cv_worm", (1.12, 0.42, 2.51), "bob", dict(on=1, stay=(1.12, 1.78), hz=2.4, damp=0.14, far=0.10, lean=1.2)),
                        ("cv_rag", (1.86, 0.02, 2.52), "hang", dict(on=1, len=0.7, damp=1.0, wind=0.10))]),
    "stapler": dict(body="cv_stapler", hooks=(-4.05, 4.05), nose=4.7, tail=-4.7, high=4.4, axles=[(-3.17, 0.66), (-1.53, 0.66), (1.53, 0.66), (3.17, 0.66)], wheels="cv_w_goods", **GOODS,
                    hz=4.2, damp=0.42, cg=1.2, belly=0.85, belly_nose=0.9, belly_tail=0.9,
                    parts=[clip(4.05), ("cv_bogie", (-2.35, -0.02, 0.66), "bogie", dict(axles=[0, 1])), ("cv_bogie", (2.35, -0.02, 0.66), "bogie", dict(axles=[2, 3])),
                           ("cv_jaw", (SHX, 0, SHZ), "jaw", dict(lo=-0.115, hi=0.20, hz=1.7, damp=0.10, kick=1.5)),
                           ("cv_cowboy", (SHX + 4.10, 1.18, SHZ + 2.28), "bob", dict(on=3, hz=1.9, damp=0.12, far=0.16, lean=1.6))]),
    "spools": dict(body="cv_spools", hooks=(-3.74, 3.74), nose=4.3, tail=-4.3, high=5.6, axles=[(-2.45, 0.66), (2.45, 0.66)], wheels="cv_w_goods", **GOODS,
                   hz=3.9, damp=0.42, cg=1.5, belly=0.9, belly_nose=0.9, belly_tail=0.9,
                   parts=[clip(3.74),
                          ("cv_reel_a", (THREADS[0][3], MID, 1.56), "top", dict(gear=0.10)), ("cv_reel_b", (THREADS[1][3], MID, 1.56), "top", dict(gear=-0.14)), ("cv_reel_c", (THREADS[2][3], MID, 1.56), "top", dict(gear=0.19)),
                          ("cv_granny", (-3.0, 1.00, 2.72), "bob", dict(hz=1.9, damp=0.18, far=0.16, lean=0.8, nod=0.05)),
                          ("cv_needles", (-2.44, 0.34, 3.02), "crank", dict(gear=0.24, amp=0.16, by=(0.05, 0.05))),
                          ("cv_scarf", (-3.62, -0.30, 2.62), "whip", dict(hz=0.9, damp=0.10, len=1.8, dir=180, wind=0.0))]),
    "cuckoo": dict(body="cv_cuckoo", hooks=(-3.60, 3.60), nose=4.2, tail=-4.2, high=6.7, axles=[(-2.35, 0.66), (2.35, 0.66)], wheels="cv_w_goods", **GOODS,
                   hz=3.6, damp=0.40, cg=1.7, belly=0.56, belly_nose=0.6, belly_tail=0.6,
                   parts=[clip(3.60),
                          ("cv_bird", (0, 0.55, 3.62), "peep", dict(up=0.82)), ("cv_minute", (0, -0.06, DZ), "spin", dict(gear=0.012, idle=0.0)), ("cv_needle", (0, -0.03, DZ), "spin", dict(gear=0.001, idle=0.0)),
                          ("cv_pend", (0, -0.05, 2.06), "hang", dict(len=0.5, damp=0.25, wind=0.0)),
                          ("cv_cone", (-0.95, -0.10, 2.42), "hang", dict(len=0.95, damp=0.35)), ("cv_cone", (0.95, -0.10, 2.10), "hang", dict(len=1.05, damp=0.35)),
                          ("cv_lantern", (-3.46, 0.20, 3.78), "hang", dict(len=0.7, damp=0.6)), ("cv_brake", (-3.66, -0.14, 1.80), "brake")]),
    # to the left: "tail" is their front end
    "mouse": dict(body="cv_mouse", hooks=(-4.00, 4.05), nose=4.55, tail=-6.0, high=4.2, axles=[(-2.55, 0.70), (0.05, 0.70), (2.65, 0.70)], wheels="cv_w_button", track=TRACK, rails=True, hitch=0.72,
                  hz=3.4, damp=0.38, cg=1.3, pull=2.8, top=1.0, belly=0.60, belly_tail=1.35, belly_nose=0.9,
                  parts=[("cv_ear", (-1.92, 0.62, 3.42), "whip", dict(hz=2.4, damp=0.10, len=1.1, wind=0.012)), ("cv_ear", (-1.50, 2.35, 3.62), "whip", dict(hz=2.1, damp=0.10, len=1.1, wind=0.012)),
                         ("cv_whisk", (-3.86, 0.92, 1.78), "whip", dict(hz=4.0, damp=0.08, len=0.9, dir=0, wind=0.0)),
                         ("cv_tail", (4.18, MID, 1.92), "whip", dict(hz=1.3, damp=0.10, len=1.4, dir=0, wind=0.0)),
                         ("cv_key", (1.78, MID, 4.06), "top", dict(gear=-0.045, idle=0.06)),
                         ("cv_jockey", (-0.52, MID, 4.06), "bob", dict(hz=2.0, damp=0.14, far=0.18, lean=1.0, nod=0.05)),
                         ("cv_rodline", (-1.18, MID - 0.28, 4.86), "whip", dict(hz=1.6, damp=0.07, len=3.2, dir=162, wind=0.0)),
                         ("cv_bait", (-5.73, MID - 0.28, 6.31), "hang", dict(on=6, len=2.3, damp=0.55, wind=0.10))]),
    "cheese": dict(body="cv_cheese", hooks=(-3.92, 3.92), nose=4.45, tail=-4.45, high=5.1, axles=[(-3.12, 0.70), (-1.48, 0.70), (1.48, 0.70), (3.12, 0.70)], wheels="cv_w_button", track=TRACK, rails=True, hitch=0.72,
                   hz=3.9, damp=0.42, cg=1.4, pull=2.8, belly=0.8, belly_nose=0.8, belly_tail=0.8,
                   parts=[("cv_clip", (-3.92 - CLIP, -0.22, HOOK), "link", dict(long=CLIP, back=True)),
                          ("cv_bogie", (-2.30, -0.02, 0.70), "bogie", dict(axles=[0, 1])), ("cv_bogie", (2.30, -0.02, 0.70), "bogie", dict(axles=[2, 3])),
                          ("cv_guest_a", (WINDOWS[0][0], 0.50, WINDOWS[0][1] - 0.92), "peep", dict(up=0.52, off=0.0)), ("cv_guest_b", (WINDOWS[1][0], 0.52, WINDOWS[1][1] - 1.06), "peep", dict(up=0.56, off=1.9)),
                          ("cv_guest_a", (WINDOWS[2][0] - 0.22, 0.56, WINDOWS[2][1] - 1.10), "peep", dict(up=0.62, off=4.1)), ("cv_guest_b", (WINDOWS[3][0], 0.50, WINDOWS[3][1] - 1.02), "peep", dict(up=0.50, off=3.0)),
                          ("cv_bar", (3.40, 0.30, 1.98), "whip", dict(hz=2.2, damp=0.035, len=2.4, wind=0.004))]),
    "pump": dict(body="cv_pump", nose=2.75, tail=-3.3, high=3.4, axles=[(-1.42, 0.70), (1.42, 0.70)], wheels="cv_w_button", track=TRACK, rails=True,
                 hz=3.8, damp=0.42, cg=1.5, pull=2.6, top=0.94, belly=0.62, belly_tail=0.9, belly_nose=0.9,
                 parts=[("cv_beam", (0, 0.62, 3.0), "seesaw", dict(axle=1, rr=0.34, arm=1.42, long=2.30)), ("cv_tie", (1.42, -0.16, 0.70), "tie", dict(axle=1, rr=0.34, arm=1.42, long=2.30, pivot=(0.0, 3.0))),
                        ("cv_pump_a", (-2.08, 1.02, 3.26), "bob", dict(on=0, hz=2.2, damp=0.16, far=0.12, lean=0.8)), ("cv_pump_b", (2.08, 1.02, 3.26), "bob", dict(on=0, hz=2.0, damp=0.16, far=0.12, lean=0.8)),
                        ("cv_flag", (0.10, 2.5, 1.95), "whip", dict(hz=1.8, damp=0.07, len=1.6))]),
    "sewing": dict(body="cv_sewing", nose=4.45, tail=-4.5, high=6.3, axles=[(-2.55, 0.70), (2.55, 0.70)], wheels="cv_w_button", track=TRACK, rails=True,
                   hz=3.5, damp=0.40, cg=1.9, pull=2.6, top=0.97, belly=0.60, belly_nose=0.9, belly_tail=0.9,
                   parts=[("cv_fly", (2.53, 0.16, 3.42), "spin", dict(gear=0.24)), ("cv_stitch", (-3.04, 0.98, 3.30), "crank", dict(r=0.70, by=(0.0, 0.36))), ("cv_lever", (-2.76, 0.24, 5.02), "crank", dict(r=0.70, by=(0.0, 0.42), phase=0.62)),
                          ("cv_bobbin", (0.72, 1.3, 6.06), "top", dict(gear=0.3)), ("cv_tailor", (0.42, 1.20, 2.56), "bob", dict(hz=2.1, damp=0.17, far=0.14, lean=0.8, nod=0.05)),
                          ("cv_flags", (3.40, 0.9, 5.60), "whip", dict(hz=1.0, damp=0.10, len=2.0, dir=0, wind=0.0)), ("cv_brake", (4.02, 0.10, 1.91), "brake")]),
    "watch": dict(body="cv_watch", nose=2.2, tail=-2.2, high=6.0, axles=[(-2.4, 0.1), (2.4, 0.1)], wheels="", track=(0.5,), floats=True, hz=0.55, damp=0.36, cg=0.2, top=1.0,
                  parts=[("cv_wing", (-0.84, 1.28, 3.65), "wag", dict(amp=0.42, hz=1.3, phase=0.08, mid=-0.05)), ("cv_wing", (-0.95, -0.13, 3.24), "wag", dict(amp=0.46, hz=1.3, phase=0.0, mid=0.05)),
                         ("cv_minute", (0, 0.13, 2.97), "spin", dict(gear=0.05, idle=0.25)), ("cv_needle", (0, 0.17, 2.97), "spin", dict(gear=0.004, idle=0.02)),
                         ("cv_chain", (0.14, 0.54, 0.97), "hang", dict(len=2.2, damp=0.8, wind=0.20)), ("cv_chain", (0.14, 0.54, -0.45), "hang", dict(on=4, len=1.4, damp=1.3, wind=0.16)),
                         ("cv_fob", (0.14, 0.54, -1.87), "hang", dict(on=5, len=0.95, damp=1.6, wind=0.10))]),
}
