"""Papercraft kit: everything in the game's worlds is cut, folded and rolled from these few shapes.

Blender axes while modelling: X right, Z up, the audience sits at -Y. The glTF exporter turns that into
Godot's X right, Y up, audience at +Z.

Every face carries
  * a flat paper colour       (colour attribute "Color", rgb)
  * a print pattern index     (colour attribute "Color", alpha = index / 32): newsprint, ruled lines, ...
  * pattern UVs in metres     (UV map "pattern")
  * light atlas UVs           (UV map "light", unwrapped later)
Cut edges are always the white core of the sheet: that edge is the look of this game.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

CORE = "#fffdf6"      # the inside of a sheet of paper
T = 0.05              # default sheet thickness in metres

# Print patterns, shared with shaders/paper.gdshaderinc and tools/make_textures.py
PLAIN, RULED, GRID, NEWS, HALFTONE, CORRUGATED, KRAFT, SEIGAIHA, ASANOHA, BLUE_GRID, STARS, WOOD, SHEET, CHECK, WINDOW, TAPE = range(16)


def lin(hexcol):
    """sRGB hex to linear rgb, which is what glTF vertex colours are."""
    h = hexcol.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def shade(hexcol, f):
    """Lighter (f > 1) or darker (f < 1) version of a paper colour, still hex."""
    h = hexcol.lstrip("#")
    v = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    v = [c * f if f <= 1 else 255 - (255 - c) / f for c in v]
    return "#%02x%02x%02x" % tuple(int(max(0, min(255, round(c)))) for c in v)


def mix(a, b, t):
    pa, pb = a.lstrip("#"), b.lstrip("#")
    v = [int(pa[i:i + 2], 16) * (1 - t) + int(pb[i:i + 2], 16) * t for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(round(c)) for c in v)


class Piece:
    """A growing mesh. Methods return self so shapes chain; at() and friends move only what was added last."""

    def __init__(self, seed=1):
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("Color")
        self.uv = self.bm.loops.layers.uv.new("pattern")
        self.rng = random.Random(seed)
        self.last = []

    # --- low level ---------------------------------------------------------------------------
    def _paint(self, faces, color, pattern=PLAIN, scale=1.0, axes=None):
        c = lin(color)
        rgba = (c[0], c[1], c[2], pattern / 32.0)
        for f in faces:
            n = f.normal
            for l in f.loops:
                l[self.col] = rgba
                p = l.vert.co
                if axes == "xz" or (axes is None and abs(n.y) >= max(abs(n.x), abs(n.z))):
                    l[self.uv].uv = (p.x * scale, p.z * scale)
                elif axes == "yz" or (axes is None and abs(n.x) >= abs(n.z)):
                    l[self.uv].uv = (p.y * scale, p.z * scale)
                else:
                    l[self.uv].uv = (p.x * scale, p.y * scale)

    def _begin(self):
        return set(self.bm.verts)

    def _end(self, before):
        self.last = [v for v in self.bm.verts if v not in before]
        return self

    # --- moving the last thing added ------------------------------------------------------------
    def move(self, x=0, y=0, z=0):
        bmesh.ops.translate(self.bm, verts=self.last, vec=(x, y, z))
        return self

    def turn(self, deg, axis="Z", about=(0, 0, 0)):
        bmesh.ops.rotate(self.bm, verts=self.last, cent=about, matrix=Matrix.Rotation(math.radians(deg), 3, axis))
        return self

    def size(self, sx=1, sy=1, sz=1, about=(0, 0, 0)):
        c = Vector(about)
        for v in self.last:
            d = v.co - c
            v.co = c + Vector((d.x * sx, d.y * sy, d.z * sz))
        return self

    def warp(self, fn):
        for v in self.last:
            v.co = Vector(fn(v.co.x, v.co.y, v.co.z))
        return self

    def wobble(self, amount=0.01):
        """Nobody cuts perfectly straight."""
        for v in self.last:
            v.co += Vector((self.rng.uniform(-1, 1), self.rng.uniform(-1, 1) * 0.3, self.rng.uniform(-1, 1))) * amount
        return self

    # --- shapes -------------------------------------------------------------------------------------
    def sheet(self, outline, color, back=None, t=T, holes=(), pattern=PLAIN, scale=1.0, core=CORE, bend=None, sub=0.0):
        """A cut sheet standing upright in the XZ plane, facing the audience. bend(x, z) -> y offset."""
        before = self._begin()
        loops = [outline] + list(holes)
        edges = []
        for pts in loops:
            vs = [self.bm.verts.new((p[0], 0, p[1])) for p in pts]
            edges += [self.bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        res = bmesh.ops.triangle_fill(self.bm, use_beauty=True, use_dissolve=False, edges=edges, normal=(0, -1, 0))
        faces = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
        if holes:
            faces = self._drop_holes(faces, holes)
        if sub > 0:
            self._grid_cut(faces, sub)
            faces = [f for f in self.bm.faces if all(v not in before for v in f.verts)]
        for f in faces:
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
        ext = bmesh.ops.extrude_face_region(self.bm, geom=faces, use_keep_orig=True)
        new_faces = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMFace)]
        new_verts = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(self.bm, verts=new_verts, vec=(0, t, 0))
        mine = [f for f in self.bm.faces if all(v not in before for v in f.verts)]
        fset, bset = set(faces), set(new_faces)
        for f in new_faces:
            f.normal_update()
            if f.normal.y < 0:
                f.normal_flip()
        sides = [f for f in mine if f not in fset and f not in bset]
        for f in mine:
            f.normal_update()
        bmesh.ops.recalc_face_normals(self.bm, faces=mine)
        self._paint(fset, color, pattern, scale, "xz")
        self._paint(bset, back or color, pattern, scale, "xz")
        self._paint(sides, core)
        self._end(before)
        if bend:
            for v in self.last:
                v.co.y += bend(v.co.x, v.co.z)
        return self

    def _drop_holes(self, faces, holes):
        def inside(pt, poly):
            x, z = pt
            hit = False
            for i in range(len(poly)):
                x1, z1 = poly[i][0], poly[i][1]
                x2, z2 = poly[(i + 1) % len(poly)][0], poly[(i + 1) % len(poly)][1]
                if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
                    hit = not hit
            return hit
        keep, drop = [], []
        for f in faces:
            c = f.calc_center_median()
            (drop if any(inside((c.x, c.z), h) for h in holes) else keep).append(f)
        if drop:
            bmesh.ops.delete(self.bm, geom=drop, context="FACES_ONLY")
        return keep

    def _grid_cut(self, faces, step):
        verts = {v for f in faces for v in f.verts}
        xs = [v.co.x for v in verts]
        zs = [v.co.z for v in verts]
        for axis, lo, hi in ((0, min(xs), max(xs)), (2, min(zs), max(zs))):
            n = int((hi - lo) / step)
            for i in range(1, n + 1):
                p = [0, 0, 0]
                p[axis] = lo + (hi - lo) * i / (n + 1)
                nrm = [0, 0, 0]
                nrm[axis] = 1
                live = {v for v in verts if v.is_valid}
                geom = [f for f in self.bm.faces if all(v in live for v in f.verts)]
                geom += list({e for f in geom for e in f.edges}) + list({v for f in geom for v in f.verts})
                r = bmesh.ops.bisect_plane(self.bm, geom=geom, plane_co=p, plane_no=nrm)
                verts |= {g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)}
                verts |= {g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMVert)}

    def box(self, w, d, h, color, side=None, top=None, pattern=PLAIN, scale=1.0, taper=1.0):
        """Folded box standing on z = 0, centred on x and y. Fold lines stay sharp."""
        before = self._begin()
        x, y = w / 2, d / 2
        k = taper
        v = [self.bm.verts.new(p) for p in (
            (-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x * k, -y * k, h), (x * k, -y * k, h), (x * k, y * k, h), (-x * k, y * k, h))]
        front = self.bm.faces.new((v[0], v[1], v[5], v[4]))
        right = self.bm.faces.new((v[1], v[2], v[6], v[5]))
        backf = self.bm.faces.new((v[2], v[3], v[7], v[6]))
        left = self.bm.faces.new((v[3], v[0], v[4], v[7]))
        lid = self.bm.faces.new((v[4], v[5], v[6], v[7]))
        for f in (front, right, backf, left, lid):
            f.normal_update()
        self._paint((front, backf), color, pattern, scale)
        self._paint((right, left), side or shade(color, 0.86), pattern, scale)
        self._paint((lid,), top or shade(color, 1.25), PLAIN, scale)
        return self._end(before)

    def roof(self, w, d, h, color, over=0.25, t=0.06, pattern=PLAIN, scale=1.0):
        """Folded gable roof, ridge along Y, white fold edge."""
        before = self._begin()
        x, y = w / 2 + over, d / 2 + over
        drop = over * h / (w / 2)
        prof = [(-x, -drop), (0, h), (x, -drop), (x, -drop - t * 1.3), (0, h - t * 1.6), (-x, -drop - t * 1.3)]
        a = [self.bm.verts.new((p[0], -y, p[1])) for p in prof]
        b = [self.bm.verts.new((p[0], y, p[1])) for p in prof]
        quads = []
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            quads.append(self.bm.faces.new((a[i], b[i], b[j], a[j])))
        ends = [self.bm.faces.new((a[0], a[1], a[4], a[5])), self.bm.faces.new((a[1], a[2], a[3], a[4])),
                self.bm.faces.new((b[5], b[4], b[1], b[0])), self.bm.faces.new((b[4], b[3], b[2], b[1]))]
        bmesh.ops.recalc_face_normals(self.bm, faces=quads + ends)
        self._paint(quads[:2], color, pattern, scale, "yz")
        self._paint(quads[3:5], shade(color, 0.7))
        self._paint([quads[2], quads[5]] + ends, CORE)
        return self._end(before)

    def cone(self, r, h, color, n=10, r2=0.0, base=False, pattern=PLAIN, scale=1.0, two_tone=0.0, fringe=0.0):
        """Rolled cone or tube standing on z = 0. two_tone alternates facets like a folded fan."""
        before = self._begin()
        ring = []
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            z = -fringe if (fringe and i % 2) else 0.0
            ring.append(self.bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        faces = []
        if r2 <= 0:
            tip = self.bm.verts.new((0, 0, h))
            for i in range(n):
                faces.append(self.bm.faces.new((ring[i], ring[(i + 1) % n], tip)))
        else:
            top = [self.bm.verts.new((math.cos(math.tau * (i + 0.5) / n) * r2, math.sin(math.tau * (i + 0.5) / n) * r2, h)) for i in range(n)]
            for i in range(n):
                j = (i + 1) % n
                faces.append(self.bm.faces.new((ring[i], ring[j], top[j], top[i])))
            lid = self.bm.faces.new(top)
            lid.normal_update()
            self._paint((lid,), shade(color, 1.2))
        for i, f in enumerate(faces):
            f.normal_update()
            self._paint((f,), shade(color, 1 - two_tone) if i % 2 else color, pattern, scale)
        if base:
            f = self.bm.faces.new(list(reversed(ring)))
            f.normal_update()
            self._paint((f,), shade(color, 0.7))
        return self._end(before)

    def tube(self, r, h, color, n=10, **kw):
        return self.cone(r, h, color, n=n, r2=r, **kw)

    def ball(self, r, color, n=12, rings=8, pattern=PLAIN, scale=1.0, two_tone=0.0, squash=1.0):
        """Papier-mache ball, or a paper lantern when two_tone is set."""
        before = self._begin()
        rows = []
        for j in range(rings + 1):
            p = math.pi * j / rings
            if j in (0, rings):
                rows.append([self.bm.verts.new((0, 0, r * math.cos(p) * squash))])
            else:
                rows.append([self.bm.verts.new((math.cos(math.tau * i / n) * r * math.sin(p), math.sin(math.tau * i / n) * r * math.sin(p), r * math.cos(p) * squash)) for i in range(n)])
        for j in range(rings):
            for i in range(n):
                k = (i + 1) % n
                a, b = rows[j], rows[j + 1]
                if len(a) == 1:
                    f = self.bm.faces.new((a[0], b[i], b[k]))
                elif len(b) == 1:
                    f = self.bm.faces.new((a[i], b[0], a[k]))
                else:
                    f = self.bm.faces.new((a[i], b[i], b[k], a[k]))
                f.normal_update()
                self._paint((f,), shade(color, 1 - two_tone) if i % 2 else color, pattern, scale)
        return self._end(before)

    def strip(self, pts, width, color, t=0.03, back=None, pattern=PLAIN, scale=1.0):
        """A folded strip of paper: a polyline in XZ, `width` deep along Y. Tape, ribbons, accordions."""
        before = self._begin()
        w = width / 2
        out = []
        for i, p in enumerate(pts):
            a = Vector(pts[max(i - 1, 0)])
            b = Vector(pts[min(i + 1, len(pts) - 1)])
            d = (b - a).normalized()
            nrm = Vector((-d.y, d.x)) * t
            q = Vector(p)
            out.append([self.bm.verts.new((q.x, -w, q.y)), self.bm.verts.new((q.x, w, q.y)),
                        self.bm.verts.new((q.x + nrm.x, -w, q.y + nrm.y)), self.bm.verts.new((q.x + nrm.x, w, q.y + nrm.y))])
        top, bot, side = [], [], []
        for a, b in zip(out, out[1:]):
            top.append(self.bm.faces.new((a[2], b[2], b[3], a[3])))
            bot.append(self.bm.faces.new((a[0], a[1], b[1], b[0])))
            side.append(self.bm.faces.new((a[0], b[0], b[2], a[2])))
            side.append(self.bm.faces.new((a[1], a[3], b[3], b[1])))
        side.append(self.bm.faces.new((out[0][0], out[0][2], out[0][3], out[0][1])))
        side.append(self.bm.faces.new((out[-1][0], out[-1][1], out[-1][3], out[-1][2])))
        bmesh.ops.recalc_face_normals(self.bm, faces=top + bot + side)
        self._paint(top, color, pattern, scale)
        self._paint(bot, back or shade(color, 0.85), pattern, scale)
        self._paint(side, CORE)
        return self._end(before)

    def stick(self, a, b, r, color, n=6):
        """A rolled paper stick between two points in space."""
        a, b = Vector(a), Vector(b)
        d = b - a
        self.cone(r, d.length, color, n=n, r2=r * 0.92)
        q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
        bmesh.ops.rotate(self.bm, verts=self.last, cent=(0, 0, 0), matrix=q)
        bmesh.ops.translate(self.bm, verts=self.last, vec=a)
        return self

    def text(self, body, size, color, t=0.04, font="Shrikhand-Regular", x=0.0, z=0.0, res=3):
        """Letters cut from paper, centred on x, standing on z."""
        cu = bpy.data.curves.new("txt", "FONT")
        cu.body = body
        cu.size = size
        cu.extrude = t / 2
        cu.resolution_u = res
        cu.align_x = "CENTER"
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "fonts", font + ".ttf")
        cu.font = bpy.data.fonts.load(path, check_existing=True)
        ob = bpy.data.objects.new("txt", cu)
        bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob)
        before = self._begin()
        fb = set(self.bm.faces)
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self._end(before)
        for v in self.last:   # font lies in XY: stand it up, facing -Y
            v.co = Vector((v.co.x + x, -v.co.z, v.co.y + z))
        faces = [f for f in self.bm.faces if f not in fb]
        for f in faces:
            f.normal_update()
        front = [f for f in faces if abs(f.normal.y) > 0.9]
        self._paint(front, color)
        self._paint([f for f in faces if abs(f.normal.y) <= 0.9], CORE)
        return self

    def add(self, other, x=0, y=0, z=0, s=1.0, rz=0.0, mirror=False):
        """Glue a copy of another piece on."""
        me = bpy.data.meshes.new("tmp")
        other.bm.to_mesh(me)
        before = self._begin()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self._end(before)
        if mirror:
            for v in self.last:
                v.co.x = -v.co.x
            bmesh.ops.reverse_faces(self.bm, faces=list({f for v in self.last for f in v.link_faces}))
        return self.size(s, s, s).turn(rz, "Z").move(x, y, z)

    # --- finish ----------------------------------------------------------------------------------------
    def build(self, name, weight=1.0, cull=True):
        """cull drops faces the audience can never see: half the atlas, half the triangles."""
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        if cull:
            gone = [f for f in self.bm.faces if f.normal.y > 0.55]
            bmesh.ops.delete(self.bm, geom=gone, context="FACES")
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 4])
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob["weight"] = weight
        for p in me.polygons:
            p.use_smooth = False
        me.color_attributes.active_color = me.color_attributes["Color"]
        me.color_attributes.render_color_index = me.color_attributes.find("Color")
        return ob


# --- outlines --------------------------------------------------------------------------------------------
def rect(w, h, x=0.0, z=0.0):
    return [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)]


def circle(r, n=24, cx=0.0, cz=0.0, a0=0.0, sq=1.0):
    return [(cx + math.cos(a0 + math.tau * i / n) * r, cz + math.sin(a0 + math.tau * i / n) * r * sq) for i in range(n)]


def scallop(r, bumps, depth, per=5, cx=0.0, cz=0.0, rng=None, sq=1.0):
    """Cloudy, leafy edge: a ring of round bumps."""
    pts = []
    n = bumps * per
    jit = [1 + (rng.uniform(-0.10, 0.10) if rng else 0) for _ in range(bumps)]
    for i in range(n):
        a = math.tau * i / n
        b = i / per
        k = abs(math.sin(math.pi * b))
        rr = (r + depth * (k - 0.5)) * jit[int(b) % bumps]
        pts.append((cx + math.cos(a) * rr, cz + math.sin(a) * rr * sq))
    return pts


def star(r1, r2, n=5, cx=0.0, cz=0.0, a0=math.pi / 2):
    return [(cx + math.cos(a0 + math.pi * i / n) * (r1 if i % 2 == 0 else r2), cz + math.sin(a0 + math.pi * i / n) * (r1 if i % 2 == 0 else r2)) for i in range(2 * n)]


def smooth(pts, times=2):
    """Chaikin: turns a few control points into a scissor-cut curve."""
    for _ in range(times):
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            out.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            out.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        pts = out
    return pts


def torn(pts, rng, amount=0.05, step=0.18):
    """Rough up an outline the way tearing does."""
    out = []
    n = len(pts)
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
        d = b - a
        k = max(1, int(d.length / step))
        nrm = Vector((-d.y, d.x)).normalized() if d.length > 0 else Vector((0, 0))
        for j in range(k):
            p = a + d * (j / k)
            if j or True:
                p = p + nrm * rng.uniform(-amount, amount)
            out.append((p.x, p.y))
    return out


# --- scene ---------------------------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "AUTO"
    sc.view_settings.view_transform = "Standard"
    return sc


def paper_material(name="Paper", grain=True):
    """Vertex-coloured paper for baking and for stills."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfDiffuse")
    col = nt.nodes.new("ShaderNodeVertexColor")
    col.layer_name = "Color"
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    nt.links.new(col.outputs[0], bsdf.inputs[0])
    if grain:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 28.0
        nz.inputs["Detail"].default_value = 8.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.10
        bump.inputs["Distance"].default_value = 0.02
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m


def daylight(sun_dir=(-0.55, -0.75, 1.0), sun=3.0, sun_col="#fff1d8", sky_col="#bcd4ff", sky=0.75, soft=9.0):
    sc = bpy.context.scene
    l = bpy.data.lights.new("Sun", "SUN")
    l.energy = sun
    l.color = lin(sun_col)
    l.angle = math.radians(soft)
    o = bpy.data.objects.new("Sun", l)
    sc.collection.objects.link(o)
    o.rotation_euler = Vector(sun_dir).to_track_quat("Z", "Y").to_euler()
    w = bpy.data.worlds.new("Sky")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*lin(sky_col), 1)
    bg.inputs[1].default_value = sky
    return o


def camera(loc, look, lens=50, ortho=None):
    sc = bpy.context.scene
    c = bpy.data.cameras.new("Cam")
    o = bpy.data.objects.new("Cam", c)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.lens = lens
    if ortho:
        c.type = "ORTHO"
        c.ortho_scale = ortho
    sc.camera = o
    return o


def still(path, w, h, samples=48, transparent=False, denoise=True):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.cycles.use_denoising = denoise
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
