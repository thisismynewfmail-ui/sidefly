class_name Papers
extends RefCounted
## What the plane is folded from. All cosmetic, except that some papers sing.

const LIST: Array[Dictionary] = [
	{"id": "letter", "name": "The Letter", "how": "Yours from the start."},
	{"id": "homework", "name": "Homework", "how": "Cross Boxtown."},
	{"id": "kraft", "name": "Parcel Paper", "how": "Cross Mixtape Mile."},
	{"id": "news", "name": "Morning News", "how": "Cross the Night Market."},
	{"id": "washi", "name": "Indigo Washi", "how": "Cross Cellophane Harbour."},
	{"id": "blueprint", "name": "Blueprint", "how": "Cross The Clockworks."},
	{"id": "stars", "name": "Star Chart", "how": "Reach the Moon."},
	{"id": "sheet", "name": "Sheet Music", "how": "Play the tune hidden in the title.", "secret": true},
	{"id": "pixel", "name": "Eight Bits", "how": "An old code still works here.", "secret": true},
	{"id": "treasure", "name": "Treasure Map", "how": "Find every golden crane in one district.", "secret": true},
	{"id": "banknote", "name": "Banknote", "how": "Hold 100,000 coins at once.", "secret": true},
	{"id": "madame", "name": "Madame's Own", "how": "Fold a fortune seven times.", "secret": true},
	{"id": "dead", "name": "Return to Sender", "how": "Work the night shift for the Moon.", "secret": true},
	{"id": "gift", "name": "Gift Wrap", "how": "Come by in late December.", "secret": true},
	{"id": "foil", "name": "Golden Crane", "how": "Find all eighteen golden cranes.", "secret": true},
	{"id": "reply", "name": "The Reply", "how": "Find every scrap of the second page.", "secret": true},
]


static func get_def(id: String) -> Dictionary:
	for p in LIST:
		if p.id == id:
			return p
	return LIST[0]
