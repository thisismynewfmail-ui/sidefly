"""Portrait studio: the same scraps with real textures, lit and rendered by Cycles. For icons, panels, the Moon, the title."""
import os
import subprocess

import numpy as np

from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "game", "assets", "tex")
TMP = os.path.join(HERE, "out", "tiles")
_mats = {}


def tiles():
    """Cut the material sheets into single tiles Blender can repeat (needs PIL, which Blender does not have)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    subprocess.run(["python3", os.path.join(HERE, "..", "tools", "cut_tiles.py")], check=True, env=env)


def material(m, power=6.0):
    if (m, power) in _mats:
        return _mats[(m, power)]
    mat = bpy.data.materials.new("beauty%d" % m)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, bs, col = N("ShaderNodeOutputMaterial"), N("ShaderNodeBsdfPrincipled"), N("ShaderNodeVertexColor")
    col.layer_name = "Color"
    L(bs.outputs[0], out.inputs[0])
    uv = N("ShaderNodeUVMap")
    uv.uv_map = "pattern"

    def tex(path, color):
        t = N("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path, check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if color else "Non-Color"
        L(uv.outputs[0], t.inputs[0])
        return t
    if m < 16:
        a, d, g = tex(os.path.join(TMP, "a_%d.png" % m), True), tex(os.path.join(TMP, "d_%d.png" % m), False), tex(os.path.join(TMP, "gloss_%d.png" % m), False)
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        L(col.outputs[0], mx.inputs[6])
        L(a.outputs[0], mx.inputs[7])
        ink = tex(os.path.join(TMP, "ink_%d.png" % m), False)
        mk = N("ShaderNodeMix")
        mk.data_type = "RGBA"
        L(ink.outputs[0], mk.inputs[0])
        L(mx.outputs[2], mk.inputs[6])
        mk.inputs[7].default_value = (0.84, 0.79, 0.68, 1)
        L(mk.outputs[2], bs.inputs["Base Color"])
        nm = N("ShaderNodeNormalMap")
        nm.uv_map = "pattern"
        nm.inputs[0].default_value = 1.6
        L(d.outputs[0], nm.inputs[1])
        L(nm.outputs[0], bs.inputs["Normal"])
        inv = N("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        L(g.outputs[0], inv.inputs[1])
        L(inv.outputs[0], bs.inputs["Roughness"])
        if m in (TIN, FOIL):
            bs.inputs["Metallic"].default_value = 0.92
        if m == PLASTIC:
            bs.inputs["Coat Weight"].default_value = 0.6
            bs.inputs["Coat Roughness"].default_value = 0.12
        if m in (PAPER, KNIT, DENIM, TARTAN):
            bs.inputs["Sheen Weight"].default_value = 0.25
    elif m == PRINT:
        t = tex(os.path.join(TMP, "decals.png"), True)
        tr = N("ShaderNodeBsdfTransparent")
        ms = N("ShaderNodeMixShader")
        L(t.outputs[0], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.6
        L(t.outputs[1], ms.inputs[0])
        L(tr.outputs[0], ms.inputs[1])
        L(bs.outputs[0], ms.inputs[2])
        L(ms.outputs[0], out.inputs[0])
    elif m == EYE:                                                     # uv = position on the ball
        sep = N("ShaderNodeSeparateXYZ")
        ln = N("ShaderNodeVectorMath")
        ln.operation = "DISTANCE"
        ln.inputs[1].default_value = (0.12, 0.05, 0)
        L(uv.outputs[0], ln.inputs[0])
        rmp = N("ShaderNodeValToRGB")
        rmp.color_ramp.interpolation = "CONSTANT"
        e = rmp.color_ramp.elements
        e[0].position, e[0].color = 0.0, (0.01, 0.01, 0.012, 1)
        e[1].position, e[1].color = 0.20, (1, 1, 1, 1)
        w = e.new(0.44)
        w.color = (0.0, 0.0, 0.0, 1)
        L(ln.outputs["Value"], rmp.inputs[0])
        white = N("ShaderNodeMath")
        white.operation = "GREATER_THAN"
        white.inputs[1].default_value = 0.44
        L(ln.outputs["Value"], white.inputs[0])
        mu = N("ShaderNodeMix")
        mu.data_type = "RGBA"
        mu.blend_type = "MULTIPLY"
        mu.inputs[0].default_value = 1.0
        L(rmp.outputs[0], mu.inputs[6])
        L(col.outputs[0], mu.inputs[7])
        mw = N("ShaderNodeMix")
        mw.data_type = "RGBA"
        L(white.outputs[0], mw.inputs[0])
        L(mu.outputs[2], mw.inputs[6])
        mw.inputs[7].default_value = (0.86, 0.83, 0.76, 1)
        L(mw.outputs[2], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.08
        bs.inputs["Coat Weight"].default_value = 1.0
    elif m == GLASS:
        tr, gl, ms = N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeMixShader")
        gl.inputs[1].default_value = 0.05
        ms.inputs[0].default_value = 0.25
        L(col.outputs[0], tr.inputs[0])
        L(tr.outputs[0], ms.inputs[1])
        L(gl.outputs[0], ms.inputs[2])
        L(ms.outputs[0], out.inputs[0])
    else:                                                              # lights
        em = N("ShaderNodeEmission")
        L(col.outputs[0], em.inputs[0])
        em.inputs[1].default_value = power * {NEON: 1.0, PULSE: 0.55, WINDOW: 0.4, SCREEN: 0.5, LED: 0.5, EQ: 0.5}.get(m, 1.0)
        L(em.outputs[0], out.inputs[0])
    _mats[(m, power)] = mat
    return mat


def dress(ob, power=6.0):
    """Give every face of a finished piece its real material."""
    me = ob.data
    c = np.zeros(len(me.loops) * 4, dtype=np.float32)
    me.color_attributes["Color"].data.foreach_get("color", c)
    kind = np.round(c.reshape(-1, 4)[:, 3] * 32).astype(int)
    me.materials.clear()
    slot = {}
    for p in me.polygons:
        k = int(kind[p.loop_start])
        if k not in slot:
            slot[k] = len(me.materials)
            me.materials.append(material(k, power))
        p.material_index = slot[k]
    return ob


def studio(key=5.0, fill=0.55, warm="#ffe6c0", cool="#a9c8ff", soft=14.0, rim=0.0, rim_col="#9fd0ff"):
    """One strong lamp from the upper left, a cool sky, sometimes a light from behind."""
    sun = daylight(sun_dir=(-0.52, -0.74, 0.96), sun=key, sun_col=warm, sky_col=cool, sky=fill, soft=soft)
    if rim:
        l = bpy.data.lights.new("Rim", "SUN")
        l.energy = rim
        l.color = lin(rim_col)
        l.angle = math.radians(10)
        o = bpy.data.objects.new("Rim", l)
        bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = Vector((0.7, 0.5, 0.35)).to_track_quat("Z", "Y").to_euler()
    return sun
