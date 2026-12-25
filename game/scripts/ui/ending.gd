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
	_go = Btn.make("Beyond the map", Vector2(520, 124), Pal.RED, "next", 56)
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
	_from = Vector2(play.session.view_x(), play.session.view_y())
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
	var side := 0.0 if step < 2 or step == 4 or tall else -W * 0.17
	play.focus = Vector4(_moon.x + side - 4.0, 60.0 if not tall else 48.0, d, 0.0)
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
				if _piece_t > (0.35 + String(Letter.PIECES[_piece]).length() * 0.034 if has else 0.38):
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
			elif _st > 3.0 + Letter.REPLY.length() * 0.036: _next()
		4:
			_page = maxf(_page - dt * 2.0, 0.0)
			play.plane.fold(1.0 - _page)
	_party -= dt
	if step >= 1 and _party <= 0.0:
		_party = 0.9 if step < 4 else 0.35
		var hw := st.half_width_at(0.0)
		play.fx.confetti(Vector3(play.camera_now().x + randf_range(-0.9, 0.9) * hw, 60.0 + randf_range(0.2, 0.95) * d * Stage.HALF, randf_range(-20, 6)), 14 if step < 4 else 26, 12.0)
	_go.position = Vector2((size.x - _go.size.x) * 0.5, size.y - _go.size.y - 70.0)
	_go.pull = 1.0
	queue_redraw()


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
		var c := Vector2(size.x * 0.5, size.y * 0.24)
		var fs := 150 if size.x > 1200.0 else 96
		Ui.say(self, Ui.BIG, "Delivered.", c, fs, Color(1.0, 0.96, 0.85, a), 0.5, int(fs * 0.2), Color(0.05, 0.04, 0.14, a), Vector2(0, 9), Color(0, 0, 0, 0.4 * a))
		var rows := ["%s km in %s throws" % [Ui.num(int(Game.d.distance_total / 1000.0)), Ui.num(Game.d.throws_total)],
			"%d of %d stamps, %d of 18 golden cranes, %d of %d pieces of the letter" % [Game.d.album.size(), Album.LIST.size(), Game.d.cranes.size(), Game.d.letters.size(), Letter.PIECES.size()],
			"Cut, folded and lit in Blender. Thrown in Godot.", "Thank you for flying."]
		for i in rows.size():
			var b := clampf(_st * 1.2 - 0.5 - i * 0.35, 0.0, 1.0)
			var f2 := 40 if size.x > 1200.0 else 30
			while Ui.width(Ui.BOLD, rows[i], f2) > size.x - 60.0 and f2 > 14: f2 -= 1
			Ui.say(self, Ui.BOLD if i < 2 else Ui.HAND, rows[i], c + Vector2(0, 126.0 + i * 58.0), f2, Color(1, 1, 1, b), 0.5, 11, Color(0.05, 0.04, 0.14, b))


func _letter(tall: bool) -> void:
	var k := Ui.ease_out(_page)
	var w := size.x * 0.46 if not tall else size.x - 60.0
	var h := size.y - 150.0 if not tall else size.y * 0.56
	var r := Rect2(60.0 - (w + 120.0) * (1.0 - k), 70.0, w, h) if not tall else Rect2(30.0, 50.0 - (h + 100.0) * (1.0 - k), w, h)
	Ui.shadow(self, r, Vector2(10, 20), 0.5, 1.0)
	Ui.nine(self, "paper", r, Color("fff8ea"), 1.3)
	var x := r.position.x + 52.0
	var tw := w - 104.0
	if step >= 3 and _found >= Letter.PIECES.size():
		var n := int(_st * 28.0)
		var fs := 44
		while fs > 16 and Ui.lines(Ui.HAND, Letter.REPLY, tw, fs).size() * fs * 1.14 > h - 90.0:
			fs -= 1
		Ui.write(self, Ui.HAND, Letter.REPLY.substr(0, n), Rect2(x, r.position.y + 46.0, tw, h), fs, Color("7a4a12"), HORIZONTAL_ALIGNMENT_LEFT, 1.14)
		return
	var fs := 42
	while fs > 14:
		var need := 0.0
		for s: String in Letter.PIECES:
			need += Ui.lines(Ui.HAND, s, tw, fs).size() * fs * 1.12 + fs * 0.42
		if need < h - 80.0: break
		fs -= 1
	var y := r.position.y + 40.0
	for i in Letter.PIECES.size():
		var s: String = Letter.PIECES[i]
		var n := Ui.lines(Ui.HAND, s, tw, fs).size()
		if i <= _piece:
			var has: bool = Game.d.letters.has(i)
			if has:
				var upto := s.length() if i < _piece else int(_piece_t / 0.034)
				Ui.write(self, Ui.HAND, s.substr(0, upto), Rect2(x, y, tw, 100), fs, Color("274a9e"), HORIZONTAL_ALIGNMENT_LEFT, 1.12)
			elif i < _piece:
				var q := Rect2(x - 12, y + 3, minf(Ui.width(Ui.HAND, s, fs), tw) + 24.0, n * fs * 1.12 - 4.0)
				draw_colored_polygon(Ui.rounded(q, 9), Color(0.16, 0.10, 0.06, 0.10))
				Ui.stitches(self, q, 9.0, Color(0.16, 0.10, 0.06, 0.32), 0.0, 2.0, 9.0, 7.0)
		y += n * fs * 1.12 + fs * 0.42
