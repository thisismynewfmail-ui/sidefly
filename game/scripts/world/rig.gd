class_name Rig
extends RefCounted
## One vehicle, and what the road does to it: axles that follow the street, a body on springs between them, wheels that turn
## exactly as far as they travel, and everything that hangs, nods, whips or spins on it. Boats are the same, on softer springs.
## Whoever owns it decides how fast it goes (traffic.gd, the 4:15); the shape comes from art/<district>_v.py.

const G := 9.81
const H := 1.0 / 120.0                    ## one small step, seconds


## Something loose on the body. "how" it moves:
##   fix    glued on
##   spin   turns with the wheels: gear = turns per metre, idle = turns per second on top
##   bob    a weight on a spring: hz, damp, far = how many metres it may wander, lean = radians per metre, nod = to the music
##   whip   a rod on a spring: hz, damp, dir = where it points in degrees, len = metres, wind
##   hang   a pendulum: len = metres, damp, wind
##   beat   jumps with the music: by = metres towards us, grow, on = 0 kick, 1 snare, 2 hats
##   wag    waves by itself: amp = radians, hz, phase, mid
##   rod    a coupling rod: goes round with the axle: rr = radius, phase, axle
##   coil   a spring you can see: from the body down to an axle: axle, long = its length at rest
##   brake  a lamp that shines when it brakes        beacon  a lamp that goes round, hz
##   peep   somebody looks out when the letter is near: up = metres, off
class Bit:
	var d: Dictionary
	var how := ""
	var at := Vector3.ZERO
	var o := Vector2.ZERO
	var ov := Vector2.ZERO
	var t := 0.0
	var tv := 0.0
	var was := Vector2.ZERO               ## how fast its joint was in the last picture
	var k := 1.0                          ## lamps: how bright; springs: how long


var def: Dictionary
var x := 0.0                              ## along the road, of the middle between the axles
var z := 0.0
var v := 0.0
var a := 0.0
var y := 0.0                              ## of the body, 0 = as drawn, standing on the road
var vy := 0.0
var p := 0.0                              ## pitch
var w := 0.0
var turn := 0.0                           ## metres rolled
var hub := PackedFloat32Array()           ## height of each axle
var hub_v := PackedFloat32Array()
var down := PackedByteArray()             ## is this wheel on the road?
var lift := PackedFloat32Array()          ## hydraulics, metres
var bits: Array[Bit] = []
var seed_ := 0.0
var brake := 0.0
var near := 0.0                           ## how close the letter is, 0..1
var beat := Vector4.ZERO
var clock := 0.0
var tint := Color.WHITE
var floats := false
var scrape := 0.0                         ## metres its chin or its tail is being pushed up by the road, 0 when it is free
var scrape_at := 0.0                      ## and where

var _ax := PackedFloat32Array()
var _r := PackedFloat32Array()
var _k := 100.0                           ## spring, per axle
var _c := 6.0
var _share := G
var _rho := 4.0
var _cg := 1.0
var _ends := PackedVector2Array()        ## the lowest points of nose and tail
var _r0 := PackedFloat32Array()           ## the road under every axle and both ends, as this picture begins
var _r1 := PackedFloat32Array()           ## and as it ends
var _give := 0.3                          ## how far a wheel hangs down when there is no road under it
var _rails := false                       ## on rails, which hold it down as well
var _fresh := true


func _init(d: Dictionary, s := 0.0) -> void:
	def = d
	seed_ = s
	floats = d.get("floats", false)
	for q: Array in d.axles:
		_ax.append(q[0])
		_r.append(q[1])
		hub.append(q[1])
		hub_v.append(0.0)
		down.append(1)
		lift.append(0.0)
	var n := maxi(_ax.size(), 1)
	var om := TAU * float(d.get("hz", 1.7))
	_k = om * om / n
	_c = 2.0 * float(d.get("damp", 0.28)) * om / n
	_share = G / n
	var long := float(d.nose) - float(d.tail)
	_rho = (long * long + float(d.high) * float(d.high)) / 12.0 * float(d.get("round", 0.85))
	_cg = d.get("cg", 1.1)
	_give = d.get("give", 0.3)
	_rails = d.get("rails", false)
	var belly: float = d.get("belly", 0.45)
	_ends.append(Vector2(float(d.tail), float(d.get("belly_tail", belly))))
	_ends.append(Vector2(float(d.nose), float(d.get("belly_nose", belly))))
	_r0.resize(_ax.size() + 2)
	_r1.resize(_ax.size() + 2)
	for q: Dictionary in d.parts:
		var b := Bit.new()
		b.d = q
		b.how = q.how
		b.at = q.at
		bits.append(b)


## Put it down at a place, at rest on its springs.
func settle(at: float, road: Callable) -> void:
	x = at
	var n := _ax.size()
	var mx := 0.0
	var my := 0.0
	for i in n:
		hub[i] = road.call(x + _ax[i]) + _r[i] / cos(atan(0.5 * (road.call(x + _ax[i] + 1.0) - road.call(x + _ax[i] - 1.0))))
		hub_v[i] = 0.0
		down[i] = 1
		mx += _ax[i] / n
		my += (hub[i] - _r[i]) / n
	var num := 0.0
	var den := 0.0
	for i in n:
		num += (_ax[i] - mx) * (hub[i] - _r[i] - my)
		den += (_ax[i] - mx) * (_ax[i] - mx)
	p = atan(num / den) if den > 0.01 else atan((road.call(x + 1.0) - road.call(x - 1.0)) * 0.5)
	y = my - sin(p) * mx
	for i in n:                                          # once more, now that the slope is known
		hub[i] = road.call(x + _ax[i] * cos(p) - _r[i] * sin(p)) + _r[i] / cos(p)
	vy = 0.0
	w = 0.0
	_fresh = true
	_look(x, road, _r1)
	for b in bits:
		b.o = Vector2.ZERO
		b.ov = Vector2.ZERO
		b.t = 0.0
		b.tv = 0.0


## Put it down as if it had been driving for a while: body, axles and pitch already move the way the road goes.
func under_way(at: float, speed: float, road: Callable) -> void:
	const AGO := 0.05
	settle(at - speed * AGO, road)
	var y0 := y
	var p0 := p
	var h0 := hub.duplicate()
	settle(at, road)
	v = speed
	vy = (y - y0) / AGO
	w = (p - p0) / AGO
	for i in hub.size():
		hub_v[i] = (hub[i] - h0[i]) / AGO


## The road below, once for every picture; between two pictures it is a straight line.
func _look(at: float, road: Callable, into: PackedFloat32Array) -> void:
	var sp := sin(p)
	var cp := maxf(cos(p), 0.3)
	var n := _ax.size()
	for i in n:
		into[i] = road.call(at + _ax[i] * cp - _r[i] * sp)
	if not floats:
		into[n] = road.call(at + _ends[0].x * cp - _ends[0].y * sp)
		into[n + 1] = road.call(at + _ends[1].x * cp - _ends[1].y * sp)


## Move on to nx, where it goes nv, with the push acc. road.call(x) is the height of the street, or of the water.
func ride(dt: float, nx: float, nv: float, acc: float, road: Callable) -> void:
	if dt <= 0.0:
		return
	var n := clampi(ceili(dt / H), 1, 10)
	var h := minf(dt, 0.1) / n
	var x0 := x
	turn += (nx - x0) / maxf(cos(p), 0.3)
	v = nv
	a = acc
	clock += dt
	var was := _r0
	_r0 = _r1
	_r1 = was
	_look(nx, road, _r1)
	if _fresh:
		_look(x0, road, _r0)
	for s in n:
		var u := (s + 1.0) / n
		x = lerpf(x0, nx, u)
		_step(h, u)
	_loose(dt, n, h)
	_fresh = false


func _step(h: float, u: float) -> void:
	var fy := 0.0
	var mo := 0.0
	var sp := sin(p)
	var cp := maxf(cos(p), 0.3)
	for i in _ax.size():
		var r := _r[i]
		var arm := _ax[i]
		var g := lerpf(_r0[i], _r1[i], u) + r / cp
		var mount := y + sp * arm + r * cp - lift[i]
		var mv := vy + w * arm
		if floats:
			hub_v[i] = (g - hub[i]) / h if not _fresh else 0.0
			hub[i] = g
		else:
			var hv := hub_v[i] - 70.0 * h             # its own weight and the spring push it down
			var hy := hub[i] + hv * h
			if hy <= g or _rails:
				hv = clampf((g - hub[i]) / h, -12.0, 12.0)
				hy = g
				down[i] = 1
			else:
				down[i] = 0
				if hy < mount - _give:                  # it dangles
					hy = maxf(mount - _give, g)
					hv = mv
			hub[i] = hy
			hub_v[i] = hv
		var c := hub[i] - mount
		var f := _k * c + _c * (hub_v[i] - mv)
		if c > 0.32:                                   # the rubber at the end of the spring
			f += _k * 5.0 * (c - 0.32)
		if not _rails:
			f = maxf(f, -_share)                       # a road can push, not pull
		if not down[i]:
			f = -_share
		fy += f
		mo += f * arm
	if not floats:
		scrape = maxf(scrape - h * 2.0, 0.0)
		var k := _ax.size()
		for e in _ends:                                # chin and tail: they scrape, they do not dig
			var c := lerpf(_r0[k], _r1[k], u) + 0.03 - (y + sp * e.x + e.y * cp)
			k += 1
			if c > 0.0:
				var f := (_k * 6.0) * c - _c * 1.5 * minf(vy + w * e.x - v * sp, 0.0)
				fy += f
				mo += f * e.x
				if c > scrape:
					scrape = c
					scrape_at = e.x
	var slope := sp
	mo += clampf(a + G * slope, -9.0, 9.0) * _cg      # nose up when it pulls, tail up when it brakes
	vy += fy * h
	y += vy * h
	w += mo / _rho * h
	p += w * h


func _loose(dt: float, n: int, h: float) -> void:
	var cp := cos(p)
	var sp := sin(p)
	for b in bits:
		var how := b.how
		match how:
			"fix":
				continue
			"spin":
				b.t = -TAU * (turn * float(b.d.get("gear", 0.0)) + clock * float(b.d.get("idle", 0.0)))
				continue
			"beat":
				var k: float = beat[int(b.d.get("on", 0))]
				b.k = 1.0 + float(b.d.get("grow", 0.0)) * k
				b.o.x = float(b.d.get("by", 0.0)) * k
				continue
			"wag":
				b.t = float(b.d.get("mid", 0.0)) + float(b.d.amp) * sin(TAU * (clock * float(b.d.hz) + float(b.d.get("phase", 0.0)) + seed_))
				continue
			"brake":
				b.k = lerpf(0.22, 1.0, brake)
				continue
			"beacon":
				b.k = 0.08 + pow(maxf(sin(TAU * (clock * float(b.d.get("hz", 1.0)) + seed_)), 0.0), 3.0)
				continue
			"rod", "coil":
				continue
			"peep":
				var want := smoothstep(0.15, 0.6, near) * smoothstep(-0.5, 0.2, sin(clock * 1.3 + seed_ * 20.0 + float(b.d.get("off", 0.0))))
				b.ov.y += ((want - b.o.y) * 90.0 - b.ov.y * 11.0) * minf(dt, 0.05)
				b.o.y += b.ov.y * minf(dt, 0.05)
				continue
		# weights, rods and pendulums feel how their joint is shaken
		var jx := b.at.x * cp - b.at.y * sp
		var jy := b.at.x * sp + b.at.y * cp
		var jv := Vector2(v - w * jy, vy + w * jx)
		var acc := Vector2.ZERO if _fresh else ((jv - b.was) / dt).limit_length(45.0)
		b.was = jv
		match how:
			"bob":
				var om := TAU * float(b.d.hz)
				var dm := 2.0 * float(b.d.get("damp", 0.2)) * om
				var far: float = b.d.get("far", 0.2)
				for s in n:
					b.ov += (-acc - b.o * om * om - b.ov * dm) * h
					b.o += b.ov * h
				if b.o.length() > far:
					b.o = b.o.normalized() * far
					b.ov *= 0.5
				b.t = -b.o.x * float(b.d.get("lean", 0.0)) + float(b.d.get("nod", 0.0)) * beat.x
			"whip":
				var om := TAU * float(b.d.hz)
				var dm := 2.0 * float(b.d.get("damp", 0.08)) * om
				var dir := deg_to_rad(float(b.d.get("dir", 90.0))) + p + b.t
				var len_: float = b.d.get("len", 2.0)
				var push := (cos(dir) * -acc.y + sin(dir) * acc.x) / len_
				var rest := clampf(sin(dir) * v * float(b.d.get("wind", 0.006)), -0.7, 0.7) * (1.0 + 0.25 * sin(clock * 17.0 + seed_ * 9.0))
				for s in n:
					b.tv += (push - (b.t - rest) * om * om - b.tv * dm) * h
					b.t += b.tv * h
				b.t = clampf(b.t, -1.1, 1.1)
			"hang":
				var len_: float = b.d.get("len", 1.0)
				var dm: float = b.d.get("damp", 0.9)
				var wind := v * float(b.d.get("wind", 0.12))
				for s in n:
					b.tv += (-(G + acc.y) * sin(b.t) / len_ - (acc.x + wind) * cos(b.t) / len_ - b.tv * dm) * h
					b.t += b.tv * h
				b.t = clampf(b.t, -1.4, 1.4)


## A push from outside: up in m/s, twist in rad/s. Wind waves, comets, somebody landing on the roof.
func shove(up: float, twist: float) -> void:
	vy += up
	w += twist


## The body as a transform.
func pose() -> Transform3D:
	return Transform3D(Basis(Vector3.BACK, p), Vector3(x, y, z))


## The middle of wheel i on the near (0) or far (1) side.
func wheel(i: int, side: int) -> Transform3D:
	var r := _r[i]
	var track: Array = def.track
	return Transform3D(Basis(Vector3.BACK, -turn / r), Vector3(x + _ax[i] * cos(p) - r * sin(p), hub[i], z + float(track[side])))


## How far wheel i is off the road, metres. Negative: it has sunk in.
func gap(i: int, road: Callable) -> float:
	var cp := maxf(cos(p), 0.3)
	return hub[i] - _r[i] / cp - road.call(x + _ax[i] * cp - _r[i] * sin(p))


func bit_pose(b: Bit, body: Transform3D) -> Transform3D:
	match b.how:
		"hang":
			var j := body * b.at
			return Transform3D(Basis(Vector3.BACK, b.t), j)
		"beat":
			return body * Transform3D(Basis.from_scale(Vector3.ONE * b.k), b.at + Vector3(0, 0, b.o.x))
		"rod":
			var i: int = b.d.get("axle", 0)
			var f := -turn / _r[i] + float(b.d.get("phase", 0.0))
			var c := wheel(i, 0).origin
			var rr: float = b.d.rr
			return Transform3D(Basis(Vector3.BACK, p), Vector3(c.x, c.y, z) + Vector3(b.at.x + rr * cos(f), b.at.y + rr * sin(f), b.at.z))
		"coil":
			var i: int = b.d.get("axle", 0)
			var top := body * b.at
			var foot := Vector3(x + _ax[i] * cos(p) - _r[i] * sin(p), hub[i], top.z)
			var d := top - foot
			var long := maxf(d.length(), 0.05)
			return Transform3D(Basis(Vector3.BACK, atan2(-d.x, d.y)) * Basis.from_scale(Vector3(1.0, long / float(b.d.long), 1.0)), foot)
		"peep":
			return body * Transform3D(Basis.IDENTITY, b.at + Vector3(0, float(b.d.up) * b.o.y, 0))
	return body * Transform3D(Basis(Vector3.BACK, b.t), b.at + Vector3(b.o.x, b.o.y, 0))


## How high its roof is above a point of the road, for whoever wants to land on it.
func roof(at: float) -> float:
	return y + float(def.high) / maxf(cos(p), 0.3) + tan(p) * (at - x)
