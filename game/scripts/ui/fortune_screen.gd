class_name FortuneScreen
extends Control
## The words and the numbers around Madame Crease: what can lie under a flap, what one more fold would be worth, and how
## likely the paper is to hold. All of it is printed, and all of it is true.

signal finished
signal greeted                                 ## she is up, the lights are on

enum Phase {OFF, ENTER, ASK, FEED, CORNER, SPELL, FLAPS, SHOW, TABLE, FOLD, PAID}

const HEAD := 128.0
const FOOT := 134.0
const COATS: Array[Color] = [Color("e8543f"), Color("3f7fd8"), Color("eda71f"), Color("2bc4a6")]

var bench: Workshop
var shop: Shop
var phase := Phase.OFF
var p: Parlour
var doors: Hang
var ladder: Hang
var main_: Btn
var back: Btn
var flock := 0                                 ## cranes as shown; the ones in the air do not count yet
var four: Array[String] = []
var id := ""                                   ## the fortune on the board
var n := 0                                     ## folds so far
var words := ""
var small := ""
var song_after := "title"                      ## what plays when we leave
var heat := 0.0                                ## for the music: how exciting it is
var flock_at := Vector2.ZERO

var _px := Vector2(-1, -1)
var _px_t := 0.0                               ## seconds since the pointer moved
var _typed := 0.0
var _babble := 0.0
var _bump := 0.0
var _chirps := 0
var _in := 0.0                                 ## the buttons, 0 below the edge
var _grab := 0.0
var _pull := 0.0
var _t := 0.0
var _luck := 0.0
var _hint := 0.0                               ## the hand that shows how to fold
var _letters: Array[Dictionary] = []
var _coins: Array[Dictionary] = []
var _slips: Array[Dictionary] = []
var _face: Doors
var _rungs: Ladder
var _front: Front


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	doors = Hang.new()
	doors.k = 0.9
	add_child(doors)
	_face = Doors.new()
	_face.of = self
	doors.add_child(_face)
	ladder = Hang.new()
	ladder.k = 0.9
	add_child(ladder)
	_rungs = Ladder.new()
	_rungs.of = self
	ladder.add_child(_rungs)
	main_ = Btn.make("Feed her", Vector2(330, 100), Pal.VIOLET, "", 40)
	main_.pressed.connect(_on_main)
	add_child(main_)
	back = Btn.make("Back", Vector2(250, 92), Pal.BLUE, "back", 44)
	back.pressed.connect(_on_back)
	add_child(back)
	_front = Front.new()
	_front.of = self
	_front.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_front)
	resized.connect(func() -> void: if phase != Phase.OFF: _layout())


func wide() -> bool:
	return size.x > size.y * 1.25


## The free wall beside the booth, or below it on a tall screen.
func _column() -> Rect2:
	if wide():
		var w := clampf(size.x * 0.3125, 400.0, 600.0)
		return Rect2(size.x - w - 34.0, HEAD, w, size.y - HEAD - FOOT)
	return Rect2(22.0, size.y * 0.565, size.x - 44.0, size.y * 0.435 - FOOT - 8.0)


func _layout() -> void:
	var c := _column()
	for h: Hang in [doors, ladder]:
		h.size = c.size
		h.home = c.position
	_face.size = c.size
	_rungs.size = c.size
	_buttons()


# --- in and out --------------------------------------------------------------------------------------------------------------------

func open(song: String) -> void:
	song_after = song
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	phase = Phase.ENTER
	heat = 0.0
	words = ""
	small = ""
	_in = 0.0
	_px_t = 99.0
	_coins.clear()
	_slips.clear()
	_letters.clear()
	bench.call_on(true)
	if p != bench.parlour:
		p = bench.parlour
		p.letter.connect(_on_letter)
		p.ate.connect(_on_ate)
	flock = Game.d.flock
	_luck = Game.fold_luck()
	_layout()
	Audio.play_song("fortune", 1.0)
	p.enter(flock, Game.d.cranes.size(), Game.can_fold())
	await p.wait(1.30)
	doors.come()
	await p.wait(0.95)
	var first: bool = Game.d.told == 0
	_ask("free" if Game.house_treat() and not first else ("meet" if first else ("hello" if Game.can_fold() else "sleep")))
	greeted.emit()


func _on_back() -> void:
	match phase:
		Phase.ASK: _leave()
		Phase.TABLE: _keep()


func _leave() -> void:
	phase = Phase.OFF
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	words = ""
	doors.leave()
	ladder.leave()
	p.leave()
	Audio.play_song(song_after)
	await get_tree().create_timer(0.30).timeout
	bench.call_on(false)
	finished.emit()
	await get_tree().create_timer(Workshop.GLIDE).timeout
	if phase == Phase.OFF:
		visible = false


## Gone at once, without a bow.
func shut() -> void:
	phase = Phase.OFF
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	doors.now(false)
	ladder.now(false)


# --- her turn, your turn ------------------------------------------------------------------------------------------------------------

func _ask(line: String) -> void:
	phase = Phase.ASK
	p.rush = 1.0
	heat = 0.0
	id = ""
	var can := Game.can_fold()
	p.sleepy = 0.0 if can else 0.72
	p.risk = -1.0
	ladder.leave()
	doors.come()
	_buttons()
	if line != "":
		say(line)


func _buttons() -> void:
	var W := size.x
	var bw := 250.0
	main_.pic = ""
	main_.icon = ""
	main_.sub = ""
	main_.pull = 0.0
	back.sub = ""
	match phase:
		Phase.TABLE, Phase.FOLD:
			back.text = "Keep it"
			back.icon = "check"
			back.sub = _amount(n) + (" coins" if String(Fortunes.get_def(id).kind) == "coins" else "")
			bw = 270.0
			back.visible = phase == Phase.TABLE
			main_.visible = phase == Phase.TABLE and more()
			main_.text = "Fold it again"
			main_.sub = "holds %d times in 100" % roundi(100.0 * chance())
			main_.col = Pal.RED
			main_.enabled = true
			back.pull = 0.0 if more() else 1.0
		Phase.ASK, Phase.ENTER:
			back.text = "Back"
			back.icon = "back"
			back.visible = true
			back.pull = 0.0
			main_.visible = true
			main_.col = Pal.VIOLET
			main_.pic = "crane"
			main_.enabled = Game.can_fold()
			main_.pull = 1.0 if Game.d.told == 0 and Game.can_fold() else 0.0
			if Game.house_treat():
				main_.text = "On the house"
				main_.sub = "this one is free"
			else:
				main_.text = "Feed her " + Fortunes.count(Game.birds_needed())
				main_.sub = "you have %d" % flock if flock != 1 else "you have one"
		_:
			main_.visible = false
			back.visible = false
	var c := _column()
	var down := (1.0 - Ui.pop(_in)) * 190.0
	back.size = Vector2(bw, 92)
	back.position = Vector2(W - bw - 36.0, size.y - 92.0 - 26.0 + down)
	if wide():
		var room := back.position.x - 22.0 - c.position.x
		main_.size = Vector2(clampf(room, 210.0, 360.0), 100)
		main_.position = Vector2(back.position.x - 22.0 - main_.size.x, size.y - 100.0 - 24.0 + down * 1.2)
	else:
		main_.size = Vector2(clampf(back.position.x - 24.0 - 36.0, 240.0, 600.0), 104)
		main_.position = Vector2(back.position.x - 24.0 - main_.size.x, size.y - 104.0 - 22.0 + down * 1.2)
	var fs := 42 if wide() else 48
	while Ui.width(main_.font, main_.text, fs) + (fs * 1.25 if main_.pic != "" else 0.0) > main_.size.x - 44.0 and fs > 20:
		fs -= 1
	main_.font_size = fs


func _on_main() -> void:
	match phase:
		Phase.ASK: _feed()
		Phase.TABLE: _fold(false)


func _feed() -> void:
	var free := Game.house_treat()
	var got := Game.deal()
	if got.is_empty():
		return
	four = got
	phase = Phase.FEED
	hush()
	_buttons()
	_free_meal = free
	_eaten = 0
	_plates = clampi(int(Game.d.table.paid), 1, p.on_roof())
	await p.feed(free, _plates)
	say("fed")
	await p.wait(0.75)
	say("corner")
	p.rush = 1.0
	phase = Phase.CORNER
	p.corners = true

var _free_meal := false
var _plates := 3               ## birds one sees being eaten: at most the ones that fit on the roof
var _eaten := 0


func _on_ate() -> void:
	if _free_meal:
		return
	_eaten += 1
	flock = maxi(int(Game.d.flock) + int(Game.d.table.get("paid", 0)) * (_plates - _eaten) / _plates, 0)
	_bump = 1.0


func _pick_corner(i: int) -> void:
	phase = Phase.SPELL
	hush()
	_coat = COATS[i]
	Audio.sfx("click", 0.7)
	await p.spell(i)
	await p.wait(0.28)
	for l in _letters:
		l.out = 0.0
	await p.serve(four)
	say("flap")
	p.rush = 1.0
	phase = Phase.FLAPS
	p.flaps = true

var _coat := Color.WHITE


func _on_letter(ch: String, _i: int) -> void:
	_letters.append({"ch": ch, "t": 0.0, "out": -1.0, "from": _spot(p.mouth_point()), "lean": randf_range(-0.16, 0.16)})


func _pick_flap(i: int) -> void:
	phase = Phase.SHOW
	hush()
	id = four[i]
	n = 0
	Game.pick_fortune(id)
	var f := Fortunes.get_def(id)
	_face.lit = id
	await p.open_flap(i)
	_seen(id)
	speak(String(f.name) + ". " + String(f.text))
	await p.wait(0.42)
	for q in four:
		_seen(q)
	await p.open_rest(i)
	await p.wait(1.15)
	_rungs.reset()
	doors.leave()
	await p.lay(id, _amount(0), i, unit() * FoldSheet.W0)
	ladder.come()
	p.rush = 1.0
	await p.wait(0.45)
	_table("fold")


func _seen(what: String) -> void:
	if Game.first_time("ft_" + what):
		_face.pop_[what] = 1.0


## The sheet lies there. Once more, or not?
func _table(line: String) -> void:
	phase = Phase.TABLE
	p.rush = 1.0
	_luck = Game.fold_luck()
	p.risk = clampf((0.95 - chance()) / 0.60, 0.0, 1.0) if more() else 0.0
	heat = clampf(n / 5.0, 0.0, 1.0)
	_hint = 0.0
	_buttons()
	if line != "":
		say(line)


## The chance that the next fold holds.
func chance() -> float:
	return Fortunes.hold(n, _luck)


## There is a fold left, and it would be worth something.
func more() -> bool:
	return n < Fortunes.FOLDS and _worth(n + 1) > _worth(n)


func _worth(k: int) -> int:
	var t: Dictionary = Game.d.table
	return Fortunes.amount(id, k, int(t.get("base", _rungs.base)), int(t.get("left", _rungs.left)))


func _amount(k: int) -> String:
	var t: Dictionary = Game.d.table
	return Fortunes.say(id, k, int(t.get("base", _rungs.base)), int(t.get("left", _rungs.left)))


func _fold(by_hand: bool) -> void:
	phase = Phase.FOLD
	_buttons()
	hush()
	Game.first_time("folded")
	if not by_hand:
		await p.bring_over()
	await p.hold_breath()
	var next := _amount(n + 1)
	var out := Game.fold()
	match out:
		"held", "seven":
			n += 1
			_rungs.step(n)
			await p.holds(next, out == "seven")
			_table("seven" if out == "seven" else ("six" if n == 6 else ("thick" if n >= 3 else ("held" if randf() < 0.6 else "fold"))))
			if out == "seven":
				Audio.sfx("mad_laugh", 0.9)
		"mended":
			_rungs.jolt()
			await p.mends()
			_table("mended")
			await get_tree().create_timer(1.2).timeout
			p.untape()
		"torn":
			_rungs.collapse()
			ladder.knock(0.5)
			await p.tears()
			say("pity" if Game.d.torn_row >= 2 else "torn")
			await p.wait(0.9)
			ladder.leave()
			p.clear()
			await p.wait(0.5)
			_ask("more" if Game.can_fold() else "full")


func _keep() -> void:
	phase = Phase.PAID
	_buttons()
	var f := Fortunes.get_def(id)
	var kind := String(f.kind)
	var before := Game.coins()
	var r := Game.keep()
	if r.is_empty():
		_ask("")
		return
	var won := int(r.amount)
	if kind == "coins":
		shop.owed += Game.coins() - before
	say("keep" if n < Fortunes.FOLDS else "seven")
	p.untape()
	var at := _spot(p.page_point(Vector3(0, 0, 5)))
	await p.cash_in()
	ladder.leave()
	doors.come()
	match kind:
		"coins":
			_fountain(won, at)
			await p.wait(1.5 + 0.03 * _coins.size())
		"cranes":
			_chirps = 0
			await p.hatch(won, p.under(bench.cam, flock_at, 14.0), _on_hatched)
			flock = Game.d.flock
		_:
			_slips.append({"id": id, "text": String(r.say), "t": 0.0, "from": at})
			if kind == "secret":
				await p.reveal_secret()
			await p.wait(1.9 if kind != "secret" else 1.0)
	p.clear()
	p.perch(Game.d.flock)
	small = Fortunes.numbers(Game.dice)
	speak(Fortunes.slip(_found(), Game.dice), true)
	_ask("")


func _found() -> Dictionary:
	var out := {}
	for k: String in Game.d.album:
		out[k] = true
	return out


func _on_hatched(share: int) -> void:
	flock += share
	_bump = 1.0
	_chirps += 1
	Audio.note("chirp", mini(_chirps, 10), 0.6)


## Coins jump out of the paper and into the purse.
func _fountain(won: int, at: Vector2) -> void:
	var many := clampi(int(6.0 + 3.6 * log(float(won)) / log(2.0) * 0.6), 8, 34)
	for i in many:
		var a := randf_range(-2.5, -0.64)
		_coins.append({"t": -0.042 * i, "a": at + Vector2(randf_range(-40, 40), randf_range(-20, 20)), "up": Vector2.from_angle(a) * randf_range(180, 420) * size.y / 1080.0,
			"val": (i + 1) * won / many - i * won / many, "i": i})
	Audio.sfx("payout", 0.7)


# --- what she says ----------------------------------------------------------------------------------------------------------------------

func say(what: String) -> void:
	var line := Fortunes.talk(what)
	speak(line % Fortunes.count(Game.birds_needed()) if line.contains("%s") else line)


func speak(line: String, slip := false) -> void:
	words = line
	if not slip:
		small = ""
	_typed = 0.0
	_babble = 0.0
	p.say(line.length() / 40.0)


func hush() -> void:
	words = ""
	small = ""


# --- the pointer --------------------------------------------------------------------------------------------------------------------------

func _gui_input(e: InputEvent) -> void:
	if phase == Phase.OFF:
		return
	if e is InputEventMouseMotion:
		_px = e.position
		_px_t = 0.0
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_px = e.position
		_px_t = 0.0
		if e.pressed:
			_press()
		else:
			_release()
		accept_event()


func _press() -> void:
	match phase:
		Phase.CORNER:
			var c := p.corner_at(bench.cam, _px)
			if c >= 0:
				_pick_corner(c)
		Phase.FLAPS:
			var f := p.flap_at(bench.cam, _px)
			if f >= 0:
				_pick_flap(f)
		Phase.TABLE:
			if _on_edge(_px) and more():
				p.held = true
				_grab = p.sheet.edge.x - p.sheet_at(bench.cam, _px).x
				_pull = 0.0
				Audio.sfx("grab", 0.5)
		Phase.ENTER, Phase.FEED, Phase.SPELL, Phase.SHOW, Phase.FOLD, Phase.PAID:
			p.rush = 3.2
			_typed = 999.0


func _release() -> void:
	if p.held and phase == Phase.TABLE:
		if p.sheet.p > 0.5:
			p.held = false
			_fold(true)
		else:
			p.let_go()


## The half that is folded over next.
func _on_edge(px: Vector2) -> bool:
	var q := p.sheet_at(bench.cam, px)
	return absf(q.y) < FoldSheet.height(n) * 0.5 + 1.0 and q.x > -0.4 and q.x < FoldSheet.width(n) * 0.5 + 1.6


func _unhandled_input(e: InputEvent) -> void:
	if phase == Phase.OFF or not e.is_pressed() or e.is_echo() or not is_visible_in_tree() or mouse_filter == Control.MOUSE_FILTER_IGNORE:
		return
	if e.is_action("ui_accept"):
		match phase:
			Phase.ASK, Phase.TABLE:
				if main_.visible: main_.push()
				else: back.push()
			Phase.CORNER: _pick_corner(maxi(p.hover, 0))
			Phase.FLAPS: _pick_flap(maxi(p.hover, 0))
			_: p.rush = 3.2
		get_viewport().set_input_as_handled()
	elif e.is_action("pause") or e.is_action("ui_cancel"):
		if phase == Phase.ASK:
			back.push()
		get_viewport().set_input_as_handled()
	elif phase == Phase.TABLE and e.is_action("ui_right"):
		back.push()
	elif phase == Phase.CORNER or phase == Phase.FLAPS:
		var d := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_down", "ui_up"))
		if d != Vector2.ZERO:
			_px_t = 99.0
			Audio.sfx("hover", 0.4)
			if phase == Phase.CORNER:
				var s := Maw.SIDE[maxi(p.hover, 0)]
				s = Vector2(signf(d.x) if d.x != 0.0 else s.x, signf(d.y) if d.y != 0.0 else s.y)
				p.hover = Maw.SIDE.find(s)
			else:
				p.hover = (0 if d.y > 0.0 else 2) if absf(d.y) > absf(d.x) else (1 if d.x > 0.0 else 3)


# --- every frame ----------------------------------------------------------------------------------------------------------------------------

func _process(dt: float) -> void:
	if not visible:
		return
	dt = minf(dt, 0.05)
	_t += dt
	_px_t += dt
	_bump = move_toward(_bump, 0.0, dt * 2.4)
	_in = move_toward(_in, 1.0 if phase != Phase.OFF and phase != Phase.ENTER else 0.0, dt * 2.6)
	var down := (1.0 - Ui.pop(_in)) * 190.0
	if _in < 1.0 or main_.position.y != _main_y:
		_buttons()
		_main_y = main_.position.y
	_speak(dt)
	for l in _letters:
		l.t += dt
		if l.out >= 0.0:
			l.out += dt
	_letters = _letters.filter(func(l: Dictionary) -> bool: return l.out < 0.9)
	_fly(dt)
	if p == null or phase == Phase.OFF:
		return
	if _px_t < 4.0:
		p.point(bench.cam, _px)
	else:
		p.pointer = p.pointer.lerp(Vector3(2.0 + 9.0 * sin(_t * 0.23), 22.0 + 4.0 * sin(_t * 0.31), 22.0), 1.0 - exp(-dt * 1.5))
	match phase:
		Phase.CORNER:
			if _px_t < 0.1:
				_over(p.corner_at(bench.cam, _px))
		Phase.FLAPS:
			if _px_t < 0.1:
				_over(p.flap_at(bench.cam, _px))
		Phase.TABLE:
			_hint += dt
			if p.held:
				var x := p.sheet_at(bench.cam, _px).x + _grab * (1.0 - p.sheet.p)
				p.drag(p.sheet.progress_at(x), dt)
				if int(p.sheet.p * 9.0) != int(_pull * 9.0):
					Audio.sfx("sheet", 0.16, 1.5 + 0.6 * p.sheet.p, 0.0)
				_pull = p.sheet.p
				if p.sheet.p > 0.70:
					p.held = false
					_fold(true)
	var hand := phase == Phase.CORNER and p.hover >= 0 or phase == Phase.FLAPS and p.hover >= 0 or phase == Phase.TABLE and more() and _px.x >= 0.0 and _on_edge(_px)
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if hand else Control.CURSOR_ARROW

var _main_y := -1.0


func _over(i: int) -> void:
	if i != p.hover:
		p.hover = i
		if i >= 0:
			Audio.sfx("hover", 0.45, 1.0 + 0.08 * i)


func _speak(dt: float) -> void:
	if words == "" or _typed >= words.length():
		return
	var was := int(_typed)
	_typed += dt * 42.0 * (p.rush if p else 1.0)
	_babble -= dt
	if _babble <= 0.0 and phase != Phase.OFF:
		_babble = randf_range(0.42, 0.60)
		var q := words.ends_with("?") and was == 0
		Audio.sfx("mad_ask" if q else "mad_say", 0.55, randf_range(0.92, 1.16), 0.0)
		if q:
			_babble = 9.0


## Coins to the purse, slips to their doors.
func _fly(dt: float) -> void:
	for i in range(_coins.size() - 1, -1, -1):
		var c := _coins[i]
		c.t += dt / 0.78
		if c.t >= 1.0:
			shop.owed = maxi(shop.owed - int(c.val), 0)
			Audio.note("coin", mini(int(c.i), 15), 0.42)
			_coins.remove_at(i)
	for i in range(_slips.size() - 1, -1, -1):
		_slips[i].t += dt
		if _slips[i].t >= SLIP:
			_face.lit = _slips[i].id
			_face.pop_[_slips[i].id] = 1.0
			doors.knock(0.12)
			Audio.sfx("stamp", 0.8)
			_slips.remove_at(i)

const SLIP := 1.75


## A point of the workshop on the screen.
func _spot(at: Vector3) -> Vector2:
	return bench.cam.unproject_position(at)


## Pixels for one unit at her table.
func unit() -> float:
	return size.y / (2.0 * Stage.HALF * maxf(bench.cam.position.z - 14.0, 1.0))


# --- the boards -------------------------------------------------------------------------------------------------------------------------------

## Eight little doors: what may lie under a flap, how far each has been folded, and what is still running.
class Doors extends Control:
	var of: FortuneScreen
	var lit := ""
	var pop_ := {}                                ## id -> 1..0, just changed

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(dt: float) -> void:
		for k: String in pop_.keys():
			pop_[k] = move_toward(pop_[k], 0.0, dt * 1.6)
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var cols := 2 if h > w * 0.9 else 4
		var rows := 8 / cols
		var pad := 26.0
		var head := clampf(h * 0.095, 44.0, 78.0)
		Ui.say(self, Ui.HAND, "What paper knows", Vector2(w * 0.5, pad * 0.6 + head * 0.5), int(head * 0.60), Color("3a2413"), 0.5)
		var cw := (w - pad * 2.0) / cols
		var ch := (h - pad * 1.7 - head) / rows
		for i in 8:
			_cell(Fortunes.LIST[i], Rect2(pad + (i % cols) * cw, pad * 0.7 + head + (i / cols) * ch, cw, ch).grow(-7.0), i)

	func _cell(f: Dictionary, r: Rect2, i: int) -> void:
		var id_ := String(f.id)
		var known: bool = Game.d.seen.has("ft_" + id_)
		var bump: float = pop_.get(id_, 0.0)
		var on := lit == id_ and of.phase in [Phase.SHOW, Phase.PAID, Phase.ASK]
		var c := r.get_center()
		var turn := 0.012 * sin(i * 2.3 + 0.7) + 0.05 * bump * sin(bump * 16.0)
		draw_set_transform(c, turn, Vector2.ONE * (1.0 + 0.10 * bump))
		var q := Rect2(-r.size * 0.5, r.size)
		var u := minf(r.size.y / 150.0, r.size.x / 250.0)
		Ui.shadow(self, q.grow(-3.0), Vector2(3, 8), 0.45, 0.35)
		var tone: Color = Help.INK.get(String(f.ink), Help.INK.violet)
		if on:
			Ui.glow(self, Vector2.ZERO, r.size.x * 0.75, Color("ffd76a"), 0.55)
		if not known:                                       # shut: a little door, folded like everything here
			Ui.nine(self, "paper", q, Color(0.40, 0.33, 0.66), 0.7)
			var e := q.grow(-11.0 * u)
			for s: PackedVector2Array in [PackedVector2Array([e.position, e.end]), PackedVector2Array([Vector2(e.end.x, e.position.y), Vector2(e.position.x, e.end.y)])]:
				draw_line(s[0] + Vector2(0, 2) * u, s[1] + Vector2(0, 2) * u, Color(0.10, 0.06, 0.24, 0.45), 2.4 * u, true)
				draw_line(s[0], s[1], Color(0.80, 0.72, 1.0, 0.24), 1.8 * u, true)
			draw_rect(e, Color(0.80, 0.72, 1.0, 0.20), false, 2.0 * u)
			var o := 31.0 * u
			draw_circle(Vector2(0, 2.5 * u), o, Color(0.10, 0.06, 0.24, 0.45))
			draw_circle(Vector2.ZERO, o, Color(0.26, 0.20, 0.47))
			Ui.say(self, Ui.BIG, "?", Vector2(0, 1.0 * u), int(46.0 * u), Color(0.72, 0.64, 0.96), 0.5)
			draw_set_transform(Vector2.ZERO)
			return
		Ui.nine(self, "paper", q, Color.WHITE, 0.7)
		if r.size.x < r.size.y * 1.15:                     # a tall door: the picture above its name
			_tall(f, q, tone, bump)
			draw_set_transform(Vector2.ZERO)
			return
		var side := minf(r.size.y - 26.0 * u, r.size.x * 0.40)
		var box := Rect2(q.position + Vector2(13.0, 13.0) * u, Vector2(side, r.size.y - 26.0 * u))
		draw_rect(box, tone)
		draw_rect(box.grow(-4.0 * u), Color(1, 1, 1, 0.45), false, 2.0 * u)
		var mid := box.get_center()
		var ps := minf(box.size.x, box.size.y) * (0.94 + 0.05 * sin(of._t * 2.2 + i))
		Ui.pic(self, String(f.pic), mid + Vector2(3, 5) * u, ps, Color(0.05, 0.03, 0.14, 0.35))
		Ui.pic(self, String(f.pic), mid, ps)
		var x := box.end.x + 13.0 * u
		var room := q.end.x - x - 10.0 * u
		var ns := int(29.0 * u)
		var ls := Ui.lines(Ui.BOLD, String(f.name), room, ns)
		while ls.size() > 2 and ns > 12:
			ns -= 1
			ls = Ui.lines(Ui.BOLD, String(f.name), room, ns)
		var y := -r.size.y * 0.5 + 34.0 * u if ls.size() > 1 else -r.size.y * 0.5 + 44.0 * u
		for l in ls:
			Ui.say(self, Ui.BOLD, l, Vector2(x, y), ns, Pal.INK)
			y += ns * 0.98
		# seven creases, inked as far as this one was ever folded
		_creases(id_, Vector2(x + 3.5 * minf(room / 7.0, 18.0 * u), r.size.y * 0.5 - 31.0 * u), minf(room / 7.0, 18.0 * u), u, tone)
		_badge(f, mid.x, q, q.end.y - 14.0 * u, u)
		draw_set_transform(Vector2.ZERO)

	func _creases(id_: String, at: Vector2, step: float, u: float, tone: Color) -> void:
		var best := int(Game.d.fold_log.get(id_, 0))
		for k in 7:
			var c := at + Vector2((k - 3.0) * step, 0)
			draw_circle(c, 5.6 * u, Color(Pal.INK, 0.16))
			if k < best:
				draw_circle(c, 5.6 * u, Color("eda71f") if best >= 7 else tone)

	## What of it is still waiting to be used, taped under the picture.
	func _badge(f: Dictionary, x: float, q: Rect2, y: float, u: float) -> void:
		var badge := _running(f)
		if badge == "":
			return
		var fs := int(27.0 * u)
		var bw := Ui.width(Ui.BOLD, badge, fs) + 26.0 * u
		var b := Rect2(maxf(x - bw * 0.5, q.position.x - 5.0 * u), y - 20.0 * u, bw, 40.0 * u)
		Ui.shadow(self, b, Vector2(2, 5) * u, 0.4, 0.2)
		draw_colored_polygon(Ui.rounded(b, 12.0 * u), Pal.VIOLET)
		Ui.stitches(self, b.grow(-4.0 * u), 9.0 * u, Color(1, 1, 1, 0.65), 0.0, 1.8 * u, 7.0 * u, 5.0 * u)
		Ui.say(self, Ui.BOLD, badge, b.get_center(), fs, Pal.PAPER, 0.5)

	func _tall(f: Dictionary, q: Rect2, tone: Color, _bump: float) -> void:
		var u := q.size.x / 190.0
		var box := Rect2(q.position + Vector2(13, 13) * u, Vector2(q.size.x - 26.0 * u, minf(q.size.x * 0.72, q.size.y - 84.0 * u)))
		draw_rect(box, tone)
		draw_rect(box.grow(-4.0 * u), Color(1, 1, 1, 0.45), false, 2.0 * u)
		var ps := minf(box.size.x, box.size.y) * 0.94
		Ui.pic(self, String(f.pic), box.get_center() + Vector2(3, 5) * u, ps, Color(0.05, 0.03, 0.14, 0.35))
		Ui.pic(self, String(f.pic), box.get_center(), ps)
		var fs := int(28.0 * u)
		var ls := Ui.lines(Ui.BOLD, String(f.name), q.size.x - 22.0 * u, fs)
		while ls.size() > 2 and fs > 12:
			fs -= 1
			ls = Ui.lines(Ui.BOLD, String(f.name), q.size.x - 22.0 * u, fs)
		var low := q.end.y - 20.0 * u
		var y := (box.end.y + low) * 0.5 - 4.0 * u - (ls.size() - 1) * fs * 0.49
		for l in ls:
			Ui.say(self, Ui.BOLD, l, Vector2(0, y), fs, Pal.INK, 0.5)
			y += fs * 0.98
		_creases(String(f.id), Vector2(0, low), 17.0 * u, u, tone)
		_badge(f, 0.0, q, box.end.y - 6.0 * u, u)

	func _running(f: Dictionary) -> String:
		match String(f.kind):
			"throws":
				var left := int(Game.d.fortunes.get(f.id, 0))
				return "" if left == 0 else ("%d throw%s" % [left, "" if left == 1 else "s"])
			"offer":
				if Game.d.gratis > 0:
					return "%d free" % Game.d.gratis
				return "" if Game.d.offer == 0 else "%d%% off" % Game.d.offer
			"secret":
				var k := 0
				for w in 6:
					k += Game.beacons(w).size()
				return "" if k == 0 else "%d lit" % k
		return ""


## Seven rungs. Every fold is one step up, and the number on the right is the chance to get there.
class Ladder extends Control:
	var of: FortuneScreen
	var base := 20
	var left := 1
	var _hop := 1.0
	var _fall := -1.0
	var _jolt := 0.0
	var _from := 0
	var _spin: Array[float] = []

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		for i in 9:
			_spin.append(randf_range(-1.0, 1.0))

	func reset() -> void:
		var t: Dictionary = Game.d.table
		base = int(t.get("base", 20))
		left = int(t.get("left", 1))
		_hop = 1.0
		_fall = -1.0
		_from = 0

	func step(to: int) -> void:
		_from = to - 1
		_hop = 0.0

	func jolt() -> void:
		_jolt = 1.0

	func collapse() -> void:
		_fall = 0.0

	func _process(dt: float) -> void:
		_jolt = move_toward(_jolt, 0.0, dt * 2.0)
		if of.phase != Phase.FOLD:                      # she steps up when the paper has settled
			_hop = minf(_hop + dt / 0.38, 1.0)
		if _fall >= 0.0:
			_fall += dt
		if is_visible_in_tree():
			queue_redraw()

	static func tint(c: float) -> Color:
		if c >= 0.70:
			return Color("0f8d79").lerp(Color("5a9a2a"), clampf((0.95 - c) / 0.25, 0.0, 1.0))
		return Color("b07800").lerp(Color("cf2a1f"), clampf((0.70 - c) / 0.30, 0.0, 1.0))

	func _draw() -> void:
		var o := of
		var f := Fortunes.get_def(o.id)
		if f.is_empty():
			return
		var w := size.x
		var h := size.y
		var pad := 28.0
		var head := clampf(h * 0.205, 96.0, 172.0)
		var u := head / 172.0
		# what it is
		var box := Rect2(pad, pad * 0.9, head - 18.0, head - 18.0)
		var tone: Color = Help.INK.get(String(f.ink), Help.INK.violet)
		Ui.shadow(self, box, Vector2(3, 8), 0.4, 0.35)
		Ui.nine(self, "paper", box, Color.WHITE, 0.6)
		draw_rect(box.grow(-10.0 * u), tone)
		draw_rect(box.grow(-15.0 * u), Color(1, 1, 1, 0.5), false, 2.0)
		Ui.pic(self, String(f.pic), box.get_center() + Vector2(3, 5), box.size.x * 0.80, Color(0.05, 0.03, 0.14, 0.35))
		Ui.pic(self, String(f.pic), box.get_center(), box.size.x * 0.80)
		var x := box.end.x + 22.0
		var room := w - x - pad - 14.0
		var name_ := String(f.name)
		var fs := int(48.0 * u)
		while Ui.width(Ui.BIG, name_, fs) > room and fs > 18:
			fs -= 1
		Ui.say(self, Ui.BIG, name_, Vector2(x, box.position.y + 32.0 * u), fs, Color("2a1a10"))
		Ui.write(self, Ui.TEXT, String(f.text), Rect2(x, box.position.y + 62.0 * u, room, 90), int(29.0 * u), Color("4a3018"), HORIZONTAL_ALIGNMENT_LEFT, 1.0)
		var top := pad * 0.9 + head
		var rh := (h - top - pad * 0.9) / 8.0
		var now_ := o.n if _hop >= 1.0 and _from <= o.n else _from
		for k in range(7, -1, -1):
			_rung(k, Rect2(pad, h - pad * 0.9 - (k + 1) * rh, w - pad * 2.0, rh - 7.0), now_)
		if _fall < 0.0:
			# a crane sits on the rung that has been reached
			var e := Ui.ease_io(_hop)
			var y0 := h - pad * 0.9 - (_from + 0.5) * rh
			var y1 := h - pad * 0.9 - (o.n + 0.5) * rh
			var y := (lerpf(y0, y1, e) if _hop < 1.0 else y1) - 3.5 - sin(PI * _hop) * rh * 0.55
			var at := Vector2(pad + rh * 0.12, y)
			Ui.glow(self, at, rh * 0.9, Color("a06cff"), 0.5)
			Ui.pic(self, "crane", at, rh * (1.02 + 0.10 * sin(_hop * PI)), Color.WHITE, 0.05 * sin(o._t * 2.3) - 0.3 * sin(PI * _hop))

	func _rung(k: int, r: Rect2, now_: int) -> void:
		var o := of
		var c := r.get_center()
		var turn := 0.0
		if _fall >= 0.0:                                   # everything that was still to come, comes down
			var t := maxf(_fall - 0.05 * absi(k - o.n), 0.0)
			c += Vector2(_spin[k] * 120.0 * t, 1500.0 * t * t - 160.0 * t)
			turn = _spin[k] * 2.6 * t
		var here := k == now_ and _fall < 0.0
		var next := k == now_ + 1 and o.phase != Phase.FOLD and _hop >= 1.0
		var grow_ := 1.0 + (0.025 if here else 0.0)
		draw_set_transform(c + Vector2(sin(o._t * 70.0) * 5.0 * _jolt, 0), turn, Vector2.ONE * grow_)
		var q := Rect2(-r.size * 0.5, r.size)
		var col := Color(0.80, 0.78, 0.86)
		if k < now_:
			col = Color("efe0b4")
		elif here:
			col = Color("ffd76a")
		elif next:
			col = Color.WHITE
		elif k == 7:
			col = Color("d9c3ff")
		var rh := r.size.y
		Ui.shadow(self, q, Vector2(3, 6), 0.42 if here or next else 0.28, 0.3)
		Ui.nine(self, "paper", q, col, clampf(rh / 80.0, 0.35, 0.8))
		if next:
			Ui.stitches(self, q.grow(-7.0), 8.0, Color(Pal.RED, 0.85), o._t * 24.0, 2.4, 10.0, 7.0)
		var ink := Pal.INK if k <= now_ + 1 else Color(Pal.INK, 0.62)
		var x := q.position.x + rh * 0.86
		if k > 0:
			var m := Vector2(x + rh * 0.10, 0)
			draw_circle(m, rh * 0.30, Color(Pal.INK, 0.85 if k <= now_ else 0.30))
			Ui.say(self, Ui.BOLD, str(k), m, int(rh * 0.42), Pal.PAPER if k <= now_ else Color.WHITE, 0.5)
		x += rh * 0.58
		var fs := int(minf(rh * 0.56, 42.0))
		var txt := Fortunes.say(o.id, k, base, left)
		if k > now_ and Fortunes.amount(o.id, k, base, left) == Fortunes.amount(o.id, k - 1, base, left):       # nothing left to win up there
			if Fortunes.amount(o.id, k - 1, base, left) != Fortunes.amount(o.id, k - 2, base, left):
				Ui.say(self, Ui.HAND, "that is all there is", Vector2(x, 0), fs, Color(Pal.INK, 0.45))
			draw_set_transform(Vector2.ZERO)
			return
		if String(Fortunes.get_def(o.id).kind) == "coins":
			Ui.money(self, txt, Vector2(x, 0), fs, Color("7a4d00") if k <= now_ + 1 else Color(0.36, 0.27, 0.20, 0.8), 0.0, Game.level("foil") > 0)
		else:
			Ui.say(self, Ui.BIG, txt, Vector2(x, 0), fs, ink)
		if k > now_ and _fall < 0.0:
			var ch := Fortunes.hold(k - 1, o._luck)
			var t := "%d%%" % roundi(ch * 100.0)
			var tc := tint(ch)
			Ui.say(self, Ui.BOLD, t, Vector2(q.end.x - rh * 0.30, 0), int(minf(rh * (0.62 if next else 0.50), 44.0)), tc if next else Color(tc, 0.75), 1.0)
		elif k > 0 and k <= now_ and _fall < 0.0:
			Ui.pic(self, "g_check", Vector2(q.end.x - rh * 0.52, 0), rh * 0.52, Color("7a4d00"))
		draw_set_transform(Vector2.ZERO)


# --- on top of everything ------------------------------------------------------------------------------------------------------------------------

class Front extends Control:
	var of: FortuneScreen

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_d: float) -> void:
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var o := of
		if o.p == null:
			return
		var a := Ui.ease_out(clampf(o._in * 1.4, 0.0, 1.0))
		if a > 0.01:
			var r := o.shop.purse_r
			o.flock_at = Hud.crane_plate(self, Vector2(r.position.x - 18.0, r.position.y + 2.0 - 150.0 * (1.0 - a)), o.flock, 0, o._bump)
		_ball()
		_spelt()
		_strip()
		_teach()
		for c in o._coins:
			if c.t < 0.0:
				continue
			var from: Vector2 = c.a
			var to := o.shop.purse_at
			var mid: Vector2 = from + c.up
			var u: float = c.t
			var e := u * u * (3.0 - 2.0 * u)
			var q := from.lerp(mid, Ui.ease_out(u * 1.6)).lerp(to, smoothstep(0.30, 1.0, e))
			Ui.pic(self, "coin_foil" if Game.level("foil") > 0 else "coin", q, 50.0 * (0.7 + 0.3 * minf(u * 6.0, 1.0)), Color.WHITE, 7.0 * u + c.i)
		for s in o._slips:
			_slip(s)

	## The chance, in the crystal ball.
	func _ball() -> void:
		var o := of
		if o.phase != Phase.TABLE and o.phase != Phase.FOLD or not o.more() and o.phase == Phase.TABLE or o.p.sheet.torn:
			return
		var at := o._spot(o.p.ball_point())
		var k := o.unit() / 29.0
		var t := "%d%%" % roundi(o.chance() * 100.0)
		var beat := 1.0 + 0.03 * sin(o._t * lerpf(2.0, 11.0, clampf(o.p.risk, 0.0, 1.0)))
		draw_set_transform(at, 0.0, Vector2.ONE * k * beat)
		Ui.say(self, Ui.BIG, t, Vector2.ZERO, 44, Pal.INK, 0.5, 9, Color(1, 1, 1, 0.55))
		draw_set_transform(Vector2.ZERO)

	## R, E, D: out of her mouth and into a row.
	func _spelt() -> void:
		var o := of
		var many := o._letters.size()
		if many == 0:
			return
		var fs := int(clampf(o.size.y * 0.13, 84.0, 150.0))
		var step := fs * 0.86
		var mid := Vector2(o._spot(Parlour.AT + Vector3(0, 0, 18)).x, o.size.y * (0.80 if o.wide() else 0.47))
		for i in many:
			var l: Dictionary = o._letters[i]
			var to := mid + Vector2((i - (many - 1) * 0.5) * step, 8.0 * sin(o._t * 3.0 + i))
			var u := clampf(float(l.t) / 0.34, 0.0, 1.0)
			var at := (l.from as Vector2).lerp(to, Ui.ease_out(u)) + Vector2(0, -90.0 * sin(PI * u))
			var a := 1.0
			if l.out >= 0.0:
				at += Vector2(0, 900.0 * l.out * l.out - 200.0 * l.out)
				a = 1.0 - smoothstep(0.5, 0.9, l.out)
			draw_set_transform(at, float(l.lean) + (1.0 - u) * 2.0, Vector2.ONE * lerpf(0.3, 1.0, Ui.pop(u)))
			Ui.say(self, Ui.BIG, l.ch, Vector2.ZERO, fs, Color(o._coat, a), 0.5, int(fs * 0.20), Color(Pal.PAPER, a), Vector2(4, 10), Color(0.03, 0.02, 0.09, 0.45 * a))
		draw_set_transform(Vector2.ZERO)

	## Her words, on a strip of paper under her chin.
	func _strip() -> void:
		var o := of
		if o.words == "" or o._typed <= 0.0:
			return
		var c := o._column()
		var left_ := 40.0
		var right_ := c.position.x - 40.0 if o.wide() else o.size.x - 40.0
		if o.wide() and o.main_.visible:                        # in a small window the button reaches further left than the board
			right_ = minf(right_, o.main_.position.x - 26.0)
		var cx := clampf(o._spot(Parlour.AT + Vector3(0, 0, 18)).x, left_ + 200.0, right_ - 200.0)
		var fs := 42 if o.size.y > 760.0 else 34
		var room := minf(right_ - left_ - 100.0, 980.0)
		var ls := Ui.lines(Ui.HAND, o.words, room, fs)
		if ls.size() > 1:                                       # lines of the same length, no word left alone
			var lo := room * 0.45
			while room - lo > 6.0:
				var m := (room + lo) * 0.5
				if Ui.lines(Ui.HAND, o.words, m, fs).size() > ls.size(): lo = m
				else: room = m
			ls = Ui.lines(Ui.HAND, o.words, room, fs)
		var w := 0.0
		for l in ls:
			w = maxf(w, Ui.width(Ui.HAND, l, fs))
		w = maxf(w, 240.0) + 88.0
		var h := ls.size() * fs * 1.02 + 44.0 + (30.0 if o.small != "" else 0.0)
		var y := o.size.y - 34.0 - h if o.wide() else o.size.y * 0.545 - h
		cx = clampf(cx, left_ + w * 0.5, maxf(right_ - w * 0.5, left_ + w * 0.5))
		var u := Ui.pop(clampf(o._typed / 9.0, 0.0, 1.0))
		draw_set_transform(Vector2(cx, y + h * 0.5), 0.010 * sin(o._t * 1.3), Vector2(1.0, 1.0) * lerpf(0.86, 1.0, u))
		var r := Rect2(-w * 0.5, -h * 0.5, w, h)
		Ui.shadow(self, r, Vector2(5, 12), 0.45, 0.45)
		var tip := PackedVector2Array([Vector2(-26, r.position.y + 5), Vector2(6, r.position.y - 26), Vector2(20, r.position.y + 5)])
		draw_colored_polygon(tip, Color("f4efe2"))
		Ui.nine(self, "paper", r, Color.WHITE, 0.8)
		var left_c := int(o._typed)
		var ty := r.position.y + 22.0 + fs * 0.51
		for l in ls:
			var part := l.left(maxi(left_c, 0))
			left_c -= l.length() + 1
			Ui.say(self, Ui.HAND, part, Vector2(-Ui.width(Ui.HAND, l, fs) * 0.5, ty), fs, Color("3b1f63"))
			ty += fs * 1.02
		if o.small != "" and o._typed >= o.words.length():
			Ui.say(self, Ui.TEXT, o.small, Vector2(0, ty - fs * 0.20 + 6.0), 23, Color(0.78, 0.26, 0.20, 0.85), 0.5)
		draw_set_transform(Vector2.ZERO)

	## The first time: a hand shows that the paper can be folded by hand.
	func _teach() -> void:
		var o := of
		if o.phase != Phase.TABLE or o.p.held or Game.d.seen.has("folded") or o._hint < 0.8:
			return
		var u := fmod((o._hint - 0.8) / 1.9, 1.0)
		var e := Ui.ease_io(clampf((u - 0.12) / 0.62, 0.0, 1.0))
		var x := FoldSheet.width(o.n) * 0.5
		var at := o._spot(o.p.page_point(Vector3(lerpf(x, -x * 0.9, e), -1.0, 0.4 + 5.0 * sin(PI * e))))
		var a := smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.86, 1.0, u))
		Ui.pic(self, "hand_grab" if u > 0.1 and u < 0.78 else "hand_open", at + Vector2(16, 30), 120.0, Color(1, 1, 1, 0.92 * a), -0.2)

	## What was won flies to its little door.
	func _slip(s: Dictionary) -> void:
		var o := of
		var t: float = s.t
		var i := 0
		for k in 8:
			if Fortunes.LIST[k].id == s.id:
				i = k
		var c := o._column()
		var cols := 2 if c.size.y > c.size.x * 0.9 else 4
		var door := c.position + Vector2((i % cols + 0.5) / cols * c.size.x, c.size.y * (0.10 + 0.90 * (i / cols + 0.5) / (8 / cols)))
		var mid := Vector2(c.position.x * 0.52 if o.wide() else o.size.x * 0.5, o.size.y * (0.42 if o.wide() else 0.25))
		var from: Vector2 = s.from
		var a := Ui.pop(clampf(t / 0.45, 0.0, 1.0))
		var b := Ui.ease_io(clampf((t - 1.25) / (FortuneScreen.SLIP - 1.25), 0.0, 1.0))
		var at := from.lerp(mid, a).lerp(door, b) + Vector2(0, -120.0 * sin(PI * b))
		var k := lerpf(0.4, 1.75, a) * lerpf(1.0, 0.36, b)
		draw_set_transform(at, 0.04 * sin(t * 5.0) + 0.5 * b, Vector2.ONE)
		var w := Hud.slip(self, s.id, s.text, Vector2(5000, 5000), k)
		Hud.slip(self, s.id, s.text, Vector2(-w * 0.5, -31.0 * k), k)
		draw_set_transform(Vector2.ZERO)
