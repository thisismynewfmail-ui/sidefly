class_name NightKeys
extends RefCounted
## What the postman may do, and which keys, buttons and fingers say so. Everybody asks here, nobody asks the keyboard.

const KEYS := {
	KEY_SPACE: "jump", KEY_SHIFT: "sprint", KEY_CTRL: "crouch", KEY_C: "crouch", KEY_R: "reload", KEY_F: "stamp", KEY_V: "stamp", KEY_E: "stamp",
	KEY_1: "one", KEY_2: "two", KEY_Q: "swap", KEY_TAB: "swap", KEY_I: "admire",
}
const MOUSE := {MOUSE_BUTTON_LEFT: "fire", MOUSE_BUTTON_RIGHT: "aim", MOUSE_BUTTON_MIDDLE: "stamp", MOUSE_BUTTON_WHEEL_UP: "swap", MOUSE_BUTTON_WHEEL_DOWN: "swap",
	MOUSE_BUTTON_XBUTTON1: "stamp", MOUSE_BUTTON_XBUTTON2: "reload"}
const PAD := {JOY_BUTTON_A: "jump", JOY_BUTTON_B: "crouch", JOY_BUTTON_X: "reload", JOY_BUTTON_Y: "swap", JOY_BUTTON_RIGHT_SHOULDER: "stamp", JOY_BUTTON_LEFT_STICK: "sprint", JOY_BUTTON_RIGHT_STICK: "stamp"}
const TURN := 0.00135                            ## radians a mouse count turns you, times the player's own setting

var move := Vector2.ZERO                         ## x to the right, y forwards, at most 1 long
var turn := Vector2.ZERO                         ## how far to look round since the last frame, radians: x to the left, y up
var held := {}
var fresh := {}                                  ## pressed since the last frame
var speed := 1.0                                 ## the player's own mouse speed
var finger_move := Vector2.ZERO                  ## the stick under the left thumb
var free := false                                ## the browser does not let go of the pointer: look by moving it, turn on at the edges
var hush := 0.0                                  ## so long the pointer says nothing: it has only just been taken hold of
var _caught := false
var _far := 0.0
var _pad := {}
var _last_step := {}


func clear() -> void:
	held.clear()
	fresh.clear()
	turn = Vector2.ZERO
	move = Vector2.ZERO
	finger_move = Vector2.ZERO


func down(what: String) -> void:
	held[what] = true
	fresh[what] = true


func up(what: String) -> void:
	held.erase(what)


func event(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if e.device == InputEvent.DEVICE_ID_EMULATION:
			return
		var caught := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
		if caught and not _caught:
			hush = 0.12
		_caught = caught
		if caught or free:
			# when a browser takes hold of the pointer, and now and then in between, it reports a leap that nobody made
			var far: float = e.screen_relative.length()
			var leap := hush > 0.0 or far > 450.0 and _far < 60.0
			_far = far
			if not leap:
				turn -= e.screen_relative * TURN * speed
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION:
		var what: String = MOUSE.get(e.button_index, "")
		if what != "":
			if e.pressed:
				down(what)
			else:
				up(what)
			if e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
				up(what)
	elif e is InputEventKey:
		var what: String = KEYS.get(e.physical_keycode if e.physical_keycode else e.keycode, "")
		if what != "" and not e.echo:
			if e.pressed:
				down(what)
			else:
				up(what)
	elif e is InputEventJoypadButton:
		var what: String = PAD.get(e.button_index, "")
		if what != "":
			if e.pressed:
				down(what)
			else:
				up(what)


## Once a frame, before anybody asks.
func read(dt: float, calm: float) -> void:
	var m := Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)),
		float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)) - float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)))
	var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), -Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
	if stick.length() > 0.18:
		m += stick
	m += finger_move
	move = m.limit_length(1.0)
	var see := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if see.length() > 0.14:
		var k := pow((see.length() - 0.14) / 0.86, 1.8)
		turn -= see.normalized() * k * Vector2(3.6, 2.4) * dt * calm
	for q: Array in [[JOY_AXIS_TRIGGER_RIGHT, "fire"], [JOY_AXIS_TRIGGER_LEFT, "aim"]]:
		var on: bool = Input.get_joy_axis(0, q[0]) > 0.4
		if on != _pad.get(q[1], false):
			_pad[q[1]] = on
			if on:
				down(q[1])
			else:
				up(q[1])


## After the frame: what was pressed has been heard.
func done() -> void:
	fresh.clear()
	turn = Vector2.ZERO


func is_held(what: String) -> bool:
	return held.get(what, false)


func just(what: String) -> bool:
	return fresh.get(what, false)
