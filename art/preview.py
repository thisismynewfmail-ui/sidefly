"""Line up a district's props for a look.  blender -b --factory-startup -P preview.py -- boxtown out.png [samples] [names...]"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

t0 = time.time()
args = sys.argv[sys.argv.index("--") + 1:]
mod = importlib.import_module(args[0])
samples = int(args[2]) if len(args) > 2 else 24
only = args[3:]
reset()
mat = scrap_material()
ROW, DEPTH = float(os.environ.get("ROW", "120")), float(os.environ.get("DEPTH", "0"))
x = z = row_h = width = 0.0
total = 0
for name, fn, weight in mod.PROPS:
    if only and name not in only:
        continue
    ob, gl = fn().build(name, weight)
    ob.data.materials.append(mat)
    if gl:
        bpy.data.objects.remove(gl)
    b = [Vector(c) for c in ob.bound_box]
    x0, x1, z0, z1 = min(v.x for v in b), max(v.x for v in b), min(v.z for v in b), max(v.z for v in b)
    if x + (x1 - x0) > ROW and x > 0:
        x = 0
        z += row_h + 3
        row_h = 0
    ob.location = (x - x0, 0, z - z0)
    x += (x1 - x0) + 2.0
    width = max(width, x)
    row_h = max(row_h, z1 - z0)
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    total += tris
    print("PROP %-16s tris %5d  %.1f x %.1f  base %.1f" % (name, tris, x1 - x0, z1 - z0, z0))
print("TOTAL TRIS", total, "%.1fs" % (time.time() - t0))
bpy.ops.mesh.primitive_plane_add(size=600, location=(width / 2, 12, 0), rotation=(math.pi / 2, 0, 0))
fl = bpy.context.object
fm = bpy.data.materials.new("back")
fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin("#5a5480"), 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
fl.data.materials.append(fm)
daylight(sun=2.6, sky=0.45, sky_col="#9fb4ff", soft=2.5)
H = z + row_h
asp = (H + 4) / (width + 4)
c = camera((width / 2, -300, H / 2 + 14), (width / 2, 0, H / 2), lens=36 * 300 / (width + 4) * min(1, 1))
W = int(os.environ.get("W", "1800"))
still(args[1], W, int(W * asp), samples)
print("RENDERED %.1fs" % (time.time() - t0))
