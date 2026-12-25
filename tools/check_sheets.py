"""Finds boards whose face was not filled completely: a hole that runs over the edge leaves wedges out.

    blender -b --factory-startup -P tools/check_sheets.py -- boxtown [more sets...]
"""
import importlib
import os
import sys
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art"))
from kit import *

args = sys.argv[sys.argv.index("--") + 1:]
old, cur, bad = Piece.sheet, [""], [0]


def area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def sheet(self, outline, color=KRAFT, t=1.0, mat=CARD, scale=1.0, holes=(), edge_col=None, layers=1, back=False, bevel=None, side_mat=None, turned=False):
    b = (min(0.13, t * 0.22) if t >= 0.2 else 0.0) if bevel is None else bevel
    r = old(self, outline, color, t, mat, scale, holes, edge_col, layers, back, bevel, side_mat, turned)
    want = area(offset(outline, -b) if b > 0 else outline) - sum(area(offset(h, b) if b > 0 else h) for h in holes)
    got = 0.0
    for f in {f for v in self.last for f in v.link_faces}:
        f.normal_update()
        if abs(f.normal.y) > 0.999 and all(abs(v.co.y) < 1e-6 for v in f.verts):
            got += f.calc_area()
    if abs(got - want) > 0.02 * want + 0.6:
        bad[0] += 1
        print("BAD %s line %s: %.1f wanted, %.1f there" % (cur[0], [q.lineno for q in traceback.extract_stack() if "kit.py" not in q.filename and "check_sheets" not in q.filename][-1:], want, got))
    return r


Piece.sheet = sheet
for a in args:
    n = bad[0]
    mod = importlib.import_module(a)
    for name, fn, _ in mod.PROPS:
        cur[0] = name
        try:
            fn()
        except Exception as e:
            bad[0] += 1
            print("BAD", name, e)
    print("CHECKED %s: %d bad" % (a, bad[0] - n))
