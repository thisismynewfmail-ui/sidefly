class_name Loft
extends Node3D
## Behind the scenes. 176 m up the sky turns out to be a cloth, pegged to a wooden beam. Behind it lies the dark of a
## theatre: spare moons, rolled-up skies, what the weather is made with, and the Stagehand, a glove with a headset,
## who throws letters back into the picture. Only the best flights come this far, so it is put up when one climbs.

const W := 44.0                          ## one length of the beam
const BASE := 183.0                      ## its lower edge
const HEM := 175.4                       ## where the sky ends
const BEAM_Z := -12.0
const FLOOR := 189.3                     ## the top of the beam
const WALL_Z := -28.0
const DARK_FROM := 180.2
const HANG_Z := -5.5
const PIVOT := 13.0                      ## everything swings from this far above its hook
const MIDDLE := {&"lamp": Vector2(0.0, 7.0), &"stars": Vector2(0.0, 8.3), &"fan": Vector2(0.0, 8.4), &"can": Vector2(0.9, 7.4)}
const DROPS := 220
const WRIST := 9.5                       ## from the wrist down to what the fingers hold

class Thing:
	var k := 0
	var what: StringName
	var pivot: Node3D
	var body: Node3D
	var parts := {}
	var a := 0.0                         ## swing
	var v := 0.0
	var t := -1.0                        ## seconds since it was bumped into
	var turn := 0.0
	var spin := 5.0
	var flap := 0.0
	var fv := 0.0


var kit: SetKit
var stage: Stage
var fx: Fx
var session: FlightSession
var _tiles := {}
var _things := {}
var _hand := Node3D.new()
var _palm: Node3D
var _fist: Node3D
var _arm: Array[Node3D] = []
var _from := Vector3.ZERO                ## where he let go
var _squash := 0.0
var _string: Node3D
var _dark := MeshInstance3D.new()
var _out := -1.0                         ## seconds since the light went out
var _rain := 0.0
var _drops: MultiMesh                    ## paper rain
var _d: PackedFloat32Array = []          ## x, y, z, vx, vy, size, turn for each
var _n := 0
var _said := false


## Is the scenery here? It travels in a parcel of its own.
static func ready_() -> bool:
	return Parcels.here("loft")


func setup(s: Stage, f: Fx) -> void:
	stage = s
	fx = f
	kit = SetKit.get_set("loft")
	add_child(_hand)
	_palm = kit.piece("lf_palm")
	_fist = kit.piece("lf_hand")
	_hand.add_child(_palm)
	_hand.add_child(_fist)
	for i in 7:
		var n := kit.piece("lf_arm")
		n.position.y = 1.0 + 5.9 * i
		n.scale = Vector3.ONE * 1.0
		_hand.add_child(n)
		_arm.append(n)
	_hand.visible = false
	_string = kit.piece("lf_rope")
	add_child(_string)
	_drops = MultiMesh.new()
	_drops.transform_format = MultiMesh.TRANSFORM_3D
	_drops.use_colors = true
	_drops.use_custom_data = true
	_drops.mesh = kit.meshes["lf_drop"]
	_drops.instance_count = DROPS
	_drops.visible_instance_count = 0
	_drops.custom_aabb = AABB(Vector3(-1e5, -1e4, -1e4), Vector3(2e5, 2e4, 2e4))
	for i in DROPS:
		_drops.set_instance_color(i, Color.WHITE)
		_drops.set_instance_custom_data(i, Color(0, 0, 0, 0))
	_d.resize(DROPS * 7)
	var dn := MultiMeshInstance3D.new()
	dn.multimesh = _drops
	dn.material_override = kit.own({"tint": Color(0.66, 0.88, 1.0, 0.34)})[0]
	dn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dn)
	# between the beam and the hem one looks into the dark, not into the sky
	var q := QuadMesh.new()
	q.size = Vector2(900.0, FLOOR + 1.0 - DARK_FROM)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("120d1c")
	_dark.mesh = q
	_dark.material_override = m
	_dark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_dark)


## Everything back to its place.
func leave() -> void:
	stage.out = 0.0
	stage.hem = 1e9


func react(e: Dictionary) -> void:
	match e.kind:
		&"loft":
			var th: Thing = _things.get(int(e.k))
			if th:
				_bump(th, e)
		&"hand":
			_said = true
			Audio.sfx("grumble")
		&"grip":
			_squash = 1.0
			fx.scraps(Vector3(e.x, e.y, 0.6), Vector3(0, 2, 0), 8, [Pal.PAPER, Color("dfe7f5")], 0.16)
			stage.shake(0.35)
			Audio.sfx("grab")
			Audio.sfx("heave")
		&"flick":
			_from = _hand.position
			_squash = 0.6
			var p := Vector3(e.x, e.y, 0.4)
			for i in 12:
				fx.put(Fx.STREAK, p + Vector3(fx.r(-3, 1), fx.r(-1.6, 1.6), 0), Vector3(float(e.speed) * fx.r(0.5, 1.1) * session.dir, 0, 0), 0.14, 0.4, Color("fff0d0"), 0.7, 0.0, 1.0, 0.0, 0.13)
			fx.burst(p, Pal.GOLD, 14, 14.0)
			stage.shake(0.7)
			Audio.sfx("throw", 0.8, 0.9)


func _bump(th: Thing, e: Dictionary) -> void:
	th.t = 0.0
	th.v += 1.5 * session.dir
	var p := Vector3(e.x, e.y, 0.3)
	stage.shake(0.5)
	match th.what:
		&"lamp":
			_out = 0.0
			fx.burst(p, Color("ffd98a"), 24, 20.0)
			for i in 12:
				fx.put(Fx.SPARK, p, fx.dir() * fx.r(6, 18), fx.r(0.15, 0.35), fx.r(0.4, 0.9), Color("ffe6b0"), 1.0, 16.0, 0.6)
			Audio.sfx("lightsout")
			Audio.duck(0.6)
		&"stars":
			var at := th.body.global_position + Vector3(0, -10.8, 0.6)
			for i in 46:
				var q := float(i) / 46.0
				fx.put(Fx.STAR, at + Vector3(fx.r(-3.6, 3.6), fx.r(-0.6, 0.8), fx.r(-1.5, 2.6)), Vector3(fx.r(-5, 5) + session.m.vx * session.dir * 0.45, fx.r(-6, 3), 0), fx.r(0.5, 1.25), fx.r(1.6, 3.0),
					[Color("ffe08a"), Color("fff3cf"), Color("ffc85a")][i % 3], 0.75, 11.0, 0.35, fx.r(-5, 5), 0.0, 0.0, q * 0.55)
			Audio.sfx("spill")
		&"fan":
			th.spin = 62.0
			fx.curls(p, Vector3(16.0 * session.dir, 1, 0), 9, 1.5)
			for i in 14:
				fx.put(Fx.STREAK, p + Vector3(fx.r(-6, 2), fx.r(-3.5, 3.5), fx.r(-1, 1)), Vector3(fx.r(24, 46) * session.dir, 0, 0), 0.11, 0.5, Color("d6fff4"), 0.6, 0.0, 0.6, 0.0, 0.14)
			Audio.sfx("gust")
			Audio.sfx("pinwheel", 0.6)
		&"can":
			_rain = 5.5
			fx.splat(th.body.global_position + Vector3(6.0, -4.0, 1.0), Color("66b4ff"), 10)
			Audio.sfx("skip")
			Audio.sfx("patter")


## cx, hw: middle and half width of the picture in the play plane.
func show_view(cx: float, hw: float, dt: float) -> void:
	stage.hem = HEM
	_build(cx, hw)
	for k: int in _things:
		_play_thing(_things[k], dt)
	_lights(dt)
	_drizzle(dt)
	_play_hand(dt)
	_dark.position = Vector3(cx, (FLOOR + 1.0 + DARK_FROM) * 0.5, WALL_Z + 0.5)
	# the string the Moon hangs on, down behind the beam
	var d := stage.cam.position.z - BEAM_Z + 7.0
	var at := stage.cam.global_transform * Vector3(stage.moon_top.x * d * Stage.HALF * stage.aspect, stage.moon_top.y * d * Stage.HALF, -d)
	_string.position = Vector3(at.x, at.y, at.z)


func _build(cx: float, hw: float) -> void:
	var wide := hw * 1.32 + 6.0
	var a := floori((cx - wide) / W)
	var b := floori((cx + wide) / W)
	for i: int in _tiles.keys():
		if i < a or i > b:
			(_tiles[i] as Node3D).queue_free()
			_tiles.erase(i)
	for i in range(a, b + 1):
		if not _tiles.has(i):
			_tiles[i] = _tile(i)
	a = roundi((cx - wide) / FlightSession.LOFT_STEP - 0.5)
	b = roundi((cx + wide) / FlightSession.LOFT_STEP - 0.5)
	for k: int in _things.keys():
		if k < a - 1 or k > b + 1:
			(_things[k] as Thing).pivot.queue_free()
			_things.erase(k)
	for k in range(a, b + 1):
		if not _things.has(k):
			_things[k] = _thing(k)


## What stands and hangs behind the k-th length of the beam. Six pictures in turn.
const SIGHTS := [
	[["lf_wall_a", 0, 0, 0], ["lf_bag", -2.5, 214.0, -21.0]],
	[["lf_wall_c", 0, 0, 0], ["lf_spare", -7.0, 214.5, -20.0], ["lf_cloud_a", 13.5, 211.0, -18.0]],
	[["lf_wall_c", 0, 0, 0], ["lf_rolls", 0.5, 189.0, -21.0]],
	[["lf_wall_b", 0, 0, 0]],
	[["lf_wall_c", 0, 0, 0], ["lf_shelf", -4.0, 193.2, -26.6], ["lf_cloud_b", 15.0, 213.0, -18.0]],
	[["lf_wall_c", 0, 0, 0], ["lf_board", 0, 208.6, -24.0], ["lf_bag", 17.5, 211.5, -21.0]],
]

func _tile(i: int) -> Node3D:
	var n := Node3D.new()
	n.position.x = (i + 0.5) * W
	add_child(n)
	var beam := kit.piece("lf_beam_a" if posmod(i, 2) == 0 else "lf_beam_b")
	beam.position = Vector3(0, BASE, BEAM_Z)
	n.add_child(beam)
	for q: Array in SIGHTS[posmod(i + stage.world * 2, SIGHTS.size())]:
		var p := kit.piece(q[0])
		p.position = Vector3(q[1], q[2], q[3]) if q[2] > 0 else Vector3(0, FLOOR, WALL_Z)
		p.set_meta("sway", String(q[0]) in ["lf_bag", "lf_spare", "lf_cloud_a", "lf_cloud_b"])
		n.add_child(p)
		if p.get_meta("sway"):
			var r := kit.piece("lf_rope")
			p.add_child(r)
	return n


func _thing(k: int) -> Thing:
	var d := FlightSession.loft_thing(stage.world, k)
	var th := Thing.new()
	th.k = k
	th.what = d.what
	var m: Vector2 = MIDDLE[d.what]
	th.pivot = Node3D.new()
	th.pivot.position = Vector3(float(d.x) - m.x, float(d.y) + m.y + PIVOT, HANG_Z)
	add_child(th.pivot)
	th.body = Node3D.new()
	th.body.position.y = -PIVOT
	th.pivot.add_child(th.body)
	var rope := kit.piece("lf_rope")
	rope.position.y = 0.3
	th.body.add_child(rope)
	match th.what:
		&"lamp":
			th.body.add_child(kit.piece("lf_lamp"))
			th.parts.shine = kit.piece("lf_shine")
			th.body.add_child(th.parts.shine)
		&"stars":
			th.body.add_child(kit.piece("lf_box"))
			for s: float in [-1.0, 1.0]:
				var f := kit.piece("lf_lid")
				f.position = Vector3(4.4 * s, -11.4, 0.0)
				f.scale.x = -s
				th.body.add_child(f)
				th.parts["lid%d" % int(s)] = f
		&"fan":
			th.body.add_child(kit.piece("lf_fan"))
			th.parts.blades = kit.piece("lf_blades")
			(th.parts.blades as Node3D).position = Vector3(0, -8.4, 0.6)
			th.body.add_child(th.parts.blades)
		&"can":
			th.parts.can = kit.piece("lf_can")
			th.body.add_child(th.parts.can)
	return th


func _play_thing(th: Thing, dt: float) -> void:
	var n := maxi(1, ceili(dt / 0.01))
	var h := dt / n
	for i in n:
		th.v += (-th.a * 5.2 - th.v * 0.55) * h
		th.a += th.v * h
	th.pivot.rotation.z = th.a * 0.42 + 0.016 * sin(Stage.now * 0.9 + th.k * 1.7)
	if th.t >= 0.0:
		th.t += dt
	match th.what:
		&"lamp":
			(th.parts.shine as Node3D).visible = stage.out < 0.5
		&"stars":
			var want := 1.75 if th.t >= 0.0 else 0.0
			for i in n:
				th.fv += ((want - th.flap) * 60.0 - th.fv * 4.6) * h
				th.flap += th.fv * h
			(th.parts["lid-1"] as Node3D).rotation.z = -th.flap
			(th.parts["lid1"] as Node3D).rotation.z = th.flap
		&"fan":
			th.spin = lerpf(th.spin, 5.0, 1.0 - exp(-dt * 0.8))
			th.turn += th.spin * dt
			(th.parts.blades as Node3D).rotation.z = -th.turn
		&"can":
			var u := 0.0 if th.t < 0.0 else smoothstep(0.0, 0.35, th.t) * (1.0 - smoothstep(5.2, 6.0, th.t))
			(th.parts.can as Node3D).rotation.z = -0.62 * u + 0.05 * u * sin(Stage.now * 7.0)
			if u > 0.5 and fx.r(0, 1) < dt * 34.0:                   # out of the rose
				var q := (th.parts.can as Node3D).global_transform * Vector3(7.6, -2.8, 0.4)
				_drop(q + fx.dir() * 0.7, Vector2(fx.r(2, 7), fx.r(-7, -3)), fx.r(0.45, 0.75))


## The lamp: out at once, a while of nothing but neon, two false starts, on.
func _lights(dt: float) -> void:
	if _out < 0.0:
		return
	var was := _out
	_out += dt
	if was < 2.35 and _out >= 2.35:
		Audio.sfx("lightson")
	var o := 1.0
	for q: Array in [[0.05, 0.11, 0.25], [2.36, 2.42, 0.35], [2.57, 2.63, 0.15]]:
		if _out > q[0] and _out < q[1]:
			o = q[2]
	if _out > 2.70:
		o = 1.0 - smoothstep(2.70, 3.05, _out)
	stage.out = o
	if _out > 3.1:
		_out = -1.0
		stage.out = 0.0


## Paper rain, all over the picture, as long as the can is tilted.
func _drizzle(dt: float) -> void:
	if _rain <= 0.0 and _n == 0:
		return
	if _rain > 0.0:
		_rain -= dt
		var k := minf(minf(5.5 - _rain, 0.6) / 0.6, clampf(_rain / 0.8, 0.0, 1.0))
		var n := 130.0 * dt * k
		for i in int(n) + (1 if fx.r(0, 1) < n - int(n) else 0):
			_drop(Vector3(stage.view.x + fx.r(-1.0, 1.5) * stage.half_width_at(0.0), HEM + fx.r(1.0, 4.0), fx.r(-10.0, 3.0)), Vector2(fx.r(-3, -1), -fx.r(18, 25)), fx.r(0.65, 1.25))
	var low := stage.view.y - stage.view.z * Stage.HALF - 6.0
	var i := 0
	while i < _n:
		var o := i * 7
		_d[o + 4] = maxf(_d[o + 4] - 30.0 * dt, -34.0)
		_d[o] += _d[o + 3] * dt
		_d[o + 1] += _d[o + 4] * dt
		_d[o + 6] += dt * 5.0
		if _d[o + 1] < low:                              # the last one takes its place
			_n -= 1
			for j in 7:
				_d[o + j] = _d[_n * 7 + j]
			continue
		var s := _d[o + 5]
		var b := Basis(Vector3.BACK, 0.06 * _d[o + 3] / 3.0) * Basis(Vector3.UP, sin(_d[o + 6]) * 1.1)
		_drops.set_instance_transform(i, Transform3D(b.scaled(Vector3(s, s, s)), Vector3(_d[o], _d[o + 1], _d[o + 2])))
		i += 1
	_drops.visible_instance_count = _n


func _drop(at: Vector3, v: Vector2, size: float) -> void:
	if _n >= DROPS:
		return
	var o := _n * 7
	for j in 7:
		_d[o + j] = [at.x, at.y, at.z, v.x, v.y, size, fx.r(0, TAU)][j]
	_n += 1


func _play_hand(dt: float) -> void:
	var h := session.hand if session else -1.0
	if h < 0.0 or h > 60.0:
		_hand.visible = false
		return
	var d := session.dir
	# he holds it by the tail, so that the nose looks out of his fingers
	var th := session.view_theta()
	var p := Vector3(session.view_x() - cos(th) * 3.1 * d, session.view_y() - sin(th) * 3.1, -0.3)
	var u := h - FlightSession.REACH
	var held := u >= 0.0 and u < FlightSession.GRIP
	_squash = move_toward(_squash, 0.0, dt * 5.0)
	if u < 0.0:                                          # down it comes, open
		var e := 1.0 - pow(1.0 - clampf(h / FlightSession.REACH, 0.0, 1.0), 2.4)
		_hand.rotation.z = lerpf(0.55, 0.0, e) * d
		_hand.position = p + Vector3(sin(_hand.rotation.z) * -WRIST, cos(_hand.rotation.z) * WRIST + 36.0 * (1.0 - e), 0.0)
	elif held:                                           # he leans back, then the whole arm goes with it
		var back := smoothstep(0.10, 0.62, u) * (1.0 - smoothstep(0.68, 0.88, u))
		var fling := smoothstep(0.70, 0.90, u)
		_hand.rotation.z = (-0.34 * back + 0.42 * fling) * d
		_hand.position = p + Vector3(sin(_hand.rotation.z) * -WRIST, cos(_hand.rotation.z) * WRIST, 0.0)
	else:                                                # follow-through, a wave, and up into the dark
		var w := u - FlightSession.GRIP
		var on := 1.0 - exp(-w * 7.0)
		_hand.position = _from + Vector3(d * 7.0 * on, 2.4 * on + maxf(w - 1.5, 0.0) ** 2 * 46.0, 0.0)
		_hand.rotation.z = lerpf(0.42 + 0.35 * (1.0 - exp(-w * 16.0)), 0.0, smoothstep(0.25, 0.7, w)) * d + 0.24 * sin(w * 13.0) * smoothstep(0.4, 0.7, w) * (1.0 - smoothstep(1.3, 1.6, w))
		if w > 3.0:
			_hand.visible = false
			return
	_hand.visible = true
	_fist.visible = held
	_palm.visible = not held
	var s := 1.0 + 0.16 * _squash * sin(_squash * PI)
	_fist.scale = Vector3(s, 2.0 - s, 1.0)
	_palm.scale = _fist.scale
