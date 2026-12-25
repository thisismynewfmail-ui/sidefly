class_name Worlds
extends RefCounted
## What each world plays like. What it looks like lives in looks.gd.
##
## "swoop" describes the route the level generator draws: glide down along coins, find lift at the
## bottom, climb along coins, repeat. Follow it well and you could fly for ever.

const LIST: Array[Dictionary] = [
	{
		"id": "boxtown", "name": "Boxtown", "paper": "Shipping boxes", "length": 1200.0, "pay": 1.0,
		"gravity": 1.0, "density": 1.0, "turbulence": 0.22, "wind_x": 0.0, "surface": "board",
		"terrain": [1.1, 61.0, 0.45, 23.0], "seed": 1101,
		"swoop": {"len": [70.0, 105.0], "low": [1.6, 3.0], "high": [6.5, 12.0], "gap": 2.3, "rate": 0.88},
		"powers": {"gust": 4, "puff": 3, "pinwheel": 3},
		"zones": [],
		"gate": "The Parcel Gate",
		"line": "Handle with care. This side up.",
	},
	{
		"id": "mixtape", "name": "Mixtape Mile", "paper": "Cassettes and vinyl", "length": 3400.0, "pay": 1.4,
		"gravity": 1.0, "density": 1.0, "turbulence": 0.35, "wind_x": -0.4, "surface": "board",
		"terrain": [2.6, 97.0, 0.7, 31.0], "seed": 2203,
		"swoop": {"len": [125.0, 185.0], "low": [1.8, 4.0], "high": [9.0, 18.0], "gap": 2.6, "rate": 0.66},
		"powers": {"gust": 3, "puff": 1, "pinwheel": 3, "cracker": 3, "kite": 2},
		"zones": [["thermal", 5, 8.5, 34.0], ["devil", 2, 5.0, 16.0], ["sink", 2, 7.0, 40.0]],
		"gate": "Side B",
		"line": "Side A. Press play.",
	},
	{
		"id": "market", "name": "Night Market", "paper": "Tin cans and takeaway cups", "length": 5600.0, "pay": 2.0,
		"gravity": 1.0, "density": 1.0, "turbulence": 0.3, "wind_x": 0.0, "surface": "board",
		"terrain": [0.5, 180.0, 0.0, 40.0], "seed": 3307,
		"swoop": {"len": [175.0, 260.0], "low": [2.0, 6.0], "high": [13.0, 28.0], "gap": 3.0, "rate": 0.62},
		"powers": {"gust": 2, "pinwheel": 3, "cracker": 2, "headline": 3, "magnet": 3, "puff": 1},
		"zones": [["vent", 6, 3.4, 26.0], ["thermal", 1, 7.0, 40.0], ["sink", 2, 9.0, 60.0]],
		"gate": "Last Orders",
		"line": "Open late. Order at the window.",
	},
	{
		"id": "harbour", "name": "Cellophane Harbour", "paper": "Cellophane and bubble wrap", "length": 9000.0, "pay": 3.0,
		"gravity": 1.0, "density": 1.0, "turbulence": 0.3, "wind_x": 0.6, "surface": "water",
		"terrain": [0.55, 34.0, 0.25, 13.0], "seed": 4409,
		"swoop": {"len": [235.0, 345.0], "low": [2.0, 5.0], "high": [15.0, 34.0], "gap": 3.4, "rate": 0.62},
		"powers": {"wave": 4, "pinwheel": 2, "cranes": 3, "lantern": 3, "magnet": 1, "headline": 2, "kite": 1},
		"zones": [["thermal", 2, 11.0, 46.0], ["rain", 2, 16.0, 60.0]],
		"gate": "The Tide Gate",
		"line": "The tide is wrapped and ready.",
	},
	{
		"id": "clockworks", "name": "The Clockworks", "paper": "Gears, springs and typewriters", "length": 12500.0, "pay": 4.4,
		"gravity": 1.0, "density": 0.95, "turbulence": 0.75, "wind_x": -1.0, "surface": "board",
		"terrain": [2.4, 120.0, 0.8, 37.0], "seed": 5511,
		"swoop": {"len": [300.0, 430.0], "low": [3.0, 9.0], "high": [20.0, 46.0], "gap": 3.9, "rate": 0.60},
		"powers": {"bolt": 3, "gear": 3, "pinwheel": 2, "gust": 2, "lantern": 1, "magnet": 1, "headline": 1, "cracker": 1},
		"zones": [["jet", 5, 90.0, 7.0], ["thermal", 2, 10.0, 60.0], ["devil", 2, 7.0, 40.0], ["sink", 2, 12.0, 80.0]],
		"gate": "The Punch Clock",
		"line": "Everything here runs on time. Mostly.",
	},
	{
		"id": "skyhook", "name": "Skyhook", "paper": "Tin foil and circuit boards", "length": 17000.0, "pay": 6.4,
		"gravity": 0.62, "density": 0.78, "turbulence": 0.12, "wind_x": 0.0, "surface": "board",
		"terrain": [2.8, 150.0, 0.9, 43.0], "seed": 6613,
		"swoop": {"len": [380.0, 560.0], "low": [3.0, 9.0], "high": [22.0, 54.0], "gap": 4.6, "rate": 0.58},
		"powers": {"comet": 3, "punch": 2, "pinwheel": 2, "bolt": 1, "magnet": 1, "headline": 2, "gust": 2, "gear": 2, "cranes": 1},
		"zones": [["well", 5, 26.0, 9.0], ["jet", 2, 110.0, 8.0]],
		"gate": "The Moon",
		"line": "Almost there. Keep the light on.",
	},
]

## Beyond the Map: endless, stitched from the other six, in this order, so many metres each.
const ENDLESS := 6
const BEYOND: Array[int] = [2, 4, 1, 5, 3, 0]
const STRETCH := 3000.0


static func count() -> int:
	return LIST.size()


static func get_def(i: int) -> Dictionary:
	if i >= LIST.size():
		var w: Dictionary = LIST[5].duplicate(true)
		w.id = "beyond"
		w.name = "Beyond the Map"
		w.paper = "Every scrap there is"
		w.length = 1.0e7
		w.pay = 7.5
		w.gravity = 0.85
		w.density = 0.9
		w.seed = 7717
		w.powers = {"gust": 2, "puff": 1, "pinwheel": 3, "cracker": 2, "kite": 1, "headline": 2, "magnet": 2,
			"cranes": 2, "lantern": 1, "bolt": 2, "gear": 2, "comet": 2, "punch": 1}
		w.line = "No map from here. Draw it."
		return w
	return LIST[i]


## Which of the six a place belongs to.
static func district(i: int, x := 0.0) -> int:
	return i if i < LIST.size() else BEYOND[posmod(floori(x / STRETCH), BEYOND.size())]


## What the world plays like at a place. Every stretch of the endless city has the hills of its own district, because the
## houses were built for them, and where it is a harbour there is water in it.
static func at(i: int, x := 0.0) -> Dictionary:
	var w := get_def(i)
	if i >= LIST.size():
		var here: Dictionary = LIST[district(i, x)]
		w.surface = here.surface
		w.terrain = here.terrain
	return w


## Postal class by throws used: at most this many for Express, at most this many for First Class.
const CLASS_LIMITS: Array[Vector2i] = [Vector2i(7, 11), Vector2i(8, 13), Vector2i(9, 14), Vector2i(9, 15), Vector2i(10, 16), Vector2i(10, 17)]


static func postal_class(i: int, throws: int) -> int:
	var l := CLASS_LIMITS[mini(i, 5)]
	return 3 if throws <= l.x else (2 if throws <= l.y else 1)


const CLASS_NAMES: Array[String] = ["", "Standard", "First Class", "Express"]
