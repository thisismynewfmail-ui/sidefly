class_name Maw
extends Node3D
## A mouth folded from one sheet of paper: four pockets that open up and down, or left and right. Madame Crease wears one
## as her head; her hungry little cousin hangs in the streets.

const RED := 0
const BLUE := 1
const GOLD := 2
const MINT := 3
const SIDE: Array[Vector2] = [Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, -1)]      ## where each pocket sits

signal snapped                               ## it has just shut

var ov := 0.0                                ## how far it is open up and down (radians)
var oh := 0.0                                ## and left and right
var doze := 0.0                              ## eyelids
var pockets: Array[Node3D] = []
var lifts: Array[float] = [0.0, 0.0, 0.0, 0.0]     ## a pocket that asks to be picked
var tint_ := Color.WHITE
var _mats: Array = []                        ## per pocket: its own board, glow and print
var _riders: Array = []                      ## [node, pocket it moves with]
var _jobs: Array = []                        ## snaps still to do: [up and down?, how wide, seconds]
var _job_t := 0.0
var _v := 0.0                                ## of the lips, for everything that is not a snap
var _h := 0.0
var _want := Vector2.ZERO
var _was := Vector2.ZERO


## lady: with turban, chin and earrings. Otherwise teeth and a newspaper hat.
func setup(kit: SetKit, lady := true) -> void:
	var ids := ["fo_red", "fo_blue", "fo_gold", "fo_mint"]
	for i in 4:
		var m := kit.own({"haze": 0.0 if lady else 1.0})
		_mats.append(m)
		var n := kit.piece(ids[i], false, m)
		add_child(n)
		pockets.append(n)
	if lady:
		_ride(kit, "fo_hat", RED, true)
		_ride(kit, "fo_chin0", GOLD)
		_ride(kit, "fo_chin1", MINT)
		add_child(kit.piece("fo_throat"))
		for s: float in [-1.0, 1.0]:
			var h := kit.piece("fo_hoop")
			h.position = Vector3(9.2 * s, -0.5, 2.0)
			h.set_meta("hoop", s)
			add_child(h)
			_hoops.append(h)
	else:
		_ride(kit, "fo_news", RED, true)
		_ride(kit, "fo_t0", RED, true)
		_ride(kit, "fo_t1", GOLD, true)

var _hoops: Array[Node3D] = []
var _hoop_v := 0.0
var _hoop_a := 0.0
var _last_x := 0.0


func _ride(kit: SetKit, id: String, with: int, only_v := false) -> void:
	var n := kit.piece(id, false, _mats[with] if not only_v else [])
	add_child(n)
	_riders.append([n, with, only_v])


## Open to these angles and stay there.
func hold(v: float, h := 0.0) -> void:
	_want = Vector2(v, h)


## Open and shut. Several in a row wait for each other.
func snap(up_down := true, wide := 0.8, time := 0.22) -> void:
	_jobs.append([up_down, wide, time])


func busy() -> bool:
	return not _jobs.is_empty()


func be_still() -> void:
	_jobs.clear()
	_job_t = 0.0
	_want = Vector2.ZERO


func tick(dt: float) -> void:
	if not _jobs.is_empty():
		var j: Array = _jobs[0]
		_job_t += dt / float(j[2])
		var u := clampf(_job_t, 0.0, 1.0)
		var a := sin(PI * pow(u, 0.62)) if u < 1.0 else 0.0            # opens slowly, shuts fast
		_v = lerpf(_v, a * float(j[1]) if j[0] else 0.0, 1.0 - exp(-dt * 60.0))
		_h = lerpf(_h, 0.0 if j[0] else a * float(j[1]), 1.0 - exp(-dt * 60.0))
		if _job_t >= 1.0:
			_jobs.pop_front()
			_job_t = 0.0
			_v = 0.0 if j[0] else _v
			_h = _h if j[0] else 0.0
			snapped.emit()
	else:
		_v = lerpf(_v, _want.x, 1.0 - exp(-dt * 16.0))
		_h = lerpf(_h, _want.y, 1.0 - exp(-dt * 16.0))
	ov = _v
	oh = _h
	# earrings swing when she moves
	var ax := (position.x - _last_x) / maxf(dt, 0.001)
	_last_x = position.x
	_hoop_v += (-_hoop_a * 40.0 - ax * 0.05 - (_v + _h - _was.x - _was.y) / maxf(dt, 0.001) * 0.22) * dt
	_hoop_v *= exp(-dt * 2.2)
	_hoop_a = clampf(_hoop_a + _hoop_v * dt, -0.9, 0.9)
	_was = Vector2(_v, _h)
	for h in _hoops:
		h.rotation.z = _hoop_a * float(h.get_meta("hoop"))
		h.position.x = float(h.get_meta("hoop")) * 9.2 * cos(oh * 0.7)
	for i in 4:
		var s := SIDE[i]
		var n := pockets[i]
		n.basis = _turn(s) * Basis(Vector3(-s.y, s.x, 0).normalized(), 0.22 * lifts[i])
		n.position = Vector3(s.x, s.y, 1.2) * 0.55 * lifts[i]
		for m: ShaderMaterial in _mats[i]:
			m.set_shader_parameter("lift", 0.55 * lifts[i])
			m.set_shader_parameter("doze", doze)
	for r: Array in _riders:
		var s := SIDE[r[1]]
		if r[2]:
			(r[0] as Node3D).basis = Basis(Vector3(1, 0, 0), -s.y * ov)
		else:
			(r[0] as Node3D).transform = pockets[r[1]].transform


func _turn(s: Vector2) -> Basis:
	return Basis(Vector3(0, 1, 0), s.x * oh) * Basis(Vector3(1, 0, 0), -s.y * ov)
