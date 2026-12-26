class_name NightArms
extends Node3D
## Both hands and what they hold. Three things are laid over each other: where the weapon is held (hip, sights, running), what the
## body does to it (steps, breath, turning, landing, the kick of a shot, a wall in the way), and what the hands are busy with
## (loading, stamping, taking something up). The last is written down as keys on a time line, below.
##
## Everything stands in front of the eye in real size, then is drawn five times smaller and five times nearer: it looks the same and
## never sticks into a wall.

signal fired(gun: String, from: Vector3, dirs: Array)
signal stamped(from: Vector3, dir: Vector3)
signal heard(id: String, vol: float, pitch: float)
signal dropped(piece: String, at: Transform3D, vel: Vector3)      ## an empty that falls to the floor
signal emptied

const FOV := 55.0                                ## the hands are seen with this, whatever the eye does
const NEARER := 0.2

const GUNS := {
	"stapler": {"room": 40, "gap": 0.090, "auto": true, "hip": Vector3(0.250, -0.400, -0.66), "tilt": Vector3(1.5, 2.0, -2.0), "sights": 0.60,
		"wide": Vector2(0.85, 2.6), "aimed": Vector2(0.10, 0.45), "bloom": 0.17, "calm": 5.0},
	"popper": {"room": 2, "gap": 0.26, "auto": false, "hip": Vector3(0.260, -0.390, -0.62), "tilt": Vector3(2.0, 3.0, -4.0), "sights": 0.62,
		"wide": Vector2(4.6, 4.6), "aimed": Vector2(3.4, 3.4), "bloom": 0.0, "calm": 5.0},
}

## Time lines. A row is [seconds, value]; between two rows the value glides, "!" as a third entry lets it snap.
##   gun:  [aside, up, back, about x, about y, about z]    metres and degrees, on top of how it is held
##   open: how far the arm or the barrels are open, 0 .. 1
##   left: where the left hand is: a place on the weapon, or "away" (below the picture)
##   curl: how its fingers are bent;   load: what it carries;   slide: how far the new one is in, 0 .. 1
##   say:  sounds;   at "full" the weapon is loaded, at "free" one may shoot again
const LINES := {
	"stapler_load": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.16, [-0.05, 0.06, 0.02, 14, -6, 24]], [0.30, [-0.06, 0.08, 0.03, 20, -9, 30]], [0.86, [-0.06, 0.075, 0.03, 17, -9, 28]], [0.95, [-0.055, 0.060, 0.02, 13, -7, 25]],
			[1.06, [-0.03, 0.035, 0.0, 6, -3, 10]], [1.13, [-0.01, -0.02, 0.03, -4, 0, 1]], [1.30, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.17, 0.0], [0.27, 1.10], [0.33, 0.94], [0.40, 1.0], [0.98, 1.0], [1.10, 0.0]],
		"left": [[0.0, "grip"], [0.05, "grip"], [0.15, "latch"], [0.20, "latch"], [0.40, "away"], [0.52, "away"], [0.74, "strip"], [0.88, "strip_in"], [0.96, "top"], [1.10, "top_shut"], [1.27, "grip"]],
		"curl": [[0.0, "grip"], [0.13, "push"], [0.22, "push"], [0.42, "rest"], [0.54, "pinch"], [0.88, "pinch"], [0.95, "flat"], [1.10, "flat"], [1.26, "grip"]],
		"load": [[0.50, "strip"], [0.88, ""]],
		"slide": [[0.74, 0.0], [0.88, 1.0]],
		"say": [[0.15, "n_st_latch"], [0.19, "n_st_open"], [0.30, "n_st_out"], [0.69, "n_st_in"], [1.085, "n_st_shut"]],      # each a little early: that is where the click sits in it
		"drop": [[0.30, "st_empty"]], "full": 0.90, "free": 1.22, "end": 1.32},
	"stapler_quick": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.14, [-0.04, 0.05, 0.02, 12, -5, 20]], [0.26, [-0.05, 0.065, 0.03, 16, -8, 26]], [0.68, [-0.05, 0.06, 0.03, 14, -8, 24]], [0.86, [-0.02, 0.02, 0.0, 4, -2, 7]],
			[0.92, [-0.01, -0.02, 0.03, -4, 0, 1]], [1.08, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.13, 0.0], [0.22, 1.08], [0.28, 0.95], [0.34, 1.0], [0.78, 1.0], [0.89, 0.0]],
		"left": [[0.0, "grip"], [0.03, "grip"], [0.12, "latch"], [0.16, "latch"], [0.31, "away"], [0.38, "away"], [0.56, "strip"], [0.68, "strip_in"], [0.76, "top"], [0.89, "top_shut"], [1.05, "grip"]],
		"curl": [[0.0, "grip"], [0.10, "push"], [0.18, "push"], [0.33, "rest"], [0.42, "pinch"], [0.68, "pinch"], [0.75, "flat"], [0.89, "flat"], [1.04, "grip"]],
		"load": [[0.36, "strip"], [0.68, ""]],
		"slide": [[0.56, 0.0], [0.68, 1.0]],
		"say": [[0.12, "n_st_latch"], [0.14, "n_st_open"], [0.49, "n_st_in"], [0.875, "n_st_shut"]],
		"full": 0.70, "free": 1.00, "end": 1.10},
	"popper_load": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.10, [-0.03, 0.02, 0.05, 8, -4, -6]], [0.24, [-0.07, 0.03, 0.05, 20, -14, -20]], [0.74, [-0.07, 0.035, 0.05, 21, -14, -21]], [0.80, [-0.07, 0.02, 0.03, 17, -13, -19]],
			[0.90, [-0.04, -0.01, 0.02, 4, -6, -8]], [0.98, [0.0, 0.05, 0.04, 13, 0, 0]], [1.18, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.06, 0.0], [0.17, 1.10], [0.24, 0.95], [0.30, 1.0], [0.85, 1.0], [0.95, 0.0]],
		"left": [[0.0, "grip"], [0.08, "grip"], [0.26, "away"], [0.38, "away"], [0.62, "breech"], [0.76, "breech_in"], [0.86, "breech_out"], [1.10, "grip"]],
		"curl": [[0.0, "grip"], [0.20, "rest"], [0.36, "pinch"], [0.74, "pinch"], [0.84, "flat"], [1.08, "grip"]],
		"load": [[0.34, "poppers"], [0.76, ""]],
		"slide": [[0.62, 0.0], [0.76, 1.0]],
		"say": [[0.08, "n_pp_open"], [0.17, "n_pp_out"], [0.57, "n_pp_in"], [0.94, "n_pp_shut"]],
		"drop": [[0.17, "pp_spent"], [0.19, "pp_spent"]], "full": 0.78, "free": 1.02, "end": 1.20},
	"take": {                                        # something new: one has a good look at it
		"gun": [[0.0, [0.02, -0.55, 0.10, -30, 24, 18]], [0.34, [-0.16, 0.10, 0.02, 10, 52, -10]], [0.72, [-0.18, 0.12, 0.02, 14, 64, -14]], [1.05, [-0.12, 0.10, 0.0, 30, 10, 34]], [1.40, [-0.10, 0.09, 0.0, 26, -4, 40]], [1.72, [0, 0.01, 0.03, 4, 0, 0]], [1.90, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.98, 0.0], [1.10, 0.55], [1.24, 0.42], [1.36, 0.5], [1.46, 0.0]],
		"left": [[0.0, "away"], [0.30, "away"], [0.50, "top"], [0.95, "top"], [1.34, "top"], [1.46, "top_shut"], [1.75, "grip"]],
		"curl": [[0.0, "rest"], [0.5, "flat"], [1.46, "flat"], [1.72, "grip"]],
		"say": [[1.02, "n_st_open"], [1.45, "n_st_shut"]], "free": 1.70, "end": 1.90},
	"draw": {
		"gun": [[0.0, [0.05, -0.42, 0.08, -34, 10, 16]], [0.17, [0.0, 0.02, 0.0, 5, -1, -2]], [0.30, [0, 0, 0, 0, 0, 0]]],
		"left": [[0.0, "away"], [0.08, "away"], [0.25, "grip"]], "curl": [[0.0, "rest"], [0.25, "grip"]], "free": 0.20, "end": 0.32},
	"away": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.14, [0.05, -0.44, 0.10, -34, 12, 14]]],
		"left": [[0.0, "grip"], [0.12, "away"]], "curl": [[0.0, "grip"], [0.10, "rest"]], "free": 9.0, "end": 0.14},
	"admire": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.35, [-0.14, 0.08, 0.0, 8, 58, -12]], [1.15, [-0.15, 0.09, 0.0, 12, 66, -8]], [1.55, [-0.10, 0.09, 0.0, 20, -30, 46]], [2.25, [-0.10, 0.09, 0.0, 22, -36, 50]], [2.65, [0, 0, 0, 0, 0, 0]]],
		"left": [[0.0, "grip"], [0.30, "top"], [1.3, "top"], [1.7, "away"], [2.3, "away"], [2.6, "grip"]], "curl": [[0.0, "grip"], [0.3, "flat"], [1.6, "rest"], [2.6, "grip"]], "free": 0.0, "end": 2.65},
}
const BLOW := 0.115                              ## the stamp strikes after so many seconds
const BLOW_END := 0.44

var postman: Postman
var troupe: NightTroupe
var hand := HandKit.new()
var rig := {}
var gun := ""
var owned := {}
var left := {"stapler": 40, "popper": 2}
var aim := 0.0
var line := ""                                   ## the time line that runs
var line_t := 0.0
var bloom := 0.0
var shown := 1.0                                 ## 0: both hands are out of the picture
var put_away := false                            ## the shift is over: they sink out of it
var _sunk := 0.0
var blow := -1.0                                 ## seconds since the stamp was swung
var can_stamp := false
var near_plate := false                          ## a STAMP HERE is in front of you
var flash_t := 9.0
var muzzle := Transform3D.IDENTITY               ## in the world, as drawn
var _next := ""
var _cool := 0.0
var _said := 0
var _shed := 0
var _full := false
var _struck := false
var _chomp := 0.0                                ## the arm of the stapler comes down
var _kick := Vector3.ZERO                        ## the weapon jumps: back, up (degrees), aside (degrees)
var _kick_v := Vector3.ZERO
var _sway := Vector2.ZERO
var _sway_v := Vector2.ZERO
var _run := 0.0
var _wall := 0.0
var _breath := 0.0
var _charm := Vector2.ZERO
var _charm_v := Vector2.ZERO
var _barrel := 0                                 ## which popper went off last
var _ring := [0.0, 0.0]
var _was_vel := Vector3.ZERO
var _spare := {}


func _init() -> void:
	var s := NightSet.get_set("night_arms")
	rig = s.data
	hand = HandKit.new(rig)
	troupe = NightTroupe.new(s, s.own({"haze": 0.0, "lift": 0.10}) if not s.mats.is_empty() else [])
	add_child(troupe)


# --- what one can do with them ----------------------------------------------------------------------------------------------------------

func take(id: String) -> void:
	owned[id] = true
	left[id] = int(GUNS[id].room)
	gun = id
	_start("take")
	heard.emit("n_pick", 0.9, 1.0)


func swap_to(id: String) -> void:
	if not owned.has(id) or id == gun and _next == "" or line == "take":
		return
	_next = id
	_start("away")


func busy() -> bool:
	return line != "" and line != "admire" and line_t < float(LINES[line].get("free", 0.0))


func loading() -> bool:
	return line.ends_with("_load") or line.ends_with("_quick")


func load_up() -> void:
	if gun == "" or loading() or line == "away" or line == "take" or int(left[gun]) >= int(GUNS[gun].room):
		return
	_start("popper_load" if gun == "popper" else ("stapler_load" if int(left[gun]) == 0 else "stapler_quick"))


func _start(id: String) -> void:
	line = id
	line_t = 0.0
	_said = 0
	_shed = 0
	_full = false


func swing() -> void:
	if blow >= 0.0 and blow < BLOW_END * 0.82 or not can_stamp:
		return
	if loading() and not _full:                       # the hand is needed elsewhere: the loading waits
		line = ""
	blow = 0.0
	_struck = false
	heard.emit("n_swing", 0.7, randf_range(0.95, 1.06))


## Turns the view into where shots go: first the keys, then the shot, then the picture. Returns true if something went off.
func think(dt: float, keys: NightKeys) -> void:
	_cool = maxf(_cool, 0.0) - dt if _cool > 0.0 else -dt      # what is left of the last frame counts: the same rhythm on every machine
	flash_t += dt
	bloom = maxf(bloom - dt * (float(GUNS[gun].calm) if gun != "" else 5.0) * 0.55, 0.0)
	if keys.just("stamp"):
		swing()
	if gun == "":
		aim = 0.0
		return
	if keys.just("swap") or keys.just("one") or keys.just("two"):
		if keys.just("one"):
			swap_to("stapler")
		elif keys.just("two"):
			swap_to("popper")
		elif owned.size() > 1:
			swap_to("popper" if gun == "stapler" else "stapler")
	if keys.just("reload"):
		if int(left[gun]) >= int(GUNS[gun].room) and line == "":
			_start("admire")
		else:
			load_up()
	if keys.just("admire") and line == "":
		_start("admire")
	var d: Dictionary = GUNS[gun]
	var want: bool = keys.is_held("fire") if d.auto else keys.just("fire")
	if want and line == "admire":
		line = ""
	var ready_ := not busy() and _cool <= 0.0 and blow < 0.0 or blow > BLOW_END * 0.8 and not busy() and _cool <= 0.0
	if want and ready_:
		if int(left[gun]) > 0:
			if postman.running and _run > 0.35:
				_cool = 0.09                              # the weapon has to come round first
				_run = minf(_run, 0.30)
			else:
				_shoot(d)
		elif keys.just("fire"):
			heard.emit("n_dry", 0.7, 1.0)
			_cool = 0.18
			load_up()
	elif want and int(left[gun]) == 0 and line == "" and _cool <= 0.0:
		load_up()
	var to := 1.0 if keys.is_held("aim") and not busy() and blow < 0.0 and not postman.frozen else 0.0
	aim = move_toward(aim, to, dt * (7.5 if to > 0.0 else 8.5))
	postman.aim = aim


func _shoot(d: Dictionary) -> void:
	line = "" if line == "admire" or line_t > float(LINES[line].get("free", 0.0) if line != "" else 0.0) else line
	left[gun] = int(left[gun]) - 1
	_cool += float(d.gap)
	var w := (d.wide as Vector2).lerp(d.aimed, aim)
	var spread := deg_to_rad(lerpf(w.x, w.y, clampf(bloom, 0.0, 1.0)) * (1.0 + 0.5 * postman.speed_share * (1.0 - aim)))
	var b := postman.cam.global_basis
	var dirs := []
	if gun == "stapler":
		var a := randf() * TAU
		var k := sqrt(randf()) * tan(spread)
		dirs.append((-b.z + b.x * cos(a) * k + b.y * sin(a) * k).normalized())
		_chomp = 1.0
		_kick_v += Vector3(1.55, 62.0, randf_range(-30, 30)) * lerpf(1.0, 0.55, aim)
		postman.push_view(0.115 * lerpf(1.0, 0.75, aim), randf_range(-0.05, 0.05))
		heard.emit("n_staple_" + "abc"[randi() % 3], 0.9, randf_range(0.95, 1.05) + 0.10 * (1.0 if int(left[gun]) < 6 else 0.0))
	else:
		_barrel = 1 - _barrel
		_ring[_barrel] = 1.0
		for i in 16:                                     # evenly thrown, not by luck: a ring in a ring
			var a := i * 2.399963 + randf() * 0.5
			var k := sqrt((i + 0.5) / 16.0) * tan(spread)
			dirs.append((-b.z + b.x * cos(a) * k + b.y * sin(a) * k).normalized())
		_kick_v += Vector3(5.6, 270.0, randf_range(-60, 60)) * lerpf(1.0, 0.75, aim)
		postman.push_view(0.62, randf_range(-0.12, 0.12))
		postman.shake(0.55)
		heard.emit("n_pop_" + "ab"[_barrel], 1.0, randf_range(0.96, 1.04))
	bloom = minf(bloom + float(d.bloom), 1.0)
	flash_t = 0.0
	fired.emit(gun, postman.cam.global_position, dirs)
	if int(left[gun]) == 0:
		emptied.emit()


# --- every frame, after the eye has found its place ---------------------------------------------------------------------------------------

func tick(dt: float) -> void:
	var p := postman
	# the body
	_run = move_toward(_run, 1.0 if p.running and p.speed_share > 0.55 and not busy() and blow < 0.0 and flash_t > 0.22 else 0.0, dt * 5.0)
	_breath += dt
	var t := Vector2(p.keys.turn.x, p.keys.turn.y) / maxf(dt, 0.004)
	_sway_v += ((-t * 0.011).limit_length(0.075) - _sway) * 230.0 * minf(dt, 0.03) - _sway_v * 21.0 * minf(dt, 0.03)
	_sway += _sway_v * minf(dt, 0.03)
	var n := clampi(ceili(dt / 0.008), 1, 5)
	for i in n:
		_kick_v += (-_kick * Vector3(420, 330, 260) - _kick_v * Vector3(27, 23, 20)) * minf(dt, 0.04) / n
		_kick += _kick_v * minf(dt, 0.04) / n
	_chomp = move_toward(_chomp, 0.0, dt * 17.0)
	for i in 2:
		_ring[i] = move_toward(_ring[i], 0.0, dt * 7.0)
	var ahead := p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p.face(), p.face() + p.look_dir() * 1.7, NightPlace.WORLD | NightPlace.MOVING)) if gun != "" else {}
	var near := 0.0 if ahead.is_empty() else clampf((1.65 - p.face().distance_to(ahead.position)) / 0.9, 0.0, 1.0)
	_wall = lerpf(_wall, near * (1.0 - 0.5 * aim), 1.0 - exp(-dt * 12.0))
	_sunk = move_toward(_sunk, 1.0 if put_away else 0.0, dt * 0.9)
	if line != "":
		_play(dt)
	if blow >= 0.0:
		blow += dt
		if blow > BLOW and not _struck:
			_struck = true
			stamped.emit(p.cam.global_position, p.look_dir())
		if blow > BLOW_END:
			blow = -1.0
	_draw_all(dt)


func _play(dt: float) -> void:
	var l: Dictionary = LINES[line]
	line_t += dt
	var say: Array = l.get("say", [])
	while _said < say.size() and line_t >= float(say[_said][0]):
		if not (line == "take" and gun == "popper"):
			heard.emit(say[_said][1], 0.8, 1.0)
		else:
			heard.emit(["n_pp_open", "n_pp_shut"][mini(_said, 1)], 0.8, 1.0)
		if String(say[_said][1]) in ["n_st_shut", "n_pp_shut"]:
			_kick_v += Vector3(-1.2, -70.0, 25.0)
			postman.push_view(-0.10, 0.03)
		_said += 1
	var shed: Array = l.get("drop", [])
	while _shed < shed.size() and line_t >= float(shed[_shed][0]):
		var b := postman.cam.global_basis
		var seat := _on_gun("seat%d" % _shed) if gun == "popper" else _on_gun("strip")
		dropped.emit(shed[_shed][1], _to_world(seat), b * Vector3(1.6 + 0.8 * _shed, 2.4 + 0.5 * _shed, 1.7) + postman.velocity * 0.8)
		_shed += 1
	if l.has("full") and not _full and line_t >= float(l.full):
		_full = true
		left[gun] = int(GUNS[gun].room)
	if line_t >= float(l.end):
		var was := line
		line = ""
		if was == "away" and _next != "":
			gun = _next
			_next = ""
			_start("draw")


# --- time lines -----------------------------------------------------------------------------------------------------------------------------

static func _ease(u: float) -> float:
	return u * u * (3.0 - 2.0 * u)


## A number, or a row of numbers.
static func _at(rows: Array, t: float) -> Variant:
	if t <= float(rows[0][0]):
		return rows[0][1]
	for i in rows.size() - 1:
		if t < float(rows[i + 1][0]):
			var u := _ease((t - float(rows[i][0])) / maxf(float(rows[i + 1][0]) - float(rows[i][0]), 0.0001))
			var a: Variant = rows[i][1]
			var b: Variant = rows[i + 1][1]
			if a is Array:
				var out := []
				for k in a.size():
					out.append(lerpf(a[k], b[k], u))
				return out
			return lerpf(a, b, u)
	return rows[-1][1]


## Two names and how far from one to the other.
static func _between(rows: Array, t: float) -> Array:
	if t <= float(rows[0][0]):
		return [rows[0][1], rows[0][1], 0.0]
	for i in rows.size() - 1:
		if t < float(rows[i + 1][0]):
			return [rows[i][1], rows[i + 1][1], _ease((t - float(rows[i][0])) / maxf(float(rows[i + 1][0]) - float(rows[i][0]), 0.0001))]
	return [rows[-1][1], rows[-1][1], 0.0]


static func _last(rows: Array, t: float) -> String:
	var out := ""
	for r: Array in rows:
		if t >= float(r[0]):
			out = r[1]
	return out


# --- putting it together -------------------------------------------------------------------------------------------------------------------------

var _gun := Transform3D.IDENTITY                  ## the weapon in front of the eye, metres
var _open := 0.0


func _rig(what: String, fallback: Variant) -> Variant:
	return (rig.get(gun, {}) as Dictionary).get(what, fallback)


func _s() -> float:
	return hand.scale


## How the weapon would have to stand so that one looks along its sights.
func _sights(far: float) -> Transform3D:
	var a: Array = _rig("aim", [[0, 2.0, 2.4], [0, 11.0, 2.4]])
	var rear := HandKit.v(a[0], _s())
	var front := HandKit.v(a[1], _s())
	var b := Basis.looking_at(front - rear, Vector3.UP).inverse()
	return Transform3D(b, Vector3(0, 0, -far) - b * rear)


## A place on the weapon as a transform in the weapon's space.
func _on_gun(what: String) -> Transform3D:
	var s := _s()
	match what:
		"seat0", "seat1":
			var q: Array = _rig("seats", [[-0.75, 0.6, 0.5], [0.75, 0.6, 0.5]])
			return _barrels() * Transform3D(Basis.IDENTITY, HandKit.v(q[0 if what == "seat0" else 1], s))
		"strip":
			return _channel() * Transform3D(Basis.IDENTITY, HandKit.v(_rig("strip_at", [0, 10.0, 0.9]), s))
	return Transform3D.IDENTITY


func _arm() -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT, deg_to_rad(68.0 * _open - 6.5 * _chomp)), Vector3.ZERO)


func _channel() -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT, deg_to_rad(14.0 * _open - 2.0 * _chomp)), Vector3.ZERO)


func _barrels() -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-48.0 * _open)), Vector3.ZERO)


func _grip(which: String) -> Array:
	var g: Dictionary = _rig("grip_" + which, {"wrist": [0.2, -0.6, -2.4], "turn": [48, 0, -4]} if which == "r" else {"wrist": [-0.6, 5.2, -1.6], "turn": [30, 40, 20]})
	return [Transform3D(HandKit.turned(g.get("turn", [0, 0, 0])), HandKit.v(g.get("wrist", [0, 0, 0]), _s())), g.get("curl", HandKit.POSES.fist if which == "r" else HandKit.POSES.rest)]


## Where the left hand goes, in front of the eye.
func _left_at(what: String) -> Transform3D:
	var s := _s()
	var palm_in := Basis.from_euler(Vector3(0.5, -0.9, 0.9))
	match what:
		"away":
			return Transform3D(Basis.from_euler(Vector3(0.7, -0.5, 0.5)), Vector3(-0.34, -0.86, -0.42))
		"grip":
			return _gun * (_grip("l")[0] as Transform3D)
		"latch":
			return _gun * Transform3D(Basis.from_euler(Vector3(0.25, -0.75, 0.95)), HandKit.v(_rig("latch_at", [0, -0.6, 1.6]), s) + Vector3(-0.10, 0.10, 0.17))
		"strip", "strip_in":
			var at := _on_gun("strip")
			var back := 0.52 if what == "strip" else 0.14
			var up := 0.10 if what == "strip" else 0.02
			return _gun * at * Transform3D(Basis.from_euler(Vector3(-0.15, -0.55, 1.05)), Vector3(-0.21, 0.13 + up, back + 0.16))
		"top":
			return _gun * _arm() * Transform3D(Basis.from_euler(Vector3(-0.10, -0.55, 0.25)), Vector3(-0.13, 0.30, -0.30))
		"top_shut":
			return _gun * _arm() * Transform3D(Basis.from_euler(Vector3(-0.22, -0.50, 0.20)), Vector3(-0.12, 0.25, -0.32))
		"breech", "breech_in", "breech_out":
			var mid := _on_gun("seat0").interpolate_with(_on_gun("seat1"), 0.5)
			var away: float = {"breech": 0.52, "breech_in": 0.26, "breech_out": 0.42}[what]
			return _gun * mid * Transform3D(Basis.from_euler(Vector3(0.10, -0.12, 0.35)), Vector3(-0.06, 0.12, away + 0.12))
	return Transform3D(palm_in, Vector3(-0.3, -0.8, -0.4))


func _curl(what: String) -> Dictionary:
	if what == "grip":
		return _grip("l")[1]
	return HandKit.POSES.get(what, HandKit.POSES.rest)


func _to_world(t: Transform3D) -> Transform3D:
	var c := postman.cam.global_transform
	var k := tan(deg_to_rad(postman.cam.fov) * 0.5) / tan(deg_to_rad(FOV) * 0.5)
	return c * Transform3D(Basis.from_scale(Vector3(k, k, 1.0) * NEARER), Vector3.ZERO) * _gun * t


func _draw_all(dt: float) -> void:
	troupe.begin()
	var c := postman.cam.global_transform
	var k := tan(deg_to_rad(postman.cam.fov) * 0.5) / tan(deg_to_rad(FOV) * 0.5)
	var root := c * Transform3D(Basis.from_scale(Vector3(k, k, 1.0) * NEARER), Vector3.ZERO) * Transform3D(Basis(Vector3.RIGHT, -0.5 * _sunk * _sunk), Vector3(0, -0.75 * _sunk * _sunk, 0))
	if _sunk >= 1.0:
		troupe.flush()
		return
	var steady: float = 1.0 if bool(Game.setting("shake")) else 0.35
	var a := postman._bob * TAU
	var go := clampf(postman.speed_share * 1.2, 0.0, 1.0) * (1.0 - 0.88 * aim) * steady
	if gun != "" and shown > 0.0:
		var d: Dictionary = GUNS[gun]
		var hip := Transform3D(Basis.from_euler(Vector3(deg_to_rad(d.tilt.x), deg_to_rad(d.tilt.y), deg_to_rad(d.tilt.z))), d.hip)
		var e := _ease(aim)
		var held := hip.interpolate_with(_sights(d.sights), e)
		held.origin += Vector3(-0.035 * sin(e * PI), -0.02 * sin(e * PI), 0.0)
		# running: across the body
		var r := _ease(_run)
		held = held.interpolate_with(Transform3D(Basis.from_euler(Vector3(-0.20, 0.95, 0.20)), Vector3(0.20, -0.42, -0.50)), r)
		_open = 0.0
		var off := Transform3D.IDENTITY
		if line != "":
			var l: Dictionary = LINES[line]
			var g: Array = _at(l.gun, line_t)
			off = Transform3D(Basis.from_euler(Vector3(deg_to_rad(g[3]), deg_to_rad(g[4]), deg_to_rad(g[5]))), Vector3(g[0], g[1], g[2]))
			if l.has("open"):
				_open = _at(l.open, line_t)
		# steps, breath, turning, landing, crouching, a wall
		var still := 1.0 - 0.8 * aim
		var body := Vector3(sin(a) * 0.022 * go + sin(_breath * 0.9) * 0.0035 * still, -absf(cos(a)) * 0.022 * go + sin(_breath * 1.7) * 0.004 * still, 0.0)
		body += Vector3(_sway.x * 1.0, -_sway.y * 0.9, 0) * lerpf(1.0, 0.35, aim)
		body.y += clampf(postman._dip * 0.10, -0.10, 0.10) + clampf(-postman.velocity.y * 0.0045, -0.05, 0.05) * (0.0 if postman.is_on_floor() else 1.0)
		var tip := Vector3(_sway.y * 1.6 + sin(_breath * 1.3) * 0.004 * still - 0.02 * absf(cos(a)) * go, _sway.x * 1.9 + sin(a) * 0.014 * go, _sway.x * -1.7 + postman._lean * 1.6 + sin(a) * 0.022 * go)
		body += Vector3(0.02, -0.06, 0.24) * _wall
		tip += Vector3(0.62, 0.30, 0.10) * _wall
		body += Vector3(-0.02, 0.015, 0.0) * postman.low * (1.0 - aim)
		tip.z += 0.10 * postman.low * (1.0 - aim)
		if blow >= 0.0:                                  # the stamp needs room
			var u := sin(clampf(blow / BLOW_END, 0.0, 1.0) * PI)
			body += Vector3(0.07, -0.08, 0.06) * u
			tip += Vector3(-0.12, -0.30, -0.25) * u
		var kick := Transform3D(Basis.from_euler(Vector3(deg_to_rad(_kick.y), deg_to_rad(_kick.z * 0.4), deg_to_rad(_kick.z))), Vector3(0, _kick.y * 0.0012, _kick.x))
		_gun = Transform3D(Basis.from_euler(tip), body) * held
		# it turns about the fist, not about its hinge
		var fist := (_grip("r")[0] as Transform3D).origin
		_gun = _gun * Transform3D(Basis.IDENTITY, fist) * off * kick * Transform3D(Basis.IDENTITY, -fist)
		_draw_gun(root * _gun, dt)
		_draw_hands(root, dt)
		var mz: Variant = _rig("muzzle", [0, 11.6, 0.6])
		if gun == "popper":
			mz = (_rig("muzzles", [[-0.75, 7.0, 0.6], [0.75, 7.0, 0.6]]) as Array)[_barrel]
		muzzle = root * _gun * (_barrels() if gun == "popper" else Transform3D.IDENTITY) * Transform3D(Basis.IDENTITY, HandKit.v(mz, _s()))
	elif blow >= 0.0 and shown > 0.0:
		_gun = Transform3D(Basis.IDENTITY, Vector3(0.3, -0.9, -0.4))
		_draw_hands(root, dt)
	troupe.flush()


func _put(id: String, t: Transform3D) -> void:
	troupe.put(id, t, 0.37)


func _draw_gun(g: Transform3D, dt: float) -> void:
	var s := _s()
	if gun == "stapler":
		_put("st_base", g)
		_put("st_arm", g * _arm())
		_put("st_channel", g * _channel())
		var n := int(left.stapler)
		var slide := 1.0
		if loading():
			var l: Dictionary = LINES[line]
			if not _full:
				slide = _at(l.slide, line_t)
				n = 40 if line_t >= float(l.slide[0][0]) else (0 if line_t > 0.28 else n)
		var long := float(_rig("strip_len", 1.0)) * s
		var first := _channel() * Transform3D(Basis.IDENTITY, HandKit.v(_rig("strip_at", [0, 10.4, 0.9]), s))
		for i in ceili(n / 5.0):
			var share := clampf((n - i * 5) / 5.0, 0.2, 1.0)            # the last one gets shorter with every shot
			_put("st_strip", g * first * Transform3D(Basis.from_scale(Vector3(1, 1, share)), Vector3(0, 0, i * long + (1.0 - slide) * 0.55)))
		var back := long * n / 5.0
		if loading() and not _full:
			back = lerpf(0.9, 0.85, slide)
		var pusher := first * Transform3D(Basis.IDENTITY, Vector3(0, 0, back))
		_put("st_pusher", g * pusher)
		var end := (_channel() * HandKit.v(_rig("spring_to", [0, 0.8, 0.9]), s))
		var gap := maxf((end - pusher.origin).length(), 0.02)
		_put("st_spring", g * pusher * Transform3D(Basis(Vector3.UP, PI) * Basis.from_scale(Vector3(1, 1, gap / s)), Vector3.ZERO))
		_put("st_trigger", g * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(16.0 * _chomp)), HandKit.v(_rig("trigger_at", [0, 1.6, -0.6]), s)))
		var press := 0.0
		if loading():
			press = clampf(1.0 - absf(line_t - 0.17) / 0.06, 0.0, 1.0)
		_put("st_latch", g * Transform3D(Basis.IDENTITY, HandKit.v(_rig("latch_at", [0, -0.6, 1.2]), s) + Vector3(0, 0, -press * absf(float(_rig("latch_go", 0.25))) * s)))
		_dangle("st_charm", g, HandKit.v(_rig("charm_at", [-0.8, 0.6, 0.2]), s), dt)
	else:
		_put("pp_stock", g)
		var b := g * _barrels()
		_put("pp_barrels", b)
		var n := int(left.popper)
		var seats: Array = _rig("seats", [[-0.75, 0.6, 0.5], [0.75, 0.6, 0.5]])
		var rings: Array = _rig("rings", [[-0.35, -0.9, -0.6], [0.35, -0.9, -0.6]])
		var out := loading() and line_t > 0.17 and not _full
		for i in 2:
			var fresh_: bool = i != _barrel and n > 0 or n == 2 or _full
			if not out:
				_put(("pp_popper_a" if i == 0 else "pp_popper_b") if fresh_ else "pp_spent", b * Transform3D(Basis.IDENTITY, HandKit.v(seats[i], s)))
			_put("pp_ring", g * Transform3D(Basis.IDENTITY, HandKit.v(rings[i], s) + Vector3(0, 0, 0.045 * _ring[i])))
		_put("pp_latch", g * Transform3D(Basis(Vector3.UP, 0.5 * clampf(_open * 3.0, 0.0, 1.0)), HandKit.v(_rig("latch_at", [0, 0.1, 1.2]), s)))
		_dangle("pp_tassel", g, HandKit.v(_rig("tassel_at", [-0.9, -0.6, -0.4]), s), dt)


## A thing on a string: gravity pulls it, every movement of the hands throws it about.
func _dangle(id: String, g: Transform3D, at: Vector3, dt: float) -> void:
	var acc := (postman.velocity - _was_vel) / maxf(dt, 0.004)
	_was_vel = postman.velocity
	var b := postman.cam.global_basis
	var push := Vector2((b.inverse() * acc).x * 0.10 + _sway_v.x * 9.0 + _kick_v.z * 0.02, (b.inverse() * acc).z * 0.10 + _kick_v.x * 5.0 + _sway_v.y * 4.0)
	var n := clampi(ceili(dt / 0.01), 1, 4)
	for i in n:
		_charm_v += (-_charm * 95.0 - _charm_v * 3.4 - push * 3.0) * minf(dt, 0.04) / n
		_charm += _charm_v * minf(dt, 0.04) / n
	_charm = _charm.limit_length(1.25)
	var p := g * at
	# straight down in the world, whatever the weapon does; the scale of the picture stays
	var size := g.basis.get_scale().x
	var down := Basis(b.x.normalized(), _charm.y) * Basis(b.z.normalized(), _charm.x)
	var facing := Basis.looking_at(Vector3(-b.z.x, 0, -b.z.z).normalized() if absf(b.z.y) < 0.99 else Vector3.FORWARD, Vector3.UP)
	_put(id, Transform3D((down * facing).scaled(Vector3.ONE * size), p))


func _draw_hands(root: Transform3D, _dt: float) -> void:
	var elbow_r := Vector3(0.46, -0.95, 0.10)
	var elbow_l := Vector3(-0.52, -0.92, 0.02)
	if gun != "":
		var g := _grip("r")
		var at: Transform3D = _gun * (g[0] as Transform3D)
		var curl: Dictionary = g[1]
		if _chomp > 0.0 or _ring[0] + _ring[1] > 0.0:            # the finger on the trigger
			var pull := maxf(_chomp, maxf(_ring[0], _ring[1]))
			curl = curl.duplicate()
			var i: Array = curl.get("index", [30, 40, 20])
			curl["index"] = [float(i[0]) + 5.0 * pull, float(i[1]) + 16.0 * pull, float(i[2]) + 9.0 * pull]
		for q: Array in hand.pieces(1.0, at, curl, elbow_r):
			_put(q[0], root * (q[1] as Transform3D))
	# the left hand: on the weapon, busy, or with the stamp
	var t: Transform3D
	var c: Dictionary
	var load_ := ""
	if line != "" and gun != "":
		var l: Dictionary = LINES[line]
		var w := _between(l.left, line_t)
		t = _left_at(w[0]).interpolate_with(_left_at(w[1]), w[2])
		if w[0] != w[1]:                                          # nobody moves a hand along a ruler
			t.origin += Vector3(-0.035, 0.02, 0.035) * sin(float(w[2]) * PI)
		var f := _between(l.curl, line_t)
		c = HandKit.mix(_curl(f[0]), _curl(f[1]), f[2])
		if l.has("load"):
			load_ = _last(l.load, line_t)
	elif gun != "":
		t = _left_at("grip").interpolate_with(Transform3D(Basis.from_euler(Vector3(0.7, -0.4, 0.5)), Vector3(-0.36, -0.60, -0.34)), _ease(_run) * 0.8)
		c = HandKit.mix(_curl("grip"), HandKit.POSES.rest, _run)
	else:
		t = _left_at("away")
		c = HandKit.POSES.rest
	if blow >= 0.0:
		var swing_ := _stamp_at(blow)
		var k := smoothstep(0.0, 0.045, blow) * (1.0 - smoothstep(BLOW_END - 0.13, BLOW_END, blow))
		var st: Dictionary = rig.get("stamp", {})
		var g: Dictionary = st.get("grip_l", {"wrist": [0, -1.6, -0.6], "turn": [0, 0, 0], "curl": HandKit.POSES.fist})
		var wrist := swing_ * Transform3D(HandKit.turned(g.get("turn", [0, 0, 0])), HandKit.v(g.get("wrist", [0, 0, 0]), _s()))
		t = t.interpolate_with(wrist, k)
		c = HandKit.mix(c, g.get("curl", HandKit.POSES.fist), k)
		if k > 0.4:
			_put("rb_stamp", root * swing_)
		load_ = ""
	for q: Array in hand.pieces(-1.0, t, c, elbow_l):
		_put(q[0], root * (q[1] as Transform3D))
	if load_ == "strip":
		var lo := float(_rig("strip_len", 1.0)) * _s()
		var s0 := t * Transform3D(Basis.from_euler(Vector3(0.15, 0.55, -1.05)).orthonormalized(), Vector3(0.05, -0.10, -0.42))
		if line_t >= float(LINES[line].slide[0][0]):
			return                                                  # it is in the rail already, _draw_gun shows it
		for i in 8:
			_put("st_strip", root * s0 * Transform3D(Basis.IDENTITY, Vector3(0, 0, i * lo)))
	elif load_ == "poppers":
		for i in 2:
			var seat := _gun * _on_gun("seat%d" % i)
			var to := seat * Transform3D(Basis.IDENTITY, Vector3(0, 0, 0.30 * (1.0 - float(_at(LINES[line].slide, line_t)))))
			var in_hand := t * Transform3D(Basis.from_euler(Vector3(-0.10, 0.12, -0.35)), Vector3(0.02 + 0.13 * i, -0.09, -0.16))
			var k := smoothstep(float(LINES[line].slide[0][0]) - 0.12, float(LINES[line].slide[0][0]), line_t)
			_put("pp_popper_a" if i == 0 else "pp_popper_b", root * in_hand.interpolate_with(to, k))


## The way of the stamp: from below left, over, and straight on to the middle of the picture.
func _stamp_at(t: float) -> Transform3D:
	var rows := [[0.0, [-0.46, -0.62, -0.30, 50, -20, 30]], [0.055, [-0.36, -0.10, -0.42, 34, -26, 22]], [BLOW, [-0.05, -0.035, -1.02, -4, 0, -5]], [BLOW + 0.07, [-0.05, -0.045, -0.98, -3, 0, -6]],
		[BLOW + 0.16, [-0.22, -0.16, -0.62, 12, -14, 8]], [BLOW_END, [-0.44, -0.72, -0.36, 40, -20, 24]]]
	var g: Array = _at(rows, t)
	return Transform3D(Basis.from_euler(Vector3(deg_to_rad(g[3]), deg_to_rad(g[4]), deg_to_rad(g[5]))), Vector3(g[0], g[1], g[2]))


## How far apart the lines of the cross have to be: degrees.
func spread_now() -> float:
	if gun == "":
		return 0.6
	var w := (GUNS[gun].wide as Vector2).lerp(GUNS[gun].aimed, aim)
	return lerpf(w.x, w.y, clampf(bloom, 0.0, 1.0)) * (1.0 + 0.5 * postman.speed_share * (1.0 - aim))
