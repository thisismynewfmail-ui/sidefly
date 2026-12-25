class_name PlaneStats
extends RefCounted
## Turns owned upgrades and equipped charms into numbers the simulation can use.
## The game, the shop preview and the balancing bots all build their plane here.

var throw_min := 6.5
var throw_max := 17.0
var cd0 := 0.055
var k_ind := 0.14
var kl := 0.1185
var alpha_stall := deg_to_rad(16.0)
var friction := 0.36
var gravity := 1.0

var steer := 0                 ## 0 = no controls yet
var elevator_up := deg_to_rad(15.0)
var elevator_down := deg_to_rad(15.0)
var servo := 9.0
var hold := 0.42

var coin_value := 10
var coin_reach := 1.25         ## metres from the plane's middle
var ink_chance := 0.0          ## golden ink: worth five
var clover := 0.0              ## chance a coin counts twice
var streak_gain := 0.0         ## multiplier added per coin in a streak
var streak_cap := 1.0
var streak_time := 1.7         ## seconds a streak survives without a coin
var comet_time := 0.0          ## seconds of double coins after a boost

var kicks := 0                 ## rubber band charges
var kick_speed := 0.0
var bounces := 0
var rescues := 0
var fuel := 0.0                ## seconds of rocket
var thrust := 10.0
var gyro := 0
var sail := 0.0
var wind_gain := 1.0
var wind_life := 1.0
var burn_life := 1.0

var steady := false            ## architect's eraser
var skim_pay := false
var left_pay := 1.0
var train_life := 1.0
var whale_call := false
var compass := false

var golden := false            ## fortunes: coins count double, a push at the start, cranes come closer
var tailwind := false
var bird_reach := 0.0
var mouth := 0.56              ## the share of the time the Snapper is open


static func build(lv: Dictionary, charms: Array = [], fortunes: Dictionary = {}) -> PlaneStats:
	var s := PlaneStats.new()
	var l := func(id: String) -> int: return int(lv.get(id, 0))
	s.throw_max = 17.0 + 1.7 * l.call("arm")
	s.throw_min = 6.5 + 0.5 * l.call("arm")
	s.cd0 = 0.055 * pow(0.885, l.call("crease"))
	s.k_ind = 0.14 * pow(0.90, l.call("wings"))
	s.kl = 0.1185 * (1.0 + 0.05 * l.call("wings"))
	s.friction = 0.36 * pow(0.70, l.call("wax"))
	s.steer = l.call("steer")
	match s.steer:
		0, 1: pass
		2: s.servo = 12.0
		3: s.servo = 12.0; s.alpha_stall += deg_to_rad(1.5)
		4: s.servo = 13.0; s.alpha_stall += deg_to_rad(1.5); s.elevator_up = deg_to_rad(18.0); s.elevator_down = deg_to_rad(18.0)
		_: s.servo = 15.0; s.alpha_stall += deg_to_rad(3.0); s.elevator_up = deg_to_rad(21.0); s.elevator_down = deg_to_rad(21.0)
	s.coin_value = Upgrades.FOIL_VALUES[l.call("foil")]
	s.coin_reach = 1.25 + 0.8 * l.call("clip")
	var b: int = l.call("band")
	s.kicks = 0 if b == 0 else 1 + b / 2
	s.kick_speed = 0.0 if b == 0 else 8.0 + 1.6 * b
	s.bounces = l.call("eraser")
	s.streak_gain = 0.0125 * l.call("press")       # full bonus at a streak of 20, at every level
	s.streak_cap = 1.0 + 0.25 * l.call("press")
	s.wind_gain = 1.0 + 0.18 * l.call("scoop")
	s.wind_life = 1.0 + 0.12 * l.call("scoop")
	s.rescues = l.call("crane")
	s.ink_chance = 0.04 * l.call("ink")
	var r: int = l.call("rocket")
	s.fuel = 0.0 if r == 0 else 0.6 + 0.4 * r
	s.gyro = l.call("gyro")
	s.alpha_stall += deg_to_rad(2.0) * s.gyro
	s.sail = 0.035 * l.call("sail")
	var c: int = l.call("comet")
	s.comet_time = 0.0 if c == 0 else 1.0 + c
	for id: String in charms:
		match id:
			"stamp": s.left_pay = 10.0
			"clover": s.clover = 0.125
			"feather": s.gravity *= 0.92
			"compass": s.compass = true
			"ticket": s.train_life = 1.6
			"whisker": s.skim_pay = true
			"matchbook": s.burn_life = 1.3
			"shell": s.wind_life *= 1.35
			"spout": s.whale_call = true
			"eraser": s.steady = true
			"rose": s.streak_time *= 2.0
			"pebble": s.gravity *= 0.92
			"whistle": s.bird_reach = 22.0
			"tooth": s.mouth = 0.76
	for id: String in fortunes:
		if int(fortunes[id]) <= 0:
			continue
		match id:
			"golden": s.golden = true
			"tail": s.tailwind = true
			"light": s.gravity *= 0.80
			"guard": s.rescues += 1
	return s


func apply(m: FlightModel) -> void:
	m.cd0 = cd0
	m.k_ind = k_ind
	m.kl = kl
	# Hands off, the plane settles a little faster than best glide. Less drag means a faster best glide,
	# so sharper creases do not only fly further, they fly quicker.
	m.alpha_trim = 0.76 * sqrt(cd0 / k_ind) / m.cla
	m.alpha_stall = alpha_stall
	m.friction = friction
	m.elevator_up = elevator_up
	m.elevator_down = elevator_down
	m.servo_rate = servo
	m.hold_rate = hold


func best_glide() -> float:
	return 1.0 / (2.0 * sqrt(cd0 * k_ind))
