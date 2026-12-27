class_name NightStage
extends Node
## Who tells the story of a stage: one beat after another, each written down as it happens. Whoever falls starts the beat again; what was
## still going on in the old one never comes back from its next wait.

signal ticked(dt: float)
signal stamped(id: String)
signal fell(foe: NightFoe)
signal never                                         ## nobody sends this

var night: Night
var beats: Array[String] = []
var homes := {}                                      ## beat -> the mark where one stands up again
var beat := 0
var run := 0
var may_look := true                                  ## one may look about even while the legs are held
var loud := false                                     ## the great music
var quiet := false
var doors: Array[Door] = []
var goal := Vector3.INF                               ## where the story would like you to go now; the Moon points at it


## A gate, a door, whatever opens: how far it is and how it gets there. The collision goes with it.
class Door:
	var mover: NightPlace.Mover
	var how := "swing"                              ## swing, up, slide
	var pieces: Array = []                           ## [piece, hinge (Transform3D), sense, turn]
	var scenery: NightScenery
	var open := 0.0
	var want := 0.0
	var v := 0.0
	var stiff := 14.0
	var damp := 4.6
	var wide := deg_to_rad(104.0)
	var each := 0.36                                  ## how high one slat is
	var high := 5.4
	var bounce := false

	func tick(dt: float) -> void:
		if absf(want - open) > 0.0005 or absf(v) > 0.001:
			v += ((want - open) * stiff - v * damp) * dt
			open += v * dt
		else:
			open = want
		if how == "up":
			open = clampf(open, 0.0, 1.05)
			if mover:
				mover.at(mover.home.translated(Vector3(0, open * high, 0)))
		elif how == "lift":
			open = clampf(open, 0.0, 1.02)
			if mover:
				mover.at(mover.home.translated(Vector3(0, open * high, 0)))
		elif how == "swing" and mover and not pieces.is_empty():
			var q: Array = pieces[0]
			var hinge: Transform3D = q[1]
			var turn := Transform3D(Basis(Vector3.UP, wide * open * float(q[2])), Vector3.ZERO)
			mover.at(hinge * turn * hinge.affine_inverse() * mover.home)
		elif how == "part" and mover:
			mover.at(mover.home.translated(Vector3(0, -12.0 * clampf(open * 1.4, 0.0, 1.0), 0)))

	func draw() -> void:
		if scenery == null or scenery.troupe == null:
			return
		for q: Array in pieces:
			var hinge: Transform3D = q[1]
			match how:
				"swing":
					scenery.troupe.put(q[0], hinge * Transform3D(Basis(Vector3.UP, wide * open * float(q[2])), Vector3.ZERO), 0.3)
				"lift":
					scenery.troupe.put(q[0], hinge.translated(Vector3(0, open * high, 0)), 0.3)
				"part":
					scenery.troupe.put(q[0], hinge * Transform3D(Basis.IDENTITY, Vector3(float(q[2]) * open * 1.85, 0, 0)), 0.3)
				"up":
					for i in ceili(high / each - 0.01):               # up into the drum, slat after slat
						var y := i * each + open * high
						var over := y - high + each * 0.5
						if over <= 0.0:
							scenery.troupe.put(q[0], hinge * Transform3D(Basis.IDENTITY, Vector3(0, y, 0)), 0.3)
						else:
							var r := 0.42
							var a := over / r
							if a < TAU * 1.05:
								scenery.troupe.put(q[0], hinge * Transform3D(Basis(Vector3.RIGHT, -a), Vector3(0, high - each * 0.5 + sin(a) * r, -(1.0 - cos(a)) * r)), 0.3)


func prepare() -> void:
	pass


## Put the world into the state it is in when this beat begins.
func before(_i: int) -> void:
	pass


func help(_who: NightFoe) -> void:
	pass


func shot_at(_at: Vector3, _h: Dictionary) -> void:
	pass


func broke(_q: NightScenery.Thing, _what: String) -> void:
	pass


## Something only the story knows about that a staple may meet on this line: like a hit, or nothing.
func on_line(_from: Vector3, _to: Vector3) -> Dictionary:
	return {}


func play(i: int) -> void:
	run += 1
	_fetching = false
	_go(i, run)


func _go(i: int, r: int) -> void:
	before(i)
	for k in range(i, beats.size()):
		beat = k
		await call("_" + beats[k], r)
		if r != run:
			return


func tick(dt: float) -> void:
	for d in doors:
		d.tick(dt)
	ticked.emit(dt)


## A new line on the strip of tape, and the place it is about.
func aim_for(text: String, at := Vector3.INF) -> void:
	night.hud.do_this(text)
	goal = at


# --- waiting --------------------------------------------------------------------------------------------------------------------------------

func wait(secs: float, r: int) -> void:
	var t := 0.0
	while t < secs:
		t += await ticked
		if r != run:
			await never


func until(cond: Callable, r: int, most := 1e9) -> void:
	var t := 0.0
	while not cond.call() and t < most:
		t += await ticked
		if r != run:
			await never


func inside(zone: String, r: int) -> void:
	await until(func() -> bool: return night.place.inside(zone, night.postman.global_position + Vector3(0, 0.6, 0)), r)


## Until so many of them are left.
func down_to(n: int, r: int, most := 1e9) -> void:
	await until(func() -> bool: return night.foes.alive() <= n, r, most)


func stamp_on(id: String, r: int) -> void:
	var p := night.find_plate(id)
	p.on = true
	p.done = false
	await until(func() -> bool: return p.done, r)
	p.on = false


# --- falling, and getting up again -------------------------------------------------------------------------------------------------------------

func again() -> void:
	run += 1
	var r := run
	await wait(2.2, r)
	night.hud.black = 1.0
	await wait(0.45, r)
	night.foes.clear()
	night.shots.clear()
	night.hud.lives()
	night.hud.boss = null
	night.alarm = 0.0
	loud = false
	night.air.dim = 1.0
	stand(homes.get(beats[beat], ""))
	for id: String in night.arms.owned:
		night.arms.left[id] = NightArms.GUNS[id].room
	night.arms.line = ""
	await wait(0.1, r)
	night.hud.black = 0.0
	night.sound.flat("n_back", 0.8)
	play(beat)


## Over the edge, with somebody still up there: a blink, and you stand where it began.
func fetch(mark: String) -> void:
	if _fetching or not night.postman.alive:
		return
	_fetching = true
	var r := run
	night.hud.black = 1.0
	await wait(0.42, r)
	night.postman.health = maxf(night.postman.health - 15.0, 20.0)
	var h := night.postman.health
	stand(mark)
	night.postman.health = h
	night.sound.flat("n_back", 0.7)
	await wait(0.08, r)
	night.hud.black = 0.0
	_fetching = false

var _fetching := false


func stand(mark: String) -> void:
	if mark != "":
		night.postman.stand_at(night.place.marks[mark])
	night.postman.frozen = false
	night.postman.riding = false


# --- little helpers -------------------------------------------------------------------------------------------------------------------------------

func foe(kind: String, mark: String, more := {}) -> NightFoe:
	var t: Transform3D = night.place.marks[mark]
	if not more.has("yaw"):
		more["yaw"] = t.basis.get_euler().y
	return night.foes.spawn(kind, t.origin, more)


## Crumples come from somewhere, one after another, with a push.
func pour(n: int, from: Vector3, push: Vector3, gap: float, r: int, wide := 0.6, letter := -1) -> void:
	for i in n:
		var side := push.cross(Vector3.UP).normalized() * randf_range(-wide, wide)
		var more := {"push": push * randf_range(0.75, 1.2) + side * 2.5 + Vector3(0, randf_range(0, 1.5), 0)}
		if letter >= 0:
			more["letter"] = letter
		night.foes.spawn("crumple", from + side, more)
		night.fx.scraps(from + Vector3(0, 0.5, 0), push.normalized() + Vector3(0, 0.4, 0), 5, [Color("f3e6cc"), Color("fffdf4")], 0.10, 5.0)
		if gap > 0.0:
			await wait(gap * randf_range(0.7, 1.3), r)


func shutter(id: String, piece: String, set_: int, front: float, high := 5.4) -> Door:
	var d := Door.new()
	d.mover = night.place.movers[id]
	d.how = "up"
	d.high = high
	d.stiff = 9.0                                      # up in 1.6 seconds, then it bumps
	d.damp = 5.6
	d.scenery = night.scenery[set_]
	var at := d.mover.home.origin - Vector3(0, d.mover.size.y * 0.5, 0)
	var home := d.scenery.claim_one(piece, Transform3D(Basis(Vector3.UP, deg_to_rad(front - 180.0)), at))
	home.origin.y = at.y
	d.pieces = [[piece, home, 1.0]]
	var mesh: Mesh = d.scenery.troupe.kit.meshes.get(piece) if d.scenery.troupe else null
	if mesh:
		d.each = snappedf(mesh.get_aabb().end.y, 0.01)
	doors.append(d)
	return d


## hinge: x, y, z as in the plan; front: the way its front looks; sense: 1 opens to the left, -1 to the right, seen from its front.
func leaf(id: String, piece: String, set_: int, hinge: Vector3, front: float, sense: float, mover := true) -> Door:
	var d := Door.new()
	d.mover = night.place.movers[id] if mover else null
	d.how = "swing"
	d.scenery = night.scenery[set_]
	var home := Transform3D(Basis(Vector3.UP, deg_to_rad(front - 180.0)), Vector3(hinge.x, hinge.z, -hinge.y))
	if not _rest.has(piece):
		_rest[piece] = d.scenery.claim(piece)
	for t: Transform3D in _rest[piece]:                          # the workshop knows it to the centimetre
		if t.origin.distance_to(home.origin) < 0.6:
			home = t
	d.pieces = [[piece, home, sense]]
	doors.append(d)
	return d

var _rest := {}


func draw_doors() -> void:
	for d in doors:
		var s := d.scenery
		if s:
			s.more.append(func(_dt: float) -> void: d.draw())
