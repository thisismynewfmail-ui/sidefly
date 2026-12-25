"""World 5, The Clockworks: a factory city inside a broken clock. Gears of board and tin, typewriters, boilers, springs.

What turns is a prop of its own (art/clockworks_x.py) and is hung into these storeys by the district script: the numbers
in PARTS at the end say where. A storey has to look finished without them too, the skyline is photographed that way.
"""
from parts import *

K, K2, K3 = "#a87c40", "#8a6032", "#684526"            # burnt kraft, three goes in the oven
IR, IR2, IR3 = "#4b4955", "#3a3843", "#26242d"          # black iron-coloured card
OX, OX2 = "#a2402a", "#7c2f22"                          # oxide red
BR, BR2 = "#b98c3c", "#8c682c"                          # brass, and brass nobody polished
MANILA, MANILA2 = "#d9bd86", "#c2a468"                  # index card
STL, CU = "#8f95a3", "#a8603a"
OR, LI, CR = "#ff6a12", "#a8ff3a", "#ff2140"            # the tubes: electric orange, lime, crimson
WARM = "#ffb04a"
M = 0.44                                                # tooth size of every small gear: radius = teeth * M / 2


# --- parts of our own ---------------------------------------------------------------------------------------------------
def plank(p, w, d, h=1.5, skin=IR, x=0.0, y=0.0, z=0.0, layers=2, step=12.0, top=None, core=CORE, under=0.0, bare=False):
    """Corrugated board lying down like Piece.slab, with a liner in another colour than its flutes. Front at y, bottom at z.
    under: only so much of its underside can be seen. bare: nothing stands on it, so its top needs no light map."""
    m = p.mark()
    f = min(0.15, h * 0.14)
    n = max(1, round(w / step))
    hi, lo = mix(skin, CORE, 0.30), mix(skin, CORE, 0.10)
    if n > 1:
        p._quad((-w / 2, 0.5, 0), (w, 0, 0), (0, 0, h), shade(CORE, 0.08), PAPER)[p.edge] = 1
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n + (0.05 if i else 0), -w / 2 + w * (i + 1) / n - (0.05 if i < n - 1 else 0)
        e = f * 1.3
        k = FLUTES / ((h - 2 * f) / layers)
        o, rv = p.rng.random(), p.rng.randint(0, 5) * FLUTES
        out = [p.bm.verts.new((u, 0, v)) for u, v in ((x0, 0), (x1, 0), (x1, h), (x0, h))]
        inn = [p.bm.verts.new((u, 0.03, v)) for u, v in ((x0 + e, f), (x1 - e, f), (x1 - e, h - f), (x0 + e, h - f))]
        p._face(inn, core, EDGE, ((o + (x0 + e) * k, rv), (o + (x1 - e) * k, rv), (o + (x1 - e) * k, rv + layers * FLUTES), (o + (x0 + e) * k, rv + layers * FLUTES)))
        for j, c in enumerate((lo, mix(skin, CORE, 0.2), hi, mix(skin, CORE, 0.2))):      # the liner takes its light from the flutes
            q = (j + 1) % 4
            p._paint((p.bm.faces.new((out[j], out[q], inn[q], inn[j])),), c, PAPER, 1.0, "xz", edge=True)
    f = p._quad((-w / 2, 0, h), (w, 0, 0), (0, d, 0), top or mix(skin, CORE, 0.16), CARD, 0.8)
    if bare:
        f[p.edge] = 1
    u = under or d
    p._quad((-w / 2, u, 0), (w, 0, 0), (0, -u, 0), shade(skin, 0.7), CARD)
    k = FLUTES / (h / layers)
    for s in (-1, 1):
        o = (w / 2, 0, 0) if s > 0 else (-w / 2, d, 0)
        p._quad(o, (0, d * s, 0), (0, 0, h), core, EDGE, uv=((0, 0), (d * k, 0), (d * k, layers * FLUTES), (0, layers * FLUTES)))
    return p.group(m).move(x, y, z)


def roof(p, w, d, h, skin=IR, over=0.9, t=LEDGE, y=0.0, x=0.0):
    """The floor of the next storey, seen from its cut edge. h is its top."""
    return plank(p, w + over * 1.6, d + over, t, skin, x, y - over, h - t, under=over + 1.4, bare=True)


def tidy(fn, lim=0.9, lift=0.0):
    """Loose parts smaller than lim take their light from the lamp itself: in the light map they would only cost room.
    lift raises the whole prop, for what stands on rails."""
    def make():
        p = fn()
        seen = set()
        for v in list(p.bm.verts):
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
            if max(max(q.co[i] for q in part) - min(q.co[i] for q in part) for i in range(3)) < lim:
                for f in {f for q in part for f in q.link_faces}:
                    if f[p.edge] == 0:
                        f[p.edge] = 1
        if lift:
            for v in list(p.bm.verts) + list(p.gm.verts):
                v.co.z += lift
        return p
    make.inner = fn
    make.__name__ = fn.__name__
    return make


def behind(p):
    """The front of the thing just added is covered by something else: no light map for it."""
    for f in {f for v in p.last for f in v.link_faces}:
        f.normal_update()
        if f.normal.y < -0.9 and f[p.edge] == 0:
            f[p.edge] = 1
    return p


def roots(p, w, y=0.4, d=7.0, x=0.0, deep=3.6, col=None):
    """The street has valleys: a foundation that goes on below z = 0. Lit live, so it takes nothing from the light map."""
    col = col or IR2
    for o, a, c in (((x - w / 2, y, -deep), (w, 0, 0), col), ((x + w / 2, y, -deep), (0, d, 0), shade(col, 0.8)), ((x - w / 2, y + d, -deep), (0, -d, 0), shade(col, 0.8))):
        p._quad(o, a, (0, 0, deep), c, CARD)[p.edge] = 1
    p._quad((x - w / 2, y - 0.04, -0.62), (w, 0, 0), (0, 0, 0.62), "#2a2730", STRIPE)[p.edge] = 1
    return p


def hands(p, x, z, r, hour, minute, y, color="#241a20"):
    """Two hands for a printed clock face of radius r. Every clock here has its own opinion."""
    for a, l, w in ((hour * 30 + minute * 0.5, 0.56, 0.085), (minute * 6, 0.86, 0.06)):
        k, q = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)))) * r, Vector((math.cos(math.radians(a)), -math.sin(math.radians(a)))) * r * w
        p.poly([(x + v.x, y, z + v.y) for v in (k * -0.2 - q * 0.8, k * -0.2 + q * 0.8, k * l + q * 0.45, k * l - q * 0.45)], color)
        y -= 0.03
    return rivet(p, x, z, r * 0.11, y, BR2)


def rivet(p, x, z, r=0.2, y=0.0, color=BR, n=6):
    """A dome of tin. Takes its light from the lamp alone, so hundreds cost no space in the light map."""
    m = p.mark()
    a0 = 0.3
    a = [p.bm.verts.new((x + math.cos(a0 + math.tau * i / n) * r, y, z + math.sin(a0 + math.tau * i / n) * r)) for i in range(n)]
    b = [p.bm.verts.new((x + math.cos(a0 + math.tau * i / n) * r * 0.62, y - r * 0.55, z + math.sin(a0 + math.tau * i / n) * r * 0.62)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        p._face((a[i], a[j], b[j], b[i]), color, PLASTIC, edge=True)
    p._face(b, shade(color, 1.15), PLASTIC, edge=True)
    return p.group(m)


def rivets(p, a, b, n, r=0.2, y=0.0, color=BR):
    """n rivets from a to b."""
    m = p.mark()
    for i in range(n):
        t = i / max(1, n - 1)
        rivet(p, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, r, y, color)
    return p.group(m)


def bend(pts, r=1.0, n=4):
    """The way of a pipe with its corners rounded."""
    pts = [Vector(q) for q in pts]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = (a - b), (c - b)
        k = min(r, u.length * 0.48, v.length * 0.48)
        p0, p1 = b + u.normalized() * k, b + v.normalized() * k
        out += [p0.lerp(b, i / n).lerp(b.lerp(p1, i / n), i / n) for i in range(n + 1)]
    return out + [pts[-1]]


def pipe(p, pts, r=0.45, color=CU, mat=TIN, k=9, collars=True, turn=None):
    """A pipe with elbows, a collar at every elbow and at both ends."""
    m = p.mark()
    q = bend(pts, turn or r * 2.4, 4)
    p.wire(q, r, color, mat, k=k)
    if collars:
        P = [Vector(v) for v in pts]
        for i in range(len(P)):
            for o in (i - 1, i + 1):
                if 0 <= o < len(P):
                    d = (P[o] - P[i]).normalized()
                    s = (0.12 if i in (0, len(P) - 1) else (turn or r * 2.4) * 0.98)
                    if (P[o] - P[i]).length > s * 2 + 0.6 or i in (0, len(P) - 1):
                        a = P[i] + d * s
                        p.stick(a - d * 0.14, a + d * 0.24, r * 1.34, shade(color, 0.82), k + 1, mat)
    return p.group(m)


def sector(r0, r1, a0, a1, n=5, cx=0.0, cz=0.0, soft=0.0):
    """Outline of a slice of a ring, angles in degrees."""
    out = [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r1, cz + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r1) for i in range(n + 1)]
    k = max(1, n // 2)
    d = soft
    inn = [(cx + math.cos(math.radians(a1 - d - (a1 - a0 - 2 * d) * i / k)) * r0, cz + math.sin(math.radians(a1 - d - (a1 - a0 - 2 * d) * i / k)) * r0) for i in range(k + 1)]
    return out + inn


def cog_out(teeth, m=M, a0=0.0, cx=0.0, cz=0.0):
    """Outline of a gear that really meshes with every other one of the same tooth size m."""
    R = teeth * m / 2
    return cog(R + 0.95 * m, teeth, 2.1 * m, cx, cz, a0)


def gear(p, x, z, teeth, color=K, m=M, y=0.0, t=1.0, mat=CARD, a0=0.0, arms=5, hub=0.30, rim=0.70, cap_=BR, bolt=True, bevel=None, side_mat=None, turn=0.0):
    """A wheel with windows, a hub and a bolt. arms = 0: a solid disc."""
    g = p.mark()
    R = teeth * m / 2
    holes = []
    if arms:
        w = 360 / arms
        g_ = 15 if arms >= 5 else 18
        holes = [sector(R * hub * 1.25, R * rim, turn + w * i + g_, turn + w * (i + 1) - g_, 3, x, z, 4) for i in range(arms)]
    p.sheet(cog_out(teeth, m, a0, x, z), color, t=t, mat=mat, holes=holes, bevel=bevel if bevel is not None else min(0.12, m * 0.22), side_mat=side_mat).move(0, y, 0)
    p.sheet(circle(R * hub, 14, x, z), shade(color, 0.80) if mat == CARD else shade(color, 1.12), t=t * 0.35, mat=mat, bevel=0.07).move(0, y - t * 0.35, 0)
    if bolt:
        nut(p, x, z, R * hub * 0.46, y - t * 0.35, cap_)
    return p.group(g)


def shape(p, x, z, teeth, color, m=M, y=0.0, arms=4):
    """A wheel against the light: only its outline counts."""
    R = teeth * m / 2
    w = 360 / arms
    return p.sheet(cog_out(teeth, m, 0.0, x, z), color, t=0, mat=PAPER, holes=[sector(R * 0.4, R * 0.7, w * i + 18, w * (i + 1) - 18, 2, x, z) for i in range(arms)]).move(0, y, 0)


def porthole(p, x, z, r, glow=WARM, y=0.0, rim=BR, n=18, t=0.45, w=0.30, mat=TIN, bolts=0):
    """A round window: one room behind the glass, a turned ring around it."""
    g = p.mark()
    k = p.rng.randint(0, 60)
    p.sheet(circle(r * 1.02, n, x, z), glow, t=0, mat=WINDOW).move(0, y - 0.03, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = (k + 0.5 + (l.vert.co.x - x) / (2.1 * r), 0.5 + (l.vert.co.z - z) / (2.1 * r))
    p.sheet(circle(r + w, n, x, z), rim, t=t, holes=[circle(r, n, x, z)], mat=mat, bevel=min(0.12, w * 0.35)).move(0, y - t, 0)
    for i in range(bolts):
        a = math.tau * (i + 0.5) / bolts
        rivet(p, x + math.cos(a) * (r + w * 0.55), z + math.sin(a) * (r + w * 0.55), w * 0.26, y - t, shade(rim, 0.7))
    return p.group(g)


def ruler(p, a, b, w=1.1, color="#e3b04a", y=0.0, t=0.28, step=0.5, long=5):
    """A yellow wooden ruler from a to b, ticks on its upper edge."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    g = p.mark()
    p.sheet(rect(l, w, 0, -w / 2), color, t=t, mat=WOOD, bevel=0.06)
    n = int(l / step)
    for i in range(1, n):
        h = w * (0.52 if i % long == 0 else 0.28)
        p._quad((-l / 2 + i * step - 0.035, -0.02, w / 2 - h - 0.05), (0.07, 0, 0), (0, 0, h), INK, PAPER)
    p.group(g)
    p.turn(-math.degrees(math.atan2(b.y - a.y, b.x - a.x)), "Y")
    c = (a + b) / 2
    return p.move(c.x, y, c.y)


def spring(p, R, h, turns, r=0.4, color=STL, y=0.0, z=0.0, x=0.0, k=7, per=15, squash=1.0, a0=-90.0):
    """A coil standing up."""
    n = int(turns * per)
    pts = [(x + math.cos(math.radians(a0) + math.tau * i / per) * R, y + math.sin(math.radians(a0) + math.tau * i / per) * R * squash, z + h * i / n) for i in range(n + 1)]
    return p.wire(pts, r, color, TIN, k=k)


def bulb_glass(p, x, z, r, glass="#5a2c12", fire=OR, y=0.0, s=1.0, up=True, on=1.0, phase=None, sock=BR):
    """A light bulb as big as a room: dark glass, a glowing thread in it, a screw cap. Stands on its cap at z, or hangs from it."""
    g = p.mark()
    prof = [(0.30, 0.0), (0.33, 0.28), (0.62, 0.72), (0.93, 1.25), (1.0, 1.72), (0.86, 2.22), (0.50, 2.58), (0.0, 2.72)]
    n = 14
    c = lin(glass)
    prev = None
    for rr, zz in prof:
        ring = [p.bm.verts.new((math.cos(math.tau * i / n) * rr * r, math.sin(math.tau * i / n) * rr * r, zz * r)) for i in range(n)] if rr > 0 else [p.bm.verts.new((0, 0, zz * r))]
        if prev:
            for i in range(n):
                j = (i + 1) % n
                f = p.bm.faces.new((prev[i], prev[j], ring[j], ring[i]) if len(ring) > 1 else (prev[i], prev[j], ring[0]))
                f.smooth = True
                f[p.edge] = 1
                for l in f.loops:
                    l[p.col] = (c[0], c[1], c[2], GLASS / 32.0)
        prev = ring
    for i in range(3):
        p.tube(0.36 * r, 0.17 * r, sock, 10, mat=TIN, open_=False).move(0, 0, (-0.62 + i * 0.21) * r)
    p.tube(0.30 * r, 0.64 * r, shade(sock, 0.6), 10, mat=TIN, open_=True).move(0, 0, -0.64 * r)
    if on > 0:
        q = [(-0.42, 1.30), (-0.34, 1.86), (-0.17, 1.55), (0.0, 1.92), (0.17, 1.55), (0.34, 1.86), (0.42, 1.30)]
        m_ = p.mark()
        p.neon([(a * r, b * r) for a, b in q], fire, r=0.055 * r, y=-1.02 * r, glow=9.0)
        p.halo(0, 1.62 * r, 1.75 * r, fire, -1.04 * r, 18, 0.62 * on)
        if phase is not None:
            p.group(m_)
            for vs, lay in ((p.last, p.aux), (p.glast, p.gaux)):
                for f in {f for v in vs for f in v.link_faces}:
                    for l in f.loops:
                        l[lay].uv = (2.0 + phase, 0.5)
        for s_ in (-1, 1):
            p.stick((s_ * 0.16 * r, -0.5 * r, 0.55 * r), (s_ * 0.40 * r, -0.97 * r, 1.30 * r), 0.03 * r, STL, 4, TIN)
    p.group(g)
    if not up:
        p.turn(180, "Y")
    return p.move(x, y, z)


def union(circles, c, n=30):
    """Outline around overlapping circles, seen from c."""
    pts = []
    for i, (x, z, r) in enumerate(circles):
        for k in range(n):
            a = math.tau * k / n
            q = (x + math.cos(a) * r, z + math.sin(a) * r)
            if all((q[0] - u) ** 2 + (q[1] - v) ** 2 > (w * 1.01) ** 2 for j, (u, v, w) in enumerate(circles) if j != i):
                pts.append(q)
    pts.sort(key=lambda q: math.atan2(q[1] - c[1], q[0] - c[0]))
    return pts


def puff(p, x, z, s, color, y=0.0, turn=0.0, t=0.3, line=True):
    """One cloud of cut paper with a lighter line inside its edge."""
    c = [(-1.25, -0.25, 0.95), (-0.55, 0.65, 1.0), (0.65, 0.75, 0.95), (1.35, -0.1, 0.9), (0.35, -0.75, 1.0), (-0.6, -0.8, 0.85), (0.0, 0.0, 1.2)]
    k, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    c = [(x + (u * k - v * q) * s, z + (u * q + v * k) * s, r * s) for u, v, r in c]
    o = union(c, (x, z), 13)
    p.sheet(o, color, t=t, mat=PAPER, bevel=0.10 * min(1.0, s)).move(0, y, 0)
    if line:
        m = p.mark()
        p.band(offset(o, -0.30 * s), 0.09 * s, shade(color, 1.45), y=y - 0.03)
        p.group(m)
    return p


def smoke(p, x, z, s=1.0, y=0.0, cols=("#8d7794", "#a48a9c", "#c3a7a2"), lean=0.35, puffs=3):
    """Paper smoke: cloud after cloud, one behind the other, blown to the right."""
    g = p.mark()
    for i in range(puffs):
        k = (0.62, 1.05, 1.5)[i]
        puff(p, x + (0.0, 1.5, 4.0)[i] * s, z + (0.3, 2.9, 6.3)[i] * s, k * s, cols[i % len(cols)], y + i * 0.5, turn=i * 47 + 10, line=i > 0)
    return p.group(g)


def letter(p, s, x, z, h, color=INK, y=-0.05, font="SpecialElite-Regular", t=0.0):
    """One character lying flat on a face, cheap."""
    p.text(s, h / 0.72, color, t, font, x, y, z - h * 0.5, res=1)
    return p


def disc(p, x, z, r, y=0.0, t=0.3, color=BR, mat=TIN, n=16, bevel=0.0, hole=0.0, side=None):
    """A round plate; its front is at y - t."""
    return p.sheet(circle(r, n, x, z), color, t=t, mat=mat, bevel=bevel, side_mat=side, holes=[circle(hole, n, x, z)] if hole else ()).move(0, y - t, 0)


def nut(p, x, z, r=0.4, y=0.0, color=STL, washer=None):
    """A hexagon head on a washer, for a third of the price of Piece.bolt."""
    m = p.mark()
    p.sheet(circle(r * 1.6, 10, x, z), washer or shade(color, 0.6), t=r * 0.25, mat=TIN, bevel=0).move(0, y - r * 0.25, 0)
    p.sheet(circle(r, 6, x, z, a0=p.rng.uniform(0, 1)), color, t=r * 0.6, mat=TIN, bevel=r * 0.18).move(0, y - r * 0.85, 0)
    return p.group(m)


def pulse(p, faces_of, phase):
    """Give the glowing faces just added a beat of their own."""
    for f in {f for v in faces_of.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (phase, 0.5)
    return p


def lathe(p, prof, n=14, color=BR, mat=TIN, axis="Z", smooth_=True, front=True, edge=False):
    """A turned thing: prof is a list of (radius, height) from the bottom up. front keeps the half the audience can see."""
    m = p.mark()
    fs = []
    prev = None
    for r, h in prof:
        if r > 1e-4:
            ring = [p.bm.verts.new((math.cos(math.tau * (i + 0.5) / n) * r, math.sin(math.tau * (i + 0.5) / n) * r, h)) for i in range(n)]
        else:
            ring = [p.bm.verts.new((0, 0, h))]
        if prev:
            for i in range(n):
                j = (i + 1) % n
                if len(prev) == 1:
                    vs = (prev[0], ring[j], ring[i])
                elif len(ring) == 1:
                    vs = (prev[i], prev[j], ring[0])
                else:
                    vs = (prev[i], prev[j], ring[j], ring[i])
                f = p.bm.faces.new(vs)
                f.smooth = smooth_
                fs.append(f)
        prev = ring
    p._paint(fs, color, mat, 1.0, edge=edge)
    p.group(m)
    if axis == "Y":
        p.turn(90, "X")
    elif axis == "X":
        p.turn(90, "Y")
    return p


def strap(p, x, z0, z1, y=0.0, w=0.9, color=STL, n=0):
    """A flat steel band up a wall, riveted."""
    p.sheet(rect(w, z1 - z0, x, z0), color, t=0.12, mat=TIN, bevel=0.03).move(0, y - 0.12, 0)
    n = n or max(2, int((z1 - z0) / 2.2))
    return rivets(p, (x, z0 + 0.5), (x, z1 - 0.5), n, w * 0.20, y - 0.12, shade(color, 0.7))


def words(p, body, size, color, x=0.0, y=0.0, z=0.0, font="SairaStencilOne-Regular", mat=PAPER, res=0, lim=20):
    """Flat letters with only as many corners as one can see. lim: how sharp a corner has to be to stay, in degrees."""
    m = p.mark()
    p.text(body, size, color, 0, font, x, y, z, res=res, mat=mat)
    p._paint(({f for v in p.last for f in v.link_faces}), color, mat)          # one side is enough
    for f in [f for f in {f for v in p.last for f in v.link_faces} if f.normal.y > 0.5]:
        p.bm.faces.remove(f)
    bmesh.ops.dissolve_limit(p.bm, angle_limit=math.radians(lim), use_dissolve_boundaries=False, verts=p.last, edges=list({e for v in p.last for e in v.link_edges}))
    return p.group(m)


def sign(p, body, size, color, x=0.0, y=0.0, z=0.0, font="SairaStencilOne-Regular", glow=1.0, t=0.0, rim=None, res=0, lim=20):
    """A word of light with one soft glow behind the whole of it. rim: colour of an edge that beats with the music."""
    m = p.mark()
    if t:
        p.text(body, size, color, t, font, x, y, z, res=0, mat=NEON)
    else:
        words(p, body, size, color, x, y, z, font, NEON, res, lim)
    ph = p.rng.random()
    xs = [v.co.x for v in p.last]
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (ph, 0.5)
        if rim:
            o = [(v.co.x, v.co.z) for v in f.verts]
            q = offset(o, size * 0.03)
            for i in range(len(o)):
                pulse(p, p.poly([(c[0], y, c[1]) for c in (o[i - 1], q[i - 1], q[i], o[i])], rim, PULSE), ph)
    if glow:
        a, b = Vector((min(xs) + size * 0.2, y - 0.1, z + size * 0.36)), Vector((max(xs) - size * 0.2, y - 0.1, z + size * 0.36))
        d = (b - a).normalized()
        p._glow([a, b], [d, d], [v * 0.85 for v in lin(color)], size * 1.05 * glow, False, ph, (b - a).length)
    return p.group(m)


def cylinder_y(p, r, l, color, n=12, mat=TIN, x=0.0, y=0.0, z=0.0, lid=True):
    """A drum pointing at the audience, front at y."""
    m = p.mark()
    if lid:
        p.sheet(circle(r, n, x, z), color, t=0, mat=mat).move(0, y, 0)
    p.tube(r, l, shade(color, 0.85), n, mat=mat, open_=True, axis="Y").move(x, y + l, z)
    return p.group(m)


# --- storeys --------------------------------------------------------------------------------------------------------------
GB = ((-3.7, 6.35, 18), (2.42, 8.82, 12), (5.21, 4.34, 12))       # the wheels of the gearbox: x, z, teeth


def cw_gearbox():
    """A gearbox with its lid cut open: bridges and rubies like in a watch, three wheels turning in the dark."""
    p = Piece(11)
    w, h = 21, 15
    top = h - LEDGE
    R = lambda n: n * M / 2
    blob = union([(GB[0][0], GB[0][1], 5.15), (GB[1][0], GB[1][1], 3.85), (GB[2][0], GB[2][1], 3.65), (1.0, 4.7, 3.2), (-0.6, 9.4, 2.4)], (0.6, 6.9), 22)
    p.sheet(rect(w, top), IR, t=1.0, holes=[blob], bevel=0.14)
    p.sheet(rect(w - 0.6, top), K2, t=0.7, holes=[offset(blob, -0.42)], bevel=0.0).move(0, 1.15, 0)
    p.box(w - 1.2, 1.0, top, "#2a1a1c").move(0, 6.6, 0)
    for s in (-1, 1):
        p.box(0.7, 6.0, top, IR2).move(s * (w / 2 - 0.4), 4.0, 0)
    gear(p, 1.2, 7.2, 22, shade(OX, 0.6), m=0.56, y=5.0, t=0.6, arms=6, bolt=False, bevel=0.0)      # ghosts at the back
    p.neon(offset(blob, 0.42), OR, r=0.15, y=-0.34, closed=True, glow=6)
    clips(p, [(-9.1, 6.6), (9.05, 4.2)], y=-0.2)
    # the bridges, brass, blued screws, a ruby each
    for (x, z, n), foot, bow in ((GB[0], (-9.3, 1.3), 0.9), (GB[1], (9.2, 12.2), -0.8), (GB[2], (9.7, 1.0), 0.0)):
        a, b = Vector(foot), Vector((x, z))
        d = (b - a).normalized()
        q = Vector((-d.y, d.x))
        mid = (a + b) / 2 + q * bow
        o = [a + q * 0.95 - d * 0.7, mid + q * 0.52] + [b + (d * math.cos(t) + q * math.sin(t)) * 1.15 for t in (2.2, 1.1, 0.0, -1.1, -2.2)] + [mid - q * 0.52, a - q * 0.95 - d * 0.7]
        p.sheet(smooth([(v.x, v.y) for v in o][::-1], 1), BR, t=0.34, mat=TIN, bevel=0.10).move(0, -0.34, 0)
        p.sheet(circle(0.62, 12, x, z), shade(BR, 1.25), t=0.14, mat=TIN, bevel=0.0).move(0, -0.48, 0)
        p.ball(0.36, "#c4122e", 8, 4, GLASS, z1=0.5).turn(90, "X").move(x, -0.46, z)
        nut(p, a.x + d.x * 0.35, a.y + d.y * 0.35, 0.36, -0.34, "#4a5a8c", BR2)
    for x, z in ((-9.9, 12.8), (9.9, 12.9), (-9.9, 4.0), (9.9, 7.4)):
        rivet(p, x, z, 0.26, 0, STL)
    p.digits(4, -8.7, 11.0, 1.9, -0.03, IR)
    p.printed("mind_gears", -6.7, 12.5, 1.25, -0.03, 2, IR)
    roof(p, w, 8, h, K)
    return p


KEYS = ("TICKTOCK", "HURRY UP", "TOO LATE")


def cw_typer():
    """The front of a typewriter: round keys for windows, a basket of type bars, the roller sticking out on both sides."""
    p = Piece(12)
    w, h, d = 21, 15.5, 8.5
    top = h - LEDGE
    # body: a red sheet with the basket cut out of it
    basket = [(math.cos(math.radians(a)) * 5.1, 5.9 + math.sin(math.radians(a)) * 4.1) for a in range(0, 181, 15)]
    p.sheet([(-w / 2, 0), (w / 2, 0), (w / 2, 9.6), (w / 2 - 1.2, 10.9), (-w / 2 + 1.2, 10.9), (-w / 2, 9.6)], OX, t=0.9, holes=[basket], bevel=0.13)
    p.box(w - 1.2, 1.0, 14.0, "#221a20").move(0, 5.6, 0)
    for s in (-1, 1):
        p.box(0.8, 6.0, 10.5, OX2).move(s * (w / 2 - 0.45), 3.6, 0)
        p.box(0.9, 5.0, top - 10.4, IR2).move(s * (w / 2 - 1.4), 3.2, 10.4)
    # type bars, a peacock's tail of tin
    p.sheet(sector(3.2, 4.15, 8, 172, 9, 0, 5.9), K3, t=0.4, bevel=0.0).move(0, 3.2, 0)
    for i in range(13):
        a = math.radians(14 + i * 152 / 12)
        k = Vector((math.cos(a), math.sin(a) * 0.86))
        q = Vector((-k.y, k.x))
        c0, c1 = Vector((0, 5.9)) + k * 1.3, Vector((0, 5.9)) + k * 4.1
        o = [c0 - q * 0.07, c1 - q * 0.10, c1 + q * 0.10, c0 + q * 0.07]
        p.sheet([(v.x, v.y) for v in o], STL, t=0.0, mat=TIN).move(0, 1.5 + 0.02 * i, 0)
        p.sheet(shift(rect(0.55, 0.62, 0, -0.31), c1.x, c1.y, 1, math.degrees(a) - 90), shade(STL, 1.2), t=0.3, mat=TIN, bevel=0.0).move(0, 1.2, 0)
    disc(p, 0, 5.9, 1.45, 1.1, 0.5, IR2, CARD, 14)
    p.neon([(math.cos(math.radians(a)) * 5.45, 5.95 + math.sin(math.radians(a)) * 4.45) for a in range(4, 177, 14)], OR, r=0.15, y=-0.24, glow=6)
    # ribbon spools
    for s in (-1, 1):
        disc(p, s * 8.0, 8.35, 1.85, 0, 0.5, IR3, CARD, 16, 0.1)
        disc(p, s * 8.0, 8.35, 1.25, -0.5, 0.18, "#c4203a", PAPER, 14)
        gear(p, s * 8.0, 8.35, 8, STL, m=0.18, y=-0.8, t=0.12, arms=0, bolt=False, bevel=0.0, mat=TIN)
        p.sheet([(s * 6.5, 9.35), (s * 2.9, 9.92), (s * 2.9, 9.62), (s * 6.6, 8.95)], "#c4203a", t=0, mat=PAPER).move(0, -0.42, 0)
    # the roller with its paper
    p.sheet(rect(13.0, 3.2, 0, 10.9), MANILA, t=0.0, mat=PAPER).move(0, 1.6, 0)
    r = p.rng
    for k, z in enumerate((13.45, 12.95)):
        x = -5.6
        while x < 5.0:
            l = r.uniform(0.5, 1.7)
            p.panel(l, 0.17, PAPER, "#3a3040", x + l / 2, 1.57, z)
            x += l + 0.35
    p.tube(1.05, 22.6, "#24222b", 12, mat=PLASTIC, open_=True, axis="X").move(-11.3, 0.8, 11.6)
    p.tube(1.10, 0.25, OR, 12, mat=PAPER, open_=True, axis="X").move(-6.9, 0.8, 11.6)
    p.tube(1.10, 0.25, OR, 12, mat=PAPER, open_=True, axis="X").move(6.65, 0.8, 11.6)
    for s in (-1, 1):
        lathe(p, [(0.5, 0), (1.35, 0.1), (1.5, 0.35), (1.5, 1.2), (1.25, 1.5), (0.0, 1.55)], 12, BR, TIN, "X", smooth_=False)
        if s < 0:
            p.turn(180, "Z")
        p.move(s * 11.2, 0.8, 11.6)
    p.stick((-9.0, -0.75, 12.95), (9.0, -0.75, 12.95), 0.12, STL, 6, TIN)
    for x in (-3.6, 3.6):
        p.tube(0.34, 0.9, "#24222b", 8, mat=PLASTIC, open_=True, axis="X").move(x - 0.45, -0.75, 12.95)
    # three steps of keys
    lit = {(0, 1), (0, 5), (1, 0), (1, 3), (1, 7), (2, 1), (2, 2), (2, 5)}
    for row in range(3):
        z0, y0 = 4.20 - row * 1.71, -0.35 - row * 0.95
        p.box(18.6 - row * 0.2, 1.0, 0.75, IR2, top=IR).move(0, y0 + 0.45, z0 - 0.75)
        for i, ch in enumerate(KEYS[row]):
            if ch == " ":
                continue
            x, z = (i - 3.5) * 2.28 + (row - 1) * 0.36, z0 + 0.62
            on = (row, i) in lit
            disc(p, x, z, 0.95, y0, 0.45, STL if not on else BR, TIN, 12)
            p.sheet(circle(0.76, 12, x, z), (WARM if (i + row) % 3 else OR) if on else "#1d1b22", t=0, mat=PULSE if on else PAPER).move(0, y0 - 0.48, 0)
            if on:
                pulse(p, p, r.random())
            words(p, ch, 1.25, "#1b1016" if on else "#e8dcc0", x, y0 - 0.51, z - 0.44, "RubikMonoOne-Regular")
    p.sheet(rrect(9.0, 0.5, 0.25, 0, 0.02, 2), K, t=0.6, mat=WOOD, bevel=0.1).move(0, -2.9, 0)
    roof(p, w, d, h, K2, over=1.0)
    return p


def cw_boiler():
    """A boiler lying on its back, riveted, hot. The town below can be seen between its feet."""
    p = Piece(13)
    w, h = 22, 14
    cz, r = 6.75, 4.55
    prof = [(1.6, -10.4), (3.3, -9.9), (4.25, -8.9), (r, -7.6), (r, 7.6), (4.25, 8.9), (3.3, 9.9), (1.6, 10.4)]
    lathe(p, prof, 18, OX, CARD, "X").move(0, r + 0.1, cz)
    disc(p, 0, 0, 1.6, 0, 0.1, OX2, TIN, 10)
    p.turn(-90, "Z").move(-10.4, r + 0.1, cz)
    for x in (-7.3, -2.95, 2.95, 7.3):
        p.tube(r + 0.13, 0.85, BR2 if abs(x) < 5 else IR2, 18, mat=TIN, open_=True, axis="X").move(x - 0.42, r + 0.1, cz)
        for a in (-62, -38, -14, 10, 34, 58):
            m = p.mark()
            for s in (-0.24, 0.24):
                rivet(p, x + s, 0, 0.13, -(r + 0.13), BR if abs(x) > 5 else "#e2b45c", n=5)
            p.group(m).turn(-a, "X").move(0, r + 0.1, cz)
    # furnace door
    disc(p, 0, cz, 2.55, 0.12, 0.35, IR2, CARD, 20, 0.08)
    disc(p, 0, cz, 2.05, -0.23, 0.25, IR, TIN, 18, 0.08)
    for i, (z, l) in enumerate(((0.95, 2.3), (0.32, 3.1), (-0.32, 3.1), (-0.95, 2.3))):
        p.sheet(rrect(l, 0.34, 0.16, 0, cz + z - 0.17, 2), OR, t=0, mat=PULSE).move(0, -0.50, 0)
        pulse(p, p, 0.05 + i * 0.02)
    p.halo(0, cz, 4.6, OR, -0.62, 20, 0.55)
    for s in (-1, 1):
        p.box(0.9, 0.4, 0.45, BR, mat=TIN, bottom=True).move(-2.35, -0.3, cz + s * 1.1 - 0.22)
    p.stick((1.6, -0.75, cz - 0.7), (2.9, -0.9, cz + 0.6), 0.14, STL, 6, TIN)
    p.ball(0.3, CR, 8, 4, PLASTIC).move(2.95, -0.92, cz + 0.65)
    # portholes, a gauge, a plate
    for x, g in ((-5.1, WARM), (5.1, "#ff9a3a")):
        porthole(p, x, cz + 0.35, 1.0, g, 0.02, BR, 14, 0.4, 0.34)
    p.printed("gauge", 5.15, cz - 2.3, 1.7, 0.42, 0, OX)
    p.digits(207, -5.1, cz - 2.2, 1.1, 0.42, OX)
    # feet and saddles, cut to its belly
    for x in (-5.4, 5.4):
        a0 = [(math.cos(math.radians(a)) * (r + 0.1), cz + math.sin(math.radians(a)) * (r + 0.1)) for a in (-152, -132, -112, -90, -68, -48, -28)]
        for y, c in ((1.0, IR), (6.0, IR3)):
            p.sheet(rect(3.6, 4.0, x, 0), c, t=0.8, bevel=0.1 if y < 2 else 0).move(0, y, 0)
        p.box(4.6, 7.2, 0.7, K2).move(x, 3.9, 0)
        p.box(3.4, 6.4, 1.6, IR2).move(x, 4.4, h - LEDGE - 1.6)
        nut(p, x - 1.2, 1.5, 0.3, 1.0)
        nut(p, x + 1.2, 1.5, 0.3, 1.0)
    p.neon([(-3.4, 1.55), (3.4, 1.55)], CR, r=0.15, y=1.6, glow=8)
    p.box(6.8, 1.0, 0.6, IR3).move(0, 2.4, 1.0)
    # pipes
    pipe(p, [(-9.3, 1.2, 3.2), (-9.3, -0.1, 3.2), (-9.3, -0.1, 11.0), (-9.3, 2.2, 11.0)], 0.42, CU, k=8, turn=0.9)
    pipe(p, [(9.6, 2.4, 0.0), (9.6, 0.2, 0.0), (9.6, 0.2, 9.6), (9.6, 3.2, 9.6)], 0.34, STL, k=7, turn=0.9)
    roof(p, w, 8.4, h, K)
    return p


GA = (0.0, 7.55)                       # middle of the gauge


def cw_gauge():
    """A pressure gauge as big as a rose window. Somebody wrote on it what the numbers mean."""
    p = Piece(14)
    w, h, d = 18, 16.5, 8.5
    top = h - LEDGE
    cx, cz = GA
    boards(p, w, top, K2, 2, back=d - 0.7, patches=1)
    for x, z, a in ((-w / 2, 0, 0), (w / 2, 0, 90), (w / 2, top, 180), (-w / 2, top, 270)):
        p.sheet(shift([(0, 0), (4.6, 0), (0, 4.6)], x, z, 1, a), IR, t=0.22, mat=CARD, bevel=0.07).move(0, -0.22, 0)
        for u, v in ((0.65, 0.65), (3.1, 0.55), (0.55, 3.1)):
            q = shift([(u, v)], x, z, 1, a)[0]
            rivet(p, q[0], q[1], 0.2, -0.22, BR)
    # the case, the face, the scale
    disc(p, cx, cz, 7.05, 0, 0.9, BR, TIN, 30, 0.16, hole=6.05)
    disc(p, cx, cz, 6.4, -0.10, 0.0, "#cfb380", PAPER, 30)
    p.neon(circle(5.72, 30, cx, cz), LI, r=0.13, y=-0.42, closed=True, glow=6)
    n = 28
    for i in range(n + 1):
        a = math.radians(225 - 270 * i / n)
        big = i % 4 == 0
        r0, r1, t = (4.25 if big else 4.65), 5.2, (0.13 if big else 0.07)
        k = Vector((math.cos(a), math.sin(a)))
        q = Vector((-k.y, k.x)) * t
        o = [k * r0 - q, k * r1 - q, k * r1 + q, k * r0 + q]
        p.poly([(cx + v.x, -0.13, cz + v.y) for v in o], "#2a2026" if i < 21 else "#b01c24")
    for i in range(7):
        a = math.radians(225 - 270 * i * 4 / n)
        p.digits(i, cx + math.cos(a) * 3.55, cz + math.sin(a) * 3.55, 0.95, -0.13, "#cfb380")
    p.band([(cx + math.cos(math.radians(a)) * 4.0, cz + math.sin(math.radians(a)) * 4.0) for a in range(22, -46, -11)], 0.28, "#c02028", y=-0.13, closed=False)
    p.neon([(cx + math.cos(math.radians(a)) * 4.98, cz + math.sin(math.radians(a)) * 4.98) for a in range(20, -46, -13)], CR, r=0.12, y=-0.32, glow=7)
    words(p, "BOOM", 1.25, "#b01c24", cx + 1.55, -0.14, cz - 3.2)
    p.printed("scribble", cx, cz + 1.95, 0.9, -0.13, 0, "#cfb380")
    disc(p, cx, cz, 0.75, -0.13, 0.35, IR2, TIN, 14)
    # what it hangs on
    pipe(p, [(-w / 2 - 0.9, 1.2, 0.0), (-w / 2 - 0.9, 1.2, 6.2), (-w / 2 + 1.6, 1.2, 6.2)], 0.42, CU, k=8, turn=0.9)
    m = p.mark()
    gear(p, 0, 0, 12, CR, m=0.24, t=0.25, arms=4, hub=0.28, rim=0.72, bolt=True, bevel=0.05, mat=PLASTIC)
    p.group(m).move(w / 2 - 2.0, -1.2, 1.75)
    p.stick((w / 2 - 2.0, 0.2, 1.75), (w / 2 - 2.0, -1.0, 1.75), 0.22, STL, 6, TIN)
    roof(p, w, d, h, K, over=1.0)
    return p


def cw_spring():
    """One coil spring holds up everything above it. Somebody hung a cabin in it, for the rocking."""
    p = Piece(15)
    w, h = 20, 14.5
    top = h - LEDGE
    plank(p, w, 8.6, 1.1, IR, 0, -0.4, 0, 1)
    disc_y = 3.9
    p.tube(7.2, 0.5, IR2, 20, mat=TIN).move(0, disc_y, 1.1)
    p.tube(7.2, 0.5, IR2, 20, mat=TIN).move(0, disc_y, top - 0.5)
    spring(p, 6.1, top - 2.9, 3.0, 0.72, "#a9adb8", disc_y, 1.45 + 0.7, k=7, per=16, a0=-90)
    for s in (-1, 1):                                             # shock absorbers
        x = s * 8.9
        p.tube(0.78, 6.0, IR2, 9, mat=TIN).move(x, 1.8, 1.1)
        p.tube(0.98, 0.55, BR, 9, mat=TIN).move(x, 1.8, 6.6)
        p.tube(0.42, top - 6.6, STL, 8, mat=TIN, open_=True).move(x, 1.8, 6.9)
        p.neon([(x + math.cos(math.radians(a)) * 0.95, 1.8 + math.sin(math.radians(a)) * 0.95, 3.0) for a in range(190, 351, 32)], CR, r=0.11, glow=7)
    # the cabin
    m = p.mark()
    p.box(5.0, 4.0, 3.9, K2).move(0, 2.0, 0)
    boards(p, 5.0, 3.9, K, 1, back=0, patches=1, t=0.35)
    window(p, -0.75, 1.15, 1.9, 1.7, WARM, MANILA, n=1, sill=False)
    p.sheet(rrect(1.05, 2.7, 0.3, 1.6, 0.15, 2), OX, t=0.2, bevel=0.06).move(0, -0.2, 0)
    p.ball(0.12, BR, 6, 3, TIN).move(1.3, -0.24, 1.4)
    p.poly([(-3.0, -0.9, 3.7), (3.0, -0.9, 3.7), (2.3, 2.0, 5.0), (-2.3, 2.0, 5.0)], OX, CARD)
    p.poly([(-3.0, -0.9, 3.7), (3.0, -0.9, 3.7), (3.0, -0.9, 3.45), (-3.0, -0.9, 3.45)][::-1], mix(OX, CORE, 0.4), PAPER)
    for s in (-1, 1):
        p.poly([(s * 3.0, -0.9, 3.7), (s * 2.3, 2.0, 5.0), (s * 2.6, 4.2, 3.7)], shade(OX, 0.7), CARD, both=True)
    plank(p, 6.0, 4.6, 0.45, IR, 0, -0.5, -0.45, 1, step=20)
    p.group(m).move(0, 1.9, 4.3)
    for s in (-1, 1):
        p.stick((s * 1.7, 3.4, 9.2), (s * 0.6, 3.4, top - 0.5), 0.09, STL, 4, TIN)
    p.neon([(-2.8, 1.2, 3.75), (2.8, 1.2, 3.75)], LI, r=0.13, glow=7)
    roof(p, w, 8.4, h, K)
    return p


def fuse(p, x, z, l, r=0.95, y=0.0, live=True, color=OR, ph=0.3):
    """A glass fuse standing in its clips."""
    m = p.mark()
    lathe(p, [(r * 0.90, 0.9), (r * 0.90, l - 0.9)], 12, "#4a2a1c" if live else "#1c1719", GLASS, edge=True)
    for z0 in (0, l - 1.15):
        lathe(p, [(r * 0.9, 0), (r * 1.02, 0.12), (r * 1.02, 1.03), (r * 0.9, 1.15)], 12, BR, TIN).move(0, 0, z0)
    for z0 in (0.18, l - 0.92):
        p.sheet(sector(r * 1.02, r * 1.30, 180, 360, 6), STL, t=0.7, mat=TIN, bevel=0.0).turn(90, "X").move(0, 0, z0 + 0.35)
    if live:
        k = 7
        q = [((0.30 if i % 2 else -0.30) * r * (0 if i in (0, k) else 1), 1.15 + (l - 2.3) * i / k) for i in range(k + 1)]
        p.neon(q, color, r=0.10, y=-r * 0.94, glow=9)
    else:
        for a, b in (((0, 1.1), (0.25, 2.3)), ((0, l - 1.1), (-0.3, l - 2.0))):
            p.stick((a[0], -r * 0.92, a[1]), (b[0], -r * 0.92, b[1]), 0.06, STL, 4, TIN)
        p.sheet(scallop(0.62, 7, 0.25, 3, 0.05, l * 0.5), "#0c090b", t=0, mat=PAPER).move(0, -r * 0.93, 0)
    return p.group(m).move(x, y, z)


def cw_fuse():
    """The fuse box. One of them has gone, but which street it was nobody remembers."""
    p = Piece(16)
    w, h, d = 21, 14.5, 8.0
    top = h - LEDGE
    bx, bw = -2.9, 15.2
    hole = rrect(12.9, 9.1, 0.7, bx, 2.75, 3)
    p.box(bw - 0.4, 1.0, top, IR3).move(bx, 5.5, 0)
    p.sheet(rect(bw, top, bx, 0), IR, t=1.1, holes=[hole], bevel=0.16)
    p.sheet(rect(13.4, 9.6, bx, 2.5), OX2, t=0, mat=CARD).move(0, 2.3, 0)
    for s in (-1, 1):
        p.box(0.5, 6.0, top, IR2).move(bx + s * (bw / 2 - 0.25), 4.0, 0)
    for z in (3.05, 9.9):
        p.box(12.8, 0.5, 1.5, IR2).move(bx, 2.0, z)
    for i in range(5):
        x = bx + (i - 2) * 2.52
        fuse(p, x, 3.3, 7.9, 0.86, 0.9, live=i != 3, color=(OR, OR, LI, OR, CR)[i])
        p.sheet(rrect(1.5, 0.72, 0.1, x, 1.35, 1), MANILA, t=0.08, mat=PAPER, bevel=0.0).move(0, -0.08, 0)
        p.digits(11 + i * 7, x, 1.71, 0.5, -0.1, MANILA)
    p.neon(offset(hole, 0.32), OR, r=0.13, y=-0.26, closed=True, glow=6)
    for x, z in ((bx - 7.2, 0.45), (bx + 7.2, 0.45), (bx - 7.2, top - 0.45), (bx + 7.2, top - 0.45)):
        nut(p, x, z, 0.24, 0)
    # the door, wide open, with everything people stuck to it
    m = p.mark()
    p.sheet(rrect(5.6, 11.2, 0.5, 2.8, 0, 2), IR2, t=0.5, bevel=0.14)
    p.sheet(rrect(4.9, 10.5, 0.4, 2.8, 0.35, 2), IR, t=0.0).move(0, -0.02, 0)
    p.printed("poster_pull", 2.7, 7.35, 5.0, -0.05, -3, IR)
    p.printed("warning", 1.75, 2.6, 2.0, -0.05, 5, IR)
    p.printed("matchbox", 4.0, 2.4, 1.5, -0.05, -9, IR)
    p.group(m).turn(-16, "Z").move(bx + bw / 2 + 0.15, 0.3, 0.9)
    for z in (2.2, 9.9):
        p.tube(0.28, 1.2, BR, 7, mat=TIN).move(bx + bw / 2 + 0.12, 0.05, z)
    roof(p, w, d, h, K)
    return p


def cw_bulbs():
    """A shelf of spare light bulbs, all of them on. Nobody dares to switch them off."""
    p = Piece(17)
    w, h, d = 20.5, 15.5, 8.0
    top = h - LEDGE
    p.sheet(rect(w - 1.4, top), K2, t=0.6, bevel=0.0).move(0, 5.6, 0)
    for s in (-1, 1):
        x = s * (w / 2 - 0.65)
        p.box(1.3, 6.4, top, IR).move(x, 3.2, 0)
        p.sheet(rect(1.3, top, x, 0), IR, t=0.25, bevel=0.09, holes=[circle(0.27, 7, x, 1.0 + i * 2.35) for i in range(6)]).move(0, -0.27, 0)
    plank(p, w - 2.6, 6.0, 0.8, K, 0, 0.0, 0.0, 1)
    plank(p, w - 2.6, 6.0, 0.8, K, 0, 0.0, 7.0, 1)
    cols = ((OR, "#5a2410"), (WARM, "#5e3512"), (CR, "#4e1018"), (LI, "#26380f"), (OR, "#5a2410"), (WARM, "#5e3512"))
    for i in range(6):
        x, row = (i % 3 - 1) * 5.75, i // 3
        fire, glass = cols[i]
        if i == 4:
            bulb_glass(p, x + 0.3, 7.0 * row + 0.8 + 1.35, 1.95, "#17141a", OR, 2.6, on=0, sock=STL)
        else:
            bulb_glass(p, x, 7.0 * row + 0.8 + 1.35, 1.95, glass, fire, 2.6, sock=BR if i % 2 else STL)
    cap(p, 7.3, 8.6, 0.8, CR, 0.4)
    roof(p, w, d, h, IR)
    return p


def scroll(p, x, z, s, deg=0.0, flip=1, color=BR, y=-0.05, w=0.17, n=16):
    """A painted curl, the kind old machines wear."""
    pts = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(70 + 430 * t)
        r = s * (1 - t) ** 0.8 + 0.12 * s
        pts.append((x + math.cos(math.radians(deg)) * 0 + math.cos(a * flip + math.radians(deg)) * r, z + math.sin(a * flip + math.radians(deg)) * r))
    return p.band(pts, w, color, y=y, closed=False)


SEW = (-9.6, 5.2)                       # the needle of the sewing machine: x, height of its clamp


def cw_sewing():
    """A sewing machine. Its arm reaches out over nothing, the cloth of the street runs through under it."""
    p = Piece(18)
    h, d = 17.5, 7.5
    top = h - LEDGE
    L = "#2e2a36"
    o = [(-12.2, 7.0), (-7.2, 7.0), (-7.0, 9.2), (-5.4, 10.4), (2.6, 10.4), (4.6, 9.4), (5.2, 7.6), (5.4, 2.4), (11.8, 2.4), (11.8, top), (-10.6, top), (-12.2, top - 1.8)]
    p.sheet(smooth(o, 1), L, t=1.2, bevel=0.22)
    # its body behind, so we see the underside of the arm
    behind(p.box(6.2, d - 1.2, top - 2.4, shade(L, 0.8), side=shade(L, 0.9)).move(8.6, 1.2 + (d - 1.2) / 2, 2.4))
    behind(p.box(16.6, d - 1.2, top - 10.5, shade(L, 0.8), bottom=True).move(-2.6, 1.2 + (d - 1.2) / 2, 10.5))
    p.box(4.6, 5.0, 5.0, shade(L, 0.75), bottom=True).move(-9.6, 3.6, 7.1)
    p.band(offset(smooth(o, 1), -0.75), 0.17, BR, y=-0.03)
    # gold curls and a name
    scroll(p, 8.5, 4.6, 1.35, 0, 1)
    scroll(p, 8.5, 13.6, 1.25, 180, -1)
    scroll(p, -10.0, 13.2, 1.3, 90, 1)
    words(p, "Sew What", 3.0, BR, -2.2, -0.05, 12.15, "Shrikhand-Regular", res=1)
    porthole(p, 8.55, 7.4, 1.15, WARM, 0, BR, 14, 0.4, 0.34)
    porthole(p, 8.55, 10.9, 1.15, "#ff9a3a", 0, BR, 14, 0.4, 0.34)
    porthole(p, -9.7, 9.7, 1.15, WARM, 0, BR, 14, 0.4, 0.34)
    # wheel, needle head, foot, bed
    lathe(p, [(1.0, 0), (2.4, 0.15), (2.7, 0.5), (2.7, 1.0), (2.4, 1.35), (0.9, 1.45), (0.9, 1.9), (0, 1.95)], 16, "#8d8794", TIN, "X", smooth_=False).move(11.9, 2.6, 12.8)
    p.tube(0.42, 1.6, STL, 8, mat=TIN).move(SEW[0], 1.8, 5.5)
    p.stick((SEW[0] + 1.5, 1.9, 7.2), (SEW[0] + 1.5, 1.9, 3.4), 0.2, STL, 6, TIN)
    p.box(3.0, 1.4, 0.3, STL, mat=TIN).move(SEW[0] + 0.5, 1.6, 2.95)
    p.wire([(-3.4, -0.3, 13.0 + 1.0), (-7.4, -0.4, 14.3), (-10.9, -0.35, 12.0), (-11.3, -0.2, 8.4), (-9.9, 0.9, 6.2)], 0.09, CR, PAPER, k=4)
    p.neon([(-5.2, 9.95), (2.4, 9.95)], OR, r=0.16, y=0.6, glow=8)
    plank(p, 24.6, 8.2, 2.2, OX, -0.2, -0.7, 0, 2, step=13)
    p.sheet([(-12.0, 0.35), (4.0, 0.35), (4.0, 2.25), (-12.0, 2.25)], "#4a67a0", t=0.12, mat=DENIM, bevel=0.05).move(0, -0.95, 0)
    p._quad((-12.0, -0.85, 2.25), (16.0, 0, 0), (0, 7.0, 0), "#4a67a0", DENIM)
    p.stitch([(-11.6, 1.75), (3.7, 1.75)], y=-1.0, color=MANILA, dash=0.7, gap=0.45, w=0.14, closed=False)
    p.stitch([(-11.6, 0.8), (3.7, 0.8)], y=-1.0, color=OR, dash=0.7, gap=0.45, w=0.14, closed=False)
    roof(p, 23.6, d, h, K, over=0.8, x=-0.2)
    return p


def cw_punch():
    """Punched cards for windows. When the machine reads them, the light behind the holes jumps."""
    p = Piece(19)
    w, h, d = 21, 14, 8.0
    top = h - LEDGE
    behind(p.box(w - 0.4, d - 1.0, top, IR2).move(0, 1.4 + d / 2 - 0.5, 0))
    p.sheet(rect(w, top), IR, t=0.8, bevel=0.14).move(0, 0.6, 0)
    r = p.rng
    for c, (x, z, deg, cw, ch, col, light) in enumerate(((-5.0, 0.85, 1.6, 9.3, 10.6, MANILA, LI), (5.1, 0.75, -1.4, 9.3, 10.6, "#cfa968", OR))):
        m = p.mark()
        cols, rows = 6, 7
        holes = []
        for i in range(cols):
            on = r.sample(range(rows), r.choice((3, 4)))
            for j in on:
                holes.append(rect(0.62, 0.92, -cw / 2 + 1.35 + i * 1.32, 1.05 + j * 1.18))
            p.panel(0.95, rows * 1.18, PULSE, light if i != 3 else (OR if light == LI else CR), -cw / 2 + 1.35 + i * 1.32, 0.42, 0.95)
            pulse(p, p, r.random())
        p.sheet([(-cw / 2, 0), (cw / 2, 0), (cw / 2, ch), (-cw / 2 + 1.7, ch), (-cw / 2, ch - 1.7)], col, t=0.32, mat=CARD, holes=holes, bevel=0.0, side_mat=PAPER)
        words(p, ("DO NOT FOLD", "NIGHT SHIFT")[c], 1.15, "#5a2a2a" if c else "#3a3040", 0.55, -0.03, ch - 1.08, "BarlowCondensed-Bold", lim=26)
        for i in range(cols):
            p.digits(i + 1, -cw / 2 + 1.35 + i * 1.32, 0.52, 0.6, -0.03, col)
        p.group(m).turn(deg, "Y").move(x, -0.1 - 0.12 * c, z)
    # a bulldog clip and the machine that reads them
    m = p.mark()
    p.sheet([(-1.9, 0), (1.9, 0), (1.5, 1.5), (-1.5, 1.5)], IR3, t=0.9, mat=TIN, bevel=0.12)
    p.wire([(-0.8, -0.2, 0.3), (-0.95, -0.3, -1.6), (0.0, -0.35, -2.1), (0.95, -0.3, -1.6), (0.8, -0.2, 0.3)], 0.13, STL, TIN, k=5)
    p.group(m).move(0.1, -0.95, 10.55)
    p.tube(0.5, w - 1.0, STL, 10, mat=TIN, open_=True, axis="X").move(-w / 2 + 0.5, -0.2, 0.3)
    for x in (-8.6, -1.4, 1.5, 8.6):
        p.tube(0.68, 0.7, "#24222b", 10, mat=PLASTIC, open_=True, axis="X").move(x - 0.35, -0.2, 0.3)
    p.neon([(-w / 2 + 0.6, top - 0.45), (w / 2 - 0.6, top - 0.45)], CR, r=0.13, y=0.2, glow=7)
    roof(p, w, d, h, K2)
    return p


def cw_nut():
    """The biggest nut in the city. You can see through it, and somebody dries his socks in there."""
    p = Piece(20)
    w, h, d = 19, 16.5, 7.0
    top = h - LEDGE
    cz, R = 0.95 + 6.62, 7.64
    plank(p, 18.4, 8.0, 0.95, IR, 0, -0.5, 0, 1, step=20)
    ho = circle(4.05, 22, 0, cz)
    p.sheet([(math.cos(math.radians(a)) * R, cz + math.sin(math.radians(a)) * R) for a in range(0, 360, 60)], "#5f6472", t=d - 0.4, mat=TIN, holes=[ho], bevel=0.22, side_mat=TIN, edge_col="#4d515e")
    p.sheet(circle(6.35, 26, 0, cz), "#8b90a0", t=0.22, mat=TIN, holes=[circle(4.55, 22, 0, cz)], bevel=0.09).move(0, -0.22, 0)
    for i in range(4):                                             # the thread
        p.sheet(circle(4.12, 20, 0, cz), "#5a5e6c", t=0.55, mat=TIN, holes=[circle(3.72, 20, 0, cz)], bevel=0.18).move(0, 1.0 + i * 1.35, 0)
    p.neon(circle(4.32, 26, 0, cz), CR, r=0.16, y=-0.3, closed=True, glow=6.5)
    laundry(p, (-3.6, 1.2, cz + 1.7), (3.6, 1.2, cz + 1.5), 0.7, 5)
    for s in (-1, 1):                                              # threaded rods at both ends
        x = s * 8.35
        p.tube(0.5, top - 0.95, STL, 9, mat=TIN, open_=True).move(x, 2.6, 0.95)
        for z in (0.95, 3.4, top - 1.0):
            p.tube(1.0, 0.85, BR2 if z != 3.4 else OX, 6, mat=TIN).move(x, 2.6, z)
    p.digits(24, -5.2, cz + 0.0, 1.2, -0.03, "#5f6472")
    words(p, "M", 1.3, "#2a2026", 5.35, -0.04, cz - 0.45)
    roof(p, w - 0.4, d + 0.6, h, K)
    return p


def cw_flats():
    """Where the night shift sleeps. The railing is a ruler, so everybody knows how far they have come."""
    p = Piece(21)
    w, h, d = 21.5, 12.5, 8.0
    top = h - LEDGE
    boards(p, w, top, K, 3, back=d - 0.7, patches=3)
    for x, g, k in ((-7.4, WARM, 1), (-2.4, "#ff9550", 1), (7.6, WARM, 1)):
        window(p, x, 5.0, 2.7, 3.5, g, "#6b4524", n=k, sill=True)
    p.sheet(rrect(2.9, 6.0, 0.4, 2.8, 2.15, 2), OX, t=0.3, bevel=0.09).move(0, -0.3, 0)
    porthole(p, 2.8, 5.9, 0.72, WARM, -0.3, BR, 12, 0.25, 0.2)
    p.ball(0.17, BR, 6, 3, TIN).move(1.85, -0.42, 4.6)
    plank(p, w + 0.4, 3.0, 0.9, IR, 0, -2.6, 1.1, 1, step=12)
    for x in (-9.6, -4.8, 0.0, 4.8, 9.6):
        p.box(0.28, 0.28, 1.9, STL, mat=TIN).move(x, -2.35, 2.0)
    ruler(p, (-10.9, 3.65), (10.9, 3.65), 1.05, "#d9a441", y=-2.75, t=0.24, step=0.62)
    for i, x in enumerate((-10.2, -4.0, 2.2, 8.4)):
        p.digits(i * 10, x + 0.9, 3.42, 0.42, -2.78, "#d9a441")
    plant(p, -9.9, 2.0, -1.4, 0.95, OX, "#6f8f2c")
    plant(p, 5.2, 2.0, -1.4, 0.8, BR2, "#6f8f2c")
    laundry(p, (-6.2, -1.6, 9.9), (1.0, -1.6, 9.7), 0.8, 9)
    p.printed("gauge", 5.35, 7.3, 1.5, -0.03, 4, K)
    pipe(p, [(10.0, -0.4, 0.0), (10.0, -0.4, 9.2), (10.0, 1.6, 9.2)], 0.36, CU, k=7, turn=0.8)
    for x in (-7.5, 0.0, 7.5):
        p.poly([(x - 0.35, -2.2, 1.1), (x + 0.35, -2.2, 1.1), (x + 0.35, 0.1, -0.0), (x - 0.35, 0.1, -0.0)][::-1], IR2, CARD)
    p.neon([(-10.4, 0.55), (10.4, 0.55)], OR, r=0.12, y=-0.35, glow=8)
    roof(p, w, d, h, K2)
    return p


def cw_zip():
    """Overalls big enough to live in. The zip has stuck half way, and the light is still on inside."""
    p = Piece(22)
    w, h, d = 20.5, 16.0, 8.0
    top = h - LEDGE
    D, D2 = "#46639c", "#33497a"
    zc, wt = 5.0, 3.5                                              # where the slider sits, half the opening at the top
    behind(p.box(w - 0.5, d - 2.6, top, shade(D2, 0.7), side=shade(D2, 0.8)).move(0, 2.4 + (d - 2.6) / 2, 0))

    def way(s, off=0.0, n=7):                                      # the edge of the opening, from the slider up
        out = []
        for i in range(n):
            t = i / (n - 1)
            out.append((s * (off + 0.10 + (wt - 0.10) * (0.5 - 0.5 * math.cos(math.pi * t ** 0.85))), zc + (top - zc) * t))
        return out

    # what is inside: a warm room behind a wheel
    p.panel(8.4, top - zc + 1.0, WINDOW, WARM, 0.0, 2.3, zc - 1.0, ((36, 0), (38, 0), (38, 1), (36, 1)))
    gear(p, 1.3, 12.6, 14, "#33222a", m=0.5, y=1.7, t=0.35, arms=5, bolt=False, bevel=0.0)
    for s in (-1, 1):
        o = [(s * w / 2, 0.0), (s * 0.12, 0.0)] + way(s, 0.30) + [(s * w / 2, top)]
        p.sheet(o if s > 0 else o[::-1], D, t=1.0, mat=DENIM, bevel=0.2)
        # the tape the teeth are sewn to, and the lining folded out at the top
        p.band([(s * 0.42, 0.0)] + way(s, 0.42), 0.55, "#1d2338", y=-0.04, closed=False, mat=KNIT)
        q = way(s, 0.62)
        f = [(q[4][0], q[4][1]), (q[6][0], q[6][1]), (s * 8.4, top - 0.1), (s * 7.3, top - 3.0)]
        p.sheet(f if s > 0 else f[::-1], "#ffffff", t=0.4, mat=TARTAN, bevel=0.12).move(0, -0.42, 0)
        p.stitch([(f[0][0] + s * 0.5, f[0][1] + 0.35), (s * 7.05, top - 2.65), (s * 7.95, top - 0.4)], y=-0.46, color=MANILA, dash=0.6, gap=0.4, w=0.13, closed=False)
        p.stitch([(s * (w / 2 - 0.7), 0.3), (s * (w / 2 - 0.7), top - 0.3)], y=-0.04, color="#d98a3a", dash=0.75, gap=0.45, w=0.15, closed=False)
        p.stitch([(s * (w / 2 - 1.15), 0.3), (s * (w / 2 - 1.15), top - 0.3)], y=-0.04, color="#d98a3a", dash=0.75, gap=0.45, w=0.15, closed=False)
    # teeth: hooked into each other below the slider, wide apart above it
    def tooth(x, z, deg):
        m = p.mark()
        for o, a, b, k in (((-0.05, -0.34, -0.15), (0.62, 0, 0), (0, 0, 0.30), 1.0), ((-0.05, -0.34, 0.15), (0.62, 0, 0), (0, 0.30, 0), 1.25),
                           ((0.57, -0.34, -0.15), (0, 0.30, 0), (0, 0, 0.30), 0.75), ((-0.05, -0.04, 0.15), (0, -0.30, 0), (0, 0, -0.30), 0.9)):
            p._quad(o, a, b, shade(BR, k) if k <= 1 else mix(BR, "#ffffff", 0.25), TIN)[p.edge] = 1
        p.group(m).turn(-deg, "Y").move(x, 0, z)
    n = int(zc / 0.31)
    for i in range(n):
        tooth(-0.42 if i % 2 else 0.42, 0.2 + i * 0.31, 0 if i % 2 else 180)
    for s in (-1, 1):
        q = [Vector((x, z)) for x, z in way(s, 0.30, 25)]
        run, nxt = 0.0, 0.75
        for a, b in zip(q, q[1:]):
            l = (b - a).length
            while nxt < run + l:
                c = a + (b - a) * ((nxt - run) / l)
                e = (b - a).normalized()
                tooth(c.x, c.y, math.degrees(math.atan2(-e.x, e.y)) + (0 if s < 0 else 180))
                nxt += 0.62
            run += l
    # the slider and its tag
    p.sheet([(-0.75, -1.1), (0.75, -1.1), (1.25, 0.9), (0.5, 1.25), (-0.5, 1.25), (-1.25, 0.9)], BR, t=0.5, mat=TIN, bevel=0.14).move(0, -0.75, zc)
    p.wire([(-0.42, -0.85, 0.5), (-0.42, -1.3, 0.1), (-0.3, -1.35, -0.7), (0.3, -1.35, -0.7), (0.42, -1.3, 0.1), (0.42, -0.85, 0.5)], 0.12, STL, TIN, k=5).move(0, 0, zc)
    m = p.mark()
    p.sheet(rrect(1.5, 3.4, 0.6, 0, -3.5, 3), BR2, t=0.2, mat=TIN, bevel=0.07, holes=[circle(0.42, 9, 0, -0.75)])
    words(p, "PULL", 0.85, "#2a2026").turn(90, "Y").move(0.32, -0.03, -2.35)
    p.group(m).turn(7, "Y").move(0, -1.42, zc - 0.2)
    # a pocket with tools, a leather label, copper studs
    p.sheet([(-8.9, 3.0), (-8.0, 2.0), (-4.2, 2.0), (-3.3, 3.0), (-3.3, 7.0), (-8.9, 7.0)], D, t=0.3, mat=DENIM, bevel=0.1).move(0, -0.3, 0)
    p.stitch([(-8.6, 6.4), (-3.6, 6.4)], y=-0.34, color="#d98a3a", dash=0.6, gap=0.4, w=0.13, closed=False)
    p.stitch([(-8.6, 6.0), (-8.6, 3.1), (-7.9, 2.35), (-4.3, 2.35), (-3.6, 3.1), (-3.6, 6.0)], y=-0.34, color="#d98a3a", dash=0.6, gap=0.4, w=0.13, closed=False)
    ruler(p, (-7.6, 4.2), (-7.2, 10.4), 0.95, "#e3b04a", y=-0.02, t=0.18, step=0.62)
    p.sheet([(-0.3, 0), (0.3, 0), (0.3, 5.4), (0, 6.4), (-0.3, 5.4)], CR, t=0.18, mat=WOOD, bevel=0.0).turn(6, "Y").move(-4.9, -0.2, 3.6)
    for x, z in ((-8.75, 6.75), (-3.45, 6.75), (3.7, 6.35), (8.3, 6.35)):
        rivet(p, x, z, 0.24, -0.32, CU, 7)
    p.sheet(rrect(4.9, 3.4, 0.3, 6.0, 3.2, 2), "#8a5a30", t=0.2, mat=CARD, bevel=0.07, side_mat=PAPER).move(0, -0.2, 0)
    words(p, "ONE SIZE", 1.15, "#2b1a16", 6.0, -0.23, 4.85)
    words(p, "FITS NOBODY", 0.72, "#2b1a16", 6.0, -0.23, 3.85)
    p.stitch([(3.85, 3.5), (8.15, 3.5), (8.15, 6.3), (3.85, 6.3)], y=-0.24, color=MANILA, dash=0.4, gap=0.3, w=0.09)
    p.neon([(x, z) for x, z in way(-1, -0.25)[1:]], OR, r=0.13, y=0.75, glow=8)
    p.neon([(x, z) for x, z in way(1, -0.25)[1:]], OR, r=0.13, y=0.75, glow=8)
    roof(p, w, d, h, K)
    return p


def cw_abacus():
    """The wages office. It still counts in beads, and it has miscounted."""
    p = Piece(23)
    w, h, d = 20.0, 15.5, 7.0
    top = h - LEDGE
    plank(p, w + 0.4, 7.6, 1.0, IR, 0, -0.6, 0, 1, step=20)
    for s in (-1, 1):
        x = s * (w / 2 - 0.8)
        p.box(1.6, 4.6, top - 1.0, "#8a5a2c", mat=WOOD).move(x, 2.9, 1.0)
        for z in (1.7, top - 0.7):
            p.sheet(rrect(1.7, 1.3, 0.2, x, z - 0.65, 1), BR, t=0.14, mat=TIN, bevel=0.05).move(0, 0.46, 0)
            rivet(p, x, z, 0.22, 0.45, STL)
    r = p.rng
    cols = (OX, BR, "#e9d9b4", "#6f8f2c", CR)
    y = 2.4
    for j in range(5):
        z = 2.75 + j * 2.42
        p.stick((-w / 2 + 1.6, y, z), (w / 2 - 1.6, y, z), 0.16, STL, 5, TIN)
        left = (3, 7, 2, 5, 6)[j]
        for i in range(8):
            x = -w / 2 + 2.35 + i * 1.32 if i < left else w / 2 - 2.35 - (7 - i) * 1.32
            x += r.uniform(-0.03, 0.03)
            c = cols[j] if i != 4 else mix(cols[j], "#241a20", 0.45)
            lathe(p, [(0.30, -0.63), (1.0, 0.0), (0.30, 0.63)], 9, c, WOOD if j in (0, 3) else PLASTIC, "X", smooth_=False).move(x, y, z)
    # what it comes to
    m = p.mark()
    p.sheet(rrect(7.4, 2.5, 0.35, 0, 0, 2), IR2, t=0.4, bevel=0.12)
    sign(p, "25 HRS", 1.75, LI, 0, -0.2, 0.55, glow=0.9)
    p.group(m).turn(-3, "Y").move(4.1, -0.7, 1.35)
    for x in (1.4, 6.8):
        p.stick((x, -0.45, 3.4), (x + 0.1, 0.4, top), 0.07, STL, 4, TIN)
    p.neon([(-w / 2 + 1.8, top - 0.35), (w / 2 - 1.8, top - 0.35)], OR, r=0.13, y=1.0, glow=8)
    roof(p, w, d, h, K2)
    return p


def cw_rolls():
    """The Morning Fold goes through the press all night, so the news is a day old before anyone wakes."""
    p = Piece(24)
    w, h, d = 21.0, 17.0, 8.0
    top = h - LEDGE
    pw = 15.4                                                      # the web
    behind(p.box(w - 1.6, 3.0, top, IR3, side=IR2).move(0, d - 1.9, 0))
    for s in (-1, 1):                                              # cheeks of cast iron
        o = [(s * (w / 2 - 2.3), 0), (s * w / 2, 0), (s * w / 2, top), (s * (w / 2 - 2.3), top), (s * (w / 2 - 1.7), top * 0.62), (s * (w / 2 - 1.7), top * 0.36)]
        p.sheet(o if s > 0 else o[::-1], IR, t=0.6, bevel=0.14)
        p.box(0.7, 6.0, top, IR2, side=IR2).move(s * (w / 2 - 0.4), 3.6, 0)
        rivets(p, (s * (w / 2 - 0.55), 0.8), (s * (w / 2 - 0.55), top - 0.8), 6, 0.19, 0, BR)
    # rollers from top to bottom: (y, z, r), and the paper that winds through them
    R = ((1.9, 13.2, 1.45), (1.9, 3.6, 1.45))
    for y, z, q in R:
        p.tube(q, w - 1.8, "#3b2f38", 12, mat=PLASTIC, open_=True, axis="X").move(-w / 2 + 0.9, y, z)
        for s in (-1, 1):
            disc(p, 0, 0, 0.9, 0, 0.25, BR, TIN, 10, 0.05)
            p.move(s * (w / 2 - 1.2), -0.02, z)
    web = [(6.4, 15.2)]
    for (y, z, q), a0, a1 in ((R[0], 100, 180), (R[1], 180, 262)):
        for i in range(6):
            a = math.radians(a0 + (a1 - a0) * i / 5)
            web.append((y + math.cos(a) * (q + 0.03), z + math.sin(a) * (q + 0.03)))
    web += [(3.6, 1.75), (0.6, 1.2), (-0.9, 1.05)]
    run = 0.0
    for (y0, z0), (y1, z1) in zip(web, web[1:]):
        l = math.hypot(y1 - y0, z1 - z0)
        f = p._quad((-pw / 2, y1, z1), (pw, 0, 0), (0, y0 - y1, z0 - z1), "#d8cba8", NEWS, uv=((0, -(run + l) / 6.0), (pw / 6.0, -(run + l) / 6.0), (pw / 6.0, -run / 6.0), (0, -run / 6.0)))
        f.smooth = True
        run += l
    # the front page, on the flat part between the rollers
    y = 0.42
    p.panel(pw - 1.2, 3.0, PAPER, "#d8cba8", 0, y - 0.03, 9.75)
    words(p, "LATE EDITION", 2.35, "#241c26", 0, y - 0.06, 10.4, "SpecialElite-Regular", lim=26)
    p.panel(pw - 1.4, 0.10, PAPER, "#241c26", 0, y - 0.06, 9.85)
    p.panel(pw - 1.4, 0.10, PAPER, "#241c26", 0, y - 0.06, 12.65)
    p.panel(6.2, 4.2, PAPER, "#8d8375", -3.6, y - 0.04, 5.1)
    p.sheet([(-6.0, 6.0), (-1.4, 7.4), (-5.2, 8.7), (-4.8, 7.3)], "#e9dfc4", t=0, mat=PAPER).move(0, y - 0.07, 0)
    p.sheet([(-6.0, 6.0), (-1.4, 7.4), (-4.8, 7.3)], "#4a4048", t=0, mat=PAPER).move(0, y - 0.08, 0)
    words(p, "NOTHING FELL", 1.05, "#241c26", 3.6, y - 0.06, 8.3, "BarlowCondensed-Bold", lim=26)
    # the pile of finished papers
    for i in range(7):
        q = p.rng.uniform(-0.18, 0.18)
        p.box(8.6, 3.0, 0.34, "#d8cba8" if i % 2 else "#cbbd98", mat=NEWS if i == 6 else PAPER).move(2.6 + q, -1.2, 1.2 + i * 0.36)
    p.tube(0.32, w - 2.0, STL, 8, mat=TIN, open_=True, axis="X").move(-w / 2 + 1.0, -0.35, 14.9)
    p.neon([(-pw / 2 + 0.4, 14.55), (pw / 2 - 0.4, 14.55)], OR, r=0.14, y=-0.3, glow=9)
    plank(p, w + 0.6, 8.6, 1.05, IR, 0, -1.9, 0, 1, step=11)
    roof(p, w, d, h, K, over=1.3)
    return p


def cw_sand():
    """The egg timer of the whole quarter. When it has run out, everybody comes and helps to turn it over."""
    p = Piece(28)
    w, h = 19.6, 17.0
    top = h - LEDGE
    cy, z0, z1 = 3.7, 0.95, top
    plank(p, 18.8, 8.6, 0.95, IR, 0, -0.4, 0, 1, step=20)
    # two turned plates with rooms in their rims
    prof = [(6.5, 0), (7.0, 0.25), (7.0, 1.85), (6.5, 2.1), (5.5, 2.1), (5.2, 2.4), (0, 2.4)]
    for z, s in ((z0, 1), (z1, -1)):
        q = [(r, z + s * a) for r, a in prof]
        lathe(p, q if s > 0 else q[::-1], 20, OX if s > 0 else K, CARD, smooth_=False).move(0, cy, 0)
        for i in range(-3, 4):
            m = p.mark()
            if i % 2 == 0:
                k = 40 + i + (9 if s > 0 else 0)
                p.panel(1.75, 1.35, PAPER, K3, 0, -6.94, z + s * 1.05 - 0.67)
                p.panel(1.4, 1.0, WINDOW, WARM if i else OR, 0, -6.97, z + s * 1.05 - 0.5, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
            else:
                rivet(p, 0, z + s * 1.05, 0.3, -6.92, BR, 8)
            p.group(m).turn(i * 18, "Z").move(0, cy, 0)
    # the glass: only its edges and two reflections, the sky does the rest
    a, b = z0 + 2.4, z1 - 2.4
    zc, H = (a + b) / 2, (b - a) / 2
    G = ((0.0, 0.5), (0.07, 0.6), (0.18, 1.2), (0.32, 2.4), (0.47, 3.6), (0.63, 4.5), (0.8, 4.95), (0.92, 4.95), (1.0, 4.75))
    side = [(r, zc - t * H) for t, r in G[::-1]] + [(r, zc + t * H) for t, r in G[1:]]
    for s in (-1, 1):
        p.wire([(s * r, cy, z) for r, z in side], 0.17, "#b9cbd2", GLASS, k=5)
    for up, t0, w_ in ((1, 3, 0.42), (-1, 3, 0.42)):
        q = [(-r * 0.80, cy - r * 0.6 - 0.1, zc + up * t * H) for t, r in G[t0:8]]
        for (x0, y0, h0), (x1, y1, h1) in zip(q, q[1:]):
            p.poly([(x0, y0, h0), (x0 + w_, y0 - 0.1, h0), (x1 + w_, y1 - 0.1, h1), (x1, y1, h1)], "#dfe9ea", PAPER)
    # the sand, and how little of it is left
    lathe(p, [(0.34, zc)] + [(r - 0.2, zc + t * H) for t, r in G[1:5]] + [(3.75, zc + 0.52 * H), (0.7, zc + 0.36 * H), (0, zc + 0.34 * H)], 14, "#d59a3e", CORK).move(0, cy, 0)
    lathe(p, [(4.6, a), (4.75, a + 0.45), (4.6, a + 0.85), (1.5, a + 2.35), (0.25, a + 2.75), (0, a + 2.8)], 16, "#d59a3e", CORK).move(0, cy, 0)
    p.neon([(0, cy - 0.4, zc + 0.1), (0, cy - 0.4, a + 2.7)], WARM, r=0.12, glow=8, clips=False)
    for x in (-6.1, 6.1):                                          # turned posts
        q = [(0.42, a), (0.7, a + 0.35), (0.42, a + 0.8), (0.34, zc - 1.6), (0.62, zc - 0.55), (0.78, zc), (0.62, zc + 0.55), (0.34, zc + 1.6), (0.42, b - 0.8), (0.7, b - 0.35), (0.42, b)]
        lathe(p, q, 8, BR, TIN).move(x, cy - 1.3, 0)
    # how you like it
    for i, (t, c) in enumerate((("BRICK", "#c2303a"), ("HARD", MANILA2), ("SOFT", MANILA))):
        m = p.mark()
        p.sheet([(-1.5, 0), (1.75, 0), (1.75, 1.2), (-1.5, 1.2), (-2.0, 0.6)], c, t=0.12, mat=PAPER, bevel=0.0)
        words(p, t, 1.02, "#f0dfc0" if i == 0 else "#2c2026", 0.1, -0.03, 0.24, "BarlowCondensed-Bold", lim=30)
        p.group(m).turn((-3, 2, -5)[i], "Y").move(7.0, cy - 2.2, a + 3.7 - i * 1.55)
    # the egg has been waiting the longest
    lathe(p, [(0.75, 0), (0.3, 0.35), (0.3, 0.6), (0.85, 1.25), (0.8, 1.25)], 10, OX, PLASTIC).move(-8.0, 0.75, z0)
    p.ball(0.86, "#e6d3b4", 10, 7, PAPER, squash=1.28).move(-8.0, 0.75, z0 + 1.75)
    p.eye(-7.86, z0 + 1.95, 0.42, -0.08, OR, n=10)
    p.neon([(x, cy - math.sqrt(max(0.0, 49.6 - x * x)), z0 + 2.2) for x in (-5.4, -3.7, -1.9, 0, 1.9, 3.7, 5.4)], LI, r=0.13, glow=7, clips=False)
    roof(p, w, 8.4, h, K2)
    return p


THREE = ((0, 0), (4.0, 0), (4.6, 0.6), (4.6, 3.0), (4.1, 3.5), (4.6, 4.0), (4.6, 6.4), (4.0, 7), (0, 7), (0, 5.4), (3.0, 5.4), (3.0, 4.3), (1.1, 4.3), (1.1, 2.7), (3.0, 2.7), (3.0, 1.6), (0, 1.6))
TWO = ((0, 0), (4.6, 0), (4.6, 1.6), (1.6, 1.6), (1.6, 2.7), (4.0, 2.7), (4.6, 3.3), (4.6, 6.4), (4.0, 7), (0, 7), (0, 5.4), (3.0, 5.4), (3.0, 4.3), (0.6, 4.3), (0, 3.7))


def cw_calendar():
    """A calendar made for factories: it knows only Mondays, but it has more of them than any other."""
    p = Piece(29)
    w, h, d = 20, 15.5, 7.5
    top = h - LEDGE
    behind(p.box(w - 0.6, d - 1.8, top, IR3, side=IR2).move(0, 1.8 + (d - 1.8) / 2, 0))
    p.sheet(rect(w, top), IR, t=0.8, bevel=0.14).move(0, 1.0, 0)
    for s in (-1, 1):
        p.neon([(s * 9.0, 1.6), (s * 9.0, 12.2)], CR, r=0.15, y=0.6, glow=8)
        rivets(p, (s * 9.6, 0.9), (s * 9.6, 13.0), 4, 0.2, 1.0, STL)
    bw, bh, bz = 15.4, 11.9, 0.55
    for i, (deg, c) in enumerate(((1.1, "#b99c68"), (-0.9, "#cbb27e"), (0.5, "#bda26e"))):       # the leaves to come
        p.sheet(rect(bw, bh, 0, bz), c, t=0.3, mat=PAPER, bevel=0.05).turn(deg, "Y", (0, 0, bz + bh)).move(0, 0.75 - i * 0.3, 0)
    # today: the number is cut out, somebody lives behind it
    x0, x1, z0, z1 = -bw / 2, bw / 2, bz + 0.1, bz + bh
    cut = 3.3
    digits = [shift(list(o), x, 1.85) for o, x in ((THREE, -5.35), (TWO, 0.75))]
    p.sheet([(x0, z0), (x1 - cut, z0), (x1, z0 + cut), (x1, z1), (x0, z1)], "#d0b886", t=0.42, mat=PAPER, bevel=0.08, holes=digits, side_mat=PAPER).move(0, -0.45, 0)
    p.panel(11.0, 7.4, WINDOW, "#ff8c28", 0.0, -0.06, 1.65, ((60, 0), (63, 0), (63, 2), (60, 2)))
    p.panel(11.0, 0.26, PAPER, K3, 0.0, -0.12, 5.22)
    # its corner has begun to come up
    m = p.mark()
    A, B = Vector((x1 - cut, z0)), Vector((x1, z0 + cut))
    n = Vector((-1, 1)).normalized()
    rows = [(0.0, 0.0, 0.0), (0.25, 0.55, 0.05), (1.1, 0.95, 0.28), (2.1, 0.85, 0.72)]
    for (d0, y0, k0), (d1, y1, k1) in zip(rows, rows[1:]):
        a0, b0, a1, b1 = A.lerp(B, k0 / 2) + n * d0, B.lerp(A, k0 / 2) + n * d0, A.lerp(B, k1 / 2) + n * d1, B.lerp(A, k1 / 2) + n * d1
        p.poly([(a0.x, -0.45 - y0, a0.y), (b0.x, -0.45 - y0, b0.y), (b1.x, -0.45 - y1, b1.y), (a1.x, -0.45 - y1, a1.y)], "#efe0ba", PAPER)
    p.group(m)
    p.sheet([(x0, z1 - 2.75), (x1, z1 - 2.75), (x1, z1), (x0, z1)], "#a8252c", t=0, mat=PAPER).move(0, -0.47, 0)
    words(p, "MONDAY", 2.5, "#f0dfc0", 0, -0.5, z1 - 2.3, lim=30)
    # torn stubs, the tin that holds them, two rings
    q = [(x0 + 0.1 + (bw - 0.2) * i / 18, z1 - 0.15 - (0.55 if i % 2 else 0.15) - p.rng.uniform(0, 0.25)) for i in range(19)]
    p.sheet(q + [(x1 - 0.1, z1 + 0.6), (x0 + 0.1, z1 + 0.6)], "#efe0ba", t=0, mat=PAPER).move(0, -0.62, 0)
    p.sheet(rrect(bw + 0.7, 1.15, 0.3, 0, z1 - 0.1, 2), STL, t=0.35, mat=TIN, bevel=0.1).move(0, -0.95, 0)
    for x in (-4.6, 4.6):
        p.wire([(x, -0.95 - 0.55 * math.sin(math.radians(a)), z1 + 0.35 + 0.75 * math.cos(math.radians(a))) for a in range(0, 181, 30)], 0.16, BR, TIN, k=5)
    # a pencil on a string, for the days that are missing
    m = p.mark()
    p.tube(0.42, 4.6, "#d39a2c", 6, mat=WOOD, open_=True).move(0, 0, 1.0)
    p.tube(0.05, 1.0, "#e8cf9f", 6, r2=0.42, mat=WOOD, open_=True)
    p.tube(0.45, 0.5, STL, 6, mat=TIN, open_=True).move(0, 0, 5.6)
    p.tube(0.42, 0.55, "#c0504a", 6, mat=PLASTIC).move(0, 0, 6.1)
    p.group(m).turn(7, "Y").move(8.1, -1.1, 3.2)
    p.wire([(8.9, -1.1, 9.8), (8.7, -1.0, 11.2), (7.6, -0.9, 12.6)], 0.07, "#e8d8b4", PAPER, k=4)
    roof(p, w, d, h, K, over=1.2)
    return p


# --- ground floors ----------------------------------------------------------------------------------------------------------
def cw_gatehouse():
    """The gate of the works. The shutter never goes all the way up, and nobody has ever seen it down."""
    p = Piece(31)
    w, h, d = 24, 15.5, 9.0
    top = h - LEDGE
    dx, dw = -3.9, 11.0
    door = [(dx - dw / 2, 0.0), (dx + dw / 2, 0.0), (dx + dw / 2, 7.6), (dx + dw / 2 - 1.6, 9.2), (dx - dw / 2 + 1.6, 9.2), (dx - dw / 2, 7.6)]
    x0, x1 = -w / 2, w / 2
    p.sheet([(x0, 0), door[0], door[5], door[4], door[3], door[2], door[1], (x1, 0), (x1, top), (x0, top)], IR, t=1.0, bevel=0.14)
    p.box(w - 0.6, 1.0, top, IR3).move(0, 7.6, 0)
    p.box(0.8, 6.6, top, IR2).move(x0 + 0.5, 4.2, 0)
    p.box(0.8, 6.6, top, IR2).move(x1 - 0.5, 4.2, 0)
    for x in ((x0 + door[0][0]) / 2, (x1 + door[1][0]) / 2):
        roots(p, abs(x - (x0 if x < 0 and x < dx else x1)) * 2 - 0.3, 0.3, 6.8, x)
    for z in (10.1, 13.4):
        rivets(p, (x0 + 0.6, z), (x1 - 0.6, z), 13, 0.17, 0, "#7d7a88")
    # its floor, and a ramp down to wherever the street happens to be
    p._quad((dx - dw / 2 - 2.2, 0.3, 0.02), (dw + 5.4, 0, 0), (0, 6.1, 0), K3, CARD)
    p._quad((dx - dw / 2 - 0.15, -3.4, -3.5), (dw + 0.3, 0, 0), (0, 3.7, 3.52), K2, CARD)[p.edge] = 1
    for i in range(4):
        p._quad((dx - dw / 2 - 0.15, -0.32 - 0.8 * i, -0.52 - 0.761 * i), (dw + 0.3, 0, 0), (0, 0.2, 0.19), "#2a2730" if i else "#d8cba8", PAPER)[p.edge] = 1
    # the hall behind: light, wheels, a hook
    p._quad((dx - dw / 2 - 2.2, 6.45, 0.0), (dw + 5.4, 0, 0), (0, 0, 9.6), "#1f1620", PAPER)[p.edge] = 1
    p.panel(dw + 1.0, 9.6, WINDOW, WARM, dx, 6.4, 0.0, ((40, 0), (42, 0), (42, 1), (40, 1)))
    gear(p, dx - 2.6, 4.0, 14, "#33222a", m=0.5, y=4.8, t=0.4, arms=5, bolt=False, bevel=0.0)
    gear(p, dx + 2.75, 3.1, 9, "#2a1c26", m=0.5, y=4.8, t=0.4, arms=4, bolt=False, bevel=0.0)
    for i in range(5):                                            # the shutter
        z = 5.1 + i * 0.86
        p._quad((dx - dw / 2, 1.28, z + 0.08), (dw, 0, 0), (0, 0.22, 0.76), (K, "#97703a")[i % 2], CARD)
        p._quad((dx - dw / 2, 1.28, z), (dw, 0, 0), (0, 0, 0.09), shade(K, 1.35), PAPER)
    p.sheet(rect(dw, 0.75, dx, 4.35), "#2a2730", t=0.25, mat=STRIPE, bevel=0.05).move(0, 1.2, 0)
    p.neon([(dx - dw / 2 - 0.45, 0.4), (dx - dw / 2 - 0.45, 7.8), (dx - dw / 2 + 1.4, 9.65), (dx + dw / 2 - 1.4, 9.65), (dx + dw / 2 + 0.45, 7.8), (dx + dw / 2 + 0.45, 0.4)], OR, r=0.17, y=-0.24, glow=6)
    sign(p, "NIGHT SHIFT", 2.5, CR, dx, -0.2, 10.75)
    # clock and card rack
    rx = 7.4
    disc(p, rx, 11.15, 1.95, 0, 0.5, BR, TIN, 20, 0.1)
    p.printed("clock", rx, 11.15, 3.1, -0.53, 0, BR)
    hands(p, rx, 11.15, 1.36, 11, 55, -0.57)
    p.sheet(rect(5.6, 6.2, rx, 2.2), K3, t=0.35, bevel=0.1).move(0, -0.35, 0)
    r = p.rng
    for j in range(3):
        for i in range(4):
            x, z = rx - 1.95 + i * 1.3, 2.65 + j * 1.85
            p.panel(1.0, 1.35, PAPER, "#160f16", x, -0.37, z)
            if r.random() < 0.8:
                q = r.uniform(0.25, 0.75)
                p.sheet(rect(0.84, 1.3, x + r.uniform(-0.05, 0.05), z + q), r.choice((MANILA, MANILA2, "#c98f5a")), t=0, mat=PAPER).move(0, -0.42, 0)
            p.sheet(rect(1.12, 0.62, x, z - 0.05), K2, t=0.12, mat=CARD, bevel=0.0, side_mat=PAPER).move(0, -0.52, 0)
    p.neon([(rx - 2.6, 8.72), (rx + 2.6, 8.72)], LI, r=0.12, y=-0.4, glow=8)
    # two pistons carry the front
    for x in (x0 + 1.0, x1 - 1.0):
        p.tube(0.95, 5.2, IR2, 10, mat=TIN).move(x, -0.6, 0)
        p.tube(1.15, 0.6, BR, 10, mat=TIN).move(x, -0.6, 5.0)
        p.tube(0.55, top - 5.4, STL, 9, mat=TIN, open_=True).move(x, -0.6, 5.4)
    roof(p, w, d, h, K, over=1.5)
    return p


DRAWERS = ("NUTS", "BOLTS", "MINUTES", "HOURS", "TOCKS", "EXCUSES", "LEFT OVER", "SPARE CATS", "TEETH", "SPRINGS", "MONDAYS", "TICKS")


def cw_drawers():
    """A cabinet for small parts. Two of the drawers have become a front door."""
    p = Piece(32)
    w, h, d = 22, 15, 9.0
    top = h - LEDGE
    behind(p.box(w - 0.2, d - 1.0, top, IR3, side=IR2).move(0, 1.0 + (d - 1.0) / 2, 0))
    p.sheet(rect(w, top), IR, t=0.6, bevel=0.12).move(0, 0.45, 0)
    roots(p, w - 0.4, 0.6, d - 1.0)
    r = p.rng
    cw, ch = 5.15, 3.75
    k = 0
    for j in range(3):
        for i in range(4):
            x, z = (i - 1.5) * (cw + 0.2), 0.55 + (2 - j) * (ch + 0.45)
            name = DRAWERS[(2 - j) * 4 + i] if j < 2 else ("NUTS", "", "", "HOURS")[i]
            if j == 2 and i in (1, 2):
                continue
            out = 2.6 if (j, i) == (1, 3) else (0.5 if (j, i) == (0, 0) else 0.0)
            c = shade((K, "#96683a", K2, "#b08a50")[(i * 3 + j) % 4], r.uniform(0.95, 1.05))
            m = p.mark()
            p.sheet(rrect(cw, ch, 0.18, x, z, 1), c, t=0.45, bevel=0.12).move(0, -0.05, 0)
            p.sheet(rect(2.5, 1.05, x, z + ch * 0.54), BR, t=0.12, mat=TIN, bevel=0.0).move(0, -0.17, 0)
            p.panel(2.2, 0.76, PAPER, MANILA, x, -0.18, z + ch * 0.54 + 0.145)
            if name:
                words(p, name, 0.62 if len(name) < 8 else 0.5, "#3a2a2a", x, -0.2, z + ch * 0.54 + 0.3, lim=34)
            lathe(p, [(0.14, 0), (0.42, 0.32), (0.36, 0.55), (0.0, 0.64)], 7, BR, TIN, "Y").move(x, -0.05, z + ch * 0.26)
            if out:
                p.box(cw - 0.5, out + 0.3, ch - 0.7, shade(c, 0.75), bottom=True).move(x, 0.4 + (out + 0.3) / 2, z + 0.2)
            p.group(m).move(0, -out, 0)
            if out > 1:                                           # and what lives in it
                gear(p, x - 1.1, z + ch + 0.2, 10, STL, m=0.26, y=-1.2, t=0.3, arms=4, mat=TIN, bevel=0.0, turn=20)
                q = [(x + 1.0 + math.cos(math.tau * a / 6) * 0.55, -1.3 + math.sin(math.tau * a / 6) * 0.55, z + ch - 0.9 + a * 0.1) for a in range(22)]
                p.wire(q, 0.11, STL, TIN, k=4)
                p.eye(x + 1.0, z + ch + 1.75, 0.62, -1.3, LI, n=16)
    # the door
    dz = 0.0
    o = [(-2.5, 0), (2.5, 0), (2.5, 3.2)] + arc(2.5, 0, 180, 8, 0, 3.2)[1:-1] + [(-2.5, 3.2)]
    p.sheet(offset(o, 0.62), OX, t=0.55, holes=[o], bevel=0.12).move(0, -0.12, 0)
    p.sheet(o, "#ff9a3a", t=0, mat=WINDOW).move(0, 0.25, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = (21 + (l.vert.co.x + 2.5) / 5.0, l.vert.co.z / 5.7)
    p.sheet(rrect(2.1, 4.4, 0.3, -1.2, 0, 2), K3, t=0.3, bevel=0.08).move(0, -0.05, 0)
    porthole(p, -1.2, 3.1, 0.6, WARM, -0.06, BR, 10, 0.2, 0.18)
    p.neon([(-3.35, 0.5), (-3.35, 3.2)] + arc(3.35, 180, 0, 9, 0, 3.2)[1:-1] + [(3.35, 3.2), (3.35, 0.5)], LI, r=0.15, y=-0.3, glow=6)
    roof(p, w, d, h, K2, over=1.3)
    return p


def cw_socket():
    """The mains. Sockets have always looked surprised; this one knows why."""
    p = Piece(34)
    w, h, d = 21, 14, 9.0
    top = h - LEDGE
    behind(p.box(w - 0.4, d - 1.0, top, IR3, side=IR2).move(0, 1.0 + (d - 1.0) / 2, 0))
    p.sheet(rect(w, top), IR, t=0.6, bevel=0.12).move(0, 0.45, 0)
    roots(p, w - 0.4, 0.6, d - 1.0)
    # two slots for eyes, the third hole is the front door
    eyes = [rrect(1.9, 4.0, 0.5, s * 2.9, 5.7, 2) for s in (-1, 1)]
    door = [(-1.8, 0.35), (1.8, 0.35), (1.8, 2.4)] + arc(1.8, 0, 180, 7, 0, 2.4)[1:-1] + [(-1.8, 2.4)]
    p.sheet(rrect(18.6, 11.8, 1.5, 0, 0.1, 3), "#bda985", t=1.0, mat=PLASTIC, bevel=0.3, side_mat=PLASTIC, holes=eyes + [door]).move(0, -0.6, 0)
    for s in (-1, 1):
        k = 31 + s
        p.panel(2.1, 4.2, WINDOW, WARM, s * 2.9, 0.38, 5.6, ((k + 0.3, 0.1), (k + 0.7, 0.1), (k + 0.7, 0.9), (k + 0.3, 0.9)))
        z = [(s * (4.7 - i * 1.15), 10.35 + (0.55 if i % 2 else -0.25) + 0.12 * i) for i in range(4)]
        p.neon(z, LI, r=0.13, y=-0.85, glow=8)
        words(p, "DO NOT" if s > 0 else "LICK", 1.5, "#4a3a34", 5.9, -0.62, 3.0 if s > 0 else 1.55)
    p.panel(3.8, 4.0, WINDOW, "#ff9a3a", 0, 0.4, 0.3, ((35, 0), (36, 0), (36, 1), (35, 1)))
    p.sheet(rrect(1.7, 3.7, 0.3, -0.95, 0.35, 2), K3, t=0.25, bevel=0.06).move(0, -0.35, 0)
    p.ball(0.17, BR, 6, 3, TIN).move(-0.4, -0.45, 2.0)
    p.neon([(-2.3, 0.4), (-2.3, 2.4)] + arc(2.3, 180, 0, 7, 0, 2.4)[1:-1] + [(2.3, 2.4), (2.3, 0.4)], CR, r=0.14, y=-0.8, glow=7)
    # the screw that holds it all
    for x, z, r, a in ((0, 6.7, 0.85, 24), (-8.0, 10.6, 0.5, 70), (8.0, 10.6, 0.5, 112), (-8.0, 1.4, 0.5, 15), (8.0, 1.4, 0.5, 140)):
        m = p.mark()
        lathe(p, [(r, 0), (r * 0.92, r * 0.28), (0, r * 0.42)], 12 if r > 0.6 else 8, BR, TIN, "Y")
        p.sheet(rect(r * 1.7, r * 0.28, 0, -r * 0.14), "#2a1d14", t=0, mat=PAPER).move(0, -r * 0.44, 0).turn(a, "Y")
        p.group(m).move(x, -0.6, z)
    p.printed("warning", -5.9, 2.75, 2.9, -0.63, 4, MANILA)
    # a crack, mended; and somebody borrows power
    for a, b in (((9.3, 9.0), (7.9, 8.1)), ((7.9, 8.1), (7.3, 6.9)), ((7.3, 6.9), (5.9, 6.3))):
        p.poly([(a[0], -0.62, a[1] + 0.09), (a[0], -0.62, a[1] - 0.09), (b[0], -0.62, b[1] - 0.05), (b[0], -0.62, b[1] + 0.05)], "#5d4c3c")
    p.sheet(rect(3.3, 0.95, 0, -0.47), "#c9ae7a", t=0, mat=TAPE).turn(38, "Y").move(7.55, -0.65, 7.6)
    p.wire([(1.3, -0.5, 0.55), (2.2, -1.25, 0.45), (3.0, -1.6, -0.3), (3.4, -1.7, -1.8), (3.5, -1.9, -3.5)], 0.2, OX, PLASTIC, k=5)
    roof(p, w, d, h, K, over=1.2)
    return p


def cw_works():
    """Repairs of everything. Open one hour longer than there is."""
    p = Piece(33)
    w, h, d = 20, 13, 8.5
    top = h - LEDGE
    boards(p, w, top, OX, 2, back=d - 0.7, patches=2)
    window(p, -3.9, 1.5, 9.4, 5.2, WARM, K3, n=2, sill=False)
    roots(p, w - 0.4, 0.3, d - 1.0)
    for x, z, n, m_ in ((-6.7, 2.7, 9, 0.24), (-4.6, 3.55, 10, 0.24), (-1.6, 5.1, 12, 0.2)):          # wheels in the window
        shape(p, x, z, n, "#3a2530", m_, -0.08)
    p.panel(9.6, 0.32, WOOD, K2, -3.9, -0.42, 1.15)
    for x, c in ((-7.4, LI), (-2.7, CR), (-1.7, OR)):
        p.tube(0.32, 0.9, shade(c, 0.6), 7, mat=PLASTIC).move(x, -0.5, 1.45)
    awning(p, -3.9, 9.0, 11.4, 2.5, 1.5, KNIT, "#8f3a28", -0.05, 7, MANILA2)
    # the door, a bell above it
    p.sheet(rrect(3.4, 6.9, 0.3, 5.2, 0, 2), K3, t=0.45, bevel=0.12).move(0, -0.45, 0)
    porthole(p, 5.2, 4.6, 1.05, "#ff9a3a", -0.45, BR, 14, 0.3, 0.26)
    p.ball(0.24, BR, 7, 4, TIN).move(6.3, -0.62, 2.9)
    disc(p, 5.2, 8.2, 0.75, 0, 0.35, BR, TIN, 12, 0.08)
    sign(p, "OPEN 25 HRS", 1.75, LI, -1.6, -0.3, 9.75)
    # a wheel waiting for its machine, an oil drum
    gear(p, 8.6, 2.35, 11, IR, m=0.36, y=-0.9, t=0.6, arms=5, a0=0.12, turn=12)
    lathe(p, [(0.95, 0), (1.0, 0.1), (0.95, 0.2), (0.95, 1.1), (1.02, 1.2), (0.95, 1.3), (0.95, 2.2), (1.0, 2.3), (0.9, 2.32), (0, 2.25)], 11, "#6f8f2c", TIN).move(-9.3, -1.0, 0)
    p.box(3.4, 1.0, 0.35, IR2).move(5.2, -1.0, 0)
    roof(p, w, d, h, IR, over=1.2)
    return p


# --- crowns -----------------------------------------------------------------------------------------------------------------
def cw_chimneys():
    """Three chimneys, none of them by the same builder. The smoke is cut from yesterday's news."""
    p = Piece(41)
    p.box(18.5, 7.0, 2.6, IR2, side=IR3, top=IR3).move(0, 4.0, 0)
    p.sheet(rect(18.5, 2.6), IR, t=0.4, bevel=0.1)
    rivets(p, (-8.7, 2.1), (8.7, 2.1), 11, 0.17, 0, "#7d7a88")
    for i, x in enumerate((-6.4, -2.2, 2.4, 6.8)):
        p.sheet(rrect(1.9, 0.75, 0.2, x, 0.65, 2), OR, t=0, mat=PULSE).move(0, -0.03, 0)
        pulse(p, p, i * 0.21)
    def stack(x, y, z, r0, r1, h_, c, mat, bands, lip, n=12):
        lathe(p, [(r0, 0), (r1, h_), (r1 + lip, h_ + 0.15), (r1 + lip, h_ + 0.95), (r1 - 0.1, h_ + 0.95), (r1 - 0.3, h_ - 0.4)], n, c, mat, smooth_=False).move(x, y, z)
        for t, col in bands:
            rr = r0 + (r1 - r0) * t + 0.07
            p.tube(rr, 0.65, col, n, mat=TIN if col in (BR, STL, IR2) else PAPER, open_=True).move(x, y, z + h_ * t)
    stack(-5.6, 3.6, 2.6, 2.15, 1.65, 12.0, K, CARD, ((0.12, IR2), (0.5, IR2), (0.88, IR2)), 0.35)
    stack(0.2, 4.6, 2.6, 1.25, 1.15, 7.6, "#8a8d99", TIN, ((0.3, BR), (0.85, BR)), 0.22, 10)
    stack(5.9, 3.4, 2.6, 2.4, 1.85, 9.4, OX, CARD, ((0.62, MANILA), (0.76, MANILA)), 0.4)
    lathe(p, [(1.9, 0), (0.1, 1.5), (0, 1.55)], 10, "#8a8d99", TIN, smooth_=False).move(0.2, 4.6, 12.0)
    for a in (200, 270, 340):
        p.stick((0.2 + math.cos(math.radians(a)) * 1.1, 4.6 + math.sin(math.radians(a)) * 1.1, 11.0), (0.2 + math.cos(math.radians(a)) * 1.3, 4.6 + math.sin(math.radians(a)) * 1.3, 12.1), 0.1, STL, 4, TIN)
    p.neon([(-5.6 + math.cos(math.radians(a)) * 2.0, 3.6 + math.sin(math.radians(a)) * 2.0, 13.6) for a in range(190, 351, 20)], CR, r=0.16, glow=7)
    p.neon([(5.9 + math.cos(math.radians(a)) * 2.35, 3.4 + math.sin(math.radians(a)) * 2.35, 7.2) for a in range(190, 351, 20)], OR, r=0.16, glow=7)
    for i in range(9):                                            # the ladder nobody climbs twice
        p.box(0.95, 0.12, 0.12, STL, mat=TIN).move(5.7, 0.95 + i * 0.03, 3.4 + i * 0.95)
    for s in (-1, 1):
        p.stick((5.7 + s * 0.5, 0.95, 2.8), (5.7 + s * 0.5, 1.25, 11.8), 0.07, STL, 4, TIN)
    smoke(p, -4.6, 16.0, 0.88, 3.4)
    smoke(p, 6.8, 13.2, 0.72, 3.0, ("#9c8590", "#b69a98", "#cdb3a4"))
    return p


def cw_bells():
    """The bells of the alarm clock this house once was. The hammer still works, the house does not mind any more."""
    p = Piece(42)
    p.sheet(rrect(16.0, 3.0, 1.2, 0, 0, 4), OX, t=0.6, bevel=0.16)
    p.box(15.0, 5.5, 2.95, OX2).move(0, 3.3, 0)
    for i in range(7):
        bulb_phase(p, -6.6 + i * 2.2, 1.5, 0.34, WARM, -0.12, 3.4, (i % 4) / 4)
    for s in (-1, 1):
        p.tube(0.5, 4.2, STL, 9, mat=TIN, open_=True).move(s * 4.6, 3.2, 2.9)
        m = p.mark()
        lathe(p, [(4.15, 0), (4.3, 0.25), (4.05, 0.55), (3.95, 1.5), (3.45, 2.75), (2.5, 3.75), (1.2, 4.35), (0.45, 4.5), (0.5, 4.9), (0.75, 5.2), (0.5, 5.6), (0, 5.7)], 16, BR, TIN)
        disc(p, 0, 0, 4.2, 0, 0.0, "#2a1c14", TIN, 16).turn(-90, "X").move(0, 0, 0.02)
        p.group(m).turn(s * 17, "Y").move(s * 5.0, 3.2, 6.6)
        p.neon([(s * 5.0 + math.cos(math.radians(a)) * 4.55, 3.2 + math.sin(math.radians(a)) * 4.55, 6.45 - s * math.cos(math.radians(a)) * 1.33) for a in range(186, 355, 21)], CR if s < 0 else OR, r=0.15, glow=7)
    p.wire(bend([(-8.2, 3.6, 2.4), (-8.9, 3.6, 13.6), (8.9, 3.6, 13.6), (8.2, 3.6, 2.4)], 4.2, 7), 0.4, STL, TIN, k=7)
    p.box(1.6, 1.6, 1.8, IR2, mat=TIN).move(0, 2.4, 2.9)
    nut(p, 0, 3.8, 0.42, 1.6, BR)
    return p


def cw_crane():
    """A crane made of two rulers and the biggest screw they could find."""
    p = Piece(43)
    p.box(8.6, 6.0, 1.4, IR2, top=IR3).move(0, 3.4, 0)
    p.sheet(rect(8.6, 1.4), "#2a2730", t=0.4, mat=STRIPE, bevel=0.08)
    prof = [(1.3, 0.0)]
    for i in range(11):
        prof += [(1.38, i * 1.15 + 0.35), (0.98, i * 1.15 + 1.05)]
    lathe(p, prof + [(1.0, 13.2), (0, 13.2)], 10, "#80838f", TIN, smooth_=False).move(0, 3.4, 1.4)
    # the cab
    m = p.mark()
    p.box(4.6, 4.0, 3.9, OX, side=OX2).move(0, 2.0, 0)
    window(p, 0.35, 1.15, 2.8, 1.9, WARM, K3, y=-0.02, sill=False)
    plank(p, 5.6, 4.8, 0.8, K, 0, -0.5, 3.9, 1, step=20)
    p.bulb(-1.9, 5.05, 0.3, CR, 0.4, glow=6)
    p.group(m).move(-0.4, -0.6, 12.6)
    # the arm
    for y, c in ((2.4, "#dca63c"), (0.55, "#d9a13a")):
        ruler(p, (-9.6, 16.2), (13.0, 20.6), 1.5, c, y=y, t=0.3, step=0.62)
    for t in (0.06, 0.94):
        x, z = -9.6 + 22.6 * t, 16.2 + 4.4 * t
        p.stick((x, 0.4, z), (x, 2.6, z), 0.35, IR2, 7, TIN)
        nut(p, x, z, 0.36, 0.5)
    p.stick((0.2, 3.0, 14.6), (0.2, 3.0, 23.2), 0.32, STL, 7, TIN)
    p.ball(0.6, BR, 8, 5, TIN).move(0.2, 3.0, 23.3)
    for x, z in ((-9.0, 16.6), (12.0, 20.7), (6.0, 19.4)):
        p.stick((0.2, 2.9, 23.0), (x, 1.6, z), 0.08, STL, 4, TIN)
    p.neon([(-8.6, 15.35), (12.2, 19.4)], OR, r=0.13, y=0.35, glow=7)
    # what hangs on it
    lathe(p, [(1.6, 0), (1.75, 0.2), (1.75, 2.3), (1.45, 2.7), (0.45, 2.85), (0.45, 3.3), (0.72, 3.6), (0.5, 4.0), (0, 4.05)], 12, IR2, TIN).move(-8.6, 1.5, 11.8)
    p.digits(5, -8.6, 13.0, 1.5, -0.28, IR2)
    p.stick((-8.6, 1.5, 15.6), (-8.6, 1.5, 16.3), 0.12, STL, 4, TIN)
    p.stick((11.0, 1.6, 20.2), (11.0, 1.6, 14.6), 0.09, INK, 4, PLASTIC)
    p.wire([(11.0, 1.6, 14.7), (11.0, 1.6, 13.9), (11.5, 1.6, 13.3), (11.1, 1.6, 12.7), (10.5, 1.6, 12.9)], 0.17, STL, TIN, k=5)
    gear(p, 11.0, 10.9, 11, BR, m=0.34, y=1.4, t=0.5, arms=4, rim=0.60, mat=TIN, bevel=0.06, bolt=False)
    p.bulb(13.2, 21.8, 0.32, CR, 0.6, glow=7)
    return p


def cw_key():
    """The spring that drives this house, and the shaft for its key."""
    p = Piece(44)
    p.box(13.0, 6.4, 7.6, OX2).move(0, 3.9, 0)
    ho = circle(3.0, 20, 0, 3.8)
    p.sheet(chamfer(13.6, 7.8, 1.5), OX, t=0.7, holes=[ho], bevel=0.16)
    p.sheet(circle(3.1, 20, 0, 3.8), "#201820", t=0).move(0, 1.4, 0)
    q = []
    for i in range(44):
        a = i * 0.46
        q.append((math.cos(a) * (0.45 + i * 0.056), 0.75, 3.8 + math.sin(a) * (0.45 + i * 0.056)))
    p.wire(q, 0.15, "#a9adb8", TIN, k=4)
    disc(p, 0, 3.8, 0.5, 0.7, 0.3, BR, TIN, 10)
    p.neon(circle(3.32, 24, 0, 3.8), LI, r=0.15, y=-0.24, closed=True, glow=6)
    for s in (-1, 1):
        for z in (1.1, 6.6):
            nut(p, s * 5.4, z, 0.36, 0, BR)
        p.digits(5 + s * 2, s * 4.75, 3.8, 1.4, -0.03, OX)
    lathe(p, [(3.6, 0), (3.6, 0.5), (1.7, 0.9), (1.5, 1.6), (0.75, 1.8), (0.75, 4.2), (0.95, 4.3), (0.95, 4.8), (0, 4.9)], 12, BR, TIN, smooth_=False).move(0, 3.6, 7.6)
    return p


def cw_valve():
    """Pipes from downstairs, a wheel to shut them all."""
    p = Piece(45)
    p.box(17.0, 6.4, 1.0, IR2, top=IR3).move(0, 3.6, 0)
    p.sheet(rect(17.0, 1.0), IR, t=0.3, bevel=0.08)
    pipe(p, [(-6.4, 3.4, 0.9), (-6.4, 3.4, 9.0), (6.4, 3.4, 9.0), (6.4, 3.4, 0.9)], 1.15, CU, k=11, turn=2.8)
    pipe(p, [(0, 3.4, 9.0), (0, 3.4, 16.4)], 0.8, CU, k=9)
    lathe(p, [(1.7, 0), (1.7, 0.45), (0.95, 0.55), (0.95, 1.0), (1.5, 1.2), (0.2, 2.1), (0, 2.1)], 11, "#8a8d99", TIN, smooth_=False).move(0, 3.4, 16.0)
    lathe(p, [(2.3, 0), (2.3, 0.5), (1.6, 0.7), (1.5, 1.6), (0.5, 1.9), (0.42, 2.6), (0, 2.6)], 14, IR, TIN, "Y", smooth_=False).move(0, 2.6, 9.0)
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        rivet(p, math.cos(a) * 1.95, 9.0 + math.sin(a) * 1.95, 0.2, 2.1, BR)
    for x, on in ((-6.4, 3.4), (6.4, 5.4)):
        disc(p, x, on, 1.75, 2.2, 0.45, BR, TIN, 18, 0.09)
        p.printed("gauge", x, on, 2.7, 1.72, 0, BR)
    p.neon([(-6.4 + math.cos(math.radians(a)) * 1.55, 3.4 + math.sin(math.radians(a)) * 1.55, 7.0) for a in range(190, 351, 32)], OR, r=0.15, glow=7)
    p.neon([(6.4 + math.cos(math.radians(a)) * 1.55, 3.4 + math.sin(math.radians(a)) * 1.55, 2.6) for a in range(190, 351, 32)], LI, r=0.15, glow=7)
    smoke(p, 0.9, 19.2, 0.62, 3.2, ("#a08c98", "#bda5a2", "#d0b9a8"), puffs=2)
    return p


def cw_tesla():
    """It makes the weather. Nobody asked for this weather."""
    p = Piece(46)
    lathe(p, [(5.6, 0), (5.6, 0.7), (4.6, 1.0), (4.6, 3.4), (4.9, 3.6), (4.9, 4.2), (2.6, 4.6)], 16, IR, TIN, smooth_=False).move(0, 4.4, 0)
    for a in range(200, 341, 28):
        x, y = math.cos(math.radians(a)) * 4.65, 4.4 + math.sin(math.radians(a)) * 4.65
        p.box(0.9, 0.5, 1.7, BR2, mat=TIN).move(x, y, 1.4)
    lathe(p, [(2.45, 0), (1.55, 11.0)], 14, "#c0672c", TIN).move(0, 4.4, 4.5)
    for t in (0.0, 0.5, 1.0):
        rr = 2.45 - 0.9 * t
        lathe(p, [(rr + 0.05, 0), (rr + 0.4, 0.2), (rr + 0.4, 0.6), (rr, 0.8)], 14, "#24222b", PLASTIC).move(0, 4.4, 4.4 + t * 10.6)
    # the ring on top
    m = p.mark()
    n, k = 18, 8
    ring = [[p.bm.verts.new((math.cos(math.tau * i / n) * (2.6 + 1.25 * math.cos(math.tau * j / k)), math.sin(math.tau * i / n) * (2.6 + 1.25 * math.cos(math.tau * j / k)), 1.25 * math.sin(math.tau * j / k))) for j in range(k)] for i in range(n)]
    fs = []
    for i in range(n):
        for j in range(k):
            a, b = ring[i], ring[(i + 1) % n]
            f = p.bm.faces.new((a[j], b[j], b[(j + 1) % k], a[(j + 1) % k]))
            f.smooth = True
            fs.append(f)
    p._paint(fs, "#a3a7b4", TIN)
    p.group(m).move(0, 4.4, 17.0)
    p.ball(0.9, BR, 10, 6, TIN).move(0, 4.4, 18.6)
    for z, rr, c in ((8.2, 2.35, LI), (12.0, 2.0, LI)):
        p.neon([(math.cos(math.radians(a)) * rr, 4.4 + math.sin(math.radians(a)) * rr, z) for a in range(186, 355, 21)], c, r=0.13, glow=8)
    for q in ([(-3.6, 17.6), (-4.9, 18.5), (-4.6, 19.2), (-6.4, 20.3), (-6.2, 21.0), (-7.6, 22.2)], [(3.5, 17.9), (4.4, 18.9), (5.2, 18.8), (5.8, 20.4), (6.9, 20.7)], [(0.2, 19.4), (-0.4, 20.6), (0.5, 21.3), (0.1, 23.0)]):
        p.neon([(a, 3.0, b) for a, b in q], "#c9b2ff", r=0.10, glow=11)
    return p


# --- on the street -----------------------------------------------------------------------------------------------------------
def cw_lamp():
    """A street lamp: a spanner, and in its jaws a bulb that will never come loose."""
    p = Piece(51)
    cz, R, ang, w = 5.35, 1.62, 90, 0.72
    dl = math.degrees(math.asin(w / R))
    head = [(math.cos(math.radians(a)) * R, cz + math.sin(math.radians(a)) * R) for a in [ang + dl + (360 - 2 * dl) * i / 16 for i in range(17)]]
    head += [(w, cz + 0.1), (0.36, cz - 0.42), (-0.36, cz - 0.42), (-w, cz + 0.1)]
    p.sheet(head, "#7f8492", t=0.62, mat=TIN, bevel=0.12).move(0, -0.31, 0)
    o = [(-0.62, 0.5), (0.62, 0.5), (0.48, 1.4), (0.42, 3.4), (0.72, 4.3), (-0.72, 4.3), (-0.42, 3.4), (-0.48, 1.4)]
    p.sheet(o, "#7f8492", t=0.5, mat=TIN, bevel=0.10).move(0, -0.25, 0)
    p.sheet(rrect(0.36, 1.9, 0.17, 0, 1.45, 2), "#4c505c", t=0.0, mat=TIN).move(0, -0.27, 0)
    words(p, "13", 0.62, "#2a2730", 0, -0.33, 4.25)
    lathe(p, [(1.15, 0), (1.15, 0.42), (0.8, 0.5), (0.8, 0.9), (0, 0.9)], 6, IR2, TIN, smooth_=False)
    bulb_glass(p, 0, cz + 0.45, 0.94, "#6a3a12", WARM, 0.0, sock=BR)
    p.halo(0, cz + 1.95, 4.4, WARM, -1.3, 18, 0.45)
    return p


def cw_tree():
    """A tree on a screw. In autumn the leaves get rusty and fall off, one tooth at a time."""
    p = Piece(52)
    prof = [(0.42, 0.0)]
    for i in range(7):
        prof += [(0.52, i * 0.62 + 0.2), (0.33, i * 0.62 + 0.56)]
    lathe(p, prof, 8, "#6c6f7b", TIN, smooth_=False)
    lathe(p, [(1.05, 0), (1.05, 0.5), (0.5, 0.55)], 6, IR2, TIN, smooth_=False)
    for x, z, n, c, y, a in ((-1.5, 4.5, 10, OX, 0.35, 0.1), (1.55, 4.75, 11, "#c0672c", 0.15, 0.3), (0.05, 6.05, 13, "#b98c3c", 0.5, 0.0), (0.35, 4.2, 8, "#7d8f2f", -0.35, 0.2), (-1.05, 6.0, 7, "#d0803a", -0.1, 0.5), (1.75, 6.45, 7, OX, -0.2, 0.2)):
        R = n * 0.27 / 2
        holes = [sector(R * 0.40, R * 0.68, a * 60 + 90 * i + 20, a * 60 + 90 * (i + 1) - 20, 2, x, z) for i in range(4)] if n > 8 else []
        p.sheet(cog_out(n, 0.27, a, x, z), c, t=0.26, mat=CARD if c in (OX, "#7d8f2f") else TIN, holes=holes, bevel=0.0).move(0, y, 0)
        nut(p, x, z, R * 0.16, y, BR)
    p.sheet(cog_out(7, 0.18, 0, -1.7, 0.62), "#c0672c", t=0.14, mat=TIN, bevel=0.0).move(0, -0.5, 0)
    p.sheet(cog_out(7, 0.18), OX, t=0.1, bevel=0.0).turn(-72, "X").move(1.75, -0.6, 0.12)
    return p


def cw_plug():
    """A hydrant for sparks."""
    p = Piece(53)
    lathe(p, [(0.62, 0), (0.70, 0.12), (0.60, 0.24), (0.70, 0.36), (0.60, 0.48), (0.70, 0.60), (0.62, 0.74)], 10, "#6c6f7b", TIN, smooth_=False)
    lathe(p, [(0.95, 0.74), (0.95, 1.4), (0.72, 1.5)], 6, "#8f95a3", TIN, smooth_=False)
    lathe(p, [(0.58, 1.5), (0.62, 1.7), (0.52, 1.82), (0.60, 1.98), (0.50, 2.1), (0.58, 2.26), (0.47, 2.38), (0.54, 2.54), (0.42, 2.7), (0.40, 3.05)], 11, "#e6d4ae", PAPER)
    lathe(p, [(0.2, 3.05), (0.2, 3.25), (0.32, 3.3), (0.32, 3.62), (0.0, 3.7)], 8, BR, TIN)
    p.sheet([(-0.42, 1.72), (0.42, 1.72), (0.42, 2.28), (-0.42, 2.28)], OX, t=0, mat=PAPER).move(0, -0.64, 0)
    words(p, "X9", 0.52, MANILA, 0, -0.66, 1.84)
    p.neon([(0.05, 3.75), (0.35, 4.15), (0.05, 4.3), (0.4, 4.8)], LI, r=0.06, y=-0.1, glow=11)
    p.neon([(-0.1, 3.75), (-0.45, 4.0), (-0.3, 4.25)], LI, r=0.05, y=-0.1, glow=10)
    for s in (-1, 1):
        lathe(p, [(0.24, 0), (0.24, 0.3), (0.36, 0.34), (0.36, 0.55), (0, 0.58)], 6, BR, TIN, "X", smooth_=False)
        if s < 0:
            p.turn(180, "Z")
        p.move(s * 0.72, 0, 1.06)
    return p


def cw_oilcan():
    """Oil for whoever squeaks."""
    p = Piece(54)
    lathe(p, [(1.55, 0), (1.62, 0.12), (1.62, 0.3), (1.52, 0.4), (1.5, 1.35), (1.62, 1.45), (1.55, 1.62), (0.5, 3.1), (0.38, 3.2), (0.38, 3.5), (0.2, 3.6)], 13, CU, TIN)
    p.wire(bend([(0.0, 0, 3.4), (0.3, 0, 4.5), (2.0, 0, 5.3), (3.3, 0, 5.2)], 1.3, 5), 0.24, CU, TIN, k=7, r2=0.10)
    p.wire(bend([(-1.45, 0, 1.3), (-2.8, 0, 1.6), (-2.5, 0, 3.0), (-0.45, 0, 3.0)], 0.9, 4), 0.15, BR, TIN, k=6)
    p.sheet([(-0.85, 0.5), (0.85, 0.5), (0.85, 1.25), (-0.85, 1.25)], IR2, t=0, mat=PAPER).move(0, -1.64, 0)
    words(p, "SQUEAK", 0.52, MANILA, 0, -1.66, 0.7)
    p.ball(0.17, LI, 7, 5, NEON, squash=1.5).move(3.42, 0, 4.72)
    p.halo(3.42, 4.7, 0.9, LI, -0.2, 10, 0.8)
    p.sheet(circle(0.5, 12, 0, 0, sq=0.4), "#1c1a22", t=0, mat=GLASS).turn(-90, "X").move(3.4, 0, 0.04)
    return p


def cw_nuts():
    """Left over after the last repair. One of them is somebody."""
    p = Piece(55)
    def nut_(x, z, r, y, c, deg=0.0, hole=0.52, eye_=None):
        m = p.mark()
        p.sheet([(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r) for a in range(0, 360, 60)], c, t=r * 0.8, mat=TIN, holes=[circle(r * hole, 12)], bevel=0.09)
        p.sheet(circle(r * 0.84, 16), shade(c, 1.2), t=0.07, mat=TIN, holes=[circle(r * (hole + 0.06), 12)], bevel=0.0).move(0, -0.07, 0)
        if eye_:
            p.eye(0, 0, r * 0.50, 0.12, eye_, n=16)
        else:
            p.sheet(circle(r * hole * 1.02, 12), "#17141a", t=0).move(0, r * 0.5, 0)
        p.group(m).turn(deg, "Y").move(x, y, z)
    nut_(-1.15, 1.02, 1.18, 0.0, "#777c8a", 0)
    nut_(1.2, 0.95, 1.1, 0.25, BR, 0, 0.60, OR)
    nut_(0.1, 2.62, 1.05, 0.15, "#b0632f", 14)
    for x, y, rz, l, c in ((-2.4, -0.45, 24, 2.2, "#8f95a3"), (2.75, -0.2, 160, 1.9, "#8f95a3")):
        m = p.mark()
        lathe(p, [(0.0, 0), (0.62, 0.02), (0.62, 0.5), (0.3, 0.52), (0.3, l), (0, l)], 6, c, TIN, "X", smooth_=False)
        p.group(m).turn(rz, "Z").move(x, y, 0.55)
    return p


def cw_board():
    """The notice board, framed with everything they measured the week with."""
    p = Piece(56)
    for x in (-2.6, 2.6):
        lathe(p, [(0.0, 0.0), (0.26, 0.7), (0.26, 7.2)], 6, "#c8862c" if x < 0 else OX, WOOD, smooth_=False).move(x, 0.35, 0)
        p.tube(0.27, 0.35, STL, 6, mat=TIN).move(x, 0.35, 6.55)
        p.tube(0.26, 0.4, "#d98a86", 6, mat=PAPER).move(x, 0.35, 6.9)
    p.sheet(rect(7.3, 4.7, 0, 1.6), K3, t=0.3, bevel=0.0)
    p.printed("poster_shift", -1.72, 3.95, 4.1, -0.03, -1.0, K3)
    p.printed("checklist", 1.85, 4.05, 3.5, -0.03, 2.0, K3)
    for a, b in (((-3.95, 6.55), (3.95, 6.55)), ((-3.95, 1.4), (3.95, 1.4))):
        ruler(p, a, b, 0.55, "#dca63c", y=-0.2, t=0.18, step=0.42)
    for s in (-1, 1):
        ruler(p, (s * 3.7, 1.3), (s * 3.7, 6.65), 0.5, "#cf9834", y=-0.08, t=0.18, step=0.42)
    for x, z in ((-3.7, 6.5), (3.7, 6.5), (-3.7, 1.4), (3.7, 1.4)):
        rivet(p, x, z, 0.2, -0.2, "#c03028", 7)
    for x, c in ((-1.7, WARM), (1.8, WARM)):
        p.stick((x, 0.3, 6.6), (x, -0.9, 7.35), 0.07, STL, 4, TIN)
        lathe(p, [(0.42, 0), (0.12, 0.4), (0, 0.42)], 8, IR2, TIN).move(x, -0.9, 7.1)
        p.bulb(x, 7.02, 0.22, c, -0.9, glow=7)
    return p


def cw_mind():
    """MIND THE GEARS. They do not mind you."""
    p = Piece(57)
    lathe(p, [(0.0, 0.0), (0.24, 0.65), (0.24, 5.2)], 6, "#5c7a2e", WOOD, smooth_=False)
    lathe(p, [(0.85, 0), (0.85, 0.35), (0.3, 0.45)], 6, IR2, TIN, smooth_=False)
    p.sheet(rrect(3.3, 2.05, 0.25, 0, 2.5, 2), "#d9a02c", t=0.2, mat=TIN, bevel=0.07).move(0, -0.45, 0)
    p.printed("mind_gears", 0, 3.52, 1.75, -0.47, 0, "#d9a02c")
    gear(p, -0.62, 5.75, 10, OX, m=0.24, y=-0.25, t=0.22, arms=4, mat=CARD, bevel=0.06)
    gear(p, 1.02, 5.15, 7, STL, m=0.24, y=-0.25, t=0.22, arms=0, mat=TIN, bevel=0.06, a0=0.3)
    p.sheet([(0.55, 2.55), (1.05, 2.05), (0.75, 1.55), (0.45, 1.9)], "#5a7cc0", t=0.0, mat=DENIM).move(0, -0.5, 0)
    return p


def cw_pins():
    """A bush. It pricks."""
    p = Piece(58)
    m = p.mark()
    p.ball(1.75, "#b5301f", 14, 7, KNIT, squash=0.80)
    p.group(m).move(0, 0, 1.36)
    for i in range(7):                                            # its seams
        a = math.radians(190 + i * 26.7)
        q = [(math.cos(a) * 1.79 * math.sin(math.radians(t)), math.sin(a) * 1.79 * math.sin(math.radians(t)), 1.36 + 1.79 * 0.80 * math.cos(math.radians(t))) for t in (12, 40, 68, 96, 124, 152)]
        p.wire(q, 0.045, "#7c1c14", PAPER, k=3)
    p.sheet(star(1.35, 0.5, 6), "#5d7a2a", t=0.0, mat=KNIT).turn(-68, "X").move(0, -0.25, 2.80)
    for x, y, z, dx, dz, c in ((-0.9, -0.9, 2.2, -0.55, 0.9, OR), (0.2, -1.1, 2.3, 0.15, 1.2, LI), (1.0, -0.8, 2.1, 0.7, 0.8, MANILA), (-1.45, -0.5, 1.5, -1.0, 0.35, CR), (1.5, -0.6, 1.4, 1.0, 0.2, WARM), (-0.35, -0.2, 2.7, -0.2, 1.3, CR), (0.75, 0.0, 2.6, 0.5, 1.15, OR)):
        p.stick((x, y, z), (x + dx, y - 0.15, z + dz), 0.05, STL, 4, TIN)
        p.ball(0.22, c, 7, 4, PLASTIC).move(x + dx, y - 0.15, z + dz)
    return p


# --- on rails and in the air ---------------------------------------------------------------------------------------------------
def wheel(p, x, r, y=0.0, color="#8f95a3", spokes=5, back=True):
    """A wheel with a flange, for rails."""
    if back:
        p.sheet(circle(r * 1.12, 14, x, r), shade(color, 0.6), t=0.16, mat=TIN, bevel=0.0).move(0, y + 0.02, 0)
    holes = [sector(r * 0.36, r * 0.74, 360 / spokes * i + 13, 360 / spokes * (i + 1) - 13, 2, x, r) for i in range(spokes)]
    p.sheet(circle(r, 16, x, r), color, t=0.3, mat=TIN, bevel=0.06, holes=holes).move(0, y - 0.3, 0)
    p.sheet(circle(r * 0.74, 10, x, r), "#1c1a20", t=0).move(0, y - 0.02, 0)
    return nut(p, x, r, r * 0.17, y - 0.3, BR)


def cw_loco():
    """An engine: a reel of thread for a boiler, a thimble for a chimney. It pulls whatever is behind it."""
    p = Piece(61)
    p.box(8.6, 2.2, 0.55, IR2, mat=TIN, bottom=True).move(0, 0, 1.15)
    p.tube(1.32, 3.7, "#b5301f", 14, mat=KNIT, open_=True, axis="X").move(-0.6, 0, 3.05)
    for x in (-0.95, 3.0):
        lathe(p, [(1.72, 0), (1.72, 0.38), (1.35, 0.5), (0, 0.5)], 14, "#d9a55a", WOOD, "X", smooth_=False).move(x, 0, 3.05)
    lathe(p, [(0.7, 0), (0.62, 0.55), (0, 0.6)], 10, BR, TIN, "X").move(3.5, 0, 3.05)
    p.bulb(4.3, 3.05, 0.42, WARM, -0.2, glow=5)
    lathe(p, [(0.72, 0), (0.62, 0.3), (0.72, 1.35), (0.85, 1.42), (0.85, 1.6), (0.5, 1.6)], 11, "#a9adb8", TIN).move(1.9, 0, 4.3)
    lathe(p, [(0.45, 0), (0.45, 0.35), (0.22, 0.6), (0, 0.62)], 8, BR, TIN).move(0.35, 0, 4.3)
    # the cab is a matchbox
    p.box(2.9, 2.3, 3.7, OX, side=OX2).move(-2.75, 0, 1.7)
    p.sheet(rect(2.9, 3.7, -2.75, 1.7), OX, t=0.1, bevel=0.05).move(0, -1.26, 0)
    window(p, -2.65, 3.3, 1.5, 1.35, WARM, MANILA, y=-1.27, sill=False)
    p.printed("matchbox", -2.75, 2.35, 0.95, -1.29, 0, OX)
    plank(p, 3.9, 3.0, 0.5, K, -2.75, -1.6, 5.4, 1, step=20)
    for x, r in ((-3.0, 1.0), (-0.65, 1.0), (1.7, 1.0), (3.5, 0.62)):
        wheel(p, x, r, -1.05)
    p.sheet(rrect(5.4, 0.32, 0.15, -0.65, 0.74, 2), "#c9ccd6", t=0.14, mat=TIN, bevel=0.0).move(0, -1.62, 0)
    p.sheet([(3.7, 0.35), (5.2, 0.25), (4.35, 1.6), (3.7, 1.6)], BR2, t=0.2, mat=TIN, bevel=0.05).move(0, -0.9, 0)
    p.neon([(-4.0, 0.95), (2.6, 0.95)], OR, r=0.09, y=-0.6, glow=9)
    puff(p, 0.4, 6.75, 0.55, "#a48a9c", 0.2, 20, 0.2, line=False)
    puff(p, -1.7, 7.55, 0.85, "#b79d9f", 0.5, 70, 0.2)
    return p


def cw_stapler():
    """A stapler with a driver's licence."""
    p = Piece(62)
    p.box(7.6, 1.9, 0.5, IR2, mat=TIN, bottom=True).move(0, 0, 0.95)
    p.sheet([(-3.8, 0.95), (3.9, 0.95), (4.05, 1.25), (3.6, 1.5), (-3.8, 1.5)], IR, t=0.2, mat=TIN, bevel=0.05).move(0, -1.02, 0)
    m = p.mark()                                                  # the jaw
    p.sheet([(-3.4, 1.5), (3.5, 1.5), (3.5, 2.05), (-3.4, 2.15)], "#a9adb8", t=1.6, mat=TIN, bevel=0.06).move(0, -0.8, 0)
    for i in range(6):
        p.box(0.10, 0.1, 0.42, "#dfe2ea", mat=TIN).move(1.0 + i * 0.42, -0.86, 1.12)
    o = smooth([(-3.7, 2.0), (3.85, 1.95), (3.85, 2.75), (2.9, 3.3), (-0.6, 3.75), (-3.0, 3.6), (-3.8, 3.0)], 1)
    p.sheet(o, OX, t=0.35, bevel=0.14).move(0, -1.05, 0)
    p.strip([(-3.75, 3.0), (-3.0, 3.62), (-0.6, 3.77), (2.9, 3.32), (3.85, 2.75)], 1.8, OX, 0.1, CARD, y=-0.75)
    p.group(m).turn(-7, "Y", about=(-3.3, 0, 1.6))
    window(p, -1.35, 2.75, 1.7, 0.95, WARM, MANILA, y=-1.10, sill=False, round_=0.4)
    p.eye(2.35, 3.05, 0.46, -1.02, LI, n=16)
    p.bulb(4.0, 1.75, 0.24, WARM, -0.75, glow=6)
    p.bulb(-3.95, 1.75, 0.18, CR, -0.75, glow=6)
    for x in (-2.7, 2.6):
        wheel(p, x, 0.8, -1.0, BR)
    p.neon([(-1.7, 0.72), (1.6, 0.72)], LI, r=0.09, y=-0.6, glow=9)
    return p


def cw_measure():
    """The inspector. He measures how late everybody is."""
    p = Piece(63)
    o = rrect(5.0, 4.3, 1.25, -0.4, 0.9, 4)
    p.sheet(o, "#7d8f2f", t=1.9, mat=PLASTIC, bevel=0.2, side_mat=PLASTIC).move(0, -0.95, 0)
    disc(p, -0.4, 3.05, 1.55, -0.95, 0.12, IR2, TIN, 18, 0.05)
    disc(p, -0.4, 3.05, 1.25, -1.07, 0.05, MANILA, PAPER, 16)
    words(p, "25h", 1.05, "#2a2026", -0.4, -1.14, 2.7)
    p.sheet([(2.0, 1.05), (5.3, 1.05), (5.3, 1.75), (2.0, 1.75)], "#e0ab3a", t=0.1, mat=PAPER, bevel=0.0).move(0, -0.8, 0)
    p._quad((2.0, -0.8, 1.75), (3.3, 0, 0), (0, 1.5, 0), "#e0ab3a", PAPER)
    for i in range(8):
        p.panel(0.06, 0.42 if i % 4 == 0 else 0.24, PAPER, INK, 2.45 + i * 0.36, -0.82, 1.08)
    p.sheet([(5.2, 0.6), (5.45, 0.6), (5.45, 1.85), (5.2, 1.85)], STL, t=1.5, mat=TIN, bevel=0.0).move(0, -0.8, 0)
    p.bulb(2.35, 3.0, 0.26, WARM, -0.8, glow=6)
    p.box(4.4, 1.7, 0.4, IR2, mat=TIN).move(-0.4, 0, 0.75)
    for x in (-2.1, 1.3):
        wheel(p, x, 0.72, -0.95)
    p.neon([(-1.2, 0.62), (0.4, 0.62)], CR, r=0.09, y=-0.6, glow=10)
    return p


def cw_watch():
    """Time flies."""
    p = Piece(64)
    m = p.mark()
    disc(p, 0, 0, 1.95, 0, 0.7, BR, TIN, 22, 0.14)
    disc(p, 0, 0, 1.6, -0.7, 0.05, MANILA, PAPER, 20)
    p.printed("clock", 0, 0, 2.95, -0.78, 0, MANILA)
    p.sheet([(-0.09, -0.3), (0.09, -0.3), (0.05, 1.05), (-0.05, 1.05)], INK, t=0, mat=PAPER).turn(52, "Y").move(0, -0.81, 0)
    p.sheet([(-0.07, -0.3), (0.07, -0.3), (0.04, 1.35), (-0.04, 1.35)], CR, t=0, mat=PAPER).turn(-128, "Y").move(0, -0.83, 0)
    p.group(m).move(0, 0, 2.2)
    lathe(p, [(0.35, 0), (0.35, 0.35), (0.55, 0.4), (0.55, 0.95), (0.2, 1.05), (0.2, 1.4), (0, 1.45)], 9, BR, TIN, "X", smooth_=False).move(1.85, -0.3, 2.2)
    for a, l in ((78, 1.9), (258, 1.9)):                           # the propeller, seen from the side
        k = math.radians(a)
        p.sheet([(-0.13, 0), (0.13, 0), (0.2, l), (-0.05, l)], K, t=0.08, mat=WOOD, bevel=0.0).turn(90 - a, "Y").move(3.15, -0.3, 2.2)
    p.halo(3.15, 2.2, 2.3, "#c9b27a", -0.45, 16, 0.22)
    for s, z in ((1, 3.0), (-1, 1.5)):                              # wings: two hands of a clock
        p.sheet(shift([(0, -0.22), (-1.9, -0.32), (-2.9, 0), (-1.9, 0.32), (0, 0.22)], 0, 0, 1, 0), IR, t=0.12, mat=TIN, bevel=0.04).turn(-s * 24, "Y").move(-1.1, 0.3 if s > 0 else -0.95, z)
    p.chain((-1.9, -0.3, 2.2), (-4.6, -0.3, 1.7), 0.2, BR)
    p.neon([(-2.2, 2.35), (-3.6, 2.1), (-5.0, 2.25)], CR, r=0.08, y=0.1, glow=9)
    p.bulb(-0.2, 0.12, 0.2, LI, -0.3, glow=6)
    return p


# --- the street and what is under it ---------------------------------------------------------------------------------------------
def works_deck(p, kind):
    """Rails instead of a road. Below: pipes, wheels or belts, and hydraulic pistons that hold the whole street up."""
    L = 24.0
    r = p.rng
    plank(p, L, 1.0, 1.9, IR, 0, -3, -1.9, 2, step=12, top="#6b5138", under=1.0)
    # pavement plates in front, their seams and rivets
    p._quad((-L / 2, -2.8, 0.0), (L, 0, 0), (0, 8.0, 0), "#231a14", PAPER)[p.edge] = 1
    for i in range(4):
        x = -9 + i * 6
        p._quad((x - 2.9, -2.8, 0.03), (5.8, 0, 0), (0, 6.7, 0), ("#7d5c3a", "#6f5236", "#84623e", "#735538")[(i + ord(kind)) % 4], CARD)
    for x in range(-12, 13, 6):
        for y in (-2.2, 0.4, 3.0):
            for s in (-0.35, 0.35):
                if abs(x + s) < 12:
                    p._quad((x + s - 0.13, y, 0.05), (0.26, 0, 0), (0, 0.26, 0), "#b9a07a", TIN)[p.edge] = 1
    p._quad((-L / 2, 18.6, 0.0), (L, 0, 0), (0, 15.4, 0), "#6b5138", CARD, 0.8)
    # the track
    p._quad((-L / 2, 5.0, 0.03), (L, 0, 0), (0, 12.9, 0), "#2c2932", CARD, 0.8)
    for i in range(16):
        x = -L / 2 + 0.75 + 1.5 * i
        c = shade("#a77b45", r.uniform(0.82, 1.12))
        p._quad((x - 0.36, 5.6, 0.16), (0.72, 0, 0), (0, 11.2, 0), c, WOOD)
        p._quad((x - 0.36, 5.6, 0.02), (0.72, 0, 0), (0, 0, 0.14), shade(c, 0.7), WOOD)
    for y in (6.9, 9.7, 12.7, 15.5):
        p._quad((-L / 2, y, 0.16), (L, 0, 0), (0, 0, 0.30), "#8f94a2", TIN)
        p._quad((-L / 2, y, 0.46), (L, 0, 0), (0, 0.24, 0), "#d5d9e4", TIN)
    for y in (4.2, 18.2):
        p._quad((-L / 2, y - 0.5, 0), (L, 0, 0), (0, 0, 0.42), "#2a2730", STRIPE)
        p._quad((-L / 2, y - 0.5, 0.42), (L, 0, 0), (0, 1.0, 0), "#7a6a52", CARD)
    # the wall below
    top, wh, y0 = -1.9, 6.4, -2.1
    holes = [circle(2.45, 20, x, top - 3.3) for x in (-6.0, 6.0)] if kind == "b" else []
    for i, x in enumerate((-6, 6)):
        c = ((IR, OX), (IR2, IR2), (K2, IR))["abc".index(kind)][i]
        p.sheet(rect(11.9, wh, x, top - wh), c, t=0.7, holes=[holes[i]] if holes else (), bevel=0.1).move(0, y0, 0)
        for z in (top - 0.5, top - wh + 0.45):
            rivets(p, (x - 5.4, z), (x + 5.4, z), 7, 0.17, y0, "#8a8794")
    for x in ((-6.0, 6.0) if holes else ()):
        p._quad((x - 5.2, y0 + 2.7, top - wh - 1.4), (10.4, 0, 0), (0, 0, wh + 1.4), "#1c171f", CARD)
    if kind == "a":
        p.neon([(-L / 2 + 0.3, top - 1.0), (L / 2 - 0.3, top - 1.0)], OR, r=0.14, y=y0 - 0.25, glow=6)
        for z, rr, c in ((top - 4.7, 0.52, CU), (top - 5.7, 0.30, "#8f95a3")):
            p.tube(rr, L, c, 9, mat=TIN, open_=True, axis="X").move(-L / 2, y0 - 0.6, z)
            for x in (-10.4, -1.6, 7.4):
                p.tube(rr * 1.35, 0.4, shade(c, 0.7), 9, mat=TIN, open_=True, axis="X").move(x, y0 - 0.6, z)
        disc(p, -5.4, top - 3.0, 1.25, y0, 0.4, BR, TIN, 18, 0.08)
        p.printed("gauge", -5.4, top - 3.0, 1.95, y0 - 0.43, 0, BR)
        p.stick((-5.4, y0 - 0.3, top - 4.2), (-5.4, y0 - 0.6, top - 4.7), 0.2, CU, 6, TIN)
        gear(p, 4.0, top - 3.1, 12, CR, m=0.18, y=y0 - 0.7, t=0.2, arms=4, bevel=0.04, mat=PLASTIC, hub=0.26, rim=0.74)
        p.stick((4.0, y0 - 0.6, top - 4.6), (4.0, y0 - 0.6, top - 3.1), 0.2, CU, 6, TIN)
        p.printed("warning", 8.6, top - 3.0, 1.8, y0 - 0.03, 3, OX)
    if kind == "b":
        for x in (-6.0, 6.0):
            p.neon(circle(2.72, 22, x, top - 3.3), CR, r=0.13, y=y0 - 0.2, closed=True, glow=6)
            disc(p, x, top - 3.3, 0.5, y0 + 2.6, 1.2, IR, TIN, 10)
        p.printed("mind_gears", 0, top - 1.75, 1.25, y0 - 0.04, 0, IR2)
        for x in (-11.0, 11.0):
            p.tube(0.36, wh, CU, 8, mat=TIN, open_=True).move(x, y0 - 0.45, top - wh)
    if kind == "c":
        # a belt over two wheels
        x0, r0, x1, r1, z = -6.3, 1.75, 5.9, 1.15, top - 2.9
        al = math.degrees(math.asin((r0 - r1) / (x1 - x0)))
        belt = [(x0 + math.cos(math.radians(a)) * (r0 + 0.12), z + math.sin(math.radians(a)) * (r0 + 0.12)) for a in [90 - al + (180 + 2 * al) * i / 9 for i in range(10)]]
        belt += [(x1 + math.cos(math.radians(a)) * (r1 + 0.12), z + math.sin(math.radians(a)) * (r1 + 0.12)) for a in [270 + al + (180 - 2 * al) * i / 7 for i in range(8)]]
        gear(p, x0, z, 14, K, m=0.232, y=y0 - 0.45, t=0.4, arms=5, bevel=0.05, hub=0.25)
        disc(p, x1, z, r1, y0 - 0.05, 0.4, "#8f95a3", TIN, 16, 0.07)
        nut(p, x1, z, 0.32, y0 - 0.45, BR)
        p.band(belt, 0.26, "#3b2a26", y=y0 - 0.62, mat=DENIM)
        p.stitch([(x0 + 1.0, z + r0 + 0.02), (x1 - 0.6, z + r1 + 0.13)], y=y0 - 0.65, color=MANILA, dash=0.6, gap=0.5, w=0.07, closed=False)
        p.neon([(-L / 2 + 0.3, top - 0.95), (L / 2 - 0.3, top - 0.95)], LI, r=0.14, y=y0 - 0.25, glow=6)
        for x in (-9.9, -2.6, 0.2, 3.0, 9.6):
            porthole(p, x, top - 5.35, 0.52, WARM, y0, BR, 9, 0.2, 0.2)
    # the ledge under it
    z1 = top - wh
    plank(p, L, 3.4, 1.7, IR, 0, -3.2, z1 - 1.7, 2, step=12)
    p.tube(0.1, L, STL, 5, mat=TIN, open_=True, axis="X").move(-L / 2, -2.95, z1 + 1.0)
    for i in range(8):
        p.box(0.16, 0.16, 1.1, STL, mat=TIN).move(-L / 2 + 1.5 + i * 3, -2.95, z1)
    # pistons
    z2 = z1 - 1.7
    p._quad((-L / 2, 4.5, z2 - 20), (L, 0, 0), (0, 0, 20), "#120e14", CARD)[p.edge] = 1
    for x in (-7.5, 4.5):
        p.tube(0.95, 9.0, "#a9adb8", 10, mat=TIN, open_=True).move(x, -0.2, z2 - 9.0)
        p.tube(1.7, 0.9, BR, 12, mat=TIN).move(x, -0.2, z2 - 7.6)
        p.tube(1.55, 13, IR2, 12, mat=TIN, open_=True).move(x, -0.2, z2 - 20)
        p.tube(1.6, 0.8, IR, 12, mat=TIN, open_=True).move(x, -0.2, z2 - 0.8)
        p.neon([(x + math.cos(math.radians(a)) * 1.2, -0.2 + math.sin(math.radians(a)) * 1.2, z2 - 3.0) for a in range(180, 361, 30)], (OR, CR, LI)["abc".index(kind)], r=0.12, glow=7)
    return p.cut_x(3.0)


def cw_deck_a():
    return works_deck(Piece(71), "a")


def cw_deck_b():
    return works_deck(Piece(72), "b")


def cw_deck_c():
    return works_deck(Piece(73), "c")


NEON_POWER = 20.0
PROPS = [
    ("cw_gearbox", tidy(cw_gearbox), 1.0),
    ("cw_typer", tidy(cw_typer), 1.0),
    ("cw_boiler", tidy(cw_boiler), 1.0),
    ("cw_gauge", tidy(cw_gauge), 1.0),
    ("cw_spring", tidy(cw_spring), 1.0),
    ("cw_fuse", tidy(cw_fuse), 1.0),
    ("cw_bulbs", tidy(cw_bulbs), 1.0),
    ("cw_sewing", tidy(cw_sewing), 1.0),
    ("cw_punch", tidy(cw_punch), 1.0),
    ("cw_nut", tidy(cw_nut), 1.0),
    ("cw_flats", tidy(cw_flats), 1.0),
    ("cw_zip", tidy(cw_zip), 1.0),
    ("cw_abacus", tidy(cw_abacus), 1.0),
    ("cw_rolls", tidy(cw_rolls), 1.0),
    ("cw_sand", tidy(cw_sand), 1.0),
    ("cw_calendar", tidy(cw_calendar), 1.0),
    ("cw_gatehouse", tidy(cw_gatehouse), 1.0),
    ("cw_drawers", tidy(cw_drawers), 1.0),
    ("cw_works", tidy(cw_works), 1.0),
    ("cw_socket", tidy(cw_socket), 1.0),
    ("cw_chimneys", tidy(cw_chimneys), 0.9),
    ("cw_bells", tidy(cw_bells), 0.9),
    ("cw_crane", tidy(cw_crane), 0.9),
    ("cw_key", tidy(cw_key), 0.9),
    ("cw_valve", tidy(cw_valve), 0.9),
    ("cw_tesla", tidy(cw_tesla), 0.9),
    ("cw_lamp", tidy(cw_lamp, 0.5), 1.3),
    ("cw_tree", tidy(cw_tree, 0.5), 1.3),
    ("cw_plug", tidy(cw_plug, 0.5), 1.3),
    ("cw_oilcan", tidy(cw_oilcan, 0.5), 1.3),
    ("cw_nuts", tidy(cw_nuts, 0.5), 1.3),
    ("cw_board", tidy(cw_board, 0.5), 1.3),
    ("cw_mind", tidy(cw_mind, 0.5), 1.3),
    ("cw_pins", tidy(cw_pins, 0.5), 1.3),
    ("cw_loco", tidy(cw_loco, 0.5, 0.42), 1.2),
    ("cw_stapler", tidy(cw_stapler, 0.5, 0.42), 1.2),
    ("cw_measure", tidy(cw_measure, 0.5, 0.42), 1.2),
    ("cw_watch", tidy(cw_watch, 0.5), 1.2),
    ("cw_deck_a", tidy(cw_deck_a, 0.7), 0.8),
    ("cw_deck_b", tidy(cw_deck_b, 0.7), 0.8),
    ("cw_deck_c", tidy(cw_deck_c, 0.7), 0.8),
]
AIRBORNE = ()
