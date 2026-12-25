extends RefCounted
## The body of test_flock.gd: loaded late, because the scripts it names need the autoloads.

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
	(tree.root.get_node("Game") as Node).can_save = false
	for w in 7:
		var gen := LevelGen.new(w)
		var view := ItemsView.new()
		view.fx = Fx.new()
		tree.root.add_child(view)
		tree.root.add_child(view.fx)
		var worst := 9.0
		var where := ""
		var behind := 0.0
		var sat := 0.0
		var far := 0.0
		for dt: float in [1.0 / 60.0, 1.0 / 20.0]:                # a fast machine and a slow one
			for way in 3:
				var s := FlightSession.new(gen, PlaneStats.build({}, []))
				var x0 := [120.0, 640.0, 1000.0][way] as float
				s.ready_at(x0)
				view.setup(gen, s)
				view._train.clear()
				for i in 13:
					var b := view.birds.add(Vector3(x0 - 2.0 - i, gen.ground(x0) + 4.0, 0.0), i)
					b.data = {"t": 0.0}
					view._train.append(b)
				s.launch(gen.ground(x0) + 2.3, 20.0, 0.1)
				var t := 0.0
				var rest := 0.0
				while t < 12.0 if way < 2 else rest < 4.0 and t < 90.0:
					t += dt
					if s.phase == FlightSession.Phase.DONE:
						rest += dt
					Stage.now += dt
					# way 0 skims the ground, way 1 loops and dives at it, way 2 is a real throw to the landing
					if way < 2:
						s.idle(dt)
						s.m.x += 17.0 * dt
						var g := gen.terrain.height(s.world_x(), s.clock)
						var y := g + 0.7 if way == 0 else g + 1.0 + 9.0 * absf(sin(t * 1.7))
						s.m.vx = 17.0
						s.m.vy = (y - s.m.y) / dt
						s.m.y = y
						s.px = s.m.x
						s.py = s.m.y
					else:
						s.advance(dt)
					view.me = Vector3(s.view_x(), s.view_y(), 0.0)
					view._follow(dt)
					for b in view._train:
						var d := b.p.y - view._floor(b.p.x, b.p.y)
						if d < worst:
							worst = d
							where = "way %d after %.1f s" % [way, t]
						if b.p.y < view._floor(b.p.x, b.p.y) + 3.0:
							behind = minf(behind, b.p.z)
						far = maxf(far, Vector2(b.p.x - view.me.x, b.p.y - view.me.y).length())
				if way == 2:
					for b in view._train:
						sat = maxf(sat, absf(b.p.y - gen.terrain.height(b.p.x, s.clock) - 0.42))
		check(worst > 0.38, "%s: nobody flies into the ground" % Worlds.get_def(w).name, "%.2f m above it, %s" % [worst, where])
		check(behind > -0.6, "and nobody slips behind the street things", "%.2f m" % behind)
		check(sat < 0.6, "after the landing they sit on it", "%.2f m off" % sat)
		check(far < 34.0, "nobody is left behind", "%.0f m" % far)
		view.queue_free()
		view.fx.queue_free()
		await tree.process_frame
	print("\n%d passed, %d failed" % [passed, failed])
	tree.quit(1 if failed else 0)
