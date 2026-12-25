class_name Lettering
extends Node3D
## PAR AVION: eight letters cut from eight different scraps, hanging on chains over the street. They swing when the wind
## or the pointer catches them, and each one rings its own note.

signal rung(i: int)

const Z := 6.0                                ## how far in front of the letter's own path they hang
const IDS := ["ti_p", "ti_a", "ti_r", "ti_a2", "ti_v", "ti_i", "ti_o", "ti_n"]
const WIDE := [11.0, 10.9, 11.1, 10.9, 10.4, 7.8, 10.2, 11.7]
const HIGH := 11.2                            ## from ring to foot
const SCALE := [0, 2, 4, 5, 7, 9, 11, 12]     ## one octave


class Swing:
	var i := 0
	var node: Node3D                          ## turns around the point where the chain is fixed
	var body: Node3D
	var mats: Array
	var home := Vector2.ZERO                  ## where the ring of the letter hangs
	var rope := 20.0
	var a := 0.0
	var v := 0.0
	var p := 1.0                              ## 1 up and away, 0 in place
	var pv := 0.0
	var wait := 0.0
	var lit := 0.0
	var told := false


var all: Array[Swing] = []
var plate: Node3D
var line: Label3D
var s := 0.6                                  ## size of the letters
var down := false
var hot := -1
var _t := 0.0
var _plate_p := 1.0
var _plate_v := 0.0
var _plate_at := Vector2.ZERO
var _box := Rect2()


func _init() -> void:
	var kit := SetKit.get_set("title")
	for i in 8:
		var q := Swing.new()
		q.i = i
		q.mats = kit.own({"lift": 0.12, "haze": 0.0})
		q.node = Node3D.new()
		q.body = kit.piece(IDS[i], false, q.mats)
		q.node.add_child(q.body)
		for k in 2:
			var c := kit.piece("ti_chain", false, q.mats)
			c.position.y = 1.0 + k * 23.8
			q.body.add_child(c)
		add_child(q.node)
		all.append(q)
	plate = Node3D.new()
	add_child(plate)
	var m := kit.own({"lift": 0.2, "haze": 0.0})
	plate.add_child(kit.piece("ti_plate", false, m))
	for x: float in [-12.6, 12.6]:
		var c := kit.piece("ti_chain", false, m)
		c.position = Vector3(x, -0.6, -0.1)
		c.scale = Vector3.ONE * 0.62
		plate.add_child(c)
	line = Label3D.new()
	line.font = Ui.HAND
	line.font_size = 110
	line.pixel_size = 0.0235
	line.modulate = Color("fff3d2")
	line.outline_size = 0
	line.text = "a letter to the Moon"
	line.position = Vector3(0, -1.85, 0.34)
	line.render_priority = 12
	plate.add_child(line)


## Spread the letters over a rectangle of the wall in front of the street (world units, y up). two: in two rows.
func arrange(box: Rect2, two: bool, top: float) -> void:
	_box = box
	var rows := [[0, 1, 2], [3, 4, 5, 6, 7]] if two else [[0, 1, 2, 3, 4, 5, 6, 7]]
	var gap := 0.7
	var longest := 0.0
	for r: Array in rows:
		var w := -gap
		for i: int in r:
			w += WIDE[i] + gap
			if not two and i == 2:
				w += 4.6
		longest = maxf(longest, w)
	s = minf(box.size.x / longest, box.size.y / (HIGH * rows.size() + (1.6 if two else 0.0)))
	var y := box.position.y + box.size.y
	for r: Array in rows:
		var x := box.position.x
		for i: int in r:
			var q := all[i]
			q.home = Vector2(x + WIDE[i] * 0.5 * s, y - 1.9 * s + (0.35 if i % 2 else -0.25) * s)
			q.rope = maxf(top - q.home.y, 4.0) + 6.0
			q.body.position = Vector3(0, -q.rope, 0)
			q.body.scale = Vector3.ONE * s
			x += (WIDE[i] + gap) * s
			if not two and i == 2:
				x += 4.6 * s
		y -= (HIGH + 1.6) * s
	# the line under it, at the right end of the last row
	var foot := all[7].home.y - 9.6 * s
	_plate_at = Vector2(minf(all[7].home.x + 5.4 * s - 12.0 * s * 0.86, box.end.x - 13.2 * s * 0.86), foot - 0.9 * s)
	plate.scale = Vector3.ONE * s * 0.86


func come() -> void:
	down = true
	visible = true
	for q in all:
		if q.p > 0.98:
			q.wait = 0.10 + q.i * 0.085
			q.told = false
			q.pv = 0.0
	_plate_v = 0.0


func leave() -> void:
	down = false
	for q in all:
		q.wait = 0.03 * (7 - q.i)
		q.pv = 0.0
	_plate_v = 0.0


func gone() -> bool:
	return not down and all.all(func(q: Swing) -> bool: return q.p >= 1.0)


## A gust from the left, or from wherever the letter just flew.
func blow(v: float, x := -1e9) -> void:
	for q in all:
		q.v += v * (1.0 if x < -1e8 else exp(-absf(q.home.x - x) / 9.0)) * randf_range(0.7, 1.2)


func ring(i: int, loud := 0.8) -> void:
	var q := all[i]
	q.lit = 1.0
	q.v += randf_range(0.5, 0.8) * (1.0 if randf() < 0.5 else -1.0)
	Audio.sfx("bell", loud, pow(2.0, SCALE[i] / 12.0), 0.01)
	rung.emit(i)


## Which letter is under this point of the wall?
func at(p: Vector2) -> int:
	for q in all:
		var d := p - q.home
		if absf(d.x) < WIDE[q.i] * 0.5 * s and d.y < 1.9 * s and d.y > -9.3 * s:
			return q.i
	return -1


func tick(dt: float) -> void:
	dt = minf(dt, 0.04)
	_t += dt
	var up := 34.0 * s + 12.0
	for q in all:
		if q.wait > 0.0:
			q.wait -= dt
		elif down:
			q.pv += -q.p * 150.0 * dt
			q.pv *= exp(-dt * 13.0)
			q.p += q.pv * dt
			if not q.told and q.p < 0.04:
				q.told = true
				q.v += randf_range(-0.35, 0.35)
				q.lit = 1.0
				Audio.sfx("bell", 0.32, pow(2.0, SCALE[q.i] / 12.0), 0.01)
				if q.i == 7:
					Audio.sfx("sheet", 0.4)
		else:
			q.pv += dt * 9.0
			q.p = minf(q.p + q.pv * dt, 1.0)
		var wind := 0.045 * sin(_t * 0.85 - q.home.x * 0.16) + 0.02 * sin(_t * 2.3 + q.i)
		q.v += (-q.a * 26.0 * 18.0 / maxf(q.rope, 10.0) + wind + (0.35 * sin(_t * 12.0) if q.i == hot else 0.0)) * dt
		q.v *= exp(-dt * 1.3)
		q.a += q.v * dt
		q.node.position = Vector3(q.home.x, q.home.y + q.rope + up * q.p, Z)
		q.node.rotation = Vector3(0, q.a * 1.6, q.a)
		q.node.visible = q.p < 0.999
		q.lit = move_toward(q.lit, 0.35 if q.i == hot else 0.0, dt * 1.5)
		for m: ShaderMaterial in q.mats:
			m.set_shader_parameter("lift", 0.12 + 0.75 * q.lit)
	if down:
		if _t > 0.0 and all[7].p < 0.3:
			_plate_v += -_plate_p * 130.0 * dt
			_plate_v *= exp(-dt * 12.0)
			_plate_p += _plate_v * dt
	else:
		_plate_v += dt * 9.0
		_plate_p = minf(_plate_p + _plate_v * dt, 1.0)
	plate.visible = _plate_p < 0.999
	plate.position = Vector3(_plate_at.x, _plate_at.y + up * _plate_p, Z + 1.2)
	plate.rotation.z = 0.6 * all[6].a + 0.012 * sin(_t * 1.1)
