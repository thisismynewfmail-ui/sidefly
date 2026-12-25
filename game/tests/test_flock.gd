extends SceneTree
## Cranes that follow the letter: over every hill, through every loop, down to the landing, and never through the ground.

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/flock_run.gd") as GDScript).new()
	await r.go(self)
