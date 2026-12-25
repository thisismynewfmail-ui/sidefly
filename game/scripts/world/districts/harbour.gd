extends District
## World 4. A flooded city by moonlight: cellophane sea, quays on lolly sticks, ships that used to hold milk.
## Petrol at the start, deep violet at the end; warm windows; one coral neon at a time.

const QUAY := 3.0                      ## how far the quays stand out of the water
const PLUME := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// What a whale breathes out: strips of cellophane, a lot of light.
#include "res://shaders/scrap.gdshaderinc"
uniform float up = 0.0;                // how far the top has come, metres
uniform float foot = 0.0;              // where it ends below, once it dries up
varying vec3 v_w;
void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 p = vec2((UV.x - 0.5) * 15.0, (1.0 - UV.y) * 30.0);
	vec3 from = g_sky.rgb * 1.3 + g_key.rgb * 0.75;
	vec3 c = vec3(0.0);
	float left = 1.0;
	for (int i = 0; i < 11; i++) {
		float k = float(i);
		float h = hash1(k * 3.7 + 0.3);
		float way = fract(k * 0.618) * 2.0 - 1.0;
		float top = up * (0.70 + 0.32 * h);
		float s = p.y / 24.0;
		float over = max(p.y - top + 4.5, 0.0);
		float cx = way * (0.75 + 2.1 * s * s) + 0.40 * sin(p.y * 0.52 - g_time * 8.0 + k * 2.1) * s + sign(way) * over * over * 0.17;
		float wide = (0.30 + 0.26 * h) * (1.0 - 0.30 * s);
		float d = abs(p.x - cx) / wide;
		float m = smoothstep(1.0, 0.84, d) * smoothstep(top, top - 0.35, p.y) * smoothstep(foot + 3.0 * h - 0.2, foot + 3.0 * h + 0.4, p.y);
		float fold = noise1(p.y * 1.3 - g_time * (17.0 + 9.0 * h) + k * 17.0);
		vec3 ink = h > 0.72 ? vec3(0.42, 0.26, 0.95) : (h > 0.34 ? vec3(0.16, 0.78, 0.80) : vec3(0.62, 0.90, 0.95));
		vec3 col = ink * from * (0.35 + 0.95 * fold) + vec3(0.9, 1.0, 1.0) * pow(fold, 5.0) * 1.3 + ink * 0.22;
		col += vec3(0.8, 1.0, 1.0) * smoothstep(0.62, 0.86, d) * 0.35;
		float a = m * (0.46 + 0.42 * fold);
		c += left * a * col;
		left *= 1.0 - a;
	}
	float core = exp(-p.x * p.x * 0.55) * smoothstep(up, up - 7.0, p.y) * smoothstep(foot - 1.0, foot + 3.0, p.y);
	vec3 shine = vec3(0.25, 0.95, 0.95) * core * 0.55;
	float a = clamp(1.0 - left + core * 0.30, 0.0, 1.0);
	c = c + shine;
	ALBEDO = finish(hazed(c / max(a, 0.02), v_w));
	ALPHA = a;
}
"""
const MIST := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// A bank of fog behind somebody important, so that they stand out from the houses.
#include "res://shaders/scrap.gdshaderinc"
uniform float thick = 0.6;
varying vec3 v_w;
void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float roll = noise1(v_w.x * 0.045 + g_time * 0.05) + noise1(v_w.y * 0.09 - v_w.x * 0.02 - g_time * 0.03);
	float a = smoothstep(1.0, 0.10, length(p)) * thick * (0.72 + 0.28 * roll);
	vec3 c = mix(g_fog.rgb, g_fog2.rgb, 0.25 + 0.75 * exp(-max(v_w.y, 0.0) / (g_fog2.a * 1.6)));
	ALBEDO = finish(c * 1.12);
	ALPHA = clamp(a, 0.0, 0.96);
}
"""
const BANK := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Fog that lies on the sea between two rows of towers and goes for a walk. The Moon shines on its back.
#include "res://shaders/scrap.gdshaderinc"
uniform float thick = 0.5;
uniform float tall = 30.0;
uniform float seed = 0.0;
uniform float hover = 1.0;             // 1: it floats a hand above the sea, 0: it lies on the horizon, where the sea ends
varying vec3 v_w;
void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float x = v_w.x;
	float roll = noise1(x * 0.017 + g_time * 0.030 + seed) * 0.62 + noise1(x * 0.057 - g_time * 0.022 + seed * 3.0) * 0.27 + noise1(x * 0.21 + g_time * 0.05) * 0.11;
	float top = tall * (0.20 + 0.80 * roll);
	float y = max(v_w.y, 0.0) / top;
	float wisp = 0.78 + 0.22 * noise1(x * 0.09 + v_w.y * 0.31 - g_time * 0.07 + seed);
	float a = thick * mix(1.0, wisp, max(hover, smoothstep(0.0, 0.4, y))) * smoothstep(1.0, 0.12, y) * mix(1.0, smoothstep(0.0, 0.30, y), hover);
	vec3 c = mix(g_fog2.rgb * (1.0 + 0.25 * hover), g_fog.rgb, 0.45 * y) + (g_key.rgb * 0.045 + g_sky.rgb * 0.05) * smoothstep(0.35, 0.95, y);
	ALBEDO = finish(c);
	ALPHA = clamp(a, 0.0, 0.95);
}
"""
const LIGHT := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// kind 0: the arm of a lighthouse, along x. kind 1: the lamp when it looks at you. kind 2: a warm patch in the water.
#include "res://shaders/scrap.gdshaderinc"
uniform int kind = 0;
uniform float on = 1.0;
uniform vec4 col : source_color = vec4(1.0, 0.92, 0.72, 1.0);
varying vec3 v_w;
void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float a = 0.0;
	if (kind == 0) {
		float w = mix(0.07, 1.0, UV.x);
		float d = abs(UV.y - 0.5) * 2.0 / w;
		float dust = 0.80 + 0.34 * noise1(v_w.x * 0.13 + v_w.y * 0.31 - g_time * 0.6) - 0.20 * noise1(v_w.x * 0.51 - v_w.y * 0.4 + g_time * 0.9);
		a = exp(-d * d * 3.2) * smoothstep(1.0, 0.75, d) * pow(1.0 - UV.x, 1.5) * (0.55 + 0.55 * exp(-UV.x * 9.0)) * dust;
	} else if (kind == 1) {
		vec2 p = UV * 2.0 - 1.0;
		float r = length(p);
		a = exp(-r * r * 26.0) * 1.6 + exp(-r * r * 5.0) * 0.45 + exp(-abs(p.y) * 46.0) * smoothstep(1.0, 0.0, abs(p.x)) * 0.8 + exp(-abs(p.x) * 70.0) * smoothstep(0.7, 0.0, abs(p.y)) * 0.35;
		a *= smoothstep(1.0, 0.7, r);
	} else {
		vec2 p = UV * 2.0 - 1.0;
		a = exp(-dot(p, p) * 4.0) * smoothstep(1.0, 0.5, length(p)) * (0.8 + 0.2 * sin(g_time * 5.0 + v_w.x));
	}
	ALBEDO = linear(col.rgb) * a * on * haze_left(v_w);
}
"""

static var _shaders := {}


static func look() -> Dictionary:
	var base := {"hb_shop": 3, "hb_boathouse": 3, "hb_ticket": 2, "hb_suds": 3}
	var mid := {"hb_tin": 3, "hb_match": 4, "hb_bottle": 3, "hb_sponge": 3, "hb_tank": 3, "hb_net": 3, "hb_hull": 2, "hb_ports": 3, "hb_straws": 3, "hb_wrap": 3, "hb_waves": 2, "hb_coat": 2}
	var crown := {"hb_crown_brolly": 3, "hb_crown_bottle": 3, "hb_crown_milk": 3, "hb_crown_mast": 3, "hb_crown_glove": 2, "hb_crown_boat": 3, "hb_crown_duck": 1, "hb_sign": 1}
	return {
		"set": "harbour",
		"airy": ["hb_net"],                # not for the far towers: one can look through them
		"pops": ["hb_buoy", "hb_cork", "hb_reeds", "hb_lily", "hb_moor", "hb_post", "hb_channel"],
		"movers": ["hb_freighter", "hb_sardine", "hb_tug", "hb_gull"],
		"water": {"deep": Color("#0a2a3c"), "shallow": Color("#2f9fa6"), "wrap": Color("#a6e6e2")},
		"lanes": [
			{"kind": "deck", "z": -20.0, "y": QUAY, "names": ["hb_deck_a", "hb_deck_b", "hb_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.8, "gap": [11.0, 38.0], "names": {"hb_buoy": 4, "hb_lily": 3, "hb_reeds": 2, "hb_moor": 2, "hb_post": 2, "hb_cork": 2, "hb_channel": 1}, "margin": 10.0},
			{"kind": "towers", "z": -34.0, "y": QUAY, "s": 1.0, "gap": [16.0, 62.0], "floors": [0, 3], "tall": 0.35, "base": base, "mid": mid, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [12.0, 76.0], "floors": [3, 7], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [6.0, 90.0], "floors": [4, 9], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 320.0},
		],
		"marks": [
			{"kind": "pod", "x": 0.0, "reach": 1e7},                       # looks after every whale, invited or not
			{"kind": "quay", "x": 0.0, "reach": 1e7},                      # lamps, crates, soup: whatever stands about up there
			{"kind": "banks", "x": 0.0, "reach": 1e7},                     # fog on the water
			{"kind": "miles", "x": 0.0, "reach": 1e7},                     # numbered floats, because there is no street to put signs on
			{"kind": "scope", "x": 172.0, "z": -8.0},
			{"kind": "swarm", "x": 318.0, "n": 4, "reach": 90.0},
			{"kind": "keeper", "x": 640.0, "z": -27.0},
			{"kind": "shoal", "x": 880.0, "z": -7.0},
			{"kind": "wreck", "x": 1124.0, "z": -12.4},
			{"kind": "crane", "x": 1610.0, "z": -19.6},
			{"kind": "flags", "x": 2160.0, "z": -10.5},
			{"kind": "liner", "x": 2440.0, "z": -61.0, "reach": 260.0},
			{"kind": "plug", "x": 3130.0, "z": -9.0},
			{"kind": "swarm", "x": 3700.0, "n": 5, "reach": 90.0},
			{"kind": "crane", "x": 4620.0, "z": -19.6},
			{"kind": "shoal", "x": 5130.0, "z": -7.0},
			{"kind": "wreck", "x": 6240.0, "z": -12.4},
			{"kind": "keeper", "x": 7180.0, "z": -27.0},
			{"kind": "flags", "x": 7620.0, "z": -10.5},
			{"kind": "swarm", "x": 8190.0, "n": 6, "reach": 90.0},
			{"kind": "liner", "x": 8520.0, "z": -61.0, "reach": 260.0},
		],
		"traffic": [
			{"prop": "hb_tug", "z": -7.1, "n": 2, "speed": [4.4, 4.4], "road": true},
			{"prop": "hb_sardine", "z": -10.3, "n": 2, "speed": [3.1, 3.1], "road": true},
			{"prop": "hb_freighter", "z": -14.0, "n": 2, "speed": [2.1, 2.1], "road": true},
			{"prop": "hb_gull", "z": -9.0, "y": 13.0, "spread": 26.0, "n": 6, "speed": [4.0, 8.0], "bob": 1.0},
		],
		"zones": [
			{"at": 0.0, "top": Color("#160f50"), "mid": Color("#1f6394"), "low": Color("#6fe0d4"), "cloud": Color(0.15, 0.32, 0.54, 0.42), "stars": 0.6,
				"key": Color("#ffeed6"), "key_m": 2.0, "amb": Color("#4f68cc"), "amb_m": 0.41, "street": Color("#20c8d8"), "street_m": 0.34,
				"fog": Color("#13265a"), "fog_a": 0.95, "fog2": Color("#1a6080"), "fog_h": 17.0, "fog_start": 14.0, "fog_range": 325.0, "neon": 1.16},
			{"at": 0.5, "top": Color("#170c52"), "mid": Color("#3354b0"), "low": Color("#86d8f0"), "cloud": Color(0.24, 0.26, 0.62, 0.42), "stars": 0.8,
				"key": Color("#fbeeff"), "key_m": 1.85, "amb": Color("#5a62d6"), "amb_m": 0.42, "street": Color("#35a7df"), "street_m": 0.38,
				"fog": Color("#171c58"), "fog_a": 0.95, "fog2": Color("#24508e"), "fog_h": 20.0, "fog_start": 14.0, "fog_range": 305.0, "neon": 1.20},
			{"at": 1.0, "top": Color("#14083f"), "mid": Color("#3a2a90"), "low": Color("#8f7cf0"), "cloud": Color(0.28, 0.18, 0.55, 0.45), "stars": 1.0,
				"key": Color("#f2e8ff"), "key_m": 1.70, "amb": Color("#6a60e0"), "amb_m": 0.44, "street": Color("#7a5bff"), "street_m": 0.46,
				"fog": Color("#160f48"), "fog_a": 0.95, "fog2": Color("#40348a"), "fog_h": 24.0, "fog_start": 14.0, "fog_range": 290.0, "neon": 1.26},
		],
	}


func clear() -> Dictionary:
	return {"gate": [-40.0, 90.0], "keeper": [-34.0, 36.0], "lighthouse": [-18.0, 18.0], "crane": [-26.0, 34.0], "wreck": [-24.0, 24.0], "whale": [-30.0, 16.0],
		"flags": [-32.0, 32.0], "torii": [-9.0, 9.0], "plug": [-12.0, 12.0], "scope": [-9.0, 9.0], "shoal": [-14.0, 18.0]}


func setup(l: Landmarks) -> void:
	super.setup(l)
	stage.sky.set_shader_parameter("lamp", 0.45)                     # moonlight tonight: the big lamp keeps out of the sky


# --- helpers ------------------------------------------------------------------------------------------------------------------

## How high the water stands here, now.
func tide(x: float) -> float:
	return lm.gen.terrain.height(x, Stage.now)


## The clock the specials are kept by.
func clock() -> float:
	return lm.session.clock if lm.session else Stage.now


func splash(x: float, z: float, strength := 1.0) -> void:
	if stage.water:
		stage.water.splash(x, z, strength)


## Let the sea know where a set piece is, so it can be seen in it.
func mirror(key: Variant, id: String, at: Vector3, s := 1.0, lit := 1.0) -> void:
	if stage.water and kit.meshes.has(id):
		stage.water.reflect(key, kit.meshes[id], at, s, lit)


## Drops: scraps of cellophane, a few of them bright.
func spray(at: Vector3, n: int, power: float, wide := 0.9) -> void:
	for i in fx.many(n):
		var v := fx.dir(wide, PI * 0.5) * fx.r(power * 0.4, power)
		if i % 3:
			fx.put(Fx.SCRAP, at + Vector3(fx.r(-1, 1), 0, fx.r(-0.5, 1.5)), v, fx.r(0.16, 0.42), fx.r(0.8, 1.6), [Color("bfeff0"), Color("7fd6dc"), Color("e9fbff")][i % 3], 0.35, 12.0, 0.8, fx.r(-6, 6), 0.0, fx.r(0.1, 0.5))
		else:
			fx.put(Fx.SPARK, at + Vector3(fx.r(-0.6, 0.6), 0, 0.5), v * 1.1, fx.r(0.10, 0.22), fx.r(0.5, 1.0), Color("9ff6ff"), 1.0, 12.0, 0.8)


static func _shader(code: String) -> Shader:
	if not _shaders.has(code):
		var s := Shader.new()
		s.code = code
		_shaders[code] = s
	return _shaders[code]


## Everything this district draws with shaders of its own. Whoever opens the box shows them once behind the curtain,
## so that no browser has to translate them in the middle of a throw.
func shaders() -> Array:
	return [_shader(PLUME), _shader(MIST), _shader(BANK), _shader(LIGHT)]


func card(parent: Node3D, called: String, code: String, size: Vector2, middle: Vector3, prio: int, params := {}) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = size
	q.center_offset = middle
	n.mesh = q
	var m := ShaderMaterial.new()
	m.shader = _shader(code)
	m.render_priority = prio
	for k: String in params:
		m.set_shader_parameter(k, params[k])
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.name = called
	parent.add_child(n)
	return n


## Fog between this one and the houses behind.
func mist(parent: Node3D, at: Vector3, size: Vector2, thick := 0.6) -> void:
	card(parent, "Mist", MIST, size, at, 12, {"thick": thick})


# --- the whale ------------------------------------------------------------------------------------------------------------------

## Holds the place open: no buoys where it comes up.
func make_whale(_a: Landmarks.Actor) -> Node3D:
	return Node3D.new()


func play_whale(_a: Landmarks.Actor, _dt: float) -> void:
	pass


## Every whale there is, those the letter calls included: whichever special has a "t0" gets a body.
func make_pod(_a: Landmarks.Actor) -> Node3D:
	if not kit.has("hc_whale"):
		return null
	var n := Node3D.new()
	for i in 3:                                                          # drawn once as specks, so that no flight ever waits for a shader
		card(n, "Speck%d" % i, [PLUME, MIST, LIGHT][i], Vector2(0.02, 0.02), Vector3(0, 0, -30.0), 12)
	n.set_meta("react", func(e: Dictionary, _act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"whale":
			fx.burst(Vector3(e.x, e.y, 0.3), Color("27efd9"), 18, 14.0))
	return n


func play_pod(a: Landmarks.Actor, dt: float) -> void:
	var up := {}
	for s: Dictionary in lm.gen.specials:
		if s.kind != &"whale" or not s.has("t0"):
			continue
		var age: float = clock() - float(s.t0)
		if age < 0.0 or age > 7.4 or absf(float(s.x) - stage.view.x) > stage.half_width_at(-5.0) + 40.0:
			continue
		var called := "W%d" % int(float(s.x) * 10.0)
		up[called] = true
		var w := a.node.get_node_or_null(called) as Node3D
		if w == null:
			w = _whale(called)
			a.node.add_child(w)
		_breathe(w, float(s.x), age, dt)
	for c: Node3D in a.node.get_children():
		if String(c.name).begins_with("Speck") and int(c.get_meta("shown", 0)) < 3:
			c.set_meta("shown", int(c.get_meta("shown", 0)) + 1)
			c.position = Vector3(stage.view.x, stage.view.y, 0.0)
		elif not up.has(String(c.name)):
			c.queue_free()


func _whale(called: String) -> Node3D:
	var n := Node3D.new()
	n.name = called
	var wet := kit.own({"lift": 0.30})                                                   # the water throws light back at it
	var body := kit.piece("hc_whale", false, wet)
	body.name = "Body"
	n.add_child(body)
	for q: Array in [["hc_whale_fluke", "Fluke", Vector3(-14.4, 0.0, 0.0)], ["hc_whale_fin", "Fin", Vector3(2.6, -1.4, 3.7)]]:
		var part := kit.piece(q[0], false, wet)
		part.name = q[1]
		part.position = q[2]
		body.add_child(part)
	card(n, "Plume", PLUME, Vector2(15.0, 30.0), Vector3(0, 15.0, 0), 36)
	return n


## age: 0 the sea bulges, 1.1 it breathes out, 4.6 it has had enough, 7 it is gone.
func _breathe(w: Node3D, x: float, age: float, _dt: float) -> void:
	var t := Stage.now
	var body := w.get_node("Body") as Node3D
	var rise := 1.0 - pow(1.0 - clampf(age / 1.15, 0.0, 1.0), 2.6)
	var dive := clampf((age - 4.5) / 2.6, 0.0, 1.0)
	var d2 := dive * dive
	var y := lerpf(-10.5, 1.9, rise) + 0.18 * sin(t * 2.2) - 22.0 * d2 * (0.55 + 0.45 * dive)
	body.rotation.z = 0.05 + 0.30 * (1.0 - rise) + 0.03 * sin(t * 1.4) - 0.66 * smoothstep(0.0, 0.6, dive)
	body.rotation.x = 0.05 * sin(t * 1.1)
	body.position = Vector3(0, y, 0)
	w.position = Vector3(x, tide(x) * 0.7, -5.0)
	(body.get_node("Fluke") as Node3D).rotation.z = 0.34 * sin(t * 2.1 - 0.8) * (1.0 - dive) + 0.45 * smoothstep(0.1, 0.6, dive)
	(body.get_node("Fin") as Node3D).rotation.z = 0.35 * sin(t * 2.6) - 0.15
	var plume := w.get_node("Plume") as MeshInstance3D
	var on := clampf((age - 1.02) / 0.42, 0.0, 1.0)
	var off := clampf((age - 4.45) / 0.55, 0.0, 1.0)
	var m := plume.material_override as ShaderMaterial
	plume.visible = on > 0.0 and off < 1.0
	plume.position = Vector3(0, y + 4.0, 0.6)
	m.set_shader_parameter("up", 27.0 * (1.0 - pow(1.0 - on, 2.0)) * (1.0 + 0.03 * sin(t * 9.0)))
	m.set_shader_parameter("foot", 30.0 * off * off)
	mirror(w.name, "hc_whale", Vector3(x, y, -5.0))
	# water coming off it
	var beat := int(t * 12.0)
	if beat != int(w.get_meta("beat", -1)):
		w.set_meta("beat", beat)
		if age < 1.3:
			spray(Vector3(x + fx.r(-13.0, 9.0), 0.4, -1.4), 3, 9.0 + 6.0 * rise)
			if beat % 3 == 0:
				splash(x + fx.r(-12.0, 9.0), -1.2, 1.5)
		elif age < 4.7:
			var side := -1.0 if beat % 2 else 1.0
			fx.put(Fx.SCRAP, Vector3(x + side * fx.r(1.0, 3.0), y + fx.r(20.0, 26.0), 0.5), Vector3(side * fx.r(2.0, 6.0), fx.r(1.0, 5.0), fx.r(0.0, 2.0)), fx.r(0.18, 0.45), 2.4, Color("c8f6f6"), 0.4, 9.0, 0.9, fx.r(-5, 5), 0.0, 0.6)
			fx.put(Fx.SPARK, Vector3(x + fx.r(-1.5, 1.5), y + fx.r(5.0, 22.0), 0.6), Vector3(fx.r(-1, 1), 22.0, 0), fx.r(0.10, 0.2), 0.6, Color("9ff6ff"), 1.0)
			if beat % 9 == 0:
				splash(x + side * fx.r(3.0, 6.0), -0.5, 0.8)
		elif dive > 0.1 and dive < 0.85:
			spray(Vector3(x + lerpf(6.0, -12.0, dive), 0.3, -1.4), 3, 8.0)
			if beat % 4 == 0:
				splash(x + lerpf(6.0, -12.0, dive), -1.2, 1.3)


# --- seven gates ----------------------------------------------------------------------------------------------------------------

## Turned so that we can look through. As many lamps as it has a number; they and its tubes light up when it is threaded.
func make_torii(a: Landmarks.Actor) -> Node3D:
	if not kit.has("hc_torii"):
		return null
	var n := Node3D.new()
	hang(n, "hc_torii", "Dark")
	hang(n, "hc_torii_lit", "Lit").visible = false
	var no := int(a.data.get("n", 0))
	for i in 7:
		var x := (i - 3) * 1.05
		hang(n, "hc_lamp" if i <= no else "hc_lamp_off", "Lamp%d" % i, Vector3(x, 10.10 + 0.95 * pow(absf(x) / 6.6, 2.4), 0.1))
	n.rotation.y = deg_to_rad(-50.0)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"torii" and absf(float(e.x) - act.x) < 0.6:
			lm.now(act)["lit"] = Stage.now
			fx.burst(Vector3(act.x, tide(act.x) + 9.5, 0.4), Color("ff6a55"), 14, 13.0)
			splash(act.x, 0.0, 1.0)
		elif e.kind == &"special" and e.what == &"torii" and int(act.data.get("n", 0)) == 6:
			fx.burst(Vector3(e.x, e.y, 0.3), Color("27efd9"), 18, 14.0))
	return n


func play_torii(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var s := lm.now(a)
	var lit := s.has("lit")
	var n := a.node
	(n.get_node("Lit") as Node3D).visible = lit
	(n.get_node("Dark") as Node3D).visible = not lit
	var hop := 0.0
	if lit:
		var u: float = t - float(s.lit)
		hop = exp(-u * 3.0) * sin(u * 16.0) * 0.5
	n.position = Vector3(a.x, tide(a.x) + hop, -0.75)             # its near foot stays inside the aquarium
	n.rotation.z = 0.02 * sin(t * 0.9 + a.x)
	mirror(["torii", a.x], "hc_torii_lit" if lit else "hc_torii", Vector3(a.x, tide(a.x), -0.9))


# --- the lighthouse -----------------------------------------------------------------------------------------------------------------

const LAMP_Y := 39.2


func make_lighthouse(a: Landmarks.Actor) -> Node3D:
	var n := box("hc_light", true)
	if n == null:
		return null
	n.position = Vector3(a.x, 0.0, -15.6)
	mist(n, Vector3(0, 24.0, -34.0), Vector2(120, 90), 0.60)
	var turn := Node3D.new()
	turn.name = "Turn"
	turn.position = Vector3(0, LAMP_Y, -1.0)
	n.add_child(turn)
	card(turn, "East", LIGHT, Vector2(170.0, 30.0), Vector3(86.5, 0, 0), 34, {"kind": 0})
	var w := card(turn, "West", LIGHT, Vector2(170.0, 30.0), Vector3(86.5, 0, 0), 34, {"kind": 0})
	w.rotation.y = PI
	card(n, "Flash", LIGHT, Vector2(64.0, 64.0), Vector3(0, LAMP_Y, 4.0), 35, {"kind": 1})
	return n


func play_lighthouse(a: Landmarks.Actor, _dt: float) -> void:
	var phi := Stage.now * 0.95
	var turn := a.node.get_node("Turn") as Node3D
	turn.rotation = Vector3(0.0, -phi, 0.0)
	var built := smoothstep(0.0, 1.0, (stage.front - a.x - 40.0) / 30.0)
	for i in 2:
		var c := turn.get_child(i) as MeshInstance3D
		var f := phi + PI * i                                     # where this arm points: 0 to the right, PI/2 at the audience
		var toward := sin(f)
		(c.material_override as ShaderMaterial).set_shader_parameter("on", built * (0.52 + 0.30 * toward) * smoothstep(0.02, 0.45, absf(cos(f))))
	(a.node.get_node("Flash") as MeshInstance3D).visible = built > 0.0
	((a.node.get_node("Flash") as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("on", built * (0.16 + 0.95 * pow(absf(sin(phi)), 26.0)))
	mirror("light", "hc_light", Vector3(a.x, 0.0, -13.4))


# --- the harbour master -----------------------------------------------------------------------------------------------------------------

## Lives in a washing-up bottle. Waves every ship in personally, and has a salute for the post.
func make_keeper(a: Landmarks.Actor) -> Node3D:
	var n := box("hc_crab", true)
	if n == null:
		return null
	n.position = Vector3(a.x, QUAY, float(a.data.get("z", -27.0)))
	mist(n, Vector3(0, 24.0, -24.0), Vector2(150, 96), 0.72)
	for side in 2:
		hang(n, "hc_crab_stalk", "Eye%d" % side, Vector3(-7.4 if side else 7.4, 15.4, 1.0), true)
		hang(n, "hc_crab_arm", "Arm%d" % side, Vector3.ZERO, true)
		var fore := hang(n, "hc_crab_fore", "Fore%d" % side, Vector3.ZERO, true)
		hang(fore, "hc_smile", "Smile", Vector3(17.4, 0, 0.46), true)
	hang(n, "hc_crab_hat", "Hat", Vector3(0, 17.0, 0.6), true)
	return n


func play_keeper(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	var dx := clampf((p.x - a.x) / 46.0, -1.0, 1.0)
	var dy := clampf((p.y - 26.0) / 40.0, -1.0, 1.0)
	var breath := sin(t * 1.3)
	n.position.y = QUAY + 0.25 * breath
	n.rotation.z = 0.012 * sin(t * 0.7)
	for side in 2:
		var e := n.get_node("Eye%d" % side) as Node3D
		var away := -1.0 if side else 1.0
		e.rotation = Vector3(-dy * 0.35, dx * 0.55, -away * 0.16 - dx * 0.24 + 0.05 * sin(t * 1.7 + side * 2.0))
		e.scale = Vector3(1.0, 1.0 + 0.10 * dy + 0.03 * sin(t * 2.1 + side), 1.0)
	var hat := n.get_node("Hat") as Node3D
	var close := smoothstep(0.15, 0.6, near(a, 62.0))
	hat.position.y = 17.0 + 0.25 * sin(t * 1.3 - 0.6) + 1.1 * close * maxf(sin(t * 6.0), 0.0) * 0.4
	hat.rotation.z = 0.05 + 0.03 * sin(t * 0.9)
	# signals: both bats on the beat, the way you would talk to a ship that is a little deaf
	var u := fposmod(t * 0.36, 1.0)
	var k := smoothstep(0.0, 0.22, u) - smoothstep(0.5, 0.72, u)
	var left := Vector2(-31.0, 9.0).lerp(Vector2(-26.0, 36.0), k)
	var right := Vector2(31.0, 34.0).lerp(Vector2(35.0, 10.0), k)
	# and the salute
	var brim := Vector2(11.5, 22.5 + 0.5 * sin(t * 7.0))
	right = right.lerp(brim, close)
	left = left.lerp(Vector2(-29.0 + 5.0 * sin(t * 4.6), 33.0 + 1.5 * cos(t * 4.6)), close)
	reach_for(n, 0, Vector2(11.4, 12.4), right, 1.0 - 2.0 * close, 16.0, 17.0, 5.2)
	reach_for(n, 1, Vector2(-11.4, 12.4), left, -1.0, 16.0, 17.0, 5.2)
	for side in 2:
		var fore := n.get_node("Fore%d" % side) as Node3D
		(fore.get_node("Smile") as Node3D).rotation.z = 0.16 * sin(t * 2.3 + side) - fore.rotation.z
	mirror(["keeper", a.x], "hc_crab", Vector3(a.x, QUAY, -22.0))


# --- weather -------------------------------------------------------------------------------------------------------------------------

func air_source(kind: StringName, _half: float) -> Node3D:
	match kind:
		&"rain":
			var n := box("hc_cloud")
			if n:
				card(n, "Wet", LIGHT, Vector2(30.0, 13.0), Vector3(0, -3.0, 2.0), 33, {"kind": 2, "col": Color("#3fd6e0")})
			return n
		&"thermal":
			var n := box("hc_heater")
			if n:
				card(n, "Hot", LIGHT, Vector2(34.0, 9.0), Vector3(0, 0.6, 3.2), 33, {"kind": 2, "col": Color("#ff5a2c")})
			return n
	return null


func play_air_source(kind: StringName, node: Node3D, on: float, _dt: float) -> void:
	var t := Stage.now
	match kind:
		&"rain":
			node.rotation.z = 0.02 * sin(t * 0.8)
			node.position.x = 0.6 * sin(t * 0.5)
			((node.get_node("Wet") as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("on", 0.35 * on)
		&"thermal":
			var x := (node.get_parent() as Node3D).position.x
			node.position.y = tide(x)
			node.rotation.z = 0.035 * sin(t * 1.2)
			((node.get_node("Hot") as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("on", 0.55 * on)
			mirror(["hot", x], "hc_heater", Vector3(x, tide(x), -4.0), 1.0, 0.5 + 0.5 * on)


# --- on the quay ------------------------------------------------------------------------------------------------------------------------

const JOINT := 24.0                    ## where one length of quay ends and the next begins there is always solid ground
const THINGS := ["hb_q_lamp", "hb_q_hoist", "hb_q_stack", "hb_q_soup", "hb_q_lamp", "hb_q_fisher", "hb_q_post", ""]

func make_quay(_a: Landmarks.Actor) -> Node3D:
	if stage.water:
		stage.water.furnish(things)
	return Node3D.new()


func play_quay(a: Landmarks.Actor, _dt: float) -> void:
	var hw := stage.half_width_at(-18.0) + 6.0
	var seen := Vector2i(floori((stage.view.x - hw) / JOINT), ceili((stage.view.x + hw) / JOINT))
	if a.node.get_meta("seen", Vector2i(1, 0)) == seen:
		return
	a.node.set_meta("seen", seen)
	for c in a.node.get_children():
		var k: int = c.get_meta("k")
		if k < seen.x or k > seen.y:
			c.queue_free()
	var main := SetKit.get_set(String(stage.look.set))
	for t: Array in things(seen.x * JOINT - 1.0, seen.y * JOINT + 1.0):
		var k := roundi((t[2] as Vector3).x / JOINT)
		if a.node.has_node("Q%d" % k):
			continue
		var n := main.piece(t[0], true)
		n.name = "Q%d" % k
		n.set_meta("k", k)
		n.position = t[2]
		a.node.add_child(n)


## What there is between two places: [name, mesh, where]. Shuffled like cards, so the same thing is never close to itself.
func things(x0: float, x1: float) -> Array:
	var out := []
	var main := SetKit.get_set(String(stage.look.set))
	for k in range(ceili(x0 / JOINT), floori(x1 / JOINT) + 1):
		var r := RandomNumberGenerator.new()
		r.seed = hash([stage.city.seed_, "quay", floori(k / 8.0)])
		var pack: Array = THINGS.duplicate()
		for i in range(7, 0, -1):
			var j := r.randi_range(0, i)
			var h: String = pack[i]
			pack[i] = pack[j]
			pack[j] = h
		var id: String = pack[posmod(k, 8)]
		var x := k * JOINT
		if id != "" and main.has(id) and x < lm.gen.length - 30.0 and not stage.city.clear.any(func(c: Vector2) -> bool: return x > c.x - 3.0 and x < c.y + 3.0):
			out.append([id, main.meshes[id], Vector3(x + r.randf_range(-0.3, 0.3), QUAY, 3.0 - 20.0)])
	return out


# --- fog on the water -------------------------------------------------------------------------------------------------------------------

func make_banks(_a: Landmarks.Actor) -> Node3D:
	var n := Node3D.new()
	# depth, how tall, how thick, which one, does it hover
	for b: Array in [[-60.0, 15.0, 0.36, 3.7, 1.0], [-128.0, 40.0, 0.62, 11.3, 1.0], [-424.0, 46.0, 0.96, 23.1, 0.0]]:
		var tall := float(b[1]) + 4.0                                                          # its foot stands in the sea, so no gap shows at the horizon
		var c := card(n, "Bank", BANK, Vector2(1.0, tall), Vector3(0, tall * 0.5 - 4.0, 0), 11, {"tall": b[1], "thick": b[2], "seed": b[3], "hover": b[4]})
		c.position.z = b[0]
	return n


func play_banks(a: Landmarks.Actor, _dt: float) -> void:
	for c: MeshInstance3D in a.node.get_children():
		c.position.x = stage.view.x
		c.scale.x = stage.half_width_at(c.position.z) * 2.0 + 8.0


# --- how far already --------------------------------------------------------------------------------------------------------------------

func make_miles(_a: Landmarks.Actor) -> Node3D:
	if not kit.has("hc_mile"):
		return null
	var n := Node3D.new()
	for i in 10:
		var b := hang(n, "hc_mile", "M%d" % i)
		var l := Label3D.new()
		l.name = "No"
		l.font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
		l.font_size = 96
		l.pixel_size = 0.0120
		l.outline_size = 0
		l.modulate = Color(0.95, 0.93, 0.85)
		l.position = Vector3(0, 2.44, 0.31)
		l.render_priority = 12
		b.add_child(l)
	return n


## One every hundred metres, every fifty when we are close. They keep away from whoever needs the room.
func play_miles(a: Landmarks.Actor, _dt: float) -> void:
	var z := -2.5
	var hw := stage.half_width_at(z)
	var step := 50.0 if hw < 52.0 else 100.0
	var first := ceili((stage.view.x - hw - 4.0) / step) * step
	var k := clampf(hw / 34.0, 1.0, 1.9)
	for i in a.node.get_child_count():
		var b := a.node.get_child(i) as Node3D
		var x := first + i * step
		var up := smoothstep(x + 4.0, x + 16.0, stage.front)
		b.visible = x > 1.0 and x < lm.gen.length - 30.0 and x < stage.view.x + hw + 4.0 and up > 0.0 and not _taken(x)
		if not b.visible:
			continue
		var l := b.get_node("No") as Label3D
		var txt := Ui.num(int(x))
		if l.text != txt:
			l.text = txt
		b.position = Vector3(x, tide(x) - 2.0 * (1.0 - up), z)
		b.scale = Vector3.ONE * k
		b.rotation.z = lm.gen.terrain.height(x + 1.0, Stage.now) * 0.25 - lm.gen.terrain.height(x - 1.0, Stage.now) * 0.25
		mirror(["mile", i], "hc_mile", b.position, k)


func _taken(x: float) -> bool:
	for s: Dictionary in lm.gen.specials:
		var d := absf(float(s.x) - x)
		if (s.kind == &"torii" and d < 7.0) or (s.kind == &"whale" and s.has("t0") and d < 16.0):
			return true
	return false


# --- scenery --------------------------------------------------------------------------------------------------------------------------

## Umbrellas that did not come down again.
func make_swarm(a: Landmarks.Actor) -> Node3D:
	if not kit.has("hc_jelly"):
		return null
	var n := Node3D.new()
	for i in int(a.data.get("n", 4)):
		var b := hang(n, "hc_jelly", "J%d" % i)
		b.scale = Vector3.ONE * [1.0, 0.62, 0.8, 1.25, 0.55, 0.9][i % 6]
	return n


func play_swarm(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	for i in a.node.get_child_count():
		var b := a.node.get_child(i) as Node3D
		var s: float = [1.0, 0.62, 0.8, 1.25, 0.55, 0.9][i % 6]
		var beat := fposmod(t * 0.42 + i * 0.37, 1.0)
		var squeeze := exp(-beat * 5.0) * smoothstep(0.0, 0.08, beat)                       # a stroke, then they glide
		var y: float = [31.0, 21.0, 43.0, 52.0, 30.0, 24.0][i % 6]
		var z: float = [-13.0, -10.5, -24.0, -58.0, -11.5, -26.0][i % 6]
		b.position = Vector3(a.x + [-6.0, 20.0, 34.0, 4.0, 46.0, -34.0][i % 6] + 2.5 * sin(t * 0.23 + i * 1.9), y + 1.6 * sin((t * 0.42 + i * 0.37) * TAU - 1.9) + 1.2 * sin(t * 0.31 + i), z)
		b.rotation = Vector3(0.10 * sin(t * 0.5 + i), t * 0.12 + i, 0.16 * sin(t * 0.37 + i * 2.0))
		b.scale = Vector3(s * (1.0 - 0.16 * squeeze), s * (1.0 + 0.18 * squeeze), s * (1.0 - 0.16 * squeeze))


## Somebody is watching, from below. Shy.
func make_scope(a: Landmarks.Actor) -> Node3D:
	return box("hc_scope")


func play_scope(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var dx := stage.plane_at.x - a.x
	var want := -8.0 + 9.0 * smoothstep(95.0, 60.0, absf(dx)) - 8.0 * smoothstep(16.0, 9.0, absf(dx)) * smoothstep(14.0, 8.0, stage.plane_at.y)
	var y: float = n.get_meta("y", -8.0)
	var y2 := lerpf(y, want, 1.0 - exp(-dt * 2.4))
	if (y < -4.5) != (y2 < -4.5):
		splash(a.x, float(a.data.z) + 1.0, 1.0)
		spray(Vector3(a.x, 0.2, float(a.data.z) + 1.5), 9, 6.0)
	n.set_meta("y", y2)
	n.position = Vector3(a.x + 1.5 * sin(t * 0.3), tide(a.x) * 0.6 + y2, float(a.data.z))
	n.rotation.y = lerp_angle(n.rotation.y, atan2(dx, 26.0), 1.0 - exp(-dt * 3.0))
	mirror(["scope", a.x], "hc_scope", n.position)


## Seven sardines that never went into the tin.
func make_shoal(_a: Landmarks.Actor) -> Node3D:
	if not kit.has("hc_fish"):
		return null
	var n := Node3D.new()
	for i in 7:
		hang(n, "hc_fish", "F%d" % i)
	return n


func play_shoal(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	for i in a.node.get_child_count():
		var b := a.node.get_child(i) as Node3D
		var u := fposmod(t * 0.30 - i * 0.075, 1.0) / 0.42                    # in the air for less than half of it
		var z := float(a.data.z) + 1.4 * sin(i * 2.4)
		var x0 := a.x - 14.0 + 3.4 * i
		var up := 5.0 + 2.6 * sin(i * 1.7)
		var x := x0 + 11.0 * u
		var y := -1.6 + up * 4.0 * u * (1.0 - u) * 1.25
		var out := u < 1.0 and y > tide(x) - 1.2
		if out != bool(b.get_meta("out", false)):
			b.set_meta("out", out)
			splash(x, z, 0.7)
			spray(Vector3(x, 0.1, z + 0.6), 5, 6.0)
		b.visible = out
		b.position = Vector3(x, y, z)
		b.rotation.z = atan2(up * 5.0 * (1.0 - 2.0 * u), 11.0) + 0.12 * sin(t * 18.0 + i)
		if out:
			mirror(["fish", a.x, i], "hc_fish", b.position)


## The S.S. Carton the First.
func make_wreck(a: Landmarks.Actor) -> Node3D:
	var n := box("hc_wreck", true)
	if n:
		n.position = Vector3(a.x, 0.6, float(a.data.z))
	return n


func play_wreck(a: Landmarks.Actor, _dt: float) -> void:
	a.node.rotation.z = 0.012 * sin(Stage.now * 0.6)
	a.node.position.y = 0.6 + 0.12 * sin(Stage.now * 0.6 + 1.0)
	mirror(["wreck", a.x], "hc_wreck", a.node.position)


## A box goes from this pile to that pile. Then back. The pay is the same.
func make_crane(a: Landmarks.Actor) -> Node3D:
	var n := box("hc_crane", true)
	if n == null:
		return null
	n.position = Vector3(a.x, QUAY, float(a.data.z))
	mist(n, Vector3(4.0, 26.0, -30.0), Vector2(130, 90), 0.62)
	hang(n, "hc_box_b", "PileA", Vector3(-15.0, 0, 1.6), true)
	hang(n, "hc_box_b", "PileB", Vector3(21.5, 0, 1.6), true)
	hang(n, "hc_peg", "Peg", Vector3.ZERO, true)
	hang(n, "hc_box_a", "Load", Vector3.ZERO, true)
	return n


func play_crane(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now * 0.075 + a.x * 0.01
	var leg := int(floorf(t))
	var u := t - floorf(t)
	var there := leg % 2 == 0
	var go := smoothstep(0.06, 0.46, u) - smoothstep(0.56, 0.96, u)
	var x := lerpf(-15.0, 21.5, go if there else 1.0 - go)
	var peg := a.node.get_node("Peg") as Node3D
	var load_ := a.node.get_node("Load") as Node3D
	var vel := cos(clampf((u - 0.06) / 0.4, 0.0, 1.0) * PI) if u < 0.5 else 0.0
	var swing := 0.07 * sin(Stage.now * 1.5) * (0.4 + absf(vel)) * (1.0 if u < 0.5 else 0.6)
	peg.position = Vector3(x, 32.4, 0.9)
	peg.rotation.z = swing
	var held := Vector3(x, 32.4, 0.4) + Vector3(17.5 * sin(swing), -17.5 * cos(swing) - 1.8, 0.0)
	var rest := Vector3(21.5 if there else -15.0, 13.1, 0.4)
	load_.position = held if u < 0.5 else rest
	load_.rotation.z = swing if u < 0.5 else 0.0


## A line of signal flags. It says "mind the ducks".
func make_flags(a: Landmarks.Actor) -> Node3D:
	if not kit.has("hc_mast"):
		return null
	var n := Node3D.new()
	hang(n, "hc_mast", "Left", Vector3(-27.0, 0, 0), true)
	hang(n, "hc_mast", "Right", Vector3(27.0, 0, 0), true)
	hang(n, "hc_line", "Line", Vector3(0, 33.2, 0.1), true)
	for i in 11:
		hang(n, ["hc_flag_a", "hc_flag_b", "hc_flag_c"][(i * 2 + i / 4) % 3], "Flag%d" % i, Vector3.ZERO, true)
	n.position = Vector3(a.x, 0.0, float(a.data.z))
	return n


func play_flags(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	for i in 11:
		var f := a.node.get_node("Flag%d" % i) as Node3D
		var k := (i + 1) / 12.0
		var wind := sin(t * 1.9 - i * 0.7) + 0.4 * sin(t * 4.3 - i * 1.3)
		f.position = Vector3(lerpf(-27.0, 27.0, k), 32.6 - 4.0 * 5.2 * k * (1.0 - k), 0.3)
		f.rotation = Vector3(0.22 * wind - 0.10, 0.14 * sin(t * 1.3 - i), 0.06 * wind)


## A freighter on the canal behind the first row of houses.
func make_liner(a: Landmarks.Actor) -> Node3D:
	var main := SetKit.get_set(String(stage.look.set))
	if not main.has("hb_freighter"):
		return null
	var n := main.piece("hb_freighter")
	n.scale = Vector3.ONE * 3.1
	n.position = Vector3(a.x, 0.0, float(a.data.z))
	return n


func play_liner(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	a.node.position.x = a.x - 130.0 + fposmod(t * 3.4 + a.x, 260.0)
	a.node.position.y = 1.4 + 0.4 * sin(t * 0.7)
	a.node.rotation.z = 0.012 * sin(t * 0.9)


## The plug of the sea.
func make_plug(a: Landmarks.Actor) -> Node3D:
	return box("hc_plug", true)


func play_plug(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var tug := near(a, 26.0)
	a.node.position = Vector3(a.x, 1.0 + tide(a.x) * 0.6 + 0.35 * tug * maxf(sin(t * 7.0), 0.0), float(a.data.z))
	a.node.rotation.z = 0.02 * sin(t * 0.8) + 0.03 * tug * sin(t * 9.0)
	if fposmod(t, 1.6) < 0.02:
		splash(a.x, float(a.data.z) + 5.0, 0.5)
	mirror(["plug", a.x], "hc_plug", a.node.position)


# --- the way on -----------------------------------------------------------------------------------------------------------------------

## The Tide Gate: a ferry with its mouth open, and the sea in it.
func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("hc_gate"):
		return null
	var n := box("hc_gate", true)
	n.add_child(box("hc_gate_front", true))
	n.position = Vector3(a.x - 5.0, -0.05, 0.0)
	return n


func play_gate(a: Landmarks.Actor, _dt: float) -> void:
	mirror("gate", "hc_gate", Vector3(a.x - 5.0, 0.0, -13.0))
