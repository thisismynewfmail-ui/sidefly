extends SceneTree
## Simulated players on their way through the first three districts. Is there always something to buy, is steering
## within reach in the first minutes, and is Madame a treat rather than a job?
## Winds, prizes and fortunes are luck, so the average player has several evenings and the typical one counts.
## The whole journey, one player at a time and in detail: tests/_econ.gd

const PLAYERS := [
	{"name": "average, never calls on her", "skill": 0.5, "folds": -1, "seeds": [1, 2, 3]},
	{"name": "average, folds three times", "skill": 0.5, "folds": 3, "seeds": [1, 2, 3, 4, 5]},
	{"name": "first evening ever", "skill": 0.15, "folds": 2, "seeds": [2]},
	{"name": "only throws and watches", "skill": -1.0, "folds": -1, "seeds": [3]},
	{"name": "saves up for the flaps", "skill": 0.7, "folds": -1, "seeds": [4], "style": "steer"},
]
const DISTRICTS := 3
const AT_ONCE := 4                       ## more of them only get in each other's way

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok: passed += 1
	else: failed += 1
	print("  ok    " if ok else "  FAIL  ", what, "  ", detail)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	await process_frame
	var sim: GDScript = load("res://tests/sim_player.gd")
	var threads: Array[Thread] = []
	var them: Array[Array] = []
	var all: Array[Array] = []
	for q: Dictionary in PLAYERS:
		var evenings := []
		for roll: int in q.seeds:
			var p: RefCounted = sim.new()
			p.skill = q.skill
			p.folds = q.folds
			p.style = q.get("style", "cheap")
			evenings.append(p)
			all.append([p, roll])
		them.append(evenings)
	for i in AT_ONCE:
		var t := Thread.new()
		t.start(func() -> void:
			for k in range(i, all.size(), AT_ONCE):
				all[k][0].run(all[k][1], DISTRICTS))
		threads.append(t)
	for t in threads:
		while t.is_alive():
			await process_frame
		t.wait_to_finish()
	for i in them.size():
		_judge(PLAYERS[i].name, them[i], PLAYERS[i].get("style", "cheap") == "steer")
	print("\n[Madame]")
	var guests := them[1]
	var a := _mid(them[0], func(p: RefCounted) -> float: return _sum(p.world_throws))
	var b := _mid(guests, func(p: RefCounted) -> float: return _sum(p.world_throws))
	check(b <= a + 1.0 and b >= a * 0.6, "she helps, but nobody needs her", "%d throws with her, %d without" % [b, a])
	var told := 0
	var calls := 0
	var visits := 0
	for p: RefCounted in guests:
		told += _sum(p.fortunes.values())
		calls += p.calls
		visits += p.visits
	var each := float(told) / maxi(calls, 1)
	check(calls >= visits - 3 * guests.size() and each >= 1.0 and each <= 2.4, "two of the three folds bring a fortune", "%.2f, %d calls on %d visits" % [each, calls, visits])
	var first := _mid(guests, func(p: RefCounted) -> float: return p.first_call)
	check(first >= 4 and first <= 12, "the first one comes early, but not first", "after %d throws" % first)
	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)


func _sum(a: Array) -> int:
	return a.reduce(func(n: int, v: int) -> int: return n + v, 0)


## The typical evening: half of them had more, half of them less.
func _mid(evenings: Array, what: Callable) -> float:
	var l := evenings.map(what)
	l.sort()
	return l[l.size() / 2]


func _judge(who: String, evenings: Array, saves: bool) -> void:
	print("\n[%s]" % who)
	for p: RefCounted in evenings:
		print("  ", p.report())
	var first := _mid(evenings, func(p: RefCounted) -> float: return p.first_buy)
	check(first == 1.0, "the first three throws pay for the first stamp")
	var steer := _mid(evenings, func(p: RefCounted) -> float: return p.steer_at)
	check(steer >= 1 and steer <= 4, "flight controls within reach of a few visits", "visit %d" % steer)
	var dry := _mid(evenings, func(p: RefCounted) -> float: return p.worst_dry)
	check(dry <= (2 if saves else 1), "hardly ever a visit with nothing to buy", "%d in a row" % dry)
	var n := _mid(evenings, func(p: RefCounted) -> float: return p.world_throws[0])
	check(n >= 5 and n <= 20, "Boxtown takes an evening walk, not a night", "%d throws" % n)
	var t := _mid(evenings, func(p: RefCounted) -> float: return p.world_time[0])
	check(t >= 150.0 and t <= 780.0, "and a few minutes", "%.1f min" % (t / 60.0))
	var most := _mid(evenings, func(p: RefCounted) -> float: return p.bought_each.max())
	check(most <= (14 if saves else 9), "never a whole album at once", "%d on the richest visit" % most)
	var flown: Array = range(DISTRICTS).map(func(w: int) -> float: return _mid(evenings, func(p: RefCounted) -> float: return p.world_flight[w]))
	check(flown[1] > flown[0] * 1.8 and flown[2] > flown[1] * 1.1, "every district flies further than the last", str(flown.map(func(v: float) -> int: return roundi(v))))
