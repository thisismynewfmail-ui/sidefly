shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// Chalk protractor. 20 metres across, the hand in the middle.
#include "scrap.gdshaderinc"

uniform float sweet = 0.2;
uniform float show = 0.0;
uniform vec2 pull = vec2(0.0);
uniform float draw = 0.0;

float chalk(vec2 p, float d, float w) {
	float n = noise1(p.x * 9.0 + p.y * 17.0) * 0.5 + hash2(floor(p * 22.0)) * 0.5;
	return smoothstep(w, w * 0.45, abs(d)) * (0.55 + 0.45 * step(0.28, n));
}

void fragment() {
	vec2 p = (UV - 0.5) * vec2(20.0, -20.0);
	float r = length(p);
	float a = atan(p.y, p.x);
	float R = 6.1 + 0.8 * (1.0 - show) * (1.0 - show);
	float deg = degrees(a);
	float sweep = smoothstep(-36.0, -34.0, deg) * (1.0 - smoothstep(80.0, 82.0, deg)) * step(deg, -40.0 + 125.0 * show);
	// ticks every five degrees, longer every fifteen
	float t5 = abs(fract(deg / 5.0 + 0.5) - 0.5) * 5.0 * 0.01745 * r;
	float big = step(abs(fract(deg / 15.0 + 0.5) - 0.5) * 15.0, 1.0);
	float len = mix(0.35, 0.75, big);
	float ink = chalk(p, t5, mix(0.045, 0.07, big)) * step(R, r) * step(r, R + len) * sweep;
	ink = max(ink, chalk(p, r - R, 0.05) * sweep * 0.8);
	vec3 col = vec3(1.0, 0.98, 0.92);
	// the good wedge
	float da = abs(a - sweet);
	float wedge = smoothstep(0.0705, 0.066, da) * smoothstep(R - 1.7, R - 0.2, r) * smoothstep(R + 1.02, R + 0.98, r);
	float edge = smoothstep(0.012, 0.004, abs(da - 0.069)) * step(R - 0.2, r) * step(r, R + 1.0);
	float pulse = 0.75 + 0.25 * sin(g_time * 5.0);
	vec3 blue = vec3(0.20, 0.62, 1.0);
	col = mix(col, blue * 1.5, clamp(wedge + edge, 0.0, 1.0));
	float o = max(ink * 0.72, (wedge * 0.50 * pulse + edge) * show);
	// a small arrow head pointing out of the wedge
	vec2 q = vec2(dot(p, vec2(cos(sweet), sin(sweet))), dot(p, vec2(-sin(sweet), cos(sweet))));
	float tip = step(abs(q.y), 0.42 * (1.0 - (q.x - R - 1.25) / 0.7)) * step(R + 1.25, q.x) * step(q.x, R + 1.95);
	col = mix(col, blue * 1.6, tip);
	o = max(o, tip * show * pulse);
	// pulled back: a dashed line shows where letting go will send it
	if (draw > 0.01) {
		vec2 d = normalize(-pull);
		vec2 s = vec2(dot(p, d), dot(p, vec2(-d.y, d.x)));
		float L = 2.2 + 7.0 * draw;
		float along = fract(s.x * 1.1 - g_time * 2.2);
		float line = smoothstep(0.075, 0.045, abs(s.y)) * step(0.45, along) * step(0.6, s.x) * step(s.x, L);
		float back = smoothstep(0.05, 0.03, abs(s.y)) * step(-length(pull), s.x) * step(s.x, 0.0) * 0.6;
		col = mix(col, vec3(1.0), line);
		o = max(o, max(line, back) * draw);
	}
	if (o < 0.004) { discard; }
	ALBEDO = finish(col * 1.1);
	ALPHA = o * show;
}
