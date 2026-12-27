class_name FlightSession
extends RefCounted
## One throw, from the hand to a standstill. Owns the flight model and every rule that touches it.
##
## The view feeds in controls, calls advance(delta) and reads `events`; the balancing bots do exactly the
## same without a view. Powerups act through wind, thrust or carrying forces, so the wing always flies.

enum Phase { READY, AIR, GROUND, DONE }

const STEP := FlightModel.STEP
# The 4:15: an engine and four wagons on a street with hills. What it weighs is felt uphill, and downhill too.
const TRAIN := 14.5                ## how fast it runs on the flat
const TRAIN_PULL := 3.4            ## what its engine can do, metres per second squared
const TRAIN_ROOF := 3.4            ## all its roofs are this high above the rails
const TRAIN_STOP := 9.0            ## it waits with its nose this far beyond the middle of the station
## Every one of them: how far its middle lies behind the nose of the train, where its axles are, and how far its roof reaches
## to the back and to the front.
const TRAIN_CARS := [[3.35, [-1.72, 0.12, 2.02], -2.92, 2.0], [8.45, [-1.2, 1.2], -2.17, 2.17], [12.80, [-1.2, 1.2], -2.17, 2.17],
	[17.15, [-1.2, 1.2], -2.17, 2.17], [21.50, [-1.2, 1.2], -2.17, 2.17]]

# The sky is a cloth. Whoever climbs all the way up sees the beam it hangs from, the things the weather is made with,
# and the Stagehand, who throws letters back into the picture.
const EDGE := 165.0                ## from here on you see how it is done
const LID := 178.0                 ## right under the beam: no way through
const LOFT_STEP := 110.0           ## from one hook on the beam to the next
const LOFT: Array[StringName] = [&"lamp", &"stars", &"fan", &"can"]
const AFLOAT := 0.20               ## a letter on the water lies with its middle this high above it
const REACH := 0.50                ## seconds the Stagehand's arm is on its way
const GRIP := 0.90                 ## and that long it has got you

class Wave:
	var x: float
	var v: float
	var left: float
	var life: float
	var up: float
	var push: float
	var reach: float
	var top: float
	var big: bool


var gen: LevelGen
var world: Dictionary
var stats: PlaneStats
var m := FlightModel.new()
var phase := Phase.READY
var events: Array[Dictionary] = []

# controls
var stick := 0.0
var slow := 0.0
var fast := 0.0
var burn := false

# progress of this throw
var t := 0.0
var clock := 0.0               ## world time, keeps running between throws
var x0 := 0.0
var dir := 1.0                 ## -1 when thrown to the left (flown in a mirror)
var crisp := false
var coins := 0                 ## value collected
var coin_count := 0
var streak := 0
var best_streak := 0
var apex := 0.0
var kicks := 0
var bounces := 0
var rescues := 0
var fuel := 0.0
var loops := 0
var surf_time := 0.0
var skim_time := 0.0
var stalls := 0
var flock := 0                 ## wild cranes following us
var snaps := 0                 ## times through the Snapper's open mouth
var _staked := 0               ## coins that have been through it already

# running effects, seconds left
var t_puff := 0.0
var t_push := 0.0
var t_cracker := 0.0
var t_kite := 0.0
var t_double := 0.0
var t_magnet := 0.0
var t_cranes := 0.0
var t_lantern := 0.0
var t_bolt := 0.0
var t_comet := 0.0
var t_tail := 0.0              ## comet tail upgrade: double coins
var t_soak := 0.0
var t_streak := 0.0
var burning := false
var waves: Array[Wave] = []
var in_wave := false
var riding: Dictionary = {}    ## the wagon under us, if any: {s, car, v, slope, top}
var hand := -1.0               ## seconds since the Stagehand reached for us, -1 before
var t_rain := 0.0              ## out of the watering can
var sunk := -1.0               ## seconds since the sea took the letter, -1 as long as it has not
var loft_time := 0.0           ## spent up there
var broke := false             ## the lamp, of all things

# interpolation
var px := 0.0
var py := 0.0
var pth := 0.0
var blend := 0.0

var _acc := 0.0
var _push_a := 0.0
var _cursor := 0
var _tick_n := 0
var _still := 0.0
var _air := 0.0
var _turn := 0.0
var _last_path := 0.0
var _stall_t := 0.0
var _was_stalled := false
var _wx := 0.0
var _wy := 0.0
var _ex := 0.0
var _ey := 0.0
var _seen := {}
var _surf_pay := 0.0
var _skim_pay := 0.0
var _torii := 0
var _star := 0
var _waves_caught := 0
var _whale_used := false
var _rng := RandomNumberGenerator.new()
var _touch_t := 0.0
var _hand_p := Vector2.ZERO
var _hand_v := Vector2.ZERO
var _hand_a := 0.0
var _fans := 0
var _rain_pay := 0.0
var _rest_t := 0.0             ## when the letter came to rest on the water, and how far it was from lying still
var _rest_y := 0.0
var _rest_a := 0.0


func _init(level: LevelGen, plane: PlaneStats) -> void:
	gen = level
	world = level.world
	stats = plane
	stats.apply(m)


## Put the plane in the hand at x.
func ready_at(x: float) -> void:
	x0 = x
	m.x = x
	m.y = gen.ground(x) + 0.3
	px = m.x
	py = m.y
	phase = Phase.READY
	gen.ensure(x + 700.0)


## speed in m/s, angle in radians, world space (angle beyond 90 degrees throws left). from: where the hand let go, if it
## was not over the place where the letter lay; metres are counted from there.
func launch(y: float, spd: float, angle: float, is_crisp := false, from := NAN) -> void:
	if not is_nan(from):
		x0 = from
	dir = 1.0 if absf(angle) <= PI * 0.5 else -1.0
	var a := angle if dir > 0.0 else (PI - angle if angle > 0.0 else -PI - angle)
	crisp = is_crisp
	m.launch(x0, y, spd, a)
	phase = Phase.AIR
	kicks = stats.kicks
	bounces = stats.bounces
	rescues = stats.rescues
	fuel = stats.fuel
	_rng.seed = int(x0 * 97.0) + int(spd * 1000.0)
	_last_path = a
	px = m.x
	py = m.y
	pth = m.theta
	_mark_ink()
	if stats.tailwind and dir > 0.0:
		t_push = 1.5
		_push_a = 6.0
	emit(&"launch", {"speed": spd, "angle": rad_to_deg(a), "crisp": is_crisp, "left": dir < 0.0})


func emit(kind: StringName, data := {}) -> void:
	data["kind"] = kind
	events.append(data)


func world_x() -> float:
	return x0 + dir * (m.x - x0)


func distance() -> float:
	return absf(m.x - x0)


## Position and pitch between physics steps, for smooth drawing at any frame rate.
func view_x() -> float:
	return x0 + dir * (lerpf(px, m.x, blend) - x0)


func view_y() -> float:
	if phase == Phase.DONE and sunk >= 0.0:            # it goes on rocking while the sign counts
		return gen.terrain.height(world_x(), clock) + AFLOAT + _rest_y * exp((_rest_t - clock) * 5.0)
	return lerpf(py, m.y, blend)


func view_theta() -> float:
	if phase == Phase.DONE and sunk >= 0.0:
		return _on_wave() + _rest_a * exp((_rest_t - clock) * 4.0)
	return lerp_angle(pth, m.theta, blend)


## How a letter lies on the water that is under it right now: with its nose a little up, tilted by the wave.
func _on_wave() -> float:
	return atan(gen.terrain.slope(world_x(), clock) * dir) + 0.06


func active() -> bool:
	return phase == Phase.AIR or phase == Phase.GROUND


func boosted() -> bool:
	return t_push > 0.0 or t_cracker > 0.0 or t_bolt > 0.0 or t_comet > 0.0 or burning


func advance(delta: float) -> void:
	_acc = minf(_acc + delta, 0.1)
	while _acc >= STEP:
		_acc -= STEP
		if active():
			px = m.x
			py = m.y
			pth = m.theta
			_tick()
		else:
			clock += STEP
			_roll(STEP)
	blend = _acc / STEP


## The world goes on while nobody is flying.
func idle(delta: float) -> void:
	clock += delta
	var n := ceili(delta / 0.02)
	for i in n:
		_roll(delta / n)


## Rubber band. Returns true if it fired.
func kick() -> bool:
	if phase != Phase.AIR or kicks <= 0:
		return false
	kicks -= 1
	t_push = 0.30
	_push_a = stats.kick_speed / 0.30
	m.pinch = maxf(m.pinch, 0.55)
	m.sep = 0.0
	_boosted_now()
	emit(&"kick", {"left": kicks})
	return true


func _boosted_now() -> void:
	if stats.comet_time > 0.0:
		t_tail = stats.comet_time


# --- One physics tick ---------------------------------------------------------------------------------

func _tick() -> void:
	var dt := STEP
	t += dt
	clock += dt
	_tick_n += 1
	_roll(dt)
	var x := world_x()
	var y := m.y

	if _tick_n % 60 == 1:
		gen.ensure(x + 700.0)
	if hand >= 0.0:
		hand += dt
		if in_hand():
			_in_hand(dt)
			return
	if sunk >= 0.0:
		_float(dt)
		return

	_ex = 0.0
	_ey = 0.0
	_sample_air(x, y)
	_move_waves(dt, x, y)

	var g_scale: float = float(world.gravity) * stats.gravity
	var control := stick if stats.steer and phase == Phase.AIR else 0.0
	var brake := slow if stats.steer and phase == Phase.AIR else 0.0
	var dive := fast if stats.steer and phase == Phase.AIR else 0.0
	var thrust := 0.0
	burning = false

	# --- effects
	if t_puff > 0.0:
		t_puff -= dt
		_wy += 9.0 * stats.wind_gain * minf(t_puff * 3.0, 1.0)
	if t_push > 0.0:
		t_push -= dt
		var s := maxf(m.speed(), 1.0)
		_ex += _push_a * m.vx / s
		_ey += _push_a * m.vy / s
	if t_cracker > 0.0:
		t_cracker -= dt
		thrust += 24.0
		control = clampf(control + 0.35 * sin(t * 23.0), -1.0, 1.0)
	if t_kite > 0.0:
		t_kite -= dt
		_carry(16.0, 7.0, 3.4)
		if t_kite <= 0.0:
			emit(&"kite_end", {"x": x, "y": y})
	if t_cranes > 0.0:
		t_cranes -= dt
		_carry(maxf(17.0, minf(m.vx, 26.0)), 3.6, 4.2)
		m.sep = 0.0
	if t_comet > 0.0:
		t_comet -= dt
		_carry(54.0, 3.0 * sin(t_comet * 1.7), 3.0)
		m.sep = 0.0
	if t_lantern > 0.0:
		t_lantern -= dt
		g_scale *= 0.12
		_ex += maxf(14.5 - m.vx, 0.0) * 1.6
		_ey += (2.7 - m.vy) * 1.5
	if t_bolt > 0.0:
		t_bolt -= dt
		var s := maxf(m.speed(), 1.0)
		var want := maxf(40.0 - s, 0.0) * 2.4
		_ex += want * m.vx / s
		_ey += want * m.vy / s
		m.sep = 0.0
	if t_soak > 0.0:
		t_soak -= dt
		g_scale *= 1.22
	if burn and fuel > 0.0 and phase == Phase.AIR:
		burning = true
		fuel -= dt / stats.burn_life
		thrust += stats.thrust
		if t_tail < 0.3:
			_boosted_now()
	if stats.sail > 0.0 and m.height > 12.0:
		var s := maxf(m.speed(), 1.0)
		_ex += stats.sail * m.vx / s
		_ey += stats.sail * m.vy / s
	t_double = maxf(t_double - dt, 0.0)
	t_magnet = maxf(t_magnet - dt, 0.0)
	t_tail = maxf(t_tail - dt, 0.0)
	if t_streak > 0.0:
		t_streak -= dt
		if t_streak <= 0.0:
			if streak >= 8:
				emit(&"streak_end", {"n": streak})
			streak = 0

	if stats.gyro > 0 and control > 0.0:
		# back off smoothly as the wing nears its limit
		control *= clampf((m.alpha_stall - m.alpha) / deg_to_rad(4.0), 0.0, 1.0)

	# --- fly
	var ground := gen.terrain.height(x, clock)
	var slope := gen.terrain.slope(x, clock) * dir
	var vg := 0.0
	var vgy := 0.0
	var plat := _platform(x, y)
	if plat > -900.0:
		ground = plat
		slope = float(riding.slope) * dir
		vg = riding.v
		vgy = vg * float(riding.slope)
		_wx += vg * 0.9 * (1.0 - smoothstep(0.7, 2.4, y - plat))        # behind the engine it is nearly calm
	m.vx += _ex * dt
	m.vy += _ey * dt
	m.step(dt, control, brake, dive, _wx * dir, _wy, ground, thrust, world.density, g_scale)
	if m.y > LID - 16.0:
		_lid(dt)
	if t_rain > 0.0:
		_rain(dt)
	x = world_x()
	y = m.y
	apex = maxf(apex, m.height)

	# --- ground
	_air += dt
	if world.surface == "water" and not in_wave:
		if t > 0.12 and m.clearance(ground, slope) < 0.0 and not _saved(x, y):
			_splash(x, y, slope)
			return
	elif m.y - ground < 1.35:
		m.vx -= vg * dir
		m.vy -= vgy
		var hit := m.collide(ground, slope, maxf(0.55 / m.friction, 1.0) if not riding.is_empty() else 1.0)      # roofs are not waxed
		m.vx += vg * dir
		m.vy += vgy
		if hit:
			_air = 0.0
			_touch(x, y)
	if phase == Phase.GROUND and _air > 0.35 and m.height > 0.9:
		phase = Phase.AIR
		emit(&"liftoff", {"x": x, "y": y})

	# --- standstill
	if phase == Phase.GROUND:
		_touch_t = _touch_t + dt if riding.is_empty() else 0.0
		var slowly: bool = absf(m.vx - vg * dir) < 0.4 and absf(m.vy) < 0.5
		_still = _still + dt if _air < 0.12 and slowly and riding.is_empty() else 0.0
		if _still > 0.22 or _touch_t > 14.0:
			_finish(&"rest", x)
			return
	if world_x() >= gen.length and not gen.endless:
		_finish(&"gate", x)
		return
	if t > 900.0:
		_finish(&"rest", x)
		return

	if _tick_n % 4 == 0:
		_collect(x, y, dt * 4.0)
	if _tick_n % 8 == 0:
		_watch(x, y, dt * 8.0)


func _finish(kind: StringName, x: float) -> void:
	phase = Phase.DONE
	if kind == &"rest":
		m.vx = 0.0
		m.vy = 0.0
		m.omega = 0.0
	px = m.x
	py = m.y
	pth = m.theta
	emit(kind, {"x": x, "distance": distance(), "upside_down": cos(m.theta) < -0.5,
		"nose_down": sin(m.theta) < -0.85})


## Being carried: pulled towards a velocity instead of being teleported along a path.
func _carry(vx: float, vy: float, stiffness: float) -> void:
	_ex += clampf((vx - m.vx) * stiffness, -45.0, 45.0)
	_ey += clampf((vy - m.vy) * stiffness, -45.0, 45.0) + 6.0


# --- Air ------------------------------------------------------------------------------------------------

func _sample_air(x: float, y: float) -> void:
	var g: float = world.turbulence
	_wx = float(world.wind_x) + g * (sin(clock * 0.7 + x * 0.11) + 0.5 * sin(clock * 1.9 + x * 0.31 + 1.3))
	_wy = 0.6 * g * (sin(clock * 0.9 + x * 0.17) + 0.6 * sin(clock * 2.3 + x * 0.41 + 0.7))
	for z in gen.zones:
		var dx := x - z.x
		if absf(dx) > z.w * 2.6 + 8.0:
			continue
		match z.kind:
			&"thermal":
				var f := exp(-pow(dx / z.w, 2.0)) * (1.0 - smoothstep(z.h * 0.75, z.h, y - z.y))
				_wy += z.s * stats.wind_gain * f
				if f > 0.4: _place(z.kind)
			&"vent":
				var on := clampf(sin(clock * 2.1 + z.phase) * 2.2 + 0.9, 0.0, 1.0)
				var f := exp(-pow(dx / z.w, 4.0)) * (1.0 - smoothstep(z.h * 0.35, z.h, y - z.y)) * on
				_wy += z.s * stats.wind_gain * f
				if f > 0.4: _place(z.kind)
			&"devil":
				var cx := z.x + sin(clock * 0.35 + z.phase) * 7.0
				var f := exp(-pow((x - cx) / z.w, 2.0)) * (1.0 - smoothstep(z.h * 0.7, z.h, y - z.y))
				_wy += z.s * stats.wind_gain * f
				_wx += 7.0 * f * sin((y - z.y) * 0.8 + clock * 6.0) + 3.0 * f
				if f > 0.4: _place(z.kind)
			&"jet":
				var f := exp(-pow((y - z.y) / z.h, 2.0)) * (1.0 - smoothstep(z.w * 0.8, z.w, absf(dx)))
				_wx += z.s * stats.wind_gain * f
				if f > 0.5: _place(z.kind)
			&"sink", &"rain":
				if stats.steady:
					continue
				var f := exp(-pow(dx / z.w, 4.0)) * (1.0 - smoothstep(z.h * 0.75, z.h, y - z.y))
				_wy += z.s * f
				if f > 0.4:
					_place(z.kind)
					if z.kind == &"rain":
						t_soak = 1.6
			&"well":
				var dy := y - z.y
				var d := sqrt(dx * dx + dy * dy)
				if d < z.w and d > 0.1:
					if d < z.h + 0.6:
						# skate over the planet's surface instead of crashing into it
						var nx := dx / d
						var ny := dy / d
						var vn := m.vx * dir * nx + m.vy * ny
						if vn < 0.0:
							m.vx -= 1.6 * vn * nx * dir
							m.vy -= 1.6 * vn * ny
							emit(&"planet", {"x": x, "y": y})
						m.vx = maxf(m.vx, 11.0) # roll off the far side, whatever happens
					else:
						# full pull on the way in, a third on the way out: always a slingshot, never a trap
						var a := z.s * pow(z.h / d, 2.0) * (1.0 - smoothstep(z.w * 0.7, z.w, d))
						if dx * dir > 0.0:
							a *= 0.33
							_ex += 5.0 * (1.0 - smoothstep(z.h, z.w, d))
						_ex -= a * dx / d * dir
						_ey -= a * dy / d
						_place(z.kind)
	for s in gen.specials:
		match s.kind:
			&"ufo":
				var dx: float = x - s.x
				if absf(dx) < 3.4 and y < s.y and not s.get("gone", false):
					_wy += 12.0 * (1.0 - pow(absf(dx) / 3.4, 4.0))
			&"whale":
				if s.has("t0"):
					var age: float = clock - s.t0
					if age > 1.1 and age < 4.6 and absf(x - s.x) < 5.0 and y < 26.0:
						_wy += 17.0 * stats.wind_gain * exp(-pow((x - float(s.x)) / 3.6, 4.0)) * (1.0 - smoothstep(16.0, 26.0, y))


func _place(kind: StringName) -> void:
	if not _seen.has(kind):
		_seen[kind] = true
		emit(&"place", {"what": kind})


func _spawn_wave(x: float, big: bool) -> void:
	var w := Wave.new()
	w.big = big
	w.v = clampf(m.vx * 0.35 + 11.5, 14.0, 20.0) + (3.0 if big else 0.0)
	w.x = x - (3.0 if big else 2.0)
	w.life = (8.5 if big else 5.6) * stats.wind_life
	w.left = w.life
	w.up = (9.5 if big else 7.6) * stats.wind_gain
	w.push = (8.0 if big else 6.0) * stats.wind_gain
	w.reach = 11.0 if big else 8.0
	w.top = 11.0 if big else 6.5
	waves.append(w)
	_waves_caught += 1
	emit(&"wave", {"big": big, "n": _waves_caught})


func _move_waves(dt: float, x: float, y: float) -> void:
	in_wave = false
	if waves.is_empty():
		return
	var h := y - gen.terrain.height(x, clock)
	for w: Wave in waves:
		w.left -= dt
		w.x += w.v * dt
		var fade := clampf(w.left / 0.8, 0.0, 1.0)
		var dx := x - w.x
		var f := exp(-pow(dx / w.reach, 2.0)) * (1.0 - smoothstep(w.top * 0.75, w.top * 1.7, h)) * fade
		# strongest just ahead of the crest: that is the shoulder you surf
		_wy += w.up * f * (1.0 if dx > -2.0 else 0.6)
		_wx += w.push * f
		if f > 0.35:
			in_wave = true
	if in_wave and phase == Phase.AIR:
		surf_time += dt
		_surf_pay += dt
		if _surf_pay > 0.4:
			_surf_pay -= 0.4
			var pay := maxi(1, roundi(stats.coin_value * 0.3))
			coins += pay
			emit(&"surf", {"time": surf_time, "value": pay})
	elif surf_time > 0.0 and not in_wave:
		if surf_time > 1.2:
			emit(&"surf_end", {"time": surf_time, "n": _waves_caught})
		surf_time = 0.0
		_surf_pay = 0.0
	for i in range(waves.size() - 1, -1, -1):
		if waves[i].left <= 0.0:
			waves.remove_at(i)


# --- Ground -----------------------------------------------------------------------------------------------

## Trains that have left: the engine pulls, the hill under every wagon pulls too. They are gentle at first, so a letter close
## behind can still catch them.
func _roll(dt: float) -> void:
	if gen.index != 1:
		return
	for s in gen.specials:
		if s.kind != &"train" or not s.has("t0"):
			continue
		var go: float = s.get("go", 0.0)
		var v: float = s.get("v", 0.0)
		if go > float(s.run) * stats.train_life + 60.0:
			continue
		var hill := 0.0
		for c: Array in TRAIN_CARS:
			hill += gen.terrain.slope(float(s.x) + TRAIN_STOP + go - float(c[0]))
		var a := TRAIN_PULL * (1.0 - pow(v / TRAIN, 2.0)) - FlightModel.G * 0.5 * hill / TRAIN_CARS.size()
		v = clampf(v + a * dt, 0.0 if go < 4.0 else 4.0, 20.0)
		s["a"] = a
		s["v"] = v
		s["go"] = go + v * dt


## Where the rails of this train go down into the street.
func train_end(s: Dictionary) -> float:
	return float(s.x) + TRAIN_STOP + 0.5 + float(s.run) * stats.train_life


## The roof that is over a place in the street right now: {top, slope, v, s, car}, or nothing. It leans with its wagon, and the
## wagon leans with the hill.
func roof(x: float) -> Dictionary:
	if gen.index != 1:
		return {}
	for s in gen.specials:
		if s.kind != &"train":
			continue
		var front := float(s.x) + TRAIN_STOP + float(s.get("go", 0.0))
		if x > front or x < front - 24.0:
			continue
		for i in TRAIN_CARS.size():
			var c: Array = TRAIN_CARS[i]
			var mid := front - float(c[0])
			var d := x - mid
			if d < float(c[2]) or d > float(c[3]):
				continue
			if mid > train_end(s):
				return {}
			var axles: Array = c[1]                          # a straight floor on springs over a street that is not straight
			var n := axles.size()
			var mx := 0.0
			var my := 0.0
			var up := 0.0
			var wide := 0.0
			for q: float in axles:
				mx += q / n
				my += gen.terrain.height(mid + q) / n
			for q: float in axles:
				up += (q - mx) * (gen.terrain.height(mid + q) - my)
				wide += (q - mx) * (q - mx)
			var k := up / wide
			return {"v": s.get("v", 0.0), "slope": k, "s": s, "car": i, "top": my + k * (d - mx) + TRAIN_ROOF * sqrt(1.0 + k * k)}
	return {}


## Height of the roof under the plane, or -999. Only from above: a letter that takes off beside the train passes in front of it.
func _platform(x: float, y: float) -> float:
	var was: Variant = riding.get("s")
	riding = roof(x)
	if riding.is_empty():
		return -999.0
	var over: float = y - float(riding.top)
	if over > 0.0 or over > -0.7 and (was != null and is_same(was, riding.s) or m.vy < 0.0 and over > -0.35):
		return riding.top
	riding = {}
	return -999.0


func _touch(x: float, y: float) -> void:
	if phase == Phase.AIR and t > 0.12:
		if not riding.is_empty():
			if not riding.s.get("rode", false):
				riding.s["rode"] = true
				emit(&"train", {"x": x, "y": y})
		if _saved(x, y):
			return
		phase = Phase.GROUND
		_touch_t = 0.0
		emit(&"touchdown", {"x": x, "y": y, "speed": m.speed(), "hit": m.hit_speed, "pitch": m.theta})


## An eraser nose bounces, cranes catch it once: not down yet.
func _saved(x: float, y: float) -> bool:
	if bounces > 0 and m.speed() > 3.0:
		bounces -= 1
		m.vy = clampf(absf(m.vy) * 0.9 + 4.0, 7.0, 13.0)
		m.vx = maxf(m.vx * 0.97, 6.0)
		m.y += 0.25
		m.theta = m.path_angle() * 0.6
		m.omega = 0.0
		m.sep = 0.0
		emit(&"bounce", {"x": x, "y": y, "left": bounces})
		return true
	if rescues > 0:
		rescues -= 1
		t_cranes = 2.8 * stats.wind_life
		m.vy = 5.0
		m.y += 0.2
		m.theta = 0.2
		m.omega = 0.0
		emit(&"rescue", {"x": x, "y": y, "left": rescues})
		return true
	return false


# --- The sea ----------------------------------------------------------------------------------------------------

## Nobody lands on water. The letter goes in with a splash, and whatever was driving it goes out.
func _splash(x: float, y: float, slope: float) -> void:
	sunk = 0.0
	phase = Phase.GROUND
	m.touching = false
	t_puff = 0.0
	t_push = 0.0
	t_cracker = 0.0
	t_kite = 0.0
	t_cranes = 0.0
	t_comet = 0.0
	t_lantern = 0.0
	t_bolt = 0.0
	burning = false
	in_wave = false
	var into := maxf((m.vx * slope - m.vy) / sqrt(1.0 + slope * slope), 0.0)      # how hard it goes through the surface
	emit(&"touchdown", {"x": x, "y": y, "speed": m.speed(), "hit": into, "pitch": m.theta, "wet": true})
	m.vy = minf(m.vy, -5.0 - 0.10 * absf(m.vx))          # the nose digs in, however flat it came
	m.omega -= 1.6


## Down as deep as its speed carries it, up again because paper floats, and there it stays, on whatever wave is under it.
func _float(dt: float) -> void:
	sunk += dt
	for w: Wave in waves:
		w.left = maxf(w.left - dt, 0.0)
		w.x += w.v * dt
	var g := FlightModel.G * float(world.gravity)
	var x := world_x()
	var top := gen.terrain.height(x, clock)
	var rise := (top - gen.terrain.height(x, clock - 0.02)) / 0.02
	var deep := top + AFLOAT - m.y                         # below 0: still above the place where it will lie
	var under := clampf(deep / 0.4 + 1.0, 0.0, 1.0)        # how much of it is in the water
	var v := Vector2(m.vx, m.vy - rise)
	m.vx -= m.vx * (2.6 + 0.62 * v.length()) * under * dt
	m.vy -= v.y * (2.2 + 0.40 * v.length()) * under * dt
	m.vy += g * (under * (1.0 + clampf(deep, -0.25, 0.8) * 1.35) - 1.0) * dt
	m.x += m.vx * dt
	m.y += m.vy * dt
	var to := wrapf(_on_wave() - m.theta, -PI, PI) * smoothstep(0.15, 0.8, sunk)      # first the way it came, then the way it floats
	m.omega += (to * 34.0 - m.omega * 6.5) * maxf(under, 0.15) * dt
	m.theta = wrapf(m.theta + m.omega * dt, -PI, PI)
	m.height = m.y - top
	var calm := absf(deep) < 0.22 and absf(m.vy - rise) < 0.7 and absf(m.vx) < 0.6
	if sunk > 1.35 and calm or sunk > 3.0:
		_rest_t = clock
		_rest_y = -deep
		_rest_a = wrapf(m.theta - _on_wave(), -PI, PI)
		_finish(&"rest", x)


# --- Picking things up --------------------------------------------------------------------------------------

func _collect(x: float, y: float, dt: float) -> void:
	var items := gen.items
	var n := items.size()
	while _cursor > 0 and items[_cursor - 1].x > x - 18.0:
		_cursor -= 1
	while _cursor < n and items[_cursor].x < x - 18.0:
		_cursor += 1
	var reach := stats.coin_reach
	if t_magnet > 0.0:
		reach = maxf(reach, 13.0)
	if t_cranes > 0.0:
		reach = maxf(reach, 6.0)
	if t_bolt > 0.0:
		reach = maxf(reach, 9.0)
	var pull := 1.0 - exp(-dt * (10.0 + m.speed() * 0.25))
	var i := _cursor
	while i < n:
		var it := items[i]
		i += 1
		if it.x > x + 18.0:
			break
		if it.taken:
			continue
		var dx := it.gx - x
		var dy := it.gy - y
		var d2 := dx * dx + dy * dy
		if it.kind == &"coin":
			if d2 < 1.56:
				_take_coin(it)
			elif d2 < reach * reach:
				it.gx -= dx * pull
				it.gy -= dy * pull
		elif d2 < it.r * it.r:
			it.taken = true
			_take(it, x, y)
		elif it.kind == &"bird" and d2 < stats.bird_reach * stats.bird_reach:
			it.gx -= dx * pull * 0.55
			it.gy -= dy * pull * 0.55


func _take_coin(it: LevelGen.Item) -> void:
	it.taken = true
	streak += 1
	best_streak = maxi(best_streak, streak)
	t_streak = stats.streak_time
	coin_count += 1
	var mult := minf(stats.streak_cap, 1.0 + stats.streak_gain * streak)
	if t_double > 0.0:
		mult *= 2.0
	if stats.golden:
		mult *= 2.0
	if t_tail > 0.0:
		mult *= 2.0
	if it.ink:
		mult *= 5.0
	if stats.clover > 0.0 and _rng.randf() < stats.clover:
		mult *= 2.0
	var value := roundi(stats.coin_value * mult)
	coins += value
	emit(&"coin", {"x": it.gx, "y": it.gy, "value": value, "streak": streak, "ink": it.ink, "mult": mult})


func _take(it: LevelGen.Item, x: float, y: float) -> void:
	match it.kind:
		&"gust": _spawn_wave(x, false)
		&"wave": _spawn_wave(x, true)
		&"puff":
			t_puff = 1.25 * stats.wind_life
			_boosted_now()
		&"pinwheel": _push(9.5, 0.34)
		&"cracker":
			t_cracker = 1.05 * stats.burn_life
			m.sep = 0.0
			_boosted_now()
		&"kite": t_kite = 2.7 * stats.wind_life
		&"headline": t_double = 9.0
		&"magnet": t_magnet = 8.0
		&"cranes": t_cranes = 3.6 * stats.wind_life
		&"lantern": t_lantern = 4.6 * stats.burn_life
		&"bolt":
			t_bolt = 2.5 * stats.burn_life
			_boosted_now()
		&"gear":
			kicks += 1
			_push(5.0, 0.25)
		&"comet":
			t_comet = 3.4 * stats.burn_life
			_boosted_now()
		&"punch":
			var to := minf(x + 220.0, gen.length - 40.0)
			gen.ensure(to + 700.0)
			m.x = x0 + dir * (to - x0)
			m.y = maxf(gen.terrain.height(to, clock) + 9.0, y)
			m.vy = maxf(m.vy, 2.0)
			px = m.x
			py = m.y
			emit(&"punch", {"x": x, "y": y, "to_x": to, "to_y": m.y})
		&"parcel":
			var pay := stats.coin_value * 25
			coins += pay
			emit(&"parcel", {"x": it.x, "y": it.y, "value": pay})
			return
		&"bird":
			flock += 1
			emit(&"bird", {"x": it.gx, "y": it.gy, "n": flock})
			return
		&"crane":
			emit(&"golden_crane", {"x": it.x, "y": it.y, "n": it.v})
			return
		&"letter":
			emit(&"letter", {"x": it.x, "y": it.y, "n": it.v})
			return
		&"charm":
			emit(&"charm", {"x": it.x, "y": it.y, "id": Charms.LIST[it.v].id})
			return
		&"star":
			if it.v == _star:
				_star += 1
				emit(&"star", {"x": it.x, "y": it.y, "n": it.v})
				if _star == 7:
					emit(&"stars", {"x": it.x, "y": it.y})
			return
	emit(&"power", {"x": it.x, "y": it.y, "what": it.kind})


func _push(dv: float, time: float) -> void:
	t_push = time
	_push_a = dv / time
	m.pinch = maxf(m.pinch, 0.5)
	m.sep = 0.0
	_boosted_now()


# --- Noticing things ------------------------------------------------------------------------------------------

func _watch(x: float, y: float, dt: float) -> void:
	if phase == Phase.AIR:
		var p := m.path_angle()
		_turn += wrapf(p - _last_path, -PI, PI)
		_last_path = p
		if absf(_turn) >= TAU * 0.97:
			_turn -= signf(_turn) * TAU
			loops += 1
			emit(&"loop", {"x": x, "y": y, "n": loops})
		elif absf(p) < 0.35 and absf(_turn) < 1.0:
			_turn = p

		if m.is_stalled() and t > 0.4:
			if not _was_stalled:
				_was_stalled = true
				stalls += 1
				_stall_t = 0.0
				emit(&"stall", {"x": x, "y": y})
			_stall_t += dt
		elif _was_stalled and m.sep < 0.15 and m.airspeed > 9.0:
			_was_stalled = false
			emit(&"recover", {"x": x, "y": y, "time": _stall_t})

		if m.height < 1.25 and m.speed() > 7.0:
			skim_time += dt
			if stats.skim_pay:
				_skim_pay += dt
				if _skim_pay > 0.12:
					_skim_pay = 0.0
					var pay := maxi(1, roundi(stats.coin_value * 0.2))
					coins += pay
					emit(&"skim_pay", {"x": x, "y": y, "value": pay})
			if skim_time > 3.0 and not _seen.has(&"skim"):
				_seen[&"skim"] = true
				emit(&"skim", {})
		else:
			skim_time = 0.0

	if m.height > 34.0 and gen.index == 0 and not _seen.has(&"sun"):
		_seen[&"sun"] = true
		emit(&"sun", {})
	if y > EDGE and phase == Phase.AIR:
		_loft(x, y, dt)

	if stats.whale_call and not _whale_used and phase == Phase.AIR and t > 1.5 and m.height < 3.2 and m.vy < -0.5:
		_whale_used = true
		gen.specials.append({"kind": &"whale", "x": x + m.vx * dir * 1.25, "y": 0.0, "t0": clock, "guest": true})
		emit(&"whale_rise", {"x": x + m.vx * dir * 1.25})

	for s in gen.specials:
		var dx: float = x - s.x
		if absf(dx) > 330.0:
			continue
		var dy: float = y - s.y
		var near := dx * dx + dy * dy
		match s.kind:
			&"scarecrow":
				if near < 5.0 and not s.done:
					s.done = true
					emit(&"special", {"what": &"scarecrow", "x": s.x, "y": s.y})
			&"ufo":
				if absf(dx) < 3.2 and y < s.y and not s.done:
					s.done = true
					emit(&"special", {"what": &"ufo", "x": s.x, "y": s.y})
			&"cat":
				if near < 26.0 and not s.done:
					s.done = true
					emit(&"special", {"what": &"cat", "x": s.x, "y": s.y})
			&"window":
				if absf(dx) < 1.2 and absf(dy) < 2.1 and not s.done:
					s.done = true
					emit(&"special", {"what": &"window", "x": s.x, "y": s.y})
			&"ape":
				if near < 60.0 and not s.done:
					s.done = true
					_push(9.0, 0.3)
					m.vy = maxf(m.vy, 5.0)
					emit(&"special", {"what": &"ape", "x": s.x, "y": s.y})
			&"rose":
				if near < 34.0 and not s.done:
					s.done = true
					emit(&"special", {"what": &"rose", "x": s.x, "y": s.y})
			&"whale":
				if not s.has("t0") and dx > -34.0 and dx < 0.0:
					s["t0"] = clock
					emit(&"whale_rise", {"x": s.x})
				elif s.has("t0") and not s.get("done_ride", false):
					var age: float = clock - s.t0
					if age > 1.1 and age < 4.6 and absf(dx) < 3.6 and y < 24.0:
						s["done_ride"] = true
						emit(&"special", {"what": &"whale", "x": s.x, "y": y})
			&"train":
				if not s.has("t0") and dx > (-32.0 if stats.train_life <= 1.0 else -16.0) and dx < 20.0:     # with a ticket it waits
					s["t0"] = clock
					emit(&"train_go", {"x": s.x})
			&"torii":
				if absf(dx) < 1.4 and not s.done:
					s.done = true
					if m.height > 0.4 and m.height < 7.4:
						_torii += 1
						emit(&"torii", {"x": s.x, "y": y, "n": _torii})
						if _torii == 7:
							emit(&"special", {"what": &"torii", "x": x, "y": y})
			&"snapper":
				if not s.done and dx > -46.0 and dx < -20.0:
					_place(&"snapper")
				_snap(s, x, dy)
			&"clock":
				if near < 110.0 and not s.done:
					var sec := fmod(Time.get_unix_time_from_system(), 15.0)
					if sec < 2.4:
						s.done = true
						emit(&"special", {"what": &"clock", "x": s.x, "y": s.y})


# --- Behind the sky ---------------------------------------------------------------------------------------------

## What hangs on the k-th hook of a district, and where its middle is.
static func loft_thing(w: int, k: int) -> Dictionary:
	return {"k": k, "what": LOFT[posmod(k + w, 4)], "x": (k + 0.5) * LOFT_STEP, "y": 175.2 - 2.4 * absf(sin(k * 2.7 + w))}


func _loft(x: float, y: float, dt: float) -> void:
	if not _seen.has(&"edge"):
		_seen[&"edge"] = true
		emit(&"edge", {"x": x, "y": y})
	loft_time += dt
	var it := loft_thing(gen.index, roundi(x / LOFT_STEP - 0.5))
	var key := "loft%d" % int(it.k)
	if not _seen.has(key) and Vector2(x - float(it.x), (y - float(it.y)) * 0.85).length() < 4.6:      # right under the beam one bumps into everything
		_seen[key] = true
		loft_time += 1.2                                    # that was loud
		it.value = 0
		match it.what:
			&"stars":
				it.value = stats.coin_value * 20 * (2 if t_double > 0.0 else 1) * (2 if stats.golden else 1)
				coins += int(it.value)
			&"fan":                                         # it was built for clouds, and its battery does not last
				_push(12.0 * pow(0.62, _fans), 0.5)
				_fans += 1
			&"can":
				t_rain = 5.5
			&"lamp":
				broke = true
		emit(&"loft", it)
	if hand < 0.0 and loft_time > 3.6 and y > EDGE + 3.0 and t_comet <= 0.0 and t_bolt <= 0.0 and t_kite <= 0.0:
		hand = 0.0
		emit(&"hand", {"x": x, "y": y})


## Under the beam the draught turns every climb into level flight. Turning costs nothing and gives nothing.
func _lid(dt: float) -> void:
	var s := m.speed()
	var top := s * sin(clampf((LID - m.y) * 0.12, -0.12, PI * 0.5))
	if m.vy <= top or s < 0.5:
		return
	var was := m.path_angle()
	m.vy = lerpf(m.vy, top, 1.0 - exp(-dt * 18.0))
	m.vx = (1.0 if m.vx >= 0.0 else -1.0) * sqrt(maxf(s * s - m.vy * m.vy, 0.0))
	m.theta += wrapf(m.path_angle() - was, -PI, PI)


func _rain(dt: float) -> void:
	t_rain -= dt
	_rain_pay += dt
	if _rain_pay > 0.25:
		_rain_pay -= 0.25
		var pay := maxi(1, roundi(stats.coin_value * 0.3))
		coins += pay
		emit(&"rain_pay", {"value": pay})


## Caught, swung back, thrown: when he lets go the letter is faster than any hand down there could make it.
func _in_hand(dt: float) -> void:
	var u := hand - REACH
	if u <= dt:
		_hand_p = Vector2(m.x, m.y)
		_hand_v = Vector2(m.vx, m.vy).limit_length(22.0)
		_hand_a = wrapf(m.theta, -PI, PI)
		m.sep = 0.0
		m.elevator = 0.0
		emit(&"grip", {"x": world_x(), "y": m.y})
	var speed := hand_speed()
	# time, place, speed there, pitch
	var way := [[0.0, Vector2.ZERO, _hand_v, _hand_a], [0.26, Vector2(1.6, 0.5), Vector2.ZERO, 0.12],
		[0.66, Vector2(-4.6, 1.5), Vector2.ZERO, 0.50], [GRIP, Vector2(2.6, 0.2), Vector2(speed, -0.03 * speed), -0.03]]
	var i := 0
	while i < 2 and u > float(way[i + 1][0]):
		i += 1
	var a: Array = way[i]
	var b: Array = way[i + 1]
	var w: float = b[0] - a[0]
	var s := clampf((u - float(a[0])) / w, 0.0, 1.0)
	var p: Vector2 = _hand_p + (a[1] as Vector2) * ((1.0 + 2.0 * s) * (1.0 - s) * (1.0 - s)) + (a[2] as Vector2) * w * (s * (1.0 - s) * (1.0 - s)) \
		+ (b[1] as Vector2) * (s * s * (3.0 - 2.0 * s)) + (b[2] as Vector2) * w * (s * s * (s - 1.0))
	m.vx = (p.x - m.x) / dt
	m.vy = (p.y - m.y) / dt
	m.x = p.x
	m.y = p.y
	m.theta = lerpf(a[3], b[3], smoothstep(0.0, 1.0, s))
	m.omega = 0.0
	m.height = m.y - gen.terrain.height(world_x(), clock)
	if u + dt >= GRIP:
		hand = REACH + GRIP
		m.launch(p.x, p.y, speed, -0.03)
		m.pinch = 0.6
		m.height = p.y - gen.terrain.height(world_x(), clock)
		_turn = 0.0
		_last_path = m.path_angle()
		emit(&"flick", {"x": world_x(), "y": m.y, "speed": speed})


func in_hand() -> bool:
	return hand >= REACH and hand < REACH + GRIP


## How hard he throws.
func hand_speed() -> float:
	return maxf(stats.throw_max * 1.12, 32.0)


# --- The Snapper --------------------------------------------------------------------------------------------------

## A mouth on strings: how far it is open, 0 to 1. phase: every one keeps its own time.
const BITE := 2.6                  ## seconds from one bite to the next

static func mouth(at: float, phase: float, share: float) -> float:
	var u := fposmod(at / BITE + phase, 1.0)
	return smoothstep(0.0, 0.13, u) * (1.0 - smoothstep(share, share + 0.06, u))


## What the next one would double: everything since the last, and never nothing.
func stake() -> int:
	return maxi(coins - _staked, stats.coin_value * 5)


## Straight through while it is open: what was collected since the last one counts twice. Shut: it keeps half of that.
func _snap(s: Dictionary, x: float, dy: float) -> void:
	var was: float = s.get("was", x)
	s["was"] = x
	if s.done or dir < 0.0 or was >= float(s.x) or x < float(s.x) or absf(dy) > 3.3 or phase != Phase.AIR:
		return
	s.done = true
	s["bit"] = clock
	var lot := maxi(coins - _staked, 0)
	if mouth(clock, s.phase, stats.mouth) > 0.4:
		snaps += 1
		var gain := stake()
		s["ok"] = true
		s["value"] = gain
		coins += gain
		emit(&"snap", {"x": s.x, "y": s.y, "ok": true, "value": gain, "n": snaps})
	else:
		var loss := lot / 2
		s["ok"] = false
		coins -= loss
		m.vx = maxf(m.vx * 0.6, 8.0)
		m.vy *= 0.5
		emit(&"snap", {"x": s.x, "y": s.y, "ok": false, "value": loss, "n": snaps})
	_staked = coins


## Golden ink is decided by the coin's place on the page, so buying more ink adds coins, never moves them.
func _mark_ink() -> void:
	if stats.ink_chance <= 0.0:
		return
	var limit := int(stats.ink_chance * 1000.0)
	for it in gen.items:
		if it.kind == &"coin":
			it.ink = hash(int(it.x * 13.0) * 31 + int(it.y * 7.0)) % 1000 < limit


# --- Launch helpers shared by game, coins and bots ---------------------------------------------------------------

## Fly a hands-off throw over this world's own ground without touching the level. Returns points every `gap` metres.
static func preview(level: LevelGen, plane: PlaneStats, x: float, y: float, spd: float, angle: float,
		seconds: float, gap: float) -> PackedVector2Array:
	var f := FlightModel.new()
	plane.apply(f)
	f.launch(x, y, spd, angle)
	var out := PackedVector2Array()
	var last := x
	for i in int(seconds / (STEP * 2.0)):
		f.step(STEP * 2.0, 0, 0, 0, 0, 0, level.terrain.height(f.x), 0.0, level.world.density,
			float(level.world.gravity) * plane.gravity)
		if f.y < level.terrain.height(f.x) + 0.6:
			break
		if f.x - last >= gap:
			last = f.x
			out.append(Vector2(f.x, f.y))
	return out


## Best release angle for this plane right now, in degrees (coarse search, cheap enough to run once per throw).
static func sweet_angle(level: LevelGen, plane: PlaneStats, x: float, y: float) -> float:
	var best := 10.0
	var best_x := -1.0
	for deg: float in [4.0, 7.0, 10.0, 13.0, 16.0, 19.0, 22.0]:
		var f := FlightModel.new()
		plane.apply(f)
		f.launch(x, y, plane.throw_max, deg_to_rad(deg))
		var time := 0.0
		while time < 40.0:
			f.step(1.0 / 90.0, 0, 0, 0, 0, 0, level.terrain.height(f.x), 0.0, level.world.density,
				float(level.world.gravity) * plane.gravity)
			time += 1.0 / 90.0
			if f.y < level.terrain.height(f.x) + 0.3:
				break
		if f.x > best_x + 0.8:
			best_x = f.x
			best = deg
	return best
