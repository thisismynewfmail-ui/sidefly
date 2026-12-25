"""World 2, Mixtape Mile: a city that is one enormous sound system. Speakers, cassettes, records, cable, and a beat."""
from parts import *

PLUM, NIGHT, SOOT, GRAPH, MILK = "#7d4796", "#3b57aa", "#2b2638", "#4d4664", "#d8c6a0"
MAG, VIO, BLU, LIM = "#ff2f9c", "#a04dff", "#2f8fff", "#a8ff3a"
WARM = "#ffb35a"                   # somebody is home
CONE = "#b3905f"                   # paper cones, pressed from raw board
TAPE_ = "#4a3029"                  # magnetic tape, brown and shiny
VINYL, VINYL2 = "#2a2534", "#3b3448"
K = KRAFT


# --- shapes this district is built from -----------------------------------------------------------------------------------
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
        fibre = mat in (CARD, KNIT, DENIM, WOOD, CORK)              # these have a grain: let it run round, or in towards the middle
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


def phase(p, ph, at=0.5):
    """Give the lights added last their own place in the beat: below 2 kick or snare, from 2 on they chase."""
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (ph, at)
    return p


def speaker(p, x, z, r, y=0.0, cone=CONE, rim=SOOT, cap_=None, n=32, deep=0.40, screws=6, ring=None, glow=5.0):
    """A loudspeaker with a real cone: frame, rubber roll, pressed paper, dust cap. The board needs a hole of radius r under it."""
    m = p.mark()
    t = 0.16 + r * 0.075
    d = r * deep
    c2 = shade(cone, 0.80)
    turned(p, [(r * 1.13, 0.05), (r * 1.13, -t * 0.75, shade(rim, 0.8), PLASTIC), (r * 1.09, -t, shade(rim, 1.5), PLASTIC), (r * 0.985, -t, rim, PLASTIC), (r * 0.965, -t * 0.35, shade(rim, 0.7), PLASTIC),
               (r * 0.925, -t * 0.95, shade(rim, 1.25), PLASTIC), (r * 0.87, -t * 1.0, shade(rim, 1.4), PLASTIC), (r * 0.82, -t * 0.25, shade(rim, 0.7), PLASTIC),
               (r * 0.58, d * 0.46, cone, CARD), (r * 0.555, d * 0.44, shade(cone, 1.35), CARD), (r * 0.30, d, c2, CARD),
               (r * 0.275, d - r * 0.09, shade(cone, 0.6), PAPER), (r * 0.17, d - r * 0.165, cap_ or rim, PULSE if cap_ else PLASTIC), (0, d - r * 0.20, cap_ or shade(rim, 1.3), PULSE if cap_ else PLASTIC)], n)
    for i in range(screws):
        a = math.tau * (i + 0.5) / screws
        screw(p, math.cos(a) * r * 1.037, math.sin(a) * r * 1.037, max(0.13, r * 0.050), -t)
    if ring:
        p.neon(circle(r * 1.13 + 0.42, max(20, n - 4)), ring, r=0.10 + r * 0.018, y=-0.30, closed=True, glow=glow)
        clips(p, [(math.cos(math.radians(a)) * (r * 1.13 + 0.42), math.sin(math.radians(a)) * (r * 1.13 + 0.42)) for a in (20, 140, 260)], y=-0.22)
    return p.group(m).move(x, y, z)


def screw(p, x, z, r=0.3, y=0.0, color=STEEL):
    """A cheap one: six sides and a slot."""
    m = p.mark()
    a = p.rng.uniform(0, 3)
    p.sheet(circle(r, 6, x, z, a0=a), color, t=r * 0.6, mat=TIN, bevel=r * 0.22).move(0, y - r * 0.6, 0)
    p.decal(shift(rect(r * 1.1, r * 0.26, 0, -r * 0.13), x, z, 1, math.degrees(a) * 3), shade(color, 0.22), PAPER, y=y - r * 0.6 - 0.02)
    return p.group(m)


def record(p, x, z, r, y=0.0, label="disc_a", paper=MAG, col=VINYL, col2=VINYL2, n=40, ridges=4, t=0.35, hole=True, spin=0.0):
    """A record facing us. Its grooves are folded, so the lamp draws two bright wedges on it, like on the real thing."""
    prof = [(r, t), (r, 0.04, shade(col, 0.8), PLASTIC), (r * 0.985, 0.0, shade(col, 2.0), PLASTIC), (r * 0.955, 0.0, col, PLASTIC)]
    a, b = 0.955, 0.42
    s = (a - b) / (ridges * 2)
    g = s * r * 0.50
    for i in range(ridges * 2):
        prof.append((r * (a - s * (i + 1)), g if i % 2 == 0 else 0.0, col if i % 2 == 0 else col2, PLASTIC))
    prof += [(r * 0.36, 0.0, col, PLASTIC), (r * 0.352, -0.03, shade(paper, 0.7), PAPER), (0, -0.03, paper, PAPER)]
    m = p.mark()
    turned(p, prof, n)
    if label:
        p.printed(label, 0, 0, r * 0.70, -0.06, spin, paper)
    if hole:
        p.sheet(circle(max(0.12, r * 0.035), 8), STEEL, t=0.25, mat=TIN, bevel=0.03).move(0, -0.30, 0)
    return p.group(m).move(x, y, z)


def hub(p, x, z, r, y=0.0, col=MILK, room=WARM, ring=None, teeth=6, deep=0.55, wide=1.30):
    """The toothed middle of a reel, lit from behind: a round window."""
    m = p.mark()
    pts = []
    for i in range(teeth):
        for u, rr in ((-0.20, 1.0), (-0.13, 0.60), (0.13, 0.60), (0.20, 1.0), (0.5, 1.0)):
            a = math.tau * (i + u) / teeth + math.pi / 2
            pts.append((math.cos(a) * r * rr, math.sin(a) * r * rr))
    p.sheet(circle(r * wide, 28), col, t=deep, mat=PLASTIC, holes=[pts], bevel=min(0.10, r * 0.06)).move(0, -0.18, 0)
    if room:
        round_room(p, 0, 0, r * 1.02, room, deep - 0.2)
    if ring:
        p.neon(circle(r * wide + 0.25, 24), ring, r=0.12, y=-0.25, closed=True, glow=6)
    return p.group(m).move(x, y, z)


def round_room(p, x, z, r, glow=WARM, y=0.0, n=20, mat=WINDOW):
    """A round pane of the room shader."""
    m = p.mark()
    k = p.rng.randint(0, 60)
    p.sheet(circle(r, n, x, z), glow, t=0, mat=mat).move(0, y, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = (k + 0.5 + (l.vert.co.x - x) / r * 0.499, 0.5 + (l.vert.co.z - z) / r * 0.499)
    return p.group(m)


def port(p, x, z, r, glow=WARM, frame=STEEL, y=0.0, n=20, mat=TIN):
    """A porthole."""
    m = p.mark()
    turned(p, [(r * 1.24, 0.02), (r * 1.24, -0.20, shade(frame, 0.8), mat), (r * 1.17, -0.30, shade(frame, 1.2), mat), (r * 1.04, -0.30, frame, mat), (r * 0.98, -0.02, shade(frame, 0.6), mat)], n, x, z, y)
    round_room(p, x, z, r, glow, y - 0.03, n)
    return p.group(m)


def pane(p, x, z, w, h, glow=WARM, frame=MILK, y=0.0, n=1, sill=True, c=0.35, mat=PAPER):
    """A lit window in a card frame, cut with four snips."""
    m = p.mark()
    k = p.rng.randint(0, 60)
    p.sheet(chamfer(w + 0.7, h + 0.7, c + 0.15, x, z - 0.35), frame, t=0.34, holes=[chamfer(w, h, c * 0.6, x, z)], mat=mat, bevel=0.08).move(0, y - 0.34, 0)
    p.panel(w, h, WINDOW, glow, x, y - 0.03, z, ((k, 0), (k + n, 0), (k + n, 1), (k, 1)))
    if sill:
        p.box(w + 1.1, 0.8, 0.28, shade(frame, 0.95), mat=mat, bottom=True).move(x, y - 0.55, z - 0.62)
    return p.group(m)


def case(p, w, d, h, color, x=0.0, y=0.7, z=0.0, back=None, mat=CARD, dim=0.80):
    """The sides of a storey whose front has holes in it, and a dark back wall if one can see that far."""
    m = p.mark()
    p._quad((x + w / 2, y, z), (0, d, 0), (0, 0, h), shade(color, dim), mat)
    p._quad((x - w / 2, y + d, z), (0, -d, 0), (0, 0, h), shade(color, dim), mat)
    if back:
        p._quad((x - w / 2, y + d, z), (w, 0, 0), (0, 0, h), back, mat)
    return p.group(m)


def eq(p, x, z, w, h, bars, y=0.0, color=LIM, first=None):
    """Bars that jump with the music."""
    k = p.rng.randint(0, 90) if first is None else first
    return p.panel(w, h, EQ, color, x, y, z, ((k, 0), (k + bars, 0), (k + bars, 1), (k, 1)))


def snippet(p, name, crop, x, z, h, y=-0.03, deg=0.0, on=MILK):
    """Part of a print, cut out. crop: left, bottom, right, top, 0..1."""
    u0, v0, u1, v1, asp = DECALS[name]
    a, b, c, d = u0 + (u1 - u0) * crop[0], v0 + (v1 - v0) * crop[1], u0 + (u1 - u0) * crop[2], v0 + (v1 - v0) * crop[3]
    w = h * asp * (crop[2] - crop[0]) / (crop[3] - crop[1])
    m = p.mark()
    p._quad((-w / 2, 0, -h / 2), (w, 0, 0), (0, 0, h), on, PRINT, uv=((a, b), (c, b), (c, d), (a, d)))
    p.group(m)
    if deg:
        p.turn(-deg, "Y")
    return p.move(x, y, z)


def cable(p, pts, r=0.16, color=SOOT, k=6, n=6):
    """A cable through 3D points, drawn as a soft curve."""
    P = [Vector(q) for q in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    return p.wire(out, r, color, PLASTIC, k=k)


def hang_(a, b, sag, n=5):
    """Points of something that hangs from a to b."""
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def jack(p, L=6.0, r=1.0, boot=BLU, n=14, metal="#c3bfcf", tip=True, ribs=2):
    """A jack plug pointing up from the origin: boot, grip, collar, shaft with black rings, tip."""
    prof = [(0, 0), (r * 0.60, 0, boot, PLASTIC), (r * 0.62, L * 0.10, boot, PLASTIC), (r * 0.98, L * 0.12, shade(boot, 1.25), PLASTIC), (r, L * 0.46, boot, PLASTIC), (r * 0.90, L * 0.48, shade(boot, 1.25), PLASTIC),
            (r * 0.70, L * 0.49, shade(metal, 0.8), TIN), (r * 0.70, L * 0.53, metal, TIN), (r * 0.40, L * 0.54, shade(metal, 0.8), TIN), (r * 0.40, L * 0.72, metal, TIN), (r * 0.405, L * 0.74, INK, PLASTIC)]
    if tip:
        prof += [(r * 0.40, L * 0.80, metal, TIN), (r * 0.405, L * 0.815, INK, PLASTIC), (r * 0.28, L * 0.83, metal, TIN), (r * 0.42, L * 0.89, metal, TIN), (r * 0.22, L * 0.97, metal, TIN), (0, L, metal, TIN)]
    else:
        prof += [(r * 0.40, L, metal, TIN)]
    m = p.mark()
    spun(p, prof, n)
    for q in range(ribs):
        z = L * (0.24 + 0.10 * q)
        spun(p, [(r * 0.98, z), (r * 1.08, z + L * 0.012, shade(boot, 0.7), PLASTIC), (r * 1.08, z + L * 0.035, shade(boot, 1.15), PLASTIC), (r * 0.98, z + L * 0.047, shade(boot, 0.7), PLASTIC)], n)
    return p.group(m)


def knob(p, x, z, r, y=0.0, color=SOOT, face=None, deg=-40.0, n=16, tall=0.7, mark=MILK):
    """A control you can turn: skirt, grip, a line that says how far."""
    m = p.mark()
    d = r * tall
    face = face or shade(color, 1.5)
    turned(p, [(r * 1.12, 0.02), (r * 1.08, -d * 0.18, shade(color, 0.9), PLASTIC), (r * 0.95, -d * 0.24, shade(color, 1.3), PLASTIC), (r * 0.86, -d * 0.94, color, PLASTIC), (r * 0.78, -d, shade(color, 1.9), PLASTIC), (0, -d, face, PLASTIC)], n)
    a = math.radians(90 - deg)
    p.decal(shift(rect(r * 0.66, r * 0.18, r * 0.42, -r * 0.09), 0, 0, 1, math.degrees(a)), mark, PAPER, y=-d - 0.03)
    return p.group(m).move(x, y, z)


def corners(p, w, h, z=0.0, y=0.0, s=1.5, color="#a49fb4", x=0.0, at=((-1, 0), (1, 0), (-1, 1), (1, 1))):
    """Metal corners of a flight case."""
    m = p.mark()
    for sx, sz in at:
        cx, cz = x + sx * w / 2, z + sz * h
        k = -1 if sz else 1
        o = [(cx, cz), (cx - sx * s, cz), (cx - sx * s, cz + k * s * 0.30), (cx - sx * s * 0.30, cz + k * s), (cx, cz + k * s)]
        p.sheet(o if sx * k < 0 else o[::-1], color, t=0.16, mat=TIN, bevel=0.05).move(0, y - 0.16, 0)
        screw(p, cx - sx * s * 0.36, cz + k * s * 0.36, s * 0.13, y - 0.16)
    return p.group(m)


def fence(p, x0, x1, z, y=0.0, h=1.15, step=1.5, color="#b9b2c9", mat=TIN):
    """A balcony rail of thin rods."""
    m = p.mark()
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        p.box(0.13, 0.13, h, color, mat=mat).move(x0 + (x1 - x0) * i / n, y, z)
    for zz, r in ((h, 0.17), (h * 0.5, 0.10)):
        p.box(x1 - x0 + 0.3, r, r, shade(color, 1.1), mat=mat, bottom=True).move((x0 + x1) / 2, y - 0.03, z + zz - r)
    return p.group(m)


def balcony(p, x, z, w, y=0.0, d=1.7, color=K, rail_="#b9b2c9", green=0):
    """A small one: a slab, a rail, sometimes a plant."""
    m = p.mark()
    p.slab(w, d, 0.42, color, layers=1, joints=False, frame=0.05).move(x, y - d, z - 0.42)
    fence(p, x - w / 2 + 0.12, x + w / 2 - 0.12, z, y - d + 0.14)
    for s in (-1, 1):
        p.box(0.1, d - 0.2, 0.15, rail_, mat=TIN, bottom=True).move(x + s * (w / 2 - 0.12), y - d / 2, z + 1.0)
    for i in range(green):
        plant(p, x + (-1) ** i * (w / 2 - 0.65), z, y - d * 0.55, 0.62 + 0.12 * i, leaf=("#2fae7a", "#7a5bd0")[i % 2], pot=(MAG, BLU)[i % 2])
    return p.group(m)


def cat(p, x, z, y=0.0, s=1.0, color=INK, eyes=LIM, flip=1):
    """There is always a cat."""
    m = p.mark()
    o = [(-0.62, 0), (0.55, 0), (0.62, 0.35), (0.40, 0.95), (0.52, 1.30), (0.46, 1.86), (0.28, 1.58), (-0.02, 1.60), (-0.20, 1.86), (-0.26, 1.28), (-0.16, 0.98), (-0.60, 0.55), (-1.05, 0.62), (-1.12, 0.44), (-0.72, 0.28)]
    p.sheet([(a * s * flip, b * s) for a, b in o][::flip], color, t=0.12 * s, mat=PAPER, bevel=0.03 * s)
    for k in (-0.03, 0.27):
        p.sheet(circle(0.065 * s, 5, k * s * flip, 1.36 * s), eyes, t=0, mat=NEON).move(0, -0.03, 0)
    return p.group(m).move(x, y, z)


def dot(p, x, z, r, color, y=0.0, glow=4.5, ph=None, n=8):
    """A small bulb. ph as in phase()."""
    m = p.mark()
    ph = p.rng.random() if ph is None else ph
    p.ball(r, color, n=n, rings=2, mat=NEON, z1=0.5).turn(90, "X").move(x, y, z)
    phase(p, ph)
    if glow:
        p.halo(x, z, r * glow, color, y - r, n=8, phase=ph)
    return p.group(m)


def lights(p, a, b, sag, colors, n=8, r=0.17, glow=4.5, chase=False):
    """Bulbs on a hanging wire, light on triangles."""
    m = p.mark()
    p.cable(a, b, sag, 0.05, INK, n=max(4, n))
    A, B = Vector(a), Vector(b)
    for i in range(n):
        t = (i + 0.5) / n
        q = A.lerp(B, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        dot(p, q.x, q.z - r * 1.3, r, colors[i % len(colors)], q.y, glow, ph=2.0 + (i % 4) / 4 if chase else None)
    return p.group(m)


STROKES = {
    "A": (0.62, ((0, 0), (0.31, 1), (0.62, 0)), ((0.13, 0.36), (0.49, 0.36))),
    "B": (0.56, ((0, 0), (0, 1), (0.34, 1), (0.48, 0.88), (0.48, 0.66), (0.34, 0.54), (0, 0.54)), ((0.34, 0.54), (0.56, 0.42), (0.56, 0.12), (0.40, 0), (0, 0))),
    "C": (0.56, ((0.56, 0.80), (0.40, 1), (0.16, 1), (0, 0.80), (0, 0.20), (0.16, 0), (0.40, 0), (0.56, 0.20))),
    "D": (0.58, ((0, 0), (0, 1), (0.32, 1), (0.58, 0.74), (0.58, 0.26), (0.32, 0), (0, 0))),
    "E": (0.48, ((0.48, 1), (0, 1), (0, 0), (0.48, 0)), ((0, 0.52), (0.38, 0.52))),
    "I": (0.02, ((0.01, 0), (0.01, 1))),
    "J": (0.40, ((0, 0.22), (0.12, 0), (0.28, 0), (0.40, 0.18), (0.40, 1))),
    "L": (0.46, ((0, 1), (0, 0), (0.46, 0))),
    "N": (0.58, ((0, 0), (0, 1), (0.58, 0), (0.58, 1))),
    "O": (0.60, ((0.16, 0), (0, 0.22), (0, 0.78), (0.16, 1), (0.44, 1), (0.60, 0.78), (0.60, 0.22), (0.44, 0), (0.16, 0))),
    "P": (0.54, ((0, 0), (0, 1), (0.38, 1), (0.54, 0.86), (0.54, 0.62), (0.38, 0.48), (0, 0.48))),
    "R": (0.56, ((0, 0), (0, 1), (0.38, 1), (0.54, 0.86), (0.54, 0.64), (0.38, 0.52), (0, 0.52)), ((0.30, 0.52), (0.56, 0))),
    "S": (0.54, ((0.54, 0.82), (0.40, 1), (0.14, 1), (0, 0.84), (0, 0.66), (0.14, 0.54), (0.40, 0.48), (0.54, 0.34), (0.54, 0.16), (0.40, 0), (0.14, 0), (0, 0.18))),
    "T": (0.58, ((0, 1), (0.58, 1)), ((0.29, 1), (0.29, 0))),
    "U": (0.58, ((0, 1), (0, 0.20), (0.16, 0), (0.42, 0), (0.58, 0.20), (0.58, 1))),
    "V": (0.60, ((0, 1), (0.30, 0), (0.60, 1))),
    "X": (0.58, ((0, 0), (0.58, 1)), ((0, 1), (0.58, 0))),
    "Y": (0.60, ((0, 1), (0.30, 0.50), (0.60, 1)), ((0.30, 0.50), (0.30, 0))),
    "1": (0.30, ((0, 0.80), (0.28, 1), (0.28, 0))),
    "3": (0.52, ((0, 0.86), (0.14, 1), (0.38, 1), (0.52, 0.84), (0.52, 0.68), (0.36, 0.54), (0.16, 0.54)), ((0.36, 0.54), (0.52, 0.38), (0.52, 0.16), (0.38, 0), (0.14, 0), (0, 0.16))),
    "4": (0.60, ((0.46, 0), (0.46, 1), (0, 0.32), (0.60, 0.32))),
    "5": (0.52, ((0.48, 1), (0.06, 1), (0.02, 0.56), (0.32, 0.62), (0.52, 0.44), (0.52, 0.18), (0.34, 0), (0, 0.06))),
    ":": (0.06, ((0.03, 0.26), (0.03, 0.34)), ((0.03, 0.68), (0.03, 0.76))),
    " ": (0.34,),
}


def bent(pts, d, limit=55):
    """A line whose sharp corners are bent, not folded: glass tube cannot do corners."""
    P = [Vector(q) for q in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = b - a, c - b
        if math.degrees(u.angle(v)) < limit:
            out.append(b)
            continue
        k = min(d, u.length * 0.4, v.length * 0.4)
        q0, q1 = b - u.normalized() * k, b + v.normalized() * k
        out += [q0, (q0 + b * 2 + q1) / 4, q1]
    return [tuple(q) for q in out + [P[-1]]]


def sign(p, body, x, z, h, color, y=0.0, r=None, gap=0.24, glow=5.0, slant=0.0):
    """A word bent from glass tube, h high, centred on x."""
    m = p.mark()
    r = h * 0.055 if r is None else r
    total = sum(STROKES[c][0] for c in body) + gap * (len(body) - 1)
    tight = min(glow, h * 0.17 / r)                  # wider, and the light would fold over itself inside the bowls of S, B and 5
    u = -total / 2
    for c in body:
        for line in STROKES[c][1:]:
            p.neon(bent([(x + (u + q[0] + slant * q[1]) * h, z + q[1] * h) for q in line], h * 0.09), color, r=r, y=y, glow=tight)
        u += STROKES[c][0] + gap
    if tight < glow:                                 # the rest of it: one soft light behind the whole word
        w = max(total * h / 2 - h * 0.35, 0.01)
        a, b = Vector((x - w, y + 0.06, z + h / 2)), Vector((x + w, y + 0.06, z + h / 2))
        p._glow([a, b], [(b - a).normalized()] * 2, [k * 0.30 for k in lin(color)], h * 0.5 + r * glow, False, p.rng.random(), (b - a).length)
    return p.group(m)


def cassette(p, w, body=SOOT, paper=MILK, stripes=(MAG, BLU), title="tape_a", room=WARM, d=None, ring=None, detail=2, pack=(0.62, 0.30), side="A"):
    """A cassette standing on its long edge, w wide and 0.64 w high, front at y = 0. detail 2 is a house, 1 a toy, 0 only a shape."""
    m = p.mark()
    h = w * 0.64
    d = w * 0.11 if d is None else d
    hx, hz, hr = w * 0.215, h * 0.545, w * 0.062
    pocket = rrect(w * 0.70, h * 0.29, h * 0.145, 0, hz - h * 0.145, n=(2, 3, 5)[detail])
    # shell and sticker, both with the pocket cut out
    p.sheet(rrect(w, h, w * 0.045, n=(1, 2, 4)[detail]), body, t=d, mat=PLASTIC, holes=[pocket] if detail else (), bevel=w * 0.010)
    if detail == 2:
        p.sheet(rrect(w * 0.90, h * 0.70, w * 0.028, 0, h * 0.235, n=3), paper, t=0.10, mat=PAPER, holes=[offset(pocket, w * 0.006)], bevel=0.03).move(0, -0.10, 0)
    else:
        p.sheet(chamfer(w * 0.90, h * 0.70, w * 0.02, 0, h * 0.235), paper, t=0, mat=PAPER, holes=[offset(pocket, w * 0.006)]).move(0, -0.03, 0)
    f0 = -0.10 if detail == 2 else -0.03
    # behind the pocket: the tape on its reels
    dk = shade(body, 0.55)
    if detail:
        p._quad((-w * 0.36, d * 0.55, hz - h * 0.16), (w * 0.72, 0, 0), (0, 0, h * 0.32), dk, PLASTIC)
    else:
        p.decal(pocket, dk, PLASTIC, y=-0.02)
    for s, k in zip((-1, 1), pack):
        rr = hr * 1.25 + (w * 0.17 - hr * 1.25) * k
        lim = h * 0.142
        pts = [(min(q[0], w * 0.335) if s > 0 else max(q[0], -w * 0.335), max(hz - lim, min(hz + lim, q[1]))) for q in circle(rr, (12, 16, 28)[detail], s * hx, hz)]
        p.sheet(_dedupe(pts), TAPE_, t=0, mat=PLASTIC).move(0, d * 0.42 if detail else -0.04, 0)
        if detail == 2:
            hub(p, s * hx, hz, hr, d * 0.20, shade(paper, 1.15), room, ring, deep=min(0.6, d * 0.35))
        else:
            y = d * 0.40 if detail else -0.07
            p.sheet(circle(hr * 1.25, 14, s * hx, hz), shade(paper, 1.15), t=0, mat=PLASTIC).move(0, y, 0)
            p.sheet(cog(hr * 0.95, 6, hr * 0.42, s * hx, hz) if detail else circle(hr * 0.7, 6, s * hx, hz), INK, t=0, mat=PLASTIC).move(0, y - 0.03, 0)
    # stripes, title, feet
    z0 = h * 0.255
    p.decal(rect(w * 0.90, h * 0.055, 0, z0), stripes[0], PAPER, y=f0 - 0.03)
    p.decal(rect(w * 0.90, h * 0.022, 0, z0 + h * 0.070), stripes[1], PAPER, y=f0 - 0.03)
    if title:
        snippet(p, title, (0.03, 0.253, 0.97, 0.667), 0, h * 0.815, h * 0.185, f0 - 0.04, 0, paper)
    if side and detail == 2:
        p.sheet(circle(w * 0.026, 14, -w * 0.395, h * 0.83), stripes[0], t=0, mat=PAPER).move(0, f0 - 0.03, 0)
        p.text(side, w * 0.045, WHITE, 0.03, "BarlowCondensed-Bold", -w * 0.395, f0 - 0.06, h * 0.83 - w * 0.0145, res=1)
    trap = [(-w * 0.335, 0.02), (w * 0.335, 0.02), (w * 0.305, h * 0.20), (-w * 0.305, h * 0.20)]
    p.sheet(trap, shade(body, 1.22), t=w * 0.020, mat=PLASTIC, bevel=w * 0.006).move(0, -w * 0.020, 0)
    if detail == 2:
        for sx, sz in ((-0.465, 0.06), (0.465, 0.06), (-0.465, 0.94), (0.465, 0.94)):
            screw(p, sx * w, sz * h, w * 0.013, -0.02)
    return p.group(m)


def gap_board(p, w, h, color, gaps, y=0.0, t=0.7, mat=CARD, holes=(), patches=1):
    """A board with doorways cut up from its lower edge. gaps: outlines that start at the right foot and end at the left one, left to right."""
    o = [(-w / 2, 0.0)]
    for g in gaps:
        o += [(q[0], max(q[1], 0.0)) for q in reversed(g)]
    o += [(w / 2, 0.0), (w / 2, h), (-w / 2, h)]
    p.sheet(o, color, t=t, mat=mat, holes=holes).move(0, y, 0)
    for k in range(patches):
        s = p.rng.uniform(1.4, 2.2)
        patch(p, p.rng.choice((-1, 1)) * (w / 2 - s), h - s * p.rng.uniform(0.9, 1.6), s, color, y=y)
    return p


def _dedupe(pts, eps=1e-3):
    out = []
    for q in pts:
        if not out or (Vector(q) - Vector(out[-1])).length > eps:
            out.append(q)
    if (Vector(out[0]) - Vector(out[-1])).length <= eps:
        out.pop()
    return out


# --- ground floors -----------------------------------------------------------------------------------------------------------
def mx_jukebox():
    """A jukebox you walk into. The record turns upstairs, people turn downstairs."""
    p = Piece(101)
    w, h = 19, 15.5
    top, zc = h - LEDGE, 6.3
    U = lambda r, n=18: [(r, 0.0)] + arc(r, 0, 180, n, 0, zc) + [(-r, 0.0)]
    gap_board(p, w - 0.1, top, PLUM, [U(5.95)], patches=0)
    case(p, w, 8, top, PLUM)
    # the arch: a dark band, three tubes, chrome ribs
    p.sheet(U(7.55) + U(5.75)[::-1], SOOT, t=1.0, mat=PLASTIC, bevel=0.14).move(0, -1.0, 0)
    for r, c in ((7.14, MAG), (6.64, VIO), (6.14, BLU)):
        p.neon([(r, 0.9)] + arc(r, 0, 180, 14, 0, zc) + [(-r, 0.9)], c, r=0.13, y=-1.28, glow=4.0)
    for a in (0, 36, 72, 108, 144, 180):
        p.sheet(shift(rect(2.05, 0.5, 6.64, -0.25), 0, zc, 1, a), STEEL, t=0.55, mat=TIN, bevel=0.1).move(0, -1.55, 0)
    for s in (-1, 1):
        p.box(2.3, 1.9, 0.9, STEEL, mat=TIN).move(s * 6.64, -0.75, 0)
        p.box(2.0, 1.7, 0.25, shade(STEEL, 0.7), mat=TIN).move(s * 6.64, -0.75, 0.9)
    # upstairs: the record case, warm as a radio
    p._quad((-6.2, 3.2, 5.2), (12.4, 0, 0), (0, 0, 8.6), "#d08a4a", WOOD)
    p._quad((-6.0, 0.7, 6.3), (12.0, 0, 0), (0, 2.5, 0), "#7a4a32", WOOD)
    record(p, 0.2, 9.35, 2.75, y=1.2, label="disc_b", paper=MAG, n=24, ridges=1)
    p.neon(arc(4.9, 8, 172, 12, 0, zc), WARM, r=0.13, y=2.6, glow=6)
    for s in (-1, 1):
        for i in range(4):
            m = p.mark()
            p.box(0.26, 1.7, 3.4 - 0.5 * i, (MILK, BLU, "#d8a13c", MAG, NIGHT, MILK, VIO, "#c9604a")[i + 2 * (s + 1)], mat=PAPER)
            p.group(m).turn(s * (4 + 2 * i), "Y").move(s * (3.6 + 0.52 * i), 1.9, 6.3)
    cable(p, [(4.3, 1.1, 6.4), (4.4, 0.9, 9.4), (3.5, 0.7, 10.1), (1.7, 0.9, 9.9)], 0.13, STEEL, 5, 3)
    # the shelf where one chooses
    p.box(11.6, 2.0, 1.75, GRAPH, mat=PLASTIC, bottom=True).move(0, -0.2, 4.6)
    sign(p, "PLAY", 0, 4.95, 1.05, WARM, y=-1.32, r=0.075)
    for s in (-1, 1):
        for i in range(4):
            p.box(0.62, 0.34, 0.42, (MILK, MAG, MILK, BLU)[i], mat=PLASTIC, bottom=True).move(s * (2.35 + 0.95 * i), -1.3, 5.45)
            p.box(0.62, 0.34, 0.42, MILK, mat=PLASTIC, bottom=True).move(s * (2.35 + 0.95 * i), -1.3, 4.85)
    # downstairs: the hall
    p._quad((-5.9, 4.4, 0), (11.8, 0, 0), (0, 0, 4.8), "#4a2350", CARD)
    p.panel(5.2, 4.1, WINDOW, "#ff86b8", 0, 4.3, 0, ((3, 0), (5, 0), (5, 1), (3, 1)))
    for s in (-1, 1):
        p.sheet(rect(3.3, 4.7, s * 4.2, 0), NIGHT, t=0.4, holes=[circle(1.27, 14, s * 4.2, 2.9)]).move(0, -0.2, 0)
        speaker(p, s * 4.2, 2.9, 1.28, y=-0.2, n=12, cap_=(MAG, None, BLU)[s + 1], screws=0)
        p.box(0.4, 4.2, 4.7, shade(NIGHT, 0.7)).move(s * 2.6, 2.3, 0)
        for x in (2.1, 5.4):
            p.stick((s * x, -3.0, 0), (s * x, -3.0, 1.25), 0.10, BRASS, 5, TIN)
            p.ball(0.19, BRASS, 5, 3, TIN).move(s * x, -3.0, 1.35)
        p.cable((s * 2.1, -3.0, 1.15), (s * 5.4, -3.0, 1.15), 0.45, 0.09, MAG, 5)
    p._quad((-1.8, -3.9, 0.04), (3.6, 0, 0), (0, 8.2, 0), "#a02468", KNIT)
    for s in (-1, 1):
        port(p, s * 8.3, 12.0, 0.72, (WARM, None, "#8fd4ff")[s + 1], n=12)
    ledge(p, w, 8.4, h, K, 1.1)
    return shims(p, w + 1.6)


def mx_shop():
    """The record shop. A light in the window, crates on the pavement, a cat that knows every B-side."""
    p = Piece(102)
    w, h = 23, 13.5
    top = h - LEDGE
    wx, wz, ww, wh = -4.0, 1.5, 12.0, 5.6
    dx, dw, dh = 6.9, 3.6, 6.2
    gap_board(p, w - 0.1, top, NIGHT, [[(dx + dw / 2, 0), (dx + dw / 2, dh), (dx - dw / 2, dh), (dx - dw / 2, 0)]], holes=[rect(ww, wh, wx, wz)], patches=0)
    patch(p, 1.6, 9.9, 1.7, NIGHT)
    case(p, w, 8, top, NIGHT)
    # the window and what is in it
    p._quad((wx - ww / 2, 3.0, wz), (ww, 0, 0), (0, 0, wh), "#c08a58", WOOD)
    p._quad((wx - ww / 2, 0.7, wz), (ww, 0, 0), (0, 2.3, 0), "#7a4a32", WOOD)
    for s in (-1, 1):
        p._quad((wx + s * ww / 2, 0.7 if s < 0 else 3.0, wz), (0, 2.3 if s < 0 else -2.3, 0), (0, 0, wh), "#8f5f3c", WOOD)
    for i, a in enumerate(("album_a", "album_c", "album_b", "album_d", "album_a")):
        x = wx - 4.5 + i * 2.25
        p.sheet(rect(1.95, 1.95, x, wz + 3.1), MILK, t=0.12, mat=PAPER, bevel=0).move(0, 2.7, 0)
        p.printed(a, x, wz + 4.07, 1.9, 2.66, 0, MILK)
    record(p, wx - 3.7, wz + 1.75, 1.6, y=1.5, label="disc_c", paper=BLU, n=24, ridges=2, t=0.2)
    p.box(3.0, 1.5, 1.1, MILK, mat=PAPER).move(wx + 0.2, 1.9, wz)
    turned(p, [(1.15, 0.0), (1.15, -0.2, "#3b3448", PLASTIC), (0.4, -0.2, VINYL, PLASTIC), (0, -0.2, MAG, PAPER)], 18).turn(-90, "X").move(wx + 0.1, 1.9, wz + 1.12)
    cat(p, wx + 3.9, wz, 1.2, 1.15)
    p.neon([(wx - 5.4, wz + wh - 0.35), (wx + 5.4, wz + wh - 0.35)], WARM, r=0.11, y=1.1, glow=5)
    o, i_ = rect(ww + 1.1, wh + 1.1, wx, wz - 0.55), rect(ww, wh, wx, wz)
    p.sheet(o, MILK, t=0.4, holes=[i_], mat=PAPER, bevel=0.1).move(0, -0.4, 0)
    for x in (-2.0, 2.0):
        p.box(0.24, 0.3, wh, MILK, mat=PAPER).move(wx + x, -0.2, wz)
    p.box(ww + 2.0, 1.2, 0.35, MILK, mat=PAPER, bottom=True).move(wx, -0.7, wz - 0.75)
    awning(p, wx, wz + wh + 1.5, ww + 1.4, 2.6, 1.15, KNIT, MILK, 0, stripes=10, alt="#c02c78")
    # the door
    p.panel(dw, dh, WINDOW, WARM, dx, 1.6, 0, ((11, 0), (12, 0), (12, 1), (11, 1)))
    for s in (-1, 1):
        p.box(0.3, 1.6, dh, shade(NIGHT, 0.6)).move(dx + s * dw / 2, 0.8, 0)
        p.box(0.45, 0.5, dh + 0.4, MILK, mat=PAPER).move(dx + s * (dw / 2 + 0.15), -0.15, 0)
    p.box(dw + 1.3, 0.7, 0.5, MILK, mat=PAPER, bottom=True).move(dx, -0.2, dh)
    p.box(0.16, 0.16, dh, MILK, mat=PAPER).move(dx, 1.4, 0)
    p.box(dw + 1.6, 1.8, 0.32, K, mat=CARD).move(dx, -0.6, 0)
    # over the door
    record(p, dx, 9.3, 2.0, y=-0.55, label="disc_a", paper=MAG, n=28, ridges=3)
    p.neon(circle(2.32, 22, dx, 9.3), BLU, r=0.12, y=-0.35, closed=True, glow=5.5)
    sign(p, "VINYL", wx - 1.0, 9.4, 2.1, MAG, y=-0.3, r=0.12)
    # crates to dig through
    for x, y, c, pics in ((wx - 4.4, -2.7, "#b07a48", ("album_b", "album_d")), (wx + 4.9, -2.6, "#96603a", ("album_c", "album_a"))):
        for j, a in enumerate(pics):
            m = p.mark()
            p.sheet(rect(1.7, 1.7), MILK, t=0.10, mat=PAPER, bevel=0)
            p.printed(a, 0, 0.85, 1.66, -0.03, 0, MILK)
            p.group(m).turn(-10 + 6 * j, "X").turn(4 - 9 * j, "Y").move(x - 0.12 + 0.2 * j, y + 0.35 * j, 0.75)
        p.box(2.1, 1.5, 1.35, c, mat=WOOD).move(x, y + 0.2, 0)
        for z in (0.42, 0.86):
            p.decal(rect(2.1, 0.07, x, z), shade(c, 0.4), WOOD, y=y - 0.58)
    plant(p, dx + 3.2, 0, -1.3, 1.25, MAG)
    ledge(p, w, 8.4, h, K, 1.1)
    return shims(p, w + 1.4, colors=(K, NIGHT, K, "#a02468"))


def mx_club():
    """The club. You go in through the loudspeaker, and come out when it is light."""
    p = Piece(103)
    w, h = 20, 14
    top = h - LEDGE
    x, z, r = -3.4, 5.5, 4.55
    base = "#c39a66"                                               # the only house here that never got painted
    boards(p, w, top, base, 1, holes=[circle(r * 0.99, 26, x, z)], back=0, patches=1)
    case(p, w, 8, top, base)
    # the door: frame, paper cone, and a hole where the dust cap was
    turned(p, [(r * 1.12, 0.05), (r * 1.12, -0.42, shade(SOOT, 0.8), PLASTIC), (r * 1.08, -0.55, shade(SOOT, 1.7), PLASTIC), (r * 0.985, -0.55, SOOT, PLASTIC), (r * 0.965, -0.1, shade(SOOT, 0.7), PLASTIC),
               (r * 0.62, 2.0, CONE, CARD), (r * 0.60, 1.95, shade(CONE, 1.35), CARD), (r * 0.575, 2.3, shade(CONE, 0.6), CARD), (r * 0.575, 2.9, shade(CONE, 0.4), CARD)], 28, x, z)
    p.panel(5.6, 5.6, WINDOW, "#ff6fb4", x, 2.9, z - 2.8, ((70, 0), (72, 0), (72, 1), (70, 1)))
    p.neon(circle(r * 1.2, 30, x, z), MAG, r=0.15, y=-0.3, closed=True, glow=6)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        screw(p, x + math.cos(a) * r * 1.03, z + math.sin(a) * r * 1.03, 0.22, -0.55)
    for i in range(3):                                             # steps
        p.slab(5.6 - 0.8 * i, 3.4 - 0.9 * i, 0.75, (K, MILK, K)[i], layers=1, joints=False, bottom=False).move(x, -3.5 + 0.9 * i, 0.75 * i)
    # beside it: the name, the till, what is on tonight
    sign(p, "LOUD", 5.9, 9.0, 2.5, VIO, y=-0.35, r=0.15, glow=6)
    pane(p, 7.4, 3.0, 2.7, 2.4, WARM, sill=True)
    p.sheet(rect(3.3, 0.5, 7.4, 6.2), SOOT, t=1.0, mat=PLASTIC, bevel=0.1).move(0, -1.0, 0)
    eq(p, 7.4, 6.24, 3.0, 0.42, 9, -1.04)
    p.printed("poster_ear", 3.7, 4.3, 2.7, -0.04, -4, base)
    for q in (3.0, 5.6):
        p.stick((q, -3.0, 0), (q, -3.0, 1.25), 0.10, BRASS, 5, TIN)
        p.ball(0.19, BRASS, 5, 3, TIN).move(q, -3.0, 1.35)
    p.cable((3.0, -3.0, 1.15), (5.6, -3.0, 1.15), 0.4, 0.09, MAG, 5)
    p.cable((5.6, -3.0, 1.15), (9.2, -1.0, 1.3), 0.4, 0.09, MAG, 5)
    cat(p, 8.6, 0, -2.2, 0.95)
    corners(p, w, top, at=((-1, 1), (1, 1)))
    ledge(p, w, 8.4, h, K, 1.1)
    return shims(p, w + 1.6, colors=(PLUM, K, MILK, K))


# --- storeys --------------------------------------------------------------------------------------------------------------------
def mx_wall():
    """A wall of speakers. The paper cones go in deep; somebody has moved into the bass port."""
    p = Piece(110)
    w, h = 20, 17
    top = h - LEDGE
    big, mid, small, duct = (-3.7, 5.85, 4.7), (6.0, 11.3, 2.7), (6.3, 5.6, 1.25), (-7.0, 13.25, 1.1)
    boards(p, w, top, PLUM, 1, holes=[circle(r * 0.99, n, x, z) for (x, z, r), n in ((big, 30), (mid, 22), (small, 14))], back=0, patches=2)
    case(p, w, 8, top, PLUM)
    speaker(p, *big, n=30, cap_=MAG, ring=MAG, screws=6)
    speaker(p, *mid, n=22, cone=shade(CONE, 1.12), cap_=VIO, ring=BLU, screws=6)
    speaker(p, *small, n=14, cone=GRAPH, deep=0.3, screws=0)
    port(p, *duct, n=16)
    corners(p, w, top)
    # home
    pane(p, 6.3, 0.9, 2.7, 2.5, "#ff9f6a")
    balcony(p, -7.0, 11.4, 3.6, green=1)
    cat(p, -8.0, 11.4, -1.2, 0.75)
    p.printed("vu_meter", 1.2, 13.4, 1.7, -0.04, -4, PLUM)
    ledge(p, w, 8.2, h, K)
    return p


def mx_cassette():
    """Side A, standing on its edge. Two families, one tape."""
    p = Piece(111)
    w = 21.0
    h = w * 0.64 + LEDGE
    cassette(p, w, d=1.8)
    case(p, w - 1.0, 7.0, w * 0.64 - 0.6, SOOT, y=1.6, mat=PLASTIC, dim=1.0)
    # a porch where the tape comes out
    for x in (-3.6, 0, 3.6):
        pane(p, x, 0.75, 1.9, 1.45, WARM if x else "#8fd4ff", y=-0.42, sill=False)
    # between the hubs: how much is left
    p.sheet(rrect(5.4, 2.5, 0.35, 0, 6.05), GRAPH, t=0.2, mat=PLASTIC, holes=[rrect(4.7, 1.8, 0.25, 0, 6.40)], bevel=0.06).move(0, -0.05, 0)
    p.panel(4.7, 1.8, SCREEN, VIO, 0, 0.12, 6.40, "unit")
    p.neon([(-9.2, 13.05), (9.2, 13.05)], MAG, r=0.16, y=-0.25)
    clips(p, [(-6, 13.05), (0, 13.05), (6, 13.05)], y=-0.1)
    ledge(p, w - 1.0, 8.2, h, K)
    return p


def mx_boombox():
    """A boombox with its handle up. The roof terrace is under the handle."""
    p = Piece(113)
    w, h, b = 23, 17.5, 11.2
    sp = 3.45
    holes = [circle(sp * 0.99, 24, s * 7.55, 4.55) for s in (-1, 1)]
    face = "#8d87a6"
    boards(p, w, b, face, 1, holes=holes, back=0, patches=0, mat=TIN)
    case(p, w, 8, b, NIGHT)
    p._quad((-w / 2, 0.6, b), (w, 0, 0), (0, 8, 0), PLUM, WOOD)
    for s in (-1, 1):
        speaker(p, s * 7.55, 4.55, sp, n=21, cap_=(MAG, None, BLU)[s + 1], cone=CONE, ring=(MAG, None, BLU)[s + 1], screws=6)
    # tape bay
    p.sheet(rrect(7.0, 5.2, 0.5, 0, 1.55), SOOT, t=0.5, mat=PLASTIC, bevel=0.12).move(0, -0.45, 0)
    m = p.mark()
    cassette(p, 5.6, paper="#e8b04c", stripes=(VIO, MAG), detail=1, d=0.3, side=None, title="tape_b")
    p.group(m).move(0, -0.80, 2.35)
    for i in range(6):
        p.box(0.92, 0.7, 0.55, (REDN if i == 0 else MILK), mat=PLASTIC, bottom=True).move(-2.75 + i * 1.1, -0.45, 0.6)
    # dial and equaliser
    p.sheet(rrect(w - 1.6, 2.3, 0.3, 0, 8.35), SOOT, t=0.3, mat=PLASTIC, bevel=0.08).move(0, -0.3, 0)
    eq(p, -1.0, 8.65, 7.4, 1.7, 12, -0.34)
    for i in range(13):
        p.decal(rect(0.10, 0.9 if i % 3 == 0 else 0.5, -10.2 + i * 0.42, 9.0), MILK, PAPER, y=-0.33)
    p.box(0.16, 0.1, 1.9, MAG, mat=NEON).move(-7.4, -0.38, 8.55)
    knob(p, 4.4, 9.5, 0.78, -0.3, MILK, deg=50, mark=SOOT)
    knob(p, 6.7, 9.5, 0.78, -0.3, MILK, deg=-20, mark=SOOT)
    knob(p, 9.0, 9.5, 0.78, -0.3, MAG, deg=110)
    # handle
    for s in (-1, 1):
        o = [(s * 10.6, b - 1.2), (s * 8.9, b - 1.2), (s * 8.9, h - LEDGE), (s * 10.6, h - LEDGE)]
        p.sheet(o[::-s], SOOT, t=2.6, mat=PLASTIC, bevel=0.2).move(0, -0.4, 0)
        screw(p, s * 9.75, b - 0.35, 0.42, -0.4)
        p.neon([(s * 9.75, b + 0.8), (s * 9.75, h - LEDGE - 0.4)], VIO, r=0.12, y=-0.6)
    # up there
    fence(p, -8.6, 8.6, b, 0.3)
    lights(p, (-8.9, 0.9, h - LEDGE - 0.4), (8.9, 0.9, h - LEDGE - 0.4), 1.0, (MAG, BLU, WARM), 9, 0.17)
    plant(p, -7.6, b, 1.2, 1.1, MAG)
    plant(p, 6.9, b, 1.2, 1.3, BLU, "#7a5bd0")
    cat(p, 2.2, b, 1.0, 0.95, flip=-1)
    p.stick((8.0, 5.5, b), (14.6, 5.5, b + 5.7), 0.16, STEEL, 6, TIN, r2=0.08)
    dot(p, 14.7, b + 5.8, 0.24, REDN, 5.5)
    ledge(p, w - 3.0, 7.6, h, K)
    return p


def mx_vinyl():
    """Four records and a spindle: a pagoda with a light under every eave."""
    p = Piece(112)
    cy = 6.3
    z = 0.0
    tones = ((10.3, VINYL, VINYL2, 7.0, NIGHT, (1, 1, 0, 1, 1, 1, 0, 1)), (9.2, "#a02468", "#c43a86", 6.3, PLUM, (1, 0, 1, 1, 0, 1, 1, 1)),
             (10.3, VINYL, VINYL2, 7.0, MILK, (0, 1, 1, 0, 1, 1, 0, 1)), (9.6, "#2f4aa0", "#4a68c8", 6.5, NIGHT, (1, 1, 1, 0, 1, 1, 1, 0)))
    for i, (R, c1, c2, r, wall, rooms) in enumerate(tones):
        n = 16
        last = i == len(tones) - 1
        # wall: parapet, a band of rooms, lintel
        spun(p, [(r, 0), (r, 1.15, wall, CARD), (r + 0.18, 1.2, shade(wall, 1.3), CARD), (r + 0.18, 1.42, shade(wall, 1.2), CARD), (r - 0.25, 1.45, shade(wall, 0.8), CARD)], n, 0, cy, z)
        spun(p, [(r - 0.25, 3.05, shade(wall, 0.6), CARD), (r + 0.1, 3.1, shade(wall, 0.7), CARD), (r + 0.1, 3.92, wall, CARD)], n, 0, cy, z)
        for k in range(8):
            a0, a1 = math.pi + math.pi * k / 8, math.pi + math.pi * (k + 1) / 8
            A, B = Vector((math.cos(a0) * (r - 0.25), cy + math.sin(a0) * (r - 0.25), z + 1.4)), Vector((math.cos(a1) * (r - 0.25), cy + math.sin(a1) * (r - 0.25), z + 1.4))
            if rooms[k]:
                u = p.rng.randint(0, 60)
                p._quad(A, B - A, (0, 0, 1.7), (WARM, "#ff8f5e", "#8fd4ff", WARM)[(k + i) % 4], WINDOW, uv=((u, 0), (u + 1, 0), (u + 1, 1), (u, 1)))
            else:
                p._quad(A, B - A, (0, 0, 1.7), shade(wall, 0.9), CARD)
            p.stick(A, A + Vector((0, 0, 1.7)), 0.16, shade(wall, 1.25), 5, WOOD)
        z += 3.7
        # the record: grooves below, a pressed rim that turns up, the label as a collar
        up = 0.0 if last else 0.45
        spun(p, [(r - 0.5, 0.1), (r + (R - r) * 0.52, 0.02 + up * 0.10, c1, PLASTIC), (r + (R - r) * 0.55, 0.13 + up * 0.14, c2, PLASTIC), (R * 0.985, 0.05 + up, c1, PLASTIC), (R, 0.15 + up, shade(c1, 1.6), PLASTIC),
                 (R, 0.40 + up, shade(c1, 1.3), PLASTIC), (R * 0.97, 0.52 + up, c2, PLASTIC), (r - 1.3, 0.55, c1, PLASTIC)] + ([(0, 0.60, MAG, PAPER)] if last else []), 28, 0, cy, z)
        for k in range(6):
            a = math.pi + math.pi * (k + 0.5) / 6
            x, y = math.cos(a) * R * 0.93, cy + math.sin(a) * R * 0.93
            p.stick((x, y, z + 0.1 + up * 0.8), (x, y, z - 0.35 + up * 0.8), 0.04, INK, 3, PLASTIC)
            dot(p, x, z - 0.55 + up * 0.8, 0.24, (MAG, BLU, VIO, MAG)[i], y, 4.5, ph=2.0 + (k % 4) / 4)
        z += 0.6
    return p


def mx_desk():
    """A mixing desk with six neighbours. Everybody lives as high as they are loud."""
    p = Piece(114)
    w, h = 23, 16
    top = h - LEDGE
    xs = [-8.4 + 3.36 * i for i in range(6)]
    lv = (5.7, 2.6, 6.9, 4.3, 1.5, 6.1)
    boards(p, 20.6, top, "#4a5fae", 1, holes=[rect(0.62, 8.2, x, 1.2) for x in xs], back=0, patches=0)
    case(p, w - 0.6, 8, top, NIGHT)
    p._quad((-10.2, 1.8, 0.0), (20.4, 0, 0), (0, 0, 11.4), "#0d0b16", CARD)     # as far as one can look up or down through a slot
    for s in (-1, 1):                                                     # wooden cheeks
        p.sheet(rect(1.5, top, s * 11.0), "#9a5f3a", t=1.6, mat=WOOD, bevel=0.14, turned=True).move(0, -0.9, 0)
        for z in (1.2, top - 1.2):
            screw(p, s * 11.0, z, 0.26, -0.9)
    for i, (x, z) in enumerate(zip(xs, lv)):
        if i:
            p.decal(rect(0.07, top - 0.8, x - 1.68, 0.4), shade(NIGHT, 0.45), PAPER, y=-0.03)
        for k in range(9):                                                # scale beside the slot
            p.decal(rect(0.55 if k % 4 == 0 else 0.32, 0.09, x - 0.85, 1.5 + k * 0.95), MILK, PAPER, y=-0.03)
        # the fader: a balcony
        c = (MILK, MAG, MILK, "#d8a13c", MILK, BLU)[i]
        p.panel(1.5, 2.15, WINDOW, (WARM, "#ff9f6a", "#8fd4ff", WARM, "#ff86b8", WARM)[i], x, -0.05, z + 1.0, ((i * 3, 0), (i * 3 + 1, 0), (i * 3 + 1, 1), (i * 3, 1)))
        p.sheet(rect(2.0, 2.55, x, z + 0.9), SOOT, t=0.24, mat=PLASTIC, holes=[rect(1.5, 2.15, x, z + 1.0)], bevel=0.05).move(0, -0.26, 0)
        p.box(2.75, 1.75, 1.0, c, mat=PLASTIC, bottom=True, taper=0.94).move(x, -0.9, z)
        p.decal(rect(2.62, 0.14, x, z + 0.45), INK if c == MILK else MILK, PAPER, y=-1.77)
        fence(p, x - 1.2, x + 1.2, z + 1.0, -1.6, 0.95, 0.8)
        # above: one knob, one meter, two switches
        knob(p, x - 0.62, 12.6, 0.72, 0, SOOT, deg=(-70, 35, 100, -20, 60, -120)[i], n=10)
        p.sheet(rect(1.15, 2.5, x + 0.80, 11.1), SOOT, t=0.18, mat=PLASTIC, bevel=0.05).move(0, -0.18, 0)
        eq(p, x + 0.80, 11.25, 0.85, 2.2, 2, -0.21)
        for k in range(2):
            p.box(0.55, 0.5, 0.42, (MAG, "#8d87a6")[(i + k) % 2], mat=PLASTIC, bottom=True).move(x - 0.95 + 0.7 * k, -0.2, 10.7)
    plant(p, xs[0] + 0.85, lv[0] + 1.0, -1.1, 0.7, MAG)
    plant(p, xs[3] - 0.8, lv[3] + 1.0, -1.1, 0.8, BLU, "#7a5bd0")
    cat(p, xs[4] - 0.35, lv[4] + 1.0, -1.15, 0.8)
    laundry(p, (xs[1] + 1.3, -1.4, lv[1] + 2.1), (xs[2] - 1.4, -1.4, lv[2] + 0.6), 0.25, 5)
    p.neon([(-10.0, 10.05), (10.0, 10.05)], VIO, r=0.13, y=-0.32, glow=6)
    clips(p, [(-6.7, 10.05), (0.0, 10.05), (6.7, 10.05)], y=-0.12)
    ledge_keys(p, w, 8.4, h)
    return p


def mx_turntable():
    """The terrace: a turntable tipped towards the evening sun, tables in front, two plugs hold the roof."""
    p = Piece(115)
    w, h = 23, 15
    pl = 2.5
    p.sheet(rect(w, pl), "#9a5f3a", t=0.8, mat=WOOD, bevel=0.12)
    p.box(w - 0.4, 7.4, pl, "#6e4029", mat=WOOD, side="#7d4a30", top="#5c4a78").move(0, 4.4, 0)
    p.box(w - 3.0, 0.3, 0.3, INK, mat=PLASTIC).move(0, -0.02, 0)
    p.sheet(rrect(3.0, 1.1, 0.3, 8.6, 0.75, n=2), SOOT, t=0.3, mat=PLASTIC, bevel=0.08).move(0, -0.3, 0)
    dot(p, 7.7, 1.3, 0.26, MAG, -0.36)
    p.text("33  45", 0.95, MILK, 0.0, "BarlowCondensed-Bold", 9.05, -0.33, 0.98, res=1)
    knob(p, -9.4, 1.3, 0.72, 0, "#8d87a6", deg=30, n=12, mark=INK)
    p.decal(rect(6.0, 0.16, -4.2, 1.2), INK, PLASTIC, y=-0.03)
    p.box(0.9, 0.6, 0.8, MILK, mat=PLASTIC, bottom=True).move(-3.0, -0.25, 0.88)
    # the platter, leaning back
    m = p.mark()
    turned(p, [(6.1, 1.1), (6.1, 0.35, "#8d87a6", TIN), (5.95, 0.2, "#c3bfcf", TIN), (5.75, 0.2, "#8d87a6", TIN), (5.75, 0.05, INK, PLASTIC)], 32)
    record(p, 0, 0, 5.75, y=0.0, label="disc_a", paper=MAG, n=30, ridges=3, t=0.2)
    p.group(m).turn(-32, "X").move(-2.2, 4.4, 8.0)
    for s in (-1, 1):
        p.stick((-2.2 + s * 3.0, 3.0, pl), (-2.2 + s * 3.0, 6.4, 8.4), 0.35, "#6e4029", 6, WOOD)
    # tone arm: weight, bearing, tube, head with its little lamp
    p.tube(1.15, 0.9, SOOT, 12, mat=PLASTIC).move(6.9, 3.2, pl)
    p.tube(0.55, 6.1, "#c3bfcf", 8, mat=TIN).move(6.9, 3.2, pl + 0.9)
    p.tube(0.9, 1.0, SOOT, 12, mat=PLASTIC).move(6.9, 3.2, pl + 6.7)
    cable(p, [(9.0, 3.3, pl + 8.15), (6.9, 3.0, pl + 7.4), (3.6, 2.6, pl + 6.9), (0.9, 3.3, pl + 5.1)], 0.24, "#c3bfcf", 6, 3)
    m = p.mark()
    p.tube(0.62, 1.5, SOOT, 12, mat=PLASTIC).turn(90, "Y")
    p.tube(0.66, 0.25, "#c3bfcf", 12, mat=TIN).turn(90, "Y").move(0.4, 0, 0)
    p.group(m).turn(-20, "Y").move(8.2, 3.25, pl + 7.85)
    p.box(1.1, 0.7, 1.9, SOOT, mat=PLASTIC, bottom=True).turn(28, "Y").move(0.6, 3.1, pl + 3.8)
    dot(p, 0.35, pl + 4.0, 0.2, "#ffd9a0", 2.7, 7)
    # two plugs hold the roof up
    for s, c in ((-1, BLU), (1, MAG)):
        m = p.mark()
        jack(p, h - LEDGE - pl, 0.95, c, 10, tip=False)
        p.group(m).move(s * 10.3, 1.0, pl)
        p.stick((s * 10.0, 6.6, pl), (s * 10.0, 6.6, h - LEDGE), 0.3, "#5c4a78", 5, CARD)
    fence(p, -9.2, 9.2, pl, -0.0, 1.05, 1.55)
    # tables
    for x, c in ((-7.9, BLU), (4.1, MAG)):
        p.tube(0.75, 0.10, MILK, 10, mat=PLASTIC).move(x, 1.1, pl + 1.0)
        p.stick((x, 1.1, pl), (x, 1.1, pl + 2.9), 0.07, STEEL, 4, TIN)
        spun(p, [(1.7, 0.0), (0.9, 0.55, c, KNIT), (0.0, 0.9, shade(c, 1.2), KNIT)], 10, x, 1.1, pl + 2.6)
        for s in (-1, 1):
            p.box(0.55, 0.55, 0.62, "#c98f4e", mat=WOOD).move(x + s * 1.35, 1.2, pl)
    lights(p, (-9.3, 0.2, h - LEDGE - 0.5), (9.3, 0.2, h - LEDGE - 0.5), 1.3, (MAG, WARM, BLU), 10, 0.17)
    ledge(p, w - 1.4, 8.0, h, K)
    return p


def mx_radio():
    """The old wireless. Three rooms behind the dial; the washing hangs from knob to knob."""
    p = Piece(116)
    w, h = 20, 14.5
    b = h - LEDGE
    c = "#9a5836"
    grille, dial = rrect(7.6, 7.6, 0.9, -4.9, 3.9), arc(4.0, 0, 180, 18, 4.7, 7.0) + [(0.7, 6.4), (8.7, 6.4)]
    p.sheet(rrect(w, b, 1.3, n=4), c, t=1.1, mat=WOOD, holes=[grille, dial], bevel=0.18)
    case(p, w - 0.4, 7.0, b - 0.6, "#6e3d26", y=1.0, mat=WOOD, dim=1.0)
    # cloth with something breathing behind it
    p._quad((-8.9, 1.0, 3.7), (8.0, 0, 0), (0, 0, 8.0), "#d2a052", KNIT)
    p.sheet(circle(2.9, 24, -4.9, 7.7), "#8f6428", t=0, mat=KNIT).move(0, 0.96, 0)
    p.sheet(circle(1.0, 14, -4.9, 7.7), MAG, t=0, mat=PULSE).move(0, 0.92, 0)
    for i in range(5):
        p.sheet(rrect(0.5, 7.7, 0.24, -7.9 + i * 1.5, 3.85, n=2), shade(c, 1.15), t=0.6, mat=WOOD, bevel=0.1, turned=True).move(0, 0.1, 0)
    p.band(offset(grille, 0.32), 0.16, BRASS, y=-0.03, mat=TIN)
    # the dial: three rooms, a scale, a needle of light
    m = p.mark()
    p.sheet([(4.7 + math.cos(a) * 4.25, 7.0 + math.sin(a) * 4.25) for a in [math.pi * i / 16 for i in range(17)]] + [(0.45, 6.0), (8.95, 6.0)], WARM, t=0, mat=WINDOW).move(0, 0.9, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = (20 + (l.vert.co.x - 0.45) / 8.5 * 3, (l.vert.co.z - 6.0) / 5.4)
    p.group(m)
    ring = arc(4.0, 0, 180, 18, 4.7, 7.0) + arc(3.05, 180, 0, 18, 4.7, 7.0)
    p.sheet(ring, MILK, t=0.12, mat=PAPER, bevel=0.03).move(0, 0.45, 0)
    for i in range(13):
        a = math.radians(12 + i * 13)
        p.decal(shift(rect(0.75 if i % 3 == 0 else 0.42, 0.10, 3.35 if i % 3 == 0 else 3.5, -0.05), 4.7, 7.0, 1, math.degrees(a)), INK, PAPER, y=0.42)
    a = math.radians(58)
    p.neon([(4.7 + math.cos(a) * 0.5, 7.0 + math.sin(a) * 0.5), (4.7 + math.cos(a) * 3.8, 7.0 + math.sin(a) * 3.8)], MAG, r=0.11, y=0.2, glow=5)
    p.sheet(circle(0.5, 12, 4.7, 7.0), BRASS, t=0.3, mat=TIN, bevel=0.08).move(0, -0.05, 0)
    p.band(offset(dial, 0.3), 0.16, BRASS, y=-0.03, mat=TIN)
    # knobs, washing, front door
    for x, d in ((2.4, -50), (7.0, 40)):
        knob(p, x, 3.6, 1.25, 0, SOOT, BRASS, d, 18, 0.62, INK)
    laundry(p, (3.2, -1.3, 3.7), (6.2, -1.3, 3.7), 0.18, 9)
    for x in (-7.6, -4.9, -2.2):
        pane(p, x, 1.15, 1.7, 1.5, WARM if x < -5 else "#ff9f6a", BRASS, sill=False)
    for s in (-1, 1):
        p.box(2.2, 6.0, 0.35, INK, mat=PLASTIC).move(s * 7.0, 3.4, 0)
    ledge_plain(p, w - 1.0, 8.0, h, "#b8784a")
    return p


def mx_reels():
    """Tape to tape. The big wheels are windows, the brown road runs from one to the other."""
    p = Piece(117)
    w, h = 23, 16
    top = h - LEDGE
    brown = "#8a5a3e"
    boards(p, w, top, "#8d87a6", 1, mat=TIN, holes=[circle(4.0, 24, s * 5.5, 9.3) for s in (-1, 1)], back=0, patches=0)
    case(p, w, 8, top, "#6a6484", mat=TIN)
    p.decal(rect(w - 0.4, 3.6, 0, 0.3), SOOT, PLASTIC, y=-0.03)
    for s, pack, glow in ((-1, 3.5, None), (1, 2.3, WARM)):
        x, z = s * 5.5, 9.3
        round_room(p, x, z, 4.1, "#ff9a5e", 0.9, 20) if glow else p.sheet(circle(4.1, 20, x, z), "#1a1424", t=0, mat=PLASTIC).move(0, 0.9, 0)
        turned(p, [(pack, 0.8), (pack, 0.0, shade(brown, 0.8), PLASTIC), (pack * 0.75, -0.08, brown, PLASTIC), (pack * 0.72, 0.0, shade(brown, 0.6), PLASTIC), (1.2, -0.06, brown, PLASTIC)], 26, x, z)
        holes = []
        for k in range(3):
            a0 = 90 + 120 * k
            holes.append(arc(3.55, a0 - 38, a0 + 38, 7, x, z) + arc(1.75, a0 + 28, a0 - 28, 4, x, z))
        p.sheet(circle(4.35, 32, x, z), MILK, t=0.22, mat=PLASTIC, holes=holes, bevel=0.08).move(0, -0.55, 0)
        p.sheet(circle(1.05, 14, x, z), SOOT, t=0.5, mat=PLASTIC, bevel=0.12).move(0, -1.0, 0)
        for k in range(3):
            a = math.radians(30 + 120 * k)
            screw(p, x + math.cos(a) * 0.62, z + math.sin(a) * 0.62, 0.2, -1.0)
        p.neon(circle(4.75, 22, x, z), (BLU, None, MAG)[s + 1], r=0.13, y=-0.3, closed=True, glow=5.5)
    # the tape: down, along the heads, up
    p.band([(-9.0, 8.4), (-8.25, 4.75), (-7.6, 3.75), (-6.9, 3.35), (-2.6, 3.0), (2.6, 3.0), (6.3, 3.35), (7.3, 3.9), (7.75, 5.0), (7.85, 8.3)], 0.46, brown, y=-0.8, closed=False, mat=PLASTIC)
    for x, z in ((-7.4, 4.1), (6.95, 4.2)):
        turned(p, [(0.62, 0), (0.62, -1.0, "#c3bfcf", TIN), (0.5, -1.1, STEEL, TIN), (0, -1.1, shade(STEEL, 1.2), TIN)], 12, x, z)
    p.sheet(rrect(5.6, 2.2, 0.4, 0, 2.35, n=3), GRAPH, t=1.2, mat=PLASTIC, bevel=0.14).move(0, -1.2, 0)
    p.neon([(-2.2, 2.7), (2.2, 2.7)], VIO, r=0.10, y=-1.4)
    # meters and keys
    for s in (-1, 1):
        p.sheet(rrect(3.7, 2.1, 0.2, s * 8.3, 0.75, n=2), MILK, t=0.2, mat=PLASTIC, bevel=0.06).move(0, -0.25, 0)
        p.printed("vu_meter", s * 8.3, 1.8, 1.8, -0.29, 0, MILK)
    for i in range(5):
        p.box(1.0, 0.8, 0.75, REDN if i == 4 else MILK, mat=PLASTIC, bottom=True).move(-2.5 + i * 1.25, -0.35, 0.7)
    fence(p, -2.6, 2.6, 4.55, -0.95, 1.0, 1.3)
    cat(p, 0.4, 4.55, -0.6, 0.85)
    pane(p, 0, 11.6, 1.7, 1.7, WARM, MILK)
    ledge(p, w - 0.6, 8.4, h, K)
    return p


def mx_valves():
    """An amplifier with its lid off. Three glass houses that glow when the bass comes in."""
    p = Piece(118)
    w, h = 22, 15.5
    ch = 3.4
    p.sheet(rect(w, ch), "#8a3a78", t=0.7, mat=TIN, bevel=0.12)
    p.box(w - 0.4, 7.6, ch, "#6d2c60", mat=TIN, top="#4d4664").move(0, 4.4, 0)
    for i, x in enumerate((-8.6, -6.3, -4.0)):
        knob(p, x, 1.7, 0.78, 0, MILK, deg=(-60, 10, 95)[i], n=12, mark=INK)
    for x in (4.4, 6.6, 8.8):
        turned(p, [(0.8, 0.02), (0.8, -0.2, STEEL, TIN), (0.5, -0.2, shade(STEEL, 0.8), TIN), (0.45, 0.3, INK, PLASTIC), (0, 0.35, "#08070d", PLASTIC)], 12, x, 1.7)
    p.sheet(rrect(4.4, 1.7, 0.25, 0.1, 0.85, n=2), SOOT, t=0.2, mat=PLASTIC, bevel=0.05).move(0, -0.2, 0)
    eq(p, 0.1, 1.0, 4.0, 1.4, 8, -0.23)
    # transformers left and right carry the roof
    for s in (-1, 1):
        x = s * 9.0
        p.box(3.6, 6.0, h - LEDGE - ch, "#3f3a55", mat=TIN, side="#353048").move(x, 4.0, ch)
        for z in (ch + 0.3, h - LEDGE - 0.9):
            p.box(3.95, 6.3, 0.6, "#8d87a6", mat=TIN, bottom=True).move(x, 4.0, z)
        for k in range(2):
            pane(p, x, ch + 2.0 + 3.8 * k, 1.8, 1.7, (WARM, "#ff9f6a", "#8fd4ff", WARM)[k + s + 1], MILK, y=1.0)
    # the valves
    for i, x in enumerate((-4.6, 0.0, 4.6)):
        y = 2.9
        spun(p, [(2.0, 0), (2.0, 0.8, SOOT, PLASTIC), (1.55, 0.95, shade(SOOT, 1.6), PLASTIC), (1.45, 1.2, STEEL, TIN)], 14, x, y, ch)
        spun(p, [(1.12, 1.2), (1.12, 6.2, "#ff8a3a", PULSE)], 10, x, y, ch)
        for k in range(5):
            a = math.pi * (1.0 + k / 4)
            p.box(0.42, 0.16, 5.0, "#2b2638", mat=TIN).turn(math.degrees(a) + 90, "Z").move(x + math.cos(a) * 1.5, y + math.sin(a) * 1.5, ch + 1.2)
        for z in (1.2, 6.1):
            spun(p, [(1.2, z), (1.66, z, "#4d4664", TIN), (1.66, z + 0.26, "#8d87a6", TIN), (1.2, z + 0.26, "#4d4664", TIN)], 14, x, y, ch)
        spun(p, [(1.72, 6.36), (1.84, 7.0, "#6f62a8", PLASTIC), (1.55, 8.1, "#c3bfcf", TIN), (0.75, 8.85, "#dedae8", TIN), (0.28, 9.0, "#c3bfcf", TIN), (0.0, 9.6, STEEL, TIN)], 14, x, y, ch)
        p.halo(x, ch + 3.7, 4.0, "#ff7a2a", y - 1.9, n=10, power=0.8)
    fence(p, -6.9, 6.9, ch, 0.3, 1.05, 1.6)
    plant(p, 6.6, ch, 1.0, 0.9, MAG)
    lights(p, (-7.0, 0.8, h - LEDGE - 0.4), (7.0, 0.8, h - LEDGE - 0.4), 0.9, (MAG, BLU), 8, 0.16)
    ledge_plain(p, w - 0.4, 8.4, h, "#8d87a6", TIN)
    p.neon([(-w / 2 + 0.6, h - LEDGE + 0.30), (w / 2 - 0.6, h - LEDGE + 0.30)], MAG, r=0.12, y=-0.85, glow=6)
    return p


def mx_patch():
    """The exchange. Everybody is connected to everybody, some of them twice."""
    p = Piece(119)
    w, h = 20, 13
    top = h - LEDGE
    xs = [-7.75 + 3.1 * i for i in range(6)]
    boards(p, w, top, PLUM, 1, back=7.5, patches=1)
    corners(p, w, top)
    p.decal(rect(w - 1.6, 0.12, 0, 6.15), MILK, PAPER)
    rooms = {(1, 1): "#8fd4ff", (4, 0): WARM, (0, 0): "#ff9f6a", (5, 1): WARM}
    plugs = {(0, 1): MAG, (3, 0): MAG, (2, 1): BLU, (5, 0): BLU, (3, 1): "#d8a13c", (1, 0): "#d8a13c", (4, 1): "#e8e0f0", (2, 0): "#e8e0f0"}
    for i, x in enumerate(xs):
        for j, z in enumerate((3.6, 8.4)):
            if (i, j) in rooms:
                port(p, x, z, 0.86, rooms[(i, j)], n=14)
            else:
                turned(p, [(1.12, 0.02), (1.04, -0.32, STEEL, TIN), (0.66, -0.32, shade(STEEL, 0.9), TIN), (0, -0.1, INK, PLASTIC)], 12, x, z)
            p.decal(rect(1.7, 0.42, x, z + 1.45), MILK, PAPER, y=-0.03)
            p.decal(rect(1.1, 0.10, x - 0.1, z + 1.61), INK, PAPER, y=-0.06)
    for (i, j), c in plugs.items():
        x, z = xs[i], (3.6, 8.4)[j]
        turned(p, [(0.66, -0.05), (0.66, -2.0, c, PLASTIC), (0.42, -2.2, shade(c, 1.2), PLASTIC), (0.40, -2.75, shade(c, 0.8), PLASTIC), (0, -2.75, shade(c, 0.6), PLASTIC)], 10, x, z)
    for (a, b, c, sag) in (((0, 1), (3, 0), MAG, 3.2), ((2, 1), (5, 0), BLU, 3.4), ((3, 1), (1, 0), "#d8a13c", 2.6), ((4, 1), (2, 0), "#e8e0f0", 3.0)):
        A, B = (xs[a[0]], (3.6, 8.4)[a[1]]), (xs[b[0]], (3.6, 8.4)[b[1]])
        q = [(A[0], -2.7, A[1]), (A[0] + (B[0] - A[0]) * 0.03, -3.35, A[1] - 0.8)]
        for t in (0.25, 0.5, 0.75):
            low = A[1] + (B[1] - A[1]) * t - sag * 4 * t * (1 - t) * 0.72
            q.append((A[0] + (B[0] - A[0]) * t, -3.45 - 0.1 * (a[0] % 3), max(0.7, low)))
        q += [(B[0] - (B[0] - A[0]) * 0.03, -3.3, B[1] - 0.8), (B[0], -2.7, B[1])]
        cable(p, q, 0.24, c, 5, 2)
    for x, z in ((xs[1], 7.15), (xs[4], 2.35)):
        balcony(p, x, z, 2.7, d=1.5)
    eq(p, 0, 0.45, 11.0, 0.9, 22, -0.24)
    p.sheet(rrect(11.6, 1.3, 0.2, 0, 0.25, n=2), SOOT, t=0.2, mat=PLASTIC, bevel=0.05).move(0, -0.2, 0)
    ledge(p, w, 8.0, h, K)
    return p


def mx_knob():
    """One louder. The needle has been on eleven since the building was finished."""
    p = Piece(120)
    w, h = 18, 16
    top = h - LEDGE
    c = (0, 7.0)
    boards(p, w, top, "#c2ad86", 1, back=7.5, patches=1)
    corners(p, w, top)
    # twelve lamps, twelve numbers
    for i in range(12):
        a = math.radians(225 - 270 * i / 11)
        if i < 11:
            p.digits(i, c[0] + math.cos(a) * (6.75 if i != 10 else 7.0), c[1] + math.sin(a) * 6.5, 1.45, -0.04, "#c2ad86")
        dot(p, c[0] + math.cos(a) * 5.5, c[1] + math.sin(a) * 5.5, 0.27, (BLU if i < 5 else VIO if i < 9 else MAG), -0.12, 4.5, ph=0.1)
    a = math.radians(-45)
    sign(p, "11", c[0] + math.cos(a) * 7.15, c[1] + math.sin(a) * 6.6 - 0.9, 1.9, MAG, y=-0.35, r=0.13, glow=6)
    # the grip, cut like a cogwheel, and the flat on top of it
    p.sheet(circle(5.0, 30, *c), "#8d87a6", t=0.4, mat=TIN, bevel=0.12).move(0, -0.4, 0)
    p.sheet(cog(4.55, 20, 0.28, *c), SOOT, t=2.9, mat=PLASTIC, bevel=0.16).move(0, -3.3, 0)
    p.sheet(circle(3.95, 30, *c), "#6a5f8c", t=0.15, mat=PLASTIC, bevel=0.06, holes=[circle(0.62, 10, c[0] + math.cos(math.radians(q)) * 2.45, c[1] + math.sin(math.radians(q)) * 2.45) for q in range(15, 300, 60)]).move(0, -3.5, 0)
    for k, q in enumerate(range(15, 300, 60)):
        round_room(p, c[0] + math.cos(math.radians(q)) * 2.45, c[1] + math.sin(math.radians(q)) * 2.45, 0.63, (WARM, "#ff9f6a", "#8fd4ff")[k % 3], -3.4, 10)
    p.neon([(c[0] + math.cos(a) * 0.9, c[1] + math.sin(a) * 0.9), (c[0] + math.cos(a) * 4.0, c[1] + math.sin(a) * 4.0)], MAG, r=0.17, y=-3.72, glow=5)
    p.sheet(circle(0.7, 14, *c), "#c3bfcf", t=0.25, mat=TIN, bevel=0.08).move(0, -3.7, 0)
    pane(p, -6.9, 0.95, 1.8, 1.9, WARM)
    p.printed("lost_cat", 6.6, 12.6, 2.4, -0.04, 5, "#c2ad86")
    ledge(p, w, 8.0, h, K)
    return p


# --- crowns ---------------------------------------------------------------------------------------------------------------------
def mx_crown_dish():
    """A record bent into a dish. On quiet nights it hears the Moon."""
    p = Piece(131)
    boards(p, 13.0, 5.4, PLUM, 1, back=6.5, patches=1)
    corners(p, 13.0, 5.4, s=1.0)
    for i, x in enumerate((-4.1, 0, 4.1)):
        pane(p, x, 1.5, 2.1, 2.2, (WARM, "#8fd4ff", "#ff9f6a")[i], MILK)
    ledge(p, 13.0, 7.0, 6.7, K, h=1.3)
    cy = 4.6
    p.tube(0.7, 5.0, "#8d87a6", 8, mat=TIN).move(0, cy + 1.6, 6.7)
    p.tube(1.4, 0.7, "#c3bfcf", 12, mat=TIN).move(0, cy + 0.8, 6.7)
    for x in (-3.6, 3.6):
        p.stick((x, cy + 1.0, 6.7), (x * 0.4, cy + 3.0, 13.0), 0.3, "#d8a13c", 6, WOOD)
    fence(p, -6.4, 6.4, 6.7, -0.3, 1.05, 1.6)
    cat(p, 4.9, 6.7, 0.4, 0.9)
    # the dish
    R, deep = 8.3, 2.6
    y = lambda k: deep * (1 - k * k)
    prof = [(R, 0.45), (R, -0.02, shade(VINYL, 1.0), PLASTIC), (R * 0.985, -0.10, shade(VINYL, 2.4), PLASTIC), (R * 0.95, y(0.95), VINYL2, PLASTIC)]
    ks = [0.95 - 0.0843 * i for i in range(1, 8)]
    for i, k in enumerate(ks):
        prof.append((R * k, y(k) + (0.2 if i % 2 == 0 else 0.0), VINYL if i % 2 == 0 else VINYL2, PLASTIC))
    k = ks[-1]
    prof += [(R * k - 0.1, y(k) - 0.05, shade(MAG, 0.6), PAPER), (0, y(k), MAG, PAPER)]
    m = p.mark()
    turned(p, prof, 36)
    p.printed("disc_a", 0, 0, R * 0.66, y(k) - 0.12, 0, MAG)
    for a in (90, 210, 330):
        a = math.radians(a)
        p.stick((math.cos(a) * R * 0.96, 0.0, math.sin(a) * R * 0.96), (0, -3.6, 0), 0.13, "#c3bfcf", 5, TIN)
    turned(p, [(0.75, 1.3), (0.75, 0.2, SOOT, PLASTIC), (0.45, 0.0, shade(SOOT, 1.8), PLASTIC), (0, 0.0, REDN, NEON)], 12, 0, 0, -4.1)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        dot(p, math.cos(a) * R * 0.985, math.sin(a) * R * 0.985, 0.2, BLU, -0.2, 4.5, ph=2.0 + (i % 4) / 4)
    p.group(m).turn(-24, "X").turn(-20, "Z").move(0, cy - 0.4, 15.0)
    return p


def mx_crown_phones():
    """The block that would rather listen to its own music."""
    p = Piece(132)
    w, h = 12.6, 12.6
    p.sheet(rrect(w, h, 1.1, n=4), "#4a5fae", t=0.9, bevel=0.14)
    case(p, w - 0.3, 6.6, h - 1.0, NIGHT, y=0.8)
    p.box(w - 1.6, 6.4, 0.3, "#5c74c8").move(0, 4.2, h - 0.3)
    patch(p, 4.4, 10.8, 1.5, "#4a5fae", y=0)
    for s in (-1, 1):
        p.eye(s * 2.75, 7.7, 1.75, 0.0, iris=(MAG, BLU)[s > 0], n=22)
    # a mouth that sings along
    p.sheet(rrect(7.0, 2.3, 0.5, 0, 2.55, n=3), SOOT, t=0.3, mat=PLASTIC, bevel=0.08).move(0, -0.3, 0)
    eq(p, 0, 2.85, 6.2, 1.7, 12, -0.33)
    # who lives in the chin
    for x in (-4.6, 4.6):
        pane(p, x, 0.75, 1.3, 1.2, WARM, MILK, sill=False)
    # headphones
    zc, ro, ri = 7.0, 9.95, 8.75
    p.sheet(arc(ro, -4, 184, 24, 0, zc) + arc(ri, 184, -4, 24, 0, zc), SOOT, t=2.6, mat=PLASTIC, bevel=0.16).move(0, 1.9, 0)
    p.sheet(arc(ri - 0.02, 48, 132, 10, 0, zc) + arc(ri - 0.62, 130, 50, 10, 0, zc), "#a02468", t=2.2, mat=KNIT).move(0, 2.1, 0)
    p.neon(arc((ro + ri) / 2, 18, 162, 18, 0, zc), MAG, r=0.17, y=1.65)
    for s in (-1, 1):
        m = p.mark()
        spun(p, [(3.5, 0.0), (3.95, 0.35, "#a02468", KNIT), (3.95, 1.05, "#a02468", KNIT), (3.6, 1.35, shade("#a02468", 0.8), KNIT), (3.6, 1.5, INK, PLASTIC), (4.3, 1.55, SOOT, PLASTIC), (4.3, 2.5, SOOT, PLASTIC), (3.9, 2.95, shade(SOOT, 1.6), PLASTIC),
                 (2.7, 3.0, GRAPH, PLASTIC), (2.0, 3.15, MAG, PULSE), (0, 3.2, GRAPH, PLASTIC)], 19)
        p.group(m).turn(90 * s, "Y").move(s * 6.35, 3.4, zc)
        for k in range(3):
            a = math.radians(28 + 9 * k)
            screw(p, s * math.cos(a) * 9.35, zc + math.sin(a) * 9.35, 0.26, 1.9) if k != 1 else None
    cable(p, [(-8.2, 2.6, 2.9), (-8.4, 1.6, 1.4), (-7.3, 0.2, 0.6), (-6.2, -0.7, 1.7), (-5.6, -0.9, 0.5), (-4.6, -0.9, 0.25), (-2.0, -0.8, 0.22)], 0.24, MAG, 6, 3)
    return p


def mx_crown_reel():
    """The water tower: a reel of tape lying down, full of last summer."""
    p = Piece(133)
    cy, z0 = 4.2, 8.6
    br = "#6b4433"
    for x, y in ((-5.6, 0.9), (5.6, 0.9), (-4.6, 7.6), (4.6, 7.6)):
        p.stick((x, y, 0), (x * 0.86, cy + (y - cy) * 0.85, z0), 0.42, "#d8a13c", 6, WOOD)
        p.tube(0.75, 0.5, STEEL, 8, mat=TIN).move(x, y, 0)
    for s in (-1, 1):
        lolly(p, (-5.4 * s, 1.3), (4.9 * s, 6.9), 0.6, y=0.7 + 0.15 * s, bolt=False)
        screw(p, 5.3 * s, 1.45, 0.24, 0.5)
        screw(p, 4.8 * s, 6.75, 0.24, 0.5)
    # tank
    band = lambda r, z, c=br, mat=PLASTIC: (r, z, c, mat)
    spun(p, [(0.5, 0.0), band(8.0, 0.0, shade(MILK, 0.75)), band(8.15, 0.15, MILK), band(8.15, 0.45, MILK), band(6.4, 0.5, shade(MILK, 0.9)),
             band(6.4, 1.6), band(6.5, 1.66, shade(br, 1.8)), band(6.5, 2.9, shade(br, 1.25)), band(6.4, 2.96, shade(br, 0.7)), band(6.4, 4.3), band(6.5, 4.36, shade(br, 1.8)), band(6.5, 5.5, shade(br, 1.25)),
             band(8.0, 5.5, shade(MILK, 0.7)), band(8.15, 5.65, MILK), band(8.15, 5.95, MILK),
             band(7.0, 6.05, PLUM, CARD), band(1.3, 8.7, "#a02468", CARD), band(1.3, 9.5, SOOT, PLASTIC), band(1.7, 9.55, shade(SOOT, 1.6), PLASTIC), band(0, 10.6, "#a02468", CARD)], 28, 0, cy, z0)
    p.neon([(math.cos(a) * 7.5, cy + math.sin(a) * 7.5, z0 + 5.15) for a in [math.pi * (1 + i / 14) for i in range(15)]], MAG, r=0.15, glow=6)
    p.neon([(math.cos(a) * 7.0, cy + math.sin(a) * 7.0, z0 - 0.35) for a in [math.pi * (1 + i / 14) for i in range(15)]], BLU, r=0.13, glow=6)
    port(p, -1.6, z0 + 2.95, 1.05, WARM, n=14, y=cy - 6.42)
    port(p, 1.9, z0 + 2.95, 0.8, "#8fd4ff", n=12, y=cy - 6.36)
    # catwalk
    rail_ = []
    for i in range(13):
        a = math.pi * (1 + i / 12)
        x, y = math.cos(a) * 7.95, cy + math.sin(a) * 7.95
        p.box(0.12, 0.12, 1.15, "#b9b2c9", mat=TIN).move(x, y, z0 + 0.5)
        rail_.append((x, y, z0 + 1.62))
    p.wire(rail_, 0.09, "#c9c3d6", TIN, k=4)
    p.wire([(x, y, z - 0.55) for x, y, z in rail_], 0.06, "#c9c3d6", TIN, k=3)
    # ladder
    for s in (-0.42, 0.42):
        p.stick((3.0 + s, -0.6, 0), (3.0 + s, -2.6, z0 + 0.3), 0.09, "#c9c3d6", 4, TIN)
    for i in range(9):
        z = 0.7 + i * 0.92
        p.box(0.9, 0.09, 0.09, "#c9c3d6", mat=TIN).move(3.0, -0.6 - 2.0 * z / (z0 + 0.3), z)
    # the loose end
    pts = [(6.9 + 0.55 * math.sin(t * 1.15) + 0.10 * t, z0 + 0.35 - t * 1.05) for t in [i * 0.55 for i in range(14)]]
    p.band(pts, 0.5, shade(br, 1.3), y=0.9, closed=False, mat=PLASTIC)
    dot(p, 0, z0 + 10.85, 0.3, REDN, cy, 6)
    return p


def mx_crown_mast():
    """The mast. Every cloth the street could spare flies from it."""
    p = Piece(134)
    boards(p, 11.5, 4.5, "#4a5fae", 1, back=6.0, patches=1)
    pane(p, -3.4, 1.3, 2.2, 2.1, WARM, MILK)
    p.box(2.4, 0.3, 3.6, "#a02468", mat=WOOD).move(1.0, -0.1, 0)
    screw(p, 1.8, 1.8, 0.16, -0.25, BRASS)
    pane(p, 4.0, 1.3, 1.6, 2.1, "#8fd4ff", MILK)
    ledge(p, 11.5, 6.5, 5.7, K, h=1.2)
    z0, top = 5.7, 22.5
    y = 2.6
    at = lambda z, s: s * (3.4 - 2.9 * (z - z0) / (top - z0))
    for s in (-1, 1):
        p.stick((at(z0, s), y, z0), (at(top, s), y, top), 0.36, ("#d8a13c", "#c02c78")[s > 0], 6, WOOD)
    p.stick((0, 6.0, z0), (0, y + 0.3, top - 1), 0.3, "#6e4029", 5, WOOD)
    for i, z in enumerate((8.4, 11.2, 13.8, 16.2, 18.4, 20.2)):
        s = 1 if i % 2 else -1
        lolly(p, (at(z, s), z), (at(z + 1.9, -s), z + 1.9), 0.55, y=y - 0.7, t=0.25, bolt=False)
        screw(p, at(z, s), z, 0.17, y - 0.72)
    # loudhailers
    for s in (-1, 1):
        m = p.mark()
        turned(p, [(2.0, -2.6), (2.12, -2.9, shade(MAG, 0.6), PLASTIC), (1.95, -2.95, "#e0408c", PLASTIC), (0.75, -0.6, "#7a1c50", PLASTIC), (0.5, -0.1, INK, PLASTIC), (0.42, -1.0, STEEL, TIN), (0, -1.05, STEEL, TIN)], 16)
        turned(p, [(0.55, 0.2), (0.6, 0.0, SOOT, PLASTIC), (2.05, -2.85, "#a02468", PLASTIC)], 16)
        p.group(m).turn(48 * s, "Z").turn(-8, "X").move(s * 2.0, y - 0.8, 14.6)
    p.stick((0, y, top - 1.4), (0, y, top + 2.4), 0.14, "#c3bfcf", 5, TIN, r2=0.08)
    dot(p, 0, top + 2.6, 0.34, REDN, y, 7)
    p.neon([(-0.95, top - 0.9), (0.95, top - 0.9)], MAG, r=0.13, y=y - 0.5, glow=6)
    # flags
    cols = (("#d0307e", KNIT), ("#3f63a6", DENIM), (MILK, PAPER), ("#d8a13c", KNIT), ("#7d4796", CARD), (WHITE, TARTAN), ("#2fa59a", KNIT))
    k = 0
    for a, b, sag, n in (((0, y - 0.7, top - 0.4), (-11.4, 0.0, z0 + 0.4), 1.5, 9), ((0, y - 0.7, top - 0.4), (11.4, 0.0, z0 + 0.4), 1.3, 9), ((-0.4, y - 0.9, 17.5), (-6.3, -0.6, z0 + 0.2), 0.7, 6), ((0.4, y - 0.9, 17.5), (6.3, -0.6, z0 + 0.2), 0.7, 6)):
        P = hang_(a, b, sag, n)
        p.wire(P, 0.05, MILK, PAPER, k=3)
        for u, v in zip(P, P[1:]):
            c, mat = cols[k % len(cols)]
            k += 1
            q = u.lerp(v, 0.08)
            r = u.lerp(v, 0.92)
            p.poly([q, r, (q + r) / 2 + Vector((0.15 * (-1) ** k, -0.15, -1.75))], c, mat, both=True)
    for s in (-1, 1):
        p.stick((s * 5.6, 0.2, z0 - 0.6), (s * 11.5, 0.0, z0 + 0.5), 0.16, STEEL, 5, TIN)
    return p


def mx_crown_eq():
    """The skyline of the skyline: nine thin towers that go up and down with the song."""
    p = Piece(135)
    ledge(p, 21.6, 6.4, 1.6, K, h=1.6)
    hs = (5.4, 9.2, 12.8, 16.6, 11.6, 18.6, 14.2, 9.8, 6.4)
    n = len(hs)
    for i, hh in enumerate(hs):
        x = (i - (n - 1) / 2) * 2.42
        f = 0.35 * (i % 2)
        c = (SOOT, GRAPH)[i % 2]
        p.box(2.1, 4.6, hh, c, mat=PLASTIC, side=shade(c, 0.8), top="#6b5f8c").move(x, 2.5 + f, 1.6)
        p.panel(1.7, hh - 0.75, EQ, BLU, x, 0.17 + f, 2.0, ((i * 7, 0), (i * 7 + 2, 0), (i * 7 + 2, hh / 18.6), (i * 7, hh / 18.6)))
        p.neon([(x - 0.95, 1.6 + hh + 0.12), (x + 0.95, 1.6 + hh + 0.12)], (MAG, VIO)[i % 2], r=0.13, y=0.15 + f, glow=6.5)
    # somebody has to change the bulbs
    fence(p, -11.2, 11.2, 1.6, -0.55, 1.1, 1.75)
    cat(p, -8.3, 1.6, -0.25, 0.9)
    p.stick((9.75, 1.9, 8.0), (9.75, 1.9, 13.0), 0.10, STEEL, 5, TIN)
    dot(p, 9.75, 13.2, 0.24, REDN, 1.9, 6)
    return p


# --- the street ------------------------------------------------------------------------------------------------------------------
def deck_(kind, seed):
    """24 m of street: painted planks, a road of tape, a corrugated edge, and below it the wall where everything is plugged in."""
    p = Piece(seed)
    L = 24.0
    r = p.rng
    p.slab(L, 37, 1.9, K, layers=2, top="#4d4a86", bottom=False).move(0, -3, -1.9)
    # a kerb of piano keys, a road of tape
    p._quad((-L / 2, -2.75, 0.03), (L, 0, 0), (0, 1.6, 0), MILK, PAPER)
    for i in range(24):
        p._quad((-L / 2 + i + 0.97, -2.75, 0.05), (0.06, 0, 0), (0, 1.6, 0), INK, PAPER)
        if i % 7 in (0, 1, 3, 4, 5):
            p._quad((-L / 2 + i + 0.70, -2.15, 0.07), (0.60, 0, 0), (0, 1.0, 0), INK, PLASTIC)
    # the pavement is a dance floor; some tiles know the song
    n, t = 9, L / 9
    lit = {"a": {(1, 0): MAG, (4, 1): BLU, (7, 0): VIO}, "b": {(0, 1): VIO, (3, 0): BLU, (6, 1): MAG}, "c": {(2, 1): MAG, (5, 0): VIO, (8, 1): BLU}}[kind]
    for i in range(n):
        for j in range(2):
            c = lit.get((i, j))
            f = p._quad((-L / 2 + t * i + 0.06, -1.05 + 2.65 * j, 0.03), (t - 0.12, 0, 0), (0, 2.55, 0), shade(c, 0.42) if c else ("#5a4c8c", "#3a3162")[(i + j) % 2], PULSE if c else PLASTIC, 0.6)
            if c:
                for l in f.loops:
                    l[p.aux].uv = ((0.05, 0.20)[j], 0.5)            # kick in front, snare behind
    p._quad((-L / 2, 5.0, 0.03), (L, 0, 0), (0, 12.5, 0), TAPE_, PLASTIC, 0.8)
    for y, w_, c in ((5.0, 0.22, MILK), (6.6, 0.5, "#6a463a"), (9.4, 0.25, "#6a463a"), (15.2, 0.7, "#6a463a"), (17.2, 0.22, MILK)):
        p._quad((-L / 2, y, 0.05), (L, 0, 0), (0, w_, 0), c, PLASTIC if c != MILK else PAPER)
    for i in range(4):
        p._quad((-L / 2 + 1.0 + i * 6.0, 11.0, 0.05), (3.4, 0, 0), (0, 0.42, 0), MAG, PAPER)
    p.box(L, 0.9, 0.42, shade(NIGHT, 1.1)).move(0, 4.3, 0)
    p.box(L, 0.9, 0.42, NIGHT).move(0, 18.2, 0)
    # the wall of sockets
    top, wh, y0 = -1.9, 6.4, -2.1
    socks = {"a": (), "b": (-6.0, 6.0), "c": (6.0,)}[kind]
    for i, x in enumerate((-6, 6)):
        c = NIGHT if (i + (kind != "a")) % 2 == 0 else PLUM
        p.sheet(rect(11.9, wh, x, top - wh), c, t=0.7, holes=[circle(1.42, 18, s, top - 2.55) for s in socks if (s < 0) == (x < 0)]).move(0, y0, 0)
        if not any((s < 0) == (x < 0) for s in socks):
            patch(p, x + r.uniform(-4, 4), top - wh + r.uniform(1.2, 2.2), r.uniform(1.4, 2.2), c, y=y0)
    p._quad((-L / 2, y0 + 3.4, top - wh), (L, 0, 0), (0, 0, wh), "#120f1a", CARD)
    for s in socks:
        turned(p, [(2.0, 0.02), (1.95, -0.30, shade(STEEL, 0.8), TIN), (1.50, -0.34, STEEL, TIN), (1.38, -0.10, shade(STEEL, 0.5), TIN), (1.30, 1.6, INK, PLASTIC), (0, 1.8, "#08070d", PLASTIC)], 18, s, top - 2.55, y0)
        p.neon(circle(2.25, 20, s, top - 2.55), (MAG if kind == "c" else BLU), r=0.11, y=y0 - 0.2, closed=True, glow=6)
    if kind == "a":
        p.sheet(rrect(21.6, 2.3, 0.35, 0, top - 2.75, n=3), SOOT, t=0.35, mat=PLASTIC, bevel=0.10).move(0, y0 - 0.35, 0)
        eq(p, 0, top - 2.5, 20.8, 1.8, 26, y0 - 0.39)
        for x in (-10.2, 10.2):
            screw(p, x, top - 3.4, 0.26, y0 - 0.02)
    if kind == "b":                                                     # plugged in: only grip and collar stick out
        for x, c in ((-6.0, MAG), (6.0, "#d8a13c")):
            turned(p, [(0.45, 1.0), (0.45, -0.1, "#c3bfcf", TIN), (0.75, -0.15, STEEL, TIN), (0.75, -0.4, "#c3bfcf", TIN), (1.05, -0.45, shade(c, 1.25), PLASTIC), (1.05, -1.5, c, PLASTIC), (0.97, -1.7, shade(c, 0.6), PLASTIC),
                       (1.0, -2.2, c, PLASTIC), (0.55, -2.35, shade(c, 1.3), PLASTIC), (0, -2.35, shade(c, 0.7), PLASTIC)], 18, x, top - 2.55, y0)
    if kind == "c":
        knob(p, -2.2, top - 2.6, 1.05, y0, SOOT, deg=-70)
        knob(p, -5.4, top - 2.6, 1.05, y0, SOOT, deg=20)
        pane(p, -9.0, top - 3.7, 2.6, 1.9, WARM, y=y0, sill=False)
        p.printed("transport", 6.0, top - 5.4, 0.9, y0 - 0.03, 0, PLUM)
    # the harness: three cables that run on from length to length
    for k, (c, z, rr) in enumerate(((MAG, top - 4.55, 0.17), (BLU, top - 5.0, 0.21), ("#d8a13c", top - 5.5, 0.15))):
        pts = [(-L / 2 + L * i / 6, y0 - 0.45 - 0.12 * k, z - (0.0 if i in (0, 6) else (0.10, 0.42)[(i + k) % 2] * (1 + 0.3 * k))) for i in range(7)]
        cable(p, pts, rr, c, 5, 3)
    for x in (-L / 2 + 4, 0.0, L / 2 - 4):
        p.sheet(rrect(0.55, 1.75, 0.2, x, top - 5.95, n=2), GRAPH, t=0.75, mat=PLASTIC, bevel=0.10).move(0, y0 - 0.80, 0)
    # the ledge under it, and the plugs it all stands on
    z1 = top - wh
    p.slab(L, 3.4, 1.7, K, layers=2).move(0, -3.2, z1 - 1.7)
    z2 = z1 - 1.7
    p._quad((-L / 2, 4.6, z2 - 20), (L, 0, 0), (0, 0, 20), "#1d1a30", CARD)
    for i, x in enumerate((-8, 0, 8)):
        c = (NIGHT, PLUM, NIGHT)[i]
        spun(p, [(0.75, -20.0), (0.75, -9.5, STEEL, TIN), (0.77, -9.0, INK, PLASTIC), (0.75, -3.8, STEEL, TIN), (1.35, -3.7, STEEL, TIN), (1.55, -3.4, shade(c, 1.3), PLASTIC), (1.55, 0.0, c, PLASTIC)], 10, x, -0.2, z2)
        p.neon([(x + math.cos(math.radians(a)) * 1.8, -0.2 + math.sin(math.radians(a)) * 1.8, z2 - 2.2) for a in range(180, 361, 30)], (BLU, MAG, BLU)[i], r=0.12, glow=7)
    return p.cut_x(3.0)


def mx_deck_a():
    return deck_("a", 151)


def mx_deck_b():
    return deck_("b", 152)


def mx_deck_c():
    return deck_("c", 153)


# --- things on the pavement ----------------------------------------------------------------------------------------------------
def mx_lamp():
    """Street lamp: an old stage microphone with a light in its throat."""
    p = Piece(141)
    spun(p, [(0, 0), (1.25, 0, VINYL, PLASTIC), (1.25, 0.16, shade(VINYL, 1.8), PLASTIC), (0.55, 0.22, VINYL2, PLASTIC), (0.5, 0.30, MAG, PAPER), (0.16, 0.32, MAG, PAPER), (0.13, 4.6, "#c3bfcf", TIN)], 16)
    p.tube(0.24, 0.5, SOOT, 10, mat=PLASTIC).move(0, 0, 3.2)
    m = p.mark()
    p.tube(0.34, 0.75, SOOT, 12, r2=0.46, mat=PLASTIC).move(0, 0, -0.3)
    p.sheet(rrect(1.9, 2.75, 0.94, 0, 0.3, n=5), "#c3bfcf", t=1.0, mat=TIN, holes=[rrect(1.45, 2.3, 0.72, 0, 0.52, n=5)], bevel=0.12).move(0, -0.5, 0)
    p.sheet(rrect(1.5, 2.35, 0.74, 0, 0.5, n=4), "#5a3524", t=0, mat=PLASTIC).move(0, 0.15, 0)
    for i in range(4):
        z = 0.92 + i * 0.5
        k = 0.58 if i in (0, 3) else 0.70
        p.neon([(-k, z), (k, z)], "#ffc27a", r=0.085, y=-0.02, glow=5)
    for i in range(3):
        p.box(1.5, 0.22, 0.17, "#c3bfcf", mat=TIN, bottom=True).move(0, -0.38, 1.08 + i * 0.5)
    p.box(0.18, 0.2, 2.3, "#c3bfcf", mat=TIN).move(0, -0.46, 0.5)
    p.group(m).turn(-9, "Y").move(0.05, 0, 4.7)
    p.halo(0.35, 6.3, 3.4, "#ffb060", 0.3, n=12, power=0.7)
    coil = [(0.24 * math.cos(t * 1.9), 0.24 * math.sin(t * 1.9), 0.4 + t * 0.21) for t in range(0, 20)]
    p.wire(coil, 0.07, MAG, PLASTIC, k=4)
    return p


def shims(p, w, d=8.0, n=4, front=4.0, colors=(K, "#8a78b8", K, MILK), t=1.05):
    """The street goes up and down, houses do not: whoever builds here puts cardboard underneath until it is level. Reaches below z = 0."""
    z = 0.0
    for i in range(n):
        z -= t
        f = front - 0.55 * i
        p.slab(w - 0.9 * (i % 2) - 0.25 * i, d + f, t, colors[i % len(colors)], layers=1, joints=False, bottom=False).move((0.0, 0.35, -0.3, 0.2)[i % 4], -f, z)
    return p


def ledge_keys(p, w, d, z, over=1.0, h=LEDGE):
    """A floor with a keyboard for an edge."""
    W, y = w + over * 1.6, -over
    p.box(W, d + over, h, SOOT, mat=PLASTIC, bottom=True, top="#6b5f8c").move(0, (d + over) / 2 - over, z - h)
    p.decal(rect(W - 0.5, h - 0.3, 0, z - h + 0.12), MILK, PLASTIC, y=y - 0.03)
    n = round((W - 0.5) / 1.12)
    k = (W - 0.5) / n
    for i in range(1, n):
        x = -(W - 0.5) / 2 + k * i
        p.decal(rect(0.08, h - 0.3, x, z - h + 0.12), INK, PAPER, y=y - 0.05)
        if (i - 1) % 7 in (0, 1, 3, 4, 5):
            p.box(k * 0.52, 0.34, (h - 0.3) * 0.60, INK, mat=PLASTIC, bottom=True).move(x, y - 0.1, z - 0.18 - (h - 0.3) * 0.60)
    return p


def ledge_plain(p, w, d, z, color, mat=WOOD, over=0.9, h=LEDGE):
    """A floor made of something other than cardboard: two boards with a groove between them."""
    W = w + over * 1.6
    p.box(W, d + over, h * 0.60, color, mat=mat, bottom=False, top=shade(color, 0.8)).move(0, (d + over) / 2 - over, z - h * 0.60)
    p.box(W - 0.7, d + over * 0.6, h * 0.42, shade(color, 0.72), mat=mat, bottom=True).move(0, (d + over * 0.6) / 2 - over * 0.6, z - h)
    return p


def pick(p, x, z, y, s, deg, color):
    """A guitar pick."""
    o = [(0, -0.64), (0.33, -0.27), (0.60, 0.22), (0.52, 0.48), (0, 0.60), (-0.52, 0.48), (-0.60, 0.22), (-0.33, -0.27)]
    p.sheet(shift(o, x, z, s, deg), color, t=0.10, mat=PLASTIC, bevel=0).move(0, y, 0)
    return p


def mx_tree():
    """Guitar picks grow in drums here."""
    p = Piece(142)
    spun(p, [(0.9, 0), (0.98, 0.02, "#8d87a6", TIN), (0.98, 0.18, "#c3bfcf", TIN), (0.9, 0.2, "#8d87a6", TIN), (0.9, 0.95, "#a02468", PLASTIC), (0.98, 0.97, "#8d87a6", TIN), (0.98, 1.12, "#c3bfcf", TIN), (0.86, 1.14, "#8d87a6", TIN), (0, 1.05, MILK, PAPER)], 14)
    zig = [(math.cos(a) * 0.93, math.sin(a) * 0.93, 0.24 + 0.68 * (i % 2)) for i, a in enumerate([math.pi * (1 + i / 10) for i in range(11)])]
    p.wire(zig, 0.035, MILK, PAPER, k=3)
    p.wire([(0, 0, 1.0), (0.12, 0, 2.2), (-0.10, 0, 3.4), (0.05, 0, 4.6)], 0.17, "#6e4029", WOOD, k=6, r2=0.10)
    for x, z in ((-1.7, 4.7), (1.8, 4.9), (-0.7, 5.9), (0.9, 6.1), (-1.9, 3.8), (2.0, 3.9)):
        p.stick((0, 0, 2.6 + 0.35 * (z - 4)), (x * 0.75, 0.1, z - 0.4), 0.09, "#6e4029", 4, WOOD, r2=0.05)
    cols = ("#c02c78", "#7d4796", "#2fa59a", "#d8a13c", "#3f63c6", "#e0579c")
    r = p.rng
    for i in range(34):
        a = i * 2.39996
        d = math.sqrt((i + 0.5) / 34)
        x, z = math.cos(a) * d * 2.35, 5.1 + math.sin(a) * d * 2.0
        pick(p, x, z, -0.95 * math.sqrt(max(0.0, 1 - d * d)) + r.uniform(-0.1, 0.1), r.uniform(0.92, 1.2), 180 + math.degrees(a) - 90 + r.uniform(-40, 40), shade(cols[(i * 7 + i // 5) % 6], r.uniform(0.85, 1.15)))
    lights(p, (-1.9, -1.15, 4.7), (1.95, -1.15, 5.0), 0.55, (WARM, MAG), 5, 0.11)
    return p


def mx_booth():
    """A booth for one song at a time."""
    p = Piece(143)
    w, h = 3.7, 6.3
    p.slab(w + 0.7, 2.5, 0.4, K, layers=1, joints=False).move(0, -1.25, 0)
    p.box(w, 0.25, h - 0.4, "#5a2f70").move(0, 1.0, 0.4)
    p.panel(w - 0.5, 4.6, KNIT, "#a02468", 0, 0.84, 0.5)
    for s in (-1, 1):
        p.box(0.34, 2.1, h - 0.4, "#4a5fae").move(s * (w / 2 - 0.17), 0, 0.4)
        p.neon([(s * (w / 2 - 0.17), 0.9), (s * (w / 2 - 0.17), h - 1.4)], VIO, r=0.075, y=-1.22, glow=6)
    p.box(w + 0.5, 2.5, 1.0, SOOT, mat=PLASTIC, bottom=True, top="#6b5f8c").move(0, 0, h - 1.0)
    eq(p, 0, h - 0.88, w - 0.1, 0.76, 9, -1.28)
    record(p, 0, h + 0.62, 1.25, y=-0.3, label="disc_c", paper=BLU, n=22, ridges=2, t=0.16)
    p.neon(arc(1.42, -18, 198, 14, 0, h + 0.62), MAG, r=0.075, y=-0.2, glow=6)
    # headphones on a hook, a stool, a lamp
    m = p.mark()
    p.sheet(arc(0.72, 0, 180, 10) + arc(0.58, 180, 0, 10), SOOT, t=0.18, mat=PLASTIC)
    for s in (-1, 1):
        p.sheet(rrect(0.42, 0.95, 0.2, s * 0.68, -0.75, n=2), SOOT, t=0.45, mat=PLASTIC, bevel=0.06).move(0, -0.12, 0)
        p.sheet(rrect(0.2, 0.6, 0.09, s * 0.68, -0.58, n=2), MAG, t=0, mat=PULSE).move(0, -0.15, 0)
    p.group(m).move(0.55, 0.35, 3.5)
    cable(p, [(0.1, 0.3, 2.8), (-0.2, 0.2, 1.9), (-0.9, 0.4, 1.6), (-1.1, 0.7, 2.6)], 0.05, SOOT, 4, 3)
    p.sheet(rrect(1.0, 1.4, 0.12, -1.0, 2.5, n=2), GRAPH, t=0.2, mat=PLASTIC, bevel=0.05).move(0, 0.6, 0)
    p.panel(0.75, 0.6, SCREEN, VIO, -1.0, 0.57, 3.1, "unit")
    p.tube(0.10, 1.1, STEEL, 6, mat=TIN).move(0.3, -0.1, 0.4)
    p.tube(0.48, 0.22, "#d8a13c", 14, mat=KNIT).move(0.3, -0.1, 1.5)
    p.neon([(-0.9, h - 1.15), (0.9, h - 1.15)], WARM, r=0.07, y=0.3, glow=6)
    return p


def mx_stall():
    """Tapes, three for one. Somebody's cousin plays on all of them."""
    p = Piece(144)
    w = 6.6
    p.sheet(rect(w, 2.0), "#4a5fae", t=0.25, bevel=0.08).move(0, -0.95, 0)
    p.box(w - 0.1, 1.8, 2.0, NIGHT).move(0, 0.2, 0)
    p.box(w + 0.5, 2.3, 0.22, "#9a5f3a", mat=WOOD, bottom=True).move(0, 0.0, 2.0)
    p.panel(w - 0.2, 3.2, WOOD, "#8f5f3c", 0, 1.05, 2.2)
    for s in (-1, 1):
        p.box(0.26, 0.26, 5.0, "#9a5f3a", mat=WOOD).move(s * (w / 2 - 0.05), -0.75, 0)
        p.box(0.2, 1.8, 3.2, "#7a4a32", mat=WOOD).move(s * (w / 2 - 0.1), 0.2, 2.2)
    cols = (MAG, "#d8a13c", BLU, MILK, "#2fa59a", VIO, "#c9604a")
    for j in range(3):
        z = 2.65 + j * 0.92
        p.box(w - 0.5, 0.5, 0.09, "#c98f4e", mat=WOOD, bottom=True).move(0, 0.8, z - 0.09)
        for i in range(6):
            x = -2.55 + i * 1.02 + p.rng.uniform(-0.05, 0.05)
            c = cols[(i * 3 + j * 2) % 7]
            tilt = p.rng.uniform(-5, 5)
            for o, cc, y in ((rect(0.86, 0.55), SOOT, 0.62), (rect(0.76, 0.34, 0, 0.17), c, 0.59), (rect(0.44, 0.13, 0, 0.23), INK, 0.56)):
                p.decal(shift(o, x, z, 1, tilt), cc, PLASTIC if cc in (SOOT, INK) else PAPER, y=y)
    awning(p, 0, 5.75, w + 1.0, 2.2, 0.85, KNIT, MILK, 0.75, stripes=9, alt="#c02c78")
    p.box(w + 0.9, 0.3, 0.3, SOOT, mat=PLASTIC, bottom=True).move(0, 0.75, 5.6)
    p.neon([(-2.9, 5.0), (2.9, 5.0)], WARM, r=0.07, y=0.4, glow=6)
    sign(p, "TAPES", 0, 6.05, 1.0, BLU, y=0.4, r=0.075, glow=6)
    p.box(w - 1.6, 0.14, 0.14, STEEL, mat=TIN).move(0, 0.6, 5.95)
    # on the counter
    cat(p, 2.1, 2.22, -0.5, 0.85)
    m = p.mark()
    p.sheet(rrect(1.9, 1.05, 0.15, n=2), "#8d87a6", t=0.5, mat=TIN, bevel=0.05)
    for s in (-1, 1):
        p.sheet(circle(0.36, 12, s * 0.58, 0.5), SOOT, t=0, mat=PLASTIC).move(0, -0.03, 0)
        p.sheet(circle(0.16, 8, s * 0.58, 0.5), MAG, t=0, mat=PULSE).move(0, -0.06, 0)
    p.box(0.9, 0.08, 0.08, SOOT, mat=PLASTIC).move(0, 0.25, 1.3)
    p.group(m).move(-1.7, -0.7, 2.22)
    snippet(p, "tape_b", (0.03, 0.05, 0.97, 0.95), 0.2, 1.05, 1.1, -0.99, -3, "#4a5fae")
    return p


def mx_stack():
    """Somebody is moving house, or starting a party."""
    p = Piece(145)

    def cab(w, h, d, c, k, trim):
        m = p.mark()
        r = min(w * 0.40, h * 0.33)
        p.sheet(rect(w, h), c, t=0.22, mat=CARD, bevel=0.08, holes=[circle(r * 0.99, 13, 0, r * 1.25 + 0.12)])
        case(p, w, d, h, c, y=0.2)
        p._quad((-w / 2, 0.1, h), (w, 0, 0), (0, d, 0), shade(c, 1.3), CARD)
        speaker(p, 0, r * 1.25 + 0.12, r, n=13, cap_=k, screws=4 if trim else 0)
        if h > w * 1.1:
            q = h - r * 2.5 - 0.3
            turned(p, [(q * 0.4, 0.02), (q * 0.38, -0.10, SOOT, PLASTIC), (q * 0.28, 0.0, shade(SOOT, 1.6), PLASTIC), (q * 0.12, -0.05, "#8d87a6", TIN), (0, -0.1, "#c3bfcf", TIN)], 12, 0, h - q * 0.52, -0.02)
        if trim:
            corners(p, w, h, s=w * 0.17)
        return p.group(m)
    cab(3.0, 4.0, 2.0, "#7d4796", MAG, True).move(-0.9, -1.0, 0)
    cab(2.5, 2.3, 1.7, "#4a5fae", BLU, False).turn(-5, "Y").move(-0.8, -0.8, 4.05)
    cab(2.0, 2.7, 1.6, MILK, None, False).turn(9, "Z").move(1.8, -0.7, 0)
    cat(p, -0.6, 6.32, -0.2, 0.95)
    cable(p, [(-2.4, -0.4, 0.5), (-3.0, -0.6, 0.12), (-2.2, -1.5, 0.08), (-0.4, -1.6, 0.08), (1.0, -1.45, 0.1), (3.0, -0.6, 0.1)], 0.08, "#d8a13c", 4, 3)
    return p


def mx_jack():
    """Every street here is plugged in somewhere."""
    p = Piece(146)
    spun(p, [(1.15, 0), (1.15, 0.22, "#8d87a6", TIN), (1.0, 0.34, "#c3bfcf", TIN), (0.62, 0.34, STEEL, TIN), (0.45, 0.2, INK, PLASTIC), (0.42, 0.75, "#c3bfcf", TIN), (0.62, 0.8, shade(BLU, 1.2), PLASTIC), (0.66, 1.0, "#2f62d0", PLASTIC),
             (0.66, 2.5, "#2f62d0", PLASTIC), (0.58, 2.65, "#5a8cf0", PLASTIC), (0.30, 2.9, "#2f62d0", PLASTIC), (0.24, 3.3, "#2f62d0", PLASTIC)], 16)
    for z in (1.25, 1.65, 2.05):
        spun(p, [(0.65, z), (0.74, z + 0.05, "#1f469c", PLASTIC), (0.74, z + 0.18, "#5a8cf0", PLASTIC), (0.65, z + 0.23, "#1f469c", PLASTIC)], 16)
    cable(p, [(0, 0, 3.2), (0.10, 0, 3.9), (0.85, 0, 4.35), (1.65, 0, 3.7), (1.9, 0.1, 2.0), (2.05, 0.1, 0.0)], 0.20, "#2f62d0", 6, 4)
    spun(p, [(0.55, 0), (0.55, 0.2, "#8d87a6", TIN), (0.3, 0.3, "#c3bfcf", TIN)], 12, 2.05, 0.1)
    p.neon([(math.cos(a) * 0.98, math.sin(a) * 0.98, 0.42) for a in [math.tau * i / 16 for i in range(16)]], MAG, r=0.07, closed=True, glow=6)
    return p


def mx_poster():
    """Tonight: everybody."""
    p = Piece(147)
    for s in (-1, 1):
        lolly(p, (s * 0.55, 0.2), (s * 1.45, 4.9), 0.36, y=0.0, t=0.22, bolt=False)
    p.sheet(rrect(3.3, 4.4, 0.15, 0, 0.95, n=2), "#5a2f70", t=0.25, bevel=0.08).move(0, -0.28, 0)
    p.printed("poster_dj", 0, 3.15, 4.0, -0.32, -1.5, "#5a2f70")
    for x, z in ((-1.42, 5.1), (1.42, 5.1), (-1.42, 1.2), (1.42, 1.2)):
        screw(p, x, z, 0.12, -0.28)
    p.box(2.6, 0.7, 0.18, SOOT, mat=PLASTIC, bottom=True).move(0, -0.75, 5.75)
    p.stick((0, -0.1, 5.2), (0, -0.7, 5.8), 0.07, STEEL, 4, TIN)
    p.neon([(-1.1, 5.68), (1.1, 5.68)], WARM, r=0.07, y=-0.8, glow=6)
    return p


# --- movers ----------------------------------------------------------------------------------------------------------------------
def wheel(p, x, z, r, y=0.0, label="disc_a", paper=MAG):
    """A small record, going places."""
    m = p.mark()
    turned(p, [(r, 0.4), (r, 0.03, shade(VINYL, 0.8), PLASTIC), (r * 0.95, 0.0, shade(VINYL, 2.0), PLASTIC), (r * 0.70, 0.06, VINYL, PLASTIC), (r * 0.40, 0.0, VINYL2, PLASTIC), (0, 0.0, paper, PAPER)], 20)
    p.printed(label, 0, 0, r * 0.78, -0.03, p.rng.uniform(-90, 90), paper)
    return p.group(m).move(x, y, z)


def mx_van():
    """The van plays the same song all night. Nobody minds."""
    p = Piece(161)
    c = "#a02468"
    b = 0.72
    p.sheet(rrect(5.6, 3.1, 0.35, -0.95, b, n=3), c, t=0.4, mat=TIN, bevel=0.12, holes=[circle(0.89, 18, x, b + 1.35) for x in (-2.75, 0.85)])
    p.box(5.4, 2.4, 3.0, shade(c, 0.8), mat=TIN).move(-0.95, 1.6, b)
    for x in (-2.75, 0.85):
        turned(p, [(1.02, 0.02), (1.02, -0.12, shade(SOOT, 1.6), PLASTIC), (0.86, -0.12, SOOT, PLASTIC), (0.38, 0.22, CONE, CARD), (0, 0.18, BLU, PULSE)], 16, x, b + 1.35)
    p.sheet(rrect(1.5, 1.05, 0.12, -0.95, b + 0.85, n=2), SOOT, t=0.1, mat=PLASTIC, bevel=0.03).move(0, -0.1, 0)
    cassette(p, 1.3, detail=0, title=None, paper="#e8b04c", stripes=(BLU, MAG), d=0.06, side=None)
    p.move(-0.95, -0.17, b + 0.95)
    p.sheet(rrect(5.0, 0.62, 0.1, -0.95, b + 2.33, n=2), SOOT, t=0.08, mat=PLASTIC, bevel=0.02).move(0, -0.08, 0)
    eq(p, -0.95, b + 2.40, 2.6, 0.48, 11, -0.12)
    # handle, cab, lamps
    p.sheet([(-3.0, b + 3.05), (-2.6, b + 3.05), (-2.6, b + 3.75), (0.7, b + 3.75), (0.7, b + 3.05), (1.1, b + 3.05), (1.1, b + 4.1), (-3.0, b + 4.1)], SOOT, t=0.5, mat=PLASTIC, bevel=0.08).move(0, 0.8, 0)
    p.sheet(smooth([(1.75, b), (4.05, b), (4.05, b + 1.25), (3.35, b + 2.55), (1.75, b + 2.55)], 1), "#4d4664", t=2.5, mat=PLASTIC, bevel=0.14).move(0, 0.15, 0)
    p.sheet([(2.15, b + 1.3), (3.55, b + 1.3), (3.1, b + 2.2), (2.15, b + 2.2)], "#8fd4ff", t=0, mat=WINDOW).move(0, 0.1, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.uv].uv = (9 + (l.vert.co.x - 2.15) / 1.4 * 0.98, (l.vert.co.z - b - 1.3) / 0.9)
    for x in (-2.75, 2.85):
        wheel(p, x, 0.78, 0.78, 0.0, "disc_b", BLU)
    dot(p, 4.05, b + 0.65, 0.17, "#fff0c0", 0.5, 6)
    dot(p, -3.75, b + 0.65, 0.13, REDN, 0.4, 6)
    p.neon([(-3.3, 0.45), (3.6, 0.45)], MAG, r=0.07, y=0.5, glow=8)
    return p


def mx_car():
    """A tape on wheels, low and shiny."""
    p = Piece(162)
    m = p.mark()
    cassette(p, 5.4, body="#2f49a8", paper=MILK, stripes=(MAG, "#2f49a8"), detail=1, d=2.2, side=None, title=None, room=None)
    p.group(m).size(1, 1, 0.56).move(0, 0, 0.42)
    p.sheet(smooth([(-1.5, 2.2), (1.7, 2.2), (0.95, 3.15), (-0.9, 3.15)], 1), "#2b3f8c", t=2.0, mat=PLASTIC, bevel=0.14).move(0, 0.1, 0)
    for x, w in ((-0.55, 0.9), (0.55, 0.85)):
        p.panel(w, 0.6, WINDOW, "#ffc27a", x, 0.07, 2.36, ((5 + x, 0), (5.98 + x, 0), (5.98 + x, 1), (5 + x, 1)))
    for x in (-1.75, 1.75):
        wheel(p, x, 0.62, 0.62, -0.12, "disc_c", MAG)
    dot(p, 2.72, 1.25, 0.15, "#fff0c0", 0.3, 6)
    dot(p, -2.72, 1.25, 0.12, REDN, 0.3, 6)
    p.neon([(-2.4, 0.3), (2.4, 0.3)], BLU, r=0.07, y=0.4, glow=8)
    return p


def mx_ball():
    """A mirror ball with a day off. The speaker underneath is the pilot."""
    p = Piece(163)
    n, rings, r = 16, 9, 1.9
    for j in range(rings):
        for i in range(n):
            a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
            b0, b1 = math.pi * j / rings, math.pi * (j + 1) / rings
            am = (a0 + a1) / 2
            if math.sin(am) > 0.3:
                continue
            P = [Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) * r for a, b in ((a0, b1), (a1, b1), (a1, b0), (a0, b0))]
            cen = sum(P, Vector()) / 4
            P = [cen + (q - cen) * 0.91 for q in P]
            c = ("#d9d3ea", "#b9b2d4", "#8f86b4", "#e8c2e0", "#a9c0ee")[(i * 5 + j * 3 + (i * j) % 7) % 5]
            if j in (0, rings - 1):
                P = P[:3] if j == 0 and False else P
            f = p.bm.faces.new([p.bm.verts.new(q) for q in P])
            f.normal_update()
            if f.normal.dot(cen) < 0:
                f.normal_flip()
            p._paint((f,), c, FOIL, 3.0)
    p.ball(r * 0.965, "#3b3458", 16, 9, PLASTIC)
    p.tube(0.34, 0.4, "#c3bfcf", 10, mat=TIN).move(0, 0, r - 0.05)
    for s in (-1, 1):
        p.stick((s * 0.75, 0, -r * 0.88), (s * 0.55, 0, -2.75), 0.05, "#c3bfcf", 4, TIN)
    p.sheet(rrect(1.7, 1.5, 0.12, 0, -4.2, n=2), "#7d4796", t=1.1, bevel=0.06, holes=[circle(0.53, 14, 0, -3.42)]).move(0, -0.55, 0)
    speaker(p, 0, -3.42, 0.54, y=-0.55, n=14, cap_=MAG, screws=0, deep=0.3)
    dot(p, 0.62, -4.0, 0.1, REDN, -0.6, 6)
    return p


NEON_POWER = 20.0
PROPS = [
    ("mx_deck_a", mx_deck_a, 0.75), ("mx_deck_b", mx_deck_b, 0.75), ("mx_deck_c", mx_deck_c, 0.75),
    ("mx_jukebox", mx_jukebox, 1.0), ("mx_shop", mx_shop, 1.1), ("mx_club", mx_club, 1.1),
    ("mx_wall", mx_wall, 1.0), ("mx_cassette", mx_cassette, 1.0), ("mx_boombox", mx_boombox, 1.0), ("mx_vinyl", mx_vinyl, 0.9), ("mx_desk", mx_desk, 1.0), ("mx_turntable", mx_turntable, 0.9),
    ("mx_radio", mx_radio, 1.0), ("mx_reels", mx_reels, 1.0), ("mx_valves", mx_valves, 0.9), ("mx_patch", mx_patch, 0.9), ("mx_knob", mx_knob, 0.9),
    ("mx_crown_dish", mx_crown_dish, 0.9), ("mx_crown_phones", mx_crown_phones, 0.9), ("mx_crown_reel", mx_crown_reel, 0.9), ("mx_crown_mast", mx_crown_mast, 0.9), ("mx_crown_eq", mx_crown_eq, 0.8),
    ("mx_lamp", mx_lamp, 1.2), ("mx_tree", mx_tree, 1.1), ("mx_booth", mx_booth, 1.3), ("mx_stall", mx_stall, 1.3), ("mx_stack", mx_stack, 1.3), ("mx_jack", mx_jack, 1.2), ("mx_poster", mx_poster, 1.2),
    ("mx_van", mx_van, 1.4), ("mx_car", mx_car, 1.4), ("mx_ball", mx_ball, 1.3),
]
AIRBORNE = ("mx_deck_a", "mx_deck_b", "mx_deck_c", "mx_ball")
