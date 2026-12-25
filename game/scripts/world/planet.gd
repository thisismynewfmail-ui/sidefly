class_name Planet
extends Node3D
## A paper planet hanging on a thread: it pulls, and lets you go faster than you came.

var ball: Node3D
var ring: MeshInstance3D
var mat: ShaderMaterial


func build(radius: float, reach: float) -> void:
	var kit := SetKit.get_set("skyhook_x")
	if kit.has("sz_planet"):
		ball = kit.piece("sz_planet")
		ball.scale = Vector3.ONE * radius / 9.0
	else:
		var m := MeshInstance3D.new()
		var s := SphereMesh.new()
		s.radius = radius
		s.height = radius * 2.0
		m.mesh = s
		m.material_override = ItemKit.material()
		ball = m
	add_child(ball)
	ring = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(reach * 2.0, reach * 2.0)
	ring.mesh = q
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/pull.gdshader")
	mat.set_shader_parameter("inner", radius / reach)
	mat.render_priority = 20
	ring.material_override = mat
	ring.position.z = -1.0
	add_child(ring)


func turn(clock: float) -> void:
	ball.rotation.z = -clock * 0.12
	ball.rotation.y = clock * 0.0
