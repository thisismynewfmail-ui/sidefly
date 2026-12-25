shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
#include "scrap.gdshaderinc"
uniform float length = 180.0;
uniform float fill = 0.0;
uniform vec3 col : source_color = vec3(0.21, 0.78, 1.0);
varying float v_x;
void vertex() { v_x = VERTEX.x + length * 0.5; }
void fragment() {
	float y = abs(UV.y - 0.5) * 2.0;
	float on = smoothstep(fill + 0.6, fill - 0.6, v_x);
	float g = pow(1.0 - y, 2.6) * 0.42 * on;
	g += 0.9 * exp(-0.55 * dot(vec2(v_x - fill, y * 2.1), vec2(v_x - fill, y * 2.1))) * step(0.01, fill);
	ALBEDO = col * g * (0.92 + 0.08 * sin(g_time * 5.0));
}
