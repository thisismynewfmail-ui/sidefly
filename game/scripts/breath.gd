class_name Breath
extends RefCounted
## Watches how long the pictures take and says how many pixels the city can afford: `share`, 1 down to `low`. The interface
## always stays sharp. One second of pictures is measured at a time and the one in the middle counts, so a hiccup is only
## a hiccup. If fewer pixels do not help, the screen or the processor sets the pace, and the city gets its pixels back.
## When things run well for a while it tries a few more pixels, and tries less and less often if that was too many.

const SLOW := 21.0                       ## milliseconds a picture: sixty a second are gone
const GOOD := 17.6
const ROWS := 430.0                      ## never coarser than this many rows, half of them at the least

var share := 1.0
var low := 0.5
var _times := PackedFloat32Array()
var _span := 0.0
var _skip := 0                           ## measurements right after a change, which do not count
var _from := 1.0                         ## where this way down began, and how long a picture took up there
var _from_ms := 0.0
var _pace := 0.0                         ## what fewer pixels cannot change
var _calm := 0                           ## good measurements in a row
var _need := 7                           ## so many before the next try up
var _below := 0.0                        ## the last change was one up, from here


func window(px: Vector2) -> void:
	low = clampf(ROWS / maxf(minf(px.x, px.y), 1.0), 0.5, 1.0)
	share = maxf(share, low)


## Something else took the time: forget the pictures of this second.
func pause() -> void:
	_times.clear()
	_span = 0.0


## After every picture. True if `share` is another one now.
func took(dt: float) -> bool:
	_times.append(dt * 1000.0)
	_span += dt
	if _span < 1.0 or _times.size() < 4:
		return false
	_times.sort()
	var ms := _times[_times.size() >> 1]
	pause()
	if _skip > 0:
		_skip -= 1
		return false
	if ms > maxf(SLOW, _pace * 1.25):
		_calm = 0
		if _below > 0.0:                               # that was too many
			_need = mini(_need * 3, 600)
			var v := _below
			_below = 0.0
			return _to(v)
		if _from_ms == 0.0:
			_from_ms = ms
			_from = share
		if share > low + 0.01:
			return _to(maxf(share - (0.12 if ms < 30.0 else 0.20), low))
		_pace = ms                                     # as fast as it gets
		var vain := ms > _from_ms * 0.92
		_from_ms = 0.0
		return vain and _to(_from)
	_from_ms = 0.0
	_calm = _calm + 1 if ms < GOOD else 0
	if _calm >= 5 and _below > 0.0:                    # it holds
		_below = 0.0
		_need = 7
	if _calm >= _need and share < 0.99:
		_calm = 0
		_below = share
		return _to(minf(share + 0.08, 1.0))
	return false


func _to(v: float) -> bool:
	if absf(v - share) < 0.005:
		return false
	share = v
	_skip = 1
	return true
