extends SceneTree
## Pictures of the screens that stand on their own:  SCRIPT=tests/screen_shot.gd tools/shot.sh <prefix> <screen> t[,t...] [json for the save]
## screen: map, gate, browse, shop

func _initialize() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	var game: Node = root.get_node("Game")
	game.can_save = false
	game.reset_to_defaults()
	if a.size() > 3:
		var j: Dictionary = JSON.parse_string(a[3])
		for k: String in j:
			if j[k] is Dictionary: game.d[k].merge(j[k], true)
			else: game.d[k] = j[k]
		game.d.unlocked = int(game.d.unlocked)
		game.d.world = int(game.d.world)
		game.d.coins = int(game.d.coins)
	_runner = (load("res://tests/screen_shot_run.gd") as GDScript).new()
	_runner.run(self, a, game)

var _runner: RefCounted                       ## held here, or it is gone at its first await
