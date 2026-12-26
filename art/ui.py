"""The interface, cut from the same scraps as the city, photographed slightly from below so the flutes show.

    blender -b --factory-startup -P art/ui.py -- [samples] [names...]      -> art/out/ui/<name>.png at twice the size
    python3 tools/pack_ui.py                                               -> game/assets/ui/*.webp

One unit is 40 pixels on a 1920 wide screen.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import beauty
from parts import *
from title import SHRIK, Field, medal, walk

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
samples = int(args[0]) if args else 48
only = args[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(HERE, "out", "ui")
os.makedirs(out, exist_ok=True)
beauty.tiles()
PPU = 40.0
TILT = 27.0
K = "#c49c56"
NAVY = "#222a58"
WHITEBOARD = "#f4f1ea"

LIST = {}


def part(name, w, h, tilt=TILT, pad=0.35, power=5.0, res=2.0):
    """Picture size in units, front plane only; the origin is the lower left corner of the front."""
    def deco(fn):
        LIST[name] = (fn, w, h, tilt, pad, power, res)
        return fn
    return deco


# --- boards --------------------------------------------------------------------------------------------------------------------------
def slab_card(p, w, h, color, t=1.35, r=0.5, layers=2, mat=CARD, bevel=0.10):
    p.sheet(rrect(w, h, r, w / 2, 0, 6), color, t=t, mat=mat, layers=layers, bevel=bevel)


@part("board", 16, 10.4)
def board():
    p = Piece(1)
    slab_card(p, 16, 10.4, K, r=0.35)
    for x in (0.85, 15.15):
        for z in (0.85, 9.55):
            p.bolt(x, z, 0.27, 0.0)
    return p


@part("card", 12, 8)
def card():
    p = Piece(2)
    slab_card(p, 12, 8, NAVY, t=0.9, layers=1, r=0.45)
    p.band(rrect(11.1, 7.1, 0.35, 6, 0.45, 5), 0.075, "#dfe6ff", y=-0.03)
    return p


@part("paper", 10, 8, tilt=16)
def paper():
    p = Piece(3)
    p.sheet(rect(10, 8, 5, 0), "#f6f0e0", t=0.16, mat=PAPER, bevel=0.03)
    return p


@part("receipt_end", 10, 1.6, tilt=12)
def receipt_end():
    """The lower end of a receipt, torn off by its zigzag."""
    p = Piece(4)
    n = 20
    zig = []
    for i in range(n + 1):
        zig.append((i * 10 / n, 0.42))
        if i < n:
            zig.append(((i + 0.5) * 10 / n, 0.0))
    p.sheet(zig + [(10, 1.6), (0, 1.6)], "#f6f0e0", t=0.10, mat=PAPER, bevel=0.0)
    return p


@part("btn_base", 8, 3.4, tilt=34)
def btn_base():
    p = Piece(5)
    p.sheet(rrect(8, 3.4, 0.75, 4, 0, 7), K, t=1.5, layers=2, bevel=0.10)
    return p


@part("btn_face", 8, 3.4, tilt=14)
def btn_face():
    p = Piece(6)
    p.sheet(rrect(8, 3.4, 0.75, 4, 0, 7), WHITEBOARD, t=0.5, mat=CARD, bevel=0.16, side_mat=PAPER, edge_col="#d9d2c4")
    return p


@part("round_base", 2.6, 2.6, tilt=34)
def round_base():
    p = Piece(7)
    p.sheet(circle(1.3, 40, 1.3, 1.3), K, t=1.0, layers=2, bevel=0.08)
    return p


@part("round_face", 2.6, 2.6, tilt=14)
def round_face():
    p = Piece(8)
    p.sheet(circle(1.3, 48, 1.3, 1.3), WHITEBOARD, t=0.4, mat=CARD, bevel=0.13, side_mat=PAPER, edge_col="#d9d2c4")
    return p


def perforated(w, h, r, step):
    """A stamp: half circles bitten out of every side."""
    pts = []
    def side(a, b, n):
        for i in range(n):
            c = a.lerp(b, (i + 0.5) / n)
            d = (b - a).normalized()
            inn = Vector((-d.y, d.x))
            pts.append(tuple(a.lerp(b, i / n)))
            for k in range(7):
                t = math.pi * k / 6
                pts.append(tuple(c - d * math.cos(t) * r + inn * math.sin(t) * r))
    A, B, C, D = Vector((0, 0)), Vector((w, 0)), Vector((w, h)), Vector((0, h))
    nx, ny = round(w / step), round(h / step)
    side(A, B, nx); side(B, C, ny); side(C, D, nx); side(D, A, ny)
    return pts


@part("stamp", 6.6, 7.8, tilt=16)
def stamp():
    p = Piece(9)
    p.sheet(perforated(6.6, 7.8, 0.165, 0.60), "#fbf7ec", t=0.14, mat=PAPER, bevel=0.0)
    return p


@part("tag", 4.6, 1.5, tilt=16)
def tag():
    p = Piece(10)
    o = [(0.75, 0), (4.45, 0), (4.6, 0.15), (4.6, 1.35), (4.45, 1.5), (0.75, 1.5), (0.0, 0.95), (0.0, 0.55)]
    p.sheet(o, WHITEBOARD, t=0.16, mat=PAPER, holes=[circle(0.17, 14, 0.62, 0.75)], bevel=0.035)
    p.sheet(circle(0.29, 20, 0.62, 0.75), BRASS, t=0.06, mat=TIN, holes=[circle(0.17, 14, 0.62, 0.75)], bevel=0.02).move(0, -0.06, 0)
    return p


@part("tile", 2.4, 2.4, tilt=30)
def tile():
    """Wooden letter tile, for keys."""
    p = Piece(11)
    p.sheet(rrect(2.4, 2.4, 0.34, 1.2, 0, 6), "#e2b878", t=0.85, mat=WOOD, bevel=0.13)
    return p


@part("bulb_on", 1.0, 1.0, tilt=0, pad=0.0, power=2.2)
def bulb_on():
    p = Piece(12)
    p.sheet(circle(0.44, 26, 0.5, 0.5), BRASS, t=0.2, mat=TIN, bevel=0.07)
    p.ball(0.31, AMBER, 26, 14, NEON).move(0.5, -0.1, 0.5)
    return p


@part("bulb_off", 1.0, 1.0, tilt=0, pad=0.0)
def bulb_off():
    p = Piece(13)
    p.sheet(circle(0.44, 26, 0.5, 0.5), BRASS, t=0.2, mat=TIN, bevel=0.07)
    p.ball(0.31, "#40364e", 26, 14, PLASTIC).move(0.5, -0.1, 0.5)
    return p


@part("ribbon", 13.5, 3.4, tilt=18, res=2.0)
def ribbon():
    p = Piece(14)
    for s in (0, 1):                                                   # tails
        q = [(0.0, 0.0), (2.9, 0.0), (2.9, 2.3), (0.0, 2.3), (0.75, 1.15)]
        q = q if s == 0 else [(13.5 - x, z) for x, z in q][::-1]
        p.sheet(q, "#a3211b", t=0.18, mat=KNIT, bevel=0.03).move(0, 0.35, 0)
    p.sheet(rect(10.3, 2.5, 6.75, 0.65), RED_FELT, t=0.25, mat=KNIT, bevel=0.05)
    p.stitch(rect(9.8, 2.05, 6.75, 0.88), -0.03, "#ffd98a", 0.34, 0.26, 0.07)
    p.text("NEW BEST!", 1.9, "#ffd35a", t=0.3, font=SHRIK, x=6.75, y=-0.18, z=1.22, res=4, mat=PLASTIC, edge_col="#a86410")
    return p


RED_FELT = "#e0382d"


@part("chain", 0.9, 4.14, tilt=0, pad=0.0)
def chain():
    p = Piece(15)
    p.chain((0.45, 0, -0.69 * 3), (0.45, 0, 0.69 * 9), 0.30, "#aeb4c0")
    return p


@part("stick", 0.8, 6, tilt=0, pad=0.0)
def stick():
    p = Piece(16)
    p.box(0.62, 0.2, 12, "#e0b477", mat=WOOD).move(0.4, 0, -3)
    return p


@part("tape", 4.2, 1.2, tilt=8)
def tape():
    p = Piece(17)
    p.tape((0.1, 0.6), (4.1, 0.6), 1.15, "#e8d49c", y=0.0)
    return p


@part("plate", 11, 2.6, tilt=24)
def plate():
    """A dark board for small lines of text."""
    p = Piece(18)
    p.sheet(rrect(11, 2.6, 0.5, 5.5, 0, 6), "#1d2348", t=0.6, mat=CARD, layers=1, bevel=0.10)
    return p


@part("rail", 14, 1.1, tilt=16)
def rail():
    """Slot for a glowing tube."""
    p = Piece(19)
    p.sheet(rrect(14, 1.1, 0.5, 7, 0, 7), K, t=0.4, mat=CARD, layers=1, bevel=0.10, holes=[rrect(13.3, 0.42, 0.2, 7, 0.34, 5)])
    p.sheet(rrect(13.4, 0.5, 0.2, 7, 0.30, 5), "#171431", t=0, mat=PLASTIC).move(0, 0.3, 0)
    return p


# --- hands for showing how --------------------------------------------------------------------------------------------------------------------
def _hand(p, grab):
    skin = "#e9b98a"
    if grab:
        o = [(1.3, -0.4), (3.2, -0.4), (3.6, 1.0), (3.75, 2.3), (3.3, 3.2), (2.8, 3.35), (2.55, 3.75), (1.95, 3.85), (1.55, 3.6), (1.0, 3.95), (0.35, 3.75), (0.05, 3.3), (0.35, 2.9), (0.95, 2.95), (0.45, 2.5), (0.35, 1.9), (0.8, 0.9)]
    else:
        o = [(1.2, -0.4), (3.1, -0.4), (3.5, 1.0), (3.7, 2.6), (3.6, 3.7), (3.15, 3.85), (2.95, 3.2), (2.95, 4.5), (2.5, 4.85), (2.15, 4.4), (2.1, 3.3), (1.95, 5.0), (1.5, 5.35), (1.1, 4.9), (1.15, 3.1), (0.75, 4.2), (0.3, 4.3), (0.1, 3.8), (0.4, 2.4), (0.55, 1.2)]
    m = p.mark()
    p.sheet(smooth(o, 2), skin, t=0.45, mat=CARD, layers=1, bevel=0.10)
    if grab:
        for a, b in (((1.2, 3.35), (1.45, 2.75)), ((2.0, 3.35), (2.1, 2.7)), ((2.75, 3.0), (2.75, 2.4))):
            p.wire([(a[0], -0.02, a[1]), ((a[0] + b[0]) / 2 + 0.06, -0.05, (a[1] + b[1]) / 2), (b[0], -0.02, b[1])], 0.045, "#7a4a2c", KNIT, k=5)
    p.group(m)
    p.sheet(rrect(2.5, 1.15, 0.2, 2.2, -1.1, 4), "#2f57b5", t=0.7, mat=DENIM, bevel=0.10).move(0, -0.12, 0)
    p.stitch(rrect(2.2, 0.85, 0.15, 2.2, -0.95, 3), -0.15, "#dfe9ff", 0.2, 0.15, 0.05)
    return p


@part("hand_open", 4.0, 5.4, tilt=16, pad=1.2)
def hand_open():
    return _hand(Piece(20), False)


@part("hand_grab", 4.0, 5.4, tilt=16, pad=1.2)
def hand_grab():
    return _hand(Piece(21), True)


# --- signs without words: white card, coloured by the screen --------------------------------------------------------------------------------------
GLYPHS = {}


def glyph(name):
    def deco(fn):
        GLYPHS[name] = fn
        return fn
    return deco


def _g(p, pts, holes=(), t=0.22):
    p.sheet(pts, WHITEBOARD, t=t, mat=PAPER, holes=holes, bevel=0.05, edge_col="#cfc7b8")


def _bar(p, a, b, w):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized() * w / 2
    n = Vector((-d.y, d.x))
    q = [a - d * 0 - n, b - n] + [tuple(b + n * math.sin(t) + d * math.cos(t)) for t in [-math.pi / 2 + math.pi * i / 6 for i in range(1, 6)]] + [b + n, a + n] + [tuple(a + n * math.sin(t) + d * math.cos(t)) for t in [math.pi / 2 + math.pi * i / 6 for i in range(1, 6)]]
    _g(p, [tuple(v) for v in q])


@glyph("play")
def _(p): _g(p, smooth([(-0.62, -0.85), (0.95, 0.0), (-0.62, 0.85)], 1) if False else [(-0.6, -0.85), (-0.45, -0.92), (0.9, -0.1), (0.95, 0), (0.9, 0.1), (-0.45, 0.92), (-0.6, 0.85)])
@glyph("pause")
def _(p):
    for x in (-0.42, 0.42): _g(p, rrect(0.5, 1.7, 0.14, x, -0.85))
@glyph("close")
def _(p): _g(p, [(-0.9, -0.6), (-0.6, -0.9), (0, -0.32), (0.6, -0.9), (0.9, -0.6), (0.32, 0), (0.9, 0.6), (0.6, 0.9), (0, 0.32), (-0.6, 0.9), (-0.9, 0.6), (-0.32, 0)])
@glyph("back")
def _(p): _g(p, [(-0.95, 0), (-0.05, -0.85), (-0.05, -0.34), (0.95, -0.34), (0.95, 0.34), (-0.05, 0.34), (-0.05, 0.85)])
@glyph("next")
def _(p): _g(p, [(0.95, 0), (0.05, 0.85), (0.05, 0.34), (-0.95, 0.34), (-0.95, -0.34), (0.05, -0.34), (0.05, -0.85)])
@glyph("check")
def _(p): _g(p, [(-0.95, 0.02), (-0.62, 0.36), (-0.25, -0.05), (0.66, 0.86), (0.98, 0.54), (-0.25, -0.74)])
@glyph("gear")
def _(p): _g(p, cog(0.95, 8, 0.24), [circle(0.34, 20)])
@glyph("book")
def _(p):
    _g(p, [(-0.98, -0.62), (-0.08, -0.78), (-0.08, 0.62), (-0.98, 0.78)])
    _g(p, [(0.08, -0.78), (0.98, -0.62), (0.98, 0.78), (0.08, 0.62)])
@glyph("sound")
def _(p):
    _g(p, [(-0.95, -0.34), (-0.52, -0.34), (0.02, -0.84), (0.02, 0.84), (-0.52, 0.34), (-0.95, 0.34)])
    for r in (0.42, 0.86):
        a = [(0.14 + math.cos(t) * r, math.sin(t) * r) for t in [math.radians(-52 + 104 * i / 10) for i in range(11)]]
        b = [(0.14 + math.cos(t) * (r - 0.19), math.sin(t) * (r - 0.19)) for t in [math.radians(52 - 104 * i / 10) for i in range(11)]]
        _g(p, a + b)
@glyph("music")
def _(p):
    _g(p, circle(0.36, 20, -0.52, -0.62, sq=0.8))
    _g(p, circle(0.36, 20, 0.60, -0.46, sq=0.8))
    _g(p, [(-0.32, -0.6), (-0.16, -0.6), (-0.16, 0.40), (0.80, 0.58), (0.80, -0.44), (0.96, -0.44), (0.96, 0.96), (-0.32, 0.72)])
@glyph("map")
def _(p):
    for i, (a, b) in enumerate(((-0.98, 0.16), (-0.31, -0.10), (0.36, 0.16))):
        c = -0.10 if i % 2 == 0 else 0.16
        _g(p, [(a, -0.72 + b), (a + 0.60, -0.72 + c), (a + 0.60, 0.72 + c), (a, 0.72 + b)])
@glyph("wrench")
def _(p):
    _g(p, [(-0.92, -0.62), (-0.62, -0.92), (0.20, -0.08), (0.42, -0.10), (0.78, 0.12), (0.92, 0.50), (0.84, 0.72), (0.52, 0.42), (0.28, 0.50), (0.24, 0.72), (0.56, 1.0), (0.30, 1.02), (-0.04, 0.80), (-0.16, 0.44), (-0.10, 0.20)])
@glyph("lock")
def _(p):
    _g(p, rrect(1.5, 1.05, 0.16, 0, -0.88), [circle(0.17, 14, 0, -0.34)])
    _g(p, [(math.cos(t) * 0.56, 0.22 + math.sin(t) * 0.62) for t in [math.pi * i / 14 for i in range(15)]] + [(-0.56, 0.12), (-0.34, 0.12)] + [(-math.cos(t) * 0.34, 0.22 + math.sin(t) * 0.40) for t in [math.pi * i / 14 for i in range(15)]] + [(0.34, 0.12), (0.56, 0.12)])
@glyph("restart")
def _(p):
    a = [(math.cos(t) * 0.88, math.sin(t) * 0.88) for t in [math.radians(60 + 285 * i / 26) for i in range(27)]]
    b = [(math.cos(t) * 0.52, math.sin(t) * 0.52) for t in [math.radians(345 - 285 * i / 26) for i in range(27)]]
    _g(p, a + b)
    _g(p, [(0.10, 0.42), (0.96, 0.40), (0.52, 1.10)])
@glyph("full")
def _(p):
    for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        q = [(0.88 * a, 0.88 * b), (0.24 * a, 0.88 * b), (0.24 * a, 0.58 * b), (0.58 * a, 0.58 * b), (0.58 * a, 0.24 * b), (0.88 * a, 0.24 * b)]
        _g(p, q if a * b > 0 else q[::-1])
@glyph("quit")
def _(p):                                                              # a door, and somebody on the way out
    _g(p, [(-0.98, -0.94), (0.16, -0.94), (0.16, -0.46), (-0.14, -0.46), (-0.14, -0.64), (-0.68, -0.64), (-0.68, 0.64), (-0.14, 0.64), (-0.14, 0.46), (0.16, 0.46), (0.16, 0.94), (-0.98, 0.94)])
    _g(p, [(-0.40, -0.17), (0.34, -0.17), (0.34, -0.52), (1.02, 0.0), (0.34, 0.52), (0.34, 0.17), (-0.40, 0.17)])
@glyph("star")
def _(p): _g(p, star(1.0, 0.44))
@glyph("letter")
def _(p):
    _g(p, [(-0.98, -0.66), (0.98, -0.66), (0.98, 0.46), (0, -0.16), (-0.98, 0.46)])
    _g(p, [(-0.94, 0.66), (0.0, 0.06), (0.94, 0.66)][::-1])
@glyph("shake")
def _(p):
    for z in (-0.5, 0.0, 0.5):
        q = [(-0.95 + 1.9 * i / 18, z + 0.18 * math.sin(math.tau * i / 9)) for i in range(19)]
        _g(p, [(x, y - 0.12) for x, y in q] + [(x, y + 0.12) for x, y in q[::-1]])
@glyph("eye")
def _(p): _g(p, smooth([(-1.0, 0), (0, -0.72), (1.0, 0), (0, 0.72)], 3), [circle(0.36, 22)]); _g(p, circle(0.20, 16))
@glyph("hangar")
def _(p): _g(p, [(-0.98, -0.42), (0.98, 0.86), (0.30, -0.80), (0.02, -0.30), (0.60, 0.42), (-0.22, -0.22)])
@glyph("down")
def _(p): _g(p, [(0, -0.72), (0.92, 0.18), (0.58, 0.52), (0, -0.05), (-0.58, 0.52), (-0.92, 0.18)])
@glyph("minus")
def _(p): _g(p, rrect(1.7, 0.42, 0.12, 0, -0.21))
@glyph("plus")
def _(p): _g(p, [(-0.21, -0.85), (0.21, -0.85), (0.21, -0.21), (0.85, -0.21), (0.85, 0.21), (0.21, 0.21), (0.21, 0.85), (-0.21, 0.85), (-0.21, 0.21), (-0.85, 0.21), (-0.85, -0.21), (-0.21, -0.21)])


for _n, _f in GLYPHS.items():
    def _mk(f):
        def fn():
            p = Piece(31)
            m = p.mark()
            f(p)
            p.group(m)
            return p.move(1.2, 0, 1.2)
        return fn
    LIST["g_" + _n] = (_mk(_f), 2.4, 2.4, 10.0, 0.0, 5.0, 2.0)
for _k in (1, 2, 3):
    LIST["medal_%d" % _k] = ((lambda k=_k: medal(k).move(0, 0, 0)), 0, 0, 8.0, 0.3, 5.0, 1.4)


# --- box flaps: the curtain between scenes ------------------------------------------------------------------------------------------------------------
def flap(side):
    p = Piece(40 + side)
    w, h = 25.0, 29.0
    n = 60
    r = random.Random(side)
    p.sheet(rect(w, h, w / 2, 0), K, t=0.8, layers=2, bevel=0.10)
    e = w if side == 0 else 0.0
    if side == 0:
        p.printed("this_way_up", 6.2, 21.5, 7.0, -0.05, 0, K)
        p.printed("fragile", 14.5, 8.0, 3.4, -0.05, 6, K)
        p.printed("barcode", 5.0, 3.2, 3.0, -0.05, 0, K)
    else:
        p.printed("par_avion", 12.5, 20.5, 5.0, -0.05, -5, K)
        p.printed("ship_label", 14.5, 7.6, 8.6, -0.05, 3, K)
        p.printed("keep_dry", 21.0, 22.5, 4.2, -0.05, 0, K)
    p.band([(e + (-0.5 if side == 0 else 0.5), 0.3), (e + (-0.5 if side == 0 else 0.5), h - 0.3)], 0.10, "#8f6c34", y=-0.03, closed=False)
    return p


LIST["flap_l"] = ((lambda: flap(0)), 25, 29, 0.0, 0.0, 5.0, 1.0)
LIST["flap_r"] = ((lambda: flap(1)), 25, 29, 0.0, 0.0, 5.0, 1.0)


# --- camera ----------------------------------------------------------------------------------------------------------------------------------------------
t0 = time.time()
info = json.load(open(os.path.join(out, "parts.json"))) if os.path.exists(os.path.join(out, "parts.json")) else {}
sc = reset()
beauty.studio(4.2, 0.62, soft=12.0)
l = bpy.data.lights.new("Under", "SUN")                               # a little light from the street, so the flutes glow
l.energy = 1.5
l.color = lin("#ffb98a")
l.angle = math.radians(30)
o = bpy.data.objects.new("Under", l)
sc.collection.objects.link(o)
o.rotation_euler = Vector((0.35, -0.8, -0.75)).to_track_quat("Z", "Y").to_euler()
cam = camera((0, -60, 0), (0, 0, 0), ortho=10)
for name, (fn, w, h, tilt, pad, power, res) in LIST.items():
    if only and name not in only and not any(n.endswith("*") and name.startswith(n[:-1]) for n in only):
        continue
    ob, gl = fn().build(name, cull=False)
    if gl:
        bpy.data.objects.remove(gl)
    beauty.dress(ob, power)
    a = math.radians(tilt)
    co = np.zeros(len(ob.data.vertices) * 3, dtype=np.float32)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    if w == 0:
        lo, hi = co.min(0), co.max(0)
        co[:, 0] -= lo[0]
        co[:, 2] -= lo[2]
        w, h = float(hi[0] - lo[0]), float(hi[2] - lo[2])
    co[:, 2] /= math.cos(a)                                            # the slant must not squash the front
    ob.data.vertices.foreach_set("co", co.ravel())
    ob.data.update()
    depth = float(co[:, 1].max()) * math.sin(a)                        # how much of the lower side shows
    x0, x1, z0, z1 = -pad, w + pad, -pad - depth, h + pad
    d = Vector((0, -math.cos(a), -math.sin(a)))
    q = d.to_track_quat("Z", "Y")
    m = q.to_matrix()
    cam.rotation_euler = q.to_euler()
    cam.location = m @ Vector(((x0 + x1) / 2, (z0 + z1) / 2, 0)) + d * 60
    cam.data.ortho_scale = max(x1 - x0, z1 - z0)
    W, H = round((x1 - x0) * PPU * res), round((z1 - z0) * PPU * res)
    still(os.path.join(out, name + ".png"), W, H, samples, transparent=True)
    info[name] = [round(w * PPU, 2), round(h * PPU, 2), round(pad * PPU, 2), round(depth * PPU, 2), res]
    json.dump(info, open(os.path.join(out, "parts.json"), "w"), indent=0)
    print("UI %s %d x %d  below %.1f px" % (name, W, H, depth * PPU), flush=True)
    bpy.data.objects.remove(ob)
print("UI DONE %.1fs" % (time.time() - t0))
