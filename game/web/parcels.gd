extends SceneTree
## Packs everything that belongs to one district into a parcel of its own.
##   godot --headless --path game -s web/parcels.gd -- <folder> <district> [district…]

## The night shift comes in two: what one needs from the start, and the second stage.
const NIGHT := {"night": ["night_a", "night_b", "night_arms", "night_foes", "night_bits", "crumple", "one_", "plan_one", "see_one", "around_one"], "night2": ["night_c", "night_d", "two_", "plan_two", "see_two", "around_two"]}


## What was imported goes in as the engine made it, tables as they are.
func _pack(p: PCKPacker, f: String) -> int:
	if f.ends_with(".json"):
		p.add_file(f, f)
		return 1
	if not f.ends_with(".import"):
		return 0
	var c := ConfigFile.new()
	c.load(f)
	var path: String = c.get_value("remap", "path", "")
	if path == "":
		return 0
	p.add_file(f, f)
	p.add_file(path, path)
	return 1


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for id in a.slice(1):
		var p := PCKPacker.new()
		if p.pck_start("%s/%s.pck" % [a[0], id]) != OK:
			printerr("cannot write ", id)
			quit(1)
			return
		var n := 0
		if NIGHT.has(id):
			for f in DirAccess.get_files_at("res://assets/night"):
				if NIGHT[id].any(func(q: String) -> bool: return f.begins_with(q)):
					n += _pack(p, "res://assets/night/" + f)
			if id == "night":
				for f in DirAccess.get_files_at("res://assets/audio/sfx"):
					if f.begins_with("n_"):
						n += _pack(p, "res://assets/audio/sfx/" + f)
		else:
			for f in DirAccess.get_files_at("res://assets/props"):
				var stem := f.trim_suffix(".import")
				if f != stem and stem.get_basename() in [id, id + "_x", id + "_v", id + "_key", id + "_neon", id + "_x_key", id + "_x_neon", id + "_v_key", id + "_v_neon"]:
					n += _pack(p, "res://assets/props/" + f)
		p.flush()
		print("parcel ", id, "  ", n, " files")
	quit()
