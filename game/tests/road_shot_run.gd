extends RefCounted
## The body of road_shot.gd: loaded late, because the scripts it names need the autoloads.

func go(tree: SceneTree) -> void:
	var a := OS.get_cmdline_user_args()
	var p := a[2].split_floats(",")
	var stage := Stage.new()
	tree.root.add_child(stage)
	stage.setup(int(a[1]), p[0])
	var fx := Fx.new()
	stage.add_child(fx)
	stage.traffic.fx = fx
	if OS.has_environment("FRONT"):
		for l in stage.city.lanes:
			if l.kind == "props":
				l.d = l.d.duplicate()
				l.d["start"] = 1e9
	Stage.now = 20.0
	var x := p[0]
	var follow := int(OS.get_environment("LANE")) if OS.has_environment("LANE") else -1
	stage.front = 1e6
	var step := func(dt: float) -> void:
		stage.beat = Vector4(pow(maxf(0.0, cos(Stage.now * TAU * 1.9)), 5.0), 0, 0, fposmod(Stage.now * 1.9 / 4.0, 1.0))
		if follow >= 0:
			var l: Traffic.Lane = stage.traffic.lanes[mini(follow, stage.traffic.lanes.size() - 1)]
			var u: Traffic.Unit = l.units[int(OS.get_environment("CAR")) % l.units.size() if OS.has_environment("CAR") else 0]
			x = u.x - l.dir * u.long * 0.5
		stage.plane_at = Vector2(x - 6.0, stage.terrain.height(x) + 9.0)
		stage.show_view(x, stage.terrain.height(x) + p[1], p[2], dt, p[3] if p.size() > 3 else 0.0)
		stage.front = 1e6
		stage.apply_zone(clampf(x / stage.length, 0.0, 1.0))
	stage.show_view(x, p[1], p[2], 1.0 / 30.0)                 # everybody finds their place near here first
	for i in int(float(a[3]) * 30.0):
		step.call(1.0 / 30.0)
	var gap := float(a[5]) if a.size() > 5 else 0.4
	for n in int(a[4]):
		for i in maxi(1, int(gap * 60.0)):
			step.call(1.0 / 60.0)
		await tree.process_frame
		await tree.process_frame
		await RenderingServer.frame_post_draw
		tree.root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n])
	print("SHOTS ", a[4], " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	tree.quit()
