extends District
## World 2. Mixtape Mile: one enormous sound system and an evening that never ends. Violet dusk running into deep blue,
## a warm lamp, magenta and electric blue tubes, lime only where a needle dances. Everything that can move keeps time.

const CABINS := 8
const ROPE := 72.0                       ## metres of tape between the two reels of the lift
const REEL := 6.6
const SPINNER := 2.35                    ## radius of the record a whirlwind dances on
const BEAMS := [[-24.0, Color(1.0, 0.18, 0.60, 0.85), 0.62], [-9.0, Color(0.20, 0.55, 1.0, 0.70), 0.20], [9.0, Color(0.63, 0.30, 1.0, 0.70), -0.22], [24.0, Color(0.20, 0.55, 1.0, 0.85), -0.60]]   ## x, light, lean

## Light with nothing to land on: searchlights, the rays of a mirror ball, and its flecks wandering over the pavement.
const SHOW := """shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
#include "res://shaders/scrap.gdshaderinc"
uniform int kind = 0;
uniform vec4 col = vec4(1.0, 0.2, 0.6, 0.3);
uniform vec4 col2 = vec4(0.2, 0.55, 1.0, 0.3);
uniform vec4 road = vec4(0.0);
uniform vec4 road2 = vec4(0.0);
varying vec3 v_w;
varying flat vec2 v_mid;

float road_height(float x) {
	float l = smoothstep(4.0, 46.0, x) * (1.0 - smoothstep(road2.z - 70.0, road2.z - 30.0, x));
	return (road.x * sin(x * road.y + road2.x) + road.z * sin(x * road.w + road2.y)) * l;
}

void vertex() {
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	if (kind == 2) { w.y += road_height(w.x); }
	v_w = w.xyz;
	v_mid = MODEL_MATRIX[3].xz;
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

void fragment() {
	vec3 c = linear(col.rgb);
	float a = 0.0;
	if (kind == 0) {
		float y = 1.0 - UV.y;
		float x = abs(UV.x * 2.0 - 1.0) / mix(0.07, 1.0, y);
		a = pow(max(1.0 - x * x, 0.0), 1.7) * pow(1.0 - y, 1.6) * smoothstep(0.0, 0.02, y) * (0.88 + 0.12 * sin(y * 31.0 - g_time * 1.1 + UV.x * 5.0));
	} else if (kind == 1) {
		vec2 p = UV * 2.0 - 1.0;
		float r = length(p);
		float g = atan(p.y, p.x);
		float one = pow(max(sin(g * 5.0 + g_time * 0.40), 0.0), 22.0);
		float two = pow(max(sin(g * 7.0 - g_time * 0.29 + 1.0), 0.0), 30.0);
		c = (c * one + linear(col2.rgb) * two) / max(one + two, 0.001);
		a = (one + two) * pow(max(1.0 - r, 0.0), 1.5) * smoothstep(0.08, 0.15, r);
	} else {
		vec2 d = v_w.xz - v_mid;
		float r = length(d);
		float ring = floor(r / 2.4);
		float n = 7.0 + ring * 6.0;
		float cell = (atan(d.y, d.x) / TAU + 1.0) * n + g_time * 0.055 * n;
		float h = hash1(ring * 17.0 + mod(floor(cell), n));
		vec2 f = vec2((fract(cell) - 0.5) * TAU * r / n, (fract(r / 2.4) - 0.5) * 2.4) + 0.5 * vec2(h - 0.5, fract(h * 7.0) - 0.5);
		c = mix(c, linear(col2.rgb), step(0.5, fract(h * 13.0)));
		a = smoothstep(0.62, 0.30, length(f)) * (0.35 + 0.65 * fract(h * 5.0)) * smoothstep(17.0, 8.0, r);
	}
	ALBEDO = c * a * col.a * haze_left(v_w);
}
"""
static var _show: Shader

var _bent: Array = []                    ## materials for pieces that follow the road like the street itself
var _toot := {}                          ## x of a train -> when somebody landed on it


static func look() -> Dictionary:
	# the order and the numbers decide which house stands where: picked so that no twins are neighbours
	var base := {"mx_shop": 4, "mx_club": 5, "mx_jukebox": 4}
	var mid := {"mx_valves": 4, "mx_vinyl": 4, "mx_boombox": 3, "mx_wall": 3, "mx_turntable": 2, "mx_knob": 3, "mx_cassette": 2, "mx_desk": 2, "mx_patch": 3, "mx_radio": 4, "mx_reels": 2}
	# order and numbers are chosen so that no two roofs side by side are twins and nobody's head hides behind the dancers or the DJ
	var crown := {"mx_crown_eq": 5, "mx_crown_reel": 2, "mx_crown_dish": 5, "mx_crown_phones": 2, "mx_crown_mast": 3}
	return {
		"set": "mixtape",
		"pops": ["mx_lamp", "mx_tree", "mx_booth", "mx_stall", "mx_stack", "mx_jack", "mx_poster"],
		"movers": ["mx_van", "mx_car", "mx_ball"],
		"lanes": [
			{"kind": "deck", "z": 0.0, "names": ["mx_deck_c", "mx_deck_b", "mx_deck_a"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.6, "gap": [7.0, 24.0], "names": {"mx_lamp": 4, "mx_tree": 3, "mx_booth": 2, "mx_stall": 1, "mx_stack": 2, "mx_jack": 2, "mx_poster": 2}, "margin": 10.0},
			{"kind": "towers", "z": -24.0, "y": 0.8, "s": 1.0, "gap": [15.0, 46.0], "floors": [0, 3], "tall": 0.35, "base": base, "mid": mid, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [4.0, 40.0], "floors": [3, 7], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [2.0, 60.0], "floors": [4, 9], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 320.0},
		],
		"marks": [
			{"kind": "player", "x": 262.0},
			{"kind": "dancers", "x": 420.0, "n": 5},
			{"kind": "dj", "x": 530.0},
			{"kind": "wheel", "x": 884.0},
			{"kind": "lift", "x": 1218.0},
			{"kind": "player", "x": 1512.0},
			{"kind": "wheel", "x": 1890.0},
			{"kind": "lift", "x": 2626.0},
			{"kind": "dancers", "x": 3190.0, "n": 5},
			# nothing is built here: the ends of the long lifts and a dust devil, because the Snapper keeps clear of every mark
			{"kind": "taken", "x": 1182.0}, {"kind": "taken", "x": 1254.0}, {"kind": "taken", "x": 2590.0}, {"kind": "taken", "x": 2662.0}, {"kind": "taken", "x": 2702.0},
		],
		"road": [
			{"z": -7.9, "dir": 1, "speed": [11.0, 14.0], "n": 5, "mix": {"coupe": 2, "van": 1, "scoot": 1, "deck": 1}},
			{"z": -12.7, "dir": -1, "speed": [9.0, 12.0], "n": 4, "mix": {"taxi": 2, "bus": 1, "limo": 1}},
			{"z": -14.0, "dir": 1, "air": true, "y": 18.0, "spread": 24.0, "speed": [1.5, 4.0], "n": 2, "mix": {"ball": 1}},
		],
		"traffic": [
		],
		"zones": [
			{"at": 0.0, "top": Color("#1a0f52"), "mid": Color("#5a34b4"), "low": Color("#ff7fa8"), "cloud": Color(0.62, 0.30, 0.62, 0.60), "stars": 0.45,
				"key": Color("#fff3e2"), "key_m": 1.80, "amb": Color("#7f93ec"), "amb_m": 0.46, "street": Color("#ff4fa8"), "street_m": 0.30,
				"fog": Color("#3a339c"), "fog_a": 0.94, "fog2": Color("#8e3b97"), "fog_h": 24.0, "fog_start": 60.0, "fog_range": 200.0, "neon": 1.0},
			{"at": 0.5, "top": Color("#0c0b3c"), "mid": Color("#33309c"), "low": Color("#b050d8"), "cloud": Color(0.34, 0.24, 0.66, 0.60), "stars": 0.8,
				"key": Color("#ffeedd"), "key_m": 1.55, "amb": Color("#6a86ec"), "amb_m": 0.46, "street": Color("#e64fd8"), "street_m": 0.34,
				"fog": Color("#292e90"), "fog_a": 0.94, "fog2": Color("#6f38b4"), "fog_h": 31.0, "fog_start": 60.0, "fog_range": 195.0, "neon": 1.12},
			{"at": 1.0, "top": Color("#040720"), "mid": Color("#10307c"), "low": Color("#3f7cf0"), "cloud": Color(0.12, 0.24, 0.56, 0.62), "stars": 1.0,
				"key": Color("#e6ecff"), "key_m": 1.30, "amb": Color("#4f7ae4"), "amb_m": 0.46, "street": Color("#9a5cff"), "street_m": 0.42,
				"fog": Color("#123278"), "fog_a": 0.95, "fog2": Color("#344cc2"), "fog_h": 34.0, "fog_start": 60.0, "fog_range": 190.0, "neon": 1.25},
		],
	}


func clear() -> Dictionary:
	return {"gate": [-30.0, 90.0], "arch": [-27.0, 26.0], "train": [-24.0, 14.0], "air": [-14.0, 18.0], "player": [-30.0, 30.0], "dancers": [-38.0, 38.0],
		"dj": [-38.0, 38.0], "wheel": [-26.0, 26.0], "lift": [-54.0, 56.0]}


func setup(l: Landmarks) -> void:
	super.setup(l)
	for s: Dictionary in gen.specials:           # where the trains go home, with and without a ticket
		if s.kind == &"train":
			for life: float in [1.0, 1.6]:
				var x := float(s.x) + float(s.run) * life
				stage.city.keep_clear(x + 6.0, x + 26.0)


# --- helpers ---------------------------------------------------------------------------------------------------------------------

## A piece that follows the road, for things with their feet on the pavement. Its own height stays 0.
func bent(id: String) -> Node3D:
	if not kit.has(id):
		return null
	if _bent.is_empty():
		var t := gen.terrain
		_bent = kit.own({"bend": 1.0, "road": Vector4(t.a1, t.k1, t.a2, t.k2), "road2": Vector4(t.p1, t.p2, t.length, 0.0)})
	return kit.piece(id, false, _bent)


## Where a big thing stands. It has cardboard under it down to -3.8, so it may look over the dips of the street.
func stand(x: float, half: float) -> float:
	var lo := 1e9
	var hi := -1e9
	for i in 9:
		var h := ground(x + half * (i * 0.25 - 1.0))
		lo = minf(lo, h)
		hi = maxf(hi, h)
	return minf(lerpf(lo, hi, 0.65), lo + 3.6)


## The one shader that is only ours. The game draws it once behind the shut box, so that nothing stutters in the middle of a throw.
func shaders() -> Array:
	if _show == null:
		_show = Shader.new()
		_show.code = SHOW
	return [_show]


## A sheet of light: kind 0 stands on its lower end, 1 hangs round its middle, 2 lies on the street.
func light(kind: int, size: Vector2, c: Color, c2 := Color("4f9dff")) -> MeshInstance3D:
	var m := ShaderMaterial.new()
	m.shader = shaders()[0]
	m.render_priority = 12
	m.set_shader_parameter("kind", kind)
	m.set_shader_parameter("col", c)
	m.set_shader_parameter("col2", c2)
	var n := MeshInstance3D.new()
	if kind == 2:
		var f := PlaneMesh.new()
		f.size = size
		f.subdivide_width = int(size.x)
		n.mesh = f
		var t := gen.terrain
		m.set_shader_parameter("road", Vector4(t.a1, t.k1, t.a2, t.k2))
		m.set_shader_parameter("road2", Vector4(t.p1, t.p2, t.length, 0.0))
		n.extra_cull_margin = 8.0
	else:
		var q := QuadMesh.new()
		q.size = size
		q.center_offset = Vector3(0, size.y * 0.5 if kind == 0 else 0.0, 0)
		n.mesh = q
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


func quiet() -> bool:
	return stage.beat.length_squared() < 1e-6


## The kick of the song, 0..1; a metronome while nothing plays.
func kick() -> float:
	return pow(maxf(0.0, cos(Stage.now * TAU * 1.9)), 5.0) if quiet() else clampf(stage.beat.x, 0.0, 1.0)


## Beats since the bar began, 0..4.
func bar() -> float:
	return fposmod(Stage.now * 1.9, 4.0) if quiet() else stage.beat.w * 4.0


## Dance: 0 on the beat, 1 in between.
func hop(shift := 0.0) -> float:
	return absf(sin(PI * (bar() + shift)))


# --- headphones, left standing after the loudest night of the year ---------------------------------------------------------------

## They stand on the pavement and nowhere else: behind them the road is open.
func make_arch(a: Landmarks.Actor) -> Node3D:
	var arch := bent("my_arch")
	if arch == null:
		return null
	var n := Node3D.new()
	n.position = Vector3(a.x, -0.05, -3.0)
	arch.scale.z = 0.43
	n.add_child(arch)
	var y := ground(a.x) + 29.4
	var ball := hang(n, "my_globe", "Ball", Vector3(0, y, 0))
	if ball:
		var rays := light(1, Vector2(62, 62), Color(1.0, 0.45, 0.80, 0.30))
		rays.name = "Rays"
		rays.position = Vector3(0, y, -0.6)
		n.add_child(rays)
		var flecks := light(2, Vector2(34, 22), Color(1.0, 0.50, 0.85, 0.55))
		flecks.name = "Flecks"
		flecks.position = Vector3(0, 0.16, -3.0)
		n.add_child(flecks)
	return n


## Someone left the mirror ball on. It is sixteen times the same column: turn by one, start again, and the lamp stays put.
func play_arch(a: Landmarks.Actor, _dt: float) -> void:
	var ball := a.node.get_node_or_null("Ball") as Node3D
	if ball:
		ball.rotation.y = fposmod(Stage.now * 0.55, TAU / 16.0) - TAU / 32.0
		var on := 0.75 + 0.25 * kick()
		((a.node.get_node("Rays") as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("col", Color(1.0, 0.45, 0.80, 0.30 * on))


# --- the 4:15 --------------------------------------------------------------------------------------------------------------------

## The track lies a step behind the way the letter takes, so the train never hides it. From the front: the letter, the train, the
## station, the road.
const TRACK := -0.95
const DIVE := 9.0                        ## how tight the rails bend down into the street


func make_train(a: Landmarks.Actor) -> Node3D:
	var fleet := Fleet.new()
	if not kit.has("my_platform") or not fleet.load_set("mixtape"):
		fleet.free()
		return null
	var n := Node3D.new()
	var station := bent("my_platform")
	station.position = Vector3(a.x - 1.0, -0.05, -3.62)
	n.add_child(station)
	var slot := bent("my_slot")
	slot.name = "Slot"
	slot.visible = false
	n.add_child(slot)
	var t := gen.terrain
	var rails := MultiMeshInstance3D.new()
	rails.name = "Rails"
	rails.multimesh = MultiMesh.new()
	rails.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	rails.multimesh.use_custom_data = true
	rails.multimesh.mesh = fleet.kit.meshes["mv_rail"]
	rails.multimesh.custom_aabb = AABB(Vector3(-1e5, -1e3, -1e3), Vector3(2e5, 2e3, 2e3))
	rails.material_override = fleet.kit.own({"bend": 1.0, "road": Vector4(t.a1, t.k1, t.a2, t.k2), "road2": Vector4(t.p1, t.p2, t.length, 0.0)})[0]
	rails.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(rails)
	fleet.name = "Fleet"
	fleet.on_ground(t)
	n.add_child(fleet)
	var rigs: Array[Rig] = []
	for id: String in ["loco", "wag_a", "wag_b", "wag_a", "wag_tail"]:
		var g := fleet.make(id, 0.13 + 0.17 * rigs.size())
		g.z = TRACK
		rigs.append(g)
	n.set_meta("rigs", rigs)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"train_go" and absf(float(e.x) - act.x) < 1.0:
			Audio.sfx("train", 0.35, 0.97)                     # doors closing
		elif e.kind == &"train" and lm.session and is_same(lm.session.riding.get("s"), lm.now(act)):
			_toot[act.x] = Stage.now
			Audio.sfx("train")
			for g: Rig in rigs:                                    # somebody has landed: one of them feels it, the others hear about it
				g.shove(-1.1 if absf(g.x - float(e.x)) < 2.3 else 0.35, 0.10 * signf(float(e.x) - g.x))
			fx.confetti(Vector3(e.x, float(e.y) + 1.0, 0.3), 26, 12.0, [Color("ff2f9c"), Color("2f8fff"), Color("f3e6c4"), Color("a04dff")]))
	return n


func play_train(a: Landmarks.Actor, dt: float) -> void:
	var n := a.node
	var s := lm.now(a)
	var life: float = lm.session.stats.train_life if lm.session and lm.session.stats else 1.0
	var go: float = s.get("go", 0.0)
	var v: float = s.get("v", 0.0)
	var front := a.x + FlightSession.TRAIN_STOP + go
	var edge := a.x + FlightSession.TRAIN_STOP + 0.5 + float(s.run) * life        # here the street opens
	_lay_rails(n.get_node("Rails") as MultiMeshInstance3D, a.x - 26.0, edge)
	# the lid of the slot
	var left := edge - front
	var open := smoothstep(70.0, 48.0, left) * (1.0 - smoothstep(-34.0, -41.0, left))
	var slot := n.get_node("Slot") as Node3D
	slot.visible = open > 0.004
	if slot.visible:
		var e := open - 1.0
		slot.position = Vector3(edge, 0.0, -1.9)
		slot.scale = Vector3(1.0, maxf(1.0 + 2.6 * e * e * e + 1.6 * e * e, 0.01), 1.0)
	var road := func(x: float) -> float:
		if x <= edge:
			return ground(x)
		var d := x - edge
		if d < DIVE * 0.8:
			return ground(edge) - (DIVE - sqrt(DIVE * DIVE - d * d))
		return ground(edge) - DIVE * 0.4 - (d - DIVE * 0.8) * 1.333
	var fleet := n.get_node("Fleet") as Fleet
	var rigs: Array[Rig] = n.get_meta("rigs")
	var near := Vector2(stage.plane_at.x - front + 12.0, stage.plane_at.y - 3.0).length()
	fleet.begin()
	for i in rigs.size():
		var g := rigs[i]
		var along := front - float(FlightSession.TRAIN_CARS[i][0])
		var x := along
		var slow := 1.0
		if along > edge:                                 # over the edge and down: the same way, but not all of it forwards any more
			var th := minf((along - edge) / DIVE, 0.927)
			x = edge + DIVE * sin(th) + maxf(along - edge - DIVE * 0.927, 0.0) * 0.6
			slow = cos(th)
		if along > edge + 22.0:
			continue
		if not n.has_meta("there") or absf(x - g.x) > 6.0:
			g.settle(x, road)
		g.beat = stage.beat if not quiet() else Vector4(kick(), 0, 0, 0)
		g.near = clampf(1.0 - near / 40.0, 0.0, 1.0)
		g.brake = move_toward(g.brake, 1.0 if v < 0.3 else 0.0, dt * 5.0)
		g.ride(dt, x, v * slow, float(s.get("a", 0.0)), road)
		if i == 0 and v < 0.5:                             # under steam, waiting
			g.shove(0.045 * sin(Stage.now * 21.0), 0.0)
		fleet.show_rig(g, along > edge - 1.0)                 # what is on its way down leaves no shadow up here
	fleet.flush()
	n.set_meta("there", true)
	# the engine breathes: two puffs for every turn of its driving wheels, deeper uphill
	var loco := rigs[0]
	var funnel := loco.pose() * (loco.def.puff as Vector3)
	var beats := int(loco.turn / (PI * 0.8))
	if go > 0.0 and left > 0.0 and beats != int(n.get_meta("beats", -1)):
		n.set_meta("beats", beats)
		var work := clampf(0.45 + 0.25 * float(s.get("a", 0.0)) + 2.2 * gen.terrain.slope(front - 10.0), 0.25, 1.3)
		for k in 2:
			fx.put(Fx.PUFF, funnel + Vector3(0, 0.1, 0), Vector3(v * 0.30 + fx.r(-0.5, 0.5), 4.2 * work + k, 0.0), fx.r(0.42, 0.72) * (0.7 + work), 1.5, Color("e9c8e6"), 0.0, -1.0, 1.5)
		if lm.session and near < 60.0:
			Audio.sfx("puff", 0.20 * work * (1.0 - near / 60.0), 0.72 + 0.1 * (beats % 2), 0.03)
	elif go <= 0.0 and fposmod(Stage.now, 0.7) < dt:
		fx.put(Fx.PUFF, funnel, Vector3(0.3, 1.5, 0.0), fx.r(0.30, 0.45), 1.8, Color("e9c8e6"), 0.0, -0.8, 1.2)
	# whistle: lights first, then paper
	var since: float = Stage.now - float(_toot.get(a.x, -99.0))
	if since >= 0.0 and since < 1.0:
		var nose := funnel + Vector3(0.4, -0.6, 1.4)
		if floori(since / 0.14) != floori((since - dt) / 0.14):
			fx.put(Fx.RING, nose, Vector3(9.0, 3.0, 0.0), 1.6, 0.5, Color("ffcf6a"), 1.0)
			for k in 3:
				fx.put(Fx.STAR, nose, Vector3(fx.r(8.0, 20.0), fx.r(2.0, 11.0), 0.0), fx.r(0.25, 0.5), 0.9, [Color("ff2f9c"), Color("2f8fff"), Color("ffcf6a")][k], 1.0, 3.0, 1.6, fx.r(-5, 5))


## 24 m of track after another, the last one ends where the street opens.
func _lay_rails(n: MultiMeshInstance3D, from: float, to: float) -> void:
	var count := ceili((to - from) / 24.0)
	if n.multimesh.instance_count == count and is_equal_approx(float(n.get_meta("to", 0.0)), to):
		return
	n.set_meta("to", to)
	n.multimesh.instance_count = count
	for i in count:
		n.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(to - 12.0 - 24.0 * i, 0.0, TRACK)))
		n.multimesh.set_instance_custom_data(i, Color(0.37 * i, 0.0, 0.0, 0.0))


# --- the DJ ----------------------------------------------------------------------------------------------------------------------

func make_dj(a: Landmarks.Actor) -> Node3D:
	var n := box("my_dj_body", true)
	if n == null:
		return null
	n.position = Vector3(a.x, stand(a.x, 27.0), -27.0)
	hang(n, "my_dj_head", "Head", Vector3(0, 37.4, -6.6), true)
	hang(n, "my_cone", "Cone", Vector3(0, 25.6, -9.4), true)
	for i in 2:
		var tip := Node3D.new()
		tip.name = "Deck%d" % i
		tip.position = Vector3(-15.6 if i == 0 else 15.6, 21.9, -5.6)
		tip.rotation.x = deg_to_rad(-38.0)
		n.add_child(tip)
		hang(tip, "my_disc", "Disc", Vector3(0, 0, 0.75), true)
		hang(n, "my_dj_arm", "Arm%d" % i, Vector3.ZERO, true)
		hang(n, "my_dj_fore", "Fore%d" % i, Vector3.ZERO, true)
	for i in BEAMS.size():
		var b := light(0, Vector2(30, 150), BEAMS[i][1])
		b.name = "Beam%d" % i
		b.position = Vector3(BEAMS[i][0], 12.0, -21.0 - i * 0.2)
		n.add_child(b)
	return n


func play_dj(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	var k := kick()
	var dx := clampf((p.x - a.x) / 60.0, -1.0, 1.0)
	var dy := clampf((p.y - 46.0) / 60.0, -1.0, 1.0)
	# the head keeps time and an eye on the letter
	var head := n.get_node("Head") as Node3D
	head.rotation = Vector3(-dy * 0.14 + 0.12 * k, dx * 0.40, -dx * 0.06 + 0.05 * sin(PI * 0.5 * bar()))
	head.position.y = 37.4 - 0.8 * k
	(n.get_node("Cone") as Node3D).position.z = -9.4 + 0.9 * k
	for i in BEAMS.size():                          # searchlights behind the stage
		var b := n.get_node("Beam%d" % i) as MeshInstance3D
		b.rotation.z = float(BEAMS[i][2]) + 0.17 * sin(t * 0.7 + i * 2.3) + 0.03 * sin(PI * 0.5 * bar())
		var c: Color = BEAMS[i][1]
		c.a *= 0.7 + 0.5 * k
		(b.material_override as ShaderMaterial).set_shader_parameter("col", c)
	# left hand: lets the record run, then scratches the second half of every phrase
	var u := fposmod(t / 4.2, 1.0)
	var scratch := smoothstep(0.42, 0.50, u) - smoothstep(0.90, 0.97, u)
	var pull := 0.62 * sin(t * 10.5) * scratch
	var left := n.get_node("Deck0/Disc") as Node3D
	left.rotation.z = -t * 1.7 + pull
	var phi := 2.35 + pull
	var on_disc := Vector2(-15.6 + 4.9 * cos(phi), 22.4 + 4.9 * sin(phi) * 0.79)
	reach_for(n, 0, Vector2(-12.4, 31.6), on_disc + Vector2(-1.0, 3.4) * (1.0 - scratch), -1.0, 13.0, 13.0, -7.6)
	# right hand: at the knobs, and in the air as soon as the letter comes by
	(n.get_node("Deck1/Disc") as Node3D).rotation.z = -t * 1.7 + 0.8
	var hi := smoothstep(0.12, 0.55, near(a, 90.0))
	var knobs := Vector2(7.0 + 1.6 * sin(t * 0.9), 24.6 + 0.7 * sin(t * 2.1))
	var wave := Vector2(23.5 + 4.0 * sin(PI * bar()), 51.5 + 1.4 * hop())
	reach_for(n, 1, Vector2(12.4, 31.6), knobs.lerp(wave, hi), 1.0, 13.0, 13.0, -7.6)


# --- a record player on its edge ------------------------------------------------------------------------------------------------------

func make_player(a: Landmarks.Actor) -> Node3D:
	var n := box("my_player", true)
	if n == null:
		return null
	n.position = Vector3(a.x, stand(a.x, 22.0), -22.0)
	hang(n, "my_disc", "Disc", Vector3(-3.4, 28.4, 1.5), true).scale = Vector3(2.2, 2.2, 1.4)
	hang(n, "my_tonearm", "Tone", Vector3(17.0, 43.0, 2.0), true)
	return n


func play_player(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	# who flies past brushes the record
	var brush := smoothstep(0.35, 0.9, near(a, 34.0))
	(a.node.get_node("Disc") as Node3D).rotation.z = -t * 0.85 + 0.30 * sin(t * 10.5) * brush
	# one side takes ninety seconds, then the arm goes back to the edge
	var u := fposmod((t + a.x) / 90.0, 1.0)
	var tone := a.node.get_node("Tone") as Node3D
	var back := smoothstep(0.95, 1.0, u)
	tone.rotation.z = lerpf(-0.33, 0.12, minf(u / 0.95, 1.0) * (1.0 - back)) + 0.004 * kick() + 0.02 * sin(t * 21.0) * brush
	tone.position.z = 2.0 + 2.2 * sin(PI * clampf((u - 0.95) / 0.05, 0.0, 1.0))


# --- the big wheel -----------------------------------------------------------------------------------------------------------------------

func make_wheel(a: Landmarks.Actor) -> Node3D:
	var n := box("my_stand", true)
	if n == null:
		return null
	n.position = Vector3(a.x, stand(a.x, 10.0), -22.0)
	hang(n, "my_ferris", "Wheel", Vector3(0, 26.0, 0.0), true)
	for i in CABINS:
		hang(n, "my_wagon", "Cabin%d" % i, Vector3.ZERO, true)
	return n


func play_wheel(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var turn := -t * 0.11
	(a.node.get_node("Wheel") as Node3D).rotation.z = turn
	for i in CABINS:
		var q := turn + TAU * i / CABINS
		var c := a.node.get_node("Cabin%d" % i) as Node3D
		var swing := 0.07 * sin(t * 1.3 + i * 1.9)
		c.rotation.z = swing
		c.position = Vector3(cos(q) * 15.4, 26.0 + sin(q) * 15.4, 1.8) - Vector3(-sin(swing), cos(swing), 0.0) * 2.95


# --- a cable car on recording tape --------------------------------------------------------------------------------------------------------

func make_lift(a: Landmarks.Actor) -> Node3D:
	if not kit.has("my_band"):
		return null
	var n := Node3D.new()
	var x0 := a.x - ROPE * 0.5
	var y0 := stand(x0, 10.0)
	var y1 := stand(x0 + ROPE, 10.0)
	for i in 2:
		hang(n, "my_stand", "Stand%d" % i, Vector3(ROPE * i, y1 if i else y0, -21.0), true)
	var rope := Node3D.new()
	rope.name = "Rope"
	rope.position = Vector3(0, y0 + 26.0, -20.4)
	rope.rotation.z = atan((y1 - y0) / ROPE)
	n.add_child(rope)
	var long := sqrt(ROPE * ROPE + (y1 - y0) * (y1 - y0))
	for i in 2:
		hang(rope, "my_reel", "Reel%d" % i, Vector3(long * i, 0, 0), true).scale = Vector3(REEL, REEL, 2.2)
		for k in 3:
			hang(rope, "my_band", "Band%d%d" % [i, k], Vector3(long * (k + 0.5) / 3.0, (REEL + 0.02) if i else (-REEL - 0.32), 0.0), true).scale.x = long / ROPE
	for i in 6:
		hang(rope, "my_wagon", "Cabin%d" % i, Vector3.ZERO, true)
	rope.set_meta("long", long)
	n.position.x = x0
	return n


func play_lift(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var rope := a.node.get_node("Rope") as Node3D
	var long: float = rope.get_meta("long")
	var v := 4.4
	for i in 2:
		(rope.get_node("Reel%d" % i) as Node3D).rotation.z = -t * v / REEL
	var loop := 2.0 * long + TAU * REEL
	for i in 6:
		var s := fposmod(t * v + loop * i / 6.0, loop)
		var q := Vector2(s, REEL)
		if s > long:
			s -= long
			if s < PI * REEL:
				q = Vector2(long, 0) + Vector2(sin(s / REEL), cos(s / REEL)) * REEL
			else:
				s -= PI * REEL
				q = Vector2(long - s, -REEL)
				if s > long:
					s -= long
					q = Vector2(-sin(s / REEL), -cos(s / REEL)) * REEL
		var c := rope.get_node("Cabin%d" % i) as Node3D
		var swing := 0.05 * sin(t * 1.5 + i * 2.1)
		c.rotation.z = swing - rope.rotation.z
		c.position = Vector3(q.x, q.y, 0.9) - Vector3(-sin(swing), cos(swing), 0.0) * 3.75


# --- loudspeakers that cannot stand still ------------------------------------------------------------------------------------------------

func make_dancers(a: Landmarks.Actor) -> Node3D:
	if not kit.has("my_dancer"):
		return null
	var n := Node3D.new()
	for i in int(a.data.get("n", 5)):
		hang(n, "my_dancer_b" if i % 2 and kit.has("my_dancer_b") else "my_dancer", "D%d" % i, Vector3.ZERO, true)
	n.position = Vector3(a.x, 0.0, -21.0)
	return n


func play_dancers(a: Landmarks.Actor, _dt: float) -> void:
	var count := int(a.data.get("n", 5))
	var p := stage.plane_at
	var joy := smoothstep(0.0, 0.7, near(a, 80.0))
	for i in count:
		var d := a.node.get_node("D%d" % i) as Node3D
		var s: float = [0.95, 1.05, 1.40, 1.15, 0.85][i % 5]
		var x: float = [-29.0, -15.5, 0.0, 16.0, 29.0][i % 5]
		var h := hop(0.0 if i % 2 else 0.5)
		var squash := 0.10 * pow(1.0 - h, 4.0)
		d.scale = Vector3(s * (1.0 + squash * 0.7), s * (1.0 - squash), s)
		var lean := sin(PI * bar() + i * 0.6) * (0.07 + 0.05 * joy)
		d.position = Vector3(x + lean * 6.0, ground(a.x + x) - 0.05 + h * (0.9 + 1.5 * joy) * s, 1.2 * sin(i * 2.4))
		d.rotation = Vector3(0.0, clampf((p.x - a.x - x) / 50.0, -1.0, 1.0) * 0.5, -lean)


# --- where the wind comes from -------------------------------------------------------------------------------------------------------------

func air_source(kind: StringName, half: float) -> Node3D:
	match kind:
		&"thermal", &"vent":
			var n := bent("my_bass")
			if n == null:
				return null
			for i in 2:
				hang(n, "my_cone", "Cone%d" % i, Vector3(-5.4 if i == 0 else 5.4, 4.12, -0.15))
			n.scale.z = 0.51                       # between the kerb and the letter there are four metres
			n.position.z = 1.67
			return n
		&"devil":
			if not kit.has("my_disc"):
				return null
			var n := Node3D.new()
			var tip := Node3D.new()
			tip.name = "Tip"
			n.add_child(tip)
			var d := hang(tip, "my_disc", "Disc")
			d.scale = Vector3.ONE * SPINNER / 7.0
			n.position.z = 0.9
			return n
		&"sink":
			return box("my_horn")
	return null


func play_air_source(kind: StringName, node: Node3D, on: float, dt: float) -> void:
	var t := Stage.now
	match kind:
		&"thermal", &"vent":
			node.position.y = -(node.get_parent() as Node3D).position.y     # the road itself lifts this one
			for i in 2:
				var c := node.get_node("Cone%d" % i) as Node3D
				var x := node.global_position.x + c.position.x
				var push := (-0.30 + 0.55 * kick()) * on
				c.position.y = ground(x) + 4.12 + push * 0.7
				c.position.z = -0.15 + push * 0.7
				c.rotation.x = -0.777
				c.scale = Vector3.ONE * 0.53
		&"devil":                                  # a record that has lost its player, still spinning
			var tip := node.get_node("Tip") as Node3D
			# it spins the way a coin spins before it lies down: flat over the pavement, leaning now this way, now that way.
			# It follows the hill, and its lowest edge never touches the ground
			var x := node.global_position.x
			var hill := atan(gen.terrain.slope(x))
			var lean := 0.34 + 0.10 * sin(t * 5.3)
			var side := 0.10 * cos(t * 5.3)
			tip.basis = Basis(Vector3.BACK, hill + side) * Basis(Vector3.RIGHT, -PI * 0.5 + lean)
			tip.position.y = ground(x) - node.global_position.y + SPINNER * sin(lean + 0.03) / cos(hill) + 0.32
			(tip.get_node("Disc") as Node3D).rotation.z = -t * 9.0
			if fx.r(0, 1) < dt * 14.0:
				var a := fx.r(0.0, TAU)
				var rim := Vector3(x + cos(a) * SPINNER, 0.0, node.global_position.z + sin(a) * SPINNER)
				rim.y = ground(rim.x) + 0.25
				fx.put(Fx.SCRAP if fx.r(0, 1) < 0.5 else Fx.PUFF, rim, Vector3(-sin(a) * 6.0, fx.r(1.0, 4.5), cos(a) * 2.0), fx.r(0.16, 0.34), fx.r(0.6, 1.1), Color("cdb6dc"), 0.0, 1.5, 1.2, fx.r(-6, 6), 0.0, 0.5)
		&"sink":
			node.rotation.z = 0.05 * sin(t * 0.9)
			node.scale = Vector3(1.0 - 0.03 * kick(), 1.0 + 0.03 * kick(), 1.0)


# --- Side B --------------------------------------------------------------------------------------------------------------------------------

## The end of the street is a tape deck with its door open. You are what gets recorded next.
func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("my_gate"):
		return null
	var n := box("my_gate", true)
	n.add_child(box("my_gate_front", true))
	for i in 2:
		hang(n, "my_reel", "Reel%d" % i, Vector3(19.5 + 25.0 * i, 18.5, -18.6), true).scale = Vector3(7.4, 7.4, 2.2)
	n.position = Vector3(a.x - 4.0, -0.05, 0.0)
	return n


func play_gate(a: Landmarks.Actor, _dt: float) -> void:
	for i in 2:
		(a.node.get_node("Reel%d" % i) as Node3D).rotation.z = -Stage.now * (1.5 - 0.35 * i) + i
