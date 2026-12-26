class_name NightTowers
extends Node3D
## The city around the places of the night shift: the same storeys as in the side view, stacked into towers that look inwards.
## They stand in sectors, so that only those in view are drawn.

const MID := {"bx_port": 3, "bx_club": 3, "bx_barcode": 2, "bx_comb": 3, "bx_fold": 3, "bx_eyes": 2, "bx_flats": 3, "bx_truss": 2, "bx_hang": 2}
const CROWN := {"bx_crown_open": 3, "bx_crown_spool": 3, "bx_crown_dish": 3, "bx_crown_arrow": 2, "bx_tubes": 2}
const SECTORS := 7

## Where towers stand: a line of corners, going round with the place on the right hand, how far apart, how large, how many storeys, how deep.
const ROWS := {
	"one": [
		{"line": [[-60, -34], [-62, 30], [-40, 52], [-42, 156], [16, 176], [62, 158], [74, 92], [54, 52], [54, -8], [8, -34], [-60, -34]], "gap": 23.0, "s": 1.0, "floors": [2, 5], "y": 0.0, "off": 6.0},
		{"line": [[-120, -90], [-120, 200], [16, 240], [140, 200], [140, -60], [10, -100], [-120, -90]], "gap": 34.0, "s": 1.6, "floors": [3, 6], "y": -10.0, "off": 14.0},
		{"line": [[-250, -190], [-250, 340], [16, 420], [270, 330], [270, -160], [10, -230], [-250, -190]], "gap": 62.0, "s": 2.6, "floors": [3, 7], "y": -30.0, "off": 24.0},
	],
	"two": [
		{"line": [[-66, -120], [-66, 100], [130, 100], [130, -120], [-66, -120]], "gap": 30.0, "s": 1.5, "floors": [3, 6], "y": -20.0, "off": 16.0},
	],
}


func build(stage: String) -> void:
	var kit := SetKit.get_set("boxtown")
	if kit.meshes.is_empty():
		return
	var key: Texture2D = load("res://assets/props/boxtown_key.webp")
	var neon: Texture2D = load("res://assets/props/boxtown_neon.webp")
	var mats := []
	for file: String in ["tower", "tower_glow", "tower_print"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/night/%s.gdshader" % file)
		if file != "tower_glow":
			m.set_shader_parameter("mat_a", load("res://assets/tex/mat_a.webp"))
			m.set_shader_parameter("mat_d", load("res://assets/tex/mat_d.webp"))
			m.set_shader_parameter("decals", load("res://assets/tex/decals.webp"))
			m.set_shader_parameter("light_key", key)
			m.set_shader_parameter("light_neon", neon)
			m.set_shader_parameter("watch", 0.0)
		m.set_shader_parameter("grow", 0.0)
		mats.append(m)
	(mats[1] as ShaderMaterial).render_priority = 30
	(mats[2] as ShaderMaterial).render_priority = 10
	var r := RandomNumberGenerator.new()
	r.seed = 41 if stage == "one" else 17
	var home: Vector3 = NightAir.HOME[stage]
	var moon: Vector3 = NightAir.MOON[stage]
	var stacks := {}                                   # sector -> piece -> [transforms]
	for row: Dictionary in ROWS[stage]:
		var line: Array = row.line
		for i in line.size() - 1:
			var a := Vector3(line[i][0], 0, -float(line[i][1]))
			var b := Vector3(line[i + 1][0], 0, -float(line[i + 1][1]))
			var n := maxi(1, roundi(a.distance_to(b) / float(row.gap)))
			for k in n:
				var p := a.lerp(b, (k + r.randf_range(0.3, 0.7)) / n)
				var in_ := (b - a).cross(Vector3.UP).normalized()          # to the right of the way
				p -= in_ * r.randf_range(0.0, float(row.off))
				var turn := atan2(in_.x, in_.z) + r.randf_range(-0.10, 0.10)
				var floors := r.randi_range(row.floors[0], row.floors[1])
				var to := p - home
				if absf(wrapf(atan2(to.x, -to.z) - atan2(moon.x, -moon.z), -PI, PI)) < 0.30:        # nobody builds in front of the Moon
					floors = mini(floors, 1)
				var sector := int(fposmod(atan2(p.x - home.x, -(p.z - home.z)) / TAU, 1.0) * SECTORS)
				_tower(stacks, sector, kit, p + Vector3(0, float(row.y), 0), turn, float(row.s), floors, r)
	for sector: int in stacks:
		for id: String in stacks[sector]:
			var list: Array = stacks[sector][id]
			var i := 0
			for tail: String in ["", "__glow", "__print"]:
				var mesh: Mesh = kit.meshes.get(id + tail)
				if mesh:
					var mm := MultiMesh.new()
					mm.transform_format = MultiMesh.TRANSFORM_3D
					mm.use_colors = true                                       # without colours of its own the renderer hands over black
					mm.use_custom_data = true
					mm.mesh = mesh
					mm.instance_count = list.size()
					for k in list.size():
						mm.set_instance_transform(k, list[k])
						mm.set_instance_color(k, Color.WHITE)
						mm.set_instance_custom_data(k, Color(fmod(k * 0.618 + sector * 0.137, 1.0), 0, 0, 0))
					var node := MultiMeshInstance3D.new()
					node.multimesh = mm
					node.material_override = mats[i]
					node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					add_child(node)
				i += 1


func _tower(stacks: Dictionary, sector: int, kit: SetKit, p: Vector3, turn: float, s: float, floors: int, r: RandomNumberGenerator) -> void:
	if not stacks.has(sector):
		stacks[sector] = {}
	var pick := func(d: Dictionary) -> String:
		var sum := 0
		for k: String in d: sum += int(d[k])
		var v := r.randi_range(1, sum)
		for k: String in d:
			v -= int(d[k])
			if v <= 0: return k
		return d.keys()[0]
	var y := 0.0
	var last := ""
	for i in floors + 1:
		var id: String = pick.call(MID if i < floors else CROWN)
		if id == last:
			id = pick.call(MID if i < floors else CROWN)
		last = id
		var mesh: Mesh = kit.meshes.get(id)
		if mesh == null:
			continue
		if not (stacks[sector] as Dictionary).has(id):
			stacks[sector][id] = []
		(stacks[sector][id] as Array).append(Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * s), p + Vector3(0, y, 0)))
		y += _high(id, mesh) * s


static var _tall := {}

## Where the next storey stands: the top of the ledge, not of whatever sticks out above it.
static func _high(id: String, mesh: Mesh) -> float:
	if not _tall.has(id):
		_tall[id] = {"bx_port": 16.0, "bx_club": 9.75, "bx_barcode": 14.0, "bx_comb": 15.0, "bx_fold": 13.0, "bx_eyes": 13.0, "bx_flats": 15.0, "bx_truss": 17.0, "bx_hang": 15.0}.get(id, mesh.get_aabb().end.y)
	return _tall[id]
