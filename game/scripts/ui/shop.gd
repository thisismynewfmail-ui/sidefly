class_name Shop
extends Control
## The workshop. On the left your letter flies in the wind tunnel, wearing whatever you point at; on the right hangs a sheet
## of stamps, each one an upgrade. A red price tag means you can have it now. Far down on the right: carry on.

signal finished
signal bought(id: String)
signal called                                ## somebody wants to see Madame Crease

const HEAD := 128.0
const FOOT := 128.0

var bench: Workshop
var sheet: Hang
var card: Hang
var go: Btn
var cells: Array[Cell] = []
var chosen := ""
var spent := false
var on := false
var balance := 0.0
var owed := 0                            ## coins that are still in the air
var aside := false                       ## everything makes room for Madame Crease; only the purse stays
var purse_at := Vector2.ZERO
var purse_r := Rect2()
var touch := false
var _coins: Array[Dictionary] = []
var _pay_t := 0.0
var _short_t := 0.0
var _t := 0.0
var _swap := 0.0                         ## the card's words change behind a small flip
var _shown := ""
var _next_name := ""
var _foot_y := 0.0
var _note: Control
var tag: Hang                                 ## Madame Crease, peeking out from behind her own price tag
var caller: Caller
var first_visit := false                      ## the very first visit: everything is new, so nothing says so


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	sheet = Hang.new()
	sheet.k = 0.9
	add_child(sheet)
	card = Hang.new()
	card.part = "card"
	card.from = Hang.From.BELOW
	card.k = 0.8
	add_child(card)
	var face := Words.new()
	face.of = self
	card.add_child(face)
	var note := Note.new()
	note.of = self
	sheet.add_child(note)
	_note = note
	tag = Hang.new()
	tag.part = ""
	tag.chains = false
	tag.arm = 260.0
	tag.bob = 3.0
	add_child(tag)
	caller = Caller.new()
	caller.shop = self
	tag.add_child(caller)
	go = Btn.make("Skip", Vector2(250, 92), Pal.BLUE, "next", 46)
	go.pressed.connect(_leave)
	add_child(go)
	var purse := Purse.new()
	purse.of = self
	purse.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(purse)
	resized.connect(func() -> void: if on: _layout())


func open() -> void:
	on = true
	visible = true
	spent = false
	_t = 0.0
	_coins.clear()
	owed = 0
	aside = false
	_title = 1.0
	tag.now(false)
	_tag_in = 1.15
	balance = Game.coins()
	first_visit = Game.first_time("shop")
	for c in cells:
		c.queue_free()
	cells.clear()
	for u in Game.on_sale():
		_cell(u, false)
	var next := mini(Game.d.unlocked + 1, 6)
	_next_name = ""
	if next < 6:
		for u in Upgrades.LIST:
			if int(u.world) == next and Game.known(u):
				_cell(u, true)
		_next_name = String(Worlds.get_def(next).name)
	bench.refresh(Game.d.levels)
	chosen = ""
	_layout()
	sheet.come()
	card.come(0.3)
	_button()
	# show something straight away: the cheapest one that can be had, or the one that is nearly paid for
	var first := ""
	var low := INF
	for c in cells:
		if c.locked or Game.maxed(c.id):
			continue
		var p := float(Game.price(c.id))
		if p < low:
			low = p
			first = c.id
	choose(first if first != "" else (cells[0].id if not cells.is_empty() else ""))
	Audio.sfx("shop", 0.7)


func _cell(u: Dictionary, locked: bool) -> void:
	var c := Cell.new()
	c.shop = self
	c.id = u.id
	c.def = u
	c.locked = locked
	c.lean = randf_range(-0.022, 0.022)
	c.fresh = not locked and not first_visit and not Game.d.seen.has("sale_" + String(u.id))
	c.wait = 0.25 + 0.035 * cells.size()
	sheet.add_child(c)
	cells.append(c)


func _layout() -> void:
	var s := size
	var wide := s.x > s.y * 1.25
	var r: Rect2
	if wide:
		var w := clampf(s.x * 0.455, 560.0, 1060.0)
		r = Rect2(s.x - w - 34.0, HEAD, w, s.y - HEAD - FOOT)
		card.size = Vector2(minf(s.x - w - 120.0, 860.0), 214)
		card.home = Vector2(((s.x - w - 34.0) - card.size.x) * 0.5, s.y - card.size.y - 34.0)
	else:
		r = Rect2(22.0, s.y * 0.50, s.x - 44.0, s.y * 0.50 - FOOT)
		card.size = Vector2(minf(s.x - 60.0, 860.0), 200)
		card.home = Vector2((s.x - card.size.x) * 0.5, s.y * 0.50 - card.size.y - 34.0)
	card.from = Hang.From.BELOW if wide else Hang.From.LEFT          # on a tall screen the stamps are below it
	(card.get_child(0) as Control).size = card.size
	tag.size = Vector2(462, 122)
	tag.home = Vector2(30, 146)
	caller.size = tag.size
	# as big as the stamps can be
	var pad := 30.0
	var note := 44.0 if _next_name != "" else 0.0
	var n := cells.size()
	var best := 0.0
	var cols := 4
	for c in range(3, 8):
		var rows := ceili(float(n) / c)
		var w := (r.size.x - pad * 2.0) / c
		var h := (r.size.y - pad * 2.0 - note) / rows
		var u := minf(w, h * 264.0 / 312.0)
		if u > best:
			best = u
			cols = c
	best = minf(best, 236.0)
	var rows := ceili(float(n) / cols)
	var cw := best
	var ch := best * 312.0 / 264.0
	var need := Vector2(cols * cw + pad * 2.0, rows * ch + pad * 2.0 + note)
	r = Rect2(r.end.x - need.x, r.position.y, need.x, need.y) if wide else Rect2((s.x - need.x) * 0.5, r.position.y, need.x, need.y)
	sheet.size = r.size
	sheet.home = r.position
	_foot_y = need.y - note - pad * 0.6
	_note.position = Vector2(pad, _foot_y - 6.0)
	_note.size = Vector2(need.x - pad * 2.0, note)
	_note.queue_redraw()
	for i in n:
		var c := cells[i]
		c.size = Vector2(cw, ch)
		c.position = Vector2(pad + (i % cols) * cw, pad + (i / cols) * ch)
		c.queue_redraw()
	go.position = Vector2(s.x - go.size.x - 36.0, s.y - go.size.y - 26.0)


## She shows up when there is something to eat; once you have met, she stays. Never on the very first visit.
func _tag() -> void:
	if first_visit or aside or not on or not (Game.can_fold() or Game.d.told > 0) or not Parcels.here("fortune"):
		tag.leave()
		return
	tag.come(1.3)
	caller.greet = 0.0 if not Game.can_fold() else (3.4 if Game.d.told == 0 else 1.2)
	Audio.sfx("chirp" if Game.d.told > 0 else "mad_ask", 0.45)

var _tag_in := 0.0


func _button() -> void:
	var any := cells.any(func(c: Cell) -> bool: return not c.locked and Game.affordable(c.id))
	go.text = "Take off" if spent else "Skip"
	go.size.x = 330.0 if spent else 250.0
	go.col = Pal.RED if spent or not any else Pal.BLUE
	go.pull = 1.0 if not any else 0.0
	go.position.x = size.x - go.size.x - 36.0


func choose(id: String) -> void:
	if id == chosen:
		return
	chosen = id
	_swap = 0.0
	for c in cells:
		c.picked = c.id == id
	var c := _find(id)
	bench.show_demo(id if c and not c.locked else "")


func _find(id: String) -> Cell:
	for c in cells:
		if c.id == id:
			return c
	return null


func take(c: Cell) -> void:
	if c.locked:
		Audio.sfx("deny", 0.5)
		c.deny()
		return
	if Game.maxed(c.id):
		Audio.sfx("deny", 0.3)
		c.deny()
		return
	if not Game.affordable(c.id):
		Audio.sfx("deny", 0.8)
		c.deny()
		_short_t = 1.0
		return
	Game.buy(c.id)
	spent = true
	c.stamp()
	c.fresh = false
	Game.first_time("sale_" + c.id)
	sheet.knock(randf_range(0.12, 0.2) * (1.0 if randf() < 0.5 else -1.0))
	Audio.sfx("maxed" if Game.maxed(c.id) else "buy", 0.9)
	Audio.sfx("stamp", 0.8)
	var to := c.get_global_transform_with_canvas() * (c.size * 0.5)
	for i in 7:
		_coins.append({"t": -0.03 * i, "a": purse_at, "b": to, "side": randf_range(-120, 120)})
	bench.celebrate(c.id, Game.d.levels)
	_swap = 0.0
	_button()
	bought.emit(c.id)


func _leave() -> void:
	if not on:
		return
	on = false
	for c in cells:
		if not c.locked:
			Game.first_time("sale_" + c.id)
	sheet.leave()
	card.leave()
	tag.leave()
	finished.emit()


func shut() -> void:
	on = false
	visible = false
	sheet.now(false)
	card.now(false)
	tag.now(false)


func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	if _tag_in > 0.0:
		_tag_in -= dt
		if _tag_in <= 0.0:
			_tag()
	_swap = minf(_swap + dt * 5.0, 1.0)
	_shown = chosen
	_pay_t = move_toward(_pay_t, 0.0, dt * 4.0)
	_short_t = move_toward(_short_t, 0.0, dt * 1.6)
	var goal := float(Game.coins() - owed)
	balance = lerpf(balance, goal, 1.0 - exp(-dt * 8.0))
	if absf(balance - goal) < 0.6:
		balance = goal
	_title = move_toward(_title, 0.0 if aside else 1.0, dt * 4.0)
	var out := (1.0 - Ui.ease_out(_title)) * 170.0
	go.position.y = size.y - go.size.y - 26.0 + out
	go.visible = _title > 0.0
	for i in range(_coins.size() - 1, -1, -1):
		_coins[i].t += dt / 0.42
		if _coins[i].t >= 1.0:
			_coins.remove_at(i)
			Audio.sfx("coin", 0.2, randf_range(0.9, 1.2), 0.03)
	queue_redraw()


var _title := 1.0


func _draw() -> void:
	if _title > 0.0:
		Ui.say(self, Ui.BIG, "The Workshop", Vector2(44, 70 - 130.0 * (1.0 - Ui.ease_out(_title))), 62, Pal.PAPER, 0.0, 16, Color(0.06, 0.04, 0.15, 0.95), Vector2(0, 6), Color(0, 0, 0, 0.4))


## Down the bench to Madame Crease, and back: stamps, card and button go and come, the purse stays where it is.
func step_aside(yes: bool) -> void:
	if aside == yes:
		return
	aside = yes
	if yes:
		sheet.leave()
		card.leave()
		tag.leave()
	else:
		sheet.come()
		card.come(0.3)
		_tag()
		_button()
		_swap = 0.0
		bench.refresh(Game.d.levels)
		var c := _find(chosen)
		bench.show_demo(chosen if c and not c.locked else "")


## Money, where it always is, and on top of everything because coins fly out of it.
class Purse extends Control:
	var of: Shop

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_d: float) -> void:
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var o := of
		var x := size.x - 34.0
		var y := 34.0 + 34.0
		var foil := Game.level("foil") > 0
		var txt := Ui.num(roundi(o.balance))
		var fw := Ui.width(Ui.BIG, txt, 56) + 56 * 1.18
		var r := Rect2(x - fw - 48.0 + sin(o._t * 60.0) * 7.0 * o._short_t, y - 42.0, fw + 48.0, 84.0)
		o.purse_r = r
		Ui.shadow(self, r, Vector2(6, 14), 0.45, 0.5)
		Ui.nine(self, "plate", r, Color.WHITE.lerp(Color(1.0, 0.55, 0.5), o._short_t), 0.9)
		Ui.money(self, txt, Vector2(r.end.x - 24.0, y), 56, Color("ffd76a"), 1.0, foil)
		o.purse_at = Vector2(r.position.x + 48.0, y)
		for c in o._coins:
			if c.t < 0.0:
				continue
			var a: Vector2 = c.a
			var b: Vector2 = c.b
			var m := (a + b) * 0.5 + Vector2(c.side, 60)
			var u := Ui.ease_io(c.t)
			Ui.pic(self, "coin_foil" if foil else "coin", a.lerp(m, u).lerp(m.lerp(b, u), u), 46.0, Color.WHITE, 5.0 * c.t)


## A violet tag on two threads, and somebody behind it who likes cranes.
class Caller extends Control:
	var shop: Shop
	var greet := 0.0                       ## seconds she keeps talking
	var _over := 0.0
	var _hover := false
	var _down := false
	var _t := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		focus_mode = Control.FOCUS_ALL
		mouse_entered.connect(func() -> void:
			_hover = true
			Audio.sfx("snap", 0.35, 0.9))
		mouse_exited.connect(func() -> void: _hover = false)
		focus_entered.connect(func() -> void: _hover = true)
		focus_exited.connect(func() -> void: _hover = false)

	func _has_point(p: Vector2) -> bool:
		return Rect2(Vector2(0, -30), size + Vector2(0, 40)).has_point(p)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_down = true
			elif _down:
				_down = false
				_call()
			accept_event()
		elif e.is_action_pressed("ui_accept") and not e.is_echo():
			_call()
			accept_event()

	func _call() -> void:
		if shop.aside or not shop.on or shop.tag.away:
			return
		_hover = false
		Audio.sfx("click", 0.8)
		shop.called.emit()

	func _process(dt: float) -> void:
		if not is_visible_in_tree():
			return
		_t += dt
		greet = maxf(greet - dt, 0.0)
		_over = move_toward(_over, 1.0 if _hover else 0.0, dt * 6.0)
		queue_redraw()

	func _draw() -> void:
		var can := Game.can_fold()
		var w := size.x
		var h := size.y
		for x: float in [w * 0.42, w * 0.90]:                  # threads
			draw_line(Vector2(x, 8), Vector2(x - 6.0, -400), Color(0.80, 0.70, 1.0, 0.55), 2.0, true)
		var y := -6.0 * _over + (4.0 if _down else 0.0)
		var face := h * (1.26 + 0.12 * _over)
		var talk := _over > 0.5 or greet > 0.0
		var open_ := talk and fmod(_t * (3.2 if greet > 0.0 else 2.0), 1.0) < 0.5
		var c := Vector2(h * 0.60, h * 0.42 + y * 1.6 - 5.0 * absf(sin(_t * 6.0)) * (1.0 if greet > 0.0 else 0.0))
		var r := Rect2(h * 0.60, y + 8.0, w - h * 0.60, h - 16.0)
		if can:
			Ui.glow(self, r.get_center(), w * 0.62, Color("9a5cff"), 0.28 + 0.10 * sin(_t * 3.0) + 0.25 * _over)
		Ui.shadow(self, r, Vector2(6, 14), 0.5, 0.5)
		Ui.nine(self, "btn_face", r, Pal.VIOLET.lerp(Color.WHITE, 0.10 * _over) if can else Color("5a4a86"), 0.62)
		if _over > 0.01:
			Ui.stitches(self, r.grow(-8.0), 16.0, Color(1, 1, 1, 0.8 * _over), _t * 26.0, 2.4, 10.0, 8.0)
		var x0 := h * 1.30
		var room := r.end.x - x0 - 20.0
		var fs := 34
		while Ui.width(Ui.BIG, "Madame Crease", fs) > room and fs > 20:
			fs -= 1
		Ui.say(self, Ui.BIG, "Madame Crease", Vector2(x0, y + h * 0.36), fs, Pal.PAPER, 0.0, 0, Color.BLACK, Vector2(0, 3), Color(0.05, 0.02, 0.1, 0.55))
		var line := ""
		if Game.house_treat():
			line = "a fortune, on the house"
		elif can:
			line = ("a fortune for %d cranes" if Game.d.sitting == 0 else "another for %d cranes") % Game.birds_needed()
		else:
			line = "%d of %d cranes" % [Game.d.flock, Game.birds_needed()] if Game.d.sitting == 0 else "sleeping it off"
		var ls := 30
		while Ui.width(Ui.TEXT, line, ls) > room - 40.0 and ls > 18:
			ls -= 1
		Ui.pic(self, "crane", Vector2(x0 + 15.0, y + h * 0.66), 38.0, Color.WHITE if can else Color(1, 1, 1, 0.6), 0.1 * sin(_t * 3.0))
		Ui.say(self, Ui.TEXT, line, Vector2(x0 + 40.0, y + h * 0.67), ls, Color("e9dcff") if can else Color(0.86, 0.82, 0.96, 0.75))
		var pic := "mad_open" if open_ else ("mad_shut" if can else "mad_doze")
		Ui.pic(self, pic, c + Vector2(4, 9), face, Color(0.02, 0.01, 0.06, 0.4), 0.06 * sin(_t * 1.7))
		Ui.pic(self, pic, c, face, Color.WHITE if can else Color(0.80, 0.78, 0.92), 0.06 * sin(_t * 1.7))


## Under the stamps: where the dark ones come from.
class Note extends Control:
	var of: Shop

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		if of._next_name != "":
			var s := "more stamps in %s!" % of._next_name
			var fs := 36
			while Ui.width(Ui.HAND, s, fs) > size.x - 120.0 and fs > 22:          # between the screws
				fs -= 1
			Ui.say(self, Ui.HAND, s, size * 0.5, fs, Color("3a2413"), 0.5)


## What the chosen stamp does, before and after.
class Words extends Control:
	var of: Shop

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_d: float) -> void:
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var o := of
		var id := o._shown
		var u := Upgrades.get_def(id)
		if u.is_empty():
			return
		var w := size.x
		var h := size.y
		var a := Ui.ease_out(o._swap)
		var c := o._find(id)
		var x := 40.0
		var art := h * 0.66
		var mid := Vector2(x + art * 0.5, h * 0.5)
		Ui.glow(self, mid, art * 0.8, Cell.tone(u), 0.35)
		Ui.pic(self, "up_" + id, mid, art * lerpf(0.8, 1.0, Ui.pop(o._swap)), Color(0.06, 0.05, 0.16) if c and c.locked else Color.WHITE, 0.03 * sin(o._t * 2.0))
		x += art + 30.0
		if c and c.locked:
			Ui.say(self, Ui.BIG, "Not here yet", Vector2(x, 58), 42, Color(Pal.PAPER, a))
			Ui.write(self, Ui.TEXT, "This one is sold from %s onwards." % o._next_name, Rect2(x, 92, w - x - 50, 100), 32, Color(0.81, 0.87, 1.0, a))
			return
		var lv := Game.level(id)
		var top := int(u.max)
		Ui.say(self, Ui.BIG, String(u.name), Vector2(x, 54), 44, Color(Pal.PAPER, a), 0.0, 0, Color.BLACK, Vector2(0, 4), Color(0, 0, 0, 0.4 * a))
		var hh := Ui.write(self, Ui.TEXT, String(u.touch if Ui.fingers and u.has("touch") else u.text), Rect2(x, 80, w - x - 46, 70), 29, Color(0.81, 0.87, 1.0, a), HORIZONTAL_ALIGNMENT_LEFT, 1.05)
		var y := 80.0 + hh + (h - 80.0 - hh) * 0.40
		var now_ := Upgrades.effect(id, lv, Game.d.levels, Game.d.cranes.size())
		if lv >= top:
			Ui.say(self, Ui.BOLD, now_, Vector2(x, y), 40, Color("ffd76a", a))
			Ui.say(self, Ui.HAND, "as good as it gets", Vector2(x + Ui.width(Ui.BOLD, now_, 40) + 26, y), 36, Color(0.81, 0.87, 1.0, a))
			return
		var then := Upgrades.effect(id, lv + 1, Game.d.levels, Game.d.cranes.size())
		var fs := 38
		while Ui.width(Ui.BOLD, now_, fs) + Ui.width(Ui.BOLD, then, fs + 6) + 90.0 > w - x - 46.0 and fs > 22:
			fs -= 2
		var tw := Ui.say(self, Ui.BOLD, now_, Vector2(x, y), fs, Color(1, 1, 1, 0.62 * a))
		var ax := x + tw + 24.0 + 5.0 * sin(o._t * 5.0)
		Ui.pic(self, "g_next", Vector2(ax + 14, y), 34.0, Color("7df0d8", a))
		Ui.say(self, Ui.BOLD, then, Vector2(x + tw + 78.0, y), fs + 6, Color("7df0d8", a))
		if o.touch and Game.affordable(id):
			Ui.say(self, Ui.HAND, "tap again to glue it on", Vector2(w - 44, 54), 32, Color("ffd76a", a), 1.0)


## One stamp on the sheet.
class Cell extends Control:
	var shop: Shop
	var id := ""
	var def: Dictionary
	var locked := false
	var fresh := false
	var picked := false
	var lean := 0.0
	var wait := 0.0
	var _hover := 0.0
	var _over := false
	var _deny := 0.0
	var _mark := 1.0                 ## the postmark: 0 in the air, 1 dry
	var _t := 0.0
	var _down := false
	var _bar := 0.0

	func _init() -> void:
		focus_mode = Control.FOCUS_ALL
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _ready() -> void:
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		mouse_entered.connect(func() -> void:
			_over = true
			if not shop.touch:
				Audio.sfx("hover", 0.3, randf_range(0.95, 1.08))
				shop.choose(id))
		mouse_exited.connect(func() -> void: _over = false)
		focus_entered.connect(func() -> void:
			if not _down:
				_over = true
				shop.choose(id))
		focus_exited.connect(func() -> void: _over = false)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventScreenTouch:
			shop.touch = true
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			shop.touch = e.device == InputEvent.DEVICE_ID_EMULATION
			if e.pressed:
				_down = true
			elif _down:
				_down = false
				if Rect2(Vector2.ZERO, size).grow(8.0).has_point(e.position):
					if shop.touch and shop.chosen != id:
						Audio.sfx("hover", 0.5)
						shop.choose(id)
					else:
						shop.take(self)
			accept_event()
		elif e.is_action_pressed("ui_accept") and not e.is_echo():
			shop.take(self)
			accept_event()

	func deny() -> void:
		_deny = 1.0

	func stamp() -> void:
		_mark = 0.0

	static func tone(u: Dictionary) -> Color:
		return {"red": Color("e8543f"), "blue": Color("3f7fd8"), "gold": Color("eeb033"), "mint": Color("2bc4a6"), "violet": Color("8b57e0")}[u.ink]

	func _process(dt: float) -> void:
		if not is_visible_in_tree():
			return
		wait = maxf(wait - dt, 0.0)
		_t += dt
		_hover = move_toward(_hover, 1.0 if _over or (picked and shop.touch) else 0.0, dt * 7.0)
		_deny = move_toward(_deny, 0.0, dt * 2.6)
		_mark = minf(_mark + dt / 0.9, 1.0)
		if not locked and not Game.maxed(id):
			_bar = lerpf(_bar, clampf(float(Game.coins()) / maxf(Game.price(id), 1.0), 0.0, 1.0), 1.0 - exp(-dt * 5.0))
		z_index = 1 if _hover > 0.05 or _mark < 0.5 else 0
		queue_redraw()

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var u := w / 264.0
		var k := Ui.pop(1.0 - clampf(wait / 0.25, 0.0, 1.0)) if wait > 0.0 else 1.0
		var can := not locked and Game.affordable(id)
		var done := not locked and Game.maxed(id)
		var slam := 1.0 + 0.10 * exp(-_mark * 9.0) * sin(_mark * 30.0) * (1.0 if _mark < 1.0 else 0.0)
		var at := size * 0.5 + Vector2(sin(_t * 55.0) * 6.0 * _deny, -7.0 * _hover * u)
		draw_set_transform(at, lean * (1.0 - _hover) + 0.012 * sin(_t * 7.0) * _hover, Vector2.ONE * k * slam * (0.955 + 0.055 * _hover - (0.04 if _down else 0.0)))
		var r := Rect2(-w * 0.5, -h * 0.5, w, h)
		Ui.shadow(self, r.grow(-10.0 * u), Vector2(4, 9 + 12 * _hover) * u, 0.5, 0.42 * u)
		var pal := Color.WHITE
		if locked:
			pal = Color(0.30, 0.29, 0.47)
		elif not can and not done:
			pal = Color(0.86, 0.85, 0.88)
		_paper(r.grow(-4.0 * u), pal)
		# the printed field
		var f := Rect2(r.position.x + 24.0 * u, r.position.y + 24.0 * u, w - 48.0 * u, h * 0.50)
		var tc := Shop.Cell.tone(def)
		if locked:
			tc = Color(0.20, 0.19, 0.36)
		elif not can and not done:
			tc = tc.lerp(Color(0.52, 0.50, 0.62), 0.42)
		_print(f, tc)
		if not locked:
			_rays(f, Color(1, 1, 1, 0.10 + 0.07 * _hover))
			draw_rect(f.grow(-5.0 * u), Color(1, 1, 1, 0.55), false, 2.0 * maxf(u, 0.6))
		var mid := f.get_center() + Vector2(0, -2.0 * u - 4.0 * _hover * u)
		var pic := f.size.y * (1.06 + 0.10 * _hover)
		Ui.pic(self, "up_" + id, mid + Vector2(5, 8) * u, pic, Color(0.05, 0.03, 0.14, 0.35))
		draw_set_transform(at, 0.0, Vector2.ONE * k)
		Ui.pic(self, "up_" + id, mid, pic, Color(0.10, 0.09, 0.22) if locked else Color.WHITE, 0.0)
		var y := f.end.y + 30.0 * u
		if locked:
			Ui.pic(self, "g_lock", Vector2(0, y + 26.0 * u), 62.0 * u, Color(1, 1, 1, 0.55))
		else:
			var name_ := String(def.name)
			var fs := int(31.0 * u)
			var room := w - 40.0 * u
			while Ui.width(Ui.BOLD, name_, fs) > room and fs > 10:
				fs -= 1
			Ui.say(self, Ui.BOLD, name_, Vector2(0, y), fs, Pal.INK, 0.5)
			_pips(y + 27.0 * u, u)
			_price(Vector2(0, h * 0.5 - 40.0 * u), u, can, done)
		if fresh:
			var q := Vector2(w * 0.5 - 34.0 * u, -h * 0.5 + 26.0 * u)
			draw_circle(q + Vector2(2, 5) * u, 31.0 * u, Color(0, 0, 0, 0.3))
			draw_circle(q, 31.0 * u * (1.0 + 0.05 * sin(_t * 5.0)), Pal.VIOLET)
			draw_arc(q, 26.0 * u, 0, TAU, 28, Color(1, 1, 1, 0.7), 2.0 * u, true)
			Ui.say(self, Ui.BOLD, "NEW", q, int(25.0 * u), Pal.PAPER, 0.5)
		if done or _mark < 1.0:
			_postmark(u, done)
		draw_set_transform(Vector2.ZERO)

	func _paper(r: Rect2, col: Color) -> void:
		var t := Ui.tex("stamp")
		if t == null:
			draw_rect(r, col)
			return
		var i := Ui.info("stamp")
		var s := r.size.x / float(i[0])
		draw_texture_rect(t, Rect2(r.position - Vector2(i[2], i[2]) * s, Vector2(float(i[0]) + 2.0 * float(i[2]), float(i[1]) + 2.0 * float(i[2]) + float(i[3])) * s), false, col)

	## Ink on the same paper: its grain shows through.
	func _print(r: Rect2, col: Color) -> void:
		var t := Ui.tex("stamp")
		if t == null:
			draw_rect(r, col)
			return
		var s := t.get_size()
		draw_texture_rect_region(t, r, Rect2(s * Vector2(0.16, 0.14), s * Vector2(0.68, 0.68 * r.size.y / r.size.x * s.x / s.y)), col)

	func _rays(r: Rect2, col: Color) -> void:
		var c := r.get_center()
		var a0 := _t * 0.12
		var n := 12
		for i in n:
			var a := a0 + TAU * i / n
			var p := PackedVector2Array([c])
			for e: float in [a, a + TAU / n * 0.5]:
				var d := Vector2.from_angle(e)
				var q := minf(absf(r.size.x * 0.5 / d.x) if absf(d.x) > 0.001 else 1e6, absf(r.size.y * 0.5 / d.y) if absf(d.y) > 0.001 else 1e6)
				p.append(c + d * q)
			draw_colored_polygon(p, col)

	func _pips(y: float, u: float) -> void:
		var n := int(def.max)
		var lv := Game.level(id)
		var d := minf(21.0 * u, (size.x - 44.0 * u) / n)
		for i in n:
			var p := Vector2((i - (n - 1) * 0.5) * d, y)
			if i < lv:
				Ui.glow(self, p, d * 1.2, Color("ffb020"), 0.55)
			Ui.pic(self, "bulb_on" if i < lv else "bulb_off", p, d * 0.94, Color.WHITE if i < lv else Color(1, 1, 1, 0.75))

	func _price(c: Vector2, u: float, can: bool, done: bool) -> void:
		if done:
			return
		var cost := Game.price(id)
		var txt := Ui.short(cost)
		var fs := int(38.0 * u)
		var tw := Ui.width(Ui.BIG, txt, fs) + fs * 1.18
		if cost == 0:                                          # Madame has paid for this one
			var g := Rect2(c.x - 62.0 * u, c.y - 27.0 * u, 124.0 * u, 54.0 * u)
			Ui.shadow(self, g, Vector2(2, 7) * u, 0.45, 0.24)
			Ui.nine(self, "btn_face", g, Pal.VIOLET.lerp(Color.WHITE, 0.08 * _hover), 0.42 * u)
			Ui.say(self, Ui.BIG, "free", c, fs, Pal.PAPER, 0.5, 0, Color.BLACK, Vector2(0, 3) * u, Color(0.05, 0.02, 0.1, 0.5))
			_struck(Vector2(c.x + 66.0 * u, c.y - 30.0 * u), u)
			return
		var r := Rect2(c.x - tw * 0.5 - 22.0 * u, c.y - 27.0 * u, tw + 44.0 * u, 54.0 * u)
		if can:
			var beat := 1.0 + 0.02 * sin(_t * 5.0) + 0.05 * _hover
			r = Rect2(c - r.size * 0.5 * beat, r.size * beat)
			Ui.shadow(self, r, Vector2(2, 7) * u, 0.45, 0.24)
			Ui.nine(self, "btn_face", r, Pal.RED.lerp(Color.WHITE, 0.08 * _hover), 0.42 * u)
			Ui.money(self, txt, c, fs, Pal.PAPER, 0.5, Game.level("foil") > 0)
		else:
			# not yet: the tag fills up with what you have
			var q := Ui.rounded(r, 13.0 * u)
			draw_colored_polygon(q, Color(0.74, 0.73, 0.79))
			var part := Rect2(r.position, Vector2(maxf(r.size.x * _bar, 26.0 * u), r.size.y))
			draw_colored_polygon(Ui.rounded(part, 13.0 * u), Color("d9a83c"))
			Ui.say(self, Ui.BIG, txt, Vector2(c.x + fs * 0.59, c.y), fs, Color("3b2c14"), 0.5)
			Ui.pic(self, "coin_foil" if Game.level("foil") > 0 else "coin", Vector2(c.x - tw * 0.5 + fs * 0.5, c.y), fs * 1.05)
		if Game.d.offer > 0:
			_struck(Vector2(r.end.x, r.position.y - 3.0 * u), u)

	## What it used to cost, crossed out on a violet sticker.
	func _struck(at: Vector2, u: float) -> void:
		var txt := Ui.short(Game.full_price(id))
		var fs := int(23.0 * u)
		var w := Ui.width(Ui.BOLD, txt, fs) + 18.0 * u
		var r := Rect2(at.x - w * 0.5, at.y - 15.0 * u, w, 30.0 * u)
		draw_colored_polygon(Ui.rounded(r, 9.0 * u), Pal.VIOLET)
		Ui.say(self, Ui.BOLD, txt, at, fs, Color(1, 1, 1, 0.85), 0.5)
		draw_line(Vector2(r.position.x + 5.0 * u, at.y + 5.0 * u), Vector2(r.end.x - 5.0 * u, at.y - 5.0 * u), Color("ffd76a"), 2.6 * u, true)

	func _postmark(u: float, done: bool) -> void:
		var t := clampf(_mark * 0.9 / 0.15, 0.0, 1.0)
		var s := lerpf(2.4, 1.0, t * t)
		var fade := t * (0.88 if done else 0.88 * (1.0 - smoothstep(0.55, 1.0, _mark)))
		if fade <= 0.01:
			return
		var c := Vector2(size.x * 0.10, size.y * 0.02)
		var col := Color(0.12, 0.10, 0.30, fade)
		draw_set_transform(size * 0.5 + c, -0.28, Vector2.ONE * s)
		var ra := 62.0 * u
		draw_arc(Vector2.ZERO, ra, 0, TAU, 48, col, 5.0 * u, true)
		draw_arc(Vector2.ZERO, ra * 0.72, 0, TAU, 40, col, 2.5 * u, true)
		for i in 4:
			var pts := PackedVector2Array()
			for j in 15:
				pts.append(Vector2(-ra * 1.02 - j * 6.0 * u, (i - 1.5) * 17.0 * u + sin(j * 0.95) * 4.5 * u))
			draw_polyline(pts, col, 3.5 * u, true)
		Ui.say(self, Ui.BOLD, "MAX" if done else "PAID", Vector2(0, 0), int((40.0 if done else 34.0) * u), col, 0.5)
