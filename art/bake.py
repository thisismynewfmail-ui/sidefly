"""Bake a set of props: one light atlas (Cycles) and one GLB for Godot.

    blender -b --factory-startup -P bake.py -- meadow [atlas size] [samples]

Light is stored as sRGB(irradiance / 2), so white paper in the sun reads 0.73. Vertex colours are exported as
square roots (8 bits go further that way) and squared again in the shader.
"""
import importlib
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "game", "assets", "props")
args = sys.argv[sys.argv.index("--") + 1:]
name = args[0]
size = int(args[1]) if len(args) > 1 else 1024
samples = int(args[2]) if len(args) > 2 else 48
mod = importlib.import_module(name)
os.makedirs(OUT, exist_ok=True)
t0 = time.time()

sc = reset()
mat = paper_material(grain=False)
objs = []
x = 0.0
for pname, fn, weight in mod.PROPS:
    ob = fn().build(pname, weight, cull=pname not in getattr(mod, "TWO_SIDED", ()))
    ob.data.materials.append(mat)
    b = [Vector(c) for c in ob.bound_box]
    x0, x1 = min(v.x for v in b), max(v.x for v in b)
    ob["span"] = max(x1 - x0, max(v.z for v in b) - min(v.z for v in b))
    ob.location = (x - x0, 0, 0)
    x += (x1 - x0) + max(3.0, ob["span"] * 1.1)
    objs.append(ob)

# --- light UVs: flat faces get atlas space, cut edges do not
bpy.ops.object.select_all(action="DESELECT")
for ob in objs:
    me = ob.data
    me.uv_layers.new(name="light")
    me.uv_layers.active = me.uv_layers["light"]
    e = np.zeros(len(me.polygons), dtype=np.int32)
    me.attributes["edge"].data.foreach_get("value", e)
    me.polygons.foreach_set("select", (e == 0))
    ls = np.zeros(len(me.loops), dtype=bool)
    ob.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.001, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
uvs, uses = [], []
for ob in objs:
    me = ob.data
    uv = np.zeros(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers["light"].uv.foreach_get("vector", uv)
    e = np.zeros(len(me.polygons), dtype=np.int32)
    me.attributes["edge"].data.foreach_get("value", e)
    uvs.append(uv.reshape(-1, 2).astype(np.float64))
    uses.append(e == 0)
count, scale = pack.atlas([ob.data for ob in objs], uvs, uses, [ob["weight"] * ob["span"] ** -0.55 for ob in objs], 3.0 / size)
for ob, uv, use in zip(objs, uvs, uses):
    for p in ob.data.polygons:
        if not use[p.index]:
            uv[p.loop_start:p.loop_start + p.loop_total] = (-0.5, -0.5)   # outside the atlas: nothing is baked
    ob.data.uv_layers["light"].uv.foreach_set("vector", uv.astype(np.float32).reshape(-1))
print("ISLANDS", count, "texels per metre", [(ob.name, round(size * scale * ob["weight"] * ob["span"] ** -0.55)) for ob in objs[::5]])
print("UNWRAPPED %.1fs" % (time.time() - t0))

# --- bake
img = bpy.data.images.new("light", size, size, alpha=False, float_buffer=True)
img.colorspace_settings.name = "Non-Color"
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
node.image = img
mat.node_tree.nodes.active = node
light = getattr(mod, "LIGHT", {})
daylight(**light)
if getattr(mod, "FLOOR", None):
    bpy.ops.mesh.primitive_plane_add(size=4000)
    fl = bpy.context.object
    fm = bpy.data.materials.new("floor")
    fm.use_nodes = True
    n = fm.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*lin(mod.FLOOR), 1)
    n.inputs["Roughness"].default_value = 1
    fl.data.materials.append(fm)
    fl.location.z = -0.01
for ob in objs:
    if ob.name in getattr(mod, "AIRBORNE", ()):
        ob.location.z += 30
bpy.ops.object.select_all(action="DESELECT")
for ob in objs:
    ob.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
sc.cycles.samples = samples
sc.cycles.use_adaptive_sampling = False
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 3
sc.render.bake.use_pass_direct = True
sc.render.bake.use_pass_indirect = True
sc.render.bake.use_pass_color = False
sc.render.bake.margin = 8
sc.render.bake.margin_type = "EXTEND"
bpy.ops.object.bake(type="DIFFUSE")
print("BAKED %.1fs" % (time.time() - t0))

px = np.zeros(size * size * 4, dtype=np.float32)
img.pixels.foreach_get(px)
px = px.reshape(size, size, 4)[::-1, :, :3]
np.save(os.path.join(HERE, "out", name + "_light.npy") if os.path.isdir(os.path.join(HERE, "out")) else "/tmp/light.npy", px.astype(np.float16))

# --- export
for ob in objs:
    ob.location = (0, 0, 0)
    me = ob.data
    c = np.zeros(len(me.loops) * 4, dtype=np.float32)
    me.color_attributes["Color"].data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    c[:, :3] = np.sqrt(np.clip(c[:, :3], 0, 1))
    me.color_attributes["Color"].data.foreach_set("color", c.reshape(-1))
    me.uv_layers.active = me.uv_layers["pattern"]
    me.uv_layers["pattern"].active_render = True
    me.attributes.remove(me.attributes["edge"])
bpy.ops.object.select_all(action="DESELECT")
for ob in objs:
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                          export_materials="PLACEHOLDER", export_vertex_color="ACTIVE", export_animations=False, export_skins=False,
                          export_morph=False, export_extras=False, export_cameras=False, export_lights=False)
tris = sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in objs)
print("DONE %s: %d props, %d tris, %.1fs" % (name, len(objs), tris, time.time() - t0))
