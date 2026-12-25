extends RefCounted
## The body of shot.gd: loaded late, because the scripts it names need the autoloads.

func go(tree: SceneTree) -> void:
	var a := OS.get_cmdline_user_args()
	var world := int(a[1])
	var first := a[2].split_floats(",")
	var stage := Stage.new()
	tree.root.add_child(stage)
	stage.setup(world, first[0])
	var marks: Node3D = null
	if not OS.has_environment("BARE"):
		marks = Landmarks.new()
		var fx: Node3D = Fx.new()
		stage.add_child(fx)
		stage.add_child(marks)
		marks.setup(stage, LevelGen.new(world, stage.look.get("marks", [])), fx)
		if OS.has_environment("TRAIN"):                       # the 4:15 left so many seconds ago
			var ses := FlightSession.new(marks.gen, PlaneStats.build({}, []))
			marks.session = ses
			for sp: Dictionary in marks.gen.specials:
				if sp.kind == &"train":
					sp["t0"] = 0.0
			ses.idle(float(OS.get_environment("TRAIN")))
	await tree.process_frame
	var n := 0
	Stage.now = float(OS.get_environment("AT")) if OS.has_environment("AT") else 20.0
	for s in a.slice(2):
		var p := s.split_floats(",")
		stage.plane_at = Vector2(p[0] - p[2] * 0.12, p[1])
		var frames := int(OS.get_environment("FRAMES")) if OS.has_environment("FRAMES") else 3
		for i in frames:
			RenderingServer.render_loop_enabled = i < 1 or i > frames - 3      # drawing is what takes the time
			stage.show_view(p[0], p[1], p[2], 0.05, p[3] if p.size() > 3 else 0.0)
			stage.front = 1e6
			stage.apply_zone(clampf(p[0] / stage.length, 0.0, 1.0))
			if marks and marks.session and OS.has_environment("TRAIN"):
				marks.session.idle(0.05)
				for sp: Dictionary in marks.gen.specials:
					if sp.kind == &"train" and absf(float(sp.x) - p[0]) < 500.0 and OS.has_environment("FOLLOW"):
						p[0] = float(sp.x) - 3.0 + float(sp.go)
			if marks:
				marks.show_view(p[0], p[2] * Stage.HALF * stage.aspect, 0.05)
			await tree.process_frame
		await RenderingServer.frame_post_draw
		tree.root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n])
		n += 1
	print("SHOTS ", n, " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	tree.quit()
