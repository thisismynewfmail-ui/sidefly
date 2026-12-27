class_name NightShots
extends Node3D
## What they throw at you: rubber balls that bounce, price tags that follow you a little. All of it can be shot out of the air.

class Shot:
	var id := ""
	var at := Vector3.ZERO
	var v := Vector3.ZERO
	var r := 0.3
	var harm := 10.0
	var fall := 0.0
	var bounces := 0
	var life := 4.0
	var age := 0.0
	var follow := 0.0                           ## how eagerly it turns towards you
	var turn := Quaternion.IDENTITY
	var w := Vector3.ZERO
	var along := false                          ## it flies point first
	var scale := 1.0
	var trail := Color.TRANSPARENT
	var sound := ""


var night: Night
var shots: Array[Shot] = []


func throw(id: String, at: Vector3, v: Vector3, more := {}) -> Shot:
	var s := Shot.new()
	s.id = id
	s.at = at
	s.v = v
	for k: String in more:
		s.set(k, more[k])
	shots.append(s)
	return s


func clear() -> void:
	shots.clear()


func tick(dt: float) -> void:
	var you := night.postman
	for i in range(shots.size() - 1, -1, -1):
		var s := shots[i]
		s.age += dt
		if s.age > s.life:
			_burst(s, Vector3.UP, false)
			shots.remove_at(i)
			continue
		s.v.y -= s.fall * dt
		if s.follow > 0.0 and you.alive:
			var want := (you.face() - Vector3(0, 0.5, 0) - s.at).normalized()
			s.v = s.v.normalized().slerp(want, minf(s.follow * dt, 1.0)) * s.v.length() if s.v.normalized().dot(want) > 0.2 else s.v
		var to := s.at + s.v * dt
		# you: a post from the feet to the eyes
		var p := you.global_position
		var c := Geometry3D.get_closest_points_between_segments(s.at, to, p + Vector3(0, 0.4, 0), p + Vector3(0, you._eye, 0))
		if you.alive and c[0].distance_to(c[1]) < s.r + Postman.WIDE * 0.72:
			you.hit(s.harm, s.at - s.v)
			_burst(s, -s.v.normalized(), true)
			shots.remove_at(i)
			continue
		var h := night.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(s.at, to + s.v.normalized() * s.r, NightPlace.WORLD | NightPlace.MOVING))
		if not h.is_empty():
			if s.bounces > 0:
				s.bounces -= 1
				s.v = s.v.bounce(h.normal) * 0.80
				s.at = h.position + h.normal * (s.r + 0.02)
				s.w = Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
				night.sound.at("n_jk_ball", s.at, 0.7, randf_range(0.9, 1.15))
				night.fx.dust(h.position, h.normal, 2, 0.35)
			else:
				_burst(s, h.normal, false)
				shots.remove_at(i)
			continue
		s.at = to
		var l := s.w.length()
		if s.along:
			s.turn = Basis.looking_at(-s.v.normalized(), Vector3.UP if absf(s.v.normalized().y) < 0.98 else Vector3.RIGHT).get_rotation_quaternion() * Quaternion(Vector3.BACK, s.age * 9.0)
		elif l > 0.01:
			s.turn = (Quaternion(s.w / l, l * dt) * s.turn).normalized()
		if s.trail.a > 0.0:
			night.fx.put(NightFx.PUFF, s.at, Vector3.ZERO, s.r * 0.7, 0.35, s.trail, 0.4, 0.0, 1.0)
		night.cast.put(s.id, Transform3D(Basis(s.turn).scaled(Vector3.ONE * s.scale), s.at), 0.2)


func _burst(s: Shot, n: Vector3, soft: bool) -> void:
	if s.id == "in_tag":
		night.fx.scraps(s.at, n, 8, [Color("fbfaf5"), Color("e8392e")], 0.08, 5.0)
	else:
		night.fx.scraps(s.at, n, 9, [Color("e8392e"), Color("1f5fbf"), Color("f6b71e")], 0.06, 7.0)
	night.sound.at("n_hit_card_a" if not soft else "n_jk_ball", s.at, 0.5, 1.2)


## A staple in flight meets one of these: -> {position, shot} or nothing. A little generous: they are small and quick.
func touch(from: Vector3, to: Vector3) -> Dictionary:
	var best := {}
	for s in shots:
		var c := Geometry3D.get_closest_point_to_segment(s.at, from, to)
		if c.distance_to(s.at) < s.r + 0.16:
			var at := c - (to - from).normalized() * s.r * 0.5
			if best.is_empty() or from.distance_to(at) < from.distance_to(best.position):
				best = {"position": at, "normal": (from - to).normalized(), "shot": s}
	return best


func pop(s: Shot) -> void:
	_burst(s, Vector3.UP, false)
	shots.erase(s)


## A burst of confetti blows them back.
func blow(from: Vector3, dir: Vector3, reach: float) -> void:
	for s in shots:
		var d := s.at - from
		if d.length() < reach and d.normalized().dot(dir) > 0.7:
			s.v = dir * 22.0
			s.follow = 0.0
