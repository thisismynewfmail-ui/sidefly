extends SceneTree
## The strip of tape of the shut box:  SIZE=960x540 SCRIPT=tests/way_shot.gd tools/shot.sh out_prefix share "words"

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	await process_frame
	var c: Node = load("res://scripts/ui/curtain.gd").new()
	root.add_child(c)
	c.call("shut")
	c.call("way", float(a[1]), a[2] if a.size() > 2 else "")
	for i in 30: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(a[0] + ".png")
	quit()
