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
const RAIL := 0.46                                    ## the top of a rail above the street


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
		"road": [                                      # the tops of the rails are 0.46 m above the street; "z" puts the wheels right on them
			{"z": -6.8, "y": RAIL, "dir": 1, "speed": [9.0, 10.4], "n": 1, "gap": 12.0,
				"mix": {"kettle+tape+stapler+spools+cuckoo": 2, "kettle+spools+stapler+cuckoo": 1, "kettle+stapler+tape+cuckoo": 1}},
			{"z": -12.6, "y": RAIL, "dir": -1, "speed": [11.0, 12.6], "n": 3, "gap": 7.0, "mix": {"mouse+cheese+cheese": 2, "pump": 1, "sewing": 2}},
			{"z": -13.6, "y": 17.5, "dir": 1, "speed": [3.5, 7.5], "n": 3, "air": true, "stop": INF, "spread": 25.0, "bob": 1.5, "mix": {"watch": 1}},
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


func high(x0: float, x1: float) -> float:
	var y := -INF
	for i in 9:
		y = maxf(y, ground(lerpf(x0, x1, i / 8.0)))
	return y


## How high something with these feet, [[from, to], ...], stands level: on the highest point of the street, as long as its
## foundation, deep metres of it, still reaches the lowest.
func level(feet: Array, deep := 3.5) -> float:
	var hi := -INF
	var lo := INF
	for f: Array in feet:
		hi = maxf(hi, high(f[0], f[1]))
		lo = minf(lo, low(f[0], f[1]))
	return minf(hi, lo + deep)


var _bent: Array = []                                 ## materials for what follows the hills like the street itself

## A set piece that is let into the pavement: the shader bends it with the road, so its node has to be at height 0.
func bent(id: String) -> Node3D:
	if not kit.has(id):
		return null
	if _bent.is_empty():
		var t := gen.terrain
		_bent = kit.own({"grow": 1.0, "bend": 1.0, "road": Vector4(t.a1, t.k1, t.a2, t.k2), "road2": Vector4(t.p1, t.p2, t.length, 0.0)})
	var n := kit.piece(id, true, _bent)
	for c in n.get_children():
		(c as GeometryInstance3D).extra_cull_margin = 80.0
	return n


## Under a foot that has nothing to stand on: a wedge for the slope, and books until it is high enough. x is the middle of the
## foot, top the height it needs, z the front of the pile. The whole works is levelled like this.
func prop_up(n: Node3D, x: float, top: float, wide: float, z: float, deep := 1.0) -> void:
	var fleet := SetKit.get_set("clockworks_v")
	if not fleet.has("cv_wedge"):
		return
	var l := ground(x - wide * 0.5)
	var r := ground(x + wide * 0.5)
	var y := maxf(maxf(l, r), ground(x))
	var w := fleet.piece("cv_wedge", true)
	w.position = Vector3(x, y, z) - n.position
	w.scale = Vector3(wide, absf(l - r) + 0.10, deep)
	if r > l:                                         # its thin end points uphill
		w.rotation.y = PI
		w.position.z -= 2.6 * deep
	n.add_child(w)
	var k := wide / 4.6                               # the bigger the foot, the bigger the books
	var count := ceili((top - y - 0.06) / (0.62 * k))
	for i in count:
		var b := fleet.piece(["cv_book_a", "cv_book_b"][(i + int(absf(x))) % 2], true)
		var h := (top - y) / count
		b.position = Vector3(x + 0.14 * k * sin(i * 2.4 + x), y + i * h, z - 0.10 * absf(sin(i * 1.7 + x))) - n.position
		b.rotation.y = 0.04 * sin(i * 3.1 + x)
		b.scale = Vector3(k, h / 0.62, deep)
		n.add_child(b)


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


## It stops at every cabin to let somebody in. The cabins hang from their pins: they stay behind when it starts, swing on when it
## stops, and rock when a letter goes by.
func play_wheel(a: Landmarks.Actor, dt: float) -> void:
	const ROUND := 7.0                                 # seconds from one stop to the next
	var u := clampf((fposmod(Stage.now, ROUND) / ROUND - 0.22) / 0.78, 0.0, 1.0)
	var at := (floorf(Stage.now / ROUND) + u * u * (3.0 - 2.0 * u)) * TAU / 8.0
	turn_wheels(a.node, a.data.wheels, -at)
	var span := maxf(dt, 1e-3)
	var spin := (at - float(a.data.get("at", at))) / span
	spin = spin if absf(spin) < 1.0 else 0.0
	var push := clampf((spin - float(a.data.get("spin", spin))) / span, -2.0, 2.0)
	a.data["at"] = at
	a.data["spin"] = spin
	var hung: PackedVector2Array = a.data.get("hung", PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]))
	var h := minf(dt, 0.05)
	for i in 8:
		var v := -at + TAU * i / 8.0
		var pin := Vector2(cos(v), sin(v)) * 12.1
		var acc := -pin * spin * spin + Vector2(pin.y, -pin.x) * push      # how the axle carries the pin along
		var wind := 0.12 * sin(Stage.now * 0.9 + i * 2.1)
		if lm.session and lm.session.active():
			wind += 8.0 * clampf(1.0 - (stage.plane_at - Vector2(a.x, a.node.position.y + 20.0) - pin).length() / 16.0, 0.0, 1.0)
		var q := hung[i]                              # angle, and how fast it changes
		q.y += ((-(Rig.G + acc.y) * sin(q.x) - (acc.x - wind) * cos(q.x)) / 3.0 - q.y * 0.55) * h
		q.x = clampf(q.x + q.y * h, -0.7, 0.7)
		hung[i] = q
		var c := a.node.get_node("Cabin%d" % i) as Node3D
		c.position = Vector3(pin.x, 22.0 + pin.y, 3.2)
		c.rotation.z = q.x
	a.data["hung"] = hung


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
				"sew":                                 # a crank drives it, a foot drives the crank, now faster, now slower
					o.y = 0.52 * (1.0 - cos(13.0 * t - 19.0 * cos(t * 0.6 + s * 30.0) + s * 9.0))
				"wind": b = Basis(Vector3.UP, tick(t * 0.9 + s) * PI * 0.5)
				"valve": b = Basis(Vector3.BACK, 2.6 * sin(t * 0.35 + s * 20.0))
				"ring":
					var on := 1.0 if u < STRIKE else 0.0
					b = Basis(Vector3.BACK, 0.42 * sin(t * 26.0 + s * 9.0) * on)
			var tr := p.base[i] * Transform3D(b, o)
			for mm in p.mms:
				mm.set_instance_transform(i, tr)
	_deck_works(pools, t)
	_rails(dt)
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
		if id != "cx_drive" and id != "cx_rod":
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


# --- on the rails --------------------------------------------------------------------------------------------------------------------

const POWER := {"cv_kettle": 2.5, "cv_mouse": 6.5, "cv_pump": 5.5, "cv_sewing": 6.5}      ## watts for every kilo of the train
const PULL := 2.7                                     ## m/s^2: more than that and the wheels would slip
const STEAM := Color("#efe6dc")


## A vehicle on rails. A Rig can do a lot by itself; this one has parts that go with its wheels, sit on one another, run along
## the deck, or hold on to the wagon in front. What they need is written down at the top of art/clockworks_v.py.
class Stock extends Rig:
	const BEND := 3.0                                 ## the street is cut every three metres: between the cuts its rails are straight
	const JOINT := 12.0                               ## one length of rail. Every axle feels where the next one begins

	var ahead: Stock = null                           ## the one it hangs on to
	var cruise := 10.0                                ## what its driver would like to go on the level
	var steam := 0.0                                  ## how hard the engine works, 0..1
	var short := 0.0                                  ## m/s^2 that the engine cannot give on this hill, along the road
	var knock := 0.0                                  ## how much its wheels were kicked by joints since the last picture
	var bite := 0.0                                   ## how hard a jaw has just come down, rad/s
	var above: Array[Vector2] = []                    ## a flyer goes up and over what is here, from x to y along the street
	var _posts := {}                                  ## height of the rails, every BEND metres
	var _arm: Array[Vector2] = []                     ## for parts that sit on others: where their joint has got to, and how fast
	var _arm_v: Array[Vector2] = []

	func _init(d: Dictionary, s := 0.0) -> void:
		super._init(d, s)
		_arm.resize(bits.size())
		_arm_v.resize(bits.size())

	func settle(at: float, road: Callable) -> void:
		super.settle(at, _over.bind(road) if floats else _rail.bind(road))

	func ride(dt: float, nx: float, nv: float, acc: float, road: Callable) -> void:
		knock = 0.0
		bite = 0.0
		if floats:
			super.ride(dt, nx, nv, acc, _over.bind(road))
			return
		for i in _ax.size():
			if floori((x + _ax[i]) / JOINT) != floori((nx + _ax[i]) / JOINT):
				var s := clampf(absf(nv) / 10.0, 0.0, 1.4)
				knock += s
				vy += 0.55 / _ax.size() * s
				w += 0.10 / _ax.size() * s * signf(_ax[i])
		super.ride(dt, nx, nv, acc + short, _rail.bind(road))

	## The way over something is part of the flight path, so the nose goes up and down with it. The gate is 57 m high.
	func _over(q: float, road: Callable) -> float:
		var up := 0.0
		for o in above:
			up = maxf(up, 54.0 * smoothstep(o.x - 138.0, o.x, q) * (1.0 - smoothstep(o.y, o.y + 138.0, q)))
		return road.call(q) + up

	func _rail(q: float, road: Callable) -> float:
		var k := floori(q / BEND)
		return lerpf(_post(k, road), _post(k + 1, road), q / BEND - k)

	func _post(k: int, road: Callable) -> float:
		if not _posts.has(k):
			if _posts.size() > 48:
				_posts.clear()
			_posts[k] = road.call(k * BEND)
		return _posts[k]

	func _loose(dt: float, n: int, h: float) -> void:
		super._loose(dt, n, h)
		var sp := sin(p)
		for b in bits:
			var d := b.d
			match b.how:
				"crank":
					var f: float = turn / float(d.r) if d.has("r") else TAU * turn * float(d.gear)
					f += float(d.get("phase", 0.0))
					var by: Array = d.get("by", [0.0, 0.0])
					b.t = float(d.get("amp", 0.0)) * sin(f)
					b.o = Vector2(by[0] * cos(f), by[1] * sin(f))
				"top":
					b.t = TAU * (turn * float(d.get("gear", 0.0)) + clock * float(d.get("idle", 0.0)))
				"load":                               # wants to go on when the train brakes, and downhill
					var om := TAU * float(d.hz)
					var dm := 2.0 * float(d.damp) * om
					b.ov.x += knock * 0.35 * (1.0 if fposmod(x, 2.0 * JOINT) < JOINT else -1.0)
					for s in n:
						b.ov.x += (-a - G * sp - b.o.x * om * om - b.ov.x * dm) * h
						b.o.x += b.ov.x * h
						if b.o.x < float(d.lo) or b.o.x > float(d.hi):
							b.o.x = clampf(b.o.x, d.lo, d.hi)
							b.ov.x *= -0.35
				"coil_up":
					b.t = bits[int(d.number)].o.x / float(d.r)
				"jaw":                                # held open by a spring, snapped at by every joint
					var om := TAU * float(d.hz)
					var dm := 2.0 * float(d.damp) * om
					var jolt := 0.0 if _fresh else clampf(vy - b.was.y, -1.5, 1.5)
					b.was.y = vy
					b.tv -= knock * float(d.kick) + jolt * 0.25
					for s in n:
						b.tv -= (b.t * om * om + b.tv * dm) * h
						b.t += b.tv * h
						if b.t < float(d.lo):
							bite = maxf(bite, -b.tv)
							b.t = d.lo
							b.tv *= -0.42
						elif b.t > float(d.hi):
							b.t = d.hi
							b.tv *= -0.3
				"lid":                                # lies on by its own weight, until there is steam under it
					for s in n:
						b.ov.y -= G * h
						b.o.y += b.ov.y * h
						if b.o.y < 0.0:
							b.o.y = 0.0
							b.ov.y *= -0.25
							b.tv *= 0.4
						b.t = (b.t + b.tv * h) * (1.0 - 9.0 * h)
				"dial":
					var to := lerpf(d.lo, d.hi, clampf(steam + 0.03 * sin(clock * 31.0 + seed_ * 9.0), 0.0, 1.0))
					b.tv += ((to - b.t) * 60.0 - b.tv * 7.0) * minf(dt, 0.05)
					b.t += b.tv * minf(dt, 0.05)
		# whoever sits on something that moves by itself feels that too
		var body := pose()
		for i in bits.size():
			var b := bits[i]
			if not b.d.has("on"):
				continue
			var seat := _seat(b, body).origin - body * b.at
			var r := Vector2(seat.x, seat.y)
			var v_ := (r - _arm[i]) / dt
			var dv := Vector2.ZERO if _fresh else (v_ - _arm_v[i]).limit_length(45.0 * dt)
			_arm_v[i] = Vector2.ZERO if _fresh else v_
			_arm[i] = r
			match b.how:
				"hang":
					b.tv -= (dv.x * cos(b.t) + dv.y * sin(b.t)) / float(b.d.get("len", 1.0))
				"bob":
					b.ov -= dv

	## The place of a part on the part that carries it.
	func _seat(b: Bit, body: Transform3D) -> Transform3D:
		var q := bits[int(b.d.on)]
		var seat := bit_pose(q, body) * Transform3D(Basis.IDENTITY, b.at - q.at)
		if b.d.has("stay"):                           # stopped by what is beside it, it slides on what carries it
			var o := body.affine_inverse() * seat.origin
			o.x = clampf(o.x, b.d.stay[0], b.d.stay[1])
			seat.origin = body * o
		return seat

	## A crank pin, seen from the body.
	func _pin(b: Bit, axle: int, body: Transform3D) -> Vector2:
		var f := -turn / _r[axle] + float(b.d.get("phase", 0.0))
		var q := body.affine_inverse() * (wheel(axle, 0).origin + Vector3(cos(f), sin(f), 0.0) * float(b.d.rr))
		return Vector2(q.x, q.y)

	func _turned(a_: float, o: Vector2, deep: float) -> Transform3D:
		return Transform3D(Basis(Vector3.BACK, a_), Vector3(o.x, o.y, deep))

	func bit_pose(b: Bit, body: Transform3D) -> Transform3D:
		var d := b.d
		match b.how:
			"rod":
				if d.has("to"):
					var q := _pin(b, d.axle, body)
					return body * _turned((_pin(b, d.to, body) - q).angle(), q, b.at.z)
			"conrod", "slide":
				var q := _pin(b, d.axle, body)
				var up: float = float(d.line) - q.y
				var reach := sqrt(maxf(float(d.long) * float(d.long) - up * up, 0.01))
				if b.how == "slide":
					return body * _turned(0.0, Vector2(q.x + reach, d.line), b.at.z)
				return body * _turned(atan2(up, reach), q, b.at.z)
			"seesaw", "tie":
				var q := _pin(b, d.axle, body)
				var at := Vector2(b.at.x, b.at.y) if b.how == "seesaw" else Vector2(d.pivot[0], d.pivot[1])
				var arm: float = d.arm
				var way := q - at
				var l := way.length()
				var t := way.angle() + acos(clampf((arm * arm + l * l - float(d.long) * float(d.long)) / (2.0 * arm * l), -1.0, 1.0))
				if b.how == "seesaw":
					return body * _turned(t, at, b.at.z)
				return body * _turned((at + Vector2.from_angle(t) * arm - q).angle() - PI * 0.5, q, b.at.z)
			"bogie":
				var a_ := wheel(d.axles[0], 0).origin
				var b_ := wheel(d.axles[1], 0).origin
				return _turned(atan2(b_.y - a_.y, b_.x - a_.x), Vector2(a_.x + b_.x, a_.y + b_.y) * 0.5, z + b.at.z)
			"link":
				if ahead == null:
					return super.bit_pose(b, body)
				var back: bool = d.get("back", false)     # built from its left end; whoever drives to the left has the other one there
				var mine := body * Vector3((def.hooks as Array)[0 if back else 1], b.at.y, b.at.z)
				var his := ahead.pose() * Vector3((ahead.def.hooks as Array)[1 if back else 0], b.at.y, b.at.z)
				var from := his if back else mine
				var to := mine if back else his
				var way := Vector2(to.x - from.x, to.y - from.y)
				return Transform3D(Basis(Vector3.BACK, way.angle()) * Basis.from_scale(Vector3(way.length() / float(d.long), 1.0, 1.0)), from)
			"top":
				return body * Transform3D(Basis(Vector3.UP, b.t), b.at)
		if d.has("on"):
			var seat := _seat(b, body)
			if b.how == "hang":
				return Transform3D(Basis(Vector3.BACK, b.t), seat.origin)
			return seat * Transform3D(Basis(Vector3.BACK, b.t), Vector3(b.o.x, b.o.y, 0.0))
		return super.bit_pose(b, body)

	## Wind to the right, metres per second times seconds: what hangs swings with it, what stands up bends away.
	func breeze(push: float) -> void:
		for b in bits:
			if b.how == "hang":
				b.tv += push * 0.18 / float(b.d.get("len", 1.0))
			elif b.how == "whip":
				b.tv -= push * 0.18 * sin(deg_to_rad(float(b.d.get("dir", 90.0))))

	## A stroke of the engine: whatever is loose on top of it jumps.
	func chuff(s: float) -> void:
		for b in bits:
			if b.how == "lid" and b.o.y < 0.03:
				b.ov.y = 0.35 + 1.15 * s
				b.tv = randf_range(-3.0, 3.0) * s


## The traffic hands out plain rigs; here they become trains.
func setup(l: Landmarks) -> void:
	super.setup(l)
	for lane in stage.traffic.lanes:
		for u in lane.units:
			var last: Stock = null
			for i in u.rigs.size():
				var old := u.rigs[i]
				var d: Dictionary = old.def.duplicate()
				d.erase("puff")                         # steam comes in time with the wheels, see _rails
				var g := Stock.new(d, old.seed_)
				g.z = old.z
				g.tint = old.tint
				g.cruise = u.want
				g.ahead = last
				if lane.air:                            # the gate, and the ornithopter: it needs all the sky it can reach
					g.above = [Vector2(gen.length - 12.0, 1e6)]
					for m: Dictionary in gen.specials:
						if m.kind == &"ornithopter":
							g.above.append(Vector2(m.x - 105.0, m.x + 135.0))
				u.rigs[i] = g
				last = g


## What the engines have to do with the hills. An engine has so much power and no more: uphill a train crawls, downhill it runs.
func _rails(dt: float) -> void:
	for l in stage.traffic.lanes:
		for u in l.units:
			var g := u.rigs[0] as Stock
			if g == null:
				continue
			if l.air:
				continue
			# every wagon pulls down its own piece of the hill, and an engine full of water weighs as much as three of them
			var hill := 0.0
			var mass := 0.0
			for i in u.rigs.size():
				var m := 3.0 if i == 0 and u.rigs.size() > 1 else 1.0
				var c := u.x - l.dir * u.off[i]
				hill += m * (ground(c + 4.0) - ground(c - 4.0)) / 8.0 * l.dir
				mass += m
			hill *= Rig.G / mass
			# what the driver wants (traffic.gd), and what the engine can do on this hill: the rest is missing
			var force := minf(float(POWER.get(g.def.body, 8.0)) / maxf(u.v, 0.5), PULL)
			var short := minf(force - hill - u.a, 0.0)
			u.v = maxf(u.v + short * dt, 0.0)
			u.want = g.cruise * (1.0 + clampf(-0.32 * hill, 0.0, 0.42))
			u.pull = 1.5 + maxf(Rig.G * 0.8 * gen.terrain.slope(u.x - l.dir * u.long * 0.5) * l.dir, 0.0)
			var work := clampf((u.a + short + hill) / force, 0.0, 1.0)
			for q in u.rigs:
				(q as Stock).steam = lerpf((q as Stock).steam, work, 1.0 - exp(-dt * 4.0))
				(q as Stock).short = short * l.dir
			if u.shown:
				_engine(l, u, g, dt)


## Steam, noise and sparks of one train.
func _engine(l: Traffic.Lane, u: Traffic.Unit, g: Stock, dt: float) -> void:
	if g.def.body == "cv_kettle":
		var n := floori(g.turn / PI)                    # two strokes for every turn of the big wheels
		if n != int(g.get_meta("stroke", n)):
			var s := g.steam
			g.chuff(s)
			var body := g.pose()
			var tip := body * Vector3(3.44, 5.42, -1.62)
			var away := Vector3(0.45, 1.0, 0.1) * (2.2 + 3.4 * s) + Vector3(u.v * l.dir * 0.42, 0.0, 0.0)
			fx.put(Fx.PUFF, tip, away, 0.30 + 0.46 * s, 1.0 + 0.9 * s, STEAM, 0.0, -1.2, 1.2)
			if s > 0.45 and not fx.calm:
				fx.put(Fx.PUFF, tip, away * 0.72, 0.22 + 0.36 * s, 0.8 + 0.8 * s, STEAM, 0.0, -1.0, 1.2, 0.0, 0.0, 0.0, 0.07)
				fx.put(Fx.PUFF, body * Vector3(4.1, 1.55, 0.35), Vector3(u.v * l.dir * 0.5 + 1.5, -0.2, 1.2), 0.16 + 0.16 * s, 0.45, STEAM, 0.0, -0.6, 2.0)
			sound("puff", g.x, 0.05 + 0.13 * s, 0.62 + 0.16 * s, 46.0)
		g.set_meta("stroke", n)
		if g.near > 0.35 and Stage.now - float(g.get_meta("toot", -99.0)) > 22.0 and lm.session and lm.session.active():
			g.set_meta("toot", Stage.now)
			sound("train", g.x, 0.42, 1.26, 60.0)
			for i in 6:
				fx.put(Fx.PUFF, g.pose() * Vector3(3.5, 5.5, -1.62), Vector3(u.v * l.dir * 0.5 + 1.6, 6.0 + i * 0.8, 0.0), 0.34 + 0.07 * i, 0.9, STEAM, 0.0, -1.0, 1.6, 0.0, 0.0, 0.0, i * 0.05)
	var fly := lm.session.m.vx * lm.session.dir if lm.session and lm.session.active() else 0.0
	for q in u.rigs:
		var s := q as Stock
		if absf(fly) > 6.0:                            # a letter low over the roofs: whatever is loose feels its wind
			var near := 1.0 - (stage.plane_at - Vector2(s.x, s.y + 4.0)).length() / 10.0
			if near > 0.0:
				s.breeze(fly * near * dt)
		if s.knock > 0.0:
			sound("step", s.x, 0.05, 0.7 if s.knock < 1.5 else 0.6, 26.0)
		if s.bite > 0.9:                               # signed, in triplicate
			var at := s.pose() * Vector3(3.7, 2.25, 0.1)
			sound("click", s.x, 0.12, 0.7, 34.0)
			for i in 1 if fx.calm else 3:
				fx.put(Fx.SPARK, at, Vector3(fx.r(-3.0, 3.0) + u.v * l.dir, fx.r(1.0, 3.5), fx.r(0.5, 2.0)), fx.r(0.10, 0.18), fx.r(0.2, 0.4), Color("ffd27a"), 1.0, 12.0, 0.6)
		if s.def.body == "cv_cuckoo" and fx.r(0.0, 1.0) < dt * 1.6:
			fx.put(Fx.PUFF, s.pose() * Vector3(1.55, 6.55, -2.2), Vector3(u.v * l.dir * 0.3, 1.6, 0.0), fx.r(0.18, 0.28), fx.r(1.2, 1.9), Color("#b9aeb8"), 0.0, -0.7, 0.9)
		if u.a < -3.5 and fx.r(0.0, 1.0) < dt * 22.0:      # brakes
			var i := randi() % s.hub.size()
			fx.put(Fx.SPARK, s.wheel(i, 0).origin - Vector3(0.0, s.def.axles[i][1], -0.2), Vector3(u.v * l.dir * 0.7, fx.r(0.5, 2.5), fx.r(0.5, 2.0)), fx.r(0.10, 0.2), fx.r(0.2, 0.45), Color("ffb84a"), 1.0, 12.0, 0.6)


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
	n.position = Vector3(a.x, level([[a.x - 18.5, a.x + 18.5]]) - 0.05, -21.0)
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
				var at := Vector3(a.x - 14.4 + 4.8 * i, a.node.position.y + top + 1.0, -21.6)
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
				fx.put(Fx.PUFF, Vector3(a.x - 14.4 + 4.8 * i + (j - 2) * 0.7, a.node.position.y + top + 3.0, -21.6), Vector3((j - 2) * 2.4, 9.0 - absf(j - 2.0) * 2.0, 0.0), 2.1, 1.5, Color("#e2cdbd"), 0.0, -2.0, 1.8)
			fx.put(Fx.RING, Vector3(a.x - 14.4 + 4.8 * i, a.node.position.y + top + 1.0, -17.4), Vector3.ZERO, 3.4, 0.4, [ORANGE, LIME, CRIMSON][i % 3], 1.0)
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
	n.position = Vector3(a.x, level([[a.x - 24.0, a.x - 18.0], [a.x + 18.0, a.x + 24.0]]) - 0.05, -20.0)
	return n


## Forty-six metres from the pin to the middle of the bob: thirteen and a half seconds there and back, whoever is late.
func play_pendulum(a: Landmarks.Actor, _dt: float) -> void:
	var f := Stage.now * sqrt(Rig.G / 46.0) + a.x
	(a.node.get_node("Swing") as Node3D).rotation.z = 0.27 * sin(f)
	var side := signf(cos(f))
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


## The chain goes on by one place, stops, and goes on: the bulbs under it stay behind, swing forward, calm down. All of them are
## moved alike, so one pendulum will do for the lot. A bad one is let go, and falls the way things fall.
func play_bulbs(a: Landmarks.Actor, dt: float) -> void:
	const STEP := 1.7                                  # seconds from one place to the next
	const MOVE := 0.45                                 # the share of them it is on the move
	var t := Stage.now / STEP
	var step := floorf(t)
	var f := t - step
	var u := minf(f / MOVE, 1.0)
	var e := u * u * (3.0 - 2.0 * u)
	var pull := 6.0 * (6.0 - 12.0 * u) / pow(MOVE * STEP, 2.0) if u < 1.0 else 0.0      # what that does to a bulb, m/s^2
	var h := minf(dt, 0.05)
	var q: Vector2 = a.data.get("swing", Vector2.ZERO)
	q.y += ((-Rig.G * sin(q.x) - pull * cos(q.x)) / 5.6 - q.y * 1.5) * h
	q.x = clampf(q.x + q.y * h, -0.8, 0.8)
	a.data["swing"] = q
	var runs: int = a.data.get("n", 3)
	var built := stage.front > a.x + runs * 24.0 + 30.0
	for j in runs * 4 + 1:
		var b := a.node.get_node("Bulb%d" % j) as Node3D
		var lit := b.get_node("Lit") as Node3D
		var x := (j + e) * 6.0 - 6.0
		var id := j - int(step)
		var bad := posmod(id * 7 + 3, 5) == 0
		var done := x > 36.0 - 0.1
		b.visible = built and x > 0.4 and x < runs * 24.0 - 0.4
		b.position = Vector3(x, 23.0, -1.6)
		b.rotation.z = q.x
		lit.visible = done and not bad
		if bad and j > 6:                             # let go in front of the tester, and nobody says a word
			var s := (j - 7 + f) * STEP
			b.position = Vector3(36.0 + 0.9 * s, 23.0 - 0.5 * Rig.G * s * s, -1.6)
			b.rotation.z = -0.5 * s * s
			if b.position.y < ground(a.x + 38.0) - a.node.position.y + 8.9:      # from its hook to its lowest point
				if b.visible and int(a.data.get("fell", -1)) != id and s < 3.0:
					_crash(a.node.position + Vector3(b.position.x, ground(a.x + 38.0) - a.node.position.y + 0.8, 0.0))
				a.data["fell"] = id
				b.visible = false
		if done and x < 36.5 and f > 0.45 and f < 0.52 and int(a.data.get("last", -1)) != int(step):
			a.data["last"] = int(step)
			if in_view(a.x + 36.0):
				fx.put(Fx.RING, Vector3(a.x + 36.0, 16.0, -17.0), Vector3.ZERO, 6.0, 0.4, CRIMSON if bad else WARM, 1.0)
				sound("deny" if bad else "tick", a.x + 36.0, 0.25, 0.8)


## That was glass.
func _crash(at: Vector3) -> void:
	for i in fx.many(16):
		fx.put(Fx.SCRAP, at, Vector3(fx.r(-6.0, 6.0), fx.r(2.0, 9.0), fx.r(0.0, 4.0)), fx.r(0.14, 0.42), fx.r(0.7, 1.4), [Color("#7a5a48"), Color("#c9a88a"), Color("#b98c3c")][i % 3], 0.2, 12.0, 0.8, fx.r(-8.0, 8.0))
	fx.puff(at, 4, 3.0, Color("#b9a08c"), 0.9)
	sound("snap", at.x, 0.22, 0.8)


## Two masts that collect weather and pass it on.
func make_masts(a: Landmarks.Actor) -> Node3D:
	if not kit.has("cx_mast"):
		return null
	var n := Node3D.new()
	var tops := []
	for i in 2:
		var y := level([[a.x + 46.0 * i - 6.5, a.x + 46.0 * i + 6.5]])
		hang(n, "cx_mast", "Mast%d" % i, Vector3(46.0 * i, y, 0.0), true)
		tops.append(y + 42.4)
	a.data["tops"] = tops
	var c := hang(n, "cx_arc", "Arc", Vector3(0.0, tops[0], -0.6))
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
		var from := 0 if fposmod(h * 13.0, 1.0) > 0.5 else 1
		arc.position = Vector3(46.0 * from, a.data.tops[from], -0.6)
		arc.scale.x = 1.0 if from == 0 else -1.0
		arc.rotation.z = atan((float(a.data.tops[1]) - float(a.data.tops[0])) / 46.0)
	var n := floorf(t / every)
	if u < 0.1 and n != float(a.data.get("n", -1.0)):
		a.data["n"] = n
		if in_view(a.x + 23.0):
			for s in 2:
				var at := Vector3(a.x + 46.0 * s, a.data.tops[s], -21.0)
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
	n.position = Vector3(a.x, level([[a.x - 22.0, a.x + 22.0]]) - 0.05, -23.0)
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
	n.position = Vector3(a.x, level([[a.x - 11.0, a.x + 11.0]]) - 0.05, -20.4)
	return n


## Steam lifts it, slowly. Then it is let go: nine metres, one and a third seconds, five tons.
func play_press(a: Landmarks.Actor, _dt: float) -> void:
	const TIME := 4.0
	const TOP := 13.6
	const LOW := 4.3
	var fall := sqrt(2.0 * (TOP - LOW) / Rig.G)
	var t := Stage.now / TIME
	var u := fposmod(t, 1.0) * TIME                    # seconds since it came down
	var y := LOW
	var drop := u - (TIME - fall)
	if drop > 0.0:
		y = TOP - 0.5 * Rig.G * drop * drop
	elif u > 0.75:
		y = lerpf(LOW, TOP, smoothstep(0.75, TIME - fall - 0.25, u))
	elif u < 0.30:                                     # iron on hot iron: it jumps twice, less each time
		y = LOW + 0.5 * Rig.G * u * (0.30 - u)
	elif u < 0.46:
		y = LOW + 0.5 * Rig.G * (u - 0.30) * (0.46 - u)
	(a.node.get_node("Ram") as Node3D).position.y = y
	var n := floorf(t)
	if n != float(a.data.get("n", -1.0)):
		a.data["n"] = n
		if in_view(a.x) and stage.front > a.x + 20.0:
			var at := Vector3(a.x, a.node.position.y + 4.2, -18.6)
			for i in 14:
				var v := Vector3(fx.r(-1.0, 1.0) * 15.0, fx.r(4.0, 15.0), fx.r(0.0, 5.0))
				fx.put(Fx.SPARK if i % 3 else Fx.STREAK, at, v, fx.r(0.2, 0.45), fx.r(0.5, 1.1), WARM if i % 2 else ORANGE, 1.0, 16.0, 0.8, 0.0, 0.2)
			fx.put(Fx.RING, at, Vector3.ZERO, 7.0, 0.3, ORANGE, 1.0)
			var near := near(a, 60.0)
			if near > 0.0:
				stage.shake(0.35 * near)
			for l in stage.traffic.lanes:               # whoever is passing feels it in the springs
				for w in l.units:
					for g in w.rigs:
						if w.shown and not l.air and absf(g.x - a.x) < 34.0:
							g.shove(0.8 * (1.0 - absf(g.x - a.x) / 34.0), 0.0)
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
	n.position = Vector3(a.x, level([[a.x - 13.2, a.x - 1.6], [a.x + 1.6, a.x + 13.2]], 9.0), -27.0)
	for i in 2:                                        # both boots on something
		prop_up(n, a.x - 7.4 + 14.8 * i, n.position.y, 11.6, -26.2, 3.0)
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
	var home := level([[a.x - 10.8, a.x - 6.4], [a.x + 6.4, a.x + 10.8]], 9.0)
	a.data["home"] = home
	n.position = Vector3(a.x, home, -5.0)
	for i in 4:                                        # it shakes, they do not
		prop_up(n, a.x - 8.6 + 17.2 * (i % 2), home, 4.6, -2.65 if i < 2 else -18.9)
	var fleet := SetKit.get_set("clockworks_v")
	for i in 2 if fleet.has("cv_leg") else 0:
		var leg := fleet.piece("cv_leg", true)
		leg.position = Vector3(-8.6 + 17.2 * i, 0.0, -13.98)
		n.add_child(leg)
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
	var home: float = a.data.home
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
	n.position = Vector3(a.x - 70.0, a.data.y, SKY)
	return n


const SKY := -11.4                                     ## its wings are ten metres long: from here they do not reach the letter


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
	a.node.position = Vector3(at.x, at.y - 0.55 * sin(beat - 0.6), SKY)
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
	# it hangs on steam that leaks: it creeps down, and every now and then a valve pushes it up again
	var leak := fposmod(t / 5.2, 1.0)
	var y := 31.8 - 1.5 * leak / 0.9 if leak < 0.9 else 30.3 + 1.5 * smoothstep(0.9, 1.0, leak)
	if leak > 0.9 and u < 0.0 and fx.r(0.0, 1.0) < 0.5 and in_view(a.x + 26.0, 0.0):
		fx.put(Fx.PUFF, n.position + Vector3(stamp.position.x + fx.r(-1.5, 1.5), y + 5.6, -11.4), Vector3(fx.r(-5.0, 5.0), 2.0, 1.0), fx.r(0.5, 0.9), 0.9, STEAM, 0.0, -1.0, 1.8)
	if n.has_node("Late"):
		(n.get_node("Late") as Node3D).visible = u < 0.2 or (u < 0.8 and fposmod(u * 9.0, 1.0) > 0.6)
	if u >= 0.0:
		lit.visible = u > 0.5 or fposmod(u * 9.0, 1.0) < 0.5
		var x := clampf(stage.plane_at.x - n.position.x + 2.0, 12.0, 52.0)
		stamp.position.x = lerpf(stamp.position.x, x, 0.3) if u < 0.16 else stamp.position.x
		var low := clampf(stage.plane_at.y + 2.0, 2.0, 18.0)
		for l in stage.traffic.lanes:                   # or on the roof of whatever is standing under it
			for w in l.units:
				for g in w.rigs:
					if w.shown and not l.air and absf(g.x - n.position.x - stamp.position.x) < 6.5 + 0.5 * (float(g.def.nose) - float(g.def.tail)):
						low = maxf(low, g.roof(g.x) + 0.2)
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
			var n := bent("cx_furnace")                    # let into the pavement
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
			if not node.has_meta("laid"):
				node.set_meta("laid", true)
				node.position.y = -(node.get_parent() as Node3D).position.y      # the shader adds the hill, the flames need it from us
				for i in 6:
					var f := node.get_node("Flame%d" % i) as Node3D
					f.position.y = 2.7 + ground(f.global_position.x) / node.scale.y
			for i in 6:
				var f := node.get_node("Flame%d" % i) as Node3D
				var k := 0.75 + 0.30 * sin(t * (7.0 + i * 0.9) + i * 2.3) + 0.15 * sin(t * 17.0 + i)
				f.scale = Vector3(1.0 + 0.18 * sin(t * 9.0 + i), maxf(k * lerpf(0.35, 1.25, on), 0.05), 1.0)
				f.rotation.z = 0.12 * sin(t * 5.0 + i * 1.7)
		&"devil":
			# it stands on its tip, spins fast, and its axis goes round slowly the same way, nodding a little: what tops do
			var top := node.get_node("Top") as Node3D
			var col := node.get_parent() as Node3D
			node.position.y = ground(col.position.x) - col.position.y
			node.position.z = -0.42                         # between the letter and the rails there is room for five and a half metres
			var lean := 0.10 + 0.025 * sin(t * 5.3)
			top.transform.basis = (Basis(Vector3.UP, t * 1.7) * Basis(Vector3.RIGHT, lean) * Basis(Vector3.UP, t * 11.3)).scaled(Vector3.ONE * 0.86)
		&"sink", &"rain":
			var u := fposmod(t * 0.42, 1.0)
			var k := smoothstep(0.0, 0.62, u) - smoothstep(0.66, 0.96, u)
			(node.get_node("Bag") as Node3D).scale.y = lerpf(0.42, 1.16, k)
			node.rotation.z = 0.02 * sin(t * sqrt(Rig.G / 30.0))      # thirty metres of chain
