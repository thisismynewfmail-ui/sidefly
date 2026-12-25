class_name Upgrades
extends RefCounted
## The stamp sheet. Prices are base * growth^level, rounded to friendly numbers; bases and growths come
## out of the simulated-player runs in tests/test_economy.gd.

## id, name, world it unlocks in, max level, base price, growth, colour group, one-line pitch, key hint
const LIST: Array[Dictionary] = [
	{"id": "arm", "name": "Throwing Arm", "world": 0, "max": 12, "base": 90, "growth": 1.68, "ink": "red",
		"text": "A stronger wrist. Every throw leaves faster."},
	{"id": "crease", "name": "Crisp Creases", "world": 0, "max": 10, "base": 110, "growth": 1.8, "ink": "blue",
		"text": "Sharper folds, less drag. You glide further from every metre of height."},
	{"id": "steer", "name": "Flight Controls", "world": 0, "max": 5, "base": 320, "growth": 2.9, "ink": "red",
		"text": "Cut flaps into the wings and steer with W A S D."},
	{"id": "foil", "name": "Foil Coins", "world": 0, "max": 10, "base": 140, "growth": 1.92, "ink": "gold",
		"text": "Shinier coins. Each one is worth more."},
	{"id": "wax", "name": "Wax Belly", "world": 0, "max": 5, "base": 130, "growth": 2.15, "ink": "blue",
		"text": "A candle rubbed on the keel. Landings slide on and on."},

	{"id": "band", "name": "Rubber Band", "world": 1, "max": 5, "base": 900, "growth": 2.45, "ink": "red",
		"text": "Press Space in the air for a kick of speed."},
	{"id": "clip", "name": "Paperclip Magnet", "world": 1, "max": 6, "base": 620, "growth": 2.05, "ink": "gold",
		"text": "Coins lean towards you as you pass."},
	{"id": "eraser", "name": "Eraser Nose", "world": 1, "max": 3, "base": 1300, "growth": 3.6, "ink": "blue",
		"text": "Touch the ground and bounce back up instead of landing."},

	{"id": "press", "name": "Front Page", "world": 2, "max": 5, "base": 3200, "growth": 2.45, "ink": "gold",
		"text": "Coin streaks make headlines. Long streaks multiply every coin."},
	{"id": "wings", "name": "Wide Wings", "world": 2, "max": 6, "base": 3000, "growth": 2.1, "ink": "blue",
		"text": "Taped-on wingtips. More lift, less effort."},
	{"id": "scoop", "name": "Wind Catcher", "world": 2, "max": 5, "base": 3400, "growth": 2.3, "ink": "mint",
		"text": "Cupped wings hold the wind. Gusts and updrafts push harder and last longer."},

	{"id": "crane", "name": "Crane Escort", "world": 3, "max": 3, "base": 14000, "growth": 3.1, "ink": "mint",
		"text": "About to land? Paper cranes catch you and carry you back up."},
	{"id": "ink", "name": "Golden Ink", "world": 3, "max": 5, "base": 12000, "growth": 2.35, "ink": "gold",
		"text": "Some coins come out inked in gold, worth five of the others."},

	{"id": "rocket", "name": "Match Rocket", "world": 4, "max": 6, "base": 30000, "growth": 1.95, "ink": "red",
		"text": "Hold Shift to burn. Real thrust, as long as the match lasts."},
	{"id": "gyro", "name": "Gyroscope", "world": 4, "max": 3, "base": 26000, "growth": 2.6, "ink": "blue",
		"text": "Senses a stall before you do and eases the nose down."},

	{"id": "sail", "name": "Star Sail", "world": 5, "max": 5, "base": 60000, "growth": 1.9, "ink": "mint",
		"text": "Foil that catches starlight. Up high, you keep gaining speed."},
	{"id": "comet", "name": "Comet Tail", "world": 5, "max": 3, "base": 65000, "growth": 2.5, "ink": "gold",
		"text": "After any boost, coins count double while your tail glitters."},
]

const FOIL_VALUES: Array[int] = [10, 15, 20, 26, 34, 44, 56, 72, 92, 118, 150]


static func get_def(id: String) -> Dictionary:
	for u in LIST:
		if u.id == id:
			return u
	return {}


## Two significant digits read faster than exact ones.
static func friendly(v: float) -> int:
	if v < 100.0:
		return int(round(v / 5.0) * 5.0)
	var mag := pow(10.0, floorf(log(v) / log(10.0)) - 1.0)
	var step := mag * (1.0 if v / (mag * 10.0) < 3.0 else 5.0)
	return int(round(v / step) * step)


static func price(id: String, level: int) -> int:
	var u := get_def(id)
	return friendly(float(u.base) * pow(float(u.growth), level))


## What the player reads when choosing: the number that changes, now and next.
static func effect(id: String, level: int) -> String:
	match id:
		"arm": return "%d m/s" % roundi(17.0 + 1.7 * level)
		"crease": return "%.1f m per metre" % glide_ratio(level, 0)
		"steer": return ["No steering", "Pitch, brake, dive", "Quicker flaps", "Later stall", "Tighter pull", "Full aerobatics"][level]
		"foil": return "%d per coin" % FOIL_VALUES[level]
		"wax": return "%d%% friction" % roundi(100.0 * pow(0.70, level))
		"band": return "No kicks" if level == 0 else "%d kick%s" % [1 + level / 2, "" if level < 2 else "s"]
		"clip": return "Arm's reach" if level == 0 else "%.1f m reach" % (1.2 + 0.8 * level)
		"eraser": return "No bounce" if level == 0 else "%d bounce%s" % [level, "" if level == 1 else "s"]
		"press": return "No bonus" if level == 0 else "up to x%.2f" % (1.0 + 0.25 * level)
		"wings": return "%.1f m per metre" % glide_ratio(6, level)
		"scoop": return "+%d%% wind" % (18 * level)
		"crane": return "No escort" if level == 0 else "%d rescue%s" % [level, "" if level == 1 else "s"]
		"ink": return "Never" if level == 0 else "%d%% of coins" % (4 * level)
		"rocket": return "No fuel" if level == 0 else "%.1f s burn" % (0.6 + 0.4 * level)
		"gyro": return "Off" if level == 0 else "stall at %d deg" % (16 + 2 * level)
		"sail": return "Furled" if level == 0 else "+%.1f push" % (0.35 * level)
		"comet": return "None" if level == 0 else "%.1f s of x2" % (1.0 + 1.0 * level)
	return ""


static func glide_ratio(crease_level: int, wing_level: int) -> float:
	var cd0 := 0.055 * pow(0.885, crease_level)
	var k := 0.14 * pow(0.90, wing_level)
	return 1.0 / (2.0 * sqrt(cd0 * k))
