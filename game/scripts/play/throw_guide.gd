class_name ThrowGuide
extends Node3D
## A protractor chalked into the air around the hand: where the letter points, and the wedge where throws fly best.

var mat: ShaderMaterial
var _quad: MeshInstance3D
var _show := 0.0
var _sweet := 0.2
var _need := 0.0
var level := 1.0                          ## how much it helps, fades with experience


func _init() -> void:
	_quad = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(20, 20)
	_quad.mesh = q
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/guide.gdshader")
	mat.render_priority = 45
	_quad.material_override = mat
	_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_quad)


func setup(sweet_deg: float, _stats: PlaneStats) -> void:
	_sweet = deg_to_rad(sweet_deg)
	mat.set_shader_parameter("sweet", _sweet)


func hide_now() -> void:
	pass


func show_at(anchor: Vector2, held: Vector2, mode: int, dt: float) -> void:
	var on := mode == Play.Mode.HELD
	_show = move_toward(_show, 1.0 if on else 0.0, dt * (5.0 if on else 6.0))
	visible = _show > 0.001
	if not visible:
		return
	_quad.position = Vector3(anchor.x, anchor.y, -0.6)
	var pull := held - anchor
	mat.set_shader_parameter("show", _show * level)
	mat.set_shader_parameter("pull", pull)
	var want := 0.0
	if pull.length() > 1.1 and pull.x < 0.4:
		want = clampf((pull.length() - 0.6) / 3.4, 0.0, 1.0)
	_need = lerpf(_need, want, 1.0 - exp(-dt * 12.0))
	mat.set_shader_parameter("draw", _need)
