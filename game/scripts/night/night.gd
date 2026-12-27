class_name Night
extends Node3D
## The night shift, all of it: a place, a postman with two hands, everybody who is out there, and whoever writes the story
## (stage_one.gd, stage_two.gd). Every frame runs in the same order: the hand turns the view and shoots at the picture that is on the
## screen; then you walk, then the others do; then everything is drawn.

signal over(how: String)                          ## "next": the first stage is behind you, "done": all of it
signal halted                                     ## somebody wants a break

const SPOTS := 4

var stage := ""
var place: NightPlace
var air: NightAir
var ways: NightWays
var scenery: Array[NightScenery] = []
var postman: Postman
var arms: NightArms
var keys := NightKeys.new()
var foes: NightFoes
var shots: NightShots
var loose: NightLoose
var fx: NightFx
var sound: NightSound
var marks: NightMarks
var skin: CrumpleSkin
var cast: NightTroupe                             ## pieces of Jack, Snips, the Inspector
var bits: NightTroupe                             ## eyes, prints
var gear: NightTroupe                             ## pieces of the weapons, out in the world
var hud: NightHud
var story: NightStage
var stopped := false                              ## a menu is open
var running := false
var done := false                                 ## it was worked to the end
var finds: Array[Dictionary] = []                 ## letters somebody has hidden: {at, text, done}
var slow := 0.0                                   ## seconds of slow motion left
var count := {"shots": 0, "hits": 0, "down": 0, "letters": 0, "time": 0.0, "deaths": 0, "finds": 0}
var extras: Array[Callable] = []                  ## the story's own things to draw, between begin and flush
var alarm := 0.0
var _joints := {}
var _numbers := {}
var _lamps: Array[Vector4] = []
var _lamp_cols: Array[Vector4] = []
var _flash := 0.0
var _flash_big := 1.0
var _scan := Vector4.ZERO
var _scan_side := Vector4.ZERO
var _scan_to := Vector3.DOWN
var _beam: MeshInstance3D
var _warns: Array[Array] = []
var _plates: Array[Dictionary] = []
var _fight := 0.0
var _heart := 0.0
var _area := ""
var _seen_from := Vector3.INF


func _init() -> void:
	name = "Night"
	fx = NightFx.new()
	sound = NightSound.new()
	loose = NightLoose.new()
	foes = NightFoes.new()
	shots = NightShots.new()
	marks = NightMarks.new()
	postman = Postman.new()
	for n: Node in [postman, foes, shots, loose, fx, sound, marks]:
		add_child(n)
	foes.night = self
	shots.night = self


## Everything that does not depend on the stage.
func _dress() -> void:
	arms = NightArms.new()
	arms.postman = postman
	add_child(arms)
	skin = CrumpleSkin.new()
	add_child(skin)
	cast = NightTroupe.new(NightSet.get_set("night_foes"))
	add_child(cast)
	bits = NightTroupe.new(NightSet.get_set("night_bits"))
	add_child(bits)
	gear = NightTroupe.new(NightSet.get_set("night_arms"))
	add_child(gear)
	marks.setup(self)
	postman.keys = keys
	fx.world = get_world_3d()
	loose.world = get_world_3d()
	loose.fx = fx
	_read_rig()
	postman.stepped.connect(_on_step)
	postman.jumped.connect(func() -> void: sound.flat("n_jump", 0.5))
	postman.landed.connect(func(hard: float) -> void:
		sound.flat("n_land", 0.4 + 0.5 * hard, randf_range(0.95, 1.05)))
	postman.struck.connect(_on_struck)
	postman.fallen_down.connect(_on_down)
	arms.fired.connect(_on_fired)
	arms.stamped.connect(_on_stamped)
	arms.heard.connect(func(id: String, vol: float, pitch: float) -> void: sound.flat(id, vol, pitch))
	arms.dropped.connect(func(piece: String, at: Transform3D, vel: Vector3) -> void:
		var t := at
		var wall := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(postman.face(), t.origin, NightPlace.WORLD | NightPlace.MOVING))
		if not wall.is_empty():                                  # somebody loads with their nose against a wall
			t.origin = postman.face().lerp(wall.position, 0.7)
		var how := {"st_empty": ["n_st_drop", 0.6], "st_strip": ["n_hit_tin_a", 0.16]}.get(piece, ["n_hit_card_b", 0.6]) as Array
		loose.throw(gear, piece, t, vel, Vector3(randf_range(-7, 7), randf_range(-5, 5), randf_range(-7, 7)), {"life": 7.0, "sound": how[0], "loud": how[1], "trail": 1 if piece.begins_with("pp_spent") else 0}))
	foes.down.connect(_on_foe_down)
	loose.knocked.connect(func(id: String, at: Vector3, vol: float) -> void: sound.at(id, at, vol, randf_range(0.9, 1.1)))
	_beam = MeshInstance3D.new()
	_beam.mesh = _fan()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/night/beam.gdshader")
	m.render_priority = 40
	_beam.material_override = m
	_beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_beam.visible = false
	add_child(_beam)


## Put up a stage. Takes a moment: call it while the box is shut. tell: hears how far it is, 0..1.
func open(stage_: String, tell := Callable()) -> void:
	running = false
	var say := func(f: float) -> void:
		if tell.is_valid(): tell.call(f)
		await get_tree().process_frame
	await say.call(0.05)
	if arms == null:
		_dress()
	await say.call(0.25)
	if place:
		for n: Node in [place, air, story]:
			n.queue_free()
		for s in scenery:
			s.queue_free()
	scenery.clear()
	extras.clear()
	finds.clear()
	_plates.clear()
	_area = ""
	alarm = 0.0
	slow = 0.0
	foes.clear()
	shots.clear()
	loose.clear()
	marks.clear()
	sound.hush()
	hud.fresh()
	stage = stage_
	await get_tree().process_frame                          # now the old rooms are really gone
	for other: String in NightPlace.SETS:
		if other != stage:
			NightSet.drop(NightPlace.SETS[other])
	place = NightPlace.new()
	add_child(place)
	place.open(stage)
	await say.call(0.55)
	air = NightAir.new()
	add_child(air)
	air.setup(stage)
	postman.cam.environment = air.env
	postman.cam.current = true
	for id: String in NightPlace.SETS[stage]:
		var s := NightScenery.new()
		add_child(s)
		s.load_set(id + "_x")
		s.steam = func(at: Vector3, to: Vector3, size: float, col: Color) -> void:
			fx.put(NightFx.PUFF, at + NightFx.new_dir() * 0.1, to + NightFx.new_dir() * 0.3, size, randf_range(1.2, 2.2), col, 0.0, -0.9, 0.9, randf_range(-1, 1))
		s.broke.connect(_on_broke)
		scenery.append(s)
	await say.call(0.72)
	await get_tree().physics_frame
	await get_tree().physics_frame
	ways = NightWays.new(place)
	await say.call(0.80)
	story = StageOne.new() if stage == "one" else StageTwo.new()
	story.night = self
	add_child(story)
	story.prepare()
	fx.calm = bool(Game.setting("calm"))
	await _warm()
	await say.call(1.0)


## Draws only what can be seen from round about here. INF: everything.
func see(from: Vector3) -> void:
	_seen_from = from
	air.towers.see(place.see(from), place.first_storey())


## Everything is drawn once while nobody can see it: shaders are translated now, not at the first shot.
func _warm() -> void:
	postman.stand_at(place.marks["start"])
	air.zone(place.area_of(postman.global_position + Vector3(0, 1, 0)), true)
	see(Vector3.INF)
	air.tick(0.0, postman.cam)
	var at := Transform3D(postman.cam.global_basis, postman.face() + postman.look_dir() * 3.0)
	for i in 3:
		for pool: NightTroupe in [cast, bits, gear]:
			pool.begin()
			for id: String in pool.kit.meshes:
				if not id.contains("__"): pool.put(id, at.scaled_local(Vector3.ONE * 0.02))
			pool.flush()
		skin.begin()
		skin.put(at.scaled_local(Vector3.ONE * 0.05), CrumpleSkin.BALL, CrumpleSkin.BEAST, 0.5, 0.0, 0)
		skin.flush()
		marks.begin()
		marks.shade(at.origin, 0.1, 0.1)
		marks.lay(at.scaled_local(Vector3.ONE * 0.02), "rts", 1.0)
		marks.flush()
		for kind in 8:
			fx.put(kind, at.origin, Vector3.ZERO, 0.02, 0.1, Color.WHITE)
		_beam.visible = true
		_beam.global_transform = at.scaled_local(Vector3.ONE * 0.001)
		for s in scenery:
			s.eye = postman.face()
			s.tick(0.016)
		arms.shown = 1.0
		arms.tick(0.016)
		await get_tree().process_frame
	_beam.visible = false
	fx.clear()
	marks.clear()


func begin(at := 0) -> void:
	running = true
	stopped = false
	keys.clear()
	if not OS.has_feature("web") or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:      # a page may only ask for the pointer when somebody clicks
		grab()
	story.play(at)


func close() -> void:
	running = false
	story.run += 1
	sound.hush()
	let_go()


# --- the end of the shift --------------------------------------------------------------------------------------------------------------------------

func sum_up() -> Array:
	done = true
	let_go()
	var t := int(count.time)
	return [["Time", "%d:%02d" % [t / 60, t % 60]], ["Letters read", str(count.letters)], ["Shots that hit", "%d%%" % roundi(100.0 * count.hits / maxf(count.shots, 1.0))],
		["Returned to sender", str(count.deaths) if count.deaths > 0 else "never"], ["Letters nobody had missed", "%d of 4" % count.finds]]


func grade() -> String:
	var hit: float = count.hits / maxf(count.shots, 1.0)
	if count.deaths == 0 and count.finds >= 4 and hit > 0.5:
		return "Moon class"
	if count.deaths == 0 and hit > 0.4:
		return "First class"
	if count.deaths <= 2:
		return "Express"
	return "Second class"


# --- letters somebody has hidden ----------------------------------------------------------------------------------------------------------------------

func hide_letter(mark: String, text: String) -> void:
	finds.append({"at": place.at(mark) + Vector3(0, 1.35, 0), "text": text, "done": false})


func _finds(dt: float) -> void:
	for q in finds:
		if q.done:
			continue
		var at: Vector3 = q.at + Vector3(0, 0.12 * sin(Stage.now * 1.7), 0)
		var far := at.distance_to(postman.face())
		if far > 45.0:
			continue
		bits.put("gold", Transform3D(Basis(Vector3.UP, Stage.now * 1.1) * Basis(Vector3.BACK, 0.16), at), 0.4)
		lamp(at + Vector3(0, 0.4, 0), Color(1.0, 0.80, 0.35) * 1.1, 2.6)
		if randf() < dt * 5.0:
			fx.put(NightFx.STAR, at + NightFx.new_dir() * 0.6, Vector3(0, 0.5, 0), 0.10, 0.8, Color("ffe08a"), 0.6, 0.0, 0.5, randf_range(-3, 3))
		if at.distance_to(postman.global_position + Vector3(0, 1.4, 0)) < 1.9 and postman.alive:
			q.done = true
			count.finds += 1
			sound.flat("n_pick", 0.9, 1.25)
			sound.flat("n_clear", 0.6, 1.4)
			fx.stars(at, 12, Color("ffd76a"), 5.0, 0.2)
			fx.confetti(at, Vector3.UP, 30, 6.0, 1.0)
			hud.say(q.text, 5.0)


# --- joints: how the pieces of an enemy belong together ------------------------------------------------------------------------------------

func rig(kind: String) -> Dictionary:
	return cast.kit.data.get(kind, {})


## A place on a piece, metres, our axes. What the workshop calls it and what the game calls it is settled in _read_rig().
func joint(kind: String, what: String, fallback: Vector3) -> Vector3:
	return _joints.get(kind + "." + what, fallback)


func number(kind: String, what: String, fallback: float) -> float:
	return _numbers.get(kind + "." + what, fallback)


## The workshop says where everything belongs (art/night_foes.py, RIG): a tree of names, places and numbers, in its own units.
func _read_rig() -> void:
	var d := cast.kit.data
	var s := float(d.get("scale", 1.0))
	for kind: String in ["jack", "snips", "inspector"]:
		_read_part(kind, d.get(kind, {}), s)
	var j: Dictionary = d.get("jack", {})
	for q: Dictionary in j.get("flaps", []):
		_joints["jack." + String(q.piece).trim_prefix("jk_")] = HandKit.v(q.at, s)
	for q: Dictionary in (d.get("snips", {}) as Dictionary).get("halves", []):
		var n: String = q.name
		_joints["snips.eye_" + n] = HandKit.v(q.eye, s)
		_joints["snips." + n + "_at"] = Vector3(0, 0, -float(q.plane) * s)
		_numbers["snips.eye_scale_" + n] = float(q.get("eye_scale", 1.0))              # a share, not a length
		if q.has("tag"):
			_joints["snips.tag"] = HandKit.v(q.tag, s)


func _read_part(path: String, r: Dictionary, s: float) -> void:
	for k: String in r:
		var v: Variant = r[k]
		if v is Dictionary:
			_read_part(path + "." + k, v, s)
		elif v is Array and v.size() == 3 and (v[0] is float or v[0] is int):
			_joints[path + "." + k] = HandKit.v(v, s)
		elif v is float or v is int:
			_numbers[path + "." + k] = float(v) * s


# --- every frame ---------------------------------------------------------------------------------------------------------------------------------

func _input(e: InputEvent) -> void:
	if not running or stopped:
		return
	if hud and hud.fingers.event(e):
		get_viewport().set_input_as_handled()
		return
	if hud and hud.results.on:
		return
	if e is InputEventMouseButton and e.pressed and e.device != InputEvent.DEVICE_ID_EMULATION:
		_clicked = true
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			var first := Input.mouse_mode == Input.MOUSE_MODE_VISIBLE
			grab()
			if first:                                                 # that one only takes hold
				get_viewport().set_input_as_handled()
				return
	if not Ui.fingers:
		keys.event(e)


## The pointer belongs to the postman. A browser gives it away only at a click, and some pages never do: then one looks round by moving
## it, and goes on turning at the edges of the picture.
func grab() -> void:
	if Ui.fingers or not running or stopped:
		return
	if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		_asked = 0.0


func let_go() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	keys.clear()
	keys.free = false
	_had = false
	_asked = -1.0


var _asked := -1.0                                ## seconds since the pointer was asked for
var _had := false                                 ## and it was given to us

func _pointer(dt: float) -> void:
	if Ui.fingers:
		return
	keys.hush = maxf(keys.hush - dt, 0.0)
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_had = true
		_asked = -1.0
		keys.free = false
	elif _had:                                        # Escape in a browser: the page takes it away and says nothing
		stop()
	elif _asked >= 0.0:
		_asked += dt
		if _asked > 0.7 and _clicked:
			keys.free = true
			Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
			_asked = -1.0
	if keys.free:
		var s := get_viewport().get_visible_rect().size
		var p := get_viewport().get_mouse_position() / s * 2.0 - Vector2.ONE
		if absf(p.x) < 1.02 and absf(p.y) < 1.02:
			var e := Vector2(signf(p.x) * smoothstep(0.72, 1.0, absf(p.x)), signf(p.y) * smoothstep(0.80, 1.0, absf(p.y)))
			keys.turn -= e * Vector2(3.0, 1.6) * dt


var _clicked := false

## Nobody holds the pointer yet: the display says what to do about it.
func waits_for_click() -> bool:
	return running and not stopped and not done and not Ui.fingers and not keys.free and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE and DisplayServer.get_name() != "headless"


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT] and running and not stopped and not Ui.fingers and DisplayServer.get_name() != "headless":
		stop()


func stop() -> void:
	if stopped or not running or done:
		return
	stopped = true
	let_go()
	halted.emit()


func go_on() -> void:
	stopped = false
	grab()


func _process(dt: float) -> void:
	if not running or place == null:
		return
	if stopped:
		air.tick(0.0, postman.cam)
		return
	dt = minf(dt, 0.05)
	if slow > 0.0:
		slow -= dt
		dt *= 0.28
	Stage.now += dt
	count.time += dt
	keys.speed = lerpf(0.30, 1.95, pow(float(Game.setting("aim")), 1.3))
	keys.read(dt, 1.0)
	_pointer(dt)
	if stopped:
		return
	# 1. the hand: look, shoot at what is on the screen
	if not postman.frozen or story.may_look:
		postman.look(dt)
	arms.can_stamp = not postman.frozen and postman.alive
	if postman.alive and (not postman.frozen or story.may_look):
		arms.think(dt, keys)
	# 2. you walk
	postman.move(dt)
	# 3. the others
	_lamps.clear()
	_lamp_cols.clear()
	_scan = Vector4.ZERO
	cast.begin()
	bits.begin()
	gear.begin()
	skin.begin()
	marks.begin()
	foes.tick(dt)
	foes.draw(cast)
	shots.tick(dt)
	loose.tick(dt)
	story.tick(dt)
	_finds(dt)
	for s in scenery:
		s.eye = postman.face()
		s.beat = Audio.beat
		s.tick(dt)
	for c in extras:
		c.call(dt)
	# 4. the picture
	if not postman.alive or postman.riding:
		pass
	arms.tick(dt)
	marks.flush()
	cast.flush()
	bits.flush()
	gear.flush()
	skin.flush()
	_plate(dt)
	_light(dt)
	if _seen_from == Vector3.INF or _seen_from.distance_squared_to(postman.face()) > 2.0:
		see(postman.face())
	var where := place.area_of(postman.global_position + Vector3(0, 1.0, 0))
	if where != "" and where != _area:
		_area = where
		air.zone(where)
	air.alarm = move_toward(air.alarm, alarm, dt * 1.5)
	air.tick(dt, postman.cam)
	sound.tick(dt)
	_music(dt)
	if hud:
		hud.fingers.tick(dt, hud._on > 0.5)
	keys.done()


func _light(dt: float) -> void:
	_flash = move_toward(_flash, 0.0, dt * (13.0 if _flash_big < 2.0 else 7.0))
	var g := RenderingServer.global_shader_parameter_set
	var m := arms.muzzle.origin + postman.look_dir() * 0.35
	var k := _flash * _flash
	g.call("g_spark", Vector4(m.x, m.y, m.z, 3.2 * _flash_big))
	g.call("g_spark_col", Vector4(1.0, 0.72, 0.36, 0.0) * k * 2.6 * _flash_big)
	while _lamps.size() < SPOTS:
		_lamps.append(Vector4.ZERO)
		_lamp_cols.append(Vector4.ZERO)
	NightSet.tell("lamp_at", PackedVector4Array(_lamps.slice(0, SPOTS)))
	NightSet.tell("lamp_col", PackedVector4Array(_lamp_cols.slice(0, SPOTS)))
	NightSet.tell("look", postman.face())
	NightSet.tell("scan_from", _scan)
	NightSet.tell("scan_side", _scan_side)
	NightSet.tell("scan_to", _scan_to)
	_beam.visible = _scan.w > 0.02
	if _beam.visible:
		var y := -_scan_to
		var z := Vector3(_scan_side.x, _scan_side.y, _scan_side.z)
		_beam.global_transform = Transform3D(Basis(y.cross(z).normalized(), y, z), Vector3(_scan.x, _scan.y, _scan.z))
		(_beam.material_override as ShaderMaterial).set_shader_parameter("power", _scan.w)


## A light that moves about, for this picture only.
func lamp(at: Vector3, col: Color, reach: float) -> void:
	if _lamps.size() < SPOTS:
		_lamps.append(Vector4(at.x, at.y, at.z, reach))
		_lamp_cols.append(Vector4(col.r, col.g, col.b, 0.0))


## The Inspector's red line, for this picture only.
func scan(from: Vector3, side: Vector3, to: Vector3, power: float) -> void:
	_scan = Vector4(from.x, from.y, from.z, power)
	_scan_side = Vector4(side.x, side.y, side.z, 0.80)
	_scan_to = to


static func _fan() -> Mesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a := acos(0.80)
	for i in 14:
		var u := lerpf(-a, a, i / 14.0)
		var v := lerpf(-a, a, (i + 1) / 14.0)
		for q: Array in [[Vector3.ZERO, Vector2(0.5, 0)], [Vector3(sin(u), -cos(u), 0) * 46.0, Vector2(i / 14.0, 1)], [Vector3(sin(v), -cos(v), 0) * 46.0, Vector2((i + 1) / 14.0, 1)]]:
			st.set_uv(q[1])
			st.add_vertex(q[0])
	return st.commit()


## What the music does: it sneaks while you look about, and gets louder the more of them there are.
func _music(dt: float) -> void:
	var w := foes.weight()
	var want := clampf(w / 4.0, 0.0, 1.0)
	_fight = move_toward(_fight, want, dt * (1.2 if want > _fight else 0.28))
	var top := 1.0 if foes.alive("inspector") > 0 or story.loud else 0.0
	Audio.mix(1.0, _fight if not story.quiet else 0.0, top)
	if postman.alive and postman.health < 35.0:
		sound.hum("heart", "n_low", postman.face(), 0.8 * (1.0 - postman.health / 35.0))
	if foes.alive("inspector") > 0 and alarm > 0.1:
		sound.hum("alarm", "n_in_alarm", place.at("plaza.plate") if stage == "one" else place.at("post.hatch"), 0.35)


# --- shots ----------------------------------------------------------------------------------------------------------------------------------------------

## The first thing on this line, whatever it is.
func trace(from: Vector3, to: Vector3, kind := true) -> Dictionary:
	var best := place.shoot(from, to)
	if not best.is_empty():
		to = best.position
	for s in scenery:
		var h := s.shoot(from, to)
		if not h.is_empty():
			to = h.position
			h["scenery"] = s
			best = h
	var m := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, NightPlace.MOVING))
	if not m.is_empty():
		to = m.position
		best = {"position": m.position, "normal": m.normal, "paint": Color(0.75, 0.6, 0.35, 0.0), "mover": m.collider}
	var o := story.on_line(from, to)
	if not o.is_empty():
		to = o.position
		best = o
	var b := shots.touch(from, to)
	if not b.is_empty():
		to = b.position
		best = b
	var f := foes.touch(from, to)
	if not f.is_empty():
		return f
	if kind and not best.has("shot"):
		f = foes.nearly(from, to)
		if not f.is_empty():
			return f
	return best


func aims_at_somebody() -> bool:
	var a := postman.face()
	var b := a + postman.look_dir() * 70.0
	var h := foes.touch(a, b)
	if h.is_empty():
		h = foes.nearly(a, b)
	if h.is_empty() or (h.foe as NightFoe).dead or h.foe is Jack and (h.foe as Jack).hidden:
		return false
	return ways.open_line(a, h.position, NightPlace.WORLD)


func _on_fired(gun: String, from: Vector3, dirs: Array) -> void:
	count.shots += 1
	var hit := false
	var sum := {}                                          # all that one shot does to somebody is one blow
	var out := arms.muzzle.origin
	for i in dirs.size():
		var d: Vector3 = dirs[i]
		var h := trace(from, from + d * 180.0)
		var end: Vector3 = h.get("position", from + d * 180.0)
		if gun == "stapler" or i % 3 == 0:
			fx.streak(out + d * 0.5, end, Color("fff4dc") if gun == "stapler" else Color("ffd0e8"), 230.0, 0.030)
		if h.is_empty():
			continue
		if h.has("foe"):
			hit = true
			var f: NightFoe = h.foe
			var far := from.distance_to(end)
			var much := 10.0 if gun == "stapler" else 9.5 * clampf(remap(far, 7.0, 25.0, 1.0, 0.28), 0.28, 1.0)
			if gun == "popper":
				much *= f.weak(h, "pop")
				if not sum.has(f):
					sum[f] = [0.0, h, d, 0]
				sum[f][0] += much
				sum[f][3] += 1
			else:
				_strike(f, much, "staple", h, d)
		else:
			_strike_world(gun, h, d)
	for f: NightFoe in sum:
		var q: Array = sum[f]
		(q[1] as Dictionary)["done"] = true
		_strike(f, q[0], "pop", q[1], q[2])
	if hit:
		count.hits += 1
	_flash = 1.0
	if gun == "stapler":
		_flash_big = 1.0
		fx.flash(out + postman.look_dir() * 0.25, 0.075, Color("ffdf9c"), 0.040)
		if randf() < 0.5:
			fx.put(NightFx.SCRAP, out + postman.look_dir() * 0.4, postman.cam.global_basis * Vector3(randf_range(1, 2.6), randf_range(1, 2), 0), 0.018, 0.8, Color("fbfaf5"), 0.0, 9.0, 1.0, randf_range(-12, 12))
	else:
		_flash_big = 3.0
		var p := out + postman.look_dir() * 0.6
		fx.flash(p, 1.3, Color("ffd98a"), 0.07)
		fx.confetti(p, postman.look_dir(), 64, 25.0, 0.26)
		fx.confetti(p, postman.look_dir(), 14, 12.0, 0.6)
		fx.dust(p, postman.look_dir(), 7, 0.55, Color("efe3ee"), 6.0)
		for s in scenery:
			s.shock(p + postman.look_dir() * 3.0, 9.0, 1.2)
		shots.blow(from, postman.look_dir(), 9.0)


func _strike(f: NightFoe, much: float, how: String, h: Dictionary, d: Vector3) -> void:
	var at: Vector3 = h.position
	var res := f.hurt(much, how, at, d, h)
	if res == "":
		return
	if how == "staple" and not f.dead:
		f.pin(h, d)
	hud.hit(res)
	var paint: Color = h.get("paint", Color(0.9, 0.9, 0.85, 0.06))
	var ink := Color(paint.r * paint.r, paint.g * paint.g, paint.b * paint.b).linear_to_srgb()
	var n: Vector3 = h.get("normal", -d)
	match res:
		"block":
			fx.impact(at, n, int(paint.a * 32.0 + 0.5), ink)
			sound.at("n_block", at, 0.55, randf_range(0.92, 1.12), 0.05)
		"crit":
			fx.sparks(at, n, 10, Color("ffd76a"), 9.0)
			fx.stars(at, 3, Color("ffd76a"), 3.0, 0.20)
			sound.at("n_crit", at, 0.9, randf_range(0.96, 1.06), 0.04)
		_:
			fx.scraps(at, n, 4 if how == "staple" else 14, [ink, Color("fbfaf5")], 0.07, 5.0 if how == "staple" else 9.0)
			sound.at("n_hit_foe_" + "ab"[randi() % 2], at, 0.8, randf_range(0.94, 1.08), 0.03)


func _strike_world(gun: String, h: Dictionary, d: Vector3) -> void:
	var at: Vector3 = h.position
	var n: Vector3 = h.normal
	if h.has("shot"):
		shots.pop(h.shot)
		hud.hit("hit")
		return
	if h.has("crane"):
		story.call("_cut")
	var paint: Color = h.get("paint", Color(0.7, 0.6, 0.4, 0.0))
	var kind := int(paint.a * 32.0 + 0.5)
	var ink := Color(paint.r * paint.r, paint.g * paint.g, paint.b * paint.b).linear_to_srgb()
	fx.impact(at, n, kind, ink)
	if h.has("thing"):
		(h.scenery as NightScenery).struck(h.thing, at, d, 1.0 if gun == "stapler" else 0.5)
	elif gun == "stapler" and not h.has("mover") and not h.has("crane") and kind < 16:
		marks.staple(at, n, d)
	story.shot_at(at, h)
	var snd := "n_hit_card_" + "ab"[randi() % 2]
	if kind in [7, 8]: snd = "n_hit_tin_" + "ab"[randi() % 2]
	elif kind == 3: snd = "n_hit_wood"
	elif kind in [4, 5, 6]: snd = "n_hit_cloth"
	elif kind >= 16: snd = "n_hit_glass"
	sound.at(snd, at, 0.55 if gun == "stapler" else 0.35, randf_range(0.9, 1.12), 0.03)


# --- the stamp ------------------------------------------------------------------------------------------------------------------------------------------------

func _on_stamped(from: Vector3, dir: Vector3) -> void:
	for p in _plates:
		if p.on and not p.done and _before(p):
			_stamp_plate(p)
			return
	var best: NightFoe = null
	var least := 3.7
	for f in foes.list:
		if f.dead:
			continue
		var c := f.middle - from
		var l := c.length() - (1.4 if f.kind != "crumple" else 0.5)
		if l < least and c.normalized().dot(dir) > (0.55 if f.kind != "crumple" else 0.42):
			least = l
			best = f
	if best:
		var at := best.middle + (from - best.middle).normalized() * 0.4
		var much := {"crumple": 200.0, "jack": 46.0, "snips": 42.0, "inspector": 40.0}[best.kind] as float
		_strike(best, much, "stamp", {"position": at, "normal": -dir, "done": true, "paint": Color(0.9, 0.3, 0.25, 0.06)}, dir)
		_thump(at, dir)
		count.hits += 1
		return
	var h := trace(from, from + dir * 2.9, false)
	if not h.is_empty() and h.has("position"):
		if not h.has("thing"):
			marks.print_on(h.position, h.normal, Vector3.UP, "rts", 1.5, h.get("mover"))
		elif h.has("thing"):
			(h.scenery as NightScenery).struck(h.thing, h.position, dir, 2.0)
		_thump(h.position, dir)
		story.shot_at(h.position, h)


func _thump(at: Vector3, dir: Vector3) -> void:
	sound.flat("n_stamp", 1.0, randf_range(0.96, 1.04))
	sound.flat("n_ink", 0.45, randf_range(0.95, 1.1))
	postman.shake(0.42)
	postman.push_view(-0.18, 0.0)
	fx.ring(at - dir * 0.05, -dir, 1.4, Color("ff5a48"), 0.26)
	fx.scraps(at, -dir, 8, [Color("e8392e"), Color("b9241f")], 0.05, 4.0)
	fx.dust(at, -dir, 4, 0.4)


## A place that wants a stamp. The story hears about it.
func plate(id: String, set_index: int) -> Dictionary:
	var t: Transform3D = place.marks[id]
	var p := {"id": id, "at": t, "on": false, "done": false, "lamp": 0.0}
	_plates.append(p)
	var s := scenery[set_index]
	if s.troupe and s.troupe.has("plate") and not s.find("plate").any(func(q: NightScenery.Thing) -> bool: return q.at.distance_to(t.origin) < 1.0):
		var y := t.basis.get_euler().y
		s.add({"piece": "plate", "at": [t.origin.x, -t.origin.z, t.origin.y], "yaw": rad_to_deg(y), "how": "still"})
	return p


func find_plate(id: String) -> Dictionary:
	for p in _plates:
		if p.id == id:
			return p
	return {}


func _before(p: Dictionary) -> bool:
	var t: Transform3D = p.at
	var to := t.origin - postman.face()
	return to.length() < 4.4 and to.normalized().dot(postman.look_dir()) > 0.45 and (-t.basis.z).dot(-to) > 0.0


func _stamp_plate(p: Dictionary) -> void:
	p.done = true
	var t: Transform3D = p.at
	var n := -t.basis.z
	marks.print_on(t.origin + n * 0.10, n, Vector3.UP, "rts", 1.0)
	_thump(t.origin + n * 0.1, -n)
	fx.stars(t.origin + n * 0.3, 8, Color("ffd76a"), 5.0, 0.2)
	sound.flat("n_clear", 0.5, 1.2)
	story.stamped.emit(p.id)


func _plate(_dt: float) -> void:
	var near := {}
	for p in _plates:
		var t: Transform3D = p.at
		var on: bool = p.on and not p.done
		if on:
			var k := 0.5 + 0.5 * sin(Stage.now * 6.0)
			if t.origin.distance_to(postman.face()) < 45.0:
				lamp(t.origin - t.basis.z * 0.7 + Vector3(0, 0.7, 0), Color(1.0, 0.45, 0.25) * (0.7 + 0.9 * k), 2.6)
			if near.is_empty() and _before(p):
				near = p
	arms.near_plate = not near.is_empty()
	if hud:
		if near.is_empty():
			hud.plate(Vector3.ZERO, false)
		else:
			hud.plate((near.at as Transform3D).origin, true)


# --- what happens to whom --------------------------------------------------------------------------------------------------------------------------------------

func _on_foe_down(f: NightFoe, how: String) -> void:
	count.down += 1
	if f.kind == "crumple":
		count.letters += 1
	hud.hit("down")
	sound.flat("n_down", 0.55, 1.0 if f.kind == "crumple" else 0.84)
	if f.kind != "crumple":
		slow = 0.16 if f.kind != "inspector" else 0.7
		postman.shake(0.4)
		scenery_shock(f.middle, 12.0, 1.5)
	elif how == "stamp":
		slow = 0.05
	story.fell.emit(f)


func _on_struck(from: Vector3, much: float) -> void:
	hud.hurt(from, much)
	sound.flat("n_hurt_" + "ab"[randi() % 2], 0.8, randf_range(0.94, 1.06))


func _on_step(hard: float) -> void:
	var tin := false
	var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(postman.global_position + Vector3(0, 0.3, 0), postman.global_position - Vector3(0, 0.4, 0), NightPlace.WORLD | NightPlace.MOVING))
	if not h.is_empty():
		var c: Object = h.collider.shape_owner_get_owner(h.collider.shape_find_owner(h.shape))
		tin = c is Node and (c as Node).get_meta("kind", "card") == "tin"
	sound.flat("n_step_tin_" + "ab"[randi() % 2] if tin else "n_step_" + "abcd"[randi() % 4], 0.20 + 0.18 * hard, randf_range(0.92, 1.08))


func _on_down() -> void:
	count.deaths += 1
	hud.died()
	sound.flat("n_stamp", 0.8, 0.7)
	Audio.duck(0.8)
	story.again()


func _on_broke(q: NightScenery.Thing, what: String) -> void:
	var at := q.now.origin
	match what:
		"pop":
			fx.confetti(at, Vector3.UP, 12, 5.0, 1.2)
			fx.scraps(at, Vector3.UP, 7, [Color(q.tint.r * q.tint.r, q.tint.g * q.tint.g, q.tint.b * q.tint.b).linear_to_srgb()], 0.10, 5.0)
			sound.at("n_pop_a", at, 0.35, 1.9)
		"ring": sound.at("n_hit_tin_b", at, 0.7, 1.5)
		"spark":
			fx.sparks(at, Vector3.DOWN, 22, Color("ffe0a0"), 9.0)
			sound.at("n_hit_glass", at, 0.9)
		"drop": sound.at("n_hit_cloth", at, 0.5)
		"land": sound.at("n_hit_card_b", at, 0.7, 0.8)
		"bird": sound.at("rustle", at, 0.5, randf_range(1.2, 1.5))
	story.broke(q, what)


func scenery_shock(at: Vector3, reach: float, hard: float) -> void:
	for s in scenery:
		s.shock(at, reach, hard)


func near_shake(at: Vector3, v: float, reach: float) -> void:
	var d := at.distance_to(postman.global_position)
	if d < reach:
		postman.shake(v * (1.0 - d / reach))


func slapped(letter: int) -> void:
	hud.slapped(letter)
	postman.shake(0.8)


func priced() -> void:
	hud.priced()


func staple(t: Transform3D) -> void:
	gear.put("staple", t, 0.4)


func call_help(who: NightFoe) -> void:
	story.help(who)


## Something heavy is about to come down here.
func warn(at: Vector3, r: float, u: float) -> void:
	marks.shade(at + Vector3(0, 0.3, 0), r * (1.35 - 0.35 * u), 0.9 * u)
	if fmod(Stage.now, 0.12) < 0.02:
		fx.ring(at + Vector3(0, 0.06, 0), Vector3.UP, r, Color("ff4a38"), 0.2)


## Something comes down or drives along and takes everybody with it who stands there. box: in the world.
func crush(box: AABB, how: String, push: Vector3, harm := 45.0) -> void:
	for f in foes.list:
		if not f.dead and box.has_point(f.middle):
			_strike(f, 60.0, how, {"position": f.middle, "normal": -push.normalized(), "paint": Color(0.9, 0.9, 0.85, 0.06)}, push.normalized())
			f.velocity += push
	var p := postman.global_position + Vector3(0, 1.2, 0)
	if postman.alive and postman.hurt_t > 0.6 and box.grow(0.45).has_point(p):
		postman.hit(harm, box.get_center())
		postman.shove(push + Vector3(0, 5, 0))
