extends SceneTree
## Trees, lamps, boxes and buoys at the kerb: do they feel what happens next to them, and do they stand still again?

func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	await process_frame
	await load("res://tests/pavement_run.gd").new().run(self)
