extends RefCounted
## A simulated player: throws, collects, shops after every third throw, keeps going to the Moon.

var skill := 0.5
var style := "cheap"          ## how they shop: cheap, steer, saver
var log: Array[String] = []
var visits: Array = []        ## [throws, coins before, purchases, coins after, world]
var world_throws: Array[int] = []
var world_time: Array[float] = []
var world_flight: Array[float] = []
var levels := {}
var coins := 0
var total_throws := 0
var total_time := 0.0
var first_buy := -1
var steer_at := -1
var dry := 0
var worst_dry := 0


func run(seed_value: int, last_world := 6, verbose := false) -> void:
	var ap := Autopilot.new(maxf(skill, 0.0), seed_value)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value * 31
	var in_round := 0
	var best := 0.0
	for w in last_world:
		var gen := LevelGen.new(w)
		var x := 0.0
		var throws := 0
		var time := 0.0
		var flown := 0.0
		while true:
			var stats := PlaneStats.build(levels)
			if skill < 0.0:
				stats.steer = 0 # someone who only ever throws and watches
			var s := FlightSession.new(gen, stats)
			s.clock = total_time
			s.ready_at(x)
			var y := gen.ground(x) + 2.3
			var sweet := FlightSession.sweet_angle(gen, stats, x, y)
			_launch_arc(gen, stats, x, y, sweet)
			var th := ap.throw_for(stats, sweet)
			s.launch(y, th[0], th[1], th[2])
			ap.run(s)
			var gate := false
			for e in s.events:
				if e.kind == &"gate":
					gate = true
			throws += 1
			total_throws += 1
			in_round += 1
			var d := s.distance()
			flown += d
			time += s.t + 7.0
			total_time += s.t + 7.0
			coins += s.coins + Economy.distance_pay(d, gen.world, stats)
			if th[2]:
				coins += Economy.crisp_pay(stats)
			if d > best:
				coins += Economy.best_pay(best, d, gen.world)
				best = d
			x = maxf(x, s.world_x())
			if in_round >= 3:
				in_round = 0
				total_time += 14.0
				_shop(w, rng)
			if gate:
				coins += Economy.gate_pay(w)
				total_time += 12.0
				if in_round != 0:
					in_round = 0
				_shop(mini(w + 1, 5), rng)
				break
			if throws > 80:
				break
		world_throws.append(throws)
		world_time.append(time)
		world_flight.append(flown / throws)
	if verbose:
		for l in log:
			print(l)


static func _launch_arc(gen: LevelGen, stats: PlaneStats, x: float, y: float, sweet: float) -> void:
	var pts := FlightSession.preview(gen, stats, x, y, stats.throw_max * 0.96, deg_to_rad(sweet), 1.6, float(gen.world.swoop.gap) * 1.2)
	for i in range(3, mini(pts.size(), 9)):
		gen.items.append(LevelGen.Item.new(&"coin", pts[i].x, pts[i].y, 0.0))
	gen.items.sort_custom(LevelGen._before)


func _shop(w: int, rng: RandomNumberGenerator) -> void:
	var before := coins
	var bought: Array[String] = []
	while true:
		var options: Array = []
		for u in Upgrades.LIST:
			var lv: int = levels.get(u.id, 0)
			if u.world > w or lv >= u.max:
				continue
			options.append([Upgrades.price(u.id, lv), u.id])
		if options.is_empty():
			break
		options.sort()
		var pick := ""
		if style != "cheap" and not levels.has("steer"):
			if first_buy >= 0:
				if coins >= Upgrades.price("steer", 0):
					pick = "steer"
				else:
					break  # saving up for the one they want
		if pick == "":
			if options[0][0] > coins:
				break
			# most people take one of the cheap ones, not strictly the cheapest
			var afford := options.filter(func(o: Array) -> bool: return o[0] <= coins)
			pick = afford[mini(rng.randi() % 2, afford.size() - 1)][1]
			if style == "saver" and rng.randf() < 0.35:
				break
		coins -= Upgrades.price(pick, levels.get(pick, 0))
		levels[pick] = levels.get(pick, 0) + 1
		bought.append(pick)
		if first_buy < 0:
			first_buy = visits.size() + 1
		if pick == "steer" and steer_at < 0:
			steer_at = visits.size() + 1
	dry = dry + 1 if bought.is_empty() else 0
	worst_dry = maxi(worst_dry, dry)
	visits.append([total_throws, before, bought.size(), coins, w])
	log.append("  visit %2d  world %d  throw %3d  had %7d  bought %s  left %d" % [visits.size(), w + 1, total_throws, before, ", ".join(bought), coins])
