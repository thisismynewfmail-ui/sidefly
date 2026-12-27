class_name NightHud
extends Control
## What one sees besides the street: a cross of staples in the middle, five postage stamps for how you are, a paper tag for what is left
## in the weapon, a strip of tape with what to do, and the Moon, who has a word to say now and then.

const PAPER := Color("fbfaf5")
const WHITE := Color(1.0, 0.98, 0.92)
const GOLD := Color("ffd76a")
const RED := Color("ff5a48")
const DARK := Color(0.05, 0.03, 0.12)

var night: Night
var shown := 0.0                                  ## the whole thing glides in
var want := 1.0
var task := ""                                    ## the strip of tape
var _task := ""
var _task_t := 0.0
var _task_done := -1.0
var _says := ""                                   ## the Moon
var _says_t := 0.0
var _says_long := 0.0
var _queue: Array[Array] = []
var _marks: Array[Array] = []                     ## hits: [seconds, kind]
var _arrows: Array[Array] = []                    ## who hurt me: [seconds, where]
var _stamps := 5.0
static var _paper: ArrayMesh
var _torn: Array[Array] = []                      ## stamps that fall off: [seconds, which, drift]
var _slap := -1.0
var _slap_letter := 0
var _slap_turn := 0.0
var _tags: Array[Array] = []                      ## price tags stuck to your view
var _dead := -1.0
var _title := ""
var _title_sub := ""
var _title_t := -1.0
var _keys: Array = []                             ## [[key, what it does], ...]
var _keys_t := 0.0
var _keys_long := 0.0
var _plate := 0.0
var _plate_at := Vector2.ZERO
var boss: NightFoe = null
var _boss := 0.0
var _boss_hp := 1.0
var _on := 0.0                                    ## the cross lies on somebody
var _look_t := 0.0
var _goal := 0.0                                  ## how clearly the Moon points at where to go
var _calm := 0.0                                  ## seconds without anybody about
var _bump := 0.0
var _last_left := -1
var _white := 0.0
var _black := 0.0
var black := 0.0
var _wait_click := 0.0
var white := 0.0
var fingers: NightFingers
var results: NightResults


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	fingers = NightFingers.new()
	add_child(fingers)
	results = NightResults.new()
	add_child(results)


# --- what the others may ask for ----------------------------------------------------------------------------------------------------------

func hit(kind: String) -> void:
	if kind == "" or kind == "block" and not _marks.is_empty() and _marks[-1][1] == "block" and _marks[-1][0] < 0.05:
		return
	_marks.append([0.0, kind])
	if _marks.size() > 8:
		_marks.pop_front()


func hurt(from: Vector3, _much: float) -> void:
	_arrows.append([0.0, from])
	if _arrows.size() > 5:
		_arrows.pop_front()


func slapped(letter: int) -> void:
	_slap = 0.0
	_slap_letter = letter
	_slap_turn = randf_range(-0.25, 0.25)


func priced() -> void:
	var s := size
	_tags.append([0.0, Vector2(randf_range(0.12, 0.30) if randf() < 0.5 else randf_range(0.70, 0.88), randf_range(0.18, 0.72)) * s, randf_range(-0.5, 0.5), ["3 folds", "HALF OFF", "SOLD", "AS NEW", "1 left"][randi() % 5]])


func say(text: String, secs := 0.0) -> void:
	_queue.append([text, secs if secs > 0.0 else 1.6 + text.length() * 0.045])


func hush() -> void:
	_queue.clear()
	_says_long = minf(_says_long, _says_t + 0.2)


## Another stage: nothing of the last one is left hanging about.
func fresh() -> void:
	for l: Array in [_queue, _marks, _arrows, _torn, _tags, _keys]:
		l.clear()
	_says = ""
	task = ""
	_task = ""
	_task_done = -1.0
	_title_t = -1.0
	_slap = -1.0
	_dead = -1.0
	_plate = 0.0
	_goal = 0.0
	_stamps = 5.0
	boss = null
	_boss = 0.0


func do_this(text: String) -> void:
	if text == task:
		return
	task = text


func teach(keys: Array, secs := 6.0) -> void:
	_keys = keys
	_keys_t = 0.0
	_keys_long = secs


func title(text: String, sub := "") -> void:
	_title = text
	_title_sub = sub
	_title_t = 0.0


func died() -> void:
	_dead = 0.0


func lives() -> void:
	_dead = -1.0
	_arrows.clear()
	_tags.clear()
	_slap = -1.0
	_stamps = 5.0
	_torn.clear()


func plate(at: Vector3, on: bool) -> void:
	var c := night.postman.cam
	if on and not c.is_position_behind(at):
		_plate_at = c.unproject_position(at) * (size / Vector2(get_viewport().get_visible_rect().size))
		_plate = minf(_plate + get_process_delta_time() * 7.0, 1.0)
	else:
		_plate = maxf(_plate - get_process_delta_time() * 7.0, 0.0)


# --- every frame -----------------------------------------------------------------------------------------------------------------------------

func _process(dt: float) -> void:
	if night == null or night.story == null:
		return
	shown = move_toward(shown, want, dt * 2.2)
	_black = move_toward(_black, black, dt * (2.6 if black > _black else 1.6))
	_white = move_toward(_white, white, dt * (2.0 if white > _white else 0.9))
	for l: Array in [_marks, _arrows, _torn, _tags]:
		for q: Array in l:
			q[0] = float(q[0]) + dt
	while not _marks.is_empty() and float(_marks[0][0]) > 0.45: _marks.pop_front()
	while not _arrows.is_empty() and float(_arrows[0][0]) > 1.1: _arrows.pop_front()
	while not _torn.is_empty() and float(_torn[0][0]) > 1.0: _torn.pop_front()
	while not _tags.is_empty() and float(_tags[0][0]) > 2.8: _tags.pop_front()
	if _slap >= 0.0:
		_slap += dt
		if _slap > 0.75: _slap = -1.0
	if _dead >= 0.0: _dead += dt
	if _title_t >= 0.0:
		_title_t += dt
		if _title_t > 4.6: _title_t = -1.0
	_keys_t += dt
	# stamps are torn off one by one, and glued on again
	var h := night.postman.health / 20.0
	var was := ceili(_stamps - 0.001)
	_stamps = move_toward(_stamps, h, dt * (30.0 if h < _stamps else 4.0))
	for i in range(ceili(_stamps - 0.001), was):
		_torn.append([0.0, i, randf_range(-60, 60)])
	# the Moon
	if _says != "":
		_says_t += dt
		if _says_t > _says_long:
			_says = ""
	elif not _queue.is_empty():
		var q: Array = _queue.pop_front()
		_says = q[0]
		_says_long = q[1]
		_says_t = 0.0
		Audio.sfx("sheet", 0.25, 1.5)
	# what to do
	if task != _task:
		if _task != "" and _task_done < 0.0:
			_task_done = 0.0
			Audio.sfx("tick", 0.5, 1.4)
		if _task_done >= 0.0:
			_task_done += dt
		if _task == "" or _task_done > 0.55:
			_task = task
			_task_t = 0.0
			_task_done = -1.0
			if _task != "": Audio.sfx("peel", 0.4, 1.3)
	_task_t += dt
	_boss = move_toward(_boss, 1.0 if boss != null and is_instance_valid(boss) and not boss.dead else 0.0, dt * 2.5)
	if boss != null and is_instance_valid(boss):
		_boss_hp = lerpf(_boss_hp, clampf(boss.hp / boss.most, 0.0, 1.0), 1.0 - exp(-dt * 9.0))
	_look_t -= dt
	if _look_t < 0.0 and night.arms.gun != "":
		_look_t = 0.06
		_on = 1.0 if night.aims_at_somebody() else 0.0
	_bump = move_toward(_bump, 0.0, dt * 6.0)
	_calm = 0.0 if night.foes.weight() > 0.0 else _calm + dt
	var far := night.story.goal.distance_to(night.postman.face()) if night.story and night.story.goal != Vector3.INF else 0.0
	_goal = move_toward(_goal, clampf((far - 5.0) / 4.0, 0.0, 1.0) if _calm > 0.8 and night.postman.alive and not night.postman.frozen else 0.0, dt * 1.8)
	if night.arms.gun != "":
		var n := int(night.arms.left[night.arms.gun])
		if n != _last_left:
			_bump = 1.0
			_last_left = n
	queue_redraw()


func _draw() -> void:
	if night == null or night.story == null:
		return
	var s := size
	var mid := s * 0.5
	var a := Ui.ease_io(shown)
	_draw_low(s)
	if _slap >= 0.0:
		_draw_slap(s)
	_draw_tags()
	if a > 0.0 and _dead < 0.0:
		_draw_goal(s, a)
		_draw_arrows(mid, a)
		_draw_cross(mid, a)
		_draw_health(s, a)
		_draw_ammo(s, a)
		_draw_task(a)
		_draw_boss(s, a)
		_draw_keys(s, a)
		if _plate > 0.0:
			_draw_plate(a)
	_draw_says(s)
	if night.waits_for_click():
		_wait_click += get_process_delta_time()
		if _wait_click > 0.4:
			Ui.strip(self, "click to look around", Vector2(s.x * 0.5, s.y * 0.60 + 4.0 * sin(Time.get_ticks_msec() * 0.004)), clampf((_wait_click - 0.4) * 3.0, 0.0, 1.0), 40)
	else:
		_wait_click = 0.0
	if _title_t >= 0.0:
		_draw_title(s)
	if _black > 0.0:
		draw_rect(Rect2(Vector2.ZERO, s), Color(0.02, 0.01, 0.05, _black))
	if _white > 0.0:
		draw_rect(Rect2(Vector2.ZERO, s), Color(1.0, 0.97, 0.88, _white))
	if _dead >= 0.0:
		_draw_dead(s)


# --- the middle ----------------------------------------------------------------------------------------------------------------------------------

func _draw_cross(mid: Vector2, a: float) -> void:
	var arms := night.arms
	var hit_ := 0.0
	if arms.gun == "":
		draw_circle(mid, 5.0, Color(DARK, 0.5 * a))
		draw_circle(mid, 3.0, Color(WHITE, 0.9 * a))
		return
	var px := size.y * 0.5 / tan(deg_to_rad(night.postman.cam.fov) * 0.5)
	var gap := tan(deg_to_rad(arms.spread_now())) * px + 7.0
	var col := WHITE.lerp(RED, _on)
	var f := a * (1.0 - 0.94 * smoothstep(0.35, 0.9, arms.aim)) * (1.0 - 0.75 * arms._run) * (0.35 if arms.busy() else 1.0)
	if arms.gun == "stapler":
		for i in 4:                                       # four staples, legs to the middle
			var d := Vector2.from_angle(i * PI * 0.5)
			var n := d.orthogonal()
			var p := mid + d * gap
			for k in 2:
				var c := Color(DARK, 0.55 * f) if k == 0 else Color(col, f)
				var w := 6.5 if k == 0 else 3.0
				draw_line(p, p + d * 13.0, c, w)
				draw_line(p + d * 13.0 - n * 4.5, p + d * 13.0 + n * 4.5, c, w)
	else:
		for k in 2:
			for i in 6:
				var from := TAU * i / 6.0 + 0.14
				draw_arc(mid, gap, from, from + TAU / 6.0 - 0.28, 10, Color(DARK, 0.5 * f) if k == 0 else Color(col, f), 6.5 if k == 0 else 3.0, true)
	draw_circle(mid, 3.6, Color(DARK, 0.6 * a))
	draw_circle(mid, 2.1, Color(col, a))
	for q in _marks:
		var t: float = q[0]
		var kind: String = q[1]
		var u := clampf(t / (0.16 if kind != "down" else 0.40), 0.0, 1.0)
		var c := {"hit": WHITE, "crit": GOLD, "block": Color(0.75, 0.80, 0.95), "down": RED}[kind] as Color
		var al := a * (1.0 - u * u)
		var r0 := lerpf(9.0, 15.0, Ui.ease_out(u)) * (1.35 if kind == "down" else 1.0)
		var r1 := r0 + (12.0 if kind != "block" else 6.0) * (1.0 if kind != "crit" else 1.35)
		for i in 4:
			var d := Vector2.from_angle(PI * 0.25 + i * PI * 0.5)
			draw_line(mid + d * r0, mid + d * r1, Color(DARK, al * 0.7), 8.0)
			draw_line(mid + d * r0, mid + d * r1, Color(c, al), 4.0)
		if kind == "down":                                # a postmark
			var r := lerpf(26.0, 54.0, Ui.ease_out(u))
			for i in 16:
				draw_arc(mid, r, TAU * i / 16.0, TAU * i / 16.0 + 0.24, 5, Color(c, al * 0.9), 4.0, true)
	hit_ += 0.0


func _draw_arrows(mid: Vector2, a: float) -> void:
	for q in _arrows:
		var t: float = q[0]
		var to: Vector3 = (q[1] as Vector3) - night.postman.global_position
		var ang := wrapf(atan2(-to.x, -to.z) - night.postman.yaw, -PI, PI)
		var d := Vector2(-sin(ang), -cos(ang))
		var n := d.orthogonal()
		var al := a * (1.0 - smoothstep(0.5, 1.1, t))
		var r := 176.0 - 22.0 * (1.0 - Ui.ease_out(clampf(t * 6.0, 0.0, 1.0)))
		var c := mid + d * r
		# a torn bit of red paper that points at them
		draw_colored_polygon(PackedVector2Array([c + d * 34.0, c + n * 52.0 - d * 7.0, c + n * 30.0 - d * 1.0, c + n * 10.0 - d * 9.0, c - n * 12.0 - d * 2.0, c - n * 32.0 - d * 9.0, c - n * 52.0 - d * 6.0]), Color(RED, al * 0.92))


## A little moon hangs over the place to go to; behind your back it waits at the edge of the picture.
func _draw_goal(s: Vector2, a: float) -> void:
	if _goal <= 0.0 or night.story == null or night.story.goal == Vector3.INF:
		return
	var c := night.postman.cam
	var at := night.story.goal + Vector3(0, 1.5, 0)
	var p := s * 0.5
	var inside_ := false
	if not c.is_position_behind(at):
		p = c.unproject_position(at) * (s / Vector2(get_viewport().get_visible_rect().size))
		inside_ = Rect2(Vector2.ZERO, s).grow(-90.0).has_point(p)
	if not inside_:
		var to := night.story.goal - night.postman.global_position
		var ang := wrapf(atan2(-to.x, -to.z) - night.postman.yaw, -PI, PI)
		var d := Vector2(-sin(ang), -cos(ang) * 0.55).normalized()
		var r := s * 0.5 - Vector2(110.0, 150.0)
		p = s * 0.5 + d * minf(r.x / maxf(absf(d.x), 0.001), r.y / maxf(absf(d.y), 0.001))
		var n := d.orthogonal()
		draw_colored_polygon(PackedVector2Array([p + d * 56.0, p + d * 34.0 + n * 15.0, p + d * 34.0 - n * 15.0]), Color(1.0, 0.91, 0.70, 0.9 * _goal * a))
	var u := _goal * a
	Ui.glow(self, p, 58.0 + 5.0 * sin(Stage.now * 3.0), Color("ffe9b8"), 0.40 * u)
	Ui.pic(self, "moon", p + Vector2(0, 3.0 * sin(Stage.now * 2.2)), 40.0, Color(1, 1, 1, 0.92 * u))
	if inside_:
		Ui.aside(self, Ui.HAND, "%d m" % roundi(at.distance_to(c.global_position)), p + Vector2(0, 40.0), 28, WHITE, 0.5, 0.85 * u)


# --- the corners ------------------------------------------------------------------------------------------------------------------------------------

## The paper of a stamp, perforated all round, cut out once: one square wide, 1.24 high.
static func _cut() -> ArrayMesh:
	var hull := PackedVector2Array()
	var corners := [Vector2(-0.5, -0.62), Vector2(0.5, -0.62), Vector2(0.5, 0.62), Vector2(-0.5, 0.62)]
	for i in 4:
		var a: Vector2 = corners[i]
		var b: Vector2 = corners[(i + 1) % 4]
		var n := 6 if i % 2 == 0 else 8
		var d := (b - a).normalized()
		var out := Vector2(d.y, -d.x)
		for k in n:                                        # a tooth, a gap
			var m := a.lerp(b, float(k) / n)
			hull.append(m + d * 0.056 if k > 0 else m + d * 0.056 + out * 0.0)
			var next := a.lerp(b, float(k + 1) / n)
			for j in 5:
				hull.append(next - d * 0.056 + (d * (1.0 - cos(PI * j / 8.0)) + out * sin(PI * j / 8.0)) * 0.056)
			if k < n - 1:
				for j in range(3, -1, -1):
					hull.append(next + d * 0.056 + (-d * (1.0 - cos(PI * j / 8.0)) + out * sin(PI * j / 8.0)) * 0.056)
	var ix := Geometry2D.triangulate_polygon(hull)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = hull
	arrays[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	if not ix.is_empty():
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	return m


func _stamp(at: Vector2, w: float, turn: float, al: float, share: float) -> void:
	if _paper == null:
		_paper = _cut()
	var h := w * 1.24
	draw_set_transform(at, turn, Vector2.ONE)
	var r := Rect2(-w * 0.5, -h * 0.5, w, h)
	draw_rect(Rect2(r.position + Vector2(4, 7), r.size), Color(0, 0, 0, 0.30 * al))
	draw_mesh(_paper, null, Transform2D(0.0, Vector2(w, w), 0.0, Vector2.ZERO), Color(PAPER, al))
	var q := r.grow(-6.0)
	draw_rect(q, Color(Color("20305f"), al))
	if share < 1.0:                                        # what is missing is only a shadow
		draw_rect(Rect2(q.position, Vector2(q.size.x, q.size.y * (1.0 - share))), Color(0.55, 0.50, 0.60, al))
	Ui.pic(self, "moon", Vector2(0, -h * 0.05), w * 0.62, Color(1, 1, 1, al * (0.45 + 0.55 * share)))
	draw_set_transform(Vector2.ZERO)


func _draw_health(s: Vector2, a: float) -> void:
	var y := s.y - 88.0 + 130.0 * (1.0 - a)
	var beat := 0.0
	if night.postman.health < 40.0:
		beat = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
	for i in 5:
		var share := clampf(_stamps - i, 0.0, 1.0)
		var at := Vector2(76.0 + i * 62.0, y + 3.0 * sin(i * 2.1))
		if share > 0.01:
			_stamp(at, 52.0 + 3.0 * beat, 0.05 * sin(i * 3.7), a, share)
		else:
			draw_rect(Rect2(at - Vector2(23, 29), Vector2(46, 58)), Color(0.05, 0.03, 0.12, 0.34 * a))
			for k in 5:
				draw_line(at + Vector2(-22 + k * 10, -29), at + Vector2(-17 + k * 10, -29), Color(1, 1, 1, 0.30 * a), 2.0)
				draw_line(at + Vector2(-22 + k * 10, 29), at + Vector2(-17 + k * 10, 29), Color(1, 1, 1, 0.30 * a), 2.0)
	for q in _torn:
		var t: float = q[0]
		_stamp(Vector2(76.0 + int(q[1]) * 62.0 + float(q[2]) * t, y - 150.0 * t + 420.0 * t * t), 52.0, float(q[2]) * 0.03 * t, a * (1.0 - t), 1.0)


func _draw_ammo(s: Vector2, a: float) -> void:
	var arms := night.arms
	if arms.gun == "":
		return
	var n := int(arms.left[arms.gun])
	var most := int(NightArms.GUNS[arms.gun].room)
	var right := s.x - 52.0
	var y := s.y - 86.0 + 130.0 * (1.0 - a)
	if Ui.fingers:                                            # down there are the thumbs
		right = s.x - 140.0
		y = 66.0 - 130.0 * (1.0 - a)
	var low := n <= most * 0.2
	var r := Rect2(right - 316.0, y - 50.0, 316.0, 100.0)
	Ui.shadow(self, r, Vector2(6, 12), 0.40 * a, 0.6)
	Ui.nine(self, "tag", r, Color(1, 1, 1, a), 1.0)
	var ink := Color(Color("2a1a10") if not low else Color("b9241f"), a)
	var size_ := int(74.0 + 7.0 * _bump * float(not arms.loading()))
	Ui.say(self, Ui.BIG, str(n), Vector2(right - 28.0, y), size_, ink, 1.0)
	if arms.gun == "stapler":                                # a strip that gets shorter
		var x0 := r.position.x + 62.0
		for i in 40:
			var x := x0 + i * 3.5 + (i / 5) * 1.0
			draw_line(Vector2(x, y - 17.0), Vector2(x, y + 17.0), Color(ink, a * (0.95 if i < n else 0.16)), 2.0)
		draw_line(Vector2(x0 - 1.0, y - 17.0), Vector2(x0 + 146.0, y - 17.0), Color(ink, 0.35 * a), 2.0)
	else:
		for i in 2:
			var c := Vector2(r.position.x + 98.0 + i * 62.0, y)
			var on := i < n
			var col: Color = [Color("e8392e"), Color("1f5fbf")][i]
			draw_colored_polygon(PackedVector2Array([c + Vector2(-24, -4), c + Vector2(18, -21), c + Vector2(18, 21), c + Vector2(-24, 4)]), Color(col, a) if on else Color(ink, 0.18 * a))
			if on:
				draw_line(c + Vector2(20, -21), c + Vector2(20, 21), Color(GOLD, a), 5.0)
			draw_line(c + Vector2(-24, 0), c + Vector2(-34, 6), Color(ink, (0.7 if on else 0.2) * a), 2.0)
	if n == 0 or low and not arms.loading():
		var k := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
		if not Ui.fingers:
			var w := Ui.key(self, "R", Vector2(r.position.x - 74.0, y), 52.0, k * 0.5)
			w += 0.0
	# the other one, small
	for id: String in arms.owned:
		if id != arms.gun and not Ui.fingers:
			var q := Vector2(right - 20.0, y - 84.0)
			Ui.aside(self, Ui.HAND, "Stapler" if id == "stapler" else "Double Popper", q, 30, WHITE, 1.0, 0.85 * a)
			Ui.key(self, "1" if id == "stapler" else "2", Vector2(q.x - Ui.width(Ui.HAND, "Stapler" if id == "stapler" else "Double Popper", 30) - 54.0, q.y), 38.0)


func _draw_task(a: float) -> void:
	if _task == "":
		return
	var u := Ui.ease_out(clampf(_task_t * 3.0, 0.0, 1.0)) * a
	var out := clampf(_task_done / 0.5, 0.0, 1.0) if _task_done >= 0.0 else 0.0
	var fs := 40
	var w := Ui.width(Ui.HAND, _task, fs) + 104.0
	var r := Rect2(-24.0 - (w + 40.0) * (1.0 - u) - (w + 60.0) * Ui.ease_io(clampf(out * 2.0 - 1.0, 0.0, 1.0)), 46.0, w, 66.0)
	draw_set_transform(Vector2.ZERO, -0.010, Vector2.ONE)
	Ui.shadow(self, r.grow(-4.0), Vector2(4, 9), 0.40 * u, 0.5)
	Ui.nine(self, "tape", r, Color(1, 1, 1, u), 1.1)
	var x := r.position.x + 66.0
	var c := Vector2(r.position.x + 46.0, r.get_center().y)
	draw_rect(Rect2(c - Vector2(11, 11), Vector2(22, 22)), Color(Pal.INK, 0.8 * u), false, 3.0)
	Ui.say(self, Ui.HAND, _task, Vector2(x + 8.0, r.get_center().y), fs, Color(Pal.INK, u))
	if out > 0.0:                                             # done: ticked off by hand
		var p := clampf(out * 3.0, 0.0, 1.0)
		var pts := PackedVector2Array([c + Vector2(-10, 0), (c + Vector2(-10, 0)).lerp(c + Vector2(-1, 10), minf(p * 2.0, 1.0)), c + Vector2(-1, 10) + (Vector2(20, -28) * maxf(p * 2.0 - 1.0, 0.0))])
		draw_polyline(pts, Color(Pal.RED, u), 6.0, true)
	draw_set_transform(Vector2.ZERO)


## The strength of the Inspector is measured with its own rule.
func _draw_boss(s: Vector2, a: float) -> void:
	if _boss <= 0.0:
		return
	var u := Ui.ease_io(_boss) * a
	var w := minf(s.x * 0.52, 900.0)
	var r := Rect2(s.x * 0.5 - w * 0.5, 62.0 - 120.0 * (1.0 - u), w, 34.0)
	Ui.shadow(self, r, Vector2(4, 9), 0.45 * u, 0.5)
	draw_rect(r, Color(0.10, 0.07, 0.16, 0.85 * u))
	var f := Rect2(r.position, Vector2(w * _boss_hp, r.size.y))
	draw_rect(f, Color(Color("f2bf3b"), u))
	draw_rect(Rect2(f.position, Vector2(f.size.x, 7)), Color(1, 1, 1, 0.35 * u))
	for i in 61:
		var x := r.position.x + w * i / 60.0
		if x > f.end.x:
			break
		draw_line(Vector2(x, r.end.y), Vector2(x, r.end.y - (20.0 if i % 10 == 0 else (13.0 if i % 5 == 0 else 8.0))), Color(Color("2a1a10"), 0.85 * u), 2.0)
	for i in range(1, 6):                                       # brass joints
		var x := r.position.x + w * i / 6.0
		if x < f.end.x - 6.0:
			draw_circle(Vector2(x, r.get_center().y), 6.0, Color(Color("b97a08"), u))
	Ui.aside(self, Ui.BIG, "The Inspector", Vector2(s.x * 0.5, r.end.y + 30.0), 38, WHITE, 0.5, u)


func _draw_keys(s: Vector2, a: float) -> void:
	if _keys.is_empty() or _keys_t > _keys_long or Ui.fingers:
		return
	var al := a * minf(clampf(_keys_t * 4.0, 0.0, 1.0), clampf((_keys_long - _keys_t) * 3.0, 0.0, 1.0))
	var total := 0.0
	for q: Array in _keys:
		var kw := maxf(52.0, Ui.width(Ui.BOLD, q[0], 24 if String(q[0]).length() > 1 else 32) + 28.0)
		total += kw + 14.0 + Ui.width(Ui.HAND, q[1], 36) + 44.0
	var x := s.x * 0.5 - total * 0.5 + 22.0
	var y := s.y - 232.0
	Ui.shadow(self, Rect2(x - 20.0, y - 24.0, total, 48.0), Vector2.ZERO, 0.55 * al, 0.9)
	for q: Array in _keys:
		if al > 0.5:
			x += Ui.key(self, q[0], Vector2(x, y), 52.0)
		x += 14.0
		x += Ui.say(self, Ui.HAND, q[1], Vector2(x, y), 36, Color(WHITE, al), 0.0, 10, Color(0.07, 0.05, 0.16, 0.8 * al)) + 44.0


func _draw_plate(a: float) -> void:
	var u := Ui.pop(_plate) * a
	var p := _plate_at + Vector2(0, 84.0)
	var word := "stamp it" if not Ui.fingers else "tap the stamp"
	if not Ui.fingers:
		draw_set_transform(p, 0.0, Vector2.ONE * maxf(u, 0.01))
		Ui.key(self, "F", Vector2(-30.0, 0.0), 60.0, 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.006))
		draw_set_transform(Vector2.ZERO)
	Ui.aside(self, Ui.HAND, word, p + Vector2(0, 58.0), 38, WHITE, 0.5, clampf(u, 0.0, 1.0))


# --- the Moon has something to say ------------------------------------------------------------------------------------------------------------------------

func _draw_says(s: Vector2) -> void:
	if _says == "":
		return
	var al := minf(clampf(_says_t * 5.0, 0.0, 1.0), clampf((_says_long - _says_t) * 4.0, 0.0, 1.0))
	var tall := s.x < s.y
	var fs := 46 if s.x > 1200.0 else 40
	# between the stamps and the tag, in two lines if it has to be; on a tall window above both
	var room := minf(s.x - 860.0, 1050.0) if not tall else s.x - 190.0
	var lines := Ui.lines(Ui.HAND, _says, room, fs)
	var w := 0.0
	for l in lines:
		w = maxf(w, Ui.width(Ui.HAND, l, fs))
	var y := (s.y - 92.0 if not tall else s.y * 0.60) - (lines.size() - 1) * fs * 1.06
	var left := s.x * 0.5 + 34.0 - w * 0.5
	var mid := y + (lines.size() - 1) * fs * 0.53
	Ui.glow(self, Vector2(left - 50.0, mid), 60.0, Color("ffe9b8"), 0.35 * al)
	Ui.pic(self, "moon", Vector2(left - 50.0, mid + 3.0 * sin(_says_t * 3.0)), 74.0, Color(1, 1, 1, al))
	var n := ceili(clampf(_says_t * 36.0, 0.0, _says.length()))
	for l in lines:
		Ui.shadow(self, Rect2(left, y - fs * 0.34, Ui.width(Ui.HAND, l, fs), fs * 0.68), Vector2.ZERO, 0.78 * al, fs / 58.0)
		if n > 0:
			Ui.say(self, Ui.HAND, l.left(n), Vector2(left, y), fs, Color(1.0, 0.95, 0.80, al), 0.0, ceili(fs * 0.3), Color(0.07, 0.05, 0.16, 0.92 * al))
		n -= l.length() + 1
		y += fs * 1.06


func _draw_title(s: Vector2) -> void:
	var t := _title_t
	var al := minf(clampf(t * 2.0, 0.0, 1.0), clampf((4.6 - t) * 1.6, 0.0, 1.0))
	var fs := int(minf(150.0, s.x * 0.105))
	var c := Vector2(s.x * 0.5, s.y * 0.36)
	var w := Ui.width(Ui.BIG, _title, fs)
	Ui.shadow(self, Rect2(c.x - w * 0.5, c.y - fs * 0.4, w, fs * 0.8), Vector2.ZERO, 0.75 * al, 2.4)
	Ui.say(self, Ui.BIG, _title, c, fs, Color(WHITE, al), 0.5, 14, Color(0.07, 0.05, 0.16, 0.9 * al), Vector2(0, 9), Color(0.9, 0.22, 0.18, 0.9 * al))
	var l := w * 0.5 * Ui.ease_out(clampf(t * 1.4 - 0.2, 0.0, 1.0))
	var y := c.y + fs * 0.66
	for i in int(l * 2.0 / 36.0):                              # the striped rim of an airmail letter
		var x := c.x - l + i * 36.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, y + 10), Vector2(x + 18, y + 10), Vector2(x + 26, y), Vector2(x + 8, y)]), Color(Pal.RED if i % 2 == 0 else Color("2f7bff"), al))
	if _title_sub != "":
		Ui.aside(self, Ui.HAND, _title_sub, Vector2(c.x, y + 52.0), 50, Color("ffe9b8"), 0.5, al * clampf(t * 2.0 - 0.8, 0.0, 1.0))


# --- things in your face ---------------------------------------------------------------------------------------------------------------------------------------

var _letters: Texture2D

func _draw_slap(s: Vector2) -> void:
	if _letters == null:
		_letters = load(NightSet.DIR + "crumple_letters.webp")
	var t := _slap
	var u := clampf(t / 0.75, 0.0, 1.0)
	var fall := Ui.ease_io(clampf((t - 0.20) / 0.55, 0.0, 1.0))
	var h := s.y * lerpf(1.05, 1.30, Ui.ease_out(clampf(t * 9.0, 0.0, 1.0)))
	var w := h * 0.72
	var c := s * 0.5 + Vector2(s.x * 0.16 * _slap_turn * 4.0 * fall, s.y * 1.15 * fall * fall)
	draw_set_transform(c, _slap_turn + fall * _slap_turn * 5.0, Vector2(1.0, 1.0 - 0.25 * fall))
	var cell := Vector2(512, 716)
	draw_rect(Rect2(-w * 0.5 + 16, -h * 0.5 + 26, w, h), Color(0, 0, 0, 0.35 * (1.0 - u)))
	draw_texture_rect_region(_letters, Rect2(-w * 0.5, -h * 0.5, w, h), Rect2(Vector2(_slap_letter % 4, _slap_letter / 4) * cell, cell), Color(0.92, 0.90, 0.88, 1.0))
	draw_set_transform(Vector2.ZERO)


func _draw_tags() -> void:
	for q in _tags:
		var t: float = q[0]
		var u := Ui.pop(clampf(t * 5.0, 0.0, 1.0))
		var off := Ui.ease_io(clampf((t - 1.7) / 1.0, 0.0, 1.0))
		var p: Vector2 = q[1] + Vector2(60.0 * off * float(q[2]), 900.0 * off * off)
		draw_set_transform(p, float(q[2]) + off * float(q[2]) * 4.0, Vector2.ONE * maxf(u, 0.01) * 1.25)
		var star := PackedVector2Array()
		for i in 28:
			star.append(Vector2.from_angle(TAU * i / 28.0) * (92.0 if i % 2 == 0 else 76.0))
		draw_colored_polygon(star, Color("e8392e"))
		Ui.say(self, Ui.BIG, q[3], Vector2(0, 0), 40, PAPER, 0.5)
		draw_set_transform(Vector2.ZERO)


func _draw_low(s: Vector2) -> void:
	var low := clampf(1.0 - night.postman.health / 45.0, 0.0, 1.0)
	var fresh := clampf(1.0 - night.postman.hurt_t * 2.6, 0.0, 1.0)
	var v := maxf(low * (0.55 + 0.20 * sin(Time.get_ticks_msec() * 0.007)), fresh * 0.55)
	if v > 0.01:
		var t := Ui.tex("vignette")
		if t:
			draw_texture_rect(t, Rect2(Vector2.ZERO, s), false, Color(3.0, 0.25, 0.35, v))


func _draw_dead(s: Vector2) -> void:
	var t := _dead
	draw_rect(Rect2(Vector2.ZERO, s), Color(0.03, 0.01, 0.07, 0.62 * clampf(t * 1.6, 0.0, 1.0)))
	if t < 0.45:
		return
	var u := clampf((t - 0.45) / 0.16, 0.0, 1.0)
	var k := lerpf(2.6, 1.0, u * u) * minf(s.x / 1500.0, 1.0)
	draw_set_transform(s * Vector2(0.5, 0.44), -0.12, Vector2.ONE * k)
	var c := Color(Color("ff5140"), minf(u * 1.4, 1.0))
	draw_rect(Rect2(-520, -150, 1040, 300), c, false, 14.0)
	draw_rect(Rect2(-498, -128, 996, 256), c, false, 4.0)
	Ui.say(self, Ui.BIG, "Returned", Vector2(0, -52), 130, c, 0.5)
	Ui.say(self, Ui.BIG, "to sender", Vector2(0, 66), 104, c, 0.5)
	draw_set_transform(Vector2.ZERO)
	if t > 1.0:
		Ui.aside(self, Ui.HAND, "but the Moon has your address", s * Vector2(0.5, 0.70), 46, Color("ffe9b8"), 0.5, clampf((t - 1.0) * 3.0, 0.0, 1.0))
