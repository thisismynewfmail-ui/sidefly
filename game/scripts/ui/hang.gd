class_name Hang
extends Control
## Scenery. A piece of board that comes in on chains from above, or on sticks from below, and swings until it is still.
## Children move with it. `home` is where its upper left corner ends up.

enum From {ABOVE, BELOW, LEFT, RIGHT}

signal arrived

var home := Vector2.ZERO
var from := From.ABOVE
var part := "board"
var tint := Color.WHITE
var k := 1.0
var chains := true
var away := true                    ## out of sight, or on its way there
var arm := 620.0                    ## distance to the point it swings around
var bob := 0.0                      ## breathes a little when at rest

var _p := 1.0                       ## 1 out, 0 home
var _v := 0.0
var _a := 0.0
var _av := 0.0
var _t := 0.0
var _told := true


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	visible = false
	_t = randf() * 20.0


func come(kick := 1.0) -> void:
	away = false
	visible = true
	_told = false
	if _p > 0.98:
		_v = -2.0
		_a = randf_range(0.05, 0.08) * kick * (1.0 if randf() < 0.5 else -1.0)
		_av = 0.0


func leave() -> void:
	away = true


func now(shown := true) -> void:
	away = not shown
	_p = 0.0 if shown else 1.0
	_v = 0.0
	_a = 0.0
	_av = 0.0
	visible = shown
	_told = true
	_place()


## Something hit it.
func knock(v: float) -> void:
	_av += v


func settled() -> bool:
	return not away and _p < 0.02


func _travel() -> float:
	var s := get_viewport_rect().size
	match from:
		From.ABOVE: return home.y + size.y + 90.0
		From.BELOW: return s.y - home.y + 90.0
		From.LEFT: return home.x + size.x + 90.0
		_: return s.x - home.x + 90.0


func _process(dt: float) -> void:
	if not visible and away:
		return
	dt = minf(dt, 0.04)
	_t += dt
	if away:
		_v += dt * 16.0
		_p += _v * dt
		if _p >= 1.0:
			_p = 1.0
			_v = 0.0
			visible = false
			return
	else:
		_v += -_p * 190.0 * dt
		_v *= exp(-dt * 17.0)
		_p += _v * dt
		if not _told and absf(_p) < 0.03:
			_told = true
			_av += randf_range(-0.12, 0.12)
			arrived.emit()
	_av += -_a * 34.0 * dt
	_av *= exp(-dt * 2.4)
	_a += _av * dt
	_place()
	queue_redraw()


func _place() -> void:
	var d := _travel() * _p
	var off := Vector2.ZERO
	match from:
		From.ABOVE: off.y = -d
		From.BELOW: off.y = d
		From.LEFT: off.x = -d
		From.RIGHT: off.x = d
	if from == From.BELOW:
		pivot_offset = Vector2(size.x * 0.5, size.y + arm)
	else:
		pivot_offset = Vector2(size.x * 0.5, -arm)
	position = home + off
	rotation = _a * (1.0 if from == From.ABOVE or from == From.BELOW else 0.4) + bob * 0.004 * sin(_t * 1.3)


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	if chains and from == From.ABOVE:
		_links(minf(size.x * 0.16, 90.0))
		_links(size.x - minf(size.x * 0.16, 90.0))
	elif chains and from == From.BELOW:
		for x: float in [size.x * 0.24, size.x * 0.76]:
			var t := Ui.tex("stick")
			if t:
				draw_texture_rect(t, Rect2(x - 14, size.y - 12, 28, 420), false)
	if part != "":
		Ui.shadow(self, r, Vector2(12, 24) * k, 0.5, 0.9 * k)
		Ui.nine(self, part, r, tint, k)


func _links(x: float) -> void:
	var t := Ui.tex("chain")
	if t == null:
		return
	var h := 165.6 * 0.8
	var w := 36.0 * 0.8
	var y := 10.0 - h
	while y > -arm - h * 2.0:
		draw_texture_rect(t, Rect2(x - w * 0.5, y, w, h + 0.5), false)
		y -= h
