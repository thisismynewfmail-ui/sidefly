extends SceneTree
## Look at the plane, close up:  godot --path game -s tests/plane_shot.gd -- out.png

func _initialize() -> void:
	var out := OS.get_cmdline_user_args()[0]
	var stage := Stage.new()
	root.add_child(stage)
	stage.setup(0)
	await process_frame
	var papers := ["letter", "homework", "news", "washi", "letter", "letter", "stars", "gift", "foil"]
	var folds := [0.0, 0.2, 0.45, 0.62, 0.85]
	for i in 5:
		var p := PlaneView.new()
		stage.add_child(p)
		p.set_paper("letter")
		p.still(PI / 2.0)
		p.inner.rotation = Vector3(0.0, 0.0, 0.0)
		p.body.rotation = Vector3(0.45, 0.0, PI / 2)
		p.inner.rotation = Vector3(PI / 2, 0, 0)
		p.fold(folds[i])
		p.position = Vector3(153.0 + i * 1.9, 8.1, 0)
	for i in 9:
		var p := PlaneView.new()
		stage.add_child(p)
		p.set_paper(papers[i])
		p.set_levels({"steer": 1 if i == 4 else 0, "wings": 3 if i == 5 else 0})
		p.still([0.0, 0.35, -0.4, 0.1, 0.0, 0.0, 0.0, 2.9, 0.2][i])
		if i == 4:
			p.mat.set_shader_parameter("elevon", 0.5)
		p.position = Vector3(152.4 + (i % 5) * 2.45, 5.3 - 1.5 * (i / 5), 0.5)
	for i in 3:
		stage.show_view(157.0, 6.2, 14.5, 0.3)
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out)
	quit()
