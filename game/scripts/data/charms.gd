class_name Charms
extends RefCounted
## Special items. Each is found by doing something curious, and each changes how you fly.
## `hint` is what the logbook shows before you find it.

const LIST: Array[Dictionary] = [
	{"id": "stamp", "name": "Return Stamp", "text": "Throws to the left pay ten times over.",
		"hint": "Nobody ever throws the other way."},
	{"id": "clover", "name": "Four-Leaf Clover", "text": "One coin in eight counts twice.",
		"hint": "The scarecrow keeps something under its hat."},
	{"id": "feather", "name": "Pressed Feather", "text": "You weigh 8% less.",
		"hint": "Follow the kite all the way up."},
	{"id": "compass", "name": "Compass Rose", "text": "Points at secrets near you.",
		"hint": "Something is parked under the natural arch."},
	{"id": "ticket", "name": "Train Ticket", "text": "Trains wait for you, and ride further.",
		"hint": "Miss the canyon floor. Catch the 4:15."},
	{"id": "whisker", "name": "Cat's Whisker", "text": "Skimming close to the ground earns coins.",
		"hint": "One rooftop in the city purrs."},
	{"id": "matchbook", "name": "Hotel Matchbook", "text": "Everything that burns, burns 30% longer.",
		"hint": "Night shift: one window is wide open."},
	{"id": "shell", "name": "Listening Shell", "text": "Waves and gusts carry you 35% longer.",
		"hint": "Pass through the gates in the sea, one after another."},
	{"id": "spout", "name": "Whale Song", "text": "Whales surface where you need them.",
		"hint": "Say hello to something enormous."},
	{"id": "eraser", "name": "Architect's Eraser", "text": "Storms cannot rub you out: no sinking air, no soaking.",
		"hint": "The clock tower strikes when you are on time."},
	{"id": "rose", "name": "Paper Rose", "text": "Streaks hold on twice as long.",
		"hint": "On a very small planet, somebody is watering something."},
	{"id": "pebble", "name": "Moon Pebble", "text": "Gravity lets go of you a little.",
		"hint": "Connect the stars in order."},
]


static func get_def(id: String) -> Dictionary:
	for c in LIST:
		if c.id == id:
			return c
	return {}
