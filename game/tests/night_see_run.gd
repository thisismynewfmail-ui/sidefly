extends RefCounted
## The part of night_see.gd that needs the game's own classes: loaded once those are there.

var tree: SceneTree

const SIZE := 200
const STEP := 4.4
const LOOKS := [Vector3(0, 0, 0), Vector3(0, 90, 0), Vector3(0, 180, 0), Vector3(0, 270, 0), Vector3(90, 0, 0)]


static func ink(k: int) -> Color:
	var n := k + 1
	return Color8(n % 12 * 20 + 10, n / 12 % 12 * 20 + 10, n / 144 * 20 + 10)


static func paint(k: int) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.disable_fog = true
	m.albedo_color = ink(k)
	return m


func go(tree_: SceneTree) -> void:
	tree = tree_
	var root := tree.root
	var args := OS.get_cmdline_user_args()
	var stage := args[0]
	RenderingServer.render_loop_enabled = false
	RenderingServer.set_default_clear_color(Color.BLACK)
	RenderingServer.viewport_set_disable_3d(root.get_viewport_rid(), true)
	var world := Node3D.new()
	root.add_child(world)
	var place := NightPlace.new()
	world.add_child(place)
	place.open(stage)
	var towers := NightTowers.new()
	world.add_child(towers)
	towers.build(stage)
	await tree.physics_frame
	await tree.physics_frame
	var ways := NightWays.new(place)
	var names := {"chunks": [], "towers": towers.storeys.size(), "stands": []}
	for c in place.chunks:
		var m := paint((names.chunks as Array).size())
		for n in c.node.get_children():
			if (n as MeshInstance3D).mesh != null:
				n.material_override = m
		(names.chunks as Array).append(c.id)
	towers.visible = false
	var kit := SetKit.get_set("boxtown")
	for i in towers.storeys.size():
		var q: Array = towers.storeys[i]
		var n := MeshInstance3D.new()
		n.mesh = kit.meshes[q[0]]
		n.transform = q[1]
		n.material_override = paint((names.chunks as Array).size() + i)
		world.add_child(n)
	# where one can stand, a few metres apart, first and last points of every area included
	var stands: Array[Array] = []
	for land in ways.lands:
		for i in land.get_point_ids():
			var p := land.get_point_position(i)
			var area := place.area_of(p + Vector3(0, 1, 0))
			if area == "":
				continue
			var near := false
			for s in stands:
				if s[0] == area and (s[1] as Vector3).distance_to(p) < STEP:
					near = true
					break
			if not near:
				stands.append([area, p])
	# and where one is without standing: down the chute, across the fallen sign, down the slide
	if stage == "two":
		var way: Array = place.more["chute.path"].points
		for i in way.size() - 1:
			var a := NightPlace.turned(way[i])
			var b := NightPlace.turned(way[i + 1])
			var n := ceili(a.distance_to(b) / 3.0)
			for k in n:
				stands.append(["chute", a.lerp(b, float(k) / n) + Vector3(0, -1.0, 0)])
	else:
		for i in 12:
			stands.append(["roof", Vector3(lerpf(-1.0, 32.0, i / 11.0), 6.2, -91.7)])
	var vp := SubViewport.new()
	vp.size = Vector2i(SIZE, SIZE)
	vp.msaa_3d = Viewport.MSAA_DISABLED
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	world.add_child(vp)
	var cam := Camera3D.new()
	cam.fov = 91.0
	cam.near = 0.12
	cam.far = 900.0
	vp.add_child(cam)
	cam.current = true
	if args.size() > 3:                                          # only every so many-th, several at a time: "1/3"
		var some: Array[Array] = []
		for k in stands.size():
			if k % int(args[3].get_slice("/", 1)) == int(args[3].get_slice("/", 0)):
				some.append(stands[k])
		stands = some
	await tree.process_frame                                     # only now do they stand where they belong
	await tree.process_frame
	var f := FileAccess.open(args[1], FileAccess.WRITE)
	var t := Time.get_ticks_msec()
	for k in stands.size():
		var p: Vector3 = stands[k][1] + Vector3(0, 2.62 if k % 3 else 3.7, 0)
		names.stands.append([stands[k][0], p.x, p.y, p.z])
		for look: Vector3 in LOOKS:
			cam.global_transform = Transform3D(Basis.from_euler(look * PI / 180.0), p)
			RenderingServer.camera_set_transform(cam.get_camera_rid(), cam.global_transform)      # now, not at the end of the frame
			vp.render_target_update_mode = SubViewport.UPDATE_ONCE
			RenderingServer.force_draw(false)
			var img := vp.get_texture().get_image()
			img.convert(Image.FORMAT_RGB8)
			if args.size() > 2 and args[2] != "-" and k == 0:
				img.save_png("%s_%d.png" % [args[2], LOOKS.find(look)])
			f.store_buffer(img.get_data())
	f.close()
	var g := FileAccess.open(args[1] + ".json", FileAccess.WRITE)
	g.store_string(JSON.stringify(names))
	g.close()
	print("SAW %s from %d places, %d pieces, %d storeys, %.0f s" % [stage, stands.size(), names.chunks.size(), towers.storeys.size(), (Time.get_ticks_msec() - t) / 1000.0])
	tree.quit()
