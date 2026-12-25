shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled, fog_disabled;
// Folds the letter. See scripts/play/plane_mesh.gd for the sheet and its creases.
#include "scrap.gdshaderinc"

uniform float corner : hint_range(0.0, 3.1416) = 3.1416;    // first fold: corners to the middle
uniform float outer : hint_range(0.0, 3.1416) = 3.1416;     // second fold: slanted edges to the middle
uniform float half_fold : hint_range(0.0, 1.5708) = 1.43;   // 0 flat page, about 1.43 = closed keel
uniform float wing : hint_range(-1.6, 1.6) = 0.16;          // angle of the wings above the horizon
uniform float wing_fold : hint_range(0.0, 1.0) = 1.0;       // 0 = wings still up along the keel, 1 = folded down
uniform float bend = 0.0;                                   // wings curve under load
uniform float flutter = 0.0;
uniform float elevon = 0.0;                                 // radians, positive = trailing edge up
uniform float flap_brake = 0.0;                             // both halves split, air brake
uniform float flaps_on = 0.0;
uniform float tips_on = 0.0;
uniform vec4 flap_col = vec4(0.91, 0.22, 0.18, 1.0);
uniform vec4 tip_col = vec4(0.98, 0.95, 0.86, 1.0);
uniform sampler2D front : filter_linear_mipmap_anisotropic;
uniform sampler2D back : filter_linear_mipmap_anisotropic;
uniform sampler2D blank : filter_linear_mipmap_anisotropic; // the front page before anybody wrote on it
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
uniform float written = 1.0;                                // how much of the letter is on the page yet
uniform float foil = 0.0;                                   // metallic papers
uniform float glow = 0.0;
uniform vec4 glow_col = vec4(1.0, 0.8, 0.3, 1.0);
uniform vec4 flat_col = vec4(0.0);           // a > 0: draw a plain silhouette (shadow, rim)
uniform float grow = 0.0;                                   // centimetres added around the silhouette

const float A = 10.5;
const float L = 29.7;
const float W = 2.5;
const float S = 0.0735;
const float CG = 12.4;
const float T22 = 0.41421356;

varying vec2 sheet;
varying float layer;
varying float face;
varying float part;
varying vec3 nw;
varying vec3 pw;
varying float u_across;

// rotate v around the axis d (unit) by angle a
vec3 turn(vec3 v, vec3 d, float a) {
	float c = cos(a), s = sin(a);
	return v * c + cross(d, v) * s + d * dot(d, v) * (1.0 - c);
}

void vertex() {
	float side = VERTEX.x < 0.0 ? -1.0 : 1.0;
	vec3 p = vec3(abs(VERTEX.x), VERTEX.y, 0.0);
	vec3 n = vec3(0.0, 0.0, NORMAL.z);
	sheet = vec2(abs(VERTEX.x), VERTEX.y);
	layer = UV2.x;
	face = UV2.y;
	part = COLOR.b;
	vec3 o = vec3(0.0, L, 0.0);
	if (grow > 0.0) {                    // swell away from the middle of the sheet
		vec2 c = vec2(4.0, 11.0);
		p.xy += normalize(p.xy - c) * grow;
	}
	if (COLOR.r > 0.5) {                 // corner fold, up and over
		vec3 d = normalize(vec3(1.0, -1.0, 0.0));
		p = o + turn(p - o, d, corner);
		n = turn(n, d, corner);
	}
	if (COLOR.g > 0.5) {
		vec3 d = vec3(sin(0.392699), -cos(0.392699), 0.0);
		p = o + turn(p - o, d, outer);
		n = turn(n, d, outer);
	}
	float settled = 0.5 - 0.5 * cos(min(corner, outer));
	p.z += layer * 0.045 * settled + (COLOR.r + COLOR.g) * 0.02;
	// control flaps hinge on the trailing edge
	if (part > 0.25 && part < 0.75) {
		float inner = step(p.x, W + 3.6);
		float a = elevon + flap_brake * (inner > 0.5 ? 1.0 : -0.9);
		vec3 h = vec3(p.x, 0.0, p.z);
		vec3 r = p - h;
		r.y = min(r.y, 0.25) * flaps_on;
		p = h + turn(r, vec3(1.0, 0.0, 0.0), -a);
		n = turn(n, vec3(1.0, 0.0, 0.0), -a);
	}
	if (part > 0.75) {
		p.x = mix(A - 0.3, p.x, tips_on);
		p.y = mix(1.0, p.y, step(0.01, tips_on));
	}
	// fold in half along the centre line, then lay the wings down along the wing crease
	float u = p.x, z = p.z;
	u_across = u;
	float lean = 1.570796 - half_fold;                      // how far each side of the keel leans out
	vec2 up = vec2(sin(half_fold), cos(half_fold));         // (vertical, sideways) along the keel wall
	vec2 nk = vec2(up.y, -up.x);                            // its inner normal: vertical, sideways
	float b = min(u, W);
	vec2 q = up * b + nk * z;
	vec2 nq = up * n.x + nk * n.z;
	if (u > W) {
		float s = u - W;
		float open = mix(half_fold, wing, wing_fold);
		float curl = bend * s * 0.028 + flutter * sin(g_time * 31.0 + s * 0.9 + p.y * 0.35) * s * 0.012;
		float an = open + curl;
		vec2 dir = vec2(sin(an), cos(an));
		vec2 nw2 = vec2(dir.y, -dir.x);
		q = up * W + vec2(sin(open + curl * 0.5), cos(open + curl * 0.5)) * s + nw2 * z;
		nq = dir * n.x + nw2 * n.z;
	}
	float drop = W * 0.86 * sin(half_fold);
	vec3 pos = vec3(p.y - CG, q.x - drop, q.y * side) * S;
	vec3 nor = vec3(n.y, nq.x, nq.y * side);
	VERTEX = pos;
	NORMAL = nor;
	nw = normalize(mat3(MODEL_MATRIX) * nor);
	pw = (MODEL_MATRIX * vec4(pos, 1.0)).xyz;
}

void fragment() {
	if (flat_col.a > 0.0) {
		ALBEDO = flat_col.rgb;
	} else {
		vec3 col = face > 0.0 ? texture(front, UV).rgb : texture(back, UV).rgb;
		if (written < 1.0 && face > 0.0 && UV.x > 0.137) {
			float line = UV.y < 0.158 ? 0.0 : floor((UV.y - 0.158) / 0.0727) + 1.0;
			float at = (line + (UV.x - 0.14) / 0.86) / 11.6;
			at = UV.x > 0.68 && UV.y > 0.76 ? 0.97 : at;
			col = mix(col, texture(blank, UV).rgb, step(written, at));
		}
		if (part > 0.25 && part < 0.75) { col = flap_col.rgb; }
		if (part > 0.75) { col = tip_col.rgb; }
		col = linear(col);
		vec4 f = texture(fibre, UV * vec2(1.4, 2.0));
		col *= 1.0 + (f.r - 0.5) * 0.16 + (f.b - 0.5) * 0.12;
		vec3 n = normalize(nw);
		float nl = max(dot(n, LAMP), 0.0);
		vec3 key = mix(vec3(dot(g_key.rgb, vec3(0.333))), g_key.rgb, 0.7);
		vec3 l = key * nl * 0.95 + g_sky.rgb * (0.62 + 0.38 * n.y) * 1.25 + g_street.rgb * (0.5 - 0.5 * n.y) * 0.8 + 0.14;
		// light glows through a single sheet
		l += key * vec3(0.62, 0.50, 0.32) * max(dot(-n, LAMP), 0.0) * step(layer, 0.5);
		if (layer < 0.5 && face > 0.0 && part < 0.25) {
			// shadow of the flap lying on the wing: its edge runs from the centre line to the wing's corner
			vec2 a = vec2(0.0, L - 1.41421 * A), b = vec2(A, L - A / T22);
			vec2 ab = normalize(b - a);
			float d = dot(sheet - a, vec2(ab.y, -ab.x));
			float under = smoothstep(2.6, 3.1, outer);
			l *= 1.0 - 0.40 * exp(-abs(d) / 0.55) * under;
		}
		if (face > 0.0) {
			l *= mix(1.0, 0.46, (1.0 - smoothstep(W * 0.55, W * 1.02, u_across)) * smoothstep(0.9, 1.4, half_fold) * wing_fold);
		}
		col *= l;
		vec3 v = normalize(CAMERA_POSITION_WORLD - pw);
		col += g_key.rgb * pow(max(dot(reflect(-v, n), LAMP), 0.0), 14.0) * 0.10;
		if (foil > 0.0) {
			vec3 r = reflect(-v, n);
			float band = pow(0.5 + 0.5 * sin(sheet.y * 0.6 + n.x * 9.0 + n.y * 7.0 + g_time * 0.8), 6.0);
			col = mix(col, surroundings(r) * vec3(1.0, 0.72, 0.28) * 1.5 + vec3(1.0, 0.8, 0.4) * band * 0.25, 0.62 * foil);
		}
		ALBEDO = finish(mix(col, glow_col.rgb * 1.6, glow));
	}
}
