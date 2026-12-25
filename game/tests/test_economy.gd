extends SceneTree
## Simulated players on their way through the first three districts. Is there always something to buy, is steering
## within reach in the first minutes, and is Madame a treat rather than a job?
## The whole journey, one player at a time and in detail: tests/_econ.gd

const PLAYERS := [
	{"name": "average, never calls on her", "skill": 0.5, "folds": -1, "seed": 1},
	{"name": "average, folds three times", "skill": 0.5, "folds": 3, "seed": 1},
	{"name": "first evening ever", "skill": 0.15, "folds": 2, "seed": 2},
	{"name": "only throws and watches", "skill": -1.0, "folds": -1, "seed": 3},
	{"name": "saves up for the flaps", "skill": 0.7, "folds": -1, "seed": 4, "style": "steer"},
]
const DISTRICTS := 3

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
	var them: Array[RefCounted] = []
	for q: Dictionary in PLAYERS:
		var p: RefCounted = sim.new()
		p.skill = q.skill
		p.folds = q.folds
		p.style = q.get("style", "cheap")
		them.append(p)
		var t := Thread.new()
		t.start(p.run.bind(int(q.seed), DISTRICTS))
		threads.append(t)
	for t in threads:
		while t.is_alive():
			await process_frame
		t.wait_to_finish()
	for i in them.size():
		_judge(PLAYERS[i].name, them[i])
	var alone: RefCounted = them[0]
	var guest: RefCounted = them[1]
	print("\n[Madame]")
	var a: int = _sum(alone.world_throws)
	var b: int = _sum(guest.world_throws)
	check(b <= a + 1 and b >= a * 0.6, "she helps, but nobody needs her", "%d throws with her, %d without" % [b, a])
	var told: int = guest.fortunes.values().reduce(func(n: int, v: int) -> int: return n + v, 0)
	var each: float = float(told) / maxi(guest.calls, 1)
	check(guest.calls >= guest.visits - 3 and each >= 1.0 and each <= 2.4, "a fortune or two on a visit", "%d in %d calls, %d visits" % [told, guest.calls, guest.visits])
	check(guest.first_call >= 4 and guest.first_call <= 12, "the first one comes early, but not first", "after %d throws" % guest.first_call)
	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)


func _sum(a: Array) -> int:
	return a.reduce(func(n: int, v: int) -> int: return n + v, 0)


func _judge(who: String, p: RefCounted) -> void:
	print("\n[%s]" % who)
	print("  ", p.report())
	check(p.first_buy == 1, "the first three throws pay for the first stamp")
	check(p.steer_at >= 1 and p.steer_at <= 4, "flight controls within reach of a few visits", "visit %d" % p.steer_at)
	check(p.worst_dry <= (2 if p.style == "steer" else 1), "hardly ever a visit with nothing to buy", "%d in a row" % p.worst_dry)
	check(p.world_throws[0] >= 5 and p.world_throws[0] <= 20, "Boxtown takes an evening walk, not a night", "%d throws" % p.world_throws[0])
	check(p.world_time[0] >= 150.0 and p.world_time[0] <= 780.0, "and a few minutes", "%.1f min" % (p.world_time[0] / 60.0))
	var most: int = p.bought_each.max()
	check(most <= (14 if p.style == "steer" else 9), "never a whole album at once", "%d at most" % most)
	var flown: Array = p.world_flight
	check(flown[1] > flown[0] * 1.8 and flown[2] > flown[1] * 1.1, "every district flies further than the last", str(flown.map(func(v: float) -> int: return roundi(v))))
