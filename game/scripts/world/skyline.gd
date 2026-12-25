class_name Skyline
extends Node3D
## Megastructures on the horizon. When a district opens, a few enormous towers are built from its own storeys,
## photographed once, and the pictures are set up far behind the city.

const CELLS := 7
const SIZE := Vector2i(2352, 1200)
const TALL := 340.0                    ## metres in one picture, top to bottom

static var _album := {}                ## district set -> Texture2D

var _mat: Array[ShaderMaterial] = []
var _mm: Array[MultiMesh] = []
var _rows: Array[Dictionary] = []
var _seed := 1
var _tex: Texture2D


func setup(city: City, look: Dictionary, world_index: int) -> void:
	_seed = int(Worlds.get_def(world_index).seed) + 5
	_rows = [
		{"z": -430.0, "s": 1.0, "y": -86.0, "gap": [30.0, 150.0], "step": 700.0, "soft": 0.0, "dark": 0.62, "clear": 0.30, "from": 1, "to": 0},
		{"z": -900.0, "s": 2.3, "y": -190.0, "gap": [40.0, 260.0], "step": 1500.0, "soft": 0.8, "dark": 0.80, "clear": 0.14, "from": 1, "to": 0},
	]
	for i in _rows.size():
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/card.gdshader")
		m.render_priority = -40 - i
		for k: String in ["soft", "dark", "clear"]:
			m.set_shader_parameter(k, _rows[i][k])
		_mat.append(m)
		var q := QuadMesh.new()
		q.size = Vector2(TALL * SIZE.x / CELLS / SIZE.y, TALL)
		q.center_offset = Vector3(0, TALL * 0.5, 0)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = q
		mm.custom_aabb = AABB(Vector3(-1e5, -1e4, -1e4), Vector3(2e5, 2e4, 2e4))
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		_mm.append(mm)
	if _album.has(look.set):
		_use(_album[look.set])
	else:
		_photograph(city, look)


func _use(t: Texture2D) -> void:
	_tex = t
	for m in _mat:
		m.set_shader_parameter("pic", t)


func ready_() -> bool:
	return _tex != null


func _photograph(city: City, look: Dictionary) -> void:
	var vp := SubViewport.new()
	vp.size = SIZE
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(vp)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = TALL
	cam.near = 1.0
	cam.far = 900.0
	var wide := TALL * SIZE.x / SIZE.y
	cam.position = Vector3(wide * 0.5, TALL * 0.5, 400.0)
	vp.add_child(cam)
	var lots := {}
	var r := RandomNumberGenerator.new()
	r.seed = _seed
	var rules: Dictionary = look.lanes.filter(func(l: Dictionary) -> bool: return l.kind == "towers")[0]
	for i in CELLS:
		_mega(city, rules, r, wide * (i + 0.5) / CELLS, wide / CELLS * 0.46, i, lots)
	var temp: Array[Node] = []
	for nm: String in lots:
		var p: City.Prop = city.props[nm]
		var buf: PackedFloat32Array = lots[nm]
		for pair: Array in [[p.mesh, city.still_mat], [p.print_, city.still_print]]:
			if pair[0] == null:
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = true
			mm.mesh = pair[0]
			mm.instance_count = buf.size() / 20
			mm.buffer = buf
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.material_override = pair[1]
			vp.add_child(n)
			temp.append(n)
	# plain light and no haze, just for this picture
	var g := RenderingServer.global_shader_parameter_set
	Stage.studio = true
	g.call("g_fog", Vector4(0, 0, 0, 0))
	g.call("g_fog_k", Vector4(1e5, 0.0001, 1.25, 1e6))
	g.call("g_key", Vector4(1.7, 1.6, 1.4, 1))
	g.call("g_sky", Vector4(0.35, 0.40, 0.55, 1))
	g.call("g_street", Vector4(0.30, 0.18, 0.30, 1))
	await RenderingServer.frame_post_draw
	Stage.studio = false
	if not is_instance_valid(vp):
		return
	var im := vp.get_texture().get_image()
	vp.queue_free()
	im.convert(Image.FORMAT_RGBA8)
	im.generate_mipmaps()
	var t := ImageTexture.create_from_image(im)
	_album[look.set] = t
	_use(t)


## A hill of towers: columns of storeys, highest in the middle, with a few oversized pieces bolted on.
func _mega(city: City, rules: Dictionary, r: RandomNumberGenerator, cx: float, hw: float, n: int, lots: Dictionary) -> void:
	var x := cx - hw
	var peak := r.randf_range(0.62, 0.95) * TALL
	var skew := r.randf_range(-0.35, 0.35)
	while x < cx + hw - 6.0:
		var w := r.randf_range(12.0, 19.0)
		var u := (x + w * 0.5 - cx) / hw
		var h := peak * pow(maxf(0.0, 1.0 - absf(u - skew) / (1.0 + absf(skew))), 0.55 + 0.25 * (n % 3)) * r.randf_range(0.55, 1.05)
		var y := -4.0
		var z := -r.randf_range(0.0, 30.0)
		var k := 0
		while y < h:
			var last := y + 26.0 > h
			var nm: String = City._pick(rules.crown if last else rules.mid, r)
			var p: City.Prop = city.props[nm]
			var s := w / p.w * r.randf_range(1.0, 1.22)
			if last and s * p.h > 40.0:
				break
			_lot(lots, nm, Vector3(x + w * 0.5 + r.randf_range(-1.5, 1.5), y, z), s, r.randf())
			y += p.h * s
			k += 1
			if last or k > 40:
				break
		x += w * r.randf_range(0.80, 1.05)
	# the big pieces
	for i in r.randi_range(1, 3):
		var nm: String = City._pick(rules.mid, r)
		var p: City.Prop = city.props[nm]
		var s := r.randf_range(2.4, 4.2)
		var y := r.randf_range(0.10, 0.62) * peak
		_lot(lots, nm, Vector3(cx + r.randf_range(-0.40, 0.40) * hw + skew * hw * 0.5, y, 14.0), minf(s, hw * 1.5 / p.w), r.randf())


func _lot(lots: Dictionary, nm: String, pos: Vector3, s: float, sd: float) -> void:
	var q: PackedFloat32Array = lots.get(nm, PackedFloat32Array())
	q.append_array([s, 0, 0, pos.x, 0, s, 0, pos.y, 0, 0, s, pos.z, 1, 1, 1, 1, sd, 0, 0, 0])
	lots[nm] = q                                        # a cast would have made a copy


func show_view(cx: float, half: Callable) -> void:
	if _tex == null:
		return
	for i in _rows.size():
		var row := _rows[i]
		var hw: float = half.call(row.z) + 220.0 * row.s
		var a := floori((cx - hw) / row.step)
		var b := floori((cx + hw) / row.step)
		if a == row.from and b == row.to:
			continue
		row.from = a
		row.to = b
		var buf := PackedFloat32Array()
		for k in range(a, b + 1):
			var r := RandomNumberGenerator.new()
			r.seed = hash([_seed, i, k])
			var x: float = k * row.step
			while x < (k + 1) * row.step:
				var s: float = row.s * r.randf_range(0.75, 1.15)
				buf.append_array([s, 0, 0, x, 0, s, 0, row.y, 0, 0, 1, row.z - r.randf() * 20.0, 1, 1, 1, 1, float(r.randi() % CELLS), 1.0 / CELLS, 0, 0])
				x += r.randf_range(row.gap[0], row.gap[1])
		_mm[i].instance_count = buf.size() / 20
		_mm[i].buffer = buf
