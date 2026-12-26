class_name PlaneView
extends Node3D
## The plane on screen: the folded letter, what is glued to it, its light and its reactions.

const ROLL := 0.50                 ## leans towards the audience so the wings are seen from above
const YAW := 0.16

var body: Node3D                   ## carries pitch
var inner: Node3D                  ## carries lean
var mesh_node: MeshInstance3D
var mat: ShaderMaterial
var paper := ""
var parts := {}                    ## name -> MeshInstance3D, things glued on
var flame: MeshInstance3D
var _roll := ROLL
var _bend := 0.0
var _elevon := 0.0
var _pinch := 0.0
var _last_theta := 0.0
var _rate := 0.0
var _flick := 0.0
var _levels := {}
var _pop := 0.0


func _init() -> void:
	body = Node3D.new()
	add_child(body)
	inner = Node3D.new()
	body.add_child(inner)
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/plane.gdshader")
	mat.set_shader_parameter("fibre", preload("res://assets/tex/fibre.png"))
	mesh_node = MeshInstance3D.new()
	mesh_node.mesh = PlaneMesh2.mesh()
	mesh_node.material_override = mat
	mesh_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh_node.extra_cull_margin = 8.0
	inner.add_child(mesh_node)
	flame = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2.4, 0.8)
	flame.mesh = q
	var fm := ShaderMaterial.new()
	fm.shader = preload("res://shaders/flame.gdshader")
	flame.material_override = fm
	flame.visible = false
	inner.add_child(flame)


func set_paper(id: String) -> void:
	if id == paper:
		return
	paper = id
	mat.set_shader_parameter("front", load("res://assets/papers/%s_front.webp" % id))
	mat.set_shader_parameter("back", load("res://assets/papers/%s_back.webp" % id))
	mat.set_shader_parameter("foil", 1.0 if id == "foil" else 0.0)


## Where each gadget sits: spot(u across, v along, up) on the finished plane, in centimetres of paper, and its angle.
const SPOTS := {
	"band": ["pt_band", 1, 0.0, 14.0, -0.6, 0.0],
	"clip": ["pt_clip", 1, 0.0, 19.5, 0.75, 0.0],
	"eraser": ["pt_eraser", 1, 0.0, 28.6, 1.0, 0.0],
	"ink": ["pt_nib", 1, 0.0, 30.6, 1.0, 0.0],
	"rocket": ["pt_match", 1, 0.0, 6.0, -0.4, 0.0],
	"gyro": ["pt_gyro", 1, 0.0, 12.5, 3.9, 0.0],
	"sail": ["pt_sail", 1, 0.0, 7.4, 2.1, 0.12],
	"crane": ["pt_crane", 1, 0.0, 1.6, 3.6, 0.0],
}


## Glue on what the player owns. Returns the names of parts that are new.
func set_levels(lv: Dictionary) -> Array[String]:
	var fresh: Array[String] = []
	mat.set_shader_parameter("flaps_on", 1.0 if int(lv.get("steer", 0)) > 0 else 0.0)
	mat.set_shader_parameter("tips_on", clampf(float(lv.get("wings", 0)) / 3.0, 0.0, 1.0))
	for id: String in SPOTS:
		var s: Array = SPOTS[id]
		var want: bool = int(lv.get(id, 0)) >= int(s[1])
		if want and not parts.has(id):
			var n := MeshInstance3D.new()
			n.mesh = ItemKit.mesh(s[0])
			n.material_override = ItemKit.material()
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.position = PlaneMesh2.spot(s[2], s[3], s[4]) + Vector3(0, 0, 0.10)
			n.rotation.z = s[5]
			inner.add_child(n)
			parts[id] = n
			if not _levels.is_empty() or lv.size() > 0:
				fresh.append(id)
		elif not want and parts.has(id):
			parts[id].queue_free()
			parts.erase(id)
	_levels = lv.duplicate()
	return fresh


func part_node(id: String) -> Node3D:
	return parts.get(id)


## Fold progress for the opening and for the workshop: 0 flat page .. 1 plane.
func fold(p: float) -> void:
	var c := func(a: float, b: float) -> float: return smoothstep(a, b, p)
	mat.set_shader_parameter("corner", PI * c.call(0.0, 0.26))
	mat.set_shader_parameter("outer", PI * c.call(0.24, 0.50))
	mat.set_shader_parameter("half_fold", 1.43 * c.call(0.48, 0.74) if p < 1.0 else 1.43)
	mat.set_shader_parameter("wing_fold", c.call(0.74, 1.0))


## Called every frame while flying. mirror: thrown to the left.
## shiver: how close the wing is to letting go; the paper starts to tremble before it falls.
func fly(theta: float, elevator: float, pinch: float, flare: float, load_g: float, dt: float, mirror := false, shiver := 0.0) -> void:
	var k := 1.0 - exp(-dt * 16.0)
	_rate = lerpf(_rate, wrapf(theta - _last_theta, -PI, PI) / maxf(dt, 0.001), k)
	_last_theta = theta
	body.rotation.z = theta if not mirror else -theta
	_elevon = lerpf(_elevon, elevator, k)
	_pinch = lerpf(_pinch, pinch, k)
	_bend = lerpf(_bend, clampf(load_g, -0.6, 2.6), 1.0 - exp(-dt * 10.0))
	_roll = lerpf(_roll, ROLL + clampf(_rate * 0.05, -0.16, 0.16), k)
	inner.rotation = Vector3(_roll, YAW, 0) if not mirror else Vector3(_roll, PI - YAW, 0)
	mat.set_shader_parameter("elevon", _elevon * 0.55)
	mat.set_shader_parameter("flap_brake", flare * 0.8)
	mat.set_shader_parameter("wing", lerpf(0.10 + _bend * 0.05, 1.05, _pinch * 0.8))
	mat.set_shader_parameter("bend", _bend * 0.55)
	mat.set_shader_parameter("flutter", clampf(absf(_rate) * 0.1 + flare * 0.8 + maxf(load_g - 1.4, 0.0) * 0.4 + shiver * 1.3 + _flick, 0.0, 1.9))
	_flick = move_toward(_flick, 0.0, dt * 1.6)


## Between two fingers: the keel is pinched, so the wings stand up; they bend and shiver with every move of the hand.
func in_hand(theta: float, v: Vector2, acc: Vector2, held: float, dt: float) -> void:
	var k := 1.0 - exp(-dt * 18.0)
	_rate = 0.0
	_last_theta = theta
	body.rotation.z = theta
	_elevon = lerpf(_elevon, 0.0, k)
	_pinch = lerpf(_pinch, held, 1.0 - exp(-dt * 12.0))
	_bend = lerpf(_bend, clampf(0.25 + acc.y * 0.0035 - v.y * 0.03, -1.4, 2.2) * held, k)
	_roll = lerpf(_roll, ROLL + clampf(v.y * 0.012, -0.25, 0.25), k)
	inner.rotation = Vector3(_roll, YAW, 0)
	mat.set_shader_parameter("elevon", _elevon * 0.55)
	mat.set_shader_parameter("flap_brake", 0.0)
	mat.set_shader_parameter("wing", lerpf(0.14, 0.80, _pinch) + _bend * 0.05)
	mat.set_shader_parameter("bend", 0.15 * (1.0 - _pinch) + _bend * 0.55)
	mat.set_shader_parameter("flutter", clampf(v.length() * 0.022, 0.0, 1.4) * held)


## It shakes something off its wings.
func flick(v: float) -> void:
	_flick = maxf(_flick, v)


func still(theta: float, mirror := false) -> void:
	_last_theta = theta
	_rate = 0.0
	body.rotation.z = theta if not mirror else -theta
	inner.rotation = Vector3(ROLL, YAW, 0) if not mirror else Vector3(ROLL, PI - YAW, 0)
	for p: Array in [["elevon", 0.0], ["flap_brake", 0.0], ["bend", 0.15], ["flutter", 0.0], ["wing", 0.14]]:
		mat.set_shader_parameter(p[0], p[1])


func set_glow(v: float, c := Color(1.0, 0.75, 0.3)) -> void:
	mat.set_shader_parameter("glow", v)
	mat.set_shader_parameter("glow_col", c)


func set_flame(on: bool, power := 1.0) -> void:
	flame.visible = on
	if on:
		flame.position = PlaneMesh2.spot(0.0, 2.0, -0.4) + Vector3(-1.15, 0, 0.12)
		(flame.material_override as ShaderMaterial).set_shader_parameter("power", power)
