shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Backdrop. The Moon is always there, and every world it is bigger.
#include "paper.gdshaderinc"
uniform vec4 col_top : source_color;
uniform vec4 col_mid : source_color;
uniform vec4 col_low : source_color;
uniform vec4 col_sun : source_color;
uniform vec4 col_moon : source_color = vec4(1.0, 0.97, 0.88, 1.0);
uniform vec3 sun = vec3(-0.42, 0.52, 0.10);        // x, y in half heights, radius
uniform vec3 moon = vec3(0.86, 0.66, 0.05);
uniform float moon_a = 0.5;
uniform float moon_phase = 0.0;
uniform float rays = 0.5;
uniform float stars = 0.0;
uniform int pat = 0;
uniform float pat_a = 0.0;
uniform float horizon = -0.4;
uniform float aspect = 1.78;
uniform sampler2DArray patterns : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
varying vec2 q;

void vertex() { q = UV * 2.0 - 1.0; q.y = -q.y; q.x *= aspect; }

float disc(vec2 p, float r, float px) { return clamp((r - length(p)) / px + 0.5, 0.0, 1.0); }

void fragment() {
	float px = length(vec2(dFdx(q.x), dFdy(q.x)));
	vec2 slide = g_cam.xy * vec2(0.0012, 0.004);
	float v = (q.y - horizon) / (1.0 - horizon);
	vec3 col = mix(col_low.rgb, col_mid.rgb, smoothstep(0.0, 0.45, v));
	col = mix(col, col_top.rgb, smoothstep(0.35, 1.15, v));
	if (rays > 0.0) {
		vec2 r = q - sun.xy;
		float a = atan(r.y, r.x) / 6.2831 * 18.0 + g_time * 0.012;
		float s = smoothstep(0.0, 0.02 + px / max(length(r), 0.1), abs(fract(a) - 0.5) - 0.25);
		// light adds, it never muddies: screen blend
		float k = s * rays * 0.20 * exp(-length(r) * 0.55) + rays * 0.60 * exp(-length(r) * 2.4);
		col = 1.0 - (1.0 - col) * (1.0 - mix(col_sun.rgb, vec3(1.0), 0.25) * k);
	}
	vec2 uv = q * 0.9 + slide;
	if (pat > 0) {
		vec4 ink = texture(patterns, vec3(uv * vec2(1.0, -1.0) * 1.5, float(pat)));
		col = mix(col * mix(vec3(1.0), ink.rgb, pat_a), vec3(1.0), ink.a * pat_a);
	}
	if (stars > 0.0) {
		for (int i = 0; i < 2; i++) {
			vec2 g = uv * (3.2 + float(i) * 2.7) + float(i) * 7.7;
			vec2 c = floor(g);
			float r = h21(c);
			vec2 o = fract(g) - 0.5 - (vec2(h21(c + 3.1), h21(c + 8.4)) - 0.5) * 0.7;
			float size = mix(0.018, 0.055, r * r);
			float tw = 0.6 + 0.4 * sin(g_time * (0.8 + r * 2.0) + r * 60.0);
			float four = max(0.0, 1.0 - (abs(o.x) * abs(o.y) * 900.0 / (size * 40.0) + length(o) / (size * 2.6)));
			col += vec3(1.0, 0.93, 0.76) * four * four * tw * stars * step(0.35, r);
		}
	}
	// sun: two discs of paper, one on the other
	if (sun.z > 0.0) {
		vec2 s = q - sun.xy;
		float sh = exp(-max(length(s - vec2(0.012, -0.018)) - sun.z * 1.18, 0.0) / 0.03) * 0.10;
		col *= 1.0 - sh * g_sun.a;
		col = mix(col, mix(col_sun.rgb, vec3(1.0), 0.35), disc(s, sun.z * 1.18, px));
		col *= 1.0 - 0.12 * g_sun.a * exp(-max(length(s - vec2(0.008, -0.012)) - sun.z * 0.9, 0.0) / 0.015) * disc(s, sun.z * 1.18, px);
		col = mix(col, col_sun.rgb, disc(s, sun.z * 0.90, px));
	}
	// moon
	vec2 m = (q - moon.xy + slide * 0.3) / moon.z;
	float r = length(m);
	float body = clamp((1.0 - r) * moon.z / px + 0.5, 0.0, 1.0);
	vec4 f2 = texture(fibre, m * 0.22 + 0.3);
	float pits = 0.0;
	pits += smoothstep(0.30, 0.27, length(m - vec2(-0.35, 0.25)));
	pits += smoothstep(0.20, 0.17, length(m - vec2(0.30, 0.42)));
	pits += smoothstep(0.24, 0.21, length(m - vec2(0.22, -0.34)));
	pits += smoothstep(0.13, 0.10, length(m - vec2(-0.30, -0.45)));
	pits += smoothstep(0.10, 0.07, length(m - vec2(0.62, 0.02)));
	vec3 mc = col_moon.rgb * (1.0 - 0.11 * pits) * (1.0 + (f2.g - 0.5) * 0.25);
	mc *= 0.88 + 0.16 * dot(normalize(vec3(m, 1.0)), vec3(-0.45, 0.6, 0.6));
	float halo = exp(-max(r - 1.0, 0.0) * 2.2) * 0.30 * moon_a;
	col = mix(col, col_moon.rgb, halo * (1.0 - body) * (0.25 + 0.75 * stars));
	col = mix(col, mc, body * moon_a);

	vec4 f = texture(fibre, uv * 0.8);
	col *= 1.0 + (f.r - 0.5) * 0.09 + (f.g - 0.5) * 0.07 + (f.b - 0.5) * 0.06;
	ALBEDO = col;
}
