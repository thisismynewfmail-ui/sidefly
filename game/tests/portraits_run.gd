extends RefCounted
## One transparent picture per name; pack_icons.py trims and shrinks them.

var vp: SubViewport
var cam: Camera3D
var tree: SceneTree


func go(t: SceneTree, a: PackedStringArray) -> void:
	tree = t
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.size = Vector2i(560, 560)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	t.root.add_child(vp)
	cam = Camera3D.new()
	cam.fov = 30.0
	cam.far = 2000.0
	vp.add_child(cam)
	cam.current = true
	for n in a.slice(1):
		await _one(n, a[0])
	print("PORTRAITS")
	t.quit()


func light(at: Vector3, k := 1.0, neon := 1.0) -> void:
	var g := RenderingServer.global_shader_parameter_set
	g.call("g_time", 20.0)
	g.call("g_cam", Vector4(at.x, at.y, at.z * 0.268, at.z))
	g.call("g_key", Vector4(1.55, 1.32, 1.02, 1.5) * k)
	g.call("g_sky", Vector4(0.26, 0.31, 0.50, 0.55) * k)
	g.call("g_street", Vector4(0.24, 0.10, 0.18, 0.35) * k)
	g.call("g_fog", Vector4(0, 0, 0, 0))
	g.call("g_fog2", Vector4(0, 0, 0, 10))
	g.call("g_fog_k", Vector4(1e5, 0.001, neon, 1e6))


func snap(path: String) -> void:
	for i in 4:
		await tree.process_frame
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(path)
	print("shot ", path)


func aim(x: float, y: float, high: float) -> void:
	cam.position = Vector3(x, y, high / 0.536)


func _one(n: String, dir: String) -> void:
	var g := RenderingServer.global_shader_parameter_set
	var path := "%s/%s.png" % [dir, n]
	var root := Node3D.new()
	vp.add_child(root)
	if n.begins_with("mad_") or n == "snapper":
		var m := Maw.new()
		m.setup(SetKit.get_set("fortune"), n != "snapper")
		root.add_child(m)
		aim(0, 2.6 if n != "snapper" else 3.0, 34.0 if n != "snapper" else 34.0)
		light(cam.position)
		g.call("g_plane", Vector4(16.0, -9.0, 0.0, 0.45))
		m.rotation = Vector3(0.0, 0.0, 0.05)
		match n:
			"mad_open": m.hold(0.62)
			"mad_shut": m.hold(0.0)
			"mad_doze":
				m.hold(0.10)
				m.doze = 0.86
			"snapper":
				m.hold(0.80)
				m.rotation.y = -0.45
		for i in 60:
			m.tick(0.05)
		await snap(path)
	elif n.begins_with("moon"):                                # moon, moon_awake, moon_cap
		var m := Moon.new()
		root.add_child(m)
		for c in m.get_children():
			if c is MeshInstance3D and (c as MeshInstance3D).material_override == m.halo:
				c.visible = false
		m.capped = n == "moon_cap"
		m.doze = 1.0 if n == "moon_cap" else (0.0 if n == "moon_awake" else 0.35)
		m._doze = m.doze
		m.glow = 0.0
		m._glow = 0.0
		m.gaze = Vector2(-0.7, -0.25) if n != "moon_cap" else Vector2.ZERO
		aim(0.0 if n != "moon_cap" else -0.6, 0.9 if n != "moon_cap" else 2.4, 24.5 if n != "moon_cap" else 28.0)
		light(cam.position)
		for i in 60:
			m.tick(0.05)
		await snap(path)
	elif n == "res_edge" or n == "res_dark":                   # the Stagehand, the lamp of the sky
		var kit := SetKit.get_set("loft")
		var q := Node3D.new()
		root.add_child(q)
		if n == "res_edge":
			q.add_child(kit.piece("lf_palm"))
			var arm := kit.piece("lf_arm")
			arm.position.y = 1.0
			q.add_child(arm)
			q.rotation.z = 0.42
			aim(2.3, -3.3, 18.0)
		else:
			q.add_child(kit.piece("lf_lamp"))
			aim(-1.7, -6.6, 19.0)
		light(cam.position)
		await snap(path)
	elif n.begins_with("plane_"):                              # the plane in one of its papers
		var p := PlaneView.new()
		root.add_child(p)
		cam.position = Vector3(0, 0, 5.2)
		light(cam.position)
		p.set_paper(n.trim_prefix("plane_"))
		p.set_levels({})
		p.fold(1.0)
		p.still(0.34)
		await snap(path)
	root.queue_free()
	await tree.process_frame
