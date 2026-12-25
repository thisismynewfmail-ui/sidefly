class_name MapScreen
extends Control
## In front of the pop-up book: a caption on sticks that counts down the metres, and in browse mode the arrows to leaf
## through the districts and fly to another one.

signal finished
signal travel(world: int)

var book: Book
var board: Hang
var on := false
var browse := false
var info := {}
var page := 0                             ## shown on the caption
var _t := 0.0
var _plan: Array = []                     ## what happens next: [seconds, callable]
var _wait := 0.0
var _left := 0.0                          ## metres on the caption
var _want := 0.0
var _title := ""
var _line := ""
var _flip := 1.0
var _fresh := false
var go: Btn
var back: Btn
var prev: Btn
var next: Btn


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	board = Hang.new()
	board.from = Hang.From.BELOW
	board.size = Vector2(940, 158)
	board.k = 0.85
	add_child(board)
	var f := Caption.new()
	f.of = self
	f.size = board.size
	board.add_child(f)
	go = Btn.make("Fly here", Vector2(290, 96), Pal.RED, "hangar", 44)
	go.pressed.connect(func() -> void:
		if on and browse:
			on = false
			travel.emit(page))
	add_child(go)
	back = Btn.make("Back", Vector2(220, 84), Pal.BLUE, "back", 40)
	back.pressed.connect(func() -> void:
		if on:
			on = false
			finished.emit())
	add_child(back)
	prev = Btn.make_round("back", 104.0, Pal.BLUE)
	prev.pressed.connect(func() -> void: leaf(-1))
	add_child(prev)
	next = Btn.make_round("next", 104.0, Pal.BLUE)
	next.pressed.connect(func() -> void: leaf(1))
	add_child(next)


## After a throw: the letter hops from where it was to where it is.
func open(data: Dictionary) -> void:
	info = data
	browse = false
	_begin()
	var w: int = info.world
	var opened: bool = info.has("unlocked")
	var un: int = int(info.unlocked) - 1 if opened else Game.d.unlocked
	book.prepare(w, info.from, un)
	page = w
	_say_world(w)
	_left = maxf(book_len(w) - float(info.from), 0.0)
	_want = _left
	var to: float = book_len(w) if info.gate and w < 6 else float(info.to)
	_plan = [[0.55, func() -> void:
		book.hop(w, info.from, to)
		_want = maxf(book_len(w) - to, 0.0) if w < 6 else to]]
	if info.gate and opened:
		var n: int = info.unlocked
		_plan.append([-1.0, func() -> void: _cheer()])
		_plan.append([1.15, func() -> void:
			book.unlock(n)
			page = n
			_fresh = true
			_say_world(n)
			_left = book_len(n)
			_want = _left
			Audio.sfx("unlock")
			board.knock(0.4)])
		_plan.append([1.5, func() -> void: book.hop_to(Book.book_x(w, book_len(w)), Book.book_x(n, 0.0))])
		_plan.append([-1.0, func() -> void: pass])
		_plan.append([2.0, func() -> void: _done()])
	else:
		if info.gate:
			_plan.append([-1.0, func() -> void: _cheer()])
		_plan.append([-1.0, func() -> void: pass])
		_plan.append([1.55 if not info.gate else 2.0, func() -> void: _done()])


	_steps = _plan.size()

var _steps := 0


## From the menu: leaf through the book.
func open_browse() -> void:
	browse = true
	_begin()
	info = {}
	book.prepare(Game.d.world, Game.d.x[Game.d.world], Game.d.unlocked)
	page = Game.d.world
	leaf(0)


func _begin() -> void:
	on = true
	visible = true
	_t = 0.0
	_fresh = false
	_flip = 1.0
	_plan = []
	_wait = 0.0
	for b: Btn in [go, back, prev, next]:
		b.visible = browse
	_layout()
	board.come(0.4)
	Audio.sfx("map", 0.6)
	if not book.step.is_connected(_on_step):
		book.step.connect(_on_step)


func _on_step(kind: String) -> void:
	if not visible:
		return
	match kind:
		"hop": Audio.sfx("throw", 0.35, 1.3)
		"land":
			Audio.sfx("step", 0.7)
			board.knock(0.10)


func shut() -> void:
	on = false
	visible = false
	board.now(false)


func leaf(d: int) -> void:
	page = clampi(page + d, 0, mini(Game.d.unlocked, 6))
	_say_world(page)
	book.focus_x = Book.book_x(page, 0.0) + (Book.PAGE * 0.45 if page < 6 else 4.0)
	prev.visible = page > 0
	next.visible = page < mini(Game.d.unlocked, 6)
	go.text = "Fly here" if page != Game.d.world else "Go on"
	if d != 0:
		Audio.sfx("fold", 0.5, 1.2)


static func book_len(w: int) -> float:
	return Worlds.get_def(w).length if w < 6 else 0.0


func _say_world(w: int) -> void:
	var def := Worlds.get_def(w)
	_title = def.name
	_line = def.line
	_flip = 0.0


func _cheer() -> void:
	var w: int = info.world
	Audio.sfx("award", 0.8)
	book.pin_medal(w)
	board.knock(-0.3)


func _done() -> void:
	if not on:
		return
	on = false
	board.leave()
	finished.emit()


func _layout() -> void:
	var s := size
	var w := minf(980.0, s.x - 60.0)
	board.size = Vector2(w, 158)
	(board.get_child(0) as Control).size = board.size
	board.home = Vector2((s.x - w) * 0.5, s.y - (212.0 if not browse else 320.0))
	go.position = Vector2(s.x - go.size.x - 36.0, s.y - go.size.y - 30.0)
	back.position = Vector2(36.0, s.y - back.size.y - 34.0)
	prev.position = Vector2(34.0, s.y * 0.42)
	next.position = Vector2(s.x - 138.0, s.y * 0.42)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		_hurry()
		accept_event()


func _unhandled_input(e: InputEvent) -> void:
	if not on or not visible or e.is_echo():
		return
	if browse:
		if e.is_action_pressed("ui_left") or e.is_action_pressed("brake"): leaf(-1)
		elif e.is_action_pressed("ui_right") or e.is_action_pressed("dive"): leaf(1)
		elif e.is_action_pressed("ui_cancel"): back.push()
		elif e.is_action_pressed("ui_accept"): go.push()
		else: return
		get_viewport().set_input_as_handled()
	elif e.is_action_pressed("skip"):
		_hurry()
		get_viewport().set_input_as_handled()


func _hurry() -> void:
	if browse or not on or _t < 0.3:
		return
	if book.busy:
		book.hurry()
	else:
		_wait = 99.0


func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	_flip = minf(_flip + dt * 4.0, 1.0)
	_layout()
	book.tick(dt)
	if not browse and page < 6 and not _fresh:           # the metres run down exactly as the letter hops
		_left = maxf(book_len(page) - Book.metres(page, book.x_now), 0.0)
		if not book.busy and _plan.size() < _steps:
			_left = _want
	else:
		_left = lerpf(_left, _want, 1.0 - exp(-dt * 5.0))
		if absf(_left - _want) < 0.6:
			_left = _want
	if on and not browse and not _plan.is_empty():
		var p: Array = _plan[0]
		if float(p[0]) < 0.0:                    # wait for the hop
			if not book.busy:
				_plan.pop_front()
				_wait = 0.0
				(p[1] as Callable).call()
		else:
			_wait += dt
			if _wait >= float(p[0]):
				_plan.pop_front()
				_wait = 0.0
				(p[1] as Callable).call()


class Caption extends Control:
	var of: MapScreen

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_d: float) -> void:
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var o := of
		var w := size.x
		var h := size.y
		var ink := Color("2a1a10")
		var a := Ui.ease_out(o._flip)
		var y := h * 0.42
		var i := o.page
		var title_w := Ui.width(Ui.BIG, o._title, 58)
		var fs := 58 if title_w < w * 0.52 else int(58.0 * w * 0.52 / title_w)
		if o._fresh:
			Ui.say(self, Ui.HAND, "a new district!", Vector2(58, 30), 34, Color("a02818", a))
			y += 8
		Ui.say(self, Ui.BIG, o._title, Vector2(56, y), fs, Color(ink, a), 0.0, 0, Color.BLACK, Vector2(0, 3), Color(1, 0.9, 0.7, 0.35 * a))
		Ui.say(self, Ui.TEXT, o._line, Vector2(58, y + 46), 30, Color(ink, 0.8 * a))
		var x := w - 58.0
		if o.browse:
			if i < 6:
				var cls: int = Game.d["class"][i]
				var cr := 0
				for c: int in Game.d.cranes:
					if c / 3 == i: cr += 1
				var le := 0
				for c: int in Game.d.letters:
					if c / 2 == i: le += 1
				var bx := x
				if cls > 0:
					Ui.pic(self, "medal_%d" % cls, Vector2(bx - 46, h * 0.5), 118.0)
					bx -= 118.0
				Ui.pic(self, "crane_gold", Vector2(bx - 124, h * 0.32), 52.0)
				Ui.say(self, Ui.BOLD, "%d / 3" % cr, Vector2(bx - 88, h * 0.32), 32, ink)
				Ui.pic(self, "letter", Vector2(bx - 124, h * 0.68), 46.0)
				Ui.say(self, Ui.BOLD, "%d / 2" % le, Vector2(bx - 88, h * 0.68), 32, ink)
			return
		if i < 6:
			var next_ := "the Moon" if i == 5 else String(Worlds.get_def(i + 1).name)
			var n := Ui.num(roundi(o._left)) + " m"
			if o._want <= 0.0 and o._left < 1.0:
				Ui.say(self, Ui.BIG, "Delivered!", Vector2(x, h * 0.45), 56, Color("a02818"), 1.0)
			else:
				Ui.say(self, Ui.BIG, n, Vector2(x, y), 58, Color("a02818"), 1.0, 0, Color.BLACK, Vector2(0, 3), Color(1, 0.9, 0.7, 0.35))
				Ui.say(self, Ui.TEXT, "to " + next_, Vector2(x, y + 46), 30, Color(ink, 0.8), 1.0)
		else:
			Ui.say(self, Ui.BIG, Ui.num(roundi(o._left)) + " m", Vector2(x, y), 58, Color("a02818"), 1.0)
			Ui.say(self, Ui.TEXT, "past the edge of the map", Vector2(x, y + 46), 30, Color(ink, 0.8), 1.0)
