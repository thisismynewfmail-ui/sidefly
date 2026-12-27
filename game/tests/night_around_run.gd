extends RefCounted

const SIZE := 256                                        ## halved afterwards
## Where a side of the cube looks, and what is up there. Each is turned round like a mirror image afterwards: a cube is seen from inside.
const SIDES := [[Vector3.RIGHT, Vector3.UP], [Vector3.LEFT, Vector3.UP], [Vector3.UP, Vector3.FORWARD], [Vector3.DOWN, Vector3.BACK], [Vector3.BACK, Vector3.UP], [Vector3.FORWARD, Vector3.UP]]


func go(tree: SceneTree) -> void:
	var a := OS.get_cmdline_user_args()
	RenderingServer.viewport_set_disable_3d(tree.root.get_viewport_rid(), true)
	var place := NightPlace.new()
	tree.root.add_child(place)
	place.open(a[0])
	var air := NightAir.new()
	tree.root.add_child(air)
	air.setup(a[0])
	air._views.clear()
	var things: Array[NightScenery] = []
	for id: String in NightPlace.SETS[a[0]]:
		var s := NightScenery.new()
		tree.root.add_child(s)
		if s.load_set(id + "_x"):
			things.append(s)
	var vp := SubViewport.new()
	vp.size = Vector2i(SIZE, SIZE)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	tree.root.add_child(vp)
	var cam := Camera3D.new()
	cam.fov = 90.0
	cam.near = 0.05
	cam.far = 1600.0
	vp.add_child(cam)
	cam.current = true
	for id: String in NightAir.VIEWS[a[0]]:
		var p: Vector3 = NightAir.VIEWS[a[0]][id]
		var strip := Image.create_empty(SIZE * 6, SIZE, false, Image.FORMAT_RGB8)
		for i in 6:
			cam.global_transform = Transform3D(Basis.looking_at(SIDES[i][0], SIDES[i][1]), Vector3(p.x, p.z, -p.y))
			air.zone(place.area_of(cam.global_position - Vector3(0, 2.4, 0)), true)
			for k in 2:
				Stage.now += 0.7 if k == 0 else 0.016
				air.tick(0.3 if k == 0 else 0.016, cam)
				for s in things:
					s.eye = cam.global_position
					s.tick(0.4 if k == 0 else 0.016)
				NightSet.tell("look", cam.global_position)
				await tree.process_frame
			vp.render_target_update_mode = SubViewport.UPDATE_ONCE
			await RenderingServer.frame_post_draw
			var img := vp.get_texture().get_image()
			img.convert(Image.FORMAT_RGB8)
			img.flip_x()
			strip.blit_rect(img, Rect2i(0, 0, SIZE, SIZE), Vector2i(i * SIZE, 0))
		strip.save_png("%s/around_%s_%s.png" % [a[1], a[0], id])
		print("AROUND ", a[0], " ", id)
	tree.quit()
