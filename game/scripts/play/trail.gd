class_name Trail
extends MeshInstance3D
## The ribbon behind the letter.

const KEEP := 64
const GAP := 0.55                       ## metres between points

var mat: ShaderMaterial
var _pts: Array[Vector3] = []           ## x, y, birth
var _im := ImmediateMesh.new()
var _run := 0.0
var width := 0.16
var life := 1.5
var hot := 0.0
var on := false


func _init() -> void:
	mesh = _im
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/trail.gdshader")
	mat.render_priority = 40
	material_override = mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 1000.0


func start() -> void:
	_pts.clear()
	_run = 0.0
	on = true


func stop() -> void:
	on = false


func colours(a: Color, b: Color, c: Color) -> void:
	mat.set_shader_parameter("col_a", a)
	mat.set_shader_parameter("col_b", b)
	mat.set_shader_parameter("col_c", c)


## Follow the tail of the plane.
func follow(p: Vector2, hot_now: bool, dt: float) -> void:
	hot = move_toward(hot, 1.0 if hot_now else 0.0, dt * 6.0)
	mat.set_shader_parameter("hot", hot)
	if on:
		if _pts.is_empty() or Vector2(_pts[-1].x, _pts[-1].y).distance_to(p) > GAP:
			_pts.append(Vector3(p.x, p.y, Stage.now))
			_run += GAP
		if _pts.size() > KEEP:
			_pts.pop_front()
	while _pts.size() and Stage.now - _pts[0].z > life:
		_pts.pop_front()
	_im.clear_surfaces()
	var n := _pts.size()
	if n < 3:
		return
	_im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in n + (1 if on else 0):
		var q := Vector2(_pts[i].x, _pts[i].y) if i < n else p
		var a := Vector2(_pts[maxi(i - 1, 0)].x, _pts[maxi(i - 1, 0)].y)
		var b := Vector2(_pts[i + 1].x, _pts[i + 1].y) if i + 1 < n else p
		if i >= n - 1 and not on:
			b = q
		var d := (b - a).normalized() if a.distance_squared_to(b) > 1e-5 else Vector2.RIGHT
		var side := Vector2(-d.y, d.x)
		var age := (Stage.now - _pts[mini(i, n - 1)].z) / life
		var w := width * (1.0 + hot * 1.1) * pow(maxf(1.0 - age, 0.0), 0.6)
		var along := _run - (n - i) * GAP
		for s: float in [-1.0, 1.0]:
			_im.surface_set_color(Color(1, 1, 1, minf(1.0 - age, 0.92)))
			_im.surface_set_uv(Vector2(along, s))
			_im.surface_add_vertex(Vector3(q.x + side.x * s * w, q.y + side.y * s * w, -0.25))
	_im.surface_end()
