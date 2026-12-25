"""World 1, Boxtown: towers of shipping boxes, taped, stamped and wired up."""
from parts import *

TEAL, CORAL, SAND, NAVY = "#2f9aa0", "#e8604c", "#e4c48e", "#2c3358"
K = KRAFT


def bx_door():
    """Ground floor: an arch, a shutter half up, someone's light on."""
    p = Piece(11)
    w, h = 19, 14
    hole = [(-3.6 - 3, 0.01), (3.6 - 3, 0.01), (3.6 - 3, 6.0)] + [(x - 3, z) for x, z in arc(3.6, 0, 180, 12, 0, 6.0)] + [(-3.6 - 3, 6.0)]
    boards(p, w, h - LEDGE, K, 1, holes=[hole], back=0, patches=3)
    p.box(w - 0.6, 7, h - LEDGE, shade(K, 0.35)).move(0, 6.2, 0)
    for s in (-1, 1):
        p.box(4.0, 5.6, h - LEDGE, shade(K, 0.7)).move(s * 9 - (3 if s < 0 else 0) * 0, 3.4, 0)
    p.panel(7.2, 9.6, WINDOW, AMBER, -3, 2.6, 0, ((7, 0), (8, 0), (8, 1), (7, 1)))
    for i in range(6):
        p.box(7.4, 0.35, 0.72, STEEL if i % 2 else shade(STEEL, 0.85), mat=TIN).move(-3, 0.9, 9.6 - 0.78 * (i + 1))
    lamp_ring_ = [(q[0], q[1]) for q in arc(4.15, 0, 180, 18, -3, 6.0)]
    p.neon([(1.15, 0.6)] + lamp_ring_ + [(-7.15, 0.6)], CYAN, r=0.17, y=-0.35)
    clips(p, [(1.15, 3.0), (-7.15, 3.0), (-3, 10.15)], y=-0.2)
    awning(p, 5.4, 9.0, 5.6, 2.4, 1.3)
    p.box(4.4, 0.3, 6.2, NAVY).move(5.4, -0.12, 0)
    window(p, 5.4, 2.0, 3.2, 3.6, "#ff9f3a", CREAM, y=-0.2)
    plant(p, 8.6, 0, -1.4, 1.2)
    p.printed("fragile", 5.2, 10.9, 1.9, -0.03, 4, K)
    speck_box(p, 1.9, 0, 2.2, 1.8, SAND, y=-2.6, label="stamp_moon")
    speck_box(p, 2.3, 1.8, 1.5, 1.3, K, y=-2.4, tilt=6)
    ledge(p, w, 8, h, K, 1.1)
    return p


def bx_port():
    """A round hole right through the box, ringed with neon, a bulb hanging in it."""
    p = Piece(12)
    w, h = 17, 16
    c = (0.6, 7.3)
    boards(p, w, h - LEDGE, K, 1, holes=[circle(5.1, 34, *c)], back=0, patches=3)
    p.sheet(rect(w - 0.4, h - LEDGE), shade(K, 0.75), t=0.6, holes=[circle(4.2, 30, *c)]).move(0, 3.0, 0)
    p.sheet(rect(w - 0.4, h - LEDGE), shade(TEAL, 0.9), t=0.6, holes=[circle(3.2, 28, *c)], edge_col=CORE).move(0, 5.6, 0)
    p.box(w - 0.6, 1.0, h - LEDGE, shade(NAVY, 0.7)).move(0, 8.6, 0)
    p.printed("chalk_moon", c[0], c[1], 3.4, 7.9, 12, shade(NAVY, 0.7))
    for s in (-1, 1):
        p.box(0.6, 7.6, h - LEDGE, shade(K, 0.7)).move(s * (w / 2 - 0.35), 4.4, 0)
    lamp_ring(p, c[0], c[1], 5.45, PINK, y=-0.3, tube=0.22, n=40)
    clips(p, [(c[0] + 5.45, c[1]), (c[0] - 5.45, c[1]), (c[0], c[1] - 5.45)], y=-0.25)
    lamp_ring(p, c[0], c[1], 3.45, CYAN, y=5.2, tube=0.13, glow=5, n=30)
    p.stick((c[0], 2.0, c[1] + 5.0), (c[0], 2.0, c[1] + 1.2), 0.07, INK, 4, PLASTIC)
    p.bulb(c[0], c[1] + 0.75, 0.6, AMBER, 2.0, 4.5)
    p.digits(p.rng.randint(12, 88), -6.4, 12.6, 1.9, -0.03, K)
    p.printed("keep_dry", 7.0, 1.7, 2.0, -0.03, 0, K)
    ledge(p, w, 8.4, h, K)
    return p


def bx_club():
    """A club sandwich: slabs of board with light between them."""
    p = Piece(13)
    z = 0
    tones = [K, shade(K, 0.92), SAND, K, shade(K, 0.9)]
    for i, (ww, off) in enumerate(((21, 0), (18, 1.2), (22, -0.8), (19, 0.6), (21.5, 0))):
        p.slab(ww, 9 + (i % 2), 1.35, tones[i]).move(off, -0.6 if i % 2 == 0 else 0.2, z)
        z += 1.35
        if i < 4:
            p.box(ww - 4.5, 6, 0.75, shade(NAVY, 0.8)).move(off, 4.2, z)
            p.neon([(off - (ww - 4.5) / 2, z + 0.36), (off + (ww - 4.5) / 2, z + 0.36)], CYAN if i % 2 == 0 else PINK, r=0.16, y=0.9, glow=5)
            for s in (-1, 0, 1):
                p.tube(0.42, 0.75, STEEL, 8, mat=TIN).move(off + s * (ww / 2 - 1.7), 0.7, z)
            z += 0.75
    return p


def bx_barcode():
    """The barcode building: every bar a window."""
    p = Piece(14)
    w, h = 19, 14
    boards(p, w, h - LEDGE, SAND, 2, patches=1)
    p.sheet(rrect(16.4, 10.6, 0.5, 0, 0.9), WHITE, t=0.35, mat=PAPER, bevel=0.09).move(0, -0.35, 0)
    x = -7.2
    r = random.Random(3)
    k = 0
    while x < 7.0:
        b = r.choice((0.35, 0.35, 0.7, 1.1))
        if x + b < 7.4:
            tall = 9.0 if k in (0, 1, 9, 10) or x > 6.4 else 7.6
            if k % 3 == 1:
                p.box(b, 0.12, tall, CYAN if k % 2 else PINK, mat=NEON).move(x + b / 2, -0.44, 10.9 - tall)
                p._glow([Vector((x + b / 2, -0.62, 10.9 - tall)), Vector((x + b / 2, -0.62, 10.9))], [Vector((0, 0, 1))] * 2, [v * 0.7 for v in lin(CYAN if k % 2 else PINK)], b / 2 + 0.75, False, r.random(), tall)
            else:
                p.box(b, 0.14, tall, INK, mat=PLASTIC).move(x + b / 2, -0.44, 10.9 - tall)
        x += b + r.choice((0.32, 0.32, 0.62))
        k += 1
    p.text("0 404 238 855", 1.9, INK, 0.12, "BarlowCondensed-Bold", 0, -0.42, 1.35, mat=PAPER)
    ledge(p, w, 8.4, h, SAND)
    return p


def bx_comb():
    """Honeycomb board, a light in every cell."""
    p = Piece(15)
    w, h = 16, 15
    p.box(w, 7.0, h - LEDGE, shade(K, 0.7)).move(0, 5.3, 0)
    cells = []
    R = 1.95
    for row in range(4):
        for col in range(5):
            x = (col - 2) * R * 1.80 + (R * 0.9 if row % 2 else 0)
            z = 2.0 + row * R * 1.60
            if abs(x) < w / 2 - R * 0.9 and z < h - LEDGE - R * 0.85:
                cells.append((x, z))
    holes = [circle(R * 0.90, 6, x, z, a0=math.pi / 6) for x, z in cells]
    p.sheet(rect(w, h - LEDGE), K, t=1.6, holes=holes, bevel=0.12)
    cols = [PINK, CYAN, AMBER, VIOLET, CYAN, AMBER, PINK]
    for i, (x, z) in enumerate(cells):
        c = cols[(i * 3 + 1) % 7]
        if i % 5 == 3:
            p.eye(x, z, 1.15, 1.45, iris="#28c7a0" if i % 2 else "#f3b21d")
        else:
            p.sheet(circle(R * 0.98, 6, x, z, a0=math.pi / 6), shade(c, 0.85), t=0, mat=PULSE).move(0, 1.55, 0)
        for f in {f for v in p.last for f in v.link_faces}:
            for l in f.loops:
                l[p.aux].uv = (0.13 * i % 1.0, 0.5)
        p.halo(x, z, R * 1.5, c, -0.25, 12, 0.22)
    ledge(p, w, 7.6, h, K)
    return p


def bx_fold():
    """A front of folded card, light in the valleys."""
    p = Piece(16)
    w, h = 18, 13
    n = 7
    pw = w / n
    top = h - LEDGE
    for i in range(n):
        x0, x1, xm = -w / 2 + pw * i, -w / 2 + pw * (i + 1), -w / 2 + pw * (i + 0.5)
        c = TEAL if i % 2 else SAND
        for a, b in (((x0, 1.5), (xm, -1.0)), ((xm, -1.0), (x1, 1.5))):
            p._quad((a[0], a[1], 0), (b[0] - a[0], b[1] - a[1], 0), (0, 0, top), c, CARD)
        p.band([(xm, 0.1), (xm, top - 0.1)], 0.14, shade(c, 1.6), y=-1.03, closed=False)
        if 0 < i:
            p.neon([(x0, 1.2, 0.8), (x0, 1.2, top - 0.8)], (PINK, AMBER)[i % 2], r=0.13, glow=5)
    p.box(w, 6.5, top, shade(TEAL, 0.6)).move(0, 4.8, 0)
    ledge(p, w, 9.4, h, K, 1.6, y=0.0)
    return p


def bx_tubes():
    """Cardboard rolls with a strap around them, somebody lives in each."""
    p = Piece(17)
    for x, r, h, c, y in ((-4.6, 3.0, 15.5, K, 3.4), (1.6, 3.3, 18.0, shade(K, 0.95), 3.2), (7.0, 2.3, 13.2, SAND, 2.6)):
        p.tube(r, h, c, 22, lid=shade(c, 0.5)).move(x, y, 0)
        # the spiral seam
        seam = []
        for i in range(26):
            a = -math.pi * 0.98 + math.pi * 0.96 * (i / 25)
            seam.append((x + math.cos(a) * (r + 0.03), y + math.sin(a) * (r + 0.03), 1.0 + (h - 3.0) * i / 25))
        for a, b in zip(seam, seam[1:]):
            d = Vector(b) - Vector(a)
            p._quad(a, d, (0, 0, 0.35), shade(c, 0.6), CARD)
        p.tube(r + 0.12, 0.5, shade(c, 1.25), 22, mat=PAPER, open_=True).move(x, y, h - 0.5)
        p.neon([(x + math.cos(math.tau * i / 24) * (r + 0.32), y + math.sin(math.tau * i / 24) * (r + 0.32), h - 1.5) for i in range(12, 25)], CYAN if c != SAND else PINK, r=0.17, glow=5)
        for k in range(2):
            zz = h * (0.30 + 0.32 * k)
            q = p.mark()
            window(p, 0, 0, 1.7, 1.9, AMBER if (k + int(r)) % 2 else "#ff7a5a", y=0, round_=0.95)
            p.group(q).move(x + 0.2, y - r - 0.02, zz)
    p.strip([(-8.2, 4.9), (9.6, 4.9)], 0.3, "#d9322b", 0.9, PLASTIC, y=-0.7)
    p.sheet(rrect(1.9, 1.5, 0.3, 1.6, 4.6), STEEL, t=0.4, mat=TIN, holes=[rrect(1.1, 0.7, 0.15, 1.6, 5.0)]).move(0, -1.0, 0)
    return p


def bx_eyes():
    """A box that is looking at you. Mismatched eyes, a painted grin, bolts for ears."""
    p = Piece(18)
    w, h = 15, 13
    boards(p, w, h - LEDGE, K, 1, patches=1)
    p.printed("hair", 0.3, 9.7, 3.6, -0.03, 0, K, w=13.6)
    p.eye(-3.0, 6.9, 1.35, -0.02, iris="#22b24c")
    p.eye(2.4, 7.3, 2.15, -0.02, iris="#d8201f", scribble=True)
    p.printed("mouth_grin", -0.2, 2.6, 3.2, -0.04, -3, K)
    for s in (-1, 1):
        p.bolt(s * 6.4, 1.2, 0.55)
        p.bolt(s * 6.4, 10.3, 0.55)
    ledge(p, w, 8, h, K)
    return p


def bx_flats():
    """Two floors of flats, washing out, someone's plants."""
    p = Piece(19)
    w, h = 21, 15
    boards(p, w, h - LEDGE, shade(TEAL, 1.0), 3, patches=0)
    p.slab(w + 1.0, 2.0, 0.8, K, layers=1).move(0, -1.3, 6.2)
    for i, x in enumerate((-7.2, -1.6, 4.4)):
        window(p, x, 8.4, 3.0, 3.1, (AMBER, "#ff8a5a", AMBER)[i], CREAM)
    for i, x in enumerate((-7.4, 0.2, 7.0)):
        window(p, x, 1.7, 3.3, 3.2, ("#ffd37a", AMBER, "#8fe7ff")[i], (CREAM, SAND, CREAM)[i])
    vent(p, 8.3, 9.0, 2.2, 1.7)
    cap(p, 8.3, 11.7, 0.75, CORAL)
    rail(p, -10.2, 10.2, 7.0, -1.25, 1.2)
    plant(p, 3.0, 7.0, -0.9, 1.0)
    plant(p, -9.3, 7.0, -0.9, 0.9, "#e6b03a", "#5bbf5a")
    laundry(p, (-10.4, -1.7, 5.6), (10.4, -1.7, 5.7), 0.5, 5)
    p.printed("green_dot", 7.9, 6.1 - 1.6 + 8.4, 0.9, -0.03, 0, TEAL)
    ledge(p, w, 8.2, h, K)
    return p


def bx_truss():
    """An open frame of lolly sticks with a capsule clipped in. You can see right through."""
    p = Piece(20)
    w, h = 14, 17
    top = h - LEDGE
    for y in (6.0, 0.0):
        dim = 0.7 if y else 1.0
        c = shade("#e2b26e", dim)
        for x in (-6, 6):
            lolly(p, (x, 0.4), (x, top - 0.3), 1.0, c, y, bolt=not y)
        lolly(p, (-6, 0.6), (6, top / 2), 0.7, shade(c, 0.93), y + 0.35, bolt=False)
        lolly(p, (6, 0.6), (-6, top / 2), 0.7, shade(c, 0.9), y + 0.5, bolt=False)
        lolly(p, (-6, top / 2), (6, top - 0.6), 0.7, shade(c, 0.9), y + 0.35, bolt=False)
        lolly(p, (-6, top / 2), (6, top / 2), 0.8, c, y - 0.1, bolt=not y)
    m = p.mark()
    p.sheet(rrect(8.4, 5.0, 1.6), CORAL, t=0.7, bevel=0.2, mat=PLASTIC)
    p.box(7.6, 4.0, 4.6, shade(CORAL, 0.7), mat=PLASTIC).move(0, 2.7, 0.2)
    window(p, 0, 1.0, 5.6, 2.9, "#ffd37a", SAND, n=2, round_=0.9, sill=False)
    p.group(m).move(0.4, 0.9, top / 2 + 0.5)
    p.neon([(-6, 0.4), (-6, top - 0.4)], PINK, r=0.13, y=-0.55, glow=5)
    p.neon([(6, 0.4), (6, top - 0.4)], PINK, r=0.13, y=-0.55, glow=5)
    ledge(p, w, 8.0, h, K)
    return p


def bx_hang():
    """A box on chains, swung out over the street."""
    p = Piece(21)
    w, h = 23, 15
    top = h - LEDGE
    p.box(8, 7, top, shade(K, 0.75)).move(6.5, 4.5, 0)
    boards(p, 8, top, K, 1, x=6.5, back=0, patches=2)
    p.slab(w, 5, 1.2, SAND, layers=1).move(-0.4, -0.6, top - 1.2)
    m = p.mark()
    boards(p, 11.5, 7.2, "#d8a35c", 2, back=5.4, patches=2)
    p.slab(12.4, 6.6, 0.8, K, layers=1).move(0, -0.4, 7.2)
    p.slab(12.4, 6.6, 0.8, K, layers=1).move(0, -0.4, -0.8)
    window(p, -2.6, 2.3, 3.6, 2.8, AMBER, CREAM)
    p.printed("this_way_up", 2.9, 3.6, 4.6, -0.04, -4, "#d8a35c")
    p.group(m).move(-4.9, -0.4, 1.6)
    for x in (-9.4, -0.6):
        p.chain((x, 1.0, 9.6), (x, 1.0, top - 1.1), 0.34)
        p.bolt(x, top - 0.6, 0.42, -0.6)
    p.neon([(-10.5, 0.55), (0.7, 0.55)], CYAN, r=0.16, y=0.4)
    p.digits(7, 6.5, 9.6, 3.0, -0.03, K)
    window(p, 6.5, 2.0, 3.0, 3.6, "#ff9f3a", CREAM)
    ledge(p, w - 2, 8.0, h, K)
    return p


def bx_sign():
    """A big sign on legs: the town says hello."""
    p = Piece(22)
    w = 25
    for x in (-9, -3, 3, 9):
        lolly(p, (x - 1.2, 0), (x, 6.5), 0.8, y=1.4)
        lolly(p, (x + 1.2, 0), (x, 6.5), 0.8, "#cf9c58", y=1.9)
    p.slab(w, 3.2, 1.0, K, layers=1).move(0, 0.2, 5.4)
    p.sheet(rrect(w - 1, 8.4, 1.4, 0, 6.6), NAVY, t=0.9, bevel=0.2)
    p.band(inset(rrect(w - 1, 8.4, 1.4, 0, 6.6), 0.7), 0.16, WHITE, y=-0.04)
    p.neon_text("BOXTOWN", 6.4, CYAN, 0.0, -0.45, 8.9, glow=5.5, r=0.2, font="TiltNeon-Regular")
    marquee(p, inset(rrect(w - 1, 8.4, 1.4, 0, 6.6), 0.35), AMBER, 1.35, 0.20, -0.1)
    return p


def bx_crown_open():
    """Top floor: an open box, lit from inside, packing foam spilling out."""
    p = Piece(23)
    w, h = 17, 9
    boards(p, w, h, K, 1, patches=2)
    p.printed("ship_label", -3.6, 5.0, 4.8, -0.04, -3, K)
    p.printed("par_avion", 4.4, 6.6, 1.9, -0.04, 5, K)
    p.printed("postmark", 4.2, 3.4, 2.8, -0.045, -8, K)
    flaps(p, w, h, K, d=8.4)
    p.panel(w - 0.8, 1.6, PULSE, AMBER, 0, 7.8, h, "unit")
    p.halo(0, h + 0.6, 7.5, AMBER, 1.6, 20, 0.55)
    r = random.Random(6)
    for i in range(16):
        p.ball(r.uniform(0.5, 0.95), "#fdf6e6", 7, 5, PAPER).move(r.uniform(-7.4, 7.4), r.uniform(0.9, 3.4), h + r.uniform(0.0, 1.1))
    antenna(p, 5.6, h, 8.5, 5.0)
    return p


def bx_crown_spool():
    """A cotton-reel water tower with a tilted ring of light."""
    p = Piece(24)
    for x in (-3.4, 3.4):
        for y in (0.8, 5.2):
            p.stick((x * 1.25, y, 0), (x, y, 6.0), 0.36, "#e2b26e", 7, WOOD)
    lolly(p, (-3.9, 1.0), (3.5, 5.2), 0.55, y=0.5, bolt=False)
    lolly(p, (3.9, 1.0), (-3.5, 5.2), 0.55, "#cf9c58", y=0.7, bolt=False)
    m = p.mark()
    p.tube(5.4, 1.1, "#e2b26e", 24, mat=WOOD, lid="#e8bd7c")
    p.tube(4.1, 5.6, CORAL, 24, mat=KNIT, scale=0.7).move(0, 0, 1.1)
    p.tube(5.4, 1.1, "#e2b26e", 24, mat=WOOD, lid="#e8bd7c").move(0, 0, 6.7)
    p.tube(4.6, 3.4, TEAL, 18, r2=0.0).move(0, 0, 7.8)
    p.group(m).move(0, 3.0, 5.8)
    p.bulb(0, 17.6, 0.36, REDN, 3.0, 5)
    ring = [(math.cos(a) * 7.4, 3.0 + math.sin(a) * 6.0, 10.2 + math.cos(a) * 1.7) for a in [math.tau * i / 40 for i in range(41)]]
    p.neon(ring[20:41], PINK, r=0.22, glow=5)
    p.neon(ring[0:21], shade(PINK, 0.6), r=0.2, glow=3)
    return p


def bx_crown_dish():
    """A pie-tin dish listening to the Moon, one blinking light."""
    p = Piece(25)
    boards(p, 11, 4.4, TEAL, 2, back=6, patches=0)
    ledge(p, 11, 6, 5.6, K, 0.7, 1.2, layers=1)
    vent(p, 3.2, 1.0, 2.4, 1.8)
    window(p, -2.4, 1.3, 3.4, 1.8, AMBER, CREAM, sill=False)
    p.stick((0, 3, 5.6), (0, 3, 10.0), 0.5, STEEL, 10, TIN)
    m = p.mark()
    n = 30
    prev = None
    for j in range(5):
        rr = 5.0 * j / 4
        zz = 0.085 * rr * rr
        ring = [p.bm.verts.new((math.cos(math.tau * i / n) * max(rr, 0.01), math.sin(math.tau * i / n) * max(rr, 0.01), zz)) for i in range(n)]
        if prev:
            fs = []
            for i in range(n):
                fs.append(p.bm.faces.new((prev[i], ring[i], ring[(i + 1) % n], prev[(i + 1) % n])))
            p._paint(fs, "#c9d0dc" if j < 4 else "#e8edf4", TIN, 1.0)
        prev = ring
    for i in range(3):
        a = math.tau * i / 3 + 0.4
        p.stick((math.cos(a) * 4.3, math.sin(a) * 4.3, 1.6), (0, 0, 4.4), 0.11, STEEL, 5, TIN)
    p.ball(0.62, REDN, 10, 7, NEON).move(0, 0, 4.4)
    p.group(m).turn(52, "X").turn(20, "Y").move(0.4, 2.4, 10.8)
    p.halo(1.8, 13.4, 2.6, REDN, -2.4, 14, 0.8)
    antenna(p, -4.6, 5.6, 7.0, 3.5, tip=CYAN)
    return p


def bx_crown_arrow():
    """A fairground arrow pointing at where you are going: up."""
    p = Piece(26)
    lolly(p, (-3.0, 0), (-1.2, 6), 0.8, y=1.0)
    lolly(p, (3.0, 0), (1.2, 6), 0.8, y=1.0)
    p.box(9, 5, 1.4, K).move(0, 3.0, 0)
    o = shift(arrow(17, 11.5, 0, 0, 0.42, 0.44), 0, 12.0, 1, 90)
    p.sheet(o, CORAL, t=1.1, bevel=0.22)
    p.band(offset(o, -1.35), 0.18, WHITE, y=-0.04)
    marquee(p, offset(o, -0.62), AMBER, 1.25, 0.25, -0.1, 4.2)
    p.neon(offset(o, 0.38), CYAN, r=0.16, y=0.4, closed=True)
    return p


def bx_bridge():
    """A footbridge between towers: board deck, string cables, lamps."""
    p = Piece(27)
    L = 46
    p.slab(L, 6, 1.7, K).move(0, 0, 0)
    for x in (-13, 13):
        for s in (0.6, 5.0):
            lolly(p, (x, 1.7), (x, 13.5), 1.1, y=s, bolt=s < 1)
        p.sheet(rrect(2.6, 1.4, 0.4, x, 12.9), CORAL, t=0.5, mat=PLASTIC).move(0, 0.2, 0)
        p.bulb(x, 15.0, 0.42, AMBER, 0.6, 5)
        for k in range(1, 5):
            for d in (-1, 1):
                p.stick((x, 0.5, 13.0 - k * 0.5), (x + d * k * 2.6, 0.5, 1.8), 0.055, CREAM, 4, PAPER)
    rail(p, -L / 2 + 0.5, L / 2 - 0.5, 1.7, 0.1, 1.2, 2.6)
    string_lights(p, (-13, -0.2, 11.6), (13, -0.2, 11.6), 2.0, (AMBER, PINK, CYAN), 13)
    p.neon([(-L / 2 + 0.4, -0.5), (L / 2 - 0.4, -0.5)], CYAN, r=0.17, y=0.6)
    arch = arc(8.6, 180, 360, 18, 0, 0.0)
    for a, b in zip(arch[2:-2], arch[3:-2]):
        pass
    p.printed("handle", 0, 0.85, 0.95, -0.03, 0, CORE)
    return p


def bx_lamp():
    """Street lamp: a bendy straw."""
    p = Piece(31)
    p.tube(0.9, 0.7, INK, 12, mat=PLASTIC, r2=0.7).move(0, 0, 0)
    p.tube(0.27, 8.2, WHITE, 10, mat=PLASTIC).move(0, 0, 0.6)
    for i in range(7):
        z = 1.2 + i * 1.05
        p.tube(0.285, 0.5, CORAL, 10, mat=PLASTIC, open_=True).move(0, 0, z)
    pts = [(math.sin(a) * 1.5 * 1.0 + 0, 0, 8.8 + math.sin(a) * 1.2) for a in ()]
    path = [(0, 0, 8.8), (0.12, 0, 9.5), (0.5, 0, 10.1), (1.1, 0, 10.4), (1.9, 0, 10.45), (2.7, 0, 10.4)]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        p.stick(a, b, 0.33 if i % 2 else 0.27, CORAL if i % 2 else WHITE, 10, PLASTIC)
    p.tube(1.25, 0.9, TEAL, 14, r2=0.35, mat=TIN, open_=True).move(2.9, 0, 9.6)
    p.ball(0.62, AMBER, 12, 8, NEON).move(2.9, 0, 9.45)
    p.halo(2.9, 9.3, 4.6, AMBER, -0.7, 18, 0.8)
    return p


def bx_parcels():
    """Parcels waiting for the van."""
    p = Piece(32)
    speck_box(p, -2.6, 0, 4.4, 3.4, K, label="recycle")
    speck_box(p, 1.8, 0, 3.6, 4.4, SAND, y=0.5, label="stamp_moon")
    speck_box(p, -1.6, 3.4, 3.2, 2.6, shade(K, 0.88), y=0.4, tilt=-4, label="barcode")
    speck_box(p, 4.6, 0, 1.8, 1.6, CORAL, y=-0.6, tape=False)
    p.eye(4.3, 0.95, 0.30, -0.62, iris="#2c7be0")
    p.eye(5.0, 0.95, 0.38, -0.62, iris="#2c7be0")
    speck_box(p, 1.7, 4.4, 2.0, 1.4, K, y=0.6, tilt=9)
    return p


def bx_vend():
    """A drinks machine from a cereal box."""
    p = Piece(33)
    p.box(4.0, 3.0, 6.6, CORAL, mat=PLASTIC).move(0, 1.7, 0)
    p.sheet(rrect(4.2, 6.8, 0.4), CORAL, t=0.4, mat=PLASTIC)
    p.panel(2.4, 4.2, SCREEN, CYAN, -0.6, -0.03, 2.0, "unit")
    p.neon(rrect(2.7, 4.5, 0.3, -0.6, 1.85), CYAN, r=0.09, y=-0.1, closed=True, glow=5)
    for i in range(4):
        cap(p, 1.35, 5.6 - i * 0.95, 0.32, (AMBER, TEAL, WHITE, "#7a45d6")[i], -0.03)
    p.box(2.4, 0.3, 0.8, INK, mat=PLASTIC).move(-0.6, -0.2, 0.6)
    p.printed("smiley", 1.35, 1.2, 0.9, -0.04, 10, CORAL)
    return p


def bx_tree():
    """A tree, as remembered by someone with scissors: pencil trunk, layered felt."""
    p = Piece(34)
    p.tube(0.42, 5.2, "#f0b52a", 6, mat=WOOD).move(0, 0.6, 0)
    p.tube(0.9, 0.5, KRAFT3, 10).move(0, 0.6, 0)
    for i, (x, z, r, c) in enumerate(((0.2, 7.6, 3.4, "#17806b"), (-1.5, 6.4, 2.4, "#1f9c7c"), (1.8, 6.6, 2.1, "#28b388"), (0.3, 9.4, 1.9, "#35c997"))):
        o = scallop(r, 9 + i, r * 0.16, 5, x, z, p.rng)
        p.sheet(o, c, t=0.5, mat=KNIT, bevel=0.12, side_mat=PAPER).move(0, 0.9 - i * 0.45, 0)
        p.stitch(offset(o, -0.4), -0.05 + 0.9 - i * 0.45, shade(c, 1.7), 0.5, 0.45, 0.09)
    p.printed("button", 0.4, 7.2, 0.9, -0.55, 0, "#35c997")
    return p


def bx_poster():
    """A hoarding with whatever is on this week."""
    p = Piece(35)
    lolly(p, (-3.6, 0), (-3.6, 7.2), 0.6, y=0.6)
    lolly(p, (3.6, 0), (3.6, 7.2), 0.6, y=0.6)
    boards(p, 9.2, 5.8, shade(K, 0.9), 2, z=1.6, back=0, t=0.4, patches=0)
    p.printed("poster_moon", -2.4, 4.5, 4.6, -0.04, -2, K)
    p.printed("vote_box", 2.0, 4.3, 4.2, -0.04, 3, K)
    p.bulb(-2.4, 7.9, 0.24, AMBER, -0.8, 6)
    p.bulb(2.2, 7.9, 0.24, AMBER, -0.8, 6)
    p.stick((-2.4, 0.4, 7.4), (-2.4, -0.8, 8.0), 0.05, INK, 4, PLASTIC)
    p.stick((2.2, 0.4, 7.4), (2.2, -0.8, 8.0), 0.05, INK, 4, PLASTIC)
    return p


def bx_nothrow():
    p = Piece(36)
    p.stick((0, 0.2, 0), (0, 0.2, 5.4), 0.16, STEEL, 7, TIN)
    p.sheet(rrect(2.9, 3.7, 0.2, 0, 4.0), GOLDY, t=0.2, mat=PAPER).move(0, -0.15, 0)
    p.printed("no_throwing", 0, 5.85, 3.5, -0.19, 0, GOLDY)
    p.bolt(0, 7.45, 0.13, -0.17, STEEL)
    return p


GOLDY = "#f3b21d"


def bx_hydrant():
    """A glue bottle that found honest work."""
    p = Piece(37)
    p.tube(0.95, 0.3, INK, 12, mat=PLASTIC)
    p.tube(0.78, 2.0, "#f7f3ea", 14, mat=PLASTIC).move(0, 0, 0.3)
    p.tube(0.8, 0.6, "#2c7be0", 14, mat=PLASTIC, open_=True).move(0, 0, 0.9)
    p.tube(0.78, 0.7, "#f7f3ea", 14, r2=0.35, mat=PLASTIC).move(0, 0, 2.3)
    p.tube(0.36, 0.9, CORAL, 10, r2=0.14, mat=PLASTIC).move(0, 0, 3.0)
    return p


# --- things that move --------------------------------------------------------------------------------------
def bx_van():
    """A small box van, drawn on headlights, bottle-cap wheels."""
    p = Piece(41)
    p.box(5.2, 3.0, 3.6, K).move(-1.2, 1.7, 0.8)
    p.sheet(rect(5.2, 3.6, -1.2, 0.8), K, t=0.25, bevel=0.08)
    p.printed("par_avion", -1.2, 2.8, 1.5, -0.03, 0, K)
    p.box(2.2, 2.8, 2.6, CORAL, mat=PLASTIC).move(2.6, 1.7, 0.8)
    p.sheet([(1.5, 0.8), (3.9, 0.8), (3.9, 2.2), (3.2, 3.6), (1.5, 3.6)], CORAL, t=0.25, mat=PLASTIC, bevel=0.08).move(0, 0.05, 0)
    p.panel(1.1, 1.0, WINDOW, "#8fe7ff", 2.5, 0.0, 2.2, ((3, 0), (4, 0), (4, 1), (3, 1)))
    for x in (-2.6, 2.4):
        cap(p, x, 0.75, 0.75, INK, 0.0)
    p.bulb(4.0, 1.3, 0.2, "#fff0c0", 0.4, 7)
    p.bulb(-3.85, 1.3, 0.15, REDN, 0.4, 6)
    p.neon([(-3.6, 0.45), (3.6, 0.45)], CYAN, r=0.08, y=0.3, glow=7)
    return p


def bx_car():
    p = Piece(42)
    p.sheet(smooth([(-2.6, 0.5), (2.7, 0.5), (2.7, 1.3), (1.6, 1.5), (0.8, 2.5), (-1.3, 2.5), (-2.0, 1.6), (-2.7, 1.4)], 1), TEAL, t=2.4, mat=TIN, bevel=0.2)
    p.panel(1.0, 0.65, WINDOW, "#ffd37a", -0.75, -0.03, 1.6, ((5, 0), (6, 0), (6, 1), (5, 1)))
    p.panel(0.75, 0.65, WINDOW, "#ffd37a", 0.45, -0.03, 1.6, ((6, 0), (7, 0), (7, 1), (6, 1)))
    for x in (-1.6, 1.7):
        cap(p, x, 0.6, 0.6, "#3a3550", 0.0)
    p.bulb(2.75, 1.05, 0.17, "#fff0c0", 0.3, 7)
    p.bulb(-2.7, 1.1, 0.13, REDN, 0.3, 6)
    return p


def bx_drone():
    """A parcel drone: bottle caps, a box, one worried eye."""
    p = Piece(43)
    speck_box(p, 0, -1.4, 2.6, 2.2, K, y=-1.0, label="recycle")
    p.eye(-0.1, 1.55, 0.72, -0.9, iris="#f3b21d")
    p.sheet(rrect(5.6, 0.4, 0.18, 0, 1.0), STEEL, t=0.5, mat=TIN).move(0, -0.2, 0)
    for s in (-1, 1):
        p.tube(0.12, 0.7, STEEL, 6, mat=TIN).move(s * 2.6, 0, 1.3)
        p.bulb(s * 2.6, 0.8, 0.13, (REDN, LIME)[s > 0], -0.5, 6)
    return p


def bx_blade():
    """Drone propeller, spun by the game."""
    p = Piece(44)
    p.sheet(rrect(2.6, 0.28, 0.13, 0, -0.14), WHITE, t=0.06, mat=PLASTIC, bevel=0.0)
    return p


DECK = {"top": "#d9b07a", "slab": K, "road": "#5b5570", "road_mat": CARD, "wall": shade(K, 0.95), "wall2": "#b98e55", "low": KRAFT3, "paint": "#efe6d0",
        "tube": PINK, "tube2": CYAN, "pipe": "#e8604c", "win": AMBER, "print_a": "fragile", "print_b": "handle"}


def bx_deck_a():
    return deck(Piece(51), "a", DECK)


def bx_deck_b():
    return deck(Piece(52), "b", DECK)


def bx_deck_c():
    return deck(Piece(53), "c", DECK)


NEON_POWER = 20.0
PROPS = [
    ("bx_deck_a", bx_deck_a, 0.75), ("bx_deck_b", bx_deck_b, 0.75), ("bx_deck_c", bx_deck_c, 0.75),
    ("bx_door", bx_door, 1.0), ("bx_port", bx_port, 1.0), ("bx_club", bx_club, 0.8), ("bx_barcode", bx_barcode, 0.9), ("bx_comb", bx_comb, 1.0),
    ("bx_fold", bx_fold, 0.9), ("bx_tubes", bx_tubes, 0.9), ("bx_eyes", bx_eyes, 1.0), ("bx_flats", bx_flats, 1.0), ("bx_truss", bx_truss, 0.8),
    ("bx_hang", bx_hang, 0.9), ("bx_sign", bx_sign, 0.9), ("bx_crown_open", bx_crown_open, 0.9), ("bx_crown_spool", bx_crown_spool, 0.9),
    ("bx_crown_dish", bx_crown_dish, 0.9), ("bx_crown_arrow", bx_crown_arrow, 0.8), ("bx_bridge", bx_bridge, 0.7),
    ("bx_lamp", bx_lamp, 1.3), ("bx_parcels", bx_parcels, 1.4), ("bx_vend", bx_vend, 1.3), ("bx_tree", bx_tree, 1.2), ("bx_poster", bx_poster, 1.2),
    ("bx_nothrow", bx_nothrow, 1.3), ("bx_hydrant", bx_hydrant, 1.2), ("bx_van", bx_van, 1.4), ("bx_car", bx_car, 1.4), ("bx_drone", bx_drone, 1.5), ("bx_blade", bx_blade, 1.0),
]
AIRBORNE = ("bx_drone", "bx_blade", "bx_bridge", "bx_deck_a", "bx_deck_b", "bx_deck_c")
