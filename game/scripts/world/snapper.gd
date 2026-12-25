class_name Snapper
extends Node3D
## Madame Crease's hungry little cousin: a paper mouth on four strings that opens and shuts over the street.
## Through while it is open, and everything picked up since the last one counts twice. If it shuts, it keeps half.
## The tag under its chin says what is at stake.

const S := 0.47                         ## metres per unit of the paper mouth
const HANG := 14.2                      ## the wooden cross above it, in units of the mouth

var maw := Maw.new()
var _swing := Node3D.new()              ## everything below the rope
var _cross: Node3D
var _stake: Node3D
var _label := Label3D.new()
var _strings: Array[MeshInstance3D] = []
var _rope: MeshInstance3D
var _open := 0.0
var _down := 0.0                        ## 0 up in the dark, 1 where it bites
var _dv := 0.0
var _end := -1.0                        ## seconds since the letter went through
var _ok := false
var _bitten := 0.0
var _tag_a := 0.0
var _tag_v := 0.0
var _home := Vector3.ZERO
var _said := ""


func setup(kit: SetKit, at: Vector3) -> void:
	_home = at
	add_child(_swing)
	maw.setup(kit, false)
	maw.scale = Vector3.ONE * S
	_swing.add_child(maw)
	if kit.has("fo_cross"):
		_cross = kit.piece("fo_cross")
		_cross.scale = Vector3.ONE * S
		_swing.add_child(_cross)
	_stake = kit.piece("fo_stake")
	_stake.scale = Vector3.ONE * S * 1.15
	_swing.add_child(_stake)
	_label.font = Ui.BIG
	_label.font_size = 120
	_label.pixel_size = 0.0255
	_label.outline_size = 0
	_label.modulate = Color("8a5200")
	_label.position = Vector3(0, -6.2, 0.30)
	_label.render_priority = 12
	_label.no_depth_test = false
	_stake.add_child(_label)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.80, 0.74, 0.62)
	for i in 5:
		var n := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3.ONE
		n.mesh = b
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_swing.add_child(n)
		if i < 4: _strings.append(n)
		else: _rope = n
	position = at + Vector3(0, 60, 0)
	visible = false


## Once a frame. d: the special as the flight session keeps it. s: the session, if there is one.
func play(d: Dictionary, s: FlightSession, phase_share: float, dt: float) -> void:
	var clock := s.clock if s else Stage.now
	var px := s.view_x() if s else _home.x - 60.0
	var py := s.view_y() if s else _home.y
	var dx := px - _home.x
	# down it comes when the letter is on its way, and up again afterwards
	if d.done and _end < 0.0:
		_end = 0.0
		_ok = d.get("ok", false)
		_bitten = 0.0 if _ok else 1.0
	elif not d.done and _end >= 0.0:                      # a new throw
		_end = -1.0
		_down = 0.0
		_dv = 0.0
	if _end >= 0.0:
		_end += dt
	var want := 1.0 if dx > -170.0 and (_end < 0.0 or _end < 1.7) and dx < 90.0 else 0.0
	_dv += ((want - _down) * (46.0 if want > 0.5 else 9.0) - _dv * (7.5 if want > 0.5 else 5.0)) * dt
	_down += _dv * dt
	visible = _down > 0.01
	if not visible:
		return
	# the jaws
	var o := FlightSession.mouth(clock, d.phase, phase_share)
	var wide := 0.0
	if _end < 0.0:
		wide = 0.86 * o
		var u := fposmod(clock / FlightSession.BITE + float(d.phase), 1.0)
		if u > phase_share - 0.09 and u < phase_share:          # it is about to
			wide += 0.05 * sin(clock * 70.0)
		if _open > 0.4 and o <= 0.4 and absf(dx) < 75.0:
			Audio.sfx("snap", 0.75 * (1.0 - absf(dx) / 80.0), 0.72)
			_tag_v += 2.6
			_dv -= 0.6
	elif _ok:
		wide = 1.12 * (1.0 - smoothstep(0.24, 0.34, _end))
		if _end > 0.34 and _end - dt <= 0.34:
			Audio.sfx("snap", 0.5, 0.72)
			_tag_v -= 3.4
	else:                                                       # chewing
		wide = 0.20 * absf(sin(_end * 15.0)) * smoothstep(0.12, 0.2, _end) * (1.0 - smoothstep(0.95, 1.05, _end))
		wide += 0.55 * smoothstep(1.18, 1.26, _end) * (1.0 - smoothstep(1.34, 1.5, _end))       # and a burp
		if _end > 1.2 and _end - dt <= 1.2:
			Audio.sfx("puff", 0.5, 0.6)
	_open = o
	maw.hold(wide)
	maw.doze = 0.42 * smoothstep(0.5, 0.9, _end) if _end >= 0.0 else 0.0
	# it looks at the letter, leans after it and hangs from a long rope
	var t := clock + float(d.phase) * 9.0
	var near := clampf(1.0 - absf(dx) / 60.0, 0.0, 1.0)
	maw.rotation.y = lerpf(maw.rotation.y, lerpf(-0.30, clampf(dx * 0.02, -0.52, 0.40), near), 1.0 - exp(-dt * 6.0))
	maw.rotation.z = 0.05 * sin(t * 1.1) + 0.10 * near * clampf((py - _home.y) * 0.12, -1.0, 1.0) * signf(-dx)
	maw.tick(dt)
	var up := 1.0 - _down
	_swing.rotation.z = 0.035 * sin(t * 0.9) + 0.12 * _dv * 0.1
	position = _home + Vector3(0.0, 46.0 * up + 0.35 * sin(t * 1.3) + 0.5 * _open, 0.0)
	# the cross tips, and the strings pull the jaws apart
	var top := Vector3(0, HANG + 2.2 * maw.ov, -1.0) * S
	if _cross:
		_cross.position = top
		_cross.rotation = Vector3(0.24 * maw.ov, maw.rotation.y * 0.6, 0.07 * sin(t * 1.7) + 0.10 * maw.ov)
	var cb := _cross.basis.orthonormalized() if _cross else Basis.IDENTITY
	var mb := maw.basis
	for i in 4:
		var side := -1.0 if i % 2 == 0 else 1.0
		var upper := i < 2
		var a := top + cb * (Vector3(8.6 * side, 0, 0.6) if upper else Vector3(0.0, 0, 5.6 * side)) * S
		var jaw := Vector3(8.6 * side, 8.6, 0.4).rotated(Vector3.RIGHT, -maw.ov) if upper else Vector3(9.4 * side, -7.8, 0.6).rotated(Vector3.RIGHT, maw.ov)
		_line(_strings[i], a, mb * jaw, 0.055)
	_line(_rope, top + Vector3(0, 2.6 * S, 0.3), top + Vector3(0, 120.0, 0.3), 0.14)
	# what is at stake
	var chin := mb * Vector3(0.0, -9.0, 1.2).rotated(Vector3.RIGHT, maw.ov)
	_tag_v += (-_tag_a * 36.0 - _dv * 0.8) * dt
	_tag_v *= exp(-dt * 1.6)
	_tag_a = clampf(_tag_a + _tag_v * dt, -0.8, 0.8)
	_stake.position = chin
	_stake.rotation = Vector3(0.0, maw.rotation.y * 0.5, _tag_a + 0.04 * sin(t * 1.9))
	var words := _said
	if _end < 0.0:
		var stake := s.stake() if s else 0
		words = "x2" if stake < 1 else "+" + Ui.short(stake)
		_label.modulate = Color("8a5200")
	elif _ok:
		words = "+" + Ui.short(int(d.get("value", 0)))
		_label.modulate = Color("0f8d79")
	else:
		words = "yum"
		_label.modulate = Color("cf2a1f")
	if words != _said:
		_said = words
		_label.text = words
		var w := _label.font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, _label.font_size).x
		_label.pixel_size = minf(0.0255, 7.6 / maxf(w, 1.0))
		_tag_v += 0.8


func _line(n: MeshInstance3D, a: Vector3, b: Vector3, w: float) -> void:
	var d := b - a
	var l := maxf(d.length(), 0.01)
	var y := d / l
	var x := y.cross(Vector3(0, 0, 1)).normalized()
	n.transform = Transform3D(Basis(x * w, y * l, x.cross(y) * w), (a + b) * 0.5)
