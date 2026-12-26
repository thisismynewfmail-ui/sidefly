class_name NightWays
extends RefCounted
## Who may walk where. A net over every spot one can stand on, worked out from the plan when a stage opens, and the shortest way
## through it. Those who hunt you ask it now and then; most of the time they simply see you.

const STEP := 1.25

var star := AStar3D.new()                       ## while it is being woven
var lands: Array[AStar3D] = []                   ## one net for every piece of ground that hangs together
var _space: PhysicsDirectSpaceState3D
var _cells := {}


func _init(place: NightPlace) -> void:
	_space = place.get_world_3d().direct_space_state
	var ball := SphereShape3D.new()
	ball.radius = 0.62
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.collision_mask = NightPlace.WORLD
	var n := 0
	for id: String in place.areas:
		if id == "chute":
			continue
		var a: AABB = place.areas[id]
		var x := snappedf(a.position.x, STEP)
		while x < a.end.x:
			var z := snappedf(a.position.z, STEP)
			while z < a.end.z:
				var top := a.end.y + 0.5
				while top > a.position.y - 0.4:
					var h := _space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, top, z), Vector3(x, a.position.y - 0.8, z), NightPlace.WORLD))
					if h.is_empty():
						break
					var p: Vector3 = h.position
					top = p.y - 0.4
					if h.normal.y < 0.7:
						continue
					q.transform.origin = p + Vector3(0, 0.95, 0)
					if not _space.intersect_shape(q, 1).is_empty():
						continue
					var key := Vector3i(roundi(x / STEP), roundi(p.y * 2.0), roundi(z / STEP))
					if _cells.has(key):
						continue
					q.transform.origin = p + Vector3(0, 1.3, 0)
					ball.radius = 1.15
					var tight := not _space.intersect_shape(q, 1).is_empty()
					ball.radius = 0.62
					star.add_point(n, p, maxf(2.4 if tight else 1.0, _brink(p, h.normal)))
					_cells[key] = n
					n += 1
				z += STEP
			x += STEP
	for key: Vector3i in _cells:
		var i: int = _cells[key]
		var p := star.get_point_position(i)
		for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, -1)]:
			for up in range(-3, 4):
				var k := key + Vector3i(d.x, up, d.y)
				if _cells.has(k):
					var j: int = _cells[k]
					var o := star.get_point_position(j)
					if absf(o.y - p.y) < 1.6 and _space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 1.0, 0), o + Vector3(0, 1.0, 0), NightPlace.WORLD)).is_empty():
						if absf(o.y - p.y) > 0.42:                  # more than a kerb: only if it goes up evenly
							var mid := p.lerp(o, 0.5)
							var h := _space.intersect_ray(PhysicsRayQueryParameters3D.create(mid + Vector3(0, 1.0, 0), mid - Vector3(0, 1.5, 0), NightPlace.WORLD))
							if h.is_empty() or absf(h.position.y - mid.y) > 0.30:
								continue
						star.connect_points(i, j)


	_part_up()


## Close to where it goes down one walks only if there is no other way; and nobody climbs a ramp over its side.
func _brink(p: Vector3, up: Vector3) -> float:
	var out := 1.0
	for d: Vector3 in [Vector3(0.6, 0, 0), Vector3(-0.6, 0, 0), Vector3(0, 0, 0.6), Vector3(0, 0, -0.6)]:
		var should := p.y - (up.x * d.x + up.z * d.z) / up.y              # so high would the floor be there if it went on evenly
		var h := _space.intersect_ray(PhysicsRayQueryParameters3D.create(p + d + Vector3(0, 0.9, 0), p + d - Vector3(0, 1.4, 0), NightPlace.WORLD))
		var fall: float = should - h.position.y if not h.is_empty() else 9.0
		if up.y < 0.985 and absf(fall) > 0.2:
			out = 9.0
		elif fall > 0.55:
			out = maxf(out, 3.0)
	return out


## Table tops and other islands are left out: nobody gets there on foot, and whoever wants to would run to and fro before them.
func _part_up() -> void:
	var seen := {}
	for i in star.get_point_ids():
		if seen.has(i):
			continue
		var isle: Array[int] = [i]
		seen[i] = true
		var k := 0
		while k < isle.size():
			for j in star.get_point_connections(isle[k]):
				if not seen.has(j):
					seen[j] = true
					isle.append(j)
			k += 1
		if isle.size() < 40:
			continue
		var s := AStar3D.new()
		s.reserve_space(isle.size())
		for q in isle:
			s.add_point(q, star.get_point_position(q), star.get_point_weight_scale(q))
		for q in isle:
			for j in star.get_point_connections(q):
				if j > q:
					s.connect_points(q, j)
		lands.append(s)
	star.clear()
	_cells.clear()


func size() -> int:
	var n := 0
	for s in lands:
		n += s.get_point_count()
	return n


## The net on which one stands here.
func _land(at: Vector3) -> AStar3D:
	var best: AStar3D = null
	var least := INF
	for s in lands:
		var d := s.get_point_position(s.get_closest_point(at)).distance_squared_to(at)
		if d < least:
			least = d
			best = s
	return best


## Corners on the way from here to there, without the start. Where one cannot walk to, it ends as near as one can get.
func way(from: Vector3, to: Vector3) -> PackedVector3Array:
	var s := _land(from)
	if s == null:
		return PackedVector3Array([to])
	var p := s.get_point_path(s.get_closest_point(from), s.get_closest_point(to))
	if p.size() > 1:
		p.remove_at(0)
	return p


## The same way without the corners one has passed. A corner is only cut on level ground where nothing stands in it, not even a kerb.
func follow(here: Vector3, way_: PackedVector3Array) -> PackedVector3Array:
	while way_.size() > 1:
		var d := Vector2(way_[0].x - here.x, way_[0].z - here.z).length()
		if d < 0.5 or d < 1.35 and absf(way_[1].y - here.y) < 0.3 and open_line(here + Vector3(0, 0.45, 0), way_[1] + Vector3(0, 0.45, 0), NightPlace.WORLD):
			way_.remove_at(0)
		else:
			break
	return way_


## Somewhere to stand near this spot, so far away from it.
func spot_near(at: Vector3, near: float, far: float, see_from := Vector3.INF) -> Vector3:
	var best := at
	var s := _land(at)
	if s == null:
		return at
	for i in 14:
		var a := randf() * TAU
		var p := s.get_point_position(s.get_closest_point(at + Vector3(sin(a), 0, cos(a)) * randf_range(near, far)))
		if absf(p.y - at.y) > 2.0:
			continue
		best = p
		if see_from == Vector3.INF or open_line(p + Vector3(0, 1.8, 0), see_from):
			return p
	return best


func open_line(a: Vector3, b: Vector3, mask := NightPlace.WORLD | NightPlace.MOVING) -> bool:
	return _space.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, mask)).is_empty()


## Is there anything to stand on below this place?
func ground_below(p: Vector3, up := 1.0, down := 2.5) -> bool:
	return not _space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, up, 0), p - Vector3(0, down, 0), NightPlace.WORLD | NightPlace.MOVING)).is_empty()


## Can one walk from here to there at all?
func linked(a: Vector3, b: Vector3) -> bool:
	return _land(a) == _land(b)


func floor_at(p: Vector3, up := 1.5, down := 12.0) -> Vector3:
	var h := _space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, up, 0), p - Vector3(0, down, 0), NightPlace.WORLD | NightPlace.MOVING))
	return h.position if not h.is_empty() else p
