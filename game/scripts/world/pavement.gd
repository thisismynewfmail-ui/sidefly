class_name Pavement
extends RefCounted
## What stands on the pavement stands there loosely: boxes rock on their edges and hop, stems bend and swing back, buoys
## nod. The letter's wind does that, a landing nearby, a lorry, a gust that runs along the street.
## Only what somebody pushed is looked after; everything else costs nothing. The shape is bent in shaders/scrap.gdshaderinc
## (nudge), from three numbers per thing: how much of a stem it is, its angle, its hop.

const G := 9.8
const STEMS := ["lamp", "tree", "reeds", "poster", "post", "moor", "board", "mind", "warn", "nothrow", "menu"]   ## these are planted in the ground and bend
const KERB := -4.25                      ## who stands on the road side of it has a shadow that ends under it
const LOOSE := ["tree", "reeds"]                                                                                     ## and these bend a lot


class Thing:
	var p: City.Prop
	var i := -1                          ## which one of its kind
	var x := 0.0
	var z := 0.0
	var deep := 1.0                      ## half of it
	var s := 1.0
	var seed_ := 0.0
	var kind := 0                        ## 0 a box, 1 a stem, 2 afloat
	var high := 1.0
	var foot := Vector2(-1, 1)           ## where it touches the ground, left and right
	var a := 0.0                         ## angle, to the right
	var w := 0.0
	var y := 0.0                         ## how high it hops
	var v := 0.0
	var push := 0.0                      ## the wind on it right now
	var awake := false
	var clack := 0.0                     ## how hard it just came down flat, for whoever wants to hear it
	var loose := false                   ## a stem with leaves
	var hush := 0.0                      ## seconds until its leaves rustle again


var things := {}                         ## Vector3i(lane, block, number) -> Thing
var near: Array[Thing] = []              ## those in view, from left to right
var water := false
var pull := 1.0                          ## how heavy everything is here
var clacks := PackedVector2Array()       ## where something came down in this picture, and how hard
var rustles := PackedVector2Array()      ## where leaves rustled, and how much


static func is_stem(name_: String) -> bool:
	return STEMS.any(func(k: String) -> bool: return name_.contains(k))


## The street is laid out again: who is where now?
func begin() -> void:
	near.clear()


func place(key: Vector3i, p: City.Prop, i: int, at: Transform3D, seed_: float) -> void:
	var t: Thing = things.get(key)
	if t == null:
		t = Thing.new()
		t.p = p
		t.x = at.origin.x + (p.x0 + p.w * 0.5) * at.basis.get_scale().x
		t.s = at.basis.get_scale().x
		var box := p.mesh.get_aabb()
		t.z = at.origin.z + (box.position.z + box.size.z * 0.5) * t.s
		t.deep = box.size.z * 0.5 * t.s
		t.seed_ = seed_
		t.high = p.h * t.s
		t.kind = 1 if is_stem(p.name) else (2 if water else 0)
		t.loose = LOOSE.any(func(k: String) -> bool: return p.name.contains(k))
		things[key] = t
	t.i = i
	near.append(t)


## Everybody has a place: shadows for them all, and what is far away by now stands still again.
func finish(shades: Shades) -> void:
	near.sort_custom(func(a: Thing, b: Thing) -> bool: return a.x < b.x)
	if shades:
		shades.begin()
		for t in near:
			var a := t.p.foot.x * t.s
			var b := t.p.foot.y * t.s
			var wide := (b - a) * 0.5
			var mid := t.x + (a + b) * 0.5 - (t.p.x0 + t.p.w * 0.5) * t.s
			var foot := minf(0.8, wide * 0.6 + 0.15)
			var d := minf(t.deep, 1.6) + 1.35
			var front := t.z + d if t.z > KERB else minf(t.z + d, KERB)
			shades.put(mid, (front + t.z - d) * 0.5, Vector2(wide + 1.0, (front - t.z + d) * 0.5), minf(foot - wide, 0.0), maxf(wide - foot, 0.0), foot)
			if t.kind == 1 and t.p.w * t.s > 2.0:              # and what its crown keeps from the street behind it
				var up := t.high * 0.62
				shades.put(t.x + up * 0.5, t.z - up * 0.62, Vector2(t.p.w * t.s * 0.5 + 0.5, minf(t.deep, 1.5) + 1.2), 0.0, 0.0, 0.0, 0.45)
		shades.flush()
	if things.size() > 160:
		var stay := {}
		for t in near:
			stay[t] = true
		for k: Vector3i in things.keys():
			if not stay.has(things[k]):
				things.erase(k)


## Wind at x, y metres above the street, reaching this far; push is what it does to a stem, in radians per second squared.
func blow(x: float, y: float, reach: float, push: float) -> void:
	for t in near:
		var half := t.p.w * t.s * 0.5
		var d := absf(t.x - x) - half
		if d > reach:
			if t.x > x:
				break
			continue
		var up := maxf(y - t.high, 0.0)
		if up > reach:
			continue
		t.push += push * (1.0 - maxf(d, 0.0) / reach) * (1.0 - up / reach)
		t.awake = true


## The wind a letter makes that flies past with this speed, five metres in front of them.
static func wake(speed: float) -> float:
	return 0.06 * pow(maxf(speed, 0.0), 1.5)


## Something came down on the street at x. 1 is hard.
func thump(x: float, power: float, reach := 13.0) -> void:
	for t in near:
		var d := absf(t.x - x)
		if d > reach:
			continue
		var k := power * (1.0 - d / reach)
		var away := signf(t.x - x)
		t.awake = true
		if t.kind == 1:
			t.w += away * k * 1.5
		else:
			t.v += k * (2.8 if t.kind == 0 else -2.2)
			t.w += away * k * (0.42 if t.kind == 0 else 0.7)


func step(dt: float) -> void:
	clacks.clear()
	rustles.clear()
	for t in near:
		if not t.awake:
			continue
		var left := minf(dt, 0.1)
		while left > 0.0:
			var h := minf(left, 0.012)
			left -= h
			match t.kind:
				0: _box(t, h)
				1: _stem(t, h)
				2: _float(t, h)
		t.push = 0.0
		if t.clack > 0.25:
			clacks.append(Vector2(t.x, t.clack))
		t.clack = 0.0
		t.hush -= dt
		if t.loose and t.hush < 0.0 and absf(t.a) > 0.13:
			t.hush = 1.3
			rustles.append(Vector2(t.x, absf(t.w)))
		if absf(t.a) + absf(t.w) * 0.1 < 0.0012 and absf(t.y) + absf(t.v) * 0.1 < 0.002:
			t.a = 0.0
			t.w = 0.0
			t.y = 0.0
			t.v = 0.0
			t.awake = false
		_show(t)


## A box stands on its base until something lifts it onto an edge. Then it comes back, and every time it lands flat it
## loses some of its swing.
func _box(t: Thing, h: float) -> void:
	var hold := G * pull * sin(maxf(atan2((t.p.foot.y - t.p.foot.x) * 0.5, t.p.h * 0.5) - absf(t.a), 0.05)) * 0.9
	if t.y > 0.0 or t.v > 0.0:                         # in the air nothing holds it
		t.v -= G * pull * 1.6 * h
		t.y += t.v * h
		t.a += t.w * h
		if t.y <= 0.0:
			t.clack = maxf(t.clack, -t.v * 0.4)
			t.y = 0.0
			t.v = -t.v * 0.28 if t.v < -0.6 else 0.0
			t.w *= 0.7
		return
	if t.a == 0.0:
		var lift := absf(t.push) * 0.55 - hold
		if absf(t.w) < 0.05 and lift <= 0.0:
			t.w = 0.0
			return
		t.w += signf(t.push) * maxf(lift, 0.0) * h
		t.a = t.w * h
		return
	t.w += (t.push * 0.55 - signf(t.a) * hold) * h
	var to := t.a + t.w * h
	if signf(to) != signf(t.a):                        # flat again, and over to the other edge
		t.clack = maxf(t.clack, absf(t.w))
		t.w *= 0.55
		to = 0.0 if absf(t.w) < 0.16 else t.w * h * 0.2
		if to == 0.0:
			t.w = 0.0
	var most := 0.7 * atan2((t.p.foot.y - t.p.foot.x) * 0.5, t.p.h * 0.5)
	if absf(to) > minf(most, 0.32):                    # it never falls over: somebody has to stand here tomorrow
		to = signf(to) * minf(most, 0.32)
		t.w *= -0.2
	t.a = to


func _stem(t: Thing, h: float) -> void:
	var om := TAU * clampf(3.1 / sqrt(maxf(t.high, 1.0)), 0.8, 2.6) * (0.85 if t.loose else 1.35)
	t.w += (t.push * (1.0 if t.loose else 0.8) - om * om * t.a - 2.0 * (0.15 if t.loose else 0.075) * om * t.w) * h
	var most := 0.75 if t.loose else 0.22
	t.a += t.w * h
	if absf(t.a) > most:                               # that is as far as it goes
		t.a = signf(t.a) * most
		t.w = 0.0


## On the water everything finds its way back, slowly.
func _float(t: Thing, h: float) -> void:
	var om := TAU * 0.62
	t.w += (t.push * 0.6 - om * om * t.a - 2.0 * 0.13 * om * t.w) * h
	t.a = clampf(t.a + t.w * h, -0.6, 0.6)
	var up := TAU * 0.8
	t.v += (-up * up * t.y - 2.0 * 0.16 * up * t.v) * h
	t.y += t.v * h


func _show(t: Thing) -> void:
	var hop := t.y / t.s
	if t.kind == 0 and t.a != 0.0:                     # on its edge: that corner stays on the ground
		hop += sin(t.a) * (t.p.foot.y if t.a > 0.0 else t.p.foot.x)
	var c := Color(t.seed_, 1.0 / t.p.h if t.kind == 1 else 0.0, t.a, hop)
	for mm: MultiMesh in [t.p.mm, t.p.gm, t.p.pm]:
		if mm and t.i < mm.instance_count:
			mm.set_instance_custom_data(t.i, c)


## How wide it stands: the lowest hand's breadth of the shape.
static func stand(mesh: Mesh, p: City.Prop) -> Vector2:
	var l := INF
	var r := -INF
	for i in mesh.get_surface_count():
		for v: Vector3 in mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
			if v.y < 0.3:
				l = minf(l, v.x)
				r = maxf(r, v.x)
	return Vector2(l, r) if r > l else Vector2(p.x0, p.x0 + p.w)
