shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// One sheet of the diorama: a torn silhouette with a white core, its print, and its shadow on the sheet behind.
#include "paper.gdshaderinc"

uniform int profile = 0;           // 0 hills, 1 mesas, 2 skyline, 3 waves, 4 peaks, 5 grass, 6 cloud bank, 7 kerb
uniform vec4 w1;                   // hills: amplitude, k, amplitude, k
uniform vec4 w2;                   // hills: amplitude, k, phase, phase
uniform float w3 = 0.0;            // hills: phase
uniform float base_y = 0.0;
uniform vec4 cell = vec4(6.0, 1.0, 3.0, 1.0);   // width, low, high, seed
uniform float drift = 0.0;         // the sheet slides sideways, m/s
uniform float bob = 0.0;
uniform float on_page = 0.0;       // 1 = stands on the ground
uniform vec4 page_t;
uniform vec4 page_p;

uniform vec4 col_top : source_color;
uniform vec4 col_low : source_color;
uniform float grad = 8.0;
uniform vec4 col_core : source_color = vec4(1.0, 0.99, 0.965, 1.0);
uniform float core = 0.10;
uniform int core_style = 0;        // 0 torn core, 1 corrugated card, 2 drawn line, 3 gold foil
uniform float tear = 0.06;
uniform float shadow = 0.8;
uniform float shadow_a = 0.32;
uniform int pat = 0;
uniform float pat_size = 1.28;
uniform float pat_a = 1.0;
uniform float folds = 0.035;
uniform float fold_w = 7.0;
uniform float windows = 0.0;       // lit windows (skyline)
uniform float alpha = 1.0;
uniform sampler2DArray patterns : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
uniform float fibre_size = 5.0;

varying vec3 wp;
varying float dist;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	dist = -(VIEW_MATRIX * vec4(wp, 1.0)).z;
}

float hill(float x) {
	return w1.x * sin(x * w1.y + w2.z) + w1.z * sin(x * w1.w + w2.w) + w2.x * sin(x * w2.y + w3);
}

float box(vec2 p, vec2 c, vec2 h) {
	vec2 q = abs(p - c) - h;
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
}

// Signed distance to the sheet, negative inside. tag: a number for the piece we are in.
float shape(vec2 p, float ground, out float tag) {
	tag = 0.0;
	float y = p.y - base_y - ground;
	if (profile == 0) {
		float h = hill(p.x);
		float s = (hill(p.x + 0.3) - hill(p.x - 0.3)) / 0.6;
		return (y - h) / sqrt(1.0 + s * s);
	}
	float id = floor(p.x / cell.x);
	float d = 1e5;
	if (profile == 1) {
		for (int i = -1; i <= 1; i++) {
			float n = id + float(i);
			float r1 = h11(n + cell.w), r2 = h11(n * 1.7 + cell.w + 9.0), r3 = h11(n * 2.3 + cell.w + 21.0);
			float cx = (n + 0.5 + (r1 - 0.5) * 0.5) * cell.x;
			float H = mix(cell.y, cell.z, r2);
			float hw = cell.x * mix(0.16, 0.42, r3);
			float step_y = H * mix(0.45, 0.7, r1);
			float w = hw + (y < step_y ? hw * 0.35 : 0.0) + (H - y) * 0.13;
			float e = max((abs(p.x - cx) - w) * 0.98, y - H);
			if (e < d) { d = e; tag = n; }
		}
		float low = y - cell.y * 0.32 - 0.6 * sin(p.x * 0.11 + cell.w);
		return min(d, low);
	}
	if (profile == 2) {
		for (int i = -1; i <= 1; i++) {
			float n = id + float(i);
			float r1 = h11(n + cell.w), r2 = h11(n * 1.7 + cell.w + 9.0), r3 = h11(n * 2.3 + cell.w + 21.0);
			float cx = (n + 0.5) * cell.x;
			float H = mix(cell.y, cell.z, r2 * r2 * 0.75 + r1 * 0.25);
			float hw = cell.x * mix(0.36, 0.52, r3);
			float e = box(vec2(p.x, y), vec2(cx, H * 0.5 - 30.0), vec2(hw, H * 0.5 + 30.0));
			e = min(e, box(vec2(p.x, y), vec2(cx + (r1 - 0.5) * hw, H), vec2(hw * 0.45, H * 0.10 * step(0.35, r3))));
			e = min(e, box(vec2(p.x, y), vec2(cx + (r2 - 0.5) * hw, H), vec2(cell.x * 0.012, H * 0.24 * step(0.6, r1))));
			if (e < d) { d = e; tag = n; }
		}
		return d;
	}
	if (profile == 3) {
		float hgt = cell.y;
		for (int i = -1; i <= 1; i++) {
			float n = id + float(i);
			vec2 c = vec2((n + 0.5) * cell.x, hgt - cell.x * 0.56);
			float e = length(vec2(p.x, y) - c) - cell.x * 0.56;
			if (e < d) { d = e; tag = n; }
		}
		return min(d, y - hgt + cell.x * 0.56);
	}
	if (profile == 4) {
		for (int i = -1; i <= 1; i++) {
			float n = id + float(i);
			float r1 = h11(n + cell.w), r2 = h11(n * 1.7 + cell.w + 9.0);
			float cx = (n + 0.5 + (r1 - 0.5) * 0.6) * cell.x;
			float H = mix(cell.y, cell.z, r2);
			float k = H / (cell.x * mix(0.62, 0.95, h11(n * 3.1 + cell.w)));
			float e = (y - H + abs(p.x - cx) * k) / sqrt(1.0 + k * k);
			if (e < d) { d = e; tag = n + (p.x > cx ? 0.5 : 0.0); }
		}
		return d;
	}
	if (profile == 5) {
		for (int i = -2; i <= 2; i++) {
			float n = id + float(i);
			float r1 = h11(n + cell.w), r2 = h11(n * 1.7 + cell.w + 9.0);
			float H = mix(cell.y, cell.z, r2) * (0.75 + 0.25 * sin(n * 0.21 + cell.w));
			float u = clamp(y / H, 0.0, 1.2);
			float lean = (r1 - 0.45) * 0.55 * H + g_wind.x * 0.20 * H * (0.6 + 0.4 * sin(g_time * 2.6 + n * 0.21 + r1));
			float cx = (n + 0.5) * cell.x + lean * u * u;
			float e = max((abs(p.x - cx) - cell.x * 0.80 * (1.0 - u)) * 0.86, y - H);
			if (e < d) { d = e; tag = n; }
		}
		return min(d, y - cell.y * 0.18);
	}
	if (profile == 6) {
		for (int i = -1; i <= 1; i++) {
			float n = id + float(i);
			float r1 = h11(n + cell.w), r2 = h11(n * 1.7 + cell.w + 9.0);
			float R = cell.x * mix(0.52, 0.78, r1);
			vec2 c = vec2((n + 0.5) * cell.x, mix(cell.y, cell.z, r2) - R);
			float e = length(vec2(p.x, y) - c) - R;
			if (e < d) { d = e; tag = n; }
		}
		return min(d, y - cell.y * 0.4);
	}
	return y;
}

void fragment() {
	vec2 p = wp.xy;
	p.x += drift * g_time;
	p.y += bob * sin(g_time * 0.9 + cell.w * 3.0 + p.x * 0.05);
	float px = max(length(vec2(dFdx(p.x), dFdy(p.x))), length(vec2(dFdx(p.y), dFdy(p.y))));
	float ground = on_page > 0.0 ? page_height(wp.x, page_t, page_p) * on_page : 0.0;
	float tag;
	float d = shape(p, ground, tag);
	vec4 f = texture(fibre, p / fibre_size);
	float t2 = texture(fibre, p / fibre_size * 3.7 + 0.37).a;
	float rough = (f.a - 0.5) * 2.0 + (t2 - 0.5) * 0.8;
	d += rough * tear;
	float inside = clamp(0.5 - d / px, 0.0, 1.0);
	float e = -d;

	vec3 col = mix(col_top.rgb, col_low.rgb, smoothstep(0.0, grad, e));
	if (pat > 0) {
		vec4 ink = texture(patterns, vec3(vec2(p.x, -p.y + ground + base_y) / pat_size, float(pat)));
		col = mix(col * mix(vec3(1.0), ink.rgb, pat_a), vec3(1.0), ink.a * pat_a);
	}
	// folded like an accordion, very slightly
	float fx = p.x / fold_w;
	float fold = mod(floor(fx), 2.0) * 2.0 - 1.0;
	float crease = exp(-pow((0.5 - abs(fract(fx) - 0.5)) * fold_w / max(px * 1.2, 0.03), 2.0));
	col *= 1.0 + folds * fold - folds * 1.6 * crease;
	if (tag != 0.0 && profile != 3) {
		col *= 0.94 + 0.12 * h11(tag * 1.31 + cell.w);
	}
	if (windows > 0.0 && profile == 2) {
		vec2 q = vec2(p.x, p.y - base_y) / (cell.x * 0.115);
		vec2 c = floor(q), g = abs(fract(q) - 0.5);
		float r = h21(c + tag * 3.0);
		float on = step(0.56, r) * step(e * -1.0, -cell.x * 0.05);
		float glass = (1.0 - smoothstep(0.24, 0.24 + px / (cell.x * 0.115), g.x)) * (1.0 - smoothstep(0.30, 0.30 + px / (cell.x * 0.115), g.y));
		float flick = 0.86 + 0.14 * sin(g_time * (0.4 + r * 2.0) + r * 40.0);
		col = mix(col, vec3(1.0, 0.62, 0.20) * (0.55 + 0.75 * h11(r * 91.0)) * flick, glass * on * windows);
	}
	col *= 1.0 + (f.r - 0.5) * 0.16 + (f.g - 0.5) * 0.12 + (f.b - 0.5) * 0.14;

	// the cut edge
	float w = core * (0.75 + 0.7 * f.a);
	if (core_style == 1) {                       // corrugated card: two liners and a wave between them
		float band = core * 2.4;
		float u = clamp(e / band, 0.0, 1.0);
		float flute = abs(u - 0.5 - 0.30 * sin(p.x * 6.2831 / (core * 2.6))) * band;
		float ln = max(max(1.0 - smoothstep(0.0, px + 0.012 * band, abs(e - band * 0.08) - band * 0.05), 1.0 - smoothstep(0.0, px + 0.012 * band, abs(e - band * 0.92) - band * 0.05)),
			1.0 - smoothstep(band * 0.05, band * 0.05 + px, flute));
		vec3 card = mix(col_low.rgb * 0.45, col_core.rgb, ln);
		col = mix(col, card, 1.0 - smoothstep(band - px, band, e));
	} else if (core_style == 2) {                // blueprint: a drawn line
		float ln = 1.0 - smoothstep(core * 0.5, core * 0.5 + px, abs(e - core));
		col = mix(col, col_core.rgb, ln);
	} else if (core_style == 3) {                // foil catches the light as you pass
		float ln = 1.0 - smoothstep(core - px, core, e);
		float glint = 0.55 + 0.75 * pow(0.5 + 0.5 * sin(p.x * 0.9 - g_cam.x * 1.4 + f.g * 9.0), 4.0);
		col = mix(col, col_core.rgb * glint, ln);
	} else {
		float ln = 1.0 - smoothstep(w - px, w, e);
		col *= 1.0 - 0.10 * (1.0 - smoothstep(w, w * 2.2 + px, e));
		col = mix(col, col_core.rgb * (0.93 + 0.16 * (f.r - 0.5)), ln);
	}
	col = foggy(col * g_sun.rgb, dist);

	float sh = shadow_a * g_sun.a * exp(-max(d, 0.0) / shadow);
	vec3 shc = g_fog.rgb * vec3(0.16, 0.20, 0.30);
	ALBEDO = mix(shc, col, inside);
	ALPHA = mix(sh, 1.0, inside) * alpha;
}
