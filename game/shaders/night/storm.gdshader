shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// All the dead letters of the Moon post leave their shelves and go where they always wanted to go.
//   instance custom: angle 0..1, height of its shelf, when it leaves, seed
#include "night.gdshaderinc"

uniform sampler2D letters : filter_linear_mipmap, repeat_disable;
uniform float since = -1.0;                       // when the tube was started
uniform vec3 middle = vec3(47.0, 7.0, -39.8);
uniform float wide = 17.3;
uniform float pull = 1.0;

varying flat float v_seed;
varying vec3 v_w;
varying float v_fade;

void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	v_seed = k.w;
	float t = g_time - since - k.z;
	float life = 7.0 + 3.0 * k.w;
	float round_ = floor(max(t, 0.0) / life);
	float u = t - round_ * life;
	v_fade = 1.0;
	if (since < 0.0 || t < 0.0) {
		POSITION = vec4(2.0, 2.0, 2.0, 1.0);
		v_w = vec3(0.0);
	} else {
		float a = (k.x + 0.37 * round_) * TAU;
		float h = round_ < 0.5 ? k.y : 0.6 + 3.0 * k.w;
		float away = smoothstep(0.0, 2.2, u);
		float r = mix(wide, 5.2 + 7.0 * fract(k.w * 7.3), away) * (1.0 - 0.45 * smoothstep(3.0, life, u));
		a += (0.25 * u + 0.16 * u * u) * mix(0.8, 1.25, k.w);
		float y = h + 0.35 * sin(u * 3.0 + k.w * 40.0) * away + (0.55 * u * u + 0.055 * u * u * u) * pull;
		vec3 c = middle + vec3(cos(a) * r, y, sin(a) * r);
		float s1 = (u * 2.3 + k.w * 30.0) * away + a * (1.0 - away);
		float s2 = (u * 3.1 + k.w * 70.0) * away;
		vec3 x = vec3(cos(s1), 0.0, sin(s1));
		vec3 yy = normalize(vec3(-sin(s1) * sin(s2), cos(s2), cos(s1) * sin(s2)));
		float size = mix(0.38, 0.62, fract(k.w * 3.7)) * smoothstep(0.0, 0.2, u);
		float bend = 0.22 * sin(u * 9.0 + k.w * 20.0) * away;
		vec3 n = cross(x, yy);
		v_w = c + (x * VERTEX.x * 1.45 + yy * VERTEX.y + n * bend * (VERTEX.x * VERTEX.x * 4.0 - 0.5)) * 2.0 * size;
		v_fade = 1.0 - smoothstep(60.0, 90.0, v_w.y - middle.y);
		POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(v_w, 1.0);
	}
}

void fragment() {
	if (v_fade < 0.05) {
		discard;
	}
	vec3 n = normalize(cross(dFdy(v_w), dFdx(v_w)));
	vec3 v = normalize(CAMERA_POSITION_WORLD - v_w);
	n *= sign(dot(n, v) + 1e-5);
	vec3 paper;
	float pick = fract(v_seed * 11.3);
	if (pick < 0.5) {                               // a sheet somebody wrote on
		float cell = floor(v_seed * 7.99);
		paper = linear(texture(letters, (vec2(mod(cell, 4.0), floor(cell / 4.0)) + clamp(UV.yx, vec2(0.01), vec2(0.99))) / vec2(4.0, 2.0)).rgb);
	} else {                                        // an envelope
		vec3 c = pick < 0.65 ? vec3(0.90, 0.84, 0.70) : (pick < 0.8 ? vec3(0.70, 0.78, 0.86) : (pick < 0.9 ? vec3(0.78, 0.58, 0.34) : vec3(0.92, 0.55, 0.52)));
		float flap = abs(UV.x - 0.5) * 1.1 + UV.y;
		paper = c * (1.0 - 0.22 * smoothstep(0.02, 0.0, abs(flap - 0.56)));
		vec2 q = (UV - vec2(0.84, 0.22)) * vec2(1.45, 1.0);
		if (FRONT_FACING) {
			paper = mix(c, vec3(0.12, 0.18, 0.40), step(max(abs(q.x), abs(q.y)), 0.13));
			paper *= 1.0 - 0.6 * step(abs(fract(UV.y * 7.0) - 0.5), 0.10) * step(0.45, UV.y) * step(UV.y, 0.85) * step(0.35, UV.x) * step(UV.x, 0.8);
		}
	}
	vec3 lk = cube(grid_key, v_w, n, 1.5);
	vec3 lb = cube(grid_key, v_w, -n, 1.5);
	vec3 light = g_key.rgb * (lamp_seen(v_w) * (max(dot(n, LAMP), 0.0) + 0.3 * max(-dot(n, LAMP), 0.0)) + 0.25 * lk.r) + g_sky.rgb * mix(lk.g, lb.g, 0.3) + g_street.rgb * lk.b
		+ mix(cube(grid_neon, v_w, n, 3.0), cube(grid_neon, v_w, -n, 3.0), 0.3) * g_fog_k.z + moving_light(v_w, n);
	float up = clamp((v_w.y - middle.y) / 45.0, 0.0, 1.0);
	light += vec3(1.0, 0.92, 0.72) * (0.25 + 0.9 * up);                    // the nearer to the Moon, the brighter
	vec3 c = paper * light;
	c = mix(c, in_haze(c, v_w, CAMERA_POSITION_WORLD), haze * 0.6);
	ALBEDO = finish(c);
}
