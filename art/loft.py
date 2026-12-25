"""The loft: the place above the sky, where everything hangs from.

Whoever climbs higher than anybody should finds out how it is done. The sky is a cloth, hung on a beam with clothes pegs.
Behind it: the skies of the other districts, rolled up, the weather (one watering can, one fan), a box of spare stars,
and the Stagehand, which is exactly that.

Heights: the beam stands on z = 0 of its prop and is 6 high. Hanging things have their origin at the hook.
"""
from skyhook_x import globe, lathe, links, own_light
from parts import *

SHRIK, STEN, TYPE = "Shrikhand-Regular", "SairaStencilOne-Regular", "SpecialElite-Regular"
W = 44.0                                              # one length of beam
DARK, DARKER, DUSK = "#3a3358", "#262143", "#4d4470"
SKIES = (("BOXTOWN", "#c2437f", "#4f7fae"), ("MIXTAPE MILE", "#8f3fb8", "#4a3c9c"), ("NIGHT MARKET", "#d4643c", "#5b2f49"),
         ("HARBOUR", "#2a9aa0", "#28508f"), ("CLOCKWORKS", "#b9782f", "#57344f"), ("SKYHOOK", "#7b5fd0", "#2b2764"))


def tag(p, words, x, z, w=6.4, size=1.5, y=-0.6, deg=4.0, col=CREAM, ink=INK, string=2.2, font=TYPE):
    """A cardboard luggage tag with a label typed on it. words: one line or two. x, z: the hole."""
    b = p.mark()
    lines = words if isinstance(words, (list, tuple)) else [words]
    h = 1.0 + len(lines) * size * 0.92
    o = [(-w / 2, -h - 0.9), (w / 2, -h - 0.9), (w / 2, -1.1), (w / 2 - 1.2, 0.35), (-w / 2 + 1.2, 0.35), (-w / 2, -1.1)]
    p.sheet(o, col, t=0.22, mat=PAPER, bevel=0.05, holes=[circle(0.34, 12, 0, -0.45)])
    p.sheet(circle(0.62, 16, 0, -0.45), "#d8322a", t=0.08, mat=PLASTIC, holes=[circle(0.33, 12, 0, -0.45)]).move(0, -0.09, 0)
    for i, s in enumerate(lines):
        p.text(s, size, ink, 0, font, 0, -0.02, -1.35 - (i + 1) * size * 0.88 + size * 0.16, res=1)
    p.band([(-w / 2 + 0.35, -h - 0.6), (w / 2 - 0.35, -h - 0.6)], 0.10, "#d8322a", y=-0.03, closed=False)
    p.wire([(0, 0.0, -0.45), (0.25, 0.25, string * 0.5), (0, 0.5, string)], 0.09, "#e9dcc0", PAPER, k=4)
    return p.group(b).turn(-deg, "Y").move(x, y, z)


def peg(p, x, z, y=0.0, s=1.0, col="#d9b27a", deg=0.0):
    """A clothes peg as tall as a front door. z: where its jaws end."""
    b = p.mark()
    o = [(-0.95, 0), (-0.62, 1.6), (-0.86, 2.2), (-0.62, 2.8), (-0.95, 3.6), (-1.05, 7.4), (-0.75, 7.9), (0.75, 7.9), (1.05, 7.4), (0.95, 3.6), (0.62, 2.8), (0.86, 2.2), (0.62, 1.6), (0.95, 0)]
    p.sheet(o, col, t=0.85, mat=WOOD, bevel=0.16, scale=1.4, turned=True)
    p.sheet(o, shade(col, 0.72), t=0.85, mat=WOOD, bevel=0.0, scale=1.4, turned=True).move(0, 1.5, 0)
    for i in range(3):                                             # the spring
        p.wire([(math.cos(math.tau * k / 14) * (0.95 - 0.03 * i), -0.10 - 0.14 * i, 3.2 + math.sin(math.tau * k / 14) * (0.95 - 0.03 * i)) for k in range(14)], 0.12, STEEL, TIN, closed=True, k=5)
    p.stick((-1.35, -0.30, 3.2), (1.35, -0.30, 3.2), 0.12, STEEL, 5, TIN)
    return p.group(b).size(s).turn(deg, "Y").move(x, y, z)


def beam(k):
    """One length of the beam with the hem of the sky pegged to it."""
    p = Piece(700 + k)
    r = p.rng
    # the girder: two flanges of double-wall board, a planed web between them
    p.slab(W, 6.4, 1.5, KRAFT, layers=2, joints=False).move(0, -0.8, 0)
    p.slab(W, 6.4, 1.5, KRAFT, layers=2, joints=False).move(0, -0.8, 4.5)
    n = 3
    for i in range(n):
        w = W / n
        p.sheet(rect(w - 0.10, 3.0, -W / 2 + w * (i + 0.5), 1.5), mix("#b98a4c", "#a5783e", r.random()), t=0.5, mat=WOOD, bevel=0.06, scale=0.8)
    for x in [-W / 2 + W / n * i for i in range(1, n)]:              # plates over the joints
        p.sheet(chamfer(3.4, 2.5, 0.35, x, 1.75), STEEL, t=0.22, mat=TIN, bevel=0.07).move(0, -0.22, 0)
        for dx in (-1.05, 1.05):
            for z in (2.35, 3.65):
                p.bolt(x + dx, z, 0.24, -0.22, IRON)
    if k == 0:
        p.text("SKY No. 1", 1.9, "#3b2416", 0, STEN, -16.2, -0.02, 2.3, res=1)
        p.text("THIS SIDE DOWN", 1.2, "#3b2416", 0, STEN, 16.3, -0.02, 2.55, res=1)
        p.printed("arrows_code", 3.6, 3.0, 1.9, -0.03, 180, "#b0823f")
        patch(p, -3.4, 3.1, 1.5, "#b0823f")
    else:
        p.text("MIND YOUR HEAD", 1.2, "#3b2416", 0, STEN, -16.3, -0.02, 2.55, res=1)
        p.text("MOON SIDE", 1.65, "#3b2416", 0, STEN, 16.2, -0.02, 2.4, res=1)
        p.printed("chalk_moon", 3.6, 3.0, 2.4, -0.03, -8, "#b0823f")
        p.printed("chalk_tally", -3.6, 3.0, 1.7, -0.03, 5, "#b0823f")
    # rope lashings where two lengths meet
    for s in (-1, 1):
        for i in range(3):
            x = s * (W / 2 - 0.45 - i * 0.62)
            p.wire([(x, -1.05, -0.25), (x + 0.06, -1.12, 3.0), (x, -1.05, 6.25)], 0.30, "#dcc79a", KNIT, k=7)
            p.stick((x, -1.0, 6.2), (x, 5.6, 6.2), 0.30, "#cdb685", 6, KNIT)
    # the hem of the sky: a band of sailcloth, brass eyes, a zigzag seam, folds where nobody pulls
    span = W / 4
    top = lambda x: -1.55 - 1.25 * abs(math.sin(math.pi * (x + W / 2) / span)) ** 1.5      # hangs through between the pegs
    fold = lambda x, z: 0.55 * math.sin(math.tau * x / span * 1.0 + 0.6) * min(1.0, (-z - 1.0) / 5.0)
    m = p.mark()
    xs = [-W / 2 + W * i / 88 for i in range(89)]
    zs = [0.0, 0.16, 0.38, 0.62, 0.84, 1.0]
    low = -7.6
    before = p._begin()
    grid = [[p.bm.verts.new((x, 1.6 + fold(x, top(x) + (low - top(x)) * t), top(x) + (low - top(x)) * t)) for t in zs] for x in xs]
    kk = 1.2 / METRES[DENIM]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            q = (grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j], grid[i][j])
            f = p._face(q, "#d9c9a4" if j < 4 else "#c9b78f", DENIM, [(v.co.x * kk, v.co.z * kk) for v in q])
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            f.smooth = True
    p._end(before)
    p.group(m)
    on = lambda x, y, z: (x, 1.6 + fold(x, z) + y, z)
    zz = [(-W / 2 + W * i / 110, low + 0.75 + (0.42 if i % 2 else 0.0)) for i in range(111)]
    p.band(zz, 0.13, "#c8452f", y=-0.10, closed=False).warp(on)
    p.stitch([(-W / 2, low + 0.25), (W / 2, low + 0.25)], -0.10, "#fff6df", 0.7, 0.45, 0.12, closed=False).warp(on)
    for i in range(4):
        x = -W / 2 + span * (i + 0.5)
        for dx in (-2.6, 0.0, 2.6):                                  # brass eyes
            z = top(x + dx) - 0.95
            p.sheet(circle(0.52, 16), BRASS, t=0.16, mat=TIN, bevel=0.05, holes=[circle(0.26, 12)]).move(*on(x + dx, -0.22, z))
            p.wire([on(x + dx, -0.15, z), on(x + dx * 1.02, -0.7, z + 1.0), (x + dx * 1.05, -0.9, 0.2)], 0.13, "#efe3c6", KNIT, k=5)
    for i in range(5):                                                  # the pegs hold it where it is highest
        x = -W / 2 + span * i
        if abs(x) < W / 2 - 1:
            peg(p, x, -4.5, -2.3, 1.0, ("#dcb47c", "#cfa56c", "#e3bd88")[i % 3], r.uniform(-3, 3))
    p.text("FRONT OF HOUSE" if k == 0 else "WASH COLD, DRY FLAT", 1.25, "#7a2f3c", 0, STEN, 0 if k == 0 else 0.4, 0, -5.9, res=0).warp(lambda x, y, z: (x, 1.6 + min(fold(q / 10, z) for q in range(int(x * 10) - 3, int(x * 10) + 4, 3)) - 0.07, z))
    return p


def wall(k):
    """Backstage: boards painted black a hundred times, and what people chalked on them. Fades into the dark above."""
    p = Piece(710 + k)
    r = p.rng
    H, n = 46.0, 9
    w = W / n
    for i in range(n):
        x = -W / 2 + w * (i + 0.5)
        c = mix(DARK, DARKER, r.uniform(0.0, 0.7))
        z = 0.0
        for h, dim in ((13.0, 1.0), (12.0, 0.72), (11.0, 0.46), (10.0, 0.26)):
            p.sheet(rect(w - 0.12, h - 0.1, x, z), shade(c, dim), t=0.4, mat=WOOD, bevel=0.07, scale=0.6, turned=True)
            z += h
    for z in (13.0, 36.0):
        p.sheet(rect(W, 1.5, 0, z - 0.75), shade(DUSK, 0.8 if z < 20 else 0.35), t=0.5, mat=WOOD, bevel=0.08, scale=0.8).move(0, -0.5, 0)
    if k == 2:
        pass
    elif k == 0:
        p.printed("chalk_moon", -14.0, 8.4, 6.0, -0.05, -6, DARK)
        p.printed("chalk_plane", -5.6, 9.6, 3.4, -0.05, 8, DARK)
        p.printed("chalk_tally", 2.6, 8.8, 2.8, -0.05, -4, DARK)
        p.text("TO DO", 1.7, "#cfd6ea", 0, SHRIK, 11.8, -0.05, 10.0, res=0)
        for i, s in enumerate(("hang moon", "sweep up stars", "more boxes", "tea")):
            p.text(s, 1.25, "#aeb7d2", 0, TYPE, 12.4, -0.05, 8.1 - i * 1.55, res=0)
            p.band([(7.6, 8.1 - i * 1.55), (8.4, 8.1 - i * 1.55), (8.4, 8.9 - i * 1.55), (7.6, 8.9 - i * 1.55)], 0.10, "#aeb7d2", y=-0.05)
            if i in (0, 2):
                p.band([(7.7, 8.6 - i * 1.55), (8.0, 8.2 - i * 1.55), (8.9, 9.4 - i * 1.55)], 0.16, "#7df0b0", y=-0.07, closed=False)
    else:
        # the way out: a door ajar with light behind it
        p.sheet(rect(8.6, 13.4, -13.0, 0), "#151129", t=0.3, mat=PLASTIC).move(0, -0.3, 0)
        p.panel(6.8, 12.2, NEON, "#ffc27a", -13.0, -0.42, 0.2)
        p.halo(-13.0, 6.0, 12.0, "#ff9a4a", -1.2, 20, 0.35, phase=0.1)
        m = p.mark()
        p.sheet(rect(6.6, 12.0, -3.3, 0), "#6b5a92", t=0.5, mat=WOOD, bevel=0.1, scale=0.8, turned=True)
        for z in (2.0, 7.0):
            p.sheet(rect(4.6, 3.6, -3.3, z), "#7e6ca6", t=0.2, mat=WOOD, bevel=0.1, turned=True).move(0, -0.2, 0)
        p.ball(0.42, BRASS, 12, 8, TIN).move(-6.0, -0.9, 5.8)
        p.group(m).turn(52, "Z").move(-9.6, -0.6, 0.2)
        p.sheet(rrect(7.4, 2.7, 0.4, -13.0, 14.4), "#0d3b2c", t=0.6, mat=PLASTIC, bevel=0.12).move(0, -0.7, 0)
        p.text("EXIT", 2.1, "#7dffc0", 0.08, STEN, -13.0, -0.78, 14.95, res=0, mat=NEON)
        p.halo(-13.0, 15.7, 7.5, "#35e08c", -1.0, 18, 0.55, phase=0.6)
        p.printed("poster_moon", 0.5, 7.0, 8.0, -0.05, -3, DARK)
        p.printed("no_throwing", 7.6, 7.6, 5.4, -0.05, 4, DARK)
        p.text("NO PAPER PLANES", 1.15, "#cfd6ea", 0, STEN, 14.8, -0.05, 9.0, res=0)
        p.text("BACKSTAGE", 1.15, "#cfd6ea", 0, STEN, 14.8, -0.05, 7.5, res=0)
    # k == 2: nothing but boards, something else hangs in front of them
    # ropes going up into the dark, made fast on cleats
    for x in ((-20.0, -9.8, 5.5, 19.9), (-20.2, -5.4, 4.3, 20.3), (-17.6, -16.4, 17.0, 18.6))[k]:
        p.wire([(x, -0.9, 4.0), (x + r.uniform(-0.3, 0.3), -1.0, 20.0), (x, -0.9, H)], 0.20, "#8d7f6a", KNIT, k=5)
        p.sheet(rrect(2.2, 0.7, 0.3, x, 3.6), IRON, t=0.4, mat=TIN, bevel=0.1).move(0, -0.9, 0)
    return p


def rolls():
    """The other skies, rolled up, each with a slip of paper on a string. One place is empty: that one is in use."""
    p = Piece(720)
    for x in (-15.0, 15.0):                                             # the rack
        p.sheet(rect(1.6, 15.5, x, 0), "#a77a44", t=6.0, mat=WOOD, bevel=0.14, scale=0.8, turned=True).move(0, -0.6, 0)
        p.sheet(circle(1.15, 18, x, 15.5), BRASS, t=0.5, mat=TIN, bevel=0.14).move(0, -0.9, 0)
    for z in (0.4, 5.2, 10.0):
        p.slab(30.0, 5.2, 0.8, KRAFT2, layers=1, joints=False).move(0, 0.2, z)
    q = 0
    for row, z in enumerate((3.0, 7.8, 12.6)):
        for s in (-1, 1):
            name, c, c2 = SKIES[q]
            q += 1
            x0 = s * 7.1
            if name == "BOXTOWN":                                    # in use
                p.text("IN USE", 1.5, "#ffe39a", 0, STEN, x0, 0.34, z - 0.6, res=0)
                p.band([(x0 - 3.4, z - 1.1), (x0 + 3.4, z - 1.1), (x0 + 3.4, z + 1.2), (x0 - 3.4, z + 1.2)], 0.14, "#ffe39a", y=0.33)
                p.sheet(rect(13.2, 3.8, x0, z - 1.7), "#5a3f2a", t=0.2, mat=WOOD, turned=False).move(0, 0.4, 0)
                continue
            m = p.mark()
            p.tube(1.75, 12.6, c, 22, mat=PAPER, axis="X", scale=1.2, lid=shade(c, 0.8)).move(-6.3, 0, 0)
            p.tube(1.80, 4.4, c2, 22, mat=PAPER, axis="X", scale=1.2, open_=True).move(1.9, 0, 0)
            p.disc(1.72, 0.1, "#f3e6c8", 22, PAPER, hole=0.95).turn(90, "Z").move(6.32, 0, 0)
            for i in range(9):                                            # a few stars on the outside
                a = math.radians(p.rng.uniform(200, 340))
                x = p.rng.uniform(2.3, 5.9)
                p.decal(star(0.26, 0.11, 4), "#fff3cf", PAPER, y=0).turn(math.degrees(a) + 90, "X").move(x, math.cos(a) * 1.0 * 0 - 1.84 * math.cos(a + math.pi / 2), math.sin(a) * 0)
            for x in (-4.6, 0.6):                                        # string round the roll
                p.wire([(x, math.cos(math.tau * i / 16) * 1.86, math.sin(math.tau * i / 16) * 1.86) for i in range(16)], 0.13, "#efe3c6", KNIT, closed=True, k=5)
            p.group(m).move(x0, 2.4, z)
            b = p.mark()
            p.sheet(rrect(1.2 + len(name) * 0.66, 1.6, 0.2, 0, -0.8), CREAM, t=0.1, mat=PAPER, bevel=0.03)
            p.text(name, 0.98, INK, 0, STEN, 0, -0.02, -0.34, res=0)
            p.group(b).turn(p.rng.uniform(-3, 3), "Y").move(x0 - 1.7, 0.35, z)
    return p


def shelf():
    """What a stagehand needs for the night: paint, tea, a radio, something green."""
    p = Piece(721)
    p.slab(27.0, 6.0, 1.0, KRAFT2, layers=1, joints=False).move(0, 0, 2.6)
    for x in (-11.0, 11.0):
        p.box(1.4, 5.0, 2.6, "#a77a44", WOOD, side="#8a6237").move(x, 3.0, 0)
    z = 3.6

    def tin(x, r, h, c, label, drip=True):
        b = p.mark()
        lathe(p, [(r, 0), (r, h), (r * 1.06, h + 0.05), (r * 1.06, h + 0.35), (r * 0.94, h + 0.35), (r * 0.94, h)], STEEL, TIN, 24, cols=[STEEL, STEEL, "#d5dbe6", "#d5dbe6", "#7f8696"])
        lid_ = p.disc(r * 0.94, 0.1, c, 24, PLASTIC).turn(-90, "X").move(0, 0, h + 0.12)
        if drip:
            for a, l in ((-62, 2.0), (-46, 1.0), (47, 2.4), (62, 1.2)):
                t = math.radians(a - 90)
                p.wire([(math.cos(t) * r * 1.07, math.sin(t) * r * 1.07, h + 0.3), (math.cos(t) * r * 1.10, math.sin(t) * r * 1.10, h - l * 0.5), (math.cos(t) * r * 1.07, math.sin(t) * r * 1.07, h - l)], 0.20, c, PLASTIC, k=6)
        m = p.mark()
        for i in range(7):
            p.sheet(rect(r * 0.24, h * 0.46, (i - 3) * r * 0.24, h * 0.14), CREAM, t=0, mat=PAPER).move(0, -0.05, 0)
        for i, s in enumerate(label):
            p.text(s, 0.66, INK, 0, STEN, 0, -0.07, h * 0.14 + h * 0.46 - 0.86 - i * 0.76, res=0)
        p.group(m).warp(lambda x_, y_, z_: (math.sin(x_ / r) * (r + 0.03 - y_), -math.cos(x_ / r) * (r + 0.03 - y_), z_))
        p.group(b).move(x, 2.8, z)
    tin(-10.4, 1.9, 4.4, "#27408f", ("NIGHT", "BLUE"))
    tin(-5.9, 1.7, 3.6, "#ff6d5a", ("SUN", "SET"))
    tin(-8.2, 1.55, 3.4, "#fff2c4", ("MOON", "SHINE"))
    p.group(p.mark())
    # a brush, left in the paint
    p.stick((-8.6, 1.7, z + 3.0), (-6.9, 1.2, z + 8.6), 0.26, "#c2452e", 8, WOOD, r2=0.34)
    # tea
    b = p.mark()
    lathe(p, [(1.35, 0), (1.5, 0.3), (1.55, 2.9), (1.40, 2.9), (1.34, 2.3)], "#e8432f", PLASTIC, 24, cols=["#e8432f", "#e8432f", "#ffd9b0", "#b7301f"])
    p.disc(1.36, 0.08, "#8a4a20", 22, PLASTIC).turn(-90, "X").move(0, 0, 2.3)
    p.wire([(1.45, 0, 2.4), (2.5, 0, 2.2), (2.55, 0, 1.0), (1.45, 0, 0.7)], 0.26, "#e8432f", PLASTIC, k=8)
    p.printed("chalk_star", 0, 1.5, 1.6, -1.62, 0, "#e8432f")
    p.group(b).move(-0.4, 2.0, z)
    for i, (dx, dz) in enumerate(((0.0, 0), (0.7, 0.8))):                 # steam, cut from paper
        s = smooth([(-0.18, 0), (0.42, 0.9), (0.0, 1.9), (0.5, 3.1), (0.28, 3.2), (-0.3, 2.0), (0.16, 1.0), (-0.4, 0.1)][::-1], 2)
        p.sheet(shift(s, -0.6 + dx, z + 3.2 + dz), "#f3f6ff", t=0.10, mat=PAPER).move(0, 1.9 + i * 0.3, 0)
    # the radio plays what the orchestra plays
    b = p.mark()
    p.box(6.6, 2.6, 4.2, "#8a4e2a", WOOD, trim=0.10).move(0, 1.3, 0)
    p.sheet(rrect(3.0, 3.0, 0.4, -1.4, 0.6), "#e0c48a", t=0.12, mat=DENIM, scale=2.0).move(0, -0.12, 0)
    for i in range(5):
        p.band([(-2.7, 1.0 + i * 0.52), (-0.1, 1.0 + i * 0.52)], 0.12, "#6b3a1e", y=-0.15, closed=False)
    p.panel(2.2, 1.0, EQ, "#ffb54a", 1.9, -0.06, 2.5, uv="unit")
    for x in (1.2, 2.5):
        p.sheet(circle(0.42, 14, x, 1.3), BRASS, t=0.3, mat=TIN, bevel=0.1).move(0, -0.3, 0)
    p.stick((2.8, 1.6, 4.2), (4.6, 1.8, 9.0), 0.08, STEEL, 5, TIN)
    p.ball(0.20, "#e8432f", 8, 6, PLASTIC).move(4.6, 1.8, 9.0)
    p.group(b).turn(-4, "Z").move(4.6, 1.2, z)
    plant(p, 10.4, z, 2.6, 1.9, "#d9724a", "#2fae7a")
    return p


def hook(p, y=0.0):
    """Everything up here hangs on the same iron hook."""
    p.wire([(0, y, 0.6), (0, y, -0.2), (0.55, y, -0.7), (0.5, y, -1.5), (-0.15, y, -1.75), (-0.6, y, -1.3)], 0.24, IRON, TIN, k=7)
    return p


def lamp():
    """The big light in the upper left of every picture. Somebody wrote on it what everybody knows."""
    p = Piece(722)
    p.sheet(chamfer(3.6, 2.0, 0.4, 0, -0.6), IRON, t=1.6, mat=TIN, bevel=0.14).move(0, -0.8, 0)      # clamp
    p.bolt(0, 0.4, 0.42, -0.8, BRASS)
    p.stick((0, 0, -0.4), (0, 0, -2.6), 0.36, IRON, 8, TIN)
    # the yoke
    p.wire([(-4.0, 0, -7.0), (-4.1, 0, -3.6), (-3.0, 0, -2.6), (3.0, 0, -2.6), (4.1, 0, -3.6), (4.0, 0, -7.0)], 0.34, "#4a4e63", TIN, k=7)
    b = p.mark()
    prof = [(1.2, 5.2), (2.4, 5.0), (2.9, 4.2), (2.9, 1.6), (3.3, 1.2), (3.3, -1.6), (3.65, -1.9), (3.65, -2.6), (3.2, -2.6)]
    lathe(p, prof, "#39405e", TIN, 32, cols=["#2c3049", "#39405e", "#39405e", "#454d70", "#39405e", "#d8322a", "#d8322a", "#c62a22"])
    for z in (2.2, 2.9, 3.6):                                                 # cooling ribs
        lathe(p, [(2.9, z - 0.16), (3.25, z - 0.10), (3.25, z + 0.10), (2.9, z + 0.16)], "#565f86", TIN, 28)
    lathe(p, [(0.02, -1.9), (1.6, -2.2), (3.15, -2.0)], "#39415f", PLASTIC, 24)
    for a in range(4):                                                          # barn doors
        o = [(-2.9, 0), (2.9, 0), (3.6, -3.3), (-3.6, -3.3)][::-1]
        m = p.mark()
        p.sheet(o, "#2c3049", t=0.16, mat=TIN, bevel=0.05, back=True)
        p.group(m).turn(-24 if a != 2 else -30, "X").move(0, -3.5, -2.5).turn(90 * a, "Z")
    p.group(b).turn(-34, "X").turn(-26, "Y").move(0, 0, -7.0)
    for s in (-1, 1):
        p.sheet(cog(0.95, 9, 0.16), BRASS, t=0.5, mat=TIN, bevel=0.12).turn(90 * s, "Z").move(s * 4.3, 0, -7.0)
    p.cable((0.5, 0.3, -1.0), (2.6, 1.6, -5.0), 1.2, 0.14, INK, 7)
    tag(p, ("KEY LIGHT", "DO NOT TOUCH"), -8.2, -6.4, 8.6, 1.35, -1.0, 5, string=3.4, ink="#b3221b")
    return p


def lamp_glow():
    """Only the light in the glass, so the game can put it out."""
    p = Piece(723)
    lathe(p, [(0.02, -2.25), (1.6, -2.45), (3.13, -2.12)], "#ffe3a6", NEON, 24)
    p.turn(-34, "X").turn(-26, "Y").move(0, 0, -7.0)
    c = sum((v.co for v in p.last), Vector()) / len(p.last)
    p.halo(c.x, c.z, 9.5, "#ffd38a", c.y - 2.6, 24, 1.0, phase=0.2)
    p.halo(c.x, c.z, 4.2, "#fff3d6", c.y - 2.8, 18, 0.9, phase=0.2)
    return p


def can():
    """Rain. The holes in the rose are the clouds."""
    p = Piece(724)
    hook(p)
    b = p.mark()
    blue, light = "#2f74c9", "#8fc4ff"
    lathe(p, [(2.9, 0), (3.0, 0.3), (2.7, 5.4), (2.85, 5.6), (2.85, 5.9), (2.55, 5.9), (2.5, 5.0)], blue, TIN, 30, cols=[blue, blue, light, light, light, shade(blue, 0.6)], soft=True)
    p.disc(2.5, 0.08, "#123a72", 24, PLASTIC).turn(-90, "X").move(0, 0, 5.0)
    for z in (1.2, 4.4):
        lathe(p, [(3.02 - z * 0.055, z - 0.14), (3.10 - z * 0.055, z), (3.02 - z * 0.055, z + 0.14)], light, TIN, 30)
    p.wire([(2.4, 0, 1.0), (4.6, 0, 2.4), (6.6, 0, 6.2)], 0.62, blue, TIN, k=12, r2=0.42)                       # spout
    m = p.mark()
    lathe(p, [(0.5, 0), (1.45, 1.2), (1.5, 1.4), (0.02, 1.75)], light, TIN, 22, cols=[blue, light, light])
    for r_, n in ((0.0, 1), (0.55, 6), (1.05, 11)):
        for i in range(n):
            a = math.tau * i / n
            p.ball(0.11, INK, 6, 4, PLASTIC).move(math.cos(a) * r_, math.sin(a) * r_, 1.72 - 0.22 * (r_ / 1.05) ** 2)
    p.group(m).turn(32, "Y").move(6.5, 0, 6.0)
    p.wire([(-2.3, 0, 1.2), (-4.7, 0, 2.2), (-4.9, 0, 5.4), (-3.0, 0, 7.6), (-0.2, 0, 8.6), (2.2, 0, 7.4), (2.6, 0, 5.8)], 0.36, light, TIN, k=8)   # one handle for everything
    p.eye(-0.6, 3.2, 0.72, -2.95, iris="#19c3a8")
    p.eye(1.2, 3.35, 0.56, -2.72, iris="#f0b32c")
    p.group(b).move(0.9, 0, -10.2)
    tag(p, "RAIN", -4.6, -8.6, 5.2, 1.9, -1.4, -5, string=2.6, font=STEN, ink="#1f5fbf")
    return p


def rope():
    """Goes up into the dark, like everything here. Origin at its lower end."""
    p = Piece(747)
    p.wire([(0.04 * (i % 2), 0, i * 4.0) for i in range(12)], 0.21, "#dcc79a", KNIT, k=6)
    p.wire([(0, -0.24, 0.5), (0.24, 0, 0.7), (0, 0.24, 0.9), (-0.24, 0, 1.1), (0, -0.24, 1.3)], 0.12, "#c8432f", KNIT, k=5)
    return p


def drop():
    """One drop: blue paper on a thread."""
    p = Piece(725)
    o = smooth([(0, 1.5), (-0.30, 0.75), (-0.62, 0.1), (-0.52, -0.5), (0, -0.78), (0.52, -0.5), (0.62, 0.1), (0.30, 0.75)][::-1], 2)
    p.sheet(o, "#5ab0ff", t=0.10, mat=PAPER, bevel=0.03, back=True)
    p.decal(shift(smooth([(-0.12, 0.35), (-0.36, -0.05), (-0.28, -0.4), (-0.12, -0.2)], 1), 0, 0), "#e6f5ff", y=-0.03)
    return own_light(p)


def fan():
    """Wind. Without the blades: those turn."""
    p = Piece(726)
    p.sheet(chamfer(2.8, 1.8, 0.35, 0, -0.5), IRON, t=1.4, mat=TIN, bevel=0.12).move(0, -0.7, 0)
    p.stick((0, 0, -0.4), (0, 0, -4.2), 0.42, "#e9e2cf", 10, PLASTIC)
    b = p.mark()
    lathe(p, [(0.02, 2.9), (1.3, 2.7), (1.75, 1.6), (1.75, 0.2), (1.2, 0.0)], "#1fae92", PLASTIC, 26, cols=["#1fae92", "#1fae92", "#26c7a7", "#159076"])
    p.group(b).turn(90, "X").move(0, 2.6, -8.4)
    # the cage: rings and ribs, behind and in front
    for y, r_ in ((0.9, 4.2), (-0.35, 4.6), (-1.5, 3.9)):
        p.wire([(math.cos(math.tau * i / 36) * r_, y, -8.4 + math.sin(math.tau * i / 36) * r_) for i in range(36)], 0.13 if y != -0.35 else 0.26, "#e9e2cf" if y != -0.35 else "#1fae92", TIN, closed=True, k=6)
    for i in range(18):
        a = math.tau * i / 18
        c, s = math.cos(a), math.sin(a)
        p.wire([(c * 0.9, -1.7, -8.4 + s * 0.9), (c * 3.0, -1.7, -8.4 + s * 3.0), (c * 3.9, -1.5, -8.4 + s * 3.9), (c * 4.6, -0.35, -8.4 + s * 4.6)], 0.075, "#e9e2cf", TIN, k=4)
    p.sheet(circle(1.05, 24, 0, -8.4), "#d8322a", t=0.3, mat=PLASTIC, bevel=0.10).move(0, -2.0, 0)
    p.sheet(star(0.66, 0.29, 5, 0, -8.4), "#ffe39a", t=0.1, mat=PAPER).move(0, -2.1, 0)
    tag(p, "WIND", -5.6, -6.8, 5.6, 1.9, -1.6, 4, string=2.8, font=STEN, ink="#0e8a70")
    return p


def blades():
    """Four slips of coloured board. Turns about its middle."""
    p = Piece(727)
    for i, c in enumerate(("#26c7a7", "#f3e6c8", "#26c7a7", "#f3e6c8")):
        m = p.mark()
        o = smooth([(-0.35, 0.3), (-1.5, 1.7), (-1.55, 3.1), (-0.5, 3.75), (0.65, 3.4), (0.75, 1.6), (0.3, 0.3)][::-1], 2)
        p.sheet(o, c, t=0.14, mat=PLASTIC, bevel=0.05, back=True)
        p.group(m).turn(20, "Z").turn(90 * i, "Y")
    p.disc(0.75, 0.5, "#159076", 20, PLASTIC).move(0, -0.3, 0)
    return own_light(p)


def box_():
    """Spare stars. The bottom has never been a good one."""
    p = Piece(728)
    hook(p)
    p.wire([(-4.2, 0, -5.4), (0, 0, -1.55), (4.2, 0, -5.4)], 0.17, "#dcc79a", KNIT, k=6)
    b = p.mark()
    w, h, d = 9.0, 6.2, 5.4
    p.sheet(rect(w, h, 0, 0), KRAFT, t=0.5, bevel=0.10, holes=[rrect(2.4, 0.9, 0.42, 0, 4.7)]).move(0, -d / 2, 0)
    for s in (-1, 1):
        p.sheet(rect(d, h, 0, 0), shade(KRAFT, 0.8), t=0.5, bevel=0.06).turn(90 * s, "Z").move(s * w / 2, 0, 0)
    p.sheet(rect(w - 0.6, h, 0, 0), shade(KRAFT, 0.42), t=0.4).move(0, d / 2 - 0.4, 0)
    p.strip([(w / 2, h - 0.1), (w / 2 + 0.5, h + 0.5), (w / 2 + 3.0, h + 1.7)], d, KRAFT, t=0.4, y=-d / 2)       # the top, open
    p.strip([(-w / 2 - 2.6, h + 2.3), (-w / 2 - 0.5, h + 0.6), (-w / 2, h - 0.1)], d, KRAFT, t=0.4, y=-d / 2)
    p.text("SPARE", 1.75, "#3b2416", 0, STEN, 0, -d / 2 - 0.03, 2.7, res=1)
    p.text("STARS", 1.75, "#3b2416", 0, STEN, 0, -d / 2 - 0.03, 0.95, res=1)
    p.tape((-4.4, 3.95), (-1.6, 4.4), 0.9, y=-d / 2 - 0.05)
    p.printed("fragile", 3.1, 4.9, 1.5, -d / 2 - 0.04, 7, KRAFT)
    for x, z, r_, deg, c in ((-2.9, 6.9, 1.6, 12, "#ffe08a"), (0.1, 7.5, 1.95, -8, "#fff3cf"), (2.8, 6.8, 1.5, 22, "#ffc85a"), (-1.3, 6.3, 1.2, 30, "#ffb52e"), (1.6, 6.2, 1.15, -30, "#ffe08a")):
        p.sheet(shift(star(r_, r_ * 0.46), x, z, 1.0, 0), c, t=0.22, mat=PAPER, bevel=0.06).turn(deg, "Y", (x, 0, z)).move(0, -0.4 + 0.3 * p.rng.random(), 0)
    p.group(b).move(0, 0, -11.4)
    return p


def lid_():
    """The two flaps under the box. Origin at the hinge, the flap hangs to the right."""
    p = Piece(729)
    p.sheet(rect(4.4, 5.0, 2.2, -2.5), shade(KRAFT, 0.92), t=0.3, bevel=0.06, back=True).turn(90, "X")
    return p


def spare():
    """The understudy: papier-mache over a balloon, one eye glued on, the smile only drawn."""
    p = Piece(730)
    hook(p)
    p.wire([(0, 0, -1.5), (0.1, 0, -3.4)], 0.18, "#dcc79a", KNIT, k=6)
    news = lambda d: (("#e9e2cc", NEWS) if (int((d.x + 2) * 5) + int((d.z + 2) * 6)) % 3 == 0 else (("#e3dabd", PAPER) if d.z < 0.25 or d.x < -0.2 else ("#c9d3ea", BUBBLE)))
    m = p.mark()
    globe(p, 7.0, news, 34, 19, bump=lambda d: 0.012 * math.sin(d.x * 9) * math.cos(d.z * 8))
    p.group(m).move(0, 0, -10.2)
    c = (0, -10.2)
    p.eye(c[0] - 2.4, c[1] + 1.5, 1.45, -6.0, iris="#3aa0ff")
    p.band([(c[0] + 2.4 + math.cos(math.tau * i / 26) * 1.45, c[1] + 1.5 + math.sin(math.tau * i / 26) * 1.45) for i in range(26)], 0.13, "#5b6890", y=-6.55)
    p.printed("chalk_star", c[0] + 2.4, c[1] + 1.5, 1.2, -6.6, 0, "#e3dabd")
    p.band([(c[0] + math.cos(math.radians(a)) * 3.6, c[1] - 0.3 + math.sin(math.radians(a)) * 2.9) for a in range(205, 336, 8)], 0.15, "#5b6890", y=-6.75, closed=False)
    tag(p, ("SPARE", "NOT DRY"), 5.6, -13.2, 6.0, 1.45, -7.2, -6, string=2.4)
    return p


def cloud(k):
    """A cloud on a coat hanger."""
    p = Piece(731 + k)
    p.wire([(-0.35, 0, 0.35), (0.1, 0, 0.75), (0.55, 0, 0.3), (0.05, 0, -0.5), (0.0, 0, -1.3)], 0.16, STEEL, TIN, k=6)
    p.wire([(0, 0, -1.3), (-5.2, 0, -3.4), (-4.8, 0, -3.9), (4.8, 0, -3.9), (5.2, 0, -3.4), (0, 0, -1.3)], 0.16, STEEL, TIN, k=6)
    rows = (((-6.0, 1.6, 2.6), (-2.4, 3.0, 3.7), (2.2, 3.6, 4.2), (6.2, 1.8, 2.8)), ((-5.0, 2.2, 3.1), (-0.6, 3.8, 4.4), (4.4, 2.2, 3.4), (7.4, 1.0, 1.9)))[k]
    for i, (s, col, y) in enumerate(((1.0, "#8fa6dc", 0.0), (0.80, "#c4d4f7", -0.5), (0.56, "#f6f8ff", -1.0))):
        o = shift(dome([(x * s, z * s, r_ * s) for x, z, r_ in rows], 64), (i - 1) * 0.7, -11.4 + i * 0.3)
        p.sheet(o, col, t=0.35, mat=CARD if i == 0 else PAPER, bevel=0.10, scale=1.2).move(0, y, 0)
    for x in (-3.6, 3.6):
        p.wire([(x, -0.2, -3.9), (x * 1.02, -0.3, -6.0 - 1.0 * (k == 0))], 0.12, "#efe3c6", KNIT, k=5)
        peg(p, x * 1.02, -8.2, -1.3, 0.36, "#e8432f" if k else "#dcb47c", 0)
    return p


def bag():
    """Sandbags: day on one rope, night on the other."""
    p = Piece(735)
    for x, z, name, c in ((-2.6, -7.0, "DAY", "#d9b27a"), (2.6, -10.6, "NIGHT", "#6c6aa8")):
        p.wire([(x * 0.9, 0, 0.4), (x, 0, z + 3.0)], 0.18, "#dcc79a", KNIT, k=6)
        b = p.mark()
        lathe(p, [(0.03, -3.2), (1.9, -3.1), (2.35, -2.0), (2.25, -0.2), (1.5, 1.6), (0.55, 2.5), (0.60, 2.9), (0.9, 3.4)], c, DENIM, 22, cols=[c] * 7, scale=1.4)
        p.wire([(math.cos(math.tau * i / 12) * 0.66, math.sin(math.tau * i / 12) * 0.66, 2.62) for i in range(12)], 0.16, "#8e1f3f", KNIT, closed=True, k=5)
        m = p.mark()
        p.text(name, 1.15, "#2b2036", 0, STEN, 0, 0, -1.7, res=0)
        p.group(m).warp(lambda x_, y_, z_: (math.sin(x_ / 2.3) * 2.37, -math.cos(x_ / 2.3) * 2.37, z_))
        p.group(b).move(x, 0, z)
    return p


def thumb(p, a, b, c, r, color):
    pts = [Vector(a) * (1 - t) ** 2 + Vector(b) * 2 * t * (1 - t) + Vector(c) * t * t for t in [i / 8 for i in range(9)]]
    p.wire([tuple(q) for q in pts], r, color, DENIM, k=12, r2=r * 0.92)
    p.ball(r * 0.98, color, 12, 9, DENIM).move(*c)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    return p


def hand(grip):
    """The Stagehand: a work glove with two eyes, a headset and a watch that is always right. Comes from above, wrist at the origin."""
    p = Piece(740 + grip)
    skin, palm, cuff = "#e2a34a", "#b9702c", "#c8372b"
    m = p.mark()
    p.ball(3.0, skin, 26, 16, DENIM, scale=1.1)
    p.size(1.0, 0.58, 1.08).move(0, 0, -3.9)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    if grip:                                                              # three fingers and a thumb meet on the letter
        for x, z, dx, l in ((-1.5, -5.6, 0.5, 3.6), (0.2, -6.2, 0.1, 3.7), (1.8, -5.6, -0.4, 3.5)):
            thumb(p, (x, -0.1, z), (x + dx * 0.2, -1.2, z - l * 0.62), (x + dx, 0.0, z - l), 1.02, skin)
        thumb(p, (2.6, 0.3, -3.4), (4.6, 0.5, -5.4), (2.0, 0.6, -8.8), 1.02, shade(skin, 0.92))
    else:                                                                    # wide open: bye, then
        for x, z, dx, l in ((-1.9, -5.5, -1.9, 3.5), (-0.1, -6.3, -0.2, 4.0), (1.7, -5.7, 1.5, 3.6)):
            thumb(p, (x, -0.1, z), (x + dx * 0.55, -0.5, z - l * 0.6), (x + dx, 0.0, z - l), 1.02, skin)
        thumb(p, (2.5, 0.1, -3.0), (4.6, -0.3, -3.6), (6.0, 0.0, -5.6), 1.02, skin)
    # leather over the knuckles, sewn on
    o = smooth([(-2.4, -5.3), (-2.1, -6.3), (0, -6.9), (2.2, -6.3), (2.5, -5.2), (0, -5.6)][::-1], 1)
    on = lambda x, y, z: (x, -1.72 * math.sqrt(max(0.05, 1 - (x / 3.05) ** 2 - ((z + 3.9) / 3.3) ** 2 * 0.85)) + y - 0.12, z)
    p.sheet(o, palm, t=0.0, mat=DENIM, scale=1.4).warp(on)
    p.stitch(inset(o, 0.22), -0.05, CREAM, 0.36, 0.26, 0.09).warp(on)
    # cuff
    b = p.mark()
    p.tube(2.5, 3.0, cuff, 26, r2=2.9, mat=KNIT, open_=True)
    for f in {f for v in p.last for f in v.link_faces}:
        f.smooth = True
    p.wire([(math.cos(math.tau * i / 28) * 2.95, math.sin(math.tau * i / 28) * 2.95, 2.95) for i in range(28)], 0.36, "#f3e6c8", KNIT, closed=True, k=8)
    p.wire([(math.cos(math.tau * i / 28) * 2.52, math.sin(math.tau * i / 28) * 2.52, 0.1) for i in range(28)], 0.30, "#f3e6c8", KNIT, closed=True, k=8)
    p.disc(2.7, 0.1, "#1c1730", 24, PLASTIC).turn(-90, "X").move(0, 0, 2.6)
    p.group(b).size(1, 0.66, 1).move(0, 0, -2.0)
    # a watch: half past showtime
    p.sheet(circle(1.15, 24, 0, -0.9), BRASS, t=0.5, mat=TIN, bevel=0.16).move(0, -2.25, 0)
    p.sheet(circle(0.90, 22, 0, -0.9), CREAM, t=0.0, mat=PAPER).move(0, -2.28, 0)
    p.band([(0, -0.9), (0, -0.25)], 0.14, INK, y=-2.31, closed=False)
    p.band([(0, -0.9), (0.42, -1.15)], 0.16, INK, y=-2.31, closed=False)
    for a in range(0, 360, 30):
        p.band([(math.cos(math.radians(a)) * 0.70, -0.9 + math.sin(math.radians(a)) * 0.70), (math.cos(math.radians(a)) * 0.82, -0.9 + math.sin(math.radians(a)) * 0.82)], 0.08, INK, y=-2.30, closed=False)
    # the face
    p.eye(-1.05, -3.75, 1.02, -1.80, iris="#3a9be8")
    p.eye(1.15, -3.6, 0.88, -1.72, iris="#58c04a")
    for x0, x1, z0, z1 in ((-2.1, -0.3, -2.45, -2.25), (0.4, 1.95, -2.3, -2.62)):                       # eyebrows of string
        p.wire([(x0, -1.65, z0), ((x0 + x1) / 2, -2.15, (z0 + z1) / 2 + 0.32), (x1, -1.65, z1)], 0.20, "#4a2a16", KNIT, k=6)
    # headset: who else would be told when the sun goes down
    p.wire([(-3.05, 0.2, -3.8), (-2.7, 0.1, -1.9), (0, 0.0, -1.35), (2.7, 0.1, -1.9), (3.05, 0.2, -3.8)], 0.20, "#23253a", PLASTIC, k=7)
    p.sheet(circle(1.0, 18), "#23253a", t=0.7, mat=PLASTIC, bevel=0.2).turn(-68, "Z").move(-3.05, -0.35, -4.1)
    p.wire([(-3.0, -0.9, -4.7), (-2.6, -2.2, -5.5), (-1.2, -2.7, -5.45)], 0.11, "#23253a", PLASTIC, k=5)
    p.ball(0.34, "#d8322a", 10, 8, KNIT).move(-1.0, -2.75, -5.45)
    p.group(m)
    return p


def arm():
    """Striped sleeve, one link of it."""
    p = Piece(745)
    p.tube(2.1, 6.0, "#23253a", 22, mat=KNIT, open_=True)
    for z in (0.7, 2.7, 4.7):
        p.tube(2.16, 0.9, "#f3e6c8", 22, mat=KNIT, open_=True).move(0, 0, z)
    p.size(1, 0.66, 1)
    return p


def board():
    """The lit sign over the stage door."""
    p = Piece(746)
    for s in (-1, 1):
        links(p, (s * 7.6, 0, 1.0), (s * 7.6, 0, -2.6), 0.5, STEEL)
    b = p.mark()
    p.sheet(rrect(19.0, 6.0, 0.8, 0, 0), "#8e1f2a", t=1.2, mat=PLASTIC, bevel=0.24)
    p.sheet(rrect(17.6, 4.6, 0.5, 0, 0.7), "#3a0d16", t=0.1, mat=PLASTIC).move(0, -0.1, 0)
    p.text("QUIET PLEASE", 1.9, "#ff5a4a", 0.10, STEN, 0, -0.2, 3.1, res=0, mat=NEON)
    p.text("SKY IN USE", 1.9, "#ffd9a0", 0.10, STEN, 0, -0.2, 1.1, res=0, mat=NEON)
    p.halo(0, 3.0, 12.0, "#ff4a3a", -0.9, 22, 0.42, phase=0.3)
    for x in (-8.7, 8.7):
        for z in (0.7, 5.3):
            p.bolt(x, z, 0.26, 0.0, BRASS)
    p.group(b).move(0, 0, -8.4)
    return p


PROPS = [
    ("lf_beam_a", lambda: beam(0), 0.75), ("lf_beam_b", lambda: beam(1), 0.75),
    ("lf_wall_a", lambda: wall(0), 0.28), ("lf_wall_b", lambda: wall(1), 0.28), ("lf_wall_c", lambda: wall(2), 0.2),
    ("lf_rolls", rolls, 0.6), ("lf_shelf", shelf, 0.8),
    ("lf_lamp", lamp, 1.0), ("lf_shine", lamp_glow, 0.2), ("lf_can", can, 1.0), ("lf_drop", drop, 0.6),
    ("lf_fan", fan, 0.9), ("lf_blades", blades, 0.6), ("lf_box", box_, 1.0), ("lf_lid", lid_, 0.6),
    ("lf_spare", spare, 0.8), ("lf_cloud_a", lambda: cloud(0), 0.5), ("lf_cloud_b", lambda: cloud(1), 0.5), ("lf_bag", bag, 0.8),
    ("lf_hand", lambda: hand(1), 1.4), ("lf_palm", lambda: hand(0), 1.4), ("lf_arm", arm, 0.8), ("lf_board", board, 0.5), ("lf_rope", rope, 0.3),
]
AIRBORNE = tuple(q[0] for q in PROPS)
TWO_SIDED = ("lf_hand", "lf_palm", "lf_arm", "lf_can", "lf_lid", "lf_lamp")
NEON_POWER = 16.0
