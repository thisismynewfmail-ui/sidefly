class_name NightScenery
extends Node3D
## Everything in a place that moves by itself, and what it does when somebody shoots at it. A place lists it in AMBIENT
## (art/night_a.py ... night_d.py, docs/NIGHT.md "What moves by itself"); no script has to know about any of it.

const NEAR := 95.0                              ## farther away nobody moves

class Thing:
	var d := {}
	var how := "still"
	var id := ""
	var at := Vector3.ZERO
	var turn := Basis.IDENTITY
	var size := 1.0
	var tint := Color.WHITE
	var seed_ := 0.0
	var phase := 0.0
	var axis := Vector3.UP
	var amount := 0.0
	var period := 3.0
	var speed := 1.0
	var shot := ""
	var t := 0.0
	var a := Vector2.ZERO                       ## how far it hangs aside, and how fast that changes
	var v := Vector2.ZERO
	var spin := 0.0
	var gone := -1.0                            ## seconds since it burst, fell or went out
	var fall := Vector3.ZERO
	var fall_v := Vector3.ZERO
	var tumble := Vector3.ZERO
	var path := PackedVector3Array()            ## for those who travel
	var along := PackedFloat32Array()
	var count := 1
	var closed := false
	var upright := true
	var wing := ""
	var state := 0
	var now := Transform3D.IDENTITY             ## where it was drawn last
	var ride_now: Array[Transform3D] = []


signal broke(thing: Thing, what: String)        ## for sounds, scraps and secrets

var troupe: NightTroupe
var things: Array[Thing] = []
var eye := Vector3.ZERO                         ## the postman's face
var beat := Vector4.ZERO
var steam: Callable                             ## (at, to, size, colour): a puff
var gust := Vector3.ZERO
var more: Array[Callable] = []                  ## what the story adds to this place's picture: gates, doors, lorries
var _t := 0.0


## A row of numbers from the plan's axes into ours.
static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -float(a[1]))


func load_set(id: String) -> bool:
	if not NightSet.has_set(id):
		return false
	var set_ := NightSet.get_set(id)
	troupe = NightTroupe.new(set_)
	add_child(troupe)
	for d: Dictionary in set_.data.get("ambient", []):
		add(d)
	return true


func add(d: Dictionary) -> Thing:
	var q := Thing.new()
	q.d = d
	q.how = d.get("how", "still")
	q.id = d.get("piece", "")
	if d.has("at"):
		q.at = _v(d.at)
	q.turn = Basis(Vector3.UP, deg_to_rad(float(d.get("yaw", 180.0)) - 180.0))
	q.size = d.get("scale", 1.0)
	if d.has("tint"):
		var c := Color(String(d.tint)).srgb_to_linear()
		q.tint = Color(sqrt(c.r), sqrt(c.g), sqrt(c.b))
	q.phase = d.get("phase", fmod(things.size() * 0.618, 1.0))
	q.seed_ = d.get("seed", q.phase)
	q.axis = {"x": Vector3.RIGHT, "y": Vector3.FORWARD, "z": Vector3.UP}[String(d.get("axis", "z"))]
	q.amount = d.get("amount", 0.0)
	q.period = maxf(d.get("period", 3.0), 0.05)
	q.speed = d.get("speed", 1.0)
	q.shot = d.get("shot", "")
	q.t = q.phase * q.period
	q.wing = d.get("wing", "")
	q.upright = d.get("upright", true)
	if d.has("path"):
		var run := 0.0
		for p: Array in d.path:
			var w := _v(p)
			if not q.path.is_empty():
				run += w.distance_to(q.path[-1])
			q.path.append(w)
			q.along.append(run)
		q.closed = d.get("closed", false)
		if q.closed:
			run += q.path[-1].distance_to(q.path[0])
			q.path.append(q.path[0])
			q.along.append(run)
		q.count = d.get("count", 1)
		q.at = q.path[0]
	things.append(q)
	return q


## The story takes over a piece: from now on it draws it. Where it was put, one transform for every copy.
func claim(piece: String) -> Array[Transform3D]:
	var out: Array[Transform3D] = []
	for q in things.duplicate():
		if q.id == piece and q.path.is_empty():
			out.append(Transform3D(q.turn.scaled(Vector3.ONE * q.size), q.at))
			things.erase(q)
	return out


## The same for a piece of which there is only one. Without art yet: a place to start from.
func claim_one(piece: String, otherwise: Transform3D) -> Transform3D:
	var all := claim(piece)
	return all[0] if not all.is_empty() else otherwise


func tick(dt: float) -> void:
	_t += dt
	if troupe:
		troupe.begin()
	for q in things:
		if q.path.is_empty() and q.at.distance_squared_to(eye) > NEAR * NEAR:
			continue
		q.t += dt
		if q.gone >= 0.0:
			q.gone += dt
			if q.shot != "spark" and not _falling(q, dt):
				continue
		elif q.how == "steam":
			_puff(q, dt)
			continue
		elif q.how == "ride":
			_ride(q)
			continue
		else:
			q.now = _pose(q, dt)
		if troupe and q.id != "":
			var dark := 0.0
			if q.gone >= 0.0:                      # a lamp that was shot: it stutters and goes out
				dark = 1.0 if q.gone > 0.5 or fmod(q.gone * 17.0, 1.0) > 0.4 else 0.0
			elif q.how == "flicker":
				dark = q.amount if sin(q.t * 31.0 + 7.0 * sin(q.t * 3.1)) > 0.72 + 0.25 * sin(q.t * 0.7) else 0.0
			troupe.put(q.id, q.now, q.seed_, q.tint, 0.0, 0.0, dark)
			if q.how == "bird" and q.wing != "":
				_wings(q)
	for c in more:
		c.call(dt)
	if troupe:
		troupe.flush()


func _pose(q: Thing, dt: float) -> Transform3D:
	var b := q.turn
	var p := q.at
	match q.how:
		"spin":
			q.spin = move_toward(q.spin, 0.0, dt * 1.5)
			q.v.x = fposmod(q.v.x + (q.speed + q.spin) * TAU * dt, TAU)
			b = b * Basis(q.axis, q.v.x)
		"swing", "sway":
			# a pendulum in two directions, kept going by a little wind
			var w := TAU / q.period
			var push := deg_to_rad(q.amount) * w * 0.55
			var g := Vector2(sin(_t * w * 0.97 + q.phase * 9.0), 0.6 * sin(_t * w * 1.03 + q.phase * 23.0)) * push * w * 0.35
			if q.how == "sway":
				g.y = 0.0
			var n := clampi(ceili(dt / 0.02), 1, 6)
			for i in n:
				q.v += (g + Vector2(gust.z, gust.x) * 0.2 - q.a * w * w - q.v * 0.55) * dt / n
				q.a += q.v * dt / n
			q.a = q.a.limit_length(1.1)
			b = b * Basis(Vector3.RIGHT, q.a.x) * Basis(Vector3.BACK, q.a.y)
		"bob":
			p.y += q.amount * sin(q.t * TAU / q.period)
			_settle(q, dt)
			b = b * Basis(Vector3.RIGHT, q.a.x + 0.03 * sin(q.t * 1.3)) * Basis(Vector3.BACK, q.a.y + 0.04 * sin(q.t * 0.9))
		"turn":
			_settle(q, dt)
			b = b * Basis(Vector3.UP, deg_to_rad(q.amount) * sin(q.t * TAU / q.period) + q.a.x)
		"watch":
			var to := eye - p
			var yaw := wrapf(atan2(to.x, to.z) - q.turn.get_euler().y, -PI, PI)
			var lim := deg_to_rad(float(q.d.get("limit", 80.0)))
			var far := to.length() > float(q.d.get("reach", 40.0))
			yaw = 0.0 if far or absf(yaw) > lim + 0.6 else clampf(yaw, -lim, lim)
			var nod := clampf(-atan2(to.y, Vector2(to.x, to.z).length()), -0.6, 0.6) if q.d.get("tilt", false) and not far else 0.0
			var k := 1.0 - exp(-dt * q.speed)
			q.fall.x = lerp_angle(q.fall.x, yaw, k)
			q.fall.y = lerpf(q.fall.y, nod, k)
			_settle(q, dt)
			b = b * Basis(Vector3.UP, q.fall.x) * Basis(Vector3.RIGHT, q.fall.y + q.a.y)
		"pump":
			var u: float = beat.x if q.d.get("beat", false) else 0.5 - 0.5 * cos(q.t * TAU / q.period)
			p += b * q.axis * q.amount * u
		"bird":
			return _bird(q, dt)
		_:
			_settle(q, dt)
			b = b * Basis(Vector3.RIGHT, q.a.x) * Basis(Vector3.BACK, q.a.y)
	return Transform3D(b.scaled(Vector3.ONE * q.size), p)


## Whatever was pushed swings back and comes to rest.
func _settle(q: Thing, dt: float) -> void:
	if q.how != "swing" and q.how != "sway" and (q.a != Vector2.ZERO or q.v != Vector2.ZERO):
		q.v += (-q.a * 160.0 - q.v * 9.0) * minf(dt, 0.03)
		q.a += q.v * minf(dt, 0.03)
		if q.a.length() + q.v.length() < 0.001:
			q.a = Vector2.ZERO
			q.v = Vector2.ZERO


func _ride(q: Thing) -> void:
	var long := q.along[-1]
	q.ride_now.resize(q.count)
	for i in q.count:
		var s := fposmod(q.t * q.speed + long * (float(i) / q.count + q.phase), long)
		var k := 0
		while k < q.along.size() - 2 and q.along[k + 1] < s:
			k += 1
		var a := q.path[k]
		var b := q.path[k + 1]
		var u := (s - q.along[k]) / maxf(q.along[k + 1] - q.along[k], 0.001)
		var dir := (b - a).normalized()
		if u > 0.85 and (k + 2 < q.path.size() or q.closed):       # round the corners
			var next := q.path[k + 2] if k + 2 < q.path.size() else q.path[1]
			dir = dir.slerp((next - b).normalized(), (u - 0.85) / 0.30) if dir.dot((next - b).normalized()) > -0.95 else dir
		elif u < 0.15 and (k > 0 or q.closed):
			var prev := q.path[k - 1] if k > 0 else q.path[-2]
			dir = (a - prev).normalized().slerp(dir, 0.5 + u / 0.30) if dir.dot((a - prev).normalized()) > -0.95 else dir
		if q.upright:
			dir = Vector3(dir.x, 0, dir.z).normalized() if absf(dir.x) + absf(dir.z) > 0.01 else q.turn.z
		var t := Transform3D(Basis.looking_at(dir, Vector3.UP if absf(dir.y) < 0.98 else Vector3.RIGHT, true).scaled(Vector3.ONE * q.size), a.lerp(b, u))
		q.ride_now[i] = t
		if troupe and t.origin.distance_squared_to(eye) < NEAR * NEAR:
			var fade := 1.0
			if not q.closed:                                         # they come in and go out small, inside whatever they come from
				fade = clampf(minf(s, long - s) / 0.6, 0.02, 1.0)
			troupe.put(q.id, t.scaled_local(Vector3.ONE * fade), fmod(q.seed_ + i * 0.37, 1.0), q.tint)


func _puff(q: Thing, dt: float) -> void:
	if not steam.is_valid() or q.at.distance_squared_to(eye) > 60.0 * 60.0:
		return
	q.a.x += dt * float(q.d.get("rate", 5.0)) * (0.6 + 0.4 * sin(q.t * 0.8 + q.phase * 9.0))
	while q.a.x > 1.0:
		q.a.x -= 1.0
		steam.call(q.at, _v(q.d.get("to", [0, 0, 2])), float(q.d.get("size", 1.0)), Color(String(q.d.get("color", "#d8c9d8"))))


# --- paper cranes: they sit about until somebody comes too close ------------------------------------------------------------------

func _bird(q: Thing, dt: float) -> Transform3D:
	var p := q.at
	var b := q.turn
	match q.state:
		0:                                                   # sits, looks about, hops round
			q.spin = lerp_angle(q.spin, sin(floorf(q.t * 0.7 + q.phase * 5.0) * 12.9) * 1.6, 1.0 - exp(-dt * 9.0))
			p.y += 0.05 * absf(sin(q.t * 9.0)) * step_(sin(q.t * 0.9 + q.phase * 20.0), 0.86)
			b = b * Basis(Vector3.UP, q.spin)
			if eye.distance_to(q.at) < float(q.d.get("shy", 7.0)):
				scare(q, eye)
		1:                                                   # off and away
			q.fall_v += Vector3(0, 7.0, 0) * dt
			q.fall_v = q.fall_v.limit_length(13.0)
			q.fall += q.fall_v * dt
			p += q.fall
			var f := Vector3(q.fall_v.x, 0, q.fall_v.z).normalized()
			b = Basis.looking_at(f, Vector3.UP, true) * Basis(Vector3.RIGHT, -0.35)
			if q.fall.length() > 60.0 or q.gone > 90.0:
				q.state = 2
				q.period = 0.0
		2:                                                   # comes back when nobody is near
			q.period += dt
			p += q.fall
			if q.period > 14.0 and eye.distance_to(q.at) > 26.0:
				q.state = 0
				q.fall = Vector3.ZERO
	return Transform3D(b.scaled(Vector3.ONE * q.size), p)


static func step_(v: float, edge: float) -> float:
	return 1.0 if v > edge else 0.0


func scare(q: Thing, from: Vector3) -> void:
	if q.how != "bird" or q.state != 0:
		return
	q.state = 1
	var away := q.at - from
	away.y = 0.0
	away = away.normalized().rotated(Vector3.UP, sin(q.phase * 40.0) * 0.8)
	q.fall = Vector3.ZERO
	q.fall_v = away * 5.5 + Vector3(0, 5.0, 0)
	broke.emit(q, "bird")


func _wings(q: Thing) -> void:
	var up := 0.25 + 0.08 * sin(q.t * 2.0) if q.state == 0 else 0.2 + 0.95 * sin(q.t * 21.0)
	for s: float in [1.0, -1.0]:
		troupe.put(q.wing, q.now * Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI) * Basis(Vector3.BACK, up), Vector3.ZERO), q.seed_, q.tint)


# --- shooting at the furniture --------------------------------------------------------------------------------------------------------

## The first thing a staple meets: {position, normal, paint, thing} or nothing.
func shoot(from: Vector3, to: Vector3) -> Dictionary:
	var best := {}
	if troupe == null:
		return best
	for q in things:
		if q.id == "" or q.gone >= 0.0 and q.shot != "spark" or q.how == "bird" and q.state != 0:
			continue
		if q.how == "ride":
			for i in q.ride_now.size():
				if _near(q.ride_now[i].origin, from, to, 3.5):
					var h := troupe.hit(q.id, q.ride_now[i], from, to)
					if not h.is_empty():
						to = h.position
						h["thing"] = q
						best = h
			continue
		if q.at.distance_squared_to(eye) > NEAR * NEAR:
			continue
		var h := troupe.hit(q.id, q.now, from, to)
		if not h.is_empty():
			to = h.position
			h["thing"] = q
			best = h
	return best


static func _near(p: Vector3, a: Vector3, b: Vector3, r: float) -> bool:
	return Geometry3D.get_closest_point_to_segment(p, a, b).distance_squared_to(p) < r * r


## A staple has hit it. dir: the way it flew.
func struck(q: Thing, at_: Vector3, dir: Vector3, hard := 1.0) -> void:
	match q.shot:
		"swing", "ring":
			var l := q.turn.inverse() * dir
			q.v += Vector2(-l.z, l.x) * 2.2 * hard
			if q.shot == "ring":
				broke.emit(q, "ring")
		"spin":
			q.spin = clampf(q.spin + 1.4 * hard, 0.0, 6.0)
			broke.emit(q, "ring")
		"pop":
			if q.gone < 0.0:
				q.gone = 0.0
				q.fall = at_
				broke.emit(q, "pop")
		"drop":
			if q.gone < 0.0:
				q.gone = 0.0
				q.fall_v = dir * 2.0 + Vector3(0, 1.0, 0)
				q.tumble = Vector3(dir.z, 0.4, -dir.x) * 3.0
				broke.emit(q, "drop")
		"spark":
			if q.gone < 0.0:
				q.gone = 0.0
				broke.emit(q, "spark")
	if q.how == "bird":
		scare(q, eye)


## Something has burst: whatever hangs nearby swings, whoever sits nearby flies.
func shock(at_: Vector3, reach: float, hard: float) -> void:
	for q in things:
		var d := q.at.distance_to(at_)
		if d < reach and q.gone < 0.0:
			var k := (1.0 - d / reach) * hard
			if q.how == "bird":
				scare(q, at_)
			elif q.how in ["swing", "sway"] or q.shot in ["swing", "ring"]:
				var l := q.turn.inverse() * (q.at - at_).normalized()
				q.v += Vector2(-l.z, l.x) * 2.5 * k


## False once there is nothing left to draw.
func _falling(q: Thing, dt: float) -> bool:
	if q.shot == "pop":
		return false
	var floor_ := float(q.d.get("floor", 0.0)) + 0.12
	var p := q.at + q.fall
	if p.y > floor_:
		q.fall_v.y -= 22.0 * dt
		q.fall += q.fall_v * dt
		q.now = Transform3D(q.now.basis.rotated(q.tumble.normalized(), q.tumble.length() * dt), q.at + q.fall)
		if q.at.y + q.fall.y <= floor_:
			q.fall.y = floor_ - q.at.y
			if q.fall_v.y < -4.0:
				q.fall_v = Vector3(q.fall_v.x * 0.5, -q.fall_v.y * 0.28, q.fall_v.z * 0.5)
				q.tumble *= 0.5
				q.fall.y += 0.02
				broke.emit(q, "land")
	return true


func find(piece_id: String) -> Array[Thing]:
	var out: Array[Thing] = []
	for q in things:
		if q.id == piece_id:
			out.append(q)
	return out
