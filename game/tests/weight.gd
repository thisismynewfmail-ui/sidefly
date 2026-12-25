extends SceneTree
## How much one frame asks of the graphics card, along a district:   SCRIPT=tests/weight.gd tools/shot.sh - <world> [x,dist ...]

func _initialize() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	var game: Node = root.get_node("Game")
	game.can_save = false
	game.reset_to_defaults()
	var P: GDScript = load("res://scripts/play/play.gd")
	var play: Node3D = P.new()
	root.add_child(play)
	await process_frame
	var w := int(a[1])
	var spots := a.slice(2) if a.size() > 2 else PackedStringArray(["200,45", "500,60", "800,90", "600,132"])
	for s in spots:
		var q := s.split_floats(",")
		play.open(w, q[0])
		play.focus = Vector4(q[0] + 10.0, 14.0 + (q[1] - 45.0) * 0.2, q[1], 0.0)
		play.focus_rate = 50.0
		for i in 12: await process_frame
		await RenderingServer.frame_post_draw
		print("x %5.0f dist %4.0f   draws %4d   triangles %8d   video memory %4.0f MB" % [q[0], q[1], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0])
	quit()
