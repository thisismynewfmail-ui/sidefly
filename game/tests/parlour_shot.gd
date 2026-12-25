extends SceneTree
## Pictures of Madame Crease at work, without the interface.
##   SCRIPT=tests/parlour_shot.gd tools/shot.sh out_prefix enter|corner|feed|spell|flaps|open|lay|bring|fold|tear|mend|seven [folds] x "t1,t2,..."

var run: RefCounted


func _initialize() -> void:
	await process_frame                      # the autoloads exist from here on
	run = (load("res://tests/parlour_shot_run.gd") as GDScript).new()
	run.go(self)
