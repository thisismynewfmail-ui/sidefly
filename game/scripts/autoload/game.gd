extends Node
## Everything that is remembered between throws and between evenings: coins, progress, upgrades, finds, settings.
## Screens read from here and call the few verbs below; nothing else writes to the save.

signal coins_changed(value: int, delta: int)
signal awarded(id: String)            ## a commemorative stamp
signal charm_found(id: String)
signal paper_found(id: String)
signal bought(id: String, level: int)
signal flock_changed(n: int, delta: int)
signal settings_changed

const PATH := "user://par_avion.json"
const WORLDS := 7                     ## six districts and Beyond the Map

const DEFAULTS := {
	"v": 1, "coins": 0, "coins_total": 0, "coins_picked": 0,
	"world": 0, "unlocked": 0,
	"x": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],              # where the letter lies in each world
	"throws": [0, 0, 0, 0, 0, 0, 0],                        # throws used on this crossing
	"class": [0, 0, 0, 0, 0, 0, 0],                         # best postal class
	"crossed": [0, 0, 0, 0, 0, 0, 0],
	"world_best": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
	"pins": [[], [], [], [], [], [], []],                   # where the letter came down on this crossing
	"best": 0.0, "far": 0.0, "round": 0, "throws_total": 0, "distance_total": 0.0, "time": 0.0,
	"levels": {}, "charms": [], "worn": [], "papers": ["letter"], "paper": "letter",
	"album": [], "letters": [], "cranes": [], "seen": {}, "news": [],
	"crisp_run": 0, "intro": false, "finished": false, "reply": false,
	"flock": 0, "flock_total": 0,                           # wild cranes: what Madame Crease eats
	"sitting": 0,                                           # fortunes she sold since the letter last flew
	"fortunes": {},                                         # what she foretold, and for how many more throws
	"offer": 0, "gratis": 0,                                # per cent off the next stamp; stamps for nothing
	"beacons": [],                                          # hidden things a little bird has told us about
	"table": {},                                            # a game that is not over yet
	"fold_log": {},                                         # fortune -> most folds it was ever kept at
	"on_house": 0, "told": 0, "torn": 0, "torn_row": 0, "mended": -1, "folds_best": 0,
	"pay": 0.0,                                             # what a throw brings these days
	"night_best": 0.0,                                      # the quickest night shift, seconds
	"set": {"music": 0.75, "sfx": 0.9, "shake": 1.0, "calm": false, "quality": "auto", "sharp": 1.0, "invert": false, "aim": 0.45},
}

var d := {}
var fresh := true                     ## no journey yet
var can_save := true                  ## tests and tools switch this off
var dice := RandomNumberGenerator.new()
var settled := {}                     ## what lay on Madame's table when the lights went out, paid out since
var refund := 0                       ## coins given back for stamps that no longer exist
var _dirty := false


func _ready() -> void:
	reset_to_defaults()
	if can_save:
		load_all()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		save()


# --- Keeping it ----------------------------------------------------------------------------------------------

func reset_to_defaults() -> void:
	d = DEFAULTS.duplicate(true)
	fresh = true


## Start again, but keep how the player likes the volume.
func new_journey() -> void:
	var s: Dictionary = d.set
	reset_to_defaults()
	d.set = s
	_dirty = true
	save()
	coins_changed.emit(0, 0)


func load_all() -> void:
	if not FileAccess.file_exists(PATH):
		return
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if not (j is Dictionary):
		return
	for k: String in DEFAULTS:
		if not j.has(k):
			continue
		var want: Variant = DEFAULTS[k]
		var got: Variant = j[k]
		if want is Dictionary and got is Dictionary:
			var m: Dictionary = (want as Dictionary).duplicate(true)
			m.merge(got, true)
			d[k] = m
		elif want is Array and got is Array:
			d[k] = got
			if want.size() and got.size() != want.size() and want[0] is float or want.size() == WORLDS and got.size() != WORLDS:
				d[k] = want.duplicate()
		elif want is int and (got is float or got is int):
			d[k] = int(got)
		elif typeof(want) == typeof(got):
			d[k] = got
	for k: String in ["throws", "class", "crossed", "letters", "cranes"]:   # JSON only knows floats
		d[k] = (d[k] as Array).map(func(v: Variant) -> int: return int(v))
	for i in range(1, int(d.levels.get("steer", 0))):                       # steering used to be five stamps, each three times the last
		refund += Upgrades.friendly(320.0 * pow(3.0, i))
	d.coins += refund
	for k: String in d.levels:
		d.levels[k] = clampi(int(d.levels[k]), 0, int(Upgrades.get_def(k).get("max", 0)))
	d.pins = (d.pins as Array).map(func(v: Variant) -> Array: return v if v is Array else [])
	for k: String in d.fold_log.keys():
		d.fold_log[k] = int(d.fold_log[k])
	for k: String in d.fortunes.keys():
		d.fortunes[k] = int(d.fortunes[k])
		if d.fortunes[k] <= 0 or Fortunes.get_def(k).is_empty():
			d.fortunes.erase(k)
	d.world = clampi(d.world, 0, WORLDS - 1)
	d.unlocked = clampi(d.unlocked, 0, WORLDS - 1)
	fresh = d.throws_total == 0
	if refund > 0:
		_dirty = true
	settle()


func save() -> void:
	if not can_save or not _dirty:
		return
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(d))
		f.close()
		_dirty = false


func touch() -> void:
	_dirty = true
	fresh = false


# --- Money ---------------------------------------------------------------------------------------------------

func coins() -> int:
	return d.coins


func earn(v: int) -> void:
	if v == 0:
		return
	d.coins += v
	d.coins_total += maxi(v, 0)
	touch()
	coins_changed.emit(d.coins, v)
	if d.coins >= 100000:
		find_paper("banknote")


func level(id: String) -> int:
	return int(d.levels.get(id, 0))


func full_price(id: String) -> int:
	return Upgrades.price(id, level(id))


## What it costs today: a fortune may have made the next stamp cheaper, or free.
func price(id: String) -> int:
	if d.gratis > 0:
		return 0
	var p := full_price(id)
	return p if d.offer <= 0 else Upgrades.friendly(p * (100 - int(d.offer)) / 100.0)


## What the stamp sheet shows: every upgrade of the worlds reached so far. Madame's tool only once one has met her.
func on_sale() -> Array[Dictionary]:
	return Upgrades.LIST.filter(func(u: Dictionary) -> bool: return int(u.world) <= mini(d.unlocked, 5) and known(u))


func known(u: Dictionary) -> bool:
	return not u.get("met", false) or d.told > 0


func maxed(id: String) -> bool:
	return level(id) >= int(Upgrades.get_def(id).max)


func affordable(id: String) -> bool:
	return not maxed(id) and d.coins >= price(id)


func buy(id: String) -> bool:
	if not affordable(id):
		return false
	var p := price(id)
	d.coins -= p
	if d.gratis > 0:
		d.gratis -= 1
	else:
		d.offer = 0
	d.levels[id] = level(id) + 1
	touch()
	coins_changed.emit(d.coins, -p)
	bought.emit(id, level(id))
	if maxed(id) and int(Upgrades.get_def(id).max) > 1:
		award("maxed")
	return true


func stats() -> PlaneStats:
	return PlaneStats.build(d.levels, d.worn, d.fortunes)


# --- Finds ----------------------------------------------------------------------------------------------------

## A commemorative stamp for the album. Pays once.
func award(id: String) -> bool:
	if d.album.has(id):
		return false
	var a := Album.get_def(id)
	if a.is_empty():
		push_warning("no such stamp: " + id)
		return false
	d.album.append(id)
	_news("album:" + id)
	earn(int(a.coins))
	touch()
	awarded.emit(id)
	return true


func has_charm(id: String) -> bool:
	return d.charms.has(id)


## How many charms the letter can wear.
func slots() -> int:
	return 1 + (1 if d.unlocked >= 3 else 0) + (1 if d.unlocked >= 5 else 0)


func find_charm(id: String) -> bool:
	if d.charms.has(id):
		return false
	d.charms.append(id)
	if d.worn.size() < slots():
		d.worn.append(id)
	_news("charm:" + id)
	touch()
	charm_found.emit(id)
	return true


func wear(id: String, on: bool) -> void:
	d.worn.erase(id)
	if on and d.charms.has(id):
		while d.worn.size() >= slots():
			d.worn.pop_front()
		d.worn.append(id)
	touch()


func find_paper(id: String) -> bool:
	if d.papers.has(id):
		return false
	d.papers.append(id)
	_news("paper:" + id)
	touch()
	paper_found.emit(id)
	return true


func use_paper(id: String) -> void:
	if d.papers.has(id):
		d.paper = id
		touch()


func find_letter(n: int) -> bool:
	if d.letters.has(n):
		return false
	d.letters.append(n)
	_news("letter:%d" % n)
	touch()
	if d.letters.size() == Letter.PIECES.size():
		award("letter")
		find_paper("reply")
	return true


func find_crane(n: int) -> bool:
	if d.cranes.has(n):
		return false
	d.cranes.append(n)
	_news("crane:%d" % n)
	touch()
	award("cranes1")
	var w := n / 3
	if range(w * 3, w * 3 + 3).all(func(i: int) -> bool: return d.cranes.has(i)):
		find_paper("treasure")
	if d.cranes.size() >= 18:
		award("cranes18")
		find_paper("foil")
	return true


func _news(k: String) -> void:
	if not d.news.has(k):
		d.news.append(k)


## Anything new in the logbook under this prefix?
func news(prefix := "") -> int:
	return d.news.reduce(func(n: int, k: String) -> int: return n + (1 if k.begins_with(prefix) else 0), 0)


func read_news(prefix: String) -> void:
	d.news = d.news.filter(func(k: String) -> bool: return not k.begins_with(prefix))
	touch()


## True the first time it is asked, and remembered.
func first_time(key: String) -> bool:
	if d.seen.has(key):
		return false
	d.seen[key] = true
	touch()
	return true


# --- Madame Crease -------------------------------------------------------------------------------------------------

func add_birds(n: int) -> void:
	if n == 0:
		return
	d.flock = maxi(d.flock + n, 0)
	d.flock_total += maxi(n, 0)
	touch()
	flock_changed.emit(d.flock, n)


## The first fortune in every new district is on the house.
func house_treat() -> bool:
	return d.unlocked > d.on_house


## What she eats for the next one. The first after a flight costs three, every further one twice as many.
func birds_needed() -> int:
	return Fortunes.cost(d.sitting)


func can_fold() -> bool:
	return house_treat() or d.flock >= birds_needed()


func fold_luck() -> float:
	return Fortunes.luck(d.cranes.size(), level("bone"), d.torn_row)


## One layer of Pocket Money: a seventh of what a throw brings these days.
func fold_base() -> int:
	return maxi(Upgrades.friendly(d.pay * 0.15), 10)


## Cranes for four flaps. Returns the four fortunes that lie there, or nothing.
func deal() -> Array[String]:
	if not can_fold():
		return []
	var paid := 0
	if house_treat():
		d.on_house = d.unlocked
	else:
		paid = birds_needed()
		add_birds(-paid)
		d.sitting += 1
	var without: Array[String] = []
	if hidden_spots().is_empty():
		without.append("secret")
	if on_sale().all(func(u: Dictionary) -> bool: return maxed(u.id)):
		without.append("offer")
	var four := Fortunes.draw_four(dice, without)
	d.table = {"four": four, "paid": paid}
	touch()
	save()
	return four


## Under which flap did you look?
func pick_fortune(id: String) -> void:
	d.table = {"id": id, "n": 0, "base": fold_base(), "left": hidden_spots().size()}
	d.told += 1
	touch()
	save()


## One more fold: "held", "seven", "mended" (somebody brought tape) or "torn". Settled and saved before anybody sees it.
func fold() -> String:
	var t: Dictionary = d.table
	if not t.has("id") or int(t.n) >= Fortunes.FOLDS:
		return ""
	var out := "held"
	if dice.randf() < Fortunes.hold(int(t.n), fold_luck()):
		t.n = int(t.n) + 1
		d.folds_best = maxi(d.folds_best, t.n)
		if t.n >= Fortunes.FOLDS:
			out = "seven"
	elif has_charm("wishbone") and int(d.mended) != d.throws_total:
		d.mended = d.throws_total
		out = "mended"
	else:
		out = "torn"
		d.table = {}
		d.torn += 1
		d.torn_row += 1
		if d.torn_row == 3:
			award("house")
			find_charm("wishbone")
	touch()
	save()
	return out


## Take what lies on the table.
func keep() -> Dictionary:
	var t: Dictionary = d.table
	d.table = {}
	if not t.has("id"):
		return {}
	var id: String = t.id
	var n := int(t.n)
	var a := Fortunes.amount(id, n, int(t.base), int(t.left))
	var out := {"id": id, "n": n, "amount": a, "say": Fortunes.say(id, n, int(t.base), int(t.left))}
	match String(Fortunes.get_def(id).get("kind", "")):
		"coins": earn(a)
		"cranes": add_birds(a)
		"throws": d.fortunes[id] = int(d.fortunes.get(id, 0)) + a
		"secret": out.lit = _light(a)
		"offer":
			if a >= 100:
				d.gratis += a / 100
			else:
				d.offer += a
				if d.offer >= 100:
					d.offer = 0
					d.gratis += 1
	d.torn_row = 0
	d.fold_log[id] = maxi(int(d.fold_log.get(id, 0)), n)
	award("fortune")
	if n >= Fortunes.FOLDS:
		award("seven")
		find_paper("madame")
	touch()
	save()
	return out


## The lights went out in the middle of a game: nothing is lost.
func settle() -> void:
	if d.table.is_empty():
		return
	if d.table.has("id"):
		settled = keep()
		return
	var paid := int(d.table.get("paid", 0))
	d.table = {}
	if paid > 0:
		add_birds(paid)
		d.flock_total -= paid                             # they only came back
		d.sitting = maxi(d.sitting - 1, 0)
	else:
		d.on_house = d.unlocked - 1


## Things nobody has found yet and no beacon stands over, nearest district first: [key, world, x].
func hidden_spots() -> Array[Array]:
	var out: Array[Array] = []
	for step in 6:
		var w: int = (mini(d.world, 5) + step) % 6
		if w > d.unlocked:
			continue
		var len_ := world_length(w)
		for i in 3:
			if not d.cranes.has(w * 3 + i):
				out.append(["crane:%d" % (w * 3 + i), w, LevelGen.CRANES[w][i][0] * len_])
		for i in 2:
			if not d.letters.has(w * 2 + i):
				out.append(["letter:%d" % (w * 2 + i), w, LevelGen.LETTERS[w][i][0] * len_])
	return out.filter(func(s: Array) -> bool: return not d.beacons.has(s[0]))


## Beacons over the next n hidden things, first the ones still ahead of the letter. Returns the spots.
func _light(n: int) -> Array[Array]:
	var l := hidden_spots()
	var here: float = d.x[mini(d.world, 5)]
	l.sort_custom(func(a: Array, b: Array) -> bool: return _far(a, here) < _far(b, here))
	l = l.slice(0, n)
	for s in l:
		d.beacons.append(s[0])
	return l


func _far(s: Array, here: float) -> float:
	if int(s[1]) != int(d.world):
		return 100000.0 * (1 + posmod(int(s[1]) - int(d.world), 6)) + float(s[2])
	return float(s[2]) - here if float(s[2]) > here else 50000.0 + float(s[2])


## Everything that is lit and still waiting in this district: [key, x].
func beacons(w: int) -> Array[Array]:
	var out: Array[Array] = []
	for k: String in d.beacons:
		var n := int(k.get_slice(":", 1))
		if k.begins_with("crane:") and n / 3 == w and not d.cranes.has(n):
			out.append([k, LevelGen.CRANES[w][n % 3][0] * world_length(w)])
		elif k.begins_with("letter:") and n / 2 == w and not d.letters.has(n):
			out.append([k, LevelGen.LETTERS[w][n % 2][0] * world_length(w)])
	return out


# --- Throws ------------------------------------------------------------------------------------------------------

func world_length(i: int) -> float:
	return Worlds.get_def(i).length


## Close the books on a finished throw. Returns what the landing display shows.
func finish_throw(s: FlightSession, gate: bool, upside_down: bool, nose_down: bool) -> Dictionary:
	var w: int = d.world
	var dist := s.distance()
	var left := s.dir < 0.0
	var out := {"distance": dist, "left": left, "gate": gate, "world": w, "crisp": s.crisp, "lines": [], "best": false, "old_best": d.best,
		"from": d.x[w], "coins_before": d.coins}
	var pay := Economy.distance_pay(dist, s.world, s.stats, left)
	out.lines.append({"what": "distance", "name": "Distance", "value": pay})
	if s.coins > 0:
		out.lines.append({"what": "coins", "name": "Coins collected", "value": s.coins, "n": s.coin_count})
	if s.crisp:
		out.lines.append({"what": "crisp", "name": "Crisp throw", "value": Economy.crisp_pay(s.stats)})
	if dist > d.best + 0.5 and d.best > 0.0:
		out.best = true
		out.lines.append({"what": "best", "name": "New best", "value": Economy.best_pay(d.best, dist, s.world)})
	if gate and w < 6:
		out.lines.append({"what": "gate", "name": "Delivered to " + String(Worlds.get_def(mini(w + 1, 6)).name) if w < 5 else "Delivered", "value": Economy.gate_pay(w)})
	var total := 0
	for l: Dictionary in out.lines:
		total += int(l.value)
	out.total = total
	var plain := float(total) - (float(Economy.gate_pay(w)) if gate and w < 6 else 0.0)
	d.pay = plain if d.pay <= 0.0 else lerpf(d.pay, plain, 0.22)
	out.flock = s.flock + (1 if out.best and not left else 0)
	out.flock_flew = s.flock
	if dist > 8.0:                                                       # a slip of the hand costs nobody a fortune
		for k: String in d.fortunes.keys():
			d.fortunes[k] = int(d.fortunes[k]) - 1
			if d.fortunes[k] <= 0:
				d.fortunes.erase(k)
	d.best = maxf(d.best, dist)
	d.world_best[w] = maxf(float(d.world_best[w]), dist)
	d.throws[w] += 1
	d.throws_total += 1
	d.sitting = 0
	d.distance_total += dist
	d.coins_picked += s.coin_count
	d.round += 1
	d.x[w] = maxf(float(d.x[w]), s.world_x())
	if not gate:
		(d.pins[w] as Array).append(snappedf(s.world_x(), 0.1))
		while (d.pins[w] as Array).size() > 40:
			(d.pins[w] as Array).pop_front()
	if w == 6:
		d.far = maxf(d.far, d.x[6])
	d.crisp_run = d.crisp_run + 1 if s.crisp else 0
	out.throws = d.throws[w]
	out.to = d.x[w]
	earn(total)
	# --- stamps
	award("first")
	var metres := floori(dist)
	for m: int in [100, 250, 500, 1000, 2500]:
		if metres >= m:
			award("m%d" % m)
	if metres == 42: award("m42")
	if metres == 404: award("m404")
	if metres >= 100 and metres % 100 == 0 and not gate: award("round")
	if metres < 5: award("short")
	if s.crisp: award("crisp")
	if d.crisp_run >= 3: award("crisp3")
	if s.best_streak >= 20: award("streak20")
	if s.best_streak >= 60: award("streak60")
	if s.apex > 60.0: award("high60")
	if nose_down: award("dart")
	if upside_down: award("upside")
	if left:
		award("left")
		find_charm("stamp")
		if w == 0 and s.x0 < 20.0 and s.world_x() > -14.0 and s.world_x() < -2.0:
			award("home")
	if s.flock >= 5:
		award("vee")
		find_charm("whistle")
	if s.snaps >= 3:
		award("snap3")
		find_charm("tooth")
	if gate:
		out.merge(_cross(w))
		out.flock += int(out["class"])
	add_birds(out.flock)
	touch()
	save()
	return out


func _cross(w: int) -> Dictionary:
	var cls := Worlds.postal_class(w, d.throws[w])
	var out := {"class": cls, "class_best": d.class[w], "first_crossing": d.crossed[w] == 0, "used": d.throws[w]}
	d.class[w] = maxi(d.class[w], cls)
	d.crossed[w] += 1
	d.x[w] = 0.0
	d.throws[w] = 0
	d.pins[w] = []
	award("world%d" % w)
	if cls >= 3:
		award("express")
	find_paper((["homework", "kraft", "news", "washi", "blueprint", "stars"] as Array)[mini(w, 5)])
	if w + 1 > d.unlocked:
		d.unlocked = mini(w + 1, WORLDS - 1)
		out.unlocked = d.unlocked
	if w == 5:
		d.finished = true
	d.world = mini(w + 1, WORLDS - 1) if out.has("unlocked") else w
	return out


## Pick another place on the map. A finished world starts again from its first metre.
func travel(w: int) -> void:
	d.world = clampi(w, 0, d.unlocked)
	touch()


func setting(k: String) -> Variant:
	return d.set.get(k)


func change(k: String, v: Variant) -> void:
	d.set[k] = v
	_dirty = true
	settings_changed.emit()
