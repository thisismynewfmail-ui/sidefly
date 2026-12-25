shader_type canvas_item;
// A rubber stamp never prints evenly: little gaps where the ink did not take, thinner towards one side.

uniform float dry = 0.5;                // 0 fresh and full, 1 nearly empty pad
uniform vec2 at = vec2(0.0);

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float n2(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = FRAGCOORD.xy - at;
	float big = n2(p * 0.013 + 7.0) * 0.65 + n2(p * 0.045) * 0.35;
	float fine = n2(p * 0.33) * 0.55 + n2(p * 0.72 + 3.0) * 0.45;
	float gap = smoothstep(0.0, 0.24, fine - (0.10 + 0.42 * dry * smoothstep(0.36, 0.80, big)));
	COLOR.a *= mix(0.12, 1.0, gap);
}
