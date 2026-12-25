extends SceneTree
## The hand that throws: the same swing has to give the same throw, however fast the machine is.

var passed := 0
var failed := 0
var play: Node


func check(ok: bool, what: String, detail := "") -> void:
	if ok:
		passed += 1
		print("  ok    ", what, "  ", detail)
	else:
		failed += 1
		print("  FAIL  ", what, "  ", detail)


## A hand on its way: [[second, place in screen heights], ...]. Plays it with so many pictures a second and returns the speed
## the game sees when it lets go at the last point. Everything between two pictures arrives with the later one.
func swing(way: Array, fps: float, late := 0.0) -> Vector2:
	var h: float = play.get_viewport().get_visible_rect().size.y
	var where := func(t: float) -> Vector2:
		for i in range(1, way.size()):
			if t <= way[i][0]:
				return (way[i - 1][1] as Vector2).lerp(way[i][1], (t - way[i - 1][0]) / (way[i][0] - way[i - 1][0]))
		return way[-1][1]
	var down: float = way[0][0]
	var up: float = way[-1][0]
	var t := down - 3.0 / fps + late / fps
	var held := false
	var was := Vector2.INF
	play._samples.clear()
	while true:
		play.test_clock = 100.0 + t
		if t >= down:
			var here: Vector2 = where.call(minf(t, up)) * h
			if not held:
				held = true
				was = way[0][1] * h
				play._sample(was)
			if here != was:                                   # a mouse that lies still says nothing
				was = here
				play._sample(here)
			if t >= up:
				play._sample(here)
				return play._hand_speed()
		await process_frame                                       # the game works out the picture
		t += 1.0 / fps
	return Vector2.ZERO


func _init() -> void:
	await process_frame
	play = (load("res://scripts/play/play.gd") as Script).new()
	root.add_child(play)
	await process_frame
	var out := Vector2.from_angle(-deg_to_rad(25.0))              # up and to the right, screen y points down
	var a := Vector2(0.3, 0.6)
	print("\n[the same swing on every machine]")
	for fps: float in [240.0, 120.0, 60.0, 30.0, 20.0, 15.0, 11.0, 8.0, 5.0, 3.0, 2.0, 1.0]:
		var slow := 1e9
		var fast := 0.0
		var off := 0.0
		for late in 8:
			var v: Vector2 = await swing([[0.0, a], [0.35, a], [0.65, a - out * 0.16], [0.81, a + out * 0.44]], fps, late / 8.0)
			slow = minf(slow, v.length())
			fast = maxf(fast, v.length())
			off = maxf(off, absf(rad_to_deg(v.angle()) - 25.0))
		var real := 0.60 / 0.16
		check(slow > real * (0.9 if fps >= 30.0 else (0.6 if fps >= 3.0 else 0.5)) and fast < real * 1.1, "%d pictures a second" % fps, "%.1f to %.1f of %.1f heights a second" % [slow, fast, real])
		check(off < (3.0 if fps >= 11.0 else 14.0), "and it goes where the hand went", "%.1f degrees off" % off)
	print("\n[hands that do not swing]")
	for fps: float in [120.0, 60.0, 30.0, 12.0, 4.0, 1.0]:
		var v: Vector2 = await swing([[0.0, a], [0.12, a]], fps)
		check(v.length() < 0.01, "a click is not a throw at %d" % fps, "%.2f" % v.length())
		v = await swing([[0.0, a], [0.3, a - out * 0.2], [1.6, a - out * 0.2]], fps)
		check(v.length() < 0.01, "pulled back and held still is a catapult at %d" % fps, "%.2f" % v.length())
	var gentle: Vector2 = await swing([[0.0, a], [0.8, a + out * 0.2]], 60.0)
	check(absf(gentle.length() - 0.25) < 0.02, "a slow hand is a slow hand", "%.2f" % gentle.length())
	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)
