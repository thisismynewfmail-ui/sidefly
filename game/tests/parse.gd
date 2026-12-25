extends SceneTree
## Loads every script once, so mistakes show up without playing:  godot --headless --path game -s tests/parse.gd

func _initialize() -> void:
	await process_frame
	var bad := 0
	var n := 0
	for f in _all("res://scripts") + _all("res://tests"):
		var s: GDScript = load(f)
		n += 1
		if s == null or not s.can_instantiate():
			bad += 1
			print("BAD ", f)
	print("PARSED ", n, " bad ", bad)
	quit(1 if bad else 0)


func _all(dir: String) -> Array[String]:
	var o: Array[String] = []
	for d in DirAccess.get_directories_at(dir):
		o.append_array(_all(dir + "/" + d))
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			o.append(dir + "/" + f)
	return o
