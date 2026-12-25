shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// Papercraft from Blender: vertex colour x baked light x print. Stands up like a pop-up page as you come near.
#include "paper.gdshaderinc"

uniform sampler2D light : source_color, filter_linear_mipmap;
uniform sampler2DArray patterns : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
uniform float hinge = 1.0;         // 0 = never folds
uniform float sway = 0.0;          // bends with the wind, metres at 3 m height
uniform float spin = 0.0;          // turns about its own z axis, rad/s
uniform float flap = 0.0;          // wings: vertices away from z = 0 beat
uniform float bob = 0.0;           // floats up and down
uniform float glow = 0.0;          // lit from inside at night
uniform float rim = 0.0;           // white cut-out rim: only for things you can touch
uniform float ink_a = 1.0;

varying vec3 wp;
varying vec3 nrm;
varying float dist;
varying float tilt;
varying float phase;

void vertex() {
	vec3 p = VERTEX;
	vec3 n = NORMAL;
	vec4 c = INSTANCE_CUSTOM;      // phase, brightness, own speed, how far the hinge is allowed (0 = default)
	phase = c.x;
	float t = g_time + c.x * 40.0;
	if (spin != 0.0) {
		float a = t * spin * (1.0 + c.z);
		mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
		p.xy = r * p.xy;
		n.xy = r * n.xy;
	}
	if (flap != 0.0) {
		float k = abs(p.z);
		p.y += k * sin(t * flap - k * 0.8) * 0.75;
		p.z *= 1.0 - 0.12 * abs(sin(t * flap));
	}
	if (bob != 0.0) {
		p.y += sin(t * 0.8) * bob;
		p.x += cos(t * 0.53) * bob * 0.6;
	}
	if (sway != 0.0) {
		float u = max(p.y, 0.0) / 3.0;
		p.x += sway * u * u * (g_wind.x + 0.35 * sin(t * 1.7 + u) + 0.18 * sin(t * 3.1));
	}
	vec3 base = MODEL_MATRIX[3].xyz;
	tilt = 0.0;
	if (hinge > 0.0) {
		float depth = g_cam.w - base.z;
		float hw = g_cam.z * depth / g_cam.w;
		float u = (hw * g_wind.z - (base.x - g_cam.x)) / (hw * 0.42) - fract(c.x * 7.3) * 0.12;
		float a = u <= 0.0 ? 1.5 : 1.5 * exp(-4.2 * u) * cos(7.5 * u);
		a *= hinge;
		tilt = a;
		mat2 r = mat2(vec2(cos(a), -sin(a)), vec2(sin(a), cos(a)));   // about x: top falls away from the audience
		p.yz = r * p.yz;
		n.yz = r * n.yz;
	}
	VERTEX = p;
	wp = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	nrm = normalize(mat3(MODEL_MATRIX) * n);
	dist = -(VIEW_MATRIX * vec4(wp, 1.0)).z;
	COLOR.rgb *= COLOR.rgb;
	COLOR.rgb *= 1.0 + (c.y - 0.5) * 0.30;
}

void fragment() {
	int idx = int(COLOR.a * 32.0 + 0.5);
	vec3 col = COLOR.rgb;
	if (idx > 0) {
		vec4 ink = texture(patterns, vec3(UV.x / 1.28, -UV.y / 1.28, float(idx)));
		col = mix(col * mix(vec3(1.0), ink.rgb, ink_a), vec3(1.0), ink.a * ink_a);
	}
	vec4 f = texture(fibre, UV * 0.55 + phase);
	col *= 1.0 + (f.r - 0.5) * 0.20 + (f.g - 0.5) * 0.10;
	vec3 l = UV2.x < 0.0 ? daylit(nrm) * 1.05 : texture(light, UV2).rgb * 2.0 * g_sun.rgb;
	l *= 1.0 - 0.30 * abs(sin(tilt));
	vec3 c = col * l;
	if (idx == 14) {                                    // windows that someone switched on
		vec2 q = vec2(UV.x, UV.y) / 0.32;
		float r = h21(floor(q) + floor(phase * 97.0));
		vec2 g = fract(q);
		float glass = step(0.24, g.x) * step(g.x, 0.76) * step(0.20, g.y) * step(g.y, 0.78);
		float on = step(0.42, r) * g_fog_k.w;
		c = mix(c, vec3(1.0, 0.60, 0.20) * (0.55 + 0.8 * h11(r * 91.0)), glass * on);
	}
	c = mix(c, col * 1.25, glow * g_fog_k.w);
	ALBEDO = foggy(c, dist);
}
