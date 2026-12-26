class_name NightResults
extends Control
## The end of the shift: a board on chains with what there is to say about it.

signal done

var board: Hang
var go: Btn
var on := false
var _rows: Array = []
var _t := 0.0
var _grade := ""


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	board = Hang.new()
	board.size = Vector2(900, 690)
	add_child(board)
	var page := _Page.new()
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.size = board.size
	page.owner_ = self
	board.add_child(page)
	go = Btn.make("Good night", Vector2(400, 104), Pal.RED, "check", 50)
	go.position = Vector2(250, 556)
	go.pressed.connect(func() -> void:
		if on:
			on = false
			board.leave()
			done.emit())
	board.add_child(go)


func open(rows: Array, grade: String) -> void:
	_rows = rows
	_grade = grade
	_t = 0.0
	on = true
	board.come(1.0)
	go.grab_focus.call_deferred()


func _process(dt: float) -> void:
	if board.visible:
		_t += dt
		board.home = Vector2((size.x - board.size.x) * 0.5, maxf(30.0, (size.y - board.size.y) * 0.45))


class _Page extends Control:
	var owner_: NightResults

	func _process(_dt: float) -> void:
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var ink := Color("2a1a10")
		Ui.say(self, Ui.BIG, "Delivered", Vector2(size.x * 0.5, 84), 84, ink, 0.5, 0, Color.BLACK, Vector2(0, 3), Color(1, 0.9, 0.7, 0.35))
		Ui.say(self, Ui.HAND, "The night post thanks you. That was all we had for tonight.", Vector2(size.x * 0.5, 150), 34, Color(ink, 0.85), 0.5)
		var y := 224.0
		for i in owner_._rows.size():
			var u := clampf((owner_._t - 0.5 - 0.22 * i) * 3.0, 0.0, 1.0)
			var row: Array = owner_._rows[i]
			Ui.say(self, Ui.BOLD, row[0], Vector2(130, y), 42, Color(ink, u))
			Ui.say(self, Ui.BIG, row[1], Vector2(size.x - 130, y), 48, Color(ink, u), 1.0)
			draw_dashed_line(Vector2(140 + Ui.width(Ui.BOLD, row[0], 42), y + 12), Vector2(size.x - 150 - Ui.width(Ui.BIG, row[1], 48), y + 12), Color(ink, 0.4 * u), 3.0, 8.0)
			y += 66.0
		var k := owner_._t - 0.9 - 0.22 * owner_._rows.size()
		if owner_._grade != "" and k > 0.0:
			var v := clampf(k / 0.16, 0.0, 1.0)
			draw_set_transform(Vector2(size.x - 190, 470), -0.20, Vector2.ONE * lerpf(2.4, 1.0, v * v))
			var c := Color(Color("c8281e"), minf(v * 1.4, 0.92))
			var w := Ui.width(Ui.BIG, owner_._grade, 54) + 60.0
			draw_rect(Rect2(-w * 0.5, -46, w, 92), c, false, 7.0)
			Ui.say(self, Ui.BIG, owner_._grade, Vector2.ZERO, 54, c, 0.5)
			draw_set_transform(Vector2.ZERO)
