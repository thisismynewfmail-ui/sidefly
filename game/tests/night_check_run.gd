extends RefCounted

const STEP := 0.9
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
				while true:                                 # every storey below each other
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
	for k in range(0, spots.size(), 2):
		var p := spots[k]
		for high: float in [0.45, 1.5, 2.6]:
			for i in 12:
				var dir := Vector3(sin(TAU * (i + 0.5 * (k % 2)) / 12.0), 0, cos(TAU * (i + 0.5 * (k % 2)) / 12.0))
				var from := p + Vector3(0, high, 0)
				var to := from + dir * 14.0
				var q := PhysicsRayQueryParameters3D.create(from, to, NightPlace.WORLD)
				var s := space.intersect_ray(q)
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
	print("%s: %d spots to stand on, %d with a floor" % [set_, spots.size(), floors])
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
