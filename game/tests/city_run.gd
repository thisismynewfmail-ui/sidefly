extends RefCounted
## The body of test_city.gd: loaded late, because the scripts it names need the autoloads.

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok:
		passed += 1
		print("  ok    ", what, "  ", detail)
	else:
		failed += 1
		print("  FAIL  ", what, "  ", detail)


func go(tree: SceneTree) -> void:
	for w in Worlds.LIST.size():
		var stage := Stage.new()
		tree.root.add_child(stage)
		stage.setup(w, 0.0)
		await tree.process_frame
		print("\n[", Worlds.get_def(w).name, "]")
		_names(stage)
		_roofs(stage)
		var length: float = Worlds.get_def(w).length
		for x: float in [30.0, length * 0.5, length - 60.0]:
			_traffic(stage, x)
		stage.queue_free()
		await tree.process_frame
	print("\n%d passed, %d failed" % [passed, failed])
	tree.quit(1 if failed else 0)


## What a district asks for has to be in its sets.
func _names(stage: Stage) -> void:
	var missing := []
	for l: Dictionary in stage.look.lanes:
		for part: String in ["base", "mid", "crown"]:
			if l.get(part) is Dictionary:
				for nm: String in l[part]:
					if not stage.city.props.has(nm):
						missing.append(nm)
	for t: Dictionary in stage.look.get("traffic", []):
		if not stage.city.props.has(t.prop):
			missing.append(t.prop)
	check(missing.is_empty(), "every building it names exists", str(missing))


## The sky ends at 176 m, where its hem hangs from the beam. No tower may reach through it.
func _roofs(stage: Stage) -> void:
	var city := stage.city
	var top := [0.0, 0.0]
	for l in city.lanes:
		if l.kind != "towers":
			continue
		for c in 40:
			for p: Array in city._chunk(l, c):
				var prop: City.Prop = city.props[p[0]]
				var t: Transform3D = p[1]
				var far := 0 if l.z > -40.0 else 1
				top[far] = maxf(top[far], t.origin.y + prop.h * t.basis.get_scale().y)
	check(top[0] < 174.0 and top[1] < 210.0, "no tower grows through the sky", "near %.0f m, far %.0f m" % top)


func _traffic(stage: Stage, x: float) -> void:
	var city := stage.city
	var was := {}
	var jump := 0.0
	var close := 1e9
	var seen := 0
	for f in 160:
		stage.show_view(x + f * 0.4, 20.0, lerpf(41.0, 132.0, 0.5 - 0.5 * cos(f * 0.07)), 1.0 / 60.0, 0.0)
		var cx := x + f * 0.4
		var lanes := {}
		for i in city.traffic.size():
			var t: Dictionary = city.traffic[i]
			for j in t.cars.size():
				var c: Dictionary = t.cars[j]
				var at: float = city.car_x(t, c, cx)
				var k: int = i * 1000 + j
				if absf(at - cx) > stage.half_width_at(t.z) + 12.0:
					was.erase(k)
					continue
				seen += 1
				if was.has(k):
					jump = maxf(jump, absf(at - float(was[k]) - float(c.v) / 60.0))
				was[k] = at
				if t.road:
					if not lanes.has(t.z):
						lanes[t.z] = []
					lanes[t.z].append(at)
		for z: float in lanes:
			var l: Array = lanes[z]
			l.sort()
			for i in range(1, l.size()):
				close = minf(close, l[i] - l[i - 1])
	check(jump < 0.01, "nothing jumps while the camera pulls back, x %d" % int(x), "%.3f m, %d looks" % [jump, seen])
	check(close > 8.0, "nobody drives through anybody, x %d" % int(x), "%.1f m apart" % close if close < 1e8 else "one at a time")
