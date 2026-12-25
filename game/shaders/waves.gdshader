shader_type canvas_item;
// Waves on waves, the paper cranes are folded from: rows of fans, each row laid over the one before.

uniform vec4 tone : source_color = vec4(0.9, 0.65, 0.2, 1.0);
uniform vec2 area = vec2(640.0, 450.0);       // this rectangle in pixels
uniform float d = 64.0;                       // one fan is this wide

void fragment() {
	vec2 p = UV * area;
	float row = d * 0.25;
	float j0 = ceil(p.y / row);
	vec3 cream = vec3(1.0, 0.953, 0.839);
	vec3 col = tone.rgb;
	float w = 0.7 / d;
	for (int k = 2; k >= 0; k--) {               // the lowest row lies on top
		float j = j0 + float(k);
		float off = mod(j, 2.0) * 0.5;
		vec2 c = vec2((floor(p.x / d - off + 0.5) + off) * d, j * row);
		float r = length(p - c) / d;
		if (r < 0.5) {
			col = mix(tone.rgb, vec3(1.0), 0.10);
			col = mix(tone.rgb * 0.84, col, smoothstep(0.42 - w, 0.42 + w, r));
			col = mix(mix(tone.rgb, cream, 0.62), col, smoothstep(0.33 - w, 0.33 + w, r));
			col = mix(tone.rgb, col, smoothstep(0.24 - w, 0.24 + w, r));
			col = mix(mix(tone.rgb, cream, 0.72), col, smoothstep(0.14 - w, 0.14 + w, r));
			break;
		}
	}
	COLOR = vec4(col, 1.0);
}
