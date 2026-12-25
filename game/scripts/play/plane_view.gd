class_name PlaneView
extends Node3D
## The plane on screen: the folded letter, what is glued to it, its shadow on the backdrop and its reactions.

const ROLL := 0.50                 ## leans towards the audience so the wings are seen from above
const YAW := 0.16

var body: Node3D                   ## carries pitch
var inner: Node3D                  ## carries lean
var mesh_node: MeshInstance3D
var mat: ShaderMaterial
var paper := ""
var size := 1.0                    ## grows a little when the camera is far away
var _shades: Array[MeshInstance3D] = []
var _shade_mats: Array[ShaderMaterial] = []
var _roll := ROLL
var _bend := 0.0
var _elevon := 0.0
var _pinch := 0.0
var _last_theta := 0.0
var _rate := 0.0
var _squash := 0.0


func _init() -> void:
	body = Node3D.new()
	add_child(body)
	inner = Node3D.new()
	body.add_child(inner)
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/plane.gdshader")
	mat.set_shader_parameter("fibre", Stage.fibre())
	mesh_node = _copy(mat)
	inner.add_child(mesh_node)


func _copy(m: Material) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = PlaneMesh2.mesh()
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.extra_cull_margin = 8.0
	return n


func set_paper(id: String) -> void:
	if id == paper:
		return
	paper = id
	mat.set_shader_parameter("front", load("res://assets/papers/%s_front.webp" % id))
	mat.set_shader_parameter("back", load("res://assets/papers/%s_back.webp" % id))
	mat.set_shader_parameter("foil", 1.0 if id == "foil" else 0.0)


## Glue on what the player owns.
func set_levels(lv: Dictionary) -> void:
	mat.set_shader_parameter("flaps_on", 1.0 if int(lv.get("steer", 0)) > 0 else 0.0)
	mat.set_shader_parameter("tips_on", clampf(float(lv.get("wings", 0)) / 3.0, 0.0, 1.0))


## Fold progress for the opening and for the workshop: 0 flat page .. 1 plane.
func fold(p: float) -> void:
	var c := func(a: float, b: float) -> float: return smoothstep(a, b, p)
	mat.set_shader_parameter("corner", PI * c.call(0.0, 0.26))
	mat.set_shader_parameter("outer", PI * c.call(0.24, 0.50))
	mat.set_shader_parameter("half_fold", 1.43 * c.call(0.48, 0.74) if p < 1.0 else 1.43)
	mat.set_shader_parameter("wing_fold", c.call(0.74, 1.0))


## s: anything with view_theta-like values. Called every frame while flying.
func fly(theta: float, elevator: float, pinch: float, flare: float, load_g: float, dt: float) -> void:
	var k := 1.0 - exp(-dt * 16.0)
	_rate = lerpf(_rate, wrapf(theta - _last_theta, -PI, PI) / maxf(dt, 0.001), k)
	_last_theta = theta
	body.rotation.z = theta
	_elevon = lerpf(_elevon, elevator, k)
	_pinch = lerpf(_pinch, pinch, k)
	_bend = lerpf(_bend, clampf(load_g, -0.6, 2.6), 1.0 - exp(-dt * 10.0))
	_roll = lerpf(_roll, ROLL + clampf(_rate * 0.05, -0.16, 0.16), k)
	inner.rotation = Vector3(_roll, YAW, 0)
	mat.set_shader_parameter("elevon", _elevon * 0.55)
	mat.set_shader_parameter("flap_brake", flare * 0.8)
	mat.set_shader_parameter("wing", lerpf(0.10 + _bend * 0.05, 1.05, _pinch * 0.8))
	mat.set_shader_parameter("bend", _bend * 0.55)
	mat.set_shader_parameter("flutter", clampf(absf(_rate) * 0.1 + flare * 0.8 + maxf(load_g - 1.4, 0.0) * 0.4, 0.0, 1.5))


func still(theta: float) -> void:
	_last_theta = theta
	_rate = 0.0
	body.rotation.z = theta
	inner.rotation = Vector3(ROLL, YAW, 0)
	for p: Array in [["elevon", 0.0], ["flap_brake", 0.0], ["bend", 0.15], ["flutter", 0.0], ["wing", 0.14]]:
		mat.set_shader_parameter(p[0], p[1])
