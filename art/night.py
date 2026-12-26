"""The scrap kit for places one can walk about in.

The city in the side view is a theatre: everything looks at the audience, at -Y. Here one is inside the scenery. So

  * Round is a Piece that may be looked at from anywhere: its soft light turns towards whoever looks, its eyes may face any way;
  * stand() and lay() take what was built facing the audience and put it up as a wall along a line, or down as a floor;
  * parcel(), crate(), steps(), planks() ... are whole on every side.

Build in the metres of art/night_plan.py: x east, y north, z up. A piece whose front looks at -Y "faces south", yaw 180.
bake_night.py bakes places as a whole (every wall gets the light and the shadows of its neighbours) and actors one by one.
"""
import kit
import night_plan as plan
from parts import *

HERE = os.path.dirname(os.path.abspath(__file__))


def use_prints(module):
    """Print from this module's own sheet (tools/night_prints.py). Call it right after the imports."""
    f = os.path.join(HERE, "decals_%s.json" % module)
    if os.path.exists(f):
        kit.DECALS.clear()
        kit.DECALS.update(json.load(open(f)))


HALO = 10.0                                                 # in the second light value: this is a round glow, not a stretch of tube


def _side(t):
    """The same helper direction the shader uses (night.gdshaderinc, ribbon())."""
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    return t.cross(ref).normalized()


class Round(Piece):
    """Seen from all sides."""

    @staticmethod
    def _mesh():
        q = Piece._mesh()
        q[0].loops.layers.float_vector.new("axis")           # glow: which way the tube runs
        return q

    # --- light that turns towards you -------------------------------------------------------------------------------------
    def _glow(self, P, tang, c, g, closed, phase=0.0, total=1.0):
        """A ribbon around a tube. It is drawn turned towards the eye: every corner knows the way the tube runs (normal),
        how wide the ribbon is and which edge it lies on (pattern)."""
        ax = self.gm.loops.layers.float_vector["axis"]
        n = len(P)
        run = 0.0
        ats = [0.0]
        for i in range(1, n):
            run += (P[i] - P[i - 1]).length
            ats.append(run / total)
        rows = []

        def row(p, t, k, at):
            s = _side(t)
            rows.append(([self.gm.verts.new(p + s * g * q) for q in (-1, 0, 1)], t, k, at))
        if not closed:
            row(P[0] - tang[0] * g * 0.9, tang[0], 0.0, 0.0)
        for i in range(n):
            row(P[i], tang[i], 1.0, ats[i])
        if closed:
            row(P[0], tang[0], 1.0, 1.0)
        else:
            row(P[-1] + tang[-1] * g * 0.9, tang[-1], 0.0, 1.0)
        for (a, ta, ka, aa), (b, tb, kb, ab) in zip(rows, rows[1:]):
            for j in (0, 1):
                f = self.gm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
                for l in f.loops:
                    first = l.vert in a
                    k, t, at = (ka, ta, aa) if first else (kb, tb, ab)
                    e = (a if first else b).index(l.vert) - 1
                    l[self.gcol] = (c[0] * k, c[1] * k, c[2] * k, 1.0)
                    l[self.guv].uv = (g, e)
                    l[self.gaux].uv = (phase, at)
                    l[ax] = t

    def halo(self, x, z, r, color, y=-0.2, n=16, power=1.0, phase=None):
        """Round glow, always facing you."""
        before = self._begin()
        ax = self.gm.loops.layers.float_vector["axis"]
        phase = self.rng.random() if phase is None else phase
        c = [k * power for k in lin(color)]
        q = ((-r, -r), (r, -r), (r, r), (-r, r))
        f = self.gm.faces.new([self.gm.verts.new((x + a, y, z + b)) for a, b in q])
        for l, e in zip(f.loops, q):
            l[self.gcol] = (c[0], c[1], c[2], 1.0)
            l[self.guv].uv = e
            l[self.gaux].uv = (phase, HALO)
            l[ax] = (0, -1, 0)
        return self._end(before)

    # moving things about has to turn the light's axes too
    def _spin(self, m):
        ax = self.gm.loops.layers.float_vector["axis"]
        halo = [f for v in self.glast for f in v.link_faces if f.loops[0][self.gaux].uv.y >= HALO - 0.5]
        done = set()
        for f in {f for v in self.glast for f in v.link_faces}:
            for l in f.loops:
                if l[self.gaux].uv.y < HALO - 0.5:
                    l[ax] = m @ Vector(l[ax])
        for f in halo:                                       # a halo stays upright, only its middle moves
            if f in done:
                continue
            done.add(f)
            mid = f.calc_center_median()
            for l in f.loops:
                l.vert.co = mid + Vector((l[self.guv].uv.x, 0, l[self.guv].uv.y))

    def turn(self, deg, axis="Z", about=(0, 0, 0)):
        super().turn(deg, axis, about)
        self._spin(Matrix.Rotation(math.radians(deg), 3, axis))
        return self

    def size(self, sx=1, sy=None, sz=None, about=(0, 0, 0)):
        super().size(sx, sy, sz, about)
        k = (abs(sx) + abs(sx if sz is None else sz)) / 2
        for f in {f for v in self.glast for f in v.link_faces}:
            for l in f.loops:
                u = l[self.guv].uv
                l[self.guv].uv = (u.x * k, u.y * k if l[self.gaux].uv.y >= HALO - 0.5 else u.y)
        self._spin(Matrix.Identity(3))
        return self

    # --- putting things up ---------------------------------------------------------------------------------------------------
    def stand(self, x0, y0, x1, y1, z=0.0):
        """What was built from x = 0 to the right becomes a wall from (x0, y0) to (x1, y1). Its front looks to the right of that way:
        going east it faces south, going north it faces east, going west north, going south west."""
        self.turn(math.degrees(math.atan2(y1 - y0, x1 - x0)), "Z")
        return self.move(x0, y0, z)

    def face(self, yaw, x=0.0, y=0.0, z=0.0):
        """Turn the front (built facing -Y) to look towards yaw: 0 north, 90 west, 180 south, -90 east. Then put it there."""
        return self.turn(yaw - 180, "Z").move(x, y, z)

    def lay(self, x=0.0, y=0.0, z=0.0, deg=0.0):
        """Lie down: the front becomes the top, what was up points north."""
        self.turn(-90, "X")
        if deg:
            self.turn(deg, "Z")
        return self.move(x, y, z)

    def hang(self, x=0.0, y=0.0, z=0.0, deg=0.0):
        """The front becomes the underside: ceilings."""
        self.turn(90, "X")
        if deg:
            self.turn(deg, "Z")
        return self.move(x, y, z)

    def both(self, y=0.0):
        """The last thing once more, turned round to look the other way, its back at y. For signs and flat things that hang in the open."""
        keep, gkeep = list(self.last), list(self.glast)
        src = [f for f in {f for v in keep for f in v.link_faces}]
        geo = bmesh.ops.duplicate(self.bm, geom=src)["geom"]
        self.last = [g for g in geo if isinstance(g, bmesh.types.BMVert)]
        self.glast = []
        Piece.turn(self, 180, "Z")
        self.move(0, 2 * y, 0)
        self.last += keep
        self.glast = gkeep
        return self

    def add(self, other, x=0, y=0, z=0, s=1.0, rz=0.0, ry=0.0, mirror=False):
        if mirror and other.gm.verts:
            raise ValueError("mirror the board and light it afterwards")
        return super().add(other, x, y, z, s, rz, ry, mirror)


# --- boxes that are whole ---------------------------------------------------------------------------------------------------------------
def parcel(p, x, y, z, w, d, h, color=KRAFT, yaw=0.0, tape="#d9b382", labels=(), lid=True, tones=None, bev=None):
    """A parcel, whole on every side but the one it stands on. w along its x, d along its y, turned to the left by yaw.
    labels: (side, print, across, up, height, deg): side s e n w or t(op); across and up from the middle of that side, 0 .. 1 of its half."""
    m = p.mark()
    t = min(0.16, 0.06 * min(w, d, h) + 0.02)
    b = min(0.05, t * 0.45) if bev is None else bev
    tones = tones or (1.0, 0.95, 1.03, 0.97, 1.02)
    sides = (("s", w, h, 180, (0, -d / 2)), ("e", d, h, -90, (w / 2, 0)), ("n", w, h, 0, (0, d / 2)), ("w", d, h, 90, (-w / 2, 0)))
    for i, (_s, a, hh, yw, at) in enumerate(sides):
        p.sheet(rect(a - 0.01, hh), shade(color, tones[i]), t=t, bevel=b, side_mat=PAPER, scale=1.0)
        if tape:
            p_ = p.last
            tw = min(0.42, 0.16 * min(w, d))
            if i % 2 == 0:
                p.tape((0, hh - 0.32 * min(hh, 1.6)), (0, hh), tw, tape, y=-0.012)
                p.last = p_ + p.last
        p.face(yw, at[0], at[1], 0)
    if lid:
        for s in (-1, 1):                                   # the two flaps meet in the middle, a slit between them
            p.sheet(rect(w - 0.02, d / 2 - 0.02), shade(color, tones[4] if s < 0 else 1.05), t=t, bevel=b, side_mat=PAPER)
            p.lay(0, -d / 2 + 0.01 if s < 0 else 0.01, h)
        if tape:
            tw = min(0.42, 0.16 * min(w, d))
            m2 = p.mark()
            p.tape((-w / 2, 0), (w / 2, 0), tw, tape, y=0)
            p.group(m2).turn(-90, "X").move(0, 0, h + 0.012)
    for side, name, u, v, size, *deg in labels:
        deg = deg[0] if deg else 0.0
        if side == "t":
            p.printed(name, u * w / 2, v * d / 2, size, -0.018, deg, color).lay(0, 0, h)
            continue
        _, a, hh, yw, at = next(q for q in sides if q[0] == side)
        p.printed(name, u * a / 2, hh / 2 + v * hh / 2, size, -0.018, deg, color).face(yw, at[0], at[1], 0)
    p.group(m)
    if yaw:
        p.turn(yaw, "Z")
    return p.move(x, y, z)


def crate(p, id, color=KRAFT, labels=(), **kw):
    """The parcel that belongs to a solid of the plan."""
    q = plan.P.solids.get(id) or plan.Q.solids.get(id)
    (x, y, z), (w, d, h) = q["at"], q["size"]
    return parcel(p, x, y, z - h / 2, w, d, h, color, q["yaw"], labels=labels, **kw)


def solid(id):
    """A solid or mover of the plan as (x0, x1, y0, y1, z0, z1)."""
    for pl in (plan.P, plan.Q):
        for group in (pl.solids, pl.movers):
            if id in group:
                q = group[id]
                (x, y, z), (w, d, h) = q["at"], q["size"]
                return x - w / 2, x + w / 2, y - d / 2, y + d / 2, z - h / 2, z + h / 2
    raise KeyError(id)


def mark_at(id):
    """A mark of the plan as (x, y, z, yaw)."""
    for pl in (plan.P, plan.Q):
        if id in pl.marks:
            q = pl.marks[id]
            return (*q["at"], q["yaw"])
    raise KeyError(id)


# --- floors, steps, walls ---------------------------------------------------------------------------------------------------------------------
def planks(p, x0, x1, y0, y1, z, along="x", width=0.9, color="#c79a5c", mat=WOOD, gap=0.03, tones=0.10, t=0.12, scale=1.0):
    """A floor of boards. z is its top."""
    m = p.mark()
    r = p.rng
    lo, hi, a0, a1 = (y0, y1, x0, x1) if along == "x" else (x0, x1, y0, y1)
    n = max(1, round((hi - lo) / width))
    w = (hi - lo) / n
    for i in range(n):
        q = lo + w * (i + 0.5)
        cuts = [a0]
        while cuts[-1] < a1 - 3.0:
            cuts.append(min(a1, cuts[-1] + r.uniform(3.2, 7.0)))
        cuts[-1] = a1
        if len(cuts) == 1:
            cuts.append(a1)
        for a, b in zip(cuts, cuts[1:]):
            c = shade(color, 1.0 + r.uniform(-tones, tones))
            p.sheet(rect(b - a - gap, w - gap, (a + b) / 2, q - w / 2 + gap / 2), c, t=t, mat=mat, bevel=0.018, scale=scale)
            p.lay()
            if along == "y":
                p.turn(90, "Z").size(-1, 1, 1)
                bmesh.ops.reverse_faces(p.bm, faces=list({f for v in p.last for f in v.link_faces}))
    return p.group(m).move(0, 0, z)


def ground(p, x0, x1, y0, y1, z, color, mat=CARD, tile=6.0, seam=True, scale=1.0, t=0.10, dirt=0.05):
    """A floor of big sheets of board laid side by side, their seams a little open. z is its top."""
    m = p.mark()
    r = p.rng
    nx, ny = max(1, round((x1 - x0) / tile)), max(1, round((y1 - y0) / tile))
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            c, d = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            g = 0.025 if seam else 0.0
            p.sheet(rect(b - a - g, d - c - g, (a + b) / 2, c + g / 2), shade(color, 1 + r.uniform(-dirt, dirt)), t=t if seam else 0, mat=mat, bevel=0.02 if seam else 0, scale=scale, turned=(i + j) % 2 == 1 and mat == CARD)
    return p.group(m).lay(0, 0, z)


def steps(p, id, n=None, color=KRAFT, tread="#d8a868", nose=None):
    """Stairs of corrugated board for a ramp of the plan: every step a slab, its flutes facing you."""
    q = plan.P.solids.get(id) or plan.Q.solids.get(id)
    (cx, cy, cz), (w, d, h), up = q["at"], q["size"], q["up"]
    run, wide = (w, d) if up[1] == "x" else (d, w)
    n = n or max(2, round(h / 0.34))
    m = p.mark()
    for i in range(n):
        a, b = run * i / n, run
        z0, z1 = h * i / n, h * (i + 1) / n
        k = p.mark()
        p.slab(wide, b - a, z1 - z0, color, layers=1, top=tread, bottom=False, joints=False, frame=0.05)
        if nose:
            p.box(wide, 0.10, 0.07, nose, mat=PAPER).move(0, 0.05, z1 - z0 - 0.02)
        p.group(k).move(0, a - run / 2, z0)
    # built climbing north; turn it to climb where the plan says
    p.group(m).turn({"+y": 0, "-x": 90, "-y": 180, "+x": -90}[up], "Z")
    return p.move(cx, cy, cz - h / 2)


def tube_run(p, pts, r, color, mat=PLASTIC, k=12, rings=(), ring_col=None):
    """A pipe through 3D points, with collars at the given shares of its length."""
    m = p.mark()
    p.wire(pts, r, color, mat, k=k)
    P = [Vector(q) for q in pts]
    lens = [(b - a).length for a, b in zip(P, P[1:])]
    total = sum(lens)
    for s in rings:
        d = s * total
        for (a, b), l in zip(zip(P, P[1:]), lens):
            if d <= l:
                c = a.lerp(b, d / l)
                u = (b - a).normalized()
                p.stick(c - u * r * 0.35, c + u * r * 0.35, r * 1.22, ring_col or shade(color, 0.6), k, TIN)
                break
            d -= l
    return p.group(m)


def bolts(p, pts, r=0.12, y=0.0, color=COPPER):
    for x, z in pts:
        p.bolt(x, z, r, y, color)
    return p


def letters_heap(p, x, y, z, r, h, n=90, seed=5):
    """Undelivered letters, a soft heap of them."""
    rr = random.Random(seed)
    m = p.mark()
    inks = ("#f3e6cc", "#f8f5ee", "#e9d3b0", "#f1c9c2", "#c9dbe8", "#f3e6cc", "#d8c39a")
    prints = [q for q in ("env_a", "env_b", "env_c", "env_d") if q in kit.DECALS]
    for i in range(n):
        a, q = rr.uniform(0, math.tau), math.sqrt(rr.random())
        zz = h * (1 - q ** 1.6) * rr.uniform(0.55, 1.0)
        k = p.mark()
        w, d = rr.choice(((0.95, 0.62), (1.1, 0.75), (0.8, 0.8), (1.25, 0.6)))
        c = rr.choice(inks)
        p.sheet(rect(w, d, 0, -d / 2), c, t=0.025, mat=PAPER, bevel=0.008, back=True)
        if prints and rr.random() < 0.55:
            p.printed(rr.choice(prints), 0, 0, d * 0.98, -0.012, 0, c, w=w * 0.98)
        p.group(k).turn(-90 + rr.uniform(-34, 34) * (0.4 + q), "X").turn(rr.uniform(-30, 30) * (0.4 + q), "Y").turn(rr.uniform(0, 360), "Z")
        p.move(math.cos(a) * q * r, math.sin(a) * q * r, zz + 0.05)
    return p.group(m).move(x, y, z)


# --- lights that are not tubes (bake_night.py) -----------------------------------------------------------------------------------------------------
def spot(x, y, z, tx, ty, tz, color, watts, angle=70, soft=0.5, r=0.25):
    """A lamp that shines from one point to another. For the LIGHTS (neon) and ALARMS of a place."""
    return {"kind": "SPOT", "at": (x, y, z), "to": (tx, ty, tz), "color": color, "watts": watts, "angle": angle, "soft": soft, "r": r}


def lamp(x, y, z, color, watts, r=0.3):
    return {"kind": "POINT", "at": (x, y, z), "color": color, "watts": watts, "r": r}


def screen_light(x, y, z, tx, ty, tz, color, watts, w, h):
    """Light from a whole surface, w by h, facing the second point."""
    return {"kind": "AREA", "at": (x, y, z), "to": (tx, ty, tz), "color": color, "watts": watts, "size": (w, h)}
