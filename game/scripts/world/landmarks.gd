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
var cast: District                       ## the district's own script knows how its residents behave
var actors: Array[Actor] = []
var airs: Array[Node3D] = []             ## updrafts and the like
var _signs: Array[Label3D] = []
var _best: Node3D


func setup(s: Stage, g: LevelGen, f: Fx) -> void:
	stage = s
	gen = g
	fx = f
	cast = Looks.district(s.look.set).new()
	cast.setup(self)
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
	var room := cast.clear()
	for a in actors:
		if room.has(a.kind):
			var c: Array = room[a.kind]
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
	if cast.has_method("make_" + kind):
		a.make = Callable(cast, "make_" + kind)
		a.play = Callable(cast, "play_" + kind)
	elif has_method("make_" + kind):
		a.make = Callable(self, "make_" + kind)
		a.play = Callable(self, "play_" + kind)
	else:
		return
	actors.append(a)


func _special(sp: Dictionary, _i: int) -> void:
	_add(String(sp.kind), float(sp.x), 130.0, sp)


## A special by kind, as the flight session knows it right now.
func now(a: Actor) -> Dictionary:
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


# --- wind that belongs to a place ------------------------------------------------------------------------------------------------

func make_air(a: Actor) -> Node3D:
	var z: LevelGen.Zone = a.data.zone
	var n := AirColumn.new()
	n.setup(z, gen, cast)
	return n


func play_air(a: Actor, dt: float) -> void:
	(a.node as AirColumn).move(session.clock if session else Stage.now, dt)
