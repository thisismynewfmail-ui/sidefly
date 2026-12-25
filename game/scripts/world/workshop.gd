class_name Workshop
extends Nook
## The upgrade bench: a mailing tube cut open as a wind tunnel, a fan of paper blades, and your letter hanging in the wind
## with everything you have glued onto it. It shows what an upgrade does before you buy it.

const HOME := Vector3(-5.0, 0.4, 0.6)
const BIG := 5.0                            ## the plane, larger than life
const TUBE := 0.86
const GLIDE := 1.1                          ## seconds along the bench to Madame Crease

var plane: PlaneView
var fx: Fx
var trail: Trail
var demo := ""                              ## upgrade being shown
var parlour: Parlour                         ## Madame Crease, at the dark end of the bench
var visiting := false
var visit := 0.0                            ## 0 at the wind tunnel, 1 in front of her booth
var _blades: Node3D
var _spin := 0.0
var _wind := 1.0                            ## of the fan
var _t := 0.0                               ## time in the demo
var _p := Vector2.ZERO                      ## the plane's wander
var _a := 0.0
var _flash := 0.0
var _coins: Array[Node3D] = []
var _wool: MultiMesh
var _wool_n := 26
var _show := {}                             ## levels it wears
var _gust := 0.0
var _burst_t := -1.0
var _x := 0.0


func _init() -> void:
	super()
	key_m = 1.45
	sky_m = 0.42
	street_m = 0.30
	paint_sky(Color("04050f"), Color("0a0e28"), Color("151033"), Color(0.05, 0.05, 0.14, 0.5), 0.0)
	var dim := kit.own({"tint": Color(0.05, 0.06, 0.14, 0.30)})
	for i in 4:
		put("wk_wall", Vector3(-20.0 + 124.0 * (i - 2), 8.0, -26.0 - 0.1 * absf(i - 2)), 1.15, 0.0, null, dim)
	put("wk_tools", Vector3(24.0, 13.0, -25.0), 1.0, 0.0, null, dim)
	var tube := Node3D.new()
	tube.position.x = -4.0
	tube.scale = Vector3.ONE * TUBE
	add_child(tube)
	var t := put("wk_tunnel", Vector3.ZERO, 1.0, 0.0, tube)
	for c in t.get_children():                              # the address inside would lie right behind the plane
		if c is MeshInstance3D and (c as MeshInstance3D).material_override.render_priority == 10:
			c.visible = false
	put("wk_stand", Vector3(-15.0, 0.0, -1.0), 1.0, 0.0, tube)
	put("wk_stand", Vector3(15.0, 0.0, -1.0), 1.0, 0.0, tube)
	for i in 4:
		put("wk_bench", Vector3(-30.0 + 108.0 * (i - 2), -13.4, 8.0))
	put("wk_jar", Vector3(-31.5, -13.4, 3.0), 1.0)
	put("wk_spool", Vector3(38.0, -13.4, 3.0), 1.0, -0.2)
	var lamp := put("wk_lamp", Vector3(-1.0, 15.0, -5.0), 1.0)
	lamp.set_meta("swing", 1.0)
	_lamp = lamp
	var fan := Node3D.new()
	fan.position = Vector3(23.5, -0.6, -2.0)
	fan.rotation.y = -1.10
	fan.scale = Vector3.ONE * 0.86
	add_child(fan)
	put("wk_fan", Vector3.ZERO, 1.0, 0.0, fan)
	_blades = put("wk_blades", Vector3(0, 0, 0.6), 1.0, 0.0, fan)
	fx = Fx.new()
	add_child(fx)
	plane = PlaneView.new()
	plane.scale = Vector3.ONE * BIG
	add_child(plane)
	# threads of wool show where the air goes
	_wool = MultiMesh.new()
	_wool.transform_format = MultiMesh.TRANSFORM_3D
	_wool.use_custom_data = true
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	q.subdivide_width = 24
	_wool.mesh = q
	_wool.instance_count = _wool_n
	_wool.custom_aabb = AABB(Vector3(-60, -30, -30), Vector3(120, 60, 60))
	var wn := MultiMeshInstance3D.new()
	wn.multimesh = _wool
	var wm := ShaderMaterial.new()
	wm.shader = load("res://shaders/wool.gdshader")
	wm.render_priority = 15
	wn.material_override = wm
	add_child(wn)
	_air = wm

var _lamp: Node3D
var _air: ShaderMaterial


## Down to the end of the bench, where the light flickers. She is built the first time somebody goes there.
func call_on(yes: bool) -> void:
	visiting = yes
	if yes and parlour == null:
		parlour = Parlour.new()
		add_child(parlour)


func exit() -> void:
	super()
	visiting = false
	visit = 0.0
	if parlour:
		parlour.cancel()
		parlour.visible = false


func refresh(levels: Dictionary) -> void:
	_show = levels.duplicate()
	plane.set_paper(Game.d.paper)
	plane.set_levels(levels)


## Something was just glued on.
func celebrate(id: String, levels: Dictionary) -> void:
	var before := plane.parts.keys()
	refresh(levels)
	_flash = 1.0
	_burst_t = 0.0
	var at := plane.position
	for k: String in plane.parts:
		if not before.has(k):
			at = (plane.part_node(k) as Node3D).global_position
			var n: Node3D = plane.part_node(k)
			n.scale = Vector3.ONE * 3.2
			create_tween().tween_property(n, "scale", Vector3.ONE, 0.42).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	at.z += 1.5
	var col: Color = {"red": Pal.RED, "blue": Color("5aa0ff"), "gold": Pal.GOLD, "mint": Pal.MINT, "violet": Color("a06cff")}.get(String(Upgrades.get_def(id).get("ink", "red")), Pal.RED)
	fx.burst(at, col, 26, 26.0)
	fx.confetti(at, 34, 20.0)
	Audio.sfx("confetti", 0.45)
	fx.scraps(at, Vector3(-12, 6, 0), 18, [Pal.PAPER, col, Color("d9b98a")], 0.5)


func show_demo(id: String) -> void:
	if id == demo:
		return
	demo = id
	_t = 0.0
	for c in _coins:
		c.queue_free()
	_coins.clear()


func tick(dt: float) -> void:
	if not active:
		return
	dt = minf(dt, 0.05)
	visit = move_toward(visit, 1.0 if visiting else 0.0, dt / GLIDE)
	if parlour and visit > 0.0:
		parlour.tick(dt)
	_t += dt
	_flash = move_toward(_flash, 0.0, dt * 1.6)
	_gust = move_toward(_gust, 0.0, dt * 1.2)
	var want := 1.0
	var target := Vector2(sin(Stage.now * 0.9) * 0.8, sin(Stage.now * 1.4) * 0.7 + 0.3)
	var angle := 0.05 + 0.05 * sin(Stage.now * 1.1)
	var elev := 0.0
	var pinch := 0.0
	var flare := 0.0
	var g := 1.0
	var glow := 0.0
	var glow_c := Color(1, 0.8, 0.4)
	var flame := false
	var c := fmod(_t, 2.6)
	match demo:
		"arm":                                   # thrown again and again, harder
			want = 2.6
			var u := fmod(_t, 1.7)
			if u < 0.45:
				target = Vector2(-13.0 - 3.0 * u, -2.0)
				angle = 0.28
				pinch = 1.0
			else:
				target = Vector2(9.0 * exp(-(u - 0.45) * 2.2), 0.6)
				angle = 0.12
				pinch = maxf(0.0, 1.0 - (u - 0.45) * 2.0)
				if u < 0.75: _streaks(3, 1.0)
		"crease", "wings":                       # quiet, clean air
			want = 0.75
			target = Vector2(0.0, 1.2 * sin(_t * 0.8))
			angle = -0.03 + 0.03 * sin(_t * 0.8)
			glow = 0.10 + 0.10 * sin(_t * 3.0)
			glow_c = Color("9fd6ff")
		"steer":
			elev = sin(_t * 2.6)
			angle = 0.42 * sin(_t * 2.6 - 0.7)
			target = Vector2(0.0, -2.6 * cos(_t * 2.6 - 0.7))
			g = 1.0 + 1.4 * elev
		"foil", "ink", "clip", "press":
			_coin_demo(dt)
		"wax":
			var u := fmod(_t, 2.4)
			target = Vector2(-10.0 + 9.0 * u, -5.6)
			angle = 0.0
			want = 0.5
			if u < 1.9 and randf() < 0.7:
				fx.put(Fx.SPARK, plane.position + Vector3(-3, -1.2, 0.5), Vector3(-6, randf_range(1, 4), 0), 0.35, 0.4, Color("fff2c0"), 0.7, 8.0, 1.0)
		"band", "gear":
			if c > 0.5 and c < 0.9:
				target.x = 9.0
				if c < 0.62: _streaks(4, 1.4)
				glow = 0.4
				glow_c = Color("ff9c7a")
			if fmod(c - dt, 2.6) < 0.5 and c >= 0.5:
				fx.burst(plane.position + Vector3(-3, 0, 1), Pal.RED, 12, 18.0)
				Audio.sfx("kick", 0.35)
		"eraser":
			var u := fmod(_t, 1.1) / 1.1
			target = Vector2(0.0, -5.4 + 7.0 * 4.0 * u * (1.0 - u))
			angle = 0.55 * (1.0 - 2.0 * u)
			if fmod(_t - dt, 1.1) > fmod(_t, 1.1):
				fx.puff(plane.position + Vector3(2, -1.6, 0.5), 8, 6.0, Color("ff9ec0"), 1.0)
				Audio.sfx("bounce", 0.3)
		"scoop":
			want = 1.4
			var u := 0.5 + 0.5 * sin(_t * 1.7)
			target = Vector2(0.0, -3.0 + 6.5 * u)
			angle = 0.30 * cos(_t * 1.7)
			if randf() < 0.5:
				fx.put(Fx.CURL, plane.position + Vector3(randf_range(-6, 6), -7, 0.5), Vector3(-2, randf_range(9, 16), 0), randf_range(0.8, 1.6), 0.8, Color("7df0d8"), 0.35, -4.0, 0.5, 0.0, 2.0)
		"crane":
			var u := fmod(_t, 2.6)
			target = Vector2(0.0, (-5.2 if u < 0.7 else lerpf(-5.2, 3.0, Ui.ease_io((u - 0.7) / 1.2))))
			angle = -0.25 if u < 0.7 else 0.25
			if absf(u - 0.7) < dt:
				fx.scraps(plane.position, Vector3(2, 16, 0), 16, [Pal.PAPER, Color("cfe0ff"), Pal.MINT], 0.5)
				Audio.sfx("cranes", 0.4)
		"bone":                                  # cranes in its slipstream, and a crease that shines
			want = 0.9
			var u := fmod(_t, 2.8)
			target = Vector2(4.0, 0.9 * sin(_t * 1.1))
			angle = 0.07 * cos(_t * 1.1)
			glow = 0.6 * exp(-u * 2.0)
			glow_c = Color("b48aff")
			if u < dt:
				fx.burst(plane.position + Vector3(0, 0, 1), Color("a06cff"), 12, 14.0)
				Audio.sfx("fold", 0.35)
		"rocket":
			want = 2.2
			flame = c < 1.7
			target = Vector2(6.0 if flame else -3.0, 1.4 if flame else -1.0)
			angle = 0.16 if flame else -0.06
			if flame:
				for i in 2:
					fx.put(Fx.SPARK, plane.position + Vector3(-5.2, -0.3, 0.3), Vector3(randf_range(-34, -20), randf_range(-5, 5), 0), randf_range(0.3, 0.9), 0.4, Color("ffb030") if i else Color("ff5a2a"), 1.0, 4.0, 1.0)
		"gyro":
			var u := fmod(_t, 3.0)
			angle = 0.75 * smoothstep(0.0, 1.1, u) - 0.70 * smoothstep(1.2, 1.7, u)
			target = Vector2(-1.0, 2.6 * smoothstep(0.0, 1.2, u) - 1.0)
			flare = 0.4 * smoothstep(0.6, 1.1, u) * (1.0 - smoothstep(1.2, 1.5, u))
		"sail":
			target = Vector2(3.0 * sin(_t * 0.7), 2.6)
			angle = 0.10
			glow = 0.25
			glow_c = Color("ffe79a")
			if randf() < 0.4:
				fx.put(Fx.STAR, plane.position + Vector3(randf_range(-8, 10), 8, -1), Vector3(randf_range(-3, 3), -8, 0), randf_range(0.3, 0.8), 1.0, Color("ffe79a"), 0.9, 0.0, 0.2, 2.0)
		"comet":
			target = Vector2(4.0, 1.0)
			angle = 0.10
			glow = 0.5
			for i in 2:
				fx.put(Fx.STAR, plane.position + Vector3(-4, randf_range(-1, 1), -0.2), Vector3(randf_range(-26, -16), randf_range(-3, 3), 0), randf_range(0.4, 1.1), 0.9, Color("ffe08a"), 1.0, 2.0, 0.6, randf_range(-4, 4))
	_wind = lerpf(_wind, want, 1.0 - exp(-dt * 3.0))
	_spin += dt * (6.0 + 14.0 * _wind)
	_blades.rotation.z = _spin
	_p = _p.lerp(target, 1.0 - exp(-dt * (9.0 if demo == "arm" or demo == "band" else 5.0)))
	_a = lerp_angle(_a, angle, 1.0 - exp(-dt * 7.0))
	plane.position = HOME + Vector3(_p.x, _p.y, 0)
	plane.fly(_a, elev, pinch, flare, g, dt)
	plane.set_flame(flame)
	plane.set_glow(maxf(glow, _flash * 0.8), glow_c if _flash < 0.1 else Color(1, 0.95, 0.8))
	plane.scale = Vector3.ONE * BIG * (1.0 + 0.10 * _flash * sin(_flash * 12.0))
	look_at_ = Vector2(plane.position.x, plane.position.y)
	_cranes(dt, demo == "bone" and visit <= 0.0)
	_lamp.rotation.z = 0.05 * sin(Stage.now * 1.1)
	_wools(dt)
	# aim so that the tunnel lies in the free part of the screen
	var wide := aspect > 1.25
	var d := 104.0 if wide else maxf(96.0, 62.0 / (2.0 * Stage.HALF * maxf(aspect, 0.3)))
	var half := d * Stage.HALF * aspect
	_x = half * 0.50 if wide else 2.0
	var y := 1.0 if wide else -d * Stage.HALF * 0.46
	var at := Vector3(_x - 1.0, y + d * sin(0.05), d * cos(0.05))
	var tilt := 0.05
	key_m = 1.45
	sky_m = 0.42
	street_m = 0.30
	neon = 1.05
	awe = 0.25
	if parlour and visit > 0.0:
		var u := Ui.ease_io(visit)
		var eye := parlour.camera(aspect)
		at = at.lerp(Parlour.AT + (eye[0] as Vector3), u) + Vector3(0, 0, 16.0 * sin(PI * u))
		tilt = lerpf(tilt, eye[1], u)
		var m := parlour.mood()
		key_m = lerpf(key_m, m.x, u)
		sky_m = lerpf(sky_m, m.y, u)
		street_m = lerpf(street_m, m.z, u)
		neon = lerpf(neon, m.w, u)
		if visit > 0.5:
			look_at_ = parlour.eyes()
			awe = parlour.awe
	light(at, dt, tilt)
	if parlour and visit > 0.5:
		parlour.shine()
	elif parlour and visit <= 0.0 and not visiting and parlour.visible:
		parlour.visible = false


var _flock: Birds

## Three of them keep the letter company while the Bone Folder is looked at.
func _cranes(dt: float, on: bool) -> void:
	if on and _flock == null:
		_flock = Birds.new(0.45)
		add_child(_flock)
		for i in 3:
			_flock.add(Vector3(-52.0 - 7.0 * i, 5.0, 1.0), i * 5 + 1).size = 1.7
	if _flock == null:
		return
	var gone := not on
	for i in _flock.list.size():
		var b := _flock.list[i]
		var k := (i + 2) / 2
		var side := 1.0 if i % 2 == 0 else -1.0
		b.go(plane.position + Vector3(-9.0 * k - 3.0, side * 3.1 * k + 0.5 * sin(Stage.now * 2.0 + i * 2.0), 0.4) if on else Vector3(70.0, 14.0 + 4.0 * i, 1.0), (3.0 - 0.45 * i) if on else 1.3, dt)
		b.face(dt)
		gone = gone and b.p.x > 40.0
	_flock.show_all()
	if gone:
		_flock.queue_free()
		_flock = null


func _wools(dt: float) -> void:
	_air_t += dt * (0.8 + 1.4 * _wind)
	_air.set_shader_parameter("run", _air_t)
	_air.set_shader_parameter("force", _wind)
	_air.set_shader_parameter("plane", Vector4(plane.position.x, plane.position.y, _a, 4.6))
	if _wool_set:
		return
	_wool_set = true
	for i in _wool_n:
		var f := (i + 0.5) / _wool_n
		_wool.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(42.0, 0.24, 1.0)), Vector3(-3.0, lerpf(-6.4, 7.0, f), -1.5 + 2.6 * sin(i * 2.4))))
		_wool.set_instance_custom_data(i, Color(fmod(i * 0.618, 1.0), f, fmod(i * 0.377, 1.0), 0.0))

var _air_t := 0.0
var _wool_set := false


func _streaks(n: int, power: float) -> void:
	for i in n:
		fx.put(Fx.STREAK, plane.position + Vector3(randf_range(-8, 6), randf_range(-5, 5), 0.5), Vector3(-60 * power, 0, 0), 0.16, 0.25, Color("dff4ff"), 0.8, 0.0, 0.2, 0.0, 5.0)


func _coin_demo(dt: float) -> void:
	var id := "it_coin"
	if int(_show.get("foil", 0)) > 0 or demo == "foil": id = "it_coin_foil"
	if demo == "ink": id = "it_coin_ink"
	if _coins.is_empty():
		for i in 5:
			var n := MeshInstance3D.new()
			n.mesh = ItemKit.mesh(id)
			n.material_override = ItemKit.material()
			n.scale = Vector3.ONE * 2.0
			n.position = Vector3(18.0 + i * 8.0, 2.6 * sin(i * 1.3), 0.8)
			add_child(n)
			_coins.append(n)
	for i in _coins.size():
		var n := _coins[i]
		n.position.x -= dt * 17.0
		n.rotation.y += dt * 4.0
		var to := plane.position - n.position
		if demo == "clip" and to.length() < 15.0:
			n.position += to.normalized() * dt * 34.0 * (1.0 - to.length() / 17.0)
		if to.length() < 3.4 or n.position.x < plane.position.x - 1.0:
			if to.length() < 6.0:
				fx.coin(n.position, Color("ffcf4a"), demo == "ink")
				Audio.note("coin", i, 0.25)
			n.position = Vector3(26.0 + 8.0 * randf(), randf_range(-4.0, 5.0) if demo == "clip" else 2.0 * sin(_t * 2.0), 0.8)
