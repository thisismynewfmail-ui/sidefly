class_name Scatter
extends Node3D
## Fills the page with props around the camera. Everything is decided by the world seed and the position, so a
## place looks the same each time you pass it. One MultiMesh per kind of prop.

const CHUNK := 48.0

## name, z nearest, z farthest, gap between props, scale low, scale high, which flat it stands on (-1 = page)
const LANES := [
	["front", 2.5, 1.7, 0.9, 0.75, 1.05, -1],
	["verge", -2.0, -3.3, 0.7, 0.9, 1.2, -1],
	["yard", -4.8, -8.4, 1.8, 0.95, 1.2, -1],
	["hill1", -13.4, -15.0, 2.6, 1.05, 1.35, 4],
	["hill2", -26.6, -29.0, 3.6, 1.5, 2.0, 3],
]

var stage: Stage
var look: Dictionary
var seed_n := 0
var meshes := {}                ## name -> Mesh
var clear: Array[Vector2] = []  ## stretches kept free of tall props (set pieces stand there)
var _mm := {}                   ## name -> MultiMeshInstance3D
var _cache := {}                ## "lane:chunk" -> Array of [name, Transform3D, Color]
var _shown := {}
var _shadows: MultiMeshInstance3D


func setup(s: Stage, l: Dictionary, world_seed: int, prop_meshes: Dictionary) -> void:
	stage = s
	look = l
	seed_n = world_seed
	meshes = prop_meshes
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	q.orientation = PlaneMesh.FACE_Y
	_shadows = _make(q, stage.shadow_material)


func _make(mesh: Mesh, mat: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.use_colors = true           # without it, instances with custom data come out black in the GL renderer
	mm.mesh = mesh
	mm.instance_count = 0
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = mm
	inst.material_override = mat
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.custom_aabb = AABB(Vector3(-1e6, -1e4, -1e3), Vector3(2e6, 2e4, 2e3))
	add_child(inst)
	return inst


func refresh() -> void:
	var want := {}
	for i in LANES.size():
		var z: float = LANES[i][2]
		var hw := stage.half_width_at(z) * 1.12 + 6.0
		for c in range(floori((stage.view.x - hw) / CHUNK), floori((stage.view.x + hw) / CHUNK) + 1):
			want["%d:%d" % [i, c]] = Vector2i(i, c)
	var hw_sky := stage.half_width_at(-95.0) * 1.2
	for c in range(floori((stage.view.x - hw_sky) / CHUNK), floori((stage.view.x + hw_sky) / CHUNK) + 1):
		want["s:%d" % c] = Vector2i(-1, c)
	if want.keys() == _shown.keys():
		return
	_shown = want
	var lists := {}
	var shadows := []
	for key: String in want:
		if not _cache.has(key):
			var v: Vector2i = want[key]
			_cache[key] = _sky_chunk(v.y) if v.x < 0 else _lane_chunk(v.x, v.y)
		for e: Array in _cache[key]:
			if not lists.has(e[0]):
				lists[e[0]] = []
			lists[e[0]].append(e)
			if e.size() > 3:
				shadows.append(e[3])
	for n: String in _mm:
		if not lists.has(n):
			_mm[n].multimesh.visible_instance_count = 0
	for n: String in lists:
		if not _mm.has(n):
			_mm[n] = _make(meshes[n], stage.prop_material(n))
		_fill(_mm[n].multimesh, lists[n])
	_fill(_shadows.multimesh, shadows)


func _fill(mm: MultiMesh, list: Array) -> void:
	if mm.instance_count < list.size():
		mm.instance_count = list.size() + 12
	mm.visible_instance_count = list.size()
	for i in list.size():
		mm.set_instance_transform(i, list[i][1])
		mm.set_instance_color(i, Color.WHITE)
		mm.set_instance_custom_data(i, list[i][2])


func _pick(rng: RandomNumberGenerator, weights: Dictionary) -> String:
	var total := 0
	for k: String in weights:
		total += weights[k]
	var roll := rng.randi() % maxi(total, 1)
	for k: String in weights:
		roll -= weights[k]
		if roll < 0:
			return k
	return ""


func _blocked(x: float, w: float) -> bool:
	for c in clear:
		if x + w > c.x and x - w < c.y:
			return true
	return false


func _lane_chunk(i: int, c: int) -> Array:
	var lane: Array = LANES[i]
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([seed_n, i, c])
	var out := []
	var x := c * CHUNK + rng.randf() * float(lane[3])
	var end := (c + 1) * CHUNK
	while x < end:
		var zone: Dictionary = stage.zone_at(x + rng.randf_range(-14.0, 14.0))
		var weights: Dictionary = zone.get(lane[0], {})
		var n := _pick(rng, weights)
		var s := rng.randf_range(lane[4], lane[5])
		if n == "" or not meshes.has(n):
			x += float(lane[3]) * rng.randf_range(0.8, 2.2)
			continue
		var box: AABB = (meshes[n] as Mesh).get_aabb()
		var half := box.size.x * 0.5 * s
		var cx := x + half
		if cx + half > end:
			break
		x = cx + half + float(lane[3]) * rng.randf_range(0.35, 1.3)
		if i in [1, 2] and _blocked(cx, half):
			continue
		var z := rng.randf_range(lane[2], lane[1])
		var y := stage.flat_height(lane[6], cx) - 0.25 if lane[6] >= 0 else stage.terrain.height(cx)
		if lane[6] < 0:
			y -= 0.03
		var at := Vector3(cx - box.get_center().x * s, y, z)
		var b := Basis.from_euler(Vector3(0, rng.randf_range(-0.10, 0.10), 0)).scaled(Vector3(s, s, s))
		var e := [n, Transform3D(b, at), Color(rng.randf(), rng.randf(), 0, 0)]
		if lane[6] < 0 and box.size.y > 0.9:
			# sun from the upper left: the shadow falls to the right and away
			var r := maxf(half * 0.95, 0.35)
			e.append([null, Transform3D(Basis.from_scale(Vector3(r * 1.35, 1, clampf(r * 0.55, 0.3, 1.3))), Vector3(cx + r * 0.42, 0.03, z - 0.25)), Color(0.42, 0, 0, 0)])
		out.append(e)
		for part: Array in look.get("parts", {}).get(n, []):
			out.append([part[0], Transform3D(b, at + b * (part[1] as Vector3)), Color(rng.randf(), rng.randf(), rng.randf_range(-0.3, 0.3), 0)])
	return out


func _sky_chunk(c: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([seed_n, "sky", c])
	var out := []
	var lane: Dictionary = look.sky_lane
	for k in int(lane.get("count", 5)):
		var clouds: Dictionary = lane.clouds
		var n := _pick(rng, clouds)
		var z := -rng.randf_range(lane.get("near", 24.0), lane.get("far", 95.0))
		var s := rng.randf_range(0.9, 1.5) * (1.0 - z * 0.016) * float(lane.get("scale", 1.0))
		var y := rng.randf_range(lane.get("low", 11.0), lane.get("high", 85.0)) - z * 0.10
		out.append([n, Transform3D(Basis.from_scale(Vector3(s, s, s)), Vector3((c + rng.randf()) * CHUNK, y, z)), Color(rng.randf(), rng.randf(), 0, 0)])
	var extra: Dictionary = lane.get("extra", {})
	if not extra.is_empty() and rng.randf() < float(lane.get("extra_rate", 0.5)):
		var n := _pick(rng, extra)
		if meshes.has(n):
			var x := (c + rng.randf()) * CHUNK
			for k in rng.randi_range(2, 4):
				var z := -rng.randf_range(9.0, 24.0)
				out.append([n, Transform3D(Basis.from_scale(Vector3.ONE * rng.randf_range(0.8, 1.2)), Vector3(x + k * rng.randf_range(1.6, 3.0), rng.randf_range(9.0, 26.0), z)), Color(rng.randf(), rng.randf(), 0, 0)])
	return out
