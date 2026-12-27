class_name Jack
extends NightFoe
## A parcel with an offended present in it. Shut, it is a parcel, and staples do little to cardboard. Then the flaps fly open, a spring
## shoots out with somebody on it, and rubber balls come your way. That is the moment to shoot back.

const W := 2.1                                    ## the box
const LONG := 2.70                                ## how far the spring likes to be out
const RINGS := 11
const RED := Color("e8392e")

var rig := {}
var face := 0.0
var open_ := 0.0                                  ## flaps: 0 shut, 1 wide open
var _open_v := 0.0
var out := 0.0                                    ## the spring: 0 pressed down, 1 out
var tip := Vector3.ZERO                           ## where its upper end is, from the middle of the box, and how fast
var tip_v := Vector3.ZERO
var lean := Vector3.ZERO                          ## where he wants to have it
var look := 0.0
var jaw := 0.0
var arm := 0.0                                    ## the throwing arm: 0 down, 1 far back
var hidden := true                                ## he pretends
var squash := 0.0
var _squash_v := 0.0
var tilt := Vector2.ZERO                          ## the box rocks
var _tilt_v := Vector2.ZERO
var throws := 0
var hops := 0
var _next := 0.0
var _hat := 0.0
var _hat_v := 0.0
var _walls := 0.0                                 ## 1: fallen open
var _walls_v := 0.0
var _fly := Vector3.ZERO                          ## the head, once it has flown off
var _aim := Vector3.ZERO
var _peek := 0.0


func setup(owner_: Night, at: Vector3, more := {}) -> void:
	super.setup(owner_, at, more)
	kind = "jack"
	most = 130.0
	hp = most
	reach = 2.2
	worth = 2.0
	rig = night.rig("jack")
	face = more.get("yaw", 0.0) + PI                    # marks look along -z, he looks along +z
	look = face
	hidden = more.get("hidden", true)
	velocity = more.get("push", Vector3.ZERO)
	var c := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = 0.98
	c.shape = s
	c.position.y = 1.0
	add_child(c)
	go("sit")


func think(dt: float) -> void:
	var d := flat_to_you()
	var far := d.length()
	var to_you := atan2(d.x, d.z)
	_squash_v += (-squash * 420.0 - _squash_v * 20.0) * minf(dt, 0.025)
	squash = clampf(squash + _squash_v * minf(dt, 0.025), -0.4, 0.4)
	_tilt_v += (-tilt * 190.0 - _tilt_v * 9.0) * minf(dt, 0.025)
	tilt += _tilt_v * minf(dt, 0.025)
	arm = move_toward(arm, 0.0, dt * 9.0) if state != "wind" else arm
	jaw = move_toward(jaw, 0.0, dt * 3.0)
	match state:
		"sit":                                                    # a parcel like any other. Almost
			_ground(dt)
			_peek = move_toward(_peek, 1.0 if far < 17.0 and fmod(age + seed_ * 5.0, 4.4) < 2.1 else 0.0, dt * 7.0)
			if fmod(age + seed_ * 7.0, 3.4) < dt and far < 16.0:
				_tilt_v += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * 1.6
				say("n_jk_rattle", 0.45, randf_range(0.9, 1.1))
			if (far < 10.5 or not hidden and far < 24.0) and sees_you():
				go("wait")
		"wait":                                                   # it shakes: get ready
			_ground(dt)
			tilt += Vector2(sin(t * 47.0), cos(t * 41.0)) * 0.018 * minf(t * 5.0, 1.0)
			if t < dt * 1.5:
				say("n_jk_rattle", 0.9, 1.0)
			face = lerp_angle(face, to_you, 1.0 - exp(-dt * 6.0))
			if t > 0.42:
				_pop()
		"out":
			_ground(dt)
			look = lerp_angle(look, to_you, 1.0 - exp(-dt * 7.0))
			lean = Vector3(sin(age * 1.7) * 0.16, 0, cos(age * 1.3) * 0.12)
			_next -= dt
			mutter("n_jk_mutter", dt, 2.6)
			if _next < 0.0:
				if throws > 0 and sees_you(Vector3(0, 3.4, 0)):
					go("wind")
				elif t > 1.2:
					go("shut")
					say("n_jk_in", 0.9)
		"wind":
			_ground(dt)
			look = lerp_angle(look, to_you, 1.0 - exp(-dt * 10.0))
			arm = smoothstep(0.0, 0.36, t)
			lean = Vector3(sin(look), 0, cos(look)) * -0.55 * arm
			jaw = arm * 0.7
			if t > 0.42:
				_throw()
		"shut":
			_ground(dt)
			lean = Vector3.ZERO
			if t > 0.45:
				hops = randi_range(2, 4)
				_aim = night.ways.spot_near(you(), 7.0, 13.0, your_face())
				go("land")
		"crouch":                                                 # he gathers strength under the lid
			_ground(dt)
			squash = -0.24 * smoothstep(0.0, 0.20, t)
			_squash_v = 0.0
			face = lerp_angle(face, atan2(_aim.x - global_position.x, _aim.z - global_position.z), 1.0 - exp(-dt * 12.0))
			if t > 0.22:
				_hop()
		"fly":
			velocity.y -= 25.0 * dt
			var fell := velocity.y
			move_and_slide()
			if is_on_wall():
				velocity.x *= 0.5
				velocity.z *= 0.5
			if is_on_floor() and t > 0.08:
				_squash_v -= 4.4
				_tilt_v += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * 2.4
				velocity = Vector3.ZERO
				say("n_jk_land", 0.9, randf_range(0.92, 1.08))
				night.fx.dust(global_position + Vector3(0, 0.1, 0), Vector3.UP * 0.4, 7, 0.7)
				night.near_shake(global_position, 0.30, 12.0)
				if fell < -3.0 and you().distance_to(global_position) < 1.9:
					night.postman.hit(16.0, global_position)
				go("land")
		"land":
			_ground(dt)
			if t > 0.20:
				hops -= 1
				if hops <= 0 or global_position.distance_to(_aim) < 2.0:
					if sees_you() and far < 22.0:
						go("wait")
					else:
						_aim = night.ways.spot_near(you(), 6.0, 12.0, your_face())
						hops = 2
						go("crouch")
				else:
					go("crouch")
		"dead": _burst(dt)
	_spring(dt)
	_place()


## He comes flying, as if somebody had thrown him.
func turn_up(at: Vector3) -> void:
	super.turn_up(at + Vector3(0, 7.0, 0))
	hops = 1
	_aim = at
	go("fly")


func _ground(dt: float) -> void:
	velocity = Vector3(move_toward(velocity.x, 0.0, 40.0 * dt), velocity.y - 25.0 * dt, move_toward(velocity.z, 0.0, 40.0 * dt))
	move_and_slide()


func _pop() -> void:
	hidden = false
	_open_v = 26.0
	out = 1.0
	tip_v = Vector3(0, 21.0, 0)
	throws = randi_range(2, 3)
	_next = 0.42
	_squash_v -= 3.0
	say("n_jk_out", 1.0, randf_range(0.95, 1.06))
	night.fx.confetti(global_position + Vector3(0, W, 0), Vector3.UP, 16, 9.0, 0.6)
	look = atan2(flat_to_you().x, flat_to_you().z)
	go("out")


func _throw() -> void:
	throws -= 1
	arm = 0.0
	_next = 0.62
	var hand := middle + Vector3(0, 0.7, 0) + Vector3(sin(look), 0, cos(look)) * 0.6
	var to := your_face() - Vector3(0, 0.9, 0)
	var flat := Vector2(to.x - hand.x, to.z - hand.z).length()
	var secs := clampf(flat / 17.0, 0.35, 1.3)
	to += Vector3(night.postman.velocity.x, 0, night.postman.velocity.z) * secs * randf_range(0.2, 0.7)
	var v := (to - hand) / secs + Vector3(0, 0.5 * 15.0 * secs, 0)
	night.shots.throw("jk_ball", hand, v, {"r": 0.36, "harm": 13.0, "fall": 15.0, "bounces": 3, "life": 3.6, "w": Vector3(randf_range(-12, 12), 8, randf_range(-12, 12))})
	tip_v += Vector3(sin(look), 0.1, cos(look)) * 7.0
	jaw = 1.0
	say("n_jk_throw", 0.9, randf_range(0.93, 1.08))
	go("out")


func _hop() -> void:
	var here := global_position
	var h := heading(_aim, 1.0, 1.0)
	var step := clampf(here.distance_to(_aim), 1.5, 4.2)
	var v := h * step / 0.62
	velocity = Vector3(v.x, 7.8, v.z)
	_squash_v += 5.0
	_tilt_v += Vector2(-1.2, randf_range(-0.6, 0.6))
	say("n_jk_hop", 0.8, randf_range(0.92, 1.1))
	go("fly")


## The spring with somebody on it: what is above swings, bobs and hangs behind.
func _spring(dt: float) -> void:
	var up := state in ["out", "wind"]
	var open_to := 1.0 if up or state == "dead" else 0.0
	_open_v += ((open_to - open_) * 260.0 - _open_v * (13.0 if up else 26.0)) * minf(dt, 0.025)
	open_ = open_ + _open_v * minf(dt, 0.025)
	if not up and open_ < 0.0:
		open_ = 0.0
		_open_v = maxf(-_open_v * 0.2, 0.0)
	var rest := Vector3(lean.x, LONG if up else 0.10, lean.z)
	var stiff := 150.0 if up else 420.0
	var n := clampi(ceili(dt / 0.012), 1, 4)
	for i in n:
		var h := minf(dt, 0.05) / n
		tip_v += ((rest - tip) * stiff - tip_v * (4.6 if up else 30.0)) * h
		tip += tip_v * h
	tip.y = maxf(tip.y, 0.05)
	_hat_v += (-_hat * 240.0 - _hat_v * 9.0 - tip_v.y * 6.0) * minf(dt, 0.025)
	_hat = clampf(_hat + _hat_v * minf(dt, 0.025), -0.05, 0.5)


func _place() -> void:
	var size := Basis.from_scale(Vector3(1.0 - squash * 0.4, 1.0 + squash, 1.0 - squash * 0.4))
	var box := Transform3D(Basis(Vector3.UP, face) * Basis(Vector3.RIGHT, tilt.x) * Basis(Vector3.BACK, tilt.y) * size, global_position)
	var hw := W * 0.5
	var fall := _walls * PI * 0.5
	part("jk_floor", box)
	var i := 0
	for q: Array in [["jk_front", 0.0], ["jk_side_l", PI * 0.5], ["jk_back", PI], ["jk_side_r", -PI * 0.5]]:
		var w := box * Transform3D(Basis(Vector3.UP, q[1]), Vector3.ZERO) * Transform3D(Basis(Vector3.RIGHT, fall), Vector3(0, 0.03, hw))
		part(q[0], w)
		if i == 0 and open_ < 0.08 and state != "dead" and night.cast.has("jk_peep"):      # through a tear in the board somebody looks at you
			part("jk_peep", w * Transform3D(Basis.IDENTITY, _r("peep.at", Vector3(0.45, 1.21, -0.17))), Color.WHITE, 1.0 - _peek)
		var angle := deg_to_rad(222.0 if i % 2 == 0 else 206.0) * open_ * (1.0 - _walls) - (0.0 if i % 2 == 0 else 0.03)      # they hang down outside
		var f := w * Transform3D(Basis(Vector3.RIGHT, clampf(angle, -0.05, 4.15)), _r("flap_long", Vector3(0, W, 0.0)) if i % 2 == 0 else _r("flap_short", Vector3(0, W, -0.01)))
		part("jk_flap_long" if i % 2 == 0 else "jk_flap_short", f)
		i += 1
	middle = global_position + Vector3(0, W * 0.5, 0)
	reach = 2.1
	if state == "dead" and _walls > 0.0 and _fly == Vector3.ZERO:
		return
	if open_ < 0.08 and state != "dead":
		return
	# him
	var foot := Vector3(0, 0.12, 0)
	var top := foot + tip if state != "dead" else _fly
	var base := box * foot if state != "dead" else global_position + _fly - tip
	var end := global_position + Basis.IDENTITY * top
	var ctrl := base + (box.basis.y.normalized()) * maxf(tip.y * 0.55, 0.05)
	if state != "dead" or _walls < 1.0 or true:
		# one winding each, strung so far apart that their ends meet
		var climb := (base.distance_to(end) * 2.0 + base.distance_to(ctrl) + ctrl.distance_to(end)) / 3.0 / RINGS / night.number("jack", "spring.pitch", 0.24)
		for r in RINGS:
			var u := (r + 0.5) / RINGS
			var p := base.lerp(ctrl, u).lerp(ctrl.lerp(end, u), u)
			var tan_ := (ctrl.lerp(end, u) - base.lerp(ctrl, u)).normalized()
			var turn := Basis(Quaternion(Vector3.UP, tan_)) if tan_.y > -0.98 else Basis.IDENTITY
			part("jk_ring", Transform3D(turn * Basis.from_scale(Vector3(1.0, maxf(climb, 0.12), 1.0)), p))
	var up := (end - ctrl).normalized() if end.distance_to(ctrl) > 0.02 else Vector3.UP
	up = up.slerp(Vector3.UP, 0.35)
	var b := Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, look)
	var body := Transform3D(b, end)
	part("jk_body", body)
	var nod := Basis(Vector3.RIGHT, clampf(-tip_v.y * 0.03, -0.5, 0.5) + 0.10 * sin(age * 5.0) - 0.35 * arm)
	var head := body * Transform3D(nod * Basis(Vector3.BACK, 0.12 * sin(age * 2.3)), _r("body.neck", Vector3(0, 0.80, 0.01)))
	part("jk_head", head, Color.WHITE, 0.0 if state != "dead" else 0.4)
	part("jk_jaw", head * Transform3D(Basis(Vector3.RIGHT, 0.55 * jaw + 0.10 * absf(sin(age * 9.0)) * jaw), _r("head.jaw", Vector3(0, 0.28, -0.08))))
	part("jk_hat", head * Transform3D(Basis(Vector3.BACK, -0.14 + _hat * 0.5), _r("head.hat", Vector3(-0.05, 0.90, -0.02)) + Vector3(0, _hat, 0)))
	# arms: the left flaps about, the right throws
	var flail := clampf(tip_v.length() * 0.05, 0.0, 1.0)
	for s: float in [1.0, -1.0]:
		var left := s > 0.0
		var sh := _r("body.shoulder_l", Vector3(0.41, 0.59, -0.01))
		sh.x = absf(sh.x) * s
		var swing := 0.5 + 0.35 * sin(age * 6.0 + s) + 1.1 * flail if left else lerpf(0.35 + 0.3 * sin(age * 5.0), 2.9, arm) + flail * 0.4
		var a := body * Transform3D(Basis(Vector3.BACK, s * (0.35 + 0.5 * flail)) * Basis(Vector3.RIGHT, -swing if not left else -swing * 0.6), sh)
		var side := "_l" if left else "_r"
		part(_id("jk_arm", side), a)
		var e := a * Transform3D(Basis(Vector3.RIGHT, -0.5 - 1.1 * arm * float(not left)), Vector3(0, -night.number("jack", "arm.length", 0.51), 0))
		part(_id("jk_fore", side), e)
		var hand := e * Transform3D(Basis.IDENTITY, Vector3(0, -night.number("jack", "fore.length", 0.49), 0))
		part(_id("jk_hand", side), hand)
		if not left and arm > 0.05:
			part("jk_ball", hand * Transform3D(Basis.IDENTITY, _r("hand.ball", Vector3(0, -0.25, -0.41))))
	middle = global_position + Vector3(0, W * 0.5, 0) if state != "dead" else end
	if state != "dead":
		middle = (global_position + Vector3(0, W * 0.5, 0)).lerp(end + Vector3(0, 0.6, 0), 0.62)
		reach = 3.1


func _id(a: String, side: String) -> String:
	return a + side if night.cast.has(a + side) else a


func _r(what: String, fallback: Vector3) -> Vector3:
	return night.joint("jack", what, fallback)


func soft() -> Vector3:
	return global_position + tip + Vector3(0, 1.35, 0) if is_out() else global_position + Vector3(0, W * 0.5, 0)


func is_out() -> bool:
	return state in ["out", "wind"]


func missed_by(a: Vector3, b: Vector3) -> float:
	if dead or gone or not is_out():
		return INF
	var c := global_position + tip + Vector3(0, 1.1, 0)
	return Geometry3D.get_closest_point_to_segment(c, a, b).distance_to(c) - 0.75


func weak(h: Dictionary, how: String) -> float:
	if h.has("part") and h.part < parts.size():
		var id: String = parts[h.part][0]
		if id in ["jk_head", "jk_jaw", "jk_hat"]:
			return 1.8
		if id == "jk_ring":
			return 0.6
		if id.begins_with("jk_body") or id.begins_with("jk_arm") or id.begins_with("jk_fore") or id.begins_with("jk_hand"):
			return 1.0
	if how == "press" or how == "lorry":
		return 3.0
	return 0.12 if not is_out() else 0.25


func felt(much: float, how: String, _at: Vector3, dir: Vector3, _h: Dictionary) -> void:
	tip_v += dir * clampf(much * 0.28, 0.5, 13.0)
	_tilt_v += Vector2(dir.z, -dir.x) * clampf(much * 0.05, 0.1, 3.0)
	if state == "sit":
		hidden = false
		go("wait")
	if how == "stamp" and is_out():
		say("n_jk_in", 0.8)
		go("shut")


func fall(_how: String, _at: Vector3, dir: Vector3) -> void:
	state = "dead"
	t = 0.0
	_fly = tip + Vector3(0, 0.12, 0)
	tip_v = dir * 2.0 + Vector3(0, 10.5, 0)
	say("n_jk_dead", 1.0)
	var top := global_position + _fly + Vector3(0, 1.0, 0)
	night.fx.confetti(top, Vector3.UP, 60, 13.0, 1.0)
	night.fx.scraps(global_position + Vector3(0, 1.2, 0), Vector3.UP, 14, [Color("c49c56"), Color("e9cfa0"), RED], 0.16, 9.0)
	night.fx.ring(global_position + Vector3(0, 1.0, 0), Vector3.UP, 3.2, Color("ffd76a"))
	collision_mask = 0


## The spring runs wild and takes him along; what is left is a box, unfolded.
func _burst(dt: float) -> void:
	velocity = Vector3.ZERO
	_walls_v += (7.5 * (0.12 + _walls)) * dt if _walls < 1.0 else 0.0      # flat after a good second, when one hears it fall
	_walls += _walls_v * dt
	if _walls > 1.0:
		_walls = 1.0 - (_walls - 1.0) * 0.3
		if _walls_v > 1.2:
			night.fx.dust(global_position + Vector3(0, 0.1, 0), Vector3.UP * 0.3, 10, 0.9)
			night.near_shake(global_position, 0.25, 14.0)
		_walls_v = -_walls_v * 0.28 if _walls_v > 1.2 else 0.0
	if _fly != Vector3.ZERO:
		tip_v.y -= 9.0 * dt
		_fly += tip_v * dt
		look += dt * 14.0
		tip = Vector3(sin(age * 23.0) * 0.3, 1.5 + 0.7 * sin(age * 31.0), cos(age * 19.0) * 0.3)
		if randf() < dt * 60.0:
			night.fx.confetti(global_position + _fly, Vector3.UP, 2, 4.0, 1.0)
		if t > 0.62:
			var p := global_position + _fly + Vector3(0, 0.6, 0)
			night.fx.confetti(p, Vector3.UP, 70, 12.0, 1.2)
			night.fx.flash(p, 2.4, Color("ffd76a"), 0.10)
			night.sound.at("n_pop_a", p, 0.7, 1.35)
			night.loose.throw(night.cast, "jk_hat", Transform3D(Basis.IDENTITY, p), Vector3(randf_range(-3, 3), 5, randf_range(-3, 3)), Vector3(3, 7, 2), {"life": 9.0, "sound": "n_hit_card_a"})
			night.loose.throw(night.cast, "jk_head", Transform3D(Basis(Vector3.UP, look), p), Vector3(randf_range(-3, 3), 3, randf_range(-3, 3)), Vector3(6, 2, 5), {"life": 6.0, "bounce": 0.5, "sound": "n_hit_wood"})
			for i in 3:
				night.loose.throw(night.cast, "gib_spring", Transform3D(Basis.IDENTITY, p), Vector3(randf_range(-6, 6), randf_range(2, 7), randf_range(-6, 6)), Vector3(randf_range(-9, 9), 5, 7), {"life": 5.0, "bounce": 0.6, "sound": "n_hit_tin_a", "loud": 0.25})
			_fly = Vector3.ZERO
	if t > 9.0:
		gone = true
