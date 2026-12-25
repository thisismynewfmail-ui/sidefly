extends SceneTree
## Madame Crease: are the odds what the card says, does the save game survive a closed window, do the fortunes do what they
## promise in the air, and do the Snapper and the wild cranes play by the rules?

var passed := 0
var failed := 0
var G: Node


func check(ok: bool, what: String, detail := "") -> void:
	if ok: passed += 1
	else: failed += 1
	print("  ok    " if ok else "  FAIL  ", what, "  ", detail)


func fresh(more := {}) -> void:
	G.reset_to_defaults()
	for k: String in more:
		G.d[k] = more[k]


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	await process_frame
	G = root.get_node("Game")
	G.can_save = false
	G.dice.seed = 7
	_odds()
	_table()
	_price()
	_payouts()
	_offers()
	_secrets()
	_luck()
	_flight()
	_birds()
	_snapper()
	_slips()
	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)


func _odds() -> void:
	print("\n[odds]")
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for n in Fortunes.FOLDS:
		check(n == 0 or Fortunes.hold(n) < Fortunes.hold(n - 1), "fold %d is harder than the one before" % (n + 1), "%d%%" % roundi(Fortunes.hold(n) * 100))
	# play a great many games with the real thing: the printed chance has to be the real one
	fresh({"flock": 1000000})
	var tried := [0, 0, 0, 0, 0, 0, 0]
	var held := [0, 0, 0, 0, 0, 0, 0]
	var sevens := 0
	for i in 12000:
		G.d.torn_row = 0
		G.pick_fortune("coins")
		while true:
			var n: int = G.d.table.n
			tried[n] += 1
			var r: String = G.fold()
			if r == "torn": break
			held[n] += 1
			if r == "seven":
				sevens += 1
				break
		G.d.table = {}
		G.d.charms = []
	for n in 7:
		var real := float(held[n]) / maxi(tried[n], 1)
		var slack := 3.5 * sqrt(0.25 / maxf(tried[n], 1.0))
		check(absf(real - Fortunes.hold(n)) < slack, "fold %d holds as often as the card says" % (n + 1), "said %.3f, was %.3f of %d" % [Fortunes.hold(n), real, tried[n]])
	var p := 1.0
	for n in 7: p *= Fortunes.hold(n)
	check(absf(float(sevens) / 12000.0 - p) < 0.006, "seven folds are rare but real", "%.1f%%, %d of 12000" % [p * 100, sevens])
	var best := 0
	var ev := 1.0
	var top := 1.0
	for n in 7:
		ev *= 2.0 * Fortunes.hold(n)
		if ev > top:
			top = ev
			best = n + 1
	check(best >= 3 and best <= 5, "it pays to stop somewhere in the middle", "after %d folds, worth %.1f layers" % [best, top])
	var seen := {}
	for i in 4000:
		var four := Fortunes.draw_four(rng)
		var u := {}
		for f in four: u[f] = true
		if four.size() != 4 or u.size() != 4:
			check(false, "four different fortunes", str(four))
			return
		for f in four: seen[f] = int(seen.get(f, 0)) + 1
	check(seen.size() == Fortunes.LIST.size(), "every fortune turns up", str(seen))


func _table() -> void:
	print("\n[the table]")
	fresh()
	check(not G.can_fold() and G.deal().is_empty(), "no cranes, no fortune")
	fresh({"flock": 5, "pay": 400.0})
	var four: Array[String] = G.deal()
	check(four.size() == 4 and G.d.flock == 2, "three cranes buy four flaps", str(four))
	# the window closes before a flap is lifted
	var ever: int = G.d.flock_total
	G.settle()
	check(G.d.flock == 5 and G.d.table.is_empty() and G.birds_needed() == 3 and G.d.flock_total == ever, "closing the game before choosing gives the cranes back")
	G.deal()
	G.pick_fortune("coins")
	var base: int = G.d.table.base
	check(base == Upgrades.friendly(60.0), "pocket money is worth a seventh of a throw", str(base))
	var folds := 0
	while folds < 3:
		if G.fold() == "torn":
			G.d.flock = 5
			G.d.torn_row = 0
			G.pick_fortune("coins")
			folds = 0
		else:
			folds += 1
	var j: Dictionary = JSON.parse_string(JSON.stringify(G.d))          # as it comes back from the disk
	G.d.table = j.table
	var before: int = G.coins()
	G.d.album = ["fortune"]
	G.settle()
	check(G.coins() - before == base * 8, "closing the game in the middle pays what lay on the table", "%d" % (G.coins() - before))
	check(int(G.settled.get("amount", 0)) == base * 8, "and says so next time", str(G.settled))
	check(G.fold() == "" and G.keep().is_empty(), "an empty table folds nothing and pays nothing")
	fresh({"unlocked": 1})
	check(G.house_treat() and G.can_fold(), "a new district: the first one is on the house")
	G.deal()
	check(not G.house_treat() and G.d.flock == 0, "but only the first")
	G.settle()
	check(G.house_treat() and G.d.flock == 0, "unless the window closed before a flap was lifted")


## With her, everything doubles: the price as well.
func _price() -> void:
	print("\n[the price]")
	fresh({"flock": 90, "unlocked": 2, "on_house": 1, "pay": 400.0})
	var paid := []
	for i in 5:
		var had: int = G.d.flock
		G.deal()
		G.pick_fortune("coins")
		G.keep()
		paid.append(had - int(G.d.flock))
	check(paid == [0, 3, 6, 12, 24], "every further fortune on one visit costs twice as many cranes", str(paid))
	check(not G.can_fold() and G.d.flock == 45, "45 cranes are not enough for the sixth", "%d needed" % G.birds_needed())
	G.d.flock = 30
	G.deal()
	check(G.d.flock == 30 and G.d.table.is_empty(), "she takes all of them or none")
	G.d.sitting = 2
	G.deal()
	G.settle()
	check(G.d.flock == 30 and G.birds_needed() == 12, "an unfinished big meal is paid back in full")
	var f := FlightSession.new(LevelGen.new(0), G.stats())
	f.ready_at(20.0)
	f.launch(3.0, 14.0, 0.15)
	while f.phase != FlightSession.Phase.DONE: f._tick()
	G.finish_throw(f, false, false, false)
	check(G.birds_needed() == 3, "one throw later she is hungry for three again")
	check(Fortunes.count(3) == "three" and Fortunes.count(12) == "twelve" and Fortunes.count(48) == "48", "and she can count")


func _payouts() -> void:
	print("\n[fortunes]")
	for id: String in ["golden", "tail", "light", "guard"]:
		fresh()
		G.d.table = {"id": id, "n": 3, "base": 20, "left": 30}
		var got: Dictionary = G.keep()
		check(int(G.d.fortunes.get(id, 0)) == 8, "%s lasts eight throws after three folds" % Fortunes.get_def(id).name, got.say)
		var plain := PlaneStats.build({})
		var s: PlaneStats = G.stats()
		check(s.golden != plain.golden or s.tailwind != plain.tailwind or s.gravity < plain.gravity or s.rescues > plain.rescues, "and changes the plane")
		for i in 8:
			var f := FlightSession.new(LevelGen.new(0), G.stats())
			f.ready_at(20.0)
			f.launch(3.0, 14.0, 0.15)
			while f.phase != FlightSession.Phase.DONE: f._tick()
			G.finish_throw(f, false, false, false)
			if i == 3:
				check(int(G.d.fortunes.get(id, 0)) == 4, "half used up after four throws")
		check(not G.d.fortunes.has(id), "and is gone after eight")
	fresh()
	G.d.table = {"id": "birds", "n": 2, "base": 20, "left": 30}
	G.keep()
	check(G.d.flock == 8, "Birds of a Feather brings cranes", str(G.d.flock))
	fresh({"fortunes": {"tail": 3}})
	var f := FlightSession.new(LevelGen.new(0), G.stats())
	f.ready_at(20.0)
	f.launch(0.6, 2.0, 0.0)
	while f.phase != FlightSession.Phase.DONE and f.t < 0.3: f._tick()
	f.m.x = f.x0 + 1.0
	G.finish_throw(f, false, false, false)
	check(int(G.d.fortunes.get("tail", 0)) == 3, "a throw that slipped out of the hand costs no fortune")
	fresh()
	G.d.table = {"id": "coins", "n": 7, "base": 20, "left": 30}
	G.keep()
	check(G.d.album.has("seven") and G.d.papers.has("madame"), "seven folds earn the stamp and her paper")


func _offers() -> void:
	print("\n[loose change]")
	fresh({"coins": 1000})
	var full: int = G.price("arm")
	G.d.table = {"id": "offer", "n": 1, "base": 20, "left": 30}
	G.keep()
	check(G.d.offer == 20 and G.price("arm") < full, "a fifth off the next stamp", "%d instead of %d" % [G.price("arm"), full])
	var c: int = G.coins()
	var p: int = G.price("arm")
	G.buy("arm")
	check(G.coins() == c - p and G.d.offer == 0, "used up by the purchase")
	fresh({"coins": 0, "told": 1})
	G.d.table = {"id": "offer", "n": 5, "base": 20, "left": 30}
	G.keep()
	check(G.d.gratis == 2 and G.price("steer") == 0, "folded five times: two stamps for nothing")
	c = G.coins()
	check(G.buy("steer") and G.buy("foil") and G.coins() == c and G.d.gratis == 0, "both can be glued on without money")
	check(not G.affordable("wax") or G.coins() >= G.price("wax"), "the third one costs again")
	fresh({"offer": 80})
	G.d.table = {"id": "offer", "n": 1, "base": 20, "left": 30}
	G.keep()
	check(G.d.gratis == 1 and G.d.offer == 0, "eighty and twenty per cent make a free one")
	check(not G.on_sale().any(func(u: Dictionary) -> bool: return u.id == "bone"), "the bone folder is only sold to people who know her")
	G.d.told = 1
	G.d.unlocked = 1
	check(G.on_sale().any(func(u: Dictionary) -> bool: return u.id == "bone"), "and then it is")


func _secrets() -> void:
	print("\n[a little bird]")
	fresh({"unlocked": 2, "world": 1})
	G.d.x[1] = 1500.0
	check(G.hidden_spots().size() == 15, "three districts hide fifteen things", str(G.hidden_spots().size()))
	G.d.table = {"id": "secret", "n": 2, "base": 20, "left": 15}
	var got: Dictionary = G.keep()
	check(got.lit.size() == 4 and G.d.beacons.size() == 4, "four beacons after two folds", str(got.lit))
	check(int(got.lit[0][1]) == 1 and float(got.lit[0][2]) > 1500.0, "the first one stands ahead of the letter")
	var seen := 0
	for w in 7: seen += G.beacons(w).size()
	check(seen == 4, "every beacon is drawn in its district")
	var key: String = got.lit[0][0]
	if key.begins_with("crane:"): G.find_crane(int(key.get_slice(":", 1)))
	else: G.find_letter(int(key.get_slice(":", 1)))
	seen = 0
	for w in 7: seen += G.beacons(w).size()
	check(seen == 3, "and goes out when the thing is found")


func _luck() -> void:
	print("\n[luck]")
	check(Fortunes.luck(18, 4, 0) > Fortunes.luck(9, 2, 0) and Fortunes.luck(18, 4, 9) <= 0.85, "golden cranes and the bone folder help, up to a point", "%.2f" % Fortunes.luck(18, 4, 0))
	fresh()
	G.dice.seed = 3
	var row := 0
	while G.d.torn_row < 3:
		if G.d.table.is_empty(): G.pick_fortune("coins")
		G.fold()
		row += 1
	check(G.d.album.has("house") and G.has_charm("wishbone"), "three torn in a row: the house wins, and has mercy")
	check(G.fold_luck() >= 0.25, "after two in a row she is gentle", "%.2f" % G.fold_luck())
	# the wishbone mends one per visit
	G.d.torn_row = 0
	G.d.throws_total = 9
	var mended := 0
	var torn := 0
	for i in 40:
		if G.d.table.is_empty(): G.pick_fortune("coins")
		match G.fold():
			"mended": mended += 1
			"torn": torn += 1
			"seven": G.d.table = {}
	check(mended == 1 and torn > 0, "the wishbone mends once per visit", "%d mended, %d torn" % [mended, torn])
	G.d.throws_total = 12
	for i in 60:
		if G.d.table.is_empty(): G.pick_fortune("coins")
		match G.fold():
			"mended":
				mended += 1
				break
			"seven": G.d.table = {}
	check(mended == 2, "and again on the next one")


func fly(w: int, x: float, st: PlaneStats, spd := 15.0) -> FlightSession:
	var s := FlightSession.new(LevelGen.new(w), st)
	s.ready_at(x)
	s.launch(s.gen.ground(x) + 2.4, spd, 0.20)
	while s.phase != FlightSession.Phase.DONE:
		s._tick()
	return s


func _flight() -> void:
	print("\n[in the air]")
	var mean := func(f: Dictionary) -> Array:
		var d := 0.0
		var c := 0
		for i in 14:
			var s := fly(0, 30.0 + i * 61.0, PlaneStats.build({}, [], f))
			d += s.distance() / 14.0
			c += s.coins
		return [d, c]
	var plain: Array = mean.call({})
	for id: String in ["tail", "light", "guard"]:
		var got: Array = mean.call({id: 1})
		check(got[0] > plain[0] * 1.08, "%s carries further" % Fortunes.get_def(id).name, "%.0f m instead of %.0f" % [got[0], plain[0]])
	var gold: Array = mean.call({"golden": 1})
	check(gold[1] == plain[1] * 2, "Golden Hour doubles every coin", "%d instead of %d" % [gold[1], plain[1]])


func _birds() -> void:
	print("\n[wild cranes]")
	for w in 7:
		var g := LevelGen.new(w)
		g.ensure(minf(g.length, 9000.0))
		var n := 0
		var bad := 0
		for it in g.items:
			if it.kind == &"bird":
				n += 1
				if it.y < g.ground(it.x) + 1.4 or it.x < 20.0 or it.x > g.length: bad += 1
		# two to five along a typical flight: enough for her to be hungry again after three throws, not enough to live there
		var flight: float = [150.0, 520.0, 850.0, 1100.0, 1700.0, 3600.0, 2400.0][w]
		var along := n * flight / minf(g.length, 9000.0)
		check(along > 1.2 and along < 6.0 and bad == 0, "world %d has cranes, all of them in the air" % (w + 1), "%d, %.1f along a typical flight" % [n, along])
	var got := 0
	for i in 10:
		got += fly(0, 0.0 + i * 47.0, PlaneStats.build({}), 12.0 + i * 0.4).flock
	check(got >= 3, "beginners catch some without trying", "%d in ten throws" % got)
	var near := fly(0, 40.0, PlaneStats.build({}, ["whistle"]), 16.0).flock
	check(near >= fly(0, 40.0, PlaneStats.build({}), 16.0).flock, "the whistle calls them closer", str(near))


## What comes with the winnings, and what the little doors remember.
func _slips() -> void:
	print("\n[slips and creases]")
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var ids := Album.LIST.map(func(q: Dictionary) -> String: return q.id)
	check(Fortunes.SLIPS.all(func(s: Array) -> bool: return ids.has(s[0]) or s[0] == ""), "every hint belongs to a stamp that exists",
		str(Fortunes.SLIPS.map(func(s: Array) -> String: return s[0]).filter(func(k: String) -> bool: return not ids.has(k))))
	var all := {}
	for s: Array in Fortunes.SLIPS:
		all[s[0]] = 1
	var stale := false
	var hints := 0
	for i in 400:
		if not Fortunes.WISDOM.has(Fortunes.slip(all, rng)): stale = true
		if not Fortunes.WISDOM.has(Fortunes.slip({}, rng)): hints += 1
	check(not stale, "no hints about what has been found")
	check(hints > 200 and hints < 330, "about two in three slips know something", "%d of 400" % hints)
	var lucky := true
	for i in 200:
		var l := Fortunes.numbers(rng).trim_prefix("lucky numbers").split(" ", false)
		var real := false
		for k in l:
			if int(k) in [42, 404, 100, 200, 300, 500, 7]: real = true
		if l.size() != 4 or not real: lucky = false
	check(lucky, "four numbers, and one of them really is lucky")
	fresh({"flock": 30})
	G.dice.seed = 33
	G.pick_fortune("coins")
	var n := 0
	while G.fold() == "held": n += 1
	G.keep()
	check(int(G.d.fold_log.get("coins", 0)) == int(G.d.folds_best) and int(G.d.fold_log.get("coins", 0)) >= n and n > 0, "the door remembers the best number of folds", "%d" % int(G.d.fold_log.get("coins", 0)))
	G.pick_fortune("coins")
	G.keep()
	check(int(G.d.fold_log.coins) >= n, "and never forgets it")


func _snapper() -> void:
	print("\n[the Snapper]")
	var stage := [{"x": 420.0}, {"x": 530.0}, {"x": 1182.0}, {"x": 1512.0}]
	var crowd := 0
	var birds := 0
	var g3 := LevelGen.new(1, stage)
	for s in g3.specials:
		if s.kind == &"snapper":
			for q: Dictionary in stage:
				if absf(float(q.x) - float(s.x)) < 45.0: crowd += 1
			for it in g3.items:
				if it.kind == &"bird" and absf(it.x - float(s.x)) < 12.0: birds += 1
	check(crowd == 0 and birds == 0, "nobody stands in its light", "%d residents, %d cranes too close" % [crowd, birds])
	for w in range(1, 6):
		var g := LevelGen.new(w)
		var n := g.specials.filter(func(s: Dictionary) -> bool: return s.kind == &"snapper")
		var close := 0
		for s: Dictionary in n:
			for o in g.specials:
				if o.kind != &"snapper" and absf(float(o.x) - float(s.x)) < 90.0: close += 1
		check(n.size() >= 2 and close == 0, "world %d has Snappers, away from everything else" % (w + 1), "%d in %d m" % [n.size(), int(g.length)])
	var pass_ := func(open: bool, stake: int, charms: Array, y_off := 0.0) -> FlightSession:
		var g := LevelGen.new(1)
		var s := FlightSession.new(g, PlaneStats.build({}, charms))
		var sn: Dictionary = g.specials.filter(func(q: Dictionary) -> bool: return q.kind == &"snapper")[0]
		s.ready_at(sn.x - 12.0)
		s.launch(sn.y, 16.0, 0.0)
		s.coins = stake
		sn.phase = 0.0
		s.clock = FlightSession.BITE * (0.35 if open else 0.92) - 12.0 / 16.0 + FlightSession.BITE * 4.0
		while s.world_x() < sn.x + 4.0 and s.phase == FlightSession.Phase.AIR:
			s.m.y = sn.y + y_off
			s.m.vy = 0.0
			if s.world_x() < sn.x - 0.4: s.m.vx = 16.0
			s._tick()
		return s
	var a: FlightSession = pass_.call(true, 500, [])
	var gained := 0
	for e in a.events:
		if e.kind == &"snap" and e.ok: gained = e.value
	check(gained >= 500 and a.snaps == 1, "straight through the open mouth doubles what you carry", "+%d" % gained)
	var b: FlightSession = pass_.call(false, 500, [])
	var lost := 0
	for e in b.events:
		if e.kind == &"snap" and not e.ok: lost = e.value
	check(lost >= 250 and lost < 400 and b.m.vx < 12.0, "shut: it keeps half and spits you out", "-%d, %.1f m/s" % [lost, b.m.vx])
	var c: FlightSession = pass_.call(false, 500, [], 5.0)
	check(not c.events.any(func(e: Dictionary) -> bool: return e.kind == &"snap"), "above it nothing happens")
	var share := func(st: PlaneStats) -> float:
		var n := 0
		for i in 1000:
			if FlightSession.mouth(i * 0.01, 0.0, st.mouth) > 0.4: n += 1
		return n / 1000.0
	var s0: float = share.call(PlaneStats.build({}))
	var s1: float = share.call(PlaneStats.build({}, ["tooth"]))
	check(s0 > 0.42 and s0 < 0.65 and s1 > s0 + 0.12, "open about half of the time, longer with the tooth", "%.2f and %.2f" % [s0, s1])
