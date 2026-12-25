class_name Fx
extends MultiMeshInstance3D
## Scraps in the air: confetti, sparks, puffs, stars, curls of wind. Written once when they are thrown, flown by the shader.

enum {SCRAP, STAR, STREAK, RING, PUFF, SEED, CURL, BLOT, SPARK}

const N := 900

var _i := 0
var _rng := RandomNumberGenerator.new()
var calm := false                    ## fewer particles, for people who prefer that


func _init() -> void:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = q
	multimesh.instance_count = N
	multimesh.custom_aabb = AABB(Vector3(-1e6, -1e5, -1e4), Vector3(2e6, 2e5, 2e4))
	var dead := Transform3D(Basis(Vector3.ZERO, Vector3(1, 0.001, -1e6), Vector3.ZERO), Vector3.ZERO)
	for i in N:
		multimesh.set_instance_transform(i, dead)
		multimesh.set_instance_color(i, Color.WHITE)
		multimesh.set_instance_custom_data(i, Color.BLACK)
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/fx.gdshader")
	m.render_priority = 60
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## One scrap. glow 0 is paper in the city's light, 1 shines by itself.
func put(shape: int, pos: Vector3, vel: Vector3, size: float, life: float, col: Color, glow := 0.0, gravity := 0.0, drag := 0.5,
		spin := 0.0, stretch := 0.0, flutter := 0.0, delay := 0.0) -> void:
	multimesh.set_instance_transform(_i, Transform3D(Basis(vel, Vector3(size, life, Stage.now + delay), Vector3(gravity, drag, spin)), pos))
	multimesh.set_instance_color(_i, Color(sqrt(col.srgb_to_linear().r), sqrt(col.srgb_to_linear().g), sqrt(col.srgb_to_linear().b), glow))
	multimesh.set_instance_custom_data(_i, Color(shape, _rng.randf(), stretch, flutter))
	_i = (_i + 1) % N


func r(a: float, b: float) -> float:
	return _rng.randf_range(a, b)


func dir(spread := PI, around := 0.0) -> Vector3:
	var a := around + _rng.randf_range(-spread, spread)
	return Vector3(cos(a), sin(a), _rng.randf_range(-0.3, 0.3))


func many(n: int) -> int:
	return maxi(1, n / 3) if calm else n


# --- recipes ---------------------------------------------------------------------------------------------------------------

func coin(pos: Vector3, col: Color, big := false) -> void:
	put(RING, pos, Vector3.ZERO, 1.5 if not big else 3.0, 0.32, col, 1.0)
	for i in many(5 if not big else 14):
		put(STAR if i % 2 else SPARK, pos, dir() * r(3.0, 9.0 if not big else 15.0), r(0.12, 0.30), r(0.30, 0.65), col, 1.0, 5.0, 2.4, r(-6, 6))


func confetti(pos: Vector3, n := 60, power := 14.0, cols: Array = []) -> void:
	if cols.is_empty():
		cols = [Pal.RED, Pal.BLUE, Pal.GOLD, Pal.MINT, Pal.PAPER, Color("ff5ca8")]
	for i in many(n):
		var v := dir(1.0, PI * 0.5) * r(power * 0.35, power)
		put(SCRAP, pos + Vector3(r(-1, 1), 0, r(-1, 2)), v, r(0.16, 0.40), r(1.6, 3.2), cols[i % cols.size()], 0.12, 7.0, 1.6, r(-5, 5), 0.0, r(0.2, 0.9))


func puff(pos: Vector3, n := 8, power := 5.0, col := Color("d9b98a"), size := 1.0) -> void:
	for i in many(n):
		put(PUFF, pos + dir() * r(0, 0.4) * size, dir() * r(power * 0.3, power), r(0.5, 1.1) * size, r(0.45, 0.95), col, 0.0, -1.2, 3.0)


func scraps(pos: Vector3, vel: Vector3, n: int, cols: Array, size := 0.22) -> void:
	for i in many(n):
		put(SCRAP, pos + dir() * r(0, 0.5), vel * r(0.3, 1.0) + dir() * r(1.0, 5.0), r(size * 0.6, size * 1.5), r(0.7, 1.7), cols[i % cols.size()], 0.0, 9.0, 1.2, r(-7, 7), 0.0, r(0.0, 0.5))


func burst(pos: Vector3, col: Color, n := 18, power := 16.0) -> void:
	put(RING, pos, Vector3.ZERO, 5.0, 0.45, col, 1.0)
	put(RING, pos, Vector3.ZERO, 3.0, 0.38, Color.WHITE, 1.0, 0, 0.5, 0, 0, 0, 0.05)
	for i in many(n):
		put(STREAK, pos, dir() * r(power * 0.5, power), r(0.10, 0.20), r(0.25, 0.5), col, 1.0, 0.0, 3.0, 0.0, 0.32)
	for i in many(n / 2):
		put(STAR, pos, dir() * r(power * 0.2, power * 0.6), r(0.2, 0.45), r(0.5, 0.9), col, 0.8, 4.0, 2.0, r(-5, 5))


func splat(pos: Vector3, col := Pal.INK, n := 12) -> void:
	put(BLOT, pos, Vector3.ZERO, 1.4, 1.2, col)
	for i in many(n):
		put(BLOT, pos, dir() * r(4, 13), r(0.10, 0.45), r(0.5, 1.2), col, 0.0, 9.0, 2.5)


func seeds(pos: Vector3, n := 16) -> void:
	for i in many(n):
		put(SEED, pos + dir() * r(0, 1.2), Vector3(r(-3, 6), r(5, 15), r(-1, 2)), r(0.25, 0.5), r(1.0, 2.2), Color("f6fbff"), 0.25, -1.0, 1.4, r(-2, 2), 0.0, r(0.4, 1.0))
	for i in many(6):
		put(CURL, pos + dir() * r(0.5, 2.0), Vector3(r(0, 3), r(6, 12), 0), r(0.6, 1.3), r(0.5, 1.0), Pal.MINT, 0.35, 0.0, 1.6, 0.0, PI * 0.5 + r(-0.6, 0.6))


func curls(pos: Vector3, vel: Vector3, n := 1, size := 1.0, col := Pal.MINT) -> void:
	for i in many(n):
		put(CURL, pos + Vector3(r(-1.0, 1.0), r(-0.8, 0.8), r(-1.5, 1.5)) * size, vel * r(0.8, 1.15), r(0.5, 1.1) * size, r(0.5, 1.0), col, 0.35, 0.0, 0.6, 0.0, atan2(vel.y, vel.x))
