shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// A breath of dusk right behind the letter, so that white paper always stands out from a busy street.
uniform float dark = 0.4;

void fragment() {
	float r = length(UV * 2.0 - 1.0);
	ALBEDO = vec3(0.016, 0.012, 0.055);
	ALPHA = pow(clamp(1.0 - r, 0.0, 1.0), 1.35) * dark;
}
