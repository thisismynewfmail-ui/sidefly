"""The end of the night shift: the Moon post. A library of everything that was never delivered, built as a tower that points at the Moon.

One idea for the whole room: every line leads up. Twenty-six strips of brass run out from the tube across the floor, climb the shelves as
rulers, go on over the dome as golden ribs and meet at the hatch, and there is the Moon. In the middle stands the tube it all goes through.
What was never sent is kept in three parts, Sorry, Thank you and I love you, and each has a console that weighs hearts.

Heights: floor 7, gallery 11.6, a band of golden letters at 17, three more storeys of shelves up to 33, the dome, the hatch at 47.
In the plan every wall is a flat board; board i has its middle at ang(i), joint(i) lies before it.
"""
from night import *

use_prints("night_d")

MX, MY, MR, F, G = plan.MX, plan.MY, plan.MR, plan.F1, plan.G
N = 26
STEP = 360.0 / N
HALF = math.tan(math.pi / N)

# colours of the place: dark wood, yellowed paper, brass, midnight blue with gold; mint is the tube's alone
WALNUT, NUTMEG, DEEP, OAK, EBONY = "#6f4630", "#85563a", "#3d261b", "#a06f45", "#33211a"
NIGHT, DUSK, GILT, GOLD, FOILY = "#1d2860", "#2c3a80", "#d9a441", "#ffc65c", "#f2c14e"
SHEEP, CREME, MINT, MOONL, GLOW = "#cdb486", "#e6d3a4", "#4fe3bd", "#ffe9bd", "#ffb85a"
PAPERS = ("#d8bd84", "#caa96c", "#dfc894", "#bf9a5e", "#cfb27c", "#b18e58", "#c89a7c", "#a3a596", "#c4ab86")
VELVET, PLUM = "#2a2f78", "#4a2a5c"
COVERS = ("#7b2f2a", "#27405c", "#3f5a44", "#6a4a2c", "#5b3b5f", "#8a6a2f", "#2b2f52", "#7a4d33")


# --- small tools ---------------------------------------------------------------------------------------------------------------------------
def ang(i):
    return STEP * (i + 0.5)


def pos(deg, r, z=0.0):
    a = math.radians(deg)
    return MX + math.cos(a) * r, MY + math.sin(a) * r, z


def whole(p):
    """Take hold of everything there is."""
    p.last, p.glast = list(p.bm.verts), list(p.gm.verts)
    return p


def put(p, deg, r=MR, z=0.0):
    """Stand it at the wall in this direction; its front looks at the tube, its right hand side lies clockwise."""
    return whole(p).turn(deg - 90, "Z").move(*pos(deg, r, z))


def face(p, vs, color, mat=WOOD, lit=True, uv=None, smooth_=False):
    f = p.bm.faces.new(vs)
    c = lin(color)
    f[p.edge] = 2 if mat in OWN_LIGHT else (0 if lit else 1)
    f.smooth = smooth_
    for i, l in enumerate(f.loops):
        l[p.col] = (c[0], c[1], c[2], mat / 32.0)
        if uv:
            l[p.uv].uv = uv[i]
    return f


SIDES = {"f": (0, 1, 5, 4), "r": (1, 2, 6, 5), "b": (2, 3, 7, 6), "l": (3, 0, 4, 7), "t": (4, 5, 6, 7), "u": (3, 2, 1, 0)}
TONE = {"f": 1.0, "r": 0.92, "l": 0.92, "b": 0.85, "t": 1.07, "u": 0.82}


def block(p, x0, x1, y0, y1, z0, z1, color, mat=WOOD, sides="flrt", lit="flrtub", turned=False, scale=1.0, m=None):
    """A box with only the sides one asks for. What is not lit borrows the light of its neighbour, which saves a lot of atlas.
    turned: the grain stands. m: a matrix that puts it somewhere."""
    q = [Vector(v) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    used = sorted({i for s in sides for i in SIDES[s]})
    vs = {i: p.bm.verts.new(m @ q[i] if m else q[i]) for i in used}
    k = scale / METRES.get(mat, 1.0)
    o, o2 = p.rng.random(), p.rng.random()
    for s in sides:
        ix = SIDES[s]
        a, b = {"f": (0, 2), "b": (0, 2), "l": (1, 2), "r": (1, 2), "t": (0, 1), "u": (0, 1)}[s]
        uv = [(q[i][a] * k + o, q[i][b] * k + o2) for i in ix]
        if turned or mat == TIN and (q[6] - q[0])[b] > (q[6] - q[0])[a]:                      # brass is brushed along its length
            uv = [(v, u) for u, v in uv]
        face(p, [vs[i] for i in ix], shade(color, TONE[s]), mat, s in lit, uv)
    return p


def M(x, y, z, yaw=0.0, lean=0.0, tilt=0.0):
    """Where a thing stands: turned to the left, leaning back, tilted to the right, in degrees."""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(-lean), 4, "X") @ Matrix.Rotation(math.radians(tilt), 4, "Y")


def ink(p, name, m, w, h, y=-0.016, crop=(0.0, 1.0), up=0.0):
    """A print w x h, its lower edge at up, on a thing that stands at m. crop: only this part of it, from the left."""
    u0, v0, u1, v1, _ = kit.DECALS[name]
    u0, u1 = u0 + (u1 - u0) * crop[0], u0 + (u1 - u0) * crop[1]
    vs = [p.bm.verts.new(m @ Vector(q)) for q in ((-w / 2, y, up), (w / 2, y, up), (w / 2, y, up + h), (-w / 2, y, up + h))]
    face(p, vs, KRAFT, PRINT, True, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    return p


def ink_on(p, name, x, z, h, y=-0.03, w=None, deg=0.0):
    """A print on a wall, centred on x and z."""
    w = h * kit.DECALS[name][4] if w is None else w
    return ink(p, name, M(x, y, z, tilt=deg), w, h, 0.0, up=-h / 2)


def card(p, m, w, h, t=0.03, color="#dcc695", mat=PAPER, art=None, sides="ftlr"):
    """A letter or a board standing at m."""
    block(p, -w / 2, w / 2, 0, t, 0, h, color, mat, sides, "f", m=m)
    if art:
        ink(p, art, m, w * 0.985, h * 0.985, up=h * 0.007)
    return p


def rod(p, a, b, r, color, mat=TIN, n=6, r2=None, cap="b", lit=2, scale=1.0, soft=True):
    """A bar, post, pencil or pipe from a to b. cap: which ends are closed (a, b). Every lit-th side has light of its own."""
    a, b = Vector(a), Vector(b)
    d = b - a
    l = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    r2 = r if r2 is None else r2
    k = scale / METRES.get(mat, 1.0)
    arm = [q @ Vector((math.cos(math.tau * (i + 0.5) / n), math.sin(math.tau * (i + 0.5) / n), 0)) for i in range(n)]
    lo = [p.bm.verts.new(a + e * r) for e in arm]
    o = p.rng.random()
    w = math.tau * r / n * k
    if r2 <= 1e-4:
        tip = p.bm.verts.new(b)
        for i in range(n):
            face(p, (lo[i], lo[(i + 1) % n], tip), color, mat, i % lit == 0, ((o, w * i), (o, w * (i + 1)), (o + l * k, w * (i + 0.5))), soft)
    else:
        hi = [p.bm.verts.new(b + e * r2) for e in arm]
        for i in range(n):
            j = (i + 1) % n
            face(p, (lo[i], lo[j], hi[j], hi[i]), color, mat, i % lit == 0, ((o, w * i), (o, w * (i + 1)), (o + l * k, w * (i + 1)), (o + l * k, w * i)), soft)
        if "b" in cap:
            face(p, [p.bm.verts.new(v.co) for v in hi], shade(color, 1.08), mat, True, [(arm[i].x * r2 * k, arm[i].y * r2 * k) for i in range(n)])
    if "a" in cap:
        face(p, [p.bm.verts.new(v.co) for v in lo[::-1]], shade(color, 0.9), mat, True, [(arm[i].x * r * k, arm[i].y * r * k) for i in range(n)][::-1])
    return p


def pipe(p, pts, r, color, mat=TIN, n=8):
    """A bent pipe or wire through some points."""
    p.wire(pts, r, color, mat, k=n)
    return p


def ring(p, prof, color, mat=WOOD, i0=0, i1=None, n=N, turn=0.0, lit=True, turned=False, scale=1.0, mid=None, out=False, soft=False):
    """A profile [(distance from the middle, height), ...] led round in n flat boards. Listed upwards it looks inwards (out: outwards).
    color: one, one for every stretch of the profile, or a function of board and stretch."""
    cx, cy = mid or (MX, MY)
    k = scale / (METRES.get(mat, 1.0) if not isinstance(mat, (list, tuple)) else 1.0)
    count = (n if i1 is None else i1) - i0
    c = 1.0 / math.cos(math.pi / n)
    rows = []
    for i in range(count + (0 if count == n else 1)):
        a = math.radians(360.0 * (i0 + i) / n + turn)
        rows.append([p.bm.verts.new((cx + math.cos(a) * r * c, cy + math.sin(a) * r * c, z)) for r, z in prof])
    run = [0.0]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        run.append(run[-1] + math.hypot(r1 - r0, z1 - z0))
    for i in range(count):
        a, b = rows[i], rows[(i + 1) % len(rows)]
        for j in range(len(prof) - 1):
            col = color(i0 + i, j) if callable(color) else (color if isinstance(color, str) else color[j])
            if col is None:
                continue
            m = mat if not isinstance(mat, (list, tuple)) else mat[j]
            kk = k if not isinstance(mat, (list, tuple)) else scale / METRES.get(m, 1.0)
            wide = 2 * math.tan(math.pi / n)
            uv = [((i + e) * wide * prof[q][0] * kk, run[q] * kk) for e, q in ((0, j), (0, j + 1), (1, j + 1), (1, j))]
            if m == EDGE:                                          # flutes of corrugated board: as high as the stretch
                h = run[j + 1] - run[j]
                s = FLUTES / h
                uv = [((i + e) * wide * prof[j][0] * s, FLUTES * v) for e, v in ((0, 0), (0, 1), (1, 1), (1, 0))]
            if turned:
                uv = [(v, u) for u, v in uv]
            vs = [a[j], a[j + 1], b[j + 1], b[j]]
            if out:
                vs, uv = vs[::-1], uv[::-1]
            face(p, vs, col, m, lit, uv, soft)
    return p


def flat(p, r0, r1, z, color, mat=WOOD, n=N, i0=0, i1=None, turn=0.0, turned=False, scale=1.0, cuts=1, mid=None):
    """A flat ring on the floor, looking up."""
    pts = [(r0 + (r1 - r0) * j / cuts, z) for j in range(cuts + 1)]
    return ring(p, pts, color, mat, i0, i1, n, turn, True, turned, scale, mid)


def calm(r):
    """A phase that burns steadily: the shader makes one tube in seven stutter."""
    while True:
        ph = round(r.random() * 1023) / 1024
        k = math.sin(ph * 17.0 * 91.3458) * 47453.5453
        if 0.15 < k - math.floor(k) < 0.70:
            return ph


def glim(p, x, y, z, r, color=GLOW, glow=4.0, power=1.0, n=6, rows=3):
    """A small bulb."""
    ph = calm(p.rng)
    p.ball(r, color, n=n, rings=rows, mat=NEON).move(x, y, z)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (ph, 0.5)
    if glow:
        p.halo(x, z, r * glow, color, y, power=power, phase=ph)
    return p


def beam(p, a, b, wide, color, power):
    """Light that hangs in the dust between two points: nothing but a glow."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    p._glow([a, b], [t, t], [v * power for v in lin(color)], wide, False, calm(p.rng), (b - a).length)
    return p


def tube(p, pts, color, r=0.07, closed=False, glow=5.0):
    """Neon that does not stutter."""
    n0 = set(p.bm.faces)
    g0 = set(p.gm.faces)
    p.neon(pts, color, r=r, closed=closed, glow=glow)
    ph = calm(p.rng)
    for bm, old, aux in ((p.bm, n0, p.aux), (p.gm, g0, p.gaux)):
        for f in bm.faces:
            if f not in old:
                for l in f.loops:
                    l[aux].uv = (ph, l[aux].uv.y)
    return p


# --- letters --------------------------------------------------------------------------------------------------------------------------------
ROWS = (("row_a", 0.60), ("row_b", 0.52), ("row_c", 0.64), ("row_d", 0.44))
FRONTS = ("old_0", "old_1", "old_2", "old_3", "env_b", "env_d", "env_e")


def filed(p, r, x0, x1, z, h, y=0.12, near=True, which=None):
    """A row of letters on their edges. The print shows them, a block behind it holds them up, a few real ones stand among them."""
    name, low = ROWS[r.randrange(4) if which is None else which]
    w = x1 - x0
    full = h * kit.DECALS[name][4]
    share = min(1.0, w / full)
    a = r.uniform(0, 1 - share)
    ink(p, name, M((x0 + x1) / 2, y, z), w, h, 0.0, (a, a + share))
    block(p, x0 + 0.02, x1 - 0.02, y + 0.015, y + 0.50, z, z + h * low, "#8f7749", PAPER, "ftlr" if near else "ft", "ft" if near else "f", True)
    if near:
        for _ in range(max(1, int(w * 2.4))):
            t = r.uniform(0.025, 0.06)
            x = r.uniform(x0 + 0.05, x1 - 0.1)
            block(p, x, x + t, y - r.uniform(0.0, 0.07), y + 0.46, z, z + h * r.uniform(0.70, 0.98), r.choice(PAPERS), PAPER, "flrt", "fr", m=None)
    return p


def pile(p, r, x, z, w, h, y=0.14, near=True):
    """Letters lying on top of each other, tied with string."""
    name = "pile_a" if h > 0.42 else "pile_b"
    m = M(x, y, z, r.uniform(-5, 5))
    block(p, -w * 0.45, w * 0.45, 0.015, 0.55, 0, h * 0.95, "#9a8052", PAPER, "flrt", "ft", m=m)
    ink(p, name, m, w, h, 0.0)
    if near and r.random() < 0.8:                                       # the last one lies askew
        q = m @ Matrix.Translation((r.uniform(-0.05, 0.05), 0.28, h * 0.95 + 0.012)) @ Matrix.Rotation(math.radians(r.uniform(-24, 24)), 4, "Z")
        block(p, -w * 0.42, w * 0.42, -0.25, 0.25, 0, 0.03, r.choice(PAPERS), PAPER, "flrt", "t", m=q)
    return p


def packet(p, r, x, z, w, h, d=0.55, y=0.10, color=None, near=True, yaw=None, string=None, m=None):
    """A small parcel with string round it."""
    color = color or r.choice(("#a9814a", "#b98f56", "#94703e", "#9c8f74", "#7d8c8a", "#a0705a"))
    m = m or M(x, y, z, r.uniform(-7, 7) if yaw is None else yaw)
    block(p, -w / 2, w / 2, 0, d, 0, h, color, CARD if near else PAPER, "flrt", "flrt" if near else "ft", True, m=m)
    s = string or r.choice(("#e8d9b2", "#7b2f2a", "#33406e", "#e8d9b2"))
    k = 0.035
    a = r.uniform(-0.22, 0.22) * w
    block(p, a - k / 2, a + k / 2, -0.012, d, 0, h + 0.012, s, PAPER, "ft", "f", m=m)
    if near:
        c = r.uniform(0.35, 0.65) * h
        block(p, -w / 2 - 0.01, w / 2 + 0.01, -0.012, d, c - k / 2, c + k / 2, s, PAPER, "f", "f", m=m)
        t = r.random()
        if t < 0.45:
            ink(p, "stamp_moon", m, h * 0.30, h * 0.36, -0.02, up=h * 0.58) if w > h * 0.8 else None
        elif t < 0.8:
            ink(p, r.choice(("unknown", "too_late")), m, w * 0.62, w * 0.14, -0.02, up=h * 0.22)
    return p


def rolls(p, r, x0, x1, z, h, y=0.10):
    """Plans, posters, long stories."""
    k = 0.13
    row = 0
    zz = z + k
    while zz + k < z + h:
        x = x0 + k + (k if row % 2 else 0)
        while x + k < x1:
            if r.random() < 0.9:
                a = r.uniform(-0.05, 0.08)
                c = r.choice(PAPERS)
                rod(p, (x, y + 0.6, zz), (x, y + a, zz), k * r.uniform(0.82, 0.98), c, PAPER, 8, cap="b", lit=4)
                block(p, x - 0.035, x + 0.035, y + a - 0.012, y + a, zz - 0.035, zz + 0.035, "#3a2a20", PAPER, "f")
            x += 2 * k
        zz += k * 1.76
        row += 1
    return p


def eyes(p, x, z, r, y, iris, gap=1.12, n=11):
    """Somebody lives in there."""
    for s in (-1, 1):
        p.eye(x + s * r * gap, z, r, y, iris=iris, n=n)
    return p


def fill(p, r, cell, near=True, y=0.10, what=None):
    """Something to put into a compartment."""
    x0, x1, z0, z1 = cell
    w, h = x1 - x0, z1 - z0
    x0, x1 = x0 + 0.04, x1 - 0.04
    k = what or r.choices(("row", "gap", "pile", "parcels", "front", "few", "rolls", "none"), (30, 17, 13, 13, 11, 8, 5 if near else 0, 5))[0]
    if k == "row":
        filed(p, r, x0, x1, z0, min(h * r.uniform(0.80, 0.93), 0.95), y, near)
    elif k == "gap":
        a = x0 + (x1 - x0) * r.uniform(0.40, 0.68)
        hh = min(h * r.uniform(0.74, 0.90), 0.9)
        filed(p, r, x0, a, z0, hh, y, near)
        if r.random() < 0.7:                                             # the next one has slipped
            card(p, M(a + 0.02 + hh * 0.20, y + 0.1, z0, 0, 0, -24), 0.045, hh * 0.86, 0.42, r.choice(PAPERS), sides="flrt")
        if r.random() < 0.5 and x1 - a > 0.5:
            pile(p, r, (a + x1) / 2 + 0.12, z0, min(0.55, (x1 - a) * 0.72), h * r.uniform(0.16, 0.34), y + 0.02, near)
    elif k == "pile":
        n = 2 if w > 1.0 else 1
        for i in range(n):
            ww = w / n
            pile(p, r, x0 + ww * (i + 0.46) + r.uniform(-0.03, 0.03), z0, min(0.62, ww * 0.80), h * r.uniform(0.28, 0.80), y + r.uniform(0, 0.06), near)
    elif k == "parcels":
        x = x0
        while x < x1 - 0.30:
            ww = min(r.uniform(0.38, 0.82), x1 - x)
            hh = h * r.uniform(0.36, 0.80)
            packet(p, r, x + ww / 2, z0, ww * 0.90, hh, 0.5, y + r.uniform(0, 0.10), near=near)
            if r.random() < 0.30 and h - hh > 0.26:
                packet(p, r, x + ww / 2 + r.uniform(-0.04, 0.04), z0 + hh, ww * 0.62, (h - hh) * r.uniform(0.5, 0.8), 0.36, y + 0.08, near=near)
            x += ww + r.uniform(0, 0.12)
    elif k == "front":
        ww = min(w * 0.80, 1.05)
        hh = min(ww * 0.65, h * 0.88)
        ww = hh / 0.65
        x = r.uniform(x0 + ww / 2, max(x0 + ww / 2 + 0.01, x1 - ww / 2))
        card(p, M(x, y + 0.16, z0, r.uniform(-9, 9), r.uniform(6, 15), r.uniform(-2, 2)), ww, hh, 0.03, "#cfb47f", art=r.choice(FRONTS[:4] if r.random() < 0.75 else FRONTS[4:]))
        if w - ww > 0.45:
            filed(p, r, x0, x0 + (w - ww) * 0.7, z0, h * 0.8, y + 0.30, near) if x - ww / 2 - x0 > (w - ww) * 0.5 else None
    elif k == "few":                                                    # nearly nothing: that is the saddest shelf
        for i in range(r.randint(1, 4)):
            x = x0 + 0.06 + i * r.uniform(0.05, 0.10)
            card(p, M(x, y + r.uniform(0, 0.1), z0, 0, 0, -r.uniform(2, 9)), 0.04, h * r.uniform(0.6, 0.82), 0.42, r.choice(PAPERS), sides="flrt")
    elif k == "rolls":
        rolls(p, r, x0, x1, z0, h * 0.86, y + 0.03)
    return p


# --- the shelf ---------------------------------------------------------------------------------------------------------------------------------
def lining(p, y0, y1, z0, z1, color=DEEP, half=1.95):
    """The back of a cupboard and its two cheeks."""
    k = 1 / METRES[WOOD]
    v = [p.bm.verts.new(q) for q in ((-half, y0, z0), (-half, y1, z0), (half, y1, z0), (half, y0, z0), (-half, y0, z1), (-half, y1, z1), (half, y1, z1), (half, y0, z1))]
    for a, b, tone in ((0, 1, 0.9), (1, 2, 1.0), (2, 3, 0.9)):
        q = (v[a], v[b], v[b + 4], v[a + 4])
        w = (v[b].co - v[a].co).length
        face(p, q, shade(color, tone), WOOD, True, ((0, z0 * k), (w * k, z0 * k), (w * k, z1 * k), (0, z1 * k)))
    return p


def carcass(p, zs, cols, th=0.14, deep=0.92, front=WALNUT, inside=DEEP, half=2.19, y=0.0):
    """Boards at the heights zs, uprights between them. cols: for every row where its uprights stand. -> the compartments of every row"""
    for z in zs:
        block(p, -half, half, y, y + deep, z - th / 2, z + th / 2, shade(front, p.rng.uniform(0.94, 1.08)), WOOD, "ftu")
    lining(p, y + 0.02, y + deep, zs[0], zs[-1], inside)
    out = []
    for (a, b), xs in zip(zip(zs, zs[1:]), cols):
        for x in xs:
            block(p, x - 0.04, x + 0.04, y + 0.03, y + deep, a + th / 2, b - th / 2, shade(front, p.rng.uniform(0.84, 0.98)), WOOD, "flr", turned=True)
        e = [-1.93] + list(xs) + [1.93]
        out.append([(e[i] + (0.04 if i else 0), e[i + 1] - (0.04 if i < len(e) - 2 else 0), a + th / 2, b - th / 2) for i in range(len(e) - 1)])
    return out


def drawer(p, r, x0, x1, z0, z1, out=0.0, label=None, color=None):
    """A drawer's front, its rim pressed back, a brass handle, a label."""
    c = shade(color or NUTMEG, r.uniform(0.90, 1.08))
    x0, x1, z0, z1 = x0 + 0.02, x1 - 0.02, z0 + 0.02, z1 - 0.02
    y, b = -0.02 - out, 0.05
    o = [p.bm.verts.new(q) for q in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]
    i_ = [p.bm.verts.new(q) for q in ((x0 + b, y - 0.05, z0 + b), (x1 - b, y - 0.05, z0 + b), (x1 - b, y - 0.05, z1 - b), (x0 + b, y - 0.05, z1 - b))]
    k = 1 / METRES[WOOD]
    u = r.random()
    uv = lambda vs: [(v.co.x * k + u, v.co.z * k) for v in vs]
    face(p, i_, c, WOOD, True, uv(i_))
    for a in range(4):
        q = (o[a], o[(a + 1) % 4], i_[(a + 1) % 4], i_[a])
        face(p, q, shade(c, (0.72, 0.92, 1.25, 1.02)[a]), WOOD, False, uv(q))
    if out > 0:
        block(p, x0, x1, y + 0.001, 0.05, z0, z1, shade(c, 0.8), WOOD, "lru", "lr")
        for _ in range(int((x1 - x0) * 5)):
            x = r.uniform(x0 + 0.05, x1 - 0.1)
            block(p, x, x + 0.05, y + 0.03, 0.05, z1 - 0.12, z1 + r.uniform(0.02, 0.12), r.choice(PAPERS), PAPER, "flrt", "f")
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    wide = x1 - x0
    zz = z0 + (z1 - z0) * (0.30 if label else 0.48)
    block(p, xm - min(0.17, wide * 0.2), xm + min(0.17, wide * 0.2), y - 0.12, y - 0.05, zz - 0.035, zz + 0.035, GILT, TIN, "flrtu", "f")
    if label:
        ink_on(p, label, xm, z0 + (z1 - z0) * 0.66, min(0.20, (z1 - z0) * 0.40), y - 0.066)
    return p


def tag(p, name, x, z, h=0.235, y=-0.035):
    """A brass label screwed to a board."""
    w = h * kit.DECALS[name][4]
    block(p, x - w * 0.49, x + w * 0.49, y + 0.004, y + 0.034, z - h * 0.47, z + h * 0.47, "#8d6426", TIN, "lrtu", "")
    return ink_on(p, name, x, z, h, y)


def ladder(p, x, z0, z1, y0=-0.17, y1=-0.17, w=0.78, color=OAK, step=0.44):
    """A library ladder, its feet at y0, its top at y1."""
    n = max(2, round((z1 - z0) / step))
    at = lambda z: y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    for s in (-1, 1):
        rod(p, (x + s * w / 2, y0, z0), (x + s * w / 2, y1, z1), 0.05, color, WOOD, 4, soft=False, lit=1)
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.6) / n
        block(p, x - w / 2, x + w / 2, at(z) - 0.05, at(z) + 0.06, z - 0.025, z + 0.025, shade(color, 1.1), WOOD, "ftu", "ft")
    return p


SECTOR = lambda deg: "thanks" if 55 < deg % 360 < 128 else ("sorry" if 185 < deg % 360 < 252 else ("love" if 288 < deg % 360 < 345 else ("moon" if deg % 360 < 14 or deg % 360 > 346 else "any")))
COUNT = {k: len([n for n in kit.DECALS if n.startswith("l_%s_" % k)]) for k in ("any", "sorry", "thanks", "love", "moon")}


class Labels:
    """Hands out labels so that none comes twice near by."""
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.bags = {}

    def take(self, deg):
        k = SECTOR(deg)
        if k != "any" and self.r.random() < (0.62 if k == "moon" else 0.28):
            k = "any"
        bag = self.bags.setdefault(k, [])
        if not bag:
            bag += list(range(COUNT[k]))
            self.r.shuffle(bag)
        return "l_%s_%d" % (k, bag.pop())


LABEL = Labels(5)


# --- compartments with a story ---------------------------------------------------------------------------------------------------------------------
BROWN = "#a9814a"


def wrapped(p, m, outline, t=0.16, color=BROWN, strings=(), back=False):
    """Something in brown paper, and one sees at once what it is. strings: from (x, z) to (x, z)."""
    q = Round(3)
    q.sheet(outline, color, t=t, mat=CARD, bevel=0.035, side_mat=PAPER, back=back)
    for (x0, z0), (x1, z1) in strings:
        q.band([(x0, z0), (x1, z1)], 0.03, "#e8d9b2", y=-0.012, closed=False)
    k = p.mark()
    p.add(q)
    for v in p.last:
        v.co = m @ v.co
    return p.group(k)


def tied_tag(p, m, x, z, art="tag_unknown", h=0.20, deg=8):
    """A label on a string."""
    w = h * kit.DECALS[art][4]
    q = m @ M(x, -0.05, z, 0, 0, deg)
    block(p, -w / 2, w / 2, 0, 0.012, 0, h, "#8a6a3c", PAPER, "flrtu", "f", m=q)
    return ink(p, art, q, w, h, -0.014)


def bicycle(p, m, s=1.0):
    P = lambda pts: [(x * s, z * s) for x, z in pts]
    for x in (-0.62, 0.62):
        wrapped(p, m @ Matrix.Translation((0, 0.03, 0)), P(circle(0.40, 14, x, 0.42)), 0.12, shade(BROWN, 0.96), (P(((x - 0.36, 0.30), (x + 0.36, 0.55))), P(((x - 0.20, 0.76), (x + 0.24, 0.10)))))
    spar = lambda a, b, w=0.075: shift([(0, -w), (math.dist(a, b), -w), (math.dist(a, b), w), (0, w)], a[0], a[1], 1, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    for a, b in (((-0.62, 0.42), (-0.22, 0.92)), ((-0.22, 0.92), (0.40, 0.94)), ((-0.62, 0.42), (0.02, 0.36)), ((0.02, 0.36), (0.42, 0.98)), ((0.02, 0.36), (-0.24, 1.04)), ((0.62, 0.42), (0.36, 1.12))):
        wrapped(p, m, P(spar(a, b)), 0.14, BROWN)
    wrapped(p, m, P(rrect(0.36, 0.13, 0.06, -0.26, 1.02)), 0.18, shade(BROWN, 1.08))
    wrapped(p, m, P(rrect(0.40, 0.12, 0.055, 0.28, 1.10)), 0.18, shade(BROWN, 1.08))
    return tied_tag(p, m, 0.30 * s, 0.76 * s)


def guitar(p, m, s=1.0):
    """Lying on its side."""
    o = smooth([(0.0, -0.32), (0.34, -0.36), (0.55, -0.17), (0.72, -0.28), (0.95, -0.24), (1.02, -0.07), (1.75, -0.055), (1.78, -0.10), (2.0, -0.09), (2.0, 0.09), (1.78, 0.10), (1.75, 0.055), (1.02, 0.07), (0.95, 0.24), (0.72, 0.28), (0.55, 0.17), (0.34, 0.36), (0.0, 0.32), (-0.10, 0.0)], 1)
    P = lambda *q: tuple((x * s, z * s) for x, z in q)
    wrapped(p, m, [((x - 0.95) * s, (z + 0.36) * s) for x, z in o], 0.20, BROWN, (P((-0.66, 0.03), (-0.58, 0.69)), P((-0.18, 0.12), (-0.12, 0.60)), P((0.42, 0.30), (0.45, 0.42)), P((-0.98, 0.38), (0.10, 0.35))))
    return tied_tag(p, m, 0.55 * s, 0.02 * s, "tag_guess")


def umbrella(p, m, s=1.0):
    hook = [(0.86 + math.sin(math.radians(a)) * 0.16, 0.19 - math.cos(math.radians(a)) * 0.16) for a in range(20, 200, 30)] + [(0.86 + math.sin(math.radians(a)) * 0.07, 0.19 - math.cos(math.radians(a)) * 0.07) for a in range(170, 0, -34)]
    o = [(-0.95, 0.055), (-0.80, 0.045), (-0.70, 0.02), (0.42, -0.06), (0.52, 0.03), (0.86, 0.03)] + hook + [(0.52, 0.11), (0.42, 0.22), (-0.70, 0.10), (-0.80, 0.075)]
    wrapped(p, m, [(x * s, (z + 0.06) * s) for x, z in o], 0.16, BROWN, (((-0.30 * s, 0.05 * s), (-0.26 * s, 0.19 * s)), ((0.15 * s, 0.02 * s), (0.19 * s, 0.24 * s))))
    return tied_tag(p, m, -0.05 * s, 0.24 * s)


def cactus(p, m, s=1.0):
    """The paper did not stand a chance."""
    P = lambda pts: [(x * s, z * s) for x, z in pts]
    wrapped(p, m, P(rrect(0.46, 1.34, 0.22, 0, 0.22, 4)), 0.30, BROWN, (P(((-0.21, 0.70), (0.21, 0.82))), P(((-0.21, 1.20), (0.21, 1.10)))))
    for sd, z0, z1 in ((-1, 0.62, 1.16), (1, 0.50, 0.94)):
        a = [(sd * 0.18, z0 - 0.10), (sd * 0.50, z0 - 0.10), (sd * 0.60, z0), (sd * 0.60, z1), (sd * 0.50, z1 + 0.09), (sd * 0.40, z1), (sd * 0.40, z0 + 0.12), (sd * 0.18, z0 + 0.12)]
        wrapped(p, m, P(a if sd > 0 else a[::-1]), 0.24, shade(BROWN, 1.06))
    wrapped(p, m, P(((-0.26, 0), (0.26, 0), (0.34, 0.30), (-0.34, 0.30))), 0.36, "#94703e", (P(((-0.28, 0.14), (0.28, 0.14))),))
    r = random.Random(2)
    for _ in range(26):
        x, z = r.uniform(-0.18, 0.18), r.uniform(0.42, 1.48)
        a = m @ Vector((x * s, -0.01, z * s))
        rod(p, a, a + (m.to_3x3() @ Vector((r.uniform(-0.5, 0.5), -1, r.uniform(-0.3, 0.6)))).normalized() * 0.10, 0.010, "#3f5a44", PLASTIC, 3, 0.0, lit=3)
    return tied_tag(p, m, 0.28 * s, 0.32 * s, "tag_guess")


def giraffe(p, m, s=1.0):
    """There is no proof."""
    P = lambda pts: [(x * s, z * s) for x, z in pts]
    neck = [(-0.32, 0), (0.42, 0), (0.24, 0.9), (0.20, 1.75), (0.52, 1.72), (0.86, 1.60), (0.92, 1.74), (0.78, 1.92), (0.34, 2.10), (0.24, 2.30), (0.15, 2.30), (0.16, 2.12), (0.06, 2.12), (0.05, 2.30), (-0.04, 2.30), (-0.05, 2.02), (-0.14, 1.6), (-0.16, 0.9)]
    wrapped(p, m, P(neck), 0.34, BROWN, (P(((-0.20, 0.70), (0.27, 0.86))), P(((-0.14, 1.30), (0.21, 1.18))), P(((0.38, 1.75), (0.42, 2.04))), P(((-0.28, 0.30), (0.36, 0.22)))), True)
    return tied_tag(p, m, 0.66 * s, 1.28 * s, "tag_unknown", 0.34)


def bottle(p, x, y, z, h, color, lie=False):
    """A letter to the sea, still in its bottle."""
    a, b = (Vector((x, y, z + h * 0.16)), Vector((1, 0.25, 0)).normalized()) if lie else (Vector((x, y, z)), Vector((0, 0, 1)))
    for t0, t1, r0, r1 in ((0.0, 0.58, 0.16, 0.16), (0.58, 0.74, 0.16, 0.055), (0.74, 0.94, 0.055, 0.055)):
        rod(p, a + b * h * t0, a + b * h * t1, h * r0, color, PLASTIC, 9, h * r1, cap="a" if t0 == 0 else "", lit=3)
    rod(p, a + b * h * 0.92, a + b * h, h * 0.06, "#cf9f60", CORK, 7, lit=3)
    out = Vector((0, -h * 0.150, 0))
    rod(p, a + b * h * 0.12 + out, a + b * h * 0.50 + out, h * 0.045, "#e4d3a8", PAPER, 5, lit=1)
    return p


def glove(p, m, s=1.0, color="#c4553f"):
    o = [(-0.20, -0.30), (0.17, -0.30), (0.20, -0.06), (0.33, 0.04), (0.43, 0.20), (0.38, 0.28), (0.30, 0.23), (0.19, 0.12), (0.20, 0.22), (0.22, 0.48), (0.17, 0.54), (0.115, 0.49), (0.095, 0.22), (0.075, 0.22),
         (0.08, 0.58), (0.03, 0.64), (-0.025, 0.58), (-0.035, 0.22), (-0.055, 0.22), (-0.075, 0.53), (-0.125, 0.58), (-0.17, 0.52), (-0.15, 0.20), (-0.17, 0.18), (-0.215, 0.38), (-0.265, 0.40), (-0.29, 0.34), (-0.24, 0.02)]
    q = Round(5)
    q.sheet([(x * s, z * s) for x, z in o], color, t=0.05, mat=KNIT, scale=2.4, bevel=0.012)
    q.sheet([(x * s, z * s) for x, z in rrect(0.44, 0.13, 0.04, -0.01, -0.36)], "#e6d3a4", t=0.07, mat=KNIT, scale=2.4, bevel=0.015).move(0, -0.01, 0)
    k = p.mark()
    p.add(q)
    for v in p.last:
        v.co = m @ v.co
    return p.group(k)


def backing(p, c, color):
    """Velvet behind something special."""
    k = 1 / 3.0
    face(p, [p.bm.verts.new(v) for v in ((c[0], 0.80, c[2]), (c[1], 0.80, c[2]), (c[1], 0.80, c[3]), (c[0], 0.80, c[3]))], color, DENIM, True, ((0, 0), ((c[1] - c[0]) * k, 0), ((c[1] - c[0]) * k, (c[3] - c[2]) * k), (0, (c[3] - c[2]) * k)))


def pin_light(p, x, z, y=0.02):
    """A tiny lamp under the board above, for what deserves one."""
    rod(p, (x, y + 0.10, z), (x, y + 0.10, z - 0.05), 0.05, GILT, TIN, 8, 0.07, cap="", soft=False)
    return glim(p, x, y + 0.10, z - 0.06, 0.035, "#ffe0a0", 6.0, 0.8, 6, 3)


def story_glove(p, r, c):
    x = (c[0] + c[1]) / 2
    backing(p, c, "#26336f")
    glove(p, M(x, 0.42, c[2] + 0.40, 0, 8, -6), min(0.98, (c[3] - c[2]) / 1.02))
    rod(p, (x, 0.45, c[2]), (x, 0.45, c[2] + 0.20), 0.03, GILT, TIN, 6)
    pin_light(p, x, c[3])


def story_wrong(p, r, c):
    """It took a whole shelf, and forty years."""
    x = (c[0] + c[1]) / 2
    card(p, M(x, 0.34, c[2], -4, 11, 0), 0.80, 0.52, 0.02, "#d8c9a4", art="old_2")
    pin_light(p, x, c[3], 0.12)


def story_vase(p, r, c):
    x = (c[0] + c[1]) / 2
    puff(p, M(0, 0, c[2]), x - 0.42, x + 0.42, 0.10, 0.72, 0, 0.10, VELVET, DENIM, 0.05)
    k = min(1.0, (c[3] - c[2]) / 0.86)
    prof = [(0.13, 0.10), (0.24, 0.22), (0.27, 0.36), (0.20, 0.50), (0.11, 0.60), (0.10, 0.68), (0.16, 0.75), (0.14, 0.75), (0.08, 0.66)]
    ring(p, [(q * k, c[2] + z * k) for q, z in prof], lambda i, j: None if (i, j) in ((7, 5), (8, 5), (8, 4), (6, 6), (7, 6)) else ("#d9e0e6" if j not in (1, 2) else "#7f9cc4"), PLASTIC, n=12, mid=(x, 0.42), out=True)
    for pts in (((-0.18, 0.26), (-0.08, 0.36), (-0.12, 0.48), (0.0, 0.58)), ((0.06, 0.20), (0.02, 0.34), (0.14, 0.42)), ((-0.08, 0.36), (0.02, 0.34))):      # glue
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            f = lambda u, v: Vector((x + u * k, 0.42 - math.sqrt(max(0.27 ** 2 - u * u, 0.001)) * k - 0.012 + (0.05 if v > 0.45 else 0), c[2] + v * k))
            rod(p, f(x0, z0), f(x1, z1), 0.010, GILT, TIN, 3, cap="", lit=1)
    for i in range(3):
        block(p, x + 0.40 + 0.05 * i, x + 0.44 + 0.05 * i, 0.20 + 0.06 * i, 0.25 + 0.06 * i, c[2], c[2] + 0.02, "#d9e0e6", PLASTIC, "ftr", "t")


def story_sea(p, r, c):
    x = c[0] + 0.24
    for h, col, lie in ((0.72, "#7fb8a4", False), (0.56, "#6f9fb5", False), (0.70, "#a4b87f", True), (0.64, "#7fb8a4", False), (0.50, "#c98f62", False), (0.72, "#6f9fb5", False)):
        if x + (0.62 if lie else 0.16) > c[1]:
            break
        bottle(p, x, r.uniform(0.28, 0.48), c[2], min(h, (c[3] - c[2]) * 0.9), col, lie)
        x += 0.80 if lie else r.uniform(0.27, 0.40)


def story_tickets(p, r, c):
    x, z = (c[0] + c[1]) / 2, c[2] + (c[3] - c[2]) * 0.38
    backing(p, c, "#7b2f2a")
    for s, d in ((-1, 9), (1, -7)):
        card(p, M(x + s * 0.20, 0.50 - 0.02 * s, z + 0.03 * s, 0, 0, d), 0.50, 0.25, 0.012, "#c98f7c", art="ticket", sides="flrtu")
    rod(p, (x, 0.50, z + 0.24), (x, 0.42, z + 0.24), 0.03, GILT, TIN, 8)
    pin_light(p, x, c[3])


def story_eyes(p, r, c):
    """No stamp, no address. But they have seen you."""
    x = c[0] + 0.05
    for i, (w, h, col, iris) in enumerate(((0.72, 0.62, "#a9814a", "#3f8f6a"), (0.52, 0.44, "#7d8c8a", "#c98f3f"), (0.80, 0.70, "#b98f56", "#6a4a9c"), (0.60, 0.50, "#a0705a", "#3f7fa8"))):
        if x + w > c[1]:
            break
        h = min(h, (c[3] - c[2]) * 0.86)
        packet(p, r, 0, 0, w, h, 0.5, m=M(x + w / 2, 0.14, c[2]), color=col)
        eyes(p, x + w / 2, c[2] + h * 0.60, min(0.105, h * 0.17), 0.12, iris, 1.15, 14)
        x += w + 0.10


def story_nest(p, r, c):
    """Somebody has moved in: strips of old letters, and two eggs of silver paper."""
    x = (c[0] + c[1]) / 2
    for i in range(34):
        a, k = math.radians(r.uniform(0, 360)), r.uniform(0.22, 0.36)
        q = Vector((x + math.cos(a) * k, 0.42 + math.sin(a) * k * 0.8, c[2] + r.uniform(0.02, 0.18)))
        d = Vector((-math.sin(a), math.cos(a), r.uniform(-0.25, 0.35))).normalized()
        block(p, -0.03, 0.03, -0.004, 0.004, -0.17, 0.17, r.choice(PAPERS), PAPER, "fblr", "fb", m=Matrix.Translation(q) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4())
    for u, v in ((-0.07, 0.40), (0.09, 0.45)):
        q = Round(4)
        q.ball(0.10, "#dfe4ee", n=9, rings=6, mat=FOIL, squash=1.3)
        p.add(q, x + u, v, c[2] + 0.17)


mid_of = lambda c: (c[0] + c[1]) / 2
# bay -> (row, compartment) -> what is in it and what the label says. Down on the floor, then beside the gallery
LOW_STORIES = {0: {(0, 0): (story_sea, "l_any_12"), (1, 1): (story_sea, None)}, 7: {(1, 0): (story_eyes, "l_any_4"), (0, 2): (story_nest, None)}, 9: {(0, 1): (story_glove, "l_any_13")},
               15: {(1, 0): (story_vase, "l_sorry_4"), (0, 2): (story_eyes, "l_any_4")}, 17: {(0, 0): (story_wrong, "l_sorry_5")}, 20: {(1, 1): (story_tickets, "l_love_5"), (0, 0): (story_eyes, "l_any_11")}, 24: {(1, 1): (story_eyes, "l_any_4")}}
MID_STORIES = {4: {(1, 0): (lambda p, r, c: guitar(p, M(mid_of(c), 0.16, c[2], -4), min(1.0, (c[1] - c[0]) / 2.15)), None)}, 
               9: {(0, 0): (lambda p, r, c: bicycle(p, M(mid_of(c), 0.22, c[2], 5), min(1.08, (c[3] - c[2]) / 1.25, (c[1] - c[0]) / 2.1)), None)}, 14: {(0, 0): (lambda p, r, c: cactus(p, M(mid_of(c), 0.24, c[2], -8), min(0.86, (c[3] - c[2]) / 1.6)), None), (0, 1): (story_wrong, "l_sorry_5")},
               16: {(1, 1): (story_nest, None)}, 18: {(1, 0): (lambda p, r, c: umbrella(p, M(mid_of(c), 0.16, c[2], 4), min(1.0, (c[1] - c[0]) / 2.1)), None)}, 21: {(0, 0): (story_tickets, "l_love_5")},
               0: {(2, 0): (story_eyes, "l_moon_1")}, 25: {(2, 1): (story_nest, None)}, 10: {(2, 0): (story_eyes, "l_any_9")}}


def shelve(p, r, cells, deg, stories, share):
    """Fill every compartment, and label some."""
    for j, row in enumerate(cells):
        for k, c in enumerate(row):
            fn, lab = stories.get((j, k), (None, None))
            if fn:
                fn(p, r, c)
            else:
                fill(p, r, c)
                if r.random() < share and c[1] - c[0] > 0.8:
                    lab = LABEL.take(deg)
            if lab:
                tag(p, lab, mid_of(c), c[2] - 0.07)
    return p


def low_bays():
    """Down on the floor: drawers, a ledge to lean on, open shelves above it."""
    for i in range(N):
        deg = ang(i)
        if i in (12, 13):                                               # here is the door
            continue
        r = random.Random(100 + i)
        p = Round(100 + i)
        style = (i * 5 + 1) % 4
        # drawers
        cols = (3, 4, 2, 3)[style]
        rows_ = (2, 2, 1, 2)[style]
        block(p, -2.19, 2.19, 0.0, 0.3, F + 0.30, 8.46, EBONY, WOOD, "f")
        for a in range(cols):
            for b in range(rows_):
                w, h = 3.84 / cols, 1.06 / rows_
                x, z = -1.92 + w * a, F + 0.36 + h * b
                lab = LABEL.take(deg) if (b == rows_ - 1 and (a + i) % 2 == 0) else None
                drawer(p, r, x, x + w, z, z + h, 0.13 if r.random() < 0.10 and b else 0.0, lab)
        block(p, -2.19, 2.19, -0.15, 0.1, 8.46, 8.58, shade(WALNUT, 1.15), WOOD, "ftu")
        # shelves
        zs = ((8.62, 9.72, 10.88), (8.62, 9.36, 10.10, 10.88), (8.62, 9.80, 10.88), (8.62, 9.50, 10.20, 10.88))[style]
        cs = (((-0.65, 0.64), (-0.65, 0.64)), ((-0.96, 0.0, 0.96), (-0.96, 0.0, 0.96), (-0.96, 0.0, 0.96)), ((0.35,), (-0.9, 0.35)), ((0.0,), (-0.64, 0.64), (-0.64, 0.64)))[style]
        if i == 25:                                                     # its middle is taken, see reserved()
            lining(p, 0.02, 0.92, 8.62, 10.88)
            for s in (-1, 1):
                x0, x1 = sorted((s * 1.17, s * 2.19))
                for z in (8.62, 9.36, 10.10, 10.88):
                    block(p, x0, x1, 0.0, 0.92, z - 0.07, z + 0.07, shade(WALNUT, r.uniform(0.94, 1.08)), WOOD, "ftu")
                block(p, s * 1.21 - 0.04, s * 1.21 + 0.04, 0.03, 0.92, 8.62, 10.88, shade(WALNUT, 0.9), WOOD, "flr", turned=True)
                x0, x1 = sorted((s * 1.25, s * 1.93))
                for a, b, what in ((8.69, 9.29, "row"), (9.43, 10.03, "pile" if s < 0 else "front"), (10.17, 10.81, "gap")):
                    fill(p, r, (x0, x1, a, b), what=what)
            block(p, -1.2, 1.2, 0.0, 0.5, 10.60, 10.95, WALNUT, WOOD, "f")
        else:
            shelve(p, r, carcass(p, zs, cs), deg, LOW_STORIES.get(i, {}), 0.50)
        yield put(p, deg)


def mid_bays():
    """Beside the gallery, and above the bare wall in the east."""
    for i in range(N):
        deg = ang(i)
        r = random.Random(200 + i)
        p = Round(200 + i)
        style = (i * 3) % 5
        block(p, -2.19, 2.19, -0.08, 0.03, G - 0.02, G + 0.285, WALNUT, WOOD, "ft")
        block(p, -2.19, 2.19, 0.03, 0.10, G + 0.02, G + 0.30, EBONY, WOOD, "f")
        zs = ((11.95, 13.10, 14.14, 15.14), (11.95, 12.75, 13.55, 14.35, 15.14), (11.95, 13.50, 15.14), (11.95, 12.90, 14.30, 15.14), (11.95, 12.98, 14.02, 15.14))[style]
        cs = {0: ((-0.65, 0.64), (0.0,), (-0.65, 0.64)), 1: ((-0.96, 0.0, 0.96),) * 4, 2: ((0.2,), (-0.65, 0.64)),
              3: ((-0.65, 0.64), (-0.5,), (-0.96, 0.0, 0.96)), 4: ((0.3,), (-0.65, 0.64), (-0.3,))}[style]
        shelve(p, r, carcass(p, zs, cs), deg, MID_STORIES.get(i, {}), 0.40)
        yield put(p, deg)


def arcade():
    """The storey of arches: rows and rows of letters behind them."""
    for i in range(N):
        r = random.Random(300 + i)
        p = Round(300 + i)
        z0, z1 = 18.1, 23.4
        hole = [(-1.62, z0 + 0.25), (1.62, z0 + 0.25), (1.62, 21.35)] + arc(1.62, 0, 180, 10, 0, 21.35)[1:-1] + [(-1.62, 21.35)]
        p.sheet(rect(4.38, z1 - z0, 0, z0), shade(WALNUT, r.uniform(0.95, 1.06)), t=0.20, mat=WOOD, holes=[hole], bevel=0.07, turned=True)
        tubey = [(x, z) for x, z in arc(1.78, 0, 180, 12, 0, 21.35)]
        p.band([(1.78, z0 + 0.25)] + tubey + [(-1.78, z0 + 0.25)], 0.09, GILT, y=-0.02, closed=False, mat=FOIL)
        for s in (-1, 1):
            p.sheet(star(0.25, 0.11, 5, s * 1.72, 22.95), FOILY, t=0, mat=FOIL).move(0, -0.03, 0)
        p.box(0.42, 0.18, 0.62, GILT, mat=TIN, taper=1.25, bottom=True).move(0, -0.05, 22.82)
        zs = [z0 + 0.22, 19.20, 20.12, 21.04, 21.96, 23.2]
        for z in zs[:-1]:
            block(p, -1.75, 1.75, 0.22, 1.05, z - 0.06, z + 0.06, shade(NUTMEG, r.uniform(0.9, 1.05)), WOOD, "fu")
        lining(p, 0.18, 1.05, z0, z1, DEEP, 1.72)
        block(p, -1.75, 1.75, 0.18, 1.06, 23.12, 23.3, DEEP, WOOD, "u")
        for j, (a, b) in enumerate(zip(zs, zs[1:])):
            half = 1.62 if j < 3 else (1.45 if j == 3 else 0.95)
            t = r.random()
            if t < 0.74:
                x = -half
                while x < half - 0.3:
                    w = min(r.uniform(0.7, 1.9), half - x)
                    filed(p, r, x, x + w, a + 0.06, min(0.80, b - a - 0.14) * r.uniform(0.82, 1.0), 0.30, False)
                    x += w + (r.uniform(0.15, 0.5) if r.random() < 0.45 else 0.02)
            else:
                fill(p, r, (-half, half, a + 0.06, b - 0.06), False, 0.30, r.choice(("parcels", "pile", "gap")))
        yield put(p, ang(i))


def attic():
    """Big compartments, for what did not fit in anywhere."""
    for i in range(N):
        r = random.Random(400 + i)
        p = Round(400 + i)
        style = (i * 7) % 3
        zs = ((23.95, 26.2, 28.45), (23.95, 25.4, 27.0, 28.45), (23.95, 26.9, 28.45))[style]
        cs = (((0.0,), (0.0,)), ((-0.65, 0.65), (0.0,), (-0.65, 0.65)), ((0.0,), (-0.96, 0.0, 0.96)))[style]
        for k, row in enumerate(carcass(p, zs, cs, 0.18)):
            for n, c in enumerate(row):
                odd = {(2, 0): giraffe, (8, 0): bicycle, (11, 1): giraffe, (23, 0): bicycle, (17, 1): cactus, (5, 0): cactus, (20, 1): giraffe}.get((i, n))
                if odd and c[3] - c[2] > 1.6 and k == 0:
                    s = (c[3] - c[2]) / {giraffe: 2.36, bicycle: 1.30, cactus: 1.62}[odd]
                    s = min(s, (c[1] - c[0]) / {giraffe: 1.30, bicycle: 2.10, cactus: 1.24}[odd])
                    odd(p, M(mid_of(c) - (0.30 * s if odd is giraffe else 0), 0.10, c[2], 4), s)
                elif c[3] - c[2] > 1.6:                                   # trunks and tall things
                    x = c[0] + 0.1
                    while x < c[1] - 0.5:
                        w = min(r.uniform(0.6, 1.2), c[1] - 0.05 - x)
                        h = r.uniform(0.6, 1.5)
                        packet(p, r, x + w / 2, c[2], w * 0.92, h, 0.7, 0.08, near=False)
                        if h < 1.1 and r.random() < 0.7:
                            packet(p, r, x + w / 2, c[2] + h, w * 0.7, r.uniform(0.3, 0.6), 0.5, 0.14, near=False)
                        x += w + r.uniform(0.02, 0.2)
                else:
                    fill(p, r, c, False, 0.08)
        yield put(p, ang(i))


def loft():
    """The highest shelves: small holes, one light letter in each."""
    for i in range(N):
        r = random.Random(500 + i)
        p = Round(500 + i)
        zs = [28.95 + 0.86 * k for k in range(6)]
        for row in carcass(p, zs, ((-1.16, -0.39, 0.39, 1.16),) * 5, 0.11, 0.7):
            for c in row:
                t = r.random()
                w, h = c[1] - c[0], c[3] - c[2]
                if t < 0.46:
                    filed(p, r, c[0] + 0.03, c[0] + w * r.uniform(0.5, 0.98), c[2], h * r.uniform(0.75, 0.95), 0.07, False)
                elif t < 0.80:
                    card(p, M(c[0] + w / 2, 0.10, c[2], r.uniform(-8, 8), 9, r.uniform(-6, 6)), w * 0.86, h * r.uniform(0.60, 0.74), 0.03, r.choice(PAPERS), sides="f", art=r.choice(FRONTS) if t < 0.62 else None)
        yield put(p, ang(i))


def uprights():
    """At every joint a ruler, as tall as the tower."""
    for i in range(N):
        deg = STEP * i
        p = Round(600 + i)
        low = F if i != 13 else 12.6
        for k, (a, b) in enumerate(((low, 11.1), (11.6, 15.42), (18.0, 23.45), (23.85, 28.55), (28.9, 33.25))):
            if i == 13 and k == 0:
                continue
            w = 0.27
            block(p, -w, w, -0.16, 0.3, a, b, shade(NUTMEG, 1.02), WOOD, "flr", turned=True)
            block(p, -w - 0.05, w + 0.05, -0.20, 0.3, a, a + 0.34, WALNUT, WOOD, "flrt", "f")
            block(p, -w - 0.05, w + 0.05, -0.20, 0.3, b - 0.22, b, WALNUT, WOOD, "flru", "f")
            if b - a > 3:
                ink(p, "ruler", M(0, -0.16, a + 0.36), 0.52, b - a - 0.60, -0.018)
        # a lamp where the storeys meet
        rod(p, (0, -0.64, 17.60), (0, -0.74, 17.52), 0.05, GILT, TIN, 6, 0.09, cap="")
        glim(p, 0, -0.78, 17.48, 0.10, GLOW, 5.0, 0.8, 6, 3)
        for z, y in ((23.90, -0.44), (28.96, -0.44)):
            rod(p, (0, y, z - 0.01), (0, y, z + 0.10), 0.07, GILT, TIN, 6)
            glim(p, 0, y, z + 0.21, 0.13, GLOW, 5.0, 0.8, 6, 3)
        if i % 2 and i != 13:
            sconce(p, 14.52)
            if i in (1, 3, 23, 25):
                sconce(p, 10.52)
        yield put(p, deg, MR / math.cos(math.pi / N))


def sconce(p, z):
    """A small reading lamp on an arm, green glass, brass rim."""
    rod(p, (0, -0.16, z - 0.10), (0, -0.20, z - 0.10), 0.09, GILT, TIN, 8, soft=False)
    pipe(p, [(0, -0.18, z - 0.10), (0, -0.40, z - 0.04), (0, -0.52, z + 0.08), (0, -0.60, z + 0.04)], 0.022, GILT, TIN, 5)
    ring(p, [(0.25, z - 0.20), (0.22, z - 0.08), (0.12, z + 0.02), (0.03, z + 0.06)], ["#2f9a63", "#2f9a63", "#37ad70"], PLASTIC, n=12, mid=(0, -0.60), out=True, soft=True)
    ring(p, [(0.24, z - 0.20), (0.21, z - 0.08), (0.11, z + 0.01), (0.0001, z + 0.03)], "#f3efc8", PLASTIC, n=12, mid=(0, -0.60), soft=True)
    glim(p, 0, -0.60, z - 0.13, 0.07, "#ffe0a0", 5.0, 0.8, 6, 3)
    p.halo(0, z - 0.02, 0.62, "#3ddc84", -0.60, power=0.14, phase=calm(p.rng))
    return p


def cornices():
    """Between the storeys: ledges of corrugated board, and the blue band with what is to be said."""
    p = Round(1)
    dark, lip = shade(WALNUT, 0.92), shade(NUTMEG, 1.05)
    # the plinth, and the ledge at the height of the gallery (without the door)
    ring(p, [(17.90, F - 0.05), (17.90, F + 0.30), (18.02, F + 0.30)], [EBONY, WALNUT], i0=14, i1=38)
    ring(p, [(18.03, 10.90), (18.03, 11.62)], dark, i0=14, i1=38)
    for a, b in ((22, 30), (11, 12), (14, 15)):
        ring(p, [(18.0, 10.94), (17.72, 10.98), (17.72, 11.10), (17.60, 11.14), (17.60, 11.52), (17.60, 11.585), (18.2, 11.585)], [dark, lip, dark, CORE, lip, dark], (WOOD, WOOD, WOOD, EDGE, WOOD, WOOD), a, b)
    yield p
    p = Round(4)                                                          # brass rails: ladders hang on two of them, she rides on the others
    rail_ = lambda r_, z, k, a=0, b=N: [p.wire([Vector(pos(STEP * i, r_ / math.cos(math.pi / N), z)) for i in range(u, v + 1)], k, GILT, TIN, k=5) for u, v in ((a, (a + b) // 2), ((a + b) // 2, b))]
    rail_(17.86, F + 3.42, 0.032, 14, 38)
    rail_(17.86, G + 3.42, 0.032)
    for r_, z in ((17.00, 18.10), (17.78, 18.13)):
        rail_(r_, z, 0.045)
    for i in range(N * 2):
        block(p, -0.05, 0.05, 16.96, 17.60, 17.98, 18.06, GILT, TIN, "flru", "f", m=Matrix.Translation((MX, MY, 0)) @ Matrix.Rotation(math.radians(STEP * i / 2 - 90), 4, "Z"))
    yield p
    p = Round(2)
    ring(p, [(18.0, 15.20), (17.82, 15.28), (17.62, 15.38), (17.46, 15.42), (17.46, 15.76), (17.46, 15.84), (17.88, 15.84)], [dark, lip, dark, CORE, lip, dark], (WOOD, WOOD, WOOD, EDGE, WOOD, WOOD))
    ring(p, [(17.88, 15.84), (17.88, 17.58)], lambda i, j: shade(NIGHT, 1.0 if i % 2 else 1.12), CARD)
    ring(p, [(17.88, 17.58), (17.62, 17.64), (17.46, 17.70), (17.46, 18.02), (17.46, 18.10), (18.1, 18.10)], [GILT, dark, CORE, lip, dark], (TIN, WOOD, EDGE, WOOD, WOOD))
    yield p
    p = Round(3)
    for z in (23.40, 28.46):
        ring(p, [(18.0, z), (17.70, z + 0.08), (17.56, z + 0.12), (17.56, z + 0.42), (17.56, z + 0.50), (18.1, z + 0.50)], [dark, lip, CORE, lip, dark], (WOOD, WOOD, EDGE, WOOD, WOOD))
    # the last one carries the dome
    ring(p, [(18.0, 33.20), (17.70, 33.30), (17.70, 34.25)], [dark, NIGHT], (WOOD, CARD))
    ring(p, [(17.70, 34.25), (17.40, 34.32), (17.40, 34.62), (17.40, 34.70), (18.0, 34.70)], [GILT, CORE, lip, dark], (TIN, EDGE, WOOD, WOOD))
    yield p


def bend(p, deg, r):
    """What was written along x now runs along the flat boards of the round wall, clockwise. y goes into the wall."""
    for v in p.last:
        a = deg - math.degrees(v.co.x / r)
        c = (math.floor(a / STEP) + 0.5) * STEP
        q = r / math.cos(math.radians(a - c)) + v.co.y
        v.co = Vector(pos(a, q, v.co.z))
    return p


def sayings():
    """In golden letters round the tower. Coming in, one reads it left and right of the tube; the other half is for those who turn round."""
    r_ = 17.76
    for k, (body, side, size) in enumerate((("Nothing is lost.", 19.5, 1.72), ("It is only on its way.", -19.5, 1.72), ("The lighter the heart,", 160, 1.42), ("the higher the shelf.", -160, 1.42))):
        p = Round(40 + k)
        p.text(body, size, FOILY, t=0.11, font="Shrikhand-Regular", y=0.055, z=16.30 + (1.72 - size) * 0.35, res=1, mat=FOIL, edge_col="#9a6a22")
        wide = math.degrees((max(v.co.x for v in p.last) - min(v.co.x for v in p.last)) / r_)
        yield bend(p, side + math.copysign(wide / 2, side) * (1 if abs(side) < 90 else -1), r_)
    p = Round(45)
    for deg in (90, 270, 0):
        for off, big in ((0, 0.52), (6, 0.27), (-6, 0.27)):
            p.sheet(star(big, big * 0.43, 5, 0, 16.70), FOILY, t=0.05, mat=FOIL).move(0, -0.05, 0).turn(deg + off - 90, "Z").move(*pos(deg + off, 17.80, 0))
    yield p


def L(deg, x, y, z=0.0):
    """A spot in the frame of somebody who looks from the tube in one direction: x to the right (clockwise), y away from the tube."""
    a = math.radians(deg)
    return Vector((MX + math.cos(a) * y + math.sin(a) * x, MY + math.sin(a) * y - math.cos(a) * x, z))


# --- the sky inside, and the hatch ------------------------------------------------------------------------------------------------------------------------
DOME = [(9.30 + 8.25 * math.cos(math.radians(90 * j / 6)), 34.70 + 11.90 * math.sin(math.radians(90 * j / 6))) for j in range(7)]
DOME_RUN = [0.0]
for (_r0, _z0), (_r1, _z1) in zip(DOME, DOME[1:]):
    DOME_RUN.append(DOME_RUN[-1] + math.hypot(_r1 - _r0, _z1 - _z0))


def on_dome(deg, up, lift=0.05):
    """A spot on the painted sky: up metres above its lower rim. -> place, to the right, upwards"""
    j = max(k for k in range(6) if DOME_RUN[k] <= max(0.0, up) + 1e-6)
    (r0, z0), (r1, z1) = DOME[j], DOME[j + 1]
    l = DOME_RUN[j + 1] - DOME_RUN[j]
    t = (up - DOME_RUN[j]) / l
    c = (math.floor(deg / STEP) + 0.5) * STEP
    r = (r0 + (r1 - r0) * t)
    q = r / math.cos(math.radians(deg - c))
    a = math.radians(c)
    right = Vector((math.sin(a), -math.cos(a), 0))
    out = Vector((math.cos(a), math.sin(a), 0))
    high = (out * (r1 - r0) + Vector((0, 0, z1 - z0))) / l
    n = high.cross(right) * -1.0                                        # towards the middle
    return Vector(pos(deg, q, z0 + (z1 - z0) * t)) + n * lift, right, high


def sky_shape(p, deg, up, pts, color, mat=FOIL, lift=0.05):
    """A flat shape glued to the sky, x to the right, y up."""
    o, right, high = on_dome(deg, up, lift)
    vs = [p.bm.verts.new(o + right * x + high * y) for x, y in pts]
    face(p, vs, color, mat, True, [(x / 7, y / 7) for x, y in pts])
    return p


SIGNS = (                                                               # what postmen see in the stars: corners, and which are joined
    (((-3, -2), (3, -2), (3, 2), (-3, 2), (0, -0.2)), ((0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (4, 2))),
    (((3.4, 0.5), (-3.0, 2.2), (-1.5, 0.2), (-2.3, -2.0), (-0.4, -0.5)), ((0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 0))),
    (((-1.3, -2.6), (1.1, -2.6), (1.3, -0.2), (2.6, 0.7), (2.1, 1.4), (1.0, 0.8), (0.9, 2.5), (0.1, 2.8), (-0.8, 2.6), (-1.5, 1.8), (-1.5, 0)), tuple((i, (i + 1) % 11) for i in range(11))),
    (((-3.0, -1.4), (3.0, -1.4), (3.0, -0.7), (-2.4, -0.7), (-2.7, 0.3), (2.6, 2.0), (3.1, 1.2)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3), (0, 4))),
    (((-3, 0.3), (-2.1, 1.9), (0, 2.7), (2.1, 1.9), (3, 0.3), (0, 0.5), (0, -2.0), (0.6, -2.7), (1.2, -2.0)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (5, 6), (6, 7), (7, 8))),
    (((-1.0, -2.8), (-0.7, 2.8), (1.0, -2.8), (0.7, 2.8), (-0.9, -1.5), (0.9, -1.5), (-0.84, 0.0), (0.84, 0.0), (-0.77, 1.5), (0.77, 1.5)), ((0, 4), (4, 6), (6, 8), (8, 1), (2, 5), (5, 7), (7, 9), (9, 3), (4, 5), (6, 7), (8, 9))),
)


def heaven():
    """The dome: a sky of painted board, ribs of gold, stars of foil, six constellations for postmen, and the phases of the Moon round its foot."""
    p = Round(50)
    blue = lambda i, j: shade(mix("#24327e", "#10163e", j / 5.0), 1.0 if i % 2 else 1.10)
    ring(p, DOME, blue, CARD)
    yield p
    p = Round(51)
    for i in range(N):                                                   # ribs: the lines that lead up
        deg = STEP * i
        a = math.radians(deg)
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((math.sin(a), -math.cos(a), 0))
        rows = []
        for r, z in DOME:
            o = Vector((MX, MY, z)) + out * (r / math.cos(math.pi / N) + 0.02)
            wide = 0.05 + 0.10 * r / 18.0
            rows.append([p.bm.verts.new(q) for q in (o - side * wide, o - out * 0.13 - Vector((0, 0, 0.05)), o + side * wide)])
        for u, v in zip(rows, rows[1:]):
            for k in (0, 1):
                face(p, (u[k], u[k + 1], v[k + 1], v[k]), shade(GILT, 1.12 if k else 0.92), TIN, True, ((0, 0), (0.1, 0), (0.1, 0.4), (0, 0.4)))
    yield p
    p = Round(52)
    r = random.Random(9)
    busy = []
    for k, (pts, lines) in enumerate(SIGNS):
        deg, up = 30 + 60 * k, 6.4
        s = 0.92
        at = lambda q, lift=0.09: on_dome(deg - math.degrees(q[0] * s / 14.5), up + q[1] * s, lift)
        for a, b in lines:
            A, B = at(pts[a], 0.12)[0], at(pts[b], 0.12)[0]
            d = (B - A).normalized()
            A, B = A + d * 0.42, B - d * 0.42
            w = d.cross((Vector((MX, MY, 30)) - (A + B) / 2).normalized()).normalized() * 0.045
            q = [p.bm.verts.new(v) for v in (A - w, B - w, B + w, A + w)]
            f = face(p, q, "#e6c878", PAPER, True, ((0, 0), (1, 0), (1, 0.1), (0, 0.1)))
            f.normal_update()
            if f.normal.dot(Vector((MX, MY, 30)) - A) < 0:
                f.normal_flip()
        for q in pts:
            sky_shape(p, deg - math.degrees(q[0] * s / 14.5), up + q[1] * s, star(0.44, 0.17, 5), FOILY, lift=0.10)
            c = at(q, 0.20)[0]
            glim(p, c.x, c.y, c.z, 0.085, "#ffe9bd", 6.0, 0.7, 5, 3)
            busy.append((deg - math.degrees(q[0] * s / 14.5), up + q[1] * s))
        o, right, high = on_dome(deg, up - 3.7, 0.08)
        name = "sign_%d" % k
        h = 0.95
        w = h * kit.DECALS[name][4]
        u0, v0, u1, v1, _ = kit.DECALS[name]
        vs = [p.bm.verts.new(o + right * x + high * y) for x, y in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]
        face(p, vs, KRAFT, PRINT, True, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    n = 0
    while n < 150:                                                       # all the others
        deg, up = r.uniform(0, 360), r.uniform(0.7, DOME_RUN[-1] - 0.7) ** 1.0
        if any(abs((deg - a + 180) % 360 - 180) < 4.6 and abs(up - b) < 1.0 for a, b in busy) or abs((deg / STEP) % 1 - 0.5) > 0.42:
            continue
        k = r.choice((0.12, 0.14, 0.17, 0.20, 0.27, 0.36))
        sky_shape(p, deg, up, shift(star(k, k * 0.42, 5 if k > 0.15 else 4), 0, 0, 1, r.uniform(0, 70)), r.choice((FOILY, FOILY, "#fff0c0", "#cfd8ff")), FOIL if k > 0.16 else PAPER)
        busy.append((deg, up))
        n += 1
    for i in range(N):                                                    # the Moon grows and wanes round the tower, full in the east
        q = Round(700 + i)
        z, k = 33.78, 0.37
        ph = ((i + 0.5) / N + 0.5) % 1.0                                  # 0 new, 0.5 full
        q.sheet(circle(k + 0.05, 16, 0, z), GILT, t=0, mat=TIN).move(0, -0.02, 0)
        q.sheet(circle(k, 16, 0, z), "#f0e2bd", t=0, mat=PAPER).move(0, -0.035, 0)
        if abs(ph - 0.5) > 0.03:
            s = 1 if ph < 0.5 else -1                                      # which side is dark
            c = math.cos(math.tau * ph)                                    # 1 new .. -1 full
            limb = [(-s * math.cos(math.radians(a)) * k, z + math.sin(math.radians(a)) * k) for a in range(-90, 91, 20)]
            term = [(s * c * math.cos(math.radians(a)) * k, z + math.sin(math.radians(a)) * k) for a in range(90, -91, -20)]
            q.sheet(limb + term[1:-1], "#26306a", t=0, mat=PAPER).move(0, -0.05, 0)
        yield put(q, ang(i), 17.70)
    yield p


def hatch():
    """The ring of the iris: brass, a crown of cogs, eight hinges, and a line of light round the Moon."""
    p = Round(55)
    ring(p, [(9.42, 46.62), (9.30, 46.36), (8.62, 46.28), (8.40, 46.44), (8.40, 47.36), (8.90, 47.46), (9.6, 47.46)], [GILT, "#b98a35", GILT, shade(GILT, 0.9), "#4b5690", "#4b5690"], TIN, n=52, soft=False)
    yield p
    p = Round(56)
    for i in range(48):
        a = 360 * i / 48
        block(p, -0.17, 0.17, 8.98, 9.26, 46.16, 46.36, shade(GILT, 0.95), TIN, "flrbu", "u", m=Matrix.Translation((MX, MY, 0)) @ Matrix.Rotation(math.radians(a), 4, "Z"))
    for i in range(8):
        a = 45 * i + 22.5
        x, y, _ = pos(a, 8.72)
        rod(p, (x, y, 46.34), (x, y, 45.98), 0.36, "#4b5690", TIN, 10, 0.30, soft=False)
        rod(p, (x, y, 46.0), (x, y, 45.86), 0.17, FOILY, TIN, 6, soft=False)
        x2, y2, _ = pos(a + 9, 10.6)
        rod(p, (x, y, 46.10), (x2, y2, 46.05), 0.09, "#c9d0e6", TIN, 6)
    yield p
    p = Round(57)
    tube(p, [Vector(pos(360 * i / 56, 8.98, 46.02)) for i in range(56)], MOONL, 0.07, True, 6)
    tube(p, [Vector(pos(360 * i / 78, 17.72, 34.90)) for i in range(78)], "#ffb23e", 0.09, True, 5)
    yield p
    yield air()


# --- the floor: one stands on a map of the Moon -------------------------------------------------------------------------------------------------------------
def ground_():
    r = random.Random(12)
    p = Round(60)
    tones = {}
    ring(p, [(10.42 + (18.35 - 10.42) * j / 7, F) for j in range(8)], lambda i, j: tones.setdefault((i, j), shade("#6b4733" if (i + j) % 2 else "#744e38", r.uniform(0.92, 1.08))), WOOD)
    yield p
    p = Round(61)
    ring(p, [(10.10, F + 0.006), (10.52, F + 0.006)], GILT, TIN, n=52)          # a little over its neighbours: they have fewer corners
    ring(p, [(8.93, F), (10.13, F)], lambda i, j: shade("#26336f", 1.0 if i % 2 else 1.07), WOOD, n=52)
    ring(p, [(8.60, F + 0.006), (8.97, F + 0.006)], lambda i, j: "#d8c592" if i % 2 else "#3a2a22", PAPER, n=72)
    ring(p, [(8.52, F), (8.62, F)], GILT, TIN, n=52)
    ring(p, [(3.6, F), (6.0, F), (8.52, F)], lambda i, j: shade("#b7a274", 1.0 + 0.025 * math.sin(i * 1.7 + j)), PAPER, n=52)
    yield p
    p = Round(62)
    for i in range(N):                                                    # here the lines begin
        block(p, -0.055, 0.055, 10.42, 18.1, F - 0.01, F + 0.012, GILT, TIN, "t", m=Matrix.Translation((MX, MY, 0)) @ Matrix.Rotation(math.radians(STEP * i - 90), 4, "Z"))
    lay = lambda deg, pts, z, color, mat=WOOD: face(p, [p.bm.verts.new(L(deg, x, y, F + z)) for x, y in (pts if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1])], color, mat, True, [(x / 1.7, y / 1.7) for x, y in (pts if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1])])
    for k in range(8):                                                    # the points of the compass
        deg, far, wide = 45 * k, 12.4 if k % 2 == 0 else 11.8, 0.62 if k % 2 == 0 else 0.42
        lay(deg, [(0, 10.42), (wide, 10.42), (0, far)], 0.016, "#d2b67c")
        lay(deg, [(0, 10.42), (0, far), (-wide, 10.42)], 0.016, "#2c2430")
    blobs = ((20, 6.2, 1.55, 1.0), (68, 6.0, 1.2, 1.25), (118, 6.4, 1.6, 0.95), (152, 5.4, 0.95, 0.8), (198, 6.3, 1.5, 1.1), (243, 6.1, 1.3, 1.2), (288, 6.4, 1.55, 0.95), (334, 5.9, 1.25, 1.1))
    for i, (deg, y, w, h) in enumerate(blobs):
        rr = random.Random(70 + i)
        o = smooth([(math.cos(math.tau * k / 9) * w * rr.uniform(0.72, 1.18), y + math.sin(math.tau * k / 9) * h * rr.uniform(0.72, 1.18)) for k in range(9)], 1)
        lay(deg, o, 0.014, ("#8f8a78", "#878679", "#948c74")[i % 3], PAPER)
    for i in range(30):                                                    # craters
        deg, y, k = r.uniform(0, 360), r.uniform(4.3, 8.0), r.choice((0.16, 0.2, 0.26, 0.34, 0.46))
        if any(abs((deg - b[0] + 180) % 360 - 180) * y / 57.3 < b[2] * 0.95 and abs(y - b[1]) < 0.42 for b in blobs):
            continue
        lay(deg, circle(k, 12, 0, y), 0.020, "#8d7a52", PAPER)
        lay(deg, circle(k * 0.86, 12, k * 0.07, y + k * 0.07), 0.026, "#c9b688", PAPER)
    yield p
    # drawn on it like on a chart: a net of degrees, contour lines, rays of the big craters, and the round the postman makes
    p = Round(64)
    inside = lambda v: 3.95 < math.hypot(v[0] - MX, v[1] - MY) < 8.48
    def stroke(pts, w, color, z, closed=False, dash=None):
        P = [Vector(q) for q in pts] + ([Vector(pts[0])] if closed else [])
        run = 0.0
        for a, b in zip(P, P[1:]):
            l = (b - a).length
            if l < 1e-4:
                continue
            d = (b - a) / l
            n = Vector((-d.y, d.x)) * w / 2
            at = 0.0
            while at < l - 1e-6:
                if dash:
                    t = (run + at) % (dash[0] + dash[1])
                    e = min(l, at + (dash[0] - t if t < dash[0] else dash[0] + dash[1] - t) + 1e-5)
                    on = t < dash[0]
                else:
                    e, on = l, True
                u, v = a + d * at, a + d * e
                if on and inside(u) and inside(v):
                    face(p, [p.bm.verts.new((q.x, q.y, F + z)) for q in (u - n, v - n, v + n, u + n)], color, PAPER, True, ((0, 0), (0.1, 0), (0.1, 0.01), (0, 0.01)))
                at = e
            run += l
    for r_ in (5.1, 6.7):
        stroke([pos(360 * i / 48, r_)[:2] for i in range(48)], 0.022, "#9c875b", 0.010, True)
    for i in range(24):
        stroke([pos(15 * i + 3, 3.96)[:2], pos(15 * i + 3, 8.47)[:2]], 0.022, "#9c875b", 0.010)
    for i, (deg, y, w, h) in enumerate(blobs):
        rr = random.Random(70 + i)
        o = smooth([(math.cos(math.tau * k / 9) * w * rr.uniform(0.72, 1.18), math.sin(math.tau * k / 9) * h * rr.uniform(0.72, 1.18)) for k in range(9)], 1)
        for k, c in ((1.0, "#5d5a58"), (1.13, "#8a7850"), (1.27, "#9c875b")):
            stroke([L(deg, x * k, y + z * k)[:2] for x, z in o], 0.035 if k == 1.0 else 0.026, c, 0.018, True)
    for deg, y, k in ((44, 6.9, 0.52), (92, 7.5, 0.40), (174, 7.3, 0.50), (221, 7.6, 0.42), (266, 5.0, 0.44), (312, 7.4, 0.52)):
        for i in range(11):                                                                # rays, thrown out when it was made
            a = math.tau * i / 11 + deg
            l = k * r.uniform(1.5, 2.5)
            u = L(deg, math.cos(a) * k * 1.05, y + math.sin(a) * k * 1.05)
            v = L(deg, math.cos(a) * l, y + math.sin(a) * l)
            n = Vector((-(v - u).y, (v - u).x, 0)).normalized() * 0.05
            if inside(u) and inside(v):
                q = [u - n, v, u + n]
                face(p, [p.bm.verts.new((e.x, e.y, F + 0.017)) for e in q], "#cdbb8e", PAPER, True, ((0, 0), (0.1, 0), (0, 0.02)))
        lay(deg, circle(k, 16, 0, y), 0.022, "#84714a", PAPER)
        lay(deg, circle(k * 0.88, 16, k * 0.07, y + k * 0.07), 0.028, "#cbb88a", PAPER)
        lay(deg, circle(k * 0.30, 9, -k * 0.05, y - k * 0.05), 0.033, "#a08c5e", PAPER)
    stops = [(8, 7.75), (50, 7.95), (90, 6.55), (135, 7.55), (172, 6.0), (215, 6.6), (262, 7.7), (305, 6.35), (345, 7.7)]
    way = []
    for i in range(len(stops)):
        (a0, r0), (a1, r1) = stops[i], stops[(i + 1) % len(stops)]
        a1 += 360 if a1 < a0 else 0
        way += [pos(a0 + (a1 - a0) * k / 9, r0 + (r1 - r0) * (0.5 - 0.5 * math.cos(math.pi * k / 9)) + 0.16 * math.sin(math.tau * k / 9))[:2] for k in range(9)]
    stroke(way, 0.07, "#7b2f2a", 0.024, True, (0.30, 0.20))
    for a, d in stops:
        lay(a, circle(0.17, 12, 0, d), 0.034, "#7b2f2a", PAPER)
        lay(a, circle(0.10, 10, 0, d), 0.040, "#efe0b8", PAPER)
    yield p
    p = Round(63)
    for i, (deg, y, w, h) in enumerate(blobs):
        p.printed("sea_%d" % i, 0, 0, 0.36, 0, 0).lay(*pos(deg, y, F + 0.046), deg + 90)
    for deg, c in ((90, "N"), (0, "E"), (270, "S"), (180, "W")):
        p.printed("wind_" + c, 0, 0, 0.95, 0, 0).lay(*pos(deg, 13.05, F + 0.030), deg + (90 if c == "W" else -90))
    yield p


# --- the galleries ------------------------------------------------------------------------------------------------------------------------------------------------
ARCS = ((13, 8, 12, 289, -1, 217, 1), (11, 2, 6, 71, 1, 143, -1))              # turn, boards from and to of fifteen; board at the stairs and its side; board at the door and its side
PENS = ("#26336f", "#7b2f2a", "#26336f", "#3f5a44", "#26336f", "#a4762c")


def pencil(p, a, h, color, k=0.075):
    """Stands with its rubber down, its point up."""
    x, y, z = a
    rod(p, (x, y, z), (x, y, z + 0.13), k * 1.08, GILT, TIN, 6, soft=False, lit=3, cap="")
    rod(p, (x, y, z + 0.13), (x, y, z + h - 0.24), k, color, PLASTIC, 6, soft=False, lit=3, cap="")
    rod(p, (x, y, z + h - 0.24), (x, y, z + h), k, "#dcb67c", WOOD, 6, 0, soft=False, lit=3)
    return p


def ruler_rail(p, m, l, color="#a9763f"):
    """A handrail: somebody's ruler, l long, its middle at m."""
    block(p, -l / 2, l / 2, -0.035, 0.035, -0.09, 0.09, color, WOOD, "fbtulr", "fbt", m=m)
    for s in (-1, 1):
        q = m @ Matrix.Rotation(math.radians(0 if s < 0 else 180), 4, "Z")
        u0, v0, u1, v1, _ = kit.DECALS["ruler"]
        k = min(1.0, l / 0.98)
        n = max(1, round(l / 1.9))
        for i in range(n):
            x0, x1 = -l / 2 + l * i / n, -l / 2 + l * (i + 1) / n
            vs = [p.bm.verts.new(q @ Vector(v)) for v in ((x0, -0.052, -0.085), (x1, -0.052, -0.085), (x1, -0.052, 0.085), (x0, -0.052, 0.085))]
            face(p, vs, KRAFT, PRINT, True, ((u1, v0), (u1, v1), (u0, v1), (u0, v0)))
    return p


def frame_at(deg, x, y, z, yaw=0.0):
    """The matrix for something that stands in the frame of L() and looks at the tube."""
    return Matrix.Translation(L(deg, x, y, z)) @ Matrix.Rotation(math.radians(deg - 90 + yaw), 4, "Z")


def galleries():
    dark, lip = shade(WALNUT, 0.86), shade(NUTMEG, 1.0)
    for g, (turn, i0, i1, d_st, s_st, d_do, s_do) in enumerate(ARCS):
        r = random.Random(80 + g)
        p = Round(80 + g)
        ring(p, [(18.05, 11.03), (14.22, 11.03), (14.02, 11.09), (14.0, 11.14), (14.0, 11.50), (14.0, G)], [dark, lip, GILT, CORE, lip], (WOOD, WOOD, TIN, EDGE, WOOD), i0, i1, 15, turn)
        tone = {}
        ring(p, [(14.0 + 4.25 * j / 5, G) for j in range(6)], lambda i, j: tone.setdefault((i, j), shade("#7d5238", r.uniform(0.9, 1.1))), WOOD, i0, i1, 15, turn)
        # next to the door it ends a little farther on, square
        q = [L(d_do, s_do * x, y, z) for z in (G, 11.03) for x, y in ((2.976, 14.0), (3.775, 14.0), (3.775, 18.2), (3.87, 18.2))]
        top, low = q[:4], q[4:]
        for vs, c in ((top, "#7d5238"), (low, dark)):
            vs = [p.bm.verts.new(v) for v in vs]
            f = face(p, vs, c, WOOD, True, [(v.co.x / 5, v.co.y / 5) for v in vs])
            f.normal_update()
            if (f.normal.z > 0) != (c != dark):
                f.normal_flip()
        for a, b in ((0, 1), (1, 2)):                                       # its cut edge shows the flutes
            A, B = (a, b) if s_do > 0 else (b, a)
            w = (top[b] - top[a]).length
            vs = [p.bm.verts.new(v) for v in (low[A], low[B], top[B], top[A])]
            face(p, vs, CORE, EDGE, True, ((0, 0), (w / 0.57 / 6, 0), (w / 0.57 / 6, FLUTES), (0, FLUTES)))
        # the landing where the stairs come up
        a_st = -s_st * 41.4 if g == 0 else 41.4
        a_st = -41.4 if g == 0 else 41.4
        s = 1 if g == 0 else -1
        e = [L(d_st, s_st * 2.976, 14.0), L(d_st, s_st * 3.80, 18.2), L(a_st, s * 3.8, 18.1), L(a_st, s * 3.8, 14.2)]
        for z, c in ((G, "#7d5238"), (11.03, dark)):
            vs = [p.bm.verts.new(v + Vector((0, 0, z))) for v in e]
            f = face(p, vs, c, WOOD, True, [(v.co.x / 5, v.co.y / 5) for v in vs])
            f.normal_update()
            if (f.normal.z > 0) != (c != dark):
                f.normal_flip()
        A, B = (e[3], e[0]) if g == 0 else (e[0], e[3])
        up = lambda v, z: v + Vector((0, 0, z))
        w = (B - A).length
        vs = [p.bm.verts.new(v) for v in (up(A, 11.03), up(B, 11.03), up(B, G), up(A, G))]
        f = face(p, vs, CORE, EDGE, True, ((0, 0), (w / 0.57 / 6, 0), (w / 0.57 / 6, FLUTES), (0, FLUTES)))
        f.normal_update()
        if f.normal.dot(Vector((MX, MY, 0)) - Vector((A.x, A.y, 0))) < 0:
            f.normal_flip()
        yield p
        # beams below, with a curl
        p = Round(82 + g)
        for i in range((i1 - i0) * 2 + 1):
            deg = 360.0 * (i0 + i / 2) / 15 + turn + (1.2 if i == 0 else (-1.2 if i == (i1 - i0) * 2 else 0))
            o = [(18.0, 11.03), (14.4, 11.03), (14.4, 10.86), (15.2, 10.74), (16.4, 10.42), (17.2, 9.95), (17.5, 9.45), (18.0, 9.40)]
            for sd in (-1, 1):
                vs = [p.bm.verts.new(L(deg, sd * 0.09, y, z)) for y, z in (o if sd > 0 else o[::-1])]
                face(p, vs, shade(WALNUT, 0.96), WOOD, True, [(y / 5, z / 5) for y, z in (o if sd > 0 else o[::-1])])
            for (y0, z0), (y1, z1) in zip(o[1:-1], o[2:]):
                vs = [p.bm.verts.new(L(deg, x, y, z)) for x, y, z in ((-0.09, y0, z0), (0.09, y0, z0), (0.09, y1, z1), (-0.09, y1, z1))]
                f = face(p, vs, shade(NUTMEG, 1.08), WOOD, True, ((0, 0), (0.04, 0), (0.04, 0.2), (0, 0.2)))
                f.normal_update()
                if f.normal.z > 0.05 or f.normal.dot(L(deg, 0, 0, 0) - L(deg, 0, 1, 0)) < 0:
                    f.normal_flip()
        yield p
        # railing: pencils and rulers
        p = Round(84 + g)
        k = 0
        for i in range(i0, i1):
            deg = 360.0 * (i + 0.5) / 15 + turn
            for j in range(12):
                x = -2.997 + 5.994 * (j + 0.5) / 12
                pencil(p, L(deg, x, 14.12, G - 0.01), 1.22 + 0.05 * math.sin(k * 2.4), PENS[k % len(PENS)])
                k += 1
            ruler_rail(p, frame_at(deg, 0, 14.02, G + 0.86), 5.98)
        yield p
        p = Round(86 + g)
        for j in range(7):
            pencil(p, L(d_do, s_do * 3.66, 14.55 + 0.55 * j, G - 0.01), 1.22, PENS[j % len(PENS)])
        ruler_rail(p, frame_at(d_do, s_do * 3.77, 16.0, G + 0.86, 90), 3.9)
        for x, y in ((3.66, 14.12),):                                         # posts at the corners: ink bottles with a light on top
            post_lamp(p, L(d_do, s_do * x, y, G))
        post_lamp(p, L(a_st, s * 4.05, 14.04, G))
        yield p


def post_lamp(p, at, h=1.18, light=True):
    """A stout pencil stub with a round lamp."""
    x, y, z = at
    rod(p, (x, y, z), (x, y, z + 0.18), 0.21, WALNUT, WOOD, 8, soft=False)
    rod(p, (x, y, z + 0.18), (x, y, z + h), 0.15, "#26336f", PLASTIC, 6, soft=False, cap="")
    rod(p, (x, y, z + h), (x, y, z + h + 0.10), 0.20, GILT, TIN, 8, soft=False)
    if light:
        glim(p, x, y, z + h + 0.30, 0.21, "#ffcf86", 4.2, 1.0, 8, 5)
    return p


def stairs():
    """Two flights of books. Every step is a volume, and on their backs stands a letter one reads while climbing."""
    words = {"a": "Dear you, I meant to write sooner. How are you? I am fine. Yours,".split(), "b": "Dear you, it never came. I waited by the door. No hard feelings. Yours,".split()}
    n, run, rise, low = 14, 7.6 / 14, 4.6 / 14, 0.10
    for g, key in enumerate("ab"):
        A, s = (-41.4, 1) if g == 0 else (41.4, -1)
        r = random.Random(90 + g)
        p = Round(90 + g)
        base = Matrix.Translation((MX, MY, 0)) @ Matrix.Rotation(math.radians(A - 90), 4, "Z")
        X = lambda u: s * (u - 3.8)
        top = lambda k: F + rise * (k + 1) - low
        last = None
        for k in range(n):
            c = r.choice([q for q in COVERS if q != last])
            last = c
            z0, z1 = (top(k - 1) if k else F - 0.02), top(k)
            x0, x1 = sorted((X(k * run), X((k + 1) * run + 0.02)))
            front = "l" if s > 0 else "r"
            # the volume itself: its back is the riser
            block(p, x0, x1, 14.24, 17.75, z0, z1 - 0.05, c, PAPER, front, m=base)
            a, b = (x0 - 0.05, x1) if s > 0 else (x0, x1 + 0.05)
            block(p, a, b, 14.18, 17.80, z1 - 0.05, z1, shade(c, 1.18), PAPER, "tfu" + front, "t", m=base)
            block(p, (a + b) / 2 - 0.22, (a + b) / 2 + 0.22, 15.2, 16.8, z1, z1 + 0.006, shade(c, 1.32), PAPER, "t", m=base)      # where feet have been
            w = words[key][k]
            nm = "w_" + "".join(q for q in w if q.isalnum()) + ("_" if w[-1] in ",.?" else "")
            h = min(0.33, (z1 - z0) * 0.98)
            q = base @ Matrix.Translation((X(k * run) - s * 0.022, 16.0, (z0 + z1) / 2 - 0.03)) @ Matrix.Rotation(math.radians(-90 if s > 0 else 90), 4, "Z")
            ink(p, nm, q, h * kit.DECALS[nm][4], h, 0.0, up=-h / 2)
        yield p
        p = Round(92 + g)
        for k in range(n):                                                     # from the side it is a pile of books, neatly stacked
            z0, z1 = (top(k - 1) if k else F - 0.02), top(k)
            u = k * run + r.uniform(0.0, 0.05)
            while u < 7.6 - 0.2:
                l = min(r.uniform(0.9, 1.9), 7.62 - u)
                if 7.62 - u - l < 0.5:
                    l = 7.62 - u
                x0, x1 = sorted((X(u + 0.012), X(u + l - 0.012)))
                y = 14.20 + r.uniform(-0.05, 0.05)
                c = r.choice(COVERS)
                if r.random() < 0.55 or l > 1.6:                                # its back
                    block(p, x0, x1, y, 14.4, z0 + 0.008, z1 - 0.055 if k < n - 1 and u < k * run + 0.1 else z1 - 0.008, c, PAPER, "flrtu", "f", m=base)
                    if l > 1.15 and r.random() < 0.8:
                        nm = "spine_%d" % r.randrange(8)
                        h = 0.17
                        ink(p, nm, base @ Matrix.Translation(((x0 + x1) / 2, y - 0.015, (z0 + z1) / 2 - 0.02)), min(l * 0.94, h * kit.DECALS[nm][4]), h, 0.0, up=-h / 2)
                else:                                                             # or its pages between two covers
                    zt = z1 - 0.055 if k < n - 1 and u < k * run + 0.1 else z1 - 0.008
                    block(p, x0, x1, y, 14.4, z0 + 0.008, z0 + 0.045, c, PAPER, "flrt", "f", m=base)
                    block(p, x0, x1, y, 14.4, zt - 0.04, zt, c, PAPER, "flru", "f", m=base)
                    block(p, x0 + 0.02, x1 - 0.02, y + 0.05, 14.4, z0 + 0.045, zt - 0.04, "#cdb486", STRIPE if False else PAPER, "f", "f", m=base)
                    for e in range(3):
                        zz = z0 + 0.045 + (zt - z0 - 0.085) * (e + 0.7) / 3.4
                        block(p, x0 + 0.02, x1 - 0.02, y + 0.044, 14.4, zz, zz + 0.012, "#9c8156", PAPER, "f", "f", m=base)
                u += l
        yield p
        p = Round(94 + g)
        for k in range(n):
            pencil(p, base @ Vector((X((k + 0.5) * run), 14.30, top(k) - 0.01)), 1.2, PENS[k % len(PENS)])
        x_, d = X(7.6), (1 if s > 0 else -1)
        q = base @ Matrix.Translation((x_, 16.0, 0)) @ Matrix.Rotation(math.radians(90 * d), 4, "Z")               # looks away from the stairs, x along the wall
        block(p, -1.80, 1.80, 0.0, 0.1, F - 0.02, 11.05, shade(WALNUT, 0.95), WOOD, "f", turned=True, m=q)
        for x0, x1, z0, z1 in ((-1.80, 1.80, F, F + 0.34), (-1.80, 1.80, 10.62, 11.0), (-1.80, -1.56, F + 0.34, 10.62), (1.56, 1.80, F + 0.34, 10.62), (-0.86, -0.70, F + 0.34, 9.9), (0.70, 0.86, F + 0.34, 9.9), (-0.86, 0.86, 9.9, 10.06)):
            block(p, x0, x1, -0.06, 0.0, z0, z1, NUTMEG, WOOD, "flrtu", "f", x1 - x0 < 0.5, m=q)
        block(p, -0.70, 0.70, -0.03, 0.0, F + 0.34, 9.9, shade(IRONB, 1.0), PLASTIC, "f", m=q)
        rod(p, q @ Vector((0.52, -0.03, 8.5)), q @ Vector((0.52, -0.12, 8.5)), 0.06, GILT, TIN, 8, soft=False)
        ink(p, "quiet", q @ Matrix.Translation((0, -0.03, 8.95)), 1.12, 0.60, -0.016)
        slope = math.degrees(math.atan2(4.6, 7.6))
        ruler_rail(p, base @ Matrix.Translation((0, 14.20, F + 2.3 + 0.86)) @ Matrix.Rotation(math.radians(-slope * s), 4, "Y"), math.hypot(7.6, 4.6) + 0.1)
        post_lamp(p, base @ Vector((X(-0.10), 14.30, F)), 1.45)
        post_lamp(p, base @ Vector((X(-0.10), 17.45, F)), 1.45)
        yield p


# --- the foot of the tube, and the clock on it ------------------------------------------------------------------------------------------------------------
IRONB, IRONP = "#2b3870", "#3a4a8c"


def foot():
    """Cast iron and brass, heavy enough to stay when everything else flies off."""
    p = Round(110)
    ring(p, [(3.86, F - 0.02), (3.86, F + 0.20), (3.70, F + 0.28), (3.56, F + 0.36), (3.56, F + 0.70), (3.72, F + 0.80), (3.80, F + 0.84), (3.80, F + 1.0), (3.05, F + 1.0)],
         [IRONB, IRONP, GILT, IRONB, IRONP, GILT, IRONP, IRONP], TIN, n=48, out=True, soft=False)
    ring(p, [(3.05, 8.0), (3.05, 8.26), (2.92, 8.36), (2.92, 8.52), (2.78, 8.60), (2.50, 8.60), (2.50, 8.1)], [GILT, shade(GILT, 1.12), GILT, shade(GILT, 1.12), GILT, IRONB], TIN, n=40, out=True, soft=False)
    ring(p, [(0.6, 8.12), (2.55, 8.12)], IRONB, TIN, n=40)
    for i in range(24):                                                    # bolts
        x, y, _ = pos(15 * i + 7.5, 3.44)
        rod(p, (x, y, 7.99), (x, y, 8.07), 0.095, GILT, TIN, 6, soft=False, lit=3)
    for i in range(16):                                                    # ribs
        block(p, -0.07, 0.07, 3.50, 3.80, F + 0.2, F + 0.86, IRONP, TIN, "lrb", "lrb", m=Matrix.Translation((MX, MY, 0)) @ Matrix.Rotation(math.radians(22.5 * i + 11.25), 4, "Z"))
    yield p
    p = Round(111)
    tube(p, [Vector(pos(360 * i / 40, 2.34, 8.24)) for i in range(40)], MINT, 0.07, True, 6)
    # what one ought to know
    for deg, art, w in ((180, "plate_tube", 2.3), (0, "plate_tube", 2.3)):
        m = frame_at(deg, 0, 3.84, F + 0.24, 180)
        h = w / kit.DECALS[art][4]
        block(p, -w / 2, w / 2, 0.0, 0.05, 0, h, "#8d6426", TIN, "flrt", "f", m=m)
        ink(p, art, m, w, h, -0.016)
    # three dials on stalks look at whoever comes in, two at those behind
    for deg, art, lean, turn in ((148, "gauge_hope", 0, 150), (208, "gauge_draught", 0, -20), (222, "gauge_longing", 0, 40), (20, "gauge_hope", 0, -60), (335, "gauge_longing", 0, 80)):
        m = frame_at(deg, 0, 3.42, 8.0, 180)
        rod(p, m @ Vector((0, 0.1, 0)), m @ Vector((0, 0.1, 0.42)), 0.07, GILT, TIN, 6)
        k = 0.40
        o = [m @ Vector((math.cos(math.tau * i / 16) * k, 0.09, 0.80 + math.sin(math.tau * i / 16) * k)) for i in range(16)]
        q = [m @ Vector((math.cos(math.tau * i / 16) * k, 0.0, 0.80 + math.sin(math.tau * i / 16) * k)) for i in range(16)]
        a, b = [p.bm.verts.new(v) for v in o], [p.bm.verts.new(v) for v in q]
        for i in range(16):
            face(p, (a[i], a[(i + 1) % 16], b[(i + 1) % 16], b[i]), "#8d6426", TIN, i % 4 == 0, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
        face(p, [p.bm.verts.new(v.co) for v in a[::-1]], "#6d4b1c", TIN)
        face(p, [p.bm.verts.new(v.co) for v in b], "#ead9ae", PAPER)
        ink(p, art, m, 2 * k * 1.01, 2 * k * 1.01, -0.016, up=0.80 - k * 1.005)
        c, e = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        at = lambda u, v: m @ Vector((u * c + v * e, -0.03, 0.80 - u * e + v * c))
        face(p, [p.bm.verts.new(at(*v)) for v in ((-0.02, -0.06), (0.02, -0.06), (0.006, 0.27), (-0.006, 0.27))], "#7b2f2a", PLASTIC)
        rod(p, m @ Vector((0, 0.0, 0.80)), m @ Vector((0, -0.05, 0.80)), 0.035, GILT, TIN, 6, soft=False)
    yield p
    p = Round(112)
    for k in range(3):                                                     # to every console leads a pipe, below the floor from here on
        deg = 90 + 120 * k
        for s in (-1, 1):
            pts = [L(deg, s * 0.36, 3.45, F + 0.60), L(deg, s * 0.36, 3.95, F + 0.60), L(deg, s * 0.36, 4.16, F + 0.52), L(deg, s * 0.36, 4.26, F + 0.30), L(deg, s * 0.36, 4.27, F - 0.05)]
            pipe(p, pts, 0.13, GILT if s > 0 else "#b8683a", TIN, 8)
            ring(p, [(0.24, F - 0.01), (0.24, F + 0.07), (0.12, F + 0.07)], IRONB, TIN, n=10, mid=L(deg, s * 0.36, 4.27)[:2], out=True)
    # what holds the tube on its way up: collars, and a trumpet at the end that points at the Moon
    ring(p, [(2.72, 44.5), (2.80, 44.62), (2.76, 45.0), (3.0, 45.5), (3.5, 45.95), (3.95, 46.15), (3.95, 46.24), (3.4, 46.12), (2.7, 45.5), (2.60, 44.9)], [GILT, shade(GILT, 1.1), GILT, shade(GILT, 1.1), GILT, FOILY, "#6fcab4", "#4fae9a", "#3b8f80"], TIN, n=32, out=True)
    for i in range(4):
        a, b = pos(90 * i + 45, 2.8, 44.8), pos(90 * i + 45, 8.7, 46.4)
        rod(p, a, b, 0.06, "#c9d0e6", TIN, 6, cap="")
    yield p


def clock():
    """A station clock with four faces, right round the tube. It knows three words for later. The hands belong to the game."""
    p = Round(115)
    z = CLOCK
    ring(p, [(2.72, z - 0.62), (3.02, z - 0.56), (3.02, z + 0.56), (2.72, z + 0.62)], [GILT, IRONB, GILT], TIN, n=32, out=True)
    for k in range(4):
        deg = 180 + 90 * k
        q = Round(116 + k)
        n, r_ = 28, 1.48
        c = circle(r_, n, 0, z)
        q.sheet(circle(r_ + 0.13, n, 0, z), GILT, t=0.42, mat=TIN, bevel=0.06, back=True).move(0, -0.05, 0)
        q.sheet(c, "#efe2c0", t=0, mat=PAPER).move(0, -0.07, 0)
        q.printed("dial_departure", 0, z, 2 * r_ * 1.005, -0.10)
        q.sheet(circle(r_ + 0.02, n, 0, z), IRONB, t=0.02, mat=TIN).turn(180, "Z").move(0, 0.40, 0)
        q.sheet(star(0.8, 0.34, 5, 0, z), GILT, t=0, mat=TIN).turn(180, "Z").move(0, 0.425, 0)
        q.box(0.7, 0.3, 0.10, GILT, mat=TIN, bottom=True).move(0, 0.16, z + r_ + 0.10)
        moon_ = arc(0.30, 40, 320, 14, 0, z + r_ + 0.46) + arc(0.25, 300, 60, 10, 0.10, z + r_ + 0.46)
        q.sheet(moon_, FOILY, t=0.08, mat=FOIL, back=True).move(0, 0.12, 0)
        whole(q).turn(deg + 90, "Z").move(*pos(deg, 3.45, 0))
        yield q
    yield p


# --- the consoles: three scales for hearts ----------------------------------------------------------------------------------------------------------------------
CLOCK = 14.95                                                             # the middle of its faces
CONSOLES = ((90, "thanks"), (210, "sorry"), (330, "love"))


def consoles():
    for k, (deg, what) in enumerate(CONSOLES):
        p = Round(120 + k)
        z = F
        block(p, -1.22, 1.22, -0.02, 1.22, z - 0.02, z + 0.24, EBONY, WOOD, "flrbt")
        block(p, -1.06, 1.06, 0.12, 1.08, z + 0.24, z + 2.22, IRONB, PLASTIC, "flrb")
        for a in (-1, 1):                                                      # panels on the sides and the back, brass at the corners
            block(p, a * 1.075 - 0.02, a * 1.075 + 0.02, 0.28, 0.92, z + 0.42, z + 2.02, IRONP, PLASTIC, "lrtu", "lr")
            for b in (0.13, 1.07):
                rod(p, (a * 1.05, b, z + 0.24), (a * 1.05, b, z + 2.24), 0.085, GILT, TIN, 8, cap="")
                rod(p, (a * 1.05, b, z + 0.24), (a * 1.05, b, z + 0.40), 0.13, shade(GILT, 0.9), TIN, 8)
                rod(p, (a * 1.05, b, z + 2.06), (a * 1.05, b, z + 2.24), 0.13, shade(GILT, 0.9), TIN, 8, cap="")
        block(p, -0.80, 0.80, 1.08, 1.11, z + 0.42, z + 2.02, IRONP, PLASTIC, "blrtu", "b")
        block(p, -1.24, 1.24, -0.04, 1.24, z + 2.22, z + 2.36, WALNUT, WOOD, "flrbu")
        block(p, -1.18, 1.18, 0.02, 1.18, z + 2.36, z + 2.50, GILT, TIN, "flrbt")
        for y, yaw in ((0.12, 0), (1.11, 180)):
            m = M(0, y, z + (0.44 if yaw == 0 else 1.0), yaw)
            block(p, -0.92, 0.92, -0.05, 0, 0, 0.53, "#8d6426", TIN, "flrtu", "f", m=m)
            ink(p, "name_" + what, m, 1.82, 0.522, -0.066)
        # the column that fills up: brass rods with room for five jars between them, and the dial on top
        for a in (0, 120, 240):
            c = (math.sin(math.radians(a)) * 0.40, 0.62 + math.cos(math.radians(a)) * 0.40)
            rod(p, (c[0], c[1], z + 2.48), (c[0], c[1], z + 5.16), 0.045, GILT, TIN, 6, cap="")
        ring(p, [(0.50, z + 2.48), (0.50, z + 2.60), (0.42, z + 2.64), (0.0001, z + 2.64)], [GILT, shade(GILT, 1.1), IRONB], TIN, n=16, mid=(0, 0.62), out=True)
        ring(p, [(0.0001, z + 5.10), (0.46, z + 5.10), (0.52, z + 5.16), (0.52, z + 5.28), (0.30, z + 5.40), (0.14, z + 5.46), (0.0001, z + 5.46)], [IRONB, GILT, shade(GILT, 1.1), GILT, IRONP, IRONP], TIN, n=16, mid=(0, 0.62), out=True)
        zc = z + 6.18
        n = 24
        a = [p.bm.verts.new((math.cos(math.tau * i / n) * 0.88, 0.46, zc + math.sin(math.tau * i / n) * 0.88)) for i in range(n)]
        b = [p.bm.verts.new((math.cos(math.tau * i / n) * 0.88, 0.78, zc + math.sin(math.tau * i / n) * 0.88)) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            face(p, (a[j], a[i], b[i], b[j]), GILT, TIN, i % 3 == 0, ((0, 0), (0.05, 0), (0.05, 0.08), (0, 0.08)))
        face(p, [p.bm.verts.new(v.co) for v in a], "#ead9ae", PAPER)
        face(p, [p.bm.verts.new(v.co) for v in b[::-1]], "#ead9ae", PAPER)
        for y, yaw in ((0.46, 0), (0.78, 180)):
            ink(p, "dial_heart", M(0, y, zc - 0.88, yaw), 1.76, 1.76, -0.016)
        q = [(0, -0.30), (0.20, -0.06), (0.25, 0.10), (0.17, 0.22), (0.05, 0.20), (0, 0.10), (-0.05, 0.20), (-0.17, 0.22), (-0.25, 0.10), (-0.20, -0.06)]
        for y, yaw in ((0.56, 1), (0.68, -1)):                                 # a heart on top, light as a feather
            face(p, [p.bm.verts.new((x, y, zc + 1.24 + v)) for x, v in q[::yaw]], FOILY, FOIL)
        for i in range(10):
            (x0, v0), (x1, v1) = q[i], q[(i + 1) % 10]
            face(p, [p.bm.verts.new(c) for c in ((x1, 0.56, zc + 1.24 + v1), (x0, 0.56, zc + 1.24 + v0), (x0, 0.68, zc + 1.24 + v0), (x1, 0.68, zc + 1.24 + v1))], GILT, TIN)
        rod(p, (0, 0.62, zc + 0.86), (0, 0.62, zc + 0.98), 0.07, GILT, TIN, 6)
        for y, yaw in ((0.02, 0), (1.18, 180)):                                                 # rivets along the edge, a vent, a pipe into the floor
            m = M(0, y, z + 2.43, yaw)
            for i in range(9):
                x = -1.08 + 0.27 * i
                rod(p, m @ Vector((x, 0, 0)), m @ Vector((x, -0.035, 0)), 0.032, FOILY, TIN, 6, soft=False, lit=6)
        for a in (-1, 1):
            m = M(a * 1.095, 0.60, 0, 90 * a)
            for i in range(6):
                block(p, -0.22, 0.22, -0.035, 0.0, z + 1.32 + 0.085 * i, z + 1.37 + 0.085 * i, GILT, TIN, "ftu", "ft", m=m)
            block(p, -0.27, 0.27, -0.012, 0.0, z + 1.26, z + 1.86, "#1b2450", PLASTIC, "f", m=m)
            pipe(p, [(a * 1.08, 0.60, z + 0.86), (a * 1.25, 0.60, z + 0.86), (a * 1.33, 0.60, z + 0.78), (a * 1.33, 0.60, z - 0.02)], 0.055, "#b8683a", TIN, 7)
            ring(p, [(0.10, z - 0.02), (0.10, z + 0.05), (0.05, z + 0.05)], IRONB, TIN, n=8, mid=(a * 1.33, 0.60), out=True)
        # what people have left here
        r = random.Random(130 + k)
        for i in range(5):
            m = M(-0.80 + r.uniform(-0.06, 0.06), 0.62 + r.uniform(-0.05, 0.05), z + 2.50 + 0.05 * i, r.uniform(-20, 20))
            block(p, -0.30, 0.30, -0.20, 0.20, 0, 0.045, r.choice(PAPERS), PAPER, "flrbt", "t" if i == 4 else "f", m=m)
        packet(p, r, 0.84, z + 2.50, 0.40, 0.34, 0.40, 0.42)
        yield put(p, deg, 9.0)


# --- the door ---------------------------------------------------------------------------------------------------------------------------------------------------------


def portal():
    """From inside: two fountain pens hold up the lintel, above it the case the door slides into, with the only neon sign in the room."""
    W = lambda p: whole(p).turn(90, "Z").move(30.2, MY, 0)                     # built facing south, x to the north
    p = Round(140)
    # the two sides, panelled
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.80, s * 5.42))
        block(p, x0, x1, 0.0, 1.85, F, 12.62, shade(WALNUT, 0.95), WOOD, "f" + ("r" if s > 0 else "l") + "t", turned=True)
        block(p, x0, x1 + (0.06 if s > 0 else 0), -0.10, 0.3, F - 0.02, F + 0.42, EBONY, WOOD, "ft" + ("r" if s > 0 else "l"))
        block(p, x0, x1, -0.08, 0.3, 11.62, 11.80, NUTMEG, WOOD, "ftu" + ("r" if s > 0 else "l"))
        a, b = sorted((s * 2.55, s * 5.12))
        for q0, q1, w0, w1 in ((a, b, 7.66, 7.80), (a, b, 11.22, 11.36), (a, a + 0.14, 7.66, 11.36), (b - 0.14, b, 7.66, 11.36)):
            block(p, q0, q1, -0.06, 0.02, w0, w1, shade(NUTMEG, 1.1), WOOD, "flrtu", "f", q1 - q0 < 0.2)
    ink_on(p, "directory", 3.84, 9.52, 3.05, -0.03)
    ink_on(p, "rules", -3.84, 9.52, 3.05, -0.03)
    for x, z in ((3.84, 11.0), (-3.84, 11.0)):
        rod(p, (x, 0.0, z + 0.03), (x, -0.05, z + 0.03), 0.05, GILT, TIN, 6, soft=False)
    yield W(p)
    p = Round(141)
    # the round head of the door: only its corners are there
    def spandrel(y, color, t=0.0):
        for s in (-1, 1):
            pts = [(s * 1.80, 10.20)] + [(s * math.cos(math.radians(a)) * 1.80, 10.20 + math.sin(math.radians(a)) * 1.80) for a in range(12, 91, 13)] + [(0, 12.02), (s * 1.82, 12.02)]
            vs = [(x, y, z) for x, z in pts]
            f = face(p, [p.bm.verts.new(v) for v in vs], color, WOOD, True, [(x / 5, z / 5) for x, z in pts])
            f.normal_update()
            if (f.normal.y > 0) != (t < 0):
                f.normal_flip()
    spandrel(0.0, shade(WALNUT, 0.95))
    spandrel(0.74, WALNUT, -1)
    spandrel(1.30, IRONP)
    for i in range(12):                                                         # brass round the arch
        a0, a1 = math.radians(180 * i / 12), math.radians(180 * (i + 1) / 12)
        for r0, r1, y0, y1, c in ((1.80, 2.02, -0.05, -0.05, GILT), (2.02, 2.02, 0.0, -0.05, shade(GILT, 0.8)), (1.80, 1.80, -0.05, 0.74, WALNUT)):
            q = [(math.cos(a0) * r0, y0, 10.20 + math.sin(a0) * r0), (math.cos(a0) * r1, y1, 10.20 + math.sin(a0) * r1), (math.cos(a1) * r1, y1, 10.20 + math.sin(a1) * r1), (math.cos(a1) * r0, y0, 10.20 + math.sin(a1) * r0)]
            f = face(p, [p.bm.verts.new(v) for v in q], c, TIN if c != WALNUT else WOOD, True, ((0, 0), (0.05, 0), (0.05, 0.1), (0, 0.1)))
            f.normal_update()
            mid = f.calc_center_median()
            want = Vector((0, -1, 0)) if r0 != r1 else (Vector((0, 0, 10.2)) - Vector((mid.x, 0, mid.z)) if c == WALNUT else Vector((mid.x, 0, mid.z)) - Vector((0, 0, 10.2)))
            if f.normal.dot(want) < 0:
                f.normal_flip()
    for s in (-1, 1):                                                            # how thick the wall is; the door runs in a groove
        for y0, y1, x, c in ((0.0, 0.76, 1.80, WALNUT), (0.76, 1.26, 1.86, EBONY), (1.26, 1.32, 1.80, IRONP)):
            block(p, *sorted((s * x, s * (x + 0.05))), y0, y1, F, 12.05, c, WOOD if c != IRONP else TIN, ("l" if s > 0 else "r") + "fb", turned=True)
    for s in (-1, 1):                                                            # the straight sides of the frame
        x0, x1 = sorted((s * 1.80, s * 2.02))
        block(p, x0, x1, -0.05, 0.02, F, 10.20, GILT, TIN, "flr", "f", True)
        fountain_pen(p, s * 2.28, 0.10, F + 0.40, 6.1)
    yield W(p)
    p = Round(142)
    # the lintel, corrugated like every ledge in this town, and the case above it
    p.slab(11.0, 2.0, 0.52, WALNUT, layers=1, top=shade(NUTMEG, 1.0), frame=0.09).move(0, -0.22, 12.10)
    block(p, -2.62, 2.62, 0.02, 2.3, 12.62, 17.46, shade(WALNUT, 1.0), WOOD, "flrt", turned=True)
    for x0, x1, z0, z1 in ((-2.62, 2.62, 12.62, 12.86), (-2.62, 2.62, 17.22, 17.46), (-2.62, -2.36, 12.86, 17.22), (2.36, 2.62, 12.86, 17.22)):
        block(p, x0, x1, -0.10, 0.04, z0, z1, NUTMEG, WOOD, "flrtu", "f", x1 - x0 < 1)
    block(p, -2.36, 2.36, 0.0, 0.03, 12.86, 17.22, NIGHT, CARD, "f")
    p.slab(5.7, 2.2, 0.38, WALNUT, layers=1, top=NUTMEG, frame=0.08).move(0, -0.24, 17.46)
    for x, z, k in ((-1.80, 16.8, 0.2), (1.70, 16.9, 0.15), (2.0, 16.0, 0.11), (-2.0, 15.4, 0.13), (-1.2, 17.0, 0.10), (2.0, 14.9, 0.10), (-2.05, 13.6, 0.11), (2.05, 13.5, 0.12)):
        p.sheet(star(k, k * 0.42, 5, x, z), FOILY, t=0, mat=FOIL).move(0, -0.025, 0)
    # the sign: a crescent with a letter in its arms
    zc = 15.62
    big, small = arc(1.24, 52, 308, 26, -0.10, zc), arc(1.00, 292, 68, 20, 0.35, zc)
    tube(p, [Vector((x, -0.22, z)) for x, z in big + small], MOONL, 0.065, True, 5)
    tube(p, [Vector((x, -0.22, z)) for x, z in rect(1.02, 0.68, 0.60, zc - 0.44)], GOLD, 0.05, True, 5)
    tube(p, [Vector((x, -0.22, z)) for x, z in ((0.12, zc + 0.21), (0.60, zc - 0.15), (1.08, zc + 0.21))], GOLD, 0.045, False, 5)
    p.neon_text("Moon Post", 0.92, GOLD, 0, -0.16, 13.22, r=0.05, font="Shrikhand-Regular", glow=4.0, res=1)
    steady(p)
    for x, z in ((-1.30, zc + 0.33), (-0.80, zc + 0.94), (0.60, zc - 0.44), (-0.72, zc - 1.06), (-1.6, 13.5), (1.6, 13.5)):
        p.box(0.10, 0.22, 0.10, STEEL, mat=TIN).move(x, -0.10, z - 0.05)
    pipe(p, [(1.10, -0.10, zc - 0.10), (1.65, -0.06, zc - 0.25), (2.1, -0.06, zc - 1.0), (2.15, -0.06, 12.9)], 0.03, INK, PLASTIC, 5)
    yield W(p)
    # a tall lamp on either side of the lintel
    p = Round(143)
    for s in (-1, 1):
        for x in (3.9, 4.9):
            rod(p, (s * x, 0.6, 12.6), (s * x, 0.6, 12.6 + (1.5 if x < 4.5 else 1.05)), 0.16, "#efe2c0", PAPER, 8, 0.15)      # candles, still burning
            glim(p, s * x, 0.6, 12.6 + (1.5 if x < 4.5 else 1.05) + 0.17, 0.10, "#ffb03a", 6, 1.0, 6, 3)
    r = random.Random(14)
    for x in (-5.0, -3.1, 3.0):
        packet(p, r, x, 12.62, 0.7, 0.5, 0.6, 0.4)
    yield W(p)


def steady(p, dim=0.22):
    """The last sign burns without a stutter, and with less of a halo, so that one can read it."""
    ph = calm(p.rng)
    for f in {f for v in p.glast for f in v.link_faces}:
        for l in f.loops:
            c = l[p.gcol]
            l[p.gcol] = (c[0] * dim, c[1] * dim, c[2] * dim, 1.0)
    for vs, aux in ((p.last, p.aux), (p.glast, p.gaux)):
        for f in {f for v in vs for f in v.link_faces}:
            for l in f.loops:
                if l[aux].uv.y < HALO - 0.5:
                    l[aux].uv = (ph, l[aux].uv.y)
    return p


def fountain_pen(p, x, y, z, h):
    """Stands on its end, its nib up."""
    rod(p, (x, y, z - 0.42), (x, y, z), 0.34, GILT, TIN, 10, 0.27, cap="")
    rod(p, (x, y, z), (x, y, z + h * 0.40), 0.26, "#26336f", PLASTIC, 10, cap="")
    rod(p, (x, y, z + h * 0.40), (x, y, z + h * 0.44), 0.29, GILT, TIN, 10)
    rod(p, (x, y, z + h * 0.44), (x, y, z + h * 0.74), 0.255, "#26336f", PLASTIC, 10, 0.23, cap="")
    rod(p, (x, y, z + h * 0.74), (x, y, z + h * 0.77), 0.27, GILT, TIN, 10)
    rod(p, (x, y, z + h * 0.77), (x, y, z + h * 0.88), 0.20, "#1b2450", PLASTIC, 10, 0.15, cap="")
    a, b = z + h * 0.86, z + h * 1.02
    o = [(-0.10, a), (0.10, a), (0.19, a + 0.34), (0.0, b), (-0.19, a + 0.34)]
    for sd, yy in ((1, y - 0.14), (-1, y - 0.11)):
        face(p, [p.bm.verts.new((x + u, yy, v)) for u, v in o[::sd]], FOILY, FOIL)
    face(p, [p.bm.verts.new((x + u, y - 0.15, a + 0.36 + v)) for u, v in circle(0.045, 6)], INK, PAPER)
    face(p, [p.bm.verts.new((x + u, y - 0.15, v)) for u, v in ((-0.010, a + 0.38), (0.010, a + 0.38), (0.004, b - 0.02), (-0.004, b - 0.02))], INK, PAPER)
    return p


def passage():
    """Between the noise of the hall and the quiet in here: tin below, velvet above, lamps that run ahead."""
    x0, x1, h = 24.0, 28.92, 5.0
    for side in (0, 1):
        p = Round(150 + side)
        w = x1 - x0
        block(p, 0, w, 0.0, 0.3, 0, 0.22, IRONB, TIN, "ft")
        n = 4
        for i in range(n):                                                         # tin panels, riveted
            a, b = w * i / n + 0.03, w * (i + 1) / n - 0.03
            block(p, a, b, -0.03, 0.2, 0.22, 1.50, shade("#7f8bb0", 1.0 if i % 2 else 0.93), TIN, "flrt", "f")
            block(p, a + 0.14, b - 0.14, -0.06, 0.0, 0.40, 1.32, "#8d99be", TIN, "flrtu", "f")
            for x in (a + 0.07, b - 0.07):
                for z in (0.32, 0.86, 1.42):
                    rod(p, (x, -0.025, z), (x, -0.065, z), 0.032, "#c9d0e6", TIN, 6, soft=False, lit=6)
        block(p, 0, w, -0.09, 0.2, 1.50, 1.64, GILT, TIN, "ftu")
        # the padding: a net of buttons, cushions between them
        nx, nz = 8, 4
        dx, dz = w / nx, (4.30 - 1.64) / nz
        for i in range(nx):
            for j in range(nz):
                c = p.bm.verts.new((dx * (i + 0.5), -0.13, 1.64 + dz * (j + 0.5)))
                q = [p.bm.verts.new((dx * (i + u), 0.0, 1.64 + dz * (j + v))) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
                for k in range(4):
                    a, b = q[k], q[(k + 1) % 4]
                    face(p, (a, b, c), shade(VELVET, (0.86, 1.0, 1.16, 1.0)[k]), DENIM, True, [(v.co.x / 3, v.co.z / 3) for v in (a, b, c)])
        for i in range(1, nx):
            for j in range(1, nz):
                rod(p, (dx * i, 0.0, 1.64 + dz * j), (dx * i, -0.045, 1.64 + dz * j), 0.055, GILT, TIN, 6, soft=False, lit=6)
        block(p, 0, w, -0.09, 0.2, 4.30, 4.44, GILT, TIN, "ftu")
        block(p, 0, w, 0.0, 0.2, 4.44, h, IRONB, TIN, "f")
        if side == 0:
            m = M(w * 0.50, -0.15, 2.25)
            block(p, -0.66, 0.66, 0.0, 0.10, -0.03, 1.58, GILT, TIN, "flrtu", "f", m=m)
            ink(p, "shh", m, 1.27, 1.51, -0.016)
            whole(p).stand(x0, MY + 1.8, x1, MY + 1.8, F)
        else:
            m = M(w * 0.50, -0.15, 2.45)
            block(p, -1.02, 1.02, 0.0, 0.10, -0.03, 1.11, GILT, TIN, "flrtu", "f", m=m)
            ink(p, "quiet", m, 1.97, 1.055, -0.016)
            whole(p).stand(x1, MY - 1.8, x0, MY - 1.8, F)
        yield p
    p = Round(152)
    block(p, x0, 28.75, MY - 1.8, MY + 1.8, F - 0.2, F, IRONB, TIN, "t")
    block(p, x0, 28.9, MY - 1.32, MY + 1.32, F, F + 0.02, GILT, DENIM, "t")
    block(p, x0, 28.9, MY - 1.22, MY + 1.22, F, F + 0.032, VELVET, DENIM, "t")
    p.printed("doormat", 0, 0, 1.18, 0, 0).lay(25.15, MY, F + 0.05, -90)
    block(p, x0, x1, MY - 1.8, MY + 1.8, F + h, F + h + 0.2, IRONB, TIN, "u")
    block(p, 28.60, 30.26, MY - 1.8, MY + 1.8, F, F + 0.014, IRONB, TIN, "tr", "t")            # the sill of the door
    block(p, 28.92, 29.48, MY - 1.8, MY + 1.8, F, F + 0.026, GILT, TIN, "t")
    for x in (24.7, 26.4, 28.1):                                                         # hoops
        for a0 in range(0, 180, 15):
            u0, u1 = math.radians(a0), math.radians(a0 + 15)
            P = lambda u, k: (math.cos(u) * k, F + 3.10 + math.sin(u) * k)
            for (r0, r1, e0, e1) in ((1.80, 1.80, -0.16, 0.16),):
                q = [(x + e, MY + P(u, 1.79)[0], P(u, 1.79)[1]) for u, e in ((u0, e0), (u1, e0), (u1, e1), (u0, e1))]
                f = face(p, [p.bm.verts.new(v) for v in q], GILT, TIN, True, ((0, 0), (0.1, 0), (0.1, 0.05), (0, 0.05)))
                f.normal_update()
                if f.normal.dot(Vector((x, MY, F + 3.1)) - f.calc_center_median()) < 0:
                    f.normal_flip()
            for e, n_ in ((-0.16, -1), (0.16, 1)):                                        # filled out to the corners
                far = lambda u: 1.79 / max(abs(math.cos(u)), 0.0001) if abs(math.tan(u)) < 1.9 / 1.8 else 1.9 / max(math.sin(u), 0.0001)
                q = [(x + e, MY + P(u, k)[0], P(u, k)[1]) for u, k in ((u0, 1.79), (u1, 1.79), (u1, max(1.79, far(u1))), (u0, max(1.79, far(u0))))]
                f = face(p, [p.bm.verts.new(v) for v in q], IRONP, TIN, True, ((0, 0), (0.1, 0), (0.1, 0.05), (0, 0.05)))
                f.normal_update()
                if (f.normal.x > 0) != (n_ > 0):
                    f.normal_flip()
    for i in range(11):                                                                    # these run towards the door
        x = x0 + 0.35 + 0.44 * i
        q = p.mark()
        p.ball(0.07, GLOW, n=6, rings=3, mat=NEON).move(x, MY, F + 4.83)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.aux].uv = (2.0 + (i % 4) / 4.0, 0.5)
        p.halo(x, F + 4.83, 0.42, GLOW, MY, phase=2.0 + (i % 4) / 4.0)
        p.group(q)
        block(p, x - 0.06, x + 0.06, MY - 0.06, MY + 0.06, F + 4.86, F + 5.0, GILT, TIN, "flrb", "f")
    yield p


# --- what one hides behind, and what one sits in ----------------------------------------------------------------------------------------------------------------------
def tome(p, m, w, d, h, color, art=None, pages="#cdb486"):
    """A big book lying flat, its back to the front."""
    block(p, -w / 2, w / 2, -d / 2, d / 2, 0, 0.07, color, PAPER, "flrbt", "flrb", m=m)
    block(p, -w / 2 + 0.05, w / 2 - 0.05, -d / 2 + 0.04, d / 2 - 0.07, 0.07, h - 0.07, pages, PAPER, "lrb", "lrb", m=m)
    for i in range(4):
        z = 0.07 + (h - 0.14) * (i + 0.6) / 4.4
        block(p, -w / 2 + 0.046, w / 2 - 0.046, -d / 2 + 0.05, d / 2 - 0.066, z, z + 0.014, "#9c8156", PAPER, "lrb", "", m=m)
    block(p, -w / 2, w / 2, -d / 2, d / 2, h - 0.07, h, color, PAPER, "flrbtu", "flrbt", m=m)
    o = [(-d / 2, 0), (-d / 2 - 0.09, h * 0.25), (-d / 2 - 0.09, h * 0.75), (-d / 2, h)]                  # its back is round
    for (y0, z0), (y1, z1) in zip(o, o[1:]):
        vs = [p.bm.verts.new(m @ Vector(v)) for v in ((-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1))]
        face(p, vs, shade(color, 1.08), PAPER, True, ((0, 0), (w / 5, 0), (w / 5, 0.04), (0, 0.04)))
    for s in (-1, 1):
        vs = [p.bm.verts.new(m @ Vector((s * w / 2, y, z))) for y, z in (o if s > 0 else o[::-1])]
        face(p, vs, color, PAPER, True, [(0, 0)] * 4)
    if art:
        a = kit.DECALS[art][4]
        k = min(h * 0.50, w * 0.94 / a)
        ink(p, art, m @ Matrix.Translation((0, -d / 2 - 0.09, h / 2)), k * a, k, -0.016, up=-k / 2)
    return p


def crates():
    # a: the dictionaries of things one meant to say
    p = Round(160)
    (cx, cy, cz), yaw = plan.Q.solids["post.crate_a"]["at"], 30
    z = F
    for i, (h, c, art, turn, dx, dy) in enumerate(((0.50, "#27405c", "tome_1", 0, 0, 0), (0.46, "#7b2f2a", "tome_0", 5, 0.05, -0.02), (0.42, "#3f5a44", "tome_3", 183, -0.06, 0.03), (0.50, "#5b3b5f", "tome_2", -4, 0.04, 0.0), (0.38, "#8a6a2f", "tome_1", -8, 0.0, 0.05))):
        w, d = 2.92, 2.46
        tome(p, M(cx + dx, cy + dy, z, yaw + turn), w - 0.05 * i, d - 0.03 * i, h, c, art)
        z += h
    m = M(cx - 0.3, cy + 0.2, z, 70)                                            # somebody was reading: an open letter and a cup
    card(p, m @ Matrix.Rotation(math.radians(-90), 4, "X") @ Matrix.Translation((0, -0.012, 0)), 0.9, 0.6, 0.01, "#e4d3a8", art="old_2", sides="f")
    ring(p, [(0.02, z), (0.20, z), (0.24, z + 0.05), (0.24, z + 0.07)], "#e6d3a4", PLASTIC, n=12, mid=(cx + 0.55, cy - 0.45), out=True)
    ring(p, [(0.09, z + 0.03), (0.15, z + 0.12), (0.165, z + 0.30), (0.145, z + 0.30), (0.13, z + 0.25), (0.0001, z + 0.25)], ["#7b2f2a", "#7b2f2a", "#e6d3a4", "#e6d3a4", "#4a2f1c"], PLASTIC, n=12, mid=(cx + 0.55, cy - 0.45), out=True)
    yield p
    # b: to sort, since Tuesday
    p = Round(161)
    (cx, cy, cz), yaw = plan.Q.solids["post.crate_b"]["at"], -20
    k = 1.24
    for s in range(4):
        m = M(cx, cy, F, yaw + 90 * s) @ Matrix.Translation((0, -k, 0))
        for j in range(3):
            z0, z1 = 0.06 + 0.53 * j, 0.06 + 0.53 * j + 0.49
            block(p, -k, k, 0.0, 0.10, z0, z1, shade(OAK, p.rng.uniform(0.86, 1.1)), WOOD, "fbtu", "fbt", m=m)
        for x in (-k + 0.10, k - 0.10):
            block(p, x - 0.13, x + 0.13, -0.07, 0.0, 0, 1.72, shade(OAK, 0.82), WOOD, "flrt", "f", True, m=m)
            for z in (0.3, 0.84, 1.37):
                rod(p, m @ Vector((x, -0.07, z)), m @ Vector((x, -0.10, z)), 0.04, "#5d6170", TIN, 6, soft=False, lit=6)
        if s % 2 == 0:
            ink(p, "to_sort", m @ Matrix.Translation((0, 0, 0.42)), 1.7, 0.95, -0.016)
        else:
            pipe(p, [m @ Vector(v) for v in ((-0.45, -0.02, 1.30), (-0.40, -0.12, 1.12), (0, -0.16, 1.02), (0.40, -0.12, 1.12), (0.45, -0.02, 1.30))], 0.045, "#b99a68", KNIT, 6)
    block(p, -k, k, -k, k, 1.44, 1.50, "#8f7749", PAPER, "t", m=M(cx, cy, F, yaw))
    r = random.Random(16)
    for i in range(34):
        a, q = r.uniform(0, 360), math.sqrt(r.random()) * 0.92
        zz = 1.56 + 0.30 * (1 - (q / 0.95) ** 2) * r.uniform(0.4, 1)
        m = M(cx + math.cos(math.radians(a)) * q, cy + math.sin(math.radians(a)) * q, F + zz, r.uniform(0, 360)) @ Matrix.Rotation(math.radians(-90 + r.uniform(-28, 28)), 4, "X") @ Matrix.Rotation(math.radians(r.uniform(-20, 20)), 4, "Y")
        card(p, m @ Matrix.Translation((0, 0, -0.3)), 0.92, 0.60, 0.022, r.choice(PAPERS), art=r.choice(FRONTS[:4]) if r.random() < 0.5 else None)
    yield p
    # c: parcels and volumes, leaning on the console next to it
    p = Round(162)
    (cx, cy, cz), yaw = plan.Q.solids["post.crate_c"]["at"], 12
    m = M(cx, cy, F, yaw)
    T = lambda x, y, z, t=0: m @ M(x, y, z, t)
    def boxed(at, w, d, h, color, labels, **more):
        parcel(p, 0, 0, 0, w, d, h, color, 0, labels=labels, **more)
        for v in p.last:
            v.co = at @ v.co
    boxed(T(0.42, 0.10, 0, 1), 1.90, 2.10, 1.26, "#a9814a", (("n", "frag", 0.1, 0.25, 0.44), ("w", "old_1", 0, 0.05, 0.62), ("e", "stamp_moon", 0.45, 0.45, 0.42), ("s", "old_2", 0, 0, 0.62)))
    for i, (h, c, art) in enumerate(((0.44, "#3f5a44", "spine_3"), (0.40, "#7b2f2a", "spine_5"), (0.42, "#27405c", "spine_1"), (0.42, "#5b3b5f", "spine_0"), (0.40, "#8a6a2f", "spine_6"))):
        tome(p, T(-0.98 + 0.02 * (i % 2), 0.10, (0, 0.44, 0.84, 1.26, 1.68)[i], (91, 88, 93, 89, 92)[i]), 2.05 - 0.05 * i, 0.80, h, c, art)
    boxed(T(0.10, 0.36, 1.27, -4), 1.15, 1.45, 0.86, "#7d8c8a", (("s", "old_3", 0, 0, 0.50), ("n", "postmark_big", 0, 0, 0.5), ("w", "stamp_moon", 0.3, 0.2, 0.4), ("e", "unknown", 0, 0, 0.2)), tape=None)
    packet(p, random.Random(3), 0, 0, 0.62, 0.84, 1.5, m=T(1.02, -0.60, 1.27, 3), color="#a0705a")
    packet(p, random.Random(5), 0, 0, 1.10, 0.62, 0.62, m=T(0.08, -0.98, 1.27, -3), color="#b98f56")
    yield p


def strewn():
    """Tonight they are loose. Along the shelves and round the crates some lie on the floor, face up, as if they had tried."""
    r = random.Random(77)
    p = Round(77)
    keep = [(q["at"][0], q["at"][1], max(q["size"][:2]) * 0.62) for k, q in plan.Q.solids.items() if k.split(".")[-1].split("_")[0] in ("crate", "console", "stairs", "base", "armchair", "table", "desk", "globe")]
    n = 0
    while n < 58:
        up = n >= 46                                                        # the last dozen on the galleries
        deg, d = r.uniform(0, 360), (r.uniform(14.6, 17.4) if up else (r.uniform(11.2, 17.2) if r.random() < 0.85 else r.uniform(4.6, 8.0)))
        if up and not (208 < deg < 299 or 61 < deg < 152) or not up and 172 < deg < 188:
            continue
        x, y, _ = pos(deg, d)
        if any(math.hypot(x - a, y - b) < c + 0.4 for a, b, c in keep):
            continue
        w = r.choice((0.62, 0.72, 0.80))
        m = Matrix.Translation((x, y, (G if up else F) + 0.016)) @ Matrix.Rotation(math.radians(r.uniform(0, 360)), 4, "Z") @ Matrix.Rotation(math.radians(-90 + r.uniform(0, 7)), 4, "X") @ Matrix.Translation((0, -0.02, -w * 0.32))
        card(p, m, w, w * 0.65, 0.016, r.choice(PAPERS), art=r.choice(FRONTS) if r.random() < 0.6 else None)
        n += 1
        if n % 20 == 0:
            yield p
            p = Round(77 + n)
    yield p


def banker(p, m, on=True):
    """A reading lamp with a green shade."""
    q = lambda *v: m @ Vector(v)
    rod(p, q(0, 0, 0), q(0, 0, 0.05), 0.17, GILT, TIN, 10, 0.15, soft=False)
    rod(p, q(0, 0, 0.05), q(0, 0.02, 0.52), 0.028, GILT, TIN, 6, cap="")
    w, o = 0.36, [(-0.17, 0.42), (-0.13, 0.54), (0.0, 0.60), (0.13, 0.54), (0.17, 0.42)]
    for (y0, z0), (y1, z1) in zip(o, o[1:]):
        vs = [p.bm.verts.new(q(x, y, z)) for x, y, z in ((-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1))]
        face(p, vs, "#2f9a63", PLASTIC, True, ((0, 0), (0.1, 0), (0.1, 0.02), (0, 0.02)))
        face(p, [p.bm.verts.new(v.co) for v in vs[::-1]], "#cfe8b8", PLASTIC, True, ((0, 0), (0.1, 0), (0.1, 0.02), (0, 0.02)))
    for s in (-1, 1):
        vs = [p.bm.verts.new(q(s * w, y, z)) for y, z in (o if s < 0 else o[::-1])]
        face(p, vs, "#2f9a63", PLASTIC, True, [(0, 0)] * 5)
    if on:
        c = q(0, 0, 0.47)
        glim(p, c.x, c.y, c.z, 0.075, "#ffe0a0", 5.0, 0.8, 6, 3)
        p.halo(c.x, c.z + 0.05, 0.75, "#3ddc84", c.y, power=0.22, phase=calm(p.rng))
    return p


def furniture():
    # the armchair somebody has just left
    deg, r_ = 214, 16.5
    p = Round(170)
    W = lambda x, y, z, yaw=0.0: frame_at(deg, x, r_ + y, G + z, yaw)
    cloth, piping = "#5b3b5f", "#d9a441"
    for x in (-0.85, 0.85):
        for y in (-0.7, 0.75):
            rod(p, W(x, y, 0) @ Vector(), W(x, y, 0.22) @ Vector(), 0.06, WALNUT, WOOD, 6, 0.09)
    m = W(0, 0, 0)
    pillow = lambda x0, x1, y0, y1, z0, z1, c, mat=DENIM, b=0.10: puff(p, m, x0, x1, y0, y1, z0, z1, c, mat, b)
    pillow(-1.02, 1.02, -0.88, 0.92, 0.20, 0.74, cloth)
    pillow(-0.66, 0.66, -0.92, 0.45, 0.72, 0.98, "#8a5a70", DENIM, 0.12)                    # the seat, still dented
    pillow(-1.10, -0.66, -0.90, 0.80, 0.55, 1.30, shade(cloth, 1.06), DENIM, 0.14)
    pillow(0.66, 1.10, -0.90, 0.80, 0.55, 1.30, shade(cloth, 1.06), DENIM, 0.14)
    pillow(-0.98, 0.98, 0.42, 0.94, 0.60, 2.28, cloth, DENIM, 0.18)
    pillow(-0.52, 0.52, 0.24, 0.50, 0.98, 1.66, "#c9973c", KNIT, 0.12)
    for x in (-0.45, 0, 0.45):
        for z in (1.78, 2.06):
            a = W(x, 0.435, z)
            rod(p, a @ Vector((0, 0, 0)), a @ Vector((0, -0.04, 0)), 0.05, piping, TIN, 6, soft=False, lit=6)
    for i in range(5):                                                                      # a blanket slides off its arm
        z0, z1 = 1.34 - 0.24 * i, 1.34 - 0.24 * (i + 1)
        vs = [p.bm.verts.new(m @ Vector(v)) for v in ((-1.13 - 0.02 * (i % 2), -0.10 - 0.05 * i, z0), (-1.13 - 0.02 * (i % 2), -0.72 - 0.03 * i, z0), (-1.13 - 0.02 * ((i + 1) % 2), -0.72 - 0.03 * (i + 1), z1), (-1.13 - 0.02 * ((i + 1) % 2), -0.10 - 0.05 * (i + 1), z1))]
        face(p, vs, "#2f7f78", KNIT, True, ((0, z0 / 2), (0.31, z0 / 2), (0.31, z1 / 2), (0, z1 / 2)))
    vs = [p.bm.verts.new(m @ Vector(v)) for v in ((-1.13, -0.10, 1.34), (-1.13, -0.72, 1.34), (-0.62, -0.70, 1.33), (-0.62, -0.12, 1.33))]
    face(p, vs[::-1], "#2f7f78", KNIT, True, ((0, 0), (0.3, 0), (0.3, 0.25), (0, 0.25)))
    for s in (-1, 1):                                                                         # slippers
        a = W(s * 0.24 + 0.05, -1.22, 0.0, 10 * s)
        puff(p, a, -0.10, 0.10, -0.24, 0.22, 0, 0.10, "#7b2f2a", KNIT, 0.05)
    yield p
    # the little table: tea, a lamp, a note
    deg, r_ = 223.5, 16.9
    p = Round(171)
    x, y, _ = pos(deg, r_)
    ring(p, [(0.0001, G + 1.08), (0.60, G + 1.08), (0.65, G + 1.12), (0.65, G + 1.18), (0.0001, G + 1.18)], [WALNUT, NUTMEG, NUTMEG, shade(NUTMEG, 1.12)], WOOD, n=20, mid=(x, y), out=True)
    ring(p, [(0.36, G), (0.36, G + 0.06), (0.12, G + 0.16), (0.08, G + 0.5), (0.13, G + 0.62), (0.08, G + 0.74), (0.12, G + 1.08)], WALNUT, WOOD, n=10, mid=(x, y), out=True, soft=True)
    banker(p, frame_at(deg, 0.28, r_ + 0.22, G + 1.18, 18))
    a = frame_at(deg, -0.26, r_ - 0.18, G + 1.18)
    c = a @ Vector()
    ring(p, [(0.02, c.z), (0.17, c.z), (0.20, c.z + 0.035)], "#e6d3a4", PLASTIC, n=12, mid=(c.x, c.y), out=True)
    ring(p, [(0.08, c.z + 0.02), (0.12, c.z + 0.09), (0.13, c.z + 0.23), (0.115, c.z + 0.23), (0.105, c.z + 0.19), (0.0001, c.z + 0.19)], ["#27405c", "#27405c", "#e6d3a4", "#e6d3a4", "#6a3c1c"], PLASTIC, n=12, mid=(c.x, c.y), out=True)
    b = frame_at(deg, 0.20, r_ - 0.34, G + 1.18, -14)
    card(p, b @ Matrix.Rotation(math.radians(-12), 4, "X"), 0.42, 0.29, 0.012, "#e6cf8e", art="note_back", sides="flrt")
    yield p
    # the desk with the register
    deg, r_ = 137, 16.6
    p = Round(172)
    m = frame_at(deg, 0, r_, G)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.62, s * 1.54))
        block(p, x0, x1, -0.62, 0.62, 0.0, 1.24, WALNUT, WOOD, "flrb", m=m)
        for j in range(3):
            block(p, x0 + 0.05, x1 - 0.05, -0.66, -0.62, 0.10 + 0.38 * j, 0.44 + 0.38 * j, NUTMEG, WOOD, "flrtu", "f", m=m)
            rod(p, m @ Vector(((x0 + x1) / 2, -0.66, 0.27 + 0.38 * j)), m @ Vector(((x0 + x1) / 2, -0.73, 0.27 + 0.38 * j)), 0.045, GILT, TIN, 6, soft=False)
    block(p, -0.62, 0.62, 0.40, 0.46, 0.2, 1.24, shade(WALNUT, 0.9), WOOD, "fb", m=m)
    block(p, -1.62, 1.62, -0.72, 0.70, 1.24, 1.38, shade(NUTMEG, 1.05), WOOD, "flrbtu", m=m)
    block(p, -0.72, 0.72, -0.60, 0.42, 1.38, 1.388, "#24503c", DENIM, "t", m=m)
    bk = m @ Matrix.Translation((0, -0.12, 1.39)) @ Matrix.Rotation(math.radians(180), 4, "Z")            # it lies open for whoever sits behind
    block(p, -0.60, 0.60, -0.40, 0.40, 0.0, 0.03, "#7b2f2a", PAPER, "flrbt", "t", m=bk)
    for s in (-1, 1):
        for j in range(3):
            x0, x1 = [0.02, 0.18, 0.38][j], [0.18, 0.38, 0.57][j]
            z0, z1 = [0.05, 0.13, 0.115][j], [0.13, 0.115, 0.06][j]
            q = [(s * x0, -0.37, z0), (s * x1, -0.37, z1), (s * x1, 0.37, z1), (s * x0, 0.37, z0)]
            vs = [p.bm.verts.new(bk @ Vector(v)) for v in (q if s > 0 else q[::-1])]
            face(p, vs, "#ead9ae", PAPER, True, ((0, 0), (0.05, 0), (0.05, 0.15), (0, 0.15)) if s > 0 else ((0, 0.15), (0.05, 0.15), (0.05, 0), (0, 0)))
            u0, v0, u1, v1, _ = kit.DECALS["page_r" if s > 0 else "page_l"]
            a, b = (x0 - 0.02) / 0.55, (x1 - 0.02) / 0.55
            if s < 0:
                a, b = 1 - b, 1 - a
                q = [(-x1, -0.37, z1), (-x0, -0.37, z0), (-x0, 0.37, z0), (-x1, 0.37, z1)]
            vs = [p.bm.verts.new(bk @ Vector((v[0], v[1], v[2] + 0.012))) for v in q]
            face(p, vs, KRAFT, PRINT, True, ((u0 + (u1 - u0) * a, v0), (u0 + (u1 - u0) * b, v0), (u0 + (u1 - u0) * b, v1), (u0 + (u1 - u0) * a, v1)))
        q = [(s * 0.02, 0, 0.03), (s * 0.02, 0, 0.05), (s * 0.18, 0, 0.13), (s * 0.38, 0, 0.115), (s * 0.57, 0, 0.06), (s * 0.57, 0, 0.03)]
        for y, d in ((-0.37, -1), (0.37, 1)):
            vs = [p.bm.verts.new(bk @ Vector((a, y, c))) for a, _, c in (q if s * d > 0 else q[::-1])]
            face(p, vs, "#c4ab78", PAPER, True, [(0, 0)] * 6)
    banker(p, m @ Matrix.Translation((-1.12, 0.10, 1.38)) @ Matrix.Rotation(math.radians(24), 4, "Z"))
    c = m @ Vector((1.05, 0.10, 1.38))                                                         # ink and a pen, a bell, a stamp
    ring(p, [(0.15, c.z), (0.16, c.z + 0.16), (0.07, c.z + 0.20), (0.07, c.z + 0.26), (0.05, c.z + 0.26)], ["#26336f", "#26336f", GILT, GILT], PLASTIC, n=8, mid=(c.x, c.y), out=True)
    rod(p, c + Vector((0, 0, 0.18)), c + Vector((0.16, 0.10, 0.72)), 0.018, "#efe2c0", PAPER, 5, 0.05)
    c = m @ Vector((0.86, -0.42, 1.38))
    block(p, -0.12, 0.12, -0.07, 0.07, 0, 0.07, WALNUT, WOOD, "flrbt", m=Matrix.Translation(c))
    rod(p, c + Vector((0, 0, 0.07)), c + Vector((0, 0, 0.27)), 0.035, NUTMEG, WOOD, 8, 0.05)
    # a chair, pushed back in a hurry
    a = frame_at(deg - 5.2, 0, r_ + 0.40, G, 214)
    for x in (-0.36, 0.36):
        rod(p, a @ Vector((x * 1.12, -0.40, 0)), a @ Vector((x, -0.34, 0.76)), 0.045, WALNUT, WOOD, 6, 0.055, cap="")
        rod(p, a @ Vector((x * 1.12, 0.44, 0)), a @ Vector((x, 0.36, 0.78)), 0.045, WALNUT, WOOD, 6, 0.055, cap="")
        rod(p, a @ Vector((x, 0.36, 0.78)), a @ Vector((x * 0.94, 0.50, 1.78)), 0.05, WALNUT, WOOD, 6, 0.04)
        rod(p, a @ Vector((x * 1.05, -0.37, 0.34)), a @ Vector((x * 1.05, 0.40, 0.34)), 0.028, NUTMEG, WOOD, 5, cap="")
    puff(p, a, -0.44, 0.44, -0.42, 0.42, 0.76, 0.90, "#24503c", DENIM, 0.07)
    for z, h in ((1.12, 0.10), (1.36, 0.10), (1.60, 0.16)):
        y = 0.36 + 0.14 * (z - 0.78)
        block(p, -0.36, 0.36, y - 0.02, y + 0.03, z, z + h, NUTMEG, WOOD, "flrbtu", "fbt", m=a)
    yield p
    # the stand of the globe
    x, y, _ = pos(150.5, 16.2)
    p = Round(173)
    for i in range(3):
        a = math.tau * i / 3 + 0.5
        c = Vector((math.cos(a), math.sin(a), 0))
        o = Vector((x, y, G))
        pipe(p, [o + c * 0.62 + Vector((0, 0, 0.03)), o + c * 0.50 + Vector((0, 0, 0.12)), o + c * 0.20 + Vector((0, 0, 0.34)), o + Vector((0, 0, 0.52))], 0.05, WALNUT, WOOD, 6)
    rod(p, (x, y, G + 0.45), (x, y, G + 0.66), 0.09, GILT, TIN, 8)
    tilt = Matrix.Translation((x, y, G + 1.50)) @ Matrix.Rotation(math.radians(20), 4, "Z")
    pts = [tilt @ Vector((math.sin(math.radians(b)) * 0.86, 0, math.cos(math.radians(b)) * 0.86)) for b in range(0, 181, 15)]
    pipe(p, pts, 0.035, GILT, TIN, 6)
    rod(p, pts[0], pts[0] + (pts[0] - pts[-1]).normalized() * 0.10, 0.05, FOILY, TIN, 6)
    ring(p, [(0.93, G + 1.44), (1.0, G + 1.44), (1.0, G + 1.50), (0.80, G + 1.50)], WALNUT, WOOD, n=20, mid=(x, y), out=True)
    ring(p, [(0.80, G + 1.50), (0.80, G + 1.44), (0.93, G + 1.44)], WALNUT, WOOD, n=20, mid=(x, y), out=True)
    for i in range(3):
        a = math.tau * i / 3 + 0.5
        rod(p, (x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, G + 0.60), (x + math.cos(a) * 0.88, y + math.sin(a) * 0.88, G + 1.45), 0.03, GILT, TIN, 5, cap="")
    yield p


def puff(p, m, x0, x1, y0, y1, z0, z1, color, mat=DENIM, b=0.1):
    """A cushion: a box with its edges taken off."""
    xs, ys, zs = (x0, x0 + b, x1 - b, x1), (y0, y0 + b, y1 - b, y1), (z0, z0 + b * 0.7, z1 - b * 0.7, z1)
    v = {}
    def at(i, j, k):
        if (i, j, k) not in v:
            v[(i, j, k)] = p.bm.verts.new(m @ Vector((xs[i], ys[j], zs[k])))
        return v[(i, j, k)]
    k_ = (2.2 if mat == KNIT else 1.0) / METRES[mat]
    def f(ix, tone, lit=True):
        q = [at(*i) for i in ix]
        loc = [(xs[i[0]], ys[i[1]], zs[i[2]]) for i in ix]
        n = (Vector(loc[1]) - Vector(loc[0])).cross(Vector(loc[2]) - Vector(loc[0]))
        a, c = (0, 2) if abs(n.y) >= max(abs(n.x), abs(n.z)) else ((1, 2) if abs(n.x) >= abs(n.z) else (0, 1))
        face(p, q, shade(color, tone), mat, lit, [(l[a] * k_, l[c] * k_) for l in loc], True)
    f(((1, 0, 1), (2, 0, 1), (2, 0, 2), (1, 0, 2)), 1.0)
    f(((2, 3, 1), (1, 3, 1), (1, 3, 2), (2, 3, 2)), 0.9)
    f(((3, 1, 1), (3, 2, 1), (3, 2, 2), (3, 1, 2)), 0.95)
    f(((0, 2, 1), (0, 1, 1), (0, 1, 2), (0, 2, 2)), 0.95)
    f(((1, 1, 3), (2, 1, 3), (2, 2, 3), (1, 2, 3)), 1.06)
    f(((1, 0, 2), (2, 0, 2), (2, 1, 3), (1, 1, 3)), 1.05)
    f(((2, 3, 2), (1, 3, 2), (1, 2, 3), (2, 2, 3)), 1.0)
    f(((3, 1, 2), (3, 2, 2), (2, 2, 3), (2, 1, 3)), 1.03)
    f(((0, 2, 2), (0, 1, 2), (1, 1, 3), (1, 2, 3)), 1.03)
    f(((2, 0, 1), (3, 1, 1), (3, 1, 2), (2, 0, 2)), 1.0)
    f(((3, 2, 1), (2, 3, 1), (2, 3, 2), (3, 2, 2)), 0.95)
    f(((1, 3, 1), (0, 2, 1), (0, 2, 2), (1, 3, 2)), 0.95)
    f(((0, 1, 1), (1, 0, 1), (1, 0, 2), (0, 1, 2)), 1.0)
    f(((2, 0, 2), (3, 1, 2), (2, 1, 3)), 1.02)
    f(((3, 2, 2), (2, 3, 2), (2, 2, 3)), 1.0)
    f(((1, 3, 2), (0, 2, 2), (1, 2, 3)), 1.0)
    f(((0, 1, 2), (1, 0, 2), (1, 1, 3)), 1.02)
    f(((1, 1, 0), (2, 1, 0), (2, 0, 1), (1, 0, 1)), 0.8)
    f(((2, 2, 0), (1, 2, 0), (1, 3, 1), (2, 3, 1)), 0.8)
    f(((2, 1, 0), (2, 2, 0), (3, 2, 1), (3, 1, 1)), 0.8)
    f(((1, 2, 0), (1, 1, 0), (0, 1, 1), (0, 2, 1)), 0.8)
    return p


def reserved():
    """In the middle of the east wall one compartment is empty, lined with velvet and lit: for a plane that is sure to come."""
    p = Round(175)
    y = -0.02
    x0, x1, z0, z1 = -1.0, 1.0, 8.75, 10.45
    for a, b, c, d in ((x0 - 0.16, x1 + 0.16, z0 - 0.18, z0), (x0 - 0.16, x1 + 0.16, z1, z1 + 0.16), (x0 - 0.16, x0, z0, z1), (x1, x1 + 0.16, z0, z1)):
        block(p, a, b, -0.10, 0.2, c, d, GILT, TIN, "flrtu", "f", b - a < 0.3)
    q, a, b = 0.72, 0.22, 0.16                                                    # how deep it is, how much narrower and lower at the back
    B = ((x0 + a, q, z0 + b), (x1 - a, q, z0 + b), (x1 - a, q, z1 - b), (x0 + a, q, z1 - b))
    E = ((x0, -0.02, z0), (x1, -0.02, z0), (x1, -0.02, z1), (x0, -0.02, z1))
    for vs, c in ((B, VELVET), ((E[0], E[1], B[1], B[0]), shade(VELVET, 1.25)), ((E[1], E[2], B[2], B[1]), shade(VELVET, 1.05)), ((E[2], E[3], B[3], B[2]), shade(VELVET, 0.8)), ((E[3], E[0], B[0], B[3]), shade(VELVET, 1.05))):
        face(p, [p.bm.verts.new(v) for v in vs], c, DENIM, True, [(v[0] / 2, (v[1] + v[2]) / 2) for v in vs])
    for x, z, k in ((-0.52, 9.95, 0.10), (0.50, 10.12, 0.07), (0.62, 9.45, 0.06), (-0.64, 9.40, 0.07), (0.10, 10.20, 0.06), (0.30, 9.72, 0.045), (-0.22, 9.75, 0.05)):
        face(p, [p.bm.verts.new((x + u, q - 0.02, z + v)) for u, v in star(k, k * 0.42, 5)], FOILY, FOIL)
    rod(p, (0, 0.26, z0 + 0.42), (0, 0.26, z0 + 0.76), 0.012, GILT, TIN, 5)                             # the stand on which it will sit
    pipe(p, [(-0.16, 0.12, z0 + 0.80), (0, 0.26, z0 + 0.75), (0.16, 0.12, z0 + 0.80)], 0.012, GILT, TIN, 5)
    for u in (-1, 1):                                                                                   # curtains
        for j in range(4):
            xa, xb = u * (1.0 - 0.055 * j), u * (1.0 - 0.055 * (j + 1))
            ya, yb = -0.01 + 0.05 * (j % 2), -0.01 + 0.05 * ((j + 1) % 2)
            vs = [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)]
            face(p, [p.bm.verts.new(v) for v in (vs if u < 0 else vs[::-1])], shade("#7b2f3f", 1.0 if j % 2 else 0.8), DENIM, True, [(v[0], v[2] / 2) for v in (vs if u < 0 else vs[::-1])])
    puff(p, M(0, 0.24, z0 + 0.05), -0.55, 0.55, -0.20, 0.20, 0, 0.22, "#8a2f45", DENIM, 0.09)                     # the cushion
    for s in (-1, 1):
        for t in (-1, 1):
            rod(p, (s * 0.52, 0.24 + t * 0.18, z0 + 0.15), (s * 0.60, 0.24 + t * 0.23, z0 + 0.12), 0.04, GILT, KNIT, 5)
    w = 0.56 * kit.DECALS["reserved"][4]
    block(p, -w / 2, w / 2, -0.172, -0.10, z0 - 0.66, z0 - 0.10, "#8d6426", TIN, "lrtu", "")
    ink_on(p, "reserved", 0, z0 - 0.38, 0.56, -0.175)
    glim(p, 0, 0.06, z1 - 0.09, 0.055, "#ffe0a0", 6, 0.9)
    return put(p, ang(25))


# =============================================================================================================================================
# What moves
# =============================================================================================================================================
def post_door():
    """The round-headed door between tin and velvet. Both sides are worth a look."""
    p = Round(1)
    o = [(-1.77, 0.0), (1.77, 0.0), (1.77, 3.20)] + arc(1.77, 0, 180, 14, 0, 3.20)[1:-1] + [(-1.77, 3.20)]
    p.sheet(o, IRONB, t=0.24, mat=TIN, bevel=0.05, back=True).move(0, -0.12, 0)
    for s in (0, 1):
        m = p.mark()
        p.band(offset(o, -0.13), 0.13, GILT, y=-0.135, mat=TIN)
        for i in range(18):
            a = math.radians(-20 + 220 * i / 17)
            p.bolt(math.cos(a) * 1.64, 3.20 + math.sin(a) * 1.64, 0.05, -0.14, GILT) if s == 0 and i % 2 == 0 else None
        z = 3.02
        p.sheet(circle(1.24, 28, 0, z), GILT, t=0.06, mat=TIN, bevel=0.025).move(0, -0.18, 0)
        p.sheet(circle(1.10, 28, 0, z), NIGHT, t=0, mat=DENIM).move(0, -0.192, 0)
        big, small = arc(0.80, 52, 308, 18, -0.04, z), arc(0.66, 294, 66, 14, 0.26, z)
        p.sheet(big + small, "#f0e2bd", t=0.025, mat=PAPER, bevel=0.0).move(0, -0.222, 0)
        for x, zz, k in ((0.46, z + 0.42, 0.13), (0.62, z - 0.18, 0.09), (0.22, z - 0.62, 0.08), (0.30, z + 0.05, 0.07)):
            p.sheet(star(k, k * 0.42, 5, x, zz), FOILY, t=0, mat=FOIL).move(0, -0.204, 0)
        p.box(1.9, 0.08, 0.44, GILT, mat=TIN, bottom=True).move(0, -0.16, 0.92)
        p.box(1.5, 0.03, 0.10, "#0d1024", mat=PLASTIC, bottom=True).move(0, -0.205, 1.09)                                # LETTERS go in here
        for x in (-1.36, 1.36):
            p.box(0.20, 0.08, 2.0, IRONP, mat=TIN).move(x, -0.16, 0.30)
        p.group(m)
        if s == 0:
            p.turn(180, "Z")
    return p


def iris_blade():
    """One of eight petals: hinged at the rim, lying flat with its point in the middle. It opens like a flower, upwards. Below it is a piece of sky."""
    p = Round(2)
    R, w = 8.4, 26.5
    rim = [(R - R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), 0.10 * a / w) for a in (-w, -w / 2, 0, w / 2, w)]
    tip = (R + 0.05, 0.0, 0.0)
    for side, c in ((-1, "#1b2766"), (1, "#6f7db0")):
        for a, b in zip(rim, rim[1:]):
            q = [p.bm.verts.new((v[0], v[1], v[2] + side * 0.03)) for v in (a, b, tip)]
            f = face(p, q, c, CARD if side < 0 else TIN, True, [(v.co.x / 8, v.co.y / 8) for v in q])
            f.normal_update()
            if (f.normal.z > 0) != (side > 0):
                f.normal_flip()
    for a, c in ((rim[0], GILT), (rim[-1], GILT)):                                      # brass along its edges
        rod(p, a, tip, 0.07, c, TIN, 5, 0.03, cap="")
    pts = [Vector(v) for v in rim]
    pipe(p, pts, 0.09, GILT, TIN, 5)
    r = random.Random(7)
    for i in range(9):
        x = r.uniform(1.2, 6.0)
        y = r.uniform(-0.75, 0.75) * (R - x) * 0.42
        k = r.choice((0.10, 0.14, 0.2))
        z = 0.10 * math.degrees(math.atan2(y, R - x)) / w - 0.045
        q = [p.bm.verts.new((x + a, y + b, z)) for a, b in star(k, k * 0.42, 5)[::-1]]
        face(p, q, FOILY, FOIL)
    rod(p, (0.02, -0.5, 0), (0.02, 0.5, 0), 0.15, "#4b5690", TIN, 8, cap="ab")
    return p


def trail_bulb():
    p = Round(3)
    ring(p, [(0.13, 0.0), (0.12, 0.025), (0.075, 0.03)], GILT, TIN, n=8, mid=(0, 0), out=True)
    ph = calm(p.rng)
    p.ball(0.075, GOLD, n=8, rings=4, mat=NEON, z1=0.5).move(0, 0, 0.025)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (ph, 0.5)
    p.halo(0, 0.08, 0.40, GOLD, 0, phase=ph)
    return p


def tube_glass():
    """Four metres of tube: a brass collar, thin rods, and the shine of glass that is only there where one looks along it."""
    p = Round(4)
    o = [(2.60, 0.0), (2.80, 0.05), (2.80, 0.12), (2.72, 0.16), (2.80, 0.20), (2.80, 0.27), (2.60, 0.32)]
    ring(p, o, [shade(GILT, 0.8), GILT, shade(GILT, 0.7), shade(GILT, 1.1), GILT, shade(GILT, 1.15)], TIN, n=32, mid=(0, 0), out=True)
    ring(p, [(2.58, 0.0), (2.58, 0.32)], shade(GILT, 0.7), TIN, n=32, mid=(0, 0))
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        rod(p, (math.cos(a) * 2.62, math.sin(a) * 2.62, 0.3), (math.cos(a) * 2.62, math.sin(a) * 2.62, 4.0), 0.028, "#bfe9dc", PLASTIC, 5, cap="", lit=5)
    ph = calm(p.rng)
    for i in range(18):
        a = math.tau * i / 18
        x, y = math.cos(a) * 2.58, math.sin(a) * 2.58
        p._glow([Vector((x, y, 0.3)), Vector((x, y, 2.1)), Vector((x, y, 3.9))], [Vector((0, 0, 1))] * 3, [v * 0.035 for v in lin(MINT)], 0.30, False, ph, 3.6)
    return p


def rounder(p):
    """Smooth from one face to the next: papier-mache, wool, planets."""
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    return p


def lathe_gap(p, prof, colors, mat, n, gap, soft=False):
    """Like ring(), but some faces are left out: gap(board, stretch)."""
    return ring(p, prof, lambda i, j: None if gap(i, j) else (colors[j] if not callable(colors) else colors(i, j)), mat, n=n, mid=(0, 0), out=True, soft=soft)


def capsule():
    """A parcel in the shape of a bullet: brass, brown paper, airmail stripes, a round window with a seat of felt behind it, and a small flag."""
    p = Round(5)
    n = 28
    brown, brass2 = "#b98f56", shade(GILT, 1.1)
    # which boards are the opening: the front, that is -y, lies at 270 degrees
    front = lambda i: abs(((360.0 * (i + 0.5) / n) - 270 + 180) % 360 - 180) < 31
    prof = [(0.62, 0.0), (0.98, 0.04), (1.10, 0.20), (1.10, 0.34), (1.14, 0.40), (1.16, 0.80), (1.16, 1.85), (1.14, 1.98), (1.06, 2.10), (0.96, 2.32), (0.74, 2.60), (0.42, 2.82), (0.12, 2.92), (0.0001, 2.93)]
    cols = [shade(GILT, 0.8), GILT, GILT, brass2, brown, brown, brown, GILT, "#e6d3a4", "#e6d3a4", "#e6d3a4", GILT, GILT]
    def paint(i, j):
        if j in (8, 9, 10):                                                               # airmail stripes run up the nose
            return ("#b23a35", "#e9dcba", "#2f5596", "#e9dcba")[i % 4]
        return shade(cols[j], 1.0 if (i + j) % 2 else 0.95)
    rim = lambda i, j: ("#b23a35", "#e9dcba", "#2f5596", "#e9dcba")[i % 4]
    lathe_gap(p, prof, paint, PAPER, n, lambda i, j: front(i) and j in (5, 6))
    for z in (0.44, 0.60):                                                                 # the striped rim of an airmail letter runs round it
        ring(p, [(1.172, z), (1.172, z + 0.11)], rim, PAPER, n=56, mid=(0, 0), out=True)
    # inside: felt, buttoned
    ring(p, [(0.0001, 0.72), (1.02, 0.72), (1.05, 0.80), (1.05, 1.85), (0.8, 2.15), (0.0001, 2.3)], [VELVET, VELVET, "#a5484f", "#a5484f", "#a5484f"], KNIT, n=n, mid=(0, 0), scale=2.2)
    puff(p, M(0, 0.18, 0.72), -0.62, 0.62, -0.62, 0.50, 0, 0.30, "#c9973c", KNIT, 0.12)
    puff(p, M(0, 0.62, 0.95), -0.50, 0.50, -0.10, 0.16, 0, 0.92, "#c9973c", KNIT, 0.10)
    for x in (-0.22, 0.22):
        for z in (1.28, 1.62):
            rod(p, (x, 0.52, z), (x, 0.48, z), 0.04, "#7b2f2a", PLASTIC, 6, soft=False, lit=6)
    # the frame of the window, bolted on
    a0, a1 = math.radians(270 - 36), math.radians(270 + 36)
    seg = 8
    for (z0, z1) in ((0.70, 0.84), (1.84, 1.98)):
        for i in range(seg):
            u0, u1 = a0 + (a1 - a0) * i / seg, a0 + (a1 - a0) * (i + 1) / seg
            P = lambda u, k, z: (math.cos(u) * k, math.sin(u) * k, z)
            for q, c in (((P(u0, 1.22, z0), P(u1, 1.22, z0), P(u1, 1.22, z1), P(u0, 1.22, z1)), GILT), ((P(u0, 1.22, z1), P(u1, 1.22, z1), P(u1, 1.02, z1), P(u0, 1.02, z1)), brass2), ((P(u0, 1.02, z0), P(u1, 1.02, z0), P(u1, 1.22, z0), P(u0, 1.22, z0)), shade(GILT, 0.7))):
                face(p, [p.bm.verts.new(v) for v in q], c, TIN, True, ((0, 0), (0.05, 0), (0.05, 0.05), (0, 0.05)))
    for u in (a0, a1):
        x, y = math.cos(u) * 1.17, math.sin(u) * 1.17
        rod(p, (x, y, 0.74), (x, y, 1.94), 0.085, GILT, TIN, 8)
    # string round the parcel, stamps, an address
    for a in (0, 60, 120, 180):
        c, e = math.cos(math.radians(a)), math.sin(math.radians(a))
        rod(p, (c * 1.165, e * 1.165, 0.40), (c * 1.165, e * 1.165, 1.98), 0.022, "#efe2c0", KNIT, 4, cap="", lit=4)
    for deg, art, z, h in ((0, "stamp_moon", 1.45, 0.62), (28, "postmark_big", 1.40, 0.42), (90, "env_e", 1.28, 0.70), (180, "par_avion", 1.52, 0.36), (180, "frag", 1.03, 0.36), (145, "stamp_moon", 1.40, 0.44)):
        w = h * kit.DECALS[art][4]
        m = Matrix.Rotation(math.radians(deg + 90), 4, "Z") @ Matrix.Translation((0, -1.20, z - h / 2))
        ink(p, art, m, w, h, 0.0)
    for i in range(3):                                                                     # fins, cut from an envelope
        a = math.radians(90 + 120 * i)
        c = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-c.y, c.x, 0)) * 0.03
        q = [c * 1.06 + Vector((0, 0, 0.36)), c * 1.52 + Vector((0, 0, 0.0)), c * 1.52 + Vector((0, 0, 0.34)), c * 1.14 + Vector((0, 0, 0.95))]
        for sd in (1, -1):
            vs = [p.bm.verts.new(v + s * sd) for v in (q if sd < 0 else q[::-1])]
            face(p, vs, "#b23a35", PAPER, True, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
    rod(p, (0, 0, 2.90), (0, 0, 3.55), 0.022, GILT, TIN, 5)
    for sd in (0, 1):
        q = [(0.02, 0, 3.52), (0.56, 0.05, 3.43), (0.44, 0.02, 3.32), (0.58, -0.04, 3.20), (0.02, 0, 3.12)]
        face(p, [p.bm.verts.new((x, y - 0.006 + 0.012 * sd, z)) for x, y, z in (q[::-1] if sd == 0 else q)], "#efe2c0", PAPER, True, [(x, z) for x, _, z in (q[::-1] if sd == 0 else q)])
        face(p, [p.bm.verts.new((x, y - 0.012 + 0.024 * sd, z)) for x, y, z in ([(0.05, 0, 3.38), (0.05, 0, 3.26), (0.50, 0.0, 3.31)] if sd == 0 else [(0.05, 0, 3.26), (0.05, 0, 3.38), (0.50, 0.0, 3.31)])], "#2f5596", PAPER)
    ph = calm(p.rng)
    p.ball(0.07, "#ffe0a0", n=6, rings=3, mat=NEON).move(0, 0.1, 2.06)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (ph, 0.5)
    p.halo(0, 2.06, 0.55, "#ffcf86", 0.1, power=0.8, phase=ph)
    return p


def plate():
    """Where the stamp goes: a pad in a brass frame, and a lamp that looks down on it."""
    p = Round(6)
    w, h = 1.70, 1.25
    p.sheet(rrect(w, h, 0.07, 0, -h / 2), "#8d6426", t=0.10, mat=TIN, bevel=0.03).move(0, -0.10, 0)
    p.sheet(rect(w - 0.16, h - 0.16, 0, -h / 2 + 0.08), "#f1e6cb", t=0.04, mat=PAPER).move(0, -0.13, 0)
    p.printed("stamp_here", 0, 0, h - 0.17, -0.145, w=w - 0.17)
    for x in (-1, 1):
        for z in (-1, 1):
            p.bolt(x * (w / 2 - 0.055), z * (h / 2 - 0.055), 0.03, -0.10, GILT)
    pipe(p, [(0, -0.03, h / 2 - 0.02), (0, -0.04, h / 2 + 0.18), (0, -0.14, h / 2 + 0.30), (0, -0.30, h / 2 + 0.30)], 0.026, GILT, TIN, 6)
    ring(p, [(0.17, h / 2 + 0.16), (0.12, h / 2 + 0.27), (0.04, h / 2 + 0.34), (0.0001, h / 2 + 0.34)], [GILT, GILT, GILT], TIN, n=10, mid=(0, -0.34), out=True, soft=True)
    ring(p, [(0.04, h / 2 + 0.33), (0.12, h / 2 + 0.26), (0.168, h / 2 + 0.16)][::-1], "#fff0c8", PLASTIC, n=10, mid=(0, -0.34))
    glim(p, 0, -0.34, h / 2 + 0.19, 0.075, "#ffe0a0", 6.5, 1.0, 8, 4)
    return p


def needle():
    p = Round(7)
    for y, sd in ((-0.02, 1), (0.0, -1)):
        q = [(-0.03, -0.18), (0.03, -0.18), (0.010, 0.60), (0.0, 0.66), (-0.010, 0.60)]
        face(p, [p.bm.verts.new((x, y, z)) for x, z in q[::sd]], "#7b2f2a", PLASTIC)
    rod(p, (0, 0.0, 0), (0, -0.05, 0), 0.075, GILT, TIN, 10, soft=False)
    return p


def clock_hand():
    """Points up when it hangs straight. A crescent sits on its end."""
    p = Round(8)
    for y, sd in ((-0.03, 1), (0.0, -1)):
        q = [(-0.055, -0.34), (0.055, -0.34), (0.035, 0.80), (-0.035, 0.80)]
        face(p, [p.bm.verts.new((x, y, z)) for x, z in q[::sd]], "#1b2450", PLASTIC)
        o = arc(0.17, 200, 340, 8, 0, 0.98) + arc(0.19, 325, 215, 6, 0, 1.055)
        o = [(x, z) for x, z in shift(o, 0, 0, 1, 0)]
        face(p, [p.bm.verts.new((x, y - 0.002, z)) for x, z in (o if sd > 0 else o[::-1])], "#d9a441", TIN)
    rod(p, (0, 0.02, 0), (0, -0.09, 0), 0.13, GILT, TIN, 12, soft=False)
    return p


def gauge_segment():
    """A jam jar full of light. Five of them on a column show how far it is."""
    p = Round(9)
    ring(p, [(0.27, 0.0), (0.33, 0.02), (0.33, 0.08), (0.27, 0.10)], GILT, TIN, n=12, mid=(0, 0), out=True)
    ring(p, [(0.27, 0.38), (0.33, 0.40), (0.33, 0.46), (0.27, 0.48)], GILT, TIN, n=12, mid=(0, 0), out=True)
    ph = calm(p.rng)
    ring(p, [(0.24, 0.10), (0.285, 0.14), (0.285, 0.34), (0.24, 0.38)], GOLD, NEON, n=12, mid=(0, 0), out=True, soft=True)
    for f in p.bm.faces:
        if f[p.edge] == 2:
            for l in f.loops:
                l[p.aux].uv = (ph, 0.5)
    p.halo(0, 0.24, 0.85, GOLD, 0, power=0.75, phase=ph)
    return p


def lever():
    """Throws the switch. Origin in its axle; at rest it points up and leans back."""
    p = Round(10)
    rod(p, (-0.20, 0, 0), (0.20, 0, 0), 0.10, GILT, TIN, 8, cap="ab", soft=False)
    rod(p, (0, 0, 0), (0, 0, 1.30), 0.055, "#c9d0e6", TIN, 8, 0.045, cap="")
    p.ball(0.15, "#4fe3bd", n=12, rings=7, mat=PLASTIC).move(0, 0, 1.40)
    rod(p, (0, 0, 1.24), (0, 0, 1.30), 0.09, GILT, TIN, 8)
    return p


# --- the orrery: planets out of the kitchen drawer, on arms of brass that go round the tube -------------------------------------------------------------------------
def arm(p, R, drop, weight=0.42):
    """Collar, arm and counterweight; the planet hangs at (R, 0, -drop)."""
    ring(p, [(2.86, -0.18), (3.10, -0.14), (3.10, 0.14), (2.86, 0.18)], [shade(GILT, 0.8), GILT, shade(GILT, 1.1)], TIN, n=24, mid=(0, 0), out=True)
    ring(p, [(2.86, -0.18), (2.86, 0.18)], shade(GILT, 0.7), TIN, n=24, mid=(0, 0))
    rod(p, (3.05, 0, 0), (R, 0, 0), 0.10, GILT, TIN, 6, 0.06, cap="")
    pipe(p, [(3.05, 0, 0.10), (3.4, 0, 0.62), (4.2, 0, 0.72), (R * 0.72, 0, 0.10)], 0.035, "#c9d0e6", TIN, 5)
    rod(p, (-3.05, 0, 0), (-4.7, 0, 0), 0.08, GILT, TIN, 6, 0.06, cap="")
    rod(p, (-4.35, 0, 0), (-4.35 - weight, 0, 0), weight * 0.8, "#4b5690", TIN, 10, cap="ab", soft=False)
    if drop > 0.1:
        rod(p, (R, 0, 0.12), (R, 0, -drop), 0.035, "#c9d0e6", TIN, 5, cap="")
        rod(p, (R, 0, 0.06), (R, 0, 0.18), 0.12, FOILY, TIN, 8, soft=False)
    return p


def orb_button():
    p = arm(Round(11), 5.4, 0.7, 0.3)
    o = Vector((5.4, 0, -1.3))
    holes = [circle(0.09, 8, x, z) for x in (-0.17, 0.17) for z in (-0.17, 0.17)]
    p.sheet(circle(0.62, 22), "#c98f62", t=0.14, mat=PLASTIC, holes=holes, bevel=0.05, back=False).move(0, -0.07, 0)
    p.sheet(circle(0.62, 22), "#c98f62", t=0, mat=PLASTIC, holes=holes).turn(180, "Z").move(0, 0.071, 0)
    p.last = [v for v in p.bm.verts if abs(v.co.x) < 1 and abs(v.co.z) < 1 and abs(v.co.y) < 0.2]
    p.glast = []
    p.move(*o)
    return p


def orb_yarn():
    """Venus is a ball of wool."""
    p = arm(Round(12), 7.4, 0.9, 0.36)
    o = Vector((7.4, 0, -1.65))
    rounder(p.ball(0.80, "#d9724a", n=18, rings=12, mat=KNIT, scale=1.6).move(*o))
    r = random.Random(4)
    for i in range(9):                                                                       # threads across it
        q = Matrix.Rotation(r.uniform(0, math.pi), 3, Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized())
        pts = [o + q @ Vector((math.cos(a) * 0.82, math.sin(a) * 0.82, 0.10 * math.sin(3 * a))) for a in [math.tau * k / 12 for k in range(12)]]
        p.wire(pts, 0.035, shade("#e88a5c", r.uniform(0.8, 1.1)), KNIT, closed=True, k=3)
    for s in (-1, 1):
        a = Vector((0.55 * s, 0.35, 0.9))
        rod(p, o - a * 1.05, o + a * 1.15, 0.035, "#d2b67c", WOOD, 5)
        p.ball(0.09, "#27405c", n=7, rings=4, mat=PLASTIC).move(*(o + a * 1.2))
    return p


def orb_home():
    """The one we live on: patched denim, felt and one tiny letterbox. The Moon is out, says the tag on the empty hook."""
    p = arm(Round(13), 9.6, 1.0, 0.42)
    o = Vector((9.6, 0, -1.95))
    rounder(p.ball(1.0, "#3f63a6", n=22, rings=14, mat=DENIM).move(*o))
    r = random.Random(21)
    for lat, lon, k in ((28, 20, 0.52), (10, 80, 0.42), (-18, 40, 0.36), (35, 150, 0.60), (-5, 190, 0.40), (-35, 240, 0.44), (18, 265, 0.5), (45, 320, 0.36), (-30, 330, 0.38), (-50, 120, 0.34)):
        a, b = math.radians(lon), math.radians(lat)
        n = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        u = n.cross(Vector((0, 0, 1))).normalized()
        v = u.cross(n)
        m = 9
        pts = [(math.cos(math.tau * i / m) * k * r.uniform(0.6, 1.0), math.sin(math.tau * i / m) * k * r.uniform(0.6, 1.0)) for i in range(m)]
        w = [p.bm.verts.new(o + (n + u * x + v * z).normalized() * 1.02) for x, z in pts]
        c = p.bm.verts.new(o + n * 1.035)
        for i in range(m):
            f = face(p, (w[i], w[(i + 1) % m], c), r.choice(("#5f8f5a", "#c9973c", "#6aa36a")), KNIT, True, ((0, 0), (0.05, 0), (0.02, 0.05)))
            f.normal_update()
            if f.normal.dot(n) < 0:
                f.normal_flip()
    q = o + Vector((0.12, -0.2, 0.98))
    p.box(0.16, 0.14, 0.22, "#b23a35", mat=PLASTIC).move(*q)
    rod(p, o + Vector((1.0, 0, 0.25)), o + Vector((1.62, 0, 0.42)), 0.025, "#c9d0e6", TIN, 5)
    pipe(p, [o + Vector((1.62, 0, 0.42)), o + Vector((1.70, 0, 0.34)), o + Vector((1.64, 0, 0.27)), o + Vector((1.57, 0, 0.32))], 0.02, GILT, TIN, 5)
    return p


def orb_cap():
    """Mars: two bottle tops back to back."""
    p = arm(Round(14), 11.0, 0.8, 0.45)
    o = Vector((11.0, 0, -1.6))
    n = 18
    for s in (-1, 1):
        q = [[(math.cos(math.tau * i / (2 * n)) * k * (1.0 if i % 2 else 0.92 if k > 0.7 else 1.0), y, math.sin(math.tau * i / (2 * n)) * k * (1.0 if i % 2 else 0.92 if k > 0.7 else 1.0)) for i in range(2 * n)] for k, y in ((0.80, 0.0), (0.66, 0.26), (0.52, 0.33))]
        rows = [[p.bm.verts.new(o + Vector((a, s * b, c))) for a, b, c in row] for row in q]
        for u, v in zip(rows, rows[1:]):
            for i in range(2 * n):
                j = (i + 1) % (2 * n)
                f = face(p, (u[i], u[j], v[j], v[i]), "#c4553f", PLASTIC, i % 2 == 0, ((0, 0), (0.02, 0), (0.02, 0.04), (0, 0.04)))
                f.normal_update()
                if f.normal.y * s < 0:
                    f.normal_flip()
        f = face(p, rows[-1], "#d9705a", PLASTIC, True, [(v.co.x / 8, v.co.z / 8) for v in rows[-1]])
        f.normal_update()
        if f.normal.y * s < 0:
            f.normal_flip()
        pts = [p.bm.verts.new(o + Vector((a, s * 0.345, c))) for a, c in star(0.34, 0.15, 5)]
        f = face(p, pts, "#efe2c0", PAPER)
        f.normal_update()
        if f.normal.y * s < 0:
            f.normal_flip()
    return p


def orb_rubber():
    """Jupiter: every rubber band of every postman since the beginning."""
    p = arm(Round(15), 12.8, 1.1, 0.55)
    o = Vector((12.8, 0, -2.75))
    cols = ("#c98f62", "#a5484f", "#d2b67c", "#7b6a9a", "#c4705a", "#5f8f8a", "#b98f56", "#8a5a70")
    n, rows = 24, 18
    v = []
    for j in range(rows + 1):
        a = math.pi * j / rows
        k = 1.62 + (0.035 if j % 2 else -0.02)
        v.append([p.bm.verts.new(o + Vector((math.cos(math.tau * i / n) * math.sin(a) * k, math.sin(math.tau * i / n) * math.sin(a) * k, math.cos(a) * k * 0.97))) for i in range(n)] if 0 < j < rows else [p.bm.verts.new(o + Vector((0, 0, k * math.cos(a) * 0.97)))])
    for j in range(rows):
        a, b = v[j], v[j + 1]
        for i in range(n):
            k = (i + 1) % n
            q = (a[0], b[i], b[k]) if len(a) == 1 else ((a[i], b[0], a[k]) if len(b) == 1 else (a[i], b[i], b[k], a[k]))
            face(p, q, cols[j % 8], PLASTIC, True, [(w.co.x / 8, w.co.z / 8) for w in q], True)
    r = random.Random(8)
    for i in range(8):
        q = Matrix.Rotation(r.uniform(0.2, math.pi), 3, Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.4, 0.4))).normalized())
        pts = [o + q @ Vector((math.cos(a) * 1.66, math.sin(a) * 1.66, 0)) for a in [math.tau * k / 14 for k in range(14)]]
        p.wire(pts, 0.055, cols[(i * 3) % 8], PLASTIC, closed=True, k=4)
    return p


def orb_hat():
    """Saturn wears a straw hat."""
    p = arm(Round(16), 14.2, 0.9, 0.5)
    o = Vector((14.2, 0, -2.1))
    t = Matrix.Rotation(math.radians(17), 3, "Y")
    rounder(p.ball(1.12, "#d2b67c", n=22, rings=14, mat=PAPER).move(0, 0, 0))
    p.warp(lambda x, y, z: o + Vector((x, y, z)))
    n = 28
    for side in (1, -1):
        for (r0, r1, c) in ((1.36, 1.52, "#8a5a38"), (1.52, 1.86, "#dcc695"), (1.86, 1.94, "#a5484f"), (1.94, 2.26, "#d2b67c")):
            a = [p.bm.verts.new(o + t @ Vector((math.cos(math.tau * i / n) * r0, math.sin(math.tau * i / n) * r0, 0.025 * side))) for i in range(n)]
            b = [p.bm.verts.new(o + t @ Vector((math.cos(math.tau * i / n) * r1, math.sin(math.tau * i / n) * r1, 0.025 * side))) for i in range(n)]
            for i in range(n):
                j = (i + 1) % n
                q = (a[i], b[i], b[j], a[j]) if side > 0 else (a[j], b[j], b[i], a[i])
                face(p, q, c, CORK if c != "#a5484f" else DENIM, True, ((0, i / 20), (0.05, i / 20), (0.05, (i + 1) / 20), (0, (i + 1) / 20)))
    return p


# --- she looks after all this ------------------------------------------------------------------------------------------------------------------------------------------
def librarian():
    """She rides round the tower on a rail and is worried: a card index for a body, bottle bottoms for glasses, a ball of wool with a pencil in it for hair.
    Built looking south; at the end she is turned so that she rides sideways, her face to the middle."""
    p = Round(20)
    wood, brass_ = NUTMEG, GILT
    # the trolley, wheels on the rail
    block(p, -0.95, 0.95, -0.36, 0.40, 0.10, 0.24, IRONB, TIN, "flrbtu")
    for x in (-0.66, 0.66):
        for y in (-0.38, 0.40):
            rod(p, (x, y - 0.04, 0.10), (x, y + 0.04, 0.10), 0.17, brass_, TIN, 12, cap="ab", soft=False, lit=3)
    # her ladder goes up behind her
    for x in (-0.36, 0.36):
        rod(p, (x, 0.34, 0.2), (x, 0.52, 4.7), 0.05, OAK, WOOD, 5)
    for i in range(10):
        z = 0.5 + 0.42 * i
        rod(p, (-0.36, 0.34 + 0.04 * (z - 0.2), z), (0.36, 0.34 + 0.04 * (z - 0.2), z), 0.035, shade(OAK, 1.1), WOOD, 5, cap="", lit=3)
    # a stool, legs on springs with slippers
    rod(p, (0, -0.05, 0.24), (0, -0.05, 0.78), 0.07, brass_, TIN, 8, cap="")
    puff(p, M(0, -0.05, 0.78), -0.42, 0.42, -0.34, 0.34, 0, 0.16, "#7b2f2a", DENIM, 0.08)
    for s in (-1, 1):
        a = Vector((s * 0.26, -0.40, 0.86))
        pts = [a + Vector((math.cos(t * 1.9) * 0.055, -0.03 * t / 3 + math.sin(t * 1.9) * 0.055, -0.052 * t)) for t in range(14)]
        pipe(p, pts, 0.020, "#c9d0e6", TIN, 4)
        puff(p, M(s * 0.27, -0.56, 0.02, 8 * s), -0.10, 0.10, -0.22, 0.16, 0, 0.13, "#7b2f2a", KNIT, 0.05)
    # the body: a card index in a cardigan, leaning over the edge
    lean = Matrix.Translation((0, -0.05, 0.92)) @ Matrix.Rotation(math.radians(13), 4, "X")
    w = lambda *v: lean @ Vector(v)
    block(p, -0.46, 0.46, -0.30, 0.30, 0.0, 0.98, wood, WOOD, "flrbtu", m=lean)
    for i in range(2):
        for j in range(3):
            x, z = -0.215 + 0.43 * i, 0.07 + 0.30 * j
            block(p, x - 0.19, x + 0.19, -0.335, -0.30, z, z + 0.26, shade(wood, 1.12), WOOD, "flrtu", "f", m=lean)
            block(p, x - 0.10, x + 0.10, -0.345, -0.335, z + 0.13, z + 0.21, "#ead9ae", PAPER, "f", m=lean)
            rod(p, w(x, -0.33, z + 0.07), w(x, -0.375, z + 0.07), 0.025, brass_, TIN, 6, soft=False, lit=6)
    for s in (-1, 1):                                                                            # the cardigan hangs over her shoulders
        q = [(s * 0.50, -0.36, 1.02), (s * 0.20, -0.375, 1.04), (s * 0.26, -0.375, 0.42), (s * 0.40, -0.37, 0.10), (s * 0.52, -0.34, 0.12)]
        face(p, [p.bm.verts.new(w(*v)) for v in (q if s < 0 else q[::-1])], "#2f7f78", KNIT, True, [(v[0] / 2, v[2] / 2) for v in (q if s < 0 else q[::-1])])
        q = [(s * 0.525, -0.36, 1.02), (s * 0.525, -0.34, 0.12), (s * 0.525, 0.34, 0.12), (s * 0.525, 0.36, 1.02)]
        face(p, [p.bm.verts.new(w(*v)) for v in (q if s > 0 else q[::-1])], shade("#2f7f78", 0.9), KNIT, True, [(v[1] / 2, v[2] / 2) for v in (q if s > 0 else q[::-1])])
    q = [(-0.525, -0.375, 1.03), (0.525, -0.375, 1.03), (0.525, 0.37, 1.03), (-0.525, 0.37, 1.03)]
    face(p, [p.bm.verts.new(w(*v)) for v in q], shade("#2f7f78", 1.1), KNIT, True, [(v[0] / 2, v[1] / 2) for v in q])
    q = [(0.53, 0.36, 1.03), (-0.53, 0.36, 1.03), (-0.53, 0.36, 0.10), (0.53, 0.36, 0.10)]
    face(p, [p.bm.verts.new(w(*v)) for v in q[::-1]], shade("#2f7f78", 0.8), KNIT, True, [(v[0] / 2, v[2] / 2) for v in q[::-1]])
    pipe(p, [w(-0.30, -0.38, 1.04), w(-0.18, -0.46, 0.84), w(0, -0.48, 0.76), w(0.18, -0.46, 0.84), w(0.30, -0.38, 1.04)], 0.014, brass_, TIN, 4)
    # neck and head: a round tin, bent forward
    rod(p, w(0, -0.05, 1.02), w(0, -0.10, 1.24), 0.09, "#c9d0e6", TIN, 8, cap="")
    hd = lean @ Matrix.Translation((0, -0.14, 1.24)) @ Matrix.Rotation(math.radians(16), 4, "X")
    H = Round(21)
    n = 20
    a = [(math.cos(math.tau * i / n) * 0.52, math.sin(math.tau * i / n) * 0.47 + 0.44) for i in range(n)]
    H.sheet(a, "#e2c9a0", t=0.56, mat=PAPER, bevel=0.07, back=True).move(0, -0.28, 0)
    H.band([(x * 1.02, (z - 0.44) * 1.02 + 0.44) for x, z in a], 0.05, brass_, y=-0.285, mat=TIN)
    for s in (-1, 1):
        H.eye(s * 0.215, 0.50, 0.155, -0.29, iris="#6a4a9c", n=12)
        H.wire([(s * 0.215 + math.cos(math.tau * i / 14) * 0.225, -0.44, 0.50 + math.sin(math.tau * i / 14) * 0.225) for i in range(14)], 0.022, brass_, TIN, closed=True, k=5)
        H.wire([(s * 0.44, -0.44, 0.54), (s * 0.53, -0.30, 0.56), (s * 0.54, 0.02, 0.56)], 0.016, brass_, TIN, k=4)
        H.box(0.30, 0.07, 0.075, "#7a6a5c", mat=CORK, bottom=True).turn(s * 21, "Y").move(s * 0.22, -0.36, 0.775 + 0.03)          # brows: worried
        H.decal(circle(0.075, 10, s * 0.37, 0.24), "#d98a72", KNIT, y=-0.288)
    H.wire([(-0.03, -0.45, 0.53), (0, -0.47, 0.56), (0.03, -0.45, 0.53)], 0.018, brass_, TIN, k=4)
    H.tube(0.065, 0.13, "#cf9f60", n=8, mat=CORK, axis="Y", r2=0.05).move(0, -0.27, 0.31)
    H.stitch([(-0.13, 0.13), (-0.05, 0.165), (0.05, 0.165), (0.13, 0.13)], y=-0.292, color="#7b2f2a", dash=0.05, gap=0.02, w=0.028, closed=False)
    H.ball(0.30, "#8a7a9c", n=12, rings=7, mat=KNIT).move(0, 0.16, 1.02)
    H.stick((-0.42, 0.02, 0.98), (0.44, 0.30, 1.12), 0.035, "#e0a92e", 6, PLASTIC)
    H.stick((-0.42, 0.02, 0.98), (-0.53, -0.016, 0.962), 0.035, "#e6c79a", 6, WOOD, r2=0.0)
    whole(H)
    H.turn(0)
    before = p.mark()
    p.add(H)
    for v in p.last:
        v.co = hd @ v.co
    p.group(before)
    # arms: folding rules, hands of clothes pegs. One holds a letter that ought to be somewhere else, one holds on
    def limb(pts, k=0.055):
        for u, v in zip(pts, pts[1:]):
            d = (v - u).normalized()
            sd = d.cross(Vector((0, -1, 0.2))).normalized() * k
            fr = sd.cross(d).normalized() * 0.018
            c = [u - sd - fr, u + sd - fr, v + sd - fr, v - sd - fr, u - sd + fr, u + sd + fr, v + sd + fr, v - sd + fr]
            for q in ((0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7)):
                f = face(p, [p.bm.verts.new(c[i]) for i in q], "#e0b04a", WOOD, True, ((0, 0), (0.03, 0), (0.03, 0.15), (0, 0.15)))
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - (u + v) / 2) < 0:
                    f.normal_flip()
        for u in pts[:-1]:
            rod(p, u + Vector((0, 0.04, 0)), u - Vector((0, 0.05, 0)), 0.05, brass_, TIN, 8, cap="ab", soft=False, lit=4)
    A = [w(0.52, -0.05, 0.92), w(0.80, -0.35, 0.50), w(0.70, -0.92, 0.78)]
    limb(A)
    B = [w(-0.52, -0.05, 0.92), w(-0.86, 0.02, 0.55), w(-0.62, 0.30, 1.05)]
    limb(B)
    for u, d in ((A[-1], Vector((-0.03, -0.24, 0.02))), (B[-1], Vector((0.10, 0.14, 0.16)))):
        for s in (-1, 1):
            rod(p, u + Vector((0, 0, 0.03 * s)), u + d + Vector((0, 0, 0.05 * s)), 0.032, "#c98f4e", WOOD, 4, soft=False)
    m = Matrix.Translation(A[-1] + Vector((-0.04, -0.30, -0.26))) @ Matrix.Rotation(math.radians(20), 4, "Z") @ Matrix.Rotation(math.radians(-8), 4, "Y")
    card(p, m, 0.66, 0.43, 0.02, "#e4d3a8", art="old_1", sides="ftlrb")
    whole(p).turn(90, "Z")
    return p


def bird():
    """A paper crane, folded from a letter nobody claimed."""
    p = Round(30)
    P = lambda *v: Vector(v)
    beak, neck, back, low, tail = P(0, -0.62, 0.34), P(0, -0.46, 0.50), P(0, 0.0, 0.26), P(0, 0.02, 0.0), P(0, 0.62, 0.46)
    side = 0.13
    tone = ("#f1e6c8", "#dccb9c")
    for s in (-1, 1):
        hip = P(s * side, 0.02, 0.15)
        for k, q in enumerate(((neck, hip, P(0, -0.12, 0.10)), (neck, back, hip), (tail, hip, back), (tail, low, hip), (P(0, -0.12, 0.10), hip, low), (beak, P(s * 0.02, -0.46, 0.42), neck))):
            f = face(p, [p.bm.verts.new(v) for v in q], tone[k % 2], PAPER, True, ((0, 0), (0.1, 0), (0.05, 0.1)))
            f.normal_update()
            if f.normal.x * s < 0:
                f.normal_flip()
    return p


def bird_wing():
    p = Round(31)
    q = [Vector(v) for v in ((0.0, -0.17, 0.0), (0.0, 0.17, 0.0), (0.42, 0.10, 0.03), (0.74, 0.02, 0.0), (0.40, -0.13, 0.03))]
    for s in (1, -1):
        vs = [p.bm.verts.new(v + Vector((0, 0, 0.004 * s))) for v in (q[::-1] if s > 0 else q)]
        f = face(p, vs, "#ece0bd" if s > 0 else "#d6c493", PAPER, True, [(v.co.x / 5, v.co.y / 5) for v in vs])
        f.normal_update()
        if f.normal.z * s < 0:
            f.normal_flip()
    return p


def lamp_green():
    """A reading lamp on a cable. Origin where it hangs."""
    p = Round(32)
    rod(p, (0, 0, 0.0), (0, 0, -0.05), 0.09, GILT, TIN, 8, cap="ab", soft=False)
    rod(p, (0, 0, -0.04), (0, 0, -0.46), 0.016, INK, PLASTIC, 5, cap="", lit=5)
    ring(p, [(0.05, -0.40), (0.07, -0.50), (0.05, -0.54)][::-1], GILT, TIN, n=8, mid=(0, 0), out=True)
    ring(p, [(0.40, -0.78), (0.36, -0.68), (0.22, -0.58), (0.05, -0.52)], ["#2f9a63", "#2f9a63", "#37ad70"], PLASTIC, n=16, mid=(0, 0), out=True, soft=True)
    ring(p, [(0.39, -0.78), (0.35, -0.68), (0.21, -0.585), (0.05, -0.53)], "#f3efc8", PLASTIC, n=16, mid=(0, 0), soft=True)
    glim(p, 0, 0, -0.70, 0.105, "#ffe0a0", 5.5, 0.9, 8, 5)
    p.halo(0, -0.62, 1.05, "#3ddc84", 0, power=0.16, phase=calm(p.rng))
    return p


def moon_globe():
    """The Moon to turn by hand, with a pin where the post goes."""
    p = Round(33)
    k = 0.72
    rounder(p.ball(k, "#d8cba4", n=26, rings=16, mat=PAPER))
    r = random.Random(3)
    for i in range(15):
        a, b, c = r.uniform(0, math.tau), math.asin(r.uniform(-0.85, 0.85)), r.choice((0.07, 0.10, 0.14, 0.20))
        n = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        u = n.cross(Vector((0, 0, 1))).normalized()
        v = u.cross(n)
        for q, col, h in ((1.0, "#a99a72", 1.012), (0.8, "#c2b388", 1.020)):
            vs = [p.bm.verts.new((n + (u * math.cos(math.tau * j / 10) + v * math.sin(math.tau * j / 10)) * c * q / k).normalized() * k * h) for j in range(10)]
            f = face(p, vs, col, PAPER, True, [(math.cos(math.tau * j / 10) * 0.05, math.sin(math.tau * j / 10) * 0.05) for j in range(10)])
            f.normal_update()
            if f.normal.dot(n) < 0:
                f.normal_flip()
    n = Vector((0.55, -0.70, 0.45)).normalized()
    rod(p, n * k, n * (k + 0.26), 0.012, "#c9d0e6", TIN, 4, lit=4)
    p.ball(0.045, "#4fe3bd", n=7, rings=4, mat=PLASTIC).move(*(n * (k + 0.28)))
    for s in (-1, 1):
        rod(p, (0, 0, s * k * 0.98), (0, 0, s * (k + 0.13)), 0.035, GILT, TIN, 6)
    return p


def beacon():
    """Red, for the last stand. Hangs from its origin, turns round z."""
    p = Round(34)
    rod(p, (0, 0, 0), (0, 0, -0.10), 0.22, IRONB, TIN, 12, 0.20, cap="ab", soft=False)
    ph = calm(p.rng)
    n = 12
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        lit = i < 5
        q = [(math.cos(a) * r_, math.sin(a) * r_, z) for a, r_, z in ((a0, 0.17, -0.10), (a0, 0.17, -0.34), (a1, 0.17, -0.34), (a1, 0.17, -0.10))]
        f = face(p, [p.bm.verts.new(v) for v in q[::-1]], "#ff2a1c" if lit else "#7a1c1a", NEON if lit else PLASTIC, True, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
        f.normal_update()
        if f.normal.dot(Vector((math.cos(a0), math.sin(a0), 0))) < 0:
            f.normal_flip()
        q = [(math.cos(a) * r_, math.sin(a) * r_, z) for a, r_, z in ((a0, 0.17, -0.34), (a0, 0.09, -0.42), (a1, 0.09, -0.42), (a1, 0.17, -0.34))]
        f = face(p, [p.bm.verts.new(v) for v in q[::-1]], "#ff2a1c" if lit else "#7a1c1a", NEON if lit else PLASTIC, True, ((0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)))
        f.normal_update()
        if f.normal.dot(Vector((math.cos(a0), math.sin(a0), -0.5))) < 0:
            f.normal_flip()
        for f in list(p.bm.faces)[-2:]:
            if f[p.edge] == 2:
                for l in f.loops:
                    l[p.aux].uv = (ph, 0.5)
    rod(p, (0, 0, -0.40), (0, 0, -0.44), 0.10, IRONB, TIN, 8, cap="b", soft=False)
    a = math.tau * 2.5 / n
    p.halo(math.cos(a) * 0.17, -0.26, 1.15, "#ff2a1c", math.sin(a) * 0.17, power=1.0, phase=ph)
    return p


def _letter(seed, art, c):
    p = Round(seed)
    m = Matrix.Translation((0, 0, -0.24))
    card(p, m, 0.74, 0.48, 0.014, c, art=art, sides="ftlrb")
    q = [(-0.37, 0.028, 0.48), (0.37, 0.028, 0.48), (0, 0.028, 0.16)]
    f = face(p, [p.bm.verts.new(m @ Vector(v)) for v in q], shade(c, 0.82), PAPER)
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    return p


def letter_a():
    return _letter(35, "env_b", "#e9dcba")


def letter_b():
    return _letter(36, "old_0", "#dcc695")


def letter_c():
    return _letter(37, "env_d", "#dba49a")


def paper_plane():
    """Somebody has been practising."""
    p = Round(38)
    nose, tl, tr, keel = Vector((0, -0.95, 0.02)), Vector((-0.62, 0.66, 0.10)), Vector((0.62, 0.66, 0.10)), Vector((0, 0.62, -0.20))
    il, ir = Vector((-0.10, 0.66, 0.08)), Vector((0.10, 0.66, 0.08))
    for q, c in (((nose, tl, il), "#e9dcba"), ((nose, ir, tr), "#e9dcba"), ((nose, il, keel), "#cfb47f"), ((nose, keel, ir), "#cfb47f")):
        for s in (1, -1):
            f = face(p, [p.bm.verts.new(v + Vector((0, 0, 0.004 * s))) for v in (q if s > 0 else q[::-1])], c, PAPER, True, [(v.x / 5, v.y / 5) for v in (q if s > 0 else q[::-1])])
    for s in (-1, 1):                                                                              # the striped rim
        a, b = nose, (tl if s < 0 else tr)
        for i in range(8):
            u, v = a.lerp(b, i / 8 + 0.01), a.lerp(b, (i + 1) / 8 - 0.01)
            w = Vector((-s * 0.07, 0.02, 0))
            for d in (0.010, -0.012):
                q = [u + Vector((0, 0, d)), v + Vector((0, 0, d)), v + w + Vector((0, 0, d)), u + w * 0.6 + Vector((0, 0, d))]
                f = face(p, [p.bm.verts.new(x) for x in q], ("#b23a35", "#2f5596")[i % 2], PAPER)
                f.normal_update()
                if f.normal.z * d < 0:
                    f.normal_flip()
    return p


def mote():
    """Gold dust in the light."""
    p = Round(39)
    face(p, [p.bm.verts.new(v) for v in ((-0.012, 0, 0), (0.012, 0, 0), (0, 0, 0.02))], "#ffe9bd", PAPER)
    p.halo(0, 0, 0.085, "#ffe0a0", 0, power=0.9, phase=calm(p.rng))
    return p


def desk_bell():
    """Ring for the management. (Asleep.)"""
    p = Round(41)
    ring(p, [(0.15, 0), (0.15, 0.03), (0.14, 0.05), (0.10, 0.13), (0.02, 0.165), (0.02, 0.20), (0.0001, 0.20)], [EBONY, GILT, GILT, GILT, GILT, GILT], TIN, n=14, mid=(0, 0), out=True, soft=True)
    return p


def ladder_roll():
    """A ladder on its rail. Now and then it goes for a walk."""
    p = Round(40)
    ladder(p, 0, 0.12, 3.34, -0.02, 0.0, 0.78, OAK)
    for s in (-1, 1):
        rod(p, (s * 0.39 - 0.03, -0.02, 0.10), (s * 0.39 + 0.03, -0.02, 0.10), 0.10, GILT, TIN, 10, cap="ab", soft=False, lit=3)
        pipe(p, [(s * 0.39, 0.0, 3.28), (s * 0.39, 0.03, 3.44), (s * 0.39, 0.12, 3.49), (s * 0.39, 0.18, 3.43)], 0.03, GILT, TIN, 5)
    return p


PROPS = [("post_door", post_door, 1.0), ("iris_blade", iris_blade, 1.0), ("trail_bulb", trail_bulb, 0.8), ("tube_glass", tube_glass, 1.0), ("capsule", capsule, 1.6), ("plate", plate, 1.3), ("needle", needle, 0.8),
         ("clock_hand", clock_hand, 0.8), ("gauge_segment", gauge_segment, 0.8), ("lever", lever, 0.8), ("orb_button", orb_button, 1.0), ("orb_yarn", orb_yarn, 1.1), ("orb_home", orb_home, 1.1), ("orb_cap", orb_cap, 1.1),
         ("orb_rubber", orb_rubber, 1.1), ("orb_hat", orb_hat, 1.1), ("librarian", librarian, 1.5), ("bird", bird, 1.0), ("bird_wing", bird_wing, 1.0), ("lamp_green", lamp_green, 1.0), ("moon_globe", moon_globe, 1.2),
         ("beacon", beacon, 0.8), ("letter_a", letter_a, 0.9), ("letter_b", letter_b, 0.9), ("letter_c", letter_c, 0.9), ("paper_plane", paper_plane, 0.9), ("mote", mote, 0.3), ("ladder_roll", ladder_roll, 0.9),
         ("desk_bell", desk_bell, 1.0)]


# --- where it all goes --------------------------------------------------------------------------------------------------------------------------------------------------
def spot_at(deg, r, z):
    return [round(v, 3) for v in pos(deg, r, z)]


def looks_in(deg):
    """yaw of something that looks at the tube from this direction."""
    return round((deg + 90) % 360, 2)


def circle_path(r, z, n=52, wave=0.0, waves=2, deg=0.0, way=1):
    return [[round(v, 3) for v in pos(deg + way * 360 * i / n, r, z + wave * math.sin(math.tau * waves * i / n))] for i in range(n)]


AMBIENT = [
    {"piece": "librarian", "how": "ride", "path": circle_path(17.40, 18.24), "speed": 0.75, "closed": True, "upright": True, "phase": 0.93, "seed": 0.3},
    {"piece": "moon_globe", "at": spot_at(150.5, 16.2, G + 1.50), "how": "spin", "axis": "z", "speed": 0.04, "shot": "spin"},
]
for _k, (_id, _z, _v, _a) in enumerate((("orb_hat", 21.6, 0.0050, 0.60), ("orb_rubber", 24.6, 0.0068, 0.93), ("orb_cap", 27.0, 0.0100, 0.34), ("orb_home", 29.6, 0.0135, 0.08), ("orb_yarn", 32.2, 0.0190, 0.72), ("orb_button", 34.6, 0.0280, 0.45))):
    AMBIENT.append({"piece": _id, "at": [MX, MY, _z], "how": "spin", "axis": "z", "speed": _v, "yaw": 180 + 360 * _a})
LAMPS = [(ARC[0], d) for ARC in (("a", (217, 241, 265, 289)), ("b", (71, 95, 119, 143))) for d in ARC[1]]
for _k, (_g, _d) in enumerate(LAMPS):
    AMBIENT.append({"piece": "lamp_green", "at": spot_at(_d, 15.9, 11.02), "how": "flicker" if _k == 5 else "swing", "amount": 0.8 if _k == 5 else 3, "period": 2.6 + 0.2 * _k, "shot": "spark" if _k == 5 else "swing"})
for _k, (_d, _r, _z, _y) in enumerate(((186, 17.62, 11.62, 20), (171, 17.30, 19.35, -30), (15, 17.62, 11.62, 40), (352, 17.62, 11.62, -50), (322, 17.50, 18.12, 10), (30, 17.50, 18.12, -20), (52, 17.50, 18.12, 60), (253, 17.50, 18.12, -40),
                                        (100, 17.50, 18.12, 30), (118, 17.50, 18.12, -70), (268, 14.05, 12.55, 160), (109, 14.05, 12.55, 200), (12, 17.62, 11.62, -10))):
    AMBIENT.append({"piece": "bird", "wing": "bird_wing", "at": spot_at(_d, _r, _z), "yaw": round((looks_in(_d) + _y) % 360, 1), "how": "bird", "shy": 6.5, "scale": 0.9 + 0.05 * (_k % 4), "tint": ("#ffffff", "#f2e2c8", "#ffe9e0")[_k % 3]})
# letters whirl round the capsule, up on the outside and down again; two planes circle under the dome; gold dust rises in the light
for _k, (_id, _n, _r, _z0, _z1, _v) in enumerate((("letter_a", 5, 2.05, 8.9, 13.4, 2.6), ("letter_b", 7, 1.90, 9.4, 14.4, 3.1), ("letter_c", 4, 2.12, 8.7, 12.4, 2.2))):
    AMBIENT.append({"piece": _id, "how": "ride", "closed": True, "count": _n, "speed": _v, "path": circle_path(_r, (_z0 + _z1) / 2, 24, (_z1 - _z0) / 2, 1, 120 * _k, 1 if _k != 2 else -1)})
AMBIENT.append({"piece": "paper_plane", "how": "ride", "closed": True, "upright": False, "count": 2, "speed": 4.6, "path": circle_path(10.5, 38.4, 40, 1.3, 2, 0, 1), "scale": 1.25})
AMBIENT.append({"piece": "paper_plane", "how": "ride", "closed": True, "upright": False, "count": 1, "speed": 5.4, "path": circle_path(13.4, 19.0, 44, 0.9, 3, 40, -1), "scale": 1.1})
for _k, (_d, _r) in enumerate(((160, 5.2), (285, 6.4), (40, 7.3), (215, 7.9), (100, 4.6))):
    AMBIENT.append({"piece": "mote", "how": "ride", "count": 9, "speed": 0.34 + 0.05 * _k, "path": [spot_at(_d + 26 * i, _r + 0.7 * math.sin(i * 1.7), 7.4 + 1.9 * i) for i in range(13)], "scale": 0.8 + 0.12 * _k})
for _k, (_i, _v) in enumerate(((1, 13.0), (18, 17.0), (8, 21.0))):                                     # three ladders with a mind of their own
    _p = L(ang(_i), -1.45, 17.72, G if _i != 1 else F)
    AMBIENT.append({"piece": "ladder_roll", "at": [round(v, 3) for v in _p], "yaw": looks_in(ang(_i)), "how": "pump", "axis": "x", "amount": 2.7, "period": _v})
for _d in (52, 172, 292):
    AMBIENT.append({"how": "steam", "at": spot_at(_d, 3.3, 8.1), "to": [0, 0, 1.3], "rate": 0.9, "size": 0.38, "color": "#cfe6e0"})
AMBIENT.append({"piece": "desk_bell", "at": [round(v, 3) for v in L(137, 1.28, 16.22, G + 1.38)], "yaw": looks_in(137), "how": "still", "shot": "ring"})
AMBIENT.append({"how": "steam", "at": [round(v, 3) for v in L(223.5, -0.26, 16.72, G + 1.42)], "to": [0, 0, 0.8], "rate": 1.6, "size": 0.22, "color": "#d8d0c8"})

# What the game puts up itself and does things with. The same words as in AMBIENT, so scenery.add() takes every line of it.
PLACE = [{"piece": "post_door", "at": [29.2, MY, F], "yaw": 90, "open": {"at": [29.2, MY, F + 5.2]}},
         {"piece": "capsule", "at": [MX, MY, 8.2], "yaw": 90},
         {"piece": "lever", "at": spot_at(132, 3.36, 8.30), "yaw": looks_in(132)}]
for _k in range(9):
    PLACE.append({"piece": "tube_glass", "at": [MX, MY, round(8.6 + 4 * _k, 2)], "yaw": 180, "n": _k})
for _k in range(4):                                                                                       # tip: turned to the right, as one looks at the clock; NOT YET, SOON, ALMOST, NOW
    PLACE.append({"piece": "clock_hand", "at": spot_at(180 + 90 * _k, 3.62, CLOCK), "yaw": round((180 + 90 * _k - 90) % 360, 2), "tip": [-105, -35, 35, 105], "n": _k})
SEGMENTS, NEEDLES = [], []
for _k, (_d, _w) in enumerate(CONSOLES):
    PLACE.append({"piece": "plate", "at": [round(v, 3) for v in mark_at("post.plate_%d" % _k)[:3]], "yaw": round(mark_at("post.plate_%d" % _k)[3] % 360, 2), "n": _k})
    for _j in range(5):
        PLACE.append({"piece": "gauge_segment", "at": spot_at(_d, 9.62, round(F + 2.64 + 0.49 * _j, 3)), "yaw": looks_in(_d), "n": _k, "step": _j})
    for _s in (0, 1):
        PLACE.append({"piece": "needle", "at": spot_at(_d, 9.44 if _s == 0 else 9.80, F + 6.18), "yaw": round((looks_in(_d) + 180 * _s) % 360, 2), "n": _k, "tip": [-82, 82]})
for _k in range(8):
    PLACE.append({"piece": "iris_blade", "at": spot_at(45 * _k, 8.4, 47.50), "yaw": round((45 * _k) % 360, 2), "n": _k, "tilt": 105, "open": {"piece": ""}})
for _k, _d in enumerate((211, 235, 259, 283, 77, 101, 125, 149, 12, 348)):
    PLACE.append({"piece": "beacon", "at": spot_at(_d, 14.55 if _k < 8 else 17.35, 11.02 if _k < 8 else 10.92), "yaw": 180, "how": "spin", "axis": "z", "speed": 0.9, "n": _k})
TRAILS = {"door": [spot_at(180, 15.2 - 0.62 * i, F + 0.03) for i in range(11)]}
for _k, (_d, _w) in enumerate(CONSOLES):
    TRAILS["spoke_%d" % _k] = [spot_at(_d, 8.05 - 0.62 * i, F + 0.03) for i in range(6)]
    TRAILS["way_%d" % _k] = [spot_at(_d + 5.4 + 109.2 * i / 24, 8.05, F + 0.03) for i in range(25)]
for _w, _pts in TRAILS.items():
    PLACE += [{"piece": "trail_bulb", "at": q, "yaw": 180, "way": _w, "n": i} for i, q in enumerate(_pts)]
RIG = {"place": PLACE}


# --- light -----------------------------------------------------------------------------------------------------------------------------------------------------------------
def air():
    """What hangs in the dust: moonlight straight down through the hatch, and the slanting beam of the big lamp that comes in with it."""
    p = Round(190)
    r = random.Random(6)
    for i in range(13):                                                              # straight down: they open like a fan
        a, k = 360 * (i + r.uniform(-0.3, 0.3)) / 13, r.uniform(0.3, 1.0)
        beam(p, pos(a, 2.8 * k, 47.2), pos(a, 8.8 * k, 7.6), r.uniform(0.55, 1.35), MOONL, r.uniform(0.004, 0.013))
    sun = Vector((0.52, 0.74, -0.96)).normalized()
    side = Vector((0.74, -0.52, 0)).normalized()
    for i in range(12):                                                              # and slanting, to the shelves in the north-east
        q = -7.4 + 14.8 * (i + r.uniform(-0.25, 0.25)) / 11
        a = Vector((MX, MY, 47.4)) + side * q + sun * r.uniform(0, 1.5) + Vector((0.574, 0.819, 0)) * r.uniform(-0.6, 0.6) * math.sqrt(max(1.0, 68 - q * q))
        far = 27.0 - a.xy.dot(Vector((0.574, 0.819))) * 0 - (Vector((a.x - MX, a.y - MY)).dot(Vector((0.574, 0.819)))) / 0.686
        beam(p, a, a + sun * far, r.uniform(0.45, 1.3), "#fff0d0", r.uniform(0.005, 0.016))
    return p


LOW_LAMPS = (1, 3, 23, 25)


def _lights():
    out = [spot(MX, MY, 62, MX, MY, F, "#ffe9bd", 125000, 21, 0.40, 0.9),                        # the Moon
           screen_light(MX, MY, 45.5, MX, MY, F, "#5674f0", 7600, 13, 13)]
    a = Vector((MX, MY, 47.0)) - Vector((0.52, 0.74, -0.96)).normalized() * 60                       # it looks in at an angle too: a round patch on the shelves in the north-east
    out.append(spot(*a, MX, MY, 47.0, "#fff0d2", 640000, 15.4, 0.12, 0.5))                         # and the blue of the night
    for k in range(6):                                                                              # the tube itself lights the shelves, warm above the clock ...
        x, y, z = pos(15 + 60 * k, 3.4, 17.6)
        tx, ty, _ = pos(15 + 60 * k, 18, 0)
        out.append(spot(x, y, z, tx, ty, 15.6, "#ffcf90", 5200, 88, 0.8, 0.5))
    for z, w in ((9.4, 60), (12.0, 60), (21.0, 130), (29.0, 130), (37.0, 130)):      # ... and mint all the way up
        out.append(lamp(MX, MY, z, MINT, w, 0.9))
    for d in range(8):                                                                              # reading lamps below the galleries
        deg = LAMPS[d][1]
        out.append(lamp(*pos(deg, 15.9, 10.22), "#ffcf86", 270, 0.12))
    for d, _w in CONSOLES:                                                                          # each console has its pool
        out.append(spot(*pos(d, 6.9, 13.4), *pos(d, 8.5, 8.2), "#ffd48e", 520, 58, 0.6, 0.15))
    for i in range(N):                                                                              # lamps on the ledges, a ring at every storey
        out.append(lamp(*pos(STEP * i, 17.12, 17.40), "#ffc070", 95, 0.10))
        out.append(lamp(*pos(STEP * i, 17.00, (24.45, 29.50)[i % 2]), "#ffb866", 130, 0.12))
        if i % 2 and i != 13:                                                                       # little green lamps on every other ruler
            out.append(lamp(*pos(STEP * i, 17.35, 14.20), "#ffd48e", 85, 0.08))
            if i in LOW_LAMPS:
                out.append(lamp(*pos(STEP * i, 17.35, 10.20), "#ffd48e", 150, 0.08))
    for k in range(4):                                                                              # so that one can read the clock
        out.append(spot(*pos(180 + 90 * k, 6.4, CLOCK + 3.0), *pos(180 + 90 * k, 3.5, CLOCK), "#fff0d0", 300, 44, 0.6, 0.1))
    for d, _w in CONSOLES:
        for r_ in (7.4, 11.6):
            out.append(spot(*pos(d, r_, 15.4), *pos(d, 9.6, 13.2), "#fff0d0", 170, 52, 0.6, 0.1))
    out += [lamp(*pos(222, 16.6, G + 1.9), "#ffd79a", 60, 0.1), lamp(*pos(140, 16.2, G + 2.0), "#ffd79a", 60, 0.1),       # reading corner and desk
            lamp(*L(ang(25), 0, 18.10, 10.28), "#ffe2ac", 70, 0.05),                       # the reserved place
            spot(34.2, MY, 16.0, 29.4, MY, 9.0, "#ffd48e", 700, 60, 0.6, 0.2),                                              # the way out
            lamp(26.6, MY, F + 4.4, "#ffc070", 60, 0.2), lamp(28.2, MY, F + 4.4, "#ffc070", 50, 0.2)]
    for s in (-1, 1):                                                                               # feet of the stairs
        out.append(lamp(*L(41.4 * s, s * 4.0, 15.9, F + 2.3), "#ffcf86", 45, 0.2))
    return out


LIGHTS = _lights()
ALARMS = [lamp(q["at"][0], q["at"][1], q["at"][2] - 0.45, "#ff0000", 480, 0.15) for q in PLACE if q["piece"] == "beacon"]


CHUNKS = [("d_low", low_bays, 0.85), ("d_mid", mid_bays, 0.85), ("d_arcade", arcade, 0.9), ("d_attic", attic, 0.9), ("d_loft", loft, 0.9), ("d_uprights", uprights, 0.8),
          ("d_cornices", cornices, 0.9), ("d_sayings", sayings, 0.8), ("d_heaven", heaven, 1.0), ("d_hatch", hatch, 0.8), ("d_floor", ground_, 1.3), ("d_gallery", galleries, 0.9), ("d_stairs", stairs, 0.9),
          ("d_foot", foot, 1.0), ("d_clock", clock, 1.0), ("d_consoles", consoles, 1.1), ("d_portal", portal, 1.0), ("d_passage", passage, 1.0), ("d_crates", crates, 1.1), ("d_furniture", furniture, 1.1), ("d_strewn", strewn, 1.0),
          ("d_reserved", reserved, 1.3)]
