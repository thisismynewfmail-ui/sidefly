shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Megastructures far away: pictures of towers, taken by skyline.gd, standing in the haze.

#include "scrap.gdshaderinc"

uniform sampler2D pic : filter_linear_mipmap, repeat_disable;
uniform float soft = 0.0;
uniform float dark = 0.66;          // the silhouette stays this much darker than the haze it stands in
uniform float clear = 0.24;         // how much of the towers themselves the haze lets through at most

varying vec3 v_w;
varying flat vec4 v_i;

void vertex() {
	v_i = INSTANCE_CUSTOM;
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	v_w = w.xyz;
}

void fragment() {
	// each instance shows one cell of the picture
	vec2 uv = vec2((v_i.x + UV.x) * v_i.y, UV.y);
	vec4 t = texture(pic, uv, soft);
	vec3 c = linear(clamp(t.rgb / max(t.a, 0.02), 0.0, 1.0));
	float l = max(c.r, max(c.g, c.b));
	vec3 lit = min(c * 2.0, vec3(1.0)) * (g_key.rgb * 0.55 + g_sky.rgb * 0.55);      // taken in half light
	float glow = smoothstep(0.30, 0.85, l - 0.35 * min(c.r, min(c.g, c.b)));
	float tw = 0.75 + 0.5 * noise1(g_time * 0.5 + floor(uv.x * 260.0) * 3.1 + floor(uv.y * 170.0) * 7.7);
	vec3 o = mix(lit, c * 1.6 * tw * g_fog_k.z, glow);
	float d = g_cam.w - v_w.z;
	float a = (1.0 - exp(-max(d - g_fog_k.x, 0.0) * g_fog_k.y)) * g_fog.a;
	float low = exp(-max(v_w.y + 20.0, 0.0) / (g_fog2.a * 2.2));
	vec3 f = mix(g_fog.rgb, g_fog2.rgb, low) * mix(dark, 1.0, low * low);
	a = min(a * (1.0 - 0.50 * glow) + 0.5 * low, 1.0 - clear * (1.0 - low));
	ALBEDO = finish(mix(o, f, a));
	ALPHA = t.a;
}
