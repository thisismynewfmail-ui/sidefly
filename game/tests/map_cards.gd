extends SceneTree
## Photographs the districts for the pop-up map: three cut-outs each, far, middle and near.
##   SCRIPT=tests/map_cards.gd tools/shot.sh <out_dir> <world> [world...]      then  python3 tools/map_cards.py <out_dir>

var _r: RefCounted


func _initialize() -> void:
	await process_frame
	_r = (load("res://tests/map_cards_run.gd") as GDScript).new()
	_r.go(self)
