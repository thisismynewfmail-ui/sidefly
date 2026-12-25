extends RefCounted
## A simulated player with a save game of its own. Plays by the real rules: throws, collects, buys stamps, feeds cranes to
## Madame Crease and goes on until the Moon. The prices come out of these runs.

const HOUSE := preload("res://scripts/autoload/game.gd")

var skill := 0.5               ## 0 first evening, 1 knows every trick; below 0: only ever throws and watches
var style := "cheap"           ## how they shop: cheap, steer (saves up for the flaps), saver
var folds := 3                 ## how often they let Madame fold before they take it; -1 never call on her
var G: Node                    ## rules and save

var log: Array[String] = []
var world_throws: Array[int] = []
var world_time: Array[float] = []
var world_flight: Array[float] = []
var world_class: Array[int] = []
var total_time := 0.0
var visits := 0
var first_buy := -1
var steer_at := -1
var worst_dry := 0
var bought_each: Array[int] = []   ## stamps glued on, visit by visit
var _dry := 0

var calls := 0                 ## workshop visits on which they called on Madame
var fortunes := {}             ## what she foretold, and how often
var first_call := -1           ## throws made before the first fortune
var fold_coins := 0            ## money that came out of Pocket Money
var torn := 0
var cranes := 0                ## caught, won and hatched
var earned := 0
var free_stamps := 0


func run(seed_value: int, last_world := 6) -> void:
	G = HOUSE.new()
	G.can_save = false
	G.reset_to_defaults()
	G.dice.seed = seed_value * 17 + 5
	var ap := Autopilot.new(maxf(skill, 0.0), seed_value)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value * 31
	for w in last_world:
		G.d.world = w
		var time := 0.0
		var flown := 0.0
		var throws := 0
		while true:
			var s := _throw(ap, w)
			var gate := s.events.any(func(e: Dictionary) -> bool: return e.kind == &"gate")
			for e in s.events:
				Feats.book(G, e)
			var info: Dictionary = G.finish_throw(s, gate, false, false)
			throws += 1
			flown += float(info.distance)
			var t := s.t + 7.0 + (12.0 if gate else 0.0)
			time += t
			total_time += t
			if G.d.round >= 3 or info.has("unlocked") and int(info.unlocked) < 6:
				var before := total_time
				_workshop(w, rng)
				G.d.round = 0
				time += total_time - before
			if gate:
				world_class.append(int(info["class"]))
				break
			if throws > 90:
				world_class.append(0)
				break
		world_throws.append(throws)
		world_time.append(time)
		world_flight.append(flown / throws)
	cranes = G.d.flock_total
	earned = G.d.coins_total
	G.free()


func _throw(ap: Autopilot, w: int) -> FlightSession:
	var gen := LevelGen.new(w)
	gen.forget(G.d.cranes, G.d.letters, G.d.charms)
	var stats: PlaneStats = G.stats()
	if skill < 0.0:
		stats.steer = false
	var x: float = G.d.x[w]
	var s := FlightSession.new(gen, stats)
	s.clock = total_time
	s.ready_at(x)
	var y := gen.ground(x) + 2.3
	var sweet := FlightSession.sweet_angle(gen, stats, x, y)
	var pts := FlightSession.preview(gen, stats, x, y, stats.throw_max * 0.96, deg_to_rad(sweet), 1.6, float(gen.world.swoop.gap) * 1.2)
	for i in range(3, mini(pts.size(), 9)):
		gen.items.append(LevelGen.Item.new(&"coin", pts[i].x, pts[i].y, 0.0))
	gen.items.sort_custom(LevelGen._before)
	var th := ap.throw_for(stats, sweet)
	s.launch(y, th[0], th[1], th[2])
	ap.run(s)
	return s


func _workshop(w: int, rng: RandomNumberGenerator) -> void:
	visits += 1
	total_time += 14.0
	var had: int = G.coins()
	var bought: Array[String] = []
	var told: Array[String] = []
	if visits > 1 and folds >= 0:
		var first := true
		while G.can_fold():
			if first:
				calls += 1
				total_time += 9.0
				if first_call < 0:
					first_call = G.d.throws_total
			first = false
			told.append(_madame(rng))
	while true:
		var on: Array = G.on_sale().filter(func(u: Dictionary) -> bool: return not G.maxed(u.id) and (u.id != "bone" or folds >= 0))
		if on.is_empty():
			break
		var list := on.map(func(u: Dictionary) -> Array: return [G.full_price(u.id), u.id])
		list.sort()
		var pick := ""
		if G.d.gratis > 0:                               # a free one: the dearest, of course
			pick = list[-1][1]
			free_stamps += 1
		elif style != "cheap" and G.level("steer") == 0 and first_buy >= 0:
			if not G.affordable("steer"):
				break                                     # saving up for the one they want
			pick = "steer"
		else:
			var can := list.filter(func(o: Array) -> bool: return G.affordable(o[1]))
			if can.is_empty():
				break
			# most people take one of the cheap ones, not strictly the cheapest
			pick = can[mini(rng.randi() % 2, can.size() - 1)][1]
			if style == "saver" and rng.randf() < 0.35:
				break
		G.buy(pick)
		bought.append(pick)
		if first_buy < 0:
			first_buy = visits
		if pick == "steer" and steer_at < 0:
			steer_at = visits
	bought_each.append(bought.size())
	_dry = _dry + 1 if bought.is_empty() else 0
	worst_dry = maxi(worst_dry, _dry)
	log.append("  visit %2d  %-10s throw %3d  had %7d  bought %s%s  left %d  cranes %d" % [visits, Worlds.get_def(w).id, G.d.throws_total, had, ", ".join(bought) if bought else "-",
		"  told: " + ", ".join(told) if told else "", G.coins(), G.d.flock])


## Three cranes, a corner, a flap, and as many folds as they dare.
func _madame(rng: RandomNumberGenerator) -> String:
	var four: Array = G.deal()
	total_time += 12.0
	var id: String = four[rng.randi() % four.size()]
	G.pick_fortune(id)
	fortunes[id] = int(fortunes.get(id, 0)) + 1
	for i in folds:
		if not G.d.table.has("id") or int(G.d.table.n) >= Fortunes.FOLDS:
			break
		total_time += 4.0
		if G.fold() == "torn":
			torn += 1
			return id + " torn"
	var before: int = G.coins()
	var got: Dictionary = G.keep()
	if id == "coins":
		fold_coins += G.coins() - before
	return "%s %s" % [id, got.say]


func report() -> String:
	var n := 0
	for id: String in fortunes:
		n += fortunes[id]
	return "skill %4.1f %-5s folds %2d | first buy %d, steer %2d, worst dry %d | throws %s = %d | class %s | flight %s | min %s = %.0f | fortunes %d in %d calls (visits %d), first after %d throws, torn %d, cranes %d, earned %dk, folded %dk" % [
		skill, style, folds, first_buy, steer_at, worst_dry, world_throws, world_throws.reduce(func(a: int, b: int) -> int: return a + b, 0), world_class,
		world_flight.map(func(v: float) -> int: return roundi(v)), world_time.map(func(v: float) -> float: return snappedf(v / 60.0, 0.1)), total_time / 60.0,
		n, calls, visits, first_call, torn, cranes, earned / 1000, fold_coins / 1000]
