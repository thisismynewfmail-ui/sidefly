class_name NightFoes
extends Node3D
## Everybody who is out there right now.

signal down(foe: NightFoe, how: String)

var night: Night
var list: Array[NightFoe] = []
var lying: Array[NightFoe] = []                   ## letters one can read
var buried: Array[NightFoe] = []                  ## nothing left of them, but somebody may still ask after them
var _leapt := 0.0
var _clock := 0.0


func spawn(kind: String, at: Vector3, more := {}) -> NightFoe:
	var f: NightFoe
	match kind:
		"crumple": f = Crumple.new()
		"jack": f = Jack.new()
		"snips": f = Snips.new()
		"inspector": f = Inspector.new()
	add_child(f)
	f.setup(night, at, more)
	list.append(f)
	return f


func clear() -> void:
	for f in list + buried:
		f.queue_free()
	list.clear()
	lying.clear()
	buried.clear()


func alive(kind := "") -> int:
	var n := 0
	for f in list:
		if not f.dead and (kind == "" or f.kind == kind):
			n += 1
	return n


## How much of a fight it is right now: the music listens to this.
func weight() -> float:
	var w := 0.0
	for f in list:
		if not f.dead and not (f is Jack and (f as Jack).hidden):
			w += f.worth
	return w


func tick(dt: float) -> void:
	_clock += dt
	for i in range(list.size() - 1, -1, -1):
		var f := list[i]
		f.tick(dt)
		if not f.dead and f.kind != "inspector" and not (f is Jack and (f as Jack).hidden) and night.postman.alive:
			var d := f.global_position.distance_to(night.postman.global_position)
			f.away = f.away + dt if d > 32.0 or d > 9.0 and not night.ways.linked(f.global_position, night.postman.global_position) and absf(f.global_position.y - night.postman.global_position.y) > 2.5 else 0.0
			if f.away > 7.0:
				f.away = 0.0
				f.turn_up(night.ways.spot_near(night.postman.global_position, 10.0, 17.0))
		if f.gone:
			list.remove_at(i)
			lying.erase(f)
			f.process_mode = Node.PROCESS_MODE_DISABLED
			f.collision_mask = 0
			buried.append(f)


func draw(troupe: NightTroupe) -> void:
	for f in list:
		f.draw(troupe)
		if f.kind == "inspector":
			for p: Vector3 in (f as Inspector).feet:
				night.marks.shade(p + Vector3(0, 0.1, 0), 0.8, 0.55)
			night.marks.shade(f.middle, 3.2, 0.5)
		elif f.kind == "jack":
			night.marks.shade(f.global_position + Vector3(0, 0.1, 0), 1.75, 0.75)
		elif f.kind == "snips":
			night.marks.shade(f.middle, 1.2, 0.6, 0.0)
		elif not f.dead:
			night.marks.shade(f.middle, 0.95, 0.65)


## A letter has come to lie on the ground. Not too many of them, or nobody finds the street any more.
func lies(f: NightFoe) -> void:
	lying.append(f)
	if lying.size() > 14:
		var old: Crumple = lying.pop_front()
		old._stay = maxf(old._stay, 26.0)


## Keep out of each other's way.
func elbow(me: NightFoe, r: float) -> Vector3:
	var out := Vector3.ZERO
	for f in list:
		if f == me or f.dead:
			continue
		var d := me.global_position - f.global_position
		d.y = 0.0
		var l := d.length()
		var need := r + (1.6 if f.kind != "crumple" else 0.0)
		if l < need and l > 0.01:
			out += d / l * (1.0 - l / need)
	return out


## They take turns: two in the air at once at the most, and never two in the same moment.
func may_leap(me: NightFoe) -> bool:
	if _clock - _leapt < 0.55 or not night.postman.alive:
		return false
	var n := 0
	for f in list:
		if f != me and not f.dead and f.state in ["open", "run", "cower", "leap"]:
			n += 1
	if n >= 2:
		return false
	_leapt = _clock
	return true


## The first one a staple meets, exactly where one sees it.
func touch(from: Vector3, to: Vector3) -> Dictionary:
	var best := {}
	for f in list:
		var h := f.touch(from, to)
		if not h.is_empty():
			to = h.position
			h["foe"] = f
			best = h
	return best


## Nobody was hit, but somebody very nearly: a hand's breadth is forgiven, a little more far away.
func nearly(from: Vector3, to: Vector3) -> Dictionary:
	var best: NightFoe = null
	var least := INF
	for f in list:
		var m := f.missed_by(from, to)
		if m < INF:
			var slack := 0.10 + 0.0035 * from.distance_to(f.middle)
			if m < slack and m < least:
				least = m
				best = f
	if best == null:
		return {}
	var h := best.touch(from, best.middle)
	if h.is_empty():
		h = {"position": best.middle, "normal": (from - best.middle).normalized(), "paint": Color(0.9, 0.9, 0.85, 0.06)}
	h["foe"] = best
	h["kind"] = true
	return h


func fell(f: NightFoe, how: String, _at: Vector3, _dir: Vector3) -> void:
	down.emit(f, how)
