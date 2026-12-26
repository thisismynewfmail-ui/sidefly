extends SceneTree
## Does the art of a place fit the plan?  godot --headless --path game -s tests/night_check.gd -- night_a
## Walks over every spot one can stand on and feels about: is the floor where the plan says, do the walls one sees stand where one
## bumps into them, is there a hole, does something hang in the way.

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/night_check_run.gd") as GDScript).new()
	await r.go(self)
