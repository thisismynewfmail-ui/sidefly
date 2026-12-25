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
	await _train(tree)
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
	var draught := 0.0
	var draught_of := ""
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
							var d := g.gap(k, street)
							touches += 1
							if absf(d) > 0.02:
								air += 1.0
						tilt = maxf(tilt, absf(g.p - atan(terrain.slope(g.x, Stage.now))))
						if l.water:                         # as deep in the water as it was built
							var mean := 0.0
							for q in 9:
								mean += street.call(g.x + lerpf(g.def.tail, g.def.nose, q / 8.0)) / 9.0
							if absf(g.y - mean) > draught:
								draught = absf(g.y - mean)
								draught_of = g.def.body
							continue
						# the floor of the body between nose and tail against the road
						var floor_: float = g.def.get("belly", 0.45)
						for q in 9:
							var bx := lerpf(g.def.tail, g.def.nose, q / 8.0)
							var low: float = g.def.get("belly_tail", floor_) if q == 0 else (g.def.get("belly_nose", floor_) if q == 8 else floor_)
							var c: float = g.y + bx * sin(g.p) + low * cos(g.p) - street.call(g.x + bx * cos(g.p) - low * sin(g.p))
							if c < belly:
								belly = c
								belly_of = "%s at %.1f" % [g.def.body, bx]
						if not is_finite(g.y + g.p + g.vy + g.w):
							check(false, "numbers stay numbers", g.def.body)
							return
	check(touches > 0 and air / maxf(touches, 1.0) < 0.02, "wheels are on the road", "%.1f %% of %d looks in the air" % [100.0 * air / maxf(touches, 1.0), touches])
	check(tilt < 0.16, "bodies lean with the hill", "%.1f degrees off at most" % rad_to_deg(tilt))
	if belly < 1e8:
		check(belly > -0.03, "nobody sinks into the road", "%.2f m, %s" % [belly, belly_of])
	if draught > 0.0:
		check(draught < 0.6, "boats lie in the water as deep as they were built", "%.2f m off at most, %s" % [draught, draught_of])
	check(close > 0.8, "nobody touches the one in front", "%.1f m, %s" % [close, worst])
	check(slowest < fastest, "hills and drivers make a difference", "%.1f to %.1f m/s" % [slowest, fastest])


## The 4:15 from the station to its slot: is what one sees what the letter lands on, and does it feel the hills?
func _train(tree: SceneTree) -> void:
	print("\n[the 4:15]")
	var stage := Stage.new()
	tree.root.add_child(stage)
	stage.setup(1, 740.0)
	var fx := Fx.new()
	stage.add_child(fx)
	var gen := LevelGen.new(1, stage.look.get("marks", []))
	var lm := Landmarks.new()
	stage.add_child(lm)
	lm.setup(stage, gen, fx)
	var s := FlightSession.new(gen, PlaneStats.build({}, []))
	s.ready_at(700.0)
	lm.session = s
	var sp: Dictionary = gen.specials.filter(func(q: Dictionary) -> bool: return q.kind == &"train")[0]
	var act: Landmarks.Actor = lm.actors.filter(func(q: Landmarks.Actor) -> bool: return q.kind == "train" and absf(q.x - float(sp.x)) < 1.0)[0]
	var off := [0.0, 0.0, 0.0, 0.0, 0.0]
	var wheels := 0.0
	var speeds := Vector2(1e9, 0.0)
	var gap_lo := 1e9
	var gap_hi := 0.0
	var roll := 0.0
	sp["t0"] = 0.0
	for f in 1500:
		Stage.now += 1.0 / 60.0
		s.idle(1.0 / 60.0)
		lm.show_view(float(sp.x) + float(sp.get("go", 0.0)), 40.0, 1.0 / 60.0)
		var rigs: Array[Rig] = act.node.get_meta("rigs")
		var end := s.train_end(sp)
		var front: float = float(sp.x) + FlightSession.TRAIN_STOP + float(sp.go)
		if front > end - 1.0:
			break
		for i in rigs.size():
			var g := rigs[i]
			for d: float in [-1.6, 0.0, 1.6]:
				var r := s.roof(g.x + d)
				if not r.is_empty() and int(r.car) == i:
					off[i] = maxf(off[i], absf(g.roof(g.x + d) - float(r.top)))
			for k in g.hub.size():
				wheels = maxf(wheels, absf(g.gap(k, gen.ground)))
			if i > 0 and f > 30:
				var a := rigs[i - 1].pose() * Vector3(float(rigs[i - 1].def.tail), 1.0, 0.0)
				var b := g.pose() * Vector3(float(g.def.nose), 1.0, 0.0)
				gap_lo = minf(gap_lo, a.distance_to(b))
				gap_hi = maxf(gap_hi, a.distance_to(b))
		if f > 480:
			speeds = Vector2(minf(speeds.x, float(sp.v)), maxf(speeds.y, float(sp.v)))
		if f == 600:
			roll = rigs[1].turn
			roll -= rigs[1].x - float(sp.x) - FlightSession.TRAIN_STOP + float(FlightSession.TRAIN_CARS[1][0])
	check(off.max() < 0.10, "what one sees is what one lands on", "%s m apart at most" % str(off.map(func(v: float) -> float: return snappedf(v, 0.01))))
	check(wheels < 0.02, "every wheel is on the rails", "%.3f m" % wheels)
	check(gap_lo > 0.15 and gap_hi < 0.75, "the wagons stay together and never touch", "%.2f to %.2f m between them" % [gap_lo, gap_hi])
	check(speeds.y - speeds.x > 1.2, "it feels the hills", "%.1f to %.1f m/s" % [speeds.x, speeds.y])
	check(absf(roll) < 2.5, "wheels turn as far as they go", "%.1f m off after ten seconds" % absf(roll))
	stage.queue_free()
	await tree.process_frame
