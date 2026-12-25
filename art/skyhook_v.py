"""World 6, vehicles: who is still about up here at night. Milk for the Moon, an egg at the wheel of an egg beater, a family of pegs
with the washing out, a match that runs away from its own sparkler, a rocket on its way to work, the pink elephant that eats fallen
stars, a torch with a ladder on it. And overhead a tin of soup that looks for a socket, and a flying saucer, with cup.

There is little gravity: springs are soft, hops are long, whatever hangs takes its time."""
from wheels import *
import skyhook as S

METRES[FOIL] = 5.0                                                    # smaller hands than those that built the towers
MILK, SKY, RED, GOLD = "#efe8d8", "#3f8fdc", "#d5302a", "#eeb038"
ORANGE, MINT, PINK_, DEEP = "#ee7420", "#46bd9a", "#ee7f98", "#2548a6"
SILVER, WOODY, PALE, DARK = "#b9c1d0", "#dcaa64", "#efe0bf", "#2a2438"
UV, WARM, ICE = "#8a3dff", "#ffc65a", "#cfefff"
STEADY = 0.137                                                        # the phase of a lamp that does not flicker


# --- glass: light that lies on it, drawn over whatever is behind ----------------------------------------------------------------
def light(p, faces, color, add):
    """faces = [[(point, v), ...], ...]: v = 0 is bright, 1 is nothing. add = how much it adds to the picture at v = 0."""
    before = p._begin()
    k = (add / 0.81) ** 2
    c = [q * k for q in lin(color)]
    for q in faces:
        vs = [p.gm.verts.new(a) for a, _ in q]
        f = p.gm.faces.new(vs)
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        at = dict(zip(vs, (v for _, v in q)))
        for l in f.loops:
            l[p.gcol] = (c[0], c[1], c[2], 1.0)
            l[p.guv].uv = (0, at[l.vert])
            l[p.gaux].uv = (STEADY, 0.5)
    return p._end(before)


def rim(p, pts, w, y, color="#dff2ff", add=0.55, closed=True, inner=None):
    """The edge of something made of glass: bright outside, gone after w. pts run anticlockwise."""
    inn = inner or offset(pts, -w)
    n = len(pts)
    fs = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        fs.append([((pts[i][0], y, pts[i][1]), 0), ((pts[j][0], y, pts[j][1]), 0), ((inn[j][0], y, inn[j][1]), 1), ((inn[i][0], y, inn[i][1]), 1)])
    return light(p, fs, color, add)


def film(p, pts, y, color="#bfe2ff", add=0.07):
    """A breath of colour all over it. The outline has to be convex enough to be fanned out from its middle."""
    cx, cz = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
    n = len(pts)
    return light(p, [[((cx, y, cz), 0), ((pts[i][0], y, pts[i][1]), 0), ((pts[(i + 1) % n][0], y, pts[(i + 1) % n][1]), 0)] for i in range(n)], color, add)


def streak(p, pts, w, y, color="#f4fbff", add=0.6):
    """What the big lamp leaves on glass: a crisp stroke, pointed at both ends."""
    P = [Vector(q) for q in pts]
    n = len(P)
    rows = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        m = Vector((-d.y, d.x)) * w * 0.5 * math.sin(math.pi * (0.10 + 0.80 * i / (n - 1)))
        rows.append((P[i] - m, P[i] + m))
    return light(p, [[((a.x, y, a.y), 0), ((c.x, y, c.y), 0), ((d.x, y, d.y), 0), ((b.x, y, b.y), 0)] for (a, b), (c, d) in zip(rows, rows[1:])], color, add)


# --- small tools -------------------------------------------------------------------------------------------------------------------
def wrapped(p, name, x, z, h, front, n=6, across=False, w=None, on=MILK, lift=0.03):
    """A print that follows a round thing. front(x, z) = the y of its surface there. across: bent around an upright thing, else around a lying one."""
    before = p._begin()
    u0, v0, u1, v1, asp = DECALS[name]
    w = h * asp if w is None else w
    for i in range(n):
        a, b = i / n, (i + 1) / n
        if across:
            xa, xb = x + (a - 0.5) * w, x + (b - 0.5) * w
            q = [(xa, front(xa, z) - lift, z - h / 2), (xb, front(xb, z) - lift, z - h / 2), (xb, front(xb, z) - lift, z + h / 2), (xa, front(xa, z) - lift, z + h / 2)]
            uv = [(u0 + (u1 - u0) * a, v0), (u0 + (u1 - u0) * b, v0), (u0 + (u1 - u0) * b, v1), (u0 + (u1 - u0) * a, v1)]
        else:
            za, zb = z + (a - 0.5) * h, z + (b - 0.5) * h
            q = [(x - w / 2, front(x, za) - lift, za), (x + w / 2, front(x, za) - lift, za), (x + w / 2, front(x, zb) - lift, zb), (x - w / 2, front(x, zb) - lift, zb)]
            uv = [(u0, v0 + (v1 - v0) * a), (u1, v0 + (v1 - v0) * a), (u1, v0 + (v1 - v0) * b), (u0, v0 + (v1 - v0) * b)]
        p._face([p.bm.verts.new(c) for c in q], on, PRINT, uv)
    return p._end(before)


def along(prof, x):
    """Radius of a turned thing at x; prof = [(x, r), ...] in either direction."""
    q = sorted(prof)
    for (x0, r0), (x1, r1) in zip(q, q[1:]):
        if x0 <= x <= x1:
            return r0 + (r1 - r0) * (x - x0) / max(x1 - x0, 1e-6)
    return q[0][1] if x < q[0][0] else q[-1][1]


def barrel(p, prof, y, z, n=20, a0=0.0, a1=360.0, cols=None, color=MILK, mat=PLASTIC, soft=True):
    """A turned thing lying along the street, prof = [(x, r), ...] from left to right. 180 degrees is its top, 270 looks at us, 360 is its bottom."""
    m = p.mark()
    S.lathe(p, [(r, x) for x, r in prof], color, mat, n, a0, a1, cols=cols, soft=soft)
    p.group(m).turn(90, "Y")
    return p.move(0, y, z)


def hoop(p, x, r, y, z, w=0.05, color=RED, a0=150, a1=375, n=14, mat=PLASTIC, k=5):
    """A rubber band round something that lies along the street."""
    return p.wire([(x, y + math.sin(math.radians(a)) * r, z - math.cos(math.radians(a)) * r) for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]], w, color, mat, k=k)


def crimp(p, r, color, x=0.0, z=0.0, y=0.0, t=0.2, n=16, mat=FOIL, face_=None):
    """A bottle top, crimped edge towards us."""
    o = [(x + math.cos(math.tau * i / (2 * n)) * r * (1.0 if i % 2 else 0.90), z + math.sin(math.tau * i / (2 * n)) * r * (1.0 if i % 2 else 0.90)) for i in range(2 * n)]
    p.sheet(o, color, t=t, mat=mat, bevel=t * 0.35).move(0, y - t, 0)
    p.sheet(circle(r * 0.68, 16, x, z), face_ or shade(color, 1.2), t=t * 0.3, mat=mat, bevel=t * 0.2).move(0, y - t * 1.3, 0)
    return p


def saddle(p, outline, x, w, bevel):
    """A board across the street at x, w thick, outline = [(y, z), ...]: something round lies in it. Has two good sides."""
    m = p.mark()
    p.sheet(outline, WOODY, t=w, mat=WOOD, bevel=bevel)
    p.group(m).turn(90, "Z").move(x + w / 2, 0, 0)
    p.sheet([(-a, b) for a, b in outline][::-1], WOODY, t=0, mat=WOOD).turn(-90, "Z").move(x - w / 2 - 0.002, 0, 0)


def soft(p):
    """No facets on what was added last: skin, eggs, enamel."""
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    return p


def eyes(p, x, z, r, y, iris, s=1, gap=1.05, n=14, k=0.82, dy=0.02):
    """Two eyes, one a little smaller, the far one a little further back."""
    p.eye(x + s * gap * r * 0.5, z, r, y, iris, n=n)
    p.eye(x - s * gap * r * 0.62, z + r * 0.12, r * k, y + dy, iris, n=n)
    return p


def plate(p, body, x, z, w=0.95, h=0.34, y=-0.05, color=PALE, ink=INK):
    """A number plate."""
    p.sheet(rrect(w, h, 0.05, x, z - h / 2, n=1), color, t=0.05, mat=TIN, bevel=0.02).move(0, y - 0.05, 0)
    return p.text(body, h * 0.92, ink, 0.0, "BarlowCondensed-Bold", x, y - 0.065, z - h * 0.31, res=1)


def lick(x, z, l, h, bend=0.0, s=1):
    """Outline of one tongue of flame, pointing along s."""
    q = [(0, -h / 2), (l * 0.45, -h * 0.42 + bend * 0.2), (l, bend), (l * 0.42, h * 0.10 + bend * 0.2), (0, h / 2)]
    return [(x + s * a, z + b) for a, b in q]


def arch(cx, cz, r, zb, n=10):
    """The cut-out for a wheel, walked from its left foot over the top to its right one."""
    a = math.degrees(math.asin(max(-1.0, min(1.0, (zb - cz) / r))))
    return arc(r, 180 - a, a, n, cx, cz)


def _tidy(pts, eps=0.02):
    out = []
    for q in pts:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > eps:
            out.append(q)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def sag(a, b, low, x):
    """Height of a line that hangs from a to b (x, z), at x."""
    t = (x - a[0]) / (b[0] - a[0])
    return a[1] + (b[1] - a[1]) * t - low * 4 * t * (1 - t)


def match(p, a, b, r=0.09, head=RED, y=0.0, burnt=False):
    """A safety match from its foot a to its head b (x, z)."""
    m = p.mark()
    a, b = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
    d = (b - a).normalized()
    p.stick(a, b, r, PALE, 4, WOOD)
    soft(p.ball(r * 1.55, head, 9, 6, PLASTIC, squash=1.35))
    q = Vector((0, 0, 1)).rotation_difference(d).to_matrix()
    for v in p.last:
        v.co = q @ v.co + b + d * r * 0.7
    return p.group(m)


# --- wheels ---------------------------------------------------------------------------------------------------------------------------
def kv_w_cap():
    """A white-walled tyre round the foil cap of a milk bottle. r = 0.92, 0.62 wide."""
    p = Piece(601)
    k = tyre(p, 0.92, 0.62, 0.60, wall="#cfc5b2", blocks=20, n=26)
    crimp(p, k, RED, y=-0.10, t=0.20)
    S.fstar(p, k * 0.60, 0, 0, -0.37, "#e6ebf5", FOIL, 0.16)
    return p


def kv_w_button():
    """A coat button, sewn on, with a tyre round it. r = 0.92, 0.62 wide."""
    p = Piece(602)
    k = tyre(p, 0.92, 0.62, 0.62, blocks=20, n=26)
    holes = [circle(0.075, 7, x, z) for x in (-0.15, 0.15) for z in (-0.15, 0.15)]
    turned(p, [(k, -0.08), (k * 0.99, -0.20, shade(MINT, 0.7), PLASTIC), (k * 0.90, -0.27, MINT, PLASTIC), (k * 0.74, -0.24, shade(MINT, 1.15), PLASTIC), (k * 0.68, -0.17, shade(MINT, 0.75), PLASTIC)], 24)
    p.sheet(circle(k * 0.70, 18), MINT, t=0.08, mat=PLASTIC, holes=holes, bevel=0.0).move(0, -0.175, 0)
    p.sheet(circle(k * 0.5, 10), "#123b33", t=0, mat=PLASTIC).move(0, -0.09, 0)
    for a, b in (((-0.15, -0.15), (0.15, 0.15)), ((-0.15, 0.15), (0.15, -0.15))):
        p.wire([(a[0], -0.13, a[1]), (a[0] * 0.8, -0.22, a[1] * 0.8), (b[0] * 0.8, -0.22, b[1] * 0.8), (b[0], -0.13, b[1])], 0.035, CREAM, KNIT, k=4)
    return p


def kv_w_gold():
    """Gold tin with round holes, off something grand. r = 0.92, 0.62 wide."""
    p = Piece(603)
    k = tyre(p, 0.92, 0.62, 0.62, wall="#cfc5b2", blocks=20, n=26)
    turned(p, [(k, -0.08), (k * 0.99, -0.22, shade(GOLD, 0.75), TIN), (k * 0.92, -0.29, shade(GOLD, 1.2), TIN), (k * 0.84, -0.22, GOLD, TIN)], 24)
    p.sheet(circle(k * 0.86, 20), GOLD, t=0.05, mat=TIN, bevel=0.0, holes=[circle(0.115, 9, math.cos(math.tau * i / 5 + 0.3) * k * 0.55, math.sin(math.tau * i / 5 + 0.3) * k * 0.55) for i in range(5)]).move(0, -0.21, 0)
    p.sheet(circle(k * 0.8, 12), "#1c1830", t=0, mat=PLASTIC).move(0, -0.10, 0)
    turned(p, [(0.17, -0.20), (0.15, -0.32, RED, PLASTIC), (0, -0.36, shade(RED, 1.2), PLASTIC)], 10)
    return p


# --- moon milk ------------------------------------------------------------------------------------------------------------------------
BOTTLE = [(-4.16, 0.57), (-3.25, 0.60), (-2.95, 0.73), (-2.55, 1.02), (-1.95, 1.33), (-1.35, 1.44), (1.45, 1.44), (1.75, 1.34), (1.92, 1.10)]
BZ, BY = 2.88, 1.47                                                   # where its axis lies
SEAM, LEVEL = -2.18, 0.42                                             # under the belt the still milk of the neck meets the milk that moves


BACK = 0.35                                    # the cab of the milk float stands this much further back: its driver leans a long way out


def kv_milk():
    """A milk bottle on wheels, driven by the cow that once jumped over the Moon."""
    p = Piece(610)
    r = 0.92
    floor_(p, -4.55, 5.05, 0.66, 0.40, 2.3, y=0.30)
    leaf(p, -3.0, 0.72)
    leaf(p, -0.95, 0.72)
    leaf(p, 3.60, 0.72)
    # what is in the bottle: up to a little above the middle. The rest of it moves by itself (kv_slosh)
    inner = [(x, q - 0.05) for x, q in BOTTLE]
    neck = [q for q in inner if q[0] < SEAM] + [(SEAM, along(inner, SEAM))]
    belly = [(SEAM, along(inner, SEAM))] + [q for q in inner if q[0] > SEAM]
    barrel(p, belly + [(1.93, 0.01)], BY, BZ, 24, 258, 372, color=MILK)
    for part, lv in ((neck, LEVEL), (belly, 0.30)):
        front = [(x, BY - math.sqrt(max(q * q - lv * lv, 0.0))) for x, q in part]
        for (xa, ya), (xb, yb) in zip(front, front[1:]):
            S.face(p, [(xa, ya, BZ + lv), (xb, yb, BZ + lv), (xb, BY + 0.4, BZ + lv), (xa, BY + 0.4, BZ + lv)], (0, 0, 1), "#fffaf0", PLASTIC)
    rows = []                                                         # the neck is full up to the same height, all the way to the cap
    for x, q in neck:
        a0 = math.asin(min(LEVEL / q, 0.98))
        rows.append([p.bm.verts.new((x, BY - math.cos(a0 - (a0 + 1.7) * i / 7) * q, BZ + math.sin(a0 - (a0 + 1.7) * i / 7) * q)) for i in range(8)])
    for a, b in zip(rows, rows[1:]):
        for i in range(7):
            p._face((a[i + 1], b[i + 1], b[i], a[i]), MILK, PLASTIC, [(v.co.x / 8, v.co.z / 8) for v in (a[i + 1], b[i + 1], b[i], a[i])]).smooth = True
    # the glass: its edge, a breath of blue, two strokes of the big lamp
    top = [(x, BZ + q) for x, q in BOTTLE]
    o = [(1.95, BZ - 0.75)] + top[::-1] + [(-4.18, BZ - 0.3)]
    film(p, o, 0.30, add=0.075)
    rim(p, o, 0.17, 0.02, add=0.62, closed=False, inner=[(q[0] + (0.17 if i > len(o) - 3 else 0) - (0.17 if i < 2 else 0), q[1] - (0.17 if 0 < i < len(o) - 1 else 0)) for i, q in enumerate(o)])
    streak(p, [(-1.45, BZ + 1.06), (-0.4, BZ + 1.12), (1.15, BZ + 1.12)], 0.15, 0.0)
    streak(p, [(-2.62, BZ + 0.60), (-2.15, BZ + 0.88), (-1.72, BZ + 1.00)], 0.12, 0.0)
    streak(p, [(1.30, BZ + 1.10), (1.52, BZ + 1.05)], 0.12, 0.0, add=0.5)
    streak(p, [(-4.0, BZ + 0.36), (-3.4, BZ + 0.38)], 0.08, 0.0, add=0.5)
    # lip and foil cap, with a tap in it
    barrel(p, [(-4.34, 0.60), (-4.30, 0.70), (-4.12, 0.70), (-4.08, 0.58)], BY, BZ, 24, 110, 430, color="#cfe6ee", mat=GLASS)
    m = p.mark()
    S.lathe(p, [(0.66, 0.02), (0.80, 0.0), (0.77, 0.30), (0.70, 0.42), (0.40, 0.47), (0.01, 0.48)], RED, FOIL, 24, flute=0.05, cols=[shade(RED, 0.5), RED, RED, shade(RED, 1.2), shade(RED, 1.2)])
    p.group(m).turn(-90, "Y").move(-4.24, BY, BZ)
    p.wire([(-4.66, BY, BZ - 0.12), (-4.86, BY, BZ - 0.14), (-4.92, BY, BZ - 0.42)], 0.09, BRASS, TIN, k=7)
    p.wire([(-4.80, BY - 0.18, BZ + 0.10), (-4.80, BY + 0.18, BZ + 0.10)], 0.055, BRASS, TIN, k=6)
    p.stick((-4.80, BY, BZ - 0.12), (-4.80, BY, BZ + 0.10), 0.04, BRASS, 5, TIN)
    # label, rubber bands, the wooden cradle it lies in
    skin = lambda x, z: BY - math.sqrt(max(along(BOTTLE, x) ** 2 - (z - BZ) ** 2, 0.01))
    wrapped(p, "milk", -0.42, BZ - 0.28, 1.60, skin, 7)
    m = p.mark()                                                      # a belt, once somebody's scarf
    q = [along(BOTTLE, SEAM - 0.24) + 0.035, along(BOTTLE, SEAM) + 0.05, along(BOTTLE, SEAM + 0.24) + 0.035]
    barrel(p, [(SEAM - 0.25, q[0] - 0.03), (SEAM - 0.24, q[0]), (SEAM, q[1]), (SEAM + 0.24, q[2]), (SEAM + 0.25, q[2] - 0.03)], BY, BZ, 24, 150, 380, color=WHITE, mat=TARTAN)
    S.lathe(p, [(q[0] - 0.02, SEAM - 0.24), (q[1] - 0.02, SEAM), (q[2] - 0.02, SEAM + 0.24)], WHITE, TARTAN, 9, 96, 180, flip=True).turn(90, "Y").move(0, BY, BZ)
    p.group(m)
    p.sheet(rrect(0.40, 0.46, 0.07, SEAM, BZ + 0.02, n=2), BRASS, t=0.06, mat=TIN, bevel=0.02, holes=[rrect(0.24, 0.28, 0.04, SEAM, BZ + 0.11, n=1)]).move(0, BY - q[1] - 0.05, 0)
    hoop(p, 0.98, 1.47, BY, BZ, 0.055, RED, 96, 375, 18)
    for x in (-1.62, 1.55):
        q = along(BOTTLE, x)
        cut = [(BY + math.cos(math.radians(a)) * (q + 0.03), BZ + math.sin(math.radians(a)) * (q + 0.03)) for a in range(200, 321, 20)]
        saddle(p, [(0.05, 1.05), (2.60, 1.05), (2.60, cut[-1][1])] + cut[::-1] + [(0.05, cut[0][1])], x, 0.30, 0.05)
    p.sheet([(-2.62, 1.06), (2.18, 1.06), (2.18, 1.62), (1.85, 1.86), (-2.35, 1.86), (-2.62, 1.62)], SKY, t=0.16, mat=WOOD, bevel=0.05).move(0, -0.02, 0)
    # a crate of the small ones: they are pieces of their own, and clink
    for z in (0.98, 1.38):
        S.bar(p, (0.62, -0.36, z), (2.22, -0.36, z), 0.09, 0.07, RED, PLASTIC)
    for i in range(5):
        S.bar(p, (0.62 + 0.40 * i, -0.35, 0.94), (0.62 + 0.40 * i, -0.35, 1.42), 0.08, 0.06, RED, PLASTIC)
    p.box(1.68, 0.44, 0.09, shade(RED, 0.7), mat=PLASTIC, bottom=True).move(1.42, -0.13, 0.90)
    # the cab: a carton, spout open
    cab = p.mark()
    x0, x1, z0, z1, d = 2.58, 4.98, 0.92, 3.86, 2.42
    win = rrect(1.52, 1.28, 0.16, 3.80, 2.38, n=3)
    pillow(p, rect(x1 - x0, z1 - z0, (x0 + x1) / 2, z0), MILK, d, 0.07, 2, PAPER, holes=[win], hole_deep=0.16, hole_col="#8fa6c4", side="#dcd6c8")
    wave = [(x0 + 0.05 + (x1 - x0 - 0.10) * i / 12, 2.02 + 0.13 * math.sin(i * 1.05 + 0.4)) for i in range(13)]
    p.decal([(x0 + 0.05, z0 + 0.05), (x1 - 0.05, z0 + 0.05)] + wave[::-1], SKY, PAPER, y=-0.012)
    S.face(p, [(x1 + 0.012, 0.08, z0 + 0.05), (x1 + 0.012, d - 0.1, z0 + 0.05), (x1 + 0.012, d - 0.1, 2.1), (x1 + 0.012, 0.08, 2.0)], (1, 0, 0), SKY, PAPER)
    S.face(p, [(x1 + 0.015, 0.25, 2.30), (x1 + 0.015, d - 0.25, 2.30), (x1 + 0.015, d - 0.25, 3.62), (x1 + 0.015, 0.25, 3.62)], (1, 0, 0), "#4a5f92", GLASS)
    inside(p, rect(1.9, 1.7, 3.80, 2.2), "#2c2748", 1.75)
    for x, out in ((x1 - 0.10, -1), (x0 + 0.10, 1)):
        S.face(p, [(x, 0.18, 1.6), (x, 1.75, 1.6), (x, 1.75, z1), (x, 0.18, z1)], (out, 0, 0), "#3c3660", PAPER)
    p.sheet(rect(1.2, 1.0, 3.85, 2.45), "#7f6fc0", t=0, mat=PAPER).move(0, 1.70, 0)
    steering(p, 4.32, 2.66, 1, 1.05)
    ridge = 4.62
    S.face(p, [(x0, 0.0, z1), (x1, 0.0, z1), (x1, d / 2 - 0.05, ridge), (x0, d / 2 - 0.05, ridge)], (0, -1, 1), "#f4eee0", PAPER)
    S.face(p, [(x0, 0.0, z1), (x0, d, z1), (x0, d / 2, ridge)], (-1, 0, 0), "#cfc8b8", PAPER)
    m = p.mark()
    p.text("NO SPILLING", 0.66, "#c8332c", 0.0, "BarlowCondensed-Bold", 0.02, -0.02, 0.40, res=1)
    p.group(m).turn(-math.degrees(math.atan2(d / 2 - 0.05, ridge - z1)), "X").move((x0 + x1) / 2, 0, z1)
    p.sheet(rect(x1 - x0, 0.42, (x0 + x1) / 2, ridge - 0.03), SKY, t=0.10, mat=PAPER, bevel=0.03).move(0, d / 2 - 0.10, 0)
    p.decal(rect(x1 - x0 - 0.12, 0.05, (x0 + x1) / 2, ridge + 0.14), "#1f5fa8", PAPER, y=d / 2 - 0.115)
    tip, a, b, c = (x1 + 0.92, d / 2, 4.22), (x1, 0.05, z1), (x1, d - 0.05, z1), (x1 - 0.05, d / 2 - 0.05, ridge + 0.30)
    S.face(p, [a, tip, c], (0, -1, 0.6), "#fbf6ea", PAPER)
    S.face(p, [(q[0], q[1] + 0.02, q[2] - 0.02) for q in (a, tip, c)], (0, 1, -0.6), "#8f8878", PAPER)
    S.face(p, [(q[0], q[1], q[2] + 0.02) for q in (a, b, tip)], (-0.4, 0, 1), "#8f8878", PAPER)
    S.face(p, [a, b, tip], (0.4, 0, -1), "#b9b2a4", PAPER)
    p.printed("this_way_up", 2.92, 3.25, 0.66, -0.03, 0, MILK)
    groove(p, [(2.98, 1.02), (2.98, 2.18), (4.72, 2.18), (4.72, 1.75)], -0.012, 0.045, dark="#1d4a86")
    p.box(0.30, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(3.22, -0.06, 1.98)
    p.wire([(5.62, d / 2, 4.16), (5.66, d / 2, 3.98), (5.74, d / 2, 4.00), (5.72, d / 2, 4.10)], 0.03, BRASS, TIN, k=4)          # a hook in the spout, for the bell
    p.group(cab).move(0, BACK, 0)
    # tin and lamps
    fender(p, 3.60, r, 1.12, 4, 176, 0.70, SKY, 0.11, -0.28)
    fender(p, -0.95, r, 1.08, 8, 128, 0.70, SKY, 0.11, -0.26)
    fender(p, -3.0, r, 1.08, 52, 174, 0.70, SKY, 0.11, -0.26)
    p.box(1.05, 0.70, 0.11, SKY, mat=PLASTIC, bottom=True).move(-1.98, 0.09, 1.76)
    pipe(p, [(2.32, 0.95), (2.34, 1.15), (2.34, 4.55)], 0.10, y=0.10)
    headlamp(p, 5.05, 1.42, 0.30, 1, -0.10, long=10.0)
    bumper(p, 5.20, 0.92, 2.4, 0.15)
    taillamp(p, -4.40, 1.16, 0.15, 0.40, 0.10)
    p.box(0.10, 0.2, 0.75, DARK, mat=TIN).move(-4.40, 0.30, 1.05)
    plate(p, "MOO N1", -4.26, 1.98, 0.98, 0.36, 0.20)
    underglow(p, 0.2, 2.5, SKY, 0.46)
    underglow(p, -4.3, -4.0, SKY, 0.46)
    return p


SLOSH = -0.15


def kv_slosh():
    """The top of the milk, with a paper boat on it. A pendulum: it stays level when the bottle does not. Joint in the middle of the surface."""
    p = Piece(611)
    xs = [SEAM + 0.02 - SLOSH, -1.60, -1.15, -0.6, 0.0, 0.6, 1.15, 1.60, 1.88 - SLOSH]
    rows = []
    for x in xs:
        q = along(BOTTLE, x + SLOSH) - 0.06
        y = -math.sqrt(max(q * q - LEVEL * LEVEL, 0.02))
        z = 0.03 * math.sin(3.4 * x + 0.6) + 0.018 * math.sin(7.0 * x)
        rows.append([(x, y, z), (x, y + 0.03, -0.54)])
    for ra, rb in zip(rows, rows[1:]):
        S.face(p, [ra[1], rb[1], rb[0], ra[0]], (0, -1, 0), "#f6f0e2", PLASTIC)
        S.face(p, [ra[0], rb[0], (rb[0][0], 0.9, rb[0][2]), (ra[0][0], 0.9, ra[0][2])], (0, 0, 1), "#fffaf0", PLASTIC)
    m = p.mark()                                                      # folded from a page of the paper
    hull_ = [(-0.62, 0.34), (-0.36, -0.08), (0.36, -0.08), (0.62, 0.34)]
    p.sheet(hull_, "#f2d2c2", t=0, mat=NEWS)
    p.sheet([(-0.25, 0.16), (0.25, 0.16), (0.0, 0.78)], "#e6e0d2", t=0, mat=NEWS).move(0, 0.10, 0)
    S.face(p, [(-0.62, 0.0, 0.34), (0.0, 0.26, 0.16), (0.62, 0.0, 0.34), (0.0, 0.50, 0.30)], (0, -0.2, 1), "#d8d0c0", NEWS)
    p.poly([(0.0, 0.08, 0.76), (0.0, 0.08, 0.98), (-0.32, 0.08, 0.88)], RED, PAPER)
    p.group(m).turn(3, "Y").move(0.62, -0.75, 0.05)
    return p


def kv_cow():
    """She has jumped over it once. Now she delivers. Joint at the neck, inside the door; her head is out of the window."""
    p = Piece(612)
    hide, patch_, nose = "#f3ebda", "#8a5a48", "#f29aa2"
    p.wire([(-0.05, 0.55, -0.1), (0.0, 0.10, 0.30), (0.08, -0.12, 0.66)], 0.36, hide, PAPER, k=9, r2=0.40)
    soft(p.ball(0.60, hide, 14, 9, PAPER, squash=0.98)).move(0.10, -0.18, 0.86)
    for q, z1, tx, tz in ((0.62, 0.23, 78, 24), (0.615, 0.15, 20, -60)):      # brown patches, sewn on: one round the eye, one on the crown
        m = p.mark()
        soft(p.ball(q, patch_, 12, 3, KNIT, squash=0.98, z1=z1, scale=1.6))
        p.group(m).turn(tx, "X").turn(tz, "Z").move(0.10, -0.18, 0.86)
    m = p.mark()
    soft(p.ball(0.44, nose, 14, 8, PLASTIC, squash=0.80))
    p.size(1.18, 1.0, 1.0)
    p.group(m).turn(10, "Y").move(0.62, -0.34, 0.60)
    for x, z in ((0.62, 0.72), (0.92, 0.70)):
        p.sheet(circle(0.065, 8, x, z, sq=1.3), "#7a2f3c", t=0, mat=PAPER).move(0, -0.80 + 0.14 * abs(x - 0.7), 0)
    p.band(arc(0.30, 215, 325, 7, 0.66, 0.62), 0.05, "#8a2f3f", y=-0.79, closed=False)
    eyes(p, 0.20, 1.08, 0.225, -0.68, "#2f9a5f", 1, 1.25)
    for s, x in ((-1, -0.30), (1, 0.46)):                             # horns off a croissant, ears of felt
        p.wire([(x, -0.10, 1.30), (x + s * 0.20, -0.12, 1.46), (x + s * 0.24, -0.14, 1.72)], 0.10, "#ecc98a", WOOD, k=6, r2=0.03)
    ear = smooth([(0.10, 0.02), (-0.28, -0.26), (-0.72, -0.30), (-0.66, 0.02), (-0.24, 0.20)], 2)
    p.sheet(ear, hide, t=0.10, mat=PAPER, bevel=0.04).turn(-14, "Y").move(-0.34, -0.26, 1.14)
    p.sheet(shift(ear, -0.07, -0.02, 0.62), nose, t=0, mat=PLASTIC).turn(-14, "Y").move(-0.36, -0.275, 1.14)
    p.wire([(0.0, -0.2, 1.42), (0.10, -0.34, 1.58), (0.26, -0.42, 1.40)], 0.12, patch_, KNIT, k=6, r2=0.05)
    p.wire([(-0.40, -0.16, 0.16), (-0.12, -0.50, 0.05), (0.26, -0.44, 0.10), (0.42, -0.10, 0.24)], 0.065, RED, KNIT, k=5)      # collar
    p.stick((0.96, -0.66, 0.44), (1.36, -0.74, 0.34), 0.025, "#3f8a4a", 4, PAPER)
    p.printed("flower_c", 1.42, 0.34, 0.42, -0.78, 12, "#ffffff")
    return p


def kv_bell():
    """What cows wear. This one hangs from the spout, she needs her neck for looking round. how = hang."""
    p = Piece(613)
    p.wire([(0.0, -0.06, -0.14), (0.0, -0.05, 0.02), (0.0, 0.05, 0.02), (0.0, 0.06, -0.14)], 0.045, RED, KNIT, k=5)
    spun(p, [(0.0, -0.56), (0.24, -0.61, shade(BRASS, 0.4), TIN), (0.28, -0.62, shade(BRASS, 1.3), TIN), (0.28, -0.58, shade(BRASS, 1.3), TIN), (0.20, -0.42, BRASS, TIN), (0.17, -0.16, BRASS, TIN), (0.05, -0.12, shade(BRASS, 1.2), TIN)], 14)
    p.ball(0.075, "#7d5a20", 7, 5, TIN).move(0, 0, -0.64)
    return p


def kv_pint():
    """One pint. Its foot is the joint: they stand close together and clink."""
    p = Piece(614)
    S.lathe(p, [(0.165, 0.0), (0.18, 0.05), (0.18, 0.52), (0.09, 0.74), (0.085, 0.84)], MILK, PLASTIC, 10, 160, 380)
    S.lathe(p, [(0.115, 0.82), (0.11, 0.93), (0.01, 0.96)], GOLD, FOIL, 10, 160, 380)
    streak(p, [(-0.09, 0.14), (-0.10, 0.50)], 0.05, -0.18, add=0.35)
    return p


def kv_moon():
    """A new Moon on a wire, for everybody who is proud to work up here. how = whip."""
    p = Piece(615)
    p.tube(0.10, 0.14, DARK, 8, mat=PLASTIC)
    p.stick((0, 0, 0.1), (0, 0, 1.62), 0.035, CHROME, 5, TIN, r2=0.024)
    c = arc(0.36, 60, 300, 12, 0, 1.92) + arc(0.315, 285, 75, 10, 0.155, 1.92)
    p.sheet(c, GOLD, t=0.10, mat=FOIL, bevel=0.03).move(0, -0.05, 0)
    p.halo(-0.05, 1.92, 0.85, WARM, -0.12, 12, 0.35, STEADY)
    return p


# --- the egg beater ----------------------------------------------------------------------------------------------------------------------
def spring(p, r=0.20, h=1.7, turns=6, w=0.048, color=RED, per=8, k=4):
    """A visible spring round a silver rod: foot at the joint, h long; the game stretches it."""
    n = turns * per
    p.stick((0, 0, 0), (0, 0, h), r * 0.36, SILVER, 6, TIN)
    p.wire([(math.cos(math.tau * i / per) * r, math.sin(math.tau * i / per) * r, h * (0.04 + 0.92 * i / n)) for i in range(n + 1)], w, color, PLASTIC, k=k)
    for z in (0.02, h - 0.10):
        S.lathe(p, [(r * 1.25, 0), (r * 1.25, 0.08)], DARK, TIN, 10, 170, 370).move(0, 0, z)
    return p


def eggshell(p, r, h, color, n=14, x=0.0, y=0.0, z=0.0):
    """An egg, blunt end down."""
    prof = [(0.0, 0.0), (0.50, 0.035), (0.80, 0.13), (0.98, 0.29), (1.0, 0.42), (0.90, 0.61), (0.68, 0.80), (0.38, 0.94), (0.0, 1.0)]
    spun(p, [(q[0] * r, q[1] * h) + (() if i == 0 else (color, PLASTIC)) for i, q in enumerate(prof)], n, x, y, z, sharp=80)
    return p


def kv_w_whisk():
    """Whisks, bent round: one looks right through them. r = 1.15, 0.62 wide."""
    p = Piece(620)
    r, h = 1.10, 0.27
    wire_ = "#dde3ee"
    for y in (-h, h):
        p.wire([(math.cos(math.tau * i / 24) * r, y, math.sin(math.tau * i / 24) * r) for i in range(24)], 0.085 if y < 0 else 0.06, ORANGE if y < 0 else shade(ORANGE, 0.6), PLASTIC, closed=True, k=5 if y < 0 else 4)
    for i in range(8):
        a = math.tau * i / 8
        loop = [(0.20, -0.10, -0.34), (0.55, -0.26, -0.37), (0.86, -0.22, -0.33), (1.06, 0.0, -h), (0.86, 0.22, -0.33), (0.55, 0.26, -0.37), (0.20, 0.10, -0.34)]
        p.wire([(math.cos(a) * u - math.sin(a) * v, y, math.sin(a) * u + math.cos(a) * v) for u, v, y in loop], 0.03, wire_, TIN, k=3)
    for i in range(18):
        m = p.mark()
        p.box(0.17, 0.66, 0.07, "#ffd9a0", mat=PLASTIC, bottom=True).move(0, 0, r * 1.005)
        p.group(m).turn(20 * i, "Y")
    turned(p, [(0.24, 0.20), (0.24, -0.34, DARK, PLASTIC), (0.19, -0.42, ORANGE, PLASTIC), (0, -0.44, shade(ORANGE, 1.2), PLASTIC)], 12)
    nuts(p, 0.13, 3, -0.40, 0.045)
    return p


def kv_beater():
    """An egg beater on whisks: see-through wheels, springs one can watch, and at the tiller, of all people, an egg."""
    p = Piece(621)
    ax, yn, yf = 1.95, 0.62, 1.95
    tube_ = "#d9482b"
    for y, c in ((yf, shade(tube_, 0.45)), (yn, tube_)):
        p.wire([(-2.95, y, 2.12), (-2.60, y, 1.72), (2.45, y, 1.72), (2.95, y, 2.12)], 0.095, c, PLASTIC, k=7)
        for s in (-1, 1):                                             # arches that hold the springs
            top = y - 0.20 if y == yn else y
            p.wire([(s * 1.06, y, 1.78), (s * 1.50, y - 0.05, 2.76), (s * ax, top, 3.04)] + ([(s * 2.36, y - 0.05, 2.72), (s * 2.62, y, 1.78)] if s < 0 else []), 0.085, c, PLASTIC, k=6)
            if y == yn:
                p.bolt(s * ax, 3.04, 0.12, top - 0.08, CHROME)
    for x in (-2.6, 2.45):
        p.tube(0.08, yf - yn, shade(tube_, 0.7), 6, mat=PLASTIC, axis="Y").move(x, yf, 1.72)
    # the tub: enamel, with a chipped rim
    tub = [(-1.05, 1.46), (1.10, 1.46), (1.62, 1.78), (1.70, 2.28), (-1.62, 2.28), (-1.50, 1.80)]
    pillow(p, tub, ORANGE, 1.42, 0.20, 3, PLASTIC, crown=0.05, side=shade(ORANGE, 0.9)).move(0, 0.56, 0)
    p.wire([(-1.66, 0.58, 2.30), (1.74, 0.58, 2.30)], 0.06, "#f3ead6", PLASTIC, k=6)
    p.box(3.3, 1.3, 0.06, DARK, mat=PLASTIC).move(0.02, 1.28, 2.25)
    p.printed("patch", -0.86, 1.92, 0.60, 0.46, -6, ORANGE)
    # the works: the big cog turns by itself (kv_crank), this is what it hangs on
    p.sheet(circle(0.30, 12, 0.18, 1.98), DARK, t=0.18, mat=TIN, bevel=0.05).move(0, 0.34, 0)
    p.sheet(cog(0.22, 9, 0.07, 0.98, 1.98), "#f3ead6", t=0.10, mat=TIN, bevel=0.0).move(0, 0.41, 0)
    p.wire([(0.98, 0.42, 1.98), (1.45, 0.47, 1.62), (1.95, 0.52, 1.20)], 0.05, DARK, PLASTIC, k=5)
    # front deck for the crew, rear deck for the air: salt and pepper
    p.sheet(rrect(1.62, 0.14, 0.06, 2.36, 2.30, n=2), WOODY, t=1.2, mat=WOOD, bevel=0.03).move(0, 0.62, 0)
    p.sheet(rrect(1.45, 0.14, 0.06, -2.05, 2.30, n=2), WOODY, t=1.2, mat=WOOD, bevel=0.03).move(0, 0.62, 0)
    for x, c, l in ((-1.52, "#f4f1ea", "S"), (-2.32, "#5f5c6e", "P")):
        S.lathe(p, [(0.31, 0.0), (0.35, 0.06), (0.35, 0.94), (0.27, 1.08)], c, PLASTIC, 12, 160, 380).move(x, 1.05, 2.42)
        S.lathe(p, [(0.29, 1.06), (0.30, 1.10), (0.28, 1.32), (0.15, 1.46), (0.01, 1.48)], CHROME, TIN, 12, 160, 380).move(x, 1.05, 2.42)
        p.text(l, 0.62, RED if l == "S" else PALE, 0.0, "Shrikhand-Regular", x, 0.68, 2.88, res=1)
        for i in range(3):
            p.sheet(circle(0.03, 5, x - 0.09 + 0.09 * i, 3.68 + 0.03 * (i == 1)), INK, t=0, mat=PAPER).move(0, 0.76, 0)
    p.wire([(-2.68, 0.80, 2.76), (-2.32, 0.65, 2.76), (-1.52, 0.65, 2.76), (-1.16, 0.80, 2.76)], 0.045, RED, PLASTIC, k=5)
    p.wire([(-1.30, 0.95, 3.62), (-1.05, 0.90, 3.80), (-0.82, 0.92, 3.40), (-0.62, 0.90, 3.0)], 0.045, DARK, PLASTIC, k=5)          # the air hose
    # tiller
    p.wire([(1.02, 1.05, 2.25), (0.96, 1.05, 2.80), (0.80, 1.00, 3.02)], 0.05, CHROME, TIN, k=6)
    p.wire([(0.80, 0.72, 3.02), (0.80, 1.30, 3.02)], 0.065, DARK, PLASTIC, k=6)
    headlamp(p, 3.02, 2.02, 0.25, 1, 0.38, long=9.0, shell="#f3ead6", mat=PLASTIC)
    for y, c in ((yf, shade(tube_, 0.45)), (yn, tube_)):              # a rolling pin for a bumper, well ahead of the wheels
        p.wire([(2.90, y, 2.08), (3.20, y, 1.96), (3.34, y, 1.58)], 0.06, c, PLASTIC, k=6)
    p.tube(0.14, 2.1, WOODY, 12, mat=WOOD, axis="Y", lid=shade(WOODY, 1.2)).move(3.34, 2.35, 1.58)
    p.sheet(circle(0.14, 12, 3.34, 1.58), shade(WOODY, 1.15), t=0.08, mat=WOOD, bevel=0.03).move(0, 0.20, 0)
    taillamp(p, -2.98, 2.02, 0.13, 0.32, 0.50)
    underglow(p, -0.9, 0.9, ORANGE, 1.36, 0.75, 0.06)
    return p


def kv_spring():
    return spring(Piece(622), 0.21, 1.75, 6, 0.055, "#f2c21e")


def kv_crank():
    """The big cog of an egg beater with its crank. Turns as the wheels do, half as fast."""
    p = Piece(623)
    p.sheet(cog(0.66, 20, 0.10), "#f3ead6", t=0.10, mat=TIN, bevel=0.0, holes=[circle(0.14, 7, math.cos(math.tau * i / 5 + 0.3) * 0.34, math.sin(math.tau * i / 5 + 0.3) * 0.34) for i in range(5)])
    p.sheet(shift(rrect(0.16, 0.78, 0.07, 0, -0.10, 2), 0, 0, 1, 0), RED, t=0.07, mat=PLASTIC, bevel=0.02).move(0, -0.09, 0)
    p.stick((0, -0.08, 0.58), (0, -0.42, 0.58), 0.09, WOODY, 8, WOOD, r2=0.11)
    p.sheet(circle(0.11, 8, 0, 0.58), shade(WOODY, 1.2), t=0, mat=WOOD).move(0, -0.42, 0)
    p.bolt(0, 0, 0.09, -0.08, BRASS)
    return p


def kv_egg():
    """The bravest egg of the city, in a jam jar, on a spring. Joint in the seat."""
    p = Piece(624)
    suit, shell = "#f4f1ea", "#f6c79a"
    p.wire([(math.cos(math.tau * i / 7) * 0.26, math.sin(math.tau * i / 7) * 0.26, -0.62 + 0.60 * i / 21) for i in range(22)], 0.045, "#f2c21e", PLASTIC, k=4)
    p.tube(0.52, 0.16, RED, 14, mat=KNIT).move(0, 0, -0.04)
    p.sheet(shift(rrect(0.15, 1.75, 0.07, 0, 0, 2), -0.52, 0.02, 1, 5), WOODY, t=0.10, mat=WOOD, bevel=0.03).move(0, 0.16, 0)       # a wooden spoon to lean on
    p.sheet(circle(0.40, 14, -0.70, 1.98, sq=1.32), WOODY, t=0.12, mat=WOOD, bevel=0.05).move(0, 0.14, 0)
    soft(p.ball(0.50, suit, 13, 8, PAPER, squash=1.12)).move(0, 0, 0.58)
    for s in (-1, 1):                                                 # belts
        p.wire([(s * 0.10, -0.40, 0.95), (s * 0.24, -0.52, 0.62), (s * 0.38, -0.40, 0.24)], 0.05, ORANGE, KNIT, k=4)
    p.printed("gauge", -0.02, 0.60, 0.30, -0.55, 0, suit)
    p.wire([(0.26, -0.40, 0.86), (0.58, -0.52, 0.62), (0.80, -0.36, 0.78)], 0.13, suit, PAPER, k=7, r2=0.10)
    p.ball(0.14, ORANGE, 8, 5, KNIT).move(0.82, -0.32, 0.82)
    S.lathe(p, [(0.40, 1.00), (0.64, 1.03), (0.66, 1.08), (0.66, 1.20), (0.60, 1.23)], RED, TIN, 18, 170, 370, cols=[RED, "#f0b2ac", RED, "#f0b2ac"])
    S.lid(p, 0.62, 1.225, "#8a3030", TIN, 16)
    eggshell(p, 0.46, 1.16, shell, 15, 0.02, 0.04, 1.14)
    eyes(p, 0.10, 1.74, 0.155, -0.37, "#7a4bd0", 1, 1.25, 12)
    p.printed("mouth_zig", 0.10, 1.44, 0.17, -0.45, -3, shell)
    for x, a in ((-0.10, 16), (0.24, -10)):                          # it is a little worried
        p.sheet(shift(rrect(0.20, 0.045, 0.02, 0, 0, 1), x, 1.99, 1, a), "#8a5a3a", t=0, mat=PAPER).move(0, -0.37, 0)
    jar = [(-0.62, 1.20), (0.62, 1.20), (0.66, 1.32), (0.66, 2.22), (0.60, 2.42), (0.44, 2.52), (-0.44, 2.52), (-0.60, 2.42), (-0.66, 2.22), (-0.66, 1.32)]
    film(p, jar, -0.62, add=0.06)
    rim(p, jar, 0.12, -0.64, add=0.62)
    streak(p, [(-0.46, 1.42), (-0.50, 1.85), (-0.42, 2.28)], 0.13, -0.66, add=0.7)
    streak(p, [(0.44, 2.36), (0.50, 2.22), (0.50, 1.95)], 0.07, -0.66, add=0.5)
    return p


def kv_crew():
    """Three smaller ones in a box, belted in. Joint in the middle of the box, below."""
    p = Piece(625)
    pulp = "#7fc4a8"
    low = [(-0.72, 0.30), (-0.66, 0.02), (-0.36, 0.0), (-0.26, 0.14), (-0.16, 0.0), (0.16, 0.0), (0.26, 0.14), (0.36, 0.0), (0.66, 0.02), (0.72, 0.30)]
    p.sheet(low, pulp, t=0.10, mat=CARD, bevel=0.03).move(0, -0.30, 0)
    p.box(1.40, 0.5, 0.05, shade(pulp, 0.6), mat=CARD).move(0, 0.0, 0.18)
    for x, c, r, h in ((-0.46, "#f3ece0", 0.20, 0.52), (0.0, "#e2ab7c", 0.21, 0.58), (0.46, "#bfe0ea", 0.19, 0.48)):
        eggshell(p, r, h, c, 9, x, -0.02, 0.16)
        for s in (-1, 1):
            p.sheet(circle(0.048, 7, x + 0.05 + s * 0.075, 0.45, sq=1.25), INK, t=0, mat=PAPER).move(0, -0.225, 0)
            p.sheet(circle(0.018, 5, x + 0.035 + s * 0.075, 0.47), WHITE, t=0, mat=PAPER).move(0, -0.235, 0)
        p.sheet(circle(0.035, 6, x + 0.05, 0.36), "#a23b3b", t=0, mat=PAPER).move(0, -0.225, 0)
    p.wire([(-0.70, -0.33, 0.24), (0.70, -0.33, 0.24)], 0.035, RED, KNIT, k=4)
    return p


def kv_brolly():
    """Off somebody's ice cream. Upside down it hears the Moon. how = whip."""
    p = Piece(626)
    p.stick((0, 0, 0), (0, 0, 1.55), 0.045, WOODY, 6, WOOD)
    m = p.mark()
    n = 12
    cols = ("#e8407c", "#f6ead0", "#2fb5a5")
    prof = ((0.06, 0.0), (0.62, 0.15), (1.18, 0.48))
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            for side in (-1, 1):
                c = shade(cols[i % 3], 1.0 if side > 0 else 0.62)
                S.face(p, [(math.cos(a0) * r0, math.sin(a0) * r0, z0 + 0.012 * side), (math.cos(a1) * r0, math.sin(a1) * r0, z0 + 0.012 * side), (math.cos(a1) * r1, math.sin(a1) * r1, z1 + 0.012 * side), (math.cos(a0) * r1, math.sin(a0) * r1, z1 + 0.012 * side)],
                       (0, 0, side), c, PAPER)
    p.stick((0, 0, -0.05), (0, 0, 0.82), 0.035, WOODY, 5, WOOD)
    p.ball(0.10, RED, 8, 5, PLASTIC).move(0, 0, 0.86)
    p.group(m).turn(52, "X").turn(16, "Y").move(0.0, 0.0, 1.62)
    p.halo(0.12, 2.15, 0.55, "#ff8ab8", -0.75, 10, 0.4, STEADY)
    return p


# --- the camper ----------------------------------------------------------------------------------------------------------------------------
LINE_A, LINE_B, LOW = (-4.12, 6.74), (1.92, 6.66), 0.34               # the washing line


def kv_camper():
    """The peg family on holiday, wrapped in emergency foil to be on the safe side. Nobody has taken the washing in."""
    p = Piece(630)
    ax, r, zb = 2.60, 0.92, 0.74
    gold = "#efb43c"
    floor_(p, -4.15, 4.05, 0.60, 0.36, 2.2, y=0.35)
    leaf(p, -ax, 0.70)
    leaf(p, ax, 0.70)
    lower = [(-4.18, zb + 0.06)] + arch(-ax, r, 1.10, zb) + arch(ax, r, 1.10, zb) + [(4.12, zb + 0.06), (4.30, 1.10), (4.32, 1.70), (4.22, 2.24), (-4.26, 2.24), (-4.30, 1.10)]
    pillow(p, lower, MINT, 2.6, 0.13, 3, PLASTIC)
    w1 = [(2.34, 2.60), (3.62, 2.60), (3.24, 3.74), (2.34, 3.80)]
    upper = [(-4.24, 2.10), (4.22, 2.10), (4.02, 2.62), (3.62, 3.90), (3.36, 4.24), (2.86, 4.44), (-3.60, 4.52), (-4.08, 4.32), (-4.26, 3.86)]
    pillow(p, upper, gold, 2.6, 0.28, 4, FOIL, holes=[w1], hole_deep=0.18, hole_col="#5b3d1c", side="#d99a2c")
    for (xa, za), (xb, zb) in (((4.05, 2.62), (3.66, 3.86)),):         # the screen in front
        S.face(p, [(xa - 0.04, 0.42, za + 0.12), (xa - 0.04, 2.2, za + 0.12), (xb + 0.10, 2.2, zb - 0.16), (xb + 0.10, 0.42, zb - 0.16)], (1, 0, 0.3), "#3b4f8a", GLASS)
    S.torn(p, -4.20, 4.12, 2.18, 0.30, -0.045, gold, 0.62)
    for (a, b), w in (((-3.72, 4.02), 0.44), ((1.96, 4.08), 0.44), ((-0.02, 2.36), 0.42), ((3.72, 2.42), 0.34)):         # it is only stuck on
        d = 38 if a < 0 else -34
        for k in (d, d + 86):
            p.decal(shift(rect(0.17, w * 1.5, 0, -w * 0.75), a, b, 1, k), "#dfe4ee", TAPE, y=-0.070 - 0.012 * (k == d))
    # inside: the driver, a lamp, what hangs from the mirror
    inside(p, [(2.20, 2.05), (4.02, 2.05), (3.52, 3.92), (2.20, 3.92)], "#2a2146", 1.7)
    S.face(p, [(4.00, 0.20, 2.05), (4.00, 1.72, 2.05), (3.50, 1.72, 3.92), (3.50, 0.20, 3.92)], (-1, 0, 0), "#4a3a5a", PAPER)
    p.sheet(offset(w1, -0.18), "#c98a4a", t=0, mat=PAPER).move(0.04, 1.65, 0.02)
    p.box(0.42, 0.7, 1.0, RED, mat=KNIT).move(2.44, 1.05, 2.30)
    steering(p, 3.42, 2.76, 1, 0.95)
    p.band(w1, 0.10, PALE, -0.03, True, PLASTIC)
    groove(p, [(2.16, 1.60), (2.16, 3.96), (3.36, 3.90), (3.80, 2.60), (3.80, 2.2)], -0.055, 0.05)
    p.box(0.30, 0.10, 0.09, CHROME, mat=TIN, bottom=True).move(2.52, -0.13, 2.02)
    # living room and front door
    for x, w, k in ((-3.05, 1.45, 3), (1.16, 1.36, 8)):
        o = rrect(w + 0.36, 1.28, 0.26, x, 2.62, n=3)
        i_ = rrect(w, 0.94, 0.16, x, 2.79, n=3)
        p.sheet(o, PALE, t=0.12, mat=PLASTIC, holes=[i_], bevel=0.04).move(0, -0.18, 0)
        p.panel(w, 0.94, WINDOW, WARM, x, -0.08, 2.79, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        p.box(w + 0.30, 0.18, 0.08, PALE, mat=PLASTIC, bottom=True).move(x, -0.20, 2.56)
    p.sheet(rrect(1.12, 2.62, 0.18, -1.05, 1.02, n=3), RED, t=0.10, mat=WOOD, bevel=0.04).move(0, -0.17, 0)
    S.porthole(p, -1.05, 3.02, 0.29, WARM, -0.17, PALE, 12, 0.07)
    p.printed("smiley", -1.05, 1.98, 0.62, -0.20, 5, RED)
    p.ball(0.06, BRASS, 7, 4, TIN).move(-0.62, -0.22, 2.36)
    p.box(1.25, 0.45, 0.16, WOODY, mat=WOOD, bottom=True).move(-1.05, -0.12, 0.72)
    # an awning against moonburn
    n, x0, x1, za, zb, yb = 7, -4.02, -2.08, 4.26, 3.98, -0.44
    k = 2.2 / METRES[TARTAN]
    S.face(p, [(x0, -0.02, za), (x1, -0.02, za), (x1 + 0.05, yb, zb), (x0 - 0.05, yb, zb)], (0, -0.4, 1), WHITE, TARTAN, [(x0 * k, 0), (x1 * k, 0), (x1 * k, 0.5 * k), (x0 * k, 0.5 * k)])
    hem = [(x0 - 0.05 + (x1 - x0 + 0.10) * i / (n * 4), zb - 0.20 * abs(math.sin(math.pi * i / 4)) ** 0.7) for i in range(n * 4 + 1)]
    p.sheet([(x1 + 0.05, zb + 0.01), (x0 - 0.05, zb + 0.01)] + hem, WHITE, t=0, mat=TARTAN, scale=2.2).move(0, yb - 0.005, 0)
    p.printed("par_avion", 0.98, 1.50, 0.52, -0.03, -3, MINT)
    # roof: rack, luggage, chimney, hatch, the mast of the dish
    for y in (0.35, 2.1):
        c = CHROME if y < 1 else shade(CHROME, 0.5)
        p.wire([(-3.72, y, 4.46), (-3.72, y, 4.80), (0.36, y, 4.78), (0.36, y, 4.42)], 0.045, c, TIN, k=5)
    for x in (-2.4, -1.0):
        p.stick((x, 0.35, 4.48), (x, 0.35, 4.80), 0.035, CHROME, 5, TIN)
    p.box(1.30, 1.2, 0.56, "#8a4f34", mat=DENIM, side="#6b3b28").move(-2.95, 1.15, 4.50)
    for x in (-3.30, -2.60):
        p.box(0.10, 1.24, 0.59, BRASS, mat=DENIM).move(x, 1.15, 4.50)
    p.printed("patch", -2.95, 4.78, 0.34, 0.52, 9, "#8a4f34")
    lying(p, [(0.0, -0.66), (0.17, -0.66, "#5b5f74", DENIM), (0.17, 0.66, "#3f63a6", DENIM), (0.0, 0.66, "#7f95c4", DENIM)], 12, 1, -1.48, 0.95, 4.68)
    S.lathe(p, [(0.20, 0.0), (0.20, 0.72), (0.25, 0.74), (0.25, 0.80)], "#8f98ad", TIN, 12, 160, 380).move(-3.92, 1.7, 4.35)
    S.lathe(p, [(0.34, 0.90), (0.02, 1.14)], RED, TIN, 12, 160, 380).move(-3.92, 1.7, 4.35)
    p.sheet(rrect(0.96, 0.24, 0.06, 0.98, 4.40, n=2), RED, t=1.1, mat=PLASTIC, bevel=0.03).move(0, 0.65, 0)
    p.box(0.76, 0.86, 0.02, "#1d1626", mat=PAPER).move(0.98, 1.20, 4.635)
    m = p.mark()
    p.sheet(rrect(0.98, 0.10, 0.04, 0.49, 0, n=1), RED, t=1.1, mat=PLASTIC, bevel=0.03)
    p.group(m).turn(-68, "Y").move(1.44, 0.65, 4.64)
    p.stick((1.92, 1.0, 4.40), (1.92, 1.0, 6.78), 0.06, CHROME, 6, TIN)
    p.stick((-4.12, 1.0, 4.10), (-4.12, 1.0, 6.86), 0.06, WOODY, 6, WOOD)
    p.ball(0.11, RED, 8, 5, PLASTIC).move(-4.12, 1.0, 6.92)
    p.wire([(LINE_A[0] + (LINE_B[0] - LINE_A[0]) * i / 14, 1.0, sag(LINE_A, LINE_B, LOW, LINE_A[0] + (LINE_B[0] - LINE_A[0]) * i / 14)) for i in range(15)], 0.028, CREAM, PAPER, k=4)
    for i in range(9):                                                # it is a holiday, after all
        x = -3.55 + 0.86 * i
        S.dot(p, x, 4.36 - (0.10 if i in (0, 8) else 0.0), 0.085, (GOLD, "#ff6a8a", "#8fe0ff")[i % 3], 0.04, 5, i / 3)
    # tin
    fender(p, -ax, r, 1.08, 4, 176, 0.62, PALE, 0.10, -0.24)
    fender(p, ax, r, 1.08, 4, 176, 0.62, PALE, 0.10, -0.24)
    headlamp(p, 4.30, 1.52, 0.34, 1, -0.06, long=10.0)
    p.neon([(4.02, 2.02), (4.20, 1.98)], AMBER, r=0.045, y=-0.12, glow=5)
    taillamp(p, -4.20, 1.42, 0.15, 0.46, -0.05)
    bumper(p, 4.52, 0.92, 2.4, 0.15)
    bumper(p, -4.46, 0.92, 2.4, 0.15, s=-1)
    S.lathe(p, [(0.26, 0.0), (0.30, 0.06), (0.30, 0.80), (0.12, 0.98), (0.10, 1.12)], "#2f86c8", TIN, 12, 160, 380).move(-4.62, 1.0, 1.02)
    underglow(p, -1.3, 1.3, MINT, 0.42)
    return p


def kv_dad():
    """Father peg. He knows the way. Joint at the neck."""
    p = Piece(631)
    peg_man(p, 1.32, "#2f7bff", 1, "#e2b26e", MINT)
    m = p.mark()                                                      # a sun hat, woven
    S.lathe(p, [(0.62, 0.0), (0.66, 0.03), (0.38, 0.10), (0.33, 0.36), (0.20, 0.44), (0.01, 0.46)], "#e9cf92", CORK, 14, 160, 380, cols=["#e9cf92", "#e9cf92", RED, "#e9cf92", "#e9cf92"])
    p.group(m).turn(6, "Y").move(0.02, 0, 1.22)
    return p


def kv_kid():
    """Looks out of the roof when a letter comes by. It has folded one itself. how = peep."""
    p = Piece(632)
    p.sheet([(-0.20, -0.75), (-0.03, -0.75), (-0.03, 0.20), (0.03, 0.20), (0.03, -0.75), (0.20, -0.75), (0.23, 0.48), (0.14, 0.72), (-0.14, 0.72), (-0.23, 0.48)], "#ecc487", t=0.34, mat=WOOD, bevel=0.06).move(0, -0.17, 0)
    p.wire([(-0.26, -0.19, 0.24), (0.26, -0.19, 0.24)], 0.03, CHROME, TIN, k=5)
    eyes(p, 0.01, 0.48, 0.105, -0.17, "#e2562e", 1, 1.15, 12)
    p.printed("mouth_grin", 0.02, 0.32, 0.10, -0.185, 0, "#ecc487")
    p.tube(0.26, 0.15, RED, 10, mat=KNIT).move(0, 0, 0.0)
    p.wire([(-0.18, -0.08, 0.06), (-0.44, -0.16, 0.26), (-0.50, -0.18, 0.62)], 0.045, "#ecc487", WOOD, k=5)
    p.poly([(-0.86, -0.20, 0.62), (-0.18, -0.20, 0.78), (-0.70, -0.20, 0.86)], "#fbf7ee", PAPER)
    p.poly([(-0.70, -0.21, 0.70), (-0.18, -0.21, 0.78), (-0.62, -0.21, 0.52)], "#d9d3c8", PAPER)
    return p


def kv_dish():
    """A pie tin with one ear on the Moon. Nods. Joint at its foot."""
    p = Piece(633)
    p.stick((0, 0, -0.1), (0, 0, 0.34), 0.055, CHROME, 6, TIN)
    m = p.mark()
    S.lathe(p, [(0.03, 0.0), (0.34, 0.05), (0.62, 0.17), (0.86, 0.36), (0.94, 0.37)], "#d5dbe8", FOIL, 20, flip=True, flute=0.012)
    S.lathe(p, [(0.03, -0.03), (0.34, 0.02), (0.62, 0.14), (0.88, 0.33)], "#8790a6", TIN, 20)
    for i in range(3):
        a = math.tau * (i / 3 + 0.1)
        p.stick((math.cos(a) * 0.66, math.sin(a) * 0.66, 0.20), (0, 0, 0.80), 0.022, CHROME, 4, TIN)
    p.ball(0.11, RED, 8, 5, PLASTIC).move(0, 0, 0.82)
    p.group(m).turn(58, "X").turn(30, "Z").move(0.04, -0.12, 0.52)
    return p


def kv_suit():
    """Shrunk in the wash. Hangs by its shoulders. how = hang."""
    p = Piece(634)
    c = "#dcd8e6"
    o = [(-0.30, 0.0), (0.30, 0.0), (0.62, -0.22), (0.72, -0.72), (0.50, -0.76), (0.40, -0.38), (0.37, -0.80), (0.42, -1.44), (0.10, -1.46), (0.0, -0.98), (-0.10, -1.46), (-0.42, -1.44), (-0.37, -0.80), (-0.40, -0.38), (-0.50, -0.76), (-0.72, -0.72), (-0.62, -0.22)]
    p.sheet(o[::-1], c, t=0.07, mat=KNIT, bevel=0.03, back=True)
    p.sheet(rrect(0.34, 0.24, 0.04, 0, -0.62, n=1), "#8d96aa", t=0.05, mat=TIN, bevel=0.02).move(0, -0.05, 0)
    p.printed("patch", 0.17, -0.24, 0.22, -0.02, 6, c)
    for s in (-1, 1):
        p.decal([(s * 0.40, -1.30), (s * 0.12, -1.32), (s * 0.10, -1.45), (s * 0.41, -1.44)][::s], RED, KNIT, y=-0.02)
        p.decal([(s * 0.70, -0.62), (s * 0.47, -0.66), (s * 0.50, -0.75), (s * 0.71, -0.72)][::s], RED, KNIT, y=-0.02)
        p.box(0.07, 0.12, 0.26, WOODY, mat=WOOD, bottom=True).move(s * 0.22, 0.02, -0.12)
    return p


def kv_socks():
    """A pair, for once. how = hang."""
    p = Piece(635)
    for i, (x, dz) in enumerate(((-0.26, 0.0), (0.24, 0.05))):
        cols = (RED, CREAM)
        zs = [0.0, -0.20, -0.40, -0.60, -0.80, -0.98]
        for k, (za, zb) in enumerate(zip(zs, zs[1:])):
            p.sheet([(x - 0.17, zb + dz), (x + 0.17, zb + dz), (x + 0.17, za + dz), (x - 0.17, za + dz)], cols[(k + i) % 2], t=0.05, mat=KNIT, bevel=0.0)
        foot = smooth([(x - 0.17, -0.98 + dz), (x - 0.19, -1.28 + dz), (x + 0.10, -1.34 + dz), (x + 0.46, -1.26 + dz), (x + 0.44, -1.06 + dz), (x + 0.17, -0.98 + dz)], 1)
        p.sheet(foot, cols[i % 2], t=0.05, mat=KNIT, bevel=0.0)
        p.box(0.07, 0.12, 0.26, WOODY, mat=WOOD, bottom=True).move(x, 0.02, dz - 0.10)
    return p


def kv_rag():
    """The good blanket. how = hang."""
    p = Piece(636)
    n = 6
    rows = []
    for i in range(n + 1):
        x = -0.62 + 1.24 * i / n
        rows.append([(x, 0.03 * math.sin(i * 1.9), 0.0), (x * 1.02, 0.07 * math.sin(i * 1.9 + 0.5), -0.6), (x * 1.0, 0.10 * math.sin(i * 1.9 + 1.0), -1.18 + 0.03 * math.sin(i * 2.3))])
    k = 1.0 / METRES[TARTAN] * 2.2
    for a, b in zip(rows, rows[1:]):
        for (a0, a1), (b0, b1) in (((a[0], a[1]), (b[0], b[1])), ((a[1], a[2]), (b[1], b[2]))):
            S.face(p, [a1, b1, b0, a0], (0, -1, 0), WHITE, TARTAN, [(q[0] * k, q[2] * k) for q in (a1, b1, b0, a0)])
    for x in (-0.46, 0.46):
        p.box(0.07, 0.12, 0.26, WOODY, mat=WOOD, bottom=True).move(x, -0.02, -0.12)
    return p


# --- the matchbox --------------------------------------------------------------------------------------------------------------------------
def kv_w_fat():
    """What a matchbox needs behind. r = 1.02, 0.95 wide."""
    p = Piece(640)
    r, w = 1.02, 0.95
    k = tyre(p, r, w, 0.62, wall=SOOT2, blocks=18, n=26)
    turned(p, [(k + 0.10, -w * 0.52), (k + 0.09, -w * 0.545, "#e8dcc0", PLASTIC), (k + 0.01, -w * 0.52, "#e8dcc0", PLASTIC)], 26)
    turned(p, [(k, -0.10), (k * 0.98, -0.30, GOLD, TIN), (k * 0.86, -0.16, shade(GOLD, 0.7), TIN), (0.0, -0.12, "#241c2c", TIN)], 22)
    for i in range(5):                                                # five matches for spokes
        m = p.mark()
        match(p, (0, 0.06), (0, k * 0.74), 0.06, RED, -0.26)
        p.group(m).turn(72 * i, "Y")
    turned(p, [(0.15, -0.20), (0.14, -0.40, CHROME, TIN), (0, -0.44, shade(CHROME, 1.2), TIN)], 10)
    return p


def kv_w_spool():
    """A small reel of thread with a rubber band for a tyre. r = 0.66, 0.44 wide."""
    p = Piece(641)
    r, w = 0.66, 0.44
    turned(p, [(r * 0.93, w * 0.5), (r, w * 0.3, shade(RED, 0.7), PLASTIC), (r, -w * 0.3, RED, PLASTIC), (r * 0.93, -w * 0.5, shade(RED, 1.1), PLASTIC), (r * 0.80, -w * 0.52, shade(RED, 0.8), PLASTIC),
               (r * 0.79, -w * 0.56, WOODY, WOOD), (r * 0.52, -w * 0.62, WOODY, WOOD), (r * 0.50, -w * 0.58, shade(WOODY, 0.6), WOOD), (r * 0.20, -w * 0.58, PALE, PAPER), (r * 0.19, -w * 0.30, INK, PLASTIC), (0, -w * 0.30, INK, PLASTIC)], 22)
    for i in range(3):
        a = math.tau * i / 3
        p.sheet(circle(0.055, 7, math.cos(a) * r * 0.35, math.sin(a) * r * 0.35), "#2f86c8", t=0, mat=PAPER).move(0, -w * 0.60, 0)
    for i in range(14):
        m = p.mark()
        p.box(0.07, w * 0.8, 0.04, shade(RED, 0.75), mat=PLASTIC).move(0, 0, r * 0.98)
        p.group(m).turn(i * 360 / 14, "Y")
    return p


def kv_rod():
    """North Star safety matches, chopped and lowered. What is behind it is its own sparkler, and it is not going to look round."""
    p = Piece(642)
    lab = "#c42f28"
    m0 = p.mark()
    for y, d in ((1.95, 0.55), (0.42, 1.0)):                          # the frame: two long matches, heads first
        m = p.mark()
        p.stick((-3.05, y, 0.86), (2.72, y, 0.80), 0.15, shade(PALE, d), 4, WOOD)
        soft(p.ball(0.24, shade(RED, d), 11, 7, PLASTIC, squash=1.4)).turn(90, "Y").move(2.86, y, 0.80)
        p.group(m)
    # the sleeve is the bonnet, the drawer is the seat
    p.box(2.62, 1.75, 1.36, lab, mat=PAPER, side=shade(lab, 0.8), top=shade(lab, 1.15), bottom=True).move(1.18, 1.22, 1.00)
    p.sheet(rect(2.62, 1.36, 1.18, 1.00), lab, t=0.08, mat=PAPER, bevel=0.03).move(0, 0.27, 0)
    p.decal(rect(2.58, 0.27, 1.18, 1.03), "#4a2d25", CORK, y=0.255)
    for i, (z, l, h, b) in enumerate(((2.16, 1.50, 0.34, 0.03), (1.86, 1.12, 0.32, 0.05), (1.56, 1.36, 0.30, -0.02))):         # flames, painted by somebody who has never seen any
        p.decal(lick(2.47, z, l, h, b, -1)[::-1], "#ffb52e", PAPER, y=0.255)
        p.decal(lick(2.47, z, l * 0.62, h * 0.55, b * 0.6, -1)[::-1], "#ffe08a", PAPER, y=0.245)
    p.printed("matchbox", 0.72, 1.82, 0.96, 0.235, 0, lab)
    p._quad((2.50, 0.30, 1.0), (0, 1.7, 0), (0, 0, 1.36), shade(lab, 0.75), PAPER)
    for i in range(6):                                                # a comb for a grille
        S.bar(p, (2.56, 0.48 + i * 0.26, 1.08), (2.56, 0.48 + i * 0.26, 2.24), 0.09, 0.12, CHROME)
    dr = "#ead6ab"
    p.sheet([(-2.50, 1.02), (-0.13, 1.02), (-0.13, 1.92), (-2.50, 1.92)], dr, t=0.12, mat=CARD, bevel=0.04, side_mat=PAPER).move(0, 0.36, 0)
    p.box(2.36, 0.10, 0.92, shade(dr, 0.75), mat=CARD).move(-1.31, 1.98, 1.02)
    p.box(0.10, 1.60, 0.92, shade(dr, 0.85), mat=CARD).move(-2.46, 1.18, 1.02)
    p.box(2.3, 1.5, 0.05, DARK, mat=PAPER, bottom=True).move(-1.31, 1.18, 1.30)
    p.decal(rect(2.2, 0.10, -1.31, 1.72), RED, PAPER, y=0.325)
    p.text("7", 0.80, RED, 0.0, "Shrikhand-Regular", -0.45, 0.32, 1.06, res=1)
    p.box(0.50, 1.1, 0.30, RED, mat=KNIT).move(-0.92, 1.18, 1.34)
    p.box(0.20, 1.0, 1.02, shade(RED, 0.9), mat=KNIT).turn(-10, "Y").move(-1.30, 1.18, 1.36)
    steering(p, -0.26, 2.06, 1, 1.10)
    # a small screen, tilted back
    q = [(0.10, 2.34), (-0.16, 2.92)]
    p.wire([(q[0][0], 0.42, q[0][1]), (q[1][0], 0.42, q[1][1]), (q[1][0], 1.95, q[1][1])], 0.045, CHROME, TIN, k=5)
    light(p, [[((0.10, 0.44, 2.36), 0), ((0.18, 0.44, 2.36), 0), ((-0.06, 0.44, 2.90), 0), ((-0.14, 0.44, 2.90), 0)]], "#dff2ff", 0.4)
    # engine: a bobbin, three bottle necks, straws
    lying(p, [(0.0, -0.62), (0.34, -0.62, CHROME, TIN), (0.34, -0.50, CHROME, TIN), (0.24, -0.48, SILVER, TIN), (0.26, 0.0, "#2f86c8", KNIT), (0.24, 0.48, "#2f86c8", KNIT), (0.34, 0.50, SILVER, TIN), (0.34, 0.62, CHROME, TIN), (0.0, 0.62, shade(CHROME, 1.2), TIN)], 14, 1, 1.32, 1.0, 2.62)
    for i in range(3):
        S.lathe(p, [(0.10, 0.0), (0.10, 0.24), (0.21, 0.46), (0.22, 0.50)], BRASS, TIN, 10, 160, 380).move(0.90 + 0.42 * i, 0.92, 2.84)
        S.lid(p, 0.19, 3.30, "#1c1622", TIN, 10, 0.90 + 0.42 * i, 0.92)
    for i in range(4):                                                # exhausts: drinking straws, the bent kind
        x = 1.48 - 0.38 * i
        p.wire([(x, 0.34, 1.44), (x - 0.02, 0.06, 1.42), (x - 0.14, -0.10, 1.22), (x - 0.36, -0.14, 1.02), (x - 0.62, -0.14, 0.98 - 0.02 * i)], 0.085, (WHITE, "#f2a83a")[i % 2], STRIPE, k=6)
    pipe(p, [(1.02, 0.96), (0.20, 0.94), (-0.46, 0.92)], 0.15, CHROME, y=-0.14, flare=1.35)
    # lamps, tail, the sparkler in its holder
    for y in (0.45,):
        p.stick((2.52, y + 0.1, 1.55), (2.72, y + 0.1, 1.66), 0.05, CHROME, 5, TIN)
    headlamp(p, 2.80, 1.72, 0.24, 1, 0.28, long=8.5)
    taillamp(p, -2.60, 1.22, 0.13, 0.36, 0.28)
    p.box(0.42, 0.5, 0.46, CHROME, mat=TIN).turn(24, "Y").move(-2.62, 1.15, 1.60)
    p.stick((-2.66, 1.15, 1.72), (SPARK[0], SPARK[1], SPARK[2]), 0.05, "#7b7f90", 6, TIN)
    p.stick((-2.92, 1.15, 2.14), (SPARK[0], SPARK[1], SPARK[2]), 0.085, "#4b4a5a", 7, CORK)
    p.group(m0).turn(1.6, "Y")                                        # nose down
    underglow(p, -0.4, 1.2, "#ff6a1f", 0.56)
    return p


SPARK = (-3.52, 1.15, 3.10)


def kv_match():
    """A match with a sparkler right behind it. Joint in the seat."""
    p = Piece(643)
    p.box(0.26, 0.26, 1.10, PALE, mat=WOOD).move(0, 0, 0)
    p.tube(0.27, 0.20, WHITE, 10, mat=TARTAN).move(0, 0, 0.82)
    soft(p.ball(0.43, "#d23a2c", 15, 10, PLASTIC, squash=1.28)).move(0.02, 0, 1.46)
    eyes(p, 0.09, 1.60, 0.185, -0.36, "#3a9fe0", 1, 1.12, 14, 0.9)
    p.printed("mouth_scream", 0.13, 1.20, 0.26, -0.43, -4, "#d23a2c")
    for s in (-1, 1):
        p.wire([(0.10, s * 0.14, 0.66), (0.40, s * 0.40 - 0.05, 0.62), (0.66, s * 0.34 - 0.08, 0.86)], 0.055, PALE, WOOD, k=5)
    for i in range(3):                                                # its hair is already smoking a little
        p.wire([(-0.10 + 0.09 * i, -0.05, 1.98), (-0.16 + 0.10 * i, -0.06, 2.12), (-0.12 + 0.13 * i, -0.05, 2.22)], 0.028, "#4a2620", PLASTIC, k=4)
    return p


def kv_scarf():
    """Blows out behind whoever drives too fast. Points to the left. how = whip, dir = 180."""
    p = Piece(644)
    n = 7
    for i in range(n):
        x0, x1 = -0.24 * i, -0.24 * (i + 1)
        z0, z1 = 0.07 * math.sin(i * 1.25) * i / 3, 0.07 * math.sin((i + 1) * 1.25) * (i + 1) / 3
        w0, w1 = 0.13 + 0.012 * i, 0.13 + 0.012 * (i + 1)
        y0, y1 = 0.05 * math.sin(i * 1.6), 0.05 * math.sin((i + 1) * 1.6)
        S.face(p, [(x1, y1, z1 - w1), (x0, y0, z0 - w0), (x0, y0, z0 + w0), (x1, y1, z1 + w1)], (0, -1, 0), shade(WHITE, (1.0, 0.80)[i % 2]), TARTAN, [(q[0] * 0.36, q[1] * 0.36) for q in ((x1, -w1), (x0, -w0), (x0, w0), (x1, w1))])
    x = -0.24 * n
    for i in range(3):
        z = 0.07 * math.sin(n * 1.25) * n / 3 - 0.13 + 0.13 * i
        p.stick((x, 0, z), (x - 0.18, 0, z - 0.02), 0.022, CREAM, 3, KNIT)
    return p


def kv_spark():
    """The business end of a sparkler. how = beat."""
    p = Piece(645)
    r = random.Random(4)
    p.ball(0.14, "#fff3c8", 8, 5, NEON)
    for i in range(13):
        a = math.tau * i / 13 + r.uniform(-0.12, 0.12)
        l = r.uniform(0.55, 1.05) * (1.0 if i % 2 else 0.72)
        w = 0.030
        d, n = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        q0, q1, q2 = d * 0.12, d * l * 0.7, d * l
        p.sheet([tuple(q0 - n * w), tuple(q1 - n * w * 0.7), tuple(q2), tuple(q1 + n * w * 0.7), tuple(q0 + n * w)], "#ffd566", t=0, mat=NEON).move(0, -0.03 * (i % 3), 0)
        if i % 3 == 0:
            e = d * (l + 0.16)
            p.sheet(star(0.10, 0.04, 4, e.x, e.y, a), "#fff0b8", t=0, mat=NEON).move(0, -0.06, 0)
    for f in p.bm.faces:
        for l in f.loops:
            l[p.aux].uv = (STEADY, 0.5)
    p.halo(0, 0, 2.3, "#ffb23a", -0.16, 18, 1.0, STEADY)
    p.halo(0, 0, 0.8, "#fff0c0", -0.18, 12, 1.0, STEADY)
    return p


def kv_spares():
    """Four more in the back seat. They would like to get off. Joint at their feet."""
    p = Piece(646)
    for x, a, h in ((-0.42, -20, 1.24), (-0.14, -5, 1.42), (0.14, 9, 1.32), (0.42, 22, 1.16)):
        m = p.mark()
        match(p, (0, 0), (0, h), 0.075, ("#d5302a", "#e8862e", "#d5302a", "#8a2f6a")[int((x + 0.42) / 0.27)])
        p.group(m).turn(a, "Y").move(x * 0.6, 0.12 * math.sin(x * 9), 0)
    p.wire([(-0.40, -0.12, 0.34), (0.0, -0.20, 0.34), (0.40, -0.12, 0.34)], 0.04, "#2f86c8", PLASTIC, k=5)
    return p


# --- the rocket and what pulls it ------------------------------------------------------------------------------------------------------------
def kv_w_reel():
    """A reel of strong thread, number forty, with lugs of rubber. r = 1.30, 0.80 wide."""
    p = Piece(650)
    r, w = 1.30, 0.80
    turned(p, [(r * 0.955, w * 0.5), (r * 0.98, w * 0.32, "#2b2632", PLASTIC), (r * 0.98, -w * 0.38, "#332d3c", PLASTIC), (r * 0.94, -w * 0.52, "#4a4358", PLASTIC), (r * 0.86, -w * 0.54, "#332d3c", PLASTIC),
               (r * 0.855, -w * 0.60, shade(WOODY, 0.8), WOOD), (r * 0.80, -w * 0.63, WOODY, WOOD), (r * 0.46, -w * 0.60, WOODY, WOOD), (r * 0.45, -w * 0.63, "#d8c49a", PAPER), (r * 0.15, -w * 0.63, CREAM, PAPER), (r * 0.14, -w * 0.30, "#2a1d16", WOOD), (0, -w * 0.30, "#2a1d16", WOOD)], 28)
    for i in range(16):
        m = p.mark()
        p.box(0.15, w * 0.96, 0.09, "#453e52", mat=PLASTIC).turn(14, "Z").move(0, 0, r * 0.965)
        p.group(m).turn(i * 22.5, "Y")
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        p.sheet(circle(0.12, 9, math.cos(a) * r * 0.655, math.sin(a) * r * 0.655), "#6b4522", t=0, mat=WOOD).move(0, -w * 0.625, 0)
    p.band(circle(r * 0.42, 20), 0.03, RED, y=-w * 0.645)
    p.text("40", 0.36, RED, 0.0, "Shrikhand-Regular", 0.0, -w * 0.65, 0.22, res=1)
    return p


def kv_tractor():
    """A cotton-reel tractor, the kind that runs on a rubber band. The bonnet is a tin that had something fizzy in it. Drives to the left."""
    p = Piece(651)
    green = "#2f9f74"
    for y, d in ((1.95, 0.5), (0.36, 1.0)):
        p.sheet(rrect(3.7, 0.30, 0.10, -0.45, 1.04, n=2), shade(WOODY, d), t=0.16, mat=WOOD, bevel=0.04).move(0, y, 0)
    for x in (-1.9, 1.15):
        p.tube(0.10, 2.2, STEEL, 7, mat=TIN, axis="Y").move(x, 2.35, 0.66 if x < 0 else 1.30)
    p.box(0.26, 0.24, 0.50, STEEL, mat=TIN).move(-1.9, 0.46, 0.66)
    # the motor: a rubber band, wound up tight
    for q in (0, math.pi):
        p.wire([(-1.55 + 2.35 * i / 18, 0.24 + 0.085 * math.cos(q + i * 1.25), 0.92 + 0.085 * math.sin(q + i * 1.25)) for i in range(19)], 0.055, RED, PLASTIC, k=4)
    # bonnet
    can = [(-2.62, 0.50), (-2.60, 0.60), (-2.50, 0.62), (-2.44, 0.68), (-0.52, 0.68), (-0.46, 0.62), (-0.38, 0.60)]
    barrel(p, can, 1.10, 1.86, 22, 150, 390, cols=[SILVER, SILVER, SILVER, green, SILVER, SILVER])
    for x in (-2.22, -0.76):
        barrel(p, [(x - 0.05, 0.688), (x + 0.05, 0.688)], 1.10, 1.86, 22, 150, 390, color=PALE)
    m = p.mark()                                                      # its lid looks ahead: grille, with ring pull
    p.sheet(circle(0.56, 18), SILVER, t=0.05, mat=TIN, bevel=0.02)
    p.sheet(circle(0.40, 14), shade(SILVER, 0.7), t=0, mat=TIN).move(0, -0.01, 0)
    p.wire([(math.cos(math.tau * i / 10) * 0.15 - 0.05, -0.06, math.sin(math.tau * i / 10) * 0.12 - 0.08) for i in range(10)], 0.03, CHROME, TIN, True, 5)
    p.group(m).turn(-90, "Z").move(-2.60, 1.10, 1.86)
    skin = lambda x, z: 1.10 - math.sqrt(max(0.69 ** 2 - (z - 1.86) ** 2, 0.01))
    barrel(p, [(-2.06, 0.686), (-0.92, 0.686)], 1.10, 1.86, 12, 212, 318, color=PALE, mat=PAPER)
    wrapped(p, "green_dot", -1.49, 1.86, 0.50, skin, 6, on=PALE)
    # behind it: a cork for a tank, dashboard, floor
    p.sheet([(-0.42, 1.30), (0.62, 1.30), (0.62, 1.62), (-0.05, 1.70), (-0.22, 2.30), (-0.42, 2.34)], shade(green, 0.85), t=1.4, mat=TIN, bevel=0.06).move(0, 0.42, 0)
    p.printed("gauge", -0.24, 2.02, 0.30, 0.38, 0, green)
    p.stick((-0.24, 1.0, 2.10), (-0.02, 1.0, 2.62), 0.04, CHROME, 5, TIN)
    p.wire([(0.0 + 0.10 * math.cos(math.tau * i / 14), 1.0 + math.sin(math.tau * i / 14) * 0.32, 2.62 + 0.30 * math.cos(math.tau * i / 14) * 0.5) for i in range(14)], 0.045, DARK, PLASTIC, closed=True, k=5)
    # mudguard over the big reel, seat on a leaf of steel
    fender(p, 1.15, 1.30, 1.45, 6, 158, 0.80, green, 0.12, -0.34, TIN, True, 14)
    p.wire([(0.52, 1.1, 1.55), (0.98, 1.1, 1.78), (1.10, 1.1, 2.16)], 0.06, STEEL, TIN, k=5)
    # pipe, hook for the lantern, lamps
    pipe(p, [(-1.62, 2.40), (-1.62, 2.62), (-1.62, 3.62)], 0.10, "#8f98ad", y=1.0)
    p.sheet(rrect(0.40, 0.10, 0.04, -1.62, 2.86, n=1), RED, t=0.3, mat=TIN, bevel=0.03).move(0, 0.84, 0)
    p.wire([(-2.05, 0.55, 2.30), (-2.10, 0.50, 3.00), (-2.35, 0.40, 3.42), (-2.78, 0.30, 3.46), (HOOK[0], HOOK[1], HOOK[2] + 0.03)], 0.045, CHROME, TIN, k=5)
    headlamp(p, -2.72, 2.22, 0.22, -1, 0.42, long=8.0)
    headlamp(p, -2.72, 1.55, 0.22, -1, 0.42, long=0)
    p.sheet(rrect(0.36, 0.20, 0.05, -2.78, 0.98, n=1), CHROME, t=1.7, mat=TIN, bevel=0.03).move(0, 0.30, 0)
    taillamp(p, 2.36, 2.02, 0.12, 0.28, 0.10)
    p.stick((1.95, 0.3, 2.10), (2.36, 0.24, 2.14), 0.05, STEEL, 5, TIN)
    p.box(0.55, 0.5, 0.16, STEEL, mat=TIN, bottom=True).move(1.92, 1.15, 1.04)
    return p


def kv_flap():
    """The lid on the exhaust: chatters as long as the engine does. Joint at its hinge. how = wag."""
    p = Piece(657)
    p.sheet(rrect(0.36, 0.05, 0.02, -0.17, 0.0, n=1), "#c3cad8", t=0.26, mat=TIN, bevel=0.012).move(0, -0.13, 0)
    p.ball(0.045, RED, 6, 4, PLASTIC).move(0.02, -0.10, 0.03)
    return p


def kv_fly():
    """A button for a flywheel, with a match for a crank. how = spin."""
    p = Piece(658)
    p.sheet(circle(0.34, 18), "#f2c21e", t=0.10, mat=PLASTIC, bevel=0.03, holes=[circle(0.055, 6, x, z) for x in (-0.09, 0.09) for z in (-0.09, 0.09)]).move(0, -0.05, 0)
    p.band(circle(0.25, 18), 0.035, "#b8860f", y=-0.055)
    p.sheet(circle(0.16, 8), DARK, t=0, mat=PLASTIC).move(0, 0.02, 0)
    p.stick((0.0, 0.0, 0.0), (0.0, 0.34, 0.0), 0.07, STEEL, 6, TIN)
    p.stick((0.25, -0.04, 0.0), (0.25, -0.24, 0.0), 0.035, PALE, 5, WOOD)
    p.ball(0.06, RED, 7, 5, PLASTIC).move(0.25, -0.26, 0.0)
    return p


HOOK = (-2.98, 0.28, 3.24)


def kv_farmer():
    """Grows stars, on the sunny side. Joint in the seat."""
    p = Piece(652)
    p.tube(0.42, 0.14, RED, 12, mat=KNIT).move(0, 0, -0.10)
    p.tube(0.40, 0.72, "#3f63a6", 12, r2=0.34, mat=DENIM).move(0, 0, 0.0)
    for s in (-1, 1):
        p.wire([(s * 0.14, -0.36, 0.40), (s * 0.20, -0.32, 0.74)], 0.05, "#3f63a6", DENIM, k=4)
    m = p.mark()
    soft(p.ball(0.50, "#f6d0a6", 14, 9, PAPER, squash=0.94)).move(0, 0, 1.08)
    soft(p.ball(0.32, "#f6b89c", 11, 7, PLASTIC, squash=0.66)).move(-0.34, -0.10, 0.94)
    p.sheet(smooth([(-0.54, 0.95), (-0.12, 0.99), (-0.14, 0.93), (-0.50, 0.89)], 1), "#a3343c", t=0, mat=PAPER).move(0, -0.42, 0)
    eyes(p, -0.12, 1.26, 0.175, -0.40, "#3f8a4a", -1, 1.05, 13)
    h = p.mark()
    S.lathe(p, [(0.64, 0.0), (0.68, 0.04), (0.44, 0.10), (0.38, 0.42), (0.24, 0.52), (0.01, 0.54)], "#f0d080", CORK, 16, 160, 380, cols=["#c9a24e", "#f0d080", RED, "#f0d080", "#f0d080"])
    S.lathe(p, [(0.02, 0.01), (0.64, 0.0)], "#a8843c", CORK, 16)          # and it has an underside
    p.group(h).turn(24, "Y").turn(-16, "X").move(0.16, 0.06, 1.44)
    p.wire([(-0.60, -0.34, 1.05), (-0.36, -0.46, 1.07), (-0.10, -0.46, 1.00)], 0.06, "#b9b2c4", KNIT, k=5, r2=0.03)                 # moustache
    p.stick((-0.56, -0.36, 0.92), (-0.98, -0.44, 1.06), 0.022, "#c9a24e", 4, PAPER)                                  # chews on a star
    S.fstar(p, 0.15, -1.04, 1.10, -0.44, GOLD, FOIL, 0.2)
    p.group(m)
    for y in (-0.36, 0.36):
        p.wire([(-0.05, y, 0.62), (-0.40, y * 1.15, 0.50), (-0.74, y * 0.9, 0.66)], 0.10, "#c8472f", TARTAN, k=6)
        p.ball(0.12, PALE, 7, 5, KNIT).move(-0.78, y * 0.86, 0.68)
    return p


def kv_lantern():
    """A storm lantern. Hangs from whatever has a hook. how = hang."""
    p = Piece(653)
    p.wire([(-0.17, 0, -0.34), (-0.15, 0, -0.10), (0, 0, 0.0), (0.15, 0, -0.10), (0.17, 0, -0.34)], 0.022, CHROME, TIN, k=4)
    S.lathe(p, [(0.10, -0.86), (0.24, -0.84), (0.24, -0.74), (0.19, -0.71)], RED, TIN, 12, 160, 380)
    S.lathe(p, [(0.17, -0.71), (0.21, -0.58), (0.17, -0.42)], GOLD, NEON, 12, 160, 380)
    S.lathe(p, [(0.22, -0.42), (0.24, -0.38), (0.13, -0.28), (0.08, -0.20), (0.01, -0.18)], RED, TIN, 12, 160, 380)
    for a in (215, 270, 325):
        x, y = math.cos(math.radians(a)) * 0.225, math.sin(math.radians(a)) * 0.225
        p.stick((x, y, -0.74), (x, y, -0.40), 0.018, CHROME, 4, TIN)
    p.halo(0, -0.57, 1.25, GOLD, -0.3, 14, 0.75, STEADY)
    return p


def kv_trailer():
    """A plank on four reels, with a pencil for a drawbar."""
    p = Piece(654)
    floor_(p, -3.95, 4.05, 0.94, 0.42, 2.3, y=0.12)
    p.stick((-5.05, 1.2, 1.06), (-3.7, 1.2, 1.14), 0.12, GOLD, 6, WOOD)
    p.stick((-5.05, 1.2, 1.06), (-5.32, 1.2, 1.04), 0.12, "#e8c792", 6, WOOD, r2=0.03)
    for x in (-2.3, 2.3):
        leaf(p, x, 0.98, 1.2, y=0.30)
        p.tube(0.09, 2.2, STEEL, 7, mat=TIN, axis="Y").move(x, 2.35, 0.66)
    for x, w in ((-2.12, 0.34), (1.62, 0.34)):                        # saddles
        cut = [(1.25 + math.cos(math.radians(a)) * 1.10, 2.52 + math.sin(math.radians(a)) * 1.10) for a in range(200, 341, 20)]
        saddle(p, [(0.10, 1.34), (2.40, 1.34), (2.40, cut[-1][1])] + cut[::-1] + [(0.10, cut[0][1])], x, w, 0.06)
        p.sheet([(x - 0.42, 1.36), (x + 0.42, 1.36), (x + 0.20, 1.86), (x - 0.20, 1.86)], shade(WOODY, 0.85), t=0.10, mat=WOOD, bevel=0.03).move(0, 0.02, 0)
    p.printed("handle", -0.25, 1.62, 0.50, 0.04, 0, RED)
    p.sheet(rrect(2.40, 0.58, 0.06, -0.25, 1.33, n=1), RED, t=0.06, mat=TIN, bevel=0.02).move(0, 0.07, 0)
    p.box(0.9, 0.6, 0.48, "#2f86c8", mat=TIN, bottom=True).move(3.05, 0.62, 1.36)                                    # the toolbox, and a wedge
    p.wire([(2.80, 0.62, 1.84), (2.85, 0.62, 2.0), (3.25, 0.62, 2.0), (3.30, 0.62, 1.84)], 0.04, CHROME, TIN, k=4)
    for x in (-2.3, 2.3):
        fender(p, x, 0.66, 0.80, 12, 168, 0.55, RED, 0.08, -0.16, TIN)
    taillamp(p, 3.96, 1.06, 0.13, 0.34, 0.06)
    for i in range(5):
        p.decal(rect(0.16, 0.36, -3.80 + 0.16 * i, 0.97), (RED, WHITE)[i % 2], PAPER, y=0.09)
    underglow(p, -1.3, 1.3, "#ff8a2a", 0.62)
    return p


def kv_rocket():
    """Fizz, shaken, on its way to the launch tower. It lies in rubber straps and rocks. Joint under its middle."""
    p = Piece(655)
    zc, yc = 1.12, 0.0
    juice = "#f08a24"
    m0 = p.mark()
    body = [(-2.35, 0.98), (-2.2, 1.04), (-1.30, 1.04), (-1.22, 1.00), (-1.10, 1.04), (0.60, 1.04), (0.68, 1.00), (0.80, 1.04), (1.45, 1.03), (1.95, 0.86), (2.35, 0.56), (2.60, 0.40), (2.95, 0.38)]
    barrel(p, body, yc, zc, 18, 150, 390, color=juice)
    barrel(p, [(2.90, 0.38), (2.92, 0.50), (3.02, 0.50), (3.05, 0.42)], yc, zc, 14, 150, 390, color=RED)
    barrel(p, [(3.05, 0.42), (3.30, 0.56), (3.34, 0.55), (3.24, 0.02)], yc, zc, 20, 0, 360, cols=[CHROME, CHROME, "#4a4258"])
    barrel(p, [(-4.05, 0.02), (-4.00, 0.14), (-3.62, 0.42), (-3.05, 0.76), (-2.55, 0.99), (-2.30, 1.07), (-2.26, 1.07)], yc, zc, 16, 150, 390, cols=[RED, RED, "#f3ecdf", "#f3ecdf", "#f3ecdf", RED], mat=PAPER)
    skin = lambda x, z: yc - math.sqrt(max(1.05 ** 2 - (z - zc) ** 2, 0.01))
    wrapped(p, "fizz", -0.25, zc - 0.02, 1.66, skin, 8, on=MINT)
    for x, z, q in ((1.12, 1.30, 0.09), (1.32, 1.62, 0.06), (0.98, 1.72, 0.05), (1.50, 1.18, 0.05), (-1.68, 1.30, 0.08), (-1.85, 1.62, 0.05), (-1.55, 1.74, 0.06)):   # bubbles
        p.sheet(circle(q, 8, x, z), "#ffd08a", t=0, mat=PLASTIC).move(0, skin(x, z) - 0.02, 0)
    S.porthole(p, -2.86, 1.20, 0.25, WARM, yc - 0.80, RED, 14, 0.12)
    streak(p, [(-2.1, zc + 0.80), (-0.4, zc + 0.84), (1.3, zc + 0.80)], 0.13, skin(0, zc + 0.8) - 0.10, add=0.55)
    # fins: one up, one towards us
    fin = [(1.10, zc + 0.98), (2.15, zc + 0.72), (3.10, zc + 1.62), (3.02, zc + 2.02), (2.35, zc + 1.86)]
    p.sheet(fin, RED, t=0.10, mat=CARD, bevel=0.03, side_mat=PAPER).move(0, yc - 0.05, 0)
    p.decal([(1.75, zc + 1.08), (2.02, zc + 0.98), (2.86, zc + 1.78), (2.76, zc + 1.94)], "#f3ecdf", PAPER, y=yc - 0.065)
    near = [(1.20, -1.00, zc + 0.12), (2.30, -0.60, zc - 0.05), (3.16, -1.18, zc - 0.62), (3.08, -1.36, zc - 0.74), (2.36, -1.36, zc - 0.50)]
    S.face(p, near, (0, -0.6, 1), shade(RED, 1.1), CARD)
    S.face(p, [(q[0], q[1] + 0.04, q[2] - 0.05) for q in near], (0, 0.2, -1), shade(RED, 0.6), CARD)
    for x, c in ((-1.72, "#2f86c8"), (1.22, "#2f86c8")):               # the straps go down to the plank
        pts = [(x, yc + math.sin(math.radians(q)) * 1.09, zc - math.cos(math.radians(q)) * 1.09) for q in range(150, 291, 14)]
        p.wire(pts + [(x, pts[-1][1] + 0.02, zc - 1.20)], 0.06, c, PLASTIC, k=5)
        p.box(0.20, 0.10, 0.24, BRASS, mat=TIN, bottom=True).move(x, skin(x, zc - 0.35) - 0.06, zc - 0.48)
    p.stick((3.30, yc, zc), (3.62, yc, zc - 0.02), 0.05, "#3a3346", 5, PLASTIC)                                        # the fuse, not lit, everybody hopes
    p.wire([(3.60, yc, zc - 0.02), (3.78, yc, zc + 0.06), (3.90, yc, zc + 0.24), (3.84, yc, zc + 0.40)], 0.035, PALE, KNIT, k=4)
    p.group(m0).turn(6, "Y")                                          # nose a little up
    return p


def kv_flag():
    """Red rag for a long load. how = hang."""
    p = Piece(656)
    pts = [(0.0, 0.0), (0.06, -0.30), (-0.03, -0.62), (0.05, -0.90)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        wa, wb = 0.16 - za * 0.14, 0.16 - zb * 0.14
        S.face(p, [(xb - wb, 0.02, zb), (xb + wb, -0.03, zb), (xa + wa, -0.02, za), (xa - wa, 0.02, za)], (0, -1, 0), "#e0382c", KNIT)
    p.box(0.10, 0.08, 0.08, CREAM, mat=KNIT, bottom=True).move(0, 0, -0.03)
    return p


# --- the pink elephant ---------------------------------------------------------------------------------------------------------------------------
def hose(p, pts, r0, r1, cols, k=9, mat=PLASTIC):
    """A ribbed hose along 3D points, thick and thin by turns."""
    before = p._begin()
    P = [Vector(q) for q in pts]
    n = len(P)
    rows, ref = [], None
    for i, q in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        ref = ref or Vector((0, -1, 0))
        a = d.cross(ref).normalized()
        b = a.cross(d).normalized()
        ref = b
        r = (r0 + (r1 - r0) * i / (n - 1)) * (1.0 if i % 2 else 0.80)
        rows.append([p.bm.verts.new(q + (a * math.cos(math.tau * j / k) + b * math.sin(math.tau * j / k)) * r) for j in range(k)])
    fs = [[], []]
    for i in range(n - 1):
        mid = (P[i] + P[i + 1]) / 2
        for j in range(k):
            f = p.bm.faces.new((rows[i][j], rows[i][(j + 1) % k], rows[i + 1][(j + 1) % k], rows[i + 1][j]))
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - mid) < 0:
                f.normal_flip()
            fs[i % 2].append(f)
    for q, c in zip(fs, cols):
        p._paint(q, c, mat)
    return p._end(before)


def kv_w_brush():
    """Four round brushes on one axle, a little out of step. r = 0.56, 1.10 wide."""
    p = Piece(660)
    r = 0.56
    turned(p, [(0.20, 0.58), (0.20, -0.48, SILVER, TIN), (0.13, -0.52, RED, PLASTIC), (0, -0.52, RED, PLASTIC)], 10)
    for i, c in enumerate(("#ffd45a", "#f3ead6", "#ffd45a", "#f3ead6")):
        o = [(math.cos(math.tau * (j + 0.33 * i) / 26) * (r if j % 2 else r * 0.80), math.sin(math.tau * (j + 0.33 * i) / 26) * (r if j % 2 else r * 0.80)) for j in range(26)]
        p.sheet(o, c, t=0.20, mat=PLASTIC, bevel=0.0).move(0, -0.42 + 0.27 * i, 0)
    return p


TRUNK = 2.36                                                          # from the axle of the brush up to its face


def kv_sweeper():
    """A pink elephant that comes out at night and eats the stars that have fallen down: hose for a trunk, dustpans for ears, plug for a tail.
    Drives to the left."""
    p = Piece(661)
    pk = PINK_
    zc, yc = 2.72, 1.42
    floor_(p, -2.70, 3.05, 0.74, 0.40, 2.3, y=0.28)
    skin_ = [(-2.92, 0.52), (-2.80, 0.80), (-2.52, 1.08), (-2.05, 1.30), (-1.40, 1.42), (-0.78, 1.46)]
    back = [(-0.52, 1.48), (0.50, 1.52), (1.50, 1.46), (2.20, 1.28), (2.70, 0.98), (2.98, 0.62), (3.06, 0.40)]
    barrel(p, skin_, yc, zc, 26, 150, 390, color=pk)
    barrel(p, back[:3], yc, zc, 26, 150, 390, color=pk)
    barrel(p, back[2:] + [(3.10, 0.02)], yc, zc, 39, 150, 510, color=pk)
    barrel(p, [(-0.80, 1.44), (-0.78, 1.55), (-0.72, 1.58), (-0.58, 1.58), (-0.52, 1.55), (-0.50, 1.46)], yc, zc, 26, 150, 390, color=CHROME, mat=TIN)
    front = lambda x, z: yc - math.sqrt(max(along(skin_ + back, x) ** 2 - (z - zc) ** 2, 0.01))
    # face: a chrome ring where the trunk is plugged in, one eye, a brow, a tusk that is a lamp
    m = p.mark()
    lying(p, [(0.0, 0.0), (0.40, 0.0, CHROME, TIN), (0.46, 0.08, CHROME, TIN), (0.46, 0.26, CHROME, TIN), (0.36, 0.34, shade(CHROME, 0.7), TIN), (0.0, 0.34, DARK, PLASTIC)], 16, -1, -2.78, yc - 0.1, 2.56)
    p.group(m)
    p.eye(-2.02, 3.20, 0.27, front(-2.02, 3.20) - 0.10, "#7a4bd0", n=16)
    p.wire([(-2.34, front(-2.34, 3.50) - 0.10, 3.50), (-2.05, front(-2.05, 3.62) - 0.12, 3.64), (-1.76, front(-1.76, 3.58) - 0.10, 3.60)], 0.055, shade(pk, 0.62), KNIT, k=5)
    for q in ((-1.62, 2.86), (-1.48, 2.74), (-1.66, 2.66)):           # freckles
        p.sheet(circle(0.055, 7, *q), shade(pk, 0.72), t=0, mat=PAPER).move(0, front(*q) - 0.02, 0)
    p.wire([(-2.34, 0.36, 2.10), (-2.56, 0.20, 1.98), (-2.80, 0.10, 1.96), (-3.02, 0.04, 2.04), (-3.18, 0.02, 2.20), (-3.25, 0.02, 2.40)], 0.115, "#fff1d6", NEON, k=8, r2=0.025)
    p.halo(-2.95, 2.12, 0.75, "#fff1d6", 0.0, 12, 0.5, STEADY)
    p.stick((-1.14, 0.62, 3.72), (-1.14, -0.24, 3.80), 0.07, CHROME, 6, TIN)      # what the ear hangs on
    # skirt, a sticker, vents
    p.sheet([(-1.36, 1.14), (1.22, 1.14), (1.22, 1.62), (-1.36, 1.62)], shade(pk, 0.80), t=0.10, mat=TIN, bevel=0.04).move(0, -0.02, 0)
    m = p.mark()
    p.sheet(rrect(1.52, 0.86, 0.10, 0, -0.43, n=2), "#fbf3df", t=0.03, mat=PAPER, bevel=0.0)
    p.text("I BRAKE", 0.46, "#b8325a", 0.0, "BarlowCondensed-Bold", 0, -0.015, 0.05, res=1)
    p.text("FOR STARS", 0.46, "#b8325a", 0.0, "BarlowCondensed-Bold", 0, -0.015, -0.34, res=1)
    p.group(m).turn(5, "Y").move(0.92, front(1.0, 2.56) - 0.09, 2.56)
    p.sheet(rect(5.75, 0.22, 0.18, 0.95), GOLD, t=0.0, mat=STRIPE, scale=2.0).move(0, 0.255, 0)
    for i in range(4):
        z = 2.30 + i * 0.22
        p.wire([(2.18, front(2.18, z) - 0.015, z), (2.62, front(2.62, z) - 0.015, z)], 0.045, shade(pk, 0.45), PLASTIC, k=4)
    # on its back: the keeper's basket, and the jar with what has been picked up
    b = [(-0.36, 3.92), (1.02, 3.92), (1.14, 4.62), (-0.48, 4.62)]
    p.sheet(b, "#d9a55a", t=1.3, mat=KNIT, bevel=0.06, holes=()).move(0, 0.78, 0)
    p.sheet([(-0.54, 4.56), (1.20, 4.56), (1.20, 4.70), (-0.54, 4.70)], "#c58d42", t=1.45, mat=WOOD, bevel=0.04).move(0, 0.72, 0)
    rug = [(x, along(back, x) + 0.04) for x in (-0.40, 0.0, 0.5, 1.0, 1.30)]                                             # a blanket, with a fringe
    barrel(p, rug, yc, zc, 7, 176, 246, color="#3558b8", mat=KNIT)
    barrel(p, rug, yc, zc, 1, 246, 252, color=GOLD, mat=KNIT)
    for i in range(9):
        x = -0.34 + i * 0.20
        q = along(back, x) + 0.05
        a0, a1 = math.radians(251), math.radians(259)
        p.poly([(x - 0.07, yc + math.sin(a1) * q, zc - math.cos(a1) * q), (x + 0.07, yc + math.sin(a0) * q, zc - math.cos(a0) * q), (x - 0.07, yc + math.sin(a0) * q, zc - math.cos(a0) * q)], GOLD, KNIT)
    p.wire([(-0.42, 0.95, 4.92), (-1.30, 0.80, 4.42), (-2.10, 0.62, 4.06), (-2.62, 0.72, 3.40)], 0.03, RED, KNIT, k=4)       # reins
    jx, jz, jr = 1.98, 3.84, 0.72
    S.lathe(p, [(jr + 0.08, 0.0), (jr + 0.10, 0.05), (jr + 0.10, 0.24), (jr + 0.02, 0.28)], CHROME, TIN, 18, 160, 380).move(jx, 1.42, jz)
    jar = [(jx - jr, jz + 0.22), (jx + jr, jz + 0.22), (jx + jr + 0.02, jz + 1.25), (jx + jr - 0.12, jz + 1.52), (jx + jr - 0.20, jz + 1.62), (jx - jr + 0.20, jz + 1.62), (jx - jr + 0.12, jz + 1.52), (jx - jr - 0.02, jz + 1.25)]
    S.lid(p, jr + 0.05, jz + 0.265, "#8d86a8", TIN, 18, jx, 1.42)
    film(p, jar, 0.72, "#ffd98a", 0.14)
    rim(p, jar, 0.13, 0.69, add=0.62)
    streak(p, [(jx - 0.50, jz + 0.42), (jx - 0.54, jz + 0.85), (jx - 0.46, jz + 1.24)], 0.13, 0.67, add=0.6)
    S.lathe(p, [(0.56, 1.60), (0.62, 1.62), (0.62, 1.82), (0.54, 1.88), (0.01, 1.90)], RED, TIN, 18, 160, 380, cols=[RED, "#f0b2ac", RED, RED]).move(jx, 1.42, jz)
    p.halo(jx, jz + 0.85, 1.5, GOLD, 0.62, 14, 0.42, STEADY)
    # feet: mudguards with toenails
    for x in (-1.60, 2.05):
        fender(p, x, 0.92, 1.08, 4, 176, 0.64, pk, 0.13, -0.26)
        for a in (138, 156, 174):
            q = math.radians(a)
            p.sheet(circle(0.14, 9, x + math.cos(q) * 1.15, 0.92 + math.sin(q) * 1.15), "#fbeedd", t=0.05, mat=PLASTIC, bevel=0.02).move(0, -0.36, 0)
    taillamp(p, 3.12, 1.32, 0.14, 0.42, 0.10)
    p.box(0.10, 0.2, 0.7, DARK, mat=TIN).move(3.10, 0.30, 1.0)
    bumper(p, 3.26, 0.94, 2.2, 0.13, s=1)
    underglow(p, -0.45, 0.95, PINK, 0.52)
    return p


def kv_trunk():
    """Two and a half metres of hose. Foot on the axle of the brush, top at the face. how = coil."""
    p = Piece(662)
    L = TRUNK
    ctl = [(0.0, 0.10), (-0.10, 0.50), (-0.34, 1.00), (-0.62, 1.50), (-0.70, 1.92), (-0.52, 2.24), (-0.20, 2.38), (0.02, L - 0.02)]
    n = 21
    pts = []
    for i in range(n):
        u = i / (n - 1) * (len(ctl) - 1)
        k = min(int(u), len(ctl) - 2)
        a, b, c, d = ctl[max(k - 1, 0)], ctl[k], ctl[k + 1], ctl[min(k + 2, len(ctl) - 1)]
        t = u - k
        x, z = (0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1))
        pts.append((x, 0, z))
    return hose(p, pts, 0.25, 0.37, (PINK_, shade(PINK_, 0.80)), 9)


def smooth_open(pts, times=1):
    """Chaikin for a line that has two ends."""
    for _ in range(times):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        pts = out + [pts[-1]]
    return pts


def kv_nozzle():
    """The floor head: keeps to the road, whatever the elephant does. Joint at the axle of the brush. how = rod, rr = 0."""
    p = Piece(663)
    top = smooth_open([(0.80, -0.26), (0.80, 0.16), (0.46, 0.64), (-0.10, 0.80), (-0.60, 0.66), (-0.92, 0.22), (-0.98, -0.16)])
    p.sheet(_tidy(top + arc(0.66, 172, 8, 12, 0, 0.0)), MINT, t=0.12, mat=PLASTIC, bevel=0.05).move(0, -0.42, 0)
    for (xa, za), (xb, zb) in zip(top, top[1:]):
        for k, c in ((1.0, 0.9), (0.95, 0.5)):                          # from outside and from inside
            out = (zb - za, 0, xa - xb) if k == 1.0 else (za - zb, 0, xb - xa)
            S.face(p, [(xa * k, -0.36, za * k), (xb * k, -0.36, zb * k), (xb * k, 2.10, zb * k), (xa * k, 2.10, za * k)], out, shade(MINT, c), PLASTIC)
    p.wire([(x, -0.44, z) for x, z in top], 0.055, "#f3ead6", PLASTIC, k=5)
    p.wire([(q[0], -0.44, q[1]) for q in arc(0.66, 8, 172, 10)], 0.045, shade(MINT, 0.6), PLASTIC, k=4)
    S.lathe(p, [(0.34, 0.0), (0.38, 0.05), (0.38, 0.20), (0.30, 0.24)], CHROME, TIN, 14, 160, 380).move(0.0, 0.85, 0.70)
    headlamp(p, -0.86, 0.12, 0.20, -1, -0.24, long=9.0, power=0.5)
    for i, (x, z) in enumerate(((-1.12, -0.36), (-1.30, -0.46), (-1.02, -0.48))):       # on the menu
        S.fstar(p, 0.10 + 0.03 * i, x, z, -0.3 - 0.1 * i, GOLD, FOIL, 0.2, a0=90 + 25 * i)
    return p


def kv_ear():
    """A dustpan. It hears very well. Joint at the handle. how = whip, dir = 270."""
    p = Piece(664)
    c = MINT
    p.sheet(rrect(0.24, 0.66, 0.10, 0.04, -0.50, n=2), c, t=0.10, mat=PLASTIC, bevel=0.04).move(0, -0.02, 0)
    p.sheet(circle(0.05, 7, 0.04, 0.02), DARK, t=0, mat=PAPER).move(0, -0.03, 0)
    pan = smooth([(-0.30, -0.46), (0.40, -0.46), (0.98, -1.10), (0.86, -1.86), (-0.52, -1.92), (-0.66, -1.10)], 1)
    p.sheet(pan, c, t=0.10, mat=PLASTIC, bevel=0.05).move(0, -0.06, 0)
    p.sheet(offset(pan, -0.13), shade(c, 0.72), t=0, mat=PLASTIC).move(0, -0.075, 0)
    for i in range(5):
        x = -0.36 + 0.24 * i
        p.box(0.06, 0.05, 0.90, shade(c, 1.15), mat=PLASTIC, bottom=True).move(x + 0.02, -0.09, -1.76 + 0.06 * abs(i - 2))
    p.wire([(-0.66, -0.12, -1.06), (-0.56, -0.12, -1.90), (0.90, -0.12, -1.84), (1.02, -0.12, -1.06)], 0.05, shade(c, 1.12), PLASTIC, k=5)
    return p


def kv_tail():
    """Flex and plug. how = hang."""
    p = Piece(665)
    p.wire([(-0.10, 0, 0.02), (0.14, 0, 0.0), (0.24, 0, -0.18), (0.14, 0, -0.62), (0.06, 0, -1.02)], 0.055, "#3a3346", PLASTIC, k=5)
    m = p.mark()
    S.lathe(p, [(0.05, 0.0), (0.09, -0.02), (0.17, -0.20), (0.18, -0.36), (0.01, -0.37)][::-1], "#f3ead6", PLASTIC, 10, 160, 380)
    for x in (-0.08, 0.08):
        p.box(0.045, 0.045, 0.20, BRASS, mat=TIN, bottom=True).move(x, -0.02, -0.55)
    p.group(m).turn(-8, "Y").move(0.06, 0, -1.00)
    return p


def kv_keeper():
    """Sits on top and points. Joint at the neck, in the basket."""
    p = Piece(666)
    p.tube(0.36, 0.55, "#5f86d8", 12, r2=0.30, mat=KNIT).move(0, 0, -0.45)
    p.wire([(-0.30, -0.20, -0.02), (-0.62, -0.30, 0.02), (-0.84, -0.26, 0.24)], 0.08, "#5f86d8", KNIT, k=5)
    p.ball(0.10, PALE, 7, 5, KNIT).move(-0.86, -0.26, 0.28)
    r, h = 0.50, 1.06
    spun(p, [(0, 0.06), (r * 0.98, 0.06, shade(WOODY, 0.7), WOOD), (r, 0.20, WOODY, WOOD), (r * 0.80, 0.22, shade(WOODY, 1.2), WOOD), (r * 0.88, h * 0.5, "#ffb648", PAPER), (r * 0.80, h - 0.10, "#ffb648", PAPER), (r, h - 0.08, shade(WOODY, 0.8), WOOD), (r * 0.98, h + 0.06, WOODY, WOOD), (0, h + 0.06, shade(WOODY, 1.2), WOOD)], 16)
    eyes(p, -0.05, h * 0.56, 0.19, -r * 0.84, "#2f7bff", -1, 1.10, 12)
    p.wire([(-0.24, -r * 0.92, h * 0.34), (-0.08, -r * 0.97, h * 0.30), (0.10, -r * 0.92, h * 0.35)], 0.024, "#8a4a20", PLASTIC, k=4)
    m = p.mark()                                                      # night cap
    S.lathe(p, [(0.40, 0.0), (0.43, 0.04), (0.43, 0.14), (0.38, 0.16)], GOLD, KNIT, 12, 160, 380)
    hose(p, [(0.0, 0, 0.12), (0.03, 0, 0.30), (0.10, 0, 0.46), (0.26, 0, 0.58), (0.44, 0, 0.52), (0.56, 0, 0.36)], 0.38, 0.09, ("#3558b8", "#8fb4ec"), 8, KNIT)
    S.fstar(p, 0.13, 0.58, 0.24, -0.05, GOLD, FOIL, 0.25)
    p.group(m).size(1.12).turn(8, "Y").move(0.05, 0, h + 0.03)
    return p


def kv_star():
    """Fallen, but still warm. how = bob."""
    p = Piece(667)
    S.fstar(p, 0.30, 0, 0, 0, "#ffd45a", FOIL, 0.28)
    p.sheet(star(0.17, 0.08, 5), "#ffe9a8", t=0, mat=NEON).move(0, -0.09, 0)
    p.halo(0, 0, 0.62, GOLD, -0.12, 10, 0.6, STEADY)
    return p


# --- the torch -----------------------------------------------------------------------------------------------------------------------------------
def kv_torch():
    """Somebody has to light the lamps, and somebody has to light the way: a torch on wheels, a ladder, a candle. Drives to the left."""
    p = Piece(670)
    zc, yc, R = 2.62, 1.34, 1.04
    body, dark_ = DEEP, shade(DEEP, 0.62)
    floor_(p, -4.05, 4.45, 0.66, 0.40, 2.2, y=0.30)
    for x in (-2.95, 2.95):
        leaf(p, x, 0.72)
    for x in (-1.45, 0.05, 3.62):                                     # what it lies in
        p.sheet([(x - 0.30, 1.04), (x + 0.30, 1.04), (x + 0.20, 1.78), (x - 0.20, 1.78)], WOODY, t=0.2, mat=WOOD, bevel=0.05).move(0, 0.34, 0)
    # the head: gold rim, steel bell, glass
    barrel(p, [(-4.62, 1.50), (-4.66, 1.62), (-4.60, 1.70), (-4.22, 1.70), (-4.16, 1.56)], yc - 0.05, zc + 0.05, 42, 150, 510, color=GOLD, mat=TIN)
    barrel(p, [(-4.18, 1.60), (-3.70, 1.52), (-3.20, 1.26), (-2.86, 1.10), (-2.80, 1.10)], yc, zc + 0.02, 28, 150, 390, color="#c3cad8", mat=TIN)
    for x in (-3.98, -3.72, -3.46):                                   # cooling ribs
        q = along([(-4.18, 1.60), (-3.70, 1.52), (-3.20, 1.26)], x) + 0.035
        barrel(p, [(x - 0.05, q), (x + 0.05, q - 0.03)], yc, zc + 0.02, 28, 150, 390, color="#8f98ad", mat=TIN)
    m = p.mark()
    turned(p, [(1.52, 0.0), (1.30, -0.05, "#fff0c0", NEON), (0.5, -0.10, "#fff7de", NEON), (0, -0.11, "#ffffff", NEON)], 24)
    p.group(m).turn(-90, "Z").move(-4.58, yc, zc + 0.05)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (STEADY, 0.5)
    beam(p, -4.75, zc + 0.05, 14.0, 1.45, 3.9, "#ffe9b0", -1, yc - 0.3, 0.50, 1.6)
    p.halo(-4.8, zc + 0.05, 2.7, "#ffe2a0", yc - 1.5, 18, 0.55, STEADY)
    # the barrel: whole in front, open over the batteries
    x0, x1, x2, x3 = -2.84, 0.42, 3.54, 4.16
    barrel(p, [(x0, R), (x1, R)], yc, zc, 28, 150, 390, color=body)
    barrel(p, [(x1, R), (x2, R)], yc, zc, 8, 150, 232, color=body)
    barrel(p, [(x1, R), (x2, R)], yc, zc, 8, 312, 390, color=body)
    barrel(p, [(x2, R), (x3, R)], yc, zc, 28, 150, 390, color=body)
    zt, zb = zc - math.cos(math.radians(232)) * R, zc - math.cos(math.radians(312)) * R
    ye = yc + math.sin(math.radians(232)) * R
    p.sheet(rect(x2 - x1 + 0.1, zt - zb + 0.5, (x1 + x2) / 2, zb - 0.25), "#171226", t=0, mat=PAPER).move(0, yc + 0.35, 0)
    fr = rrect(x2 - x1 + 0.22, zt - zb + 0.20, 0.10, (x1 + x2) / 2, zb - 0.10, n=2)
    p.sheet(fr, GOLD, t=0.10, mat=TIN, bevel=0.03, holes=[rrect(x2 - x1 - 0.06, zt - zb - 0.10, 0.06, (x1 + x2) / 2, zb + 0.05, n=1)]).move(0, ye - 0.12, 0)
    rivets(p, [(x1 + 0.0, zb), (x2 - 0.0, zb), (x1 + 0.0, zt), (x2 - 0.0, zt)], ye - 0.13, 0.05)
    m = p.mark()                                                      # its lid hangs open
    p.sheet(rrect(x2 - x1 - 0.1, 0.62, 0.08, 0, -0.62, n=2), dark_, t=0.07, mat=PLASTIC, bevel=0.02)
    p.text("1.5 WISHES", 0.38, "#ffd98a", 0.0, "BarlowCondensed-Bold", -0.80, -0.02, -0.44, res=1)
    p.group(m).turn(-14, "X").move((x1 + x2) / 2, ye - 0.12, zb - 0.06)
    # end: a gold cap with a loop, a switch, rings to grip
    barrel(p, [(x3 - 0.02, R + 0.02), (x3, R + 0.10), (x3 + 0.52, R + 0.10)], yc, zc, 26, 150, 390, color=GOLD, mat=TIN)
    barrel(p, [(x3 + 0.52, R + 0.10), (x3 + 0.58, R - 0.02), (x3 + 0.60, 0.01)], yc, zc, 39, 150, 510, color=GOLD, mat=TIN)
    for x in (-2.52, -2.36, -2.20):
        hoop(p, x, R + 0.02, yc, zc, 0.045, GOLD, 150, 390, 16, TIN, 5)
    front = yc - R
    p.text("LAMPLIGHTER", 0.385, "#ffe2a4", 0.0, "Shrikhand-Regular", -0.93, front - 0.02, zc - 0.12, res=1)
    p.sheet(rrect(1.0, 0.24, 0.10, 1.05, zc + R - 0.06, n=3), dark_, t=0.5, mat=PLASTIC, bevel=0.04).move(0, yc - 0.28, 0)
    p.box(0.42, 0.40, 0.26, RED, mat=PLASTIC).move(0.80, yc - 0.05, zc + R + 0.14)
    # the seat of the candle: a hole in the top, a rim, a small screen
    lying(p, [(0.0, -0.10), (0.62, -0.10, "#1a1428", PAPER), (0.66, 0.0, GOLD, TIN), (0.72, 0.0, GOLD, TIN), (0.72, -0.16, GOLD, TIN)], 18, 1, 0, 0, 0)
    p.turn(-90, "Y").size(1.0, 0.95, 1.0).move(-1.42, yc, zc + R + 0.06)
    S.lid(p, 0.72, zc + R + 0.060, GOLD, TIN, 18, -1.42, yc)
    S.lid(p, 0.63, zc + R + 0.066, "#1a1428", PAPER, 18, -1.42, yc)
    p.wire([(-2.02, yc - 0.42, zc + R - 0.02), (-2.24, yc - 0.40, zc + R + 0.52), (-2.24, yc + 0.40, zc + R + 0.52)], 0.04, CHROME, TIN, k=5)
    light(p, [[((-2.00, yc - 0.42, zc + R), 0), ((-1.92, yc - 0.42, zc + R), 0), ((-2.14, yc - 0.40, zc + R + 0.50), 0), ((-2.22, yc - 0.40, zc + R + 0.50), 0)]], "#dff2ff", 0.4)
    # two posts for the ladder, a crane for the lantern
    for x, h in ((REST[0], REST[2]), (-0.42, REST[2] + 0.20)):
        p.stick((x, REST[1] + 0.10, zc + R - 0.25), (x, REST[1] + 0.10, h), 0.07, GOLD, 6, TIN)
    p.wire([(3.86, 0.9, zc + R - 0.1), (3.92, 0.85, 4.40), (4.10, 0.75, 4.92), (4.52, 0.60, 5.10), (HANG[0], HANG[1], HANG[2] + 0.03)], 0.055, GOLD, TIN, k=6)
    fender(p, -2.95, 0.92, 1.08, 4, 176, 0.66, GOLD, 0.11, -0.26)
    fender(p, 2.95, 0.92, 1.08, 4, 176, 0.66, GOLD, 0.11, -0.26)
    p.sheet(rrect(3.3, 0.16, 0.05, 0.0, 0.86, n=1), PALE, t=0.4, mat=WOOD, bevel=0.03).move(0, -0.10, 0)
    taillamp(p, 4.52, 1.20, 0.15, 0.44, 0.06)
    bumper(p, 4.66, 0.90, 2.3, 0.14, s=1)
    bumper(p, -4.30, 0.90, 2.3, 0.14, s=-1)
    underglow(p, -1.5, 1.5, GOLD, 0.46)
    return p


REST = (2.10, 1.62, 4.10)                                             # where the ladder turns
HANG = (4.86, 0.52, 4.92)


def kv_ladder():
    """Seven metres of ladder, held at one end. how = whip, dir = 180."""
    p = Piece(671)
    c, l, w = "#ecdfc4", 7.3, 0.62
    a = math.radians(6)
    d, n = Vector((-math.cos(a), math.sin(a))), Vector((math.sin(a), math.cos(a)))
    at = lambda u, v: (d.x * u + n.x * v, d.y * u + n.y * v)
    for i in range(15):
        u = 0.10 + i * 0.49
        S.bar(p, at(u, 0.0), at(u, w), 0.085, 0.09, "#d9a04a", WOOD, y=0.02)
    for v in (0.0, w):
        S.bar(p, at(-0.55, v), at(l, v), 0.15, 0.16, c, WOOD, ends=True)
    for v in (0.0, w):                                                # hooks, and a rag so that nobody walks into it
        p.wire([at(l - 0.05, v), at(l + 0.24, v + 0.02), at(l + 0.30, v - 0.14), at(l + 0.14, v - 0.22)], 0.045, RED, PLASTIC, k=5)
    e = at(l + 0.05, 0.02)
    p.sheet([(e[0] - 0.06, e[1]), (e[0] - 0.14, e[1] - 0.55), (e[0] + 0.03, e[1] - 0.44), (e[0] + 0.18, e[1] - 0.60), (e[0] + 0.14, e[1])], RED, t=0, mat=KNIT).move(0, -0.10, 0)
    return p


def kv_candle():
    """The lamplighter's nephew. Drives carefully, because of the draught. Joint in the seat."""
    p = Piece(672)
    wax = "#f4ead2"
    m = p.mark()
    S.lathe(p, [(0.40, -0.20), (0.42, 0.0), (0.40, 0.92), (0.43, 1.06), (0.36, 1.12), (0.22, 1.05), (0.01, 1.04)], wax, PLASTIC, 16, 150, 390)
    p.group(m)
    for a, h in ((205, 0.42), (238, 0.24), (300, 0.36), (335, 0.20)):   # drips
        x, y = math.cos(math.radians(a)) * 0.415, math.sin(math.radians(a)) * 0.415
        p.wire([(x, y, 1.02), (x * 1.02, y * 1.02, 1.02 - h * 0.6), (x * 1.02, y * 1.02, 1.02 - h)], 0.055, shade(wax, 1.02), PLASTIC, k=5, r2=0.075)
    p.tube(0.45, 0.17, RED, 14, mat=KNIT).move(0, 0, -0.02)
    eyes(p, -0.08, 0.62, 0.17, -0.37, "#2f7bff", -1, 1.12, 13)
    p.wire([(-0.26, -0.40, 0.32), (-0.12, -0.44, 0.27), (0.04, -0.42, 0.31)], 0.028, "#8a3f35", PLASTIC, k=4)
    p.stick((0, 0, 1.0), (0.02, 0, 1.24), 0.03, "#2a2020", 5, PLASTIC)
    for q, c, y in ((1.0, "#ff8a1f", 0.0), (0.62, "#ffd75a", -0.05)):   # the flame leans back: there is a draught
        o = smooth([(-0.02, 1.14), (0.19 * q, 1.24), (0.24 * q, 1.24 + 0.22 * q), (0.34 * q, 1.24 + 0.62 * q), (0.06 * q, 1.24 + 0.42 * q), (-0.12 * q, 1.24 + 0.20 * q)], 2)
        p.sheet(o, c, t=0, mat=NEON).move(0, y, 0)
    for f in p.bm.faces:
        if f[p.edge] == 2:
            for l in f.loops:
                if abs(l[p.aux].uv.x) < 1e-6 and round(l[p.col][3] * 32) == NEON:
                    l[p.aux].uv = (STEADY, 0.5)
    p.halo(0.08, 1.46, 1.35, "#ffb54a", -0.2, 16, 0.85, STEADY)
    for y in (-0.36, 0.36):
        p.wire([(-0.30, y * 0.9, 0.34), (-0.52, y, 0.20), (-0.66, y * 0.8, 0.30)], 0.06, shade(wax, 0.92), PLASTIC, k=5)
    return p


def kv_moth():
    """Paper, and quite in love with the lamp. Goes round it, 0.95 m from the joint. how = spin."""
    p = Piece(674)
    x, z = 0.0, 0.95
    for s in (-1, 1):
        S.face(p, [(x, 0.0, z - 0.02), (x + s * 0.24, -0.07, z + 0.17), (x + s * 0.27, -0.08, z + 0.02), (x + s * 0.05, 0.0, z - 0.06)], (0, -1, 0), "#fff3d6", PAPER)
        S.face(p, [(x, 0.0, z - 0.05), (x + s * 0.18, -0.05, z - 0.02), (x + s * 0.13, -0.05, z - 0.19)], (0, -1, 0), "#f0b978", PAPER)
    p.stick((x, -0.02, z - 0.13), (x, -0.02, z + 0.11), 0.028, "#7a4a2a", 5, KNIT)
    p.halo(x, z, 0.30, WARM, -0.12, 8, 0.4, STEADY)
    return p


def kv_battery():
    """One of two. They sit loosely. how = bob."""
    p = Piece(673)
    barrel(p, [(-0.76, 0.12), (-0.74, 0.17), (-0.66, 0.17), (-0.65, 0.54), (-0.62, 0.57), (-0.18, 0.57), (-0.17, 0.575), (0.68, 0.575), (0.70, 0.52)], 0, 0, 16, 170, 380,
           cols=["#e8d6a0", "#e8d6a0", GOLD, GOLD, "#c98a3a", "#c98a3a", "#2b2736", "#8f98ad"], mat=TIN)
    p.text("+", 0.62, "#5a2f14", 0.0, "BarlowCondensed-Bold", -0.40, -0.60, -0.24, res=1)
    p.sheet(rect(0.62, 0.34, 0.28, -0.17), "#e23b2e", t=0, mat=PAPER).move(0, -0.60, 0)
    p.text("DAWN", 0.32, PALE, 0.0, "BarlowCondensed-Bold", 0.28, -0.615, -0.11, res=1)
    return p


# --- overhead ---------------------------------------------------------------------------------------------------------------------------------------
def kv_sat():
    """Soup of the night, number nine, in orbit since the tin was opened. It has a plug and looks for a socket. Its middle is the joint."""
    p = Piece(680)
    r, h = 0.98, 2.30
    S.lathe(p, [(0.86, -h / 2 - 0.02), (r + 0.05, -h / 2), (r + 0.05, -h / 2 + 0.12), (r, -h / 2 + 0.15), (r, h / 2 - 0.15), (r + 0.05, h / 2 - 0.12), (r + 0.05, h / 2 + 0.02), (r - 0.04, h / 2 + 0.03), (r - 0.08, h / 2 - 0.30)],
            RED, TIN, 24, 150, 390, cols=[SILVER, SILVER, SILVER, RED, SILVER, SILVER, SILVER, shade(SILVER, 0.5)]).move(0, 0, 0)
    S.lid(p, r - 0.06, h / 2 - 0.22, "#c8402c", PLASTIC, 18)
    wrapped(p, "soup", 0.0, 0.0, 1.92, lambda x, z: -math.sqrt(max((r + 0.01) ** 2 - x * x, 0.01)), 8, across=True, on=RED)
    # the lid, bent up, makes a very good dish
    m = p.mark()
    S.lathe(p, [(0.02, 0.0), (0.45, 0.02), (0.50, 0.07), (0.92, 0.09), (0.97, 0.05)], "#dbe1ec", TIN, 22, flip=False)
    S.lathe(p, [(0.02, -0.02), (0.95, 0.03)], "#7f879c", TIN, 22, flip=True)
    for i in range(3):
        a = math.tau * (i / 3 + 0.25)
        p.stick((math.cos(a) * 0.62, math.sin(a) * 0.62, 0.06), (0, 0, 0.78), 0.022, CHROME, 4, TIN)
    p.ball(0.11, UV, 8, 5, NEON).move(0, 0, 0.80)
    p.group(m).turn(52, "X").turn(-24, "Z").move(-0.42, 0.05, h / 2 + 0.92)
    p.halo(-0.62, h / 2 + 1.36, 0.8, "#a566ff", -0.95, 12, 0.8, STEADY)
    p.wire([(-0.30, -0.55, h / 2), (-0.34, -0.50, h / 2 + 0.25)], 0.06, SILVER, TIN, k=4)
    # sockets of the wings, a spoon, a porthole's worth of warnings, an engine that hums
    for s_ in (-1, 1):
        lying(p, [(0.0, 0.0), (0.24, 0.0, DARK, PLASTIC), (0.20, 0.16, DARK, PLASTIC), (0.11, 0.17, CHROME, TIN), (0.11, 0.34, CHROME, TIN), (0, 0.34, CHROME, TIN)], 10, s_, s_ * (r - 0.04), -0.30, 0)
    p.wire([(0.62, -0.66, -1.05), (1.10, -0.80, -1.55), (1.42, -0.86, -1.92)], 0.05, "#d3d8e4", TIN, k=6)
    m = p.mark()
    soft(p.ball(0.26, "#d3d8e4", 12, 5, TIN, squash=0.35)).size(0.8, 1.0, 1.25)
    p.group(m).turn(90, "X").turn(38, "Y").move(1.58, -0.90, -2.14)
    S.lathe(p, [(0.62, -h / 2 - 0.40), (0.40, -h / 2 - 0.02)], DARK, PLASTIC, 14, 160, 380)
    S.lathe(p, [(0.02, -h / 2 - 0.30), (0.58, -h / 2 - 0.37)], "#5a4aa0", PLASTIC, 12)          # one looks into it from below
    S.lathe(p, [(0.02, -h / 2 - 0.03), (0.88, -h / 2 - 0.02)], "#8f98ad", TIN, 16)
    p.halo(0, -h / 2 - 0.42, 1.0, ICE, -0.5, 14, 0.7, STEADY)
    p.tube(0.13, 0.16, CHROME, 8, mat=TIN).move(0.45, -0.2, h / 2 + 0.0)
    return p


def _wing(p, s):
    """A bar of chocolate, still in its foil. s: which way it points."""
    p.stick((0, 0, 0), (s * 0.40, 0, 0), 0.07, CHROME, 6, TIN)
    m = p.mark()
    p.sheet(rrect(3.05, 1.62, 0.10, s * 1.95, -0.81, n=1), "#cdd4e2", t=0.10, mat=FOIL, bevel=0.04)
    p.sheet(rect(2.74, 1.38, s * 1.90, -0.69), "#5b3524", t=0, mat=PLASTIC).move(0, -0.012, 0)
    for i in range(4):
        for j in range(2):
            cx, cz = s * (0.90 + 0.675 * i), -0.335 + 0.67 * j
            if i == 3 and j == 1:                                     # somebody has had a piece
                p.sheet([(cx - 0.34, cz - 0.02), (cx - 0.12, cz + 0.10), (cx + 0.05, cz - 0.05), (cx + 0.36, cz + 0.12), (cx + 0.36, cz + 0.36), (cx - 0.34, cz + 0.36)], "#cdd4e2", t=0, mat=FOIL).move(0, -0.02, 0)
                continue
            c = "#3a49c4" if (i + j) % 2 else "#4a35a8"
            q = [(cx - 0.29, 0, cz - 0.28), (cx + 0.29, 0, cz - 0.28), (cx + 0.29, 0, cz + 0.28), (cx - 0.29, 0, cz + 0.28)]
            t = [(cx + (a - cx) * 0.62, -0.13, cz + (b - cz) * 0.62) for a, _, b in q]
            S.face(p, t, (0, -1, 0), shade(c, 1.15), FOIL)
            for k in range(4):
                S.face(p, [q[k], q[(k + 1) % 4], t[(k + 1) % 4], t[k]], ((q[k][0] + q[(k + 1) % 4][0]) / 2 - cx, -0.4, (q[k][2] + q[(k + 1) % 4][2]) / 2 - cz), c, FOIL)
    p.group(m).turn(-14, "X")
    return p.bulb(s * 3.50, 0.0, 0.07, REDN if s > 0 else "#4dff9a", -0.05, glow=6)


def kv_wing_r():
    return _wing(Piece(681), 1)


def kv_wing_l():
    return _wing(Piece(682), -1)


def kv_plug():
    """Four metres of flex with a plug that has not found its socket yet. how = hang."""
    p = Piece(683)
    pts = [(0.0, 0, 0.05), (0.05, 0, -0.45), (-0.10, 0, -1.05), (0.12, 0, -1.65), (-0.08, 0, -2.25), (0.05, 0, -2.80), (0.0, 0, -3.25)]
    fine = []
    for i in range(len(pts) - 1):
        a, b, c, d = (Vector(pts[max(i - 1, 0)]), Vector(pts[i]), Vector(pts[i + 1]), Vector(pts[min(i + 2, len(pts) - 1)]))
        for t in (0.0, 0.33, 0.67):
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    p.wire(fine + [Vector(pts[-1])], 0.055, "#f0e6cf", PLASTIC, k=5)
    m = p.mark()
    S.lathe(p, [(0.02, -0.62), (0.31, -0.60), (0.33, -0.40), (0.26, -0.14), (0.12, 0.0), (0.09, 0.12)], RED, PLASTIC, 12, 160, 380, cols=[CREAM, RED, RED, RED, RED])
    for x in (-0.13, 0.13):
        p.box(0.075, 0.075, 0.34, BRASS, mat=TIN, bottom=True).move(x, -0.03, -0.92)
    eyes(p, 0.0, -0.30, 0.095, -0.30, "#2f7bff", -1, 1.15, 10)
    p.group(m).move(0, 0, -3.28)
    return p


def kv_pea():
    """Somebody lives in the soup. Looks over the edge when a letter comes by. how = peep."""
    p = Piece(684)
    soft(p.ball(0.40, "#8fc93a", 14, 9, PLASTIC)).move(0, 0, 0.40)
    eyes(p, -0.03, 0.52, 0.13, -0.34, "#7a4bd0", -1, 1.1, 12)
    p.wire([(-0.20, -0.36, 0.28), (-0.06, -0.40, 0.23), (0.10, -0.38, 0.29)], 0.025, "#4f7a18", PLASTIC, k=4)
    p.wire([(0.02, 0, 0.78), (0.08, 0, 0.92), (0.22, 0, 0.94)], 0.035, "#5f9a22", PLASTIC, k=5)
    return p


def kv_blink():
    """A red lamp. how = beacon."""
    p = Piece(685)
    p.ball(0.12, REDN, 8, 5, NEON)
    p.halo(0, 0, 1.3, REDN, -0.14, 12, 1.0, STEADY)
    for f in p.bm.faces:
        for l in f.loops:
            l[p.aux].uv = (STEADY, 0.5)
    return p


def kv_cup():
    """A flying saucer. The cup belongs to it. Its middle is the joint."""
    p = Piece(686)
    china, blue = "#f1ede4", "#2f6fc8"
    # the saucer
    S.lathe(p, [(0.70, -0.62), (0.80, -0.62), (0.84, -0.50), (1.55, -0.34), (2.35, -0.10), (2.62, 0.06), (2.66, 0.12), (2.60, 0.15), (2.20, 0.03), (1.30, -0.18), (0.50, -0.18)], china, PLASTIC, 34, 150, 390,
            cols=[shade(china, 0.6), shade(china, 0.6), shade(china, 0.8), shade(china, 0.85), blue, GOLD, GOLD, china, blue, china], soft=True)
    S.lathe(p, [(0.01, -0.60), (0.70, -0.60)], shade(china, 0.4), PLASTIC, 14)
    for i in range(11):                                               # lamps along the edge, one after the other
        a = math.radians(188 + 164 * i / 10)
        S.dot(p, math.cos(a) * 2.02, -0.16, 0.10, (GOLD, "#ff8ab8")[i % 2], math.sin(a) * 2.02 - 0.06, 5, i / 11 * 2)
    # the cup: a swallow of tea in it, flowers round its waist
    S.lathe(p, [(0.62, -0.20), (0.66, -0.08), (0.92, 0.08), (1.20, 0.52), (1.30, 1.10), (1.34, 1.62), (1.40, 1.68), (1.32, 1.70), (1.24, 1.60), (1.22, 1.38)], china, PLASTIC, 28, 150, 390,
            cols=[GOLD, china, china, china, china, GOLD, GOLD, china, shade(china, 0.8)])
    S.lid(p, 1.22, 1.42, "#b5652c", PLASTIC, 22)
    p.wire([(1.20, 0.05, 1.42), (1.62, 0.0, 1.50), (1.90, -0.02, 1.18), (1.80, -0.02, 0.72), (1.42, 0.02, 0.48), (1.10, 0.05, 0.46)], 0.125, china, PLASTIC, k=7)
    side = lambda x, z: -math.sqrt(max(along([(0.08, 0.92), (0.52, 1.20), (1.10, 1.30), (1.62, 1.34)], z) ** 2 - x * x, 0.01))
    for x, z, n, q in ((-0.72, 1.00, "flower_a", 0.62), (0.0, 1.06, "flower_b", 0.66), (0.72, 1.00, "flower_a", 0.62)):
        wrapped(p, n, x, z, q, side, 3, across=True, on=china)
    for x in (-0.36, 0.36):
        p.wire([(x - 0.10, side(x - 0.1, 0.74) - 0.02, 0.74), (x, side(x, 0.86) - 0.02, 0.88), (x + 0.10, side(x + 0.1, 0.74) - 0.02, 0.76)], 0.03, "#2f9a6a", PAPER, k=3)
    # what it flies on: a cone of light
    light(p, [[((-0.62, -0.75, -0.62), 0.0), ((0.62, -0.75, -0.62), 0.0), ((1.5, -0.75, -3.6), 1.0), ((-1.5, -0.75, -3.6), 1.0)]], "#c8a6ff", 0.42)
    p.halo(0, -0.66, 1.3, "#c8a6ff", -0.95, 14, 0.8, STEADY)
    return p


def kv_lump():
    """A lump of sugar at the wheel. It likes it here, but cannot stay for ever. how = bob."""
    p = Piece(687)
    c = "#f8f3ea"
    p.box(0.86, 0.80, 0.80, c, mat=CORK, side=shade(c, 0.86), top="#ffffff", trim=0.04).move(0, 0, -0.10)
    eyes(p, -0.06, 0.36, 0.165, -0.42, "#c8412f", -1, 1.15, 13)
    p.printed("mouth_grin", -0.08, 0.10, 0.15, -0.44, 0, c)
    m = p.mark()                                                      # flying goggles, pushed up
    p.wire([(-0.45, -0.38, 0.66), (0.0, -0.44, 0.62), (0.45, -0.38, 0.66)], 0.05, "#7a4a2a", DENIM, k=5)
    for x in (-0.20, 0.12):
        p.sheet(circle(0.135, 10, x, 0.68), BRASS, t=0.08, mat=TIN, bevel=0.02).move(0, -0.52, 0)
        p.sheet(circle(0.095, 9, x, 0.68), "#3a86c8", t=0, mat=GLASS).move(0, -0.53, 0)
    p.group(m)
    return p


def kv_spoon():
    """Stands in the cup and quivers. how = whip."""
    p = Piece(688)
    p.stick((0, 0, -0.4), (0.0, 0, 1.55), 0.05, "#d3d8e4", 6, TIN, r2=0.07)
    m = p.mark()
    soft(p.ball(0.22, "#d3d8e4", 11, 5, TIN, squash=0.4)).size(1.0, 0.7, 1.0)
    p.group(m).turn(78, "X").size(0.9, 1.0, 1.5).move(0, 0, 1.80)
    S.fstar(p, 0.12, 0, 1.80, -0.12, GOLD, FOIL, 0.2)
    return p


def kv_tag():
    """The label on its string: hangs over the edge of the cup, and of the saucer. how = hang."""
    p = Piece(689)
    p.wire([(0, 0, 0.0), (0.02, 0, -1.0), (0, 0, -2.02)], 0.022, CREAM, KNIT, k=4)
    p.sheet([(-0.36, -2.94), (0.36, -2.94), (0.36, -2.20), (0.16, -2.00), (-0.16, -2.00), (-0.36, -2.20)], "#f6ead0", t=0.04, mat=PAPER, bevel=0.0)
    p.printed("stamp_moon", 0, -2.56, 0.62, -0.015, 0, "#f6ead0")
    p.sheet(circle(0.045, 7, 0, -2.10), RED, t=0, mat=PAPER).move(0, -0.012, 0)
    return p


def kv_stack():
    """What one puts under a table that wobbles: goes under houses on the low side of a hill. Its top is the joint, 4.8 m down is its foot."""
    p = Piece(700)
    r = p.rng
    z = 0.0
    for kind, w, h, c in (("board", 2.7, 0.50, KRAFT), ("board", 2.4, 0.42, KRAFT2), ("book", 2.35, 0.60, "#2b3f92"), ("board", 2.9, 0.50, KRAFT), ("tin", 2.2, 0.66, RED), ("board", 2.6, 0.42, KRAFT),
                          ("board", 2.3, 0.50, KRAFT2), ("book", 2.5, 0.52, "#23805a"), ("board", 2.8, 0.42, KRAFT), ("board", 2.6, 0.50, KRAFT2)):
        x, y = r.uniform(-0.16, 0.16), r.uniform(0.0, 0.22)
        z -= h
        if kind == "board":
            p.slab(w, 3.0, h - 0.01, c, layers=1, joints=False, frame=0.06).move(x, y, z)
        elif kind == "book":
            p.box(w - 0.18, 2.7, h - 0.14, "#e8dcc0", mat=PAPER).move(x, y + 1.5, z + 0.07)
            for q in (0.0, h - 0.09):
                p.box(w, 2.9, 0.08, c, mat=DENIM, bottom=True).move(x, y + 1.45, z + q)
            for q in (-0.7, 0.72):
                p.sheet(rect(0.10, h - 0.02, x + q * w * 0.45, z), GOLD, t=0, mat=FOIL).move(0, y + 0.0, 0)
            p.sheet(rect(w, h - 0.02, x, z), c, t=0.05, mat=DENIM, bevel=0.0).move(0, y + 0.02, 0)
        else:
            p.sheet(rrect(w, h, 0.22, x, z, n=3), SILVER, t=2.6, mat=TIN, bevel=0.06, side_mat=TIN).move(0, y, 0)
            p.sheet(rrect(w - 0.36, h - 0.24, 0.12, x, z + 0.12, n=2), c, t=0, mat=PAPER).move(0, y - 0.01, 0)
    return p


def kv_brake():
    return brakelight(Piece(616))


NEON_POWER = 14.0
PROPS = [
    ("kv_w_cap", kv_w_cap, 1.3), ("kv_w_button", kv_w_button, 1.3), ("kv_w_gold", kv_w_gold, 1.3), ("kv_w_whisk", kv_w_whisk, 1.1), ("kv_w_fat", kv_w_fat, 1.3), ("kv_w_spool", kv_w_spool, 1.3), ("kv_w_reel", kv_w_reel, 1.2), ("kv_w_brush", kv_w_brush, 1.0),
    ("kv_slosh", kv_slosh, 1.0), ("kv_cow", kv_cow, 1.5), ("kv_bell", kv_bell, 1.3), ("kv_pint", kv_pint, 1.2), ("kv_moon", kv_moon, 0.9), ("kv_brake", kv_brake, 0.3),
    ("kv_spring", kv_spring, 0.8), ("kv_crank", kv_crank, 1.2), ("kv_egg", kv_egg, 1.5), ("kv_crew", kv_crew, 1.4), ("kv_brolly", kv_brolly, 1.1),
    ("kv_dad", kv_dad, 1.4), ("kv_kid", kv_kid, 1.4), ("kv_dish", kv_dish, 1.1), ("kv_suit", kv_suit, 1.2), ("kv_socks", kv_socks, 1.1), ("kv_rag", kv_rag, 1.0),
    ("kv_match", kv_match, 1.5), ("kv_scarf", kv_scarf, 1.0), ("kv_spark", kv_spark, 0.4), ("kv_spares", kv_spares, 1.2),
    ("kv_farmer", kv_farmer, 1.4), ("kv_lantern", kv_lantern, 1.0), ("kv_rocket", kv_rocket, 1.2), ("kv_flag", kv_flag, 0.8), ("kv_flap", kv_flap, 0.8), ("kv_fly", kv_fly, 1.0),
    ("kv_trunk", kv_trunk, 1.1), ("kv_nozzle", kv_nozzle, 1.1), ("kv_ear", kv_ear, 1.0), ("kv_tail", kv_tail, 0.9), ("kv_keeper", kv_keeper, 1.4), ("kv_star", kv_star, 0.9),
    ("kv_ladder", kv_ladder, 0.8), ("kv_candle", kv_candle, 1.5), ("kv_battery", kv_battery, 1.0), ("kv_moth", kv_moth, 0.9),
    ("kv_wing_l", kv_wing_l, 0.8), ("kv_wing_r", kv_wing_r, 0.8), ("kv_plug", kv_plug, 1.0), ("kv_pea", kv_pea, 1.2), ("kv_blink", kv_blink, 0.3),
    ("kv_lump", kv_lump, 1.3), ("kv_spoon", kv_spoon, 0.9), ("kv_tag", kv_tag, 0.9),
    ("kv_stack", kv_stack, 0.6),
    ("kv_milk", kv_milk, 1.4), ("kv_beater", kv_beater, 1.4), ("kv_camper", kv_camper, 1.4), ("kv_rod", kv_rod, 1.5), ("kv_tractor", kv_tractor, 1.5), ("kv_trailer", kv_trailer, 1.1), ("kv_sweeper", kv_sweeper, 1.4), ("kv_torch", kv_torch, 1.3), ("kv_sat", kv_sat, 1.3), ("kv_cup", kv_cup, 1.3),
]
BODIES = ("kv_milk", "kv_beater", "kv_camper", "kv_rod", "kv_tractor", "kv_trailer", "kv_sweeper", "kv_torch")
TWO_SIDED = ("kv_scarf", "kv_rag", "kv_moth")
AIRBORNE = tuple(q[0] for q in PROPS if q[0] not in BODIES)
RIGS = {
    # near lane, to the right
    "milk": dict(body="kv_milk", nose=5.35, tail=-4.95, high=4.9, axles=[(-3.0, 0.92), (-0.95, 0.92), (3.60, 0.92)], wheels="kv_w_cap", track=(0.08, 2.25),
                 hz=0.95, damp=0.20, cg=1.8, pull=2.6, top=0.95, belly=0.58, belly_nose=0.70, belly_tail=0.70, puff=(2.34, 0.10, 4.95), chimney=True, smoke="#d9dcec",
                 parts=[("kv_slosh", (SLOSH, BY, BZ + LEVEL), "hang", dict(len=4.2, damp=1.0, wind=0.0)),
                        ("kv_cow", (3.62, 0.10, 2.28), "bob", dict(hz=0.95, damp=0.16, far=0.13, lean=2.2, nod=0.05)),
                        ("kv_bell", (5.70, 1.21, 3.99), "hang", dict(len=2.9, damp=0.85, wind=0.03)),
                        ("kv_pint", (0.84, -0.12, 0.99), "bob", dict(hz=1.5, damp=0.07, far=0.05, lean=5.0, nod=0.10)),
                        ("kv_pint", (1.23, -0.14, 0.99), "bob", dict(hz=1.8, damp=0.07, far=0.05, lean=5.0, nod=-0.08)),
                        ("kv_pint", (1.62, -0.12, 0.99), "bob", dict(hz=1.6, damp=0.07, far=0.05, lean=5.0, nod=0.12)),
                        ("kv_pint", (2.01, -0.14, 0.99), "bob", dict(hz=2.0, damp=0.07, far=0.05, lean=5.0, nod=-0.10)),
                        ("kv_moon", (2.72, 1.9, 4.05), "whip", dict(hz=0.95, damp=0.06, len=1.5)),
                        ("kv_brake", (-4.40, 0.0, 1.36), "brake")]),
    "beater": dict(body="kv_beater", nose=3.5, tail=-3.1, high=4.7, axles=[(-1.95, 1.15), (1.95, 1.15)], wheels="kv_w_whisk", track=(0.04, 2.35),
                   hz=0.55, damp=0.22, cg=0.9, give=0.62, pull=4.4, top=1.08, belly=1.38, belly_nose=1.42, belly_tail=1.60, round=0.5,
                   parts=[("kv_spring", (-1.95, 0.52, 2.92), "coil", dict(axle=0, long=1.75)), ("kv_spring", (1.95, 0.52, 2.92), "coil", dict(axle=1, long=1.75)),
                          ("kv_crank", (0.18, 0.28, 1.98), "spin", dict(gear=0.075)),
                          ("kv_egg", (-0.12, 1.10, 2.38), "bob", dict(hz=0.80, damp=0.13, far=0.34, lean=0.9, nod=0.04)),
                          ("kv_crew", (2.42, 1.00, 2.44), "bob", dict(hz=1.35, damp=0.12, far=0.09, lean=3.0, nod=0.05)),
                          ("kv_brolly", (-2.86, 1.62, 2.15), "whip", dict(hz=0.70, damp=0.07, len=1.9, wind=0.006)),
                          ("kv_brake", (-2.98, 0.42, 2.18), "brake")]),
    "camper": dict(body="kv_camper", nose=4.65, tail=-4.65, high=4.9, axles=[(-2.60, 0.92), (2.60, 0.92)], wheels="kv_w_button", track=(0.10, 2.30),
                   hz=0.95, damp=0.20, cg=2.0, pull=2.4, top=0.93, belly=0.52, belly_nose=0.76, belly_tail=0.76, puff=(-3.92, 1.7, 5.60), chimney=True, smoke="#d8cfd8",
                   parts=[("kv_dad", (2.86, 1.0, 2.36), "bob", dict(hz=1.0, damp=0.17, far=0.12, lean=2.4, nod=0.07)),
                          ("kv_kid", (0.98, 1.15, 3.78), "peep", dict(up=1.42, off=0.0)),
                          ("kv_dish", (1.92, 1.0, 6.72), "bob", dict(hz=0.9, damp=0.10, far=0.045, lean=5.0, nod=0.12)),
                          ("kv_suit", (-3.22, 0.98, sag(LINE_A, LINE_B, LOW, -3.22) - 0.02), "hang", dict(len=1.9, damp=1.7, wind=0.13)),
                          ("kv_socks", (-1.98, 0.98, sag(LINE_A, LINE_B, LOW, -1.98) - 0.02), "hang", dict(len=1.5, damp=1.3, wind=0.15)),
                          ("kv_rag", (-0.72, 0.98, sag(LINE_A, LINE_B, LOW, -0.72) - 0.02), "hang", dict(len=1.7, damp=1.9, wind=0.19)),
                          ("kv_brake", (-4.20, -0.13, 1.65), "brake")]),
    "rod": dict(body="kv_rod", nose=3.15, tail=-2.95, high=3.0, axles=[(-1.72, 1.02), (1.86, 0.66)], wheels=["kv_w_fat", "kv_w_spool"], track=(0.10, 2.18),
                hz=1.3, damp=0.18, cg=1.0, pull=5.0, top=1.12, belly=0.60, belly_nose=0.52, belly_tail=0.66, puff=(-3.60, 1.15, 3.2), smoke="#d9d4e4",
                parts=[("kv_match", (-0.92, 1.12, 1.60), "bob", dict(hz=1.25, damp=0.14, far=0.13, lean=2.6, nod=0.06)),
                       ("kv_scarf", (-1.05, 0.96, 2.50), "whip", dict(hz=0.95, damp=0.10, len=1.0, dir=180, wind=0.004)),
                       ("kv_spares", (-1.98, 1.05, 1.40), "bob", dict(hz=1.6, damp=0.09, far=0.07, lean=4.0, nod=-0.07)),
                       ("kv_spark", SPARK, "beat", dict(grow=0.45, by=0.0, on=2)),
                       ("kv_brake", (-2.62, 0.18, 1.48), "brake")]),
    # far lane, to the left: whoever is forward nods the other way
    "tractor": dict(body="kv_tractor", nose=2.45, tail=-3.0, high=2.6, axles=[(-1.90, 0.66), (1.15, 1.30)], wheels=["kv_w_spool", "kv_w_reel"], track=(0.08, 2.20),
                    hz=1.15, damp=0.18, cg=1.2, pull=3.4, top=0.95, hitch=1.05, belly=0.72, belly_nose=0.98, belly_tail=0.90, puff=(-1.62, 1.0, 3.85), chimney=True, smoke="#a79fbf",
                    parts=[("kv_farmer", (0.98, 1.10, 2.42), "bob", dict(hz=0.95, damp=0.15, far=0.18, lean=1.8, nod=-0.05)),
                           ("kv_lantern", HOOK, "hang", dict(len=2.2, damp=0.7, wind=0.03)),
                           ("kv_flap", (-1.46, 1.0, 3.80), "wag", dict(amp=0.30, hz=3.4, mid=-0.42)),
                           ("kv_fly", (-0.70, 0.30, 1.43), "spin", dict(gear=0.16, idle=0.35)),
                           ("kv_brake", (2.36, 0.02, 2.16), "brake")]),
    "rocket": dict(body="kv_trailer", nose=4.15, tail=-4.10, high=3.4, axles=[(-2.30, 0.66), (2.30, 0.66)], wheels="kv_w_spool", track=(0.12, 2.22),
                   hz=1.1, damp=0.18, cg=1.6, belly=0.58, belly_nose=0.86, belly_tail=0.86,
                   parts=[("kv_rocket", (0.0, 1.25, 1.40), "bob", dict(hz=0.75, damp=0.10, far=0.11, lean=1.6)),
                          ("kv_flag", (4.02, 0.30, 1.62), "hang", dict(len=1.0, damp=1.2, wind=0.35)),
                          ("kv_brake", (3.96, -0.02, 1.23), "brake")]),
    "sweeper": dict(body="kv_sweeper", nose=3.40, tail=-4.95, high=4.9, axles=[(-4.05, 0.56), (-1.60, 0.92), (2.05, 0.92)], wheels=["kv_w_brush", "kv_w_button", "kv_w_button"], track=(0.08, 2.28),
                    hz=0.90, damp=0.19, cg=1.7, pull=2.6, top=0.92, belly=0.60, belly_nose=0.80, belly_tail=1.10, puff=(3.10, 1.2, 3.05), smoke="#cdb6d2",
                    parts=[("kv_trunk", (-2.98, 0.95, 2.50), "coil", dict(axle=0, long=TRUNK)),
                           ("kv_nozzle", (0.0, 0.08, 0.0), "rod", dict(axle=0, rr=0.0)),
                           ("kv_ear", (-1.18, -0.20, 3.80), "whip", dict(hz=0.60, damp=0.12, len=1.3, dir=270, wind=0.0)),
                           ("kv_tail", (3.06, 1.0, 2.86), "hang", dict(len=1.7, damp=0.30, wind=0.18)),
                           ("kv_keeper", (0.32, 1.36, 4.72), "bob", dict(hz=0.95, damp=0.15, far=0.12, lean=2.6, nod=-0.08)),
                           ("kv_star", (1.72, 1.10, 4.42), "bob", dict(hz=0.8, damp=0.06, far=0.24, lean=2.4)),
                           ("kv_star", (2.22, 1.02, 4.62), "bob", dict(hz=1.0, damp=0.06, far=0.22, lean=-3.0)),
                           ("kv_star", (1.94, 0.98, 5.02), "bob", dict(hz=0.7, damp=0.06, far=0.24, lean=3.2)),
                           ("kv_blink", (1.98, 1.30, 5.86), "beacon", dict(hz=0.75)),
                           ("kv_brake", (3.12, -0.02, 1.52), "brake")]),
    "torch": dict(body="kv_torch", nose=4.80, tail=-4.75, high=3.8, axles=[(-2.95, 0.92), (2.95, 0.92)], wheels="kv_w_gold", track=(0.08, 2.25),
                  hz=1.00, damp=0.20, cg=1.7, pull=2.8, top=1.0, belly=0.52, belly_nose=0.74, belly_tail=0.74,
                  parts=[("kv_candle", (-1.42, 1.34, 3.78), "bob", dict(hz=0.95, damp=0.15, far=0.12, lean=2.4, nod=-0.05)),
                         ("kv_ladder", REST, "whip", dict(hz=0.90, damp=0.08, len=3.2, dir=180, wind=0.0)),
                         ("kv_lantern", HANG, "hang", dict(len=2.2, damp=0.8, wind=0.03)),
                         ("kv_moth", (-5.10, -0.20, 2.95), "spin", dict(gear=0.0, idle=0.42)), ("kv_moth", (-4.86, -0.30, 2.40), "spin", dict(gear=0.0, idle=-0.57)),
                         ("kv_battery", (1.24, 1.18, 2.62), "bob", dict(hz=1.4, damp=0.08, far=0.06, lean=0.7)),
                         ("kv_battery", (2.74, 1.18, 2.62), "bob", dict(hz=1.7, damp=0.08, far=0.06, lean=0.7)),
                         ("kv_brake", (4.52, -0.02, 1.42), "brake")]),
    # overhead, to the left
    "sat": dict(body="kv_sat", nose=4.6, tail=-4.6, high=2.0, axles=[(-1.8, 0.5), (1.8, 0.5)], wheels="", floats=True, hz=0.36, damp=0.34, cg=0.15, pull=0.8, belly=-2.0,
                parts=[("kv_wing_l", (-1.22, 0.0, 0.0), "whip", dict(hz=0.52, damp=0.12, len=1.9, dir=180, wind=0.0)),
                       ("kv_wing_r", (1.22, 0.0, 0.0), "whip", dict(hz=0.57, damp=0.12, len=1.9, dir=0, wind=0.0)),
                       ("kv_plug", (0.0, 0.0, -1.42), "hang", dict(len=5.4, damp=0.14, wind=0.35)),
                       ("kv_pea", (0.42, 0.25, 0.52), "peep", dict(up=0.72, off=0.0)),
                       ("kv_blink", (-0.62, -0.66, -1.24), "beacon", dict(hz=0.55))]),
    "cup": dict(body="kv_cup", nose=2.7, tail=-2.7, high=1.9, axles=[(-1.5, 0.5), (1.5, 0.5)], wheels="", floats=True, hz=0.42, damp=0.30, cg=0.20, pull=1.2, belly=-0.6, puff=(0.35, 0.0, 1.75), chimney=True, smoke="#d9cfe2",
                parts=[("kv_lump", (-0.26, 0.05, 1.80), "bob", dict(hz=0.8, damp=0.12, far=0.14, lean=2.0, nod=-0.04)),
                       ("kv_spoon", (0.70, 0.20, 1.45), "whip", dict(hz=1.0, damp=0.06, len=1.5, dir=62)),
                       ("kv_tag", (-1.28, -0.62, 1.62), "hang", dict(len=3.6, damp=0.25, wind=0.30))]),
}

_milk = RIGS["milk"]                           # whatever is fixed to the cab stands back with it
_milk["parts"] = [(q[0], (q[1][0], q[1][1] + (BACK if q[0] in ("kv_cow", "kv_bell", "kv_moon") else 0.0), q[1][2]), *q[2:]) for q in _milk["parts"]]
