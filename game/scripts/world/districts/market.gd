extends District
## World 3. The street kitchen of the city, after midnight: tins, chopsticks and paper lanterns, red and amber and jade.
static func look() -> Dictionary:
	# the front row is there to be looked at, the second row holds up the signs: so the same storey seldom shows twice in one picture
	var near := {"nm_can": 3, "nm_cups": 3, "nm_egg": 3, "nm_takeaway": 2, "nm_scaffold": 3, "nm_sardine": 3, "nm_caps": 3, "nm_fish": 2, "nm_steamer": 2, "nm_drawers": 3, "nm_flats": 3}
	var mid := {"nm_can": 3, "nm_cups": 3, "nm_egg": 1, "nm_takeaway": 2, "nm_scaffold": 1, "nm_sardine": 2, "nm_caps": 2, "nm_fish": 2, "nm_steamer": 3, "nm_drawers": 2, "nm_flats": 1}
	var far := {"nm_can": 3, "nm_cups": 3, "nm_egg": 3, "nm_takeaway": 2, "nm_scaffold": 1, "nm_sardine": 3, "nm_caps": 3, "nm_fish": 1, "nm_steamer": 2, "nm_drawers": 2, "nm_flats": 1}
	var crown := {"nm_crown_can": 3, "nm_crown_lanterns": 3, "nm_crown_bowl": 2, "nm_crown_teapot": 2, "nm_crown_umbrellas": 2, "nm_crown_soup": 1}
	var base := {"nm_stall": 4, "nm_grill": 3, "nm_bottles": 3, "nm_takeaway": 1, "nm_flats": 1, "nm_cups": 1}
	return {
		"set": "market",
		"airy": ["nm_scaffold"],                # not for the far towers: one can look through them
		"pops": ["nm_lamp", "nm_tree", "nm_cart", "nm_table", "nm_menu", "nm_crates", "nm_sauce", "nm_dishes", "nm_wires"],
		"movers": ["nm_trike", "nm_bus", "nm_delivery", "nm_sky"],
		"lanes": [
			{"kind": "deck", "z": 0.0, "names": ["nm_deck_a", "nm_deck_b", "nm_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.6, "gap": [6.0, 20.0], "names": {"nm_lamp": 4, "nm_tree": 2, "nm_cart": 2, "nm_table": 2, "nm_menu": 1, "nm_crates": 1, "nm_sauce": 1, "nm_dishes": 1}, "margin": 10.0},
			{"kind": "props", "z": -19.8, "depth": 0.1, "gap": [-1.0, 26.0], "names": {"nm_wires": 1}, "margin": 26.0},
			{"kind": "towers", "z": -24.0, "s": 1.0, "gap": [10.0, 38.0], "floors": [1, 4], "tall": 0.35, "base": base, "mid": near, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [4.0, 38.0], "floors": [4, 8], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [2.0, 56.0], "floors": [5, 10], "tall": 0.3, "base": base, "mid": far, "crown": crown, "step": 320.0},
		],
		"marks": [
			{"kind": "lucky", "x": 25.0, "s": 0.88},
			{"kind": "ladle", "x": 250.0},
			{"kind": "parade", "x": 520.0},
			{"kind": "susan", "x": 860.0},
			{"kind": "bridge", "x": 1215.0, "y": 26.0},
			{"kind": "wok", "x": 2050.0},
			{"kind": "lucky", "x": 2730.0},
			{"kind": "ladle", "x": 3400.0},
			{"kind": "susan", "x": 3760.0},
			{"kind": "parade", "x": 4030.0},
			{"kind": "wok", "x": 4850.0},
			{"kind": "bridge", "x": 5145.0, "y": 24.0},
		],
		"traffic": [
			{"prop": "nm_trike", "z": -10.6, "n": 4, "speed": [6.0, 10.0], "road": true},
			{"prop": "nm_bus", "z": -13.4, "n": 2, "speed": [9.0, 13.0], "road": true},
			{"prop": "nm_delivery", "z": -14.0, "y": 14.0, "spread": 26.0, "n": 4, "speed": [2.0, 5.0], "bob": 0.9},
			{"prop": "nm_sky", "z": -19.0, "y": 24.0, "spread": 40.0, "s": 0.9, "n": 7, "speed": [0.5, 1.6], "bob": 1.4},
			{"prop": "nm_sky", "z": -52.0, "y": 34.0, "spread": 70.0, "s": 1.5, "n": 18, "speed": [0.6, 2.0], "bob": 2.0},
			{"prop": "nm_sky", "z": -130.0, "y": 60.0, "spread": 120.0, "s": 2.6, "n": 28, "speed": [0.6, 2.2], "bob": 2.6},
		],
		"zones": [
			{"at": 0.0, "top": Color("#160a20"), "mid": Color("#661b2a"), "low": Color("#ff8c40"), "cloud": Color(0.66, 0.24, 0.20, 0.60), "stars": 0.45,
				"key": Color("#fff0d6"), "key_m": 1.62, "amb": Color("#7c9cd0"), "amb_m": 0.46, "street": Color("#ff6a34"), "street_m": 0.42,
				"fog": Color("#43183a"), "fog_a": 0.94, "fog2": Color("#f07a3c"), "fog_h": 24.0, "fog_start": 14.0, "fog_range": 270.0, "neon": 1.08},
			{"at": 0.5, "top": Color("#0e0819"), "mid": Color("#481222"), "low": Color("#f26a30"), "cloud": Color(0.46, 0.15, 0.15, 0.62), "stars": 0.65,
				"key": Color("#ffe8cc"), "key_m": 1.42, "amb": Color("#6a86c8"), "amb_m": 0.46, "street": Color("#ff5a2c"), "street_m": 0.48,
				"fog": Color("#331236"), "fog_a": 0.94, "fog2": Color("#d9592a"), "fog_h": 28.0, "fog_start": 14.0, "fog_range": 260.0, "neon": 1.18},
			{"at": 1.0, "top": Color("#06050d"), "mid": Color("#260c20"), "low": Color("#b83f28"), "cloud": Color(0.26, 0.09, 0.13, 0.65), "stars": 0.95,
				"key": Color("#ffe0c6"), "key_m": 1.22, "amb": Color("#5670bc"), "amb_m": 0.46, "street": Color("#ff4c26"), "street_m": 0.56,
				"fog": Color("#200c2e"), "fog_a": 0.95, "fog2": Color("#9e3824"), "fog_h": 32.0, "fog_start": 14.0, "fog_range": 240.0, "neon": 1.30},
		],
	}


func clear() -> Dictionary:
	return {"gate": [-30.0, 90.0], "air": [-10.0, 10.0], "cat": [-13.0, 13.0], "window": [-17.0, 17.0], "ape": [-25.0, 25.0], "blimp": [-20.0, 20.0],
		"ladle": [-18.0, 18.0], "parade": [-28.0, 18.0], "lucky": [-14.0, 16.0], "susan": [-15.5, 14.5], "bridge": [-28.0, 28.0], "wok": [-15.0, 18.0]}


## Steam, the paper kind: a puff now and then, warm from below.
func steam(at: Vector3, dt: float, wide := 1.0, size := 1.0, every := 0.28) -> void:
	if fposmod(Stage.now + at.x * 0.37, every) < dt and absf(at.x - stage.view.x) < 80.0:
		fx.put(Fx.PUFF, at + Vector3(fx.r(-wide, wide), 0.0, fx.r(-0.6, 0.6)), Vector3(fx.r(-0.5, 1.0), fx.r(2.2, 4.0), 0.0) * (0.6 + 0.4 * size),
			size * fx.r(0.7, 1.35), fx.r(1.7, 2.8), Color("d9a08c"), 0.06, -0.5, 0.45)


# --- things with a part in the game ----------------------------------------------------------------------------------------------

## The cat from the poster. She answers to Tape, but not now.
func make_cat(a: Landmarks.Actor) -> Node3D:
	var n := box("no_catbase", true)
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y) - 17.0, 0.0)
	hang(n, "no_cat", "Body", Vector3(0.6, 14.72, -3.9), true)
	var head := hang(n, "no_cathead", "Head", Vector3(-3.2, 16.75, -2.9), true)
	hang(head, "no_catlid", "LidL", Vector3(-1.18, 0.16, 1.72), true)
	hang(head, "no_catlid", "LidR", Vector3(0.48, 0.16, 1.72), true)
	var link: Node3D = n
	for i in 6:
		link = hang(link, "no_cattip" if i == 5 else "no_cattail", "Tail", Vector3(4.45, 15.9, -1.5) if i == 0 else Vector3(1.45, 0, 0), true)
		if i:
			link.scale = Vector3.ONE * 0.95
	for i in 3:
		hang(n, "no_zzz", "Zzz%d" % i)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"cat":
			act.data["t0"] = Stage.now
			if Game.find_charm("whisker"):
				fx.burst(Vector3(act.x - 3.0, float(act.data.y) + 2.5, 0.3), Color("ffa024"), 18, 12.0))
	return n


func play_cat(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	var d := p.distance_to(Vector2(a.x, float(a.data.y)))
	var alert := smoothstep(46.0, 18.0, d)
	var u := t - float(a.data.get("t0", -100.0))
	var happy := smoothstep(0.0, 0.3, u) * smoothstep(9.0, 8.0, u)
	var purr := happy * sin(t * 62.0) * 0.022
	var breath := sin(t * 1.45)
	var body := n.get_node("Body") as Node3D
	body.scale = Vector3(1.0 - 0.006 * breath, 1.0 + 0.030 * breath, 1.0 + 0.02 * breath)
	body.position.x = 0.6 + purr
	var head := n.get_node("Head") as Node3D
	var up := clampf((p.y - 17.0) / 26.0, -0.6, 1.0)
	head.position = Vector3(-3.2 - purr, 16.70 + 0.10 * sin(t * 1.45 - 0.5) + 0.35 * alert + 0.25 * happy, -2.9)
	head.rotation = Vector3(-0.10 * up * alert, 0.0, 0.10 + 0.02 * breath - 0.12 * alert * up + 0.05 * happy * sin(t * 2.2))
	# one eye opens, just enough
	for side in 2:
		var lid := head.get_node("LidL" if side == 0 else "LidR") as Node3D
		var open := (alert * (1.0 - happy)) * (0.62 if side == 0 else 0.0)
		var x := -1.18 if side == 0 else 0.48
		lid.position = Vector3(x, 0.16 + 0.42 * open, 1.72 - 0.10 * open)
		lid.scale = Vector3(1.0, maxf(1.0 - 1.15 * open, 0.05), 1.0)
		lid.rotation.z = PI * smoothstep(0.3, 0.7, happy)
	# a tail with its own opinions
	var link: Node3D = n
	var rest := [-0.12, -0.62, -0.60, 0.16, 0.66, 0.70]
	var wild := 1.0 + 1.6 * happy + 0.5 * alert
	for i in 6:
		link = link.get_node("Tail") as Node3D
		link.rotation.z = rest[i] + 0.10 * wild * sin(t * (0.9 + 0.9 * happy) - i * 0.75) * (0.3 + i * 0.22)
	for i in 3:
		var z := n.get_node("Zzz%d" % i) as Node3D
		var k := fposmod(t * 0.17 + i / 3.0, 1.0)
		var s := (0.32 + 0.75 * k) * smoothstep(0.0, 0.12, k) * smoothstep(1.0, 0.86, k) * (1.0 - alert) * (1.0 - happy)
		z.visible = s > 0.02
		z.scale = Vector3.ONE * maxf(s, 0.02)
		z.position = Vector3(-5.0 - 2.6 * k + 0.35 * sin(k * 9.0), 18.8 + 4.8 * k, -1.6)
		z.rotation.z = 0.25 * sin(k * 7.0 + i)


## The kitchen that is open at both ends. In through one window, out through the other.
func make_window(a: Landmarks.Actor) -> Node3D:
	var n := box("no_kitchen", true)
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y) - 13.0, 0.0)
	var l := hang(n, "no_frame_l", "FrameL", Vector3(-7.0, 13.0, 0.0), true)
	l.rotation.y = -PI / 3.0
	var r := hang(n, "no_frame_r", "FrameR", Vector3(7.0, 13.0, 0.0), true)
	r.rotation.y = PI / 3.0
	hang(n, "no_cook", "Cook", Vector3(-2.0, 10.1, -5.4), true)
	hang(n, "no_cookhat", "Hat", Vector3(-2.0, 13.4, -5.4), true)
	hang(n, "no_cookarm", "Arm", Vector3(-1.2, 11.75, -5.0), true)
	hang(n, "no_cake", "Cake", Vector3(1.2, 12.0, -4.8), true)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"window":
			act.data["t0"] = Stage.now
			Game.award("window")
			if Game.find_charm("matchbook"):
				fx.burst(Vector3(act.x + 2.0, float(act.data.y) + 1.0, 0.3), Color("ff7a2a"), 18, 12.0))
	return n


func play_window(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	steam(n.position + Vector3(4.1, 21.8, -6.6), dt, 0.4, 1.2, 0.4)
	var u := t - float(a.data.get("t0", -100.0))
	var fright := smoothstep(0.0, 0.08, u) * smoothstep(3.2, 2.2, u)
	n.rotation.z = 0.012 * sin(u * 21.0) * exp(-u * 2.2) if u < 4.0 else 0.0
	var cook := n.get_node("Cook") as Node3D
	var look_at_it := clampf((stage.plane_at.x - a.x) / 30.0, -1.0, 1.0) * near(a, 90.0)
	var bob := absf(sin(t * 3.9)) * 0.10
	cook.position.y = 10.1 + bob * (1.0 - fright) + 0.9 * fright * absf(sin(u * 9.0)) * exp(-u)
	cook.rotation = Vector3(0.0, look_at_it * 0.5 + 0.25 * sin(t * 0.7) * (1.0 - near(a, 60.0)), 0.05 * sin(t * 3.9) + 0.16 * fright * sin(u * 24.0))
	# the hat goes up and comes down again on the right head
	var hat := n.get_node("Hat") as Node3D
	var h := 0.0
	var spin := 0.0
	if u < 2.4:
		var k := u / 2.4
		h = 4.0 * k * (1.0 - k) * 2.3
		spin = k * TAU * 2.0
	hat.position = Vector3(-2.0 + 0.9 * sin(spin * 0.5), cook.position.y + 3.28 + h, -5.4 + 1.4 * sin(spin * 0.25) * smoothstep(0.0, 0.3, h))
	hat.rotation.z = cook.rotation.z - spin
	# pancakes
	var c := fposmod(t / 1.9, 1.0)
	var flick := smoothstep(0.0, 0.10, c) * smoothstep(0.34, 0.14, c)
	var arm := n.get_node("Arm") as Node3D
	arm.position = Vector3(-1.25, cook.position.y + 1.62, -4.9)
	arm.rotation.z = -0.02 + 0.34 * flick - 0.10 * smoothstep(0.80, 0.92, c) * smoothstep(1.0, 0.92, c)
	var cake := n.get_node("Cake") as Node3D
	var f := clampf((c - 0.12) / 0.72, 0.0, 1.0)
	var pan := arm.position + Vector3(cos(arm.rotation.z) * 2.5, sin(arm.rotation.z) * 2.5 + 0.14, 0.2)
	cake.position = Vector3(pan.x + 0.15 * sin(f * PI), pan.y + 4.0 * f * (1.0 - f) * 2.6, pan.z)
	cake.rotation = Vector3(0.0, 0.0, arm.rotation.z + f * TAU * 1.5)


## Head cook of the whole quarter. Eight arms, one pot, no reservations.
const TENT := [4.4, 4.0, 3.6]
## where each arm grows (x, y, z), how it lies (four angles, degrees) and how lively it is
const ARMS := [
	[Vector3(7.2, 32.6, -12.0), [-18.0, 40.0, 40.0, 20.0], 0.55],
	[Vector3(-7.2, 32.6, -12.0), [198.0, -40.0, -45.0, -30.0], 0.45],
	[Vector3(6.0, 32.4, -8.6), [-40.0, -35.0, 30.0, 40.0], 1.0],
	[Vector3(-6.0, 32.4, -8.6), [220.0, 35.0, -30.0, -40.0], 1.0],
	[Vector3(4.6, 33.0, -19.0), [48.0, 20.0, -30.0, -40.0], 1.3],
	[Vector3(-4.6, 33.0, -19.0), [132.0, -20.0, 30.0, 40.0], 1.3],
	[Vector3(1.9, 32.0, -6.6), [-80.0, 15.0, 30.0, 30.0], 0.8],
	[Vector3(-2.1, 32.0, -6.6), [256.0, -15.0, -26.0, -30.0], 0.8],
]


func make_ape(a: Landmarks.Actor) -> Node3D:
	var n := box("no_cantower", true)
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y) - 30.7, -1.5)
	hang(n, "no_octopot", "Pot", Vector3(0, 24.0, -14.5), true)
	var head := hang(n, "no_octo", "Head", Vector3(0, 32.2, -14.5), true)
	hang(head, "no_octolid", "Lid", Vector3(1.2, 10.4, 0.0), true)
	for i in ARMS.size():
		var link := n
		for k in 4:
			link = hang(link, "no_tent_" + "abcd"[k], ("Arm%d" % i) if k == 0 else "Next", ARMS[i][0] if k == 0 else Vector3(TENT[k - 1], 0, 0), true)
		if i == 0:
			hang(link, "no_stick", "Stick0", Vector3(2.0, 1.2, 0.5), true)
			hang(link, "no_stick", "Stick1", Vector3(2.0, 1.2, 0.9), true)
	hang(n, "no_cup", "Cup", Vector3.ZERO, true)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"ape":
			act.data["t0"] = Stage.now
			act.data["side"] = 1.0 if float(e.get("x", act.x)) > act.x else -1.0
			Game.award("ape")
			fx.burst(Vector3(act.x, float(act.data.y) + 3.0, 0.3), Color("ffa024"), 14, 14.0))
	return n


func play_ape(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	steam(n.position + Vector3(6.8 * sin(t * 2.3), 33.2, -9.5), dt, 1.2, 1.9, 0.22)
	var p := stage.plane_at
	var dx := clampf((p.x - a.x) / 50.0, -1.0, 1.0)
	var dy := clampf((p.y - 38.0) / 40.0, -1.0, 1.0)
	var hot := near(a, 80.0)
	var u := t - float(a.data.get("t0", -100.0))
	var side := float(a.data.get("side", 1.0))
	var swat := smoothstep(0.0, 0.16, u) * smoothstep(1.5, 0.35, u)
	var beat: float = stage.beat.x
	var head := n.get_node("Head") as Node3D
	head.position = Vector3(0.5 * sin(t * 0.8), 32.2 + 0.35 * sin(t * 1.3) + 0.8 * swat, -14.5)
	head.rotation = Vector3(-dy * 0.16 * hot, dx * 0.42 * hot, -dx * 0.10 * hot + 0.035 * sin(t * 0.9))
	head.scale = Vector3(1.0 - 0.012 * sin(t * 1.3), 1.0 + 0.02 * sin(t * 1.3), 1.0 - 0.012 * sin(t * 1.3))
	var lid := head.get_node("Lid") as Node3D
	var jump := swat * 3.4 + 0.25 * beat
	lid.position = Vector3(1.3, 10.3 + jump, 0.0)
	lid.rotation.z = -0.20 - 0.05 * sin(t * 1.3 + 0.8) - 0.5 * swat * side
	for i in ARMS.size():
		var rest: Array = ARMS[i][1]
		var lively: float = ARMS[i][2]
		var link := n
		var sum := 0.0
		var tip := Vector2(ARMS[i][0].x, ARMS[i][0].y)
		for k in 4:
			link = link.get_node(("Arm%d" % i) if k == 0 else "Next") as Node3D
			var w := deg_to_rad(rest[k]) + lively * (0.05 + 0.055 * k) * sin(t * (0.95 + 0.07 * i) - k * 0.85 + i * 2.1)
			if i == 0:                                     # the chopsticks try to pick the letter out of the air
				w += [0.30, 0.10, 0.0, 0.0][k] * dy * hot
			if (i == 2 and side > 0.0) or (i == 3 and side < 0.0):
				w += (1.0 if i == 2 else -1.0) * swat * [1.25, 0.55, -0.15, -0.5][k]
			link.rotation.z = w
			sum += w
			if k < 3:
				tip += Vector2(cos(sum), sin(sum)) * TENT[k]
		if i == 0:
			var snap := 0.5 + 0.5 * sin(t * (2.0 + 5.0 * smoothstep(0.5, 1.0, hot)))
			for q in 2:
				var st := link.get_node("Stick%d" % q) as Node3D
				st.rotation.z = -sum + 2.55 + (0.03 + 0.16 * snap) * (1.0 if q == 0 else -1.0)
		if i == 1:
			var cup := n.get_node("Cup") as Node3D
			var c := tip + Vector2(cos(sum - 0.5), sin(sum - 0.5)) * 2.3
			cup.position = Vector3(c.x, c.y + 0.4, ARMS[i][0].z + 1.7)
			cup.rotation.z = 0.10 * sin(t * 1.1) - 0.05


## A lantern fish. She has right of way.
func make_blimp(a: Landmarks.Actor) -> Node3D:
	var n := box("no_fish")
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y), -10.0)
	hang(n, "no_fishjaw", "Jaw", Vector3(-5.3, -0.15, 0))
	hang(n, "no_fishtail", "Tail", Vector3(6.3, 0, 0))
	hang(n, "no_fishfin", "Fin", Vector3(-2.6, -0.9, 3.35))
	hang(n, "no_fishlure", "Lure", Vector3(-6.6, 3.0, 0.4))
	return n


func play_blimp(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	n.position = Vector3(a.x + 9.0 * sin(t * 0.09), float(a.data.y) + 1.4 * sin(t * 0.5), -10.0)
	n.rotation = Vector3(0.0, 0.16 * sin(t * 0.31), 0.05 * sin(t * 0.5 + 0.8))
	(n.get_node("Jaw") as Node3D).rotation.z = 0.20 + 0.07 * sin(t * 0.9) + 0.22 * smoothstep(0.55, 0.95, near(a, 60.0)) * (0.6 + 0.4 * sin(t * 7.0))
	(n.get_node("Tail") as Node3D).rotation = Vector3(0.0, 0.55 * sin(t * 1.7), 0.05 * sin(t * 1.7 + 1.0))
	(n.get_node("Fin") as Node3D).rotation = Vector3(0.45 + 0.35 * sin(t * 2.1), 0.0, 0.15 * sin(t * 2.1 + 0.9))
	(n.get_node("Lure") as Node3D).rotation.z = 0.10 * sin(t * 0.9) + 0.04 * sin(t * 2.3)


## Last orders. The bar at the end of the quarter, its shutter already half down.
func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("no_gate"):
		return null
	var n := box("no_gate", true)
	n.add_child(box("no_gatefront", true))
	n.position = Vector3(a.x - 4.0, -0.05, 0.0)
	for i in 8:
		var s := hang(n, "no_slatend" if i == 0 else "no_slat", "Slat%d" % i, Vector3.ZERO, true)
		s.rotation.y = -PI / 3.0
	hang(n, "no_hand", "Hour", Vector3(35.4, 18.4, -19.0), true).scale = Vector3.ONE * 0.74
	hang(n, "no_hand", "Minute", Vector3(35.4, 18.4, -18.8), true)
	hang(n, "no_bell", "Bell", Vector3(9.4, 46.0, -5.0), true)
	return n


func play_gate(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var away := a.x - stage.plane_at.x
	var up := smoothstep(78.0, 24.0, away)
	for i in 8:
		var s := n.get_node("Slat%d" % i) as Node3D
		var z := 19.5 + 3.0 * i + 24.0 * up + 0.10 * sin(t * 1.1) * (1.0 - up)
		s.position = Vector3(0.0, z, -8.5)
		s.visible = z < 45.4
	# five to twelve, until you arrive
	var late := clampf(1.0 - away / 130.0, 0.0, 1.0)
	var m := lerpf(0.60, 0.0, late)
	var tick := floorf(t)
	m += 0.02 * exp(-(t - tick) * 9.0) * sin((t - tick) * 40.0)
	(n.get_node("Minute") as Node3D).rotation.z = m
	(n.get_node("Hour") as Node3D).rotation.z = 0.05 + m * 0.083
	var ring := smoothstep(0.02, 0.25, up) * smoothstep(-40.0, 10.0, away)
	(n.get_node("Bell") as Node3D).rotation.z = 0.04 * sin(t * 0.9) + 0.62 * ring * sin(t * 6.4)


# --- wind ---------------------------------------------------------------------------------------------------------------------------

func air_source(kind: StringName, _half: float) -> Node3D:
	var n := Node3D.new()
	match kind:
		&"vent":
			if hang(n, "no_pot", "Pot", Vector3(0, 0, -0.45), true) == null:
				return null
			hang(n, "no_potlid", "Lid", Vector3(0, 4.3, -0.45), true)
		&"thermal":
			if hang(n, "no_grill", "Grill", Vector3(0, 0, 0.0), true) == null:
				return null
		&"sink":
			if hang(n, "no_ac", "Box") == null:
				return null
			hang(n, "no_fan", "Fan", Vector3(4.6, 3.75, 1.9))
		_:
			return null
	return n


func play_air_source(kind: StringName, node: Node3D, on: float, _dt: float) -> void:
	var t := Stage.now
	match kind:
		&"vent":
			var lid := node.get_node("Lid") as Node3D
			lid.position.y = 4.30 + on * (1.15 + 0.22 * sin(t * 21.0)) + 0.03 * (1.0 - on) * absf(sin(t * 13.0))
			lid.rotation.z = on * 0.11 * sin(t * 15.0) + 0.02 * (1.0 - on) * sin(t * 13.0)
			(node.get_node("Pot") as Node3D).rotation.z = on * 0.012 * sin(t * 27.0)
		&"sink":
			(node.get_node("Fan") as Node3D).rotation.z = -t * 7.0
			node.rotation.z = 0.02 * sin(t * 0.6)


# --- scenery ------------------------------------------------------------------------------------------------------------------------

## A gallows for a spoon. The soup is neon and there is always more.
func make_ladle(a: Landmarks.Actor) -> Node3D:
	var n := box("no_ladlestand", true)
	if n == null:
		return null
	n.position = Vector3(a.x, -0.05, -19.4)
	hang(n, "no_ladle", "Ladle", Vector3(-1.0, 29.6, -2.6), true)
	hang(n, "no_pour", "Pour", Vector3.ZERO, true)
	return n


func play_ladle(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now + a.x
	var n := a.node
	var c := fposmod(t / 9.0, 1.0)
	var pour := smoothstep(0.18, 0.34, c) * smoothstep(0.80, 0.62, c)
	var tilt := lerpf(0.14, -0.20, pour) + 0.02 * sin(t * 1.1)
	var l := n.get_node("Ladle") as Node3D
	l.rotation.z = tilt
	var lip := Vector2(-1.0, 29.6) + Vector2(12.0, -4.4).rotated(tilt)
	var s := n.get_node("Pour") as Node3D
	var flow := smoothstep(0.55, 0.9, pour)
	s.visible = flow > 0.01
	s.position = Vector3(lip.x - 0.3 + 0.10 * sin(t * 3.0), lip.y, -2.8)
	s.scale = Vector3(maxf(flow, 0.02) * (1.0 + 0.06 * sin(t * 11.0)), (lip.y - 9.5) / 12.0, 1.0)
	steam(n.position + Vector3(6.4, 10.4, -3.6), dt, 5.0, 1.3 + 0.8 * flow, 0.34 - 0.14 * flow)


## The fire brigade's eel, out for its walk.
func make_parade(a: Landmarks.Actor) -> Node3D:
	if not kit.has("no_eelhead"):
		return null
	var n := Node3D.new()
	hang(n, "no_eelhead", "Head", Vector3.ZERO, true)
	for i in 6:
		hang(n, "no_eeltail" if i == 5 else "no_eelseg", "Seg%d" % i, Vector3.ZERO, true)
	for i in 7:
		hang(n, "no_bearer", "Man%d" % i, Vector3.ZERO, true)
	n.position = Vector3(a.x, -0.05, -20.6)
	return n


func play_parade(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var at := Vector2(5.0 + 5.0 * sin(t * 0.33) + 1.2 * sin(t * 1.7), 8.8 + 0.7 * sin(t * 2.0))
	var head := n.get_node("Head") as Node3D
	head.position = Vector3(at.x, at.y, 0.0)
	head.rotation.z = 0.16 * sin(t * 2.0 + 0.9)
	_man(n, 0, head, 1.6, t)
	for i in 6:
		var s := n.get_node("Seg%d" % i) as Node3D
		var w := 0.26 * sin(t * 2.0 - (i + 1) * 0.95)
		s.position = Vector3(at.x, at.y, -0.03 * (i + 1))
		s.rotation.z = w
		at -= Vector2(cos(w), sin(w)) * 3.4
		_man(n, i + 1, s, -1.2 if i == 5 else -1.7, t)


func _man(n: Node3D, i: int, over: Node3D, along: float, t: float) -> void:
	var m := n.get_node("Man%d" % i) as Node3D
	var foot := Vector2(over.position.x, over.position.y) + Vector2(along, -6.0).rotated(over.rotation.z)
	m.position = Vector3(foot.x, 0.30 * absf(sin(t * 4.0 + i * 1.7)), -0.2)
	m.rotation.z = 0.10 * sin(t * 4.0 + i * 1.7)


## The doorman. Has waved at every letter so far.
func make_lucky(a: Landmarks.Actor) -> Node3D:
	var n := box("no_lucky", true)
	if n == null:
		return null
	n.scale = Vector3.ONE * float(a.data.get("s", 1.0))
	n.position = Vector3(a.x, -0.05, -19.4)
	hang(n, "no_luckyarm", "Arm0", Vector3.ZERO, true)
	hang(n, "no_luckyhand", "Fore0", Vector3.ZERO, true)
	return n


func play_lucky(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now + a.x * 0.1
	var hi := smoothstep(0.05, 0.5, near(a, 110.0)) * smoothstep(-0.25, 0.05, sin(t * 0.9))     # he does stop for breath
	var hand := Vector2(-10.2 + 0.5 * sin(t * 1.2), 17.5 + 0.5 * sin(t * 0.9)).lerp(Vector2(-9.4 + 2.3 * sin(t * 5.0), 24.0 + 0.6 * cos(t * 10.0)), hi)
	reach_for(a.node, 0, Vector2(-4.9, 15.4), hand, 1.0, 5.0, 5.9, -3.2)
	a.node.rotation.z = 0.012 * sin(t * 1.4) + 0.012 * hi * sin(t * 5.0)


## Dinner for forty, going round. You get back what you sent away, only later.
const DISHES := ["a", "c", "b", "d", "a", "b"]


func make_susan(a: Landmarks.Actor) -> Node3D:
	var n := box("no_susan", true)
	if n == null:
		return null
	n.position = Vector3(a.x, -0.05, -32.9)
	hang(n, "no_susantop", "Table", Vector3(0, 11.0, 0), true)
	hang(n, "no_parasol", "Parasol", Vector3(0, 22.4, 0), true)
	for i in 8:
		hang(n, "no_susanlamp", "Lamp%d" % i, Vector3(0, 22.2, 0), true)
	for i in DISHES.size():
		hang(n, "no_dish_" + DISHES[i], "Dish%d" % i, Vector3(0, 11.0, 0), true)
	return n


func play_susan(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now + a.x * 0.1
	var n := a.node
	var w := fposmod(t * 0.22, TAU)
	var back := fposmod(-t * 0.10, TAU)
	(n.get_node("Table") as Node3D).rotation.y = w
	var par := n.get_node("Parasol") as Node3D
	par.rotation.y = back
	par.position.y = 22.4 + 0.10 * sin(t * 1.1)
	for i in 8:
		var l := n.get_node("Lamp%d" % i) as Node3D
		var u := back + i * TAU / 8.0
		l.position = Vector3(sin(u) * 11.4, 22.1 + 0.10 * sin(t * 1.1), cos(u) * 11.4)
		l.rotation.z = 0.05 * sin(t * 1.3 + i * 1.7) + 0.04 * cos(u)
	for i in DISHES.size():
		var d := n.get_node("Dish%d" % i) as Node3D
		var u := w + i * TAU / DISHES.size()
		d.position = Vector3(sin(u) * 7.4, 11.02, cos(u) * 7.4)
		d.rotation.y = 0.22 * sin(u)
		match DISHES[i]:
			"a": d.rotation.z = 0.02 * sin(t * 3.1 + i)
			"b":                                          # pudding, by nature
				var k := 0.045 * sin(t * 8.6 + i)
				d.scale = Vector3(1.0 - k * 0.5, 1.0 + k, 1.0 - k * 0.5)
			"c", "d":
				if cos(u) > -0.3:
					steam(n.position + d.position + Vector3(0, 2.6, 0.6), dt, 0.7, 0.75, 0.45)


## Fifty metres of chopsticks and light bulbs between two bedtimes.
func make_bridge(a: Landmarks.Actor) -> Node3D:
	if not kit.has("no_bridge"):
		return null
	var n := Node3D.new()
	hang(n, "no_bridge", "Left", Vector3.ZERO, true)
	hang(n, "no_bridge", "Right", Vector3(50.0, 0, 0), true).scale.x = -1.0
	for i in 2:
		hang(n, "no_walker", "Man%d" % i)
	n.position = Vector3(a.x - 25.0, float(a.data.get("y", 26.0)), -20.4)
	return n


func play_bridge(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var on := smoothstep(0.0, 1.0, (stage.front - a.x - 25.0) / 20.0)
	for i in 2:
		var m := a.node.get_node("Man%d" % i) as Node3D
		var x := fposmod(t * (1.5 + 0.35 * i) + i * 27.0 + a.x, 48.0) + 1.0
		m.position = Vector3(x, 0.10 * absf(sin(t * 5.0 + i)), -1.5 - 0.6 * i)
		m.rotation.z = 0.05 * sin(t * 5.0 + i)
		m.scale = Vector3.ONE * maxf(on * smoothstep(1.0, 2.0, x) * smoothstep(49.0, 48.0, x), 0.001)


## Dumplings for four hundred, four at a time.
func make_wok(a: Landmarks.Actor) -> Node3D:
	var n := box("no_wokstove", true)
	if n == null:
		return null
	n.position = Vector3(a.x, -0.05, -19.4)
	hang(n, "no_wok", "Wok", Vector3(-1.5, 11.0, -6.0), true)
	for i in 4:
		hang(n, "no_dumpling", "Dump%d" % i, Vector3.ZERO, true)
	return n


func play_wok(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now + a.x
	var n := a.node
	var c := fposmod(t / 2.6, 1.0)
	var flick := smoothstep(0.0, 0.08, c) * smoothstep(0.30, 0.12, c)
	var w := n.get_node("Wok") as Node3D
	w.rotation.z = 0.06 + 0.22 * flick - 0.05 * smoothstep(0.80, 0.90, c) * smoothstep(1.0, 0.9, c)
	w.position.y = 11.0 + 0.7 * flick
	steam(n.position + Vector3(0.0, 12.4, -5.0), dt, 4.0, 1.5, 0.26)
	for i in 4:
		var d := n.get_node("Dump%d" % i) as Node3D
		var f := clampf((c - 0.08 - i * 0.025) / (0.70 + 0.05 * (i % 2)), 0.0, 1.0)
		var x0 := -2.6 + i * 1.9
		var high := 9.0 + 2.4 * (i % 3)
		d.position = Vector3(x0 + 0.9 * sin(f * PI) * (1.0 if i > 1 else -1.0), 9.6 + 4.0 * f * (1.0 - f) * high, -5.2 - 0.7 * (i % 2))
		d.rotation = Vector3(0.0, 0.4 * i, f * TAU * (1.0 if i % 2 else -1.0) + i)
