extends RefCounted
## Steps: ["stage", "one"|"two", beat?]   puts it up and begins            ["wait", s]
##        ["bot", most seconds, "a beat" | "end" | "", seconds between pictures?]     somebody plays, until that beat begins or the stage is over
##        ["shot", name?]   ["at", x, y, z, yaw, pitch]  stand there (plan: metres, z = the floor, 0 looks north)      ["look", yaw, pitch]
##        ["key", what, 1|0]   ["hit", what]   ["move", x, y]     ["guns"]  both of them      ["spawn", kind, x, y, z, {more}]
##        ["free"]  no story, nobody about: for pictures       ["set", "path", value]    ["say", "path"]     ["hud", 0|1]    ["film", seconds, gap]  pictures in a row
##        ["kill"]  everybody        ["hurt", much]        ["cut", name]  whoever is about, without the world around it

const DT := 1.0 / 30.0
var tree: SceneTree
var night: Night
var hud: NightHud
var out := ""
var shots := 0
var t := 0.0
var over := ""
var skill := 1.0
var trace := false
var costs: Array[float] = []                              ## milliseconds of script in every frame
var log_ := []
var _stuck := 0.0
var _last := Vector3.ZERO
var _side := 1.0
var _way := PackedVector3Array()
var _way_t := 0.0
var _seen := 0.0
var _hop := 0.0
var _flee := Vector3.INF


func go(tree_: SceneTree) -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	if a.size() > 2:
		seed(int(a[2]))
	setup(tree_)
	for q: Array in JSON.parse_string(a[1]):
		await _step(q)
	print("NIGHT ", JSON.stringify(night.count))
	if costs.size() > 100:
		costs.sort()
		print("COST of a frame in scripts: half of them below %.1f ms, 95 of 100 below %.1f, the worst %.1f" % [costs[costs.size() / 2], costs[costs.size() * 95 / 100], costs[-1]])
	for l: String in log_:
		print(l)
	tree.quit()


func setup(tree_: SceneTree) -> void:
	tree = tree_
	Game.can_save = false
	RenderingServer.render_loop_enabled = false
	Ui.fingers = false
	night = Night.new()
	tree.root.add_child(night)
	var layer := CanvasLayer.new()
	tree.root.add_child(layer)
	hud = NightHud.new()
	hud.night = night
	hud.fingers.night = night
	night.hud = hud
	layer.add_child(hud)
	night.over.connect(func(how: String) -> void:
		over = how
		if how == "done": hud.results.open(night.sum_up(), night.grade()))
	Audio.play_song("night")


func frame() -> void:
	await tree.process_frame
	t += DT
	costs.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)


func shot(name_ := "") -> void:
	if DisplayServer.get_name() == "headless":
		return
	RenderingServer.render_loop_enabled = true              # nobody looks at the pictures in between, so they are not drawn
	await tree.process_frame
	t += DT
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var info := RenderingServer.get_rendering_info
	print("shot %d: %d draw calls, %d triangles" % [shots, info.call(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), info.call(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	tree.root.get_texture().get_image().save_png("%s_%s.png" % [out, name_ if name_ != "" else str(shots)])
	shots += 1


func _step(q: Array) -> void:
	match String(q[0]):
		"stage":
			over = ""
			var secs := Time.get_ticks_msec()
			await night.open(q[1])
			print("OPEN %s %d ms, %d places to stand" % [q[1], Time.get_ticks_msec() - secs, night.ways.size()])
			night.begin(night.story.beats.find(q[2]) if q.size() > 2 else 0)
			if q.size() > 2:
				night.story.stand(night.story.homes.get(q[2], ""))
				night.hud._black = 0.0
			await frame()
		"wait":
			var to: float = t + float(q[1])
			while t < to: await frame()
		"shot": await shot(q[1] if q.size() > 1 else "")
		"cut": await _cut(q[1])
		"film":
			var to: float = t + float(q[1])
			var next := t
			while t < to:
				await frame()
				if t >= next:
					next += float(q[2])
					await shot()
		"at":
			night.postman.stand_at(Transform3D(Basis(Vector3.UP, deg_to_rad(q[4])), Vector3(q[1], q[3], -float(q[2]))))
			night.postman.pitch = deg_to_rad(q[5]) if q.size() > 5 else 0.0
			night.postman.frozen = false
			night.postman.riding = false
			await frame()
		"look":
			night.postman.yaw = deg_to_rad(q[1])
			night.postman.pitch = deg_to_rad(q[2])
		"key":
			if int(q[2]) == 1: night.keys.down(q[1])
			else: night.keys.up(q[1])
		"hit":
			night.keys.down(q[1])
			await frame()
			await frame()
			night.keys.up(q[1])
		"move": night.keys.finger_move = Vector2(q[1], q[2])
		"guns":
			for id: String in ["stapler", "popper"]:
				night.arms.owned[id] = true
			if night.arms.gun == "": night.arms.gun = "stapler"
		"gun": night.arms.gun = q[1]
		"spawn": night.foes.spawn(q[1], Vector3(q[2], q[4], -float(q[3])), q[5] if q.size() > 5 else {})
		"free":
			night.story.run += 1
			night.foes.clear()
			night.shots.clear()
			night.hud.black = 0.0
			night.hud._black = 0.0
			night.hud.white = 0.0
			night.hud._white = 0.0
			night.postman.frozen = false
			night.postman.riding = false
			if night.story is StageTwo: (night.story as StageTwo)._ride = -1.0
		"set":
			var o: Variant = night
			var p := String(q[1]).split(".")
			for i in p.size() - 1: o = o[int(p[i])] if p[i].is_valid_int() else o.get(p[i])
			o.set(p[-1], q[2])
		"say":
			var o: Variant = night
			for k in String(q[1]).split("."): o = o[int(k)] if k.is_valid_int() else o.get(k)
			print(q[1], " = ", o)
		"hud": hud.visible = int(q[1]) == 1
		"kill":
			for f in night.foes.list.duplicate():
				if not f.dead: f.hurt(9999.0, "press", f.middle, Vector3.FORWARD, {"done": true})
		"hurt": night.postman.hit(float(q[1]), night.postman.global_position + Vector3(3, 1, -4))
		"skill": skill = q[1]
		"trace": trace = true
		"bot":
			var until_: String = q[2] if q.size() > 2 else ""
			var gap: float = q[3] if q.size() > 3 else 0.0
			var to: float = t + float(q[1])
			var next := t + gap
			var beat := ""
			var since := t
			var hp := 0.0
			var deaths := 0
			while t < to:
				_bot()
				await frame()
				if trace and fmod(t, 1.0) < DT:
					var w := night.postman.global_position
					print("%5.1f %s  at %.1f %.1f %.1f  yaw %.0f  move %s  way %s  goal %s  foes %s" % [t, night.story.beats[night.story.beat], w.x, -w.z, w.y, rad_to_deg(night.postman.yaw), night.keys.move.snappedf(0.1), _way.slice(0, 2), night.story.goal, night.foes.list.map(func(f: NightFoe) -> String: return "%s:%s" % [f.kind, f.state])])
				var b: String = night.story.beats[night.story.beat]
				if b != beat:
					if beat != "":
						log_.append("%-8s %5.1f s   deaths %d   health at the end %d" % [beat, t - since, int(night.count.deaths) - deaths, night.postman.health])
						print(log_[-1])
					beat = b
					since = t
					deaths = night.count.deaths
					if b == until_: break
				if night.postman.health < hp - 0.5: pass
				hp = night.postman.health
				if gap > 0.0 and t > next:
					next = t + gap
					await shot()
				if over != "" and until_ == "end" or t - since > 90.0: break
			if beat != "" and until_ != beat:
				log_.append("%-8s %5.1f s   deaths %d   over: %s" % [beat, t - since, int(night.count.deaths) - deaths, over])
			_rest()
			if until_ != "" and over == "" and beat != until_:
				var p := night.postman.global_position
				print("BOT stuck in %s at %.1f %.1f %.1f, goal %s, alive %d: %s" % [beat, p.x, -p.z, p.y, night.story.goal, night.foes.alive(), night.foes.list.map(func(f: NightFoe) -> String: return "%s %s hp %d at %s" % [f.kind, f.state, f.hp, f.global_position])])


## Whoever is about, cut out: once before black, once before white, and what differs was not there.
func _cut(name_: String) -> void:
	var hide: Array[Node3D] = [night.place, night.air, night.fx, night.marks]
	hide.append_array(night.scenery)
	for n in hide: n.visible = false
	hud.visible = false
	night.arms.shown = 0.0
	var env := night.air.env
	env.glow_enabled = false
	var got: Array[Image] = []
	for c in [Color.BLACK, Color.WHITE]:
		env.background_color = c
		RenderingServer.render_loop_enabled = true
		night.stopped = true
		for i in 3: await tree.process_frame
		await RenderingServer.frame_post_draw
		got.append(tree.root.get_texture().get_image())
	night.stopped = false
	RenderingServer.render_loop_enabled = false
	var im := Image.create(got[0].get_width(), got[0].get_height(), false, Image.FORMAT_RGBA8)
	for y in im.get_height():
		for x in im.get_width():
			var b := got[0].get_pixel(x, y)
			var a := clampf(1.0 - (got[1].get_pixel(x, y).g - b.g), 0.0, 1.0)
			im.set_pixel(x, y, Color(b.r / maxf(a, 0.01), b.g / maxf(a, 0.01), b.b / maxf(a, 0.01), a) if a > 0.004 else Color(0, 0, 0, 0))
	im.save_png("%s_%s.png" % [out, name_])
	env.background_color = Color.BLACK
	env.glow_enabled = true
	hud.visible = true
	for n in hide: n.visible = true


func _rest() -> void:
	night.keys.finger_move = Vector2.ZERO
	night.keys.held.clear()


func _press(what: String, on: bool) -> void:
	if on and not night.keys.is_held(what): night.keys.down(what)
	elif not on: night.keys.up(what)


## Looks, walks and shoots like somebody who has done this before, but not too often: turns with a limit, needs a moment to notice.
func _bot() -> void:
	var p := night.postman
	if not p.alive or p.riding or p.frozen and not night.story.may_look:
		_rest()
		return
	var you := p.face()
	var foe: NightFoe = null
	var least := INF
	for f in night.foes.list:
		if f.dead or f is Jack and (f as Jack).hidden:
			continue
		var at := f.soft()
		var d := at.distance_to(you)
		if not night.ways.open_line(you, at, NightPlace.WORLD): d += 45.0
		if f is Jack and not (f as Jack).is_out(): d += 9.0
		if d < least:
			least = d
			foe = f
	var sees := foe != null and least < 45.0
	var goal := night.story.goal
	var look_at_ := Vector3.INF
	var walk := Vector3.ZERO
	var shoot := false
	# balls and tags out of the air first
	var near: NightShots.Shot = null
	for s in night.shots.shots:
		if s.at.distance_to(you) < 9.0 and (s.at - you).dot(s.v) < 0.0: near = s
	if sees:
		_seen += DT
		var at := foe.soft() if near == null else near.at
		look_at_ = at + (foe.velocity * 0.04 if near == null else near.v * 0.05)
		var far := at.distance_to(you)
		if night.arms.owned.has("popper"):                     # the popper close by, the stapler otherwise
			var want := "popper" if foe.middle.distance_to(you) < 9.0 and foe.kind != "inspector" or night.arms.gun == "popper" and foe.middle.distance_to(you) < 12.0 and foe.kind != "inspector" else "stapler"
			if want != night.arms.gun and not night.arms.busy() and night.arms.line == "": night.arms.swap_to(want)
		var off := (1.0 - skill) * 0.055
		look_at_ += (p.cam.global_basis.x * sin(t * 2.9 + 1.0) + p.cam.global_basis.y * sin(t * 3.7) * 0.7 + p.cam.global_basis.x * sin(t * 7.3) * 0.5) * off * far
		var ang := (look_at_ - you).normalized().angle_to(p.look_dir())
		shoot = ang < maxf(0.022, (0.75 if foe.kind == "crumple" else 0.40) / maxf(far, 1.0)) and _seen > 0.22 + 0.3 * (1.0 - skill)
		var fwd := (foe.global_position - p.global_position) * Vector3(1, 0, 1)
		var keep := 7.5 if foe.kind == "crumple" else (13.0 if foe.kind == "inspector" else 9.0)
		var side := fwd.normalized().rotated(Vector3.UP, PI * 0.5) * _side
		walk = side * 0.9 + fwd.normalized() * clampf((fwd.length() - keep) * 0.4, -1.0, 0.7)
		if fmod(t, 2.3) < DT: _side = -_side
		if foe is Inspector and fwd.length() < 6.5:                   # out from under it: from below one cannot see its eye
			walk = _to(night.ways.spot_near(foe.global_position, 11.0, 15.0, (foe as Inspector).eye_at())) if fmod(t, 1.2) < DT or _flee == Vector3.INF else _flee
			_flee = walk
		elif foe is Inspector and foe.state in ["scan", "aim"]:       # behind something, quickly
			var best := Vector3.INF
			for k in 10:
				var c := night.ways.spot_near(p.global_position, 2.0, 9.0)
				if not night.ways.open_line((foe as Inspector).eye_at(), c + Vector3(0, 2.0, 0), NightPlace.WORLD) and c.distance_to(p.global_position) < best.distance_to(p.global_position): best = c
			if best != Vector3.INF: walk = _to(best)
		if least > 44.0 or foe.kind != "crumple" and fwd.length() > 26.0:
			walk = _to(foe.global_position)
		if foe.middle.distance_to(you) < 3.0 and night.arms.blow < 0.0 and fmod(t, 0.7) < DT: night.keys.down("stamp")
	else:
		_seen = 0.0
		if foe != null:
			walk = _to(foe.global_position)
		elif goal != Vector3.INF:
			var flat := (goal - p.global_position) * Vector3(1, 0, 1)
			walk = _to(goal) if flat.length() > 1.6 else Vector3.ZERO
			if flat.length() < 3.4: look_at_ = goal
			if night.arms.near_plate and fmod(t, 0.8) < DT: night.keys.down("stamp")
		if walk != Vector3.ZERO and look_at_ == Vector3.INF:
			look_at_ = you + walk * 6.0
	if sees and walk != Vector3.ZERO and p.is_on_floor():          # nobody dances off a roof
		for k in 6:
			if night.ways.ground_below(p.global_position + walk.normalized() * 2.0, 0.6, 2.2): break
			walk = walk.rotated(Vector3.UP, 1.05 * _side)
			if k == 0: _side = -_side
	if look_at_ != Vector3.INF:
		var d := (look_at_ - you).normalized()
		var yaw := atan2(-d.x, -d.z)
		var pitch := asin(clampf(d.y, -1.0, 1.0))
		var by := Vector2(wrapf(yaw - p.yaw, -PI, PI), pitch - p.pitch - p.kick.y * 0.7)
		var most := (7.0 + 3.0 * skill) * DT
		night.keys.turn += Vector2(clampf(by.x * 0.45, -most, most), clampf(by.y * 0.45, -most, most)) / lerpf(1.0, 0.62, p.aim)
	_press("fire", shoot and (night.arms.gun == "stapler" or fmod(t, 0.34) < DT * 1.5))
	_press("aim", sees and night.arms.gun == "stapler" and least > 15.0)
	_press("sprint", not sees and walk != Vector3.ZERO)
	if not sees and night.arms.gun != "" and int(night.arms.left[night.arms.gun]) < int(NightArms.GUNS[night.arms.gun].room) * 0.5: night.keys.down("reload")
	var l := Basis(Vector3.UP, -p.yaw) * walk
	night.keys.finger_move = Vector2(l.x, -l.z).limit_length(1.0)
	# stuck? hop, then try another side
	if p.global_position.distance_to(_last) < 1.2 * DT and walk.length() > 0.3: _stuck += DT
	else: _stuck = maxf(_stuck - DT * 2.0, 0.0)
	_last = p.global_position
	if _stuck > 0.35:
		night.keys.down("jump")
		_way_t = 0.0
		if _stuck > 0.9:
			_side = -_side
			night.keys.finger_move = Vector2(_side, 0.3)
			if _stuck > 1.5: _stuck = 0.0
	else:
		_press("jump", false)


func _to(where: Vector3) -> Vector3:
	var here := night.postman.global_position
	_way_t -= DT
	if _way_t <= 0.0 or _way.is_empty():
		_way_t = 0.5
		_way = night.ways.way(here, where)
	_way = night.ways.follow(here, _way)
	if _way.is_empty(): return Vector3.ZERO
	var d := (_way[0] - here) * Vector3(1, 0, 1)
	if _way.size() == 1 and d.length() < 1.2 and not night.ways.linked(here, where):       # on a belt or a crate: one simply steps off
		d = (where - here) * Vector3(1, 0, 1)
	return d.normalized() if d.length() > 0.15 else Vector3.ZERO
