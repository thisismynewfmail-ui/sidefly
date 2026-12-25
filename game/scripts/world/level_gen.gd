class_name LevelGen
extends RefCounted
## Lays out coins, powerups, winds and secrets. Deterministic: same world, same page, every time.
##
## The route is a string of swoops. Each one is a line a good pilot could really fly: down a coin glide,
## into something that lifts you, up a coin climb. Beginners cross it, experts ride it.

class Item:
	var kind: StringName
	var x: float
	var y: float            ## absolute height
	var r: float            ## pick-up radius
	var v: int = 0          ## variant or index
	var taken := false
	var ink := false        ## golden ink coin
	var gx: float           ## animated position (magnets pull coins off their spot)
	var gy: float

	func _init(k: StringName, px: float, py: float, pr: float, pv := 0) -> void:
		kind = k
		x = px
		y = py
		r = pr
		v = pv
		gx = px
		gy = py


class Zone:
	var kind: StringName
	var x: float            ## centre
	var y: float            ## base or centre height
	var w: float            ## half width
	var h: float            ## height or half height
	var s: float            ## strength, m/s
	var phase: float


var world: Dictionary
var index := 0
var terrain: Terrain
var items: Array[Item] = []
var zones: Array[Zone] = []
var specials: Array[Dictionary] = []      ## one-off actors: {kind, x, y}
var length: float
var endless := false

var _rng := RandomNumberGenerator.new()
var _x := 34.0                            ## generated up to here
var _high := 6.0
var _n := 0
var _first: Array
var _last_power := &""
var _next_parcel: float
var _side := 0


## stars: attractions of the scenery, [{x}], that want room around them. Only the Snapper cares.
## at_x: where the next throw begins. It only matters in the endless city, which has a harbour now and then.
func _init(world_index: int, stars: Array = [], at_x := 0.0) -> void:
	index = world_index
	world = Worlds.at(world_index, at_x)
	terrain = Terrain.new(world)
	length = world.length
	endless = world_index >= Worlds.count()
	_rng.seed = int(world.seed)
	_first = ([["gust", "pinwheel", "puff"], ["cracker", "gust", "kite"], ["headline", "pinwheel", "magnet"],
		["wave", "cranes", "lantern"], ["gear", "bolt", "pinwheel"], ["comet", "punch", "pinwheel"],
		["pinwheel", "gust", "headline"]] as Array)[mini(world_index, 6)].duplicate()
	_next_parcel = 420.0 + 180.0 * world_index
	if not endless:
		_place_zones()
		_place_secrets()
		_place_specials()
		_step_aside()
	_birds.seed = int(world.seed) + 909
	if not endless:
		_place_snappers(stars)
		_next_bird = length - 50.0
		_flocks(40.0, _next_bird)


func ground(x: float) -> float:
	return terrain.height(x)


## Make sure everything up to x exists.
func ensure(x: float) -> void:
	var from := items.size()
	while _x < x and _x < length - 60.0:
		_swoop()
	if items.size() != from:
		items.sort_custom(_before)


static func _before(a: Item, b: Item) -> bool:
	return a.x < b.x or (a.x == b.x and a.y < b.y)


func _add(kind: StringName, x: float, y: float, r: float, v := 0) -> Item:
	var it := Item.new(kind, x, y, r, v)
	items.append(it)
	return it


func _coin(x: float, y: float) -> void:
	if x < length - 24.0:
		_add(&"coin", x, maxf(y, ground(x) + 0.9), 0.0)


# --- Route ------------------------------------------------------------------------------------------

func _swoop() -> void:
	var sw: Dictionary = world.swoop
	var gap: float = sw.gap
	var span := _rng.randf_range(sw["len"][0], sw["len"][1])
	var x0 := _x
	var x_low := x0 + span * _rng.randf_range(0.50, 0.60)
	var x1 := x0 + span
	var low := _rng.randf_range(sw.low[0], sw.low[1])
	var high := _rng.randf_range(sw.high[0], sw.high[1])
	if _n == 0:
		# the first page teaches: a gust where a first throw comes down
		low = 1.6
		x_low = x0 + (22.0 if index == 0 else 40.0)
		x1 = x_low + span * 0.45
	var power := _pick_power()
	var is_low: bool = power != &"" and Powers.LIST[power].get("low", false)
	if is_low:
		low = minf(low, 1.9)

	# down
	var run := x_low - x0
	var groups := 1 if run < 55.0 else 2
	for g in groups:
		var a := x0 + run * (0.12 + 0.5 * g)
		var n := clampi(int(run * 0.34 / gap / groups * 1.6), 4, 9)
		for i in n:
			var x := a + i * gap
			if x < x_low - 4.0:
				var u := (x - x0) / run
				_coin(x, ground(x) + low + (_high - low) * pow(1.0 - u, 1.45))

	# the turn
	if power != &"":
		var y := ground(x_low) + (1.25 if is_low else low + _rng.randf_range(0.0, 1.6))
		_add(power, x_low, y, Powers.LIST[power].r)
		_last_power = power
	else:
		for i in 7:
			var x := x_low + (i - 3) * gap
			_coin(x, ground(x) + 1.35)

	# up
	var climb := x1 - x_low
	var shape := _rng.randi() % 5
	var m := clampi(int(climb * 0.5 / gap), 5, 11)
	var b := x_low + climb * 0.20
	for i in m:
		var x := b + i * gap
		var u := clampf((x - x_low) / climb, 0.0, 1.0)
		var y := ground(x) + low + (high - low) * smoothstep(0.0, 1.0, u)
		match shape:
			1: y += sin(i * 1.1) * 0.9
			2: # a rail of two
				if i % 2 == 0:
					_coin(x, y + 1.7)
		_coin(x, y)

	# a treat off the line, now above, now below: a reason to steer
	if _n > 1 and _rng.randf() < 0.42:
		_side += 1
		var x := x1 - climb * _rng.randf_range(0.1, 0.3)
		if _side % 3 == 0:
			_cluster(x, ground(x) + 2.6, gap)
		else:
			_cluster(x, ground(x) + high + _rng.randf_range(6.0, 11.0), gap)

	if x0 > _next_parcel:
		_next_parcel += _rng.randf_range(700.0, 1100.0) * (1.0 + 0.35 * index)
		_add(&"parcel", x1 + 6.0, ground(x1) + high + _rng.randf_range(2.0, 7.0), Powers.LIST["parcel"].r)

	if endless and _rng.randf() < 0.35:
		var kinds := [&"thermal", &"vent", &"jet", &"well"]
		_zone(kinds[_rng.randi() % kinds.size()], x1 + 10.0)

	if endless:
		_flocks(x0, x1)
		if x1 > _next_snap:
			_next_snap = x1 + _birds.randf_range(750.0, 1100.0)
			_snapper(x1 + 20.0)
	_x = x1
	_high = high
	_n += 1


func _pick_power() -> StringName:
	if not _first.is_empty():
		return StringName(_first.pop_front())
	if _rng.randf() > float(world.swoop.rate):
		return &""
	var w: Dictionary = world.powers
	for attempt in 3:
		var total := 0
		for k: String in w:
			total += w[k]
		var roll := _rng.randi() % total
		for k: String in w:
			roll -= w[k]
			if roll < 0:
				if StringName(k) != _last_power:
					return StringName(k)
				break
	return StringName(w.keys()[0])


const SHAPES := {
	"heart": [[-2, 1], [-1, 2], [0, 1], [1, 2], [2, 1], [1, 0], [0, -1], [-1, 0]],
	"star": [[0, 2], [-2, 0.6], [2, 0.6], [-1.2, -1.6], [1.2, -1.6], [0, 0]],
	"ring": [[2, 0], [1.4, 1.4], [0, 2], [-1.4, 1.4], [-2, 0], [-1.4, -1.4], [0, -2], [1.4, -1.4]],
	"plane": [[-2, 0], [-1, 0.4], [0, 0.8], [1, 1.2], [2, 1.6], [-1, -0.8], [0.4, -0.2]],
	"smile": [[-1, 1.4], [1, 1.4], [-2, -0.2], [-1.1, -1.1], [0, -1.4], [1.1, -1.1], [2, -0.2]],
}


func _cluster(x: float, y: float, gap: float) -> void:
	var names: Array = SHAPES.keys()
	var s: Array = SHAPES[names[_rng.randi() % names.size()]]
	var k := gap * 0.62
	y = maxf(y, ground(x) + 2.4 * k)
	for p: Array in s:
		_coin(x + float(p[0]) * k, y + float(p[1]) * k)


# --- Wind that belongs to the place -------------------------------------------------------------------

func _place_zones() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = int(world.seed) + 77
	for z: Array in world.zones:
		var n: int = z[1]
		for i in n:
			var f := (i + 0.5 + r.randf_range(-0.28, 0.28)) / n
			var x := lerpf(150.0, length - 160.0, f)
			_zone(StringName(z[0]), x, z[2], z[3], r)
	# the signature wind of a world shows up early
	var early: Array = [&"", &"thermal", &"vent", &"", &"jet", &"well"]
	if early[index] != &"":
		for z in zones:
			if z.kind == early[index]:
				z.x = 96.0 if index < 3 else 170.0
				z.y = _zone_base(z)
				break


## Wind never blows right in front of a place worth looking at.
func _step_aside() -> void:
	for z in zones:
		if z.kind in [&"thermal", &"vent", &"devil"]:
			for s in specials:
				if s.kind != &"train" and s.kind != &"home" and absf(z.x - float(s.x)) < 28.0:
					z.x = float(s.x) + 42.0
					z.y = _zone_base(z)


func _zone_base(z: Zone) -> float:
	match z.kind:
		&"jet": return ground(z.x) + z.y
		&"well": return z.y
	return ground(z.x)


func _zone(kind: StringName, x: float, w := 0.0, h := 0.0, r: RandomNumberGenerator = null) -> void:
	if r == null:
		r = _rng
	var z := Zone.new()
	z.kind = kind
	z.x = x
	z.phase = r.randf() * TAU
	z.y = ground(x)
	match kind:
		&"thermal": z.w = w if w > 0 else 9.0; z.h = h if h > 0 else 45.0; z.s = 6.2
		&"devil": z.w = w; z.h = h; z.s = 9.0
		&"sink": z.w = w; z.h = h; z.s = -4.2
		&"vent": z.w = w if w > 0 else 3.6; z.h = h if h > 0 else 28.0; z.s = 15.0
		&"rain": z.w = w; z.h = h; z.s = -2.6
		&"jet":
			z.w = w if w > 0 else 95.0
			z.h = h if h > 0 else 7.0
			z.s = 15.0
			z.y = r.randf_range(20.0, 40.0)
		&"well":
			z.w = w if w > 0 else 26.0      # reach
			z.h = h if h > 0 else 9.0       # radius of the planet
			z.s = 24.0
			z.y = r.randf_range(24.0, 40.0)
	zones.append(z)


# --- Cranes and other wildlife -----------------------------------------------------------------------------

const BIRD_GAP: Array[float] = [78.0, 240.0, 380.0, 600.0, 780.0, 1250.0, 620.0]
const FIRST_BIRDS := [[52.0, 2.4], [108.0, 4.2], [172.0, 2.0], [236.0, 6.0]]      ## the first throws come by here
var _birds := RandomNumberGenerator.new()
var _next_bird := 0.0
var _next_snap := 300.0


## Wild cranes, alone or in twos and threes. They have their own dice, so the coins stay where they are.
func _flocks(from: float, to: float) -> void:
	var gap := BIRD_GAP[mini(index, 6)]
	var x := from
	if index == 0:
		for b: Array in FIRST_BIRDS:
			_add(&"bird", b[0], ground(b[0]) + float(b[1]), 2.1)
		x = 236.0
	while true:
		x += gap * _birds.randf_range(0.6, 1.4)
		for s in specials:
			if s.kind == &"snapper" and x > float(s.x) - 24.0 and x < float(s.x) + 16.0:
				x = float(s.x) + 18.0
		if x >= to:
			break
		var roll := _birds.randf()
		var h := _birds.randf_range(1.7, 3.0) if roll < 0.35 else (_birds.randf_range(4.5, 9.0) if roll < 0.80 else _birds.randf_range(11.0, 18.0))
		var n := 1 if _birds.randf() < 0.72 else (2 if _birds.randf() < 0.7 else 3)
		for i in n:
			_add(&"bird", x + i * 3.4, ground(x + i * 3.4) + h + (1.1 if i == 1 else 0.0), 2.1)


## The Snapper hangs beside the route now and then, well away from everything else that wants to be looked at.
func _place_snappers(stars: Array) -> void:
	if index == 0:
		return
	var x := 330.0 + 90.0 * index
	while x < length - 200.0:
		var at := x
		for turn in 3:
			for s in specials:
				if absf(float(s.x) - at) < 95.0 or (s.has("run") and at > float(s.x) and at < float(s.x) + float(s.run) + 60.0):
					at = float(s.x) + float(s.get("run", 0.0)) + 120.0
			for d: Dictionary in stars:
				if absf(float(d.x) - at) < 46.0:
					at = float(d.x) + 52.0
		if at < length - 150.0:
			_snapper(at)
		x = maxf(x, at) + _birds.randf_range(720.0, 1080.0)


func _snapper(x: float) -> void:
	specials.append({"kind": &"snapper", "x": x, "y": ground(x) + _birds.randf_range(10.5, 15.0), "done": false, "phase": _birds.randf()})


# --- Secrets --------------------------------------------------------------------------------------------

## Golden cranes and letter pieces: [fraction of the world, height above ground]
const CRANES := [
	[[0.13, 7.0], [0.46, 2.0], [0.80, 17.0]],
	[[0.17, 14.0], [0.52, 2.2], [0.86, 25.0]],
	[[0.12, 20.0], [0.49, 3.0], [0.83, 38.0]],
	[[0.15, 9.0], [0.56, 34.0], [0.88, 2.6]],
	[[0.18, 40.0], [0.53, 6.0], [0.84, 58.0]],
	[[0.14, 14.0], [0.50, 52.0], [0.87, 7.0]],
]
const LETTERS := [
	[[0.29, 5.5], [0.66, 9.0]],
	[[0.31, 7.0], [0.70, 15.0]],
	[[0.27, 9.0], [0.68, 22.0]],
	[[0.33, 6.0], [0.73, 20.0]],
	[[0.30, 14.0], [0.69, 34.0]],
	[[0.32, 12.0], [0.71, 30.0]],
]


## What the logbook already has does not hang in the sky again.
func forget(cranes: Array, letters: Array, charms: Array) -> void:
	items = items.filter(func(it: Item) -> bool:
		match it.kind:
			&"crane": return not cranes.has(it.v)
			&"letter": return not letters.has(it.v)
			&"charm": return not charms.has(Charms.LIST[it.v].id)
		return true)


func _place_secrets() -> void:
	for i in 3:
		var c: Array = CRANES[index][i]
		var x: float = c[0] * length
		_add(&"crane", x, ground(x) + float(c[1]), 2.3, index * 3 + i)
	for i in 2:
		var c: Array = LETTERS[index][i]
		var x: float = c[0] * length
		_add(&"letter", x, ground(x) + float(c[1]), 2.4, index * 2 + i)


func _place_specials() -> void:
	var at := func(kind: StringName, x: float, above: float, extra := {}) -> void:
		var d := {"kind": kind, "x": x, "y": ground(x) + above, "done": false}
		d.merge(extra)
		specials.append(d)
	match index:
		0:
			at.call(&"home", 0.0, 0.0)
			at.call(&"scarecrow", 415.0, 3.3)
			at.call(&"ufo", 742.0, 15.0)
		1:
			at.call(&"arch", 1320.0, 0.0)
			_add(&"charm", 1320.0, ground(1320.0) + 2.4, 2.2, 3)       # compass rose
			at.call(&"train", 760.0, 3.4, {"run": 260.0})
			at.call(&"train", 2240.0, 3.4, {"run": 300.0})
		2:
			at.call(&"cat", 1640.0, 17.0)
			at.call(&"window", 3080.0, 13.0)
			at.call(&"ape", 4430.0, 31.0)
			at.call(&"blimp", 2360.0, 36.0)
		3:
			at.call(&"whale", 1860.0, 0.0)
			for i in 7:
				at.call(&"torii", 4050.0 + i * 34.0, 0.0, {"n": i})
			at.call(&"whale", 6700.0, 0.0)
			at.call(&"lighthouse", 5600.0, 0.0)
		4:
			at.call(&"clock", 5150.0, 20.0)
			at.call(&"ornithopter", 8600.0, 30.0)
		5:
			at.call(&"rose", 6850.0, 20.0)
			at.call(&"stars", 10100.0, 0.0)
			at.call(&"rocket", 3700.0, 40.0)
	if index == 5:
		# a constellation to join up, in order
		var pts := [[0, 14], [14, 20], [30, 23], [46, 19], [60, 24], [78, 30], [94, 26]]
		for i in pts.size():
			var x := 10100.0 + float(pts[i][0])
			_add(&"star", x, ground(x) + float(pts[i][1]), 2.4, i)
