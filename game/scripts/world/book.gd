class_name Book
extends Nook
## The map: a pop-up book standing on a desk at night, one page per district, folded like an accordion. A glass tube along
## its foot fills with light as far as you have come. The letter hops along on its own shadow, and at the end hangs the Moon.

signal step(kind: String)                  ## "hop", "land", "gate", "open": for sounds and the caption

const PAGE := 30.0
const PAGES := 6
const RUN := 27.0                          ## of each page, how much is road
const EDGE_Y := 1.15                       ## where the token rides, above the shelf

var token: PlaneView
var pages: Array[Dictionary] = []
var moon: Node3D
var moon_mats: Array = []
var cap: Node3D                             ## the Moon's nightcap: only once somebody has handed it over
var focus_x := 0.0
var at_page := 0
var x_now := 0.0                           ## token, along the whole book
var busy := false
var close := 0.0                           ## 1: lean in
var _cam_x := 0.0
var _hop := 0.0
var _tilt := 0.10
var _tube: MeshInstance3D
var _fire: ShaderMaterial
var _dash: MultiMesh
var _pins: Node3D
var _flag: Node3D
var _lock: Node3D
var _dust: Fx
var _snap := true


func _init() -> void:
	super()
	paint_sky(Color("050716"), Color("0d1238"), Color("2a1b52"), Color(0.10, 0.09, 0.26, 0.55), 0.9)
	for i in 3:
		put("wk_bench", Vector3(20.0 + i * 108.0, -1.9, 12.6), 1.0)
	put("wk_jar", Vector3(-12.5, -1.9, 9.0), 0.95)
	put("wk_spool", Vector3(52.0, -1.9, 9.6), 0.8, 0.2)
	put("wk_jar", Vector3(149.0, -1.9, 9.6), 0.85, 0.6)
	for i in PAGES:
		_page(i)
	_moon()
	# the tube along the foot
	_tube = MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.24
	cyl.bottom_radius = 0.24
	cyl.height = PAGE * PAGES
	cyl.radial_segments = 10
	cyl.rings = 60
	_tube.mesh = cyl
	_tube.rotation.z = -PI * 0.5
	_tube.position = Vector3(PAGE * PAGES * 0.5, -0.95, 7.28)
	_fire = ShaderMaterial.new()
	_fire.shader = load("res://shaders/tube.gdshader")
	_fire.set_shader_parameter("length", PAGE * PAGES)
	_tube.material_override = _fire
	add_child(_tube)
	var halo := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(PAGE * PAGES, 4.2)
	halo.mesh = q
	halo.position = _tube.position + Vector3(0, 0, 0.05)
	var hm := ShaderMaterial.new()
	hm.shader = load("res://shaders/tube_glow.gdshader")
	hm.set_shader_parameter("length", PAGE * PAGES)
	hm.render_priority = 20
	halo.material_override = hm
	add_child(halo)
	_glow = hm
	# the thread the letter leaves behind
	_dash = MultiMesh.new()
	_dash.transform_format = MultiMesh.TRANSFORM_3D
	var b := BoxMesh.new()
	b.size = Vector3(0.62, 0.15, 0.12)
	_dash.mesh = b
	var dn := MultiMeshInstance3D.new()
	dn.multimesh = _dash
	var dm := StandardMaterial3D.new()
	dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dm.albedo_color = Color("fff4d6")
	dn.material_override = dm
	add_child(dn)
	_pins = Node3D.new()
	add_child(_pins)
	_flag = put("mp_flag", Vector3.ZERO, 0.95)
	token = PlaneView.new()
	token.scale = Vector3.ONE * 2.5
	add_child(token)
	_dust = Fx.new()
	add_child(_dust)

var _glow: ShaderMaterial


func _page(i: int) -> void:
	var root := Node3D.new()
	root.position = Vector3(i * PAGE, 0, 0)
	add_child(root)
	var p := {"root": root, "lit": 0.0, "want": 0.0, "up": 0.0, "cards": [], "i": i}
	p.mats = kit.own({"tint": Color(0.02, 0.025, 0.06, 0.0)})
	put("mp_ledge", Vector3(PAGE * 0.5, 0, 0), 1.0, 0.0, root, p.mats)
	var turn := 0.105 * (1.0 if i % 2 == 0 else -1.0)
	put("mp_page", Vector3(PAGE * 0.5, 0, -1.9), 1.0, turn, root, p.mats)
	put("mp_hinge", Vector3(0, 0, -0.2 if i % 2 == 0 else -3.4), 1.0, 0.0, root)
	var id: String = Worlds.get_def(i).id
	for c: Array in [["far", 1.1, 112.0], ["mid", 2.9, 84.0], ["near", 4.6, 58.0]]:
		var path := "res://assets/map/%s_%s.webp" % [id, c[0]]
		if not ResourceLoader.exists(path):
			continue
		var n := MeshInstance3D.new()
		var q := QuadMesh.new()
		var w := 27.6
		q.size = Vector2(w, w * float(c[2]) / 160.0)
		q.center_offset = Vector3(0, q.size.y * 0.5, 0)
		n.mesh = q
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/cutout.gdshader")
		m.set_shader_parameter("pic", load(path))
		m.set_shader_parameter("dim", {"far": 0.55, "mid": 0.80, "near": 1.0}[c[0]])
		n.material_override = m
		n.position = Vector3(PAGE * 0.5, 0.0, c[1])
		root.add_child(n)
		p.cards.append({"node": n, "mat": m, "late": {"far": 0.0, "mid": 0.12, "near": 0.24}[c[0]]})
	var nm := Node3D.new()
	nm.position = Vector3(PAGE * 0.5, 18.4, 5.6)
	root.add_child(nm)
	var piece := put("nm_%d" % i, Vector3.ZERO, minf(0.62, 17.0 / [20.8, 29.6, 30.4, 45.8, 36.4, 20.8][i]), 0.0, nm)
	p.name = nm
	p.board = piece
	p.medal = 0
	pages.append(p)


func _moon() -> void:
	moon = Node3D.new()
	add_child(moon)
	moon_mats = kit.own({"lift": 0.9, "doze": 1.0, "watch": 1.0})
	put("mo_ball", Vector3.ZERO, 1.0, 0.0, moon, moon_mats)
	put("mo_ring", Vector3.ZERO, 1.0, 0.0, moon, moon_mats)
	cap = put("mo_cap", Vector3(-3.6, 7.4, 1.0), 0.86, 0.0, moon, moon_mats)
	cap.rotation.z = 0.42
	put("ti_chain", Vector3(0, 9.6, -0.5), 1.4, 0.0, moon)
	var h := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(46, 46)
	h.mesh = q
	h.position.z = -6.0
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/halo.gdshader")
	m.set_shader_parameter("col", Color(1.0, 0.90, 0.66))
	m.set_shader_parameter("power", 0.42)
	m.set_shader_parameter("core", 0.43)
	h.material_override = m
	moon.add_child(h)


# --- state ------------------------------------------------------------------------------------------------------------------------------------

## Place in the book of x metres in a district.
static func book_x(world: int, x: float) -> float:
	if world >= PAGES:
		return PAGE * PAGES + 4.0 + 6.0 * (1.0 - exp(-x / 8000.0))
	var f := clampf(x / Worlds.get_def(world).length, 0.0, 1.0)
	return world * PAGE + (PAGE - RUN) * 0.5 + RUN * f


## And back: metres into a district.
static func metres(world: int, bx: float) -> float:
	return clampf((bx - world * PAGE - (PAGE - RUN) * 0.5) / RUN, 0.0, 1.0) * float(Worlds.get_def(world).length)


## Set everything as it is now. unlocked and at: before a change is played, they may lag behind the save.
func prepare(world: int, x: float, unlocked: int) -> void:
	token.set_paper(Game.d.paper)
	cap.visible = Game.d.album.has("sun")
	token.set_levels(Game.d.levels)
	for i in PAGES:
		var p := pages[i]
		p.want = 1.0 if i <= unlocked else 0.0
		p.lit = p.want
		p.up = 1.0
		_dress(p, unlocked)
	_place_lock(unlocked + 1)
	x_now = book_x(world, x)
	at_page = mini(world, PAGES - 1)
	focus_x = x_now
	_hop = 0.0
	_dash.instance_count = 0
	_fill_to(maxf(book_x(unlocked, Game.d.x[unlocked]) if unlocked < PAGES else PAGE * PAGES, x_now))
	_put_pins(world)
	_snap = true
	busy = false
	(moon_mats[0] as ShaderMaterial).set_shader_parameter("doze", 0.0 if Game.d.finished else 1.0)


func _dress(p: Dictionary, unlocked: int) -> void:
	var i: int = p.i
	var cls: int = Game.d["class"][i]
	if p.medal != cls and cls > 0:
		if p.has("medal_node"):
			p.medal_node.queue_free()
		p.medal_node = put("md_%d" % cls, Vector3(PAGE - 4.2, 14.4, 6.0), 0.62, 0.0, p.root)
		p.medal_node.rotation.z = -0.08
		p.medal = cls
	p.name.visible = i <= unlocked
	_shade(p)


func _shade(p: Dictionary) -> void:
	var k: float = 0.80 * (1.0 - p.lit)
	for m: ShaderMaterial in p.mats:
		m.set_shader_parameter("tint", Color(0.02, 0.025, 0.06, k))
	for c: Dictionary in p.cards:
		(c.mat as ShaderMaterial).set_shader_parameter("lit", p.lit)


func _place_lock(i: int) -> void:
	if _lock:
		_lock.queue_free()
		_lock = null
	if i < PAGES:
		_lock = put("mp_lock", Vector3(i * PAGE + PAGE * 0.5, 5.4, 7.4), 1.15)


func _put_pins(world: int) -> void:
	for c in _pins.get_children():
		c.queue_free()
	if world < PAGES:
		for x: float in Game.d.pins[world]:
			put("mp_pin", Vector3(book_x(world, x), 0.0, 6.2), 0.72, 0.0, _pins)
	for w in mini(Game.d.unlocked, PAGES - 1) + 1:                 # a little bird told us
		for b in Game.beacons(w):
			_beacon(Vector3(book_x(w, float(b[1])), 0.0, 6.6))
	_flag.visible = world < PAGES
	_flag.position = Vector3(world * PAGE + PAGE - 1.3, 0.0, 5.8)


## A paper crane over the page, in a shaft of its own light.
func _beacon(at: Vector3) -> void:
	var n := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2.3, 11.0)
	q.center_offset = Vector3(0, 5.5, 0)
	n.mesh = q
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/beacon.gdshader")
	m.render_priority = 22
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.position = at
	_pins.add_child(n)
	var s := Sprite3D.new()
	s.texture = Ui.tex("crane")
	s.pixel_size = 0.0098
	s.position = at + Vector3(0, 2.3, 0.05)
	s.shaded = false
	s.render_priority = 23
	_pins.add_child(s)


func _fill_to(x: float) -> void:
	_lit_x = x
	_fire.set_shader_parameter("fill", x)
	_glow.set_shader_parameter("fill", x)

var _lit_x := 0.0


# --- shows ----------------------------------------------------------------------------------------------------------------------------------------

var _job := {}
var _jt := 0.0

## Hop from one place to another. speed 1 is about a second.
func hop(world: int, from: float, to: float) -> void:
	hop_to(book_x(world, from), book_x(world, to))


## The same, measured on the book.
func hop_to(a: float, b: float) -> void:
	_job = {"a": a, "b": b, "time": clampf(0.55 + absf(b - a) * 0.055, 0.6, 1.7), "high": clampf(1.6 + absf(b - a) * 0.34, 1.6, 9.0)}
	_jt = 0.0
	busy = true
	step.emit("hop")


## The postal class just earned goes on the page.
func pin_medal(i: int) -> void:
	if i < PAGES:
		_dress(pages[i], maxi(i, Game.d.unlocked))
		if pages[i].has("medal_node"):
			var n: Node3D = pages[i].medal_node
			n.scale = Vector3.ONE * 2.2
			create_tween().tween_property(n, "scale", Vector3.ONE * 0.62, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			_dust.confetti(n.global_position + Vector3(0, 0, 1), 40, 12.0)


## The next page lights up.
func unlock(i: int) -> void:
	if i < PAGES:
		pages[i].want = 1.0
		pages[i].name.visible = true
		pages[i].name_t = 0.0
		_dress(pages[i], i)
		if _lock:
			_lock_t = 0.0
	focus_x = i * PAGE + (PAGE * 0.42 if i < PAGES else 6.0)

var _lock_t := -1.0


func hurry() -> void:
	if not _job.is_empty():
		_jt = 1.0


func tick(dt: float) -> void:
	if not active:
		return
	dt = minf(dt, 0.05)
	if not _job.is_empty():
		_jt = minf(_jt + dt / float(_job.time), 1.0)
		var u := Ui.ease_io(_jt)
		x_now = lerpf(_job.a, _job.b, u)
		_hop = float(_job.high) * 4.0 * u * (1.0 - u)
		_thread(u)
		if x_now > _lit_x:
			_fill_to(x_now)
		focus_x = x_now
		if _jt >= 1.0:
			_job = {}
			busy = false
			_hop = 0.0
			_dust.puff(Vector3(x_now, 0.2, 6.6), 8, 3.0, Color("d8b27a"), 0.6)
			step.emit("land")
	for p in pages:
		if p.lit != p.want:
			p.lit = move_toward(p.lit, p.want, dt * 0.62)
			_shade(p)
		if p.has("name_t") and p.name_t < 1.0:
			p.name_t = minf(p.name_t + dt * 1.3, 1.0)
			p.name.position.y = 18.4 + 14.0 * (1.0 - Ui.drop(p.name_t))
		p.board.rotation.z = 0.016 * sin(Stage.now * 0.9 + p.i * 2.0)
	if _lock and _lock_t >= 0.0:
		_lock_t += dt
		_lock.position.y = 5.4 + 7.0 * _lock_t - 38.0 * _lock_t * _lock_t
		_lock.position.x += dt * 5.0
		_lock.rotation.z -= dt * 5.0
		if _lock_t > 1.2:
			_lock.queue_free()
			_lock = null
			_lock_t = -1.0
	elif _lock:
		_lock.rotation.z = 0.05 * sin(Stage.now * 1.7)
	# the token
	var climb := 0.0
	if not _job.is_empty():
		var u := _jt
		climb = atan2(float(_job.high) * 4.0 * (1.0 - 2.0 * Ui.ease_io(u)), maxf(absf(float(_job.b) - float(_job.a)), 2.0)) * 0.8
	var mirror: bool = not _job.is_empty() and _job.b < _job.a
	token.position = Vector3(x_now, EDGE_Y + 1.0 + _hop + 0.16 * sin(Stage.now * 2.4), 8.2)
	token.fly(climb + 0.06, 0.0, 0.0, 0.0, 1.0, dt, mirror)
	look_at_ = Vector2(x_now, token.position.y)
	# camera: leans ahead, the Moon keeps its place at the right edge and grows
	var wide := 64.0
	var d := maxf(66.0, 36.0 / (2.0 * Stage.HALF * maxf(aspect, 0.3))) - 9.0 * close
	var half := d * Stage.HALF * aspect
	var tx := clampf(focus_x + half * 0.28, half - 17.0, PAGE * PAGES + 24.0 - half * 0.35)
	if half * 2.0 > wide * 1.4:
		tx = maxf(tx, half - 26.0)
	_cam_x = tx if _snap else lerpf(_cam_x, tx, 1.0 - exp(-dt * 3.4))
	_snap = false
	var way := clampf(_cam_x / (PAGE * PAGES), 0.0, 1.0)
	var cy := 7.6 if aspect > 1.0 else 9.0
	light(Vector3(_cam_x, cy + d * sin(_tilt) - 2.2 * close, 6.0 + d * cos(_tilt)), dt, _tilt)
	# the Moon hangs on a chain in the corner; at the end of the book it is right there
	var near := smoothstep(0.78, 1.0, way)
	var top := cy + d * sin(_tilt) - (d - 5.0) * tan(_tilt) + (d - 5.0) * Stage.HALF
	var corner := Vector3(_cam_x + (d - 5.0) * Stage.HALF * aspect - 6.4, top - 6.0, 10.5)
	moon.position = corner.lerp(Vector3(PAGE * PAGES + 12.0, 11.6, 3.0), near) + Vector3(0, 0.12 * sin(Stage.now * 0.8), 0)
	moon.scale = Vector3.ONE * lerpf(0.37, 0.88, near)
	moon.rotation.z = 0.05 * sin(Stage.now * 0.6)


func _thread(u: float) -> void:
	var a: float = _job.a
	var b: float = _job.b
	var h: float = _job.high
	var n := maxi(3, int((absf(b - a) + h) * 0.9))
	var upto := int(n * u)
	if _dash.instance_count != upto:
		_dash.instance_count = upto
		for i in upto:
			var f := (i + 0.5) / n
			var e := f + 0.01
			var p := Vector2(lerpf(a, b, f), h * 4.0 * f * (1.0 - f))
			var q := Vector2(lerpf(a, b, e), h * 4.0 * e * (1.0 - e))
			_dash.set_instance_transform(i, Transform3D(Basis(Vector3.BACK, (q - p).angle()), Vector3(p.x, EDGE_Y + 0.4 + p.y, 7.8)))
