class_name StampArt
extends RefCounted
## Draws the commemorative stamps: perforated paper, a printed field, a picture or a number, an ink postmark.

## id -> [colour of the field, kind, what]
const ART := {
	"first": ["3f7fd8", "pic", "plane_letter"], "m100": ["e8543f", "txt", "100"], "m250": ["e8543f", "txt", "250"], "m500": ["c93a68", "txt", "500"],
	"m1000": ["8b4fe0", "txt", "1 km"], "m2500": ["5d2fa8", "txt", "2.5 km"], "crisp": ["eeb033", "pic", "star"], "crisp3": ["eeb033", "three", "star"],
	"loop": ["2bc4a6", "loop", 1], "loop3": ["2bc4a6", "loop", 3], "stall": ["d07a3c", "leaf", 0], "surf": ["2bc4a6", "pic", "pw_gust"], "surf2": ["178f9e", "pic", "pw_wave"],
	"skim": ["7a8699", "skim", 0], "streak20": ["eeb033", "pic", "coin"], "streak60": ["d99a1c", "pic", "up_foil"], "high60": ["3f7fd8", "up", "60"],
	"express": ["c23a2a", "pic", "medal_3"], "world0": ["123c5c", "map", "boxtown"], "world1": ["5a2a74", "map", "mixtape"], "world2": ["7c2440", "map", "market"],
	"world3": ["14586a", "map", "harbour"], "world4": ["5c4324", "map", "clockworks"], "world5": ["1b1c4c", "pic", "moon"], "maxed": ["e8543f", "txt", "MAX"],
	"left": ["8b4fe0", "pic", "ch_stamp"], "home": ["2c2f63", "window", 0], "m42": ["8b4fe0", "txt", "42"], "m404": ["5a6390", "txt", "404"], "round": ["3f7fd8", "txt", "00"],
	"dart": ["e8543f", "turn", 1.35], "upside": ["2bc4a6", "turn", 3.05], "short": ["7a8699", "txt", "< 5"], "sun": ["1b1c4c", "pic", "moon_cap"],
	"ufo": ["2c7a5a", "pic", "res_ufo"], "train": ["c93a68", "pic", "ch_ticket"], "window": ["7c2440", "pic", "ch_matchbook"], "ape": ["c23a2a", "pic", "res_ape"],
	"whale": ["14586a", "pic", "ch_spout"], "torii": ["e8543f", "pic", "res_torii"], "clock": ["5c4324", "pic", "res_clock"], "edge": ["123c5c", "pic", "res_edge"], "dark": ["2a2140", "pic", "res_dark"],
	"stars": ["1b1c4c", "dots", 0], "tune": ["eeb033", "pic", "g_music"], "code": ["2c7a5a", "txt", "B A"], "nap": ["2c2f63", "txt", "z z z"],
	"cranes1": ["8b4fe0", "pic", "crane_gold"], "cranes18": ["5d2fa8", "pic", "plane_foil"], "letter": ["3f7fd8", "pic", "letter"],
	"dead": ["b8432f", "pic", "res_crumple"], "fortune": ["8b4fe0", "pic", "mad_shut"], "vee": ["3f7fd8", "vee", 5], "seven": ["d99a1c", "folds", 7], "house": ["c23a2a", "torn", 0], "snap3": ["c93a68", "pic", "snapper"],
}


const MIDDLE := {"boxtown": 0.62, "mixtape": 0.40, "market": 0.50, "harbour": 0.42, "clockworks": 0.5}      ## where in the skyline to look
static var _maps := {}


static func paper(ci: CanvasItem, r: Rect2, col := Color.WHITE) -> void:
	var t := Ui.tex("stamp")
	if t == null:
		ci.draw_rect(r, col)
		return
	var i := Ui.info("stamp")
	var s := r.size.x / float(i[0])
	ci.draw_texture_rect(t, Rect2(r.position - Vector2(i[2], i[2]) * s, Vector2(float(i[0]) + 2.0 * float(i[2]), float(i[1]) + 2.0 * float(i[2]) + float(i[3])) * s), false, col)


## Ink on paper: the grain shows through.
static func field(ci: CanvasItem, r: Rect2, col: Color) -> void:
	var t := Ui.tex("stamp")
	if t == null:
		ci.draw_rect(r, col)
		return
	var s := t.get_size()
	ci.draw_texture_rect_region(t, r, Rect2(s * Vector2(0.16, 0.14), Vector2(s.x * 0.68, minf(s.x * 0.68 * r.size.y / r.size.x, s.y * 0.72))), col)


## A whole stamp in r (its proportions are 264 to 312).
static func draw(ci: CanvasItem, r: Rect2, id: String, found := true, secret := false, t := 0.0) -> void:
	var u := r.size.x / 264.0
	paper(ci, r, Color.WHITE if found else Color(0.40, 0.38, 0.56))
	var a: Array = ART.get(id, ["3f7fd8", "pic", "star"])
	var f := Rect2(r.position + Vector2(24, 24) * u, Vector2(r.size.x - 48.0 * u, r.size.y - 48.0 * u))
	var c := f.get_center()
	if not found:
		field(ci, f, Color(0.27, 0.26, 0.44))
		if secret:
			Ui.say(ci, Ui.BIG, "?", c, int(150 * u), Color(0.42, 0.40, 0.62), 0.5)
		return
	field(ci, f, Color(String(a[0])))
	for i in 10:
		var an := t * 0.1 + TAU * i / 10.0
		var p := PackedVector2Array([c])
		for e: float in [an, an + TAU / 20.0]:
			var v := Vector2.from_angle(e)
			p.append(c + v * minf(f.size.x * 0.5 / maxf(absf(v.x), 0.001), f.size.y * 0.5 / maxf(absf(v.y), 0.001)))
		ci.draw_colored_polygon(p, Color(1, 1, 1, 0.09))
	var white := Color(1, 1, 1, 0.92)
	match String(a[1]):
		"pic":
			Ui.pic(ci, a[2], c + Vector2(5, 8) * u, 190 * u, Color(0.05, 0.03, 0.14, 0.35))
			Ui.pic(ci, a[2], c, 190 * u)
		"three":
			for i in 3:
				Ui.pic(ci, a[2], c + Vector2((i - 1) * 58, [22, -40, 22][i]) * u, 104 * u)
		"txt", "up":
			var s := String(a[2])
			var fs := int(120 * u)
			while Ui.width(Ui.BIG, s, fs) > f.size.x - 30 * u and fs > 8:
				fs -= 1
			Ui.say(ci, Ui.BIG, s, c, fs, white, 0.5, 0, Color.BLACK, Vector2(0, 6 * u), Color(0, 0, 0, 0.3))
			if a[1] == "up":
				ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -104) * u, c + Vector2(26, -72) * u, c + Vector2(-26, -72) * u]), white)
		"turn":
			Ui.pic(ci, "plane_letter", c, 190 * u, Color.WHITE, float(a[2]))
		"map":
			if not _maps.has(a[2]):                              # kept: a picture that is let go of while it is on screen turns white
				_maps[a[2]] = load("res://assets/map/%s_far.webp" % a[2])
			var tx: Texture2D = _maps[a[2]]
			var s := tx.get_size()
			var h := f.size.y * 0.97
			var w := s.y * f.size.x / h                          # as much of the skyline as fits
			ci.draw_texture_rect_region(tx, Rect2(f.position + Vector2(0, f.size.y - h), Vector2(f.size.x, h)), Rect2(s.x * MIDDLE.get(a[2], 0.5) - w * 0.5, 0, w, s.y))
		"loop":
			for k in int(a[2]):
				var o := c + Vector2((k - (int(a[2]) - 1) * 0.5) * 46, 8) * u
				var q := PackedVector2Array()
				for i in 25:
					q.append(o + Vector2(sin(TAU * i / 24.0) * 46, cos(TAU * i / 24.0) * 58) * u)
				ci.draw_polyline(q, white, 7 * u, true)
			Ui.pic(ci, "plane_letter", c + Vector2(60, -52) * u, 96 * u, Color.WHITE, -0.7)
		"leaf":
			var q := PackedVector2Array()
			for i in 30:
				q.append(c + Vector2(sin(i * 0.42) * (56 - i * 0.6), -86 + i * 5.2) * u)
			ci.draw_polyline(q, white, 6 * u, true)
			Ui.pic(ci, "plane_letter", c + Vector2(6, 74) * u, 110 * u, Color.WHITE, 0.35)
		"skim":
			for i in 4:
				ci.draw_line(c + Vector2(-86 + i * 14, 34 + i * 14) * u, c + Vector2(10 + i * 22, 34 + i * 14) * u, white, 6 * u, true)
			Ui.pic(ci, "plane_letter", c + Vector2(16, -14) * u, 150 * u)
		"dots":
			var pts := [Vector2(-70, 50), Vector2(-34, -10), Vector2(8, 16), Vector2(40, -60), Vector2(78, -34)]
			for i in 4:
				ci.draw_line(c + pts[i] * u, c + pts[i + 1] * u, Color(1, 1, 1, 0.55), 4 * u, true)
			for q: Vector2 in pts:
				Ui.pic(ci, "star", c + q * u, 46 * u)
		"vee":                                                   # home in formation
			for i in int(a[2]):
				var k := (i + 1) / 2
				var at := c + Vector2(66 - k * 33, -8 + (k * 25 if i % 2 else -k * 25)) * u
				Ui.pic(ci, "crane", at + Vector2(3, 5) * u, 58 * u, Color(0.05, 0.03, 0.14, 0.35))
				Ui.pic(ci, "crane", at, 58 * u)
		"folds":                                                 # half, and half again, and again
			var q := Vector2(186, 132) * u
			var col := [Color("fff6df"), Color("f3b73a")]
			var at := c - q * 0.5
			for i in int(a[2]) + 1:
				var b := Rect2(at, q)
				ci.draw_rect(Rect2(b.position + Vector2(3, 5) * u, b.size), Color(0.2, 0.1, 0, 0.22))
				ci.draw_rect(b, col[i % 2])
				if i % 2 == 0: q.x *= 0.5
				else: q.y *= 0.5
		"torn":
			for s: float in [-1.0, 1.0]:
				var e := PackedVector2Array([Vector2(78 * s, 52), Vector2(78 * s, -52)])
				for i in 9:
					e.append(Vector2((5 if i % 2 else -7) + 2 * s, -52 + 13 * i))
				var tf := Transform2D(0.20 * s, c + Vector2(15 * s, 10 * s) * u)
				var r2 := PackedVector2Array()
				for p2 in e:
					r2.append(tf * (p2 * u))
				ci.draw_colored_polygon(Transform2D(0.0, Vector2(4, 7) * u) * r2, Color(0.1, 0, 0, 0.28))
				ci.draw_colored_polygon(r2, Color("fff3dc"))
				ci.draw_line(tf * (Vector2(64 * s, -14) * u), tf * (Vector2(24 * s, -14) * u), Color("c23a2a"), 6 * u, true)
				ci.draw_line(tf * (Vector2(64 * s, 10) * u), tf * (Vector2(34 * s, 10) * u), Color(Pal.INK, 0.4), 5 * u, true)
		"window":
			ci.draw_rect(Rect2(c - Vector2(58, 78) * u, Vector2(116, 150) * u), Color("ffd76a"))
			for s: float in [-1.0, 1.0]:
				ci.draw_colored_polygon(PackedVector2Array([c + Vector2(58 * s, -78) * u, c + Vector2(6 * s, -78) * u, c + Vector2(34 * s, 10) * u, c + Vector2(30 * s, 72) * u, c + Vector2(58 * s, 72) * u]), Color("f0a020"))
			ci.draw_rect(Rect2(c - Vector2(66, 86) * u, Vector2(132, 166) * u), white, false, 9 * u)
			Ui.pic(ci, "plane_letter", c + Vector2(10, 44) * u, 92 * u)
	ci.draw_rect(f.grow(-6 * u), Color(1, 1, 1, 0.55), false, maxf(1.5, 2.5 * u))
