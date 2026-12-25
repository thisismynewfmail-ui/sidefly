extends SceneTree
## Plays the whole game from a script, with real input events, and takes pictures on the way:
##   FIXED=30 SCRIPT=tests/story.gd tools/shot.sh <prefix> '<json for the save>' '<json: [[what, args...], ...]>'
## The steps run one after the other; see story_run.gd for what they can be.

var _runner: RefCounted


func _initialize() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	var game: Node = root.get_node("Game")
	game.can_save = false
	game.reset_to_defaults()
	game.d.set.quality = "high"
	var j: Dictionary = {} if a[1] == "" else JSON.parse_string(a[1])
	for k: String in j:
		if j[k] is Dictionary: game.d[k].merge(j[k], true)
		else: game.d[k] = j[k]
	for k: String in ["unlocked", "world", "coins", "round", "throws_total"]:
		game.d[k] = int(game.d[k])
	for k: String in ["throws", "class", "crossed", "letters", "cranes"]:
		game.d[k] = (game.d[k] as Array).map(func(v: Variant) -> int: return int(v))
	game.fresh = game.d.throws_total == 0
	game.settle()
	_runner = (load("res://tests/story_run.gd") as GDScript).new()
	_runner.run(self, a[0], JSON.parse_string(a[2]))
