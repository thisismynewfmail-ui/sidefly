extends SceneTree
## The street itself: every district opens, everything it names exists, neighbours differ, and the traffic
## neither jumps when the camera pulls back nor drives through itself.

var _r: RefCounted


func _initialize() -> void:
	await process_frame
	_r = (load("res://tests/city_run.gd") as GDScript).new()
	_r.go(self)
