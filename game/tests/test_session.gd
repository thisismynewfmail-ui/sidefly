extends SceneTree
## Rules of a throw: pickups, winds, bounces, landings, left throws, gates, determinism.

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
	print("\n[levels]")
	for w in 7:
		var a := LevelGen.new(w)
		var b := LevelGen.new(w)
		a.ensure(3000)
		b.ensure(800)
		b.ensure(3000)
		var same := a.items.size() == b.items.size()
		if same:
			for i in a.items.size():
				if a.items[i].x != b.items[i].x or a.items[i].y != b.items[i].y or a.items[i].kind != b.items[i].kind:
					same = false
					break
		var coins := 0
		var low := 0
		var pw := {}
		for it in a.items:
			if it.kind == &"coin":
				coins += 1
				if it.y < a.ground(it.x) + 0.8:
					low += 1
			else:
				pw[it.kind] = pw.get(it.kind, 0) + 1
		var span := minf(3000.0, a.length)
		check(same, "%s is the same page every time" % a.world.name, "%d coins/100 m, %s" % [coins * 100 / span, pw])
		check(low == 0, "no coin is buried")

	print("\n[a first throw]")
	var s := flight(0, {}, 0, 17, 10)
	check(s.distance() > 45 and s.distance() < 120, "lands in range", "%.0f m in %.1f s, %d coins" % [s.distance(), s.t, s.coins])
	var k := kinds(s)
	check(k.has(&"launch") and k.has(&"touchdown") and k.has(&"rest"), "launch, touchdown and rest are announced", str(k))
	var s2 := flight(0, {}, 0, 17, 10)
	check(s.distance() == s2.distance() and s.coins == s2.coins, "same throw, same result")

	print("\n[frame rate does not matter]")
	var dist := []
	for fps: float in [24.0, 60.0, 144.0]:
		var f := FlightSession.new(LevelGen.new(0), PlaneStats.build({}))
		f.ready_at(0)
		f.launch(2.2, 16.3, deg_to_rad(12))
		while f.phase != FlightSession.Phase.DONE:
			f.advance(1.0 / fps)
		dist.append(snappedf(f.distance(), 0.001))
	check(dist[0] == dist[1] and dist[1] == dist[2], "24, 60 and 144 fps land on the same spot", str(dist))

	print("\n[left throw]")
	s = flight(0, {}, 200, 17, 170)
	check(s.world_x() < 180 and s.dir < 0, "flies left, right way up", "to %.0f m" % s.world_x())

	print("\n[powerups]")
	for p: String in Powers.LIST:
		var g := LevelGen.new(3)
		g.items.clear()
		g.zones.clear()
		g._x = 1.0e9
		g.items.append(LevelGen.Item.new(StringName(p), 14.0, 3.4, 5.0))
		var f := FlightSession.new(g, PlaneStats.build({}))
		f.ready_at(0)
		f.launch(2.4, 17, deg_to_rad(8))
		while f.phase != FlightSession.Phase.DONE:
			f._tick()
		var g2 := LevelGen.new(3)
		g2.items.clear()
		g2.zones.clear()
		g2._x = 1.0e9
		var base := FlightSession.new(g2, PlaneStats.build({}))
		base.ready_at(0)
		base.launch(2.4, 17, deg_to_rad(8))
		while base.phase != FlightSession.Phase.DONE:
			base._tick()
		var pays: bool = p in ["headline", "magnet", "parcel"]
		check((f.distance() > base.distance() + 8.0) or pays, "%s helps" % p, "%.0f m, without %.0f m, %.1f s" % [f.distance(), base.distance(), f.t])

	print("\n[upgrades that act in the air]")
	var plain := flight(0, {"steer": 3}, 300, 20, 10, 0.8)
	var kick := flight(0, {"steer": 3, "band": 3}, 300, 20, 10, 0.8)
	check(kinds(kick).has(&"kick"), "rubber band fires", "%.0f m vs %.0f m" % [kick.distance(), plain.distance()])
	var bounce := flight(0, {"eraser": 2}, 300, 20, 10)
	check(kinds(bounce).get(&"bounce", 0) == 2, "eraser bounces twice", "%.0f m" % bounce.distance())
	var resc := flight(0, {"crane": 1}, 300, 20, 10)
	check(kinds(resc).get(&"rescue", 0) == 1, "cranes catch you once", "%.0f m" % resc.distance())
	var rocket := flight(0, {"steer": 3, "rocket": 4}, 300, 20, 10, 0.8)
	check(rocket.fuel <= 0.05 and rocket.distance() > plain.distance(), "rocket burns its fuel", "%.0f m" % rocket.distance())
	var wax := flight(0, {"wax": 5}, 300, 20, 10)
	var dry := flight(0, {}, 300, 20, 10)
	check(wax.distance() > dry.distance() + 15, "wax slides further", "%.0f m vs %.0f m" % [wax.distance(), dry.distance()])

	print("\n[gates]")
	s = flight(0, {}, 1185, 20, 10)
	check(kinds(s).has(&"gate"), "crossing the end of the page opens the gate")

	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)
