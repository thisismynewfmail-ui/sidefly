shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// A soft round light, in the colour of the instance.

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = pow(max(1.0 - r, 0.0), 2.2);
	ALBEDO = COLOR.rgb * a;
}
