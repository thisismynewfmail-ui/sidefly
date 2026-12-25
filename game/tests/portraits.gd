extends SceneTree
## Pictures of residents, cut out, for stamps, tags and help cards.
##   SCRIPT=tests/portraits.gd tools/shot.sh <out_dir> <name> [name...]      then  python3 tools/pack_icons.py <names>

var _r: RefCounted


func _initialize() -> void:
	await process_frame
	_r = (load("res://tests/portraits_run.gd") as GDScript).new()
	_r.go(self, OS.get_cmdline_user_args())
