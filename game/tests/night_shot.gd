extends SceneTree
## Pictures of the night shift from anywhere:
##   SCRIPT=tests/night_shot.gd tools/shot.sh /abs/out <one|two> "x,y,z,yaw,pitch[,fov]" ...
## Metres and yaw as in art/night_plan.py (x east, y north, z up; 0 looks north, 90 west). z is the height of the eye.

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/night_shot_run.gd") as GDScript).new()
	await r.go(self)
