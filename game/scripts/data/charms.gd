class_name Charms
extends RefCounted
## Special items. Each is found by doing something curious, and each changes how you fly.
## `hint` is what the logbook shows before you find it.

const LIST: Array[Dictionary] = [
	{"id": "stamp", "name": "Return Stamp", "text": "Throws to the left pay ten times over.",
		"hint": "Nobody ever throws the other way."},
	{"id": "clover", "name": "Four-Leaf Clover", "text": "One coin in eight counts twice.",
		"hint": "The traffic robot keeps something under its hat."},
	{"id": "feather", "name": "Pressed Feather", "text": "You weigh 8% less.",
		"hint": "Follow the kite all the way up."},
	{"id": "compass", "name": "Compass Rose", "text": "Points at secrets near you.",
		"hint": "Somebody left something between the giant headphones."},
	{"id": "ticket", "name": "Train Ticket", "text": "Trains wait for you, and ride further.",
		"hint": "The 4:15 tape train is never late. Are you?"},
	{"id": "whisker", "name": "Cat's Whisker", "text": "Skimming close to the ground earns coins.",
		"hint": "One awning in the market purrs."},
	{"id": "matchbook", "name": "Hotel Matchbook", "text": "Everything that burns, burns 30% longer.",
		"hint": "Night shift: one kitchen window is wide open."},
	{"id": "shell", "name": "Listening Shell", "text": "Waves and gusts carry you 35% longer.",
		"hint": "Seven gates stand in the harbour. In a row, for a reason."},
	{"id": "spout", "name": "Whale Song", "text": "Whales surface where you need them.",
		"hint": "Say hello to something enormous."},
	{"id": "eraser", "name": "Architect's Eraser", "text": "Storms cannot rub you out: no sinking air, no soaking.",
		"hint": "The clock tower strikes when you are on time."},
	{"id": "rose", "name": "Paper Rose", "text": "Streaks hold on twice as long.",
		"hint": "On a very small planet, somebody is watering something."},
	{"id": "pebble", "name": "Moon Pebble", "text": "Gravity lets go of you a little.",
		"hint": "Connect the stars in order."},
	{"id": "whistle", "name": "Crane Whistle", "text": "Wild cranes come flying to you.",
		"hint": "Bring five cranes home from a single flight."},
	{"id": "wishbone", "name": "Wishbone", "text": "Madame mends the first torn fortune of every visit. Works from the drawer, too.",
		"hint": "Madame Crease has a soft spot for losers."},
	{"id": "tooth", "name": "Paper Tooth", "text": "The Snapper keeps its mouth open longer for you.",
		"hint": "The Snapper respects those who come back for more. And more."},
]


static func get_def(id: String) -> Dictionary:
	for c in LIST:
		if c.id == id:
			return c
	return {}
