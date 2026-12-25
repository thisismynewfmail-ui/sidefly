class_name Shades
extends MultiMeshInstance3D
## The shadows of everything that stands or drives on the street, in one draw call. They lie on the hills, and where a thing
## has a tube under its floor its light lies there too (shaders/shade.gdshader).

const FALL := Vector2(0.30, -0.12)         ## the lamp hangs up on the left, in front of the street

var n := 0
var lift := 0.0                            ## how high the next ones lie above the street: on rails
var _cap := 0


func _init(t: Terrain, pops := false) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	var q := PlaneMesh.new()
	q.size = Vector2(2, 2)
	q.subdivide_width = 11                 # enough to lie on a hill
	mm.mesh = q
	mm.custom_aabb = AABB(Vector3(-1e6, -1e4, -1e4), Vector3(2e6, 2e4, 2e4))
	multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/shade.gdshader")
	m.set_shader_parameter("road", Vector4(t.a1, t.k1, t.a2, t.k2))
	m.set_shader_parameter("road2", Vector4(t.p1, t.p2, t.length, 0.0))
	m.set_shader_parameter("pops", 1.0 if pops else 0.0)
	m.set_shader_parameter("fall", FALL)
	m.render_priority = 4
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func begin() -> void:
	n = 0


## One more. x, z: its middle on the street; half: how far it reaches to the sides and in depth; a, b: where it stands, measured
## from the middle; foot: how wide a foot is, 0 for something that does not touch the ground here; thin: 1 is no shadow at all;
## tube: colour and strength of the light under it.
func put(x: float, z: float, half: Vector2, a: float, b: float, foot: float, thin := 0.0, tube := Color(0, 0, 0, 0)) -> void:
	if n >= _cap:
		_cap += 16
		multimesh.instance_count = _cap
	multimesh.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(half.x, 1.0, half.y)), Vector3(x + FALL.x, lift, z + FALL.y)))
	multimesh.set_instance_custom_data(n, Color(a, b, foot, thin))
	multimesh.set_instance_color(n, tube)
	n += 1


func flush() -> void:
	if multimesh.visible_instance_count != n:
		multimesh.visible_instance_count = n
