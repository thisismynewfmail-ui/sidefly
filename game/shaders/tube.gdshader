shader_type spatial;
render_mode unshaded, shadows_disabled, ambient_light_disabled, fog_disabled;
// A glass tube that burns up to `fill` units of its length.
#include "scrap.gdshaderinc"
uniform float length = 180.0;
uniform float fill = 0.0;
uniform vec3 col : source_color = vec3(0.21, 0.78, 1.0);
varying float v_x;
void vertex() { v_x = VERTEX.y + length * 0.5; }
void fragment() {
	float on = smoothstep(fill + 0.25, fill - 0.05, v_x);
	float f = abs(dot(normalize(NORMAL), normalize(VIEW)));
	vec3 c = linear(col);
	vec3 glass = vec3(0.03, 0.035, 0.08) + vec3(0.16) * pow(f, 14.0);
	float run = 0.88 + 0.12 * sin(v_x * 0.7 - g_time * 5.0);
	ALBEDO = finish(mix(glass, mix(c, vec3(1.0), 0.65 * smoothstep(0.4, 1.0, f)) * 2.2 * run, on));
}
