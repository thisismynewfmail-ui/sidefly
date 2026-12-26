// Shared by everything in the city.

global uniform float g_time;
global uniform vec4 g_cam;        // x, y, half width of the view at the play plane, distance
global uniform vec4 g_plane;      // where the letter is: x, y, hush (1 while it waits on the street), wonder (how amazing it is right now, 0..1)
global uniform vec4 g_key;        // the big lamp, rgb
global uniform vec4 g_sky;        // light from above, rgb
global uniform vec4 g_street;     // light from below, rgb
global uniform vec4 g_fog;        // haze up high: rgb, amount
global uniform vec4 g_fog2;       // haze at street level: rgb, height where it has gone
global uniform vec4 g_fog_k;      // start, 1 / range, neon power, x up to which the city has built itself
global uniform vec4 g_beat;       // kick, snare, hats, bar position 0..1
global uniform vec4 g_spark;      // a light that travels with the letter: x, y, z, radius
global uniform vec4 g_spark_col;  // rgb
global uniform vec4 g_wind;       // strength, gustiness, -, -

const vec3 LAMP = vec3(-0.3943, 0.7279, 0.5611);     // towards the lamp; art/bake.py uses the same one

const int M_CARD = 0;
const int M_EDGE = 1;
const int M_WOOD = 3;
const int M_TIN = 7;
const int M_FOIL = 8;
const int M_TAPE = 14;
const int M_NEON = 16;
const int M_EYE = 17;
const int M_WINDOW = 18;
const int M_SCREEN = 19;
const int M_LED = 20;
const int M_EQ = 21;
const int M_GLASS = 22;
const int M_PRINT = 23;
const int M_PULSE = 24;

// The renderer passes unshaded colour straight through, so light is computed in linear space here and
// finished here too: a filmic curve, hot colours running to white, then encoding for the screen.
vec3 linear(vec3 c) {
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

vec3 finish(vec3 c) {
	c = max(c, vec3(0.0));
	float l = max(c.r, max(c.g, c.b));
	c = mix(c, vec3(l), 0.42 * smoothstep(1.1, 4.5, l));
	c = c * (1.0 + c * 0.11) / (1.0 + c * 0.86) * 1.22;
	c = pow(clamp(c, vec3(0.0), vec3(1.0)), vec3(0.4545));
	return c;
}

// How high the street is at x, for something that stands at ix; on water these are the same waves the letter lands on.
float street(float x, float ix, vec4 road, vec4 road2) {
	if (road2.w > 0.5) {
		x = mix(ix, x, 0.35);
		return road.x * sin(x * road.y - g_time * 1.1 + road2.x) + road.z * sin(x * road.w - g_time * 1.9 + road2.y);
	}
	float l = smoothstep(4.0, 46.0, x) * (1.0 - smoothstep(road2.z - 70.0, road2.z - 30.0, x));
	return (road.x * sin(x * road.y + road2.x) + road.z * sin(x * road.w + road2.y)) * l;
}

// Somebody pushes from the side: a box rocks on its edge and hops, a stem bends. push.x is 0 for a box and one part in its
// height for a stem, push.y the angle, to the right, push.z how high it hops. scripts/world/pavement.gd does the pushing.
void nudge(inout vec3 p, inout vec3 n, vec3 push, float seed) {
	float a = push.y;
	float x = p.x;
	if (push.x > 0.0) {
		float q = clamp(push.x * p.y, 0.0, 1.3);
		a += 0.014 * (sin(g_time * 1.7 + seed * 31.0) + 0.6 * sin(g_time * 2.9 + seed * 57.0));      // there is always some air moving
		float off = 0.5 * a * p.y * q;
		a *= q;
		p.xy = vec2(off + x * cos(a), p.y - x * sin(a));
	} else {
		p.xy = vec2(x * cos(a) + p.y * sin(a), p.y * cos(a) - x * sin(a) + push.z);
	}
	n.xy = vec2(n.x * cos(a) + n.y * sin(a), n.y * cos(a) - n.x * sin(a));
}

// How big something is that pops up on the pavement: it springs up when the city wakes, and ducks away behind a waiting letter.
float popped(float ix) {
	float e = clamp((g_fog_k.w - ix) / 34.0 * 1.9, 0.0, 1.0) - 1.0;
	float s = 1.0 + 2.9 * e * e * e + 1.9 * e * e;
	return max(s * (1.0 - g_plane.z * (1.0 - smoothstep(3.0, 6.5, abs(ix - g_plane.x)))), 0.0);
}

float hash1(float n) {
	return fract(sin(n * 91.3458) * 47453.5453);
}

float hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise1(float x) {
	float i = floor(x);
	float f = fract(x);
	return mix(hash1(i), hash1(i + 1.0), f * f * (3.0 - 2.0 * f));
}

// How far along something is with switching itself on: 0 before the city reaches it, 1 when done.
float lit_up(float x, float phase) {
	return clamp((g_fog_k.w - x - 6.0) / 26.0 - phase * 0.25, 0.0, 1.0);
}

// Is this tube on right now? Phases of 2 and more are chasing bulbs.
float tube_on(float phase, float at, float x, float seed) {
	float up = lit_up(x, fract(phase) * 0.7);
	if (phase >= 1.99) {
		float c = fract(g_time * 1.35 - phase);
		return smoothstep(0.0, 0.06, up) * (0.22 + 0.78 * smoothstep(0.55, 0.45, c));
	}
	float draw = smoothstep(at - 0.02, at + 0.02, up * 1.35);
	phase = floor(phase * 1024.0 + 0.5) / 1024.0;      // the same number for every pixel of a tube, or it breaks out in spots
	float k = hash1(phase * 17.0 + seed * 31.0);
	float buzz = 1.0;
	if (k > 0.86) {                                // one tube in seven is tired
		float t = g_time * (0.6 + k) + k * 50.0;
		buzz = mix(0.25, 1.0, step(0.16, fract(t * 0.21)) * step(0.10, noise1(t * 9.0)) + step(0.5, fract(t * 0.11)));
		buzz = min(buzz, 1.0);
	}
	float catch_ = 1.0 - 0.8 * step(0.5, noise1(g_time * 24.0 + phase * 90.0)) * (1.0 - smoothstep(0.75, 1.0, up)) * step(0.001, up);
	return draw * buzz * catch_ * (0.90 + 0.10 * g_beat.x);
}

vec3 hazed(vec3 c, vec3 w) {
	float d = g_cam.w - w.z;
	float a = (1.0 - exp(-max(d - g_fog_k.x, 0.0) * g_fog_k.y)) * g_fog.a;
	float low = exp(-max(w.y, 0.0) / g_fog2.a);
	vec3 f = mix(g_fog.rgb, g_fog2.rgb, low);
	a = min(a * (1.0 + 0.35 * low), 0.985);
	return mix(c, f, a);
}

// The same haze for somebody who stands in the middle of it.
vec3 hazed_around(vec3 c, vec3 w, vec3 eye) {
	float d = length(w - eye);
	float a = (1.0 - exp(-max(d - g_fog_k.x, 0.0) * g_fog_k.y)) * g_fog.a;
	float low = exp(-max(w.y, 0.0) / g_fog2.a);
	return mix(c, mix(g_fog.rgb, g_fog2.rgb, low), min(a * (1.0 + 0.35 * low), 0.985));
}

float haze_left(vec3 w) {
	float d = g_cam.w - w.z;
	return 1.0 - (1.0 - exp(-max(d - g_fog_k.x, 0.0) * g_fog_k.y)) * g_fog.a;
}

// What shiny things see: lamp, sky, haze, street, and two strips of neon.
vec3 surroundings(vec3 r) {
	vec3 c = mix(g_street.rgb * 0.55, g_fog.rgb * 0.9, smoothstep(-0.55, 0.05, r.y));
	c = mix(c, g_sky.rgb * 1.15, smoothstep(0.0, 0.75, r.y));
	float band = r.x * 1.6 + r.y * 0.55;
	c += g_fog2.rgb * 1.6 * smoothstep(0.10, 0.0, abs(band - 0.62));
	c += g_street.rgb * 1.1 * smoothstep(0.07, 0.0, abs(band + 0.95));
	c += g_key.rgb * 1.7 * smoothstep(0.86, 0.97, dot(r, LAMP));
	return c;
}
