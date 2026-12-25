shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Soft shadow lying on the page. The quad is flat; the page may slope.
#include "paper.gdshaderinc"
uniform vec4 page_t;
uniform vec4 page_p;
varying float a;
void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	p.y += page_height(p.x, page_t, page_p);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(p, 1.0)).xyz;
	a = INSTANCE_CUSTOM.x;
	float hw = g_cam.z * (g_cam.w - p.z) / g_cam.w;
	a *= smoothstep(0.0, 0.25, (hw * g_wind.z - (MODEL_MATRIX[3].x - g_cam.x)) / (hw * 0.42));
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float r = length(q);
	ALBEDO = g_fog.rgb * vec3(0.05, 0.08, 0.12);
	ALPHA = a * g_sun.a * smoothstep(1.0, 0.15, r);
}
