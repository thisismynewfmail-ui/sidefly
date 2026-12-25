extends SceneTree
## Every special thing in the city: is it there, does flying by set it off, and can everything in the logbook be earned?

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok: passed += 1
	else: failed += 1
	print("  ok    " if ok else "  FAIL  ", what, "  ", detail)


## Fly level through a point, coming from `back` metres before it. Returns the events.
func pass_by(w: int, x: float, y: float, back := 14.0, speed := 16.0, charms := [], secs := 3.0) -> Array:
	var s := FlightSession.new(LevelGen.new(w), PlaneStats.build({"steer": 1}, charms))
	s.ready_at(x - back)
	s.launch(y, speed, 0.0)
	var n := int(secs / FlightSession.STEP)
	for i in n:
		if s.phase == FlightSession.Phase.DONE: break
		# hold it on a line: we test the thing, not the pilot
		if s.world_x() < x + 6.0:
			s.m.y = lerpf(s.m.y, y, 0.4)
			s.m.vy = 0.0
			s.m.vx = speed
			s.m.theta = 0.0
			s.m.omega = 0.0
		s._tick()
	return s.events


func has(ev: Array, kind: StringName, key := "", value: Variant = null) -> bool:
	for e: Dictionary in ev:
		if e.kind == kind and (key == "" or str(e.get(key)) == str(value)):
			return true
	return false


func spot(w: int, kind: StringName, n := 0) -> Dictionary:
	for s in LevelGen.new(w).specials:
		if s.kind == kind:
			if n == 0: return s
			n -= 1
	return {}


func _init() -> void:
	print("\n[things to fly by]")
	for q: Array in [[0, "scarecrow", 0.0], [0, "ufo", -4.0], [2, "cat", 1.0], [2, "window", 0.0], [2, "ape", 3.0], [5, "rose", 3.0]]:
		var s := spot(q[0], StringName(q[1]))
		check(not s.is_empty(), "%s is there" % q[1])
		var ev := pass_by(q[0], s.x, s.y + q[2])
		check(has(ev, &"special", "what", q[1]), "%s notices the letter" % q[1], "x %.0f y %.0f" % [s.x, s.y])
		check(not has(pass_by(q[0], s.x, s.y + 26.0), &"special", "what", q[1]), "%s stays quiet when you pass far above" % q[1])

	print("\n[things in motion]")
	var w := spot(3, &"whale")
	var ev := pass_by(3, w.x, LevelGen.new(3).ground(w.x) + 9.0, 33.0, 14.0)
	check(has(ev, &"whale_rise") and has(ev, &"special", "what", "whale"), "the whale comes up and blows")
	var tr := spot(1, &"train")
	for ticket: bool in [false, true]:
		for speed: float in [13.0, 16.0, 21.0]:
			var S := FlightSession.new(LevelGen.new(1), PlaneStats.build({}, ["ticket"] if ticket else []))
			S.ready_at(tr.x - 60.0)
			S.launch(S.gen.ground(tr.x - 60.0) + 6.0, speed, 0.0)
			for i in int(40.0 / FlightSession.STEP):
				if S.phase != FlightSession.Phase.AIR: break
				if not has(S.events, &"train"):                                       # come in low, then set it down on the roof
					var over := not S.riding.is_empty()
					S.m.vx = speed
					S.m.vy = -2.0 if over else 0.0
					S.m.theta = 0.0
					if not over: S.m.y = S.gen.ground(S.m.x) + 4.6
				S._tick()
			for i in int(60.0 / FlightSession.STEP):
				if S.phase == FlightSession.Phase.DONE: break
				S._tick()
			check(has(S.events, &"train_go"), "the tape train sets off", "ticket" if ticket else "")
			check(has(S.events, &"train"), "and can be ridden at %.0f m/s" % speed, "%.0f m in all" % S.distance())

	print("\n[seven gates]")
	var t0 := spot(3, &"torii")
	var S := FlightSession.new(LevelGen.new(3), PlaneStats.build({}, []))
	S.ready_at(t0.x - 14.0)
	S.launch(S.gen.ground(t0.x) + 4.0, 18.0, 0.0)
	for i in int(20.0 / FlightSession.STEP):
		if S.world_x() > float(t0.x) + 7 * 34.0: break
		S.m.y = S.gen.ground(S.m.x) + 4.0
		S.m.vy = 0.0
		S.m.vx = 18.0
		S.m.theta = 0.0
		S._tick()
	check(has(S.events, &"special", "what", "torii"), "all seven in one flight", "%d counted" % S._torii)

	print("\n[a constellation]")
	S = FlightSession.new(LevelGen.new(5), PlaneStats.build({}, []))
	var stars := S.gen.items.filter(func(it: LevelGen.Item) -> bool: return it.kind == &"star")
	check(stars.size() == 7 or stars.size() == 5, "the stars are out", str(stars.size()))
	S.ready_at(stars[0].x - 10.0)
	S.launch(stars[0].y, 16.0, 0.0)
	for it: LevelGen.Item in stars:                                                       # in order
		for i in 400:
			var d := Vector2(it.x - S.m.x, it.y - S.m.y)
			if d.length() < 0.6: break
			var v := d.normalized() * 16.0
			S.m.vx = v.x
			S.m.vy = v.y
			S.m.theta = 0.0
			S._tick()
	check(has(S.events, &"stars"), "joined in order")

	print("\n[high up]")
	S = FlightSession.new(LevelGen.new(0), PlaneStats.build({}, []))
	S.ready_at(100)
	S.launch(40.0, 15.0, 0.0)
	for i in 30: S._tick()
	check(has(S.events, &"sun"), "above 34 m the Moon gets its nightcap")
	S.launch(172.0, 15.0, 0.0)
	for i in 30: S._tick()
	check(has(S.events, &"edge"), "above 165 m you see how it is done")

	print("\n[the clock]")
	var c := spot(4, &"clock")
	check(not c.is_empty(), "the tower is there")
	print("        now is second %.1f of 15; it strikes during the first 2.4" % fmod(Time.get_unix_time_from_system(), 15.0))

	print("\n[everything lost can be picked up]")
	for wi in 6:
		var g := LevelGen.new(wi)
		for k: StringName in [&"crane", &"letter", &"charm"]:
			for it: LevelGen.Item in g.items.filter(func(i: LevelGen.Item) -> bool: return i.kind == k):
				var e := pass_by(wi, it.x, it.y)
				var got := has(e, {&"crane": &"golden_crane", &"letter": &"letter", &"charm": &"charm"}[k])
				if not got or it.y > 62.0:
					check(got, "%s %d in world %d" % [k, it.v, wi + 1], "at %.0f, %.0f m up" % [it.x, it.y - g.ground(it.x)])
				else:
					passed += 1
		check(g.items.filter(func(i: LevelGen.Item) -> bool: return i.kind == &"crane").size() == 3, "world %d hides three cranes" % (wi + 1))
		check(g.items.filter(func(i: LevelGen.Item) -> bool: return i.kind == &"letter").size() == 2, "world %d hides two scraps" % (wi + 1))
	var all := LevelGen.new(2)
	var before := all.items.size()
	all.forget([6, 7], [4], [])
	check(all.items.size() == before - 3, "what has been found does not hang there again")

	print("\n[feats in the air are written down]")
	var book: Node = load("res://scripts/autoload/game.gd").new()
	book.can_save = false
	book.reset_to_defaults()
	var feats := [{"kind": &"loop", "n": 1}, {"kind": &"loop", "n": 3}, {"kind": &"recover"}, {"kind": &"surf", "time": 4.2}, {"kind": &"wave", "n": 2}, {"kind": &"skim"},
		{"kind": &"sun"}, {"kind": &"edge"}, {"kind": &"loft", "what": &"lamp"}, {"kind": &"kite_end"}, {"kind": &"stars"}, {"kind": &"train"}, {"kind": &"golden_crane", "n": 4}, {"kind": &"letter", "n": 2}, {"kind": &"charm", "id": "whistle"}]
	for who: String in ["scarecrow", "ufo", "cat", "window", "ape", "rose", "whale", "torii", "clock"]:
		feats.append({"kind": &"special", "what": who})
	for e: Dictionary in feats:
		var first: bool = Feats.book(book, e)
		var again: bool = Feats.book(book, e)
		check(first and not again, "%s %s counts, once" % [e.kind, e.get("what", e.get("n", ""))])
	check(not Feats.book(book, {"kind": &"surf", "time": 1.0}) and not Feats.book(book, {"kind": &"bounce"}) and not Feats.book(book, {"kind": &"loft", "what": &"can"}), "and a hop is no feat")
	var in_the_air: Array = (book.d.album as Array) + (book.d.charms as Array)
	book.free()

	print("\n[the logbook can be filled]")
	var src := ""
	for dir: String in ["res://scripts", "res://scripts/autoload", "res://scripts/ui", "res://scripts/play"]:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".gd"): src += FileAccess.get_file_as_string(dir + "/" + f)
	for a in Album.LIST:
		var id := String(a.id)
		var ok := in_the_air.has(id) or src.contains("award(\"%s\")" % id) or (id.begins_with("m") and id.trim_prefix("m").is_valid_int() and src.contains("award(\"m%d\"")) or (id.begins_with("world") and src.contains("award(\"world%d\""))
		if not ok: check(false, "stamp %s is never given" % id)
		else: passed += 1
	for a in Charms.LIST:
		var id := String(a.id)
		if in_the_air.has(id) or src.contains("find_charm(\"%s\")" % id) or id == "compass": passed += 1
		else: check(false, "item %s is never found" % id)
	for a in Papers.LIST:
		var id := String(a.id)
		if id == "letter" or src.contains("find_paper(\"%s\")" % id) or src.contains("\"homework\", \"kraft\", \"news\", \"washi\", \"blueprint\", \"stars\"") and id in ["homework", "kraft", "news", "washi", "blueprint", "stars"]: passed += 1
		else: check(false, "paper %s is never found" % id)
	check(true, "%d stamps, %d items, %d papers" % [Album.LIST.size(), Charms.LIST.size(), Papers.LIST.size()])

	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)
