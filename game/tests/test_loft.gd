extends SceneTree
## The place above the sky: the beam holds, the things on it work once, the Stagehand throws letters back,
## and nobody can stay up there for ever.

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok:
		passed += 1
		print("  ok    ", what, "  ", detail)
	else:
		failed += 1
		print("  FAIL  ", what, "  ", detail)


## Everything a letter could own.
func full() -> Dictionary:
	var lv := {}
	for u: Dictionary in Upgrades.LIST:
		lv[u.id] = int(u.max)
	return lv


func session(world: int, lv: Dictionary, x: float, y: float, spd: float, deg: float) -> FlightSession:
	var s := FlightSession.new(LevelGen.new(world), PlaneStats.build(lv, []))
	s.gen.zones.clear()
	s.ready_at(x)
	s.launch(y, spd, deg_to_rad(deg))
	return s


func find(s: FlightSession, kind: StringName) -> Dictionary:
	for e in s.events:
		if e.kind == kind:
			return e
	return {}


func count(s: FlightSession, kind: StringName) -> int:
	return s.events.filter(func(e: Dictionary) -> bool: return e.kind == kind).size()


func _init() -> void:
	print("\n[the beam]")
	for a: Array in [[30.0, 20.0], [55.0, 40.0], [88.0, 45.0], [100.0, 40.0], [150.0, 30.0]]:
		var s := session(5, {}, 2000.0, 160.0, a[1], a[0])
		s.hand = 99.0                                   # nobody at home
		var top := 0.0
		var stall := 0.0
		for i in 240 * 6:
			s._tick()
			top = maxf(top, s.m.y)
			if s.m.y > 170.0: stall = maxf(stall, s.m.sep)
		check(top < FlightSession.LID + 0.8, "nothing gets past it at %.0f degrees and %.0f m/s" % a, "%.1f m" % top)
		if a[0] < 60.0: check(stall < 0.5, "and it turns the letter without stalling it", "%.2f" % stall)
	var b := session(5, {}, 2000.0, 170.0, 40.0, 60.0)
	var worst := -1e9
	for i in 2000:
		var before := 0.5 * b.m.speed() ** 2
		b._lid(FlightSession.STEP)
		b.m.y = FlightSession.LID - 12.0 + 13.0 * float(i) / 2000.0
		worst = maxf(worst, 0.5 * b.m.speed() ** 2 - before)
	check(worst < 1e-6, "turning under the beam gives no speed away for nothing", "%.9f" % worst)
	check(b.m.path_angle() < 0.0 and b.m.path_angle() > deg_to_rad(-9.0), "right at the beam it leads gently down", "%.1f degrees" % rad_to_deg(b.m.path_angle()))

	print("\n[what hangs there]")
	for w in 7:
		var seen := {}
		for k in range(-3, 40):
			var it := FlightSession.loft_thing(w, k)
			seen[it.what] = seen.get(it.what, 0) + 1
			if it.y < FlightSession.EDGE + 6.0 or it.y > FlightSession.LID: check(false, "hangs out of reach", str(it))
		check(seen.size() == 4, "all four things hang in district %d" % (w + 1), str(seen))
	for what: StringName in FlightSession.LOFT:
		var k := 10
		while FlightSession.loft_thing(2, k).what != what: k += 1
		var it := FlightSession.loft_thing(2, k)
		var s := session(2, {}, float(it.x) - 24.0, float(it.y), 24.0, 1.0)
		var coins := 0
		for i in 240 * 7:
			s.m.y = clampf(s.m.y, float(it.y) - 2.0, float(it.y) + 2.0)
			s.hand = -1.0
			s.loft_time = 0.0
			if s.m.x > float(it.x) + 50.0:
				s.m.x -= 60.0                                 # again past the same hook
			s._tick()
		coins = s.coins
		check(count(s, &"loft") == 1 and find(s, &"loft").what == what, "%s: bumped into once, however often one passes" % what, "%d coins" % coins)
		match what:
			&"stars": check(coins == 200, "spare stars pay like twenty coins", str(coins))
			&"can": check(count(s, &"rain_pay") >= 20 and count(s, &"rain_pay") <= 23, "the rain pays for its five and a half seconds", str(count(s, &"rain_pay")))
			&"fan":
				var t := session(2, {}, float(it.x) - 24.0, float(it.y), 24.0, 1.0)
				var before := 0.0
				var after := 0.0
				for i in 240 * 3:
					t.m.y = clampf(t.m.y, float(it.y) - 2.0, float(it.y) + 2.0)
					if count(t, &"loft") == 0: before = t.m.speed()
					t._tick()
					after = maxf(after, t.m.speed())
				check(after > before + 7.0, "the fan blows", "%.1f to %.1f m/s" % [before, after])

	print("\n[the Stagehand]")
	for q: Array in [[0, {}, 1.0], [3, {"arm": 8, "steer": 1}, 1.0], [5, full(), 1.0], [2, {}, -1.0]]:
		var s := session(q[0], q[1], 600.0 if q[0] == 0 else 2000.0, 174.0, 30.0, 4.0 if float(q[2]) > 0.0 else 176.0)
		var leap := 0.0
		var turn := 0.0
		var held := 0.0
		var from := Vector2.ZERO
		var fresh := 0.0
		for i in 240 * 12:
			var p := Vector2(s.world_x(), s.m.y)
			var th := s.m.theta
			if s.hand < 0.0: s.m.y = maxf(s.m.y, 172.0)
			p.y = s.m.y
			s._tick()
			leap = maxf(leap, p.distance_to(Vector2(s.world_x(), s.m.y)) / FlightSession.STEP)
			if s.hand >= FlightSession.REACH and s.hand < FlightSession.REACH + FlightSession.GRIP:
				held += FlightSession.STEP
				turn = maxf(turn, absf(wrapf(s.m.theta - th, -PI, PI)) / FlightSession.STEP)
			if count(s, &"flick") == 1 and fresh == 0.0:
				fresh = s.m.speed()
				from = Vector2(s.world_x(), s.m.y)
				break
		check(count(s, &"hand") == 1 and count(s, &"grip") == 1 and count(s, &"flick") == 1, "world %d%s: reaches, grips, throws" % [q[0] + 1, "" if float(q[2]) > 0.0 else ", to the left"], "held for %.2f s" % held)
		check(absf(fresh - s.hand_speed()) < 1.0, "and throws well", "%.0f m/s" % fresh)
		check(leap < s.hand_speed() * 1.35, "the letter never jumps", "at most %.0f m/s" % leap)
		check(turn < 14.0, "nor does it spin in his hand", "at most %.1f rad/s" % turn)
		var way := s.world_x() * s.dir
		for i in 240 * 3: s._tick()
		check(s.world_x() * s.dir > way + 60.0, "off it goes, the way it came", "%.0f m in 3 s" % (s.world_x() * s.dir - way))
		for i in 240 * 20: s._tick()
		check(count(s, &"hand") == 1, "once per flight is enough")

	print("\n[nobody lives up there]")
	for lv: Dictionary in [full(), {"arm": 8, "crease": 6, "steer": 1, "band": 3, "rocket": 3, "wings": 3}]:
		var s := session(5, lv, 3000.0, 172.0, 40.0, 8.0)
		var up := 0.0
		while s.phase != FlightSession.Phase.DONE and s.t < 899.0:
			# a pilot who wants nothing but to stay: up when sinking, level under the beam
			s.stick = clampf((174.0 - s.m.y) * 0.10 - s.m.vy * 0.12, -1.0, 1.0)
			s.burn = s.m.speed() < 14.0
			s._tick()
			if s.m.y > FlightSession.EDGE: up += FlightSession.STEP
		check(up < 260.0 and s.phase == FlightSession.Phase.DONE, "even a pilot who wants nothing else has to come down", "%.0f of %.0f s behind the scenes, %d things touched" % [up, s.t, count(s, &"loft")])
		# a good pilot down in the street makes about 0.9 coins' worth a second
		check(s.coins < up * s.stats.coin_value * 1.2, "and it pays no better than the street", "%.2f coins' worth a second" % (s.coins / maxf(up, 1.0) / s.stats.coin_value))

	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)
