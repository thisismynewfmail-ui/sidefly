class_name NightAir
extends Node3D
## Everything above and around the places of the night shift: the sky, the city standing round it, the Moon that watches, and the
## colour of the light, which changes from place to place.

const HOME := {"one": Vector3(8, 0, -70), "two": Vector3(20, 0, -20)}          ## the middle of a stage: towers look there
const MOON := {"one": Vector3(-0.10, 0.44, -1.0), "two": Vector3(0.05, 1.0, -0.12)}

## Colours of a place: lamp, sky, alarm, haze high and low (and how high it reaches), where haze begins, how far it is until it is thick.
const LOOKS := {
	"street": {"key": Color("ffd2a4"), "key_m": 1.45, "amb": Color("7d84ea"), "amb_m": 0.50, "alarm": Color("ff2a1c"), "alarm_m": 0.0,
		"fog": Color("352c78"), "fog2": Color("a53c7c"), "fog_a": 0.92, "fog_h": 16.0, "start": 9.0, "range": 150.0, "neon": 1.12,
		"top": Color("0d0f35"), "mid": Color("432c7c"), "low": Color("ff6a86"), "cloud": Color(0.52, 0.22, 0.52, 0.62)},
	"house": {"key": Color("ffd2a4"), "key_m": 1.3, "amb": Color("8a7be0"), "amb_m": 0.42, "alarm": Color("ff2a1c"), "alarm_m": 0.0,
		"fog": Color("4a2f6e"), "fog2": Color("9a4a6a"), "fog_a": 0.80, "fog_h": 10.0, "start": 14.0, "range": 190.0, "neon": 1.1},
	"plaza": {"key": Color("ffd0b0"), "key_m": 1.35, "amb": Color("7a86ee"), "amb_m": 0.52, "alarm": Color("ff2a1c"), "alarm_m": 0.0,
		"fog": Color("2c2c74"), "fog2": Color("8c3a86"), "fog_a": 0.92, "fog_h": 18.0, "start": 14.0, "range": 175.0, "neon": 1.15},
	"hall": {"key": Color("ffe0b4"), "key_m": 1.35, "amb": Color("8ea0e6"), "amb_m": 0.46, "alarm": Color("ff2a1c"), "alarm_m": 0.0,
		"fog": Color("2a3a6e"), "fog2": Color("7a4a7c"), "fog_a": 0.80, "fog_h": 9.0, "start": 12.0, "range": 130.0, "neon": 1.1},
	"post": {"key": Color("fff0cc"), "key_m": 1.5, "amb": Color("7f9cf0"), "amb_m": 0.50, "alarm": Color("ff2a1c"), "alarm_m": 0.0,
		"fog": Color("26347a"), "fog2": Color("6a4a9a"), "fog_a": 0.80, "fog_h": 20.0, "start": 14.0, "range": 120.0, "neon": 1.15},
}
const LIKE := {"dock": "street", "alley": "street", "roof": "plaza", "chute": "hall"}

var stage := ""
var sky: ShaderMaterial
var moon: Moon
var towers: Node3D
var env: Environment                             ## for the camera that looks at all this
var look := {}                                   ## what it is right now, on its way to what it should be
var alarm := 0.0                                 ## how loud the alarm lights are
var dim := 1.0                                   ## the lamp, 0 .. 1
var close := 0.0                                 ## 1: the Moon is right in front of you
var _want := {}
var _dome: MeshInstance3D


func setup(stage_: String) -> void:
	stage = stage_
	_dome = MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	s.radial_segments = 48
	s.rings = 24
	_dome.mesh = s
	_dome.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
	_dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sky = ShaderMaterial.new()
	sky.shader = load("res://shaders/night/sky.gdshader")
	sky.set_shader_parameter("fibre", load("res://assets/tex/fibre.png"))
	sky.render_priority = -100
	_dome.material_override = sky
	add_child(_dome)
	moon = Moon.new()
	add_child(moon)
	moon.doze = 0.0
	moon.shine = 1.5
	moon.glow = 0.4
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.glow_enabled = true
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.glow_intensity = 0.8
	env.glow_strength = 1.0
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 0.84
	env.glow_hdr_scale = 1.6
	for i in 7:
		env.set_glow_level(i, [0.0, 0.8, 1.0, 0.9, 0.7, 0.4, 0.0][i])
	towers = NightTowers.new()
	add_child(towers)
	towers.build(stage)
	zone("dock" if stage == "one" else "hall", true)


## The light of this place, from now on. cut: at once.
func zone(area: String, cut := false) -> void:
	var id: String = LIKE.get(area, area)
	if not LOOKS.has(id):
		return
	_want = LOOKS[id]
	if cut or look.is_empty():
		look = _want.duplicate()


func tick(dt: float, cam: Camera3D) -> void:
	var k := 1.0 - exp(-dt * 1.6)
	for q: String in _want:
		if _want[q] is Color:
			look[q] = (look.get(q, _want[q]) as Color).lerp(_want[q], k)
		else:
			look[q] = lerpf(look.get(q, _want[q]), _want[q], k)
	var g := RenderingServer.global_shader_parameter_set
	var lin := func(c: Color, m: float) -> Vector4:
		var l := c.srgb_to_linear()
		return Vector4(l.r * m, l.g * m, l.b * m, m)
	g.call("g_time", Stage.now)
	g.call("g_key", lin.call(look.key, look.key_m * dim))
	g.call("g_sky", lin.call(look.amb, look.amb_m * lerpf(0.6, 1.0, dim)))
	g.call("g_street", lin.call(look.alarm, maxf(look.alarm_m, alarm)))
	var f: Vector4 = lin.call(look.fog, 1.0)
	f.w = look.fog_a
	var f2: Vector4 = lin.call(look.fog2, 1.0)
	f2.w = look.fog_h
	g.call("g_fog", f)
	g.call("g_fog2", f2)
	g.call("g_fog_k", Vector4(look.start, 1.0 / look.range, look.neon, 1e6))
	g.call("g_beat", Audio.beat)
	for q: String in ["top", "mid", "low", "cloud"]:
		if look.has(q):
			sky.set_shader_parameter(q, look[q])
	# the Moon: always as far away as the sky, its face to you, its eyes on you
	var d := (MOON[stage] as Vector3).normalized()
	sky.set_shader_parameter("moon", d)
	var far := 330.0                                     # in front of the farthest towers, like in the opening picture
	var p := cam.global_position + d * far
	var up := Vector3.UP
	if close > 0.0:                                      # it turns its face so that you see it upright, however you hang in the air
		up = up.slerp((cam.global_basis.y - d * cam.global_basis.y.dot(d)).normalized(), clampf(close * 2.5, 0.0, 1.0)) if up.dot(cam.global_basis.y) > -0.9 else cam.global_basis.y
	var b := Basis.looking_at(d, up)
	var c := close * close * (3.0 - 2.0 * close)
	var s := cam.get_viewport().get_visible_rect().size
	var big := minf(0.42, 0.55 * s.x / maxf(s.y, 1.0))                              # as large as fits into the window
	moon.global_transform = Transform3D(b.scaled(Vector3.ONE * far * lerpf(0.105, big, c) / Moon.R), p)
	moon.shine = lerpf(1.5, 2.1, c)
	var see := b.inverse() * -cam.global_basis.z
	moon.gaze = Vector2(clampf(-see.x * 0.7, -1, 1), clampf(-0.9 - see.y * 0.4, -1, 1)) if stage == "one" else Vector2(0.12 * sin(Stage.now * 0.7), -0.12 * (1.0 - close))
	moon.tick(dt)
