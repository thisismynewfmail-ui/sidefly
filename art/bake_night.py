"""Bake the night shift.

    blender -b --factory-startup -P art/bake_night.py -- place night_a 2048 16 [alone] [noprobes] [raw]   one half of a stage, as a whole
    blender -b --factory-startup -P art/bake_night.py -- cast night_foes 1024 16 [x] [raw]                 actors and movable things, one by one

alone: without the light and the shadows of the other half. raw: no light at all, only the shapes, in seconds.

A place (module with CHUNKS, and LIGHTS, ALARMS if it likes) stands where it will stand in the game. Every wall gets the light, the shadows
and the bounced neon of all the others, the neighbouring half of the stage included. What nobody can see from any spot one can stand on is
thrown away, what one can only see from afar gets less light resolution. Two atlases:

    key    R the big lamp, upper left      G the sky      B alarms and other lights the game switches (ALARMS)
    neon   what every tube, bulb, screen and window throws on the board around it, and LIGHTS

and a grid of light probes: six colours a point, one for every direction, so whoever walks through is lit like the walls next to them.

A cast (module with PROPS) is baked piece by piece with no direction at all, because it turns: key is R how much of the world reaches a spot,
G from above only, B from below only.

Per corner, second light value (UV2): the place in the atlas; + 2 borrowed by cut edges; tubes (phase, how far along); eyes (radius, seed).
"""
import importlib
import json
import os
import sys
import time

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack
from night import *
from mathutils.bvhtree import BVHTree

OUT = os.path.join(HERE, "..", "game", "assets", "night")
RAW = os.path.join(HERE, "out")
args = sys.argv[sys.argv.index("--") + 1:]
mode, name = args[0], args[1]
size = int(args[2]) if len(args) > 2 else 1024
samples = int(args[3]) if len(args) > 3 else 16
flags = set(args[4:])
SUN = Vector((-0.52, -0.74, 0.96)).normalized()              # towards the lamp; the shaders use the same one
STEP = 2.0                                                    # metres between two probes
LEVELS = {"one": (0.5, 2.0, 4.2, 6.8, 8.6, 12.0, 18.0), "two": (0.5, 2.0, 4.5, 7.6, 9.4, 12.6, 17.0, 24.0, 35.0)}
mod = importlib.import_module(name)
os.makedirs(OUT, exist_ok=True)
os.makedirs(RAW, exist_ok=True)
t0 = time.time()
rng = np.random.default_rng(3)


def note(*a):
    print("%6.1fs" % (time.time() - t0), *a, flush=True)


# --- meshes ------------------------------------------------------------------------------------------------------------------------
def join(obs, called):
    obs = [o for o in obs if o]
    if not obs:
        return None
    if len(obs) > 1:
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
    obs[0].name = obs[0].data.name = called
    return obs[0]


def raise_piece(fn, called, cull=False):
    """fn returns one piece or yields many. -> (object, glow object or None)"""
    res = fn()
    pieces = [res] if isinstance(res, Piece) else list(res)
    obs, gls = [], []
    for i, p in enumerate(pieces):
        o, g = p.build("%s~%d" % (called, i), 1.0, cull=cull)
        obs.append(o)
        gls.append(g)
    return join(obs, called), join(gls, called + "__glow")


def ints(me, what="edge"):
    e = np.zeros(len(me.polygons), dtype=np.int32)
    me.attributes[what].data.foreach_get("value", e)
    return e


def get_uv(me, layer):
    uv = np.zeros(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers[layer].uv.foreach_get("vector", uv)
    return uv.reshape(-1, 2).astype(np.float64)


def set_uv(me, layer, uv):
    me.uv_layers[layer].uv.foreach_set("vector", uv.astype(np.float32).reshape(-1))


def colours(me):
    c = np.zeros(len(me.loops) * 4, dtype=np.float32)
    me.color_attributes["Color"].data.foreach_get("color", c)
    return c.reshape(-1, 4)


def firsts(me):
    s = np.zeros(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_start", s)
    return s


def kinds(me):
    """Material number of every face."""
    return np.round(colours(me)[:, 3] * 32).astype(int)[firsts(me)] if len(me.polygons) else np.zeros(0, int)


def split(ob, keep_mask, called):
    """Move the faces where keep_mask is False into a new object. -> that object or None"""
    if keep_mask.all():
        return None
    twin = ob.copy()
    twin.data = ob.data.copy()
    twin.name = twin.data.name = called
    bpy.context.scene.collection.objects.link(twin)
    for o, mask in ((ob, keep_mask), (twin, ~keep_mask)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~mask)[0]], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    return twin


def ghost(ob):
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = False
    return ob


# --- who can see what ------------------------------------------------------------------------------------------------------------------
def boxes(pl):
    out = []
    for q in pl.solids.values():
        if q["kind"] == "film":
            continue
        (x, y, z), (w, d, h) = q["at"], q["size"]
        a = math.radians(q["yaw"])
        c, s = abs(math.cos(a)), abs(math.sin(a))
        ew, ed = w / 2 * c + d / 2 * s, w / 2 * s + d / 2 * c
        out.append((x - ew, x + ew, y - ed, y + ed, z - h / 2, z + h / 2, q.get("up")))
    return out


def stands(pl, step):
    """Every spot one can stand on, about step metres apart."""
    bx = boxes(pl)
    out = []
    for ar in pl.areas.values():
        (x0, y0, z0), (x1, y1, z1) = ar["from"], ar["to"]
        for x in np.arange(x0 + 0.6, x1, step):
            for y in np.arange(y0 + 0.6, y1, step):
                here = [b for b in bx if b[0] < x < b[1] and b[2] < y < b[3]]
                for b in here:
                    top = b[5]
                    if b[6]:
                        u = (x - b[0]) / (b[1] - b[0]) if b[6][1] == "x" else (y - b[2]) / (b[3] - b[2])
                        top = b[4] + (b[5] - b[4]) * (u if b[6][0] == "+" else 1 - u)
                    if z0 - 1.5 <= top <= z1 and not any(o is not b and o[4] < top + 2.6 and o[5] > top + 0.35 for o in here):
                        out.append((x, y, top))
    path = pl.marks.get("chute.path")
    if path:
        P = [Vector(p) for p in path["points"]]
        for a, b in zip(P, P[1:]):
            out += [tuple(a.lerp(b, k / 3)) for k in range(3)]
    if pl.name == "two":                                                          # at the end one flies up through the tower
        out += [(47 + math.cos(a) * r, 39.8 + math.sin(a) * r, z) for z in np.arange(9, 46, 2.5) for r in (9.0, 5.4) for a in np.arange(0, 6.28, 0.785)]
    return np.array(out)


def look_at(obs, blockers, eyes):
    """For every face of every object: from how near it can be seen (inf: not at all)."""
    vs, ps, base = [], [], 0
    for o in obs + blockers:
        me = o.data
        co = np.zeros(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        k = kinds(me)
        vs += co.reshape(-1, 3).tolist()
        ps += [[base + v for v in p.vertices] for p, q in zip(me.polygons, k) if q not in (GLASS, PRINT)]      # one sees past the ink of a print
        base += len(me.vertices)
    tree = BVHTree.FromPolygons(vs, ps, epsilon=0.0)
    note("scene of %d faces, %d eyes" % (len(ps), len(eyes)))
    out = []
    for o in obs:
        me = o.data
        n = len(me.polygons)
        cen, nor = np.zeros(n * 3, dtype=np.float32), np.zeros(n * 3, dtype=np.float32)
        me.polygons.foreach_get("center", cen)
        me.polygons.foreach_get("normal", nor)
        cen, nor = cen.reshape(-1, 3), nor.reshape(-1, 3)
        near = np.full(n, np.inf)
        co = me.vertices
        for i in range(n):
            c, m = cen[i], nor[i]
            d = eyes - c
            dist = np.sqrt((d * d).sum(1))
            front = np.nonzero((d @ m > 0.015 * dist) & (dist < 190.0))[0]
            if not len(front):
                continue
            order = front[np.argsort(dist[front])]
            pick = np.concatenate([order[:14], rng.permutation(order[14:])[:40]]) if len(order) > 14 else order
            pts = [Vector(c)]
            p = me.polygons[i]
            if p.area > 0.01:                                          # the middle of a lid may be covered by what stands on it
                vs_ = [co[v].co for v in p.vertices]
                pts += [Vector(c).lerp(v, 0.85) for v in vs_]
                for _ in range(min(24, int(p.area * 4))):              # of a large wall one may only see what is left between two crates
                    u, w = rng.random(2)
                    j = 1 + int(rng.integers(len(vs_) - 2))
                    u, w = (1 - u, 1 - w) if u + w > 1 else (u, w)
                    pts.append(vs_[0] + (vs_[j] - vs_[0]) * u + (vs_[j + 1] - vs_[0]) * w)
            up = Vector(m) * 0.012
            seen = 0
            for k in pick:
                e = Vector(eyes[k])
                for q in (pts if len(pts) == 1 else [pts[0]] + [pts[1 + (int(k) + 5 * j) % (len(pts) - 1)] for j in range(2 if len(pts) < 8 else 3)]):
                    a = q + up
                    ray = e - a
                    l = ray.length
                    hit = tree.ray_cast(a, ray / l, l - 0.02)
                    if hit[0] is None:
                        near[i] = min(near[i], l)
                        seen += 1
                        break
                if seen >= 3:
                    break
            if not seen:                                            # maybe it only shows through a gap: look again, from more places and all over it
                vs_ = [co[v].co for v in p.vertices]
                for k in rng.permutation(front)[:180]:
                    w = rng.dirichlet(np.ones(len(vs_)))
                    a = sum((v * float(u) for v, u in zip(vs_, w)), Vector()) + up
                    ray = Vector(eyes[k]) - a
                    l = ray.length
                    if tree.ray_cast(a, ray / l, l - 0.02)[0] is None:
                        near[i] = l
                        break
        out.append(near)
    return out


def lenders(me, near):
    """A face that others borrow their light from has to stay as long as one of those is seen."""
    e = ints(me)
    lv, tot = np.zeros(len(me.loops), np.int32), np.zeros(len(me.polygons), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    me.polygons.foreach_get("loop_total", tot)
    face_of = np.repeat(np.arange(len(tot)), tot)
    best = np.full(len(me.vertices), np.inf)
    m = (e == 1)[face_of]
    np.minimum.at(best, lv[m], near[face_of[m]])
    ed = np.zeros(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ed)
    a, b = ed.reshape(-1, 2).T
    for _ in range(3):
        new = best.copy()
        np.minimum.at(new, a, best[b])
        np.minimum.at(new, b, best[a])
        best = new
    ask = np.full(len(tot), np.inf)
    np.minimum.at(ask, face_of, best[lv])
    return np.where((e == 0) & ~np.isfinite(near), ask, near)


# --- light UVs ------------------------------------------------------------------------------------------------------------------------------
def unwrap(objs, density, margin):
    """Lay every face that takes baked light into one atlas. density: per object, a number for every face."""
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs:
        me = ob.data
        me.uv_layers.new(name="light")
        me.uv_layers.active = me.uv_layers["light"]
        me.polygons.foreach_set("select", ints(me) == 0)
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.001, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    uvs = [get_uv(ob.data, "light") for ob in objs]
    uses = [ints(ob.data) == 0 for ob in objs]
    count, scale = pack.atlas([ob.data for ob in objs], uvs, uses, density, 3.0 / size, 2.6 / size)
    note("%d islands, %.1f texels a metre at density 1" % (count, size * scale))
    final = []
    for ob, uv, use in zip(objs, uvs, uses):
        me = ob.data
        fs = firsts(me)
        tot = np.zeros(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get("loop_total", tot)
        face_of = np.repeat(np.arange(len(fs)), tot)              # loops lie in face order
        uv[~use[face_of]] = (-0.5, -0.5)
        set_uv(me, "light", uv)
        final.append(second_uv(ob, uv, face_of, fs, tot))
    return final


def second_uv(ob, uv, face_of, fs, tot):
    """What the game gets instead: edges borrow, lights and eyes bring data of their own."""
    me = ob.data
    e = ints(me)
    lv = np.zeros(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", lv)
    aux = get_uv(me, "aux")
    out = uv.copy()
    home = np.full((len(me.vertices), 2), np.nan)
    on = e[face_of] == 0
    home[lv[on]] = uv[on]
    ed = np.zeros(len(me.edges) * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", ed)
    ed = ed.reshape(-1, 2)
    for _ in range(4):                                             # rim, then side, then back: walk the light outwards
        bad = np.isnan(home[:, 0])
        new = home.copy()
        for a, b in ((0, 1), (1, 0)):
            m = bad[ed[:, a]] & ~bad[ed[:, b]]
            new[ed[m, a]] = home[ed[m, b]]
        home = new
    one = e[face_of] == 1
    h = home[lv]
    lost = np.isnan(h[:, 0])
    out[one & ~lost] = h[one & ~lost] + (2.0, 0.0)
    out[one & lost] = (-0.5, -0.5)
    two = e[face_of] == 2
    out[two] = aux[two]
    return out


def eyes_of(ob, out):
    """Every eye: its radius and a number of its own go into the second UV, the way it faces becomes the normal of all its corners."""
    me = ob.data
    k = kinds(me)
    if not (k == EYE).any():
        return None
    nor = np.zeros(len(me.loops) * 3, dtype=np.float32)
    me.corner_normals.foreach_get("vector", nor)
    nor = nor.reshape(-1, 3)
    pat = get_uv(me, "pattern")
    at = {}
    for i in np.nonzero(k == EYE)[0]:
        for v in me.polygons[i].vertices:
            at.setdefault(v, []).append(i)
    left = set(np.nonzero(k == EYE)[0].tolist())
    n = 0
    while left:
        todo, mine = [left.pop()], set()
        while todo:
            i = todo.pop()
            if i in mine:
                continue
            mine.add(i)
            left.discard(i)
            for v in me.polygons[i].vertices:
                todo += [j for j in at[v] if j not in mine]
        loops = np.concatenate([np.arange(me.polygons[i].loop_start, me.polygons[i].loop_start + me.polygons[i].loop_total) for i in mine])
        P = np.array([me.vertices[me.loops[l].vertex_index].co for l in loops])
        q = pat[loops]
        M = np.column_stack([q[:, 0], q[:, 1], np.ones(len(q)), (q ** 2).sum(1)])
        A = np.linalg.lstsq(M, P, rcond=None)[0]
        f = np.cross(A[0], A[1])
        f /= np.linalg.norm(f)
        nor[loops] = f
        out[loops] = (np.linalg.norm(A[0]), (n * 0.6180339 + 0.137) % 1.0)
        n += 1
    return nor


# --- baking ---------------------------------------------------------------------------------------------------------------------------------------
class Oven:
    def __init__(self, mat):
        self.mat = mat
        self.nt = mat.node_tree
        self.node = self.nt.nodes.new("ShaderNodeTexImage")
        self.nt.nodes.active = self.node
        self.diff = next(n for n in self.nt.nodes if n.type == "BSDF_DIFFUSE")
        self.col = self.diff.inputs[0].links[0].from_socket
        sc = bpy.context.scene
        self.sc = sc
        sc.cycles.use_adaptive_sampling = False
        sc.cycles.max_bounces, sc.cycles.diffuse_bounces = 5, 4
        sc.cycles.sample_clamp_indirect = 6.0
        bk = sc.render.bake
        bk.use_pass_direct = bk.use_pass_indirect = True
        bk.use_pass_color = False
        bk.margin = 0
        w = bpy.data.worlds.new("Sky")
        sc.world = w
        w.use_nodes = True
        self.w = w.node_tree
        self.w.nodes.clear()
        W = self.w.nodes.new
        wo, self.bg, geo, sep, self.ramp = W("ShaderNodeOutputWorld"), W("ShaderNodeBackground"), W("ShaderNodeTexCoord"), W("ShaderNodeSeparateXYZ"), W("ShaderNodeValToRGB")
        mr = W("ShaderNodeMapRange")
        mr.inputs[1].default_value, mr.inputs[2].default_value = -1.0, 1.0
        L = self.w.links.new
        L(geo.outputs["Generated"], sep.inputs[0])
        L(sep.outputs[2], mr.inputs[0])
        L(mr.outputs[0], self.ramp.inputs[0])
        L(self.ramp.outputs[0], self.bg.inputs[0])
        L(self.bg.outputs[0], wo.inputs[0])

    def sky(self, stops, power=1.0):
        cr = self.ramp.color_ramp
        while len(cr.elements) > 1:
            cr.elements.remove(cr.elements[-1])
        cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
        for pos, c in stops[1:]:
            cr.elements.new(pos).color = (*c, 1)
        self.bg.inputs[1].default_value = power

    def grey(self, on, emission=0.0):
        for l in list(self.diff.inputs[0].links):
            self.nt.links.remove(l)
        if on:
            self.diff.inputs[0].default_value = (0.55, 0.55, 0.55, 1)
        else:
            self.nt.links.new(self.col, self.diff.inputs[0])
        self.nt.nodes["Power"].inputs[1].default_value = emission

    def bake(self, objs, px, n):
        img = bpy.data.images.new("light", px, px, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        self.node.image = img
        self.sc.cycles.samples = n
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.bake(type="DIFFUSE")
        a = np.zeros(px * px * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        return a.reshape(px, px, 4)[::-1, :, :3]


def put_lights(defs, blue=False):
    out = []
    for i, q in enumerate(defs):
        l = bpy.data.lights.new("L%d" % i, q["kind"])
        l.energy = q["watts"]
        l.color = (0, 0, 1) if blue else lin(q["color"])
        if q["kind"] == "AREA":
            l.shape = "RECTANGLE"
            l.size, l.size_y = q["size"]
        else:
            l.shadow_soft_size = q.get("r", 0.3)
        if q["kind"] == "SPOT":
            l.spot_size = math.radians(q["angle"])
            l.spot_blend = q["soft"]
        o = bpy.data.objects.new("L%d" % i, l)
        bpy.context.scene.collection.objects.link(o)
        o.location = q["at"]
        if "to" in q:
            o.rotation_euler = (Vector(q["to"]) - Vector(q["at"])).to_track_quat("-Z", "Y").to_euler()
        out.append(o)
    return out


def sunlight():
    l = bpy.data.lights.new("Sun", "SUN")
    l.energy = math.pi
    l.color = (1, 0, 0)
    l.angle = math.radians(2.0)
    o = bpy.data.objects.new("Sun", l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = SUN.to_track_quat("Z", "Y").to_euler()
    return o


# --- probes ------------------------------------------------------------------------------------------------------------------------------------------
DIRS = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0))]      # x+ x- y+ y- z+ z- as the game counts them


def probe_grid(pl):
    xs = [v for a in pl.areas.values() for v in (a["from"][0], a["to"][0])]
    ys = [v for a in pl.areas.values() for v in (a["from"][1], a["to"][1])]
    x0, y0 = math.floor(min(xs)) - 1.0, math.floor(min(ys)) - 1.0
    return x0, y0, int(math.ceil((max(xs) + 1 - x0) / STEP)) + 1, int(math.ceil((max(ys) + 1 - y0) / STEP)) + 1


def make_probes(pl, areas, mat):
    x0, y0, nx, ny = probe_grid(pl)
    lv = LEVELS[pl.name]
    want = []
    for iz, z in enumerate(lv):
        for iy in range(ny):
            for ix in range(nx):
                x, y = x0 + ix * STEP, y0 + iy * STEP
                for a in areas:
                    q = pl.areas[a]
                    if q["from"][0] - STEP <= x <= q["to"][0] + STEP and q["from"][1] - STEP <= y <= q["to"][1] + STEP and q["from"][2] - 2 <= z <= q["to"][2] + 6:
                        want.append((ix, iy, iz, x, y, z))
                        break
    px = 64
    while (px // 3) ** 2 < len(want) * 6:
        px *= 2 if px < 1024 else 1
        px += 256 if px >= 1024 else 0
    row = px // 3
    n = len(want) * 6
    verts, uvs = np.zeros((n * 4, 3), np.float32), np.zeros((n * 4, 2), np.float32)
    k = 0
    for _, _, _, x, y, z in want:
        for d in DIRS:
            a = Vector((0, 0, 1)) if abs(d.z) < 0.5 else Vector((1, 0, 0))
            s = a.cross(d).normalized()
            t = d.cross(s)
            c = Vector((x, y, z)) + d * 0.10
            cx, cy = (k % row) * 3 / px, (k // row) * 3 / px
            for j, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                verts[k * 4 + j] = c + (s * u + t * v) * 0.09
                uvs[k * 4 + j] = (cx + (0.05 + (u + 1) * 1.45) / px, cy + (0.05 + (v + 1) * 1.45) / px)
            k += 1
    me = bpy.data.meshes.new("probes")
    me.from_pydata(verts.tolist(), [], (np.arange(n * 4).reshape(-1, 4)).tolist())
    me.uv_layers.new(name="light")
    set_uv(me, "light", uvs.astype(np.float64))
    me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    c = np.tile(np.array([0.5, 0.5, 0.5, 0.0], np.float32), n * 4)
    me.color_attributes["Color"].data.foreach_set("color", c)
    ob = bpy.data.objects.new("probes", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ghost(ob)
    ob.visible_camera = False
    return ob, want, px


def read_probes(a, count, px):
    row = px // 3
    k = np.arange(count * 6)
    x, y = (k % row) * 3, (k // row) * 3
    a = a[::-1]                                                   # rows run up again, like the UVs
    s = sum(a[y + j, x + i] for i in range(3) for j in range(3)) / 9.0
    return s.reshape(count, 6, 3)


# --- export ------------------------------------------------------------------------------------------------------------------------------------------------
def finish(ob, out, scale):
    me = ob.data
    nor = eyes_of(ob, out)
    if scale != 1.0:
        k = kinds(me)
        eye = np.repeat(k == EYE, 1)
        for i in np.nonzero(eye)[0]:
            p = me.polygons[i]
            out[p.loop_start:p.loop_start + p.loop_total, 0] *= scale
    set_uv(me, "light", out)
    me.uv_layers.remove(me.uv_layers["aux"])
    dress_up(me, nor, scale)


def finish_glow(ob, scale):
    me = ob.data
    pat, aux = get_uv(me, "pattern"), get_uv(me, "aux")
    halo = aux[:, 1] >= HALO - 0.5
    pat[:, 0] *= scale
    pat[halo, 1] *= scale
    set_uv(me, "pattern", pat)
    ax = np.zeros(len(me.loops) * 3, dtype=np.float32)
    me.attributes["axis"].data.foreach_get("vector", ax)
    me.uv_layers["aux"].name = "light"
    dress_up(me, ax.reshape(-1, 3), scale)


def bare(ob):
    """No baked light: everything but lamps and eyes says so."""
    me = ob.data
    out = get_uv(me, "aux")
    tot = np.zeros(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_total", tot)
    out[np.repeat(ints(me), tot) != 2] = (-0.5, -0.5)
    me.uv_layers.new(name="light")
    return out


def extras():
    """What the module says about its pieces (RIG), and what moves by itself (AMBIENT), for the game."""
    q = dict(getattr(mod, "RIG", {}))
    if hasattr(mod, "AMBIENT"):
        q["ambient"] = mod.AMBIENT
    if q:
        json.dump(q, open(os.path.join(OUT, called + ".json"), "w"), separators=(",", ":"))


def dress_up(me, nor, scale):
    c = colours(me)
    c[:, :3] = np.sqrt(np.clip(c[:, :3], 0, 1))
    me.color_attributes["Color"].data.foreach_set("color", c.reshape(-1))
    if scale != 1.0:
        co = np.zeros(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        me.vertices.foreach_set("co", co * scale)
        me.update()
    if nor is not None:
        me.normals_split_custom_set(nor.tolist())
    me.uv_layers.active = me.uv_layers["pattern"]
    me.uv_layers["pattern"].active_render = True
    for q in ("edge", "axis"):
        if q in me.attributes:
            me.attributes.remove(me.attributes[q])


def export(obs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_materials="PLACEHOLDER", export_vertex_color="ACTIVE",
                              export_animations=False, export_skins=False, export_morph=False, export_extras=False, export_cameras=False, export_lights=False)


def tris(obs):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)


SKY = ((0.0, (0, 0, 0)), (0.47, (0, 0.10, 0)), (0.53, (0, 0.45, 0)), (0.64, (0, 0.85, 0)), (1.0, (0, 1.25, 0)))

# =============================================================================================================================================
sc = reset()
mat = scrap_material(emission=0.0)

if mode == "place":
    pl, areas = plan.SETS[name]
    objs, glows, weights = [], [], []
    for cname, fn, weight in mod.CHUNKS:
        ob, gl = raise_piece(fn, cname)
        objs.append(ob)
        weights.append(weight)
        if gl:
            gl.hide_render = True
            glows.append(gl)
    note("built %d chunks, %d tris" % (len(objs), tris(objs)))
    near_by = []
    other = {"night_a": "night_b", "night_b": "night_a", "night_c": "night_d", "night_d": "night_c"}[name]
    if "alone" not in flags and os.path.exists(os.path.join(HERE, other + ".py")):
        for cname, fn, _ in importlib.import_module(other).CHUNKS:
            ob, gl = raise_piece(fn, "next~" + cname)
            if gl:
                bpy.data.objects.remove(gl)
            near_by.append(ob)
        note("and the neighbours, %d tris" % tris(near_by))
    if "raw" in flags:
        for ob in list(objs):
            k = kinds(ob.data)
            tw = split(ob, k != PRINT, ob.name + "__print") if (k == PRINT).any() else None
            for o in (ob, tw):
                if o:
                    finish(o, bare(o), 1.0)
            if tw:
                objs.append(tw)
        for g in glows:
            finish_glow(g, 1.0)
        export(objs + glows, os.path.join(OUT, name + ".glb"))
        note("RAW %s: %d tris" % (name, tris(objs)))
        sys.exit()
    # what nobody sees goes, but it goes on throwing shadows
    st = stands(pl, 2.0)
    eyes = np.concatenate([st + (0, 0, h) for h in (1.4, 2.62, 4.4)])
    dark = []
    dens = []
    for ob, weight, near in zip(objs, weights, look_at(objs, near_by, eyes)):
        near = lenders(ob.data, near)
        keep = np.isfinite(near)
        total = len(keep)
        ob["near"] = 1
        me = ob.data
        a = me.attributes.new("near", "FLOAT", "FACE")
        a.data.foreach_set("value", np.where(keep, near, 0).astype(np.float32))
        tw = split(ob, keep, ob.name + "~unseen")
        if tw:
            dark.append(tw)
        note("%-16s %6d faces, %5.1f%% seen, %d tris left" % (ob.name, total, 100 * keep.mean(), tris([ob])))
    every = []
    for ob, weight in zip(list(objs), weights):
        pr = kinds(ob.data) == PRINT
        tw = split(ob, ~pr, ob.name + "__print") if pr.any() else None
        for o in (ob, tw):
            if o:
                d = np.zeros(len(o.data.polygons), dtype=np.float32)
                o.data.attributes["near"].data.foreach_get("value", d)
                o.data.attributes.remove(o.data.attributes["near"])
                dens.append(weight * np.clip(7.0 / (d + 3.0), 0.16, 1.0))
                every.append(o)
        if tw:
            ghost(tw)
    for o in every + dark + near_by:
        o.data.materials.clear()
        o.data.materials.append(mat)
    for o in dark + near_by:                                         # nor do prints that fell away cast shadows
        k = kinds(o.data)
        if (k == PRINT).any():
            tw = split(o, k != PRINT, "gone")
            bpy.data.objects.remove(tw)
    final = unwrap(every, dens, 0.001)
    note("unwrapped")
    oven = Oven(mat)
    probes = make_probes(pl, areas, mat) if "noprobes" not in flags else None
    # 1: lamp, sky and alarms, on neutral board so they never mix
    sun = sunlight()
    al = put_lights(getattr(mod, "ALARMS", []), blue=True)
    oven.sky(SKY)
    oven.grey(True)
    np.save(os.path.join(RAW, name + "_key.npy"), oven.bake(every, size, samples).astype(np.float16))
    note("key")
    if probes:
        pk = read_probes(oven.bake([probes[0]], probes[2], samples * 2), len(probes[1]), probes[2])
        note("probes: %d, key" % len(probes[1]))
    # 2: the neon alone, bouncing off the real colours
    for o in al + [sun]:
        bpy.data.objects.remove(o)
    put_lights(getattr(mod, "LIGHTS", []))
    oven.sky(((0.0, (0, 0, 0)), (1.0, (0, 0, 0))), 0.0)
    oven.grey(False, getattr(mod, "NEON_POWER", 7.0))
    np.save(os.path.join(RAW, name + "_neon.npy"), oven.bake(every, size, samples * 2).astype(np.float16))
    note("neon")
    if probes:
        pn = read_probes(oven.bake([probes[0]], probes[2], samples * 4), len(probes[1]), probes[2])
        x0, y0, nx, ny = probe_grid(pl)
        np.savez_compressed(os.path.join(RAW, name + "_probes.npz"), at=np.array([q[:3] for q in probes[1]], np.int32), key=pk, neon=pn, grid=np.array([x0, y0, STEP, nx, ny]), levels=np.array(LEVELS[pl.name]))
        note("probes: neon")
    for ob, out in zip(every, final):
        finish(ob, out, 1.0)
    for g in glows:
        finish_glow(g, 1.0)
    export(every + glows, os.path.join(OUT, name + ".glb"))
    note("DONE %s: %d chunks, %d tris, %.1f MB" % (name, len(objs), tris(every + glows), os.path.getsize(os.path.join(OUT, name + ".glb")) / 1e6))

else:
    scale = getattr(mod, "SCALE", 1.0)
    objs, glows, weights = [], [], []
    x = 0.0
    called = name if "x" not in flags else name + "_x"               # the movable things of a place live in the same module
    for pname, fn, weight in mod.PROPS:
        ob, gl = raise_piece(fn, pname)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        k = kinds(ob.data)
        pr = split(ob, k != PRINT, pname + "__print") if (k == PRINT).any() else None
        b = [Vector(c) for c in ob.bound_box]
        lo, hi = [min(v[i] for v in b) for i in range(3)], [max(v[i] for v in b) for i in range(3)]
        span = max(hi[i] - lo[i] for i in range(3))
        ob.location = (x - lo[0], 0, 0)
        x += hi[0] - lo[0] + max(6.0, span * 1.8)
        for o in (ob, pr):
            if o:
                o.location = ob.location
                objs.append(o)
                weights.append(np.full(len(o.data.polygons), weight * max(span, 1.0) ** -0.45))
        if pr:
            ghost(pr)
        if gl:
            gl.hide_render = True
            glows.append(gl)
    note("built %d pieces, %d tris" % (len(mod.PROPS), tris(objs)))
    if "raw" in flags:
        for ob in objs:
            ob.location = (0, 0, 0)
            finish(ob, bare(ob), scale)
        for g in glows:
            finish_glow(g, scale)
        export(objs + glows, os.path.join(OUT, called + ".glb"))
        extras()
        note("RAW", called)
        sys.exit()
    final = unwrap(objs, weights, 0.001)
    oven = Oven(mat)
    oven.sky(((0.0, (1, 0, 1.6)), (0.47, (1, 0, 0.35)), (0.53, (1, 0.35, 0)), (1.0, (1, 1.6, 0))))
    oven.grey(True)
    np.save(os.path.join(RAW, called + "_key.npy"), oven.bake(objs, size, samples).astype(np.float16))
    note("key")
    oven.sky(((0.0, (0, 0, 0)), (1.0, (0, 0, 0))), 0.0)
    oven.grey(False, getattr(mod, "NEON_POWER", 7.0))
    np.save(os.path.join(RAW, called + "_neon.npy"), oven.bake(objs, size, samples * 2).astype(np.float16))
    note("neon")
    for ob, out in zip(objs, final):
        ob.location = (0, 0, 0)
        finish(ob, out, scale)
    for g in glows:
        finish_glow(g, scale)
    export(objs + glows, os.path.join(OUT, called + ".glb"))
    extras()
    note("DONE %s: %d pieces, %d tris, %.1f MB" % (called, len(mod.PROPS), tris(objs + glows), os.path.getsize(os.path.join(OUT, called + ".glb")) / 1e6))
