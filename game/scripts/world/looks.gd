class_name Looks
extends RefCounted
## What each district looks like: its light through the evening, and the rules its towers are stacked by.


static func get_look(_world: int) -> Dictionary:
	return boxtown()


## World 1. Parcels and packing tape at dusk: teal sky, one warm lamp, pink and cyan tubes.
static func boxtown() -> Dictionary:
	var mid := {"bx_port": 3, "bx_club": 3, "bx_barcode": 2, "bx_comb": 3, "bx_fold": 3, "bx_eyes": 2, "bx_flats": 3, "bx_truss": 2, "bx_hang": 2}
	var crown := {"bx_crown_open": 3, "bx_crown_spool": 3, "bx_crown_dish": 3, "bx_crown_arrow": 2, "bx_sign": 1, "bx_tubes": 2}
	var base := {"bx_door": 4, "bx_flats": 2, "bx_port": 1, "bx_barcode": 1}
	return {
		"set": "boxtown",
		"pops": ["bx_lamp", "bx_parcels", "bx_vend", "bx_tree", "bx_poster", "bx_nothrow", "bx_hydrant"],
		"movers": ["bx_van", "bx_car", "bx_drone", "bx_blade", "bx_bridge"],
		"lanes": [
			{"kind": "deck", "z": 0.0, "names": ["bx_deck_a", "bx_deck_b", "bx_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.6, "gap": [7.0, 24.0], "names": {"bx_lamp": 4, "bx_tree": 3, "bx_parcels": 2, "bx_vend": 1, "bx_nothrow": 1, "bx_hydrant": 2, "bx_poster": 1}, "margin": 10.0},
			{"kind": "towers", "z": -24.0, "s": 1.0, "gap": [14.0, 46.0], "floors": [0, 3], "tall": 0.35, "base": base, "mid": mid, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [4.0, 40.0], "floors": [3, 7], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [2.0, 60.0], "floors": [4, 9], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 320.0},
		],
		"traffic": [
			{"prop": "bx_van", "z": -8.6, "n": 3, "speed": [7.0, 12.0], "road": true},
			{"prop": "bx_car", "z": -9.4, "n": 5, "speed": [10.0, 18.0], "road": true},
			{"prop": "bx_drone", "z": -14.0, "y": 14.0, "spread": 26.0, "n": 4, "speed": [2.0, 6.0], "bob": 0.8},
		],
		"zones": [
			{"at": 0.0, "top": Color("#0b2442"), "mid": Color("#177a8c"), "low": Color("#f58a5c"), "cloud": Color(0.72, 0.36, 0.42, 0.62), "stars": 0.35,
				"key": Color("#ffe6b4"), "key_m": 1.75, "amb": Color("#6fb4d8"), "amb_m": 0.46, "street": Color("#ff5c9a"), "street_m": 0.36,
				"fog": Color("#1d5f74"), "fog_a": 0.94, "fog2": Color("#b04a6a"), "fog_h": 26.0, "fog_start": 14.0, "fog_range": 270.0, "neon": 1.0},
			{"at": 0.5, "top": Color("#0d0f35"), "mid": Color("#432c7c"), "low": Color("#ff6a86"), "cloud": Color(0.52, 0.22, 0.52, 0.62), "stars": 0.7,
				"key": Color("#ffcf9f"), "key_m": 1.35, "amb": Color("#6f74e0"), "amb_m": 0.44, "street": Color("#ff4f9a"), "street_m": 0.50,
				"fog": Color("#362c74"), "fog_a": 0.94, "fog2": Color("#a8387a"), "fog_h": 30.0, "fog_start": 14.0, "fog_range": 260.0, "neon": 1.12},
			{"at": 1.0, "top": Color("#070820"), "mid": Color("#1a2060"), "low": Color("#7c3aa0"), "cloud": Color(0.20, 0.16, 0.44, 0.65), "stars": 1.0,
				"key": Color("#b4ccff"), "key_m": 1.0, "amb": Color("#4a5cc8"), "amb_m": 0.42, "street": Color("#ff3f9a"), "street_m": 0.66,
				"fog": Color("#1c2262"), "fog_a": 0.95, "fog2": Color("#74288a"), "fog_h": 34.0, "fog_start": 14.0, "fog_range": 240.0, "neon": 1.25},
		],
	}
