extends SceneTree
## Six pictures from every spot in NightAir.VIEWS, for what tin, glass and puddles mirror. Called by tools/night_around.py:
##   godot --path game --rendering-driver opengl3 -s tests/night_around.gd -- one /abs/folder

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/night_around_run.gd") as GDScript).new()
	await r.go(self)
