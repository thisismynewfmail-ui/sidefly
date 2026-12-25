class_name Looks
extends RefCounted
## Finds the district a world is set in. Past the last map the city repeats itself in a new order.

const BEYOND: Array[int] = [2, 4, 1, 5, 3, 0]
const STRETCH := 3000.0


static func district_id(world: int, x := 0.0) -> String:
	if world < Worlds.count():
		return Worlds.get_def(world).id
	return Worlds.get_def(BEYOND[posmod(floori(x / STRETCH), BEYOND.size())]).id


static func district(id: String) -> GDScript:
	var path := "res://scripts/world/districts/%s.gd" % id
	if not ResourceLoader.exists(path):
		path = "res://scripts/world/districts/boxtown.gd"
	return load(path)


static func get_look(world: int, x := 0.0) -> Dictionary:
	return district(district_id(world, x)).look()
