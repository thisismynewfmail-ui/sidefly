class_name FoldSheet
extends Node3D
## The fortune on the folding board: one sheet of patterned paper, folded right over left, turned, and folded again.
## Real proportions: paper of this shape keeps its shape when it is halved, and is 2.8 times as stubborn after every fold.
## The page lies in the xy plane, its thickness grows along +z. The crease is at x = 0.

const W0 := 13.0
const H0 := 9.2
const THICK: Array[float] = [0.05, 0.09, 0.16, 0.27, 0.46, 0.86, 1.85, 4.10]
const SOFT: Array[float] = [1.0, 0.86, 0.62, 0.38, 0.17, 0.0, 0.0, 0.0]
const TURN := 0.36                          ## seconds from "it is flat" to "it lies there, ready for the next"
const SEG := 14
const TEETH := 11

var n := 0                                  ## folds made
var p := 0.0                                ## how far this fold has come: 0 open, 1 flat
var look: Leaf                              ## what is printed on it
var mat: ShaderMaterial
var shake := 0.0                            ## it trembles under the hands
var edge := Vector3.ZERO                    ## the edge that is being folded over, in this node's space
var torn := false
var back := 0.0                             ## the halves come back again, this fast
var turning := 1.0                          ## 0 right after a fold, 1 done
var _left: MeshInstance3D
var _right: MeshInstance3D
var _hold: Node3D                           ## turns and grows between two folds
var _shadow: MeshInstance3D
var _smat: ShaderMaterial
var _jag := PackedFloat32Array()
var _built := Vector3(-1, -1, -1)
var _fall := 0.0
var _table := PackedFloat32Array()          ## x of the free edge for p = 0, 1/24 .. 1
var _view: SubViewport
var _vl := Vector3.ZERO
var _vr := Vector3.ZERO


func _init() -> void:
	_view = SubViewport.new()
	_view.transparent_bg = false
	_view.disable_3d = true
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_view)
	look = Leaf.new()
	_view.add_child(look)
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/leaf.gdshader")
	mat.set_shader_parameter("fibre", load("res://assets/tex/fibre.png"))
	_shadow = MeshInstance3D.new()
	var q := QuadMesh.new()
	_shadow.mesh = q
	_smat = ShaderMaterial.new()
	_smat.shader = preload("res://shaders/ground.gdshader")
	_smat.render_priority = 5
	_shadow.material_override = _smat
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shadow)
	_hold = Node3D.new()
	add_child(_hold)
	for i in 2:
		var m := MeshInstance3D.new()
		m.mesh = ArrayMesh.new()
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.custom_aabb = AABB(Vector3(-20, -20, -20), Vector3(40, 40, 40))
		_hold.add_child(m)
		if i == 0: _left = m
		else: _right = m
	for i in TEETH:
		_jag.append((0.42 if i % 2 else -0.36) * randf_range(0.5, 1.2))
	visible = false


static func width(k: int) -> float:
	return W0 * pow(0.9, k)


static func height(k: int) -> float:
	return H0 * pow(0.9, k)


## A new fortune on the board. px: how many pixels of the window it is wide, so that its print is sharp.
func start(id: String, amount: String, px := 640.0) -> void:
	n = 0
	p = 0.0
	torn = false
	turning = 1.0
	shake = 0.0
	_fall = 0.0
	_left.transform = Transform3D.IDENTITY
	_right.transform = Transform3D.IDENTITY
	_hold.transform = Transform3D.IDENTITY
	var w := int(clampf(px * 1.2, 320.0, 1100.0) / 2.0) * 2
	var h := int(w * H0 / W0 / 2.0) * 2
	_view.size = Vector2i(w, h * 2)
	look.size = Vector2(w, h * 2)
	look.set_fortune(id, amount)
	_view.render_target_update_mode = SubViewport.UPDATE_ONCE
	var whole := _view.get_texture()
	mat.set_shader_parameter("face", whole)
	mat.set_shader_parameter("back", whole)
	mat.set_shader_parameter("ink", look.tone)
	mat.set_shader_parameter("gold", 0.0)
	mat.set_shader_parameter("hot", 0.0)
	visible = true
	_built.x = -1.0
	_reach()
	_build()


## Print it again: another amount, another postmark, a stamp on its way down.
func redraw() -> void:
	look.queue_redraw()
	_view.render_target_update_mode = SubViewport.UPDATE_ONCE        # the property never falls back by itself


## The hand is here (x on the board, 0 is the crease): how far is the fold?
func progress_at(x: float) -> float:
	var best := 0.0
	for i in 24:
		var a := _table[i]
		var b := _table[i + 1]
		if x <= a and x >= b:
			best = (i + (a - x) / maxf(a - b, 0.0001)) / 24.0
			return best
	return 0.0 if x > 0.0 else 1.0


func set_fold(v: float) -> void:
	p = clampf(v, 0.0, 1.0)


## It held: the same paper, half as wide, twice as thick, seen from the other side.
func settle_fold() -> void:
	n += 1
	p = 0.0
	turning = 0.0
	mat.set_shader_parameter("layers", float(1 << mini(n, 7)))
	_built.x = -1.0
	_reach()


## It did not.
func tear() -> void:
	torn = true
	back = 0.0
	_fall = 0.0
	_built.x = -1.0
	_vl = Vector3(-7.0, 9.0, 5.0)
	_vr = Vector3(9.0, 15.0, 8.0)


## Somebody brought tape: both halves come back.
func mend() -> void:
	torn = false
	_fall = 0.0
	_left.transform = Transform3D.IDENTITY
	_right.transform = Transform3D.IDENTITY
	_built.x = -1.0


func _process(dt: float) -> void:
	if not visible:
		return
	dt = minf(dt, 0.05)
	if turning < 1.0:
		turning = minf(turning + dt / TURN, 1.0)
		var u := Ui.ease_io(clampf(turning * 1.15, 0.0, 1.0))
		var hop := sin(PI * clampf(turning, 0.0, 1.0))
		var s := lerpf(1.0 / 1.273, 1.0, u)
		_hold.rotation.z = PI * 0.5 * (1.0 - u)
		_hold.scale = Vector3(s, s, lerpf(2.0 * THICK[n - 1] / THICK[n], 1.0, u))
		_hold.position = Vector3(-width(n - 1) * 0.25 * (1.0 - u), 0.0, 1.1 * hop)
	if torn:
		_fall = _fall + dt if back <= 0.0 else maxf(_fall - dt * back, 0.0)
		for q: Array in [[_left, _vl, 2.4], [_right, _vr, -3.4]]:
			var node: MeshInstance3D = q[0]
			var v: Vector3 = q[1]
			var t := _fall
			node.position = Vector3(v.x * t, v.y * t - 26.0 * t * t, v.z * t)
			node.rotation = Vector3(0.9 * t * sign(v.x), 1.4 * t, float(q[2]) * t)
	else:
		var a := shake * 0.05
		_hold.rotation.x = a * sin(Stage.now * 61.0)
		_hold.rotation.y = a * 0.7 * sin(Stage.now * 47.0 + 1.0)
	_build()


func _reach() -> void:
	_table.resize(25)
	for i in 25:
		var c := _curve(i / 24.0)
		_table[i] = (c[-1] as Vector3).x


## The lifted half, seen from its side: points on the inner surface with the angle of the paper there. (x, z, angle)
func _curve(q: float) -> Array:
	var L := width(n) * 0.5
	var t := THICK[n]
	var soft := SOFT[n]
	var a1 := PI * Ui.ease_io(clampf(q / lerpf(1.0, 0.80, soft), 0.0, 1.0))
	var a0 := PI * Ui.ease_io(clampf((q - 0.42 * soft) / (1.0 - 0.42 * soft), 0.0, 1.0))
	a0 = minf(a0, a1)
	var out := []
	var at := Vector2(0.0, t)
	out.append(Vector3(at.x, at.y, a0))
	var seg := SEG if soft > 0.0 else 3
	for i in seg:
		var u := (i + 0.5) / seg
		var a := lerpf(a0, a1, pow(u, 0.75))
		at += Vector2(cos(a), sin(a)) * (L / seg)
		at.y = maxf(at.y, t + 0.02)
		out.append(Vector3(at.x, at.y, lerpf(a0, a1, pow((i + 1.0) / seg, 0.75))))
	return out


func _build() -> void:
	var key := Vector3(n, p, 1.0 if torn else 0.0)
	if key == _built:
		return
	var fresh := _built.x != key.x or _built.z != key.z
	_built = key
	var t := THICK[n]
	var c := _curve(p)
	var last: Vector3 = c[-1]
	edge = Vector3(last.x, 0.0, last.y)
	if fresh:
		mat.set_shader_parameter("layers", float(1 << mini(n, 7)))
		_loft(_left.mesh, [Vector3(0, t, 0), Vector3(width(n) * 0.5, t, 0)], true)
		(_shadow.mesh as QuadMesh).size = Vector2(width(n) + 4.0 + t * 1.6, height(n) + 4.0 + t * 1.2)
		_shadow.position = Vector3(0.35 + t * 0.4, -0.45 - t * 0.35, 0.02)
		_smat.set_shader_parameter("inner", Vector2(width(n), height(n)) / (_shadow.mesh as QuadMesh).size)
	var path := []
	var a0: float = (c[0] as Vector3).z
	if not torn:                                               # the paper that runs around the outside of the crease
		var k := 7
		for i in k:
			path.append(Vector3(0.0, t, a0 * i / k))
	path.append_array(c)
	_loft(_right.mesh, path, false)
	mat.set_shader_parameter("over", edge.x)
	var high := maxf(edge.z - t, 0.0) if p > 0.0 else 0.0
	mat.set_shader_parameter("high", high)
	# the lamp stands to the left, so the shadow of the lifted half runs ahead of it and pales with its height
	_smat.set_shader_parameter("reach", (maxf(edge.x, 0.0) + 0.5 * high) / ((_shadow.mesh as QuadMesh).size.x * 0.5))
	_smat.set_shader_parameter("fade", 1.0 / (1.0 + 0.42 * high))
	_shadow.visible = not torn


## Pull the profile of the pack along a path. mirrored: the half that stays.
func _loft(m: ArrayMesh, path: Array, mirrored: bool) -> void:
	var t := THICK[n]
	var hh := height(n) * 0.5
	var w := width(n)
	var jag := 1.0 if torn else 0.0
	var ny := TEETH if torn else 2
	var bulge := minf(t * 0.42, 0.55) if n > 0 else 0.0
	# the profile: y, depth below the inner surface, normal (y, up), texture v or thickness share, kind
	var prof: Array[PackedFloat32Array] = []
	for j in ny:
		var u := float(j) / (ny - 1)
		prof.append(PackedFloat32Array([lerpf(-hh, hh, u), 0.0, 0.0, 1.0, 1.0 - u, 0.0, _jag[j] * jag]))
	prof.append(PackedFloat32Array([hh, 0.0, 1.0, 0.0, 1.0, 2.0, _jag[ny - 1] * jag]))
	prof.append(PackedFloat32Array([hh, t, 1.0, 0.0, 0.0, 2.0, _jag[ny - 1] * jag]))
	for j in ny:
		var u := 1.0 - float(j) / (ny - 1)
		prof.append(PackedFloat32Array([lerpf(-hh, hh, u), t, 0.0, -1.0, 1.0 - u, 1.0, _jag[ny - 1 - j] * jag]))
	var arc := 6 if n > 2 else 2
	for j in arc:
		var f := PI * j / (arc - 1)
		prof.append(PackedFloat32Array([-hh - bulge * sin(f), t * (0.5 + 0.5 * cos(f)), -sin(f) if bulge > 0.0 else -1.0, -cos(f) if bulge > 0.0 else 0.0, 0.5 - 0.5 * cos(f), 2.0, _jag[0] * jag]))
	var np := prof.size()
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var uv := PackedVector2Array()
	var u2 := PackedVector2Array()
	var ix := PackedInt32Array()
	var sx := -1.0 if mirrored else 1.0
	var run := 0.0
	for i in path.size():
		var c: Vector3 = path[i]
		if i > 0:
			run += Vector2(c.x - path[i - 1].x, c.y - path[i - 1].y).length()
		var ta := Vector2(cos(c.z), sin(c.z))
		var up := Vector2(-ta.y, ta.x)
		var u := 0.5 + sx * run / w
		var first := 1.0 if i == 0 else 0.0
		for q in prof:
			var at := Vector2(c.x, c.y) - up * q[1] + ta * (q[6] + 0.45 * absf(jag)) * first
			vs.append(Vector3(at.x * sx, q[0], at.y))
			ns.append(Vector3((up.x * q[3]) * sx, q[2], up.y * q[3]))
			if q[5] < 0.5:
				uv.append(Vector2(u, q[4] * 0.5))
			elif q[5] < 1.5:
				uv.append(Vector2(1.0 - u, 0.5 + q[4] * 0.5))
			else:
				uv.append(Vector2(run / w, q[4]))
			u2.append(Vector2(q[5], 0.0))
	for i in path.size() - 1:
		for j in np - 1:
			if prof[j][5] != prof[j + 1][5]:
				continue
			var a := i * np + j
			ix.append_array(PackedInt32Array([a, a + 1, a + np, a + 1, a + np + 1, a + np]))
	# the open ends: all layers, side by side; torn ones are fibres
	for e in [0, path.size() - 1]:
		if e == 0 and not torn:
			continue
		var c: Vector3 = path[e]
		var ta := Vector2(cos(c.z), sin(c.z)) * (1.0 if e else -1.0)
		var up := Vector2(-sin(c.z), cos(c.z))
		var kind := 3.0 if e == 0 else 2.0
		var b := vs.size()
		var row := TEETH if e == 0 else 2
		for j in row:
			var u := float(j) / (row - 1)
			var off := (_jag[j] + 0.45) if e == 0 else 0.0
			for z in 2:
				var at := Vector2(c.x, c.y) - up * (t * z) + Vector2(cos(c.z), sin(c.z)) * off
				vs.append(Vector3(at.x * sx, lerpf(-hh, hh, u), at.y))
				ns.append(Vector3(ta.x * sx, 0, ta.y))
				uv.append(Vector2(u, 1.0 - z))
				u2.append(Vector2(kind, 0.0))
		for j in row - 1:
			var a := b + j * 2
			ix.append_array(PackedInt32Array([a, a + 1, a + 2, a + 1, a + 3, a + 2]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = u2
	arr[Mesh.ARRAY_INDEX] = ix
	m.clear_surfaces()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)


## The print: above what lies on top, below the pattern on the other side. Every fortune has its own paper.
class Leaf extends Control:
	var id := ""
	var amount := ""
	var tone := Color("e8a83a")
	var folds := 0
	var stamp := 1.0                         ## 0 in the air, 1 dry
	var _pat: ImageTexture

	const PAPER := {"gold": Color("e9a92c"), "blue": Color("3f7fd8"), "mint": Color("2bb79a"), "red": Color("e8543f"), "violet": Color("8b57e0")}

	func set_fortune(p_id: String, p_amount: String) -> void:
		id = p_id
		amount = p_amount
		folds = 0
		stamp = 1.0
		tone = PAPER.get(String(Fortunes.get_def(id).get("ink", "gold")), PAPER.gold)
		queue_redraw()

	func _draw() -> void:
		if id == "" or size.x < 100.0:
			return
		var w := size.x
		var h := size.y * 0.5
		var u := w / 640.0
		_pattern(Rect2(0, h, w, h), u)
		if folds == 0:
			_sheet(Rect2(0, 0, w, h), u)
		else:
			_pattern(Rect2(0, 0, w, h), u)
			_label(Rect2(0, 0, w, h), u)

	## Waves on waves, as on the paper cranes are folded from.
	func _pattern(r: Rect2, u: float) -> void:
		draw_rect(r, tone)
		var d := 64.0 * u
		var rows := int(r.size.y / (d * 0.25)) + 3
		var cols := int(r.size.x / d) + 2
		for j in rows:
			for i in cols:
				var c := r.position + Vector2((i + (0.5 if j % 2 else 0.0)) * d, j * d * 0.25)
				if c.y - d * 0.5 > r.end.y:
					continue
				_fan(c, d * 0.5, r, tone.lerp(Color.WHITE, 0.10))
				_fan(c, d * 0.42, r, tone.darkened(0.16))
				_fan(c, d * 0.33, r, tone.lerp(Color("fff3d6"), 0.62))
				_fan(c, d * 0.24, r, tone)
				_fan(c, d * 0.14, r, tone.lerp(Color("fff3d6"), 0.72))

	func _fan(c: Vector2, ra: float, r: Rect2, col: Color) -> void:
		var pts := PackedVector2Array()
		for i in 13:
			var q := c + Vector2.from_angle(PI + PI * i / 12.0) * ra
			pts.append(Vector2(clampf(q.x, r.position.x, r.end.x), clampf(q.y, r.position.y, r.end.y)))
		if absf(pts[0].x - pts[12].x) > 1.0 and pts[6].y < r.end.y - 0.5 and pts[0].y > r.position.y + 0.5:
			draw_colored_polygon(pts, col)

	## The first page: what the flap said, with everything that belongs on a proper fortune.
	func _sheet(r: Rect2, u: float) -> void:
		draw_rect(r, Color("fbf3df"))
		draw_rect(r.grow(-16.0 * u), tone, false, 7.0 * u)
		draw_rect(r.grow(-27.0 * u), Color(tone, 0.55), false, 2.5 * u)
		for q: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			var c := r.position + Vector2(30, 30) * u + q * (r.size - Vector2(60, 60) * u)
			draw_circle(c, 19.0 * u, Color("fbf3df"))
			Ui.pic(self, "crane", c, 46.0 * u)
		_words(r, u, 1.0)

	func _label(r: Rect2, u: float) -> void:
		if stamp <= 0.0:
			return
		var q := clampf(stamp * 3.2, 0.0, 1.0)
		var k := lerpf(1.7, 1.0, q * q) * (1.0 + 0.05 * exp(-stamp * 8.0) * sin(stamp * 34.0))
		var box := Rect2(-248.0 * u, -168.0 * u, 496.0 * u, 336.0 * u)
		draw_set_transform(r.get_center(), 0.0, Vector2.ONE * k)
		draw_colored_polygon(Ui.rounded(Rect2(box.position + Vector2(5, 9) * u, box.size), 26.0 * u), Color(0, 0, 0, 0.28 * q))
		draw_colored_polygon(Ui.rounded(box, 26.0 * u), Color(0.984, 0.953, 0.875, q))
		draw_polyline(_closed(Ui.rounded(box.grow(-11.0 * u), 18.0 * u)), Color(tone, q), 5.0 * u, true)
		_words(box, u, q)
		draw_set_transform(Vector2.ZERO)

	func _closed(pts: PackedVector2Array) -> PackedVector2Array:
		pts.append(pts[0])
		return pts

	func _words(r: Rect2, u: float, a: float) -> void:
		var f := Fortunes.get_def(id)
		var c := r.get_center()
		var pic := (232.0 if folds == 0 else 206.0) * u
		var at := Vector2(r.position.x + r.size.x * 0.255, c.y - 6.0 * u)
		if id == "birds" or id == "light":                      # pale things on pale paper need a field of colour
			draw_circle(at, pic * 0.46, Color(tone, 0.92 * a))
			draw_arc(at, pic * 0.42, 0.0, TAU, 48, Color(1, 1, 1, 0.6 * a), 3.0 * u, true)
		Ui.pic(self, String(f.get("pic", "coin")), at + Vector2(4, 7) * u, pic, Color(tone.darkened(0.6), 0.35 * a))
		Ui.pic(self, String(f.get("pic", "coin")), at, pic, Color(1, 1, 1, a))
		var x := r.position.x + r.size.x * 0.685
		var room := r.size.x * 0.47
		var fs := int(150.0 * u)
		while Ui.width(Ui.BIG, amount, fs) > room and fs > 12:
			fs -= 2
		Ui.say(self, Ui.BIG, amount, Vector2(x, c.y - (26.0 if folds == 0 else 20.0) * u), fs, Color(tone.darkened(0.42), a), 0.5)
		var name_ := String(f.get("name", ""))
		var ns := int(48.0 * u)
		while Ui.width(Ui.HAND, name_, ns) > room and ns > 10:
			ns -= 1
		Ui.say(self, Ui.HAND, name_, Vector2(x, c.y + 76.0 * u), ns, Color(Pal.INK, a), 0.5)
