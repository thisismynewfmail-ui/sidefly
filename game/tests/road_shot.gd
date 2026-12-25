extends SceneTree
## The street after a while of driving:  SCRIPT=tests/road_shot.gd tools/shot.sh /abs/out <world> x,y,dist seconds pictures [gap]
## LANE=1 follows a car, FRONT=1 leaves out trees and lamps, so nothing stands in the way.

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/road_shot_run.gd") as GDScript).new()
	await r.go(self)
