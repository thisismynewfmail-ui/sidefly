"""Line up a world's props for a look.  blender -b -P preview.py -- meadow out.png [samples] [names...]"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

args = sys.argv[sys.argv.index("--") + 1:]
mod = importlib.import_module(args[0])
samples = int(args[2]) if len(args) > 2 else 32
only = args[3:]
reset()
mat = paper_material()
x = 0.0
row = 0
z = 0.0
objs = []
width = 0.0
for name, fn, weight in mod.PROPS:
    if only and name not in only:
        continue
    ob = fn().build(name, weight)
    ob.data.materials.append(mat)
    b = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    x0, x1 = min(v.x for v in b), max(v.x for v in b)
    z0 = min(v.z for v in b)
    if x + (x1 - x0) > float(os.environ.get("ROW", "44")):
        x = 0
        row += 1
    ob.location = (x - x0, row * float(os.environ.get("DEPTH", "9")), max(0, -z0 + 0.3) if z0 < -0.2 else 0)
    x += (x1 - x0) + 0.8
    width = max(width, x)
    objs.append(ob)
    print("PROP", name, "tris", sum(len(p.vertices) - 2 for p in ob.data.polygons), "size %.1f x %.1f" % (x1 - x0, max(v.z for v in b) - z0))
bpy.ops.mesh.primitive_plane_add(size=400)
fl = bpy.context.object
fm = bpy.data.materials.new("floor")
fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin(getattr(mod, "FLOOR", "#8fce62")), 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
fl.data.materials.append(fm)
daylight()
rows = row + 1
d = float(os.environ.get("DEPTH", "9"))
camera((width / 2, -46, 13 + rows * 4), (width / 2, rows * d * 0.42, 2.5), lens=36 * 44 / width)
asp = float(os.environ.get("ASPECT", "0.5"))
still(args[1], 1700, int(1700 * asp), samples)
