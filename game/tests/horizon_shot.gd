extends SceneTree
## The pictures of the far towers, district by district, on a plain ground:
##   SCRIPT=tests/horizon_shot.gd LIMIT=170 tools/shot.sh /abs/folder world [world ...]

func _initialize() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	for w in a.slice(1):
		var stage: Node3D = (load("res://scripts/world/stage.gd") as GDScript).new()
		root.add_child(stage)
		stage.setup(int(w), 0.0)
		for i in 400:
			await process_frame
			if stage.skyline.ready_():
				break
		var im: Image = stage.skyline._tex.get_image()
		im.clear_mipmaps()
		var on := Image.create(im.get_width(), im.get_height(), false, Image.FORMAT_RGBA8)
		on.fill(Color("6d7fa8"))
		on.blend_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i.ZERO)
		on.save_png("%s/horizon_%s.png" % [a[0], w])
		stage.queue_free()
		await process_frame
	print("DONE")
	quit()
