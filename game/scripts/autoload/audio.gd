extends Node
## Sound. Short sounds from a pool of players, a few loops (wind, fire, surf) that follow the flight, and music in three
## layers that start together and are mixed by what is happening. Everything works, silently, if a file is missing.
## In the browser the page plays the music (game/web/shell.html): there it is unpacked without holding up the game.

const SFX := "res://assets/audio/sfx/%s.ogg"
const MUSIC := "res://assets/audio/music/%s_%s.ogg"
const LAYERS := ["base", "drive", "sky"]          ## always there, throwing and flying, high and boosted
const POOL := 18

var beat := Vector4.ZERO                          ## kick, snare, hats, place in the bar: for everything that dances
var tempo := {}                                   ## song -> [bpm, bars, beats in a bar], written by audio/compose.py
var song := ""
var _cache := {}
var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _loops := {}
var _music: Array[AudioStreamPlayer] = []
var _old: Array[AudioStreamPlayer] = []
var _mix := [0.0, 0.0, 0.0]
var _want := [1.0, 0.0, 0.0]
var _fade_in := 1.0
var _t0 := 0
var _duck := 0.0
var _last := {}                                   ## id -> time, so nothing machine-guns
var _music_vol := 0.75
var _sfx_vol := 0.9


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var lid := AudioEffectHardLimiter.new()          # a landing, a stamp and the full band at once may be too much
	lid.ceiling_db = -0.6
	lid.release = 0.12
	AudioServer.add_bus_effect(0, lid)
	for i in POOL:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_pool.append(p)
	var f := "res://assets/audio/tempo.json"
	if FileAccess.file_exists(f):
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
		if j is Dictionary:
			tempo = j
	Game.settings_changed.connect(_settings)
	_settings()


func _settings() -> void:
	_music_vol = float(Game.setting("music"))
	_sfx_vol = float(Game.setting("sfx"))


func _stream(path: String) -> AudioStream:
	if not _cache.has(path):
		_cache[path] = load(path) if ResourceLoader.exists(path) else null
	return _cache[path]


# --- short sounds ----------------------------------------------------------------------------------------------------

func sfx(id: String, vol := 1.0, pitch := 1.0, gap := 0.03) -> void:
	if _sfx_vol <= 0.001:
		return
	var now := Time.get_ticks_msec() * 0.001
	if now - float(_last.get(id, -9.0)) < gap:
		return
	_last[id] = now
	var s := _stream(SFX % id)
	if s == null:
		return
	var p: AudioStreamPlayer = null
	for i in POOL:
		var q := _pool[(_next + i) % POOL]
		if not q.playing:
			p = q
			_next = (_next + i + 1) % POOL
			break
	if p == null:
		p = _pool[_next]
		_next = (_next + 1) % POOL
	p.stream = s
	p.volume_db = linear_to_db(maxf(vol * _sfx_vol, 0.0001))
	p.pitch_scale = clampf(pitch, 0.2, 6.0)
	p.play()


## A note of the world's scale: coins climb it as the streak grows. Two octaves up it goes round and round at the top.
const PENTA := [0, 2, 4, 7, 9]
const KEYS := [0, -2, 3, 5, -4, 2, 0]

func note(id: String, step: int, vol := 1.0, world := 0) -> void:
	var s := step if step <= 10 else 6 + (step - 6) % 5
	var semi: int = KEYS[world % KEYS.size()] + PENTA[s % 5] + 12 * (s / 5)
	sfx(id, vol, pow(2.0, semi / 12.0), 0.02)


# --- loops ------------------------------------------------------------------------------------------------------------

## Keep a loop going at this loudness. Call every frame; it stops when it reaches zero.
func loop(id: String, vol: float, pitch := 1.0) -> void:
	var p: AudioStreamPlayer = _loops.get(id)
	if p == null:
		if vol <= 0.001:
			return
		var s := _stream(SFX % id)
		if s == null:
			return
		p = AudioStreamPlayer.new()
		p.stream = s
		p.volume_db = -80.0
		add_child(p)
		_loops[id] = p
	var v := vol * _sfx_vol
	if v > 0.001:
		if not p.playing:
			p.play()
		p.volume_db = linear_to_db(v)
		p.pitch_scale = clampf(pitch, 0.3, 3.0)
	elif p.playing:
		p.stop()


func stop_loops() -> void:
	for id: String in _loops:
		(_loops[id] as AudioStreamPlayer).stop()


# --- music --------------------------------------------------------------------------------------------------------------

func play_song(id: String, fade := 1.2) -> void:
	if id == song:
		return
	song = id
	if Parcels.page():
		Parcels.page().song(id, fade)
		_t0 = Time.get_ticks_usec()
		_fade_in = 1.0
		return
	for p in _old:
		p.queue_free()
	_old = _music
	_music = []
	_t0 = Time.get_ticks_usec()
	_fade_in = 0.0 if fade > 0.0 else 1.0
	for i in 3:
		var s := _stream(MUSIC % [id, LAYERS[i]])
		var p := AudioStreamPlayer.new()
		add_child(p)
		_music.append(p)
		p.volume_db = -60.0
		if s:
			p.stream = s
			p.play()


## How much of each layer to hear, 0..1.
func mix(base: float, drive: float, sky: float) -> void:
	_want = [base, drive, sky]


## Step back for a moment so a stamp or a fanfare can be heard.
func duck(amount := 0.6) -> void:
	_duck = maxf(_duck, amount)


func song_time() -> float:
	if Parcels.page():
		var t := float(Parcels.page().time())
		if t >= 0.0:
			return t
	return (Time.get_ticks_usec() - _t0) * 1e-6


func _process(dt: float) -> void:
	_duck = move_toward(_duck, 0.0, dt * 0.7)
	_fade_in = move_toward(_fade_in, 1.0, dt * 0.9)
	for i in 3:
		_mix[i] = lerpf(_mix[i], _want[i], 1.0 - exp(-dt * 2.4))
		if Parcels.page() == null and i < _music.size() and _music[i].stream:
			var v: float = _mix[i] * _music_vol * _fade_in * (1.0 - 0.7 * _duck)
			_music[i].volume_db = linear_to_db(maxf(v, 0.0001))
	if Parcels.page():
		var k := _music_vol * (1.0 - 0.7 * _duck)
		Parcels.page().mix(_mix[0] * k, _mix[1] * k, _mix[2] * k)
	for i in range(_old.size() - 1, -1, -1):
		_old[i].volume_db -= dt * 34.0
		if _old[i].volume_db < -55.0 or not _old[i].playing:
			_old[i].queue_free()
			_old.remove_at(i)
	# the beat, for tubes, speakers and pistons
	var t: Array = tempo.get(song, [100.0])
	var b := song_time() * float(t[0]) / 60.0
	var one := fmod(b, 1.0)
	var beats := float(t[2]) if t.size() > 2 else 4.0
	var bar := fmod(b, beats)
	var snare := fmod(bar - 1.0 + 4.0, 2.0) if beats != 3.0 else (bar - 1.0 if bar >= 1.0 else 9.0)     # a waltz: one, two, three
	beat = Vector4(exp(-one * 5.0), exp(-snare * 4.5), exp(-fmod(b * 2.0, 1.0) * 4.0), bar / beats)
