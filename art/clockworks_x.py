"""World 5, set pieces: the alarm clock, the ornithopter, the Foreman, the Punch Clock, where the winds come from,
the big machines, and every wheel and rod the district script hangs into the storeys."""
from clockworks import *

DEN, DEN2 = "#4a67a0", "#6c89bd"                        # denim, and denim turned up
FACE = "#bd8a52"
B = 0.8                                                 # tooth size of the big wheels: radius = teeth * B / 2


def live(p):
    """Lit by the lamp as it turns, not from the light map."""
    for f in p.bm.faces:
        if f[p.edge] == 0:
            f[p.edge] = 1
    return p


def girder(p, a, b, w=1.6, color=IR, y=0.0, t=0.35, n=0, fine=False):
    """A flat iron beam with round holes, from a to b (XZ). fine: with a worked edge, for what stands in front."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    n = n or max(1, int(l / (w * 1.7)))
    m = p.mark()
    holes = [circle(w * 0.27, 7 if fine else 6, -l / 2 + l * (i + 0.5) / n, 0) for i in range(n)]
    p.sheet(rrect(l + w * 0.8, w, w * 0.42, 0, -w / 2, 2), color, t=t, mat=CARD, holes=holes, bevel=min(0.12, w * 0.09) if fine else 0.0)
    p.group(m).turn(-math.degrees(math.atan2(b.y - a.y, b.x - a.x)), "Y")
    c = (a + b) / 2
    return p.move(c.x, y, c.y)


def links(p, a, b, r, color=STL):
    """A chain for whoever counts triangles: flat links by turns from the front and from the side."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    d.normalize()
    q = Vector((d.z, 0, -d.x)).normalized()
    n = max(2, round(L / (r * 2.1)))
    m = p.mark()
    for i in range(n):
        c = a + d * (L * (i + 0.5) / n)
        h = L / n * 0.74
        if i % 2:
            vs = [c - q * r * 0.17 - d * h, c + q * r * 0.17 - d * h, c + q * r * 0.17 + d * h, c - q * r * 0.17 + d * h]
            f = p.bm.faces.new([p.bm.verts.new(v) for v in vs])
            p._paint((f,), shade(color, 0.8), TIN, 1.0, edge=True)
        else:
            out = [(0, -1), (0.8, -0.62), (0.8, 0.62), (0, 1), (-0.8, 0.62), (-0.8, -0.62)]
            ring = [[p.bm.verts.new(c + q * u * r * k + d * v * h * (1.0 if k == 1 else 0.72)) for u, v in out] for k in (1.0, 0.5)]
            for j in range(6):
                jj = (j + 1) % 6
                f = p.bm.faces.new((ring[0][j], ring[0][jj], ring[1][jj], ring[1][j]))
                p._paint((f,), color, TIN, 1.0, edge=True)
    p.group(m)
    for f in {f for v in p.last for f in v.link_faces}:
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    return p


def pane(p, x, z, w, h, glow=WARM, frame=BR2, y=0.0):
    """A window for a tenth of the price: a lit room and a frame."""
    m = p.mark()
    k = p.rng.randint(0, 60)
    p.panel(w, h, WINDOW, glow, x, y - 0.03, z, ((k + 0.02, 0.02), (k + 0.98, 0.02), (k + 0.98, 0.98), (k + 0.02, 0.98)))
    p.sheet(rect(w + 0.5, h + 0.5, x, z - 0.25), frame, t=0.2, bevel=0.0, holes=[rect(w, h, x, z)]).move(0, y - 0.2, 0)
    return p.group(m)


def dot(p, x, z, r, color, y=0.0, glow=5.0, phase=0.05):
    """A little lamp: a disc of light and its halo."""
    m = p.mark()
    p.sheet(circle(r, 8, x, z), color, t=0, mat=NEON).move(0, y - 0.02, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (phase, 0.5)
    if glow:
        p.halo(x, z, r * glow, color, y - 0.12, 8, 0.8, phase)
    return p.group(m)


def pencil(p, a, b, r, color, y=0.0, n=6):
    """A pencil from its rubber (a) to its tip (b), XZ."""
    A, C = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
    d = C - A
    l = d.length
    m = p.mark()
    lathe(p, [(0, 0), (r * 0.95, 0.05), (r * 0.95, r * 1.6)], n, "#d98a86", PAPER, smooth_=False)
    lathe(p, [(r * 1.08, r * 1.5), (r * 1.08, r * 3.0)], n, STL, TIN, smooth_=False)
    lathe(p, [(r, r * 2.9), (r, l - r * 4.2)], n, color, WOOD, smooth_=False)
    lathe(p, [(r, l - r * 4.2), (r * 0.30, l - r * 1.2)], n, "#e0bb84", WOOD, smooth_=False)
    lathe(p, [(r * 0.30, l - r * 1.2), (0, l)], n, INK, PLASTIC, smooth_=False)
    p.group(m)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in p.last:
        v.co = q @ v.co + A
    return p


# --- wheels and rods for the storeys, turned by the district script ---------------------------------------------------------------
def cx_cog_a():
    """Twelve teeth, tin."""
    return gear(Piece(201), 0, 0, 12, "#b9b6b4", t=0.7, mat=TIN, arms=4, hub=0.34, rim=0.72)


def cx_cog_b():
    """Eighteen teeth, board."""
    return gear(Piece(202), 0, 0, 18, "#c08f50", t=0.9, arms=5, hub=0.28, rim=0.74)


def far_cog(n, arms, hub, rim, color, mat, seed):
    """The same wheel for the towers in the distance: one flat sheet."""
    p = Piece(seed)
    R, w = n * M / 2, 360 / arms
    k = 15 if arms >= 5 else 18
    p.sheet(cog_out(n, M), color, t=0, mat=mat, holes=[sector(R * hub * 1.25, R * rim, w * i + k, w * (i + 1) - k, 3, 0, 0, 4) for i in range(arms)])
    p.sheet(circle(R * hub, 10), shade(color, 0.85), t=0, mat=mat).move(0, -0.12, 0)
    return p


def cx_cog_af():
    return far_cog(12, 4, 0.34, 0.72, "#b9b6b4", TIN, 204)


def cx_cog_bf():
    return far_cog(18, 5, 0.28, 0.74, "#c08f50", CARD, 205)


def cx_needle():
    """The needle of the gauge, pointing up from its pivot."""
    p = Piece(203)
    p.sheet([(-0.42, -1.5), (0.42, -1.5), (0.16, 0), (0.06, 4.6), (0, 4.95), (-0.06, 4.6), (-0.16, 0)], "#b01c24", t=0.12, mat=PAPER, bevel=0.0)
    disc(p, 0, 0, 0.55, -0.0, 0.3, BR, TIN, 12, 0.06)
    return p


def cx_sewbar():
    """What goes up and down in the sewing machine. Origin at its clamp."""
    p = Piece(204)
    p.tube(0.2, 5.0, STL, 7, mat=TIN).move(0, 0, 0)
    p.box(0.8, 0.7, 0.7, STL, mat=TIN).move(0, 0, -0.3)
    p.stick((0, 0, -0.2), (0, 0, -3.0), 0.10, "#dfe2ea", 5, TIN, r2=0.03)
    return p


def cx_key():
    """The key. Turns on its shaft, so it has two sides."""
    p = Piece(205)
    o = smooth([(-0.9, 0), (0.9, 0), (1.0, 2.0), (2.6, 2.2), (5.6, 2.6), (6.6, 4.8), (5.6, 7.2), (2.8, 7.6), (0.9, 6.2), (-0.9, 6.2), (-2.8, 7.6), (-5.6, 7.2), (-6.6, 4.8), (-5.6, 2.6), (-2.6, 2.2), (-1.0, 2.0)], 1)
    h = [circle(1.45, 12, s * 3.9, 4.9) for s in (-1, 1)]
    for k in (0, 1):
        p.sheet(o, BR, t=0.35, mat=TIN, holes=h, bevel=0.12).move(0, -0.35, 0)
        if k:
            p.turn(180, "Z")
    lathe(p, [(1.05, -0.4), (1.05, 1.6), (0.7, 1.8)], 10, BR2, TIN, smooth_=False)
    return live(p)


def cx_handwheel():
    """The valve wheel."""
    p = Piece(206)
    R = 3.9
    p.wire([(math.cos(math.tau * i / 22) * R, 0, math.sin(math.tau * i / 22) * R) for i in range(22)], 0.42, "#b5301f", PLASTIC, closed=True, k=6)
    for i in range(5):
        a = math.tau * i / 5 + 0.3
        p.stick((math.cos(a) * 0.7, 0, math.sin(a) * 0.7), (math.cos(a) * R, 0, math.sin(a) * R), 0.26, "#b5301f", 5, PLASTIC)
        p.ball(0.55, "#b5301f", 7, 4, PLASTIC).move(math.cos(a) * (R + 0.15), -0.1, math.sin(a) * (R + 0.15))
    disc(p, 0, 0, 1.0, 0.1, 0.6, BR, TIN, 12, 0.1)
    return nut(p, 0, 0, 0.5, -0.5, STL)


def cx_drive():
    """A driving wheel for the machines under the street."""
    p = Piece(207)
    r = 2.12
    holes = [sector(r * 0.34, r * 0.76, 60 * i + 10, 60 * (i + 1) - 10, 3) for i in range(6)]
    p.sheet(circle(r, 22), "#8f95a3", t=0.5, mat=TIN, holes=holes, bevel=0.1)
    p.sheet(sector(r * 0.40, r * 0.9, 205, 335, 6), OX, t=0.2, mat=TIN, bevel=0.05).move(0, -0.2, 0)
    disc(p, 0, 0, 0.5, 0, 0.35, BR, TIN, 10)
    return p


def cx_rod():
    """The rod that couples two of them. Origin at its middle, pins 12 m apart."""
    p = Piece(208)
    o = [(-6.0, -0.34), (-5.4, -0.2), (5.4, -0.2), (6.0, -0.34), (6.5, 0), (6.0, 0.34), (5.4, 0.2), (-5.4, 0.2), (-6.0, 0.34), (-6.5, 0)]
    p.sheet(o, "#c9ccd6", t=0.2, mat=TIN, bevel=0.05)
    p.sheet(rect(8.0, 0.14, 0, -0.07), OX, t=0, mat=PAPER).move(0, -0.02, 0)
    for s in (-1, 1):
        nut(p, s * 6.0, 0, 0.24, 0, BR)
    return p


# --- wheels thirty metres across --------------------------------------------------------------------------------------------------------
def big(seed, teeth, color, mat, arms, rim, face):
    p = Piece(seed)
    R = teeth * B / 2
    gear(p, 0, 0, teeth, color, m=B, t=1.8, mat=mat, arms=arms, hub=0.2, rim=rim, bevel=0.22, bolt=False)
    p.sheet(circle(R * (rim + 0.13), 36, 0, 0), face, t=0.4, mat=mat, holes=[circle(R * (rim + 0.02), 30, 0, 0)], bevel=0.12).move(0, -0.4, 0)
    n = 6 if teeth < 20 else 12
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        rivet(p, math.cos(a) * R * (rim + 0.075), math.sin(a) * R * (rim + 0.075), 0.28 if teeth < 20 else 0.42, -0.4, BR, 7)
    disc(p, 0, 0, R * 0.155, -0.6, 0.6, BR2, TIN, 16, 0.12)
    nut(p, 0, 0, R * 0.075, -1.2, STL)
    return p


def cx_gear_l():
    p = big(211, 36, "#8a5f30", CARD, 6, 0.72, OX)
    for i in range(6):                                             # stiffeners on the arms
        a = math.radians(60 * i)
        p.sheet(shift(rect(6.2, 0.7, 6.7, -0.35), 0, 0, 1, math.degrees(a)), "#6f4a26", t=0.4, bevel=0.1).move(0, -0.4, 0)
    return p


def cx_gear_m():
    return big(212, 18, "#a5a9b5", TIN, 5, 0.70, "#7b808e")


def cx_gear_s():
    return big(213, 12, "#c0672c", TIN, 4, 0.68, "#9a4f22")


def cx_stand():
    """The leg of a big wheel. Origin: the axle, the ground is 18 m below."""
    p = Piece(214)
    for s in (-1, 1):
        girder(p, (s * 6.4, -17.6), (s * 0.5, 0.2), 2.2, IR, 3.0, 0.6, 7, fine=True)
    girder(p, (-4.3, -11.4), (4.3, -11.4), 1.6, IR2, 2.6, 0.5, 4)
    p.box(18.0, 4.0, 1.6, IR2, top=IR3).move(0, 4.2, -18.0)
    p.sheet(rect(18.0, 1.6, 0, -18.0), "#2a2730", t=0.4, mat=STRIPE, bevel=0.1).move(0, 1.9, 0)
    disc(p, 0, 0, 2.0, 2.8, 0.7, BR, TIN, 16, 0.14)
    for s in (-1, 1):
        nut(p, s * 6.0, -15.9, 0.6, 3.0, BR)
    return p


# --- the alarm clock: it stands astride the rails and tells the time you really have ----------------------------------------------------------
CLK = 20.0                                              # height of the middle of its dial


def cx_clock():
    """Case, dial, two front legs that are houses. Origin on the street under the middle of the dial."""
    p = Piece(221)
    c = CLK
    # front legs: two narrow houses with a foot of brass on top
    for s in (-1, 1):
        x = s * 8.6
        behind(p.box(4.0, 1.9, 9.6, IR2, side=IR3).move(x, -0.75, 0))
        roots(p, 4.0, -1.9, 1.9, x, 1.6)
        p.sheet(rect(4.0, 9.6, x, 0), IR, t=0.4, bevel=0.12).move(0, -2.1, 0)
        for z in (3.9, 6.6):
            pane(p, x, z, 1.7, 1.6, WARM if (s > 0) == (z < 5) else "#ff9550", BR2, -2.1)
        rivets(p, (x - 1.7, 0.5), (x - 1.7, 9.1), 5, 0.15, -2.1, "#8a8794")
        rivets(p, (x + 1.7, 0.5), (x + 1.7, 9.1), 5, 0.15, -2.1, "#8a8794")
        plank(p, 5.2, 3.2, 0.9, K, x, -2.7, 9.6, 1, step=20)
        # the feet of an alarm clock: a peg and a ball, pointing at the middle of the dial
        p.stick((s * 6.0, 0.4, c - 6.0), (s * 8.3, 0.4, c - 8.3), 0.95, shade(BR, 0.92), 10, TIN, r2=0.55)
        p.ball(1.05, BR, 12, 7, TIN).move(s * 8.65, 0.4, 11.5)
        p.box(3.6, 3.0, 11.6, IR3).move(x, 15.6, 0)                 # the back legs, behind the rails
    p.sheet(rrect(2.0, 3.0, 0.9, -8.6, 0, 3), OX, t=0.2, bevel=0.07).move(0, -2.32, 0)
    p.printed("poster_shift", 8.6, 1.75, 2.7, -2.13, 0, IR)
    # a sign on two chains
    for s in (-1, 1):
        links(p, (s * 4.4, -1.4, 9.3), (s * 4.4, -1.4, 12.9), 0.32, "#a9adb8")
    p.sheet(chamfer(11.8, 3.0, 0.6, 0, 6.4), OX, t=0.45, bevel=0.12).move(0, -1.7, 0)
    sign(p, "LATE AGAIN", 2.35, WARM, 0, -1.9, 7.02)
    # the case
    p.tube(8.55, 8.6, OX, 30, mat=TIN, open_=True, axis="Y").move(0, 7.6, c)
    p.sheet(circle(9.0, 36, 0, c), OX, t=1.0, mat=TIN, holes=[circle(7.6, 32, 0, c)], bevel=0.28).move(0, -1.9, 0)
    p.sheet(circle(7.95, 32, 0, c), BR, t=0.5, mat=TIN, holes=[circle(7.35, 32, 0, c)], bevel=0.14).move(0, -2.2, 0)
    # the dial
    p.sheet(circle(7.6, 32, 0, c), "#1b1922", t=0).move(0, -0.9, 0)
    p.sheet(circle(6.95, 40, 0, c), "#d9c79c", t=0, holes=[circle(6.72, 40, 0, c)]).move(0, -0.94, 0)
    p.sheet(circle(6.42, 40, 0, c), "#d9c79c", t=0, holes=[circle(6.34, 40, 0, c)]).move(0, -0.94, 0)
    for i in range(60):
        if i % 5:
            a = math.radians(i * 6)
            k, q = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a))) * 0.045
            p.poly([(v.x, -0.94, c + v.y) for v in (k * 6.4 - q, k * 6.4 + q, k * 6.75 + q, k * 6.75 - q)], "#d9c79c")
    for h in range(1, 13):
        a = math.radians(h * 30)
        s = 2.05 if h % 3 == 0 else 1.6
        words(p, str(h), s, "#ecdcb4", math.sin(a) * 5.15, -0.95, c + math.cos(a) * 5.15 - s * 0.36)
        p.sheet(circle(0.24, 7, math.sin(a) * 6.57, c + math.cos(a) * 6.57), LI, t=0, mat=NEON).move(0, -0.97, 0)
        for f in {f for v in p.last for f in v.link_faces}:
            f[p.edge] = 2
            for l in f.loops:
                l[p.aux].uv = (0.05, 0.5)
    words(p, "EVENTUALLY", 0.95, "#c98f3a", 0, -0.95, c + 2.35)
    p.sheet(circle(1.5, 18, 0, c - 2.7), "#d9c79c", t=0, holes=[circle(1.38, 18, 0, c - 2.7)]).move(0, -0.95, 0)
    for i in range(12):
        a = math.radians(i * 30)
        p.poly([(math.sin(a) * r + math.cos(a) * w, -0.95, c - 2.7 + math.cos(a) * r - math.sin(a) * w) for r, w in ((1.08, -0.035), (1.08, 0.035), (1.32, 0.035), (1.32, -0.035))], "#d9c79c")
    p.neon(circle(7.28, 32, 0, c), LI, r=0.13, y=-1.5, closed=True, glow=8)
    # what holds the bells and the hammer, and the handle
    for s in (-1, 1):
        p.stick((s * 3.6, 2.0, c + 7.6), (s * 5.2, 2.0, c + 11.2), 0.4, STL, 8, TIN)
    p.box(2.2, 2.4, 1.6, IR2, mat=TIN).move(0, 1.4, c + 8.3)
    nut(p, 0, c + 9.2, 0.42, 0.2, BR)
    p.wire(bend([(-8.0, 2.6, c + 4.2), (-10.6, 2.6, c + 18.0), (10.6, 2.6, c + 18.0), (8.0, 2.6, c + 4.2)], 7.0, 8), 0.42, STL, TIN, k=7)
    # the cuckoo's house, on the right
    x = 10.6
    p.box(3.4, 3.2, 3.6, K2, side=K3, bottom=True).move(x, 0.6, c - 1.8)
    p.sheet([(x - 1.7, c - 1.8), (x + 1.7, c - 1.8), (x + 1.7, c + 1.8), (x, c + 3.7), (x - 1.7, c + 1.8)], K, t=0.3, bevel=0.09).move(0, -1.2, 0)
    for s in (-1, 1):
        a, b = (x, c + 4.25), (x + s * 2.7, c + 1.25)
        o = [a, b, (b[0] - s * 0.1, b[1] - 0.55), (a[0], a[1] - 0.72)]
        p.sheet(o[::-s], OX, t=3.8, bevel=0.10).move(0, -1.7, 0)
    p.printed("chalk_heart" if "chalk_heart" in DECALS else "scribble", x - 0.1, c + 0.5, 1.6, -1.23, 0, K)
    p.box(1.4, 1.6, 1.2, IR2).move(x - 2.2, 1.0, c - 0.6)
    return p


def cx_clock_lit():
    """What lights up when it strikes. Same origin as the clock."""
    p = Piece(222)
    c = CLK
    p.neon(circle(8.5, 32, 0, c), OR, r=0.26, y=-2.7, closed=True, glow=8)
    for h in range(12):
        a = math.radians(h * 30)
        p.halo(math.sin(a) * 5.15, c + math.cos(a) * 5.15, 1.9, WARM, -1.4, 10, 0.55)
    p.halo(0, c, 12.5, WARM, -1.5, 24, 0.55)
    for s in (-1, 1):
        for i in range(3):
            r = 4.9 + i * 1.5
            q = [(s * (4.6 + math.cos(math.radians(a)) * r), c + 12.6 + math.sin(math.radians(a)) * r) for a in range(-8 - i * 3, 66 + i * 3, 10)]
            p.neon(q, (WARM, OR, CR)[i], r=0.2, y=-0.6, glow=7)
    return p


def cx_hand_h():
    p = Piece(223)
    p.sheet([(-0.34, -1.2), (0.34, -1.2), (0.26, 2.0), (0.75, 2.7), (0, 4.0), (-0.75, 2.7), (-0.26, 2.0)], "#e8d6a8", t=0.2, mat=TIN, bevel=0.06)
    p.neon([(0, 0.8), (0, 3.1)], LI, r=0.12, y=-0.12, glow=8)
    return p


def cx_hand_m():
    p = Piece(224)
    p.sheet([(-0.30, -1.6), (0.30, -1.6), (0.16, 4.4), (0.42, 5.0), (0, 6.3), (-0.42, 5.0), (-0.16, 4.4)], "#e8d6a8", t=0.2, mat=TIN, bevel=0.06)
    p.neon([(0, 0.9), (0, 5.4)], LI, r=0.10, y=-0.12, glow=8)
    disc(p, 0, 0, 0.62, -0.1, 0.3, BR, TIN, 12, 0.08)
    return p


def cx_hand_s():
    p = Piece(225)
    p.sheet([(-0.08, -0.5), (0.08, -0.5), (0.03, 1.25), (-0.03, 1.25)], CR, t=0.05, mat=PLASTIC, bevel=0.0)
    return disc(p, 0, 0, 0.16, 0, 0.1, BR, TIN, 8)


def cx_bell():
    """One bell, mouth down, hanging from nothing: origin in the middle of its mouth."""
    p = Piece(226)
    lathe(p, [(3.35, 0), (3.5, 0.22), (3.28, 0.5), (3.2, 1.3), (2.8, 2.3), (2.0, 3.1), (0.95, 3.6), (0.38, 3.7), (0.42, 4.0), (0.62, 4.3), (0.42, 4.6), (0, 4.7)], 18, BR, TIN)
    p.sheet(circle(3.35, 18), "#2a1c14", t=0).turn(-90, "X").move(0, 0, 0.02)
    return p


def cx_hammer():
    """The hammer between two bells. Pivot at the origin, head 3.6 m above it."""
    p = Piece(227)
    p.stick((0, 0, -0.3), (0, 0, 3.4), 0.17, STL, 6, TIN)
    lathe(p, [(0, -1.15), (0.62, -1.1), (0.7, -0.6), (0.42, -0.4), (0.42, 0.4), (0.7, 0.6), (0.62, 1.1), (0, 1.15)], 10, IR2, TIN, "X").move(0, 0, 3.6)
    return p


def cx_cuckoo():
    """A tin cuckoo, looking right. Origin where the lattice holds it."""
    p = Piece(228)
    o = smooth([(-1.0, -0.6), (0.5, -1.0), (1.9, -0.7), (2.6, 0.3), (3.1, 1.2), (2.6, 2.2), (1.6, 2.3), (0.9, 1.5), (-0.6, 0.9), (-2.6, 1.3), (-2.9, 0.7), (-1.9, 0.0)], 2)
    p.sheet(o, "#7d8f2f", t=0.5, mat=TIN, bevel=0.14).move(0, -0.25, 0)
    p.sheet(smooth([(-1.7, 0.4), (0.9, 0.9), (1.3, 0.2), (0.4, -0.5), (-0.9, -0.2)], 1), OX, t=0.25, mat=TIN, bevel=0.08).move(0, -0.5, 0)
    p.sheet([(2.75, 1.32), (4.3, 1.36), (2.75, 1.9)], OR, t=0.3, mat=PLASTIC, bevel=0.05).move(0, -0.15, 0)
    p.eye(2.05, 1.55, 0.42, -0.26, "#f0a01e", n=14)
    for a in (-0.5, 0.0, 0.45):
        p.stick((1.6, 0, 2.2), (1.5 + a, 0, 3.0), 0.06, CR, 4, PLASTIC)
    return p


def cx_beak():
    p = Piece(229)
    p.sheet([(0, -0.5), (1.35, -0.06), (0, 0.02)], "#d9541a", t=0.3, mat=PLASTIC, bevel=0.05).move(0, -0.15, 0)
    return p


def cx_stick():
    """One stick of a lattice, 3.2 m, held in its middle."""
    p = Piece(230)
    p.sheet(rrect(3.4, 0.34, 0.16, 0, -0.17, 2), "#d9b06a", t=0.12, mat=WOOD, bevel=0.04)
    return nut(p, 0, 0, 0.12, 0, BR)


def cx_flap():
    """The door of the cuckoo: hangs from the origin."""
    p = Piece(231)
    p.sheet(rect(0.35, 2.9, 0, -2.9), OX, t=2.4, mat=CARD, bevel=0.08)
    return p


# --- the ornithopter ---------------------------------------------------------------------------------------------------------------------------
def cx_orni():
    """A clothes peg that learned to fly. Looks right; the wings turn about the line z = 1.0."""
    p = Piece(241)
    W = "#d9ad66"
    # the peg: two long legs and the coil that holds them
    up = [(-6.8, 1.35), (-6.4, 0.75), (-1.0, 0.55), (0.6, 0.32), (4.6, 0.12), (6.6, 0.42), (6.9, 0.95), (5.0, 1.45), (1.0, 1.75), (-1.0, 1.75), (-4.2, 1.95)]
    lo = [(-6.6, -1.5), (-4.2, -1.95), (-1.0, -1.75), (1.0, -1.75), (5.0, -1.45), (6.9, -0.95), (6.6, -0.42), (4.6, -0.12), (0.6, -0.32), (-1.0, -0.5), (-6.3, -0.9)]
    p.sheet(up, W, t=1.5, mat=WOOD, bevel=0.14).move(0, -0.75, 0)
    p.sheet(lo, shade(W, 0.88), t=1.5, mat=WOOD, bevel=0.14).move(0, -0.75, 0)
    for i in range(4):
        p.wire([(0.0 + math.cos(math.tau * a / 10) * 0.95, -1.05 + i * 0.62, math.sin(math.tau * a / 10) * 1.35) for a in range(10)], 0.17, STL, TIN, closed=True, k=4)
    p.wire([(0.8, -1.1, 0.6), (3.4, -1.15, 1.75), (3.9, -0.4, 1.9)], 0.17, STL, TIN, k=5)
    p.wire([(0.8, -1.1, -0.6), (3.4, -1.15, -1.75), (3.9, -0.4, -1.9)], 0.17, STL, TIN, k=5)
    # nose: a thimble with a lamp, and its propeller is on strike
    lathe(p, [(0.72, 0), (0.62, 0.5), (0.5, 0.95), (0, 1.1)], 10, BR, TIN, "X").move(6.7, 0, 0)
    p.bulb(7.9, 0.0, 0.34, WARM, -0.1, glow=6)
    # the pilot is a cork. One eye is enough up here
    lathe(p, [(0.85, 0), (0.95, 0.9), (1.05, 1.9), (0.9, 2.0), (0, 2.0)], 11, "#c08a4e", CORK).move(3.0, -0.1, 1.5)
    p.eye(3.25, 2.75, 0.52, -1.02, LI, n=16)
    p.wire([(2.1, -0.5, 2.75), (2.6, -1.05, 2.78)], 0.09, INK, PLASTIC, k=4)
    lathe(p, [(1.12, 0), (1.08, 0.3), (0.8, 0.75), (0, 0.95)], 11, OX, KNIT).move(3.0, -0.1, 3.3)
    for i in range(3):                                             # his scarf
        p.sheet([(2.3 - i * 1.3, 2.05 + 0.18 * (i % 2)), (2.3 - i * 1.3, 2.55 + 0.18 * (i % 2)), (1.0 - i * 1.3, 2.6 - 0.18 * (i % 2)), (1.0 - i * 1.3, 2.1 - 0.18 * (i % 2))], CR if i % 2 else MANILA, t=0.0, mat=KNIT).move(0, -0.6 + 0.02 * i, 0)
    # tail: the handle of the umbrella, and a fan of paper
    p.wire(bend([(-5.6, 0, 0.0), (-9.4, 0, 0.0), (-11.6, 0, 0.0), (-11.6, 0, 2.4), (-10.0, 0, 2.4)], 1.1, 4), 0.24, "#7a2f1e", PLASTIC, k=7)
    for i, a in enumerate((158, 172, 186, 200)):
        k0, k1 = math.radians(a - 6.5), math.radians(a + 6.5)
        p.poly([(-5.4, 0.3, 0.0), (-5.4 + math.cos(k0) * 5.4, 0.3 + 0.1 * (i % 2), math.sin(k0) * 5.4), (-5.4 + math.cos(k1) * 5.4, 0.3 + 0.1 * (i % 2), math.sin(k1) * 5.4)][::-1], (MANILA, "#cf9a4a")[i % 2], PAPER)
    # gearbox
    gear(p, -2.9, 0.0, 13, OX, m=0.24, y=-0.85, t=0.3, arms=4, bevel=0.0)
    gear(p, -4.75, 0.35, 7, STL, m=0.24, y=-0.85, t=0.3, arms=0, bevel=0.0, mat=TIN, a0=0.2)
    p.neon([(-5.6, -1.95), (-1.2, -2.0), (4.4, -1.8)], OR, r=0.12, y=-0.8, glow=8)
    # basket of tools
    lathe(p, [(0.7, 0), (1.0, 1.3), (1.08, 1.35), (1.0, 1.5), (0, 1.5)], 9, BR2, TIN).move(1.6, 0, -3.6)
    for s in (-1, 1):
        p.stick((1.6 + s * 0.9, -0.3, -2.2), (1.6 + s * 1.2, -0.3, -1.6), 0.05, INK, 4, PLASTIC)
    return p


def cx_wing():
    """Half an umbrella with paper between its ribs. Hinge along the x axis, the wing grows towards the audience (-y)."""
    p = Piece(242)
    tips = []
    n = 6
    for i in range(n):
        a = math.radians(-128 + i * 82 / (n - 1))                    # angles in the plane of the wing, seen from above
        L = (6.4, 8.6, 9.6, 9.6, 8.6, 6.6)[i]
        tips.append(Vector((math.cos(a) * L, math.sin(a) * L, 0.0)))
    root = Vector((-0.9, -0.5, 0))
    cols = ("#e2c58e", "#c98f3e", "#e2c58e", "#c98f3e", "#e2c58e")
    for i in range(n - 1):
        a, b = tips[i], tips[i + 1]
        mid = (a + b) / 2 * 0.90
        ma, mb = a * 0.5 + root * 0.5 + Vector((0, 0, 0.7)), b * 0.5 + root * 0.5 + Vector((0, 0, 0.7))
        for tri in ((root, ma, mb), (ma, a, mid), (ma, mid, mb), (mb, mid, b)):
            vs = [p.bm.verts.new(v) for v in tri]
            f = p.bm.faces.new(vs)
            p._paint((f,), cols[i], PAPER, 0.7)
            f2 = p.bm.faces.new([p.bm.verts.new(v - Vector((0, 0, 0.05))) for v in tri[::-1]])
            p._paint((f2,), shade(cols[i], 0.82), PAPER, 0.7)
    for t in tips:
        m_ = t * 0.5 + root * 0.5 + Vector((0, 0, 0.78))
        p.stick(root, m_, 0.12, IR2, 5, TIN)
        p.stick(m_, t, 0.10, IR2, 5, TIN, r2=0.06)
        p.ball(0.17, BR, 5, 3, TIN).move(t.x, t.y, t.z)
    p.stick((-3.0, 0, 0), (1.6, 0, 0), 0.22, STL, 6, TIN)
    return live(p)


# --- the Foreman: sixty metres, one eye on the watch, one on you -------------------------------------------------------------------------------
HATC = "#cf5a1e"


def button(p, x, z, r, y, color=BR2):
    """A big button with four holes, sewn on with string."""
    m = p.mark()
    disc(p, x, z, r, y, 0.45, color, PLASTIC, 18, 0.14)
    disc(p, x, z, r * 0.72, y - 0.45, 0.08, shade(color, 0.86), PLASTIC, 16)
    for a in (45, 135, 225, 315):
        k = math.radians(a)
        p.sheet(circle(r * 0.13, 7, x + math.cos(k) * r * 0.30, z + math.sin(k) * r * 0.30), "#1b1418", t=0).move(0, y - 0.56, 0)
    for a in (45, 135):
        k = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * r * 0.30
        q = Vector((-k.y, k.x)).normalized() * 0.09 * r
        p.poly([(x + v.x, y - 0.59, z + v.y) for v in (-k - q, k - q, k + q, -k + q)], MANILA)
    return p.group(m)


def cx_foreman():
    """Boots, dungarees and a tartan shirt. The head and the arms are pieces of their own. Origin on the street between his boots."""
    p = Piece(301)
    for s in (-1, 1):
        x = s * 7.4
        o = smooth([(x - 5.4, 0.9), (x + 5.4, 0.9), (x + 5.6, 3.2), (x + 3.7, 5.6), (x + 3.7, 9.0), (x - 3.7, 9.0), (x - 3.7, 5.6), (x - 5.6, 3.2)], 1)
        p.sheet(o, "#5a3826", t=6.5, bevel=0.35, side_mat=CARD)
        p.sheet(smooth([(x - 5.1, 0.95), (x + 5.1, 0.95), (x + 5.0, 2.9), (x + 2.6, 4.0), (x - 2.6, 4.0), (x - 5.0, 2.9)], 1), "#8f95a3", t=0.5, mat=TIN, bevel=0.18).move(0, -0.5, 0)
        p.sheet(rrect(11.6, 1.3, 0.4, x, 0, 2), IR3, t=8.0, bevel=0.2, side_mat=CARD).move(0, -0.9, 0)
        for i in range(3):
            for d in (-1, 1):
                a, b = (x - 1.5 * d, 4.7 + i * 1.35), (x + 1.5 * d, 5.6 + i * 1.35)
                p.stick((a[0], -0.25, a[1]), (b[0], -0.3, b[1]), 0.16, MANILA, 4, PAPER)
        nut(p, x - 3.4, 2.1, 0.5, -0.5, BR)
        nut(p, x + 3.4, 2.1, 0.5, -0.5, BR)
        # leg
        o = [(x - 5.0, 9.2), (x + 5.0, 9.2), (x + 5.1 + s * 0.2, 22.0), (x - 5.1 + s * 0.2, 22.0)]
        p.sheet(o, DEN, t=6.5, mat=DENIM, bevel=0.3, side_mat=DENIM).move(0, -0.4, 0)
        p.sheet([(x - 5.5, 8.4), (x + 5.5, 8.4), (x + 5.4, 11.0), (x - 5.4, 11.0)], DEN2, t=7.0, mat=DENIM, bevel=0.3, side_mat=DENIM).move(0, -1.0, 0)
        p.stitch([(x - 5.0, 10.55), (x + 5.0, 10.55)], y=-1.06, color=MANILA, dash=0.8, gap=0.5, w=0.16, closed=False)
        p.stitch([(x + s * 4.0, 11.6), (x + s * 4.2, 21.8)], y=-0.46, color=MANILA, dash=0.8, gap=0.5, w=0.16, closed=False)
    # a patch on the knee, sewn by himself
    q = [(-10.6, 13.0), (-5.0, 12.7), (-4.7, 17.6), (-10.2, 18.0)]
    p.sheet(q, "#ffffff", t=0.16, mat=TARTAN, bevel=0.05).move(0, -0.58, 0)
    p.stitch(offset(q, -0.45), y=-0.64, color=MANILA, dash=0.6, gap=0.45, w=0.15)
    # hips and shirt
    p.sheet(smooth([(-12.6, 21.0), (12.6, 21.0), (13.2, 26.0), (12.6, 29.0), (-12.6, 29.0), (-13.2, 26.0)], 1), DEN, t=8.5, mat=DENIM, bevel=0.35, side_mat=DENIM).move(0, -0.7, 0)
    p.stitch([(0, 21.4), (0, 26.6)], y=-0.76, color=MANILA, dash=0.8, gap=0.5, w=0.16, closed=False)
    for s in (-1, 1):                                              # side pockets
        p.stitch([(s * 12.0, 27.0), (s * 10.8, 24.0), (s * 7.6, 22.6), (s * 6.4, 22.6), (s * 6.4, 27.6)], y=-0.76, color=MANILA, dash=0.7, gap=0.45, w=0.15, closed=False)
        nut(p, s * 6.9, 27.2, 0.3, -0.7, CU)
        nut(p, s * 11.2, 26.6, 0.3, -0.7, CU)
    o = [(-13.0, 27.0), (13.0, 27.0), (14.2, 38.5), (11.0, 42.6), (4.5, 44.0), (-4.5, 44.0), (-11.0, 42.6), (-14.2, 38.5)]
    p.sheet(o, "#ffffff", t=1.0, mat=TARTAN, bevel=0.25)
    behind(p.box(25.0, 8.0, 15.0, "#5e2a22").move(0, 5.0, 26.5))
    p.sheet([(-4.6, 44.2), (0, 39.6), (0.2, 41.6), (-3.2, 45.4)], "#d8d0c0", t=0.4, mat=TARTAN, bevel=0.12).move(0, -0.4, 0)
    p.sheet([(4.6, 44.2), (3.2, 45.4), (-0.2, 41.6), (0, 39.6)], "#d8d0c0", t=0.4, mat=TARTAN, bevel=0.12).move(0, -0.4, 0)
    # the bib
    bib = [(-8.6, 27.4), (8.6, 27.4), (7.6, 39.0), (-7.6, 39.0)]
    p.sheet(bib, DEN, t=0.7, mat=DENIM, bevel=0.22, side_mat=DENIM).move(0, -0.95, 0)
    p.sheet([(-7.9, 37.4), (7.9, 37.4), (7.75, 39.3), (-7.75, 39.3)], DEN2, t=0.3, mat=DENIM, bevel=0.10, side_mat=DENIM).move(0, -1.2, 0)
    p.stitch(offset(bib, -0.55), y=-1.0, color=MANILA, dash=0.8, gap=0.5, w=0.16)
    p.sheet(rrect(27.0, 2.4, 0.4, 0, 26.6, 2), DEN2, t=0.6, mat=DENIM, bevel=0.2, side_mat=DENIM).move(0, -1.3, 0)
    for s in (-1, 1):                                              # braces with buckles
        o = [(s * 7.9, 36.4), (s * 5.3, 36.4), (s * 6.6, 43.6), (s * 9.4, 43.0)]
        p.sheet(o[::-1] if s > 0 else o, DEN2, t=0.35, mat=DENIM, bevel=0.10, side_mat=DENIM).move(0, -1.55, 0)
        p.stitch([(s * 7.4, 37.0), (s * 8.7, 42.6)], y=-1.6, color=MANILA, dash=0.6, gap=0.45, w=0.13, closed=False)
        p.stitch([(s * 5.9, 37.0), (s * 7.1, 42.9)], y=-1.6, color=MANILA, dash=0.6, gap=0.45, w=0.13, closed=False)
        button(p, s * 6.7, 37.9, 1.7, -1.55, "#c8a04a" if s < 0 else "#a2402a")
    # pocket, with a ruler, a pencil and a spanner in it
    ruler(p, (3.0, 28.6), (3.9, 38.0), 1.3, "#dca63c", y=-1.35, t=0.2, step=0.55)
    pencil(p, (5.2, 29.0), (5.6, 37.0), 0.42, "#5c7a2e", y=-1.5)
    pk = [(1.2, 28.6), (6.8, 28.6), (6.8, 33.6), (1.2, 33.6)]
    p.sheet(pk, DEN2, t=0.3, mat=DENIM, bevel=0.10, side_mat=DENIM).move(0, -2.0, 0)
    p.stitch(offset(pk, -0.4), y=-2.05, color=MANILA, dash=0.6, gap=0.45, w=0.13)
    # people live in him: lamps in the turn-ups, a door in the left heel, a ladder to the patch
    for s in (-1, 1):
        for i in range(3):
            pane(p, s * 7.4 + (i - 1) * 2.7, 9.1, 0.95, 1.05, (WARM, "#ff9550", WARM)[(i + s) % 3], BR2, -1.02)
    p.sheet(rrect(1.5, 2.3, 0.6, -11.9, 0.9, 3), WARM, t=0, mat=WINDOW).move(0, -1.02, 0)
    for z0, z1, x, y in ((4.2, 12.6, -11.4, -1.25),):
        for d in (-0.45, 0.45):
            p.stick((x + d, y, z0), (x + d, y, z1), 0.09, MANILA, 4, WOOD)
        for i in range(10):
            z = z0 + 0.5 + i * 0.82
            p.poly([(x - 0.5, y - 0.1, z), (x + 0.5, y - 0.1, z), (x + 0.5, y - 0.1, z + 0.16), (x - 0.5, y - 0.1, z + 0.16)], MANILA, WOOD)
    string_ = [(-12.6 + i * 25.2 / 14, 26.2 - 1.9 * (1 - ((i - 7) / 7) ** 2)) for i in range(15)]
    p.wire([(x, -1.6, z) for x, z in string_], 0.05, IR3, PLASTIC, k=3)
    for i, (x, z) in enumerate(string_[1:-1]):
        dot(p, x, z - 0.35, 0.24, (WARM, LI, OR)[i % 3], -1.7, 4.5, 0.07 * i)
    # his watch hangs from the left button
    links(p, (-4.4, -2.0, 34.9), (-6.5, -2.15, 37.2), 0.36, BR)
    disc(p, -4.4, 31.8, 2.55, -1.3, 0.7, BR, TIN, 20, 0.16)
    p.printed("clock", -4.4, 31.8, 3.9, -2.05, 0, BR)
    hands(p, -4.4, 31.8, 1.7, 0, 5, -2.1)
    p.tube(0.4, 0.8, BR, 7, mat=TIN).move(-4.4, -1.6, 34.2)
    # shoulders, and a spring for a neck
    for s in (-1, 1):
        disc(p, s * 14.2, 37.6, 3.9, 1.2, 1.4, IR2, CARD, 22, 0.3)
        disc(p, s * 14.2, 37.6, 2.7, -0.2, 0.3, BR2, TIN, 18, 0.1)
        nut(p, s * 14.2, 37.6, 1.0, -0.5, STL)
    spring(p, 3.1, 4.4, 2.0, 0.6, "#a9adb8", 4.0, 43.6, k=5, per=11)
    p.tube(2.2, 5.0, IR3, 10, open_=True).move(0, 4.4, 43.0)
    return p


def cx_fhead():
    """His head without the lower jaw. Pivot at the neck."""
    p = Piece(302)
    o = smooth([(-9.4, 3.4), (9.4, 3.4), (10.6, 7.0), (10.4, 13.0), (9.0, 18.0), (-9.0, 18.0), (-10.4, 13.0), (-10.6, 7.0)], 1)
    p.sheet(o, FACE, t=1.2, bevel=0.35)
    behind(p.box(18.6, 9.0, 14.2, shade(FACE, 0.62), side=shade(FACE, 0.72)).move(0, 5.6, 3.6))
    p.box(14.6, 4.0, 8.4, "#2a1218").move(0, 3.9, -3.6)             # the dark of his mouth
    p.sheet(smooth([(-4.6, -2.6), (4.6, -2.6), (4.8, 0.2), (0, 1.2), (-4.8, 0.2)], 1), "#b8322c", t=0.5, mat=PAPER, bevel=0.15).move(0, 1.3, 0)
    for i in range(8):                                             # upper teeth
        x = (i - 3.5) * 1.78
        p.sheet(rrect(1.62, 2.9 - 0.25 * abs(i - 3.5) * 0.5, 0.3, x, 1.35 + 0.08 * abs(i - 3.5), 2), ("#e6d2a4", "#dcc592", "#e2cc9a")[i % 3] if i != 5 else BR, t=0.6, mat=PAPER if i != 5 else TIN, bevel=0.14).move(0, -0.35, 0)
    # moustache: two brushes
    for s in (-1, 1):
        n = 11
        top_ = [(s * 0.02, 6.4), (s * 3.4, 7.1), (s * 7.0, 6.0), (s * 9.6, 3.6)]
        low = []
        for i in range(n):
            t = i / (n - 1)
            x = s * (9.9 - 9.7 * t)
            z = 1.7 + 2.35 * math.sin(t * math.pi * 0.62) + 0.25 * t
            low += [(x + s * 0.28, z - 0.55), (x - s * 0.18, z + 0.25)]
        ol = top_ + low
        p.sheet(ol if s < 0 else ol[::-1], "#2e2228", t=0.9, bevel=0.12, side_mat=CARD).move(0, -1.5, 0)
        for i in range(6):
            t = (i + 0.7) / 6.6
            x0, x1 = s * (0.5 + 7.0 * t), s * (0.6 + 9.2 * t)
            p.poly([(x0 - 0.06, -1.53, 6.3 - 1.7 * t * t), (x0 + 0.10, -1.53, 6.3 - 1.7 * t * t), (x1 + 0.10, -1.53, 4.2 - 1.9 * t * t), (x1 - 0.06, -1.53, 4.2 - 1.9 * t * t)], "#6b5560")
    p.sheet(rrect(7.0, 1.3, 0.6, 0, 6.05, 3), BR2, t=0.6, mat=TIN, bevel=0.2).move(0, -1.9, 0)
    # nose: the knob of a door
    lathe(p, [(1.2, 0), (1.0, 0.8), (1.9, 1.4), (2.35, 2.4), (1.9, 3.3), (0.9, 3.7), (0, 3.75)], 14, "#b5542a", TIN, "Y").move(0.2, -0.1, 8.7)
    # one eye is a stopwatch
    ex, ez = -4.9, 12.2
    disc(p, ex, ez, 3.75, 0, 1.3, BR, TIN, 26, 0.3)
    disc(p, ex, ez, 3.05, -1.3, 0.05, "#e0cb9a", PAPER, 24)
    for i in range(12):
        a = math.radians(i * 30)
        k, q = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a))) * (0.14 if i % 3 == 0 else 0.07)
        p.poly([(ex + v.x, -1.38, ez + v.y) for v in (k * (2.0 if i % 3 == 0 else 2.35) - q, k * (2.0 if i % 3 == 0 else 2.35) + q, k * 2.75 + q, k * 2.75 - q)], "#33262c")
    p.tube(0.65, 1.0, BR, 8, mat=TIN).move(ex, -0.6, ez + 3.6)
    p.tube(0.95, 0.75, BR2, 8, mat=TIN).move(ex, -0.6, ez + 4.4)
    m = p.mark()
    p.tube(0.5, 0.9, BR, 7, mat=TIN)
    p.group(m).turn(42, "Y").move(ex + 2.5, -0.6, ez + 2.8)
    # the other one is an eye
    p.eye(4.9, 12.3, 2.95, -0.05, "#e8861e")
    disc(p, 4.9, 12.3, 3.75, 0.0, 0.18, shade(FACE, 0.72), CARD, 24, 0.07)
    # hinges of the jaw, ears, a pencil
    for s in (-1, 1):
        p.sheet([(s * 10.2 + math.cos(math.radians(a)) * 2.5, 9.4 + math.sin(math.radians(a)) * 2.5) for a in range(0, 360, 60)], STL, t=1.8, mat=TIN, holes=[circle(1.1, 10, s * 10.2, 9.4)], bevel=0.25).move(0, 1.6, 0)
    pencil(p, (13.4, 19.0), (6.6, 6.6), 0.75, "#d9a02c", y=1.3)
    # the hard hat
    hat = [(math.cos(math.radians(a)) * 11.6, 17.6 + math.sin(math.radians(a)) * 8.6) for a in range(0, 181, 12)]
    p.sheet(hat, HATC, t=1.4, mat=PLASTIC, bevel=0.4).move(0, -0.6, 0)
    lathe(p, [(11.4, 0), (10.6, 3.8), (8.4, 6.6), (4.6, 8.1), (0, 8.5)], 18, shade(HATC, 0.8), PLASTIC).size(1, 0.62, 1).move(0, 4.4, 17.5)
    for x, w_ in ((0, 2.6), (-5.4, 1.1), (5.4, 1.1)):               # ribs
        k = 8.6 * math.sqrt(max(0.0, 1 - (x / 11.6) ** 2))
        p.sheet(smooth([(x - w_ / 2, 18.2), (x + w_ / 2, 18.2), (x * 0.86 + w_ / 2 * 0.8, 17.6 + k + 0.35), (x * 0.86 - w_ / 2 * 0.8, 17.6 + k + 0.35)], 1), shade(HATC, 1.15), t=0.6, mat=PLASTIC, bevel=0.2).move(0, -1.2, 0)
    p.sheet(rrect(26.5, 1.9, 0.9, 0, 16.6, 3), HATC, t=3.6, mat=PLASTIC, bevel=0.35).move(0, -3.6, 0)
    disc(p, 0, 20.4, 2.1, -1.2, 1.0, BR2, TIN, 18, 0.2)
    p.sheet(circle(1.55, 16, 0, 20.4), WARM, t=0, mat=NEON).move(0, -2.25, 0)
    for f in {f for v in p.last for f in v.link_faces}:
        f[p.edge] = 2
        for l in f.loops:
            l[p.aux].uv = (0.1, 0.5)
    p.halo(0, 20.4, 7.0, WARM, -2.5, 20, 0.9)
    gear(p, -5.6, 21.0, 10, MANILA, m=0.24, y=-1.3, t=0.06, arms=4, bolt=False, bevel=0.0, mat=PAPER)
    p.tape((3.6, 22.8), (8.2, 19.4), 1.1, "#d9b382", -0.66)
    return p


def cx_fjaw():
    """The jaw. Pivot: the line between its two bolts."""
    p = Piece(303)
    o = [(-10.0, 1.4), (-7.5, 1.4), (-7.35, -4.4), (7.35, -4.4), (7.5, 1.4), (10.0, 1.4), (9.7, -5.8), (7.0, -9.4), (3.0, -10.4), (-3.0, -10.4), (-7.0, -9.4), (-9.7, -5.8)]
    p.sheet(o, shade(FACE, 1.04), t=5.5, bevel=0.32, side_mat=CARD).move(0, -0.95, 0)
    for i in range(7):                                             # lower teeth
        x = (i - 3.0) * 1.86
        p.sheet(rrect(1.68, 2.5, 0.3, x, -4.9, 2), ("#dcc592", "#e6d2a4", "#d8bf8a")[i % 3], t=0.6, mat=PAPER, bevel=0.14).move(0, -0.55, 0)
    p.sheet(smooth([(-4.4, -10.0), (4.4, -10.0), (3.4, -7.6), (-3.4, -7.6)], 1), shade(FACE, 1.18), t=0.3, bevel=0.12).move(0, -1.25, 0)
    for s in (-1, 1):
        p.band([(s * 5.6, -4.7), (s * 5.5, -9.6)], 0.16, "#5c3d1e", y=-0.98, closed=False)
        disc(p, s * 8.75, 0, 1.75, -0.95, 0.35, IR2, TIN, 16, 0.1)
        nut(p, s * 8.75, 0, 0.95, -1.3, BR)
    for x, z in ((-2.6, -6.2), (1.4, -6.9), (3.6, -5.9), (-0.6, -9.3), (-4.6, -7.6)):     # he did not shave
        p.poly([(x, -0.98, z), (x + 0.09, -0.98, z), (x + 0.28, -0.98, z - 0.6), (x + 0.19, -0.98, z - 0.6)][::-1], "#3a2a2a")
    return p


def cx_fbrow():
    """An eyebrow: half a shoe brush. Origin in its middle."""
    p = Piece(304)
    n = 11
    low = []
    for i in range(n):
        x = 3.6 - 7.2 * i / (n - 1)
        low += [(x + 0.2, -0.95 + 0.05 * (i % 2)), (x - 0.18, -0.35)]
    p.sheet([(-3.7, 0.7), (-3.9, -0.3)] + low[::-1] + [(3.9, -0.3), (3.7, 0.7)], "#2e2228", t=0.8, bevel=0.1, side_mat=CARD)
    p.sheet(rrect(7.9, 0.75, 0.35, 0, 0.35, 2), "#8a5f30", t=1.0, mat=WOOD, bevel=0.14).move(0, -0.2, 0)
    return p


def cx_fhand():
    """The hand of the stopwatch in his eye."""
    p = Piece(305)
    p.sheet([(-0.22, -0.9), (0.22, -0.9), (0.05, 2.6), (-0.05, 2.6)], "#c01c28", t=0.1, mat=PLASTIC, bevel=0.0)
    return disc(p, 0, 0, 0.45, 0, 0.25, IR2, TIN, 10)


def sleeve(p, L):
    o = smooth([(-3.0, -3.3), (3.0, -3.6), (L - 2.5, -2.9), (L + 0.2, -2.6), (L + 0.2, 2.6), (L - 2.5, 2.9), (3.0, 3.6), (-3.0, 3.3)], 1)
    p.sheet(o, "#ffffff", t=3.2, mat=TARTAN, bevel=0.3, side_mat=TARTAN)
    p.sheet([(L - 2.6, -3.1), (L + 0.5, -2.9), (L + 0.5, 2.9), (L - 2.6, 3.1)], "#c8bfae", t=4.0, mat=TARTAN, bevel=0.25, side_mat=TARTAN).move(0, -0.4, 0)
    disc(p, 0, 0, 2.6, 0, 0.5, IR2, CARD, 18, 0.14)
    nut(p, 0, 0, 1.0, -0.5, BR)
    return p


def cx_farm():
    """Upper arm: pivot at the shoulder, points right, 16 m."""
    p = sleeve(Piece(306), 15.0)
    disc(p, 16.0, 0, 2.0, 0.6, 1.4, IR2, CARD, 16, 0.16)
    nut(p, 16.0, 0, 0.8, -0.8, BR)
    return p


def cx_fgrip():
    """Forearm with a fist around a handle: pivot at the elbow, points right, 15 m to the middle of the fist."""
    p = Piece(307)
    p.sheet(smooth([(-1.6, -2.0), (2.0, -2.5), (9.0, -2.1), (12.0, -1.8), (12.0, 1.8), (9.0, 2.1), (2.0, 2.5), (-1.6, 2.0)], 1), FACE, t=2.4, bevel=0.3, side_mat=CARD)
    p.sheet(rrect(1.7, 4.4, 0.4, 11.2, -2.2, 2), OX, t=2.8, mat=KNIT, bevel=0.2).move(0, -0.25, 0)
    words(p, "25h", 2.3, "#4a5a8c", 5.6, -0.03, -0.8)
    p.sheet(rrect(5.6, 5.8, 1.6, 15.0, -2.9, 3), shade(FACE, 0.95), t=2.6, bevel=0.35, side_mat=CARD).move(0, -0.3, 0)
    for i in range(4):
        p.sheet(rrect(5.0, 1.28, 0.6, 15.3, -2.75 + i * 1.40, 3), FACE, t=1.0, bevel=0.22, side_mat=CARD).move(0, -1.3, 0)
        nut(p, 13.6, -2.1 + i * 1.40, 0.34, -1.3, BR)
    p.tube(0.85, 0.7, "#d9ad66", 10, mat=WOOD, axis="Y").move(15.0, -1.6, 0.0)
    p.sheet(rrect(1.9, 4.6, 0.9, 12.9, -1.0, 3), shade(FACE, 1.05), t=1.0, bevel=0.22, side_mat=CARD).turn(24, "Y", about=(12.9, 0, 0)).move(0, -1.9, 0)
    disc(p, 0, 0, 1.5, 0, 0.5, IR2, CARD, 14, 0.12)
    return p


def cx_fpoint():
    """Forearm with a finger that taps on watches. 15 m to the tip of the finger."""
    p = Piece(308)
    p.sheet(smooth([(-1.6, -2.0), (1.4, -2.4), (6.0, -2.0), (8.0, -1.7), (8.0, 1.7), (6.0, 2.0), (1.4, 2.4), (-1.6, 2.0)], 1), FACE, t=2.4, bevel=0.3, side_mat=CARD)
    p.sheet(rrect(1.6, 4.2, 0.4, 7.3, -2.1, 2), OX, t=2.8, mat=KNIT, bevel=0.2).move(0, -0.25, 0)
    p.sheet(rrect(4.6, 5.0, 1.4, 10.0, -2.7, 3), shade(FACE, 0.95), t=2.2, bevel=0.3, side_mat=CARD).move(0, -0.2, 0)
    for i in range(3):
        p.sheet(rrect(3.0, 1.2, 0.55, 11.2, -2.7 + i * 1.28, 3), FACE, t=0.9, bevel=0.2, side_mat=CARD).move(0, -1.1, 0)
        nut(p, 10.3, -2.1 + i * 1.28, 0.3, -1.1, BR)
    p.sheet(rrect(3.0, 1.35, 0.6, 11.4, 1.15, 3), FACE, t=1.0, bevel=0.22, side_mat=CARD).move(0, -1.1, 0)
    p.sheet(rrect(3.2, 1.25, 0.6, 13.9, 1.2, 3), shade(FACE, 1.06), t=1.0, bevel=0.22, side_mat=CARD).move(0, -1.25, 0)
    nut(p, 12.6, 1.8, 0.36, -1.3, BR)
    p.sheet(rrect(1.0, 0.8, 0.35, 15.0, 1.4, 2), "#e2c493", t=0.2, mat=PAPER, bevel=0.06).move(0, -1.4, 0)
    p.sheet(rrect(3.4, 1.4, 0.65, 8.7, 2.0, 3), shade(FACE, 1.05), t=1.0, bevel=0.2, side_mat=CARD).turn(-38, "Y", about=(8.7, 0, 2.6)).move(0, -0.9, 0)
    disc(p, 0, 0, 1.5, 0, 0.5, IR2, CARD, 14, 0.12)
    return p


def cx_fcrank():
    """The wheel he turns. It meshes with every big wheel; its handle sits 7 m from the middle."""
    p = Piece(309)
    gear(p, 0, 0, 28, OX, m=B, t=1.8, arms=5, hub=0.2, rim=0.74, bevel=0.22, bolt=False)
    p.sheet(circle(9.9, 32, 0, 0), BR2, t=0.35, mat=TIN, holes=[circle(8.9, 28, 0, 0)], bevel=0.1).move(0, -0.35, 0)
    disc(p, 0, 0, 1.9, 0, 0.8, BR, TIN, 16, 0.16)
    nut(p, 0, 0, 0.9, -0.8, STL)
    p.sheet(rrect(2.6, 2.6, 1.2, 7.0, -1.3, 3), IR2, t=0.6, mat=TIN, bevel=0.15).move(0, -0.6, 0)
    p.tube(0.75, 2.6, "#d9ad66", 10, mat=WOOD, axis="Y").move(7.0, -0.4, 0)
    return p


# --- the gate: The Punch Clock ---------------------------------------------------------------------------------------------------------------------
GH, GW = 40.0, 66.0                                     # height of the open part, length


def cx_gate():
    """A time clock as big as a station, its side cut away. The letter is the card. Origin: middle of the slot at street level."""
    p = Piece(321)
    W, H = GW, GH
    yb = 20.0
    # inside
    for i in range(3):
        p.sheet(rect(W / 3 - 0.2, H, W / 3 * (i + 0.5), 0), (OX, "#8f3826", OX)[i], t=0.8, bevel=0.2).move(0, yb, 0)
    for i in range(4):
        rivets(p, (W / 3 * i + (1.2 if i < 3 else -1.2), 2.0), (W / 3 * i + (1.2 if i < 3 else -1.2), H - 2), 5, 0.42, yb, BR2)
    p.box(1.2, 24, H + 12, IR, side=IR2).move(W - 0.6, 9, 0)
    p.box(W, 24, 1.2, IR3, bottom=True).move(W / 2, 9, H)
    # chevrons: this way
    for i in range(4):
        x, z = 5.5 + i * 11.4, 9.4
        p.neon([(x, z + 4.4), (x + 5.0, z), (x, z - 4.4)], (LI, OR, LI, OR)[i], r=0.3, y=yb - 0.5, glow=6)
    # the lamp board: what is lit on it are pieces of their own, cx_gate_late and cx_gate_lit
    p.sheet(rrect(27.0, 6.6, 0.8, 16.4, 19.6, 2), IR, t=0.7, bevel=0.2).move(0, yb - 1.4, 0)
    words(p, "LATE", 4.6, "#4a1c26", 8.4, yb - 1.46, 21.3, mat=PLASTIC)
    words(p, "ON TIME", 4.6, "#2c4020", 20.8, yb - 1.46, 21.3, mat=PLASTIC)
    for x in (4.0, 13.0, 28.8):
        nut(p, x, 25.4, 0.32, yb - 1.4, BR)
    # number wheels
    m = p.mark()
    p.sheet(rrect(27.0, 11.0, 1.2, 0, -5.5, 3), IR, t=1.0, bevel=0.25)
    for i, d in enumerate(("1", "7", "5", "9")):
        x = (-9.3, -3.7, 3.7, 9.3)[i]
        p.tube(4.0, 4.8, "#d9c79c", 14, mat=PAPER, open_=True, axis="X").move(x - 2.4, 2.2, 0)
        words(p, d, 5.6, "#241a20", x, -1.84, -2.0)
        for s in (-1, 1):
            p.tube(4.25, 0.35, BR, 14, mat=TIN, open_=True, axis="X").move(x + s * 2.5 - 0.17, 2.2, 0)
    for z in (-0.9, 0.9):
        p.sheet(circle(0.45, 8, 0, z), CR, t=0, mat=PULSE).move(0, -0.05, 0)
    for s in (-1, 1):                                              # a lamp for whoever reads them
        p.box(10.4, 2.6, 0.7, IR2, bottom=True).move(s * 6.6, -1.4, 5.2)
        p.neon([(s * 6.6 - 4.9, 5.05), (s * 6.6 + 4.9, 5.05)], WARM, r=0.2, y=-2.2, glow=14)
    p.group(m).move(47.0, yb - 2.6, 25.6)
    # the ribbon between its two spools
    for x, z, r in ((9.5, 32.4, 4.6), (26.0, 32.4, 3.4)):
        disc(p, x, z, r, yb - 0.6, 0.9, IR2, CARD, 22, 0.2)
        disc(p, x, z, r * 0.74, yb - 1.5, 0.3, CR, PAPER, 20, 0.08)
        p.sheet(cog_out(8, 0.36, 0, x, z), STL, t=0.2, mat=TIN, bevel=0.0).move(0, yb - 2.0, 0)
    p.sheet([(9.5, 28.6), (26.0, 29.7), (26.0, 29.0), (9.5, 27.8)][::-1], CR, t=0, mat=PAPER).move(0, yb - 1.7, 0)
    # little machines along the floor
    p.box(W - 4, 3.0, 2.2, IR2, top=IR3).move(W / 2, yb - 2.0, 0)
    for i in range(7):
        x = 6 + i * 8.6
        dot(p, x, 1.1, 0.55, WARM, yb - 3.52, 3.4, 0.1 * i)
    pipe(p, [(1.8, yb - 1.4, 2.0), (1.8, yb - 1.4, 16.6), (33.0, yb - 1.4, 16.6), (33.0, yb - 1.4, 20.0)], 0.75, CU, k=8, turn=2.0)
    pipe(p, [(63.4, yb - 1.4, 2.0), (63.4, yb - 1.4, 34.6), (36.5, yb - 1.4, 34.6), (36.5, yb - 1.4, 39.0)], 0.55, "#8f95a3", k=7, turn=2.0)
    disc(p, 17.0, 16.6, 1.9, yb - 1.9, 0.6, BR, TIN, 18, 0.12)
    p.printed("gauge", 17.0, 16.6, 2.95, yb - 2.55, 0, BR)
    for x, z in ((56.6, 9.6), (45.6, 4.9)):                       # axles for the wheels
        disc(p, x, z, 1.3, yb, 1.5, IR2, TIN, 12)
    p.neon(circle(8.7, 26, 56.6, 9.6), OR, r=0.24, y=yb - 0.4, closed=True, glow=7)
    # the slot: a lip of brass, bent outwards
    prof = [(2.0, H + 0.2), (-1.4, H + 0.2), (-4.4, H + 1.2), (-6.8, H + 3.4), (-8.2, H + 6.6), (-8.6, H + 10.4)]
    for a, b in zip(prof, prof[1:]):
        f = p.bm.faces.new([p.bm.verts.new(v) for v in ((a[0], -4.6, a[1]), (b[0], -4.6, b[1]), (b[0], yb + 0.5, b[1]), (a[0], yb + 0.5, a[1]))])
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
        p._paint((f,), BR, TIN, 0.6)
    lip = prof + [(-6.9, H + 10.6), (-6.4, H + 7.4), (-5.2, H + 4.8), (-3.2, H + 2.9), (-0.6, H + 2.0), (2.0, H + 2.0)]
    p.sheet(lip, shade(BR, 1.1), t=1.2, mat=TIN, bevel=0.25).move(0, -5.4, 0)
    for x, z in ((0.6, 1.1), (-2.5, 1.5), (-5.0, 3.0), (-6.9, 5.8), (-7.6, 9.3)):
        rivet(p, x, H + z, 0.26, -5.4, BR2)
    # outside: which way round
    m = p.mark()
    p.sheet(rrect(17.0, 22.0, 1.0, 0, 0, 2), IR, t=0.9, bevel=0.25)
    p.stitch(rrect(15.4, 20.4, 0.6, 0, 0.8, 2), y=-0.05, color=MANILA, dash=1.0, gap=0.7, w=0.22)
    p.sheet([(-5.2, 12.0), (6.0, 14.6), (-3.4, 16.8), (-2.6, 14.1)], "#efe2c4", t=0.0, mat=PAPER).move(0, -0.05, 0)
    p.sheet([(-2.6, 14.1), (6.0, 14.6), (-3.0, 13.2)], "#b9a888", t=0.0, mat=PAPER).move(0, -0.08, 0)
    words(p, "INSERT", 3.0, WARM, 0, -0.05, 7.2)
    words(p, "LETTER", 3.0, WARM, 0, -0.05, 4.4)
    p.neon([(-4.2, 2.6), (3.6, 2.6)], LI, r=0.2, y=-0.4, glow=6)
    p.neon([(2.2, 3.8), (4.6, 2.6), (2.2, 1.4)], LI, r=0.2, y=-0.4, glow=6)
    p.group(m).move(-10.4, yb, 2.2)
    for x in (-16.4, -4.4):
        p.box(1.0, 1.0, 2.4, IR3).move(x, yb + 1.0, 0)
    p.sheet([(-0.4, 0.0), (0.8, 0.0), (0.8, H + 7.0), (-0.4, H + 7.0)], "#2a2730", t=1.0, mat=STRIPE, bevel=0.2).move(0, yb - 0.1, 0)
    # the upper part is closed: sign and dial
    p.sheet(rrect(W, 13.0, 1.4, W / 2, H + 0.4, 3), IR, t=1.2, bevel=0.3).move(0, -4.2, 0)
    behind(p.box(W - 1.0, 22, 12.2, IR2, side=IR3).move(W / 2, 8.6, H + 0.6))
    rivets(p, (2.0, H + 1.6), (W - 2.0, H + 1.6), 10, 0.36, -4.2, "#8a8794")
    p.sheet(rrect(37.0, 9.0, 1.0, 21.6, H + 2.6, 3), OX, t=0.6, bevel=0.2).move(0, -4.8, 0)
    sign(p, "PUNCH IN", 10.0, OR, 21.6, -5.1, H + 4.7, glow=0.62, rim=CR, res=2, lim=16)
    marquee(p, rrect(35.6, 7.8, 0.6, 21.6, H + 3.2, 2), WARM, 3.4, 0.36, -4.95, 3.6)
    dx, dz = 53.4, H + 7.4
    p.sheet(circle(8.6, 34, dx, dz), BR, t=2.0, mat=TIN, holes=[circle(7.2, 30, dx, dz)], bevel=0.4).move(0, -6.2, 0)
    p.sheet(circle(7.4, 30, dx, dz), "#1b1922", t=0).move(0, -5.0, 0)
    for h in range(12):
        a = math.radians(h * 30)
        k, q = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a))) * (0.34 if h % 3 == 0 else 0.17)
        p.poly([(dx + v.x, -5.05, dz + v.y) for v in (k * 5.0 - q, k * 5.0 + q, k * 6.5 + q, k * 6.5 - q)], "#ecdcb4")
    p.neon(circle(9.0, 30, dx, dz), LI, r=0.2, y=-5.4, closed=True, glow=6)
    plank(p, W + 3.0, 25, 2.2, K, W / 2, -5.4, H + 13.4, 2, step=17)
    # towers of lamps at the mouth
    for z in range(4, int(H), 6):
        dot(p, 0.2, z, 0.5, WARM if (z // 6) % 2 else OR, yb - 0.3, 5, 0.12 * (z // 6))
    return p


def cx_gate_front():
    """The near edge of it, so we look in from the side."""
    p = Piece(322)
    plank(p, GW, 2.4, 1.5, IR, GW / 2, -1.3, -1.45, 2, step=17)
    p.neon([(0.6, GH - 0.4), (GW - 1.0, GH - 0.4)], CR, r=0.24, y=-4.4, glow=7)
    girder(p, (GW - 0.8, 1.0), (GW - 0.8, GH - 0.6), 2.2, IR, -3.4, 0.6, 10, fine=True)
    return p


def cx_gate_lit():
    """What comes on when you are in: a green sign, and every card in the city knows it."""
    p = Piece(323)
    yb = 20.0
    sign(p, "ON TIME", 4.6, LI, 20.8, yb - 1.85, 21.3, glow=1.1)
    for i in range(4):
        p.halo(9.0 + i * 15.0, 12.0, 15.0, (LI, WARM, OR, LI)[i], yb - 1.0, 12, 0.30)
    p.neon([(1.5, 0.6), (GW - 2, 0.6)], LI, r=0.3, y=yb - 4.2, glow=9)
    p.neon([(1.5, GH - 1.0), (GW - 2, GH - 1.0)], LI, r=0.3, y=yb - 1.2, glow=9)
    return p


def cx_gate_late():
    """What it says until then."""
    return sign(Piece(325), "LATE", 4.6, CR, 8.4, 20.0 - 1.85, 21.3, glow=0.8)


def cx_stamp():
    """The hammer that prints the hour. Origin at the bottom of its plate."""
    p = Piece(324)
    p.sheet(rrect(13.0, 3.4, 0.5, 0, 0.7, 2), IR2, t=5.0, mat=TIN, bevel=0.2).move(0, -2.5, 0)
    p.sheet(rect(12.0, 0.75, 0, 0), "#8c2a2e", t=4.6, mat=PLASTIC, bevel=0.0).move(0, -2.3, 0)
    lathe(p, [(2.6, 4.0), (2.6, 5.2), (1.3, 6.2), (1.3, 26.0)], 12, "#a9adb8", TIN, smooth_=False)
    p.tube(2.0, 1.6, BR, 12, mat=TIN).move(0, 0, 8.2)
    p.sheet(rect(9.4, 1.7, 0, 1.6), MANILA, t=0, mat=PAPER).move(0, -2.54, 0)
    words(p, "TIME", 1.7, "#2a2026", 0, -2.58, 1.8)
    return p


# --- where the winds come from ------------------------------------------------------------------------------------------------------------------------------
def cx_fans():
    """Two fans in a rack, hanging from a light bulb that is lighter than air. Origin between the fans; they blow to the right."""
    p = Piece(341)
    m = p.mark()
    for s in (-1, 1):
        z = s * 3.6
        disc(p, 0, z, 3.55, 0, 0.5, OX, CARD, 20, 0.14, hole=3.1)
        p.tube(3.3, 2.6, OX2, 20, mat=TIN, open_=True, axis="Y").move(0, 2.6, z)
        p.sheet(circle(3.1, 18, 0, z), "#1a161d", t=0).move(0, 2.2, 0)
        p.neon(circle(3.62, 20, 0, z), LI, r=0.13, y=-0.62, closed=True, glow=7)
        for r in (1.15, 2.2):
            p.wire([(math.cos(math.tau * i / 12) * r, -0.72, z + math.sin(math.tau * i / 12) * r) for i in range(12)], 0.06, STL, TIN, closed=True, k=3)
        for i in range(6):
            a = math.tau * i / 6 + 0.2
            p.stick((math.cos(a) * 0.3, -0.75, z + math.sin(a) * 0.3), (math.cos(a) * 3.2, -0.62, z + math.sin(a) * 3.2), 0.06, STL, 3, TIN)
        disc(p, 0, z, 0.5, -0.7, 0.2, BR, TIN, 10)
    for x in (-3.95, 3.95):
        p.sheet(rect(0.8, 15.4, x, -7.7), IR, t=0.6, bevel=0.1).move(0, 0.4, 0)
    p.sheet(rect(8.7, 0.8, 0, 7.2), IR, t=0.6, bevel=0.1).move(0, 0.4, 0)
    p.sheet(rect(8.7, 0.9, 0, -8.0), "#2a2730", t=0.6, mat=STRIPE, bevel=0.1).move(0, 0.4, 0)
    p.group(m).turn(48, "Z")
    for s in (-1, 1):
        k = 3.9 * s
        links(p, (k * 0.66, k * 0.74, 7.9), (s * 0.9, 0.2, 13.8), 0.34, "#a9adb8")
    bulb_glass(p, 0, 15.6, 3.6, "#6a2c10", OR, 0.0, sock=BR)
    p.halo(0, 21.6, 11.0, OR, -4.0, 22, 0.5)
    lathe(p, [(0.8, 0), (1.1, 0.5), (0.9, 1.0), (0, 1.3)], 9, IR2, TIN).turn(180, "Y").move(0, 0, 13.6)
    return p


def cx_fan():
    """Five blades and a hub, facing the audience until somebody turns them."""
    p = Piece(342)
    for i in range(5):
        a = 72 * i
        o = [(0.35, -0.25), (1.6, -0.75), (2.75, -0.55), (2.95, 0.25), (2.6, 0.75), (1.4, 0.55), (0.35, 0.25)]
        k = math.radians(a)
        vs = []
        for u, v in o:
            y = -0.35 * v
            vs.append(p.bm.verts.new((math.cos(k) * u - math.sin(k) * v, y, math.sin(k) * u + math.cos(k) * v)))
        f = p.bm.faces.new(vs)
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        p._paint((f,), (BR, "#d9bd86")[i % 2] if i < 4 else CU, TIN, 1.0)
    disc(p, 0, 0, 0.62, -0.1, 0.4, "#b5301f", PLASTIC, 12, 0.1)
    return live(p)


def cx_furnace():
    """A furnace set into the pavement. It blows straight up. Origin at street level, 2.6 m deep."""
    p = Piece(343)
    w = 14.0
    p.sheet(rect(w, 2.7), IR, t=2.4, bevel=0.16, side_mat=CARD).move(0, -1.3, 0)
    rivets(p, (-6.6, 2.35), (6.6, 2.35), 12, 0.13, -1.3, "#8a8794")
    for i in range(5):
        x = (i - 2) * 2.6
        o = [(x - 0.95, 0.35), (x + 0.95, 0.35), (x + 0.95, 1.2)] + arc(0.95, 0, 180, 5, x, 1.2)[1:-1] + [(x - 0.95, 1.2)]
        p.sheet(offset(o, 0.22), OX, t=0.2, bevel=0.06).move(0, -1.5, 0)
        p.sheet(o, OR, t=0, mat=PULSE).move(0, -1.53, 0)
        pulse(p, p, 0.13 * i)
        for k in (-0.5, 0.0, 0.5):
            p.box(0.13, 0.13, 1.75, IR3, mat=PLASTIC).move(x + k, -1.6, 0.35)
        p.halo(x, 1.1, 1.9, OR, -1.75, 10, 0.5)
    # the grate on top, coals under it
    p._quad((-6.4, -1.0, 2.72), (12.8, 0, 0), (0, 1.9, 0), "#ff7a1e", PULSE)
    for i in range(14):
        p.box(0.22, 2.3, 0.22, IR3, mat=TIN).move(-6.3 + i * 0.97, -0.05, 2.72)
    for s in (-1, 1):
        p.sheet(rrect(1.3, 3.6, 0.3, s * 7.1, 0, 2), OX, t=2.6, bevel=0.12, side_mat=CARD).move(0, -1.45, 0)
        nut(p, s * 7.1, 2.9, 0.3, -1.45, BR)
    pipe(p, [(8.4, 0.2, 0.0), (8.4, 0.2, 4.6), (7.0, 0.2, 4.6), (7.0, 0.2, 3.5)], 0.3, CU, k=7, turn=0.6)
    disc(p, 8.4, 2.5, 0.8, 0.0, 0.3, BR, TIN, 14, 0.06)
    p.printed("gauge", 8.4, 2.5, 1.25, -0.33, 0, BR)
    p.neon([(-6.2, 2.95), (6.2, 2.95)], OR, r=0.12, y=-1.25, glow=9)
    return p


def cx_flame():
    """A flame of tissue paper. Origin at its foot."""
    p = Piece(344)
    o = smooth([(-0.9, 0), (0.9, 0), (1.25, 1.2), (0.7, 2.2), (0.85, 3.2), (0.1, 2.7), (-0.35, 4.4), (-0.8, 2.6), (-1.3, 1.3)], 1)
    p.sheet(o, "#e8480e", t=0, mat=PULSE)
    q = shift(o, 0.0, 0.05, 0.62)
    p.sheet(q, "#ffae2e", t=0, mat=PULSE).move(0, -0.12, 0)
    pulse(p, p, 0.12)
    p.halo(0, 1.6, 2.6, OR, -0.3, 12, 0.55)
    return p


def cx_top():
    """A humming top. Spins about the line x = 0, y = 0; origin at its tip."""
    p = Piece(345)
    prof = [(0.0, 0.0), (0.16, 0.35), (0.5, 0.7), (1.5, 1.5), (2.45, 2.35), (2.75, 2.95), (2.45, 3.55), (1.5, 4.1), (0.45, 4.45), (0.32, 4.6), (0.32, 6.0)]
    n = 16
    prev = None
    for j, (r, z) in enumerate(prof):
        ring = [p.bm.verts.new((math.cos(math.tau * i / n) * max(r, 0.02), math.sin(math.tau * i / n) * max(r, 0.02), z)) for i in range(n)]
        if prev:
            for i in range(n):
                k = (i + 1) % n
                f = p.bm.faces.new((prev[i], prev[k], ring[k], ring[i]))
                f.smooth = True
                if j <= 2 or j >= 9:
                    c = BR
                elif j == 5 or j == 6:
                    c = (LI, "#1d1b22")[(i // 2) % 2]
                else:
                    c = (OX, MANILA)[((i + j) // 2) % 2]
                p._paint((f,), "#8fbf2f" if c == LI else c, TIN if c == BR else PLASTIC, 1.0)
        prev = ring
    p.ball(0.62, OX, 9, 5, PLASTIC).move(0, 0, 6.3)
    p.stick((-1.1, 0, 5.6), (1.1, 0, 5.6), 0.14, STL, 6, TIN)
    return live(p)


def cx_sink():
    """The compressor: a ring of iron that spits cold air. Hangs on hooks from somewhere. Origin: middle of its mouth, blowing down."""
    p = Piece(346)
    p.sheet(rrect(17.0, 2.4, 0.8, 0, 0.2, 2), IR, t=2.6, bevel=0.2, side_mat=CARD).move(0, -1.4, 0)
    p.sheet(rect(15.4, 0.7, 0, -0.45), "#2a2730", t=2.2, mat=STRIPE, bevel=0.08).move(0, -1.2, 0)
    for i in range(6):
        x = -6.0 + i * 2.4
        disc(p, x, 1.45, 0.78, -1.4, 0.2, BR2, TIN, 12)
        p.sheet(circle(0.52, 10, x, 1.45), LI, t=0, mat=PULSE).move(0, -1.63, 0)
        pulse(p, p, i * 0.09)
    p.neon([(-7.4, -0.62), (7.4, -0.62)], "#9fd8ff", r=0.13, y=-1.0, glow=9)
    p.sheet(rrect(17.0, 1.6, 0.6, 0, 12.4, 2), IR, t=2.6, bevel=0.2, side_mat=CARD).move(0, -1.4, 0)
    for s in (-1, 1):
        p.stick((s * 7.6, 0.2, 2.4), (s * 7.6, 0.2, 12.6), 0.32, STL, 7, TIN)
        links(p, (s * 5.0, 0.0, 14.0), (s * 5.0, 0.0, 30.0), 0.55, "#a9adb8")
    p.digits(80, 0, 13.2, 1.1, -1.43, IR)
    return p


def cx_bellows():
    """The bag between its plates. 8 m long when it is full; the script squeezes it. Origin at its foot."""
    p = Piece(347)
    n = 7
    for i in range(n):
        z0, z1 = 8.0 * i / n, 8.0 * (i + 1) / n
        zm = (z0 + z1) / 2
        c = (OX, "#8c3524")[i % 2]
        for a, b, f_ in (((5.0, z0), (6.4, zm), 1.12), ((6.4, zm), (5.0, z1), 0.86)):
            p.poly([(-a[0], -0.9 if a[0] < 6 else -1.6, a[1]), (a[0], -0.9 if a[0] < 6 else -1.6, a[1]), (b[0], -0.9 if b[0] < 6 else -1.6, b[1]), (-b[0], -0.9 if b[0] < 6 else -1.6, b[1])], shade(c, f_), CARD)
        p.stitch([(-6.0, zm), (6.0, zm)], y=-1.63, color=MANILA, dash=0.7, gap=0.6, w=0.12, closed=False)
    behind(p.box(10.0, 1.0, 8.0, "#3c1a16").move(0, 0.4, 0))
    return p


# --- machines ---------------------------------------------------------------------------------------------------------------------------------------------
def cx_organ():
    """A row of cylinders on a bench. The pistons are pieces of their own; cylinder i stands at x = -14.4 + 4.8 i, 12 + 2.2 i high."""
    p = Piece(361)
    behind(p.box(37.0, 8.0, 5.4, IR2, top=IR3).move(0, 4.4, 0))
    roots(p, 36.6, 0.5, 7.0)
    p.sheet(rect(37.0, 5.4), IR, t=0.8, bevel=0.2)
    rivets(p, (-17.6, 4.8), (17.6, 4.8), 8, 0.24, 0, "#8a8794")
    for i in range(7):
        x, h = -14.4 + 4.8 * i, 12.0 + 2.2 * i
        for o, c in (([(-0.95, 2.3), (0.95, 2.3), (0, 4.5)], 1.22), ([(-0.95, 1.6), (0.95, 1.6), (0.95, 2.35), (-0.95, 2.35)], 0.0), ([(0, 0.3), (0.95, 1.65), (-0.95, 1.65)], 1.12)):
            p.sheet(o, "#120e14" if c == 0 else mix(((OX, BR2, IR, "#a9adb8", OX, CU, IR)[i]), "#ffffff", c - 1.0), t=0.0, mat=PAPER if c == 0 else TIN).move(x, 0.98 if c else 1.02, 5.4)
        c, mt = ((OX, CARD), (BR2, TIN), (IR, CARD), ("#a9adb8", TIN), (OX, CARD), (CU, TIN), (IR, CARD))[i]
        lathe(p, [(2.1, 0), (2.1, 1.0), (1.85, 1.2), (1.85, h - 5.4 - 1.4), (2.15, h - 5.4 - 1.2), (2.15, h - 5.4)], 12, c, mt, smooth_=False).move(x, 3.0, 5.4)
        p.tube(1.95, 0.5, BR, 14, mat=TIN, open_=True).move(x, 3.0, 5.4 + (h - 5.4) * 0.5)
        p.sheet(circle(1.9, 14), "#17131a", t=0).turn(-90, "X").move(x, 3.0, h - 0.05)
        p.neon([(x + math.cos(math.radians(a)) * 2.2, 3.0 + math.sin(math.radians(a)) * 2.2, h - 2.2) for a in range(188, 353, 27)], (OR, LI, CR)[i % 3], r=0.15, glow=7)
        p.sheet(rrect(2.6, 0.9, 0.3, x, 3.65, 2), OR, t=0, mat=PULSE).move(0, -0.04, 0)
        pulse(p, p, i / 7.0)
        p.sheet(chamfer(3.0, 1.3, 0.3, x, 3.45), BR2, t=0.2, mat=TIN, bevel=0.0, holes=[chamfer(2.5, 0.8, 0.25, x, 3.7)]).move(0, -0.2, 0)
    pipe(p, [(-18.0, 1.6, 0.0), (-18.0, 1.6, 9.6), (-16.4, 1.6, 9.6)], 0.5, CU, k=8, turn=1.0)
    # two octaves of keys on a shelf
    p.box(20.6, 2.6, 0.9, "#8a5a2c", mat=WOOD, bottom=True).move(0, -1.5, 1.0)
    for i in range(15):
        x = -9.8 + 1.4 * i
        down = 0.22 if i in (3, 7, 12) else 0.0
        p._quad((x - 0.65, -2.75, 1.9), (1.3, 0, 0), (0, 0, 0.72 - down), "#d9cba6", PLASTIC)
        p._quad((x - 0.65, -2.75, 2.62 - down), (1.3, 0, 0), (0, 2.7, down), "#efe3c2", PLASTIC)
        if i % 7 in (0, 1, 3, 4, 5) and i < 14:
            p._quad((x + 0.28, -1.75, 2.62), (0.84, 0, 0), (0, 0, 0.62), "#2a2430", PLASTIC)
            p._quad((x + 0.28, -1.75, 3.24), (0.84, 0, 0), (0, 1.7, 0), "#3a3442", PLASTIC)
    p.sheet(rect(37.0, 0.8, 0, 0), "#2a2730", t=0.3, mat=STRIPE, bevel=0.08).move(0, -0.3, 0)
    return p


def cx_piston():
    """Rod and head. Origin: the underside of the head."""
    p = Piece(362)
    p.tube(0.75, 9.0, "#b9bdc9", 9, mat=TIN, open_=True).move(0, 0, -9.0)
    lathe(p, [(1.6, 0), (1.7, 0.25), (1.7, 1.2), (1.5, 1.45), (0.6, 1.5), (0.5, 2.1), (0, 2.2)], 14, "#8f95a3", TIN, smooth_=False)
    p.tube(1.74, 0.3, OX, 14, mat=TIN, open_=True).move(0, 0, 0.55)
    return p


def cx_typist():
    """A typewriter without its case. The bars lie in a basket and swing up to the middle, (0, 26). Origin on the street."""
    p = Piece(363)
    p.sheet([(-22.0, 0), (22.0, 0), (20.4, 6.0), (-20.4, 6.0)], OX, t=8.0, bevel=0.3, side_mat=CARD)
    roots(p, 43.4, 0.5, 7.4)
    for i in range(9):
        x = -16.4 + i * 4.1
        disc(p, x, 3.0, 1.45, 0, 0.7, "#a9adb8", TIN, 14)
        p.sheet(circle(1.16, 14, x, 3.0), WARM if i % 3 == 1 else "#1d1b22", t=0, mat=PULSE if i % 3 == 1 else PAPER).move(0, -0.74, 0)
        if i % 3 == 1:
            pulse(p, p, 0.1 * i)
        words(p, "TIMEFLIES"[i], 1.8, "#1b1016" if i % 3 == 1 else "#e8dcc0", x, -0.78, 2.36, "RubikMonoOne-Regular")
    # the dish, the iron segment that holds the bars, the knitted cushion they rest on
    p.sheet(sector(9.6, 17.6, 187, 353, 18, 0, 26.0), IR3, t=0.0).move(0, 4.3, 0)
    p.sheet(sector(8.3, 10.0, 184, 356, 18, 0, 26.0), "#7f8492", t=1.3, mat=TIN, bevel=0.2).move(0, 2.75, 0)
    for i in range(BARS):
        a = math.radians(198 + 144 * i / (BARS - 1))
        c, q = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a))) * 0.32
        p.poly([(v.x, 2.72, 26.0 + v.y) for v in (c * 8.55 - q, c * 9.8 - q, c * 9.8 + q, c * 8.55 + q)][::-1], "#17141a")
    p.sheet(sector(17.4, 19.5, 187, 353, 20, 0, 26.0), "#8a2632", t=2.2, mat=KNIT, bevel=0.35, side_mat=CARD).move(0, 1.5, 0)
    p.neon([(math.cos(math.radians(a)) * 19.95, 26.0 + math.sin(math.radians(a)) * 19.95) for a in range(188, 353, 9)], OR, r=0.22, y=1.3, glow=7)
    for s in (-1, 1):                                              # posts for the carriage, a spool of ribbon on each
        p.box(2.2, 3.0, 28.0, IR2).move(s * 21.6, 5.0, 0)
        p.sheet(rect(2.2, 28.0, s * 21.6, 0), IR, t=0.4, bevel=0.12, holes=[circle(0.45, 7, s * 21.6, 9.0 + i * 3.4) for i in range(5)]).move(0, 3.1, 0)
        disc(p, s * 21.6, 29.6, 2.7, 3.0, 0.5, IR2, TIN, 18, 0.1)
        disc(p, s * 21.6, 29.6, 2.0, 2.5, 0.3, "#c4203a", PAPER, 16)
        gear(p, s * 21.6, 29.6, 8, STL, m=0.26, y=2.1, t=0.15, arms=0, bolt=False, bevel=0.0, mat=TIN)
    p.box(48.0, 1.2, 1.2, STL, mat=TIN, bottom=True).move(0, 6.4, 22.4)
    return p


BARS = 14                                               # as many as in districts/clockworks.gd


def typebar(ch, seed):
    """One bar, from its hinge (origin) to its letter, 9 m to the right. At rest we see its back, so the letter is there."""
    p = Piece(seed)
    p.sheet([(-0.55, -0.42), (8.0, -0.25), (8.0, 0.25), (-0.55, 0.42)], "#a9adb8", t=0.4, mat=TIN, bevel=0.0, back=True).move(0, -0.2, 0)
    p.sheet(chamfer(1.9, 2.7, 0.3, 8.9, -1.35), "#8f95a3", t=1.1, mat=TIN, bevel=0.0, back=True).move(0, -0.55, 0)
    p.text(ch, 1.9, "#ecdcb4", 0, "SairaStencilOne-Regular", 0, 0, -0.68, res=0)
    p.turn(180, "Z").turn(-90, "Y").move(8.9, 0.6, 0)
    disc(p, 0, 0, 0.62, -0.2, 0.2, BR, TIN, 8)
    return live(p)


def cx_typebar_t():
    return typebar("T", 364)


def cx_typebar_i():
    return typebar("I", 376)


def cx_typebar_k():
    return typebar("K", 377)


def cx_carriage():
    """Roller, paper and all. Slides to the left while somebody types. Origin: where the letters land."""
    p = Piece(365)
    p.sheet([(-21.0, -3.2), (21.0, -3.2), (21.0, 8.4), (-21.0, 9.4)], MANILA, t=0.15, mat=PAPER, bevel=0.0)
    r = p.rng
    for z in (3.7, 6.3):                                           # what has been written already
        x = -17.0
        while x < 15.0:
            l = r.uniform(1.6, 5.2)
            p.panel(l, 0.5, PAPER, "#4a3a40", x + l / 2, -0.03, z)
            x += l + 1.0
    p.tube(2.3, 46.0, "#24222b", 14, mat=PLASTIC, open_=True, axis="X").move(-23.0, 1.4, -3.4)
    for s in (-1, 1):
        lathe(p, [(1.0, 0), (2.7, 0.2), (3.0, 0.7), (3.0, 2.0), (2.4, 2.6), (0, 2.7)], 14, BR, TIN, "X", smooth_=False)
        if s < 0:
            p.turn(180, "Z")
        p.move(s * 23.0, 1.4, -3.4)
        p.stick((s * 21.6, 0.6, -3.0), (s * 21.6, 0.6, 1.2), 0.3, STL, 6, TIN)
    p.stick((-21.6, 0.2 - 0.6, 5.0), (21.6, 0.2 - 0.6, 5.0), 0.2, STL, 6, TIN)
    p.stick((-23.0, -0.4, 0.8), (-28.0, -1.0, 2.4), 0.3, STL, 7, TIN)
    p.ball(0.7, CR, 9, 5, PLASTIC).move(-28.2, -1.0, 2.5)
    p.tube(2.36, 0.5, OR, 14, mat=PAPER, open_=True, axis="X").move(-17.0, 1.4, -3.4)
    p.tube(2.36, 0.5, OR, 14, mat=PAPER, open_=True, axis="X").move(16.5, 1.4, -3.4)
    return p


def cx_pframe():
    """The frame of the pendulum: two pencils sixty metres long, a house at the top. The pivot is 58 m up, origin on the street."""
    p = Piece(366)
    for s in (-1, 1):
        pencil(p, (s * 2.4, 63.0), (s * 21.0, 0.4), 1.5, (OX, "#5c7a2e")[(s + 1) // 2], y=4.0)
        p.box(6.0, 5.0, 1.4, IR2).move(s * 21.0, 4.0, 0)
        roots(p, 6.0, 1.5, 5.0, s * 21.0)
    girder(p, (-9.0, 40.0), (9.0, 40.0), 2.4, IR, 3.4, 0.6, 5)
    plank(p, 17.0, 7.0, 1.7, K, 0, 0.0, 55.4 + 7.4, 2, step=20)
    m = p.mark()
    p.sheet(rrect(11.4, 7.2, 0.8, 0, 0, 2), IR, t=5.0, bevel=0.25, side_mat=CARD, holes=[]).move(0, 0.8, 0)
    p.sheet(circle(2.5, 18, 0, 3.2), "#1a161d", t=0).move(0, 0.76, 0)
    p.neon(circle(2.75, 22, 0, 3.2), CR, r=0.18, y=0.5, closed=True, glow=6)
    for s in (-1, 1):
        window(p, s * 4.2, 2.2, 1.5, 2.0, WARM, BR2, y=0.8, sill=False)
    p.group(m).move(0, 0, 55.4)
    p.sheet([(-8.2, 64.5), (8.2, 64.5), (0, 70.5)], OX, t=5.4, bevel=0.25).move(0, 0.8, 0)
    p.printed("clock", 0, 66.4, 2.8, 0.76, 0, OX)
    hands(p, 0, 66.4, 1.2, 4, 40, 0.72)
    p.bulb(0, 71.6, 0.7, CR, 3.0, 5)
    p.stick((0, 3.0, 70.3), (0, 3.0, 71.4), 0.15, STL, 5, TIN)
    return p


def cx_pendulum():
    """Fifty metres of ruler and a bob with a light in it. Origin at the pivot."""
    p = Piece(367)
    p.sheet(rect(1.9, 45.0, 0, -44.6), "#dca63c", t=0.5, mat=WOOD, bevel=0.12, turned=True)
    for i in range(1, 44):
        p._quad((-0.93, -0.03, -i), (1.1 if i % 5 == 0 else 0.6, 0, 0), (0, 0, 0.12), INK, PAPER)
    nut(p, 0, 0, 0.9, 0, BR)
    disc(p, 0, -47.0, 5.6, -0.2, 1.3, BR, TIN, 30, 0.35)
    disc(p, 0, -47.0, 4.5, -1.5, 0.12, OX, CARD, 28, 0.0)
    q = []
    for i in range(46):
        a = i * 0.42
        q.append((math.cos(a) * (0.3 + i * 0.085), -47.0 + math.sin(a) * (0.3 + i * 0.085)))
    p.neon(q, OR, r=0.17, y=-1.95, glow=5)
    lathe(p, [(0.7, 0), (0.7, 1.6), (0.3, 2.4), (0, 2.5)], 8, STL, TIN).turn(180, "Y").move(0, 0.4, -52.4)
    p.sheet(rrect(3.4, 2.4, 0.3, 0, -42.4, 2), IR2, t=0.8, mat=TIN, bevel=0.12).move(0, -0.4, 0)
    return p


def cx_rail():
    """24 m of overhead chain, on posts 23 m high. Light bulbs ride under it, hanging from z = 0 down."""
    p = Piece(368)
    L = 24.0
    p.box(L, 1.4, 0.9, IR, side=IR2, bottom=True).move(0, 1.6, 0.4)
    p.sheet(rect(L, 0.9, 0, 0.4), IR, t=0.2, bevel=0.07).move(0, 0.7, 0)
    for i in range(12):
        x = -11.0 + i * 2.0
        disc(p, x, 0.85, 0.52, 0.7, 0.3, (BR, "#8f95a3")[i % 2], TIN, 9)
    p.neon([(-L / 2 + 0.2, 1.55), (L / 2 - 0.2, 1.55)], CR, r=0.13, y=0.6, glow=8)
    for x in (-6.0, 6.0):
        girder(p, (x, -26.2), (x, 1.4), 1.5, IR, 2.6, 0.5, 8)
    girder(p, (-5.6, -14.0), (5.6, -3.0), 1.0, IR2, 3.0, 0.3, 5)
    girder(p, (5.6, -14.0), (-5.6, -3.0), 1.0, IR2, 3.3, 0.3, 5)
    return p


def cx_bulb():
    """A bulb on its way to the tester, still dark. Hangs from the origin."""
    p = Piece(369)
    p.stick((0, 0, 0.4), (0, 0, -1.6), 0.12, STL, 5, TIN)
    lathe(p, [(0.9, 0), (1.0, 0.3), (0.5, 0.8), (0, 0.9)], 8, IR2, TIN).move(0, 0, -2.0)
    bulb_glass(p, 0, -3.6, 2.0, "#4a3a34", OR, 0.0, up=False, on=0, sock=BR)
    return p


def cx_bulb_lit():
    """And what it looks like afterwards: laid over the dark one."""
    p = Piece(370)
    r = 2.0
    q = [(-0.42, 1.30), (-0.34, 1.86), (-0.17, 1.55), (0.0, 1.92), (0.17, 1.55), (0.34, 1.86), (0.42, 1.30)]
    p.neon([(a * r, -3.6 - b * r) for a, b in q], WARM, r=0.13, y=-1.05 * r, glow=8)
    p.halo(0, -3.6 - 1.65 * r, 5.4, WARM, -1.1 * r, 20, 0.95)
    return p


def cx_tester():
    """It says whether a light bulb is a light bulb. Stands around the rail; the rail runs through at z = 23."""
    p = Piece(371)
    for s in (-1, 1):
        p.box(3.2, 4.6, 29.0, IR2).move(s * 7.0, 4.4, 0)
        roots(p, 3.2, 1.8, 4.8, s * 7.0)
        p.sheet(rect(3.2, 29.0, s * 7.0, 0), IR, t=0.6, bevel=0.16).move(0, 1.6, 0)
        p.sheet(rect(3.6, 1.6, s * 7.0, 0), "#2a2730", t=0.4, mat=STRIPE, bevel=0.1).move(0, 1.2, 0)
    p.sheet(rrect(18.4, 7.6, 1.0, 0, 26.4, 3), OX, t=5.4, bevel=0.3, side_mat=CARD).move(0, 0.8, 0)
    p.panel(9.0, 3.2, EQ, LI, -2.4, 0.74, 28.4, ((0, 0), (9, 0), (9, 1), (0, 1)))
    p.sheet(rrect(9.8, 4.0, 0.4, -2.4, 28.0, 2), IR2, t=0.3, mat=TIN, bevel=0.08, holes=[rect(9.0, 3.2, -2.4, 28.4)]).move(0, 0.5, 0)
    for i, c in enumerate((CR, WARM, LI)):
        p.bulb(5.6, 28.4 + i * 1.6, 0.55, c, 0.6, glow=4)
    sign(p, "TEST", 2.4, WARM, 0, 0.4, 34.3)
    p.sheet(rrect(9.2, 3.0, 0.4, 0, 33.8, 2), IR, t=0.5, bevel=0.12).move(0, 0.7, 0)
    p.neon([(-5.2, 26.0), (5.2, 26.0)], LI, r=0.16, y=0.6, glow=9)
    return p


def cx_mast():
    """A mast that collects weather. 44 m, the ball at the top is at z = 42."""
    p = Piece(372)
    H = 38.0
    for s in (-1, 1):
        girder(p, (s * 5.0, 0.4), (s * 1.5, H), 1.7, IR, 1.0, 0.5, 11)
    for i in range(6):
        z0, z1 = i * H / 6 + 0.8, (i + 1) * H / 6 - 0.2
        w0, w1 = 5.0 - 3.5 * z0 / H, 5.0 - 3.5 * z1 / H
        k = 1 if i % 2 else -1
        p.stick((k * w0, 1.8, z0), (-k * w1, 1.8, z1), 0.3, IR2, 5, TIN)
    p.box(13.0, 5.0, 1.6, IR2, top=IR3).move(0, 2.8, 0)
    roots(p, 13.0, 0.4, 5.0)
    p.sheet(rect(13.0, 1.6), "#2a2730", t=0.4, mat=STRIPE, bevel=0.1).move(0, 0.2, 0)
    for i in range(4):                                             # insulators
        lathe(p, [(1.1, 0), (2.0 - i * 0.2, 0.35), (2.0 - i * 0.2, 0.6), (1.0, 0.9)], 12, "#9a3a28" if i % 2 else MANILA2, PLASTIC).move(0, 1.4, H - 0.6 + i * 0.95)
    p.ball(1.9, "#a9adb8", 14, 8, TIN).move(0, 1.4, 42.4)
    for z in (12.0, 25.0):
        p.neon([(-5.0 + 3.5 * z / H - 0.9, z), (5.0 - 3.5 * z / H + 0.9, z)], LI, r=0.16, y=0.5, glow=7)
    p.printed("warning", 0, 5.0, 3.4, 0.7, 4, IR)
    p.sheet(rrect(4.4, 4.0, 0.3, 0, 3.0, 2), IR2, t=0.2, bevel=0.06).move(0, 0.8, 0)
    return p


def cx_arc():
    """Lightning from one mast to the next, 46 m to the right. Origin at the first ball."""
    p = Piece(373)
    r = random.Random(5)
    pts = [(0.0, 0.0)]
    n = 15
    for i in range(1, n):
        t = i / n
        pts.append((46.0 * t + r.uniform(-0.9, 0.9), 5.0 * math.sin(math.pi * t) + r.uniform(-2.4, 2.4) * math.sin(math.pi * t) ** 0.5))
    pts.append((46.0, 0.0))
    p.neon(pts, "#cfc0ff", r=0.20, y=0, glow=14)
    for k, s in ((4, 1), (8, -1), (11, 1)):
        a = pts[k]
        q = [a, (a[0] + 1.6, a[1] + s * 2.2), (a[0] + 1.9, a[1] + s * 3.6), (a[0] + 3.8, a[1] + s * 5.6)]
        p.neon(q, "#cfc0ff", r=0.12, y=0, glow=12)
    return p


def cx_press():
    """The drop hammer. The ram falls on (0, 4.2). Origin on the street."""
    p = Piece(374)
    for s in (-1, 1):
        o = [(s * 11.0, 0), (s * 6.0, 0), (s * 6.0, 23.0), (s * 9.4, 23.0)]
        p.sheet(o[::-1] if s > 0 else o, IR, t=6.0, bevel=0.3, side_mat=CARD).move(0, 0.4, 0)
        roots(p, 5.0, 0.6, 5.6, s * 8.5)
        rivets(p, (s * 7.0, 1.4), (s * 7.0, 22.0), 9, 0.26, 0.4, "#8a8794")
        p.neon([(s * 5.75, 5.4), (s * 5.75, 22.4)], OR, r=0.16, y=0.5, glow=7)
        porthole(p, s * 8.1, 17.4, 0.9, WARM, 0.4, BR, 12, 0.35, 0.3)
    p.sheet(rrect(21.0, 5.6, 0.9, 0, 23.0, 3), OX, t=7.0, bevel=0.35, side_mat=CARD).move(0, -0.2, 0)
    sign(p, "ONE A MINUTE", 2.5, WARM, 0, -0.5, 24.9)
    lathe(p, [(3.4, 0), (3.4, 5.4), (3.8, 5.6), (3.8, 6.6), (1.2, 7.4), (1.2, 9.0), (0, 9.0)], 16, BR2, TIN, smooth_=False).move(0, 3.4, 28.6)
    pipe(p, [(3.0, 3.0, 32.6), (9.6, 3.0, 32.6), (9.6, 3.0, 28.4)], 0.55, CU, k=8, turn=1.4)
    # the anvil and what lies on it
    p.sheet([(-5.4, 0), (5.4, 0), (4.0, 2.0), (4.6, 3.4), (-4.6, 3.4), (-4.0, 2.0)], IR2, t=5.0, mat=TIN, bevel=0.3).move(0, 0.6, 0)
    roots(p, 10.6, 0.8, 4.6)
    p.box(4.6, 2.4, 0.8, OR, mat=PULSE).move(0, 2.4, 3.4)
    pulse(p, p, 0.05)
    p.halo(0, 3.9, 5.2, OR, 0.6, 18, 0.8)
    return p


def cx_ram():
    """The weight. Origin at its underside."""
    p = Piece(375)
    p.sheet(rrect(9.6, 6.4, 0.6, 0, 0.0, 2), "#8f95a3", t=4.0, mat=TIN, bevel=0.3).move(0, -2.0, 0)
    p.sheet(rect(6.4, 0.8, 0, -0.7), IR2, t=3.4, mat=TIN, bevel=0.0).move(0, -1.7, 0)
    words(p, "5t", 3.2, "#2a2026", 0, -2.05, 2.1)
    p.tube(1.0, 20.0, "#c9ccd6", 10, mat=TIN, open_=True).move(0, 0, 6.4)
    return p


def cx_cabin():
    """A matchbox to sit in. Hangs from the origin."""
    p = Piece(376)
    p.stick((0, 0, 0.0), (0, 0, -1.3), 0.12, STL, 5, TIN)
    behind(p.box(4.2, 3.0, 2.9, OX, side=OX2, bottom=True).move(0, 0, -4.3))
    p.sheet(rect(4.2, 2.9, 0, -4.3), OX, t=0.14, bevel=0.06).move(0, -1.62, 0)
    window(p, 0, -3.5, 2.5, 1.2, WARM, MANILA, y=-1.62, sill=False)
    plank(p, 5.0, 3.8, 0.5, K, 0, -1.9, -1.45, 1, step=20)
    p.bulb(0, -4.6, 0.2, LI, -1.6, 5)
    return p


NEON_POWER = 20.0
PROPS = [
    ("cx_cog_a", tidy(cx_cog_a, 0.6), 0.75), ("cx_cog_b", tidy(cx_cog_b, 0.6), 0.8), ("cx_cog_af", tidy(cx_cog_af, 0.6), 0.5), ("cx_cog_bf", tidy(cx_cog_bf, 0.6), 0.5), ("cx_needle", tidy(cx_needle, 0.6), 0.8), ("cx_sewbar", tidy(cx_sewbar, 0.6), 0.6), ("cx_key", tidy(cx_key, 0.6), 1.0),
    ("cx_handwheel", tidy(cx_handwheel, 0.6), 0.8), ("cx_drive", tidy(cx_drive, 0.6), 0.8), ("cx_rod", tidy(cx_rod, 0.6), 0.7),
    ("cx_gear_l", tidy(cx_gear_l, 1.0), 0.6), ("cx_gear_m", tidy(cx_gear_m, 1.0), 0.7), ("cx_gear_s", tidy(cx_gear_s, 1.0), 0.7), ("cx_stand", tidy(cx_stand, 1.0), 0.6),
    ("cx_clock", tidy(cx_clock, 1.0), 0.9), ("cx_clock_lit", tidy(cx_clock_lit, 0.6), 1.0), ("cx_hand_h", tidy(cx_hand_h, 0.6), 0.8), ("cx_hand_m", tidy(cx_hand_m, 0.6), 0.8), ("cx_hand_s", tidy(cx_hand_s, 0.6), 0.6),
    ("cx_bell", tidy(cx_bell, 1.0), 0.8), ("cx_hammer", tidy(cx_hammer, 0.6), 0.7), ("cx_cuckoo", tidy(cx_cuckoo, 0.6), 0.9), ("cx_beak", tidy(cx_beak, 0.6), 0.7), ("cx_stick", tidy(cx_stick, 0.6), 0.7), ("cx_flap", tidy(cx_flap, 0.6), 0.7),
    ("cx_orni", tidy(cx_orni, 0.6), 1.0), ("cx_wing", tidy(cx_wing, 1.0), 0.8),
    ("cx_foreman", tidy(cx_foreman, 1.0), 0.8), ("cx_fhead", tidy(cx_fhead, 1.0), 0.95), ("cx_fjaw", tidy(cx_fjaw, 1.0), 0.9), ("cx_fbrow", tidy(cx_fbrow, 1.0), 0.8), ("cx_fhand", tidy(cx_fhand, 1.0), 0.6),
    ("cx_farm", tidy(cx_farm, 1.0), 0.75), ("cx_fgrip", tidy(cx_fgrip, 1.0), 0.75), ("cx_fpoint", tidy(cx_fpoint, 1.0), 0.75), ("cx_fcrank", tidy(cx_fcrank, 1.0), 0.6),
    ("cx_gate", tidy(cx_gate, 1.0), 0.75), ("cx_gate_front", tidy(cx_gate_front, 1.0), 0.6), ("cx_gate_lit", tidy(cx_gate_lit, 0.6), 1.0), ("cx_gate_late", tidy(cx_gate_late, 0.6), 1.0), ("cx_stamp", tidy(cx_stamp, 1.0), 0.6),
    ("cx_fans", tidy(cx_fans, 1.0), 0.8), ("cx_fan", tidy(cx_fan, 0.6), 1.0), ("cx_furnace", tidy(cx_furnace, 0.6), 0.8), ("cx_flame", tidy(cx_flame, 0.6), 1.0), ("cx_top", tidy(cx_top, 0.6), 1.0),
    ("cx_sink", tidy(cx_sink, 1.0), 0.7), ("cx_bellows", tidy(cx_bellows, 1.0), 0.7),
    ("cx_organ", tidy(cx_organ, 1.0), 0.6), ("cx_piston", tidy(cx_piston, 1.0), 0.6), ("cx_typist", tidy(cx_typist, 1.0), 0.65), ("cx_typebar_t", tidy(cx_typebar_t, 1.0), 0.7), ("cx_typebar_i", tidy(cx_typebar_i, 1.0), 0.7), ("cx_typebar_k", tidy(cx_typebar_k, 1.0), 0.7), ("cx_carriage", tidy(cx_carriage, 1.0), 0.55),
    ("cx_pframe", tidy(cx_pframe, 1.0), 0.5), ("cx_pendulum", tidy(cx_pendulum, 1.0), 0.5), ("cx_rail", tidy(cx_rail, 1.0), 0.6), ("cx_bulb", tidy(cx_bulb, 1.0), 0.7), ("cx_bulb_lit", tidy(cx_bulb_lit, 0.6), 1.0), ("cx_tester", tidy(cx_tester, 1.0), 0.55),
    ("cx_mast", tidy(cx_mast, 1.0), 0.5), ("cx_arc", tidy(cx_arc, 0.6), 1.0), ("cx_press", tidy(cx_press, 1.0), 0.55), ("cx_ram", tidy(cx_ram, 1.0), 0.7), ("cx_cabin", tidy(cx_cabin, 1.0), 0.7),
]
TWO_SIDED = ("cx_key", "cx_wing", "cx_top", "cx_typebar_t", "cx_typebar_i", "cx_typebar_k")
AIRBORNE = tuple(q[0] for q in PROPS if q[0] not in ("cx_clock", "cx_foreman", "cx_gate", "cx_gate_front", "cx_furnace", "cx_organ",
    "cx_typist", "cx_pframe", "cx_tester", "cx_mast", "cx_press"))
