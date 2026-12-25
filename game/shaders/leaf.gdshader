shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// The fortune: a sheet of patterned paper that gets thicker with every fold (scripts/world/fold_sheet.gd builds it).
// UV2.x says what a face shows: 0 the printed side, 1 the other side, 2 the edges of all its layers, 3 torn fibres.
#include "scrap.gdshaderinc"

uniform sampler2D face : filter_linear, repeat_disable;
uniform sampler2D back : filter_linear, repeat_disable;
uniform sampler2D fibre : repeat_enable, filter_linear_mipmap;
uniform vec4 ink = vec4(0.9, 0.6, 0.2, 1.0);      // the colour of its patterned side, seen in the layers
uniform float layers = 1.0;
uniform float over = 0.0;                         // where the edge of the lifted half is, seen from above: 1 right .. -1 left
uniform float high = 0.0;                         // and how far up
uniform float hot = 0.0;                          // glows from inside, before something happens
uniform vec4 hot_col = vec4(1.0, 0.75, 0.3, 1.0);
uniform float gold = 0.0;                         // the seventh fold

varying vec3 v_w;
varying vec3 v_n;
varying vec2 v_p;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	v_p = VERTEX.xy;
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 v = normalize(CAMERA_POSITION_WORLD - v_w);
	if (dot(n, v) < 0.0) { n = -n; }
	vec3 col;
	float kind = UV2.x;
	if (kind < 0.5) {
		col = linear(texture(face, UV).rgb);
	} else if (kind < 1.5) {
		col = linear(texture(back, UV).rgb);
	} else if (kind < 2.5) {
		float q = UV.y * layers;
		float soft = clamp(fwidth(q) * 1.6 - 0.25, 0.0, 1.0);
		float f = fract(q);
		float line = smoothstep(0.0, 0.28, f) * smoothstep(1.0, 0.72, f);
		vec3 cream = vec3(0.86, 0.79, 0.62);
		vec3 dyed = linear(ink.rgb);
		col = mix(mix(dyed, cream, step(0.5, fract(q * 0.5))) * mix(0.34, 1.0, line), mix(dyed, cream, 0.62) * 0.72, soft);
		col *= 0.86 + 0.28 * noise1(UV.x * 40.0 + floor(q) * 13.0);
	} else {
		col = vec3(0.93, 0.90, 0.82) * (0.75 + 0.35 * noise1(UV.x * 90.0 + UV.y * 30.0));
	}
	vec4 g = texture(fibre, UV * vec2(1.3, 0.95));
	col *= 1.0 + (g.r - 0.5) * 0.18 + (g.b - 0.5) * 0.12;
	float nl = max(dot(n, LAMP), 0.0);
	vec3 l = g_key.rgb * nl * 0.95 + g_sky.rgb * (0.62 + 0.38 * n.y) * 1.2 + g_street.rgb * (0.5 - 0.5 * n.y) * 0.8 + 0.13;
	if (kind < 0.5 && high > 0.0) {                                  // under the half that comes over
		float s = mix(0.25, 3.2, clamp(high * 0.25, 0.0, 1.0));
		float in_ = smoothstep(over - s, over + s, v_p.x) * smoothstep(0.35, -0.05, v_p.x);
		l *= 1.0 - 0.58 * in_;
	}
	vec3 ls = g_spark.xyz - v_w;
	float ld = dot(ls, ls) / (g_spark.w * g_spark.w + 0.001);
	l += g_spark_col.rgb * max(dot(n, normalize(ls)) * 0.7 + 0.3, 0.0) / (1.0 + 5.0 * ld * ld + 2.0 * ld) * step(ld, 9.0);
	vec3 c = col * l;
	vec3 r = reflect(-v, n);
	c += g_key.rgb * pow(max(dot(r, LAMP), 0.0), 12.0) * 0.09;
	if (gold > 0.0) {
		float band = pow(0.5 + 0.5 * sin(v_p.x * 1.1 + v_p.y * 0.8 + n.x * 7.0 + g_time * 1.4), 5.0);
		c = mix(c, (surroundings(r) * vec3(1.1, 0.78, 0.30) * 1.6 + vec3(1.0, 0.70, 0.25) * (0.18 + 0.6 * band)) * (0.5 + 0.6 * dot(col, vec3(0.333))) + col * vec3(0.5, 0.34, 0.10) * l, 0.85 * gold);
	}
	c += linear(hot_col.rgb) * hot * (0.55 + 0.45 * pow(1.0 - max(dot(n, v), 0.0), 2.0)) * (kind > 1.5 ? 1.6 : 0.55);
	ALBEDO = finish(c);
}
