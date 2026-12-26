class_name FlightModel
extends RefCounted
## Longitudinal (side view) flight dynamics of a paper aeroplane.
##
## Metres, seconds, radians. Mass is normalised to 1, so every force below is an acceleration.
## Nothing in here knows about rendering, upgrades or worlds: it takes numbers, gives numbers, and
## runs at a fixed step, so the game, the tests and the balancing bots all fly the same aeroplane.
##
## What is modelled
##  * attached lift up to a critical angle of attack, then separated flat-plate flow (the stall)
##  * a separation state with lag and hysteresis: lowering the nose is what ends a stall
##  * drag polar CD0 + K*CL^2, separation drag, ground effect
##  * pitch as a real degree of freedom: static stability, damping, stall break
##  * flaps in the wings: they turn the nose and bend the wing at the same time, so the path follows the nose. There is no
##    stall button and no timer: whoever holds the nose up runs out of speed, and a wing that is too slow lets go by itself
##  * wing spread: fingers pinch the keel, so the wings leave the hand folded and spring open over
##    the next second or two. Until then they carry less, which is why a hard throw does not loop itself
##  * rigid-body ground contact at four points with friction and restitution

const G := 9.81
const STEP := 1.0 / 240.0
## Speed at which trim and control figures are quoted. Close to best glide of the unmodified plane.
const V_REF := 11.5

# --- Airframe (written by PlaneStats) ----------------------------------------------------------
var kl := 0.1185                    ## 0.5 * rho * S / m
var cla := 3.6                      ## lift curve slope per radian (low aspect ratio delta)
var cd0 := 0.055                    ## parasitic drag
var k_ind := 0.14                   ## induced drag factor
var alpha_stall := deg_to_rad(16.0) ## critical angle of attack
var alpha_trim := deg_to_rad(7.6)   ## hands-off angle of attack at V_REF
var flex_open := 0.5                ## how strongly trim relaxes above V_REF, wings open
var flex_pinched := 6.0             ## the same, wings still folded from the throw
var spread_time := 2.2              ## seconds for the wings to spring open
var nose_up := deg_to_rad(9.5)      ## full flaps up: how much further the nose stands against the wind
var nose_down := deg_to_rad(6.0)
var camber_up := deg_to_rad(14.0)   ## and how much more the bent wing carries, as extra angle of attack
var camber_down := deg_to_rad(9.0)
var flap_give := 0.40               ## paper yields: beyond cruising speed the flaps turn less the faster it goes
var flap_drag := 0.02
var servo_rate := 18.0              ## how fast the flaps follow the player, 1/s
var pitch_stiffness := 115.0        ## rad/s^2 per rad at V_REF
var pitch_damping := 11.5           ## 1/s at V_REF
var friction := 0.36                ## belly on paper ground
var restitution := 0.16
var inertia := 0.27                 ## radius of gyration squared

# --- State ---------------------------------------------------------------------------------------
var x := 0.0
var y := 0.0
var vx := 0.0
var vy := 0.0
var theta := 0.0                    ## pitch, nose up positive
var omega := 0.0                    ## pitch rate
var sep := 0.0                      ## 0 = attached flow, 1 = fully stalled
var elevator := 0.0                 ## actual deflection after servo lag, -1..1
var flare := 0.0                    ## air brake, 0..1
var tuck := 0.0                     ## wings folded in, 0..1
var pinch := 0.0                    ## 1 = just left the hand, 0 = wings fully open

# --- Derived, for camera, sound and tests ----------------------------------------------------------
var airspeed := 0.0
var alpha := 0.0
var load_factor := 0.0
var height := 0.0                   ## above the ground under the plane
var touching := false
var hit_speed := 0.0                ## normal speed of the hardest contact in the last step

## Contact points relative to the centre of mass: nose, keel, tail bottom, tail top.
const CONTACT_X: Array[float] = [0.98, 0.30, -0.78, -0.80]
const CONTACT_Y: Array[float] = [0.00, -0.21, -0.25, 0.16]


func launch(px: float, py: float, speed: float, angle: float) -> void:
	x = px
	y = py
	vx = cos(angle) * speed
	vy = sin(angle) * speed
	theta = angle + deg_to_rad(3.0)
	omega = 0.0
	pinch = 1.0
	sep = 0.0
	elevator = 0.0
	flare = 0.0
	tuck = 0.0
	touching = false
	hit_speed = 0.0


func speed() -> float:
	return sqrt(vx * vx + vy * vy)


func path_angle() -> float:
	return atan2(vy, vx)


## How much the paper trembles: a little when the wing is near its limit, a lot once it has let go.
func shiver() -> float:
	return maxf(smoothstep(alpha_stall - deg_to_rad(6.0), alpha_stall, absf(alpha)) * 0.5, sep) if not touching else 0.0


func is_stalled() -> bool:
	return sep > 0.55 and not touching


## Mechanical energy per unit mass. In still air it may only ever go down.
func energy(gravity_scale := 1.0) -> float:
	return 0.5 * (vx * vx + vy * vy) + G * gravity_scale * y + 0.5 * inertia * omega * omega


## Hands-off angle of attack at squared airspeed ratio (V / V_REF)^2. Fast flight bends the paper flat,
## so lift grows slower than V^2.
func trim_at(v2: float) -> float:
	var flex := lerpf(flex_open, flex_pinched, pinch)
	return alpha_trim * (1.0 + flex) / (1.0 + flex * maxf(v2, 1.0))


## One fixed step.
##  stick:   -1 (push) .. 1 (pull)
##  slow:     0..1 air brake         fast: 0..1 tuck
##  wx, wy:   velocity of the air at the plane
##  thrust:   acceleration along the nose
##  density:  air density relative to World 1      gravity: relative to World 1
func step(dt: float, stick: float, slow: float, fast: float, wx: float, wy: float,
		ground: float, thrust := 0.0, density := 1.0, gravity := 1.0) -> void:
	# The flaps are where the player's finger is, a twentieth of a second later. Pointing straight down they have nothing
	# left to say, so a dive ends up vertical and not on its back.
	var servo := 1.0 - exp(-servo_rate * dt)
	stick = clampf(stick, -1.0, 1.0)
	if stick < 0.0 and absf(theta) < deg_to_rad(100.0):
		stick *= clampf((theta + deg_to_rad(82.0)) / deg_to_rad(30.0), 0.0, 1.0)
	elevator += (stick - elevator) * servo
	pinch *= exp(-dt / (spread_time * (1.0 - 0.7 * absf(elevator))))      # whoever steers opens the wings
	flare += (clampf(slow, 0.0, 1.0) - flare) * servo
	tuck += (clampf(fast, 0.0, 1.0) - tuck) * servo

	# Air-relative velocity
	var ax := vx - wx
	var ay := vy - wy
	var v := sqrt(ax * ax + ay * ay)
	airspeed = v
	height = y - ground
	if v < 0.001:
		vy -= G * gravity * dt
		x += vx * dt
		y += vy * dt
		return
	var ux := ax / v
	var uy := ay / v
	alpha = wrapf(theta - atan2(uy, ux), -PI, PI)

	# --- Separation: where the flow wants to be, approached with lag. Hysteresis comes from the
	# critical angle dropping while stalled, so easing off slightly is not enough to recover.
	var crit := alpha_stall - deg_to_rad(4.0) * sep
	var target := smoothstep(crit - deg_to_rad(0.5), crit + deg_to_rad(4.5), absf(alpha))
	var tau := 0.075 if target > sep else 0.16
	sep += (target - sep) * (1.0 - exp(-dt / tau))

	# --- Coefficients
	var sa := sin(alpha)
	var ca := cos(alpha)
	var vr := v / V_REF
	var v2 := vr * vr
	var relief := 1.0 / (1.0 + flap_give * maxf(v2 - 1.6, 0.0))
	var bend := (camber_up if elevator > 0.0 else camber_down) * elevator * relief * (1.0 - sep)
	var cl_att := cla * sin(alpha + bend) * cos(alpha + bend)
	var cl_sep := 0.95 * 2.0 * sa * ca
	var cl := cl_att * (1.0 - sep) + cl_sep * sep
	var attached := cl_att * (1.0 - sep)

	# Ground effect: the ground stops the tip vortices from forming, so skimming is cheap.
	var gh := maxf(height, 0.0) / 1.9
	var ge := (0.22 + gh * gh) / (1.0 + gh * gh)
	var ge_lift := 1.0 + 0.10 * (1.0 - ge)

	var cd := cd0 * (1.0 - 0.45 * tuck) + k_ind * ge * attached * attached
	cd += sep * (0.05 + 1.85 * sa * sa)
	cd += flare * 0.30 + absf(elevator) * flap_drag
	cl = cl * ge_lift * (1.0 - 0.42 * tuck) + flare * 0.20 * ca

	var q := kl * density * v * v
	var lift := q * cl
	var drag := q * cd
	load_factor = lift / G

	# Lift acts across the airflow, drag along it.
	var fx := -drag * ux - lift * uy
	var fy := -drag * uy + lift * ux - G * gravity
	if thrust != 0.0:
		fx += thrust * cos(theta)
		fy += thrust * sin(theta)

	# --- Pitch
	var cmd := trim_at(v2)
	cmd += (nose_up if elevator > 0.0 else nose_down) * elevator * relief * (1.0 - 0.35 * sep)
	cmd -= deg_to_rad(2.5) * tuck
	var m := density * v2 * pitch_stiffness * sin(cmd - alpha)
	m -= density * v2 * 9.0 * sep * signf(alpha) * absf(ca)          # centre of pressure moves aft
	m -= (density * vr * pitch_damping + 0.6) * omega
	omega += m * dt
	omega = clampf(omega, -11.0, 11.0)

	# Semi-implicit Euler: stable, and it does not invent energy.
	vx += fx * dt
	vy += fy * dt
	x += vx * dt
	y += vy * dt
	theta = wrapf(theta + omega * dt, -PI, PI)


## How far the lowest point of the plane is above the ground, or, below 0, in it.
func clearance(ground: float, slope: float) -> float:
	var inv_len := 1.0 / sqrt(1.0 + slope * slope)
	var ct := cos(theta)
	var st := sin(theta)
	var gap := INF
	for i in 4:
		var rx: float = CONTACT_X[i] * ct - CONTACT_Y[i] * st
		var ry: float = CONTACT_X[i] * st + CONTACT_Y[i] * ct
		gap = minf(gap, (y + ry - ground - slope * rx) * inv_len)
	return gap


## Resolve contact with sloped ground. `ground` and `slope` are sampled under the plane.
## Returns true while any part of the plane is on the ground.
func collide(ground: float, slope: float, mu_scale := 1.0, bounce := -1.0) -> bool:
	touching = false
	hit_speed = 0.0
	var e := restitution if bounce < 0.0 else bounce
	var inv_len := 1.0 / sqrt(1.0 + slope * slope)
	var nx := -slope * inv_len
	var ny := inv_len
	var ct := cos(theta)
	var st := sin(theta)
	var deepest := 0.0
	for i in 4:
		var rx: float = CONTACT_X[i] * ct - CONTACT_Y[i] * st
		var ry: float = CONTACT_X[i] * st + CONTACT_Y[i] * ct
		var gap := (y + ry - ground - slope * rx) * inv_len
		if gap > 0.0:
			continue
		touching = true
		deepest = minf(deepest, gap)
		# velocity of the contact point
		var px := vx - omega * ry
		var py := vy + omega * rx
		var vn := px * nx + py * ny
		if vn >= 0.0:
			continue
		hit_speed = maxf(hit_speed, -vn)
		var rn := rx * ny - ry * nx
		var bounce_e := e if vn < -1.4 else 0.0
		var jn := -(1.0 + bounce_e) * vn / (1.0 + rn * rn / inertia)
		vx += jn * nx
		vy += jn * ny
		omega += jn * rn / inertia
		# friction along the slope
		px = vx - omega * ry
		py = vy + omega * rx
		var tx := ny
		var ty := -nx
		var vt := px * tx + py * ty
		var rt := rx * ty - ry * tx
		var jt := clampf(-vt / (1.0 + rt * rt / inertia), -friction * mu_scale * jn, friction * mu_scale * jn)
		vx += jt * tx
		vy += jt * ty
		omega += jt * rt / inertia
	if deepest < 0.0:
		# push out along the normal, leave a hair of overlap so contact stays continuous
		var push := (-deepest - 0.002) * 0.6
		if push > 0.0:
			x += nx * push
			y += ny * push
	return touching
