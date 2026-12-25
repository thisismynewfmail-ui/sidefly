extends SceneTree
## Look at a world, residents included:  tools/shot.sh out_prefix world x,y,dist[,tilt] ...
## BARE=1 leaves out the residents, FRAMES=n lets n frames of 50 ms pass before each picture, AT=20 sets the clock.

var _r: RefCounted


func _initialize() -> void:
	await process_frame
	_r = (load("res://tests/shot_run.gd") as GDScript).new()
	_r.go(self)
