class_name Toasts
extends Control
## Something was found or earned: a small card slides in from the left with its picture, stays long enough to read, leaves.

var _queue: Array[Dictionary] = []
var _now := {}
var _t := 0.0
var hush := false                     ## wait: something else is being shown
var low := 0.0                        ## 1: further down, the letter flies where the cards usually are


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	Game.awarded.connect(func(id: String) -> void:
		var a := Album.get_def(id)
		_push({"kind": "stamp", "id": id, "over": "New stamp" if not a.get("secret", false) else "Secret stamp", "title": a.name, "coins": int(a.coins), "col": Pal.VIOLET if a.get("secret", false) else Pal.BLUE}))
	Game.charm_found.connect(func(id: String) -> void:
		var c := Charms.get_def(id)
		_push({"kind": "pic", "id": "ch_" + id, "over": "Special item", "title": c.name, "text": c.text, "col": Pal.VIOLET}))
	Game.paper_found.connect(func(id: String) -> void:
		_push({"kind": "pic", "id": "plane_" + id, "over": "New paper", "title": Papers.get_def(id).name, "text": "Fold it in the hangar.", "col": Color("e08a2e")}))


func piece(title: String, over: String, pic: String, text := "") -> void:
	_push({"kind": "pic", "id": pic, "over": over, "title": title, "text": text, "col": Pal.VIOLET})


func _push(d: Dictionary) -> void:
	_queue.append(d)


func clear() -> void:
	_queue.clear()


func _process(dt: float) -> void:
	if _now.is_empty():
		if _queue.is_empty() or hush:
			if visible:
				queue_redraw()
			visible = false
			return
		_now = _queue.pop_front()
		_t = 0.0
		visible = true
		Audio.sfx("award", 0.55, 1.0 if _now.kind == "stamp" else 1.12)
	_t += dt * (1.0 if _queue.size() < 3 else 1.7)
	if _t > 3.0:
		_now = {}
	queue_redraw()


func _draw() -> void:
	if _now.is_empty():
		return
	var d := _now
	var k := Ui.pop(minf(_t / 0.35, 1.0)) * (1.0 - smoothstep(2.65, 3.0, _t))
	var title := String(d.title)
	var tw := maxf(Ui.width(Ui.BIG, title, 38), Ui.width(Ui.TEXT, String(d.get("text", "")), 26))
	var w := clampf(tw + 190.0, 360.0, size.x - 40.0)
	var y := size.y * lerpf(0.60, 0.77, low)
	var r := Rect2(-w - 30.0 + (w + 52.0) * k, y, w, 132.0)
	Ui.shadow(self, r, Vector2(6, 14), 0.5, 0.6)
	Ui.nine(self, "card", r, Color.WHITE, 0.62)
	var c := Vector2(r.position.x + 76.0, r.get_center().y)
	var spin := 0.10 * sin(_t * 9.0) * exp(-_t * 2.5) - 0.05
	draw_set_transform(c, spin, Vector2.ONE * (1.0 + 0.5 * exp(-_t * 9.0)))
	if d.kind == "stamp":
		StampArt.draw(self, Rect2(-46, -54, 92, 109), d.id, true, false, _t)
	else:
		Ui.glow(self, Vector2.ZERO, 80.0, d.col, 0.5)
		Ui.pic(self, d.id, Vector2.ZERO, 104.0)
	draw_set_transform(Vector2.ZERO)
	var x := r.position.x + 142.0
	Ui.say(self, Ui.BOLD, d.over, Vector2(x, y + 32), 25, (d.col as Color).lightened(0.45))
	Ui.say(self, Ui.BIG, title, Vector2(x, y + 65), 38, Pal.PAPER, 0.0, 0, Color.BLACK, Vector2(0, 3), Color(0, 0, 0, 0.4))
	if d.has("coins"):
		Ui.money(self, "+" + Ui.num(d.coins), Vector2(x, y + 101), 30, Color("ffd76a"), 0.0, Game.level("foil") > 0)
	elif String(d.get("text", "")) != "":
		Ui.say(self, Ui.TEXT, d.text, Vector2(x, y + 100), 26, Color(0.81, 0.87, 1.0))
