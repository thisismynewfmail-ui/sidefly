class_name Papers
extends RefCounted
## What the plane is folded from. All cosmetic, except that some papers sing.

const LIST: Array[Dictionary] = [
	{"id": "letter", "name": "The Letter", "how": "Yours from the start."},
	{"id": "homework", "name": "Homework", "how": "Finish Ruled Meadow."},
	{"id": "kraft", "name": "Parcel Paper", "how": "Finish Cardboard Canyon."},
	{"id": "news", "name": "Morning News", "how": "Finish Newsprint City."},
	{"id": "washi", "name": "Indigo Washi", "how": "Finish Washi Sea."},
	{"id": "blueprint", "name": "Blueprint", "how": "Finish Blueprint Heights."},
	{"id": "stars", "name": "Star Chart", "how": "Reach the Moon."},
	{"id": "sheet", "name": "Sheet Music", "how": "Play the tune hidden in the title.", "secret": true},
	{"id": "pixel", "name": "Eight Bits", "how": "An old code still works here.", "secret": true},
	{"id": "treasure", "name": "Treasure Map", "how": "Find every golden crane in one world.", "secret": true},
	{"id": "banknote", "name": "Banknote", "how": "Hold 100,000 coins at once.", "secret": true},
	{"id": "gift", "name": "Gift Wrap", "how": "Come by in late December.", "secret": true},
	{"id": "foil", "name": "Golden Crane", "how": "Find all eighteen golden cranes.", "secret": true},
	{"id": "reply", "name": "The Reply", "how": "Find every piece of the letter.", "secret": true},
]


static func get_def(id: String) -> Dictionary:
	for p in LIST:
		if p.id == id:
			return p
	return LIST[0]
