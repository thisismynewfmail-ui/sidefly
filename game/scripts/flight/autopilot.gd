class_name Autopilot
extends RefCounted
## Flies a FlightSession the way a person would: looks ahead, picks something worth having, steers at it,
## notices late, over-corrects. `skill` runs from 0 (first evening) to 1 (knows every trick).

var skill := 0.5
var rng := RandomNumberGenerator.new()
var _think := 0.0
var _goal := 0.0
var _noise := 0.0


func _init(s := 0.5, seed_value := 1) -> void:
	skill = s
	rng.seed = seed_value


## A believable release: [speed, angle in radians, crisp]
func throw_for(stats: PlaneStats, sweet_deg: float) -> Array:
	var power := clampf(rng.randfn(lerpf(0.66, 0.96, skill), lerpf(0.20, 0.05, skill)), 0.15, 1.0)
	var deg := rng.randfn(sweet_deg + lerpf(6.0, 0.0, skill), lerpf(11.0, 2.5, skill))
	deg = clampf(deg, -12.0, 60.0)
	var crisp := power > 0.9 and absf(deg - sweet_deg) < 4.0
	var spd := lerpf(stats.throw_min, stats.throw_max, power) * (1.08 if crisp else 1.0)
	return [spd, deg_to_rad(deg), crisp]


func fly(s: FlightSession, dt: float) -> void:
	s.stick = 0.0
	s.fast = 0.0
	s.slow = 0.0
	s.burn = false
	if s.phase != FlightSession.Phase.AIR:
		return
	var m := s.m
	var g: float = FlightModel.G * float(s.world.gravity) * s.stats.gravity
	var cl := sqrt(s.stats.cd0 / s.stats.k_ind)
	var v_best := sqrt(g / (s.stats.kl * float(s.world.density) * maxf(cl, 0.3)))
	if s.kicks > 0 and m.airspeed < v_best * 0.98 and m.height < 7.0 and m.path_angle() > -0.35 and s.t > 1.0:
		s.kick()
	if s.fuel > 0.0 and m.height < 16.0 and m.airspeed < v_best * 1.5 and s.t > 1.0:
		s.burn = true
	if s.stats.steer == 0:
		return
	_think -= dt
	if _think <= 0.0:
		_think = lerpf(0.42, 0.06, skill)
		_noise = rng.randfn(0.0, lerpf(0.16, 0.01, skill))
		_goal = _choose(s, v_best)
	var path := m.path_angle()
	var stick := clampf((_goal + _noise - path) * lerpf(2.2, 3.4, skill), -1.0, 1.0)
	if m.alpha > m.alpha_stall - deg_to_rad(lerpf(-1.0, 3.5, skill)):
		stick = minf(stick, -0.1)
	s.stick = stick


func _choose(s: FlightSession, v_best: float) -> float:
	var m := s.m
	var x := s.world_x()
	var y := m.y
	var path := m.path_angle()
	var goal := -1.0 / s.stats.best_glide()
	var best := 0.0
	var items := s.gen.items
	var i := s._cursor
	while i < items.size() and items[i].x < x + 75.0:
		var it := items[i]
		i += 1
		if it.taken or it.x < x + 5.0:
			continue
		var a := atan2(it.y - y, it.x - x)
		if a > 0.5 or a < -0.75:
			continue
		if a > 0.12 and m.airspeed < v_best * 1.08:
			continue
		var worth := 1.0 if it.kind == &"coin" else lerpf(2.0, 7.0, skill)
		var score := worth / (it.x - x + 14.0) * (1.15 - minf(absf(a - path), 1.0))
		if score > best:
			best = score
			goal = a
	if s.in_wave:
		# surf: stay on the shoulder
		goal = clampf((3.4 - m.height) * 0.09, -0.12, 0.16)
	if m.airspeed < v_best * 0.80:
		goal = minf(goal, -0.16)
	elif m.airspeed > v_best * 1.7 and m.height < 30.0:
		goal = maxf(goal, 0.22)
	if m.height < 2.4 and not s.in_wave:
		# hold it off the ground as long as it flies
		goal = maxf(goal, 0.05 if m.airspeed > v_best * 0.82 else -0.03)
	return goal


## Fly the whole throw without drawing anything.
func run(s: FlightSession, limit := 400.0) -> void:
	var dt := FlightSession.STEP * 4.0
	while s.phase != FlightSession.Phase.DONE and s.t < limit:
		fly(s, dt)
		for i in 4:
			if s.active():
				s._tick()
