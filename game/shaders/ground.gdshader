shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// The page itself, seen from above.
#include "paper.gdshaderinc"
uniform vec4 page_t;
uniform vec4 page_p;
uniform vec4 col_near : source_color;
uniform vec4 col_far : source_color;
uniform vec4 col_mark : source_color;       // stripes, road markings, foam
uniform int style = 0;                      // 0 mown stripes, 1 corrugated, 2 street, 3 water, 4 cloud, 5 dust
uniform int pat = 0;
uniform float pat_a = 1.0;
uniform float z_front = 3.2;
uniform float z_back = -13.0;
uniform sampler2DArray patterns : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
varying vec3 wp;
varying float dist;

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	p.y += page_height(p.x, page_t, page_p);
	wp = p;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(p, 1.0)).xyz;
	dist = -(VIEW_MATRIX * vec4(p, 1.0)).z;
}

void fragment() {
	float u = clamp((z_front - wp.z) / (z_front - z_back), 0.0, 1.0);
	vec3 col = mix(col_near.rgb, col_far.rgb, u);
	vec4 f = texture(fibre, wp.xz * vec2(0.22, 0.35));
	if (style == 0) {
		float k = wp.x * 0.22 + wp.z * 0.55;
		float s = smoothstep(-0.04, 0.04, sin(k * 3.14159));
		col = mix(col, col_mark.rgb, s * 0.55);
	} else if (style == 1) {
		col *= 0.95 + 0.05 * cos(wp.x * 6.2831 / 0.16);
	} else if (style == 2) {
		// pavement behind, road in front with a dashed line
		float road = smoothstep(-1.55, -1.50, wp.z);
		vec3 tarmac = col_near.rgb;
		float dash = step(0.45, fract(wp.x / 4.0)) * step(abs(wp.z - 1.25), 0.09);
		tarmac = mix(tarmac, col_mark.rgb, dash * 0.9);
		vec3 walk = col_far.rgb * (0.94 + 0.06 * step(0.03, abs(fract(wp.x / 1.6) - 0.5) - 0.47 + 0.03));
		col = mix(walk, tarmac, road);
		col = mix(col, col_mark.rgb, (1.0 - smoothstep(0.0, 0.10, abs(wp.z + 1.55))) * 0.75);
	} else if (style == 3) {
		float k = sin(wp.x * 1.3 - g_time * 1.4 + sin(wp.z * 1.7) * 1.4) * sin(wp.z * 2.6 + g_time * 0.6);
		col = mix(col, col_mark.rgb, smoothstep(0.55, 0.62, k) * 0.55);
	} else if (style == 5) {
		float k = f.g + 0.4 * (f.b - 0.5);
		col = mix(col, col_mark.rgb, smoothstep(0.62, 0.64, k) * 0.35);
	}
	if (pat > 0) {
		vec4 ink = texture(patterns, vec3(wp.xz / 1.28, float(pat)));
		col = mix(col * mix(vec3(1.0), ink.rgb, pat_a), vec3(1.0), ink.a * pat_a);
	}
	col *= 1.0 + (f.r - 0.5) * 0.18 + (f.g - 0.5) * 0.16;
	ALBEDO = foggy(col * g_sun.rgb * (1.04 - 0.16 * u), dist);
}
