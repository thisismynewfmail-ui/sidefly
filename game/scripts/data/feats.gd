class_name Feats
extends RefCounted
## Which feat in the air earns which stamp, special item or piece of the letter.
## Bookkeeping only: the game and the simulated players share it.

## Write an event of a flight into the save. True if that was something new.
static func book(g: Node, e: Dictionary) -> bool:
	match e.kind:
		&"loop":
			var first: bool = g.award("loop")
			return int(e.n) >= 3 and g.award("loop3") or first
		&"recover": return g.award("stall")
		&"surf": return float(e.time) >= 4.0 and g.award("surf")
		&"wave": return int(e.n) >= 2 and g.award("surf2")
		&"skim": return g.award("skim")
		&"sun": return g.award("sun")
		&"edge": return g.award("edge")
		&"loft": return e.what == &"lamp" and g.award("dark")
		&"kite_end": return g.find_charm("feather")
		&"stars": return _both(g, "stars", "pebble")
		&"train": return _both(g, "train", "ticket")
		&"golden_crane": return g.find_crane(int(e.n))
		&"letter": return g.find_letter(int(e.n))
		&"charm": return g.find_charm(String(e.id))
		&"special":
			match String(e.what):
				"scarecrow": return g.find_charm("clover")
				"ufo": return g.award("ufo")
				"cat": return g.find_charm("whisker")
				"window": return _both(g, "window", "matchbook")
				"ape": return g.award("ape")
				"rose": return g.find_charm("rose")
				"whale": return _both(g, "whale", "spout")
				"torii": return _both(g, "torii", "shell")
				"clock": return _both(g, "clock", "eraser")
	return false


static func _both(g: Node, stamp: String, charm: String) -> bool:
	var a: bool = g.award(stamp)
	var b: bool = g.find_charm(charm)
	return a or b
