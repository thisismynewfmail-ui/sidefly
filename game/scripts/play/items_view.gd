class_name ItemsView
extends Node3D
## Everything there is to fly into, and what it does once you have it: coins in one draw call, power rings, cranes, letters,
## the gust you surf, the flock that carries you.

const COIN_SCALE := 0.86
const INKS := {"mint": Pal.MINT, "red": Pal.RED, "gold": Pal.GOLD, "violet": Pal.VIOLET, "blue": Pal.BLUE, "ink": Pal.INK_SOFT}


class Pickup:
	var it: LevelGen.Item
	var root: Node3D
	var body: Node3D
	var ring: Node3D
	var extra: Array[Node3D] = []
	var seed_ := 0.0
	var gone := -1.0
	var base := 1.0
	var off := Vector2.ZERO              ## pushed out of its place by somebody's wind
	var vel := Vector2.ZERO
	var tilt := 0.0
	var tilt_v := 0.0


class Coins:
	var mm: MultiMesh
	var gm: MultiMesh
	var buf := PackedFloat32Array()


var gen: LevelGen
var session: FlightSession
var fx: Fx
var _coins: Array[Coins] = []           ## cardboard blank, foil, golden ink
var _foil := 0
var _live := {}                         ## LevelGen.Item -> Pickup
var _fading: Array = []                 ## [x, y, z, vx, vy, t0, kind]
var _cursor := 0
var _waves := {}                        ## FlightSession.Wave -> Node3D
var _flock: Array[Node3D] = []
var _flock_in := 0.0
var _kite: Node3D
var _lantern: Node3D
var _comet: Node3D
var _string: MeshInstance3D
var _smoke := 0.0
var hush := false                       ## hide pick-ups (gallery shots)
var secret_near := {}                   ## nearest secret, for the compass
var birds: Birds                        ## wild cranes: the ones out there, and the ones that follow the letter
var me := Vector3.ZERO                  ## the letter as it is drawn
var aloft := false                      ## it flies on after the throw is over: through a gate
var _wild := {}                         ## LevelGen.Item -> Birds.Bird
var _train: Array[Birds.Bird] = []
var _path: Array[Vector4] = []          ## where the letter has been: x, y, z, when
var _sent := -1.0                       ## seconds since they set off for the counter, -1 before
var _to: Callable                       ## where the counter is, in the world
var _landed: Callable                   ## one of them has arrived, with so many cranes
var _beacons := {}                      ## key of a hidden thing -> its light


func _init() -> void:
	for id: String in ["it_coin", "it_coin_foil", "it_coin_ink"]:
		var c := Coins.new()
		c.mm = _multi(ItemKit.mesh(id), ItemKit.material("coin"), 0)
		if ItemKit.has(id + "__glow"):
			c.gm = _multi(ItemKit.mesh(id + "__glow"), ItemKit.glow("coin"), 32)
		_coins.append(c)
	_string = MeshInstance3D.new()
	_string.mesh = ImmediateMesh.new()
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.vertex_color_use_as_albedo = true
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	_string.material_override = sm
	_string.extra_cull_margin = 1e4
	add_child(_string)
	birds = Birds.new(0.85)
	add_child(birds)


func _multi(mesh: Mesh, mat: ShaderMaterial, _prio: int) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.custom_aabb = AABB(Vector3(-1e6, -1e5, -1e4), Vector3(2e6, 2e5, 2e4))
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	i.material_override = mat
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(i)
	return mm


func setup(g: LevelGen, s: FlightSession) -> void:
	if g != gen:
		for it: LevelGen.Item in _live:
			(_live[it] as Pickup).root.queue_free()
		_live.clear()
		_fading.clear()
		_cursor = 0
	gen = g
	session = s
	_foil = 1 if s.stats.coin_value > 10 else 0
	for w: Variant in _waves:
		(_waves[w] as Node3D).queue_free()
	_waves.clear()
	_drop_helpers()
	birds.list.clear()
	_wild.clear()
	_train.clear()
	_path.clear()
	_sent = -1.0
	for k: String in _beacons:
		(_beacons[k] as Node3D).queue_free()
	_beacons.clear()


func _drop_helpers() -> void:
	for n in _flock:
		n.queue_free()
	_flock.clear()
	for n: Node3D in [_kite, _lantern, _comet]:
		if n:
			n.queue_free()
	_kite = null
	_lantern = null
	_comet = null


# --- every frame ----------------------------------------------------------------------------------------------------

func show_view(x0: float, x1: float, dt: float) -> void:
	if gen == null:
		return
	var now := Stage.now
	for c in _coins:
		c.buf.clear()
	var items := gen.items
	var n := items.size()
	_cursor = clampi(_cursor, 0, n)
	while _cursor > 0 and items[_cursor - 1].x > x0 - 6.0:
		_cursor -= 1
	while _cursor < n and items[_cursor].x < x0 - 6.0:
		_cursor += 1
	var i := _cursor
	secret_near = {}
	if not hush:
		while i < n and items[i].x < x1 + 6.0:
			var it := items[i]
			i += 1
			if it.kind == &"coin":
				if not it.taken:
					_coin(2 if it.ink else _foil, it.gx, it.gy, 0.0, 0.0)
			elif it.kind == &"bird":
				if not it.taken and not _wild.has(it):
					_wild[it] = birds.add(Vector3(it.x, it.y, 0.0), int(it.x * 0.37))
			elif not _live.has(it) and not it.taken and _wanted(it):
				_live[it] = _make(it)
	for k in range(_fading.size() - 1, -1, -1):
		var f: Array = _fading[k]
		var u: float = (now - f[5]) / 0.20
		if u >= 1.0:
			_fading.remove_at(k)
			continue
		_coin(f[6], f[0] + f[3] * u * 0.20, f[1] + f[4] * u * 0.20 + 1.2 * u, 0.4 + u, u * u)
	for c in _coins:
		var m := c.buf.size() / 20
		for mm: MultiMesh in [c.mm, c.gm]:
			if mm:
				if mm.instance_count != m:
					mm.instance_count = m
				if m:
					mm.buffer = c.buf
	for it: LevelGen.Item in _live.keys():
		var p: Pickup = _live[it]
		if p.gone >= 0.0:
			p.gone += dt
			if p.gone > 0.30:
				p.root.queue_free()
				_live.erase(it)
				continue
		elif it.taken:
			p.gone = 0.0
		elif it.x < x0 - 12.0 or it.x > x1 + 12.0 or hush:
			p.root.queue_free()
			_live.erase(it)
			continue
		_animate(p, dt)
	_show_waves(dt)
	_show_helpers(dt)
	_show_birds(x0, x1, dt)
	_show_beacons(x0, x1)


func _coin(kind: int, x: float, y: float, z: float, shrink: float) -> void:
	var s := COIN_SCALE
	_coins[kind].buf.append_array([s, 0, 0, x, 0, s, 0, y, 0, 0, s, z, 1, 1, 1, 1, 0.0, shrink, 0, 0])


## Things already found do not come back.
func _wanted(it: LevelGen.Item) -> bool:
	match it.kind:
		&"crane": return not Game.d.cranes.has(it.v)
		&"letter": return not Game.d.letters.has(it.v)
		&"charm": return not Game.has_charm(Charms.LIST[it.v].id)
	return true


func take_coin(e: Dictionary) -> void:
	var kind := 2 if e.ink else _foil
	_fading.append([e.x, e.y, 0.0, session.m.vx * session.dir * 0.8, session.m.vy * 0.5, Stage.now, kind])


# --- pick-ups ---------------------------------------------------------------------------------------------------------

func _make(it: LevelGen.Item) -> Pickup:
	var p := Pickup.new()
	p.it = it
	p.seed_ = fmod(it.x * 0.137, 1.0)
	p.root = Node3D.new()
	p.root.position = Vector3(it.x, it.y, 0.0)
	add_child(p.root)
	var kind := String(it.kind)
	match kind:
		"crane":
			p.body = ItemKit.node("it_crane_gold")
			p.base = 0.78
		"letter":
			p.body = ItemKit.node("it_letter")
			p.base = 0.9
		"star":
			p.body = ItemKit.node("it_star")
		"charm":
			p.body = ItemKit.node("ch_" + String(Charms.LIST[it.v].id))
		_:
			var def: Dictionary = Powers.LIST[kind]
			var id: String = "it_" + ("crane" if kind == "cranes" else kind)
			p.ring = ItemKit.node("it_ring", INKS[def.ink])
			p.root.add_child(p.ring)
			p.body = ItemKit.node(id)
			p.base = 0.74
			if kind == "pinwheel":
				var st := ItemKit.node("it_pinstick")
				st.scale = Vector3.ONE * p.base
				p.root.add_child(st)
				p.extra.append(st)
	p.root.add_child(p.body)
	return p


func _animate(p: Pickup, dt: float) -> void:
	var t := Stage.now + p.seed_ * 40.0
	var it := p.it
	var near := 1.0 - clampf((Vector2(it.x, it.y).distance_to(Vector2(session.view_x(), session.view_y())) - 4.0) / 26.0, 0.0, 1.0)
	var pop := 1.0
	if p.gone >= 0.0:
		var u := p.gone / 0.30
		pop = (1.0 + 0.9 * u) * (1.0 - smoothstep(0.35, 1.0, u))
		p.root.position = p.root.position.lerp(Vector3(session.view_x(), session.view_y(), 0.0), 1.0 - exp(-dt * 14.0 * u))
	else:
		_sway(p, minf(dt, 0.05))
	if p.ring:
		p.ring.rotation.z = -t * 0.45
		p.ring.rotation.y = 0.16 * sin(t * 1.3)
		p.ring.scale = Vector3.ONE * (1.0 + 0.05 * sin(t * 3.0) + 0.07 * near) * (pop if p.gone < 0.0 else 1.0 + p.gone * 5.0) * (1.0 if p.gone < 0.12 else 0.0001)
	var b := p.body
	var s := p.base * pop
	b.rotation = Vector3.ZERO
	b.position = Vector3(0, 0.10 * sin(t * 2.2), 0.25)
	match it.kind:
		&"pinwheel":
			b.position = Vector3(0, 0, 0.25)
			b.rotation.z = -t * (3.0 + 9.0 * near)
		&"gear":
			b.rotation.z = -t * 1.2
		&"gust", &"wave":
			b.position.x = 0.22 * sin(t * 2.6)
			b.rotation.z = 0.07 * sin(t * 2.6 + 0.8)
		&"puff":
			b.rotation.z = 0.12 * sin(t * 1.4)
		&"cracker":
			b.rotation.z = 0.10 * sin(t * 9.0) + 0.10 * sin(t * 1.7)
			if fmod(t, 0.09) < dt:
				fx.put(Fx.SPARK, p.root.position + Vector3(1.1, 0.95, 0.5) * p.base, Vector3(fx.r(-2, 3), fx.r(1, 5), 0), fx.r(0.15, 0.4), 0.35, Color("ffc24a"), 1.0, 9.0, 1.0)
		&"kite":
			b.rotation.z = 0.16 * sin(t * 1.5)
			b.position.x = 0.15 * cos(t * 1.1)
		&"headline":
			b.rotation.z = 0.08 * sin(t * 2.0)
			b.rotation.y = 0.5 * sin(t * 1.6)
		&"magnet":
			b.rotation.z = 0.10 * sin(t * 13.0) * (0.3 + near)
		&"cranes":
			b.rotation.z = 0.12 * sin(t * 2.4)
		&"lantern":
			b.rotation.z = 0.08 * sin(t * 1.2)
		&"bolt":
			b.rotation.z = 0.05 * sin(t * 31.0)
			s *= 1.0 + 0.05 * sin(t * 23.0)
		&"comet":
			b.position += Vector3(0.2 * sin(t * 3.0), 0.12 * cos(t * 4.0), 0)
		&"punch":
			b.rotation.z = t * 0.35
		&"parcel":
			b.rotation.z = 0.10 * sin(t * 1.9)
			b.rotation.y = 0.35 * sin(t * 0.9)
		&"crane":
			b.position = Vector3(0.6 * sin(t * 0.9), 0.35 * sin(t * 1.8), 0.2)
			b.rotation = Vector3(0.12 * sin(t * 2.0), 0.35 * sin(t * 0.9 + 1.2), 0.1 * sin(t * 1.8))
			if fmod(t, 0.16) < dt:
				fx.put(Fx.STAR, p.root.position + b.position + fx.dir() * fx.r(0.4, 1.6), Vector3(0, 0.6, 0), fx.r(0.12, 0.28), 0.8, Color("ffd75e"), 1.0, 0.0, 1.0, 2.0)
		&"letter", &"charm":
			b.rotation = Vector3(0.0, 0.4 * sin(t * 1.3), 0.12 * sin(t * 1.7))
			if fmod(t, 0.2) < dt:
				fx.put(Fx.STAR, p.root.position + fx.dir() * fx.r(0.8, 1.8), Vector3(0, 0.5, 0), fx.r(0.12, 0.26), 0.8, Color("cfa8ff"), 1.0, 0.0, 1.0, 2.0)
		&"star":
			b.rotation.z = 0.2 * sin(t * 1.4)
			s *= 1.0 + 0.08 * sin(t * 4.0)
	b.rotation.z += p.tilt
	b.scale = Vector3.ONE * maxf(s, 0.0001)
	for e in p.extra:
		e.scale = Vector3.ONE * maxf(s, 0.0001)


## They hang in the air by nothing but good will: whoever shoots past pulls them along for a moment, and they swing back.
func _sway(p: Pickup, dt: float) -> void:
	var it := p.it
	if session.phase == FlightSession.Phase.AIR:
		var to := Vector2(it.x - session.view_x(), it.y - session.view_y())
		var k := 1.0 - to.length() / 7.0
		if k > 0.0:
			var wind := Vector2(session.m.vx * session.dir, session.m.vy)
			p.vel += wind * 0.5 * k * dt
			p.tilt_v -= wind.cross(to) * 0.10 * k * dt
	p.vel += (-31.0 * p.off - 1.9 * p.vel) * dt
	p.off += p.vel * dt
	p.tilt_v += (-44.0 * p.tilt - 2.3 * p.tilt_v) * dt
	p.tilt = clampf(p.tilt + p.tilt_v * dt, -0.7, 0.7)
	p.root.position = Vector3(it.x + p.off.x, it.y + p.off.y, 0.0)


# --- the gust you surf --------------------------------------------------------------------------------------------------

func _show_waves(dt: float) -> void:
	for w: FlightSession.Wave in session.waves:
		if _waves.has(w):
			continue
		var root := Node3D.new()
		add_child(root)
		for i in 5:
			var c := ItemKit.node("it_wave" if w.big else "it_gust")
			root.add_child(c)
		_waves[w] = root
	for w: Variant in _waves.keys():
		var root: Node3D = _waves[w]
		if not session.waves.has(w):
			root.queue_free()
			_waves.erase(w)
			continue
		var wave: FlightSession.Wave = w
		var born := clampf((wave.life - wave.left) / 0.35, 0.0, 1.0)
		var fade := clampf(wave.left / 0.7, 0.0, 1.0)
		var k := born * fade
		var t := Stage.now
		var big := 1.45 if wave.big else 1.0
		for i in root.get_child_count():
			var c := root.get_child(i) as Node3D
			var u := fmod(t * 0.9 + i * 0.2, 1.0)           # each curl rolls forward through the wave and starts again
			var x := lerpf(-6.5, 4.5, u) * big
			var g := gen.terrain.height(wave.x + x, session.clock)
			var hump := sin(u * PI)
			c.position = Vector3(wave.x + x, g + (0.9 + 2.0 * hump) * big, -1.4 + 0.7 * (i % 3))
			c.rotation.z = lerpf(0.55, -0.35, u)
			c.scale = Vector3.ONE * maxf(k * (0.35 + 1.05 * hump) * big, 0.0001)
		if fmod(t, 0.05) < dt:
			var x := wave.x + fx.r(-6.0, 8.0) * big
			fx.put(Fx.STREAK, Vector3(x, gen.terrain.height(x, session.clock) + fx.r(0.3, 5.5) * big, fx.r(-1.5, 1.0)), Vector3(wave.v * 1.5, fx.r(1.0, 5.0), 0), 0.10, 0.5, Color("b8fff0"), 0.8 * k, 0.0, 0.8, 0.0, 0.16)
			fx.put(Fx.SCRAP, Vector3(wave.x + fx.r(-6, 2) * big, gen.terrain.height(wave.x) + 0.3, fx.r(-1.5, 1.5)), Vector3(wave.v * fx.r(0.5, 1.0), fx.r(2.0, 7.0), 0), 0.18, 1.0, [Pal.PAPER, Pal.MINT, Color("d9b98a")][randi() % 3], 0.0, 8.0, 0.8, fx.r(-6, 6))


# --- helpers while they last ----------------------------------------------------------------------------------------------

func _show_helpers(dt: float) -> void:
	var s := session
	var pos := Vector3(s.view_x(), s.view_y(), 0.0)
	var t := Stage.now
	var im := _string.mesh as ImmediateMesh
	im.clear_surfaces()
	var lines: Array = []
	# cranes
	var want := s.t_cranes > 0.0 and s.active()
	_flock_in = move_toward(_flock_in, 1.0 if want else 0.0, dt * (2.4 if want else 1.0))
	if want and _flock.is_empty():
		for i in 5:
			var c := Node3D.new()
			c.add_child(ItemKit.node("it_crane_body"))
			for side in 2:
				var w := ItemKit.node("it_crane_wing")
				w.name = "W%d" % side
				c.add_child(w)
			add_child(c)
			c.position = pos + Vector3(-26.0 - i * 3.0, 10.0 + i * 2.0, -3.0)
			_flock.append(c)
	if _flock_in <= 0.0 and not _flock.is_empty():
		for c in _flock:
			c.queue_free()
		_flock.clear()
	for i in _flock.size():
		var c := _flock[i]
		var a := TAU * i / 5.0 + 0.4 * sin(t * 1.1 + i)
		var home := pos + Vector3(cos(a) * 3.3, 1.7 + sin(a) * 1.5, sin(a * 2.0) * 1.2)
		if not want:
			home = pos + Vector3(26.0 + i * 5.0, 26.0 + i * 3.0, -8.0)
		home.y = maxf(home.y, _floor(home.x, home.y) + 1.3)
		c.position = c.position.lerp(home, 1.0 - exp(-dt * (5.5 if want else 1.5)))
		c.position.y = maxf(c.position.y, _floor(c.position.x, c.position.y) + 1.0)
		c.scale = Vector3.ONE * 0.62
		c.rotation.z = 0.10 * sin(t * 2.0 + i)
		var beat := sin(t * 13.0 + i * 1.3)
		c.get_child(1).rotation.x = -0.15 + 0.85 * beat
		c.get_child(2).rotation = Vector3(0.15 - 0.85 * beat, PI, 0)
		c.get_child(2).scale = Vector3(-1, 1, 1)
		if want:
			lines.append([c.position + Vector3(0.3, -0.3, 0), pos + Vector3(0.2 * cos(a), 0.2, 0), Color("f6fbff")])
	# kite
	if s.t_kite > 0.0 and _kite == null:
		_kite = ItemKit.node("it_kite")
		_kite.position = pos + Vector3(2, 2, -0.6)
		add_child(_kite)
	if _kite:
		var on := s.t_kite > 0.0
		var home := pos + (Vector3(7.0, 6.2, -0.8) if on else Vector3(24, 34, -4))
		_kite.position = _kite.position.lerp(home + Vector3(0.6 * sin(t * 2.3), 0.5 * cos(t * 1.9), 0), 1.0 - exp(-dt * (6.0 if on else 1.2)))
		_kite.rotation.z = -0.35 + 0.14 * sin(t * 2.7)
		if on:
			lines.append([_kite.position + Vector3(-0.3, -1.4, 0), pos + Vector3(0.9, 0.1, 0), Color("fff4d6")])
		elif _kite.position.distance_to(home) < 9.0:
			_kite.queue_free()
			_kite = null
	# lantern
	if s.t_lantern > 0.0 and _lantern == null:
		_lantern = ItemKit.node("it_lantern")
		_lantern.scale = Vector3.ONE * 0.2
		_lantern.position = pos + Vector3(0, 2, 0)
		add_child(_lantern)
	if _lantern:
		var on := s.t_lantern > 0.0
		_lantern.scale = _lantern.scale.lerp(Vector3.ONE * 1.15, 1.0 - exp(-dt * 7.0))
		_lantern.position = _lantern.position.lerp(pos + Vector3(-0.4, 4.6, -0.3) if on else pos + Vector3(-6, 40, -6), 1.0 - exp(-dt * (8.0 if on else 0.9)))
		_lantern.rotation.z = 0.12 * sin(t * 1.7)
		if on:
			lines.append([_lantern.position + Vector3(-0.7, -2.2, 0), pos + Vector3(-0.6, 0.1, 0.2), Color("ffe2a0")])
			lines.append([_lantern.position + Vector3(0.7, -2.2, 0), pos + Vector3(0.8, 0.1, 0.2), Color("ffe2a0")])
		elif _lantern.position.y > pos.y + 32.0:
			_lantern.queue_free()
			_lantern = null
	# comet
	if s.t_comet > 0.0 and _comet == null:
		_comet = ItemKit.node("it_comet")
		_comet.scale = Vector3.ONE * 1.3
		add_child(_comet)
	if _comet:
		if s.t_comet > 0.0:
			_comet.position = pos + Vector3(2.9, 0.15 * sin(t * 9.0), -0.5)
			_comet.rotation.z = s.m.path_angle()
		else:
			_comet.position += Vector3(80.0, 20.0, 0) * dt
			if _comet.position.x > pos.x + 90.0:
				_comet.queue_free()
				_comet = null
	if lines.size():
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for l: Array in lines:
			_cord(im, l[0], l[1], l[2])
		im.surface_end()


## A piece of string with a little sag.
func _cord(im: ImmediateMesh, a: Vector3, b: Vector3, col: Color, w := 0.030) -> void:
	var sag := a.distance_to(b) * 0.05
	im.surface_set_color(col)
	var last := a
	for i in range(1, 7):
		var u := i / 6.0
		var q := a.lerp(b, u) - Vector3(0, sin(u * PI) * sag, 0)
		var d := (q - last).normalized()
		var n := Vector3(-d.y, d.x, 0) * w
		for v: Vector3 in [last - n, last + n, q + n, last - n, q + n, q - n]:
			im.surface_add_vertex(v)
		last = q


# --- wild cranes ------------------------------------------------------------------------------------------------------------

const BIRD := 0.88                       ## size of a wild crane

func _show_birds(x0: float, x1: float, dt: float) -> void:
	var t := Stage.now
	for it: LevelGen.Item in _wild.keys():
		var b: Birds.Bird = _wild[it]
		if it.taken:
			_wild.erase(it)
			b.data = {"t": 0.0}
			_train.append(b)
			continue
		if it.x < x0 - 14.0 or it.x > x1 + 14.0 or hush:
			_wild.erase(it)
			birds.drop(b)
			continue
		# in a small ring in the air, until something white comes flying
		var near := 1.0 - clampf((Vector2(it.gx - me.x, it.gy - me.y).length() - 5.0) / 20.0, 0.0, 1.0)
		var a := t * 0.8 + it.x
		b.go(Vector3(it.gx + 1.2 * cos(a), it.gy + 0.40 * sin(a * 2.0), 0.7 * sin(a)), 5.0, dt)
		b.rate = 7.0 + 9.0 * near
		b.wide = 0.62 + 0.25 * near
		b.size = lerpf(b.size, BIRD, 1.0 - exp(-dt * 6.0))
		b.face(dt, PI if me.x < it.gx else 0.0)
	_follow(dt)
	birds.show_all()


## How low a crane may be at x: over the street with all its hills, or over a roof that is just passing.
func _floor(x: float, y: float) -> float:
	var g := gen.terrain.height(x, session.clock)
	var r := session.roof(x)
	if not r.is_empty() and y > float(r.top) - 0.8:
		return r.top
	return g


## The ones that came along fly in a wedge along the way the letter took, so a loop runs through the whole flock.
func _follow(dt: float) -> void:
	var s := session
	var now := Stage.now
	if _sent >= 0.0:
		_send(dt)
		return
	if s.active() or aloft:
		_path.append(Vector4(me.x, me.y, me.z, now))
		if _path.size() > 400:
			_path = _path.slice(120)
	if _train.is_empty():
		return
	var k := _path.size() - 1
	var down := s.phase == FlightSession.Phase.DONE and not aloft
	for i in _train.size():
		var b := _train[i]
		b.data.t += dt
		var side := 1.0 if i % 2 == 0 else -1.0
		var row := float(i / 2)
		if down:                                                       # they sit down around it and hop about
			var x := me.x - s.dir * (2.7 + 1.35 * i) if i < 9 else me.x + s.dir * (2.7 + 1.35 * (i - 9))
			var hop := maxf(sin(now * 5.0 + i * 2.1), 0.0) * (1.0 if fmod(now * 0.31 + i * 0.37, 1.0) < 0.4 else 0.0)
			b.go(Vector3(x, gen.terrain.height(x, s.clock) + 0.42 + 0.35 * hop, 0.1 + 0.4 * side), 3.6, dt)
			b.p.y = maxf(b.p.y, gen.terrain.height(b.p.x, s.clock) + 0.42)
			var sits := b.v.length() < 2.5
			b.open = move_toward(b.open, 0.22 * hop if sits else 1.0, dt * 3.0)
			b.rate = 11.0
			b.face(dt, 0.0 if s.dir > 0.0 else PI)
			continue
		var late := now - 0.16 - 0.10 * i
		while k > 0 and _path[k].w > late:
			k -= 1
		var q := _path[k] if not _path.is_empty() else Vector4(me.x, me.y, 0, now)
		var ahead := _path[mini(k + 3, _path.size() - 1)] if not _path.is_empty() else q
		var d := Vector2(ahead.x - q.x, ahead.y - q.y)
		d = d.normalized() if d.length() > 0.01 else Vector2(s.dir, 0)
		var across := Vector2(-d.y, d.x) * side * (0.75 + 0.42 * row)
		var home := Vector3(q.x, q.y, q.z) - Vector3(d.x, d.y, 0) * (1.5 + 0.42 * i) + Vector3(across.x, across.y + 0.18 * sin(now * 2.7 + i * 1.7), side * (0.5 + 0.2 * row))
		# near the ground the wedge folds up: whoever would fly too low rises beside the others, a little higher in every row,
		# and nobody goes behind the letter, where the street things are
		var low := _floor(home.x, home.y) + 0.95 + 0.16 * (i % 3)
		if home.y < low + 1.2:
			var u := home.y - low
			home.y = low + (0.0 if u < -1.2 else (u + 1.2) * (u + 1.2) / 4.8)
		if home.y < low + 4.0 and q.z > -0.5:
			home.z = maxf(home.z, -0.25)
		b.go(home, lerpf(3.0, 13.0, smoothstep(0.0, 0.9, b.data.t)), dt)
		b.p.y = maxf(b.p.y, _floor(b.p.x, b.p.y) + 0.80)
		b.open = move_toward(b.open, 1.0, dt * 5.0)
		b.rate = 8.0 + clampf(s.m.speed(), 0.0, 40.0) * 0.28 + 1.2 * sin(i * 3.1)
		b.wide = 0.8
		b.size = lerpf(b.size, BIRD, 1.0 - exp(-dt * 6.0))
		b.face(dt, 0.0 if s.dir > 0.0 else PI)


## Off to the counter, one after the other. total cranes, spread over the birds that are here; who came for free drops in from above.
func deliver(total: int, to: Callable, landed: Callable) -> void:
	if total <= 0:
		return
	_to = to
	_landed = landed
	_sent = 0.0
	for i in range(_train.size(), mini(total, maxi(_train.size(), 4))):
		var b := birds.add(me + Vector3(-34.0 - i * 2.0, 22.0 + i * 1.6, -2.0), i * 7)
		b.size = BIRD
		b.data = {"t": 0.0}
		_train.append(b)
	var n := mini(_train.size(), total)
	for i in _train.size():
		var b := _train[i]
		b.data["n"] = (i + 1) * total / n - i * total / n if i < n else 0
		b.data["at"] = -0.13 * i
		b.data["from"] = b.p


func delivering() -> bool:
	return _sent >= 0.0


## Everybody home, at once.
func rush() -> void:
	if _sent < 0.0:
		return
	for b in _train:
		birds.drop(b)
		if int(b.data.get("n", 0)) > 0:
			_landed.call(int(b.data.n))
	_train.clear()
	_sent = -1.0


func _send(dt: float) -> void:
	_sent += dt
	var goal: Vector3 = _to.call()
	for b: Birds.Bird in _train.duplicate():
		b.data.at += dt / 0.85
		var u := clampf(b.data.at, 0.0, 1.0)
		if u <= 0.0:
			b.open = move_toward(b.open, 0.3, dt * 2.0)
			b.face(dt, b.yaw)
			continue
		var from: Vector3 = b.data.from
		var mid := from.lerp(goal, 0.35) + Vector3(-5.0, 6.5, 2.0)
		var e := Ui.ease_io(u)
		var q := from.lerp(mid, e).lerp(mid.lerp(goal, e), e)
		b.v = (q - b.p) / maxf(dt, 0.0001)
		b.p = q
		b.open = 1.0
		b.rate = 17.0
		b.size = lerpf(BIRD, BIRD * 0.55, e)
		b.face(dt, 0.0)
		if fmod(b.data.at, 0.08) < dt / 0.85:
			fx.put(Fx.STAR, b.p, fx.dir() * 1.2, fx.r(0.10, 0.24), 0.5, Color("cdb0ff"), 0.9, 1.0, 1.0, 3.0)
		if u >= 1.0:
			_train.erase(b)
			birds.drop(b)
			if int(b.data.n) > 0:
				_landed.call(int(b.data.n))
	if _train.is_empty():
		_sent = -1.0


# --- where a little bird has been ------------------------------------------------------------------------------------------------------------

## A shaft of violet light stands over everything Madame Crease gave away.
func _show_beacons(x0: float, x1: float) -> void:
	if Game.d.beacons.is_empty():
		return
	for it in gen.items:
		if it.kind != &"crane" and it.kind != &"letter":
			continue
		var key := "%s:%d" % [it.kind, it.v]
		var here: bool = it.x > x0 - 20.0 and it.x < x1 + 20.0 and not it.taken and not hush and Game.d.beacons.has(key)
		if here and not _beacons.has(key):
			var n := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(9.0, 90.0)
			q.center_offset = Vector3(0, 45.0, 0)
			n.mesh = q
			var m := ShaderMaterial.new()
			m.shader = preload("res://shaders/beacon.gdshader")
			m.render_priority = 22
			n.material_override = m
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.position = Vector3(it.x, it.y - 0.6, -1.2)
			add_child(n)
			_beacons[key] = n
		elif not here and _beacons.has(key):
			(_beacons[key] as Node3D).queue_free()
			_beacons.erase(key)
