extends RefCounted

func go(tree: SceneTree) -> void:
	var a := OS.get_cmdline_user_args()
	var place := NightPlace.new()
	tree.root.add_child(place)
	place.open(a[1])
	var air := NightAir.new()
	tree.root.add_child(air)
	air.setup(a[1])
	var things: Array[NightScenery] = []
	for id: String in NightPlace.SETS[a[1]]:
		var s := NightScenery.new()
		tree.root.add_child(s)
		if s.load_set(id + "_x"):
			things.append(s)
	var cam := Camera3D.new()
	cam.near = 0.05
	cam.far = 1600.0
	cam.environment = air.env
	tree.root.add_child(cam)
	cam.current = true
	for i in range(2, a.size()):
		var v := a[i].split_floats(",")
		cam.fov = v[5] if v.size() > 5 else 60.0
		cam.global_transform = Transform3D(Basis.from_euler(Vector3(deg_to_rad(v[4]), deg_to_rad(v[3]), 0)), Vector3(v[0], v[2], -v[1]))
		air.zone(place.area_of(cam.global_position - Vector3(0, 2.4, 0)), true)
		for k in 3:
			Stage.now += 0.7 if k == 0 else 0.016
			air.tick(0.3 if k == 0 else 0.016, cam)
			for s in things:
				s.eye = cam.global_position
				s.tick(0.4 if k == 0 else 0.016)
			NightSet.tell("look", cam.global_position)
			await tree.process_frame
		await RenderingServer.frame_post_draw
		tree.root.get_texture().get_image().save_png("%s_%d.png" % [a[0], i - 2])
	print("chunks %d, draws %d, tris %d" % [place.chunks.size(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	tree.quit()
