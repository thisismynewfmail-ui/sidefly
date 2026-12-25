extends SceneTree
## Look at a world:  godot --path game -s tests/shot.gd -- out_prefix world x,y,dist[,tilt] ...

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var stage := Stage.new()
	root.add_child(stage)
	stage.setup(int(a[1]))
	await process_frame
	var shots := a.slice(2)
	var n := 0
	Stage.now = 20.0
	for s in shots:
		var p := s.split_floats(",")
		stage.plane_at = Vector2(p[0] - p[2] * 0.12, p[1])
		for i in int(OS.get_environment("FRAMES")) if OS.has_environment("FRAMES") else 3:
			stage.show_view(p[0], p[1], p[2], 0.05, p[3] if p.size() > 3 else 0.0)
			stage.front = 1e6
			stage.apply_zone(clampf(p[0] / stage.length, 0.0, 1.0))
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n])
		n += 1
	print("SHOTS ", n, " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	quit()
