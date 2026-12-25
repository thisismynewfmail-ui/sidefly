class_name ItemKit
extends RefCounted
## Meshes and materials for small things (assets/props/items.glb), loaded once and shared.

static var _meshes := {}
static var _mats := {}


static func mesh(id: String) -> Mesh:
	if _meshes.is_empty():
		_meshes = Stage.load_props("items")
	return _meshes.get(id)


static func has(id: String) -> bool:
	return mesh(id) != null


## mode: "still" sits where its node is, "coin" turns and bobs in the shader.
static func material(mode := "still", printed := false) -> ShaderMaterial:
	var k := mode + ("p" if printed else "")
	if not _mats.has(k):
		var m := Stage.scrap_material(null, null, 3.0 if mode == "coin" else 0.0, printed)
		m.set_shader_parameter("haze", 0.0)
		m.set_shader_parameter("lift", 1.0)
		if printed:
			m.render_priority = 12
		_mats[k] = m
	return _mats[k]


## Paper cranes by the dozen: the shader beats their wings.
static func flock() -> ShaderMaterial:
	if not _mats.has("flock"):
		var m: ShaderMaterial = material().duplicate()
		m.set_shader_parameter("flap", 1.0)
		_mats["flock"] = m
	return _mats["flock"]


static func glow(mode := "still") -> ShaderMaterial:
	var k := mode + "g"
	if not _mats.has(k):
		var m := Stage.glow_material(3.0 if mode == "coin" else 0.0)
		m.render_priority = 32
		_mats[k] = m
	return _mats[k]


## A node showing one item, with its prints and its light. tint colours the whole thing.
static func node(id: String, tint := Color.WHITE) -> Node3D:
	var root := Node3D.new()
	for pair: Array in [[id, material()], [id + "__print", material("still", true)], [id + "__glow", glow()]]:
		var m := mesh(pair[0])
		if m == null:
			continue
		var n := MeshInstance3D.new()
		n.mesh = m
		var mt: ShaderMaterial = pair[1]
		if tint != Color.WHITE:
			mt = mt.duplicate()
			mt.set_shader_parameter("dye", tint)
		n.material_override = mt
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(n)
	return root
