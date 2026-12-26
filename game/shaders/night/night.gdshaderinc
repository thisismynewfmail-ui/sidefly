// The night shift: the same scraps as in the city, but one walks among them. Light comes from atlases baked for the whole place
// (PLACE) or, for everything that moves, from a grid of probes. Haze hangs around the eye, eyes and rooms have a front of their own.
// Numbers of the materials, hashes and the film curve: ../scrap.gdshaderinc. Baked by art/bake_night.py.

#include "../scrap.gdshaderinc"

uniform sampler2DArray mat_a : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray mat_d : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D decals : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D light_key : filter_linear_mipmap, repeat_disable;
uniform sampler2D light_neon : filter_linear_mipmap, repeat_disable;
uniform samplerCube around : filter_linear_mipmap;               // the place, seen from its middle: what tin and glass show
uniform float shiny = 0.0;                                         // 1 once there is such a picture
uniform float fine = 3.0;                                          // material tiles are this much finer than in the city
uniform sampler2DArray grid_key : filter_linear, repeat_disable;
uniform sampler2DArray grid_neon : filter_linear, repeat_disable;
uniform vec4 grid_at = vec4(0.0, 0.0, 2.0, 1.0);                   // x and z of the first probe, metres between two, how many levels
uniform vec2 grid_n = vec2(2.0, 2.0);
uniform float grid_y[10];
uniform vec4 lamp_at[4];                                           // a few lights that move: place, reach
uniform vec4 lamp_col[4];
uniform vec4 scan_from = vec4(0.0);                                // the Inspector's beam: where it comes from, strength
uniform vec4 scan_side = vec4(1.0, 0.0, 0.0, 0.0);                 // the plane it sweeps with, and cos of half its opening
uniform vec3 scan_to = vec3(0.0, -1.0, 0.0);
uniform vec3 look = vec3(0.0, 2.6, 0.0);                           // what all the eyes look at: the postman's face
uniform float awe = 0.0;                                           // how wide they open
uniform vec4 burn = vec4(1.0);                                     // colour and strength of tubes and bulbs
uniform float lift = 0.0;                                          // a little light of its own
uniform float haze = 1.0;

float level_of(float y, out float f) {
	int n = int(grid_at.w);
	for (int i = 1; i < n; i++) {
		if (y < grid_y[i]) {
			f = clamp((y - grid_y[i - 1]) / (grid_y[i] - grid_y[i - 1]), 0.0, 1.0);
			return float(i - 1);
		}
	}
	f = 1.0;
	return float(max(n - 2, 0));
}

// Six colours a probe, blended by where the surface looks.
vec3 cube(sampler2DArray s, vec3 w, vec3 n, float top) {
	float f;
	float l = level_of(w.y, f);
	vec2 uv = ((w.xz - grid_at.xy) / grid_at.z + 0.5) / grid_n;
	vec3 q = n * n;
	float L = grid_at.w;
	float fx = n.x > 0.0 ? 0.0 : 1.0;
	float fy = n.y > 0.0 ? 2.0 : 3.0;
	float fz = n.z > 0.0 ? 4.0 : 5.0;
	vec3 a = mix(texture(s, vec3(uv, fx * L + l)).rgb, texture(s, vec3(uv, fx * L + l + 1.0)).rgb, f);
	vec3 b = mix(texture(s, vec3(uv, fy * L + l)).rgb, texture(s, vec3(uv, fy * L + l + 1.0)).rgb, f);
	vec3 c = mix(texture(s, vec3(uv, fz * L + l)).rgb, texture(s, vec3(uv, fz * L + l + 1.0)).rgb, f);
	return (a * a * q.x + b * b * q.y + c * c * q.z) * top;
}

// How much of the lamp reaches this spot, whichever way one looks there.
float lamp_seen(vec3 w) {
	float f;
	float l = level_of(w.y, f);
	vec2 uv = ((w.xz - grid_at.xy) / grid_at.z + 0.5) / grid_n;
	float L = grid_at.w;
	float a = mix(texture(grid_key, vec3(uv, L + l)).r, texture(grid_key, vec3(uv, L + l + 1.0)).r, f);
	float b = mix(texture(grid_key, vec3(uv, 2.0 * L + l)).r, texture(grid_key, vec3(uv, 2.0 * L + l + 1.0)).r, f);
	float c = mix(texture(grid_key, vec3(uv, 4.0 * L + l)).r, texture(grid_key, vec3(uv, 4.0 * L + l + 1.0)).r, f);
	return clamp((a * a * 0.3943 + b * b * 0.7279 + c * c * 0.5611) * 1.5 * 1.08 - 0.08, 0.0, 1.0);
}

vec3 in_haze(vec3 c, vec3 w, vec3 eye) {
	float d = length(w - eye);
	float a = (1.0 - exp(-max(d - g_fog_k.x, 0.0) * g_fog_k.y)) * g_fog.a;
	float low = exp(-max(w.y, 0.0) / g_fog2.a);
	vec3 f = mix(g_fog.rgb, g_fog2.rgb, low);
	return mix(c, f, min(a * (1.0 + 0.35 * low), 0.985));
}

float clear_of_haze(vec3 w, vec3 eye) {
	return 1.0 - (1.0 - exp(-max(length(w - eye) - g_fog_k.x, 0.0) * g_fog_k.y)) * g_fog.a;
}

// What shiny things show. The picture of the place, or the painted one of the city as long as there is none.
vec3 mirrored(vec3 r, float rough) {
	vec3 c = surroundings(r);
	if (shiny > 0.0) {
		vec3 p = textureLod(around, r, rough * 5.0 + 0.5).rgb;
		c = mix(c, p * p * (1.35 + 1.6 * p), shiny);
	}
	return c;
}

// On small round things a whole wall is squeezed into a few pixels: the blur follows the curve, or chrome would sparkle.
#define MIRROR(R, ROUGH) mirrored(R, max(ROUGH, 0.2 * log2(max(length(dFdx(R)), length(dFdy(R))) * 90.0 + 0.01)))

// Light that moves: muzzle flashes, beacons, whatever burns.
vec3 moving_light(vec3 w, vec3 n) {
	vec3 to = g_spark.xyz - w;
	float d = dot(to, to) / (g_spark.w * g_spark.w + 0.001);
	vec3 c = g_spark_col.rgb * max(dot(n, normalize(to)) * 0.75 + 0.25, 0.0) / (1.0 + 5.0 * d * d + 2.0 * d) * step(d, 12.0);
	for (int i = 0; i < 4; i++) {
		if (lamp_at[i].w > 0.0) {
			to = lamp_at[i].xyz - w;
			d = dot(to, to) / (lamp_at[i].w * lamp_at[i].w);
			c += lamp_col[i].rgb * max(dot(n, normalize(to)) * 0.75 + 0.25, 0.0) / (1.0 + 5.0 * d * d + 2.0 * d) * step(d, 12.0);
		}
	}
	return c;
}

// The red line of the Inspector's beam, on everything it falls on.
vec3 scanned(vec3 w, vec3 n) {
	if (scan_from.w <= 0.0) {
		return vec3(0.0);
	}
	vec3 to = w - scan_from.xyz;
	float d = length(to);
	to /= d;
	float off = abs(dot(to, scan_side.xyz)) * d;
	float open_ = smoothstep(scan_side.w - 0.01, scan_side.w + 0.01, dot(to, scan_to));
	float line = smoothstep(0.075, 0.02, off) + 0.22 * smoothstep(0.7, 0.0, off);
	return vec3(1.0, 0.07, 0.05) * line * open_ * step(dot(to, n), 0.0) * scan_from.w * 2.4;
}
