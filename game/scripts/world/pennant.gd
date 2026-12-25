class_name Pennant
extends Node3D
## A cocktail stick with a flag on it.

var flag: Node3D
var label: Label3D
var small: Label3D
var _beaten := false
var _pop := 0.0


func _init() -> void:
	if ItemKit.has("it_flag"):
		flag = ItemKit.node("it_flag")
		add_child(flag)
	label = Label3D.new()
	label.font = preload("res://assets/fonts/Shrikhand-Regular.ttf")
	label.font_size = 128
	label.pixel_size = 0.0088
	label.modulate = Pal.PAPER
	label.outline_size = 0
	label.position = Vector3(2.05, 6.72, 0.30)
	label.render_priority = 14
	add_child(label)
	small = Label3D.new()
	small.font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
	small.font_size = 64
	small.pixel_size = 0.0088
	small.modulate = Color(1, 1, 1, 0.9)
	small.outline_size = 0
	small.position = Vector3(2.05, 7.55, 0.30)
	small.render_priority = 14
	add_child(small)


func show_best(m: float, beaten: bool) -> void:
	label.text = "%d m" % int(m)
	small.text = "YOUR BEST" if not beaten else "BEATEN!"
	if beaten and not _beaten:
		_pop = 1.0
	_beaten = beaten
	_pop = move_toward(_pop, 0.0, 0.03)
	rotation.z = 0.03 * sin(Stage.now * 1.8) + 0.35 * _pop * sin(_pop * 20.0)
	scale = Vector3.ONE * (1.0 + 0.25 * _pop)
