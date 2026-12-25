class_name Curtain
extends CanvasLayer
## Between scenes the box closes and opens again: two flaps, a strip of tape.

var busy := false
var _note: Label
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
	_note = Label.new()                        # a strip of paper for when it takes longer
	_note.add_theme_font_override("font", Ui.HAND)
	_note.add_theme_font_size_override("font_size", 40)
	_note.add_theme_color_override("font_color", Pal.INK)
	var s := StyleBoxTexture.new()
	s.texture = Ui.tex("paper")
	s.set_texture_margin_all(12.0)
	s.content_margin_left = 34.0
	s.content_margin_right = 34.0
	s.content_margin_top = 14.0
	s.content_margin_bottom = 16.0
	_note.add_theme_stylebox_override("normal", s)
	_note.rotation = -0.02
	_note.visible = false
	add_child(_note)
	_place()


func _ready() -> void:
	_place()


func _place() -> void:
	visible = _p > 0.001
	if not visible or not is_inside_tree():
		return
	var s := get_viewport().get_visible_rect().size
	var hw := s.x * 0.5
	for i in 2:
		var t: TextureRect = _l if i == 0 else _r
		t.size = Vector2(hw + 2.0, s.y + 40.0)
		t.position = Vector2(-(1.0 - _p) * (hw + 60.0) if i == 0 else hw - 1.0 + (1.0 - _p) * (hw + 60.0), -20.0)
		t.modulate = Color(1, 1, 1).darkened(0.10 if i == 0 else 0.0)
	_dim.color.a = 0.75 * _p
	_tape.visible = _tp > 0.0
	_tape.size = Vector2(150.0, (s.y + 80.0) * _tp)
	_tape.position = Vector2(hw - 75.0, -40.0)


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


## What is taking so long. Empty: nothing.
func note(text: String) -> void:
	_note.visible = text != ""
	if text == "" or text == _note.text:
		return
	_note.text = text
	_note.reset_size()
	_note.position = (get_viewport().get_visible_rect().size * Vector2(0.5, 0.54) - _note.size * 0.5).round()


func shut() -> void:
	_set_p(1.0)


func open() -> void:
	busy = true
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
