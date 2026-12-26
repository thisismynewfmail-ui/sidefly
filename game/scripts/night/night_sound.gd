class_name NightSound
extends Node3D
## Sounds that have a place. One can hear where somebody is; the two blades of a pair of scissors on a roof behind you, for example.

const ROOM := 24
const WIDE := ["n_dock", "n_hall", "n_city", "n_low"]                 ## all around you, from nowhere in particular
const ON_THE_BEAT := ["n_hall", "n_belt", "n_in_alarm"]              ## as long as so many beats of the song: they run in time with it

var _pool: Array[AudioStreamPlayer3D] = []
var _next := 0
var _loops := {}                                  ## key -> [player, wanted loudness, heard this frame]
var _last := {}


func _init() -> void:
	for i in ROOM:
		_pool.append(_player())


func _player() -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.unit_size = 9.0
	p.max_distance = 95.0
	p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	p.attenuation_filter_cutoff_hz = 20500.0
	p.panning_strength = 0.85
	p.max_db = 1.0
	add_child(p)
	return p


func at(id: String, pos: Vector3, vol := 1.0, pitch := 1.0, gap := 0.02) -> void:
	var now := Time.get_ticks_msec() * 0.001
	if Audio._sfx_vol <= 0.001 or now - float(_last.get(id, -9.0)) < gap:
		return
	_last[id] = now
	var s: AudioStream = Audio._stream(Audio.SFX % id)
	if s == null:
		return
	var p: AudioStreamPlayer3D = null
	for i in ROOM:
		var q := _pool[(_next + i) % ROOM]
		if not q.playing:
			p = q
			_next = (_next + i + 1) % ROOM
			break
	if p == null:
		p = _pool[_next]
		_next = (_next + 1) % ROOM
	p.stream = s
	p.global_position = pos
	p.volume_db = linear_to_db(maxf(vol * Audio._sfx_vol, 0.0001))
	p.pitch_scale = clampf(pitch, 0.3, 4.0)
	p.play()


## Right at your ear: your own hands, a beep that means you.
func flat(id: String, vol := 1.0, pitch := 1.0) -> void:
	Audio.sfx(id, vol, pitch, 0.02)


## Keep something humming at this place. Call it every frame; whoever falls silent is switched off.
func hum(key: String, id: String, pos: Vector3, vol: float, pitch := 1.0) -> void:
	if vol <= 0.002:
		return
	if not _loops.has(key):
		var s: AudioStream = Audio._stream(Audio.SFX % id)
		if s == null:
			return
		var p: Node = _player() if not id in WIDE else AudioStreamPlayer.new()
		if id in WIDE:
			add_child(p)
		p.stream = s
		p.volume_db = -60.0
		p.play(fposmod(Audio.song_time(), s.get_length()) if id in ON_THE_BEAT else randf() * maxf(s.get_length() - 0.1, 0.0))
		_loops[key] = [p, 0.0, true, 0.0]
	var l: Array = _loops[key]
	if l[0] is AudioStreamPlayer3D:
		(l[0] as AudioStreamPlayer3D).global_position = pos
	l[0].pitch_scale = clampf(pitch, 0.3, 3.0) if not id in ON_THE_BEAT else 1.0
	l[1] = vol
	l[2] = true


func tick(dt: float) -> void:
	for key: String in _loops.keys():
		var l: Array = _loops[key]
		var p: Node = l[0]
		if not l[2]:
			l[1] = 0.0
		l[2] = false
		l[3] = move_toward(l[3], l[1], dt * 3.0)
		if l[3] <= 0.001 and l[1] <= 0.001:
			p.queue_free()
			_loops.erase(key)
			continue
		p.volume_db = linear_to_db(maxf(float(l[3]) * Audio._sfx_vol, 0.0001))
		if not p.playing:
			p.play()


func hush() -> void:
	for key: String in _loops:
		(_loops[key][0] as Node).queue_free()
	_loops.clear()
	for p in _pool:
		p.stop()
