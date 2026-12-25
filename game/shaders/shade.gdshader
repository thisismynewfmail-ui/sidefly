shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// What a thing does to the street it stands on: it takes the lamp's light away, darkest where it touches the ground,
// and a tube under its floor gives back some light of its own.

#include "scrap.gdshaderinc"

uniform vec4 road = vec4(0.0);
uniform vec4 road2 = vec4(0.0);
uniform float pops = 0.0;            // 1: belongs to something that springs up on the pavement
uniform vec2 fall = vec2(0.0);       // how far the lamp throws the shadow aside; what touches the ground, and the tube, stay where they are

varying vec2 v_p;                    // metres from the middle
varying vec3 v_w;
varying flat vec2 v_half;
varying flat vec4 v_feet;            // where it touches the ground: x of the first, x of the last, how wide each is; how thin the shadow
varying flat vec4 v_tube;

// The street is laid in straight pieces, three metres each. In a hollow the exact curve would run below them.
float laid(float x, float ix) {
	float a = floor(x / 3.0) * 3.0;
	return mix(street(a, ix, road, road2), street(a + 3.0, ix, road, road2), (x - a) / 3.0);
}

void vertex() {
	float ix = MODEL_MATRIX[3].x;
	vec3 p = VERTEX * mix(1.0, popped(ix), pops);
	vec4 w = MODEL_MATRIX * vec4(p, 1.0);
	w.y += laid(w.x, ix) + 0.035;
	v_w = w.xyz;
	v_half = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
	v_p = VERTEX.xz * v_half;
	v_feet = INSTANCE_CUSTOM;
	v_tube = COLOR;
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

float soft_box(vec2 p, vec2 h, float s) {
	vec2 d = abs(p) - max(h - s, vec2(0.05));
	return 1.0 - smoothstep(0.0, s, length(max(d, vec2(0.0))));
}

void fragment() {
	vec2 q = v_p + fall;
	float body = soft_box(v_p, v_half, 1.5);
	vec2 a = (q - vec2(v_feet.x, 0.0)) / vec2(max(v_feet.z, 0.01), v_half.y * 0.80);
	vec2 b = (q - vec2(v_feet.y, 0.0)) / vec2(max(v_feet.z, 0.01), v_half.y * 0.80);
	float feet = max(exp(-dot(a, a) * 1.4), exp(-dot(b, b) * 1.4)) * step(0.001, v_feet.z);
	float dark = (1.0 - (1.0 - 0.72 * body) * (1.0 - 0.70 * feet * smoothstep(0.0, 0.35, body))) * (1.0 - v_feet.w);
	// the tube hangs in the middle, so its light is brightest there and gone at the ends
	float along = soft_box(vec2(q.x, 0.0), vec2(v_half.x * 0.80, 1.0), 1.6);
	float across = exp(-q.y * q.y / (v_half.y * v_half.y) * 3.4);
	float left = haze_left(v_w);
	ALBEDO = v_tube.rgb * v_tube.a * along * across * (1.0 - 0.8 * feet) * 0.42 * g_fog_k.z * left;
	ALPHA = dark * mix(0.35, 1.0, left);
}
