extends SceneTree
## A picture of the plane in every paper, for the hangar, the map token and the flight display.
##   SCRIPT=tests/paper_shots.gd tools/shot.sh <out_dir> 0      then  python3 tools/pack_icons.py plane

func _initialize() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.size = Vector2i(400, 400)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var cam := Camera3D.new()
	cam.fov = 30.0
	cam.position = Vector3(0, 0, 5.2)
	vp.add_child(cam)
	cam.current = true
	var p := PlaneView.new()
	vp.add_child(p)
	var g := RenderingServer.global_shader_parameter_set
	g.call("g_time", 20.0)
	g.call("g_cam", Vector4(0, 0, 2.0, 5.2))
	g.call("g_key", Vector4(1.55, 1.35, 1.05, 1.5))
	g.call("g_sky", Vector4(0.22, 0.27, 0.42, 0.5))
	g.call("g_street", Vector4(0.20, 0.08, 0.14, 0.3))
	g.call("g_fog", Vector4(0, 0, 0, 0))
	g.call("g_fog2", Vector4(0, 0, 0, 10))
	g.call("g_fog_k", Vector4(1e5, 0.001, 1.0, 1e6))
	for q in Papers.LIST:
		p.set_paper(q.id)
		p.set_levels({})
		p.fold(1.0)
		p.still(0.34)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png("%s/plane_%s.png" % [a[0], q.id])
	print("PAPERS")
	quit()
