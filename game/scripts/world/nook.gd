class_name Nook
extends Node3D
## A small set indoors, with its own camera and lamp: the map on the desk, the workshop.

const KEY := Color("ffe2b0")
const SKY := Color("7f95e8")
const STREET := Color("ff7fae")

var kit: SetKit
var cam: Camera3D
var sky: ShaderMaterial
var aspect := 1.7778
var active := false
var key_m := 1.55
var sky_m := 0.50
var street_m := 0.34
var neon := 1.05
var look_at_ := Vector2.ZERO                ## what the eyes follow
var awe := 0.25                              ## how wide their pupils are
var _sky_node: MeshInstance3D


func _init() -> void:
	kit = SetKit.get_set("title")
	cam = Camera3D.new()
	cam.fov = Stage.FOV
	cam.near = 1.0
	cam.far = 900.0
	add_child(cam)
	_sky_node = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	_sky_node.mesh = q
	_sky_node.position = Vector3(0, 0, -800.0)
	sky = ShaderMaterial.new()
	sky.shader = load("res://shaders/sky.gdshader")
	sky.set_shader_parameter("fibre", load("res://assets/tex/fibre.png"))
	sky.set_shader_parameter("lamp", 0.25)
	sky.set_shader_parameter("moon_glow", 0.0)
	_sky_node.material_override = sky
	cam.add_child(_sky_node)
	visible = false


func paint_sky(top: Color, mid: Color, low: Color, cloud: Color, stars: float) -> void:
	for p: Array in [["top", top], ["mid", mid], ["low", low], ["cloud", cloud], ["stars", stars]]:
		sky.set_shader_parameter(p[0], p[1])


func put(id: String, at := Vector3.ZERO, s := 1.0, turn := 0.0, parent: Node3D = null, mats: Array = []) -> Node3D:
	var n := kit.piece(id, false, mats)
	n.position = at
	n.scale = Vector3.ONE * s
	n.rotation.y = turn
	(parent if parent else self).add_child(n)
	return n


func enter() -> void:
	active = true
	visible = true
	cam.current = true


func exit() -> void:
	active = false
	visible = false


## Light the set and aim the camera. Call every frame while it is on.
func light(at: Vector3, dt: float, tilt := 0.0) -> void:
	Stage.now += dt
	var s := get_viewport().get_visible_rect().size
	aspect = s.x / maxf(s.y, 1.0)
	cam.position = at
	cam.rotation = Vector3(-tilt, 0, 0)
	_sky_node.scale = Vector3(800.0 * Stage.HALF * aspect * 2.05, 800.0 * Stage.HALF * 2.05, 1.0)
	sky.set_shader_parameter("aspect", aspect)
	sky.set_shader_parameter("horizon", -0.35)
	var lin := func(c: Color, m: float) -> Vector4:
		var l := c.srgb_to_linear()
		return Vector4(l.r * m, l.g * m, l.b * m, m)
	var g := RenderingServer.global_shader_parameter_set
	g.call("g_time", Stage.now)
	g.call("g_cam", Vector4(at.x, at.y, at.z * Stage.HALF * aspect, at.z))
	g.call("g_plane", Vector4(look_at_.x, look_at_.y, 0.0, awe))
	g.call("g_beat", Audio.beat)
	g.call("g_key", lin.call(KEY, key_m))
	g.call("g_sky", lin.call(SKY, sky_m))
	g.call("g_street", lin.call(STREET, street_m))
	g.call("g_fog", Vector4(0.02, 0.02, 0.06, 0.0))
	g.call("g_fog2", Vector4(0.02, 0.02, 0.06, 10.0))
	g.call("g_fog_k", Vector4(1.0e5, 0.001, neon, 1.0e6))
	g.call("g_spark", Vector4(0.0, 0.0, -1.0e4, 1.0))
