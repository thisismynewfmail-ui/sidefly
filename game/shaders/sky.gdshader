shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// The backdrop: painted sky with paper grain, stars punched through it, torn tissue clouds and the glow of the lamp.

#include "scrap.gdshaderinc"

uniform vec4 top = vec4(0.05, 0.10, 0.25, 1.0);
uniform vec4 mid = vec4(0.2, 0.5, 0.6, 1.0);
uniform vec4 low = vec4(0.9, 0.5, 0.6, 1.0);
uniform vec4 cloud = vec4(0.4, 0.3, 0.5, 0.5);
uniform float stars = 0.5;
uniform float horizon = 0.0;          // where the horizon sits on the screen, -1..1
uniform float aspect = 1.778;
uniform vec2 moon = vec2(0.5, 0.5);   // screen position of the Moon
uniform float moon_size = 0.2;
uniform float moon_glow = 1.0;
uniform float lamp = 1.0;             // how much of the lamp's haze hangs in the upper left corner
uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;

float torn(float x, float s) {
	return noise1(x * 1.3 + s) * 0.55 + noise1(x * 3.1 + s * 2.0) * 0.28 + noise1(x * 9.0 + s * 3.0) * 0.10 + noise1(x * 31.0) * 0.035;
}

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	float h = p.y - horizon;
	float hx = p.x * aspect;
	vec3 t_ = linear(top.rgb);
	vec3 m_ = linear(mid.rgb);
	vec3 l_ = linear(low.rgb);
	vec3 c = mix(l_, m_, smoothstep(-0.25, 0.42, h));
	c = mix(c, t_, smoothstep(0.30, 1.35, h));
	// grain of the backdrop, sheets pasted side by side
	float px = g_cam.x * 0.0016;
	vec2 q = vec2(hx * 0.5 + px, p.y * 0.5);
	vec4 f = texture(fibre, q * 1.7);
	c *= 0.965 + 0.07 * f.r + 0.05 * (f.g - 0.5);
	// stars
	vec2 sp = vec2(hx + px * 0.6, p.y) * 11.0;
	vec2 id = floor(sp);
	vec2 o = vec2(hash2(id), hash2(id + 7.7)) * 0.7 + 0.15;
	float sh = hash2(id + 3.3);
	vec2 d = fract(sp) - o;
	float tw = 0.65 + 0.35 * sin(g_time * (1.0 + sh * 3.0) + sh * 40.0);
	float st = smoothstep(0.055, 0.02, length(d)) + 0.7 * smoothstep(0.018, 0.0, abs(d.x)) * smoothstep(0.16, 0.0, abs(d.y)) * step(0.86, sh) + 0.7 * smoothstep(0.018, 0.0, abs(d.y)) * smoothstep(0.16, 0.0, abs(d.x)) * step(0.86, sh);
	c += vec3(1.0, 0.94, 0.80) * st * step(0.62, sh) * tw * stars * smoothstep(-0.05, 0.6, h);
	// moonlight
	float md = length((p - moon) * vec2(aspect, 1.0));
	vec3 shine = vec3(1.0, 0.93, 0.74) * (0.34 * exp(-md * 2.4) + 0.20 * exp(-md * 7.0 / max(moon_size * 5.0, 0.4))) * (0.35 + 0.65 * stars) * moon_glow;
	c += shine * 1.3 / (1.0 + 9.0 * dot(c, vec3(0.30, 0.59, 0.11)));      // lies over a bright horizon, never burns a hole in it
	// torn tissue clouds, three layers, drifting
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float x = hx * (0.55 + 0.25 * k) + px * (0.8 + k * 0.7) + g_time * 0.006 * (1.0 + k);
		float line = 0.30 - 0.20 * k + 0.26 * torn(x, k * 13.0);
		float e = line - h;
		float a = smoothstep(-0.004, 0.004, e) * smoothstep(0.42, 0.0, e) * cloud.a * (0.55 + 0.15 * k);
		vec3 cc = mix(linear(cloud.rgb), l_, 0.22 * k);
		cc *= 0.94 + 0.14 * f.r;
		cc += (g_key.rgb * 0.10 + 0.04) * smoothstep(0.022, 0.0, e);
		c = mix(c, cc, a);
	}
	// the lamp, somewhere up on the left
	vec2 l = (p - vec2(-1.15, 1.35)) * vec2(aspect, 1.0);
	float ang = atan(l.y, l.x);
	float ray = 0.55 + 0.45 * noise1(ang * 11.0 + g_time * 0.05) * noise1(ang * 29.0 - g_time * 0.03);
	c += g_key.rgb * 0.075 * lamp * ray * exp(-length(l) * 0.75);
	c = mix(c, mix(g_fog2.rgb, g_fog.rgb, smoothstep(-0.30, 0.1, h)), smoothstep(0.02, -0.30, h) * 0.92);
	ALBEDO = finish(c * 1.25);
}
