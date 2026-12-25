shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The airmail stripe drawn behind the letter: red, white and blue paper ribbon, thinning out to nothing.
#include "scrap.gdshaderinc"

uniform vec4 col_a = vec4(0.91, 0.22, 0.18, 1.0);
uniform vec4 col_b = vec4(0.98, 0.98, 0.96, 1.0);
uniform vec4 col_c = vec4(0.12, 0.37, 0.75, 1.0);
uniform float hot = 0.0;                 // boosted: the ribbon burns

varying vec2 v_uv;
varying float v_a;

void vertex() {
	v_uv = UV;                            // x: metres along, y: -1..1 across
	v_a = COLOR.a;
}

void fragment() {
	float k = fract((v_uv.x * 0.55 + v_uv.y * 0.16));
	vec3 c = k < 0.30 ? col_a.rgb : (k > 0.5 && k < 0.80 ? col_c.rgb : col_b.rgb);
	c = linear(c);
	c *= g_key.rgb * 0.45 + g_sky.rgb * 0.9 + 0.22;
	c *= 0.86 + 0.28 * smoothstep(-1.0, 1.0, v_uv.y);
	vec3 h = mix(vec3(2.6, 1.9, 0.7), vec3(2.4, 0.45, 0.12), smoothstep(0.0, 1.0, abs(v_uv.y)));
	c = mix(c, h, hot * (0.75 + 0.25 * sin(v_uv.x * 3.0 - g_time * 40.0)));
	float e = smoothstep(1.0, 0.82, abs(v_uv.y));
	ALBEDO = finish(c);
	ALPHA = v_a * e;
}
