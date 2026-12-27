class_name NightFoe
extends CharacterBody3D
## What all who are out there tonight have in common: they stand somewhere, they are made of parts, every part can be hit exactly where
## one sees it, and staples stay stuck in them.

var night: Night
var kind := ""
var hp := 30.0
var most := 30.0
var dead := false
var gone := false                                ## nothing left of it, it may be forgotten
var state := ""
var t := 0.0                                      ## seconds in this state
var age := 0.0
var flash := 0.0
var parts: Array[Array] = []                      ## [piece, transform, tint, flash, lids, dark]: as it was drawn last
var middle := Vector3.ZERO
var reach := 2.0                                  ## nothing of it is farther from the middle than this
var stuck: Array[Array] = []                      ## staples in it: [part, transform on that part]
var worth := 1.0                                  ## how much of the fight it is
var seed_ := 0.0
var way := PackedVector3Array()
var _way_t := 0.0
var away := 0.0                                   ## seconds far from you, or where one cannot get to you
var _lost := 0.0                                  ## seconds on some ledge or in some yard from which there is no way to you
var _talk_t := 0.0


func setup(owner_: Night, at: Vector3, _more := {}) -> void:
	night = owner_
	seed_ = randf()
	collision_layer = 0                                       # they are hit by their parts, not by this
	collision_mask = NightPlace.WORLD | NightPlace.MOVING
	floor_snap_length = 0.4
	floor_max_angle = deg_to_rad(50)
	global_position = at
	middle = at


func go(to: String) -> void:
	state = to
	t = 0.0


## Where it can be hurt best: whoever aims, aims there.
func soft() -> Vector3:
	return middle


func you() -> Vector3:
	return night.postman.global_position


func your_face() -> Vector3:
	return night.postman.face()


func flat_to_you() -> Vector3:
	var d := you() - global_position
	d.y = 0.0
	return d


func sees_you(from := Vector3(0, 1.6, 0)) -> bool:
	return night.ways.open_line(global_position + from, your_face() - Vector3(0, 0.3, 0))


## Fallen off the roof, and no way back up. Nobody has to go looking for such a one.
func lost(dt: float, high := 3.5) -> bool:
	if absf(you().y - global_position.y) > high and is_on_floor() and not night.ways.linked(global_position, you()):
		_lost += dt
	else:
		_lost = 0.0
	return _lost > 2.5


## Which way to go to get to a place: straight if one can see it, else along the net.
func heading(to: Vector3, dt: float, high := 0.9) -> Vector3:
	_way_t -= dt
	var here := global_position
	if _way_t <= 0.0:
		_way_t = randf_range(0.35, 0.6)
		if absf(to.y - here.y) < 1.2 and night.ways.open_line(here + Vector3(0, high, 0), to + Vector3(0, high, 0)):
			way = PackedVector3Array([to])
		else:
			way = night.ways.way(here, to)
	way = night.ways.follow(here, way)
	if way.is_empty():
		return Vector3.ZERO
	var d := way[0] - here
	d.y = 0.0
	return d.normalized() if d.length() > 0.2 else Vector3.ZERO


func tick(dt: float) -> void:
	t += dt
	age += dt
	flash = maxf(flash - dt * 7.0, 0.0)
	parts.clear()
	think(dt)


func think(_dt: float) -> void:
	pass


## Nobody has to be looked for at the end of a fight: whoever has got lost turns up again near you, here.
func turn_up(at: Vector3) -> void:
	global_position = at + Vector3(0, 0.6, 0)
	velocity = Vector3.ZERO
	way.clear()


func part(id: String, at: Transform3D, tint := Color.WHITE, lids := 0.0, dark := 0.0) -> int:
	parts.append([id, at, tint, flash, lids, dark])
	return parts.size() - 1


func draw(troupe: NightTroupe) -> void:
	for p in parts:
		troupe.put(p[0], p[1], seed_, p[2], p[3], p[4], p[5])
	for s in stuck:
		if s[0] < parts.size():
			night.staple(parts[s[0]][1] * (s[1] as Transform3D))


# --- being hit ------------------------------------------------------------------------------------------------------------------------------

## Exactly what one sees: every part's own triangles, where they were in the picture. -> {position, normal, part, paint} or nothing.
func touch(from: Vector3, to: Vector3) -> Dictionary:
	if gone or Geometry3D.get_closest_point_to_segment(middle, from, to).distance_squared_to(middle) > reach * reach:
		return {}
	var best := {}
	for i in parts.size():
		var h := night.cast.hit(parts[i][0], parts[i][1], from, to)
		if not h.is_empty():
			to = h.position
			h["part"] = i
			best = h
	return best


## How close a staple went past something soft: for a little kindness at the edges. Infinity if it does not count.
func missed_by(from: Vector3, to: Vector3) -> float:
	if dead or gone:
		return INF
	return Geometry3D.get_closest_point_to_segment(middle, from, to).distance_to(middle) - reach * 0.55


## much: how hard. how: "staple", "pop", "stamp", "press" or "lorry". Returns "" (nothing), "hit", "crit", "block" or "down".
func hurt(much: float, how: String, at: Vector3, dir: Vector3, h := {}) -> String:
	if dead:
		return ""
	var k := weak(h, how) if not h.has("done") else 1.0       # already worked out, grain by grain
	hp -= much * k
	flash = maxf(flash, 1.0 if k >= 1.0 else 0.45)
	felt(much * k, how, at, dir, h)
	if hp <= 0.0:
		dead = true
		night.foes.fell(self, how, at, dir)
		fall(how, at, dir)
		return "down"
	return "crit" if k > 1.6 else ("block" if k < 0.45 else "hit")


## How much this part minds: 1 is normal, 0.1 steel, 3 the rivet.
func weak(_h: Dictionary, _how: String) -> float:
	return 1.0


func felt(_much: float, _how: String, _at: Vector3, _dir: Vector3, _h: Dictionary) -> void:
	pass


func fall(_how: String, _at: Vector3, _dir: Vector3) -> void:
	gone = true


## The staple stays where it went in.
func pin(h: Dictionary, dir: Vector3) -> void:
	if not h.has("part") or stuck.size() > 13:
		return
	var p: Transform3D = parts[h.part][1]
	var n: Vector3 = h.normal
	var d := (dir - n * 0.4).normalized()
	var b := Basis.looking_at(d, Vector3.UP.rotated(d, randf_range(-1.2, 1.2)) if absf(d.y) < 0.95 else Vector3.RIGHT)
	stuck.append([h.part, p.affine_inverse() * Transform3D(b, h.position - d * 0.03)])


func say(id: String, vol := 1.0, pitch := 1.0) -> void:
	night.sound.at(id, middle, vol, pitch)


## Somebody mumbles now and then.
func mutter(id: String, dt: float, gap := 4.0) -> void:
	_talk_t -= dt
	if _talk_t < 0.0:
		_talk_t = gap * randf_range(0.7, 1.5)
		say(id, 0.6, randf_range(0.9, 1.15))
