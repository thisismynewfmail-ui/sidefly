#include "scrap.gdshaderinc"

uniform sampler2DArray mat_a : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray mat_d : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D decals : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D light_key : filter_linear_mipmap, repeat_disable;
uniform sampler2D light_neon : filter_linear_mipmap, repeat_disable;
uniform float grow = 1.0;            // 1: storeys drop into place, 2: things pop up, 0: always there
uniform float bend = 0.0;            // follows the road
uniform vec4 road = vec4(0.0);       // a1, k1, a2, k2
uniform vec4 road2 = vec4(0.0);      // p1, p2, length, 1 on water
uniform float watch = 1.0;
uniform float doze = 0.0;            // eyelids: 0 awake, 1 fast asleep
uniform vec3 gaze = vec3(0.0);       // a look to follow instead of the letter: x, y, how much
uniform float haze = 1.0;
uniform float lift = 0.0;            // things to pick up carry a little extra light
uniform vec4 tint = vec4(1.0, 1.0, 1.0, 0.0);
uniform vec4 dye = vec4(1.0, 1.0, 1.0, 0.0);      // recolour a whole piece, keeping its light and dark
uniform vec4 burn = vec4(1.0);       // colour and strength of tubes and bulbs
uniform float flap = 0.0;            // 1: a flock of paper cranes; custom.x is the angle at the shoulder, custom.y the bend towards the tip
uniform vec4 drape = vec4(0.0);      // a theatre curtain: how far it is drawn aside, height of the rope, full height, sway

varying vec3 v_w;
varying vec3 v_n;
varying vec2 v_local;
varying flat vec4 v_inst;            // seed, order in the stack, x of the instance, scale
varying flat vec2 v_eye;

float road_height(float x) {
	if (road2.w > 0.5) {                // on water: the same waves the letter lands on
		return road.x * sin(x * road.y - g_time * 1.1 + road2.x) + road.z * sin(x * road.w - g_time * 1.9 + road2.y);
	}
	float l = smoothstep(4.0, 46.0, x) * (1.0 - smoothstep(road2.z - 70.0, road2.z - 30.0, x));
	return (road.x * sin(x * road.y + road2.x) + road.z * sin(x * road.w + road2.y)) * l;
}

void vertex() {
	mat4 m = MODEL_MATRIX;
	vec4 custom = INSTANCE_CUSTOM;
	float ix = m[3].x;
	vec3 p = VERTEX;
	float drop = 0.0;
	vec3 nrm = NORMAL;
	if (flap > 0.5) {
		float s = abs(p.z) - 0.18;
		if (s > 0.0) {
			float sg = sign(p.z);
			float am = custom.x + 0.5 * custom.y * s;
			float an = custom.x + custom.y * s;
			p.y += s * sin(am);
			p.z = sg * (0.18 + s * cos(am));
			nrm.yz = vec2(nrm.y * cos(an) + sg * nrm.z * sin(an), nrm.z * cos(an) - sg * nrm.y * sin(an));
		}
	}
	if (drape.z > 0.5) {
		float up = clamp((drape.z - p.y) / (drape.z - drape.y), 0.0, 1.0);
		float lo = clamp((drape.y - p.y) / drape.y, 0.0, 1.0);
		float w = mix(1.0, p.y > drape.y ? 1.0 - 0.66 * pow(up, 2.2) : 0.34 + 0.34 * pow(lo, 0.7), drape.x);
		p.z = p.z * (1.0 + 1.2 * (1.0 - w)) + 0.9 * (1.0 - w);
		p.x = p.x * w + drape.w * sin(p.y * 0.21 + g_time * 2.3) * (1.0 - p.y / drape.z) * abs(p.x) * 0.05;
	}
	if (grow > 2.5) {
		// coins: a wave of turning runs along the row; custom.y shrinks one that is being taken
		float a = g_time * 2.6 - ix * 0.34 + custom.x * 0.5;
		float k = 1.0 - custom.y;
		p.xz = mat2(vec2(cos(a), -sin(a)), vec2(sin(a), cos(a))) * p.xz;
		nrm.xz = mat2(vec2(cos(a), -sin(a)), vec2(sin(a), cos(a))) * nrm.xz;
		p *= k;
		p.y += 0.10 * sin(g_time * 2.6 - ix * 0.34);
	} else if (grow > 0.5) {
		float r = (g_fog_k.w - ix) / 34.0 - custom.y * 0.85;
		float k = clamp(r * 1.9, 0.0, 1.0);
		if (grow < 1.5) {
			// falls, lands, settles
			float f = clamp(k * 1.35, 0.0, 1.0);
			float b = max(k * 1.35 - 1.0, 0.0) / 0.35;
			drop = (1.0 - f * f) * 60.0 + 1.6 * abs(sin(b * PI)) * exp(-b * 3.0) * step(1.0, k * 1.35);
			float sq = 1.0 - 0.10 * sin(clamp(b, 0.0, 1.0) * PI) * exp(-b * 2.0) * step(0.001, b);
			p.y *= sq;
			p.xz *= mix(1.0, 1.0 / sq, 0.5);
			p *= step(0.001, k);
		} else {
			float e = k - 1.0;
			float s = 1.0 + 2.9 * e * e * e + 1.9 * e * e;
			// what stands right behind a waiting letter ducks away
			s *= 1.0 - g_plane.z * (1.0 - smoothstep(3.0, 6.5, abs(ix - g_plane.x)));
			p *= max(s, 0.0);
		}
	}
	vec4 w = m * vec4(p, 1.0);
	w.y += drop;
	if (bend > 0.5) {
		w.y += road_height(road2.w > 0.5 ? mix(ix, w.x, 0.35) : w.x) * bend;
	}
	v_w = w.xyz;
	v_n = normalize(mat3(m) * nrm);
	v_local = VERTEX.xy;
	v_inst = vec4(custom.x, custom.y, ix, length(m[0].xyz));
	v_eye = (m * vec4(UV2.x, 1.0 - UV2.y, 0.0, 1.0)).xy + vec2(0.0, drop);
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

// A room behind the glass: five walls, a bulb, somebody at home.
vec3 room(vec2 uv, vec3 rd, vec3 glow, float seed, float on) {
	vec2 cell = floor(uv);
	vec2 f = fract(uv);
	float h = hash2(cell + seed * 37.0);
	float h2 = hash2(cell.yx * 3.1 + seed * 11.0);
	const float D = 0.95;
	rd = normalize(vec3(rd.xy, min(rd.z, -0.25)));
	vec3 ro = vec3(f, 0.0);
	vec3 t1 = (vec3(0.0, 0.0, -D) - ro) / rd;
	vec3 t2 = (vec3(1.0, 1.0, 0.0) - ro) / rd;
	vec3 tm = max(t1, t2);
	float t = min(tm.x, min(tm.y, tm.z));
	vec3 hit = ro + rd * t;
	vec3 wall = mix(vec3(0.95, 0.80, 0.55), vec3(0.62, 0.75, 0.72), h2);
	vec3 c;
	if (tm.z <= t + 1e-4) {
		c = wall;
		float pick = fract(h * 7.0);
		if (pick < 0.35) c *= 0.80 + 0.20 * step(0.5, fract(hit.x * 7.0));
		else if (pick < 0.6) c *= 1.0 - 0.35 * step(length(fract(hit.xy * 6.0) - 0.5), 0.2);
		// a picture on the wall
		vec2 q = abs(hit.xy - vec2(0.30 + 0.4 * h2, 0.62));
		if (max(q.x * 0.9, q.y) < 0.13) c = mix(vec3(0.95), vec3(0.85, 0.25, 0.2), step(max(q.x * 0.9, q.y), 0.095));
	} else if (tm.y <= t + 1e-4) {
		c = hit.y < 0.5 ? vec3(0.42, 0.26, 0.15) * (0.8 + 0.3 * step(0.5, fract(hit.z * 5.0))) : wall * 0.9;
	} else {
		c = wall * 0.72;
	}
	vec3 bulb = vec3(0.5, 0.86, -0.45 * D);
	vec3 to = bulb - hit;
	c *= 0.30 + 1.25 / (1.0 + 5.0 * dot(to, to));
	// the bulb itself, on its string
	float tb = (bulb.z) / rd.z;
	vec2 pb = ro.xy + rd.xy * tb;
	if (h > 0.45) {
		c = mix(c, vec3(1.6, 1.45, 1.1), smoothstep(0.075, 0.045, length(pb - bulb.xy)));
		c *= 1.0 - 0.7 * step(abs(pb.x - bulb.x), 0.008) * step(bulb.y, pb.y);
	}
	// residents: a silhouette half way in
	float tr = (-0.55 * D) / rd.z;
	vec2 q = ro.xy + rd.xy * tr;
	float who = fract(h * 13.0);
	float walk = sin(g_time * (0.25 + h2 * 0.3) + h * 40.0);
	vec2 b = q - vec2(0.5 + 0.28 * walk, 0.0);
	float s = 1.0;
	if (who < 0.30) {                       // box head
		b.y -= 0.02 * abs(sin(g_time * 3.0 + h * 9.0));
		s = min(max(abs(b.x) - 0.10, b.y - 0.34), max(abs(b.x) - 0.15, abs(b.y - 0.47) - 0.11));
	} else if (who < 0.50) {                // cat
		s = min(length((b - vec2(0.0, 0.10)) * vec2(0.8, 1.0)) - 0.11, length(b - vec2(0.11, 0.23)) - 0.075);
		s = min(s, max(abs(abs(b.x - 0.11) - 0.05) - 0.022, abs(b.y - 0.30) - 0.035));
	} else if (who < 0.68) {                // plant
		vec2 l = q - vec2(0.26, 0.16);
		s = min(max(abs(l.x) - 0.06, abs(l.y + 0.08) - 0.08), length(l - vec2(0.0, 0.13)) - 0.11 - 0.03 * sin(atan(l.y - 0.13, l.x) * 7.0));
	}
	c = mix(c, vec3(0.06, 0.04, 0.07), smoothstep(0.012, -0.004, s) * 0.88);
	c *= mix(vec3(1.0), glow * 1.35, 0.90);
	// curtains
	if (fract(h2 * 5.0) < 0.4) {
		float edge = min(f.x, 1.0 - f.x);
		float fold = 0.72 + 0.28 * sin(edge * 70.0 + 2.0 * sin(f.y * 5.0));
		vec3 cloth = mix(vec3(0.85, 0.25, 0.22), vec3(0.20, 0.55, 0.60), step(0.5, h)) * glow;
		c = mix(c, cloth * fold * (0.55 + 0.4 * f.y), smoothstep(0.215, 0.205, edge + 0.03 * f.y));
	}
	vec3 off = vec3(0.020, 0.022, 0.045) + c * 0.03;
	return mix(off, c * 1.75, on);
}

// Little shows on the screens, drawn in fat pixels.
vec3 show(vec2 uv, vec3 col, float phase, float seed) {
	vec2 g = vec2(22.0, 30.0);
	vec2 id = floor(uv * g);
	vec2 p = (id + 0.5) / g;
	vec2 dotp = fract(uv * g) - 0.5;
	float k = floor(g_time * 0.16 + seed * 5.0 + phase * 7.0);
	float pick = hash1(k + seed * 13.0);
	float v = 0.0;
	vec3 c2 = vec3(1.0, 0.25, 0.55);
	if (pick < 0.34) {
		v = step(0.5, fract(p.y * 3.0 + abs(p.x - 0.5) * 2.0 - g_time * 0.9));
	} else if (pick < 0.67) {
		vec2 q = (p - vec2(0.5, 0.52 + 0.06 * sin(g_time * 3.0))) * vec2(1.0, 1.36) * 2.4;
		v = step(length(q), 0.72) * (1.0 - step(length(q - vec2(0.34, 0.16)), 0.62));
		v += 0.8 * step(0.93, hash2(id + k)) * step(0.4, noise1(g_time * 3.0 + hash2(id) * 30.0));
		c2 = vec3(1.0, 0.85, 0.45);
	} else {
		float bar = floor(p.x * 7.0);
		v = step(p.y, 0.15 + 0.7 * noise1(g_time * 5.0 + bar * 7.7) * (0.6 + 0.4 * g_beat.x));
	}
	vec3 c = mix(col * 0.10, mix(col, c2, step(0.5, p.y) * 0.6), v);
	return c * smoothstep(0.52, 0.34, max(abs(dotp.x), abs(dotp.y))) * 2.2;
}

vec3 eyeball(vec2 p, vec3 iris, vec2 mid, float seed, vec3 key, vec3 amb) {
	float r2 = dot(p, p);
	vec3 n = vec3(p, sqrt(max(1.0 - r2, 0.0)));
	float id = hash2(floor(mid * 3.7)) + seed;
	// follow the letter, with small nervous jumps
	vec2 to = g_plane.xy - mid;
	float far = length(to);
	vec2 look = to / max(far, 0.001) * (0.50 * far / (far + 9.0));
	vec2 idle = vec2(noise1(g_time * 0.7 + id * 20.0) - 0.5, noise1(g_time * 0.6 + id * 50.0) - 0.5) * 0.7;
	look = mix(idle, look, smoothstep(170.0, 90.0, far) * watch);
	look = mix(look, gaze.xy + 0.06 * idle, gaze.z);
	look += 0.015 * vec2(hash1(floor(g_time * 7.0) + id), hash1(floor(g_time * 6.0) - id));
	vec3 g = normalize(vec3(look, sqrt(max(1.0 - dot(look, look), 0.05))));
	float a = acos(clamp(dot(n, g), -1.0, 1.0));
	float awe = g_plane.w * smoothstep(120.0, 30.0, far);
	float ir = 0.44;
	float pu = mix(0.19, 0.30, awe);
	float aa = fwidth(a) * 1.2;
	vec3 c = vec3(0.93, 0.90, 0.84) * (0.55 + 0.45 * n.z);
	vec3 tang = n - g * dot(n, g);
	float ray = 0.80 + 0.20 * sin(atan(tang.y, tang.x) * 23.0);
	vec3 ic = iris * mix(1.5 * ray, 0.30, smoothstep(ir * 0.55, ir, a));
	c = mix(c, ic, smoothstep(ir + aa, ir - aa, a));
	c = mix(c, vec3(0.012), smoothstep(pu + aa, pu - aa, a));
	float lam = max(dot(n, LAMP), 0.0);
	c *= amb * (0.75 + 0.25 * n.y) + key * lam * 1.15;
	// rubber lids
	float bt = fract(g_time * (0.17 + 0.08 * fract(id * 3.0)) + id * 7.0);
	float shut = smoothstep(0.0, 0.014, bt) * smoothstep(0.05, 0.030, bt);
	float top = mix(mix(0.50, 0.80, awe) - 0.16 * fract(id * 5.0), -0.35, shut);
	float bot = mix(-0.66, -0.36, shut);
	float nap = clamp(doze * (1.0 - 0.05 * sin(g_time * 1.1)), 0.0, 1.0);
	top = mix(top, -0.24, nap);
	bot = mix(bot, -0.52, nap);
	float lt = p.y - (top - 0.30 * p.x * p.x);
	float lb = (bot + 0.26 * p.x * p.x) - p.y;
	float lid = max(lt, lb);
	vec3 rub = vec3(0.075, 0.085, 0.105) * (amb * 1.2 + key * max(dot(normalize(n + vec3(0.0, sign(lt - lb) * 0.35, 0.2)), LAMP), 0.0) * 1.7);
	float la = fwidth(lid) * 1.2;
	c *= 1.0 - 0.62 * smoothstep(-0.16, 0.0, lid);
	c = mix(c, vec3(0.008), smoothstep(-0.045 - la, -0.045 + la, lid));
	c = mix(c, rub, smoothstep(-la, la, lid));
	// wet highlights
	float open_ = 1.0 - smoothstep(-la, la, lid) * 0.65;
	c += key * open_ * (smoothstep(0.17, 0.12, length((p - vec2(-0.36, 0.40)) * vec2(1.0, 1.25))) * 1.25);
	c += amb * open_ * smoothstep(0.10, 0.05, length(p - vec2(0.34, -0.38))) * 0.8;
	return c;
}

void fragment() {
	int m = int(COLOR.a * 32.0 + 0.5);
	vec3 base = COLOR.rgb * COLOR.rgb;
	vec3 n = normalize(v_n);
	vec3 v = normalize(CAMERA_POSITION_WORLD - v_w);
	float seed = v_inst.x;
	vec3 c;
	float cover = 1.0;
	if (m >= M_NEON && m != M_GLASS && m != M_PRINT) {
		float up = lit_up(v_inst.z, 0.4);
		if (m == M_NEON) {
			float on = tube_on(UV2.x, 1.0 - UV2.y, v_inst.z, seed) * burn.a;
			base *= burn.rgb * burn.rgb;
			float f = abs(dot(n, v));
			vec3 hot = mix(base, vec3(1.0), 0.62 * smoothstep(0.35, 1.0, f));
			c = mix(base * 0.16 + 0.02, hot * (1.0 + 1.1 * f) * g_fog_k.z, on);
		} else if (m == M_EYE) {
			vec3 amb = g_sky.rgb * 0.55 + g_street.rgb * 0.35;
			c = eyeball(vec2(UV.x, 1.0 - UV.y), base, v_eye, seed, g_key.rgb * 0.95, amb);
		} else if (m == M_WINDOW) {
			vec2 uv = vec2(UV.x, 1.0 - UV.y);
			float h = hash2(floor(uv) + seed * 57.0);
			float t = floor(g_time * 0.045 + h * 9.0);
			float on = step(hash1(h * 91.0 + t), 0.80) * step(h * 0.8 + 0.05, up);
			c = room(uv, -v, base, seed, on) * mix(1.0, g_fog_k.z, 0.5);
			vec3 r = reflect(-v, n);
			c += surroundings(r) * (0.05 + 0.5 * pow(1.0 - max(dot(n, v), 0.0), 4.0)) * (1.0 - 0.6 * on);
			vec2 f = fract(uv);
			c += (g_key.rgb * 0.05 + g_sky.rgb * 0.05) * smoothstep(0.02, 0.0, abs(fract(f.x * 0.9 + f.y * 0.55) - 0.72) - 0.07);
		} else if (m == M_SCREEN) {
			c = show(vec2(UV.x, 1.0 - UV.y), base, UV2.x, seed) * up * g_fog_k.z;
		} else if (m == M_PULSE) {
			float b = mix(g_beat.x, g_beat.y, step(0.5, fract(UV2.x * 3.7)));
			float on = smoothstep(0.0, 0.3, up - UV2.x * 0.4);
			c = base * mix(0.10, 0.62 + 0.75 * b, on) * g_fog_k.z;
		} else if (m == M_EQ) {
			vec2 uv = vec2(UV.x, 1.0 - UV.y);
			float bar = floor(uv.x);
			float lv = clamp(0.12 + 0.55 * noise1(g_time * 6.0 + bar * 5.3 + seed * 20.0) + 0.38 * g_beat.x * (0.4 + 0.6 * hash1(bar)), 0.0, 1.0);
			float seg = floor(uv.y * 12.0) / 12.0;
			float on = step(seg, lv) * up;
			vec2 q = abs(vec2(fract(uv.x), fract(uv.y * 12.0)) - 0.5);
			float body = smoothstep(0.46, 0.40, q.x) * smoothstep(0.46, 0.36, q.y);
			vec3 e = mix(base, vec3(1.0, 0.18, 0.35), smoothstep(0.55, 0.95, seg));
			c = e * mix(0.06, 1.7, on) * body * g_fog_k.z + 0.01;
		} else {
			vec2 uv = UV * 2048.0 / 6.0;
			vec2 q = abs(fract(uv) - 0.5);
			vec4 d = textureLod(decals, (floor(uv) + 0.5) * 6.0 / 2048.0, 2.0);
			d.a = clamp((d.a - 0.06) / 0.94, 0.0, 1.0);
			d.rgb = linear(d.rgb);
			c = mix(base * 0.06, d.rgb * 1.7, d.a) * smoothstep(0.5, 0.3, max(q.x, q.y)) * up * g_fog_k.z;
		}
	} else {
		// --- material
		vec4 a;
		vec4 d;
		if (m == M_PRINT) {
			a = texture(mat_a, vec3(v_local.x * 0.125, -v_local.y * 0.125, 0.0));
			d = texture(mat_d, vec3(v_local.x * 0.125, -v_local.y * 0.125, 0.0));
			vec4 pr = texture(decals, UV);
			pr.a = clamp((pr.a - 0.06) / 0.94, 0.0, 1.0);
			base = linear(pr.rgb) * (0.78 + 0.22 * linear(a.rgb));
			// blending happens on the finished picture, so dark ink needs a little less cover to look the same
			float ink = max(pr.r, max(pr.g, pr.b));
			cover = mix(1.0 - pow(1.0 - min(pr.a, 0.998), 0.4545), pr.a, smoothstep(0.15, 0.75, ink));
			d.b = 0.26;
		} else if (m == M_GLASS) {
			a = vec4(1.0, 1.0, 1.0, 0.0);
			d = vec4(0.5, 0.5, 1.0, 1.0);
		} else {
			a = texture(mat_a, vec3(UV, float(m)));
			d = texture(mat_d, vec3(UV, float(m)));
			base = mix(base * linear(a.rgb), vec3(0.84, 0.79, 0.68), clamp((1.0 - a.a) / 0.9, 0.0, 1.0));
		}
		base = mix(base, tint.rgb, tint.a);
		if (dye.a > 0.5) { base = mix(base, linear(dye.rgb) * (0.35 + 0.9 * dot(base, vec3(0.333))) * 1.5, 0.92); }
		vec2 dn = d.rg * 2.0 - 1.0;
		float gloss = d.b;
		vec3 up_ = abs(n.y) > 0.9 ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0);
		vec3 tx = normalize(cross(up_, n));
		vec3 ty = cross(n, tx);
		vec3 nn = normalize(n + tx * dn.x + ty * dn.y);
		// --- light
		bool rim = UV2.x > 1.5;
		vec2 lu = rim ? UV2 - vec2(2.0, 0.0) : UV2;
		vec3 lk = vec3(0.45, 0.42, 0.30);
		vec3 ln = vec3(0.0);
		if (lu.x >= 0.0) {
			lk = texture(light_key, lu).rgb;
			lk = lk * lk * 1.5;
			ln = texture(light_neon, lu).rgb;
			ln = ln * ln * 3.0;
		}
		float seen = clamp(lk.r / 0.56, 0.0, 1.0);         // how much of the lamp gets here
		float nl = max(dot(nn, LAMP), 0.0);
		if (rim || lu.x < 0.0) {
			lk.r = lk.r / 0.561 * nl;
			lk.g *= 1.0 + 0.9 * n.y;
			lk.b *= 1.0 - 0.8 * n.y;
		} else {
			float gl = max(dot(n, LAMP), 0.12);
			lk.r *= mix(1.0, clamp(nl / gl, 0.0, 2.2), 0.85);
			lk.g *= 1.0 + 0.5 * (nn.y - n.y);
			lk.b *= 1.0 - 0.6 * (nn.y - n.y);
		}
		float power = g_fog_k.z * lit_up(v_inst.z, 0.3);
		vec3 light = g_key.rgb * lk.r + g_sky.rgb * lk.g + g_street.rgb * lk.b + ln * power;
		// the letter carries a little light of its own
		vec3 ls = g_spark.xyz - v_w;
		float ld = dot(ls, ls) / (g_spark.w * g_spark.w + 0.001);
		light += g_spark_col.rgb * max(dot(nn, normalize(ls)) * 0.7 + 0.3, 0.0) / (1.0 + 5.0 * ld * ld + 2.0 * ld) * step(ld, 9.0);
		c = base * (light + lift * 0.42) * d.a;
		// --- shine
		float metal = (m == M_TIN || m == M_FOIL) ? 1.0 : 0.0;
		vec3 r = reflect(-v, nn);
		float fr = mix(0.045, 0.62, metal) + (1.0 - mix(0.045, 0.62, metal)) * pow(1.0 - max(dot(nn, v), 0.0), 5.0) * (0.5 + 0.5 * metal);
		float sharp = gloss * gloss;
		vec3 env = surroundings(r) * sharp;
		float sp = pow(max(dot(r, LAMP), 0.0), mix(5.0, 80.0, sharp)) * mix(0.10, 1.6, sharp) * seen;
		c += (env * fr * (0.35 + 0.65 * lk.g) * mix(vec3(1.0), base * 1.6, metal) * 1.5 + g_key.rgb * sp * mix(0.35, 0.9, metal) * gloss) * d.a;
		c *= mix(1.0, 0.80, metal);
	}
	c = mix(c, hazed(c, v_w), haze);
	ALBEDO = finish(c);
#ifdef PRINTED
	ALPHA = cover;
#endif
}
