extends SceneTree
## Looks for things that are stuck in the ground or stand in the way:  godot --headless --path game -s tests/clip.gd -- <world> [all]

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/clip_run.gd") as GDScript).new()
	await r.go(self)
