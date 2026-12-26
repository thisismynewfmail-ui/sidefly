"""The night shift, first half of stage one: the dock, the alley, Loading Street.

The dock is the back door of the post office, where parcels arrive that nobody ordered. The alley is the backs of houses, everything
the street is not meant to see. Loading Street is where everything in this city is loaded, unloaded and lost, and every house in it is a
thing that became a house: a clock, a temple of tape, a press, an envelope, a cardigan, a bowl of noodles, a paper theatre, a present.

Walls are built facing the audience, x to the right, and then put up along a side of the place (DN, DE ... below, up()). What moves by itself
goes into AMBIENT with moves(), in the same measures as the wall it belongs to.
"""
import numpy as np

import night
from night import *
from market import lathe, worm, wrapped, ext, soft
from market_v import ball_eye
from wheels import spun

use_prints("night_a")


class R(Round):
    """The kit builds for people who sit in front of it. Here one walks round things: boxes get their backs, slabs are closed on all sides (what
    nobody sees goes in the bake anyway), and balls are round to look at."""

    def ball(self, *a, **k):
        return soft(super().ball(*a, **k))

    def box(self, w, d, h, color=KRAFT, mat=CARD, scale=1.0, side=None, top=None, taper=1.0, trim=0.0, bottom=True):
        super().box(w, d, h, color, mat, scale, side, top, taper, trim, bottom)
        v = {(q.co.x > 0, q.co.z > h / 2): q for q in self.last if q.co.y > 0 and abs(q.co.x) < w / 2 + 0.01}
        if len(v) == 4:
            self._paint((self.bm.faces.new((v[1, 0], v[0, 0], v[0, 1], v[1, 1])),), side or shade(color, 0.88), mat, scale)
        return self

    def slab(self, w, d, h=1.6, color=KRAFT, layers=2, top=None, bottom=True, joints=True, frame=0.13):
        m = self.mark()
        super().slab(w, d, h, color, layers, top, bottom, joints, frame)
        f = min(frame, h * 0.12)
        self._quad((w / 2, d, 0), (-w, 0, 0), (0, 0, h), shade(color, 0.8), CARD)
        self._quad((-w / 2, 0.06, h - f), (w, 0, 0), (0, -0.06, 0), shade(CORE, 0.5), PAPER)         # its flutes lie a little behind its edges
        self._quad((-w / 2, 0, f), (w, 0, 0), (0, 0.06, 0), shade(CORE, 0.8), PAPER)
        return self.group(m)


NAVY, DEEP, TEAL, CORAL, SAND, PLUM = "#2c3566", "#1d2347", "#2f9aa0", "#dd6350", "#e4c48e", "#6b3562"
BRICK, ROSE, MUST, MAHO, LOLLY, SLATE = "#a54a3c", "#d9748a", "#e2a53c", "#7d4028", "#dfae6a", "#7b7590"
MINTY, SOOT, GREEN = "#8fcbb5", "#2b2640", "#3dff9a"
STEADY = 0.137                                               # the phase of a tube that never stutters


# =====================================================================================================================================
# tools
# =====================================================================================================================================
def whole(p):
    """Everything in this piece counts as the last thing."""
    p.last, p.glast = list(p.bm.verts), list(p.gm.verts)
    return p


def up(p, side, z=0.0):
    """What was built facing the audience becomes a wall along a side of the place: (x0, y0, x1, y1), as in Round.stand()."""
    return whole(p).stand(*side, z)


def spot_on(side, x, y, z):
    """A spot on such a wall as the plan sees it, and the yaw of whatever looks out of the wall there."""
    x0, y0, x1, y1 = side
    l = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / l, (y1 - y0) / l
    return [round(x0 + dx * x - dy * y, 3), round(y0 + dy * x + dx * y, 3), round(z, 3)], round(math.degrees(math.atan2(-dy, -dx)), 2)


AMBIENT, LIGHTS = [], []


def moves(piece, how, x, y, z, side=None, yaw=180.0, turn=0.0, **more):
    """One entry of AMBIENT. With a side: x, y, z on that wall."""
    a = [x, y, z]
    if side:
        a, yaw = spot_on(side, x, y, z)
    q = {"at": a, "yaw": yaw + turn, "how": how, **more}
    if piece:
        q["piece"] = piece
    AMBIENT.append(q)


def shines(side, x, y, z, tx, ty, tz, color, watts, angle=80, soft_=0.6, r=0.2):
    """A spot whose place and target are measured on a wall."""
    LIGHTS.append(spot(*spot_on(side, x, y, z)[0], *spot_on(side, tx, ty, tz)[0], color, watts, angle, soft_, r))


def glows(side, x, y, z, color, watts, r=0.25):
    LIGHTS.append(lamp(*spot_on(side, x, y, z)[0], color, watts, r))


# --- boards ---------------------------------------------------------------------------------------------------------------------------
def siding(p, x0, x1, z0, z1, color, n=None, y=0.0, t=0.14, mat=CARD, tones=0.07, holes=(), wide=3.4):
    """Upright boards side by side, their edges pressed. Every hole has to lie within one board."""
    n = n or max(1, round((x1 - x0) / wide))
    w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + w * i, x0 + w * (i + 1)
        hs = [h for h in holes if a < sum(q[0] for q in h) / len(h) < b]
        p.sheet(rect(w, z1 - z0 + 0.05, (a + b) / 2, z0 - 0.05), shade(color, 1 + p.rng.uniform(-tones, tones)), t=t, mat=mat, bevel=0.03, holes=hs).move(0, y, 0)
    return p


def flooring(p, x0, x1, y0, y1, z, color, mat=CARD, tile=6.0, dirt=0.05):
    """A floor of big boards pushed close together, their edges pressed. z is its top. (ground() leaves its seams open: here one would look
    through them into nothing.)"""
    m = p.mark()
    nx, ny = max(1, round((x1 - x0) / tile)), max(1, round((y1 - y0) / tile))
    a, b = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            p.sheet(rect(a, b, x0 + a * (i + 0.5), y0 + b * j), shade(color, 1 + p.rng.uniform(-dirt, dirt)), t=0.10, mat=mat, bevel=0.022, turned=(i + j) % 2 == 1 and mat == CARD)
    return p.group(m).lay(0, 0, z)


def shelf(p, x0, x1, z, over=0.4, h=0.36, color=KRAFT, layers=1, y=0.0, into=0.12, top=None):
    """A strip of corrugated board sticking out of a wall, flutes to the front. z is its top."""
    return p.slab(x1 - x0, over + into, h, color, layers=layers, top=top, frame=0.05).move((x0 + x1) / 2, y - over, z - h)


def frame(p, x, z, w, h, b=0.16, t=0.12, color=CREAM, y=0.0, mat=PAPER, open_=False):
    """A frame round an opening; open_ leaves the threshold free."""
    if open_:
        o = [(-w / 2 - b, 0), (-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0), (w / 2 + b, 0), (w / 2 + b, h + b), (-w / 2 - b, h + b)]
        p.sheet([(x + q[0], z + q[1]) for q in o], color, t=t, mat=mat, bevel=min(0.035, t * 0.4))
    else:
        p.sheet(rect(w + 2 * b, h + 2 * b, x, z - b), color, t=t, mat=mat, bevel=min(0.035, t * 0.4), holes=[rect(w, h, x, z)])
    return p.move(0, y - t, 0)


def pane(p, x, z, w, h, glow=AMBER, color=CREAM, y=0.0, n=None, bars=(1, 1), sill=0.2, b=0.15, k=None):
    """A window somebody lives behind (the shader furnishes the room). bars: cross pieces, upright and lying."""
    n = n or max(1, round(w / h))
    k = p.rng.randint(0, 60) if k is None else k
    frame(p, x, z, w, h, b, 0.12, color, y)
    p.panel(w, h, WINDOW, glow, x, y - 0.025, z, ((k, 0), (k + n, 0), (k + n, 1), (k, 1)))
    for i in range(bars[0]):
        p.panel(0.07, h, PAPER, shade(color, 0.92), x - w / 2 + w * (i + 1) / (bars[0] + 1), y - 0.075, z)
    for i in range(bars[1]):
        p.panel(w, 0.07, PAPER, shade(color, 0.92), x, y - 0.085, z + h * (0.62 if bars[1] == 1 else (i + 1) / (bars[1] + 1)))
    if sill:
        shelf(p, x - w / 2 - b - 0.14, x + w / 2 + b + 0.14, z - b, sill, 0.16, shade(color, 0.9), y=y)
    return p


def bay(p, x, z, w=2.1, h=2.2, d=0.95, color=CORAL, glow=AMBER, y=0.0, k=3):
    """A box somebody has hung on the wall to have a view: windows on three sides."""
    f = w * 0.62                                                 # how wide its front is
    e = (w - f) / 2
    l = math.hypot(e, d)
    for x0, y0, x1, y1, wide, n in ((x - w / 2, y, x - f / 2, y - d, l, 0), (x - f / 2, y - d, x + f / 2, y - d, f, 1), (x + f / 2, y - d, x + w / 2, y, l, 2)):
        m = p.mark()
        p.sheet(rect(wide, h + 1.0, wide / 2, -0.62), shade(color, (0.88, 1.0, 0.92)[n]), t=0.05, bevel=0.0)
        frame(p, wide / 2, 0.06, wide - 0.34, h - 0.24, 0.09, 0.06, CREAM)
        p.panel(wide - 0.34, h - 0.24, WINDOW, glow, wide / 2, -0.014, 0.06, ((k + n, 0), (k + n + 1, 0), (k + n + 1, 1), (k + n, 1)))
        p.panel(0.05, h - 0.24, PAPER, CREAM, wide / 2, -0.05, 0.06)
        p.group(m).turn(math.degrees(math.atan2(y1 - y0, x1 - x0)), "Z").move(x0, y0, z)
    for zz, o, c in ((z - 0.62, 0.10, KRAFT), (z + h + 0.62, 0.26, KRAFT)):
        q = [(x - w / 2 - o, y), (x - f / 2 - o * 0.6, y - d - o), (x + f / 2 + o * 0.6, y - d - o), (x + w / 2 + o, y)]
        for a, b in zip(q, q[1:]):
            m = p.mark()
            t = math.hypot(b[0] - a[0], b[1] - a[1])
            p.slab(t, 0.10, 0.24, c, layers=1, joints=False, bottom=False).move(t / 2, 0, -0.24)
            p.group(m).turn(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), "Z").move(a[0], a[1], zz)
        for up_, dz in ((True, 0.0), (False, -0.24)):
            v = [p.bm.verts.new((u, vv, zz + dz)) for u, vv in q]
            g = p.bm.faces.new(v)
            g.normal_update()
            if (g.normal.z > 0) != up_:
                g.normal_flip()
            p._paint((g,), shade(c, 1.1 if up_ else 0.6), CARD)
    return p


def recess(p, x0, x1, z0, z1, d, wall, floor=None, ceil=None, mat=CARD, y=0.0, floor_mat=WOOD):
    """The room behind an opening: back, two sides, floor and ceiling, seen from the front."""
    w, h = x1 - x0, z1 - z0
    m = p.mark()
    p._quad((x0, y + d, z0), (w, 0, 0), (0, 0, h), wall, mat)
    p._quad((x0, y, z0), (0, d, 0), (0, 0, h), shade(wall, 0.9), mat)
    p._quad((x1, y + d, z0), (0, -d, 0), (0, 0, h), shade(wall, 0.9), mat)
    p._quad((x0, y, z0), (w, 0, 0), (0, d, 0), floor or shade(wall, 0.7), floor_mat)
    p._quad((x0, y + d, z1), (w, 0, 0), (0, -d, 0), ceil or shade(wall, 0.6), mat)
    return p.group(m)


def board(p, name, x, z, w, y=0.0, rim=None, t=0.12, deg=0.0, e=0.07, mat=PAPER, h=None):
    """A print on a board of its own. (x, z) is its middle, w how wide the print is."""
    h = h or w / DECALS[name][4]
    m = p.mark()
    p.sheet(rect(w + 2 * e, h + 2 * e, 0, -h / 2 - e), rim or SOOT, t=t, mat=mat, bevel=0.03).move(0, -t, 0)
    p.printed(name, 0, 0, h, -t - 0.018, 0, rim or SOOT, w=w)
    p.group(m)
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def bill(p, name, x, z, h, y=0.0, deg=0.0, on=CREAM):
    """A poster pasted to a wall, one corner of it has had enough."""
    w = h * DECALS[name][4]
    m = p.mark()
    p.printed(name, 0, 0, h, -0.02, 0, on)
    c = min(w, h) * p.rng.uniform(0.10, 0.18)
    s = p.rng.choice((-1, 1))
    f = p.bm.faces.new([p.bm.verts.new(q) for q in ((s * w / 2, -0.03, -h / 2 + c), (s * (w / 2 - c), -0.03, -h / 2), (s * (w / 2 - c * 1.05), -0.10, -h / 2 + c * 0.95))])
    f.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    p._paint((f,), "#f6ecd8", PAPER)
    p.group(m)
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def laid(p, name, x, y, z, h, deg=0.0, w=None, on=SLATE):
    """A print lying on the floor, its upper edge towards the north, turned to the left by deg."""
    return p.printed(name, 0, 0, h, 0, 0, on, w=w).lay(x, y, z, deg)


def line_on_floor(p, name, a, b, w, z=0.012, long=5.0):
    """A painted line from a to b, printed length by length."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    n = max(1, round(l / long))
    deg = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
    for i in range(n):
        c = a.lerp(b, (i + 0.5) / n)
        laid(p, name, c.x, c.y, z, w, deg + (180 if i % 2 else 0), l / n)
    return p


def blob(x, y, rx, ry, seed=1, n=9):
    """The outline of something that was spilled."""
    r = random.Random(seed)
    return smooth([(x + math.cos(math.tau * i / n) * rx * r.uniform(0.7, 1.15), y + math.sin(math.tau * i / n) * ry * r.uniform(0.7, 1.15)) for i in range(n)], 2)


def crumple(p, fn, sharp=False):
    """Push the corners of the last thing about. Its squares become triangles: a bent square is not flat, and the bake takes it for hidden.
    sharp: paper, that keeps its folds."""
    for v in p.last:
        v.co = Vector(fn(v.co))
    bmesh.ops.triangulate(p.bm, faces=list({f for v in p.last for f in v.link_faces if len(f.verts) > 3}))
    if sharp:
        for f in {f for v in p.last for f in v.link_faces}:
            f.smooth = False
    return p


def wainscot(p, x0, x1, z0, z1, color, n=None, gaps=(), y=-0.06):
    """Boards along the foot of a wall. gaps: (middle, width) of doors."""
    at = x0
    for c, w in sorted(gaps) + [(None, 0)]:
        e = x1 if c is None else c - w / 2
        if e - at > 0.15:
            siding(p, at, e, z0, z1, color, max(1, round((n or (x1 - x0) / 2.4) * (e - at) / (x1 - x0))), y, 0.08)
        if c is not None:
            at = c + w / 2
    return p


def mend(p, x, y, w, d, deg, color, z=0.008, seed=1):
    """Where the road had a hole somebody has sewn a patch on it."""
    r = random.Random(seed)
    o = [(sx * w / 2 * r.uniform(0.86, 1.06), sy * d / 2 * r.uniform(0.86, 1.06)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m = p.mark()
    p.sheet(o, color, t=0, mat=CARD, turned=seed % 2 == 0)
    p.stitch(offset(o, -0.13), y=-0.004, color="#cdbfa4", dash=0.30, gap=0.24, w=0.05)
    p.group(m)
    return p.lay(x, y, z, deg)


def puddle(p, x, y, rx, ry, seed=1, z=0.014, color="#3d58a0"):
    """Blue foil somebody dropped. It glitters by itself; the two strokes of light on it are drawn, as everybody draws them."""
    o = blob(0, 0, rx, ry, seed)
    n = len(o)
    m = p.mark()
    p.sheet(o, color, t=0, mat=FOIL)
    p.band(offset(o, -0.035), 0.045, "#86a8ea", y=-0.004, mat=FOIL)
    q = offset(o, -0.17 * min(1.0, min(rx, ry)))
    a = n * (seed % 5) // 5
    for i, l, w in ((a, n // 4, 0.075), (a + n // 4 + 2, n // 12, 0.075), (a + n // 2 + n // 8, n // 7, 0.05)):
        p.band([q[(i + j) % n] for j in range(l + 1)], w * min(1.0, min(rx, ry)), "#dcefff", y=-0.006, closed=False, mat=PLASTIC)
    return p.group(m).lay(x, y, z)


# --- things made of tubes, sticks and string ------------------------------------------------------------------------------------------------
def bar(p, a, b, r=0.09, color=LOLLY, mat=WOOD, n=4):
    """A square stick between two points."""
    return p.stick(a, b, r, color, n, mat)


def cord(p, a, b, sag=0.0, r=0.03, color=SOOT, n=6, mat=PLASTIC):
    """A cable or a string that hangs through."""
    a, b = Vector(a), Vector(b)
    if sag == 0:
        return p.stick(a, b, r, color, 4, mat)
    return p.wire([a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)], r, color, mat, k=4)


def pipe(p, pts, r=0.12, color=STEEL, mat=PLASTIC, d=None, rings=(), k=8, n=2):
    """A pipe with round corners and collars."""
    P = [Vector(q) for q in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a - b, c - b
        q = min(d or r * 3.2, u.length * 0.45, v.length * 0.45)
        s, e = b + u.normalized() * q, b + v.normalized() * q
        for i in range(n + 1):
            t = i / n
            out.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t)
    out.append(P[-1])
    return tube_run(p, out, r, color, mat, k, rings, shade(color, 0.62))


def straw(p, a, b, r=0.2, cols=(CORAL, CREAM), n=8, twist=0.55):
    """A drinking straw: its stripes wind round it. twist: turns a metre, seen from below."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    q = Vector((0, 0, 1)).rotation_difference((b - a).normalized()).to_matrix()
    rows = max(1, round(l * twist * 6))
    before = p._begin()
    V = [[p.bm.verts.new(a + q @ Vector((math.cos(t) * r, math.sin(t) * r, l * j / rows))) for t in (math.tau * (i / n + l * j / rows * twist) for i in range(n))] for j in range(rows + 1)]
    k = 1.0 / METRES[PLASTIC]
    for j in range(rows):
        for i in range(n):
            m = (i + 1) % n
            c = cols[(i // max(1, n // (2 * len(cols)))) % len(cols)]
            q = [(u * r * k, l * v / rows * k) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            for t in ((0, 1, 2), (0, 2, 3)):                          # a twisted square is not flat
                p._face([(V[j][i], V[j][m], V[j + 1][m], V[j + 1][i])[e] for e in t], c, PLASTIC, [q[e] for e in t]).smooth = True
    return p._end(before)


def stud(p, x, z, r=0.09, color=COPPER, y=0.0, n=6):
    """A screw head, plain enough to use by the dozen."""
    a = p.rng.uniform(0, 1)
    before = p._begin()
    A = [p.bm.verts.new((x + math.cos(a + math.tau * i / n) * r, y, z + math.sin(a + math.tau * i / n) * r)) for i in range(n)]
    B = [p.bm.verts.new((x + math.cos(a + math.tau * i / n) * r * 0.72, y - r * 0.55, z + math.sin(a + math.tau * i / n) * r * 0.72)) for i in range(n)]
    fs = [p.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]
    p._paint(fs, shade(color, 0.7), TIN, edge=True)
    p._paint([p.bm.faces.new(B)], shade(color, 1.2), TIN)
    return p._end(before)


def studs(p, pts, r=0.09, color=COPPER, y=0.0):
    for x, z in pts:
        stud(p, x, z, r, color, y)
    return p


def cap_(p, x, z, r=0.3, color=CORAL, y=0.0, n=14):
    """A bottle cap, its crimped edge to the wall."""
    before = p._begin()
    rows = [[p.bm.verts.new((x + math.cos(math.tau * i / n) * q * (0.92 if (j == 0 and i % 2) else 1), y - d, z + math.sin(math.tau * i / n) * q * (0.92 if (j == 0 and i % 2) else 1))) for i in range(n)] for j, (q, d) in enumerate(((r, 0.0), (r * 0.8, r * 0.3)))]
    fs = [p.bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i])) for i in range(n)]
    p._paint(fs, shade(color, 0.85), PLASTIC)
    p._paint([p.bm.faces.new(rows[1])], shade(color, 1.12), PLASTIC)
    return p._end(before)


# --- light -------------------------------------------------------------------------------------------------------------------------------------
def steady(p, phase=STEADY):
    """Whatever was added last shines without a stutter."""
    for v in p.last:
        for l in v.link_loops:
            if l.face[p.edge] == 2:
                l[p.aux].uv = (phase, l[p.aux].uv.y)
    for v in p.glast:
        for l in v.link_loops:
            u = l[p.gaux].uv
            l[p.gaux].uv = (phase, u.y)
    return p


def glim(p, x, y, z, r=0.1, color=AMBER, glow=4.5, power=0.8, phase=STEADY):
    """A small round bulb with few corners. phase 2 .. 3: one of a chasing row."""
    m = p.mark()
    p.ball(r, color, *((10, 6) if r >= 0.12 else (6, 4)), NEON).move(x, y, z)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (phase, 0.5)
    p.halo(x, z, r * glow, color, y, power=power, phase=phase)
    return p.group(m)


def beam(p, a, b, r0, r1, color=AMBER, power=0.30, n=5, phase=STEADY):
    """Light in the dust below a lamp: a cone that fades, and always turns to whoever looks. Its two halves begin beside the bright
    middle a tube would have (across = 0.26), or there would be a line in it."""
    before = p._begin()
    ax = p.gm.loops.layers.float_vector["axis"]
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    s = night._side(t)
    c = lin(color)
    for h in (-1, 1):
        rows = []
        for i in range(n + 1):
            u = i / n
            g = r0 + (r1 - r0) * u
            q = a.lerp(b, u)
            rows.append(((p.gm.verts.new(q), 0.0, 0.26 * h), (p.gm.verts.new(q + s * g * h), g, h), power * (1 - u) ** 1.35 * min(1.0, u * n * 0.7 + 0.45), u))
        for ra, rb in zip(rows, rows[1:]):
            q = (ra[0], rb[0], rb[1], ra[1])
            f = p.gm.faces.new([v[0] for v in q])
            for l, v, r in zip(f.loops, q, (ra, rb, rb, ra)):
                l[p.gcol] = (c[0] * r[2], c[1] * r[2], c[2] * r[2], 1.0)
                l[p.guv].uv = (v[1], v[2])
                l[p.gaux].uv = (phase, r[3])
                l[ax] = t
    return p._end(before)


def tube(p, pts, color, r=0.055, glow=6.5, y=0.0, closed=False, clip=2.4, tired=False):
    """A long clean neon tube: holders every few metres, a socket and a bit of cable at its ends."""
    m = p.mark()
    P = [Vector((q[0], y, q[1])) if len(q) == 2 else Vector(q) for q in pts]
    p.neon([tuple(q) for q in P], color, r=r, closed=closed, glow=glow)
    if not tired:
        steady(p)
    if not closed:
        for a, b in ((P[0], P[1]), (P[-1], P[-2])):
            d = (a - b).normalized()
            p.stick(a - d * 0.02, a + d * 0.16, r * 1.7, SOOT, 6, PLASTIC)
    if clip:
        for a, b in zip(P, P[1:]):
            l = (b - a).length
            for i in range(int(l / clip)):
                c = a.lerp(b, (i + 0.5) / max(1, int(l / clip)))
                p.box(0.09, 0.20, 0.09, STEEL, mat=TIN).move(c.x, c.y + 0.07, c.z - 0.045)
    return p.group(m)


def A_(cx, cz, rx, rz, a0, a1, n=5):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * rx, cz + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * rz) for i in range(n + 1)]


# Letters as a glass bender makes them: how wide, and the strokes. One high.
BENT = {
    "A": (0.62, [[(0, 0), (0.31, 1), (0.62, 0)], [(0.10, 0.34), (0.52, 0.34)]]),
    "B": (0.54, [[(0, 0), (0, 1), (0.28, 1)] + A_(0.28, 0.77, 0.20, 0.23, 60, -90, 4) + [(0, 0.54)], [(0.28, 0.54)] + A_(0.28, 0.27, 0.26, 0.27, 60, -90, 4) + [(0, 0)]]),
    "C": (0.56, [A_(0.29, 0.5, 0.29, 0.5, 48, 312, 9)]),
    "D": (0.58, [[(0, 0), (0, 1), (0.22, 1)] + A_(0.22, 0.5, 0.36, 0.5, 66, -90, 6) + [(0, 0)]]),
    "E": (0.48, [[(0.48, 1), (0, 1), (0, 0), (0.48, 0)], [(0, 0.52), (0.38, 0.52)]]),
    "F": (0.48, [[(0.48, 1), (0, 1), (0, 0)], [(0, 0.52), (0.38, 0.52)]]),
    "G": (0.60, [A_(0.30, 0.5, 0.30, 0.5, 48, 330, 9) + [(0.60, 0.46), (0.34, 0.46)]]),
    "H": (0.54, [[(0, 0), (0, 1)], [(0.54, 0), (0.54, 1)], [(0, 0.52), (0.54, 0.52)]]),
    "I": (0.04, [[(0.02, 0), (0.02, 1)]]),
    "K": (0.54, [[(0, 0), (0, 1)], [(0.50, 1), (0.02, 0.44)], [(0.16, 0.60), (0.54, 0)]]),
    "L": (0.44, [[(0, 1), (0, 0), (0.44, 0)]]),
    "M": (0.70, [[(0, 0), (0, 1), (0.35, 0.36), (0.70, 1), (0.70, 0)]]),
    "N": (0.56, [[(0, 0), (0, 1), (0.56, 0), (0.56, 1)]]),
    "O": (0.62, [A_(0.31, 0.5, 0.31, 0.5, 90, 450, 11)]),
    "P": (0.52, [[(0, 0), (0, 1), (0.26, 1)] + A_(0.26, 0.74, 0.26, 0.26, 60, -90, 4) + [(0, 0.48)]]),
    "R": (0.54, [[(0, 0), (0, 1), (0.26, 1)] + A_(0.26, 0.74, 0.26, 0.26, 60, -90, 4) + [(0, 0.48)], [(0.24, 0.48), (0.54, 0)]]),
    "S": (0.52, [A_(0.26, 0.76, 0.25, 0.24, 28, 270, 6)[:-1] + [(0.26, 0.52)] + A_(0.26, 0.26, 0.26, 0.26, 78, -150, 6)]),
    "T": (0.56, [[(0, 1), (0.56, 1)], [(0.28, 1), (0.28, 0)]]),
    "U": (0.56, [[(0, 1), (0, 0.30)] + A_(0.28, 0.28, 0.28, 0.28, 180, 360, 5)[1:-1] + [(0.56, 0.30), (0.56, 1)]]),
    "V": (0.58, [[(0, 1), (0.29, 0), (0.58, 1)]]),
    "W": (0.82, [[(0, 1), (0.20, 0), (0.41, 0.74), (0.62, 0), (0.82, 1)]]),
    "X": (0.54, [[(0, 0), (0.54, 1)], [(0, 1), (0.54, 0)]]),
    "Y": (0.56, [[(0, 1), (0.28, 0.50), (0.56, 1)], [(0.28, 0.50), (0.28, 0)]]),
    "4": (0.56, [[(0.42, 0), (0.42, 1), (0, 0.30), (0.56, 0.30)]]),
    "1": (0.24, [[(0, 0.78), (0.22, 1), (0.22, 0)]]),
    "!": (0.04, [[(0.02, 1), (0.02, 0.30)], [(0.02, 0.07), (0.02, 0.0)]]),
    "?": (0.48, [A_(0.24, 0.76, 0.24, 0.24, 170, -80, 6) + [(0.24, 0.30)], [(0.24, 0.07), (0.24, 0.0)]]),
    " ": (0.34, []),
}


def bent_word(p, word, size, color, x, z, y=0.0, r=None, gap=0.24, glow=6.0, paint=None, pw=0.30, squeeze=1.0, dead=()):
    """A word in neon, one bent tube a stroke. (x, z): middle of its foot. paint: every letter also stands painted behind its tube, pw wide.
    dead: letters (by number) whose tube has given up."""
    m = p.mark()
    r = r or 0.032 * size
    total = sum(BENT[c][0] + gap for c in word) - gap
    at = -total / 2
    for i, c in enumerate(word):
        w, strokes = BENT[c]
        for s in strokes:
            q = [(x + (at + u) * size * squeeze, z + v * size) for u, v in s]
            if paint:
                e = pw * size * 0.5
                a, b = Vector(q[0]), Vector(q[-1])
                loop = (a - b).length < 0.02
                k = list(q[:-1] if loop else q)
                if not loop:
                    d0, d1 = (Vector(k[0]) - Vector(k[1])).normalized() * e * 0.8, (Vector(k[-1]) - Vector(k[-2])).normalized() * e * 0.8
                    k[0], k[-1] = tuple(Vector(k[0]) + d0), tuple(Vector(k[-1]) + d1)
                p.band(k, pw * size, paint, y + 0.05 + 0.004 * (i % 2), closed=loop)
            if i in dead:
                p.wire([(u, y, v) for u, v in q], r, "#8f8aa0", PLASTIC, k=5)
            else:
                p.neon(q, color, r=r, y=y, glow=glow)
                steady(p)
        at += w + gap
    return p.group(m)


def festoon(p, a, b, sag, colors=(AMBER,), n=8, r=0.09, wire=SOOT, chase=False, glow=4.2):
    """Bulbs on a hanging cable."""
    m = p.mark()
    a, b = Vector(a), Vector(b)
    cord(p, a, b, sag, 0.025, wire, n=max(6, n // 2 * 2))
    for i in range(n):
        t = (i + 0.5) / n
        q = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        p.stick(q, q - Vector((0, 0, r * 1.2)), r * 0.55, wire, 5, PLASTIC)
        glim(p, q.x, q.y, q.z - r * 1.9, r, colors[i % len(colors)], glow, phase=2.0 + (i % 4) / 4 if chase else STEADY)
    return p.group(m)


def bulbs(p, pts, color=AMBER, step=0.5, r=0.075, y=0.0, closed=True, glow=3.8):
    """Bulbs that chase each other along an outline in XZ."""
    n = len(pts)
    P = [Vector(q) for q in pts]
    segs = [(P[i], P[(i + 1) % n]) for i in range(n if closed else n - 1)]
    total = sum((b - a).length for a, b in segs)
    k = max(3, round(total / step))
    for j in range(k):
        s = total * j / k if closed else total * j / (k - 1)
        for a, b in segs:
            l = (b - a).length
            if s <= l + 1e-6:
                q = a.lerp(b, min(1.0, s / max(l, 1e-6)))
                bulb_phase(p, q.x, q.y, r, color, y, glow, (j % 4) / 4.0)
                break
            s -= l
    return p


def lit_paper(p, x, z, w, h, y, dim, bright, at=(0.5, 0.5), n=7, m=4):
    """Paper with a lamp behind it: brightest near the lamp (at: 0 .. 1 across and up)."""
    before = p._begin()
    V = [[p.bm.verts.new((x - w / 2 + w * i / n, y, z + h * j / m)) for i in range(n + 1)] for j in range(m + 1)]
    for j in range(m):
        for i in range(n):
            f = p._face((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]), dim, PULSE)
            f.smooth = True
            for l in f.loops:
                u, v = (l.vert.co.x - x) / w + 0.5, (l.vert.co.z - z) / h
                c = lin(mix(dim, bright, max(0.0, 1 - 1.25 * math.hypot(u - at[0], (v - at[1]) * h / w)) ** 1.2))
                l[p.col] = (c[0], c[1], c[2], PULSE / 32.0)
                l[p.aux].uv = (STEADY, 0.5)
    return p._end(before)


def shade_lamp(p, x, y, z, r=0.34, color=TEAL, light=AMBER, cone=3.2, power=0.26):
    """A tin shade hanging at (x, y, z), a bulb in it, light in the dust below."""
    m = p.mark()
    lathe(p, [(0.06, -0.02, "#fff0cc"), (r * 0.60, -0.14, "#fff0cc"), (r * 0.97, -r * 0.74), (r, -r * 0.72), (r * 0.62, -0.10), (0.09, 0.02), (0.05, 0.10)], 12, color, PLASTIC)
    p.move(x, y, z)
    glim(p, x, y, z - r * 0.62, r * 0.30, light, 5.0)
    if cone:
        beam(p, (x, y, z - r * 0.7), (x, y, z - r * 0.7 - cone), r * 0.9, r * 0.9 + cone * 0.42, light, power)
    return p.group(m)


def gooseneck(p, x, z, reach=0.9, y=0.0, color=TEAL, light=AMBER, r=0.32, cone=3.0, power=0.26):
    """A lamp on a bent arm above a sign or a door."""
    m = p.mark()
    p.wire([(x, y, z), (x, y - reach * 0.18, z + 0.42), (x, y - reach * 0.62, z + 0.62), (x, y - reach * 0.95, z + 0.46), (x, y - reach, z + 0.2)], 0.035, shade(color, 0.7), TIN, k=5)
    cap_(p, x, z, 0.11, shade(color, 0.8), y, 8)
    shade_lamp(p, x, y - reach, z + 0.12, r, color, light, cone, power)
    return p.group(m)


# --- things that stand about ---------------------------------------------------------------------------------------------------------------------------
def door(p, x, z, w, h, color=TEAL, y=0.0, glass=None, rim=CREAM, letters=True, tile=True):
    """A panelled door, shut."""
    frame(p, x, z, w, h, 0.2, 0.13, rim, y, open_=True)
    p.sheet(rect(w, h, x, z), color, t=0.05, mat=CARD, bevel=0.0).move(0, y - 0.05, 0)
    for zz, hh in ((0.09, 0.32), (0.50, 0.40)):
        if glass and zz > 0.4:
            frame(p, x, z + h * zz, w * 0.62, h * hh, 0.09, 0.05, shade(color, 1.18), y - 0.05)
            k = p.rng.randint(0, 60)
            p.panel(w * 0.62, h * hh, WINDOW, glass, x, y - 0.075, z + h * zz, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)))
        else:
            p.sheet(rect(w * 0.66, h * hh, x, z + h * zz), shade(color, 1.12), t=0.045, mat=CARD, bevel=0.02).move(0, y - 0.095, 0)
    p.ball(0.075, BRASS, 7, 5, TIN).move(x + w * 0.40, y - 0.16, z + h * 0.44)
    if letters:
        p.box(0.52, 0.04, 0.13, BRASS, mat=TIN, bottom=True).move(x, y - 0.07, z + h * 0.445)
        p.panel(0.40, 0.045, PLASTIC, "#141020", x, y - 0.096, z + h * 0.445 + 0.045)
    return p


def shutter(p, x0, x1, z0, z1, color=STEEL, y=0.0, slat=0.32, hem=None, mat=TIN):
    """A roller shutter, let down to z0."""
    prof = []
    n = max(1, round((z1 - z0) / slat))
    s = (z1 - z0) / n
    for i in range(n):
        c = shade(color, 1.0 if i % 2 else 0.9)
        if i == 0 and hem:
            c = hem
        prof += [(y, z0 + s * i, shade(color, 0.45), mat), (y - 0.05, z0 + s * i + s * 0.14, c, mat), (y - 0.05, z0 + s * i + s * 0.86, shade(color, 0.7), mat)]
    prof.append((y, z1))
    ext(p, prof, x0, x1, color, mat, ends=False)
    return p


def sack(p, x, y, z, r=0.8, h=1.3, color="#b9a37c", lean=0.0, turn=0.0, tag=None):
    """A mail bag, tied up."""
    m = p.mark()
    lathe(p, [(0, 0), (r * 0.72, 0.02), (r, h * 0.22), (r * 0.98, h * 0.50), (r * 0.62, h * 0.78), (r * 0.20, h * 0.90, shade(color, 0.8)), (r * 0.36, h * 1.04), (r * 0.10, h * 0.98)], 10, color, DENIM, crease=75)
    r_ = p.rng
    crumple(p, lambda c: c + Vector((r_.uniform(-1, 1), r_.uniform(-1, 1), r_.uniform(-0.5, 0.5))) * r * 0.05)
    p.tube(r * 0.26, 0.07, CORAL, 7, mat=KNIT, open_=True).move(0, 0, h * 0.87)
    if tag:
        wrapped(p, tag, 0, 0, h * 0.40, r * 0.97, r * 0.62, -90, on=color, n=4, out=0.03)
    p.group(m)
    if lean:
        p.turn(lean, "X")
    return p.turn(turn, "Z").move(x, y, z)


def loose_letters(p, pts, z=0.02, seed=3):
    """Letters that lie about on the floor. pts: (x, y)."""
    r = random.Random(seed)
    for x, y in pts:
        laid(p, r.choice(("env_a", "env_b", "env_c", "env_d")), x, y, z + r.uniform(0, 0.012), r.uniform(0.5, 0.62), r.uniform(0, 360))
    return p


def slats(p, id, color=LOLLY, labels=(), rows=4, lid=True, t=0.09, brace=True):
    """A wooden crate for a solid of the plan: boards on every side, posts, a brace, screws."""
    q = plan.P.solids[id]
    (x, y, z), (w, d, h) = q["at"], q["size"]
    m = p.mark()
    for a, yw, at_ in ((w, 180, (0, -d / 2)), (d, -90, (w / 2, 0)), (w, 0, (0, d / 2)), (d, 90, (-w / 2, 0))):
        k = p.mark()
        for i in range(rows):
            hh = h / rows
            p.sheet(rect(a - 0.02, hh, 0, hh * i), shade(color, p.rng.uniform(0.80, 1.10)), t=t, mat=WOOD, bevel=0.035).move(0, 0.05, 0)
        for s in (-1, 1):
            p.sheet(rect(0.22, h - 0.02, s * (a / 2 - 0.13), 0.01), shade(color, 0.86), t=0.05, mat=WOOD, bevel=0.015, turned=True)
            studs(p, [(s * (a / 2 - 0.13), h * (i + 0.5) / rows) for i in range(rows)], 0.035, IRON)
        if brace:
            l = math.hypot(a - 0.5, h - 0.2)
            p.sheet(rect(l, 0.2, 0, -0.1), shade(color, 0.92), t=0.045, mat=WOOD, bevel=0.012).turn(-math.degrees(math.atan2(h - 0.2, a - 0.5)), "Y").move(0, -0.002, h / 2)
        p.group(k).face(yw, *at_)
    if lid:
        n = max(3, round(w / 0.45))
        for i in range(n):
            p.sheet(rect(w / n, d, -w / 2 + w * (i + 0.5) / n, -d / 2), shade(color, p.rng.uniform(0.86, 1.12)), t=0.07, mat=WOOD, bevel=0.025, turned=True).lay(0, 0, h)
    for side, name, u, v, size, *deg in labels:
        a, yw, at_ = {"s": (w, 180, (0, -d / 2)), "e": (d, -90, (w / 2, 0)), "n": (w, 0, (0, d / 2)), "w": (d, 90, (-w / 2, 0))}[side]
        k = p.mark()
        board(p, name, u * a / 2, h / 2 + v * h / 2, size, 0.0, CREAM, 0.04, deg[0] if deg else 0.0, 0.03)
        p.group(k).face(yw, *at_)
    return p.group(m).turn(q["yaw"], "Z").move(x, y, z - h / 2)


# =====================================================================================================================================
# whatever drives: whole from every side, nose to the audience, standing on the road under its middle
# =====================================================================================================================================
def rubber_wheel(p, x, y, z=0.75, r=0.75, w=0.5, a=CORAL, b=CREAM, n=16):
    """The same from both sides, its axle along x."""
    k, h = r / 0.75, w / 0.5
    half = [(0.0, 0.27, BRASS, TIN), (0.12, 0.27, BRASS, TIN), (0.17, 0.21, a, PLASTIC), (0.41, 0.14, b, PLASTIC), (0.47, 0.25, SOOT, PLASTIC), (0.70, 0.23, SOOT, PLASTIC), (0.75, 0.14, "#4a4258", PLASTIC)]
    lathe(p, [(q[0] * k, -q[1] * h, q[2], q[3]) for q in half] + [(q[0] * k, q[1] * h, c, m) for q, (c, m) in zip(half[::-1], [(SOOT, PLASTIC), (SOOT, PLASTIC), (b, PLASTIC), (a, PLASTIC), (BRASS, TIN), (BRASS, TIN), (BRASS, TIN)])], n, SOOT, PLASTIC, crease=30)
    return p.turn(90, "Y").move(x, y, z)


def lorry_wheel():
    p = R(101)
    rubber_wheel(p, 0, 0, 0)
    for s in (-1, 1):                                             # five screws, so that one sees it turn
        k = p.mark()
        for i in range(5):
            q = math.tau * i / 5
            stud(p, math.cos(q) * 0.29, math.sin(q) * 0.29, 0.055, STEEL, 0.0, 5)
        p.group(k).turn(90 * s, "Z").move(s * 0.18, 0, 0)
    return p


def arched(x0, x1, z0, z1, wheels, r=0.92, wz=0.75, n=8):
    """The outline of a flank with cut-outs for its wheels."""
    out = [(x0, z1), (x0, z0)]
    for c in sorted(wheels):
        a = math.asin(max(-1.0, min(1.0, (z0 - wz) / r)))
        out += [(c + math.cos(math.pi - a - (math.pi - 2 * a) * i / n) * r, wz + math.sin(math.pi - a - (math.pi - 2 * a) * i / n) * r) for i in range(n + 1)]
    return out + [(x1, z0), (x1, z1)]


def wells(p, s, wheels, r=0.92, z0=0.9, y=0.10):
    """It is dark behind a wheel."""
    for q in wheels:
        p.panel(2 * r + 0.1, r + 0.5, PLASTIC, "#100d1a", s * q, y, z0)
    return p


def flanks(p, hw, fn):
    """Both flanks: fn(s) builds one facing the audience, s * x runs towards the tail."""
    for s in (1, -1):
        m = p.mark()
        fn(s)
        p.group(m).face(-90 if s > 0 else 90, s * hw, 0)
    return p


def cork_driver(p, x, y, z, s=1.0, cap_col=NAVY, iris="#2f8f6a", yaw=180.0):
    """Head of cork, postman's cap, gloves. Looks where he drives, his eyes look at you."""
    m = p.mark()
    spun(p, [(0, 0), (0.30, 0, "#b98a58", CORK), (0.36, 0.56, "#c99c68", CORK), (0.32, 0.66, "#c99c68", CORK), (0, 0.66, "#c99c68", CORK)], 12)
    ball_eye(p, 0.15, 0.36, 0.15, -0.30, iris, 12, 2)
    ball_eye(p, -0.15, 0.38, 0.125, -0.30, iris, 12, 2)
    spun(p, [(0.35, 0.56), (0.42, 0.70, cap_col, DENIM), (0.40, 0.82, cap_col, DENIM), (0, 0.86, cap_col, DENIM)], 12)
    p.sheet(circle(0.30, 10, 0, 0, sq=0.62), SOOT, t=0.04, mat=PLASTIC, back=True).turn(80, "X").move(0, -0.38, 0.60)
    for q in (-1, 1):
        p.ball(0.12, CREAM, 6, 4, KNIT).move(q * 0.34, -0.55, -0.12)
    return p.group(m).size(s).face(yaw, x, y, z)


def cab(p, w, y0, d, z0, zn, z1, color, trim=CREAM, wheel=None, cap_col=NAVY, beams=True, nose=0.0, glass="#253050"):
    """The front of a lorry: bumper, grille, lamps, an open window and somebody at the wheel. y0: its nose, zn: the lower edge of the
    window, z1: the roof. wheel: where along y its axle lies."""
    hw = w / 2
    ext(p, [(y0 + 0.16, z0, IRON, TIN), (y0 - 0.08, z0 + 0.02, STEEL, TIN), (y0 - 0.12, z0 + 0.10, STEEL, TIN), (y0 - 0.12, z0 + 0.26, STEEL, TIN), (y0 + 0.02, z0 + 0.32, color, PLASTIC),
            (y0 - nose, zn - 0.5, color, PLASTIC), (y0 - nose + 0.08, zn - 0.14, color, PLASTIC), (y0 + 0.26, zn, shade(color, 1.1), PLASTIC), (y0 + d, zn)], -hw, hw, color, PLASTIC, ends=False)
    # flanks below the window, a door drawn on each
    def flank(s):
        p.sheet([(s * q, z) for q, z in arched(y0 + 0.02, y0 + d, z0 + 0.1, zn, [wheel] if wheel is not None else [])], color, t=0.1, mat=PLASTIC, bevel=0.03)
        if wheel is not None:
            wells(p, s, (wheel,), z0=z0 + 0.1, y=0.09)
        a, b = y0 + 0.5, y0 + d - 0.18
        q = [(a, zn - 0.02), (a, z0 + 0.55), (b, z0 + 0.55), (b, zn - 0.02)]
        p.band([(s * u, v) for u, v in q], 0.035, shade(color, 0.55), y=-0.012, closed=False)
        p.box(0.24, 0.07, 0.06, STEEL, mat=TIN, bottom=True).move(s * (b - 0.24), -0.05, zn - 0.36)
        p.sheet(rect(0.17, z1 - zn + 0.02, s * (y0 + d - 0.09), zn - 0.01), color, t=0.1, mat=PLASTIC, bevel=0.03)
        p.band([(s * (y0 + 0.3), zn), (s * (y0 + d - 0.17), zn), (s * (y0 + d - 0.17), z1 - 0.04), (s * (y0 + 0.62), z1 - 0.04)], 0.06, trim, y=-0.015)
    flanks(p, hw, flank)
    for s in (-1, 1):                                              # pillars
        p.stick((s * (hw - 0.05), y0 + 0.26, zn - 0.02), (s * (hw - 0.05), y0 + 0.60, z1 + 0.02), 0.075, trim, 4, PLASTIC)
    ext(p, [(y0 + 0.62, z1 - 0.04), (y0 + 0.36, z1 - 0.03, trim, PLASTIC), (y0 + 0.30, z1 + 0.06, color, PLASTIC), (y0 + 0.42, z1 + 0.20, color, PLASTIC), (y0 + 0.75, z1 + 0.27, color, PLASTIC), (y0 + d, z1 + 0.27)], -hw - 0.03, hw + 0.03, color, PLASTIC)
    p._quad((-hw - 0.03, y0 + d, z1 - 0.035), (w + 0.06, 0, 0), (0, 0.62 - d, 0), shade(color, 0.5), PLASTIC)
    recess(p, -hw + 0.04, hw - 0.04, zn + 0.005, z1 - 0.03, d - 0.34, "#4b3a52", "#2a2236", "#2f2740", PAPER, y0 + 0.3)
    cork_driver(p, -hw * 0.42, y0 + 0.95, zn + 0.16, min(1.0, (z1 - zn) / 1.1), cap_col)
    k = p.mark()
    p.wire(circle(0.24, 12), 0.03, SOOT, PLASTIC, closed=True, k=4).turn(-55, "X").move(-hw * 0.42, y0 + 0.44, zn + 0.16)
    p.group(k)
    # the face of it
    gz = z0 + 0.42
    p.sheet(rrect(w * 0.44, zn - 0.5 - gz + 0.12, 0.1, 0, gz, n=2), trim, t=0.06, mat=TIN, bevel=0.02).move(0, y0 - nose * 0.5 - 0.055, 0)
    n = 5
    for i in range(n):
        p.box(w * 0.38, 0.05, 0.05, IRON, mat=TIN).move(0, y0 - nose * 0.5 - 0.085, gz + 0.09 + (zn - 0.62 - gz) * i / (n - 0.4))
    for s in (-1, 1):
        x, z = s * hw * 0.70, gz + 0.30
        lathe(p, [(0.27, -0.05), (0.29, 0.06), (0.27, 0.16), (0.23, 0.17)], 12, STEEL, TIN).turn(90, "X").move(x, y0 - nose * 0.4, z)
        p.sheet(circle(0.235, 12, x, z), "#ffedc2", t=0, mat=NEON).move(0, y0 - nose * 0.4 - 0.155, 0)
        p.halo(x, z, 0.95, "#ffe2a8", y0 - nose * 0.4 - 0.2, power=0.8)
        if beams:
            beam(p, (x, y0 - 0.25, z), (x + s * 0.35, y0 - 6.5, z - 0.6), 0.22, 1.35, "#ffe2a8", 0.34)
        p.box(0.10, 0.18, 0.42, SOOT, mat=PLASTIC, bottom=True).move(s * (hw + 0.10), y0 + 0.42, zn + 0.22)                     # mirrors
        glim(p, s * (hw * 0.9), y0 + 0.5, z1 + 0.32, 0.05, AMBER, 5)
    p.sheet(rect(0.7, 0.2, 0, z0 + 0.09), CREAM, t=0.02, mat=PAPER).move(0, y0 - 0.15, 0)
    steady(p)
    return p


def under(p, w, y0, y1, z=0.62, h=0.34, color=SOOT):
    """What carries it all: two beams, axles nobody sees."""
    p.box(w * 0.72, y1 - y0, h, color, mat=PLASTIC, bottom=True).move(0, (y0 + y1) / 2, z)
    return p


def tail(p, w, y1, z=0.92, lamps=True):
    """Rear lamps, a bar and a number plate."""
    k = p.mark()
    p.box(w * 0.96, 0.14, 0.18, STEEL, mat=TIN, bottom=True).move(0, -0.07, z - 0.30)
    for s in (-1, 1):
        p.sheet(rrect(0.16, 0.34, 0.06, s * (w / 2 - 0.16), z, n=1), "#ff3a2a", t=0.05, mat=NEON).move(0, -0.055, 0)
        p.halo(s * (w / 2 - 0.16), z + 0.17, 0.65, "#ff3a2a", -0.1, power=0.6)
    p.sheet(rect(0.62, 0.2, 0, z - 0.02), CREAM, t=0.02, mat=PAPER).move(0, -0.02, 0)
    steady(p.group(k))
    return p.face(0, 0, y1)


def airmail_band(p, x0, x1, z, h=0.26, y=-0.012, step=0.42):
    """The striped rim of an airmail letter."""
    k = max(1, round((x1 - x0) / step))
    s = (x1 - x0) / k
    for i in range(k):
        a = x0 + s * i
        c = ("#cf4a3a", CREAM, "#3563b8", CREAM)[i % 4]
        if c != CREAM:
            p.poly([(a, y, z), (a + s, y, z), (a + s + h * 0.6, y, z + h), (a + h * 0.6, y, z + h)], c, PAPER)
    return p


def lorry_a():
    """The parcel van: a cab, and behind it one big parcel, string and all."""
    p = R(102)
    L, w = 8.4, 2.7
    under(p, 2.6, -L / 2 + 0.5, L / 2)
    cab(p, w, -L / 2, 2.3, 0.5, 2.0, 3.0, CORAL, CREAM, -L / 2 + 1.35, NAVY)
    y0, y1, z0, z1 = -L / 2 + 2.42, L / 2, 0.98, 3.75
    kr = "#c99a55"

    def side(s):
        p.sheet([(s * q, z) for q, z in arched(y0, y1, z0, z1, [2.55], 0.95)], kr, t=0.12, bevel=0.04)
        m = (y0 + y1) / 2
        p.band([(s * y0, 2.1), (s * y1, 2.1)], 0.09, CREAM, y=-0.02, closed=False, mat=KNIT)
        p.band([(s * m, z0), (s * m, z1)], 0.09, CREAM, y=-0.024, closed=False, mat=KNIT)
        p.printed("address", s * (m - 1.4), 2.9, 1.25, -0.02, 2 * s, kr)
        p.printed("fragile", s * (m + 1.5), 3.0, 0.7, -0.02, -3, kr)
        p.printed("this_way_up", s * (m + 1.3), 1.55, 0.95, -0.02, 180, kr)
        p.printed("stamp_moon", s * (m - 1.3), 1.55, 0.8, -0.02, 5, kr)
    flanks(p, 1.42, side)
    for yw, y in ((180, y0), (0, y1)):
        k = p.mark()
        p.sheet(rect(2.84, z1 - z0, 0, z0), shade(kr, 0.95), t=0.12, bevel=0.04)
        if yw == 0:
            p.band([(0, z0), (0, z1)], 0.05, shade(kr, 0.55), y=-0.015, closed=False)
            p.tape((0, 2.7), (0, z1), 0.42, "#e2bf8c", y=-0.02)
            p.printed("par_avion", -0.68, 2.6, 0.5, -0.02, 5, kr)
            p.printed("postmark", 0.7, 1.9, 0.75, -0.02, -8, kr)
        p.group(k).face(yw, 0, y)
    p.sheet(rect(2.84, y1 - y0, 0, y0), shade(kr, 1.08), t=0.1, bevel=0.04).lay(0, 0, z1 + 0.02)
    p._quad((-1.4, y1, z0), (2.8, 0, 0), (0, y0 - y1, 0), shade(kr, 0.5), CARD)
    for x, y, a, b, h, c in ((-0.5, -0.6, 1.2, 0.9, 0.55, SAND), (0.65, 0.3, 0.8, 1.1, 0.4, TEAL), (-0.3, 1.7, 1.4, 1.0, 0.35, ROSE)):        # what did not fit in
        parcel(p, x, y, z1 + 0.02, a, b, h, c, p.rng.uniform(-14, 14))
    tail(p, 2.7, y1 + 0.02)
    return p


def roll_of_tape(p, x, y, z, r, w, color="#d9a95c", core=KRAFT, label=True, n=26):
    """A roll of tape as high as a man, its axle along x."""
    k = p.mark()
    lathe(p, [(r * 0.50, -w / 2, shade(color, 1.18), PLASTIC), (r, -w / 2, color, TAPE), (r, w / 2, shade(color, 1.18), PLASTIC), (r * 0.50, w / 2, core, CARD), (r * 0.44, w / 2, shade(core, 0.7), CARD), (r * 0.44, -w / 2, core, CARD), (r * 0.50, -w / 2)], n, color, TAPE)
    p.turn(90, "Y").move(x, y, z)
    for s in (-1, 1):
        for q in (0.62, 0.74, 0.86):                 # one sees how much is left
            p.band(circle(r * q, n, 0, 0), 0.02, shade(color, 0.8), y=0)
            p.face(-90 * s, x + s * (w / 2 + 0.012), y, z)
        if label:
            p.printed("tape_label", 0, 0, r * 0.86, 0).face(-90 * s, x + s * (w / 2 - 0.02), y, z)
            p.sheet(circle(r * 0.45, 14), TEAL, t=0, mat=PAPER).face(-90 * s, x + s * (w / 2 - 0.04), y, z)
    return p.group(k)


def lorry_b():
    """The tape lorry: two rolls, one amber, one clear, and an end that flaps because nobody ever finds it."""
    p = R(103)
    L, w = 8.8, 2.7
    under(p, 2.6, -L / 2 + 0.5, L / 2)
    cab(p, w, -L / 2, 2.2, 0.5, 1.95, 2.95, TEAL, CREAM, -L / 2 + 1.3, MUST, nose=0.22)
    y0, y1 = -L / 2 + 2.3, L / 2
    p.box(2.84, y1 - y0, 0.2, LOLLY, mat=WOOD, bottom=True).move(0, (y0 + y1) / 2, 0.98)

    def side(s):
        p.sheet([(s * q, z) for q, z in arched(y0, y1, 0.72, 1.24, [2.65], 0.95)], MUST, t=0.08, mat=PLASTIC, bevel=0.025)
        p.printed("hazard", s * (y0 + 1.1), 1.0, 0.24, -0.015, 0, MUST, w=1.9)
    flanks(p, 1.42, side)
    roll_of_tape(p, 0, y0 + 1.62, 2.52, 1.38, 2.3, "#dba552")
    roll_of_tape(p, 0, y0 + 4.52, 2.40, 1.26, 2.3, "#9fc7c9", core="#b98a58")
    for y in (y0 + 0.25, y0 + 3.05, y1 - 0.3):                     # wedges
        p.box(2.5, 0.5, 0.34, shade(LOLLY, 0.8), mat=WOOD).move(0, y, 1.18)
    p.strip([(0, 0), (0.55, 0.12), (1.0, -0.12), (1.5, 0.05)], 1.7, "#e0b066", 0.02, TAPE).turn(90, "Z").move(0.85, y0 + 1.6, 3.93)
    for y in (y0 + 1.62, y0 + 4.52):                                # a strap over each
        r = 1.42 if y < 0 else 1.30
        zc = 2.52 if y < 0 else 2.40
        p.wire([(0.5, y + math.cos(a) * r, zc + math.sin(a) * r) for a in [math.pi * i / 12 for i in range(13)]], 0.05, CORAL, KNIT, k=4)
    tail(p, 2.7, y1 + 0.02)
    return p


def lorry_c():
    """The one that carries a single letter."""
    p = R(104)
    L, w = 8.9, 2.6
    under(p, 2.5, -L / 2 + 0.5, L / 2)
    cab(p, w, -L / 2, 2.1, 0.5, 1.9, 2.85, "#4a63a8", CREAM, -L / 2 + 1.25, CORAL)
    y0, y1 = -L / 2 + 2.2, L / 2
    p.box(2.7, y1 - y0, 0.2, LOLLY, mat=WOOD, bottom=True).move(0, (y0 + y1) / 2, 0.98)

    def side(s):
        p.sheet([(s * q, z) for q, z in arched(y0, y1, 0.72, 1.24, [2.75], 0.95)], "#4a63a8", t=0.08, mat=PLASTIC, bevel=0.025)
        airmail_band(p, min(s * (y0 + 0.1), s * (y1 - 0.2)), max(s * (y0 + 0.1), s * (y1 - 0.2)), 1.02, 0.15)
    flanks(p, 1.35, side)
    lw, lh, m = 6.3, 2.52, (y0 + y1) / 2 + 0.05

    def letter(s):
        p.sheet(rect(lw, lh, s * m, 1.22), "#f3e8cf", t=0.13, mat=PAPER, bevel=0.03)
        p.printed("big_letter", s * m, 1.22 + lh / 2, lh - 0.06, -0.018, 0, "#f3e8cf", w=lw - 0.08)
    flanks(p, 0.13, letter)
    for y in (m - 2.2, m + 2.2):                                    # two clothes pegs hold it
        for s in (-1, 1):
            k = p.mark()
            p.sheet([(-0.22, 0), (0.22, 0), (0.24, 1.0), (0.13, 1.75), (-0.13, 1.75), (-0.24, 1.0)], shade(LOLLY, 0.95), t=0.18, mat=WOOD, bevel=0.04, back=True)
            p.group(k).turn(-7, "X").face(-90 * s, s * 0.44, y, 1.16)
        p.wire([(-0.5, y, 2.0), (0.0, y, 2.12), (0.5, y, 2.0)], 0.05, STEEL, TIN, k=5)
    tail(p, 2.6, y1 + 0.02)
    return p


# how the game puts wheels under them (metres from the middle of the lorry: how far to the side, where along the lorry, nose = -)
RIG = {"lorries": {"lorry_a": {"length": 8.4, "track": 1.12, "axles": [-2.85, 2.55]}, "lorry_b": {"length": 8.8, "track": 1.12, "axles": [-3.10, 2.65]},
                   "lorry_c": {"length": 8.9, "track": 1.08, "axles": [-3.20, 2.75]}, "wheel": {"piece": "lorry_wheel", "radius": 0.75}}}


def dock_lorry():
    """The mail lorry, parked, its doors open: it is still warm in there."""
    x0, x1, y0, y1, _, top = solid("dock.lorry")
    L, w = x1 - x0 - 1.95, y1 - y0 - 0.12                            # its open doors need the rest of the room it has in the plan
    hw = w / 2
    cx, cy = x1 - L / 2, (y0 + y1) / 2
    a, b = -L / 2 + 2.8, L / 2                                       # the box behind the cab
    z0, z1 = 1.25, top - 0.15
    c = "#2f3c78"
    p = R(111)
    under(p, w, -L / 2 + 0.5, L / 2 - 0.1, 0.8, 0.4)
    cab(p, w - 0.1, -L / 2, 2.8, 0.55, 2.45, 3.75, "#cf5f4a", CREAM, -L / 2 + 1.6, NAVY, beams=False, nose=0.15)
    for y in (-L / 2 + 1.6, 1.0, 2.75):
        for s in (-1, 1):
            rubber_wheel(p, s * (hw - 0.32), y, 0.82, 0.82, 0.6)
    yield whole(p).face(-90, cx, cy)
    p = R(112)

    def side(s):
        p.sheet([(s * q, z) for q, z in arched(a, b, 1.0, z1, [1.0, 2.75], 0.9, 0.82)], c, t=0.14, bevel=0.05)
        wells(p, s, (1.0, 2.75), 0.9, 1.0)
        lo, hi = min(s * a, s * b) + 0.12, max(s * a, s * b) - 0.12
        p.decal(rect(hi - lo, 0.42, (lo + hi) / 2, 2.0), CREAM, PAPER, y=-0.015)
        airmail_band(p, lo, hi - 0.1, 2.06, 0.3, -0.03)
        m = s * (a + b) / 2
        p.printed("night_post_light", m, 3.55, 1.36, -0.02, 0, c)
        for q in (a + 0.12, b - 0.12):
            p.sheet(rect(0.2, z1 - 1.05, s * q, 1.0), CREAM, t=0.05, mat=TIN, bevel=0.015).move(0, -0.05, 0)
        p.sheet(rect(hi - lo + 0.24, 0.2, m, z1 - 0.2), CREAM, t=0.06, mat=TIN, bevel=0.02).move(0, -0.06, 0)
        if s < 0:                                                    # the flank one walks past
            p.digits(3, m + 2.2, 2.68, 0.5, -0.02, c)
    flanks(p, hw, side)
    k = p.mark()                                                     # towards the cab
    p.sheet(rect(w, z1 - 1.0, 0, 1.0), shade(c, 0.9), t=0.14, bevel=0.05)
    p.group(k).face(180, 0, a)
    p.sheet(rect(w + 0.1, b - a + 0.1, 0, a - 0.05), CREAM, t=0.14, mat=TIN, bevel=0.05).lay(0, 0, top)
    for i in range(5):
        p.box(w, 0.14, 0.07, shade(CREAM, 0.85), mat=TIN).move(0, a + 0.6 + i * 1.2, top - 0.01)
    # inside
    k = p.mark()
    recess(p, -hw + 0.12, hw - 0.12, z0, z1 - 0.05, min(5.7, b - a - 0.2), "#d6b27c", "#a67c4a", "#b8946a")
    tube(p, [(-1.1, 1.2, z1 - 0.25), (1.1, 1.2, z1 - 0.25)], "#ffd08a", 0.055, 7)
    tube(p, [(-1.1, 4.0, z1 - 0.25), (1.1, 4.0, z1 - 0.25)], "#ffd08a", 0.055, 7)
    r = random.Random(9)
    for x, y, q, h, col in ((-1.15, 4.2, 1.3, 1.5, KRAFT), (0.3, 4.9, 1.4, 1.1, SAND), (1.3, 4.2, 1.0, 1.9, TEAL), (0.2, 4.6, 1.1, 2.2, KRAFT), (-1.2, 3.1, 1.0, 0.9, ROSE), (1.25, 2.8, 1.1, 0.8, KRAFT)):
        parcel(p, x, y, z0, q, q, h, col, r.uniform(-8, 8), labels=(("s", r.choice(("fragile", "address", "stamp_moon", "par_avion")), 0, 0, min(h, q) * 0.38),))
    letters_heap(p, -0.1, 1.35, z0 - 0.05, 1.55, 1.15, 52, 12)
    p.group(k).face(0, 0, b)
    yield whole(p).face(-90, cx, cy)
    p = R(113)
    for s in (-1, 1):                                                # its doors stand wide open
        k = p.mark()
        p.sheet(rect(hw - 0.02, z1 - 1.1, (hw - 0.02) / 2 * s, 1.1), c, t=0.09, bevel=0.03, back=True)
        p.band(offset(rect(hw - 0.3, z1 - 1.4, (hw - 0.02) / 2 * s, 1.25), 0), 0.05, CREAM, y=-0.015)
        p.printed("stamp_moon", s * hw / 2, 3.3, 1.1, -0.02, 6 * s, c)
        p.group(k).turn(-s * 82, "Z").move(s * (hw - 0.02), 0, 0)     # hinged at the corner, swung back towards the flank
    whole(p).face(0, 0, b + 0.04)
    letters_heap(p, 0.2, b + 0.9, 0, 1.25, 0.55, 40, 21)                # what could not wait
    k = p.mark()
    tail(p, w, 0, 1.0)
    p.group(k).move(0, b + 0.02, 0)
    yield whole(p).face(-90, cx, cy)


# =====================================================================================================================================
# the dock: the back door of the post office
# =====================================================================================================================================
DN, DE, DS, DW = (-46, 12, -18, 12), (-18, 12, -18, -14), (-18, -14, -46, -14), (-46, -14, -46, 12)


def dock_box():
    """The parcel one arrives in, without its front: 3.4 by 3.4 and 3.6 high inside."""
    x, y, z = mark_at("dock.parcel")[:3]
    w, h, t = 3.4, 3.6, 0.14
    p = R(5)
    kr = "#cda25f"
    for s in (-1, 1):                                             # side walls: inside and outside
        k = p.mark()
        p.sheet(rect(w + 0.02, h + 0.1, 0, -0.02), shade(kr, 0.97 if s < 0 else 1.03), t=t, bevel=0.03).move(0, -t, 0)
        p.sheet(rect(w + 0.02, h + 0.1, 0, -0.02), kr, t=0, bevel=0).turn(180, "Z").move(0, 0.001, 0)
        p.group(k)
        # outside looks north and south
        p.turn(0 if s < 0 else 180, "Z").move(0, s * w / 2, 0)
    k = p.mark()
    p.sheet(rect(w + 2 * t, h + 0.1, 0, -0.02), shade(kr, 0.92), t=t, bevel=0.03).move(0, -t, 0)          # the back
    p.sheet(rect(w + 2 * t, h + 0.1, 0, -0.02), shade(kr, 1.02), t=0, bevel=0).turn(180, "Z").move(0, 0.001, 0)
    p.group(k).turn(-90, "Z").move(-w / 2, 0, 0)
    p.sheet(rect(w, w, 0, -w / 2), shade(kr, 0.92), t=0).lay(0, 0, 0.02)                                            # floor
    for s in (-1, 1):                                             # the lid: two flaps
        p.sheet(rect(w + 0.1, w / 2 + t - 0.01, 0, 0), shade(kr, 1.05), t=t, bevel=0.03).lay(0, 0.01 if s > 0 else -w / 2 - t, h + 0.1 + t)
        p.sheet(rect(w + 0.1, w / 2 + t - 0.01, 0, 0), shade(kr, 0.95), t=0).hang(0, w / 2 + t if s > 0 else -0.01, h + 0.098)
    whole(p).move(x, y, z)
    yield p
    # what is on it and in it
    p = R(6)
    tp = "#e2bf8c"
    for s in (-1, 1):                                             # tape over the corners inside
        k = p.mark()
        p.tape((0, 0.05), (0, h - 0.05), 0.5, tp, y=0)
        p.group(k).turn(90 - s * 45, "Z").move(-w / 2 + 0.10, s * (w / 2 - 0.10), 0)
    k = p.mark()
    p.tape((-w / 2, 0), (w / 2, 0), 0.42, tp, y=0)
    p.group(k).hang(0, 0, h + 0.085)
    p.printed("this_way_up", -0.75, 1.1, 1.0, 0, 180, kr).face(180, 0, w / 2 - 0.012, 0)                    # north wall, seen from inside
    p.printed("fragile", 0.35, 2.9, 0.5, 0, 184, kr).face(180, 0, w / 2 - 0.012, 0)
    p.printed("chalk_tally", 0.2, 2.3, 0.62, 0, -4, kr).face(0, 0, -w / 2 + 0.012, 0)
    p.printed("chalk_tally", 0.3, 1.6, 0.62, 0, 3, kr).face(0, 0, -w / 2 + 0.012, 0)
    p.printed("chalk_moon_face", -0.95, 2.0, 0.9, 0, 6, kr).face(0, 0, -w / 2 + 0.012, 0)
    r = random.Random(4)                                          # tissue paper, slept in
    for i in range(9):
        a = r.uniform(0, math.tau)
        q = r.uniform(0.9, 1.45)
        p.ball(r.uniform(0.28, 0.5), ("#f3e4ea", "#e6d3e4", "#f7ecd9")[i % 3], 7, 4, PAPER, squash=0.45)
        crumple(p, lambda c: c * (1 + r.uniform(-0.25, 0.25)), sharp=True)
        p.move(-0.15 + math.cos(a) * q * 0.9, math.sin(a) * q, 0.12)
    # outside
    p.printed("address", 0.2, 2.2, 1.3, 0, 3, kr).face(180, 0, -w / 2 - t - 0.02, 0)
    p.printed("fragile", -0.2, 0.9, 0.55, 0, -5, kr).face(180, 0, -w / 2 - t - 0.02, 0)
    p.printed("this_way_up", 0.6, 1.5, 1.3, 0, 180, kr).face(0, 0, w / 2 + t + 0.02, 0)
    p.printed("par_avion", -0.9, 2.7, 0.5, 0, 6, kr).face(0, 0, w / 2 + t + 0.02, 0)
    p.printed("postmark", 0.4, 2.5, 0.9, 0, -8, kr).face(90, -w / 2 - t - 0.02, 0, 0)
    for yw, a in ((180, (0, -w / 2 - t - 0.012)), (0, (0, w / 2 + t + 0.012)), (90, (-w / 2 - t - 0.012, 0))):
        k = p.mark()
        p.tape((0, h - 0.7), (0, h + 0.1), 0.5, tp, y=0)
        p.group(k).face(yw, *a)
    k = p.mark()
    p.tape((-w / 2, 0), (w / 2, 0), 0.5, tp, y=0)
    p.group(k).lay(0, 0, h + 0.26)
    whole(p).move(x, y, z)
    yield p


def box_front():
    """The front of that parcel. Origin: middle of its lower edge; its outside looks at us. It falls forward and is walked on."""
    p = R(7)
    w, h, t = 3.4, 3.6, 0.12
    kr = "#cda25f"
    air = [circle(0.075, 10, x, z) for x, z in ((-0.34, 2.72), (-0.17, 2.56), (0.0, 2.72), (0.17, 2.56), (0.34, 2.72))]
    p.sheet(rect(w - 0.02, h, 0, 0), kr, t=t, bevel=0.03, holes=air)
    p.sheet(rect(w - 0.02, h, 0, 0), shade(kr, 1.02), t=0, holes=air).turn(180, "Z").move(0, t + 0.001, 0)
    p.printed("address", 0.35, 1.55, 1.35, -0.02, 2, kr)
    p.printed("fragile", -0.4, 0.5, 0.5, -0.02, -2, kr)
    p.tape((0, h - 0.55), (0, h), 0.5, "#e2bf8c", y=-0.012)
    k = p.mark()                                                  # the inside: somebody drew a way out
    p.printed("chalk_door", 0.0, 1.35, 2.3, 0, 0, kr)
    p.printed("chalk_tally", -1.2, 2.9, 0.4, 0, 5, kr)
    for s in (-1, 1):
        p.tape((s * (w / 2 - 0.12), 0.1), (s * (w / 2 - 0.12), h - 0.1), 0.42, "#e2bf8c", y=0.004)
    p.group(k).turn(180, "Z").move(0, t + 0.014, 0)
    return p


def dock_floor():
    p = R(11)
    flooring(p, -38.1, -16.95, -14.1, 12.1, 0, SLATE, tile=5.2, dirt=0.05)
    yield p
    p = R(12)
    for y in (-4.3, 0.5):                                         # from the steps to the gate
        line_on_floor(p, "worn_yellow", (-34.6, y), (-18.6, y), 0.26)
    for x in (-30.6, -25.4, -21.2):
        for s in (-1, 1):
            line_on_floor(p, "worn_yellow", (x, -1.9 + s * 1.0), (x + 1.0, -1.9 + s * 0.12), 0.34, 0.014)
    for a, b in (((-33.4, -8.4), (-20.6, -8.4)), ((-33.4, -13.6), (-33.4, -8.4)), ((-20.6, -13.6), (-20.6, -8.4))):       # the lorry's own place
        line_on_floor(p, "worn_yellow", a, b, 0.26)
    line_on_floor(p, "worn_yellow", (-36.4, 6.4), (-24.4, 6.4), 0.2)
    line_on_floor(p, "tyres", (-34.2, -7.0), (-18.4, -2.6), 1.1, 0.010, 7)
    line_on_floor(p, "tyres", (-33.8, -5.6), (-18.4, -0.9), 1.1, 0.011, 7)
    p.digits(1, 0, 0, 1.6, 0, SLATE).lay(-35.0, -11.2, 0.012, -90)
    # a drain
    p.sheet(circle(0.62, 16), "#17142a", t=0, mat=PLASTIC).lay(-28.4, -6.2, 0.012)
    p.sheet(circle(0.74, 16), IRON, t=0.03, mat=TIN, holes=[circle(0.58, 16)]).lay(-28.4, -6.2, 0.035)
    for i in range(-2, 3):
        p.sheet(rect(0.09, 1.2 * math.sqrt(1 - (i * 0.4) ** 2 * 0.9), i * 0.23, -0.6 * math.sqrt(1 - (i * 0.4) ** 2 * 0.9)), STEEL, t=0.02, mat=TIN).lay(-28.4, -6.2, 0.03)
    for i, (x, y, w, d, q) in enumerate(((-30.6, 4.2, 2.6, 2.0, 12), (-22.6, -5.0, 2.0, 2.6, -9), (-34.4, 9.6, 2.4, 1.8, 6))):
        mend(p, x, y, w, d, q, (shade(SLATE, 1.12), shade(SLATE, 0.86))[i % 2], seed=i + 10)
    puddle(p, -29.6, -5.4, 1.7, 0.8, 2)
    puddle(p, -23.2, 1.6, 1.3, 0.7, 5)
    puddle(p, -35.4, 3.4, 0.9, 1.3, 7)
    puddle(p, -20.2, -6.6, 0.8, 1.1, 9)
    loose_letters(p, [(-23.6, 6.2), (-22.7, 5.0), (-24.4, 8.9), (-19.4, 5.4), (-22.0, 10.8), (-34.0, -6.6), (-33.3, -9.6), (-34.4, -11.0), (-33.0, -7.4), (-26.4, -7.4), (-30.4, 1.4), (-19.6, 0.9)])
    yield p


def dock_platform():
    p = R(13)
    planks(p, -46.1, -38.3, -14.1, 12.1, 1.2, "x", 0.93, "#b98f5c", t=0.1, gap=0.0)
    yield p
    p = R(14)
    for a, b in ((-14, -4.2), (0.2, 12)):
        m = p.mark()
        w = b - a
        p.slab(w, 0.42, 1.19, KRAFT, layers=2, top="#caa468", joints=False, frame=0.08).move(w / 2, 0, 0)
        n = round(w / 2.4)
        for i in range(n):
            x = w * (i + 0.5) / n
            p.sheet(rrect(0.56, 0.98, 0.12, x, 0.08, n=1), RUBBER, t=0.07, mat=PLASTIC, bevel=0.03).move(0, -0.07, 0)
            for k in range(3):
                cap_(p, x, 0.28 + 0.29 * k, 0.155, ("#5f6f9c", CORAL, "#c9a23f")[(i + k) % 3], -0.07, 10)
        k = max(1, round(w / 4.6))
        for i in range(k):
            p.printed("hazard", w * (i + 0.5) / k, 0, 0.36, 0, 0, KRAFT, w=w / k).lay(0, 0.21, 1.206)
        p.group(m).stand(-38, a, -38, b)
    yield p
    p = R(15)
    p._quad((-38.03, -4.3, 0), (0, 4.6, 0), (0, 0, 1.15), "#1a1626", CARD)
    p.sheet(rect(0.40, 4.5, 0, 0), "#caa468", t=0.10, mat=WOOD, bevel=0.02, turned=True).lay(-38.15, -4.25, 1.206)        # where the planks end and the stairs begin
    steps(p, "dock.steps", 6, KRAFT, "#d8a868", MUST)
    # a handrail of straws
    for y in (-4.12, 0.12):
        straw(p, (-37.9, y, 1.2), (-37.9, y, 2.5), 0.06, (MUST, SOOT), 6, 0.9)
        straw(p, (-35.1, y, 0.0), (-35.1, y, 1.35), 0.06, (MUST, SOOT), 6, 0.9)
        p.stick((-37.95, y, 2.48), (-35.05, y, 1.33), 0.055, MUST, 6, PLASTIC)
    yield p


def dock_west():
    """The hall: three doors, on time, late, very late."""
    doors = ((3.6, "on_time", TEAL), (12.0, "late", NAVY), (19.0, "very_late", CORAL))
    w, z0, top = 4.3, 1.2, 5.5
    p = R(21)
    for a, b, c in ((0, 7.8, KRAFT2), (7.8, 16.0, KRAFT), (16.0, 26, KRAFT2)):
        hs = [rect(w, top - z0, x, z0 + 0.001) for x, _, _ in doors if a < x < b]
        if b == 26:
            hs.append(rect(2.9, 2.5, 22.4, 5.9))
        p.sheet(rect(b - a - 0.04, 10.4 - z0, (a + b) / 2, z0), c, t=0.2, bevel=0.04, holes=hs)
    shelf(p, 0, 26, 7.3, 0.35, 0.5, KRAFT)
    for x, name, c in doors:
        frame(p, x, z0, w, top - z0, 0.32, 0.17, shade(NAVY, 1.05), 0.0, CARD, True)
        for s in (-1, 1):
            p.printed("hazard", 0, 0, 0.30, 0, 90, NAVY, w=1.9).move(x + s * (w / 2 + 0.16), -0.19, z0 + 1.0)
        shutter(p, x - w / 2, x + w / 2, 3.55 if name == "very_late" else z0, top, shade(c, 0.9), 0.1, 0.34, MUST)
        board(p, name, x, top + 0.66, 2.3, -0.05, SOOT, 0.16)
    yield up(p, DW)
    p = R(22)                                                     # the one that is open
    x = 19.0
    recess(p, x - w / 2, x + w / 2, z0, top, 5.5, "#c79a62", "#a9814e", "#6d5238", y=0.2)
    for i in range(3):                                            # shelves of what came too late
        zz = z0 + 1.25 * (i + 0.02)
        p.slab(w, 0.9, 0.12, KRAFT, layers=1, joints=False).move(x, 4.7, zz + 0.95)
        q = x - w / 2 + 0.1
        while q < x + w / 2 - 0.6:
            a = p.rng.uniform(0.5, 0.95)
            speck_box(p, q + a / 2, zz + 1.07 if i < 2 else z0, a, p.rng.uniform(0.45, 0.95), p.rng.choice((KRAFT, SAND, "#c98a5c", TEAL, ROSE)), 4.8 if i < 2 else 3.4, 0.7, label=p.rng.choice((None, "stamp_moon", "fragile")))
            q += a + 0.08
    tube(p, [(x - 1.5, top - 0.25), (x + 1.5, top - 0.25)], "#ffc878", 0.05, 7, 1.4)
    sack(p, x - 1.2, 1.5, z0, 0.62, 1.15, "#a9b2c6", turn=30)
    sack(p, x + 1.3, 1.1, z0, 0.55, 1.0, "#c9b48a", turn=80)
    recess(p, 20.95, 23.85, 5.9, 8.4, 4.0, "#3a3352", "#2a2440", "#211c36", y=0.2)            # where the belt comes from
    glim(p, 22.4, 1.6, 8.0, 0.13, AMBER, 6)
    frame(p, 22.4, 5.9, 2.9, 2.5, 0.22, 0.16, STEEL, 0.0, TIN)
    for i in range(7):                                            # strips of cellophane
        p.printed("cello", 21.15 + 0.42 * i, 7.35, 2.1, 0.02 + 0.02 * (i % 2), 0, "#a9c4d4", w=0.42)
    yield up(p, DW)
    p = R(23)                                                     # the roof over the platform, and a tube along it
    p.slab(20.6, 2.5, 0.3, SAND, layers=1, top="#caa468").move(10.3, -2.5, 6.6)
    for x in (1.0, 7.9, 15.4, 20.2):
        bar(p, (x, -2.3, 6.9), (x, 0, 8.6), 0.05, STEEL, TIN)
    tube(p, [(0.4, -2.58, 6.46), (20.2, -2.58, 6.46)], CYAN, 0.05, 7)
    for x in (3.6, 8.2, 15.6, 19.0):
        shade_lamp(p, x, -1.3, 6.5, 0.36, NAVY, "#ffdca0", 3.4, 0.2)
        glows(DW, x, -1.3, 5.9, "#ffcf90", 46)
    # above: windows, the name, sheds with their teeth
    for x in (3.0, 7.4, 16.8, 21.4, 24.6):
        pane(p, x, 8.0, 1.9, 1.5, (AMBER, "#8fd8ff", AMBER, "#ff9f5a", AMBER)[int(x) % 5], SAND, bars=(2, 1))
    for i in range(3):
        a, b = 26 / 3 * i, 26 / 3 * (i + 1)
        p.sheet([(a, 10.4), (b, 10.4), (b, 10.8), (a + 0.1, 13.4), (a, 13.4)], shade(NAVY, 1.0 + 0.1 * (i % 2)), t=0.25, bevel=0.05)
        p.strip([(b, 10.8), (a + 0.05, 13.45)][::-1], 1.6, KRAFT, 0.12, y=-0.35)
    yield up(p, DW)
    p = R(24)                                                     # the arm that lifts what is too heavy; tonight it holds a lamp
    x, z = 12.0, 9.3
    for s in (-1, 1):
        q = x + s * 0.42
        bar(p, (q, 0, z), (q, -12.9, z), 0.10)
        bar(p, (q, 0, z + 1.5), (q, -12.7, z + 0.42), 0.09)
        for i in range(8):
            a, b = -12.6 * i / 8, -12.6 * (i + 1) / 8
            h = lambda v: z + 1.5 + (v / 12.7) * 1.08
            bar(p, (q, a, z) if i % 2 else (q, a, h(a)), (q, b, h(b)) if i % 2 else (q, b, z), 0.06, shade(LOLLY, 0.86))
    for i in range(6):
        bar(p, (x - 0.42, -2.1 * i - 1.0, z), (x + 0.42, -2.1 * i - 1.0, z), 0.06, shade(LOLLY, 0.8))
    cord(p, (x, 0.1, 12.6), (x, -9.0, z + 0.8), 0, 0.04)
    spun(p, [(0, -0.45), (0.42, -0.45, "#c98d4a", WOOD), (0.42, -0.30, "#c98d4a", WOOD), (0.24, -0.28, CORAL, KNIT), (0.24, 0.28, CORAL, KNIT), (0.42, 0.30, "#c98d4a", WOOD), (0.42, 0.45, "#c98d4a", WOOD), (0, 0.45, "#c98d4a", WOOD)], 12).turn(90, "Y").move(x, -12.6, z - 0.05)
    yield up(p, DW)


def tin_lamp():
    """The lamp over the stapler. Origin: where its cable is tied."""
    p = R(31)
    d = 1.75                                                      # low enough to leave the sign behind it alone
    p.stick((0, 0, -2.3 - d), (0, 0, 0), 0.03, SOOT, 5, PLASTIC)
    lathe(p, [(0.05, -2.52, "#ffe9bf"), (0.24, -2.60, "#ffe9bf"), (0.86, -3.08), (0.90, -3.08), (0.86, -3.02), (0.24, -2.52), (0.16, -2.36), (0.08, -2.28)], 18, "#23706f", PLASTIC, crease=50).move(0, 0, -d)
    p.tube(0.10, 0.12, BRASS, 8, mat=TIN).move(0, 0, -2.36 - d)
    glim(p, 0, 0, -2.84 - d, 0.20, "#ffd9a0", 6.0, 1.0)
    beam(p, (0, 0, -2.95 - d), (0, 0, -8.6), 0.8, 2.2, "#ffc98a", 0.62, 6)
    return p


def dock_belt():
    """The conveyor: lolly sticks, thread reels and one very long rubber band."""
    A, B = (-46, 7.2, -21, 7.2), (-21, 9.6, -46, 9.6)
    for side, seed in ((A, 41), (B, 42)):
        p = R(seed)
        L = 25.0
        for i in range(5):
            a, b = L * i / 5, L * (i + 1) / 5
            p.sheet(rrect(b - a - 0.05, 0.24, 0.10, (a + b) / 2, 6.38, n=1), shade(LOLLY, p.rng.uniform(0.9, 1.08)), t=0.1, mat=WOOD, bevel=0.03)
            p.sheet(rrect(b - a - 0.05, 0.20, 0.08, (a + b) / 2, 5.88, n=1), shade(LOLLY, p.rng.uniform(0.84, 0.98)), t=0.1, mat=WOOD, bevel=0.03)
        n = 20
        for i in range(n):
            x = L * (i + 0.5) / n
            c = (CORAL, TEAL, MUST, ROSE, "#7f8fd0")[i % 5]
            p.sheet(circle(0.19, 10, x, 6.22), "#c98d4a", t=0.05, mat=WOOD, bevel=0.0).move(0, 0.02, 0)
            p.sheet(circle(0.10, 8, x, 6.22), c, t=0.05, mat=KNIT, bevel=0.0).move(0, -0.03, 0)
        if seed == 41:
            tube(p, [(0.4, 5.80), (L - 1.6, 5.80)], AMBER, 0.05, 7.5, -0.09, clip=3)
            bulbs(p, [(1.0, 6.5), (L - 1.4, 6.5)], "#ffd48a", 1.5, 0.05, -0.02, False, 4.5)
        yield up(p, side)
    p = R(43)
    p._quad((-46, 7.22, 6.6), (25, 0, 0), (0, 2.36, 0), "#c2614e", PLASTIC)
    p._quad((-46, 9.5, 6.57), (25, 0, 0), (0, -2.2, 0), "#8c4238", PLASTIC)
    p._quad((-46, 9.5, 5.93), (25, 0, 0), (0, -2.2, 0), "#9c4a40", PLASTIC)
    for i in range(17):
        p.stick((-45.4 + 1.5 * i, 7.25, 5.9), (-45.4 + 1.5 * i, 9.55, 5.9), 0.07, shade(LOLLY, 0.75), 5, WOOD)
    for id in ("dock.belt_leg_a", "dock.belt_leg_b", "dock.belt_leg_c"):
        q = plan.P.solids[id]
        (x, y, z), h = q["at"], q["size"][2]
        z0 = z - h / 2
        lathe(p, [(0.56, 0.0, IRON, TIN), (0.56, 0.10, IRON, TIN), (0.35, 0.16), (0.35, h - 0.1, IRON, TIN), (0.46, h - 0.06, IRON, TIN), (0.46, h, IRON, TIN)], 14, KRAFT, CARD).move(x, y, z0)
        for k in range(2):                                      # string wound round it
            p.tube(0.365, 0.16, (CORAL, CREAM)[k], 12, mat=KNIT, open_=True).move(x, y, z0 + 1.5 + 0.18 * k)
        p.tube(0.37, 0.5, MUST, 12, mat=PAPER, open_=True).move(x, y, z0 + 0.5)
        for s in (-1, 1):
            if id.endswith("c") and s > 0:
                continue
            bar(p, (x, y - 0.5, z0 + h - 1.8), (x + s * 1.9, y - 0.9, 5.95), 0.09)
            bar(p, (x, y + 0.5, z0 + h - 1.8), (x + s * 1.9, y + 0.9, 5.95), 0.09, shade(LOLLY, 0.85))
    yield p
    # the end of it all: a funnel into which things that nobody ordered fall
    p = R(44)
    m = p.mark()
    x0, x1, y0, y1, z0, z1 = -1.05, 1.05, -1.35, 1.35, 6.05, 8.5
    c = "#4f6f8f"
    for a, yw, at_ in ((x1 - x0, 180, (0, y0)), (y1 - y0, -90, (x1, 0)), (x1 - x0, 0, (0, y1))):
        k = p.mark()
        p.sheet(rect(a, z1 - z0, 0, z0), c, t=0.06, mat=TIN, bevel=0.02)
        studs(p, [(sx * (a / 2 - 0.14), z) for sx in (-1, 1) for z in (z0 + 0.2, (z0 + z1) / 2, z1 - 0.2)], 0.05, STEEL)
        p.group(k).face(yw, *at_)
    k = p.mark()                                                  # the way in
    p.sheet(rect(y1 - y0, 0.55, 0, z1 - 0.55), c, t=0.06, mat=TIN, bevel=0.02)
    for i in range(6):
        p.printed("cello", -1.05 + 0.42 * i, 7.3, 1.4, 0.02 + 0.02 * (i % 2), 0, "#a9c4d4", w=0.42)
    p.group(k).face(90, x0, 0)
    recess(p, y0, y1, z0, z1, 2.0, "#1c1b34", mat=TIN).face(90, x0 + 0.02, 0)
    p.sheet(rect(2.1, 2.7, 0, -1.35), shade(c, 1.1), t=0.06, mat=TIN, bevel=0.02).lay(0, 0, z1 + 0.06)
    lathe(p, [(0.62, 4.65), (0.66, 4.66), (0.62, 4.9), (1.62, z0 + 0.02), (1.56, z0 + 0.02), (0.56, 4.9, "#1c1b34"), (0.56, 4.66, "#1c1b34")], 4, shade(c, 0.9), TIN, a0=0, smooth_=False)
    p.size(0.92, 1.18, 1)
    p.group(m)
    p.printed("unknown", 0, 7.3, 0.42, y0 - 0.03, -4, c)
    p.neon([(-0.9, 8.62), (0.9, 8.62)], AMBER, r=0.045, y=y0 - 0.05, glow=7)
    whole(p).move(-20.75, 8.45, 0)
    yield p
    x, y, z = mark_at("dock.heap")[:3]
    p = R(45)
    letters_heap(p, x, y, z, 1.55, 0.95, 74, 5)
    yield p


def dock_north():
    """The sunny side: sorting room, the staff's door, the name of the firm painted across it all."""
    p = R(51)
    siding(p, 0, 28, 2.9, 11.6, "#d8b57c", 7, tones=0.06)
    siding(p, 0, 28, 0, 2.86, shade(NAVY, 1.15), 9, tones=0.05)
    shelf(p, 0, 16.9, 3.1, 0.14, 0.24, KRAFT)
    shelf(p, 19.9, 28, 3.1, 0.14, 0.24, KRAFT)
    shelf(p, 0, 28, 11.9, 0.7, 0.9, KRAFT, 1)
    p.printed("night_post", 13.4, 9.3, 3.7, -0.02, 0, SAND)
    patch(p, 3.0, 5.2, 1.5, "#d8b57c")
    patch(p, 25.6, 10.2, 1.3, "#d8b57c")
    yield up(p, DN)
    p = R(52)
    # the sorting room: one long window
    x, z, w, h = 12.6, 3.45, 6.6, 1.9
    frame(p, x, z, w, h, 0.2, 0.15, CREAM)
    p.panel(w, h, WINDOW, "#ffc06a", x, -0.025, z, ((21, 0), (24, 0), (24, 1), (21, 1)))
    for i in (1, 2):
        p.sheet(rect(0.14, h, x - w / 2 + w * i / 3, z), CREAM, t=0.08, mat=PAPER, bevel=0.02).move(0, -0.11, 0)
    for i in range(7):                                            # a blind, let down half way
        p.panel(w / 3 - 0.2, 0.07, PAPER, SAND, x - w / 3, -0.06, z + h - 0.12 - 0.13 * i)
    shelf(p, x - w / 2 - 0.4, x + w / 2 + 0.4, z - 0.2, 0.2, 0.18, SAND)
    glows(DN, x, -0.9, 3.4, "#ffb45a", 60)
    # the door
    door(p, 18.4, 0, 2.5, 4.1, "#b5493f", glass="#ffc46a")
    board(p, "staff", 18.4, 4.75, 1.5, 0, SOOT, 0.08)
    gooseneck(p, 18.4, 5.15, 0.7, color=NAVY, cone=2.6)
    glows(DN, 18.4, -0.8, 4.6, "#ffcf90", 40)
    p.printed("mat", 0, 0, 0.75, 0, 0, SLATE).lay(18.4, -0.75, 0.02)
    # what somebody pinned up
    p.sheet(rect(3.6, 2.2, 23.0, 1.0), "#b98a58", t=0.07, mat=CORK, bevel=0.0).move(0, -0.07, 0)
    frame(p, 23.0, 1.0, 3.6, 2.2, 0.1, 0.12, "#8a5a3a", 0.0, WOOD)
    bill(p, "poster_hands", 22.0, 2.15, 1.75, -0.08, -2)
    bill(p, "env_b", 23.5, 2.6, 0.62, -0.08, 7)
    bill(p, "poster_glove", 24.2, 1.95, 1.2, -0.08, 3)
    bill(p, "env_d", 23.35, 1.55, 0.6, -0.08, -9)
    bill(p, "poster_sea", 7.6, 1.75, 2.0, 0.0, 2)
    for x, z, c in ((1.6, 5.4, AMBER), (4.4, 5.4, "#ff9f5a")):
        pane(p, x, z, 1.6, 1.5, c, CREAM, bars=(1, 1))
    yield up(p, DN)
    p = R(53)
    # pipes: what comes in at the top goes out at the bottom
    pipe(p, [(27.2, -0.22, 0), (27.2, -0.22, 5.2), (20.4, -0.22, 5.2), (20.4, -0.22, 11.0)], 0.13, "#6f8fb0", TIN, rings=(0.15, 0.4, 0.75))
    pipe(p, [(26.8, -0.2, 0), (26.8, -0.2, 4.8), (16.4, -0.2, 5.3), (9.2, -0.2, 5.9), (0.2, -0.2, 5.9)], 0.09, CORAL, PLASTIC, rings=(0.1, 0.5, 0.8))
    p.box(1.0, 0.3, 1.4, "#58648a", mat=TIN, bottom=True).move(20.6, -0.15, 1.2)
    p.printed("fragile", 20.6, 2.05, 0.3, -0.33, 0, "#58648a")
    # on the roof
    for x, h, c in ((3.0, 2.2, CORAL), (8.4, 1.4, TEAL), (24.4, 2.6, MUST)):
        spun(p, [(0, 0), (0.62, 0, "#c98d4a", WOOD), (0.62, 0.22, "#c98d4a", WOOD), (0.42, 0.26, c, KNIT), (0.42, h - 0.26, c, KNIT), (0.62, h - 0.22, "#c98d4a", WOOD), (0.62, h, "#c98d4a", WOOD), (0.2, h, SOOT, WOOD)], 12, x, 0.9, 11.9)
    antenna(p, 16.0, 11.9, 4.2, 0.8, STEEL, REDN)
    pane(p, 13.2, 12.3, 2.6, 1.2, AMBER, SAND, 0.4, bars=(2, 0))
    p.box(5.4, 2.0, 2.0, shade(TEAL, 0.9)).move(13.2, 1.4, 11.9)
    yield up(p, DN)


def dock_east():
    """The way out: a shutter, and above it the best sign in the yard."""
    p = R(61)
    hole = rect(6.0, 5.4, 13, 0.001)
    siding(p, 0, 9.4, 0, 9.6, KRAFT, 3)
    p.sheet(rect(7.16, 13.4, 13, 0), shade(NAVY, 1.1), t=0.2, bevel=0.04, holes=[hole])
    siding(p, 16.6, 26, 0, 8.2, "#c98a5c", 3)
    shelf(p, 0, 9.4, 9.9, 0.6, 0.8, KRAFT)
    shelf(p, 16.6, 26, 8.5, 0.6, 0.8, KRAFT)
    shelf(p, 9.2, 16.8, 13.7, 0.5, 0.7, KRAFT)
    for s in (-1, 1):                                             # the wall is a metre thick
        a = (13 + s * 3.0, 0.0 if s < 0 else 1.0, 0)
        p._quad(a, (0, 1.0 if s < 0 else -1.0, 0), (0, 0, 5.4), shade(NAVY, 0.9), CARD)
    p._quad((10, 1.0, 5.4), (6.0, 0, 0), (0, -1.0, 0), shade(NAVY, 0.7), CARD)
    yield up(p, DE)
    p = R(62)
    for s in (-1, 1):                                             # guide rails
        x = 13 + s * 3.11
        p.box(0.24, 0.34, 6.4, IRON, mat=TIN).move(x, -0.12, 0)
        p.printed("hazard", 0, 0, 0.22, 0, 90, IRON, w=2.6).move(x, -0.31, 1.5)
        p.printed("hazard", 0, 0, 0.22, 0, 90, IRON, w=2.6).move(x, -0.31, 4.1)
    lathe(p, [(0.62, 0), (0.62, 6.5), (0.0, 6.5)], 16, "#58648a", TIN).turn(90, "Y").move(9.75, -0.42, 6.15)
    lathe(p, [(0.0, 0), (0.70, 0.0), (0.70, 0.18), (0.62, 0.18)], 16, IRON, TIN).turn(90, "Y").move(9.68, -0.42, 6.15)
    lathe(p, [(0.62, 0), (0.70, 0.0), (0.70, 0.18), (0, 0.18)], 16, IRON, TIN).turn(90, "Y").move(16.12, -0.42, 6.15)
    p.box(6.4, 0.5, 0.16, IRON, mat=TIN, bottom=True).move(13, -0.35, 5.42)
    p.printed("hazard", 13, 5.98, 0.5, -1.06, 0, "#58648a", w=5.0)
    yield up(p, DE)
    # the sign: a board on sticks, letters painted and bent, an arrow that means it
    p = R(63)
    bx, bz, bw, bh = 12.6, 7.25, 12.4, 5.3
    for x in (8.0, 11.2, 14.4, 17.2):
        bar(p, (x, -0.25, 6.6), (x, -0.25, 13.6), 0.13, shade(LOLLY, 0.9))
    bar(p, (6.8, -0.3, 13.1), (18.6, -0.3, 13.1), 0.10)
    m = p.mark()
    o = rrect(bw, bh, 0.8, bx, bz, n=4)
    p.sheet(offset(o, 0.22), "#c9603f", t=0.22, bevel=0.06).move(0, 0.12, 0)
    p.sheet(o, "#1b2350", t=0.2, bevel=0.06)
    p.band(offset(o, -0.34), 0.09, CREAM, y=-0.02)
    p.group(m).move(0, -0.75, 0)
    bent_word(p, "LOADING", 1.78, CYAN, bx - 0.3, bz + 2.95, -0.92, 0.068, glow=5.2, paint="#e9f2ee", pw=0.23)
    bent_word(p, "STREET", 1.78, CYAN, bx - 1.1, bz + 0.62, -0.92, 0.068, glow=5.2, paint="#e9f2ee", pw=0.23)
    yield up(p, DE)
    p = R(64)                                                     # the arrow comes out of the sign, swings round and points at the shutter
    c = [(17.0, 8.6), (18.4, 9.2), (19.5, 8.6), (19.9, 7.2), (19.4, 5.7), (18.2, 4.75)]
    path = [Vector(q) for q in c]
    for _ in range(2):
        path = [path[0]] + [q for a, b in zip(path, path[1:]) for q in (a.lerp(b, 0.25), a.lerp(b, 0.75))] + [path[-1]]
    L_, R_ = [], []
    for i, q in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = Vector((-d.y, d.x))
        w = 0.30 + 0.30 * i / len(path)
        L_.append(q + n * w)
        R_.append(q - n * w)
    d = (path[-1] - path[-2]).normalized()
    n = Vector((-d.y, d.x))
    e = path[-1]
    out = [tuple(q) for q in L_] + [tuple(e + n * 1.15), tuple(e + d * 1.75), tuple(e - n * 1.15)] + [tuple(q) for q in R_[::-1]]
    p.sheet(out, "#e2603f", t=0.24, bevel=0.06).move(0, -0.98, 0)
    p.band(offset(out, -0.13), 0.06, "#ffe2a8", y=-1.0)
    mid = [tuple(q) for q in path[1:]] + [tuple(e + d * 0.4), tuple(e + d * 0.95)]
    bulbs(p, mid, "#ffc85a", 0.44, 0.095, -1.0, False, 4.4)
    bulbs(p, [tuple(e + n * 0.72 + d * 0.22), tuple(e + d * 1.25), tuple(e - n * 0.72 + d * 0.22)], "#ffc85a", 0.44, 0.095, -1.0, False, 4.4)
    for q in ((18.6, 8.2), (19.4, 6.6)):
        bar(p, (q[0], -0.75, q[1]), (q[0], 0.1, q[1]), 0.07, STEEL, TIN)
    yield up(p, DE)
    p = R(65)
    # left of the shutter: the plate and how to use it
    x = 8.8
    p.sheet(rrect(2.7, 2.5, 0.2, x, 1.15, n=1), "#58648a", t=0.1, mat=TIN, bevel=0.03).move(0, -0.1, 0)
    studs(p, [(x + sx * 1.2, z) for sx in (-1, 1) for z in (1.32, 3.48)], 0.06, STEEL, -0.1)
    pipe(p, [(x + 0.5, -0.16, 3.6), (x + 0.5, -0.16, 5.9), (x + 1.2, -0.3, 6.1)], 0.07, MUST, PLASTIC, rings=(0.3, 0.7))
    bill(p, "poster_stamp", 6.0, 2.5, 2.3, 0.0, -2)
    p.printed("bricks", 3.4, 4.9, 2.6, -0.02, 0, KRAFT)
    pane(p, 2.4, 6.3, 1.9, 1.7, AMBER, CREAM)
    pane(p, 6.2, 6.3, 1.9, 1.7, "#ff9f5a", CREAM, k=9)
    # right of it
    bill(p, "poster_pair", 18.2, 2.1, 2.0, 0, 3)
    p.printed("this_way_up", 21.0, 2.7, 2.6, -0.02, 180, "#c98a5c")
    pane(p, 22.2, 5.4, 2.0, 1.8, AMBER, CREAM, k=31)
    pane(p, 24.8, 5.4, 1.3, 1.8, "#8fd8ff", CREAM)
    pipe(p, [(25.6, -0.2, 0), (25.6, -0.2, 5.0), (23.6, -0.2, 5.0)], 0.12, TEAL, PLASTIC, rings=(0.2, 0.7))
    door(p, 23.2, 0, 2.0, 3.8, NAVY, rim=SAND)
    p.tape((17.4, 5.6), (19.9, 7.4), 0.6, "#d9b382", y=-0.02)
    yield up(p, DE)


def dock_south():
    """The shady side: small doors with numbers, a fan, a clock, and in front of it the lorry."""
    p = R(71)
    siding(p, 0, 28, 0, 5.9, shade(PLUM, 0.95), 8)
    siding(p, 0, 28, 5.9, 10.2, shade(NAVY, 1.1), 7)
    shelf(p, 0, 28, 6.3, 0.5, 0.5, KRAFT)
    tube(p, [(1.0, 5.62), (27.4, 5.62)], CYAN, 0.055, 8, -0.32, clip=3)
    for i in range(4):
        a, b = 7.0 * i, 7.0 * (i + 1)
        p.sheet([(a, 10.2), (b, 10.2), (b, 12.9 - 0.4 * (i % 2)), (b - 0.12, 12.9 - 0.4 * (i % 2)), (a, 10.6)], shade(PLUM, 0.9 + 0.1 * (i % 2)), t=0.3, bevel=0.05)
    yield up(p, DS)
    p = R(72)
    x0, z0, a, h = 14.9, 1.35, 1.76, 1.42
    cols = (TEAL, MUST, "#8f9ac0", CORAL, SAND, MINTY)
    k = 0
    for j in range(3):
        for i in range(7):
            x, z = x0 + a * (i + 0.5), z0 + h * j
            c = shade(cols[(i * 2 + j * 3) % 6], 0.85)
            k += 1
            frame(p, x, z + 0.06, a - 0.26, h - 0.24, 0.1, 0.1, shade(NAVY, 1.3), 0.0, CARD)
            lift = 0.62 if (i, j) == (2, 1) else (0.86 if (i, j) == (5, 2) else 0.0)
            zz = z + 0.06 + lift * (h - 0.24)
            if lift:
                p.panel(a - 0.26, h - 0.24, PLASTIC, "#120f22", x, -0.012, z + 0.06)
            shutter(p, x - a / 2 + 0.13, x + a / 2 - 0.13, zz, z + h - 0.18, c, -0.02, 0.2, None, PLASTIC)
            if not lift:
                p.digits(100 + k * 7, x, z + 0.62, 0.42, -0.085, c)
            if (i, j) == (2, 1):                                   # somebody lives in 121
                for s in (-1, 1):
                    ball_eye(p, x + s * 0.24, z + 0.42, 0.17 if s < 0 else 0.20, -0.05, "#ffcf3a", 12, 3)
            if (i, j) == (5, 2):
                for q in range(5):
                    p.printed(("env_a", "env_b", "env_c", "env_d", "env_a")[q], x - 0.4 + 0.2 * q, z + 0.36 + 0.05 * (q % 2), 0.5, -0.06 - 0.02 * q, -30 + 17 * q, CREAM)
    yield up(p, DS)
    p = R(73)
    x, z = 9.4, 8.25                                              # the fan
    p.sheet(circle(1.75, 24, x, z), STEEL, t=0.22, mat=TIN, bevel=0.06, holes=[circle(1.45, 24, x, z)]).move(0, -0.3, 0)
    p.sheet(circle(1.5, 24, x, z), "#ff9a3c", t=0, mat=PULSE).move(0, -0.03, 0)
    steady(p)
    for q in (0, 60, 120):
        bar(p, (x - math.cos(math.radians(q)) * 1.6, -0.36, z - math.sin(math.radians(q)) * 1.6), (x + math.cos(math.radians(q)) * 1.6, -0.36, z + math.sin(math.radians(q)) * 1.6), 0.03, IRON, TIN)
    glows(DS, x, -1.2, z, "#ff9a4a", 60)
    x, z = 20.4, 8.25                                             # the clock
    p.sheet(circle(1.42, 24, x, z), BRASS, t=0.2, mat=TIN, bevel=0.06).move(0, -0.2, 0)
    p.sheet(circle(1.24, 24, x, z), "#ffe9bf", t=0, mat=PULSE).move(0, -0.215, 0)
    steady(p)
    p.printed("clock", x, z, 2.4, -0.23, 0, "#ffe9bf")
    hour_hand(p, x, -0.24, z, 305)
    for x, g in ((2.4, AMBER), (5.4, "#ff9f5a"), (13.6, "#8fd8ff"), (16.4, AMBER), (24.6, AMBER)):
        pane(p, x, 7.3, 1.7, 1.7, g, SAND, bars=(1, 1))
    pipe(p, [(27.4, -0.25, 1.2), (27.4, -0.25, 7.0), (23.0, -0.6, 7.0), (18.0, -0.6, 6.8), (12.2, -0.6, 6.8), (12.2, -0.5, 11.6)], 0.16, CORAL, PLASTIC, rings=(0.1, 0.35, 0.5, 0.8))
    pipe(p, [(0.4, -0.25, 0), (0.4, -0.25, 9.8)], 0.14, TEAL, PLASTIC, rings=(0.2, 0.6))
    p.digits(41, 2.9, 3.8, 1.5, -0.02, PLUM)
    yield up(p, DS)


def fan_blades():
    """Five lolly sticks on a cork. Origin in the hub, looks at us, turns about y."""
    p = R(32)
    for i in range(5):
        k = p.mark()
        p.sheet(smooth([(-0.10, 0.1), (0.13, 0.1), (0.36, 0.9), (0.30, 1.3), (-0.16, 1.32), (-0.20, 0.7)], 1), shade("#5a688f", 1 + 0.1 * (i % 2)), t=0.04, mat=TIN, back=True).turn(16, "Z")
        p.group(k).turn(72 * i, "Y")
    p.tube(0.2, 0.2, "#c39256", 10, mat=CORK, axis="Y").move(0, 0.1, 0)
    return p


def hand_long():
    """The minute hand of any clock, one metre long. Origin in its pin."""
    p = R(33)
    p.sheet([(-0.035, -0.18), (0.035, -0.18), (0.05, 0.6), (0.0, 1.0), (-0.05, 0.6)], INK, t=0.02, mat=PLASTIC, back=True)
    p.sheet(circle(0.07, 8), INK, t=0.03, mat=PLASTIC).move(0, -0.012, 0)
    return p


def hour_hand(p, x, y, z, deg, k=1.0):
    """Nobody ever saw an hour hand move. So it does not."""
    p.sheet([(u * k, v * k) for u, v in ((-0.05, -0.12), (0.05, -0.12), (0.055, 0.36), (0.12, 0.42), (0.0, 0.68), (-0.12, 0.42), (-0.055, 0.36))], INK, t=0.02, mat=PLASTIC, back=True)
    return p.turn(deg, "Y").move(x, y, z)


def gate_slat():
    """One slat of the shutter, 6.0 by 0.36. Origin: middle of its lower edge."""
    p = R(35)
    ext(p, [(0.0, 0.0, "#46547e", TIN), (-0.045, 0.03, "#7f8fb4", TIN), (-0.045, 0.29, "#5a688f", TIN), (-0.01, 0.315, "#2c3352", TIN), (-0.01, 0.36)], -3.0, 3.0, "#7f8fb4", TIN, ends=False)
    ext(p, [(0.0, 0.0, "#46547e", TIN), (-0.045, 0.03, "#7f8fb4", TIN), (-0.045, 0.29, "#5a688f", TIN), (-0.01, 0.315, "#2c3352", TIN), (-0.01, 0.36)], -3.0, 3.0, "#7f8fb4", TIN, ends=False).turn(180, "Z")
    studs(p, [(-2.75, 0.16), (2.75, 0.16)], 0.045, STEEL, -0.045)
    return p


def plate():
    """STAMP HERE: a pad of paper in a frame, a lamp of its own. Origin: middle of its back."""
    p = R(36)
    p.sheet(rect(1.84, 1.52, 0, -0.76), "#8a5230", t=0.09, mat=WOOD, bevel=0.025).move(0, -0.09, 0)
    for i in range(3):                                             # the pad: a few sheets, none of them straight
        p.sheet(rect(1.72, 1.27, 0, -0.655), shade("#f4ecd9", 0.90 + 0.05 * i), t=0.016, mat=PAPER).turn((1.1, -0.8, 0)[i], "Y").move(0, -0.107 - 0.018 * i, 0)
    p.printed("stamp_here", 0, -0.02, 1.25, -0.172, 0, "#f7f3ea", w=1.70)
    for x in (-0.55, 0.55):                                        # clips
        p.box(0.30, 0.10, 0.16, IRON, mat=TIN, bottom=True).move(x, -0.14, 0.60)
        p.wire([(x - 0.09, -0.16, 0.74), (x - 0.07, -0.20, 0.92), (x + 0.07, -0.20, 0.92), (x + 0.09, -0.16, 0.74)], 0.016, STEEL, TIN, k=4)
    studs(p, [(sx * 0.885, sz * 0.70) for sx in (-1, 1) for sz in (-1, 1)], 0.045, BRASS, -0.09)
    p.wire([(0, -0.02, 0.74), (0, -0.10, 1.02), (0, -0.34, 1.13), (0, -0.52, 1.05)], 0.026, BRASS, TIN, k=5)
    shade_lamp(p, 0, -0.54, 1.02, 0.22, CORAL, "#ffd9a0", 1.5, 0.34)
    return p


def ride_a():
    """What rides on the belt looks east; the yard sees its right side."""
    p = R(37)
    return parcel(p, 0, 0, 0, 1.0, 1.25, 0.95, KRAFT, labels=(("w", "address", 0.1, 0.0, 0.6, -2), ("s", "fragile", 0, 0, 0.3), ("e", "address", 0, 0, 0.6)))


def ride_b():
    """A roll of something: a map, a poster, a very long excuse."""
    p = R(38)
    lathe(p, [(0, -0.95, CREAM, PAPER), (0.24, -0.95, CORAL, PLASTIC), (0.28, -0.95, CORAL, PLASTIC), (0.28, -0.78, "#c8985a", CARD), (0.27, -0.76, "#c8985a", CARD), (0.27, 0.76, TEAL, PLASTIC), (0.28, 0.78, TEAL, PLASTIC), (0.28, 0.95, CREAM, PAPER), (0, 0.95)], 12, KRAFT, CARD)
    p.turn(90, "X").move(0, 0, 0.28)
    parcel(p, 0.02, 0.1, 0.52, 0.6, 0.7, 0.42, ROSE, 12, tape=CREAM)
    return p


def ride_c():
    p = R(39)
    parcel(p, 0, 0, 0, 1.15, 1.0, 0.7, TEAL, tape="#e8d2a0", labels=(("w", "stamp_moon", 0.4, 0.05, 0.42, 4), ("s", "par_avion", 0, 0, 0.26)))
    return parcel(p, 0.05, -0.05, 0.71, 0.7, 0.62, 0.5, SAND, -14, labels=(("w", "fragile", 0, 0, 0.2),))


def ride_eyes():
    """Somebody travels in this one. He is not sure about it."""
    p = R(40)
    parcel(p, 0, 0, 0, 1.15, 1.3, 1.0, "#cfa45e", lid=False, tape=None, labels=(("s", "fragile", 0, 0, 0.3),))
    for yw, a, at_ in ((90, 1.3, (-0.575, 0)), (-90, 1.3, (0.575, 0))):
        k = p.mark()
        p.sheet(rect(a, 0.5, 0, 0), "#d9b06c", t=0.05, bevel=0.015, back=True).turn(-38 if yw == 90 else -20, "X").move(0, 0, 1.0)
        p.group(k).face(yw, *at_)
    p.sheet(rect(1.1, 1.24, 0, -0.62), SOOT, t=0).lay(0, 0, 0.82)
    k = p.mark()
    ball_eye(p, -0.24, 0.62, 0.19, -0.01, "#5aa0e0", 12, 3)
    ball_eye(p, 0.23, 0.60, 0.15, -0.01, "#5aa0e0", 12, 3)
    for s in (-1, 1):                                              # worried brows
        p.sheet(rrect(0.30, 0.06, 0.025, 0, -0.03, n=1), SOOT, t=0.03, mat=PAPER).turn(s * 20, "Y").move(s * 0.24, -0.02, 0.90)
    p.sheet(rrect(0.24, 0.05, 0.02, 0, 0, n=1), "#8a2c3a", t=0.02, mat=PAPER).turn(-6, "Y").move(0.02, -0.015, 0.27)
    p.group(k).face(90, -0.575, 0)
    return p


def letter():
    """One letter, on its way down."""
    p = R(46)
    for s in (0, 180):
        p.sheet(rect(0.95, 0.62, 0, -0.31), "#f3e6cc", t=0, mat=PAPER).turn(s, "Z").move(0, 0.004 if s else -0.004, 0)
        p.printed(("env_a", "env_d")[s // 180], 0, 0, 0.62, -0.012, 0, CREAM, w=0.95).turn(s, "Z")
    return p.group((set(), set())).turn(-62, "X")


def dock_things():
    p = R(81)
    q = solid("dock.stand")                                       # the brightest spot of the yard
    slats(p, "dock.stand", LOLLY, (), 3, False, brace=False)
    p.sheet(rect(1.62, 1.62, 0, -0.81), "#f4ead0", t=0.08, mat=PAPER, bevel=0.02).lay((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[5])
    board(p, "poster_hands", 0, 0.78, 0.86, 0, CREAM, 0.03, 2, 0.02).face(90, q[0] - 0.005, (q[2] + q[3]) / 2, 0)
    yield p
    p = R(82)
    crate(p, "dock.crate_a", KRAFT, (("s", "c_thunder", -0.25, 0.25, 1.15, -3), ("s", "this_way_up", 0.62, -0.25, 1.15), ("w", "fragile", 0.1, 0.1, 0.66, 2), ("w", "address", -0.1, -0.52, 0.8, -2), ("e", "par_avion", 0, 0.4, 0.6), ("n", "c_thunder", 0, 0.1, 1.1)))
    crate(p, "dock.crate_b", SAND, (("s", "address", 0.1, 0.05, 1.05, 3), ("w", "c_tuesday", 0.0, 0.0, 0.95, -3), ("e", "fragile", 0, 0, 0.5)))
    yield p
    p = R(83)
    slats(p, "dock.crate_c", "#d3a066", (("w", "c_echo", 0.0, 0.22, 1.35, 2), ("s", "c_echo", 0.05, 0.0, 1.3, -3), ("n", "c_echo", 0.0, 0.0, 1.3, 1)), 4)
    crate(p, "dock.crate_d", shade(TEAL, 1.05), (("s", "address", 0.0, 0.1, 1.1, -3), ("w", "fragile", 0.0, 0.45, 0.55, 3), ("w", "stamp_moon", -0.5, -0.35, 0.8, -6), ("n", "this_way_up", 0, 0, 1.2)), tape="#e8d2a0")
    yield p
    p = R(84)                                                     # mail bags
    x0, _, y0, _, z0, _ = solid("dock.bags")
    for i, (x, y, r_, h, c, l, t) in enumerate(((0.75, 0.75, 0.80, 1.45, "#a9b2c6", 0, 0), (2.1, 0.75, 0.74, 1.35, "#c9b48a", 6, 40), (0.8, 2.25, 0.78, 1.5, "#c9b48a", 0, 80), (2.1, 2.2, 0.78, 1.4, "#8f9dbb", 0, 200))):
        sack(p, x0 + x, y0 + y, z0, r_, h, c, l, t, "night_post" if i in (0, 1) else None)
    sack(p, x0 + 1.4, y0 + 1.5, z0 + 0.95, 0.7, 1.1, "#d8c69c", 70, 20)
    yield p


# =====================================================================================================================================
# the alley: backs of houses, everything the street is not meant to see. Somebody is cooking
# =====================================================================================================================================
AS, AN, AE = (-5, -4, -17, -4), (-17, 2, -11, 2), (-5, 24, -5, -4)       # first leg south and north; the long east wall, x counted from the north
AW, AB, AP = (-11, 2, -11, 30), (-11, 30, 0, 30), (0, 24, -5, 24)         # the long west wall, x from the south; the end; the side of the way out
AG = (-17, -4, -17, 2)                                                       # over the gate to the dock, seen from in here


def clip_shape(l, h):
    """A paper clip as somebody bends it, l long and h high, lying in XZ from (0, 0)."""
    r = h / 2
    k = h * 0.36
    return ([(l * 0.30, h * 0.86)] + [(r * 1.0, h * 0.86)] + A_(k + 0.02, h * 0.50, k, h * 0.36, 90, 270, 5) + [(l - r, h * 0.14)] + A_(l - r, h * 0.57, r, h * 0.43, -90, 90, 6) + [(r * 1.1, h)] +
            A_(r * 0.95, h * 0.5, r * 0.95, h * 0.5, 90, 270, 6) + [(l * 0.72, 0.0)])


def clip_rail(p, x0, x1, z, y=0.0, h=1.05, color=STEEL, n=None, side=False):
    """A railing of large paper clips."""
    n = n or max(1, round((x1 - x0) / 2.3))
    l = (x1 - x0) / n
    for i in range(n):
        p.wire([(q[0], 0, q[1]) for q in clip_shape(l - 0.08, h)], 0.032, (color, shade(color, 0.85), "#b8874a")[i % 3], TIN, k=4)
        if side:
            p.turn(90, "Z").move(y, x0 + l * i + 0.04, z)
        else:
            p.move(x0 + l * i + 0.04, y, z)
    return p


def alley_ground():
    p = R(201)
    c = "#6f5f80"
    flooring(p, -16.95, -4.9, -4.1, 2.1, 0, c, tile=4.0, dirt=0.07)
    flooring(p, -11.1, -4.9, 2.1, 14.1, 0, c, tile=4.0, dirt=0.07)
    flooring(p, -11.1, -5, 17.6, 30.1, 1.5, shade(c, 1.12), tile=4.0, dirt=0.07)
    flooring(p, -5, -3.4, 23.9, 30.1, 1.5, shade(c, 1.12), tile=3.0)
    yield p
    p = R(202)
    steps(p, "alley.steps", 7, "#b98a58", "#d2a26a", "#8f3f5a")
    steps(p, "alley.steps_out", 6, "#b98a58", "#d2a26a", MUST)
    for y0, y1, z in ((2.0, 13.8, 0.0), (18.0, 29.6, 1.5)):                    # a gutter runs down the middle
        p.sheet(rect(0.42, y1 - y0, 0, y0), "#2a2338", t=0, mat=PLASTIC).lay(-7.6, 0, z + 0.010)
        for s in (-1, 1):
            p.sheet(rect(0.10, y1 - y0, s * 0.26, y0), "#8f7f9c", t=0.03, mat=TIN).lay(-7.6, 0, z + 0.028)
    puddle(p, -7.9, 6.9, 0.9, 1.5, 3, 0.016)
    puddle(p, -13.4, -2.9, 1.5, 0.6, 4, 0.014)
    puddle(p, -9.4, 25.0, 0.9, 0.6, 6, 1.514)
    p.sheet(circle(0.75, 18), IRON, t=0.03, mat=TIN).lay(-13.6, 0.2, 0.03)          # a cover, not quite tight
    p.sheet(circle(0.62, 18), "#8b90a3", t=0.02, mat=TIN).lay(-13.6, 0.2, 0.045)
    p.printed("stamp_moon", 0, 0, 0.7, 0, 0, "#8b90a3").lay(-13.6, 0.2, 0.05)
    loose_letters(p, [(-6.2, 4.4), (-9.6, 13.0), (-6.4, 12.2), (-9.8, 24.2), (-6.5, 27.2), (-4.2, 26.0), (-15.8, 1.1), (-14.4, -3.2), (-16.4, -2.2)], 0.02, 8)
    for x, y, z in ((-9.8, 24.2, 1.5), (-6.5, 27.2, 1.5), (-4.2, 26.0, 1.5)):
        laid(p, "env_b", x + 0.5, y + 0.6, z + 0.02, 0.6, 40 * x)
    yield p
    # a mail bag that could not take it any more
    p = R(203)
    x, y = -7.4, -2.3
    lathe(p, [(0, 0), (0.7, 0.02), (0.98, 0.35), (1.0, 0.95), (0.86, 1.5), (0.92, 1.85), (0.84, 1.86), (0.74, 1.5, "#6d6250"), (0.5, 0.7, "#6d6250"), (0, 0.6, "#6d6250")], 12, "#b9a77e", DENIM, crease=80)
    crumple(p, lambda c: Vector((c.x * 1.05, c.y * (0.62 if c.z > 0.8 else 0.8), c.z)) * (1 + p.rng.uniform(-0.05, 0.05)))
    p.turn(80, "X").turn(-128, "Z").move(-5.9, -3.1, 0.62)
    letters_heap(p, x - 0.5, y + 0.7, 0, 1.15, 0.34, 40, 31)
    r = random.Random(12)
    pts = []
    for i in range(34):
        a, q = r.uniform(1.6, 4.0), r.uniform(0.6, 3.4)
        pts.append((min(-5.4, max(-12.4, -6.4 + math.cos(a) * q * 1.3)), min(1.6, max(-3.7, -2.6 + math.sin(a) * q))))
    loose_letters(p, pts, 0.02, 5)
    yield p


def alley_first():
    """The first leg: posters on both sides, and straight ahead a hand that knows the way."""
    p = R(211)                                                                   # south side
    siding(p, 0, 6.4, 0, 12.6, "#7a3d63", 2)
    siding(p, 6.4, 12, 0, 10.2, shade(TEAL, 0.92), 2)
    siding(p, 0, 6.4, 0, 1.5, "#4c2a49", 3, -0.06, 0.08)
    shelf(p, 0, 6.6, 6.0, 0.4, 0.4, KRAFT)
    shelf(p, 6.2, 12, 5.4, 0.5, 0.4, KRAFT)
    shelf(p, 0, 6.6, 12.9, 0.7, 0.7, KRAFT)
    shelf(p, 6.4, 12, 10.6, 0.7, 0.7, KRAFT)
    pane(p, 2.0, 7.4, 1.8, 2.2, "#ff9f5a", CREAM)
    pane(p, 4.7, 7.4, 1.5, 2.2, AMBER, CREAM)
    pane(p, 8.0, 6.6, 1.7, 2.0, AMBER, SAND)
    pane(p, 10.4, 6.6, 1.7, 2.0, "#8fd8ff", SAND, k=12)
    p.printed("bricks", 4.0, 4.0, 3.2, -0.02, 0, "#7a3d63")
    bill(p, "poster_sea", 8.0, 2.5, 2.7, 0.0, -2)
    bill(p, "lost_cat", 9.75, 2.2, 1.9, 0.0, 3)
    bill(p, "poster_party", 10.95, 2.75, 1.7, -0.012, -4)
    bill(p, "poster_glove", 10.7, 1.45, 1.35, -0.03, 5)
    p.printed("tear", 7.1, 4.4, 0.8, -0.02, 12, TEAL)
    pipe(p, [(6.35, -0.16, 0), (6.35, -0.16, 5.0), (6.0, -0.3, 5.5), (6.0, -0.3, 12.4)], 0.13, CORAL, PLASTIC, rings=(0.08, 0.3, 0.8))
    gooseneck(p, 5.0, 4.6, 0.95, color=TEAL, light="#ffc46a", cone=4.2, power=0.34)
    vent(p, 1.2, 3.3, 1.2, 0.9, STEEL, 0)
    p.box(0.8, 0.18, 1.1, "#5c6482", mat=TIN, bottom=True).move(2.9, -0.09, 1.9)
    cord(p, (2.9, -0.1, 3.0), (2.9, -0.1, 6.0), 0, 0.03)
    yield up(p, AS)
    p = R(215)                                                                   # above the gate, for whoever looks back
    siding(p, 0, 6, 5.4, 11.2, "#5b4a86", 2)
    shelf(p, -0.1, 6.1, 5.75, 0.3, 0.4, KRAFT)
    shelf(p, -0.1, 6.1, 11.5, 0.6, 0.6, KRAFT)
    pane(p, 1.5, 8.4, 1.5, 1.6, "#8fd8ff", CREAM, k=19)
    p.text("NO RETURNS", 0.72, CREAM, 0.05, "SairaStencilOne-Regular", 3.0, -0.04, 6.75, res=1, mat=PAPER)
    gooseneck(p, 4.5, 8.3, 0.7, 0, MUST, r=0.22, cone=2.2, power=0.3)
    yield up(p, AG)
    glows(AG, 4.5, -0.8, 7.7, "#ffc27a", 45)
    glows(AS, 5.0, -1.1, 4.1, "#ffbe6a", 90)
    p = R(212)                                                                   # north side
    siding(p, 0, 6, 0, 11.4, BRICK, 2)
    wainscot(p, 0, 6, 0, 1.5, "#5c2a33", 3, ((1.8, 2.5),))
    shelf(p, 0, 6.2, 5.6, 0.45, 0.4, KRAFT)
    shelf(p, 0, 6.3, 11.7, 0.7, 0.7, KRAFT)
    p.printed("bricks", 4.0, 9.0, 3.4, -0.02, 0, BRICK)
    pane(p, 1.7, 6.8, 1.7, 2.1, AMBER, CREAM, k=5)
    door(p, 1.8, 0, 2.1, 3.9, "#40506f", rim="#c9a06a")
    p.digits(39, 1.8, 4.5, 0.5, -0.02, BRICK)
    bill(p, "poster_hands", 4.3, 2.88, 2.5, 0.0, 2)
    bill(p, "poster_soap", 5.5, 2.5, 1.6, -0.03, -5)
    p.printed("chalk_tally", 3.4, 0.9, 0.5, -0.075, 3, "#5c2a33")
    pipe(p, [(5.8, -0.14, 0), (5.8, -0.14, 11.2)], 0.10, "#6f8fb0", TIN, rings=(0.12, 0.5, 0.9))
    yield up(p, AN)
    p = R(213)                                                                   # straight ahead (x 22 .. 28 of the east wall)
    siding(p, 22, 28, 0, 13.2, shade(NAVY, 1.18), 2)
    siding(p, 22, 28, 0, 1.5, DEEP, 3, -0.06, 0.08)
    shelf(p, 21.9, 28, 6.7, 0.5, 0.45, KRAFT)
    shelf(p, 21.7, 28, 13.6, 0.8, 0.8, KRAFT)
    pane(p, 23.7, 8.2, 1.8, 2.3, AMBER, CREAM, k=17)
    pane(p, 26.3, 8.2, 1.8, 2.3, "#ff9f5a", CREAM)
    p.printed("chalk_moon_post", 25.2, 1.95, 1.35, -0.02, -2, NAVY)
    # the hand
    m = p.mark()
    p.sheet(rrect(5.3, 3.1, 0.4, 25.0, 3.1, n=3), "#271a45", t=0.14, bevel=0.04).move(0, -0.42, 0)
    p.band(offset(rrect(5.3, 3.1, 0.4, 25.0, 3.1, n=3), -0.16), 0.05, MUST, y=-0.435)
    for x in (23.2, 26.8):
        bar(p, (x, -0.28, 3.5), (x, 0, 3.5), 0.05, STEEL, TIN)
        bar(p, (x, -0.28, 5.8), (x, 0, 5.8), 0.05, STEEL, TIN)
    hx, hz = 24.9, 4.62
    hand = [(1.05, -0.72), (0.30, -0.80), (-0.10, -0.74), (-0.30, -0.52), (-0.24, -0.34), (-0.42, -0.20), (-0.36, 0.0), (-0.52, 0.12), (-0.44, 0.30), (-1.55, 0.30), (-1.80, 0.46), (-1.55, 0.64), (-0.30, 0.66), (0.10, 1.02), (0.34, 1.12), (0.42, 0.94), (0.20, 0.62), (0.55, 0.66), (1.05, 0.58)]
    fill = smooth([(hx + x * 1.12, hz + z * 1.02) for x, z in hand], 1)
    p.sheet(fill, "#f0dcc0", t=0, mat=PAPER).move(0, -0.45, 0)
    q = [Vector(v) for v in [(hx + x * 1.12, hz + z * 1.02) for x, z in hand]]
    path = [q[0]] + [w for a, b in zip(q, q[1:]) for w in (a.lerp(b, 0.22), a.lerp(b, 0.78))] + [q[-1]]
    tube(p, [tuple(v) for v in path], PINK, 0.05, 6.5, -0.54, clip=0)
    for z in (-0.36, -0.08):                                                        # the fingers that are folded
        tube(p, [(hx - 0.10, hz + z), (hx + 0.28, hz + z - 0.03)], PINK, 0.035, 5, -0.54, clip=0)
    for i, c in enumerate((CYAN, "#ffd9ec", CYAN)):                                   # and a cuff
        tube(p, [(hx + 1.38 + 0.22 * i, hz - 0.80), (hx + 1.38 + 0.22 * i, hz + 0.66)], c, 0.05, 6, -0.54, clip=0)
    p.group(m)
    yield up(p, AE)


def alley_kitchen():
    """The back of the noodle kitchen: oiled paper in the window, the cook's shadow behind it."""
    p = R(221)
    c = "#9c4438"
    siding(p, 0, 8.6, 0, 13.0, c, 3)
    p.sheet(rect(8.6, 1.95, 4.3, 0), "#cbbf9f", t=0.05, mat=PLASTIC, bevel=0.0).move(0, -0.05, 0)       # tiles, as far as one can splash
    for i in range(1, 14):
        p.panel(0.025, 1.95, PAPER, "#8f8468", 0.614 * i, -0.06, 0)
    for i in range(1, 4):
        p.panel(8.6, 0.025, PAPER, "#8f8468", 4.3, -0.06, 0.49 * i)
    shelf(p, 0, 8.7, 6.2, 0.4, 0.4, KRAFT)
    shelf(p, 0, 8.8, 13.3, 0.7, 0.7, KRAFT)
    p.printed("bricks", 2.2, 10.6, 3.0, -0.02, 0, c)
    p.printed("bricks", 7.0, 8.4, 2.6, -0.02, 180, c)
    pane(p, 1.9, 7.6, 1.6, 2.0, "#8fd8ff", CREAM, k=40)
    yield up(p, AW)
    p = R(222)
    x, z, w, h = 4.1, 2.45, 4.6, 2.35
    lit_paper(p, x, z, w, h, -0.02, "#e8721e", "#ffcf6a", (0.42, 0.40))
    steady(whole(p))
    frame(p, x, z, w, h, 0.2, 0.2, "#7d2f2a", 0, WOOD)
    for i in (1, 2, 3):
        p.sheet(rect(0.09, h, x - w / 2 + w * i / 4, z), "#7d2f2a", t=0.06, mat=WOOD).move(0, -0.18, 0)
    p.sheet(rect(w, 0.08, x, z + h * 0.70), "#7d2f2a", t=0.06, mat=WOOD).move(0, -0.185, 0)
    shelf(p, x - w / 2 - 0.4, x + w / 2 + 0.4, z - 0.2, 0.2, 0.2, LOLLY)
    p.slab(w + 1.2, 1.3, 0.12, "#7d2f2a", layers=1, joints=False).turn(9, "X").move(x, -1.25, z + h + 0.42)       # a little roof
    for i in range(5):                                                             # and strips of cloth below it
        k = x - w / 2 + 0.25 + i * (w - 0.5) / 4
        p.sheet([(k - 0.42, 0), (k - 0.40, -0.55), (k + 0.40, -0.55), (k + 0.42, 0)][::-1], ("#2c3f7a", CREAM)[i % 2], t=0.015, mat=DENIM, back=True).move(0, -1.2, z + h + 0.36)
    for i, (r_, q) in enumerate(((0.34, 0), (0.26, 8), (0.30, -6))):                     # pans, out to dry
        a = 7.15 + 0.62 * i
        p.stick((a, -0.12, 4.75), (a, -0.12, 4.1), 0.025, SOOT, 4, WOOD)
        lathe(p, [(0, 0.07, "#34343f"), (r_ * 0.80, 0.07, "#34343f"), (r_ * 0.95, 0.0, "#7c8094"), (r_, 0, "#7c8094"), (r_ * 0.86, 0.10, "#4a4a5c"), (0, 0.10)], 14, "#4a4a5c", TIN).turn(90, "X").turn(q, "Y").move(a, -0.02, 3.8)
    bar(p, (6.8, -0.12, 4.78), (8.6, -0.12, 4.78), 0.03, LOLLY)
    bill(p, "menu_long", 0.95, 3.25, 1.7, 0, -2)
    bent_word(p, "OPEN", 0.62, GREEN, 0.95, 4.75, -0.16, 0.032, glow=7)
    p.sheet(rrect(2.1, 0.95, 0.16, 0.95, 4.58, n=2), DEEP, t=0.06, bevel=0.02).move(0, -0.08, 0)
    yield up(p, AW)
    glows(AW, x, -1.0, 3.4, "#ff9d3e", 170, 0.8)
    p = R(223)                                                                   # where the smells come out
    p.box(1.5, 0.26, 0.95, STEEL, mat=TIN, bottom=True).move(4.0, -0.13, 0.55)
    for i in range(5):
        p.box(1.24, 0.06, 0.07, "#2a2838", mat=PLASTIC).move(4.0, -0.27, 0.68 + 0.16 * i)
    lathe(p, [(0.44, 0, STEEL, TIN), (0.44, 5.6, STEEL, TIN), (0.44, 5.6)], 12, STEEL, TIN).move(8.05, -0.55, 6.6)
    for k in (6.6, 8.3, 10.0, 11.7):
        p.tube(0.49, 0.12, IRON, 12, mat=TIN, open_=True).move(8.05, -0.55, k)
    lathe(p, [(0.4, 4.72, "#2a2838"), (0.95, 4.6), (0.95, 4.72), (0.44, 5.1)], 12, STEEL, TIN).move(8.05, -0.55, 0.3)       # the hood over the pans
    lathe(p, [(0.44, 0), (0.44, 1.5)], 12, STEEL, TIN).move(8.05, -0.55, 5.3)
    lathe(p, [(0.85, 0), (0.05, 0.5)], 12, IRON, TIN).move(8.05, -0.55, 12.5)
    for s in (-1, 1):
        bar(p, (8.05 + s * 0.3, -0.55, 12.1), (8.05 + s * 0.45, -0.55, 12.55), 0.03, IRON, TIN)
    pipe(p, [(0.25, -0.13, 0), (0.25, -0.13, 5.6), (0.6, -0.2, 6.6), (0.6, -0.2, 12.8)], 0.11, MUST, PLASTIC, rings=(0.1, 0.35, 0.8))
    pipe(p, [(4.75, -0.12, 1.0), (6.7, -0.12, 1.0), (6.7, -0.12, 2.0), (8.4, -0.12, 2.0)], 0.07, "#6f8fb0", TIN, rings=(0.3,))
    yield up(p, AW)


def cook():
    """The cook as a shadow: apron, a hat like a muffin case. Origin: middle of the lower edge of his window."""
    p = R(224)
    body = [(-0.74, 0), (0.78, 0), (0.80, 0.45), (0.66, 0.86), (0.36, 1.02), (0.24, 1.08), (0.30, 1.22), (0.32, 1.40), (0.24, 1.55), (0.38, 1.66), (0.44, 1.88), (0.28, 2.05), (0.02, 2.00), (-0.24, 2.08), (-0.42, 1.90), (-0.36, 1.68), (-0.24, 1.55), (-0.30, 1.44), (-0.46, 1.36), (-0.44, 1.28), (-0.30, 1.24), (-0.32, 1.14), (-0.24, 1.06), (-0.46, 0.98), (-0.68, 0.80)]
    p.sheet(body, "#2a1020", t=0.012, mat=PAPER, back=True)
    p.sheet([(-1.75, 0), (-0.75, 0), (-0.72, 0.5), (-1.78, 0.5)], "#2a1020", t=0.012, mat=PAPER, back=True).move(0, 0.014, 0)              # his pot
    return p


def cook_arm():
    """His arm with chopsticks and a noodle that does not end. Origin: his shoulder."""
    p = R(225)
    p.sheet([(0.10, -0.12), (0.12, 0.12), (-0.62, 0.42), (-0.70, 0.30)], "#2a1020", t=0.012, mat=PAPER, back=True)
    p.sheet([(-0.58, 0.40), (-1.30, 0.62), (-1.31, 0.58), (-0.60, 0.33)], "#2a1020", t=0.012, mat=PAPER, back=True)
    for i, x in enumerate((-1.22, -1.12, -1.02)):
        p.sheet([(x, 0.60 - 0.04 * i), (x + 0.05, 0.58 - 0.04 * i), (x + 0.03 + 0.02 * i, -0.75), (x - 0.02 + 0.02 * i, -0.75)][::-1], "#2a1020", t=0.012, mat=PAPER, back=True)
    return p


def alley_west():
    """Beyond the kitchen: bins, the footbridge's door, the steps, a doorway, a machine that glows, the letter flap."""
    p = R(231)
    siding(p, 8.6, 12.6, 0, 11.0, "#3f8f92", 1)
    siding(p, 12.6, 19.0, 0, 8.4, "#7a4b78", 2)
    siding(p, 19.0, 28.0, 0, 8.9, "#b06a48", 3)
    siding(p, 8.6, 12.6, 0, 1.5, "#2a5f68", 2, -0.06, 0.08)
    wainscot(p, 15.6, 28.0, 1.5, 2.9, "#4c2a49", 5, ((17.3, 2.6),))
    shelf(p, 8.5, 12.7, 11.3, 0.7, 0.7, KRAFT)
    shelf(p, 12.6, 19.1, 8.7, 0.7, 0.7, KRAFT)
    shelf(p, 19.1, 28.0, 9.2, 0.7, 0.7, KRAFT)
    shelf(p, 12.7, 28.0, 6.4, 0.35, 0.4, KRAFT)
    p.printed("bricks", 14.2, 4.6, 3.0, -0.02, 0, "#7a4b78")
    p.printed("bricks", 26.0, 7.8, 1.9, -0.02, 180, "#b06a48")
    door(p, 10.4, 7.0, 1.7, 3.1, CORAL, rim=SAND, letters=False)                         # to the bridge
    bill(p, "poster_sea", 11.7, 2.72, 2.1, 0, 3)
    bill(p, "poster_party", 10.2, 2.6, 1.6, 0, -3)
    pane(p, 14.4, 6.95, 1.5, 1.2, AMBER, CREAM, bars=(1, 0))
    pane(p, 17.4, 6.95, 1.5, 1.2, "#ff9f5a", CREAM, bars=(1, 0))
    for x, k in ((20.6, 3), (23.4, 22), (26.6, 50)):
        pane(p, x, 7.0, 1.7, 1.4, (AMBER, "#8fd8ff", AMBER)[k % 3], SAND, bars=(1, 0), k=k)
    # the doorway with a mat
    x = 17.3
    door(p, x, 1.5, 2.2, 3.9, "#2f7f86", glass="#ffbe6a", rim="#e6c892")
    p.slab(3.3, 1.0, 0.16, KRAFT, layers=1).turn(8, "X").move(x, -0.95, 5.72)
    p.printed("mat", 0, 0, 0.72, 0, 0, SLATE).lay(x, -0.62, 1.52)
    p.printed("staff", x + 1.75, 3.6, 0.5, -0.02, -3, "#7a4b78")
    pipe(p, [(12.62, -0.14, 0), (12.62, -0.14, 6.0), (12.9, -0.3, 6.5), (12.9, -0.3, 8.6)], 0.12, "#d9a03c", PLASTIC, rings=(0.15, 0.5))
    pipe(p, [(27.6, -0.13, 1.5), (27.6, -0.13, 8.8)], 0.11, TEAL, PLASTIC, rings=(0.2, 0.7))
    yield up(p, AW)
    p = R(232)                                                                    # one line of light shows the way, all along the wall
    tube(p, [(9.0, 5.75), (15.6, 5.75), (15.6, 6.05), (27.88, 6.05)], PINK, 0.05, 7.5, -0.16, clip=2.2)
    # the flap: a frame of brass, and what sticks out of it
    x, z = 24.6, 5.2
    frame(p, x, z - 1.6, 1.62, 1.6, 0.17, 0.16, BRASS, 0, TIN)
    p.panel(1.62, 1.6, PLASTIC, "#17122a", x, -0.015, z - 1.6)
    studs(p, [(x + sx * 0.90, z - 0.8 + sz * 0.8) for sx in (-1, 1) for sz in (-1, 0, 1)], 0.05, shade(BRASS, 1.2), -0.16)
    p.printed("unknown", x, z + 0.46, 0.36, -0.02, 2, "#b06a48")
    for i, (a, b, q) in enumerate(((-0.5, 0.10, 14), (-0.1, 0.05, -20), (0.42, 0.12, 30), (0.2, 0.0, 65))):
        p.printed(("env_b", "env_a", "env_d", "env_c")[i], x + a, z - 1.5 + b, 0.55, -0.20 - 0.02 * i, q, CREAM)
    p.sheet(rect(0.9, 0.6, x - 0.2, z - 1.9), CREAM, t=0.01, mat=PAPER, back=True).turn(-24, "X").move(0, -1.1, 1.0)
    yield up(p, AW)
    # bins
    p = R(233)
    for id, c, name in (("alley.bin_a", "#8f9ab4", "fizz_front"), ("alley.bin_b", "#a0907c", "menu_long")):
        bx, by, _ = plan.P.solids[id]["at"]
        lathe(p, [(0.50, 0), (0.56, 0.06), (0.56, 0.5), (0.585, 0.53), (0.56, 0.56), (0.57, 1.1), (0.595, 1.13), (0.57, 1.16), (0.58, 1.5), (0.62, 1.54), (0.62, 1.62), (0.55, 1.62)] + ([(0.5, 1.75), (0.1, 1.80), (0, 1.80)] if id.endswith("a") else [(0.5, 1.2, "#3a3548"), (0, 1.15, "#3a3548")]), 14, c, TIN, crease=60).move(bx, by, 0)
        wrapped(p, name, bx, by, 0.80, 0.57, 0.50, 0 if id.endswith("a") else 20, w=0.95, on=c, n=5, out=0.03)
        for s in (0, 180):
            p.wire([(0.60, -0.14, 1.35), (0.72, -0.14, 1.28), (0.72, 0.14, 1.28), (0.60, 0.14, 1.35)], 0.025, IRON, TIN, k=4).turn(s + 40, "Z").move(bx, by, 0)
    bx, by, _ = plan.P.solids["alley.bin_b"]["at"]
    for i in range(6):
        a = i * 1.1
        p.ball(0.24, ("#efe2c8", "#e4c0b0", "#cfd8dc")[i % 3], 6, 4, PAPER).move(bx + math.cos(a) * 0.28, by + math.sin(a) * 0.28, 1.5 + 0.12 * (i % 2))
    p.stick((bx - 0.1, by + 0.1, 1.2), (bx + 0.25, by - 0.35, 2.35), 0.05, CORAL, 7, PLASTIC)
    yield p


def flap():
    """The letter flap in the wall. Origin: its upper edge, where it is hinged; it looks at us."""
    p = R(234)
    p.sheet(rect(1.56, 1.54, 0, -1.56), "#d8a748", t=0.05, mat=TIN, bevel=0.02, back=True).move(0, -0.05, 0)
    p.sheet(rect(1.30, 1.26, 0, -1.42), "#b98a34", t=0.02, mat=TIN, bevel=0.008).move(0, -0.068, 0)
    p.text("LETTERS", 0.34, "#5a3a12", 0.02, "BarlowCondensed-Bold", 0, -0.08, -0.74, res=1)
    p.text("OUT", 0.34, "#5a3a12", 0.02, "BarlowCondensed-Bold", 0, -0.08, -1.12, res=1)
    p.stick((-0.80, -0.01, 0), (0.80, -0.01, 0), 0.045, BRASS, 7, TIN)
    p.wire([(-0.22, -0.07, -1.36), (-0.20, -0.17, -1.34), (0.20, -0.17, -1.34), (0.22, -0.07, -1.36)], 0.025, BRASS, TIN, k=5)
    return p


def alley_vendor():
    """A machine that sells cold drinks and warm words. The brightest thing up here."""
    x0, x1, y0, y1, z0, z1 = solid("alley.vendor")
    side = (x1, y0, x1, y1)
    w, h, d = y1 - y0, z1 - z0, x1 - x0
    p = R(241)
    c = "#d5503f"
    hole = rect(w - 0.62, 2.35, w / 2 - 0.10, 1.22)
    p.sheet(rrect(w, h, 0.18, w / 2, 0, n=2), c, t=0.12, mat=PLASTIC, bevel=0.05, holes=[hole])
    for s in (0, 1):
        k = p.mark()
        p.sheet(rect(d - 0.1, h - 0.1, 0, 0), shade(c, 0.85), t=0.05, mat=PLASTIC, bevel=0.0)
        p.decal(rect(d - 0.1, 0.5, 0, 0.55), CREAM, PLASTIC, y=-0.012)
        p.printed("fizz_front", 0, 2.35, 1.5, -0.015, 0, c)
        p.group(k).turn(-90 if s == 0 else 90, "Z").move(0.02 if s == 0 else w - 0.02, d / 2 + 0.06, 0)
    p.sheet(rect(w - 0.1, d, w / 2, 0), shade(c, 1.1), t=0.0, mat=PLASTIC).lay(0, 0, h - 0.04)
    a, b = w / 2 - 0.10 - (w - 0.62) / 2, w / 2 - 0.10 + (w - 0.62) / 2
    recess(p, a, b, 1.22, 3.57, 0.5, "#fff2d0", "#d8c49a", "#d8c49a", PLASTIC, 0.10, PLASTIC)
    p.panel(b - a, 2.35, PULSE, "#9fe8d8", (a + b) / 2, 0.55, 1.22, "unit")
    steady(p)
    for j in range(3):                                                              # what there is
        zz = 1.24 + 0.78 * j
        p.box(b - a, 0.36, 0.05, STEEL, mat=TIN).move((a + b) / 2, 0.34, zz)
        for i in range(5):
            col = (CORAL, TEAL, MUST, ROSE, "#7f8fd0", "#8fcb6a")[(i + j * 2) % 6]
            q = a + (b - a) * (i + 0.5) / 5
            if (i, j) == (3, 1):
                continue
            lathe(p, [(0.105, 0, col, PLASTIC), (0.115, 0.30, col, PLASTIC), (0.05, 0.42, CREAM, PLASTIC), (0.05, 0.50, CREAM, PLASTIC), (0, 0.50)], 7, col, PLASTIC).move(q, 0.30, zz + 0.05)
    p.printed("glass", (a + b) / 2, 2.4, 2.35, 0.03, 0, "#ffffff", w=b - a)
    p.printed("fizz_front", w / 2, 0.62, 0.98, -0.02, 0, c, w=1.5)
    for i in range(5):                                                              # buttons, a slot, a mouth it gives things out of
        glim(p, w - 0.24, -0.03, 3.3 - 0.24 * i, 0.055, (MUST, CYAN, PINK, GREEN, AMBER)[i], 3.5)
    p.box(0.20, 0.06, 0.34, STEEL, mat=TIN, bottom=True).move(w - 0.24, -0.03, 1.72)
    p.panel(0.03, 0.18, PLASTIC, "#17122a", w - 0.24, -0.068, 1.80)
    tube(p, offset(rrect(w - 0.62, 2.35, 0.14, w / 2 - 0.10, 1.22, n=2), 0.09), "#8ffff0", 0.04, 6, -0.05, closed=True, clip=0)
    whole(p)
    yield p.stand(*side, z0)
    LIGHTS.append(screen_light(x1 + 0.15, (y0 + y1) / 2, z0 + 2.4, x1 + 3, (y0 + y1) / 2, z0 + 1.6, "#a8ffe8", 130, 1.7, 2.3))


def alley_east():
    """The other side: parcels nobody collects, a fire escape of paper clips, a window with a cat on its sill."""
    p = R(251)
    siding(p, 0, 6.6, 0, 9.4, shade(TEAL, 0.86), 2)
    siding(p, 6.6, 14.2, 0, 13.4, "#74406e", 2)
    siding(p, 14.2, 22, 0, 11.4, "#b5583f", 2)
    siding(p, 0, 6.4, 1.5, 2.9, "#235660", 3, -0.06, 0.08)
    siding(p, 10.0, 22, 0, 1.5, "#54283a", 4, -0.06, 0.08)
    shelf(p, 0, 6.8, 9.8, 0.7, 0.7, KRAFT)
    shelf(p, 6.5, 14.3, 13.7, 0.8, 0.7, KRAFT)
    shelf(p, 14.3, 22.1, 11.7, 0.8, 0.7, KRAFT)
    shelf(p, 6.6, 14.2, 6.9, 0.35, 0.45, KRAFT)
    pane(p, 1.7, 7.0, 1.7, 1.7, AMBER, CREAM, k=8)
    pane(p, 4.6, 7.0, 1.7, 1.7, "#ff9f5a", CREAM, k=33)
    pane(p, 8.5, 8.0, 1.8, 2.3, AMBER, CREAM, k=20)
    pane(p, 12.2, 8.0, 1.8, 2.3, "#8fd8ff", CREAM, k=11)
    pane(p, 18.0, 8.6, 1.8, 1.9, "#ff9f5a", SAND, k=2)
    pane(p, 20.8, 8.6, 1.6, 1.9, AMBER, SAND, k=45)
    p.printed("bricks", 9.4, 4.4, 3.4, -0.02, 0, "#74406e")
    p.printed("bricks", 20.0, 6.6, 2.8, -0.02, 180, "#b5583f")
    # her window
    x, z = 15.6, 4.6
    pane(p, x, z + 0.18, 2.3, 2.2, "#ffc46a", CREAM, bars=(1, 0), sill=0.62, k=7)
    for s in (-1, 1):                                                               # shutters
        p.sheet(rect(0.95, 2.4, x + s * 1.82, z + 0.08), "#2f7f86", t=0.08, mat=WOOD, bevel=0.02, turned=True).move(0, -0.08, 0)
        for i in range(6):
            p.panel(0.72, 0.05, PAPER, "#1f5a62", x + s * 1.82, -0.095, z + 0.34 + 0.34 * i)
    bill(p, "lost_cat", 15.5, 2.6, 1.9, 0, -2)
    bill(p, "poster_stamp", 13.2, 2.75, 2.2, 0, 2)
    bill(p, "poster_pair", 17.7, 2.65, 1.9, 0, 3)
    p.printed("chalk_mind", 20.4, 2.7, 0.95, -0.02, -4, "#b5583f")
    frame(p, 18.75, 2.45, 0.86, 0.5, 0.09, 0.09, STEEL, 0, TIN)                          # and somebody is
    p.panel(0.86, 0.5, PLASTIC, "#100d1c", 18.75, -0.015, 2.45)
    ball_eye(p, 18.57, 2.69, 0.13, -0.02, "#6fd06a", 12, 3)
    ball_eye(p, 18.93, 2.71, 0.105, -0.02, "#6fd06a", 12, 3)
    pipe(p, [(14.15, -0.14, 0), (14.15, -0.14, 11.2)], 0.12, "#6f8fb0", TIN, rings=(0.1, 0.45, 0.8))
    pipe(p, [(6.5, -0.14, 1.5), (6.5, -0.14, 6.2), (7.0, -0.3, 6.7), (7.0, -0.3, 13.0)], 0.12, CORAL, PLASTIC, rings=(0.1, 0.5, 0.8))
    p.box(0.9, 0.2, 1.2, "#5c6482", mat=TIN, bottom=True).move(19.4, -0.1, 3.6)
    cord(p, (19.4, -0.1, 4.8), (21.6, -0.1, 6.4), 0.3, 0.03)
    # where the bridge comes in
    door(p, 11.6, 7.0, 1.7, 3.1, MUST, rim=SAND, letters=False)
    yield up(p, AE)
    glows(AE, 15.6, -0.9, 5.6, "#ffb85a", 60)
    p = R(252)                                                                    # the fire escape
    for z, a, b in ((6.0, 17.4, 21.8), (9.6, 17.4, 21.8)):
        for i in range(5):
            p.sheet(rect(b - a, 0.19, (a + b) / 2, -1.12 + 0.225 * i), shade(LOLLY, 0.78 + 0.08 * (i % 2)), t=0.07, mat=WOOD, bevel=0.015).lay(0, 0, z)
        p._quad((a, 0, z - 0.07), (b - a, 0, 0), (0, -1.15, 0), shade(LOLLY, 0.45), WOOD)
        clip_rail(p, a, b, z, -1.10, 1.05)
        for x in (a + 0.3, b - 0.3):
            bar(p, (x, -1.05, z - 0.05), (x, 0.0, z - 1.05), 0.045, IRON, TIN)
        clip_rail(p, -1.1, 0.0, z, a, 1.05, n=1, side=True)
    for s in (-1, 1):                                                               # its ladder
        bar(p, (21.2 + s * 0.28, -0.45, 6.0), (21.2 + s * 0.28, -0.75, 10.6), 0.035, STEEL, TIN)
    for i in range(12):
        bar(p, (20.92, -0.46 - 0.025 * i, 6.3 + 0.36 * i), (21.48, -0.46 - 0.025 * i, 6.3 + 0.36 * i), 0.025, STEEL, TIN)
    plant(p, 18.0, 6.0, -0.75, 0.62, CORAL)
    plant(p, 19.1, 9.6, -0.75, 0.7, MUST, "#4fbf6a")
    plant(p, 20.6, 6.0, -0.8, 0.5, "#7f8fd0", "#3aa06a")
    yield up(p, AE)
    p = R(253)                                                                    # the awning over the parcels
    x0, x1, z = 0.4, 5.9, 5.6
    n = 9
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        c = (CREAM, "#c8566a")[i % 2]
        p.poly([(a, -2.0, z - 0.75), (b, -2.0, z - 0.75), (b, 0, z), (a, 0, z)], c, KNIT, both=False)
        p._quad((a, 0, z - 0.03), (b - a, 0, 0), (0, -2.0, -0.75), shade(c, 0.6), KNIT)
        p.sheet([(a, 0)] + [(a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * g / 4)), -0.30 * math.sin(math.pi * g / 4) ** 0.7) for g in range(1, 4)] + [(b, 0)], c, t=0.02, mat=KNIT, back=True).move(0, -2.01, z - 0.75)
    for x in (x0, x1):
        bar(p, (x, -2.0, z - 0.78), (x, 0, z - 1.3), 0.035, STEEL, TIN)
    bar(p, (x0, -2.0, z - 0.78), (x1, -2.0, z - 0.78), 0.035, STEEL, TIN)
    board(p, "unclaimed", 3.15, 6.0, 3.6, 0, SOOT, 0.10)
    shade_lamp(p, 1.6, -1.1, 4.75, 0.24, NAVY, "#ffd08a", 2.6, 0.26)
    shade_lamp(p, 4.7, -1.1, 4.75, 0.24, NAVY, "#ffd08a", 2.6, 0.26)
    yield up(p, AE)
    glows(AE, 1.6, -1.3, 4.3, "#ffc27a", 60)
    glows(AE, 4.7, -1.3, 4.3, "#ffc27a", 60)


def cat():
    """She lives here. Origin: under her front paws."""
    p = R(261)
    c = "#2a2440"
    lathe(p, [(0, 0), (0.30, 0.0), (0.37, 0.16), (0.33, 0.45), (0.20, 0.72), (0.12, 0.80), (0, 0.82)], 12, c, KNIT).move(0, 0.12, 0)
    for v in p.last:
        v.co.y = 0.12 + (v.co.y - 0.12) * 1.15
    p.ball(0.265, c, 12, 8, KNIT, squash=0.88).move(0, 0.0, 0.92)
    for s in (-1, 1):
        p.sheet([(-0.12, 0), (0.12, 0), (0.02 * s, 0.24)], c, t=0.06, mat=KNIT, back=True).turn(s * 14, "Y").move(s * 0.155, 0.02, 1.08)
        p.sheet([(-0.06, 0.02), (0.06, 0.02), (0.01 * s, 0.15)], ROSE, t=0, mat=KNIT).turn(s * 14, "Y").move(s * 0.155, 0.012, 1.09)
        ball_eye(p, s * 0.115, 0.95, 0.082, -0.215, "#ffd23a", 12, 3)
        p.stick((s * 0.09, -0.12, 0.0), (s * 0.10, -0.02, 0.5), 0.065, c, 6, KNIT, r2=0.09)
        p.ball(0.085, "#efe6d4", 6, 4, KNIT, squash=0.6).move(s * 0.09, -0.16, 0.05)
        for k in (-1, 1):
            p.stick((s * 0.07, -0.25, 0.84), (s * 0.32, -0.24, 0.84 + 0.045 * k), 0.008, CREAM, 3, PLASTIC)
    p.ball(0.045, "#e8506a", 6, 4, PLASTIC).move(0, -0.262, 0.865)
    p.tube(0.17, 0.05, CORAL, 10, mat=KNIT, open_=True).move(0, 0.05, 0.735)
    p.ball(0.045, BRASS, 6, 4, TIN).move(0, -0.13, 0.72)
    return p


def cat_tail():
    """It hangs over the sill. Origin: where it begins."""
    p = R(262)
    pts = [(0, 0, 0), (0.05, -0.16, -0.06), (0.06, -0.24, -0.26), (0.02, -0.25, -0.50), (0.05, -0.26, -0.70), (0.16, -0.27, -0.80)]
    return worm(p, pts, [0.07, 0.072, 0.07, 0.066, 0.062, 0.045], "#2a2440", KNIT, 7)


WASH = [((-14.6, 2.0, 7.9), (-12.2, -4.0, 7.9), 0.4), ((-11, 4.6, 9.5), (-5, 4.6, 9.3), 0.35), ((-11, 9.2, 11.2), (-5, 9.2, 10.8), 0.4), ((-11, 16.2, 7.9), (-5, 16.2, 7.9), 0.35), ((-11, 20.4, 8.1), (-5, 20.4, 8.1), 0.4)]


def alley_above():
    """What hangs over one's head: somebody's footbridge with lights and a plant, cables, washing lines."""
    x0, x1, y0, y1, z0, z1 = solid("alley.bridge")
    p = R(271)
    for i in range(6):
        w = (y1 - y0) / 6
        p.sheet(rect(x1 - x0, w - 0.03, 0, -w / 2), shade(LOLLY, p.rng.uniform(0.8, 1.05)), t=0.10, mat=WOOD, bevel=0.02).lay((x0 + x1) / 2, y0 + w * (i + 0.5), z1)
    for y in (y0 + 0.1, y1 - 0.1):
        p.box(x1 - x0, 0.2, 0.55, shade(LOLLY, 0.75), mat=WOOD, bottom=True).move((x0 + x1) / 2, y, z0 + 0.12)
    p._quad((x0, y1, z1 - 0.12), (x1 - x0, 0, 0), (0, y0 - y1, 0), shade(LOLLY, 0.42), WOOD)
    for s, y in ((180, y0), (0, y1)):
        k = p.mark()
        n = 7
        for i in range(n + 1):
            p.sheet(rrect(0.16, 1.25, 0.07, -3 + 6 * i / n, 0, n=1), shade(LOLLY, p.rng.uniform(0.9, 1.08)), t=0.05, mat=WOOD, bevel=0.012, back=True, turned=True)
        for zz in (0.45, 1.05):
            p.sheet(rrect(6.0, 0.15, 0.06, 0, zz, n=1), LOLLY, t=0.05, mat=WOOD, bevel=0.012, back=True).move(0, -0.05, 0)
        p.group(k).face(s, (x0 + x1) / 2, y, z1)
    for x in (x0 + 0.7, x1 - 0.7):                                                # held up from below
        for y in (y0 + 0.2, y1 - 0.2):
            bar(p, (x, y, z0 + 0.15), (x0 if x < -8 else x1, y, z0 - 1.0), 0.07, shade(LOLLY, 0.7))
    plant(p, -10.3, z1, y0 + 0.4, 0.8, CORAL)
    plant(p, -6.1, z1, y0 + 0.45, 0.7, "#7f8fd0", "#57b86a")
    festoon(p, (x0, y0 - 0.12, z1 + 1.35), (x1, y0 - 0.12, z1 + 1.35), 0.55, ("#ffcf7a", "#ff8f6a", "#ffcf7a", "#8fe8ff"), 11, 0.08)
    festoon(p, (x0, y0 - 0.12, z0 + 0.1), (x1, y0 - 0.12, z0 + 0.1), 0.35, ("#ffcf7a",), 9, 0.07)
    yield p
    p = R(272)
    for a, b, s in WASH:                                                          # washing lines
        cord(p, a, b, s, 0.022, CREAM, 8, KNIT)
        for e in (a, b):
            p.ball(0.09, BRASS, 6, 4, TIN).move(*e)
    for i, t, yaw in ((1, 0.30, 180), (2, 0.85, 0), (3, 0.24, 180)):               # three socks out of the wind
        yield whole(wash_sock()).face(yaw, *on_line(i, t))
    for a, b, s in (((-11, 7.6, 11.0), (-5, 10.2, 10.4), 0.8), ((-11, 7.6, 11.1), (-5, 3.0, 11.6), 0.9), ((-11, 18.6, 8.2), (-5, 15.0, 12.0), 0.7), ((-17, 0.2, 9.6), (-5, -1.6, 10.6), 1.2), ((-16.8, 2.0, 7.0), (-9.6, -4, 9.2), 0.7), ((-5, 6.0, 9.8), (-11, 24.0, 8.6), 0.9)):
        cord(p, a, b, s, 0.028, SOOT, 8)
    yield p


def on_line(i, t):
    """Where washing hangs: on line i, t of the way along."""
    a, b, sag = WASH[i]
    q = Vector(a).lerp(Vector(b), t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    return round(q.x, 3), round(q.y, 3), round(q.z, 3)


def cloth(w, h, color, mat, seed, extra=None, wave=0.10):
    """Something on a washing line. Origin: the middle of its upper edge. It hangs in folds and has two sides."""
    p = R(seed)
    n, m = 6, 4
    pts = [[(-w / 2 + w * i / n, math.sin(i * 1.7 + seed) * wave * (0.25 + j / m), -h * j / m - 0.05 * math.sin(math.pi * i / n) * (j == 0)) for i in range(n + 1)] for j in range(m + 1)]
    for sgn in (1, -1):
        V = [[p.bm.verts.new((x, y - 0.004 * sgn, z)) for x, y, z in row] for row in pts]
        fs = []
        for j in range(m):
            for i in range(n):
                q = (V[j + 1][i], V[j + 1][i + 1], V[j][i + 1], V[j][i])
                f = p.bm.faces.new(q if sgn > 0 else q[::-1])
                f.smooth = True
                fs.append(f)
        p._paint(fs, color if sgn > 0 else shade(color, 0.85), mat, 1.0, "xz")
    for s in (-1, 1):
        p.box(0.07, 0.09, 0.22, LOLLY, mat=WOOD).move(s * w * 0.40, 0, -0.10)
    if extra:
        extra(p)
    return whole(p)


def wash_sheet():
    return cloth(2.1, 2.2, "#e9dcc4", KNIT, 281, wave=0.13)


def wash_tartan():
    return cloth(1.5, 1.7, "#f2e6d6", TARTAN, 282)


def wash_denim():
    """Trousers, for somebody with very short legs."""
    def legs(p):
        bmesh.ops.delete(p.bm, geom=[f for f in p.bm.faces if f.calc_area() > 0.02 and abs(f.calc_center_median().x) < 0.15 and f.calc_center_median().z < -0.6], context="FACES")
        for v in p.bm.verts:
            if v.co.z < -0.8 and abs(v.co.x) < 0.25:
                v.co.x *= 0.3
    return cloth(1.2, 1.35, "#4a63a4", DENIM, 283, legs)


def wash_sock():
    """One sock. There is never another."""
    p = R(284)
    o = smooth([(-0.17, 0), (0.17, 0), (0.17, -0.62), (0.50, -0.78), (0.52, -0.98), (0.30, -1.06), (-0.10, -1.0), (-0.19, -0.75)], 1)
    p.sheet(o, "#e8705a", t=0.06, mat=KNIT, bevel=0.02, back=True).move(0, -0.03, 0)
    for z in (-0.12, -0.30):
        p.sheet(rect(0.35, 0.09, 0, z), CREAM, t=0, mat=KNIT, back=False).move(0, -0.035, 0)
        p.sheet(rect(0.35, 0.09, 0, z), CREAM, t=0, mat=KNIT).turn(180, "Z").move(0, 0.035, 0)
    p.box(0.07, 0.10, 0.20, LOLLY, mat=WOOD).move(0, 0, -0.08)
    return p


def paper_lantern():
    """A lantern of tissue paper. Origin: the hook it hangs from."""
    p = R(285)
    prof = [(0.20, -0.22, SOOT, PLASTIC), (0.22, -0.28)]
    k = 6
    for i in range(k + 1):
        u = i / k
        prof.append(((0.20 + 0.30 * math.sin(math.pi * u) ** 0.7) * (1.0 if i % 2 else 0.90), -0.28 - 0.74 * u, "#ff6a35" if i % 2 else "#ff8a3c", PULSE))
    prof += [(0.20, -1.02, SOOT, PLASTIC), (0.17, -1.10, SOOT, PLASTIC), (0, -1.10)]
    lathe(p, prof[::-1], 10, "#ff6a35", PULSE)
    steady(p)
    p.stick((0, 0, -0.24), (0, 0, 0), 0.018, SOOT, 4, PLASTIC)
    p.sheet(rect(0.10, 0.34, 0, -1.44), CORAL, t=0.02, mat=KNIT, back=True)
    p.halo(0, -0.65, 1.15, "#ff7a30", 0, power=0.6, phase=STEADY)
    return p


def wall_light():
    """A lamp by a back door, and not a good one. Origin: where it is screwed to the wall."""
    p = R(286)
    p.sheet(circle(0.16, 10), IRON, t=0.05, mat=TIN).move(0, -0.05, 0)
    p.wire([(0, -0.04, 0), (0, -0.30, 0.10), (0, -0.42, 0.0)], 0.028, IRON, TIN, k=5)
    lathe(p, [(0.08, -0.03, "#fff0cc"), (0.26, -0.17), (0.27, -0.16), (0.10, 0.0), (0.05, 0.06)], 12, TEAL, PLASTIC).move(0, -0.42, 0)
    glim(p, 0, -0.42, -0.14, 0.085, "#ffd9a0", 7, 1.0)
    beam(p, (0, -0.42, -0.2), (0, -0.42, -2.7), 0.25, 1.1, "#ffd9a0", 0.5)
    return p


def alley_end():
    """The corner: dark in front, light and colour behind. A stage opening, and one is behind the scenes."""
    p = R(291)
    siding(p, 0, 6.2, 0, 10.4, "#4d3a78", 2)
    siding(p, 6.2, 11.0, 0, 9.0, "#3a2c5e", 2)
    siding(p, 0, 11.0, 1.5, 2.9, "#2c2148", 5, -0.06, 0.08)
    shelf(p, 0, 6.4, 10.7, 0.7, 0.7, KRAFT)
    pane(p, 1.6, 7.0, 1.7, 1.9, AMBER, CREAM, k=28)
    pane(p, 4.5, 7.0, 1.7, 1.9, "#ff9f5a", CREAM, k=13)
    # the tube from round the corner ends in an arrow
    tube(p, [(0.12, 6.05), (3.7, 6.05), (3.7, 4.35), (6.2, 4.35)], PINK, 0.05, 7.5, -0.16, clip=1.6)
    p.sheet([(x, z) for x, z in shift(arrow(3.4, 1.9, 0, 0, 0.42, 0.5), 7.7, 4.35)], "#24163f", t=0.1, bevel=0.03).move(0, -0.10, 0)
    tube(p, shift(arrow(3.1, 1.6, 0, 0, 0.42, 0.5), 7.7, 4.35), AMBER, 0.05, 6.5, -0.2, closed=True, clip=0)
    bulbs(p, [(6.5, 4.35), (8.9, 4.35)], "#ffd48a", 0.48, 0.07, -0.13, False)
    bill(p, "poster_sea", 2.35, 4.35, 2.5, 0, -2)
    bill(p, "bank_poster", 0.8, 4.1, 1.7, 0, 3)
    p.printed("chalk_this_way", 5.0, 3.35, 0.85, -0.02, 3, "#4d3a78")
    pipe(p, [(10.6, -0.14, 0.9), (10.6, -0.14, 8.8)], 0.11, "#5a5f86", TIN, rings=(0.2, 0.7))
    yield up(p, AB)
    p = R(292)                                                                    # the side of the way out
    siding(p, 0, 5.0, 0, 8.6, "#352a58", 2)
    siding(p, 0, 5.0, 0.2, 2.9, "#241c40", 2, -0.06, 0.08)
    p.printed("bricks", 2.0, 4.6, 2.6, -0.02, 0, "#352a58")
    bill(p, "programme", 3.1, 2.9, 2.2, -0.06, 2)
    pipe(p, [(4.6, -0.13, 1.5), (4.6, -0.13, 8.4)], 0.1, CORAL, PLASTIC, rings=(0.3, 0.8))
    yield up(p, AP)
    p = R(293)                                                                    # overhead: boards, and the hem of a curtain
    for i in range(4):
        p._quad((-5.0 + 1.25 * i, 30, 7.0 + 0.02 * (i % 2)), (1.25, 0, 0), (0, -6, 0), shade("#4a3a6a", 0.7 + 0.1 * (i % 2)), CARD)
        p._quad((-5.0 + 1.25 * i, 24, 7.12), (1.25, 0, 0), (0, 6, 0), shade("#4a3a6a", 1.0), CARD)
    for x in (-5.0, -2.9, -0.75):
        bar(p, (x, 24, 6.9), (x, 30, 6.9), 0.12, "#3a2c50")
    yield p
    for x, z, c, k in ((-4.95, 6.9, "#2c2048", 0), (-1.0, 6.85, "#4a2348", 1)):                # two hems, one behind the other
        p = R(294 + k)
        n = 6
        o = [(-3, 0), (3, 0), (3, -2.7), (2.72, -2.55)]
        for i in range(n):
            a, b = 2.55 - 5.1 * i / n, 2.55 - 5.1 * (i + 1) / n
            o += [(a + (b - a) * u, -0.95 - 0.42 * math.sin(math.pi * u) ** 0.75) for u in (0.0, 0.12, 0.3, 0.5, 0.7, 0.88)]
        o += [(-2.55, -0.95), (-2.72, -2.55), (-3, -2.7)]
        p.sheet(o, c, t=0.10, bevel=0.03, back=True)
        p.band([q for q in o[4:-2]], 0.06, MUST if k else "#8a6ab0", y=-0.012, closed=False)
        yield whole(p).face(90, x, 27, z)


def backs():
    """The backs of houses, for whoever looks over a wall from the yard or out of the alley: boards, and here and there somebody is up."""
    for i, (side, w, z0, z1, c, lit) in enumerate((((-0.45, 30.0, -0.45, 16.0), 14, 7.2, 15.6, "#24697a", ((3.2, 9.0, AMBER), (9.6, 9.0, "#ff9f5a"), (6.4, 12.4, "#8fd8ff"))),
                                                   ((-11.4, 11.0, -11.4, 2.0), 9, 7.6, 12.9, "#6d3148", ((2.5, 9.6, AMBER), (6.4, 9.6, "#ff9f5a"))))):
        p = R(298 + i)
        siding(p, 0, w, z0, z1, c, max(2, round(w / 5)), t=0.05)
        for x, z, g in lit:
            pane(p, x, z, 1.5, 1.7, g, CREAM, k=int(x * 7) % 60)
        yield up(p, side)


def alley_things():
    p = R(295)
    x0, x1, y0, y1, z0, z1 = solid("alley.parcels")
    parcel(p, (x0 + x1) / 2 - 0.05, (y0 + y1) / 2, z0, 1.75, 1.36, z1 - z0, KRAFT, labels=(("w", "address", 0.05, 0.1, 0.72, -3), ("s", "fragile", 0, 0.2, 0.5), ("n", "c_tuesday", 0, 0, 0.8)))
    parcel(p, (x0 + x1) / 2 + 0.1, (y0 + y1) / 2 + 0.05, z1 + 0.02, 1.2, 1.0, 0.62, SAND, 9, labels=(("w", "par_avion", 0, 0, 0.28, 3), ("s", "stamp_moon", 0, 0, 0.4)))
    x0, x1, y0, y1, z0, z1 = solid("alley.parcels_b")
    parcel(p, (x0 + x1) / 2, (y0 + y1) / 2, z0, 1.55, 0.98, z1 - z0, "#b98a55", labels=(("w", "fragile", 0, 0.1, 0.32, 2), ("s", "address", 0, 0, 0.6), ("n", "this_way_up", 0, 0, 0.8)))
    parcel(p, (x0 + x1) / 2 + 0.15, (y0 + y1) / 2, z1 + 0.02, 0.9, 0.7, 0.5, TEAL, -12, tape="#e8d2a0", labels=(("w", "stamp_moon", 0, 0, 0.34),))
    parcel(p, -10.4, 19.9, 1.5, 0.8, 0.9, 0.38, ROSE, 8, labels=(("e", "fragile", 0, 0, 0.18),))
    yield p


# =====================================================================================================================================
# Loading Street, the sunny side
# =====================================================================================================================================
CL, BK, GR = (30, 23, 30, 16), (30, 33, 30, 23), (30, 46, 30, 33)          # the clock, the bank, the grinder
EA, PR, EN = (30, 58, 30, 46), (30, 66, 30, 58), (30, 78, 30, 66)          # the arch, the printer, the envelope
SG = 0.25                                                                    # the pavement


def moulding(p, x0, x1, z, over=0.4, h=0.5, color=MAHO, mat=WOOD, y=0.0, steps_=3):
    """A cornice: every step sticks out a little further than the one below."""
    prof = [(y, z)]
    for i in range(steps_):
        o = over * ((i + 1) / steps_) ** 1.3
        a, b = z + h * i / steps_, z + h * (i + 1) / steps_
        prof += [(y - o + 0.03, a, shade(color, 0.72), mat), (y - o, a + 0.03, shade(color, 0.92 + 0.12 * i), mat), (y - o, b, shade(color, 1.2), mat)]
    prof.append((y + 0.05, z + h))
    return ext(p, prof, x0, x1, color, mat)


def dial(p, x, z, r, y=0.0, face="#ffe7b4", rim=BRASS, lit=True):
    """The face of a large clock, drawn in twelve strokes. Its hands are moving pieces."""
    p.sheet(circle(r * 1.10, 32, x, z), rim, t=0.16, mat=TIN, bevel=0.05).move(0, y - 0.16, 0)
    p.sheet(circle(r, 32, x, z), face, t=0, mat=PULSE if lit else PAPER).move(0, y - 0.175, 0)
    steady(p)
    for i in range(60):
        a = math.tau * i / 60
        big = i % 5 == 0
        if not big and r < 1.2:
            continue
        l, w = (0.17, 0.05) if big else (0.05, 0.016)
        c, s = math.sin(a), math.cos(a)
        q = [(x + (c * u * r + s * v * r), z + (s * u * r - c * v * r)) for u, v in ((0.93 - l, -w), (0.93, -w), (0.93, w), (0.93 - l, w))]
        p.poly([(u, y - 0.185, v) for u, v in q], INK, PAPER)
    return p


def small_clock(p, x, y, z, r, color, k):
    """One of the many: a rim, a printed face, painted hands that disagree with all the others."""
    p.sheet(circle(r, 14, x, z), color, t=0.09, mat=(WOOD, TIN, PLASTIC)[k % 3], bevel=0.03).move(0, y - 0.09, 0)
    p.printed("clock", x, z, r * 1.66, y - 0.105, 0, CREAM)
    for l, w, a in ((0.62, 0.05, 77 * k), (0.42, 0.07, 139 * k + 40)):
        b = math.radians(a)
        c, s = math.sin(b), math.cos(b)
        p.poly([(x + (c * u + s * v) * r, y - 0.118, z + (s * u - c * v) * r) for u, v in ((-0.1, -w), (l, -w * 0.4), (l, w * 0.4), (-0.1, w))], INK, PAPER)
    return p


def e_clock():
    """The clock mender lives in a grandfather clock. Somebody has to."""
    w, c = 7.0, MAHO
    p = R(301)
    siding(p, 0, w, 5.2, 12.4, "#3d5a66", 2)                                      # the wall it leans against
    p.sheet(rect(2.35, 4.95, 5.85, SG), c, t=0.12, mat=WOOD, bevel=0.03).move(0, -0.15, 0)
    yield up(p, CL)
    p = R(302)
    win_ = rect(3.7, 2.7, 2.55, 1.35)
    p.sheet(rect(4.70, 4.95, 2.33, SG), shade(c, 1.05), t=0.14, mat=WOOD, bevel=0.03, holes=[win_]).move(0, -0.17, 0)
    recess(p, 0.70, 4.40, 1.35, 4.05, 1.7, "#a3643c", "#6d3f26", "#5a3322", WOOD, -0.05)
    frame(p, 2.55, 1.35, 3.7, 2.7, 0.10, 0.08, BRASS, -0.16, TIN)
    shelf(p, 0.5, 4.6, 1.27, 0.2, 0.16, shade(c, 1.2), y=-0.02)
    k = 0
    for zz, rs in ((1.36, (0.38, 0.30, 0.44, 0.33)), (2.62, (0.30, 0.42, 0.34, 0.28))):     # they fill the shelves, none agrees with another
        if zz > 1.5:
            p.box(3.6, 0.7, 0.07, shade(c, 1.3), mat=WOOD, bottom=True).move(2.55, 1.25, zz - 0.07)
        x = 0.85
        for q in rs:
            k += 1
            small_clock(p, x + q, 0.9 + 0.2 * (k % 2), zz + q + 0.14, q, (BRASS, "#8f3f34", TEAL, "#caa56a", "#5a688f")[k % 5], k)
            p.box(q * 1.2, 0.3, 0.16, shade(c, 0.8), mat=WOOD).move(x + q, 1.0, zz)
            x += 2 * q + 0.14
    for x, q, n in ((1.2, 0.34, 11), (3.8, 0.28, 12), (2.45, 0.24, 13)):
        small_clock(p, x, 1.68, 3.75 - q * 0.4, q, (TEAL, BRASS, CORAL)[n % 3], n)
    tube(p, [(1.0, 0.25, 3.95), (4.1, 0.25, 3.95)], "#ffc878", 0.04, 6)
    p.printed("glass", 2.55, 2.7, 2.7, -0.10, 0, "#ffffff", w=3.7)
    door(p, 5.85, SG, 1.75, 3.6, "#2f6a66", -0.17, glass="#ffc46a", rim=BRASS)
    board(p, "shop_clock", 2.95, 4.70, 4.9, -0.18, BRASS, 0.10)
    for x in (0.9, 5.0):
        gooseneck(p, x, 5.05, 0.7, -0.2, BRASS, cone=1.6, r=0.2, power=0.3)
    moulding(p, -0.1, w + 0.1, 5.25, 0.75, 0.55, c)
    yield up(p, CL)
    shines(CL, 2.55, 0.6, 3.8, 2.4, -3.5, 0.2, "#ffc070", 150, 120)
    # the body, with a pendulum in it
    p = R(303)
    x0, x1, y = 1.0, 6.0, -0.95
    hole = rrect(2.9, 5.3, 1.2, 3.5, 6.35, n=5)
    p.sheet(rect(x1 - x0, 6.7, 3.5, 5.75), c, t=0.2, mat=WOOD, bevel=0.05, holes=[hole]).move(0, y, 0)
    for s, x in ((-1, x0), (1, x1)):
        p.sheet(rect(1.05, 6.7, 0, 5.75), shade(c, 0.85), t=0.05, mat=WOOD).turn(90 * s, "Z").move(x, y / 2, 0)
    p.band(offset(hole, 0.14), 0.12, BRASS, y=y - 0.02, mat=TIN)
    recess(p, 2.0, 5.0, 6.3, 11.7, 1.35, "#d98d3f", "#8a5230", "#8a5230", CARD, y + 0.12)
    p.printed("chalk_moon_face", 3.5, 9.6, 2.4, y + 1.44, 0, "#d98d3f")
    for x, zz in ((2.45, 8.6), (4.55, 7.7)):                                        # its weights
        p.stick((x, y + 0.75, zz), (x, y + 0.75, 11.7), 0.025, BRASS, 4, TIN)
        lathe(p, [(0, 0), (0.17, 0.03), (0.19, 0.1), (0.19, 1.2), (0.17, 1.28), (0, 1.32)], 10, BRASS, TIN).move(x, y + 0.75, zz - 1.3)
    p.printed("glass", 3.5, 9.0, 4.4, y + 0.06, 0, "#ffffff", w=2.7)
    for x in (x0 + 0.42, x1 - 0.42):                                               # turned half columns
        spun(p, [(0.16, 5.8), (0.24, 5.85, BRASS, TIN), (0.24, 6.1, BRASS, TIN), (0.15, 6.2, c, WOOD), (0.19, 7.2, c, WOOD), (0.13, 9.0, c, WOOD), (0.19, 10.9, c, WOOD), (0.15, 11.7, c, WOOD), (0.24, 11.8, BRASS, TIN), (0.24, 12.1, BRASS, TIN), (0.16, 12.2, BRASS, TIN)], 10, x, y - 0.05, 0)
    moulding(p, x0 - 0.15, x1 + 0.15, 11.9, 0.5, 0.5, c, y=y)
    yield up(p, CL)
    glows(CL, 3.5, -0.35, 10.9, "#ffae4a", 90)
    glows(CL, 3.5, -0.35, 7.0, "#ffae4a", 40)
    # the head
    p = R(304)
    y = -1.5
    top = [(-0.25, 12.4), (7.25, 12.4), (7.25, 16.4)] + arc(3.75, 14, 166, 14, 3.5, 15.5)[0:] + [(-0.25, 16.4)]
    p.sheet(top, shade(c, 1.05), t=0.25, mat=WOOD, bevel=0.06).move(0, y, 0)
    for s, x in ((-1, -0.25), (1, 7.25)):
        p.sheet(rect(1.6, 4.0, 0, 12.4), shade(c, 0.8), t=0.05, mat=WOOD).turn(90 * s, "Z").move(x, y / 2, 0)
    p._quad((-0.25, 0, 12.4), (7.5, 0, 0), (0, y, 0), shade(c, 0.5), WOOD)
    dial(p, 3.5, 14.75, 2.05, y)
    hour_hand(p, 3.5, y - 0.21, 14.75, 305, 1.85)
    for sx in (-1, 1):                                                             # spandrels
        for zz in (12.95, 16.45):
            p.sheet(star(0.34, 0.14, 4, 3.5 + sx * 2.75, zz), BRASS, t=0.05, mat=TIN, bevel=0.015).move(0, y - 0.05, 0)
    m = p.mark()                                                                   # the Moon goes by up there
    p.sheet(circle(0.95, 20, 3.5, 17.75), "#1c2659", t=0.05, mat=PAPER).move(0, y - 0.05, 0)
    p.ball(0.62, "#f3e6c4", 14, 8, PAPER, squash=1.0).size(1, 0.35, 1).move(3.5, y - 0.07, 17.75)
    for sx in (-1, 1):
        p.band(arc(0.12, 200, 340, 5, 3.5 + sx * 0.22, 17.86), 0.04, INK, y=y - 0.30, closed=False)
    p.band(arc(0.16, 205, 335, 5, 3.5, 17.64), 0.04, INK, y=y - 0.30, closed=False)
    p.group(m)
    for s in (-1, 1):                                                              # a swan neck on either side
        q = [(0.35, 18.6), (0.85, 19.1), (1.5, 19.15), (2.3, 18.5), (3.0, 17.4), (3.95, 16.75), (3.95, 16.35), (2.9, 16.7), (2.0, 17.6), (1.35, 18.3), (0.9, 18.35), (0.5, 18.2)]
        p.sheet(smooth([(3.5 + s * a, b + 0.1) for a, b in q], 1), shade(c, 1.18), t=0.3, mat=WOOD, bevel=0.06, back=True).move(0, y - 0.10, 0)
        cap_(p, 3.5 + s * 0.72, 18.75, 0.30, BRASS, y - 0.10, 10)
        spun(p, [(0.20, 12.45), (0.30, 12.5, BRASS, TIN), (0.30, 12.8, BRASS, TIN), (0.19, 12.9, c, WOOD), (0.24, 13.8, c, WOOD), (0.17, 15.2, c, WOOD), (0.24, 16.0, c, WOOD), (0.30, 16.1, BRASS, TIN), (0.30, 16.4, BRASS, TIN), (0, 16.45, BRASS, TIN)], 10, 3.5 + s * 3.35, y - 0.12, 0)
    spun(p, [(0, 18.4), (0.22, 18.4, BRASS, TIN), (0.12, 18.7, BRASS, TIN), (0.30, 19.0, BRASS, TIN), (0.30, 19.2, BRASS, TIN), (0.06, 19.6, BRASS, TIN), (0, 20.2, BRASS, TIN)], 10, 3.5, y - 0.02, 0)
    tube(p, circle(2.36, 30, 3.5, 14.75), AMBER, 0.05, 7, y - 0.12, closed=True, clip=0)
    moulding(p, -0.45, 7.45, 12.0, 0.4, 0.4, c, y=y + 0.05)
    yield up(p, CL)


def pendulum():
    """Five metres of it. Origin: where it hangs."""
    p = R(311)
    p.sheet(rect(0.09, 4.3, 0, -4.3), "#d7a24a", t=0.03, mat=TIN, back=True)
    lathe(p, [(0, -0.10), (0.42, -0.09), (0.74, -0.03), (0.74, 0.03), (0.42, 0.09), (0, 0.10)], 22, "#e0ab4e", TIN).turn(90, "X").move(0, 0, -4.55)
    p.sheet(circle(0.40, 16, 0, -4.55), "#f3e6c4", t=0.02, mat=PAPER).move(0, -0.12, 0)
    for s in (-1, 1):
        p.band(arc(0.08, 200, 340, 4, s * 0.14, -4.50), 0.03, INK, y=-0.145, closed=False)
    p.band(arc(0.11, 205, 335, 4, 0, -4.62), 0.03, INK, y=-0.145, closed=False)
    return p


def e_bank():
    """The First Bank of Tape: a temple. Columns of rolls, a vault door that is a roll, and an eye that keeps an eye on it."""
    w, c = 10.0, "#e3cc9c"
    p = R(321)
    siding(p, 0, w, SG, 9.4, c, 4, 0.30, 0.1, tones=0.04)
    p.sheet(rect(w, 0.735, w / 2, SG), shade(c, 0.86), t=0.5, bevel=0.06).move(0, -0.15, 0)
    recess(p, 0, w, 1.0, 9.0, 0.31, c, shade(c, 0.8), shade(c, 0.6), y=0.0)
    cols = ("#d9a24c", "#9cc4c2", "#a8743c", "#eadbb6")
    for i, x in enumerate((0.78, 2.95, 7.05, 9.22)):
        p.box(1.40, 0.9, 0.22, shade(c, 1.06), mat=PAPER, bottom=True).move(x, 0.30, 1.0)
        prof, z = [], 1.22
        n = 12
        h = (8.35 - z) / n
        for j in range(n):
            q = cols[(j + i * 3) % 4]
            prof += [(0.585, z + h * j, shade(q, 1.25), PLASTIC), (0.62, z + h * j + 0.05, q, TAPE), (0.62, z + h * (j + 1) - 0.05, shade(q, 0.7), PLASTIC), (0.585, z + h * (j + 1))]
        lathe(p, prof, 9, c, TAPE, a0=172, a1=368).move(x, 0.42, 0)
        for s in (-1, 1):                                                          # capitals: ends that rolled themselves up
            lathe(p, [(0, -0.42), (0.34, -0.42), (0.36, -0.40, "#d9a24c", TAPE), (0.36, 0.34), (0, 0.36)], 12, "#e9d3a4", PAPER).turn(90, "X").move(x + s * 0.52, 0.25, 8.52)
            p.band([(x + s * 0.52 + math.cos(a) * (0.05 + a * 0.024), 8.52 + math.sin(a) * (0.05 + a * 0.024)) for a in [k * 0.7 for k in range(17)]], 0.035, "#8a5a2a", y=-0.13, closed=False)
        p.box(1.7, 0.95, 0.20, shade(c, 1.06), mat=PAPER, bottom=True).move(x, 0.28, 8.85)
    yield up(p, BK)
    p = R(322)                                                                     # the vault
    x, z = 5.0, 2.55
    lathe(p, [(1.42, -0.05, "#c98f3e", TAPE), (1.42, 0.16, "#f0c88a", PLASTIC), (1.36, 0.20, "#e2ab58", PLASTIC), (0.86, 0.20, KRAFT, CARD), (0.80, 0.22, shade(KRAFT, 0.7), CARD), (0.74, 0.12, "#4d5a80", TIN), (0, 0.12)], 30, "#e2ab58", TAPE, crease=25)
    p.turn(90, "X").move(x, 0.10, z)
    for q in (0.96, 1.06, 1.16, 1.26):
        p.band(circle(q, 30, x, z), 0.018, "#b98240", y=-0.112)
    tube(p, [(x + 1.72, SG + 0.8)] + arc(1.72, 0, 180, 18, x, z) + [(x - 1.72, SG + 0.8)], CYAN, 0.05, 7, 0.10, clip=2.2)
    p.sheet(rect(3.2, 1.4, x, SG + 0.75), "#4d5a80", t=0.04, mat=TIN).move(0, 0.22, 0)
    bill(p, "bank_poster", 8.14, 3.0, 1.85, 0.28, 1)
    p.box(1.05, 0.12, 1.5, "#5a688f", mat=TIN, bottom=True).move(1.87, 0.24, 2.0)          # it gives out tape, day and night
    p.panel(0.7, 0.42, SCREEN, "#5af0d0", 1.87, 0.172, 2.9, "unit")
    p.panel(0.62, 0.07, PLASTIC, "#17122a", 1.87, 0.172, 2.45)
    p.sheet([(1.62, 2.46), (2.12, 2.46), (2.12, 1.55), (1.95, 1.62), (1.80, 1.52), (1.62, 1.60)][::-1], "#e2ab58", t=0.012, mat=TAPE, back=True).turn(-6, "X").move(0, 0.42, 0)
    p.printed("bank_motto", 5.0, 0.64, 0.52, -0.17, 0, shade(c, 0.86))
    for x in (1.87, 8.13):
        pane(p, x, 5.3, 0.85, 2.2, "#ffd58a", "#c9a860", 0.30, bars=(0, 1), sill=0.12)
    pane(p, 5.0, 5.95, 2.6, 1.9, "#ffd58a", "#c9a860", 0.30, bars=(3, 0), sill=0.12)
    yield up(p, BK)
    glows(BK, 5.0, -1.2, 4.3, "#ffdca0", 60)
    p = R(323)                                                                     # frieze and gable
    p.sheet(rect(w + 0.2, 1.35, w / 2, 9.05), shade(c, 1.04), t=0.4, bevel=0.06).move(0, -0.35, 0)
    p.printed("bank_name", w / 2, 9.73, 1.22, -0.37, 0, c)
    shelf(p, -0.3, w + 0.3, 9.12, 0.62, 0.24, KRAFT)
    shelf(p, -0.4, w + 0.4, 10.85, 1.05, 0.45, KRAFT, 1)
    tri = [(-0.35, 10.85), (w + 0.35, 10.85), (w / 2, 13.7)]
    p.sheet(tri, shade(c, 0.96), t=0.3, bevel=0.05).move(0, -0.5, 0)
    for a, b in ((tri[0], tri[2]), (tri[2], tri[1])):
        l = math.hypot(b[0] - a[0], b[1] - a[1]) + 0.35
        m = p.mark()
        p.slab(l, 0.75, 0.34, KRAFT, layers=1, joints=False)
        p.group(m).turn(-math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), "Y").move((a[0] + b[0]) / 2, -1.0, (a[1] + b[1]) / 2 + 0.03)
    for i in range(16):                                                            # rays, and in their middle the eye
        a = math.radians(11.25 * i * 2)
        r1 = 2.6 if abs(math.cos(a)) > 0.75 else (1.35 if abs(math.sin(a)) > 0.9 else 1.6)
        r1 = min(r1, 1.0 if math.sin(a) < -0.5 else r1)
        o = [(0.72, -0.05), (0.72, 0.05), (r1, 0.0)]
        p.poly([(5 + math.cos(a) * u - math.sin(a) * v, -0.53, 11.95 + math.sin(a) * u + math.cos(a) * v) for u, v in o], "#d9a02f", FOIL)
    p.sheet(circle(0.80, 20, 5, 11.95), "#e2ab58", t=0.14, mat=TAPE, bevel=0.03).move(0, -0.64, 0)
    p.eye(5, 11.95, 0.46, -0.64, iris="#2f9f86", rim="#8a5a2a")
    for x in (-0.1, w + 0.1):
        roll_of_tape(p, x, -0.45, 11.42, 0.52, 0.5, "#d9a24c", label=False, n=16)
    tube(p, [(0.6, 8.62), (9.4, 8.62)], AMBER, 0.045, 7, -0.52, clip=3)
    yield up(p, BK)
    for x in (2.4, 7.6):
        shines(BK, x, -1.5, 10.5, x, -0.35, 9.75, "#ffe2b4", 190, 125)
    p = R(324)                                                                     # what the crane stands on
    siding(p, 4.9, 9.6, 10.6, 13.7, "#c99b62", 2, 1.2, 0.2)
    p.box(4.7, 4.4, 3.1, "#b98a55").move(7.25, 3.5, 10.6)
    shelf(p, 4.7, 9.8, 14.0, 0.3, 0.4, KRAFT, y=1.2)
    p._quad((4.7, 0.9, 14.0), (5.1, 0, 0), (0, 5.0, 0), shade(KRAFT, 1.05), CARD)
    pane(p, 6.2, 11.6, 1.3, 1.2, AMBER, SAND, 1.2, k=14)
    p.printed("hazard", 7.25, 13.4, 0.3, 1.18, 0, "#c99b62", w=4.4)
    yield up(p, BK)


def vault_wheel():
    """The wheel on the bank's door. Origin: its middle, turns about y."""
    p = R(325)
    p.wire(circle(0.52, 18), 0.055, BRASS, TIN, closed=True, k=5)
    for i in range(5):
        a = math.tau * i / 5
        p.stick((0, 0, 0), (math.cos(a) * 0.62, 0, math.sin(a) * 0.62), 0.038, shade(BRASS, 1.1), 5, TIN)
        p.ball(0.075, CORAL, 6, 4, PLASTIC).move(math.cos(a) * 0.66, 0, math.sin(a) * 0.66)
    lathe(p, [(0, -0.10), (0.10, -0.08), (0.17, 0.0), (0.17, 0.16), (0, 0.16)], 12, BRASS, TIN).turn(90, "X").move(0, 0.04, 0)
    return p


def pair_of_scissors(p, x, z, s, y=0.0, open_=14, steel="#b6bfcc", grip=CORAL, deg=0.0, t=0.03):
    """A flat pair of scissors, points down, s high."""
    m = p.mark()
    for k in (-1, 1):
        n = p.mark()
        p.sheet([(-0.05 * s, 0.02 * s), (0.05 * s, 0.02 * s), (0.035 * k * s, -0.56 * s), (-0.045 * k * s, -0.1 * s)], steel, t=t, mat=TIN, bevel=0.0, back=True)
        p.sheet([(-0.035 * s, 0.0), (0.035 * s, 0.0), ((0.07 * k + 0.035) * s, 0.24 * s), ((0.07 * k - 0.035) * s, 0.24 * s)], steel, t=t, mat=TIN, back=True)
        p.sheet(circle(0.125 * s, 14, 0.085 * k * s, 0.33 * s), grip, t=t * 1.6, mat=PLASTIC, holes=[circle(0.075 * s, 12, 0.085 * k * s, 0.33 * s)]).move(0, -t * 0.3, 0)
        p.sheet(circle(0.125 * s, 14, -0.085 * k * s, 0.33 * s), grip, t=0, mat=PLASTIC, holes=[circle(0.075 * s, 12, -0.085 * k * s, 0.33 * s)]).turn(180, "Z").move(0, t * 1.3, 0)
        p.group(n).turn(open_ * k, "Y").move(0, t * 1.1 * k, 0)
    cap_(p, 0, 0, 0.045 * s, BRASS, -t * 1.2, 8)
    p.group(m)
    if deg:
        p.turn(deg, "Y")
    return p.move(x, y, z)


def e_grind():
    """Snip and Daughters, grinders. They walk."""
    c = BRICK
    p = R(331)
    a, b = 6.3, 13.0
    gable = [(a, SG), (b, SG), (b, 10.6), (b - 0.9, 10.6), (b - 0.9, 11.8), (b - 1.9, 11.8), (b - 1.9, 12.9), (a + 1.9, 12.9), (a + 1.9, 11.8), (a + 0.9, 11.8), (a + 0.9, 10.6), (a, 10.6)]
    shop = rect(3.4, 3.0, 8.5, 1.25)
    p.sheet(gable, c, t=0.22, bevel=0.05, holes=[shop])
    for x0, x1, z in ((a - 0.1, a + 1.0, 10.6), (a + 0.8, a + 2.0, 11.8), (a + 1.8, b - 1.8, 12.9), (b - 2.0, b - 0.8, 11.8), (b - 1.0, b + 0.1, 10.6)):
        shelf(p, x0, x1, z + 0.26, 0.22, 0.26, KRAFT)
    siding(p, 0, a, SG, 6.2, "#c98a62", 2)
    siding(p, 0, a, SG, 1.6, "#6d3a3a", 3, -0.06, 0.08)
    wainscot(p, a, b, SG, 1.2, "#6d3a3a", 3, ((11.85, 2.26),))
    shelf(p, a - 0.05, b, 5.75, 0.45, 0.4, KRAFT)
    shelf(p, -0.1, a + 0.05, 6.55, 0.7, 0.55, KRAFT)
    for x, z, q in ((10.4, 7.0, 3.4), (8.0, 10.2, 2.6)):
        p.printed("bricks", x, z, q, -0.02, 0, c)
    yield up(p, GR)
    p = R(332)                                                                     # the workshop one looks into
    recess(p, 6.8, 10.2, 1.25, 4.25, 2.4, "#8a4a3c", "#5d3830", "#3f2a2c", y=0.1)
    frame(p, 8.5, 1.25, 3.4, 3.0, 0.16, 0.13, "#f0dcb0")
    shelf(p, 6.5, 10.5, 1.1, 0.2, 0.2, LOLLY)
    p.box(3.4, 0.9, 0.12, LOLLY, mat=WOOD, bottom=True).move(8.5, 0.55, 1.25)
    p.sheet(rect(3.2, 1.5, 8.5, 2.55), "#33507a", t=0.03, mat=DENIM).move(0, 2.44, 0)
    for i in range(5):
        pair_of_scissors(p, 7.25 + 0.62 * i, 3.55, 0.85 - 0.08 * (i % 2), 2.38, 10 + 6 * (i % 3), deg=(-1) ** i * 6)
    for s in (-1, 1):                                                              # the stand of the stone
        bar(p, (8.35 + s * 0.42, 0.75, 1.37), (8.35, 0.75, 2.35), 0.05, IRON, TIN)
        bar(p, (8.35 + s * 0.42, 1.25, 1.37), (8.35, 1.25, 2.35), 0.05, IRON, TIN)
    p.stick((8.35, 0.65, 2.35), (8.35, 1.4, 2.35), 0.06, STEEL, 6, TIN)
    tube(p, [(7.2, 0.4, 4.12), (9.8, 0.4, 4.12)], "#ffc070", 0.045, 6)
    door(p, 11.85, SG, 1.85, 3.7, "#37506e", glass="#ffbe6a", rim="#f0dcb0")
    bill(p, "on_foot", 11.85, 1.75, 0.66, -0.10, -4)
    board(p, "shop_grind", 9.65, 5.05, 6.2, 0, "#8f2f28", 0.12)
    for x in (7.4, 11.7):
        gooseneck(p, x, 5.75, 0.8, -0.05, "#8f2f28", r=0.24, cone=1.8, power=0.3)
    for i, x in enumerate((7.9, 11.4)):
        pane(p, x, 6.75, 1.8, 2.2, (AMBER, "#ff9f5a")[i], CREAM, sill=0.45, k=(8, 41)[i])
        for k in range(4):
            plant(p, x - 0.8 + 0.53 * k, 6.62, -0.28, 0.34, "#7f8fd0", ("#3aa06a", "#57b86a")[k % 2])
    pane(p, 9.65, 9.9, 1.5, 1.7, AMBER, CREAM, k=26)
    # the low part, and what they warn about
    p.printed("mind_scissors", 1.35, 3.0, 2.2, -0.02, -2, "#c98a62")
    p.printed("clearance", 0.75, 5.1, 1.15, -0.02, 3, "#c98a62")
    bill(p, "poster_pair", 5.7, 3.7, 1.4, 0, 3)
    pane(p, 3.6, 4.0, 1.7, 1.4, AMBER, CREAM, k=19)
    pipe(p, [(6.25, -0.14, SG), (6.25, -0.14, 10.4)], 0.12, TEAL, PLASTIC, rings=(0.12, 0.5, 0.9))
    yield up(p, GR)
    shines(GR, 8.5, 0.5, 4.0, 8.3, -3.2, 0.2, "#ffb060", 150, 120)
    p = R(333)                                                                     # a terrace on the low roof: here one sees the sky
    p._quad((0, -0.6, 6.55), (6.3, 0, 0), (0, 5.0, 0), "#b98a5a", CARD)
    rail(p, 0.15, 6.0, 6.55, -0.5, 1.05, 0.9, "#e2b26e")
    for x in (0.4, 5.8):
        bar(p, (x, 1.8, 6.5), (x, 1.8, 9.6), 0.07)
    festoon(p, (0.4, 1.8, 9.5), (5.8, 1.8, 9.5), 0.6, ("#ffcf7a", "#ff8f6a", "#8fe8ff"), 9, 0.09)
    lathe(p, [(0.05, 9.44, "#b0483c", TARTAN), (2.05, 8.58, "#b0483c", TARTAN), (2.1, 8.6, CORAL, TARTAN), (0.05, 9.5, CORAL, TARTAN)], 10, CREAM, TARTAN, smooth_=False).move(3.4, 1.4, -0.1)
    p.stick((3.4, 1.4, 6.5), (3.4, 1.4, 9.5), 0.05, LOLLY, 5, WOOD)
    plant(p, 1.0, 6.55, 0.1, 0.9, CORAL)
    plant(p, 5.4, 6.55, 0.2, 1.1, MUST, "#4fbf6a")
    # arm of the great sign
    bar(p, (9.65, 0.0, 12.4), (9.65, -2.7, 12.4), 0.08, IRON, TIN)
    bar(p, (9.65, 0.0, 13.4), (9.65, -2.5, 12.5), 0.05, IRON, TIN)
    p.wire(circle(0.2, 10, 0, 0), 0.03, STEEL, TIN, closed=True, k=4).turn(90, "Z").move(9.65, -2.5, 12.15)
    yield up(p, GR)


def grindstone():
    """Origin: its axle, turns about y."""
    p = R(334)
    lathe(p, [(0, -0.14, "#8d95a6", CORK), (0.72, -0.12, "#a7aebc", CORK), (0.72, 0.12, "#8d95a6", CORK), (0.70, 0.13, "#8d95a6", CORK), (0.14, 0.16, BRASS, TIN), (0.10, 0.20, BRASS, TIN), (0, 0.20)], 22, "#8d95a6", CORK).turn(90, "X")
    p.sheet(rect(0.12, 0.5, 0.3, -0.25), "#6d7488", t=0, mat=PAPER).move(0, -0.165, 0)
    return p


def scissors_sign():
    """The sign of the house, five metres of it. Origin: the ring it hangs from."""
    p = R(335)
    m = p.mark()
    pair_of_scissors(p, 0, 0, 5.0, 0, 15, "#aeb9c9", "#d9533f", t=0.10)
    for f, y in ((1, -0.26), (-1, 0.26)):                                             # tubes on both sides
        for k in (-1, 1):
            q = shift([(-0.05 * 5, -0.05), (0.035 * k * 5 * -1, -2.55)], 0, 0, 1, -15 * k * f)
            p.neon([(q[0][0], y, q[0][1]), (q[1][0], y, q[1][1])], ICE, r=0.045, glow=7)
            a = math.radians(-15 * k * f)
            u, v = 0.085 * k * f * 5, 0.33 * 5
            cx, cz = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
            p.neon([(cx + math.cos(t) * 0.62, y, cz + math.sin(t) * 0.62) for t in [math.tau * i / 14 for i in range(14)]], PINK, r=0.045, closed=True, glow=7)
    steady(whole(p))
    p.group(m).move(0, 0, -3.1)
    p.chain((0.55, 0, -0.95), (0.0, 0, 0.0), 0.10, STEEL)
    p.chain((-0.55, 0, -0.95), (0.0, 0, 0.0), 0.10, STEEL)
    return p


def e_print():
    """The Evening Scrap prints on the front of its own house. The sheets run up and never come down."""
    w = 8.0
    p = R(341)
    p.sheet(rect(w, 5.95, w / 2, SG - 0.05), "#4a4a62", t=0.14, bevel=0.03, holes=[rect(4.3, 2.7, 2.75, 1.3)])
    siding(p, 0, w, 6.2, 13.0, "#efe9da", 4, mat=NEWS, tones=0.04)
    wainscot(p, 0, w, SG, 1.15, "#2f2f45", 4, ((6.6, 2.3),))
    shelf(p, -0.1, w + 0.1, 13.4, 0.8, 0.8, KRAFT)
    shelf(p, 0, w, 6.6, 0.3, 0.35, KRAFT)
    x, z, a, h = 2.75, 1.3, 4.3, 2.7
    recess(p, x - a / 2, x + a / 2, z, z + h, 0.9, "#d8d2c4", "#8a8494", "#6a6478", y=-0.02)
    frame(p, x, z, a, h, 0.14, 0.13, "#f0b429")
    for i in range(3):                                                              # tonight's paper, three times, still wet
        q = x - a / 2 + 0.72 + 1.42 * i
        p.printed("front_page", q, z + 1.42, 1.72, 0.45 + 0.04 * i, (2, -2, 1)[i], CREAM)
        for s in (-1, 1):
            p.box(0.06, 0.08, 0.2, LOLLY, mat=WOOD).move(q + s * 0.4, 0.42 + 0.04 * i, z + 2.2)
    cord(p, (x - a / 2, 0.44, z + 2.36), (x + a / 2, 0.44, z + 2.36), 0.05, 0.015, SOOT)
    tube(p, [(x - 1.7, 0.2, z + h - 0.12), (x + 1.7, 0.2, z + h - 0.12)], "#ffe2b0", 0.04, 6)
    p.printed("glass", x, z + h / 2, h, -0.05, 0, "#ffffff", w=a)
    door(p, 6.6, SG, 1.9, 3.7, "#e0408f", glass="#ffd58a", rim="#f0b429")
    board(p, "shop_print", 4.0, 4.62, 5.4, 0, SOOT, 0.10)
    yield up(p, PR)
    shines(PR, x, 0.3, 3.9, x, -3.4, 0.2, "#ffd9a0", 130, 120)
    p = R(342)                                                                       # the awning things roll off
    n, x0, x1 = 10, 0.2, 7.8
    top, low, out = 6.12, 4.92, 2.35
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        c = ("#f4efe2", ("#12a5c6", "#e0408f", "#f0c020")[(i // 2) % 3])[i % 2]
        p.poly([(a, -out, low), (b, -out, low), (b, 0, top), (a, 0, top)], c, KNIT)
        p._quad((a, 0, top - 0.03), (b - a, 0, 0), (0, -out, low - top), shade(c, 0.55), KNIT)
        p.sheet([(a, 0)] + [(a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * g / 4)), -0.34 * math.sin(math.pi * g / 4) ** 0.7) for g in range(1, 4)] + [(b, 0)], c, t=0.02, mat=KNIT, back=True).move(0, -out - 0.01, low)
    for x in (x0, x1):
        bar(p, (x, -out, low - 0.03), (x, 0, low - 0.6), 0.035, STEEL, TIN)
    # the press
    for z, y in ((7.85, -0.95), (10.0, -1.15), (12.0, -0.95)):
        for x in (0.45, 7.55):
            p.sheet(rrect(0.5, 1.5, 0.22, x, z - 0.75, n=2), "#58648a", t=0.16, mat=TIN, bevel=0.04, back=True).move(0, y - 0.08, 0)
            bar(p, (x, y, z), (x, 0, z), 0.10, IRON, TIN)
            cap_(p, x, z, 0.16, BRASS, y - 0.09, 8)
    p._quad((1.2, -1.02, 6.7), (5.6, 0, 0), (0, 0, 6.2), "#f4efe2", PAPER)
    p._quad((1.2, -1.02, 12.9), (5.6, 0, 0), (0, 1.0, 0.1), "#e4dfd2", PAPER)
    p._quad((1.2, 0, 6.7), (5.6, 0, 0), (0, -1.02, 0), "#8f8a7e", PAPER)
    for x in (1.2, 6.8):
        p._quad((x, 0, 6.7) if x < 4 else (x, -1.02, 6.7), (0, -1.02, 0) if x < 4 else (0, 1.02, 0), (0, 0, 6.2), "#a8a294", PAPER)
    yield up(p, PR)
    p = R(343)                                                                       # and what it shouts from the roof
    for x in (0.9, 4.0, 7.1):
        bar(p, (x, 0.3, 13.3), (x, -0.1, 16.0), 0.07)
        bar(p, (x, 1.7, 13.3), (x, 0.0, 15.6), 0.05, shade(LOLLY, 0.8))
    p.sheet(rrect(7.8, 2.6, 0.35, 4.0, 13.75, n=3), "#241a48", t=0.16, bevel=0.05, back=True).move(0, -0.3, 0)
    bent_word(p, "EXTRA!", 1.62, "#ff4fa0", 4.0, 14.25, -0.42, 0.062, glow=6, paint="#ffe9c4", pw=0.21)
    bulbs(p, offset(rrect(7.8, 2.6, 0.35, 4.0, 13.75, n=3), -0.2), "#ffd48a", 0.62, 0.07, -0.31)
    p.box(2.2, 1.8, 1.1, "#8f9ab4", mat=TIN).move(6.4, 2.2, 13.4)
    yield up(p, PR)


def roller():
    """A cylinder of the press, 6.6 m long, painted white: every one of them gets its own ink. Origin: its middle, turns about x."""
    p = R(344)
    r = 0.74
    lathe(p, [(0, -3.3, IRON, TIN), (0.3, -3.3, IRON, TIN), (0.3, -3.05, "#d8d2c4", PLASTIC), (r, -3.05, "#ffffff", PLASTIC), (r, 3.05, "#d8d2c4", PLASTIC), (0.3, 3.05, IRON, TIN), (0.3, 3.3, IRON, TIN), (0, 3.3)], 20, "#ffffff", PLASTIC)
    p.turn(90, "Y")
    for i in range(3):                                                                # a splash here and there, or nobody would see it turn
        a = math.tau * i / 3
        q = p.mark()
        p.sheet(blob(0, 0, 0.75, 0.26, i + 2, 7), "#cfc9bb", t=0, mat=PAPER).move((-1.7, 0.4, 1.9)[i], -r - 0.012, 0)
        p.group(q).turn(math.degrees(a), "X")
    return p


def news_sheet():
    """A sheet on its way up. Built lying: it travels nose first, and its nose points at the sky."""
    p = R(345)
    p.sheet(rect(2.35, 3.05, 0, -1.52), "#efe9da", t=0, mat=PAPER).hang(0, 0, 0.0)
    p.printed("front_page", 0, 0, 3.0, -0.012, 0, "#efe9da").hang(0, 0, 0)
    return p


def e_envelope():
    """Lickwell's Envelopes, closed for good. The house is one, and somebody has left it open."""
    w, c = 12.0, "#a9bccb"
    p = R(351)
    siding(p, 0, w, SG, 10.6, c, 4, tones=0.05)
    wainscot(p, 0, w, SG, 1.2, "#5d7088", 5, ((8.4, 2.4),))
    for a, b in (((0.3, 10.4), (6.0, 5.75)), ((11.7, 10.4), (6.0, 5.75)), ((0.3, 5.2), (4.9, 6.65)), ((11.7, 5.2), (7.1, 6.65))):        # its folds
        p.band([a, b], 0.10, shade(c, 0.72), y=-0.02, closed=False)
        p.band([(a[0], a[1] - 0.12), (b[0], b[1] - 0.12)], 0.05, shade(c, 1.3), y=-0.022, closed=False)
    for x in (0.0, w - 0.42):                                                        # its striped rim
        n = 12
        for i in range(n):
            z = 1.4 + 9.0 * i / n
            q = ("#b8473c", None, "#3a62a8", None)[i % 4]
            if q:
                p.poly([(x, -0.025, z), (x + 0.42, -0.025, z + 0.28), (x + 0.42, -0.025, z + 0.98), (x, -0.025, z + 0.70)], q, PAPER)
    shelf(p, -0.1, w + 0.1, 10.95, 0.5, 0.4, KRAFT)
    flap_ = [(0.1, 10.95), (11.9, 10.95), (6.6, 15.9), (5.4, 15.9)]
    p.sheet(flap_, shade(c, 1.12), t=0.28, bevel=0.06).move(0, -0.05, 0)
    p.band(offset(flap_, -0.35), 0.08, shade(c, 0.75), y=-0.07)
    p.sheet(offset(flap_, -0.7), "#7f97ad", t=0, mat=STRIPE).move(0, -0.07, 0)
    # one light is still on
    p.sheet(circle(0.95, 20, 6.0, 12.9), CREAM, t=0.12, mat=PAPER, bevel=0.03, holes=[circle(0.76, 18, 6.0, 12.9)]).move(0, -0.2, 0)
    p.panel(1.6, 1.6, WINDOW, "#ffb85a", 6.0, -0.09, 12.1, ((21, 0), (22, 0), (22, 1), (21, 1)))
    yield up(p, EN)
    p = R(352)
    # the seal, cracked
    lathe(p, [(1.24, -0.02), (1.22, 0.06), (1.02, 0.17), (0.82, 0.16), (0.75, 0.06), (0, 0.05)], 22, "#9c2f3a", PLASTIC, crease=30).turn(90, "X").move(6.0, -0.06, 5.9)

    def pressed(c):
        d, a = math.hypot(c.x - 6.0, c.z - 5.9), math.atan2(c.z - 5.9, c.x - 6.0)
        k = 1 + 0.06 * math.sin(a * 5 + 1) + 0.04 * math.sin(a * 9) if d > 0.9 else 1.0
        return (6.0 + math.cos(a) * d * k, c.y, 5.9 + math.sin(a) * d * k)
    crumple(p, pressed)
    p.sheet([(6.0 + u, 5.9 + v) for u, v in ((-0.36, 0.30), (0.36, 0.30), (0.36, -0.28), (-0.36, -0.28))][::-1], "#c4505a", t=0.03, mat=PLASTIC).move(0, -0.145, 0)
    p.band([(5.64, 6.2), (6.0, 5.92), (6.36, 6.2)], 0.04, "#7a1f2a", y=-0.155, closed=False)
    p.band([(5.38, 6.72), (5.78, 6.2), (5.7, 5.72), (6.15, 5.35), (6.05, 4.92)], 0.05, "#5a1620", y=-0.24, closed=False)
    bent_word(p, "ENVELOPES", 1.05, "#8fdcff", 6.0, 8.35, -0.22, 0.042, glow=5.5, dead=(5, 6))
    for x in (1.9, 6.0, 10.1):
        bar(p, (x, -0.2, 8.2), (x, 0, 8.2), 0.04, IRON, TIN)
    bar(p, (1.4, -0.16, 8.22), (10.6, -0.16, 8.22), 0.035, IRON, TIN)
    board(p, "shop_env", 3.6, 4.35, 6.0, 0, "#5d7088", 0.10)
    # boarded up
    for x, k in ((1.9, 0), (5.2, 1)):
        p.panel(2.5, 2.1, PLASTIC, "#1f2436", x, -0.015, 1.5)
        frame(p, x, 1.5, 2.5, 2.1, 0.13, 0.12, "#dfe6ea")
        p.sheet(rect(3.0, 0.32, 0, -0.16), LOLLY, t=0.05, mat=WOOD, bevel=0.015).turn((14, -9)[k], "Y").move(x, -0.17, 2.9)
        p.sheet(rect(3.0, 0.32, 0, -0.16), shade(LOLLY, 0.88), t=0.05, mat=WOOD, bevel=0.015).turn((-17, 12)[k], "Y").move(x, -0.17, 2.1)
    door(p, 8.4, SG, 2.0, 3.7, "#5d7088", rim="#dfe6ea")
    bill(p, "closed", 8.4, 2.9, 0.95, -0.10, -3)
    for i in range(6):
        p.printed(("env_a", "env_b", "env_c", "env_d")[i % 4], 7.7 + 0.28 * i, 0.55 + 0.05 * (i % 3), 0.5, -0.11 - 0.012 * i, -30 + 23 * i, CREAM)
    bill(p, "poster_stamp", 10.8, 2.9, 1.9, 0, 3)
    p.printed("tear", 10.6, 7.3, 1.5, -0.02, 10, c)
    yield up(p, EN)


def tunnel(west):
    """Where the cross road goes under the houses. Two lamps, and then nobody knows."""
    p = R(361 + west)
    s = -1 if west else 1
    x0, x1 = (-21.0, 0.0) if west else (30.0, 51.0)
    c = "#4a4468"
    a, b = (-1.0, -21.0) if west else (31.0, 51.0)                                      # the first metre belongs to the arch
    flooring(p, x0, x1, 46, 58, 0, "#575273", tile=6.0)
    n = 4
    for i in range(n):
        q0, q1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        lo, hi = min(q0, q1), max(q0, q1)
        t = shade(c, 1.15 - 0.17 * i)
        p.sheet(rect(hi - lo - 0.03, 9.1, 0, 0), t, t=0.05, bevel=0.0).turn(180, "Z").move((lo + hi) / 2, 46.0, 0)
        p.sheet(rect(hi - lo - 0.03, 9.1, 0, 0), t, t=0.05, bevel=0.0).move((lo + hi) / 2, 58.0, 0)
        p._quad((lo, 58, 9.05), (hi - lo, 0, 0), (0, -12, 0), shade(t, 0.8), CARD)
        for y in (46.12, 57.88):
            p.box(0.5, 0.3, 9.0, shade(t, 0.7)).move(q0 + 0.3 * s if i else q0 + 0.6 * s, y, 0)
    p.panel(12, 9.1, CARD, "#17142a", 0, 0, 0).turn(90 if west else -90, "Z").move(b, 52, 0)
    p.printed("chalk_moon_face", 0, 5.0, 3.2, 0, 0, "#17142a").turn(90 if west else -90, "Z").move(b - 0.05 * s, 52, 0)
    for q in (4.0, 11.5):
        shade_lamp(p, a + q * s, 52, 8.2, 0.62, "#8a4a3c", "#ffb45a", 6.0, 0.3)
        cord(p, (a + q * s, 52, 9.0), (a + q * s, 52, 8.3), 0, 0.03)
        LIGHTS.append(spot(a + q * s, 52, 7.7, a + q * s, 52, 0, "#ffb050", (330, 160)[q > 8], 118, 0.7, 0.4))
    for y in (49.0, 55.0):
        line_on_floor(p, "worn_white", (x0 + 1, y + (3.0 if y < 50 else -3.0)), (x1, y + (3.0 if y < 50 else -3.0)), 0.22, 0.012, 6)
    yield p


def box_arch(side, word, seed, c, west):
    """The house over the cross road: a box upside down, and lorries drive through it."""
    w = 12.0
    p = R(seed)
    top = 16.4 if west else 15.4
    n = 3
    for i in range(n):
        a, b = w * i / n, w * (i + 1) / n
        p.sheet(rect(b - a - 0.04, top - 9.0, (a + b) / 2, 9.0), shade(c, 1 + 0.05 * (i % 2)), t=0.3, bevel=0.05).move(0, -0.05, 0)
    shelf(p, -0.15, w + 0.15, top + 0.4, 0.8, 0.8, KRAFT)
    p._quad((0, 1.0, 9.0), (w, 0, 0), (0, -1.05, 0), shade(c, 0.55), CARD)
    for s in (0, 1):                                                                 # how thick the walls of the opening are
        p._quad((0 if s == 0 else w, 0 if s == 0 else 1.0, 0), (0, 1.0 if s == 0 else -1.0, 0), (0, 0, 9.0), shade(c, 0.75), CARD)
        x = 0.0 if s == 0 else w
        k = 1 if s == 0 else -1
        p.sheet([(x, 9.0), (x + k * 1.5, 9.0), (x, 7.2)][::k], shade(c, 0.9), t=0.12, bevel=0.03, back=True).move(0, 0.3, 0)
    # its flap: folded out over the road
    m = p.mark()
    p.slab(w - 0.3, 1.9, 0.34, shade(c, 1.04), layers=1, joints=True, frame=0.06)
    p.group(m).turn(14, "X").move(w / 2, -1.85, 8.62)
    p.printed("hazard", w / 2 - 2.55, 9.55, 0.52, -0.08, 0, c, w=5.1)
    p.printed("hazard", w / 2 + 2.55, 9.55, 0.52, -0.08, 0, c, w=5.1)
    yield up(p, side)
    p = R(seed + 1)
    if west:                                                                          # everything on it stands on its head
        p.printed("this_way_up", 1.7, 14.4, 2.7, -0.08, 180, c)
        p.printed("fragile", 9.6, 14.9, 1.4, -0.08, 183, c)
    else:
        p.printed("fragile", 9.7, 14.1, 1.1, -0.08, 178, c)
        p.printed("postmark", 1.9, 14.1, 1.4, -0.08, 8, c)
    zc = 10.95
    p.text(word, 2.55 if west else 3.0, "#f4e8cc", 0.24, "Bungee-Regular", w / 2, -0.28, zc, res=1, mat=PAPER, edge_col=NAVY)
    p.text(word, 2.55 if west else 3.0, NAVY, 0.10, "Bungee-Regular", w / 2 + 0.10, -0.12, zc - 0.10, res=1, mat=PAPER)
    for i, x in enumerate((2.4, 5.0, 7.6, 10.2)):
        if west and i in (0, 3):
            continue
        pane(p, x, top - 1.9, 1.2, 1.1, (AMBER, "#8fd8ff", "#ff9f5a", AMBER)[i], SAND, -0.05, bars=(1, 0), k=seed + i * 7)
    k = p.mark()                                                                      # and a warning on chains, just above their roofs
    board(p, "mind_lorries", 0, 0, 3.3, 0, "#8a5a2a", 0.10)
    p.sheet(rect(3.44, 2.37, 0, -1.185), "#a9793f", t=0, mat=WOOD).turn(180, "Z")
    for s in (-1, 1):
        p.chain((s * 1.45, -0.05, 1.18), (s * 1.45, -0.05, 1.75), 0.055, STEEL)
    p.group(k).move(w / 2, -1.5, 6.95)
    gooseneck(p, 3.2, zc + 2.35, 1.2, -0.05, NAVY, r=0.3, cone=2.6, power=0.24)
    gooseneck(p, 8.8, zc + 2.35, 1.2, -0.05, NAVY, r=0.3, cone=2.6, power=0.24)
    yield up(p, side)


def arches():
    yield from box_arch(EA, "LOADED", 371, "#c99b5c", 0)
    yield from box_arch(WA, "UNLOADED", 381, "#b98a52", 1)


def tunnels():
    yield from tunnel(0)
    yield from tunnel(1)


def strip():
    """One strip of the curtain in an arch, 1.45 by 8.8. Origin: its upper edge."""
    p = R(391)
    p.box(1.45, 0.10, 0.16, STEEL, mat=TIN, bottom=True).move(0, 0, -0.16)
    p.box(1.42, 0.045, 0.20, "#e2a53c", mat=PLASTIC, bottom=True).move(0, 0, -8.8)
    for s in (0, 180):
        k = p.mark()
        p.printed("cello", 0, -4.4, 8.75, -0.012, 0, "#a9c4d4", w=1.44)
        for x in (-0.70, 0.69):
            p.panel(0.022, 8.5, PAPER, "#cfe6ee", x, -0.012, -8.7)
        p.group(k).turn(s, "Z")
    return p


# =====================================================================================================================================
# Loading Street, the shady side: here the tubes do the work
# =====================================================================================================================================
FL, NO, SO = (0, 16, 0, 30), (0, 30, 0, 38), (0, 38, 0, 46)                # flats and box office, noodles, socks
WA, HO, SS = (0, 46, 0, 58), (0, 58, 0, 88), (30, 16, 0, 16)                # the arch, No. 41, the theatre


def balcony(p, x0, x1, z, over=1.25, color=KRAFT, y=0.0, sticks=0.7):
    """A slab, brackets below, a railing of lolly sticks."""
    p.slab(x1 - x0, over, 0.30, color, layers=1, joints=False).move((x0 + x1) / 2, y - over, z - 0.30)
    rail(p, x0 + 0.12, x1 - 0.12, z, y - over + 0.16, 1.0, sticks)
    for x in (x0 + 0.35, x1 - 0.35):
        bar(p, (x, y - over + 0.25, z - 0.3), (x, y, z - 1.15), 0.05, shade(LOLLY, 0.75))
    for x in (x0 + 0.1, x1 - 0.1):
        for zz in (0.45, 1.05):
            bar(p, (x, y - over + 0.12, z + zz), (x, y, z + zz), 0.05)
    return p


def w_flats():
    """Flats over the mouth of the alley. Below them the box office of the theatre, which is a box."""
    w, c = 14.0, "#2f8f96"
    p = R(401)
    p.sheet(rect(8.0, 6.45, 4.0, SG - 0.05), "#6d3a68", t=0.14, bevel=0.03, holes=[rect(2.7, 1.9, 3.55, 1.65)])
    siding(p, 0, 8.0, SG, 1.2, "#3d2048", 3, -0.06, 0.08)
    siding(p, 0, w, 6.7, 15.4, c, 4)
    shelf(p, -0.1, w + 0.1, 7.15, 0.55, 0.5, KRAFT)
    shelf(p, -0.1, w + 0.1, 15.8, 0.95, 0.8, KRAFT)
    p._quad((8.0, 1.0, 6.8), (6.0, 0, 0), (0, -1.0, 0), "#2a1c44", CARD)
    for s, x in ((1, 8.0), (-1, 14.0)):                                              # the mouth of the alley
        p.sheet(rect(0.55, 6.5, x - s * 0.22, SG), "#8a4a86", t=0.16, bevel=0.04).move(0, -0.14, 0)
    for i in range(5):
        glim(p, 9.0 + i, -0.62, 6.52, 0.10, "#ffcf7a", 5)
    yield up(p, FL)
    p = R(402)                                                                       # the box office
    x, z = 3.55, 1.55
    m = p.mark()
    p.sheet(rect(4.4, 3.6, x, SG + 0.35), KRAFT, t=0.17, bevel=0.05, holes=[rect(2.7, 1.9, x, z + 0.1)]).move(0, -0.17, 0)
    for s in (-1, 1):                                                                 # its flaps are open, naturally
        p.sheet([(x + s * 2.2, 4.2), (x + s * 2.95, 4.75), (x + s * 0.9, 4.75), (x, 4.2)][::s], shade(KRAFT, 1.08), t=0.05, bevel=0.0, back=True).turn(14, "X", (0, 0, 4.2)).move(0, -0.12, 0)
    p.printed("this_way_up", x + 1.8, 1.45, 1.0, -0.19, 180, KRAFT)
    p.printed("stamp_moon", x - 1.78, 3.35, 0.7, -0.19, 6, KRAFT)
    recess(p, x - 1.35, x + 1.35, z + 0.1, z + 2.0, 1.3, "#d8a05c", "#a06a3c", "#8a5c38", y=-0.05)
    p.group(m)
    p.box(3.1, 0.34, 0.14, LOLLY, mat=WOOD, bottom=True).move(x, -0.05, z)
    tube(p, [(x - 1.1, 0.35, z + 1.88), (x + 1.1, 0.35, z + 1.88)], "#ffd08a", 0.04, 6)
    board(p, "shop_box", x, 5.45, 4.3, 0, "#ffd98a", 0.12)
    bulbs(p, offset(rect(4.5, 1.24, x, 4.83), 0.0), "#ffd48a", 0.56, 0.06, -0.15)
    board(p, "programme", 6.85, 2.75, 1.65, 0, "#8a6a3a", 0.08)
    gooseneck(p, 6.85, 4.15, 0.6, 0, "#8c2447", r=0.22, cone=2.2)
    pipe(p, [(7.75, -0.13, SG), (7.75, -0.13, 6.4)], 0.1, TEAL, PLASTIC, rings=(0.2, 0.8))
    yield up(p, FL)
    shines(FL, x, 0.3, 3.3, x, -3.2, 0.2, "#ffc070", 110, 120)
    glows(FL, 11.0, -0.8, 6.2, "#ffcf8a", 70)
    p = R(403)                                                                        # two storeys of neighbours
    for j, z in enumerate((8.1, 12.0)):
        for i, x in enumerate((1.7, 5.2, 8.8, 12.3)):
            k = i + 4 * j
            if k in (4, 7):
                bay(p, x, z, color=(CORAL, MUST)[k == 7], glow=("#ff9f5a", AMBER)[k == 7], k=12 + k)
                continue
            pane(p, x, z, 1.8, 2.1, (AMBER, "#ff9f5a", "#8fd8ff", AMBER, "#ff9f5a", AMBER, AMBER, "#8fd8ff")[k], (CREAM, SAND)[k % 2], k=1 + k * 5)
            if (i + j) % 2:
                for s in (-1, 1):
                    p.sheet(rect(0.62, 2.2, x + s * 1.40, z - 0.05), (CORAL, MUST)[j], t=0.08, mat=WOOD, bevel=0.02, turned=True).move(0, -0.08, 0)
    balcony(p, 3.6, 10.4, 11.45)
    balcony(p, 0.3, 3.2, 7.55, 1.1)
    balcony(p, 10.8, 13.8, 7.55, 1.1)
    plant(p, 4.2, 11.45, -0.85, 0.8, CORAL)
    plant(p, 9.7, 11.45, -0.85, 0.95, MUST, "#57b86a")
    plant(p, 0.9, 7.55, -0.7, 0.7, "#7f8fd0", "#3aa06a")
    plant(p, 13.2, 7.55, -0.7, 0.75, CREAM, "#2fae7a")
    p.box(1.3, 0.55, 0.9, STEEL, mat=TIN, bottom=True).move(7.0, -0.28, 8.3)
    for q in range(4):
        p.panel(1.0, 0.07, PLASTIC, "#2a2838", 7.0, -0.565, 8.45 + 0.16 * q)
    pipe(p, [(6.9, -0.12, 9.2), (6.9, -0.12, 11.0), (7.0, -0.12, 15.0)], 0.10, CORAL, PLASTIC, rings=(0.3, 0.8))
    p.printed("bricks", 12.2, 14.7, 1.6, -0.02, 0, c)
    p.digits(16, 0.8, 14.6, 0.9, -0.02, c)
    yield up(p, FL)
    p = R(404)                                                                        # on the roof: a cotton reel full of water
    for sx in (-1, 1):
        for sy in (-1, 1):
            bar(p, (3.6 + sx * 1.5, 1.9 + sy * 1.2, 15.6), (3.6 + sx * 1.2, 1.9 + sy * 1.0, 17.6), 0.11)
    bar(p, (2.1, 0.7, 15.8), (4.8, 0.9, 17.4), 0.06, shade(LOLLY, 0.8))
    bar(p, (5.1, 0.7, 15.8), (2.4, 0.9, 17.4), 0.06, shade(LOLLY, 0.8))
    spun(p, [(0, 17.5), (1.95, 17.5, LOLLY, WOOD), (1.95, 17.85, LOLLY, WOOD), (1.45, 17.95, CORAL, KNIT), (1.45, 20.0, CORAL, KNIT), (1.95, 20.1, LOLLY, WOOD), (1.95, 20.4, LOLLY, WOOD), (1.7, 20.42, TEAL, PLASTIC), (0.1, 21.5, TEAL, PLASTIC), (0, 21.5, TEAL, PLASTIC)], 18, 3.6, 1.9, 0)
    glim(p, 3.6, 1.9, 21.7, 0.12, REDN, 7)
    antenna(p, 9.2, 15.8, 3.6, 1.2, STEEL, REDN)
    p.box(2.4, 2.0, 1.9, "#7a4b78").move(11.6, 1.6, 15.7)
    pane(p, 11.6, 16.1, 1.2, 1.0, AMBER, CREAM, 0.6, bars=(1, 0))
    yield up(p, FL)


def clerk():
    """It is a box. It sells tickets. Origin: the middle of its foot."""
    p = R(411)
    parcel(p, 0, 0, 0, 1.0, 0.8, 0.95, "#c99a5c", tape=None, labels=(), lid=False)
    for yw, y in ((180, -0.38), (0, 0.38)):                                             # its lid stands open
        p.sheet(rect(0.96, 0.34, 0, 0), "#d9ae6e", t=0.04, bevel=0.01, back=True).turn(-40, "X").face(yw, 0, y, 0.95)
    ball_eye(p, -0.20, 0.60, 0.17, -0.40, "#8a4fd0", 14, 3)
    ball_eye(p, 0.21, 0.63, 0.14, -0.40, "#8a4fd0", 14, 3)
    p.printed("mouth_grin", 0.0, 0.26, 0.20, -0.425, 3, KRAFT)
    lathe(p, [(0.34, 0), (0.36, 0.02), (0.36, 0.05, "#8c2447", PLASTIC), (0.24, 0.06, "#8c2447", KNIT), (0.22, 0.28, "#8c2447", KNIT), (0, 0.30)], 12, "#ffd98a", KNIT).turn(-9, "Y").move(0.06, 0.05, 1.02)
    p.sheet([(-0.20, 0.09), (0.0, 0.02), (0.20, 0.09), (0.20, -0.09), (0.0, -0.02), (-0.20, -0.09)], CORAL, t=0.05, mat=KNIT).move(0, -0.47, 0.08)
    return p


def w_noodle():
    """The Long Noodle: a bowl as big as a house, and only one noodle in it."""
    w = 8.0
    p = R(421)
    x, z, a, h = 3.55, 1.5, 6.1, 2.75
    p.sheet(rect(w, 5.55, w / 2, SG - 0.05), "#3a3468", t=0.14, bevel=0.03, holes=[rect(a, h, x, z)])
    siding(p, 0, w, 5.8, 12.0, "#3a3468", 3)
    shelf(p, -0.1, w + 0.1, 12.35, 0.6, 0.6, KRAFT)
    recess(p, x - a / 2, x + a / 2, z, z + h, 2.3, "#2c6a70", "#5a3830", "#3a2a3c", y=-0.02)
    frame(p, x, z, a, h, 0.2, 0.16, "#a03a34", 0, WOOD)
    p.box(a + 0.5, 0.75, 0.13, LOLLY, mat=WOOD, bottom=True).move(x, 0.17, z - 0.06)
    p.sheet(rect(a + 0.4, 1.12, x, SG), "#a03a34", t=0.14, mat=WOOD, bevel=0.03).move(0, -0.14, 0)
    for i in range(9):
        p.panel(0.05, 1.0, PAPER, "#6d2426", x - a / 2 + 0.05 + i * a / 8, -0.155, SG + 0.06)
    for j in range(2):                                                                 # bowls on their shelves
        p.box(a - 0.3, 0.45, 0.07, LOLLY, mat=WOOD, bottom=True).move(x, 2.0, z + 1.15 + 0.78 * j)
        for i in range(8):
            q = x - a / 2 + 0.5 + i * (a - 1.0) / 7
            lathe(p, [(0.10, 0), (0.24, 0.12, (CORAL, "#dfe6ea", MUST, TEAL)[(i + j) % 4], PLASTIC), (0.29, 0.28), (0.25, 0.27, "#fff0d0", PLASTIC), (0, 0.10, "#fff0d0", PLASTIC)], 12, (CORAL, "#dfe6ea", MUST, TEAL)[(i + j) % 4], PLASTIC).move(q, 1.95, z + 1.22 + 0.78 * j)
    lathe(p, [(0.0, 0), (0.52, 0), (0.60, 0.12), (0.60, 0.62), (0.66, 0.66), (0.60, 0.68), (0.54, 0.60, "#f2d9a0", KNIT), (0, 0.62, "#f2d9a0", KNIT)], 16, "#8d95ac", TIN).move(5.3, 1.05, z + 0.08)
    lathe(p, [(0.0, 0), (0.42, 0), (0.50, 0.10), (0.50, 0.46), (0.54, 0.50), (0.44, 0.44, "#c9603a", KNIT), (0, 0.45, "#c9603a", KNIT)], 14, "#b9603f", TIN).move(1.5, 1.1, z + 0.08)
    for i in range(4):                                                                 # bowls that are waiting for somebody
        lathe(p, [(0.10, 0), (0.25, 0.13), (0.30, 0.30, CREAM), (0.27, 0.30, "#f0d9a0", KNIT), (0, 0.27, "#f0d9a0", KNIT)], 16, ("#2f5fae", CORAL, "#dfe6ea", MUST)[i], PLASTIC).move(1.2 + 1.5 * i, 0.35, z + 0.07)
    tube(p, [(x - 2.6, 1.0, z + h - 0.16), (x + 2.6, 1.0, z + h - 0.16)], "#ffc46a", 0.045, 7)
    board(p, "menu_long", 7.35, 2.75, 0.95, 0, "#a03a34", 0.06)
    yield up(p, NO)
    shines(NO, x, 0.4, z + h - 0.3, x, -3.6, 0.2, "#ffb45a", 210, 125)
    p = R(422)                                                                         # awning, name, and a rail for lanterns
    n, x0, x1, top, low, out = 8, 0.15, 7.85, 6.1, 4.88, 2.3
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        c = ("#a03a34", "#f0dcb4")[i % 2]
        p.poly([(a, -out, low), (b, -out, low), (b, 0, top), (a, 0, top)], c, DENIM)
        p._quad((a, 0, top - 0.03), (b - a, 0, 0), (0, -out, low - top), shade(c, 0.6), DENIM)
        p.sheet([(a, 0)] + [(a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * g / 4)), -0.34 * math.sin(math.pi * g / 4) ** 0.7) for g in range(1, 4)] + [(b, 0)], c, t=0.02, mat=DENIM, back=True).move(0, -out - 0.01, low)
    for x_ in (x0, x1):
        bar(p, (x_, -out, low - 0.03), (x_, 0, low - 0.55), 0.035, STEEL, TIN)
    bar(p, (x0, -out + 0.08, low - 0.02), (x1, -out + 0.08, low - 0.02), 0.04)
    board(p, "shop_noodle", 4.0, 6.75, 5.6, -0.1, "#f0b429", 0.12)
    yield up(p, NO)
    p = R(423)                                                                         # the bowl
    prof = [(1.1, 7.55, "#d9d2c0", PLASTIC), (1.25, 7.6, "#d9d2c0", PLASTIC), (1.3, 7.8, "#2f5fae", PLASTIC), (2.3, 8.35, "#2f5fae", PLASTIC), (3.0, 9.1, CREAM, PLASTIC), (3.35, 9.9, CREAM, PLASTIC), (3.45, 10.25, "#a03a34", PLASTIC), (3.52, 10.45, CREAM, PLASTIC), (3.35, 10.45, "#e8c67a", KNIT), (3.2, 10.2, "#e8c67a", KNIT), (0, 10.25)]
    lathe(p, prof, 18, CREAM, PLASTIC, a0=180, a1=360)
    for v in p.last:
        v.co.y *= 0.60
    p.move(4.0, 0.05, 0)
    m = p.mark()                                                                       # painted waves round it
    for i in range(13):
        a = math.radians(188 + 13.7 * i)
        for q, zz in ((3.02, 9.12), (3.18, 9.42)):
            pts = [(math.cos(a + t) * (q + 0.02 + 0.13 * abs(u)), 0.60 * math.sin(a + t) * (q + 0.02 + 0.13 * abs(u)), zz + 0.26 * u) for t, u in ((-0.10, 0.0), (-0.05, 0.75), (0.05, 0.75), (0.10, 0.0))]
            p.wire(pts, 0.035, "#2f5fae", PLASTIC, k=3)
    p.group(m).move(4.0, 0.05, 0)
    r = random.Random(6)
    for i in range(12):                                                                # the noodle goes up to the chopsticks, over them and down again
        a = -1.7 + 3.4 * i / 11
        ph = r.uniform(0, 6)
        y0 = -0.9 - 0.35 * math.cos(a * 0.8)
        pts = [(4.0 + a * 1.35, y0, 10.2), (4.0 + a * 1.15, y0 - 0.05, 11.0), (4.0 + a * 0.85 + 0.1 * math.sin(ph), -1.25, 12.2), (4.0 + a * 0.75, -1.30, 13.5), (4.0 + a * 0.72, -1.25, 14.5 + 0.05 * i), (4.0 + a * 0.74, -0.98, 14.85 + 0.05 * i), (4.0 + a * 0.78, -0.74, 14.4), (4.0 + a * 0.85 + 0.12 * math.sin(ph + 1), -0.62, 13.0), (4.0 + a * 1.05, -0.55, 11.6), (4.0 + a * 1.3, -0.5, 10.3)]
        worm(p, pts, [0.105] * len(pts), ("#f3deaa", "#ecd193", "#f7e6bc")[i % 3], KNIT, 6, caps=False)
    lathe(p, [(0, -0.1, CREAM, PLASTIC), (0.72, -0.1, "#f7efe0", PLASTIC), (0.72, 0.1, CREAM, PLASTIC), (0, 0.1)], 14, CREAM, PLASTIC).turn(60, "X").move(1.9, -1.35, 10.6)            # something round with a swirl
    p.band([(1.9 + math.cos(k * 0.6) * 0.055 * k, 10.6 + math.sin(k * 0.6) * 0.055 * k * 0.8) for k in range(11)], 0.10, ROSE, y=-1.52, closed=False)
    p.ball(0.62, "#f7efe0", 12, 8, PLASTIC).size(1, 0.8, 1).move(6.05, -1.1, 10.4)                                                                                                    # half an egg
    p.ball(0.34, "#f0a02c", 10, 6, PLASTIC).move(6.05, -1.46, 10.48)
    yield up(p, NO)
    p = R(424)
    for k, (za, zb, y) in enumerate(((14.2, 15.9, -1.18), (14.9, 16.9, -0.92))):        # chopsticks, held by a frame on the roof
        a, b = Vector((0.4, y, za)), Vector((9.0, y + 0.1, zb))
        p.stick(a, b, 0.12, "#b8443a", 6, PLASTIC, r2=0.17)
        p.stick(a.lerp(b, 0.86), a.lerp(b, 0.90), 0.19, BRASS, 6, TIN)
        p.stick(a.lerp(b, 0.94), a.lerp(b, 0.97), 0.19, BRASS, 6, TIN)
    for x_ in (0.9, 7.2):
        bar(p, (x_, 0.8, 12.2), (x_, -1.0, 14.3 + 0.2 * x_), 0.08, IRON, TIN)
        bar(p, (x_, 2.4, 12.2), (x_, -0.8, 14.5 + 0.2 * x_), 0.06, IRON, TIN)
    # the name once more, letter below letter, to be read from both ends of the street
    x_, y, z0 = 0.42, -1.15, 6.9
    p.sheet(rrect(1.25, 6.7, 0.3, 0, 0, n=3), "#241a48", t=0.14, bevel=0.04, back=True).move(0, -0.07, 0).turn(90, "Z").move(x_, y, z0)
    for sgn in (1, -1):
        m = p.mark()
        for i, ch in enumerate("NOODLES"):
            bent_word(p, ch, 0.70, ("#ffb52e", "#ff5a4a")[i % 2], 0, 5.75 - 0.90 * i, -0.13, 0.036, glow=5.5)
        p.group(m).turn(90 * sgn, "Z").move(x_, y, z0)
    for zz in (0.5, 6.2):
        bar(p, (x_, 0, z0 + zz), (x_, y + 0.5, z0 + zz), 0.05, STEEL, TIN)
    yield up(p, NO)
    glows(NO, 4.0, -1.6, 12.6, "#ffb45a", 60)


def shop_cook():
    """He has pulled this noodle since he was young. Origin: the counter, behind which he stands."""
    p = R(425)
    spun(p, [(0, -0.6), (0.52, -0.6, CREAM, KNIT), (0.46, 0.2, CREAM, KNIT), (0.30, 0.52, CREAM, KNIT), (0.2, 0.6, CREAM, KNIT)], 14)
    spun(p, [(0, 0.5), (0.36, 0.55, "#c99c68", CORK), (0.44, 0.75, "#c99c68", CORK), (0.40, 1.22, "#c99c68", CORK), (0, 1.28, "#c99c68", CORK)], 14)
    ball_eye(p, -0.17, 0.98, 0.155, -0.36, "#7a4a1c", 14, 3)
    ball_eye(p, 0.18, 0.96, 0.125, -0.36, "#7a4a1c", 14, 3)
    p.ball(0.10, CORAL, 7, 5, PLASTIC).move(0.0, -0.46, 0.82)
    for s in (-1, 1):                                                                   # a moustache made of brush
        p.sheet([(s * x, z) for x, z in ((0, 0.05), (0.26, 0.10), (0.34, 0.0), (0.22, -0.06), (0, -0.04))], SOOT, t=0.05, mat=KNIT, back=True).move(0, -0.47, 0.74)
    lathe(p, [(0.33, 0), (0.34, 0.22, "#ffffff", PAPER), (0.47, 0.34, "#f3eee2", PAPER), (0.50, 0.50, "#ffffff", PAPER), (0.34, 0.62, "#ffffff", PAPER), (0, 0.66)], 12, "#e9e2d2", PAPER, smooth_=False).turn(6, "Y").move(0, 0.02, 1.20)
    p.sheet([(-0.3, 0.2), (0.3, 0.2), (0.34, -0.55), (-0.34, -0.55)][::-1], "#2f5fae", t=0.03, mat=DENIM).move(0, -0.55, 0)
    return p


def w_sock():
    """The Other Sock. The house wears a cardigan, because its owner knits when nobody comes."""
    w, c = 8.0, "#d2607c"
    p = R(431)
    p.sheet(rect(w, 5.2, w / 2, SG - 0.05), "#f0dfc4", t=0.14, bevel=0.03, holes=[rect(2.2, 2.75, x, 1.25) for x in (1.55, 6.45)])
    wainscot(p, 0, w, SG, 1.15, "#8a3f62", 3, ((4.0, 2.1),))
    siding(p, 0.1, w - 0.1, 5.2, 11.2, "#2b2450", 2, 0.2)
    # body of the cardigan: two halves, a neck like a V, round shoulders
    left = [(0.0, 5.5), (3.55, 5.5), (3.55, 11.9), (1.95, 15.2), (1.2, 15.15), (0.45, 14.7), (0.05, 13.9)]
    p.sheet(left, c, t=0.35, mat=KNIT, bevel=0.10, scale=0.75).move(0, -0.22, 0)
    p.sheet([(w - x, z) for x, z in left], shade(c, 0.96), t=0.35, mat=KNIT, bevel=0.10, scale=0.75).move(0, -0.22, 0)
    p.sheet(rect(5.4, 5.0, 4.0, 11.0), "#2b2450", t=0.1).move(0, 0.25, 0)
    rib = "#8a3352"
    for i in range(30):                                                                 # the hem: ribs
        x = 0.13 + (w - 0.26) * (i + 0.5) / 30
        p.box(0.17, 0.12, 1.0, rib if i % 2 else shade(rib, 1.18), mat=KNIT, bottom=True).move(x, -0.27, 5.45)
    band_ = [(3.35, 5.5), (4.65, 5.5), (4.65, 11.6), (6.35, 15.35), (5.35, 15.35), (4.0, 12.4), (2.65, 15.35), (1.65, 15.35), (3.35, 11.6)]
    p.sheet(band_, "#f0dfc4", t=0.16, mat=KNIT, bevel=0.05, scale=1.3).move(0, -0.38, 0)
    for z in (6.6, 7.9, 9.2, 10.5, 11.8):                                                # five buttons, one of them not from the same shop
        col = "#2f8f96" if z != 9.2 else MUST
        lathe(p, [(0.40, 0), (0.44, 0.06), (0.42, 0.13), (0.34, 0.15), (0.31, 0.10, shade(col, 0.85), PLASTIC), (0, 0.10)], 16, col, PLASTIC, crease=25).turn(90, "X").move(4.0, -0.40, z)
        for sx in (-1, 1):
            for sz in (-1, 1):
                p.panel(0.075, 0.075, PLASTIC, "#17122a", 4.0 + sx * 0.10, -0.512, z + sz * 0.10 - 0.037)
        p.band([(3.90, z - 0.10), (4.10, z + 0.10)], 0.035, CREAM, y=-0.52, closed=False)
    yield up(p, SO)
    p = R(432)
    for x, k in ((1.75, 0), (6.25, 1)):                                                   # pockets, with balconies in them
        p.sheet([(x - 1.15, 7.3), (x + 1.15, 7.3), (x + 1.2, 9.3), (x - 1.2, 9.3)], shade(c, 1.10), t=0.75, mat=KNIT, bevel=0.10, scale=0.75).move(0, -0.95, 0)
        p.box(2.46, 0.80, 0.42, rib, mat=KNIT).move(x, -0.62, 9.02)
        p._quad((x - 1.1, -0.9, 9.30), (2.2, 0, 0), (0, 0.65, 0), "#3a1f36", KNIT)
        p.stitch([(x - 1.05, 7.4), (x + 1.05, 7.4), (x + 1.08, 8.95), (x - 1.08, 8.95)], y=-0.97, color=CREAM, dash=0.22, gap=0.16, w=0.045)
        pane(p, x, 9.75, 1.5, 1.9, (AMBER, "#ff9f5a")[k], CREAM, -0.22, k=(9, 44)[k])
        pane(p, x - (0.1, -0.1)[k], 12.55, 1.2, 1.3, ("#8fd8ff", AMBER)[k], CREAM, -0.22, k=(27, 3)[k])
    plant(p, 1.0, 9.2, -0.62, 0.7, CORAL)
    plant(p, 2.4, 9.2, -0.62, 0.55, MUST, "#57b86a")
    p.stick((6.9, -0.6, 8.6), (7.15, -0.75, 10.9), 0.035, LOLLY, 5, WOOD)                    # an umbrella, and somebody small
    lathe(p, [(0.16, -0.62, "#2f8f96", DENIM), (0.05, 0.05)], 8, "#2f8f96", DENIM).turn(-6, "Y").move(7.10, -0.72, 10.6)
    for s in (-1, 1):
        ball_eye(p, 5.75 + s * 0.17, 9.52, 0.15 if s < 0 else 0.12, -0.72, "#e0803a", 12, 3)
    p.ball(0.34, "#7f8fd0", 10, 6, KNIT, squash=0.9).move(5.75, -0.44, 9.48)
    # in the neck: a window, a tie of light
    pane(p, 4.0, 13.2, 1.5, 1.3, AMBER, CREAM, 0.25, bars=(1, 0), k=30)
    tube(p, [(2.35, 15.25), (4.0, 11.95), (5.65, 15.25)], "#ff5fa8", 0.05, 7, -0.46, clip=0)
    bar(p, (7.55, 0.3, 14.0), (7.55, -2.2, 14.05), 0.07, LOLLY)
    bar(p, (7.55, 0.3, 15.0), (7.55, -1.7, 14.1), 0.045, shade(LOLLY, 0.8))
    shelf(p, 0.9, 2.6, 15.55, 0.4, 0.35, KRAFT)
    shelf(p, 5.4, 7.1, 15.55, 0.4, 0.35, KRAFT)
    yield up(p, SO)
    # below: a jeweller's, for socks
    p = R(433)
    for x, k in ((1.55, 0), (6.45, 1)):
        a, h, z = 2.2, 2.75, 1.25
        recess(p, x - a / 2, x + a / 2, z, z + h, 0.95, "#3d2358", "#5d3a78", "#2a1a40", KNIT, -0.02, KNIT)
        frame(p, x, z, a, h, 0.13, 0.14, BRASS, 0, TIN)
        lathe(p, [(0.46, 0), (0.46, 0.06, "#8c2f5a", KNIT), (0.34, 0.10, "#8c2f5a", KNIT), (0.30, 0.62, "#8c2f5a", KNIT), (0.40, 0.70, "#a84470", KNIT), (0, 0.74)], 14, BRASS, TIN).move(x, 0.5, z)
        o = smooth([(-0.19, 1.05), (0.19, 1.05), (0.19, 0.38), (0.56, 0.20), (0.58, -0.02), (0.34, -0.10), (-0.10, -0.04), (-0.21, 0.22)], 1)
        cc = ("#f0a23a", "#46b3a4")[k]
        p.sheet(shift(o, x - 0.12, z + 0.92), cc, t=0.12, mat=KNIT, bevel=0.04).move(0, 0.42, 0)
        for q in (0.92, 0.72, 0.52):
            p.sheet(rect(0.40, 0.09, x - 0.12, z + 0.88 + q), CREAM, t=0, mat=KNIT).move(0, 0.41, 0)
        beam(p, (x, 0.45, z + h), (x, 0.45, z + 0.7), 0.16, 0.72, "#ffe6b8", 0.75)
        glim(p, x, 0.45, z + h - 0.05, 0.07, "#ffe6b8", 5)
        p.printed("glass", x, z + h / 2, h, -0.06, 0, "#ffffff", w=a)
        for s in (-1, 1):                                                                  # a curtain tied back
            p.sheet([(x + s * a / 2, z + h), (x + s * a * 0.24, z + h), (x + s * a * 0.43, z + h * 0.42), (x + s * a * 0.36, z), (x + s * a / 2, z)][::s], "#8c2f5a", t=0, mat=KNIT).move(0, 0.12, 0)
    door(p, 4.0, SG, 1.7, 3.55, "#8c2f5a", glass="#ffc46a", rim=BRASS)
    board(p, "shop_sock", 4.0, 4.72, 5.0, -0.02, "#a02c5a", 0.12)
    for x in (1.5, 6.5):
        gooseneck(p, x, 5.2, 0.7, -0.1, BRASS, r=0.2, cone=1.6, power=0.3)
    yield up(p, SO)
    for x in (1.55, 6.45):
        shines(SO, x, 0.4, 3.8, x, -2.6, 0.2, "#ffd6a0", 70, 110)
        glows(SO, x, 0.2, 3.7, "#ffe0b0", 42, 0.08)


def sock_sign():
    """The house's sign: one sock, three metres long, lit. Origin: where it is pegged."""
    p = R(434)
    k = 3.0
    o = smooth([(-0.17, 0), (0.17, 0), (0.17, -0.62), (0.50, -0.78), (0.52, -0.98), (0.30, -1.06), (-0.10, -1.0), (-0.19, -0.75)], 2)
    o = [(x * k, z * k) for x, z in o]
    p.sheet(o, "#e8705a", t=0.34, mat=KNIT, bevel=0.10, back=True, scale=0.8).move(0, -0.17, 0)
    for s in (0, 180):
        q = p.mark()
        for z in (-0.12, -0.27, -0.42):
            p.sheet(rect(0.345 * k, 0.085 * k, 0, z * k), CREAM, t=0, mat=KNIT, scale=0.8).move(0, -0.185, 0)
        p.group(q).turn(s, "Z")
    for y in (-0.30, 0.30):
        tube(p, [(x, y, z) for x, z in offset(o, 0.10)], "#ff5fa8", 0.045, 6, closed=True, clip=0)
    for s in (-1, 1):
        p.box(0.16, 0.5, 0.62, LOLLY, mat=WOOD).move(s * 0.32, 0, -0.35)
    return p


def w_house():
    """No. 41: a present that nobody has unwrapped. The paper is a hundred years old and still cheerful."""
    p = R(441)
    c, dot, rib = "#c65a78", "#f0cf9a", "#f4bf4c"
    a, b = 4.6, 30.0
    # next door: letterboxes, a whole wall of them
    siding(p, 0, a, SG, 9.4, "#3a7f8c", 1)
    siding(p, 0, a, SG, 1.2, "#28505e", 2, -0.06, 0.08)
    shelf(p, -0.1, a + 0.05, 9.8, 0.6, 0.6, KRAFT)
    for j in range(4):
        for i in range(4):
            x, z = 0.85 + 0.92 * i, 1.55 + 0.72 * j
            q = (CORAL, MUST, "#7f8fd0", CREAM, ROSE, "#5fae8a")[(i * 3 + j) % 6]
            p.box(0.74, 0.17, 0.56, q, mat=TIN, bottom=True).move(x, -0.085, z)
            p.panel(0.5, 0.05, PLASTIC, "#17122a", x, -0.175, z + 0.38)
    p.printed("clearance", 0.65, 5.4, 1.05, -0.02, -3, "#3a7f8c")
    p.printed("env_d", 2.7, 2.6, 0.42, -0.19, 20, CREAM)
    pane(p, 2.3, 5.4, 2.0, 2.2, AMBER, CREAM, k=47)
    gooseneck(p, 2.3, 4.55, 0.7, 0, MUST, r=0.24, cone=2.4)
    p.digits(41, 3.9, 8.6, 0.6, -0.02, "#3a7f8c")
    yield up(p, HO)
    glows(HO, 2.3, -0.8, 4.2, "#ffcf90", 40)
    p = R(442)                                                                          # the paper
    top = 13.8
    p.sheet(rect(7.0, top - SG, 8.1, SG), c, t=0.2, bevel=0.05, holes=[rect(3.2, 4.349, 8.0, SG + 0.001)])
    siding(p, 11.6, b, SG, top, c, 4, t=0.2, tones=0.04)
    for s in (0, 1):                                                                     # how thick the wall is where one walks in
        x = 6.4 if s == 0 else 9.6
        p._quad((x, 0 if s == 0 else 1.0, SG), (0, 1.0 if s == 0 else -1.0, 0), (0, 0, 4.35), "#8a4a34", WOOD)
    p._quad((6.4, 1.0, 4.6), (3.2, 0, 0), (0, -1.0, 0), "#6d3828", WOOD)
    p._quad((b, 0, SG), (0, 1.0, 0), (0, 0, top - SG), shade(c, 0.8), CARD)
    r = random.Random(41)
    for j in range(9):                                                                    # dots
        for i in range(17):
            x = a + 0.9 + 1.55 * i + (0.78 if j % 2 else 0)
            z = 1.1 + 1.52 * j
            if x > b - 0.5 or 5.7 < x < 10.3 and z < 9.4 or 16.0 < x < 18.7 or any(abs(x - q) < 1.75 and 6.4 < z < 11.4 for q in (13.4, 21.6, 26.4)):
                continue
            p.sheet(circle(0.36, 10, x + r.uniform(-0.03, 0.03), z), dot, t=0, mat=PAPER).move(0, -0.015, 0)
    tear_ = [(26.6, SG), (30.0, SG), (30.0, 5.2), (29.2, 4.7), (28.9, 3.6), (28.1, 3.2), (27.7, 2.0), (26.9, 1.4)]
    p.sheet(tear_, KRAFT, t=0, mat=CARD).move(0, -0.022, 0)                               # here the box comes through
    p.band(tear_[2:], 0.10, "#f3e4d4", y=-0.03, closed=False)
    yield up(p, HO)
    p = R(443)                                                                             # the ribbon
    x = 17.35
    p.sheet(rect(2.1, top - SG, x, SG), rib, t=0.07, mat=KNIT, bevel=0.02, scale=0.5).move(0, -0.09, 0)
    for s in (-1, 1):
        p.sheet(rect(0.14, top - SG, x + s * 0.86, SG), "#f6dc9a", t=0, mat=KNIT).move(0, -0.102, 0)
    p.sheet(rect(b - a, 1.35, (a + b) / 2, 5.25), rib, t=0.07, mat=KNIT, bevel=0.02, scale=0.5, turned=True).move(0, -0.10, 0)
    for z in (5.36, 6.36):
        p.sheet(rect(b - a, 0.12, (a + b) / 2, z), "#f6dc9a", t=0, mat=KNIT).move(0, -0.112, 0)
    shelf(p, a - 0.1, b + 0.1, top + 0.35, 0.6, 0.6, KRAFT)
    # and its bow, up on the roof
    for s in (-1, 1):
        lo = [(0, 0), (1.2, 1.5), (3.2, 2.6), (4.7, 2.5), (5.2, 1.4), (4.2, 0.5), (2.2, 0.12), (0, 0)]
        P = [Vector(q) for q in lo]
        fine = [P[0]] + [w for u, v in zip(P, P[1:]) for w in (u.lerp(v, 0.25), u.lerp(v, 0.75))] + [P[-1]]
        p.strip([(x + s * q.x, top + 0.55 + q.y) for q in (fine if s > 0 else fine[::-1])], 1.9, rib, 0.10, KNIT, 0.5, y=-0.9)
        td = [(0.2, 0.1), (1.6, 0.35), (2.7, -0.15), (3.3, -1.2), (3.5, -2.5)]
        p.strip([(x + s * u, top + 0.45 + v) for u, v in (td if s > 0 else td[::-1])], 1.3, shade(rib, 0.94), 0.08, KNIT, 0.5, y=-1.05)
    p.ball(0.95, shade(rib, 1.08), 14, 8, KNIT, squash=0.95, scale=0.5).size(1.0, 1.05, 1.0).move(x, 0.05, top + 0.85)
    yield up(p, HO)
    p = R(444)                                                                              # windows: the party is on the first floor
    for i, (x, w, z, h, g, k) in enumerate(((13.4, 2.6, 7.6, 3.0, "#ffb14a", 5), (21.6, 2.6, 7.6, 3.0, "#ffb14a", 16), (26.4, 2.6, 7.6, 3.0, "#ff9a5a", 38), (12.6, 1.7, 2.0, 2.1, AMBER, 21), (15.0, 1.4, 2.0, 2.1, "#ff9f5a", 6), (20.6, 1.8, 2.0, 2.1, "#8fd8ff", 33), (24.0, 1.8, 2.0, 2.1, AMBER, 48))):
        pane(p, x, z, w, h, g, CREAM, n=1, k=k, bars=(1, 1), sill=0.5 if z > 4 else 0.18)
        if z > 4:                                                                            # paper chains across the glass
            for j in range(9):
                u = j / 8
                p.sheet(circle(0.11, 8, x - w / 2 + 0.12 + (w - 0.24) * u, z + h - 0.25 - 0.55 * 4 * u * (1 - u)), (CORAL, TEAL, MUST, CREAM)[j % 4], t=0.03, mat=PAPER, holes=[circle(0.06, 6, x - w / 2 + 0.12 + (w - 0.24) * u, z + h - 0.25 - 0.55 * 4 * u * (1 - u))]).move(0, -0.11, 0)
            glows(HO, x, -1.1, z + 1.2, "#ffb45a", 46)
    for x in (13.4, 21.6, 26.4):
        pane(p, x, 11.95, 1.3, 1.0, AMBER, CREAM, bars=(1, 0), k=int(x * 3) % 50)
    bill(p, "poster_party", 11.2, 2.7, 1.9, 0, -3)
    yield up(p, HO)
    p = R(445)                                                                              # the way in, in bulbs and garlands
    x, w, h = 8.0, 3.2, 4.35
    frame(p, x, SG, w, h, 0.34, 0.17, CREAM, 0, PAPER, True)
    frame(p, x, SG, w + 0.68, h + 0.34, 0.12, 0.10, CORAL, 0, PAPER, True)
    arch_ = [(x - w / 2 - 0.17, SG + 0.5), (x - w / 2 - 0.17, SG + h + 0.17), (x + w / 2 + 0.17, SG + h + 0.17), (x + w / 2 + 0.17, SG + 0.5)]
    bulbs(p, arch_, "#ffd08a", 0.42, 0.075, -0.18, False, 4.4)
    p.slab(4.9, 1.5, 0.26, KRAFT, layers=1).turn(7, "X").move(x, -1.45, SG + h + 0.62)
    festoon(p, (x - 2.4, -1.5, SG + h + 0.55), (x + 2.4, -1.5, SG + h + 0.55), 0.5, (CORAL, "#ffd48a", CYAN, "#ff8fc0", LIME), 11, 0.10)
    festoon(p, (x + 2.2, -0.5, 6.0), (b - 0.6, -0.5, 7.3), 0.7, (CORAL, "#ffd48a", CYAN, "#ff8fc0", LIME), 26, 0.10)
    p.printed("mat", 0, 0, 1.0, 0, 0, SLATE).lay(x, -0.75, SG + 0.015)
    p.digits(41, x - 2.75, 3.6, 0.95, -0.02, c)
    p.sheet(rrect(2.0, 1.62, 0.12, x + 3.0, 1.55, n=1), "#7a4a30", t=0.08, mat=WOOD, bevel=0.02).move(0, -0.08, 0)      # behind the plate
    yield up(p, HO)
    for x in (13.6, 21.1):
        shines(HO, x, -2.4, 13.2, 17.35 + (x - 17.35) * 0.35, -0.2, 16.0, "#ffd48a", 420, 80)
    glows(HO, 8.0, -1.2, 4.6, "#ffc57a", 110)
    p = R(446)                                                                               # chimneys: rolled-up invitations
    for x, h, col in ((6.6, 3.4, CREAM), (27.6, 4.2, "#e9d3c0")):
        lathe(p, [(0.62, 13.6), (0.62, 13.6 + h), (0.54, 13.6 + h, "#8a7a68"), (0.54, 13.4 + h - 0.6, "#8a7a68")], 14, col, PAPER).move(x, 1.6, 0)
        p.tube(0.66, 0.34, CORAL, 14, mat=KNIT, open_=True).move(x, 1.6, 13.6 + h * 0.45)
    antenna(p, 12.2, 14.1, 3.0, 1.5, STEEL, REDN)
    for x in (22.6,):                                                                        # a dormer
        p.sheet([(x - 1.3, 14.1), (x + 1.3, 14.1), (x + 1.3, 15.4), (x, 16.6), (x - 1.3, 15.4)], "#3a7f8c", t=0.2, bevel=0.05).move(0, 0.3, 0)
        pane(p, x, 14.5, 1.2, 1.1, AMBER, CREAM, 0.3, bars=(1, 0), k=17)
        for s in (-1, 1):
            m = p.mark()
            p.slab(2.15, 1.6, 0.22, KRAFT, layers=1, joints=False)
            p.group(m).turn(s * 43, "Y").move(x + s * 0.72, -0.05, 15.88)
    yield up(p, HO)


def neon_party():
    """PARTY, and an arrow that says where. Origin: the middle of its lower edge, its back to the wall."""
    p = R(451)
    p.sheet(rrect(4.6, 2.0, 0.35, -0.35, 0, n=3), "#2b1a4a", t=0.14, bevel=0.04).move(0, -0.42, 0)
    bent_word(p, "PARTY", 1.22, "#ff4fa0", -0.55, 0.40, -0.54, 0.055, glow=6, paint="#ffe3ec", pw=0.2)
    up_ = shift(arrow(3.3, 1.75, 0, 0, 0.40, 0.42), 2.45, 1.65, 1, 90)
    p.sheet(up_, "#2b1a4a", t=0.16, bevel=0.04).move(0, -0.50, 0)
    tube(p, offset(up_, -0.16), AMBER, 0.055, 6.5, -0.62, closed=True, clip=0)
    bulbs(p, [(2.45, 0.35), (2.45, 2.75)], "#ffe0a0", 0.42, 0.08, -0.54, False, 4.5)
    for x, z in ((-2.2, 0.4), (-2.2, 1.6), (1.6, 0.4), (1.6, 1.6)):
        bar(p, (x, -0.28, z), (x, 0.0, z), 0.045, STEEL, TIN)
    return p


def balloon():
    """Origin: the knot. Painted white: tint it."""
    p = R(452)
    lathe(p, [(0.0, 0.0), (0.05, 0.02), (0.10, 0.10), (0.32, 0.36), (0.45, 0.68), (0.44, 0.98), (0.30, 1.22), (0.12, 1.33), (0, 1.35)], 14, "#ffffff", PLASTIC)
    p.tube(0.055, 0.05, "#d8d2d0", 6, mat=PLASTIC, r2=0.02).move(0, 0, -0.04)
    p.wire([(0, 0, 0), (0.03, 0.01, -0.35), (-0.03, 0, -0.7), (0.02, -0.01, -1.1)], 0.01, CREAM, KNIT, k=3)
    return p


# --- the theatre ---------------------------------------------------------------------------------------------------------------------------------
def s_theatre():
    """The One Metre Theatre: a paper stage nine metres wide. They only have one play."""
    c = "#6a2f5e"
    x, sw, sz, sh = 15.0, 9.0, 0.95, 5.75
    p = R(461)
    hole = rect(sw, sh, x, sz)
    body = [(7.42, SG - 0.25), (22.58, SG - 0.25), (22.58, 12.2), (20.8, 12.2), (20.8, 13.6), (18.6, 13.6)] + arc(3.6, 0, 180, 12, 15.0, 14.2) + [(11.4, 13.6), (9.2, 13.6), (9.2, 12.2), (7.42, 12.2)]
    p.sheet(tidy_(body), c, t=0.3, bevel=0.06, holes=[hole])
    # wings: the scenery store, the stage door
    siding(p, 0, 7.5, 0, 8.6, "#41588a", 2)
    siding(p, 22.5, 30, 0, 9.8, "#3f6f74", 2)
    siding(p, 0, 7.5, 0, 1.4, "#2a3a63", 3, -0.06, 0.08)
    wainscot(p, 22.5, 30, 0, 1.4, "#2a4c54", 3, ((24.6, 2.5),))
    for q in (0.03, 29.97):                                                             # posts in the corners, where walls only just meet
        p.box(0.16, 0.16, 8.6, "#33285a").move(q, -0.02, 0)
    shelf(p, -0.1, 7.6, 9.0, 0.7, 0.7, KRAFT)
    shelf(p, 22.4, 30.1, 10.2, 0.7, 0.7, KRAFT)
    siding(p, 9.6, 20.4, 14.0, 20.0, "#33285a", 3, 1.8, 0.2)                          # the tower where they keep the sky
    shelf(p, 9.4, 20.6, 20.4, 0.5, 0.7, KRAFT, y=1.8)
    for q in (11.6, 18.4):
        pane(p, q, 17.6, 1.5, 1.5, AMBER, SAND, 1.8, k=int(q * 5) % 50)
    yield up(p, SS)
    p = R(462)                                                                          # what one looks into
    d = 4.2
    p._quad((x - sw / 2, 0.25, sz), (sw, 0, 0), (0, d, 0), "#a8743c", WOOD)
    p._quad((x - sw / 2 - 1.0, d, sz - 0.3), (sw + 2.0, 0, 0), (0, 0, 1.7), "#ff9a6a", PAPER)
    p._quad((x - sw / 2 - 1.0, d, sz + 1.4), (sw + 2.0, 0, 0), (0, 0, 1.5), "#e86f86", PAPER)
    p._quad((x - sw / 2 - 1.0, d, sz + 2.9), (sw + 2.0, 0, 0), (0, 0, 1.6), "#9a4a9a", PAPER)
    p._quad((x - sw / 2 - 1.0, d, sz + 4.5), (sw + 2.0, 0, 0), (0, 0, 2.6), "#3a357f", PAPER)
    for s in (-1, 1):
        q = x + s * (sw / 2 + 0.4)
        p._quad((q, 0.3 if s < 0 else d, sz - 0.2), (0, d - 0.3 if s < 0 else 0.3 - d, 0), (0, 0, sh + 0.8), "#4a2352", CARD)
    p._quad((x - sw / 2 - 1, d, sz + sh + 0.6), (sw + 2, 0, 0), (0, 0.3 - d, 0), "#2a1836", CARD)
    p.sheet(circle(1.05, 22, x - 2.3, sz + 1.9), "#ffd76a", t=0.05, mat=PAPER).move(0, d - 0.1, 0)                  # a paper sun that never quite sets
    p.sheet(star(1.7, 1.15, 14, x - 2.3, sz + 1.9), "#ffb04a", t=0.04, mat=PAPER).move(0, d - 0.05, 0)
    for u, v, q in ((1.2, 5.1, 0.13), (2.9, 4.6, 0.09), (-0.6, 5.4, 0.10), (3.6, 5.4, 0.12), (-3.4, 5.0, 0.12)):
        p.sheet(star(q, q * 0.45, 5, x + u, sz + v), "#ffe9a8", t=0.02, mat=FOIL).move(0, d - 0.08, 0)
    for u, v, k in ((1.9, 3.7, 1.0), (-0.9, 4.3, 0.7)):                                    # clouds on strings
        p.sheet(dome([(x + u - 0.8 * k, sz + v, 0.45 * k), (x + u, sz + v + 0.12 * k, 0.65 * k), (x + u + 0.8 * k, sz + v, 0.42 * k)], 20, sz + v - 0.1), "#f3dfe6", t=0.05, mat=PAPER, back=True).move(0, 3.2, 0)
        cord(p, (x + u, 3.22, sz + v + 0.6), (x + u, 3.22, sz + sh + 0.6), 0, 0.012, CREAM, mat=KNIT)
    yield up(p, SS)
    p = R(463)                                                                              # curtains: folds that were never washed
    vc = "#a02c58"
    for s in (-1, 1):
        q = x + s * sw / 2
        n = 7
        for i in range(n):
            u0, u1 = 1.75 * i / n, 1.75 * (i + 1) / n
            tone = shade(vc, 1.12 if i % 2 else 0.72)
            y0, y1 = (0.36, 0.62) if i % 2 else (0.62, 0.36)
            A = [(q - s * u, y, z) for u, y, z in ((u0, y0, sz + sh), (u1, y1, sz + sh), (u1 * 0.62, y1, sz + 2.3), (u0 * 0.62, y0, sz + 2.3))]
            B = [(q - s * u, y, z) for u, y, z in ((u0 * 0.62, y0, sz + 2.3), (u1 * 0.62, y1, sz + 2.3), (u1 * 0.86, y1, sz), (u0 * 0.86, y0, sz))]
            p.poly(A, tone, KNIT, both=True)
            p.poly(B, tone, KNIT, both=True)
        p.wire([(q - s * u, y, z) for u, y, z in ((0.0, 0.3, sz + 2.7), (0.6, 0.25, sz + 2.35), (1.15, 0.35, sz + 2.3))], 0.06, MUST, KNIT, k=5)
        p.ball(0.13, MUST, 7, 5, KNIT).move(q - s * 0.5, 0.22, sz + 2.15)
    n = 9
    for i in range(n):                                                                       # the valance
        a, b = x - sw / 2 + sw * i / n, x - sw / 2 + sw * (i + 1) / n
        o = [(a, sz + sh + 0.02), (b, sz + sh + 0.02)] + [(b - (b - a) * g / 6, sz + sh - 0.75 - 0.42 * math.sin(math.pi * g / 6)) for g in range(7)]
        p.sheet(o, shade(vc, 1.05 if i % 2 else 0.85), t=0, mat=KNIT).move(0, 0.2 + 0.02 * (i % 2), 0)
        p.band([(b - (b - a) * g / 6, sz + sh - 0.70 - 0.42 * math.sin(math.pi * g / 6)) for g in range(7)], 0.09, MUST, y=0.18, closed=False, mat=KNIT)
    yield up(p, SS)
    p = R(464)                                                                                 # the frame, cut out of card with nail scissors
    m = p.mark()
    ow, oh = sw + 1.9, sh + 1.55
    outer = []
    for i in range(15):
        a0 = x - ow / 2 + ow * i / 15
        outer += [(a0 + ow / 15 * u, sz + oh - 0.55 + 0.34 * math.sin(math.pi * u)) for u in (0.0, 0.3, 0.7)]
    outer = [(x - ow / 2, SG - 0.2)] + outer + [(x + ow / 2, sz + oh - 0.55), (x + ow / 2, SG - 0.2)]
    p.sheet(outer, "#e8c068", t=0.10, mat=PAPER, bevel=0.03, holes=[rect(sw + 0.12, sh + 0.06, x, sz)]).move(0, -0.10, 0)
    p.sheet(rect(sw + 0.9, sh + 0.45, x, sz - 0.02), "#8c2447", t=0.08, mat=PAPER, bevel=0.02, holes=[rect(sw + 0.02, sh + 0.02, x, sz)]).move(0, -0.18, 0)
    for s in (-1, 1):
        for i in range(8):
            z = sz + 0.35 + 0.78 * i
            p.sheet(star(0.17, 0.08, 5, x + s * (sw / 2 + 0.68), z), "#fff0c8", t=0.02, mat=FOIL).move(0, -0.12, 0)
    p.sheet(rect(sw + 1.9, 0.9, x, SG - 0.25), "#5a2450", t=0.17, mat=WOOD, bevel=0.03).move(0, -0.17, 0)
    p.box(sw + 1.9, 0.44, 0.12, "#e8c068", mat=WOOD, bottom=True).move(x, 0.02, sz - 0.12)
    p.group(m)
    for i in range(9):                                                                          # footlights in shells
        q = x - 4.0 + i
        lathe(p, [(0.24, 0), (0.22, 0.16), (0.10, 0.27), (0, 0.29)], 10, "#e8c068", TIN, a0=180, a1=360).move(q, 0.06, sz)
        glim(p, q, 0.14, sz + 0.12, 0.09, "#ffe0a0", 5)
    b_ = [(x - sw / 2 - 0.30, sz + 0.3), (x - sw / 2 - 0.30, sz + sh + 0.26), (x + sw / 2 + 0.30, sz + sh + 0.26), (x + sw / 2 + 0.30, sz + 0.3)]
    bulbs(p, b_, "#ffd48a", 0.62, 0.075, -0.19, False, 4.2)
    yield up(p, SS)
    p = R(465)                                                                                    # above it a fan of paper, and the theatre's face
    fx, fz, r1 = 15.0, 10.6, 5.6
    n = 15
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        col = ("#e0644e", "#f0dcb4", "#2f8f96")[i % 3]
        o = [(fx + math.cos(a0) * 1.5, fz + math.sin(a0) * 1.5)] + [(fx + math.cos(a0) * r1, fz + math.sin(a0) * r1), (fx + math.cos(a0 * 0.75 + a1 * 0.25) * (r1 + 0.32), fz + math.sin(a0 * 0.75 + a1 * 0.25) * (r1 + 0.32)), (fx + math.cos(a0 * 0.25 + a1 * 0.75) * (r1 + 0.32), fz + math.sin(a0 * 0.25 + a1 * 0.75) * (r1 + 0.32)), (fx + math.cos(a1) * r1, fz + math.sin(a1) * r1), (fx + math.cos(a1) * 1.5, fz + math.sin(a1) * 1.5)]
        p.sheet(o, col, t=0.10, mat=PAPER, bevel=0.03).move(0, -0.30 - 0.14 * (i % 2), 0)
        bulb_phase(p, fx + math.cos(am) * (r1 - 0.35), fz + math.sin(am) * (r1 - 0.35), 0.10, "#ffd48a", -0.42 - 0.14 * (i % 2), 4.5, (i % 4) / 4)
        bulb_phase(p, fx + math.cos(am) * (r1 - 1.9), fz + math.sin(am) * (r1 - 1.9), 0.08, "#ffd48a", -0.42 - 0.14 * (i % 2), 4.5, (i % 4) / 4)
    p.sheet(star(2.55, 2.02, 18, fx, fz + 1.15), "#f0a93c", t=0.12, mat=PAPER, bevel=0.03).move(0, -0.62, 0)              # a paper sun, on nights this week
    p.sheet(circle(1.85, 30, fx, fz + 1.15), "#ffd672", t=0.35, mat=PAPER, bevel=0.10).move(0, -0.88, 0)
    p.eye(fx - 0.70, fz + 1.60, 0.50, -0.88, iris="#2f6fd0")
    p.eye(fx + 0.68, fz + 1.54, 0.42, -0.88, iris="#2f6fd0")
    smile = arc(1.05, 212, 332, 12, fx, fz + 1.22)
    p.band(smile, 0.075, "#7a3a2a", y=-0.895, closed=False, mat=KNIT)
    for q in smile[1:-1:2]:
        d = (Vector(q) - Vector((fx, fz + 1.22))).normalized() * 0.13
        p.band([(q[0] - d.x, q[1] - d.y), (q[0] + d.x, q[1] + d.y)], 0.055, "#7a3a2a", y=-0.90, closed=False, mat=KNIT)
    lathe(p, [(1.02, 0.0, "#3a4fa8", KNIT), (1.08, 0.12, "#e8c068", KNIT), (1.02, 0.30, "#3a4fa8", KNIT), (0.62, 1.15, "#3a4fa8", KNIT), (0.10, 1.9, "#3a4fa8", KNIT), (0, 1.95)], 14, "#3a4fa8", KNIT).size(1, 0.42, 1).turn(-16, "Y").move(fx + 0.35, -0.72, fz + 2.62)      # and its nightcap
    p.ball(0.24, "#f4ead0", 8, 6, KNIT).move(fx - 0.22, -0.74, fz + 4.49)
    yield up(p, SS)
    p = R(466)                                                                                      # its name
    m = p.mark()
    sb = rrect(11.6, 2.35, 0.5, x, 7.62, n=3)
    p.sheet(offset(sb, 0.16), "#e8c068", t=0.18, bevel=0.05).move(0, 0.08, 0)
    p.sheet(sb, "#2b1646", t=0.16, bevel=0.05)
    p.group(m).move(0, -0.95, 0)
    bent_word(p, "THEATRE", 1.42, "#ff5fa8", x, 8.07, -1.09, 0.062, glow=6, paint="#ffe3ec", pw=0.21)
    bulbs(p, offset(sb, -0.2), "#ffd48a", 0.62, 0.075, -0.97)
    for q in (10.2, 13.4, 16.6, 19.8):
        bar(p, (q, -0.7, 8.0), (q, 0, 8.0), 0.06, IRON, TIN)
        bar(p, (q, -0.7, 9.6), (q, 0, 9.6), 0.06, IRON, TIN)
    # what hangs on the wings
    board(p, "programme", 5.9, 3.35, 2.1, 0, "#e8c068", 0.08)
    gooseneck(p, 5.9, 5.0, 0.8, 0, "#8c2447", r=0.28, cone=2.8)
    bill(p, "poster_sea", 2.9, 3.2, 2.7, 0, -2)
    bill(p, "poster_party", 0.95, 2.6, 1.8, 0, 3)
    pane(p, 1.9, 6.2, 1.6, 1.6, AMBER, CREAM, k=36)
    pane(p, 5.6, 6.2, 1.6, 1.6, "#ff9f5a", CREAM, k=4)
    door(p, 24.6, 0.0, 2.1, 4.0, "#8c2447", rim="#e8c068")
    board(p, "staff", 24.6, 4.75, 1.4, 0, SOOT, 0.06)
    gooseneck(p, 24.6, 5.2, 0.7, 0, NAVY, r=0.24, cone=2.6)
    bill(p, "poster_hands", 27.0, 3.0, 2.3, 0, 2)
    bill(p, "poster_glove", 28.75, 2.4, 1.5, 0, -4)
    pane(p, 26.2, 6.9, 1.8, 1.8, "#8fd8ff", CREAM, k=29)
    pane(p, 28.7, 6.9, 1.2, 1.8, AMBER, CREAM, k=10)
    yield up(p, SS)
    p = R(467)                                                                                       # scenery that did not fit in
    for q, z, o, col in ((1.6, 8.9, [(0, 0), (0.5, 0), (0.5, 1.2), (1.5, 1.0), (1.2, 2.0), (1.7, 2.6), (0.9, 3.0), (0.3, 4.0), (-0.3, 3.0), (-1.1, 2.6), (-0.7, 2.0), (-1.0, 1.0), (0, 1.2)], "#2f8f6a"),
                         (5.3, 8.9, [(-1.2, 0), (1.2, 0), (1.45, 2.3), (0.72, 1.5), (0, 2.7), (-0.72, 1.5), (-1.45, 2.3)], "#e8b84a"),
                         (27.2, 10.1, [(-1.6, 0), (1.6, 0), (1.6, 1.4), (1.1, 1.4), (1.1, 2.6), (0.4, 2.6), (0.4, 1.9), (-0.4, 1.9), (-0.4, 2.6), (-1.1, 2.6), (-1.1, 1.4), (-1.6, 1.4)], "#8a8fb8")):
        p.sheet([(q + a, z + b) for a, b in o], col, t=0.12, bevel=0.03, back=True).move(0, 0.5, 0)
        bar(p, (q, 0.6, z), (q, 1.6, z), 0.08)
        bar(p, (q, 0.62, z + 1.6), (q, 1.9, z), 0.06)
    yield up(p, SS)
    # light for the stage
    for u, col in ((-3.2, "#ffd9a0"), (0.0, "#fff0d0"), (3.2, "#ffc0c8")):
        shines(SS, x + u, 0.45, sz + sh - 0.2, x + u * 0.5, 4.2, sz + 2.6, col, 520, 105)
    shines(SS, x, -1.6, 7.3, x, -4.6, 0, "#ffb0c8", 240, 130)


def tidy_(pts, eps=0.02):
    """No two corners in the same place."""
    out = []
    for q in pts:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > eps:
            out.append(q)
    return out


def puppet_boat():
    """A paper boat on a rod, sailing to the left as one looks at it. Origin: the water line. It travels nose first."""
    p = R(471)
    k = p.mark()
    hull = [(-1.15, 0.30), (-0.70, -0.32), (0.70, -0.32), (1.15, 0.30)]
    for s, y in ((1, -0.10), (-1, 0.10)):
        p.sheet(hull, "#f7f3ea", t=0.03, mat=PAPER, back=True).move(0, y, 0)
        p.sheet([(-0.62, 0.02), (0.0, 1.05), (0.62, 0.02)][::-1], "#ece4d4", t=0.03, mat=PAPER, back=True).move(0, y * 0.45, 0.12)
        for i in range(5):
            q = -0.85 + 0.36 * i
            p.poly([(q, y * 1.02 - 0.014 * s, 0.10), (q + 0.16, y * 1.02 - 0.014 * s, 0.10), (q + 0.24, y * 1.02 - 0.014 * s, 0.24), (q + 0.08, y * 1.02 - 0.014 * s, 0.24)], ("#d9483a", "#3a62b8")[i % 2], PAPER, both=True)
    p.stick((0.0, 0, 0.9), (0.0, 0, 1.75), 0.022, LOLLY, 4, WOOD)
    p.sheet([(0.0, 1.45), (-0.62, 1.60), (0.0, 1.75)], CORAL, t=0.02, mat=PAPER, back=True)
    p.stick((0.0, 0, -2.2), (0.0, 0, -0.3), 0.03, LOLLY, 5, WOOD)
    p.group(k).turn(-90, "Z")                                                            # built as one sees it, then its bow is turned to the front
    return p


def puppet_fish():
    """It has been in every one of the plays. Origin: its middle, on a rod from below."""
    p = R(472)
    o = smooth([(-1.0, 0.0), (-0.55, 0.52), (0.25, 0.55), (0.85, 0.12), (1.35, 0.55), (1.45, 0.0), (1.35, -0.55), (0.85, -0.12), (0.25, -0.50), (-0.55, -0.48)], 2)
    for s in (0, 180):
        k = p.mark()
        p.sheet(o if not s else [(-u, v) for u, v in o], "#e8803a", t=0.05, mat=PAPER, bevel=0.015).move(0, -0.06, 0)
        g = 1 if not s else -1
        for i in range(3):
            p.band([(g * (-0.12 + 0.30 * i) + math.cos(t) * 0.20 * g, math.sin(t) * 0.34) for t in [math.pi * (0.5 + q / 5) for q in range(6)]], 0.05, "#fbe3b4", y=-0.075, closed=False)
        ball_eye(p, g * -0.58, 0.14, 0.15, -0.06, "#2f9f86", 12, 3)
        p.group(k).turn(s, "Z")
    p.stick((0.1, 0, -3.0), (0.1, 0, -0.4), 0.03, LOLLY, 5, WOOD)
    return p


def puppet_moon():
    """Not the real one. It knows. Origin: the hook of its string."""
    p = R(473)
    p.stick((0, 0, -1.7), (0, 0, 0), 0.014, CREAM, 4, KNIT)
    cr = [(math.cos(math.radians(a)) * 0.95, math.sin(math.radians(a)) * 0.95) for a in range(60, 301, 16)] + [(0.30 + math.cos(math.radians(a)) * 0.72, math.sin(math.radians(a)) * 0.72) for a in range(285, 74, -16)]
    p.sheet([(x + 0.1, z - 2.6) for x, z in cr], "#f6dc8a", t=0.14, mat=FOIL, bevel=0.03, back=True).move(0, -0.07, 0)
    ball_eye(p, -0.55, -2.42, 0.13, -0.075, "#6a4fb0", 12, 3)
    p.band(arc(0.16, 200, 330, 5, -0.52, -2.75), 0.04, "#8a5a2a", y=-0.085, closed=False)
    return p


def wave():
    """A row of waves, wider than the stage. Origin: the middle of its foot."""
    p = R(474)
    n = 9
    w = 11.4
    o = [(-w / 2, -0.9)]
    for i in range(n):
        a = -w / 2 + w * i / n
        o += [(a + w / n * u, 0.62 + h) for u, h in ((0.0, 0.0), (0.18, 0.10), (0.38, 0.40), (0.62, 0.52), (0.84, 0.40), (0.90, 0.26), (0.78, 0.22), (0.80, 0.08))]
    o += [(w / 2, 0.62), (w / 2, -0.9)]
    p.sheet(tidy_(o)[::-1], "#ffffff", t=0.05, mat=PAPER, bevel=0.0, back=True)
    for i in range(n):
        a = -w / 2 + w * (i + 0.5) / n
        p.band([(a - 0.42, 0.32), (a - 0.1, 0.50), (a + 0.25, 0.44)], 0.06, "#f2efe6", y=-0.012, closed=False)
    return p


# =====================================================================================================================================
# Loading Street: the road, and what stands on it
# =====================================================================================================================================
def kerb(p, x0, x1, y0, y1, up_x):
    """A sloping kerb of board, painted length by length. up_x: +1 if the pavement lies to the east of it. It reaches under the pavement and into
    the road, or one would see a slit of nothing along both."""
    n = max(1, round((y1 - y0) / 1.9))
    lo, hi = -0.010, SG - 0.002
    x0, x1 = (x0 - 0.06, x1 + 0.04) if up_x > 0 else (x0 - 0.04, x1 + 0.06)
    z0, z1 = (lo, hi) if up_x > 0 else (hi, lo)
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        f = p.bm.faces.new([p.bm.verts.new(q) for q in ((x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0))])
        p._paint((f,), ("#d8b98a", "#8d7a86")[i % 2], PAPER)
    for y, s in ((y0, -1), (y1, 1)):
        x = x1 if up_x > 0 else x0
        q = [p.bm.verts.new(v) for v in ((x0, y, lo), (x1, y, lo), (x, y, hi))]
        f = p.bm.faces.new(q if s < 0 else q[::-1])
        p._paint((f,), "#8d7a6c", CARD)
    return p


def street_ground():
    c = "#5f5a7c"
    p = R(501)
    flooring(p, 4.9, 25.1, 15.9, 48, 0, c, tile=6.4, dirt=0.05)
    yield p
    p = R(502)
    flooring(p, 4.9, 25.1, 48, 82.6, 0, c, tile=6.4, dirt=0.05)
    flooring(p, 0, 4.9, 45.9, 58.1, 0, c, tile=6.0, dirt=0.05)
    flooring(p, 25.1, 30, 45.9, 58.1, 0, c, tile=6.0, dirt=0.05)
    yield p
    p = R(503)
    for y0, y1 in ((15.9, 46), (58, 82.6)):
        flooring(p, -0.1, 4.5, y0, y1, SG, "#a8927f", tile=2.3, dirt=0.08)
        flooring(p, 25.5, 30.1, y0, y1, SG, "#a8927f", tile=2.3, dirt=0.08)
        kerb(p, 4.5, 5.0, y0, y1, -1)
        kerb(p, 25.0, 25.5, y0, y1, 1)
    for y, s in ((46.0, 1), (58.0, -1)):                                          # the ends of the pavements
        for x0, x1 in ((0, 4.6), (25.4, 30)):
            a = (x1, y, -0.03) if s > 0 else (x0, y, -0.03)
            p._quad(a, (x0 - x1 if s > 0 else x1 - x0, 0, 0), (0, 0, SG + 0.03), "#8d7a6c", CARD)
    yield p
    p = R(504)
    for y0, y1 in ((17.2, 41.6), (62.6, 80.6)):                                    # the middle of the road
        n = round((y1 - y0) / 4.4)
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.25) / n
            line_on_floor(p, "worn_white", (15, y), (15, y + 2.3), 0.30, 0.012)
    for i in range(7):
        line_on_floor(p, "worn_white", (0.6 + 4.4 * i, 52), (2.9 + 4.4 * i, 52), 0.30, 0.012)
    line_on_floor(p, "worn_white", (15.3, 45.35), (24.7, 45.35), 0.62, 0.012, 4.7)      # stop
    line_on_floor(p, "worn_white", (5.3, 58.65), (14.7, 58.65), 0.62, 0.012, 4.7)
    for y in (43.55, 60.45):                                                           # here one may cross
        for i in range(10):
            x = 5.95 + 2.01 * i
            laid(p, "worn_white", x, y, 0.013, 1.02, 90, 2.1)
    for x, y, s in ((10.0, 26.5, 180), (20.0, 26.5, 0), (10.0, 68.0, 180), (20.0, 66.4, 0)):   # which way
        a = shift(arrow(3.0, 1.3, 0, 0, 0.42, 0.26), 0, 0, 1, 90)
        p.sheet(a, "#d9cdb6", t=0, mat=PAPER).lay(0, 0, 0)
        p.turn(s, "Z").move(x, y, 0.011)
    p.text("LOOK UP", 2.35, "#d9cdb6", 0.0, "SairaStencilOne-Regular", 0, 0, 0, res=1).size(1.0, 1, 1.15).lay(15, 32.6, 0.012)
    line_on_floor(p, "tyres", (0.5, 49.3), (29.5, 48.8), 1.5, 0.010, 7)
    line_on_floor(p, "tyres", (0.5, 54.6), (29.5, 55.2), 1.5, 0.010, 7)
    line_on_floor(p, "tyres", (18.0, 47.0), (18.6, 30.0), 1.5, 0.0105, 7)
    for i, (x, y, w, d, q) in enumerate(((18.6, 20.4, 3.2, 2.2, 14), (8.6, 29.6, 2.2, 2.9, -8), (17.8, 41.2, 2.6, 2.0, 22), (12.4, 55.6, 3.0, 2.2, -12), (20.6, 72.0, 2.4, 3.2, 9), (9.4, 70.4, 2.8, 1.9, -20))):
        mend(p, x, y, w, d, q, ("#6d678c", "#544f70")[i % 2], seed=i)
    for x, y in ((11.6, 23.0), (18.4, 64.2), (8.2, 53.0)):                               # covers
        p.sheet(circle(0.78, 18), IRON, t=0.02, mat=TIN).lay(x, y, 0.022)
        p.sheet(circle(0.66, 18), "#8b90a3", t=0.012, mat=TIN).lay(x, y, 0.034)
        p.printed("stamp_moon", 0, 0, 0.62, 0, 0, "#8b90a3").lay(x, y, 0.04)
    for x, y, a, b, k in ((9.0, 20.6, 2.0, 1.2, 11), (21.6, 22.4, 1.2, 1.9, 12), (12.6, 49.0, 1.7, 0.9, 13), (6.7, 40.4, 0.8, 1.6, 14), (22.4, 66.0, 1.1, 2.0, 15), (13.2, 74.6, 1.8, 0.9, 16)):
        puddle(p, x, y, a, b, k)
    for x, y, a, b, k in ((3.6, 26.0, 0.6, 1.1, 21), (26.6, 28.4, 0.6, 1.3, 22)):
        puddle(p, x, y, a, b, k, SG + 0.012)
    r = random.Random(31)
    loose_letters(p, [(r.uniform(5.6, 24.4), r.uniform(17, 45)) for _ in range(16)] + [(r.uniform(5.6, 24.4), r.uniform(59, 81)) for _ in range(20)], 0.02, 32)
    loose_letters(p, [(r.uniform(0.6, 4.2), r.uniform(18, 45)) for _ in range(6)] + [(r.uniform(25.8, 29.6), r.uniform(18, 45)) for _ in range(6)] + [(r.uniform(0.6, 4.2), r.uniform(60, 80)) for _ in range(5)], SG + 0.02, 33)
    yield p


# --- lamps, crates and the like --------------------------------------------------------------------------------------------------------------
def street_lamps():
    """Drinking straws, bent at the neck like all of them, a tin shade at the end."""
    for id, sx, cols in (("a", 1, (CORAL, CREAM)), ("b", -1, ("#3f8fd0", CREAM)), ("c", 1, ("#3aa88a", CREAM)), ("d", -1, (CORAL, CREAM))):
        x, y, _ = plan.P.solids["street.lamp_" + id]["at"]
        p = R(511 + ord(id))
        lathe(p, [(0.46, 0), (0.46, 0.14), (0.34, 0.26), (0.30, 0.60), (0.24, 0.64)], 14, IRON, TIN)
        straw(p, (0, 0, 0.6), (0, 0, 7.35), 0.215, cols, 8, 0.30)
        rows = []                                                                      # the neck that bends
        for i in range(11):
            a = math.pi / 2 * i / 10
            rows.append((sx * 0.75 * (1 - math.cos(a)), 0, 7.35 + 0.75 * math.sin(a)))
        worm(p, rows, [0.27 if i % 2 else 0.205 for i in range(11)], cols[1], PLASTIC, 8, caps=False)
        straw(p, rows[-1], (sx * 2.35, 0, 8.10), 0.215, cols, 8, 0.30)
        p.stick((sx * 2.33, 0, 8.10), (sx * 2.45, 0, 8.10), 0.25, SOOT, 8, PLASTIC)
        cord(p, (sx * 2.05, 0, 7.95), (sx * 2.05, 0, 7.45), 0, 0.03)
        shade_lamp(p, sx * 2.05, 0, 7.40, 0.62, "#2f5f78", "#ffd9a0", 6.2, 0.30)
        for z, name in ((3.3, "fragile"),):
            wrapped(p, name, 0, 0, z, 0.22, 0.36, 90 if sx < 0 else -90, w=0.95, on=CREAM, n=5, out=0.02)
        yield whole(p).move(x, y, 0)
        LIGHTS.append(spot(x + sx * 2.05, y, 6.95, x + sx * 2.05, y, 0, "#ffc78a", 800, 100, 0.8, 0.3))


def street_crates():
    p = R(521)
    slats(p, "street.crate_a", "#d0a064", (("s", "c_echo", 0.0, 0.15, 1.6, 2), ("w", "c_echo", 0.05, 0.1, 1.5, -3), ("n", "c_echo", 0, 0.1, 1.5), ("e", "c_echo", 0, 0.45, 1.2, 4)), 4)
    crate(p, "street.crate_c", TEAL, (("s", "c_tuesday", 0, 0.05, 0.66, -2), ("n", "fragile", 0, 0, 0.36), ("e", "address", 0, 0, 0.7)), tape="#e8d2a0")
    yield p
    p = R(522)
    crate(p, "street.crate_b", KRAFT, (("s", "c_long", -0.30, 0.12, 0.95), ("s", "this_way_up", 0.72, -0.1, 0.9, 90), ("n", "c_long", 0.30, 0.1, 0.95), ("w", "fragile", 0, 0.1, 0.5, 3), ("e", "address", 0, 0, 0.9, -2)))
    x0, x1, y0, y1, z0, z1 = solid("street.crate_b")
    for x in (x0 + 0.8, x1 - 0.8):                                                    # string, or the story gets away
        for q, yw in ((y0, 180), (y1, 0)):
            p.sheet(rect(0.07, z1 - z0, 0, 0), CREAM, t=0.03, mat=KNIT).face(yw, x, q - 0.03 if yw == 180 else q + 0.03, 0)
        p.sheet(rect(0.07, y1 - y0 + 0.06, 0, y0 - 0.03), CREAM, t=0.03, mat=KNIT).lay(x, 0, z1 + 0.03)
    yield p
    p = R(523)                                                                         # by the noodle bar: what they need for one day
    x0, x1, y0, y1, z0, z1 = solid("street.stack_w")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    parcel(p, cx, cy, z0, x1 - x0, y1 - y0, 1.45, "#c9a05a", labels=(("s", "c_noodle", 0, 0.05, 0.85, -2), ("e", "c_noodle", 0.05, 0.0, 0.9, 2), ("n", "fragile", 0, 0, 0.5)))
    parcel(p, cx - 0.1, cy + 0.05, z0 + 1.46, 2.2, 2.05, 1.16, "#b98a4a", 4, labels=(("s", "this_way_up", -0.2, 0, 0.8, 180), ("e", "c_noodle", 0, 0, 0.75, -3), ("n", "address", 0, 0, 0.7)))
    m = p.mark()                                                                        # its end sticks out
    worm(p, [(cx + 1.0, cy - 0.7, z0 + 1.9), (cx + 1.35, cy - 0.8, z0 + 1.75), (cx + 1.42, cy - 0.85, z0 + 1.3), (cx + 1.40, cy - 0.7, z0 + 0.6), (cx + 1.5, cy - 0.9, z0 + 0.08), (cx + 1.9, cy - 1.2, z0 + 0.07), (cx + 2.2, cy - 0.7, z0 + 0.07)], [0.07] * 7, "#f3deaa", KNIT, 6)
    p.group(m)
    yield p
    p = R(524)                                                                          # by the grinder: left-handed ones
    x0, x1, y0, y1, z0, z1 = solid("street.stack_e")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    parcel(p, cx, cy, z0, x1 - x0, y1 - y0, 1.62, "#b56a4c", tape="#e8d2a0", labels=(("w", "c_left", 0, 0.05, 0.95, 2), ("s", "c_left", 0, 0, 0.95, -2), ("n", "fragile", 0, 0, 0.55)))
    parcel(p, cx + 0.1, cy - 0.1, z0 + 1.63, 2.35, 2.0, 1.2, SAND, -5, labels=(("w", "fragile", 0, 0.1, 0.5, -3), ("s", "this_way_up", 0, 0, 0.85), ("n", "address", 0, 0, 0.7)))
    pair_of_scissors(p, 0, 0, 1.7, 0, 12, deg=24).face(90, x0 + 0.02 - 0.14, cy - 0.55, z0 + 1.85)      # one pair went through the side
    yield p
    p = R(525)
    slats(p, "street.crate_d", "#c98f5a", (("s", "c_thunder", 0.0, 0.15, 1.7, 2), ("e", "c_thunder", 0, 0.1, 1.6, -3), ("w", "c_thunder", 0, 0.1, 1.6, 2), ("n", "c_thunder", 0, 0.1, 1.6)))
    yield p
    p = R(526)
    crate(p, "street.crate_e", "#c79a58", (("s", "c_piano", -0.05, 0.05, 1.25, -2), ("w", "c_piano", 0, 0.1, 1.2, 2), ("e", "this_way_up", 0, 0, 1.5, 180), ("n", "c_piano", 0, 0, 1.2)))
    crate(p, "street.crate_f", "#b58a50", (("s", "c_not", 0, 0, 0.72, 3), ("n", "c_not", 0, 0, 0.72, -2), ("w", "c_not", 0, 0, 0.7)))
    x0, x1, y0, y1, z0, z1 = solid("street.crate_e")
    for i in range(6):                                                                    # seven keys have worked themselves out
        p.box(0.19, 0.5, 0.07, "#f4eee0", mat=PLASTIC, bottom=True).move(x0 + 0.62 + 0.21 * i, y0 - 0.20, 1.02)
        if i % 3 != 2:
            p.box(0.11, 0.32, 0.09, INK, mat=PLASTIC, bottom=True).move(x0 + 0.72 + 0.21 * i, y0 - 0.10, 1.07)
    p.panel(1.42, 0.24, PAPER, "#1c1626", x0 + 1.14, y0 - 0.012, 0.98)
    yield p


def street_van():
    """Parked for good. Somebody has made a bed in the back of it, and left the light on."""
    x0, x1, y0, y1, _, top = solid("street.van")
    w, L = x1 - x0 - 0.16, y1 - y0 - 0.85
    hw = w / 2
    cy = y1 - L / 2
    a, b = -L / 2 + 2.55, L / 2
    c, c2 = "#7fc4b0", "#f0e2c0"
    z0, z1 = 1.12, top - 0.15
    p = R(531)
    under(p, w, -L / 2 + 0.5, L / 2 - 0.1, 0.62, 0.36)
    cab(p, w - 0.1, -L / 2, 2.65, 0.45, 2.05, 3.25, c, c2, -L / 2 + 1.5, CORAL, beams=False, nose=0.2)
    for y in (-L / 2 + 1.5, b - 1.9):
        for s in (-1, 1):
            rubber_wheel(p, s * (hw - 0.28), y, 0.78, 0.78, 0.55, MUST, c2)
    yield whole(p).face(0, (x0 + x1) / 2, cy)
    p = R(532)

    def side(s):
        p.sheet([(s * q, z) for q, z in arched(a, b, 0.9, 2.35, [b - 1.9], 0.92, 0.78)], c, t=0.12, bevel=0.05, mat=PLASTIC)
        wells(p, s, (b - 1.9,), y=0.09)
        lo, hi = min(s * a, s * b), max(s * a, s * b)
        p.sheet(rect(hi - lo, z1 - 2.35, (lo + hi) / 2, 2.35), c2, t=0.12, bevel=0.05, mat=PLASTIC)
        airmail_band(p, lo + 0.1, hi - 0.4, 2.24, 0.24, -0.015)
        p.printed("par_avion", s * (a + 1.75), 3.3, 0.95, -0.02, -2, c2)
        for q in (b - 2.55, b - 1.1):                                                        # windows with curtains
            frame(p, s * q, 2.75, 1.05, 0.95, 0.09, 0.06, STEEL, 0, TIN)
            p.panel(1.05, 0.95, WINDOW, "#ffb45a", s * q, -0.015, 2.75, ((7, 0), (8, 0), (8, 1), (7, 1)))
        p.printed("postmark", s * (b - 0.95), 1.6, 0.62, -0.02, 8, c)
    flanks(p, hw, side)
    k = p.mark()
    p.sheet(rect(w, z1 - 0.95, 0, 0.95), c2, t=0.12, bevel=0.05, mat=PLASTIC)
    p.group(k).face(180, 0, a)
    ext(p, [(a - 0.04, z1 - 0.02), (a - 0.06, z1 + 0.05, c, PLASTIC), (a + 0.12, top, c, PLASTIC), (b - 0.12, top, c, PLASTIC), (b + 0.06, z1 + 0.05, c, PLASTIC), (b + 0.04, z1 - 0.02)], -hw - 0.05, hw + 0.05, c, PLASTIC)
    p._quad((-hw - 0.05, b + 0.04, z1 - 0.02), (w + 0.1, 0, 0), (0, a - b - 0.08, 0), shade(c, 0.5), PLASTIC)
    # the room
    k = p.mark()
    deep = min(4.6, b - a - 0.2)
    recess(p, -hw + 0.1, hw - 0.1, z0, z1 - 0.04, deep, "#e9c98f", "#9c6f44", "#d9b87f")
    for i in range(9):                                                                         # wallpaper
        for j in range(3):
            p.printed("stamp_moon", -hw + 0.55 + 0.46 * i, 2.1 + 0.62 * j, 0.36, deep - 0.02, 0, "#e9c98f")
    q0 = z0
    p.box(3.9, 2.7, 0.34, LOLLY, mat=WOOD).move(0, 2.2, q0 + 0.10)
    ext(p, [(0.90, q0 + 0.42), (0.84, q0 + 0.50, "#f3ead8", KNIT), (0.86, q0 + 0.72, "#f3ead8", KNIT), (0.98, q0 + 0.80, "#f3ead8", KNIT), (3.5, q0 + 0.80)], -1.9, 1.9, "#f3ead8", KNIT)
    cols = ((CREAM, TARTAN), ("#4a63a4", DENIM), ("#d9748a", KNIT), (MUST, KNIT), ("#3aa88a", KNIT), ("#7a4b9a", KNIT))
    for i in range(5):                                                                           # the quilt: every neighbour gave a square
        for j in range(3):
            u, v = -1.30 + 0.66 * i, 0.98 + 0.62 * j
            cc, mm = cols[(i * 2 + j * 3) % 6]
            bump = 0.10 * math.sin(math.pi * (i + 0.5) / 5)
            p.sheet(rect(0.65, 0.61, u, 0), cc, t=0.05, mat=mm, bevel=0.02).lay(0, v, q0 + 0.86 + bump)
        cc, mm = cols[(i * 2 + 1) % 6]
        p.sheet(rect(0.65, 0.55, -1.30 + 0.66 * i, q0 + 0.33), cc, t=0.04, mat=mm, bevel=0.015).move(0, 0.80, 0)
    for u, cc in ((-0.75, "#fbf4e4"), (0.75, "#f0d6dc")):
        p.ball(0.5, cc, 10, 6, KNIT, squash=0.42).size(1.35, 0.75, 1).move(u, 3.05, q0 + 0.98)
    p.box(0.55, 0.6, 0.8, "#b9603f", mat=WOOD).move(1.75, 0.75, q0)                                # bedside: a lamp, a clock
    shade_lamp(p, 1.75, 0.75, q0 + 1.62, 0.26, CORAL, "#ffd9a0", 0, 0)
    p.stick((1.75, 0.75, q0 + 0.8), (1.75, 0.75, q0 + 1.5), 0.03, BRASS, 5, TIN)
    small_clock(p, -1.55, 0.55, q0 + 0.24, 0.2, CORAL, 4)
    for u in (-0.42, -0.12):                                                                          # slippers
        p.ball(0.15, "#7f8fd0", 8, 5, KNIT, squash=0.6).size(0.75, 1.5, 1).move(u, 0.32, q0 + 0.06)
    p.wire([(-1.95, 0.3, z1 - 0.35), (-1.1, 0.25, z1 - 0.62), (0, 0.22, z1 - 0.70), (1.1, 0.25, z1 - 0.62), (1.95, 0.3, z1 - 0.35)], 0.015, SOOT, PLASTIC, k=3)
    for i in range(8):
        u = -1.75 + 0.5 * i
        glim(p, u, 0.22, z1 - 0.42 - 0.30 * (1 - (u / 1.95) ** 2), 0.055, (AMBER, "#ff8fa8", "#8fe8ff")[i % 3], 5)
    for s in (-1, 1):                                                                                  # curtains tied back
        p.sheet([(s * (hw - 0.12), z1 - 0.06), (s * (hw - 0.95), z1 - 0.06), (s * (hw - 0.32), z0 + 1.0), (s * (hw - 0.42), z0), (s * (hw - 0.12), z0)][::s], "#a8486a", t=0.02, mat=KNIT, back=True).move(0, 0.12, 0)
    p.group(k).face(0, 0, b)
    yield whole(p).face(0, (x0 + x1) / 2, cy)
    p = R(533)                                                                                          # the tailgate is the doorstep
    k = p.mark()
    p.sheet(rect(w - 0.2, 0.84, 0, -0.84), c, t=0.09, mat=PLASTIC, bevel=0.03, back=True).lay(0, 0, z0 - 0.02)
    p.printed("mat", 0, -0.42, 0.62, 0, 0, c).lay(0, 0, z0 - 0.005)
    for s in (-1, 1):
        p.chain((s * (hw - 0.16), -0.78, z0), (s * (hw - 0.05), 0.0, z0 + 1.0), 0.045, STEEL)
    p.box(1.5, 0.5, 0.5, LOLLY, mat=WOOD).move(-0.6, -0.55, 0)
    p.sheet(rect(w + 0.05, 0.5, 0, 0), "#e2a53c", t=0.05, mat=KNIT, back=True).turn(-62, "X").move(0, -0.02, z1 + 0.05)                      # a bit of awning
    tail(p, w, 0, 0.94)
    p.group(k).face(0, 0, b + 0.02)
    yield whole(p).face(0, (x0 + x1) / 2, cy)
    LIGHTS.append(spot((x0 + x1) / 2, y0 + 2.0, 3.7, (x0 + x1) / 2, y0 - 2.6, 0, "#ffb45a", 170, 118, 0.7, 0.3))


def street_shelter():
    """The bus shelter: tin, cellophane, a timetable that promises nothing."""
    x0, x1, y0, y1, z0, z1 = solid("street.shelter_roof")
    p = R(541)
    p.sheet(rect(y1 - y0, x1 - x0, 0, -(x1 - x0) / 2), "#3f8f92", t=0.12, mat=TIN, bevel=0.04).lay((x0 + x1) / 2, (y0 + y1) / 2, z1, 90)
    p._quad((x0 - 0.01, y1 + 0.01, z0 + 0.012), (x1 - x0 + 0.02, 0, 0), (0, y0 - y1 - 0.02, 0), "#cfc6ae", PLASTIC)
    for yw, a, at_ in ((90, y1 - y0, (x0, (y0 + y1) / 2)), (-90, y1 - y0, (x1, (y0 + y1) / 2)), (180, x1 - x0, ((x0 + x1) / 2, y0)), (0, x1 - x0, ((x0 + x1) / 2, y1))):
        k = p.mark()
        p.sheet(rect(a, z1 - z0, 0, 0), "#2a2440", t=0.06, mat=TIN, bevel=0.02)
        if yw == 90:                                                                       # a line of light bulbs that talk
            p.panel(4.9, 0.36, LED, "#ffb02a", 0, -0.02, 0.02, tuple((u, v) for u, v in ((DECALS["led_bus"][0], DECALS["led_bus"][1]), (DECALS["led_bus"][2], DECALS["led_bus"][1]), (DECALS["led_bus"][2], DECALS["led_bus"][3]), (DECALS["led_bus"][0], DECALS["led_bus"][3]))))
        elif yw == 180:
            p.printed("hazard", 0, 0.2, 0.2, -0.02, 0, "#2a2440", w=a - 0.3)
        p.group(k).face(yw, *at_, z0)
    for x, y in ((x0 + 0.25, y0 + 0.4), (x0 + 0.25, y1 - 0.45), (29.05, y0 + 0.4), (29.05, y1 - 0.45)):
        straw(p, (x, y, SG), (x, y, z0 + 0.05), 0.075, ("#3f8fd0", CREAM), 6, 0.6)
        p.tube(0.14, 0.08, IRON, 8, mat=TIN).move(x, y, SG)
    x = 28.92                                                                                # its walls: cellophane in a frame
    for a, b in ((65.0, 67.33), (67.33, 69.66), (69.66, 72.0)):
        k = p.mark()
        frame(p, 0, 0.35, b - a - 0.12, 3.15, 0.06, 0.06, STEEL, 0, TIN)
        p.printed("glass", 0, 1.92, 3.15, -0.02, 0, "#ffffff", w=b - a - 0.12)
        p.group(k).face(90, x, (a + b) / 2, SG)
        k = p.mark()
        frame(p, 0, 0.35, b - a - 0.12, 3.15, 0.06, 0.02, STEEL, 0, TIN)
        p.group(k).face(-90, x + 0.02, (a + b) / 2, SG)
    k = p.mark()
    frame(p, 0, 0.35, 2.25, 3.15, 0.06, 0.06, STEEL, 0, TIN)
    p.printed("glass", 0, 1.92, 3.15, -0.02, 0, "#ffffff", w=2.25)
    p.printed("timetable", 0.0, 2.2, 1.45, -0.05, 0, CREAM)
    p.group(k).face(180, 27.7, 71.62, SG)
    p.printed("bank_poster", 0, 2.1, 2.1, 0, 1, CREAM).face(90, x - 0.10, 66.2, SG)
    p.printed("poster_pair", 0, 2.2, 1.9, 0, -2, CREAM).face(90, x - 0.10, 70.9, SG)
    for zz in (0.95, 1.15):                                                                     # something to lean on while one waits
        p.box(5.0, 0.16, 0.12, LOLLY, mat=WOOD, bottom=True).turn(90, "Z").move(x - 0.12, 68.5, SG + zz)
    tube(p, [(27.6, 65.4, z0 - 0.10), (27.6, 71.4, z0 - 0.10)], "#e8f6ff", 0.045, 6, clip=2.2)
    LIGHTS.append(lamp(27.4, 67.0, 3.5, "#d8f0ff", 60))
    LIGHTS.append(lamp(27.4, 70.2, 3.5, "#d8f0ff", 60))
    k = p.mark()                                                                                  # the stop itself, on the roof
    p.sheet(circle(0.62, 18, 0, 0), MUST, t=0.08, mat=TIN, bevel=0.02, back=True)
    p.digits(41, 0, 0, 0.62, -0.02, MUST)
    p.group(k).face(180, x0 + 0.5, y0 + 0.5, z1 + 1.0)
    p.stick((x0 + 0.5, y0 + 0.56, z1), (x0 + 0.5, y0 + 0.56, z1 + 0.6), 0.045, STEEL, 6, TIN)
    parcel(p, 28.1, 70.0, z1 + 0.01, 0.9, 1.2, 0.5, ROSE, 14, labels=(("w", "fragile", 0, 0, 0.24),))                 # thrown up here by somebody
    yield p


def street_cart():
    """It tipped over, and nobody has picked up the oranges. One wheel still turns."""
    x0, x1, y0, y1, _, z1 = solid("street.cart")
    p = R(551)
    cx = (x0 + x1) / 2
    # the tray stands on its edge: its floor looks south
    for i in range(5):
        p.sheet(rect(x1 - x0 - 0.2, 0.36, 0, 0.04 + 0.38 * i), shade(LOLLY, p.rng.uniform(0.84, 1.08)), t=0.10, mat=WOOD, bevel=0.02, back=True).move(cx, y0 + 1.0, 0)
    for s in (-1, 1):
        p.sheet(rect(1.15, 1.9, 0, 0.02), CORAL, t=0.09, mat=WOOD, bevel=0.02, back=True).face(90 if s < 0 else -90, cx + s * ((x1 - x0) / 2 - 0.12), y0 + 0.62, 0)
    p.sheet(rect(x1 - x0 - 0.2, 1.05, 0, 0), CORAL, t=0.09, mat=WOOD, bevel=0.02, back=True).lay(cx, y0 + 0.05, 0.13)
    p.sheet(rect(x1 - x0 - 0.2, 1.05, 0, 0), shade(CORAL, 1.05), t=0.09, mat=WOOD, bevel=0.02, back=True).lay(cx, y0 + 0.05, z1 - 0.06)
    for s in (-1, 1):                                                                       # underneath: axle and shafts
        bar(p, (cx + s * 1.1, y0 + 1.1, 0.15), (cx + s * 1.1, y1 - 0.1, 1.3), 0.07, shade(LOLLY, 0.7))
        bar(p, (cx + s * 0.6, y0 + 1.2, 1.1), (cx + s * 2.0 + (0.1 if s > 0 else -0.1), y1 - 0.3, 0.10), 0.06, shade(LOLLY, 0.8))
    p.stick((cx - 1.3, y0 + 1.5, 1.1), (cx + 1.3, y0 + 1.5, 1.1), 0.06, IRON, 6, TIN)
    k = p.mark()
    cart_ring(p)
    p.group(k).turn(90, "Z").turn(20, "Y").move(cx - 1.25, y0 + 1.55, 0.98)
    # stripes of its awning, let go
    for i in range(6):
        p.poly([(cx - 1.8 + 0.6 * i, y0 - 0.55, 0.03), (cx - 1.22 + 0.6 * i, y0 - 0.50, 0.03), (cx - 1.22 + 0.6 * i, y0 + 0.1, 0.42), (cx - 1.8 + 0.6 * i, y0 + 0.1, 0.42)], (CREAM, CORAL)[i % 2], KNIT, both=True)
    r = random.Random(17)
    for i in range(26):                                                                      # oranges, limes, one blue one
        a = r.uniform(-2.7, 0.2)
        q = r.uniform(0.3, 2.7)
        q_ = 0.17 + 0.03 * (i % 3)
        p.ball(q_, ("#ee8a2c", "#f0a030", "#ee8a2c", "#8fc04a", "#ee8a2c", "#f0a030")[i % 6] if i != 11 else "#3f7fd0", 10, 6, PLASTIC).move(cx + 0.4 + math.cos(a) * q * 1.1, y0 - 0.2 + math.sin(a) * q * 0.75, q_ * 0.95)
    parcel(p, cx + 1.0, y0 + 0.5, 0.14, 0.9, 0.7, 0.5, SAND, 20, labels=(("s", "fragile", 0, 0, 0.22),))
    yield p


def cart_ring(p, r=0.92):
    """A wheel with spokes, seen from the front."""
    p.sheet(circle(r, 20), "#3f8f92", t=0.12, mat=WOOD, bevel=0.03, holes=[circle(r - 0.17, 20)], back=False).move(0, -0.06, 0)
    p.sheet(circle(r, 20), "#3f8f92", t=0.0, mat=WOOD, holes=[circle(r - 0.17, 20)]).turn(180, "Z").move(0, 0.06, 0)
    p.wire(circle(r + 0.02, 20), 0.045, IRON, TIN, closed=True, k=4)
    for i in range(8):
        a = math.tau * i / 8
        p.stick((0, 0, 0), (math.cos(a) * (r - 0.12), 0, math.sin(a) * (r - 0.12)), 0.045, "#e8c068", 4, WOOD)
    lathe(p, [(0, -0.14), (0.13, -0.13), (0.16, -0.05), (0.16, 0.05), (0.13, 0.13), (0, 0.14)], 10, CORAL, PLASTIC).turn(90, "X")
    return p


def cart_wheel():
    """Origin: its hub, looks at us, turns about y."""
    return cart_ring(R(552))


def street_small():
    """Hydrants, tubs with trees, wires, flags: what a street collects."""
    p = R(561)
    for x, y, c in ((3.75, 43.6, "#f4efe4"), (26.15, 60.1, "#f4efe4")):                       # glue bottles that serve as hydrants
        lathe(p, [(0.34, 0, IRON, TIN), (0.34, 0.08, c, PLASTIC), (0.30, 0.10, c, PLASTIC), (0.31, 0.72, c, PLASTIC), (0.22, 0.90, c, PLASTIC), (0.13, 0.94, CORAL, PLASTIC), (0.16, 0.98, CORAL, PLASTIC), (0.13, 1.16, CORAL, PLASTIC), (0.05, 1.34, CORAL, PLASTIC), (0, 1.35)], 14, c, PLASTIC, crease=35).move(x, y, SG)
        wrapped(p, "tape_label", x, y, SG + 0.42, 0.30, 0.46, 0 if x < 15 else 180, w=0.46, on=c, n=4, out=0.015)
        for s in (-1, 1):
            p.stick((x, y, SG + 0.62), (x, y + s * 0.42, SG + 0.62), 0.075, CORAL, 8, PLASTIC)
            p.stick((x, y + s * 0.40, SG + 0.62), (x, y + s * 0.47, SG + 0.62), 0.10, IRON, 8, TIN)
    yield p
    for i, (x, y, k) in enumerate(((3.5, 17.3, 1.0), (26.5, 74.4, 0.92))):                      # trees in tubs: felt on a broomstick
        p = R(562 + i)
        lathe(p, [(0.50, 0), (0.62, 0.72), (0.70, 0.74), (0.70, 0.86), (0.60, 0.86, "#4a3324", CORK), (0, 0.80, "#4a3324", CORK)], 12, ("#c9604a", "#4a63a8")[i], PLASTIC)
        p.stick((0, 0, 0.7), (0.05, 0, 3.3), 0.09, "#9c6a3c", 7, WOOD)
        for u, v, z, q, t in ((0, 0, 3.4, 0.98, 1.0), (0.62, 0.1, 2.95, 0.62, 0.86), (-0.6, -0.12, 3.05, 0.66, 0.92), (0.1, 0.55, 2.9, 0.6, 0.8), (0.05, -0.6, 3.0, 0.6, 1.08), (0.15, 0.0, 4.15, 0.62, 1.12)):
            p.ball(q, shade(("#2f8f6a", "#3f9f5a")[i], t), 10, 7, KNIT, squash=0.92, scale=0.7).move(u, v, z + 0.6)
            crumple(p, lambda c: c + Vector((math.sin(c.x * 9 + c.z * 7), math.cos(c.y * 8), math.sin(c.z * 8 + c.y * 5))) * 0.05)
        glim(p, 0.62, -0.55, 3.9, 0.06, "#ffd48a", 5)
        glim(p, -0.75, -0.45, 3.95, 0.06, "#ff8fa8", 5)
        glim(p, 0.1, -0.85, 4.2, 0.06, "#8fe8ff", 5)
        yield whole(p).size(k).move(x, y, SG)
    p = R(565)                                                                                    # over the street
    festoon(p, (0.3, 21.0, 14.6), (28.8, 20.2, 12.2), 3.0, ("#ffcf7a",), 26, 0.12, glow=5)
    festoon(p, (0.4, 44.6, 13.4), (29.6, 41.4, 9.6), 2.4, (CORAL, "#ffd48a", CYAN, "#ff8fc0"), 24, 0.12, glow=5)
    yield p
    p = R(566)
    for a, b, s in (((0.3, 62.0, 9.4), (29.4, 59.4, 12.0), 2.6),):
        A, B = Vector(a), Vector(b)
        cord(p, a, b, s, 0.03, SOOT, 14)
        n = 26
        for i in range(n):
            t = (i + 0.5) / n
            q = A.lerp(B, t) - Vector((0, 0, s * 4 * t * (1 - t)))
            c = (CORAL, MUST, "#3f8fd0", CREAM, "#3aa88a", ROSE)[i % 6]
            for g in (0, 180):
                p.sheet([(-0.34, 0), (0.34, 0), (0.0, -0.85)][::-1], c, t=0, mat=DENIM).turn(g, "Z").turn(6 * math.sin(i * 2.1), "X").move(q.x, q.y, q.z)
    for a, b, s in (((0.2, 33.0, 12.6), (24.4, 43.6, 7.9), 1.6), ((29.6, 34.0, 11.0), (5.6, 31.2, 7.9), 1.8)):
        cord(p, a, b, s, 0.035, SOOT, 12)
    yield p


# --- the crane ----------------------------------------------------------------------------------------------------------------------------------
ROPE = (15.0, 37.0, 18.5)                                                                       # where the rope leaves the arm; eight metres of it


def street_crane():
    """A crane of lolly sticks on the bank's roof. Its driver has gone home and left the crate where it was."""
    bx, by, bz = 31.0, 25.9, 14.0
    reach = math.hypot(ROPE[0] - bx, ROPE[1] - by)
    turn = math.degrees(math.atan2(ROPE[1] - by, ROPE[0] - bx))
    mz, aw = 4.4, 0.62
    p = R(571)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bar(p, (sx * 0.62, sy * 0.62, 0), (sx * 0.62, sy * 0.62, mz), 0.11)
    for i in range(3):
        z0, z1 = mz * i / 3, mz * (i + 1) / 3
        for s in (-1, 1):
            q = 1 if i % 2 else -1
            bar(p, (-0.62 * q, s * 0.62, z0), (0.62 * q, s * 0.62, z1), 0.06, shade(LOLLY, 0.85))
            bar(p, (s * 0.62, -0.62 * q, z0), (s * 0.62, 0.62 * q, z1), 0.06, shade(LOLLY, 0.85))
        for a, b in (((-0.62, -0.62), (0.62, -0.62)), ((0.62, -0.62), (0.62, 0.62)), ((0.62, 0.62), (-0.62, 0.62)), ((-0.62, 0.62), (-0.62, -0.62))):
            bar(p, (*a, z1), (*b, z1), 0.07, shade(LOLLY, 0.9))
    lathe(p, [(0.95, mz), (1.05, mz + 0.08), (1.05, mz + 0.30), (0.95, mz + 0.38), (0, mz + 0.38)], 14, IRON, TIN)
    yield whole(p).turn(turn, "Z").move(bx, by, bz)
    p = R(572)
    z0 = mz + 0.42                                                                                 # the lower chords: 18.8 above the street
    n = 11
    end = reach + 1.0
    top = lambda x: z0 + 1.55 - 0.95 * max(0.0, x) / end
    for s in (-1, 1):
        bar(p, (-5.4, s * aw, z0), (end, s * aw * 0.62, z0), 0.095)
    bar(p, (-5.4, 0, z0 + 1.1), (0, 0, z0 + 1.55), 0.085)
    bar(p, (0, 0, z0 + 1.55), (end, 0, top(end)), 0.085)
    for i in range(n):
        x0, x1 = end * i / n, end * (i + 1) / n
        for s in (-1, 1):
            k = aw * (1 - 0.38 * x0 / end), aw * (1 - 0.38 * (x0 + x1) / 2 / end), aw * (1 - 0.38 * x1 / end)
            bar(p, (x0, s * k[0], z0), ((x0 + x1) / 2, 0, top((x0 + x1) / 2)), 0.05, shade(LOLLY, 0.86))
            bar(p, ((x0 + x1) / 2, 0, top((x0 + x1) / 2)), (x1, s * k[2], z0), 0.05, shade(LOLLY, 0.86))
        bar(p, (x0, -k[0], z0), (x0, k[0], z0), 0.05, shade(LOLLY, 0.75))
    for i in range(3):
        x0, x1 = -5.4 + 1.8 * i, -3.6 + 1.8 * i
        for s in (-1, 1):
            bar(p, (x0, s * aw, z0), (x1, 0, z0 + 1.1 + 0.15 * (i + 1)), 0.05, shade(LOLLY, 0.86))
    yield whole(p).turn(turn, "Z").move(bx, by, bz)
    p = R(573)
    bar(p, (0, -0.3, z0), (0, 0, z0 + 4.2), 0.09)
    bar(p, (0, 0.3, z0), (0, 0, z0 + 4.2), 0.09)
    for x, z in ((end * 0.52, top(end * 0.52)), (end * 0.94, top(end * 0.94)), (-5.2, z0 + 1.1)):
        cord(p, (0, 0, z0 + 4.15), (x, 0, z), 0, 0.03, SOOT)
    glim(p, 0, 0, z0 + 4.4, 0.13, REDN, 8)
    glim(p, end + 0.1, 0, top(end) + 0.15, 0.10, REDN, 8)
    roll_of_tape(p, 0, 0, 0, 0.82, 0.95, "#d9a24c", label=False, n=16)
    p.turn(90, "Z").move(-4.7, 0, z0 - 0.55)
    roll_of_tape(p, 0, 0, 0, 0.72, 0.95, "#9cc4c2", label=False, n=16)
    p.turn(90, "Z").move(-3.3, 0, z0 - 0.50)
    k = p.mark()                                                                                    # a cabin: half a biscuit tin
    p.sheet(rrect(1.7, 1.6, 0.2, 0, 0, n=2), CORAL, t=1.3, mat=TIN, bevel=0.06, back=True)
    p.panel(1.25, 0.75, WINDOW, "#ffc070", 0, -0.02, 0.62, ((3, 0), (4, 0), (4, 1), (3, 1)))
    p.group(k).turn(90, "Z").move(1.95, -0.65 - 0.7, z0 - 1.55)
    k = p.mark()
    p.panel(0.8, 0.7, WINDOW, "#ffc070", 0, -0.02, 0.62, ((9, 0), (10, 0), (10, 1), (9, 1)))
    p.group(k).turn(-90, "Z").move(0.64, -1.35, z0 - 1.55)
    k = p.mark()
    p.panel(0.8, 0.7, WINDOW, "#ffc070", 0, -0.02, 0.62, ((9, 0), (10, 0), (10, 1), (9, 1)))
    p.group(k).move(1.3, -2.22, z0 - 1.55)
    # the pulley
    q = p.mark()
    lathe(p, [(0, -0.26), (0.40, -0.26, "#c98d4a", WOOD), (0.40, -0.18, CORAL, KNIT), (0.24, -0.16, CORAL, KNIT), (0.24, 0.16, "#c98d4a", WOOD), (0.40, 0.18, "#c98d4a", WOOD), (0.40, 0.26, "#c98d4a", WOOD), (0, 0.26)], 14, "#c98d4a", WOOD).turn(90, "X").move(reach + 0.24, 0, ROPE[2] - bz + 0.14)
    for s in (-1, 1):
        bar(p, (reach + 0.24, s * 0.32, ROPE[2] - bz + 0.14), (reach + 0.1, s * 0.36, z0 + 0.02), 0.05, IRON, TIN)
    p.group(q)
    cord(p, (reach + 0.24, 0, ROPE[2] - bz + 0.38), (1.0, 0, z0 + 0.35), 0, 0.035, CREAM, mat=KNIT)
    yield whole(p).turn(turn, "Z").move(bx, by, bz)


def crane_rope():
    """One metre of rope. Origin: its upper end."""
    p = R(581)
    n = 8
    for s in (0, math.pi):
        p.wire([(math.cos(s + math.tau * i / n * 1.0) * 0.032, math.sin(s + math.tau * i / n * 1.0) * 0.032, -i / n) for i in range(n + 1)], 0.042, ("#e3cfa4", "#cdb482")[s > 1], KNIT, k=5)
    return p


def crane_crate():
    """What hangs over the street: 2.6 m on every side, and it says so itself: FRAGILE. Origin: the middle of its lid."""
    p = R(582)
    a = 2.6
    m = p.mark()
    p.box(a - 0.2, a - 0.2, a - 0.12, "#3a2c3c", mat=PAPER, bottom=True).move(0, 0, 0.06)
    for i, yw in enumerate((180, -90, 0, 90)):
        k = p.mark()
        for j in range(5):
            h = a / 5
            p.sheet(rect(a - 0.02, h - 0.05, 0, h * j + 0.025), shade("#cf9d5e", p.rng.uniform(0.86, 1.1)), t=0.09, mat=WOOD, bevel=0.02).move(0, 0.05, 0)
        for s in (-1, 1):
            p.sheet(rect(0.26, a - 0.02, s * (a / 2 - 0.15), 0.01), "#b27f45", t=0.06, mat=WOOD, bevel=0.015, turned=True)
            studs(p, [(s * (a / 2 - 0.15), a * (j + 0.5) / 5) for j in range(5)], 0.045, IRON)
        p.sheet(rect(a - 0.55, 0.26, 0, a - 0.30), "#b27f45", t=0.05, mat=WOOD, bevel=0.015)
        p.sheet(rect(a - 0.55, 0.26, 0, 0.04), "#b27f45", t=0.05, mat=WOOD, bevel=0.015)
        board(p, "fragile" if i % 2 == 0 else "c_piano", 0, 1.36, 2.0 if i % 2 == 0 else 1.7, 0.0, "#f3e6cc", 0.03, (-4, 3, 2, -3)[i], 0.03)
        p.group(k).face(yw, *((0, -a / 2), (a / 2, 0), (0, a / 2), (-a / 2, 0))[i])
    for i in range(6):
        p.sheet(rect(a / 6 - 0.04, a, -a / 2 + a * (i + 0.5) / 6, -a / 2), shade("#cf9d5e", p.rng.uniform(0.9, 1.1)), t=0.07, mat=WOOD, bevel=0.015, turned=True).lay(0, 0, a)
    for yw in (0, 90):                                                                                 # rope all round it
        k = p.mark()
        p.wire([(0, -a / 2 - 0.09, -0.03), (0, a / 2 + 0.09, -0.03), (0, a / 2 + 0.09, a + 0.04), (0, 0.10, a + 0.06), (0, -0.10, a + 0.06), (0, -a / 2 - 0.09, a + 0.04)], 0.05, "#e3cfa4", KNIT, closed=True, k=5)
        p.group(k).turn(yw, "Z")
    p.ball(0.17, "#cdb482", 8, 5, KNIT).move(0, 0, a + 0.06)
    p.group(m).move(0, 0, -a)
    return p


# --- the robot -------------------------------------------------------------------------------------------------------------------------------------
def street_podium():
    x, y = mark_at("street.robot")[:2]
    p = R(591)
    for r_, h, z_, c in ((1.05, 0.20, 0.0, "#e2a53c"), (0.86, 0.20, 0.20, "#f0dcb4")):
        lathe(p, [(r_ - 0.02, 0), (r_, 0.02), (r_, h - 0.03), (r_ - 0.03, h), (0, h)], 20, c, PLASTIC, stripes=(c, c, SOOT, SOOT) if c == "#e2a53c" else None).move(x, y, z_)
    for i in range(10):
        a = math.tau * i / 10
        glim(p, x + math.cos(a) * 0.96, y + math.sin(a) * 0.96, 0.245, 0.05, "#ffc85a", 5, phase=2 + (i % 4) / 4)
    yield p


def robot_body():
    """It directs the traffic, and it takes this very seriously. Origin: between its boots."""
    p = R(601)
    for s in (-1, 1):                                                                                    # boots from tins, legs from springs
        lathe(p, [(0.25, 0), (0.26, 0.05), (0.24, 0.30), (0.20, 0.34), (0, 0.34)], 12, "#c9503f", TIN).size(1, 1.35, 1).move(s * 0.30, -0.07, 0)
        p.wire([(s * 0.30 + math.cos(t) * 0.13, math.sin(t) * 0.13, 0.33 + 0.62 * k / 24) for k, t in ((k, math.tau * 4 * k / 24) for k in range(25))], 0.028, STEEL, TIN, k=4)
    k = p.mark()
    p.sheet(rrect(1.22, 1.35, 0.16, 0, 0.93, n=3), "#33489a", t=0.82, mat=TIN, bevel=0.07, back=True).move(0, -0.41, 0)
    p.tape((-0.52, 1.02), (0.52, 2.12), 0.24, "#f0b429", y=-0.425, mat=PLASTIC)
    p.sheet(rect(1.27, 0.17, 0, 1.12), "#f0dcb4", t=0.04, mat=DENIM).move(0, -0.45, 0)
    p.sheet(rrect(0.26, 0.24, 0.04, 0, 1.085, n=1), BRASS, t=0.05, mat=TIN, bevel=0.015).move(0, -0.49, 0)
    for z, c in ((2.04, "#ff4030"), (1.80, "#ffb52e"), (1.56, "#4dff9a")):                                 # a small traffic lamp instead of a heart
        p.sheet(circle(0.135, 12, 0.36, z), SOOT, t=0.05, mat=PLASTIC).move(0, -0.46, 0)
        p.sheet(circle(0.10, 12, 0.36, z), c if c != "#ff4030" else "#6a1c1c", t=0, mat=NEON if c != "#ff4030" else PLASTIC).move(0, -0.468, 0)
        if c != "#ff4030":
            p.halo(0.36, z, 0.42, c, -0.5, power=0.7, phase=STEADY)
    for z in (1.42, 1.68, 1.94):
        cap_(p, -0.36, z, 0.055, BRASS, -0.415, 8)
    p.group(k)
    for s in (-1, 1):                                                                                       # shoulders; its left hand rests on its belt
        p.ball(0.20, "#f0b429", 9, 6, PLASTIC).move(s * 0.70, 0, 2.08)
        for i in range(4):
            p.stick((s * (0.64 + 0.05 * i), -0.16, 2.24), (s * (0.64 + 0.05 * i), -0.30, 2.16), 0.012, BRASS, 3, TIN)
    worm(p, [(0.78, 0, 2.02), (1.12, 0.02, 1.74), (1.10, -0.18, 1.40), (0.78, -0.42, 1.28)], [0.095] * 4, "#c8ccd8", PLASTIC, 7)
    p.ball(0.15, "#fbf6ea", 8, 6, KNIT).move(0.70, -0.47, 1.27)
    p.tube(0.16, 0.16, SOOT, 10, mat=PLASTIC).move(0, 0, 2.27)
    steady(whole(p))
    return p


def robot_head():
    """Worried, but proud. Origin: its neck."""
    p = R(602)
    p.sheet(rrect(1.02, 0.80, 0.18, 0, 0.08, n=3), "#f0dfbe", t=0.74, mat=TIN, bevel=0.08, back=True).move(0, -0.37, 0)
    p.sheet(rrect(0.86, 0.36, 0.14, 0, 0.42, n=2), "#33489a", t=0.03, mat=PLASTIC).move(0, -0.40, 0)
    ball_eye(p, -0.22, 0.60, 0.175, -0.39, "#3aa0e0", 14, 3)
    ball_eye(p, 0.23, 0.59, 0.150, -0.39, "#3aa0e0", 14, 3)
    for s in (-1, 1):
        p.sheet(rrect(0.30, 0.07, 0.03, 0, -0.035, n=1), SOOT, t=0.04, mat=PLASTIC).turn(s * 17, "Y").move(s * 0.24, -0.47, 0.86)
        cap_(p, 0, 0, 0.15, CORAL, 0, 10).face(90 if s < 0 else -90, s * 0.51, 0.0, 0.46)
    p.sheet(rrect(0.46, 0.16, 0.06, 0, 0.17, n=2), SOOT, t=0.02, mat=PLASTIC).move(0, -0.395, 0)
    for i in range(5):
        p.panel(0.035, 0.13, PAPER, "#f0dfbe", -0.16 + 0.08 * i, -0.402, 0.185)
    # a cone for a hat, with a lamp on it
    p.sheet(rrect(0.80, 0.80, 0.1, 0, -0.40, n=2), "#ee7a2c", t=0.06, mat=PLASTIC, bevel=0.02, back=True).lay(0, 0, 0.94)
    lathe(p, [(0.30, 0.93, "#ee7a2c"), (0.235, 1.12, "#fbf4e4"), (0.175, 1.30, "#ee7a2c"), (0.085, 1.56, "#ee7a2c"), (0.05, 1.58), (0, 1.58)], 14, "#ee7a2c", PLASTIC).turn(-5, "Y")
    glim(p, 0.13, 0, 1.68, 0.095, "#ffb52e", 6.5)
    return p


def robot_arm():
    """It waves, lollipop in hand. Origin: the shoulder; the arm goes out to its right."""
    p = R(603)
    worm(p, [(0, 0, 0), (-0.42, -0.05, 0.03), (-0.62, -0.16, 0.10), (-0.70, -0.42, 0.30), (-0.72, -0.62, 0.46)], [0.10, 0.095, 0.115, 0.09, 0.085], "#c8ccd8", PLASTIC, 7)
    p.ball(0.17, "#fbf6ea", 9, 6, KNIT).move(-0.72, -0.68, 0.52)
    p.tube(0.12, 0.10, "#33489a", 8, mat=DENIM, open_=True).turn(50, "X").move(-0.72, -0.56, 0.40)
    p.stick((-0.72, -0.70, 0.30), (-0.72, -0.70, 1.55), 0.035, CREAM, 6, WOOD)
    k = p.mark()
    p.sheet(circle(0.46, 18, 0, 0), "#2f9f6a", t=0.05, mat=PLASTIC, bevel=0.015).move(0, -0.03, 0)
    p.sheet(circle(0.46, 18, 0, 0), "#c9402f", t=0.03, mat=PLASTIC, bevel=0.0).turn(180, "Z").move(0, 0.05, 0)
    p.band(circle(0.40, 18), 0.035, WHITE, y=-0.045)
    p.text("GO?", 0.44, WHITE, 0.0, "BarlowCondensed-Bold", 0, -0.045, -0.15, res=1)
    p.text("WAIT", 0.36, WHITE, 0.0, "BarlowCondensed-Bold", 0, 0, -0.12, res=1).turn(180, "Z").move(0, 0.065, 0)
    p.group(k).move(-0.72, -0.70, 1.95)
    return p


# --- the north end -----------------------------------------------------------------------------------------------------------------------------------------
def n_barricade():
    """An avalanche of parcels, thirty metres wide. Somebody opened one cupboard too many."""
    r = random.Random(77)
    cols = (KRAFT, "#b98a4c", SAND, "#c98a5c", TEAL, "#d7b070", ROSE, "#a9793f", "#7f8fc0", KRAFT, "#c9a05a", MUST, "#b5583f", MINTY)
    tags = ("fragile", "address", "this_way_up", "par_avion", "stamp_moon", "c_tuesday", "c_not", "c_thunder", "c_echo", "c_piano", "c_long", "postmark", "c_left", "env_c")
    size = {"fragile": 0.30, "address": 0.5, "this_way_up": 0.58, "par_avion": 0.24, "stamp_moon": 0.42, "postmark": 0.42, "env_c": 0.40}
    n = 0

    def tag(w, h):
        t = tags[r.randrange(len(tags))]
        s = size.get(t, 0.46) * min(h, w * 1.1)
        s = min(s, 0.9 * w / DECALS[t][4], h * 0.8)
        return t, s

    def box(p, x, y, z, w, d, h, faces, yaw=0.0, full=True, tilt=0.0):
        c = shade(cols[r.randrange(len(cols))], r.uniform(0.86, 1.08))
        ls = []
        for f in faces:
            t, s = tag(w if f in "sn" else d, h)
            ls.append((f, t, r.uniform(-0.12, 0.12), r.uniform(-0.08, 0.12), s, r.uniform(-6, 6) + (180 if t == "this_way_up" and r.random() < 0.5 else 0)))
        if full:
            parcel(p, x, y, z, w, d, h, c, yaw, labels=ls, tape="#dcb888" if r.random() < 0.7 else None)
        else:
            m = p.mark()
            p.box(w, d, h, c, trim=0.0)
            if r.random() < 0.7:
                p._quad((-w / 2, -0.12, h + 0.012), (w, 0, 0), (0, 0.24, 0), "#dcb888", TAPE)
            for f, t, u, v, s, q in ls:
                yw, at_, a = {"s": (180, (0, -d / 2), w), "n": (0, (0, d / 2), w), "e": (-90, (w / 2, 0), d), "w": (90, (-w / 2, 0), d), "t": (0, (0, 0), w)}[f]
                if f == "t":
                    p.printed(t, 0, 0, s, 0, q, c).lay(u * w, v * d, h + 0.02)
                else:
                    p.printed(t, u * a / 2, h / 2 + v * h / 2, s, -0.02, q, c).face(yw, *at_)
            p.group(m).turn(yaw, "Z").move(x, y, z)
        if tilt:
            p.turn(tilt, "Y", (x, y, z + h / 2)).turn(tilt * 0.6, "X", (x, y, z + h / 2))
        return p
    # the face one stands in front of
    x = 0.0
    k = 0
    holes_ = {4, 9, 15}                                                                  # between some of them it is dark, and somebody looks out
    while x < 29.95:
        w = r.uniform(1.35, 2.9)
        if 30.0 - x - w < 1.2:
            w = 30.0 - x
        p = R(611 + k)
        if k in holes_:
            w = 1.15
            p.panel(w, 1.9, PAPER, "#120f1c", x + w / 2, 82.75, 0)
            z = 0.55 + r.uniform(0, 0.5)
            box(p, x + w / 2, 82.9, 0, w - 0.06, 1.0, z, ())
            for s in (-1, 1):
                ball_eye(p, x + w / 2 + s * 0.21, z + 0.42, 0.17 if s < 0 else 0.14, 82.55, (MUST, "#8a4fd0", "#3aa0e0")[len([q for q in holes_ if q < k])], 12, 3)
            box(p, x + w / 2, 83.0, 1.9, w + 0.25, 1.7, r.uniform(0.9, 1.3), "s")
        else:
            z, top = 0.0, r.uniform(2.7, 3.7)
            while z < top - 0.35:
                h = min(r.uniform(0.75, 1.9), top - z)
                if top - z - h < 0.4:
                    h = top - z
                d = r.uniform(1.7, 2.3)
                y = 82.0 + r.uniform(0.02, 0.16) + max(0.0, z - 2.4) * 0.5 + d / 2
                box(p, x + w / 2 + r.uniform(-0.03, 0.03), y, z, w - 0.05, d, h - 0.01, "s", r.uniform(-1.6, 1.6) if z < 2.2 else r.uniform(-14, 14), tilt=0.0 if z < 2.0 else r.uniform(-9, 9))
                z += h
        yield p
        x += w
        k += 1
    # the slope behind it, a second row
    x = -0.2
    p = R(641)
    while x < 29.6:
        w = r.uniform(1.5, 3.0)
        top = r.uniform(4.0, 5.1)
        h = r.uniform(1.2, 2.0)
        box(p, min(x + w / 2, 30 - w / 2 - 0.05), 85.2 + r.uniform(-0.3, 0.3), top - h, w, 2.3, h, "st" if r.random() < 0.6 else "s", r.uniform(-20, 20), n % 2 == 0, r.uniform(-16, 16))
        box(p, min(x + w / 2 + r.uniform(-0.3, 0.3), 30 - w / 2), 85.4, top - h - 1.6, w + 0.3, 2.4, 1.6, "s", r.uniform(-5, 5), False)
        x += w * 0.94
        n += 1
        if n % 5 == 0:
            yield p
            p = R(641 + n)
    yield p
    # the top of it, seen from the great sign and the roof
    for j, y in enumerate((87.4, 89.6, 91.8)):
        p = R(661 + j)
        x = -0.1
        while x < 29.4:
            w = r.uniform(1.8, 3.4)
            top = r.uniform(4.2, 5.05) - (0.3 if j == 2 else 0)
            box(p, min(x + w / 2, 30 - w / 2), y + r.uniform(-0.2, 0.2), top - 2.2, w, 2.35, 2.2, "nt" if r.random() < 0.5 else "ns", r.uniform(-10, 10), False)
            x += w * 0.95
        yield p
    p = R(669)
    for i in range(12):                                                                    # so that one never looks through it
        for j in range(4):
            p._quad((2.5 * i, 82.95 + 2.8 * j, 2.5), (2.5, 0, 0), (0, 2.8, 0), "#2a2036", PAPER)
    yield p
    # and its back, towards the plaza
    x = 0.0
    k = 0
    while x < 29.95:
        w = r.uniform(1.6, 3.2)
        if 30.0 - x - w < 1.3:
            w = 30.0 - x
        p = R(671 + k)
        z, top = 0.0, r.uniform(3.4, 4.6)
        while z < top - 0.35:
            h = min(r.uniform(0.9, 2.1), top - z)
            if top - z - h < 0.45:
                h = top - z
            d = 2.2
            y = 95.0 - r.uniform(0.02, 0.14) - max(0.0, z - 2.4) * 0.45 - d / 2
            box(p, x + w / 2, y, z, w - 0.05, d, h - 0.01, "nt" if z + h > top - 0.1 else "n", r.uniform(-1.6, 1.6) if z < 2.2 else r.uniform(-8, 8), z < 2.2)
            z += h
        yield p
        x += w
        k += 1


def n_treasures():
    """What else came out of the cupboard: things sent off with much love and no address."""
    p = R(691)
    for a, b, c in (((9.9, 84.0, 3.2), (8.7, 81.7, 4.7), KRAFT), ((10.5, 84.2, 3.1), (10.1, 81.8, 4.1), "#d8b57c"), ((9.4, 84.2, 3.0), (7.6, 82.0, 3.9), "#b98a4c")):          # maps
        p.stick(a, b, 0.17, c, 10, CARD)
        d = (Vector(b) - Vector(a)).normalized()
        p.stick(Vector(b) - d * 0.12, Vector(b) + d * 0.03, 0.19, CORAL, 10, PLASTIC)
    k = p.mark()                                                                    # an umbrella that opened on the way
    lathe(p, [(1.35, 0.0, "#2f8f96", DENIM), (0.80, 0.42, "#2f8f96", DENIM), (0.04, 0.62)], 10, "#2f8f96", DENIM, stripes=("#2f8f96", CREAM), smooth_=False)
    lathe(p, [(0.05, 0.56), (1.32, -0.02)], 10, "#1f5f66", DENIM, smooth_=False)
    p.stick((0, 0, -1.3), (0, 0, 0.8), 0.035, LOLLY, 6, WOOD)
    p.group(k).turn(118, "X").turn(24, "Z").move(23.4, 82.9, 4.35)
    k = p.mark()                                                                    # somebody's favourite armchair
    for w, d, h, x, y, z, c in ((1.7, 1.4, 0.55, 0, 0, 0.12, "#8c3f62"), (1.7, 0.38, 1.35, 0, 0.62, 0.45, "#9a4a6e"), (0.34, 1.4, 0.55, -0.72, 0, 0.6, "#9a4a6e"), (0.34, 1.4, 0.55, 0.72, 0, 0.6, "#9a4a6e"), (1.05, 1.0, 0.24, 0, -0.10, 0.66, MUST)):
        p.box(w, d, h, c, mat=KNIT, bottom=True).move(x, y, z)
    p.group(k).turn(-9, "Y").turn(8, "X").turn(16, "Z").move(12.4, 84.4, 4.7)
    k = p.mark()                                                                    # a lamp that is still lit
    p.stick((0, 0, 0), (0, 0, 2.0), 0.045, BRASS, 6, TIN)
    lathe(p, [(0.29, 2.30, "#ffdfa8", PULSE), (0.51, 1.71, "#f0c98a", PULSE), (0.52, 1.72, "#f0c98a", PULSE), (0.30, 2.32, "#f0c98a", PULSE)], 12, "#f0c98a", PULSE, blend=False)
    steady(p)
    p.halo(0, 2.0, 1.5, "#ffc070", 0, power=0.6, phase=STEADY)
    p.group(k).turn(17, "Y").turn(6, "X").move(25.4, 83.7, 4.1)
    k = p.mark()                                                                    # a suitcase that has been everywhere
    p.sheet(rrect(1.6, 1.05, 0.16, 0, 0, n=2), "#8a5a34", t=0.42, mat=CORK, bevel=0.06, back=True)
    for x in (-0.5, 0.5):
        p.sheet(rect(0.10, 1.07, x, -0.01), "#5a3820", t=0.03, mat=PAPER).move(0, -0.03, 0)
    p.wire([(-0.2, 0.2, 1.04), (-0.16, 0.2, 1.18), (0.16, 0.2, 1.18), (0.2, 0.2, 1.04)], 0.035, "#5a3820", PLASTIC, k=5)
    p.printed("stamp_moon", 0.0, 0.66, 0.42, -0.02, 9, "#8a5a34")
    p.printed("par_avion", 0.05, 0.26, 0.2, -0.02, -7, "#8a5a34")
    p.group(k).turn(-14, "Y").turn(-8, "Z").move(20.1, 82.35, 3.55)
    lathe(p, [(0.06, 0.0), (0.09, 0.5), (0.20, 0.9), (0.45, 1.2), (0.80, 1.38), (0.78, 1.40, "#8a6420"), (0.42, 1.24, "#8a6420"), (0.16, 0.9, "#8a6420"), (0.05, 0.5)], 14, "#d9a640", TIN).turn(74, "X").turn(26, "Z").move(4.1, 83.6, 4.3)      # the horn of a gramophone
    p.ball(0.55, "#3f7fa8", 14, 9, PAPER).move(28.2, 83.2, 4.35)                          # a globe
    p.wire([(28.2 + math.cos(t) * 0.64, 83.2, 4.35 + math.sin(t) * 0.64) for t in [math.pi * (0.55 + 0.9 * i / 9) for i in range(10)]], 0.03, BRASS, TIN, k=4)
    for i, (x, y, z) in enumerate(((2.2, 82.2, 3.3), (6.1, 82.4, 3.2), (13.8, 82.3, 3.5), (17.4, 82.5, 3.4), (22.4, 82.2, 3.1), (27.2, 82.4, 3.3), (15.6, 81.4, 0.03), (3.6, 81.2, 0.03), (12.2, 81.5, 0.03), (24.0, 80.9, 0.03), (8.9, 80.8, 0.03), (19.0, 81.2, 0.03))):
        k = p.mark()
        p.printed(("env_a", "env_b", "env_c", "env_d")[i % 4], 0, 0, 0.6, 0, 0, CREAM)
        p.group(k).lay(x, y, z, 47 * i)
        if z > 1:
            p.turn(12 * (-1) ** i, "X", (x, y, z)).turn(14, "Y", (x, y, z))
    parcel(p, 18.6, 81.25, 0.0, 0.62, 0.5, 0.36, TEAL, 23, labels=(("s", "stamp_moon", 0, 0, 0.24),))          # small enough to step over
    parcel(p, 5.2, 81.35, 0.0, 0.8, 0.6, 0.38, SAND, -17, labels=(("s", "fragile", 0, 0, 0.2),))
    parcel(p, 26.0, 81.2, SG, 0.6, 0.6, 0.35, ROSE, 31)
    yield p
    LIGHTS.append(lamp(25.9, 83.0, 6.2, "#ffbe70", 90))


def n_signs():
    """ROAD CLOSED, and an arrow that knows a way round."""
    p = R(701)
    x, y, z = 16.2, 81.95, 3.05
    for s in (-1, 1):
        bar(p, (x + s * 3.4, y + 0.10, 0.0), (x + s * 3.4, y + 0.10, 5.5), 0.11, "#f0dcb4")
        p.printed("hazard", 0, 0, 0.2, 0, 90, "#f0dcb4", w=2.2).move(x + s * 3.4, y - 0.02, 1.5)
    k = p.mark()
    board(p, "road_closed", 0, 0, 8.6, 0, "#8a5a2a", 0.14, 0, 0.12)
    p.group(k).turn(1.6, "Y").move(x, y - 0.02, z + 1.0)
    k = p.mark()
    p.sheet(rect(8.86, 2.14, 0, -1.07), "#a9793f", t=0.02, mat=WOOD).turn(180, "Z").turn(1.6, "Y").move(x, y + 0.02, z + 1.0)
    p.group(k)
    k = p.mark()
    board(p, "closed_why", 0, 0, 2.3, 0, "#8a5a2a", 0.06, -5, 0.05)
    p.group(k).move(x + 2.3, y - 0.18, z - 0.42)
    for s in (-1, 1):                                                                          # lamps that blink by turns
        lathe(p, [(0.24, 0), (0.26, 0.10), (0.20, 0.14)], 10, SOOT, PLASTIC).move(x + s * 3.4, y, z + 2.45)
        glim(p, x + s * 3.4, y, z + 2.72, 0.19, "#ffae2e", 5.5, 1.0, phase=2.0 + (0.5 if s > 0 else 0.0))
    yield p
    p = R(702)
    ax, az = 6.6, 5.85
    o = [(-u, v) for u, v in arrow(6.2, 2.7, 0, 0, 0.36, 0.46)]
    p.sheet(shift(o, ax, az), "#2b1a4a", t=0.2, bevel=0.05, back=True).move(0, 83.4, 0)
    p.band(offset(shift(o, ax, az), -0.13), 0.06, MUST, y=83.38)
    tube(p, offset(shift(o, ax, az), -0.30), "#ff4fa0", 0.065, 6.5, 83.26, closed=True, clip=2.4)
    bulbs(p, [(ax + 0.2, az), (ax - 2.5, az)], "#ffe0a0", 0.45, 0.11, 83.36, False, 4.6)
    bent_word(p, "41", 0.95, AMBER, ax + 1.75, az - 0.48, 83.26, 0.052, glow=6)
    for q in (4.6, 8.6):
        bar(p, (q, 83.7, 3.0), (q, 83.7, az + 0.5), 0.12)
        bar(p, (q, 85.2, 3.6), (q, 83.75, az), 0.08, shade(LOLLY, 0.8))
    yield p


def pieces(fn):
    q = fn()
    return [q] if isinstance(q, Piece) else list(q)


INSIDE = np.array([(w[i % 3], w[(i + 1) % 3], w[(i + 2) % 3]) for w in ((0.96, 0.02, 0.02), (0.8, 0.1, 0.1), (0.48, 0.48, 0.04), (0.6, 0.2, 0.2), (0.42, 0.42, 0.16)) for i in range(3)] + [(1 / 3, 1 / 3, 1 / 3)])


def covers(P, T):
    """Does one of the points P lie in one of the triangles T? Both flat."""
    a, b, c = T[None, :, 0], T[None, :, 1], T[None, :, 2]
    q = P[:, None]
    d = (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])
    d = np.where(np.abs(d) < 1e-9, 1e9, d)
    u = ((b[..., 0] - q[..., 0]) * (c[..., 1] - q[..., 1]) - (b[..., 1] - q[..., 1]) * (c[..., 0] - q[..., 0])) / d
    v = ((c[..., 0] - q[..., 0]) * (a[..., 1] - q[..., 1]) - (c[..., 1] - q[..., 1]) * (a[..., 0] - q[..., 0])) / d
    return bool(((u > 0.004) & (v > 0.004) & (u + v < 0.996)).any())


def apart(ps, hair=0.007, near=0.0045, cell=2.5):
    """Two boards in one plane flicker, and the bake paints them black. So the smaller one is lifted by a hair, and by another one, until it
    lies on nothing in the same plane any more. ps: all pieces of the place, before anybody turns them into meshes."""
    flat = []                                                        # (piece, corners to lift, normal, area, triangles)
    for p in ps:
        p.bm.normal_update()
        tri = {}
        for t in p.bm.calc_loop_triangles():
            tri.setdefault(t[0].face, []).append([l.vert.co[:] for l in t])
        done = set()
        for f in p.bm.faces:
            if f in done:
                continue
            done.add(f)
            patch = [f]
            for g in patch:                                          # neighbours in the same plane go with it
                for e in g.edges:
                    for h in e.link_faces:
                        if h not in done and h.normal.dot(f.normal) > 0.99999:
                            done.add(h)
                            patch.append(h)
            a = sum(g.calc_area() for g in patch)
            if a > 0.002:
                flat.append((p, {v for g in patch for v in g.verts}, f.normal.copy(), a, np.array([t for g in patch for t in tri.get(g, ())])))
    flat = [q for q in flat if len(q[4])]
    flat.sort(key=lambda q: -q[3])                                   # large ones first: they stay where they are
    N = np.array([q[2][:] for q in flat])
    lo, hi = np.array([q[4].min((0, 1)) for q in flat]), np.array([q[4].max((0, 1)) for q in flat])
    at = np.array([q[4][0].mean(0) for q in flat])
    lift = np.zeros(len(flat))
    grid = {}
    moved = 0
    for i, (p, vs, n, area, T) in enumerate(flat):
        k = int(np.argmax(np.abs(N[i])))
        side = 1 if N[i][k] > 0 else -1
        a, b = np.floor((lo[i] - 0.02) / cell).astype(int), np.floor((hi[i] + 0.02) / cell).astype(int)
        keys = [(k, side, x, y, z) for x in range(a[0], b[0] + 1) for y in range(a[1], b[1] + 1) for z in range(a[2], b[2] + 1)]
        js = {j for q in keys for j in grid.get(q, ())}
        if js:
            js = np.fromiter(js, int)
            tol = np.full(3, -0.004)
            tol[k] = 0.04
            js = js[(N[js] @ N[i] > 0.9998) & (lo[js] < hi[i] + tol).all(1) & (hi[js] > lo[i] - tol).all(1)]
            over = ((at[i] - at[js]) * N[js]).sum(1) - lift[js]          # how high this one lies above each of them
            js, over = js[np.abs(over) < 0.035], over[np.abs(over) < 0.035]
            if (np.abs(over) < near).any():
                u, v = [q for q in range(3) if q != k]
                mine = T[:, :, (u, v)]
                P = (INSIDE @ mine).reshape(-1, 2)
                real = []
                for j, o in zip(js, over):
                    his = flat[j][4][:, :, (u, v)]
                    if covers(P, his) or covers((INSIDE @ his).reshape(-1, 2), mine):
                        real.append(o)
                up_ = 0
                while up_ < 4 and any(abs(o + up_ * hair) < near for o in real):
                    up_ += 1
                if up_:
                    lift[i] = up_ * hair
                    moved += 1
                    for v_ in vs:
                        v_.co += n * lift[i]
        for q in keys:
            grid.setdefault(q, []).append(i)
    return moved


PLACE = [                                                                # several builders to a chunk: fewer things to draw
    ("dock_box", (dock_box,), 1.0),
    ("dock_ground", (dock_floor, dock_platform), 0.9),
    ("dock_yard", (dock_belt, dock_lorry, dock_things), 0.95),
    ("dock_walls", (dock_west, dock_north, dock_east, dock_south), 0.85),
    ("alley_low", (alley_ground, alley_first, alley_kitchen, alley_things), 1.0),
    ("alley_high", (alley_west, alley_vendor, alley_east, alley_above, alley_end, backs), 1.0),
    ("street_ground", (street_ground,), 0.75),
    ("street_sun", (e_clock, e_bank, e_grind), 0.9),
    ("street_news", (e_print, e_envelope, street_shelter), 0.85),
    ("street_shade", (w_flats, w_noodle, w_sock), 0.95),
    ("street_house", (w_house,), 0.85),
    ("street_theatre", (s_theatre,), 0.9),
    ("street_arches", (arches,), 0.65), ("street_tunnels", (tunnels,), 0.22),
    ("street_north", (n_barricade, n_treasures, n_signs), 0.65),
    ("street_things", (street_lamps, street_crates, street_van, street_cart, street_small, street_podium), 0.85),
    ("street_crane", (street_crane,), 0.6),
]
READY = {}


def ready(name):
    """All of it is built at once, for apart() has to see everything that lies on everything else."""
    def build():
        if name not in READY:
            READY.update({q: [p for fn in fns for p in pieces(fn)] for q, fns, _ in PLACE})
            print("  %d faces lifted off others" % apart([p for q in READY.values() for p in q]))
        return READY.pop(name)
    return build


def alone(fn):
    """A piece that moves lies on nobody but itself."""
    def build():
        ps = pieces(fn)
        apart(ps)
        return ps
    return build


CHUNKS = [(name, ready(name), density) for name, _, density in PLACE]
PROPS = [
    ("box_front", box_front, 1.0), ("gate_slat", gate_slat, 0.8), ("plate", plate, 1.3),
    ("tin_lamp", tin_lamp, 1.0), ("fan_blades", fan_blades, 0.7), ("hand_long", hand_long, 0.5),
    ("ride_a", ride_a, 0.8), ("ride_b", ride_b, 0.8), ("ride_c", ride_c, 0.8), ("ride_eyes", ride_eyes, 0.9), ("letter", letter, 0.6),
    ("flap", flap, 0.8), ("cook", cook, 0.4), ("cook_arm", cook_arm, 0.4), ("cat", cat, 1.2), ("cat_tail", cat_tail, 1.0),
    ("wash_sheet", wash_sheet, 0.7), ("wash_tartan", wash_tartan, 0.7), ("wash_denim", wash_denim, 0.7), ("wash_sock", wash_sock, 0.8),
    ("paper_lantern", paper_lantern, 0.8), ("wall_light", wall_light, 0.8),
    ("strip", strip, 0.5), ("pendulum", pendulum, 0.7), ("vault_wheel", vault_wheel, 0.7), ("grindstone", grindstone, 0.7), ("scissors_sign", scissors_sign, 0.8),
    ("roller", roller, 0.6), ("news_sheet", news_sheet, 0.6), ("clerk", clerk, 1.0), ("shop_cook", shop_cook, 1.0), ("sock_sign", sock_sign, 0.8), ("neon_party", neon_party, 0.8), ("balloon", balloon, 0.8),
    ("puppet_boat", puppet_boat, 0.8), ("puppet_fish", puppet_fish, 0.8), ("puppet_moon", puppet_moon, 0.8), ("wave", wave, 0.5),
    ("robot_body", robot_body, 1.0), ("robot_head", robot_head, 1.1), ("robot_arm", robot_arm, 1.0), ("crane_rope", crane_rope, 0.5), ("crane_crate", crane_crate, 0.9), ("cart_wheel", cart_wheel, 0.7),
    ("lorry_a", lorry_a, 0.9), ("lorry_b", lorry_b, 0.9), ("lorry_c", lorry_c, 0.9), ("lorry_wheel", lorry_wheel, 0.8),
]
PROPS = [(name, alone(fn), density) for name, fn, density in PROPS]
moves("tin_lamp", "swing", -33.4, -2.0, 9.25, amount=5, period=3.4, shot="swing")
moves("fan_blades", "spin", 9.4, -0.2, 8.25, DS, axis="y", speed=0.45, shot="spin")
moves("hand_long", "spin", 20.4, -0.26, 8.25, DS, axis="y", speed=0.05)


def belt_traffic():
    """Parcels ride along the belt into the funnel, and drop out of it on to the heap. Each falls when the one above has gone in: the way
    down goes on far below the yard, so that both trips take equally long."""
    a, b = [-49.2, 8.4, 6.61], [-21.3, 8.4, 6.61]
    long, v, kinds_ = b[0] - a[0], 1.5, ("ride_a", "ride_eyes", "ride_c", "ride_b")
    n = len(kinds_)
    for i, k in enumerate(kinds_):
        moves(k, "ride", 0, 0, 0, path=[a, b], speed=v, count=2, phase=round(i * long / (2 * n) / (long + 3.0 * v), 5), shot="drop")
    gap = long / (2 * n) / v                                         # seconds between two of them
    fall = 7.5
    deep = gap * fall
    late = (-fall * 0.25) % deep
    moves("ride_a", "ride", 0, 0, 0, path=[[-20.75, 8.45, 5.9], [-20.65, 8.55, 5.9 - deep]], speed=fall, count=1, phase=round(late / (deep + 3.0 * fall), 5), scale=0.86)
    moves("letter", "ride", 0, 0, 0, path=[[-20.75, 8.45, 4.9], [-20.3, 8.8, 3.7], [-21.1, 8.3, 2.4], [-20.5, 8.6, 0.6]], speed=2.1, count=3, phase=0.2, upright=False)


belt_traffic()
LIGHTS.append(spot(-33.4, -2.0, 4.25, -33.4, -2.0, 0, "#ffcf92", 520, 96, 0.55, 0.12))          # the brightest spot of the yard
LIGHTS.append(lamp(-42.3, -2.0, 4.1, "#ffcf98", 26, 0.4))                                        # what comes through the air holes
LIGHTS.append(lamp(-28.0, -11.3, 4.2, "#ffc27a", 110))                                           # inside the mail lorry

# --- the alley
moves("cook", "turn", 4.35, -0.10, 2.45, AW, amount=9, period=5.0)
moves("cook_arm", "pump", 4.10, -0.13, 3.18, AW, axis="z", amount=0.42, period=2.6)
moves("cat", "watch", 15.3, -0.40, 4.62, AE, limit=38, speed=1.6)
moves("cat_tail", "swing", 15.75, -0.36, 4.70, AE, amount=9, period=2.7)
for i, (piece, line_, t, yaw) in enumerate((("wash_sheet", 1, 0.66, 180), ("wash_tartan", 2, 0.30, 180), ("wash_denim", 2, 0.62, 0), ("wash_tartan", 4, 0.74, 180),
                                            ("wash_denim", 0, 0.34, -68), ("wash_sock", 0, 0.64, -68))):
    moves(piece, "sway", *on_line(line_, t), yaw=yaw, amount=7, period=round(2.6 + 0.37 * i % 1.1, 2), shot="swing")
moves("paper_lantern", "swing", 1.55, -1.05, 5.05, AW, amount=5, period=2.3, shot="swing")
moves("paper_lantern", "swing", 6.65, -1.05, 5.05, AW, amount=5, period=2.5, shot="swing")
moves("wall_light", "flicker", 18.9, 0, 5.1, AW, amount=0.85, shot="spark")
moves(None, "steam", 4.0, -0.35, 1.0, AW, to=[1.6, 0.1, 1.6], rate=5, size=1.1, color="#e6d2dc")
moves(None, "steam", 8.05, -0.55, 13.0, AW, to=[0.8, 0.6, 3.2], rate=4, size=1.6, color="#d8c4dc")
moves(None, "steam", 0, 0, 0, yaw=0, to=[0.2, 0.2, 1.7], rate=2.5, size=0.8, color="#cdbbe0")
AMBIENT[-1]["at"] = [-13.6, 0.2, 0.05]

# --- the street
moves("pendulum", "swing", 3.5, -0.38, 12.0, CL, amount=9, period=4.0, shot="ring")
moves("hand_long", "spin", 3.5, -1.72, 14.75, CL, axis="y", speed=0.02, scale=1.75)
moves("vault_wheel", "spin", 5.0, -0.12, 2.55, BK, axis="y", speed=0.05, shot="spin")
moves("grindstone", "spin", 8.35, 1.0, 2.35, GR, axis="y", speed=1.1, shot="spin")
moves(None, "steam", 8.9, 0.7, 2.9, GR, to=[0.9, -0.5, 0.35], rate=16, size=0.12, color="#ffc25a")
moves("scissors_sign", "swing", 9.65, -2.5, 12.0, GR, turn=40, amount=5, period=3.6, shot="ring")
for z, y, tint, v in ((7.85, -0.95, "#1fb0d0", 0.16), (10.0, -1.15, "#e0408f", -0.16), (12.0, -0.95, "#f0c020", 0.16)):
    moves("roller", "spin", 4.0, y, z, PR, axis="x", speed=v, tint=tint, shot="spin")
for i, x in enumerate((2.75, 5.25)):
    a = spot_on(PR, x, -1.06, 0)[0]
    moves("news_sheet", "ride", 0, 0, 0, path=[[a[0], a[1], 7.5], [a[0], a[1], 12.35]], speed=0.55, count=2, phase=0.21 * i, scale=0.62, upright=False)
moves("clerk", "watch", 3.55, 0.55, 1.66, FL, limit=50, speed=2.0, shot="swing")
moves("shop_cook", "watch", 3.4, 1.0, 1.95, NO, limit=55, speed=1.8, shot="swing")
moves("sock_sign", "swing", 7.55, -1.75, 13.9, SO, turn=-62, amount=6, period=3.0, shot="swing")
for i in range(3):
    moves("paper_lantern", "swing", 1.3 + 2.7 * i, -2.0, 4.86, NO, amount=6, period=2.1 + 0.17 * i, shot="swing")
moves(None, "steam", 5.3, 0.6, 2.4, NO, to=[-0.2, -1.2, 1.5], rate=5, size=0.8, color="#f0dcd0")
moves(None, "steam", 4.0, -1.0, 10.6, NO, to=[-0.3, -0.2, 3.4], rate=7, size=1.8, color="#e6d0d4")
for x, y, z, tint in ((5.85, -0.35, 4.75, "#e8574a"), (5.40, -0.4, 4.05, "#f2b83a"), (10.15, -0.35, 4.75, "#3aa8b8"), (10.6, -0.4, 4.1, "#f08fb0")):
    moves("balloon", "bob", x, y, z, HO, amount=0.07, period=2.4 + 0.3 * (x % 1), tint=tint, scale=0.85, shot="pop")
for y, amount, period, tint, z in ((0.75, 0.42, 5.2, "#2f8f9f", 0.55), (1.75, 0.5, 6.4, "#4fb3b0", 1.05), (2.9, 0.4, 7.4, "#7fc6c4", 1.45)):
    moves("wave", "pump", 15.0 - amount / 2, y, z, SS, axis="x", amount=amount, period=period, tint=tint)
b0, b1, c0, c1 = (spot_on(SS, 9.2, 1.3, 1.75)[0], spot_on(SS, 20.8, 1.3, 1.75)[0], spot_on(SS, 20.8, 2.3, 2.15)[0], spot_on(SS, 9.2, 2.3, 2.15)[0])
moves("puppet_boat", "ride", 0, 0, 0, path=[b0, b1, c1, c0], speed=0.75, count=1, closed=True)
moves("puppet_fish", "bob", 17.6, 1.25, 1.9, SS, amount=0.75, period=3.4, shot="swing")
moves("puppet_moon", "bob", 18.2, 3.4, 6.7, SS, amount=0.16, period=5.0, shot="swing")
x, y = mark_at("street.robot")[:2]
q = Vector((-math.sin(math.radians(135)), math.cos(math.radians(135))))                          # the way it looks
r_ = Vector((q.y, -q.x))                                                                              # its right hand
moves("robot_body", "still", x, y, 0.40, yaw=135)
moves("robot_head", "watch", x, y, 0.40 + 2.42, yaw=135, limit=85, speed=3.0, tilt=True)
moves("robot_arm", "turn", round(x + r_.x * 0.70, 3), round(y + r_.y * 0.70, 3), 0.40 + 2.08, yaw=135, amount=38, period=3.2)
moves(None, "steam", 11.6, 23.0, 0.06, to=[0.3, 0.2, 2.2], rate=2.5, size=0.9, color="#c9b6dc")
moves("cart_wheel", "spin", 10.9, 76.9, 1.62, yaw=205, axis="y", speed=0.06, shot="spin")
moves(None, "steam", 6.6, 1.6, 17.0, HO, to=[0.6, 0.3, 2.6], rate=2.5, size=1.3, color="#d0bcd8")
RIG["crane"] = {"rope_top": list(ROPE), "crate": [15.0, 37.0, 10.5], "metres": 8}
RIG["neon_party"] = dict(zip(("at", "yaw"), spot_on(HO, 8.0, 0.0, 5.75)))
RIG["flap"] = {"at": list(mark_at("alley.chute")[:3]), "yaw": -90}


def resting_places():
    """What the game moves by itself: gate, plates, curtains, the crate on its rope, the party sign, the letter flap. It reads out of these
    entries (and out of RIG) where they are to begin with, so they stay here, in this form."""
    for id in ("dock.plate", "street.plate"):
        x, y, z, yaw = mark_at(id)
        moves("plate", "still", x, y, z, yaw=yaw)
    moves("gate_slat", "still", -18.0, -1.0, 5.04, yaw=90.0)                     # the uppermost of fifteen, 0.36 each
    for i in range(8):
        moves("strip", "still", -0.4, 46.75 + 1.5 * i, 8.95, yaw=-90.0)
        moves("strip", "still", 30.4, 46.75 + 1.5 * i, 8.95, yaw=90.0)
    for i in range(RIG["crane"]["metres"]):
        moves("crane_rope", "still", ROPE[0], ROPE[1], ROPE[2] - i, yaw=180.0)
    moves("crane_crate", "still", *RIG["crane"]["crate"], yaw=200.0)
    moves("neon_party", "still", *RIG["neon_party"]["at"], yaw=RIG["neon_party"]["yaw"])
    moves("flap", "still", *RIG["flap"]["at"], yaw=RIG["flap"]["yaw"])


resting_places()
