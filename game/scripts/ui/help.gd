class_name Help
extends Control
## The overlay that explains things, one at a time, the moment they matter: a board on chains, a picture, two short lines,
## the keys as wooden tiles. Time stands still behind it.

signal closed

const INK := {"red": Color("e8543f"), "blue": Color("3f7fd8"), "gold": Color("eeb033"), "mint": Color("2bc4a6"), "violet": Color("8b4fe0"), "ink": Color("5a6390")}

## What a new upgrade teaches: how to use it, and with which keys.
const UPS := {
	"arm": {"text": "The same swing of your hand sends the letter off faster now. A quick one along the first coins is a crisp throw."},
	"crease": {"text": "Less drag. Every metre of height now takes you further, so high throws pay off more."},
	"steer": {"text": "You are flying it now, from the moment it leaves your hand. Tilt the nose and the letter goes where it points.",
		"keys": [["W", "nose up"], ["S", "nose down"], ["A", "slower"], ["D", "faster"]],
		"touch": "You are flying it now, from the moment it leaves your hand. Touch anywhere, slide up to raise the nose and down to lower it.",
		"tip": "Climbing costs speed, diving brings it back. Without speed no nose stays up for long."},
	"foil": {"text": "Every coin you fly through is worth more from now on."},
	"wax": {"text": "When you touch down, you keep sliding. Come in low and flat to slide the furthest."},
	"band": {"text": "A kick of speed, whenever you need it. Best when you are slow, or just before the ground.",
		"keys": [["SPACE", "kick"]], "touch": "Tap the red button in the air."},
	"clip": {"text": "Coins lean towards you as you pass. No need to hit them exactly."},
	"eraser": {"text": "The first touch of the ground bounces you back up. Come in fast for a big bounce."},
	"press": {"text": "Keep collecting without a pause: long streaks multiply every coin."},
	"wings": {"text": "More lift. You fly slower, turn tighter and stay up longer."},
	"scoop": {"text": "Gusts, updrafts and steam push you harder and last longer."},
	"crane": {"text": "Just before you would land, a flock of cranes picks you up and carries you on."},
	"ink": {"text": "Watch for coins inked in gold. Each is worth five."},
	"rocket": {"text": "Real thrust, for as long as the match burns. Point the nose where you want to go first.",
		"keys": [["SHIFT", "hold to burn"]], "touch": "Hold the orange button in the air."},
	"gyro": {"text": "It feels when the nose gets too high for the speed and eases it down in time. You can climb harder now."},
	"sail": {"text": "Starlight pushes you when you fly high. Climb above the roofs and stay there."},
	"comet": {"text": "After every kick, gust or rocket your tail glitters. While it does, coins count double."},
	"bone": {"text": "A smooth old tool that calms the paper. Madame Crease's folds hold more often, and the number in the crystal ball says how often."},
}

var on := false
var board: Hang
var ok: Btn
var data := {}
var touch := false
var _dim := 0.0
var _t := 0.0
var _queue: Array[Dictionary] = []


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	board = Hang.new()
	add_child(board)
	var f := Face.new()
	f.of = self
	board.add_child(f)
	ok = Btn.make("Got it", Vector2(230, 84), Pal.RED, "check", 42)
	ok.pressed.connect(close)
	board.add_child(ok)


static func for_upgrade(id: String) -> Dictionary:
	var u := Upgrades.get_def(id)
	var h: Dictionary = UPS[id]
	return {"title": u.name, "text": h.text, "pic": "up_" + id, "ink": u.ink, "keys": h.get("keys", []), "tip": h.get("tip", ""), "touch": h.get("touch", ""), "kicker": "Glued on"}


static func for_power(id: String) -> Dictionary:
	if Powers.PLACES.has(id):
		var p: Dictionary = Powers.PLACES[id]
		return {"title": p.name, "text": p.text, "pic": {"thermal": "pw_gust", "vent": "pw_gust", "jet": "pw_gust", "devil": "pw_gust", "well": "moon", "sink": "g_down", "rain": "g_down"}[id], "ink": p.ink, "kicker": "In the air"}
	var q: Dictionary = Powers.LIST[id]
	var tip: String = q.get("early", "") if q.has("early") and Game.level("steer") == 0 else q.get("tip", "")   # no advice nobody can follow yet
	return {"title": q.name, "text": q.text, "pic": "pw_" + id, "ink": q.ink, "tip": tip, "kicker": "You found"}


const THROW := {"title": "Throwing", "kicker": "The basics", "ink": "red", "pic": "hand_grab",
	"text": "Take the letter in your hand and move it about as you like. Then throw: slide the mouse and let go while it is moving. It flies on just the way your hand was going.",
	"touch": "Take the letter with a finger and move it about as you like. Then throw: slide and lift the finger while it is moving. It flies on just the way your finger was going.",
	"tip": "The faster the hand, the harder the throw. A quick one along the first coins is a crisp throw: faster still, and worth extra."}
const LAND := {"title": "Your journey", "kicker": "The basics", "ink": "blue", "pic": "plane_letter",
	"text": "The letter stays where it lands, and the next throw starts there. Metres and coins fill your purse; every third throw the workshop opens.",
	"tip": "Fewer throws across a district earn a better postal class."}
const STALL := {"title": "Out of breath", "kicker": "Nose too high, wind too thin", "ink": "blue", "pic": "g_down",
	"text": "Every paper plane that climbs too steeply runs out of speed, and then it falls. Lower the nose, let it pick up speed, and it flies again."}

const BIRD := {"title": "A wild crane", "kicker": "You caught", "ink": "violet", "pic": "crane",
	"text": "It follows you now, and it comes home with you wherever you land. Cranes never cost you a thing in the air.",
	"tip": "Keep them. Somebody at the workshop is very fond of cranes."}
const MADAME := {"title": "Madame Crease", "kicker": "Fortunes, freshly folded", "ink": "violet", "pic": "mad_open",
	"text": "Three cranes buy a fortune; a second one on the same visit costs six. Every fold doubles it, and every fold may tear it. Keep it whenever you like.",
	"tip": "The crystal ball shows how often the next fold holds. It never lies."}
const SNAPPER := {"title": "The Snapper", "kicker": "In the air", "ink": "violet", "pic": "snapper",
	"text": "Fly through while its mouth is open, and everything you picked up since the last one counts twice. If it shuts on you, it keeps half.",
	"tip": "Watch the rhythm. It opens and shuts like clockwork."}


## Every card met so far, for the handbook.
static func known() -> Array[Dictionary]:
	var out: Array[Dictionary] = [THROW, LAND]
	for u in Upgrades.LIST:
		if Game.level(u.id) > 0:
			out.append(for_upgrade(u.id))
			if u.id == "steer":
				out.append(STALL)
	if Game.d.seen.has("bird"):
		out.append(BIRD)
	if Game.d.seen.has("madame"):
		out.append(MADAME)
	if Game.d.seen.has("snapper"):
		out.append(SNAPPER)
	for id: String in Powers.LIST:
		if Game.d.seen.has("pw_" + id):
			out.append(for_power(id))
	for id: String in Powers.PLACES:
		if Game.d.seen.has("pl_" + id):
			out.append(for_power(id))
	return out


func open(d: Dictionary) -> void:
	if on:
		_queue.append(d)
		return
	on = true
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	data = d
	_t = 0.0
	_layout()
	board.come(0.8)
	Audio.sfx("sheet", 0.7)
	ok.grab_focus.call_deferred()


func close() -> void:
	if not on or _t < 0.35:
		return
	board.leave()
	Audio.sfx("peel", 0.4)
	if not _queue.is_empty():
		on = false
		var n: Dictionary = _queue.pop_front()
		await get_tree().create_timer(0.22).timeout
		board.now(false)
		open(n)
		return
	on = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	closed.emit()


func _layout() -> void:
	var s := size
	var w := minf(880.0, s.x - 60.0)
	var tall := w < 760.0
	var h := 330.0
	var lines := Ui.lines(Ui.TEXT, String(data.get("text", "")), w - (100.0 if tall else 400.0), 34).size()
	h += maxf(0.0, lines - 3) * 37.0
	if _keys().size() > 0:
		h += 104.0
	if String(data.get("tip", "")) != "":
		h += maxf(74.0, Ui.lines(Ui.HAND, String(data.tip), _tip_width(w), 34).size() * 34.0 + 14.0)
	if tall:
		h += 190.0
	board.size = Vector2(w, h)
	board.home = Vector2((s.x - w) * 0.5, maxf(70.0, (s.y - h) * 0.42))
	(board.get_child(0) as Control).size = board.size
	ok.position = Vector2(w - ok.size.x - 54.0, h - 62.0)


## The tip keeps clear of the button in the corner.
func _tip_width(w: float) -> float:
	return w - 116.0 if w < 760.0 else w - ok.size.x - 54.0 - 58.0 - 30.0


func _keys() -> Array:
	return [] if touch else data.get("keys", [])


func _gui_input(e: InputEvent) -> void:
	if on and e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		close()
		accept_event()


func _unhandled_input(e: InputEvent) -> void:
	if on and (e.is_action_pressed("skip") or e.is_action_pressed("pause")) and not e.is_echo():
		close()
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	_dim = move_toward(_dim, 1.0 if on else 0.0, dt * 4.0)
	if on:
		_layout()
	elif _dim <= 0.0 and not board.visible:
		visible = false
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.02, 0.09, 0.62 * _dim))


class Face extends Control:
	var of: Help

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_d: float) -> void:
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var o := of
		var d := o.data
		if d.is_empty():
			return
		var w := size.x
		var h := size.y
		var ink := Color("2a1a10")
		var col: Color = Help.INK.get(d.get("ink", "blue"), Help.INK.blue)
		var tall := w < 760.0
		var p := 236.0
		var r := Rect2(54.0, 48.0, p, p) if not tall else Rect2((w - p) * 0.5, 36.0, p, p)
		# the picture lies on a printed card, like the stamps
		Ui.shadow(self, r, Vector2(4, 10), 0.4, 0.4)
		Ui.nine(self, "paper", r, Color.WHITE, 0.8)
		var f := r.grow(-15.0)
		draw_rect(f, col)
		var c := f.get_center()
		for i in 12:
			var a := o._t * 0.15 + TAU * i / 12.0
			var pts := PackedVector2Array([c])
			for e: float in [a, a + TAU / 24.0]:
				var v := Vector2.from_angle(e)
				pts.append(c + v * minf(f.size.x * 0.5 / maxf(absf(v.x), 0.001), f.size.y * 0.5 / maxf(absf(v.y), 0.001)))
			draw_colored_polygon(pts, Color(1, 1, 1, 0.12))
		draw_rect(f.grow(-5.0), Color(1, 1, 1, 0.6), false, 2.5)
		var pic := String(d.get("pic", ""))
		if pic != "":
			var b := 178.0 + 5.0 * sin(o._t * 2.6)
			Ui.pic(self, pic, c + Vector2(6, 9), b, Color(0.05, 0.03, 0.14, 0.35))
			Ui.pic(self, pic, c, b)
		var x := r.end.x + 40.0 if not tall else 50.0
		var y := 70.0 if not tall else r.end.y + 38.0
		var tw := w - x - 50.0
		if String(d.get("kicker", "")) != "":
			Ui.say(self, Ui.HAND, d.kicker, Vector2(x, y), 34, Color("a02818"))
			y += 44.0
		var title := String(d.title)
		var fs := 58
		while Ui.width(Ui.BIG, title, fs) > tw and fs > 30:
			fs -= 2
		Ui.say(self, Ui.BIG, title, Vector2(x, y), fs, ink, 0.0, 0, Color.BLACK, Vector2(0, 3), Color(1, 0.9, 0.7, 0.35))
		y += 44.0
		var text := String(d.touch) if o.touch and String(d.get("touch", "")) != "" else String(d.text)
		y += Ui.write(self, Ui.TEXT, text, Rect2(x, y, tw, 200), 34, Color(ink, 0.92))
		if not tall:
			y = maxf(y, r.end.y)
		var keys := o._keys()
		if not keys.is_empty():
			var kx := 60.0
			y += 54.0
			for k: Array in keys:
				var press := 1.0 if fmod(o._t * 0.8 + kx * 0.004, 1.0) < 0.28 else 0.0
				kx += Ui.key(self, k[0], Vector2(kx, y), 68.0, press) + 14.0
				kx += Ui.say(self, Ui.TEXT, k[1], Vector2(kx, y), 32, ink) + 34.0
			y += 44.0
		if String(d.get("tip", "")) != "":
			Ui.write(self, Ui.HAND, d.tip, Rect2(58.0, y + 12.0, o._tip_width(w), 90), 34, Color("a02818"), HORIZONTAL_ALIGNMENT_LEFT, 1.0)


## A wooden hand shows how to throw, over and over, until the player does it: takes a letter, slides away with it, opens.
## The letter flies on as fast as the hand was going.
class Gesture extends Control:
	const LONG := 2.5
	const GRAB := 0.50
	const GO := 0.86
	const OPEN := 1.16
	var play: Play
	var on := false
	var show_ := 0.0
	var _t := 0.0

	func _init() -> void:
		set_anchors_preset(Control.PRESET_FULL_RECT)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(dt: float) -> void:
		show_ = move_toward(show_, 1.0 if on and play and play.mode == Play.Mode.READY else 0.0, dt * 4.0)
		if show_ <= 0.0:
			_t = 0.0
			if visible:
				queue_redraw()
			visible = false
			return
		visible = true
		_t += dt
		queue_redraw()

	## Where the hand is after t seconds: it waits, wanders a little, then slides off, faster and faster.
	func _way(t: float, home: Vector2, dir: Vector2, h: float) -> Vector2:
		var idle := Vector2(-0.030, 0.012) * h * Ui.ease_io(clampf((t - GRAB) / (GO - GRAB), 0.0, 1.0))
		var u := clampf((t - GO) / (OPEN - GO), 0.0, 1.0)
		return home + idle + dir * h * 0.34 * u * u

	func _draw() -> void:
		if show_ <= 0.0 or play == null or play.stage == null:
			return
		var home := play.on_screen(play.held)
		var h := size.y
		var t := fmod(_t, LONG)
		var dir := Vector2.from_angle(-deg_to_rad(play.sweet + 4.0))
		var closed := t > GRAB and t < OPEN
		var a := show_ * smoothstep(0.0, 0.3, t)
		var p := _way(t, home, dir, h)
		if t < GRAB:                                      # comes in
			p = home + Vector2(70, 120) * (1.0 - Ui.ease_out(t / GRAB))
		var out := _way(OPEN, home, dir, h)
		var fast := h * 0.34 * 2.0 / (OPEN - GO)             # pixels a second at the moment it opens
		var letter := p
		var tilt := -deg_to_rad(play.sweet + 4.0) * smoothstep(GO, GO + 0.1, t)
		var ghost := show_ * smoothstep(GRAB, GRAB + 0.12, t)
		if t >= OPEN:
			var u := t - OPEN
			letter = out + dir * fast * (1.0 - exp(-u * 2.2)) / 2.2
			ghost *= 1.0 - smoothstep(0.35, 0.85, u)
			p = out + dir * fast * 0.16 * (1.0 - exp(-u * 7.0))      # the empty hand swings through
			a *= 1.0 - smoothstep(0.35, 0.75, u)
		# the ribbon behind it, striped like the real one
		if t > GO:
			var pts: Array[Vector2] = []
			for i in 15:
				var q := t - i * 0.028
				if q > GO:
					pts.append(_way(q, home, dir, h) if q < OPEN else out + dir * fast * (1.0 - exp(-(q - OPEN) * 2.2)) / 2.2)
			for i in range(1, pts.size()):
				var c: Color = [Color("e23b2e"), Color("fbf7ee"), Color("2f6fe0")][(i + int(_t * 30.0)) % 3]
				draw_line(pts[i - 1], pts[i], Color(c, ghost * (1.0 - float(i) / pts.size())), 11.0 * (1.0 - 0.6 * float(i) / pts.size()), true)
		if ghost > 0.0:
			Ui.pic(self, "plane_" + String(Game.d.paper), letter + Vector2(3, 8), h * 0.115, Color(0.03, 0.02, 0.1, 0.35 * ghost), tilt)
			Ui.pic(self, "plane_" + String(Game.d.paper), letter, h * 0.115, Color(1, 1, 1, ghost), tilt)
		var id := "hand_grab" if closed else "hand_open"
		var s := h * 0.15
		Ui.pic(self, id, p + Vector2(10, s * 0.40 + 14), s, Color(0.03, 0.02, 0.1, 0.4 * a), -0.25 + tilt * 0.5)
		Ui.pic(self, id, p + Vector2(4, s * 0.40), s, Color(1, 1, 1, a), -0.25 + tilt * 0.5)
