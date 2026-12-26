class_name NightTroupe
extends Node3D
## Draws the movable pieces of one baked set. Every kind of piece is one draw call (three with light and prints), however many of
## them are about: begin(), put() everything there is right now, flush().

const ROOM := 8


class Pool:
	var mm: Array[MultiMesh] = []
	var nodes: Array[MultiMeshInstance3D] = []
	var ink: Array[Color] = []
	var data: Array[Color] = []
	var n := 0
	var cap := 0


var kit: NightSet
var mats: Array[ShaderMaterial] = []
var pools := {}
var _wide := AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))


func _init(set_: NightSet, with: Array[ShaderMaterial] = []) -> void:
	kit = set_
	mats = with if not with.is_empty() else set_.mats


func has(id: String) -> bool:
	return kit.meshes.has(id)


func _pool(id: String) -> Pool:
	var p := Pool.new()
	var i := 0
	for tail: String in ["", "__glow", "__print"]:
		var mesh: Mesh = kit.meshes.get(id + tail)
		if mesh:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = true
			mm.mesh = mesh
			mm.custom_aabb = _wide
			var node := MultiMeshInstance3D.new()
			node.multimesh = mm
			node.material_override = mats[i]
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(node)
			p.mm.append(mm)
			p.nodes.append(node)
		i += 1
	if p.mm.is_empty() and not _missed.has(id):
		_missed[id] = true
		push_warning("the night shift has no piece " + id)
	pools[id] = p
	return p

static var _missed := {}


func begin() -> void:
	for id: String in pools:
		(pools[id] as Pool).n = 0


## One more of these. flash: how freshly it was hit; lids: 1 with its eyes shut; dark: 1 with its tubes off.
func put(id: String, t: Transform3D, seed_ := 0.0, col := Color.WHITE, flash := 0.0, lids := 0.0, dark := 0.0) -> void:
	var p: Pool = pools.get(id)
	if p == null:
		p = _pool(id)
	var i := p.n
	p.n += 1
	if i >= p.cap:
		p.cap += ROOM
		p.ink.resize(p.cap)
		p.data.resize(p.cap)
		for mm in p.mm:
			mm.instance_count = p.cap
		for k in p.cap:
			p.ink[k] = Color(-1, 0, 0)
			p.data[k] = Color(-1, 0, 0)
	for mm in p.mm:
		mm.set_instance_transform(i, t)
	if p.ink[i] != col:
		p.ink[i] = col
		for mm in p.mm:
			mm.set_instance_color(i, Color(col.r, col.g, col.b, 1.0))
	var d := Color(seed_, flash, lids, dark)
	if p.data[i] != d:
		p.data[i] = d
		for mm in p.mm:
			mm.set_instance_custom_data(i, d)


func flush() -> void:
	for id: String in pools:
		var p: Pool = pools[id]
		for k in p.mm.size():
			if p.mm[k].visible_instance_count != p.n:
				p.mm[k].visible_instance_count = p.n
				p.nodes[k].visible = p.n > 0


## Does a staple hit this piece, standing like this? {position, normal, paint} in the world, or nothing.
func hit(id: String, t: Transform3D, from: Vector3, to: Vector3) -> Dictionary:
	var h := kit.hull(id)
	if h == null:
		return {}
	var inv := t.affine_inverse()
	var r := h.hit(inv * from, inv * to)
	if r.is_empty():
		return {}
	return {"position": t * (r.position as Vector3), "normal": (t.basis * (r.normal as Vector3)).normalized(), "paint": h.paint(r.face_index), "at": r.position}
