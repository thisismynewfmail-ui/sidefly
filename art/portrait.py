"""Line up pieces of a set with their real materials.  blender -b --factory-startup -P art/portrait.py -- title out.png width samples row names..."""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beauty
from kit import *

args = sys.argv[sys.argv.index("--") + 1:]
mod = importlib.import_module(args[0])
W, samples, ROW = int(args[2]), int(args[3]), float(args[4])
only = args[5:]
beauty.tiles()
t0 = time.time()
reset()
beauty.studio(4.4, 0.5, soft=6.0)
x = z = row_h = width = 0.0
for name, fn, _ in mod.PROPS:
    if only and name not in only:
        continue
    ob, gl = fn().build(name, cull=False)
    if gl:
        bpy.data.objects.remove(gl)
    beauty.dress(ob, 5.0)
    v = [q.co for q in ob.data.vertices]
    x0, x1, z0, z1 = min(q.x for q in v), max(q.x for q in v), min(q.z for q in v), max(q.z for q in v)
    if x + x1 - x0 > ROW and x > 0:
        x, z, row_h = 0.0, z + row_h + 1.2, 0.0
    ob.location = (x - x0, 0, z - z0)
    x += x1 - x0 + 1.2
    width, row_h = max(width, x), max(row_h, z1 - z0)
H = z + row_h
bpy.ops.mesh.primitive_plane_add(size=900, location=(width / 2, 9, 0), rotation=(math.pi / 2, 0, 0))
m = bpy.data.materials.new("back")
m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin("#2b2a52"), 1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
bpy.context.object.data.materials.append(m)
D = max(width, H) * 2.4
camera((width / 2, -D, H / 2 + D * 0.03), (width / 2, 0, H / 2), lens=36 * D / (width + 1.5))
still(args[1], W, int(W * (H + 1.5) / (width + 1.5)), samples)
print("PORTRAIT %.1fs  %.1f x %.1f" % (time.time() - t0, width, H))
