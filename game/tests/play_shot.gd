extends SceneTree
## Fly a scripted throw in the real play scene and take pictures on the way.
##   SCRIPT=tests/play_shot.gd tools/shot.sh out_prefix world x "t1,t2,..." [levels json] [skill]

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	await process_frame
	var game: Node = root.get_node("Game")
	game.can_save = false
	game.reset_to_defaults()
	if a.size() > 4 and a[4] != "":
		game.d.levels = JSON.parse_string(a[4])
	game.d.best = 120.0
	var play: Node = (load("res://scripts/play/play.gd") as GDScript).new()   # by path: the autoloads exist by now
	root.add_child(play)
	Stage.now = 20.0
	play.open(int(a[1]), float(a[2]))
	var times := a[3].split_floats(",")
	play.set_process(false)
	var t := 0.0
	var n := 0
	var thrown := false
	var pilot := Autopilot.new(float(a[5]) if a.size() > 5 else 0.9, 5)
	play.auto = pilot
	play.stage.front = 1e6
	while n < times.size():
		if not thrown and t >= 0.5:
			thrown = true
			play.throw(0.96, deg_to_rad(play.sweet))
		var draw: bool = t + 0.0001 >= times[n]
		play._process(1.0 / 30.0)
		play.stage.front = 1e6
		t += 1.0 / 30.0
		if draw:
			await process_frame
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n])
			print("shot %d t %.1f x %.1f y %.1f v %.1f mode %d" % [n, t, play.session.world_x(), play.session.m.y, play.session.m.speed(), play.mode])
			n += 1
	quit()
