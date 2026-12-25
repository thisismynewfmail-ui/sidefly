class_name Scraps
extends RefCounted
## The second page: twelve torn strips of it, put back together with tape. What is still out there stays a hole.

const INK := Color("274a9e")
static var _plans := {}


## Where every strip lies on a page of this size: letter size, top edges and the torn lines between them.
static func plan(s: Vector2) -> Dictionary:
	var key := Vector2i(s)
	if _plans.has(key):
		return _plans[key]
	var edge := s.x * 0.062
	var fs := 46
	var high: Array[float] = []
	var sum := 0.0
	while fs > 12:
		high.clear()
		sum = 0.0
		for p: String in Letter.PIECES:
			var h := Ui.lines(Ui.HAND, p, s.x - edge * 2.0, fs).size() * fs * 1.10 + fs * 0.66
			high.append(h)
			sum += h
		if sum <= s.y:
			break
		fs -= 1
	var air := minf((s.y - sum) / high.size(), fs * 0.7)
	var y := (s.y - sum - air * high.size()) * 0.5
	var tops: Array[float] = [y]
	var tears: Array[PackedVector2Array] = []
	for i in high.size() + 1:
		var line := PackedVector2Array()
		var rough := 0.0 if i == 0 or i == high.size() else fs * 0.16
		var n := int(s.x / 13.0)
		for k in n + 1:
			var x := s.x * k / n
			var q := sin(x * 0.021 + i * 2.7) * 0.7 + sin(x * 0.083 + i * 5.1) * 0.35 + ((hash(i * 977 + k * 13) % 100) / 50.0 - 1.0) * 0.38
			line.append(Vector2(x, q * rough))
		tears.append(line)
		if i < high.size():
			y += high[i] + air
			tops.append(y)
	var out := {"fs": fs, "tops": tops, "tears": tears, "edge": edge, "air": air}
	if _plans.size() > 12:
		_plans.clear()
	_plans[key] = out
	return out


## piece: how many strips are there already; t: seconds since the next one set off. hints: say where the lost ones are.
static func draw(ci: CanvasItem, r: Rect2, piece := 99, t := 0.0, hints := false) -> void:
	var p := plan(r.size)
	var fs: int = p.fs
	var tops: Array = p.tops
	var n := Letter.PIECES.size()
	var got: Array = Game.d.letters
	for i in n:
		if i > piece:
			break
		var h: float = tops[i + 1] - tops[i]
		if not got.has(i):
			if i < piece:
				_hole(ci, Rect2(r.position + Vector2(p.edge * 0.5, tops[i] + 5.0), Vector2(r.size.x - p.edge, h - 10.0)), i, fs, hints)
			continue
		var k := 1.0 if i < piece else clampf(t / 0.34, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - k, 3.0)
		var mid := Vector2(r.size.x, h) * 0.5
		var turn := ((hash(i * 71) % 100) / 100.0 - 0.5) * 0.012 + (1.0 - e) * (0.22 if i % 2 else -0.22)
		var off := Vector2((hash(i * 37) % 100) / 100.0 - 0.5, 0.0) * 8.0 + Vector2(120.0 if i % 2 else -120.0, -70.0) * (1.0 - e)
		var x := Transform2D(turn, r.position + Vector2(0, tops[i]) + mid + off) * Transform2D(0.0, -mid)
		_strip(ci, x, p, i, h, r.size, e)
		ci.draw_set_transform_matrix(x)
		var s: String = Letter.PIECES[i]
		if i == piece:
			s = s.substr(0, int(maxf(t - 0.25, 0.0) / 0.032))
		Ui.write(ci, Ui.HAND, s, Rect2(p.edge, fs * 0.30 + p.air * 0.5, r.size.x - p.edge * 2.0, h), fs, Color(INK, e), HORIZONTAL_ALIGNMENT_LEFT, 1.10)
		ci.draw_set_transform(Vector2.ZERO)
	for i in range(1, n):                                                # tape goes on when both neighbours are there
		if i > piece or not got.has(i) or not got.has(i - 1):
			continue
		var k := clampf((t - 0.30) / 0.14, 0.0, 1.0) if i == piece else 1.0
		if k <= 0.0:
			continue
		var w := fs * 2.5
		var left := i % 2 == 0
		var at := r.position + Vector2(r.size.x * (0.026 if left else 0.974), tops[i])
		ci.draw_set_transform(at, PI * 0.5 + ((hash(i * 53) % 100) / 100.0 - 0.5) * 0.5, Vector2.ONE * (1.0 + (1.0 - k) * 0.6))
		Ui.nine(ci, "tape", Rect2(-w * 0.5, -fs * 0.42, w, fs * 0.84), Color(1.0, 0.97, 0.86, 0.80 * k), 0.6)
		ci.draw_set_transform(Vector2.ZERO)


static func _strip(ci: CanvasItem, x: Transform2D, p: Dictionary, i: int, h: float, page: Vector2, alpha: float) -> void:
	var up: PackedVector2Array = p.tears[i]
	var low: PackedVector2Array = p.tears[i + 1]
	var pts := PackedVector2Array()
	for q in up:
		pts.append(q + Vector2(0, 1.0))
	for k in range(low.size() - 1, -1, -1):
		pts.append(low[k] + Vector2(0, h - 1.0))
	var t := Ui.tex("paper")
	var uv := PackedVector2Array()
	for q in pts:
		uv.append(Vector2(lerpf(0.10, 0.90, q.x / page.x), lerpf(0.10, 0.90, (float(p.tops[i]) + q.y) / page.y)))
	ci.draw_set_transform_matrix(Transform2D(0.0, Vector2(3, 7)) * x)
	ci.draw_colored_polygon(pts, Color(0.08, 0.05, 0.03, 0.30 * alpha))
	ci.draw_set_transform_matrix(x)
	var c := 0.965 + (hash(i * 19) % 100) / 100.0 * 0.035
	ci.draw_polygon(pts, [Color(c, c * 0.975, c * 0.92, alpha)], uv, t)
	if i > 0:                                                            # where paper tears it shows its white core
		ci.draw_polyline(_shift(up, 3.0), Color(1, 1, 1, 0.85 * alpha), 3.6, true)
	if i < Letter.PIECES.size() - 1:
		ci.draw_polyline(_shift(low, h - 3.6), Color(1, 1, 1, 0.75 * alpha), 3.2, true)
		ci.draw_polyline(_shift(low, h - 0.6), Color(0.30, 0.20, 0.10, 0.42 * alpha), 1.6, true)


static func _shift(line: PackedVector2Array, y: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for q in line:
		out.append(q + Vector2(0, y))
	return out


static func _hole(ci: CanvasItem, q: Rect2, i: int, fs: int, hints: bool) -> void:
	ci.draw_colored_polygon(Ui.rounded(q, minf(9.0, q.size.y * 0.4)), Color(0.10, 0.06, 0.03, 0.20))
	Ui.stitches(ci, q, minf(9.0, q.size.y * 0.4), Color(1.0, 0.93, 0.75, 0.55), 0.0, 2.4, 11.0, 8.0)
	if hints:
		var where := String(Worlds.LIST[i / 2].name) if i / 2 <= Game.d.unlocked else "a place you haven't seen"
		Ui.say(ci, Ui.TEXT, "lost somewhere in " + where, Vector2(q.position.x + 22.0, q.get_center().y), int(fs * 0.82), Color(1.0, 0.95, 0.82, 0.92))


## The answer: one clean sheet, written slowly.
static func reply(ci: CanvasItem, r: Rect2, chars := 9999) -> void:
	Ui.shadow(ci, r, Vector2(8, 16), 0.45, 0.8)
	Ui.nine(ci, "paper", r, Color("fffaf0"), 1.2)
	var e := r.size.x * 0.10
	var fs := 46
	while fs > 14 and Ui.lines(Ui.HAND, Letter.REPLY, r.size.x - e * 2.0, fs).size() * fs * 1.16 > r.size.y - e * 1.5:
		fs -= 1
	Ui.write(ci, Ui.HAND, Letter.REPLY.substr(0, chars), Rect2(r.position + Vector2(e, e * 0.75), Vector2(r.size.x - e * 2.0, r.size.y)), fs, Color("7a4a12"), HORIZONTAL_ALIGNMENT_LEFT, 1.16)
