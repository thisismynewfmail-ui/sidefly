class_name Curtain
extends CanvasLayer
## Between scenes the box closes and opens again: two flaps, a strip of tape. On tall screens it stands upright: one flap above
## the other, or the labels would be cut in half.

var busy := false
var _way: _Way
var _l: TextureRect
var _r: TextureRect
var _tape: TextureRect
var _dim: ColorRect
var _p := 0.0                       ## 0 open, 1 shut
var _tp := 0.0


func _init() -> void:
	layer = 90
	_dim = ColorRect.new()
	_dim.color = Color(0.03, 0.02, 0.07, 0.0)
	_dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_dim)
	for i in 2:
		var t := TextureRect.new()
		t.texture = Ui.tex("flap_l" if i == 0 else "flap_r")
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(t)
		if i == 0: _l = t
		else: _r = t
	_tape = TextureRect.new()
	_tape.texture = Ui.tex("tape")
	_tape.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_tape.stretch_mode = TextureRect.STRETCH_SCALE
	_tape.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_tape)
	_way = _Way.new()
	_way.visible = false
	add_child(_way)
	_place()


func _ready() -> void:
	_place()


func _place() -> void:
	visible = _p > 0.001
	if not visible or not is_inside_tree():
		return
	var s := get_viewport().get_visible_rect().size
	var tall := s.x < s.y * 0.8
	var half := (s.y if tall else s.x) * 0.5
	for i in 2:
		var t: TextureRect = _l if i == 0 else _r
		var at := -(1.0 - _p) * (half + 60.0) if i == 0 else half - 1.0 + (1.0 - _p) * (half + 60.0)
		t.size = Vector2(s.x + 40.0, half + 2.0) if tall else Vector2(half + 2.0, s.y + 40.0)
		t.position = Vector2(-20.0, at) if tall else Vector2(at, -20.0)
		t.modulate = Color(1, 1, 1).darkened(0.10 if i == 0 else 0.0)
	_dim.color.a = 0.75 * _p
	_tape.visible = _tp > 0.0
	_tape.size = Vector2((s.x + 80.0) * _tp, 150.0) if tall else Vector2(150.0, (s.y + 80.0) * _tp)
	_tape.position = Vector2(-40.0, half - 75.0) if tall else Vector2(half - 75.0, -40.0)


## Shut the box, do what has to be done in the dark, open it. Returns when it is open wide enough to click through.
func swap(what: Callable, tape := true) -> void:
	if busy:
		what.call()
		return
	busy = true
	Audio.sfx("fold", 0.6)
	await _move(1.0, 0.24 * (1.0 - _p), Tween.TRANS_QUAD, Tween.EASE_IN)
	Audio.sfx("stamp", 0.25, 0.7)
	if tape:
		var tw := create_tween()
		tw.tween_method(_set_t, 0.0, 1.0, 0.10)
		await tw.finished
	await what.call()
	await get_tree().process_frame
	await get_tree().process_frame
	_set_t(0.0)
	if tape:
		Audio.sfx("peel", 0.6)
	await _open(0.30)


## When something takes its time: the letter flies along a strip of tape towards the Moon, 0..1. Below zero: nothing to wait for.
func way(share: float, text := "") -> void:
	_way.only = false
	if share < 0.0:
		_way.visible = false
		return
	if not _way.visible:
		_way.shown = share
		_way.t = 0.0
		_way.visible = true
	_way.share = share
	_way.words = text


## The same strip with nothing on it but words, and the Moon.
func note(text: String) -> void:
	way(1.0, text)
	_way.only = true


func shut() -> void:
	_set_p(1.0)


## Shut it, put the tape on and leave it like that.
func seal() -> void:
	busy = true
	Audio.sfx("fold", 0.6)
	await _move(1.0, 0.26 * (1.0 - _p), Tween.TRANS_QUAD, Tween.EASE_IN)
	Audio.sfx("stamp", 0.4, 0.62)
	var tw := create_tween()
	tw.tween_method(_set_t, 0.0, 1.0, 0.14)
	await tw.finished


func open() -> void:
	busy = true
	_set_t(0.0)
	Audio.sfx("peel", 0.5)
	await _open(0.45)


var _tw: Tween

func _move(to: float, secs: float, trans: Tween.TransitionType, easing: Tween.EaseType) -> void:
	if _tw:
		_tw.kill()
	_tw = create_tween()
	_tw.tween_method(_set_p, _p, to, maxf(secs, 0.01)).set_trans(trans).set_ease(easing)
	await _tw.finished


func _open(secs: float) -> void:
	_move(0.0, secs, Tween.TRANS_CUBIC, Tween.EASE_OUT)
	while _p > 0.30:                          # what is behind can already be clicked; a new swap may start any time
		await get_tree().process_frame
	busy = false


func _set_p(v: float) -> void:
	_p = v
	_place()


func _set_t(v: float) -> void:
	_tp = v
	_place()


## The same strip as on the page that loads the browser version (game/web/shell.html).
class _Way extends Control:
	const LINES := ["finding the scissors", "cutting out the streets", "folding the wings", "plugging in the neon", "hanging up the Moon", "asking for a little wind"]

	var share := 0.0
	var shown := 0.0
	var words := ""
	var only := false                 ## nobody is on the way: just the words
	var t := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func _process(dt: float) -> void:
		if visible:
			t += dt
			shown = lerpf(shown, share, 1.0 - exp(-minf(dt, 0.4) * 5.0))
			queue_redraw()

	func _draw() -> void:
		var px := maxf(get_window().size.y / size.y, 0.1)          # as large as on the page: measured in points of the screen
		var h := 104.0
		var k := clampf(get_window().size.y * 0.11, 74.0, 104.0) / px / h
		var w := minf(size.x * 0.78, 980.0 / px) / k
		var a := clampf(t * 5.0, 0.0, 1.0)
		modulate.a = a
		var mid := size * Vector2(0.5, 0.745 if size.x < size.y * 0.8 else 0.54)
		draw_set_transform(mid, -0.014, Vector2.ONE * k * lerpf(1.06, 1.0, a))
		var r := Rect2(-w * 0.5, -h * 0.5, w, h)
		Ui.shadow(self, r, Vector2(0, 8), 0.35, 0.5)
		var pts := PackedVector2Array()
		var cols := PackedColorArray()
		for side in 2:                                        # torn off the roll at both ends
			for i in 9:
				var f := i / 8.0 if side == 0 else 1.0 - i / 8.0
				var x := (w - 8.0 * (i % 2) if side == 0 else 8.0 * (i % 2))
				pts.append(r.position + Vector2(x, h * f))
				cols.append(Color("fffdf6").lerp(Color("f1e9d6"), f))
		draw_polygon(pts, cols)
		var from := r.position + Vector2(w * 0.07, h * 0.40)
		var to := r.position + Vector2(w * 0.88, h * 0.40)
		var at := from.lerp(to, 0.88 * clampf(shown, 0.0, 1.0))
		if not only:
			draw_dashed_line(from, to, Color(Pal.BLUE, 0.30), 4.0, 11.0)
			if at.x - from.x > 12.0:
				draw_dashed_line(from, at, Pal.BLUE, 4.0, 11.0)
		Ui.pic(self, "moon", r.position + Vector2(w - w * 0.024 - 48.0, h * (0.42 if not only else 0.5)), 96.0)
		if only:
			var lines := words.split("! ") if w < 640.0 else PackedStringArray([words])      # on a narrow strip one below the other
			if lines.size() > 1:
				lines[0] += "!"
			for i in lines.size():
				var fs_ := 44.0 * k / (1.0 if lines.size() == 1 else 1.12)
				fs_ *= minf(1.0, (w - 150.0) * k / Ui.width(Ui.HAND, lines[i], int(fs_)))
				draw_set_transform(mid + Vector2(-50.0, (i - (lines.size() - 1) * 0.5) * 42.0).rotated(-0.014) * k, -0.014, Vector2.ONE)
				Ui.say(self, Ui.HAND, lines[i], Vector2.ZERO, int(fs_), Pal.INK, 0.5)
			return
		Ui.pic(self, "plane_letter", at + Vector2(-10.0, 3.5 * sin(t * 4.2)), 92.0)
		var line := words if words != "" else String(LINES[mini(floori(shown * LINES.size()), LINES.size() - 1)])
		# written without stretching, so it stays crisp; beside the Moon, not under it
		var fs := int(28.0 * k)
		var room := (w - 116.0) * k
		var tw := Ui.width(Ui.HAND, line, fs)
		if tw > room - 30.0 * k:
			fs = int(fs * (room - 30.0 * k) / tw)
		draw_set_transform(mid + Vector2((-58.0 if w < 700.0 else 0.0) * k, (h * 0.5 - 21.0) * k).rotated(-0.014), -0.014, Vector2.ONE)
		Ui.say(self, Ui.HAND, line, Vector2.ZERO, fs, Pal.INK, 0.5)
