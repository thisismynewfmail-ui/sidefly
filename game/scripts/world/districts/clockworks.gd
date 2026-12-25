extends District
## World 5. A factory city inside a broken clock: bruised violet sky, sulphur haze, orange, lime and crimson tubes.
## Everything ticks. What turns inside the storeys is drawn by the resident "works", the rest stands on the street.

const TOOTH := 0.8                                    ## size of the big teeth: radius = teeth * TOOTH / 2
const TEETH := {"cx_gear_l": 36, "cx_gear_m": 18, "cx_gear_s": 12, "cx_fcrank": 28}
const WARM := Color("#ffb04a")
const ORANGE := Color("#ff6a12")
const LIME := Color("#a8ff3a")
const CRIMSON := Color("#ff2140")
const STRIKE := 2.4                                   ## the alarm clock strikes that long, every
const EVERY := 15.0                                   ## seconds of real time


static func look() -> Dictionary:
	# What is worth reading stands in front, what has a good outline behind it. The order counts: it decides which storey stands
	# where, and of many thousand orders these give the street with the fewest twins side by side.
	var near := {"cw_abacus": 3, "cw_boiler": 3, "cw_zip": 4, "cw_nut": 3, "cw_punch": 2, "cw_gearbox": 4, "cw_sewing": 2, "cw_typer": 2, "cw_fuse": 3, "cw_gauge": 2,
		"cw_calendar": 3, "cw_bulbs": 3, "cw_rolls": 2, "cw_sand": 4, "cw_spring": 3, "cw_flats": 3}
	var mid := {"cw_typer": 1, "cw_rolls": 2, "cw_nut": 4, "cw_calendar": 2, "cw_gearbox": 3, "cw_abacus": 2, "cw_punch": 2, "cw_fuse": 3, "cw_boiler": 4, "cw_sewing": 1,
		"cw_bulbs": 3, "cw_flats": 4, "cw_gauge": 3, "cw_spring": 4, "cw_sand": 3, "cw_zip": 2}
	var far := {"cw_boiler": 3, "cw_spring": 2, "cw_typer": 2, "cw_sewing": 2, "cw_flats": 1, "cw_gearbox": 3, "cw_abacus": 2, "cw_zip": 2, "cw_gauge": 3, "cw_sand": 2,
		"cw_rolls": 2, "cw_fuse": 3, "cw_calendar": 3, "cw_nut": 3, "cw_bulbs": 4, "cw_punch": 3}
	var near_top := {"cw_bells": 2, "cw_crane": 3, "cw_tesla": 3, "cw_valve": 2, "cw_key": 2, "cw_chimneys": 4}
	var mid_top := {"cw_key": 2, "cw_tesla": 3, "cw_crane": 3, "cw_chimneys": 4, "cw_valve": 2, "cw_bells": 2}
	var far_top := {"cw_tesla": 3, "cw_valve": 2, "cw_key": 2, "cw_crane": 3, "cw_chimneys": 4, "cw_bells": 2}
	var near_foot := {"cw_socket": 3, "cw_works": 3, "cw_drawers": 3, "cw_gatehouse": 3}
	var mid_foot := {"cw_gatehouse": 3, "cw_socket": 3, "cw_works": 3, "cw_drawers": 3}
	var far_foot := {"cw_drawers": 3, "cw_works": 3, "cw_gatehouse": 3, "cw_socket": 3}
	return {
		"set": "clockworks",
		"airy": ["cw_spring", "cw_sand"],                # not for the far towers: one can look through them
		"pops": ["cw_lamp", "cw_tree", "cw_plug", "cw_oilcan", "cw_nuts", "cw_board", "cw_mind", "cw_pins"],
		"movers": ["cw_loco", "cw_stapler", "cw_measure", "cw_watch"],
		"lanes": [
			{"kind": "deck", "z": 0.0, "names": ["cw_deck_a", "cw_deck_b", "cw_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -1.9, "depth": 0.5, "gap": [9.0, 26.0], "names": {"cw_lamp": 5, "cw_tree": 2, "cw_nuts": 2, "cw_oilcan": 2, "cw_plug": 2, "cw_board": 1, "cw_mind": 1, "cw_pins": 1}, "margin": 10.0},
			{"kind": "towers", "z": -24.0, "s": 1.0, "gap": [11.5, 43.0], "floors": [0, 3], "tall": 0.35, "base": near_foot, "mid": near, "crown": near_top, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [2.5, 32.5], "floors": [3, 7], "tall": 0.3, "base": mid_foot, "mid": mid, "crown": mid_top, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [2.5, 41.5], "floors": [4, 9], "tall": 0.3, "base": far_foot, "mid": far, "crown": far_top, "step": 320.0},
		],
		"marks": [                                     # most of them stand 28 m before the end of a block of the second row (192 m): there is a gap
			{"kind": "works", "x": 0.0, "reach": 1e9},
			{"kind": "train", "x": 38.0, "v": 0},
			{"kind": "organ", "x": 988.0},
			{"kind": "pendulum", "x": 1700.0},
			{"kind": "bulbs", "x": 2278.0, "n": 3},
			{"kind": "foreman", "x": 2852.0},
			{"kind": "masts", "x": 4574.0},
			{"kind": "typist", "x": 5924.0, "v": 0},
			{"kind": "wheel", "x": 7076.0},
			{"kind": "press", "x": 7342.0},
			{"kind": "pendulum", "x": 8228.0},
			{"kind": "organ", "x": 8996.0, "keys": true},
			{"kind": "bulbs", "x": 9986.0, "n": 4},
			{"kind": "foreman", "x": 10920.0, "nap": true},
			{"kind": "masts", "x": 11544.0},
			{"kind": "typist", "x": 11876.0, "v": 1},
			{"kind": "train", "x": 12260.0, "v": 1},
			# the far ends of the wide ones and the machines that make the wind: nobody lives here, the Snapper just keeps away
			{"kind": "quiet", "x": 2327.0}, {"kind": "quiet", "x": 2376.0}, {"kind": "quiet", "x": 2895.0}, {"kind": "quiet", "x": 3546.0}, {"kind": "quiet", "x": 3600.0},
			{"kind": "quiet", "x": 4101.0}, {"kind": "quiet", "x": 4148.0}, {"kind": "quiet", "x": 4620.0}, {"kind": "quiet", "x": 6523.0}, {"kind": "quiet", "x": 7629.0},
			{"kind": "quiet", "x": 7794.0}, {"kind": "quiet", "x": 9220.0}, {"kind": "quiet", "x": 9630.0}, {"kind": "quiet", "x": 10035.0}, {"kind": "quiet", "x": 10084.0},
			{"kind": "quiet", "x": 10963.0}, {"kind": "quiet", "x": 11102.0}, {"kind": "quiet", "x": 11590.0}, {"kind": "quiet", "x": 12307.0},
		],
		"traffic": [
			{"prop": "cw_watch", "z": -15.0, "y": 17.0, "spread": 24.0, "n": 3, "speed": [3.0, 8.0], "bob": 0.9},
		],
		"zones": [
			{"at": 0.0, "top": Color("#1c1136"), "mid": Color("#552a5c"), "low": Color("#d9942c"), "cloud": Color(0.30, 0.15, 0.32, 0.78), "stars": 0.0,
				"key": Color("#ffe3ae"), "key_m": 1.72, "amb": Color("#8f7be0"), "amb_m": 0.46, "street": Color("#ff7a24"), "street_m": 0.40,
				"fog": Color("#4a2d60"), "fog_a": 0.94, "fog2": Color("#8c5a30"), "fog_h": 24.0, "fog_start": 14.0, "fog_range": 260.0, "neon": 1.05},
			{"at": 0.5, "top": Color("#130b26"), "mid": Color("#402050"), "low": Color("#b87a1c"), "cloud": Color(0.20, 0.11, 0.24, 0.80), "stars": 0.0,
				"key": Color("#ffd896"), "key_m": 1.45, "amb": Color("#7d6ad6"), "amb_m": 0.44, "street": Color("#ff5a24"), "street_m": 0.50,
				"fog": Color("#38224e"), "fog_a": 0.94, "fog2": Color("#744a22"), "fog_h": 28.0, "fog_start": 14.0, "fog_range": 250.0, "neon": 1.15},
			{"at": 1.0, "top": Color("#0c0716"), "mid": Color("#2c1236"), "low": Color("#a83a1e"), "cloud": Color(0.13, 0.07, 0.16, 0.82), "stars": 0.0,
				"key": Color("#ffc890"), "key_m": 1.15, "amb": Color("#6a58c8"), "amb_m": 0.42, "street": Color("#ff3a2a"), "street_m": 0.62,
				"fog": Color("#2a1840"), "fog_a": 0.95, "fog2": Color("#6a2a20"), "fog_h": 32.0, "fog_start": 14.0, "fog_range": 240.0, "neon": 1.25},
		],
	}


func clear() -> Dictionary:
	for z: LevelGen.Zone in gen.zones:                 # nobody puts a lamp in front of a furnace
		if z.kind in [&"thermal", &"vent", &"devil"]:
			stage.city.keep_clear(z.x - z.w, z.x + z.w)
	return {"train": [-36.0, 47.0], "organ": [-22.0, 22.0], "pendulum": [-27.0, 27.0], "bulbs": [-4.0, 98.0], "foreman": [-34.0, 58.0], "masts": [-11.0, 58.0],
		"clock": [-17.0, 20.0], "ornithopter": [-22.0, 34.0], "typist": [-42.0, 42.0], "wheel": [-20.0, 26.0], "press": [-14.0, 14.0], "gate": [-34.0, 90.0]}


# --- time ------------------------------------------------------------------------------------------------------------------------

## A second hand's idea of moving: wait, jump, tremble.
static func tick(t: float) -> float:
	var f := fposmod(t, 1.0)
	return floorf(t) + minf(f / 0.16, 1.0) + 0.10 * sin(f * 44.0) * exp(-f * 11.0) * smoothstep(0.10, 0.18, f)


## Seconds since the last strike of the big clock, 0..EVERY. The game asks the same clock.
static func strike_time() -> float:
	return fposmod(Time.get_unix_time_from_system(), EVERY)


## Turn two hands to the time it really is.
static func set_hands(hour: Node3D, minute: Node3D, second: Node3D = null) -> void:
	var d := Time.get_time_dict_from_system()
	var s := float(d.second) + fposmod(Time.get_unix_time_from_system(), 1.0)
	var m := float(d.minute) + s / 60.0
	hour.rotation.z = -TAU * (fmod(float(d.hour), 12.0) + m / 60.0) / 12.0
	minute.rotation.z = -TAU * m / 60.0
	if second:
		second.rotation.z = -TAU * tick(s) / 60.0


## The lowest point of the street between two places: what stands here reaches down to it.
func low(x0: float, x1: float) -> float:
	var y := INF
	for i in 9:
		y = minf(y, ground(lerpf(x0, x1, i / 8.0)))
	return y


func in_view(x: float, room := 20.0) -> bool:
	return absf(x - stage.view.x) < stage.half_width_at(-24.0) + room


## Quiet sounds of a machine at x: silent on the title screen, louder the closer the letter is.
func sound(id: String, x: float, vol: float, pitch := 1.0, reach := 90.0) -> void:
	if lm.session == null:
		return
	var v := vol * pow(clampf(1.0 - absf(stage.plane_at.x - x) / reach, 0.0, 1.0), 1.5)
	if v > 0.02:
		Audio.sfx(id, v, pitch, 0.05)


# --- wheels that mesh --------------------------------------------------------------------------------------------------------------

## Each wheel: piece, then either [x, y] of its axle or [index of the wheel that drives it, direction in degrees].
const TRAINS := [
	[["cx_gear_l", 4.0, 18.0], ["cx_gear_m", 0, -28.0], ["cx_gear_s", 1, 62.0], ["cx_gear_m", 0, 208.0], ["cx_gear_s", 3, 112.0], ["cx_gear_s", 0, 78.0]],
	[["cx_gear_l", -8.0, 20.0], ["cx_gear_s", 0, 14.0], ["cx_gear_l", 1, -8.0], ["cx_gear_m", 0, 214.0], ["cx_gear_s", 2, 66.0]],
]


static func radius(id: String) -> float:
	return int(TEETH[id]) * TOOTH * 0.5


## Place wheel b so that it is driven by wheel a from direction deg, and remember how the two turn together.
static func mesh_with(a: Dictionary, id: String, deg: float) -> Dictionary:
	var f := deg_to_rad(deg)
	var na := float(TEETH[a.id])
	var nb := float(TEETH[id])
	var p: Vector2 = a.at + Vector2.from_angle(f) * (radius(a.id) + radius(id))
	return {"id": id, "at": p, "k": -float(a.k) * na / nb, "o": -(na / nb) * (float(a.o) - f) + f + PI + PI / nb}


func make_train(a: Landmarks.Actor) -> Node3D:
	if not kit.has("cx_gear_l"):
		return null
	var n := Node3D.new()
	var wheels: Array[Dictionary] = []
	for d: Array in TRAINS[int(a.data.get("v", 0)) % TRAINS.size()]:
		if d[1] is float:
			wheels.append({"id": d[0], "at": Vector2(d[1], d[2]), "k": 1.0, "o": 0.0})
		else:
			wheels.append(mesh_with(wheels[d[1]], d[0], d[2]))
	n.position = Vector3(a.x, 0.0, -20.6)
	for i in wheels.size():
		var at: Vector2 = wheels[i].at
		hang(n, wheels[i].id, "Wheel%d" % i, Vector3(at.x, at.y, 0.0), true)
		if at.y < 30.0:
			stand(n, i, at, 0.0)
		else:                                         # up there it is held by an arm from the wheel that drives it
			var from: Vector2 = wheels[TRAINS[int(a.data.get("v", 0)) % TRAINS.size()][i][1]].at
			var arm := hang(n, "cx_rod", "Arm%d" % i, Vector3((from.x + at.x) * 0.5, (from.y + at.y) * 0.5, 2.2), true)
			arm.rotation.z = (at - from).angle()
			arm.scale.x = at.distance_to(from) / 12.0
	a.data["wheels"] = wheels
	return n


## A leg from an axle down to wherever the street is below it.
func stand(n: Node3D, i: int, at: Vector2, z: float) -> void:
	var foot := hang(n, "cx_stand", "Stand%d" % i, Vector3(at.x, at.y, z - 0.2), true)
	var x := n.position.x + at.x
	var s := (at.y + n.position.y - low(x - 6.0, x + 6.0)) / 18.0
	foot.scale = Vector3(1.0 if s > 0.95 else 0.62, s, 1.0)


func turn_wheels(n: Node3D, wheels: Array, angle: float) -> void:
	for i in wheels.size():
		var g := n.get_node("Wheel%d" % i) as Node3D
		g.rotation.z = angle * float(wheels[i].k) + float(wheels[i].o)


func play_train(a: Landmarks.Actor, _dt: float) -> void:
	# one tooth a second, everybody at once
	turn_wheels(a.node, a.data.wheels, -tick(Stage.now) * TAU / 36.0)


## A wheel to ride on. Eight matchboxes, no belts.
func make_wheel(a: Landmarks.Actor) -> Node3D:
	if not kit.has("cx_cabin"):
		return null
	var n := Node3D.new()
	var wheels: Array[Dictionary] = [{"id": "cx_gear_l", "at": Vector2(0.0, 22.0), "k": 1.0, "o": 0.0}]
	wheels.append(mesh_with(wheels[0], "cx_gear_m", -42.0))
	wheels.append(mesh_with(wheels[1], "cx_gear_s", 60.0))
	n.position = Vector3(a.x, low(a.x - 8.0, a.x + 8.0) + 1.5, -20.6)
	for i in wheels.size():
		var at: Vector2 = wheels[i].at
		hang(n, wheels[i].id, "Wheel%d" % i, Vector3(at.x, at.y, 0.0), true)
		stand(n, i, at, 0.0)
	for i in 8:
		hang(n, "cx_cabin", "Cabin%d" % i, Vector3.ZERO, true)
	a.data["wheels"] = wheels
	return n


func play_wheel(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	turn_wheels(a.node, a.data.wheels, -t * 0.16)
	for i in 8:
		var c := a.node.get_node("Cabin%d" % i) as Node3D
		var v := -t * 0.16 + TAU * i / 8.0
		c.position = Vector3(cos(v) * 12.1, 22.0 + sin(v) * 12.1, 3.2)
		c.rotation.z = 0.10 * sin(t * 1.3 + i * 2.1)


# --- everything that turns inside the storeys ----------------------------------------------------------------------------------------

## storey -> [piece, x, y, z, what it does, offset, colour]. Coordinates of the storey, z to the front.
const FITTINGS := {
	"cw_gearbox": [["cx_cog_b", -3.7, 6.35, -2.0, "turn", 0.0, 0.80], ["cx_cog_a", 2.42, 8.82, -2.0, "mesh1", 0.0, 0.80], ["cx_cog_a", 5.21, 4.34, -2.0, "mesh2", 0.0, 0.80]],
	"cw_gauge": [["cx_needle", 0.0, 7.55, 0.5, "needle", 0.0, 1.0]],
	"cw_sewing": [["cx_sewbar", -9.6, 5.2, -1.8, "sew", 0.0, 1.0]],
	"cw_key": [["cx_key", 0.0, 12.4, -3.6, "wind", 0.0, 1.0]],
	"cw_valve": [["cx_handwheel", 0.0, 9.0, 0.2, "valve", 0.0, 1.0]],
	"cw_bells": [["cx_hammer", 0.0, 3.8, -1.6, "ring", 0.0, 1.0]],
}
const COACHES := [["cw_loco", 0.0], ["cw_measure", -10.4], ["cw_stapler", -20.6]]
const EXPRESS := [["cw_stapler", 0.0], ["cw_measure", -10.2]]


class Pool:
	var mms: Array[MultiMesh] = []
	var base: Array[Transform3D] = []
	var what: Array[String] = []
	var seeds: PackedFloat32Array = []


func pool(parent: Node3D, meshes: Array, mats: Array, count: int) -> Pool:
	var p := Pool.new()
	for i in 3:
		if meshes[i] == null:
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = meshes[i]
		mm.instance_count = count
		mm.visible_instance_count = 0
		mm.custom_aabb = AABB(Vector3(-1e6, -1e4, -1e4), Vector3(2e6, 2e4, 2e4))
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = mats[i]
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(n)
		p.mms.append(mm)
	return p


func make_works(a: Landmarks.Actor) -> Node3D:
	if not kit.has("cx_cog_a"):
		return null
	var n := Node3D.new()
	var pools := {}
	for id: String in ["cx_cog_a", "cx_cog_b", "cx_cog_af", "cx_cog_bf", "cx_needle", "cx_sewbar", "cx_key", "cx_handwheel", "cx_hammer"]:
		if kit.has(id):
			pools[id] = pool(n, [kit.meshes.get(id), kit.meshes.get(id + "__glow"), kit.meshes.get(id + "__print")], kit.drop, 160)
	for id: String in ["cx_drive", "cx_rod"]:
		pools[id] = pool(n, [kit.meshes.get(id), kit.meshes.get(id + "__glow"), kit.meshes.get(id + "__print")], kit.still, 48)
	for id: String in ["cw_loco", "cw_measure", "cw_stapler"]:
		var c: City.Prop = stage.city.props.get(id)
		if c:
			var glow: ShaderMaterial = kit.still[1]
			pools[id] = pool(n, [c.mesh, c.glow, c.print_], [stage.city.still_mat, glow, stage.city.still_print], 16)
	a.data["pools"] = pools
	a.data["seen"] = ""
	_storm(n, a)
	return n


func play_works(a: Landmarks.Actor, dt: float) -> void:
	_embers(a, dt)
	_steam(a, dt)
	var pools: Dictionary = a.data.pools
	var sign_ := ""
	for l in stage.city.lanes:
		sign_ += "%d %d|" % [l.from, l.to]
	if sign_ != String(a.data.seen):
		a.data.seen = sign_
		_fit(pools)
		a.data["homes"] = _homes(["cw_boiler", "cw_calendar"])
	var t := Stage.now
	var u := strike_time()
	for id: String in pools:
		var p: Pool = pools[id]
		if id.begins_with("cw_"):
			continue
		for i in p.base.size():
			var s := p.seeds[i]
			var b := Basis.IDENTITY
			var o := Vector3.ZERO
			var v := t * (0.7 + 0.5 * s)
			match p.what[i]:
				"turn": b = Basis(Vector3.BACK, v)
				"mesh1": b = Basis(Vector3.BACK, -1.5 * (v - 0.3835) + 0.3835 + PI + PI / 12.0)
				"mesh2":
					var m1 := -1.5 * (v - 0.3835) + 0.3835 + PI + PI / 12.0
					b = Basis(Vector3.BACK, -(m1 + 1.0137) - 1.0137 + PI + PI / 12.0)
				"needle":
					var x := t * 0.7 + s * 40.0
					var k := 3.4 + 1.5 * sin(x) * sin(x * 0.37 + 1.0) + 0.12 * sin(t * 23.0 + s * 9.0)
					var near := clampf(1.0 - absf(stage.plane_at.x - p.base[i].origin.x) / 40.0, 0.0, 1.0)
					b = Basis(Vector3.BACK, deg_to_rad(135.0 - 270.0 * clampf(lerpf(k, 6.6, near), 0.0, 7.0) / 7.0))
				"sew":
					var run := smoothstep(-0.2, 0.3, sin(t * 0.6 + s * 30.0))
					o.y = 1.05 * absf(sin(t * 7.0 + s * 9.0)) * run
				"wind": b = Basis(Vector3.UP, tick(t * 0.9 + s) * PI * 0.5)
				"valve": b = Basis(Vector3.BACK, 2.6 * sin(t * 0.35 + s * 20.0))
				"ring":
					var on := 1.0 if u < STRIKE else 0.0
					b = Basis(Vector3.BACK, 0.42 * sin(t * 26.0 + s * 9.0) * on)
			var tr := p.base[i] * Transform3D(b, o)
			for mm in p.mms:
				mm.set_instance_transform(i, tr)
	_deck_works(pools, t)
	_trains(pools, t)
	_flash(a, t)


## Hang the moving parts into the storeys that are standing right now.
func _fit(pools: Dictionary) -> void:
	for id: String in pools:
		var p: Pool = pools[id]
		p.base.clear()
		p.what.clear()
		p.seeds.clear()
	for l in stage.city.lanes:
		if l.kind != "towers":
			continue
		for k in range(l.from, l.to + 1):
			for it: Array in l.cache.get(k, []):
				if not FITTINGS.has(it[0]):
					continue
				var home: Transform3D = it[1]
				var c: Color = it[2]
				for f: Array in FITTINGS[it[0]]:
					var id: String = f[0]
					if l.z < -50.0 and pools.has(id + "f"):          # far away a flat one will do
						id += "f"
					if not pools.has(id):
						continue
					var p: Pool = pools[id]
					var i := p.base.size()
					if i >= 160:
						continue
					var tr := home * Transform3D(Basis.IDENTITY, Vector3(f[1], f[2], f[3]))
					p.base.append(tr)
					p.what.append(f[4])
					p.seeds.append(c.r)
					var late := c.g + (home.origin.x - tr.origin.x) / (34.0 * 0.85)      # falls together with its house
					for mm in p.mms:
						mm.set_instance_color(i, Color(f[6], f[6], f[6], 1.0))
						mm.set_instance_custom_data(i, Color(c.r, late, 0.0, 0.0))
	for id: String in pools:
		var p: Pool = pools[id]
		if not id.begins_with("cw_") and id != "cx_drive" and id != "cx_rod":
			for mm in p.mms:
				mm.visible_instance_count = p.base.size()


## Somewhere something is always being welded: a few sparks drift up between the houses.
func _embers(a: Landmarks.Actor, dt: float) -> void:
	var due := float(a.data.get("embers", 0.0)) + minf(dt, 0.1) * (3.0 if fx.calm else 9.0)
	while due >= 1.0:
		due -= 1.0
		var z := fx.r(-21.0, -7.0)
		var hw := stage.half_width_at(z)
		var at := Vector3(stage.view.x + fx.r(-1.1, 1.0) * hw, stage.view.y + fx.r(-1.0, 0.7) * hw / stage.aspect, z)
		fx.put(Fx.SPARK, at, Vector3(fx.r(0.4, 2.4), fx.r(0.8, 2.6), 0.0), fx.r(0.16, 0.42), fx.r(3.0, 6.5), [ORANGE, WARM, ORANGE, CRIMSON][randi() % 4], 1.0, -0.5, 0.15, 0.0, 0.0, fx.r(0.3, 1.1))
	a.data["embers"] = due


## Where storeys of these kinds stand right now, in the two rows that are close enough to matter.
func _homes(ids: Array) -> Array:
	var out := []
	for l in stage.city.lanes:
		if l.kind != "towers" or l.z < -100.0:
			continue
		for k in range(l.from, l.to + 1):
			for it: Array in l.cache.get(k, []):
				if it[0] in ids:
					out.append([it[0], it[1]])
	return out


## Boilers let off steam, and every now and then another Monday is over.
func _steam(a: Landmarks.Actor, dt: float) -> void:
	var homes: Array = a.data.get("homes", [])
	var due := float(a.data.get("steam", 0.0)) + minf(dt, 0.1) * (0.5 if fx.calm else 1.4)
	a.data["steam"] = fposmod(due, 1.0)
	if due < 1.0 or homes.is_empty():
		return
	var h: Array = homes[randi() % homes.size()]
	var at: Transform3D = h[1]
	var s := at.basis.get_scale().x
	if stage.front < at.origin.x + 40.0 or absf(at.origin.x - stage.view.x) > stage.half_width_at(at.origin.z) + 10.0 * s:
		return
	if h[0] == "cw_calendar":
		fx.put(Fx.SCRAP, at * Vector3(5.6, 2.4, 1.6), Vector3(fx.r(1.5, 4.0), 2.0, 1.5), 1.5 * s, 7.0, Color("#e3cf9f"), 0.0, 1.5, 0.8, fx.r(-1.0, 1.0), 0.0, 2.2)
	else:
		for i in 4:
			fx.put(Fx.PUFF, at * Vector3(8.6, 11.2, 0.8), Vector3(fx.r(-0.4, 1.0) + i * 0.5, 2.4 + i * 0.9, 0.6), (0.8 + 0.42 * i) * s, 2.2, Color("#cdb8b4"), 0.0, -0.8, 0.9, 0.3, 0.0, 0.3, i * 0.12)


## Two driving wheels and their rod behind every pair of holes in the wall under the street.
func _deck_works(pools: Dictionary, t: float) -> void:
	var drive: Pool = pools.cx_drive
	var rod: Pool = pools.cx_rod
	var n := 0
	for l in stage.city.lanes:
		if l.kind != "deck":
			continue
		for k in range(l.from, l.to + 1):
			for it: Array in l.cache.get(k, []):
				if it[0] != "cw_deck_b" or n >= 24:
					continue
				var c: Vector3 = (it[1] as Transform3D).origin
				var v := -t * 2.4 - c.x * 0.21
				var ends: Array[Vector3] = []
				for s in 2:
					var x := c.x - 6.0 + 12.0 * s
					var at := Vector3(x, ground(x) - 5.2, 0.85)
					var tr := Transform3D(Basis(Vector3.BACK, v), at)
					for mm in drive.mms:
						mm.set_instance_transform(n * 2 + s, tr)
						mm.set_instance_color(n * 2 + s, Color(0.86, 0.84, 0.86, 1.0))
						mm.set_instance_custom_data(n * 2 + s, Color(0.3, 0.0, 0.0, 0.0))
					ends.append(at + Vector3(cos(v), sin(v), 0.0) * 1.25 + Vector3(0.0, 0.0, 0.62))
				var d := ends[1] - ends[0]
				var rt := Transform3D(Basis(Vector3.BACK, atan2(d.y, d.x)), (ends[0] + ends[1]) * 0.5)
				for mm in rod.mms:
					mm.set_instance_transform(n, rt)
					mm.set_instance_color(n, Color(1.0, 1.0, 1.0, 1.0))
					mm.set_instance_custom_data(n, Color(0.3, 0.0, 0.0, 0.0))
				n += 1
	for mm in drive.mms:
		mm.visible_instance_count = n * 2
	for mm in rod.mms:
		mm.visible_instance_count = n


## Goods on the near rails, the express on the far ones. A train is a train here, not a queue.
func _trains(pools: Dictionary, t: float) -> void:
	var used := {}
	for row: Array in [[COACHES, -8.3, 11.0, 210.0, 60.0], [EXPRESS, -14.1, 19.0, 330.0, 190.0]]:
		var hw := stage.half_width_at(row[1]) + 34.0
		var gap: float = row[3]
		var off: float = fposmod(t * float(row[2]) + float(row[4]), gap)
		for k in range(floori((stage.view.x - hw - off) / gap), ceili((stage.view.x + hw - off) / gap) + 1):
			for c: Array in row[0]:
				var id: String = c[0]
				if not pools.has(id):
					continue
				var x := k * gap + off + float(c[1])
				var i: int = used.get(id, 0)
				if absf(x - stage.view.x) > hw or i >= 16:
					continue
				used[id] = i + 1
				var tr := Transform3D(Basis(Vector3.BACK, atan(gen.terrain.slope(x))), Vector3(x, ground(x) + 0.04 * absf(sin(x * 1.05)), row[1]))
				for mm in (pools[id] as Pool).mms:
					mm.set_instance_transform(i, tr)
					mm.set_instance_color(i, Color(1.0, 1.0, 1.0, 1.0))
					mm.set_instance_custom_data(i, Color(fposmod(k * 0.37 + float(c[1]) * 0.01, 1.0), 0.0, 0.0, 0.0))
	for id: String in ["cw_loco", "cw_measure", "cw_stapler"]:
		if pools.has(id):
			for mm in (pools[id] as Pool).mms:
				mm.visible_instance_count = int(used.get(id, 0))


# --- dry lightning -------------------------------------------------------------------------------------------------------------------

const BOLT := "
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
uniform float on = 0.0;
uniform float bolt = 1.0;
uniform float key = 1.0;
float h(float n) { return fract(sin(n * 91.345) * 47453.5453); }
float noise(float x) { float i = floor(x); float f = fract(x); return mix(h(i), h(i + 1.0), f); }
float way(float y, float k) {
	return (noise(y * 4.0 + k) - 0.5) * 0.34 + (noise(y * 13.0 + k * 3.0) - 0.5) * 0.13 + (noise(y * 41.0 + k * 7.0) - 0.5) * 0.045;
}
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float x = way(p.y, key) + (1.0 - p.y) * 0.22 * (h(key) - 0.5);
	float d = abs(p.x - x);
	float a = smoothstep(0.0085, 0.0015, d) * 1.6 + exp(-d * 34.0) * 0.34;
	float cut = 0.35 + 0.4 * h(key + 2.0);
	float x2 = x + (cut - p.y) * (0.9 * h(key + 5.0) - 0.3) + (noise(p.y * 17.0 + key) - 0.5) * 0.09;
	float d2 = abs(p.x - x2);
	a += step(p.y, cut) * smoothstep(0.12, 0.3, p.y) * (smoothstep(0.0055, 0.001, d2) * 0.9 + exp(-d2 * 46.0) * 0.14);
	a *= bolt * smoothstep(0.02, 0.10, p.y) * smoothstep(1.0, 0.80, p.y);
	vec2 q = (p - vec2(0.0, 0.62)) * vec2(1.0, 1.35);
	float sheet = max(0.0, 1.0 - length(q)) ;
	a += sheet * sheet * 0.34;
	ALBEDO = vec3(0.60, 0.46, 1.0) * a * on;
}
"


static var _bolt: Shader


## What is written in here and not in a file. The game draws it once behind the shut box, so that nothing stutters later.
func shaders() -> Array:
	if _bolt == null:
		_bolt = Shader.new()
		_bolt.code = BOLT
	return [_bolt]


func _storm(n: Node3D, a: Landmarks.Actor) -> void:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(620.0, 420.0)
	q.center_offset = Vector3(0, 150.0, 0)
	m.mesh = q
	var mat := ShaderMaterial.new()
	mat.shader = shaders()[0]
	mat.render_priority = -41
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-400, -200, -10), Vector3(800, 800, 20))
	n.add_child(m)
	a.data["bolt"] = m


func _flash(a: Landmarks.Actor, t: float) -> void:
	var m: MeshInstance3D = a.data.bolt
	var step := floorf(t / 7.3)
	var h1 := fposmod(sin(step * 12.9898) * 43758.5453, 1.0)
	var h2 := fposmod(sin(step * 78.233) * 12543.123, 1.0)
	var u := t - step * 7.3 - 1.0 - 4.0 * h1
	var on := 0.0
	if u > 0.0 and u < 0.9:
		on = exp(-u * 9.0) + 0.8 * exp(-absf(u - 0.20) * 22.0) + 0.5 * exp(-absf(u - 0.42) * 12.0)
	m.visible = on > 0.02
	if not m.visible:
		return
	var mat: ShaderMaterial = m.material_override
	mat.set_shader_parameter("on", on * 0.9)
	mat.set_shader_parameter("bolt", 1.0 if h2 > 0.35 else 0.0)
	mat.set_shader_parameter("key", step * 0.731)
	var hw := stage.half_width_at(-650.0)
	m.position = Vector3(stage.view.x + (h2 * 1.7 - 0.85) * hw, stage.view.y - 20.0, -650.0)
	if u < 0.05 and h2 > 0.35 and lm.session:
		Audio.sfx("thunder", 0.10 + 0.10 * h1, 0.8 + 0.3 * h1, 3.0)


# --- machines --------------------------------------------------------------------------------------------------------------------------

const TUNE := [0, 2, 4, 7, 9, 12, 14]                  ## what the cylinders whistle, in half tones


## Seven cylinders and one tune. The second organ can be played: whatever flies past its pipes presses the keys.
func make_organ(a: Landmarks.Actor) -> Node3D:
	var n := box("cx_organ", true)
	if n == null:
		return null
	for i in 7:
		hang(n, "cx_piston", "Piston%d" % i, Vector3.ZERO, true)
	n.position = Vector3(a.x, -0.05, -21.0)
	a.data["hit"] = PackedFloat32Array([0, 0, 0, 0, 0, 0, 0])
	return n


func play_organ(a: Landmarks.Actor, dt: float) -> void:
	if a.data.get("keys", false) and _keys(a, dt):
		return
	var t := Stage.now
	var hit: PackedFloat32Array = a.data.hit
	for i in 7:
		var top := 12.0 + 2.2 * i
		var u := fposmod(t * 0.55 - i * 0.143, 1.0)
		var k := smoothstep(0.0, 0.10, u) * (1.0 - smoothstep(0.18, 0.72, u))
		var rod := a.node.get_node("Piston%d" % i) as Node3D
		rod.position = Vector3(-14.4 + 4.8 * i, lerpf(rod.position.y, top - 0.6 + 4.4 * k, 1.0 - exp(-dt * 40.0)), -3.0)
		var n := floorf(t * 0.55 - i * 0.143 - 0.08)
		if n != hit[i]:
			hit[i] = n
			if in_view(a.x):
				var at := Vector3(a.x - 14.4 + 4.8 * i, top + 1.0, -21.6)
				for j in 3:
					fx.put(Fx.PUFF, at + Vector3((j - 1) * 1.1, 0.2, 0.0), Vector3((j - 1) * 3.0, 4.0 + j, 0.0), 1.7, 1.3, Color("#cbb6b4"), 0.0, -2.0, 1.6)
				sound("puff", a.x, 0.22, 0.6 + 0.09 * i)
	a.data.hit = hit


## True while somebody is playing. A key is down as long as the plane is in front of its cylinder, seen from where we sit.
func _keys(a: Landmarks.Actor, dt: float) -> bool:
	var p := stage.plane_at
	var x := stage.view.x + (p.x - stage.view.x) * (stage.view.z + 21.0) / stage.view.z - a.x
	var play: float = move_toward(a.data.get("play", 0.0), 1.0 if absf(x) < 26.0 and lm.session != null else 0.0, dt * 2.0)
	a.data["play"] = play
	if play <= 0.0:
		return false
	if not a.data.has("down"):
		a.data["down"] = PackedFloat32Array([0, 0, 0, 0, 0, 0, 0])
	var down: PackedFloat32Array = a.data.down
	for i in 7:
		var on := absf(x + 14.4 - 4.8 * i) < 2.4
		var top := 12.0 + 2.2 * i
		if on and down[i] < 0.05:
			down[i] = 0.06
			sound("chirp", a.x, 0.55, 0.5 * pow(2.0, TUNE[i] / 12.0), 120.0)
			sound("puff", a.x, 0.3, 0.8)
			for j in 5:
				fx.put(Fx.PUFF, Vector3(a.x - 14.4 + 4.8 * i + (j - 2) * 0.7, top + 3.0, -21.6), Vector3((j - 2) * 2.4, 9.0 - absf(j - 2.0) * 2.0, 0.0), 2.1, 1.5, Color("#e2cdbd"), 0.0, -2.0, 1.8)
			fx.put(Fx.RING, Vector3(a.x - 14.4 + 4.8 * i, top + 1.0, -17.4), Vector3.ZERO, 3.4, 0.4, [ORANGE, LIME, CRIMSON][i % 3], 1.0)
		down[i] = move_toward(down[i], 1.0 if on else 0.0, dt * (9.0 if on else 2.2)) if on or down[i] > 0.0 else 0.0
		var rod := a.node.get_node("Piston%d" % i) as Node3D
		rod.position = Vector3(-14.4 + 4.8 * i, lerpf(rod.position.y, top - 0.6 + 5.2 * smoothstep(0.0, 1.0, down[i]), 1.0 - exp(-dt * 26.0)), -3.0)
	a.data["down"] = down
	return true


## It has been swinging since before anybody was late.
func make_pendulum(a: Landmarks.Actor) -> Node3D:
	var n := box("cx_pframe", true)
	if n == null:
		return null
	hang(n, "cx_pendulum", "Swing", Vector3(0.0, 58.0, 0.6), true)
	n.position = Vector3(a.x, -0.05, -20.0)
	return n


func play_pendulum(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	(a.node.get_node("Swing") as Node3D).rotation.z = 0.27 * sin(t * 0.95 + a.x)
	var side := signf(cos(t * 0.95 + a.x))
	if side != float(a.data.get("side", 0.0)):
		a.data["side"] = side
		sound("tick", a.x, 0.5, 0.5, 110.0)


## Light bulbs on their way to an exam. One in five fails.
func make_bulbs(a: Landmarks.Actor) -> Node3D:
	if not kit.has("cx_rail"):
		return null
	var n := Node3D.new()
	var runs: int = a.data.get("n", 3)
	for i in runs:
		var r := box("cx_rail", true)
		r.position = Vector3(12.0 + i * 24.0, 23.0, 0.0)
		n.add_child(r)
	hang(n, "cx_tester", "Tester", Vector3(36.0, 0.0, 0.0), true)
	for i in runs * 4 + 1:
		var b := hang(n, "cx_bulb", "Bulb%d" % i, Vector3.ZERO, true)
		hang(b, "cx_bulb_lit", "Lit")
	n.position = Vector3(a.x, -0.05, -19.6)
	return n


func play_bulbs(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now / 1.7
	var step := floorf(t)
	var f := t - step
	var e := smoothstep(0.0, 0.45, f)
	var runs: int = a.data.get("n", 3)
	var built := stage.front > a.x + runs * 24.0 + 30.0
	for j in runs * 4 + 1:
		var b := a.node.get_node("Bulb%d" % j) as Node3D
		var lit := b.get_node("Lit") as Node3D
		var x := (j + e) * 6.0 - 6.0
		var id := j - int(step)
		var bad := posmod(id * 7 + 3, 5) == 0
		var done := x > 36.0 - 0.1
		var y := 23.0
		if bad and x > 36.5:                          # it falls, and nobody says a word
			var u := (x - 36.5) / 6.0 + (f if j * 6 > 36 else 0.0)
			y -= 26.0 * u * u
		b.position = Vector3(x, y, -1.6)
		b.rotation.z = -0.34 * exp(-maxf(f - 0.30, 0.0) * 5.0) * sin(maxf(f - 0.30, 0.0) * 19.0)
		b.visible = built and x > 0.4 and x < runs * 24.0 - 0.4 and y > 4.0
		lit.visible = done and not bad
		if done and x < 36.5 and f > 0.45 and f < 0.52 and int(a.data.get("last", -1)) != int(step):
			a.data["last"] = int(step)
			if in_view(a.x + 36.0):
				fx.put(Fx.RING, Vector3(a.x + 36.0, 16.0, -17.0), Vector3.ZERO, 6.0, 0.4, CRIMSON if bad else WARM, 1.0)
				sound("deny" if bad else "tick", a.x + 36.0, 0.25, 0.8)


## Two masts that collect weather and pass it on.
func make_masts(a: Landmarks.Actor) -> Node3D:
	if not kit.has("cx_mast"):
		return null
	var n := Node3D.new()
	hang(n, "cx_mast", "MastA", Vector3.ZERO, true)
	hang(n, "cx_mast", "MastB", Vector3(46.0, 0.0, 0.0), true)
	var c := hang(n, "cx_arc", "Arc", Vector3(0.0, 42.4, -0.6))
	c.visible = false
	n.position = Vector3(a.x, -0.05, -21.0)
	return n


func play_masts(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var near := clampf(1.0 - absf(stage.plane_at.x - a.x - 23.0) / 70.0, 0.0, 1.0)
	var every := lerpf(2.6, 1.1, near)
	var u := fposmod(t, every)
	var k := floorf(t * 15.0)
	var h := fposmod(sin(k * 12.9898) * 43758.5453, 1.0)
	var arc := a.node.get_node("Arc") as Node3D
	arc.visible = u < 0.62 and h > 0.24 and stage.front > a.x + 70.0
	if arc.visible:
		arc.scale.y = (1.0 if h > 0.6 else -1.0) * (0.6 + 0.7 * fposmod(h * 7.0, 1.0))
		arc.position.x = 0.0 if fposmod(h * 13.0, 1.0) > 0.5 else 46.0
		arc.scale.x = 1.0 if arc.position.x < 1.0 else -1.0
	var n := floorf(t / every)
	if u < 0.1 and n != float(a.data.get("n", -1.0)):
		a.data["n"] = n
		if in_view(a.x + 23.0):
			for s in 2:
				var at := Vector3(a.x + 46.0 * s, 42.4, -21.0)
				fx.put(Fx.RING, at, Vector3.ZERO, 5.0, 0.4, Color("#cfc0ff"), 1.0)
				for i in 5:
					fx.put(Fx.SPARK, at, fx.dir() * fx.r(6.0, 18.0), 0.3, 0.7, Color("#cfc0ff"), 1.0, 9.0, 1.0)
			sound("bolt", a.x + 23.0, 0.30, 0.8)


const LETTERS := [
	["TIME FLIES. HOLD ON TO YOUR HAT.", "DEAR MOON, SORRY WE ARE LATE.", "THE MAIL IS ON ITS WAY.", "P.S. MIND THE GEARS."],
	["NEARLY THERE. DO NOT LOOK DOWN.", "THE FOREMAN SAYS HELLO.", "TICK TOCK TICK TOCK TICK", "PLEASE PUNCH IN."],
]
const ABOUT := ["DEAR YOU: %s METRES ALREADY!", "%s METRES. NOT BAD FOR PAPER.", "SEEN: ONE LETTER. %s METRES."]
const BARS := 14
const REST := 20                                       ## that many beats between two lines, most of them for reading


## Somebody writes a letter with a bridge. The bars lie in their basket until they are needed.
func make_typist(a: Landmarks.Actor) -> Node3D:
	var n := box("cx_typist", true)
	if n == null:
		return null
	var c := hang(n, "cx_carriage", "Carriage", Vector3(0.0, 26.0, -3.4), true)
	var l := Label3D.new()
	l.font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
	l.font_size = 160
	l.pixel_size = 0.0155
	l.modulate = Color("#241a24")
	l.outline_size = 0
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.render_priority = 11
	l.position = Vector3(0.0, 1.2, 0.12)
	l.name = "Page"
	c.add_child(l)
	for i in BARS:
		hang(n, "cx_typebar_" + "tik"[i % 3], "Bar%d" % i, Vector3.ZERO, true)
	n.position = Vector3(a.x, -0.05, -23.0)
	return n


## When somebody flies past, the machine leaves its letter and writes about that. Quickly, he will be gone in a moment.
func _note(a: Landmarks.Actor) -> String:
	var s := lm.session
	var d := stage.plane_at.x - a.x
	var note: String = a.data.get("note", "")
	if absf(d) > 300.0:
		a.data["told"] = false
	var m := absf(s.world_x() - s.x0) if s and s.active() else 0.0
	if note == "" and m > 200.0 and d > -80.0 and d < 0.0 and not a.data.get("told", false):
		note = "%s METRES. THAT IS A RECORD!" if m > float(Game.d.best) and float(Game.d.best) > 20.0 else str(ABOUT[int(m) % ABOUT.size()])
		note = note % Ui.num(int(m))
		a.data.merge({"note": note, "from": Stage.now, "told": true}, true)
	elif note != "" and Stage.now - float(a.data.from) > note.length() / 9.0 + 4.5:
		note = ""
		a.data["note"] = ""
	return note


func play_typist(a: Landmarks.Actor, dt: float) -> void:
	var lines: Array = LETTERS[int(a.data.get("v", 0)) % LETTERS.size()]
	var t := Stage.now * 3.8
	var note := _note(a)
	if note != "":
		lines = [note]
		t = minf((Stage.now - float(a.data.from)) * 9.0, note.length() + 9.0)
	# where in the letter are we?
	var total := 0
	for s: String in lines:
		total += s.length() + REST
	var k := fposmod(t, float(total))
	var line := 0
	while k > (lines[line] as String).length() + REST:
		k -= (lines[line] as String).length() + REST
		line += 1
	var text: String = lines[line]
	var c := a.node.get_node("Carriage") as Node3D
	var page := c.get_node("Page") as Label3D
	var done := clampi(int(k), 0, text.length())
	var f := k - floorf(k)
	var font: Font = page.font
	var px := page.pixel_size
	var whole := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, page.font_size).x * px
	var typed := font.get_string_size(text.left(done), HORIZONTAL_ALIGNMENT_LEFT, -1, page.font_size).x * px
	var before := font.get_string_size(text.left(maxi(done - 1, 0)), HORIZONTAL_ALIGNMENT_LEFT, -1, page.font_size).x * px
	var x := whole * 0.5 - lerpf(before, typed, smoothstep(0.0, 0.5, f))
	var u := maxf(k - text.length(), 0.0)
	if u > 0.0:                                       # the whole line to the middle, where it can be read, and back to the start with a bang
		var next: String = lines[(line + 1) % lines.size()]
		var w2 := font.get_string_size(next, HORIZONTAL_ALIGNMENT_LEFT, -1, page.font_size).x * px
		x = lerpf(lerpf(-whole * 0.5, 0.6, smoothstep(0.5, 4.0, u)), w2 * 0.5, smoothstep(REST - 5.0, REST - 0.5, u))
	c.position.x = lerpf(c.position.x, x, 1.0 - exp(-dt * 40.0))
	page.text = text.left(done)
	page.position.x = -whole * 0.5 - 0.6
	page.position.y = 1.2 + 0.9 * minf(u, 1.0)
	page.modulate.a = 1.0 - smoothstep(REST - 5.5, REST - 3.5, u)
	var letter := text.unicode_at(done) if done < text.length() else 32
	var hot := posmod(letter * 5 + done, BARS) if letter != 32 and k < text.length() else -1
	for i in BARS:
		var al := deg_to_rad(198.0 + 144.0 * i / (BARS - 1))
		var out := Vector3(cos(al), sin(al), 0.0)
		var up := 0.0
		if i == hot:
			up = smoothstep(0.42, 0.92, f)
		elif i == int(a.data.get("was", -1)):
			up = 1.0 - smoothstep(0.0, 0.4, f)
		var phi := lerpf(PI - 0.25, 0.0, up)              # from its cushion over our heads onto the paper
		var bx := -out * cos(phi) + Vector3.BACK * sin(phi)
		var by := Vector3(-out.y, out.x, 0.0) * -1.0
		var bar := a.node.get_node("Bar%d" % i) as Node3D
		bar.transform = Transform3D(Basis(bx, by, bx.cross(by)), Vector3(0.0, 26.0, -2.4) + out * 9.2)
	if done != int(a.data.get("done", -1)):
		a.data["done"] = done
		a.data["was"] = a.data.get("hot", -1)
		if in_view(a.x, 0.0) and done > 0:
			sound("type" if done < text.length() else "bell", a.x, 0.4, 0.7, 80.0)
	if hot >= 0:
		a.data["hot"] = hot


## One a minute, says the sign. It has not looked at a clock for years.
func make_press(a: Landmarks.Actor) -> Node3D:
	var n := box("cx_press", true)
	if n == null:
		return null
	hang(n, "cx_ram", "Ram", Vector3(0.0, 14.0, -2.4), true)
	n.position = Vector3(a.x, -0.05, -20.4)
	return n


func play_press(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now / 2.2
	var u := fposmod(t, 1.0)
	var y := lerpf(4.3, 13.6, smoothstep(0.16, 0.86, u))
	if u > 0.92:
		var f := (u - 0.92) / 0.08
		y = lerpf(13.6, 4.3, f * f)
	elif u < 0.12:
		y = 4.3 + 0.5 * absf(sin(u / 0.12 * PI)) * (1.0 - u / 0.12)
	(a.node.get_node("Ram") as Node3D).position.y = y
	var n := floorf(t)
	if n != float(a.data.get("n", -1.0)):
		a.data["n"] = n
		if in_view(a.x) and stage.front > a.x + 20.0:
			var at := Vector3(a.x, 4.2, -18.6)
			for i in 14:
				var v := Vector3(fx.r(-1.0, 1.0) * 15.0, fx.r(4.0, 15.0), fx.r(0.0, 5.0))
				fx.put(Fx.SPARK if i % 3 else Fx.STREAK, at, v, fx.r(0.2, 0.45), fx.r(0.5, 1.1), WARM if i % 2 else ORANGE, 1.0, 16.0, 0.8, 0.0, 0.2)
			fx.put(Fx.RING, at, Vector3.ZERO, 7.0, 0.3, ORANGE, 1.0)
			var near := near(a, 60.0)
			if near > 0.0:
				stage.shake(0.35 * near)
			sound("stamp", a.x, 0.8, 0.55)


# --- the Foreman -------------------------------------------------------------------------------------------------------------------------

const CRANK := Vector2(32.6, 25.4)


## Sixty metres of overtime. He knows how late you are, to the second.
func make_foreman(a: Landmarks.Actor) -> Node3D:
	var n := box("cx_foreman", true)
	if n == null:
		return null
	var head: Node3D
	if a.data.get("nap", false) and kit.has("cx_fhead"):              # eyelids of his own
		a.data["lids"] = kit.own({"grow": 1.0, "doze": 1.0})
		head = kit.piece("cx_fhead", true, a.data.lids)
		head.name = "Head"
		n.add_child(head)
	else:
		head = hang(n, "cx_fhead", "Head", Vector3(0.0, 45.4, 2.8), true)
	hang(head, "cx_fjaw", "Jaw", Vector3(0.0, 4.0, 0.0), true)
	hang(head, "cx_fbrow", "Brow0", Vector3(-4.9, 15.5, 3.4), true)
	hang(head, "cx_fbrow", "Brow1", Vector3(4.9, 15.2, 3.4), true)
	hang(head, "cx_fhand", "Hand", Vector3(-4.9, 12.2, 1.5), true)
	var wheels: Array[Dictionary] = [{"id": "cx_fcrank", "at": CRANK, "k": 1.0, "o": 0.0}]
	wheels.append(mesh_with(wheels[0], "cx_gear_m", -34.0))
	n.position = Vector3(a.x, low(a.x - 11.0, a.x + 11.0) - 0.05, -27.0)
	for i in 2:
		var at: Vector2 = wheels[i].at
		hang(n, wheels[i].id, "Wheel%d" % i, Vector3(at.x, at.y, -1.8), true)
		stand(n, i, at, -1.8)
	hang(n, "cx_farm", "Arm0", Vector3.ZERO, true)
	hang(n, "cx_fgrip", "Fore0", Vector3.ZERO, true)
	hang(n, "cx_farm", "Arm1", Vector3.ZERO, true)
	hang(n, "cx_fpoint", "Fore1", Vector3.ZERO, true)
	a.data["wheels"] = wheels
	a.data["look"] = Vector2.ZERO
	return n


func play_foreman(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	var near := smoothstep(0.0, 0.55, near(a, 95.0))
	var eye: Vector2 = a.data.look
	eye = eye.lerp(Vector2(clampf((p.x - a.x) / 60.0, -1.0, 1.0), clampf((p.y - 52.0) / 60.0, -1.0, 1.0)), 1.0 - exp(-dt * 4.0))
	a.data.look = eye
	# he cranks in pushes, and slows down when there is something to look at. The one on the late shift has fallen asleep:
	# he wakes with a start, has always been working, and looks at his watch
	var wake := 1.0
	var jolt := 0.0
	if a.data.get("nap", false):
		var was: float = a.data.get("wake", 0.0)
		var here := absf(p.x - a.x) < 58.0
		wake = move_toward(was, 1.0 if here else 0.0, dt * (3.5 if here else 0.3))
		near *= wake
		a.data["wake"] = wake
		if here and was < 0.05 and wake >= 0.05:
			a.data["jolt"] = t
			sound("bolt", a.x, 0.9, 0.55, 140.0)
			stage.shake(0.25)
		jolt = exp(-maxf(t - float(a.data.get("jolt", -99.0)), 0.0) * 2.6)
	var doze := 1.0 - smoothstep(0.0, 1.0, wake)
	var speed := lerpf(1.0, 0.35, near) if not a.data.has("nap") else lerpf(0.0, 2.1, wake)
	a.data["crank"] = float(a.data.get("crank", t)) + dt * speed
	var c: float = a.data.crank
	var turn := -(c * 1.15 + 0.28 * sin(c * 2.3))
	turn_wheels(n, a.data.wheels, turn)
	var heave := 0.5 + 0.5 * sin(turn)
	var head := n.get_node("Head") as Node3D
	var breath := sin(t * 1.1)
	head.position.y = 45.2 + 0.35 * sin(c * 2.3) + 0.4 * near + 3.2 * jolt * absf(cos(t * 7.0)) - doze * (1.5 - 0.5 * breath)
	head.position.z = 2.8 + 1.4 * doze
	head.rotation = Vector3(-eye.y * 0.14, eye.x * 0.40, -eye.x * 0.05 + 0.035 * sin(c * 1.15)).lerp(Vector3(0.13 - 0.03 * breath, -0.10, 0.15), doze)
	# the jaw: chews on the job, clacks when he has something to say
	var clack := absf(sin(t * 8.5)) * step_(sin(t * 1.9) + 0.35)
	(head.get_node("Jaw") as Node3D).position.y = 4.0 - lerpf(lerpf(0.35 + 0.30 * sin(c * 2.3), 2.5 * clack, near), 1.1 + 0.9 * breath, doze) - 1.6 * jolt
	var lift := near * 1.0 + 0.25 * sin(t * 0.7)
	var b0 := head.get_node("Brow0") as Node3D
	var b1 := head.get_node("Brow1") as Node3D
	b0.position.y = 15.2 + lift
	b1.position.y = 15.2 + lift * 0.4 - 0.5 * near
	b0.rotation.z = 0.10 + 0.10 * sin(t * 0.9) + 0.15 * near
	b1.rotation.z = -0.10 - 0.28 * near
	if a.data.has("lids"):
		(a.data.lids[0] as ShaderMaterial).set_shader_parameter("doze", doze)
		b0.position.y += 1.8 * jolt - 1.7 * doze
		b1.position.y += 1.8 * jolt - 1.2 * doze
		if doze > 0.9 and breath > 0.97 and t - float(a.data.get("snore", 0.0)) > 3.0 and in_view(a.x):
			a.data["snore"] = t
			sound("snore", a.x, 1.0, 0.55, 150.0)
			for i in 3:
				fx.put(Fx.PUFF, head.global_position + Vector3(3.0 + i, 0.5 + i * 0.8, 6.0), Vector3(1.6, 2.6 + i * 0.5, 0.4), 1.0 + i * 0.55, 3.2, Color("#d8c3b8"), 0.0, -0.3, 0.5, 0.2, 0.0, 0.4, i * 0.35)
	(head.get_node("Hand") as Node3D).rotation.z = -TAU * tick(strike_time()) / EVERY     # one round from strike to strike
	reach_for(n, 0, Vector2(14.2, 37.6 + 0.3 * heave), CRANK + Vector2.from_angle(turn) * 7.0, -1.0, 16.0, 15.0)
	var tap := absf(sin(t * 5.2)) * 2.0
	var hip := Vector2(-13.2, 24.6 + 0.3 * sin(c * 2.3))
	var watch := Vector2(-6.4 - tap, 32.2 + tap * 0.3)
	reach_for(n, 1, Vector2(-14.2, 37.6), hip.lerp(watch, near), -1.0, 16.0, 15.0)
	if near > 0.5 and tap < 0.25 and t - float(a.data.get("tap", 0.0)) > 0.35:
		a.data["tap"] = t
		sound("tick", a.x, 0.7, 1.5, 110.0)


static func step_(v: float) -> float:
	return 1.0 if v > 0.0 else 0.0


# --- the clock -----------------------------------------------------------------------------------------------------------------------------

const DIAL := Vector3(0.0, 20.0, 0.0)
const STICKS := 6


## The town clock is an alarm clock. It shows the time you really have and strikes every quarter of a minute.
func make_clock(a: Landmarks.Actor) -> Node3D:
	var n := Node3D.new()
	var body := hang(n, "cx_clock", "Body", Vector3.ZERO, true)
	if body == null:
		return null
	for i in 2:
		hang(n, "cx_bell", "Bell%d" % i, Vector3(-4.6 + 9.2 * i, 30.9, -2.0), true)
	hang(n, "cx_hammer", "Hammer", Vector3(0.0, 29.2, -0.4), true)
	hang(n, "cx_hand_h", "Hour", DIAL + Vector3(0, 0, 1.2), true)
	hang(n, "cx_hand_m", "Minute", DIAL + Vector3(0, 0, 1.5), true)
	hang(n, "cx_hand_s", "Second", DIAL + Vector3(0, -2.7, 1.1), true)
	hang(n, "cx_flap", "Flap", Vector3(12.4, 21.6, 1.2), true)
	for i in STICKS * 2:
		hang(n, "cx_stick", "Stick%d" % i)
	var bird := hang(n, "cx_cuckoo", "Bird")
	hang(bird, "cx_beak", "Beak", Vector3(2.7, 1.2, 0.0))
	var lit := hang(n, "cx_clock_lit", "Lit")
	lit.visible = false
	n.position = Vector3(a.x, ground(a.x) - 0.05, -5.0)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"clock":
			act.data["wild"] = Stage.now
			stage.shake(0.7)
			var at := Vector3(act.x, ground(act.x) + 33.0, -2.0)
			fx.confetti(at, 60, 22.0, [WARM, ORANGE, LIME, CRIMSON, Pal.PAPER])
			fx.burst(Vector3(act.x, ground(act.x) + 20.0, -2.0), WARM, 26, 26.0)
			Audio.sfx("strike", 1.0, 1.0))
	return n


func play_clock(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var u := strike_time()
	var wild := 0.0
	if a.data.has("wild"):
		wild = clampf(1.0 - (t - float(a.data.wild)) / 5.0, 0.0, 1.0)
	var home := ground(a.x) - 0.05
	var on := u < STRIKE or wild > 0.0
	# what is about to happen: the door opens, the bird comes out, the hammer trembles
	var out := smoothstep(EVERY - 1.5, EVERY - 0.3, u) + (1.0 - smoothstep(STRIKE + 0.1, STRIKE + 0.9, u))
	var door := smoothstep(EVERY - 2.1, EVERY - 1.6, u) + (1.0 - smoothstep(STRIKE + 0.8, STRIKE + 1.3, u))
	if wild > 0.0:
		door = 1.0
		out = maxf(out, 0.65 + 0.35 * sin((t - float(a.data.wild)) * 11.0))
	out = clampf(out, 0.0, 1.0)
	door = clampf(door, 0.0, 1.0)
	set_hands(n.get_node("Hour"), n.get_node("Minute"), n.get_node("Second"))
	if wild > 0.0:                                     # time flies
		var w := wild * wild
		(n.get_node("Hour") as Node3D).rotation.z -= w * w * 40.0
		(n.get_node("Minute") as Node3D).rotation.z -= w * w * 190.0
	(n.get_node("Flap") as Node3D).rotation.z = door * 2.0
	# the lattice: crossed sticks that push the bird out
	var fold := lerpf(1.36, 0.52, out)                 # angle of each stick
	var cell := 3.0 * cos(fold)
	var x0 := lerpf(2.6, 10.6, out)                    # folded up it hides behind the dial
	for i in STICKS:
		for s in 2:
			var k := n.get_node("Stick%d" % (i * 2 + s)) as Node3D
			k.position = Vector3(x0 + cell * (i + 0.5), 20.0, -0.2 + 0.12 * s)
			k.rotation.z = fold if s else -fold
			k.visible = door > 0.02
	var bird := n.get_node("Bird") as Node3D
	var peep := absf(sin(u * PI / 0.6)) if u < STRIKE else 0.0
	if wild > 0.0:
		peep = absf(sin(t * 14.0))
	bird.position = Vector3(x0 + cell * STICKS + 1.6, 20.0 + 0.35 * peep, 0.1)
	bird.rotation.z = 0.16 * peep
	bird.visible = door > 0.02
	(bird.get_node("Beak") as Node3D).rotation.z = -0.65 * peep
	# the strike
	var hammer := n.get_node("Hammer") as Node3D
	var swing := 0.0
	if on:
		swing = 0.36 * sin(t * 30.0)
	elif u > EVERY - 1.0:
		swing = 0.07 * sin(t * 40.0)
	hammer.rotation.z = swing
	for i in 2:
		var hit := maxf(0.0, (1.0 if i == 0 else -1.0) * sin(t * 30.0)) if on else 0.0
		var b := n.get_node("Bell%d" % i) as Node3D
		b.rotation.z = deg_to_rad(18.0 if i == 0 else -18.0) + (0.05 if i == 0 else -0.05) * hit
	var shake := (0.10 if u < STRIKE else 0.0) * (1.0 - 0.5 * u / STRIKE) + 0.22 * wild
	n.position = Vector3(a.x + shake * sin(t * 57.0), home + absf(shake * sin(t * 49.0)), -5.0)
	n.rotation.z = shake * 0.05 * sin(t * 43.0)
	var lit := n.get_node("Lit") as Node3D
	lit.visible = on and (fposmod(t * 8.0, 1.0) < 0.72 or u < 0.25)
	if u < STRIKE and in_view(a.x, 0.0):
		var ring := floorf(u / 0.3)
		if ring != float(a.data.get("ring", -1.0)):
			a.data["ring"] = ring
			for s in 2:
				fx.put(Fx.RING, Vector3(a.x - 4.6 + 9.2 * s, home + 33.0, -8.8), Vector3.ZERO, 9.0, 0.5, WARM if s else ORANGE, 0.9)      # from behind the bells
			if ring == 0.0:
				sound("strike", a.x, 1.0, 1.0, 170.0)
	elif u >= STRIKE:
		a.data["ring"] = -1.0


# --- the ornithopter ---------------------------------------------------------------------------------------------------------------------------

## A clothes peg, an umbrella and a great deal of confidence. Keeps the letter company for a while.
func make_ornithopter(a: Landmarks.Actor) -> Node3D:
	var n := box("cx_orni")
	if n == null:
		return null
	for i in 2:
		hang(n, "cx_wing", "Wing%d" % i, Vector3(0.4, 1.0, 0.6 - 1.2 * i))
	a.data["at"] = Vector2(a.x - 70.0, a.data.y)
	a.data["v"] = Vector2(8.0, 0.0)
	n.position = Vector3(a.x - 70.0, a.data.y, -4.2)
	return n


func play_ornithopter(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var at: Vector2 = a.data.at
	var v: Vector2 = a.data.v
	var p := stage.plane_at
	# beside the letter, a little ahead and above; it cannot keep up for long and stays in its own sky
	var goal := Vector2(a.x + 26.0 * sin(t * 0.21), float(a.data.y) + 3.0 * sin(t * 0.5))
	if absf(p.x - a.x) < 110.0:
		goal = Vector2(clampf(p.x + 9.0, a.x - 90.0, a.x + 120.0), clampf(p.y + 5.5, 20.0, 60.0))
	var want := ((goal - at) * 1.1).limit_length(24.0)
	v = v.lerp(want, 1.0 - exp(-dt * 1.8))
	at += v * dt
	a.data.at = at
	a.data.v = v
	var beat := float(a.data.get("beat", 0.0)) + dt * (6.2 + 2.4 * clampf(v.length() / 20.0, 0.0, 1.0) + clampf(v.y * 0.08, 0.0, 1.5))
	a.data["beat"] = beat
	var flap := sin(beat)
	a.node.position = Vector3(at.x, at.y - 0.55 * sin(beat - 0.6), -4.2)
	# leaning over towards us, so that its wings can be seen when they are level
	a.node.rotation = Vector3(0.30 + 0.08 * sin(t * 0.8), 0.26, clampf(v.y * 0.03, -0.3, 0.3) + 0.05 * sin(t * 1.3) + 0.04)
	for i in 2:
		var w := a.node.get_node("Wing%d" % i) as Node3D
		var lift := 0.24 + 0.80 * flap
		# the far wing is the near one turned round, so its ribs point away from us
		w.rotation = Vector3(-lift, 0.0, 0.0) if i == 0 else Vector3(lift, 0.0, 0.0)
		w.scale = Vector3(1.0, 1.0, 1.0 if i == 0 else -1.0)


# --- the way out ---------------------------------------------------------------------------------------------------------------------------------

## The Punch Clock. The letter is the card.
func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("cx_gate"):
		return null
	var n := box("cx_gate", true)
	n.add_child(box("cx_gate_front", true))
	hang(n, "cx_stamp", "Stamp", Vector3(30.0, 31.0, -12.0), true)
	hang(n, "cx_hand_h", "Hour", Vector3(53.4, 47.4, 5.3), true)
	hang(n, "cx_hand_m", "Minute", Vector3(53.4, 47.4, 5.6), true)
	var wheels: Array[Dictionary] = [{"id": "cx_gear_m", "at": Vector2(56.6, 9.6), "k": 1.0, "o": 0.0}]
	wheels.append(mesh_with(wheels[0], "cx_gear_s", 203.0))
	for i in 2:
		var at: Vector2 = wheels[i].at
		hang(n, wheels[i].id, "Wheel%d" % i, Vector3(at.x, at.y, -18.0), true)
	a.data["wheels"] = wheels
	var lit := hang(n, "cx_gate_lit", "Lit")
	lit.visible = false
	hang(n, "cx_gate_late", "Late")
	n.position = Vector3(a.x - 4.0, -0.05, 0.0)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"gate":
			act.data["t0"] = Stage.now)
	return n


func play_gate(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	set_hands(n.get_node("Hour"), n.get_node("Minute"))
	var u := t - float(a.data.t0) if a.data.has("t0") else -1.0
	turn_wheels(n, a.data.wheels, -(t * 0.7 if u < 0.0 else t * 0.7 + u * 2.6))
	var stamp := n.get_node("Stamp") as Node3D
	var lit := n.get_node("Lit") as Node3D
	var y := 31.0 + 1.2 * sin(t * 0.9)
	if n.has_node("Late"):
		(n.get_node("Late") as Node3D).visible = u < 0.2 or (u < 0.8 and fposmod(u * 9.0, 1.0) > 0.6)
	if u >= 0.0:
		lit.visible = u > 0.5 or fposmod(u * 9.0, 1.0) < 0.5
		var x := clampf(stage.plane_at.x - n.position.x + 2.0, 12.0, 52.0)
		stamp.position.x = lerpf(stamp.position.x, x, 0.3) if u < 0.16 else stamp.position.x
		var low := clampf(stage.plane_at.y + 2.0, 2.0, 18.0)
		var k := smoothstep(0.10, 0.22, u) - smoothstep(0.75, 1.9, u)
		y = lerpf(y, low, k)
		if u > 0.20 and not a.data.get("hit", false):
			a.data["hit"] = true
			stage.shake(0.8)
			var at := Vector3(stamp.position.x + n.position.x, low, -9.0)
			fx.put(Fx.RING, at, Vector3.ZERO, 12.0, 0.45, CRIMSON, 1.0)
			fx.confetti(at, 40, 20.0, [Pal.PAPER, WARM, LIME, CRIMSON])
			Audio.sfx("stamp", 1.0, 0.7)
	else:
		a.data.erase("hit")
	stamp.position.y = y


# --- where the winds come from --------------------------------------------------------------------------------------------------------------------

func air_source(kind: StringName, half: float) -> Node3D:
	match kind:
		&"jet":
			var n := box("cx_fans", true)
			if n == null:
				return null
			n.scale = Vector3.ONE * (half / 7.0)
			for i in 2:
				var hub := Node3D.new()
				hub.rotation.y = deg_to_rad(48.0)
				hub.position = Vector3(0.0, 3.6 - 7.2 * i, 0.0)
				hub.name = "Hub%d" % i
				n.add_child(hub)
				hang(hub, "cx_fan", "Fan", Vector3(0.0, 0.0, -0.9), true)
			return n
		&"thermal", &"vent":
			var n := box("cx_furnace", true)
			if n == null:
				return null
			var s := clampf(half / 7.4, 0.6, 1.5)
			n.scale = Vector3(s, lerpf(s, 1.0, 0.5), 1.0)
			for i in 6:
				hang(n, "cx_flame", "Flame%d" % i, Vector3(-5.3 + 2.12 * i, 2.7, 0.5 - 0.9 * (i % 2)))
			return n
		&"devil":
			var n := Node3D.new()
			var top := hang(n, "cx_top", "Top", Vector3.ZERO, true)
			if top == null:
				n.free()
				return null
			top.scale = Vector3.ONE * 1.35
			return n
		&"sink", &"rain":
			var n := box("cx_sink", true)
			if n == null:
				return null
			n.scale = Vector3.ONE * clampf(half / 9.5, 0.7, 1.4)
			hang(n, "cx_bellows", "Bag", Vector3(0.0, 2.6, 0.2), true)
			return n
	return null


func play_air_source(kind: StringName, node: Node3D, on: float, dt: float) -> void:
	var t := Stage.now
	match kind:
		&"jet":
			node.rotation.z = 0.035 * sin(t * 0.9 + node.global_position.x)
			for i in 2:
				(node.get_node("Hub%d/Fan" % i) as Node3D).rotation.z -= dt * (9.0 + 7.0 * on)
		&"thermal", &"vent":
			for i in 6:
				var f := node.get_node("Flame%d" % i) as Node3D
				var k := 0.75 + 0.30 * sin(t * (7.0 + i * 0.9) + i * 2.3) + 0.15 * sin(t * 17.0 + i)
				f.scale = Vector3(1.0 + 0.18 * sin(t * 9.0 + i), maxf(k * lerpf(0.35, 1.25, on), 0.05), 1.0)
				f.rotation.z = 0.12 * sin(t * 5.0 + i * 1.7)
		&"devil":
			var top := node.get_node("Top") as Node3D
			var lean := 0.13 + 0.05 * sin(t * 1.7)
			top.transform.basis = (Basis(Vector3.UP, t * 1.9) * Basis(Vector3.RIGHT, lean) * Basis(Vector3.UP, -t * 1.9) * Basis(Vector3.UP, -t * 13.0)).scaled(Vector3.ONE * 1.35)
		&"sink", &"rain":
			var u := fposmod(t * 0.42, 1.0)
			var k := smoothstep(0.0, 0.62, u) - smoothstep(0.66, 0.96, u)
			(node.get_node("Bag") as Node3D).scale.y = lerpf(0.42, 1.16, k)
			node.rotation.z = 0.02 * sin(t * 0.7)
