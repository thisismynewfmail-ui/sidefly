class_name NightFingers
extends Control
## Without a mouse: the left thumb walks (wherever it is put down), the right one looks round, and round buttons do the rest. Whoever has
## somebody in the cross for a moment shoots by itself, or nobody could look and shoot with one thumb.

const BLUE := Color("1f5fbf")

var night: Night
var _walk := -1
var _walk_at := Vector2.ZERO
var _walk_now := Vector2.ZERO
var _look := -1
var _look_last := Vector2.ZERO
var _press := {}                                  ## finger -> what it holds down
var _auto := 0.0
var _shoots := false


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func on() -> bool:
	return Ui.fingers and night != null and night.story != null and not night.stopped and night.postman.alive and not night.postman.frozen


## [what, where, how large, sign]
func _buttons() -> Array:
	var s := size
	var out := [["fire", Vector2(s.x - 170.0, s.y - 300.0), 78.0, "fire"], ["jump", Vector2(s.x - 330.0, s.y - 150.0), 52.0, "up"], ["stamp", Vector2(s.x - 330.0, s.y - 330.0), 58.0, "stamp"], ["reload", Vector2(s.x - 92.0, s.y - 478.0), 46.0, "restart"],
		["aim", Vector2(s.x - 262.0, s.y - 470.0), 46.0, "eye"], ["pause", Vector2(s.x - 70.0, 66.0), 40.0, "pause"]]
	if night.arms.owned.size() > 1:
		out.append(["swap", Vector2(s.x - 440.0, s.y - 240.0), 46.0, "shake"])
	return out


func event(e: InputEvent) -> bool:
	if not on():
		return false
	var k := size / Vector2(get_viewport().get_visible_rect().size)
	if e is InputEventScreenTouch:
		var p: Vector2 = e.position * k
		if e.pressed:
			for b: Array in _buttons():
				if p.distance_to(b[1]) < float(b[2]) + 16.0:
					_press[e.index] = b[0]
					if b[0] == "pause":
						night.stop()
					elif b[0] == "aim":                       # this one stays down until it is pressed again
						if night.keys.is_held("aim"): night.keys.up("aim")
						else: night.keys.down("aim")
					else:
						night.keys.down(b[0])
					if b[0] in ["fire", "stamp"] and _look < 0:    # and the thumb goes on looking round
						_look = e.index
						_look_last = p
					return true
			if p.x < size.x * 0.42 and _walk < 0:
				_walk = e.index
				_walk_at = p
				_walk_now = p
			elif _look < 0:
				_look = e.index
				_look_last = p
		else:
			if _press.has(e.index):
				if _press[e.index] != "aim":
					night.keys.up(_press[e.index])
				_press.erase(e.index)
			if e.index == _walk:
				_walk = -1
				night.keys.finger_move = Vector2.ZERO
				night.keys.up("sprint")
			if e.index == _look:
				_look = -1
		return true
	if e is InputEventScreenDrag:
		var p: Vector2 = e.position * k
		if e.index == _walk:
			_walk_now = p
			var d := (p - _walk_at) / 95.0
			if d.length() > 1.25:                               # the stick follows a thumb that wanders off
				_walk_at = p - d.normalized() * 95.0 * 1.25
			d = d.limit_length(1.0)
			night.keys.finger_move = Vector2(d.x, -d.y)
			if d.length() > 0.96 and d.y < -0.75: night.keys.held["sprint"] = true
			else: night.keys.up("sprint")
		elif e.index == _look:
			var d := p - _look_last
			_look_last = p
			night.keys.turn -= d * 0.0042 * night.keys.speed
		return true
	return false


func tick(dt: float, on_somebody: bool) -> void:
	if not on():
		if _shoots:
			night.keys.up("fire")
			_shoots = false
		return
	_auto = minf(_auto + dt, 1.0) if on_somebody else 0.0
	var want := _auto > 0.10 and not _press.values().has("fire")
	if want and not _shoots:
		night.keys.down("fire")
		_shoots = true
	elif want and night.arms.gun == "popper" and night.arms._cool <= 0.0:
		night.keys.fresh["fire"] = true
	elif not want and _shoots:
		if not _press.values().has("fire"):
			night.keys.up("fire")
		_shoots = false


func _process(_dt: float) -> void:
	visible = on()
	if visible:
		queue_redraw()


func _draw() -> void:
	if _walk >= 0:
		draw_circle(_walk_at, 96.0, Color(0.05, 0.03, 0.12, 0.28))
		draw_arc(_walk_at, 96.0, 0.0, TAU, 48, Color(1, 1, 1, 0.45), 4.0, true)
		draw_circle(_walk_at + (_walk_now - _walk_at).limit_length(96.0), 44.0, Color(1, 1, 1, 0.55))
	else:
		var c := Vector2(190.0, size.y - 230.0)
		draw_arc(c, 90.0, 0.0, TAU, 48, Color(1, 1, 1, 0.22), 4.0, true)
		draw_circle(c, 38.0, Color(1, 1, 1, 0.18))
	for b: Array in _buttons():
		var down: bool = _press.values().has(b[0]) or b[0] == "aim" and night.keys.is_held("aim")
		var r: float = float(b[2]) * (0.92 if down else 1.0)
		draw_circle(b[1] + Vector2(0, 5), r, Color(0.05, 0.03, 0.12, 0.35))
		draw_circle(b[1], r, Color(Pal.RED if b[0] in ["fire", "stamp"] else BLUE, 0.78 if down else 0.55))
		draw_arc(b[1], r - 5.0, 0.0, TAU, 40, Color(1, 1, 1, 0.55), 3.0, true)
		match String(b[3]):
			"fire":
				for i in 4:
					var d := Vector2.from_angle(i * PI * 0.5)
					draw_line(b[1] + d * 12.0, b[1] + d * 32.0, Color(1, 1, 1, 0.95), 6.0)
			"up":
				draw_polyline(PackedVector2Array([b[1] + Vector2(-18, 10), b[1] + Vector2(0, -12), b[1] + Vector2(18, 10)]), Color(1, 1, 1, 0.95), 7.0, true)
			"stamp":
				draw_rect(Rect2(b[1] + Vector2(-22, 8), Vector2(44, 13)), Color(1, 1, 1, 0.95))
				draw_line(b[1] + Vector2(0, 8), b[1] + Vector2(0, -14), Color(1, 1, 1, 0.95), 9.0)
				draw_circle(b[1] + Vector2(0, -18), 10.0, Color(1, 1, 1, 0.95))
			_:
				Ui.pic(self, "g_" + String(b[3]), b[1], r * 1.05, Color(1, 1, 1, 0.95))
