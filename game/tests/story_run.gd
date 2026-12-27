extends RefCounted
## Steps: [wait, s]  [until, STATE, most seconds]  [mode, MODE, most seconds]  [shot]  [say]
##        [btn, "words on it"]  [click, x, y]  [press, x, y]  [move, x, y, s]  [let]      (positions in shares of the window)
##        [get, "path.to.property"]  prints it        [touch, 1]  a finger instead of the mouse
##        [tap, key]  [down, key]  [up, key]     [finger, i, x, y]  [slide, i, x, y, s]  [lift, i]
##        [phase, NAME, most seconds]  [seed, n]  [four, id, id, id, id]  [corner, 0-3]  [flap, 0-3]  [over_flap, 0-3]  [fold_by_hand, how far]      (Madame Crease)
##        [snapper, metres before it, open or shut (1, 0), coins at stake]      puts the flying letter in front of the next one
##        [journey, skill, seconds between pictures, throws]    a pilot plays the real game: throw, land, map, shop, throw ...
##        [monkey, seconds, seed, seconds between pictures]    presses everything at the worst moment, then checks that one can still play
##        [jerk, x, y, x, y]  a whole swing between two pictures
##        [cards, 1]  read help cards while waiting, with a picture of each        [swing, seconds, degrees, how far]  throw with the mouse
##        [toss, [[dx, dy, seconds, picture?], ...]]  take the letter, move it to those places (shares of the height, from where it lay), let go
##        [ride, wagon 0-4]  puts the flying letter above the train that has just left      [birds, n]  so many cranes follow it
##        [buy, id]  [throw, power, degrees]  [put, x]  [call, "path.to.method", args...]  [set, "path.to.property", value]

const DT := 1.0 / 30.0
var tree: SceneTree
var main: Node
var out := ""
var mouse := Vector2.ZERO
var held := 0
var t := 0.0
var shots := 0
var fingers := {}
var return_to := 0.0
var cards := false
var by_touch := false


func send(e: InputEvent) -> void:
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func to_window(p: Vector2) -> Vector2:
	return p * Vector2(DisplayServer.window_get_size())


func mouse_to(p: Vector2) -> void:
	if by_touch:
		if held:
			var d := InputEventScreenDrag.new()
			d.position = to_window(p)
			d.relative = d.position - to_window(mouse)
			mouse = p
			send(d)
		mouse = p
		return
	var e := InputEventMouseMotion.new()
	e.position = to_window(p)
	e.global_position = e.position
	e.relative = e.position - to_window(mouse)
	e.button_mask = held
	mouse = p
	Input.warp_mouse(e.position)
	send(e)


func button(p: Vector2, down: bool) -> void:
	held = MOUSE_BUTTON_MASK_LEFT if down else 0
	if by_touch:
		var d := InputEventScreenTouch.new()
		d.position = to_window(p)
		d.pressed = down
		send(d)
		return
	var e := InputEventMouseButton.new()
	e.position = to_window(p)
	e.global_position = e.position
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	e.button_mask = held
	send(e)


func key(name_: String, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = OS.find_keycode_from_string(name_)
	e.physical_keycode = e.keycode
	e.pressed = down
	send(e)


## With HITCH=40 in the environment every picture that takes longer than 40 ms to work out is reported (without drawing it).
func frame(draw := false) -> void:
	RenderingServer.render_loop_enabled = draw
	t += DT
	main.play.test_clock = t
	var t0 := Time.get_ticks_usec()
	await tree.process_frame
	var ms := (Time.get_ticks_usec() - t0) * 0.001
	if _hitch > 0.0 and not draw:
		var k: String = main.Now.find_key(main.now)
		if k == "STREET": k += " " + str(Play.Mode.find_key(main.play.mode))
		if main.fortune.phase != 0: k = "BOOTH"
		var a: Array = _cost.get(k, [0, 0.0])
		_cost[k] = [a[0] + 1, a[1] + ms]
	if _hitch > 0.0 and ms > _hitch and not draw:
		print("HITCH %4d ms at %6.2f s  %s%s" % [int(ms), t, main.Now.find_key(main.now), "  (box shut)" if main.curtain.busy else ""])

var _cost := {}
var _hitch := float(OS.get_environment("HITCH")) if OS.has_environment("HITCH") else 0.0


func shot() -> void:
	await frame(true)
	await RenderingServer.frame_post_draw
	tree.root.get_texture().get_image().save_png("%s_%d.png" % [out, shots])
	print("shot %d t %.1f %s" % [shots, t, main.describe()])
	shots += 1


func click(p: Vector2) -> void:
	mouse_to(p)
	await frame()
	button(p, true)
	await frame()
	button(p, false)
	await frame()


## A point of Madame's booth, as a share of the window.
func spot(at: Vector3) -> Vector2:
	var px: Vector2 = main.fortune.bench.cam.unproject_position(Parlour.AT + at)
	return tree.root.get_final_transform() * px / Vector2(DisplayServer.window_get_size())


func middle(c: Control) -> Vector2:
	return tree.root.get_final_transform() * c.get_global_transform_with_canvas() * (c.size * 0.5) / Vector2(DisplayServer.window_get_size())


func find_btn(n: Node, words: String) -> Control:
	for c in n.get_children(true):
		if c is Control and not (c as Control).is_visible_in_tree():
			continue
		if c is Btn and String(c.text) == words and c.enabled:
			return c
		var f := find_btn(c, words)
		if f: return f
	return null


func resolve(path: String) -> Array:
	var o: Object = main
	var parts := path.split(".")
	for i in parts.size() - 1:
		o = o.get(parts[i])
	return [o, parts[-1]]


## Everything a player goes through, one throw after the other, by somebody who never gets tired.
func journey(skill: float, every: float, throws: int) -> void:
	var pilot := Autopilot.new(skill, 5)
	main.play.auto = pilot
	var next := t + every
	var world: int = main.play.world
	for n in throws:
		var end := t + 150.0
		while main.play.mode != Play.Mode.READY or main.now != main.Now.STREET or main.curtain.busy:
			await frame()
			var b: Control = null
			if main.now == main.Now.SHOP and not main.curtain.busy:
				b = find_btn(main, "Take off") if find_btn(main, "Take off") else find_btn(main, "Skip")
			if main.help.on and find_btn(main, "Got it"):
				b = find_btn(main, "Got it")
			if main.now == main.Now.ENDING:
				b = find_btn(main, "Beyond the map")
			if b:
				await click(middle(b))
			if t > end:
				print("STUCK ", main.describe())
				return
		if main.play.world != world:
			print("ARRIVED in world ", main.play.world, " after ", n, " throws, t ", int(t))
			return
		var a := pilot.throw_for(PlaneStats.build(main.get_node("/root/Game").d.levels, []), main.play.sweet)
		var from: float = main.play.session.world_x()
		main.play.throw(clampf(0.97 if a[2] else 0.9, 0.1, 1.0), a[1])
		await frame()
		var began := t
		var top := 0.0
		while main.play.mode == Play.Mode.FLIGHT and t - began < 500.0:
			top = maxf(top, main.play.session.m.y)
			if main.help.on and find_btn(main, "Got it"):
				print("CARD at %d m" % int(main.play.session.world_x()))
				await click(middle(find_btn(main, "Got it")))
			if t >= next:
				next = t + every
				await frame(true)
				await RenderingServer.frame_post_draw
				tree.root.get_texture().get_image().save_png("%s_%d.png" % [out, shots])
				print("shot %d t %.1f x %d y %d v %d" % [shots, t, int(main.play.session.world_x()), int(main.play.session.m.y), int(main.play.session.m.speed())])
				shots += 1
			else:
				await frame()
		print("throw %d from %d to %d in %.0f s, %d m up, coins %d" % [n + 1, int(from), int(main.play.session.world_x()), t - began, int(top), main.play.session.coins])


## Tells about every mistake the engine reports, together with what was done just before.
class Ear extends Logger:
	var last: Array[String] = []
	var told := 0
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _notify: bool, kind: int, _traces: Array[ScriptBacktrace]) -> void:
		if kind == ERROR_TYPE_WARNING or told > 6:
			return
		told += 1
		print("MISTAKE %s %s:%d %s %s\n   after: %s" % [function, file, line, code, rationale, " | ".join(last)])


func _all_btns(n: Node, to: Array) -> void:
	for c in n.get_children(true):
		if c is Control and not (c as Control).is_visible_in_tree():
			continue
		if c is Btn:
			if c.enabled and not String(c.text) in ["Start over", "Full screen"] and c.pic != "g_full":
				to.append(c)
		elif c is Control and c.has_method("_gui_input") and c.mouse_filter == Control.MOUSE_FILTER_STOP and c.size.x < 900.0:
			to.append(c)                                          # stamps of the shop, Madame's tag, sliders
		_all_btns(c, to)


func monkey(seconds: float, seed_: int, every: float) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	seed(seed_)
	var game: Node = main.get_node("/root/Game")
	var ear := Ear.new()
	OS.add_logger(ear)
	var end := t + seconds
	var next := t + every
	var seen := {}
	var down := {}
	var n := 0
	const KEYS := ["W", "A", "S", "D", "Space", "Shift", "Escape", "Enter", "P", "Up", "Down", "Left", "Right", "B"]
	const SIZES := [Vector2i(1280, 720), Vector2i(800, 600), Vector2i(500, 900), Vector2i(640, 360), Vector2i(1600, 520)]
	while t < end:
		n += 1
		var d := r.randf()
		var what := ""
		var at := main.Now.find_key(main.now) as String
		if main.fortune.phase != 0: at += "/" + str(FortuneScreen.Phase.find_key(main.fortune.phase))
		if main.help.on: at += "/help"
		if main.menus.on != "": at += "/" + str(main.menus.on)
		if main.logbook.on: at += "/logbook"
		seen[at] = seen.get(at, 0) + 1
		if (main.menus.on != "" or main.logbook.on) and r.randf() < 0.3:
			ear.last.append(at + " leaves")
			key("Escape", true)
			await frame()
			key("Escape", false)
		elif d < 0.34:
			var all := []
			_all_btns(main, all)
			if all.size() > 0:
				var b: Control = all[r.randi() % all.size()]
				what = "btn '%s%s'" % [b.text, b.pic] if b is Btn else "on " + str(b.get_script().resource_path.get_file()) + " " + str(b.get_class())
				ear.last.append(at + " " + what)
				await click(middle(b))
		elif d < 0.46:
			var p := Vector2(r.randf(), r.randf())
			ear.last.append("%s click %.2f %.2f" % [at, p.x, p.y])
			for i in r.randi_range(1, 3): await click(p)
		elif d < 0.64:                                            # throws, good ones and nonsense
			var from: Vector2 = tree.root.get_final_transform() * (main.play.on_screen(main.play.held) as Vector2) / Vector2(DisplayServer.window_get_size())
			if r.randf() < 0.2: from = Vector2(r.randf(), r.randf())
			var to := from + Vector2.from_angle(-deg_to_rad(r.randf_range(-10, 70) if r.randf() < 0.8 else r.randf_range(0, 360))) * r.randf_range(0.1, 0.5)
			ear.last.append("%s drag %.2f %.2f to %.2f %.2f" % [at, from.x, from.y, to.x, to.y])
			mouse_to(from)
			await frame()
			button(mouse, true)
			var m := r.randi_range(1, 9)
			for i in m:
				mouse_to(from.lerp(to, (i + 1.0) / m))
				await frame()
				if r.randf() < 0.03: key("Escape", true); key("Escape", false)
			button(mouse, false)
		elif d < 0.84:
			var k: String = KEYS[r.randi() % KEYS.size()]
			ear.last.append("%s key %s" % [at, k])
			key(k, not down.get(k, false))
			down[k] = not down.get(k, false)
			await frame()
			if r.randf() < 0.6 and down[k]:
				key(k, false)
				down[k] = false
		elif d < 0.86:
			var z: Vector2i = SIZES[r.randi() % SIZES.size()]
			ear.last.append("%s window %s" % [at, z])
			tree.root.size = z
			await frame()
		else:
			for i in r.randi_range(2, 50): await frame()
		if ear.last.size() > 7: ear.last.remove_at(0)
		if t >= next:
			next = t + every
			await frame(true)
			await RenderingServer.frame_post_draw
			tree.root.get_texture().get_image().save_png("%s_%d.png" % [out, shots])
			shots += 1
		var s: FlightSession = main.play.session
		if game.d.coins < 0 or game.d.flock < 0 or (s and not is_finite(s.m.x + s.m.y + s.m.vx + s.m.vy)):
			print("WRONG NUMBERS coins %d cranes %d  after: %s" % [game.d.coins, game.d.flock, " | ".join(ear.last)])
			break
	for k: String in down:
		if down[k]: key(k, false)
	print("MONKEY %d things in %d s: %s" % [n, int(seconds), seen])
	print("   %d throws, %d coins, %d cranes, district %d, stamps %d" % [game.d.throws_total, game.d.coins, game.d.flock, game.d.world, (game.d.awards as Dictionary).size() if "awards" in game.d else 0])
	# somebody sensible takes over: the game must get back to a throw
	tree.root.size = Vector2i(1280, 720)
	var begin := t
	while t - begin < 60.0:
		await frame()
		if main.curtain.busy:
			continue
		if main.help.on: await click(middle(find_btn(main, "Got it")))
		elif main.logbook.on or main.menus.on != "": key("Escape", true); await frame(); key("Escape", false); for i in 8: await frame()
		elif main.fortune.phase != 0:
			for w: String in ["Keep it", "Back"]:
				if find_btn(main, w): await click(middle(find_btn(main, w))); break
			for i in 12: await frame()
		elif main.now == main.Now.SHOP: await click(middle(find_btn(main, "Take off") if find_btn(main, "Take off") else find_btn(main, "Skip")))
		elif main.now == main.Now.BROWSE: key("Escape", true); await frame(); key("Escape", false); for i in 20: await frame()
		elif main.now == main.Now.TITLE: await click(middle(find_btn(main, "Fly on") if find_btn(main, "Fly on") else find_btn(main, "Play")))
		elif main.now == main.Now.STREET:
			if main.play.mode == Play.Mode.READY and t - begin > 1.0: break
		else:
			await click(Vector2(0.5, 0.9))
			for i in 10: await frame()
	if main.now != main.Now.STREET or main.play.mode != Play.Mode.READY:
		print("DEAD END ", main.describe(), " after: ", " | ".join(ear.last))
	else:
		main.play.throw(0.9, 0.5)
		for i in 20: await frame()
		print("RECOVERED after %.1f s, %s" % [t - begin, main.describe()] if main.play.mode == Play.Mode.FLIGHT else "NO THROW " + str(main.describe()))
	await frame(true)
	await RenderingServer.frame_post_draw
	tree.root.get_texture().get_image().save_png("%s_%d.png" % [out, shots])
	shots += 1
	OS.remove_logger(ear)


func run(t_: SceneTree, prefix: String, steps: Array) -> void:
	tree = t_
	out = prefix
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	tree.root.add_child(main)
	tree.current_scene = main
	while not main.started:
		await tree.process_frame
	for q: Array in steps:
		match String(q[0]):
			"wait":
				var end := t + float(q[1])
				while t < end: await frame()
			"until", "mode":
				var end := t + (float(q[2]) if q.size() > 2 else 30.0)
				var is_now := func() -> bool:
					return (main.Now.keys()[main.now] if q[0] == "until" else Play.Mode.keys()[main.play.mode]) == q[1]
				while not is_now.call() and t < end:
					await frame()
					if main.help.on and cards:                       # read it, take a picture, go on
						for i in 45: await frame()
						await frame(true)
						await RenderingServer.frame_post_draw
						tree.root.get_texture().get_image().save_png("%s_%d.png" % [out, shots])
						print("shot %d t %.1f CARD %s" % [shots, t, main.describe()])
						shots += 1
						await click(middle(find_btn(main, "Got it")))
						for i in 20: await frame()
				if not is_now.call(): print("NOT REACHED ", q[1], " ", main.describe())
			"sunk":                                                  # so many seconds after the sea took the letter
				var end := t + 60.0
				while main.play.session.sunk < float(q[1]) and t < end:
					await frame()
			"touch": by_touch = bool(q[1])                           # from here on a finger does what the mouse did
			"cards": cards = bool(q[1])                              # close help cards by itself while it waits
			"shot":
				await shot()
			"say": print("t %.1f %s" % [t, main.describe()])
			"get":
				var r := resolve(q[1])
				print("t %.1f %s = %s" % [t, q[1], (r[0] as Object).get(r[1])])
			"under":                                             # what a click here would hit
				mouse_to(Vector2(q[1], q[2]))
				await frame()
				await frame()
				var c := tree.root.gui_get_hovered_control()
				print("under the mouse: ", c.get_path() if c else "nothing")
			"btn":
				var b := find_btn(main, q[1])
				if b == null: print("NO BUTTON ", q[1], " ", main.describe())
				else:
					await click(middle(b))
			"click": await click(Vector2(q[1], q[2]))
			"press":
				mouse_to(Vector2(q[1], q[2]))
				await frame()
				button(mouse, true)
			"let": button(mouse, false)
			"jerk":                                              # a whole swing between two pictures, the way a slow machine hands it over
				mouse_to(Vector2(q[1], q[2]))
				button(mouse, true)
				for i in 6: mouse_to(Vector2(q[1], q[2]).lerp(Vector2(q[3], q[4]), (i + 1) / 6.0))
				button(mouse, false)
			"swing":                                             # a real throw with the mouse: seconds of the forward swing, degrees, how far (shares of the height)
				var win := Vector2(DisplayServer.window_get_size())
				var from: Vector2 = tree.root.get_final_transform() * (main.play.on_screen(main.play.held) as Vector2)
				var way := Vector2.from_angle(-deg_to_rad(float(q[2]))) * win.y
				var far := float(q[3]) if q.size() > 3 else 0.42
				mouse_to(from / win)
				await frame()
				await frame()
				button(mouse, true)
				for leg: Array in [[from, from - way * 0.16, 0.28], [from - way * 0.16, from + way * far, float(q[1])]]:
					var f := 0.0
					while f < 1.0:
						f = minf(f + DT / float(leg[2]), 1.0)
						mouse_to((leg[0] as Vector2).lerp(leg[1], f) / win)
						await frame()
				button(mouse, false)
			"toss":
				var win := Vector2(DisplayServer.window_get_size())
				var home: Vector2 = tree.root.get_final_transform() * (main.play.on_screen(main.play.held) as Vector2)
				mouse_to(home / win)
				await frame()
				await frame()
				button(mouse, true)
				await frame()
				var a := home
				for leg: Array in q[1]:
					var b := home + Vector2(float(leg[0]), float(leg[1])) * win.y
					var f := 0.0
					while f < 1.0:
						f = minf(f + DT / float(leg[2]), 1.0)
						mouse_to(a.lerp(b, f) / win)
						await frame()
					print("HAND %.2f %.2f  wants %s  letter %s  anchor %s  tall %.1f" % [leg[0], leg[1], main.play.at(Vector2(main.play._samples[-1].x, main.play._samples[-1].y)) if main.play._samples.size() else Vector2.ZERO, main.play.held, main.play._anchor, main.play._tall()])
					if leg.size() > 3:
						await shot()
					a = b
				button(mouse, false)
				await frame()
				print("TOSS mode ", main.play.mode, " v ", main.play.session.m.speed(), " path ", rad_to_deg(main.play.session.m.path_angle()), " from ", main.play.held)
			"move":
				var a := mouse
				var f := 0.0
				while f < 1.0:
					f = minf(f + DT / float(q[3]), 1.0)
					mouse_to(a.lerp(Vector2(q[1], q[2]), f))
					await frame()
			"finger", "lift":
				var e := InputEventScreenTouch.new()
				e.index = int(q[1])
				e.pressed = q[0] == "finger"
				if e.pressed: fingers[e.index] = Vector2(q[2], q[3])
				e.position = to_window(fingers[e.index])
				send(e)
				await frame()
			"slide":
				var i := int(q[1])
				var a: Vector2 = fingers[i]
				var f := 0.0
				while f < 1.0:
					f = minf(f + DT / float(q[4]), 1.0)
					var e := InputEventScreenDrag.new()
					e.index = i
					var was: Vector2 = fingers[i]
					fingers[i] = a.lerp(Vector2(q[2], q[3]), f)
					e.position = to_window(fingers[i])
					e.relative = e.position - to_window(was)
					send(e)
					await frame()
			"tap":
				key(q[1], true)
				await frame()
				key(q[1], false)
				await frame()
			"down": key(q[1], true)
			"up": key(q[1], false)
			"buy":
				var c: Control = main.shop._find(q[1])
				await click(middle(c))
				if main.shop.chosen != q[1]: print("the mouse is over ", main.shop.chosen, " instead of ", q[1])
			"phase":
				var end := t + (float(q[2]) if q.size() > 2 else 20.0)
				while FortuneScreen.Phase.keys()[main.fortune.phase] != q[1] and t < end: await frame()
				if FortuneScreen.Phase.keys()[main.fortune.phase] != q[1]: print("NOT REACHED ", q[1], " but ", FortuneScreen.Phase.keys()[main.fortune.phase])
			"seed":
				main.get_node("/root/Game").dice.seed = int(q[1])
			"four":                                              # what lies under the flaps, instead of what was drawn
				var l: Array[String] = []
				l.assign(q.slice(1))
				main.fortune.four = l
			"corner":
				await click(spot(main.fortune.p._head + Vector3(Maw.SIDE[int(q[1])].x, Maw.SIDE[int(q[1])].y, 1.0) * 5.0))
			"flap":
				await click(spot(main.fortune.p._square.transform * (main.fortune.p._pics[int(q[1])] as Node3D).position))
			"over_flap":
				mouse_to(spot(main.fortune.p._square.transform * (main.fortune.p._pics[int(q[1])] as Node3D).position))
				await frame()
			"fold_by_hand":
				var pl: Parlour = main.fortune.p
				var x := FoldSheet.width(pl.sheet.n) * 0.5
				mouse_to(spot(pl._on_page(Vector3(x - 0.5, 0, 0.1))))
				await frame()
				button(mouse, true)
				await frame()
				var f := 0.0
				while f < float(q[1]) and pl.held:
					f += DT / 0.7
					mouse_to(spot(pl._on_page(Vector3(lerpf(x - 0.5, -x, f), 0.5, 0.1))))
					await frame()
				if q.size() > 2:                                     # hold it there
					return_to = f
				else:
					button(mouse, false)
				await frame()
			"snapper":
				var se: FlightSession = main.play.session
				for sp in se.gen.specials:
					if sp.kind == &"snapper" and float(sp.x) > se.world_x() - 200.0:
						var v := 21.0
						se.m.x = float(sp.x) - float(q[1])
						se.m.y = float(sp.y) - 0.6
						se.px = se.m.x
						se.py = se.m.y
						se.m.vx = v
						se.m.vy = -0.5
						sp.done = false
						sp["was"] = se.world_x()
						se.coins += int(q[3])
						sp.phase = (0.34 if int(q[2]) else 0.80) - (se.clock + (float(q[1]) - 2.0) / v) / FlightSession.BITE
						break
				await frame()
			"journey": await journey(float(q[1]), float(q[2]), int(q[3]))
			"monkey": await monkey(float(q[1]), int(q[2]), float(q[3]))
			"throw": main.play.throw(q[1], deg_to_rad(q[2]))
			"put": main.play.place(q[1])
			"birds":
				for i in int(q[1]):
					var b: Birds.Bird = main.play.items.birds.add(main.play.items.me + Vector3(-3.0 - i, 2.0, 0.0), i)
					b.data = {"t": 0.0}
					main.play.items._train.append(b)
			"ride":
				var ses: FlightSession = main.play.session
				for sp: Dictionary in ses.gen.specials:
					if sp.kind == &"train" and sp.has("t0"):
						ses.m.x = float(sp.x) + FlightSession.TRAIN_STOP + float(sp.go) - float(FlightSession.TRAIN_CARS[int(q[1])][0])
						ses.m.y = float(ses.roof(ses.m.x).top) + 1.5
						ses.m.vx = float(sp.v)
						ses.m.vy = -1.5
						ses.m.theta = 0.0
						ses.m.omega = 0.0
						print("RIDE ", sp.go, " ", sp.v)
			"call":
				var r := resolve(q[1])
				(r[0] as Object).callv(r[1], q.slice(2))
				await frame()
			"set":
				var r := resolve(q[1])
				(r[0] as Object).set(r[1], q[2])
				await frame()
			_: print("UNKNOWN STEP ", q)
	for k: String in _cost:
		print("COST %-16s %6.2f ms a frame, %d frames" % [k, _cost[k][1] / _cost[k][0], _cost[k][0]])
	print("SHOTS ", shots)
	tree.quit()
