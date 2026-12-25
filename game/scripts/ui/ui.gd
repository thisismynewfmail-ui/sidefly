class_name Ui
extends RefCounted
## The cutting table: boards, paper, letters and light for every screen. All parts are photographs of real scraps
## (art/ui.py); this file knows how to stretch them without stretching their flutes.

const BIG := preload("res://assets/fonts/Shrikhand-Regular.ttf")
const TEXT := preload("res://assets/fonts/BarlowCondensed-SemiBold.ttf")
const BOLD := preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const THIN := preload("res://assets/fonts/BarlowCondensed-Medium.ttf")
const HAND := preload("res://assets/fonts/GochiHand-Regular.ttf")

## How much of each part must not stretch, measured from its front edge: left, top, right, bottom. Then: repeat sideways.
const CUT := {
	"board": [58, 58, 58, 58, true], "card": [40, 40, 40, 40, true], "paper": [30, 30, 30, 30, false], "receipt_end": [6, 6, 6, 60, true],
	"btn_base": [40, 40, 40, 40, true], "btn_face": [40, 40, 40, 40, true], "tag": [44, 24, 20, 24, false], "tile": [30, 30, 30, 30, false],
	"plate": [30, 30, 30, 30, true], "rail": [40, 20, 40, 20, false], "tape": [30, 16, 30, 16, false], "chain": [0, 0, 0, 0, false], "stick": [0, 0, 0, 0, false],
}

static var fingers := false              ## played with fingers: hints say "tap" and there is no keyboard to talk about
static var parts := {}
static var _tex := {}
static var _ink: ShaderMaterial


## "Click ..." for a mouse, "Tap ..." for fingers.
static func tap(text: String) -> String:
	return text.replace("Click", "Tap").replace("click", "tap").replace("Point at one", "Tap one") if fingers else text


static func tex(id: String) -> Texture2D:
	if not _tex.has(id):
		var p := "res://assets/ui/%s.webp" % id
		_tex[id] = load(p) if ResourceLoader.exists(p) else null
	return _tex[id]


static func info(id: String) -> Array:
	if parts.is_empty():
		var f := FileAccess.get_file_as_string("res://assets/ui/parts.json")
		var j: Variant = JSON.parse_string(f) if f != "" else null
		parts = j if j is Dictionary else {"": []}
	return parts.get(id, [100.0, 100.0, 0.0, 0.0, 1.0])


## A picture of a part or an item at a size, centred. Returns the scale used.
static func pic(ci: CanvasItem, id: String, mid: Vector2, size: float, col := Color.WHITE, turn := 0.0) -> void:
	var t := tex(id)
	if t == null or size < 0.5:
		return
	var s := t.get_size()
	var k := size / maxf(s.x, s.y)
	if turn != 0.0:                       # turned by hand: a transform set here would undo the caller's
		var h := s * k * 0.5
		var x := Vector2.from_angle(turn) * h.x
		var y := Vector2.from_angle(turn).orthogonal() * -h.y
		ci.draw_polygon([mid - x - y, mid + x - y, mid + x + y, mid - x + y], [col], [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN], t)
	else:
		ci.draw_texture_rect(t, Rect2(mid - s * k * 0.5, s * k), false, col)


## Soft shadow under a board.
static func shadow(ci: CanvasItem, r: Rect2, drop := Vector2(10, 18), alpha := 0.5, soft := 1.0) -> void:
	var t := tex("shadow")
	if t == null:
		return
	var m := 46.0 * soft
	var q := Rect2(r.position + drop - Vector2(m, m), r.size + Vector2(m, m) * 2.0)
	var c := minf(96.0 * soft, minf(q.size.x, q.size.y) * 0.5)
	var xs := [q.position.x, q.position.x + c, q.end.x - c, q.end.x]
	var ys := [q.position.y, q.position.y + c, q.end.y - c, q.end.y]
	var us := [0.0, 96.0, 192.0, 288.0]
	for j in 3:
		for i in 3:
			ci.draw_texture_rect_region(t, Rect2(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j]), Rect2(us[i], us[j], 96.0, 96.0), Color(1, 1, 1, alpha))


## Cut a part in nine and lay it over r (r is the front face; edges and flutes hang over). k makes everything finer.
static func nine(ci: CanvasItem, id: String, r: Rect2, col := Color.WHITE, k := 1.0) -> void:
	var t := tex(id)
	if t == null:
		ci.draw_rect(r, Color(0.7, 0.55, 0.3) * col)
		return
	var f := info(id)
	var w: float = f[0]
	var h: float = f[1]
	var pad: float = f[2]
	var low: float = f[3]
	var res: float = f[4]
	var cut: Array = CUT.get(id, [w * 0.33, h * 0.33, w * 0.33, h * 0.33, false])
	var fit := minf(1.0, minf(r.size.x / maxf(float(cut[0]) + float(cut[2]), 1.0) / k, r.size.y / maxf(float(cut[1]) + float(cut[3]), 1.0) / k))
	var kk := k * fit
	var sx := [0.0, pad + float(cut[0]), pad + w - float(cut[2]), w + pad * 2.0]
	var sy := [0.0, pad + float(cut[1]), pad + h - float(cut[3]), h + pad * 2.0 + low]
	var dx := [r.position.x - pad * kk, r.position.x + float(cut[0]) * kk, r.end.x - float(cut[2]) * kk, r.end.x + pad * kk]
	var dy := [r.position.y - pad * kk, r.position.y + float(cut[1]) * kk, r.end.y - float(cut[3]) * kk, r.end.y + (pad + low) * kk]
	var tall: float = (sy[2] - sy[1]) * kk                # a small part is cut from the sheet, never squeezed: squeezing blurs the flutes
	var unit: float = (sx[2] - sx[1]) * kk
	for j in 3:
		var hh: float = dy[j + 1] - dy[j]
		if hh <= 0.01:
			continue
		for i in 3:
			var ww: float = dx[i + 1] - dx[i]
			if ww <= 0.01:
				continue
			var src := Rect2(sx[i] * res, sy[j] * res, (sx[i + 1] - sx[i]) * res, (sy[j + 1] - sy[j]) * res)
			if j == 1:
				src.size.y *= minf(hh / tall, 1.0)
			if i == 1 and ww < unit * 0.75:
				src.size.x *= ww / unit
			if i == 1 and cut[4]:
				# whole copies, or one shorter cut: flutes keep their shape
				var n := maxi(1, roundi(ww / unit))
				for c in n:
					var a: float = dx[1] + ww * c / n
					ci.draw_texture_rect_region(t, Rect2(a, dy[j], ww / n, hh), src, col)
			else:
				ci.draw_texture_rect_region(t, Rect2(dx[i], dy[j], ww, hh), src, col)


# --- letters ----------------------------------------------------------------------------------------------------------------------

static func width(font: Font, s: String, size: int) -> float:
	return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


## One line of text. at is the middle left, centre or right of the letters, following align (0, 0.5, 1).
## A strip of tape with a few words on it: what a click does right now.
static func strip(ci: CanvasItem, s: String, at: Vector2, alpha := 1.0, size := 32) -> void:
	var w := width(BOLD, s, size) + 56.0
	var r := Rect2(at.x - w * 0.5, at.y - size * 0.80, w, size * 1.60)
	shadow(ci, r.grow(-3.0), Vector2(3, 7), 0.35 * alpha, 0.35)
	nine(ci, "tape", r, Color(1, 1, 1, alpha), 1.0)
	say(ci, BOLD, s, at, size, Color(Pal.INK, alpha), 0.5)


static func say(ci: CanvasItem, font: Font, s: String, at: Vector2, size: int, col: Color, align := 0.0, rim := 0, rim_col := Color.BLACK, drop := Vector2.ZERO, drop_col := Color(0, 0, 0, 0.4)) -> float:
	var w := width(font, s, size)
	var p := Vector2(at.x - w * align, at.y + (font.get_ascent(size) - font.get_descent(size)) * 0.5 - _lift(font, size))
	if drop != Vector2.ZERO:
		if rim > 0:
			ci.draw_string_outline(font, p + drop, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, rim, drop_col)
		ci.draw_string(font, p + drop, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, drop_col)
	if rim > 0:
		ci.draw_string_outline(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, rim, rim_col)
	ci.draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
	return w


## A small line that floats over the city. It brings a little dusk along, so it reads at a glance on white card and on
## neon alike. Returns its width.
static func aside(ci: CanvasItem, font: Font, s: String, at: Vector2, size: int, col: Color, align := 0.0, alpha := 1.0) -> float:
	var w := width(font, s, size)
	var r := Rect2(at.x - w * align, at.y - size * 0.34, w, size * 0.68)
	shadow(ci, r, Vector2.ZERO, 0.78 * alpha, size / 58.0)
	return say(ci, font, s, at, size, Color(col, col.a * alpha), align, ceili(size * 0.3), Color(0.07, 0.05, 0.16, 0.92 * alpha))


## Fonts sit differently in their boxes; this puts capitals in the middle.
static func _lift(font: Font, size: int) -> float:
	if font == BIG:
		return size * 0.035
	if font == HAND:
		return size * 0.02
	return size * 0.045


## Several lines, wrapped. Returns the height.
static func write(ci: CanvasItem, font: Font, s: String, r: Rect2, size: int, col: Color, align := HORIZONTAL_ALIGNMENT_LEFT, lead := 1.08) -> float:
	var y := r.position.y
	for line in lines(font, s, r.size.x, size):
		var w := width(font, line, size)
		var x := r.position.x + (0.0 if align == HORIZONTAL_ALIGNMENT_LEFT else ((r.size.x - w) * (0.5 if align == HORIZONTAL_ALIGNMENT_CENTER else 1.0)))
		ci.draw_string(font, Vector2(x, y + font.get_ascent(size)), line, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
		y += size * lead
	return y - r.position.y


static func lines(font: Font, s: String, w: float, size: int) -> PackedStringArray:
	var out := PackedStringArray()
	for para in s.split("\n"):
		var line := ""
		for word in para.split(" "):
			var t := word if line == "" else line + " " + word
			if line != "" and width(font, t, size) > w:
				out.append(line)
				line = word
			else:
				line = t
		out.append(line)
	return out


## 12345 -> 12,345
static func num(v: int) -> String:
	var s := str(absi(v))
	var o := ""
	while s.length() > 3:
		o = "," + s.right(3) + o
		s = s.left(-3)
	return ("-" if v < 0 else "") + s + o


## 1234567 -> 1.23M, for tight places
static func short(v: int) -> String:
	if v < 100000:
		return num(v)
	if v < 1000000:
		return "%.0fk" % floorf(v / 1000.0)
	return "%.2fM" % (floorf(v / 10000.0) / 100.0)


# --- light and thread -----------------------------------------------------------------------------------------------------------------

## Stitches around a rounded rectangle. They walk when `t` runs.
static func stitches(ci: CanvasItem, r: Rect2, radius: float, col: Color, t := 0.0, wide := 3.0, dash := 13.0, gap := 9.0) -> void:
	var pts := rounded(r, radius)
	var run := -fposmod(t, dash + gap)
	for i in pts.size():
		var a := pts[i]
		var b := pts[(i + 1) % pts.size()]
		var l := a.distance_to(b)
		if l < 0.01:
			continue
		var d := (b - a) / l
		var s := run
		while s < l:
			var u := maxf(s, 0.0)
			var v := minf(s + dash, l)
			if v > u:
				ci.draw_line(a + d * u, a + d * v, col, wide, true)
			s += dash + gap
		run = s - l


static func rounded(r: Rect2, radius: float, n := 5) -> PackedVector2Array:
	var o := PackedVector2Array()
	radius = maxf(minf(radius, minf(r.size.x, r.size.y) * 0.5 - 0.1), 0.05)      # never two points in one place
	for c: Array in [[Vector2(r.position.x + radius, r.position.y + radius), PI], [Vector2(r.end.x - radius, r.position.y + radius), PI * 1.5],
			[Vector2(r.end.x - radius, r.end.y - radius), 0.0], [Vector2(r.position.x + radius, r.end.y - radius), PI * 0.5]]:
		for i in n + 1:
			o.append((c[0] as Vector2) + Vector2.from_angle(float(c[1]) + PI * 0.5 * i / n) * radius)
	return o


## A glowing tube with soft light around it. fill 0..1 of its length burns.
static func tube(ci: CanvasItem, a: Vector2, b: Vector2, wide: float, col: Color, fill := 1.0, power := 1.0) -> void:
	ci.draw_line(a, b, Color(0.13, 0.12, 0.24), wide, true)
	ci.draw_line(a + Vector2(0, -wide * 0.22), b + Vector2(0, -wide * 0.22), Color(1, 1, 1, 0.10), wide * 0.2, true)
	if fill <= 0.0:
		return
	var c := a.lerp(b, clampf(fill, 0.0, 1.0))
	for q: Array in [[4.6, 0.07], [3.1, 0.12], [2.0, 0.20]]:
		ci.draw_line(a, c, Color(col, q[1] * power), wide * q[0], true)
	ci.draw_line(a, c, col, wide, true)
	ci.draw_line(a, c, col.lerp(Color.WHITE, 0.75), wide * 0.42, true)
	glow(ci, c, wide * 5.0, col, 0.55 * power)


static func glow(ci: CanvasItem, at: Vector2, r: float, col: Color, alpha := 0.6) -> void:
	var t := tex("glow")
	if t:
		ci.draw_texture_rect(t, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(col, alpha))


# --- movement ---------------------------------------------------------------------------------------------------------------------------

## Overshoots once and settles: 0 at 0, 1 at 1.
static func pop(t: float, over := 1.70158) -> float:
	if t <= 0.0:
		return 0.0
	if t >= 1.0:
		return 1.0
	var e := t - 1.0
	return 1.0 + (over + 1.0) * e * e * e + over * e * e


## A dropped thing: falls, bounces, lies.
static func drop(t: float) -> float:
	t = clampf(t, 0.0, 1.0)
	if t < 0.5:
		return t * t * 4.0
	if t < 0.78:
		var u := (t - 0.64) / 0.14
		return 1.0 - 0.10 * (1.0 - u * u)
	var v := (t - 0.89) / 0.11
	return 1.0 - 0.025 * (1.0 - v * v)


static func ease_out(t: float) -> float:
	t = 1.0 - clampf(t, 0.0, 1.0)
	return 1.0 - t * t * t


static func ease_io(t: float) -> float:
	return smoothstep(0.0, 1.0, t)


## A wooden letter tile with a key on it. Returns its width.
static func key(ci: CanvasItem, label: String, at: Vector2, h: float, down := 0.0) -> float:
	var fs := int(h * 0.62) if label.length() == 1 else int(h * 0.46)
	var w := maxf(h, width(BOLD, label, fs) + h * 0.55)
	var r := Rect2(at.x, at.y - h * 0.5 + h * 0.08 * down, w, h * 0.92)
	shadow(ci, r, Vector2(3, 7) * (1.0 - down * 0.7), 0.45, 0.28)
	nine(ci, "tile", r, Color.WHITE.lerp(Color(1.0, 0.86, 0.66), down), h / 96.0 * 0.9)
	say(ci, BOLD, label, r.get_center() + Vector2(0, 1), fs, Color(1, 1, 1, 0.35), 0.5)
	say(ci, BOLD, label, r.get_center(), fs, Color("4a2712"), 0.5)
	return w


## Coin and amount, right-aligned at `at`. Returns the width.
static func money(ci: CanvasItem, v: String, at: Vector2, size: int, col := Color("ffd76a"), align := 1.0, foil := false) -> float:
	var w := width(BIG, v, size)
	var c := size * 1.05
	var full := w + c * 1.12
	var x := at.x - full * align
	pic(ci, "coin_foil" if foil else "coin", Vector2(x + c * 0.5, at.y), c)
	say(ci, BIG, v, Vector2(x + c * 1.12, at.y), size, col, 0.0, 0, Color.BLACK, Vector2(0, size * 0.06), Color(0.05, 0.02, 0.1, 0.6))
	return full
