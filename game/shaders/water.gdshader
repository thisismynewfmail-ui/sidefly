shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// The sea: one sheet of crinkled cellophane with bubble wrap under it. Every fold is a small mirror. What the mirrors
// see is drawn by water.gd on two little pictures: the shore, lane by lane, and whatever is afloat.
// The same mesh turns down at the front like the wall of an aquarium: there we look into the layers.

#include "scrap.gdshaderinc"

const float COLS = 512.0;
const float ROWS = 16.0;
const float PAD = 18.0;               // rows per lane, one spare above and below
const int LANES = 5;
const int FLOATS = 14;
const int RINGS = 6;

uniform sampler2DArray mat_a : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray mat_d : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D shore : filter_linear, repeat_enable;
uniform sampler2D afloat : filter_linear, repeat_disable;
uniform vec4 road = vec4(0.0);        // a1, k1, a2, k2 of the swell
uniform vec4 road2 = vec4(0.0);       // p1, p2
uniform vec4 lane[LANES];             // depth, metres per column, metres per row, how sure we are of it
uniform vec4 boat[FLOATS];            // what is afloat: x, y, z, size
uniform vec4 boat_pic[FLOATS];        // its picture: corner (texels), size (texels)
uniform vec4 boat_box[FLOATS];        // left edge, bottom edge (metres), metres per texel, how brightly it is lit
uniform int boats = 0;
uniform vec4 ring[RINGS];             // x, z, when, how hard
uniform vec4 deep : source_color = vec4(0.02, 0.09, 0.14, 1.0);
uniform vec4 shallow : source_color = vec4(0.08, 0.42, 0.48, 1.0);
uniform vec4 wrap : source_color = vec4(0.45, 0.80, 0.82, 1.0);
uniform vec4 sky_top = vec4(0.05, 0.1, 0.3, 1.0);
uniform vec4 sky_mid = vec4(0.1, 0.3, 0.4, 1.0);
uniform vec4 sky_low = vec4(0.2, 0.4, 0.5, 1.0);
uniform float moon = 0.0;             // where the Moon hangs, metres across per metre away
uniform float moonlight = 0.0;

varying vec3 v_w;
varying float v_deep;                 // 0 on the sheet; on the wall, metres below it

float swell(float x) {
	return road.x * sin(x * road.y - g_time * 1.1 + road2.x) + road.z * sin(x * road.w - g_time * 1.9 + road2.y);
}

float swell_slope(float x) {
	return road.x * road.y * cos(x * road.y - g_time * 1.1 + road2.x) + road.z * road.w * cos(x * road.w - g_time * 1.9 + road2.y);
}

// Something fell in: rings run out from it.
float ripple(vec2 at, out vec2 slope) {
	float h = 0.0;
	slope = vec2(0.0);
	for (int i = 0; i < RINGS; i++) {
		float age = g_time - ring[i].z;
		if (ring[i].w <= 0.0 || age < 0.0 || age > 6.0) {
			continue;
		}
		vec2 d = at - ring[i].xy;
		float l = length(d) + 0.001;
		float k = l - age * 6.5 - 0.6;
		float e = exp(-k * k * 0.10) * exp(-age * 0.75) * smoothstep(0.0, 0.15, age) * ring[i].w;
		h += e * sin(k * 1.9) * 0.30;
		slope += d / l * e * cos(k * 1.9) * 0.62;
	}
	return h;
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_deep = UV.y;
	float h = swell(w.x);
	// behind the quay the sea has ideas of its own
	h = mix(h, swell(w.x * 0.83 + w.z * 0.55), smoothstep(-26.0, -60.0, w.z)) * mix(1.0, 0.2, smoothstep(-45.0, -95.0, w.z));
	vec2 s;
	h += ripple(w.xz, s) * smoothstep(-26.0, -16.0, w.z);
	w.y = h - v_deep;
	v_w = w;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

vec3 sky_at(vec3 r) {
	float h = r.y / max(length(r.xz), 0.05) * 3.2;
	vec3 c = mix(linear(sky_low.rgb), linear(sky_mid.rgb), smoothstep(-0.25, 0.42, h));
	c = mix(c, linear(sky_top.rgb), smoothstep(0.30, 1.5, h));
	return mix(g_fog.rgb, c * 0.88, 0.35 + 0.5 * smoothstep(0.1, 0.9, h));
}

// The big ones at the horizon have more lights than anybody has counted. They run down the sea towards us, in stripes.
// rgb: lights, a: how much of a tower there is. fold: how the sheet leans here
vec4 skyline(vec3 w, float far, vec2 fold) {
	float x = g_cam.x + (w.x - g_cam.x) * (g_cam.w + 430.0) / far;
	float mass = smoothstep(0.30, 0.50, noise1(x * 0.012 + 3.0) * 0.8 + noise1(x * 0.05) * 0.2);
	float u = x / 6.0 + 0.8 * sin(x * 0.043) + 0.10 * fold.x + 0.06 * fold.y;
	float id = floor(u);
	float h = hash1(id * 1.7 + 0.3);
	float h2 = hash1(id * 3.1 + 0.7);
	vec3 ink = h < 0.34 ? vec3(0.03, 0.88, 0.76) : (h < 0.56 ? vec3(0.30, 0.13, 1.0) : (h < 0.90 ? vec3(1.0, 0.60, 0.28) : vec3(1.0, 0.16, 0.10)));
	float on = step(0.40, h2) * (0.35 + 1.1 * (h2 - 0.40)) * smoothstep(0.50, 0.08, abs(fract(u) - 0.5) / (0.55 + 0.45 * h));
	float broken = 0.28 + 0.72 * smoothstep(-0.35, 0.55, fold.x * 0.7 + fold.y * 0.5 + 0.45 * sin(w.z * (0.24 + 0.16 * h2) + id * 2.4 + g_time * 0.9) * exp(-far * 0.004));
	float through = exp(max(far - g_fog_k.x, 0.0) * g_fog_k.y * 0.62);                // light gets further through haze than walls do
	return vec4(ink * on * mass * broken * 1.25 * g_fog_k.z * through, mass);
}

// Follow a ray that has bounced off the sheet back to the shore.
vec3 mirrored(vec3 o, vec3 r, vec4 big) {
	vec3 c = vec3(0.0);
	float left = 1.0;
	float power = g_fog_k.z;
	r.z = min(r.z, -0.12);
	for (int i = 0; i < boats; i++) {
		vec4 b = boat[i];
		float t = (b.z - o.z) / r.z;
		if (t < 0.0) {
			continue;
		}
		vec2 q = (o.xy + r.xy * t - b.xy) / b.w;
		vec2 e = (q - boat_box[i].xy) / boat_box[i].z;
		if (e.x > 0.0 && e.y > 0.0 && e.x < boat_pic[i].z && e.y < boat_pic[i].w) {
			vec4 m = textureLod(afloat, (boat_pic[i].xy + e) / vec2(textureSize(afloat, 0)), 0.0);
			c += left * m.a * m.rgb * m.rgb * 2.4 * boat_box[i].w;
			left *= 1.0 - m.a;
		}
	}
	for (int i = 0; i < LANES; i++) {
		float t = (lane[i].x - o.z) / r.z;
		if (t < 0.0 || left < 0.04) {
			continue;
		}
		vec3 q = o + r * t;
		float row = clamp(q.y / lane[i].z, -0.5, ROWS - 0.5);
		vec4 m = textureLod(shore, vec2(q.x / (lane[i].y * COLS), (float(i) * PAD + 1.5 + row) / (PAD * float(LANES))), 0.0);
		float a = m.a * lane[i].w;
		vec3 k = hazed(m.rgb * m.rgb * 2.4, q);
		c += left * a * k;
		left *= 1.0 - a;
	}
	float top = max(c.r, max(c.g, c.b));
	c *= mix(vec3(0.30, 0.56, 0.66), vec3(1.0), smoothstep(0.08, 0.60, top)) / (1.0 + 0.30 * top);
	return c + left * (mix(sky_at(r), g_fog.rgb * 1.3, big.a * 0.55) + big.rgb);
}

vec3 sheet(vec3 w, vec3 v) {
	float far = g_cam.w - w.z;
	float close = 1.0 - smoothstep(-24.0, -60.0, w.z);
	// two layers of folds: big ones that lie still, small ones that breathe. Seen this flat they lie down like waves
	vec2 p = vec2(w.x, w.z * 0.62);
	float big = mix(58.0, 23.0, close);
	vec2 u1 = p / big + 0.0035 * vec2(sin(g_time * 0.21), cos(g_time * 0.17));
	vec2 u2 = vec2(p.x * 0.94 - p.y * 0.42, p.x * 0.30 + p.y * 1.15) / (big * 0.46) + vec2(g_time * 0.0022, 0.0);
	vec2 c1 = texture(mat_d, vec3(u1, 8.0)).rg * 2.0 - 1.0;
	vec2 c2 = texture(mat_d, vec3(u2, 8.0)).rg * 2.0 - 1.0;
	float l1 = (texture(mat_a, vec3(u1, 8.0), 1.6).g - 0.918) * 18.0;   // every facet has one number: how it leans
	float l2 = (texture(mat_a, vec3(u2, 8.0), 1.6).g - 0.918) * 18.0;
	float crease = smoothstep(0.50, 1.0, length(c1)) + 0.45 * smoothstep(0.55, 1.0, length(c2));
	vec2 rs;
	ripple(w.xz, rs);
	// the letter, flying low, draws a V behind it
	float low = 1.0 - smoothstep(1.2, 4.5, g_plane.y - swell(g_plane.x));
	float bx = g_plane.x - w.x;
	float e = abs(w.z) - 0.4 - bx * 0.30;
	rs.y += low * smoothstep(-0.5, 0.8, bx) * exp(-e * e * 2.2) * exp(-bx * 0.07) * 0.5 * sign(w.z);
	float s = mix(swell_slope(w.x * 0.83 + w.z * 0.55), swell_slope(w.x), close);
	float rough = mix(0.45, 1.0, close);
	vec3 n = normalize(vec3(-s - rs.x + rough * (0.05 * l2 + 0.07 * c1.x + 0.03 * c2.x), 1.0, -rs.y + rough * (0.080 * l1 + 0.040 * l2 + 0.10 * c1.y + 0.05 * c2.y)));
	float nv = max(dot(n, v), 0.02);
	// what the fold shows us
	vec3 r = reflect(-v, n);
	r.x = mix(-v.x, r.x, 0.45);                                       // the picture may tremble sideways, not fall apart
	r.y = max(r.y, 0.015);
	float out_ = smoothstep(-40.0, -58.0, w.z);
	vec3 seen = mirrored(w, r, out_ > 0.0 ? out_ * skyline(w, far, vec2(l1, l2)) : vec4(0.0));
	// what lies under it: bubble wrap over the dark
	vec2 q = w.xz - v.xz / max(v.y, 0.12) * 0.55 + vec2(l1 * 0.35 + l2 * 0.2, l1 * 0.9);
	vec2 bu = vec2(q.x, q.y * 0.45) / 8.4;
	vec4 ba = texture(mat_a, vec3(bu, 11.0));
	vec4 bd = texture(mat_d, vec3(bu, 11.0));
	vec3 bn = normalize(vec3((bd.r * 2.0 - 1.0) * 1.1, 1.0, (bd.g * 2.0 - 1.0) * 1.1));
	float dome = mix(0.42, smoothstep(0.80, 0.93, ba.g), close);          // far out nobody can count bubbles
	float lamp = max(dot(bn, LAMP), 0.0);
	float shore_ = smoothstep(-9.0, 3.5, w.z);                          // towards the audience the film is clear
	vec3 under = mix(deep.rgb, shallow.rgb, 0.16 + (0.14 + 0.30 * shore_) * dome) * (g_sky.rgb * 1.1 + g_street.rgb * 0.5 + g_key.rgb * lamp * 0.60);
	under += wrap.rgb * g_key.rgb * pow(max(dot(reflect(-v, bn), LAMP), 0.0), 14.0) * (0.35 + 0.55 * shore_) * close;
	under *= 0.86 + 0.20 * l1;
	float fr = pow(1.0 - nv, 4.0);
	float mirror = clamp(0.13 + (0.95 - 0.25 * shore_) * fr + 0.07 * l2, 0.08, 0.86);
	// thin film: a breath of violet on one side of a fold, of green on the other
	vec3 film_ = mix(vec3(0.86, 1.08, 1.04), vec3(1.06, 0.90, 1.16), smoothstep(-0.7, 0.7, l2 + 0.6 * l1 + 0.5 * sin(w.x * 0.21)));
	vec3 c = under * (1.0 - 0.80 * mirror) + seen * film_ * mirror * 0.90;
	// folds catch the lamp as the swell lifts them
	vec3 m = normalize(vec3(-s * 1.7 - rs.x + 0.34 * l2 + 0.22 * c1.x - 0.12, 0.66, 0.42 + 0.30 * l1 + 0.20 * c1.y - rs.y));
	float glint = pow(max(dot(m, normalize(v + LAMP)), 0.0), 60.0);
	float edge = crease * (0.25 + 0.75 * smoothstep(-0.2, 0.9, c1.x * -0.6 + c1.y * -0.5 + l2 * 0.6));
	c += g_key.rgb * vec3(0.78, 1.0, 1.04) * film_ * (glint * 0.60 + edge * 0.10) * mix(0.22, 1.0, close);
	c += seen * edge * 0.30;
	// it puckers around whatever stands in it
	float foot = textureLod(shore, vec2(w.x / (lane[0].y * COLS), 1.6 / (PAD * float(LANES))), 0.0).a * exp(-pow((w.z - lane[0].x - 0.7) * 1.1, 2.0));
	foot = max(foot, 0.6 * exp(-pow((w.z - lane[1].x - 0.4) * 1.3, 2.0)) * lane[1].w);
	for (int i = 0; i < boats; i++) {
		vec4 b = boat[i];
		float x0 = b.x + boat_box[i].x * b.w;
		float x1 = x0 + boat_pic[i].z * boat_box[i].z * b.w;
		float wet = step(b.y + boat_box[i].y * b.w, 0.6);
		foot = max(foot, wet * smoothstep(x0 - 0.6, x0 + 0.9, w.x) * smoothstep(x1 + 0.6, x1 - 0.9, w.x) * exp(-pow((w.z - b.z - 0.5) * 1.1, 2.0)));
	}
	c += (g_key.rgb * 0.30 + g_sky.rgb * 0.36 + seen * 0.4) * foot * (0.55 + 0.45 * sin(w.x * 2.3 + l1 * 4.0 + g_time * 1.7)) * (0.7 + 0.5 * l2);
	// far out whole towers stand in it up to their knees: a dark place at their feet, and a seam of foam
	for (int i = 3; i < LANES; i++) {
		float d = (w.z - lane[i].x) / (0.045 * far);
		if (d > 0.0 && d < 6.0) {
			float wet = textureLod(shore, vec2(w.x / (lane[i].y * COLS), (float(i) * PAD + 1.5) / (PAD * float(LANES))), 0.0).a * lane[i].w;
			float swash = 0.55 + 0.28 * noise1(w.x * 0.55 + g_time * 0.5) + 0.12 * sin(g_time * 0.9 + w.x * 0.13);
			c *= 1.0 - 0.72 * wet * exp(-d * 0.8);
			c += (g_key.rgb * 0.55 + g_sky.rgb * 0.8) * wet * smoothstep(swash, swash - 0.35, d) * (0.65 + 0.5 * l2);
		}
	}
	// and the Moon lays a road across it
	float mx = (w.x - g_cam.x) / far - moon;
	float path = exp(-mx * mx * 260.0) * moonlight * smoothstep(0.55, 1.0, 0.5 + 0.5 * l1 + 0.4 * s + 0.25 * l2);
	c += vec3(1.0, 0.95, 0.80) * path;
	// the letter shines on it a little, and sees itself
	vec3 ls = g_spark.xyz - w;
	float ld = dot(ls, ls) / (g_spark.w * g_spark.w + 0.001);
	c += g_spark_col.rgb * (0.10 + 0.30 * mirror) / (1.0 + 5.0 * ld * ld + 2.0 * ld) * step(ld, 9.0);
	if (w.z > 0.05) {
		vec2 at = w.xy + r.xy * (-w.z / r.z) - g_plane.xy;
		c = mix(c, g_key.rgb * 0.5 + g_sky.rgb * 0.5, 0.75 * smoothstep(1.0, 0.65, length(at * vec2(0.85, 2.1))));
	}
	// the cut edge at the front is folded over
	c += (g_key.rgb * 0.30 + g_sky.rgb * 0.25) * smoothstep(3.62, 3.9, w.z) * (0.7 + 0.3 * l1);
	return c;
}

float film(float x, float i) {
	return 0.17 * sin(x * 0.37 + i * 2.1 + g_time * 0.23) + 0.07 * sin(x * 1.31 - i * 1.7) + 0.03 * sin(x * 3.7 + i);
}

// Bubble wrap cut through: flat on top, round below. u from the middle of the flat side, in radii.
vec2 cell(vec2 u, float px) {
	float d = max(length(u * vec2(1.0, 1.06)) - 1.0, -u.y);
	float skin = smoothstep(0.10 + px, 0.10 - px, abs(d + 0.09));
	float shine = smoothstep(0.20, 0.10, length((u - vec2(-0.42, 0.40)) * vec2(1.0, 1.5))) + 0.45 * smoothstep(0.10, 0.02, abs(length(u - vec2(0.0, 0.02)) - 0.72)) * smoothstep(0.1, 0.8, u.x + u.y * 0.4);
	return vec2(smoothstep(px, -px, d), skin * smoothstep(px, -px, d) * (0.55 + 0.45 * smoothstep(0.8, -0.6, u.x + u.y)) + shine);
}

// The front of the aquarium. x along it, q metres below the surface.
vec3 wall(float x, float q) {
	float px = g_cam.w / 1300.0;                                     // about a pixel, in metres
	vec4 near = textureLod(shore, vec2(x / (lane[2].y * COLS), (2.0 * PAD + 3.0) / (PAD * float(LANES))), 0.0);
	vec4 edge = textureLod(shore, vec2(x / (lane[1].y * COLS), (1.0 * PAD + 3.4) / (PAD * float(LANES))), 0.0);
	vec3 shine = near.rgb * near.rgb * 0.8 + edge.rgb * edge.rgb * 1.6;
	vec3 from = g_sky.rgb * 1.1 + g_key.rgb * 0.35 + shine * g_fog_k.z * 0.8;
	vec2 f = vec2(x, q * 1.25) / 11.0;
	float l1 = (texture(mat_a, vec3(f + vec2(0.0, 0.004 * sin(g_time * 0.3)), 8.0), 2.0).g - 0.918) * 18.0;
	vec2 c1 = texture(mat_d, vec3(f + vec2(0.0, 0.004 * sin(g_time * 0.3)), 8.0)).rg * 2.0 - 1.0;
	float crease = smoothstep(0.45, 0.95, length(c1));
	float down = exp(-q * 0.30);
	vec3 c = mix(deep.rgb, shallow.rgb, down * 0.62) * from * (0.30 + 0.62 * down);
	c *= 1.0 + 0.13 * l1;
	c += from * wrap.rgb * crease * 0.05 * down;
	// shafts of light
	float sx = x + q * 0.55;
	float shaft = smoothstep(0.52, 0.95, noise1(sx * 0.42 + g_time * 0.05) * 0.7 + noise1(sx * 1.3 - g_time * 0.08) * 0.42);
	c += (from * 0.30 + shine * 0.35) * shallow.rgb * 1.6 * shaft * exp(-q * 0.34);
	// something is always going somewhere down there
	for (int i = 0; i < 2; i++) {
		float k = float(i);
		float way = k < 0.5 ? 1.0 : -1.0;
		float sp = 15.0 + 6.0 * k;
		float fx = x * way - g_time * (0.55 + 0.35 * k) + k * 7.0;
		float id = floor(fx / sp);
		float size = 0.55 + 0.75 * hash1(id + k * 9.0);
		vec2 z = vec2(fract(fx / sp) - 0.5, 0.0) * sp;
		z.y = (q - 2.7 - 2.2 * hash1(id * 1.7 + k) - 0.22 * sin(g_time * 0.8 + id)) * 1.0;
		z /= size;
		float tail = 0.06 * sin(g_time * 5.0 + id * 3.0) * step(z.x, -0.3);
		z.y += tail * (-z.x - 0.3) * 3.0;
		float body = length(z * vec2(1.0, 2.5)) - 0.78;
		float fin = max(abs(z.y) - (-z.x - 0.66) * 0.75, z.x + 0.55);
		fin = max(fin, -z.x - 1.18);
		float s = min(body, fin);
		float in_ = smoothstep(px / size, -px / size, s) * step(0.35, hash1(id * 3.1 + k * 5.0));
		vec3 col = mix(shallow.rgb * 1.7, vec3(1.0, 0.30, 0.20), step(0.80, hash1(id * 5.3 + k)));
		col = col * from * (0.42 + 0.45 * smoothstep(0.25, -0.3, z.y)) * exp(-q * 0.13);
		col = mix(col, vec3(0.01), smoothstep(0.10, 0.06, length(z - vec2(0.45, -0.08))));
		c = mix(c, col, in_ * 0.85);
	}
	// bubbles on their way up
	for (int i = 0; i < 2; i++) {
		float k = float(i);
		float w = 2.9 + 1.7 * k;
		float id = floor(x / w + k * 0.5);
		float h = hash1(id + k * 31.0);
		float y = 9.0 - mod(g_time * (0.55 + 0.4 * h) + h * 40.0, 9.0);
		vec2 z = vec2((fract(x / w + k * 0.5) - 0.5) * w - (h - 0.5) * w * 0.6 - 0.12 * sin(y * 2.0 + h * 9.0), q - y);
		float r = 0.07 + 0.11 * fract(h * 7.0);
		float d = length(z);
		c += wrap.rgb * from * (0.55 * smoothstep(0.035 + px, 0.0, abs(d - r)) + 0.9 * smoothstep(r * 0.4, 0.0, length(z - vec2(-r * 0.35, -r * 0.35)))) * exp(-q * 0.12);
	}
	// sheets of film between the layers
	for (int i = 0; i < 4; i++) {
		float k = float(i);
		float at = 1.72 + k * (1.05 + 0.35 * k) + film(x, k);
		c *= mix(1.0, 0.80, smoothstep(at - px, at + px, q));
		c += from * wrap.rgb * (0.20 * smoothstep(0.045 + px, 0.0, abs(q - at)) + 0.055 * smoothstep(0.55, 0.0, q - at) * step(at, q)) * (0.8 + 0.4 * l1) * exp(-q * 0.16);
	}
	// two rows of bubble wrap, cut through
	for (int i = 1; i >= 0; i--) {
		float k = float(i);
		float w = 0.86 - 0.10 * k;
		float at = 0.16 + 0.70 * k + 0.5 * film(x, k + 5.0) * k;
		float id = floor(x / w + 0.5 * k);
		float r = 0.385 - 0.05 * k;
		vec2 u = vec2((fract(x / w + 0.5 * k) - 0.5) * w, q - at) / r;
		vec2 b = cell(u, px / r);
		float tone = 0.8 + 0.35 * hash1(id + k * 17.0);
		vec3 inner = mix(shallow.rgb * 1.25, wrap.rgb, 0.20 + 0.25 * smoothstep(1.0, 0.0, u.y)) * from * (0.55 - 0.15 * k) * tone;
		c = mix(c, inner, b.x * (0.80 - 0.15 * k));
		c += (g_key.rgb * 0.45 + from * 0.35) * wrap.rgb * b.y * (0.62 - 0.22 * k);
		c += (g_key.rgb * 0.30 + from * 0.45) * wrap.rgb * smoothstep(0.030 + px, 0.0, abs(q - at + 0.02)) * (0.75 - 0.25 * k);
	}
	// the fold at the very top
	c = mix(c, (g_key.rgb * 0.75 + g_sky.rgb * 0.9 + shine * 0.5) * (0.75 + 0.20 * l1), smoothstep(0.11 + px, 0.11 - px, q));
	return c;
}

void fragment() {
	vec3 c;
	if (v_deep > 0.0001) {
		c = wall(v_w.x, v_deep);
	} else {
		c = sheet(v_w, normalize(CAMERA_POSITION_WORLD - v_w));
	}
	c = hazed(c, v_w);
	ALBEDO = finish(c);
}
