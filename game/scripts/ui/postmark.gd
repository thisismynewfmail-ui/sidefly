class_name Postmark
extends Control
## Another district crossed: the biggest rubber stamp in the post office comes down on the whole picture.

const HIT := 0.16                          ## seconds in the air
var play: Play
var t := -1.0
var place := ""                            ## round the top
var line := ""                             ## under DELIVERED
var word := "Delivered"
var _hit := false
var _base := Transform2D.IDENTITY


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/ink.gdshader")
	material = m


func come(from: String, under: String) -> void:
	place = from.to_upper()
	line = under
	t = -0.25
	_hit = false
	visible = true


func gone() -> void:
	if t >= 0.0:
		t = maxf(t, 2.0)


func _process(dt: float) -> void:
	if not visible:
		return
	t += dt
	if t >= HIT and not _hit:
		_hit = true
		Audio.sfx("stamp", 1.0, 0.62)
		if play:
			play.stage.shake(1.0)
	if t > 2.35:
		visible = false
	queue_redraw()


func _draw() -> void:
	if t < 0.0:
		return
	var tall := size.x < size.y
	var c := Vector2(size.x * (0.5 if tall else 0.42), size.y * (0.36 if tall else 0.42))
	var R := minf(size.y * 0.30, size.x * 0.34)
	var k := t / HIT
	var s := lerpf(2.3, 1.0, k * k) if k < 1.0 else 1.0 + 0.045 * exp(-(t - HIT) * 9.0) * cos((t - HIT) * 34.0)
	var a := clampf(k * 1.4, 0.0, 1.0) * (1.0 - smoothstep(2.0, 2.35, t))
	(material as ShaderMaterial).set_shader_parameter("at", get_global_transform_with_canvas() * c)
	for dark: bool in [true, false]:                              # a dark print under the light one: readable on any street
		_base = Transform2D(-0.17, Vector2.ONE * s, 0.0, c + (Vector2(3, 6) if dark else Vector2.ZERO))
		draw_set_transform_matrix(_base)
		_ring(R, Color(0.06, 0.03, 0.14, 0.62 * a) if dark else Color(1.0, 0.955, 0.85, a), 5.0 if dark else 0.0)
	draw_set_transform_matrix(Transform2D.IDENTITY)


func _ring(R: float, ink: Color, fat: float) -> void:
	draw_arc(Vector2.ZERO, R, 0.0, TAU, 96, ink, R * 0.040 + fat, true)
	draw_arc(Vector2.ZERO, R * 0.90, 0.0, TAU, 96, ink, R * 0.012 + fat, true)
	_round_text(place, R * 0.765, int(R * 0.155), ink, true, fat)
	_round_text("PAR AVION", R * 0.765, int(R * 0.130), ink, false, fat)
	for x: float in [-1.0, 1.0]:
		_star(Vector2(x * R * 0.765, 0.0), R * 0.055 + fat * 0.4, ink)
	var fs := int(R * 0.46)
	var band := fs * 0.62
	# the word breaks out of the ring on both sides, between two rules
	var w := Ui.width(Ui.BIG, word, fs)
	for y: float in [-1.0, 1.0]:
		draw_line(Vector2(-w * 0.5 - R * 0.10, y * band), Vector2(w * 0.5 + R * 0.10, y * band), ink, R * 0.022 + fat, true)
	Ui.say(self, Ui.BIG, word, Vector2(0, 0), fs, ink, 0.5, int(fat * 2.0), ink)
	if line != "":
		Ui.say(self, Ui.BOLD, line, Vector2(0, band + R * 0.13), int(R * 0.125), ink, 0.5, int(fat * 1.6), ink)
	# the wavy lines that cancel a stamp
	for i in 5:
		var p := PackedVector2Array()
		for j in 41:
			var u := j / 40.0
			p.append(Vector2(R * (1.10 + u * 1.15), (i - 2) * R * 0.17 + sin(u * TAU * 2.5) * R * 0.045))
		if size.x > size.y:
			draw_polyline(p, ink, R * 0.026 + fat, true)


func _round_text(s: String, r: float, fs: int, ink: Color, top: bool, fat: float) -> void:
	var gap := fs * 0.13
	var total := 0.0
	for ch in s:
		total += Ui.width(Ui.BOLD, ch, fs) + gap
	total -= gap
	var x := -total * 0.5
	for ch in s:
		var w := Ui.width(Ui.BOLD, ch, fs)
		var an := (x + w * 0.5) / r
		var dir := Vector2(sin(an), -cos(an)) if top else Vector2(sin(an), cos(an))
		draw_set_transform_matrix(_base * Transform2D(an if top else -an, dir * r))
		Ui.say(self, Ui.BOLD, ch, Vector2.ZERO, fs, ink, 0.5, int(fat * 1.6), ink)
		x += w + gap
	draw_set_transform_matrix(_base)


func _star(at: Vector2, r: float, ink: Color) -> void:
	var p := PackedVector2Array()
	for i in 10:
		p.append(at + Vector2.from_angle(-PI * 0.5 + PI * i / 5.0) * r * (1.0 if i % 2 == 0 else 0.45))
	draw_colored_polygon(p, ink)
