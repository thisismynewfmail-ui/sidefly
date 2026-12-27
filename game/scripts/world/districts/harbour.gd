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

const WAKE := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// What a hull leaves behind: two folds that run off sideways, foam that hugs its side, a strip of crumpled film that closes again.
// One strip per boat, lying on the swell the boat rides on. custom: length of the hull, half its width, how fast (0..1), seed.
#include "res://shaders/scrap.gdshaderinc"
uniform sampler2DArray mat_a : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 road = vec4(0.0);
uniform vec4 road2 = vec4(0.0);
varying vec3 v_w;
varying vec2 v_p;                      // metres behind the stem, metres off the middle line
varying flat vec4 v_b;

float swell(float x) {
	return road.x * sin(x * road.y - g_time * 1.1 + road2.x) + road.z * sin(x * road.w - g_time * 1.9 + road2.y);
}

void vertex() {
	v_b = INSTANCE_CUSTOM;
	vec3 o = MODEL_MATRIX[3].xyz;
	float dir = MODEL_MATRIX[0].x;
	v_p = vec2(mix(-1.4, v_b.x + 5.0 + 17.0 * v_b.z, VERTEX.x), VERTEX.z * (v_b.y + 2.6));
	vec3 w = vec3(o.x - dir * v_p.x, 0.0, o.z + v_p.y);
	w.y = swell(w.x) + 0.05;
	v_w = w;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

void fragment() {
	float s = v_p.x;
	float t = abs(v_p.y);
	float hull = v_b.x;
	float fast = v_b.z;
	float side = v_b.y * smoothstep(-0.2, 2.2, s) * (1.0 - 0.75 * smoothstep(hull - 0.8, hull + 5.0, s));     // where the hull ends sideways
	vec2 f = vec2(v_w.x * 0.9, v_w.z * 1.7) / 5.5;
	float facet = (texture(mat_a, vec3(f, 8.0), 0.6).g - 0.918) * 18.0;                                        // the same folds the sea is made of
	float torn = noise1(s * 2.6 + v_b.w * 40.0 - g_time * 0.7) * 0.6 + noise1(s * 7.3 - g_time * 2.1 + t * 3.0) * 0.4;
	// the bow wave: a crest that leaves at an angle, and a smaller one after it
	float wide = 0.20 + 0.035 * max(s, 0.0);
	float c0 = (t - side - 0.12 - max(s, 0.0) * 0.17) / wide;
	float c1 = (t - side - 0.08 - max(s - 3.2, 0.0) * 0.15) / wide;
	float crest = exp(-c0 * c0) * exp(-max(s, 0.0) * 0.085) * smoothstep(-0.7, 0.2, s);
	crest = max(crest, 0.75 * exp(-c1 * c1) * exp(-max(s - 3.2, 0.0) * 0.10) * smoothstep(3.0, 4.0, s));
	// foam along the side, foam behind
	float hug = 0.85 * smoothstep(0.55, 0.05, t - side) * smoothstep(-0.2, 0.6, s) * smoothstep(hull + 1.0, hull - 0.4, s);
	float late = max(s - hull + 0.7, 0.0);
	float trail = smoothstep(v_b.y * 1.15, v_b.y * 0.3, t) * smoothstep(0.0, 0.7, late) * exp(-late * (0.20 - 0.11 * fast));
	float f_ = max(crest, max(hug, trail)) * (0.62 + 0.45 * fast);
	// it breaks up along the folds, the way crumpled film does
	float flake = smoothstep(0.40, 0.50, f_ + 0.17 * facet + 0.42 * (torn - 0.5));
	float a = clamp(0.42 * f_ + 0.80 * flake * smoothstep(0.02, 0.25, f_), 0.0, 0.95);
	vec3 c = (g_key.rgb * (0.46 + 0.20 * facet) + g_sky.rgb * 1.1 + g_street.rgb * 0.2) * mix(vec3(0.55, 0.92, 0.97), vec3(1.0), flake);
	ALBEDO = finish(hazed(c, v_w));
	ALPHA = a * haze_left(v_w);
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
		"movers": [],                       # who moves is in the fleet
		"water": {"deep": Color("#0a2a3c"), "shallow": Color("#2f9fa6"), "wrap": Color("#a6e6e2")},
		"lanes": [
			{"kind": "deck", "z": -20.0, "y": QUAY, "names": ["hb_deck_a", "hb_deck_b", "hb_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.8, "gap": [11.0, 38.0], "names": {"hb_buoy": 4, "hb_lily": 3, "hb_reeds": 2, "hb_moor": 2, "hb_post": 2, "hb_cork": 2, "hb_channel": 1}, "margin": 10.0},
			{"kind": "towers", "z": -34.0, "y": QUAY, "s": 1.0, "gap": [16.0, 62.0], "floors": [0, 3], "tall": 0.35, "base": base, "mid": mid, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [12.0, 76.0], "floors": [3, 7], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [6.0, 90.0], "floors": [4, 9], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 320.0},
		],
		"marks": [
			{"kind": "fleet", "x": 0.0, "reach": 1e7},                     # bow waves, tow ropes, legs: what boats need besides a hull
			{"kind": "drift", "x": 0.0, "reach": 1e7},                     # buoys, corks, lilies: they have weight, too
			{"kind": "pod", "x": 0.0, "reach": 1e7},                       # looks after every whale, invited or not
			{"kind": "quay", "x": 0.0, "reach": 1e7},                      # lamps, crates, soup: whatever stands about up there
			{"kind": "banks", "x": 0.0, "reach": 1e7},                     # fog on the water
			{"kind": "miles", "x": 0.0, "reach": 1e7},                     # numbered floats, because there is no street to put signs on
			# nothing but boats between z = -7.3 and -15.3: whatever stands in the sea stands on this side of the fairway or against the quay
			{"kind": "scope", "x": 172.0, "z": -4.8},
			{"kind": "swarm", "x": 318.0, "n": 4, "reach": 90.0},
			{"kind": "keeper", "x": 640.0, "z": -27.0},
			{"kind": "shoal", "x": 880.0, "z": -5.0},
			{"kind": "wreck", "x": 1124.0, "z": -16.12},
			{"kind": "crane", "x": 1610.0, "z": -19.6},
			{"kind": "flags", "x": 2160.0, "z": -5.7},
			{"kind": "liner", "x": 2440.0, "z": -61.0, "reach": 260.0},
			{"kind": "plug", "x": 3130.0, "z": -4.1},
			{"kind": "swarm", "x": 3700.0, "n": 5, "reach": 90.0},
			{"kind": "crane", "x": 4620.0, "z": -19.6},
			{"kind": "shoal", "x": 5130.0, "z": -5.0},
			{"kind": "wreck", "x": 6240.0, "z": -16.12},
			{"kind": "keeper", "x": 7180.0, "z": -27.0},
			{"kind": "flags", "x": 7620.0, "z": -5.7},
			{"kind": "swarm", "x": 8190.0, "n": 6, "reach": 90.0},
			{"kind": "liner", "x": 8520.0, "z": -61.0, "reach": 260.0},
		],
		"road": [
			{"z": -7.7, "dir": 1, "speed": [2.3, 2.7], "n": 3, "mix": {"tug+eggs": 1, "duck": 1, "letter": 1}, "gap": 6.0, "water": true},      # those with time
			{"z": -10.25, "dir": 1, "speed": [8.6, 10.4], "n": 1, "mix": {"tin": 1}, "gap": 9.0, "water": true},                                     # those without
			{"z": -12.65, "dir": -1, "speed": [2.6, 3.4], "n": 3, "mix": {"ferry": 1, "teapot": 1, "freighter": 1}, "gap": 9.0, "water": true},      # the line service
			{"z": -10.0, "dir": 1, "speed": [5.0, 8.0], "n": 5, "mix": {"gull": 3, "thief": 1}, "air": true, "y": 9.0, "spread": 26.0, "bob": 1.5},
			{"z": -13.0, "dir": -1, "speed": [1.4, 2.0], "n": 1, "mix": {"glove": 1}, "air": true, "y": 17.0, "spread": 12.0, "bob": 1.1},
		],
		"smoke": Color("dfeef2"),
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


## Everything that floats is a rig without an engine: the same springs, the same swell the letter lands on. Ask for it every frame.
## half: how far from its middle the water carries it, high: how tall it is, hz and damp: how it bobs, cg: where its weight sits
## (below 0 it rights itself like a tumbler).
func adrift(key: Variant, x: float, half: float, high: float, hz: float, damp: float, dt: float, cg := 0.4) -> Rig:
	var q: Array = _adrift.get(key, [])
	if q.is_empty() or absf((q[0] as Rig).x - x) > 3.0:
		q = [Rig.new({"axles": [[-half, 0.0], [half, 0.0]], "floats": true, "nose": half * 1.2, "tail": -half * 1.2, "high": high,
			"hz": hz, "damp": damp, "cg": cg, "parts": []}, fposmod(x * 0.137, 1.0)), 0]
		(q[0] as Rig).settle(x, tide)
		_adrift[key] = q
	q[1] = Engine.get_process_frames()
	(q[0] as Rig).ride(dt, x, 0.0, 0.0, tide)
	return q[0]

var _adrift := {}


## Something fell in at x, or came up: whatever swims near it is lifted and tipped away.
func rock(x: float, reach: float, power: float) -> void:
	var all: Array[Rig] = []
	for q: Array in _adrift.values():
		all.append(q[0])
	for l in stage.traffic.lanes:
		if l.water:
			for u in l.units:
				if u.shown:
					all.append_array(u.rigs)
	for g in all:
		var d := g.x - x
		if absf(d) < reach:
			var k := power * pow(1.0 - absf(d) / reach, 1.5)
			g.shove(k, -signf(d) * k * 0.22)


## A rope, a cable, a wire: thick strokes through points.
func cord(points: PackedVector3Array, thick := 1.0, col := Color.WHITE) -> void:
	if not is_instance_valid(_fleet):
		return
	for i in points.size() - 1:
		var d := points[i + 1] - points[i]
		var l := d.length()
		if l > 0.001:
			var side := Vector3.BACK.cross(d).normalized() if absf(d.z) < l * 0.98 else Vector3.UP     # their front towards us
			_fleet.put("hv_cord", Transform3D(Basis(d, side * thick, d.cross(side).normalized() * thick), points[i]), 0.0, col)


## The clock the specials are kept by.
func clock() -> float:
	return lm.session.clock if lm.session else Stage.now


func splash(x: float, z: float, strength := 1.0) -> void:
	if stage.water:
		stage.water.splash(x, z, strength)


## The same mesh without the triangles whose middle is where nobody wants them.
static func without(m: Mesh, called: String, gone: Callable) -> Mesh:
	if not _cut.has(called):
		var arr := m.surface_get_arrays(0)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
		var keep := PackedInt32Array()
		for i in range(0, ix.size(), 3):
			if not gone.call((v[ix[i]] + v[ix[i + 1]] + v[ix[i + 2]]) / 3.0):
				keep.append_array([ix[i], ix[i + 1], ix[i + 2]])
		# corners nobody uses any more would still count for its size
		var at := {}
		var order := PackedInt32Array()
		for i in keep.size():
			if not at.has(keep[i]):
				at[keep[i]] = order.size()
				order.append(keep[i])
			keep[i] = at[keep[i]]
		for k in Mesh.ARRAY_MAX:
			if k != Mesh.ARRAY_INDEX and arr[k] != null:
				var per: int = len(arr[k]) / v.size()
				var few: Variant = arr[k].duplicate()
				few.resize(order.size() * per)
				for i in order.size():
					for q in per:
						few[i * per + q] = arr[k][order[i] * per + q]
				arr[k] = few
		arr[Mesh.ARRAY_INDEX] = keep
		var b := ArrayMesh.new()
		b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		_cut[called] = b
	return _cut[called]

static var _cut := {}


## Let the sea know where a set piece is, so it can be seen in it.
func mirror(key: Variant, id: String, at: Vector3, s := 1.0, lit := 1.0) -> void:
	if stage.water and kit.meshes.has(id):
		stage.water.reflect(key, kit.meshes[id], at, s, lit)


## So many times a second, by chance; less often for people who prefer it calm.
func often(times: float, dt: float) -> bool:
	return fx.r(0.0, 1.0) < times * dt * (0.35 if fx.calm else 1.0)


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
	return [_shader(PLUME), _shader(MIST), _shader(BANK), _shader(LIGHT), _shader(WAKE)]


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


# --- the fleet ------------------------------------------------------------------------------------------------------------------

## Where the sea meets them: stem and stern, half their width, how deep their middle line lies, and how much foam they are good for.
const HULLS := {
	"hv_tug": [3.75, -3.7, 1.15, 1.25, 1.0], "hv_eggbox": [2.75, -2.7, 1.05, 1.25, 0.75], "hv_tin": [1.7, -3.2, 1.0, 1.1, 1.15],
	"hv_duck": [3.0, -2.8, 1.15, 1.3, 0.75], "hv_letter": [2.0, -2.0, 0.85, 1.0, 0.6],
	"hv_freighter": [-5.6, 6.0, 1.25, 1.4, 1.15], "hv_shoe": [-4.7, 5.0, 1.3, 1.4, 1.0], "hv_teapot": [-4.95, 3.0, 1.22, 1.4, 0.95],
}
const WAKES := 14

var _fleet: Fleet
var _wake: MultiMesh
var _wings := {}                       ## gull -> [phase, how hard it is working]


## Draws what belongs to boats but not to any one of them: their foam, the rope between two of them, legs, wings.
func make_fleet(_a: Landmarks.Actor) -> Node3D:
	var n := Fleet.new()
	if not n.load_set("harbour"):
		n.free()
		return null
	var q := PlaneMesh.new()
	q.size = Vector2(1.0, 2.0)
	q.center_offset = Vector3(0.5, 0, 0)
	q.subdivide_width = 47
	q.subdivide_depth = 9
	_wake = MultiMesh.new()
	_wake.transform_format = MultiMesh.TRANSFORM_3D
	_wake.use_custom_data = true
	_wake.mesh = q
	_wake.instance_count = WAKES
	_wake.visible_instance_count = 0
	_wake.custom_aabb = AABB(Vector3(-1e6, -1e3, -1e3), Vector3(2e6, 2e3, 2e3))
	var m := ShaderMaterial.new()
	m.shader = _shader(WAKE)
	m.render_priority = -10
	m.set_shader_parameter("mat_a", load("res://assets/tex/mat_a.webp"))
	var t := lm.gen.terrain
	m.set_shader_parameter("road", Vector4(t.a1, t.k1, t.a2, t.k2))
	m.set_shader_parameter("road2", Vector4(t.p1, t.p2, 0, 0))
	var i := MultiMeshInstance3D.new()
	i.multimesh = _wake
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(i)
	n.set_meta("react", func(e: Dictionary, _act: Landmarks.Actor) -> void:       # the letter falls into the sea, and the sea notices
		if e.kind == &"touchdown":
			var hit := clampf(float(e.speed) / 26.0 + float(e.hit) / 40.0, 0.35, 1.0)
			splash(e.x, 0.0, 0.5 + 0.9 * hit)
			_crowns.append([float(e.x), Stage.now, hit])
			rock(e.x, 17.0, 0.5 + 0.8 * hit))
	for l in stage.traffic.lanes:                                           # the gate lets its ramp down into the water: they wait in front of it
		if l.water and lm.gen.length < 1e6:
			l.stop = lm.gen.length - 28.0
	_fleet = n
	return n


func play_fleet(a: Landmarks.Actor, dt: float) -> void:
	var f := a.node as Fleet
	f.begin()
	if Engine.get_process_frames() % 64 == 0:                              # what nobody has asked for lately is not there any more
		for k: Variant in _adrift.keys():
			if int(_adrift[k][1]) < Engine.get_process_frames() - 60:
				_adrift.erase(k)
	var n := 0
	for l in stage.traffic.lanes:
		for u in l.units:
			if not u.shown:
				continue
			for i in u.rigs.size():
				var g := u.rigs[i]
				var body: String = g.def.body
				if HULLS.has(body):
					n = _foam(f, l, u, g, HULLS[body], n, dt)
				match body:
					"hv_eggbox": _tow(u.rigs[i - 1], g)
					"hv_duck": _pedal(f, g)
					"hv_teapot": _engine(f, g, dt)
					"hv_shoe": _bail(f, g, dt)
					"hv_gull": _flap(f, g, dt)
	_wake.visible_instance_count = n
	_splashes(f)
	f.flush()                                                              # others may put more ropes in and flush again


var _crowns: Array[Array] = []             ## where a letter went in: x, when, how hard

## The crown of a splash, cut out of the same foam the boats push along: it shoots up, opens like a flower and falls back in.
func _splashes(f: Fleet) -> void:
	for i in range(_crowns.size() - 1, -1, -1):
		var c := _crowns[i]
		var hard: float = c[2]
		var over := true
		for k in 3:                                                    # three rings, one behind the other, each a moment later
			var u := (Stage.now - float(c[1]) - 0.055 * k) / (0.62 + 0.26 * hard)
			if u >= 1.0:
				continue
			over = false
			if u <= 0.0:
				continue
			var h: float = pow(u, 0.35) * pow(1.0 - u, 0.9) * 2.1 * (0.55 + 0.75 * hard) * [1.0, 1.35, 0.8][k]
			var wide := (0.45 + 0.95 * sqrt(u)) * (0.7 + 0.5 * hard)
			var z: float = [0.75, -0.55, -1.15][k]
			var x: float = c[0]
			var y := tide(x) - 0.10 - 0.5 * u * u
			var lean := 0.22 + 0.55 * u
			f.put("hv_bow", Transform3D(Basis(Vector3.BACK, lean) * Basis.from_scale(Vector3(wide * 0.62, 3.1 * h, 0.55)), Vector3(x - 0.25 * wide, y, z)), 0.1 * k)
			f.put("hv_bow_l", Transform3D(Basis(Vector3.BACK, -lean) * Basis.from_scale(Vector3(wide * 0.62, 3.1 * h, 0.55)), Vector3(x + 0.25 * wide, y, z)), 0.1 * k)
			f.put("hv_froth", Transform3D(Basis.from_scale(Vector3(0.50 + 0.45 * wide, 4.4 * h, 0.5)), Vector3(x, y, z - 0.2)), 0.1 * k)
		if over:
			_crowns.remove_at(i)


## A place on a boat, given the way it was drawn: metres to the right, up, and away from us.
static func on(g: Rig, x: float, y: float, deep: float) -> Vector3:
	return g.pose() * Vector3(x, y, -deep)


static func turned(at: Vector3, angle: float, long := 1.0) -> Transform3D:
	return Transform3D(Basis(Vector3.BACK, angle) * Basis.from_scale(Vector3(long, 1.0, 1.0)), at)


static func bit(g: Rig, piece: String, nth := 0) -> Rig.Bit:
	for b in g.bits:
		if b.d.piece == piece:
			if nth == 0:
				return b
			nth -= 1
	return null


## Wake, moustache and the bubbles under the stern. A bow that comes down on a wave throws more of everything.
func _foam(f: Fleet, l: Traffic.Lane, u: Traffic.Unit, g: Rig, h: Array, n: int, dt: float) -> int:
	var fast := clampf(u.v / 6.5, 0.0, 1.25)
	var bow: float = h[0]
	var x := g.x + bow * cos(g.p)
	var deep: float = g.z - float(h[3])
	var up := (tide(x) - lm.gen.terrain.height(x, Stage.now - 0.05)) / 0.05 + g.v * lm.gen.terrain.slope(x, Stage.now)     # how fast the water rises under it
	var plunge := clampf((up - g.vy - g.w * bow) * 0.55, 0.0, 1.0)
	var big: float = float(h[4]) * (0.34 + 0.66 * minf(fast, 1.0) + 0.55 * plunge) * (1.0 + 0.08 * sin(Stage.now * 9.0 + g.seed_ * 30.0))
	if n < WAKES:
		_wake.set_instance_transform(n, Transform3D(Basis(Vector3(l.dir, 0, 0), Vector3.UP, Vector3.BACK), Vector3(x, 0.0, deep)))
		_wake.set_instance_custom_data(n, Color(absf(float(h[0]) - float(h[1])), h[2], minf(fast, 1.0), g.seed_))
		n += 1
	f.put("hv_bow" if l.dir > 0.0 else "hv_bow_l", Transform3D(Basis.from_scale(Vector3(0.75 + 0.35 * big, big, 0.85 + 0.25 * float(h[2]))), Vector3(x, tide(x) - 0.06, deep)), g.seed_)
	if u.rigs[0] == g and fast > 0.05:
		var sx := g.x + float(h[1]) * cos(g.p) - 0.5 * l.dir
		var k: float = float(h[4]) * (0.45 + 0.5 * fast) * (1.0 + 0.10 * sin(Stage.now * 11.0 + g.seed_ * 9.0))
		f.put("hv_froth", Transform3D(Basis.from_scale(Vector3(k, k * 0.9, k)), Vector3(sx, tide(sx) - 0.05, deep)), g.seed_)
	if fast > 0.9 and often(34.0, dt):                            # who is that fast throws a fan of it into the air behind him
		var at := g.x + (float(h[1]) - 0.2 * l.dir) * cos(g.p)
		fx.put(Fx.SCRAP if fx.r(0, 1) < 0.8 else Fx.SPARK, Vector3(at, tide(at) + 0.1, deep + fx.r(-0.7, 0.7)), Vector3(l.dir * fx.r(1.2, 3.8), fx.r(2.4, 4.8), fx.r(-0.5, 1.2)),
			fx.r(0.10, 0.25), fx.r(0.6, 1.0), [Color("f4ffff"), Color("cdf3f4"), Color("a9e8ee")].pick_random(), 0.35, 10.0, 0.5, fx.r(-5, 5), 0.0, 0.3)
	if often(22.0 * plunge * float(h[4]) + 16.0 * maxf(fast - 0.75, 0.0), dt):
		var v := Vector3(u.v * l.dir * 0.55 + fx.r(-1.0, 1.4) * l.dir, fx.r(1.6, 3.2) + 2.2 * plunge + 1.6 * maxf(fast - 0.6, 0.0), fx.r(0.4, 2.2))
		fx.put(Fx.SCRAP if fx.r(0, 1) < 0.7 else Fx.SPARK, Vector3(x - fx.r(0.0, 1.0) * l.dir, tide(x) + 0.2, deep + float(h[2]) * 0.8), v, fx.r(0.10, 0.26), fx.r(0.5, 0.9), [Color("e9fbff"), Color("bfeff0"), Color("9fe4ec")].pick_random(), 0.35, 11.0, 0.7, fx.r(-5, 5), 0.0, 0.2)
	return n


## The tow rope is as long as it is: when the two come closer it hangs down.
const ROPE := 3.05

func _tow(tug: Rig, box_: Rig) -> void:
	var a := on(tug, -3.12, 1.48, 1.25)
	var b := on(box_, 3.26, 0.86, 1.25)
	var d := a.distance_to(b)
	var sag := sqrt(maxf(ROPE * ROPE - d * d, 0.0) * 0.375) + 0.03
	cord(hanging(a, b, sag, 9))


## Points of a rope between two places that hangs through by sag.
static func hanging(a: Vector3, b: Vector3, sag: float, n: int) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in n + 1:
		var t := float(i) / n
		out.append(a.lerp(b, t) - Vector3(0, sag * 4.0 * t * (1.0 - t), 0))
	return out


## Two corks, four legs. Hips on the seat, sandals on the pedals; the knees work out the rest.
func _pedal(f: Fleet, g: Rig) -> void:
	var body := g.pose()
	for i in 2:
		var man := bit(g, ["hv_bather_a", "hv_bather_b"][i])
		var crank := bit(g, "hv_crank", i)
		for side: float in [-1.0, 1.0]:                                   # far, near
			var turn := crank.t + (PI * 0.5 if side > 0.0 else -PI * 0.5)
			var foot := Vector2(crank.at.x, crank.at.y) + Vector2(cos(turn), sin(turn)) * 0.28 + Vector2(-0.05, 0.10)
			var hip := Vector2(man.at.x + man.o.x + 0.06, man.at.y + man.o.y + 0.04)
			var d := foot - hip
			var len_ := clampf(d.length(), 0.10, 1.05)
			var bend := acos(clampf((0.56 * 0.56 + len_ * len_ - 0.52 * 0.52) / (2.0 * 0.56 * len_), -1.0, 1.0))
			var up := d.angle() + bend
			var knee := hip + Vector2(cos(up), sin(up)) * 0.56
			var z := man.at.z + 0.24 * side
			var dark := Color.WHITE if side > 0.0 else Color(0.62, 0.60, 0.68)
			f.put("hv_thigh", body * turned(Vector3(hip.x, hip.y, z), up + PI * 0.5), g.seed_, dark)
			f.put("hv_shin", body * turned(Vector3(knee.x, knee.y, z), (foot - knee).angle() + PI * 0.5), g.seed_, dark)


## The wheel drags the rod, the rod drags the piston. Spoons drip.
func _engine(f: Fleet, g: Rig, dt: float) -> void:
	var body := g.pose()
	var wheel := bit(g, "hv_spoons")
	var pin := Vector2(wheel.at.x, wheel.at.y) + Vector2(cos(wheel.t), sin(wheel.t)) * 0.52
	var y := 1.38
	var head := Vector2(pin.x - sqrt(1.95 * 1.95 - (y - pin.y) * (y - pin.y)), y)
	f.put("hv_rod", body * turned(Vector3(pin.x, pin.y, -0.60), (pin - head).angle(), 1.95 / 2.1), g.seed_)
	f.put("hv_piston", body * turned(Vector3(head.x, head.y, -0.52), 0.0), g.seed_)
	if often(9.0, dt):
		var a := fx.r(-0.5, 1.5)
		var at := on(g, wheel.at.x + cos(a) * 1.5, wheel.at.y + sin(a) * 1.5, 0.7)
		fx.put(Fx.SCRAP, at, Vector3(-sin(a) * 2.0, cos(a) * 2.0, fx.r(0, 0.6)), fx.r(0.07, 0.15), 0.7, Color("dff8fb"), 0.3, 9.0, 0.3, fx.r(-4, 4))
	if often(3.4, dt):                                            # full steam: this is the spout
		fx.put(Fx.PUFF, on(g, -4.25, 4.66, 1.34), Vector3(-1.1 + g.v * 0.3, fx.r(1.5, 2.3), 0.2), fx.r(0.22, 0.42), fx.r(0.9, 1.6), Color("eef8fa"), 0.0, -1.3, 1.1)
	if often(2.6, dt):                                            # it is always about to boil over
		var lid := bit(g, "hv_lid")
		fx.put(Fx.PUFF, on(g, lid.at.x + fx.r(-0.9, 0.9), lid.at.y + 0.05, 1.0), Vector3(fx.r(-0.6, 0.6) + g.v * 0.4, fx.r(0.8, 1.6), 0.2), fx.r(0.14, 0.26), fx.r(0.5, 0.9), Color("eef8fa"), 0.0, -0.8, 1.2)


## Sinks slightly: a cup against the sea, a pipe over the side, and a line of flags so that nobody worries.
func _bail(f: Fleet, g: Rig, dt: float) -> void:
	var arm := bit(g, "hv_bailer")
	var was: float = arm.ov.x                                              # nobody else needs it
	arm.ov.x = arm.t
	if was < 0.30 and arm.t >= 0.30:
		var cup := on(g, arm.at.x - cos(arm.t) * 1.0, arm.at.y - sin(arm.t) * 1.0, -arm.at.z - 0.2)
		for i in fx.many(6):
			fx.put(Fx.SCRAP, cup, Vector3(fx.r(-2.4, -0.6) + g.v, fx.r(-0.4, 0.8), fx.r(0.6, 1.8)), fx.r(0.10, 0.20), 0.7, Color("bfeff0"), 0.35, 10.0, 0.4, fx.r(-5, 5))
	if often(16.0, dt):
		fx.put(Fx.SCRAP, on(g, 4.02, 0.98, -0.18), Vector3(g.v + fx.r(-0.2, 0.2), -0.4, fx.r(0.3, 0.7)), fx.r(0.08, 0.15), 0.42, Color("c9f4f4"), 0.35, 10.0, 0.2, fx.r(-3, 3))
	var a := on(g, -3.33, 4.46, 1.30)
	var b := on(g, 1.28, 7.36, 1.30)
	var lace := bit(g, "hv_lace")
	var line := hanging(a, b, 0.42, 8)
	cord(line, 0.5)
	for i in range(1, 8):
		f.put("hv_flag", turned(line[i], lace.t * 1.3 + 0.10 * sin(Stage.now * 3.1 - i * 0.9 + g.seed_ * 9.0)), g.seed_)


## A gull works when it has to climb and glides when it does not. The outer half of the wing comes after the inner one.
func _flap(f: Fleet, g: Rig, dt: float) -> void:
	var w: Array = _wings.get(g, [g.seed_ * TAU, 0.5])
	var want := clampf(0.12 + g.vy * 0.75 + 0.9 * (sin(g.clock * 0.55 + g.seed_ * 40.0) - 0.35), 0.0, 1.0)
	w[1] = lerpf(w[1], want, 1.0 - exp(-dt * 3.0))
	w[0] = fposmod(float(w[0]) + dt * TAU * (0.5 + 1.5 * float(w[1])), TAU * 8.0)
	_wings[g] = w
	var work: float = w[1]
	var inner := 0.20 + (0.05 + 0.52 * work) * sin(w[0])
	var outer := inner - 0.30 + (0.04 + 0.50 * work) * sin(float(w[0]) - 1.15)
	var body := g.pose()
	for side: float in [1.0, -1.0]:                                        # towards us, away from us
		var mirror_ := Basis.from_scale(Vector3(1, 1, side))
		var root := body * Transform3D(mirror_, Vector3(0.10, 0.14, 0.16 * side))
		var arm := root * Transform3D(Basis(Vector3.RIGHT, -inner), Vector3.ZERO)
		var tip := root * Transform3D(Basis(Vector3.RIGHT, -outer), Vector3(0.0, sin(inner) * 1.09, cos(inner) * 1.09))
		# the light is baked in from above: when we look at a wing from below, the sea has to help out
		var near_ := 1.0 if side > 0.0 else 0.84
		var a := near_ * _from_below(g, inner, side)
		var b := near_ * _from_below(g, outer, side)
		f.put("hv_wing", arm, g.seed_, Color(a, a, a))
		f.put("hv_wingtip", tip, g.seed_, Color(b, b, b))


## 1 when the audience sees the upper side of a wing that is raised so far, more when it sees the lower one.
func _from_below(g: Rig, raised: float, side: float) -> float:
	var eye := (stage.cam.position - Vector3(stage.cam.position.x, g.y, g.z)).normalized()
	return lerpf(1.0, 1.95, smoothstep(0.06, -0.10, cos(raised) * eye.y - side * sin(raised) * eye.z))


# --- what drifts about between the letter and the boats -------------------------------------------------------------------------------

## The city deals them out and lets them pop up; from there on they are on the water. How far from the middle the water carries them,
## how tall they are, how they bob. No numbers: rammed into the ground, waves go past.
const STREET := {
	"hb_buoy": [1.45, 5.4, 0.70, 0.14, 0.5], "hb_cork": [0.95, 3.6, 1.0, 0.18, 0.3], "hb_lily": [2.7, 1.2, 1.25, 0.45, 0.1],
	"hb_moor": [2.4, 3.4, 0.64, 0.26, 0.5], "hb_channel": [0.85, 8.0, 0.42, 0.16, -0.6], "hb_reeds": [], "hb_post": [],
}


func make_drift(_a: Landmarks.Actor) -> Node3D:
	var mine := []
	for id: String in STREET:
		var p: City.Prop = stage.city.props.get(id)
		if p:
			mine.append_array([p.mm, p.gm, p.pm])
	for c in stage.city.get_children():                                     # no more riding the waves by shader: that has no weight
		if c is MultiMeshInstance3D and mine.has((c as MultiMeshInstance3D).multimesh):
			((c as MultiMeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("bend", 0.0)
	return Node3D.new()


var _berths := {}                      ## chunk of the lane -> its things, once nobody lies on top of anybody any more
var _towed := {}                       ## where the city had put something, in centimetres -> where it lies now

## From where to where something takes up the water.
func _span(it: Array) -> Vector2:
	var p: City.Prop = stage.city.props[it[0]]
	var t: Transform3D = it[1]
	var s := t.basis.x.length()
	return Vector2(t.origin.x + p.x0 * s, t.origin.x + (p.x0 + p.w) * s)


## The shortest way to a place where nobody lies yet. INF: there is none.
static func berth(s: Vector2, others: Array[Vector2]) -> float:
	var ways: Array[float] = [0.0]
	for q in others:
		ways.append_array([q.x - s.y - 0.1, q.y - s.x + 0.1])
	var best := INF
	for d in ways:
		if absf(d) < absf(best) and not others.any(func(q: Vector2) -> bool: return s.x + d < q.y and s.y + d > q.x):
			best = d
	return best


## The city deals without knowing about heaters and mile floats. Whoever got a place on top of one is towed to the next free one.
func _moor(l: City.Lane, k: int) -> void:
	var from := (k - 1) * l.step
	var to := (k + 2) * l.step
	var others: Array[Vector2] = []
	for z in lm.gen.zones:
		if z.kind == &"thermal" and z.x > from and z.x < to:
			others.append(Vector2(z.x - 12.7, z.x + 12.7))
	for i in range(ceili(from / 50.0), floori(to / 50.0) + 1):
		if i > 0 and not _taken(i * 50.0):
			others.append(Vector2(i * 50.0 - 1.7, i * 50.0 + 1.7))
	for q in stage.city.clear:
		if q.y > from and q.x < to:
			others.append(q)
	for by: int in [-1, 1]:
		if _berths.has(k + by):
			for it: Array in _berths[k + by]:
				others.append(_span(it))
	var late := []
	for it: Array in l.cache[k]:
		if berth(_span(it), others) == 0.0:
			others.append(_span(it))
		else:
			late.append(it)
	for it: Array in late:
		var t: Transform3D = it[1]
		var old := roundi(t.origin.x * 100.0)
		var d := berth(_span(it), others)
		if absf(d) < 30.0:
			t.origin.x += d
		else:
			t.origin = Vector3(t.origin.x, -60.0, t.origin.z)                   # no room at all: not today
		it[1] = t
		_towed[old] = t.origin
		others.append(_span(it))


func play_drift(_a: Landmarks.Actor, dt: float) -> void:
	for l: City.Lane in stage.city.lanes:
		if l.kind != "props":
			continue
		for k in range(l.from, l.to + 1):
			if l.cache.has(k) and not is_same(_berths.get(k), l.cache[k]):     # moved for good, so that it is mirrored where it lies
				_moor(l, k)
				_berths[k] = l.cache[k]
				if stage.water:
					stage.water._lanes[0].seen = Vector2i(1, 0)
	var hw := stage.half_width_at(-6.0) + 8.0
	for id: String in STREET:
		var p: City.Prop = stage.city.props.get(id)
		if p == null:
			continue
		var how: Array = STREET[id]
		var b := p.buf
		for i in p.n:
			var k := i * 20
			var at := Vector3(b[k + 3], b[k + 7], b[k + 11])
			var here := roundi(at.x * 100.0)                                       # the city hears of it when it next deals
			if _towed.has(here):
				at = _towed[here]
			if absf(at.x - stage.view.x) > hw:
				continue
			var shape := Basis(Vector3(b[k], b[k + 4], b[k + 8]), Vector3(b[k + 1], b[k + 5], b[k + 9]), Vector3(b[k + 2], b[k + 6], b[k + 10]))
			if at.y < -50.0:
				for mm: MultiMesh in [p.mm, p.gm, p.pm]:
					if mm and i < mm.instance_count:
						mm.set_instance_transform(i, Transform3D(shape, at))
				continue
			var lean := 0.0
			if how.is_empty():
				if id == "hb_reeds":                                             # straws give a little to the water that goes past
					lean = -0.045 * tide(at.x - 1.5) + 0.012 * sin(Stage.now * 1.7 + at.x)
			else:
				var g := adrift([id, roundi(at.x * 4.0)], at.x, how[0], how[1], how[2], how[3], dt, how[4])
				at.y = g.y
				lean = g.p
			var t := Transform3D(Basis(Vector3.BACK, lean) * shape, at)
			for mm: MultiMesh in [p.mm, p.gm, p.pm]:
				if mm and i < mm.instance_count:
					mm.set_instance_transform(i, t)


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
	var rise := 1.0 - exp(-1.9 * age) * (cos(3.1 * age) + 0.613 * sin(3.1 * age))       # shoots up, a little too far, and settles: a bottle
	var dive := clampf((age - 4.5) / 2.6, 0.0, 1.0)
	var d2 := dive * dive
	var y := lerpf(-10.5, 1.9, rise) - 22.0 * d2 * (0.55 + 0.45 * dive)
	var swell := (tide(x + 9.0) - tide(x - 12.0)) / 21.0
	body.rotation.z = 0.05 + 0.30 * (1.0 - rise) + swell - 0.66 * smoothstep(0.0, 0.6, dive)
	body.rotation.x = 0.05 * sin(t * 1.1)
	body.position = Vector3(0, y, 0)
	w.position = Vector3(x, (tide(x + 7.0) + tide(x - 9.0)) * 0.5, -5.0)
	if age > 0.25 and not w.has_meta("up"):
		w.set_meta("up", true)
		rock(x, 48.0, 3.2)                                                  # everybody hold on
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


func play_torii(a: Landmarks.Actor, dt: float) -> void:
	var s := lm.now(a)
	var lit := s.has("lit")
	var n := a.node
	(n.get_node("Lit") as Node3D).visible = lit
	(n.get_node("Dark") as Node3D).visible = not lit
	# one foot on this side of the letter, one on the other, or it would not be a gate. But if the letter comes down at its feet,
	# it lets itself drift round and waits behind it
	var in_the_way := stage.hush * smoothstep(9.5, 7.0, absf(stage.plane_at.x - a.x)) * smoothstep(12.0, 8.0, stage.plane_at.y)
	var aside: float = n.get_meta("aside", 0.0)
	aside = lerpf(aside, in_the_way, 1.0 - exp(-dt * 2.6))
	n.set_meta("aside", aside)
	var round_ := deg_to_rad(lerpf(-50.0, 0.0, aside))
	var g := adrift(["torii", a.x], a.x, 4.15 * cos(deg_to_rad(50.0)), 10.0, 0.52, 0.24, dt, -0.4)
	if lit and not n.has_meta("rung"):
		n.set_meta("rung", true)
		g.shove(2.6, 0.12)
	n.position = Vector3(a.x, g.y, lerpf(-0.75, -2.9, aside))
	n.basis = Basis(Vector3.BACK, g.p) * Basis(Vector3.UP, round_)
	mirror(["torii", a.x], "hc_torii_lit" if lit else "hc_torii", Vector3(a.x, g.y, n.position.z - 0.15))


# --- the lighthouse -----------------------------------------------------------------------------------------------------------------

const LAMP_Y := 39.2


func make_lighthouse(a: Landmarks.Actor) -> Node3D:
	var n := box("hc_light", true)
	if n == null:
		return null
	n.position = Vector3(a.x, 0.0, -19.1)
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
	mirror("light", "hc_light", Vector3(a.x, 0.0, -16.9))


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
	n.scale = Vector3(1.0 - 0.003 * breath, 1.0 + 0.012 * breath, 1.0)       # breathes from the feet up: they stay on the quay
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
				# its cable went across the fairway and ended in the air: without it, play_air_source hangs a new one
				(n.get_child(0) as MeshInstance3D).mesh = without(kit.meshes["hc_heater"], "bare", func(c: Vector3) -> bool:
					return c.x > 3.6 and c.y > 7.55 or c.x > 10.5 and c.y > 2.2 or c.x > 12.6)
				card(n, "Hot", LIGHT, Vector2(34.0, 9.0), Vector3(0, 0.6, 3.2), 33, {"kind": 2, "col": Color("#ff5a2c")})
			return n
	return null


func play_air_source(kind: StringName, node: Node3D, on: float, dt: float) -> void:
	var t := Stage.now
	match kind:
		&"rain":                                                              # hangs from two strings, 56 m long: a slow pendulum
			node.rotation.z = 0.010 * sin(t * 0.42) + 0.003 * sin(t * 0.97 + 1.0)
			node.position.x = 56.0 * sin(node.rotation.z)
			((node.get_node("Wet") as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("on", 0.35 * on)
		&"thermal":
			var x := (node.get_parent() as Node3D).position.x
			var g := adrift(["hot", x], x, 9.0, 8.0, 0.40, 0.30, dt)
			node.position.y = g.y
			node.rotation.z = g.p
			var from := Vector3(x, g.y, -4.0) + Basis(Vector3.BACK, g.p) * Vector3(4.05, 7.5, -0.28)
			var to := Vector3(x + 15.4, -1.2, -6.2)                             # down to wherever there is a socket
			var line := PackedVector3Array()
			for i in 13:
				var u := i / 12.0
				line.append(from.bezier_interpolate(from + Vector3(3.2, 3.6, 0), to + Vector3(-0.6, 8.5, 0), to, u))
			cord(line, 4.6, Color(1.12, 1.18, 1.30))
			if is_instance_valid(_fleet):
				_fleet.flush()
			((node.get_node("Hot") as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("on", 0.55 * on)
			mirror(["hot", x], "hc_heater", Vector3(x, g.y, -4.0), 1.0, 0.5 + 0.5 * on)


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
func play_miles(a: Landmarks.Actor, dt: float) -> void:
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
		var g := adrift(["mile", x], x, 0.95, 3.6, 0.92, 0.26, dt, -1.5)
		b.position = Vector3(x, g.y - 2.0 * (1.0 - up), z)
		b.basis = Basis(Vector3.BACK, g.p).scaled(Vector3.ONE * k)
		mirror(["mile", i], "hc_mile", b.position, k)


func _taken(x: float) -> bool:
	for z in lm.gen.zones:
		if z.kind == &"thermal" and absf(z.x - x) < 14.0:
			return true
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
		var z: float = [-21.5, -19.0, -26.0, -58.0, -18.5, -27.0][i % 6]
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
		var up := 4.2 + 1.8 * sin(i * 1.7)                                      # how high it gets above where it leaves the water
		var vy := sqrt(2.0 * Rig.G * up)
		var air := 2.0 * vy / Rig.G                                             # and that is how long it takes, whatever it would like
		var u := fposmod(t - i * 0.31, air + 2.7)
		var far := 6.5 + 1.5 * sin(i * 2.9)
		var z := float(a.data.z) + 0.8 * sin(i * 2.4)
		var x := a.x - 14.0 + 3.4 * i + far * u / air
		var y := -1.3 + vy * u - 0.5 * Rig.G * u * u
		var out := u < air and y > tide(x) - 1.1
		if out != bool(b.get_meta("out", false)):
			b.set_meta("out", out)
			splash(x, z, 0.8)
			spray(Vector3(x, tide(x) + 0.1, z + 0.6), 6, 6.5)
			rock(x, 9.0, 0.5)
		b.visible = out
		b.position = Vector3(x, y, z)
		b.rotation.z = atan2(vy - Rig.G * u, far / air) * 0.92 + 0.10 * sin(t * 17.0 + i)
		if out:
			mirror(["fish", a.x, i], "hc_fish", b.position)


## The S.S. Carton the First.
func make_wreck(a: Landmarks.Actor) -> Node3D:
	var n := box("hc_wreck", true)
	if n:
		n.position = Vector3(a.x, 0.6, float(a.data.z))
	return n


func play_wreck(a: Landmarks.Actor, _dt: float) -> void:
	# sits on the ground by its keel; only the long waves get under it
	a.node.rotation.z = 0.020 * (tide(a.x + 12.0) - tide(a.x - 12.0)) * 0.5
	a.node.position.y = 0.6 + 0.10 * tide(a.x)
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


const PILES := [-15.0, 21.5]
const TROLLEY := 32.4                    ## how high it runs, and how long the strings are down to the top of a box
const STRINGS := 19.3

## Picks up, waits, drives, waits until it has stopped swinging, puts down. The box is a pendulum of nineteen metres and takes its time.
func play_crane(a: Landmarks.Actor, dt: float) -> void:
	var n := a.node
	var s: Dictionary = n.get_meta("job", {})
	if s.is_empty():
		s = {"x": PILES[0], "v": 0.0, "to": 1, "th": 0.0, "om": 0.0, "up": 0.0, "t": 0.0, "do": "wait"}
		n.set_meta("job", s)
	var goal: float = PILES[s.to]
	var push := 0.0
	s.t += dt
	match s.do:
		"wait":
			if s.t > 1.6:
				s.do = "lift"
		"lift":
			s.up = move_toward(s.up, 1.0, dt * 0.8)
			if s.up >= 1.0:
				s.do = "drive"
		"drive":
			var left := goal - float(s.x)
			var can := sqrt(2.0 * 0.85 * absf(left))                             # brakes in time, and a little more gently for the swing
			var want := signf(left) * minf(can, 4.6) + 0.9 * float(s.om) * STRINGS * 0.25
			push = clampf((want - float(s.v)) * 2.4, -1.1, 1.1)
			s.v += push * dt
			s.x += float(s.v) * dt
			if absf(left) < 0.06 and absf(s.v) < 0.10:
				push = 0.0
				s.v = 0.0
				if absf(s.th) < 0.016 and absf(s.om) < 0.02:
					s.do = "lower"
		"lower":
			s.x = lerpf(s.x, goal, 1.0 - exp(-dt * 4.0))
			s.up = move_toward(s.up, 0.0, dt * 0.7)
			if s.up <= 0.0:
				s.do = "wait"
				s.t = 0.0
				s.to = 1 - int(s.to)
				fx.puff(Vector3(a.x + goal, QUAY + 9.0, float(a.data.z) + 1.0), 6, 3.0, Color("cfdfe2"), 1.4)
	var h := minf(dt, 0.05)
	s.om += (-Rig.G / STRINGS * sin(s.th) - push / STRINGS * cos(s.th) - 0.16 * float(s.om)) * h
	s.th += float(s.om) * h
	if s.do == "wait":                                                        # it stands on the pile
		s.th = move_toward(s.th, 0.0, dt * 0.1)
		s.om = 0.0
	var shorter := 1.0 - 0.055 * smoothstep(0.0, 1.0, s.up)                  # a metre of string, wound in
	var peg := n.get_node("Peg") as Node3D
	var load_ := n.get_node("Load") as Node3D
	peg.position = Vector3(s.x, TROLLEY, 0.9)
	peg.basis = Basis(Vector3.BACK, s.th) * Basis.from_scale(Vector3(1.0, shorter, 1.0))
	load_.position = Vector3(s.x, TROLLEY, 0.4) + Vector3(sin(s.th), -cos(s.th), 0.0) * (STRINGS - 17.5 + 17.5 * shorter)
	load_.rotation.z = s.th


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


## Two masts on corks. What the sea does at their feet is done to the line at their heads.
func play_flags(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var top: Array[Vector2] = []
	for i in 2:
		var x: float = [-27.0, 27.0][i]
		var g := adrift(["mast", a.x, i], a.x + x, 1.3, 34.0, 0.34, 0.40, dt, -2.2)
		var m := a.node.get_node(["Left", "Right"][i]) as Node3D
		m.position = Vector3(x, g.y, 0)
		m.rotation.z = g.p
		top.append(Vector2(x - 33.2 * sin(g.p), g.y + 33.2 * cos(g.p)))
	var d := top[1] - top[0]
	var long := clampf(d.length(), 50.0, 55.2)
	var sag := sqrt(3.0 / 8.0 * long * (55.33 - long))                       # the rope is as long as it is
	var line := a.node.get_node("Line") as Node3D
	line.position = Vector3((top[0].x + top[1].x) * 0.5, (top[0].y + top[1].y) * 0.5, 0.1)
	line.basis = Basis(Vector3.BACK, d.angle()) * Basis.from_scale(Vector3(d.length() / 54.0, sag / 5.2, 1.0))
	for i in 11:
		var f := a.node.get_node("Flag%d" % i) as Node3D
		var k := (i + 1) / 12.0
		var wind := sin(t * 1.9 - i * 0.7) + 0.4 * sin(t * 4.3 - i * 1.3)
		var at := top[0].lerp(top[1], k) - Vector2(0, 4.0 * sag * k * (1.0 - k) + 0.6)
		f.position = Vector3(at.x, at.y, 0.3)
		f.rotation = Vector3(0.22 * wind - 0.10, 0.14 * sin(t * 1.3 - i), 0.06 * wind)


## A freighter on the canal behind the first row of houses.
func make_liner(a: Landmarks.Actor) -> Node3D:
	var main := SetKit.get_set(String(stage.look.set))
	if not main.has("hb_freighter"):
		return null
	var n := main.piece("hb_freighter")
	n.scale = Vector3.ONE * 3.1
	n.set_meta("x", a.x - 60.0 if stage.view.x < a.x else a.x + 20.0)       # already under way when we get there, and nobody turns it round
	return n


func play_liner(a: Landmarks.Actor, dt: float) -> void:
	var x: float = float(a.node.get_meta("x")) + dt * 3.4
	a.node.set_meta("x", x)
	# the canal behind the quay has the same swell, only less of it
	var still := func(q: float) -> float: return 0.22 * lm.gen.terrain.height(q * 0.83 + float(a.data.z) * 0.55, Stage.now)
	a.node.position = Vector3(x, 1.4 + (still.call(x - 10.0) + still.call(x + 10.0)) * 0.5, float(a.data.z))
	a.node.rotation.z = (still.call(x + 10.0) - still.call(x - 10.0)) / 20.0


## The plug of the sea.
func make_plug(_a: Landmarks.Actor) -> Node3D:
	var own := SetKit.get_set("harbour_v")
	return own.piece("hv_plug") if own.has("hv_plug") else null


## Swims in its hole. When the letter comes by, somebody at the other end of the chain gives it a tug, it comes down again, waves run out.
func play_plug(a: Landmarks.Actor, dt: float) -> void:
	var g := adrift(["plug", a.x], a.x, 2.4, 3.0, 0.50, 0.26, dt, -0.6)
	var n := a.node
	var next: float = n.get_meta("next", 0.0) - dt
	if next <= 0.0:
		next = 1.25 if near(a, 30.0) > 0.0 else 5.5
		var hard := 0.7 + 2.0 * near(a, 30.0)
		g.shove(hard, 0.10 * (1.0 if fx.r(0, 1) < 0.5 else -1.0))
		splash(a.x, float(a.data.z) + 1.0, 0.35 * hard)
		if hard > 1.2:
			spray(Vector3(a.x + fx.r(-3.0, 3.0), 0.2, float(a.data.z) + 2.6), 5, 5.0)
	n.set_meta("next", next)
	n.position = Vector3(a.x, g.y, float(a.data.z))
	n.rotation.z = g.p
	if stage.water:                                                         # ninety metres of chain would fill the whole mirror
		stage.water.reflect(["plug", a.x], without(SetKit.get_set("harbour_v").meshes["hv_plug"], "disc", func(c: Vector3) -> bool: return c.y > 3.0), n.position)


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
