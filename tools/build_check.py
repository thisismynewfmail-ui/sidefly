"""Build every prop of a set and count triangles, without rendering.

    blender -b --factory-startup -P tools/build_check.py -- boxtown [names...]
"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art"))
from kit import *
args = sys.argv[sys.argv.index("--") + 1:]
mod = importlib.import_module(args[0])
reset()
total = 0
items = getattr(mod, "PROPS", None) or [(n, f, 1) for n, f in mod.ITEMS]
for name, fn, *_ in items:
    if len(args) > 1 and name not in args[1:]:
        continue
    t = time.time()
    try:
        ob, gl = fn().build(name)
        n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        total += n
        b = [Vector(c) for c in ob.bound_box]
        lo, hi = Vector([min(v[i] for v in b) for i in range(3)]), Vector([max(v[i] for v in b) for i in range(3)])
        print("PROP %-16s %6d tris  x %6.1f..%5.1f  y %5.1f..%5.1f  z %5.1f..%5.1f  %.1fs" % (name, n, lo.x, hi.x, lo.y, hi.y, lo.z, hi.z, time.time() - t), flush=True)
    except Exception as e:
        import traceback
        print("FAIL", name, repr(e), traceback.format_exc().splitlines()[-3:], flush=True)
print("TOTAL", total, "tris")
