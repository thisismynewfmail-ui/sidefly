class_name Menus
extends Control
## Pause and settings: boards on chains over the darkened scene. Only one hangs at a time.

signal closed                              ## back to what was going on
signal choice(what: String)                ## map, logbook, title, reset, throw

var on := ""
var host := ""                             ## where it was opened: "title", "play" or "night"
var flying := false                        ## in mid-air there is no way out but down
var pause_: Hang
var set_: Hang
var sure: Hang
var _dim := 0.0
var _bars: Array[Slide] = []
var _flips: Array[Flip] = []
var _pause_btns: Array[Btn] = []
var _t := 0.0
var _back := ""
var _aim: Slide                            ## how fast the mouse turns the postman; on the street its place is taken by a switch for the letter


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	pause_ = _hang(Vector2(520, 744), "A short rest")
	for q: Array in [["Fly on", Pal.RED, "play", "close"], ["Map", Pal.BLUE, "map", "map"], ["Logbook", Pal.BLUE, "book", "logbook"], ["Settings", Pal.BLUE, "gear", "settings"], ["How to play", Pal.BLUE, "eye", "how"], ["Title", Color("5a6390"), "back", "title"]]:
		var b := Btn.make(q[0], Vector2(400, 82), q[1], q[2], 40)
		b.position = Vector2(60, 118 + _pause_btns.size() * 100)
		b.pressed.connect(func() -> void: _pick(q[3]))
		pause_.add_child(b)
		b.set_meta("what", q[3])
		_pause_btns.append(b)
	set_ = _hang(Vector2(820, 770), "Settings")
	var y := 150.0
	for q: Array in [["Music", "music", "music"], ["Sounds", "sound", "sfx"]]:
		var s := Slide.new()
		s.label = q[0]
		s.icon = q[1]
		s.key = q[2]
		s.position = Vector2(60, y)
		s.size = Vector2(700, 76)
		set_.add_child(s)
		_bars.append(s)
		y += 88.0
	for q: Array in [["Camera shake", "shake", "shake", "The view jumps when things hit."], ["Calm mode", "eye", "calm", "Fewer sparks and scraps in the air."],
			["Pull to climb", "hangar", "invert", "W pushes the nose down, S pulls it up."], ["Full screen", "full", "_full", ""]]:
		var f := Flip.new()
		f.label = q[0]
		f.icon = q[1]
		f.key = q[2]
		f.sub = q[3]
		f.position = Vector2(60, y)
		f.size = Vector2(700, 80)
		set_.add_child(f)
		_flips.append(f)
		if q[2] == "invert":
			_aim = Slide.new()
			_aim.label = "Mouse speed"
			_aim.icon = "shake"
			_aim.key = "aim"
			_aim.position = f.position
			_aim.size = f.size
			_aim.from = 372.0
			_aim.visible = false
			set_.add_child(_aim)
		y += 86.0
	var done := Btn.make("Done", Vector2(240, 84), Pal.RED, "check", 42)
	done.position = Vector2(520, 700)
	done.pressed.connect(func() -> void: _pick("done"))
	set_.add_child(done)
	var wipe := Btn.make("Start over", Vector2(250, 66), Color("5a6390"), "restart", 30)
	wipe.position = Vector2(60, 712)
	wipe.k = 0.6
	wipe.pressed.connect(func() -> void: _show("sure"))
	set_.add_child(wipe)
	sure = _hang(Vector2(720, 400), "Start over?")
	var no := Btn.make("Keep it", Vector2(270, 90), Pal.BLUE, "back", 42)
	no.position = Vector2(60, 270)
	no.pressed.connect(func() -> void: _show("settings"))
	sure.add_child(no)
	var yes := Btn.make("Burn it", Vector2(270, 90), Pal.RED, "close", 42)
	yes.position = Vector2(390, 270)
	yes.pressed.connect(func() -> void: _pick("reset"))
	sure.add_child(yes)


func _hang(s: Vector2, title: String) -> Hang:
	var h := Hang.new()
	h.size = s
	h.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(h)
	var t := Title.new()
	t.text = title
	t.size = s
	h.add_child(t)
	return h


func open(what := "pause", from := "play") -> void:
	host = from
	visible = true
	var y := 118.0
	var night := host == "night"
	_aim.visible = night
	for f in _flips:
		if f.key == "invert": f.visible = not night
	_pause_btns[0].text = "Carry on" if night else "Fly on"
	for b in _pause_btns:
		b.visible = String(b.get_meta("what")) in ["close", "settings", "title"] if night else not (flying and String(b.get_meta("what")) in ["map", "title"])
		if b.visible:
			b.position.y = y
			y += 100.0
	pause_.size.y = y + 26.0
	(pause_.get_child(0) as Control).size = pause_.size
	mouse_filter = Control.MOUSE_FILTER_STOP
	_back = "" if what != "pause" else "pause"
	_show(what)
	Audio.sfx("sheet", 0.6)


func _show(what: String) -> void:
	on = what
	for q: Array in [["pause", pause_], ["settings", set_], ["sure", sure]]:
		if q[0] == what:
			(q[1] as Hang).come(0.7)
		else:
			(q[1] as Hang).leave()
	_layout()
	if what == "pause":
		_pause_btns[0].grab_focus.call_deferred()


func _pick(what: String) -> void:
	match what:
		"close": close()
		"settings": _show("settings")
		"done":
			Game.save()
			if _back == "pause": _show("pause")
			else: close()
		_:
			_away()
			choice.emit(what)


func close() -> void:
	if on == "":
		return
	_away()
	closed.emit()


func _away() -> void:
	on = ""
	for h: Hang in [pause_, set_, sure]:
		h.leave()
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _layout() -> void:
	var s := size
	for h: Hang in [pause_, set_, sure]:
		h.home = Vector2((s.x - h.size.x) * 0.5, maxf(40.0, (s.y - h.size.y) * 0.45))


func _unhandled_input(e: InputEvent) -> void:
	if on != "" and e.is_action_pressed("pause") and not e.is_echo():
		if on == "sure": _show("settings")
		elif on == "settings": _pick("done")
		else: close()
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	_dim = move_toward(_dim, 1.0 if on != "" else 0.0, dt * 5.0)
	_layout()
	if on == "" and _dim <= 0.0 and not pause_.visible and not set_.visible and not sure.visible:
		visible = false
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.02, 0.09, 0.60 * _dim))


class Title extends Control:
	var text := ""

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		Ui.say(self, Ui.BIG, text, Vector2(size.x * 0.5, 66), 58, Color("2a1a10"), 0.5, 0, Color.BLACK, Vector2(0, 3), Color(1, 0.9, 0.7, 0.35))
		if text == "Start over?":
			Ui.write(self, Ui.TEXT, "Every coin, stamp and secret goes. The Moon will have to learn your name again.", Rect2(60, 122, size.x - 120, 120), 34, Color("2a1a10"), HORIZONTAL_ALIGNMENT_CENTER)


## A glass tube you can fill by hand.
class Slide extends Control:
	var label := ""
	var from := 300.0
	var icon := ""
	var key := ""
	var _held := false
	var _over := false
	var _last := -1

	func _init() -> void:
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		focus_mode = Control.FOCUS_ALL

	func _ready() -> void:
		mouse_entered.connect(func() -> void: _over = true)
		mouse_exited.connect(func() -> void: _over = false)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			_held = e.pressed
			if _held: _put(e.position.x)
			accept_event()
		elif e is InputEventMouseMotion and _held:
			_put(e.position.x)
		elif e.is_action_pressed("ui_left"):
			_put_v(float(Game.setting(key)) - 0.1)
			accept_event()
		elif e.is_action_pressed("ui_right"):
			_put_v(float(Game.setting(key)) + 0.1)
			accept_event()

	func _put(x: float) -> void:
		_put_v((x - from) / (size.x - from - 40.0))

	func _put_v(v: float) -> void:
		v = clampf(snappedf(v, 0.05), 0.0, 1.0)
		Game.change(key, v)
		var n := roundi(v * 20.0)
		if n != _last:
			_last = n
			Audio.sfx("tick", 0.6, 0.8 + 0.6 * v)

	func _process(_d: float) -> void:
		if is_visible_in_tree(): queue_redraw()

	func _draw() -> void:
		var y := size.y * 0.5
		var ink := Color("2a1a10")
		Ui.pic(self, "g_" + icon, Vector2(30, y), 52, ink)
		Ui.say(self, Ui.BOLD, label, Vector2(76, y), 40, ink)
		var v := float(Game.setting(key))
		var a := Vector2(from, y)
		var b := Vector2(size.x - 40, y)
		draw_line(a + Vector2(-10, 3), b + Vector2(10, 3), Color(0, 0, 0, 0.35), 30, true)
		draw_line(a + Vector2(-8, 0), b + Vector2(8, 0), Color("1d2348"), 28, true)
		Ui.tube(self, a, b, 12.0, Color("36c6ff"), maxf(v, 0.001), 1.0)
		var p := a.lerp(b, v)
		Ui.pic(self, "bulb_on" if v > 0.0 else "bulb_off", p, 46.0 + (6.0 if _over or _held else 0.0))


## A big paper switch.
class Flip extends Control:
	var label := ""
	var sub := ""
	var icon := ""
	var key := ""
	var _over := false
	var _p := -1.0

	func _init() -> void:
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		focus_mode = Control.FOCUS_ALL

	func _ready() -> void:
		mouse_entered.connect(func() -> void: _over = true)
		mouse_exited.connect(func() -> void: _over = false)

	func _get_on() -> bool:
		if key == "_full":
			return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
		if key == "shake":
			return float(Game.setting("shake")) > 0.0
		return bool(Game.setting(key))

	func _toggle() -> void:
		var v := not _get_on()
		if key == "_full":
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if v else DisplayServer.WINDOW_MODE_WINDOWED)
		elif key == "shake":
			Game.change("shake", 1.0 if v else 0.0)
		else:
			Game.change(key, v)
		Audio.sfx("click", 0.8, 1.1 if v else 0.9)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed: _toggle()
			accept_event()
		elif e.is_action_pressed("ui_accept") and not e.is_echo():
			_toggle()
			accept_event()

	func _process(dt: float) -> void:
		if not is_visible_in_tree(): return
		var w := 1.0 if _get_on() else 0.0
		_p = w if _p < 0.0 else move_toward(_p, w, dt * 7.0)
		queue_redraw()

	func _draw() -> void:
		var y := size.y * 0.5
		var ink := Color("2a1a10")
		Ui.pic(self, "g_" + icon, Vector2(30, y), 52, ink)
		if sub == "":
			Ui.say(self, Ui.BOLD, label, Vector2(76, y), 40, ink)
		else:
			Ui.say(self, Ui.BOLD, label, Vector2(76, y - 14), 40, ink)
			Ui.say(self, Ui.TEXT, sub, Vector2(78, y + 22), 27, Color(ink, 0.75))
		var r := Rect2(size.x - 160, y - 30, 128, 60)
		draw_colored_polygon(Ui.rounded(r.grow(3), 32), Color(0, 0, 0, 0.35))
		draw_colored_polygon(Ui.rounded(r, 29), Color("1d2348").lerp(Color("1d8f7c"), _p))
		var c := Vector2(lerpf(r.position.x + 32, r.end.x - 32, Ui.ease_io(_p)), y)
		if _p > 0.5: Ui.glow(self, c, 60, Color("ffb640"), 0.6)
		Ui.pic(self, "bulb_on" if _p > 0.5 else "bulb_off", c, 60.0 + (5.0 if _over else 0.0))
