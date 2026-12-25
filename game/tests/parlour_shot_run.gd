extends RefCounted
## The part of parlour_shot.gd that needs the autoloads to exist.

var tree: SceneTree
var root: Window
var bench: Workshop
var out := ""
var shots := 0
var n := 0


func go(t_: SceneTree) -> void:
	tree = t_
	root = tree.root
	var a := OS.get_cmdline_user_args()
	out = a[0]
	Game.can_save = false
	Game.reset_to_defaults()
	bench = Workshop.new()
	root.add_child(bench)
	bench.set_process(false)
	Stage.now = 20.0
	bench.enter()
	bench.call_on(true)
	var p := bench.parlour
	var what := a[1]
	n = int(a[2]) if a.size() > 2 else 0
	var end := a[3] if a.size() > 3 else "held"
	var times := (a[4] if a.size() > 4 else "0.4,1.0,1.5,2.6").split_floats(",")
	if what != "enter":
		bench.visit = 1.0
	p.enter(9, 7, true)
	if what != "enter":
		await run(2.6)
	p.pointer = Vector3(6, 24, 22)
	match what:
		"corner":
			p.corners = true
			p.hover = 1
		"feed": p.feed(false)
		"spell": p.spell(1)
		"flaps", "open", "lay":
			await p_run(func() -> void: await p.serve(["coins", "tail", "birds", "secret"] as Array[String]), 1.4)
			p.flaps = true
			p.hover = 1
			if what == "open":
				open_(p)
			elif what == "lay":
				await run(0.4)
				p.lay("coins", "14", 0, 520.0)
		"fold", "bring", "tear", "mend", "seven":
			await p_run(func() -> void: await p.serve(["coins", "tail", "birds", "secret"] as Array[String]), 1.4)
			p.lay("coins", "14", 0, 520.0)
			await run(1.0)
			for i in n:
				p.sheet.settle_fold()
				p.sheet.look.folds = i + 1
				p.sheet.look.amount = str(14 << (i + 1))
				p.sheet.redraw()
				await run(0.5)
			p.risk = n / 6.0
			p.wait_hands()
			await run(0.6)
			scene(p, what)
	var t := 0.0
	for s in times:
		await run(s - t)
		t = s
		await picture()
	tree.quit()


func open_(p: Parlour) -> void:
	await p.open_flap(1)
	await p.open_rest(1)


func scene(p: Parlour, what: String) -> void:
	await p.bring_over()
	if what == "bring":
		return
	await p.hold_breath()
	match what:
		"tear": await p.tears()
		"mend": await p.mends()
		_: await p.holds(str(14 << (n + 1)), what == "seven")


func p_run(f: Callable, s: float) -> void:
	f.call()
	await run(s)


func run(s: float) -> void:
	RenderingServer.render_loop_enabled = false
	var t := 0.0
	while t < s - 0.001:
		bench.tick(1.0 / 30.0)
		t += 1.0 / 30.0
		await tree.process_frame


func picture() -> void:
	RenderingServer.render_loop_enabled = true
	bench.tick(0.0001)
	await tree.process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s_%d.png" % [out, shots])
	print("shot %d" % shots)
	shots += 1
