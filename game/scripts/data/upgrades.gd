class_name Upgrades
extends RefCounted
## The stamp sheet. Prices are base * growth^level, rounded to friendly numbers; bases and growths come
## out of the simulated-player runs in tests/test_economy.gd.

## id, name, world it unlocks in, max level, base price, growth, colour group, one-line pitch, key hint
const LIST: Array[Dictionary] = [
	{"id": "arm", "name": "Throwing Arm", "world": 0, "max": 12, "base": 90, "growth": 1.74, "ink": "red",
		"text": "A stronger wrist. Every throw leaves faster."},
	{"id": "crease", "name": "Crisp Creases", "world": 0, "max": 10, "base": 110, "growth": 1.86, "ink": "blue",
		"text": "Sharper folds, less drag. You glide further from every metre of height."},
	{"id": "steer", "name": "Flight Controls", "world": 0, "max": 5, "base": 320, "growth": 3.0, "ink": "red",
		"text": "Cut flaps into the wings and steer with W A S D.",
		"touch": "Cut flaps into the wings and steer: touch the sky, slide up or down."},
	{"id": "foil", "name": "Foil Coins", "world": 0, "max": 10, "base": 140, "growth": 1.98, "ink": "gold",
		"text": "Shinier coins. Each one is worth more."},
	{"id": "wax", "name": "Wax Belly", "world": 0, "max": 5, "base": 130, "growth": 2.2, "ink": "blue",
		"text": "A candle rubbed on the keel. Landings slide on and on."},

	{"id": "band", "name": "Rubber Band", "world": 1, "max": 5, "base": 1200, "growth": 2.5, "ink": "red",
		"text": "Press Space in the air for a kick of speed.",
		"touch": "Tap the red button in the air for a kick of speed."},
	{"id": "clip", "name": "Paperclip Magnet", "world": 1, "max": 6, "base": 800, "growth": 2.1, "ink": "gold",
		"text": "Coins lean towards you as you pass."},
	{"id": "bone", "name": "Bone Folder", "world": 1, "max": 4, "base": 1100, "growth": 2.6, "ink": "violet", "met": true,
		"text": "A proper folding tool for Madame Crease. Her fortunes tear less often."},
	{"id": "eraser", "name": "Eraser Nose", "world": 1, "max": 3, "base": 1700, "growth": 3.6, "ink": "blue",
		"text": "Touch the ground and bounce back up instead of landing."},

	{"id": "press", "name": "Front Page", "world": 2, "max": 5, "base": 4200, "growth": 2.5, "ink": "gold",
		"text": "Coin streaks make headlines. Long streaks multiply every coin."},
	{"id": "wings", "name": "Wide Wings", "world": 2, "max": 6, "base": 4000, "growth": 2.15, "ink": "blue",
		"text": "Taped-on wingtips. More lift, less effort."},
	{"id": "scoop", "name": "Wind Catcher", "world": 2, "max": 5, "base": 4400, "growth": 2.35, "ink": "mint",
		"text": "Cupped wings hold the wind. Gusts and updrafts push harder and last longer."},

	{"id": "crane", "name": "Crane Escort", "world": 3, "max": 3, "base": 18000, "growth": 3.1, "ink": "mint",
		"text": "About to land? Paper cranes catch you and carry you back up."},
	{"id": "ink", "name": "Golden Ink", "world": 3, "max": 5, "base": 16000, "growth": 2.4, "ink": "gold",
		"text": "Some coins come out inked in gold, worth five of the others."},

	{"id": "rocket", "name": "Match Rocket", "world": 4, "max": 6, "base": 40000, "growth": 2.0, "ink": "red",
		"text": "Hold Shift to burn. Real thrust, as long as the match lasts.",
		"touch": "Hold the orange button to burn. Real thrust, as long as the match lasts."},
	{"id": "gyro", "name": "Gyroscope", "world": 4, "max": 3, "base": 34000, "growth": 2.6, "ink": "blue",
		"text": "Senses a stall before you do and eases the nose down."},

	{"id": "sail", "name": "Star Sail", "world": 5, "max": 5, "base": 80000, "growth": 1.95, "ink": "mint",
		"text": "Foil that catches starlight. Up high, you keep gaining speed."},
	{"id": "comet", "name": "Comet Tail", "world": 5, "max": 3, "base": 86000, "growth": 2.5, "ink": "gold",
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


## What the player reads when choosing: the number that changes, worked out from the plane as it would really be.
static func effect(id: String, level: int, levels := {}, golden := 0) -> String:
	var lv := levels.duplicate()
	lv[id] = level
	var s := PlaneStats.build(lv)
	match id:
		"arm": return "%d m/s" % roundi(s.throw_max)
		"crease", "wings": return "%.1f m per metre" % s.best_glide()
		"steer": return ["No steering", "Pitch, brake, dive", "Quicker flaps", "Later stall", "Tighter pull", "Full aerobatics"][level]
		"foil": return "%d per coin" % s.coin_value
		"wax": return "%d%% friction" % roundi(100.0 * s.friction / 0.36)
		"band": return "No kicks" if level == 0 else "%d x %d m/s" % [s.kicks, roundi(s.kick_speed)]
		"clip": return "%.1f m reach" % s.coin_reach
		"bone":
			var p := 1.0
			for i in 4: p *= Fortunes.hold(i, Fortunes.luck(golden, level, 0))
			return "4 folds: %d%%" % roundi(100.0 * p)
		"eraser": return "No bounce" if level == 0 else "%d bounce%s" % [s.bounces, "" if s.bounces == 1 else "s"]
		"press": return "No bonus" if level == 0 else "up to x%.2f" % s.streak_cap
		"scoop": return "Plain wind" if level == 0 else "+%d%% wind" % roundi(100.0 * (s.wind_gain - 1.0))
		"crane": return "No escort" if level == 0 else "%d rescue%s" % [s.rescues, "" if s.rescues == 1 else "s"]
		"ink": return "Never" if level == 0 else "%d%% of coins" % roundi(100.0 * s.ink_chance)
		"rocket": return "No fuel" if level == 0 else "%.1f s burn" % s.fuel
		"gyro": return "stall at %d°" % roundi(rad_to_deg(s.alpha_stall))
		"sail": return "Furled" if level == 0 else "push %d" % level
		"comet": return "None" if level == 0 else "%d s of x2" % roundi(s.comet_time)
	return ""
