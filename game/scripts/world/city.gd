class_name City
extends Node3D
## The city itself: storeys stacked into towers, street furniture, traffic. Built around the camera, deterministic,
## one MultiMesh per prop.


const CEILING := 138.0               ## above it only a roof may follow: the sky hangs from a beam at 183


class Lane:
	var id := 0
	var kind := "towers"             ## towers, props, deck, air
	var z := -20.0
	var y := 0.0
	var s := 1.0
	var step := 96.0                 ## metres per chunk
	var d: Dictionary                ## the rules, from looks.gd
	var cache := {}
	var from := 1
	var to := 0
	var loose := false               ## what stands here can be pushed


class Prop:
	var name := ""
	var mesh: Mesh
	var glow: Mesh
	var print_: Mesh
	var w := 1.0
	var h := 1.0
	var x0 := 0.0
	var mm: MultiMesh
	var gm: MultiMesh
	var pm: MultiMesh
	var buf := PackedFloat32Array()
	var n := 0
	var foot := Vector2.ZERO         ## where it touches the ground, left and right; only for what stands on the pavement


var props := {}                      ## name -> Prop
var lanes: Array[Lane] = []
var traffic: Array[Dictionary] = []
var on_road := PackedFloat32Array()              ## where the cars are right now
var seed_ := 1
var terrain: Terrain
var length := 1000.0
var clear: Array[Vector2] = []       ## stretches of street kept free for set pieces

var _shades: Shades
var pavement := Pavement.new()       ## pushes and wind for what stands down there
var kerb := -1e9                     ## what stands on the pavement ends here, or somebody drives into it

var still_mat: ShaderMaterial        ## no growing, no bending: movers, portraits
var still_print: ShaderMaterial


func setup(world_index: int, look: Dictionary, t: Terrain) -> void:
	terrain = t
	length = t.length
	pavement.water = t.water
	pavement.pull = float(Worlds.get_def(world_index).gravity)
	if not t.water:
		_shades = Shades.new(t, true)
		add_child(_shades)
	seed_ = int(Worlds.get_def(world_index).seed)
	_load_set(look.set, look)
	for d: Dictionary in look.get("road", []):
		if not d.get("air", false) and float(d.z) < -4.0:
			kerb = maxf(kerb, float(d.z) + 0.62)
	var n := 0
	for d: Dictionary in look.lanes:
		var l := Lane.new()
		l.id = n
		l.kind = d.kind
		l.z = d.z
		l.y = d.get("y", 0.0)
		l.s = d.get("s", 1.0)
		l.step = d.get("step", 96.0)
		l.d = d
		l.loose = l.kind == "props" and l.z > -12.0
		if l.loose:
			for k: String in d.names:            # measured now, not when the first of them comes into view
				props[k].foot = Pavement.stand(props[k].mesh, props[k])
		lanes.append(l)
		n += 1
	for d: Dictionary in look.get("traffic", []):
		_add_traffic(d)
	_line_up()


## Leave room on this side of the street for something bigger.
func keep_clear(x0: float, x1: float) -> void:
	clear.append(Vector2(x0, x1))
	for l in lanes:
		l.cache.clear()
		l.from = 1
		l.to = 0


func _load_set(set_name: String, look: Dictionary) -> void:
	var key: Texture2D = load("res://assets/props/%s_key.webp" % set_name)
	var neon: Texture2D = load("res://assets/props/%s_neon.webp" % set_name)
	# how a prop comes into the world: storeys drop, street things pop up, the street is just there
	var how := {}
	for k: String in ["drop", "pop", "deck", "still"]:
		var grow: float = {"drop": 1.0, "pop": 2.0, "deck": 0.0, "still": 0.0}[k]
		how[k] = [Stage.scrap_material(key, neon, grow), Stage.glow_material(grow), Stage.scrap_material(key, neon, grow, true)]
	still_mat = how.still[0]
	still_print = how.still[2]
	for k: String in ["deck", "pop"]:
		for m: ShaderMaterial in how[k]:
			m.set_shader_parameter("bend", 1.0)
			m.set_shader_parameter("road", Vector4(terrain.a1, terrain.k1, terrain.a2, terrain.k2))
			m.set_shader_parameter("road2", Vector4(terrain.p1, terrain.p2, terrain.length, 1.0 if terrain.water else 0.0))
	if terrain.water:
		for m: ShaderMaterial in how.deck:              # quays stand still while the boats bob
			m.set_shader_parameter("bend", 0.0)
	var meshes := Stage.load_props(set_name)
	var pops: Array = look.get("pops", [])
	var movers: Array = look.get("movers", [])
	for k: String in meshes:
		if k.contains("__"):
			continue
		var p := Prop.new()
		p.name = k
		p.mesh = meshes[k]
		p.glow = meshes.get(k + "__glow")
		var b := p.mesh.get_aabb()
		p.w = b.size.x
		p.h = b.end.y
		p.x0 = b.position.x
		p.print_ = meshes.get(k + "__print")
		var kind := "deck" if k.contains("_deck") else ("pop" if pops.has(k) else ("still" if movers.has(k) else "drop"))
		p.mm = _multi(p.mesh, how[kind][0], 0)
		if p.print_:
			p.pm = _multi(p.print_, how[kind][2], 10)
		if p.glow:
			p.gm = _multi(p.glow, how[kind][1], 30)
		props[k] = p


func _multi(mesh: Mesh, mat: Material, prio: int) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.custom_aabb = AABB(Vector3(-1e5, -1e4, -1e4), Vector3(2e5, 2e4, 2e4))
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	if prio:
		mat.render_priority = prio
	i.material_override = mat
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(i)
	return mm


## Fill the view. half.call(z) gives the half width seen at depth z.
func show_view(cx: float, half: Callable, dt: float) -> void:
	var dirty := false
	for l in lanes:
		var hw: float = half.call(l.z) + float(l.d.get("margin", 34.0)) * l.s
		var a := floori((cx - hw) / l.step)
		var b := floori((cx + hw) / l.step)
		if a != l.from or b != l.to:
			l.from = a
			l.to = b
			dirty = true
	if dirty:
		_fill()
	pavement.step(dt)
	_drive(cx, half, dt)


func _fill() -> void:
	for k: String in props:
		var p: Prop = props[k]
		p.n = 0
		p.buf.clear()
	pavement.begin()
	for l in lanes:
		for k in range(l.from, l.to + 1):
			if not l.cache.has(k):
				l.cache[k] = _chunk(l, k)
			var c: Array = l.cache[k]
			for i in c.size():
				var it: Array = c[i]
				var p: Prop = props[it[0]]
				if l.loose:
					pavement.place(Vector3i(l.id, k, i), p, p.n, it[1], it[2].r)
				_put(p, it[1], it[2])
		if l.cache.size() > 40:
			for k: int in l.cache.keys():
				if k < l.from - 6 or k > l.to + 6:
					l.cache.erase(k)
	pavement.finish(_shades)
	for k: String in props:
		var p: Prop = props[k]
		if traffic.any(func(t: Dictionary) -> bool: return t.prop == k):
			continue
		_push(p)


func _put(p: Prop, t: Transform3D, c: Color) -> void:
	p.buf.append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y,
		t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z, 1.0, 1.0, 1.0, 1.0, c.r, c.g, c.b, c.a])
	p.n += 1


func _push(p: Prop) -> void:
	for mm: MultiMesh in [p.mm, p.gm, p.pm]:
		if mm == null:
			continue
		if mm.instance_count != p.n:
			mm.instance_count = p.n
		if p.n:
			mm.buffer = p.buf


func _chunk(l: Lane, k: int) -> Array:
	var out := []
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed_, l.id, k])
	var x0 := k * l.step
	match l.kind:
		"deck":
			var names: Array = l.d.names
			var n := roundi(l.step / 24.0)
			for i in n:
				var q := r.randi() % 100
				var pick: String = names[0 if q < 40 else (1 if q < 70 else 2)]
				out.append([pick, Transform3D(Basis.IDENTITY, Vector3(x0 + 12.0 + i * 24.0, l.y, l.z)), Color(r.randf(), 0, 0, 0)])
		"towers":
			_next_door = ["", ""]
			var x := x0 + r.randf_range(l.d.gap[0], l.d.gap[1]) * 0.5
			while x < x0 + l.step:
				x = _tower(l, r, x, x0 + l.step, out)
				x += r.randf_range(l.d.gap[0], l.d.gap[1])
		"props":
			var x := x0 + r.randf_range(l.d.gap[0], l.d.gap[1]) * 0.5
			while x < x0 + l.step - 2.0:
				var nm: String = _pick(l.d.names, r)
				var p: Prop = props[nm]
				var s := l.s * r.randf_range(0.92, 1.10)
				var free := true
				for c in clear:
					if x > c.x - p.w and x < c.y:
						free = false
				if free and x > float(l.d.get("start", -1e9)):
					var b := Basis.from_scale(Vector3.ONE * s).rotated(Vector3.UP, r.randf_range(-0.12, 0.12))
					var z := l.z + r.randf_range(-1.0, 1.0) * float(l.d.get("depth", 1.0))
					if l.z > -12.0:                          # between the letter and the first lane, whatever its size
						var box := p.mesh.get_aabb()
						z = minf(maxf(z, kerb - box.position.z * s), -0.8 - box.end.z * s)
					out.append([nm, Transform3D(b, Vector3(x - p.x0 * s, l.y, z)), Color(r.randf(), 1.0 / p.h if Pavement.is_stem(nm) else 0.0, 0, 0)])
				x += p.w * s + r.randf_range(l.d.gap[0], l.d.gap[1])
		"air":
			if r.randf() < float(l.d.get("chance", 0.6)):
				var nm: String = _pick(l.d.names, r)
				var x := x0 + r.randf() * l.step
				out.append([nm, Transform3D(Basis.from_scale(Vector3.ONE * l.s), Vector3(x, l.y + r.randf_range(l.d.high[0], l.d.high[1]), l.z)), Color(r.randf(), 0.3, 0, 0)])
	return out


var _next_door := ["", ""]            ## ground floor and roof of the house before

## Neighbours never have the same shop or the same roof. Throws no dice, so the rest of the street stays as it is.
func _other(d: Dictionary, nm: String, i: int) -> String:
	if nm == _next_door[i] and d.size() > 1:
		var k := d.keys()
		nm = k[(k.find(nm) + 1) % k.size()]
	_next_door[i] = nm
	return nm


## One tower: a ground floor, storeys, a crown. Slightly crooked, like anything stacked by hand.
func _tower(l: Lane, r: RandomNumberGenerator, x: float, end: float, out: Array) -> float:
	var s := l.s * r.randf_range(0.92, 1.10)
	var y := l.y
	var base := _other(l.d.base, _pick(l.d.base, r), 0)
	var w: float = props[base].w * s
	if x + w > end + float(l.d.gap[0]) * 0.5:        # it would stand in the first tower of the next block
		return end
	if l.z > -40.0:
		for c in clear:
			if x + w > c.x and x < c.y:
				return c.y
	var cx := x + w * 0.5
	var floors := r.randi_range(l.d.floors[0], l.d.floors[1])
	if r.randf() < float(l.d.get("tall", 0.2)):
		floors += r.randi_range(2, 5)
	var low := l.z <= -40.0 and l.z > -120.0 and _behind(cx, w * 0.3)
	var last := ""
	var lean := r.randf_range(-1.0, 1.0) * float(l.d.get("lean", 0.35))
	var sd := r.randf()
	for i in floors + 2:
		var nm := base
		if i > 0:
			for t in 4:
				nm = _pick(l.d.crown if i == floors + 1 else l.d.mid, r)
				if nm != last:
					break
			if i == floors + 1:
				nm = _other(l.d.crown, nm, 1)
		var p: Prop = props.get(nm)
		if p == null:
			push_error("the set has no storey " + nm)
			continue
		var off := r.randf_range(-1.0, 1.0) * float(l.d.get("jitter", 2.2)) * s if i > 0 else 0.0
		var b := Basis.from_scale(Vector3.ONE * s).rotated(Vector3.FORWARD, r.randf_range(-0.012, 0.012) * (1.0 if i > 0 else 0.0))
		b = b.rotated(Vector3.UP, r.randf_range(-0.07, 0.07))
		var pos := Vector3(cx + off + lean * i, y, l.z + r.randf_range(-0.5, 0.5))
		if i > 0 and i <= floors and (low or y + p.h * s > CEILING):      # all dice are thrown, so nothing else in the city moves
			last = nm
			continue
		out.append([nm, Transform3D(b, pos), Color(fmod(sd + i * 0.137, 1.0), minf(i / 9.0, 1.0), 0, 0)])
		y += p.h * s - 0.05
		last = nm
	return x + w


## Second row, right behind something big: there the roofs stay low, so that it stands against the haze.
func _behind(cx: float, half_: float) -> bool:
	return clear.any(func(c: Vector2) -> bool: return cx + half_ > c.x - 4.0 and cx - half_ < c.y + 4.0)


static func _pick(d: Dictionary, r: RandomNumberGenerator) -> String:
	var total := 0
	for k: String in d:
		total += d[k]
	var n := r.randi() % total
	for k: String in d:
		n -= d[k]
		if n < 0:
			return k
	return d.keys()[0]


# --- traffic ------------------------------------------------------------------------------------------------------------

func _add_traffic(d: Dictionary) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed_, "traffic", d.prop, d.z])
	var t := {"prop": d.prop, "z": d.z, "y": d.get("y", 0.0), "s": d.get("s", 1.0), "road": d.get("road", false), "bob": d.get("bob", 0.0), "cars": []}
	# d.n is what a usual view shows; the loop is longer than that
	var usual := maxf(160.0, 2.0 * (Stage.HALF * 1.778 * (70.0 - float(d.z)) + 20.0))
	for i in maxi(1, roundi(int(d.n) * loop(d.z) / usual)):
		var v := r.randf_range(d.speed[0], d.speed[1])
		t.cars.append({"x": r.randf(), "v": v, "y": r.randf_range(0.0, float(d.get("spread", 0.0))), "seed": r.randf()})
	traffic.append(t)


## One lane, one speed, and the kinds take turns: nobody drives through anybody.
func _line_up() -> void:
	var lane := {}
	for t in traffic:
		if t.road:
			if not lane.has(t.z):
				lane[t.z] = []
			(lane[t.z] as Array).append((t.cars as Array).duplicate())
	for z: float in lane:
		var kinds: Array = lane[z]
		kinds.sort_custom(func(a: Array, b: Array) -> bool: return a.size() > b.size())
		var all: int = kinds.reduce(func(n: int, k: Array) -> int: return n + k.size(), 0)
		var speed: float = (kinds[0] as Array).reduce(func(s: float, c: Dictionary) -> float: return s + float(c.v), 0.0) / kinds[0].size()
		var due := []                                        # each kind spread evenly over the lane, then everybody moves up
		for k: Array in kinds:
			for i in k.size():
				due.append([(i + 0.5) / k.size(), k[i]])
		due.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
		for i in all:
			var c: Dictionary = due[i][1]
			c.x = (i + 0.45 * float(c.x)) / all
			c.v = speed


## The stretch of road the traffic goes round on. As long as the widest view: zooming must not shuffle the cars.
func loop(z: float) -> float:
	return snappedf(2.0 * Stage.HALF * _wide * (140.0 - z) + 50.0, 10.0)


## Where one of them is right now, for somebody who looks at cx.
func car_x(t: Dictionary, c: Dictionary, cx: float) -> float:
	var l := loop(t.z)
	return cx + fposmod(c.x * l + c.v * Stage.now - cx, l) - l * 0.5


var _wide := 2.4                      ## the window, width by height, or a very wide one

func _drive(cx: float, half: Callable, _dt: float) -> void:
	_wide = maxf(2.4, (half.call(-100.0) - half.call(0.0)) / (100.0 * Stage.HALF))
	var now: float = Stage.now
	var used := {}
	on_road.clear()
	for t in traffic:
		var p: Prop = props[t.prop]
		if not used.has(t.prop):
			used[t.prop] = true
			p.buf.clear()
			p.n = 0
		var hw: float = half.call(t.z) + 20.0
		for c: Dictionary in t.cars:
			var x := car_x(t, c, cx)
			if absf(x - cx) > hw:
				continue
			var y: float = t.y + c.y
			if t.road:
				y += terrain.height(x, now)
				on_road.append(x)
			if t.bob:
				y += sin(now * 1.7 + c.seed * 20.0) * t.bob
			var b := Basis.from_scale(Vector3(t.s if c.v > 0 else -t.s, t.s, t.s))
			if c.v < 0:
				b = Basis.from_scale(Vector3.ONE * float(t.s)).rotated(Vector3.UP, PI)
			_put(p, Transform3D(b, Vector3(x, y, t.z)), Color(c.seed, 0, 0, 0))
	for k: String in used:
		_push(props[k])
