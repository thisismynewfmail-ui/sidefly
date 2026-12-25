"""Bake a district: two light atlases (Cycles) and one GLB for Godot.

    blender -b --factory-startup -P bake.py -- boxtown [atlas size] [samples]

Atlas "key" keeps three lights apart, so the game can colour each of them on the fly:
    R  the big lamp, upper left, in front        G  sky from above        B  street glow from below
Atlas "neon" is the coloured light every tube, bulb, screen and window throws on the board around it.

Cut edges and pressed rims borrow the light of the board they belong to: their UV2 is that board's, plus 2.
Glowing parts and eyes use UV2 for their own data (phase and progress, middle of the eye).
Vertex colours are exported as square roots (8 bits go further that way) and squared again in the shader.
"""
import importlib
import os
import sys
import time

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "game", "assets", "props")
args = sys.argv[sys.argv.index("--") + 1:]
name = args[0]
size = int(args[1]) if len(args) > 1 else 1024
samples = int(args[2]) if len(args) > 2 else 24
SUN = Vector((-0.52, -0.74, 0.96)).normalized()        # towards the lamp; the shader uses the same one
mod = importlib.import_module(name)
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
t0 = time.time()

def split_prints(ob):
    """Prints become a mesh of their own, laid over the board and blended. The board must not see them while baking."""
    me = ob.data
    c = np.zeros(len(me.loops) * 4, dtype=np.float32)
    me.color_attributes["Color"].data.foreach_get("color", c)
    kind = np.round(c.reshape(-1, 4)[:, 3] * 32).astype(int)
    if not (kind == PRINT).any():
        return None
    is_print = [kind[p.loop_start] == PRINT for p in me.polygons]
    twin = ob.copy()
    twin.data = me.copy()
    twin.name = twin.data.name = ob.name + "__print"
    bpy.context.scene.collection.objects.link(twin)
    for o, keep in ((ob, False), (twin, True)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if is_print[f.index] != keep], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    twin.visible_shadow = twin.visible_diffuse = twin.visible_glossy = False
    return twin


sc = reset()
mat = scrap_material(emission=0.0)
objs, glows, extra = [], [], []
x = 0.0
for pname, fn, weight in mod.PROPS:
    ob, gl = fn().build(pname, weight, cull=pname not in getattr(mod, "TWO_SIDED", ()))
    ob.data.materials.append(mat)
    pr = split_prints(ob)
    b = [Vector(c) for c in ob.bound_box]
    x0, x1 = min(v.x for v in b), max(v.x for v in b)
    ob["span"] = max(x1 - x0, max(v.z for v in b) - min(v.z for v in b))
    ob.location = (x - x0, 0, 0)
    x += (x1 - x0) + max(12.0, ob["span"] * 1.6)
    objs.append(ob)
    if pr:
        pr["weight"], pr["span"] = weight, ob["span"]
        pr.location = ob.location
        objs.append(pr)
    if gl:
        gl.hide_render = True                            # all the light cards still lie at the origin: they must not shade the first prop
        glows.append(gl)


def ints(me):
    e = np.zeros(len(me.polygons), dtype=np.int32)
    me.attributes["edge"].data.foreach_get("value", e)
    return e


def get_uv(me, layer):
    uv = np.zeros(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers[layer].uv.foreach_get("vector", uv)
    return uv.reshape(-1, 2).astype(np.float64)


# --- light UVs ------------------------------------------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
for ob in objs:
    me = ob.data
    me.uv_layers.new(name="light")
    me.uv_layers.active = me.uv_layers["light"]
    me.polygons.foreach_set("select", ints(me) == 0)
    ob.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
sc.tool_settings.mesh_select_mode = (False, False, True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.001, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
uvs = [get_uv(ob.data, "light") for ob in objs]
uses = [ints(ob.data) == 0 for ob in objs]
count, scale = pack.atlas([ob.data for ob in objs], uvs, uses, [ob["weight"] * max(ob["span"], 4.0) ** -0.35 for ob in objs], 3.0 / size, 2.6 / size)
final = []
for ob, uv, use in zip(objs, uvs, uses):
    me = ob.data
    for p in me.polygons:
        if not use[p.index]:
            uv[p.loop_start:p.loop_start + p.loop_total] = (-0.5, -0.5)   # outside the atlas: nothing is baked
    me.uv_layers["light"].uv.foreach_set("vector", uv.astype(np.float32).reshape(-1))
    # what the game gets instead
    e = ints(me)
    lv = np.zeros(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", lv)
    aux = get_uv(me, "aux")
    out = uv.copy()
    home = np.full((len(me.vertices), 2), np.nan)
    loops_of = [range(p.loop_start, p.loop_start + p.loop_total) for p in me.polygons]
    for p in me.polygons:
        if e[p.index] == 0:
            for l in loops_of[p.index]:
                home[lv[l]] = uv[l]
    ed = np.zeros(len(me.edges) * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", ed)
    ed = ed.reshape(-1, 2)
    for _ in range(4):                                   # rim, then side, then back: walk the light outwards
        bad = np.isnan(home[:, 0])
        new = home.copy()
        for a, b in ((0, 1), (1, 0)):
            m = bad[ed[:, a]] & ~bad[ed[:, b]]
            new[ed[m, a]] = home[ed[m, b]]
        home = new
    lone = 0
    for p in me.polygons:
        if e[p.index] == 1:
            for l in loops_of[p.index]:
                h = home[lv[l]]
                if np.isnan(h[0]):
                    out[l] = (-0.5, -0.5)
                    lone += 1
                else:
                    out[l] = h + (2.0, 0.0)
        elif e[p.index] == 2:
            for l in loops_of[p.index]:
                out[l] = aux[l]
    # eyes: the middle of the ball is where its UV is (0, 0)
    c = np.zeros(len(me.loops) * 4, dtype=np.float32)
    me.color_attributes["Color"].data.foreach_get("color", c)
    kind = np.round(c.reshape(-1, 4)[:, 3] * 32).astype(int)
    if (kind == EYE).any():
        pat = get_uv(me, "pattern")
        apex = {}
        rad = {}
        eyes = [p for p in me.polygons if kind[p.loop_start] == EYE]
        mids = []
        for p in eyes:
            for l in loops_of[p.index]:
                if abs(pat[l]).max() < 1e-5:
                    co = me.vertices[lv[l]].co
                    if not any((Vector((co.x, co.z)) - Vector(q)).length < 1e-4 for q in mids):
                        mids.append((co.x, co.z))
        for p in eyes:
            for l in loops_of[p.index]:
                co = me.vertices[lv[l]].co
                m = min(mids, key=lambda q: (q[0] - co.x) ** 2 + (q[1] - co.z) ** 2 - 0.0)
                out[l] = m
        # a big eye's rim can be nearer to a small neighbour: take the middle from the face that touches it
        polys_at = {}
        for p in eyes:
            for l in loops_of[p.index]:
                polys_at.setdefault(lv[l], []).append(p.index)
        for m in mids:
            seed = [p for p in eyes if any(abs(pat[l]).max() < 1e-5 and (Vector((me.vertices[lv[l]].co.x, me.vertices[lv[l]].co.z)) - Vector(m)).length < 1e-4 for l in loops_of[p.index])]
            todo, seen = [p.index for p in seed], set()
            while todo:
                i = todo.pop()
                if i in seen:
                    continue
                seen.add(i)
                for l in loops_of[i]:
                    out[l] = m
                    todo += [j for j in polys_at[lv[l]] if j not in seen]
    final.append(out)
    if lone:
        print("no home for", lone, "edge corners in", ob.name)
print("ISLANDS", count, "texels per metre", [(ob.name, round(size * scale * ob["weight"] * max(ob["span"], 4.0) ** -0.35)) for ob in objs[::6]])
print("UNWRAPPED %.1fs" % (time.time() - t0))

# --- bake -------------------------------------------------------------------------------------------------------
nt = mat.node_tree
img = bpy.data.images.new("light", size, size, alpha=False, float_buffer=True)
img.colorspace_settings.name = "Non-Color"
node = nt.nodes.new("ShaderNodeTexImage")
node.image = img
nt.nodes.active = node
diff = next(n for n in nt.nodes if n.type == "BSDF_DIFFUSE")
colour_link = diff.inputs[0].links[0]
colour_from = colour_link.from_socket
sun = daylight(sun_dir=SUN, sun=math.pi, sun_col="#ff0000", soft=2.2)
w = sc.world.node_tree
w.nodes.clear()
W = w.nodes.new
wo, bg, geo, sep, ramp = W("ShaderNodeOutputWorld"), W("ShaderNodeBackground"), W("ShaderNodeTexCoord"), W("ShaderNodeSeparateXYZ"), W("ShaderNodeValToRGB")
mapr = W("ShaderNodeMapRange")
mapr.inputs[1].default_value, mapr.inputs[2].default_value = -1.0, 1.0
w.links.new(geo.outputs["Generated"], sep.inputs[0])
w.links.new(sep.outputs[2], mapr.inputs[0])
w.links.new(mapr.outputs[0], ramp.inputs[0])
cr = ramp.color_ramp
cr.elements[0].position, cr.elements[0].color = 0.0, (0, 0, 1.6, 1)          # straight down: the street
cr.elements[1].position, cr.elements[1].color = 1.0, (0, 1.25, 0, 1)
for pos, col in ((0.42, (0, 0.10, 0.75, 1)), (0.52, (0, 0.42, 0.06, 1)), (0.62, (0, 0.85, 0, 1))):
    el = cr.elements.new(pos)
    el.color = col
w.links.new(ramp.outputs[0], bg.inputs[0])
w.links.new(bg.outputs[0], wo.inputs[0])
for ob in objs:
    if ob.name.split("__")[0] in getattr(mod, "AIRBORNE", ()):
        ob.location.z += 40
for ob in list(objs):
    if "_deck" in ob.name and "__" not in ob.name:        # a street has no ends: the same length again on both sides
        for s in (-1, 1):
            for src in [ob] + [o for o in objs if o.name == ob.name + "__print"]:
                nb = src.copy()
                nb.location.x += 24.0 * s
                nb.visible_shadow, nb.visible_diffuse, nb.visible_glossy = src.visible_shadow, src.visible_diffuse, src.visible_glossy
                sc.collection.objects.link(nb)
                extra.append(nb)
bpy.ops.object.select_all(action="DESELECT")
for ob in objs:
    ob.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
sc.cycles.samples = samples
sc.cycles.use_adaptive_sampling = False
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 3
sc.cycles.sample_clamp_indirect = 6.0
bk = sc.render.bake
bk.use_pass_direct = bk.use_pass_indirect = True
bk.use_pass_color = False
bk.margin = 0                                             # exact coverage; finish_light.py fills the gaps island by island


def bake(tag, n):
    sc.cycles.samples = n
    bpy.ops.object.bake(type="DIFFUSE")
    px = np.zeros(size * size * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    np.save(os.path.join(HERE, "out", "%s_%s.npy" % (name, tag)), px.reshape(size, size, 4)[::-1, :, :3].astype(np.float16))
    print("BAKED", tag, "%.1fs" % (time.time() - t0))


# 1: three lights apart, on neutral board, so their channels never mix
nt.links.remove(colour_link)
diff.inputs[0].default_value = (0.55, 0.55, 0.55, 1)
bake("key", samples)
# 2: the neon alone, bouncing off the real colours
nt.links.new(colour_from, diff.inputs[0])
nt.nodes["Power"].inputs[1].default_value = getattr(mod, "NEON_POWER", 7.0)
sun.hide_render = True
bg.inputs[1].default_value = 0.0
bake("neon", samples * 2)

for nb in extra:
    bpy.data.objects.remove(nb)

# --- export ------------------------------------------------------------------------------------------------------
for ob, out in list(zip(objs, final)) + [(g, None) for g in glows]:
    ob.location = (0, 0, 0)
    me = ob.data
    c = np.zeros(len(me.loops) * 4, dtype=np.float32)
    me.color_attributes["Color"].data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    c[:, :3] = np.sqrt(np.clip(c[:, :3], 0, 1))
    me.color_attributes["Color"].data.foreach_set("color", c.reshape(-1))
    if out is not None:
        me.uv_layers["light"].uv.foreach_set("vector", out.astype(np.float32).reshape(-1))
        me.uv_layers.remove(me.uv_layers["aux"])
    me.uv_layers.active = me.uv_layers["pattern"]
    me.uv_layers["pattern"].active_render = True
    me.attributes.remove(me.attributes["edge"])
bpy.ops.object.select_all(action="DESELECT")
for ob in objs + glows:
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                          export_materials="PLACEHOLDER", export_vertex_color="ACTIVE", export_animations=False, export_skins=False,
                          export_morph=False, export_extras=False, export_cameras=False, export_lights=False)
if hasattr(mod, "RIGS"):                                   # vehicles: how the pieces belong together
    from wheels import write_rigs
    write_rigs(name.removesuffix("_v"), mod.RIGS)
tris = sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in objs + glows)
print("DONE %s: %d props, %d tris, %.1fs" % (name, len(objs), tris, time.time() - t0))
