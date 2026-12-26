class_name Snips
extends NightFoe
## A pair of tailor's scissors. It walks like a pair of compasses: one tip stands, the other swings round it. Close to you it rears up and
## snaps; from farther off it leaps, blades first, and then it sticks in the floor for a while. Its rivet is what holds it together.

var L := 2.05                                     ## rivet to tip
var UP := 1.45                                    ## rivet to the middle of a ring
var theta := 1.0                                  ## how far it is open, radians
var _theta_v := 0.0
var want := 1.0
var foot := Vector3.ZERO                          ## the tip that stands
var turn := 0.0                                   ## direction from that tip to the other, seen from above
var _turn_from := 0.0
var _turn_by := 0.0
var _step := -1.0                                 ## how far this step is, 0 .. 1, -1 none
var _secs := 0.36
var _which := 1.0                                 ## 1: the left half stands
var pose := Transform3D.IDENTITY                  ## the rivet, and how everything stands round it
var _free := Transform3D.IDENTITY                 ## the same while it is in the air
var _from := Transform3D.IDENTITY
var eyes := [0.0, 0.0]
var rage := 0.0
var _cool := 1.4
var _hit := false
var _quiver := 0.0
var _lean := 0.0
var _aim := Vector3.ZERO
var _ring := 0.0
var _heat := 0.0                                  ## the rivet glows: now!
var _flinch := 0.0
var _side := 1.0
var _good := Vector3.ZERO                         ## where it last stood safely


func setup(owner_: Night, at: Vector3, more := {}) -> void:
	super.setup(owner_, at, more)
	kind = "snips"
	most = more.get("hp", 520.0)
	hp = most
	reach = 3.4
	worth = 3.0
	L = night.number("snips", "tip", 2.05)
	UP = absf(night.joint("snips", "eye_left", Vector3(0.4, 1.45, 0)).y)
	foot = night.ways.floor_at(at)
	_good = foot
	turn = float(more.get("yaw", 0.0))
	theta = 0.9
	want = 0.9
	if more.get("drop", false):                       # it comes from above
		_free = Transform3D(Basis(Vector3.UP, turn), at + Vector3(0, float(more.get("high", 16.0)), 0))
		velocity = Vector3.ZERO
		_aim = foot
		go("fall")
	else:
		go("walk")
	_stand()


func turn_up(at: Vector3) -> void:
	_aim = at
	_good = at
	_free = Transform3D(Basis(Vector3.UP, turn), at + Vector3(0, 20.0, 0))
	velocity = Vector3.ZERO
	say("n_sn_leap", 0.8)
	go("fall")


func _dir(a: float) -> Vector3:
	return Vector3(cos(a), 0, -sin(a))


## Upright on one tip, the other beside it: where the rivet is and how it stands.
func _stand() -> void:
	var d := 2.0 * L * sin(theta * 0.5)
	var e := _dir(turn)
	var lift := 0.0
	if _step >= 0.0:
		lift = sin(_step * PI)
	var other := foot + e * d
	if _step < 0.0 or lift < 0.12:
		other.y = lerpf(night.ways.floor_at(other + Vector3(0, 0.8, 0), 0.8, 3.0).y if night.ways.ground_below(other) else foot.y, foot.y + 0.3 * lift, lift * 8.0) if _step < 0.0 else other.y
		other.y = clampf(other.y, foot.y - 0.7, foot.y + 0.7)
	other.y += 0.34 * lift
	var x := (other - foot).normalized() * _which
	var up := Vector3.UP - x * Vector3.UP.dot(x)
	up = (up.normalized() + e * _lean).normalized()
	x = (x - up * x.dot(up)).normalized()
	var z := x.cross(up)
	var mid := foot.lerp(other, 0.5)
	pose = Transform3D(Basis(x, up, z), mid + up * (L * cos(theta * 0.5)))
	global_position = Vector3(pose.origin.x, foot.y, pose.origin.z)


func think(dt: float) -> void:
	_cool -= dt
	rage = 1.0 - hp / most
	_theta_v += ((want - theta) * 380.0 - _theta_v * 26.0) * minf(dt, 0.025)
	theta = clampf(theta + _theta_v * minf(dt, 0.025), 0.02, 1.9)
	_heat = lerpf(_heat, 1.0 if state == "stuck" else 0.0, 1.0 - exp(-dt * 5.0))
	_flinch = move_toward(_flinch, 0.0, dt * 3.0)
	var d := flat_to_you()
	var far := d.length()
	if state in ["walk", "stuck"] and foot.y < you().y - 3.0 and not night.ways.linked(foot, you()):       # down there it is no use to anybody
		_lost += dt
		if _lost > 1.4:
			_lost = 0.0
			turn_up(night.ways.spot_near(you(), 5.0, 9.0))
	else:
		_lost = 0.0
	match state:
		"walk":
			_walk(dt, far)
		"rear":                                               # up on its rings, blades towards you, wide open
			_face_free(dt, 0.0)
			want = 1.35
			if t > 0.46 - 0.10 * rage:
				_from = _free
				want = 1.35
				_hit = false
				go("snap")
		"snap":
			var u := clampf(t / 0.13, 0.0, 1.0)
			_free.origin = _from.origin.lerp(_aim, u * u * (3.0 - 2.0 * u))
			if u > 0.65:
				want = 0.03
				_theta_v = minf(_theta_v, -26.0)
			if t > 0.06 and t - dt <= 0.06:
				say("n_sn_snap", 1.0, randf_range(0.95, 1.06))
			if t > 0.12 and not _hit:
				_hit = true
				var tip := _free * Vector3(0, -L * 0.75, 0)
				night.fx.ring(tip, _free.basis.z, 1.0, Color("dfe8ff"), 0.16)
				night.fx.sparks(tip, -_free.basis.y, 5, Color("e8f0ff"), 7.0)
				if night.postman.alive and Geometry3D.get_closest_point_to_segment(your_face() - Vector3(0, 0.7, 0), _free.origin, _free * Vector3(0, -L * 1.05, 0)).distance_to(your_face() - Vector3(0, 0.7, 0)) < 1.05:
					night.postman.hit(24.0, _free.origin)
			if t > 0.50:
				_down()
		"coil":                                               # the legs go wide, it sinks: it is going to leap
			want = 1.75
			_lean = lerpf(_lean, 0.0, 1.0 - exp(-dt * 8.0))
			_stand()
			if t > 0.52 - 0.12 * rage:
				_leap()
		"leap":
			velocity.y -= 24.0 * dt
			_free.origin += velocity * dt
			var to := velocity.normalized()
			var y := -to
			var z := y.cross(Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT).normalized().rotated(y, t * 13.0)
			_free.basis = Basis(y.cross(z), y, z).orthonormalized()
			want = 0.22 + 0.20 * sin(t * 40.0)
			var tip := _free * Vector3(0, -L, 0)
			if not _hit and night.postman.alive and tip.distance_to(your_face() - Vector3(0, 0.9, 0)) < 1.45:
				_hit = true
				night.postman.hit(28.0, _free.origin)
				night.postman.shove(to * Vector3(8, 0, 8) + Vector3(0, 3, 0))
				say("n_sn_snap", 0.9)
			var f := night.ways.floor_at(tip + Vector3(0, 1.4, 0), 1.0, 6.0)
			var deep := night.ways.ground_below(tip + Vector3(0, 1.4, 0), 1.0, 6.0) and tip.y < f.y - 0.32
			if deep:
				_free.origin.y += f.y - 0.32 - tip.y
				_stick()
			elif t > 1.8:                                     # over the edge: it comes down again where it was
				_aim = _good
				_free = Transform3D(Basis(Vector3.UP, turn), _good + Vector3(0, 20.0, 0))
				velocity = Vector3.ZERO
				go("fall")
			elif not night.ways.open_line(_free.origin, _free.origin + velocity * dt * 2.0 + to * 0.5):
				velocity = Vector3(0, minf(velocity.y, -9.0), 0)
		"stuck":                                              # deep in the floor. The rivet, quick!
			want = 0.20
			_quiver = exp(-t * 2.6) * 0.16
			if t > 1.65:
				say("n_sn_open", 0.7)
				_down()
		"fall":
			velocity.y -= 26.0 * dt
			_free.origin += velocity * dt
			_free.basis = Basis(Vector3.UP, dt * 9.0) * _free.basis
			want = 0.12
			if _free.origin.y - L * 0.99 < _aim.y - 0.30:
				_free.origin.y = _aim.y - 0.30 + L * 0.99
				_stick()
				t = 0.7
		"down":                                               # back onto its tips
			var u := smoothstep(0.0, 1.0, clampf(t / 0.30, 0.0, 1.0))
			want = 0.95
			var was := pose
			_stand()
			pose = Transform3D(Basis(_from.basis.get_rotation_quaternion().slerp(pose.basis.get_rotation_quaternion(), u)), _from.origin.lerp(pose.origin, u) + Vector3(0, 0.5 * sin(u * PI), 0))
			if t > 0.30:
				say("n_sn_step_a", 0.9)
				_cool = lerpf(1.5, 0.8, rage)
				go("walk")
			elif false:
				pose = was
		"dead":
			gone = t > 0.1
	if state in ["rear", "snap", "leap", "stuck", "fall"]:
		pose = _free
		if state == "stuck":
			var q := _quiver * sin(t * 62.0)
			var tip := _free * Vector3(0, -L, 0)
			pose = Transform3D(Basis(_free.basis.z.normalized(), q) * Basis(_free.basis.x.normalized(), q * 0.6), Vector3.ZERO) * Transform3D(_free.basis, _free.origin - tip)
			pose.origin += tip
		global_position = Vector3(pose.origin.x, night.ways.floor_at(pose.origin, 0.5, 9.0).y, pose.origin.z)
	_place(dt)


func _walk(dt: float, far: float) -> void:
	want = lerpf(0.98, 1.12, rage)
	if _step < 0.0:
		_stand()
		if night.ways.ground_below(foot):
			_good = foot
		if t > 0.06 and _decide(far):
			return
		if t > 0.05:
			_begin_step(far)
		return
	_step += dt / _secs
	# the turn is fast in the middle, and the legs pass each other
	var u := clampf(_step, 0.0, 1.0)
	var e := u * u * (3.0 - 2.0 * u)
	turn = _turn_from + _turn_by * e
	theta = lerpf(theta, 0.62, 0.35 * sin(u * PI))
	_lean = -0.10 * sin(u * PI)
	if _step >= 1.0:
		_step = -1.0
		_lean = 0.0
		var d := 2.0 * L * sin(theta * 0.5)
		var next := foot + _dir(turn) * d
		var f := night.ways.floor_at(next + Vector3(0, 1.0, 0), 1.0, 4.0)
		foot = f
		turn = wrapf(turn + PI, -PI, PI)                     # now the other one stands
		_which = -_which
		say("n_sn_step_" + ("a" if _which > 0.0 else "b"), 0.85, randf_range(0.94, 1.06))
		night.fx.sparks(f, Vector3.UP, 2, Color("ffe9c0"), 4.0)
		t = 0.0
	_stand()


func _begin_step(far: float) -> void:
	var h := heading(you(), 1.0, 1.4)
	if far < 5.0 and _cool > 0.2:                            # it circles, looking for a gap
		h = flat_to_you().normalized().rotated(Vector3.UP, 1.45 * _side)
		if randf() < 0.2:
			_side = -_side
	h = (h + night.foes.elbow(self, 4.0)).normalized()
	if h == Vector3.ZERO:
		h = _dir(turn)
	var to := atan2(-h.z, h.x)
	var ok := false
	for tries in 7:                                            # not through a wall, and not over the edge
		var d := _dir(to)
		var long := 2.0 * L * sin(want * 0.5)
		if night.ways.open_line(foot + Vector3(0, 1.6, 0), foot + Vector3(0, 1.6, 0) + d * (long + 0.7)) and night.ways.ground_below(foot + d * long, 1.4, 1.6):
			ok = true
			break
		to += 0.9 * (_side if tries % 2 == 0 else -_side) * (tries + 1)
	if not ok:                                                 # nowhere to go: then through the air
		go("coil")
		return
	_turn_from = turn
	var by := wrapf(to - turn, -PI, PI)
	if absf(by) > 0.4 and signf(by) != _which:                 # the free leg always comes round the same side
		by -= signf(by) * TAU
	if absf(by) > 4.4:
		by -= signf(by) * TAU
	_turn_by = by
	_secs = lerpf(0.40, 0.29, rage) * clampf(absf(by) / PI, 0.55, 1.35)
	_step = 0.0


func _decide(far: float) -> bool:
	if _cool > 0.0 or not night.postman.alive or not sees_you(Vector3(0, 2.0, 0)):
		return false
	if far < 4.6 and absf(you().y - foot.y) < 2.0:
		say("n_sn_open", 1.0, randf_range(0.96, 1.05))
		_free = pose
		_from = pose
		go("rear")
		return true
	if far < 17.0 and far > 6.0 and randf() < 0.45 + 0.4 * rage:
		say("n_sn_open", 0.8, 0.85)
		go("coil")
		return true
	return false


## Hangs in the air before you, turned with its blades at you and flat like a bird's beak.
func _face_free(dt: float, _x: float) -> void:
	var to := your_face() - Vector3(0, 0.75, 0) - _free.origin
	var flat := Vector3(to.x, 0, to.z)
	var y := -to.normalized()
	var z := (Vector3.UP - y * Vector3.UP.dot(y)).normalized()
	var goal := Basis(y.cross(z), y, z)
	var k := 1.0 - exp(-dt * 11.0)
	_free.basis = Basis(_free.basis.get_rotation_quaternion().slerp(goal.get_rotation_quaternion(), k))
	var back := night.ways.floor_at(you() + Vector3(0, 1, 0)).y + 2.35 + 0.12 * sin(t * 30.0) * t
	var place := you() - flat.normalized() * 4.1
	_free.origin = _free.origin.lerp(Vector3(place.x, back, place.z), 1.0 - exp(-dt * 7.0))
	_aim = your_face() - Vector3(0, 0.75, 0) + y * L * 0.80


func _leap() -> void:
	_free = pose
	_hit = false
	var b := your_face() - Vector3(0, 0.6, 0) + Vector3(night.postman.velocity.x, 0, night.postman.velocity.z) * 0.35
	var a := _free.origin
	var far := Vector2(b.x - a.x, b.z - a.z).length()
	var secs := clampf(far / 17.0, 0.42, 0.95)
	velocity = (b - a) / secs + Vector3(0, 0.5 * 24.0 * secs, 0)
	say("n_sn_leap", 1.0)
	night.fx.dust(global_position + Vector3(0, 0.1, 0), Vector3.UP * 0.4, 6, 0.7)
	go("leap")


func _stick() -> void:
	velocity = Vector3.ZERO
	say("n_sn_stuck", 1.0)
	var tip := _free * Vector3(0, -L * 0.9, 0)
	night.fx.scraps(tip, Vector3.UP, 12, [Color("c79a5c"), Color("8f6c34"), Color("e9cfa0")], 0.10, 7.0)
	night.fx.dust(tip, Vector3.UP * 0.5, 8, 0.8)
	night.near_shake(tip, 0.45, 14.0)
	go("stuck")


func _down() -> void:
	_from = pose
	var p := night.ways.floor_at(pose.origin + Vector3(0, 0.5, 0), 1.0, 9.0)
	var d := 2.0 * L * sin(0.95 * 0.5)
	foot = p - _dir(turn) * d * 0.5
	foot.y = night.ways.floor_at(foot + Vector3(0, 0.8, 0), 1.0, 3.0).y
	_step = -1.0
	go("down")


func _place(dt: float) -> void:
	var gap := 0.06
	var a := pose * Transform3D(Basis(Vector3.BACK, theta * 0.5), Vector3.ZERO)
	var b := pose * Transform3D(Basis(Vector3.BACK, -theta * 0.5), Vector3.ZERO)
	var zl := night.joint("snips", "left_at", Vector3(0, 0, gap)).z
	var zr := night.joint("snips", "right_at", Vector3(0, 0, -gap)).z
	part("sn_left", a.translated_local(Vector3(0, 0, zl)))
	part("sn_right", b.translated_local(Vector3(0, 0, zr)))
	part("sn_rivet", pose, Color.WHITE.lerp(Color(1.5, 1.1, 0.8), _heat))
	# the eyes turn in their rings and never let go of you
	var i := 0
	for q: Array in [[a, "eye_left", zl], [b, "eye_right", zr]]:
		var at: Vector3 = (q[0] as Transform3D) * (night.joint("snips", q[1], Vector3(0.46 if i == 0 else -0.46, UP, 0)) + Vector3(0, 0, q[2]))
		var to := (your_face() - at).normalized()
		var up := (q[0] as Transform3D).basis.y.normalized()
		var goal := Basis.looking_at(-to, up if absf(up.dot(to)) < 0.95 else Vector3.UP)
		var t_ := Transform3D(goal, at).scaled_local(Vector3.ONE * night.number("snips", "eye_scale_left" if i == 0 else "eye_scale_right", 1.0))
		part("sn_eye", t_, Color.WHITE, 0.55 * _flinch + (0.35 if state == "coil" or state == "rear" else 0.0))
		i += 1
	_ring += dt
	part("sn_tag", Transform3D(Basis(Vector3.BACK, 0.4 * sin(_ring * 3.0)) * Basis(Vector3.RIGHT, 0.3 * sin(_ring * 4.1)), a * (night.joint("snips", "tag", Vector3(0.75, UP * 0.7, 0)))))
	middle = pose * Vector3(0, 0.1, 0)
	if _heat > 0.05:
		night.lamp(pose.origin + (your_face() - pose.origin).normalized() * 0.4, Color(1.0, 0.65, 0.25) * _heat * 1.6, 1.5)


func soft() -> Vector3:
	return pose.origin


func weak(h: Dictionary, how: String) -> float:
	if how in ["press", "lorry"]:
		return 3.0
	var id := ""
	if h.has("part") and h.part < parts.size():
		id = parts[h.part][0]
	if id == "sn_rivet":
		return 3.6 if state == "stuck" else 2.4
	if id == "sn_eye":
		return 1.7
	var soft := 1.5 if state == "stuck" else 1.0
	if id in ["sn_left", "sn_right"] and h.has("at"):
		return (0.75 if (h.at as Vector3).y > 0.25 else 0.30) * soft          # handles mind, steel does not
	return 0.6 * soft if how != "stamp" else 1.0


func felt(much: float, how: String, _at: Vector3, dir: Vector3, _h: Dictionary) -> void:
	_flinch = minf(_flinch + much * 0.03, 1.0)
	if how == "stamp" and state in ["walk", "rear", "coil"]:                 # stopped short
		_cool = maxf(_cool, 0.9)
		say("n_block", 1.0)
		_from = Transform3D(pose.basis, pose.origin + dir * Vector3(1.6, 0, 1.6))
		pose = _from
		_down()
	elif much > 55.0 and state == "walk" and _step < 0.0:
		_cool = maxf(_cool, 0.5)


## A little kindness for the rivet: it is small, and always on the move.
func missed_by(a: Vector3, b: Vector3) -> float:
	if dead or gone:
		return INF
	return Geometry3D.get_closest_point_to_segment(pose.origin, a, b).distance_to(pose.origin) - 0.30


func fall(_how: String, _at: Vector3, dir: Vector3) -> void:
	state = "dead"
	t = 0.0
	say("n_sn_ping", 1.0)
	night.sound.at("n_sn_fall", middle, 1.0)
	var p := pose.origin
	night.fx.sparks(p, Vector3.UP, 24, Color("ffd98a"), 13.0)
	night.fx.flash(p, 1.6, Color("ffe0a0"), 0.09)
	night.fx.ring(p, (your_face() - p).normalized(), 2.6, Color("ffd76a"))
	night.loose.throw(night.cast, "sn_rivet", pose, dir * 4.0 + Vector3(randf_range(-2, 2), 11.0, randf_range(-2, 2)), Vector3(14, 6, 9), {"life": 9.0, "bounce": 0.6, "sound": "n_hit_tin_a", "loud": 0.7})
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var h := pose * Transform3D(Basis(Vector3.BACK, s * theta * 0.5), Vector3.ZERO)
		var away := (pose.basis.x * -s).normalized()
		night.loose.throw(night.cast, "sn_left" if i == 0 else "sn_right", h, away * 2.6 + dir * 1.8 + Vector3(0, 3.6, 0), (pose.basis.z * s * 2.4) + away.cross(Vector3.UP) * -1.2, {"life": 14.0, "bounce": 0.26, "sound": "n_hit_tin_b", "loud": 0.9, "drag": 0.1})
		var e: Vector3 = parts[3 + i][1].origin if parts.size() > 4 else p
		night.loose.throw(night.cast, "sn_eye", Transform3D(Basis.IDENTITY, e), away * 3.0 + Vector3(0, 6, 0), Vector3(randf_range(-9, 9), 5, randf_range(-9, 9)), {"life": 8.0, "bounce": 0.6, "sound": "n_hit_wood", "loud": 0.4})
	parts.clear()
	stuck.clear()
