shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Shadow of the letter on the street: a soft dart.
uniform float dark = 0.5;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float w = mix(0.62, 0.06, smoothstep(-0.7, 0.8, p.x));
	float a = smoothstep(w + 0.16, w - 0.14, abs(p.y)) * smoothstep(0.86, 0.60, abs(p.x));
	ALBEDO = vec3(0.02, 0.01, 0.05);
	ALPHA = a * dark;
}
