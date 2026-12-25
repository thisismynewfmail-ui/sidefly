shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_opaque, depth_prepass_alpha, shadows_disabled, ambient_light_disabled, fog_disabled;
// A cut-out of the pop-up map. lit 0 is a dark shape, 1 a district with its lights on; in between they come on one by one.

#include "scrap.gdshaderinc"

uniform sampler2D pic : source_color, filter_linear_mipmap, repeat_disable;
uniform float lit = 1.0;
uniform float dim = 1.0;

void fragment() {
	vec4 t = texture(pic, UV);
	vec3 c = linear(t.rgb);
	float hi = max(c.r, max(c.g, c.b));
	float lo = min(c.r, min(c.g, c.b));
	float glow = smoothstep(0.22, 0.75, hi - 0.4 * lo) * smoothstep(0.15, 0.6, (hi - lo) / max(hi, 0.01));
	float on = smoothstep(0.0, 0.18, lit * 1.25 - UV.x * 0.8 - hash2(floor(UV * vec2(26.0, 18.0))) * 0.25);
	float buzz = mix(step(0.45, noise1(g_time * 22.0 + UV.x * 40.0)), 1.0, smoothstep(0.55, 1.0, on));
	vec3 dark = vec3(0.012, 0.016, 0.05) + vec3(0.05, 0.07, 0.16) * smoothstep(0.55, 0.95, lo);
	vec3 day = c * (g_key.rgb * 0.62 + g_sky.rgb * 0.62) * dim + c * glow * 1.35 * buzz * (0.92 + 0.08 * g_beat.x);
	ALBEDO = finish(mix(dark, day, on));
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.35;
}
