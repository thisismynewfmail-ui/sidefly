class_name NightMarks
extends Node3D
## What stays: staples in the walls, prints of the big stamp, soft shadows under everybody who moves.

const STAPLES := 240
const PRINTS := 22

var staples: MultiMeshInstance3D
var shades: MultiMeshInstance3D
var night: Night
var _s := 0
var _prints: Array[Array] = []
var _p := 0
var _n := 0


func setup(owner_: Night) -> void:
	night = owner_
	var set_ := NightSet.get_set("night_arms")
	staples = MultiMeshInstance3D.new()
	staples.multimesh = MultiMesh.new()
	staples.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	staples.multimesh.use_colors = true
	staples.multimesh.use_custom_data = true
	staples.multimesh.mesh = set_.meshes.get("staple")
	staples.multimesh.instance_count = STAPLES
	staples.multimesh.visible_instance_count = 0
	staples.multimesh.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
	if not set_.mats.is_empty():
		staples.material_override = set_.mats[0]
	staples.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(staples)
	shades = MultiMeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	q.orientation = PlaneMesh.FACE_Y
	shades.multimesh = MultiMesh.new()
	shades.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	shades.multimesh.use_colors = true
	shades.multimesh.mesh = q
	shades.multimesh.instance_count = 64
	shades.multimesh.visible_instance_count = 0
	shades.multimesh.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/night/shade.gdshader")
	m.render_priority = 5
	shades.material_override = m
	shades.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shades)


func clear() -> void:
	_s = 0
	staples.multimesh.visible_instance_count = 0
	_prints.clear()
	_p = 0


## A staple in a wall, legs first, crown to you.
func staple(at: Vector3, n: Vector3, dir: Vector3) -> void:
	var d := (dir - n * 0.6).normalized()
	var b := Basis.looking_at(d, Vector3.UP.rotated(d, randf_range(-1.3, 1.3)) if absf(d.y) < 0.95 else Vector3.RIGHT)
	var i := _s % STAPLES
	_s += 1
	staples.multimesh.set_instance_transform(i, Transform3D(b, at - d * 0.030))
	staples.multimesh.set_instance_color(i, Color.WHITE)
	staples.multimesh.set_instance_custom_data(i, Color(randf(), 0, 0, 0))
	staples.multimesh.visible_instance_count = mini(_s, STAPLES)


## A print on something that stays where it is.
func print_on(at: Vector3, n: Vector3, up: Vector3, what := "rts", size := 1.0, door: Node3D = null) -> void:
	up = (up - n * up.dot(n)).normalized() if absf(up.normalized().dot(n)) < 0.97 else Vector3.RIGHT
	var t := Transform3D(Basis.looking_at(-n, up) * Basis(Vector3.BACK, randf_range(-0.12, 0.12)), at + n * 0.02)
	var q := [t if door == null else door.global_transform.affine_inverse() * t, what, size, door, door.global_position if door else Vector3.ZERO]
	if _prints.size() < PRINTS:
		_prints.append(q)
	else:
		_prints[_p % PRINTS] = q
	_p += 1


## The same for this picture only, on something that moves.
func lay(t: Transform3D, what := "rts", size := 1.0) -> void:
	night.bits.put("mk_" + what, t.scaled_local(Vector3.ONE * size))


func begin() -> void:
	_n = 0


## A soft shadow on the floor below this place.
func shade(p: Vector3, wide: float, dark := 0.6, long := 0.0, yaw := 0.0) -> void:
	if _n >= 64:
		return
	var h := night.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.2, 0), p - Vector3(0, 9.0, 0), NightPlace.WORLD | NightPlace.MOVING))
	if h.is_empty():
		return
	var n: Vector3 = h.normal
	if n.y < 0.5:
		return
	var up: float = p.y - h.position.y
	var k := clampf(1.0 - up / 7.0, 0.0, 1.0)
	var b := Basis(Quaternion(Vector3.UP, n)) * Basis(Vector3.UP, yaw)
	var s := wide * (1.0 + up * 0.10)
	shades.multimesh.set_instance_transform(_n, Transform3D(b.scaled(Vector3(s, 1.0, s + long)), h.position + n * 0.035))
	shades.multimesh.set_instance_color(_n, Color(0, 0, 0, dark * k * k))
	_n += 1


func flush() -> void:
	shades.multimesh.visible_instance_count = _n
	for q in _prints:
		if q[3] == null:
			lay(q[0], q[1], q[2])
		elif is_instance_valid(q[3]) and (q[3] as Node3D).global_position.distance_to(q[4]) < 2.5:        # goes up with the gate until it is rolled up with it
			lay((q[3] as Node3D).global_transform * (q[0] as Transform3D), q[1], q[2])
