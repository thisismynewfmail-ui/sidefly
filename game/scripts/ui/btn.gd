class_name Btn
extends Control
## A button is two pieces of board: a kraft block that shows its flutes, and a painted card on top. The card lifts under
## the pointer, sinks when you press, and jumps back. Stitches run around the one you are on.

signal pressed
signal hovered(on: bool)

var text := ""
var sub := ""                      ## small second line
var icon := ""                     ## glyph id
var pic := ""                      ## any other picture on the left
var col := Pal.RED
var ink := Pal.PAPER
var font: Font = Ui.BIG
var font_size := 40
var round_ := false
var gauge := -1.0                  ## 0..1: a ring that shows what is left; below 0: no ring
var parts := 1                     ## the ring in so many pieces
var eager := false                 ## acts when it is touched, not when it is let go
var enabled := true: set = set_enabled
var k := 0.75                      ## how fine the board is
var sound := "click"
var pull := 0.0                    ## 0..1: gently asks to be pressed
var hold := false                  ## stays down: for tabs and switches
var angle := 0.0                   ## stuck on a little crooked
var tip := ""                      ## what a round one is for, on a strip of tape above it

var _hover := 0.0
var _down := 0.0
var _v := 0.0
var _over := false
var _held := false
var _t := 0.0
var _flash := 0.0


static func make(p_text: String, p_size: Vector2, p_col := Pal.RED, p_icon := "", p_font_size := 40) -> Btn:
	var b := Btn.new()
	b.text = p_text
	b.custom_minimum_size = p_size
	b.size = p_size
	b.col = p_col
	b.icon = p_icon
	b.sound = "back" if p_icon in ["back", "close"] else "click"
	b.font_size = p_font_size
	return b


static func make_round(p_icon: String, d: float, p_col := Pal.BLUE) -> Btn:
	var b := Btn.new()
	b.icon = p_icon
	b.sound = "back" if p_icon in ["back", "close"] else "click"
	b.size = Vector2(d, d)
	b.custom_minimum_size = b.size
	b.col = p_col
	b.round_ = true
	return b


func _init() -> void:
	focus_mode = Control.FOCUS_ALL
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND


func _ready() -> void:
	mouse_entered.connect(func() -> void: _set_over(true))
	mouse_exited.connect(func() -> void: _set_over(false))
	focus_entered.connect(func() -> void: _set_over(true))
	focus_exited.connect(func() -> void: _set_over(false))
	_t = randf() * 10.0


func set_enabled(v: bool) -> void:
	enabled = v
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if v else Control.CURSOR_ARROW
	queue_redraw()


func _set_over(v: bool) -> void:
	if v == _over:
		return
	_over = v
	if v and enabled:
		Audio.sfx("hover", 0.35, randf_range(0.96, 1.06))
	if not v:
		_held = false
	hovered.emit(v)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.index > 0:                      # the first finger arrives as the mouse; this is the other thumb
			if e.pressed:
				_held = true
				push()
			else:
				_held = false
		accept_event()
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_held = true
			if eager:
				push()
		elif _held:
			_held = false
			if not eager and Rect2(Vector2(-12, -12), size + Vector2(24, 50)).has_point(e.position):
				push()
		accept_event()
	elif e.is_action_pressed("ui_accept") and not e.is_echo():
		push()
		accept_event()


## Press it, by hand or from the keyboard.
func push() -> void:
	if not is_visible_in_tree():
		return
	_v = 14.0
	_down = 1.0
	if not enabled:
		Audio.sfx("deny", 0.7)
		_flash = -1.0
		return
	_flash = 1.0
	if sound != "":
		Audio.sfx(sound, 0.8)
	pressed.emit()


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	_t += dt
	_hover = move_toward(_hover, 1.0 if _over and enabled else 0.0, dt * 7.0)
	var want := 1.0 if _held or hold else 0.0
	var h := minf(dt, 0.034) * 0.5
	for i in 2:
		_v += (want - _down) * 900.0 * h - _v * 26.0 * h
		_down = clampf(_down + _v * h, -0.35, 1.15)
	_flash = move_toward(_flash, 0.0, dt * 3.0)
	queue_redraw()


func _has_point(p: Vector2) -> bool:
	return Rect2(Vector2(-10, -14), size + Vector2(20, 14 + 30 * k)).has_point(p)


func _draw() -> void:
	var w := size.x
	var h := size.y
	var ask := pull * (0.5 + 0.5 * sin(_t * 5.0))
	var lift := (6.0 + 7.0 * _hover + 5.0 * ask) * k * (1.0 - _down) - 1.0
	var c := col if enabled else Color("8d8a92")
	var mid := Vector2(w, h) * 0.5
	var shake_x := sin(_t * 60.0) * 5.0 * maxf(-_flash, 0.0)
	draw_set_transform(mid + Vector2(shake_x, 0), angle + 0.012 * sin(_t * 9.0) * _hover, Vector2.ONE * (1.0 + 0.02 * _hover + 0.02 * ask))
	var r := Rect2(-mid, size)
	var base := "round_base" if round_ else "btn_base"
	var face := "round_face" if round_ else "btn_face"
	Ui.shadow(self, r, Vector2(8, 26) * k, 0.42, 0.62 * k + 0.1)
	if round_:
		_disc(base, r, Color.WHITE)
	else:
		Ui.nine(self, base, r, Color.WHITE, k)
	var f := r
	f.position.y -= lift
	var tint := c.lerp(Color.WHITE, 0.10 * _hover + 0.35 * maxf(_flash, 0.0))
	if round_:
		_disc(face, f, tint)
	else:
		Ui.nine(self, face, f, tint, k)
	if _hover > 0.01:
		var q := f.grow(-9.0 * k - 1.0)
		Ui.stitches(self, q, (q.size.y * 0.5 if round_ else 24.0 * k), Color(ink, 0.85 * _hover), _t * 26.0, 2.6, 11.0, 8.0)
	var y := f.position.y + h * 0.5
	var dark := Color(0.05, 0.03, 0.12, 0.45)
	if text == "":
		if icon != "":
			Ui.pic(self, "g_" + icon, Vector2(3, y + 4), minf(w, h) * 0.62, dark)
			Ui.pic(self, "g_" + icon, Vector2(0, y), minf(w, h) * 0.62, ink)
		elif pic != "":
			Ui.pic(self, pic, Vector2(3, y + 6), minf(w, h) * 0.66, dark)
			Ui.pic(self, pic, Vector2(0, y), minf(w, h) * 0.66, Color.WHITE if enabled else Color(0.75, 0.75, 0.8))
		if gauge >= 0.0:                                         # what is left of it, around the rim
			var rim := w * 0.5 - 13.0
			draw_arc(Vector2(0, y), rim, 0.0, TAU, 48, Color(0, 0, 0, 0.24), 9.0, true)
			for i in parts:
				var gap := 0.10 if parts > 1 else 0.0
				var from := TAU * (float(i) / parts - 0.25) + gap
				var to := TAU * (float(i + 1) / parts - 0.25) - gap
				var share := clampf(gauge * parts - i, 0.0, 1.0)
				if share > 0.01:
					draw_arc(Vector2(0, y), rim, from, lerpf(from, to, share), maxi(4, int(40.0 * share / parts)), Color("fff1c9"), 9.0, true)
	else:
		var tw := Ui.width(font, text, font_size)
		var iw := font_size * 1.25 if icon != "" or pic != "" else 0.0
		var x := -(tw + iw) * 0.5
		if iw > 0.0:
			var at := Vector2(x + iw * 0.36, y)
			if icon != "":
				Ui.pic(self, "g_" + icon, at + Vector2(2, 3), font_size * 1.15, dark)
				Ui.pic(self, "g_" + icon, at, font_size * 1.15, ink)
			else:
				Ui.pic(self, pic, at, font_size * 1.3)
		var ty := y - (font_size * 0.28 if sub != "" else 0.0)
		Ui.say(self, font, text, Vector2(x + iw, ty), font_size, ink if enabled else Color(ink, 0.75), 0.0, 0, Color.BLACK, Vector2(0, maxf(2.0, font_size * 0.07)), dark)
		if sub != "":
			Ui.say(self, Ui.TEXT, sub, Vector2(0, y + font_size * 0.56), int(maxf(font_size * 0.62, 24.0)), Color(ink, 0.88), 0.5)
	draw_set_transform(Vector2.ZERO)
	if tip != "" and _hover > 0.02:
		var tw := Ui.width(Ui.BOLD, tip, 32) + 44.0
		var q := Rect2(w * 0.5 - tw * 0.5, -66.0 - 6.0 * _hover, tw, 48.0)
		Ui.nine(self, "tape", q, Color(1, 1, 1, _hover), 1.0)
		Ui.say(self, Ui.BOLD, tip, q.get_center(), 32, Color(Pal.INK, _hover), 0.5)


func _disc(id: String, r: Rect2, c: Color) -> void:
	var t := Ui.tex(id)
	if t == null:
		draw_circle(r.get_center(), r.size.x * 0.5, c)
		return
	var f := Ui.info(id)
	var s := r.size.x / float(f[0])
	draw_texture_rect(t, Rect2(r.position - Vector2(f[2], f[2]) * s, Vector2(float(f[0]) + 2.0 * float(f[2]), float(f[1]) + 2.0 * float(f[2]) + float(f[3])) * s), false, c)
