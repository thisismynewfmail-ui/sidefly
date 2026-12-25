class_name Fleet
extends Node3D
## Draws rigs. Every kind of piece (a body, a wheel, a driver's head) is one draw call, however many of them are about.
## The pieces are the set <district>_v, how they belong together is in fleets/<district>.gd; both come from art/<district>_v.py.

const ROOM := 8                            ## pools grow in steps of so many


class Pool:
	var mm: Array[MultiMesh] = []
	var ink: Array[Color] = []             ## what every place in the row looks like already
	var seeds := PackedFloat32Array()
	var n := 0
	var cap := 0


var kit: SetKit
var rigs := {}                             ## name -> definition
var pools := {}
var ready_ := false
var shades: Shades                         ## what they do to the street below them
var _tubes := {}                           ## body -> the light under its floor


## False while the district's parcel is still on its way.
func load_set(id: String) -> bool:
	var path := "res://scripts/world/fleets/%s.gd" % id
	if not ResourceLoader.exists(path):
		return false
	kit = SetKit.get_set(id + "_v")
	if kit.meshes.is_empty():
		return false
	rigs = load(path).RIGS
	ready_ = true
	return true


func make(id: String, seed_ := 0.0) -> Rig:
	return Rig.new(rigs[id], seed_)


func _pool(id: String) -> Pool:
	if pools.has(id):
		return pools[id]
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
			mm.custom_aabb = AABB(Vector3(-1e6, -1e4, -1e4), Vector3(2e6, 2e4, 2e4))
			var n := MultiMeshInstance3D.new()
			n.multimesh = mm
			n.material_override = kit.still[i]
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(n)
			p.mm.append(mm)
		i += 1
	if p.mm.is_empty():
		push_error("the fleet has no piece " + id)
	pools[id] = p
	return p


## They drive on this ground, so they get shadows. Boats and flyers do without.
func on_ground(t: Terrain) -> void:
	if t.water:
		return
	shades = Shades.new(t)
	add_child(shades)


## Colour and strength of the tube under a floor: everything that glows below the knees.
func _tube(body: String) -> Color:
	if not _tubes.has(body):
		var c := Color(0, 0, 0, 0)
		var mesh: Mesh = kit.meshes.get(body + "__glow")
		if mesh:
			var n := 0
			var l := INF
			var r := -INF
			for i in mesh.get_surface_count():
				var a := mesh.surface_get_arrays(i)
				var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				var ink: PackedColorArray = a[Mesh.ARRAY_COLOR]
				for k in at.size():
					if at[k].y < 0.95 and k < ink.size():
						c += Color(ink[k].r, ink[k].g, ink[k].b, 0.0)
						l = minf(l, at[k].x)
						r = maxf(r, at[k].x)
						n += 1
			if n:
				c = Color(c.r / n, c.g / n, c.b / n, clampf((r - l) / 3.5, 0.0, 1.0))
		_tubes[body] = c
	return _tubes[body]


func begin() -> void:
	if shades:
		shades.begin()
	for id: String in pools:
		(pools[id] as Pool).n = 0


## One more of these, here. Only what has changed since the last picture is sent on.
func put(id: String, t: Transform3D, seed_ := 0.0, col := Color.WHITE) -> void:
	var p: Pool = pools.get(id)
	if p == null:
		p = _pool(id)
	var i := p.n
	p.n += 1
	if i >= p.cap:
		p.cap += ROOM
		p.ink.resize(p.cap)
		p.seeds.resize(p.cap)
		for mm in p.mm:
			mm.instance_count = p.cap
		for k in p.cap:
			p.ink[k] = Color(-1, 0, 0)
			p.seeds[k] = -1.0
	for mm in p.mm:
		mm.set_instance_transform(i, t)
	if p.ink[i] != col:
		p.ink[i] = col
		for mm in p.mm:
			mm.set_instance_color(i, Color(col.r, col.g, col.b, 1.0))
	if p.seeds[i] != seed_:
		p.seeds[i] = seed_
		for mm in p.mm:
			mm.set_instance_custom_data(i, Color(seed_, 0.0, 0.0, 0.0))


## Everything that belongs to one vehicle.
func show_rig(r: Rig, up := false) -> void:
	var d := r.def
	var body := r.pose()
	put(d.body, body, r.seed_, r.tint)
	var wheels: Array = d.wheels
	if shades and not up:
		var mid := (float(d.nose) + float(d.tail)) * 0.5
		var track: Array = d.track
		var axles: Array = d.axles
		var z0: float = track[0]
		var z1: float = track[-1]
		shades.put(r.x + mid, r.z + (z0 + z1) * 0.5, Vector2((float(d.nose) - float(d.tail)) * 0.5 + 0.7, (z0 - z1) * 0.5 + 1.75),
			float(axles[0][0]) - mid, float(axles[-1][0]) - mid, float(axles[0][1]) * 0.95, 0.0, _tube(d.body))
	for i in wheels.size():
		if wheels[i] == "":
			continue
		put(wheels[i], r.wheel(i, 0), r.seed_)
		if (d.track as Array).size() > 1:
			put(wheels[i], r.wheel(i, 1), r.seed_, Color(0.42, 0.40, 0.48))       # the far side, in the shade of the floor
	for b in r.bits:
		var c := Color.WHITE
		if b.how == "brake" or b.how == "beacon":
			c = Color(b.k, b.k, b.k)
		put(b.d.piece, r.bit_pose(b, body), r.seed_, c)


func flush() -> void:
	if shades:
		shades.flush()
	for id: String in pools:
		var p: Pool = pools[id]
		for mm in p.mm:
			if mm.visible_instance_count != p.n:
				mm.visible_instance_count = p.n
