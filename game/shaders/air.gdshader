shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Moving air, made visible the way a stage would do it: strips of tissue paper turning over as they fly.
#include "scrap.gdshaderinc"

uniform vec2 size = vec2(20.0, 40.0);      // across, along the flow
uniform int kind = 0;                       // 0 column of rising air, 1 spinning, 2 falling air, 3 rain, 4 steam blast
uniform vec4 paint = vec4(0.12, 0.78, 0.65, 1.0);
uniform float speed = 9.0;
uniform float on = 1.0;
uniform float phase = 0.0;

varying vec3 v_w;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec4 strip(vec2 p, float cx, float w, float twist, vec3 col, float near) {
	float c = cos(twist);
	float ww = w * (0.18 + 0.82 * abs(c));
	float d = abs(p.x - cx) - ww;
	float aa = fwidth(p.x) * 1.3 + 0.01;
	float a = smoothstep(aa, -aa, d);
	float shade = c > 0.0 ? 1.0 : 0.55;
	shade *= 0.80 + 0.35 * abs(c);
	vec3 o = col * shade;
	o += vec3(0.30) * smoothstep(0.10, 0.0, abs(d + 0.06)) * step(0.0, c);
	return vec4(o, a * near);
}

void fragment() {
	vec2 p = vec2((UV.x - 0.5) * size.x, (1.0 - UV.y) * size.y);
	float t = g_time;
	float H = size.y;
	float W = size.x * 0.5;
	vec3 base = linear(paint.rgb);
	vec3 light = g_key.rgb * 0.35 + g_sky.rgb * 0.9 + 0.30;
	vec4 o = vec4(0.0);
	float ends = smoothstep(0.0, 0.08, p.y / H) * smoothstep(1.0, 0.70, p.y / H);
	if (kind == 3) {                                   // rain: silver threads
		for (int i = 0; i < 3; i++) {
			float k = float(i);
			float g = 0.9 + 0.35 * k;
			float col = floor(p.x / g);
			float h = hash1(col + k * 31.0);
			float x = (fract(p.x / g) - 0.5) * g;
			float y = fract((p.y + t * (17.0 + 6.0 * h)) / (5.0 + 4.0 * h) + h * 7.0);
			float a = smoothstep(0.06, 0.02, abs(x + (h - 0.5) * 0.4)) * smoothstep(0.0, 0.1, y) * smoothstep(0.42, 0.30, y);
			o = mix(o, vec4(vec3(0.50, 0.72, 0.95) * light, 1.0), a * 0.75);
		}
		o.a *= ends * smoothstep(1.0, 0.8, abs(p.x) / W);
	} else {
		float dir = kind == 2 ? -1.0 : 1.0;
		int n = kind == 1 ? 7 : 6;
		for (int i = 0; i < n; i++) {
			float k = float(i);
			float h = hash1(k * 7.3 + phase);
			float h2 = hash1(k * 3.1 + phase + 5.0);
			float s = speed * (0.7 + 0.6 * h);
			float y = p.y - dir * t * s;
			float cx;
			float near = 1.0;
			if (kind == 1) {
				float a = p.y * 0.42 - t * 5.5 + k * TAU / 7.0;
				float r = W * (0.20 + 0.72 * p.y / H);
				cx = cos(a) * r;
				near = 0.45 + 0.55 * step(0.0, sin(a));
			} else {
				cx = W * 0.82 * ((k + 0.5) / float(n) * 2.0 - 1.0);
				cx += sin(y * 0.23 + h * 40.0) * W * 0.11 + sin(p.y * 0.11 + t * 0.9 + h2 * 20.0) * W * 0.10;
			}
			float len = mix(9.0, 16.0, h2);
			float seg = y / len + h * 13.0;
			float f = fract(seg);
			// a strip is a leaf: it begins as a point and ends as a point, wherever the wind has torn it off
			float u = clamp(f / 0.64, 0.0, 1.0);
			float cut = smoothstep(0.645, 0.635, f);
			float tip = pow(max(sin(PI * (dir > 0.0 ? pow(u, 0.72) : 1.0 - pow(1.0 - u, 0.72))), 0.0), 0.85);
			vec3 c = mod(k + floor(seg), 3.0) < 1.0 ? mix(base, vec3(0.92, 0.98, 0.94), 0.72) : base * (0.85 + 0.35 * h);
			float w = (kind == 4 ? 0.28 : (kind == 2 ? 0.27 : 0.36)) * (0.75 + 0.5 * h) * tip;
			vec4 q = strip(p, cx, w, y * 0.55 + h * 9.0, c * light, near);
			q.a *= cut;
			o.rgb = mix(o.rgb, q.rgb, q.a);
			o.a = max(o.a, q.a);
		}
		// a breath of colour behind the strips
		float e = 1.0 - abs(p.x) / W;
		float haze = smoothstep(0.0, 0.7, e) * 0.13;
		o.rgb = mix(base * light * 1.2, o.rgb, step(0.02, o.a));
		o.a = max(o.a * 0.92, haze);
		o.a *= ends;
	}
	o.a *= on;
	if (o.a < 0.004) { discard; }
	ALBEDO = finish(o.rgb);
	ALPHA = o.a;
}
