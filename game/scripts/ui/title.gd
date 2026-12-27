class_name TitleScreen
extends Control
## The way in. No picture of the game: the real street, the real letter, waiting. Throw it, or press the red button.

signal play_pressed
signal want(what: String)                     ## logbook, papers, map, settings, quit, night

const ZDIST := 66.0
const TUNE := [0, 0, 4, 4, 5, 5, 4]           ## C C G G A A G
const CALL := 0.85                            ## seconds the Moon needs to get here

var play: Play
var letters: Lettering
var go: Btn
var bye: Btn                                  ## the way out
var small: Array[Btn] = []
var on := false
var covered := false                          ## a menu is open over it
var idle := 0.0
var asleep := false
var gift := false                             ## late December
var _dim := 0.0
var _t := 0.0
var _hint := 0.0
var _heard: Array[int] = []
var _snow := 0.0
var _zs: Array[Dictionary] = []
var _was := Vector2.ZERO
var _awake := 0.0                             ## the pointer is on the Moon: it only pretended to sleep
var _on_moon := false
var _call := -1.0                             ## somebody clicked it: here it comes
var _doze := 1.0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	letters = Lettering.new()
	letters.rung.connect(_rung)
	go = Btn.make("Play", Vector2(400, 140), Pal.RED, "play", 76)
	go.k = 1.0
	go.pressed.connect(func() -> void:
		if on: play_pressed.emit())
	add_child(go)
	for q: Array in [["book", "logbook", "Logbook"], ["hangar", "papers", "Papers"], ["map", "map", "Map"], ["gear", "settings", "Settings"], ["full", "full", "Full screen"]]:
		var b := Btn.make_round(q[0], 96.0, Pal.BLUE)
		b.tip = q[2]
		b.pressed.connect(func() -> void: _small(q[1]))
		b.set_meta("what", q[1])
		add_child(b)
		small.append(b)
	bye = Btn.make("Quit", Vector2(200, 70), Color("5a6390"), "quit", 38)
	bye.k = 0.6
	bye.sound = "back"
	bye.pressed.connect(func() -> void:
		if on: want.emit("quit"))
	add_child(bye)


func _small(what: String) -> void:
	idle = 0.0
	if what == "full":
		var full := DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)
		return
	want.emit(what)


## Hang the letters over the place where the plane lies. cut: be there at once, no glide.
func open(cut := false) -> void:
	on = true
	visible = true
	covered = false
	idle = 0.0
	asleep = false
	_t = 0.0
	_heard.clear()
	if not play.guests.has(letters):
		play.guests.append(letters)
	if letters.get_parent() != play.stage:
		if letters.get_parent():
			letters.get_parent().remove_child(letters)
		play.stage.add_child(letters)
	_layout()
	play.focus = _focus()
	play.focus_rate = 2.2
	play.big = 2.3
	play.stage.late = 1.0
	play.stage.dim = 0.70
	play.stage.moon.glow = 0.50
	play.stage.moon.shine = 1.75
	play.stage.moon_near = _focus().z + 13.0
	_call = -1.0
	_awake = 0.0
	_point(false)
	_doze = play.stage.moon_doze if not Game.d.album.has("dead") else 0.35      # one night together, and it sleeps lightly
	if cut:
		play.camera_from(_focus())
		play.stage.moon_now(_moon())
	else:
		play.stage.moon_view = _moon()
	letters.come()
	go.text = "Play" if Game.fresh else "Fly on"
	go.enabled = true
	var d := Time.get_date_dict_from_system()
	gift = d.month == 12 and d.day >= 18
	Audio.play_song("title")
	Audio.mix(1.0, 0.0, 0.35)


func close() -> void:
	on = false
	_point(false)
	play.stage.moon_doze = _doze
	play.stage.watch_letter = true
	letters.leave()
	play.stage.moon_view = Vector3.ZERO
	play.stage.late = 0.0
	play.stage.dim = 1.0
	play.stage.moon.glow = 0.42
	play.stage.moon.shine = 0.9
	play.big = Play.SIZE
	play.focus = null


func _tall() -> bool:
	return size.x < size.y * 1.05


func _moon() -> Vector3:
	var home := Vector3(0.63, 0.30, 0.47) if not _tall() else Vector3(0.34, -0.03, 0.27)
	if _call >= 0.0:
		var u := clampf(_call / CALL, 0.0, 1.0)
		return home.lerp(Vector3(0.0, 0.0, 1.45), u * u * (2.4 * u - 1.4))       # it takes a little run-up first
	return home


## Is this point of the window on the Moon?
func _moon_at(p: Vector2) -> bool:
	var m := _moon()
	return p.distance_to(size * 0.5 + Vector2(m.x * size.x, -m.y * size.y) * 0.5) < m.z * size.y * 0.5 * 0.94


func _point(v: bool) -> void:
	if v == _on_moon:
		return
	_on_moon = v
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if v else Input.CURSOR_ARROW)
	if v:
		Audio.sfx("bell", 0.22, 0.5)


## The Moon comes down to have a word with you.
func call_moon() -> void:
	_call = 0.0
	_point(false)
	Audio.sfx("moon", 0.9)
	Audio.sfx("gust", 0.5, 0.7)
	play.stage.moon.shine = 2.3
	play.stage.moon.glow = 0.8
	for q in letters.all:
		q.v += randf_range(-0.7, 0.7)


func _focus() -> Vector4:
	var a := play.stage.aspect if play.stage.aspect > 0.0 else 1.78
	var d := maxf(ZDIST, 36.0 / (2.0 * Stage.HALF * a))
	var H := 2.0 * Stage.HALF * d
	var x := play.held.x if play.mode == Play.Mode.OFF else play._anchor.x
	var g := play.gen.ground(x)
	return Vector4(x + H * a * (0.23 if not _tall() else 0.16), g + H * (0.375 if not _tall() else 0.225), d, 0.02)


func _layout() -> void:
	var s := size
	var f := _focus()
	var a := s.x / maxf(s.y, 1.0)
	var hh := (f.z - Lettering.Z) * Stage.HALF
	var hw := hh * a
	var cy := f.y - Lettering.Z * tan(0.02)
	if not _tall():
		var box := Rect2(f.x - hw * 0.93, cy - hh * 0.10, hw * 1.36, hh * 0.98)
		letters.arrange(box, true, cy + hh)
	else:
		var box := Rect2(f.x - hw * 0.92, cy + hh * 0.36, hw * 1.84, hh * 0.52)
		letters.arrange(box, true, cy + hh)
	go.size = Vector2(400, 140) if not _tall() else Vector2(minf(s.x - 120.0, 560.0), 170)
	var n := small.size()
	if _tall():
		go.position = Vector2((s.x - go.size.x) * 0.5, s.y - 480.0)
		var gap := minf(136.0, (s.x - 80.0) / n)
		for i in n:
			small[i].position = Vector2(s.x * 0.5 + (i - (n - 1) * 0.5) * gap - 48.0, s.y - 260.0)
		bye.position = Vector2((s.x - bye.size.x) * 0.5, s.y - 122.0)
	else:
		go.position = Vector2(s.x - go.size.x - 70.0, s.y - go.size.y - 146.0)
		bye.position = Vector2(go.position.x + (go.size.x - bye.size.x) * 0.5, s.y - 112.0)
	small[2].visible = Game.d.unlocked > 0
	if not _tall():
		var shown := small.filter(func(b: Btn) -> bool: return b.visible)
		n = shown.size()
		# in a narrow window they move closer together rather than over the letter's nose
		var nose := s.x * 0.27 + 0.075 * s.y
		var gap := clampf((go.position.x - 28.0 - nose) / n, 100.0, 122.0)
		for i in n:
			(shown[i] as Btn).position = Vector2(go.position.x - 28.0 - (n - i) * gap, go.position.y + 28.0)
	elif not small[2].visible:
		var gap := minf(136.0, (s.x - 80.0) / n)
		for i in n:
			small[i].position.x += gap * (0.5 if i < 2 else -0.5)


func _wall(px: Vector2) -> Vector2:
	var cam := play.stage.cam
	var o := cam.project_ray_origin(px)
	var n := cam.project_ray_normal(px)
	var t := (Lettering.Z - o.z) / n.z
	return Vector2(o.x + n.x * t, o.y + n.y * t)


func _unhandled_input(e: InputEvent) -> void:
	if not on or covered:
		return
	if _call >= 0.0:
		return
	if e is InputEventMouseMotion:
		if e.relative.length() > 1.0:
			idle = 0.0
		_was = e.position
		var i := letters.at(_wall(e.position))
		_point(i < 0 and _t > 1.2 and play.mode != Play.Mode.HELD and _moon_at(e.position))
		if i != letters.hot:
			letters.hot = i
			if i >= 0:
				letters.all[i].v += clampf(e.relative.x * 0.012, -0.5, 0.5)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		idle = 0.0
		var i := letters.at(_wall(e.position))
		if i >= 0 and play.mode != Play.Mode.HELD:
			letters.ring(i)
			var q := letters.all[i]
			play.fx.burst(Vector3(q.home.x, q.home.y - 4.0 * letters.s, Lettering.Z + 1.5), Color("ffe08a"), 7, 7.0)
			get_viewport().set_input_as_handled()
		elif i < 0 and _t > 1.2 and play.mode != Play.Mode.HELD and _moon_at(e.position):
			_was = e.position
			get_viewport().set_input_as_handled()
			want.emit("night")
	elif e is InputEventKey and e.pressed:
		idle = 0.0
		if not e.echo and (e.is_action("skip") and not e.is_action("pause")):
			get_viewport().set_input_as_handled()
			play_pressed.emit()


func _rung(i: int) -> void:
	_heard.append(i)
	while _heard.size() > TUNE.size():
		_heard.pop_front()
	if _heard == TUNE and not Game.d.album.has("tune"):
		Game.award("tune")
		Game.find_paper("sheet")
		for q in letters.all:
			q.v += 1.4 * (1.0 if q.i % 2 else -1.0)
			q.lit = 1.0
			play.fx.confetti(Vector3(q.home.x, q.home.y - 3.0, Lettering.Z + 1.5), 10, 9.0)
		for k in 8:
			await get_tree().create_timer(0.11).timeout
			letters.all[k].lit = 1.0
			Audio.sfx("bell", 0.6, pow(2.0, Lettering.SCALE[k] / 12.0), 0.0)


func _process(dt: float) -> void:
	_dim = move_toward(_dim, 1.0 if on and not covered else 0.0, dt * 3.5)
	visible = _dim > 0.001 or on
	if letters.is_inside_tree():
		letters.tick(dt)
	if not visible:
		return
	_t += dt
	if _call >= 0.0:
		_call += dt
	if on:
		_awake = move_toward(_awake, 1.0 if _on_moon or _call >= 0.0 else 0.0, dt * (3.5 if _on_moon or _call >= 0.0 else 0.8))
		play.stage.moon_doze = lerpf(_doze, 0.0, _awake)
		play.stage.watch_letter = _awake < 0.5
		if _awake >= 0.5:
			var m := _moon()
			play.stage.moon.gaze = ((_was - size * 0.5 - Vector2(m.x * size.x, -m.y * size.y) * 0.5) * Vector2(1, -1) / (m.z * size.y * 0.5)).limit_length(1.0) if _call < 0.0 else Vector2.ZERO
		_layout()
		play.focus = _focus()
		play.stage.moon_view = _moon()
		play.stage.moon_near = _focus().z + 13.0          # always behind the letters, whatever the window does
	var show_ := Ui.ease_out(clampf((_t - 0.9) * 1.6, 0.0, 1.0)) * _dim
	go.modulate.a = show_
	go.pull = 1.0 if _t > 3.0 else 0.0
	bye.modulate.a = show_
	for b in small:
		b.modulate.a = show_
		b.pull = 0.0
	small[0].pull = 1.0 if Game.news("album:") + Game.news("charm:") + Game.news("letter:") + Game.news("crane:") > 0 else 0.0
	small[1].pull = 1.0 if Game.news("paper:") > 0 else 0.0
	_hint = move_toward(_hint, 1.0 if on and not covered and play.mode == Play.Mode.READY and _t > 2.0 and not asleep else 0.0, dt * 3.0)
	if on and not covered:
		idle += dt
		if idle > 28.0 and not asleep:
			asleep = true
			Game.award("nap")
		elif idle < 1.0:
			asleep = false
	if gift and on:
		_fall(dt)
	_sleep(dt)
	queue_redraw()


## Late December: it snows the holes from a hole punch, and a sheet of gift wrap lies under the tree.
func _fall(dt: float) -> void:
	if _t > 2.5 and not covered and Game.d.throws_total >= 3:      # not before somebody knows what papers are for
		Game.find_paper("gift")
	_snow += dt * 26.0
	var c := play.camera_now()
	var hw := play.stage.half_width_at(0.0)
	while _snow > 1.0:
		_snow -= 1.0
		var z := randf_range(-16.0, 9.0)
		play.fx.put(Fx.PUFF if randf() < 0.3 else Fx.SEED, Vector3(c.x + randf_range(-1.1, 1.2) * hw, c.y + c.z * 0.30, z), Vector3(randf_range(-1.6, 0.4), randf_range(-3.4, -2.2), 0), randf_range(0.10, 0.22), 9.0, Color("fbfaf5"), 0.15, 0.0, 0.0, randf_range(-1, 1))


func _sleep(dt: float) -> void:
	if asleep and on:
		if _zs.is_empty() or _zs[-1].t > 0.9:
			_zs.append({"t": 0.0, "side": randf_range(-1, 1)})
	for i in range(_zs.size() - 1, -1, -1):
		_zs[i].t += dt
		if _zs[i].t > 3.4:
			_zs.remove_at(i)


func _draw() -> void:
	if play == null or play.stage == null:
		return
	var here := play.on_screen(play.held)
	for z in _zs:
		var u: float = z.t / 3.4
		var p := here + Vector2(50.0 + 90.0 * u + 26.0 * sin(u * 7.0 + z.side), -40.0 - 210.0 * u)
		Ui.say(self, Ui.BIG, "z", p, int(34 + 46 * u), Color(1, 1, 1, (1.0 - u) * minf(u * 6.0, 1.0)), 0.5, 10, Color(0.07, 0.05, 0.16, 0.8 * (1.0 - u)))
	if _hint > 0.0:
		var t := "or just throw it"
		var a := _hint * _dim
		var w := Ui.width(Ui.HAND, t, 44)
		var c := here + Vector2(-70.0 - w, 128.0)
		var back := 1.0
		if _tall():                                   # above the letter, the button is right below it
			c = here + Vector2(-60.0, -150.0)
		c = Vector2(maxf(c.x, 24.0), minf(c.y, size.y - 38.0))
		Ui.aside(self, Ui.HAND, t, c, 44, Color(1.0, 0.97, 0.88), 0.0, a)
		# a small arrow, drawn by hand
		var pts := PackedVector2Array()
		for i in 13:
			var u := i / 12.0
			if _tall():
				pts.append(c + Vector2(40.0, 30.0) + Vector2(-26.0 * sin(u * PI * 0.8), 66.0 * u))
			else:
				pts.append(c + Vector2(w + 14.0, 4.0) + Vector2(54.0 * u, -52.0 * u * u) * back)
		draw_polyline(pts, Color(0.07, 0.05, 0.16, 0.8 * a), 11.0, true)
		draw_polyline(pts, Color(1.0, 0.97, 0.88, a), 5.0, true)
		var e := pts[-1]
		for q: Vector2 in ([Vector2(-22, 6), Vector2(2, 24)] if not _tall() else [Vector2(-23, -8), Vector2(9, -24)]):
			draw_line(e, e + q, Color(1.0, 0.97, 0.88, a), 5.0, true)
