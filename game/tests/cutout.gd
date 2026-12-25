extends SceneTree
## Cuts one resident of a district out of its street, for the stamps in the logbook.
##   SCRIPT=tests/cutout.gd tools/shot.sh <out_dir> <picture> <world> <kind> <height in metres> [dx] [middle height] [seconds] [x]
##   then  python3 tools/pack_icons.py <prefix>

func _initialize() -> void:
	await process_frame
	var r: RefCounted = load("res://tests/cutout_run.gd").new()
	set_meta("keep", r)
	r.go(self, OS.get_cmdline_user_args())
