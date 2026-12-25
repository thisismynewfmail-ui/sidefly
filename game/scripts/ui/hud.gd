class_name Hud
extends Control
## What you see while throwing and flying: how far, how much, how close to the next district. Everything else only shows
## up when it matters.

signal pause_pressed

const EDGE := 34.0

var play: Play
var show_ := 0.0                         ## 0 hidden, 1 there
var want := false
var modest := false                      ## only the purse: the landing sign tells the rest
var pause_btn: Btn
var kick_btn: Btn
var burn_btn: Btn
var hint := ""                           ## one line at the bottom, in the child's hand
var purse := 0.0                         ## coins of this flight, counting up
var balance := 0.0
var owed := 0                            ## earned, but still on its way to the purse
var purse_at := Vector2.ZERO             ## where coins fly to
var flock_at := Vector2.ZERO             ## and cranes
var flock_owed := 0                      ## cranes still on their way to the counter

var _coin_t := 0.0
var _streak_t := 0.0
var _keys := 0.0                      ## W and S beside the letter, until both have been tried
var _hint := 0.0
var _hint_text := ""
var _fly := 0.0                          ## 1 in the air
var _modest := 0.0
var _dist := 0.0
var _best_t := 0.0
var _beaten := false
var _floats: Array[Dictionary] = []
var _t := 0.0
var _timers: Array[Dictionary] = []      ## what is running: id, left, max
var _bird_t := 0.0
var _flock_in := 0.0
var _from := 0.0                         ## the rail has room from here
var _to := 0.0                           ## to here


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	pause_btn = Btn.make_round("pause", 74.0, Pal.BLUE)
	pause_btn.focus_mode = Control.FOCUS_NONE
	pause_btn.pressed.connect(func() -> void: pause_pressed.emit())
	add_child(pause_btn)
	kick_btn = Btn.make_round("", 150.0, Pal.RED)
	kick_btn.pic = "up_band"
	kick_btn.sound = ""
	kick_btn.eager = true
	kick_btn.focus_mode = Control.FOCUS_NONE
	kick_btn.pressed.connect(func() -> void: play.kick())
	add_child(kick_btn)
	burn_btn = Btn.make_round("", 150.0, Color("e8702e"))
	burn_btn.pic = "up_rocket"
	burn_btn.sound = ""
	burn_btn.eager = true
	burn_btn.focus_mode = Control.FOCUS_NONE
	add_child(burn_btn)
	kick_btn.visible = false
	burn_btn.visible = false


func flight_started() -> void:
	purse = 0.0
	_beaten = false
	_best_t = 0.0
	_timers.clear()


## A word that pops up at a place in the world.
func shout(text: String, at: Vector2, col := Pal.PAPER, size := 58) -> void:
	_floats.append({"text": text, "at": at, "col": col, "size": size, "t": 0.0, "a": randf_range(-0.10, 0.06)})


func on_event(e: Dictionary) -> void:
	var s := play.session
	var here := Vector2(s.view_x(), s.view_y())
	match e.kind:
		&"coin":
			_coin_t = 1.0
			if int(e.streak) > 0 and int(e.streak) % 10 == 0:
				_streak_t = 1.0
				shout("%d in a row" % int(e.streak), here + Vector2(0, 5), Color("ffd76a"), 50)
		&"parcel": shout("+" + Ui.num(int(e.value)), here + Vector2(0, 4), Color("ffd76a"), 76)
		&"loop": shout(["Loop!", "Double loop!", "Triple loop!"][mini(int(e.n), 3) - 1] if int(e.n) < 4 else "%d loops!" % int(e.n), here + Vector2(0, 5), Pal.PAPER, 72)
		&"wave":
			shout("Surf it!" if int(e.n) < 2 else "Wave %d!" % int(e.n), here + Vector2(0, 5), Color("7df0d8"), 64)
		&"surf": pass
		&"bounce": shout("Boing", here + Vector2(0, 4), Color("ffb0cc"), 54)
		&"rescue": shout("Caught!", here + Vector2(0, 5), Color("7df0d8"), 60)
		&"star": shout("%d / 5" % (int(e.n) + 1), Vector2(e.x, e.y + 2.5), Color("ffe79a"), 46)
		&"bird":
			_bird_t = 1.0
			if int(e.n) == 1 or int(e.n) % 3 == 0:
				shout("a crane!" if int(e.n) == 1 else "%d cranes" % int(e.n), here + Vector2(0, 5), Color("d9c2ff"), 52)
		&"snap":
			if e.ok:
				shout("Doubled!" if int(e.value) <= 0 else "Doubled! +%s" % Ui.num(int(e.value)), Vector2(e.x + 9.0, e.y + 5.5), Color("ffd76a"), 80)
			else:
				shout("Chomp!" if int(e.value) <= 0 else "Chomp! -%s" % Ui.num(int(e.value)), Vector2(e.x + 7.0, e.y + 5.5), Color("ff8a78"), 76)
		&"loft":
			var up := Vector2(e.x + 2.0, e.y - 9.5)
			match e.what:
				&"lamp": shout("Oops.", up, Pal.PAPER, 76)
				&"stars": shout("+" + Ui.num(int(e.value)), up, Color("ffd76a"), 76)
				&"fan": shout("Whoosh!", up, Color("7df0d8"), 68)
				&"can": shout("Paper rain!", up, Color("9fd0ff"), 64)
		&"hand": shout("What did the sign say?!" if s.broke else "Psst! Back in the picture!", here + Vector2(2, -13), Color("ffe2a8"), 58)
		&"flick": shout("And... action!", here + Vector2(8, -12), Color("ffd76a"), 66)
		&"torii": shout("%d / 7" % int(e.n), here + Vector2(0, 5), Color("ff9c8a"), 54)


func _process(dt: float) -> void:
	_t += dt
	show_ = move_toward(show_, 1.0 if want else 0.0, dt * 3.6)
	visible = show_ > 0.001
	if not visible or play == null or play.session == null:
		return
	var s := play.session
	_modest = move_toward(_modest, 1.0 if modest else 0.0, dt * 4.0)
	_fly = move_toward(_fly, 1.0 if play.mode == Play.Mode.FLIGHT or play.mode == Play.Mode.STILL else 0.0, dt * 4.0)
	purse = lerpf(purse, float(s.coins), 1.0 - exp(-dt * 12.0))
	if absf(purse - s.coins) < 0.6: purse = s.coins
	var have := maxi(Game.coins() - owed, 0)
	balance = lerpf(balance, float(have), 1.0 - exp(-dt * 9.0))
	if absf(balance - have) < 0.6: balance = have
	_coin_t = move_toward(_coin_t, 0.0, dt * 5.0)
	_streak_t = move_toward(_streak_t, 0.0, dt * 2.0)
	_best_t = move_toward(_best_t, 0.0, dt * 0.5)
	_bird_t = move_toward(_bird_t, 0.0, dt * 3.5)
	_flock_in = move_toward(_flock_in, 1.0 if Game.d.flock_total > 0 or s.flock > 0 else 0.0, dt * 4.0)
	_teach(s, dt)
	if play.mode == Play.Mode.FLIGHT:
		_dist = s.distance()
		if not _beaten and Game.d.best > 30.0 and _dist > Game.d.best:
			_beaten = true
			_best_t = 1.0
			Audio.sfx("award", 0.6)
	elif play.mode == Play.Mode.READY or play.mode == Play.Mode.HELD:
		_dist = 0.0
	if hint != _hint_text:
		_hint = move_toward(_hint, 0.0, dt * 6.0)
		if _hint <= 0.0:
			_hint_text = hint
	else:
		_hint = move_toward(_hint, 1.0 if hint != "" else 0.0, dt * 4.0)
	_read_timers(s)
	_room(dt)
	for i in range(_floats.size() - 1, -1, -1):
		_floats[i].t += dt
		if _floats[i].t > 1.25:
			_floats.remove_at(i)
	_buttons(s)
	queue_redraw()


func _buttons(s: FlightSession) -> void:
	var w := size.x
	pause_btn.position = Vector2(w - EDGE - 74.0, EDGE - 4.0 - (1.0 - show_) * 160.0)
	var air := play.mode == Play.Mode.FLIGHT and play.touch
	kick_btn.visible = air and s.stats.kicks > 0
	burn_btn.visible = air and s.stats.fuel > 0.0
	kick_btn.position = size - Vector2(210, 230)
	burn_btn.position = size - Vector2(210 + (180 if kick_btn.visible else 0), 230)
	play.touch_burn = burn_btn.visible and burn_btn._held
	if kick_btn.visible:
		kick_btn.parts = s.stats.kicks
		kick_btn.gauge = float(s.kicks) / float(s.stats.kicks)
		if kick_btn.enabled != (s.kicks > 0):
			kick_btn.set_enabled(s.kicks > 0)
	if burn_btn.visible:
		burn_btn.gauge = clampf(s.fuel / maxf(s.stats.fuel * s.stats.burn_life, 0.01), 0.0, 1.0)
		if burn_btn.enabled != (s.fuel > 0.0):
			burn_btn.set_enabled(s.fuel > 0.0)


const TIMED := [["t_double", "pw_headline"], ["t_magnet", "pw_magnet"], ["t_cranes", "pw_cranes"], ["t_lantern", "pw_lantern"], ["t_bolt", "pw_bolt"], ["t_comet", "pw_comet"], ["t_cracker", "pw_cracker"], ["t_kite", "pw_kite"], ["t_tail", "up_comet"]]

func _read_timers(s: FlightSession) -> void:
	for q: Array in TIMED:
		var left: float = s.get(q[0])
		var found: Dictionary = {}
		for r in _timers:
			if r.id == q[1]:
				found = r
		if left > 0.05 and play.mode == Play.Mode.FLIGHT:
			if found.is_empty():
				_timers.append({"id": q[1], "left": left, "max": left, "in": 0.0})
			else:
				found.left = left
				found.max = maxf(found.max, left)
		elif not found.is_empty():
			_timers.erase(found)
	for r in _timers:
		r["in"] = minf(r["in"] + 0.09, 1.0)


func _draw() -> void:
	if play == null or play.session == null:
		return
	var w := size.x
	var h := size.y
	var s := play.session
	var up := -170.0 * (1.0 - Ui.ease_out(show_))
	var back := up - 200.0 * Ui.ease_io(_modest)
	if _modest < 1.0:
		_rail(w, back)
		_left(back, s)
		_slips(back)
	_right(w, up, s)
	_tools(h, s)
	_near_plane(s)
	for f in _floats:
		var a := minf(f.t * 5.0, 1.0)
		var p := play.on_screen(f.at) + Vector2(0, -60.0 * Ui.ease_out(f.t / 1.25))
		p.x = clampf(p.x, 180.0, w - 180.0)
		p.y = clampf(p.y, 190.0, h - 80.0)
		var c: Color = f.col
		var fade := 1.0 - smoothstep(0.85, 1.25, f.t)
		draw_set_transform(p, f.a, Vector2.ONE * Ui.pop(a))
		Ui.say(self, Ui.BIG, f.text, Vector2.ZERO, f.size, Color(c, fade), 0.5, int(f.size * 0.26), Color(0.07, 0.05, 0.16, fade * 0.95), Vector2(0, 6), Color(0, 0, 0, 0.35 * fade))
		draw_set_transform(Vector2.ZERO)
	if _hint > 0.0 and _hint_text != "":
		var fs := 46
		var tw := Ui.width(Ui.HAND, _hint_text, fs) + 90.0
		var at := Vector2(w * 0.5, h - (74.0 if w > h else 52.0) + 150.0 * (1.0 - Ui.ease_out(_hint)))
		var letter := play.on_screen(play._anchor)                    # where it was taken from: the strip does not run after the hand
		if letter.y > h - 260.0:                                      # the hand that shows how starts here: leave it room
			at.x = clampf(letter.x + 110.0 + tw * 0.5, w * 0.5, maxf(w * 0.5, w - tw * 0.5 - 24.0))
		var r := Rect2(at.x - tw * 0.5, at.y - 36, tw, 72)
		Ui.shadow(self, r, Vector2(6, 12), 0.45, 0.5)
		Ui.nine(self, "paper", r, Color.WHITE, 0.8)
		Ui.say(self, Ui.HAND, _hint_text, r.get_center(), fs, Pal.INK, 0.5)


# --- the way to the next district ------------------------------------------------------------------------------------------------------

func _narrow() -> bool:
	return size.x < 1300.0


## What hangs left and right of the rail grows with every digit; the rail gives way, gently.
func _room(dt: float) -> void:
	var far := Ui.width(Ui.BIG, str(maxi(0, floori(_dist))), 104) + 76.0
	var a := EDGE + lerpf(268.0, maxf(far, 200.0), Ui.ease_io(_fly))
	var b := (flock_at.x if _flock_in > 0.01 and not _narrow() else purse_at.x) - 46.0
	if purse_at.x <= 0.0:
		b = size.x - 460.0
	var f := 1.0 - exp(-dt * 9.0) if _to > 0.0 else 1.0
	_from = lerpf(_from, a, f)
	_to = lerpf(_to, b, f)


func _rail(w: float, up: float) -> void:
	var len_ := clampf(w * 0.34, 360.0, 700.0)
	var y := EDGE + 26.0 + up
	var x0 := w * 0.5 - len_ * 0.5
	if _narrow():                                          # held upright: a row of its own, from edge to edge
		x0 = EDGE + 24.0
		len_ = w - 2.0 * x0
		y += lerpf(114.0, 160.0, Ui.ease_io(_fly))
	else:
		var x1 := minf(x0 + len_, _to - 48.0)
		x0 = maxf(x0, _from + 48.0)
		len_ = maxf(x1 - x0, 240.0)
	var wi := play.world
	var def := Worlds.get_def(wi)
	var x := play.session.world_x()
	var name_ := String(def.name)
	if wi == Worlds.ENDLESS:
		var mid := x0 + len_ * 0.5
		Ui.aside(self, Ui.BOLD, name_, Vector2(mid, y - 6), 34, Pal.PAPER, 0.5)
		Ui.aside(self, Ui.TEXT, "%s m from the map's edge" % Ui.num(int(x)), Vector2(mid, y + 28), 28, Pal.PAPER, 0.5)
		return
	var L := float(def.length)
	var f := clampf(x / L, 0.0, 1.0)
	var r := Rect2(x0 - 24, y - 22, len_ + 48, 44)
	Ui.shadow(self, r, Vector2(6, 12), 0.45, 0.45)
	Ui.nine(self, "rail", r)
	Ui.tube(self, Vector2(x0, y), Vector2(x0 + len_, y), 9.0, Color("36c6ff"), f, 0.8 + 0.2 * Audio.beat.x)
	for b in Game.beacons(wi):                                     # where a little bird has been
		var q := Vector2(x0 + len_ * clampf(float(b[1]) / L, 0.0, 1.0), y)
		var done := 0.35 if float(b[1]) < x - 20.0 else 1.0
		Ui.glow(self, q, 46.0 + 8.0 * sin(_t * 3.2), Color("a56bff"), 0.75 * done)
		Ui.pic(self, "crane", q + Vector2(0, -3.0 + 2.0 * sin(_t * 3.2 + 1.0)), 36.0, Color(1, 1, 1, done))
	var p := Vector2(x0 + len_ * f, y)
	Ui.pic(self, "plane_" + String(Game.d.paper), p + Vector2(0, -4 + 2.5 * sin(_t * 3.0)), 74.0)
	Ui.pic(self, "g_letter" if wi < 5 else "g_star", Vector2(x0 + len_ + 4, y), 34.0, Color("ffd76a"))
	var left := maxi(0, ceili(L - x))
	var togo := "%s m to go" % Ui.num(left)
	var spare := len_ - 28.0 - Ui.width(Ui.BOLD, name_, 28)
	if spare < Ui.width(Ui.TEXT, togo, 28):                        # little room: fewer words, not smaller ones
		togo = "%s m" % Ui.num(left)
	Ui.aside(self, Ui.TEXT, togo, Vector2(x0 + len_ + 6, y + 46), 28, Pal.PAPER, 1.0)
	if spare >= Ui.width(Ui.TEXT, togo, 28):
		Ui.aside(self, Ui.BOLD, name_, Vector2(x0 - 6, y + 46), 28, Pal.PAPER)


# --- how far, how many throws ------------------------------------------------------------------------------------------------------------------

func _left(up: float, _s: FlightSession) -> void:
	var y := EDGE + up
	var a := Ui.ease_io(_fly)
	if a > 0.01:
		var txt := str(maxi(0, floori(_dist)))
		var pop_ := 1.0 + 0.10 * _best_t
		draw_set_transform(Vector2(EDGE, y + 46 - 220.0 * (1.0 - a)), 0.0, Vector2.ONE * pop_)
		var c := Pal.PAPER.lerp(Color("ffd76a"), 1.0 if _beaten else 0.0)
		var tw := Ui.say(self, Ui.BIG, txt, Vector2.ZERO, 104, c, 0.0, 20, Color(0.07, 0.05, 0.16), Vector2(0, 7), Color(0, 0, 0, 0.35))
		Ui.say(self, Ui.BIG, "m", Vector2(tw + 12, 14), 52, c, 0.0, 14, Color(0.07, 0.05, 0.16), Vector2(0, 5), Color(0, 0, 0, 0.35))
		draw_set_transform(Vector2(0, -220.0 * (1.0 - a)))
		if Game.d.best > 1.0:
			var b := "new best!" if _beaten else "best %s m" % Ui.num(int(Game.d.best))
			Ui.aside(self, Ui.TEXT, b, Vector2(EDGE + 4, y + 118), 32, Color("ffd76a") if _beaten else Pal.PAPER)
		draw_set_transform(Vector2.ZERO)
	if a < 0.99:
		# three bulbs: throws until the workshop opens
		var n: int = Game.d.round
		var r := Rect2(EDGE, y - 260.0 * a - 2.0, 268, 84)
		Ui.shadow(self, r, Vector2(6, 14), 0.45, 0.5)
		Ui.nine(self, "plate", r, Color.WHITE, 0.9)
		for i in 3:
			var c := Vector2(r.position.x + 46 + i * 58, r.position.y + r.size.y * 0.5)
			var on := i < n
			if on:
				Ui.glow(self, c, 52.0, Color("ffb640"), 0.55 + 0.15 * sin(_t * 3.0 + i))
			Ui.pic(self, "bulb_on" if on else "bulb_off", c, 46.0)
		var g := Vector2(r.end.x - 48, r.position.y + r.size.y * 0.5)
		if n >= 2:
			Ui.glow(self, g, 56.0 + 6.0 * sin(_t * 4.0), Pal.RED, 0.6)
		Ui.pic(self, "g_wrench", g, 46.0, Pal.PAPER if n >= 2 else Color(1, 1, 1, 0.55), 0.15 * sin(_t * 4.0) if n >= 2 else 0.0)


# --- money and what is running --------------------------------------------------------------------------------------------------------------------

func _right(w: float, up: float, s: FlightSession) -> void:
	var y := EDGE + 34.0 + up
	var x := w - EDGE - 96.0
	var txt := Ui.short(roundi(balance))
	var fw := Ui.width(Ui.BIG, txt, 48) + 48 * 1.18
	var r := Rect2(x - fw - 40, y - 38, fw + 40, 76)
	Ui.shadow(self, r, Vector2(6, 14), 0.45, 0.5)
	Ui.nine(self, "plate", r, Color.WHITE, 0.9)
	Ui.money(self, txt, Vector2(r.end.x - 20, y), 48, Color("ffd76a"), 1.0, Game.level("foil") > 0)
	purse_at = Vector2(r.position.x + 44, y)
	_cranes(r, w, s)
	if _fly > 0.01 and purse >= 1.0 and _modest < 1.0:
		var fade := _fly * (1.0 - _modest)
		var k := 1.0 + 0.16 * _coin_t
		draw_set_transform(Vector2(x - 20, y + 74), 0.0, Vector2.ONE * k)
		Ui.say(self, Ui.BIG, "+" + Ui.num(roundi(purse)), Vector2.ZERO, 50, Color("ffd76a", fade), 1.0, 13, Color(0.07, 0.05, 0.16, fade), Vector2(0, 5), Color(0, 0, 0, 0.3 * fade))
		draw_set_transform(Vector2.ZERO)
	if s.streak >= 4 and play.mode == Play.Mode.FLIGHT:
		var mult := minf(1.0 + s.stats.streak_gain * s.streak, s.stats.streak_cap)
		var line := "%d streak" % s.streak + ("  x%.2f" % mult if mult > 1.0 else "")
		Ui.aside(self, Ui.BOLD, line, Vector2(x - 18, y + 122), 32 + int(6.0 * _streak_t), Pal.PAPER, 1.0)
		var fw2 := 150.0 * clampf(s.t_streak / s.stats.streak_time, 0.0, 1.0)
		draw_line(Vector2(x - 20 - fw2, y + 148), Vector2(x - 20, y + 148), Color("ffd76a"), 5.0, true)
	for i in _timers.size():
		var q := _timers[i]
		var c := Vector2(w - EDGE - 40, y + 118 + i * 98)
		var k := Ui.pop(q["in"])
		draw_circle(c + Vector2(3, 8), 40.0 * k, Color(0, 0, 0, 0.28))
		draw_circle(c, 40.0 * k, Color("1d2348"))
		draw_arc(c, 37.0 * k, 0, TAU, 40, Color(1, 1, 1, 0.12), 6.0, true)
		draw_arc(c, 37.0 * k, -PI * 0.5, -PI * 0.5 + TAU * clampf(q.left / q.max, 0.0, 1.0), 40, Color("7df0d8") if q.left > 1.2 or fmod(_t, 0.3) < 0.15 else Pal.RED, 6.0, true)
		Ui.pic(self, q.id, c, 62.0 * k)


## Cranes: in the pocket, and behind you. The ones that follow only count when they are home.
func _cranes(purse_r: Rect2, w: float, s: FlightSession) -> void:
	var a := Ui.pop(_flock_in)
	if a <= 0.01:
		return
	var air := s.flock if play.mode == Play.Mode.FLIGHT else 0
	var corner := Vector2(purse_r.position.x - 18.0, purse_r.position.y)
	if _narrow():                                          # no room beside the purse: under it, and under the rail
		corner = Vector2(purse_r.end.x, purse_r.end.y + lerpf(136.0, 182.0, Ui.ease_io(_fly)))
	flock_at = crane_plate(self, corner, maxi(Game.d.flock - flock_owed, 0), air, _bird_t, a)


## Cranes on a plate; corner is its upper right one. Returns where the crane on it sits.
static func crane_plate(ci: CanvasItem, corner: Vector2, have_: int, air := 0, bump := 0.0, a := 1.0) -> Vector2:
	var have := str(have_)
	var plus := " +%d" % air if air > 0 else ""
	var fw := Ui.width(Ui.BIG, have, 44)
	var pw := Ui.width(Ui.BIG, plus, 38) if air > 0 else 0.0
	var r := Rect2(0, 0, fw + pw + 104.0, 76)
	r.position = corner - Vector2(r.size.x, 0)
	var c := r.get_center()
	ci.draw_set_transform(c, 0.0, Vector2.ONE * a * (1.0 + 0.10 * bump))
	r.position -= c
	Ui.shadow(ci, r, Vector2(6, 14), 0.45, 0.5)
	Ui.nine(ci, "plate", r, Color.WHITE, 0.9)
	var at := Vector2(r.position.x + 46, r.position.y + 37)
	Ui.glow(ci, at, 46.0 + 30.0 * bump, Color("a06cff"), 0.35 + 0.5 * bump)
	Ui.pic(ci, "crane", at, 62.0 + 10.0 * bump, Color.WHITE, -0.25 * sin(bump * 9.0) * bump)
	Ui.say(ci, Ui.BIG, have, Vector2(r.position.x + 84, at.y + 1), 44, Color("e9dcff"), 0.0, 0, Color.BLACK, Vector2(0, 3), Color(0.05, 0.02, 0.1, 0.6))
	if air > 0:
		Ui.say(ci, Ui.BIG, plus, Vector2(r.position.x + 84 + fw, at.y + 1), 38, Color("b48cff"), 0.0, 0, Color.BLACK, Vector2(0, 3), Color(0.05, 0.02, 0.1, 0.6))
	ci.draw_set_transform(Vector2.ZERO)
	return at + c


## One of them sat down in the counter.
func bird_in(n: int) -> void:
	flock_owed = maxi(flock_owed - n, 0)
	_bird_t = 1.0
	_chirps += 1
	Audio.note("chirp", _chirps, 0.6, play.world)

var _chirps := 0


## Fortunes that are running: little paper slips under the bulbs, while the letter waits.
func _slips(up: float) -> void:
	var a := (1.0 - Ui.ease_io(_fly)) * (1.0 - _modest)
	if a <= 0.01:
		return
	var y := EDGE + (104.0 if not _narrow() else 222.0) + up
	for id: String in Game.d.fortunes:
		slip(self, id, "%d throw%s" % [int(Game.d.fortunes[id]), "" if int(Game.d.fortunes[id]) == 1 else "s"], Vector2(EDGE - 420.0 * (1.0 - a), y), 1.0)
		y += 72.0


## A slip of paper with what was foretold. at: its upper left corner. Returns its width.
static func slip(ci: CanvasItem, id: String, text: String, at: Vector2, k := 1.0) -> float:
	var f := Fortunes.get_def(id)
	if f.is_empty():
		return 0.0
	var name_ := String(f.name)
	var w := (maxf(Ui.width(Ui.BOLD, name_, int(27 * k)), Ui.width(Ui.TEXT, text, int(24 * k))) + 92.0 * k)
	var r := Rect2(at, Vector2(w, 62.0 * k))
	Ui.shadow(ci, r, Vector2(4, 9) * k, 0.4, 0.35)
	Ui.nine(ci, "paper", r, Color.WHITE, 0.6 * k)
	Ui.pic(ci, String(f.pic), Vector2(at.x + 38.0 * k, at.y + 31.0 * k), 56.0 * k)
	Ui.say(ci, Ui.BOLD, name_, Vector2(at.x + 74.0 * k, at.y + 21.0 * k), int(27 * k), Pal.INK)
	Ui.say(ci, Ui.TEXT, text, Vector2(at.x + 74.0 * k, at.y + 44.0 * k), int(24 * k), Pal.VIOLET_DARK)
	return w


# --- things you can use in the air ------------------------------------------------------------------------------------------------------------------

func _tools(h: float, s: FlightSession) -> void:
	if play.touch or s.stats.kicks == 0 and s.stats.fuel <= 0.0:
		return
	var a := Ui.ease_io(_fly) * show_
	if a <= 0.01:
		return
	var y := h - EDGE - 40.0 + 170.0 * (1.0 - a)
	var x := EDGE
	if s.stats.kicks > 0:
		var none := s.kicks <= 0
		x += Ui.key(self, "SPACE", Vector2(x, y), 62.0, 1.0 if Input.is_action_pressed("kick") else 0.0) + 14
		for i in s.stats.kicks:
			Ui.pic(self, "up_band", Vector2(x + 30, y), 60.0, Color.WHITE if i < s.kicks else Color(0.2, 0.18, 0.35, 0.65))
			x += 46
		x += 40
		if none and s.stats.fuel <= 0.0:
			return
	if s.stats.fuel > 0.0:
		x += Ui.key(self, "SHIFT", Vector2(x, y), 62.0, 1.0 if s.burning else 0.0) + 18
		# a match that burns down
		var full := 190.0
		var f := clampf(s.fuel / maxf(s.stats.fuel * s.stats.burn_life, 0.01), 0.0, 1.0)
		var e := x + 20 + full * f
		draw_line(Vector2(x, y + 3), Vector2(x + 20 + full, y + 3), Color(0, 0, 0, 0.25), 13.0, true)
		draw_line(Vector2(e, y), Vector2(x + 20 + full, y), Color(0.16, 0.12, 0.16), 8.0, true)
		draw_line(Vector2(x, y), Vector2(e, y), Color("e9c78c"), 13.0, true)
		draw_line(Vector2(x, y - 3), Vector2(e, y - 3), Color("fbe4b4"), 4.0, true)
		if f > 0.0:
			draw_circle(Vector2(e, y), 11.0, Pal.RED if not s.burning else Color("ffb040"))
			if s.burning:
				Ui.glow(self, Vector2(e + 6, y - 6), 70.0 + 14.0 * sin(_t * 40.0), Color("ffa030"), 0.9)


func _near_plane(s: FlightSession) -> void:
	if play.mode != Play.Mode.FLIGHT:
		return
	var here := play.on_screen(Vector2(s.view_x(), s.view_y()))
	if _keys > 0.01:
		var k := Ui.ease_io(_keys)
		var up := Input.get_action_strength("nose_up")
		var down := Input.get_action_strength("nose_down")
		draw_set_transform(here, 0.0, Vector2.ONE * k)
		if play.touch:
			for i in 2:                                           # slide up, slide down
				var y := (-78.0 if i == 0 else 78.0) + (-8.0 if i == 0 else 8.0) * absf(sin(_t * 3.4))
				var d := -1.0 if i == 0 else 1.0
				draw_colored_polygon(PackedVector2Array([Vector2(0, y + 26.0 * d), Vector2(-24, y - 8.0 * d), Vector2(24, y - 8.0 * d)]), Color(Pal.PAPER, 0.92))
		else:
			if not Game.d.seen.has("used_w"):
				Ui.key(self, "W", Vector2(-27, -92), 54.0, up)
				Ui.aside(self, Ui.TEXT, "nose up", Vector2(40, -92), 28, Pal.PAPER)
			if not Game.d.seen.has("used_s"):
				Ui.key(self, "S", Vector2(-27, 92), 54.0, down)
				Ui.aside(self, Ui.TEXT, "nose down", Vector2(40, 92), 28, Pal.PAPER)
		draw_set_transform(Vector2.ZERO)
	if s.m.height > 34.0 and play.attic < 0.99:
		var t := "%d m up" % roundi(s.m.height)
		var k := 1.0 - smoothstep(0.7, 0.99, play.attic)
		Ui.aside(self, Ui.TEXT, t, here + Vector2(0, 92), 30, Pal.PAPER, 0.5, 0.9 * k)
	if s.stats.compass:
		_compass(s, here)


## The two keys that matter stay beside the letter until they have been used for a moment, each of them.
func _teach(s: FlightSession, dt: float) -> void:
	var want: bool = play.mode == Play.Mode.FLIGHT and s.stats.steer and s.phase == FlightSession.Phase.AIR and not (Game.d.seen.has("used_w") and Game.d.seen.has("used_s"))
	if want and absf(s.stick) > 0.5:
		_used += dt
		if _used > 0.35:
			_used = 0.0
			Game.first_time("used_w" if s.stick > 0.0 else "used_s")
	_keys = move_toward(_keys, 1.0 if want else 0.0, dt * 5.0)

var _used := 0.0


## Points at the nearest secret.
func _compass(s: FlightSession, here: Vector2) -> void:
	var best := 260.0
	var to := Vector2.ZERO
	for it in play.gen.items:
		if it.taken or not (it.kind == &"crane" or it.kind == &"letter" or it.kind == &"charm"):
			continue
		var d := Vector2(it.x - s.view_x(), it.y - s.view_y())
		if d.x > -6.0 and d.length() < best:
			best = d.length()
			to = d
	if to == Vector2.ZERO:
		return
	var a := Vector2(to.x, -to.y).normalized()
	var c := here + a * 120.0
	var q := a.orthogonal()
	draw_colored_polygon(PackedVector2Array([c + a * 26.0, c + q * 13.0, c + a * 5.0, c - q * 13.0]), Pal.VIOLET.lightened(0.25))
	Ui.aside(self, Ui.TEXT, "%d m" % roundi(best), c + a * 52.0, 26, Pal.VIOLET.lightened(0.5), 0.5)
