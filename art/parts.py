"""Parts every district builds with: boards, ledges, windows, signs, rails, gadgets."""
from kit import *

LEDGE = 1.5         # thickness of a corrugated floor


def boards(p, w, h, color, n=1, z=0.0, y=0.0, t=0.7, x=0.0, holes=(), tones=(1.0, 0.93, 1.05), mat=CARD, patches=2, back=8.0):
    """A wall of upright boards side by side, edges pressed, tape patches here and there. holes only with n = 1."""
    if back:
        p.box(w - 0.5, back, h, shade(color, 0.62), side=shade(color, 0.80), mat=mat).move(x, y + t + back / 2, z)
    for i in range(n):
        bw = w / n
        c = shade(color, tones[(i + p.rng.randint(0, 2)) % len(tones)])
        p.sheet(rect(bw - 0.10, h, x - w / 2 + bw * (i + 0.5), z), c, t=t, mat=mat, holes=holes if n == 1 else ()).move(0, y, 0)
    for k in range(patches):
        s = p.rng.uniform(1.4, 2.6)
        px, pz = x + p.rng.uniform(-w / 2 + s, w / 2 - s), z + p.rng.uniform(s, max(s + 0.1, h - s))
        if any(_near(hh, px, pz, s) for hh in holes):
            continue
        patch(p, px, pz, s, color, y=y)
    return p


def _near(poly, x, z, s):
    xs, zs = [q[0] for q in poly], [q[1] for q in poly]
    return min(xs) - s < x < max(xs) + s and min(zs) - s < z < max(zs) + s


def patch(p, x, z, s, on=KRAFT, y=0.0, deg=None):
    """A diamond of darker tape, holding things together since forever."""
    d = 45 + p.rng.uniform(-9, 9) if deg is None else deg
    p.decal(shift([(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)], x, z, 1, d), shade(on, 0.70), CARD, y=y - 0.02)
    return p


def ledge(p, w, d, z, color=KRAFT, over=0.9, h=LEDGE, y=0.0, x=0.0, layers=2):
    """Corrugated floor sticking out of the wall. z is its top."""
    p.slab(w + over * 1.6, d + over, h, color, layers=layers).move(x, y - over, z - h)
    return p


def tier(p, w, h, color, n=1, d=8.0, over=0.9, **kw):
    """One storey: boards below, corrugated ledge above."""
    boards(p, w, h - LEDGE, color, n, back=d, **kw)
    ledge(p, w, d, h, color, over)
    return p


def window(p, x, z, w, h, glow=AMBER, frame=CREAM, y=0.0, n=1, sill=True, round_=0.0, deep=0.5):
    """A lit window with a card frame. The room inside is made by the shader."""
    k = p.rng.randint(0, 60)
    o = rrect(w + 0.7, h + 0.7, max(0.35, round_), x, z - 0.35)
    i_ = rrect(w, h, max(0.12, round_ - 0.35), x, z)
    p.sheet(o, frame, t=0.32, holes=[i_], mat=PAPER, bevel=0.07).move(0, y - 0.32, 0)
    p.panel(w, h, WINDOW, glow, x, y - 0.03, z, ((k, 0), (k + n, 0), (k + n, 1), (k, 1)))
    if sill:
        p.box(w + 1.2, 0.8, 0.28, shade(frame, 0.95), mat=PAPER, bottom=True).move(x, y - 0.55, z - 0.62)
    return p


def lamp_ring(p, x, z, r, color, y=0.0, tube=0.20, glow=5.5, n=26):
    p.neon(circle(r, n, x, z), color, r=tube, y=y, closed=True, glow=glow)
    return p


def clips(p, pts, y=0.0, color=STEEL):
    """Little brackets that hold a neon tube."""
    for x, z in pts:
        p.box(0.22, 0.5, 0.5, color, mat=TIN).move(x, y + 0.1, z - 0.25)
    return p


def vent(p, x, z, w=2.2, h=1.5, color=STEEL, y=0.0, blades=4):
    p.box(w, 0.7, h, color, mat=TIN, bottom=True).move(x, y - 0.35, z)
    for i in range(blades):
        p.box(w * 0.78, 0.12, h * 0.10, shade(color, 0.35), mat=PLASTIC).move(x, y - 0.74, z + h * (0.18 + 0.66 * i / blades))
    return p


def cap(p, x, z, r=0.9, color="#d9322b", y=0.0, print_=None):
    """A bottle cap, crimped edge towards us."""
    n = 21
    pts = [(x + math.cos(math.tau * i / (2 * n)) * r * (1.0 if i % 2 else 0.90), z + math.sin(math.tau * i / (2 * n)) * r * (1.0 if i % 2 else 0.90)) for i in range(2 * n)]
    p.sheet(pts, color, t=r * 0.34, mat=PLASTIC, bevel=r * 0.10).move(0, y - r * 0.34, 0)
    p.sheet(circle(r * 0.70, 20, x, z), shade(color, 1.18), t=r * 0.08, mat=PLASTIC, bevel=r * 0.05).move(0, y - r * 0.42, 0)
    if print_:
        p.printed(print_, x, z, r * 1.05, y - r * 0.44, on=shade(color, 1.18))
    return p


def awning(p, x, z, w, d=2.4, drop=1.1, mat=TARTAN, color=WHITE, y=0.0, stripes=0, alt="#d9322b"):
    """Cloth over a door: a sloping sheet with a scalloped hem."""
    m = p.mark()
    n = stripes or 1
    for i in range(n):
        a, b = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n
        c = color if i % 2 == 0 else alt
        p._quad((a, y - d, z - drop), (b - a, 0, 0), (0, d, drop), c, mat)
    k = max(3, round(w / 1.3))
    hem = [(x - w / 2, z - drop)]
    for i in range(k):
        x0, x1 = x - w / 2 + w * i / k, x - w / 2 + w * (i + 1) / k
        hem += [(x0 + (x1 - x0) * u, z - drop - 0.62 * math.sin(math.pi * u) ** 0.6) for u in (0.15, 0.35, 0.65, 0.85)] + [(x1, z - drop)]
    p.sheet([(x - w / 2, z - drop + 0.12), (x + w / 2, z - drop + 0.12)][::-1] + hem, color if n == 1 else alt, t=0.0, mat=mat).move(0, y - d - 0.02, 0)
    for s in (-1, 1):
        p._quad((x + s * w / 2, y - d, z - drop), (0, d, 0), (0, 0, 0.001), shade(color, 0.6), mat)
    return p.group(m)


def string_lights(p, a, b, sag, colors=(AMBER,), n=8, r=0.22, wire=INK, glow=4.5):
    """Bulbs on a hanging wire."""
    m = p.mark()
    p.cable(a, b, sag, 0.06, wire, n=n + 1)
    A, B = Vector(a), Vector(b)
    for i in range(1, n + 1):
        t = i / (n + 1)
        q = A.lerp(B, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        p.bulb(q.x, q.z - 0.28, r, colors[i % len(colors)], q.y, glow=glow)
        p.box(0.16, 0.16, 0.2, wire, mat=PLASTIC).move(q.x, q.y, q.z - 0.14)
    return p.group(m)


def laundry(p, a, b, sag, seed=1):
    """A washing line: whatever cloth the neighbours had."""
    r = random.Random(seed)
    m = p.mark()
    p.cable(a, b, sag, 0.05, CREAM, n=8)
    A, B = Vector(a), Vector(b)
    t = 0.10
    while t < 0.90:
        w = r.uniform(1.0, 1.9)
        q = A.lerp(B, t + 0.04) - Vector((0, 0, sag * 4 * t * (1 - t)))
        h = r.uniform(1.2, 2.2)
        mat, col = r.choice(((TARTAN, WHITE), (DENIM, "#3f63a6"), (KNIT, "#e8604c"), (KNIT, "#2fb5a5"), (PAPER, "#f3e6cc"), (DENIM, "#d8d2c4")))
        p.sheet([(q.x - w / 2, q.z), (q.x + w / 2, q.z), (q.x + w / 2 + r.uniform(-0.1, 0.1), q.z - h), (q.x - w / 2 + r.uniform(-0.1, 0.1), q.z - h * r.uniform(0.9, 1.05))][::-1], col, t=0.0, mat=mat).move(0, q.y, 0)
        for s in (-1, 1):
            p.box(0.14, 0.16, 0.4, "#c98f4e", mat=WOOD).move(q.x + s * w * 0.36, q.y - 0.04, q.z - 0.15)
        t += (w + 0.35) / (B - A).length
    return p.group(m)


def antenna(p, x, z, h, y=1.0, color=STEEL, tip=REDN, arms=3):
    p.stick((x, y, z), (x, y, z + h), 0.13, color, mat=TIN, r2=0.07)
    for i in range(arms):
        k = z + h * (0.45 + 0.17 * i)
        w = 1.5 * (1 - i * 0.24)
        p.stick((x - w, y, k), (x + w, y, k), 0.06, color, n=4, mat=TIN)
    p.bulb(x, z + h + 0.2, 0.26, tip, y, glow=6)
    return p


def rail(p, x0, x1, z, y=0.0, h=1.2, step=2.2, color="#e2b26e"):
    """Fence of ice-lolly sticks."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        p.sheet(rrect(0.34, h + 0.25, 0.16, x, z), shade(color, p.rng.uniform(0.92, 1.08)), t=0.14, mat=WOOD, bevel=0.04, turned=True).move(0, y, 0)
    p.sheet(rrect(x1 - x0 + 0.5, 0.32, 0.15, (x0 + x1) / 2, z + h * 0.62), color, t=0.14, mat=WOOD, bevel=0.04).move(0, y - 0.15, 0)
    return p


def lolly(p, a, b, w=0.8, color="#e2b26e", y=0.0, t=0.3, bolt=True):
    """An ice-lolly stick from a to b (XZ), bolted at both ends."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    m = p.mark()
    p.sheet(rrect(l + w, w, w * 0.48, 0, -w / 2, n=5), color, t=t, mat=WOOD, bevel=0.07)
    if bolt:
        for s in (-1, 1):
            p.bolt(s * l / 2, 0, w * 0.22, 0, COPPER)
    p.group(m)
    p.turn(-math.degrees(math.atan2(b.y - a.y, b.x - a.x)), "Y")
    c = (a + b) / 2
    return p.move(c.x, y, c.y)


def arrow(w, h, x=0.0, z=0.0, head=0.45, shaft=0.46):
    """Outline of an arrow pointing right, centred."""
    k = w * head
    s = h * shaft / 2
    return [(x + q[0], z + q[1]) for q in ((-w / 2, -s), (w / 2 - k, -s), (w / 2 - k, -h / 2), (w / 2, 0), (w / 2 - k, h / 2), (w / 2 - k, s), (-w / 2, s))]


def marquee(p, pts, color=AMBER, step=1.0, r=0.17, y=0.0, glow=3.6):
    """Bulbs along an outline. Their phases run on, so they chase."""
    n = len(pts)
    P = [Vector(q) for q in pts]
    total = sum((P[(i + 1) % n] - P[i]).length for i in range(n))
    k = max(4, round(total / step))
    out = 0
    for j in range(k):
        s = total * j / k
        for i in range(n):
            l = (P[(i + 1) % n] - P[i]).length
            if s <= l:
                q = P[i].lerp(P[(i + 1) % n], s / max(l, 1e-6))
                bulb_phase(p, q.x, q.y, r, color, y, glow, (j % 4) / 4.0)
                out += 1
                break
            s -= l
    return p


def bulb_phase(p, x, z, r, color, y, glow, phase):
    """A bulb of a chasing row: 0.75 + phase/4 marks it for the shader."""
    m = p.mark()
    p.ball(r, color, n=6, rings=2, mat=NEON, z1=0.5).turn(90, "X").move(x, y, z)
    for f in {f for v in p.last for f in v.link_faces}:
        for l in f.loops:
            l[p.aux].uv = (2.0 + phase, 0.5)
    p.halo(x, z, r * glow, color, y - r, n=7, phase=2.0 + phase)
    return p.group(m)


def plant(p, x, z, y=0.0, s=1.0, pot="#d9724a", leaf="#2fae7a"):
    """Felt leaves in a bottle-top pot."""
    p.tube(0.42 * s, 0.7 * s, pot, n=8, r2=0.55 * s, mat=PLASTIC).move(x, y, z)
    for i in range(5):
        a = -60 + 30 * i + p.rng.uniform(-8, 8)
        l = (1.5 + p.rng.uniform(0, 0.8)) * s
        o = [(0, 0), (0.24 * s, l * 0.35), (0.16 * s, l * 0.75), (0, l), (-0.16 * s, l * 0.75), (-0.24 * s, l * 0.35)]
        p.sheet(o, shade(leaf, p.rng.uniform(0.8, 1.2)), t=0.08, mat=KNIT, bevel=0.0).turn(a, "Y").move(x, y - 0.1 + 0.05 * (i % 2), z + 0.6 * s)
    return p


def flaps(p, w, z, color, y=0.0, d=8.0, l=5.0, up=38, front=True):
    """The open flaps of a box: we see the cut edge of the side ones and the face of the front one."""
    for s in (-1, 1):
        m = p.mark()
        p.slab(l, d, 0.75, color, layers=1, joints=False, frame=0.07)
        p.group(m).move(s * l / 2, 0, -0.75).turn(-s * up, "Y").move(s * (w / 2 - 0.1), y, z)
    if front:
        m = p.mark()
        p.sheet(rect(w * 0.94, l * 0.86, 0, 0), shade(color, 1.05), t=0.55)
        p.group(m).turn(118, "X").move(0, y, z)
    return p


def speck_box(p, x, z, w, h, color=KRAFT, y=0.0, d=None, tape=True, label=None, tilt=0.0):
    """A small parcel."""
    d = d or w * 0.8
    m = p.mark()
    p.box(w, d, h, color, side=shade(color, 0.8)).move(0, d / 2 + 0.05, 0)
    p.sheet(rect(w, h), color, t=0.12, bevel=0.06, side_mat=PAPER)
    if tape:
        p.decal(rect(w * 0.18, h), shade(color, 1.3), TAPE, y=-0.02)
    if label:
        p.printed(label, w * 0.20, h * 0.62, h * 0.38, -0.03, on=color)
    p.group(m)
    if tilt:
        p.turn(tilt, "Y")
    return p.move(x, y, z)


# --- the street: one 24 m length of it, with everything underneath -----------------------------------------------------
def deck(p, kind, C):
    """Street on a corrugated slab, boards and ledges below, like a cut through the city.

    C: colours {top, slab, wall, wall2, low, paint, tube, tube2, pipe}. The letter flies above y = 0 (Blender), the front edge is at y = -3."""
    L = 24.0
    r = p.rng
    # the street itself
    m = p.mark()
    p.slab(L, 37, 1.9, C["slab"], layers=2, top=C["top"], bottom=False).move(0, -3, -1.9)
    p._quad((-L / 2, 5.0, 0.03), (L, 0, 0), (0, 12.5, 0), C["road"], C.get("road_mat", CARD), 0.8)
    for i in range(4):
        p._quad((-L / 2 + 1.0 + i * 6.0, 11.0, 0.05), (3.4, 0, 0), (0, 0.42, 0), C["paint"], PAPER)
    for y in (5.0, 17.1):
        p._quad((-L / 2, y, 0.05), (L, 0, 0), (0, 0.24, 0), C["paint"], PAPER)
    p.box(L, 1.0, 0.42, shade(C["slab"], 1.08)).move(0, 4.2, 0)
    p.box(L, 1.0, 0.42, shade(C["slab"], 1.0)).move(0, 18.2, 0)
    # the wall below
    top = -1.9
    wh = 6.4
    y0 = -2.1
    holes = []
    if kind == "b":
        holes = [circle(2.05, 26, x, top - 3.3) for x in (-6.0, 6.0)]
    for i, (x, w) in enumerate(((-6, 12), (6, 12))):
        hs = [h for h in holes if (h[0][0] < 1) == (x < 0)]
        c = C["wall"] if (i + (kind == "c")) % 2 == 0 else C["wall2"]
        p.sheet(rect(w - 0.10, wh, x, top - wh), c, t=0.7, holes=hs).move(0, y0, 0)
        for k in range(2):
            patch(p, x + r.uniform(-4.6, 4.6), top - wh + r.uniform(1.0, 5.2) if not hs else top - wh + r.choice((0.9, 5.6)), r.uniform(1.3, 2.4), c, y=y0)
    p.box(L, 1.0, wh, shade(C["wall"], 0.45)).move(0, y0 + 4.2, top - wh)
    if kind == "a":
        p.neon([(-L / 2 + 0.3, top - 0.55), (L / 2 - 0.3, top - 0.55)], C["tube"], r=0.13, y=y0 - 0.25, glow=6)
        p.printed(C["print_a"], -5.6, top - 3.6, 2.4, y0 - 0.03, r.uniform(-3, 3), C["wall"])
    if kind == "b":
        for x in (-6.0, 6.0):
            lamp_ring(p, x, top - 3.3, 2.3, C["tube2"], y=y0 - 0.2, tube=0.13, glow=6, n=28)
            p.sheet(circle(2.4, 24, x, top - 3.3), shade(C["low"], 0.8), t=0, mat=TIN).move(0, y0 + 2.6, 0)
            for q in range(6):
                a = math.radians(q * 60 + 15)
                o = shift([(0.25, -0.12), (1.75, -0.45), (1.75, 0.35), (0.25, 0.12)], x, top - 3.3, 1, math.degrees(a))
                p.sheet(o, STEEL, t=0.1, mat=TIN, bevel=0.0).move(0, y0 + 1.6, 0)
            p.bolt(x, top - 3.3, 0.34, y0 + 1.6)
        p.printed(C["print_b"], 0, top - 4.9, 1.6, y0 - 0.04, 0, C["wall"])
    if kind == "c":
        for i, (z, rr, c) in enumerate(((top - 1.5, 0.42, C["pipe"]), (top - 2.5, 0.28, shade(C["pipe"], 0.75)))):
            p.tube(rr, L, c, 10, mat=PLASTIC, open_=True, axis="X").move(-L / 2, y0 - 0.45, z)
            for x in (-9, -1, 8):
                p.tube(rr * 1.25, 0.5, shade(c, 0.6), 10, mat=TIN, open_=True, axis="X").move(x, y0 - 0.45, z)
        for x in (-8.4, -3.2, 4.4, 8.8):
            window(p, x, top - 5.9, 2.0, 1.5, C["win"], CREAM, y=y0, sill=False)
        string_lights(p, (-3.0, y0 - 0.5, top - 3.4), (9.5, y0 - 0.5, top - 3.3), 0.7, (C["tube"], AMBER, C["tube2"]), 7, 0.16)
    # the ledge under it
    z1 = top - wh
    p.slab(L, 3.4, 1.7, C["slab"], layers=2).move(0, -3.2, z1 - 1.7)
    if kind != "a":
        rail(p, -L / 2 + 0.6, L / 2 - 0.6, z1, -2.9, 1.0, 2.4)
    # and what holds it all up
    z2 = z1 - 1.7
    p.box(L, 1.0, 20, shade(C["low"], 0.55)).move(0, 5.0, z2 - 20)
    for x in (-8, 0, 8):
        p.tube(1.35, 20, C["low"], 14, open_=True).move(x, -0.2, z2 - 20)
        p.tube(1.6, 0.8, shade(C["low"], 1.2), 14, mat=TIN, open_=True).move(x, -0.2, z2 - 0.8)
        p.neon([(x + math.cos(math.radians(a)) * 1.62, -0.2 + math.sin(math.radians(a)) * 1.62, z2 - 3.2) for a in range(180, 361, 20)], C["tube2"] if x else C["tube"], r=0.12, glow=7)
    p.cable((-12, -1.4, z2 - 1.0), (-2, -1.4, z2 - 1.4), 1.3, 0.09, INK, 8)
    p.cable((-3, -1.6, z2 - 0.8), (12, -1.6, z2 - 1.0), 1.9, 0.12, INK, 10)
    return p.cut_x(3.0)
