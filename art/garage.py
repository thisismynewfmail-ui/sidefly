"""A look at whole vehicles: bodies with their wheels, drivers and loose parts on, lined up in rows.

    W=1600 ROW=30 blender -b --factory-startup -P art/garage.py -- mixtape_v out.png [samples] [rigs...]
"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

t0 = time.time()
args = sys.argv[sys.argv.index("--") + 1:]
mod = importlib.import_module(args[0])
samples = int(args[2]) if len(args) > 2 else 16
only = args[3:]
reset()
mat = scrap_material(emission=2.2)
ROW = float(os.environ.get("ROW", "34"))
made = {}
fns = {q[0]: q[1] for q in mod.PROPS}
tris = {}


def piece(name):
    if name not in made:
        ob, gl = fns[name]().build(name, 1.0, cull=name not in getattr(mod, "TWO_SIDED", ()))
        if gl:
            bpy.data.objects.remove(gl)
        ob.data.materials.append(mat)
        ob.hide_render = True
        made[name] = ob
        tris[name] = sum(len(q.vertices) - 2 for q in ob.data.polygons)
    return made[name]


def put(name, x, y, z, ry=0.0):
    ob = piece(name).copy()
    ob.hide_render = False
    ob.location = (x, y, z)
    ob.rotation_euler = (0, ry, 0)
    bpy.context.scene.collection.objects.link(ob)


x = z = row_h = width = 0.0
names = [n for n in mod.RIGS if not only or n in only]
for n in names:
    r = mod.RIGS[n]
    long = r["nose"] - r["tail"]
    if x + long > ROW and x > 0:
        x, z, row_h = 0.0, z - row_h - 2.0, 0.0
    x0 = x - r["tail"] + 0.6
    put(r["body"], x0, 0, z)
    wheels = r.get("wheels", "")
    track = r.get("track", (0.1, -1.9))
    count = tris[r["body"]]
    for i, a in enumerate(r["axles"]):
        w = wheels[i] if isinstance(wheels, (list, tuple)) else wheels
        if w:
            for t in track:
                put(w, x0 + a[0], t, z + a[1], 0.4 * i)
            count += tris[w] * len(track)
    for q in r.get("parts", []):
        at = q[1]
        if q[2] == "brake":
            continue
        if q[2] == "coil":
            a = r["axles"][q[3]["axle"]]
            put(q[0], x0 + a[0], at[1], z + a[1])
        elif q[2] == "rod":
            a = r["axles"][q[3].get("axle", 0)]
            put(q[0], x0 + a[0] + at[0] + q[3]["rr"], at[1], z + a[1] + at[2])
        elif q[2] == "hang":
            put(q[0], x0 + at[0], at[1], z + at[2], 0.12)
        else:
            put(q[0], x0 + at[0], at[1], z + at[2])
        count += tris[q[0]]
    print("RIG %-12s %5d tris  %.1f long  %.1f high" % (n, count, long, r["high"]))
    x += long + 1.6
    width = max(width, x)
    row_h = max(row_h, r["high"] + 2.2)
low = z - 1.0
print("PIECES", len(made), "TRIS", sum(tris.values()), "%.1fs" % (time.time() - t0))
bpy.ops.mesh.primitive_plane_add(size=600, location=(width / 2, 9, 0), rotation=(math.pi / 2, 0, 0))
fl = bpy.context.object
fm = bpy.data.materials.new("back")
fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin("#5b4a86"), 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
fl.data.materials.append(fm)
daylight(sun=3.0, sky=0.55, sky_col="#b4b8ff", soft=2.5)
hi = max((mod.RIGS[n]["high"] for n in names[:1]), default=3) + 2.0
H = hi - low
W = int(os.environ.get("W", "1600"))
D = 60.0
camera((width / 2, -D, (hi + low) / 2 + float(os.environ.get("UP", "9"))), (width / 2, 0, (hi + low) / 2), lens=36 * D / (width + 1.0))
still(args[1], W, int(W * (H + 1.0) / (width + 1.0)), samples)
print("RENDERED %.1fs" % (time.time() - t0))
