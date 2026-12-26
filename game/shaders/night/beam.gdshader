shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The Inspector's light in the dust: a thin red sheet that sweeps through the air.
#include "../scrap.gdshaderinc"
uniform float power = 1.0;
varying vec3 v_w;
void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float r = UV.y;
	float edge = smoothstep(0.0, 0.16, UV.x) * smoothstep(1.0, 0.84, UV.x);
	float dust = 0.55 + 0.45 * noise1(v_w.x * 1.7 + g_time * 1.1 + 5.0 * noise1(v_w.y * 1.3 - g_time * 0.7) + v_w.z * 1.3);
	float lines = 0.75 + 0.25 * sin(UV.x * 90.0 + g_time * 30.0);
	float near = smoothstep(0.3, 2.5, length(CAMERA_POSITION_WORLD - v_w));
	ALBEDO = vec3(1.0, 0.10, 0.06) * edge * dust * lines * near * power * (0.55 * exp(-r * 5.0) + 0.20) * 0.75;
}
