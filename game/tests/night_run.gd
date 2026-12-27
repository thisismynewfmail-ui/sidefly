extends SceneTree
## Plays the night shift without anybody at the mouse, headless or with pictures:
##   godot --headless --path game --fixed-fps 30 -s tests/night_run.gd -- /abs/out '[["stage","one"],["bot",400,"end"]]'
##   FIXED=30 SCRIPT=tests/night_run.gd tools/shot.sh /abs/out '[["stage","one","alley"],["bot",6],["shot"]]'
## The steps are explained in night_run_run.gd.

func _initialize() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/night_run_run.gd") as GDScript).new()
	await r.go(self)
