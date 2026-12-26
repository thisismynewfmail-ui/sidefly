shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// A soft dark spot on the floor under somebody.
varying vec2 v_p;
varying float v_a;
void vertex() {
	v_p = UV * 2.0 - 1.0;
	v_a = COLOR.a;
}
void fragment() {
	float r = length(v_p);
	float a = exp(-r * r * 3.2) * (1.0 - smoothstep(0.8, 1.0, r));
	ALBEDO = vec3(0.020, 0.012, 0.045);
	ALPHA = a * v_a;
}
