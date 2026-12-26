extends RefCounted

var passed := 0
var failed := 0
var tree: SceneTree
var p: RefCounted                                 ## somebody who plays (night_run_run.gd)
var n: Night


func check(ok: bool, what: String, detail := "") -> void:
	if ok:
		passed += 1
		print("  ok    ", what, "  ", detail)
	else:
		failed += 1
		print("  FAIL  ", what, "  ", detail)


func go(tree_: SceneTree, part: String) -> void:
	tree = tree_
	seed(4)
	p = (load("res://tests/night_run_run.gd") as GDScript).new()
	p.setup(tree)
	n = p.night
	match part:
		"rules":
			await _exact()
			await _hands()
			await _fall()
		"one": await _through("one", ["dock", "alley", "street", "north", "party", "sign", "duel", "plaza", "office"], "next")
		"two": await _through("two", ["chute", "hall", "belts", "gallery", "tower", "first", "second", "third", "moon"], "done")
	print("%d ok, %d failed" % [passed, failed])


func frames(k: int) -> void:
	for i in k: await p.frame()


func _exact() -> void:
	print("[what one sees is what one hits]")
	await p._step(["stage", "one", "street"])
	await p._step(["free"])
	await p._step(["guns"])
	await p._step(["at", 14, 24, 0, 0, 0])
	var eye := n.postman.face()
	var miss := n.trace(eye, eye + Vector3(0, 0, -200))
	check(not miss.has("foe"), "an empty street has nobody in it")
	# a Crumple: every point of its paper, and the air beside it
	var c: Crumple = n.foes.spawn("crumple", Vector3(14, 0.1, -33), {})
	await frames(3)
	var seen := 0
	var good := 0
	for i in 60:
		var x := randi_range(1, c.skin.nx - 3)
		var y := randi_range(1, c.skin.ny - 3)
		var at := Vector3.ZERO                            # the middle of a facet: a corner may lie on the very outline
		for q: int in [y * c.skin.nx + x, y * c.skin.nx + x + 1, (y + 1) * c.skin.nx + x]: at += c.frame * c.skin._where(q, c.from, c.to, c.k) / 3.0
		var h := n.foes.touch(n.postman.face(), at + (at - n.postman.face()).normalized() * 0.05)
		seen += 1
		if not h.is_empty() and h.foe == c and h.position.distance_to(at) < 1.4: good += 1
	check(good == seen, "a staple aimed at any point of a Crumple meets paper", "%d of %d" % [good, seen])
	var wide := 0
	for i in 60:
		var a := TAU * i / 60.0
		var at := c.middle + Vector3(cos(a), sin(a), 0) * 1.35
		if not n.foes.touch(n.postman.face(), at + (at - n.postman.face())).is_empty(): wide += 1
	check(wide == 0, "and one that goes past it does not", "%d of 60" % wide)
	n.foes.clear()
	# Jack: box shut, box open, box behind a wall
	var j: Jack = n.foes.spawn("jack", Vector3(14, 0.0, -34), {"hidden": false, "yaw": 0.0})
	await frames(2)
	var hp := j.hp
	var box := j.global_position + Vector3(0, 1.0, 0)
	var h := n.trace(n.postman.face(), box)
	h = n.trace(n.postman.face(), n.postman.face() + (box - n.postman.face()) * 1.5)
	check(h.get("foe") == j, "the parcel stands in the way")
	check(j.weak(h, "staple") < 0.3, "but cardboard does not mind much")
	await frames(24)
	check(j.is_out(), "then he comes out", j.state)
	h = n.trace(n.postman.face(), n.postman.face() + (j.soft() - n.postman.face()) * 1.5)
	check(h.get("foe") == j and j.parts[h.part][0] in ["jk_head", "jk_jaw", "jk_hat"], "aim at his head and it is his head", str(j.parts[h.part][0]) if h.has("part") else "")
	check(j.weak(h, "staple") > 1.6, "which he minds")
	hp = j.hp
	n.arms.gun = "stapler"
	n.postman.yaw = atan2(-(j.soft() - n.postman.face()).x, -(j.soft() - n.postman.face()).z)
	n.postman.pitch = asin((j.soft() - n.postman.face()).normalized().y)
	n.postman.place_eye(0.0)
	n._on_fired("stapler", n.postman.face(), [(j.soft() - n.postman.face()).normalized()])
	check(absf(hp - j.hp - 18.0) < 0.01, "one staple in the head: 18", "%.1f" % (hp - j.hp))
	hp = j.hp
	n._on_fired("stapler", n.postman.face(), [Vector3(0, 1, 0)])
	check(j.hp == hp, "one into the sky: nothing")
	n.foes.clear()
	# a wall is a wall
	await p._step(["at", 14, 24, 0, 90, 0])
	var wall := n.trace(n.postman.face(), n.postman.face() + Vector3(-60, 0, 0))
	n.foes.spawn("crumple", (wall.position as Vector3) + Vector3(-2.0, -2.0, 0), {})
	await frames(1)
	n.foes.list[0].middle = (wall.position as Vector3) + Vector3(-2.0, 0, 0)
	h = n.trace(n.postman.face(), n.postman.face() + Vector3(-60, 0, 0))
	check(not h.has("foe"), "nobody is hit through a wall")
	n.foes.clear()


func _hands() -> void:
	print("[the hands]")
	await p._step(["at", 14, 24, 0, 0, 20])
	n.arms.gun = "stapler"
	n.arms.left.stapler = 40
	n.arms.line = ""
	n.arms._cool = 0.0
	n.count.shots = 0
	n.keys.down("fire")
	await frames(60)
	n.keys.up("fire")
	check(absi(int(n.count.shots) - 22) <= 1, "two seconds on the trigger are 22 staples", str(n.count.shots))
	check(int(n.arms.left.stapler) == 40 - int(n.count.shots), "and each is missing from the strip", str(n.arms.left.stapler))
	await frames(6)
	n.keys.down("reload")
	await frames(1)
	check(n.arms.loading(), "R loads", n.arms.line)
	var was := int(n.arms.left.stapler)
	await frames(15)
	check(int(n.arms.left.stapler) == was, "nothing in it before the strip is in")
	var shots := int(n.count.shots)
	n.keys.down("fire")
	await frames(3)
	n.keys.up("fire")
	check(int(n.count.shots) == shots, "no shooting with an open stapler")
	await frames(20)
	check(int(n.arms.left.stapler) == 40, "then it is full", str(n.arms.left.stapler))
	n.arms.left.stapler = 0
	await frames(4)
	n.keys.down("fire")
	await frames(2)
	n.keys.up("fire")
	check(n.arms.line == "stapler_load", "an empty one loads itself when one pulls the trigger", n.arms.line)
	await frames(8)
	n.keys.down("stamp")
	await frames(2)
	check(n.arms.blow >= 0.0 and n.arms.line == "", "the stamp does not wait for that")
	await frames(20)
	n.arms.swap_to("popper")
	await frames(20)
	check(n.arms.gun == "popper", "change of weapon", n.arms.gun)
	n.arms.left.popper = 2
	shots = int(n.count.shots)
	for i in 2:
		n.keys.down("fire")
		await frames(9)
		n.keys.up("fire")
		await frames(1)
	check(int(n.arms.left.popper) == 0 or n.arms.loading(), "two shots and it is empty", str(n.arms.left.popper))
	n.arms.gun = "stapler"
	n.arms.line = ""


func _fall() -> void:
	print("[falling and getting up]")
	await p._step(["stage", "one", "dock"])
	n.postman.hit(500.0, n.postman.global_position + Vector3(3, 0, 0))
	check(not n.postman.alive, "that was too much")
	await frames(100)
	check(n.postman.alive and n.postman.health > 99.0, "up again after three seconds")
	check(n.postman.global_position.distance_to(n.place.at("respawn.dock")) < 1.0, "at the place where this part begins")
	check(n.story.beats[n.story.beat] == "dock", "and it begins again")


## Every part of a stage from its own beginning, one after the other, the way somebody plays who has had a bad evening.
func _through(stage: String, beats: Array, end: String) -> void:
	print("[stage %s]" % stage)
	await p._step(["stage", stage, beats[0]])
	p.skill = 0.7
	var total := 0.0
	for i in beats.size():
		var t0: float = p.t
		await p._step(["bot", 100, beats[i + 1] if i + 1 < beats.size() else "end"])
		var got: bool = (n.story.beats[n.story.beat] == beats[i + 1]) if i + 1 < beats.size() else p.over == end
		check(got, "%s can be done" % beats[i], "%.0f s" % (p.t - t0))
		total += p.t - t0
		if not got: return
	check(total > 60.0 and total < 420.0, "somebody who knows the way needs", "%d:%02d" % [int(total) / 60, int(total) % 60])
