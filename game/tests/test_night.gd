extends SceneTree
## The night shift: does a staple hit exactly what one sees, do the hands keep time, does one get up again?
## flags: --fixed-fps 30

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/test_night_run.gd") as GDScript).new()
	await r.go(self, "rules")
	quit(1 if r.failed else 0)
