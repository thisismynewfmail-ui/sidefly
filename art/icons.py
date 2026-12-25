"""Portraits of powers, charms and upgrades with real materials, on transparent ground.

    blender -b --factory-startup -P art/icons.py -- [size] [samples] [names...]      -> art/out/icons/<name>.png
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beauty
import items
from kit import *

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
size = int(args[0]) if args else 384
samples = int(args[1]) if len(args) > 1 else 40
only = args[2:]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "icons")
os.makedirs(out, exist_ok=True)
beauty.tiles()

LIST = [("pw_" + n, getattr(items, "it_" + n)) for n in items.POWER_ICONS]
LIST += [("ch_" + n, getattr(items, "ch_" + n)) for n in items.CHARM_ICONS]
LIST += [("up_" + n, getattr(items, "ic_" + n)) for n in items.UPGRADE_ICONS]
LIST += [("coin", items.it_coin), ("coin_foil", items.it_coin_foil), ("coin_ink", items.it_coin_ink), ("crane_gold", items.it_crane_gold), ("letter", items.it_letter), ("star", items.it_star), ("crane", items.ic_bird)]
LIST += [("ft_" + n, getattr(items, "ft_" + n)) for n in items.FORTUNE_ICONS]
t0 = time.time()
sc = reset()
beauty.studio(4.6, 0.62, soft=9.0, rim=2.2)
sc.render.film_transparent = True
cam = camera((0, -40, 0), (0, 0, 0), ortho=5.0)
for name, fn in LIST:
    if only and name not in only:
        continue
    p = fn()
    if name == "pw_pinwheel":
        p.add(items.it_pinstick(), 0, 0, 0)
    ob, gl = p.build(name, cull=False)
    if gl:
        bpy.data.objects.remove(gl)
    beauty.dress(ob, 5.0)
    d = Vector((-0.20, -1.0, 0.26)).normalized()
    pts = [Vector(v.co) for v in ob.data.vertices]
    q = d.to_track_quat("Z", "Y")
    inv = q.to_matrix().transposed()
    loc = [inv @ v for v in pts]
    x0, x1, y0, y1 = min(v.x for v in loc), max(v.x for v in loc), min(v.y for v in loc), max(v.y for v in loc)
    c = q.to_matrix() @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
    cam.location = c + d * 40
    cam.rotation_euler = q.to_euler()
    cam.data.ortho_scale = max(x1 - x0, y1 - y0) * 1.20
    still(os.path.join(out, name + ".png"), size, size, samples, transparent=True)
    bpy.data.objects.remove(ob)
print("ICONS %.1fs" % (time.time() - t0))
