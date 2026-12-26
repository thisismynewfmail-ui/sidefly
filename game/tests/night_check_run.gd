extends RefCounted

const STEP := 1.15
const LONG := 50000                                   ## milliseconds: enough for a good look round
var found := {}                                       ## what -> [[place, how much]]


func go(tree: SceneTree) -> void:
	var set_: String = OS.get_cmdline_user_args()[0]
	var stage := "one" if set_ in ["night_a", "night_b"] else "two"
	var mine: Array = {"night_a": ["dock", "alley", "street"], "night_b": ["house", "roof", "plaza"], "night_c": ["chute", "hall"], "night_d": ["archive", "post"]}[set_]
	var place := NightPlace.new()
	tree.root.add_child(place)
	place.open(stage)
	await tree.physics_frame
	await tree.physics_frame
	var space := place.get_world_3d().direct_space_state
	var t1 := Time.get_ticks_msec()
	var spots: Array[Vector3] = []
	for id: String in mine:
		var a: AABB = place.areas[id]
		if id == "chute":
			continue
		var x := a.position.x + 0.5
		while x < a.end.x:
			var z := a.position.z + 0.5
			while z < a.end.z:
				var top := a.end.y + 0.5
				while top > a.position.y - 0.4:              # every storey below each other
					var q := PhysicsRayQueryParameters3D.create(Vector3(x, top, z), Vector3(x, a.position.y - 0.8, z), NightPlace.WORLD)
					var h := space.intersect_ray(q)
					if h.is_empty():
						break
					var p: Vector3 = h.position
					if h.normal.y > 0.6 and p.y < a.end.y:
						var up := PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.05, 0), p + Vector3(0, 2.9, 0), NightPlace.WORLD)
						var body := PhysicsShapeQueryParameters3D.new()
						var c := SphereShape3D.new()
						c.radius = 0.5
						body.shape = c
						body.transform.origin = p + Vector3(0, 1.2, 0)
						body.collision_mask = NightPlace.WORLD
						if space.intersect_ray(up).is_empty() and space.intersect_shape(body, 1).is_empty():
							spots.append(p)
					top = p.y - 0.4
				z += STEP
			x += STEP
	print("spots found in %.1f s" % ((Time.get_ticks_msec() - t1) / 1000.0))
	var floors := 0
	for p in spots:
		var h := _art(place, p + Vector3(0, 1.0, 0), p - Vector3(0, 1.2, 0))
		if h.is_empty():
			_note("NO FLOOR to be seen", p, 1.0)
		else:
			floors += 1
			var d: float = h.position.y - p.y
			if absf(d) > 0.10:
				_note("floor too high" if d > 0.0 else "floor too low", p, d)
		var hang := _art(place, p + Vector3(0, 1.4, 0), p + Vector3(0, 3.3, 0))
		if not hang.is_empty():
			_note("something hangs in the way", hang.position, hang.position.y - p.y)
	var order := range(spots.size())
	seed(4)
	order.shuffle()
	var t0 := Time.get_ticks_msec()
	var walls := 0
	for k: int in order:
		if Time.get_ticks_msec() - t0 > LONG:
			break
		walls += 1
		var p := spots[k]
		for high: float in [0.5, 1.55, 2.45]:
			for i in 6:
				var turn := TAU * (i + randf()) / 6.0
				var dir := Vector3(sin(turn), 0, cos(turn))
				var from := p + Vector3(0, high, 0)
				var to := from + dir * 14.0
				var q := PhysicsRayQueryParameters3D.create(from, to, NightPlace.WORLD)
				var s := space.intersect_ray(q)
				if not s.is_empty():                                   # only what this module has to dress
					var body: CollisionObject3D = s.collider
					var shape: Node = body.shape_owner_get_owner(body.shape_find_owner(s.shape))
					if shape.get_meta("kind", "") == "film" or not String(shape.name).get_slice("_", 0) in mine:
						continue
				var a := _art(place, from, to)
				var ds := 14.0 if s.is_empty() else from.distance_to(s.position)
				var da := 14.0 if a.is_empty() else from.distance_to(a.position)
				if da < ds - 0.22:
					_note("one can walk into this", a.position, ds - da)
				elif ds < da - 0.35 and ds < 13.0:
					if a.is_empty() and s.normal.y < 0.5:
						_note("HOLE: an invisible wall", s.position, da - ds)
					elif s.normal.y < 0.5:
						_note("the wall one bumps into stands before the one one sees", s.position, da - ds)
	print("%s: %d spots to stand on, %d with a floor, walls felt from %d of them in %.0f s" % [set_, spots.size(), floors, walls, (Time.get_ticks_msec() - t0) / 1000.0])
	for what: String in found:
		var list: Array = found[what]
		print("  %-55s %5d times in %d places" % [what, list.reduce(func(n: int, q: Array) -> int: return n + int(q[2]), 0), list.size()])
		list.sort_custom(func(a: Array, b: Array) -> bool: return a[2] > b[2])
		for q: Array in list.slice(0, 14):
			var p: Vector3 = q[0]
			print("        at x %6.1f  y %6.1f  z %5.1f   by %5.2f m   %3d times" % [p.x, -p.z, p.y, q[1], q[2]])
	print("CHECK DONE")
	tree.quit()


func _art(place: NightPlace, from: Vector3, to: Vector3) -> Dictionary:
	return place.shoot(from, to)


## Neighbours count as one place.
func _note(what: String, p: Vector3, d: float) -> void:
	if not found.has(what):
		found[what] = []
	for q: Array in found[what]:
		if (q[0] as Vector3).distance_to(p) < 2.6:
			q[2] += 1
			if absf(d) > absf(q[1]):
				q[1] = d
			return
	(found[what] as Array).append([p, d, 1])
