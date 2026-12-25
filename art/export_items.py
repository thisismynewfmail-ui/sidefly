"""Small things that turn and tumble: no baked light, the game lights them.

    blender -b --factory-startup -P art/export_items.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import items

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "game", "assets", "props", "items.glb")
reset()
made = []
total = 0
for name, fn in items.ITEMS:
    ob, gl = fn().build(name, cull=name not in ("it_coin", "it_coin_foil", "it_coin_ink", "it_crane_wing", "it_bird", "pt_band", "pt_clip", "pt_gyro", "pt_match", "pt_nib", "pt_sail", "pt_crane", "pt_eraser"))
    for o in (ob, gl):
        if o is None:
            continue
        me = o.data
        n = len(me.loops)
        c = np.zeros(n * 4, dtype=np.float32)
        me.color_attributes["Color"].data.foreach_get("color", c)
        c = c.reshape(-1, 4)
        kind = np.round(c[:, 3] * 32).astype(int)
        c[:, :3] = np.sqrt(np.clip(c[:, :3], 0, 1))
        me.color_attributes["Color"].data.foreach_set("color", c.reshape(-1))
        if o is ob:
            uv = np.zeros(n * 2, dtype=np.float32)
            me.uv_layers["aux"].uv.foreach_get("vector", uv)
            uv = uv.reshape(-1, 2)
            own = np.isin(kind, OWN_LIGHT)
            uv[~own] = (-0.5, -0.5)
            pat = np.zeros(n * 2, dtype=np.float32)
            me.uv_layers["pattern"].uv.foreach_get("vector", pat)
            pat = pat.reshape(-1, 2)
            if (kind == EYE).any():                      # one middle per ball
                lv = np.zeros(n, dtype=np.int32)
                me.loops.foreach_get("vertex_index", lv)
                mids = {}
                for l in np.where(kind == EYE)[0]:
                    if abs(pat[l]).max() < 1e-5:
                        co = me.vertices[lv[l]].co
                        mids[(round(co.x, 3), round(co.z, 3))] = (co.x, co.z)
                m = np.array(list(mids.values()))
                for l in np.where(kind == EYE)[0]:
                    co = me.vertices[lv[l]].co
                    uv[l] = m[np.argmin(((m - (co.x, co.z)) ** 2).sum(1))]
            me.uv_layers["aux"].uv.foreach_set("vector", uv.reshape(-1))
            total += sum(len(p.vertices) - 2 for p in me.polygons)
        me.uv_layers.active = me.uv_layers["pattern"]
        me.uv_layers["pattern"].active_render = True
        if "edge" in me.attributes:
            me.attributes.remove(me.attributes["edge"])
        made.append(o)
bpy.ops.object.select_all(action="DESELECT")
for o in made:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_yup=True, export_materials="PLACEHOLDER",
                          export_vertex_color="ACTIVE", export_animations=False, export_skins=False, export_morph=False, export_extras=False,
                          export_cameras=False, export_lights=False)
print("ITEMS", len(items.ITEMS), "tris", total, os.path.getsize(OUT) // 1024, "KB")
