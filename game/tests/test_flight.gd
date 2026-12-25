extends SceneTree
## Physics tests. Run: godot --headless --path game -s tests/test_flight.gd
## They assert properties real gliders have, not numbers copied from the implementation.

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok:
		passed += 1
		print("  ok    ", what, "  ", detail)
	else:
		failed += 1
		print("  FAIL  ", what, "  ", detail)


func glide(m: FlightModel, seconds: float, stick := 0.0, ground := -1.0e6) -> void:
	for i in int(seconds / FlightModel.STEP):
		m.step(FlightModel.STEP, stick, 0, 0, 0, 0, ground)


## Fly over flat ground until the plane rests. Returns distance, apex, time, stall flag.
func throw_plane(m: FlightModel, spd: float, deg: float, y0 := 2.2) -> Dictionary:
	m.launch(0, y0, spd, deg_to_rad(deg))
	var t := 0.0
	var apex := y0
	var still := 0.0
	var stalled := false
	while t < 90.0:
		m.step(FlightModel.STEP, 0, 0, 0, 0, 0, 0)
		var on := m.collide(0, 0)
		apex = maxf(apex, m.y)
		stalled = stalled or m.is_stalled()
		still = still + FlightModel.STEP if on and m.speed() < 0.35 else 0.0
		t += FlightModel.STEP
		if still > 0.25:
			break
	return {"d": m.x, "apex": apex, "t": t, "stalled": stalled}


func _init() -> void:
	print("\n[1] steady glide")
	var m := FlightModel.new()
	m.launch(0, 500, 11.5, deg_to_rad(-8))
	glide(m, 90)
	var x0 := m.x
	var y0 := m.y
	glide(m, 20)
	var ld := (m.x - x0) / (y0 - m.y)
	var best := 1.0 / (2.0 * sqrt(m.k_ind * m.cd0))
	check(ld > 4.6 and ld <= best + 0.05, "glide ratio is close to, and never above, theory", "%.2f of %.2f" % [ld, best])
	check(m.airspeed > 11.5 and m.airspeed < 16.0, "settles at a natural trim speed", "%.1f m/s" % m.airspeed)
	check(m.sep < 0.02, "steady glide is not stalled")

	print("\n[2] energy")
	m = FlightModel.new()
	m.launch(0, 300, 26, deg_to_rad(35))
	var e := m.energy()
	var worst := 0.0
	for i in int(25.0 / FlightModel.STEP):
		var stick := sin(i * 0.004) # keep the controls moving
		m.step(FlightModel.STEP, stick, 0, 0, 0, 0, -1e6)
		var e2 := m.energy() - 0.5 * m.inertia * m.omega * m.omega
		var e1 := e
		worst = maxf(worst, e2 - e1)
		e = e2
	check(worst < 0.02, "no free energy in still air, whatever the stick does", "worst step gain %.4f" % worst)

	print("\n[3] phugoid: the slow swoop every glider has")
	m = FlightModel.new()
	m.launch(0, 900, 14, deg_to_rad(-9))
	glide(m, 60)
	m.vx *= 1.3; m.vy *= 1.3 # disturb it
	var crossings: Array[float] = []
	var prev := m.path_angle()
	var acc := 0.0
	var mean := -atan(1.0 / ld)
	for i in int(60.0 / FlightModel.STEP):
		glide(m, FlightModel.STEP * 1.01)
		acc += FlightModel.STEP
		var g := m.path_angle()
		if prev < mean and g >= mean:
			crossings.append(acc)
		prev = g
	# Lanchester: omega = (g / V) * sqrt(n), with n = d ln(lift) / d ln(V). n is 2 for a rigid plane;
	# paper flex lowers it to 2 / (1 + flex_open * v^2), which slows the swoop.
	var vv := pow(m.airspeed / FlightModel.V_REF, 2.0)
	var theory := TAU * m.airspeed / (FlightModel.G * sqrt(2.0 / (1.0 + m.flex_open * vv)))
	if crossings.size() >= 2:
		var period := (crossings[-1] - crossings[0]) / (crossings.size() - 1)
		check(absf(period - theory) / theory < 0.35, "period matches Lanchester's theory", "%.1f s, theory %.1f s" % [period, theory])
	else:
		check(false, "found at least one full swoop", str(crossings))

	print("\n[4] stall: nobody presses a button for it, it comes when the nose is too high for the speed")
	m = FlightModel.new()
	m.launch(0, 200, 13, 0)
	glide(m, 1.0)
	var h0 := m.y
	var stall_t := -1.0
	var stall_v := 0.0
	var slow := 99.0
	var nose_peak := -9.0
	for i in int(3.0 / FlightModel.STEP):
		m.step(FlightModel.STEP, 1, 0, 0, 0, 0, -1e6)
		slow = minf(slow, m.airspeed)
		nose_peak = maxf(nose_peak, m.theta)
		if m.is_stalled():
			stall_t = i * FlightModel.STEP
			stall_v = m.airspeed
			break
	check(stall_t > 0.8 and stall_t < 2.5, "holding W runs it out of speed", "after %.2f s" % stall_t)
	var v_stall := sqrt(FlightModel.G / (m.kl * m.cla * sin(m.alpha_stall) * cos(m.alpha_stall)))
	check(stall_v < v_stall, "it lets go because it is slow", "%.1f m/s, the wing carries down to %.1f" % [stall_v, v_stall])
	check(nose_peak > deg_to_rad(28), "with its nose high up", "%.0f deg" % rad_to_deg(nose_peak))
	check(m.y > h0, "and higher than before", "%.1f m" % (m.y - h0))
	var held := m.y
	var rec := -1.0
	for i in int(5.0 / FlightModel.STEP):
		m.step(FlightModel.STEP, -0.6 if i < 120 else 0.0, 0, 0, 0, 0, -1e6)
		if rec < 0 and m.sep < 0.1 and m.airspeed > 9.5:
			rec = i * FlightModel.STEP
			break
	check(rec > 0 and rec < 3.0, "lowering the nose recovers it", "in %.2f s, lost %.1f m" % [rec, held - m.y])
	m = FlightModel.new()
	m.launch(0, 200, 13, 0)
	glide(m, 1.0)
	glide(m, 9.0)
	check(not m.is_stalled() and m.airspeed > 9.0, "left alone it never stalls", "%.1f m/s" % m.airspeed)

	print("\n[4b] W and S: at once, smoothly, and the path follows the nose")
	for v: float in [11.5, 17.0, 26.0]:
		for dir: float in [1.0, -1.0]:
			m = FlightModel.new()
			m.launch(0, 200, v, deg_to_rad(8.0))                  # the very first step after the hand
			var free := FlightModel.new()
			free.launch(0, 200, v, deg_to_rad(8.0))
			var tilt := []
			var jerk := 0.0
			var om := 0.0
			for i in int(0.6 / FlightModel.STEP):
				m.step(FlightModel.STEP, dir, 0, 0, 0, 0, -1e6)
				free.step(FlightModel.STEP, 0, 0, 0, 0, 0, -1e6)
				jerk = maxf(jerk, absf(m.omega - om) / FlightModel.STEP)
				om = m.omega
				if i == int(0.15 / FlightModel.STEP) or i == int(0.35 / FlightModel.STEP):
					tilt.append(rad_to_deg(wrapf(m.theta - free.theta, -PI, PI)) * dir)
			var path := rad_to_deg(wrapf(m.path_angle() - free.path_angle(), -PI, PI)) * dir
			var what := "%s at %.1f m/s" % ["W" if dir > 0.0 else "S", v]
			check(tilt[0] > 3.0 and tilt[1] > 11.0, what + " tilts the nose straight away", "%.0f deg after 0.15 s, %.0f after 0.35 s" % tilt)
			check(path > 14.0 and jerk < 160.0, what + " turns the flight, without a jolt", "%.0f deg after 0.6 s" % path)

	print("\n[5] gentle hands do not stall")
	m = FlightModel.new()
	m.launch(0, 200, 13, 0)
	var ever := false
	for i in int(8.0 / FlightModel.STEP):
		m.step(FlightModel.STEP, 0.22, 0, 0, 0, 0, -1e6)
		ever = ever or m.is_stalled()
	check(not ever, "a light pull stays attached")

	print("\n[6] dive and pull out")
	m = FlightModel.new()
	m.launch(0, 200, 13, 0)
	glide(m, 2.0, -1.0)
	var vd := m.airspeed
	check(vd > 17, "diving buys speed", "%.1f m/s" % vd)
	var steep := rad_to_deg(m.path_angle())
	glide(m, 2.4, 0.8)
	check(m.path_angle() > 0.1, "speed buys the climb back", "%.0f deg to %.0f deg" % [steep, rad_to_deg(m.path_angle())])

	print("\n[7] loop needs speed")
	# A loop at constant g costs 4*pi/(L/D) of the kinetic energy, so it takes speed and a clean plane.
	for v: float in [12.0, 32.0]:
		m = FlightModel.new()
		m.cd0 = 0.022
		m.k_ind = 0.085
		m.launch(0, 200, v, 0)
		var turned := 0.0
		var last := m.path_angle()
		for i in int(5.0 / FlightModel.STEP):
			m.step(FlightModel.STEP, 1, 0, 0, 0, 0, -1e6)
			turned += wrapf(m.path_angle() - last, -PI, PI)
			last = m.path_angle()
		if v < 20:
			check(turned < TAU * 0.9, "no loop at 12 m/s", "%.0f deg" % rad_to_deg(turned))
		else:
			check(turned > TAU * 0.98, "an upgraded plane loops at 32 m/s", "%.0f deg" % rad_to_deg(turned))

	print("\n[8] air brake and tuck")
	m = FlightModel.new(); m.launch(0, 300, 14, 0)
	var b := FlightModel.new(); b.launch(0, 300, 14, 0)
	var f := FlightModel.new(); f.launch(0, 300, 14, 0)
	for i in int(1.2 / FlightModel.STEP):
		m.step(FlightModel.STEP, 0, 0, 0, 0, 0, -1e6)
		b.step(FlightModel.STEP, 0, 1, 0, 0, 0, -1e6)
		f.step(FlightModel.STEP, 0, 0, 1, 0, 0, -1e6)
	check(b.airspeed < m.airspeed - 1.5, "flare slows down", "%.1f vs %.1f" % [b.airspeed, m.airspeed])
	check(f.airspeed > m.airspeed + 0.8, "tuck speeds up", "%.1f vs %.1f" % [f.airspeed, m.airspeed])

	print("\n[9] ground effect")
	var hi := FlightModel.new(); hi.launch(0, 300, 13, 0)
	var lo := FlightModel.new(); lo.launch(0, 0.9, 13, 0)
	for i in int(1.0 / FlightModel.STEP):
		hi.step(FlightModel.STEP, 0, 0, 0, 0, 0, 0)
		lo.step(FlightModel.STEP, 0, 0, 0, 0, 0, lo.y - 0.9)
	check(lo.speed() > hi.speed() or lo.y - 0.9 > hi.y - 300, "skimming the ground costs less energy")

	print("\n[10] throws over flat ground")
	var table := ""
	var best_deg := 0.0
	var best_d := 0.0
	for spd: float in [10.0, 13.0, 17.0, 24.0, 34.0, 45.0]:
		var row := "   %2.0f m/s: " % spd
		var bd := 0.0
		var ba := 0.0
		for deg: float in [-10.0, 0.0, 5.0, 10.0, 15.0, 20.0, 30.0, 45.0, 60.0]:
			var r := throw_plane(FlightModel.new(), spd, deg)
			row += "%4.0f%s" % [r.d, "*" if r.stalled else " "]
			if r.d > bd:
				bd = r.d
				ba = deg
		row += "   best %.0f m at %.0f deg" % [bd, ba]
		table += row + "\n"
		if spd == 17.0:
			best_deg = ba
			best_d = bd
	print("   angle:    -10    0    5   10   15   20   30   45   60    (* = stalled on the way)")
	print(table)
	check(best_deg >= 5 and best_deg <= 30, "the best first throw is slightly nose up", "%.0f deg" % best_deg)
	check(best_d > 45 and best_d < 110, "first throw distance is in the intended range", "%.0f m" % best_d)

	print("\n[11] ground contact")
	var bad := 0
	var longest := 0.0
	for deg in range(-80, 85, 5):
		for spd: float in [6.0, 14.0, 30.0, 50.0]:
			var p := FlightModel.new()
			var r := throw_plane(p, spd, deg)
			longest = maxf(longest, r.t)
			if is_nan(p.x) or p.y < -0.5 or r.t >= 89.0:
				bad += 1
				print("     bad: ", spd, " m/s ", deg, " deg -> ", r, " y=", p.y, " th=", rad_to_deg(p.theta))
	check(bad == 0, "132 throws all come to rest, none sinks or explodes", "longest %.1f s" % longest)

	print("\n[12] determinism")
	var a1 := throw_plane(FlightModel.new(), 21.3, 17.7)
	var a2 := throw_plane(FlightModel.new(), 21.3, 17.7)
	check(a1.d == a2.d and a1.t == a2.t, "same throw, same flight")

	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)
