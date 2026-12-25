class_name Intro
extends Control
## Once, on the first evening: a letter is written at the third-floor window, folds itself, and is thrown at the Moon.
## It comes down on the street, and from there it is yours. Any key hurries it along.

signal finished

const PAGE := Vector2(-11.6, 26.6)            ## where the sheet hangs while it is written
const BIG := 3.0
const WRITE := 1.9
const FOLD := 5.7
const THROW := 7.75

var play: Play
var on := false
var t := 0.0
var _said := {}
var _x := 0.0
var _hint := 0.0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func open() -> void:
	on = true
	visible = true
	t = 0.0
	_said.clear()
	_x = play._anchor.x
	play.mode = Play.Mode.OFF
	play.guide.hide_now()
	play.plane.visible = false
	play.plane.fold(0.0)
	play.shadow.visible = false
	play.focus_rate = 2.6
	play.stage.moon_view = Vector3(0.66, 0.42, 0.30)
	play.plane.mat.set_shader_parameter("blank", load("res://assets/papers/letter_blank.webp"))
	play.plane.mat.set_shader_parameter("written", 0.0)
	Audio.mix(0.8, 0.0, 0.6)


func hurry() -> void:
	if on and t > 0.6 and t < THROW - 0.45:
		t = THROW - 0.45
		play.plane.visible = true
		Audio.sfx("fold", 0.7)


func _once(k: String) -> bool:
	if _said.has(k):
		return false
	_said[k] = true
	return true


func _unhandled_input(e: InputEvent) -> void:
	if not on:
		return
	if (e is InputEventMouseButton and e.pressed) or (e is InputEventKey and e.pressed and not e.echo):
		hurry()
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	if not on:
		return
	dt = minf(dt, 0.05)
	t += dt
	var pl := play.plane
	var a := play.stage.aspect
	var d := maxf(15.5, 8.4 / (2.0 * Stage.HALF * a))
	var H := 2.0 * Stage.HALF * d
	var desk := Vector4(PAGE.x + H * a * 0.10, PAGE.y + 0.25, d, 0.0)
	if t < THROW:
		play.focus = desk
	# the sheet comes up over the sill
	var up := Ui.ease_out(clampf((t - 1.1) / 0.75, 0.0, 1.0))
	if t > 1.1 and _once("sheet"):
		pl.visible = true
		Audio.sfx("sheet", 0.7)
	var p := PAGE + Vector2(0, -9.0 * (1.0 - up) + 0.05 * sin(t * 1.7))
	var big := BIG
	var flat := 1.0
	# writing: eleven lines and a face
	var w := clampf((t - WRITE) / (FOLD - 0.35 - WRITE), 0.0, 1.0)
	pl.mat.set_shader_parameter("written", w if w < 1.0 else 1.0)
	if w > 0.0 and w < 1.0 and fmod(w * 11.6, 1.0) < 0.62:
		Audio.sfx("type", 0.20, randf_range(0.9, 1.15), 0.075)
	# folding
	var f := clampf((t - FOLD) / 1.6, 0.0, 1.0)
	pl.fold(f)
	for q: Array in [[0.0, 1.0], [0.4, 1.06], [0.8, 0.94], [1.2, 1.12]]:
		if t > FOLD + float(q[0]) and _once("f%.2f" % q[0]):
			Audio.sfx("fold", 0.6, q[1])
	flat = 1.0 - Ui.ease_io(clampf((t - FOLD - 0.75) / 0.85, 0.0, 1.0))
	var turn := flat * PI * 0.5
	# swing back, then out of the window and down to the street
	var home := Vector2(_x, play.gen.ground(_x) + Play.HAND - 0.55)
	var u := clampf((t - THROW) / 2.6, 0.0, 1.0)
	if t > THROW - 0.45 and t <= THROW:
		var b := Ui.ease_io((t - THROW + 0.45) / 0.45)
		p += Vector2(-1.5, -0.5) * b
		turn = 0.35 * b
		big = lerpf(BIG, 2.5, b)
	elif t > THROW:
		if _once("go"):
			Audio.sfx("throw", 0.9)
			play.fx.scraps(Vector3(p.x, p.y, 0.3), Vector3(3, 1, 0), 10, [Pal.PAPER, Color("ffd76a")], 0.2)
			play.trail.life = 1.4
			play.trail.start()
			play.focus = null
			play.focus_rate = 3.0
			play.stage.moon_view = Vector3.ZERO
		var a0 := PAGE + Vector2(-1.5, -0.5)
		var c1 := a0 + Vector2(16.0, 7.0)
		var c2 := home + Vector2(-26.0, -3.0) + Vector2(0, 4.0)
		var e := u * u * (3.0 - 2.0 * u) * 0.5 + u * 0.5
		var q0 := a0.bezier_interpolate(c1, c2, home, e)
		var q1 := a0.bezier_interpolate(c1, c2, home, minf(e + 0.01, 1.0))
		p = q0
		if e < 0.985:
			_ang = lerp_angle(_ang, (q1 - q0).angle(), 1.0 - exp(-dt * 12.0))
		else:
			_ang = lerp_angle(_ang, 0.16, 1.0 - exp(-dt * 6.0))
		turn = _ang
		big = lerpf(2.5, Play.SIZE, Ui.ease_out(u))
		play.stage.hush = maxf(play.stage.hush, u)
	if t <= THROW:
		_ang = turn
	pl.scale = Vector3.ONE * big
	play.held = p
	pl.still(turn)
	pl.inner.rotation = Vector3(lerpf(PlaneView.ROLL, PI * 0.5, flat), PlaneView.YAW * (1.0 - flat), 0)
	if u >= 1.0:
		_done()
	_hint = move_toward(_hint, 1.0 if t > 1.6 and t < FOLD else 0.0, dt * 2.0)
	queue_redraw()

var _ang := 0.0


func _done() -> void:
	on = false
	visible = false
	play.plane.mat.set_shader_parameter("written", 1.0)
	var at := play.held
	play.plane.scale = Vector3.ONE * Play.SIZE
	play.plane.fold(1.0)
	play.place(_x)
	play.held = at
	play._lie = 0.0
	Game.d.intro = true
	Game.touch()
	finished.emit()


func _draw() -> void:
	if _hint > 0.01:
		Ui.strip(self, "tap to hurry" if play.touch else "click to hurry", Vector2(size.x - 150.0, size.y - 60.0), _hint)
