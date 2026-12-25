class_name Rules
extends RefCounted
## Listens to a flight: Feats does the books, this one tells the player about it.

var play: Play
var toasts: Toasts


func on_event(e: Dictionary) -> void:
	if not Feats.book(Game, e):
		return
	match e.kind:
		&"sun":
			play.stage.moon.drop_cap()
			Audio.sfx("snore", 0.6)
		&"golden_crane":
			var w := int(e.n) / 3
			var here: int = Game.d.cranes.filter(func(c: int) -> bool: return c / 3 == w).size()
			toasts.piece("Golden crane", String(Worlds.get_def(w).name), "crane_gold", "%d of 3 found here" % here)
		&"letter":
			toasts.piece("The second page", "Scrap %d of %d" % [Game.d.letters.size(), Letter.PIECES.size()], "letter", Letter.PIECES[int(e.n)])
