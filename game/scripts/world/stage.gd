class_name Stage
extends Node3D
## The set. Give it a world and a view, and it lights the city, builds it around the camera and keeps it moving.

const FOV := 30.0
const HALF := 0.26794919          ## tan(FOV / 2)

## The lamp's beams in the dust: between which rows, how strong, how broad, and where in the pattern they start.
const SHAFTS := [[-52.0, 0.46, 1.0, 0.0], [-134.0, 0.34, 1.7, 300.0]]

static var now := 0.0              ## seconds, shared by everything that moves
static var studio := false          ## a portrait is being taken: leave the lights alone

var world := 0
var look: Dictionary
var terrain: Terrain
var length := 1000.0
var view := Vector3(0, 9, 52)     ## what the camera looks at, and from how far
var from_x := 0.0                 ## where the throw begins that it was built for
var pitch := 0.0                  ## radians, positive looks down
var aspect := 1.7778
var front := -1e6                 ## the city has built itself up to here
var plane_at := Vector2(0, 2)     ## where the letter is, for all those eyes
var wonder := 0.0                 ## how much there is to stare at: eyes widen
var hush := 0.0                   ## 1 while the letter waits on the street: things right behind it duck out of the way
var beat := Vector4.ZERO

var cam: Camera3D
var city: City
var skyline: Skyline
var traffic: Traffic               ## who is on the road
var water: Node3D                  ## a district by the sea brings its own
var sky: ShaderMaterial
var env: Environment
var moon: Moon
var moon_view := Vector3.ZERO     ## screen x, y and size of the Moon while a scene wants it somewhere special
var moon_doze := 1.0
var moon_near := 0.0              ## then it hangs this far from the camera, in front of the towers, like the letters
var late := 0.0                   ## 1: however far you are, it is the middle of the night
var out := 0.0                    ## 1: somebody has bumped into the lamp, only neon and windows are left
var moon_top := Vector2.ZERO      ## where the string is tied on, in half pictures from the middle
var hem := 1e9                    ## height of the hem of the sky, once it hangs in the picture: the Moon stays below it
var dim := 1.0                    ## house lights: below 1 the city steps back behind what is in front
var watch_letter := true
var _moon_v := Vector3.ZERO
var _moon_k := 0.0
var _late := 0.0
var _dim := 1.0
var _sky_node: MeshInstance3D
var _shafts: Array[MeshInstance3D] = []
var _zones: Array = []
var _shake := Vector2.ZERO
var _shake_t := 0.0
var _last_x := 0.0


static func load_props(set_name: String) -> Dictionary:
	var out := {}
	var path := "res://assets/props/%s.glb" % set_name
	if not ResourceLoader.exists(path):
		return out
	var root: Node = (load(path) as PackedScene).instantiate()
	for n in root.find_children("*", "MeshInstance3D", true, false):
		out[String(n.name)] = (n as MeshInstance3D).mesh
	root.free()
	return out


## Material for anything baked: two light atlases, shared material sheets.
static func scrap_material(key: Texture2D, neon: Texture2D, grow: float, printed := false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/print.gdshader" if printed else "res://shaders/scrap.gdshader")
	m.set_shader_parameter("mat_a", load("res://assets/tex/mat_a.webp"))
	m.set_shader_parameter("mat_d", load("res://assets/tex/mat_d.webp"))
	m.set_shader_parameter("decals", load("res://assets/tex/decals.webp"))
	m.set_shader_parameter("light_key", key)
	m.set_shader_parameter("light_neon", neon)
	m.set_shader_parameter("grow", grow)
	return m


static func glow_material(grow: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/glow.gdshader")
	m.set_shader_parameter("grow", grow)
	return m


func _init() -> void:
	cam = Camera3D.new()
	cam.fov = FOV
	cam.near = 2.0
	cam.far = 2400.0
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	add_child(cam)
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.glow_enabled = true
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.glow_intensity = 0.85
	env.glow_strength = 1.0
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 0.82
	env.glow_hdr_scale = 1.6
	for i in 7:
		env.set_glow_level(i, [0.0, 0.9, 1.0, 0.9, 0.7, 0.4, 0.0][i])
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)


func setup(world_index: int, at_x := 0.0) -> void:
	world = world_index
	from_x = at_x
	look = Looks.get_look(world_index, at_x)
	var def := Worlds.at(world_index, at_x)
	terrain = Terrain.new(def)
	length = float(def.length)
	_zones = look.zones
	_sky_node = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	_sky_node.mesh = q
	_sky_node.position = Vector3(0, 0, -2300.0)
	_sky_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sky = ShaderMaterial.new()
	sky.shader = load("res://shaders/sky.gdshader")
	sky.set_shader_parameter("fibre", load("res://assets/tex/fibre.png"))
	_sky_node.material_override = sky
	cam.add_child(_sky_node)
	for a: Array in SHAFTS:
		var n := MeshInstance3D.new()
		n.mesh = q
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/shaft.gdshader")
		m.set_shader_parameter("strength", a[1])
		m.set_shader_parameter("wide", a[2])
		m.set_shader_parameter("seed", a[3])
		n.material_override = m
		n.position.z = a[0]
		add_child(n)
		_shafts.append(n)
	city = City.new()
	add_child(city)
	city.setup(world_index, look, terrain)
	if look.has("water"):
		water = (load("res://scripts/world/water.gd") as GDScript).new()
		add_child(water)
		water.setup(look.water, terrain)
	traffic = Traffic.new()
	add_child(traffic)
	traffic.setup(look, terrain, int(def.seed))
	traffic.water = water
	skyline = Skyline.new()
	add_child(skyline)
	moon = Moon.new()
	add_child(moon)
	moon.capped = Game.d.album.has("sun")
	moon_doze = [1.0, 0.95, 0.9, 0.82, 0.74, 0.62, 0.12][mini(world_index, 6)] if not Game.d.finished else 0.1
	apply_zone(0.0)
	skyline.setup(city, look, world_index)


func half_width_at(z: float) -> float:
	return (view.z - z) * HALF * aspect


## The Moon keeps its corner of the sky and grows with every district. On the last road the painted one turns into the
## real one, hanging behind the gate.
func _show_moon(dt: float) -> void:
	var f := clampf(view.x / length if length < 1e6 else 0.5, 0.0, 1.0)
	var w := float(mini(world, 5)) + f
	var r := [0.165, 0.20, 0.24, 0.29, 0.35, 0.43, 0.56][int(w)] as float
	r = lerpf(r, [0.20, 0.24, 0.29, 0.35, 0.43, 0.56, 0.56][int(w)], fposmod(w, 1.0))
	r *= 1.0 + 0.12 * clampf(plane_at.y / 60.0, 0.0, 1.0)
	var wide := clampf((aspect - 0.6) / 1.0, 0.0, 1.0)
	var at := Vector2(lerpf(0.42, 0.62 - 0.05 * f, wide), 0.40 + 0.28 * tan(pitch) / HALF)
	var far := 2100.0
	if world == 5:
		var goal := cam.global_transform.affine_inverse() * Vector3(length + 70.0, 62.0, -60.0)
		var d := maxf(-goal.z, 1.0)
		var there := Vector2(goal.x / (d * HALF * aspect), goal.y / (d * HALF))
		var k := smoothstep(9.0, 1.3, there.x / at.x)
		at = Vector2(minf(at.x, there.x), lerpf(at.y, there.y, k))
		r = lerpf(r, 50.0 / (d * HALF), k)
		far = exp(lerpf(log(far), log(d), k))
	if moon_view != Vector3.ZERO or _moon_k > 0.0:
		_moon_k = move_toward(_moon_k, 1.0 if moon_view != Vector3.ZERO else 0.0, dt * 0.8)
		if moon_view != Vector3.ZERO:
			_moon_v = moon_view
		var u := smoothstep(0.0, 1.0, _moon_k)
		at = at.lerp(Vector2(_moon_v.x, _moon_v.y), u)
		r = lerpf(r, _moon_v.z, u)
		if moon_near > 0.0:
			far = exp(lerpf(log(far), log(moon_near), clampf(u * 1.6 - 0.6, 0.0, 1.0)))
	if hem < 1e6:                                     # behind the scenes one sees that it hangs on a string
		var y := cam.unproject_position(Vector3(cam.position.x, hem, -12.0)).y / maxf(get_viewport().get_visible_rect().size.y, 1.0)
		at.y = minf(at.y, 1.0 - 2.0 * y - 0.07 - r)
	moon_top = at + Vector2(0, r * 0.985)
	moon.hang(cam, aspect, at, r, far)
	var p := cam.unproject_position(Vector3(plane_at.x, plane_at.y, 0.0))
	var s := get_viewport().get_visible_rect().size
	var to := Vector2(p.x / s.x * 2.0 - 1.0, 1.0 - p.y / s.y * 2.0) - at
	moon.gaze = to / maxf(to.length(), 0.6) if watch_letter else moon.gaze
	moon.doze = moon_doze * (1.0 - 0.55 * smoothstep(0.55, 0.9, wonder))
	moon.tick(dt)
	sky.set_shader_parameter("moon", at)
	sky.set_shader_parameter("moon_size", r)
	for n in _shafts:                                 # no dust in front of the Moon
		(n.material_override as ShaderMaterial).set_shader_parameter("moon", Vector4(at.x, at.y, r, aspect))


## Take the Moon to its title place without the slow glide.
func moon_now(v: Vector3) -> void:
	_late = late
	_dim = dim
	moon_view = v
	_moon_v = v
	_moon_k = 1.0


## Bump the camera. 1 is a proper thump.
func shake(v: float) -> void:
	_shake_t = maxf(_shake_t, v)


## Look at x, y from dist away.
func show_view(x: float, y: float, dist: float, dt: float, tilt := 0.0) -> void:
	now += dt
	view = Vector3(x, y, dist)
	pitch = tilt
	var vp := get_viewport()
	if vp:
		var s := vp.get_visible_rect().size
		aspect = s.x / maxf(s.y, 1.0)
	_shake_t = maxf(_shake_t - dt * 2.6, 0.0)
	var k := _shake_t * _shake_t * dist * 0.012
	_shake = Vector2(sin(now * 71.0) + sin(now * 53.0), cos(now * 63.0) + sin(now * 47.0)) * 0.5 * k
	cam.position = Vector3(x + _shake.x, y + _shake.y + dist * sin(tilt), dist * cos(tilt))
	cam.rotation = Vector3(-tilt, 0, _shake.x * 0.002)
	# the city runs ahead of the view, and catches up when you stop
	var edge := x + half_width_at(-40.0) + 12.0
	if front < x - 500.0 or x < _last_x - 80.0:
		front = edge + 30.0
	else:
		front = maxf(front, minf(edge - 8.0, front + dt * maxf(46.0, (edge - front) * 1.6)))
		if front >= edge - 9.0:
			front = minf(front + dt * 30.0, edge + 60.0)
	_last_x = x
	_late = move_toward(_late, late, dt * 0.45)
	_dim = lerpf(_dim, dim, 1.0 - exp(-dt * 2.5))
	var f := clampf(x / length if length < 1e6 else fposmod(x, Looks.STRETCH) / Looks.STRETCH, 0.0, 1.0)
	apply_zone(lerpf(f, 1.0, smoothstep(0.0, 1.0, _late)))
	city.show_view(x, half_width_at, dt)
	traffic.beat = beat
	traffic.letter = plane_at
	traffic.show_view(x, half_width_at, dt)
	for i in traffic.on_road.size():
		city.pavement.blow(traffic.on_road[i], 1.0, 3.0, traffic.draught[i])
	if water:
		water.show_view(x, half_width_at, dt)
	skyline.show_view(x, half_width_at)
	var hw := dist * HALF * aspect
	for n in _shafts:                                 # always a little bigger than the picture at their depth
		var z := n.position.z
		n.position = Vector3(x, y + z * tan(tilt), z)
		n.scale = Vector3((dist - z) * HALF * aspect * 2.4, (dist - z) * HALF * 3.2, 1.0)
	_sky_node.scale = Vector3(2300.0 * HALF * aspect * 2.04, 2300.0 * HALF * 2.04, 1.0)
	RenderingServer.global_shader_parameter_set("g_time", now)
	RenderingServer.global_shader_parameter_set("g_cam", Vector4(x, y, hw, dist * cos(tilt)))
	RenderingServer.global_shader_parameter_set("g_plane", Vector4(plane_at.x, plane_at.y, hush, wonder))
	RenderingServer.global_shader_parameter_set("g_beat", beat)
	sky.set_shader_parameter("aspect", aspect)
	sky.set_shader_parameter("horizon", tan(tilt) / HALF - 0.10)
	_show_moon(dt)


## Light for a place in the world, blended between the zones of the look.
func apply_zone(f: float) -> void:
	var a: Dictionary = _zones[0]
	var b: Dictionary = a
	var t := 0.0
	for i in _zones.size() - 1:
		if f >= float(_zones[i].at):
			a = _zones[i]
			b = _zones[i + 1]
			t = smoothstep(0.0, 1.0, clampf((f - float(a.at)) / maxf(float(b.at) - float(a.at), 1e-4), 0.0, 1.0))
	var mixc := func(k: String) -> Color:
		return (a[k] as Color).lerp(b[k], t)
	var mixf := func(k: String) -> float:
		return lerpf(a[k], b[k], t)
	var lit := 1.0 - 0.86 * out
	for k: String in ["top", "mid", "low", "cloud"]:
		var c: Color = mixc.call(k)
		sky.set_shader_parameter(k, Color(c.r * lit, c.g * lit, c.b * lit, c.a))
	sky.set_shader_parameter("stars", mixf.call("stars"))
	if studio:
		return
	var lin := func(c: Color, m: float) -> Vector4:
		var l := c.srgb_to_linear()
		return Vector4(l.r * m, l.g * m, l.b * m, m)
	var g := RenderingServer.global_shader_parameter_set
	g.call("g_key", lin.call(mixc.call("key"), mixf.call("key_m") * _dim * (1.0 - 0.97 * out)))
	g.call("g_sky", lin.call(mixc.call("amb"), mixf.call("amb_m") * _dim * (1.0 - 0.88 * out)))
	g.call("g_street", lin.call(mixc.call("street"), mixf.call("street_m") * _dim))
	var fg: Vector4 = lin.call(mixc.call("fog"), lit * lit)
	fg.w = mixf.call("fog_a")
	var f2: Vector4 = lin.call(mixc.call("fog2"), lit * lit)
	f2.w = mixf.call("fog_h")
	g.call("g_fog", fg)
	g.call("g_fog2", f2)
	g.call("g_fog_k", Vector4(view.z + mixf.call("fog_start"), 1.0 / mixf.call("fog_range"), mixf.call("neon"), front))
