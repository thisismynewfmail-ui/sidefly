extends District
## World 1. Parcels and packing tape at dusk: teal sky, one warm lamp, pink and cyan tubes.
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
			{"kind": "props", "z": -5.6, "depth": 0.6, "gap": [7.0, 24.0], "names": {"bx_lamp": 4, "bx_tree": 3, "bx_parcels": 2, "bx_vend": 1, "bx_nothrow": 1, "bx_hydrant": 2, "bx_poster": 1}, "margin": 10.0},
			{"kind": "towers", "z": -24.0, "s": 1.0, "gap": [14.0, 46.0], "floors": [0, 3], "tall": 0.35, "base": base, "mid": mid, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [4.0, 40.0], "floors": [3, 7], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [2.0, 60.0], "floors": [4, 9], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 320.0},
		],
		"marks": [
			{"kind": "crane", "x": 236.0, "z": -21.0},
			{"kind": "belt", "x": 322.0, "y": 24.0, "z": -20.0, "n": 3},
			{"kind": "stacker", "x": 596.0, "z": -27.0},
			{"kind": "belt", "x": 856.0, "y": 24.0, "z": -20.0, "n": 2},
			{"kind": "crane", "x": 1010.0, "z": -21.0},
		],
		"traffic": [
			{"prop": "bx_car", "z": -8.6, "n": 4, "speed": [14.0, 14.0], "road": true},
			{"prop": "bx_van", "z": -8.6, "n": 1, "speed": [14.0, 14.0], "road": true},
			{"prop": "bx_van", "z": -12.9, "n": 2, "speed": [9.0, 9.0], "road": true},
			{"prop": "bx_car", "z": -12.9, "n": 2, "speed": [9.0, 9.0], "road": true},
			{"prop": "bx_drone", "z": -14.0, "y": 14.0, "spread": 26.0, "n": 4, "speed": [2.0, 6.0], "bob": 0.8},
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
	return {"home": [-46.0, 4.0], "gate": [-30.0, 90.0], "stacker": [-34.0, 46.0], "crane": [-12.0, 62.0], "belt": [-4.0, 90.0]}


func make_home(a: Landmarks.Actor) -> Node3D:
	var n := box("bh_home", true)
	if n == null:
		return null
	n.position = Vector3(-15.5, -0.05, -19.4)
	return n


func play_home(_a: Landmarks.Actor, _dt: float) -> void:
	pass


## The traffic robot. Something lives under its hat.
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
	n.position = Vector3(a.x, ground(a.x), -1.0)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"scarecrow":
			act.data["t0"] = Stage.now
			if Game.find_charm("clover"):
				fx.burst(Vector3(act.x, ground(act.x) + 4.6, 0.3), Color("6fd84a"), 18, 12.0))
	return n


func play_scarecrow(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var hat := a.node.get_node("Hat") as Node3D
	var arm := a.node.get_node("Arm") as Node3D
	arm.rotation.z = 0.55 + 0.45 * sin(t * 5.0)
	a.node.rotation.z = 0.02 * sin(t * 2.0)
	if a.data.has("t0"):
		var u: float = t - float(a.data.t0)
		var f := Vector3(0.6 * u, 9.0 * u - 6.0 * u * u, 0.4)
		if u < 1.6:
			hat.position = Vector3(0, 3.66, -0.45) + f
			hat.rotation.z = -u * 7.0
		else:
			hat.position = Vector3(1.4, 0.05, 0.6)
			hat.rotation.z = PI * 0.94


## Two paper plates, one resident, a beam.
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
	n.add_child(beam)
	n.position = Vector3(a.x, a.data.y + 0.8, -0.8)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"ufo":
			Game.award("ufo")
			act.data["t0"] = Stage.now
			lm.now(act)["gone"] = false)
	return n


func play_ufo(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var y: float = a.data.y + 0.8 + 0.35 * sin(t * 1.6)
	var x := a.x + 0.6 * sin(t * 0.8)
	if a.data.has("t0"):
		var u: float = maxf(t - float(a.data.t0) - 2.2, 0.0)
		y += u * u * 14.0
		x += u * u * 9.0
	a.node.position = Vector3(x, y, -0.8)
	a.node.rotation.z = 0.10 * sin(t * 1.1)


## Sixty metres of cardboard, very careful with parcels.
func make_stacker(a: Landmarks.Actor) -> Node3D:
	var n := box("bs_body", true)
	if n == null:
		return null
	n.position = Vector3(a.x, -0.05, float(a.data.get("z", -27.0)))
	var head := box("bs_head", true)
	head.name = "Head"
	head.position = Vector3(0, 37.0, 0.2)
	n.add_child(head)
	for side in 2:
		var arm := box("bs_arm", true)
		arm.name = "Arm%d" % side
		n.add_child(arm)
		var fore := box("bs_fore", true)
		fore.name = "Fore%d" % side
		n.add_child(fore)
	var load_ := box("bs_load", true)
	load_.name = "Load"
	n.add_child(load_)
	return n


func play_stacker(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	var dx := clampf((p.x - a.x) / 60.0, -1.0, 1.0)
	var dy := clampf((p.y - 44.0) / 60.0, -1.0, 1.0)
	var head := n.get_node("Head") as Node3D
	head.rotation = Vector3(-dy * 0.16, dx * 0.42, -dx * 0.05 + 0.03 * sin(t * 1.3))
	head.position.y = 37.0 + 0.35 * sin(t * 1.1)
	# right arm: lifts a parcel from here to there, forever
	var u := fposmod(t * 0.085, 1.0)
	var k := smoothstep(0.08, 0.42, u) - smoothstep(0.58, 0.92, u)
	var hand := Vector2(lerpf(38.0, 22.0, k), lerpf(26.0, 47.0, sin(k * PI) * 0.35 + k * 0.65))
	var tip := reach_for(n, 0, Vector2(15.6, 28.6), hand, 1.0, 19.0, 20.0)
	var elbow := (n.get_node("Fore0") as Node3D).position
	tip = Vector2(elbow.x, elbow.y) + (tip - Vector2(elbow.x, elbow.y)) * 1.175
	var load_ := n.get_node("Load") as Node3D
	load_.position = Vector3(tip.x, tip.y, 2.4)
	load_.rotation.z = 0.10 * sin(t * 1.6) + 0.05 * sin(t * 2.7)
	# left arm: waves when the letter comes by
	var near := clampf(1.0 - absf(p.x - a.x + 10.0) / 70.0, 0.0, 1.0)
	var wave := Vector2(-36.0 + 3.0 * sin(t * 1.0), 18.0 + 2.0 * sin(t * 0.8)).lerp(Vector2(-33.0 + 5.0 * sin(t * 5.2), 55.0 + 2.0 * cos(t * 5.2)), smoothstep(0.1, 0.6, near))
	reach_for(n, 1, Vector2(-15.6, 28.6), wave, -1.0, 19.0, 20.0)


## A tower crane made of rulers.
func make_crane(a: Landmarks.Actor) -> Node3D:
	var n := box("bv_crane", true)
	if n == null:
		return null
	n.position = Vector3(a.x, -0.05, float(a.data.get("z", -21.0)))
	var hook := box("bv_hook", true)
	hook.name = "Hook"
	n.add_child(hook)
	return n


func play_crane(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now + a.x
	var hook := a.node.get_node("Hook") as Node3D
	hook.position = Vector3(lerpf(12.0, 50.0, 0.5 + 0.5 * sin(t * 0.16)), 70.0, -0.6)
	hook.rotation.z = 0.10 * cos(t * 0.16) + 0.03 * sin(t * 0.9)


## Boxes on their way to somewhere.
func make_belt(a: Landmarks.Actor) -> Node3D:
	if not kit.has("bv_belt"):
		return null
	var n := Node3D.new()
	var runs: int = a.data.get("n", 3)
	for i in runs:
		var b := box("bv_belt", true)
		b.position.x = 12.0 + i * 24.0
		n.add_child(b)
	for i in runs * 2 + 1:
		var c := box("bv_crate_a" if i % 2 else "bv_crate_b")
		c.name = "Crate%d" % i
		n.add_child(c)
	n.position = Vector3(a.x, float(a.data.get("y", 24.0)), float(a.data.get("z", -20.0)))
	return n


func play_belt(a: Landmarks.Actor, _dt: float) -> void:
	var runs: int = a.data.get("n", 3)
	var L := runs * 24.0 + 30.0
	var on := smoothstep(0.0, 1.0, (stage.front - a.x - runs * 24.0) / 20.0)
	for i in runs * 2 + 1:
		var c := a.node.get_node("Crate%d" % i) as Node3D
		var x := fposmod(Stage.now * 3.2 + i * L / (runs * 2 + 1), L)
		var y := 1.6
		var over := x - runs * 24.0
		if over > 0.0:
			y -= over * over * 0.16
		c.position = Vector3(x, y, -1.4)
		c.rotation.z = -clampf(over, 0.0, 12.0) * 0.18
		c.scale = Vector3.ONE * maxf(on * smoothstep(0.0, 2.0, x), 0.0001)


## The way out of town: a parcel as big as a cathedral.
func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("bg_gate"):
		return null
	var n := box("bg_gate", true)
	n.add_child(box("bg_front", true))
	n.position = Vector3(a.x - 4.0, -0.05, 0.0)
	return n


func play_gate(_a: Landmarks.Actor, _dt: float) -> void:
	pass
