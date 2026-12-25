extends Node3D
## The sea under a flooded district. A cellophane sheet that rides on exactly the swell the letter lands on, turned down
## at the front like the wall of an aquarium. It reflects without a second camera: every prop is boiled down to a tiny
## picture once, and those pictures are pasted along the shore as the city builds itself.
##
##   splash(x, z, strength)            something fell in, or came out: rings
##   reflect(key, mesh, at, s, lit)    call it every frame for something that moves; it is mirrored where it is
##   furnish(c)                        c.call(x0, x1) lists what else stands on the quay there: [name, mesh, where]

const COLS := 512                          ## the shore picture: columns, and rows per lane
const ROWS := 16
const PAD := 18
const FLOATS := 14
const FRONT := 4.0                         ## where the aquarium is cut
const DEPTH := 12.0
const SHEET := Vector2i(512, 128)          ## pictures of everything afloat

const SPARE := 2500                        ## microseconds a frame may spend on new pictures

static var _pics := {}                     ## "name@column@row" -> {im, x0, y0}: kept, so the next throw starts at once

var terrain: Terrain
var mat: ShaderMaterial
var stage: Stage
var _parts: Array[Dictionary] = []         ## strips of the mesh: node, step
var _lanes: Array[Dictionary] = []
var _bytes: Array[PackedByteArray] = []
var _shore: ImageTexture
var _afloat: Image
var _afloat_tex: ImageTexture
var _slots := {}                           ## mesh name -> {at, size, box}
var _pen := Vector3i.ZERO                  ## where the next picture goes: x, y, height of this shelf
var _guests := {}                          ## things reflected by hand: key -> [mesh key, at, scale, lit, frame]
var _more := Callable()                     ## see furnish()
var _rings: Array[Vector4] = []
var _next := 0
var _frame := 0
var _was := 1e9                            ## where the view was a frame ago


func setup(d: Dictionary, t: Terrain) -> void:
	terrain = t
	stage = get_parent() as Stage
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/water.gdshader")
	mat.render_priority = -20                                   # before prints and glows, so nothing shines through from below
	mat.set_shader_parameter("mat_a", load("res://assets/tex/mat_a.webp"))
	mat.set_shader_parameter("mat_d", load("res://assets/tex/mat_d.webp"))
	mat.set_shader_parameter("road", Vector4(t.a1, t.k1, t.a2, t.k2))
	mat.set_shader_parameter("road2", Vector4(t.p1, t.p2, 0, 0))
	for k: String in d:
		mat.set_shader_parameter(k, d[k])
	# the wall and the sheet behind it, then the open sea, coarser as it goes
	_strip([[FRONT, DEPTH], [FRONT, 0.0], [0.0, 0.0], [-6.0, 0.0], [-14.0, 0.0], [-26.0, 0.0], [-39.0, 0.0]], 1.0, 230)
	_strip([[-35.0, 0.0], [-48.0, 0.0], [-62.0, 0.0], [-82.0, 0.0], [-110.0, 0.0]], 4.0, 90)
	_strip([[-94.0, 0.0], [-150.0, 0.0], [-210.0, 0.0], [-300.0, 0.0], [-420.0, 0.0]], 12.0, 70)
	for i in 6:
		_rings.append(Vector4(0, 0, -100, 0))
	_plan()
	_afloat = Image.create_empty(SHEET.x, SHEET.y, false, Image.FORMAT_RGBA8)
	_afloat_tex = ImageTexture.create_from_image(_afloat)
	mat.set_shader_parameter("afloat", _afloat_tex)


## A strip of mesh, n steps wide, through rows of [z, metres below the surface].
func _strip(rows: Array, step: float, n: int) -> void:
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	for r: Array in rows:
		for i in n + 1:
			v.append(Vector3((i - n * 0.5) * step, 0.0, r[0]))
			uv.append(Vector2(0.0, r[1]))
	# the wall and the sheet do not share their corner, or the fold would be shaded half way
	for r in rows.size() - 1:
		for i in n:
			var a := r * (n + 1) + i
			ix.append_array([a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.custom_aabb = AABB(Vector3(-1e5, -1e3, -1e3), Vector3(2e5, 2e3, 2e3))
	var node := MeshInstance3D.new()
	node.mesh = m
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	_parts.append({"node": node, "step": step})


func splash(x: float, z: float, strength := 1.0) -> void:
	_rings[_next] = Vector4(x, z, Stage.now, strength)
	_next = (_next + 1) % _rings.size()
	mat.set_shader_parameter("ring", _rings)


func reflect(key: Variant, mesh: Mesh, at: Vector3, s := 1.0, lit := 1.0) -> void:
	_guests[key] = [mesh, at, s, lit, _frame]


func furnish(c: Callable) -> void:
	_more = c
	_lanes[1].seen = Vector2i(1, 0)                            # paint that lane again


func show_view(cx: float, half: Callable, _dt: float) -> void:
	_frame += 1
	for p in _parts:
		(p.node as Node3D).position.x = floorf(cx / float(p.step)) * float(p.step)
	_paint_shore(absf(cx - _was) > 120.0)
	_was = cx
	_paint_afloat(cx, half)
	for k: String in ["top", "mid", "low"]:
		var c: Variant = stage.sky.get_shader_parameter(k)
		if c is Color:
			mat.set_shader_parameter("sky_" + k, c)
	var m: Variant = stage.sky.get_shader_parameter("moon")
	var mp: Vector2 = m if m is Vector2 else Vector2(0.5, 0.5)
	var st: Variant = stage.sky.get_shader_parameter("stars")
	mat.set_shader_parameter("moon", mp.x * Stage.HALF * stage.aspect)
	mat.set_shader_parameter("moonlight", 0.42 * (0.35 + 0.65 * (float(st) if st != null else 0.5)))


# --- the shore ----------------------------------------------------------------------------------------------------------------

## Which rows of the city can be seen in the water, from the front to the back.
func _plan() -> void:
	var kinds := {"props": [0.5, 0.5, 0.0], "deck": [0.75, 0.75, 3.0], "near": [1.0, 2.0, 0.0], "mid": [1.0, 2.0, 0.0], "far": [1.5, 3.0, 0.0]}
	var order: Array[String] = ["props", "deck", "near", "mid", "far"]
	var towers := 0
	for i in order.size():
		_lanes.append({"lane": null, "x": kinds[order[i]][0], "y": kinds[order[i]][1], "front": kinds[order[i]][2], "seen": Vector2i(1, 0), "mid": 0.0, "z": 1000.0, "s": 1.0})
		var b := PackedByteArray()
		b.resize(COLS * PAD * 4)
		_bytes.append(b)
	for l: City.Lane in stage.city.lanes:
		var at := -1
		match l.kind:
			"props":
				at = 0 if _lanes[0].lane == null else -1
			"deck":
				at = 1
			"towers":
				towers += 1
				at = 1 + towers if towers < 4 else -1
		if at >= 0:
			_lanes[at].lane = l
			_lanes[at].s = l.s
			_lanes[at].z = l.z + float(_lanes[at].front)
	var spec: Array[Vector4] = []
	for l in _lanes:
		spec.append(Vector4(l.z, l.x, l.y, 1.0 if l.lane else 0.0))
	mat.set_shader_parameter("lane", spec)
	_shore = ImageTexture.create_from_image(Image.create_from_data(COLS, PAD * _lanes.size(), false, Image.FORMAT_RGBA8, _joined()))
	mat.set_shader_parameter("shore", _shore)


func _joined() -> PackedByteArray:
	var out := PackedByteArray()
	for b in _bytes:
		out.append_array(b)
	return out


## Lanes whose stretch of city has changed are painted again. The first time, and after a jump, everything is: nobody
## notices then. In flight only as much as a frame can spare.
func _paint_shore(jumped: bool) -> void:
	var did := false
	var late := Time.get_ticks_usec() + (3000000 if jumped else SPARE)
	for i in _lanes.size():
		var l := _lanes[i]
		var c: City.Lane = l.lane
		if c == null:
			continue
		# the picture is a ring of columns. When there is more city than ring, only what is around us goes in
		var ring := COLS * float(l.x)
		var full: bool = (c.to - c.from + 1) * c.step > ring
		if l.seen == Vector2i(c.from, c.to) and not (full and absf(stage.view.x - float(l.mid)) > ring * 0.10):
			continue
		if not _have_pictures(l, i, late):
			break
		l.seen = Vector2i(c.from, c.to)
		l.mid = stage.view.x
		var im := Image.create_empty(COLS, PAD, false, Image.FORMAT_RGBA8)
		for k in range(c.from, c.to + 1):
			for it: Array in c.cache.get(k, []):
				var t: Transform3D = it[1]
				if not full or absf(t.origin.x - float(l.mid)) < ring * 0.5 - 14.0 * float(l.s):
					_reflected(im, l, String(it[0]), stage.city.props[it[0]].mesh, t.origin, t.basis.x.length())
		if i == 1 and _more.is_valid():
			for it: Array in _more.call(c.from * c.step, (c.to + 1) * c.step):
				if not full or absf((it[2] as Vector3).x - float(l.mid)) < ring * 0.5 - 14.0:
					_reflected(im, l, it[0], it[1], it[2], 1.0)
		# the spare rows repeat their neighbours, so nothing bleeds in from the next lane
		im.blit_rect(im, Rect2i(0, 1, COLS, 1), Vector2i(0, 0))
		im.blit_rect(im, Rect2i(0, PAD - 2, COLS, 1), Vector2i(0, PAD - 1))
		_bytes[i] = im.get_data()
		did = true
		if Time.get_ticks_usec() > late:
			break
	if did:
		_shore.update(Image.create_from_data(COLS, PAD * _lanes.size(), false, Image.FORMAT_RGBA8, _joined()))


## Draws the pictures this lane still needs. False: not done yet, go on next frame.
func _have_pictures(l: Dictionary, i: int, late: int) -> bool:
	var c: City.Lane = l.lane
	for k in range(c.from, c.to + 1):
		for it: Array in c.cache.get(k, []):
			if (it[1] as Transform3D).origin.y <= ROWS * float(l.y) + 4.0 and not _pics.has(_key(it[0], l)):
				if Time.get_ticks_usec() > late:
					return false
				_picture_of(it[0], stage.city.props[it[0]].mesh, l)
	if i == 1 and _more.is_valid():
		for it: Array in _more.call(c.from * c.step, (c.to + 1) * c.step):
			if not _pics.has(_key(it[0], l)):
				if Time.get_ticks_usec() > late:
					return false
				_picture_of(it[0], it[1], l)
	return true


func _reflected(im: Image, l: Dictionary, id: String, mesh: Mesh, at: Vector3, s: float) -> void:
	if at.y > ROWS * float(l.y) + 4.0:
		return
	var pic := _picture_of(id, mesh, l)
	_paste(im, pic.im, posmod(roundi((at.x + float(pic.x0) * s) / float(l.x)), COLS), roundi((at.y + float(pic.y0) * s) / float(l.y)) + 1)


func _paste(im: Image, pic: Image, x: int, y: int) -> void:
	var w := pic.get_width()
	var from := Rect2i(0, maxi(1 - y, 0), w, pic.get_height())
	from.size.y = mini(pic.get_height() - from.position.y, PAD - 1 - maxi(y, 1))
	if from.size.y <= 0:
		return
	im.blend_rect(pic, from, Vector2i(x, maxi(y, 1)))
	if x + w > COLS:
		im.blend_rect(pic, from, Vector2i(x - COLS, maxi(y, 1)))


static func _key(id: String, l: Dictionary) -> String:
	return "%s@%.2f@%.2f" % [id, float(l.x) / float(l.s), float(l.y) / float(l.s)]


## A prop as a handful of texels, the size of this lane's columns and rows, lowest row first.
static func _picture_of(id: String, mesh: Mesh, l: Dictionary) -> Dictionary:
	var key := _key(id, l)
	if not _pics.has(key):
		var s := float(l.s)
		_pics[key] = _boil(mesh, float(l.x) / s, float(l.y) / s, float(l.y) * ROWS / s)
	return _pics[key]


## Average colour of what faces the audience in every cell; lights count for more than their size. Every board is sampled
## as often as it covers cells, so a prop takes a few milliseconds.
static func _boil(mesh: Mesh, cx: float, cy: float, top: float) -> Dictionary:
	var box := mesh.get_aabb()
	var x0 := box.position.x
	var y0 := maxf(box.position.y, -4.5)
	var w := maxi(1, ceili(box.size.x / cx))
	var h := maxi(1, mini(ceili((box.end.y - y0) / cy), ceili((top + 4.5) / cy)))
	var cell := cx * cy
	var sum := PackedFloat32Array()
	sum.resize(w * h * 8)                                              # board rgb, weight, light rgb, cover
	for s in mesh.get_surface_count():
		var arr := mesh.surface_get_arrays(s)
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ns: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
		var cs: PackedColorArray = arr[Mesh.ARRAY_COLOR]
		var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
		if cs.is_empty() or ns.is_empty():
			continue
		for i in range(0, ix.size(), 3):
			var ia := ix[i]
			if ns[ia].z < 0.04:
				continue
			var a := vs[ia]
			var b := vs[ix[i + 1]] - a
			var c := vs[ix[i + 2]] - a
			var area := absf(b.x * c.y - c.x * b.y) * 0.5
			var col := cs[ia]
			var m := int(col.a * 32.0 + 0.5)
			if area < (0.0004 if m == 16 else 0.012):
				continue
			var light := 0.0
			match m:
				16: light = 2.6
				18: light = 0.5
				19, 21, 24: light = 0.8
			var n := clampi(ceili(area / cell), 1, 300)
			var part := area / n
			var r := col.r * col.r
			var g := col.g * col.g
			var bl := col.b * col.b
			for q in n:
				var u := fposmod(0.7548776662 * q + 0.333, 1.0)
				var v := fposmod(0.5698402910 * q + 0.333, 1.0)
				if u + v > 1.0:
					u = 1.0 - u
					v = 1.0 - v
				var p := a + b * u + c * v
				var j := int((p.y - y0) / cy)
				if p.y < y0 or j >= h:
					continue
				var k := (j * w + mini(int((p.x - x0) / cx), w - 1)) * 8
				if light > 0.0:
					sum[k + 4] += r * part * light
					sum[k + 5] += g * part * light
					sum[k + 6] += bl * part * light
				var wt := part * exp(clampf(p.z * 0.33, -4.0, 4.0))          # what stands in front hides what is behind, more or less
				sum[k] += r * wt
				sum[k + 1] += g * wt
				sum[k + 2] += bl * wt
				sum[k + 3] += wt
				sum[k + 7] += part
	# in the water a light is drawn out into a streak
	for i in w:
		for q in 3:
			for way: int in [1, -1]:
				var run := 0.0
				for j in h:
					var k := ((j if way > 0 else h - 1 - j) * w + i) * 8 + 4 + q
					run = maxf(run * 0.74, sum[k])
					sum[k] = maxf(sum[k], run * 0.8)
	var out := PackedByteArray()
	out.resize(w * h * 4)
	for i in w * h:
		var k := i * 8
		var cover := clampf(sum[k + 7] / cell * 1.25, 0.0, 1.0)
		if cover <= 0.01:
			continue
		var wt := maxf(sum[k + 3], 1e-5)
		for q in 3:
			var v := sum[k + q] / wt * 0.30 + sum[k + 4 + q] / cell
			out[i * 4 + q] = int(clampf(sqrt(v / 2.4), 0.0, 1.0) * 255.0)
		out[i * 4 + 3] = int(cover * 255.0)
	return {"im": Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, out), "x0": x0, "y0": y0, "cx": cx, "cy": cy}


# --- everything afloat ------------------------------------------------------------------------------------------------------------

func _slot(id: String, mesh: Mesh) -> Dictionary:
	if not _slots.has(id):
		var big := maxf(mesh.get_aabb().size.x, 1.0) > 16.0
		var c := 0.8 if big else 0.4
		var pic := _boil(mesh, c, c, 30.0)
		var im: Image = pic.im
		if _pen.x + im.get_width() + 1 > SHEET.x:
			_pen = Vector3i(0, _pen.y + _pen.z + 1, 0)
		if _pen.y + im.get_height() > SHEET.y:
			_slots[id] = {}
			return _slots[id]
		_afloat.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(_pen.x, _pen.y))
		_slots[id] = {"pic": Vector4(_pen.x, _pen.y, im.get_width(), im.get_height()), "box": Vector4(pic.x0, pic.y0, c, 1.0)}
		_pen.x += im.get_width() + 1
		_pen.z = maxi(_pen.z, im.get_height())
		_afloat_tex.update(_afloat)
	return _slots[id]


func _paint_afloat(cx: float, half: Callable) -> void:
	var at: Array[Vector4] = []
	var pic: Array[Vector4] = []
	var box: Array[Vector4] = []
	var now: float = Stage.now
	for t: Dictionary in stage.city.traffic:
		if not t.road:
			continue
		var s := _slot(t.prop, stage.city.props[t.prop].mesh)
		if s.is_empty():
			continue
		var hw: float = half.call(t.z) + 20.0
		var span := maxf(hw * 2.0, 160.0)
		for c: Dictionary in t.cars:
			var x := cx + fposmod(c.x * span + c.v * now - cx, span) - span * 0.5
			if absf(x - cx) > hw or at.size() >= FLOATS:
				continue
			at.append(Vector4(x, t.y + c.y + terrain.height(x, now), t.z, t.s))
			pic.append(s.pic)
			box.append(s.box)
	for k: Variant in _guests.keys():
		var g: Array = _guests[k]
		if int(g[4]) < _frame - 2:
			_guests.erase(k)
			continue
		if at.size() >= FLOATS:
			break
		var s := _slot(str((g[0] as Mesh).get_instance_id()), g[0])
		if s.is_empty():
			continue
		at.push_front(Vector4(g[1].x, g[1].y, g[1].z, g[2]))
		pic.push_front(s.pic)
		var b: Vector4 = s.box
		b.w = g[3]
		box.push_front(b)
	mat.set_shader_parameter("boats", at.size())
	if at.is_empty():
		return
	while at.size() < FLOATS:
		at.append(Vector4(0, 0, 1000, 1))
		pic.append(Vector4.ZERO)
		box.append(Vector4(0, 0, 1, 0))
	mat.set_shader_parameter("boat", at)
	mat.set_shader_parameter("boat_pic", pic)
	mat.set_shader_parameter("boat_box", box)
