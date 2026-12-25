shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Fire cut from cellophane: three hard-edged layers, licking backwards.
#include "scrap.gdshaderinc"

uniform float power = 1.0;

void fragment() {
	vec2 p = vec2(1.0 - UV.x, UV.y * 2.0 - 1.0);           // 0 at the nozzle
	float n = noise1(p.x * 5.0 + g_time * 16.0) * 0.6 + noise1(p.x * 11.0 + g_time * 29.0) * 0.4;
	float y = p.y + (n - 0.5) * 0.5 * p.x;
	float w = sqrt(max(p.x + 0.04, 0.0)) * (1.0 - p.x / (0.55 + 0.45 * power + 0.12 * n)) * 1.35;
	float a = smoothstep(0.0, 0.05, w - abs(y));
	float b = smoothstep(0.0, 0.05, w * 0.62 - abs(y) - 0.02);
	float c = smoothstep(0.0, 0.05, w * 0.34 - abs(y) - 0.04);
	vec3 col = vec3(1.0, 0.16, 0.05) * a;
	col = mix(col, vec3(1.0, 0.55, 0.08), b);
	col = mix(col, vec3(1.0, 0.95, 0.75), c);
	ALBEDO = finish(col * 1.4) * a;
	ALPHA = a * 0.85;
}
