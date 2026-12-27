class_name Inspector
extends NightFoe
## The big one: a barcode scanner on four folding rulers. It arrives as a flat parcel, breaks its seal and unfolds with a great clatter.
## Then it inspects: a red line sweeps round, and if it finds you in the open there is a beep, and price tags. Its eye is what it sees
## with and what it can be hurt in; after a sweep it is hot and stays open.

const LEGS := 4
const RULES := 5

var rig := {}
var K := 1.0                                      ## its size: the one in the tower is the little sister
var LIMB := 1.52                                  ## one rule, pivot to pivot
var GAP := 0.08                                   ## neighbours lie beside each other
var FOOT := 0.32
var hips: Array[Vector3] = [Vector3(1.84, 0.4, 1.0), Vector3(-1.84, 0.4, 1.0), Vector3(-1.84, 0.4, -1.0), Vector3(1.84, 0.4, -1.0)]
var turns: Array[float] = [0.0, 0.0, PI, PI]      ## how the leg is screwed on
var folds: Array[float] = [-1.0, 1.0, -1.0, 1.0]  ## which way its first rule points when it is folded
var stand := 5.44                                 ## how high it carries its body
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
var _tagged := 0
var _beacon := 0.0
var _paper := 0.0                                 ## how much of the receipt hangs out
var _orbit := 1.0
var _called := false
var _stomp := -1
var _drop := 0.0
var small := false                                ## the one in the last fight is no boss any more
var _fold := 0.0
var _sealed := true
var _stamp := 0.0                                 ## the stamp on its back: 1 up in the air
var _lean := 0.28                                 ## how far the neck leans forward
var home := Vector3.ZERO


func setup(owner_: Night, at: Vector3, more := {}) -> void:
	super.setup(owner_, at, more)
	kind = "inspector"
	small = more.get("small", false)
	most = 580.0 if small else 1400.0
	hp = most
	reach = 8.5
	worth = 6.0
	rig = night.rig("inspector")
	K = 0.76 if small else 1.0
	LIMB = night.number("inspector", "rule.length", LIMB) * K
	GAP = night.number("inspector", "rule.step", GAP) * K
	FOOT = night.number("inspector", "foot.length", FOOT) * K
	stand = night.number("inspector", "stand", stand) * K
	var list_: Array = rig.get("hips", [])
	for i in LEGS:
		if i < list_.size():
			hips[i] = HandKit.v(list_[i].at, float(night.cast.kit.data.get("scale", 0.4)))
			turns[i] = deg_to_rad(float(list_[i].turn))
			folds[i] = float(list_[i].fold)
		hips[i] *= K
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


## A place on it, in its own measure.
func _j(what: String, otherwise: Vector3) -> Vector3:
	return night.joint("inspector", what, otherwise) * K


## Where a foot is while the leg lies folded along its side: then the first rule and the last point the same way.
func _fold_foot(i: int) -> Vector3:
	var base := body * Transform3D(Basis(Vector3.UP, turns[i]), hips[i])
	return base * _j("hip.pivot", Vector3(0, 0, 0.17)) + base.basis.x.normalized() * folds[i] * LIMB - Vector3(0, FOOT, 0)


func _rest_foot(i: int) -> Vector3:
	var h := hips[i]
	var out := Vector3(signf(h.x) * 3.9, 0, signf(h.z) * 3.2) * K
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
			lids = 1.0
			if body.origin.y < home.y + 0.14 * K:
				body.origin.y = home.y + 0.14 * K
				velocity = Vector3.ZERO
				say("n_sign", 0.0)
				say("n_sn_fall", 0.9, 0.62)
				say("n_hit_card_a", 1.0, 0.4)
				night.near_shake(home, 1.0, 40.0)
				night.fx.dust(home + Vector3(0, 0.3, 0), Vector3.UP * 0.5, 26, 2.0, Color("d6bb94"), 7.0)
				night.scenery_shock(home, 22.0, 2.5)
				go("parcel")
			for i in LEGS:
				feet[i] = _fold_foot(i)
		"parcel":
			_wobble_v += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * dt * 34.0 * smoothstep(0.5, 1.2, t)
			for i in LEGS:
				feet[i] = _fold_foot(i)
			if t > 1.25:
				_sealed = false
				say("n_in_unfold", 1.0)
				var seal := body * _j("fold.seal", Vector3(0, 0.4, 1.57))
				night.fx.scraps(seal, body.basis.z, 22, [Color("b8232a"), Color("e8392e")], 0.14, 10.0)
				night.sound.at("n_hit_wood", seal, 0.9, 0.7)
				for side: float in [1.0, -1.0]:
					night.loose.throw(night.cast, "in_seal_a" if side > 0.0 else "in_seal_b", Transform3D(body.basis.orthonormalized().scaled_local(Vector3.ONE * K), seal), body.basis * Vector3(3.5 * side, 6.0, 5.0), Vector3(4 * side, 2, 6 * side), {"life": 9.0, "sound": "n_hit_wood"})
				go("unfold")
		"unfold":                                            # clack, clack, clack: leg after leg, then up it goes
			unfold = smoothstep(0.62, 1.80, t)
			body.origin.y = home.y + lerpf(0.14 * K, stand, _back(unfold) if unfold < 1.0 else 1.0)
			for i in LEGS:
				var u := clampf((t - 0.20 * i) / 0.62, 0.0, 1.0)
				var goal := _rest_foot(i)
				feet[i] = _fold_foot(i).lerp(goal, _back(u)) + Vector3(0, 1.6 * K * sin(u * PI), 0)
				if u >= 1.0 and _step[i] > -1.5:
					_step[i] = -2.0
					say("n_in_step", 0.9)
					night.near_shake(goal, 0.4, 22.0)
					night.fx.dust(goal, Vector3.UP * 0.3, 5, 0.8)
			lids = 1.0
			if t > 1.95:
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
				_tags = 3 if small else 5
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
	return _head() * _j("eye.at", Vector3(0, 0.52, 0.69))


func soft() -> Vector3:
	return eye_at()


## Neck and head: folded, the neck lies down flat and the head stays level on it.
func _neck() -> Transform3D:
	var up := unfold
	return body * Transform3D(Basis(Vector3.UP, head_yaw * 0.55 * up) * Basis(Vector3.RIGHT, lerpf(-PI * 0.5, _lean, up)), _j("neck.at", Vector3(0, 0.32, 0.62)))


func _head() -> Transform3D:
	var up := unfold
	return _neck() * Transform3D(Basis(Vector3.UP, head_yaw * 0.45 * up) * Basis(Vector3.RIGHT, lerpf(PI * 0.5, head_pitch - _lean - 0.10 * _kick, up)), Vector3(0, night.number("inspector", "neck.length", 0.8) * K, 0))


func _tag() -> void:
	var g := body * (_j("gun.at", Vector3(1.3, 0.41, 1.0)) + _j("gun.muzzle", Vector3(0, 0, 0.78)))
	var to := (your_face() - Vector3(0, 0.6, 0) + Vector3(night.postman.velocity.x, 0, night.postman.velocity.z) * 0.22 - g).normalized()
	to = (to + NightFx.new_dir() * 0.045).normalized()
	night.shots.throw("in_tag", g + to * 0.8, to * 25.0, {"r": 0.30, "harm": 7.0, "life": 3.0, "follow": 0.8, "along": true, "trail": Color("ff6a5a")})
	night.fx.flash(g + to * 0.7, 0.9, Color("ff8a70"), 0.06)
	_kick = 1.0
	_tagged += 1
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
	middle = body.origin + Vector3(0, 0.9 * K, 0)
	var u := unfold
	_lean = lerpf(_lean, {"aim": 0.62, "scan": 0.62, "hot": 0.95, "shoot": 0.40}.get(state, 0.28), 1.0 - exp(-dt * 5.0))
	_put("in_body", body)
	_put("in_neck", _neck())
	var h := _head()
	_put("in_head", h)
	var out := maxf(1.0 - clampf(heat + 0.35, 0.0, 1.0), smoothstep(0.55, 0.95, lids)) if not dead else 1.0      # behind shut lids nothing glows
	var eye := _j("eye.at", Vector3(0, 0.52, 0.69))
	_put("in_eye", h * Transform3D(Basis.IDENTITY, eye), out)
	var wide := deg_to_rad(float((rig.get("lids", {}) as Dictionary).get("open", 58.0))) * (1.0 - lids)
	_put("in_lid_top", h * Transform3D(Basis(Vector3.RIGHT, -wide), eye))
	_put("in_lid_low", h * Transform3D(Basis(Vector3.RIGHT, wide), eye))
	_put("in_beacon", h * Transform3D(Basis(Vector3.UP, _beacon), _j("fold.beacon", Vector3(0.45, 0.58, 0.22)).lerp(_j("beacon.at", Vector3(0.45, 0.90, 0.22)), u)), 0.0 if not dead and u > 0.5 else 1.0)
	_put("in_cord", h * Transform3D(Basis(Vector3.BACK, -deg_to_rad(82.0) * (1.0 - u)) * Basis(Vector3.RIGHT, 0.10 * sin(age * 3.0)), _j("cord.at", Vector3(0, 0.52, -0.2))))
	_reel = lerpf(_reel, float(_tagged), 1.0 - exp(-dt * 14.0))
	_put("in_reel", body * Transform3D(Basis(Vector3.RIGHT, _reel * 0.9), _j("reel.at", Vector3(1.98, 0.57, -0.06))))
	_put("in_gun", body * Transform3D(Basis(Vector3.RIGHT, (0.20 + head_pitch * 0.6) * u), _j("fold.gun", Vector3(1.3, 0.41, 0.16)).lerp(_j("gun.at", Vector3(1.3, 0.41, 1.0)), u) + Vector3(0, 0, -0.22 * _kick * K)))
	# a stamp on its back: up it goes when it looks, down it comes when it has found something
	var up := 1.0 if state in ["aim", "scan"] else 0.0
	_stamp = move_toward(_stamp, up, dt * (4.0 if up > 0.0 else 14.0))
	_put("in_stamp", body * Transform3D(Basis(Vector3.RIGHT, -deg_to_rad(float((rig.get("stamp", {}) as Dictionary).get("open", 75.0))) * _stamp * u), _j("stamp.at", Vector3(-1.28, 1.10, -0.58))))
	var dial: Dictionary = rig.get("needle", {})
	var mood := clampf(1.0 - hp / most + 0.04 * sin(age * 7.0) + (0.25 if state in ["shoot", "stomp"] else 0.0), 0.0, 1.0) if u > 0.5 else 0.0      # hm. tsk. oh no
	_put("in_needle", body * Transform3D(Basis(Vector3.BACK, -deg_to_rad(lerpf(dial.get("from", -120.0), dial.get("to", 120.0), mood))), _j("needle.at", Vector3(-1.3, 0.53, 1.0))))
	if _sealed:
		_put("in_tape", body)
		_put("in_seal", body * Transform3D(Basis.IDENTITY, _j("fold.seal", Vector3(0, 0.4, 1.57))))
	# the receipt gets longer with everything it finds
	_paper = lerpf(_paper, (1.5 + 2.5 * (1.0 - hp / most) + (7.0 if dead else 0.0)) * u + (6.0 if dead else 0.0) * (1.0 - u), 1.0 - exp(-dt * 1.6))
	var at := body * Transform3D(Basis(Vector3.UP, PI), _j("receipt.at", Vector3(0, 0.42, -1.09)))
	var long := night.number("inspector", "receipt.length", 0.54) * K
	for i in ceili(_paper):
		if i > 0:
			at = at * Transform3D(Basis(Vector3.RIGHT, 0.16 * sin(age * 1.9 + i * 0.7) + 0.14 * (1.0 if i % 2 else -1.0)), Vector3(0, -long, 0))
		if at.origin.y < home.y + 0.1:
			break
		_put("in_void" if dead and i == ceili(_paper) - 1 else "in_receipt", at)      # the last word on the matter
	for i in LEGS:
		_leg(i)
	if beam > 0.02:
		var e := eye_at()
		var f := Vector3(sin(beam_yaw), 0, cos(beam_yaw))
		night.scan(e, Vector3(f.z, 0, -f.x), (f + Vector3(0, -0.55, 0)).normalized(), beam)
	if heat > 0.05 and not dead:
		night.lamp(eye_at() + h.basis.z.normalized() * 0.5, Color(1.0, 0.10, 0.06) * (0.6 + 1.8 * heat), 3.4)


func _put(id: String, at: Transform3D, dark := 0.0) -> void:
	part(id, at if K == 1.0 else at.scaled_local(Vector3.ONE * K), Color.WHITE, 0.0, dark)


## Five rules between hip and foot, folded like a carpenter's: five at +b, -b, +b, -b, +b to a line of their own, which ends beside the
## line from hip to foot. Drawn up to the length of one rule it is the folded leg.
func _leg(i: int) -> void:
	var base := body * Transform3D(Basis(Vector3.UP, turns[i]), hips[i])
	var foot := feet[i]
	var h := (foot - base.origin) * Vector3(1, 0, 1)
	h = h.normalized() if h.length() > 0.01 else base.basis.x.normalized() * folds[i]
	var n := Vector3.UP.cross(h).normalized()
	if n.dot(-base.basis.z) < 0.0:
		n = -n
	var flat := Basis(n.cross(Vector3.UP), Vector3.UP, -n)
	var hip := Transform3D(flat, base.origin)
	_put("in_hip", hip)
	var from := hip * _j("hip.pivot", Vector3(0, 0, 0.17))
	var ankle := foot + Vector3(0, FOOT, 0)
	ankle -= n * (ankle - from).dot(n)                       # it stays in the plane of the leg
	var to := ankle - from
	var q := clampf(to.length() / LIMB, 1.0, RULES)
	var half := acos(clampf(sqrt((q * q - 1.0) / 24.0), 0.0, 1.0))
	var off := atan(tan(minf(half, 1.5706)) / 5.0)
	var u := to.normalized() if to.length() > 0.01 else Vector3.DOWN
	var side := 1.0 if u.cross(h).dot(n) > 0.0 else -1.0
	var p := from
	for k in RULES:
		var d := u.rotated(n, side * ((half if k % 2 == 0 else -half) - off))
		_put("in_rule_a" if k % 2 == 0 else "in_rule_b", Transform3D(Basis(n.cross(-d), -d, -n), p - n * GAP * k))
		p += d * LIMB
	var lies := clampf(1.0 - (foot.distance_to(_fold_foot(i))) / (0.8 * K), 0.0, 1.0) if unfold < 1.0 or dead else 0.0
	_put("in_foot", Transform3D(flat * Basis(Vector3.BACK, PI * 0.5 * folds[i] * (1.0 if turns[i] == 0.0 else 1.0) * lies), p - n * GAP * 4.0))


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
		"in_rule_a", "in_rule_b", "in_foot", "in_hip", "in_neck", "in_cord":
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
	for i in 6:
		night.loose.throw(night.cast, "gib_screw" if i % 3 else "gib_spring", Transform3D(Basis.IDENTITY, middle), Vector3(randf_range(-6, 6), randf_range(3, 10), randf_range(-6, 6)), Vector3(randf_range(-12, 12), 6, 9), {"life": 7.0, "bounce": 0.55, "sound": "n_hit_tin_a", "loud": 0.3})


## It folds up, leg by leg, comes down, and prints what it thinks of all this.
func _fold_up(dt: float) -> void:
	lids = move_toward(lids, 1.0, dt * 0.8)
	heat = move_toward(heat, 0.0, dt * 1.2)
	_body_v = Vector3.ZERO
	var floor_ := home.y
	for i in LEGS:
		var u := clampf((t - 0.18 - 0.26 * i) / 0.55, 0.0, 1.0)
		if u > 0.0:
			feet[i] = feet[i].lerp(_fold_foot(i), 1.0 - exp(-dt * lerpf(4.0, 22.0, u)))
			if u >= 1.0 and _step[i] != -9.0:
				_step[i] = -9.0
				night.sound.at("n_in_step", body * hips[i], 0.7, 1.3)
	unfold = 1.0 - smoothstep(0.7, 1.5, t)
	_wobble_v += Vector2(sin(t * 9.0), cos(t * 7.0)) * dt * 7.0 * (1.0 - clampf(t / 1.5, 0.0, 1.0))
	_drop += 20.0 * dt * clampf((t - 0.25) / 1.25, 0.0, 1.0)               # it lands when one hears the eye fall: after a second and a half
	body.origin.y = maxf(body.origin.y - _drop * dt, floor_ + 0.14 * K)
	if body.origin.y <= floor_ + 0.141 * K and _fold == 0.0:
		_fold = 0.01
		_thud(Vector3(body.origin.x, floor_, body.origin.z), 1.0)
		night.scenery_shock(body.origin, 24.0, 2.0)
		night.fx.confetti(body.origin + Vector3(0, 1.0, 0), Vector3.UP, 130, 17.0, 0.9)
		night.fx.dust(body.origin, Vector3.UP * 0.4, 24, 1.8, Color("d6bb94"), 7.0)
		say_at("n_in_print", body.origin, 1.0)
	if _fold > 0.0:
		_fold += dt
	if _fold > 0.0 and _fold < 2.6 and fmod(_fold, 0.09) < dt:
		night.fx.put(NightFx.SCRAP, body * _j("receipt.at", Vector3(0, 0.42, -1.09)), body.basis * Vector3(randf_range(-1, 1), 3.0, -4.0), 0.10, 5.0, Color("fbfaf5"), 0.0, 7.0, 2.0, randf_range(-8, 8), floor_)
