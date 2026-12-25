class_name Looks
extends RefCounted
## What each world looks like. How it plays lives in scripts/data/worlds.gd.
##
## flats   far to near: whole sheets of scenery, drawn by shaders/flat.gdshader
## strips  narrow sheets standing on the page: grass, kerbs, waves
## zones   stretches of the world with their own light and their own props
## movers  props that move, and how

enum { PLAIN, RULED, GRID, NEWS, HALFTONE, CORRUGATED, KRAFT, SEIGAIHA, ASANOHA, BLUEPRINT, STARS, WOOD, SHEET, CHECK, WINDOW, TAPE }
enum { HILLS, MESAS, SKYLINE, WAVES, PEAKS, GRASS, BANK, KERB }


static func get_look(i: int) -> Dictionary:
	match i:
		0: return meadow()
	return meadow()


static func meadow() -> Dictionary:
	return {
		"props": "meadow",
		"flats": [
			{"z": -128.0, "kind": PEAKS, "base": 6.0, "cell": [46.0, 12.0, 27.0, 3.0], "top": "a9d8f0", "low": "e3f4f4", "grad": 24.0, "core": 0.34, "tear": 0.30, "shadow": 0.7, "shadow_a": 0.10, "fold_w": 23.0, "folds": 0.02},
			{"z": -84.0, "kind": HILLS, "base": 7.0, "w": [3.6, 88.0, 1.6, 37.0, 0.5, 15.0], "top": "8fd0d8", "low": "d2f0e4", "grad": 15.0, "core": 0.26, "tear": 0.22, "shadow": 0.6, "shadow_a": 0.14, "pat": RULED, "pat_size": 7.0, "pat_a": 0.45, "fold_w": 16.0},
			{"z": -48.0, "kind": HILLS, "base": 4.2, "w": [2.6, 61.0, 1.1, 24.0, 0.35, 9.0], "top": "84cda6", "low": "d3efb6", "grad": 10.0, "core": 0.20, "tear": 0.16, "shadow": 0.45, "shadow_a": 0.17, "pat": CHECK, "pat_size": 6.5, "pat_a": 0.34, "fold_w": 11.0},
			{"z": -26.0, "kind": HILLS, "base": 2.3, "w": [1.5, 47.0, 0.7, 19.0, 0.2, 7.0], "top": "86cf83", "low": "c9ea92", "grad": 6.0, "core": 0.14, "tear": 0.11, "shadow": 0.34, "shadow_a": 0.20, "fold_w": 8.0},
			{"z": -13.0, "kind": HILLS, "base": 1.0, "w": [0.7, 33.0, 0.35, 14.0, 0.0, 7.0], "top": "95d567", "low": "bfe67a", "grad": 3.6, "core": 0.10, "tear": 0.07, "shadow": 0.26, "shadow_a": 0.24, "fold_w": 6.0},
		],
		"strips": [
			{"z": -9.0, "kind": GRASS, "cell": [0.34, 0.30, 0.66, 1.0], "top": "a9e06a", "low": "85cb58", "grad": 0.6, "core": 0.03, "tear": 0.012, "shadow": 0.10, "shadow_a": 0.20},
			{"z": -3.6, "kind": GRASS, "cell": [0.26, 0.22, 0.48, 5.0], "top": "b2e46c", "low": "8ed05a", "grad": 0.5, "core": 0.022, "tear": 0.008, "shadow": 0.08, "shadow_a": 0.20},
			{"z": 3.1, "kind": GRASS, "cell": [0.20, 0.16, 0.42, 9.0], "top": "8fd456", "low": "66bb52", "grad": 0.42, "core": 0.018, "tear": 0.006, "shadow": 0.06, "shadow_a": 0.18},
		],
		"ground": {"near": "a9de60", "far": "93d25a", "mark": "bbe872", "style": 0},
		"block": {"top": "7cc957", "page": "fffaee", "ink": "7f9fc4"},
		"fog_start": 40.0, "fog_range": 170.0,
		"parts": {"windmill": [["rotor", Vector3(0, 5.85, 1.95)]]},
		"movers": {
			"tree_round": {"sway": 0.10}, "tree_round_b": {"sway": 0.10}, "tree_poplar": {"sway": 0.07}, "tree_pine": {"sway": 0.05}, "bush": {"sway": 0.10},
			"daisy": {"sway": 0.9}, "tulip": {"sway": 0.9}, "poppy": {"sway": 0.9},
			"rotor": {"spin": 0.9, "hinge": 0.0}, "bird": {"flap": 9.0, "hinge": 0.0, "bob": 0.4}, "ufo": {"bob": 0.7, "hinge": 0.0}, "balloon": {"bob": 0.5, "hinge": 0.0},
			"cloud_a": {"bob": 0.25, "hinge": 0.0}, "cloud_b": {"bob": 0.25, "hinge": 0.0}, "cloud_c": {"bob": 0.25, "hinge": 0.0}, "hat": {"hinge": 0.0},
		},
		"sky_lane": {"clouds": {"cloud_a": 3, "cloud_b": 2, "cloud_c": 2}, "extra": {"bird": 1}},
		"zones": [
			{"at": 0.0, "sky": ["9fd6f0", "d3eef6", "fff6df"], "sun": "ffd98a", "fog": "dff0ee", "fog_a": 0.55, "light": "ffffff",
				"front": {"daisy": 5, "tulip": 4, "": 8}, "verge": {"tulip": 5, "daisy": 5, "bush": 2, "fence": 6, "": 3},
				"yard": {"tree_round": 3, "tree_poplar": 2, "bush": 2, "": 4}, "hill1": {"tree_round_b": 3, "cottage": 1, "": 5}, "hill2": {"tree_pine": 3, "tree_poplar": 2, "": 5}},
			{"at": 0.08, "sky": ["93d0ef", "cdecf5", "fdf8e2"], "sun": "ffe09a", "fog": "dbf0ec", "fog_a": 0.55, "light": "ffffff",
				"front": {"daisy": 6, "poppy": 2, "": 9}, "verge": {"daisy": 6, "poppy": 3, "bush": 3, "": 6},
				"yard": {"tree_round": 3, "tree_round_b": 2, "bush": 3, "sheep": 2, "": 6}, "hill1": {"tree_round": 3, "tree_poplar": 2, "": 7}, "hill2": {"tree_pine": 4, "": 5}},
			{"at": 0.26, "sky": ["84c8ee", "c4e8f6", "fbf9e6"], "sun": "ffe6a8", "fog": "d6eeee", "fog_a": 0.55, "light": "ffffff",
				"front": {"tulip": 9, "": 5}, "verge": {"tulip": 12, "sign": 1, "": 4},
				"yard": {"windmill": 2, "tree_poplar": 3, "bush": 2, "": 5}, "hill1": {"windmill": 2, "tree_poplar": 3, "": 6}, "hill2": {"windmill": 1, "tree_poplar": 4, "": 5}},
			{"at": 0.44, "sky": ["8ccdee", "cfeef0", "fff3d8"], "sun": "ffdf98", "fog": "e2f1e4", "fog_a": 0.55, "light": "fffdf6",
				"front": {"daisy": 3, "": 9}, "verge": {"bush": 3, "fence": 4, "daisy": 3, "": 5},
				"yard": {"tree_round": 6, "tree_round_b": 4, "sheep": 1, "": 3}, "hill1": {"tree_round": 5, "tree_round_b": 4, "": 3}, "hill2": {"tree_round_b": 5, "": 4}},
			{"at": 0.60, "sky": ["93cdea", "d8edec", "ffeccb"], "sun": "ffd684", "fog": "ebf0dd", "fog_a": 0.55, "light": "fffaf0",
				"front": {"poppy": 3, "": 9}, "verge": {"fence": 7, "hay": 2, "poppy": 3, "": 5},
				"yard": {"barn": 2, "cow": 4, "hay": 3, "tree_round": 2, "": 4}, "hill1": {"barn": 1, "tree_pine": 3, "": 6}, "hill2": {"tree_pine": 5, "": 4}},
			{"at": 0.78, "sky": ["9acbe6", "e4eae4", "ffe2bd"], "sun": "ffcb74", "fog": "f3ecd6", "fog_a": 0.55, "light": "fff6e6",
				"front": {"tulip": 4, "daisy": 3, "": 8}, "verge": {"fence": 6, "sign": 1, "tulip": 4, "bush": 2, "": 3},
				"yard": {"cottage": 5, "tree_round": 2, "tree_poplar": 2, "bush": 2, "": 2}, "hill1": {"cottage": 4, "tree_round": 3, "": 4}, "hill2": {"cottage": 2, "tree_pine": 3, "": 4}},
			{"at": 0.94, "sky": ["a3c8e2", "efe5dc", "ffd9ae"], "sun": "ffc066", "fog": "f7e8cf", "fog_a": 0.55, "light": "fff2de",
				"front": {"tulip": 6, "": 6}, "verge": {"tulip": 6, "daisy": 4, "": 6},
				"yard": {"tree_poplar": 6, "": 4}, "hill1": {"tree_poplar": 4, "": 5}, "hill2": {"tree_pine": 4, "": 4}},
		],
	}
