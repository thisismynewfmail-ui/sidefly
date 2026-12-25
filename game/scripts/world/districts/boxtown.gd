extends District
## World 1. Parcels and packing tape at dusk: teal sky, one warm lamp, pink and cyan tubes.

const G := 9.81
const BELT := 3.2                         ## metres per second the conveyors run
const BELT_TOP := 1.6                     ## their deck, above the origin of a belt
const CAP_R := 0.5                        ## the bottle caps it runs on
const UFO_Z := -4.7                       ## behind the letter, rim and all
const FOAM := 9.4                         ## how high the packing peanuts stand in the box that catches the parcels


## A weight on a rope: its upper end is moved about, gravity does the rest.
class Weight:
	var long := 10.0                       ## metres from the joint down to the weight
	var loss := 0.1                        ## how much of its swing the air takes, per second
	var t := 0.0                           ## radians, 0 hangs straight down, positive to the right
	var v := 0.0
	var _at := Vector2.INF
	var _was := Vector2.INF

	func _init(l: float, k: float) -> void:
		long = l
		loss = k

	func follow(at: Vector2, dt: float, wind := 0.0) -> float:
		if dt <= 0.0:
			return t
		var acc := Vector2.ZERO
		if _at != Vector2.INF:
			var jv := (at - _at) / dt
			if _was != Vector2.INF:
				acc = ((jv - _was) / dt).limit_length(20.0)
			_was = jv
		_at = at
		var n := clampi(ceili(dt / 0.01), 1, 12)
		var h := minf(dt, 0.12) / n
		for i in n:
			v += (-(G + acc.y) * sin(t) / long - (acc.x + wind) * cos(t) / long - v * loss) * h
			t += v * h
		return t


## Something stiff that falls, hits the ground with its corners, tumbles and comes to rest on one of its sides.
class Tumbler:
	var at := Vector2.ZERO                 ## its middle
	var v := Vector2.ZERO
	var turn := 0.0                        ## radians, positive to the left
	var spin := 0.0
	var corners := PackedVector2Array()    ## from the middle
	var k2 := 0.3                          ## radius of gyration, squared
	var bounce := 0.38
	var grip := 0.5
	var hit := 0.0                         ## how hard it struck in the last step, m/s

	func fall(dt: float, floor_: Callable) -> void:
		var n := clampi(ceili(dt / 0.006), 1, 20)
		var h := minf(dt, 0.12) / n
		hit = 0.0
		for i in n:
			v.y -= G * h
			at += v * h
			turn += spin * h
			for c in corners:
				var r := c.rotated(turn)
				var deep: float = floor_.call(at.x + r.x) - at.y - r.y
				if deep <= 0.0:
					continue
				var down := v.y + spin * r.x
				if down < 0.0:
					hit = maxf(hit, -down)
					var j := -(1.0 + (bounce if down < -0.7 else 0.0)) * down / (1.0 + r.x * r.x / k2)
					v.y += j
					spin += r.x * j / k2
					var slide := v.x - spin * r.y
					var f := clampf(-slide / (1.0 + r.y * r.y / k2), -grip * j, grip * j)
					v.x += f
					spin -= r.y * f / k2
				at.y += deep * 0.5


## A parcel on its way: it rides, tips over the edge as soon as its middle has passed it, falls, and sinks into the foam.
class Parcel:
	var node: Node3D
	var half := 1.7                        ## half its width
	var high := 3.0
	var clock := 0.0                       ## seconds into its round
	var doing := 0                         ## 0 rides, 1 tips, 2 falls, 3 sinks, 4 out of sight
	var past := 0.0                        ## how far its middle is over the edge
	var lean := 0.0                        ## radians, positive forwards
	var lean_v := 0.0
	var at := Vector2.ZERO                 ## its middle, from here on
	var v := Vector2.ZERO


static func look() -> Dictionary:
	var mid := {"bx_port": 3, "bx_club": 3, "bx_barcode": 2, "bx_comb": 3, "bx_fold": 3, "bx_eyes": 2, "bx_flats": 3, "bx_truss": 2, "bx_hang": 2}
	var crown := {"bx_crown_open": 3, "bx_crown_spool": 3, "bx_crown_dish": 3, "bx_crown_arrow": 2, "bx_sign": 1, "bx_tubes": 2}
	var base := {"bx_door": 4, "bx_flats": 2, "bx_port": 1, "bx_barcode": 1}
	return {
		"set": "boxtown",
		"pops": ["bx_lamp", "bx_parcels", "bx_vend", "bx_tree", "bx_poster", "bx_nothrow", "bx_hydrant"],
		"movers": ["bx_van", "bx_car", "bx_drone", "bx_blade", "bx_bridge"],
		"lanes": [
			{"kind": "deck", "z": 0.0, "names": ["bx_deck_a", "bx_deck_b", "bx_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.6, "gap": [7.0, 24.0], "names": {"bx_lamp": 5, "bx_tree": 3, "bx_parcels": 1, "bx_vend": 1, "bx_nothrow": 1, "bx_hydrant": 2, "bx_poster": 1}, "margin": 10.0},
			{"kind": "towers", "z": -24.0, "s": 1.0, "gap": [14.0, 46.0], "floors": [0, 3], "tall": 0.35, "base": base, "mid": mid, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [4.0, 40.0], "floors": [3, 7], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [2.0, 60.0], "floors": [4, 9], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 320.0},
		],
		"marks": [
			{"kind": "steps", "x": 600.0, "reach": 1500.0},
			{"kind": "crane", "x": 236.0, "z": -21.0},
			{"kind": "belt", "x": 322.0, "y": 24.0, "z": -20.0, "n": 3},
			{"kind": "stacker", "x": 596.0, "z": -27.0},
			{"kind": "belt", "x": 856.0, "y": 24.0, "z": -20.0, "n": 2},
			{"kind": "crane", "x": 1010.0, "z": -21.0},
		],
		"road": [
			{"z": -7.9, "dir": 1, "speed": [10.0, 13.0], "n": 5, "mix": {"post+cart": 1, "post": 1, "tape": 2, "eggs": 2, "soap": 1}},
			{"z": -12.7, "dir": -1, "speed": [7.5, 10.0], "n": 4, "mix": {"move": 1, "lift": 1, "cop": 1}},
			{"z": -14.0, "y": 14.0, "spread": 26.0, "bob": 0.8, "air": true, "dir": 1, "speed": [2.5, 6.0], "n": 4, "mix": {"drone": 1}},
		],
		"zones": [
			{"at": 0.0, "top": Color("#0b2442"), "mid": Color("#177a8c"), "low": Color("#f58a5c"), "cloud": Color(0.72, 0.36, 0.42, 0.62), "stars": 0.35,
				"key": Color("#ffe6b4"), "key_m": 1.75, "amb": Color("#6fb4d8"), "amb_m": 0.46, "street": Color("#ff5c9a"), "street_m": 0.36,
				"fog": Color("#1d5f74"), "fog_a": 0.94, "fog2": Color("#b04a6a"), "fog_h": 26.0, "fog_start": 14.0, "fog_range": 270.0, "neon": 1.0},
			{"at": 0.5, "top": Color("#0d0f35"), "mid": Color("#432c7c"), "low": Color("#ff6a86"), "cloud": Color(0.52, 0.22, 0.52, 0.62), "stars": 0.7,
				"key": Color("#ffcf9f"), "key_m": 1.35, "amb": Color("#6f74e0"), "amb_m": 0.44, "street": Color("#ff4f9a"), "street_m": 0.50,
				"fog": Color("#362c74"), "fog_a": 0.94, "fog2": Color("#a8387a"), "fog_h": 30.0, "fog_start": 14.0, "fog_range": 260.0, "neon": 1.12},
			{"at": 1.0, "top": Color("#070820"), "mid": Color("#1a2060"), "low": Color("#7c3aa0"), "cloud": Color(0.20, 0.16, 0.44, 0.65), "stars": 1.0,
				"key": Color("#b4ccff"), "key_m": 1.0, "amb": Color("#4a5cc8"), "amb_m": 0.42, "street": Color("#ff3f9a"), "street_m": 0.66,
				"fog": Color("#1c2262"), "fog_a": 0.95, "fog2": Color("#74288a"), "fog_h": 34.0, "fog_start": 14.0, "fog_range": 240.0, "neon": 1.25},
		],
	}


func clear() -> Dictionary:
	return {"home": [-46.0, 4.0], "gate": [-30.0, 90.0], "stacker": [-34.0, 46.0], "crane": [-12.0, 62.0], "belt": [-10.0, 90.0]}


func setup(l: Landmarks) -> void:
	super.setup(l)
	if gen.length < 1e6:                                    # a flap of the gate hangs over the road from 21 m before it: they stop there
		for q in stage.traffic.lanes:
			q.stop = minf(q.stop, gen.length - 28.0)
	else:                                                   # in the endless city the steps are laid for the stretch the letter is in
		l._add("steps", (floorf(stage.from_x / Worlds.STRETCH) + 0.5) * Worlds.STRETCH, 4000.0, {})


# --- helpers ---------------------------------------------------------------------------------------------------------------------

## The pieces that came with the vehicles: the hatch, the foam, rollers and steps.
func yard(id: String, dropping := false) -> Node3D:
	var k := SetKit.get_set("boxtown_v")
	return k.piece(id, dropping) if k.has(id) else null


## Many of the same thing in one go. crowd_node shows them; dropping: they fall into place with the houses.
func crowd(id: String, n: int) -> MultiMesh:
	var k := SetKit.get_set("boxtown_v")
	if not k.has(id):
		return null
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true                                    # without them everything is black
	mm.use_custom_data = true
	mm.mesh = k.meshes[id]
	mm.instance_count = n
	mm.custom_aabb = AABB(Vector3(-2e3, -2e2, -2e2), Vector3(4e3, 4e2, 4e2))
	for i in n:
		mm.set_instance_color(i, Color.WHITE)
		mm.set_instance_custom_data(i, Color(fmod(i * 0.37, 1.0), 0, 0, 0))
	return mm


func crowd_node(mm: MultiMesh, dropping := false) -> MultiMeshInstance3D:
	var k := SetKit.get_set("boxtown_v")
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = k.drop[0] if dropping else k.still[0]
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


## Something to lay shadows on the street with. It counts in metres of the street, wherever its owner stands or leans.
func shadows(owner_: Node3D) -> Shades:
	var s := Shades.new(gen.terrain)
	s.name = "Shades"
	s.top_level = true
	owner_.add_child(s)
	return s


## The lowest ground under something big and stiff. It may sink into a hill, but nothing of it hangs in the air.
func under(x: float, half: float) -> float:
	var lo := 1e9
	for i in 13:
		lo = minf(lo, ground(x + half * (i / 6.0 - 1.0)))
	return lo


## A trolley that pulls away gently, rolls, brakes, waits and comes back: how far along its `far` metres it is.
static func shuttle(t: float, far: float, speed: float, push: float, wait: float) -> float:
	var ramp := speed / push
	var run := far / speed + ramp
	var u := fposmod(t, 2.0 * (run + wait))
	var back := u >= run + wait
	u = minf(u - (run + wait if back else 0.0), run)
	var x := far
	if u < ramp:
		x = 0.5 * push * u * u
	elif u < run - ramp:
		x = speed * (u - 0.5 * ramp)
	else:
		x = far - 0.5 * push * (run - u) * (run - u)
	return far - x if back else x


# --- the houses ------------------------------------------------------------------------------------------------------------------

## The street has dips and houses have flat floors: wherever one would hang in the air, somebody has laid steps of board under it.
## And every house darkens the pavement at its foot.
func make_steps(a: Landmarks.Actor) -> Node3D:
	var n := Node3D.new()
	var dark := shadows(n)
	dark.begin()
	var from := -140.0
	var to := minf(gen.length, 3000.0)
	if gen.length > 1e6:
		from = a.x - Worlds.STRETCH * 0.5 - 200.0
		to = a.x + Worlds.STRETCH * 0.5 + 200.0
	else:
		dark.put(-16.2, -27.8, Vector2(13.2, 5.2), 0.0, 0.0, 0.0, 0.10)    # home
	var at: Array[Transform3D] = []
	for l in stage.city.lanes:
		if l.kind != "towers" or l.z < -40.0:
			continue
		for k in range(floori(from / l.step), ceili(to / l.step) + 1):
			for it: Array in (l.cache[k] if l.cache.has(k) else stage.city._chunk(l, k)):
				var t: Transform3D = it[1]
				if absf(t.origin.y - l.y) > 0.01:
					continue                                    # an upper floor
				var p: City.Prop = stage.city.props[it[0]]
				var s := t.basis.get_scale().y
				var x := t.origin.x + (p.x0 + p.w * 0.5) * s
				var half := p.w * 0.5 * s
				var gap := l.y - under(x, half + 1.0)
				var i := 0
				while gap > 0.8 * i + 0.02:                     # each one a little wider and further out than the one above
					var wide := half + 0.9 + 0.8 * i
					at.append(Transform3D(Basis.from_scale(Vector3(wide / 10.0, 1.0, 1.0)), Vector3(x, l.y - 0.8 * i, t.origin.z + 1.5 + 0.9 * i)))
					i += 1
				var out := 0.9 * i + 0.6 if i > 0 else 0.0           # how far the lowest step sticks out
				dark.put(x, t.origin.z + out - 3.8, Vector2(half + 0.8 * i + 0.9, 5.2), 0.0, 0.0, 0.0, 0.10)
	dark.flush()
	var mm := crowd("bf_step", at.size())
	if mm:
		mm.custom_aabb = AABB(Vector3(-1e6, -2e2, -2e2), Vector3(2e6, 4e2, 4e2))
		for i in at.size():
			mm.set_instance_transform(i, at[i])
		n.add_child(crowd_node(mm, true))
	return n


func play_steps(_a: Landmarks.Actor, _dt: float) -> void:
	pass


func make_home(_a: Landmarks.Actor) -> Node3D:
	var n := box("bh_home", true)
	if n == null:
		return null
	# in line with the others: its door and its mat belong on the pavement, not on the road. Seen from the sheet of paper
	# that is written at its window (ui/intro.gd), the window is where it always was
	n.position = Vector3(-16.2, -0.05, -24.0)
	return n


func play_home(_a: Landmarks.Actor, _dt: float) -> void:
	pass


# --- the traffic robot -----------------------------------------------------------------------------------------------------------

## Something lives under its hat. It stands far enough back that a letter lying at its feet is seen whole.
func make_scarecrow(a: Landmarks.Actor) -> Node3D:
	var n := box("bz_robot", false)
	if n == null:
		return null
	var hat := box("bz_hat")
	hat.name = "Hat"
	hat.position = Vector3(0, 3.66, -0.45)
	n.add_child(hat)
	var arm := box("bz_arm")
	arm.name = "Arm"
	arm.position = Vector3(0.85, 1.85, 0.2)
	n.add_child(arm)
	n.position = Vector3(a.x, ground(a.x), -2.2)
	shadows(n)
	n.set_meta("sway", Vector2.ZERO)                       # its body is a box on a bolt: angle and speed
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"scarecrow" and not act.node.has_meta("hat"):
			var h := Tumbler.new()                             # up goes the hat, and comes down like a yoghurt pot
			h.corners = PackedVector2Array([Vector2(-0.98, -0.40), Vector2(0.98, -0.40), Vector2(-0.98, -0.28), Vector2(0.98, -0.28), Vector2(-0.58, 0.55), Vector2(0.58, 0.55)])
			h.k2 = 0.34
			h.at = Vector2(0, 4.06)
			h.v = Vector2(1.7, 9.6)
			h.spin = -8.5
			act.node.set_meta("hat", h)
			act.node.set_meta("sway", Vector2(0.0, -1.1))
			if Game.find_charm("clover"):
				fx.burst(Vector3(act.x, ground(act.x) + 4.6, 0.3), Color("6fd84a"), 18, 12.0))
	return n


func play_scarecrow(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	(a.node.get_node("Arm") as Node3D).rotation.z = 0.55 + 0.45 * sin(t * 5.0)
	# every car that goes by behind its back gives it a push of air
	var s: Vector2 = a.node.get_meta("sway")
	var wind := 0.0
	for i in stage.traffic.on_road.size():
		wind += stage.traffic.draught[i] * exp(-pow((stage.traffic.on_road[i] - a.x - 1.5) / 3.2, 2.0))
	var n := clampi(ceili(dt / 0.01), 1, 12)
	for i in n:
		s.y += (-wind * 0.9 - s.x * 62.0 - s.y * 2.2) * minf(dt, 0.12) / n
		s.x += s.y * minf(dt, 0.12) / n
	var dark := a.node.get_node("Shades") as Shades
	dark.begin()
	dark.put(a.x, -2.2, Vector2(1.9, 1.7), 0.0, 0.0, 0.95)
	a.node.set_meta("sway", s)
	a.node.rotation.z = s.x + 0.006 * sin(t * 2.0)
	if a.node.has_meta("hat"):
		var h: Tumbler = a.node.get_meta("hat")
		var y0 := ground(a.x)
		h.fall(dt, func(x: float) -> float: return ground(a.x + x) - y0)
		if h.hit > 2.0:
			fx.puff(Vector3(a.x + h.at.x, y0 + h.at.y - 0.4, -1.7), 4, 2.0, Color("d2a86c"), 0.6)
		var hat := a.node.get_node("Hat") as Node3D
		var foot := h.at + Vector2(0, -0.40).rotated(h.turn)
		hat.top_level = true                                  # it has left the head for good
		hat.transform = Transform3D(Basis(Vector3.BACK, h.turn), Vector3(a.x + foot.x, y0 + foot.y, lerpf(hat.position.z, -2.05, 1.0 - exp(-dt * 3.0)) if hat.position.z < -0.5 else -2.65))
		var up := maxf(h.at.y - 0.4 - ground(a.x + h.at.x) + y0, 0.0)          # its shadow waits for it below, faint as long as it is high
		dark.put(a.x + h.at.x, hat.position.z, Vector2.ONE * (1.6 + 0.14 * up), 0.0, 0.0, 0.8 if up < 0.3 else 0.0, clampf(0.25 + up * 0.11, 0.0, 0.96) if up > 0.02 else 0.0)
	dark.flush()


# --- two paper plates, one resident, a beam --------------------------------------------------------------------------------------

func make_ufo(a: Landmarks.Actor) -> Node3D:
	var n := box("bz_ufo")
	if n == null:
		return null
	var beam := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(9.0, 16.0)
	q.center_offset = Vector3(0, -8.6, 0)
	beam.mesh = q
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/beam.gdshader")
	m.render_priority = 34
	beam.material_override = m
	beam.name = "Beam"
	beam.position.z = 3.9                                  # it shines where the letter flies; the plates stay behind it
	n.add_child(beam)
	n.position = Vector3(a.x, a.data.y + 0.8, UFO_Z)
	n.set_meta("v", Vector2.ZERO)
	n.set_meta("lean", Vector2.ZERO)                       # angle and speed
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"ufo":
			Game.award("ufo")
			act.data["t0"] = Stage.now
			act.node.set_meta("v", (act.node.get_meta("v") as Vector2) + Vector2(-0.6, 3.4))      # it jumps
			lm.now(act)["gone"] = false)
	return n


## It holds its place in the air the way a kite does: it is pushed about, pulls itself back and tips over whichever way it is going.
func play_ufo(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var home := Vector2(a.x + 0.55 * sin(t * 0.8), a.data.y + 0.8 + 0.35 * sin(t * 1.6))
	var p := Vector2(n.position.x, n.position.y)
	var v: Vector2 = n.get_meta("v")
	var lean: Vector2 = n.get_meta("lean")
	var steps := clampi(ceili(dt / 0.012), 1, 10)
	var h := minf(dt, 0.12) / steps
	for i in steps:
		var acc := (home - p) * 9.0 - v * 3.2
		if a.data.has("t0"):
			var u := t - float(a.data.t0)
			if u > 2.2:                                         # and off it goes
				acc = Vector2(18.0, 28.0) * smoothstep(2.2, 2.7, u)
			elif u > 1.7:                                       # taking a run
				acc += Vector2(-7.0, -5.0)
		v += acc * h
		p += v * h
		lean.y += ((clampf(-acc.x * 0.045, -0.42, 0.42) - lean.x) * 40.0 - lean.y * 5.5) * h
		lean.x += lean.y * h
	n.set_meta("v", v)
	n.set_meta("lean", lean)
	n.position = Vector3(p.x, p.y, UFO_Z)
	n.rotation.z = lean.x
	n.visible = p.y < 400.0


# --- sixty metres of cardboard, very careful with parcels ------------------------------------------------------------------------

func make_stacker(a: Landmarks.Actor) -> Node3D:
	var n := box("bs_body", true)
	if n == null:
		return null
	# it stands on two crawlers: it leans a little with the hill, and both of them have board under them
	var side := [0.0, 0.0]
	for i in 9:
		side[0] += ground(a.x - 20.0 + 2.0 * i) / 9.0
		side[1] += ground(a.x + 4.0 + 2.0 * i) / 9.0
	var lean := clampf(atan((side[1] - side[0]) / 24.0), -0.03, 0.03)
	var y := 1e9
	for i in 21:
		var x := -20.0 + 2.0 * i
		if absf(x) >= 4.0:
			y = minf(y, ground(a.x + x) - x * tan(lean))
	n.position = Vector3(a.x, y - 0.05, float(a.data.get("z", -27.0)))
	n.rotation.z = lean
	var head := box("bs_head", true)
	head.name = "Head"
	head.position = Vector3(0, 37.0, 0.2)
	n.add_child(head)
	for i in 2:
		var arm := box("bs_arm", true)
		arm.name = "Arm%d" % i
		n.add_child(arm)
		var fore := box("bs_fore", true)
		fore.name = "Fore%d" % i
		n.add_child(fore)
	var load_ := box("bs_load", true)
	load_.name = "Load"
	n.add_child(load_)
	var dark := shadows(n)
	dark.begin()
	for x: float in [-12.0, 12.0]:
		dark.put(a.x + x, n.position.z - 3.6, Vector2(9.0, 5.2), 0.0, 0.0, 0.0, 0.0)
	dark.flush()
	n.set_meta("load", Weight.new(14.5, 0.22))
	n.set_meta("look", Vector2.ZERO)
	return n


func play_stacker(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	# a head as big as a house does not whip round
	var want := Vector2(clampf((p.x - a.x) / 60.0, -1.0, 1.0), clampf((p.y - 44.0) / 60.0, -1.0, 1.0))
	var d: Vector2 = (n.get_meta("look") as Vector2).lerp(want, 1.0 - exp(-dt * 2.6))
	n.set_meta("look", d)
	var head := n.get_node("Head") as Node3D
	head.rotation = Vector3(-d.y * 0.16, d.x * 0.42, -d.x * 0.05 + 0.03 * sin(t * 1.3))
	head.position.y = 37.0 + 0.35 * sin(t * 1.1)
	# right arm: lifts a parcel from here to there, forever, and slowly, because it hangs on a chain and swings
	var u := fposmod(t * 0.040, 1.0)
	var k := smoothstep(0.08, 0.42, u) - smoothstep(0.58, 0.92, u)
	var hand := Vector2(lerpf(38.0, 22.0, k), lerpf(26.0, 47.0, sin(k * PI) * 0.35 + k * 0.65))
	var tip := reach_for(n, 0, Vector2(15.6, 28.6), hand, 1.0, 19.0, 20.0)
	var elbow := (n.get_node("Fore0") as Node3D).position
	tip = Vector2(elbow.x, elbow.y) + (tip - Vector2(elbow.x, elbow.y)) * 1.175
	var load_ := n.get_node("Load") as Node3D
	load_.position = Vector3(tip.x, tip.y, 2.4)
	load_.rotation.z = (n.get_meta("load") as Weight).follow(tip, dt, 0.35 * sin(t * 0.31)) - n.rotation.z       # it hangs, whatever the hill says
	# left arm: waves when the letter comes by
	var near_ := clampf(1.0 - absf(p.x - a.x + 10.0) / 70.0, 0.0, 1.0)
	var wave := Vector2(-36.0 + 3.0 * sin(t * 1.0), 18.0 + 2.0 * sin(t * 0.8)).lerp(Vector2(-33.0 + 5.0 * sin(t * 5.2), 55.0 + 2.0 * cos(t * 5.2)), smoothstep(0.1, 0.6, near_))
	reach_for(n, 1, Vector2(-15.6, 28.6), wave, -1.0, 19.0, 20.0)


# --- a tower crane made of rulers ------------------------------------------------------------------------------------------------

func make_crane(a: Landmarks.Actor) -> Node3D:
	var n := box("bv_crane", true)
	if n == null:
		return null
	n.position = Vector3(a.x, under(a.x, 4.5) - 0.05, float(a.data.get("z", -21.0)))
	var hook := box("bv_hook", true)
	hook.name = "Hook"
	n.add_child(hook)
	var dark := shadows(n)
	dark.begin()
	dark.put(a.x, n.position.z - 2.6, Vector2(5.2, 4.2), -3.0, 3.0, 0.9, 0.15)
	dark.flush()
	n.set_meta("load", Weight.new(28.0, 0.09))
	return n


## The trolley drives, the load follows when it feels like it: on so long a string that takes a while.
func play_crane(a: Landmarks.Actor, dt: float) -> void:
	var hook := a.node.get_node("Hook") as Node3D
	var x := 15.0 + shuttle(Stage.now + a.x, 35.0, 3.4, 0.5, 4.0)
	hook.position = Vector3(x, 70.0, -0.6)
	hook.rotation.z = (a.node.get_meta("load") as Weight).follow(Vector2(x, 70.0), dt, 0.25 * sin(Stage.now * 0.23 + a.x))


# --- parcels on their way to somewhere -------------------------------------------------------------------------------------------

func make_belt(a: Landmarks.Actor) -> Node3D:
	if not kit.has("bv_belt"):
		return null
	var n := Node3D.new()
	var runs: int = a.data.get("n", 3)
	var y: float = a.data.get("y", 24.0)
	var end := runs * 24.0
	for i in runs:
		var b := box("bv_belt", true)
		b.position.x = 12.0 + i * 24.0
		n.add_child(b)
	n.position = Vector3(a.x, y, float(a.data.get("z", -20.0)))
	# they come out of the packing room, and end in an open box full of foam
	var mid := end + 6.8
	var floor_ := under(a.x + mid, 8.5) - 0.05 - y
	for q: Array in [["bf_hatch", Vector3.ZERO], ["bf_tub", Vector3(mid, floor_, -0.2)], ["bf_foam", Vector3(mid, floor_ + 8.7, -0.7)]]:
		var b := yard(q[0], true)
		if b:
			b.name = String(q[0]).trim_prefix("bf_").capitalize()
			b.position = q[1]
			n.add_child(b)
	var dark := shadows(n)
	dark.begin()
	dark.put(a.x + mid, n.position.z - 4.0, Vector2(9.5, 5.3), 0.0, 0.0, 0.0, 0.05)
	for x: float in [-7.2, -0.6]:
		dark.put(a.x + x, n.position.z - 1.8, Vector2(1.5, 1.5), 0.0, 0.0, 0.7, 0.25)
	for i in runs * 2:
		dark.put(a.x + 6.0 + 12.0 * i, n.position.z - 1.8, Vector2(1.5, 1.5), 0.0, 0.0, 0.7, 0.25)
	dark.flush()
	n.set_meta("foam", Vector2.ZERO)                       # how far it is pressed down, and how fast that changes
	n.set_meta("deep", floor_ + FOAM)
	var caps := crowd("bf_roller", runs * 12)
	if caps:
		var c := crowd_node(caps)
		c.name = "Caps"
		n.add_child(c)
		n.set_meta("caps", caps)
	var all: Array[Parcel] = []
	var round_ := _round(runs)
	for i in runs * 2 + 1:
		var c := Parcel.new()
		c.half = 1.7 if i % 2 else 1.3
		c.high = 3.0 if i % 2 else 4.0
		c.node = box("bv_crate_a" if i % 2 else "bv_crate_b")
		c.clock = fposmod(Stage.now + round_ * i / (runs * 2 + 1), round_)
		c.doing = 0 if BELT * c.clock - 3.0 < end else 4
		n.add_child(c.node)
		all.append(c)
	n.set_meta("all", all)
	return n


## Seconds from one ride to the next: the belt, the fall, a moment in the foam.
func _round(runs: int) -> float:
	return (runs * 24.0 + 3.0) / BELT + 7.0


func play_belt(a: Landmarks.Actor, dt: float) -> void:
	var n := a.node
	var runs: int = a.data.get("n", 3)
	var end := runs * 24.0
	var on := smoothstep(0.0, 1.0, (stage.front - a.x - end) / 20.0)
	if n.has_meta("caps"):
		var caps: MultiMesh = n.get_meta("caps")
		var turn := Basis(Vector3.BACK, -fposmod(Stage.now * BELT / CAP_R, TAU)) * maxf(on, 0.001)
		for i in runs * 12:
			caps.set_instance_transform(i, Transform3D(turn, Vector3(1.0 + 2.0 * i, 0.85, 0.40)))
	# the foam gives, and comes back up
	var f: Vector2 = n.get_meta("foam")
	var deep: float = n.get_meta("deep")
	for c: Parcel in n.get_meta("all"):
		_carry(c, dt, end, runs)
		if c.doing == 2 and c.at.y - c.high * 0.5 < deep:
			c.doing = 3
			f.y -= 2.6
			var p := n.position + Vector3(c.at.x, deep, -2.0)
			fx.scraps(p, Vector3(0, 9.0, 0), 14, [Color("ffd2bb"), Color("ffb9c6"), Color("c9ecd9"), Color("f3e2c4")], 0.5)
			fx.puff(p, 5, 4.0, Color("f3e2c4"), 1.6)
		var g := c.node
		g.visible = c.doing < 4 and on > 0.5
		if c.doing == 0:
			var x := BELT * c.clock - 3.0
			g.position = Vector3(x, BELT_TOP + 0.02 * absf(sin(x * PI * 0.5)), -1.4)          # a small nod over every cap
			g.rotation.z = 0.006 * sin(x * PI)
		else:
			g.position = Vector3(c.at.x, c.at.y, -1.4) - Vector3(-sin(-c.lean), cos(-c.lean), 0.0) * c.high * 0.5
			g.rotation.z = -c.lean
	var h := minf(dt, 0.05)
	f.y += (-f.x * 90.0 - f.y * 7.0) * h
	f.x += f.y * h
	n.set_meta("foam", f)
	var foam := n.get_node_or_null("Foam") as Node3D
	if foam:
		foam.scale.y = clampf(1.0 + f.x * 1.6, 0.4, 1.6)


## One parcel, one moment. Over the edge it is a real box: it turns about the last roller until that is behind it, then it falls.
func _carry(c: Parcel, dt: float, end: float, runs: int) -> void:
	c.clock += dt
	if c.clock >= _round(runs):
		c.clock = fposmod(c.clock, _round(runs))
		c.doing = 0
		c.lean = 0.0
		c.lean_v = 0.0
	if c.doing == 0:
		c.past = BELT * c.clock - 3.0 - end
		if c.past < 0.0:
			return
		c.doing = 1
	var n := clampi(ceili(dt / 0.006), 1, 20)
	var h := minf(dt, 0.12) / n
	var up := c.high * 0.5
	for i in n:
		match c.doing:
			1:
				var arm := (4.0 * c.half * c.half + c.high * c.high) / 12.0 + c.past * c.past + up * up
				c.lean_v += (G * (c.past * cos(c.lean) + up * sin(c.lean)) - 2.0 * c.past * BELT * c.lean_v) / arm * h
				c.lean += c.lean_v * h
				c.past += (BELT + 2.0 * sin(c.lean)) * h
				var now := Vector2(end, BELT_TOP) + Vector2(c.past, up).rotated(-c.lean)
				c.v = (now - c.at) / h if c.at.x > end - 1.0 and c.at.x < end + 20.0 and c.past > 0.05 else Vector2(BELT, 0.0)
				c.at = now
				if c.past > c.half * 0.96 or c.lean > 1.25:
					c.doing = 2
					c.v = c.v.limit_length(9.0)
			2:
				c.v.y -= G * h
				c.at += c.v * h
				c.lean += c.lean_v * h
			3:                                                 # the foam holds it, then lets it down
				c.v *= exp(-h * 9.0)
				c.v.y -= 11.0 * h
				c.lean_v *= exp(-h * 7.0)
				c.lean += c.lean_v * h
				c.at += c.v * h
				if c.v.length_squared() < 2.6 and c.clock > (end + 3.0) / BELT + 5.6:
					c.doing = 4


# --- the way out of town: a parcel as big as a cathedral -------------------------------------------------------------------------

func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("bg_gate"):
		return null
	var n := box("bg_gate", true)
	n.add_child(box("bg_front", true))
	n.position = Vector3(a.x - 4.0, -0.05, 0.0)
	return n


func play_gate(_a: Landmarks.Actor, _dt: float) -> void:
	pass
