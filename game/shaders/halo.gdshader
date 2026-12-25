shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// Soft light around something that shines.
uniform vec3 col : source_color = vec3(1.0, 0.9, 0.66);
uniform float power = 0.6;
uniform float core = 0.32;
void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float g = pow(clamp(1.0 - (r - core) / (1.0 - core), 0.0, 1.0), 2.4) * smoothstep(core * 0.55, core, r);
	g = max(g, pow(clamp(1.0 - r, 0.0, 1.0), 2.0) * 0.35);
	ALBEDO = col * g * power;
}
