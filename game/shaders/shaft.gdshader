shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, shadows_disabled, depth_draw_never, ambient_light_disabled, fog_disabled;
// The big lamp in the dust between two rows of towers: a few broad beams that fall the way its light falls.
// Laid over like a second print: it brightens what is behind and never burns it out.

#include "scrap.gdshaderinc"

uniform float strength = 0.4;
uniform float wide = 1.0;
uniform float seed = 0.0;
uniform vec4 moon = vec4(0.0, 0.0, 0.0, 1.0);        // where it hangs in the picture, its size, and the picture's shape

varying vec3 v_w;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 up = normalize(LAMP.xy);
	float s = dot(v_w.xy, vec2(up.y, -up.x)) / wide + seed;          // across the beams, fixed to the city
	float f = smoothstep(0.50, 0.80, noise1(s * 0.036 + g_time * 0.008) * 0.62 + noise1(s * 0.105 - g_time * 0.012 + 40.0) * 0.38);
	f *= mix(0.12, 1.0, smoothstep(-30.0, 95.0, v_w.y)) * smoothstep(165.0, 105.0, v_w.y);
	ALBEDO = vec3(0.0);
	ALPHA = 0.0;
	if (f > 0.002) {                                                  // two pixels in three lie outside a beam and are done here
		f *= 0.70 + 0.30 * noise1(s * 0.42 + g_time * 0.02 + 90.0);                       // slats in the beam
		f *= 0.84 + 0.16 * noise1(dot(v_w.xy, up) * 0.08 - g_time * 0.05 + s * 0.2);      // dust drifting through
		vec2 q = SCREEN_UV * 2.0 - 1.0 - moon.xy;
		f *= smoothstep(1.0, 3.2, length(q * vec2(moon.w, 1.0)) / max(moon.z, 0.01));
		vec3 lamp = g_key.rgb / max(max(g_key.r, max(g_key.g, g_key.b)), 1e-3);
		vec3 air = g_fog.rgb / max(max(g_fog.r, max(g_fog.g, g_fog.b)), 1e-3);
		f *= strength * min(g_key.a, 1.3);
		ALBEDO = pow(mix(lamp, air, 0.30), vec3(0.70)) * f;           // its colour as the eye sees it
		ALPHA = f * 0.55;
	}
}
