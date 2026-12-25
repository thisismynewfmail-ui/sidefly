// Shared by everything in the 3D view. One light, one fog, one kind of paper.
global uniform float g_time;
global uniform vec4 g_cam;     // x, y, half width of the view at z = 0, distance to z = 0
global uniform vec4 g_fog;     // rgb linear, a = strongest amount
global uniform vec4 g_fog_k;   // start distance, 1 / range, page edge haze, night 0..1
global uniform vec4 g_sun;     // multiplies baked light, a = shadow strength
global uniform vec4 g_wind;    // strength, gustiness, where pages stand up (in half views), -

const vec3 SUN_DIR = vec3(-0.40, 0.73, 0.55);

float h11(float n) { return fract(sin(n * 12.9898 + 4.1414) * 43758.5453); }
float h21(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

vec3 foggy(vec3 c, float dist) {
	float f = clamp((dist - g_fog_k.x) * g_fog_k.y, 0.0, 1.0);
	return mix(c, g_fog.rgb, f * (2.0 - f) * g_fog.a);
}

// Light for faces that are not in an atlas: cut edges, the plane, coins.
vec3 daylit(vec3 n) {
	float s = max(dot(n, SUN_DIR), 0.0);
	vec3 sky = mix(vec3(0.46, 0.50, 0.58), vec3(0.62, 0.68, 0.78), n.y * 0.5 + 0.5);
	return (sky * 0.78 + vec3(0.62, 0.56, 0.46) * s) * g_sun.rgb;
}

// Height of the page. Same formula as scripts/world/terrain.gd: what you see is what you hit.
float page_height(float x, vec4 t, vec4 p) {
	if (p.w > 0.5) {
		return t.x * sin(x * t.y - g_time * 1.1 + p.x) + t.z * sin(x * t.w - g_time * 1.9 + p.y);
	}
	float level = smoothstep(4.0, 46.0, x) * (1.0 - smoothstep(p.z - 70.0, p.z - 30.0, x));
	return (t.x * sin(x * t.y + p.x) + t.z * sin(x * t.w + p.y)) * level;
}
