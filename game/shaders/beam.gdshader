shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
#include "scrap.gdshaderinc"
uniform vec4 col = vec4(0.55, 1.0, 0.45, 1.0);

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, UV.y);
	float w = mix(0.24, 0.92, p.y);
	float e = 1.0 - abs(p.x) / w;
	float rings = 0.62 + 0.38 * sin((p.y * 9.0 + g_time * 2.6 + abs(p.x) * abs(p.x) * 1.5) * TAU);
	float a = smoothstep(0.0, 0.10, e) * (0.30 + 0.35 * rings) * smoothstep(1.0, 0.72, p.y) * smoothstep(0.0, 0.03, p.y);
	a += smoothstep(0.05, 0.0, abs(e - 0.03)) * 0.5 * smoothstep(1.0, 0.8, p.y);
	ALBEDO = linear(col.rgb) * a * 0.8;
}
