extends SceneTree
## Fewer pixels only where they help: machines and screens of every kind, played for three minutes each.

var passed := 0
var failed := 0


func check(ok: bool, what: String, detail := "") -> void:
	if ok:
		passed += 1
		print("  ok    ", what, "  ", detail)
	else:
		failed += 1
		print("  FAIL  ", what, "  ", detail)


## A machine: `base` ms for everything but pixels, `pixels` ms for all of them at full resolution, a screen that shows a
## finished picture only every `beat` ms (0 = whenever it likes). Returns what was seen in the last minute.
func play(base: float, pixels: float, beat: float, size := Vector2(1920, 1080), hiccups := 0.0, seconds := 180.0, b: Breath = null) -> Dictionary:
	if b == null:
		b = Breath.new()
	b.window(size)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var t := 0.0
	var changes := 0
	var late := 0
	var worst := 1.0
	var times: Array[float] = []
	while t < seconds:
		var raw := (base + pixels * b.share * b.share) * rng.randf_range(0.97, 1.03)
		var ms := raw if beat <= 0.0 else ceilf(raw / beat - 0.02) * beat
		if hiccups > 0.0 and rng.randf() < hiccups:
			ms += 700.0
		t += ms / 1000.0
		if b.took(ms / 1000.0):
			changes += 1
			if t > seconds - 60.0:
				late += 1
		worst = minf(worst, b.share)
		if t > seconds - 60.0:
			times.append(ms)
	times.sort()
	return {"share": b.share, "ms": times[times.size() / 2], "changes": changes, "late": late, "worst": worst, "b": b,
		"text": "share %.2f, %.1f ms, %d changes (%d in the last minute), lowest %.2f" % [b.share, times[times.size() / 2], changes, late, worst]}


func _init() -> void:
	var r := play(3.0, 4.0, 16.67)
	check(r.share == 1.0 and r.changes == 0, "a good machine keeps every pixel", r.text)
	r = play(2.0, 3.0, 6.94)
	check(r.share == 1.0 and r.changes == 0, "so does one with a fast screen", r.text)
	r = play(3.0, 4.0, 16.67, Vector2(1920, 1080), 0.01)
	check(r.share == 1.0 and r.changes == 0, "hiccups of most of a second change nothing", r.text)
	r = play(3.0, 4.0, 20.0)
	check(r.share == 1.0 and r.changes == 0, "a screen with fifty pictures a second", r.text)
	r = play(3.0, 4.0, 33.33)
	check(r.share == 1.0 and r.late == 0, "a phone saving power shows thirty pictures: it gets its pixels back", r.text)
	r = play(34.0, 4.0, 16.67)
	check(r.share == 1.0 and r.late == 0, "a slow processor: fewer pixels would not help it", r.text)
	r = play(4.0, 36.0, 16.67)
	check(r.ms < 17.0 and r.share < 0.7 and r.late == 0, "weak graphics find their sixty pictures and stay there", r.text)
	r = play(4.0, 15.0, 16.67)
	check(r.ms < 17.0 and r.share > 0.8 and r.late == 0, "a little too slow: gives up only a little", r.text)
	r = play(4.0, 36.0, 0.0)
	check(r.ms < 21.0 and r.late == 0, "the same without a beat", r.text)
	r = play(8.0, 120.0, 16.67)
	check(is_equal_approx(r.share, 0.5) and r.late == 0, "very weak graphics get as few pixels as there are", r.text)
	r = play(200.0, 1400.0, 0.0, Vector2(1920, 1080), 0.0, 240.0)
	check(is_equal_approx(r.share, 0.5), "a machine without graphics at all, too", r.text)
	r = play(4.0, 36.0, 16.67, Vector2(640, 360))
	check(r.share == 1.0, "a small window never gets coarse", r.text)
	r = play(4.0, 36.0, 16.67, Vector2(1280, 720))
	check(r.share >= 430.0 / 720.0 - 0.001, "a middling one keeps %d rows" % int(Breath.ROWS), r.text)
	# plugged in again, or the other program closed: the pixels come back
	r = play(4.0, 36.0, 16.67)
	var low: float = r.share
	r = play(3.0, 6.0, 16.67, Vector2(1920, 1080), 0.0, 400.0, r.b)
	check(low < 0.7 and r.share > 0.99, "when the machine has time again the pixels come back", "%.2f, then %s" % [low, r.text])
	# somebody pulls the window bigger
	var b := Breath.new()
	play(3.0, 4.0, 33.33, Vector2(800, 600), 0.0, 60.0, b)
	r = play(4.0, 60.0, 16.67, Vector2(2560, 1440), 0.0, 120.0, b)
	check(r.share < 0.7 and r.ms < 34.0, "a bigger window that costs more is noticed", r.text)
	print("%d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)
