extends SceneTree
## Packs everything that belongs to one district into a parcel of its own.
##   godot --headless --path game -s web/parcels.gd -- <folder> <district> [district…]

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for id in a.slice(1):
		var p := PCKPacker.new()
		if p.pck_start("%s/%s.pck" % [a[0], id]) != OK:
			printerr("cannot write ", id)
			quit(1)
			return
		var n := 0
		for f in DirAccess.get_files_at("res://assets/props"):
			var stem := f.trim_suffix(".import")
			if f == stem or not stem.get_basename() in [id, id + "_x", id + "_v", id + "_key", id + "_neon", id + "_x_key", id + "_x_neon", id + "_v_key", id + "_v_neon"]:
				continue
			var c := ConfigFile.new()
			c.load("res://assets/props/" + f)
			var path: String = c.get_value("remap", "path", "")
			p.add_file("res://assets/props/" + f, "res://assets/props/" + f)
			p.add_file(path, path)
			n += 1
		p.flush()
		print("parcel ", id, "  ", n, " files")
	quit()
