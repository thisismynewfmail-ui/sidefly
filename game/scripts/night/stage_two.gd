class_name StageTwo
extends NightStage
## The Dead Letter Office. A slide, the sorting hall, and the tower from which everything goes up to the Moon.

const BELT := 2.6
const PARCELS := ["pk_a", "pk_b", "pk_c", "pk_d", "pk_e"]
const COLS := 16
const ROWS := 6


class Parcel:
	var id := ""
	var x := 0.0
	var flat := 0.0                                   ## it has been under the stamper
	var yaw := 0.0


var _way := PackedVector3Array()                      ## the chute, in small steps
var _long := PackedFloat32Array()
var _ride := -1.0                                     ## metres along it
var _ride_v := 9.0
var _ride_yaw := 0.0
var _flock := []                                      ## letters that slide along with you
var gate: Door
var iris: Door
var tower: Door
var _moved := 0.0
var _load: Array[Array] = [[], []]
var _press := [0.0, 0.0, 0.0]                          ## stampers: 0 up, 1 down
var _was := [0.0, 0.0, 0.0]
var _lamps_on := 0.0
var _hole := {}                                        ## holes somebody comes out of: their lamp goes wild
var _arms := []
var _sorter := {}
var _lived := {}                                      ## pigeonholes that somebody lives in
var storm: MultiMeshInstance3D
var _storm_mat: ShaderMaterial
var charge := [0.0, 0.0, 0.0]                          ## the three gauges
var _want_charge := [0.0, 0.0, 0.0]
var tube := 0.0                                        ## how much it runs
var _tube_on := false
var hatch := 0.0
var _capsule := 0.0
var _put := {}                                          ## piece -> [{at, yaw, n ...}], as the workshop of the tower has placed them
var _rise := -1.0


func prepare() -> void:
	beats = ["chute", "hall", "belts", "gallery", "tower", "first", "second", "third", "moon"]
	homes = {"chute": "start", "hall": "respawn.hall", "belts": "respawn.hall", "gallery": "respawn.gallery", "tower": "respawn.gallery", "first": "respawn.post", "second": "respawn.post", "third": "respawn.post", "moon": "respawn.post"}
	_smooth()
	gate = shutter("hall.shutter", "shutter_slat", 0, 180.0)
	iris = Door.new()
	iris.mover = night.place.movers["hall.post_door"]
	iris.how = "part"
	iris.scenery = night.scenery[0]
	var f := Transform3D(Basis(Vector3.UP, deg_to_rad(90.0 - 180.0)), Vector3(23.4, 7.0, -39.8))
	iris.pieces = [["iris_l", f * Transform3D(Basis.IDENTITY, Vector3(-0.9, 0, 0)), -1.0], ["iris_r", f * Transform3D(Basis.IDENTITY, Vector3(0.9, 0, 0)), 1.0]]
	iris.stiff = 9.0
	iris.damp = 5.0
	doors.append(iris)
	tower = Door.new()
	tower.mover = night.place.movers["post.door"]
	tower.how = "lift"
	tower.high = 5.2
	tower.stiff = 5.0
	tower.damp = 4.4
	tower.scenery = night.scenery[1]
	doors.append(tower)
	_furnish()
	draw_doors()
	night.plate("hall.plate", 0)
	night.plate("hall.post_plate", 0)
	for i in 3:
		night.plate("post.plate_%d" % i, 1)
	night.hide_letter("hall.secret", "It says: \"The answer is yes.\" No name on it. Somebody is still waiting.")
	night.hide_letter("post.secret", "This one is for me! It says: \"Dear Moon, do you ever sleep?\"")
	seed(11)
	for b in 2:
		for i in 7:
			var p := Parcel.new()
			p.id = PARCELS[randi() % 5]
			p.x = -23.0 + 46.0 * (i + randf_range(0.1, 0.8)) / 7.0
			p.yaw = randf_range(-0.4, 0.4)
			_load[b].append(p)
	randomize()
	_sorter = NightSet.get_set("night_c_x").data.get("sorter", {})
	for q: Array in NightSet.get_set("night_c_x").data.get("busy", []):
		_lived[Vector2i(int(q[0]), int(q[1]))] = true
	for i in 8:
		_arms.append({"t": i * 0.43, "hole": Vector2i(randi() % COLS, randi() % ROWS), "x": randf_range(-6, 6)})
	_make_storm()
	night.scenery[0].more.append(_draw_hall)
	night.scenery[1].more.append(_draw_post)


func before(i: int) -> void:
	var is_ := func(b: String) -> bool: return i >= beats.find(b)
	for id: String in ["stapler", "popper"]:
		if not night.arms.owned.has(id):
			night.arms.owned[id] = true
	if night.arms.gun == "":
		night.arms.gun = "stapler"
	gate.open = 1.0 if is_.call("gallery") else 0.0
	gate.want = gate.open
	iris.open = 1.0 if is_.call("first") else 0.0
	iris.want = iris.open
	tower.open = 0.0
	tower.want = 0.0
	_lamps_on = 1.0 if is_.call("belts") else 0.0
	for k in 3:
		_want_charge[k] = 1.0 if i > beats.find("first") + k else 0.0
		charge[k] = _want_charge[k]
	_tube_on = false
	tube = 0.0
	hatch = 0.0
	night.air.close = 0.0
	night.postman.glance = Vector2.ZERO
	may_look = true
	night.arms.put_away = false
	_rise = -1.0
	_ride = -1.0
	_storm_mat.set_shader_parameter("since", -1.0)


# =============================================================================================================================================
# What happens
# =============================================================================================================================================

func _chute(r: int) -> void:
	var h := night.hud
	h.want = 0.0
	night.postman.stand_at(night.place.marks["start"])
	night.postman.riding = true
	_ride = 0.0
	_ride_v = 7.0
	_ride_yaw = _heading(0.0)
	night.postman.yaw = _ride_yaw
	night.postman.pitch = -0.25
	await wait(0.15, r)
	h.title("Dead Letter Office", "you have been posted")
	await until(func() -> bool: return _ride >= _long[-1] - 0.3, r, 14.0)
	_land()
	h.want = 1.0


func _land() -> void:
	var p := night.postman
	var d := (_way[-1] - _way[-4]).normalized()
	p.riding = false
	p.global_position = _way[-1] + Vector3(0, 0.3, 0)
	p.velocity = d * minf(_ride_v, 11.0) + Vector3(0, 2.0, 0)
	_ride = -1.0
	p.shake(0.6)
	night.sound.flat("n_hit_cloth", 1.0, 0.6)
	night.sound.flat("rustle", 0.9, 0.8)
	night.fx.scraps(_way[-1] + Vector3(0, 0.2, 0), Vector3(0, 1, -0.5), 40, [Color("f3e6cc"), Color("fffdf4"), Color("cfa268"), Color("f0a9a4")], 0.16, 9.0)


func _hall(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("cross the sorting hall", Vector3(0.0, 1.5, -20.5))
	await wait(0.8, r)
	_light_up()
	h.say("They sort all night long. Nobody has told them that nothing is sent off any more.")
	await wait(1.2, r)
	night.sound.flat("n_wave", 0.8)
	await pour(3, pl.at("hall.foe_a") + Vector3(0, 0.6, 0), Vector3(4, 3, 1), 0.35, r)
	await wait(0.8, r)
	await pour(2, pl.at("hall.foe_b") + Vector3(0, 0.6, 0), Vector3(-4, 3, 1), 0.35, r)
	await until(func() -> bool: return night.foes.alive() <= 1 or pl.inside("hall.mid", night.postman.global_position + Vector3(0, 0.6, 0)), r)


func _belts(r: int) -> void:
	var h := night.hud
	var pl := night.place
	_light_up()
	aim_for("cross the sorting hall", Vector3(0.0, 1.5, -20.5))
	var ja := foe("jack", "hall.jack_a", {"hidden": true})
	var jb := foe("jack", "hall.jack_b", {"hidden": true})
	await inside("hall.mid", r)
	h.say("Mind the stampers. They keep time.")
	night.sound.flat("n_wave", 0.9)
	(jb as Jack).hidden = false
	await _holes(4, 1, 0.45, r)
	await down_to(2, r, 16.0)
	(ja as Jack).hidden = false
	await _holes(5, 2, 0.35, r)
	await down_to(0, r)
	night.sound.flat("n_clear", 0.6)
	aim_for("stamp the way up", pl.at("hall.plate"))
	await stamp_on("hall.plate", r)
	night.sound.at("n_gate", pl.at("hall.plate"), 1.0, 1.1)
	gate.want = 1.0
	aim_for("up to the gallery", pl.at("respawn.gallery"))


func _gallery(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("up to the gallery", pl.at("respawn.gallery"))
	await inside("hall.gallery", r)
	night.sound.at("n_sn_step_a", pl.at("hall.snips"), 1.0)
	var s := foe("snips", "hall.snips", {"drop": true, "high": 9.0, "hp": 380.0})
	aim_for("get past the scissors")
	await wait(2.5, r)
	await _holes(3, 4, 0.5, r)
	await until(func() -> bool: return (not is_instance_valid(s) or s.dead) and night.foes.alive() == 0, r)
	night.sound.flat("n_clear", 0.6)


func _tower(r: int) -> void:
	var h := night.hud
	aim_for("stamp the round door", night.place.at("hall.post_plate"))
	await stamp_on("hall.post_plate", r)
	night.sound.at("n_gate", night.place.at("hall.post_plate"), 0.9, 0.8)
	iris.want = 1.0
	await wait(0.5, r)
	tower.want = 1.0
	aim_for("to the Moon post", night.place.at("respawn.post"))
	await inside("post.in", r)
	h.title("The Moon Post", "everything that never arrived")


func _console(k: int, r: int) -> void:
	var id := "post.plate_%d" % k
	await stamp_on(id, r)
	_want_charge[k] = 1.0
	night.sound.at("n_in_beep", night.place.at(id), 0.8, 0.8 + 0.2 * k)
	night.fx.ring(night.place.at("post.hatch") * Vector3(1, 0, 1) + Vector3(0, 8.3, 0), Vector3.UP, 5.0, Color("7dffe0"), 0.8)


func _first(r: int) -> void:
	var h := night.hud
	tower.want = 1.0
	aim_for("stamp the three consoles", night.place.at("post.plate_0"))
	h.say("Three stamps and it wakes up. They will not like it.")
	await _console(0, r)
	tower.want = 0.0
	aim_for("hold on until it is ready")
	night.sound.flat("n_wave", 1.0)
	await _shelves(5, 0.4, r)
	foe("jack", "post.foe_c", {"hidden": false})
	await down_to(0, r)


func _second(r: int) -> void:
	var h := night.hud
	aim_for("stamp the second console", night.place.at("post.plate_1"))
	await _console(1, r)
	aim_for("hold on until it is ready")
	night.sound.flat("n_wave", 1.0, 1.1)
	foe("jack", "post.foe_e", {"hidden": false})
	foe("jack", "post.foe_f", {"hidden": false})
	await wait(1.0, r)
	await _shelves(4, 0.5, r)
	await down_to(1, r, 24.0)
	foe("snips", "post.foe_b", {"drop": true, "high": 24.0, "hp": 340.0})
	await down_to(0, r)


func _third(r: int) -> void:
	var h := night.hud
	aim_for("stamp the last console", night.place.at("post.plate_2"))
	await _console(2, r)
	loud = true
	night.alarm = 0.9
	night.air.dim = 0.65
	aim_for("one more time")
	night.sound.flat("n_wave", 1.0, 0.8)
	h.say("Oh no. It has a sister.")
	var who := foe("inspector", "post.inspector", {"small": true})
	await wait(4.0, r)
	h.boss = who
	var n := 0
	while is_instance_valid(who) and not who.dead:
		if night.foes.alive("crumple") < 2 and n < 6:
			n += 3
			await _shelves(3, 0.4, r)
		await wait(3.0, r)
	h.boss = null
	await down_to(0, r)
	night.alarm = 0.0
	night.air.dim = 1.0


## Everything goes up.
func _moon(r: int) -> void:
	var h := night.hud
	var p := night.postman
	loud = true
	night.alarm = 0.0
	aim_for("")
	night.sound.flat("n_clear", 0.9)
	await wait(1.0, r)
	h.say("There. Now hold on to your hat.")
	_tube_on = true
	night.sound.flat("n_tube", 1.0)
	await wait(3.5, r)                                       # it takes a breath, then it sings
	_storm_mat.set_shader_parameter("since", Stage.now)
	night.scenery_shock(night.place.at("post.hatch") * Vector3(1, 0, 1) + Vector3(0, 10, 0), 60.0, 2.5)
	for f in night.foes.lying:                              # those on the floor come along
		(f as Crumple)._stay = 26.0
	await wait(2.6, r)
	h.say("Eleven thousand letters. I will read every single one.")
	await wait(2.6, r)
	h.want = 0.0
	may_look = false
	night.arms.put_away = true
	p.frozen = true
	p.riding = true                                         # and you come along
	_rise = 0.0
	await until(func() -> bool: return _rise > 9.4, r, 14.0)
	night.over.emit("done")


# --- where they come from ---------------------------------------------------------------------------------------------------------------------------

func _hole_at(c: int, row: int) -> Vector3:
	return Vector3(-23.0 + 2.875 * (c + 0.5), 2.15 * row + 0.25, -41.6)


## Out of the pigeonholes: the lamp goes wild, and somebody rolls out.
func _holes(n: int, row: int, gap: float, r: int) -> void:
	for i in n:
		var ro := row if row < 4 else 4
		var c := randi_range(3, COLS - 4)
		for k in 9:                                                    # not where somebody lives
			if not _lived.has(Vector2i(c, ro)):
				break
			c = randi_range(3, COLS - 4)
		_hole[Vector2i(c, ro)] = 1.6
		var at := _hole_at(c, ro)
		night.sound.at("n_hit_wood", at, 0.8, 0.8)
		await wait(gap * 0.6, r)
		night.foes.spawn("crumple", at + Vector3(0, 0.2, 0.5), {"push": Vector3(randf_range(-2, 2), 1.0, 7.0)})
		night.fx.scraps(at, Vector3(0, 0.3, 1), 6, [Color("f3e6cc"), Color("fffdf4")], 0.10, 6.0)
		await wait(gap * 0.6, r)


## From the shelves of the tower.
func _shelves(n: int, gap: float, r: int) -> void:
	var mid := night.place.at("post.hatch") * Vector3(1, 0, 1)
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a))
		var at := mid + d * 16.4 + Vector3(0, 7.0 + (6.4 if randf() < 0.4 else 2.4), 0)
		night.fx.scraps(at, -d, 8, [Color("f3e6cc"), Color("fffdf4"), Color("cfa268")], 0.12, 6.0)
		night.sound.at("rustle", at, 0.8)
		night.foes.spawn("crumple", at, {"push": -d * 6.0 + Vector3(0, 2, 0)})
		await wait(gap, r)


func help(who: NightFoe) -> void:
	_shelves(3, 0.4, run)
	who.age += 0.0


func _light_up() -> void:
	if _lamps_on <= 0.0:
		_lamps_on = 0.01


# =============================================================================================================================================
# What moves
# =============================================================================================================================================

func _smooth() -> void:
	var raw: Array = night.place.more["chute.path"].points
	var p := PackedVector3Array()
	for q: Array in raw:
		p.append(NightPlace.turned(q))
	for i in p.size() - 1:
		var a := p[maxi(i - 1, 0)]
		var b := p[i]
		var c := p[i + 1]
		var d := p[mini(i + 2, p.size() - 1)]
		for k in 16:
			var u := k / 16.0
			_way.append(0.5 * ((2.0 * b) + (c - a) * u + (2.0 * a - 5.0 * b + 4.0 * c - d) * u * u + (3.0 * b - a - 3.0 * c + d) * u * u * u))
	_way.append(p[-1])
	_long.append(0.0)
	for i in range(1, _way.size()):
		_long.append(_long[-1] + _way[i].distance_to(_way[i - 1]))


func _on_way(s: float) -> Vector3:
	var i := clampi(_long.bsearch(s) - 1, 0, _long.size() - 2)
	return _way[i].lerp(_way[i + 1], clampf((s - _long[i]) / maxf(_long[i + 1] - _long[i], 0.001), 0.0, 1.0))


func _heading(s: float) -> float:
	var d := _on_way(minf(s + 2.4, _long[-1])) - _on_way(maxf(s - 0.4, 0.0))
	return atan2(-d.x, -d.z)


func tick(dt: float) -> void:
	super.tick(dt)
	var p := night.postman
	if _ride >= 0.0:
		var s := _ride
		var d := (_on_way(s + 0.5) - _on_way(s - 0.5)).normalized()
		_ride_v += (-d.y * 16.0 + 1.5 - _ride_v * _ride_v * 0.034) * dt
		_ride = minf(s + _ride_v * dt, _long[-1])
		var yaw := _heading(_ride)
		var by := wrapf(yaw - _ride_yaw, -PI, PI)              # the view goes with the slide, the rest is up to you
		_ride_yaw = yaw
		p.yaw = wrapf(p.yaw + by, -PI, PI)
		var at := _on_way(_ride)
		p.global_position = at + Vector3(0, 0.05, 0)
		p.velocity = d * _ride_v
		p._lean = lerpf(p._lean, clampf(by / maxf(dt, 0.001) * 0.16, -0.30, 0.30), 1.0 - exp(-dt * 6.0))
		p.shake(0.16)
		night.sound.hum("slide", "n_slide", p.face(), 0.75, 0.8 + _ride_v * 0.025)
		if randf() < dt * 26.0:
			var f := p.face() + d * randf_range(5, 11) + NightFx.new_dir() * 1.4
			night.fx.put(NightFx.SCRAP, f, d * (_ride_v * 0.7) + NightFx.new_dir(), randf_range(0.10, 0.22), 1.4, [Color("fffdf4"), Color("f3e6cc"), Color("cfe0ee")][randi() % 3], 0.0, 2.0, 0.3, randf_range(-7, 7))
	elif _rise >= 0.0:
		_rise += dt
		var mid := night.place.at("post.hatch") * Vector3(1, 0, 1)
		var from := p.global_position
		var u := _rise
		var a := atan2(from.z - mid.z, from.x - mid.x) + dt * (0.35 + 0.10 * u)
		var out := lerpf(9.5, 5.2, smoothstep(24.0, 38.0, from.y))            # round the tube, then with it through the hatch
		var rr := lerpf(Vector2(from.x - mid.x, from.z - mid.z).length(), out, 1.0 - exp(-dt * 1.3))
		var y := from.y + dt * (0.7 + 1.15 * u + 0.16 * u * u) * (1.0 - smoothstep(7.6, 10.0, u))
		night.air.close = clampf((u - 2.4) / 6.6, 0.0, 1.0)
		p.global_position = Vector3(mid.x + cos(a) * rr, y, mid.z + sin(a) * rr)
		# first the eye follows the letters round the tube, then there is only the Moon
		var m := (NightAir.MOON.two as Vector3).normalized()
		var see := smoothstep(4.0, 7.0, u)
		p.yaw = lerp_angle(p.yaw, lerp_angle(atan2(-(mid.x - p.global_position.x), -(mid.z - p.global_position.z)), atan2(-m.x, -m.z), see), 1.0 - exp(-dt * lerpf(0.9, 2.4, see)))
		p.pitch = lerpf(p.pitch, lerpf(1.18, asin(m.y) - 0.10, see), 1.0 - exp(-dt * lerpf(0.60, 1.8, see)))
		if night.done:                                         # the board needs a place beside the Moon, or below it
			var wide := night.hud.size.x / maxf(night.hud.size.y, 1.0)
			var k := tan(deg_to_rad(p.cam.fov) * 0.5)
			p.glance = p.glance.lerp(Vector2(atan(0.46 * wide * k), 0.06) if wide > 1.25 else Vector2(0.0, -atan(0.42 * k)), 1.0 - exp(-dt * 1.7))
	var e := p.global_position
	if e.x < 24.0 and _ride < 0.0:
		night.sound.hum("hall", "n_hall", Vector3(0, 9, -24), 0.55)
		night.sound.hum("belt", "n_belt", Vector3(clampf(e.x, -22, 22), 1, -14), 0.35)
	elif _ride < 0.0:
		night.sound.hum("tower", "n_hall", Vector3(47, 20, -39.8), 0.25, 0.8)
	if tube > 0.05:
		night.sound.hum("storm", "n_letters", Vector3(47, 14, -39.8), 0.9 * tube)
	# belts, stampers
	_moved += BELT * dt
	for b in 2:
		for q: Parcel in _load[b]:
			q.x += BELT * dt * (-1.0 if b == 0 else 1.0)
			if q.x < -23.6 or q.x > 23.6:
				q.x = 23.6 if b == 0 else -23.6
				q.id = PARCELS[randi() % 5]
				q.flat = 0.0
				q.yaw = randf_range(-0.4, 0.4)
	_tick_press(dt)
	if _lamps_on > 0.0:
		_lamps_on = minf(_lamps_on + dt * 0.7, 1.0)
	for k: Vector2i in _hole.keys():
		_hole[k] -= dt
		if _hole[k] <= 0.0:
			_hole.erase(k)
	for k in 3:
		charge[k] = move_toward(charge[k], _want_charge[k], dt * 0.7)
	tube = move_toward(tube, 1.0 if _tube_on else 0.0, dt * 0.35)
	hatch = move_toward(hatch, 1.0 if _tube_on else 0.0, dt * 0.45)
	_capsule = move_toward(_capsule, 1.0 if _tube_on else 0.0, dt * 0.16)


## They come down on the beat: one, two, three, rest.
func _tick_press(dt: float) -> void:
	var bpm := float((Audio.tempo.get(Audio.song, [108.0]) as Array)[0])
	var b := Audio.song_time() * bpm / 60.0
	for i in 3:
		var u := fposmod(b - i + 0.0, 4.0)                      # beats since it struck
		var to := 4.0 - u
		var down := 0.0
		if u < 0.35:
			down = 1.0
		elif u < 1.6:
			down = 1.0 - smoothstep(0.35, 1.6, u)
		if to < 0.30:
			down = pow(1.0 - to / 0.30, 2.0)
		_was[i] = _press[i]
		_press[i] = down
		var x := -7.0 + 7.0 * i
		if down > 0.98 and _was[i] < 0.98:
			night.sound.at("n_press", Vector3(x, 2, -14), 0.9, 0.94 + 0.06 * i)
			night.near_shake(Vector3(x, 1, -14), 0.30, 16.0)
			night.fx.dust(Vector3(x, 1.15, -14), Vector3.UP * 0.2, 5, 0.7)
			for q: Parcel in _load[0]:
				if absf(q.x - x) < 1.7:
					q.flat = 1.0
		if down > 0.75 and down >= _was[i]:
			night.crush(AABB(Vector3(x - 1.5, 1.0, -15.5), Vector3(3.0, 2.6 - 1.4 * down, 3.0)), "press", Vector3(0, -2, 0), 34.0)


func _press_y(i: int) -> float:
	return lerpf(6.4, 1.16, _press[i])


# --- drawing it all -------------------------------------------------------------------------------------------------------------------------------------

func _draw_hall(_dt: float) -> void:
	var t := night.scenery[0].troupe
	if t == null:
		return
	var e := night.postman.face()
	if _ride >= 0.0:
		_draw_flock()
	if e.x > 30.0:
		return
	for b in 2:
		var z := -14.0 if b == 0 else -27.0
		var way := -1.0 if b == 0 else 1.0
		for i in 48:
			var x := fposmod(i * 0.96 + _moved * way, 46.08) - 23.04
			t.put("belt_slat", Transform3D(Basis.IDENTITY, Vector3(x, 1.10, z)), 0.3)
		for q: Parcel in _load[b]:
			var s := Vector3(1.0 + 0.16 * q.flat, 1.0 - 0.62 * q.flat, 1.0 + 0.16 * q.flat)
			t.put(q.id, Transform3D(Basis(Vector3.UP, q.yaw) * Basis.from_scale(s), Vector3(q.x, 1.11, z)), 0.3)
	for i in 3:
		t.put("stamper", Transform3D(Basis.IDENTITY, Vector3(-7.0 + 7.0 * i, _press_y(i), -14.0)), 0.3)
	# a lamp in every hole; they wake up in waves
	var n := 0
	for ro in ROWS:
		for c in COLS:
			var k := Vector2i(c, ro)
			var when := (absf(c - 7.5) / 8.0 * 0.6 + ro * 0.06)
			var on := 1.0 if _lamps_on > when else 0.0
			var tw := 0.5 + 0.5 * sin(Stage.now * (0.6 + fmod(n * 0.37, 0.9)) + n * 2.4)
			var dark := 1.0 - on * (0.55 + 0.45 * smoothstep(0.2, 0.6, tw))
			if _hole.has(k):
				dark = 0.0 if fmod(Stage.now * 14.0, 1.0) < 0.5 else 0.8
			t.put("hole_lamp", Transform3D(Basis.IDENTITY, Vector3(-23.0 + 2.875 * (c + 0.5), 2.15 * ro + 1.72, -41.86)), fmod(n * 0.618, 1.0), Color(1.0, 0.45, 0.4) if _hole.has(k) else Color.WHITE, 0.0, 0.0, dark)
			n += 1
	_draw_sorter(t, _dt)


## Letters that were posted at the same time as you.
func _draw_flock() -> void:
	for i in 7:
		var s := _ride + 6.0 + 3.1 * i + 2.4 * sin(Stage.now * (0.7 + 0.13 * i) + i * 2.0)
		if s > _long[-1] - 1.0 or s < 1.0:
			continue
		var a := Stage.now * (1.1 + 0.17 * i) + i * 1.7
		var d := (_on_way(s + 0.4) - _on_way(s - 0.4)).normalized()
		var side := d.cross(Vector3.UP).normalized()
		var at := _on_way(s) + side * 1.35 * sin(a) + Vector3(0, 2.3 + 1.2 * cos(a * 0.9), 0)
		var b := Basis(side, 0.6 * sin(a * 1.3)) * Basis.looking_at(d, Vector3.UP) * Basis(Vector3.BACK, a * 0.7)
		night.skin.put(Transform3D(b.scaled(Vector3.ONE * 0.62), at), CrumpleSkin.LETTER, CrumpleSkin.SPREAD, 0.5 + 0.4 * sin(a * 2.0), 0.0, i, 0.0, 0.0, 0.7)


## She takes a letter from the belt, looks at it, and puts it where it belongs. Eight times at once.
func _draw_sorter(t: NightTroupe, dt: float) -> void:
	if not t.has("so_head"):
		return
	var sh: Array = _sorter.get("shoulders", [])
	var up := float(_sorter.get("upper", 2.6))
	var fore := float(_sorter.get("fore", 2.6))
	for i in _arms.size():
		var a: Dictionary = _arms[i]
		var was := float(a.t)
		a.t = fposmod(was + dt / 3.3, 1.0)
		if a.t < was:
			for k in 9:
				a.hole = Vector2i(clampi(roundi(7.5 + randf_range(-5, 5)), 0, COLS - 1), randi_range(0, ROWS - 1))
				if not _lived.has(a.hole):
					break
			a.x = randf_range(-5.5, 5.5)
		var s: Vector3
		if i < sh.size():
			s = Vector3(sh[i][0], sh[i][2], -float(sh[i][1]))
		else:
			s = Vector3(-2.6 if i % 2 == 0 else 2.6, 4.0 + 1.1 * (i / 2), -34.0)
		var pick := Vector3(float(a.x), 1.6, -28.6)
		var hole := _hole_at(a.hole.x, a.hole.y) + Vector3(0, 0.6, 0.6)
		var reach := up + fore - 0.15
		pick = s + (pick - s).limit_length(reach)
		hole = s + (hole - s).limit_length(reach)
		var show_ := s + Vector3(signf(s.x) * 1.2, 1.0, 1.6)                       # she has a look at it on the way
		var u: float = a.t
		var hand: Vector3
		var full := u > 0.14 and u < 0.80
		if u < 0.14: hand = pick
		elif u < 0.38: hand = pick.lerp(show_, Ui.ease_io((u - 0.14) / 0.24))
		elif u < 0.50: hand = show_
		elif u < 0.76: hand = show_.lerp(hole, Ui.ease_io((u - 0.50) / 0.26))
		elif u < 0.82: hand = hole
		else: hand = hole.lerp(pick, Ui.ease_io((u - 0.82) / 0.18))
		var to := hand - s
		var l := clampf(to.length(), 0.3, reach)
		var dir := to.normalized()
		var bend := (Vector3(signf(s.x + 0.01), 0.9, 0.25) - dir * dir.dot(Vector3(signf(s.x + 0.01), 0.9, 0.25))).normalized()
		var ca := clampf((up * up + l * l - fore * fore) / (2.0 * up * l), -1.0, 1.0)
		var elbow := s + dir * up * ca + bend * up * sqrt(maxf(1.0 - ca * ca, 0.0))
		t.put("so_arm", _bone(s, elbow, bend), i * 0.1)
		t.put("so_fore", _bone(elbow, hand, bend), i * 0.1)
		var h := _bone(hand, hand + (hand - elbow).normalized() * 0.4 + Vector3(0, -0.3, 0), bend)
		t.put("so_hand", h, i * 0.1)
		if full:
			t.put("so_letter", h * Transform3D(Basis(Vector3.RIGHT, 0.3 * sin(Stage.now * 3.0 + i)), Vector3(0, -0.55, 0.05)), i * 0.13)


## A piece that hangs down from its joint, turned so that it points from one place to another.
static func _bone(from: Vector3, to: Vector3, out: Vector3) -> Transform3D:
	var y := (from - to).normalized()
	var z := (out - y * out.dot(y)).normalized()
	if z.length_squared() < 0.5:
		z = Vector3.BACK
	return Transform3D(Basis(y.cross(z), y, z), from)


func _make_storm() -> void:
	storm = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	var q := PlaneMesh.new()
	q.size = Vector2(1, 1)
	q.orientation = PlaneMesh.FACE_Z
	q.subdivide_width = 3
	mm.mesh = q
	mm.instance_count = 1500
	mm.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
	var r := RandomNumberGenerator.new()
	r.seed = 4
	for i in mm.instance_count:
		var h := r.randf_range(0.8, 30.0)
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		mm.set_instance_color(i, Color.WHITE)
		mm.set_instance_custom_data(i, Color(r.randf(), h, r.randf_range(0.0, 3.2) + h * 0.05 + (r.randf_range(0.0, 9.0) if i % 3 == 0 else 0.0), r.randf()))      # some take their time
	storm.multimesh = mm
	_storm_mat = ShaderMaterial.new()
	_storm_mat.shader = load("res://shaders/night/storm.gdshader")
	_storm_mat.set_shader_parameter("letters", load(NightSet.DIR + "crumple_letters.webp"))
	_storm_mat.set_shader_parameter("since", -1.0)
	NightSet.adopt(_storm_mat)
	storm.material_override = _storm_mat
	storm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(storm)


## What stands where in the tower: art/night_d.py says so, piece by piece.
func _furnish() -> void:
	for d: Dictionary in NightSet.get_set("night_d_x").data.get("place", []):
		if not _put.has(d.piece):
			_put[d.piece] = []
		var q := d.duplicate()
		q["t"] = Transform3D(Basis(Vector3.UP, deg_to_rad(float(d.get("yaw", 180.0)) - 180.0)), NightPlace.turned(d.at))
		(_put[d.piece] as Array).append(q)
	for d: Dictionary in _put.get("post_door", []):
		tower.pieces = [["post_door", d.t, 1.0]]


## How far the light of a trail is lit: a bright spot that runs along it, again and again.
func _runs(n: int, all: int, back := false) -> bool:
	var u := fposmod(Stage.now * 14.0, all + 8.0)
	var i := all - 1 - n if back else n
	return i <= u and i > u - 5.0


func _draw_post(_dt: float) -> void:
	var t := night.scenery[1].troupe
	if t == null or night.postman.face().x < 14.0:
		return
	var mid := night.place.at("post.hatch") * Vector3(1, 0, 1)
	for q: Dictionary in _put.get("tube_glass", []):
		t.put("tube_glass", q.t, 0.1 * int(q.n))
	# the capsule waits, trembles, and is gone
	var up := pow(clampf((_capsule - 0.35) / 0.65, 0.0, 1.0), 3.0) * 60.0
	for q: Dictionary in _put.get("capsule", []):
		if up < 55.0:
			t.put("capsule", (q.t as Transform3D).translated(Vector3(0.03 * sin(Stage.now * 40.0) * tube, up + 0.05 * sin(Stage.now * 1.3), 0)) * Transform3D(Basis(Vector3.UP, up * 0.1), Vector3.ZERO), 0.3)
	for q: Dictionary in _put.get("lever", []):
		t.put("lever", (q.t as Transform3D) * Transform3D(Basis(Vector3.RIGHT, 1.1 * _capsule_on()), Vector3.ZERO), 0.3)
	var full := float(charge[0]) + float(charge[1]) + float(charge[2])
	for q: Dictionary in _put.get("clock_hand", []):                    # NOT YET, SOON, ALMOST, NOW
		var tips: Array = q.tip
		var i := clampi(floori(full), 0, 2)
		var a := lerpf(tips[i], tips[i + 1], Ui.ease_io(clampf(full - i, 0.0, 1.0))) + 1.2 * sin(Stage.now * 3.0)
		t.put("clock_hand", (q.t as Transform3D) * Transform3D(Basis(Vector3.BACK, -deg_to_rad(a)), Vector3.ZERO), 0.2)
	for q: Dictionary in _put.get("gauge_segment", []):
		t.put("gauge_segment", q.t, 0.2, Color.WHITE, 0.0, 0.0, 0.0 if float(charge[int(q.n)]) * 5.0 > int(q.step) + 0.2 else 1.0)
	for q: Dictionary in _put.get("needle", []):
		var c := float(charge[int(q.n)])
		var a := lerpf(q.tip[0], q.tip[1], c) + (2.0 + 5.0 * c * (1.0 - c)) * sin(Stage.now * 13.0 + float(q.n))
		t.put("needle", (q.t as Transform3D) * Transform3D(Basis(Vector3.BACK, -deg_to_rad(a)), Vector3.ZERO), 0.2)
	for q: Dictionary in _put.get("iris_blade", []):
		t.put("iris_blade", (q.t as Transform3D) * Transform3D(Basis(Vector3.BACK, deg_to_rad(float(q.get("tilt", 105.0))) * Ui.ease_io(hatch)), Vector3.ZERO), 0.1 * int(q.n))      # the tips rise: a flower that opens
	for q: Dictionary in _put.get("beacon", []):
		var on: bool = night.air.alarm > 0.05
		t.put("beacon", (q.t as Transform3D) * Transform3D(Basis(Vector3.UP, Stage.now * (5.0 if on else 0.0) + int(q.n)), Vector3.ZERO), 0.1 * int(q.n), Color.WHITE, 0.0, 0.0, 0.0 if on else 1.0)
	# lights in the floor say where to go next
	var next := -1
	for k in 3:
		if next < 0 and _want_charge[k] < 0.5:
			next = k
	for q: Dictionary in _put.get("trail_bulb", []):
		var on := tube > 0.1
		var way := String(q.way)
		var n := int(q.n)
		if way.begins_with("spoke_"):
			var k := int(way.right(1))
			on = on or charge[k] > 0.5 and _runs(n, 6)
		elif way == "door":
			on = on or next == 0 and night.foes.alive() == 0 and _runs(n, 11)
		elif way == "way_0":
			on = on or night.foes.alive() == 0 and (next == 0 and n < 20 and _runs(n, 20, true) or next == 1 and _runs(n, 25))
		elif way == "way_1":
			on = on or next == 2 and night.foes.alive() == 0 and _runs(n, 25)
		t.put("trail_bulb", q.t, 0.2, Color.WHITE, 0.0, 0.0, 0.0 if on else 0.9)
	if tube > 0.05:
		night.lamp(mid + Vector3(0, 11.0, 0), Color(0.45, 1.0, 0.85) * 2.2 * tube, 12.0)
		if randf() < 0.6:
			var a := randf() * TAU
			night.fx.put(NightFx.STREAK, mid + Vector3(cos(a) * 1.6, 8.5, sin(a) * 1.6), Vector3(0, randf_range(20, 34), 0), 0.10, 1.2, Color("a8ffe8"), 0.8, 0.0, 0.01, 0.0, -1e3, 6)


func _capsule_on() -> float:
	return clampf(_capsule * 8.0, 0.0, 1.0)
