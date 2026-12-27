extends SceneTree
## Looks around from many places where one can stand, with every piece of the place and every storey of the city in a colour of its
## own. tools/night_see.py turns the pictures into assets/night/see_*.json: what can be seen from where.
##   godot --path game --rendering-driver opengl3 -s tests/night_see.gd -- one out.raw

func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	await process_frame
	var r: RefCounted = (load("res://tests/night_see_run.gd") as GDScript).new()
	await r.go(self)
