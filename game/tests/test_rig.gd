extends SceneTree
## Cars, boats and trains: wheels on the road, bodies on their springs, drivers who keep their distance.

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/rig_run.gd") as GDScript).new()
	await r.go(self)
