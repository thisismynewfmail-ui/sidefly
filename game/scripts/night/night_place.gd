class_name NightPlace
extends Node3D
## One stage of the night shift: walls to look at (the baked sets), walls to bump into (the plan), marks, zones, and the light that
## hangs in the air. The plan is written by art/night_plan.py in x east, y north, z up; in here it is turned into the game's axes.

const WORLD := 1                                    ## layers of the physics
const MOVING := 2
const FENCE := 4                                    ## stops the postman and nobody else
const POSTMAN := 8
const FOE := 16

const SETS := {"one": ["night_a", "night_b"], "two": ["night_c", "night_d"]}

var stage := ""
var marks := {}                                     ## id -> Transform3D, looking along -z
var more := {}                                      ## id -> what else the plan says about a mark
var zones := {}                                     ## id -> AABB
var areas := {}                                     ## id -> AABB
var movers := {}                                    ## id -> Mover
var chunks: Array[Chunk] = []
var kinds := {}                                     ## shape owner -> what it is made of
var _stands: Array[Array] = []                      ## [where one stands, what one sees from there, a bit for every piece and storey]
var _bit: Array[int] = []
var _first := 0


## A piece of the place that stays where it is.
class Chunk:
	var id := ""
	var node: Node3D
	var hull: NightSet.Hull
	var box := AABB()


## Something solid that moves.
class Mover:
	var id := ""
	var body: AnimatableBody3D
	var home := Transform3D.IDENTITY
	var size := Vector3.ONE
	var def := {}
	var node: Node3D                                ## what one sees of it, a child of the body or not

	func at(t: Transform3D) -> void:
		body.global_transform = t


static func turned(v: Array) -> Vector3:
	return Vector3(v[0], v[2], -float(v[1]))


func open(stage_: String) -> void:
	stage = stage_
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NightSet.DIR + "plan_%s.json" % stage))
	_solids(plan.solids)
	for id: String in plan.marks:
		var m: Dictionary = plan.marks[id]
		marks[id] = Transform3D(Basis(Vector3.UP, deg_to_rad(m.yaw)), turned(m.at))
		if m.size() > 2:
			more[id] = m
	for q: Array in [[plan.zones, zones], [plan.areas, areas]]:
		for id: String in q[0]:
			var a := turned(q[0][id].from)
			var b := turned(q[0][id].to)
			(q[1] as Dictionary)[id] = AABB(a.min(b), (b - a).abs())
	for id: String in plan.movers:
		_mover(id, plan.movers[id])
	for id: String in SETS[stage]:
		var s := NightSet.get_set(id, true)
		for name_: String in s.meshes:
			if name_.ends_with("__glow") or name_.ends_with("__print"):
				continue
			var c := Chunk.new()
			c.id = name_
			c.node = s.piece(name_)
			add_child(c.node)
			c.hull = s.hull(name_)
			c.box = c.hull.box
			chunks.append(c)
	_light()
	if FileAccess.file_exists(NightSet.DIR + "see_%s.json" % stage):
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NightSet.DIR + "see_%s.json" % stage))
		for i in chunks.size():                      # which bit is whose
			_bit.append((d.chunks as Array).find(chunks[i].id))
		_first = (d.chunks as Array).size()
		for q: Array in d.stands:
			_stands.append([Vector3(q[0], q[1], q[2]), (q[3] as String).hex_decode()])


## Only what can be seen from round about here is drawn. The answer: the storeys of the city that can be seen, one bit each from bit
## _first on; empty for everything. INF: everything, please.
func see(from: Vector3) -> PackedByteArray:
	var all := PackedByteArray()
	if from != Vector3.INF:
		for s in _stands:
			if (s[0] as Vector3).distance_squared_to(from) < 100.0:
				var more_: PackedByteArray = s[1]
				if all.is_empty():
					all = more_.duplicate()
				else:
					for i in all.size():
						all[i] |= more_[i]
	for i in chunks.size():
		var b: int = _bit[i] if i < _bit.size() else -1
		chunks[i].node.visible = all.is_empty() or b < 0 or all[b >> 3] >> (b & 7) & 1 == 1
	return all


func first_storey() -> int:
	return _first


# --- things to bump into ---------------------------------------------------------------------------------------------------------

func _solids(defs: Dictionary) -> void:
	var world := StaticBody3D.new()
	world.collision_layer = WORLD
	world.collision_mask = 0
	add_child(world)
	var fence := StaticBody3D.new()
	fence.collision_layer = FENCE
	fence.collision_mask = 0
	add_child(fence)
	for id: String in defs:
		var d: Dictionary = defs[id]
		var c := CollisionShape3D.new()
		c.name = id.replace(".", "_")
		c.shape = shape_of(d)
		c.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(d.yaw)), turned(d.at))
		if d.has("belt"):                             # it carries whoever stands on it
			var b := StaticBody3D.new()
			b.collision_layer = WORLD
			b.collision_mask = 0
			b.constant_linear_velocity = Vector3(d.belt[0], 0, -float(d.belt[1]))
			add_child(b)
			b.add_child(c)
			b.set_meta("kind", d.kind)
		else:
			(fence if d.has("only") else world).add_child(c)
		c.set_meta("kind", d.kind)
		if d.has("slick"):
			c.set_meta("slick", true)


static func shape_of(d: Dictionary) -> Shape3D:
	var s := Vector3(d.size[0], d.size[2], d.size[1])
	if d.has("up"):
		var h := s * 0.5
		var lo := -h.y - float(d.under)
		var pts := PackedVector3Array()
		for x: float in [-h.x, h.x]:
			for z: float in [-h.z, h.z]:
				var high: bool = {"+x": x > 0.0, "-x": x < 0.0, "+y": z < 0.0, "-y": z > 0.0}[d.up]
				pts.append(Vector3(x, lo, z))
				pts.append(Vector3(x, h.y if high else -h.y, z))
		var c := ConvexPolygonShape3D.new()
		c.points = pts
		return c
	if d.has("round"):
		var c := CylinderShape3D.new()
		c.radius = s.x * 0.5
		c.height = s.y
		return c
	var b := BoxShape3D.new()
	b.size = s
	return b


func _mover(id: String, d: Dictionary) -> void:
	var m := Mover.new()
	m.id = id
	m.def = d
	m.size = Vector3(d.size[0], d.size[2], d.size[1])
	m.home = Transform3D(Basis(Vector3.UP, deg_to_rad(d.yaw)), turned(d.at))
	m.body = AnimatableBody3D.new()
	m.body.collision_layer = MOVING
	m.body.collision_mask = 0
	m.body.sync_to_physics = false
	var c := CollisionShape3D.new()
	c.shape = shape_of(d)
	m.body.add_child(c)
	add_child(m.body)
	m.body.transform = m.home
	movers[id] = m


# --- light in the air ----------------------------------------------------------------------------------------------------------------

func _light() -> void:
	var f := NightSet.DIR + stage + "_grid.json"
	if not FileAccess.file_exists(f):
		return
	var g: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
	var nx := int(g.nx)
	var nz := int(g.nz)
	var lv: Array = g.levels
	for tag: String in ["key", "neon"]:
		var im: Image = load(NightSet.DIR + "%s_grid_%s.png" % [stage, tag])
		var slices: Array[Image] = []
		for i in lv.size() * 6:
			slices.append(im.get_region(Rect2i(0, i * nz, nx, nz)))
		var t := Texture2DArray.new()
		t.create_from_images(slices)
		NightSet.tell("grid_" + tag, t)
	var ys := PackedFloat32Array()
	ys.resize(10)
	for i in 10:
		ys[i] = float(lv[mini(i, lv.size() - 1)]) + (0.0 if i < lv.size() else float(i))
	NightSet.tell("grid_at", Vector4(g.x, g.z, g.step, lv.size()))
	NightSet.tell("grid_n", Vector2(nx, nz))
	NightSet.tell("grid_y", ys)


# --- questions -------------------------------------------------------------------------------------------------------------------------

func at(id: String) -> Vector3:
	return (marks[id] as Transform3D).origin


func inside(zone: String, p: Vector3) -> bool:
	return (zones[zone] as AABB).has_point(p)


func area_of(p: Vector3) -> String:
	var best := ""
	var size := INF
	for id: String in areas:
		var b: AABB = areas[id]
		if b.grow(0.6).has_point(p) and b.get_volume() < size:
			best = id
			size = b.get_volume()
	return best


## The first wall a staple meets: {position, normal, paint} or nothing.
func shoot(from: Vector3, to: Vector3) -> Dictionary:
	var best := {}
	for c in chunks:
		if not c.box.intersects_segment(from, to):
			continue
		var h := c.hull.hit(from, to)
		if not h.is_empty():
			to = h.position
			h["paint"] = c.hull.paint(h.face_index)
			best = h
	return best
