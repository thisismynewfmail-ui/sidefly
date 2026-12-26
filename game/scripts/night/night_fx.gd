class_name NightFx
extends MultiMeshInstance3D
## Scraps, confetti, dust and sparks of the night shift. Thrown once, flown by the shader (shaders/night/fx.gdshader).

enum {SCRAP, PUFF, STREAK, STAR, RING, SPARK, DROP, CURL}

const N := 1500
const PARTY := [Color("e8392e"), Color("1f5fbf"), Color("f6b71e"), Color("1fc7a6"), Color("fbfaf5"), Color("ff5ca8"), Color("8b4fe0")]

var calm := false
var world: World3D
var _i := 0
var _rng := RandomNumberGenerator.new()
var _floor_at := Vector3(1e9, 0, 0)
var _floor := 0.0


func _init() -> void:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = q
	multimesh.instance_count = N
	multimesh.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
	clear()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/night/fx.gdshader")
	m.render_priority = 60
	NightSet.adopt(m)
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Nothing in the air any more.
func clear() -> void:
	for i in N:
		multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.ZERO, Vector3(0, 0, -1e6), Vector3.ZERO), Vector3.ZERO))
		multimesh.set_instance_color(i, Color.WHITE)
		multimesh.set_instance_custom_data(i, Color.BLACK)


func r(a: float, b: float) -> float:
	return _rng.randf_range(a, b)


func many(n: int) -> int:
	return maxi(1, n / 3) if calm else n


func ball() -> Vector3:
	return Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()).normalized()


## Any direction at all.
static func new_dir() -> Vector3:
	return Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)).normalized()


static func ink(c: Color) -> Color:
	var l := c.srgb_to_linear()
	return Color(sqrt(l.r), sqrt(l.g), sqrt(l.b))


func put(shape: int, at: Vector3, vel: Vector3, size: float, life: float, col: Color, glow := 0.0, gravity := 0.0, drag := 0.5, spin := 0.0, floor_ := -1e3, stretch := 0, extra := 0.0, late := 0.0) -> void:
	multimesh.set_instance_transform(_i, Transform3D(Basis(vel, Vector3(size, life, Stage.now + late), Vector3(gravity, drag, spin)), at))
	var c := ink(col)
	c.a = glow
	multimesh.set_instance_color(_i, c)
	multimesh.set_instance_custom_data(_i, Color(shape + 32 * stretch, _rng.randf(), floor_, extra))
	_i = (_i + 1) % N


## Where scraps from here come to lie.
func ground(at: Vector3) -> float:
	if at.distance_squared_to(_floor_at) > 1.0 and world:
		_floor_at = at
		var h := world.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.3, 0), at - Vector3(0, 30, 0), NightPlace.WORLD | NightPlace.MOVING))
		_floor = h.position.y if not h.is_empty() else at.y - 30.0
	return _floor


# --- recipes ----------------------------------------------------------------------------------------------------------------------------

func confetti(at: Vector3, dir: Vector3, n := 40, power := 12.0, wide := 0.5, cols: Array = PARTY) -> void:
	var f := ground(at + dir)
	for i in many(n):
		var v := (dir + ball() * wide).normalized() * r(power * 0.25, power)
		if i % 9 == 8:
			put(CURL, at + ball() * 0.1, v * 0.8, r(0.10, 0.17), r(3.0, 5.0), cols[i % cols.size()], 0.0, 6.5, 2.2, r(-5, 5), f)
		else:
			put(SCRAP, at + ball() * 0.1, v, r(0.045, 0.10), r(3.5, 7.0), cols[i % cols.size()], 0.0, 6.0, r(2.0, 3.4), r(-11, 11), f)


## Bits of paper, in the colours of whatever was torn.
func scraps(at: Vector3, dir: Vector3, n: int, cols: Array, size := 0.09, power := 6.0) -> void:
	var f := ground(at)
	for i in many(n):
		put(SCRAP, at + ball() * 0.08, (dir + ball() * 0.8).normalized() * r(power * 0.2, power), r(size * 0.5, size * 1.5), r(1.6, 4.0), cols[i % cols.size()], 0.0, 9.0, 1.6, r(-12, 12), f)


func dust(at: Vector3, dir: Vector3, n := 5, size := 0.5, col := Color("d6bb94"), power := 2.0) -> void:
	var f := ground(at)
	for i in many(n):
		put(PUFF, at + ball() * size * 0.2, (dir + ball() * 0.7) * r(power * 0.3, power), r(0.5, 1.1) * size, r(0.45, 1.0), col, 0.0, -0.8, 2.8, r(-1, 1), f)


func sparks(at: Vector3, dir: Vector3, n := 8, col := Color("ffd68a"), power := 11.0) -> void:
	for i in many(n):
		put(STREAK, at, (dir + ball() * 0.8).normalized() * r(power * 0.3, power), r(0.030, 0.055), r(0.12, 0.38), col, 1.0, 12.0, 1.4, 0.0, -1e3, 9)


func streak(from: Vector3, to: Vector3, col := Color("fff2d8"), speed := 210.0, size := 0.035) -> void:
	var d := from.distance_to(to)
	if d > 1.5:
		put(STREAK, from, (to - from) / d * speed, size, d / speed, col, 0.9, 0.0, 0.001, 0.0, -1e3, 4)


func flash(at: Vector3, size: float, col := Color("ffe0a0"), life := 0.06) -> void:
	put(STAR, at, Vector3.ZERO, size, life, col, 1.0, 0.0, 0.5, r(-3, 3))
	put(SPARK, at, Vector3.ZERO, size * 1.3, life * 1.3, col, 1.0)


func ring(at: Vector3, n: Vector3, size: float, col: Color, life := 0.35) -> void:
	put(RING, at + n * 0.03, Vector3.ZERO, size, life, col, 0.9, 0.0, 0.5, 0.0, n.y, 0, fposmod(atan2(n.x, n.z) / TAU, 1.0))


func stars(at: Vector3, n: int, col: Color, power := 5.0, size := 0.16) -> void:
	for i in many(n):
		put(STAR, at, ball() * r(power * 0.4, power), r(size * 0.5, size), r(0.3, 0.7), col, 1.0, 3.0, 2.4, r(-6, 6))


## A staple goes into something: what comes flying out depends on what it is.
func impact(at: Vector3, n: Vector3, kind: int, col: Color) -> void:
	match kind:
		7, 8:                                                      # tin, foil
			sparks(at, n, 7)
			put(SPARK, at + n * 0.03, Vector3.ZERO, 0.22, 0.08, Color("ffe9b8"), 1.0)
		16, 18, 19, 20, 21, 22, 24:                                # tubes, glass, screens
			sparks(at, n, 12, col.lerp(Color.WHITE, 0.5), 9.0)
			scraps(at, n, 5, [Color("e9fbff"), col], 0.05, 5.0)
			put(SPARK, at + n * 0.05, Vector3.ZERO, 0.6, 0.12, col, 1.0)
		4, 5, 6:                                                   # cloth
			dust(at, n, 3, 0.30, col.lerp(Color.WHITE, 0.3))
		3:                                                         # wood
			scraps(at, n, 5, [Color("e8c58c"), col], 0.055, 5.5)
			dust(at, n, 2, 0.25, Color("d8b98a"))
		_:
			scraps(at, n, 4, [Color("e9cfa0"), col], 0.05, 4.5)
			dust(at, n, 2, 0.28, Color("d9bd92"))
