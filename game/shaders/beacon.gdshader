shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// A shaft of violet light over something hidden: thin and bright at the foot, wide and faint high up, with motes rising in it.
#include "scrap.gdshaderinc"
uniform vec4 col = vec4(0.62, 0.36, 1.0, 1.0);

void fragment() {
	float h = 1.0 - UV.y;
	float x = UV.x * 2.0 - 1.0;
	float w = mix(0.10, 0.95, pow(h, 0.7));
	float e = 1.0 - abs(x) / w;
	float a = smoothstep(0.0, 0.55, e) * (0.30 + 0.70 * exp(-h * 5.0)) * (1.0 - smoothstep(0.55, 1.0, h));
	a += exp(-x * x / 0.0009) * exp(-h * 7.0) * 1.2;
	a *= 0.80 + 0.20 * sin(g_time * 2.1 + h * 20.0);
	// motes
	vec2 g = vec2(x / w * 3.0, h * 60.0 - g_time * 2.4);
	vec2 c = floor(g);
	vec2 f = fract(g) - 0.5;
	float r = hash2(c + 3.0);
	f.x += (r - 0.5) * 0.7;
	float mote = smoothstep(0.16, 0.0, length(f * vec2(w * 1.5, 0.5))) * step(0.62, r) * smoothstep(0.0, 0.3, e) * (1.0 - smoothstep(0.2, 0.8, h));
	ALBEDO = linear(col.rgb) * a * 0.75 + vec3(0.75, 0.6, 1.0) * mote * 0.9;
}
