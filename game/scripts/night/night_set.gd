class_name NightSet
extends RefCounted
## One baked set of the night shift (assets/night, art/bake_night.py): its meshes, the materials they are drawn with, and what a
## staple that hits them hits.

const DIR := "res://assets/night/"

static var _sets := {}
static var _mats: Array[ShaderMaterial] = []          ## every material in use: they all get the same light
static var _told := {}                                 ## and what they have been told so far, for those who come later

var id := ""
var meshes := {}
var mats: Array[ShaderMaterial] = []                  ## board, glow, print
var data := {}
var _tris := {}


static func has_set(id_: String) -> bool:
	return ResourceLoader.exists(DIR + id_ + ".glb")


## place: walls and floors with light of their own. Everything else takes its light from the probes.
static func get_set(id_: String, place := false) -> NightSet:
	if not _sets.has(id_):
		var s := NightSet.new()
		s.id = id_
		if has_set(id_):
			var root: Node = (load(DIR + id_ + ".glb") as PackedScene).instantiate()
			for n in root.find_children("*", "MeshInstance3D", true, false):
				s.meshes[String(n.name)] = (n as MeshInstance3D).mesh
			root.free()
			var key: Texture2D = load(DIR + id_ + "_key.webp") if ResourceLoader.exists(DIR + id_ + "_key.webp") else null
			var neon: Texture2D = load(DIR + id_ + "_neon.webp") if ResourceLoader.exists(DIR + id_ + "_neon.webp") else null
			s.mats = s.make(place, key, neon)
		if FileAccess.file_exists(DIR + id_ + ".json"):
			var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + id_ + ".json"))
			if j is Dictionary:
				s.data = j
		_sets[id_] = s
	return _sets[id_]


## The rooms of the other stage are let go: they are a quarter of all pictures in memory.
static func drop(ids: Array) -> void:
	for id_: String in ids:
		for name_: String in [id_, id_ + "_x"]:
			if _sets.has(name_):
				for m in (_sets[name_] as NightSet).mats:
					_mats.erase(m)
				_sets.erase(name_)


## Everything the night shift holds on to is let go.
static func drop_all() -> void:
	_sets.clear()
	_mats.clear()
	_told.clear()


func make(place: bool, key: Texture2D, neon: Texture2D) -> Array[ShaderMaterial]:
	var out: Array[ShaderMaterial] = []
	var kind := "place" if place else "cast"
	for file: String in [kind, "glow", kind + "_print"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/night/%s.gdshader" % file)
		if file != "glow":
			m.set_shader_parameter("mat_a", load("res://assets/tex/mat_a.webp"))
			m.set_shader_parameter("mat_d", load("res://assets/tex/mat_d.webp"))
			var own_sheet := DIR + id.trim_suffix("_x") + "_prints.webp"
			m.set_shader_parameter("decals", load(own_sheet if ResourceLoader.exists(own_sheet) else "res://assets/tex/decals.webp"))
			m.set_shader_parameter("light_key", key)
			m.set_shader_parameter("light_neon", neon)
		for k: String in _told:
			m.set_shader_parameter(k, _told[k])
		_mats.append(m)
		out.append(m)
	out[1].render_priority = 30
	out[2].render_priority = 10
	return out


## Materials of its own for something that has to look different: brighter tubes, other lids.
func own(params := {}) -> Array[ShaderMaterial]:
	var out: Array[ShaderMaterial] = []
	for m in mats:
		var c: ShaderMaterial = m.duplicate()
		for k: String in params:
			c.set_shader_parameter(k, params[k])
		_mats.append(c)
		out.append(c)
	return out


## A material from elsewhere that wants the same light as all the others.
static func adopt(m: ShaderMaterial) -> void:
	for k: String in _told:
		m.set_shader_parameter(k, _told[k])
	_mats.append(m)


## For every material there is, and every one there will be.
static func tell(param: String, value: Variant) -> void:
	_told[param] = value
	for m in _mats:
		m.set_shader_parameter(param, value)


func has(piece_id: String) -> bool:
	return meshes.has(piece_id)


## A node with the piece, its light and its prints.
func piece(piece_id: String, with: Array[ShaderMaterial] = []) -> Node3D:
	var root := Node3D.new()
	root.name = piece_id
	if with.is_empty():
		with = mats
	var i := 0
	for tail: String in ["", "__glow", "__print"]:
		var m: Mesh = meshes.get(piece_id + tail)
		if m:
			var n := MeshInstance3D.new()
			n.mesh = m
			n.material_override = with[i]
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			root.add_child(n)
		i += 1
	return root


## The very triangles one sees, for staples. Worked out once.
func hull(piece_id: String) -> Hull:
	if not _tris.has(piece_id):
		_tris[piece_id] = Hull.new(meshes.get(piece_id)) if meshes.has(piece_id) else null
	return _tris[piece_id]


class Hull:
	var mesh := TriangleMesh.new()
	var box := AABB()
	var _from := PackedInt32Array()                   ## first triangle of every surface
	var _ix: Array[PackedInt32Array] = []
	var _ink: Array[PackedColorArray] = []

	func _init(m: Mesh) -> void:
		mesh.create_from_faces(m.get_faces())
		box = m.get_aabb()
		var n := 0
		for s in m.get_surface_count():
			var a := m.surface_get_arrays(s)
			_from.append(n)
			_ix.append(a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] else PackedInt32Array())
			_ink.append(a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] else PackedColorArray())
			n += (_ix[-1].size() if not _ix[-1].is_empty() else (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()) / 3

	## {position, normal, face_index} or nothing. Everything in the piece's own space.
	func hit(from: Vector3, to: Vector3) -> Dictionary:
		if not box.grow(0.01).intersects_segment(from, to):
			return {}
		return mesh.intersect_segment(from, to)

	## Colour and material number of a triangle.
	func paint(face: int) -> Color:
		for s in range(_from.size() - 1, -1, -1):
			if face >= _from[s]:
				var i := (face - _from[s]) * 3
				if not _ix[s].is_empty():
					i = _ix[s][i]
				return _ink[s][i] if i < _ink[s].size() else Color(0.7, 0.6, 0.4, 0.0)
		return Color(0.7, 0.6, 0.4, 0.0)
