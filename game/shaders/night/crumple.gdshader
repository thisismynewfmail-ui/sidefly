shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// A letter that somebody crumpled up. The net of the paper has five shapes (art/night_crumple.py), and it is always on its way from
// one to another. Its folds are flat facets, so the light needs no normals of the net; the fine ones come from a picture.
//   instance custom: shape it comes from, shape it goes to, how far 0..1, step of its feet
//   instance colour: letter 0..7 / 8, how freshly it was hit, how wide the tear is, how much it flutters
#include "night.gdshaderinc"

uniform sampler2D shapes : filter_nearest, repeat_disable;
uniform sampler2D letters : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D folds : filter_linear_mipmap_anisotropic, repeat_disable;

varying vec3 v_w;
varying float v_deep;                       // how far inside the ball
varying flat vec4 v_c;

float is_shape(float a, float b, float k, float which) {
	return (1.0 - k) * step(abs(a - which), 0.1) + k * step(abs(b - which), 0.1);
}

void vertex() {
	float a = INSTANCE_CUSTOM.x;
	float b = INSTANCE_CUSTOM.y;
	vec3 A = texelFetch(shapes, ivec2(VERTEX_ID, int(a + 0.5)), 0).xyz;
	vec3 B = texelFetch(shapes, ivec2(VERTEX_ID, int(b + 0.5)), 0).xyz;
	vec2 q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	// not every corner goes at the same time
	float late = 0.35 * hash2(floor(UV * vec2(5.0, 7.0)));
	float k = smoothstep(0.0, 1.0, clamp((INSTANCE_CUSTOM.z - late * 0.7) / (1.0 - 0.35 * 0.7), 0.0, 1.0));
	vec3 p = mix(A, B, k);
	float swell = sin(k * PI) * 0.10;
	p += normalize(p + vec3(0.001)) * swell;
	float run = is_shape(a, b, k, 2.0);
	float c = pow(abs(q.x) * abs(q.y), 1.6);
	float step_ = INSTANCE_CUSTOM.w + (q.x * q.y > 0.0 ? 0.0 : PI);
	p.z += run * c * 0.42 * cos(step_);
	p.y += run * (c * 0.40 * max(sin(step_), 0.0) + (1.0 - c) * 0.06 * sin(INSTANCE_CUSTOM.w * 2.0 + 0.8));
	float fly = COLOR.a;
	p.z += fly * 0.10 * sin(g_time * 27.0 + q.x * 2.6 + q.y * 3.7) * (abs(q.x) + abs(q.y));
	v_deep = is_shape(a, b, k, 0.0) * (1.0 - smoothstep(0.20, 0.60, length(p)));
	v_c = COLOR;
	v_w = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	VERTEX = p;
}

void fragment() {
	vec2 q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	// a tear like a mouth, with ragged edges; it closes again
	float open_ = v_c.b;
	float edge = 1.0;
	if (open_ > 0.01) {
		vec2 m = (q - vec2(0.0, -0.16)) / vec2(0.58, 0.05 + 0.30 * open_);
		float jag = 0.20 * abs(fract(q.x * 6.5) * 2.0 - 1.0) * sign(m.y) * sign(m.y) + 0.05 * hash1(floor(q.x * 34.0));
		edge = length(m) + jag - 0.92 * smoothstep(0.0, 0.12, open_);
		if (edge < 0.0) {
			discard;
		}
	}
	vec3 px = dFdx(v_w);
	vec3 py = dFdy(v_w);
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 v = normalize(eye - v_w);
	vec3 n = normalize(cross(py, px));
	n *= sign(dot(n, v) + 1e-6);
	bool front = FRONT_FACING;
	vec2 ux = dFdx(UV);
	vec2 uy = dFdy(UV);
	vec3 tx = px * uy.y - py * ux.y;
	vec3 ty = -(py * ux.x - px * uy.x);
	float hand = sign(ux.x * uy.y - ux.y * uy.x);
	float ls = max(dot(tx, tx), dot(ty, ty));
	float il = ls > 1e-24 ? inversesqrt(ls) * hand : 0.0;
	vec4 fo = texture(folds, UV);
	vec2 dn = (fo.rg * 2.0 - 1.0) * (front ? 1.0 : -1.0) * 1.25;
	vec3 nn = normalize(n + tx * il * dn.x + ty * il * dn.y);
	// the sheet
	float cell = floor(v_c.r * 8.0 + 0.5);
	vec2 at = (vec2(mod(cell, 4.0), floor(cell / 4.0)) + clamp(front ? UV : vec2(UV.x, UV.y), vec2(0.004), vec2(0.996))) / vec2(4.0, 2.0);
	vec3 ink = linear(textureGrad(letters, at, ux / vec2(4.0, 2.0), uy / vec2(4.0, 2.0)).rgb);
	vec3 paper = mix(vec3(0.88, 0.85, 0.76), ink, front ? 1.0 : 0.13);
	paper = mix(paper, paper * vec3(0.72, 0.64, 0.50), 0.55 * (1.0 - fo.a));                  // dirt in the folds
	paper = mix(paper, vec3(0.95, 0.93, 0.87), fo.b * 0.35);                                    // ink worn off their ridges
	paper *= mix(1.0, 0.55, smoothstep(0.14, 0.0, edge) * step(open_, 1.0) * step(0.01, open_));
	// light, some of it from behind: paper is thin
	float seen = lamp_seen(v_w);
	vec3 light = g_key.rgb * seen * (max(dot(nn, LAMP), 0.0) + 0.30 * max(-dot(nn, LAMP), 0.0));
	vec3 lk = cube(grid_key, v_w, nn, 1.5);
	vec3 lb = cube(grid_key, v_w, -nn, 1.5);
	light += g_sky.rgb * mix(lk.g, lb.g, 0.25) + g_street.rgb * mix(lk.b, lb.b, 0.3);
	light += mix(cube(grid_neon, v_w, nn, 3.0), cube(grid_neon, v_w, -nn, 3.0), 0.3) * g_fog_k.z;
	light += moving_light(v_w, nn) + 0.4 * moving_light(v_w, -nn);
	float shut = 1.0 - 0.72 * v_deep;
	vec3 c = paper * (light * shut + 0.035) * mix(1.0, fo.a, 0.5);
	c += g_key.rgb * seen * 0.05 * pow(max(dot(reflect(-v, nn), LAMP), 0.0), 8.0);
	c += scanned(v_w, nn);
	c = mix(c, vec3(1.9, 1.7, 1.45), v_c.g * 0.8);
	c = mix(c, in_haze(c, v_w, eye), haze);
	ALBEDO = finish(c);
}
