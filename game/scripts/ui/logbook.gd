class_name Logbook
extends Control
## Everything found so far, on one big board: stamps, the torn letter with the golden cranes, special items, papers.
## What is missing shows its shape and a hint, never its name.

signal closed
signal card(d: Dictionary)                 ## show this help card in full

const TABS := [["stamps", "Stamps", "g_star"], ["letter", "Letter", "g_letter"], ["charms", "Items", "g_eye"], ["papers", "Papers", "g_hangar"], ["help", "Handbook", "g_book"]]
const INK := Color("2a1a10")

var on := false
var tab := "stamps"
var board: Hang
var page: Page
var shut_: Btn
var flip: Btn                              ## from the stamps everybody can see to the secret ones and back
var _tabs: Array[Btn] = []
var _dim := 0.0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	board = Hang.new()
	board.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(board)
	page = Page.new()
	page.book = self
	board.add_child(page)
	for q: Array in TABS:
		var b := Btn.make(q[1], Vector2(270, 78), Pal.BLUE, String(q[2]).trim_prefix("g_"), 36)
		b.k = 0.62
		b.pressed.connect(func() -> void: turn(q[0]))
		board.add_child(b)
		_tabs.append(b)
	shut_ = Btn.make_round("close", 84.0, Pal.RED)
	shut_.pressed.connect(close)
	board.add_child(shut_)
	flip = Btn.make("Secrets", Vector2(270, 70), Pal.VIOLET, "eye", 34)
	flip.k = 0.62
	flip.pressed.connect(func() -> void:
		page.hidden_ones = not page.hidden_ones
		page.pick = -1
		page.t = 0.0
		page.build())
	board.add_child(flip)


func open(which := "stamps") -> void:
	on = true
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	turn(which)
	_layout()
	board.come(0.5)
	Audio.sfx("sheet", 0.7)


func turn(which: String) -> void:
	tab = which
	page.pick = -1
	page.reply = false
	page.hidden_ones = false
	page.t = 0.0
	for i in TABS.size():
		_tabs[i].hold = TABS[i][0] == which
		_tabs[i].col = Pal.BLUE if TABS[i][0] != which else Color("2b8bd6")
	Game.read_news({"stamps": "album:", "letter": "letter:", "charms": "charm:", "papers": "paper:", "help": "help:"}[which])
	if which == "letter":
		Game.read_news("crane:")
	page.build()


func close() -> void:
	if not on:
		return
	on = false
	board.leave()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Game.save()
	closed.emit()


func _layout() -> void:
	var s := size
	var w := minf(1560.0, s.x - 50.0)
	var h := minf(930.0, s.y - 70.0)
	board.size = Vector2(w, h)
	board.home = Vector2((s.x - w) * 0.5, (s.y - h) * 0.5 - 6.0)
	var n := _tabs.size()
	var bw := minf(280.0, (w - 200.0) / n - 12.0)
	for i in n:
		_tabs[i].size = Vector2(bw, 78)
		_tabs[i].font_size = 36 if bw > 250.0 else (28 if bw > 190.0 else 22)
		_tabs[i].position = Vector2(56.0 + i * (bw + 12.0), 30.0)
	shut_.position = Vector2(w - 120.0, 26.0)
	flip.visible = tab == "stamps"
	flip.text = "Stamps" if page.hidden_ones else "Secrets"
	flip.col = Pal.BLUE if page.hidden_ones else Pal.VIOLET
	flip.icon = "star" if page.hidden_ones else "eye"
	flip.position = Vector2(w - 56.0 - flip.size.x, h - 112.0)
	var r := Vector2(w - 100.0, h - 180.0)
	page.position = Vector2(50.0, 138.0)
	if page.size != r:
		page.size = r
		page.build()


func _unhandled_input(e: InputEvent) -> void:
	if on and e.is_action_pressed("pause") and not e.is_echo():
		close()
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	if not visible:
		return
	_dim = move_toward(_dim, 1.0 if on else 0.0, dt * 5.0)
	if on:
		_layout()
	elif _dim <= 0.0 and not board.visible:
		visible = false
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.02, 0.09, 0.66 * _dim))


class Page extends Control:
	var book: Logbook
	var cells: Array[Dictionary] = []      ## r, id, found, secret
	var pick := -1
	var t := 0.0
	var reply := false
	var hidden_ones := false               ## stamps: the secret half
	var _touch := false

	func _init() -> void:
		focus_mode = Control.FOCUS_ALL

	func build() -> void:
		cells.clear()
		var w := size.x
		var h := size.y - 96.0
		match book.tab:
			"stamps":
				var l := Album.LIST.filter(func(a: Dictionary) -> bool: return bool(a.get("secret", false)) == hidden_ones)
				_grid(l.size(), w, h, 264.0 / 312.0, 5, 12)
				for i in l.size():
					cells[i].merge({"id": l[i].id, "found": Game.d.album.has(l[i].id), "secret": hidden_ones, "def": l[i]})
			"charms":
				_grid(Charms.LIST.size(), w, h, 1.9 if w > 900.0 else 1.5, 2, 4)
				for i in Charms.LIST.size():
					var c := Charms.LIST[i]
					cells[i].merge({"id": c.id, "found": Game.has_charm(c.id)})
			"papers":
				_grid(Papers.LIST.size(), w, h, 1.55, 3, 6)
				for i in Papers.LIST.size():
					var c := Papers.LIST[i]
					cells[i].merge({"id": c.id, "found": Game.d.papers.has(c.id), "secret": c.get("secret", false)})
			"help":
				var l := Help.known()
				_grid(l.size(), w, h, 1.0, 5 if w > 900.0 else 3, 10)
				for i in l.size():
					cells[i].merge({"id": "", "found": true, "card": l[i]})
		queue_redraw()

	func _grid(n: int, w: float, h: float, ratio: float, c0: int, c1: int) -> void:
		var best := 0.0
		var cols := c0
		for c in range(c0, c1 + 1):
			var rows := ceili(float(n) / c)
			var u := minf(w / c, h / rows * ratio)
			if u > best:
				best = u
				cols = c
		var rows := ceili(float(n) / cols)
		var cw := minf(best, w / cols)
		var ch := cw / ratio
		var x0 := (w - cols * cw) * 0.5
		var y0 := (h - rows * ch) * 0.5
		for i in n:
			cells.append({"r": Rect2(x0 + (i % cols) * cw, y0 + (i / cols) * ch, cw, ch).grow(-cw * 0.035)})
		set_meta("cols", cols)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			_aim(e.position)
		elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			var was := pick
			_aim(e.position)
			if e.device != InputEvent.DEVICE_ID_EMULATION or was == pick or book.tab == "papers":
				act()
			if book.tab == "letter" and Game.d.reply:
				reply = not reply
				Audio.sfx("fold", 0.6)
			accept_event()
		elif e.is_action_pressed("ui_accept"):
			act()
			accept_event()
		else:
			for q: Array in [["ui_left", -1], ["ui_right", 1], ["ui_up", -int(get_meta("cols", 1))], ["ui_down", int(get_meta("cols", 1))]]:
				if e.is_action_pressed(q[0]) and not cells.is_empty():
					var to := pick + int(q[1])
					if to >= 0 and to < cells.size():
						pick = to
						Audio.sfx("hover", 0.3)
						accept_event()

	func _aim(p: Vector2) -> void:
		var to := -1
		for i in cells.size():
			if (cells[i].r as Rect2).has_point(p):
				to = i
		if to != pick:
			pick = to
			if to >= 0:
				Audio.sfx("hover", 0.25, randf_range(0.95, 1.1))

	func act() -> void:
		if pick < 0 or pick >= cells.size() or not cells[pick].found:
			return
		var id: String = cells[pick].id
		match book.tab:
			"charms":
				var on_: bool = Game.d.worn.has(id)
				Game.wear(id, not on_)
				Audio.sfx("stamp" if not on_ else "peel", 0.7)
			"papers":
				if Game.d.paper != id:
					Game.use_paper(id)
					Audio.sfx("fold", 0.8)
			"help": book.card.emit(cells[pick].card)

	func _process(dt: float) -> void:
		if is_visible_in_tree():
			t += dt
			queue_redraw()

	func _draw() -> void:
		match book.tab:
			"stamps": _stamps()
			"letter": _letter()
			"charms": _charms()
			"papers": _papers()
			"help": _help()

	func _help() -> void:
		for i in cells.size():
			var r: Rect2 = cells[i].r
			var c: Dictionary = cells[i].card
			var hot := i == pick
			var q := r.grow(-4.0 + (5.0 if hot else 0.0))
			Ui.shadow(self, q, Vector2(3, 7), 0.4, 0.3)
			Ui.nine(self, "paper", q, Color.WHITE, 0.6)
			var f := Rect2(q.position + Vector2(12, 12), Vector2(q.size.x - 24, q.size.y - 24 - q.size.y * 0.16))
			draw_rect(f, Help.INK.get(c.get("ink", "blue"), Help.INK.blue))
			draw_rect(f.grow(-4.0), Color(1, 1, 1, 0.45), false, 2.0)
			Ui.pic(self, c.pic, f.get_center(), f.size.y * (0.95 if hot else 0.88))
			var fs := int(q.size.x * 0.13)
			while Ui.width(Ui.BOLD, c.title, fs) > q.size.x - 20.0 and fs > 9: fs -= 1
			Ui.say(self, Ui.BOLD, c.title, Vector2(q.get_center().x, q.end.y - q.size.y * 0.09 - 3.0), fs, INK, 0.5)
		if pick >= 0:
			_line(cells[pick].card.title, "Click to read the whole card.")
		else:
			_line("%d cards" % cells.size(), "Everything you have met so far. More as you fly on.")

	func _line(a: String, b: String, col := Color("a02818")) -> void:
		var y := size.y - 34.0
		draw_line(Vector2(6, y - 44), Vector2(size.x - 6, y - 44), Color(INK, 0.25), 3.0)
		var fs := 40
		var room := size.x - (290.0 if book.tab == "stamps" else 0.0)
		while Ui.width(Ui.BIG, a, fs) + Ui.width(Ui.TEXT, b, 32 if fs > 28 else 24) + 60.0 > room and fs > 20:
			fs -= 2
		var w := Ui.say(self, Ui.BIG, a, Vector2(10, y), fs, col)
		Ui.say(self, Ui.TEXT, b, Vector2(w + 36, y), 32 if fs > 28 else 24, INK)

	func _stamps() -> void:
		for i in cells.size():
			var c := cells[i]
			var r: Rect2 = c.r
			var k := Ui.pop(clampf(t * 3.0 - i * 0.02, 0.0, 1.0))
			var hot := i == pick
			draw_set_transform(r.get_center(), (0.02 if i % 3 == 0 else -0.015) * (0.0 if hot else 1.0), Vector2.ONE * k * (1.10 if hot else 1.0))
			var q := Rect2(-r.size * 0.5, r.size)
			Ui.shadow(self, q.grow(-6), Vector2(3, 7), 0.4, 0.3)
			StampArt.draw(self, q, c.id, c.found, c.secret, t if hot else 0.0)
			draw_set_transform(Vector2.ZERO)
		if pick >= 0:
			var a: Dictionary = cells[pick].def
			if cells[pick].found:
				_line(a.name, a.text)
			elif a.get("secret", false):
				_line("?", a.hint, Pal.VIOLET_DARK)
			else:
				_line(a.name, a.text, Color(INK, 0.7))
		else:
			var got := cells.filter(func(c: Dictionary) -> bool: return c.found).size()
			_line("%d of %d" % [got, cells.size()], "secret stamps. Point at one for a hint." if hidden_ones else "stamps. Point at one to see what it takes.", Pal.VIOLET_DARK if hidden_ones else Color("a02818"))

	func _letter() -> void:
		var h := size.y
		var w := size.x
		var wide := w > 980.0
		var sheet := Rect2(6, 0, w * 0.63 if wide else w - 12.0, h - 14.0 if wide else h * 0.70)
		Ui.shadow(self, sheet, Vector2(6, 12), 0.4, 0.6)
		Ui.nine(self, "paper", sheet, Color("fff8ea"), 1.0)
		var x := sheet.position.x + 46.0
		var tw := sheet.size.x - 92.0
		if reply:
			Ui.write(self, Ui.HAND, Letter.REPLY, Rect2(x, sheet.position.y + 40, tw, h), int(clampf(h * 0.054, 24, 42)), Color("2c4a8a"), HORIZONTAL_ALIGNMENT_LEFT, 1.12)
		else:
			var fs := int(clampf(h * 0.044, 20, 34))
			while fs > 14:
				var need := 0.0
				for s: String in Letter.PIECES:
					need += Ui.lines(Ui.HAND, s, tw, fs).size() * fs * 1.12 + fs * 0.42
				if need < sheet.size.y - 50.0: break
				fs -= 1
			var y := sheet.position.y + 26.0
			for i in Letter.PIECES.size():
				var s: String = Letter.PIECES[i]
				var n := Ui.lines(Ui.HAND, s, tw, fs).size()
				if Game.d.letters.has(i):
					Ui.write(self, Ui.HAND, s, Rect2(x, y, tw, 100), fs, Color("274a9e"), HORIZONTAL_ALIGNMENT_LEFT, 1.12)
				else:
					var q := Rect2(x - 14, y + 2, minf(Ui.width(Ui.HAND, s, fs), tw) + 28.0, n * fs * 1.12 - 2.0)
					draw_colored_polygon(Ui.rounded(q, 8), Color(INK, 0.09))
					Ui.stitches(self, q, 8.0, Color(INK, 0.30), 0.0, 2.0, 9.0, 7.0)
					Ui.say(self, Ui.TEXT, "lost somewhere in %s" % (String(Worlds.LIST[i / 2].name) if i / 2 <= Game.d.unlocked else "a place you haven't seen"), Vector2(q.position.x + 18, q.get_center().y), int(fs * 0.78), Color(INK, 0.55))
				y += n * fs * 1.12 + fs * 0.42
		var cx := sheet.end.x + 40.0 if wide else 20.0
		var cy := 14.0 if wide else sheet.end.y + 20.0
		var cw := w - cx - 10.0
		Ui.say(self, Ui.BIG, "Golden cranes", Vector2(cx, cy + 22), 42, Color("8a5a08"))
		Ui.say(self, Ui.BOLD, "%d of 18" % Game.d.cranes.size(), Vector2(w - 10, cy + 24), 34, INK, 1.0)
		var row := (h - cy - 70.0) / 6.0 if wide else (h - cy - 60.0) / 3.0
		for i in 6:
			var ox := cx + (0.0 if wide else (i / 3) * cw * 0.5)
			var oy := cy + 58.0 + (i if wide else i % 3) * row + row * 0.5
			var open_: bool = i <= Game.d.unlocked
			Ui.say(self, Ui.BOLD, String(Worlds.LIST[i].name) if open_ else "?", Vector2(ox, oy), 30 if wide else 24, INK if open_ else Color(INK, 0.4))
			var gap := minf(78.0, row * 0.9)
			var ex := (w - 10.0 if wide else ox + cw * 0.46) - gap * 0.5
			for k in 3:
				var got: bool = Game.d.cranes.has(i * 3 + k)
				Ui.pic(self, "crane_gold", Vector2(ex - (2 - k) * gap, oy), gap * 0.95, Color.WHITE if got else Color(0.16, 0.10, 0.06, 0.28))

	func _charms() -> void:
		for i in cells.size():
			var c := cells[i]
			var r: Rect2 = c.r
			var d := Charms.LIST[i]
			var worn: bool = Game.d.worn.has(c.id)
			var hot := i == pick
			var q := r.grow(3.0 if hot and c.found else 0.0)
			Ui.shadow(self, q, Vector2(3, 8), 0.4, 0.4)
			Ui.nine(self, "paper", q, (Color("fff3cf") if worn else Color.WHITE) if c.found else Color(0.50, 0.47, 0.60), 0.7)
			var u := r.size.y / 190.0
			var pc := Vector2(r.position.x + r.size.y * 0.42, r.get_center().y)
			Ui.pic(self, "ch_" + String(c.id), pc, r.size.y * 0.74, Color.WHITE if c.found else Color(0.13, 0.11, 0.24, 0.9), 0.04 * sin(t * 3.0) if hot else 0.0)
			var x := r.position.x + r.size.y * 0.84
			var w := r.end.x - x - 18.0
			if c.found:
				var fs := int(30.0 * u)
				while Ui.width(Ui.BIG, d.name, fs) > w and fs > 12: fs -= 1
				Ui.say(self, Ui.BIG, d.name, Vector2(x, r.position.y + 38 * u), fs, INK)
				Ui.write(self, Ui.TEXT, d.text, Rect2(x, r.position.y + 60 * u, w, 100), int(25 * u), Color(INK, 0.9))
				Ui.say(self, Ui.BOLD, "WORN" if worn else ("wear it" if hot else ""), Vector2(r.end.x - 18, r.end.y - 24 * u), int(24 * u), Color("1d8f7c") if worn else Color("a02818"), 1.0)
				if worn:
					Ui.stitches(self, q.grow(-7), 12.0, Color("1d8f7c"), t * 14.0, 3.0)
			else:
				Ui.write(self, Ui.HAND, d.hint, Rect2(x, r.position.y + 34 * u, w, 100), int(27 * u), Color(0.94, 0.92, 1.0))
		_line("Wearing %d of %d" % [Game.d.worn.size(), Game.slots()], "Special items change how you fly. More room after district three and five." if Game.slots() < 3 else "Special items change how you fly.")

	func _papers() -> void:
		for i in cells.size():
			var c := cells[i]
			var r: Rect2 = c.r
			var used: bool = Game.d.paper == c.id
			var hot := i == pick
			var q := r.grow(3.0 if hot and c.found else 0.0)
			Ui.shadow(self, q, Vector2(3, 8), 0.4, 0.4)
			Ui.nine(self, "card", q, Color.WHITE if c.found else Color(0.7, 0.68, 0.8), 0.45)
			Ui.pic(self, "plane_" + String(c.id), r.get_center() + Vector2(0, -r.size.y * 0.06 - (3.0 * sin(t * 4.0) if hot else 0.0)), r.size.x * 0.76, Color.WHITE if c.found else Color(0.05, 0.05, 0.13), -0.10)
			var fs := int(r.size.x * 0.105)
			var s := String(Papers.LIST[i].name) if c.found else "?"
			while Ui.width(Ui.BOLD, s, fs) > r.size.x - 40.0 and fs > 10: fs -= 1
			Ui.say(self, Ui.BOLD, s, Vector2(r.get_center().x, r.end.y - r.size.y * 0.15), fs, Pal.PAPER if c.found else Color(1, 1, 1, 0.45), 0.5)
			if used:
				Ui.stitches(self, q.grow(-9), 12.0, Color("ffd76a"), t * 16.0, 3.5)
				Ui.pic(self, "g_check", Vector2(r.end.x - 30, r.position.y + 30), 44, Color("ffd76a"))
		if pick >= 0:
			var p := Papers.LIST[pick]
			if cells[pick].found:
				_line(p.name, "This is what you are folded from now." if Game.d.paper == p.id else "Click to fold yourself from this one.")
			else:
				_line("?", p.how, Pal.VIOLET_DARK)
		else:
			_line("%d of %d" % [Game.d.papers.size(), Papers.LIST.size()], "papers. Same plane, new skin.")
