"""Small things of the night shift that belong to nobody else: the eyes of the Crumples, and what lies about."""
from night import *

use_prints("night_bits")
SCALE = 0.25
GOLD, GOLD2, WAX, WAX2 = "#e9b83f", "#d29a28", "#c2281e", "#9c1c16"


def _eye(r, iris, seed, wire=False):
    """A ball in a rubber cup with a stub of paper glue behind it. Looks at -y, origin where it sits on the paper."""
    p = Round(seed)
    p.eye(0, 0, r, 0.0, iris=iris, n=26)
    p.tube(r * 1.2, 0.30 * r, RUBBER, 20, r2=r * 0.85, mat=PLASTIC, open_=True).turn(-90, "X")
    p.sheet(circle(r * 0.86, 18), RUBBER, t=0.02, mat=PLASTIC, bevel=0).turn(180, "Z").move(0, 0.30 * r, 0)
    return p


def _mark(name, h):
    """Ink and nothing else, for walls and for whoever stood in the way. Looks at -y."""
    p = Round(2)
    p.sheet([(-0.03, -0.03), (0.03, -0.03), (0.03, 0.03), (-0.03, 0.03)], WAX, t=0.01, mat=PLASTIC, bevel=0).move(0, 0.02, 0)      # the oven wants something to bake
    p.printed(name, 0, 0, h, y=0.0)
    return p


def gold():
    """A letter in a golden envelope that somebody has hidden: 1.05 m wide, front with stamp and address, back with a flap and a wax seal."""
    p = Round(9)
    w, h = 4.2, 2.75
    p.sheet([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], GOLD, t=0.20, mat=FOIL, bevel=0.07, edge_col="#f7e6b0").move(0, 0.10, 0)
    p.printed("gold_front", 0, 0, h * 0.965, y=-0.012, on=GOLD)
    q = Round(10)                                             # the back: three folds and the flap
    for x in (-1, 1):
        q.sheet([(x * w / 2 * 0.985, -h / 2 * 0.97), (x * w / 2 * 0.985, h / 2 * 0.97), (x * 0.18, 0.0)][::x], GOLD2, t=0.05, mat=FOIL, bevel=0.02, edge_col="#f7e6b0").move(0, -0.02, 0)
    q.sheet([(-w / 2 * 0.96, -h / 2 * 0.985), (w / 2 * 0.96, -h / 2 * 0.985), (0.14, 0.16), (-0.14, 0.16)], GOLD, t=0.05, mat=FOIL, bevel=0.02, edge_col="#f7e6b0").move(0, -0.06, 0)
    q.sheet([(0.22, -0.34), (w / 2 * 0.97, h / 2 * 0.985), (-w / 2 * 0.97, h / 2 * 0.985), (-0.22, -0.34)], "#f2c755", t=0.07, mat=FOIL, bevel=0.03, edge_col="#fff1c8").move(0, -0.11, 0)
    r = [0.47 + 0.045 * math.sin(i * 2.3) + 0.03 * math.sin(i * 5.1 + 1) for i in range(26)]
    q.sheet([(math.cos(math.tau * i / 26) * r[i], math.sin(math.tau * i / 26) * r[i] - 0.24) for i in range(26)], WAX, t=0.13, mat=PLASTIC, bevel=0.06, edge_col=WAX2).move(0, -0.20, 0)
    q.disc(0.30, 0.05, WAX2, 22, PLASTIC, cx=0, cz=-0.24).move(0, -0.235, 0)
    moon = [(math.cos(a) * 0.21, math.sin(a) * 0.21 - 0.24) for a in [math.radians(60 + 240 * i / 12) for i in range(13)]]
    moon += [(math.cos(a) * 0.165 + 0.085, math.sin(a) * 0.165 - 0.24) for a in [math.radians(292 - 224 * i / 10) for i in range(11)]]
    q.sheet(moon, WAX, t=0.05, mat=PLASTIC, bevel=0.015).move(0, -0.27, 0)
    q.turn(180, "Z").move(0, 0.20, 0)
    p.add(q)
    return p


PROPS = [
    ("cr_eye_a", lambda: _eye(1.0, "#d8201f", 3), 0.6),
    ("cr_eye_b", lambda: _eye(0.74, "#f3b21d", 4), 0.6),
    ("cr_eye_c", lambda: _eye(0.86, "#22b24c", 5), 0.6),
    ("gold", gold, 1.0),
    ("mk_rts", lambda: _mark("rts", 1.62), 0.2),
    ("mk_void", lambda: _mark("void", 1.9), 0.2),
]
