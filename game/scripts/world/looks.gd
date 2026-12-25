class_name Looks
extends RefCounted
## Finds the district a world is set in. Past the last map the city repeats itself in a new order.

const STRETCH := Worlds.STRETCH


static func district_id(world: int, x := 0.0) -> String:
	return Worlds.get_def(Worlds.district(world, x)).id


static func district(id: String) -> GDScript:
	var path := "res://scripts/world/districts/%s.gd" % id
	if not ResourceLoader.exists(path):
		path = "res://scripts/world/districts/boxtown.gd"
	return load(path)


static func get_look(world: int, x := 0.0) -> Dictionary:
	return district(district_id(world, x)).look()
