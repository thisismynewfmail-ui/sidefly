shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The soft shadow under a sheet of paper. inner: how much of the quad the paper covers. While one half is in the air its
// shadow ends at `reach` (share of the quad, 0 is the crease) and pales to `fade`.
uniform vec2 inner = vec2(0.7);
uniform float reach = 0.7;
uniform float fade = 1.0;
uniform float dark = 0.58;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	vec2 soft = max(1.0 - inner, vec2(0.01));
	float wide = 1.0 + 1.6 * (1.0 - fade) * step(0.0, p.x);
	vec2 e = vec2(p.x < 0.0 ? -p.x - inner.x : (p.x - reach) / wide, abs(p.y) - inner.y) / soft;
	float d = length(max(e, 0.0)) + min(max(e.x, e.y), 0.0) * 0.4;
	ALBEDO = vec3(0.015, 0.012, 0.05);
	ALPHA = pow(clamp(0.80 - d * 0.82, 0.0, 1.0), 1.5) * dark * mix(1.0, fade, smoothstep(-0.04, 0.10, p.x));
}
