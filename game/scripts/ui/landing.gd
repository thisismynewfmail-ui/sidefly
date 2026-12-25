class_name Landing
extends Control
## The letter lies still. A sign on chains drops in and counts the metres, a receipt runs out of its slot, the coins jump
## into the purse. Click once to hurry it up, again to go on.

signal finished

const COUNT_AT := 0.34

var hud: Hud
var info := {}
var t := 0.0
var on := false
var sign_: Hang
var slot: Hang
var _count := 0.8                     ## seconds the counting takes
var _shown := 0
var _done_count := false
var _lines: Array = []
var _printed := 0
var _coins: Array[Dictionary] = []
var _paid := false
var _n := 1                           ## how many coins were thrown
var _best_t := -1.0
var _medal_t := -1.0
var _line := ""
var _end := 9.0
var _flash := 0.0
var _out := 0.0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	sign_ = Hang.new()
	sign_.size = Vector2(820, 330)
	sign_.bob = 1.0
	add_child(sign_)
	var face := _Face.new()
	face.of = self
	face.size = sign_.size
	sign_.add_child(face)
	slot = Hang.new()
	slot.part = "plate"
	slot.size = Vector2(440, 62)
	slot.k = 0.8
	add_child(slot)
	var head := _Head.new()
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	head.size = slot.size
	slot.add_child(head)


func open(data: Dictionary, best: bool) -> void:
	info = data
	t = 0.0
	on = true
	visible = true
	_out = 0.0
	_shown = -1
	_done_count = false
	_lines = data.lines.duplicate(true)
	_printed = 0
	_coins.clear()
	_paid = false
	_best_t = -1.0
	_medal_t = -1.0
	_flash = 0.0
	_line = remark(data)
	info.best = best
	_count = clampf(0.45 + 0.16 * log(maxf(float(data.distance), 1.0)), 0.5, 1.5)
	_end = COUNT_AT + _count + 0.25 + (0.9 if data.gate else (0.35 if best else 0.0))
	_layout()
	sign_.come()
	slot.come(0.5)
	Audio.sfx("rest", 0.4)


## The receipt hangs beside the sign, or below it if the window is too narrow for both; then everything shrinks until it fits.
func _layout() -> void:
	var beside := size.x >= 1370.0
	scale = Vector2.ONE * (1.0 if beside else clampf(size.y / (814.0 + 46.0 * _lines.size()), 0.55, 1.0))
	var s := size / scale
	var w := minf(820.0, s.x - 80.0)
	sign_.size = Vector2(w, 330)
	(sign_.get_child(0) as Control).size = sign_.size
	sign_.home = Vector2(minf(s.x * 0.44 - w * 0.5, s.x - 516.0 - w) if beside else (s.x - w) * 0.5, 132.0)
	slot.home = Vector2(s.x - 500.0, 170.0) if beside else Vector2((s.x - slot.size.x) * 0.5, 540.0)


func hurry() -> void:
	if not on:
		return
	if t < _end:
		t = _end
		_printed = _lines.size()
	else:
		close()


func close() -> void:
	if not on:
		return
	on = false
	_pay_now()
	sign_.leave()
	slot.leave()
	finished.emit()


func _pay_now() -> void:
	hud.owed = 0
	_paid = true


func _process(dt: float) -> void:
	if not visible:
		return
	if not on:
		_out += dt
		if _out > 0.5:
			visible = false
		queue_redraw()
		return
	t += dt
	_flash = move_toward(_flash, 0.0, dt * 1.6)
	_layout()
	var d := int(floorf(float(info.distance)))
	var f := clampf((t - COUNT_AT) / _count, 0.0, 1.0)
	var now_ := roundi(d * (1.0 - pow(1.0 - f, 2.6)))
	if t > COUNT_AT and now_ != _shown:
		if now_ > 0:
			Audio.sfx("tick", 0.35, 0.8 + 0.7 * f, 0.045)
		_shown = now_
	if f >= 1.0 and not _done_count:
		_done_count = true
		_shown = d
		_flash = 1.0
		sign_.knock(0.35)
		Audio.sfx("stamp", 0.8)
		if info.best:
			_best_t = -0.22
		if info.gate:
			_medal_t = -0.35
	if _done_count and info.best and _best_t < 1.0:
		var before := _best_t
		_best_t = minf(_best_t + dt, 1.0)
		if before < 0.0 and _best_t >= 0.0:
			Audio.sfx("best", 0.9)
			sign_.knock(-0.55)
			_flash = 1.0
			hud.play.fx.confetti(Vector3(hud.play.stage.plane_at.x, hud.play.stage.plane_at.y + 3.0, 1.0), 60, 13.0)
			Audio.sfx("confetti", 0.7)
			hud.play.stage.shake(0.35)
	if _done_count and info.gate and _medal_t < 1.0:
		var before := _medal_t
		_medal_t = minf(_medal_t + dt, 1.0)
		if before < 0.0 and _medal_t >= 0.0:
			Audio.sfx("award", 0.9)
			sign_.knock(0.6)
			_flash = 1.0
			hud.play.stage.shake(0.5)
	# the receipt
	var want := clampi(floori((t - 0.62) / 0.17), 0, _lines.size())
	if want > _printed:
		_printed = want
		Audio.sfx("print", 0.5, randf_range(0.95, 1.05))
	var all_at := 0.62 + _lines.size() * 0.17 + 0.18
	if not _paid and t > maxf(all_at, minf(_end, COUNT_AT + _count)):
		_paid = true
		_throw_coins()
	for i in range(_coins.size() - 1, -1, -1):
		_coins[i].t += dt / 0.55
		if _coins[i].t >= 1.0:
			_coins.remove_at(i)
			hud.owed = int(float(info.total) * _coins.size() / maxf(_n, 1.0))
			hud._coin_t = 1.0
			Audio.sfx("coin", 0.25, randf_range(1.2, 1.5), 0.04)
	if t > _end + 2.1 + 0.25 * _lines.size():
		close()
	queue_redraw()


func _throw_coins() -> void:
	var n := clampi(int(6 + sqrt(float(info.total)) * 0.6), 6, 26)
	_n = n
	var r := _receipt_rect()
	for i in n:
		_coins.append({"t": -0.028 * i, "from": Vector2(r.position.x + randf_range(60, r.size.x - 60), r.position.y + r.size.y - 60.0), "side": randf_range(-160, 160), "spin": randf_range(-6, 6)})
	Audio.sfx("payout", 0.7)


func _receipt_rect() -> Rect2:
	var s := slot.position + Vector2(24, 34)
	var full := 48.0 + 46.0 * _lines.size() + 92.0
	var f := clampf((t - 0.45) / (0.17 * _lines.size() + 0.4), 0.0, 1.0)
	return Rect2(s.x, s.y, slot.size.x - 48.0, full * Ui.ease_out(f))


func _draw() -> void:
	if slot.visible:
		_receipt()
	for c in _coins:
		if c.t < 0.0:
			continue
		var a: Vector2 = c.from
		var b := hud.purse_at / scale
		var m := (a + b) * 0.5 + Vector2(c.side, -120)
		var u := Ui.ease_io(c.t)
		var p := a.lerp(m, u).lerp(m.lerp(b, u), u)
		Ui.pic(self, "coin_foil" if Game.level("foil") > 0 else "coin", p, 52.0 - 10.0 * u, Color.WHITE, c.spin * c.t)
	if on and t > _end + 0.5:
		Ui.strip(self, Ui.tap("click to go on"), Vector2(size.x * 0.5, size.y - 50.0 - 4.0 * sin(t * 4.0)) / scale, minf((t - _end - 0.5) * 3.0, 1.0))


func _receipt() -> void:
	var r := _receipt_rect()
	if r.size.y < 30.0:
		return
	Ui.shadow(self, r, Vector2(8, 14), 0.4, 0.5)
	var top := r.position.y - 20.0                           # its upper edge stays inside the slot, its lower one behind the zigzag
	Ui.nine(self, "paper", Rect2(r.position.x, top, r.size.x, r.end.y - 34.0 - top), Color.WHITE, 0.8)
	Ui.nine(self, "receipt_end", Rect2(r.position.x, r.end.y - 64.0, r.size.x, 64), Color.WHITE, 1.0)
	var y := r.position.y + 62.0                              # clear of the slot it comes out of
	for i in mini(_printed, _lines.size()):
		if y + 20.0 > r.end.y:
			break
		var l: Dictionary = _lines[i]
		var name_ := String(l.name) + ("  x%d" % int(l.n) if l.has("n") else "")
		Ui.say(self, Ui.TEXT, name_, Vector2(r.position.x + 22, y), 32, Pal.INK, 0.0)
		var v := "+" + Ui.num(int(l.value))
		Ui.say(self, Ui.BOLD, v, Vector2(r.end.x - 22, y), 34, Pal.INK, 1.0)
		var a := Ui.width(Ui.TEXT, name_, 32) + 34.0
		var b := r.size.x - 34.0 - Ui.width(Ui.BOLD, v, 34)
		for x in range(int(a), int(b), 10):
			draw_rect(Rect2(r.position.x + x, y + 9, 3, 3), Color(Pal.INK, 0.35))
		y += 46.0
	if _printed >= _lines.size() and y + 30.0 < r.end.y:
		draw_line(Vector2(r.position.x + 18, y - 12), Vector2(r.end.x - 18, y - 12), Color(Pal.INK, 0.6), 3.0)
		Ui.say(self, Ui.BOLD, "TOTAL", Vector2(r.position.x + 22, y + 24), 36, Pal.INK, 0.0)
		Ui.money(self, Ui.num(int(info.total)), Vector2(r.end.x - 20, y + 24), 44, Color("a8640a"), 1.0, Game.level("foil") > 0)


## Distances, measured by somebody who is seven.
static func remark(d: Dictionary) -> String:
	var m := float(d.distance)
	if d.gate:
		return ["Delivered.", "Signed, sealed, sailed through.", "Right through the letterbox."][randi() % 3]
	if d.left:
		return "Wrong way! (Or is it?)"
	var i := 0
	for q: Array in REMARKS:
		if m < float(q[0]):
			return (q[1] as Array)[randi() % (q[1] as Array).size()]
		i += 1
	return "Further than maths goes."


const REMARKS := [
	[5.0, ["It slipped.", "That one doesn't count. (It counts.)", "Even paper needs to warm up."]],
	[18.0, ["About one bus.", "Further than my bed.", "Four and a half cats, nose to tail."]],
	[40.0, ["Two buses and a bike.", "Past the bins!", "As long as the school corridor."]],
	[75.0, ["Four buses. Four!", "Longer than a blue whale and its cousin.", "Halfway to the shop."]],
	[130.0, ["A whole football pitch.", "The shop! It got to the shop!", "Nobody in my class has done that."]],
	[220.0, ["Twenty buses. I counted.", "Longer than our entire street.", "Past where I'm allowed to go."]],
	[400.0, ["As long as a cruise ship. A big one.", "My brother says that's impossible.", "Taller than any tower, lying down."]],
	[700.0, ["You can't even see the window from there.", "Two and a half thousand cats.", "That's a proper journey."]],
	[1200.0, ["A kilometre! Nearly! Or more!", "The postman would take the van.", "It must be tired."]],
	[2500.0, ["Further than Grandma's.", "I would need a sandwich for that.", "Two hundred buses in a row."]],
	[5000.0, ["That's not a throw, that's a holiday.", "Birds stop for lunch on that route.", "You'd see it from the Moon. Hello, Moon."]],
	[1.0e9, ["The Moon can probably hear it.", "I ran out of buses.", "Maps are getting nervous."]],
]


class _Head extends Control:
	func _draw() -> void:
		Ui.say(self, Ui.BIG, "Pay slip", size * 0.5 + Vector2(0, -2), 31, Color("cfdcff"), 0.5)


class _Face extends Control:
	var of: Landing

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_d: float) -> void:
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var o := of
		var w := size.x
		var h := size.y
		var r := Rect2(36, 34, w - 72, h - 74)
		Ui.nine(self, "card", r, Color.WHITE, 0.8)
		# bulbs run around the frame; they come on with the counting
		var pts := Ui.rounded(r.grow(-1), 34.0, 3)
		var nb := 40
		var total := 0.0
		for i in pts.size():
			total += pts[i].distance_to(pts[(i + 1) % pts.size()])
		var i := 0
		var run := 0.0
		var f := clampf((o.t - Landing.COUNT_AT) / o._count, 0.0, 1.0)
		for b in nb:
			var want := total * b / nb
			while run + pts[i].distance_to(pts[(i + 1) % pts.size()]) < want:
				run += pts[i].distance_to(pts[(i + 1) % pts.size()])
				i = (i + 1) % pts.size()
			var l := pts[i].distance_to(pts[(i + 1) % pts.size()])
			var p := pts[i].lerp(pts[(i + 1) % pts.size()], (want - run) / maxf(l, 0.001))
			var lit := float(b) / nb <= f and f > 0.0
			if o._done_count:
				lit = fmod(o.t * 3.0 + b * 0.25, 1.0) < 0.6 or o._flash > 0.4
			if lit:
				Ui.glow(self, p, 24.0 + 16.0 * o._flash, Color("ffb640"), 0.6)
			Ui.pic(self, "bulb_on" if lit else "bulb_off", p, 25.0)
		var c := Color("fff3d2").lerp(Color("ffd35a"), 1.0 if o.info.get("best", false) and o._done_count else 0.0)
		var k := 1.0 + 0.10 * o._flash
		var mid := Vector2(w * 0.5, h * 0.42)
		if o.info.get("gate", false):
			mid.x -= 90.0
		var txt := Ui.num(maxi(o._shown, 0))
		var fs := 168
		var tw := Ui.width(Ui.BIG, txt, fs)
		if tw > w - 330.0:
			fs = int(fs * (w - 330.0) / tw)
			tw = Ui.width(Ui.BIG, txt, fs)
		draw_set_transform(mid, 0.0, Vector2.ONE * k)
		Ui.glow(self, Vector2(0, 0), 260.0, Color("ffb640"), 0.10 + 0.25 * o._flash)
		Ui.say(self, Ui.BIG, txt, Vector2(-28, 0), fs, c, 0.5, 0, Color.BLACK, Vector2(0, 9), Color(0.02, 0.01, 0.08, 0.8))
		Ui.say(self, Ui.BIG, "m", Vector2(tw * 0.5 - 14, fs * 0.16), int(fs * 0.44), c, 0.0, 0, Color.BLACK, Vector2(0, 6), Color(0.02, 0.01, 0.08, 0.8))
		draw_set_transform(Vector2.ZERO)
		if o._done_count:
			var a := clampf((o.t - Landing.COUNT_AT - o._count) * 4.0, 0.0, 1.0)
			Ui.say(self, Ui.HAND, o._line, Vector2(mid.x if o.info.get("gate", false) else w * 0.5, h - 92), 40, Color("cfe0ff", a), 0.5)
		if o._best_t >= 0.0:
			var q := clampf(o._best_t / 0.16, 0.0, 1.0)
			var s := lerpf(2.6, 1.0, q * q)
			var t := Ui.tex("ribbon")
			if t:
				var tw2 := 430.0 * s
				var th := tw2 * t.get_height() / t.get_width()
				draw_set_transform(Vector2(w - 210, 34), 0.10)
				draw_texture_rect(t, Rect2(Vector2(-tw2, -th) * 0.5, Vector2(tw2, th)), false, Color(1, 1, 1, q))
				draw_set_transform(Vector2.ZERO)
		if o._medal_t >= 0.0:
			var q := clampf(o._medal_t / 0.18, 0.0, 1.0)
			var cls: int = o.info.get("class", 1)
			Ui.pic(self, "medal_%d" % cls, Vector2(w - 170, h * 0.45), lerpf(420.0, 210.0, q * q), Color(1, 1, 1, q), lerpf(0.5, 0.06, q))
			if o._medal_t > 0.2:
				Ui.say(self, Ui.BOLD, "%s  ·  %d throw%s" % [Worlds.CLASS_NAMES[cls], int(o.info.get("used", 1)), "" if int(o.info.get("used", 1)) == 1 else "s"], Vector2(w - 170, h - 66), 26, Color("ffe7a8"), 0.5)
