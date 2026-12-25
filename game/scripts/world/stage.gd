class_name Stage
extends Node3D
## The diorama. Give it a world and a view, and it draws the page, the scenery and the sky around the camera.

const FOV := 30.0
const HALF := 0.26794919          ## tan(FOV / 2)
const SKY_Z := -190.0

static var _patterns: TextureLayered
static var _fibre: Texture2D

var world := 0
var look: Dictionary
var terrain: Terrain
var length := 1000.0
var view := Vector3(0, 5, 28)     ## camera x, y and distance to the play plane
var aspect := 1.7778
var time := 0.0
var wind := 0.3
var night := 0.0

var cam: Camera3D
var shadow_material: ShaderMaterial
var scatter: Scatter
var _flats: Array[Dictionary] = []
var _strips: Array[Dictionary] = []
var _ground: MeshInstance3D
var _block: MeshInstance3D
var _sky: MeshInstance3D
var _sky_mat: ShaderMaterial
var _meshes := {}
var _light: Texture2D
var _prop_mats := {}
var _shake := Vector2.ZERO
var _last_x := 0.0
var _pace := 0.0                  ## how fast the view travels, smoothed
var _zone_cache := {}


static func patterns() -> TextureLayered:
	if _patterns == null:
		_patterns = load("res://assets/tex/patterns.webp")
	return _patterns


static func fibre() -> Texture2D:
	if _fibre == null:
		_fibre = load("res://assets/tex/fibre.png")
	return _fibre


## Meshes of a baked prop set, by name.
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


static func set_light(set_name: String) -> Texture2D:
	return load("res://assets/props/%s_light.webp" % set_name)


func _init() -> void:
	cam = Camera3D.new()
	cam.fov = FOV
	cam.near = 0.5
	cam.far = 420.0
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	add_child(cam)


func setup(world_index: int, world_length := -1.0) -> void:
	world = world_index
	var def := Worlds.get_def(world_index)
	look = Looks.get_look(world_index)
	terrain = Terrain.new(def)
	length = def.length if world_length < 0.0 else world_length
	for c in get_children():
		if c != cam:
			c.queue_free()
	_flats.clear()
	_strips.clear()
	_prop_mats.clear()
	_meshes = load_props(look.props)
	_light = set_light(look.props)
	shadow_material = ShaderMaterial.new()
	shadow_material.shader = preload("res://shaders/shadow.gdshader")
	shadow_material.render_priority = -70
	_page(shadow_material)
	_build_sky()
	for i in look.flats.size():
		_flats.append(_build_flat(look.flats[i], -95 + i, false))
	_build_ground()
	for i in look.strips.size():
		var d: Dictionary = look.strips[i]
		_strips.append(_build_flat(d, -60 + i if d.z < 0.0 else 20 + i, true))
	scatter = Scatter.new()
	add_child(scatter)
	scatter.setup(self, look, def.seed, _meshes)


func _page(m: ShaderMaterial) -> void:
	m.set_shader_parameter("page_t", Vector4(terrain.a1, terrain.k1, terrain.a2, terrain.k2))
	m.set_shader_parameter("page_p", Vector4(terrain.p1, terrain.p2, terrain.length, 1.0 if terrain.water else 0.0))
	m.set_shader_parameter("patterns", patterns())
	m.set_shader_parameter("fibre", fibre())


func _quad(m: ShaderMaterial) -> MeshInstance3D:
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	var inst := MeshInstance3D.new()
	inst.mesh = q
	inst.material_override = m
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.extra_cull_margin = 1000.0
	add_child(inst)
	return inst


func _build_flat(d: Dictionary, priority: int, on_page: bool) -> Dictionary:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/flat.gdshader")
	m.render_priority = priority
	_page(m)
	var w: Array = d.get("w", [0.0, 50.0, 0.0, 20.0, 0.0, 9.0])
	var s := float(d.z) * 0.37
	var hill := {"w1": Vector4(w[0], TAU / w[1], w[2], TAU / w[3]), "w2": Vector4(w[4], TAU / w[5], fmod(absf(s) * 1.7, TAU), fmod(absf(s) * 3.1, TAU)), "w3": fmod(absf(s) * 5.3, TAU)}
	for k: String in hill:
		m.set_shader_parameter(k, hill[k])
	var cell: Array = d.get("cell", [6.0, 1.0, 3.0, 1.0])
	m.set_shader_parameter("profile", d.get("kind", 0))
	m.set_shader_parameter("base_y", d.get("base", 0.0))
	m.set_shader_parameter("cell", Vector4(cell[0], cell[1], cell[2], cell[3]))
	m.set_shader_parameter("on_page", 1.0 if on_page else 0.0)
	m.set_shader_parameter("col_top", Color(d.top))
	m.set_shader_parameter("col_low", Color(d.low))
	m.set_shader_parameter("col_core", Color(d.get("edge", "fffcf4")))
	for k: String in ["drift", "bob", "grad", "core", "core_style", "tear", "shadow", "shadow_a", "pat", "pat_size", "pat_a", "folds", "fold_w", "windows", "fibre_size", "alpha"]:
		if d.has(k):
			m.set_shader_parameter(k, d[k])
	if not d.has("fibre_size"):
		m.set_shader_parameter("fibre_size", clampf(-float(d.z) * 0.12, 1.8, 14.0))
	# how high this sheet reaches: the quad only covers what it must
	var top: float
	if int(d.get("kind", 0)) == Looks.HILLS:
		top = float(d.get("base", 0.0)) + float(w[0]) + float(w[2]) + float(w[4])
	else:
		top = float(d.get("base", 0.0)) + float(cell[2]) * 1.3
		if int(d.kind) == Looks.WAVES:
			top = float(d.get("base", 0.0)) + float(cell[1]) + 0.2
	return {"node": _quad(m), "mat": m, "z": float(d.z), "top": top + float(d.get("shadow", 0.8)) * 4.0 + float(d.get("bob", 0.0)), "low": d.get("low_y", -60.0), "on_page": on_page,
		"w1": hill.w1, "w2": hill.w2, "w3": hill.w3, "base": float(d.get("base", 0.0)), "hill": int(d.get("kind", 0)) == Looks.HILLS, "drift": float(d.get("drift", 0.0))}


## Height of a hill sheet, for props standing on it. Same formula as flat.gdshader, profile 0.
func flat_height(i: int, x: float) -> float:
	if i >= _flats.size():
		return 0.0
	var f := _flats[i]
	if not f.hill:
		return f.base
	var a: Vector4 = f.w1
	var b: Vector4 = f.w2
	return f.base + a.x * sin(x * a.y + b.z) + a.z * sin(x * a.w + b.w) + b.x * sin(x * b.y + f.w3)


func _build_sky() -> void:
	_sky_mat = ShaderMaterial.new()
	_sky_mat.shader = preload("res://shaders/sky.gdshader")
	_sky_mat.set_shader_parameter("patterns", patterns())
	_sky_mat.set_shader_parameter("fibre", fibre())
	var s: Dictionary = look.get("sky", {})
	for k: String in s:
		_sky_mat.set_shader_parameter(k, s[k])
	_sky = _quad(_sky_mat)


func _build_ground() -> void:
	var g: Dictionary = look.ground
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/ground.gdshader")
	_page(m)
	m.set_shader_parameter("col_near", Color(g.near))
	m.set_shader_parameter("col_far", Color(g.far))
	m.set_shader_parameter("col_mark", Color(g.mark))
	m.set_shader_parameter("style", g.style)
	m.set_shader_parameter("pat", g.get("pat", 0))
	m.set_shader_parameter("pat_a", g.get("pat_a", 1.0))
	var pm := PlaneMesh.new()
	pm.size = Vector2(2, 2)
	pm.subdivide_width = 180
	pm.subdivide_depth = 1
	_ground = MeshInstance3D.new()
	_ground.mesh = pm
	_ground.material_override = m
	_ground.extra_cull_margin = 1000.0
	add_child(_ground)

	var b: Dictionary = look.block
	var bm := ShaderMaterial.new()
	bm.shader = preload("res://shaders/block.gdshader")
	bm.render_priority = 40
	_page(bm)
	bm.set_shader_parameter("col_top", Color(b.top))
	bm.set_shader_parameter("col_page", Color(b.page))
	bm.set_shader_parameter("col_ink", Color(b.ink))
	_block = _quad(bm)


## Material for a kind of prop, with the way it moves.
func prop_material(n: String) -> ShaderMaterial:
	if _prop_mats.has(n):
		return _prop_mats[n]
	var m := make_prop_material(_light, look.movers.get(n, {}))
	_prop_mats[n] = m
	return m


static func make_prop_material(light: Texture2D, how := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/prop.gdshader")
	m.set_shader_parameter("light", light)
	m.set_shader_parameter("patterns", patterns())
	m.set_shader_parameter("fibre", fibre())
	for k: String in how:
		m.set_shader_parameter(k, how[k])
	return m


func prop_mesh(n: String) -> Mesh:
	return _meshes.get(n)


## One prop on its own, for set pieces.
func prop_node(n: String, how := {}) -> MeshInstance3D:
	var inst := MeshInstance3D.new()
	inst.mesh = _meshes.get(n)
	inst.material_override = make_prop_material(_light, look.movers.get(n, {}).merged(how, true)) if not how.is_empty() else prop_material(n)
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.extra_cull_margin = 20.0
	return inst


func half_width_at(z: float) -> float:
	return (view.z - z) * HALF * aspect


func zone_at(x: float) -> Dictionary:
	var u := x / length
	var best: Dictionary = look.zones[0]
	for z: Dictionary in look.zones:
		if u >= float(z.at):
			best = z
	return best


## Light and sky blend between zones over a good stretch, so it feels like time passing.
func _mood(x: float) -> void:
	var zones: Array = look.zones
	var u := x / length
	var i := 0
	while i + 1 < zones.size() and u >= float(zones[i + 1].at):
		i += 1
	var a: Dictionary = zones[i]
	var b: Dictionary = zones[mini(i + 1, zones.size() - 1)]
	var span: float = maxf(float(b.at) - float(a.at), 1e-4)
	var k := smoothstep(0.35, 1.0, (u - float(a.at)) / span) if i + 1 < zones.size() else 0.0
	var mix_c := func(p: String, q: String) -> Color: return Color(p).lerp(Color(q), k)
	_sky_mat.set_shader_parameter("col_top", mix_c.call(a.sky[0], b.sky[0]))
	_sky_mat.set_shader_parameter("col_mid", mix_c.call(a.sky[1], b.sky[1]))
	_sky_mat.set_shader_parameter("col_low", mix_c.call(a.sky[2], b.sky[2]))
	_sky_mat.set_shader_parameter("col_sun", mix_c.call(a.sun, b.sun))
	var fog: Color = (mix_c.call(a.fog, b.fog) as Color).srgb_to_linear()
	var li: Color = (mix_c.call(a.light, b.light) as Color).srgb_to_linear()
	night = lerpf(a.get("night", 0.0), b.get("night", 0.0), k)
	RenderingServer.global_shader_parameter_set("g_fog", Vector4(fog.r, fog.g, fog.b, lerpf(a.fog_a, b.fog_a, k)))
	RenderingServer.global_shader_parameter_set("g_fog_k", Vector4(look.get("fog_start", 34.0), 1.0 / float(look.get("fog_range", 125.0)), 0.0, night))
	RenderingServer.global_shader_parameter_set("g_sun", Vector4(li.r, li.g, li.b, look.get("shadow_strength", 1.0)))


func shake(v: Vector2) -> void:
	_shake = v


## Draw the world around (x, y) from this far away.
func show_view(x: float, y: float, d: float, dt: float) -> void:
	view = Vector3(x, y, d)
	time += dt
	if dt > 0.0:
		var v := (x - _last_x) / dt if absf(x - _last_x) < 60.0 else 0.0
		_pace = lerpf(_pace, v, 1.0 - exp(-dt * 2.2))
	_last_x = x
	var size := get_viewport().get_visible_rect().size
	aspect = size.x / maxf(size.y, 1.0)
	cam.position = Vector3(x + _shake.x, y + _shake.y, d)
	var hh := d * HALF
	RenderingServer.global_shader_parameter_set("g_time", time)
	RenderingServer.global_shader_parameter_set("g_cam", Vector4(x, y, hh * aspect, d))
	RenderingServer.global_shader_parameter_set("g_wind", Vector4(wind * (0.7 + 0.3 * sin(time * 0.31)), 0.3, 1.42 - 0.40 * smoothstep(1.0, 9.0, _pace), 0))
	_mood(x)

	var sd := d - SKY_Z
	_sky.position = Vector3(cam.position.x, cam.position.y, SKY_Z)
	_sky.scale = Vector3(sd * HALF * aspect * 1.02, sd * HALF * 1.02, 1)
	_sky_mat.set_shader_parameter("aspect", aspect)
	_sky_mat.set_shader_parameter("horizon", clampf(-y / (sd * HALF) * 1.0 - 0.02, -1.4, 0.2))

	for f in _flats:
		_fit(f, 0.0)
	var ground_top := _ground_range(hh * aspect * 1.4)
	for f in _strips:
		_fit(f, ground_top)
	var front := 3.2
	var hw := half_width_at(front) * 1.04
	var z_mid := (front - 13.5) * 0.5
	var hw_far := half_width_at(-13.5) * 1.04
	_ground.position = Vector3(snappedf(x, 0.5), 0, z_mid)
	_ground.scale = Vector3(hw_far, 1, (front + 13.5) * 0.5)
	var bottom := y - (d - front) * HALF - 0.6
	var top := ground_top + 0.6
	_block.visible = top > bottom
	_block.position = Vector3(x, (top + bottom) * 0.5, front)
	_block.scale = Vector3(hw, maxf((top - bottom) * 0.5, 0.01), 1)
	_ground.visible = _block.visible or y - (d + 13.5) * HALF < ground_top + 1.0
	scatter.refresh()


func _ground_range(hw: float) -> float:
	var top := -1e9
	for i in 25:
		top = maxf(top, terrain.height(view.x - hw + hw * i / 12.0, time))
	return top


func _fit(f: Dictionary, lift: float) -> void:
	var node: MeshInstance3D = f.node
	var z: float = f.z
	var dd := view.z - z
	var hh := dd * HALF
	var top: float = minf(f.top + (lift if f.on_page else 0.0), view.y + hh)
	var bottom := maxf(view.y - hh - 0.5, float(f.low))
	if f.on_page:
		bottom = maxf(bottom, lift - 4.0 * terrain.a1 - 1.5)
	node.visible = top > bottom
	if node.visible:
		node.position = Vector3(view.x, (top + bottom) * 0.5, z)
		node.scale = Vector3(hh * aspect * 1.03, (top - bottom) * 0.5, 1)


func set_ruler(zero: float, step := 1.0, a := 1.0) -> void:
	var m := _block.material_override as ShaderMaterial
	m.set_shader_parameter("zero", zero)
	m.set_shader_parameter("tick_step", step)
	m.set_shader_parameter("tick_a", a)
