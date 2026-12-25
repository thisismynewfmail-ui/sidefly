extends RefCounted


func go(t: SceneTree, a: PackedStringArray) -> void:
	Game.can_save = false
	var world := int(a[2])
	var kind := StringName(a[3])
	var high := float(a[4])
	var dx := float(a[5]) if a.size() > 5 else 0.0
	var y := float(a[6]) if a.size() > 6 else high * 0.5
	var secs := float(a[7]) if a.size() > 7 else 3.0
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.size = Vector2i(640, 640)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	t.root.add_child(vp)
	var plain := LevelGen.new(world, [])
	var x := float(a[8]) if a.size() > 8 else -1.0
	for s: Dictionary in plain.specials:
		if x < 0.0 and s.kind == kind:
			x = s.x
	print("AT ", x)
	var stage := Stage.new()
	vp.add_child(stage)
	stage.setup(world, x)
	var gen := LevelGen.new(world, stage.look.get("marks", []))
	var fx := Fx.new()
	stage.add_child(fx)
	var marks := Landmarks.new()
	stage.add_child(marks)
	marks.setup(stage, gen, fx)
	marks.session = FlightSession.new(gen, Game.stats())
	marks.session.ready_at(x - 60.0)
	marks.actors = marks.actors.filter(func(q: Landmarks.Actor) -> bool: return StringName(q.kind) == kind and absf(q.x - x) < 1.0)
	for n in stage.get_children():
		if n is Node3D and n != marks and not n is Camera3D and not n is Light3D:
			(n as Node3D).visible = false
	for n in marks.get_children():
		if n is Node3D:
			(n as Node3D).visible = false
	stage.env.background_mode = Environment.BG_CLEAR_COLOR
	stage.env.glow_enabled = false
	var d := high / 0.536
	stage.cam.current = true
	var frames := int(secs * 30.0)
	for i in frames:
		Stage.now += 1.0 / 30.0
		stage.front = 1e6
		stage.cam.position = Vector3(x + dx, y, d - 8.0)
		stage.cam.rotation = Vector3.ZERO
		stage.view = Vector3(x + dx, y, d)
		stage.plane_at = Vector2(x - 40.0, y)
		stage.apply_zone(clampf(x / gen.length, 0.0, 1.0))
		for g: Array in [["g_time", Stage.now], ["g_cam", Vector4(x + dx, y, high, d)], ["g_plane", Vector4(x - 40.0, y, 0.0, 0.3)], ["g_fog", Vector4.ZERO],
				["g_key", Vector4(1.55, 1.36, 1.08, 1.5)], ["g_sky", Vector4(0.26, 0.31, 0.50, 0.55)], ["g_fog_k", Vector4(1e5, 0.001, 1.0, 1e6)]]:
			RenderingServer.global_shader_parameter_set(g[0], g[1])
		marks.show_view(x, 5.0, 1.0 / 30.0)
		for n in marks._signs:
			n.visible = false
		if i == frames - 1 or i < 3:
			await t.process_frame
	_no_halos(marks)
	for i in 3:
		await t.process_frame
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png("%s/%s.png" % [a[0], a[1]])
	print("CUT ", a[1])
	t.quit()


## Light cards would punch black holes into the transparent ground.
func _no_halos(n: Node) -> void:
	for c in n.get_children():
		_no_halos(c)
		if c is GeometryInstance3D:
			var m := (c as GeometryInstance3D).material_override
			if m is ShaderMaterial and (m.render_priority >= 30 or String((m as ShaderMaterial).shader.resource_path).contains("glow")):
				(c as GeometryInstance3D).visible = false
