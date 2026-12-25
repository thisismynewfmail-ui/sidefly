class_name Traffic
extends Fleet
## Everybody who is on the road tonight. Each lane is a ring a little longer than the widest view; whoever drives out of the
## picture comes back in on the other side. Drivers keep their distance, crawl up hills, brake into dips, honk and stare.
##
## The rules come from the district's look:
##   "road": [{"z": -8.6, "dir": 1, "speed": [11, 14], "n": 6, "mix": {"coupe": 3, "van": 2}, "gap": 3.0}, …]
## In "mix" a list of rigs in one string, "loco+wagon+wagon", is a train: one driver, everybody else hangs on behind.
## A lane on "water": true carries boats.

const NOSE := 0.7                        ## metres between two coupled wagons


class Unit:
	var rigs: Array[Rig] = []
	var off := PackedFloat32Array()        ## how far each middle lies behind the front of the first
	var slack := PackedFloat32Array()      ## couplings give a little
	var slack_v := PackedFloat32Array()
	var long := 6.0
	var x := 0.0                           ## its front
	var v := 0.0
	var a := 0.0
	var want := 10.0
	var pull := 3.0
	var fright := 0.0                      ## seconds of standing on the brake
	var seed_ := 0.0
	var shown := false
	var away := false                      ## beyond the end of the road: not there at all
	var up := 0.0                          ## flyers: how high above their lane
	var puff := 0.0


class Lane:
	var z := -8.6
	var y := 0.0
	var dir := 1.0
	var water := false
	var air := false                       ## nobody touches the ground, and nobody waits for anybody
	var bob := 0.8                         ## how far the air carries them up and down
	var units: Array[Unit] = []            ## in the order they drive
	var gap := 2.5
	var stop := INF                        ## the road ends here: they queue up in front of it, and nobody comes from the other side
	var fresh := true                      ## not looked at yet


var lanes: Array[Lane] = []
var terrain: Terrain
var fx: Fx
var on_road := PackedFloat32Array()      ## where those in the near lanes are right now
var draught := PackedFloat32Array()      ## and how hard each of them blows on what stands at the kerb
var beat := Vector4.ZERO
var letter := Vector2(0, 1e6)
var water: Node3D                        ## the sea, if there is one: boats are mirrored in it
var seed_ := 1
var _wide := 2.4
var _was := 1e9
var _smoke := Color("cfc4d8")


func setup(look: Dictionary, t: Terrain, s: int) -> void:
	terrain = t
	seed_ = s
	if not load_set(String(look.set)):
		return
	_smoke = look.get("smoke", _smoke)
	on_ground(t)
	for d: Dictionary in look.get("road", []):
		_lane(d)
	if shades:
		for l in lanes:                        # look under every floor now, not when the first of them drives by
			for u in l.units:
				for g in u.rigs:
					_tube(g.def.body)


func _lane(d: Dictionary) -> void:
	var l := Lane.new()
	l.z = d.z
	l.y = d.get("y", 0.0)
	l.dir = signf(float(d.get("dir", 1)))
	l.water = d.get("water", false)
	l.air = d.get("air", false)
	l.bob = d.get("bob", 0.8)
	l.gap = d.get("gap", 2.5)
	l.stop = d.get("stop", terrain.length - 7.0 if terrain.length < 1e6 else INF)       # a gate is not a tunnel
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed_, "road", d.z])
	# the kinds take turns the way cards are dealt, so the same one never follows itself while there is another
	var deck: Array[String] = []
	var left: Dictionary = (d.mix as Dictionary).duplicate()
	var usual := 2.0 * (Stage.HALF * 1.778 * (70.0 - l.z) + 20.0)
	var n := maxi(1, roundi(float(d.n) * ring(l.z) / maxf(usual, 160.0)))
	var last := ""
	for i in n:
		if left.values().reduce(func(a: int, b: int) -> int: return a + b, 0) <= 0:
			left = (d.mix as Dictionary).duplicate()
		var pick := City._pick(left, r)
		if pick == last and left.size() > 1:
			for k: String in left:
				if k != last and int(left[k]) > 0:
					pick = k
					break
		left[pick] = int(left[pick]) - 1
		if left[pick] <= 0:
			left.erase(pick)
			if left.is_empty():
				left = (d.mix as Dictionary).duplicate()
		deck.append(pick)
		last = pick
	var all := 0.0
	for id in deck:
		var u := Unit.new()
		u.seed_ = r.randf()
		u.up = r.randf() * float(d.get("spread", 0.0))
		var at := 0.0
		for k: String in id.split("+"):
			if not rigs.has(k):
				push_error("the fleet has no rig " + k)
				return
			var g := make(k, r.randf())
			g.z = l.z
			var shade_ := r.randf_range(0.90, 1.06)
			g.tint = Color(shade_ * r.randf_range(0.97, 1.03), shade_, shade_ * r.randf_range(0.97, 1.03))
			var front := float(g.def.nose) if l.dir > 0.0 else -float(g.def.tail)          # from the middle to its front end
			var back := -float(g.def.tail) if l.dir > 0.0 else float(g.def.nose)
			u.off.append(at + front)
			u.slack.append(0.0)
			u.slack_v.append(0.0)
			at += front + back + float(g.def.get("hitch", NOSE))
			u.rigs.append(g)
			u.pull = minf(u.pull, float(g.def.get("pull", 3.0)))
		u.long = at - float(u.rigs[-1].def.get("hitch", NOSE))
		var sp: Array = d.speed
		u.want = r.randf_range(sp[0], sp[1]) * float(u.rigs[0].def.get("top", 1.0))
		u.v = u.want * 0.9
		l.units.append(u)
		all += u.long
	# spread over the ring, unevenly, like people
	var ring_ := ring(l.z)
	var free := maxf(ring_ - all, 1.0)
	var parts := []
	var sum := 0.0
	for u in l.units:
		var q := r.randf_range(0.5, 1.5)
		parts.append(q)
		sum += q
	var x := 0.0
	for i in l.units.size():
		l.units[i].x = x * l.dir
		x -= l.units[i].long + free * float(parts[i]) / sum
	l.units.reverse()                        # so that the next one in the list is the one in front
	lanes.append(l)


## The stretch of road the traffic goes round on. As long as the widest view: zooming must not shuffle the cars.
func ring(z: float) -> float:
	return snappedf(2.0 * Stage.HALF * _wide * (140.0 - z) + 60.0, 10.0)


func show_view(cx: float, half: Callable, dt: float) -> void:
	if not ready_:
		return
	_wide = maxf(2.4, (half.call(-100.0) - half.call(0.0)) / (100.0 * Stage.HALF))
	on_road.clear()
	draught.clear()
	if absf(cx - _was) > 60.0:                 # another place altogether: nobody has seen anybody yet
		for l in lanes:
			l.fresh = true
	_was = cx
	begin()
	for l in lanes:
		_drive(l, cx, half.call(l.z) + 12.0, minf(dt, 0.1))
	flush()


func road(l: Lane) -> Callable:
	if l.water:
		return func(x: float) -> float: return l.y + terrain.height(x, Stage.now)
	return func(x: float) -> float: return l.y + terrain.height(x) + _joint(x)


## The street is laid board by board, the rails piece by piece: every twelve metres a joint that everybody feels in the springs.
static func _joint(x: float) -> float:
	return 0.032 * maxf(1.0 - absf(fposmod(x, 12.0) - 6.0) / 0.4, 0.0)


## What carries a flyer: a road that is not there, never quite level.
func _breeze(l: Lane, u: Unit) -> Callable:
	var h := l.y + u.up
	var s := u.seed_ * 40.0
	var b := l.bob
	return func(x: float) -> float: return h + b * (0.6 * sin(x * 0.11 + s) + 0.4 * sin(x * 0.27 + Stage.now * 0.9 + s * 2.0) + 0.35 * sin(Stage.now * 1.3 + s))


func _drive(l: Lane, cx: float, hw: float, dt: float) -> void:
	var n := l.units.size()
	var long := ring(l.z)
	var street := road(l)
	for u in l.units:
		var at := cx + fposmod(u.x - cx + long * 0.5, long) - long * 0.5
		if absf(at - u.x) > 1.0:
			u.shown = false
		u.x = at
		# nobody disappears or turns up while somebody is watching
		if l.fresh or absf(at - l.dir * u.long * 0.5 - cx) > hw + u.long * 0.5:
			u.away = at > l.stop + (u.long if l.dir < 0.0 else 0.5)
	l.fresh = false
	for i in n:
		var u := l.units[i]
		if u.away:
			continue
		# how far to the one in front, and is it slower?
		var free := 1e6
		var dv := 0.0
		for k in range(1, n):
			var f := l.units[(i + k) % n]
			if not f.away:
				free = fposmod((f.x - u.x) * l.dir, long) - f.long
				dv = u.v - f.v
				break
		if l.dir > 0.0 and l.stop - u.x < free:
			free = maxf(l.stop - u.x, 0.05)
			dv = u.v
		if l.air:
			free = maxf(l.stop - 4.0 - u.x, 0.05) if l.dir > 0.0 else 1e6
			dv = u.v if free < 60.0 else 0.0
		u.a = _wish(l, u, free, dv, dt)
	for u in l.units:
		if u.away:
			u.shown = false
			u.v = u.want * 0.8
			continue
		u.v = maxf(u.v + u.a * dt, 0.0)
		u.x += u.v * l.dir * dt
		if absf(u.x - l.dir * u.long * 0.5 - cx) > hw + u.long * 0.5:
			u.shown = false
			continue
		_show(l, u, dt, street if not l.air else _breeze(l, u))


## What the driver does with the pedals: metres per second squared, what is left of it after the hill had its say.
func _wish(l: Lane, u: Unit, free: float, dv: float, dt: float) -> float:
	var mid := u.x - l.dir * u.long * 0.5
	var hill := 0.0
	if not l.water and not l.air:
		hill = Rig.G * terrain.slope(mid) * l.dir * 0.8
	var want := u.want * (1.0 + 0.10 * sin(Stage.now * 0.21 + u.seed_ * 40.0))
	var keep := l.gap + u.v * 0.75 + u.v * dv / 6.0
	var pedal := u.pull * (1.0 - pow(u.v / maxf(want, 0.1), 4.0)) - 3.2 * pow(maxf(keep, 0.0) / maxf(free, 0.3), 2.0)
	if u.fright > 0.0:
		u.fright -= dt
		pedal = -7.0 if u.v > 1.0 else 0.0
	pedal = clampf(pedal + hill, -8.0, u.pull)       # the engine helps against the hill, as far as it can
	return clampf(pedal - hill, -9.0, 5.0)


func _show(l: Lane, u: Unit, dt: float, street: Callable) -> void:
	if shades:
		shades.lift = l.y
	var push := -u.a                                 # everything behind the engine bunches up when it brakes
	var give := 0.0
	for i in u.rigs.size():
		var g := u.rigs[i]
		if i > 0:
			u.slack_v[i] += (push * 0.25 - u.slack[i] * 60.0 - u.slack_v[i] * 4.0) * minf(dt, 0.05)
			u.slack[i] += u.slack_v[i] * minf(dt, 0.05)
			give = clampf(give + u.slack[i], -0.3, 0.3)
		var at := u.x - l.dir * (u.off[i] - give)
		g.beat = beat
		g.near = clampf(1.0 - Vector2(at - letter.x, 2.0 - letter.y).length() / 42.0, 0.0, 1.0)
		g.brake = move_toward(g.brake, 1.0 if u.a < -0.9 or u.v < 0.4 else 0.0, dt * 7.0)
		if g.def.has("hop"):
			_hop(g, dt)
		if not u.shown:
			g.settle(at, street)
			g.v = u.v * l.dir
		g.ride(dt, at, u.v * l.dir, u.a * l.dir, street)
		show_rig(g, l.air or l.water)
		if g.scrape > 0.03 and fx and fx.r(0, 1) < dt * 30.0:
			fx.put(Fx.SPARK, Vector3(g.x + g.scrape_at, g.y + g.scrape_at * sin(g.p) + 0.3, l.z + 0.2), Vector3(-l.dir * fx.r(2.0, 7.0), fx.r(1.0, 4.0), fx.r(0.0, 2.0)), fx.r(0.10, 0.22), fx.r(0.25, 0.5), Color("ffc24a"), 1.0, 12.0, 0.6)
		if l.water and water:
			water.reflect([l.z, u.seed_, i], kit.meshes.get(g.def.body), Vector3(g.x, g.y, l.z))
		if not l.water and not l.air and l.z > -11.0:
			on_road.append(at)
			draught.append(u.v * absf(u.v) * l.dir * 0.010 * clampf((float(g.def.nose) - float(g.def.tail)) / 7.0, 0.5, 1.5))
	u.shown = true
	_puff(l, u, dt)


## Hydraulics, for those who want to dance: front and back take turns, never more than the springs can calm down again.
func _hop(g: Rig, dt: float) -> void:
	var h: float = g.def.hop
	var calm := clampf(1.0 - absf(g.w) * 1.6, 0.0, 1.0)
	for i in g.lift.size():
		var turn_ := (i == 0) == (fmod(beat.w * 4.0, 2.0) < 1.0)
		g.lift[i] = lerpf(g.lift[i], h * beat.x * calm if turn_ else 0.0, 1.0 - exp(-dt * 16.0))


## The harder the engine works, the more it puffs.
func _puff(l: Lane, u: Unit, dt: float) -> void:
	var g := u.rigs[0]
	if fx == null or not g.def.has("puff"):
		return
	var hill := 0.0 if l.water or l.air else Rig.G * terrain.slope(g.x) * l.dir * 0.8
	var load_ := clampf((u.a + hill) / maxf(u.pull, 0.5), 0.0, 1.0)
	u.puff += dt * (0.7 + 3.4 * load_) * (0.35 if fx.calm else 1.0)
	if u.puff < 1.0:
		return
	u.puff = fposmod(u.puff, 1.0)
	var at := g.pose() * (g.def.puff as Vector3)
	var up: bool = g.def.get("chimney", false)
	var vel := Vector3(-l.dir * 0.5, 2.6, 0.2) if up else Vector3(-l.dir * 2.0, 0.7, 0.3)
	fx.put(Fx.PUFF, at, vel + Vector3(u.v * l.dir * 0.25, 0, 0), fx.r(0.28, 0.5) * (1.0 + load_), fx.r(0.7, 1.3), g.def.get("smoke", _smoke), 0.0, -1.0, 1.3)


## Something came down right beside them: everybody near stands on the brake. How many that were?
func startle(x: float, reach := 13.0) -> int:
	var n := 0
	for l in lanes:
		if l.water or l.air:
			continue
		for u in l.units:
			if u.shown and absf(u.x - l.dir * u.long * 0.5 - x) < reach + u.long * 0.5:
				u.fright = 0.45 + 0.4 * u.seed_
				n += 1
	return n


## Wind along the street: bodies rock, aerials bend.
func blow(x: float, reach: float, power: float) -> void:
	for l in lanes:
		for u in l.units:
			for g in u.rigs:
				var d := absf(g.x - x)
				if u.shown and d < reach:
					var k := power * (1.0 - d / reach)
					g.shove(0.8 * k, -0.35 * k)
					for b in g.bits:
						b.tv -= 2.0 * k
