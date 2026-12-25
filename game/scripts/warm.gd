class_name Warm
extends Node3D
## Every shader of the game is drawn once while the box is still shut. Browsers take their time to translate one, and
## that must never happen in the middle of a throw.

const LIST: Array[String] = ["scrap", "print", "glow", "plane", "fx", "trail", "card", "sky", "halo", "backing", "blob", "plaque",
	"beacon", "spot", "flame", "guide", "air", "beam", "water", "cutout", "tube", "tube_glow", "wool", "leaf", "ground", "pull", "shaft"]
const AT_ONCE := 3

var _quad := QuadMesh.new()


## Draws them all, a few in every picture, and tells how far it is, 0..1.
static func all(cam: Camera3D, tell := Callable()) -> void:
	var a: Array[Shader] = []
	for id in LIST:
		a.append(load("res://shaders/%s.gdshader" % id))
	await these(cam, a, tell)


static func these(cam: Camera3D, shaders: Array, tell := Callable()) -> void:
	var w := Warm.new()
	w._quad.size = Vector2(0.02, 0.02)
	cam.add_child(w)
	w.position.z = -6.0
	for i in shaders.size():
		if shaders[i] != null:
			w._show(shaders[i])
		if i % AT_ONCE == AT_ONCE - 1:
			if tell.is_valid():
				tell.call(float(i + 1) / shaders.size())
			await cam.get_tree().process_frame
	await cam.get_tree().process_frame
	await cam.get_tree().process_frame
	w.queue_free()


## Once as a single thing and once as one of many: those are two programs.
func _show(s: Shader) -> void:
	var m := ShaderMaterial.new()
	m.shader = s
	var far := AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4)
	var one := MeshInstance3D.new()
	one.mesh = _quad
	one.material_override = m
	one.custom_aabb = far
	add_child(one)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _quad
	mm.instance_count = 1
	mm.custom_aabb = far
	mm.set_instance_transform(0, Transform3D.IDENTITY)
	mm.set_instance_color(0, Color.WHITE)
	mm.set_instance_custom_data(0, Color.BLACK)
	var many := MultiMeshInstance3D.new()
	many.multimesh = mm
	many.material_override = m
	add_child(many)
