class_name Birds
extends MultiMeshInstance3D
## A flock of paper cranes in one draw call. Whoever owns the flock moves its birds; this knows how they beat their wings.

const PAPERS: Array[Color] = [Color("ffb1a4"), Color("a9ccff"), Color("a2f2dd"), Color("ffc0e0"), Color("d8c4ff"), Color("fffaf0")]

class Bird:
	var p := Vector3.ZERO
	var v := Vector3.ZERO
	var yaw := 0.0                       ## 0 looks right, PI looks left
	var tilt := 0.0                      ## beak up
	var roll := 0.0
	var size := 1.0
	var paper := 0
	var rate := 9.0                      ## wing beats, radians per second
	var beat := 0.0
	var wide := 0.8                      ## how far the wings swing
	var open := 1.0                      ## 1 flies, 0 sits with its wings up
	var data := {}                       ## whatever the owner needs to remember

	func _init(at := Vector3.ZERO, k := 0) -> void:
		p = at
		paper = posmod(k, PAPERS.size())
		beat = fmod(k * 2.399, TAU)

	## Glide towards a point and look where it is going. rate_ 1/s.
	func go(to: Vector3, rate_: float, dt: float) -> void:
		var q := p.lerp(to, 1.0 - exp(-dt * rate_))
		v = v.lerp((q - p) / maxf(dt, 0.0001), 1.0 - exp(-dt * 10.0))
		p = q

	## Turn into the flight. steady: which way to look when it hangs in the air.
	func face(dt: float, steady := 0.0) -> void:
		var want := steady
		var s := Vector2(v.x, v.y).length()
		if absf(v.x) > 1.2:
			want = 0.0 if v.x > 0.0 else PI
		yaw = lerpf(yaw, want, 1.0 - exp(-dt * 7.0))
		tilt = lerp_angle(tilt, clampf(atan2(v.y, absf(v.x) + 4.0), -0.7, 0.8) * minf(s / 4.0, 1.0), 1.0 - exp(-dt * 6.0))
		beat += rate * dt


var list: Array[Bird] = []
var shine := 0.0                         ## a violet glow behind each of them: come and get me
var _buf := PackedFloat32Array()
var _ink: Array[Color] = []
var _halo: MultiMeshInstance3D
var _hbuf := PackedFloat32Array()


func _init(glowing := 0.0) -> void:
	shine = glowing
	if shine > 0.0:
		_halo = MultiMeshInstance3D.new()
		var hm := MultiMesh.new()
		hm.transform_format = MultiMesh.TRANSFORM_3D
		hm.use_colors = true
		var q := QuadMesh.new()
		q.size = Vector2.ONE * 2.0
		hm.mesh = q
		hm.custom_aabb = AABB(Vector3(-1e6, -1e5, -1e4), Vector3(2e6, 2e5, 2e4))
		_halo.multimesh = hm
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/spot.gdshader")
		m.render_priority = 24
		_halo.material_override = m
		_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_halo)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = ItemKit.mesh("it_bird")
	multimesh.custom_aabb = AABB(Vector3(-1e6, -1e5, -1e4), Vector3(2e6, 2e5, 2e4))
	material_override = ItemKit.flock()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in PAPERS:
		var l := c.srgb_to_linear()
		var k := 2.7
		_ink.append(Color(sqrt(l.r * k), sqrt(l.g * k), sqrt(l.b * k), 1.0))


func add(at: Vector3, k := -1) -> Bird:
	var b := Bird.new(at, k if k >= 0 else randi() % 60)
	list.append(b)
	return b


func drop(b: Bird) -> void:
	list.erase(b)


## Write the flock down. Call once a frame, after moving everybody.
func show_all() -> void:
	_buf.resize(list.size() * 20)
	var i := 0
	for b in list:
		var s := sin(b.beat)
		var bas := Basis.from_euler(Vector3(b.roll, b.yaw, 0.0)) * Basis(Vector3(0, 0, 1), b.tilt)
		bas = bas.scaled(Vector3.ONE * maxf(b.size, 0.0001))
		var x := bas.x
		var y := bas.y
		var z := bas.z
		var p := b.p - Vector3(0, 0.10 * s * b.open * b.size, 0)           # the body sinks as the wings go up
		var c := _ink[b.paper]
		var a := lerpf(1.12, 0.16 + b.wide * s, b.open)
		var bend := lerpf(0.10, -0.42 * b.wide * cos(b.beat), b.open)
		var row := [x.x, y.x, z.x, p.x, x.y, y.y, z.y, p.y, x.z, y.z, z.z, p.z, c.r, c.g, c.b, 1.0, a, bend, 0.0, 0.0]
		for j in 20:
			_buf[i + j] = row[j]
		i += 20
	_glow()
	if multimesh.instance_count != list.size():
		multimesh.instance_count = list.size()
	if not list.is_empty():
		multimesh.buffer = _buf
	visible = not list.is_empty()


func _glow() -> void:
	if _halo == null:
		return
	_hbuf.resize(list.size() * 16)
	var i := 0
	for b in list:
		var r := 2.3 * b.size * (1.0 + 0.10 * sin(b.beat))
		var a := shine * b.open * float(b.data.get("shine", 1.0))
		var row := [r, 0.0, 0.0, b.p.x, 0.0, r, 0.0, b.p.y + 0.3 * b.size, 0.0, 0.0, r, b.p.z - 0.8, 0.52 * a, 0.30 * a, 1.0 * a, 1.0]
		for j in 16:
			_hbuf[i + j] = row[j]
		i += 16
	if _halo.multimesh.instance_count != list.size():
		_halo.multimesh.instance_count = list.size()
	if not list.is_empty():
		_halo.multimesh.buffer = _hbuf
