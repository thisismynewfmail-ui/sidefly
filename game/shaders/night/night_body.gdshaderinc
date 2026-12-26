#include "night.gdshaderinc"

varying vec3 v_w;
varying vec3 v_n;
varying vec3 v_o;                        // place and front on the piece itself
varying vec3 v_on;
varying flat vec4 v_inst;                // seed, how freshly it was hit, how far the lids are down, 1 - strength of its tubes
varying flat vec3 v_ec;                  // an eye: its middle ...
varying flat vec3 v_ef;                  // ... and where its cup looks
varying flat vec3 v_eu;

void vertex() {
	vec3 p = VERTEX;
	mat3 m = mat3(MODEL_MATRIX);
	vec4 w = MODEL_MATRIX * vec4(p, 1.0);
	v_w = w.xyz;
	v_o = p;
	v_on = NORMAL;
	v_n = normalize(m * NORMAL);
	v_inst = INSTANCE_CUSTOM;
	v_ec = v_w;
	v_ef = v_n;
	v_eu = vec3(0.0, 1.0, 0.0);
	if (int(COLOR.a * 32.0 + 0.5) == M_EYE) {
		vec3 u = m * vec3(0.0, 1.0, 0.0);
		u = normalize(u - v_ef * dot(u, v_ef) + vec3(0.0001, 0.0, 0.0));
		vec3 r = cross(u, v_ef);
		float size = UV2.x * length(m[0]);
		v_ec = v_w - (r * UV.x + u * (1.0 - UV.y)) * size;
		v_eu = u;
	}
}

// A room behind the glass: five walls, a bulb, somebody at home. rd: the way one looks, along the wall, up it and into it.
vec3 room(vec2 uv, vec3 rd, vec3 glow, float seed, float on) {
	vec2 cell = floor(uv);
	vec2 f = fract(uv);
	float h = hash2(cell + seed * 37.0);
	float h2 = hash2(cell.yx * 3.1 + seed * 11.0);
	const float D = 0.95;
	rd = normalize(vec3(rd.xy, min(rd.z, -0.12)));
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
		if (pick < 0.35) c *= 0.80 + 0.20 * smoothstep(0.45, 0.55, abs(fract(hit.x * 7.0) - 0.5) * 2.0);
		else if (pick < 0.6) c *= 1.0 - 0.35 * smoothstep(0.24, 0.18, length(fract(hit.xy * 6.0) - 0.5));
		vec2 q = abs(hit.xy - vec2(0.30 + 0.4 * h2, 0.62));
		if (max(q.x * 0.9, q.y) < 0.13) c = mix(vec3(0.95), vec3(0.85, 0.25, 0.2), step(max(q.x * 0.9, q.y), 0.095));
		c *= 0.75 + 0.25 * smoothstep(0.0, 0.10, hit.y);                      // skirting
	} else if (tm.y <= t + 1e-4) {
		c = hit.y < 0.5 ? vec3(0.42, 0.26, 0.15) * (0.8 + 0.3 * step(0.5, fract(hit.z * 5.0))) : wall * 0.9;
	} else {
		c = wall * 0.72;
	}
	vec3 bulb = vec3(0.5, 0.86, -0.45 * D);
	vec3 to = bulb - hit;
	c *= 0.30 + 1.25 / (1.0 + 5.0 * dot(to, to));
	float tb = bulb.z / rd.z;
	vec2 pb = ro.xy + rd.xy * tb;
	if (h > 0.45) {
		c = mix(c, vec3(1.6, 1.45, 1.1), smoothstep(0.075, 0.045, length(pb - bulb.xy)));
		c *= 1.0 - 0.7 * step(abs(pb.x - bulb.x), 0.008) * step(bulb.y, pb.y);
	}
	float tr = (-0.55 * D) / rd.z;
	vec2 q = ro.xy + rd.xy * tr;
	float who = fract(h * 13.0);
	float walk = sin(g_time * (0.25 + h2 * 0.3) + h * 40.0);
	vec2 b = q - vec2(0.5 + 0.28 * walk, 0.0);
	float s = 1.0;
	if (who < 0.30) {
		b.y -= 0.02 * abs(sin(g_time * 3.0 + h * 9.0));
		s = min(max(abs(b.x) - 0.10, b.y - 0.34), max(abs(b.x) - 0.15, abs(b.y - 0.47) - 0.11));
	} else if (who < 0.50) {
		s = min(length((b - vec2(0.0, 0.10)) * vec2(0.8, 1.0)) - 0.11, length(b - vec2(0.11, 0.23)) - 0.075);
		s = min(s, max(abs(abs(b.x - 0.11) - 0.05) - 0.022, abs(b.y - 0.30) - 0.035));
	} else if (who < 0.68) {
		vec2 l = q - vec2(0.26, 0.16);
		s = min(max(abs(l.x) - 0.06, abs(l.y + 0.08) - 0.08), length(l - vec2(0.0, 0.13)) - 0.11 - 0.03 * sin(atan(l.y - 0.13, l.x) * 7.0));
	}
	c = mix(c, vec3(0.06, 0.04, 0.07), smoothstep(0.012, -0.004, s) * 0.88);
	c *= mix(vec3(1.0), glow * 1.35, 0.90);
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

// A glossy ball in a rubber cup. p: place on the ball, -1 .. 1; to: where to look, sun: where the lamp is, both seen from the cup.
vec3 eyeball(vec2 p, vec3 iris, vec3 to, vec3 sun, float id, vec3 key, vec3 amb, float doze) {
	float r2 = dot(p, p);
	vec3 n = vec3(p, sqrt(max(1.0 - r2, 0.0)));
	float far = length(to);
	to /= max(far, 0.001);
	vec2 dir = to.xy * (to.z > 0.0 ? 1.0 : 1.0 / max(length(to.xy), 0.2)) * 0.62;
	vec2 idle = vec2(noise1(g_time * 0.7 + id * 20.0) - 0.5, noise1(g_time * 0.6 + id * 50.0) - 0.5) * 0.7;
	vec2 at = mix(idle, dir, smoothstep(75.0, 45.0, far) * smoothstep(-0.55, -0.1, to.z));
	at += 0.015 * vec2(hash1(floor(g_time * 7.0) + id), hash1(floor(g_time * 6.0) - id));
	vec3 g = normalize(vec3(at, sqrt(max(1.0 - dot(at, at), 0.05))));
	float a = acos(clamp(dot(n, g), -1.0, 1.0));
	float wide = awe * smoothstep(40.0, 10.0, far);
	float ir = 0.44;
	float pu = mix(0.19, 0.30, wide);
	float aa = fwidth(a) * 1.2;
	vec3 c = vec3(0.93, 0.90, 0.84) * (0.55 + 0.45 * n.z);
	vec3 tang = n - g * dot(n, g);
	float ang = atan(tang.y, tang.x);
	float ray = 0.80 + 0.13 * sin(ang * 23.0) + 0.07 * sin(ang * 61.0 + 1.0);
	vec3 ic = iris * mix(1.5 * ray, 0.30, smoothstep(ir * 0.55, ir, a));
	c = mix(c, ic, smoothstep(ir + aa, ir - aa, a));
	c = mix(c, vec3(0.012), smoothstep(pu + aa, pu - aa, a));
	float lam = max(dot(n, sun), 0.0);
	c *= amb * (0.75 + 0.25 * n.y) + key * lam * 1.15;
	float bt = fract(g_time * (0.17 + 0.08 * fract(id * 3.0)) + id * 7.0);
	float shut = smoothstep(0.0, 0.014, bt) * smoothstep(0.05, 0.030, bt);
	float top = mix(mix(0.50, 0.80, wide) - 0.16 * fract(id * 5.0), -0.35, shut);
	float bot = mix(-0.66, -0.36, shut);
	top = mix(top, -0.30, clamp(doze, 0.0, 1.0));
	bot = mix(bot, -0.40, clamp(doze, 0.0, 1.0));
	float lt = p.y - (top - 0.30 * p.x * p.x);
	float lb = (bot + 0.26 * p.x * p.x) - p.y;
	float lid = max(lt, lb);
	vec3 rub = vec3(0.075, 0.085, 0.105) * (amb * 1.2 + key * max(dot(normalize(n + vec3(0.0, sign(lt - lb) * 0.35, 0.2)), sun), 0.0) * 1.7);
	float la = fwidth(lid) * 1.2;
	c *= 1.0 - 0.62 * smoothstep(-0.16, 0.0, lid);
	c = mix(c, vec3(0.008), smoothstep(-0.045 - la, -0.045 + la, lid));
	c = mix(c, rub, smoothstep(-la, la, lid));
	float open_ = 1.0 - smoothstep(-la, la, lid) * 0.65;
	c += (key * 0.8 + amb * 0.9) * open_ * smoothstep(0.17, 0.12, length((p - vec2(-0.36, 0.40)) * vec2(1.0, 1.25))) * 1.1;
	c += amb * open_ * smoothstep(0.10, 0.05, length(p - vec2(0.34, -0.38))) * 0.8;
	return c;
}

void fragment() {
	int m = int(COLOR.a * 32.0 + 0.5);
	vec3 base = COLOR.rgb * COLOR.rgb;
	vec3 n = normalize(v_n);
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 v = normalize(eye - v_w);
	float seed = v_inst.x;
	float power = g_fog_k.z * (1.0 - v_inst.w) * burn.a;
	vec3 c;
	float cover = 1.0;
	// the board's own directions: right and up along the picture on it
	vec3 px = dFdx(v_w);
	vec3 py = dFdy(v_w);
	vec2 ux = dFdx(UV);
	vec2 uy = dFdy(UV);
	vec3 tx = px * uy.y - py * ux.y;                       // towards larger u ...
	vec3 ty = -(py * ux.x - px * uy.x);                     // ... and towards smaller v, which is up: the exporter turns v round
	float hand = sign(ux.x * uy.y - ux.y * uy.x);
	float ls = max(dot(tx, tx), dot(ty, ty));
	float il = ls > 1e-24 ? inversesqrt(ls) * hand : 0.0;
	tx *= il;
	ty *= il;
	if (m >= M_NEON && m != M_GLASS && m != M_PRINT) {
		if (m == M_NEON) {
			float on = tube_on(UV2.x, 1.0 - UV2.y, 0.0, seed) * power;
			vec3 b = base * burn.rgb;
			float f = abs(dot(n, v));
			vec3 hot = mix(b, vec3(1.0), 0.62 * smoothstep(0.35, 1.0, f));
			vec3 off = vec3(0.0);
			if (on < 0.99) {                               // a lamp that is off is dark glass: a hint of its colour, a shining rim
				vec3 r = reflect(-v, n);
				off = b * (0.035 + 0.10 * f * f) * (0.35 + g_sky.rgb + g_key.rgb * 0.3) + MIRROR(r, 0.10) * (0.10 + 0.80 * pow(1.0 - f, 3.0));
			}
			c = mix(off, hot * (1.0 + 1.1 * f) * max(on, 1.0), min(on, 1.0));
		} else if (m == M_EYE) {
			vec3 r = cross(v_eu, v_ef);
			vec3 to = look - v_ec;
#ifdef PLACE
			vec3 amb = g_sky.rgb * 0.55 + g_street.rgb * 0.35 + 0.05;
			vec3 key = g_key.rgb * 0.8;
#else
			vec3 k = cube(grid_key, v_w, v_ef, 1.5);
			vec3 amb = g_sky.rgb * k.g + g_street.rgb * k.b + cube(grid_neon, v_w, v_ef, 3.0) * g_fog_k.z + 0.05;
			vec3 key = g_key.rgb * lamp_seen(v_w);
#endif
			amb += moving_light(v_w, v_ef);
			c = eyeball(vec2(UV.x, 1.0 - UV.y), base, vec3(dot(to, r), dot(to, v_eu), dot(to, v_ef)), vec3(dot(LAMP, r), dot(LAMP, v_eu), dot(LAMP, v_ef)), fract(1.0 - UV2.y + seed), key, amb, v_inst.z);
		} else if (m == M_WINDOW) {
			vec2 uv = vec2(UV.x, 1.0 - UV.y);
			float h = hash2(floor(uv) + seed * 57.0);
			float t = floor(g_time * 0.045 + h * 9.0);
			float on = step(hash1(h * 91.0 + t), 0.80);
			vec3 ux_ = normalize(tx);
			vec3 uy_ = normalize(ty);
			c = room(uv, vec3(-dot(v, ux_), -dot(v, uy_), -dot(v, n)), base, seed, on) * mix(1.0, power, 0.5);
			vec3 r = reflect(-v, n);
			c += MIRROR(r, 0.05) * (0.06 + 0.7 * pow(1.0 - max(dot(n, v), 0.0), 4.0)) * (1.0 - 0.5 * on);
			vec2 f = fract(uv);
			c += (g_key.rgb * 0.04 + g_sky.rgb * 0.05) * smoothstep(0.02, 0.0, abs(fract(f.x * 0.9 + f.y * 0.55) - 0.72) - 0.07);
		} else if (m == M_SCREEN) {
			c = show(vec2(UV.x, 1.0 - UV.y), base, UV2.x, seed) * power;
		} else if (m == M_PULSE) {
			float b = mix(g_beat.x, g_beat.y, step(0.5, fract(UV2.x * 3.7)));
			c = base * (0.62 + 0.75 * b) * power;
		} else if (m == M_EQ) {
			vec2 uv = vec2(UV.x, 1.0 - UV.y);
			float bar = floor(uv.x);
			float lv = clamp(0.12 + 0.55 * noise1(g_time * 6.0 + bar * 5.3 + seed * 20.0) + 0.38 * g_beat.x * (0.4 + 0.6 * hash1(bar)), 0.0, 1.0);
			float seg = floor(uv.y * 12.0) / 12.0;
			float on = step(seg, lv);
			vec2 q = abs(vec2(fract(uv.x), fract(uv.y * 12.0)) - 0.5);
			float body = smoothstep(0.46, 0.40, q.x) * smoothstep(0.46, 0.36, q.y);
			vec3 e = mix(base, vec3(1.0, 0.18, 0.35), smoothstep(0.55, 0.95, seg));
			c = e * mix(0.06, 1.7, on) * body * power + 0.01;
		} else {
			vec2 uv = UV * 2048.0 / 6.0;
			vec2 q = abs(fract(uv) - 0.5);
			vec4 d = textureLod(decals, (floor(uv) + 0.5) * 6.0 / 2048.0, 2.0);
			d.a = clamp((d.a - 0.06) / 0.94, 0.0, 1.0);
			d.rgb = linear(d.rgb);
			c = mix(base * 0.06, d.rgb * 1.7, d.a) * smoothstep(0.5, 0.3, max(q.x, q.y)) * power;
		}
	} else {
		// --- material
		vec4 a;
		vec4 d;
		float dist = length(eye - v_w);
		float near = smoothstep(11.0, 2.5, dist);
		if (m == M_PRINT) {
			vec3 q = abs(v_on);
			vec2 pu = q.y > max(q.x, q.z) ? v_o.xz : (q.x > q.z ? v_o.zy : v_o.xy);
			a = texture(mat_a, vec3(pu * 0.125 * fine, 0.0));
			d = texture(mat_d, vec3(pu * 0.125 * fine, 0.0));
			vec4 pr = texture(decals, UV);
			pr.a = clamp((pr.a - 0.06) / 0.94, 0.0, 1.0);
			base = linear(pr.rgb) * (0.78 + 0.22 * linear(a.rgb));
			float ink = max(pr.r, max(pr.g, pr.b));
			cover = mix(1.0 - pow(1.0 - min(pr.a, 0.998), 0.4545), pr.a, smoothstep(0.15, 0.75, ink));
			d.b = 0.26;
		} else if (m == M_GLASS) {
			a = vec4(1.0, 1.0, 1.0, 0.0);
			d = vec4(0.5, 0.5, 1.0, 1.0);
		} else {
			float s = m == M_EDGE ? 1.0 : fine;
			a = texture(mat_a, vec3(UV * s, float(m)));
			d = texture(mat_d, vec3(UV * s, float(m)));
			if (m != M_EDGE) {                                     // close by there is always something finer to see, from afar the tiles must not
				vec4 a2 = texture(mat_a, vec3(UV * s * 0.137 + 0.37, float(m)));
				vec4 d2 = texture(mat_d, vec3(UV * s * 3.7, float(m)));
				a.rgb *= mix(vec3(1.0), a2.rgb * 1.16, 0.22);
				float closer = m == M_WOOD ? 0.12 * near : near;          // planks would show their joints a second time, as thin black lines
				d.rg += (d2.rg - 0.5) * 0.55 * closer;
				a.rgb *= 1.0 - 0.10 * closer * (1.0 - d2.a);
			}
			base = mix(base * linear(a.rgb), vec3(0.84, 0.79, 0.68), clamp((1.0 - a.a) / 0.9, 0.0, 1.0));
		}
		vec2 dn = d.rg * 2.0 - 1.0;
		float gloss = d.b;
		vec3 nn = normalize(n + tx * dn.x + ty * dn.y);
		// --- light
		bool rim = UV2.x > 1.5;
		vec2 lu = rim ? UV2 - vec2(2.0, 0.0) : UV2;
		float nl = max(dot(nn, LAMP), 0.0);
		vec3 light;
		float seen;
		float open_;                                               // how much of the world gets here at all
#ifdef PLACE
		vec3 lk = vec3(0.45, 0.42, 0.10);
		vec3 ln = vec3(0.0);
		if (lu.x >= 0.0) {
			lk = texture(light_key, lu).rgb;
			lk = lk * lk * 1.5;
			ln = texture(light_neon, lu).rgb;
			ln = ln * ln * 3.0;
		}
		float gl = max(dot(n, LAMP), 0.10);
		seen = clamp(lk.r / max(gl, 0.25), 0.0, 1.0);
		if (rim || lu.x < 0.0) {                                    // cut edges look another way than the board they lend their light from
			lk.r = clamp(lk.r * 1.6, 0.0, 1.0) * mix(nl, 0.35, 0.3);
			lk.g *= 1.0 + 0.6 * n.y;
		} else {
			lk.r *= mix(1.0, clamp(max(nl, 0.02) / gl, 0.0, 2.2), 0.85);
			lk.g *= 1.0 + 0.5 * (nn.y - n.y);
		}
		light = g_key.rgb * lk.r + g_sky.rgb * lk.g + g_street.rgb * lk.b + ln * g_fog_k.z;
		open_ = clamp(lk.g * 1.4 + 0.25, 0.0, 1.0);
#else
		vec3 own = vec3(0.8);
		vec3 ln = vec3(0.0);
		if (lu.x >= 0.0) {
			own = texture(light_key, lu).rgb;
			own = own * own * 1.5;
			ln = texture(light_neon, lu).rgb;
			ln = ln * ln * 3.0 * power;
		}
		float ao = clamp(own.r * 1.05, 0.0, 1.2);
		seen = lamp_seen(v_w);
		vec3 lk = cube(grid_key, v_w, nn, 1.5);
		light = g_key.rgb * (seen * nl * mix(0.35, 1.0, ao) + 0.16 * lk.r * ao) + (g_sky.rgb * lk.g + g_street.rgb * lk.b + cube(grid_neon, v_w, nn, 3.0) * g_fog_k.z) * ao + ln;
		open_ = ao;
#endif
		light += moving_light(v_w, nn) * mix(0.55, 1.0, open_);
		c = base * (light + lift * 0.42) * d.a;
		// --- shine
		float metal = (m == M_TIN || m == M_FOIL) ? 1.0 : 0.0;
		vec3 r = reflect(-v, nn);
		float fr = mix(0.045, 0.62, metal) + (1.0 - mix(0.045, 0.62, metal)) * pow(1.0 - max(dot(nn, v), 0.0), 5.0) * (0.5 + 0.5 * metal);
		float sharp = gloss * gloss;
		vec3 env = MIRROR(r, 1.0 - gloss) * mix(sharp, gloss, shiny * 0.7);
		float sp = pow(max(dot(r, LAMP), 0.0), mix(5.0, 80.0, sharp)) * mix(0.10, 1.6, sharp) * seen;
		c += (env * fr * (0.25 + 0.75 * open_) * mix(vec3(1.0), base * 1.6, metal) * 1.5 + g_key.rgb * sp * mix(0.35, 0.9, metal) * gloss) * d.a;
		vec3 fl = g_spark.xyz - v_w;
		c += g_spark_col.rgb * pow(max(dot(r, normalize(fl)), 0.0), mix(6.0, 60.0, sharp)) * gloss * mix(0.3, 1.1, metal) / (1.0 + dot(fl, fl) / (g_spark.w * g_spark.w + 0.001));
		c *= mix(1.0, 0.80, metal);
		c += scanned(v_w, nn);
		c = mix(c, vec3(1.7, 1.5, 1.25) * (0.35 + 0.65 * dot(base, vec3(0.4))) + base, v_inst.y * 0.85);
	}
	c = mix(c, in_haze(c, v_w, eye), haze);
	ALBEDO = finish(c);
#ifdef PRINTED
	ALPHA = cover;
#endif
}
