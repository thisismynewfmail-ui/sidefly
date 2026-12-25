class_name SetKit
extends RefCounted
## Single pieces of a baked set, for actors that are not part of a tower: robots, gates, cranes, residents.

static var _sets := {}

var meshes := {}
var still: Array = []                 ## board, glow, print
var drop: Array = []


static func get_set(id: String) -> SetKit:
	if not _sets.has(id):
		var k := SetKit.new()
		k.meshes = Stage.load_props(id)
		if not k.meshes.is_empty():
			var key: Texture2D = load("res://assets/props/%s_key.webp" % id)
			var neon: Texture2D = load("res://assets/props/%s_neon.webp" % id)
			k.still = [Stage.scrap_material(key, neon, 0.0), Stage.glow_material(0.0), Stage.scrap_material(key, neon, 0.0, true)]
			k.drop = [Stage.scrap_material(key, neon, 1.0), Stage.glow_material(1.0), Stage.scrap_material(key, neon, 1.0, true)]
			for m: Array in [k.still, k.drop]:
				(m[1] as ShaderMaterial).render_priority = 30
				(m[2] as ShaderMaterial).render_priority = 10
		elif not Parcels.here(id.trim_suffix("_x").trim_suffix("_v")):
			return k                                    # still on its way, ask again later
		_sets[id] = k
	return _sets[id]


func has(id: String) -> bool:
	return meshes.has(id)


## Materials of its own for something that is dimmed, dyed or put to sleep.
func own(params: Dictionary) -> Array:
	var out := []
	for m: ShaderMaterial in still:
		var c: ShaderMaterial = m.duplicate()
		for k: String in params:
			c.set_shader_parameter(k, params[k])
		out.append(c)
	return out


## A node with the piece, its prints and its light. dropping: it falls into place when the city reaches it.
func piece(id: String, dropping := false, mats: Array = []) -> Node3D:
	var root := Node3D.new()
	if mats.is_empty():
		mats = drop if dropping else still
	var i := 0
	for tail: String in ["", "__glow", "__print"]:
		var m: Mesh = meshes.get(id + tail)
		if m:
			var n := MeshInstance3D.new()
			n.mesh = m
			n.material_override = mats[i]
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if dropping:
				n.extra_cull_margin = 80.0
			root.add_child(n)
		i += 1
	return root
