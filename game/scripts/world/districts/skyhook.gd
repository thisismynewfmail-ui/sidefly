extends District
## World 6. The top of the city, above the clouds, where they winch the Moon up every evening: black sky, ice, gold, ultraviolet.
## Everything up here hangs on hooks. Nobody has asked what the hooks hang from.

const GLOBES: Array[String] = ["sz_planet", "sz_planet_b", "sz_planet_c"]
const WARM := Color("ffc45a")
const ICE := Color("cfefff")
const UV := Color("a566ff")
const ROSE := Color("ff4f78")

const LINK := 24.0                       ## one piece of chain
const HIP := 27.0                        ## the lamplighter's
const NECK := Vector3(0, 19.3, 0.4)
const SHOULDER := Vector2(8.2, 14.8)
const COUNT: Array[float] = [7.0, 12.6, 18.2, 23.8, 29.4]       ## the lamps on the launch tower, five at the bottom
const SHELF := 34.5                      ## where the rocket stands on it
const TEETH := TAU / 40.0
const GLOW := 0.6                        ## how much of the sky the Moon lights up. Above the clouds there is no haze for it to hang in


static func look() -> Dictionary:
	var base := {"sk_airlock": 3, "sk_sardine": 3, "sk_reel": 3, "sk_flats": 1, "sk_chips": 1}
	var mid := {"sk_chips": 3, "sk_pies": 2, "sk_radar": 2, "sk_bulb": 2, "sk_hangar": 2, "sk_ladders": 3, "sk_solar": 2, "sk_scope": 2, "sk_ice": 2, "sk_flats": 3}
	var crown := {"sk_crown_dish": 3, "sk_crown_rocket": 3, "sk_crown_mast": 2, "sk_crown_mobile": 2, "sk_crown_colander": 2, "sk_sign": 1}
	return {
		"set": "skyhook",
		"pops": ["sk_lamp", "sk_coinscope", "sk_startree", "sk_stall", "sk_warn", "sk_matches"],
		"movers": ["sk_van", "sk_buggy", "sk_sat", "sk_cloud_a", "sk_cloud_b", "sk_cloud_c", "sk_strings_a", "sk_strings_b"],
		"lanes": [
			{"kind": "deck", "z": 0.0, "names": ["sk_deck_a", "sk_deck_b", "sk_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.6, "gap": [7.0, 24.0], "names": {"sk_lamp": 4, "sk_startree": 3, "sk_coinscope": 2, "sk_warn": 1, "sk_matches": 2, "sk_stall": 1}, "margin": 10.0},
			{"kind": "towers", "z": -24.0, "s": 1.0, "gap": [18.0, 62.0], "floors": [0, 3], "tall": 0.35, "base": base, "mid": mid, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [10.0, 60.0], "floors": [3, 7], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [14.0, 90.0], "floors": [4, 9], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 320.0},
			{"kind": "air", "z": -44.0, "s": 1.7, "names": {"sk_cloud_a": 3, "sk_cloud_b": 2}, "chance": 1.0, "high": [-27.0, -20.0], "step": 34.0},
			{"kind": "air", "z": -60.0, "s": 1.25, "names": {"sk_cloud_a": 2, "sk_cloud_b": 3}, "chance": 0.8, "high": [-13.0, -5.0], "step": 44.0},
			{"kind": "air", "z": -112.0, "s": 2.4, "names": {"sk_cloud_a": 3, "sk_cloud_b": 2}, "chance": 1.0, "high": [-40.0, -22.0], "step": 58.0},
			{"kind": "air", "z": -250.0, "s": 5.0, "names": {"sk_cloud_a": 3, "sk_cloud_b": 1}, "chance": 1.0, "high": [-100.0, -58.0], "step": 130.0},
			{"kind": "air", "z": -46.0, "s": 1.15, "names": {"sk_strings_a": 1, "sk_strings_b": 1}, "chance": 0.7, "high": [26.0, 44.0], "step": 52.0},
			{"kind": "air", "z": -140.0, "s": 2.2, "names": {"sk_strings_a": 1, "sk_strings_b": 1}, "chance": 0.8, "high": [44.0, 80.0], "step": 90.0},
		],
		"marks": [
			{"kind": "cable", "x": 330.0, "z": -20.0},
			{"kind": "puppet", "x": 760.0, "z": -15.0},
			{"kind": "airship", "x": 1260.0, "y": 50.0, "z": -38.0},
			{"kind": "keeper", "x": 1900.0},
			{"kind": "ears", "x": 2520.0, "n": 3},
			{"kind": "factory", "x": 3340.0},
			{"kind": "puppet", "x": 4180.0, "z": -15.0},
			{"kind": "cable", "x": 5010.0, "z": -20.0},
			{"kind": "airship", "x": 5700.0, "y": 44.0, "z": -38.0},
			{"kind": "keeper", "x": 6330.0},
			{"kind": "ears", "x": 7420.0, "n": 3},
			{"kind": "factory", "x": 8640.0},
			{"kind": "cable", "x": 9320.0, "z": -20.0},
			{"kind": "puppet", "x": 10760.0, "z": -15.0},
			{"kind": "keeper", "x": 11380.0},
			{"kind": "airship", "x": 12830.0, "y": 52.0, "z": -38.0},
			{"kind": "ears", "x": 13560.0, "n": 4},
			{"kind": "factory", "x": 14330.0},
			{"kind": "puppet", "x": 15700.0, "z": -15.0},
			{"kind": "farewell", "x": 17000.0, "reach": 2700.0},
		] + _keep_off(),
		"traffic": [
			{"prop": "sk_van", "z": -8.6, "n": 3, "speed": [7.0, 12.0], "road": true},
			{"prop": "sk_buggy", "z": -9.4, "n": 3, "speed": [13.0, 16.0], "road": true},
			{"prop": "sk_sat", "z": -14.0, "y": 14.0, "spread": 30.0, "n": 1, "speed": [2.0, 6.0], "bob": 0.8},
			{"prop": "sk_sat", "z": -52.0, "y": 26.0, "spread": 40.0, "n": 3, "speed": [1.5, 5.0], "bob": 0.8},
			{"prop": "sk_cloud_c", "z": -34.0, "y": -9.0, "spread": 8.0, "n": 5, "speed": [0.8, 2.2], "bob": 0.4},
		],
		"zones": [
			{"at": 0.0, "top": Color("#0b0a42"), "mid": Color("#2c186e"), "low": Color("#ffb04c"), "cloud": Color(0.52, 0.34, 0.66, 0.6), "stars": 0.8,
				"key": Color("#e8f0ff"), "key_m": 1.55, "amb": Color("#7a68e0"), "amb_m": 0.42, "street": Color("#ffb24a"), "street_m": 0.42,
				"fog": Color("#4a3a9c"), "fog_a": 0.96, "fog2": Color("#b87a58"), "fog_h": 30.0, "fog_start": 14.0, "fog_range": 170.0, "neon": 1.0},
			{"at": 0.5, "top": Color("#060640"), "mid": Color("#1c0f5c"), "low": Color("#f29a3e"), "cloud": Color(0.34, 0.24, 0.66, 0.6), "stars": 0.95,
				"key": Color("#e4ecff"), "key_m": 1.55, "amb": Color("#6a50e0"), "amb_m": 0.42, "street": Color("#c46aff"), "street_m": 0.42,
				"fog": Color("#3a2c92"), "fog_a": 0.96, "fog2": Color("#8a66d0"), "fog_h": 30.0, "fog_start": 14.0, "fog_range": 170.0, "neon": 1.1},
			{"at": 1.0, "top": Color("#02032c"), "mid": Color("#0c0a3e"), "low": Color("#7048f0"), "cloud": Color(0.20, 0.18, 0.52, 0.6), "stars": 1.05,
				"key": Color("#f0f4ff"), "key_m": 1.70, "amb": Color("#4c56c8"), "amb_m": 0.42, "street": Color("#ffc46a"), "street_m": 0.36,
				"fog": Color("#232066"), "fog_a": 0.96, "fog2": Color("#6450b8"), "fog_h": 30.0, "fog_start": 14.0, "fog_range": 170.0, "neon": 1.15},
		],
	}


## Nothing stands at these marks. They tell the Snapper how wide the cable cars and the listening dishes are,
## and where the planets and the wind machines hang, so that it does not hang itself in front of them.
static func _keep_off() -> Array:
	return [390.0, 440.0, 2560.0, 2600.0, 2815.0, 4530.0, 5070.0, 5120.0, 7460.0, 7500.0, 8035.0, 9380.0, 9430.0, 11921.0, 12194.0, 13600.0, 13650.0, 15203.0].map(
		func(x: float) -> Dictionary: return {"kind": "keep_off", "x": x})


func setup(l: Landmarks) -> void:
	super(l)
	stage.sky.set_shader_parameter("lamp", 0.3)
	stage.sky.set_shader_parameter("moon_glow", GLOW)
	_convoy()


## One lane, one speed, and the kinds take turns: no two of the same in a row, and nobody drives through anybody.
func _convoy() -> void:
	var rows := stage.city.traffic.filter(func(t: Dictionary) -> bool: return t.road)
	var all := 0
	for t: Dictionary in rows:
		all += t.cars.size()
	for r in rows.size():
		for i in rows[r].cars.size():
			var c: Dictionary = rows[r].cars[i]
			c.x = (i * rows.size() + r + 0.45 * float(c.x)) / all
			c.v = 11.0


func clear() -> Dictionary:
	return {"gate": [-64.0, 500.0], "rocket": [-16.0, 14.0], "rose": [-26.0, 26.0], "stars": [-58.0, 2.0],
		"cable": [-14.0, 124.0], "puppet": [-18.0, 18.0], "keeper": [-30.0, 40.0], "ears": [-10.0, 88.0], "factory": [-24.0, 44.0]}


# --- small tools ------------------------------------------------------------------------------------------------------------

## Something ten metres long, stretched from here to there: thread, wire, a beam of light.
static func span(n: Node3D, a: Vector3, b: Vector3, thick := 1.0) -> void:
	var d := b - a
	var up := Vector3.BACK.cross(d)                                   # the side that has faces looks at the audience
	up = up.normalized() if up.length() > 0.001 else Vector3.UP
	n.transform = Transform3D(Basis(d * 0.1, up * thick, d.normalized().cross(up) * thick), a)


func wire(parent: Node3D, called: String, thick := 0.4) -> Node3D:
	var n := hang(parent, "sv_cable", called)
	if n:
		n.set_meta("thick", thick)
	return n


## A chain from `at` up to wherever chains up here come from. Unwinds by itself: run(chain, metres).
func chain(parent: Node3D, at: Vector3, pieces := 5, s := 1.0, called := "Chain") -> Node3D:
	var c := Node3D.new()
	c.name = called
	c.position = at
	for i in pieces:
		var l := box("sz_chain")
		if l:
			l.position.y = i * LINK * s
			l.scale = Vector3.ONE * s
			c.add_child(l)
	parent.add_child(c)
	return c


## A chain between two points, made to fit.
func moor(parent: Node3D, a: Vector3, b: Vector3, pieces: int, called: String) -> Node3D:
	var d := b - a
	var c := chain(parent, a, pieces, d.length() / (LINK * pieces), called)
	c.rotation.z = atan2(-d.x, d.y)
	return c


static func eased(x: float) -> float:
	var f := x - floorf(x)
	return floorf(x) + smoothstep(0.0, 0.45, f)


## True once every `p` seconds.
static func tick(p: float, dt: float, off := 0.0) -> bool:
	return fmod(Stage.now + off, p) < dt


# --- wind: planets on chains, and a biscuit tin that blows --------------------------------------------------------------------

func make_air(a: Landmarks.Actor) -> Node3D:
	var z: LevelGen.Zone = a.data.zone
	var n := AirColumn.new()
	n.setup(z, gen, self)
	if n.planet:
		_dress(n.planet as Planet, z)
	return n


func play_air(a: Landmarks.Actor, dt: float) -> void:
	(a.node as AirColumn).move(lm.session.clock if lm.session else Stage.now, dt)


## Every well gets a planet of its own, an orbit, and a chain to hang from.
func _dress(p: Planet, z: LevelGen.Zone) -> void:
	var i := 0
	for q in gen.zones:
		if q.kind == &"well" and q.x < z.x:
			i += 1
	var s := z.h / 9.0
	var ball := box(GLOBES[i % GLOBES.size()])
	if ball == null:
		return
	ball.scale = Vector3.ONE * s
	p.ball.queue_free()
	p.ball = ball
	p.add_child(ball)
	var ring := hang(p, "sz_ring", "Orbit")
	if ring:
		ring.scale = Vector3.ONE * s * (1.0 if i % 2 == 0 else 0.98)
		if i % 2:
			ring.rotation.z = 0.34
	chain(p, Vector3(0, 2.0, -5.2) * s, 6, s)


func air_source(kind: StringName, half: float) -> Node3D:
	if kind != &"jet" or not kit.has("sa_fan"):
		return null
	var root := Node3D.new()
	var fan := hang(root, "sa_fan", "Fan", Vector3(-1.0, 0, -6.0))
	fan.scale = Vector3.ONE * half / 8.0
	var yaw := deg_to_rad(34.0)                                      # as in art/skyhook_x.py
	var ax := Vector3(cos(yaw), 0, sin(yaw))
	var hub := Node3D.new()
	hub.name = "Hub"
	hub.position = -ax * 1.7
	hub.rotation.y = PI * 0.5 - yaw
	fan.add_child(hub)
	hang(hub, "sa_blades", "Blades")
	for i in 6:
		var a := TAU * (i + 0.35) / 6.0
		var r := hang(fan, "sa_ribbon", "Ribbon%d" % i, Vector3(-sin(yaw) * cos(a) * 6.4, sin(a) * 6.4, cos(yaw) * cos(a) * 6.4) + ax * 0.6)
		if r:
			r.scale = Vector3.ONE * (0.8 + 0.12 * (i % 3))
	chain(fan, Vector3(-2.74, 16.2, 1.85), 6)
	return root


func play_air_source(kind: StringName, node: Node3D, on: float, dt: float) -> void:
	if kind != &"jet":
		return
	var fan := node.get_node("Fan") as Node3D
	(fan.get_node("Hub/Blades") as Node3D).rotation.z -= dt * 13.0 * on
	fan.rotation.z = 0.015 * sin(Stage.now * 1.3)
	for i in 6:
		var r := fan.get_node_or_null("Ribbon%d" % i) as Node3D
		if r:
			r.rotation = Vector3(0.5 * sin(Stage.now * 7.0 + i), -0.25 + 0.10 * sin(Stage.now * 11.0 + i * 2.0), 0.10 * sin(Stage.now * 9.0 + i * 1.7) - (1.0 - on) * 1.2)


# --- a very small planet, a flower, somebody to water it ------------------------------------------------------------------------

const GLASS := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
#include "res://shaders/scrap.gdshaderinc"
varying vec3 v_w;
varying vec3 v_n;
void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}
void fragment() {
	vec3 v = normalize(vec3(g_cam.xy, g_cam.w) - v_w);
	vec3 n = normalize(v_n);
	n = dot(n, v) < 0.0 ? -n : n;
	float rim = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.0);
	vec3 c = surroundings(reflect(-v, n)) * 1.2 + vec3(0.55, 0.78, 0.95) * rim * 0.55;
	float streak = smoothstep(0.045, 0.0, abs(n.x + 0.62)) + 0.6 * smoothstep(0.02, 0.0, abs(n.x + 0.50));
	ALBEDO = finish(c + streak * vec3(0.9, 0.95, 1.0) * 0.8);
	ALPHA = clamp(0.05 + 0.60 * rim + 0.38 * streak, 0.0, 0.9);
}
"""
static var _glass: Shader
static var _jar: ShaderMaterial


## The one shader that is only ours. It is drawn once behind the shut box, so that no browser has to translate it in the
## middle of a throw.
func shaders() -> Array:
	if _glass == null:
		_glass = Shader.new()
		_glass.code = GLASS
	return [_glass]


## A new throw begins with a new level: what the last letter did here is forgotten.
func fresh(a: Landmarks.Actor) -> bool:
	var id := lm.gen.get_instance_id()
	var same: bool = int(a.data.get("gen", id)) == id
	a.data["gen"] = id
	if not same:
		for k: String in ["t0", "got", "gone"]:
			a.data.erase(k)
	return not same


func make_rose(a: Landmarks.Actor) -> Node3D:
	if not kit.has("sz_rose"):
		return null
	var n := Node3D.new()
	n.position = Vector3(a.x, a.data.y, -4.6)
	var ball := hang(n, "sz_rose", "Ball")
	chain(ball, Vector3(0, 13.1, 0), 5, 0.7)
	var flower := Node3D.new()
	flower.name = "Flower"
	flower.position = Vector3(1.48, 5.93, 0.64)
	flower.rotation.z = deg_to_rad(-14.0)
	ball.add_child(flower)
	for i in 13:
		var stalk := Node3D.new()
		stalk.name = "P%d" % i
		stalk.rotation.y = TAU * (i / 8.0 if i < 8 else (i + 0.5) / 5.0)
		flower.add_child(stalk)
		var q := hang(stalk, "sz_petal", "Petal")
		if q and i >= 8:
			q.scale = Vector3(0.62, 0.72, 0.8)
	var heart := hang(flower, "sz_lamp", "Heart", Vector3(0, 0.35, 0.1))
	if heart:
		heart.scale = Vector3.ONE * 0.4
	var jar := hang(ball, "sz_jar", "Jar")
	if jar:
		if _jar == null:
			_jar = ShaderMaterial.new()
			_jar.shader = shaders()[0]
			_jar.render_priority = 24
		(jar.get_child(0) as MeshInstance3D).material_override = _jar
	wire(ball, "Thread")
	hang(ball, "sz_gardener", "Gardener")
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"rose":
			act.data["t0"] = Stage.now
			var at := Vector3(act.x + 1.5, act.data.y + 6.2, -3.6)
			Game.find_charm("rose")
			fx.burst(at, ROSE, 20, 12.0)
			for i in 14:
				fx.put(Fx.SCRAP, at + fx.dir() * 0.5, fx.dir(1.2, PI * 0.5) * fx.r(3.0, 8.0), fx.r(0.2, 0.42), fx.r(1.8, 3.4), ROSE, 0.25, 3.0, 1.8, fx.r(-3, 3), 0.0, fx.r(0.4, 1.0)))
	return n


func play_rose(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	fresh(a)
	var ball := a.node.get_node("Ball") as Node3D
	ball.rotation.z = 0.035 * sin(t * 0.7)
	var u := 0.0                                                      # how far it has opened
	var since := 0.0
	if a.data.has("t0"):
		since = t - float(a.data.t0)
		u = 1.0 - exp(-3.6 * since) * cos(8.0 * since)
	elif lm.now(a).get("done", false):
		since = 9.0
		u = 1.0
	var breath := 0.05 * sin(t * 1.4)
	var flower := ball.get_node("Flower") as Node3D
	for i in 13:
		var q := flower.get_node_or_null("P%d/Petal" % i) as Node3D
		if q:
			var shut := 0.05 if i < 8 else -0.02
			var wide := 1.18 if i < 8 else 0.62
			q.rotation.x = lerpf(shut, wide, u) + breath * (0.4 + u) + 0.03 * sin(t * 2.0 + i * 1.7)
	var heart := flower.get_node_or_null("Heart") as Node3D
	if heart:
		heart.visible = u > 0.25
	# watering: forward, drip, back, look at it. Every nine seconds, and at once when it opens
	var c := fmod(t, 9.0)
	var pour := smoothstep(1.2, 2.0, c) - smoothstep(4.6, 5.4, c)
	var hop := absf(sin(since * 7.5)) * 0.8 * exp(-since * 0.7) if since > 0.0 and since < 6.0 else 0.0
	if since > 0.0 and since < 6.0:
		pour = 0.0
	var g := ball.get_node_or_null("Gardener") as Node3D
	var lean := deg_to_rad(24.0)
	var foot := Vector3(-sin(lean) * 3.36, cos(lean) * 3.36, 1.1)
	if g:
		g.position = foot + Vector3(-sin(lean), cos(lean), 0) * hop
		g.rotation.z = lean - 0.34 * pour + 0.05 * sin(t * 2.2) + 0.16 * sin(since * 15.0) * exp(-since * 0.8) * signf(since)
		if pour > 0.75 and tick(0.07, dt):
			var spout := a.node.position + ball.basis * (g.position + g.basis * Vector3(1.92, 2.0, 0))
			fx.put(Fx.SPARK, spout, Vector3(2.2, -0.6, 0) + fx.dir() * 0.4, fx.r(0.16, 0.26), 0.62, Color("8fd8ff"), 0.7, 6.0, 0.2)
	# the jar goes up on its thread for watering, and for good once there is something to see
	var jar := ball.get_node_or_null("Jar") as Node3D
	var up := maxf(smoothstep(0.2, 1.2, c) - smoothstep(5.6, 6.8, c), smoothstep(0.0, 0.7, since))
	if jar:
		var ax := Vector3(sin(deg_to_rad(14.0)), cos(deg_to_rad(14.0)), 0)
		jar.position = ax * 4.05 + Vector3(0, 0, 0.35) + Vector3(0.5, 3.6, 0) * up
		jar.rotation.z = deg_to_rad(-14.0) * (1.0 - up) + 0.10 * sin(t * 1.5) * up
		var top := jar.position + jar.basis * Vector3(0, 4.5, 0)
		var th := ball.get_node_or_null("Thread") as Node3D
		if th:
			span(th, top, Vector3(0.3, 12.3, 0), 0.25)
	if u > 0.5 and tick(0.22, dt):
		fx.put(Fx.STAR, a.node.position + Vector3(1.5, 6.4, 1.2) + fx.dir() * fx.r(0.4, 2.0), Vector3(0, 0.7, 0), fx.r(0.10, 0.24), 1.1, Color("ffb0c4"), 1.0, 0.0, 1.0, 2.0)


# --- a bottle rocket ------------------------------------------------------------------------------------------------------------

func make_rocket(a: Landmarks.Actor) -> Node3D:
	if not kit.has("sz_pad"):
		return null
	var n := box("sz_pad", true)
	n.position = Vector3(a.x - 3.3, ground(a.x) - 0.05, -13.8)
	for i in COUNT.size():
		var l := hang(n, "sz_lamp", "Lamp%d" % i, Vector3(-2.05, COUNT[i], 1.85))
		l.scale = Vector3.ONE * 1.25
		l.visible = false
	var r := hang(n, "sz_rocket", "Rocket", Vector3(3.3, SHELF, 0.2), true)
	var f := hang(r, "sz_flame", "Flame", Vector3(0, 0.6, -0.2))
	f.rotation.z = PI
	f.visible = false
	chain(n, Vector3(3.3, 200, 0.2), 2, 0.6, "Hoist")
	return n


func play_rocket(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var d := a.x - stage.plane_at.x
	var r := n.get_node("Rocket") as Node3D
	var f := r.get_node("Flame") as Node3D
	var hoist := n.get_node("Hoist") as Node3D
	var rest := Vector3(3.3, SHELF, 0.2)
	var lit := clampi(ceili((330.0 - d) / 54.0), 0, 5) if d < 330.0 and d > -40.0 else 0
	var step: float = t - float(a.data.get("t0", -100.0))
	if step > 13.0 and d < 60.0 and d > -30.0 and (absf(stage.plane_at.y - a.data.y) < 90.0) and not a.data.get("gone", false):
		a.data["t0"] = t
		a.data["gone"] = true
		step = 0.0
		stage.shake(0.8)
		var at := n.position + rest
		fx.puff(at + Vector3(0, -0.6, 1.0), 16, 13.0, Color("cfc8e6"), 2.0)
		fx.burst(at, WARM, 16, 14.0)
		if lm.session:
			Audio.sfx("comet", 0.7, 0.8)
	if d > 340.0 or d < -160.0:
		a.data["gone"] = false
	if step < 4.0:
		var go := maxf(step - 0.25, 0.0)
		var h := 13.0 * go * go + 3.0 * go
		r.visible = true
		r.position = rest + Vector3(0.35 * sin(t * 17.0) * minf(go, 1.0) + go * go * 0.7, h, 0)
		r.rotation.z = -0.045 * go + 0.02 * sin(t * 13.0)
		f.visible = true
		f.scale = Vector3(1.5 + 0.3 * sin(t * 61.0), 2.1 + 0.7 * sin(t * 47.0) + minf(go, 1.5), 1.5)
		if tick(0.03, dt):
			var at := n.position + r.position
			fx.put(Fx.PUFF, at + fx.dir() * 0.5, Vector3(fx.r(-3, 3), -8.0, fx.r(-1, 2)), fx.r(1.2, 2.4), fx.r(0.8, 1.6), Color("b9b0dc"), 0.0, -0.6, 2.2)
			fx.put(Fx.SPARK, at, Vector3(fx.r(-4, 4), fx.r(-16, -8), 0), fx.r(0.2, 0.5), fx.r(0.4, 0.9), WARM, 1.0, 4.0, 1.0)
		hoist.position.y = 200.0
		lit = 5
	else:
		# a new one comes down on the hoist, swaying
		f.visible = false
		var k := clampf((step - 5.0) / 6.0, 0.0, 1.0)
		k = 1.0 - (1.0 - k) * (1.0 - k)
		r.visible = k > 0.0
		var sway := 0.07 * sin(t * 1.7) * (1.0 - k)
		r.position = rest + Vector3(sway * 14.0, 42.0 * (1.0 - k), 0)
		r.rotation.z = sway
		hoist.position = Vector3(r.position.x, r.position.y + 12.2 + maxf(step - 11.6, 0.0) * 9.0, 0.2)
		hoist.visible = step < 24.0
		if k >= 1.0 and lit == 5:                                   # it can hardly wait
			r.position.x += 0.05 * sin(t * 50.0)
			if tick(0.05, dt):
				fx.put(Fx.PUFF, n.position + r.position + Vector3(fx.r(-1, 1), 0.2, 0.6), Vector3(fx.r(-5, 5), -2.0, 1.0), fx.r(0.5, 1.0), 0.8, Color("cfc8e6"), 0.0, -0.8, 2.5)
	for i in COUNT.size():
		var l := n.get_node("Lamp%d" % i) as Node3D
		l.visible = i < lit
		l.scale = Vector3.ONE * (1.25 + 0.12 * sin(t * 9.0 + i))


# --- seven stars and somebody who has a chart of them ---------------------------------------------------------------------------

func make_stars(a: Landmarks.Actor) -> Node3D:
	if not kit.has("sz_dome"):
		return null
	var n := Node3D.new()
	n.position = Vector3(a.x, 0, 0)
	hang(n, "sz_dome", "Dome", Vector3(-32.0, ground(a.x - 30.0) - 0.05, -20.6), true)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"star":
			var got: Array = act.data.get_or_add("got", [])
			got.append(Vector3(float(e.x) - act.x, e.y, -1.4))
			_join(act, got.size() - 1)
		elif e.kind == &"stars":
			act.data["t0"] = Stage.now
			Game.award("stars")
			Game.find_charm("pebble")
			stage.shake(0.6)
			for p: Vector3 in act.data.get("got", []):
				fx.burst(p + Vector3(act.x, 0, 0.4), ICE, 14, 12.0))
	for i in (a.data.get("got", []) as Array).size():
		a.node = n
		_join(a, i)
	return n


## A lit star where the letter took one, and a thread of light to the one before.
func _join(a: Landmarks.Actor, i: int) -> void:
	var got: Array = a.data.got
	var s := hang(a.node, "sf_star", "Star%d" % i, got[i])
	if s:
		s.scale = Vector3.ONE * 1.2
	var l := hang(a.node, "sz_lamp", "Shine%d" % i, (got[i] as Vector3) + Vector3(0, 0, -0.6))
	if l:
		l.scale = Vector3.ONE * 1.6
	if i > 0:
		var th := hang(a.node, "sz_thread", "Thread%d" % i)
		if th:
			th.set_meta("t0", Stage.now)


func play_stars(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	if fresh(a):
		for q in a.node.get_children():
			if q.name != &"Dome":
				q.queue_free()
				a.node.remove_child(q)
	var got: Array = a.data.get("got", [])
	var won: float = t - float(a.data.get("t0", 1e9))
	for i in got.size():
		var s := a.node.get_node_or_null("Star%d" % i) as Node3D
		if s:
			s.rotation = Vector3(0, 0.5 * sin(t * 1.3 + i), 0.10 * sin(t * 0.9 + i * 2.0))
			s.scale = Vector3.ONE * (1.2 + (0.35 * absf(sin(t * 4.0 + i * 0.6)) if won > 0.0 else 0.0))
		var th := a.node.get_node_or_null("Thread%d" % i) as Node3D
		if th and i > 0:
			var k := smoothstep(0.0, 0.35, t - float(th.get_meta("t0")))
			var p: Vector3 = got[i - 1]
			span(th, p, p.lerp(got[i], maxf(k, 0.02)), 1.0 + (0.6 * absf(sin(t * 4.0)) if won > 0.0 else 0.0))
	if won > 0.0 and won < 12.0 and tick(0.12, dt):
		var p: Vector3 = got[randi() % got.size()]
		fx.put(Fx.STAR, p + Vector3(a.x, 0, 0.6) + fx.dir() * fx.r(0.5, 3.0), Vector3(0, -1.5, 0), fx.r(0.15, 0.4), 1.6, ICE, 1.0, 0.6, 0.8, fx.r(-3, 3))


# --- the lamplighter ------------------------------------------------------------------------------------------------------------

## Sixty metres of step-ladder and kitchen foil. Stands on the clouds; nobody has told him.
func lamplighter(at: Vector3, tool: String) -> Node3D:
	if not kit.has("sl_body"):
		return null
	var n := Node3D.new()
	n.position = at
	hang(n, "sl_legs", "Legs", Vector3.ZERO, true)
	var b := hang(n, "sl_body", "Body", Vector3(0, HIP, 0), true)
	hang(b, "sl_head", "Head", NECK, true)
	for i in 2:
		hang(b, "sl_arm", "Arm%d" % i, Vector3.ZERO, true)
		hang(b, "sl_fore", "Fore%d" % i, Vector3.ZERO, true)
	(b.get_node("Fore1") as Node3D).scale.y = -1.0                   # the other mitten
	var held := hang(b, tool, "Tool", Vector3.ZERO, true)
	if tool == "sl_match":
		var f := hang(held, "sz_flame", "Flame", Vector3(0, 20.4, 0.1))
		if f:
			f.scale = Vector3.ONE * 1.5
	return n


## Head, bow and left arm. to: the letter, seen from his feet. Returns how deep he bows.
func _greet(n: Node3D, to: Vector2, bow: float, rest := Vector2(-24.0, -4.0), high := Vector2(-22.0, 36.0)) -> void:
	var t := Stage.now
	var b := n.get_node("Body") as Node3D
	b.rotation = Vector3(0.42 * bow, 0, 0.02 * sin(t * 0.8) - 0.05 * bow * signf(to.x))
	b.position.y = HIP + 0.25 * sin(t * 1.1)
	var dx := clampf(to.x / 60.0, -1.0, 1.0)
	var dy := clampf((to.y - 52.0) / 60.0, -1.0, 1.0)
	var head := b.get_node("Head") as Node3D
	head.rotation = Vector3(-dy * 0.10 - 0.18 * bow, dx * 0.40, -dx * 0.10 + 0.04 * sin(t * 1.3))
	# the left hand takes off an invisible hat, then waves
	var idle := rest + Vector2(1.5 * sin(t * 0.9), 1.2 * sin(t * 0.7))
	var wave := high + Vector2(3.5 * sin(t * 4.4), 1.5 * cos(t * 4.4))
	var k := smoothstep(0.0, 0.8, bow)
	reach_for(b, 1, Vector2(-SHOULDER.x, SHOULDER.y), idle.lerp(wave, k), lerpf(-1.0, 1.0, k), 16.0, 16.0, 2.4)


func make_keeper(a: Landmarks.Actor) -> Node3D:
	var n := lamplighter(Vector3(a.x, -15.0, -41.0), "sl_match")
	if n == null:
		return null
	for i in 3:                                                       # the stars he looks after, on their strings
		var at := star_at(i)
		var s := hang(n, "sf_star", "Star%d" % i, at)
		s.scale = Vector3.ONE * 1.9
		var l := hang(s, "sz_lamp", "Shine", Vector3(0, 0, -0.5))
		l.scale = Vector3.ONE * 1.5
		var w := wire(n, "Wire%d" % i)
		span(w, at + Vector3(0, 2.6, -0.2), at + Vector3(0, 90.0, -0.2), 0.5)
	return n


static func star_at(i: int) -> Vector3:
	return Vector3([23.0, 34.0, 14.0][i], [70.0, 62.0, 80.0][i], 3.4)


func play_keeper(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var b := n.get_node("Body") as Node3D
	var bow := smoothstep(0.35, 0.85, near(a, 80.0))
	_greet(n, stage.plane_at - Vector2(n.position.x, n.position.y), bow)
	# one star after another; the long match does the reaching
	var c := fmod(t * 0.22, 4.0)
	var k := int(c) % 3
	var u := c - floorf(c)
	var from := star_at((k + 2) % 3) if c < 3.0 else star_at(2)
	var to := star_at(k) if c < 3.0 else Vector3(30.0, 48.0, 3.0)
	if c < 1.0:
		from = Vector3(30.0, 48.0, 3.0)
	var tip := from.lerp(to, smoothstep(0.0, 0.55, u))
	tip.y += -6.0 * sin(smoothstep(0.0, 0.55, u) * PI) - 1.6
	var aimed := Vector2(tip.x, tip.y - HIP) .rotated(-b.rotation.z)
	var hand := SHOULDER + (aimed - SHOULDER).limit_length(1.0) * clampf((aimed - SHOULDER).length() - 20.0, 9.0, 30.0)
	var palm := reach_for(b, 0, SHOULDER, hand, -1.0, 16.0, 16.0, 2.4)
	var held := b.get_node("Tool") as Node3D
	held.position = Vector3(palm.x, palm.y, 4.6)
	held.rotation.z = (aimed - palm).angle() - PI * 0.5
	(held.get_node("Flame") as Node3D).scale = Vector3(1.5 + 0.2 * sin(t * 23.0), 1.7 + 0.35 * sin(t * 31.0), 1.5)
	for i in 3:
		var s := n.get_node("Star%d" % i) as Node3D
		var l := s.get_node("Shine") as Node3D
		s.rotation.z = 0.12 * sin(t * 0.8 + i * 2.0)
		var on := fmod(c - (i + 0.55) + 4.0, 4.0) < 3.3
		if on and not l.visible:
			fx.burst(n.position + s.position + Vector3(0, 0, 2.0), WARM, 8, 8.0)
		l.visible = on
	if tick(0.09, dt):
		var f := n.position + b.basis * (held.position + held.basis * Vector3(0, 23.0, 0)) + Vector3(0, HIP, 0)
		fx.put(Fx.SPARK, f + fx.dir() * 0.6, Vector3(fx.r(-1, 1), fx.r(2, 5), 0), fx.r(0.15, 0.35), fx.r(0.5, 1.0), WARM, 1.0, -0.5, 1.0)


# --- to the Moon by cable car ---------------------------------------------------------------------------------------------------

const PYLONS := 3
const APART := 54.0
const WIRE_Y := 42.6


func make_cable(a: Landmarks.Actor) -> Node3D:
	if not kit.has("sv_pylon"):
		return null
	var n := Node3D.new()
	n.position = Vector3(a.x, 0, float(a.data.get("z", -20.0)))
	for i in PYLONS:
		hang(n, "sv_pylon", "Pylon%d" % i, Vector3(i * APART, ground(a.x + i * APART) - 0.05, 0), true)
	var pts := PackedVector2Array()
	for i in PYLONS + 1:                                              # the wire sags from hook to pylon to hook
		var p0 := _post(a, i - 1)
		var p1 := _post(a, i)
		for k in 6:
			var u := k / 6.0
			pts.append(p0.lerp(p1, u) - Vector2(0, 9.0 * u * (1.0 - u)))
	pts.append(_post(a, PYLONS))
	a.data["pts"] = pts
	for i in pts.size() - 1:
		span(wire(n, "Wire%d" % i), Vector3(pts[i].x, pts[i].y, 0.25), Vector3(pts[i + 1].x, pts[i + 1].y, 0.25), 1.3)
	for e: int in [-1, PYLONS]:
		var at := _post(a, e)
		chain(n, Vector3(at.x, at.y, 0.25), 6, 1.0, "End%d" % (e + 1))
	for i in 4:
		hang(n, "sv_cabin", "Cabin%d" % i)
	return n


func _post(a: Landmarks.Actor, i: int) -> Vector2:
	if i < 0:
		return Vector2(-46.0, WIRE_Y + 9.0)
	if i >= PYLONS:
		return Vector2((PYLONS - 1) * APART + 46.0, WIRE_Y + 12.0)
	return Vector2(i * APART, ground(a.x + i * APART) + WIRE_Y)


## Down the chain on the left, along the wire, up the chain on the right. Next stop: guess.
func play_cable(a: Landmarks.Actor, _dt: float) -> void:
	var pts: PackedVector2Array = a.data.pts
	var long := 0.0
	for i in pts.size() - 1:
		long += pts[i].distance_to(pts[i + 1])
	var all := long + 180.0
	for i in 4:
		var c := a.node.get_node("Cabin%d" % i) as Node3D
		var s := fposmod(Stage.now * 5.0 + all * i / 4.0, all)
		var p := pts[0]
		var tilt := 0.0
		if s < 90.0:
			p = pts[0] + Vector2(0, 90.0 - s)
		elif s > 90.0 + long:
			p = pts[pts.size() - 1] + Vector2(0, s - 90.0 - long)
		else:
			var q := s - 90.0
			for k in pts.size() - 1:
				var l := pts[k].distance_to(pts[k + 1])
				if q <= l:
					p = pts[k].lerp(pts[k + 1], q / l)
					tilt = (pts[k + 1] - pts[k]).angle()
					break
				q -= l
		c.position = Vector3(p.x, p.y + 0.25, 0.6)
		c.rotation.z = 0.05 * sin(Stage.now * 1.5 + i * 2.0) + tilt * 0.12


# --- the astronaut -----------------------------------------------------------------------------------------------------------------

func make_puppet(a: Landmarks.Actor) -> Node3D:
	if not kit.has("sp_puppet"):
		return null
	var n := Node3D.new()
	n.position = Vector3(a.x, ground(a.x) + float(a.data.get("y", 22.0)), float(a.data.get("z", -15.0)))
	var b := hang(n, "sp_puppet", "Man")
	for q: Array in [["ArmL", -2.35, 1.35], ["ArmR", 2.35, 1.35], ["LegL", -1.15, -2.3], ["LegR", 1.15, -2.3]]:
		hang(b, "sp_limb", q[0], Vector3(q[1], q[2], -0.35 if q[0].begins_with("Arm") else 0.0))
	var x := hang(n, "sp_cross", "Cross", Vector3(0, 25.0, 0))
	chain(x, Vector3(0, 2.0, 0), 5, 0.7)
	for i in 6:
		wire(n, "String%d" % i)
	return n


## Walks on the Moon, if somebody would only put it under his feet.
func play_puppet(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now + a.x
	var n := a.node
	var b := n.get_node("Man") as Node3D
	var x := n.get_node("Cross") as Node3D
	var hi := smoothstep(0.15, 0.6, near(a, 60.0))
	var walk := sin(t * 1.6)
	var up := absf(cos(t * 1.6))
	b.position = Vector3(9.0 * sin(t * 0.21), 1.6 * up + 2.0 * hi * absf(sin(t * 3.1)), 0)
	b.rotation.z = 0.10 * walk
	b.rotation.y = 0.35 * cos(t * 0.21) + clampf((stage.plane_at.x - a.x) / 60.0, -0.5, 0.5) * hi
	x.position = Vector3(b.position.x * 0.96, 25.0 + 0.4 * up, 0)
	x.rotation.z = -0.20 * walk
	(b.get_node("LegL") as Node3D).rotation.z = 0.55 * walk - 0.10
	(b.get_node("LegR") as Node3D).rotation.z = -0.55 * walk + 0.10
	(b.get_node("ArmL") as Node3D).rotation.z = lerpf(-0.75 - 0.35 * walk, -2.5 + 0.35 * sin(t * 7.0), hi)
	(b.get_node("ArmR") as Node3D).rotation.z = lerpf(0.75 - 0.35 * walk, 1.1, hi)
	var tip := func(limb: String, l: float) -> Vector3:
		var q := b.get_node(limb) as Node3D
		return b.transform * (q.transform * Vector3(0, -l, 0.4))
	var bar := func(at: Vector3) -> Vector3:
		return x.transform * at
	var ends := [[bar.call(Vector3(-5.6, 0, 0.6)), tip.call("ArmL", 4.6)], [bar.call(Vector3(5.6, 0, 0.6)), tip.call("ArmR", 4.6)],
		[bar.call(Vector3(-3.4, 0, 0.6)), tip.call("LegL", 3.6)], [bar.call(Vector3(3.4, 0, 0.6)), tip.call("LegR", 3.6)],
		[bar.call(Vector3(-0.9, 0, 0.6)), b.transform * Vector3(-1.2, 6.9, 0.2)], [bar.call(Vector3(0.9, 0, 0.6)), b.transform * Vector3(1.2, 6.9, 0.2)]]
	for i in 6:
		span(n.get_node("String%d" % i) as Node3D, ends[i][0], ends[i][1], 0.30)


# --- in no hurry at all --------------------------------------------------------------------------------------------------------------

func make_airship(a: Landmarks.Actor) -> Node3D:
	var n := box("sq_airship", false)
	if n == null:
		return null
	for i in 2:
		var hub := Node3D.new()
		hub.name = "Hub%d" % i
		hub.position = Vector3([-7.4, 9.4][i] - 1.7, -9.6, 3.0)
		hub.rotation.y = -PI * 0.5 + 0.5
		n.add_child(hub)
		var p := hang(hub, "sa_blades", "Prop")
		p.scale = Vector3.ONE * 0.36
	wire(n, "Cord")
	var s := hang(n, "sf_star", "Tassel")
	s.scale = Vector3.ONE * 1.1
	return n


func play_airship(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var shy := near(a, 70.0)
	n.position = Vector3(a.x + 26.0 * sin(t * 0.045 + a.x), float(a.data.get("y", 48.0)) + 1.5 * sin(t * 0.5) + 5.0 * smoothstep(0.3, 1.0, shy), float(a.data.get("z", -38.0)))
	n.rotation = Vector3(0, 0.16 * cos(t * 0.045 + a.x), 0.03 * sin(t * 0.37) + 0.05 * shy)
	for i in 2:
		(n.get_node("Hub%d/Prop" % i) as Node3D).rotation.z += dt * (9.0 + 10.0 * shy)
	var end := Vector3(3.0 + 1.2 * sin(t * 1.1), -23.0, 2.6)
	span(n.get_node("Cord") as Node3D, Vector3(3.0, -12.4, 1.6), end, 0.5)
	var s := n.get_node("Tassel") as Node3D
	s.position = end - Vector3(0, 1.5, 0)
	s.rotation = Vector3(0, t * 0.9, 0)


# --- listening ---------------------------------------------------------------------------------------------------------------------

func make_ears(a: Landmarks.Actor) -> Node3D:
	if not kit.has("sr_dish"):
		return null
	var n := Node3D.new()
	n.position = Vector3(a.x, 0, -20.6)
	for i in int(a.data.get("n", 3)):
		var m := hang(n, "sr_mount", "Mount%d" % i, Vector3(i * 25.0, ground(a.x + i * 25.0) - 0.05, -0.6 * (i % 2)), true)
		hang(m, "sr_dish", "Dish", Vector3(0, 14.6, -3.4))
	return n


## All of them turn towards the letter. It has said something.
func play_ears(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var p := stage.plane_at
	for i in int(a.data.get("n", 3)):
		var m := a.node.get_node("Mount%d" % i) as Node3D
		var d := m.get_node("Dish") as Node3D
		var at := a.node.position + m.position + d.position
		var to := Vector3(p.x, p.y, 0) - at
		var far := smoothstep(260.0, 120.0, absf(to.x))
		var yaw := lerpf(0.9 * sin(t * 0.25 + i), clampf(atan2(to.x, to.z), -1.15, 1.15), far)
		var tilt := lerpf(-0.45, clampf(-atan2(to.y, Vector2(to.x, to.z).length()), -1.0, 0.45), far)
		var k := 1.0 - exp(-dt * (2.2 - 0.35 * i)) if a.data.has("on%d" % i) else 1.0
		a.data["on%d" % i] = true
		d.rotation = Vector3(lerp_angle(d.rotation.x, tilt, k), lerp_angle(d.rotation.y, yaw, k), 0)
		if absf(to.x) < 90.0 and tick(1.1, dt, i * 0.33):
			fx.put(Fx.RING, at + d.basis * Vector3(0, 0, 9.0), d.basis * Vector3(0, 0, 5.0), 3.4, 0.8, UV, 0.9)


# --- fresh stars daily -------------------------------------------------------------------------------------------------------------

const LINE_A := Vector3(17.4, 26.2, 0.2)
const LINE_B := Vector3(62.0, 128.0, -4.0)


func make_factory(a: Landmarks.Actor) -> Node3D:
	var n := box("sf_factory", true)
	if n == null:
		return null
	n.position = Vector3(a.x, ground(a.x) - 0.05, -20.6)
	hang(n, "sf_press", "Press", Vector3(0, 7.0, 0.4), true)
	span(wire(n, "Up"), Vector3(17.4, 5.0, 0.2), LINE_A, 0.6)
	span(wire(n, "Line"), LINE_A, LINE_B, 0.6)
	for i in 11:
		hang(n, "sf_star", "Star%d" % i)
	return n


func play_factory(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var c := fmod(t, 2.2)
	var hit := smoothstep(1.55, 1.70, c) - smoothstep(1.85, 2.2, c)      # up, think, down
	var press := n.get_node_or_null("Press") as Node3D
	if press:
		press.position.y = lerpf(7.4, 5.0, hit) + (0.06 * sin(t * 40.0) if c > 1.2 and c < 1.55 else 0.0)
	if c > 1.70 and c - dt <= 1.70:
		var at := n.position + Vector3(0, 4.6, 0.8)
		fx.burst(at, ICE, 8, 9.0)
		fx.scraps(at, Vector3(0, 5, 3), 5, [Color("cfd6e6"), Color("8f7fd0")], 0.2)
	var up := LINE_A.y - 6.0
	var long := up + LINE_A.distance_to(LINE_B)
	for i in 11:
		var s := fposmod(t * 3.6 + long * i / 11.0, long)
		var q := n.get_node("Star%d" % i) as Node3D
		var at := Vector3(17.4, 6.0 + s, 0.5) if s < up else LINE_A.lerp(LINE_B, (s - up) / (long - up))
		q.position = at + Vector3(0, -1.6, 0.3)
		q.rotation = Vector3(0, t * 1.2 + i, 0.1 * sin(t * 1.4 + i))
		q.scale = Vector3.ONE * (smoothstep(0.0, 1.5, s) * 1.05 + 0.001)
	if tick(0.16, dt):                                                 # star dust from the chimneys
		var x := -4.6 if fmod(t, 0.32) < 0.16 else -1.4
		fx.put(Fx.STAR, n.position + Vector3(x, 26.0 if x < -3.0 else 24.0, -5.5), Vector3(fx.r(-0.5, 1.2), fx.r(2.5, 5.0), 0), fx.r(0.25, 0.6), fx.r(1.6, 3.0), WARM if randf() < 0.6 else ICE, 0.9, -0.4, 0.6, fx.r(-2, 2))


# --- the end of the journey -----------------------------------------------------------------------------------------------------------

const EDGE := 17016.0                    ## the street of the city ends here, the landing stage begins
const LAST_TOWER := 16905.0
var _kept := {}


## From here on the road is empty and the sky is free: nothing may stand behind the Moon.
const FAR_CARS := -60.0                                                ## what moves nearer than this stays away from the gate
const PARKED: Array[float] = [6.0, -4.5, -14.0]                        ## except for three, who have come to see the Moon and wait at the end of the street


func make_farewell(a: Landmarks.Actor) -> Node3D:
	_make_room()
	var n := Node3D.new()
	var cars := []
	for t in stage.city.traffic:
		cars.append([t, (t.cars as Array).duplicate(true)])
	a.data["queue"] = []
	if stage.view.x > a.x - 330.0:                                     # a throw that starts here: they have been waiting for a while
		_off_the_road(a, func(_t: Dictionary, _c: Dictionary) -> bool: return true)
		_park(a)
	n.tree_exiting.connect(func() -> void:                             # the next letter starts at the other end: everything back in its place
		if is_instance_valid(stage) and is_instance_valid(stage.skyline):
			stage.skyline.position.y = 0.0
			stage.sky.set_shader_parameter("moon_glow", GLOW)
			for q: Array in cars:
				q[0].cars = q[1])
	return n


func play_farewell(a: Landmarks.Actor, _dt: float) -> void:
	_make_room()
	var x := stage.view.x
	stage.skyline.position.y = -820.0 * smoothstep(a.x - 2600.0, a.x - 300.0, x)       # the city stays behind, down there below the clouds
	stage.sky.set_shader_parameter("moon_glow", lerpf(GLOW, 0.3, smoothstep(a.x - 500.0, a.x - 40.0, x)))    # so near, its light would wash out the night
	if x > a.x - 640.0:                                                # cars that have left the picture do not come back
		_off_the_road(a, func(t: Dictionary, c: Dictionary) -> bool: return not _seen(c.x * _loop(t.z) + c.v * Stage.now, t.z))
		if not PARKED.any(func(s: float) -> bool: return _seen(a.x + s + _loop(-9.0) * 0.5, -9.0)):       # nobody must see them appear
			_park(a)
	for t in stage.city.traffic:
		for c: Dictionary in t.cars:
			if c.has("spot"):
				c.x = fposmod(float(c.spot) / _loop(t.z) + 0.5, 1.0)


## As in city.gd: the traffic runs round and round in a stretch as long as this, with the view in the middle.
func _loop(z: float) -> float:
	return maxf((stage.half_width_at(z) + 20.0) * 2.0, 160.0)


func _seen(at: float, z: float) -> bool:
	return absf(fposmod(at - stage.view.x, _loop(z)) - _loop(z) * 0.5) < stage.half_width_at(z) + 12.0


## Takes cars away. The first ones on the road may park later.
func _off_the_road(a: Landmarks.Actor, which: Callable) -> void:
	for t in stage.city.traffic:
		if t.z < FAR_CARS:
			continue
		for c: Dictionary in (t.cars as Array).duplicate():
			if not c.has("spot") and which.call(t, c):
				t.cars.erase(c)
				if t.road:
					a.data.queue.append([t, c])


func _park(a: Landmarks.Actor) -> void:
	var taken := 0
	for t in stage.city.traffic:
		for c: Dictionary in t.cars:
			taken += int(c.has("spot"))
	while taken < PARKED.size() and not a.data.queue.is_empty():
		var q: Array = a.data.queue.pop_front()
		q[1].spot = a.x + PARKED[taken]
		q[1].v = 1e-6                                                  # not quite 0: city.gd draws what does not move forwards the other way round
		q[0].cars.append(q[1])
		taken += 1


## The city builds itself in chunks. The last ones are cut off at the gate. Only what is in the picture or about to come into it
## is touched: the city forgets chunks that are further away, and would have to be rebuilt every frame if they were put back.
func _make_room() -> void:
	var city := stage.city
	for l in city.lanes:
		var limit := EDGE
		if l.kind == "towers" and l.z < -40.0:
			limit = LAST_TOWER
		elif l.kind == "air" and (l.d.names as Dictionary).has("sk_strings_a"):
			limit = LAST_TOWER - 15.0
		elif l.kind != "deck":
			continue
		if l.from > l.to:
			continue
		var fresh_ := false
		for k in range(maxi(floori((limit - 40.0) / l.step), l.from - 4), l.to + 5):
			var key := [l.id, k]
			if not _kept.has(key):
				var out := []
				var on := true
				for it: Array in city._chunk(l, k):
					var at: Vector3 = (it[1] as Transform3D).origin
					if l.kind != "towers" or is_equal_approx(at.y, l.y):
						on = at.x < limit
					if on:
						out.append(it)
				_kept[key] = out
			if not is_same(l.cache.get(k), _kept[key]):
				l.cache[k] = _kept[key]
				fresh_ = fresh_ or (k >= l.from and k <= l.to)
		if fresh_:                                                     # makes the city look at this lane again
			l.from = 1
			l.to = 0


## Foil stars that are let down on their threads when the letter arrives: place, and size in w.
const WELCOME: Array[Vector4] = [Vector4(9.5, 47.0, -31.0, 2.2), Vector4(-33.5, 50.0, -30.0, 2.4), Vector4(16.5, 40.5, -29.0, 1.4), Vector4(3.0, 54.0, -33.0, 1.6),
	Vector4(-39.0, 39.0, -28.0, 1.5), Vector4(15.5, 58.0, -34.0, 2.7), Vector4(-31.0, 61.0, -33.0, 1.3), Vector4(7.5, 66.0, -30.0, 1.8), Vector4(-44.0, 58.0, -34.0, 2.0)]


func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("sm_tower"):
		return null
	var n := Node3D.new()
	n.position = Vector3(a.x, 0, 0)
	var w := hang(n, "sm_tower", "Winch", Vector3(-14.0, -4.0, -39.0))
	hang(w, "sm_drum", "Drum", Vector3(-4.0, 25.3, -2.2))
	hang(w, "sm_pinion", "Pinion", Vector3(6.4, 17.9, -2.6))
	moor(w, Vector3(3.6, 25.3, -4.6), Vector3(1.4, 125.0, -1.0), 3, "Up")
	moor(w, Vector3(5.0, 128.8, -1.0), Vector3(80.7, 139.6, -1.0), 2, "Over")
	hang(n, "sm_hook", "Hook", Vector3(70.0, 112.0, -58.6))
	moor(n, Vector3(70.2, 129.0, -60.0), Vector3(70.2, 136.6, -61.0), 1, "Last")
	hang(n, "sm_stage", "Stage", Vector3(0, -0.05, 0))
	hang(n, "sm_ladder", "Ladder", Vector3(72.4, -0.2, -7.0))
	hang(n, "sm_string", "Lights", Vector3(-76.0, 31.0, -40.0)).rotation.z = 0.05
	var man := lamplighter(Vector3(14.0, -35.0, -33.0), "sl_cloth")
	if man:
		man.name = "Man"
		n.add_child(man)
	for i in WELCOME.size():
		var s := hang(n, "sf_star", "Fall%d" % i)
		if s:
			s.scale = Vector3.ONE * WELCOME[i].w
			var l := hang(s, "sz_lamp", "Shine", Vector3(0, 0, -0.5))
			if l:
				l.scale = Vector3.ONE * 0.85
			s.visible = false
			wire(n, "Line%d" % i)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"gate":
			act.data["t0"] = Stage.now)
	return n


## Where the cloth goes: over the Moon, wherever it hangs at the moment, on the side he can reach. hips: his, in the world.
## The Moon hangs further back than he stands, so it counts where it is in the picture.
func _polish(hips: Vector3, t: float) -> Vector2:
	var round_ := Vector2(2.6 * cos(t * 2.3), 2.2 * sin(t * 2.3))
	var up := Vector2(23.0, 31.0)
	var moon := stage.get("moon") as Node3D
	if moon == null or not moon.is_inside_tree():
		return up + round_
	var m := moon.global_position
	var eye := stage.cam.global_position
	var s := (eye.z - hips.z) / maxf(eye.z - m.z, 1.0)
	var r := moon.global_basis.get_scale().x * 10.0 * s
	var o := Vector2(lerpf(eye.x, m.x, s) - hips.x, lerpf(eye.y, m.y, s) - hips.y)
	var from := (SHOULDER - o).angle()
	var at := up
	for i in 9:
		at = o + Vector2.from_angle(from + i * 0.09) * r * 0.90
		if at.distance_to(SHOULDER) > 17.0:
			break
	return up.lerp(at, smoothstep(-140.0, -80.0, m.z)) + round_


func play_gate(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	fresh(a)
	var there: float = t - float(a.data.get("t0", 1e9))
	# tooth by tooth
	var k := eased(t * 1.6) * TEETH
	var w := n.get_node("Winch") as Node3D
	(w.get_node("Drum") as Node3D).rotation.z = k
	(w.get_node("Pinion") as Node3D).rotation.z = -k * 4.0 + 0.16
	var up := w.get_node("Up") as Node3D
	var run := fposmod(k * 7.6, 2.4 * (up.get_child(0) as Node3D).scale.x)
	for i in up.get_child_count():
		(up.get_child(i) as Node3D).position.y = i * LINK * (up.get_child(i) as Node3D).scale.x + run - 1.0
	# the lamplighter gives the Moon a last polish, and stops to look who is coming
	var man := n.get_node_or_null("Man") as Node3D
	if man:
		var b := man.get_node("Body") as Node3D
		var bow := smoothstep(0.55, 0.95, near(a, 70.0))
		if there > 0.0:
			bow = 0.65 + 0.35 * sin(there * 1.6)
		_greet(man, stage.plane_at - Vector2(n.position.x + man.position.x, man.position.y), bow, Vector2(-13.0, -14.0), Vector2(-12.5, 38.0))
		var rub := _polish(n.position + man.position + b.position, t)
		rub.y /= cos(b.rotation.x)                                      # bowing brings his arms down, the Moon stays where it is
		var palm := reach_for(b, 0, SHOULDER, rub, -1.0, 16.0, 16.0, 2.4)
		var cloth := b.get_node_or_null("Tool") as Node3D
		if cloth:
			cloth.position = Vector3(palm.x, palm.y + 0.6, 1.4)
			cloth.rotation.z = -b.rotation.z + 0.22 * sin(t * 2.3 - 0.7)
		if tick(0.35, dt) and bow < 0.5:
			fx.put(Fx.STAR, n.position + man.position + Vector3(palm.x + fx.r(-4, 4), HIP + palm.y - fx.r(0, 8), 5.0), Vector3(0, 1.0, 0), fx.r(0.3, 0.8), 0.9, ICE, 1.0, 0.0, 1.0, 2.0)
	# and down come the stars, one after the other, bobbing on their threads
	for i in WELCOME.size():
		var s := n.get_node_or_null("Fall%d" % i) as Node3D
		var th := n.get_node_or_null("Line%d" % i) as Node3D
		if s == null or th == null:
			continue
		var u := there - 0.6 - 0.24 * i
		s.visible = u > 0.0
		th.visible = u > 0.0
		if u <= 0.0:
			continue
		var w4 := WELCOME[i]
		if stage.aspect < 1.0 and w4.x > 0.0:                         # on a phone the Moon fills the sky: beside its face, not across it
			w4.x = maxf(w4.x - 9.0, -3.0)
		var sway := 0.9 * sin(t * 0.8 + i * 1.9)
		s.position = Vector3(w4.x + sway, w4.y + 95.0 * exp(-2.3 * u) * cos(2.9 * u) + 0.35 * sin(t * 1.1 + i), w4.z)
		s.rotation = Vector3(0, 0.55 * sin(t * 1.2 + i), 0.10 * sin(t * 0.8 + i * 1.9 + 0.6))
		span(th, s.position + Vector3(0, w4.w * 0.9, -0.1), Vector3(w4.x, 190.0, w4.z), 0.5)
		if u > 0.7 and u - dt <= 0.7:
			for j in 9:
				fx.put(Fx.STAR, n.position + s.position + fx.dir() * w4.w, fx.dir() * 3.0, fx.r(0.3, 0.8), fx.r(0.7, 1.3), [ICE, WARM][j % 2], 1.0, 1.0, 1.5, 2.0)
	if there > 0.0 and there < 14.0 and tick(0.45, dt):
		_sparkler(Vector3(a.x + fx.r(-52.0, 12.0), fx.r(30.0, 62.0), -46.0), [WARM, ICE, UV][randi() % 3])


## Fireworks without a ring, and only in the open sky: across the Moon's face a ring looks like a sticker.
func _sparkler(at: Vector3, col: Color) -> void:
	for i in fx.many(16):
		fx.put(Fx.STREAK, at, fx.dir() * fx.r(10.0, 19.0), fx.r(0.14, 0.28), fx.r(0.35, 0.70), col, 1.0, 1.5, 2.2, 0.0, 0.32)
	for i in fx.many(11):
		fx.put(Fx.STAR, at, fx.dir() * fx.r(3.0, 11.0), fx.r(0.3, 0.7), fx.r(0.7, 1.5), col, 1.0, 3.0, 1.6, fx.r(-5, 5))
