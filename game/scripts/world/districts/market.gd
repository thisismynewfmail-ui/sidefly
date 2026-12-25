extends District
## World 3. The street kitchen of the city, after midnight: tins, chopsticks and paper lanterns, red and amber and jade.
## Whatever hangs, swings; whatever is thrown, falls; and somebody looks after the road (see "the night watch").

const G := 9.81
const ZEBRAS := [193.0, 740.0, 1399.0, 1917.0, 2778.0, 3572.0, 4603.0, 4966.0]      ## where the children cross: gaps between the street things, away from everything with a part in the game
const WIRES := {"id": 2, "z": -19.8, "step": 96.0, "names": {"nm_wires": 1}, "gap": [-1.0, 26.0], "depth": 0.1}


static func look() -> Dictionary:
	# the front row is there to be looked at, the second row holds up the signs: so the same storey seldom shows twice in one picture
	var near := {"nm_can": 3, "nm_cups": 3, "nm_egg": 3, "nm_takeaway": 2, "nm_scaffold": 3, "nm_sardine": 3, "nm_caps": 3, "nm_fish": 2, "nm_steamer": 2, "nm_drawers": 3, "nm_flats": 3}
	var mid := {"nm_can": 3, "nm_cups": 3, "nm_egg": 1, "nm_takeaway": 2, "nm_scaffold": 1, "nm_sardine": 2, "nm_caps": 2, "nm_fish": 2, "nm_steamer": 3, "nm_drawers": 2, "nm_flats": 1}
	var far := {"nm_can": 3, "nm_cups": 3, "nm_egg": 3, "nm_takeaway": 2, "nm_scaffold": 1, "nm_sardine": 3, "nm_caps": 3, "nm_fish": 1, "nm_steamer": 2, "nm_drawers": 2, "nm_flats": 1}
	var crown := {"nm_crown_can": 3, "nm_crown_lanterns": 3, "nm_crown_bowl": 2, "nm_crown_teapot": 2, "nm_crown_umbrellas": 2, "nm_crown_soup": 1}
	var base := {"nm_stall": 4, "nm_grill": 3, "nm_bottles": 3, "nm_takeaway": 1, "nm_flats": 1, "nm_cups": 1}
	return {
		"set": "market",
		"airy": ["nm_scaffold"],                # not for the far towers: one can look through them
		"pops": ["nm_lamp", "nm_tree", "nm_cart", "nm_table", "nm_menu", "nm_crates", "nm_sauce", "nm_dishes", "nm_wires"],
		"movers": ["nm_sky"],
		"lanes": [
			{"kind": "deck", "z": 0.0, "names": ["nm_deck_a", "nm_deck_b", "nm_deck_c"], "step": 96.0, "margin": 14.0},
			{"kind": "props", "z": -5.6, "depth": 0.6, "gap": [6.0, 20.0], "names": {"nm_lamp": 4, "nm_tree": 2, "nm_cart": 2, "nm_table": 2, "nm_menu": 1, "nm_crates": 1, "nm_sauce": 1, "nm_dishes": 1}, "margin": 10.0},
			{"kind": "wires", "z": -19.8},          # hung by the night watch, so that the lanterns can swing; the lane keeps its place, or every tower behind it would move
			{"kind": "towers", "z": -24.0, "y": -0.25, "s": 1.0, "gap": [10.0, 38.0], "floors": [1, 4], "tall": 0.35, "base": base, "mid": near, "crown": crown, "step": 128.0},
			{"kind": "towers", "z": -78.0, "y": -26.0, "s": 1.5, "gap": [4.0, 38.0], "floors": [4, 8], "tall": 0.3, "base": base, "mid": mid, "crown": crown, "step": 192.0},
			{"kind": "towers", "z": -190.0, "y": -60.0, "s": 2.4, "gap": [2.0, 56.0], "floors": [5, 10], "tall": 0.3, "base": base, "mid": far, "crown": crown, "step": 320.0},
		],
		"marks": [
			{"kind": "watch", "x": 0.0, "reach": 1e7},
			{"kind": "lucky", "x": 25.0, "s": 0.88},
			{"kind": "ladle", "x": 250.0},
			{"kind": "parade", "x": 520.0},
			{"kind": "susan", "x": 860.0},
			{"kind": "bridge", "x": 1215.0, "y": 26.0},
			{"kind": "wok", "x": 2050.0},
			{"kind": "lucky", "x": 2730.0},
			{"kind": "ladle", "x": 3400.0},
			{"kind": "susan", "x": 3760.0},
			{"kind": "parade", "x": 4030.0},
			{"kind": "wok", "x": 4850.0},
			{"kind": "bridge", "x": 5145.0, "y": 24.0},
		],
		# The road runs from kerb to kerb at -8.2 and -18.8. Chopsticks mark its middle at -13.4: the prawns ride on them, past everybody.
		"road": [
			{"z": -9.0, "dir": 1, "speed": [8.0, 11.0], "n": 5, "gap": 3.0, "mix": {"tuktuk": 2, "bus": 1, "steamer": 1, "teapot": 2}},
			{"z": -12.35, "dir": -1, "speed": [15.0, 20.0], "n": 1, "gap": 6.0, "mix": {"scooter": 1}},
			{"z": -14.35, "dir": -1, "speed": [7.0, 9.5], "n": 4, "gap": 3.0, "mix": {"tanker": 1, "wok": 1, "scooter": 1}},
			{"z": -10.8, "dir": -1, "speed": [2.0, 4.5], "n": 3, "air": true, "y": 12.0, "spread": 22.0, "bob": 1.0, "mix": {"umbrella": 1}},
			{"z": -15.5, "dir": 1, "speed": [1.2, 2.6], "n": 2, "air": true, "y": 16.0, "spread": 26.0, "bob": 1.3, "mix": {"balloon": 1}},
		],
		"smoke": Color("#e6d3c2"),
		"traffic": [
			{"prop": "nm_sky", "z": -19.0, "y": 24.0, "spread": 40.0, "s": 0.9, "n": 7, "speed": [0.5, 1.6], "bob": 1.4},
			{"prop": "nm_sky", "z": -52.0, "y": 34.0, "spread": 70.0, "s": 1.5, "n": 18, "speed": [0.6, 2.0], "bob": 2.0},
			{"prop": "nm_sky", "z": -130.0, "y": 60.0, "spread": 120.0, "s": 2.6, "n": 28, "speed": [0.6, 2.2], "bob": 2.6},
		],
		"zones": [
			{"at": 0.0, "top": Color("#160a20"), "mid": Color("#661b2a"), "low": Color("#ff8c40"), "cloud": Color(0.66, 0.24, 0.20, 0.60), "stars": 0.45,
				"key": Color("#fff0d6"), "key_m": 1.62, "amb": Color("#7c9cd0"), "amb_m": 0.46, "street": Color("#ff6a34"), "street_m": 0.42,
				"fog": Color("#43183a"), "fog_a": 0.94, "fog2": Color("#f07a3c"), "fog_h": 24.0, "fog_start": 14.0, "fog_range": 270.0, "neon": 1.08},
			{"at": 0.5, "top": Color("#0e0819"), "mid": Color("#481222"), "low": Color("#f26a30"), "cloud": Color(0.46, 0.15, 0.15, 0.62), "stars": 0.65,
				"key": Color("#ffe8cc"), "key_m": 1.42, "amb": Color("#6a86c8"), "amb_m": 0.46, "street": Color("#ff5a2c"), "street_m": 0.48,
				"fog": Color("#331236"), "fog_a": 0.94, "fog2": Color("#d9592a"), "fog_h": 28.0, "fog_start": 14.0, "fog_range": 260.0, "neon": 1.18},
			{"at": 1.0, "top": Color("#06050d"), "mid": Color("#260c20"), "low": Color("#b83f28"), "cloud": Color(0.26, 0.09, 0.13, 0.65), "stars": 0.95,
				"key": Color("#ffe0c6"), "key_m": 1.22, "amb": Color("#5670bc"), "amb_m": 0.46, "street": Color("#ff4c26"), "street_m": 0.56,
				"fog": Color("#200c2e"), "fog_a": 0.95, "fog2": Color("#9e3824"), "fog_h": 32.0, "fog_start": 14.0, "fog_range": 240.0, "neon": 1.30},
		],
	}


func clear() -> Dictionary:
	return {"gate": [-30.0, 90.0], "air": [-10.0, 10.0], "cat": [-13.0, 13.0], "window": [-17.0, 17.0], "ape": [-25.0, 25.0], "blimp": [-20.0, 20.0],
		"ladle": [-18.0, 18.0], "parade": [-28.0, 18.0], "lucky": [-14.0, 16.0], "susan": [-15.5, 14.5], "bridge": [-28.0, 28.0], "wok": [-15.0, 18.0]}


## Steam, the paper kind: a puff now and then, warm from below.
func steam(at: Vector3, dt: float, wide := 1.0, size := 1.0, every := 0.28) -> void:
	if fposmod(Stage.now + at.x * 0.37, every) < dt and absf(at.x - stage.view.x) < 80.0:
		fx.put(Fx.PUFF, at + Vector3(fx.r(-wide, wide), 0.0, fx.r(-0.6, 0.6)), Vector3(fx.r(-0.5, 1.0), fx.r(2.2, 4.0), 0.0) * (0.6 + 0.4 * size),
			size * fx.r(0.7, 1.35), fx.r(1.7, 2.8), Color("d9a08c"), 0.06, -0.5, 0.45)


# --- small honest physics ----------------------------------------------------------------------------------------------------------
# Everything here is a pair (where, how fast): a Vector2.

var _mem := {}                            ## what things remember from one frame to the next, also when a new throw sets up the scenery again


func mem(a: Landmarks.Actor) -> Dictionary:
	var k := a.kind + str(int(a.x))
	if not _mem.has(k):
		_mem[k] = {}
	return _mem[k]


## A weight on a spring on its way to `goal`: hz how quick, damp 1 = no swinging past it.
static func spring(q: Vector2, goal: float, hz: float, damp: float, dt: float) -> Vector2:
	var om := TAU * hz
	var n := clampi(ceili(dt * 50.0), 1, 6)
	var h := minf(dt, 0.1) / n
	for i in n:
		q.y += ((goal - q.x) * om * om - 2.0 * damp * om * q.y) * h
		q.x += q.y * h
	return q


## A pendulum of len_ metres (angle, 0 hangs down, positive to the right). push: what drives it to the right, m/s².
static func swing(q: Vector2, len_: float, damp: float, dt: float, push := 0.0) -> Vector2:
	var n := clampi(ceili(dt * 50.0), 1, 6)
	var h := minf(dt, 0.1) / n
	for i in n:
		q.y += ((-G * sin(q.x) + push * cos(q.x)) / len_ - q.y * damp) * h
		q.x += q.y * h
	return q


## How high something is that was thrown h metres up at u = 0, and bounces, every time to a share e of the height before.
static func bounce(u: float, h: float, e := 0.0) -> float:
	if u < 0.0:
		return 0.0
	var t := sqrt(8.0 * h / G)
	for i in 6:
		if u < t:
			return 0.5 * G * u * (t - u)
		u -= t
		t *= sqrt(e)
		if t < 0.05:
			break
	return 0.0


## The air of the evening, m/s to the right: comes and goes, travels along the street, never the same twice.
static func breeze(x: float) -> float:
	var t := Stage.now
	return 0.9 * sin(t * 0.37 - x * 0.021) + 0.6 * sin(t * 0.83 - x * 0.037 + 1.3) + 0.35 * sin(t * 1.9 - x * 0.11)


## The lowest ground under something that stands on a street which is not quite level: its feet never hang in the air.
func foot(x: float, half := 4.0) -> float:
	return minf(ground(x), minf(ground(x - half), ground(x + half))) - 0.05


# --- the night watch -----------------------------------------------------------------------------------------------------------------
# An actor without a place, awake all night. It sees children across the road, hangs the lanterns over the pavement and rattles
# whatever is loose on a passing lorry.

## One crossing: 0 traffic, 1 the sign goes up, 2 the children go, 3 the sign comes down.
class Zebra:
	var x := 0.0
	var phase := 0
	var t := 0.0
	var wait := 9.0
	var far := true                           ## on which side they are waiting
	var sign_ := Vector2(-1.2, 0.0)           ## angle of the arm: 0 = up, else over his shoulder
	var late := {}                            ## who was too close to stop
	var soft := {}                            ## how hard the others have to brake, m/s²


const HOPS := 10
const HOP := 0.50                          ## seconds from one landing to the next
const KIDS := 5
const STOP := 4.9                          ## metres from the middle of the crossing to the line where they wait
const BRAKES := 0.6                        ## how hard they brake for the sign, as a share of what the engine can do: a tanker takes its time

## What stands in the way of those who fly: from, to, and how high their top may be (or, below zero, how high their feet must be).
const CLIFFS := [[4408.0, 4456.0, 20.5], [2337.0, 2388.0, 26.5], [5578.0, 5664.0, -53.0]]
## Where the paper lanterns in the sky would drift through somebody: from, to, and how high he is. The ladles, the bridges, the head cook, the bar.
const ROOFS := [[254.0, 263.0, 28.6], [1188.0, 1242.0, 34.0], [3404.0, 3413.0, 28.6], [4412.0, 4448.0, 48.5], [5118.0, 5172.0, 32.4], [5586.0, 5664.0, 51.8]]

var _zebras: Array[Zebra] = []
var _want := {}                            ## what drivers would do if nobody stopped them
var _was := {}                             ## where each rig was in the last picture
var _line: City.Lane
var _lamps := {}                           ## lanterns over the pavement: nine pendulums each time


func make_watch(_a: Landmarks.Actor) -> Node3D:
	var f := Fleet.new()
	if not f.load_set(String(stage.look.set)):
		f.free()
		return null
	if _zebras.is_empty():
		for x: float in ZEBRAS:
			var z := Zebra.new()
			z.x = x
			z.wait = 4.0 + fposmod(x * 0.37, 8.0)
			_zebras.append(z)
		_line = City.Lane.new()
		_line.id = WIRES.id
		_line.kind = "props"
		_line.z = WIRES.z
		_line.step = WIRES.step
		_line.d = WIRES
	return f


func play_watch(a: Landmarks.Actor, dt: float) -> void:
	var f := a.node as Fleet
	f.begin()
	_cross(f, dt)
	_hang_lamps(f, dt)
	_loads(dt)
	_drift()
	f.flush()


const LANTERNS := ["nv_lant_r", "nv_lant_a", "nv_lant_r", "nv_lant_r", "nv_lant_a", "nv_lant_r", "nv_lant_m", "nv_lant_r", "nv_lant_a"]


# the road's own height: kerbs are half a metre high
static func _kerb(z: float) -> float:
	return 0.50 if (z < -7.3 and z > -8.15) or (z < -18.85 and z > -19.95) else 0.0


func _cross(f: Fleet, dt: float) -> void:
	var lanes := stage.traffic.lanes
	var close: Zebra = null
	for z in _zebras:
		if absf(z.x - stage.view.x) < 125.0:
			_zebra(z, dt)
			if absf(z.x - stage.view.x) < stage.half_width_at(-14.0) + 14.0:
				_draw_zebra(f, z)
			if z.phase == 1 or z.phase == 2:
				close = z
		elif z.phase:
			z.phase = 0
			z.t = 0.0
			z.late.clear()
	# red or not: everybody drives as fast as he can still stop in front of the line
	for l in lanes:
		if l.water:
			continue
		if l.air:
			for u in l.units:
				_steer(u, l, dt)
			continue
		# It ends at the bar: a bead curtain is no exit for a lorry. Who arrives queues at the counter, and nobody comes out of the wall.
		if gen.length < 1e6:
			l.stop = gen.length + (55.5 if l.dir > 0.0 else (45.0 if l.z > -13.0 else 31.0))
		for u in l.units:
			if not _want.has(u):
				_want[u] = u.want
			var want: float = _want[u]
			if close and not close.late.has(u):
				var d := (close.x - l.dir * STOP - u.x) * l.dir
				if d > -2.6 and d < 90.0:
					var soft: float = close.soft.get(u, u.pull * BRAKES)
					want = minf(want, sqrt(2.0 * soft * maxf(d - 0.2, 0.0)) / pow(1.0 + soft / u.pull, 0.25) + 0.02)       # a driver is always a little faster than he means to be: that is what the root is for
					if d < 0.6 and u.v < 0.14:                        # there: foot on the brake, no creeping
						u.v = 0.0
						u.fright = maxf(u.fright, dt * 2.0)
			u.want = want
			if u.shown:
				_bump(u, l, dt)


func _zebra(z: Zebra, dt: float) -> void:
	z.t += dt
	z.sign_ = spring(z.sign_, 0.0 if z.phase == 1 or z.phase == 2 else -1.2, 1.15, 0.38, dt)
	match z.phase:
		0:
			if z.t > z.wait:
				z.phase = 1
				z.t = 0.0
				z.late.clear()
				z.soft.clear()
				for l in stage.traffic.lanes:
					if l.water or l.air:
						continue
					for u in l.units:                    # nobody has to stand on the brake
						var d := (z.x - l.dir * STOP - u.x) * l.dir
						if d < -40.0:                    # long gone. If he comes round again he stops like everybody else
							continue
						var need := u.v * u.v / (2.0 * maxf(d - 0.6, 0.1))
						if d < 0.7 or need > 4.0:
							z.late[u] = true
						elif need > u.pull * BRAKES:
							z.soft[u] = need * 1.12
		1:
			if z.t > 1.6 and _clear_road(z):
				z.phase = 2
				z.t = 0.0
			elif z.t > 14.0:                             # somebody does not see the sign: next time
				z.phase = 3
				z.t = 0.0
		2:
			if z.t > HOPS * HOP + KIDS * 0.18 + 0.3:
				z.phase = 3
				z.t = 0.0
				z.far = not z.far
		3:
			if z.t > 0.9:
				z.phase = 0
				z.t = 0.0
				z.wait = 13.0 + 7.0 * fposmod(z.x * 0.13 + Stage.now * 0.71, 1.0)


## Flyers see what is in front of them, and take their time to go below it or above it.
func _steer(u: Traffic.Unit, l: Traffic.Lane, dt: float) -> void:
	if not _want.has(u):
		_want[u] = u.up
	var up: float = _want[u]
	for c: Array in CLIFFS:
		var d := maxf(maxf(c[0] - u.x, u.x - c[1]), 0.0)
		if d < 46.0:
			var k := smoothstep(46.0, 6.0, d)
			var high := float(u.rigs[0].def.high) + 1.6 * l.bob
			up = lerpf(up, minf(up, float(c[2]) - high - l.y) if c[2] > 0.0 else maxf(up, -float(c[2]) + 1.6 * l.bob - l.y), k)
	u.up = up if not u.shown else move_toward(u.up, up, dt * 3.5)


## The nearest of the paper lanterns in the sky: the warm air over a roof lifts them across it.
func _drift() -> void:
	for t: Dictionary in stage.city.traffic:
		if t.z < -40.0:
			continue
		for c: Dictionary in t.cars:
			if not c.has("y0"):
				c["y0"] = c.y
			var x := stage.city.car_x(t, c, stage.view.x)
			var y: float = t.y + c.y0
			for r: Array in ROOFS:
				var d := maxf(maxf(r[0] - x, x - r[1]), 0.0)
				if d < 48.0:
					y = maxf(y, lerpf(y, r[2] + t.bob, smoothstep(48.0, 4.0, d)))
			c["y"] = y - t.y


## Nobody on the crossing, and nobody who is still coming.
func _clear_road(z: Zebra) -> bool:
	for l in stage.traffic.lanes:
		if l.water or l.air:
			continue
		for u in l.units:
			var front := (u.x - z.x) * l.dir
			if front > -3.4 and front - u.long < 3.4:
				return false
			if front <= -3.4 and front > (-90.0 if z.late.has(u) else -22.0) and u.v > 1.6:
				return false
	return true


## Whoever stands right behind a letter that waits to be thrown makes himself small, like everything else on this pavement.
func _duck(x: float) -> float:
	return maxf(1.0 - stage.hush * (1.0 - smoothstep(3.0, 6.5, absf(x - stage.plane_at.x))), 0.001)


func _draw_zebra(f: Fleet, z: Zebra) -> void:
	var t := Stage.now
	var y := ground(z.x)
	var road := Basis(Vector3.BACK, atan(gen.terrain.slope(z.x)))
	f.put("nv_zebra", Transform3D(road, Vector3(z.x, y, -8.2)), 0.3)
	# mandarins: slow when the road is theirs, quick when it is not
	var quick := z.phase == 1 or z.phase == 2
	for i in 2:
		var at := Vector3(z.x + (-3.2 if i == 0 else 3.2), y + 0.48, -7.72 if i == 0 else -19.35)
		var s := _duck(at.x) if i == 0 else 1.0
		f.put("nv_post", Transform3D(Basis.from_scale(Vector3.ONE * s), at), 0.1)
		var k := smoothstep(-0.25, 0.25, sin(t * TAU * (1.6 if quick else 0.75) + PI * i))
		f.put("nv_globe", Transform3D(Basis.from_scale(Vector3.ONE * s), at + Vector3(0, 3.76 * s, 0)), 0.1, Color.WHITE * lerpf(0.42, 1.0, k))
	# the guard, leaning into it
	var g := Transform3D(Basis(Vector3.BACK, -0.02 * z.sign_.y) * Basis.from_scale(Vector3(1.0, 1.0 + 0.012 * sin(t * 2.1), 1.0) * 1.15 * _duck(z.x + 3.9)), Vector3(z.x + 3.9, y + 0.48, -7.70))
	f.put("nv_guard", g, 0.6)
	f.put("nv_sign", g * Transform3D(Basis(Vector3.BACK, z.sign_.x - 0.03), Vector3(0.46, 1.42, 0.12)), 0.6)
	# five of them, one after the other
	for i in KIDS:
		var p := clampf((z.t - 0.18 * i) / HOP, 0.0, HOPS) if z.phase == 2 else 0.0
		var from := -19.35 if z.far else -7.72
		var to := -7.72 if z.far else -19.35
		var j := minf(floorf(p), HOPS - 1.0)
		var u := p - j
		var air := clampf((u - 0.22) / 0.78, 0.0, 1.0)        # crouch, jump
		var z0 := lerpf(from, to, j / HOPS)
		var z1 := lerpf(from, to, (j + 1.0) / HOPS)
		var h := bounce(air * 0.39, 0.19) if p > 0.0 and p < HOPS else 0.045 * absf(sin(t * 3.1 + i * 1.9)) * (1.0 if quick else 0.3)
		var squash := 1.0 - 0.20 * sin(clampf(u / 0.22, 0.0, 1.0) * PI) * (1.0 if p > 0.0 and p < HOPS else 0.0)
		var size := 1.68 - 0.13 * ((i * 2) % 5)
		var at := Vector3(z.x - 2.0 + 0.98 * i, y + lerpf(_kerb(z0), _kerb(z1), air) + h, lerpf(z0, z1, air))
		if at.z > -9.0:
			size *= _duck(at.x)
		var yaw := 0.0                                    # they look at us, unless they are on their way to the other side
		if z.far:
			yaw = PI * (1.0 - smoothstep(0.1, 0.7, z.t)) if z.phase == 3 else 0.0
		elif z.phase == 1 or z.phase == 2:
			yaw = PI * smoothstep(0.2, 0.7, z.t) if z.phase == 1 else PI
		var b := Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(size / sqrt(squash), size * squash, size / sqrt(squash)))
		f.put("nv_kid", Transform3D(b, at), fposmod(i * 0.37 + z.x * 0.01, 1.0), [Color.WHITE, Color(1.0, 0.93, 0.90), Color(0.92, 1.0, 0.94), Color(1.0, 0.98, 0.86), Color(0.94, 0.96, 1.0)][i])


## Three sticks across the road before every crossing: each axle jumps over each of them.
func _bump(u: Traffic.Unit, l: Traffic.Lane, _dt: float) -> void:
	for g in u.rigs:
		var x0: float = _was.get(g, g.x)
		_was[g] = g.x
		var gone := g.x - x0
		if absf(gone) < 1e-4 or absf(gone) > 3.0:
			continue
		for z in _zebras:
			if absf(z.x - g.x) > 20.0:
				continue
			for k in 3:
				var at := z.x - l.dir * (9.0 - 0.55 * k)
				for i in (g.def.axles as Array).size():
					var arm: float = g.def.axles[i][0]
					if (x0 + arm - at) * (g.x + arm - at) < 0.0:
						var kick := 0.24 * clampf(u.v / 6.0, 0.15, 1.2)
						g.shove(kick, kick * arm * 0.10)


## The wires over the pavement: same place as ever, but every lantern hangs by itself and feels the breeze and the lorries.
func _hang_lamps(f: Fleet, dt: float) -> void:
	var hw := stage.half_width_at(_line.z) + 13.0
	var cx := stage.view.x
	var gusts: Array[Vector3] = []                    # middle, half its length, how hard it pulls the air along
	for l in stage.traffic.lanes:
		if l.air or l.water or l.z > -11.0:
			continue
		for u in l.units:
			if u.shown:
				gusts.append(Vector3(u.x - l.dir * u.long * 0.5, u.long * 0.5, u.v * l.dir * u.long * 0.035))
	for k in range(floori((cx - hw) / _line.step), floori((cx + hw) / _line.step) + 1):
		if not _line.cache.has(k):
			_line.cache[k] = stage.city._chunk(_line, k)
		for it: Array in _line.cache[k]:
			var t: Transform3D = it[1]
			var x := t.origin.x
			if absf(x - cx) > hw:
				continue
			var up := clampf((stage.front - x) / 16.0, 0.0, 1.0)         # they pop up with the rest of the street
			if up <= 0.0:
				continue
			t.origin.y += minf(ground(x - 10.0), ground(x + 10.0))
			t.basis = t.basis * Basis.from_scale(Vector3(1.0, 1.0 + 2.9 * pow(up - 1.0, 3.0) + 1.9 * (up - 1.0) * (up - 1.0), 1.0))
			f.put("nv_poles", t, 0.2)
			if up < 0.6:
				continue
			var key := int(x * 10.0)
			if not _lamps.has(key):
				var q := []
				for i in 9:
					q.append(Vector2(0.0, 0.0))
				_lamps[key] = q
			var q: Array = _lamps[key]
			var size := t.basis.x.length()
			for i in 9:
				var s := (i + 0.75) / 9.5
				var at := t * Vector3(lerpf(-10.6, 10.5, s), lerpf(11.2, 10.6, s) - 6.0 * s * (1.0 - s), 0.32)
				var r: float = [1.12, 0.90, 1.0][i % 3]
				var push := breeze(at.x + i * 0.6) * 1.1
				for g in gusts:
					var d := absf(g.x - at.x) - g.y
					if d < 3.5:
						push += g.z * (1.0 - maxf(d, 0.0) / 3.5)
				q[i] = swing(q[i], 0.95 * r, 0.42, dt, push)
				f.put(LANTERNS[i], Transform3D(Basis(Vector3.BACK, q[i].x) * Basis.from_scale(Vector3.ONE * r * size), at), fposmod(key * 0.01 + i * 0.13, 1.0))
	if _lamps.size() > 40:
		for key: int in _lamps.keys():
			if absf(key * 0.1 - cx) > hw + 150.0:
				_lamps.erase(key)


## What is loose on the lorries and needs more than a spring: a lid on boiling water, fried rice in the air, a ladle that meets its tank.
func _loads(dt: float) -> void:
	for l in stage.traffic.lanes:
		if l.water or l.air:
			continue
		for u in l.units:
			if not u.shown:
				continue
			var g := u.rigs[0]
			match String(g.def.body):
				"nv_teapot":
					_boil(g, u, l, dt)
				"nv_wok":
					_toss(g, u, l, dt)
				"nv_tanker":
					var b := _bit(g, "nv_bigladle")
					if b and b.t < -0.26:                       # it hangs a hand's breadth behind the tank
						b.t = -0.26
						if b.tv < -0.5:
							fx.put(Fx.SPARK, g.pose() * Vector3(5.35, 2.95, 0.3), Vector3(2.0, 1.5, 0.5), 0.16, 0.3, Color("ffd27a"), 1.0, 9.0)
						b.tv = absf(b.tv) * 0.38
				"nv_steamer":
					var b := _bit(g, "nv_bask_lid")
					if b and fposmod(Stage.now * 1.9 + g.seed_ * 7.0, 1.0) < dt * (1.4 + 26.0 * absf(b.t)):      # the more it wobbles, the more gets out
						_puff(g.pose() * Vector3(-1.62 + (1.5 if fx.r(0, 1) < 0.5 else -1.5), 5.96, -0.6), Vector3(u.v * l.dir * 0.4 + fx.r(-0.6, 0.6), fx.r(0.6, 1.4), 0.3), fx.r(0.4, 0.75), fx.r(0.8, 1.4), Color("f3e6d8"))


## A puff from a lorry. Fewer of them for people who prefer that.
func _puff(at: Vector3, vel: Vector3, size: float, life: float, col: Color) -> void:
	if not fx.calm or fx.r(0.0, 1.0) < 0.35:
		fx.put(Fx.PUFF, at, vel, size, life, col, 0.05, -1.2, 1.4)


func _bit(g: Rig, piece: String) -> Rig.Bit:
	for b in g.bits:
		if b.d.piece == piece:
			return b
	return null


## Steam gathers under the lid until it lifts it; the lid falls back and rattles. A teapot that waits boils over sooner.
func _boil(g: Rig, u: Traffic.Unit, l: Traffic.Lane, dt: float) -> void:
	var b := _bit(g, "nv_pot_lid")
	if b == null:
		return
	b.k += dt * (1.1 if u.v > 2.0 else 2.4) * (0.5 + fposmod(g.seed_ * 13.0 + floorf(Stage.now * 1.7) * 0.618, 1.0))      # k is free on a part that only bobs: here it is the pressure
	if b.k < 2.0:
		return
	b.k = 1.0
	b.ov += Vector2(fx.r(-0.7, 0.7), fx.r(1.3, 2.1))
	var side := 1.15 if fx.r(0, 1) < 0.5 else -1.35
	_puff(g.pose() * Vector3(side, 3.72, -1.2), Vector3(u.v * l.dir * 0.5 + side * 0.9, fx.r(0.9, 1.6), 0.3), fx.r(0.32, 0.55), fx.r(0.5, 0.9), Color("f6eee6"))


## The cook throws, gravity brings it back. In the air it knows nothing of the brakes: it lands further forward.
func _toss(g: Rig, u: Traffic.Unit, l: Traffic.Lane, dt: float) -> void:
	var arm := _bit(g, "nv_spatula")
	if arm == null:
		return
	var n := 0
	for b in g.bits:
		if b.d.piece != "nv_fried":
			continue
		var beat := fposmod(g.clock * float(arm.d.hz) + g.seed_, 1.0)
		var up := beat > 0.48 and beat < 0.58                                                # the spatula is on its way up
		if b.o.y <= 0.0 and b.ov.y <= 0.0:
			b.o = b.o.lerp(Vector2.ZERO, 1.0 - exp(-dt * 5.0))
			b.o.y = 0.0
			b.ov = Vector2.ZERO
			b.tv = 0.0
			b.t = lerpf(b.t, 0.0, 1.0 - exp(-dt * 8.0))
			var turn := int(floorf(g.clock * float(arm.d.hz) + g.seed_)) % 2
			if up and turn == n % 2:
				b.ov = Vector2(fx.r(-0.35, 0.35), fx.r(3.5, 4.5))
				b.tv = fx.r(-9.0, 9.0)
		else:
			b.ov += Vector2(-u.a * l.dir, -G) * dt
			b.o += b.ov * dt
			b.o.x = clampf(b.o.x, -1.3, 1.3)
			b.t += b.tv * dt
			if b.o.y <= 0.0:
				b.o.y = 0.0
				b.ov = Vector2(b.ov.x * 0.3, -b.ov.y * 0.22) if b.ov.y < -2.0 else Vector2.ZERO
				if fx.r(0, 1) < 0.5:
					_puff(g.pose() * (b.at + Vector3(b.o.x, 0.15, 0.2)), Vector3(u.v * l.dir * 0.6, 1.2, 0.2), fx.r(0.25, 0.45), 0.5, Color("f1dcc0"))
		n += 1


# --- things with a part in the game ----------------------------------------------------------------------------------------------

## The cat from the poster. She answers to Tape, but not now.
func make_cat(a: Landmarks.Actor) -> Node3D:
	var n := box("no_catbase", true)
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y) - 17.0, 0.0)
	hang(n, "no_cat", "Body", Vector3(0.6, 14.72, -3.9), true)
	var head := hang(n, "no_cathead", "Head", Vector3(-3.2, 16.75, -2.9), true)
	hang(head, "no_catlid", "LidL", Vector3(-1.18, 0.16, 1.72), true)
	hang(head, "no_catlid", "LidR", Vector3(0.48, 0.16, 1.72), true)
	var link: Node3D = n
	for i in 6:
		link = hang(link, "no_cattip" if i == 5 else "no_cattail", "Tail", Vector3(4.45, 15.9, -1.5) if i == 0 else Vector3(1.45, 0, 0), true)
		if i:
			link.scale = Vector3.ONE * 0.95
	for i in 3:
		hang(n, "no_zzz", "Zzz%d" % i)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"cat":
			act.data["t0"] = Stage.now
			if Game.find_charm("whisker"):
				fx.burst(Vector3(act.x - 3.0, float(act.data.y) + 2.5, 0.3), Color("ffa024"), 18, 12.0))
	return n


func play_cat(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var p := stage.plane_at
	var d := p.distance_to(Vector2(a.x, float(a.data.y)))
	var alert := smoothstep(46.0, 18.0, d)
	var u := t - float(a.data.get("t0", -100.0))
	var happy := smoothstep(0.0, 0.3, u) * smoothstep(9.0, 8.0, u)
	var purr := happy * sin(t * 62.0) * 0.022
	var breath := sin(t * 1.45)
	var body := n.get_node("Body") as Node3D
	body.scale = Vector3(1.0 - 0.006 * breath, 1.0 + 0.030 * breath, 1.0 + 0.02 * breath)
	body.position.x = 0.6 + purr
	var head := n.get_node("Head") as Node3D
	var up := clampf((p.y - 17.0) / 26.0, -0.6, 1.0)
	head.position = Vector3(-3.2 - purr, 16.70 + 0.10 * sin(t * 1.45 - 0.5) + 0.35 * alert + 0.25 * happy, -2.9)
	head.rotation = Vector3(-0.10 * up * alert, 0.0, 0.10 + 0.02 * breath - 0.12 * alert * up + 0.05 * happy * sin(t * 2.2))
	# one eye opens, just enough
	for side in 2:
		var lid := head.get_node("LidL" if side == 0 else "LidR") as Node3D
		var open := (alert * (1.0 - happy)) * (0.62 if side == 0 else 0.0)
		var x := -1.18 if side == 0 else 0.48
		lid.position = Vector3(x, 0.16 + 0.42 * open, 1.72 - 0.10 * open)
		lid.scale = Vector3(1.0, maxf(1.0 - 1.15 * open, 0.05), 1.0)
		lid.rotation.z = PI * smoothstep(0.3, 0.7, happy)
	# a tail with its own opinions
	var link: Node3D = n
	var rest := [-0.12, -0.62, -0.60, 0.16, 0.66, 0.70]
	var wild := 1.0 + 1.6 * happy + 0.5 * alert
	for i in 6:
		link = link.get_node("Tail") as Node3D
		link.rotation.z = rest[i] + 0.10 * wild * sin(t * (0.9 + 0.9 * happy) - i * 0.75) * (0.3 + i * 0.22)
	for i in 3:
		var z := n.get_node("Zzz%d" % i) as Node3D
		var k := fposmod(t * 0.17 + i / 3.0, 1.0)
		var s := (0.32 + 0.75 * k) * smoothstep(0.0, 0.12, k) * smoothstep(1.0, 0.86, k) * (1.0 - alert) * (1.0 - happy)
		z.visible = s > 0.02
		z.scale = Vector3.ONE * maxf(s, 0.02)
		z.position = Vector3(-5.0 - 2.6 * k + 0.35 * sin(k * 9.0), 18.8 + 4.8 * k, -1.6)
		z.rotation.z = 0.25 * sin(k * 7.0 + i)


## The kitchen that is open at both ends. In through one window, out through the other.
func make_window(a: Landmarks.Actor) -> Node3D:
	var n := box("no_kitchen", true)
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y) - 13.0, 0.0)
	var l := hang(n, "no_frame_l", "FrameL", Vector3(-7.0, 13.0, 0.0), true)
	l.rotation.y = -PI / 3.0
	var r := hang(n, "no_frame_r", "FrameR", Vector3(7.0, 13.0, 0.0), true)
	r.rotation.y = PI / 3.0
	hang(n, "no_cook", "Cook", Vector3(-2.0, 10.1, -5.4), true)
	hang(n, "no_cookhat", "Hat", Vector3(-2.0, 13.4, -5.4), true)
	hang(n, "no_cookarm", "Arm", Vector3(-1.2, 11.75, -5.0), true)
	hang(n, "no_cake", "Cake", Vector3(1.2, 12.0, -4.8), true)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"window":
			act.data["t0"] = Stage.now
			Game.award("window")
			if Game.find_charm("matchbook"):
				fx.burst(Vector3(act.x + 2.0, float(act.data.y) + 1.0, 0.3), Color("ff7a2a"), 18, 12.0))
	return n


func play_window(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	steam(n.position + Vector3(4.1, 21.8, -6.6), dt, 0.4, 1.2, 0.4)
	var u := t - float(a.data.get("t0", -100.0))
	var fright := smoothstep(0.0, 0.08, u) * smoothstep(3.2, 2.2, u)
	n.rotation.z = 0.012 * sin(u * 21.0) * exp(-u * 2.2) if u < 4.0 else 0.0
	var cook := n.get_node("Cook") as Node3D
	var look_at_it := clampf((stage.plane_at.x - a.x) / 30.0, -1.0, 1.0) * near(a, 90.0)
	var bob := absf(sin(t * 3.9)) * 0.10
	var jump := bounce(u, 0.85, 0.42)                        # a start, and a few smaller ones
	cook.position.y = 10.1 + bob * (1.0 - fright) + jump
	cook.rotation = Vector3(0.0, look_at_it * 0.5 + 0.25 * sin(t * 0.7) * (1.0 - near(a, 60.0)), 0.05 * sin(t * 3.9) + 0.16 * fright * sin(u * 24.0))
	# the hat goes up and comes down again on the right head
	var hat := n.get_node("Hat") as Node3D
	var h := maxf(bounce(u, 3.4) - jump, 0.0)
	var spin := 0.0
	var air := sqrt(8.0 * 3.4 / G)
	if u < air:
		spin = u / air * TAU * 2.0
	hat.position = Vector3(-2.0 + 0.9 * sin(spin * 0.5), cook.position.y + 3.28 + h, -5.4 + 1.4 * sin(spin * 0.25) * smoothstep(0.0, 0.3, h))
	hat.rotation.z = cook.rotation.z - spin
	# pancakes
	var c := fposmod(t / 1.9, 1.0)
	var flick := smoothstep(0.0, 0.10, c) * smoothstep(0.34, 0.14, c)
	var arm := n.get_node("Arm") as Node3D
	arm.position = Vector3(-1.25, cook.position.y + 1.62, -4.9)
	arm.rotation.z = -0.02 + 0.34 * flick - 0.10 * smoothstep(0.80, 0.92, c) * smoothstep(1.0, 0.92, c)
	var cake := n.get_node("Cake") as Node3D
	var f := clampf((c - 0.12) / 0.72, 0.0, 1.0)
	var pan := arm.position + Vector3(cos(arm.rotation.z) * 2.5, sin(arm.rotation.z) * 2.5 + 0.14, 0.2)
	cake.position = Vector3(pan.x + 0.15 * sin(f * PI), pan.y + 4.0 * f * (1.0 - f) * 2.6, pan.z)
	cake.rotation = Vector3(0.0, 0.0, arm.rotation.z + f * TAU * 1.5)


## Head cook of the whole quarter. Eight arms, one pot, no reservations.
const TENT := [4.4, 4.0, 3.6]
## where each arm grows (x, y, z), how it lies (four angles, degrees) and how lively it is
const ARMS := [
	[Vector3(7.2, 32.6, -12.0), [-18.0, 40.0, 40.0, 20.0], 0.55],
	[Vector3(-7.2, 32.6, -12.0), [198.0, -40.0, -45.0, -30.0], 0.45],
	[Vector3(6.0, 32.4, -8.6), [-40.0, -35.0, 30.0, 40.0], 1.0],
	[Vector3(-6.0, 32.4, -8.6), [220.0, 35.0, -30.0, -40.0], 1.0],
	[Vector3(4.6, 33.0, -19.0), [48.0, 20.0, -30.0, -40.0], 1.3],
	[Vector3(-4.6, 33.0, -19.0), [132.0, -20.0, 30.0, 40.0], 1.3],
	[Vector3(1.9, 32.0, -6.6), [-80.0, 15.0, 30.0, 30.0], 0.8],
	[Vector3(-2.1, 32.0, -6.6), [256.0, -15.0, -26.0, -30.0], 0.8],
]


func make_ape(a: Landmarks.Actor) -> Node3D:
	var n := box("no_cantower", true)
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y) - 30.7, -1.5)
	hang(n, "no_octopot", "Pot", Vector3(0, 24.0, -14.5), true)
	var head := hang(n, "no_octo", "Head", Vector3(0, 32.2, -14.5), true)
	hang(head, "no_octolid", "Lid", Vector3(1.2, 10.4, 0.0), true)
	for i in ARMS.size():
		var link := n
		for k in 4:
			link = hang(link, "no_tent_" + "abcd"[k], ("Arm%d" % i) if k == 0 else "Next", ARMS[i][0] if k == 0 else Vector3(TENT[k - 1], 0, 0), true)
		if i == 0:
			hang(link, "no_stick", "Stick0", Vector3(2.0, 1.2, 0.5), true)
			hang(link, "no_stick", "Stick1", Vector3(2.0, 1.2, 0.9), true)
	hang(n, "no_cup", "Cup", Vector3.ZERO, true)
	n.set_meta("react", func(e: Dictionary, act: Landmarks.Actor) -> void:
		if e.kind == &"special" and e.what == &"ape":
			act.data["t0"] = Stage.now
			act.data["side"] = 1.0 if float(e.get("x", act.x)) > act.x else -1.0
			Game.award("ape")
			fx.burst(Vector3(act.x, float(act.data.y) + 3.0, 0.3), Color("ffa024"), 14, 14.0))
	return n


func play_ape(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	steam(n.position + Vector3(6.8 * sin(t * 2.3), 33.2, -9.5), dt, 1.2, 1.9, 0.22)
	var p := stage.plane_at
	var dx := clampf((p.x - a.x) / 50.0, -1.0, 1.0)
	var dy := clampf((p.y - 38.0) / 40.0, -1.0, 1.0)
	var hot := near(a, 80.0)
	var u := t - float(a.data.get("t0", -100.0))
	var side := float(a.data.get("side", 1.0))
	var swat := smoothstep(0.0, 0.16, u) * smoothstep(1.5, 0.35, u)
	var beat: float = stage.beat.x
	var head := n.get_node("Head") as Node3D
	head.position = Vector3(0.5 * sin(t * 0.8), 32.2 + 0.35 * sin(t * 1.3) + 0.8 * swat, -14.5)
	head.rotation = Vector3(-dy * 0.16 * hot, dx * 0.42 * hot, -dx * 0.10 * hot + 0.035 * sin(t * 0.9))
	head.scale = Vector3(1.0 - 0.012 * sin(t * 1.3), 1.0 + 0.02 * sin(t * 1.3), 1.0 - 0.012 * sin(t * 1.3))
	var lid := head.get_node("Lid") as Node3D
	var fly := bounce(u, 3.6, 0.16)
	var m := mem(a)
	m["lid"] = spring(m.get("lid", Vector2.ZERO), 0.0, 1.5, 0.12, dt)
	if beat > 0.8 and (m.lid as Vector2).y < 0.6 and fly <= 0.0:                # the drum gets under it
		m["lid"] = (m.lid as Vector2) + Vector2(0.0, 1.5)
	lid.position = Vector3(1.3, 10.3 + fly + maxf((m.lid as Vector2).x, 0.0), 0.0)
	lid.rotation.z = -0.20 - 0.05 * sin(t * 1.3 + 0.8) - minf(fly * 0.16, 0.5) * side + 0.10 * (m.lid as Vector2).x
	for i in ARMS.size():
		var rest: Array = ARMS[i][1]
		var lively: float = ARMS[i][2]
		var link := n
		var sum := 0.0
		var tip := Vector2(ARMS[i][0].x, ARMS[i][0].y)
		for k in 4:
			link = link.get_node(("Arm%d" % i) if k == 0 else "Next") as Node3D
			var w := deg_to_rad(rest[k]) + lively * (0.05 + 0.055 * k) * sin(t * (0.95 + 0.07 * i) - k * 0.85 + i * 2.1)
			if i == 0:                                     # the chopsticks try to pick the letter out of the air
				w += [0.30, 0.10, 0.0, 0.0][k] * dy * hot
			if (i == 2 and side > 0.0) or (i == 3 and side < 0.0):
				w += (1.0 if i == 2 else -1.0) * swat * [1.25, 0.55, -0.15, -0.5][k]
			link.rotation.z = w
			sum += w
			if k < 3:
				tip += Vector2(cos(sum), sin(sum)) * TENT[k]
		if i == 0:
			var snap := 0.5 + 0.5 * sin(t * (2.0 + 5.0 * smoothstep(0.5, 1.0, hot)))
			for q in 2:
				var st := link.get_node("Stick%d" % q) as Node3D
				st.rotation.z = -sum + 2.55 + (0.03 + 0.16 * snap) * (1.0 if q == 0 else -1.0)
		if i == 1:
			var cup := n.get_node("Cup") as Node3D
			var c := tip + Vector2(cos(sum - 0.5), sin(sum - 0.5)) * 2.3
			cup.position = Vector3(c.x, c.y + 0.4, ARMS[i][0].z + 1.7)
			cup.rotation.z = 0.10 * sin(t * 1.1) - 0.05


## A lantern fish. She has right of way.
func make_blimp(a: Landmarks.Actor) -> Node3D:
	var n := box("no_fish")
	if n == null:
		return null
	n.position = Vector3(a.x, float(a.data.y), -10.0)
	hang(n, "no_fishjaw", "Jaw", Vector3(-5.3, -0.15, 0))
	hang(n, "no_fishtail", "Tail", Vector3(6.3, 0, 0))
	hang(n, "no_fishfin", "Fin", Vector3(-2.6, -0.9, 3.35))
	hang(n, "no_fishlure", "Lure", Vector3(-6.6, 3.0, 0.4))
	return n


func play_blimp(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var m := mem(a)
	# a few strokes of the tail, then she lets herself be carried back by the air: one long swim that goes nowhere
	var p: Vector2 = m.get("x", Vector2(4.0, 0.0))
	var stroke := smoothstep(-0.35, 0.45, sin(t * 0.31) + 0.10 * p.x)                  # the further back, the harder
	m["beat"] = float(m.get("beat", 0.0)) + dt * lerpf(0.9, 3.3, stroke)
	var tail := sin(m.beat)
	p.y += (-(0.35 + 0.95 * absf(cos(m.beat))) * stroke + 0.34 + 0.16 * breeze(a.x) - p.y * 0.42) * dt
	p.x = clampf(p.x + p.y * dt, -11.0, 11.0)
	m["x"] = p
	var y: Vector2 = spring(m.get("y", Vector2.ZERO), 1.3 * sin(t * 0.23) - 0.5 * p.y, 0.12, 0.5, dt)
	m["y"] = y
	n.position = Vector3(a.x + p.x, float(a.data.y) + y.x, -10.0)
	n.rotation = Vector3(0.0, 0.10 * sin(t * 0.31) + 0.045 * cos(m.beat) * stroke, 0.10 * clampf(-y.y, -1.0, 1.0) - 0.02 * p.y)
	(n.get_node("Jaw") as Node3D).rotation.z = 0.20 + 0.07 * sin(t * 0.9) + 0.22 * smoothstep(0.55, 0.95, near(a, 60.0)) * (0.6 + 0.4 * sin(t * 7.0))
	(n.get_node("Tail") as Node3D).rotation = Vector3(0.0, lerpf(0.22, 0.62, stroke) * tail, 0.05 * sin(m.beat + 1.0))
	(n.get_node("Fin") as Node3D).rotation = Vector3(0.45 + 0.35 * sin(t * 2.1 - 0.6 * stroke), 0.0, 0.15 * sin(t * 2.1 + 0.9))
	# the lamp in front of her is a weight at the end of a rod: it lags behind whatever she does
	var acc: float = (p.y - float(m.get("v", p.y))) / maxf(dt, 0.001)
	m["v"] = p.y
	var lure: Vector2 = m.get("lure", Vector2.ZERO)
	lure.y += (clampf(acc, -4.0, 4.0) * 0.55 + breeze(a.x - 13.0) * 0.16 + y.y * 0.30) * dt
	m["lure"] = spring(lure, 0.0, 0.34, 0.10, dt)
	(n.get_node("Lure") as Node3D).rotation.z = clampf((m.lure as Vector2).x, -0.4, 0.4)


## Last orders. The bar at the end of the quarter, its shutter already half down.
func make_gate(a: Landmarks.Actor) -> Node3D:
	if not kit.has("no_gate"):
		return null
	var n := box("no_gate", true)
	n.add_child(box("no_gatefront", true))
	n.position = Vector3(a.x - 4.0, -0.05, 0.0)
	for i in 8:
		var s := hang(n, "no_slatend" if i == 0 else "no_slat", "Slat%d" % i, Vector3.ZERO, true)
		s.rotation.y = -PI / 3.0
	hang(n, "no_hand", "Hour", Vector3(35.4, 18.4, -19.0), true).scale = Vector3.ONE * 0.74
	hang(n, "no_hand", "Minute", Vector3(35.4, 18.4, -18.8), true)
	hang(n, "no_bell", "Bell", Vector3(9.4, 46.0, -5.0), true)
	return n


func play_gate(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var away := a.x - stage.plane_at.x
	var up := smoothstep(78.0, 24.0, away)
	for i in 8:
		var s := n.get_node("Slat%d" % i) as Node3D
		var z := 19.5 + 3.0 * i + 24.0 * up + 0.10 * sin(t * 1.1) * (1.0 - up)
		s.position = Vector3(0.0, z, -8.5)
		s.visible = z < 45.4
	# five to twelve, until you arrive
	var late := clampf(1.0 - away / 130.0, 0.0, 1.0)
	var m := lerpf(0.60, 0.0, late)
	var tick := floorf(t)
	m += 0.02 * exp(-(t - tick) * 9.0) * sin((t - tick) * 40.0)
	(n.get_node("Minute") as Node3D).rotation.z = m
	(n.get_node("Hour") as Node3D).rotation.z = 0.05 + m * 0.083
	# five metres of bell: somebody gives the rope one good pull, then keeps pulling in time
	var ring := smoothstep(0.02, 0.25, up) * smoothstep(-40.0, 10.0, away)
	var mem_ := mem(a)
	var bell: Vector2 = mem_.get("bell", Vector2(0.03, 0.0))
	if ring > 0.2 and not mem_.get("rung", false):
		bell.y += 1.05
	mem_["rung"] = ring > 0.2
	mem_["bell"] = swing(bell, 3.6, 0.22, dt, 0.5 * ring * signf(bell.y) + breeze(a.x) * 0.10)
	(n.get_node("Bell") as Node3D).rotation.z = clampf((mem_.bell as Vector2).x, -0.75, 0.75)


# --- wind ---------------------------------------------------------------------------------------------------------------------------

func air_source(kind: StringName, _half: float) -> Node3D:
	var n := Node3D.new()
	match kind:
		&"vent":
			if hang(n, "no_pot", "Pot", Vector3(0, 0, -0.45), true) == null:
				return null
			hang(n, "no_potlid", "Lid", Vector3(0, 4.3, -0.45), true)
		&"thermal":
			if hang(n, "no_grill", "Grill", Vector3(0, 0, 0.0), true) == null:
				return null
		&"sink":
			if hang(n, "no_ac", "Box") == null:
				return null
			hang(n, "no_fan", "Fan", Vector3(4.6, 3.75, 1.9))
		_:
			return null
	return n


func play_air_source(kind: StringName, node: Node3D, on: float, dt: float) -> void:
	var t := Stage.now
	var m: Dictionary = node.get_meta("m", {})
	match kind:
		&"vent":
			# the lid lies on the steam: it is thrown up, floats where the jet can just carry it, and comes down with a clang
			var lid := node.get_node("Lid") as Node3D
			var q: Vector2 = m.get("lid", Vector2.ZERO)
			var n := clampi(ceili(dt * 120.0), 1, 12)
			var h := minf(dt, 0.1) / n
			for i in n:
				q.y += (-G + G * on * (2.15 - q.x) * (1.0 + 0.45 * sin(t * 31.0 + i)) - q.y * 1.7) * h
				q.x += q.y * h
				if q.x < 0.0:
					if q.y < -1.2:
						m["tilt"] = (m.get("tilt", Vector2.ZERO) as Vector2) + Vector2(0.0, q.y * (0.5 if sin(t * 57.0) > 0.0 else -0.5))
						m["pot"] = (m.get("pot", Vector2.ZERO) as Vector2) + Vector2(0.0, -q.y * 0.10)
					q = Vector2(0.0, -q.y * 0.32 if q.y < -0.5 else 0.0)
			m["lid"] = q
			m["tilt"] = spring(m.get("tilt", Vector2.ZERO), 0.07 * sin(t * 2.3) * smoothstep(0.1, 0.8, q.x), 1.7, 0.10, dt)
			m["pot"] = spring(m.get("pot", Vector2.ZERO), 0.0, 5.0, 0.10, dt)
			lid.position.y = 4.30 + q.x
			lid.rotation.z = clampf((m.tilt as Vector2).x, -0.05 - 0.35 * q.x, 0.05 + 0.35 * q.x)
			(node.get_node("Pot") as Node3D).rotation.z = (m.pot as Vector2).x
		&"sink":
			# a fan has inertia, and the box hangs on long wires
			m["w"] = lerpf(float(m.get("w", 0.0)), 1.5 + 7.5 * on, 1.0 - exp(-dt * 0.8))
			m["a"] = float(m.get("a", 0.0)) + float(m.w) * dt
			(node.get_node("Fan") as Node3D).rotation.z = -float(m.a)
			m["box"] = swing(m.get("box", Vector2.ZERO), 14.0, 0.10, dt, breeze(node.global_position.x) * 0.25)
			node.rotation.z = (m.box as Vector2).x
	node.set_meta("m", m)


# --- scenery ------------------------------------------------------------------------------------------------------------------------

## A gallows for a spoon. The soup is neon and there is always more.
func make_ladle(a: Landmarks.Actor) -> Node3D:
	var n := box("no_ladlestand", true)
	if n == null:
		return null
	n.position = Vector3(a.x, foot(a.x, 14.0), -19.4)
	hang(n, "no_ladle", "Ladle", Vector3(-1.0, 29.6, -2.6), true)
	hang(n, "no_pour", "Pour", Vector3.ZERO, true)
	return n


func play_ladle(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now + a.x
	var n := a.node
	var m := mem(a)
	if not m.has("soup"):
		m.merge({"soup": fposmod(a.x * 0.013, 0.8), "tilt": Vector2(0.14, 0.0), "top": Vector2(9.4, 0.0), "low": Vector2(9.4, 0.0), "flow": 0.0})
	# It fills until it is heavier than its handle, tips over, runs empty and swings back: nobody has to hold it.
	var soup: float = m.soup
	var tilt: Vector2 = spring(m.tilt, lerpf(0.15, -0.25, smoothstep(0.40, 0.92, soup)), 0.14, 0.38, dt)
	var out := clampf((-0.02 - tilt.x) / 0.14, 0.0, 1.0) * smoothstep(0.0, 0.10, soup)
	soup = clampf(soup + (0.09 - 0.30 * out) * dt, 0.0, 1.0)
	m["soup"] = soup
	m["tilt"] = tilt
	(n.get_node("Ladle") as Node3D).rotation.z = tilt.x + 0.008 * breeze(a.x)
	# What leaves the lip falls: first its front end, later its back end.
	var lip := Vector2(-1.0, 29.6) + Vector2(12.0, -4.4).rotated(tilt.x)
	var top: Vector2 = m.top
	var low: Vector2 = m.low
	m["flow"] = lerpf(float(m.flow), out, 1.0 - exp(-dt * 6.0))
	if out > 0.04:
		if top.x < lip.y - 1.0 and low.x <= 9.45:                      # the first drop
			low = Vector2(lip.y, 0.0)
		top = Vector2(lip.y, 0.0)
	else:
		top.y += G * dt
		top.x = maxf(top.x - top.y * dt, 9.4)
	low.y += G * dt
	low.x = maxf(low.x - low.y * dt, 9.4)
	m["top"] = top
	m["low"] = low
	var s := n.get_node("Pour") as Node3D
	var long := top.x - low.x
	s.visible = long > 0.15
	s.position = Vector3(lip.x - 0.3 + 0.10 * sin(t * 3.0), top.x, -2.8)
	s.scale = Vector3(maxf(0.35 + 0.65 * float(m.flow), 0.02) * (1.0 + 0.06 * sin(t * 11.0)), maxf(long, 0.1) / 12.0, 1.0)
	var hits := s.visible and low.x < 9.6
	steam(n.position + Vector3(6.4, 10.4, -3.6), dt, 5.0, 2.0 if hits else 1.3, 0.20 if hits else 0.34)
	if hits and fposmod(Stage.now, 0.12) < dt and absf(a.x - stage.view.x) < 90.0:                                  # and splashes
		fx.put(Fx.BLOT, n.position + Vector3(lip.x - 0.3, 9.7, -2.2), Vector3(fx.r(-3.5, 3.5), fx.r(3.0, 6.5), fx.r(0.0, 1.5)), fx.r(0.14, 0.30), 0.9, Color("ff8a2a"), 0.7, G, 0.2)


## The fire brigade's eel, out for its walk.
func make_parade(a: Landmarks.Actor) -> Node3D:
	if not kit.has("no_eelhead"):
		return null
	var n := Node3D.new()
	hang(n, "no_eelhead", "Head", Vector3.ZERO, true)
	for i in 6:
		hang(n, "no_eeltail" if i == 5 else "no_eelseg", "Seg%d" % i, Vector3.ZERO, true)
	for i in 7:
		hang(n, "no_bearer", "Man%d" % i, Vector3.ZERO, true)
	n.position = Vector3(a.x, 0.0, -20.6)
	return n


func play_parade(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now
	var n := a.node
	var m := mem(a)
	# they carry it: the wave in its back comes from their arms, their feet stay on the street
	var at := Vector2(5.0 + 5.0 * sin(t * 0.33) + 0.9 * sin(t * 1.1), ground(a.x + 5.0) + 7.30 + 0.50 * sin(t * 2.0))
	var head := n.get_node("Head") as Node3D
	head.position = Vector3(at.x, at.y, 0.0)
	head.rotation.z = 0.14 * sin(t * 2.0 + 0.9)
	_man(n, m, 0, head, 1.6, a.x, dt)
	for i in 6:
		var s := n.get_node("Seg%d" % i) as Node3D
		var w := 0.20 * sin(t * 2.0 - (i + 1) * 0.95) - 0.6 * (ground(a.x + at.x - 3.4) - ground(a.x + at.x)) / 3.4
		s.position = Vector3(at.x, at.y, -0.03 * (i + 1))
		s.rotation.z = w
		at -= Vector2(cos(w), sin(w)) * 3.4
		_man(n, m, i + 1, s, -1.2 if i == 5 else -1.7, a.x, dt)


## A man under his pole: his hands are where the pole is, he runs as fast as it moves, and when it goes up too far he hangs on.
func _man(n: Node3D, m: Dictionary, i: int, over: Node3D, along: float, x0: float, dt: float) -> void:
	const GRIP := 2.05                       # how high he holds it
	const END := 6.45                        # how far down the pole goes
	var man := n.get_node("Man%d" % i) as Node3D
	var w := over.rotation.z
	var street := ground(x0 + over.position.x + along)
	var s := (over.position.y + along * sin(w) - street - GRIP) / cos(w)
	var lift := maxf(s - END, 0.0) * cos(w)
	var x := over.position.x + along * cos(w) + minf(s, END) * sin(w)
	var k := "m%d" % i
	var was: Vector2 = m.get(k, Vector2(x, 0.0))                # where he was, how far he has run
	var v := clampf((x - was.x) / maxf(dt, 0.001), -4.0, 4.0)
	was.y += absf(x - was.x)
	was.x = x
	m[k] = was
	var lean: Vector2 = spring(m.get(k + "v", Vector2.ZERO), v, 1.4, 0.7, dt)
	m[k + "v"] = lean
	var run := clampf(absf(lean.x) / 1.6, 0.0, 1.0)
	man.position = Vector3(x, street - 0.05 + lift + 0.24 * run * absf(sin(was.y * PI / 1.15 + i * 1.7)), -0.2)
	man.rotation.z = -0.055 * lean.x + 0.05 * run * sin(was.y * PI / 1.15 + i * 1.7)


## The doorman. Has waved at every letter so far.
func make_lucky(a: Landmarks.Actor) -> Node3D:
	var n := box("no_lucky", true)
	if n == null:
		return null
	n.scale = Vector3.ONE * float(a.data.get("s", 1.0))
	n.position = Vector3(a.x, foot(a.x, 4.0), -19.4)
	hang(n, "no_luckyarm", "Arm0", Vector3.ZERO, true)
	hang(n, "no_luckyhand", "Fore0", Vector3.ZERO, true)
	return n


func play_lucky(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now + a.x * 0.1
	var hi := smoothstep(0.05, 0.5, near(a, 110.0)) * smoothstep(-0.25, 0.05, sin(t * 0.9))     # he does stop for breath
	var hand := Vector2(-10.2 + 0.5 * sin(t * 1.2), 17.5 + 0.5 * sin(t * 0.9)).lerp(Vector2(-9.4 + 2.3 * sin(t * 5.0), 24.0 + 0.6 * cos(t * 10.0)), hi)
	reach_for(a.node, 0, Vector2(-4.9, 15.4), hand, 1.0, 5.0, 5.9, -3.2)
	a.node.rotation.z = 0.012 * sin(t * 1.4) + 0.012 * hi * sin(t * 5.0)


## Dinner for forty, going round. You get back what you sent away, only later.
const DISHES := ["a", "c", "b", "d", "a", "b"]


func make_susan(a: Landmarks.Actor) -> Node3D:
	var n := box("no_susan", true)
	if n == null:
		return null
	n.position = Vector3(a.x, foot(a.x, 5.0), -32.9)
	hang(n, "no_susantop", "Table", Vector3(0, 11.0, 0), true)
	hang(n, "no_parasol", "Parasol", Vector3(0, 22.4, 0), true)
	for i in 8:
		hang(n, "no_susanlamp", "Lamp%d" % i, Vector3(0, 22.2, 0), true)
	for i in DISHES.size():
		hang(n, "no_dish_" + DISHES[i], "Dish%d" % i, Vector3(0, 11.0, 0), true)
	return n


func play_susan(a: Landmarks.Actor, dt: float) -> void:
	var t := Stage.now + a.x * 0.1
	var n := a.node
	var w := fposmod(t * 0.22, TAU)
	var back := fposmod(-t * 0.10, TAU)
	(n.get_node("Table") as Node3D).rotation.y = w
	var m := mem(a)
	var par := n.get_node("Parasol") as Node3D
	par.rotation.y = back
	par.position.y = 22.4 + 0.10 * sin(t * 1.1)
	for i in 8:
		var l := n.get_node("Lamp%d" % i) as Node3D
		var u := back + i * TAU / 8.0
		l.position = Vector3(sin(u) * 11.4, 22.1 + 0.10 * sin(t * 1.1), cos(u) * 11.4)
		var q: Vector2 = swing(m.get(i, Vector2.ZERO), 2.4, 0.28, dt, breeze(a.x + l.position.x) * 0.75)
		m[i] = q
		l.rotation.z = q.x
	for i in DISHES.size():
		var d := n.get_node("Dish%d" % i) as Node3D
		var u := w + i * TAU / DISHES.size()
		d.position = Vector3(sin(u) * 7.4, 11.02, cos(u) * 7.4)
		d.rotation.y = 0.22 * sin(u)
		match DISHES[i]:
			"a": d.rotation.z = 0.02 * sin(t * 3.1 + i)
			"b":                                          # pudding, by nature: the drum hits it, it takes its time to calm down
				var q: Vector2 = m.get("b%d" % i, Vector2.ZERO)
				if stage.beat.x > 0.75 and absf(q.y) < 0.5:
					q.y -= 0.75
				q = spring(q, 0.0, 1.9, 0.085, dt)
				m["b%d" % i] = q
				var k := clampf(q.x, -0.12, 0.12)
				d.scale = Vector3(1.0 - k * 0.5, 1.0 + k, 1.0 - k * 0.5)
			"c", "d":
				if cos(u) > -0.3:
					steam(n.position + d.position + Vector3(0, 2.6, 0.6), dt, 0.7, 0.75, 0.45)


## Fifty metres of chopsticks and light bulbs between two bedtimes.
func make_bridge(a: Landmarks.Actor) -> Node3D:
	if not kit.has("no_bridge"):
		return null
	var n := Node3D.new()
	hang(n, "no_bridge", "Left", Vector3.ZERO, true)
	hang(n, "no_bridge", "Right", Vector3(50.0, 0, 0), true).scale.x = -1.0
	for i in 2:
		hang(n, "no_walker", "Man%d" % i)
	n.position = Vector3(a.x - 25.0, float(a.data.get("y", 26.0)) + foot(a.x, 25.0), -20.4)
	return n


func play_bridge(a: Landmarks.Actor, _dt: float) -> void:
	var t := Stage.now
	var on := smoothstep(0.0, 1.0, (stage.front - a.x - 25.0) / 20.0)
	for i in 2:
		var m := a.node.get_node("Man%d" % i) as Node3D
		var walk := 44.0 / (1.5 + 0.35 * i)
		var u := fposmod(t + i * 27.0 + a.x, 2.0 * walk + 4.0)             # across, two seconds of looking at the lights, and back
		var home := u > walk + 2.0
		if home:
			u -= walk + 2.0
		var way := minf(u / walk, 1.0) * 44.0
		var face := cos(PI * smoothstep(0.7, 1.2, u - walk)) * (-1.0 if home else 1.0)      # cut out of paper: he turns round like a page
		var step := sin(way * PI / 0.75)
		m.position = Vector3(47.0 - way if home else 3.0 + way, 0.10 * absf(step), -1.5 - 0.6 * i)
		m.rotation.z = 0.05 * step
		m.scale = Vector3(signf(face) * maxf(absf(face), 0.05), 1.0, 1.0) * maxf(on, 0.001)


## Dumplings for four hundred, four at a time.
func make_wok(a: Landmarks.Actor) -> Node3D:
	var n := box("no_wokstove", true)
	if n == null:
		return null
	n.position = Vector3(a.x, foot(a.x, 7.0), -19.4)
	hang(n, "no_wok", "Wok", Vector3(-1.5, 11.0, -6.0), true)
	for i in 4:
		hang(n, "no_dumpling", "Dump%d" % i, Vector3.ZERO, true)
	return n


func play_wok(a: Landmarks.Actor, dt: float) -> void:
	var n := a.node
	var m := mem(a)
	if not m.has("d"):
		var d := []
		for i in 4:
			d.append({"x": -2.6 + 1.9 * i, "y": 0.0, "vx": 0.0, "vy": 0.0, "a": 0.0, "w": 0.0, "fat": Vector2.ZERO, "air": false})
		m.merge({"d": d, "pan": Vector2(0.06, 0.0), "high": Vector2.ZERO, "t": 0.0, "threw": true})
	# dip, flick, wait until everybody is back in the pan
	m["t"] = float(m.t) + dt
	var c: float = m.t
	var dip := smoothstep(0.0, 0.40, c) * smoothstep(0.62, 0.45, c)
	var pan: Vector2 = spring(m.pan, 0.06 - 0.10 * dip, 1.15, 0.30, dt)
	var high: Vector2 = spring(m.high, -0.55 * dip, 1.25, 0.32, dt)
	if c > 0.47 and not m.threw:
		m["threw"] = true
		pan.y += 1.25
		high.y += 6.5
		for i in 4:
			var d: Dictionary = m.d[i]
			var x0: float = -2.6 + 1.9 * i
			d.vy = [12.6, 14.4, 13.4, 15.2][(i + int(Stage.now)) % 4]                 # 8 to 12 m up, 2.6 to 3.1 s in the air
			d.vx = (x0 - float(d.x)) / (2.0 * d.vy / G) + (0.25 if i % 2 else -0.25)
			d.w = (TAU if i % 2 else -TAU) * (1.0 + i % 2) / (2.0 * d.vy / G)
			d.air = true
	var up := false
	for i in 4:
		var d: Dictionary = m.d[i]
		if d.air:
			up = true
			d.vy = float(d.vy) - G * dt
			d.x = float(d.x) + float(d.vx) * dt
			d.y = float(d.y) + float(d.vy) * dt
			d.a = float(d.a) + float(d.w) * dt
			if d.y <= 0.0 and d.vy < 0.0:
				high.y += float(d.vy) * 0.09                             # the pan feels every one of them
				pan.y -= float(d.vy) * 0.010 * signf(float(d.x))
				d.fat = (d.fat as Vector2) + Vector2(0.0, minf(-float(d.vy), 14.0) * 0.20)
				d.y = 0.0
				if d.vy < -4.0:
					d.vy = -float(d.vy) * 0.16
					fx.put(Fx.PUFF, n.position + Vector3(d.x, 9.9, -4.4), Vector3(fx.r(-1.5, 1.5), 3.0, 0.5), fx.r(0.9, 1.5), 0.8, Color("e9c6a4"), 0.1, -0.5, 0.8)
				else:
					d.air = false
					d.vy = 0.0
		else:
			d.a = lerpf(float(d.a), roundf(float(d.a) / TAU) * TAU, 1.0 - exp(-dt * 6.0))                    # it rolls onto its bottom
		d.fat = spring(d.fat, 0.0, 2.4, 0.14, dt)
		var k := clampf((d.fat as Vector2).x, -0.2, 0.32)
		var e := n.get_node("Dump%d" % i) as Node3D
		var lie := high.x + sin(pan.x - 0.06) * (float(d.x) + 1.5) if not d.air else 0.0
		e.position = Vector3(d.x, 9.62 + maxf(float(d.y), 0.0) + lie - 0.75 * maxf(k, 0.0), -5.2 - 0.7 * (i % 2))
		e.rotation = Vector3(0.0, 0.4 * i, d.a)
		e.scale = Vector3(1.0 + 0.5 * k, 1.0 - k, 1.0 + 0.5 * k)
	if not up and c > 1.6 + 1.2 * fposmod(a.x * 0.1 + floorf(Stage.now * 0.2) * 0.618, 1.0) and m.threw:
		m["t"] = 0.0
		m["threw"] = false
	m["pan"] = pan
	m["high"] = high
	var w := n.get_node("Wok") as Node3D
	w.rotation.z = clampf(pan.x, -0.2, 0.4)
	w.position.y = 11.0 + high.x
	steam(n.position + Vector3(0.0, 12.4, -5.0), dt, 4.0, 1.5, 0.26)
