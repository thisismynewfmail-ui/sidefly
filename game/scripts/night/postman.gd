class_name Postman
extends CharacterBody3D
## You. Wooden legs, a good heart, eyes at 2.62 metres. Moves the moment you want to, stops the moment you do not, jumps a little
## late if you were a little late, and slides where it is slippery.

signal stepped(hard: float)
signal jumped
signal landed(hard: float)
signal struck(from: Vector3, much: float)
signal fallen_down

const EYE := 2.62
const EYE_LOW := 1.62
const TALL := 2.85
const LOW := 1.85
const WIDE := 0.55
const WALK := 8.4
const RUN := 12.6
const AIMING := 5.4
const SNEAK := 4.6
const PULL := 25.0                               ## gravity: things fall fast here, that keeps jumps snappy
const HOP := 8.6
const STEP := 0.52                               ## what one walks up without thinking

var keys: NightKeys
var cam: Camera3D
var yaw := 0.0
var pitch := 0.0
var health := 100.0
var hurt_t := 99.0                               ## seconds since something hit
var alive := true
var frozen := false                              ## a scene is playing: no walking
var riding := false                              ## the chute has you
var aim := 0.0                                   ## 0 from the hip, 1 through the sights, set by the hands
var running := false
var low := 0.0                                   ## 0 upright, 1 crouching
var sliding := 0.0                               ## 1 on something slippery
var speed_share := 0.0
var fov := 62.0
var kick := Vector2.ZERO                          ## how far the last shots have pushed the view: x aside, y up
var _kick_v := Vector2.ZERO
var _shake := 0.0
var _shake_t := 0.0
var _eye := EYE
var _dip := 0.0
var _dip_v := 0.0
var _lean := 0.0
var _bob := 0.0
var _air := 0.0
var _want_jump := 0.0
var _fall_v := 0.0
var _fov := 62.0
var _y := 0.0
var _down := 0.0
var _shape: CapsuleShape3D
var _col: CollisionShape3D
var carried := Vector3.ZERO                       ## by a belt
var glance := Vector2.ZERO                        ## the picture looks past what the eye looks at: aside, up


func _init() -> void:
	collision_layer = NightPlace.POSTMAN
	collision_mask = NightPlace.WORLD | NightPlace.MOVING | NightPlace.FENCE
	floor_max_angle = deg_to_rad(47)
	floor_snap_length = 0.55
	floor_block_on_wall = true
	max_slides = 5
	safe_margin = 0.02
	_shape = CapsuleShape3D.new()
	_shape.radius = WIDE
	_shape.height = TALL
	_col = CollisionShape3D.new()
	_col.shape = _shape
	_col.position.y = TALL * 0.5
	add_child(_col)
	cam = Camera3D.new()
	cam.near = 0.04
	cam.far = 1500.0
	cam.fov = fov
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.top_level = true
	add_child(cam)


func stand_at(t: Transform3D) -> void:
	global_position = t.origin + Vector3(0, 0.05, 0)
	yaw = t.basis.get_euler().y
	pitch = 0.0
	velocity = Vector3.ZERO
	_y = global_position.y
	_down = 0.0
	alive = true
	health = 100.0
	hurt_t = 99.0
	kick = Vector2.ZERO
	low = 0.0
	place_eye(0.0)


func face() -> Vector3:
	return cam.global_position


func look_dir() -> Vector3:
	return -cam.global_basis.z


## The view turns first: whoever shoots in this frame shoots where the hand points now.
func look(dt: float) -> void:
	if not alive:
		return
	var slow := lerpf(1.0, 0.62, aim)
	yaw = wrapf(yaw + keys.turn.x * slow, -PI, PI)
	pitch = clampf(pitch + keys.turn.y * slow, -1.45, 1.45)
	# what a shot pushed up comes down again by itself, but only what the hand has not taken back already
	_kick_v += (-kick * 130.0 - _kick_v * 17.0) * minf(dt, 0.03)
	kick += _kick_v * minf(dt, 0.03)
	place_eye(0.0)


func push_view(up: float, aside: float) -> void:
	_kick_v += Vector2(aside, up)


func shake(v: float) -> void:
	_shake = maxf(_shake, v)


func move(dt: float) -> void:
	hurt_t += dt
	if alive and hurt_t > 4.2 and health < 100.0:
		health = minf(health + 22.0 * dt, 100.0)
	if not alive:
		_down = minf(_down + dt * 1.9, 1.0)
		velocity = Vector3(0, velocity.y - PULL * dt, 0)
		move_and_slide()
		place_eye(dt)
		return
	if riding:
		place_eye(dt)
		return
	var want := Vector3.ZERO
	var crouch := false
	if not frozen:
		var m := keys.move
		want = Basis(Vector3.UP, yaw) * Vector3(m.x, 0, -m.y)
		crouch = keys.is_held("crouch")
		if keys.just("jump"):
			_want_jump = 0.13
	low = move_toward(low, 1.0 if crouch or low > 0.0 and _roof() and not crouch and low > 0.6 else 0.0, dt * 6.5)
	_shape.height = lerpf(TALL, LOW, low)
	_col.position.y = _shape.height * 0.5
	running = keys.is_held("sprint") and keys.move.y > 0.3 and aim < 0.2 and low < 0.3 and not frozen
	var top := lerpf(lerpf(RUN if running else WALK, AIMING, aim), SNEAK, low)
	want *= top
	var flat := Vector3(velocity.x, 0, velocity.z)
	var ground := is_on_floor()
	var slick := false
	if ground:
		_air = 0.0
		var hit := get_last_slide_collision()
		if hit:
			var s: Object = hit.get_collider_shape()
			slick = s is Node and (s as Node).has_meta("slick")
	else:
		_air += dt
	sliding = move_toward(sliding, 1.0 if slick else 0.0, dt * 5.0)
	if slick:                                            # an awning is no staircase
		var n := get_floor_normal()
		var down := (Vector3.DOWN - n * Vector3.DOWN.dot(n)).normalized()
		velocity += down * 26.0 * dt + want * 0.6 * dt
		velocity = velocity.limit_length(17.0)
	elif ground:
		var grip := 92.0 if want != Vector3.ZERO else 74.0
		flat = flat.move_toward(want, grip * dt)
		velocity.x = flat.x
		velocity.z = flat.z
	else:
		flat = flat.move_toward(want if want != Vector3.ZERO else flat, 26.0 * dt)
		velocity.x = flat.x
		velocity.z = flat.z
	velocity.y -= PULL * dt
	_want_jump -= dt
	if _want_jump > 0.0 and _air < 0.11 and not frozen:
		_want_jump = 0.0
		_air = 1.0
		velocity.y = HOP
		_dip_v += 1.2
		jumped.emit()
	var was := ground
	_fall_v = velocity.y
	var n := clampi(ceili(dt / 0.017), 1, 3)              # slow machines: several small steps instead of one through the wall
	var v := velocity
	if n > 1:
		for i in n:
			_part(dt / n)
	else:
		_part(dt)
	if was == false and is_on_floor() and _fall_v < -3.0:
		var hard := clampf(-_fall_v / 16.0, 0.0, 1.0)
		_dip_v -= 1.0 + 5.0 * hard
		landed.emit(hard)
	var real := Vector2(velocity.x - carried.x, velocity.z - carried.z).length()
	speed_share = move_toward(speed_share, real / RUN if is_on_floor() and not slick else 0.0, dt * 8.0)
	if is_on_floor() and real > 1.0 and not slick:
		var before := _bob
		_bob += real * dt / 3.3
		if floorf(before * 2.0) != floorf(_bob * 2.0):
			stepped.emit(real / RUN)
	if global_position.y < -20.0:
		hit(200.0, global_position)
	place_eye(dt)


## A kerb, a step, the edge of a pallet: up, on, and down again, without having to jump.
func _climb(dt: float) -> void:
	var way := Vector3(velocity.x, 0, velocity.z) * dt
	if not is_on_floor() or way.length() < 0.004 or velocity.y > 0.1 or not test_move(global_transform, way):
		return
	if test_move(global_transform, Vector3(0, STEP, 0)):
		return
	var up := global_transform.translated(Vector3(0, STEP, 0))
	var on := way.normalized() * maxf(way.length(), 0.14)
	if test_move(up, on):
		return
	up = up.translated(on)
	var hit_ := KinematicCollision3D.new()
	if test_move(up, Vector3(0, -STEP, 0), hit_) and hit_.get_normal().y > 0.72:
		var rise := up.origin.y + hit_.get_travel().y - global_position.y
		if rise > 0.03:
			global_position = up.origin + hit_.get_travel() - on + way


func _part(dt: float) -> void:
	_climb(dt)
	# move_and_slide() takes the length of the frame it is called in: hand it the share it should have
	var k := dt / maxf(get_physics_process_delta_time() if Engine.is_in_physics_frame() else get_process_delta_time(), 0.0001)
	velocity *= k
	move_and_slide()
	velocity /= maxf(k, 0.0001)
	carried = get_platform_velocity()


func _roof() -> bool:
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, LOW - 0.1, 0), global_position + Vector3(0, TALL + 0.1, 0), NightPlace.WORLD | NightPlace.MOVING)
	return not get_world_3d().direct_space_state.intersect_ray(q).is_empty()


## Where the eye is: on steps it glides, it nods with every pace, dips after a jump and leans a little into a sidestep.
func place_eye(dt: float) -> void:
	var y := global_position.y
	_y = y if absf(y - _y) > 1.1 or dt <= 0.0 and _shake <= 0.0 and _y == 0.0 else lerpf(_y, y, 1.0 - exp(-dt * 16.0)) if is_on_floor() else y
	if riding:
		_y = y
	if dt > 0.0:
		_dip_v += (-_dip * 210.0 - _dip_v * 19.0) * minf(dt, 0.03)
		_dip += _dip_v * minf(dt, 0.03)
		_eye = lerpf(EYE, EYE_LOW, smoothstep(0.0, 1.0, low))
		var aside := (Basis(Vector3.UP, -yaw) * velocity).x / RUN
		_lean = lerpf(_lean, -aside * 0.026 * (1.0 - aim * 0.7), 1.0 - exp(-dt * 9.0))
		_shake = maxf(_shake - dt * 2.4, 0.0)
		_shake_t += dt
		var wide := fov + (6.5 if running and speed_share > 0.7 else 0.0) + 7.0 * sliding
		_fov = lerpf(_fov, lerpf(wide, 41.0, smoothstep(0.0, 1.0, aim)), 1.0 - exp(-dt * 14.0))
		cam.fov = _fov
	var steady := 0.0 if not bool(Game.setting("shake")) else 1.0
	var a := _bob * TAU
	var amt := 0.050 * clampf(speed_share * 1.15, 0.0, 1.0) * (1.0 - 0.8 * aim) * steady
	var nod := Vector3(sin(a) * amt * 0.8, -absf(cos(a)) * amt + amt * 0.5, 0)
	var s := _shake * _shake * 0.055 * steady
	var jig := Vector3(sin(_shake_t * 71.0) + sin(_shake_t * 47.0), cos(_shake_t * 63.0) + sin(_shake_t * 53.0), sin(_shake_t * 57.0)) * s
	var up := _eye + _dip * 0.16
	up = lerpf(up, 0.55, _down * _down * (3.0 - 2.0 * _down))
	var b := Basis.from_euler(Vector3(clampf(pitch + kick.y, -1.5, 1.5) + jig.y * 0.35, yaw + kick.x + jig.x * 0.35, _lean + jig.z * 0.25 + _down * 0.9))
	if glance != Vector2.ZERO:
		b = b * Basis(Vector3.UP, glance.x) * Basis(Vector3.RIGHT, glance.y)
	cam.global_transform = Transform3D(b, Vector3(global_position.x, _y + up, global_position.z) + b * nod)


func hit(much: float, from: Vector3) -> void:
	if not alive:
		return
	health -= much
	hurt_t = 0.0
	shake(clampf(0.35 + much / 45.0, 0.0, 1.0))
	var side := (Basis(Vector3.UP, -yaw) * (from - global_position)).normalized()
	_kick_v += Vector2(side.x * 1.1, 0.9) * clampf(much / 25.0, 0.3, 1.4)
	struck.emit(from, much)
	if health <= 0.0:
		health = 0.0
		alive = false
		fallen_down.emit()


## A shove, from a burst or a slap.
func shove(v: Vector3) -> void:
	velocity += v
