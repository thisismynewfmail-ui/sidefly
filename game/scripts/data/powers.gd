class_name Powers
extends RefCounted
## Everything you can fly into. `ink` follows the colour rule: mint carries you, red pushes you,
## gold pays you, violet is rare.

const LIST: Dictionary = {
	"gust": {"name": "Gust", "ink": "mint", "low": true, "r": 2.3,
		"text": "A wave of wind rolls down the street. Stay on its shoulder and surf it.",
		"tip": "Too fast? Ease up. Falling behind? Dip the nose.",
		"early": "With Flight Controls from the workshop you can ride it much further."},
	"puff": {"name": "Cotton Puff", "ink": "mint", "low": false, "r": 2.0,
		"text": "A burst of rising fluff lifts you straight up."},
	"pinwheel": {"name": "Pinwheel", "ink": "red", "low": false, "r": 2.1,
		"text": "Fly through it for a kick of speed in the direction you are already going."},
	"cracker": {"name": "Firecracker", "ink": "red", "low": false, "r": 1.9,
		"text": "A loud, wobbly second of rocket power. Point the nose first."},
	"kite": {"name": "Runaway Kite", "ink": "mint", "low": false, "r": 2.2,
		"text": "Grab the tail and it tows you up."},
	"headline": {"name": "Extra! Extra!", "ink": "gold", "low": false, "r": 2.0,
		"text": "Front page news. Every coin pays double for a while."},
	"magnet": {"name": "Horseshoe Magnet", "ink": "gold", "low": false, "r": 2.0,
		"text": "Every coin nearby comes to you."},
	"cranes": {"name": "Crane Flock", "ink": "mint", "low": false, "r": 2.4,
		"text": "They carry you, level and safe, and pick up coins on the way."},
	"lantern": {"name": "Sky Lantern", "ink": "mint", "low": false, "r": 2.2,
		"text": "Warm air. You weigh almost nothing until it burns out."},
	"wave": {"name": "Great Wave", "ink": "mint", "low": true, "r": 2.8,
		"text": "The big one, all cellophane. Ride the wind in front of it, just above the foam."},
	"bolt": {"name": "Lightning Ink", "ink": "red", "low": false, "r": 2.0,
		"text": "Charged up: very fast, cannot stall, and coins jump to you."},
	"gear": {"name": "Wind-up Gear", "ink": "red", "low": false, "r": 2.0,
		"text": "Winds your rubber band back up, with a small kick now."},
	"comet": {"name": "Comet", "ink": "red", "low": false, "r": 2.6,
		"text": "Hold on. It is going your way."},
	"punch": {"name": "Hole Punch", "ink": "violet", "low": false, "r": 2.4,
		"text": "A hole in the sky. It comes out further along."},
	"parcel": {"name": "Special Delivery", "ink": "violet", "low": false, "r": 2.2,
		"text": "Somebody else's post. Finders keepers: a pile of coins."},
}

## Things in the air that are part of the place, not pick-ups. Shown as a help card the first time.
const PLACES: Dictionary = {
	"thermal": {"name": "Updraft", "ink": "mint", "text": "Warm air rises here. Fly through the column and let it lift you."},
	"vent": {"name": "Steam Vent", "ink": "mint", "text": "Hot air blasts out of the street. Cross it low for the hardest push."},
	"jet": {"name": "Jet Stream", "ink": "mint", "text": "A river of wind, high up. Get in and stay in."},
	"devil": {"name": "Paper Twister", "ink": "mint", "text": "It spins, it throws, it is mostly on your side."},
	"well": {"name": "Little Planet", "ink": "mint", "text": "It pulls you in. Dive past it and keep the speed."},
	"sink": {"name": "Cold Air", "ink": "ink", "text": "Air conditioners. The air sinks here: dive through quickly, do not fight it."},
	"rain": {"name": "Rain Cloud", "ink": "ink", "text": "Wet paper is heavy paper. Go around or go under fast."},
}
