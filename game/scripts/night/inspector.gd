class_name Inspector
extends NightFoe
## The big one: a barcode scanner on four folding rulers. It arrives as a flat parcel, breaks its seal and unfolds with a great clatter.
## Then it inspects: a red line sweeps round, and if it finds you in the open there is a beep, and price tags. Its eye is what it sees
## with and what it can be hurt in; after a sweep it is hot and stays open.

const LEGS := 4
const RULES := 5

var LIMB := 1.92                                  ## one rule, pivot to pivot
var GAP := 0.09                                   ## neighbours lie beside each other
var hips: Array[Vector3] = [Vector3(1.25, 0.15, 0.95), Vector3(-1.25, 0.15, 0.95), Vector3(1.25, 0.15, -0.95), Vector3(-1.25, 0.15, -0.95)]
var stand := 5.0                                  ## how high it carries its body
var body := Transform3D.IDENTITY
var _body_v := Vector3.ZERO
var face := 0.0
var _face_v := 0.0
var feet: Array[Vector3] = []
var _step_from: Array[Vector3] = []
var _step_to: Array[Vector3] = []
var _step: Array[float] = []                      ## -1: it stands
var unfold := 0.0                                 ## 0 a parcel, 1 on its legs
var head_yaw := 0.0
var head_pitch := 0.2
var lids := 1.0                                   ## 1 shut
var heat := 0.0                                   ## the eye glows
var beam := 0.0                                   ## how bright the red line is
var beam_yaw := 0.0
var _beam_from := 0.0
var _beam_to := 0.0
var _found := false
var _tags := 0
var _next := 0.0
var _cool := 2.2
var _wobble := Vector2.ZERO
var _wobble_v := Vector2.ZERO
var _kick := 0.0
var _reel := 0.0
var _beacon := 0.0
var _paper := 0.0                                 ## how much of the receipt hangs out
var _orbit := 1.0
var _called := false
var _stomp := -1
var _drop := 0.0
var small := false                                ## the one in the last fight is no boss any more
var _fold := 0.0
var home := Vector3.ZERO


func setup(owner_: Night, at: Vector3, more := {}) -> void:
	super.setup(owner_, at, more)
	kind = "inspector"
	small = more.get("small", false)
	most = 720.0 if small else 1500.0
	hp = most
	reach = 8.5
	worth = 6.0
	LIMB = night.number("inspector", "limb", 1.92)
	GAP = night.number("inspector", "gap", 0.09)
	for i in LEGS:
		hips[i] = night.joint("inspector", "hip%d" % i, hips[i])
	home = night.ways.floor_at(at)
	face = float(more.get("yaw", 0.0)) + PI
	body = Transform3D(Basis(Vector3.UP, face), home + Vector3(0, 26.0, 0))
	for i in LEGS:
		feet.append(home)
		_step_from.append(home)
		_step_to.append(home)
		_step.append(-1.0)
	go("drop")
	say("n_in_unfold" if false else "n_sn_leap", 0.6, 0.6)


func _rest_foot(i: int) -> Vector3:
	var h := hips[i]
	var out := Vector3(signf(h.x) * 4.1, 0, signf(h.z) * 3.5)
	var p := Vector3(body.origin.x, home.y, body.origin.z) + Basis(Vector3.UP, face) * out
	return night.ways.floor_at(p + Vector3(0, 2.0, 0), 1.0, 7.0)


func think(dt: float) -> void:
	var d := flat_to_you()
	var far := d.length()
	_cool -= dt
	_beacon += dt * 5.0
	_kick = move_toward(_kick, 0.0, dt * 6.0)
	heat = move_toward(heat, 0.0, dt * 0.35)
	_wobble_v += (-_wobble * 60.0 - _wobble_v * 5.0) * minf(dt, 0.03)
	_wobble += _wobble_v * minf(dt, 0.03)
	var hurt_share := 1.0 - hp / most
	match state:
		"drop":                                              # a parcel falls out of the sky
			velocity.y -= 26.0 * dt
			body.origin += velocity * dt
			if body.origin.y < home.y + 0.62:
				body.origin.y = home.y + 0.62
				velocity = Vector3.ZERO
				say("n_sign", 0.6, 1.5)
				night.near_shake(home, 1.0, 40.0)
				night.fx.dust(home + Vector3(0, 0.3, 0), Vector3.UP * 0.5, 26, 2.0, Color("d6bb94"), 7.0)
				night.scenery_shock(home, 22.0, 2.5)
				go("parcel")
		"parcel":
			_wobble_v += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * dt * 30.0 * smoothstep(0.5, 1.2, t)
			if t > 1.25:
				say("n_in_unfold", 1.0)
				night.fx.scraps(body.origin + Vector3(0, 0.8, 0), Vector3.UP, 16, [Color("b8232a"), Color("e8392e")], 0.16, 8.0)
				night.loose.throw(night.cast, "in_seal", Transform3D(Basis.IDENTITY, body.origin + Vector3(0, 0.9, 0)), Vector3(2, 9, 3), Vector3(4, 2, 6), {"life": 8.0, "sound": "n_hit_wood"})
				for i in LEGS:
					_step_from[i] = home + Basis(Vector3.UP, face) * Vector3(signf(hips[i].x) * 1.0, 0.2, signf(hips[i].z) * 0.5)
					feet[i] = _step_from[i]
				go("unfold")
		"unfold":                                            # clack, clack, clack: leg after leg
			for i in LEGS:
				var u := clampf((t - 0.22 * i) / 0.55, 0.0, 1.0)
				var goal := _rest_foot(i)
				feet[i] = _step_from[i].lerp(goal, _back(u)) + Vector3(0, 2.4 * sin(u * PI), 0)
				if u >= 1.0 and _step[i] < -1.5 + 0.6:
					_step[i] = -0.5
					say("n_in_step", 0.9)
					night.near_shake(goal, 0.4, 22.0)
					night.fx.dust(goal, Vector3.UP * 0.3, 5, 0.8)
			unfold = smoothstep(0.55, 1.75, t)
			body.origin.y = home.y + lerpf(0.62, stand, _back(unfold) if unfold < 1.0 else 1.0)
			lids = 1.0
			if t > 2.05:
				for i in LEGS:
					_step[i] = -1.0
				unfold = 1.0
				lids = 0.35
				heat = 0.6
				say("n_in_beep", 0.9)
				_cool = 0.8
				go("walk")
		"walk":
			_walk(dt, d, far)
			lids = lerpf(lids, 0.38 - 0.2 * heat, 1.0 - exp(-dt * 5.0))
			if not _called and hurt_share > 0.5:
				_called = true
				night.call_help(self)
			if _cool <= 0.0 and night.postman.alive:
				if far < 6.4:
					_stomp = _near_foot()
					_step_from[_stomp] = feet[_stomp]
					go("stomp")
				elif far < 40.0:
					var to := atan2(d.x, d.z)
					var side := 1.0 if randf() < 0.5 else -1.0
					_beam_from = to + 0.95 * side
					_beam_to = to - 0.95 * side
					beam_yaw = _beam_from
					_found = false
					go("aim")
					say("n_in_scan", 0.8)
		"aim":                                               # it lowers its head, the eye opens
			_sway_on(dt)
			lids = lerpf(lids, 0.0, 1.0 - exp(-dt * 9.0))
			beam = lerpf(beam, 0.30, 1.0 - exp(-dt * 6.0))
			heat = lerpf(heat, 0.8, 1.0 - exp(-dt * 6.0))
			_look(beam_yaw, 0.30, dt, 9.0)
			if t > 0.55:
				go("scan")
		"scan":
			_sway_on(dt)
			var secs := lerpf(1.55, 1.15, hurt_share)
			beam = lerpf(beam, 1.0, 1.0 - exp(-dt * 14.0))
			beam_yaw = lerpf(_beam_from, _beam_to, smoothstep(-0.05, 1.05, t / secs))
			_look(beam_yaw, clampf(atan2(eye_at().y - you().y - 1.0, maxf(far, 3.0)), 0.1, 1.1), dt, 30.0)
			var off := absf(wrapf(atan2(d.x, d.z) - beam_yaw, -PI, PI)) * far
			if not _found and off < 0.75 and night.postman.alive and night.ways.open_line(eye_at(), your_face() - Vector3(0, 0.5, 0)):
				_found = true
				night.sound.flat("n_in_beep", 1.0)
				night.priced()
				_tags = 4 if small else 5
				_next = 0.34
				go("shoot")
			elif t > secs:
				heat = 1.0
				go("hot")
		"shoot":
			_sway_on(dt)
			beam = move_toward(beam, 0.25, dt * 2.0)
			_look(atan2(d.x, d.z), 0.35, dt, 9.0)
			_next -= dt
			if _next < 0.0:
				_tag()
				_tags -= 1
				_next = lerpf(0.21, 0.16, hurt_share)
				if _tags <= 0:
					heat = 1.0
					go("hot")
		"hot":                                               # it steams, the eye stays open: now
			_sway_on(dt)
			beam = move_toward(beam, 0.0, dt * 4.0)
			lids = 0.0
			heat = maxf(heat, 0.8)
			_look(atan2(d.x, d.z), 0.30, dt, 3.0)
			if fmod(t, 0.12) < dt:
				night.fx.put(NightFx.PUFF, eye_at() + NightFx.new_dir() * 0.3, Vector3(0, 2.0, 0), 0.8, 0.9, Color("e8c9d0"), 0.1, -1.0, 1.2)
			if t > lerpf(2.3, 1.7, hurt_share):
				_cool = lerpf(1.5, 0.7, hurt_share)
				go("walk")
		"stomp":
			_sway_on(dt)
			lids = lerpf(lids, 0.2, 1.0 - exp(-dt * 5.0))
			var u := clampf(t / 0.55, 0.0, 1.0)
			if t < 0.55:
				_step_to[_stomp] = _step_to[_stomp].lerp(you(), 1.0 - exp(-dt * 6.0)) if t > dt * 1.5 else you()
				feet[_stomp] = _step_from[_stomp].lerp(_step_to[_stomp] + Vector3(0, 4.4, 0), u * u * (3.0 - 2.0 * u))
				if u > 0.3:
					night.warn(_step_to[_stomp], 1.9, u)
			else:
				var v := clampf((t - 0.55) / 0.11, 0.0, 1.0)
				feet[_stomp] = (_step_to[_stomp] + Vector3(0, 4.4, 0)).lerp(night.ways.floor_at(_step_to[_stomp] + Vector3(0, 1, 0)), v * v)
				if v >= 1.0 and t - dt < 0.66:
					_thud(feet[_stomp], 0.8)
					if you().distance_to(feet[_stomp]) < 2.1 and night.postman.is_on_floor():
						night.postman.hit(26.0, feet[_stomp])
						night.postman.shove(flat_to_you().normalized() * 9.0 + Vector3(0, 5.0, 0))
			if t > 1.0:
				_cool = lerpf(1.3, 0.7, hurt_share)
				go("walk")
		"dead":
			_fold_up(dt)
	_feet(dt)
	_carry(dt)
	_place(dt)


static func _back(u: float) -> float:                 # a little too far, and back
	var v := u - 1.0
	return 1.0 + 2.4 * v * v * v + 1.4 * v * v


func _walk(dt: float, d: Vector3, far: float) -> void:
	beam = move_toward(beam, 0.0, dt * 3.0)
	var want := 14.0 if not small else 11.0
	var dir := d.normalized()
	var go_ := dir * clampf((far - want) * 0.25, -1.0, 1.0) + dir.rotated(Vector3.UP, PI * 0.5 * _orbit) * 0.75
	var p := body.origin + go_ * 3.5
	var flat := Vector3(p.x, home.y, p.z)
	var a: AABB = night.place.areas.get(night.place.area_of(home + Vector3(0, 1, 0)), AABB(home - Vector3(18, 0, 18), Vector3(36, 9, 36)))
	a = a.grow(-7.5) if not small else a.grow(-8.5)
	if not (flat.x > a.position.x and flat.x < a.end.x and flat.z > a.position.z and flat.z < a.end.z):
		_orbit = -_orbit if fmod(age, 1.0) < dt * 2.0 else _orbit
		go_ = (a.get_center() - body.origin) * Vector3(1, 0, 1)
		go_ = go_.normalized()
	var v := Vector3(_body_v.x, 0, _body_v.z).move_toward(go_ * lerpf(4.2, 5.6, 1.0 - hp / most), 7.0 * dt)
	_body_v.x = v.x
	_body_v.z = v.z
	_look(atan2(d.x, d.z), 0.25, dt, 4.0)


func _sway_on(dt: float) -> void:
	_body_v.x = move_toward(_body_v.x, 0.0, 9.0 * dt)
	_body_v.z = move_toward(_body_v.z, 0.0, 9.0 * dt)


func _look(yaw: float, pitch: float, dt: float, quick: float) -> void:
	var k := 1.0 - exp(-dt * quick)
	_face_v = lerpf(_face_v, clampf(wrapf(yaw - face, -PI, PI) * 1.2, -1.1, 1.1), 1.0 - exp(-dt * 3.0))
	face = wrapf(face + _face_v * dt, -PI, PI)
	head_yaw = lerp_angle(head_yaw, clampf(wrapf(yaw - face, -PI, PI), -1.5, 1.5), k)
	head_pitch = lerpf(head_pitch, pitch, k)


func _near_foot() -> int:
	var best := 0
	for i in LEGS:
		if feet[i].distance_to(you()) < feet[best].distance_to(you()):
			best = i
	return best


## Two feet at a time at the most, and never two on the same side.
func _feet(dt: float) -> void:
	if state in ["drop", "parcel", "unfold", "dead"]:
		return
	var moving := 0
	for i in LEGS:
		if _step[i] >= 0.0:
			moving += 1
	for i in LEGS:
		if state == "stomp" and i == _stomp:
			continue
		if _step[i] < 0.0:
			var rest := _rest_foot(i) + Vector3(_body_v.x, 0, _body_v.z) * 0.32
			if moving < 2 and (_step[(i + 1) % 4] < 0.0 or (i + 1) % 4 == 3 - i) and _step[3 - i] < 0.0 or moving == 0:
				if Vector2(rest.x - feet[i].x, rest.z - feet[i].z).length() > 1.25:
					_step[i] = 0.0
					_step_from[i] = feet[i]
					_step_to[i] = night.ways.floor_at(rest + Vector3(0, 2.0, 0), 1.0, 7.0)
					moving += 1
		else:
			_step[i] += dt / 0.36
			var u := clampf(_step[i], 0.0, 1.0)
			feet[i] = _step_from[i].lerp(_step_to[i], u * u * (3.0 - 2.0 * u)) + Vector3(0, 1.5 * sin(u * PI), 0)
			if u >= 1.0:
				_step[i] = -1.0
				_thud(feet[i], 0.35)


func _thud(p: Vector3, hard: float) -> void:
	say_at("n_in_step", p, 0.6 + hard * 0.4)
	night.near_shake(p, hard, 24.0)
	night.fx.dust(p + Vector3(0, 0.1, 0), Vector3.UP * 0.3, 3 + int(8 * hard), 0.7 + hard, Color("d6bb94"), 3.0)


func say_at(id: String, p: Vector3, vol := 1.0) -> void:
	night.sound.at(id, p, vol, randf_range(0.94, 1.06))


## The body hangs between its feet on something springy.
func _carry(dt: float) -> void:
	if state in ["drop", "parcel", "unfold", "dead"]:
		return
	body.origin += Vector3(_body_v.x, 0, _body_v.z) * dt
	var y := 0.0
	for f in feet:
		y += minf(f.y, home.y + 3.0) * 0.25
	var low := 0.0
	if state in ["aim", "scan"]:
		low = -0.9
	elif state == "hot":
		low = -1.5
	var want := y + stand + low + 0.10 * sin(age * 1.7)
	_body_v.y += ((want - body.origin.y) * 55.0 - _body_v.y * 9.0) * minf(dt, 0.03)
	body.origin.y += _body_v.y * minf(dt, 0.03)


func eye_at() -> Vector3:
	return _head() * night.joint("inspector", "eye", Vector3(0, 0.55, 1.35))


func soft() -> Vector3:
	return eye_at()


func _head() -> Transform3D:
	return body * Transform3D(Basis(Vector3.UP, head_yaw) * Basis(Vector3.RIGHT, head_pitch - 0.10 * _kick), night.joint("inspector", "neck", Vector3(0, 1.75, 0.75)))


func _tag() -> void:
	var g := body * night.joint("inspector", "gun", Vector3(0, 0.35, 1.45))
	var to := (your_face() - Vector3(0, 0.6, 0) + Vector3(night.postman.velocity.x, 0, night.postman.velocity.z) * 0.22 - g).normalized()
	to = (to + NightFx.new_dir() * 0.045).normalized()
	night.shots.throw("in_tag", g + to * 0.8, to * 25.0, {"r": 0.30, "harm": 8.0, "life": 3.0, "follow": 0.8, "along": true, "trail": Color("ff6a5a")})
	night.fx.flash(g + to * 0.7, 0.9, Color("ff8a70"), 0.06)
	_kick = 1.0
	_reel += 1.0
	_wobble_v += Vector2(-1.4, randf_range(-0.8, 0.8))
	say_at("n_in_tag", g, 1.0)


func _place(dt: float) -> void:
	var lean := Basis.IDENTITY
	if state not in ["drop", "parcel"]:
		var v := Basis(Vector3.UP, -face) * _body_v
		lean = Basis(Vector3.RIGHT, v.z * 0.022 + _wobble.x * 0.20) * Basis(Vector3.BACK, -v.x * 0.022 + _wobble.y * 0.20)
	else:
		lean = Basis(Vector3.RIGHT, _wobble.x * 0.06) * Basis(Vector3.BACK, _wobble.y * 0.06)
	body.basis = Basis(Vector3.UP, face) * lean
	middle = body.origin + Vector3(0, 0.6, 0)
	part("in_body", body)
	var h := _head()
	if unfold < 1.0:                                       # the head lies flat on top
		h = h.interpolate_with(body * Transform3D(Basis(Vector3.RIGHT, 1.45), night.joint("inspector", "neck", Vector3(0, 1.75, 0.75)) * Vector3(1, 0.45, 1)), 1.0 - unfold)
	part("in_head", h)
	var out := 1.0 - clampf(heat + 0.35, 0.0, 1.0) if not dead else 1.0
	part("in_eye", h * Transform3D(Basis.IDENTITY, night.joint("inspector", "eye", Vector3(0, 0.55, 1.35))), Color.WHITE, 0.0, out)
	part("in_lid_top", h * Transform3D(Basis(Vector3.RIGHT, 1.05 * lids), night.joint("inspector", "lid_top", Vector3(0, 0.95, 1.30))))
	part("in_lid_low", h * Transform3D(Basis(Vector3.RIGHT, -0.95 * lids), night.joint("inspector", "lid_low", Vector3(0, 0.15, 1.30))))
	part("in_beacon", body * Transform3D(Basis(Vector3.UP, _beacon), night.joint("inspector", "beacon", Vector3(-0.7, 2.1, -0.4))), Color.WHITE, 0.0, 0.0 if not dead else 1.0)
	part("in_reel", body * Transform3D(Basis(Vector3.RIGHT, _reel * 0.8), night.joint("inspector", "reel", Vector3(0.95, 0.9, 0.9))))
	part("in_gun", body * Transform3D(Basis(Vector3.RIGHT, 0.2 + head_pitch * 0.5), night.joint("inspector", "gun", Vector3(0, 0.35, 1.25)) + Vector3(0, 0, -0.22 * _kick)))
	# the receipt gets longer with everything it finds
	_paper = lerpf(_paper, 1.5 + 2.5 * (1.0 - hp / most) + (6.0 if dead else 0.0), 1.0 - exp(-dt * 1.2))
	var at := body * Transform3D(Basis(Vector3.UP, PI), night.joint("inspector", "printer", Vector3(0, 0.9, -1.30)))
	for i in ceili(_paper):
		at = at * Transform3D(Basis(Vector3.RIGHT, 0.16 * sin(age * 1.9 + i * 0.7) + 0.05 * i * 0.2), Vector3.ZERO)
		part("in_receipt", at)
		at = at * Transform3D(Basis.IDENTITY, Vector3(0, -night.number("inspector", "receipt", 0.6), 0))
	for i in LEGS:
		_leg(i)
	if beam > 0.02:
		var e := eye_at()
		var f := Vector3(sin(beam_yaw), 0, cos(beam_yaw))
		night.scan(e, Vector3(f.z, 0, -f.x), (f + Vector3(0, -0.55, 0)).normalized(), beam)
	if heat > 0.05 and not dead:
		night.lamp(eye_at() + h.basis.z.normalized() * 0.5, Color(1.0, 0.10, 0.06) * (0.6 + 1.8 * heat), 3.4)


## Five rules between hip and foot, folded like a carpenter's: always the same angle, now this way, now that.
func _leg(i: int) -> void:
	var hip := body * hips[i]
	var foot := feet[i] + Vector3(0, 0.14, 0)
	if unfold <= 0.0:
		foot = hip + body.basis * Vector3(0, -0.10 - 0.04 * i, signf(-hips[i].z) * 0.6)
	var to := foot - hip
	var far := clampf(to.length(), 0.10, RULES * LIMB * 0.995)
	var dir := to.normalized() if to.length() > 0.05 else Vector3.DOWN
	var half := acos(clampf(far / (RULES * LIMB), 0.0, 1.0))
	# it folds in the plane that looks outwards
	var out := body.basis * Vector3(signf(hips[i].x), 0.0, 0.35 * signf(hips[i].z))
	var n := dir.cross(out).normalized()
	if n.length_squared() < 0.5:
		n = Vector3.RIGHT
	var p := hip
	part("in_hip", Transform3D(Basis.looking_at(-n, Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT), hip))
	for k in RULES:
		var a := half if k % 2 == 0 else -half
		var d := dir.rotated(n, a)
		var y := -d
		var z := n * (1.0 if i % 2 == 0 else -1.0)
		var x := y.cross(z).normalized()
		var side := n * GAP * (k - 2.0) * 1.0
		part("in_rule_a" if k % 2 == 0 else "in_rule_b", Transform3D(Basis(x, y, x.cross(y)), p + side))
		p += d * LIMB
	part("in_foot", Transform3D(Basis(Vector3.UP, face), p + n * GAP * 2.0))


func weak(h: Dictionary, how: String) -> float:
	var id := ""
	if h.has("part") and h.part < parts.size():
		id = parts[h.part][0]
	if how == "press" or how == "lorry":
		return 1.5
	var open_ := 1.0 - lids
	match id:
		"in_eye":
			return 3.4 if state == "hot" else 2.2
		"in_lid_top", "in_lid_low":
			return 0.4
		"in_head":
			return 0.9 + 0.4 * open_
		"in_rule_a", "in_rule_b", "in_foot", "in_hip":
			return 0.25
	return 0.6


func missed_by(a: Vector3, b: Vector3) -> float:
	if dead or gone or lids > 0.6:
		return INF
	var e := eye_at()
	return Geometry3D.get_closest_point_to_segment(e, a, b).distance_to(e) - 0.40


func felt(much: float, _how: String, _at: Vector3, dir: Vector3, h: Dictionary) -> void:
	var l := Basis(Vector3.UP, -face) * dir
	_wobble_v += Vector2(l.z, -l.x) * clampf(much * 0.03, 0.05, 1.6)
	if h.has("part") and h.part < parts.size() and parts[h.part][0] == "in_eye" and randf() < 0.25:
		say_at("n_in_hurt", eye_at(), 0.8)


func fall(_how: String, _at: Vector3, _dir: Vector3) -> void:
	state = "dead"
	t = 0.0
	beam = 0.0
	stuck.clear()
	say_at("n_in_hurt", eye_at(), 1.0)
	say_at("n_in_fold", middle, 1.0)
	night.fx.sparks(eye_at(), Vector3.UP, 40, Color("ff8a5a"), 15.0)
	night.fx.flash(eye_at(), 4.0, Color("ff9a70"), 0.14)
	night.near_shake(middle, 0.8, 50.0)


## It folds up, leg by leg, comes down, and prints what it thinks of all this.
func _fold_up(dt: float) -> void:
	lids = move_toward(lids, 1.0, dt * 0.8)
	heat = move_toward(heat, 0.0, dt * 1.2)
	_body_v = Vector3.ZERO
	var floor_ := home.y
	for i in LEGS:
		var u := clampf((t - 0.25 - 0.34 * i) / 0.42, 0.0, 1.0)
		if u > 0.0:
			var hip := body * hips[i]
			feet[i] = feet[i].lerp(hip + Vector3(0, -0.35 - 0.05 * i, 0) + body.basis * Vector3(0, 0, signf(-hips[i].z) * 0.5), 1.0 - exp(-dt * 13.0))
			if u >= 1.0 and _step[i] != -9.0:
				_step[i] = -9.0
				night.sound.at("n_in_step", hip, 0.7, 1.3)
	var share := clampf((t - 0.45) / 1.35, 0.0, 1.0)
	_wobble_v += Vector2(sin(t * 9.0), cos(t * 7.0)) * dt * 7.0 * (1.0 - share)
	_drop += 15.0 * dt * share
	body.origin.y = maxf(body.origin.y - _drop * dt, floor_ + 0.55)
	if body.origin.y <= floor_ + 0.551 and _fold == 0.0:
		_fold = 0.01
		_thud(Vector3(body.origin.x, floor_, body.origin.z), 1.0)
		night.scenery_shock(body.origin, 24.0, 2.0)
		night.fx.confetti(body.origin + Vector3(0, 1.0, 0), Vector3.UP, 130, 17.0, 0.9)
		night.fx.dust(body.origin, Vector3.UP * 0.4, 24, 1.8, Color("d6bb94"), 7.0)
		say_at("n_in_print", body.origin, 1.0)
	if _fold > 0.0:
		_fold += dt
	if _fold > 0.0 and _fold < 2.6 and fmod(_fold, 0.09) < dt:
		night.fx.put(NightFx.SCRAP, body * night.joint("inspector", "printer", Vector3(0, 0.9, -1.30)), body.basis * Vector3(randf_range(-1, 1), 3.0, -4.0), 0.10, 5.0, Color("fbfaf5"), 0.0, 7.0, 2.0, randf_range(-8, 8), floor_)
