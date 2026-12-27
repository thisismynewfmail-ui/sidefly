class_name Play
extends Node3D
## The world you throw in: the stage, one letter, the hand, the camera. It runs a throw from the grab to the standstill
## and tells the screens about it. No menus in here.

signal grabbed
signal thrown(info: Dictionary)
signal happened(e: Dictionary)           ## everything the flight session reports, as it happens
signal rested(gate: bool, info: Dictionary)
signal fumbled(why: String)              ## let go without throwing

enum Mode {OFF, READY, HELD, FLIGHT, STILL}

const HAND := 2.3                        ## height the letter waits at; what a throw is worth is measured from here
const ROOM := Rect2(-9.5, -1.85, 19.5, 12.0)      ## metres around that place where the hand may take it: nearly everywhere one can see
const STRETCH := 1.4                     ## and so far an arm gives beyond
const FULL := 2.6                        ## screen heights per second of a full-power throw
const FULL_TOUCH := 4.4                  ## a finger crosses a small screen much faster than a mouse a large one
const SLOW := 0.32                       ## slower than this the hand only puts it down
const WINDOW := 0.07                     ## seconds of movement that count at the release

var mode := Mode.OFF
var district := ""                 ## part of the city the stage is built from
var guests: Array[Node] = []                ## things others hang into the street; they outlive it
var stage: Stage
var gen: LevelGen
var session: FlightSession
var plane: PlaneView
var trail: Trail
var items: ItemsView
var fx: Fx
var marks: Landmarks
var loft: Loft                            ## what is above the sky, while a letter is near it
var attic := 0.0                          ## how far the picture has moved up there, 0..1
var shadow: MeshInstance3D
var backing: MeshInstance3D              ## a little dusk behind the letter, so it never drowns in the city

var world := -1
var sweet := 10.0                        ## best release angle right now, degrees
var input_on := true
var auto: Autopilot = null               ## a pilot for the title screen, tests and pictures
var speed := 1.0                         ## slow motion
var held := Vector2.ZERO                 ## where the letter is, in the hand
var held_v := Vector2.ZERO
var held_a := 0.12
var held_w := 0.0
var touch := false                       ## last pointer was a finger
var steer_touch := 0.0
var focus: Variant = null                ## Vector4 x, y, dist, tilt: the camera goes there instead
var focus_rate := 3.0
const SIZE := 1.3                        ## the letter is drawn a little larger than it flies, so the eye never loses it
var big := SIZE                          ## larger still: held up closer to the audience, on the title

var _anchor := Vector2.ZERO
var _samples: Array[Vector4] = []        ## where the hand was: px x, px y, seconds, number of the picture
var _frame_t := 0.0                      ## when the last picture was worked out
var _off := Vector2.ZERO                 ## drawn position minus simulated one, fading after the release
var _off_v := Vector2.ZERO               ## it leaves with the speed of the hand, whatever the hand was worth
var _grip := Vector2.ZERO                ## where on the letter the fingers are
var _cam := Vector4(0, 9, 52, 0)         ## x, y, dist, tilt
var _cam_v := Vector4.ZERO
var _snap := true
var _slow := 1.0
var _slow_t := 0.0
var _wind := 0.0
var _deep := 0.0                         ## how far behind its usual place the letter is: on a roof
var _still_t := 0.0
var _rest: Dictionary = {}
var _grab_t := 0.0
var _lie := 0.0
var _last_puff := 0.0
var _gate_t := -1.0                      ## seconds since the letter flew through the gate, -1 before
var _gate_p := Vector2.ZERO
var _gate_v := 0.0
var _gate_a := 0.0
var _back := 0.0


func _init() -> void:
	plane = PlaneView.new()
	trail = Trail.new()
	fx = Fx.new()
	items = ItemsView.new()
	items.fx = fx
	shadow = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(3.2, 2.2)
	q.orientation = PlaneMesh.FACE_Y
	shadow.mesh = q
	var sm := ShaderMaterial.new()
	sm.shader = preload("res://shaders/blob.gdshader")
	sm.render_priority = 5
	shadow.material_override = sm
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	backing = MeshInstance3D.new()
	var bq := QuadMesh.new()
	bq.size = Vector2(9.0, 6.4)
	backing.mesh = bq
	var bm := ShaderMaterial.new()
	bm.shader = preload("res://shaders/backing.gdshader")
	bm.render_priority = 28
	backing.material_override = bm
	backing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Go to a place in a world. Builds the stage if it is another one.
func open(w: int, x: float) -> void:
	var part := Looks.district_id(w, x)
	if w != world or part != district or stage == null:
		if stage:
			for n: Node in [plane, trail, fx, items, shadow, backing] + guests:
				if n.get_parent():
					n.get_parent().remove_child(n)
			remove_child(stage)
			stage.queue_free()
			loft = null
		world = w
		district = part
		stage = Stage.new()
		add_child(stage)
		stage.setup(w, x)
		gen = LevelGen.new(w, stage.look.get("marks", []), x)
		marks = Landmarks.new()
		stage.add_child(marks)
		marks.setup(stage, gen, fx)
		for n: Node in [items, plane, trail, fx, shadow, backing]:
			stage.add_child(n)
		stage.traffic.fx = fx                                   # exhaust, sparks and steam share the letter's particles
	else:
		gen = LevelGen.new(w, stage.look.get("marks", []), x)      # fresh coins every throw
		marks.renew(gen)
	gen.forget(Game.d.cranes, Game.d.letters, Game.d.charms)
	if Game.level("steer") > 0 and Game.level("arm") > 3 and Loft.ready_():            # from here on somebody may get that far: no hiccup on the way up
		SetKit.get_set("loft")
	place(x)
	_snap = true


## Lay the letter down at x and get ready for a throw.
func place(x: float) -> void:
	var st := Game.stats()
	session = FlightSession.new(gen, st)
	session.clock = Stage.now
	session.ready_at(x)
	_anchor = Vector2(x, gen.ground(x) + HAND)
	sweet = FlightSession.sweet_angle(gen, st, x, _anchor.y)
	_lay_coins(st, x)
	items.setup(gen, session)
	marks.session = session
	plane.set_paper(Game.d.paper)
	plane.set_levels(Game.d.levels)
	plane.set_glow(0.0)
	plane.set_flame(false)
	_let_go()
	held = Vector2(x, gen.ground(x) + 0.30)
	held_v = Vector2.ZERO
	held_a = 0.10
	held_w = 0.0
	_off = Vector2.ZERO
	_off_v = Vector2.ZERO
	_rest = {}
	_gate_t = -1.0
	_lie = 1.0
	trail.stop()
	mode = Mode.READY
	focus = null


## A rainbow of coins where a good throw goes.
func _lay_coins(st: PlaneStats, x: float) -> void:
	var pts := FlightSession.preview(gen, st, x, _anchor.y, st.throw_max * 0.96, deg_to_rad(sweet), 1.6, float(gen.world.swoop.gap) * 1.2)
	for i in range(3, mini(pts.size(), 9)):
		gen.items.append(LevelGen.Item.new(&"coin", pts[i].x, pts[i].y, 0.0))
	# nothing lies on top of the letter: a power-up that would hangs where the throw goes past, a wave waits a little behind
	for it in gen.items:
		var q: Dictionary = Powers.LIST.get(String(it.kind), {})
		if q.is_empty() or absf(it.x - x) > 5.5 or absf(it.y - _anchor.y) > 6.0:
			continue
		if q.low:
			it.y += gen.ground(x - 9.0) - gen.ground(it.x)
			it.x = x - 9.0
		else:
			var to: Vector2 = pts[mini(10, pts.size() - 1)]
			it.x = to.x
			it.y = to.y
		it.gx = it.x
		it.gy = it.y
	gen.items.sort_custom(LevelGen._before)


# --- hand --------------------------------------------------------------------------------------------------------------

func _unhandled_input(e: InputEvent) -> void:
	if not input_on:
		_let_go()                                        # a card is open: whatever the finger does now is meant for the card
		return
	if e is InputEventScreenTouch:                       # fingers steer by themselves: the other thumb may be on a button
		touch = true
		if e.pressed and mode == Mode.FLIGHT and _finger < 0:
			_finger = e.index
			_touch_from = e.position
		elif not e.pressed and e.index == _finger:
			_let_go()
		return
	if e is InputEventScreenDrag:
		touch = true
		if mode == Mode.FLIGHT and _finger < 0:          # it stayed on the glass the whole time
			_finger = e.index
			_touch_from = e.position
		if mode == Mode.FLIGHT and e.index == _finger:
			steer_touch = clampf((_touch_from.y - e.position.y) / (get_viewport().get_visible_rect().size.y * 0.13), -1.0, 1.0)
		return
	if e is InputEventMouseMotion and e.relative.length_squared() > 0.0 and e.device != InputEvent.DEVICE_ID_EMULATION:
		touch = false
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			if mode == Mode.READY and _over_plane(e.position):
				grab(e.position)
				get_viewport().set_input_as_handled()
		elif mode == Mode.HELD:
			_sample(e.position)
			release()
			get_viewport().set_input_as_handled()
	elif e is InputEventMouseMotion:
		if mode == Mode.HELD:
			_sample(e.position)
	elif e.is_action_pressed("kick") and mode == Mode.FLIGHT and not e.is_echo():
		kick()

var _touch_from := Vector2.ZERO
var _finger := -1                        ## the one that steers


func _let_go() -> void:
	_finger = -1
	steer_touch = 0.0


func kick() -> void:
	if mode == Mode.FLIGHT:
		session.kick()


## World position on the play plane under a point of the screen.
func at(px: Vector2) -> Vector2:
	var o := stage.cam.project_ray_origin(px)
	var n := stage.cam.project_ray_normal(px)
	var t := -o.z / n.z
	return Vector2(o.x + n.x * t, o.y + n.y * t)


func on_screen(p: Vector2) -> Vector2:
	return stage.cam.unproject_position(Vector3(p.x, p.y, 0.0))


func _over_plane(px: Vector2) -> bool:
	var h := get_viewport().get_visible_rect().size.y
	return on_screen(held).distance_to(px) < maxf(h * (0.16 if touch else 0.13), 60.0) * lerpf(1.0, big, 0.4)


func hovering() -> bool:
	return mode == Mode.READY and _over_plane(get_viewport().get_mouse_position())


func grab(px: Vector2) -> void:
	if mode != Mode.READY:
		return
	mode = Mode.HELD
	_samples.clear()
	_sample(px)
	_grab_t = 0.0
	_grip = held - at(px)
	trail.life = 0.30
	trail.start()
	Audio.sfx("grab", 0.8, randf_range(0.95, 1.08))
	fx.puff(Vector3(held.x, held.y - 0.2, 0.3), 4, 2.5, Color("c9a26a"), 0.5)
	grabbed.emit()


## Seconds on the wall clock. Tests that run faster than real time set their own, and bring their own hand.
var test_clock := -1.0
var hand_at := Vector2.INF

func _now() -> float:
	return test_clock if test_clock >= 0.0 else Time.get_ticks_usec() * 1e-6


## One place per picture: whatever the hand did since the last one arrives in the same instant. The grip itself always stays.
func _sample(px: Vector2) -> void:
	var s := Vector4(px.x, px.y, _now(), Engine.get_process_frames())
	if _samples.size() > 1 and _samples[-1].w == s.w:
		_samples[-1] = s
		return
	_samples.append(s)
	if _samples.size() > 60:
		_samples.pop_front()


## How the hand was moving just now, in screen heights per second, y up. The same swing has to give the same throw on every machine:
## the last picture only holds a piece of it, so the one before may speak for it, and a swing that fits in between two pictures
## is taken for a quick one.
func _hand_speed() -> Vector2:
	var n := _samples.size()
	if n < 2:
		return Vector2.ZERO
	var pic := Engine.get_process_frames()
	var gap := _now() - _frame_t
	var v := _slope(n, gap)
	if n > 2 and _samples[n - 1].w >= pic and _samples[n - 2].w >= pic - 1:
		var before := _slope(n - 1, gap)
		if before.length() > v.length():
			v = (before + v).normalized() * before.length()
	if n > 2 and gap > 0.1:
		var both := (_samples[n - 1] - _samples[n - 3]) / clampf(_samples[n - 1].z - _samples[n - 3].z, 0.012, 0.2)
		if Vector2(both.x, both.y).length() > v.length():
			v = Vector2(both.x, both.y)
		if v.x < 0.0 and _samples[n - 1].x == _samples[n - 2].x:      # moved back, and then nothing for a whole long picture: it lies still
			return Vector2.ZERO
	v = _late(v, n)
	v /= get_viewport().get_visible_rect().size.y
	return Vector2(v.x, -v.y)


## Hands brake while the finger is still lifting. What they did a few hundredths of a second ago counts, less and less;
## a hand that has been lying still for a tenth of a second is still.
func _late(v: Vector2, n: int) -> Vector2:
	var best := v
	for k in range(n - 1, 2, -1):
		var age := _samples[n - 1].z - _samples[k - 1].z
		if age > 0.09:
			break
		var u := _slope(k, 0.0) * clampf((0.11 - age) / 0.07, 0.0, 1.0)
		if u.length() > best.length():
			best = u
	if v.length() > best.length() * 0.35 and v.dot(best) > 0.0:      # as hard as it was, but where it is going now
		return v.normalized() * best.length()
	return best


## The same for a hand whose places were written down beforehand.
func _samples_speed(tall: float) -> Vector2:
	var v := _slope(_samples.size(), 0.0) / tall
	return Vector2(v.x, -v.y)


## Pixels per second over the places that belong to the same movement as number n - 1.
func _slope(n: int, gap: float) -> Vector2:
	var b := _samples[n - 1]
	var from := n - 1
	while from > 0 and (b.z - _samples[from - 1].z <= WINDOW or _samples[from - 1].w >= b.w - 1.0):
		from -= 1
	if from == n - 1:
		if gap < 0.05:
			return Vector2.ZERO
		from -= 1                                             # slow pictures: it lay still until the last one
	if from == n - 2:
		var a := _samples[from]
		return Vector2(b.x - a.x, b.y - a.y) / clampf(b.z - a.z if b.w == a.w + 1.0 else gap, 0.012, 0.2)
	var mt := 0.0
	var mp := Vector2.ZERO
	for i in range(from, n):
		mt += _samples[i].z / (n - from)
		mp += Vector2(_samples[i].x, _samples[i].y) / (n - from)
	var num := Vector2.ZERO
	var den := 0.0
	for i in range(from, n):
		num += (Vector2(_samples[i].x, _samples[i].y) - mp) * (_samples[i].z - mt)
		den += (_samples[i].z - mt) * (_samples[i].z - mt)
	return num / den if den > 1e-9 else Vector2.ZERO


## Let go. There is nothing to aim and nothing to stretch: the letter flies on the way the hand was moving, as hard as the
## hand was fast. A hand that is not moving only puts it down again.
func release() -> void:
	var v := _hand_speed()
	if v.length() < SLOW:
		_put_down()
		fumbled.emit("still" if _grab_t > 0.12 else "click")
		return
	throw(power_of(v.length(), full()), v.angle(), v * _tall())


func _put_down() -> void:
	mode = Mode.READY
	_lie = 0.0
	trail.stop()
	Audio.loop("wind", 0.0)


func full() -> float:
	return FULL_TOUCH if touch else FULL


## What a hand is worth that moves so many screen heights in a second, 0..1.
static func power_of(v: float, all := FULL) -> float:
	return pow(clampf(v / all, 0.0, 1.0), 0.9)


## Metres from the top of the picture to the bottom, where the letter flies.
func _tall() -> float:
	return _cam.z * 2.0 * Stage.HALF


## power 0..1, angle in radians; beyond 90 degrees it goes left. hand: how fast the hand really was, metres per second.
func throw(power: float, ang: float, hand := Vector2.ZERO) -> void:
	var left := absf(ang) > PI * 0.5
	var a := ang if not left else (PI - ang if ang > 0.0 else -PI - ang)
	a = clampf(a, deg_to_rad(-40.0), deg_to_rad(85.0))
	var crisp := power > 0.86 and absf(a - deg_to_rad(sweet)) < deg_to_rad(5.0)
	var st := session.stats
	var spd := lerpf(st.throw_min, st.throw_max, power) * (1.08 if crisp else 1.0)
	var way := a if not left else PI - a
	if mode == Mode.HELD:
		# it starts where the hand lets go. An arm has only so much strength: what it spent on lifting is missing in the speed
		var g: float = FlightModel.G * float(gen.world.gravity) * st.gravity
		spd = sqrt(maxf(spd * spd - 2.0 * g * (held.y - _anchor.y), 30.0))
		session.launch(held.y, spd, way, crisp, held.x)
		_off = Vector2.ZERO
		_off_v = (hand - Vector2.from_angle(way) * spd).limit_length(75.0)
	else:
		session.launch(_anchor.y, spd, way, crisp)
		_off = held - _anchor
		_off_v = Vector2.ZERO
	mode = Mode.FLIGHT
	trail.life = 1.2 + 0.4 * power
	trail.start()
	_wind = 0.0
	stage.shake(0.35 + 0.35 * power)
	Audio.sfx("throw", 0.6 + 0.4 * power, 0.85 + 0.3 * power)
	var p := Vector3(held.x, held.y, 0.2)
	fx.scraps(p, Vector3(-cos(a) * 3.0, 1.0, 0), 6, [Pal.PAPER, Color("dfe7f5")], 0.14)
	for i in 5:
		fx.put(Fx.STREAK, p + Vector3(fx.r(-1.5, 0.5), fx.r(-0.8, 0.8), 0), Vector3(cos(a), sin(a), 0) * spd * fx.r(0.6, 1.3) * session.dir, 0.12, 0.35, Color("cfeaff"), 0.8, 0.0, 1.0, 0.0, 0.12)
	if crisp:
		_slow_t = 0.10
		_slow = 0.12
		stage.shake(0.8)
		fx.burst(p, Pal.GOLD, 16, 15.0)
		Audio.sfx("crisp")
	thrown.emit({"power": power, "angle": rad_to_deg(a), "crisp": crisp, "left": left, "speed": spd})


# --- every frame -----------------------------------------------------------------------------------------------------------

func _process(real_dt: float) -> void:
	_frame_t = _now()
	if stage == null or mode == Mode.OFF and not visible:
		return
	real_dt = minf(real_dt, 0.1)
	if _slow_t > 0.0:
		_slow_t -= real_dt
	else:
		_slow = move_toward(_slow, 1.0, real_dt * 5.0)
	var dt := real_dt * _slow * speed
	stage.beat = Audio.beat
	stage.hush = move_toward(stage.hush, 1.0 if mode == Mode.READY or mode == Mode.HELD else 0.0, real_dt * 3.0)
	match mode:
		Mode.READY, Mode.HELD:
			_hold(dt)
		Mode.FLIGHT:
			_fly(dt)
		Mode.STILL:
			session.idle(dt)
			_still_t += dt
			if _gate_t < 0.0:
				plane.still(session.view_theta(), session.dir < 0.0)
			if _gate_t >= 0.0:
				_victory(dt)
			if not _rest.is_empty() and _still_t > (0.55 if not _rest.gate else 2.2):
				var info := _rest
				_rest = {}
				rested.emit(info.gate, info)
	if session:
		var p := held
		if mode == Mode.FLIGHT or mode == Mode.STILL:
			p = Vector2(session.view_x(), session.view_y()) + _off
			if _off.y < 0.0:                                  # thrown at the ground: the hand's speed does not dig
				p.y = maxf(p.y, minf(session.view_y(), gen.terrain.height(p.x, session.clock) + 0.3))
		if mode == Mode.STILL and _gate_t >= 0.0:
			p = _gate_p
		# a letter on a roof lies in the middle of it; everywhere else it is in front of everything
		var deep := 0.0
		if (mode == Mode.FLIGHT or mode == Mode.STILL) and not session.riding.is_empty():
			deep = -2.1 * smoothstep(3.2, 0.7, session.m.y - float(session.riding.top))
		_deep = lerpf(_deep, deep, 1.0 - exp(-real_dt * 7.0))
		plane.position = Vector3(p.x, p.y, _deep)
		trail.position.z = _deep
		stage.plane_at = p
		backing.position = Vector3(p.x, p.y, _deep - 1.6 * plane.scale.x)
		backing.rotation.z = plane.body.rotation.z
		backing.scale = Vector3.ONE * plane.scale.x * (_cam.z / 50.0 if mode == Mode.FLIGHT else 1.0)
		_back = move_toward(_back, 0.0 if mode == Mode.OFF else (0.50 if mode != Mode.FLIGHT else 0.34), real_dt * 0.8)
		(backing.material_override as ShaderMaterial).set_shader_parameter("dark", _back)
		backing.visible = _back > 0.01 and plane.visible
		if mode != Mode.OFF:
			var k := lerpf(plane.scale.x, big, 1.0 - exp(-real_dt * 7.0))
			plane.scale = Vector3.ONE * (k if absf(k - big) > 0.002 else big)
		var tail := p - Vector2(cos(plane.body.rotation.z), sin(plane.body.rotation.z)) * 0.9 * (1.0 if session.dir > 0.0 else -1.0)
		trail.follow(tail, session.boosted() and mode == Mode.FLIGHT or mode == Mode.HELD and power_of(held_v.length() / _tall(), full()) > 0.86, dt)
		_shade(p)
	_camera(dt, real_dt)
	marks.show_view(_cam.x, stage.half_width_at(0.0), dt)
	_attic(dt)
	items.me = plane.position
	items.aloft = mode == Mode.STILL and _gate_t >= 0.0
	items.show_view(_cam.x - stage.half_width_at(0.0) - 4.0, _cam.x + stage.half_width_at(0.0) + 4.0, dt)


## The place above the sky goes up while the letter is still on its way, and away again when it is out of sight.
func _attic(dt: float) -> void:
	if loft == null:
		if _cam.y < 104.0 or mode != Mode.FLIGHT or not Loft.ready_():
			return
		loft = Loft.new()
		stage.add_child(loft)
		loft.setup(stage, fx)
	elif _cam.y < 96.0:
		loft.leave()
		loft.queue_free()
		loft = null
		return
	loft.session = session
	loft.show_view(_cam.x, stage.half_width_at(0.0), dt)


## Through the gate: the letter flies on by itself, does a loop for joy and waits in front of the new district.
func _victory(dt: float) -> void:
	_gate_t += dt
	var g := gen.ground(gen.length) + 13.0
	var goal := Vector2(gen.length + 30.0, g)
	const UP := 0.55
	const ROUND := 1.15
	if _gate_t < UP:                                     # gather height
		_gate_a = lerp_angle(_gate_a, 0.5 if _gate_p.y < g - 2.0 else 0.0, 1.0 - exp(-dt * 7.0))
		_gate_v = lerpf(_gate_v, 26.0, 1.0 - exp(-dt * 4.0))
	elif _gate_t < UP + ROUND:                           # once around
		_gate_a += TAU / ROUND * dt
		_gate_v = lerpf(_gate_v, 22.0 - 7.0 * sin(_gate_a), 1.0 - exp(-dt * 8.0))
	else:                                                # and hang on the breeze
		var d := goal + Vector2(0, 0.5 * sin(Stage.now * 1.9)) - _gate_p
		var want := clampf(d.angle(), -0.35, 0.35) if d.x > 1.0 else 0.10 + 0.04 * sin(Stage.now * 1.9)
		_gate_a = lerp_angle(wrapf(_gate_a, -PI, PI), want, 1.0 - exp(-dt * 4.0))
		_gate_v = lerpf(_gate_v, clampf(d.length() * 1.6, 0.0, 24.0), 1.0 - exp(-dt * 4.0))
		if d.x < 4.0:
			_gate_p = _gate_p.lerp(goal + Vector2(0, 0.5 * sin(Stage.now * 1.9)), 1.0 - exp(-dt * 1.6))
	_gate_p += Vector2.from_angle(_gate_a) * _gate_v * dt * (1.0 if _gate_t < UP + ROUND or goal.x - _gate_p.x > 4.0 else 0.0)
	_gate_p.y = maxf(_gate_p.y, gen.ground(gen.length) + 2.0)
	plane.fly(_gate_a, 0.0, 0.0, 0.0, 1.0, dt)
	if fx.r(0, 1) < dt * 16.0:
		fx.put(Fx.STAR, Vector3(_gate_p.x, _gate_p.y, 0.1) - Vector3(cos(_gate_a), sin(_gate_a), 0) * 1.2, fx.dir() * 1.5, fx.r(0.2, 0.45), fx.r(0.5, 1.0), Color("ffe08a"), 1.0, 2.0, 1.0, fx.r(-4, 4))
	if floori(_gate_t / 0.42) != floori((_gate_t - dt) / 0.42) and _gate_t < 3.2:
		fx.confetti(Vector3(gen.length + fx.r(-12.0, 62.0), g + fx.r(4.0, 22.0), fx.r(-6.0, 1.5)), 34, 17.0)


## Where the hand can take it: freely inside the room, then the arm is out and only stretches.
func _arm(p: Vector2) -> Vector2:
	var d := p - _anchor
	var far := maxf(_tall() / 22.0, 1.0)                    # as far on the screen, however far away the camera is
	var lo := ROOM.position * Vector2(far, 1.0)
	var hi := ROOM.end * far
	var c := d.clamp(lo, hi)
	var over := d - c
	c += Vector2(signf(over.x) * STRETCH * (1.0 - exp(-absf(over.x) / STRETCH * 0.5)), signf(over.y) * STRETCH * (1.0 - exp(-absf(over.y) / STRETCH * 0.5)))
	return Vector2(_anchor.x + c.x, maxf(_anchor.y + c.y, gen.ground(_anchor.x + c.x) + 0.42))


func _hold(dt: float) -> void:
	session.idle(dt)
	if mode == Mode.HELD:
		_in_hand(dt)
	else:
		# lies on the ground, then the breeze holds it up, ready
		var g := gen.ground(_anchor.x)
		_lie = move_toward(_lie, 0.0, dt * 1.6)
		var up := smoothstep(0.0, 1.0, 1.0 - _lie)
		var t := Stage.now
		var want := Vector2(_anchor.x, lerpf(g + 0.30, _anchor.y - 0.55 + 0.16 * sin(t * 2.1), up))
		var hov := 1.0 if input_on and hovering() else 0.0
		want.y += 0.22 * hov
		var n := maxi(1, ceili(dt / 0.012))
		var h := dt / n
		held_v = held_v.limit_length(60.0)
		for i in n:
			held_v = held_v * exp(-h * 9.0) + (want - held) * 60.0 * h
			held += held_v * h * 3.0
		held.y = maxf(held.y, gen.ground(held.x) + 0.30)
		held_a = lerp_angle(held_a, lerpf(0.02, 0.16 + 0.05 * sin(t * 2.1 + 0.8) + 0.05 * hov, up), 1.0 - exp(-dt * 6.0))
		held_w = 0.0
		plane.in_hand(held_a, Vector2.ZERO, Vector2.ZERO, 0.0, dt)


## Between two fingers. The paper has a weight: it lags a little behind the hand, swings through when the hand stops, turns
## its nose into the wind of its own movement, and has a speed of its own that it keeps when the fingers open.
func _in_hand(dt: float) -> void:
	_grab_t += dt
	if hand_at == Vector2.INF and _grab_t > 0.1 and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_put_down()                                         # let go while a menu was open: that was not a throw
		return
	_grip *= exp(-dt * 7.0)                                 # the fingers find the keel
	# where the last event was, not where the system thinks its pointer is: a finger does not move that one
	var goal := (at(Vector2(_samples[-1].x, _samples[-1].y)) if hand_at == Vector2.INF else hand_at) + _grip
	var want := _arm(goal)
	var was := held_v
	var n := maxi(1, ceili(dt / 0.004))                     # small steps, or it flies to pieces on a slow machine
	var h := dt / n
	var t := Stage.now
	for i in n:
		held_v += ((want - held) * 2400.0 - held_v * 86.0) * h
		held += held_v * h
		var sp := held_v.length()
		var a := 0.13 + 0.04 * sin(t * 2.1)
		if sp > 1.5:
			var va := held_v.angle()
			if absf(va) > PI * 0.5:                           # moved backwards: the fingers keep the nose in front
				va = clampf((-held_v).angle(), -0.7, 0.8) * 0.7
			a = lerp_angle(a, clampf(va, -1.0, 1.4), smoothstep(1.5, 13.0, sp))
		held_w += (wrapf(a - held_a, -PI, PI) * 400.0 - held_w * 27.0) * h
		held_a += held_w * h
	if not held.is_finite() or held.distance_to(want) > 12.0:
		held = want
		held_v = Vector2.ZERO
		held_w = 0.0
	held.y = maxf(held.y, gen.ground(held.x) + 0.36)
	plane.in_hand(held_a, held_v, (held_v - was) / maxf(dt, 0.001), 1.0, dt)
	var fast := clampf(held_v.length() / (full() * _tall()), 0.0, 1.0)
	Audio.loop("wind", fast * fast * 0.5, 0.7 + 0.9 * fast)
	if fast > 0.3 and fx.r(0, 1) < dt * 60.0 * fast:
		fx.put(Fx.STREAK, Vector3(held.x, held.y, 0.1) + fx.dir() * 0.9, Vector3(held_v.x, held_v.y, 0) * 0.35, 0.07, 0.22, Color("dff4ff"), 0.7 * fast, 0.0, 1.0, 0.0, 0.5)
	# a real throw that is let go too late: the arm is out, the hand still races on to the right, and it slips from the fingers.
	# Whoever only carries it about can carry it anywhere
	if goal.x - want.x > 1.0 and _grab_t > 0.05:
		var v := _hand_speed()
		if power_of(v.length(), full()) > 0.62 and absf(v.angle()) < deg_to_rad(62.0):
			release()


func _fly(dt: float) -> void:
	var s := session
	if auto:
		auto.fly(s, dt)
	elif input_on:
		var st := Input.get_axis("nose_down", "nose_up")
		if Game.setting("invert"):
			st = -st
		s.stick = clampf(st + steer_touch, -1.0, 1.0)
		s.slow = Input.get_action_strength("brake")
		s.fast = Input.get_action_strength("dive")
		s.burn = Input.is_action_pressed("burn") or touch_burn
	s.advance(dt)
	var n := maxi(1, ceili(dt / 0.01))                        # the speed of the hand goes over into the speed of the flight
	for i in n:
		_off_v += (-_off * 64.0 - _off_v * 16.0) * dt / n
		_off += _off_v * dt / n
	var m := s.m
	plane.fly(s.view_theta(), m.elevator if s.stats.steer else 0.0, m.pinch, m.flare, m.load_factor, dt, s.dir < 0.0, m.shiver())
	plane.set_flame(s.burning or s.t_cracker > 0.0, 1.0)
	plane.set_glow(clampf(s.t_bolt, 0.0, 0.5) + clampf(s.t_comet, 0.0, 0.4) + clampf(s.t_tail, 0.0, 0.25), Color("8fe0ff") if s.t_bolt > 0.0 else Color("ffc04d"))
	var list := s.events
	s.events = []
	for e in list:
		_react(e)
		happened.emit(e)
	_effects(dt)
	stage.wonder = clampf(maxf((m.speed() - 14.0) / 24.0, (m.height - 14.0) / 40.0), 0.0, 1.0)
	if s.phase == FlightSession.Phase.DONE:
		mode = Mode.STILL
		_still_t = 0.0
		plane.set_flame(false)
		plane.set_glow(0.0)
		trail.stop()
		Audio.loop("wind", 0.0)
		Audio.loop("fire", 0.0)
		Audio.loop("surf", 0.0)

var touch_burn := false


func _effects(dt: float) -> void:
	var s := session
	var m := s.m
	var p := Vector3(s.view_x(), s.view_y(), 0.0)
	var v := Vector3(m.vx * s.dir, m.vy, 0.0)
	var sp := m.speed()
	if s.sunk >= 0.0:
		_wet(p)
		return
	_wind = lerpf(_wind, clampf((sp - 6.0) / 30.0, 0.0, 1.0), 1.0 - exp(-dt * 5.0))
	Audio.loop("wind", _wind * _wind * 0.55, 0.75 + 0.75 * _wind)
	Audio.loop("fire", 0.55 if s.burning or s.t_cracker > 0.0 or s.t_comet > 0.0 else 0.0)
	Audio.loop("surf", 0.5 if s.in_wave else 0.0)
	var back := p - Vector3(cos(m.theta) * s.dir, sin(m.theta), 0) * 1.1
	if s.burning or s.t_cracker > 0.0:
		for i in 2:
			fx.put(Fx.SPARK, back, v * 0.4 + fx.dir() * fx.r(1, 6) - v.normalized() * 6.0, fx.r(0.15, 0.45), fx.r(0.2, 0.5), Color("ffb030") if i else Color("ff5a2a"), 1.0, 6.0, 1.5)
		if fx.r(0, 1) < dt * 26.0:
			fx.put(Fx.PUFF, back, v * 0.15 + Vector3(0, 1.0, -1.0), fx.r(0.5, 0.9), fx.r(0.5, 0.9), Color("8a86a0"), 0.0, -2.0, 1.5)
	if s.t_comet > 0.0 or s.t_tail > 0.0:
		for i in 2 if s.t_comet > 0.0 else 1:
			fx.put(Fx.STAR, back + fx.dir() * fx.r(0, 0.8), v * 0.25 + fx.dir() * 1.5, fx.r(0.15, 0.42), fx.r(0.4, 0.9), Color("ffe08a"), 1.0, 2.0, 1.0, fx.r(-4, 4))
	if s.t_bolt > 0.0 and fx.r(0, 1) < dt * 40.0:
		fx.put(Fx.STREAK, p + fx.dir() * 0.8, fx.dir() * fx.r(8, 20) + v * 0.6, 0.14, 0.16, Color("9fe8ff"), 1.0, 0.0, 2.0, 0.0, 0.10)
	if s.t_magnet > 0.0 and fx.r(0, 1) < dt * 7.0:
		fx.put(Fx.RING, p, v * 0.9, 9.0, 0.5, Color("ffb648"), 0.5)
	if s.t_lantern > 0.0 and fx.r(0, 1) < dt * 14.0:
		fx.put(Fx.SPARK, p + Vector3(fx.r(-1, 1), 3.0, 0), Vector3(v.x * 0.6, -1.5, 0), 0.3, 0.9, Color("ffc46a"), 1.0, -1.0, 0.5)
	if s.t_soak > 0.0 and fx.r(0, 1) < dt * 20.0:
		fx.put(Fx.SEED, p + Vector3(fx.r(-1, 1), -0.2, 0), Vector3(v.x * 0.5, -5, 0), 0.16, 0.6, Color("8fc9ff"), 0.3, 9.0, 0.3, 0.0)
	if sp > 19.0 and fx.r(0, 1) < dt * (sp - 17.0) * 1.8:
		var off := Vector3(fx.r(4, 16) * s.dir, fx.r(-7, 7), fx.r(-6, 2))
		fx.put(Fx.STREAK, p + off, -v * 0.15, 0.05, 0.35, Color("dff4ff"), 0.55, 0.0, 0.2, 0.0, 1.1)
	if m.is_stalled() and fx.r(0, 1) < dt * 16.0:
		fx.put(Fx.CURL, p + fx.dir() * 0.9, v * 0.5 + fx.dir() * 2.0, fx.r(0.4, 0.8), 0.6, Color("ffd9c0"), 0.3, 0.0, 1.0, 0.0, fx.r(-3, 3))
	if m.height < 1.4 and sp > 7.0 and s.phase == FlightSession.Phase.AIR and Stage.now - _last_puff > 0.07:
		_last_puff = Stage.now
		fx.puff(Vector3(p.x - 1.2 * s.dir, p.y - m.height + 0.1, 0.4), 1, 2.0, _dust(), 0.7)
	if m.height < 3.4 and sp > 7.5 and Stage.now - _honked > 3.2 and s.phase == FlightSession.Phase.AIR:
		for c in stage.traffic.on_road:                      # somebody down there has the right of way
			if absf(c - p.x) < 5.0:
				_honked = Stage.now
				Audio.sfx("horn", 0.38, fx.r(0.86, 1.22))
				break
	var street := stage.city.pavement
	for w in s.waves:                                        # the wind that runs along the street rocks whatever stands or drives there
		stage.traffic.blow(w.x, 8.0, dt * (3.4 if w.big else 2.2))
		street.blow(w.x, 0.0, 7.0, 19.0 if w.big else 13.0)
	if (s.t_comet > 0.0 or s.t_bolt > 0.0) and m.height < 14.0:
		stage.traffic.blow(p.x - 2.0 * s.dir, 9.0, dt * 2.6)
		street.blow(p.x - 2.0 * s.dir, m.height * 0.3, 9.0, 13.0 * s.dir)
	if m.height < 12.0:                                      # and so does the letter itself, when it comes close enough
		street.blow(p.x, m.height, 3.2, Pavement.wake(sp) * signf(v.x))
	for r in street.rustles:
		var near := 1.0 - absf(r.x - p.x) / 18.0
		if near > 0.0:
			Audio.sfx("rustle", clampf(r.y * 0.14, 0.08, 0.45) * near, fx.r(0.85, 1.2), 0.12)
			fx.scraps(Vector3(r.x, stage.terrain.height(r.x) + 3.0, -1.6), Vector3(v.x * 0.25, 2.0, 1.0), 4, [Pal.PAPER, Pal.MINT, Color("d9b98a")], 0.12)
	for c in street.clacks:
		if absf(c.x - p.x) < 16.0:
			Audio.sfx("clack", clampf(c.y * 0.16, 0.03, 0.22) * (1.0 - absf(c.x - p.x) / 16.0), fx.r(0.8, 1.3), 0.05)
	if s.phase == FlightSession.Phase.GROUND and m.touching and sp > 2.5 and Stage.now - _last_puff > 0.045:
		_last_puff = Stage.now
		fx.puff(Vector3(p.x - 0.7 * s.dir, p.y - 0.2, 0.4), 1, 2.0 + sp * 0.15, _dust(), 0.6)
		Audio.sfx("slide", clampf(sp / 26.0, 0.05, 0.4), 0.9 + sp * 0.02, 0.10)


var _honked := -9.0

## Voices of the ones you meet. The rest is told by the fanfare.
const VOICES := {&"scarecrow": "robot", &"ufo": "ufo", &"cat": "purr", &"whale": "spout"}


func _dust() -> Color:
	return (["d2a86c", "b99bd0", "d8a890", "bfeaff", "c8a06a", "dfe6ff", "d2a86c"] as Array).map(func(c: String) -> Color: return Color(c))[mini(world, 6)]


const WATER: Array[Color] = [Color("bfeff0"), Color("8fdfe6"), Color("f2fdff"), Color("d6f7ff")]

## Into the sea: a crown of cellophane, a column in the middle of it, and rings that run away over the waves.
func _plunge(e: Dictionary) -> void:
	var s := session
	var hard := clampf(float(e.speed) / 34.0 + float(e.hit) / 40.0, 0.35, 1.0)
	var top := gen.terrain.height(e.x, s.clock)
	var at_ := Vector3(e.x, top + 0.05, 0.5)
	var on: float = clampf(s.m.vx * s.dir * 0.16, -3.5, 3.5)               # it splashes on, the way the letter came
	trail.stop()
	Audio.loop("wind", 0.0)
	for i in fx.many(26 + int(22 * hard)):                                 # the crown leans outwards
		var a := fx.r(0.0, TAU)
		var v := Vector3(cos(a) * fx.r(2.0, 6.0) + on, fx.r(6.0, 14.0), sin(a) * fx.r(0.6, 2.6)) * (0.55 + 0.6 * hard)
		fx.put(Fx.SCRAP if i % 3 else Fx.SPARK, at_ + Vector3(cos(a) * 0.6, 0.4, sin(a) * 0.4), v, fx.r(0.16, 0.46), fx.r(0.8, 1.5), WATER[i % 4], 0.45 if i % 3 else 1.0, 16.0, 0.30, fx.r(-6, 6), 0.0, fx.r(0.0, 0.4))
	for i in fx.many(9 + int(9 * hard)):                                   # the column comes a moment later, straight up
		fx.put(Fx.SEED, at_, Vector3(fx.r(-0.8, 0.8) + on * 0.4, fx.r(9.0, 18.0) * (0.55 + 0.55 * hard), fx.r(-0.4, 0.8)), fx.r(0.22, 0.50), fx.r(0.9, 1.6), WATER[i % 4], 0.5, 18.0, 0.25, 0.0, 0.0, 0.0, 0.08 + 0.05 * (i % 3))
	fx.puff(at_ + Vector3(0, 0.6, 0), 4 + int(4 * hard), 3.4 + 2.0 * hard, Color("e2fbff"), 0.9)
	stage.shake(0.25 + 0.45 * hard)
	Audio.sfx("splash", 0.55 + 0.45 * hard, 1.16 - 0.26 * hard)
	_under = 0


var _under := 0                          ## 1 while the letter is below the surface: it comes up with a small splash

## Bubbles while it is down there, and the moment it is up again.
func _wet(p: Vector3) -> void:
	var s := session
	var deep := gen.terrain.height(p.x, s.clock) - p.y
	if deep > 0.30:
		_under = 1
		if fx.r(0, 1) < 0.55:
			fx.put(Fx.SEED, p + Vector3(fx.r(-0.9, 0.7), fx.r(-0.1, 0.2), 0.3), Vector3(fx.r(-0.4, 0.4), fx.r(1.2, 2.4), 0), fx.r(0.08, 0.20), clampf(deep / 1.8, 0.15, 0.9), Color("eafcff"), 0.7, -1.5, 0.6)
	elif _under == 1 and deep < 0.05:
		_under = 2
		for i in fx.many(12):
			fx.put(Fx.SCRAP if i % 2 else Fx.SPARK, p + Vector3(fx.r(-0.9, 0.9), 0.1, 0.5), Vector3(fx.r(-2.2, 2.2), fx.r(1.8, 4.6), fx.r(-0.4, 1.0)), fx.r(0.10, 0.24), fx.r(0.5, 0.9), WATER[i % 4], 0.6, 14.0, 0.4, fx.r(-5, 5))
		if stage.water:
			stage.water.splash(p.x, 0.0, 0.45)
		Audio.sfx("splash", 0.22, 1.7)
		plane.flick(0.8)


## What the world does when something happens to the letter.
func _react(e: Dictionary) -> void:
	var s := session
	var p := Vector3(s.view_x(), s.view_y(), 0.2)
	match e.kind:
		&"coin":
			items.take_coin(e)
			fx.coin(Vector3(e.x, e.y, 0.3), Color("fff0a0") if e.ink else (Color("ffcf4a") if s.stats.coin_value > 10 else Color("f0b878")), e.ink)
			Audio.note("coin", int(e.streak) - 1, 0.55 if not e.ink else 0.8, world)
			if e.ink:
				Audio.sfx("ink", 0.5)
		&"power":
			_power(e, p)
		&"kick":
			fx.burst(p, Pal.RED, 14, 13.0)
			stage.shake(0.5)
			Audio.sfx("kick")
		&"wave":
			fx.curls(p + Vector3(-1, -0.5, 0), Vector3(14, 5, 0), 8, 1.4)
			fx.scraps(p, Vector3(10, 8, 0), 10, [Pal.MINT, Pal.PAPER, Color("d9b98a")])
			stage.shake(0.6 if not e.big else 1.0)
			Audio.sfx("gust", 1.0, 1.0 if not e.big else 0.8)
		&"bounce":
			fx.puff(p - Vector3(0, 0.3, 0), 9, 6.0, _dust())
			fx.burst(p, Color("ff9ec0"), 8, 9.0)
			stage.city.pavement.thump(p.x, 0.45)
			stage.shake(0.55)
			Audio.sfx("bounce")
		&"rescue":
			fx.scraps(p, Vector3(4, 9, 0), 16, [Pal.PAPER, Color("cfe0ff"), Pal.MINT])
			stage.shake(0.4)
			Audio.sfx("cranes")
		&"touchdown" when e.get("wet", false):
			_plunge(e)
		&"touchdown":
			var hit: float = clampf(float(e.hit) / 9.0, 0.15, 1.0)
			fx.puff(p - Vector3(0, 0.3, 0), 5 + int(hit * 8), 3.0 + hit * 4.0, _dust())
			fx.scraps(p, Vector3(float(e.speed) * 0.3, 4.0 * hit, 0), int(3 + hit * 6), [Color("c9a26a"), Pal.PAPER], 0.14)
			stage.shake(hit * 0.7)
			stage.city.pavement.thump(p.x, hit)
			if stage.traffic.startle(p.x, 6.0 + 12.0 * hit) > 0:
				_honked = Stage.now
				Audio.sfx("horn", 0.30, fx.r(0.86, 1.22))
			Audio.sfx("land", 0.4 + 0.6 * hit, 1.1 - 0.25 * hit)
		&"stall":
			Audio.sfx("stall", 0.45)                        # the paper flutters and the wind goes quiet, no more than that
		&"recover":
			fx.curls(p, Vector3(m_vx(), 0, 0), 4)
			Audio.sfx("recover", 0.6)
		&"loop":
			fx.burst(p, Pal.GOLD, 16, 12.0)
			Audio.sfx("loop")
		&"golden_crane", &"letter", &"charm":
			fx.burst(Vector3(e.x, e.y, 0.3), Pal.GOLD if e.kind == &"golden_crane" else Color("b987ff"), 26, 18.0)
			fx.confetti(Vector3(e.x, e.y, 0.3), 30, 12.0)
			_slow_t = 0.22
			_slow = 0.25
			Audio.sfx("secret")
			Audio.duck(0.5)
		&"parcel":
			fx.confetti(Vector3(e.x, e.y, 0.3), 26, 12.0, [Pal.GOLD, Color("ffe79a"), Color("d9b98a"), Pal.PAPER])
			Audio.sfx("parcel")
		&"punch":
			fx.burst(Vector3(e.x, e.y, 0.3), Pal.VIOLET, 20, 18.0)
			_snap_after_punch(float(e.to_x) - float(e.x))
			fx.burst(Vector3(e.to_x, e.to_y, 0.3), Pal.VIOLET, 20, 18.0)
			trail.start()
			Audio.sfx("punch")
		&"planet":
			fx.puff(p, 3, 4.0, Color("dfe6ff"))
			Audio.sfx("skip", 0.5, 0.7)
		&"special":
			fx.confetti(Vector3(e.x, e.y, 0.4), 40, 14.0)
			_slow_t = 0.25
			_slow = 0.3
			stage.shake(0.5)
			Audio.sfx("secret", 0.8 if VOICES.has(StringName(e.what)) else 1.0)
			if VOICES.has(StringName(e.what)):
				Audio.sfx(VOICES[StringName(e.what)])
			Audio.duck(0.6)
		&"whale_rise":
			Audio.sfx("whale", 0.9)
			Audio.duck(0.4)
		&"bird":
			var at_ := Vector3(e.x, e.y, 0.3)
			fx.put(Fx.RING, at_, Vector3.ZERO, 3.6, 0.40, Color("cdb0ff"), 0.9)
			fx.scraps(at_, Vector3(m_vx() * 0.5, 5, 0), 8, [Pal.PAPER, Color("cdb0ff"), Color("ff9ccf"), Color("8ff0d8")], 0.17)
			Audio.note("chirp", int(e.n) - 1, 0.75, world)
		&"snap":
			var at_ := Vector3(e.x, e.y, 0.5)
			if e.ok:
				fx.burst(at_, Pal.GOLD, 22, 18.0)
				fx.confetti(at_, 24, 14.0, [Pal.GOLD, Color("ffe79a"), Pal.PAPER, Pal.VIOLET])
				_slow_t = 0.10
				_slow = 0.2
				stage.shake(0.4)
				Audio.sfx("double")
			else:
				fx.scraps(at_, Vector3(-4, 6, 0), 26, [Pal.PAPER, Color("dfe7f5"), Color("ffcf4a")], 0.26)
				_slow_t = 0.14
				_slow = 0.12
				stage.shake(1.0)
				Audio.sfx("bite")
		&"flick":
			_slow_t = 0.30
			_slow = 0.22
		&"star":
			fx.burst(Vector3(e.x, e.y, 0.3), Color("ffe79a"), 12, 10.0)
			Audio.note("coin", 5 + int(e.n) * 2, 0.8, world)
		&"torii":
			Audio.note("coin", int(e.n) * 2, 0.8, world)
		&"rest", &"gate":
			_rest = e.duplicate()
			_rest.gate = e.kind == &"gate"
			if e.kind == &"gate":
				fx.confetti(p, 90, 20.0)
				Audio.sfx("confetti", 0.8)
				stage.shake(0.8)
				_slow_t = 0.35
				_slow = 0.2
				Audio.sfx("gate")
				_gate_t = 0.0
				_gate_p = Vector2(session.view_x(), session.view_y())
				_gate_v = clampf(session.m.speed(), 15.0, 34.0)
				_gate_a = clampf(session.m.path_angle(), -0.6, 1.0)
			else:
				Audio.sfx("rest", 0.5)
	marks.react(e)
	if loft:
		loft.react(e)


func m_vx() -> float:
	return session.m.vx * session.dir


func _power(e: Dictionary, p: Vector3) -> void:
	var def: Dictionary = Powers.LIST[String(e.what)]
	var col: Color = ItemsView.INKS[def.ink]
	fx.burst(Vector3(e.x, e.y, 0.3), col, 16, 15.0)
	_slow_t = 0.045
	_slow = 0.15
	stage.shake(0.5)
	match String(e.what):
		"puff":
			fx.seeds(Vector3(e.x, e.y, 0.3), 22)
			Audio.sfx("puff")
		"pinwheel":
			fx.scraps(p, Vector3(m_vx() * 0.8, 3, 0), 12, [Pal.RED, Pal.GOLD, Pal.MINT, Pal.BLUE])
			Audio.sfx("pinwheel")
		"cracker":
			fx.scraps(p, Vector3(m_vx(), 2, 0), 14, [Pal.RED, Pal.GOLD, Color("ff8a5c")])
			Audio.sfx("cracker")
		"kite": Audio.sfx("kite")
		"headline":
			fx.scraps(p, Vector3(m_vx() * 0.6, 7, 0), 18, [Color("ece6d2"), Color("d8d0b8")], 0.34)
			Audio.sfx("headline")
		"magnet": Audio.sfx("magnet")
		"cranes": Audio.sfx("cranes")
		"lantern": Audio.sfx("lantern")
		"bolt":
			fx.splat(p, Color("66d9ff"), 14)
			Audio.sfx("bolt")
		"gear": Audio.sfx("gear")
		"comet":
			stage.shake(1.0)
			Audio.sfx("comet")
	if e.what != &"gust" and e.what != &"wave":
		Audio.sfx("power", 0.5)


func _snap_after_punch(dx: float) -> void:
	_cam.x += dx
	stage.front = maxf(stage.front, _cam.x + 200.0)


# --- eyes --------------------------------------------------------------------------------------------------------------------

func _shade(p: Vector2) -> void:
	var g := gen.terrain.height(p.x, session.clock)
	var lean := gen.terrain.slope(p.x, session.clock)
	if _deep < -0.8 and not session.riding.is_empty():                # it falls on the roof
		g = session.riding.top
		lean = session.riding.slope
	var h := maxf(p.y - g, 0.0)
	shadow.position = Vector3(p.x + h * 0.10, g + 0.06, _deep - h * 0.10)
	shadow.rotation.z = atan(lean)
	shadow.scale = Vector3.ONE * (1.0 + h * 0.03)
	(shadow.material_override as ShaderMaterial).set_shader_parameter("dark", 0.62 * exp(-h / 14.0))
	shadow.visible = h < 60.0 and not gen.terrain.water


func _aspect_dist(base: float, need_w: float) -> float:
	return maxf(base, need_w / (2.0 * Stage.HALF * stage.aspect))


## Where the camera would like to be.
func _wish() -> Vector4:
	if focus != null:
		return focus
	var vh := 2.0 * Stage.HALF
	if mode == Mode.STILL and _gate_t >= 0.0:                # the whole gate, with the letter in front of it
		var d := _aspect_dist(112.0, 74.0)
		return Vector4(gen.length + 26.0, gen.ground(gen.length) + d * vh * 0.385, d, 0.02)
	if mode == Mode.FLIGHT or mode == Mode.STILL:
		var s := session
		var p := Vector2(s.view_x(), s.view_y())
		var g := gen.terrain.height(p.x, s.clock)
		var h := maxf(p.y - g, 0.0)
		var sp := s.m.speed() if mode == Mode.FLIGHT else 0.0
		var d := 45.0 + clampf(h - 6.0, 0.0, 60.0) * 0.98 + clampf(sp - 13.0, 0.0, 30.0) * 0.80
		if mode == Mode.STILL:
			d = 36.0
		attic = smoothstep(136.0, 171.0, p.y)            # up there the show is above the letter
		d = _aspect_dist(lerpf(minf(d, 132.0), 112.0, attic), 30.0)
		var H := d * vh
		var W := H * stage.aspect
		var ahead := W * (0.17 + 0.05 * clampf((sp - 12.0) / 20.0, 0.0, 1.0)) * s.dir
		if mode == Mode.STILL:
			ahead = W * 0.10 * s.dir
		var y := g + H * 0.37
		y = maxf(y, p.y - H * lerpf(0.16, -0.14, attic))  # never lose it off the top
		var tilt := lerpf(lerpf(0.02, 0.12, clampf((p.y - 14.0) / 50.0, 0.0, 1.0)), -0.05, attic)
		return Vector4(p.x + ahead, y, d, tilt)
	var d := _aspect_dist(41.0, 28.0)
	var H := d * vh
	var W := H * stage.aspect
	var g := gen.ground(_anchor.x)
	var lean := (held - _anchor) * 0.10 if mode == Mode.HELD else Vector2.ZERO
	return Vector4(_anchor.x + W * 0.22 + lean.x, g + H * 0.355 + lean.y, d, 0.02)


func _camera(dt: float, real_dt: float) -> void:
	var w := _wish()
	if _snap:
		_snap = false
		_cam = w
		stage.front = minf(stage.front, w.x + 20.0) if stage.front > -1e5 else w.x - 40.0
	else:
		var fast := mode == Mode.FLIGHT and not session.in_hand()
		var rate := focus_rate if focus != null else (6.5 if fast else 4.2)
		var kx := 1.0 - exp(-real_dt * rate)
		var ky := 1.0 - exp(-real_dt * (3.4 if fast else 4.0) * (1.0 if focus == null else focus_rate / 4.0))
		var kd := 1.0 - exp(-real_dt * (1.5 if fast else 2.6) * (1.0 if focus == null else focus_rate / 2.6))
		if fast:
			# carry the plane's own speed along, so the view leads instead of lagging
			_cam.x += session.m.vx * session.dir * dt
			w.x += 0.0
		_cam.x = lerpf(_cam.x, w.x, kx)
		_cam.y = lerpf(_cam.y, w.y, ky)
		_cam.z = lerpf(_cam.z, w.z, kd)
		_cam.w = lerpf(_cam.w, w.w, 1.0 - exp(-real_dt * 1.6))
	stage.show_view(_cam.x, _cam.y, _cam.z, dt, _cam.w)


## Start the camera somewhere else and let it glide home.
func camera_from(v: Vector4) -> void:
	_cam = v
	_snap = false


func camera_now() -> Vector4:
	return _cam
