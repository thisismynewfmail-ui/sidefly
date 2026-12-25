class_name Terrain
extends RefCounted
## Height of the page under x. Shared by physics and by the mesh builder, so what you see is what you hit.

var a1: float
var k1: float
var a2: float
var k2: float
var p1: float
var p2: float
var length: float
var water: bool


func _init(world: Dictionary) -> void:
	var t: Array = world.terrain
	a1 = t[0]
	k1 = TAU / float(t[1])
	a2 = t[2]
	k2 = TAU / float(t[3])
	p1 = fmod(float(world.seed) * 0.713, TAU)
	p2 = fmod(float(world.seed) * 1.371, TAU)
	length = world.length
	water = world.surface == "water"


## Flat where you start and flat at the gate, so both look composed and throw fairly.
func _level(x: float) -> float:
	return smoothstep(4.0, 46.0, x) * (1.0 - smoothstep(length - 70.0, length - 30.0, x))


func height(x: float, t := 0.0) -> float:
	if water:
		return a1 * sin(x * k1 - t * 1.1 + p1) + a2 * sin(x * k2 - t * 1.9 + p2)
	return (a1 * sin(x * k1 + p1) + a2 * sin(x * k2 + p2)) * _level(x)


func slope(x: float, t := 0.0) -> float:
	return (height(x + 0.4, t) - height(x - 0.4, t)) / 0.8
