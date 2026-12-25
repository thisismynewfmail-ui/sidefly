class_name Ending
extends Control
## The letter arrives. The Moon wakes up, reads it, piece by piece, and answers.

signal finished

var play: Play
var on := false
var t := 0.0
var step := 0                                 ## 0 arriving, 1 awake, 2 reading, 3 answer, 4 thanks
var _st := 0.0
var _from := Vector2.ZERO
var _cam := Vector4.ZERO
var _moon := Vector3.ZERO
var _say := ""
var _say_k := 0.0
var _piece := 0
var _piece_t := 0.0
var _page := 0.0
var _found := 0
var _go: Btn
var _party := 0.0
var _y := {}


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_go = Btn.make("Beyond the map", Vector2(610, 124), Pal.RED, "next", 56)
	_go.pressed.connect(_finish)
	_go.visible = false
	add_child(_go)


func open(_info: Dictionary) -> void:
	on = true
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	t = 0.0
	step = -1
	_page = 0.0
	_piece = 0
	_piece_t = 0.0
	_say = ""
	_go.visible = false
	_found = Game.d.letters.size()
	var L := play.gen.length
	_moon = Vector3(L + 70.0, 62.0, -60.0)
	_from = Vector2(play.plane.position.x, play.plane.position.y)
	play.mode = Play.Mode.OFF
	play.held = _from
	play.shadow.visible = false
	play.focus_rate = 1.3
	play.trail.stop()
	play.stage.watch_letter = true
	Audio.play_song("skyhook")
	Audio.mix(0.8, 0.0, 1.0)
	_next()


func _next() -> void:
	step += 1
	_st = 0.0
	match step:
		1: _speak("Oh.")
		2: _speak("")
		3:
			if _found >= Letter.PIECES.size():
				Game.d.reply = true
				_speak("")
			else:
				var n := Letter.PIECES.size() - _found
				_speak(["I'll leave the light on.", "One piece is missing. The wind still has it.", "%d pieces are missing. The wind still has them." % n][mini(n, 2)])
		4:
			_speak("")
			_go.visible = true
			_go.grab_focus.call_deferred()
			Audio.sfx("gate", 0.7)
			Game.save()


func _speak(s: String) -> void:
	_say = s
	_say_k = 0.0
	if s != "":
		Audio.sfx("moon", 0.7)


func _finish() -> void:
	if not on:
		return
	on = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_go.visible = false
	visible = false
	play.plane.fold(1.0)
	play.plane.scale = Vector3.ONE * Play.SIZE
	play.focus = null
	finished.emit()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_hurry()
		accept_event()


func _unhandled_input(e: InputEvent) -> void:
	if on and e.is_action_pressed("skip") and not e.is_echo() and step < 4:
		_hurry()
		get_viewport().set_input_as_handled()


func _hurry() -> void:
	if step == 2 and _piece < Letter.PIECES.size():
		_piece_t = 9.0
	elif step < 4 and _st > 0.5:
		_st = 99.0


func _process(dt: float) -> void:
	if not on:
		return
	dt = minf(dt, 0.05)
	t += dt
	_st += dt
	_say_k = minf(_say_k + dt * 1.6, 1.0)
	var st := play.stage
	var a := st.aspect
	var tall := size.x < size.y
	# the camera backs off until the Moon fills the sky, then keeps the page and the face in one picture
	var d := maxf(172.0, 96.0 / (2.0 * Stage.HALF * a))
	var W := 2.0 * Stage.HALF * d * a
	var side := 0.0 if step < 2 or tall else -W * 0.19
	play.focus = Vector4(_moon.x + side - 4.0, 60.0 if not tall else (48.0 if step < 4 else 36.0), d, 0.0)
	st.wonder = 1.0
	st.hush = 0.0
	st.moon_doze = 1.0 if step == 0 else (0.45 if step == 1 and _st < 1.0 else 0.0)
	# the letter glides up to the face
	var u := Ui.ease_io(clampf(t / 3.6, 0.0, 1.0))
	var at := Vector2(_moon.x - 34.0, 58.0)
	var p := _from.lerp(at, u) + Vector2(0, -9.0 * sin(u * PI)) + Vector2(1.2 * sin(t * 0.9), 0.9 * sin(t * 1.3)) * u
	var v := (p - play.held) / maxf(dt, 0.001)
	play.held = p
	play.plane.scale = Vector3.ONE * lerpf(Play.SIZE, 3.4, u)
	play.plane.fly(lerp_angle(clampf(v.angle(), -0.9, 0.9) if v.length() > 2.0 else 0.15, 0.15, u), 0.0, 0.0, 0.0, 1.0, dt)
	match step:
		0:
			if _st > 4.0: _next()
		1:
			if _st > 1.6 and _say == "Oh.": _speak("Somebody wrote to me.")
			if _st > 4.2: _next()
		2:
			_page = minf(_page + dt * 1.7, 1.0)
			play.plane.fold(1.0 - _page)
			_piece_t += dt
			if _piece < Letter.PIECES.size():
				var has: bool = Game.d.letters.has(_piece)
				if _piece_t > (0.62 + String(Letter.PIECES[_piece]).length() * 0.032 if has else 0.42):
					_piece += 1
					_piece_t = 0.0
					Audio.sfx("type" if has else "peel", 0.4, randf_range(0.9, 1.1))
			elif _piece_t > 1.8 or _st >= 99.0: _next()
		3:
			_page = maxf(_page - dt * 2.0, 0.0) if _found < Letter.PIECES.size() else _page
			play.plane.fold(1.0 - _page)
			if _found < Letter.PIECES.size():
				if _st > 3.0 and _say != "I'll leave the light on.": _speak("I'll leave the light on.")
				if _st > 6.0: _next()
			elif _st > 4.0 + Letter.REPLY.length() * 0.036: _next()
		4:
			_page = maxf(_page - dt * 2.0, 0.0)
			play.plane.fold(1.0 - _page)
	_party -= dt
	if step >= 1 and _party <= 0.0:
		_party = 0.9 if step < 4 else 0.35
		var hw := st.half_width_at(0.0)
		play.fx.confetti(Vector3(play.camera_now().x + randf_range(-0.9, 0.9) * hw, 60.0 + randf_range(0.2, 0.95) * d * Stage.HALF, randf_range(-20, 6)), 14 if step < 4 else 26, 12.0)
	_go.position = Vector2((size.x if tall else _left() * 2.0) * 0.5 - _go.size.x * 0.5, size.y - _go.size.y - (70.0 if tall else size.y * 0.16))
	_go.pull = 1.0
	queue_redraw()


## Middle of the empty sky beside the Moon.
func _left() -> float:
	return maxf(size.x * 0.27, 400.0)


func _draw() -> void:
	if not on:
		return
	var tall := size.x < size.y
	if _page > 0.001:
		_letter(tall)
	if _say != "":
		var fs := 70 if size.x > 1200.0 else 46
		while Ui.width(Ui.BIG, _say, fs) > size.x - 80.0 and fs > 20:
			fs -= 2
		var a := Ui.ease_out(_say_k)
		Ui.say(self, Ui.BIG, _say, Vector2(size.x * 0.5, size.y - 150.0 - 18.0 * (1.0 - a)), fs, Color(1.0, 0.95, 0.80, a), 0.5, int(fs * 0.26), Color(0.05, 0.04, 0.14, a), Vector2(0, 6), Color(0, 0, 0, 0.4 * a))
	if step == 4:
		var a := clampf(_st * 1.2, 0.0, 1.0)
		var dark := Ui.tex("glow")                     # a quiet corner of the night for the words
		if dark:
			var m := Vector2(size.x * 0.5, size.y * 0.72) if tall else Vector2(_left(), size.y * 0.46)
			var q := Vector2(size.x * 1.5, size.y * 0.75) if tall else Vector2(size.x * 0.80, size.y * 1.25)
			draw_texture_rect(dark, Rect2(m - q * 0.5, q), false, Color(0.03, 0.02, 0.10, 0.88 * a))
		var rim := Color(0.05, 0.04, 0.14)
		var c := Vector2(size.x * 0.5, size.y * 0.60) if tall else Vector2(_left(), size.y * 0.25)
		var room := size.x - 60.0 if tall else (size.x * 0.27 - 24.0) * 2.0
		var fs := 160
		while Ui.width(Ui.BIG, "Delivered.", fs) > room and fs > 40: fs -= 4
		draw_set_transform(c, 0.0, Vector2.ONE * Ui.pop(minf(_st * 1.6, 1.0)))
		Ui.say(self, Ui.BIG, "Delivered.", Vector2.ZERO, fs, Color(1.0, 0.96, 0.85, a), 0.5, int(fs * 0.2), Color(rim, a), Vector2(0, 9), Color(0, 0, 0, 0.4 * a))
		draw_set_transform(Vector2.ZERO)
		var rows := [["%s km in %s throws" % ["%.1f" % (Game.d.distance_total / 1000.0), Ui.num(Game.d.throws_total)], Ui.BOLD, 44],
			["%d of %d stamps" % [Game.d.album.size(), Album.LIST.size()], Ui.BOLD, 38],
			["%d of 18 golden cranes" % Game.d.cranes.size(), Ui.BOLD, 38],
			["%d of %d scraps of the second page" % [Game.d.letters.size(), Letter.PIECES.size()], Ui.BOLD, 38],
			["Cut, folded and lit in Blender.", Ui.HAND, 40], ["Thrown in Godot. Thank you for flying.", Ui.HAND, 40]]
		var y := c.y + fs * 0.62 + 36.0
		for i in rows.size():
			var b := clampf(_st * 1.6 - 0.6 - i * 0.3, 0.0, 1.0)
			var f2: int = rows[i][2]
			while Ui.width(rows[i][1], rows[i][0], f2) > room and f2 > 14: f2 -= 1
			if i == 4: y += 20.0
			Ui.say(self, rows[i][1], rows[i][0], Vector2(c.x, y + 14.0 * (1.0 - b)), f2, Color(1, 1, 1, b) if i < 4 else Color(1.0, 0.92, 0.72, b), 0.5, 11, Color(rim, b))
			y += f2 * 1.34


## The second page, taped together on a piece of board, and over it the answer.
func _letter(tall: bool) -> void:
	var k := Ui.ease_out(_page)
	var w := size.x * 0.46 if not tall else size.x - 60.0
	var h := size.y - 130.0 if not tall else size.y * 0.56
	var r := Rect2(60.0 - (w + 160.0) * (1.0 - k), 56.0, w, h) if not tall else Rect2(30.0, 50.0 - (h + 140.0) * (1.0 - k), w, h)
	Ui.shadow(self, r, Vector2(10, 20), 0.5, 1.0)
	Ui.nine(self, "board", r, Color.WHITE, 0.8)
	var page := r.grow(-minf(w, h) * 0.045)
	Scraps.draw(self, page, _piece, _piece_t)
	if step >= 3 and _found >= Letter.PIECES.size():
		var u := Ui.pop(clampf(_st * 1.7, 0.0, 1.0))
		draw_set_transform(page.get_center() + Vector2(0, (1.0 - u) * size.y), -0.022 * u)
		Scraps.reply(self, Rect2(-page.size * 0.46, page.size * 0.92), int(maxf(_st - 0.6, 0.0) * 28.0))
		draw_set_transform(Vector2.ZERO)
