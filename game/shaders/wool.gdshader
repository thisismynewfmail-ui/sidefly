shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// Threads of air in the wind tunnel. They part around the plane and curl behind it.
uniform float run = 0.0;
uniform float force = 1.0;
uniform vec4 plane = vec4(0.0);           // x, y, angle, size
varying flat vec3 v_i;
varying float v_x;
void vertex() {
	v_i = INSTANCE_CUSTOM.xyz;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_x = w.x;
	float y0 = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).y;
	float dy = y0 - plane.y;
	float dx = w.x - plane.x;
	float push = exp(-dy * dy / 9.0) * exp(-dx * dx / (dx > 0.0 ? 40.0 : 160.0));
	w.y += (dy >= 0.0 ? 1.0 : -1.0) * push * 2.3;
	float wake = smoothstep(2.0, -12.0, dx) * exp(-dy * dy / 22.0);
	w.y += wake * (0.55 * sin(w.x * 0.55 + run * 5.0 + v_i.x * 20.0) - plane.z * 3.0);
	w.y += 0.12 * sin(w.x * 0.35 + run * 2.0 + v_i.x * 9.0);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	float seg = fract(v_x * 0.030 + run * 0.42 * (0.8 + 0.5 * v_i.x) + v_i.z * 7.0);
	float dash = smoothstep(0.0, 0.06, seg) * smoothstep(0.46, 0.20, seg);
	float edge = smoothstep(23.0, 15.0, abs(v_x + 3.0));
	float y = 1.0 - pow(abs(UV.y - 0.5) * 2.0, 3.0);
	ALBEDO = mix(vec3(0.78, 0.90, 1.0), vec3(1.0, 0.80, 0.90), v_i.x);
	ALPHA = dash * edge * y * (0.20 + 0.20 * clamp(force, 0.0, 2.0));
}
