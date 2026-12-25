extends RefCounted
## See map_cards.gd.

const WIDE := 160.0
const CARDS := [
	{"n": "far", "h": 112.0, "floors": [2, 5], "gap": [-6.0, 8.0], "seed": 31},
	{"n": "mid", "h": 84.0, "floors": [1, 2], "gap": [2.0, 30.0], "seed": 12},
	{"n": "near", "h": 58.0, "floors": [0, 0], "gap": [14.0, 46.0], "seed": 7},
]

func go(tree: SceneTree) -> void:
	var a := OS.get_cmdline_user_args()
	for w in a.slice(1):
		for c: Dictionary in CARDS:
			for roll in 16:                                      # other dice until no roof is cut off by the edge of the picture
				var img: Image = await _photo(tree, int(w), c, roll)
				if _whole(img):
					img.save_png("%s/%s_%s.png" % [a[0], Worlds.get_def(int(w)).id, c.n])
					print(Worlds.get_def(int(w)).id, " ", c.n, " roll ", roll)
					break
	print("CARDS")
	tree.quit()


func _whole(img: Image) -> bool:
	for y in 14:
		for x in range(0, img.get_width(), 2):
			if img.get_pixel(x, y).a > 0.02:
				return false
	return true


func _photo(tree: SceneTree, world: int, c: Dictionary, roll: int) -> Image:
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.size = Vector2i(1536, int(1536.0 * float(c.h) / WIDE))
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	tree.root.add_child(vp)
	var stage := Stage.new()
	vp.add_child(stage)
	var look: Dictionary = Looks.get_look(world, 0.0).duplicate(true)
	var lanes := []
	for l: Dictionary in look.lanes:
		if l.kind == "towers" and lanes.is_empty():
			var q := l.duplicate(true)
			q.z = -24.0
			q.y = 0.0
			q.s = 1.0
			q.floors = c.floors
			q.gap = c.gap
			q.tall = 0.0
			q.step = WIDE
			q.margin = 60.0
			lanes.append(q)
	look.lanes = lanes
	look.traffic = []
	var def := Worlds.get_def(world)
	stage.look = look
	stage.world = world
	stage.terrain = Terrain.new(def)
	stage.length = float(def.length)
	stage._zones = look.zones
	stage.env.background_mode = Environment.BG_CLEAR_COLOR
	stage.env.glow_enabled = false
	var city := City.new()
	stage.add_child(city)
	city.setup(world, look, stage.terrain)
	city.seed_ = int(c.seed) + world * 100 + roll * 1000
	city.clear = [Vector2(-1000.0, 5.0), Vector2(WIDE - 3.0, 2000.0)]
	for n in city.get_children():                    # light cards would punch black holes into the transparent ground
		if n is MultiMeshInstance3D and n.material_override.render_priority == 30:
			n.visible = false
	var sky := ShaderMaterial.new()
	sky.shader = load("res://shaders/sky.gdshader")
	stage.sky = sky
	var z := -14.0
	var d := float(c.h) / (2.0 * Stage.HALF)
	var mid := Vector3(WIDE * 0.5, float(c.h) * 0.5 - 1.0, z + d)
	stage.cam.position = mid
	stage.cam.current = true
	for i in 4:
		Stage.now = 20.0
		stage.front = 1e6
		stage.view = mid
		stage.apply_zone(0.42)
		RenderingServer.global_shader_parameter_set("g_time", 20.0)
		RenderingServer.global_shader_parameter_set("g_cam", Vector4(mid.x, mid.y, WIDE * 0.5, d))
		RenderingServer.global_shader_parameter_set("g_plane", Vector4(mid.x, 40.0, 0.0, 0.3))
		RenderingServer.global_shader_parameter_set("g_fog", Vector4(0.0, 0.0, 0.0, 0.0))
		city.show_view(mid.x, func(_z: float) -> float: return WIDE * 0.5, 0.0)
		await tree.process_frame
	await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	vp.queue_free()
	await tree.process_frame
	return img
