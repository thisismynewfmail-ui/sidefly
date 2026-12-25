shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// An enamel plate like the ones house numbers are painted on: blue, a white line around it, two screws, chipped corners.
#include "res://shaders/scrap.gdshaderinc"

uniform vec2 size = vec2(3.0, 1.2);
uniform vec4 col : source_color = vec4(0.09, 0.27, 0.62, 1.0);
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
varying vec3 pw;

void vertex() {
	pw = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float box(vec2 p, vec2 b, float r) {
	vec2 q = abs(p) - b + r;
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

void fragment() {
	vec2 p = (UV - 0.5) * size * vec2(1.0, -1.0);
	vec2 h = size * 0.5 - 0.10;
	vec4 f = texture(fibre, pw.xy * 0.23);
	float d = box(p, h, 0.20) + (f.g - 0.5) * 0.030;
	float w = max(fwidth(d), 0.002);
	float plate = 1.0 - smoothstep(-w, w, d);
	float line = smoothstep(w, -w, abs(d + 0.13) - 0.030);
	float screw = 1e3;
	for (int i = 0; i < 2; i++) {
		screw = min(screw, length(p - vec2((i == 0 ? -1.0 : 1.0) * (h.x - 0.32), 0.0)));
	}
	vec3 c = mix(linear(col.rgb), vec3(0.86, 0.85, 0.78), line);
	c = mix(c, vec3(0.05, 0.035, 0.03), smoothstep(0.10 + w, 0.10 - w, screw));
	c = mix(c, vec3(0.55, 0.36, 0.12), smoothstep(0.07 + w, 0.07 - w, screw));
	float bevel = clamp((d + 0.10) * 9.0, 0.0, 1.0);
	float shade = 0.80 + 0.30 * p.y / h.y + bevel * (p.y - p.x * 0.3 > 0.0 ? 0.45 : -0.35);
	vec3 l = g_key.rgb * 0.62 * shade + g_sky.rgb * 0.85 + g_street.rgb * 0.35 + 0.05;
	float gloss = smoothstep(0.10, 0.0, abs(p.x * 0.5 + p.y - 0.42 * h.y)) * 0.20;
	c = c * l + g_key.rgb * gloss * plate;
	float drop = smoothstep(0.16, -0.10, box(p - vec2(0.05, -0.09), h, 0.22)) * 0.55;
	ALPHA = mix(drop, 1.0, plate);
	ALBEDO = finish(mix(vec3(0.0), c, plate));
}
