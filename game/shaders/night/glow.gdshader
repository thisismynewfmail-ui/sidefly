shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, ambient_light_disabled, fog_disabled;
// Soft light around tubes and bulbs, always turned towards the eye. How the corners say where they belong: art/night.py, Round._glow().
#include "night.gdshaderinc"

varying vec3 v_w;
varying vec2 v_at;                       // across a ribbon, or place in a round glow
varying flat float v_round;
varying flat vec2 v_inst;

void vertex() {
	float at = 1.0 - UV2.y;
	vec3 t = normalize(NORMAL);
	mat3 m = mat3(MODEL_MATRIX);
	float size = length(m[0]);
	vec3 wc;
	v_inst = vec2(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.w);
	if (at > 5.0) {
		v_round = 1.0;
		vec2 o = vec2(UV.x, 1.0 - UV.y);
		wc = (MODEL_MATRIX * vec4(VERTEX - vec3(o, 0.0), 1.0)).xyz;
		vec3 r = (INV_VIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz;
		vec3 u = (INV_VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		vec3 e = normalize(CAMERA_POSITION_WORLD - wc);
		v_at = sign(o);
		v_w = wc + (r * o.x + u * o.y) * size + e * min(0.25 * size * abs(o.x), 0.35 * length(CAMERA_POSITION_WORLD - wc));
	} else {
		v_round = 0.0;
		vec3 ref = abs(t.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
		float s = 1.0 - UV.y;
		wc = (MODEL_MATRIX * vec4(VERTEX - normalize(cross(t, ref)) * UV.x * s, 1.0)).xyz;
		vec3 e = normalize(CAMERA_POSITION_WORLD - wc);
		vec3 side = cross(normalize(m * t), e);
		float l = length(side);
		v_at = vec2(s, l);
		v_w = wc + side / max(l, 0.05) * UV.x * s * size + e * 0.06;
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(v_w, 1.0)).xyz;
}

void fragment() {
	float d = v_round > 0.5 ? length(v_at) : abs(v_at.x);
	float f = clamp(1.0 - d, 0.0, 1.0);
	f = f * f * (0.55 + 0.45 * f) + 0.35 * exp(-d * d * 26.0) * step(d, 1.0);
	f *= v_round > 0.5 ? 1.0 : smoothstep(0.0, 0.35, v_at.y);
	float near = smoothstep(0.25, 2.2, length(CAMERA_POSITION_WORLD - v_w));
	float on = tube_on(UV2.x, v_round > 0.5 ? 0.5 : 1.0 - UV2.y, 0.0, v_inst.x) * (1.0 - v_inst.y);
	ALBEDO = COLOR.rgb * burn.rgb * f * on * burn.a * 0.60 * g_fog_k.z * clear_of_haze(v_w, CAMERA_POSITION_WORLD) * near;
}
