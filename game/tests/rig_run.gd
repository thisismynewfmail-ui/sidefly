extends RefCounted
## Vehicles on every kind of road: do the wheels touch it, does the body stay off it, does it calm down, do drivers keep apart?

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
		var look := Looks.get_look(w)
		if not (look.has("road")):
			continue
		var def := Worlds.get_def(w)
		var terrain := Terrain.new(def)
		var t := Traffic.new()
		tree.root.add_child(t)
		t.setup(look, terrain, int(def.seed))
		print("\n[", def.name, "]")
		check(t.ready_ and not t.lanes.is_empty(), "somebody is on the road", "%d lanes" % t.lanes.size())
		if t.ready_:
			_drive(t, terrain, float(def.length))
		t.queue_free()
		await tree.process_frame
	print("\n%d passed, %d failed" % [passed, failed])
	tree.quit(1 if failed else 0)


func _drive(t: Traffic, terrain: Terrain, length: float) -> void:
	var air := 0.0                                # wheels that should touch and do not
	var touches := 0
	var tilt := 0.0
	var close := 1e9
	var worst := ""
	var belly := 1e9
	var belly_of := ""
	var slip := 0.0
	var fastest := 0.0
	var slowest := 1e9
	var half := func(z: float) -> float: return (60.0 - z) * Stage.HALF * 1.778
	for place: float in [length * 0.12, length * 0.37, length * 0.66]:
		var x := place
		for f in 900:                               # fifteen seconds each, the letter flies along
			Stage.now += 1.0 / 60.0
			x += 9.0 / 60.0
			t.letter = Vector2(x, 12.0)
			t.beat = Vector4(pow(maxf(0.0, cos(Stage.now * 12.0)), 5.0), 0, 0, 0)
			t.show_view(x, half, 1.0 / 60.0)
			if f < 60:
				continue
			for l in t.lanes:
				if l.air:
					continue
				var street := t.road(l)
				var n := l.units.size()
				for i in n:
					var u := l.units[i]
					if not u.shown:
						continue
					fastest = maxf(fastest, u.v)
					slowest = minf(slowest, u.v)
					if n > 1:
						var v := l.units[(i + 1) % n]
						var gap := fposmod((v.x - u.x) * l.dir, t.ring(l.z)) - v.long
						if gap < close:
							close = gap
							worst = "%s behind %s" % [u.rigs[0].def.body, v.rigs[0].def.body]
					for g in u.rigs:
						for k in g.hub.size():
							var r: float = g.def.axles[k][1]
							var d: float = g.hub[k] - r - street.call(g.x + float(g.def.axles[k][0]) - r * sin(g.p))
							touches += 1
							if absf(d) > 0.02:
								air += 1.0
						tilt = maxf(tilt, absf(g.p - atan(terrain.slope(g.x, Stage.now))))
						if l.water:
							continue
						# the floor of the body between nose and tail against the road
						var floor_: float = g.def.get("belly", 0.45)
						for q in 9:
							var bx := lerpf(g.def.tail, g.def.nose, q / 8.0)
							var low: float = g.def.get("belly_tail", floor_) if q == 0 else (g.def.get("belly_nose", floor_) if q == 8 else floor_)
							var c: float = g.y + bx * sin(g.p) + low - street.call(g.x + bx)
							if c < belly:
								belly = c
								belly_of = "%s at %.1f" % [g.def.body, bx]
						if not is_finite(g.y + g.p + g.vy + g.w):
							check(false, "numbers stay numbers", g.def.body)
							return
	check(touches > 0 and air / maxf(touches, 1.0) < 0.02, "wheels are on the road", "%.1f %% of %d looks in the air" % [100.0 * air / maxf(touches, 1.0), touches])
	check(tilt < 0.16, "bodies lean with the hill", "%.1f degrees off at most" % rad_to_deg(tilt))
	check(belly > -0.03, "nobody sinks into the road", "%.2f m, %s" % [belly, belly_of])
	check(close > 0.8, "nobody touches the one in front", "%.1f m, %s" % [close, worst])
	check(slowest < fastest, "hills and drivers make a difference", "%.1f to %.1f m/s" % [slowest, fastest])
