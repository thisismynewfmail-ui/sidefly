extends SceneTree
## The night shift: can the first stage be played through?
## flags: --fixed-fps 30

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/test_night_run.gd") as GDScript).new()
	await r.go(self, "one")
	quit(1 if r.failed else 0)
