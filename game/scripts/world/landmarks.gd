class_name Landmarks
extends Node3D
## The big pieces and the residents: things there is only one of. Each is a small actor with a place on the street;
## it wakes up when the camera comes near and goes back in its box when it has passed.


class Actor:
	var kind := ""
	var x := 0.0
	var reach := 120.0                   ## metres either side of the view where it exists
	var node: Node3D
	var data: Dictionary
	var make: Callable
	var play: Callable


var stage: Stage
var gen: LevelGen
var session: FlightSession
var fx: Fx
var kit: SetKit
var actors: Array[Actor] = []
var airs: Array[Node3D] = []             ## updrafts and the like
var _signs: Array[Label3D] = []
var _best: Node3D


func setup(s: Stage, g: LevelGen, f: Fx) -> void:
	stage = s
	gen = g
	fx = f
	kit = SetKit.get_set(String(s.look.set) + "_x")
	var i := 0
	for sp: Dictionary in gen.specials:
		_special(sp, i)
		i += 1
	for d: Dictionary in s.look.get("marks", []):
		_add(d.kind, float(d.x), float(d.get("reach", 150.0)), d)
	if gen.length < 1e6:
		_add("gate", gen.length, 220.0, {})
	for z in gen.zones:
		_add("air", z.x, z.w * 2.0 + 60.0, {"zone": z})
	for a in actors:
		if a.data.has("clear"):
			var c: Array = a.data.clear
			stage.city.keep_clear(a.x + float(c[0]), a.x + float(c[1]))
	for n in 14:
		var l := Label3D.new()
		l.font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
		l.font_size = 120
		l.pixel_size = 0.0125
		l.modulate = Color(0.13, 0.09, 0.06, 0.86)
		l.outline_size = 0
		l.position.z = 3.06
		l.render_priority = 12
		l.visible = false
		add_child(l)
		_signs.append(l)


func _add(kind: String, x: float, reach: float, data: Dictionary) -> void:
	var a := Actor.new()
	a.kind = kind
	a.x = x
	a.reach = reach
	a.data = data
	a.make = Callable(self, "_make_" + kind)
	a.play = Callable(self, "_play_" + kind)
	if not has_method("_make_" + kind):
		return
	actors.append(a)


func _special(sp: Dictionary, _i: int) -> void:
	_add(String(sp.kind), float(sp.x), 130.0, sp)


## A special by kind, as the flight session knows it right now.
func _now(a: Actor) -> Dictionary:
	for sp in gen.specials:
		if sp.kind == StringName(a.kind) and absf(float(sp.x) - a.x) < 0.5:
			return sp
	return a.data


func show_view(cx: float, hw: float, dt: float) -> void:
	for a in actors:
		var near := absf(a.x - cx) < hw + a.reach
		if near and a.node == null:
			a.node = a.make.call(a)
			if a.node == null:
				continue
			add_child(a.node)
		elif not near and a.node:
			a.node.queue_free()
			a.node = null
		if a.node:
			a.play.call(a, dt)
	_show_signs(cx, hw)
	_show_best(cx, hw)


## Distances stencilled on the front of the street.
func _show_signs(cx: float, hw: float) -> void:
	var step := 25.0 if hw < 60.0 else 50.0
	var first := ceili((cx - hw) / step) * step
	for i in _signs.size():
		var l := _signs[i]
		var x := first + i * step
		if x > cx + hw or x < 0.0 or x > gen.length or stage.terrain.water:
			l.visible = false
			continue
		l.visible = true
		l.text = "%d" % int(x)
		var big := fmod(x, 100.0) < 0.5
		l.font_size = 150 if big else 84
		l.position.x = x
		l.position.y = gen.ground(x) - (1.02 if big else 1.0)
		l.rotation.z = atan(gen.terrain.slope(x))


## A pennant where your best throw would come down from here.
func _show_best(_cx: float, _hw: float) -> void:
	if session == null or Game.d.best < 20.0:
		if _best:
			_best.visible = false
		return
	var x := session.x0 + float(Game.d.best)
	if _best == null:
		_best = Pennant.new()
		add_child(_best)
	_best.visible = x < gen.length - 8.0
	_best.position = Vector3(x, gen.ground(x), -1.6)
	(_best as Pennant).show_best(float(Game.d.best), session.world_x() > x and session.active())


func react(e: Dictionary) -> void:
	for a in actors:
		if a.node and a.node.has_meta("react"):
			(a.node.get_meta("react") as Callable).call(e, a)


# --- shared ------------------------------------------------------------------------------------------------------------------

func _g(x: float) -> float:
	return gen.ground(x)


func _swing(t: float, a: float, s: float) -> float:
	return sin(t * s) * a


func _box(id: String, dropping := false) -> Node3D:
	return kit.piece(id, dropping) if kit.has(id) else null


# --- World 1 -------------------------------------------------------------------------------------------------------------------

func _make_home(a: Actor) -> Node3D:
	var n := _box("bh_home", true)
	if n == null:
		return null
	n.position = Vector3(-15.5, -0.05, -19.4)
	a.data["clear"] = [-46.0, 4.0]
	return n


func _play_home(_a: Actor, _dt: float) -> void:
	pass


## The traffic robot. Something lives under its hat.
func _make_scarecrow(a: Actor) -> Node3D:
	var n := _box("bz_robot", false)
	if n == null:
		return null
	var hat := _box("bz_hat")
	hat.name = "Hat"
	hat.position = Vector3(0, 3.66, -0.45)
	n.add_child(hat)
	var arm := _box("bz_arm")
	arm.name = "Arm"
	arm.position = Vector3(0.85, 1.85, 0.2)
	n.add_child(arm)
	n.position = Vector3(a.x, _g(a.x), -1.0)
	n.set_meta("react", func(e: Dictionary, act: Actor) -> void:
		if e.kind == &"special" and e.what == &"scarecrow":
			act.data["t0"] = Stage.now
			if Game.find_charm("clover"):
				fx.burst(Vector3(act.x, _g(act.x) + 4.6, 0.3), Color("6fd84a"), 18, 12.0))
	return n


func _play_scarecrow(a: Actor, _dt: float) -> void:
	var t := Stage.now
	var hat := a.node.get_node("Hat") as Node3D
	var arm := a.node.get_node("Arm") as Node3D
	arm.rotation.z = 0.55 + 0.45 * sin(t * 5.0)
	a.node.rotation.z = 0.02 * sin(t * 2.0)
	if a.data.has("t0"):
		var u: float = t - float(a.data.t0)
		var f := Vector3(0.6 * u, 9.0 * u - 6.0 * u * u, 0.4)
		if u < 1.6:
			hat.position = Vector3(0, 3.66, -0.45) + f
			hat.rotation.z = -u * 7.0
		else:
			hat.position = Vector3(1.4, 0.05, 0.6)
			hat.rotation.z = PI * 0.94


## Two paper plates, one resident, a beam.
func _make_ufo(a: Actor) -> Node3D:
	var n := _box("bz_ufo")
	if n == null:
		return null
	var beam := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(9.0, 16.0)
	q.center_offset = Vector3(0, -8.6, 0)
	beam.mesh = q
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/beam.gdshader")
	m.render_priority = 34
	beam.material_override = m
	beam.name = "Beam"
	n.add_child(beam)
	n.position = Vector3(a.x, a.data.y + 0.8, -0.8)
	n.set_meta("react", func(e: Dictionary, act: Actor) -> void:
		if e.kind == &"special" and e.what == &"ufo":
			Game.award("ufo")
			act.data["t0"] = Stage.now
			_now(act)["gone"] = false)
	return n


func _play_ufo(a: Actor, _dt: float) -> void:
	var t := Stage.now
	var y: float = a.data.y + 0.8 + 0.35 * sin(t * 1.6)
	var x := a.x + 0.6 * sin(t * 0.8)
	if a.data.has("t0"):
		var u: float = maxf(t - float(a.data.t0) - 2.2, 0.0)
		y += u * u * 14.0
		x += u * u * 9.0
	a.node.position = Vector3(x, y, -0.8)
	a.node.rotation.z = 0.10 * sin(t * 1.1)


## Sixty metres of cardboard, very careful with parcels.
func _make_stacker(a: Actor) -> Node3D:
	var n := _box("bs_body", true)
	if n == null:
		return null
	n.position = Vector3(a.x, -0.05, float(a.data.get("z", -27.0)))
	var head := _box("bs_head", true)
	head.name = "Head"
	head.position = Vector3(0, 37.0, 0.2)
	n.add_child(head)
	for side in 2:
		var arm := _box("bs_arm", true)
		arm.name = "Arm%d" % side
		n.add_child(arm)
		var fore := _box("bs_fore", true)
		fore.name = "Fore%d" % side
		n.add_child(fore)
	var load_ := _box("bs_load", true)
	load_.name = "Load"
	n.add_child(load_)
	return n


func _play_stacker(a: Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	var dx := clampf((p.x - a.x) / 60.0, -1.0, 1.0)
	var dy := clampf((p.y - 44.0) / 60.0, -1.0, 1.0)
	var head := n.get_node("Head") as Node3D
	head.rotation = Vector3(-dy * 0.16, dx * 0.42, -dx * 0.05 + 0.03 * sin(t * 1.3))
	head.position.y = 37.0 + 0.35 * sin(t * 1.1)
	# right arm: lifts a parcel from here to there, forever
	var u := fposmod(t * 0.085, 1.0)
	var k := smoothstep(0.08, 0.42, u) - smoothstep(0.58, 0.92, u)
	var hand := Vector2(lerpf(38.0, 22.0, k), lerpf(26.0, 47.0, sin(k * PI) * 0.35 + k * 0.65))
	_arm(n, 0, Vector2(15.6, 28.6), hand, 1.0)
	var load_ := n.get_node("Load") as Node3D
	var tip: Vector2 = n.get_meta("tip0", hand)
	load_.position = Vector3(tip.x, tip.y, 2.4)
	load_.rotation.z = 0.10 * sin(t * 1.6) + 0.05 * sin(t * 2.7)
	# left arm: waves when the letter comes by
	var near := clampf(1.0 - absf(p.x - a.x + 10.0) / 70.0, 0.0, 1.0)
	var wave := Vector2(-36.0 + 3.0 * sin(t * 1.0), 18.0 + 2.0 * sin(t * 0.8)).lerp(Vector2(-33.0 + 5.0 * sin(t * 5.2), 55.0 + 2.0 * cos(t * 5.2)), smoothstep(0.1, 0.6, near))
	_arm(n, 1, Vector2(-15.6, 28.6), wave, -1.0)


## Two bones reaching for a point.
func _arm(n: Node3D, i: int, shoulder: Vector2, hand: Vector2, bend: float) -> void:
	const A := 19.0
	const B := 20.0
	var d := hand - shoulder
	var l := clampf(d.length(), 4.0, A + B - 0.4)
	var a0 := d.angle() + bend * acos(clampf((A * A + l * l - B * B) / (2.0 * A * l), -1.0, 1.0))
	var elbow := shoulder + Vector2(cos(a0), sin(a0)) * A
	var a1 := (shoulder + d.normalized() * l - elbow).angle()
	var arm := n.get_node("Arm%d" % i) as Node3D
	var fore := n.get_node("Fore%d" % i) as Node3D
	arm.position = Vector3(shoulder.x, shoulder.y, 1.2)
	arm.rotation.z = a0
	fore.position = Vector3(elbow.x, elbow.y, 2.2)
	fore.rotation.z = a1
	n.set_meta("tip%d" % i, elbow + Vector2(cos(a1), sin(a1)) * 23.5)


## A tower crane made of rulers.
func _make_crane(a: Actor) -> Node3D:
	var n := _box("bv_crane", true)
	if n == null:
		return null
	n.position = Vector3(a.x, -0.05, float(a.data.get("z", -21.0)))
	var hook := _box("bv_hook", true)
	hook.name = "Hook"
	n.add_child(hook)
	return n


func _play_crane(a: Actor, _dt: float) -> void:
	var t := Stage.now + a.x
	var hook := a.node.get_node("Hook") as Node3D
	hook.position = Vector3(lerpf(12.0, 50.0, 0.5 + 0.5 * sin(t * 0.16)), 70.0, -0.6)
	hook.rotation.z = 0.10 * cos(t * 0.16) + 0.03 * sin(t * 0.9)


## Boxes on their way to somewhere.
func _make_belt(a: Actor) -> Node3D:
	if not kit.has("bv_belt"):
		return null
	var n := Node3D.new()
	var runs: int = a.data.get("n", 3)
	for i in runs:
		var b := _box("bv_belt", true)
		b.position.x = 12.0 + i * 24.0
		n.add_child(b)
	for i in runs * 2 + 1:
		var c := _box("bv_crate_a" if i % 2 else "bv_crate_b")
		c.name = "Crate%d" % i
		n.add_child(c)
	n.position = Vector3(a.x, float(a.data.get("y", 24.0)), float(a.data.get("z", -20.0)))
	return n


func _play_belt(a: Actor, _dt: float) -> void:
	var runs: int = a.data.get("n", 3)
	var L := runs * 24.0 + 30.0
	var on := smoothstep(0.0, 1.0, (stage.front - a.x - runs * 24.0) / 20.0)
	for i in runs * 2 + 1:
		var c := a.node.get_node("Crate%d" % i) as Node3D
		var x := fposmod(Stage.now * 3.2 + i * L / (runs * 2 + 1), L)
		var y := 1.6
		var over := x - runs * 24.0
		if over > 0.0:
			y -= over * over * 0.16
		c.position = Vector3(x, y, -1.4)
		c.rotation.z = -clampf(over, 0.0, 12.0) * 0.18
		c.scale = Vector3.ONE * maxf(on * smoothstep(0.0, 2.0, x), 0.0001)


## The way out of town: a parcel as big as a cathedral.
func _make_gate(a: Actor) -> Node3D:
	if not kit.has("bg_gate"):
		return null
	var n := _box("bg_gate", true)
	n.add_child(_box("bg_front", true))
	n.position = Vector3(a.x - 4.0, -0.05, 0.0)
	a.data["clear"] = [-30.0, 90.0]
	return n


func _play_gate(_a: Actor, _dt: float) -> void:
	pass


# --- wind that belongs to a place ------------------------------------------------------------------------------------------------

func _make_air(a: Actor) -> Node3D:
	var z: LevelGen.Zone = a.data.zone
	var n := AirColumn.new()
	n.setup(z, gen)
	return n


func _play_air(a: Actor, dt: float) -> void:
	(a.node as AirColumn).move(session.clock if session else Stage.now, dt)
