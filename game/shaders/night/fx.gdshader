shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Everything that flies about at night. One buffer of quads; each knows when and how it was thrown, the rest is worked out here.
//   transform: x = velocity, y = (size, life, born), z = (gravity, drag, spin), origin = start
//   colour:    paint, alpha = how much it glows by itself
//   custom:    shape + 32 x stretch, seed, height of the floor, axis (packed) for rings
// Paper turns over in the air, takes the light of the place, and lies down when it reaches the floor.
#include "night.gdshaderinc"

const int SCRAP = 0;
const int PUFF = 1;
const int STREAK = 2;
const int STAR = 3;
const int RING = 4;
const int SPARK = 5;
const int DROP = 6;
const int CURL = 7;

varying flat vec4 v_c;
varying flat float v_shape;
varying flat float v_seed;
varying flat float v_floor;                              // puffs thin out towards it instead of being cut off
varying vec2 v_p;
varying float v_u;
varying flat vec3 v_lit;
varying vec3 v_w;
varying float v_turn;

vec3 fly(vec3 o, vec3 vel, float g, float d, float t) {
	float e = (1.0 - exp(-d * t)) / d;
	return o + vel * e + vec3(0.0, -g * (t - e) / d, 0.0);
}

void vertex() {
	vec3 vel = MODEL_MATRIX[0].xyz;
	vec3 a = MODEL_MATRIX[1].xyz;
	vec3 b = MODEL_MATRIX[2].xyz;
	vec3 o = MODEL_MATRIX[3].xyz;
	vec4 k = INSTANCE_CUSTOM;
	float t = g_time - a.z;
	v_u = t / max(a.y, 0.001);
	v_c = COLOR;
	v_seed = k.y;
	float stretch = floor(k.x / 32.0);
	v_shape = k.x - 32.0 * stretch;
	v_floor = k.z;
	int shape = int(v_shape + 0.5);
	vec2 q = VERTEX.xy * 2.0;
	v_p = q;
	v_turn = 1.0;
	v_lit = vec3(1.0);
	v_w = o;
	if (v_u < 0.0 || v_u >= 1.0 || a.y <= 0.0) {
		POSITION = vec4(2.0, 2.0, 2.0, 1.0);
	} else {
		float d = max(b.y, 0.0001);
		float g = b.x;
		vec3 p = fly(o, vel, g, d, t);
		float lies = 0.0;
		float th = t;
		if (g > 0.0 && p.y < k.z && (shape == SCRAP || shape == DROP || shape == CURL)) {          // when did it land?
			float lo = 0.0;
			float hi = t;
			for (int i = 0; i < 9; i++) {
				float m = 0.5 * (lo + hi);
				if (fly(o, vel, g, d, m).y < k.z) { hi = m; } else { lo = m; }
			}
			th = hi;
			p = fly(o, vel, g, d, th);
			p.y = k.z + 0.012 + 0.02 * k.y;
			lies = smoothstep(0.0, 0.12, t - th);
		}
		vec3 v = vel * exp(-d * th) + vec3(0.0, -g * (1.0 - exp(-d * th)) / d, 0.0);
		vec3 right = (INV_VIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz;
		vec3 up = (INV_VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		vec3 eye = CAMERA_POSITION_WORLD;
		float size = a.x;
		vec3 w;
		if (shape == SCRAP || shape == CURL) {
			// a real little sheet, tumbling
			p.xz += (1.0 - lies) * 0.22 * vec2(sin(th * (2.0 + k.y * 3.0) + k.y * 40.0), cos(th * (2.3 + k.y * 2.0) + k.y * 70.0)) * min(th, 1.0);
			float s1 = b.z * th + k.y * TAU * 7.0;
			float s2 = b.z * 1.37 * th + k.y * TAU * 3.0;
			vec3 x = vec3(cos(s1), 0.0, sin(s1));
			vec3 y = normalize(vec3(-sin(s1) * sin(s2), cos(s2), cos(s1) * sin(s2)));
			x = normalize(mix(x, vec3(cos(k.y * 50.0), 0.0, sin(k.y * 50.0)), lies));
			y = normalize(mix(y, vec3(-x.z, 0.06, x.x), lies));
			vec3 n = normalize(cross(x, y));
			vec2 r = q * vec2(1.0, 0.45 + 0.9 * fract(k.y * 7.7));
			if (shape == CURL) {                                                               // a streamer: long and curled
				r = vec2(q.x * 0.22, q.y * 3.0);
			}
			size *= smoothstep(0.0, 0.03, v_u) * (1.0 - smoothstep(0.86, 1.0, v_u));
			w = p + (x * r.x + y * r.y) * size;
			if (shape == CURL) {
				w += n * sin(q.y * 4.0 + k.y * 9.0) * size * 0.7 * (1.0 - 0.8 * lies);
			}
			n *= sign(dot(n, eye - p) + 0.0001);
			v_turn = 1.0;
			vec3 lk = cube(grid_key, p, n, 1.5);
			v_lit = g_key.rgb * (lamp_seen(p) * max(dot(n, LAMP), 0.0) + 0.2 * lk.r) + g_sky.rgb * lk.g + g_street.rgb * lk.b + cube(grid_neon, p, n, 3.0) * g_fog_k.z + moving_light(p, n) + 0.04;
		} else if (shape == STREAK) {
			vec3 dir = normalize(v + vec3(0.0, 0.0001, 0.0));
			vec3 side = normalize(cross(dir, eye - p));
			float long_ = size * (1.0 + stretch * 0.05 * length(v));
			w = p + dir * (q.x - 0.7) * long_ + side * q.y * size * 0.5;
		} else if (shape == RING) {
			float ax = k.w;
			vec3 n = vec3(sin(ax * TAU) * sqrt(max(1.0 - k.z * k.z, 0.0)), k.z, cos(ax * TAU) * sqrt(max(1.0 - k.z * k.z, 0.0)));
			vec3 x = normalize(cross(abs(n.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0), n));
			vec3 y = cross(n, x);
			size *= mix(0.2, 1.0, 1.0 - pow(1.0 - v_u, 3.0));
			w = p + (x * q.x + y * q.y) * size;
		} else {
			float ang = b.z * th + k.y * TAU;
			vec2 r = vec2(q.x * cos(ang) - q.y * sin(ang), q.x * sin(ang) + q.y * cos(ang));
			if (shape == PUFF) {
				size *= 0.35 + 0.9 * sqrt(v_u);
				vec3 lk = cube(grid_key, p, vec3(0.0, 1.0, 0.0), 1.5);
				v_lit = g_key.rgb * lamp_seen(p) * 0.55 + g_sky.rgb * lk.g + g_street.rgb * lk.b + cube(grid_neon, p, vec3(0.0, 1.0, 0.0), 3.0) * g_fog_k.z + moving_light(p, normalize(eye - p)) + 0.03;
			} else if (shape == STAR) {
				size *= smoothstep(0.0, 0.10, v_u) * (1.0 - v_u * v_u);
			} else {
				size *= 1.0 - smoothstep(0.6, 1.0, v_u);
			}
			w = p + (right * r.x + up * r.y) * size + normalize(eye - p) * min(size * 0.3, 0.3);
		}
		v_w = w;
		POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
	}
}

void fragment() {
	int shape = int(v_shape + 0.5);
	vec2 p = v_p;
	float r = length(p);
	float w = fwidth(r) * 1.2 + 0.001;
	float a = 0.0;
	float add = 0.0;
	vec3 col = v_c.rgb * v_c.rgb;
	vec3 c = col * v_lit;
	float glow = v_c.a;
	if (shape == SCRAP) {
		float n = 0.10 * noise1(atan(p.y, p.x) * 3.0 + v_seed * 60.0) * step(0.5, fract(v_seed * 13.0));
		a = smoothstep(w, -w, max(abs(p.x), abs(p.y)) - 0.95 + n);
		c *= 0.93 + 0.14 * step(p.x, 0.0);
	} else if (shape == CURL) {
		a = 1.0;
		c *= 0.8 + 0.4 * abs(sin(p.y * 4.0 + v_seed * 9.0));
	} else if (shape == PUFF) {
		float n = 0.0;
		for (int i = 0; i < 4; i++) {
			float f = float(i) * 1.7 + v_seed * 40.0;
			n = max(n, 1.0 - length(p - vec2(cos(f), sin(f)) * 0.42) / 0.55);
		}
		n = max(n, 1.0 - r / 0.6);
		a = smoothstep(0.0, 0.45, n) * (1.0 - smoothstep(0.25, 1.0, v_u)) * 0.55;
		a *= smoothstep(0.3, 1.6, length(CAMERA_POSITION_WORLD - v_w)) * smoothstep(-0.02, 0.5, v_w.y - v_floor);
	} else if (shape == STREAK) {
		float x = (p.x + 1.0) * 0.5;
		a = smoothstep(1.0, 0.0, abs(p.y) / max(x, 0.03)) * x * (1.0 - v_u * 0.6);
		add = 0.8;
	} else if (shape == STAR) {
		float an = atan(p.x, p.y) + v_seed * TAU;
		float m = abs(fract(an / TAU * 7.0 + 0.5) - 0.5) * 2.0;
		a = smoothstep(w * 2.0, -w * 2.0, r - mix(0.96, 0.30, pow(m, 0.6)));
		a = max(a, exp(-r * r * 5.0) * 0.8);
		add = 1.0;
	} else if (shape == RING) {
		float th = mix(0.30, 0.03, v_u);
		a = smoothstep(w, -w, abs(r - 0.86) - th * 0.5) * (1.0 - v_u * v_u);
		add = 0.6;
	} else if (shape == SPARK) {
		a = exp(-r * r * 7.0);
		add = 1.0;
	} else {
		a = smoothstep(w, -w, r - 0.6);
	}
	if (a < 0.004) {
		discard;
	}
	c = mix(c, col * 2.4, glow);
	c = mix(c, in_haze(c, v_w, CAMERA_POSITION_WORLD), 1.0 - glow * 0.7);
	ALBEDO = finish(c) * a;
	ALPHA = a * (1.0 - add * glow);
}
