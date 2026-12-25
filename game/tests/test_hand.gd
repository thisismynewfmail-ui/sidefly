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
	print("\n[a hand that lies still does not throw, wherever it went before]")
	for fps: float in [120.0, 60.0, 30.0, 12.0, 4.0, 1.0]:
		var v: Vector2 = await swing([[0.0, a], [0.12, a]], fps)
		check(v.length() < 0.01, "a click is not a throw at %d" % fps, "%.2f" % v.length())
		v = await swing([[0.0, a], [0.3, a - out * 0.2], [1.6, a - out * 0.2]], fps)
		check(v.length() < 0.01, "pulled back and let go is no slingshot at %d" % fps, "%.2f" % v.length())
	var gentle: Vector2 = await swing([[0.0, a], [0.8, a + out * 0.2]], 60.0)
	check(absf(gentle.length() - 0.25) < 0.02, "a slow hand is a slow hand", "%.2f" % gentle.length())
	var way := [[0.0, a], [0.3, a + Vector2(-0.10, -0.08)], [0.5, a + Vector2(0.05, 0.06)], [0.7, a + Vector2(0.0, -0.04)], [0.82, a + Vector2(0.0, -0.04) + out * 0.36]]
	var free: Vector2 = await swing(way, 60.0)
	check(absf(free.length() - 3.0) < 0.3 and absf(rad_to_deg(free.angle()) - 25.0) < 3.0, "moved about first, then thrown: only the last movement counts", "%.1f heights a second, %.0f degrees" % [free.length(), rad_to_deg(free.angle())])
	for q: Array in [[0.05, 0.6, 1.05, "a finger that lifts a twentieth of a second late still throws"], [0.12, 0.0, 0.01, "after an eighth of a second it is only put down"]]:
		var end := a + out * 0.40
		var v: Vector2 = await swing([[0.0, a], [0.3, a], [0.43, end], [0.43 + float(q[0]), end]], 60.0)
		var share := v.length() / (0.40 / 0.13)
		check(share >= float(q[1]) and share <= float(q[2]), q[3], "%.0f %%" % (share * 100.0))
	print("\n[in the hand]")
	await _in_the_hand()
	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)


## The real thing: a street, a letter, and a hand that takes it for a walk and throws it.
func _in_the_hand() -> void:
	play.test_clock = -1.0
	play.open(0, 0.0)
	for i in 5:
		await process_frame
	var G: Node = root.get_node("Game")
	G.can_save = false
	var Mode: Dictionary = play.Mode
	var home: Vector2 = play.held
	# follows the mouse to where the mouse is, high and low, left and right
	var worst := 0.0
	for goal: Vector2 in [Vector2(5, 6), Vector2(-7, 3), Vector2(7, 1), Vector2(-3, 8), Vector2(0, 0)]:
		play.mode = Mode.HELD
		var want: Vector2 = play._anchor + goal
		play._grip = Vector2.ZERO
		play._samples.clear()
		var from: Vector2 = play.held
		for i in 60:
			play.hand_at = from.lerp(want, minf(i / 25.0, 1.0))
			play._in_hand(1.0 / 60.0)
		worst = maxf(worst, play.held.distance_to(want))
	check(worst < 0.12, "it goes wherever the hand goes", "%.2f m off at most" % worst)
	# letting go hands over the momentum: same direction, no step in place or speed on the screen
	for q: Array in [[20.0, 0.10], [45.0, 0.12], [-15.0, 0.14], [70.0, 0.11], [10.0, 0.30], [160.0, 0.14]]:
		play.place(0.0)
		play.mode = Mode.HELD
		play._samples.clear()
		var dir := Vector2.from_angle(deg_to_rad(float(q[0])))
		var start: Vector2 = play._anchor + Vector2(-1.0, 2.0)
		play.held = start
		play.held_v = Vector2.ZERO
		play._grip = Vector2.ZERO
		var len_: float = 0.30 * play._tall()
		var t := 0.0
		var h: float = play.get_viewport().get_visible_rect().size.y
		while t < float(q[1]):
			t += 1.0 / 60.0
			var u := minf(t / float(q[1]), 1.0)
			play.hand_at = start + dir * len_ * u
			play.test_clock = 200.0 + t
			play._samples.append(Vector4(300.0 + play.hand_at.x / play._tall() * h, 300.0 - play.hand_at.y / play._tall() * h, 200.0 + t, Engine.get_process_frames() + int(t * 60.0)))
			play._in_hand(1.0 / 60.0)
		var hand: Vector2 = play._samples_speed(h)
		var before: Vector2 = play.held
		var pw: float = play.power_of(hand.length())
		play.throw(pw, hand.angle(), hand * play._tall())
		var s: RefCounted = play.session
		var v := Vector2(s.m.vx * s.dir, s.m.vy)
		var shown: Vector2 = v + play._off_v
		var off := rad_to_deg(absf(wrapf(v.angle() - dir.angle(), -PI, PI)))
		check(off < 6.0, "thrown at %d degrees it flies at %d degrees" % [roundi(float(q[0])), roundi(rad_to_deg(v.angle()))], "%.0f %% power, %.1f m/s" % [100.0 * pw, v.length()])
		check(Vector2(s.view_x(), s.view_y()).distance_to(before) < 0.05 and shown.distance_to((hand * play._tall()).limit_length(90.0)) < 0.30 * hand.length() * play._tall(), "   and leaves the hand without a jump", "hand %.0f, letter %.0f m/s" % [hand.length() * play._tall(), shown.length()])
	check(home.distance_to(play._anchor) < 2.5, "and it was lying where it belongs")
