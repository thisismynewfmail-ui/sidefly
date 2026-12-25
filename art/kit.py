"""The scrap kit: every building, creature and gadget in the city is cut, stacked, taped and bolted from these.

Blender axes while modelling: X right, Z up, the audience sits at -Y. The glTF exporter turns that into Godot's
X right, Y up, audience at +Z. One unit is one metre in the game; the plane is about 1.4 long.

Every face carries
  * its own colour               (colour attribute "Color", rgb, linear)
  * a material number            (same attribute, alpha = number / 32)
  * material UVs in metres       (UV map "pattern"), or 0..1 / -1..1 coordinates for screens and eyes
  * light atlas UVs              (UV map "light", made by bake.py)
Cut edges and glowing things stay out of the light atlas: the shader lights them by formula.
Glow cards (the soft light around a tube) are a second mesh, drawn additively.
"""
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

# tileable materials, same order as tools/make_materials.py
CARD, EDGE, PAPER, WOOD, DENIM, TARTAN, KNIT, TIN, FOIL, PLASTIC, PCB, BUBBLE, NEWS, STRIPE, TAPE, CORK = range(16)
# drawn by the shader
NEON, EYE, WINDOW, SCREEN, LED, EQ, GLASS, PRINT, PULSE = range(16, 25)
EMIT = (NEON, WINDOW, SCREEN, LED, EQ, PULSE)
OWN_LIGHT = EMIT + (EYE,)            # stay out of the light atlas

# how many metres of board one texture tile covers
METRES = {CARD: 8.0, EDGE: 1.0, PAPER: 5.0, WOOD: 5.0, DENIM: 6.0, TARTAN: 6.0, KNIT: 6.0, TIN: 6.0, FOIL: 7.0, PLASTIC: 8.0,
          PCB: 11.0, BUBBLE: 7.0, NEWS: 6.0, STRIPE: 6.0, TAPE: 5.0, CORK: 6.0, GLASS: 8.0}
FLUTES = 1.0 / 6.0                    # the cut-edge tile is 6 layer heights square

KRAFT, KRAFT2, KRAFT3, KRAFT4 = "#c49c56", "#a77f42", "#876230", "#694c26"
CORE = "#eac48e"                      # raw paper inside the board, seen on every cut
IRON, STEEL, BRASS, COPPER = "#5d6170", "#a9b0bf", "#c99a3f", "#b8683a"
RUBBER = "#22202b"
INK, WHITE, CREAM = "#17142b", "#f7f3ea", "#f0dfc0"
DECALS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "decals.json")))
PINK, CYAN, AMBER, LIME, VIOLET, REDN, BLUEN, ICE = "#ff2f8e", "#19e3ff", "#ffa51f", "#a8ff3a", "#9a4dff", "#ff3b30", "#2f7bff", "#d8f6ff"


def lin(hexcol):
    h = hexcol.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def shade(hexcol, f):
    h = hexcol.lstrip("#")
    v = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    v = [c * f if f <= 1 else 255 - (255 - c) / f for c in v]
    return "#%02x%02x%02x" % tuple(int(max(0, min(255, round(c)))) for c in v)


def mix(a, b, t):
    pa, pb = a.lstrip("#"), b.lstrip("#")
    v = [int(pa[i:i + 2], 16) * (1 - t) + int(pb[i:i + 2], 16) * t for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(round(c)) for c in v)


class Piece:
    """A growing mesh. Methods return self so calls chain; move() and friends act on what was added last."""

    def __init__(self, seed=1):
        self.rng = random.Random(seed)
        self.bm, self.col, self.uv, self.edge, self.aux = self._mesh()
        self.gm, self.gcol, self.guv, _, self.gaux = self._mesh()
        self.last = []
        self.glast = []

    @staticmethod
    def _mesh():
        bm = bmesh.new()
        bm.loops.layers.float_color.new("Color")
        bm.loops.layers.uv.new("pattern")
        bm.loops.layers.uv.new("aux")          # lights: (phase, how far along); eyes get theirs in bake.py
        bm.faces.layers.int.new("edge")        # 0 in the light atlas, 1 borrows light from the face it belongs to, 2 looks after itself
        return bm, bm.loops.layers.float_color["Color"], bm.loops.layers.uv["pattern"], bm.faces.layers.int["edge"], bm.loops.layers.uv["aux"]

    # --- low level --------------------------------------------------------------------------------
    def _paint(self, faces, color, mat=CARD, scale=1.0, axes=None, edge=False):
        c = lin(color)
        rgba = (c[0], c[1], c[2], mat / 32.0)
        scale = scale / METRES.get(mat, 1.0)
        for f in faces:
            f.normal_update()
            n = f.normal
            f[self.edge] = 2 if mat in OWN_LIGHT else (1 if edge else 0)
            for l in f.loops:
                l[self.col] = rgba
                p = l.vert.co
                if axes == "xz" or (axes is None and abs(n.y) >= max(abs(n.x), abs(n.z))):
                    l[self.uv].uv = (p.x * scale, p.z * scale)
                elif axes == "yz" or (axes is None and abs(n.x) >= abs(n.z)):
                    l[self.uv].uv = (p.y * scale, p.z * scale)
                else:
                    l[self.uv].uv = (p.x * scale, p.y * scale)

    def _face(self, vs, color, mat, uvs=None, edge=False):
        f = self.bm.faces.new(vs)
        c = lin(color)
        f[self.edge] = 2 if mat in OWN_LIGHT else (1 if edge else 0)
        for i, l in enumerate(f.loops):
            l[self.col] = (c[0], c[1], c[2], mat / 32.0)
            if uvs:
                l[self.uv].uv = uvs[i]
        return f

    def _begin(self):
        return set(self.bm.verts), set(self.gm.verts)

    def _end(self, before):
        self.last = [v for v in self.bm.verts if v not in before[0]]
        self.glast = [v for v in self.gm.verts if v not in before[1]]
        return self

    def mark(self):
        """Remember this moment; group(mark) then moves everything added since as one."""
        return self._begin()

    def group(self, before):
        return self._end(before)

    # --- moving the last thing added ------------------------------------------------------------------
    def warp(self, fn):
        for v in self.last + self.glast:
            v.co = Vector(fn(v.co.x, v.co.y, v.co.z))
        return self

    def move(self, x=0, y=0, z=0):
        d = Vector((x, y, z))
        for v in self.last + self.glast:
            v.co += d
        return self

    def turn(self, deg, axis="Z", about=(0, 0, 0)):
        m = Matrix.Rotation(math.radians(deg), 3, axis)
        c = Vector(about)
        for v in self.last + self.glast:
            v.co = c + m @ (v.co - c)
        return self

    def size(self, sx=1, sy=None, sz=None, about=(0, 0, 0)):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        c = Vector(about)
        for v in self.last + self.glast:
            d = v.co - c
            v.co = c + Vector((d.x * sx, d.y * sy, d.z * sz))
        return self

    def dent(self, amount=0.05):
        """Nothing in this city is quite straight."""
        r = self.rng
        for v in self.last:
            v.co += Vector((r.uniform(-1, 1), r.uniform(-1, 1) * 0.4, r.uniform(-1, 1))) * amount
        return self

    # --- boards --------------------------------------------------------------------------------------
    def sheet(self, outline, color=KRAFT, t=1.0, mat=CARD, scale=1.0, holes=(), edge_col=None, layers=1, back=False, bevel=None, side_mat=None, turned=False):
        """A board standing upright in XZ: front face at y = 0 towards the audience, t thick.

        The rim is pressed over a little (bevel) so it catches the light, and the cut side shows the flutes.
        turned lays the material sideways."""
        before = self._begin()
        if bevel is None:
            bevel = min(0.13, t * 0.22) if t >= 0.2 else 0.0
        front = []
        edges = []
        loops = [outline] + list(holes)
        guard = offset(outline, -bevel - 0.04) if holes else None
        for k, pts in enumerate(loops):
            q = offset(pts, -bevel if k == 0 else bevel) if bevel > 0 else pts
            if k:                                                # a door may stand on the edge of its wall: keep a thin threshold
                q = [p_ if _within(p_, guard) else _nearest(p_, guard) for p_ in q]
            vs = [self.bm.verts.new((p[0], 0, p[1])) for p in q]
            front.append(vs)
            edges += [self.bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        res = bmesh.ops.triangle_fill(self.bm, use_beauty=True, use_dissolve=False, edges=edges, normal=(0, -1, 0))
        faces = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
        if holes:
            faces = self._drop_holes(faces, [[(v.co.x, v.co.z) for v in f_] for f_ in front[1:]])
        for f in faces:
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
        self._paint(faces, color, mat, scale, "xz")
        if turned:
            for f in faces:
                for l in f.loops:
                    u = l[self.uv].uv
                    l[self.uv].uv = (u.y, u.x)
        if t > 0:
            card = mat == CARD
            ec = edge_col or (CORE if card else shade(color, 0.80))
            corr = t >= 0.22 and card and side_mat is None
            sm = side_mat if side_mat is not None else (EDGE if corr else (mat if not card else PAPER))
            rim = mix(color, CORE, 0.45) if card else shade(color, 1.22)
            for k, vs in enumerate(front):
                n = len(vs)
                pts = loops[k]
                area = sum(vs[i].co.x * vs[(i + 1) % n].co.z - vs[(i + 1) % n].co.x * vs[i].co.z for i in range(n))
                idx = list(range(n)) if (area > 0) == (k == 0) else list(range(n))[::-1]        # solid on the left
                inner = [vs[i] for i in idx]
                rim_v = [self.bm.verts.new((pts[i][0], bevel, pts[i][1])) for i in idx] if bevel > 0 else inner
                back_v = [self.bm.verts.new((v.co.x, t, v.co.z)) for v in rim_v]
                run = 0.0
                for i in range(n):
                    j = (i + 1) % n
                    l = (rim_v[j].co - rim_v[i].co).length
                    if bevel > 0:
                        self._face((inner[i], rim_v[i], rim_v[j], inner[j]), rim, mat if not card else PAPER, ((run, 0), (run, 0.1), (run + l, 0.1), (run + l, 0)), edge=True)
                    if corr:
                        k_ = layers / t * FLUTES
                        uv = ((run * k_, 0), (run * k_, layers * FLUTES), ((run + l) * k_, layers * FLUTES), ((run + l) * k_, 0))
                    else:
                        k_ = scale / METRES.get(sm, 1.0)
                        uv = ((run * k_, 0), (run * k_, t * k_), ((run + l) * k_, t * k_), ((run + l) * k_, 0))
                    self._face((rim_v[i], back_v[i], back_v[j], rim_v[j]), ec, sm, uv, edge=True)
                    run += l
                if back and k == 0 and not holes:
                    bv = back_v if area > 0 else back_v[::-1]
                    f = self.bm.faces.new(bv[::-1] if area > 0 else bv)
                    self._paint((f,), shade(color, 0.8), mat, scale, "xz")
        return self._end(before)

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

    def decal(self, outline, color, mat=PAPER, scale=1.0, y=-0.03):
        """Paint, paper or tape lying on a face at y."""
        self.sheet(outline, color, t=0, mat=mat, scale=scale)
        return self.move(0, y, 0)

    def printed(self, name, x, z, h, y=-0.03, deg=0.0, on=KRAFT, mat=PRINT, w=None):
        """Something from the sheet of printed scraps, h metres high, centred on x and z. on = the colour underneath."""
        before = self._begin()
        u0, v0, u1, v1, asp = DECALS[name]
        w = h * asp if w is None else w
        self._quad((-w / 2, 0, -h / 2), (w, 0, 0), (0, 0, h), on, mat, uv=((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
        self._end(before)
        if deg:
            self.turn(-deg, "Y")
        return self.move(x, y, z)

    def digits(self, number, x, z, h, y=-0.03, on=KRAFT, deg=0.0):
        """Stencilled house numbers."""
        before = self._begin()
        u0, v0, u1, v1, asp = DECALS["digits"]
        s = str(number)
        w = h * asp / 10
        for i, c in enumerate(s):
            a = u0 + (u1 - u0) * int(c) / 10
            b = u0 + (u1 - u0) * (int(c) + 1) / 10
            self._quad(((i - len(s) / 2) * w, 0, -h / 2), (w, 0, 0), (0, 0, h), on, PRINT, uv=((a, v0), (b, v0), (b, v1), (a, v1)))
        self._end(before)
        if deg:
            self.turn(-deg, "Y")
        return self.move(x, y, z)

    def band(self, pts, w, color=WHITE, y=-0.03, closed=True, mat=PAPER):
        """A painted or chalked line of width w along a path."""
        before = self._begin()
        n = len(pts)
        P = [Vector(p) for p in pts]
        side = []
        for i in range(n):
            a = P[(i - 1) % n] if (closed or i > 0) else P[i]
            b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
            d = (b - a).normalized() if (b - a).length > 1e-9 else Vector((1, 0))
            m = Vector((-d.y, d.x)) * w / 2
            side.append((self.bm.verts.new((P[i].x - m.x, y, P[i].y - m.y)), self.bm.verts.new((P[i].x + m.x, y, P[i].y + m.y))))
        fs = []
        for i in range(n if closed else n - 1):
            a, b = side[i], side[(i + 1) % n]
            f = self.bm.faces.new((a[0], b[0], b[1], a[1]))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            fs.append(f)
        self._paint(fs, color, mat, 1.0, "xz")
        return self._end(before)

    def slab(self, w, d, h=1.6, color=KRAFT, layers=2, top=None, bottom=True, joints=True, frame=0.13):
        """A plank of corrugated board lying down, flutes facing the audience. Stands on z = 0, front at y = 0, d deep."""
        before = self._begin()
        x = w / 2
        n = max(1, round(w / 13)) if joints else 1
        if n > 1:
            self._quad((-x, 0.4, 0), (w, 0, 0), (0, 0, h), shade(CORE, 0.10), CARD)          # dark behind the joints
        for i in range(n):
            x0, x1 = -x + w * i / n, -x + w * (i + 1) / n
            g = 0.05 if joints and n > 1 else 0.0
            x0, x1 = x0 + (g if i else 0), x1 - (g if i < n - 1 else 0)
            f = min(frame, h * 0.12)
            # frame of raw paper around the flutes
            self._quad((x0, 0, h - f), (x1 - x0, 0, 0), (0, 0, f), mix(color, CORE, 0.75), WOOD, 0.8)
            self._quad((x0, 0, 0), (x1 - x0, 0, 0), (0, 0, f), mix(color, CORE, 0.45), WOOD, 0.8)
            for a in (x0, x1 - f * 1.4):
                self._quad((a, 0, f), (f * 1.4, 0, 0), (0, 0, h - 2 * f), mix(color, CORE, 0.6), PAPER)
            lh = (h - 2 * f) / layers
            k = FLUTES / lh
            o, rv = self.rng.random(), self.rng.randint(0, 5) * FLUTES
            a, b = x0 + f * 1.4, x1 - f * 1.4
            self._quad((a, 0.06, f), (b - a, 0, 0), (0, 0, h - 2 * f), CORE, EDGE, uv=((o + a * k, rv), (o + b * k, rv), (o + b * k, rv + layers * FLUTES), (o + a * k, rv + layers * FLUTES)))
        tf = self._quad((-x, 0, h), (w, 0, 0), (0, d, 0), top or mix(color, CORE, 0.55), WOOD, 0.55)
        if bottom:
            self._quad((-x, d, 0), (w, 0, 0), (0, -d, 0), shade(color, 0.86), CARD)
        k = FLUTES / (h / layers)
        for s in (-1, 1):
            o = (x, 0, 0) if s > 0 else (-x, d, 0)
            self._quad(o, (0, d * s, 0), (0, 0, h), CORE, EDGE, uv=((0, 0), (d * k, 0), (d * k, layers * FLUTES), (0, layers * FLUTES)))
        return self._end(before)

    def box(self, w, d, h, color=KRAFT, mat=CARD, scale=1.0, side=None, top=None, taper=1.0, trim=0.0, bottom=False):
        """A box standing on z = 0, centred on x and y. trim draws worn, lighter fold lines."""
        before = self._begin()
        x, y, k = w / 2, d / 2, taper
        v = [self.bm.verts.new(p) for p in (
            (-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x * k, -y * k, h), (x * k, -y * k, h), (x * k, y * k, h), (-x * k, y * k, h))]
        quads = [((0, 1, 5, 4), color), ((1, 2, 6, 5), side or shade(color, 0.88)), ((3, 0, 4, 7), side or shade(color, 0.88)), ((4, 5, 6, 7), top or shade(color, 1.12))]
        if bottom:
            quads.append(((3, 2, 1, 0), shade(color, 0.7)))
        for q, c in quads:
            f = self.bm.faces.new([v[i] for i in q])
            self._paint((f,), c, mat, scale)
        if trim > 0:
            for s in (-1, 1):
                self._quad((s * x - (trim if s > 0 else 0), -y - 0.02, 0), (trim, 0, 0), (0, 0, h), shade(color, 1.45), PAPER)
            self._quad((-x, -y - 0.02, h - trim), (w, 0, 0), (0, 0, trim), shade(color, 1.6), PAPER)
            self._quad((x + 0.02, -y, h - trim), (0, d, 0), (0, 0, trim), shade(color, 1.3), PAPER)
        return self._end(before)

    def _quad(self, o, a, b, color, mat, scale=1.0, uv=None):
        o, a, b = Vector(o), Vector(a), Vector(b)
        vs = [self.bm.verts.new(p) for p in (o, o + a, o + a + b, o + b)]
        f = self.bm.faces.new(vs)
        self._paint((f,), color, mat, scale)
        if uv:
            for l, q in zip(f.loops, uv):
                l[self.uv].uv = q
        return f

    def panel(self, w, h, mat, color, x=0.0, y=0.0, z=0.0, uv=None, scale=1.0, side=False):
        """One flat rectangle facing the audience (or to the right). uv: 'unit' gives 0..1, else material tiles."""
        before = self._begin()
        a, b = ((w, 0, 0), (0, 0, h)) if not side else ((0, w, 0), (0, 0, h))
        o = (x - w / 2, y, z) if not side else (x, y - w / 2, z)
        q = ((0, 0), (1, 0), (1, 1), (0, 1)) if uv == "unit" else uv
        self._quad(o, a, b, color, mat, scale, q)
        return self._end(before)

    def windows(self, w, h, x=0.0, y=0.0, z=0.0, cell=(1.8, 2.2), glow=AMBER, side=False):
        """A field of windows cut into a wall; the shader decides who is home."""
        nx, nz = max(1, round(w / cell[0])), max(1, round(h / cell[1]))
        k = self.rng.randint(0, 40)
        return self.panel(w, h, WINDOW, glow, x, y, z, ((k, 0), (k + nx, 0), (k + nx, nz), (k, nz)), side=side)

    def tube(self, r, h, color=KRAFT, n=12, r2=None, mat=CARD, scale=1.0, lid=None, axis="Z", open_=False, smooth_uv=True):
        """Rolled tube or cone along an axis, standing on 0."""
        before = self._begin()
        r2 = r if r2 is None else r2
        raw = scale
        scale = scale / METRES.get(mat, 1.0)
        a = [self.bm.verts.new((math.cos(math.tau * (i + 0.5) / n) * r, math.sin(math.tau * (i + 0.5) / n) * r, 0)) for i in range(n)]
        if r2 <= 1e-4:
            tip = self.bm.verts.new((0, 0, h))
            for i in range(n):
                self._face((a[i], a[(i + 1) % n], tip), color, mat, ((i * r * math.tau / n * scale, 0), ((i + 1) * r * math.tau / n * scale, 0), ((i + 0.5) * r * math.tau / n * scale, h * scale)))
        else:
            b = [self.bm.verts.new((math.cos(math.tau * (i + 0.5) / n) * r2, math.sin(math.tau * (i + 0.5) / n) * r2, h)) for i in range(n)]
            for i in range(n):
                j = (i + 1) % n
                u0, u1 = i * r * math.tau / n * scale, (i + 1) * r * math.tau / n * scale
                self._face((a[i], a[j], b[j], b[i]), color, mat, ((u0, 0), (u1, 0), (u1, h * scale), (u0, h * scale)))
            if not open_:
                f = self.bm.faces.new(b)
                self._paint((f,), lid or shade(color, 1.1), mat, raw)
        self._end(before)
        if axis == "Y":      # facing the audience: the far end is the lid
            self.turn(90, "X")
        elif axis == "X":
            self.turn(90, "Y")
        return self

    def disc(self, r, t, color=KRAFT, n=28, mat=CARD, scale=1.0, hole=0.0, edge_col=None, cx=0, cz=0):
        return self.sheet(circle(r, n, cx, cz), color, t=t, mat=mat, scale=scale, holes=[circle(hole, max(10, n // 2), cx, cz)] if hole else (), edge_col=edge_col)

    def ball(self, r, color, n=14, rings=9, mat=PAPER, scale=1.0, squash=1.0, stripes=None, z0=0.0, z1=1.0):
        """Papier-mache ball; stripes = second colour; z0..z1 keeps only a slice (0 top, 1 bottom)."""
        before = self._begin()
        rows = []
        for j in range(rings + 1):
            p = math.pi * (z0 + (z1 - z0) * j / rings)
            if math.sin(p) < 1e-4:
                rows.append([self.bm.verts.new((0, 0, r * math.cos(p) * squash))])
            else:
                rows.append([self.bm.verts.new((math.cos(math.tau * i / n) * r * math.sin(p), math.sin(math.tau * i / n) * r * math.sin(p), r * math.cos(p) * squash)) for i in range(n)])
        for j in range(rings):
            for i in range(n):
                k = (i + 1) % n
                a, b = rows[j], rows[j + 1]
                if len(a) == 1:
                    vs = (a[0], b[i], b[k])
                elif len(b) == 1:
                    vs = (a[i], b[0], a[k])
                else:
                    vs = (a[i], b[i], b[k], a[k])
                f = self.bm.faces.new(vs)
                self._paint((f,), stripes if (stripes and i % 2) else color, mat, scale)
        return self._end(before)

    def stick(self, a, b, r, color=KRAFT2, n=6, mat=CARD, r2=None, scale=1.0):
        """A straw, pencil, rod or cable between two points."""
        a, b = Vector(a), Vector(b)
        d = b - a
        self.tube(r, d.length, color, n=n, r2=r if r2 is None else r2, mat=mat, scale=scale)
        q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
        for v in self.last:
            v.co = q @ v.co + a
        return self

    def cable(self, a, b, sag, r=0.12, color=INK, n=10, mat=PLASTIC):
        """A hanging cable."""
        a, b = Vector(a), Vector(b)
        before = self._begin()
        pts = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
        for p, q in zip(pts, pts[1:]):
            self.stick(p, q, r, color, n=4, mat=mat)
        return self._end(before)

    def strip(self, pts, width, color=KRAFT, t=0.3, mat=CARD, scale=1.0, y=0.0):
        """A folded strip of board: a polyline in XZ, `width` deep. Awnings, ramps, accordions."""
        before = self._begin()
        out = []
        for i, p in enumerate(pts):
            a = Vector(pts[max(i - 1, 0)])
            b = Vector(pts[min(i + 1, len(pts) - 1)])
            d = (b - a).normalized()
            nr = Vector((-d.y, d.x)) * t
            q = Vector(p)
            out.append((self.bm.verts.new((q.x, y, q.y)), self.bm.verts.new((q.x, y + width, q.y)), self.bm.verts.new((q.x + nr.x, y, q.y + nr.y)), self.bm.verts.new((q.x + nr.x, y + width, q.y + nr.y))))
        run = 0.0
        for i, (a, b) in enumerate(zip(out, out[1:])):
            l = (b[0].co - a[0].co).length
            u0, u1 = run / t * FLUTES, (run + l) / t * FLUTES
            self._face((a[0], b[0], b[2], a[2]), CORE if mat == CARD else shade(color, 0.95), EDGE if (t >= 0.22 and mat == CARD) else PAPER, ((u0, 0), (u1, 0), (u1, FLUTES), (u0, FLUTES)), edge=True)
            s = 1.0 if i % 2 == 0 else 0.86
            f = self.bm.faces.new((a[2], b[2], b[3], a[3]))
            self._paint((f,), shade(color, s), mat, scale)
            f = self.bm.faces.new((a[1], b[1], b[0], a[0]))
            self._paint((f,), shade(color, s * 0.8), mat, scale)
            run += l
        e = out[-1]
        f = self.bm.faces.new((e[0], e[1], e[3], e[2]))
        self._paint((f,), color, mat, scale, edge=True)
        return self._end(before)

    # --- fixings ------------------------------------------------------------------------------------------
    def tape(self, a, b, w=1.0, color="#d9b382", y=-0.04, mat=TAPE):
        """A strip of tape from a to b on a face at y, ends cut with a zigzag."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        n = Vector((-d.y, d.x)) * w / 2
        k = 5
        zig = lambda c, s: [c + n * (1 - 2 * i / k) + d * s * (w * 0.10 if i % 2 else 0) for i in range(k + 1)]
        pts = zig(a, -1) + zig(b, 1)[::-1]
        return self.decal([(p.x, p.y) for p in pts], color, mat, 1.0, y)

    def stitch(self, pts, y=-0.05, color=CREAM, dash=0.55, gap=0.4, w=0.10, closed=True):
        """Running stitch along a line."""
        before = self._begin()
        n = len(pts)
        run = 0.0
        for i in range(n if closed else n - 1):
            a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
            l = (b - a).length
            if l < 1e-6:
                continue
            d = (b - a) / l
            s = -run % (dash + gap)
            while s < l - 0.05:
                p, q = a + d * s, a + d * min(s + dash, l)
                m = Vector((-d.y, d.x)) * w / 2
                self._quad((p.x - m.x, y, p.y - m.y), (q.x - p.x, 0, q.y - p.y), (m.x * 2, 0, m.y * 2), color, PAPER)
                s += dash + gap
            run += l
        self._end(before)
        for f in {f for v in self.last for f in v.link_faces}:
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
        return self

    def bolt(self, x, z, r=0.4, y=0.0, color=COPPER, washer=None):
        """Hex bolt on a washer, facing the audience."""
        before = self._begin()
        self.sheet(circle(r * 1.55, 16, x, z), washer or shade(color, 0.66), t=r * 0.25, mat=TIN, bevel=r * 0.08).move(0, y - r * 0.25, 0)
        a = self.rng.uniform(0, 1)
        self.sheet(circle(r, 6, x, z, a0=a), color, t=r * 0.62, mat=TIN, bevel=r * 0.16).move(0, y - r * 0.85, 0)
        self.sheet(circle(r * 0.48, 10, x, z), shade(color, 1.35), t=r * 0.3, mat=TIN, bevel=r * 0.10).move(0, y - r * 1.12, 0)
        return self.group(before)

    def chain(self, a, b, r=0.35, color="#9aa0ad"):
        a, b = Vector(a), Vector(b)
        before = self._begin()
        n = max(2, int((b - a).length / (r * 2.3)))
        for i in range(n):
            c = a.lerp(b, (i + 0.5) / n)
            if i % 2 == 0:
                self.sheet(circle(r * 1.35, 12, sq=1.0), color, t=r * 0.34, mat=TIN, holes=[circle(r * 0.85, 10)]).size(0.72, 1, 1).move(c.x, c.y, c.z)
            else:
                self.box(r * 0.36, r * 1.2, r * 2.7, color, mat=TIN).move(c.x, c.y, c.z - r * 1.35)
        return self.group(before)

    def eye(self, x, z, r, y=0.0, iris="#e23b2e", rim=RUBBER, n=22, scribble=False, on=KRAFT):
        """A glossy ball eye in a rubber cup. It follows the plane and blinks (all in the shader).

        UV holds the position on the ball (-1..1), UV2 the middle of the eye."""
        before = self._begin()
        if scribble:
            self.printed("scribble", x + r * 0.03, z, r * 3.1, y - 0.02, self.rng.uniform(-30, 30), on)
        self.sheet(circle(r * 1.20, n, x, z), rim, t=r * 0.42, mat=PLASTIC, bevel=r * 0.16).move(0, y - r * 0.42, 0)
        rows = 5
        c = lin(iris)
        prev = None
        top = 1.36
        for j in range(rows + 1):
            a = (j / rows) * top
            rr, yy = r * math.sin(a) / math.sin(top), y - r * 0.30 - r * 0.86 * (math.cos(a) - math.cos(top))
            ring = [self.bm.verts.new((x + math.cos(math.tau * i / n) * rr, yy, z + math.sin(math.tau * i / n) * rr)) for i in range(n)] if j else [self.bm.verts.new((x, yy, z))]
            if prev:
                for i in range(n):
                    k = (i + 1) % n
                    vs = (prev[0], ring[i], ring[k]) if len(prev) == 1 else (prev[i], ring[i], ring[k], prev[k])
                    f = self.bm.faces.new(vs)
                    f[self.edge] = 2
                    f.smooth = True
                    for l in f.loops:
                        l[self.col] = (c[0], c[1], c[2], EYE / 32.0)
                        l[self.uv].uv = ((l.vert.co.x - x) / r, (l.vert.co.z - z) / r)
            prev = ring
        self.group(before)
        return self

    def mouth(self, x, z, w, h, y=0.0, teeth=6, open_=0.6, fill="#d2213c"):
        """Painted mouth with paper teeth."""
        before = self._begin()
        o = smooth([(x - w / 2, z), (x - w * 0.42, z + h * 0.5), (x, z + h * 0.62), (x + w * 0.42, z + h * 0.5), (x + w / 2, z), (x + w * 0.3, z - h * 0.42), (x, z - h * 0.5), (x - w * 0.3, z - h * 0.42)], 2)
        cx, cz = x, z
        big = [(cx + (p[0] - cx) * 1.10, cz + (p[1] - cz) * 1.22) for p in o]
        self.sheet(big, INK, t=0.12, mat=PAPER).move(0, y - 0.12, 0)
        self.sheet(o, fill, t=0, mat=PAPER).move(0, y - 0.14, 0)
        for up in (1, -1):
            for i in range(teeth):
                u = (i + 0.5) / teeth * 2 - 1
                tx = x + u * w * 0.40
                top = z + (h * 0.56 if up > 0 else -h * 0.44) * math.sqrt(max(0.05, 1 - (u * 0.92) ** 2))
                tw, th = w * 0.40 / teeth * 1.72, h * 0.30 * (1 - 0.25 * abs(u))
                r_ = [(tx - tw / 2, top), (tx + tw / 2, top), (tx + tw * 0.42, top - up * th), (tx - tw * 0.42, top - up * th)]
                self.sheet(r_ if up < 0 else r_[::-1], "#efe6cc", t=0.16, mat=PLASTIC).move(0, y - 0.26, 0)
        return self.group(before)

    def text(self, body, size, color, t=0.3, font="BarlowCondensed-Bold", x=0.0, y=0.0, z=0.0, res=2, mat=PAPER, edge_col=None):
        """Letters cut from board, centred on x, standing on z, facing the audience."""
        ob = _text_object(body, size, font, res, t / 2)
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
        while me.uv_layers:                                      # letters bring a UV map of their own, which would push the light map aside
            me.uv_layers.remove(me.uv_layers[0])
        before = self._begin()
        fb = set(self.bm.faces)
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self._end(before)
        bmesh.ops.remove_doubles(self.bm, verts=self.last, dist=1e-5)
        self._end(before)
        for v in self.last:
            v.co = Vector((v.co.x + x, -v.co.z + y, v.co.y + z))
        faces = [f for f in self.bm.faces if f not in fb]
        for f in faces:
            f.normal_update()
        self._paint([f for f in faces if abs(f.normal.y) > 0.9], color, mat)
        self._paint([f for f in faces if abs(f.normal.y) <= 0.9], edge_col or shade(color, 0.6), mat, edge=True)
        return self

    # --- light ----------------------------------------------------------------------------------------------
    def neon(self, pts, color, r=0.22, y=0.0, closed=False, glow=5.5, clips=True, core=None):
        """A glowing tube along a line in XZ (or 3D points), with its soft light around it."""
        before = self._begin()
        P = [Vector((p[0], y, p[1])) if len(p) == 2 else Vector(p) for p in pts]
        n = len(P)
        tang = []
        for i in range(n):
            a = P[(i - 1) % n] if (closed or i > 0) else P[i]
            b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
            tang.append((b - a).normalized())
        c = lin(core or color)
        k = 6
        rings = []
        for p, d in zip(P, tang):
            up = Vector((0, -1, 0))
            if abs(d.dot(up)) > 0.95:
                up = Vector((0, 0, 1))
            s = d.cross(up).normalized()
            q = s.cross(d).normalized()
            rings.append([self.bm.verts.new(p + (s * math.cos(math.tau * j / k) + q * math.sin(math.tau * j / k)) * r) for j in range(k)])
        run = 0.0
        phase = self.rng.random()
        total = sum((P[(i + 1) % n] - P[i]).length for i in range(n if closed else n - 1)) or 1.0
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            l = (P[(i + 1) % n] - P[i]).length
            for j in range(k):
                m = (j + 1) % k
                f = self.bm.faces.new((a[j], a[m], b[m], b[j]))
                f.normal_update()
                mid = (P[i] + P[(i + 1) % n]) / 2
                if f.normal.dot(f.calc_center_median() - mid) < 0:
                    f.normal_flip()
                f[self.edge] = 2
                f.smooth = True
                for lo in f.loops:
                    lo[self.col] = (c[0], c[1], c[2], NEON / 32.0)
                    d = run if lo.vert in a else run + l
                    lo[self.uv].uv = (d, 0.0)
                    lo[self.aux].uv = (phase, d / total)
            run += l
        if glow > 0:
            self._glow(P, tang, lin(color), r * glow, closed, phase, total)
        return self._end(before)

    def wire(self, pts, r, color=STEEL, mat=TIN, closed=False, k=7, r2=None):
        """Bent wire, string or rubber: a tube along 3D (or XZ) points."""
        before = self._begin()
        P = [Vector((p[0], 0.0, p[1])) if len(p) == 2 else Vector(p) for p in pts]
        n = len(P)
        tang = []
        for i in range(n):
            a = P[(i - 1) % n] if (closed or i > 0) else P[i]
            b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
            tang.append((b - a).normalized())
        rings = []
        ref = None
        for i, (p, d) in enumerate(zip(P, tang)):
            if ref is None:
                ref = Vector((0, -1, 0)) if abs(d.y) < 0.9 else Vector((0, 0, 1))
            s = d.cross(ref).normalized()
            q = s.cross(d).normalized()
            ref = q
            rr = r if r2 is None else r + (r2 - r) * i / (n - 1)
            rings.append([self.bm.verts.new(p + (s * math.cos(math.tau * j / k) + q * math.sin(math.tau * j / k)) * rr) for j in range(k)])
        fs = []
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            mid = (P[i] + P[(i + 1) % n]) / 2
            for j in range(k):
                m = (j + 1) % k
                f = self.bm.faces.new((a[j], a[m], b[m], b[j]))
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - mid) < 0:
                    f.normal_flip()
                f.smooth = True
                fs.append(f)
        if not closed:
            for ring, d in ((rings[0], -tang[0]), (rings[-1], tang[-1])):
                f = self.bm.faces.new(ring)
                f.normal_update()
                if f.normal.dot(d) < 0:
                    f.normal_flip()
                fs.append(f)
        self._paint(fs, color, mat, 1.0)
        return self._end(before)

    def poly(self, pts, color, mat=PAPER, scale=1.0, both=False):
        """A flat piece through 3D points, turned towards the audience."""
        before = self._begin()
        for side in ((0, 1) if both else (0,)):
            f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
            f.normal_update()
            if (f.normal.y > 0) != bool(side):
                f.normal_flip()
            self._paint((f,), color, mat, scale)
        return self._end(before)

    def _glow(self, P, tang, c, g, closed, phase=0.0, total=1.0):
        """A flat card around the tube. uv.y runs -1..1 across; the shader makes the falloff."""
        n = len(P)
        rows = []
        for p, d in zip(P, tang):
            s = Vector((d.z, 0, -d.x))
            s = s.normalized() if s.length > 0.05 else Vector((1, 0, 0))
            q = p + Vector((0, -0.10, 0))
            rows.append((self.gm.verts.new(q - s * g), self.gm.verts.new(q), self.gm.verts.new(q + s * g)))

        def face(vs, vv, at):
            f = self.gm.faces.new(vs)
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            look = dict(zip(vs, vv))
            for l in f.loops:
                l[self.gcol] = (c[0], c[1], c[2], 1.0)
                l[self.guv].uv = look[l.vert]
                l[self.gaux].uv = (phase, at)
        run = 0.0
        for i in range(n if closed else n - 1):
            a, b = rows[i], rows[(i + 1) % n]
            l_ = (P[(i + 1) % n] - P[i]).length
            at = (run + l_ / 2) / total
            run += l_
            face((a[0], b[0], b[1], a[1]), ((0, -1), (0, -1), (0, 0), (0, 0)), at)
            face((a[1], b[1], b[2], a[2]), ((0, 0), (0, 0), (0, 1), (0, 1)), at)
        if not closed:
            for i, s in ((0, -1), (n - 1, 1)):
                a = rows[i]
                d = tang[i] * s
                cen = a[1]
                arc = []
                for j in range(1, 5):
                    ang = math.pi * j / 5 - math.pi / 2
                    side = (a[2].co - a[1].co)
                    arc.append(self.gm.verts.new(a[1].co + d * g * math.cos(ang) + side * math.sin(ang)))
                fan = [a[0]] + arc + [a[2]]
                for u, v in zip(fan, fan[1:]):
                    face((cen, u, v), ((0, 0), (0, 1), (0, 1)), 0.0 if s < 0 else 1.0)

    def halo(self, x, z, r, color, y=-0.2, n=16, power=1.0, phase=None):
        """Round glow, for bulbs and lamps."""
        before = self._begin()
        phase = self.rng.random() if phase is None else phase
        c = [k * power for k in lin(color)]
        cen = self.gm.verts.new((x, y, z))
        ring = [self.gm.verts.new((x + math.cos(math.tau * i / n) * r, y, z + math.sin(math.tau * i / n) * r)) for i in range(n)]
        for i in range(n):
            f = self.gm.faces.new((cen, ring[i], ring[(i + 1) % n]))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            for l in f.loops:
                l[self.gcol] = (c[0], c[1], c[2], 1.0)
                l[self.guv].uv = (0, 0) if l.vert == cen else (0, 1)
                l[self.gaux].uv = (phase, 0.5)
        return self._end(before)

    def bulb(self, x, z, r, color=AMBER, y=0.0, glow=4.0):
        before = self._begin()
        phase = self.rng.random()
        self.ball(r, color, n=10, rings=6, mat=NEON).move(x, y, z)
        for f in {f for v in self.last for f in v.link_faces}:
            for l in f.loops:
                l[self.aux].uv = (phase, 0.5)
        self.halo(x, z, r * glow, color, y - r, phase=phase)
        return self.group(before)

    def neon_text(self, body, size, color, x=0.0, y=0.0, z=0.0, r=0.16, font="TiltNeon-Regular", glow=5.0, res=2, solid=True):
        """A sign: glowing letters (solid), or tubes bent along the outline of each letter."""
        if solid:
            m0 = self._begin()
            phase = self.rng.random()
            self.text(body, size, color, t=0.16, font=font, x=x, y=y, z=z, res=res, mat=NEON)
            for f in {f for v in self.last for f in v.link_faces}:
                f[self.edge] = 2
                for l in f.loops:
                    l[self.aux].uv = (phase, 0.5 + (l.vert.co.x - x) / max(1.0, size * len(body) * 0.6))
        ob = _text_object(body, size, font, res, 0.0, fill="NONE")
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
        before = self._begin()
        nxt = {}
        for e in me.edges:
            a, b = e.vertices
            nxt.setdefault(a, []).append(b)
            nxt.setdefault(b, []).append(a)
        seen = set()
        for s in list(nxt):
            if s in seen:
                continue
            loop = [s]
            seen.add(s)
            cur = s
            while True:
                step = [q for q in nxt[cur] if q not in seen]
                if not step:
                    break
                cur = step[0]
                seen.add(cur)
                loop.append(cur)
            pts = [me.vertices[i].co for i in loop]
            if len(pts) > 2 and solid:
                P = [Vector((p.x + x, y - 0.12, p.y + z)) for p in pts]
                n = len(P)
                tang = [(P[(i + 1) % n] - P[i - 1]).normalized() for i in range(n)]
                self._glow(P, tang, [v * 0.8 for v in lin(color)], r * glow, True, phase, 1.0)
            elif len(pts) > 2:
                self.neon([(p.x + x, p.y + z) for p in pts], color, r=r, y=y, closed=True, glow=glow)
        bpy.data.meshes.remove(me)
        return self.group(m0 if solid else before)

    def cut_x(self, step):
        """Cut everything at regular x, so it can bend."""
        for bm in (self.bm, self.gm):
            if not bm.verts:
                continue
            lo, hi = min(v.co.x for v in bm.verts), max(v.co.x for v in bm.verts)
            x = math.ceil(lo / step) * step
            while x < hi:
                if x > lo + 1e-3 and x < hi - 1e-3:
                    bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-4, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
                x += step
        return self

    # --- joining ----------------------------------------------------------------------------------------------
    def add(self, other, x=0, y=0, z=0, s=1.0, rz=0.0, ry=0.0, mirror=False):
        """Glue a copy of another piece on."""
        before = self._begin()
        for src, dst in ((other.bm, self.bm), (other.gm, self.gm)):
            me = bpy.data.meshes.new("tmp")
            src.to_mesh(me)
            fb = set(dst.faces)
            dst.from_mesh(me)
            bpy.data.meshes.remove(me)
            if mirror:
                new = [f for f in dst.faces if f not in fb]
                for v in {v for f in new for v in f.verts}:
                    v.co.x = -v.co.x
                bmesh.ops.reverse_faces(dst, faces=new)
        self._end(before)
        if s != 1.0:
            self.size(s)
        if ry:
            self.turn(ry, "Y")
        if rz:
            self.turn(rz, "Z")
        return self.move(x, y, z)

    # --- finish ---------------------------------------------------------------------------------------------------
    def build(self, name, weight=1.0, cull=True):
        """cull drops faces the audience can never see. Returns (object, glow object or None)."""
        self.bm.normal_update()
        if cull:
            gone = [f for f in self.bm.faces if f.normal.y > 0.35]
            bmesh.ops.delete(self.bm, geom=gone, context="FACES")
        out = []
        for bm, suffix in ((self.bm, ""), (self.gm, "__glow")):
            if not bm.faces:
                out.append(None)
                bm.free()
                continue
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            bm.normal_update()
            me = bpy.data.meshes.new(name + suffix)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(name + suffix, me)
            bpy.context.scene.collection.objects.link(ob)
            ob["weight"] = weight
            me.color_attributes.active_color = me.color_attributes["Color"]
            me.color_attributes.render_color_index = me.color_attributes.find("Color")
            out.append(ob)
        return out[0], out[1]


def _within(pt, poly):
    x, z = pt
    hit = False
    for i in range(len(poly)):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % len(poly)]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
            hit = not hit
    return hit


def _nearest(pt, poly):
    """The point of a closed line that lies nearest to pt."""
    best, at = 1e18, pt
    for i in range(len(poly)):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % len(poly)]
        dx, dz = x2 - x1, z2 - z1
        t = max(0.0, min(1.0, ((pt[0] - x1) * dx + (pt[1] - z1) * dz) / max(dx * dx + dz * dz, 1e-12)))
        q = (x1 + dx * t, z1 + dz * t)
        d = (q[0] - pt[0]) ** 2 + (q[1] - pt[1]) ** 2
        if d < best:
            best, at = d, q
    return at


def _text_object(body, size, font, res, extrude, fill="BOTH"):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.resolution_u = res
    cu.fill_mode = fill
    cu.align_x = "CENTER"
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "fonts", font + ".ttf")
    if not os.path.exists(path):
        path = os.path.join(here, "..", "game", "assets", "fonts", font + ".ttf")
    cu.font = bpy.data.fonts.load(path, check_existing=True)
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# --- outlines ------------------------------------------------------------------------------------------------------
def rect(w, h, x=0.0, z=0.0):
    """Centred on x, standing on z."""
    return [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)]


def rrect(w, h, r, x=0.0, z=0.0, n=4):
    """Rounded rectangle, centred on x, standing on z."""
    out = []
    for cx, cz, a0 in ((x + w / 2 - r, z + r, -90), (x + w / 2 - r, z + h - r, 0), (x - w / 2 + r, z + h - r, 90), (x - w / 2 + r, z + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + math.cos(a) * r, cz + math.sin(a) * r))
    return out


def chamfer(w, h, c, x=0.0, z=0.0):
    a, b = w / 2, h
    return [(x + p, z + q) for p, q in ((-a + c, 0), (a - c, 0), (a, c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, c))]


def circle(r, n=24, cx=0.0, cz=0.0, a0=0.0, sq=1.0):
    return [(cx + math.cos(a0 + math.tau * i / n) * r, cz + math.sin(a0 + math.tau * i / n) * r * sq) for i in range(n)]


def arc(r, a0, a1, n=16, cx=0.0, cz=0.0):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, cz + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r) for i in range(n + 1)]


def scallop(r, bumps, depth, per=5, cx=0.0, cz=0.0, rng=None, sq=1.0):
    pts = []
    n = bumps * per
    jit = [1 + (rng.uniform(-0.10, 0.10) if rng else 0) for _ in range(bumps)]
    for i in range(n):
        a = math.tau * i / n
        b = i / per
        rr = (r + depth * (abs(math.sin(math.pi * b)) - 0.5)) * jit[int(b) % bumps]
        pts.append((cx + math.cos(a) * rr, cz + math.sin(a) * rr * sq))
    return pts


def cog(r, teeth, depth, cx=0.0, cz=0.0, a0=0.0):
    pts = []
    for i in range(teeth):
        for k, rr in ((-0.32, r - depth), (-0.18, r), (0.18, r), (0.32, r - depth)):
            a = a0 + math.tau * (i + k) / teeth
            pts.append((cx + math.cos(a) * rr, cz + math.sin(a) * rr))
    return pts


def star(r1, r2, n=5, cx=0.0, cz=0.0, a0=math.pi / 2):
    return [(cx + math.cos(a0 + math.pi * i / n) * (r1 if i % 2 == 0 else r2), cz + math.sin(a0 + math.pi * i / n) * (r1 if i % 2 == 0 else r2)) for i in range(2 * n)]


def dome(circles, n=72, base=0.0, foot=0.10):
    """Upper envelope of a row of circles on a flat base: clouds, smoke, foam."""
    lo = min(x - math.sqrt(max(r * r - (z - base) ** 2, 0)) for x, z, r in circles)
    hi = max(x + math.sqrt(max(r * r - (z - base) ** 2, 0)) for x, z, r in circles)
    pts = []
    for i in range(n + 1):
        x = lo + (hi - lo) * (0.5 - 0.5 * math.cos(math.pi * i / n))
        top = max((z + math.sqrt(max(r * r - (x - cx) ** 2, 0)) for cx, z, r in circles if abs(x - cx) <= r), default=base)
        pts.append((x, max(top, base)))
    pts.append((hi - foot, base - foot))
    pts.append((lo + foot, base - foot))
    return pts[::-1]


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


def inset(pts, d):
    """Shrink an outline by d."""
    return offset(pts, -d)


def offset(pts, d):
    """Move an outline outwards by d (inwards when negative) with mitred corners."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1.0 if area > 0 else -1.0
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        a, b = p1 - p0, p2 - p1
        if a.length < 1e-7 or b.length < 1e-7:
            a = b = (a if a.length > b.length else b)
        na, nb = Vector((a.y, -a.x)).normalized(), Vector((b.y, -b.x)).normalized()
        m = na + nb
        m = m / max(m.dot(m) / 2, 0.35)
        q = p1 + m * d * s
        out.append((q.x, q.y))
    return out


def shift(pts, x=0.0, z=0.0, s=1.0, deg=0.0):
    c, k = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [((p[0] * c - p[1] * k) * s + x, (p[0] * k + p[1] * c) * s + z) for p in pts]


# --- scene -----------------------------------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "AUTO"
    sc.view_settings.view_transform = "Standard"
    return sc


def scrap_material(name="Scrap", emission=6.0):
    """Vertex colour; faces whose material number is a light give off light."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out, diff, emit, col, mixs = N("ShaderNodeOutputMaterial"), N("ShaderNodeBsdfDiffuse"), N("ShaderNodeEmission"), N("ShaderNodeVertexColor"), N("ShaderNodeMixShader")
    col.layer_name = "Color"
    mul = N("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 32.0
    nt.links.new(col.outputs[1], mul.inputs[0])
    total = None
    for i, e in ((NEON, 1.0), (WINDOW, 0.10), (SCREEN, 0.25), (LED, 0.4), (EQ, 0.35), (PULSE, 0.6)):
        cmp_ = N("ShaderNodeMath")
        cmp_.operation = "COMPARE"
        cmp_.inputs[1].default_value = float(i)
        cmp_.inputs[2].default_value = 0.4
        nt.links.new(mul.outputs[0], cmp_.inputs[0])
        k = N("ShaderNodeMath")
        k.operation = "MULTIPLY"
        k.inputs[1].default_value = e
        nt.links.new(cmp_.outputs[0], k.inputs[0])
        if total is None:
            total = k
        else:
            a = N("ShaderNodeMath")
            a.operation = "ADD"
            nt.links.new(total.outputs[0], a.inputs[0])
            nt.links.new(k.outputs[0], a.inputs[1])
            total = a
    st = N("ShaderNodeMath")
    st.name = "Power"
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = emission
    nt.links.new(total.outputs[0], st.inputs[0])
    nt.links.new(col.outputs[0], diff.inputs[0])
    nt.links.new(col.outputs[0], emit.inputs[0])
    nt.links.new(st.outputs[0], emit.inputs[1])
    on = N("ShaderNodeMath")
    on.operation = "GREATER_THAN"
    on.inputs[1].default_value = 0.0
    nt.links.new(total.outputs[0], on.inputs[0])
    nt.links.new(on.outputs[0], mixs.inputs[0])
    nt.links.new(diff.outputs[0], mixs.inputs[1])
    nt.links.new(emit.outputs[0], mixs.inputs[2])
    nt.links.new(mixs.outputs[0], out.inputs[0])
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
    c.clip_end = 4000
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
