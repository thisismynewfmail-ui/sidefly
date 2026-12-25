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
	var first: Dictionary                ## the data as it was before anything happened
	var make: Callable
	var play: Callable


var stage: Stage
var gen: LevelGen
var session: FlightSession
var fx: Fx
var cast: District                       ## the district's own script knows how its residents behave
var actors: Array[Actor] = []
var airs: Array[Node3D] = []             ## updrafts and the like
var _signs: Array[Node3D] = []           ## enamel plates with the distance, on the front of the street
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
		if a.kind == "snapper":                               # its paper is fetched while the curtain is still down
			SetKit.get_set("fortune")
		if room.has(a.kind):
			var c: Array = room[a.kind]
			stage.city.keep_clear(a.x + float(c[0]), a.x + float(c[1]))
	for n in 14:
		_signs.append(_plate())


func _plate() -> Node3D:
	var n := MeshInstance3D.new()
	n.mesh = QuadMesh.new()
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/plaque.gdshader")
	m.set_shader_parameter("fibre", load("res://assets/tex/fibre.png"))
	m.render_priority = 11
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.visible = false
	var l := Label3D.new()
	l.font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
	l.font_size = 96
	l.outline_size = 0
	l.modulate = Color(0.98, 0.97, 0.90)
	l.position.z = 0.02
	l.render_priority = 12
	n.add_child(l)
	add_child(n)
	return n


func _add(kind: String, x: float, reach: float, data: Dictionary) -> void:
	var a := Actor.new()
	a.kind = kind
	a.x = x
	a.reach = reach
	a.data = data
	a.first = data.duplicate()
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
	_add(String(sp.kind), float(sp.x), 130.0 + 1.7 * float(sp.get("run", 0.0)), sp)          # a train is also where its rails are


## A new throw brings a new level: whoever ran away, flew off or fell asleep is back in their place.
func renew(g: LevelGen) -> void:
	gen = g
	for a in actors:
		if a.node:
			a.node.queue_free()
			a.node = null
		a.data = a.first.duplicate()
		a.data = now(a)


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
	_show_pins(cx, hw)


## Distances, screwed to the front edge of the street. Over water they hang on nothing, so the harbour has its buoys.
func _show_signs(cx: float, hw: float) -> void:
	var step := 25.0 if hw < 52.0 else (50.0 if hw < 95.0 else 100.0)
	var first := ceili((cx - hw) / step) * step
	var k := clampf(hw / 36.0, 1.0, 2.2)              # from far away they grow, so they stay readable
	for i in _signs.size():
		var n := _signs[i] as MeshInstance3D
		var x := first + i * step
		n.visible = x <= cx + hw and x >= 0.0 and x <= gen.length and not stage.terrain.water
		if not n.visible:
			continue
		var l := n.get_child(0) as Label3D
		var txt := Ui.num(int(x))
		var big := fmod(x, 100.0) < 0.5
		var h := (1.30 if big else 0.98) * k
		if l.text != txt or absf((n.mesh as QuadMesh).size.y - h - 0.5) > 0.04:
			l.text = txt
			l.pixel_size = h * 0.0078
			var w := maxf(l.font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 96).x * l.pixel_size + 1.55 * h, 1.9 * h)
			(n.mesh as QuadMesh).size = Vector2(w + 0.5, h + 0.5)
			var m := n.material_override as ShaderMaterial
			m.set_shader_parameter("size", Vector2(w + 0.5, h + 0.5))
			m.set_shader_parameter("col", Color("17459c") if big else Color("2b3354"))
		n.position = Vector3(x, gen.ground(x) - 0.95 - 0.35 * (k - 1.0), 3.10)
		n.rotation.z = atan(gen.terrain.slope(x))


## A paper pin wherever the letter has come down on this crossing.
func _show_pins(cx: float, hw: float) -> void:
	var at: Array = Game.d.pins[mini(gen.index, 6)]
	var n := 0
	for x: float in at:
		if absf(x - cx) > hw + 2.0 or session and (absf(x - session.x0) < 1.5 or not session.active() and absf(x - session.world_x()) < 2.0):
			continue                                                # not where the letter itself is lying
		if n >= _pins.size():
			var p := ItemKit.node("it_peg")
			add_child(p)
			_pins.append(p)
		var q := _pins[n]
		q.visible = true
		q.position = Vector3(x, gen.ground(x), 0.9)
		q.rotation = Vector3(0.0, 0.0, atan(gen.terrain.slope(x)) * 0.5 + 0.10 * sin(x * 7.0))
		n += 1
	for i in range(n, _pins.size()):
		_pins[i].visible = false

var _pins: Array[Node3D] = []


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
	_best.position = Vector3(x, gen.ground(x), -0.72)              # in front of the rails of Mixtape Mile
	(_best as Pennant).show_best(float(Game.d.best), session.world_x() > x and session.active())


func react(e: Dictionary) -> void:
	for a in actors:
		if a.node and a.node.has_meta("react"):
			(a.node.get_meta("react") as Callable).call(e, a)


# --- the Snapper --------------------------------------------------------------------------------------------------------------------

func make_snapper(a: Actor) -> Node3D:
	var kit := SetKit.get_set("fortune")
	if not kit.has("fo_red"):
		a.data.done = true                                    # nobody is bitten by something that cannot be seen
		return null
	var n := Snapper.new()
	n.setup(kit, Vector3(a.x, float(a.data.y), -2.5))
	return n


func play_snapper(a: Actor, dt: float) -> void:
	(a.node as Snapper).play(now(a), session, session.stats.mouth if session else 0.55, dt)


# --- wind that belongs to a place ------------------------------------------------------------------------------------------------

func make_air(a: Actor) -> Node3D:
	var z: LevelGen.Zone = a.data.zone
	var n := AirColumn.new()
	n.setup(z, gen, cast)
	return n


func play_air(a: Actor, dt: float) -> void:
	(a.node as AirColumn).move(session.clock if session else Stage.now, dt)
