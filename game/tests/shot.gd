extends SceneTree
## Look at a world, residents included:  tools/shot.sh out_prefix world x,y,dist[,tilt] ...
## BARE=1 leaves out the residents, FRAMES=n lets n frames of 50 ms pass before each picture, AT=20 sets the clock.

func _initialize() -> void:
	await process_frame
	_run()


func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var world := int(a[1])
	var first := a[2].split_floats(",")
	var stage := Stage.new()
	root.add_child(stage)
	stage.setup(world, first[0])
	var marks: Node3D = null
	if not OS.has_environment("BARE"):
		marks = (load("res://scripts/world/landmarks.gd") as GDScript).new()
		var fx: Node3D = (load("res://scripts/play/fx.gd") as GDScript).new()
		stage.add_child(fx)
		stage.add_child(marks)
		marks.setup(stage, LevelGen.new(world), fx)
	await process_frame
	var n := 0
	Stage.now = float(OS.get_environment("AT")) if OS.has_environment("AT") else 20.0
	for s in a.slice(2):
		var p := s.split_floats(",")
		stage.plane_at = Vector2(p[0] - p[2] * 0.12, p[1])
		for i in int(OS.get_environment("FRAMES")) if OS.has_environment("FRAMES") else 3:
			stage.show_view(p[0], p[1], p[2], 0.05, p[3] if p.size() > 3 else 0.0)
			stage.front = 1e6
			stage.apply_zone(clampf(p[0] / stage.length, 0.0, 1.0))
			if marks:
				marks.show_view(p[0], p[2] * Stage.HALF * stage.aspect, 0.05)
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n])
		n += 1
	print("SHOTS ", n, " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	quit()
