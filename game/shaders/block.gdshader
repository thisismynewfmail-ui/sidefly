shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The front of the book: the sheet you are on, the pages under it, and a ruler printed along the edge.
#include "paper.gdshaderinc"
uniform vec4 page_t;
uniform vec4 page_p;
uniform vec4 col_top : source_color;
uniform vec4 col_page : source_color;
uniform vec4 col_ink : source_color;
uniform float thick = 0.30;
uniform float zero = 0.0;                   // the ruler counts from where this throw began
uniform float tick_a = 1.0;
uniform float tick_step = 1.0;
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
varying vec3 wp;

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	float px = max(length(vec2(dFdx(wp.x), dFdy(wp.x))), length(vec2(dFdx(wp.y), dFdy(wp.y))));
	float h = page_height(wp.x, page_t, page_p);
	vec4 f = texture(fibre, wp.xy * 0.4);
	float t2 = texture(fibre, wp.xy * 0.13).a;
	float d = h - wp.y + (f.a - 0.5) * 0.05;
	float inside = clamp(d / px + 0.5, 0.0, 1.0);
	// page edges: many thin lines, a few of them darker
	float lines = 0.5 + 0.5 * sin((d + (t2 - 0.5) * 0.012) * 6.2831 / 0.11);
	float vis = clamp(0.11 / (px * 2.6) - 0.3, 0.0, 1.0);
	float bundle = h11(floor((d + (t2 - 0.5) * 0.012) / 0.11) * 0.37);
	vec3 page = col_page.rgb * (1.0 - 0.075 * lines * vis) * (0.965 + 0.05 * bundle * vis);
	page *= 1.0 - 0.22 * smoothstep(0.8, 8.0, d);
	page *= 1.0 - 0.30 * exp(-max(d - thick, 0.0) / 0.16);
	vec3 col = page;
	// ruler
	float x = (wp.x - zero) / tick_step;
	float n = floor(x + 0.5);
	float len = mod(abs(n), 10.0) < 0.5 ? 0.95 : (mod(abs(n), 5.0) < 0.5 ? 0.62 : 0.34);
	float tick = (1.0 - smoothstep(0.022, 0.022 + px, abs(x - n) * tick_step)) * step(thick + 0.10, d) * step(d, thick + 0.10 + len * tick_step * (tick_step > 1.5 ? 0.5 : 1.0));
	col = mix(col, col_ink.rgb, tick * tick_a * step(-0.01, wp.x - zero));
	// the sheet on top
	float sheet = 1.0 - smoothstep(thick - px, thick, d + (f.a - 0.5) * 0.06);
	vec3 surf = mix(vec3(1.0, 0.99, 0.96), col_top.rgb * 0.82, smoothstep(0.07, 0.07 + px, d));
	col = mix(col, surf, sheet);
	col *= 1.0 + (f.r - 0.5) * 0.14 + (f.g - 0.5) * 0.08;
	ALBEDO = col * g_sun.rgb;
	ALPHA = inside;
}
