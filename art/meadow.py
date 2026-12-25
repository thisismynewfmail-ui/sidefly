"""World 1, Ruled Meadow: construction paper, notebook paper, kite string."""
import math
import random

from kit import *

G1, G2, G3, G4, G5 = "#a6d96a", "#7cc656", "#55ad62", "#3b9476", "#2f7f7a"
KRAFT_C, KRAFT_D = "#c08a58", "#9a6a40"
CORAL, PINK, SKY, WHITE, CREAM = "#ff7e66", "#f7a3b7", "#69b4e8", "#fbfaf5", "#f6ecd6"
YEL = "#ffd65c"


def leaf(p, x, y, z, s, deg, color):
    o = [(0, 0), (0.16, 0.22), (0.13, 0.5), (0, 0.72), (-0.13, 0.5), (-0.16, 0.22)]
    p.sheet([(a * s, b * s) for a, b in o], color, t=0.025).turn(deg, "Y").move(x, y, z)


def tree_round(seed=3, cols=(G4, G3, G2), h=2.1, r=1.55):
    p = Piece(seed)
    p.tube(0.17, h + 0.8, KRAFT_C, n=7, two_tone=0.16)
    p.stick((0, 0, h * 0.72), (0.62, -0.05, h + 0.35), 0.07, KRAFT_D)
    rng = random.Random(seed)
    p.sheet(scallop(r, 11, 0.24, rng=rng), cols[0], t=0.06).turn(2, "Y").move(0.10, 0.18, h + r * 0.86)
    p.sheet(scallop(r * 0.80, 10, 0.20, rng=rng), cols[1], t=0.06).turn(-5, "Y").move(-0.22, -0.14, h + r * 0.80)
    p.sheet(scallop(r * 0.55, 8, 0.17, rng=rng), cols[2], t=0.06).turn(8, "Y").move(0.20, -0.46, h + r * 1.02)
    for i in range(7):
        a = i * 2.4
        leaf(p, math.cos(a) * r * 0.62 - 0.1, -0.55 - 0.03 * i, h + r * 0.72 + math.sin(a) * r * 0.5, 0.42, a * 57 + 40, shade(cols[2], 1.35))
    return p


def tree_pine(seed=5, cols=(G5, G4, G3, G2), n=12):
    p = Piece(seed)
    p.tube(0.15, 1.2, KRAFT_D, n=6, two_tone=0.15)
    z = 0.7
    for i, c in enumerate(cols):
        r = 1.45 - 0.29 * i
        p.cone(r, 1.75 - 0.14 * i, c, n=n, two_tone=0.13, fringe=0.13).turn(i * 14, "Z").move(0, 0, z)
        z += 0.95 - 0.06 * i
    return p


def half_leaf(h, w, n=7, slit=0.16):
    pts = [(0, 0)]
    for i in range(n * 2 + 1):
        u = i / (n * 2)
        prof = math.sin(math.pi * min(1, u * 1.02) ** 0.72) * w + 0.03
        k = prof * (1 - slit) if i % 2 else prof
        pts.append((k, 0.35 + (h - 0.35) * u))
    pts.append((0, h + 0.12))
    return pts


def tree_poplar(seed=7, cols=(G4, G3, G2)):
    p = Piece(seed)
    p.tube(0.13, 1.4, KRAFT_C, n=6, two_tone=0.16)
    for k, (c, h, w, y, open_) in enumerate(((cols[0], 5.9, 1.15, 0.12, 14), (cols[1], 5.2, 0.92, -0.12, 30))):
        for side in (1, -1):
            o = half_leaf(h - 0.6, w)
            if side < 0:
                o = [(-a, b) for a, b in reversed(o)]
            p.sheet(o, shade(c, 1.12) if side < 0 else c, t=0.05).turn(-open_ * side, "Z").move(0, y, 0.7)
    return p


def bush(seed=9, cols=(G4, G3), dot=PINK):
    p = Piece(seed)
    rng = random.Random(seed)
    def half(r, b, d):
        o = scallop(r, b, d, rng=rng, sq=0.82)
        return [(x, max(z + r * 0.42, 0)) for x, z in o]
    p.sheet(half(1.05, 11, 0.2), cols[0], t=0.05).move(0.1, 0.12, 0)
    p.sheet(half(0.76, 9, 0.18), cols[1], t=0.05).move(-0.28, -0.16, 0)
    for i in range(5):
        p.sheet(circle(0.075, 8), dot, t=0.03).move(-0.75 + i * 0.36, -0.24, 0.32 + 0.24 * (i % 2) + 0.05 * i % 0.2)
    return p


def daisy(seed=2, petal=WHITE, mid=CORAL, h=0.95):
    p = Piece(seed)
    p.stick((0, 0, 0), (0.05, 0, h), 0.025, G3, n=5)
    leaf(p, 0.02, -0.02, 0.12, 0.62, 52, G2)
    leaf(p, 0.0, -0.02, 0.22, 0.5, -48, G3)
    p.sheet(scallop(0.26, 9, 0.17, per=4), petal, t=0.03).turn(-14, "X").move(0.05, -0.05, h)
    p.sheet(circle(0.11, 10), mid, t=0.05).turn(-14, "X").move(0.05, -0.11, h - 0.01)
    return p


def tulip(seed=2, c=CORAL, h=0.85):
    p = Piece(seed)
    p.stick((0, 0, 0), (-0.03, 0, h), 0.028, G3, n=5)
    leaf(p, 0, -0.03, 0.02, 0.85, 26, G2)
    leaf(p, 0, -0.02, 0.02, 0.7, -30, G3)
    o = smooth([(-0.2, 0.05), (0, -0.05), (0.2, 0.05), (0.22, 0.36), (0.1, 0.24), (0, 0.42), (-0.1, 0.24), (-0.22, 0.36)], 1)
    p.sheet(o, shade(c, 0.85), t=0.03).move(-0.03, 0.03, h - 0.02)
    p.sheet([(x * 0.7, z * 0.86) for x, z in o], c, t=0.03).move(-0.03, -0.05, h - 0.02)
    return p


def window(p, x, y, z, w, h, glass="#bfe3f5", frame=WHITE, curtain=None, sill=True, rz=0):
    q = Piece(1)
    q.sheet(rect(w + 0.22, h + 0.22, 0, -0.11), frame, t=0.05, holes=[rect(w, h)]).move(0, -0.05, 0)
    q.sheet(rect(w, h), glass, t=0.02)
    if curtain:
        for s in (-1, 1):
            o = [(0, 0), (w * 0.26, 0), (w * 0.20, h * 0.45), (w * 0.44, h), (0, h)]
            o = [(-w / 2 + a, b) for a, b in o]
            if s > 0:
                o = [(-a, b) for a, b in reversed(o)]
            q.sheet(o, curtain if s < 0 else shade(curtain, 0.93), t=0.03).move(0, -0.035, 0)
    else:
        q.sheet(rect(0.05, h), frame, t=0.03).move(0, -0.03, 0)
        q.sheet(rect(w, 0.05, 0, h * 0.5), frame, t=0.03).move(0, -0.03, 0)
    if sill:
        q.box(w + 0.4, 0.26, 0.07, frame).move(0, -0.12, -0.16)
    p.add(q, x, y, z, rz=rz)


def house():
    """Home. Everything starts at the top window."""
    p = Piece(4)
    w, d, h = 4.6, 4.4, 5.4
    p.box(w, d, h, WHITE, side="#f3e9d6", pattern=RULED)
    # gable ends
    for y in (-d / 2 - 0.01, d / 2 - 0.05):
        p.sheet([(-w / 2, 0), (w / 2, 0), (0, 2.0)], WHITE, t=0.06, pattern=RULED).move(0, y, h)
    p.roof(w, d, 2.0, CORAL, over=0.42, t=0.10).move(0, 0, h + 0.04)
    for i in range(5):       # paper shingles, front edge
        p.strip([(-2.9 + 0.52 * i, -0.52 + 0.45 * i), (-2.62 + 0.52 * i, -0.26 + 0.45 * i)], d + 0.95, shade(CORAL, 1.18 if i % 2 else 0.95), t=0.05).move(0, 0, h + 0.18)
        p.strip([(2.9 - 0.52 * i, -0.52 + 0.45 * i), (2.62 - 0.52 * i, -0.26 + 0.45 * i)], d + 0.95, shade(CORAL, 0.92 if i % 2 else 0.80), t=0.05).move(0, 0, h + 0.12)
    p.box(0.62, 0.62, 1.5, "#e9dfc9", top=KRAFT_D).move(-1.15, 0.6, h + 1.0)
    p.box(0.80, 0.80, 0.16, CORAL).move(-1.15, 0.6, h + 2.5)
    # front: door and windows
    p.sheet(smooth([(-0.5, 0), (0.5, 0), (0.5, 1.5), (0.3, 1.95), (-0.3, 1.95), (-0.5, 1.5)], 1), SKY, t=0.06).move(-1.0, -d / 2 - 0.06, 0)
    p.sheet(circle(0.05, 8), YEL, t=0.04).move(-0.65, -d / 2 - 0.10, 0.95)
    window(p, 1.05, -d / 2 - 0.03, 0.85, 1.15, 1.15)
    window(p, -1.0, -d / 2 - 0.03, 3.2, 1.1, 1.2)
    window(p, 1.05, -d / 2 - 0.03, 3.2, 1.1, 1.2)
    p.sheet(circle(0.34, 16), WHITE, t=0.04).move(0, -d / 2 - 0.06, h + 0.72)
    p.sheet(circle(0.24, 16), "#bfe3f5", t=0.03).move(0, -d / 2 - 0.09, h + 0.72)
    # side: the window with the yellow curtain
    window(p, w / 2 + 0.03, 0.0, 3.05, 1.7, 1.5, glass="#fff3c4", curtain=YEL, rz=90)
    q = Piece(8)
    q.box(1.9, 0.34, 0.30, KRAFT_C)
    for i in range(7):
        q.sheet(scallop(0.12, 5, 0.07, per=3), (CORAL, PINK, WHITE)[i % 3], t=0.03).move(-0.78 + i * 0.26, -0.1 + 0.08 * (i % 2), 0.42)
        leaf(q, -0.78 + i * 0.26, 0.02, 0.22, 0.3, (-1) ** i * 20, G2)
    p.add(q, w / 2 + 0.24, 0, 2.62, rz=90)
    window(p, w / 2 + 0.03, 0.0, 0.85, 1.3, 1.15, rz=90)
    p.turn(0)
    p.last = list(p.bm.verts)
    p.turn(-38, "Z")          # show the side with the window
    return p


def cottage(roof=SKY, wall=CREAM):
    p = Piece(6)
    w, d, h = 3.6, 3.0, 2.3
    p.box(w, d, h, wall, pattern=GRID)
    for y in (-d / 2 - 0.01,):
        p.sheet([(-w / 2, 0), (w / 2, 0), (0, 1.6)], wall, t=0.06, pattern=GRID).move(0, y, h)
    p.roof(w, d, 1.6, roof, over=0.38, t=0.09).move(0, 0, h + 0.03)
    p.box(0.45, 0.45, 1.1, WHITE, top=KRAFT_D).move(0.95, 0.4, h + 0.7)
    p.sheet(smooth([(-0.4, 0), (0.4, 0), (0.4, 1.2), (0.2, 1.55), (-0.2, 1.55), (-0.4, 1.2)], 1), CORAL, t=0.06).move(-0.75, -d / 2 - 0.05, 0)
    window(p, 0.8, -d / 2 - 0.03, 0.75, 1.0, 0.9)
    p.sheet(circle(0.24, 12), WHITE, t=0.04).move(0, -d / 2 - 0.06, h + 0.55)
    p.last = list(p.bm.verts)
    p.turn(-24, "Z")
    return p


def barn():
    p = Piece(7)
    w, d, h = 5.0, 4.0, 2.7
    p.box(w, d, h, CORAL, side=shade(CORAL, 0.82))
    g = [(-w / 2, 0), (w / 2, 0), (w / 2 * 0.72, 1.35), (0, 2.1), (-w / 2 * 0.72, 1.35)]
    p.sheet(g, CORAL, t=0.06).move(0, -d / 2 - 0.02, h)
    rp = [(-w / 2 - 0.4, -0.45), (-w / 2 * 0.72, 1.42), (0, 2.2), (w / 2 * 0.72, 1.42), (w / 2 + 0.4, -0.45)]
    p.strip(rp, d + 0.7, "#8a6a52", t=0.09).move(0, 0, h + 0.02)
    for s in (-1, 1):
        p.sheet([(0, 0), (1.05, 0), (1.05, 1.9), (0, 1.9)] if s > 0 else [(-1.05, 0), (0, 0), (0, 1.9), (-1.05, 1.9)], WHITE, t=0.05,
                holes=[[(s * 0.12, 0.12), (s * 0.90, 0.12), (s * 0.12, 0.9)][::s], [(s * 0.94, 0.3), (s * 0.94, 1.02), (s * 0.2, 1.02)][::s],
                       [(s * 0.12, 1.14), (s * 0.94, 1.14), (s * 0.94, 1.78), (s * 0.12, 1.78)][::s]]).move(0, -d / 2 - 0.07, 0)
    p.sheet(rect(0.95, 0.95), WHITE, t=0.05, holes=[rect(0.70, 0.70, 0, 0.125)]).move(0, -d / 2 - 0.08, h + 0.35)
    p.sheet(rect(0.70, 0.70, 0, 0.125), "#5b3b33", t=0.02).move(0, -d / 2 - 0.05, h + 0.35)
    p.last = list(p.bm.verts)
    p.turn(20, "Z")
    return p


def windmill():
    p = Piece(8)
    p.cone(1.75, 6.2, WHITE, n=8, r2=1.05, two_tone=0.10, pattern=RULED).turn(22.5, "Z")
    p.cone(1.95, 0.35, KRAFT_C, n=8, r2=1.8).turn(22.5, "Z")
    p.cone(1.35, 1.35, SKY, n=8, two_tone=0.14).turn(22.5, "Z").move(0, 0, 6.15)
    p.sheet(smooth([(-0.42, 0), (0.42, 0), (0.42, 1.2), (0.2, 1.6), (-0.2, 1.6), (-0.42, 1.2)], 1), CORAL, t=0.06).move(0, -1.66, 0.3)
    for z, y in ((2.7, -1.42), (4.2, -1.24)):
        window(p, 0, y, z, 0.5, 0.62, sill=False)
    p.stick((0, 0, 5.75), (0, -1.75, 5.85), 0.13, KRAFT_D, n=8)
    return p


def rotor():
    """Turns about the hub, facing the audience."""
    p = Piece(9)
    cols = (CORAL, WHITE, SKY, WHITE)
    for i in range(4):
        q = Piece(20 + i)
        q.stick((0, 0, 0.1), (0, 0, 3.3), 0.05, KRAFT_D, n=5)
        o = [(0.05, 0.7), (0.82, 0.85), (0.70, 3.25), (0.05, 3.25)]
        holes = []
        for k in range(4):
            z0, z1 = 0.95 + k * 0.58, 1.40 + k * 0.58
            holes.append([(0.15, z0), (0.66 - 0.02 * k, z0 + 0.03), (0.64 - 0.02 * k, z1), (0.15, z1)])
        q.sheet(o, cols[i], t=0.035, holes=holes).turn(-16, "Z")
        q.last = list(q.bm.verts)
        q.turn(90 * i, "Y")
        p.add(q)
    p.sheet(circle(0.30, 14), KRAFT_C, t=0.14).move(0, -0.12, 0)
    p.sheet(circle(0.15, 10), CORAL, t=0.08).move(0, -0.19, 0)
    return p


def fence():
    p = Piece(10)
    for z in (0.35, 0.72):
        p.sheet(rect(2.3, 0.11), WHITE, t=0.04).move(0, 0.02, z)
    for i in range(5):
        h = 1.0 + 0.05 * ((i * 7) % 3 - 1)
        p.sheet([(-0.10, 0), (0.10, 0), (0.10, h - 0.13), (0, h), (-0.10, h - 0.13)], WHITE, t=0.045).turn(((i * 5) % 3 - 1) * 1.5, "Y").move(-0.92 + i * 0.46, -0.04, 0)
    return p


def hay():
    p = Piece(11)
    pts = []
    for i in range(46):
        a = i * 0.42
        r = 0.05 + 0.0365 * i / 2.4
        pts.append((math.cos(a) * r, math.sin(a) * r))
    p.strip(pts, 1.25, "#e8c878", t=0.03, back="#cfa957").move(0, 0, 0.74)
    p.turn(24, "Z")
    return p


def sign():
    p = Piece(12)
    p.stick((0, 0, 0), (0.03, 0, 1.75), 0.06, KRAFT_D, n=6)
    p.sheet([(-0.78, 0), (0.62, 0), (0.95, 0.29), (0.62, 0.58), (-0.78, 0.58)], WHITE, t=0.06).turn(-2, "Y").move(0, -0.09, 1.12)
    return p


def cow():
    p = Piece(13)
    ink = "#3b3f52"
    for x, y in ((-0.72, 0.1), (0.62, 0.1), (-0.52, -0.1), (0.8, -0.1)):
        p.sheet(rect(0.20, 0.72), WHITE if y < 0 else "#e6e1d4", t=0.05).move(x, y, 0)
        p.sheet(rect(0.20, 0.13), ink, t=0.055).move(x, y - 0.004, 0)
    body = smooth([(-1.05, 0.6), (0.95, 0.55), (1.12, 0.95), (1.0, 1.52), (-0.9, 1.56), (-1.18, 1.2)], 2)
    p.sheet(body, WHITE, t=0.16).move(0, -0.06, 0)
    for o, x, z, s in ((scallop(0.32, 5, 0.12, rng=random.Random(2)), -0.5, 1.18, 1.0), (scallop(0.24, 5, 0.1, rng=random.Random(4)), 0.32, 0.98, 1.0), (scallop(0.18, 5, 0.08), 0.78, 1.32, 1.0)):
        p.sheet(o, ink, t=0.03).move(x, -0.09, z)
    p.sheet(smooth([(0.86, 1.16), (1.30, 1.0), (1.66, 1.02), (1.70, 1.30), (1.44, 1.72), (1.02, 1.78)], 2), WHITE, t=0.10).move(0, -0.2, 0)
    p.sheet(smooth([(1.36, 0.98), (1.70, 0.98), (1.76, 1.22), (1.50, 1.30), (1.34, 1.18)], 2), PINK, t=0.05).move(0, -0.25, 0)
    p.sheet(circle(0.035, 8), ink, t=0.03).move(1.36, -0.24, 1.46)
    p.sheet(circle(0.03, 6), ink, t=0.03).move(1.60, -0.28, 1.12)
    for s, x in ((-1, 1.02), (1, 1.30)):
        p.sheet(smooth([(0, 0), (0.08 * s, 0.05), (0.13 * s, 0.24), (0.02 * s, 0.14)], 1), CREAM, t=0.04).move(x, -0.18, 1.70)
    p.sheet(smooth([(1.02, 1.62), (0.72, 1.70), (0.80, 1.50)], 1), ink, t=0.04).move(0, -0.24, 0)
    p.strip([(-1.12, 1.36), (-1.34, 1.1), (-1.32, 0.78)], 0.05, WHITE, t=0.04)
    p.sheet(scallop(0.10, 5, 0.05), ink, t=0.04).move(-1.32, 0, 0.72)
    return p


def sheep():
    p = Piece(14)
    ink = "#3b3f52"
    for x, y in ((-0.38, 0.08), (0.34, 0.08), (-0.24, -0.06), (0.46, -0.06)):
        p.sheet(rect(0.11, 0.5), ink, t=0.05).move(x, y, 0)
    p.sheet(scallop(0.62, 10, 0.17, sq=0.70), "#ece7da", t=0.08).move(0, 0.05, 0.80)
    p.sheet(scallop(0.50, 9, 0.15, sq=0.66), WHITE, t=0.08).move(-0.05, -0.1, 0.82)
    p.sheet(smooth([(0.42, 0.78), (0.70, 0.62), (0.90, 0.70), (0.86, 1.02), (0.62, 1.16), (0.44, 1.06)], 2), ink, t=0.08).move(0, -0.2, 0)
    p.sheet(circle(0.035, 8), WHITE, t=0.03).move(0.72, -0.22, 0.94)
    p.sheet(scallop(0.17, 5, 0.07), WHITE, t=0.05).move(0.56, -0.24, 1.14)
    return p


def scarecrow():
    p = Piece(15)
    p.stick((0, 0, 0), (0, 0, 2.6), 0.07, KRAFT_D)
    p.stick((-1.15, 0, 1.92), (1.15, 0, 1.98), 0.06, KRAFT_D)
    p.sheet([(-1.05, 1.62), (-0.42, 1.72), (-0.48, 0.92), (0.48, 0.90), (0.42, 1.72), (1.05, 1.66), (1.08, 2.12), (0.3, 2.16), (-0.3, 2.16), (-1.08, 2.08)], SKY, t=0.07).move(0, -0.12, 0)
    p.sheet(rect(0.30, 0.30), CORAL, t=0.03).turn(8, "Y").move(-0.14, -0.15, 1.18)
    p.sheet(rect(0.24, 0.24), YEL, t=0.03).turn(-10, "Y").move(0.2, -0.15, 1.52)
    for s in (-1, 1):
        for i in range(3):
            p.stick((s * 1.04, -0.1, 1.86 + 0.06 * i), (s * (1.34 + 0.04 * i), -0.1, 1.76 + 0.14 * i), 0.02, "#e8c878", n=4)
    p.sheet(circle(0.40, 20), CREAM, t=0.09).move(0, -0.13, 2.52)
    for x in (-0.14, 0.14):
        p.sheet(circle(0.045, 8), "#3b3f52", t=0.03).move(x, -0.17, 2.60)
    p.sheet(smooth([(-0.18, 0.06), (0, -0.05), (0.18, 0.06), (0, -0.01)], 1), "#3b3f52", t=0.03).move(0, -0.17, 2.40)
    p.sheet([(-0.05, 0), (0.05, 0), (0, 0.11)], CORAL, t=0.04).move(0, -0.18, 2.48)
    return p


def hat():
    p = Piece(16)
    p.sheet(smooth([(-0.78, 0), (0.78, 0), (0.62, 0.13), (-0.62, 0.13)], 1), "#b07a45", t=0.30).move(0, -0.15, 0)
    p.sheet(smooth([(-0.40, 0.08), (0.40, 0.08), (0.30, 0.62), (0.06, 0.74), (-0.26, 0.66)], 1), "#c08a58", t=0.26).move(0, -0.13, 0)
    p.sheet([(-0.40, 0.10), (0.40, 0.10), (0.38, 0.24), (-0.38, 0.24)], CORAL, t=0.28).move(0, -0.15, 0)
    return p


def balloon(cols=(CORAL, WHITE)):
    p = Piece(17)
    p.ball(2.4, cols[0], n=16, rings=10, two_tone=0.0, squash=1.12)
    for f in list(p.bm.faces):
        c = f.calc_center_median()
        i = int((math.atan2(c.y, c.x) + math.pi) / math.tau * 16)
        p._paint((f,), cols[i % 2] if abs(c.z) < 2.45 else cols[0])
    for v in p.last:
        if v.co.z < 0:
            k = 1 - 0.32 * (-v.co.z / 2.7) ** 1.5
            v.co.x *= k
            v.co.y *= k
            v.co.z *= 1.18
    p.move(0, 0, 4.9)
    for x, y in ((-0.5, -0.4), (0.5, -0.4), (0.5, 0.4), (-0.5, 0.4)):
        p.stick((x * 0.9, y * 0.9, 0.78), (x * 1.7, y * 1.7, 2.35), 0.018, KRAFT_D, n=4)
    p.box(1.05, 0.9, 0.8, KRAFT_C, pattern=CORRUGATED).move(0, 0, 0)
    p.box(1.15, 1.0, 0.10, KRAFT_D).move(0, 0, 0.76)
    return p


def cloud(seed=1, w=4.6, cols=(WHITE, "#eef4fa", "#d9e8f4")):
    p = Piece(seed)
    rng = random.Random(seed)
    def puff(w, h, n):
        pts = []
        xs = [-w / 2 + w * (i + 0.5) / n for i in range(n)]
        for i, x in enumerate(xs):
            u = (i + 0.5) / n
            r = (w / n) * rng.uniform(0.58, 0.78)
            top = h * math.sin(math.pi * u) ** 0.65 * rng.uniform(0.82, 1.08)
            for k in range(7):
                a = math.pi * (1 - k / 6)
                pts.append((x + math.cos(a) * r, max(top - r * 0.6, 0) + math.sin(a) * r))
        base = [(w / 2 + 0.25, 0.12), (w / 2 + 0.05, -0.08), (-w / 2 - 0.05, -0.08), (-w / 2 - 0.25, 0.12)]
        return pts + base
    def tidy(pts):
        out = [pts[0]]
        for q in pts[1:]:
            if q[0] > out[-1][0] - 0.02 or q[1] < 0.2:
                out.append(q)
        return out
    p.sheet(tidy(puff(w, 1.55, 6)), cols[2], t=0.06).move(0.35, 0.30, 0.10)
    p.sheet(tidy(puff(w * 0.82, 1.25, 5)), cols[1], t=0.06).move(-0.35, 0.0, 0.0)
    p.sheet(tidy(puff(w * 0.55, 0.85, 4)), cols[0], t=0.06).move(0.25, -0.30, -0.08)
    return p


def bird(c=WHITE):
    """Origami bird. Wings reach towards and away from the audience; the shader flaps them."""
    p = Piece(18)
    p.sheet([(-0.95, 0.22), (-0.25, -0.05), (0.35, -0.02), (0.95, 0.30), (0.62, 0.27), (0.22, 0.25), (-0.3, 0.16)], c, t=0.04)
    before = p._begin()
    for s in (-1, 1):
        a = p.bm.verts.new((-0.30, 0.02 * s, 0.14))
        b = p.bm.verts.new((0.34, 0.02 * s, 0.18))
        c1 = p.bm.verts.new((-0.10, 1.15 * s, 0.40))
        m1 = p.bm.verts.new((0.10, 0.55 * s, 0.30))
        f1 = p.bm.faces.new((a, m1, c1) if s < 0 else (a, c1, m1))
        f2 = p.bm.faces.new((a, b, m1) if s < 0 else (a, m1, b))
        f3 = p.bm.faces.new((b, c1, m1) if s < 0 else (b, m1, c1))
        for f in (f1, f2, f3):
            f.normal_update()
        p._paint((f1,), shade(c, 0.93))
        p._paint((f2,), c)
        p._paint((f3,), shade(c, 0.86))
    p._end(before)
    return p


def ufo():
    p = Piece(19)
    p.cone(2.1, 0.55, "#c9d3e6", n=16, r2=1.0, two_tone=0.08).move(0, 0, 0.45)
    p.cone(2.1, 0.45, "#a9b6d2", n=16, r2=0.8, two_tone=0.08).size(1, 1, -1).move(0, 0, 0.45)
    p.bm.normal_update()
    p.ball(0.92, "#bfe9f2", n=14, rings=8).move(0, 0, 0.95)
    for i in range(8):
        a = math.tau * i / 8
        p.ball(0.12, (CORAL, YEL, "#7ee0c8")[i % 3], n=8, rings=5).move(math.cos(a) * 1.72, math.sin(a) * 1.72, 0.52)
    p.stick((0, 0, 1.8), (0, 0, 2.2), 0.03, "#8794b5")
    p.ball(0.10, CORAL, n=8, rings=5).move(0, 0, 2.25)
    return p


def airmail_edge(p, pts, w, n, y, t=0.05):
    """The border every airmail envelope has, laid along a line in XZ."""
    a, b = Vector(pts[0]), Vector(pts[1])
    d = (b - a) / n
    u = d.normalized()
    nrm = Vector((-u.y, u.x)) * w
    cols = ("#e8392e", WHITE, "#1f5fbf", WHITE)
    for i in range(n):
        s = a + d * i
        q = [s, s + d, s + d + nrm + u * w * 0.5, s + nrm + u * w * 0.5]
        p.sheet([(v.x, v.y) for v in q], cols[i % 4], t=t).move(0, y, 0)


def gate():
    """The Post Gate: two rolls of stamps, a banner, and an envelope big enough to fly under."""
    p = Piece(21)
    for s in (-1, 1):
        x = 7.2 * s
        p.box(1.5, 1.5, 9.4, WHITE, pattern=PLAIN).move(x, 0, 0)
        p.box(2.1, 2.1, 0.7, KRAFT_C).move(x, 0, 0)
        p.box(1.9, 1.9, 0.45, KRAFT_C).move(x, 0, 9.3)
        airmail_edge(p, ((x - 0.75, 0.8), (x - 0.75, 9.2)), -0.36, 14, -0.80)
        airmail_edge(p, ((x + 0.39, 0.8), (x + 0.39, 9.2)), -0.36, 14, -0.80)
        p.stick((x, 0, 9.7), (x, 0, 12.6), 0.07, KRAFT_D)
        p.sheet([(0, 0), (1.9 * s, 0.5), (0, 1.05)] if s > 0 else [(0, 1.05), (-1.9, 0.5), (0, 0)], CORAL if s > 0 else SKY, t=0.05).move(x, 0, 11.4)
    p.sheet([(-7.2, 9.0), (-6.4, 7.6), (6.4, 7.6), (7.2, 9.0), (7.2, 9.6), (-7.2, 9.6)], SKY, t=0.12).move(0, -0.5, 0)
    p.text("RULED MEADOW", 1.15, WHITE, t=0.08, z=8.08).move(0, -0.60, 0)
    # the envelope
    p.sheet(rect(6.6, 4.2), WHITE, t=0.20).move(0, -0.2, 9.4)
    airmail_edge(p, ((-3.3, 9.4), (3.3, 9.4)), 0.34, 18, -0.28)
    airmail_edge(p, ((3.3, 13.6), (-3.3, 13.6)), 0.34, 18, -0.28)
    p.sheet([(-3.3, 0), (3.3, 0), (0.25, -2.35), (-0.25, -2.35)][::-1], "#f1ecdf", t=0.06).move(0, -0.42, 13.3)
    p.sheet(scallop(0.62, 9, 0.12, per=4), "#c8322a", t=0.12).move(0, -0.55, 11.15)
    p.sheet(circle(0.42, 18), "#e8564a", t=0.06).move(0, -0.60, 11.15)
    return p


PROPS = [
    ("tree_round", lambda: tree_round(), 1.0), ("tree_round_b", lambda: tree_round(11, (G5, G4, G3), 1.7, 1.75), 0.9),
    ("tree_pine", tree_pine, 1.0), ("tree_poplar", tree_poplar, 1.0), ("bush", bush, 0.7),
    ("daisy", daisy, 0.45), ("tulip", tulip, 0.45), ("poppy", lambda: daisy(3, CORAL, "#3b3f52", 0.8), 0.4),
    ("house", house, 1.9), ("cottage", cottage, 1.1), ("barn", barn, 1.2), ("windmill", windmill, 1.2), ("rotor", rotor, 0.9),
    ("fence", fence, 0.6), ("hay", hay, 0.6), ("sign", sign, 0.6), ("cow", cow, 0.8), ("sheep", sheep, 0.6),
    ("scarecrow", scarecrow, 0.8), ("hat", hat, 0.4), ("balloon", balloon, 1.1),
    ("cloud_a", lambda: cloud(1), 0.9), ("cloud_b", lambda: cloud(5, 6.4), 0.9), ("cloud_c", lambda: cloud(8, 3.2), 0.7),
    ("bird", bird, 0.4), ("ufo", ufo, 0.7), ("gate", gate, 1.8),
]
