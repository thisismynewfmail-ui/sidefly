class_name Rules
extends RefCounted
## What counts as a feat. Listens to a flight and hands out stamps, special items and pieces of the letter.

var play: Play
var toasts: Toasts
var _surf := 0.0


func begin() -> void:
	_surf = 0.0


func on_event(e: Dictionary) -> void:
	match e.kind:
		&"loop":
			Game.award("loop")
			if int(e.n) >= 3:
				Game.award("loop3")
		&"recover": Game.award("stall")
		&"surf":
			if float(e.time) >= 4.0:
				Game.award("surf")
		&"wave":
			if int(e.n) >= 2:
				Game.award("surf2")
		&"skim": Game.award("skim")
		&"sun":
			if Game.award("sun"):
				play.stage.moon.drop_cap()
				Audio.sfx("snore", 0.6)
		&"edge": Game.award("edge")
		&"kite_end": Game.find_charm("feather")
		&"stars":
			Game.award("stars")
			Game.find_charm("pebble")
		&"train":
			Game.award("train")
			Game.find_charm("ticket")
		&"golden_crane":
			var n := int(e.n)
			if Game.find_crane(n):
				var here := Game.d.cranes.reduce(func(s: int, c: int) -> int: return s + (1 if c / 3 == n / 3 else 0), 0) as int
				toasts.piece("Golden crane", String(Worlds.get_def(n / 3).name), "crane_gold", "%d of 3 found here" % here)
		&"letter":
			var n := int(e.n)
			if Game.find_letter(n):
				toasts.piece("The second page", "Scrap %d of %d" % [Game.d.letters.size(), Letter.PIECES.size()], "letter", Letter.PIECES[n])
		&"charm": Game.find_charm(String(e.id))
		&"special":
			match String(e.what):
				"scarecrow": Game.find_charm("clover")
				"ufo": Game.award("ufo")
				"cat": Game.find_charm("whisker")
				"window":
					Game.award("window")
					Game.find_charm("matchbook")
				"ape": Game.award("ape")
				"rose": Game.find_charm("rose")
				"whale":
					Game.award("whale")
					Game.find_charm("spout")
				"torii":
					Game.award("torii")
					Game.find_charm("shell")
				"clock":
					Game.award("clock")
					Game.find_charm("eraser")
