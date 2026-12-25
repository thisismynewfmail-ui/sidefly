shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Every flying scrap in the game. One buffer of quads; each remembers when and how it was thrown, and the rest is
// worked out here, so a thousand of them cost the script nothing.
//   transform: axis x = velocity, axis y = (size, life, born), axis z = (gravity, drag, spin), origin = start
//   colour:    paint, alpha = how much it glows by itself
//   custom:    shape, seed, stretch, flutter
#include "scrap.gdshaderinc"

varying flat vec4 v_c;
varying flat vec4 v_i;
varying vec2 v_p;
varying float v_t;
varying vec3 v_w;
varying float v_face;

void vertex() {
	vec3 vel = MODEL_MATRIX[0].xyz;
	vec3 a = MODEL_MATRIX[1].xyz;
	vec3 b = MODEL_MATRIX[2].xyz;
	vec3 o = MODEL_MATRIX[3].xyz;
	vec4 k = INSTANCE_CUSTOM;
	float t = g_time - a.z;
	float u = t / max(a.y, 0.001);
	v_t = u;
	v_c = COLOR;
	v_i = k;
	vec2 q = VERTEX.xy * 2.0;
	v_p = q;
	v_face = 1.0;
	if (u < 0.0 || u >= 1.0) {
		POSITION = vec4(2.0, 2.0, 2.0, 1.0);
	} else {
		float d = max(b.y, 0.0001);
		float e = (1.0 - exp(-d * t)) / d;
		vec3 g = vec3(0.0, -b.x, 0.0);
		vec3 p = o + vel * e + g * (t - e) / d;
		vec3 v = vel * exp(-d * t) + g * e;
		// tissue sways as it falls
		p.x += k.w * sin(t * (2.0 + k.y * 2.5) + k.y * 40.0) * min(t, 1.0);
		p.y += k.w * 0.35 * abs(cos(t * (2.0 + k.y * 2.5) + k.y * 40.0)) * min(t, 1.0);
		float size = a.x;
		float shape = floor(k.x + 0.5);
		if (shape == 1.0 || shape == 3.0 || shape == 7.0) {      // star, ring, blot: pop and shrink, or grow
			size *= shape == 3.0 ? mix(0.25, 1.0, 1.0 - pow(1.0 - u, 3.0)) : (shape == 7.0 ? min(1.0, 0.5 + t * 9.0) : smoothstep(0.0, 0.12, u) * (1.0 - u * u));
		} else if (shape == 4.0) {                                 // puff
			size *= 0.45 + 0.8 * sqrt(u);
		} else {
			size *= smoothstep(0.0, 0.06, u) * (1.0 - smoothstep(0.75, 1.0, u));
		}
		float ang = b.z * t + k.y * TAU;
		vec2 r = q;
		if (shape == 0.0 || shape == 5.0) {                          // tumbling scraps: turn over as well as round
			float f = cos(t * (5.0 + 5.0 * k.y) + k.y * 30.0);
			r.y *= mix(f, 1.0, step(0.5, 0.0));
			r.y += 0.10 * sign(f) * q.x * q.x;
			v_face = sign(f);
		}
		if (shape == 2.0) {                                          // streak: lies along its path
			ang = atan(v.y, v.x);
			r *= vec2(1.0 + k.z * length(v), 1.0);
		}
		if (shape == 3.0 || shape == 6.0) {
			ang = k.z;
		}
		vec2 s = vec2(cos(ang), sin(ang));
		r = vec2(r.x * s.x - r.y * s.y, r.x * s.y + r.y * s.x) * size;
		v_w = p + vec3(r, 0.0);
		POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(v_w, 1.0);
	}
}

void fragment() {
	float shape = floor(v_i.x + 0.5);
	vec2 p = v_p;
	float r = length(p);
	float a = 0.0;
	float shade = 1.0;
	float w = fwidth(r) * 1.2 + 0.001;
	float fade = 1.0;
	float add = 0.0;
	if (shape == 0.0) {                              // a torn scrap
		float n = 0.12 * noise1(atan(p.y, p.x) * 3.0 + v_i.y * 60.0);
		vec2 q = abs(p) * vec2(1.0, 1.0 + 0.8 * fract(v_i.y * 7.0));
		float e = max(q.x, q.y) - 0.78 + n;
		a = smoothstep(w, -w, e);
		shade = (v_face > 0.0 ? 1.0 : 0.62) * (0.92 + 0.16 * step(e, -0.10));
	} else if (shape == 1.0) {                       // star
		float an = atan(p.x, p.y);
		float m = abs(mod(an / TAU * 5.0 + 0.5, 1.0) - 0.5) * 2.0;
		a = smoothstep(w, -w, r - mix(0.95, 0.42, m));
	} else if (shape == 2.0) {                       // streak
		float x = (p.x + 1.0) * 0.5;
		a = smoothstep(1.0, 0.0, abs(p.y) / max(x, 0.02)) * x;
		add = 0.6;
	} else if (shape == 3.0) {                       // ring
		float th = mix(0.26, 0.03, v_t);
		a = smoothstep(w, -w, abs(r - 0.86) - th * 0.5) ;
		fade = 1.0 - v_t * v_t;
		add = 0.5;
	} else if (shape == 4.0) {                       // cotton puff
		float n = 0.0;
		for (int i = 0; i < 4; i++) {
			float f = float(i) * 1.7 + v_i.y * 40.0;
			vec2 c = vec2(cos(f), sin(f)) * 0.42;
			n = max(n, 1.0 - length(p - c) / 0.55);
		}
		n = max(n, 1.0 - r / 0.6);
		a = smoothstep(0.0, 0.10, n) * (1.0 - smoothstep(0.35, 1.0, v_t)) * 0.9;
		shade = 0.74 + 0.34 * smoothstep(-0.6, 0.7, p.y - p.x * 0.4) * (0.8 + 0.4 * n);
	} else if (shape == 5.0) {                       // seed, cotton bud
		a = max(smoothstep(w, -w, length(p * vec2(1.0, 2.6) - vec2(0.55, 0.0)) - 0.42), smoothstep(0.08, 0.02, abs(p.y)) * step(-0.9, p.x) * step(p.x, 0.6));
	} else if (shape == 6.0) {                       // a curl of wind, cut from tissue
		float an = atan(p.y, p.x);
		float turn = an / TAU + 0.5;
		float rr = 0.12 + 0.74 * turn;
		float th = 0.16 * turn * (1.0 - v_t);
		a = smoothstep(w, -w, abs(r - rr) - th) * smoothstep(0.0, 0.15, v_t);
		shade = 0.85 + 0.3 * step(r, rr);
	} else if (shape == 7.0) {                       // blot of ink
		float an = atan(p.y, p.x);
		float n = noise1(an * 2.2 + v_i.y * 90.0) * 0.5 + noise1(an * 6.0 + v_i.y * 30.0) * 0.3;
		a = smoothstep(w, -w, r - 0.35 - n * 0.62);
		fade = 1.0 - smoothstep(0.7, 1.0, v_t);
	} else {                                         // spark
		a = exp(-r * r * 7.0);
		add = 1.0;
	}
	a *= fade;
	if (a < 0.004) { discard; }
	vec3 col = v_c.rgb * v_c.rgb;                 // stored as square roots
	vec3 lit = col * (g_key.rgb * 0.62 + g_sky.rgb * 0.9 + 0.12) * shade;
	vec3 c = mix(lit, col * 2.2, v_c.a);
	ALBEDO = finish(c) * a;
	ALPHA = a * (1.0 - add * v_c.a);
}
