extends Node
## The evening, from the title to the Moon: throw, fly, land, look at the map, every third time to the workshop, and again.
## Owns every screen and decides whose turn it is.

enum Now {TITLE, INTRO, STREET, LANDED, MAP, SHOP, BROWSE, ENDING, NIGHT}

const CODE := [KEY_UP, KEY_UP, KEY_DOWN, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_LEFT, KEY_RIGHT, KEY_B, KEY_A]

var now := Now.TITLE
var play: Play
var title: TitleScreen
var intro: Intro
var hud: Hud
var gesture: Help.Gesture
var landing: Landing
var postmark: Postmark
var map: MapScreen
var shop: Shop
var ending: Ending
var help: Help
var menus: Menus
var logbook: Logbook
var toasts: Toasts
var curtain: Curtain
var rules: Rules
var book: Book
var bench: Workshop
var fortune: FortuneScreen
var night: Night                         ## the night shift: only there while somebody works it
var night_hud: NightHud

var started := false                     ## the first street is built
var _info := {}                          ## the last finished throw
var _fumbles := 0
var _wait := 0.0                         ## how long the letter has been lying there
var _cards := 0                          ## help cards shown in this flight
var _itch := 0.0                         ## seconds since somebody tried to steer without flaps
var _itched := 0
var _keys: Array[int] = []
var _back := Now.STREET                  ## where the map or a menu returns to
var breath := Breath.new()


func _ready() -> void:
	play = Play.new()
	add_child(play)
	var shade := TextureRect.new()               # the corners of the box are dark
	shade.texture = Ui.tex("vignette")
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer(5).add_child(shade)
	var front := _layer(10)
	title = TitleScreen.new()
	title.play = play
	front.add_child(title)
	hud = Hud.new()
	hud.play = play
	front.add_child(hud)
	gesture = Help.Gesture.new()
	gesture.play = play
	front.add_child(gesture)
	landing = Landing.new()
	landing.hud = hud
	postmark = Postmark.new()
	postmark.play = play
	front.add_child(postmark)
	front.add_child(landing)
	intro = Intro.new()
	intro.play = play
	front.add_child(intro)
	ending = Ending.new()
	ending.play = play
	front.add_child(ending)
	var scene := _layer(20)
	map = MapScreen.new()
	scene.add_child(map)
	shop = Shop.new()
	scene.add_child(shop)
	fortune = FortuneScreen.new()
	fortune.shop = shop
	scene.add_child(fortune)
	scene.move_child(fortune, shop.get_index())            # under the purse: coins fly on top
	var over := _layer(60)
	logbook = Logbook.new()
	over.add_child(logbook)
	menus = Menus.new()
	over.add_child(menus)
	help = Help.new()
	over.add_child(help)
	toasts = Toasts.new()
	_layer(70).add_child(toasts)
	curtain = Curtain.new()
	add_child(curtain)
	rules = Rules.new()
	rules.play = play
	rules.toasts = toasts
	_wire()
	get_window().size_changed.connect(_fit)
	get_window().size_changed.connect(_unseen)
	Game.settings_changed.connect(_quality)
	breath.share = clampf(float(Game.setting("sharp")), 0.5, 1.0)
	_fit()
	curtain.shut()
	await _unpack(Game.d.world, Game.d.x[Game.d.world])
	play.open(Game.d.world, Game.d.x[Game.d.world])
	title.open(true)
	_warming(0.04)
	await get_tree().process_frame
	_warming(0.12)
	await get_tree().process_frame
	await Warm.all(play.stage.cam, func(f: float) -> void: _warming(0.2 + 0.8 * f))
	await _warm_cast()
	var t0 := Time.get_ticks_msec()
	while not play.stage.skyline.ready_() and Time.get_ticks_msec() - t0 < 4000:
		await get_tree().process_frame
	started = true
	Parcels.ready()
	curtain.way(-1.0)
	await curtain.open()
	if Game.refund > 0:                                     # Flight Controls used to have five steps
		toasts.piece("Flight Controls", "All in one stamp now", "up_steer", "%s coins for the others are back in your purse." % Ui.num(Game.refund))
		Game.refund = 0
	if not Game.settled.is_empty():                         # the game was closed in the middle of a fortune
		toasts.piece("Kept for you", "Madame Crease", "mad_shut", "%s: %s" % [Fortunes.get_def(Game.settled.id).name, Game.settled.say])
		Game.settled = {}


## The first start after an installation takes a moment, on slow machines a long one: the letter shows how far it is.
func _warming(f: float) -> void:
	Parcels.warm(f)
	var ms := Time.get_ticks_msec()
	if _warm_from == 0:
		_warm_from = ms
	elif ms - _warm_from > 350:
		curtain.way(f)

var _warm_from := 0


## In the browser a district may still be on its way. The box stays shut until it is here.
func _unpack(w: int, x: float) -> void:
	var id := Looks.district_id(w, x)
	var t := 0.0
	while not Parcels.here(id):
		t += get_process_delta_time()
		if t > 0.4:
			curtain.way(Parcels.share(id), "unpacking " + String(Worlds.get_def(w).name))
		await get_tree().process_frame
	curtain.way(-1.0)
	Parcels.keep(id)


func _layer(n: int) -> CanvasLayer:
	var l := CanvasLayer.new()
	l.layer = n
	add_child(l)
	return l


func _wire() -> void:
	play.grabbed.connect(_on_grabbed)
	play.thrown.connect(_on_thrown)
	play.happened.connect(_on_happened)
	play.rested.connect(_on_rested)
	play.fumbled.connect(_on_fumbled)
	title.play_pressed.connect(_on_play)
	title.want.connect(_on_title_wants)
	intro.finished.connect(_street)
	landing.finished.connect(_after_landing)
	map.finished.connect(_after_map)
	map.travel.connect(func(w: int) -> void:
		Game.travel(w)
		_to_street())
	shop.finished.connect(_after_shop)
	shop.bought.connect(_on_bought)
	shop.called.connect(_on_called)
	fortune.finished.connect(func() -> void: shop.step_aside(false))
	fortune.greeted.connect(_on_greeted)
	ending.finished.connect(_after_ending)
	hud.pause_pressed.connect(_pause)
	menus.closed.connect(_resume)
	menus.choice.connect(_on_choice)
	logbook.closed.connect(_resume)
	logbook.card.connect(func(d: Dictionary) -> void:
		help.touch = play.touch
		help.open(d))
	help.closed.connect(_resume)
	Audio.play_song("title", 0.0)


# --- fitting every window --------------------------------------------------------------------------------------------------------

## Text stays readable on small windows and phones: things get relatively bigger there.
func _fit() -> void:
	var w := Vector2(get_window().size)
	var s := minf(w.x / 1920.0, w.y / 1080.0)
	get_window().content_scale_factor = clampf(13.0 / (28.0 * maxf(s, 0.01)), 1.0, 2.0)
	breath.window(w)
	_quality()


func _quality() -> void:
	match String(Game.setting("quality")):
		"high": _sharpness(1.0)
		"low": _sharpness(0.6)
		"auto": _sharpness(breath.share)


## Keep it smooth: fewer pixels in the city when the machine is short of breath.
func _breathe(dt: float) -> void:
	if Game.setting("quality") != "auto" or curtain.busy or not started:
		breath.pause()
	elif breath.took(dt):
		Game.d.set.sharp = breath.share                          # the next evening starts with what this machine can do
		_sharpness(breath.share)


## New buffers: the first picture drawn into them has no light in it, so nobody gets to see that one.
func _sharpness(v: float) -> void:
	if is_equal_approx(get_viewport().scaling_3d_scale, v):
		return
	get_viewport().scaling_3d_scale = v
	_unseen()


func _unseen() -> void:
	RenderingServer.force_draw(false, 0.0)


# --- every frame ---------------------------------------------------------------------------------------------------------------------

func _process(dt: float) -> void:
	_breathe(dt)
	if Game.can_save:
		Game.d.time += dt
	var busy := help.on or menus.on != "" or logbook.on
	play.input_on = not busy and not curtain.busy and (now == Now.STREET or now == Now.TITLE)
	play.speed = 0.0 if busy and now in [Now.STREET, Now.LANDED] else move_toward(play.speed, 1.0, dt * 2.5)
	title.covered = busy
	hud.modest = now == Now.LANDED
	toasts.hush = curtain.busy or help.on or now == Now.ENDING or now == Now.NIGHT
	toasts.low = play.attic if now == Now.STREET else 0.0
	match now:
		Now.TITLE:
			Audio.mix(1.0, 0.0, 0.35)
		Now.STREET:
			var s := play.session
			match play.mode:
				Play.Mode.READY:
					_wait += dt
					Audio.mix(1.0, 0.0, 0.0)
				Play.Mode.HELD:
					_wait = 0.0
					Audio.mix(1.0, 0.45, 0.0)
				Play.Mode.FLIGHT:
					Audio.mix(1.0, 1.0, clampf(maxf((s.m.height - 12.0) / 26.0, 1.0 if s.boosted() or s.in_wave else 0.0), 0.0, 1.0))
			_coach()
		Now.LANDED: Audio.mix(1.0, 0.35, 0.0)
		Now.MAP, Now.BROWSE: Audio.mix(0.85, 0.0, 0.5)
		Now.SHOP:
			if fortune.phase == FortuneScreen.Phase.OFF:
				Audio.mix(0.9, 0.4, 0.0)
			else:
				Audio.mix(1.0, 0.25 + 0.75 * fortune.heat, clampf(fortune.heat * 3.0 - 1.8, 0.0, 1.0))
	if bench and bench.active:
		bench.tick(dt)


## Shows how to throw until it has worked, and again when somebody seems stuck.
func _coach() -> void:
	var first: bool = Game.d.throws_total == 0
	var stuck: bool = _fumbles >= 2 or _wait > 9.0 and Game.d.throws_total < 6
	gesture.on = play.mode == Play.Mode.READY and (first and _wait > 0.7 or stuck) and not help.on
	var h := ""
	if play.mode == Play.Mode.READY or play.mode == Play.Mode.HELD:
		if play.mode == Play.Mode.HELD and (first or _fumbles > 0):
			h = "it goes where your hand goes. Now throw it!"
		elif first:
			h = "take the letter and throw it"
		elif _fumbles >= 2:
			h = "let go while your hand is still moving"
		elif Game.d.throws_total == 1 and _wait < 12.0:
			h = "it stays where it lands. Keep going!"
	elif play.mode == Play.Mode.FLIGHT and not play.session.stats.steer:      # a key that does nothing has to say why
		if _itched < 3 and (Input.is_action_just_pressed("nose_up") or Input.is_action_just_pressed("nose_down")):
			_itch = 3.2
			_itched += 1
		if _itch > 0.0:
			h = "steering needs Flight Controls. The workshop has them!"
	_itch -= get_process_delta_time()
	hud.hint = h


## Fingers or a mouse: the hints say "tap" or "click".
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		play.touch = true
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION:
		play.touch = false
	Ui.fingers = play.touch


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and now == Now.TITLE:
		_keys.append(e.physical_keycode if e.physical_keycode else e.keycode)
		while _keys.size() > CODE.size():
			_keys.pop_front()
		if _keys == CODE and not Game.d.album.has("code"):
			Game.award("code")
			Game.find_paper("pixel")
			title.letters.blow(1.2)
	if curtain.busy or help.on or menus.on != "" or logbook.on:
		return
	if e.is_action_pressed("pause") and not e.is_echo() and now == Now.NIGHT and night:
		night.stop()
		get_viewport().set_input_as_handled()
	elif e.is_action_pressed("pause") and not e.is_echo() and now == Now.STREET:
		_pause()
		get_viewport().set_input_as_handled()
	elif now == Now.LANDED:
		if e.is_action_pressed("skip") and not e.is_echo() or e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			landing.hurry()
			get_viewport().set_input_as_handled()


# --- title ------------------------------------------------------------------------------------------------------------------------------

func _on_play() -> void:
	while curtain.busy:                                      # pressed while the box still opens: it counts
		await get_tree().process_frame
	if now != Now.TITLE:
		return
	title.close()
	if not Game.d.intro and Game.d.world == 0 and Game.d.throws_total == 0:
		now = Now.INTRO
		intro.open()
	else:
		_street()


func _on_title_wants(what: String) -> void:
	match what:
		"logbook": logbook.open("stamps")
		"papers": logbook.open("papers")
		"settings": menus.open("settings", "title")
		"map": _browse(Now.TITLE)
		"quit": _quit()
		"night": _on_moon()


## The box is closed and taped up for the night. A browser cannot be left from inside: there it stays closed, and quiet, until somebody
## wants it open again.
func _quit() -> void:
	if curtain.busy or now != Now.TITLE or _leaving:
		return
	_leaving = true
	Game.save()
	await curtain.seal()
	curtain.note("good night! Your letter waits here")
	await get_tree().create_timer(0.75).timeout
	if Parcels.page() == null:
		get_tree().quit()
		return
	Audio.stop_loops()
	Parcels.page().rest()
	get_tree().paused = true
	RenderingServer.render_loop_enabled = false
	while Parcels.page().resting():
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	get_tree().paused = false
	curtain.way(-1.0)
	title.open(true)
	_leaving = false
	await curtain.open()

var _leaving := false


func _to_title() -> void:
	hud.want = false
	gesture.on = false
	Game.save()
	await curtain.swap(func() -> void:
		await _lay_out()
		now = Now.TITLE
		title.open(true))


# --- the night shift: whoever wakes the Moon gets a job -------------------------------------------------------------------------------------

func _on_moon() -> void:
	if curtain.busy or now != Now.TITLE or night:
		return
	now = Now.NIGHT
	title.call_moon()
	await get_tree().create_timer(TitleScreen.CALL * 0.92).timeout
	await curtain.swap(func() -> void:
		title.close()
		await _open_night("two" if "night=two" in OS.get_cmdline_user_args() else "one"))      # for whoever works on the second stage: -- night=two


## Behind the shut box: the street is put away, the other one comes out. Begins as soon as the box opens.
func _open_night(stage: String) -> void:
	for id: String in ["night"] if stage == "one" else ["night", "night2"]:
		while not Parcels.here(id):
			curtain.way(Parcels.share(id), "by night post")
			await get_tree().process_frame
	play.visible = false
	play.process_mode = Node.PROCESS_MODE_DISABLED
	if night == null:
		curtain.way(0.0, "by night post")
		night = Night.new()
		add_child(night)
		night_hud = NightHud.new()
		night_hud.night = night
		night_hud.fingers.night = night
		night.hud = night_hud
		var front := title.get_parent()
		front.add_child(night_hud)
		night.halted.connect(func() -> void: menus.open("pause", "night"))
		night.over.connect(_on_night_over)
		night_hud.results.done.connect(_end_night)
	await night.open(stage, func(f: float) -> void: curtain.way(f, "by night post"))
	curtain.way(-1.0)
	Audio.play_song("night")
	night.begin()


func _on_night_over(how: String) -> void:
	match how:
		"next":
			Parcels.here("night2")
			await curtain.swap(func() -> void: await _open_night("two"))
		"done":
			if Game.d.night_best <= 0.0 or night.count.time < Game.d.night_best:
				Game.d.night_best = night.count.time
				Game.touch()
			night_hud.results.open(night.sum_up(), night.grade())


func _end_night() -> void:
	if now != Now.NIGHT or curtain.busy:
		return
	var done: bool = night.done
	await curtain.swap(func() -> void:
		night.close()
		night_hud.queue_free()
		night.queue_free()
		night = null
		night_hud = null
		await get_tree().process_frame
		NightSet.drop_all()
		play.process_mode = Node.PROCESS_MODE_INHERIT
		Audio.stop_loops()
		await _lay_out()
		now = Now.TITLE
		title.open(true))
	if done:
		Game.award("dead")
		Game.find_paper("dead")
	Game.save()


# --- the street ---------------------------------------------------------------------------------------------------------------------------

## The letter is lying there and the street is on the screen: ready when you are.
func _street() -> void:
	now = Now.STREET
	hud.want = true
	_wait = 0.0
	_fumbles = 0
	Audio.play_song(play.district)
	play.plane.set_paper(Game.d.paper)


## Everything out of the box and the street in its place, where the letter lies.
func _lay_out() -> void:
	await _unpack(Game.d.world, Game.d.x[Game.d.world])
	_leave_rooms()
	play.open(Game.d.world, Game.d.x[Game.d.world])
	_show_street()
	await _warm_cast()


## Some residents bring shaders of their own.
func _warm_cast() -> void:
	var c: Object = play.marks.cast
	if c and c.has_method("shaders") and not _warmed.has(play.district):
		_warmed[play.district] = true
		await Warm.these(play.stage.cam, c.call("shaders"))

var _warmed := {}


func _show_street() -> void:
	play.visible = true
	play.stage.cam.current = true


func _leave_rooms() -> void:
	if book: book.exit()
	if bench: bench.exit()
	map.shut()
	shop.shut()
	fortune.shut()


func _to_street() -> void:
	await curtain.swap(func() -> void:
		await _lay_out()
		_street())


func _on_grabbed() -> void:
	if now == Now.TITLE:
		title.letters.blow(0.12)


func _on_thrown(info: Dictionary) -> void:
	if now == Now.TITLE:
		title.letters.blow(1.6, play.held.x + 6.0)
		title.close()
		Game.d.intro = true
		_street()
	_cards = 0
	_fumbles = 0
	gesture.on = false
	hud.flight_started()
	if info.crisp:
		hud.shout("Crisp!", play.held + Vector2(3, 3), Color("ffd76a"), 84)


func _on_fumbled(why: String) -> void:
	if why == "still" or now == Now.STREET:
		_fumbles += 1
	if now == Now.STREET and _fumbles == 1 and why == "still":
		hud.shout("let go while it moves", play.held + Vector2(0, 5), Pal.PAPER, 48)


func _on_happened(e: Dictionary) -> void:
	hud.on_event(e)
	rules.on_event(e)
	match e.kind:
		&"gate":
			var n: int = int(Game.d.throws[play.world]) + 1
			postmark.word = "Delivered" if play.world != 6 else "Onwards"
			postmark.come(String(Worlds.get_def(play.world).name), "%s m in %d %s" % [Ui.num(int(play.gen.length)), n, "throw" if n == 1 else "throws"])
		&"power":
			_explain("pw_" + String(e.what), func() -> Dictionary: return Help.for_power(String(e.what)))
		&"bird":
			_explain("bird", func() -> Dictionary: return Help.BIRD)
		&"place" when e.what == &"snapper":
			_explain("snapper", func() -> Dictionary: return Help.SNAPPER)
		&"place":
			_explain("pl_" + String(e.what), func() -> Dictionary: return Help.for_power(String(e.what)))


## One card per flight at most, the first time something new turns up.
func _explain(key: String, make: Callable) -> void:
	if _cards > 0 or play.mode != Play.Mode.FLIGHT or not Game.first_time(key):
		return
	_cards += 1
	help.touch = play.touch
	help.open(make.call())


# --- coming down ----------------------------------------------------------------------------------------------------------------------------

func _on_rested(gate: bool, info: Dictionary) -> void:
	if now != Now.STREET:
		return
	now = Now.LANDED
	var first_moon: bool = gate and Game.d.world == 5 and not Game.d.finished
	_info = Game.finish_throw(play.session, gate, info.get("upside_down", false), info.get("nose_down", false))
	if title.gift and Game.d.throws_total == 5:
		Game.find_paper("gift")
	hud.owed = _info.total
	hud.want = true
	hud.flock_owed = _info.flock
	hud._chirps = 0
	play.items.deliver(_info.flock, func() -> Vector3:
		var q := play.at(hud.flock_at)
		return Vector3(q.x, q.y, 0.0), hud.bird_in)
	if first_moon:
		now = Now.ENDING
		hud.want = false
		hud.owed = 0
		play.items.rush()
		ending.open(_info)
		return
	landing.open(_info, _info.best)


func _after_landing() -> void:
	if now != Now.LANDED:
		return
	play.items.rush()
	hud.flock_owed = 0
	_to_map()


func _to_map() -> void:
	now = Now.MAP
	hud.want = false
	await curtain.swap(func() -> void:
		_room_book()
		map.open(_info))


## The street goes dark: nothing out there may move or light anything while we are in a room.
func _leave_street() -> void:
	play.visible = false
	play.mode = Play.Mode.OFF
	hud.want = false
	gesture.on = false
	Audio.stop_loops()


func _room_book() -> void:
	_leave_street()
	if bench: bench.exit()
	shop.shut()
	fortune.shut()
	if book == null:
		book = Book.new()
		add_child(book)
		map.book = book
	book.enter()


func _after_map() -> void:
	if now == Now.BROWSE:
		if _back == Now.TITLE:
			_to_title()
		else:
			_to_street()
		return
	if now != Now.MAP:
		return
	if Game.d.round >= 3 or _info.has("unlocked") and int(_info.unlocked) < 6:
		_to_shop()
	else:
		_to_street()


func _browse(from: Now) -> void:
	_back = from
	now = Now.BROWSE
	hud.want = false
	gesture.on = false
	if from == Now.TITLE:
		title.close()
	await curtain.swap(func() -> void:
		_room_book()
		map.open_browse())


# --- the workshop --------------------------------------------------------------------------------------------------------------------------------

func _to_shop() -> void:
	now = Now.SHOP
	await curtain.swap(func() -> void:
		_leave_street()
		if book: book.exit()
		map.shut()
		if bench == null:
			bench = Workshop.new()
			add_child(bench)
			shop.bench = bench
			fortune.bench = bench
		bench.enter()
		shop.open())
	if shop.first_visit:
		help.open({"title": "The Workshop", "kicker": "Every third throw", "ink": "red", "pic": "up_arm",
			"text": "Spend your coins on the letter. Tap a stamp to see what it does, tap it again to glue it on. In a hurry? Skip." if play.touch
				else "Spend your coins on the letter. Point at a stamp to see what it does, click it to glue it on. In a hurry? Skip."})


func _on_bought(id: String) -> void:
	if Game.first_time("up_" + id):
		await get_tree().create_timer(1.15).timeout
		if now == Now.SHOP and shop.on:
			help.touch = play.touch
			help.open(Help.for_upgrade(id))


func _on_called() -> void:
	if now != Now.SHOP or help.on or curtain.busy:
		return
	shop.step_aside(true)
	fortune.open(Audio.song)


func _on_greeted() -> void:
	if now == Now.SHOP and Game.first_time("madame"):
		help.touch = play.touch
		help.open(Help.MADAME)


func _after_shop() -> void:
	if now != Now.SHOP:
		return
	Game.d.round = 0
	Game.touch()
	Game.save()
	_to_street()


# --- the Moon ---------------------------------------------------------------------------------------------------------------------------------------

func _after_ending() -> void:
	_to_map()


# --- breaks --------------------------------------------------------------------------------------------------------------------------------------------

func _pause() -> void:
	if now != Now.STREET or curtain.busy or menus.on != "":
		return
	menus.flying = play.mode == Play.Mode.FLIGHT
	menus.open("pause", "play")


func _resume() -> void:
	if now == Now.NIGHT and night:
		night.go_on()


func _on_choice(what: String) -> void:
	match what:
		"map": _browse(Now.STREET)
		"logbook": logbook.open("stamps")
		"how": logbook.open("help")
		"title":
			if now == Now.NIGHT: _end_night()
			else: _to_title()
		"reset":
			Game.new_journey()
			toasts.clear()
			_to_title()


## For the tests: what is going on, in one line.
func describe() -> String:
	return "%s mode %s coins %d round %d world %d x %.0f help %s menu %s v %.1f" % [Now.keys()[now], Play.Mode.keys()[play.mode], Game.coins(), Game.d.round, Game.d.world, Game.d.x[Game.d.world], help.on, menus.on, play.session.m.speed() if play.session else 0.0]
