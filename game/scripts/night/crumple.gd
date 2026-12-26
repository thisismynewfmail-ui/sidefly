class_name Crumple
extends NightFoe
## A crumpled letter. It rolls and bounces as a ball, snaps open near you, runs a few steps on its corners, cowers, and leaps at your
## face with all its paper spread. Whoever hits it often enough gets to read it.

const R := 0.60

var skin: CrumpleSkin
var letter := 0
var from := CrumpleSkin.BALL                      ## the shape it comes from ...
var to := CrumpleSkin.BALL                        ## ... and goes to
var k := 1.0
var _rate := 5.0
var feet := 0.0
var tear := 0.0
var flutter := 0.0
var spin := Quaternion.IDENTITY                   ## how the ball has rolled so far
var face := 0.0                                   ## which way it looks on its feet
var top := 10.0
var squash := 0.0
var _squash_v := 0.0
var goal := Vector3.ZERO
var bold := 0.0                                    ## seconds until it dares to leap
var frame := Transform3D.IDENTITY
var pinned: Array[Array] = []                      ## staples: [point of the net, turn]
var _loop := 0.0
var _hop := 0.0
var _drift := 0.0
var _print := false                                ## it has been stamped
var _rest := Transform3D.IDENTITY
var _stay := 0.0
var _fade := 1.0


func setup(owner_: Night, at: Vector3, more := {}) -> void:
	super.setup(owner_, at, more)
	kind = "crumple"
	most = 30.0
	hp = most
	reach = 1.7
	worth = 1.0
	skin = night.skin
	letter = more.get("letter", randi() % 8)
	top = randf_range(9.0, 11.4)
	bold = randf_range(0.2, 1.1)
	velocity = more.get("push", Vector3.ZERO)
	var c := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = R
	c.shape = s
	c.position.y = R
	add_child(c)
	spin = Quaternion(Vector3(randf(), randf(), randf()).normalized(), randf() * TAU)
	go("roll")


func shape(next: int, secs: float) -> void:
	if next == to:
		return
	if k < 0.5:                                      # turned round half way: go on from the nearer one
		to = next
	else:
		from = to
		to = next
	k = 0.0 if from != to else 1.0
	_rate = 1.0 / maxf(secs, 0.01)


func think(dt: float) -> void:
	k = minf(k + dt * _rate, 1.0)
	_squash_v += (-squash * 300.0 - _squash_v * 14.0) * minf(dt, 0.03)
	squash = clampf(squash + _squash_v * minf(dt, 0.03), -0.35, 0.35)
	var d := flat_to_you()
	var far := d.length()
	bold -= dt
	match state:
		"roll": _roll(dt, far)
		"open":
			_stop(dt, 30.0)
			_turn(d, dt, 14.0)
			if t > 0.20:
				go("run")
		"run": _scuttle(dt, d, far)
		"cower":
			_stop(dt, 40.0)
			_turn(d, dt, 11.0)
			tear = lerpf(tear, 0.35, 1.0 - exp(-dt * 9.0))
			if t > 0.34:
				_leap()
		"leap": _fly(dt)
		"splat":
			tear = move_toward(tear, 0.0, dt * 6.0)
			flutter = move_toward(flutter, 0.0, dt * 6.0)
			_stop(dt, 26.0)
			_drop(dt)
			if t > 0.38:
				shape(CrumpleSkin.BALL, 0.30)
				say("n_cr_open", 0.45, 1.3)
				go("shut")
		"shut":
			_drop(dt)
			if t > 0.30:
				bold = randf_range(1.0, 2.4)
				var side := d.normalized().rotated(Vector3.UP, randf_range(1.2, 2.2) * (1.0 if randf() < 0.5 else -1.0))
				velocity += -side * 6.0 + Vector3(0, 3.0, 0)
				go("roll")
		"dead": _sail(dt)
	_place()


# --- as a ball ----------------------------------------------------------------------------------------------------------------------------------

func _roll(dt: float, far: float) -> void:
	tear = move_toward(tear, 0.0, dt * 5.0)
	flutter = 0.0
	var h := heading(you(), dt, 0.7)
	if far < 9.0 and bold > 0.0:                        # not yet: it rolls round you
		h = h.rotated(Vector3.UP, 1.25 * (1.0 if seed_ > 0.5 else -1.0))
	h = h.rotated(Vector3.UP, 0.35 * sin(age * 2.6 + seed_ * 40.0))
	h = (h + night.foes.elbow(self, 1.9) * 1.1).normalized() if h != Vector3.ZERO else night.foes.elbow(self, 1.9)
	var flat := Vector3(velocity.x, 0, velocity.z)
	flat = flat.move_toward(h * top, (24.0 if is_on_floor() else 7.0) * dt)
	velocity = Vector3(flat.x, velocity.y - 24.0 * dt, flat.z)
	var before := velocity
	move_and_slide()
	if lost(dt) or global_position.y < -12.0:
		hurt(999.0, "fall", middle, Vector3.DOWN, {"done": true})
		return
	if is_on_floor():
		if before.y < -3.0:                              # it is a ball: it bounces
			velocity.y = -before.y * 0.42
			_squash_v -= minf(-before.y, 14.0) * 0.55
			say("n_hit_cloth", 0.25, 1.4)
		_hop -= dt
		if _hop < 0.0:
			_hop = randf_range(0.7, 1.9)
			velocity.y = randf_range(3.0, 5.4)
			_squash_v += 3.0
	if is_on_wall():
		var n := get_wall_normal()
		if before.dot(n) < -2.0:
			var b := before.bounce(n)
			velocity.x = b.x * 0.75
			velocity.z = b.z * 0.75
			velocity.y = maxf(velocity.y, 3.6)
			_squash_v -= 3.0
			_way_t = 0.0
	var v := Vector3(velocity.x, 0, velocity.z)
	if far < 24.0 and is_on_floor():
		night.sound.hum("ball%d" % get_instance_id(), "n_cr_roll", global_position, 0.45 * clampf(v.length() / 9.0, 0.0, 1.0), 0.8 + v.length() * 0.03)
	if v.length() > 0.05:
		spin = (Quaternion(Vector3.UP.cross(v).normalized(), v.length() * dt / R) * spin).normalized()
	if far < 9.5 and bold <= 0.0 and absf(you().y - global_position.y) < 3.0 and is_on_floor() and night.foes.may_leap(self) and sees_you(Vector3(0, 1.0, 0)):
		shape(CrumpleSkin.BEAST, 0.22)
		say("n_cr_open", 0.8, randf_range(0.92, 1.1))
		face = atan2(flat_to_you().x, flat_to_you().z)
		go("open")


# --- on four corners -------------------------------------------------------------------------------------------------------------------------------

func _turn(d: Vector3, dt: float, quick: float) -> void:
	face = lerp_angle(face, atan2(d.x, d.z), 1.0 - exp(-dt * quick))


func _scuttle(dt: float, d: Vector3, far: float) -> void:
	_turn(d, dt, 9.0)
	var h := heading(you(), dt, 0.8)
	h = (h + night.foes.elbow(self, 2.2)).normalized()
	var flat := Vector3(velocity.x, 0, velocity.z).move_toward(h * 7.4, 40.0 * dt)
	velocity = Vector3(flat.x, velocity.y - 24.0 * dt, flat.z)
	move_and_slide()
	feet += flat.length() * dt * 3.6
	night.sound.hum("feet%d" % get_instance_id(), "n_cr_run", global_position, 0.7, 0.9 + 0.2 * seed_)
	_loop += dt
	if (far < 6.6 and t > 0.15 or t > 1.5) and is_on_floor():
		if far < 11.0 and sees_you(Vector3(0, 1.2, 0)):
			say("n_cr_leap", 0.9, randf_range(0.92, 1.12))
			go("cower")
		else:
			shape(CrumpleSkin.BALL, 0.25)
			bold = 0.6
			go("roll")


func _stop(dt: float, grip: float) -> void:
	var flat := Vector3(velocity.x, 0, velocity.z).move_toward(Vector3.ZERO, grip * dt)
	velocity.x = flat.x
	velocity.z = flat.z


func _drop(dt: float) -> void:
	velocity.y -= 24.0 * dt
	move_and_slide()


## All paper spread, to where your face will be.
func _leap() -> void:
	var a := global_position + Vector3(0, 0.9, 0)
	var b := your_face() + Vector3(0, -0.15, 0)
	var far := Vector2(b.x - a.x, b.z - a.z).length()
	var secs := clampf(far / 14.5, 0.26, 0.80)
	b += Vector3(night.postman.velocity.x, 0, night.postman.velocity.z) * secs * 0.55
	velocity = (b - a) / secs + Vector3(0, 0.5 * 20.0 * secs, 0)
	shape(CrumpleSkin.SPREAD, 0.16)
	flutter = 1.0
	go("leap")


func _fly(dt: float) -> void:
	tear = lerpf(tear, 1.0, 1.0 - exp(-dt * 16.0))
	velocity.y -= 20.0 * dt
	_turn(velocity, dt, 20.0)
	move_and_slide()
	var c := global_position + Vector3(0, 0.9, 0)
	var f := your_face()
	if c.distance_to(f - Vector3(0, 0.3, 0)) < 1.35 and night.postman.alive:
		night.postman.hit(11.0, global_position)
		night.slapped(letter)
		say("n_cr_slap", 1.0, randf_range(0.95, 1.08))
		var back := (c - f) * Vector3(1, 0, 1)
		velocity = back.normalized() * 6.0 + Vector3(0, 3.0, 0)
		shape(CrumpleSkin.HALF, 0.12)
		go("splat")
	elif t > 0.10 and (is_on_floor() or is_on_wall()) or t > 1.4:
		shape(CrumpleSkin.LETTER, 0.10)
		say("n_cr_slap", 0.4, 1.3)
		night.fx.dust(global_position + Vector3(0, 0.1, 0), Vector3.UP, 4, 0.5)
		velocity *= 0.25
		go("splat")


# --- where the paper is ------------------------------------------------------------------------------------------------------------------------------

func _place() -> void:
	var p := global_position
	var ball_ := Transform3D(Basis(spin), p + Vector3(0, R, 0))
	var run := Transform3D(Basis(Vector3.UP, face), p)
	var a := _frame(from, ball_, run)
	var b := _frame(to, ball_, run)
	var u := smoothstep(0.0, 1.0, k)
	frame = Transform3D(Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), u)), a.origin.lerp(b.origin, u))
	if absf(squash) > 0.004:                                # pressed flat for a moment, or stretched
		var s := Basis.from_scale(Vector3(1.0 - squash * 0.5, 1.0 + squash, 1.0 - squash * 0.5))
		frame = Transform3D(s, p) * Transform3D(Basis.IDENTITY, -p) * frame
	if _fade < 1.0:
		frame = frame.scaled_local(Vector3.ONE * maxf(_fade, 0.01))
	middle = frame.origin + (Vector3(0, 0.7, 0) if to == CrumpleSkin.BEAST else Vector3.ZERO)


func _frame(s: int, ball_: Transform3D, run: Transform3D) -> Transform3D:
	match s:
		CrumpleSkin.BALL, CrumpleSkin.HALF:
			return ball_
		CrumpleSkin.BEAST:
			var low := 0.0
			if state == "cower":
				low = -0.30 * smoothstep(0.0, 0.2, t)
			return run * Transform3D(Basis(Vector3.RIGHT, 0.16 * minf(-low * 3.0, 1.0)), Vector3(0, low, 0))
		CrumpleSkin.SPREAD:
			var up := clampf(velocity.y * 0.05, -0.5, 0.5)
			return run * Transform3D(Basis(Vector3.RIGHT, -0.15 - up), Vector3(0, 1.05, 0))
	if state == "dead":
		return _rest
	return run * Transform3D(Basis(Vector3.RIGHT, -PI * 0.5 + 0.03), Vector3(0, 0.06, 0))


func draw(_troupe: NightTroupe) -> void:
	skin.put(frame, from, to, k, feet, letter, flash, tear, flutter)
	if not dead or t < 0.25:
		var size := 1.0 if not dead else 1.0 - t * 4.0
		for s: float in [-1.0, 1.0]:
			var e := skin.eye(s, from, to, k)
			night.bits.put(["cr_eye_a", "cr_eye_b", "cr_eye_c"][(letter + int(s > 0.0) * (1 + letter % 2)) % 3], (frame * e).scaled_local(Vector3.ONE * maxf(size, 0.01) * (0.80 if to == CrumpleSkin.BALL else 1.0)), seed_ + s * 0.2,
				Color.WHITE, flash, 0.0 if state != "splat" else 0.6)
	for q in pinned:
		var x := int(q[0]) % skin.nx
		var y := int(q[0]) / skin.nx
		night.staple(frame * skin.spot(x / float(skin.nx - 1) * 2.0 - 1.0, y / float(skin.ny - 1) * 2.0 - 1.0, from, to, k) * (q[1] as Transform3D))
	if _print:
		night.marks.lay(frame * Transform3D(Basis(Vector3.BACK, 0.25), Vector3(0, 0.1, 0.13)), "rts", 1.9)


func touch(a: Vector3, b: Vector3) -> Dictionary:
	if gone or dead or Geometry3D.get_closest_point_to_segment(middle, a, b).distance_squared_to(middle) > reach * reach:
		return {}
	var inv := frame.affine_inverse()
	var h := skin.hit(inv * a, inv * b, from, to, k)
	if h.is_empty():
		return {}
	var local: Vector3 = h.position
	return {"position": frame * local, "normal": (frame.basis * (h.normal as Vector3)).normalized(), "paint": Color(0.9, 0.88, 0.8, 2.0 / 32.0), "local": local, "part": 0}


func missed_by(a: Vector3, b: Vector3) -> float:
	if dead or gone:
		return INF
	return Geometry3D.get_closest_point_to_segment(middle, a, b).distance_to(middle) - (0.60 if to == CrumpleSkin.BALL else 0.95)


func pin(h: Dictionary, dir: Vector3) -> void:
	if not h.has("local") or pinned.size() > 5:
		return
	var best := 0
	var near := INF
	for i in skin.nx * skin.ny:
		var d := (skin._where(i, from, to, k) - (h.local as Vector3)).length_squared()
		if d < near:
			near = d
			best = i
	pinned.append([best, Transform3D(Basis(Vector3.UP, 0.3 * randf_range(-1, 1)) * Basis(Vector3.BACK, randf() * TAU), Vector3(0, 0, 0.03))])


func felt(much: float, how: String, _at: Vector3, dir: Vector3, _h: Dictionary) -> void:
	var push := dir * Vector3(1, 0.2, 1) * (0.10 if how == "staple" else 0.30) * much
	velocity += push.limit_length(16.0)
	_squash_v += 2.0
	if state == "leap" and how != "staple" or state == "cower" and much > 14.0:
		shape(CrumpleSkin.HALF, 0.08)
		go("splat")


# --- a letter again -------------------------------------------------------------------------------------------------------------------------------------

func fall(how: String, at: Vector3, dir: Vector3) -> void:
	state = "dead"
	t = 0.0
	say("n_cr_flat", 0.8, randf_range(0.95, 1.1))
	night.fx.scraps(middle, Vector3(0, 0.6, 0) + dir * 0.5, 10, [Color("f3ead2"), Color("fffdf2"), Color("d9c79a")], 0.10, 6.0)
	for i in (3 if how == "pop" else 1):                      # what a letter loses on the way
		night.loose.throw(night.cast, "gib_scrap", Transform3D(Basis(spin), middle), dir * 2.0 + Vector3(randf_range(-3, 3), randf_range(3, 6), randf_range(-3, 3)), Vector3(randf_range(-9, 9), randf_range(-9, 9), 5), {"life": 6.0, "bounce": 0.2, "sound": "", "loud": 0.0})
	velocity = velocity * 0.4 + dir * (9.0 if how == "pop" else 2.0)
	velocity.y = 4.6 if how != "stamp" else -1.0
	_drift = randf() * TAU
	_rest = frame
	shape(CrumpleSkin.LETTER, 0.26 if how != "stamp" else 0.07)
	tear = 0.0
	flutter = 0.35
	if how == "stamp":
		_print = true
		night.fx.dust(at, Vector3.UP, 8, 0.6)


## Down it sails, to the left, to the right, and lies there so that you can read it.
func _sail(dt: float) -> void:
	if _stay > 0.0:
		_stay += dt
		flutter = 0.0
		if _stay > 26.0:                                       # somebody has to tidy up in the end
			_fade = clampf(1.0 - (_stay - 26.0) / 1.2, 0.0, 1.0)
			gone = _fade <= 0.0
		return
	var sway := sin(t * 3.3 + _drift)
	var flat := Vector3(velocity.x, 0, velocity.z).move_toward(Vector3.ZERO, 7.0 * dt)
	velocity = Vector3(flat.x, maxf(velocity.y - 15.0 * dt, -1.7 - 0.9 * absf(cos(t * 3.3 + _drift))) if not _print else -14.0, flat.z)
	var aside := Vector3(cos(_drift), 0, sin(_drift))
	global_position += aside * cos(t * 3.3 + _drift) * 1.5 * dt
	move_and_slide()
	var to_you := flat_to_you()
	var yaw := atan2(to_you.x, to_you.z)
	var n := Vector3.UP
	if is_on_floor():
		n = get_floor_normal()
	var lie := Basis(Quaternion(Vector3.UP, n)) * Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -PI * 0.5)
	var roll_ := Basis(aside.cross(Vector3.UP).normalized(), sway * 0.55 * clampf(1.0 - t * 0.0, 0.0, 1.0)) if not is_on_floor() else Basis.IDENTITY
	var goal_ := Transform3D(roll_ * lie, global_position + n * 0.05)
	_rest = _rest.interpolate_with(goal_, 1.0 - exp(-dt * (7.0 if not _print else 40.0)))
	if is_on_floor() and t > 0.5 and _rest.origin.distance_to(goal_.origin) < 0.06:
		_rest = goal_
		_stay = 0.01
		night.foes.lies(self)
	if t > 12.0:
		gone = true
