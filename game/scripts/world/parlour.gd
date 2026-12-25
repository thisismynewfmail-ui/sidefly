class_name Parlour
extends Node3D
## Madame Crease's booth at the dark end of the workshop bench: a shoebox theatre with curtains, bulbs and a crystal ball.
## She is a paper fortune teller herself. Everything she does stands here; what it means is decided by Game and told by
## FortuneScreen. Long movements are written as little scenes that wait for each other (await).

const AT := Vector3(-150.0, -13.4, -3.0)                ## where the booth stands in the workshop
const LOW := Vector3(0.0, 20.5, 9.0)                    ## her head while she talks
const HIGH := Vector3(0.0, 27.6, 7.0)                   ## and while something lies on the board
const EASEL := Vector3(0.0, 8.0, 17.0)
const FLAT := -1.50                                     ## the folding board: lying down
const UP := -0.66                                       ## and set up for the audience
const PAGE := Vector3(0.0, 7.4, 0.30)                   ## the middle of the board, in its own space
const SQUARE := 0.72
const PRESS: Array[float] = [0.0, 0.05, 0.12, 0.24, 0.38, 0.58, 0.95]        ## seconds she holds her breath before each fold
const HANDS := 1.25
const ROOF: Array[Vector2] = [Vector2(-3.4, 47.6), Vector2(3.6, 47.6), Vector2(-8.4, 47.6), Vector2(8.6, 47.6), Vector2(-13.3, 47.6), Vector2(13.4, 47.6),
	Vector2(-22.6, 41.6), Vector2(22.8, 41.6), Vector2(-27.0, 41.6), Vector2(27.2, 41.6), Vector2(0.2, 47.6), Vector2(-17.4, 47.0), Vector2(17.6, 47.0), Vector2(-5.9, 47.6), Vector2(6.1, 47.6)]

signal stepped(dt: float)                               ## one frame, in her time
signal letter(ch: String, i: int)                       ## she has spelt another letter
signal ate                                              ## a crane has gone down

var kit: SetKit
var maw: Maw
var sheet: FoldSheet
var birds: Birds
var fx: Fx
var rush := 1.0                                         ## somebody is in a hurry
var close := 0.0                                        ## 0 the whole booth, 1 only the table
var want_close := 0.0
var _folds := 0.0
var _lean := 0.0
var _want_lean := 0.0
var power := 0.0                                        ## her lights
var lit := 0                                            ## bulbs that burn: one for every golden crane
var risk := 0.0                                         ## what the crystal ball shows: 0 mint, 0.5 gold, 1 red; below 0 it is violet
var curtain := 0.0
var pointer := Vector3(0, 20, 20)                       ## where the player points, in her space
var look := Vector3.ZERO
var watch := 0.0                                        ## 1: she looks at `look`, 0: at the pointer
var awe := 0.25
var sleepy := 0.0
var hover := -1                                         ## the corner or flap under the pointer
var corners := false                                    ## four corners wait to be picked
var flaps := false                                      ## four flaps do
var held := false                                       ## the player holds the paper
var easel: Node3D
var talk := 0.0                                         ## seconds she still has to say something

var _t := 0.0
var _curtain: Array
var _cur := 0.0
var _cur_v := 0.0
var _ties: Array[Node3D] = []
var _tie_k := 0.0
var _sign: Array
var _bulbs: Array[MultiMeshInstance3D] = []
var _bulb_m: Array
var _sockets: Array[Vector2] = []
var _ball_m: Array
var _glass: Node3D
var _ball_c := Color("8b4fe0")
var _flame: Node3D
var _links: Array[MultiMeshInstance3D] = []
var _head := Vector3(0, -8, 9)
var _head_v := Vector3.ZERO
var _head_to := Vector3(0, -8, 9)
var _nod := 0.0
var _hands: Array[Hand] = []
var _easel_a := FLAT
var _easel_v := 0.0
var _easel_to := FLAT
var _square: Node3D
var _doors: Array[Node3D] = []
var _door_a: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _door_to: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _pics: Array[Sprite3D] = []
var _tape: Sprite3D
var _shake := 0.0
var _dip := 0.0                                         ## the lights have gone down for a moment
var _busy_hands := false
var _wide := true
var _party := 0.0


class Hand:
	var node: Node3D
	var side := 1.0
	var p := Vector3.ZERO
	var r := Vector3.ZERO
	var to := Vector3.ZERO
	var turn := Vector3.ZERO
	var rate := 9.0
	var rest := Vector3.ZERO
	var rest_r := Vector3.ZERO
	var size := 0.0
	var grow := 0.0                                     ## 0: still up her sleeve

	func go(at: Vector3, rot: Vector3, speed := 9.0) -> void:
		to = at
		turn = rot
		rate = speed

	## Put the fingertips there.
	func touch(tip: Vector3, rot: Vector3, speed := 12.0) -> void:
		go(tip - Basis.from_euler(rot) * Vector3(0, -7.4 * HANDS, 0), rot, speed)

	func home(speed := 7.0) -> void:
		go(rest, rest_r, speed)


func _init() -> void:
	kit = SetKit.get_set("fortune")
	position = AT
	visible = false
	_put("fo_back")
	_put("fo_front", Vector3(0, 0, 2.0))
	_sign = kit.own({"haze": 0.0})
	_put("fo_sign", Vector3(0, 37.6, 4.2), _sign)
	_curtain = kit.own({"drape": Vector4(0, 12.5, 34.5, 0)})
	_put("fo_cur0", Vector3(-26.2, 0, -1.6), _curtain)
	_put("fo_cur1", Vector3(26.2, 0, -1.6), _curtain)
	for s: float in [-1.0, 1.0]:
		_ties.append(_put("fo_tie", Vector3(22.2 * s, 12.9, 0.2)))
	_put("fo_bust", Vector3(0, 4.0, -1.0))
	_put("fo_table", Vector3(0, 7.5, 10.0))
	_put("fo_ball", Vector3(14.6, 7.5, 12.0))
	_ball_m = kit.own({})
	_glass = _put("fo_glass", Vector3(14.6, 15.6, 12.0), _ball_m)
	_put("fo_candle", Vector3(-15.4, 7.5, 10.0))
	_flame = _put("fo_flame", Vector3(-15.4, 14.0, 10.0))
	var card := _put("fo_card", Vector3(-14.6, 7.5, 15.5))
	card.scale = Vector3.ONE * 0.72
	card.rotation.y = -0.17
	_bulb_m = kit.own({})
	_find_sockets()
	for id: String in ["fo_bulb", "fo_bulb__glow"]:
		_bulbs.append(_many(id, 18, _bulb_m[1] if id.ends_with("glow") else _bulb_m[0]))
	for id: String in ["fo_link", "fo_link2"]:
		_links.append(_many(id, 16, kit.still[0]))
	maw = Maw.new()
	maw.setup(kit)
	maw.scale = Vector3.ONE * 1.05
	add_child(maw)
	for s: float in [-1.0, 1.0]:
		var h := Hand.new()
		h.side = s
		h.node = _put("fo_glove" if s > 0.0 else "fo_glove2")
		h.node.scale = Vector3.ONE * HANDS
		# one hand strokes the crystal ball, the other drums on the edge of the table
		h.rest = Vector3(18.4, 27.4, 11.5) if s > 0.0 else Vector3(-21.0, 15.8, 14.5)
		h.rest_r = Vector3(-0.22, 0.0, -0.36) if s > 0.0 else Vector3(-0.17, 0.0, 0.20)
		h.p = Vector3(9.0 * s, 10.0, -3.0)
		h.r = h.rest_r
		h.to = h.p
		h.turn = h.r
		_hands.append(h)
	easel = Node3D.new()
	easel.position = EASEL
	add_child(easel)
	easel.add_child(kit.piece("fo_easel"))
	_square = Node3D.new()
	add_child(_square)
	_square.add_child(kit.piece("fo_in"))
	var at := [Vector3(0, 8.6, 0.1), Vector3(8.6, 0, 0.1), Vector3(0, -8.6, 0.1), Vector3(-8.6, 0, 0.1)]
	for i in 4:
		var s := Sprite3D.new()
		s.position = (at[i] as Vector3) * Vector3(0.615, 0.615, 0) + Vector3(0, 0, 0.16)
		s.pixel_size = 4.6 / 256.0
		s.shaded = false
		s.render_priority = 13
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		_square.add_child(s)
		_pics.append(s)
		var d := kit.piece("fo_f%d" % i)
		d.position = at[i]
		_square.add_child(d)
		_doors.append(d)
	_square.visible = false
	sheet = FoldSheet.new()
	sheet.position = PAGE
	easel.add_child(sheet)
	_tape = Sprite3D.new()
	_tape.texture = Ui.tex("tape")
	_tape.modulate = Color("b48cff")
	_tape.render_priority = 14
	_tape.shaded = false
	_tape.visible = false
	easel.add_child(_tape)
	birds = Birds.new()
	add_child(birds)
	fx = Fx.new()
	add_child(fx)


func _put(id: String, at := Vector3.ZERO, mats: Array = []) -> Node3D:
	var n := kit.piece(id, false, mats)
	n.position = at
	add_child(n)
	return n


func _many(id: String, count: int, mat: ShaderMaterial) -> MultiMeshInstance3D:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_colors = true
	m.mesh = kit.meshes.get(id)
	m.instance_count = count
	m.custom_aabb = AABB(Vector3(-60, -20, -30), Vector3(120, 90, 80))
	for i in count:
		m.set_instance_color(i, Color.WHITE)
		m.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.ZERO))
	var n := MultiMeshInstance3D.new()
	n.multimesh = m
	n.material_override = mat
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	return n


## The same arch as in art/fortune.py: eighteen bulbs, evenly from the bottom left over the top to the bottom right.
func _find_sockets() -> void:
	var g := 2.05
	var a := 25.0 + g
	var pts: Array[Vector2] = [Vector2(-a, 0), Vector2(-a, 33.0 * 0.62)]
	for i in range(59, 0, -1):
		var t := PI * i / 60.0
		pts.append(Vector2(cos(t) * a, 33.0 * 0.62 + pow(sin(t), 0.75) * (33.0 * 0.38 + g)))
	pts.append_array([Vector2(a, 33.0 * 0.62), Vector2(a, 0)])
	var total := 0.0
	for i in pts.size() - 1:
		total += pts[i].distance_to(pts[i + 1])
	for b in 18:
		var want := total * (b + 0.62) / 18.24
		for i in pts.size() - 1:
			var l := pts[i].distance_to(pts[i + 1])
			if want <= l:
				_sockets.append(pts[i].lerp(pts[i + 1], want / l))
				break
			want -= l


# --- her time -----------------------------------------------------------------------------------------------------------------

## Every frame while she is on. at: the camera, in the workshop's space.
func tick(dt: float) -> void:
	dt = minf(dt, 0.05)
	var d := dt * rush
	_t += d
	stepped.emit(d)
	_lights(d)
	_face(d)
	_handle(d)
	_board(d)
	_strips()
	_roof(d)
	_shake = move_toward(_shake, 0.0, d * 2.2)


func wait(s: float) -> void:
	while s > 0.0:
		s -= await stepped


## Do something for a while. f gets 0 to 1.
func during(s: float, f: Callable) -> void:
	var t := 0.0
	while t < s:
		t = minf(t + await stepped, s)
		f.call(t / s)


## Whatever was going on, it is over.
func cancel() -> void:
	for c: Dictionary in stepped.get_connections():
		stepped.disconnect(c.callable)
	rush = 1.0
	maw.be_still()
	corners = false
	flaps = false
	held = false
	hover = -1
	_busy_hands = false
	_want_lean = 0.0


# --- where the camera is ------------------------------------------------------------------------------------------------------

## In her space: position and tilt.
func camera(aspect: float) -> Array:
	_wide = aspect > 1.25
	var u := Ui.ease_io(close)
	var k := _folds                                    # the thicker the paper, the closer we lean; her eyes stay in the picture
	var push := Ui.ease_io(_lean) * minf(k, 6.0)       # nobody breathes
	var d: float
	var at: Vector3
	if _wide:
		d = lerpf(108.0, 77.0 - 1.0 * k - 1.2 * push, u)
		at = Vector3(d * Stage.HALF * aspect * lerpf(0.28, 0.28 + 0.013 * k + 0.004 * push, u), lerpf(22.0, 21.4 - 0.20 * push, u), d)
	else:
		d = lerpf(46.0, 30.0 - 0.25 * k - 0.25 * push, u) / (2.0 * Stage.HALF * aspect)
		var h := d * 2.0 * Stage.HALF
		at = Vector3(0.0, lerpf(24.0 - h * 0.21, 20.6 - h * 0.17, u), d)
	at.x += 0.35 * _shake * sin(_t * 71.0)
	at.y += 0.35 * _shake * cos(_t * 63.0)
	return [at, 0.0]


# --- light --------------------------------------------------------------------------------------------------------------------------

func _lights(d: float) -> void:
	_dip = move_toward(_dip, 0.0, d * 1.1)
	_party = move_toward(_party, 0.0, d * 0.35)
	var p := power * (1.0 - 0.75 * _dip)
	for m: ShaderMaterial in _sign:
		m.set_shader_parameter("burn", Color(1, 1, 1, p))
	for m: ShaderMaterial in _bulb_m:
		m.set_shader_parameter("burn", Color(1, 1, 1, p * (1.0 + 0.5 * _party)))
	for i in 18:
		var on := i < lit
		if _party > 0.01:
			on = fmod(_t * 5.0 + i * 0.334, 1.0) < 0.5
		elif on:
			on = p > 0.02
		var s := 1.0 if on else 0.0001
		var at := _sockets[i]
		for b in _bulbs:
			b.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * s), Vector3(at.x, at.y, 3.6)))
	# the ball: how likely the paper is to give way
	var c := Color("8b5cff")
	if risk >= 0.0:
		c = Color("2ff0b8").lerp(Color("ffc230"), clampf(risk * 2.0, 0.0, 1.0)).lerp(Color("ff2f3f"), clampf(risk * 2.0 - 1.0, 0.0, 1.0))
	_ball_c = _ball_c.lerp(c, 1.0 - exp(-d * 6.0))
	var beat := 0.5 + 0.5 * sin(_t * lerpf(1.6, 11.0, clampf(risk, 0.0, 1.0)))
	var e := p * (0.55 + 0.45 * beat * (0.5 + 0.5 * clampf(risk, 0.0, 1.0)))
	for m: ShaderMaterial in _ball_m:
		m.set_shader_parameter("burn", Color(_ball_c.r, _ball_c.g, _ball_c.b, 0.18 + 0.82 * e))
	_glass.scale = Vector3.ONE * (1.0 + 0.015 * beat)
	var f := 0.9 + 0.12 * sin(_t * 11.0) + 0.10 * sin(_t * 17.3 + 1.0)
	_flame.scale = Vector3(0.9 + 0.1 * f, f, 1.0)
	_flame.rotation.z = 0.10 * sin(_t * 3.1)


## The light that falls out of the ball. Call after Nook.light().
func shine() -> void:
	var g := RenderingServer.global_shader_parameter_set
	var l := _ball_c.srgb_to_linear()
	var e := power * (1.1 + 1.0 * clampf(risk, 0.0, 1.0)) * (1.0 - 0.6 * _dip)
	var at := AT + Vector3(14.6, 16.0, 17.0)
	g.call("g_spark", Vector4(at.x, at.y, at.z, 11.0))
	g.call("g_spark_col", Color(l.r * e, l.g * e, l.b * e, 1.0))


## How the workshop is lit while we are here: lamp, sky, street, neon.
func mood() -> Vector4:
	var p := power * (1.0 - 0.6 * _dip)
	return Vector4(lerpf(0.30, 1.18, p), lerpf(0.20, 0.42, p), lerpf(0.22, 0.42, p), lerpf(0.10, 1.25, p) + 0.5 * _party)


# --- her face ------------------------------------------------------------------------------------------------------------------------

func _face(d: float) -> void:
	_cur_v += ((curtain - _cur) * 46.0 - _cur_v * 7.5) * d
	_cur += _cur_v * d
	for m: ShaderMaterial in _curtain:
		m.set_shader_parameter("drape", Vector4(clampf(_cur, -0.05, 1.03), 12.5, 34.5, clampf(_cur_v * 0.55, -1.6, 1.6) + 0.12))
	_tie_k = move_toward(_tie_k, 1.0 if _cur > 0.95 and curtain > 0.5 else 0.0, d * 5.0)
	for t in _ties:
		t.visible = _tie_k > 0.0
		t.scale = Vector3.ONE * maxf(Ui.pop(_tie_k), 0.001)
	var to := _head_to + Vector3(0.35 * sin(_t * 0.9), 0.30 * sin(_t * 1.7) - 2.2 * sleepy, 0.0)
	_head_v += ((to - _head) * 62.0 - _head_v * 9.5) * d
	_head += _head_v * d
	_bud = move_toward(_bud, _open, d * 2.6)
	maw.position = _head
	maw.scale = Vector3.ONE * lerpf(0.10, 1.05, Ui.pop(_bud))
	maw.visible = _bud > 0.0
	_nod = lerpf(_nod, 0.0, 1.0 - exp(-d * 6.0))
	maw.rotation = Vector3(0.10 * sleepy + _nod, 0.05 * sin(_t * 0.7), 0.035 * sin(_t * 1.1) + 0.10 * sleepy * sin(_t * 0.6) - clampf(_head_v.x * 0.01, -0.2, 0.2))
	talk = maxf(talk - d, 0.0)
	if not maw.busy():
		if talk > 0.0:
			var a := 0.10 + 0.30 * absf(sin(_t * 13.0)) * (0.55 + 0.45 * sin(_t * 5.1))
			maw.hold(a, 0.06 * sin(_t * 7.0))
		elif _gape == Vector2.ZERO:
			maw.hold(0.02 + 0.02 * sin(_t * 1.7) + 0.10 * sleepy * (0.5 + 0.5 * sin(_t * 1.3)))
		else:
			maw.hold(_gape.x, _gape.y)
	maw.doze = move_toward(maw.doze, sleepy, d * 3.0)
	for i in 4:
		var want := 0.0
		if corners:
			want = 1.0 if hover == i else 0.26 * maxf(sin(_t * 3.2 - [0.0, 1.57, 4.71, 3.14][i]), 0.0)
		maw.lifts[i] = lerpf(maw.lifts[i], want, 1.0 - exp(-d * 14.0))
	maw.tick(d)
	awe = lerpf(awe, 0.25, 1.0 - exp(-d * 1.2))

var _gape := Vector2.ZERO                               ## a mouth that stays open
var _bud := 0.0                                         ## she unfolds like a flower
var _open := 0.0


## What the eyes follow, in the workshop's space.
func eyes() -> Vector2:
	var p := pointer.lerp(look, watch) + AT
	return Vector2(p.x, p.y)


func say(seconds: float) -> void:
	talk = seconds


# --- her hands -------------------------------------------------------------------------------------------------------------------------

func _handle(d: float) -> void:
	for h in _hands:
		var to := h.to
		if h.to == h.rest:
			if h.side > 0.0:                                              # round and round over the ball
				to += Vector3(1.5 * cos(_t * 1.9), 0.5 * sin(_t * 2.4), 1.2 * sin(_t * 1.9))
			elif fmod(_t, 5.0) < 0.9:                                     # she drums her fingers
				to.y += 0.5 * absf(sin(_t * 14.0))
			else:
				to.y += 0.3 * sin(_t * 1.7)
		var k := 1.0 - exp(-d * h.rate)
		h.size = move_toward(h.size, h.grow, d * 3.4)
		h.node.scale = Vector3.ONE * maxf(HANDS * Ui.pop(h.size), 0.001)
		h.p = h.p.lerp(to, k)
		h.r = Vector3(lerp_angle(h.r.x, h.turn.x, k), lerp_angle(h.r.y, h.turn.y, k), lerp_angle(h.r.z, h.turn.z, k))
		h.node.visible = h.size > 0.0
		h.node.transform = Transform3D(Basis.from_euler(h.r).scaled(h.node.scale), h.p)


## Neck and arms: strips of two colours, folded over and over each other.
func _strips() -> void:
	var rows: Array[Array] = [[], []]
	var top := _head + Vector3(0, -7.2 * maw.scale.y, -1.6)
	_strip(rows, Vector3(0, 14.6, -1.0), top, Vector3.ZERO, 7, 1.0)
	for h in _hands:
		if h.size <= 0.0:
			continue
		var wrist := h.p + Basis.from_euler(h.r) * Vector3(0, 1.0, 0)
		var shoulder := Vector3(10.0 * h.side, 11.0, 0.5)
		_strip(rows, shoulder, wrist, Vector3(6.0 * h.side, 1.5, 1.0), 8, 0.86)
	for i in 2:
		var m := _links[i].multimesh
		for j in m.instance_count:
			m.set_instance_transform(j, rows[i][j] if j < rows[i].size() else Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.ZERO))


func _strip(rows: Array[Array], a: Vector3, b: Vector3, bend: Vector3, count: int, size: float) -> void:
	var mid := (a + b) * 0.5 + bend
	var l := a.distance_to(mid) + mid.distance_to(b)
	if a.distance_to(b) < 0.6 or b.y < a.y - 30.0:
		return
	var lean := acos(clampf(l * 0.94 / (count * 2.5 * size), 0.12, 1.0))
	for i in count:
		var u := (i + 0.5) / count
		var p := a.lerp(mid, u).lerp(mid.lerp(b, u), u)
		var t := (mid - a).lerp(b - mid, u).normalized()
		var side := t.cross(Vector3(0, 0, 1)).normalized()
		var out := side.cross(t)
		var s := 1.0 if i % 2 else -1.0
		var along := t * cos(lean) + out * sin(lean) * s
		rows[i % 2].append(Transform3D(Basis(side, along, side.cross(along)).scaled(Vector3.ONE * size), p))


# --- the folding board ---------------------------------------------------------------------------------------------------------------------

func _board(d: float) -> void:
	close = move_toward(close, want_close, d * 1.7)
	_folds = lerpf(_folds, float(sheet.n) if sheet.visible else 0.0, 1.0 - exp(-d * 5.0))
	_lean = move_toward(_lean, _want_lean, d * (1.4 if _want_lean > 0.5 else 2.6))
	_easel_v += ((_easel_to - _easel_a) * 90.0 - _easel_v * 12.0) * d
	_easel_a += _easel_v * d
	easel.rotation.x = minf(_easel_a, -0.2)
	for i in 4:
		var want := _door_to[i]
		if flaps:
			want = 0.62 if hover == i else 0.07 + 0.07 * maxf(sin(_t * 2.6 - i * 1.57), 0.0)
		_door_a[i] = lerpf(_door_a[i], want, 1.0 - exp(-d * (11.0 if want > 1.0 else 9.0)))
		var a := _door_a[i]
		_doors[i].rotation = [Vector3(-a, 0, 0), Vector3(0, a, 0), Vector3(a, 0, 0), Vector3(0, -a, 0)][i]
	if sheet.visible and sheet.look.stamp < 1.0:
		var was := sheet.look.stamp
		sheet.look.stamp = minf(was + d * 1.6, 1.0)
		sheet.redraw()
		if was < 0.31 and sheet.look.stamp >= 0.31:
			Audio.sfx("stamp", 0.8, 1.0 + 0.04 * sheet.n)
			_shake = maxf(_shake, 0.25)
			sheet.shake = 0.0


## Which way the board faces, and what is right and up on it.
func _on_page(p: Vector3) -> Vector3:
	return easel.transform * (PAGE + p)


## Right in front of a point of the board: rings and bursts would cut into the slanted paper otherwise.
func _before(p: Vector3) -> Vector3:
	return _on_page(p) + Vector3(0, 0, 5.0)


## The point of her space that lies under a pixel, on a plane through `at` that looks along `n`.
func _ray(cam: Camera3D, px: Vector2, at: Vector3, n: Vector3) -> Vector3:
	var o := cam.project_ray_origin(px) - AT
	var r := cam.project_ray_normal(px)
	var k := r.dot(n)
	return o + r * ((at - o).dot(n) / k) if absf(k) > 0.0001 else at


func point(cam: Camera3D, px: Vector2) -> void:
	pointer = _ray(cam, px, Vector3(0, 0, 22), Vector3(0, 0, 1))


## The corner of her face under a pixel, or -1.
func corner_at(cam: Camera3D, px: Vector2) -> int:
	var p := _ray(cam, px, _head + Vector3(0, 0, 5.0), Vector3(0, 0, 1)) - _head
	if absf(p.x) > 11.0 or absf(p.y) > 11.5:
		return -1
	return (Maw.RED if p.x < 0.0 else Maw.BLUE) if p.y > 0.0 else (Maw.GOLD if p.x < 0.0 else Maw.MINT)


## The flap under a pixel, or -1.
func flap_at(cam: Camera3D, px: Vector2) -> int:
	var q := _on_square(cam, px)
	if absf(q.x) > 10.0 or absf(q.y) > 10.0:
		return -1
	if absf(q.y) > absf(q.x):
		return 0 if q.y > 0.0 else 2
	return 1 if q.x > 0.0 else 3


func _on_square(cam: Camera3D, px: Vector2) -> Vector3:
	var n := (easel.basis * Vector3(0, 0, 1)).normalized()
	return easel.transform.affine_inverse() * _ray(cam, px, _on_page(Vector3(0, 0, 0.6)), n) / SQUARE - PAGE / SQUARE


## Where a pixel is on the sheet: x from the crease, y up.
func sheet_at(cam: Camera3D, px: Vector2) -> Vector2:
	var n := (easel.basis * Vector3(0, 0, 1)).normalized()
	var p := easel.transform.affine_inverse() * _ray(cam, px, _on_page(Vector3(0, 0, FoldSheet.THICK[sheet.n])), n) - PAGE
	return Vector2(p.x, p.y)


## The point of her space under a pixel, this far in front of the back wall.
func under(cam: Camera3D, px: Vector2, z: float) -> Vector3:
	return _ray(cam, px, Vector3(0, 0, z), Vector3(0, 0, 1))


func mouth_point() -> Vector3:
	return AT + _head + Vector3(0, 0, 9.0)


func page_point(p := Vector3.ZERO) -> Vector3:
	return AT + _on_page(p)


func ball_point() -> Vector3:
	return AT + Vector3(14.6, 16.4, 14.0)


# --- cranes on the roof -----------------------------------------------------------------------------------------------------------------------

## As many as sit there and as many as belong there. The others come flying in.
func perch(count: int, from := Vector3(90, 34, 26)) -> void:
	count = mini(count, ROOF.size())
	var free: Array[int] = []
	for i in count:
		free.append(i)
	var here: Array[Birds.Bird] = []
	for b in birds.list:
		if b.data.get("job", "") == "roof":
			here.append(b)
	for b in here:
		if free.has(int(b.data.spot)):
			free.erase(int(b.data.spot))
		else:
			b.data.job = "away"
			b.data.t = 0.0
	var late := 0
	for i in free:
		var b := birds.add(from + Vector3(late * 5.0, sin(late * 2.1) * 5.0, cos(late * 1.7) * 3.0), i * 5 + 1)
		b.size = 1.0
		b.yaw = PI
		b.data = {"job": "roof", "spot": i, "t": -0.07 * late}
		late += 1


func _roof(d: float) -> void:
	for b: Birds.Bird in birds.list.duplicate():
		b.data.t = float(b.data.get("t", 0.0)) + d
		match String(b.data.get("job", "")):
			"roof":
				var s := ROOF[int(b.data.spot)]
				var to := Vector3(s.x, s.y - 0.45, 4.0 if absf(s.x) < 19.5 else 2.2)
				if float(b.data.t) < 0.0:
					b.face(d, PI)
					continue
				var dist := b.p.distance_to(to)
				if dist > 0.5:
					b.go(to + Vector3(0, minf(dist * 0.12, 3.0), minf(dist * 0.1, 5.0)), 2.6 if dist > 20.0 else 4.5, d)
					b.open = move_toward(b.open, clampf(dist / 6.0, 0.0, 1.0), d * 6.0)
					b.rate = 13.0
					b.face(d, 0.0 if s.x < 0.0 else PI)
				else:
					var hop := maxf(sin(_t * 7.0 + s.x), 0.0) if fmod(_t * 0.19 + s.x * 0.31, 1.0) < 0.07 else 0.0
					b.p = b.p.lerp(to + Vector3(0, 0.9 * hop, 0), 1.0 - exp(-d * 14.0))
					b.v = Vector3.ZERO
					b.open = move_toward(b.open, 0.35 * hop, d * 5.0)
					b.face(d, 0.0 if s.x < 0.0 else PI)
			"feed":
				var u := clampf(float(b.data.t) / float(b.data.time), 0.0, 1.0)
				var a: Vector3 = b.data.from
				var e := Ui.ease_io(u)
				var turn_ := TAU * e * float(b.data.way)
				var goal := _head + Vector3(0, 0.4, 7.0)
				var q := a.lerp(goal, e) + Vector3(sin(turn_) * 7.0, (1.0 - cos(turn_)) * 2.4 + 5.0 * sin(PI * e), 11.0 * sin(PI * e))
				b.v = (q - b.p) / maxf(d, 0.0001)
				b.p = q
				b.open = 1.0
				b.rate = 19.0
				b.size = lerpf(1.0, 0.72, e)
				b.face(d, 0.0)
				look = b.p
				if u >= 1.0:
					birds.drop(b)
					_bite()
			"prize":                                                            # out of the paper, up and away to the counter
				var u := clampf(float(b.data.t) / 0.95, 0.0, 1.0)
				if float(b.data.t) < 0.0:
					b.size = 0.001
					continue
				var a: Vector3 = b.data.from
				var goal: Vector3 = b.data.to
				var mid: Vector3 = a + b.data.mid
				var e := Ui.ease_io(u)
				var q := a.lerp(mid, e).lerp(mid.lerp(goal, e), e)
				b.v = (q - b.p) / maxf(d, 0.0001)
				b.p = q
				b.open = 1.0
				b.rate = 18.0
				b.size = 1.1 * minf(u * 5.0, 1.0) * lerpf(1.0, 0.6, e)
				b.face(d, 0.0)
				if u >= 1.0:
					birds.drop(b)
					(b.data.home as Callable).call()
			"away":
				b.go(b.p + Vector3(9, 5, 4), 3.0, d)
				b.open = 1.0
				b.face(d, 0.0)
				if float(b.data.t) > 1.2:
					birds.drop(b)
	birds.show_all()


func _bite() -> void:
	_gape = Vector2(0.95, 0.0)
	maw.snap(true, 1.0, 0.17)
	Audio.sfx("snap", 0.9, randf_range(0.94, 1.06), 0.0)
	Audio.sfx("chew", 0.6, randf_range(0.9, 1.1), 0.0)
	_nod = -0.16
	var at := _head + Vector3(0, 0, 10.0)
	fx.scraps(at, Vector3(0, 9, 4), 9, [Pal.PAPER, Color("d8c4ff"), Color("ffc0e0"), Color("a2f2dd")], 0.55)
	fx.put(Fx.RING, at, Vector3.ZERO, 11.0, 0.3, Color("cdb0ff"), 0.7)
	ate.emit()


# --- little scenes ------------------------------------------------------------------------------------------------------------------------------

## The lights come on, the curtain opens, and there she is.
func enter(flock: int, golden: int, awake: bool) -> void:
	cancel()
	visible = true
	power = 0.0
	lit = 0
	curtain = 0.0
	_cur = 0.0
	_cur_v = 0.0
	close = 0.0
	want_close = 0.0
	risk = -1.0
	watch = 0.0
	_gape = Vector2.ZERO
	_head = Vector3(0, 14.6, 0)
	_head_v = Vector3.ZERO
	_head_to = _head
	_bud = 0.0
	_open = 0.0
	_easel_a = FLAT
	_easel_to = FLAT
	_square.visible = false
	sheet.visible = false
	_tape.visible = false
	sleepy = 1.0
	maw.doze = 1.0
	for h in _hands:
		h.p = Vector3(9.0 * h.side, 10.0, -3.0)
		h.size = 0.0
		h.grow = 0.0
		h.go(h.p, h.rest_r)
	birds.list.clear()
	perch(flock)
	await wait(0.62)
	Audio.sfx("strike", 0.45, 1.3)
	await during(0.42, func(u: float) -> void: power = u if u > 0.72 else (0.65 if fmod(u * 9.0, 1.0) > 0.45 else 0.08))
	power = 1.0
	_ring_up(golden)
	curtain = 1.0
	Audio.sfx("sheet", 0.7, 0.8)
	await wait(0.36)
	_open = 1.0
	_head_to = LOW
	_head_v = Vector3(0, 60, 0)
	Audio.sfx("pop", 0.7, 0.8)
	await wait(0.16)
	for h in _hands:
		h.grow = 1.0
		h.home(7.0)
		Audio.sfx("pop", 0.4, 1.2 + 0.1 * h.side, 0.0)
		await wait(0.08)
	await wait(0.20)
	sleepy = 0.0 if awake else 0.72
	if awake:
		maw.snap(true, 0.5, 0.24)
		Audio.sfx("snap", 0.5)


## Bulb after bulb, one for every golden crane that was found.
func _ring_up(golden: int) -> void:
	for i in mini(golden, 18):
		lit = i + 1
		Audio.note("tick", i, 0.35)
		await wait(0.055)


## Three of them take off, loop, and are gone. from the hat: when it is on the house she brings her own.
func on_roof() -> int:
	return birds.list.filter(func(b: Birds.Bird) -> bool: return b.data.get("job", "") == "roof").size()


func feed(free: bool, many := 3) -> void:
	watch = 1.0
	_gape = Vector2(0.95, 0.0)
	var eat: Array[Birds.Bird] = []
	if free:
		var b := birds.add(_head + Vector3(1.5, 13.0, 1.0), 4)
		b.size = 1.0
		eat.append(b)
		Audio.sfx("pop", 0.7, 1.2)
	else:
		var here := birds.list.filter(func(b: Birds.Bird) -> bool: return b.data.get("job", "") == "roof")
		here.sort_custom(func(a: Birds.Bird, b: Birds.Bird) -> bool: return int(a.data.spot) < int(b.data.spot))
		for i in mini(many, here.size()):
			eat.append(here[i])
	var beat := 0.24 if eat.size() <= 3 else 0.24 * pow(3.0 / eat.size(), 0.75)      # a big meal goes down faster
	await wait(0.16)
	for i in eat.size():
		var b := eat[i]
		b.data = {"job": "feed", "t": 0.0, "time": 0.66 if not free else 0.9, "from": b.p, "way": 1.0 if i % 2 else -1.0}
		Audio.note("chirp", i, 0.7)
		await wait(beat)
	await wait(0.50 if not free else 0.72)
	_gape = Vector2.ZERO
	for i in 3:
		maw.snap(i % 2 == 1, 0.24, 0.16)
	Audio.sfx("chew", 0.8, 0.85, 0.0)
	await wait(0.50)
	watch = 0.0


## She spells the colour, and her mouth goes up, down, left, right.
func spell(corner: int) -> void:
	corners = false
	hover = -1
	var word := String(Fortunes.CORNERS[corner]).to_upper()
	watch = 1.0
	look = Vector3(0, 21, 40)
	for i in word.length():
		maw.snap(i % 2 == 0, 0.78 if i % 2 == 0 else 0.62, 0.225 - 0.018 * i)
		letter.emit(word[i], i)
		await maw.snapped
		Audio.sfx("snap", 0.8, 0.9 + 0.09 * i, 0.0)
		_nod = -0.05
	watch = 0.0


## Her hands pull the folded paper out of her mouth and lay it on the board.
func serve(four: Array[String]) -> void:
	for i in 4:
		_door_a[i] = 0.0
		_door_to[i] = 0.0
		var t := Ui.tex(String(Fortunes.get_def(four[i]).pic))
		_pics[i].texture = t
		_pics[i].pixel_size = 4.9 / maxf(t.get_width(), t.get_height()) if t else 0.02
		_pics[i].modulate = Color.WHITE
		_pics[i].scale = Vector3.ONE
		_pics[i].position.z = 0.16
	want_close = 1.0
	_easel_to = UP
	_head_to = HIGH
	_gape = Vector2(0.85, 0.0)
	_busy_hands = true
	Audio.sfx("sheet", 0.7)
	_square.visible = true
	var spin := randf_range(-0.12, 0.12)
	await during(0.62, func(u: float) -> void:
		var e := Ui.ease_io(clampf(u * 1.1, 0.0, 1.0))
		var from := _head + Vector3(0, -1.0, 8.0)
		var goal := _on_page(Vector3(0, 0, 0.42))
		var p := from.lerp(goal, e) + Vector3(0, 0, 5.0 * sin(PI * e))
		_square.transform = Transform3D(Basis(Vector3(1, 0, 0), lerpf(0.0, _easel_a, e)) * Basis(Vector3(0, 0, 1), spin * (1.0 - e) * 6.0) * Basis.from_scale(Vector3.ONE * lerpf(0.16, SQUARE, e)), p)
		for h in _hands:
			h.touch(p + Vector3(6.2 * h.side * e, 1.0, 1.6), Vector3(-0.25, 0, -0.75 * h.side), 26.0))
	_gape = Vector2.ZERO
	maw.snap(true, 0.3, 0.16)
	Audio.sfx("press", 0.6, 1.3)
	_shake = 0.2
	fx.puff(_on_page(Vector3(0, -6, 1)), 8, 7.0, Color("e8dcc0"), 1.4)
	_easel_v += 1.2
	for h in _hands:
		h.home(8.0)
	_busy_hands = false


func _stick_square() -> void:
	_square.transform = Transform3D(easel.basis * Basis.from_scale(Vector3.ONE * SQUARE), _on_page(Vector3(0, 0, 0.42)))


## The flap that was picked, and what is under it.
func open_flap(i: int) -> void:
	flaps = false
	hover = -1
	_door_to[i] = 2.75
	Audio.sfx("sheet", 0.8, 1.15)
	watch = 1.0
	look = _square.transform * _pics[i].position
	await wait(0.16)
	var at := _square.transform * _pics[i].position + Vector3(0, 0, 5.0)
	var col: Color = Color("ffe39a")
	fx.burst(at, col, 14, 15.0)
	Audio.sfx("fortune", 0.8)
	var home := _pics[i].position
	await during(0.36, func(u: float) -> void:
		_pics[i].scale = Vector3.ONE * (1.0 + 0.6 * sin(PI * minf(u * 1.3, 1.0)) + 0.42 * u)
		_pics[i].position = home + Vector3(0, 0, 1.6 * Ui.ease_out(u)))


## The other three, so that nobody has to wonder.
func open_rest(but: int) -> void:
	for i in 4:
		if i != but:
			_door_to[i] = 2.45
			_pics[i].modulate = Color(0.62, 0.60, 0.72)
			Audio.sfx("sheet", 0.4, 1.3 + 0.1 * i, 0.0)
			await wait(0.10)


## The four doors go back where they came from; what they promised lies on the board.
func lay(id: String, amount: String, i: int, px: float) -> void:
	var from := _square.transform
	var start := easel.transform.affine_inverse() * (_square.transform * _pics[i].position)
	_busy_hands = true
	Audio.sfx("sheet", 0.6)
	for q in 4:
		_door_to[q] = 0.0
	sheet.start(id, amount, px)
	sheet.scale = Vector3.ONE * 0.2
	sheet.position = start
	_gape = Vector2(0.9, 0.0)
	await during(0.42, func(u: float) -> void:
		var e := Ui.ease_io(u)
		var goal := _head + Vector3(0, 0, 7.0)
		_square.transform = Transform3D(from.basis.orthonormalized().slerp(Basis.IDENTITY, e) * Basis.from_scale(Vector3.ONE * lerpf(SQUARE, 0.12, e)), from.origin.lerp(goal, e) + Vector3(0, 2.0 * sin(PI * e), 7.0 * sin(PI * e)))
		var s := Ui.ease_out(u)
		sheet.position = start.lerp(PAGE, s) + Vector3(0, 0, 3.0 * sin(PI * s))
		sheet.scale = Vector3.ONE * lerpf(0.2, 1.0, s)
		sheet.rotation.z = 0.5 * (1.0 - s))
	_square.visible = false
	sheet.position = PAGE
	sheet.scale = Vector3.ONE
	sheet.rotation = Vector3.ZERO
	_gape = Vector2.ZERO
	maw.snap(true, 0.8, 0.18)
	Audio.sfx("snap", 0.8)
	Audio.sfx("press", 0.5, 1.5)
	fx.scraps(_head + Vector3(0, 0, 10), Vector3(0, 7, 3), 6, [Pal.PAPER, Color("e8d8b0")], 0.5)
	fx.puff(_on_page(Vector3(0, -4, 0.6)), 7, 6.0, Color("e8dcc0"), 1.3)
	_easel_v += 1.0
	wait_hands()
	watch = 0.0


## Both hands beside the paper.
func wait_hands() -> void:
	_busy_hands = false
	var w := FoldSheet.width(sheet.n) * 0.5
	_hands[0].touch(_on_page(Vector3(-w - 0.2, 0.4, 0.9)), Vector3(-0.36, 0, 0.98), 8.0)
	_hands[1].home(8.0)


## While the player folds: the paper follows the finger.
func drag(p: float, d: float) -> void:
	sheet.set_fold(lerpf(sheet.p, p, 1.0 - exp(-d * lerpf(26.0, 10.0, sheet.n / 6.0))))
	var r := clampf(risk, 0.0, 1.0)
	sheet.shake = sheet.p * (0.12 + 0.9 * r)
	watch = 1.0
	look = _on_page(sheet.edge)


## Let go too early: it opens again.
func let_go() -> void:
	held = false
	watch = 0.0
	Audio.sfx("sheet", 0.4, 1.4)
	var from := sheet.p
	await during(0.18 + 0.2 * from, func(u: float) -> void: sheet.set_fold(from * (1.0 - Ui.ease_out(u))))
	sheet.shake = 0.0


## She does it for you: takes the edge and brings it over, slower and slower.
func bring_over(to := 0.72) -> void:
	_busy_hands = true
	watch = 1.0
	var h := _hands[1]
	h.touch(_on_page(sheet.edge + Vector3(0.4, 0, 0.6)), Vector3(-0.30, 0, -0.95), 22.0)
	await wait(0.13)
	Audio.sfx("sheet", 0.6, 1.0 - 0.05 * sheet.n)
	var from := sheet.p
	var r := clampf(risk, 0.0, 1.0)
	var last := [0]
	await during(0.40 + 0.085 * sheet.n, func(u: float) -> void:
		var e := u * u * (3.0 - 2.0 * u) if sheet.n < 3 else lerpf(u, u * u * (3.0 - 2.0 * u), 0.6)
		sheet.set_fold(lerpf(from, to, e))
		sheet.shake = sheet.p * (0.10 + 0.9 * r)
		look = _on_page(sheet.edge)
		h.touch(_on_page(sheet.edge + Vector3(0.3, 0.6, 0.7)), Vector3(-0.30, 0, lerpf(-0.95, 0.30, e)), 26.0)
		if sheet.n >= 2 and int(u * 4.0) > last[0]:
			last[0] = int(u * 4.0)
			Audio.sfx("strain", 0.35 + 0.09 * sheet.n, 1.25 - 0.09 * sheet.n + 0.05 * last[0], 0.0))


## The moment nobody breathes.
func hold_breath() -> void:
	var s := PRESS[mini(sheet.n, 6)]
	if s <= 0.0:
		return
	if sheet.n >= 2:
		Audio.sfx("strain", 0.55 + 0.07 * sheet.n, 1.0 - 0.05 * sheet.n, 0.0)
	var p := sheet.p
	_want_lean = 1.0
	await during(s, func(u: float) -> void:
		sheet.set_fold(p + 0.05 * u + 0.012 * sin(_t * 40.0))
		sheet.shake = 0.5 + 0.7 * u
		sheet.mat.set_shader_parameter("hot_col", _ball_c)
		sheet.mat.set_shader_parameter("hot", 0.30 * u * clampf(risk * 1.6, 0.0, 1.0))
		awe = lerpf(0.25, 1.0, u))


## Flat. The hands slam down, and it is twice as much.
func holds(amount: String, seven := false) -> void:
	var p := sheet.p
	_want_lean = 0.0
	await during(0.10 + 0.012 * sheet.n, func(u: float) -> void:
		sheet.set_fold(lerpf(p, 1.0, u * u))
		sheet.shake = 0.0)
	sheet.mat.set_shader_parameter("hot", 0.0)
	Audio.sfx("press", 0.9, 1.15 - 0.06 * sheet.n)
	Audio.sfx("fold", 0.7, 1.1 - 0.05 * sheet.n)
	_shake = 0.22 + 0.10 * sheet.n
	_easel_v += 0.7 + 0.35 * sheet.n
	var w := FoldSheet.width(sheet.n) * 0.25
	for h in _hands:
		h.touch(_on_page(Vector3(-w + 1.6 * h.side, 0.6, FoldSheet.THICK[sheet.n] * 2.0 + 0.4)), Vector3(-0.75, 0, -0.2 * h.side), 34.0)
	for i in 10 + 2 * sheet.n:
		var s := -1.0 if i % 2 else 1.0
		fx.put(Fx.PUFF, _on_page(Vector3(-w + s * (w + 1.0), fx.r(-4, 4), 0.6)), Vector3(s * fx.r(6, 15), fx.r(0, 5), fx.r(0, 4)), fx.r(0.7, 1.7), fx.r(0.3, 0.6), Color("efe6cf"), 0.1, -1.0, 4.0)
	awe = 0.7
	await wait(0.15)
	sheet.settle_fold()
	Audio.sfx("sheet", 0.4, 1.3)
	for h in _hands:
		h.go(_on_page(Vector3((FoldSheet.width(sheet.n) * 0.5 + 7.5) * h.side, 7.0, 5.0)), Vector3(-0.35, 0, -0.9 * h.side), 14.0)
	await wait(FoldSheet.TURN * 0.62)
	sheet.look.folds = sheet.n
	sheet.look.amount = amount
	sheet.look.stamp = 0.0
	if seven:
		_dream()
	await wait(0.24)
	var at := _before(Vector3(0, 0, FoldSheet.THICK[sheet.n]))
	var col := Color("ffe39a") if sheet.n < 7 else Color("ffd050")
	fx.burst(at, sheet.look.tone.lightened(0.25), 8 + 4 * sheet.n, 12.0 + 3.0 * sheet.n)
	for i in 4 + 3 * sheet.n:
		fx.put(Fx.STAR, at, fx.dir() * fx.r(6, 12 + 3 * sheet.n), fx.r(0.4, 1.0), fx.r(0.5, 1.0), col, 1.0, 9.0, 2.0, fx.r(-5, 5))
	if not seven:
		wait_hands()
	watch = 0.0


## Nobody folds seven.
func _dream() -> void:
	_party = 1.0
	Audio.sfx("jackpot", 1.0)
	awe = 1.0
	_gape = Vector2(0.7, 0.55)
	_shake = 1.0
	for h in _hands:
		h.go(Vector3(17.0 * h.side, 34.0, 15.0), Vector3(-0.1, 0, PI + 0.3 * h.side), 10.0)
	await during(2.6, func(u: float) -> void:
		awe = 1.0
		_party = maxf(_party, 1.0 - 0.5 * u)
		sheet.mat.set_shader_parameter("gold", minf(u * 4.0, 1.0))
		if randf() < 0.5:
			fx.confetti(Vector3(fx.r(-24, 24), 46.0, fx.r(8, 20)), 4, 9.0)
		if randf() < 0.35:
			fx.put(Fx.STAR, _on_page(Vector3(fx.r(-4, 4), fx.r(-3, 3), 5.0)), Vector3(fx.r(-12, 12), fx.r(8, 26), fx.r(2, 9)), fx.r(0.6, 1.6), fx.r(0.8, 1.5), Color("ffd050"), 1.0, 14.0, 1.0, fx.r(-4, 4)))
	_gape = Vector2.ZERO


## Two halves and a lot of crumbs.
func tears() -> void:
	_want_lean = 0.0
	sheet.mat.set_shader_parameter("hot", 0.0)
	sheet.shake = 0.0
	Audio.sfx("rip", 1.0, 1.1 - 0.05 * sheet.n)
	sheet.tear()
	_shake = 0.5
	_dip = 1.0
	awe = 1.0
	_gape = Vector2(0.42, 0.50)
	var at := _on_page(Vector3(0, 0, 1.5))
	fx.scraps(at, Vector3(0, 14, 7), 26 + 6 * sheet.n, [sheet.look.tone, Pal.PAPER, Color("f6e6c0")], 0.55)
	for h in _hands:
		h.go(Vector3(15.0 * h.side, 29.0, 16.0), Vector3(-0.1, 0, PI + 0.35 * h.side), 12.0)
	Audio.sfx("mad_gasp", 0.9)
	await wait(0.95)
	_gape = Vector2.ZERO
	sheet.visible = false
	for h in _hands:
		h.home(6.0)
	watch = 0.0


## It tears, and then it does not: a strip of violet tape.
func mends() -> void:
	sheet.mat.set_shader_parameter("hot", 0.0)
	sheet.shake = 0.0
	Audio.sfx("rip", 0.9)
	_shake = 0.4
	awe = 1.0
	_gape = Vector2(0.42, 0.45)
	var p := sheet.p
	sheet.tear()
	await wait(0.30)
	Audio.sfx("secret", 0.7)
	sheet.back = 2.4
	await wait(0.24)
	sheet.mend()
	_gape = Vector2.ZERO
	await during(0.26, func(u: float) -> void: sheet.set_fold(p * (1.0 - Ui.ease_io(u))))
	_tape.visible = true
	var len_ := FoldSheet.height(sheet.n) + 1.6
	_tape.pixel_size = len_ / maxf(_tape.texture.get_width(), 1.0) if _tape.texture else 0.01
	_tape.position = PAGE + Vector3(0, 0, FoldSheet.THICK[sheet.n] + 0.06)
	Audio.sfx("peel", 0.8)
	await during(0.16, func(u: float) -> void:
		_tape.rotation.z = PI * 0.5 + 0.09
		_tape.scale = Vector3(Ui.ease_out(u), 1.0, 1.0))
	Audio.sfx("press", 0.5, 1.4)
	fx.burst(_before(Vector3.ZERO), Color("b48cff"), 14, 14.0)
	wait_hands()
	watch = 0.0


func untape() -> void:
	_tape.visible = false


## What it was worth. The paper jumps, opens, and is gone.
func cash_in() -> void:
	var at := sheet.position
	var col := sheet.look.tone.lightened(0.2)
	Audio.sfx("fortune", 0.9)
	await during(0.30, func(u: float) -> void:
		sheet.position = at + Vector3(0, 2.0 * u, 7.0 * Ui.ease_out(u))
		sheet.rotation.z = -0.35 * u
		sheet.scale = Vector3.ONE * (1.0 + 0.25 * sin(PI * u)))
	var here := easel.transform * sheet.position
	fx.burst(here, col, 26, 26.0)
	fx.scraps(here, Vector3(0, 12, 6), 20, [sheet.look.tone, Pal.PAPER, Color("fff3d6")], 0.5)
	sheet.visible = false
	_tape.visible = false
	sheet.position = PAGE
	sheet.rotation = Vector3.ZERO
	sheet.scale = Vector3.ONE


## Cranes out of paper: they fly to the counter, one by one. to: where that is, in her space.
func hatch(count: int, to: Vector3, home: Callable) -> void:
	var show := mini(count, 14)
	var from := _on_page(Vector3(0, 0, 5.0))
	for i in show:
		var b := birds.add(from, i * 3 + 2)
		b.size = 0.001
		var share := (i + 1) * count / show - i * count / show
		b.data = {"job": "prize", "t": -0.075 * i, "from": from, "to": to, "mid": Vector3(randf_range(-16, 4), randf_range(10, 22), randf_range(2, 10)), "home": home.bind(share)}
	await wait(0.95 + 0.075 * show)


## Something hidden has a light over it now.
func reveal_secret() -> void:
	risk = -1.0
	_party = 0.35
	for i in 40:
		fx.put(Fx.STAR if i % 3 else Fx.CURL, Vector3(14.6 + fx.r(-1.5, 1.5), 19.0, 13.0), Vector3(fx.r(-2.5, 2.5), fx.r(14, 40), fx.r(-1, 2)), fx.r(0.4, 1.1), fx.r(0.6, 1.2), Color("b48cff") if i % 2 else Color("e9dcff"), 1.0, -6.0, 0.6, fx.r(-3, 3), PI * 0.5, 0.2, 0.02 * i)
	Audio.sfx("secret", 0.9)
	await wait(0.9)


## Everything back in its place.
func clear() -> void:
	want_close = 0.0
	_easel_to = FLAT
	_head_to = LOW
	_gape = Vector2.ZERO
	_square.visible = false
	sheet.visible = false
	_tape.visible = false
	risk = -1.0
	watch = 0.0
	_busy_hands = false
	for h in _hands:
		h.home(6.0)


## The curtain falls.
func leave() -> void:
	cancel()
	clear()
	curtain = 0.0
	perch(0)
	Audio.sfx("sheet", 0.5, 0.75)
	_head_to = Vector3(0, 14.6, 0)
	_open = 0.0
	for h in _hands:
		h.grow = 0.0
		h.go(Vector3(9.0 * h.side, 10.0, -3.0), h.rest_r, 6.0)
	await during(0.8, func(u: float) -> void: power = 1.0 - u)
	power = 0.0
