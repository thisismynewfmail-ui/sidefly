extends SceneTree
## Look at a world:  godot --path game -s tests/shot.gd -- out_prefix world x,y,dist [x,y,dist ...]

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var stage := Stage.new()
	root.add_child(stage)
	stage.setup(int(a[1]))
	await process_frame
	var shots := a.slice(2)
	var n := 0
	for s in shots:
		var p := s.split_floats(",")
		for i in 3:
			stage.show_view(p[0], p[1], p[2], 0.3)
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n])
		n += 1
	print("SHOTS ", n, " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	quit()
