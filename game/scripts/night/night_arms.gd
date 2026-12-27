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
	"stapler": {"room": 40, "gap": 0.090, "auto": true, "hip": Vector3(0.215, -0.345, -0.72), "tilt": Vector3(1.5, 2.5, 4.0), "sights": 0.66,
		"wide": Vector2(0.85, 2.6), "aimed": Vector2(0.10, 0.45), "bloom": 0.17, "calm": 5.0},
	"popper": {"room": 2, "gap": 0.26, "auto": false, "hip": Vector3(0.225, -0.390, -0.74), "tilt": Vector3(1.5, 3.0, 3.0), "sights": 0.60,
		"wide": Vector2(4.6, 4.6), "aimed": Vector2(3.4, 3.4), "bloom": 0.0, "calm": 5.0},
}

## Time lines. A row is [seconds, value]; between two rows the value glides.
##   gun:   [aside, up, back, about x, about y, about z]    metres and degrees, on top of how it is held
##   open:  how far the arm or the barrels are open, 0 .. 1;    latch: how far the catch is pressed
##   right, left: where a hand is: a grip on the weapon, on what it carries, or "away" (below the picture)
##   load:  what the left hand carries
##   in:    now it sits: [seconds, how many shots that is]
##   drop:  what falls out;   say: sounds, each a little early, because that is where the click sits in it
##   "free": one may shoot again
const LINES := {
	"stapler_load": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.07, [0.0, -0.012, 0.02, -3, 0, -3]], [0.22, [0.08, 0.13, -0.02, 13, 40, 10]], [0.34, [0.07, 0.115, -0.02, 10, 44, 8]], [0.72, [0.075, 0.125, -0.02, 11, 45, 9]], [0.79, [0.075, 0.105, -0.02, 9, 45, 8]],
			[0.90, [0.06, 0.11, -0.01, 9, 40, 8]], [1.02, [0.03, 0.03, 0.01, -5, 18, 3]], [1.09, [0.02, 0.025, 0.01, -3, 11, 1]], [1.28, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.13, 0.0], [0.23, 1.10], [0.29, 0.94], [0.36, 1.0], [0.82, 1.0], [0.94, 0.50], [1.03, 0.0]],
		"latch": [[0.07, 0.0], [0.12, 1.0], [0.20, 1.0], [0.28, 0.0]],
		"right": [[0.0, "grip"], [0.02, "grip"], [0.11, "open"], [0.17, "open"], [0.30, "grip"]],
		"left": [[0.0, "grip"], [0.03, "grip"], [0.24, "away"], [0.34, "away"], [0.60, "strip"], [0.77, "strip_in"], [0.80, "strip_in"], [0.94, "shut"], [1.07, "shut"], [1.24, "grip"]],
		"load": [[0.26, "strip"], [0.79, ""]], "in": [[0.77, 40]],
		"say": [[0.095, "n_st_latch"], [0.15, "n_st_open"], [0.25, "n_st_out"], [0.585, "n_st_in"], [1.028, "n_st_shut"]],
		"drop": [[0.22, "rest"]], "free": 1.17, "end": 1.29},
	"stapler_quick": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.05, [0.0, -0.01, 0.02, -3, 0, -3]], [0.18, [0.07, 0.12, -0.02, 12, 36, 9]], [0.28, [0.065, 0.11, -0.02, 10, 40, 8]], [0.55, [0.07, 0.115, -0.02, 10, 41, 8]], [0.61, [0.07, 0.097, -0.02, 8, 41, 7]],
			[0.70, [0.05, 0.10, -0.01, 8, 36, 7]], [0.82, [0.03, 0.03, 0.01, -5, 16, 3]], [0.88, [0.02, 0.025, 0.01, -3, 9, 1]], [1.05, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.10, 0.0], [0.19, 1.08], [0.25, 0.95], [0.31, 1.0], [0.63, 1.0], [0.75, 0.48], [0.83, 0.0]],
		"latch": [[0.05, 0.0], [0.09, 1.0], [0.16, 1.0], [0.24, 0.0]],
		"right": [[0.0, "grip"], [0.01, "grip"], [0.085, "open"], [0.14, "open"], [0.25, "grip"]],
		"left": [[0.0, "grip"], [0.02, "grip"], [0.17, "away"], [0.22, "away"], [0.44, "strip"], [0.59, "strip_in"], [0.61, "strip_in"], [0.75, "shut"], [0.86, "shut"], [1.01, "grip"]],
		"load": [[0.19, "strip"], [0.61, ""]], "in": [[0.59, 40]],
		"say": [[0.065, "n_st_latch"], [0.11, "n_st_open"], [0.405, "n_st_in"], [0.818, "n_st_shut"]],
		"drop": [[0.18, "rest"]], "free": 0.94, "end": 1.06},
	"popper_load": {                                 # both, one after the other
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.06, [0.0, 0.01, 0.03, 5, 0, 0]], [0.18, [-0.07, 0.11, 0.0, 22, 10, 14]], [0.42, [-0.075, 0.115, 0.0, 23, 11, 15]], [0.50, [-0.075, 0.105, -0.02, 20, 11, 14]], [0.80, [-0.075, 0.115, 0.0, 23, 11, 15]],
			[0.88, [-0.075, 0.10, -0.02, 19, 10, 14]], [0.95, [-0.06, 0.06, 0.0, 6, 6, 9]], [1.02, [-0.03, 0.09, 0.03, 18, 2, 2]], [1.20, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.07, 0.0], [0.17, 1.10], [0.23, 0.94], [0.29, 1.0], [0.92, 1.0], [1.01, 0.0]],
		"latch": [[0.02, 0.0], [0.06, 1.0], [0.16, 1.0], [0.22, 0.0]],
		"right": [[0.0, "grip"], [0.055, "open"], [0.12, "open"], [0.24, "grip"]],
		"left": [[0.0, "grip"], [0.02, "grip"], [0.17, "away"], [0.22, "away"], [0.40, "shell1"], [0.49, "shell1_in"], [0.52, "shell1_in"], [0.62, "low"], [0.64, "low"], [0.78, "shell0"], [0.87, "shell0_in"], [0.90, "shell0_in"], [1.10, "grip"]],
		"load": [[0.19, "pp_popper_b"], [0.51, ""], [0.62, "pp_popper_a"], [0.89, ""]], "in": [[0.49, 1], [0.87, 2]],
		"say": [[0.01, "n_pp_open"], [0.12, "n_pp_out"], [0.455, "n_pp_in"], [0.835, "n_pp_in"], [1.0, "n_pp_shut"]],
		"drop": [[0.15, 0], [0.17, 1]], "free": 1.10, "end": 1.21},
	"popper_one": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.06, [0.0, 0.01, 0.03, 5, 0, 0]], [0.18, [-0.07, 0.11, 0.0, 22, 10, 14]], [0.42, [-0.075, 0.115, 0.0, 23, 11, 15]], [0.50, [-0.075, 0.10, -0.02, 19, 10, 14]], [0.57, [-0.06, 0.06, 0.0, 6, 6, 9]], [0.64, [-0.03, 0.09, 0.03, 18, 2, 2]], [0.82, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [0.07, 0.0], [0.17, 1.10], [0.23, 0.94], [0.29, 1.0], [0.54, 1.0], [0.63, 0.0]],
		"latch": [[0.02, 0.0], [0.06, 1.0], [0.16, 1.0], [0.22, 0.0]],
		"right": [[0.0, "grip"], [0.055, "open"], [0.12, "open"], [0.24, "grip"]],
		"left": [[0.0, "grip"], [0.02, "grip"], [0.17, "away"], [0.22, "away"], [0.40, "shell0"], [0.49, "shell0_in"], [0.52, "shell0_in"], [0.72, "grip"]],
		"load": [[0.19, "pp_popper_a"], [0.51, ""]], "in": [[0.49, 2]],
		"say": [[0.01, "n_pp_open"], [0.12, "n_pp_out"], [0.455, "n_pp_in"], [0.62, "n_pp_shut"]],
		"drop": [[0.15, 0]], "free": 0.72, "end": 0.83},
	"take": {                                        # something new: one has a good look at it
		"gun": [[0.0, [0.02, -0.55, 0.10, -30, 24, 18]], [0.34, [0.10, 0.17, 0.0, 6, 50, 6]], [0.80, [0.12, 0.18, 0.0, 9, 62, 2]], [1.12, [-0.05, 0.15, -0.02, 20, 10, 24]], [1.42, [-0.07, 0.15, -0.02, 22, -12, 34]], [1.72, [0, 0.01, 0.03, 4, 0, 0]], [1.90, [0, 0, 0, 0, 0, 0]]],
		"open": [[0.0, 0.0], [1.02, 0.0], [1.12, 0.40], [1.22, 0.30], [1.34, 0.34], [1.44, 0.0]],
		"left": [[0.0, "away"], [0.36, "away"], [0.62, "grip"]],
		"say": [[0.98, "n_st_open"], [1.43, "n_st_shut"]], "free": 1.70, "end": 1.90},
	"draw": {
		"gun": [[0.0, [0.05, -0.42, 0.08, -34, 10, 16]], [0.17, [0.0, 0.02, 0.0, 5, -1, -2]], [0.30, [0, 0, 0, 0, 0, 0]]],
		"left": [[0.0, "away"], [0.08, "away"], [0.25, "grip"]], "free": 0.20, "end": 0.32},
	"away": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.14, [0.05, -0.44, 0.10, -34, 12, 14]]],
		"left": [[0.0, "grip"], [0.12, "away"]], "free": 9.0, "end": 0.14},
	"admire": {
		"gun": [[0.0, [0, 0, 0, 0, 0, 0]], [0.38, [0.11, 0.17, 0.0, 6, 54, 4]], [1.20, [0.13, 0.18, 0.0, 9, 66, 0]], [1.62, [-0.06, 0.15, -0.02, 20, -22, 38]], [2.30, [-0.07, 0.16, -0.02, 23, -30, 42]], [2.70, [0, 0, 0, 0, 0, 0]]],
		"left": [[0.0, "grip"], [1.30, "grip"], [1.62, "away"], [2.30, "away"], [2.62, "grip"]], "free": 0.0, "end": 2.70},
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
var _in := 0                                     ## how much of the loading is done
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
var _barrel := 0                                 ## which popper went off last: first the left one, then the right one
var _ring := [0.0, 0.0]
var _was_vel := Vector3.ZERO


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
	return line != "" and (LINES[line] as Dictionary).has("in")


func load_up() -> void:
	if gun == "" or loading() or line == "away" or line == "take" or int(left[gun]) >= int(GUNS[gun].room):
		return
	if gun == "popper":
		_start("popper_one" if int(left[gun]) == 1 else "popper_load")
	else:
		_start("stapler_load" if int(left[gun]) == 0 else "stapler_quick")


func _start(id: String) -> void:
	line = id
	line_t = 0.0
	_said = 0
	_shed = 0
	_in = 0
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
		_barrel = 0 if int(left[gun]) == 1 else 1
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
		var id: String = say[_said][1]
		if line == "take" and gun == "popper":
			id = ["n_pp_open", "n_pp_shut"][mini(_said, 1)]
		heard.emit(id, 0.8, 1.07 if id == "n_pp_in" and _said == 3 else 1.0)
		if id in ["n_st_shut", "n_pp_shut"]:
			_kick_v += Vector3(-1.2, -70.0, 25.0)
			postman.push_view(-0.10, 0.03)
		elif id in ["n_st_open", "n_pp_open"]:
			_kick_v += Vector3(0.5, 26.0, -30.0)
		_said += 1
	var shed: Array = l.get("drop", [])
	while _shed < shed.size() and line_t >= float(shed[_shed][0]):
		_let_fall(shed[_shed][1])
		_shed += 1
	var into: Array = l.get("in", [])
	while _in < into.size() and line_t >= float(into[_in][0]):
		left[gun] = int(into[_in][1])
		_in += 1
		_full = _in == into.size()
		_kick_v += Vector3(-0.5, -34.0, -12.0)               # one feels it go in
	if line_t >= float(l.end):
		var was := line
		line = ""
		if was == "away" and _next != "":
			gun = _next
			_next = ""
			_start("draw")


## A place on the weapon where it would really be: things that fall are things in the world, not in front of the eye.
func _to_world(t: Transform3D) -> Transform3D:
	var c := postman.cam.global_transform
	var k := tan(deg_to_rad(postman.cam.fov) * 0.5) / tan(deg_to_rad(FOV) * 0.5)
	var at := c * Transform3D(Basis.from_scale(Vector3(k, k, 1.0)), Vector3.ZERO) * _gun * t
	return Transform3D(at.basis.orthonormalized(), at.origin)


## The old one falls out: an empty backing, or what was left of the strip; a popper that has been pulled.
func _let_fall(what: Variant) -> void:
	var b := postman.cam.global_basis
	if what is int:
		var i: int = what
		dropped.emit("pp_spent" if i == 0 else "pp_spent_b", _to_world(_seat(i)), b * Vector3(-0.9 + 2.4 * i, 3.1 + 0.4 * i, 2.1) + postman.velocity * 0.8)
		return
	var n := int(left.stapler)
	if n == 0:
		dropped.emit("st_empty", _to_world(_rail(0)), b * Vector3(-1.7, 2.6, -0.6) + postman.velocity * 0.8)
	for i in mini(ceili(n / 5.0), 5):
		dropped.emit("st_strip", _to_world(_rail(i)), b * Vector3(randf_range(-2.2, -0.9), randf_range(1.8, 2.8), randf_range(-0.9, 0.2)) + postman.velocity * 0.8)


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


static func _tip(degrees: float) -> Basis:
	return Basis(Vector3.RIGHT, deg_to_rad(degrees))


## How the weapon would have to stand so that one looks along its sights.
func _sights(far: float) -> Transform3D:
	var a: Array = _rig("aim", [[0, 2.0, 2.4], [0, 11.0, 2.4]])
	var rear := HandKit.v(a[0], _s())
	var front := HandKit.v(a[1], _s())
	var b := Basis.looking_at(front - rear, Vector3.UP).inverse()
	return Transform3D(b, Vector3(0, 0, -far) - b * rear)


func _arm() -> Transform3D:
	return Transform3D(_tip(float(_rig("arm_open", 70.0)) * _open + float(_rig("arm_fire", -6.0)) * _chomp), Vector3.ZERO)


## The rail springs up a little when the lid lets go of it.
func _channel() -> Transform3D:
	return Transform3D(_tip(7.0 * _open - 2.0 * _chomp), Vector3.ZERO)


## Where a strip of five lies in the rail; the first one is next to be shot.
func _rail(i: int) -> Transform3D:
	return _channel() * Transform3D(Basis.IDENTITY, HandKit.v(_rig("strip_at", [0, 10.36, 0.555]), _s()) + Vector3(0, 0, i * float(_rig("strip_len", 0.7)) * _s()))


func _barrels() -> Transform3D:
	return Transform3D(_tip(float(_rig("open", -50.0)) * _open), Vector3.ZERO)


func _seat(i: int) -> Transform3D:
	var q: Array = _rig("seats", [[-0.92, 0.52, 0.95], [0.92, 0.52, 0.95]])
	return _barrels() * Transform3D(Basis.IDENTITY, HandKit.v(q[i], _s()))


# --- hands ----------------------------------------------------------------------------------------------------------------------------------------

## One of the workshop's grips: [where the wrist is, relative to what is held; how the fingers are bent].
func _hold(what: String, of := "") -> Array:
	var g: Dictionary = (rig.get(of if of != "" else gun, {}) as Dictionary).get(what, {})
	if g.is_empty():
		match what:
			"open_r":                                    # up the peg, and the thumb on the catch
				var h := _hold("grip_r")
				var c: Dictionary = (h[1] as Dictionary).duplicate()
				c["thumb"] = [14, -8, 4]
				return [Transform3D(Basis.IDENTITY, Vector3(0.0, 0.062, 0.030)) * (h[0] as Transform3D) * Transform3D(Basis.from_euler(Vector3(0, 0, 0.10)), Vector3.ZERO), c]
			"shut_l":                                    # flat on the lid
				return [Transform3D(Basis.from_euler(Vector3(-0.10, -0.95, 0.30)), Vector3(-0.115, 0.165, -0.62)), HandKit.POSES.flat]
		return [Transform3D.IDENTITY, HandKit.POSES.rest]
	return [Transform3D(HandKit.turned(g.get("turn", [0, 0, 0])), HandKit.v(g.get("wrist", [0, 0, 0]), _s())), g.get("curl", HandKit.POSES.rest)]


## What the left hand is at: the thing itself, in front of the eye, and how it is held.
func _left_thing(what: String) -> Array:
	match what:
		"away":
			return [Transform3D(Basis.from_euler(Vector3(0.7, -0.5, 0.5)), Vector3(-0.36, -0.95, -0.52)), [Transform3D.IDENTITY, HandKit.POSES.rest]]
		"low":                                              # just out of sight, the next one is in the belt
			return [Transform3D(Basis.from_euler(Vector3(0.6, -0.5, 0.6)), Vector3(-0.22, -0.72, -0.62)), [Transform3D.IDENTITY, HandKit.POSES.rest]]
		"strip":
			return [_gun * _rail(0) * Transform3D(_tip(-9.0), Vector3(-0.02, 0.17, 0.05)), _hold("strip_l")]
		"strip_in":
			return [_gun * _rail(0), _hold("strip_l")]
		"shut":
			return [_gun * _arm(), _hold("shut_l")]
		"shell0", "shell1":
			return [_gun * _seat(int(what[5])) * Transform3D(_tip(5.0), Vector3(0, 0.02, 0.44)), _hold("shell_l")]
		"shell0_in", "shell1_in":
			return [_gun * _seat(int(what[5])), _hold("shell_l")]
	return [_gun * _barrels() if gun == "popper" else _gun, _hold("grip_l")]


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
		held = held.interpolate_with(Transform3D(Basis.from_euler(Vector3(0.16, 0.86, 0.34)), Vector3(0.31, -0.425, -0.66)), r)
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
		body += Vector3(sin(a) * 0.030, -absf(cos(a)) * 0.026, 0.0) * r * steady
		tip += Vector3(0.05 * cos(a * 2.0), 0.07 * sin(a), 0.05 * sin(a)) * r * steady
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
		var fist := (_hold("grip_r")[0] as Transform3D).origin
		_gun = _gun * Transform3D(Basis.IDENTITY, fist) * kick * Transform3D(Basis.IDENTITY, -fist)
		_gun = Transform3D(Basis.IDENTITY, off.origin) * _gun * Transform3D(Basis.IDENTITY, fist) * Transform3D(off.basis, Vector3.ZERO) * Transform3D(Basis.IDENTITY, -fist)
		_draw_gun(root * _gun, dt)
		_draw_hands(root)
		var mz: Variant = _rig("muzzle", [0, 11.35, -0.02])
		if gun == "popper":
			mz = (_rig("muzzles", [[-0.92, 5.4, 0.95], [0.92, 5.4, 0.95]]) as Array)[_barrel]
		muzzle = root * _gun * (_barrels() if gun == "popper" else Transform3D.IDENTITY) * Transform3D(Basis.IDENTITY, HandKit.v(mz, _s()))
	elif blow >= 0.0 and shown > 0.0:
		_gun = Transform3D(Basis.IDENTITY, Vector3(0.3, -0.9, -0.4))
		_draw_hands(root)
	troupe.flush()


func _put(id: String, t: Transform3D) -> void:
	troupe.put(id, t, 0.37)


## Has the old one already fallen out, and is the new one not in yet?
func _bare(i := 0) -> bool:
	if not loading():
		return false
	var l: Dictionary = LINES[line]
	for q: Array in l.drop:
		if (q[1] is String or int(q[1]) == i) and line_t >= float(q[0]):
			return _in == 0 if gun == "stapler" or line == "popper_one" else int(left.popper) < 2 - i
	return false


func _draw_gun(g: Transform3D, dt: float) -> void:
	var s := _s()
	if gun == "stapler":
		_put("st_base", g)
		_put("st_arm", g * _arm())
		_put("st_channel", g * _channel())
		var press := 0.0
		if line != "" and LINES[line].has("latch"):
			press = _at(LINES[line].latch, line_t)
		_put("st_latch", g * _arm() * Transform3D(Basis.IDENTITY, HandKit.v(_rig("latch_at", [0, -0.98, 0.3]), s) + Vector3(0, 0, -press * float(_rig("latch_go", 0.13)) * s)))
		var n := 0 if _bare() else int(left.stapler)
		var long := float(_rig("strip_len", 0.7)) * s
		for i in ceili(n / 5.0):
			var share := clampf((n - i * 5) / 5.0, 0.2, 1.0)            # the last one gets shorter with every shot
			_put("st_strip", g * _rail(i) * Transform3D(Basis.from_scale(Vector3(1, 1, share)), Vector3.ZERO))
		# behind them the pusher; it is drawn back while the lid is open
		var room := float(_rig("strips", 8)) * long
		var back := lerpf(long * n / 5.0, room + 0.012, clampf(_open * 1.6, 0.0, 1.0))
		var rail := HandKit.v(_rig("strip_at", [0, 10.36, 0.555]), s)
		_put("st_pusher", g * _channel() * Transform3D(Basis.IDENTITY, rail + Vector3(0, 0, back)))
		var foot := HandKit.v(_rig("spring_at", [0, 0.82, 0.59]), s)
		var coil := foot.z - (rail.z + back + float(_rig("pusher_long", 0.5)) * s)
		_put("st_spring", g * _channel() * Transform3D(Basis.from_scale(Vector3(1, 1, maxf(coil, 0.01) / s)), foot))
		_put("st_trigger", g * Transform3D(_tip(float(_rig("trigger_go", -13.0)) * _chomp), HandKit.v(_rig("trigger_at", [0, 2.72, -1.4]), s)))
		_dangle("st_charm", g, HandKit.v(_rig("charm_at", [-1.05, 9.38, -1.98]), s), dt)
	else:
		_put("pp_stock", g)
		var b := g * _barrels()
		_put("pp_barrels", b)
		var n := int(left.popper)
		var rings: Array = _rig("rings", [[0, -0.36, -1.06], [0, -0.81, -1.47]])
		var hang := HandKit.turned(_rig("ring_turn", [132, 0, 0]))
		for i in 2:
			if not _bare(i):
				var fresh_ := i >= 2 - n
				_put(("pp_popper_a" if i == 0 else "pp_popper_b") if fresh_ else ("pp_spent" if i == 0 else "pp_spent_b"), g * _seat(i))
			# the rings one pulls: two triggers, one behind the other, below the stock
			_put("pp_ring", g * Transform3D(hang, HandKit.v(rings[i], s) + HandKit.v(_rig("ring_go", [0, -0.02, -0.28]), s) * float(_ring[i])))
		var press := 0.0
		if line != "" and LINES[line].has("latch"):
			press = _at(LINES[line].latch, line_t)
		_put("pp_latch", g * Transform3D(_tip(float(_rig("latch_go", 24.0)) * press), HandKit.v(_rig("latch_at", [0, 0.02, 0.74]), s)))
		_dangle("pp_tassel", b, HandKit.v(_rig("tassel_at", [-1.915, 3.84, 0.875]), s), dt)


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


func _draw_hands(root: Transform3D) -> void:
	var e := _ease(aim)
	var elbow_r := Vector3(0.66, -0.83, 0.05).lerp(Vector3(0.40, -0.66, 0.42), e)
	var elbow_l := Vector3(-0.42, -0.92, -0.45).lerp(Vector3(-0.50, -0.74, -0.30), e)
	if gun != "":
		var h := _hold("grip_r")
		var at := _gun * (h[0] as Transform3D)
		var curl: Dictionary = h[1]
		if line != "" and LINES[line].has("right"):                  # up to the catch, and back
			var w := _between(LINES[line].right, line_t)
			var k := lerpf(1.0 if w[0] == "open" else 0.0, 1.0 if w[1] == "open" else 0.0, w[2])
			if k > 0.0:
				var o := _hold("open_r")
				at = at.interpolate_with(_gun * (o[0] as Transform3D), k)
				curl = HandKit.mix(curl, o[1], k)
		var pull := maxf(_chomp, maxf(_ring[0], _ring[1]))
		if pull > 0.0:                                               # the finger on the trigger
			curl = curl.duplicate()
			var i: Array = curl.get("index", [30, 40, 20])
			curl["index"] = [float(i[0]) + 7.0 * pull, float(i[1]) + 12.0 * pull, float(i[2]) + 7.0 * pull]
		for q: Array in hand.pieces(1.0, at, curl, elbow_r):
			_put(q[0], root * (q[1] as Transform3D))
	# the left hand: on the weapon, busy, or with the stamp
	var t: Transform3D
	var c: Dictionary
	var load_ := ""
	if line != "" and gun != "":
		var l: Dictionary = LINES[line]
		var w := _between(l.left, line_t)
		var u := float(w[2])
		var a := _left_thing(w[0])
		var b := _left_thing(w[1])
		var ta := (a[0] as Transform3D) * (a[1][0] as Transform3D)
		var tb := (b[0] as Transform3D) * (b[1][0] as Transform3D)
		t = ta.interpolate_with(tb, u)
		c = HandKit.mix(a[1][1], b[1][1], u)
		if String(w[0]).left(5) != String(w[1]).left(5):            # nobody moves a hand along a ruler, nor with stiff fingers
			t.origin += Vector3(-0.045, 0.015, 0.03) * sin(u * PI)
			c = HandKit.mix(c, HandKit.POSES.open, 0.6 * sin(u * PI))
		if l.has("load"):
			load_ = _last(l.load, line_t)
			if load_ != "":                                        # what it carries is held the way it will be held when it goes in
				var how: Array = _hold("strip_l" if gun == "stapler" else "shell_l")
				c = how[1]
				var thing := t * (how[0] as Transform3D).affine_inverse()
				if load_ == "strip":
					for i in int(_rig("strips", 8)):
						_put("st_strip", root * thing * Transform3D(Basis.IDENTITY, Vector3(0, 0, i * float(_rig("strip_len", 0.7)) * _s())))
				else:
					_put(load_, root * thing)
	elif gun != "":
		var h := _hold("grip_l")
		t = (_gun * (h[0] as Transform3D)).interpolate_with(Transform3D(Basis.from_euler(Vector3(0.7, -0.4, 0.5)), Vector3(-0.40 + 0.05 * sin(postman._bob * TAU), -0.62 - 0.05 * cos(postman._bob * TAU), -0.62)), _ease(_run) * 0.9)
		c = HandKit.mix(h[1], HandKit.POSES.rest, _run)
	else:
		var h := _left_thing("away")
		t = h[0]
		c = HandKit.POSES.rest
	if blow >= 0.0:
		var swing_ := _stamp_at(blow)
		var k := smoothstep(0.0, 0.045, blow) * (1.0 - smoothstep(BLOW_END - 0.13, BLOW_END, blow))
		var h := _hold("grip_l", "stamp")
		t = t.interpolate_with(swing_ * (h[0] as Transform3D), k)
		c = HandKit.mix(c, h[1], minf(k * 1.4, 1.0))
		if k > 0.4:
			_put("rb_stamp", root * swing_)
	for q: Array in hand.pieces(-1.0, t, c, elbow_l):
		_put(q[0], root * (q[1] as Transform3D))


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
