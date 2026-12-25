extends RefCounted
## See test_pavement.gd.

const DT := 1.0 / 60.0

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok: passed += 1
	else: failed += 1
	print("  ok    " if ok else "  FAIL  ", what, "  ", detail)


func run(tree: SceneTree) -> void:
	for w in 6:
		_world(tree, w)
		await tree.process_frame
	print("\n%d passed, %d failed" % [passed, failed])
	tree.quit(1 if failed else 0)


## Let time go by without any wind; how long until everybody stands still, and what was the most anybody did?
func _calm(p: Pavement, seconds: float) -> Dictionary:
	var out := {"still": -1.0, "a": 0.0, "y": 0.0, "low": 0.0, "bad": 0}
	for f in int(seconds / DT):
		p.step(DT)
		var awake := 0
		for t in p.near:
			if t.awake:
				awake += 1
			if is_nan(t.a) or is_nan(t.y):
				out.bad += 1
			out.a = maxf(out.a, absf(t.a))
			out.y = maxf(out.y, t.y)
			if t.kind != 2:
				out.low = minf(out.low, t.y)
		if awake == 0:
			out.still = f * DT
			break
	return out


func _world(tree: SceneTree, w: int) -> void:
	print("\n[%s]" % Worlds.get_def(w).name)
	var stage := Stage.new()
	tree.root.add_child(stage)
	stage.setup(w, 600.0)
	stage.show_view(600.0, 8.0, 41.0, DT)
	stage.show_view(600.0, 8.0, 41.0, DT)
	var p := stage.city.pavement
	check(p.near.size() > 1, "something stands there", "%d things" % p.near.size())
	var q := _calm(p, 20.0)
	check(q.still >= 0.0 and q.bad == 0, "the traffic alone lets them rest", "%.1f s" % q.still)
	# one of each kind, in the wind of a letter that comes by at arm's length
	for soft in [true, false]:
		var it: Pavement.Thing = null
		for t in p.near:
			if (t.loose if soft else t.kind != 1):
				it = t
		if it == null:
			continue
		for sp: float in [9.0, 21.0, 38.0]:
			var x := it.x - 14.0
			var most := 0.0
			while x < it.x + 14.0:
				x += sp * DT
				p.blow(x, it.high * 0.7, 3.2, Pavement.wake(sp))
				p.step(DT)
				most = maxf(most, absf(it.a))
			q = _calm(p, 12.0)
			most = maxf(most, q.a)
			if soft:
				check(most > (0.02 if sp < 10.0 else 0.15) and most < (0.2 if sp < 10.0 else 0.76), "%s bends at %d m/s" % [it.p.name, int(sp)], "%.2f rad" % most)
			else:
				check(most < (0.04 if sp < 10.0 and it.kind == 0 else 0.5), "%s at %d m/s" % [it.p.name, int(sp)], "%.2f rad" % most)
			check(q.still >= 0.0 and q.bad == 0, "and stands still again", "after %.1f s" % q.still)
	var mid: float = p.near[p.near.size() / 2].x
	for hit: float in [0.2, 1.0]:
		p.thump(mid + 1.0, hit)
		q = _calm(p, 12.0)
		check(q.still >= 0.0 and q.low > -0.001 and q.y < 0.7, "a landing at %.1f makes them hop, and that is all" % hit, "%.2f m, %.2f rad, still after %.1f s" % [q.y, q.a, q.still])
	for t in p.near:
		p.thump(t.x, 0.3)
	var from := Time.get_ticks_usec()
	for f in 60:
		for t in p.near:
			t.awake = true
		p.step(DT)
	var ms := (Time.get_ticks_usec() - from) / 60000.0
	check(ms < 0.6, "all of them at once", "%.2f ms a picture, %d things" % [ms, p.near.size()])
	stage.queue_free()
