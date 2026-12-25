class_name Moon
extends Node3D
## The one the letter is addressed to. The same face hangs in every sky, a little larger in every district. It sleeps,
## opens one eye when something wonderful flies by, and is wide awake once the letter has arrived.

const R := 10.0                              ## radius of the prop

var mats: Array
var cap: Node3D
var halo: ShaderMaterial
var doze := 1.0                              ## 0 awake, 1 asleep: where the lids are heading
var gaze := Vector2.ZERO                     ## where the eyes point, -1..1
var glow := 0.42
var shine := 0.9                             ## light of its own
var capped := false: set = set_cap
var snore := true
var _doze := 1.0
var _shine := 0.9
var _glow := 0.42
var _gaze := Vector2.ZERO
var _cap_t := -1.0


func _init() -> void:
	var kit := SetKit.get_set("title")
	mats = kit.own({"lift": 0.9, "doze": 1.0, "watch": 1.0, "haze": 0.0, "gaze": Vector3(0, 0, 1)})
	add_child(kit.piece("mo_ball", false, mats))
	add_child(kit.piece("mo_ring", false, mats))
	cap = kit.piece("mo_cap", false, mats)
	cap.position = Vector3(-3.6, 7.4, 1.0)
	cap.scale = Vector3.ONE * 0.86
	cap.rotation.z = 0.42
	cap.visible = false
	add_child(cap)
	var h := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(56, 56)
	h.mesh = q
	h.position.z = -3.0
	halo = ShaderMaterial.new()
	halo.shader = preload("res://shaders/halo.gdshader")
	halo.set_shader_parameter("col", Color(1.0, 0.90, 0.66))
	halo.set_shader_parameter("core", 0.35)
	halo.render_priority = -60
	h.material_override = halo
	h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(h)


func set_cap(v: bool) -> void:
	capped = v
	cap.visible = v
	_cap_t = -1.0


## Somebody hands it its nightcap.
func drop_cap() -> void:
	capped = true
	cap.visible = true
	_cap_t = 0.0


func tick(dt: float) -> void:
	_shine = lerpf(_shine, shine, 1.0 - exp(-dt * 2.0))
	_glow = lerpf(_glow, glow, 1.0 - exp(-dt * 2.0))
	_doze = lerpf(_doze, doze, 1.0 - exp(-dt * 2.2))
	_gaze = _gaze.lerp(gaze, 1.0 - exp(-dt * 5.0))
	var g := Vector3(_gaze.x * 0.55, _gaze.y * 0.55, 1.0)
	for m: ShaderMaterial in mats:
		m.set_shader_parameter("doze", _doze)
		m.set_shader_parameter("gaze", g)
		m.set_shader_parameter("lift", _shine)
	halo.set_shader_parameter("power", _glow * (1.0 + 0.05 * sin(Stage.now * 0.9)))
	rotation.z = 0.045 * sin(Stage.now * 0.55)
	if _cap_t >= 0.0:
		_cap_t += dt
		var u := Ui.drop(clampf(_cap_t / 1.1, 0.0, 1.0))
		cap.position = Vector3(-3.6, 7.4 + 34.0 * (1.0 - u), 1.0)
		cap.rotation.z = 0.42 + 1.6 * (1.0 - u)
		if _cap_t > 1.2:
			_cap_t = -1.0


## Hang it at a place of the screen: x and y from -1 to 1, r = its radius in half screen heights, far = how deep.
func hang(cam: Camera3D, aspect: float, at: Vector2, r: float, far: float) -> void:
	var h := far * Stage.HALF
	global_transform = cam.global_transform * Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * r * h / R), Vector3(at.x * h * aspect, at.y * h, -far))
	rotation.z = 0.045 * sin(Stage.now * 0.55)
