shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, ambient_light_disabled, fog_disabled;
// Soft light around tubes and bulbs.

#include "scrap.gdshaderinc"

uniform float grow = 1.0;
uniform float bend = 0.0;
uniform vec4 road = vec4(0.0);
uniform vec4 road2 = vec4(0.0);
uniform vec4 burn = vec4(1.0);

varying vec3 v_w;
varying flat vec2 v_inst;

float road_height(float x) {
	float l = smoothstep(4.0, 46.0, x) * (1.0 - smoothstep(road2.z - 70.0, road2.z - 30.0, x));
	return (road.x * sin(x * road.y + road2.x) + road.z * sin(x * road.w + road2.y)) * l;
}

void vertex() {
	vec4 custom = INSTANCE_CUSTOM;
	float ix = MODEL_MATRIX[3].x;
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	if (grow > 0.5) {
		float r = (g_fog_k.w - ix) / 34.0 - custom.y * 0.85;
		w.y += (1.0 - clamp(r * 1.9 * 1.35, 0.0, 1.0)) * 60.0;
	}
	if (bend > 0.5) {
		w.y += road_height(w.x) * bend;
	}
	v_w = w.xyz;
	v_inst = vec2(custom.x, ix);
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

void fragment() {
	float d = clamp(abs(1.0 - UV.y), 0.0, 1.0);      // the exporter turns v round
	float f = (1.0 - d);
	f = f * f * (0.55 + 0.45 * f) + 0.35 * exp(-d * d * 26.0);
	float on = tube_on(UV2.x, 1.0 - UV2.y, v_inst.y, v_inst.x);
	ALBEDO = COLOR.rgb * burn.rgb * f * on * burn.a * 0.60 * g_fog_k.z * haze_left(v_w);
}
