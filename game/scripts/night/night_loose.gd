class_name NightLoose
extends Node3D
## Whatever has come off and falls: hats, rivets, halves of scissors, walls of a box, empty strips of staples. Stiff things with corners
## that hit the floor, tumble and come to rest on one of their sides.

class Bit:
	var troupe: NightTroupe
	var id := ""
	var at := Vector3.ZERO
	var turn := Quaternion.IDENTITY
	var v := Vector3.ZERO
	var w := Vector3.ZERO                       ## how it spins, radians a second
	var half := Vector3.ONE * 0.2               ## half its size, along its own axes
	var mid := Vector3.ZERO                     ## its middle, seen from the origin of the piece
	var scale := 1.0
	var life := 8.0
	var age := 0.0
	var floor_ := 0.0
	var bounce := 0.34
	var tint := Color.WHITE
	var sound := ""
	var loud := 0.5
	var drag := 0.25
	var asleep := false
	var trail := 0                              ## leaves paper or smoke behind it


signal knocked(id: String, at: Vector3, vol: float)

const MOST := 46

var bits: Array[Bit] = []
var world: World3D
var fx: NightFx


func throw(troupe: NightTroupe, id: String, t: Transform3D, v: Vector3, w: Vector3, more := {}) -> Bit:
	var b := Bit.new()
	b.troupe = troupe
	b.id = id
	b.scale = t.basis.get_scale().x
	b.turn = t.basis.orthonormalized().get_rotation_quaternion()
	var m: Mesh = troupe.kit.meshes.get(id)
	if m:
		var box := m.get_aabb()
		b.half = (box.size * 0.5 * b.scale).max(Vector3.ONE * 0.012)
		b.mid = box.get_center() * b.scale
	b.at = t.origin + b.turn * b.mid
	b.v = v
	b.w = w
	b.life = more.get("life", 8.0)
	b.bounce = more.get("bounce", 0.34)
	b.sound = more.get("sound", "")
	b.loud = more.get("loud", 0.5)
	b.drag = more.get("drag", 0.25)
	b.tint = more.get("tint", Color.WHITE)
	b.trail = more.get("trail", 0)
	b.floor_ = _floor(b.at)
	bits.append(b)
	if bits.size() > MOST:
		bits.pop_front()
	return b


func _floor(p: Vector3) -> float:
	var h := world.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.6, 0), p - Vector3(0, 40, 0), NightPlace.WORLD | NightPlace.MOVING))
	return h.position.y if not h.is_empty() else p.y - 40.0


func clear() -> void:
	bits.clear()


func tick(dt: float) -> void:
	for i in range(bits.size() - 1, -1, -1):
		var b := bits[i]
		b.age += dt
		if b.age > b.life:
			bits.remove_at(i)
			continue
		if not b.asleep:
			_fall(b, dt)
		var size := b.scale * clampf((b.life - b.age) * 3.0, 0.0, 1.0)
		b.troupe.put(b.id, Transform3D(Basis(b.turn).scaled(Vector3.ONE * size), b.at - b.turn * b.mid * (size / b.scale)), 0.3, b.tint)


func _fall(b: Bit, dt: float) -> void:
	var n := clampi(ceili(dt / 0.007), 1, 7)
	var h := minf(dt, 0.05) / n
	var k2 := (b.half.length_squared()) * 0.45                      # how hard it is to turn
	var hit := 0.0
	for s in n:
		b.v.y -= 22.0 * h
		b.v *= 1.0 - b.drag * h
		var step := b.v * h
		if step.length() > 0.02 and b.v.y > -30.0:                      # walls
			var r := world.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(b.at, b.at + step.normalized() * (step.length() + b.half.x * 0.5), NightPlace.WORLD)) if s == 0 and (absf(b.v.x) + absf(b.v.z)) > 1.0 else {}
			if not r.is_empty() and r.normal.y < 0.6:
				b.v = b.v.bounce(r.normal) * 0.4
		b.at += b.v * h
		var l := b.w.length()
		if l > 0.001:
			b.turn = (Quaternion(b.w / l, l * h) * b.turn).normalized()
		for c in 8:
			var q := b.turn * Vector3(b.half.x if c & 1 else -b.half.x, b.half.y if c & 2 else -b.half.y, b.half.z if c & 4 else -b.half.z)
			var deep := b.floor_ - b.at.y - q.y
			if deep <= 0.0:
				continue
			var vel := b.v + b.w.cross(q)
			if vel.y < 0.0:
				hit = maxf(hit, -vel.y)
				var rn := q.cross(Vector3.UP)
				var j := -(1.0 + (b.bounce if vel.y < -1.2 else 0.0)) * vel.y / (1.0 + rn.length_squared() / k2) * 0.6
				b.v.y += j
				b.w += rn * j / k2
				var slip := Vector3(vel.x, 0, vel.z)
				var f := (-slip * 0.5).limit_length(0.55 * j)
				b.v += f * 0.5
				b.w += q.cross(f) / k2 * 0.5
			b.at.y += deep * 0.35
	b.w *= 1.0 - minf(0.6 * dt, 0.5)
	if hit > 1.4 and b.sound != "":
		knocked.emit(b.sound, b.at, clampf(hit / 7.0, 0.1, 1.0) * b.loud)
	if hit > 0.0 and b.v.length() < 0.35 and b.w.length() < 0.9:
		b.v *= 0.5
		b.w *= 0.4
		if b.v.length() < 0.10 and b.w.length() < 0.25 and b.age > 0.6:
			b.asleep = true
	if b.trail > 0 and fx and randf() < dt * 40.0:
		if b.trail == 1:
			fx.put(NightFx.PUFF, b.at, b.v * 0.1, 0.16, 0.7, Color("d8d2d8"), 0.0, -1.0, 2.0)
		else:
			fx.put(NightFx.SCRAP, b.at, b.v * 0.2, 0.05, 2.5, NightFx.PARTY[randi() % 7], 0.0, 6.0, 2.6, randf_range(-9, 9), b.floor_)
