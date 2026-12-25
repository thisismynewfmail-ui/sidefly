shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Dashed rings drifting inwards: this thing pulls.
#include "scrap.gdshaderinc"
uniform float inner = 0.35;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x) / TAU + 0.5;
	float k = fract(r * 4.0 + g_time * 0.55);
	float ring = smoothstep(0.10, 0.04, abs(k - 0.5));
	float dash = step(0.35, fract(a * 44.0 + g_time * 0.4));
	float o = ring * dash * smoothstep(1.0, 0.75, r) * smoothstep(inner, inner + 0.08, r);
	ALBEDO = finish(mix(vec3(0.10, 0.62, 0.50), vec3(0.9, 1.0, 0.96), 0.45) * 0.9);
	ALPHA = o * 0.55;
}
