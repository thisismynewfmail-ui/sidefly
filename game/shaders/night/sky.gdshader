shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The backdrop all the way round: painted paper in sheets, holes punched for stars, clouds torn from tissue, the glow of the Moon.
#include "../scrap.gdshaderinc"

uniform vec4 top = vec4(0.05, 0.06, 0.21, 1.0);
uniform vec4 mid = vec4(0.26, 0.17, 0.49, 1.0);
uniform vec4 low = vec4(1.0, 0.41, 0.52, 1.0);
uniform vec4 cloud = vec4(0.52, 0.22, 0.52, 0.62);
uniform float stars = 0.9;
uniform vec3 moon = vec3(0.0, 0.5, -0.86);         // where it hangs
uniform float moon_glow = 1.0;
uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;

varying vec3 v_d;

void vertex() {
	v_d = VERTEX;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD + normalize(VERTEX) * 1400.0, 1.0)).xyz;
}

float torn(float x, float s) {
	return noise1(x * 1.3 + s) * 0.55 + noise1(x * 3.1 + s * 2.0) * 0.28 + noise1(x * 9.0 + s * 3.0) * 0.10 + noise1(x * 31.0) * 0.035;
}

void fragment() {
	vec3 d = normalize(v_d);
	float az = atan(d.x, -d.z) / TAU;                 // a turn
	float el = d.y;
	vec3 c = mix(linear(low.rgb), linear(mid.rgb), smoothstep(-0.06, 0.30, el));
	c = mix(c, linear(top.rgb), smoothstep(0.22, 0.85, el));
	c = mix(c, linear(top.rgb) * vec3(0.95, 0.70, 1.0) + linear(low.rgb) * 0.012, smoothstep(0.0, -0.16, el));      // below the horizon: down between the houses it is dark
	vec2 q = vec2(az * 9.0, el * 1.9);
	vec4 f = texture(fibre, q * 1.1);
	c *= 0.96 + 0.08 * f.r + 0.05 * (f.g - 0.5);
	// sheets pasted side by side
	float sheet = floor(q.x * 1.0);
	c *= 0.985 + 0.03 * hash1(sheet) - 0.10 * smoothstep(0.012, 0.0, abs(fract(q.x) - 0.5) * 2.0 - 0.988);
	// stars: holes with a bit of foil behind them
	vec3 a = abs(d);
	vec2 sp = a.y >= max(a.x, a.z) ? d.xz / a.y + 9.0 : (a.x >= a.z ? d.zy / a.x + 23.0 + 6.0 * sign(d.x) : d.xy / a.z + 51.0 + 6.0 * sign(d.z));      // on the six sides of a box: nowhere do they crowd
	sp *= 13.0;
	vec2 id = floor(sp);
	float h = hash2(id);
	vec2 at = fract(sp) - 0.5 - (vec2(hash2(id + 7.1), hash2(id + 3.3)) - 0.5) * 0.8;
	float tw = 0.7 + 0.3 * sin(g_time * (1.0 + 2.0 * h) + h * 40.0);
	float big = (h - 0.45) / 0.55;
	c += vec3(1.0, 0.94, 0.80) * smoothstep(0.018 + 0.045 * big * big * big, 0.0, length(at)) * step(0.45, h) * tw * stars * smoothstep(0.05, 0.35, el) * 1.5;
	// clouds, three sheets of tissue
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float e = 0.05 + 0.13 * k + 0.20 * (torn((az + g_time * 0.00025 * (1.0 + k)) * (22.0 - 5.0 * k), 11.0 * k + 3.0) - 0.45);
		float edge = smoothstep(0.006, -0.006, el - e) * smoothstep(-0.20, -0.02, el);
		float rim = smoothstep(0.022, 0.0, abs(el - e)) * edge;
		vec3 cc = linear(cloud.rgb) * (0.65 + 0.28 * k);
		c = mix(c, cc * (0.9 + 0.2 * f.b), edge * cloud.a * (0.85 - 0.22 * k));
		c += cc * rim * 0.5;
	}
	float m = max(dot(d, moon), 0.0);
	c += vec3(1.0, 0.80, 0.52) * (0.10 * pow(m, 22.0) + 0.34 * pow(m, 170.0)) * moon_glow;
	ALBEDO = finish(c);
}
