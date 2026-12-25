extends SceneTree
## Long flights: every world, weak and strong pilots. Every flight must end, none may break.

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok:
		passed += 1
		print("  ok    ", what, "  ", detail)
	else:
		failed += 1
		print("  FAIL  ", what, "  ", detail)


func kinds(s: FlightSession) -> Dictionary:
	var d := {}
	for e in s.events:
		d[e.kind] = d.get(e.kind, 0) + 1
	return d


func flight(world: int, lv: Dictionary, x: float, spd: float, deg: float, skill := -1.0, charms := []) -> FlightSession:
	var s := FlightSession.new(LevelGen.new(world), PlaneStats.build(lv, charms))
	s.ready_at(x)
	s.launch(s.gen.ground(x) + 2.2, spd, deg_to_rad(deg))
	var a := Autopilot.new(maxf(skill, 0.0), 5)
	if skill < 0.0:
		while s.phase != FlightSession.Phase.DONE:
			s._tick()
	else:
		a.run(s)
	return s


func _init() -> void:
	print("\n[every world, several pilots]")
	for w in 7:
		var row := ""
		for sk: float in [0.2, 0.9]:
			var worst := 0.0
			var sum := 0.0
			var n := 5
			for i in n:
				var lv := {"arm": w * 2, "crease": w * 2, "steer": mini(w + 1, 5), "wings": w, "foil": w}
				var st := PlaneStats.build(lv)
				var g := LevelGen.new(w)
				var x := 150.0 + i * 160.0
				var f := FlightSession.new(g, st)
				f.ready_at(x)
				var a := Autopilot.new(sk, i + 1)
				var th := a.throw_for(st, 12.0)
				f.launch(g.ground(x) + 2.2, th[0], th[1], th[2])
				a.run(f)
				sum += f.distance()
				worst = maxf(worst, f.t)
				if is_nan(f.m.x) or f.phase != FlightSession.Phase.DONE:
					worst = 9999.0
			row += "  skill %.1f: %.0f m avg, longest %.0f s" % [sk, sum / n, worst]
			check(worst < 390.0, "%s, skill %.1f always ends" % [LevelGen.new(w).world.name, sk], "%.0f m avg, longest %.0f s" % [sum / n, worst])

	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)
