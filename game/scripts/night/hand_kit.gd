class_name HandKit
extends RefCounted
## A wooden hand: where every limb is when the wrist is here and the fingers are bent like that. All numbers come from the pieces
## themselves (art/night_arms.py, RIG "hand"); until those are there it works with sensible ones.

const FINGERS := ["index", "middle", "ring", "little"]
const SIZE := {"index": 1.0, "middle": 1.08, "ring": 1.0, "little": 0.82}

## How far every joint is bent, degrees: three for a finger; the thumb: aside, first, second.
const POSES := {
	"flat": {"index": [4, 6, 4], "middle": [4, 6, 4], "ring": [5, 7, 5], "little": [6, 8, 6], "thumb": [30, 8, 6], "fan": 1.0},
	"open": {"index": [6, 16, 10], "middle": [9, 18, 12], "ring": [11, 20, 13], "little": [12, 22, 14], "thumb": [6, 6, 8], "fan": 1.0},
	"rest": {"index": [18, 26, 16], "middle": [22, 30, 18], "ring": [26, 34, 20], "little": [30, 36, 22], "thumb": [22, 18, 16], "fan": 1.0},
	"fist": {"index": [72, 88, 52], "middle": [76, 90, 54], "ring": [78, 90, 54], "little": [80, 88, 52], "thumb": [8, 44, 46]},
	"pinch": {"index": [48, 46, 24], "middle": [54, 52, 28], "ring": [40, 46, 26], "little": [36, 40, 24], "thumb": [16, 36, 22]},
	"push": {"index": [30, 40, 22], "middle": [34, 44, 24], "ring": [40, 50, 28], "little": [44, 52, 30], "thumb": [34, 10, 8]},
}

var rig := {}
var scale := 0.1
var knuckles := {}
var limb := {"f1": 0.082, "f2": 0.056, "f3": 0.046, "t1": 0.080, "t2": 0.062}
var size := {}
var thumb := Transform3D.IDENTITY                 ## its root and how it lies at rest, right hand


## From the axes of the workshop (x right, y forward, z up) into ours.
static func v(a: Variant, s := 1.0) -> Vector3:
	return Vector3(a[0], a[2], -float(a[1])) * s


## Turned about x, then y, then z, in the workshop's axes, degrees.
static func turned(a: Variant) -> Basis:
	var x := Basis(Vector3.RIGHT, deg_to_rad(a[0]))
	var y := Basis(Vector3.FORWARD, deg_to_rad(a[1]))
	var z := Basis(Vector3.UP, deg_to_rad(a[2]))
	return z * y * x


func _init(all := {}) -> void:
	scale = float(all.get("scale", 0.1))
	rig = all.get("hand", {})
	const GUESS := {"index": [-0.65, 1.5, 0.02], "middle": [-0.21, 1.6, 0.06], "ring": [0.21, 1.54, 0.04], "little": [0.6, 1.38, -0.03]}
	for f: String in FINGERS:
		knuckles[f] = v(rig.get(f, GUESS[f]), scale)
		size[f] = float((rig.get("size", {}) as Dictionary).get(f, SIZE[f]))
	for q: String in limb:
		limb[q] = float((rig.get("len", {}) as Dictionary).get(q, float(limb[q]) / scale)) * scale
	thumb = Transform3D(turned(rig.get("thumb_turn", [-21.5, -44.8, 55.5])), v(rig.get("thumb", [-0.74, 0.62, -0.2]), scale))


static func mix(a: Dictionary, b: Dictionary, k: float) -> Dictionary:
	if k <= 0.0:
		return a
	if k >= 1.0:
		return b
	var out := {"fan": lerpf(float(a.get("fan", 0.0)), float(b.get("fan", 0.0)), k)}
	for f: String in a:
		if f == "fan":
			continue
		var p: Array = a[f]
		var q: Array = b.get(f, p)
		out[f] = [lerpf(p[0], q[0], k), lerpf(p[1], q[1], k), lerpf(p[2], q[2], k)]
	return out


## All pieces of one hand. side: 1 right, -1 left. at: the wrist. elbow: where the arm comes from.
func pieces(side: float, at: Transform3D, curl: Dictionary, elbow: Vector3) -> Array:
	var s := "_r" if side > 0.0 else "_l"
	var out := [["palm" + s, at]]
	var fwd := (at.origin - elbow).normalized()
	var up := at.basis.y - fwd * at.basis.y.dot(fwd)
	if up.length() < 0.05:
		up = Vector3.UP
	out.append(["cuff" + s, Transform3D(Basis.looking_at(fwd, up.normalized()), at.origin)])
	for f: String in FINGERS:
		var c: Array = curl.get(f, [20, 20, 20])
		var k: float = size[f]
		var root: Vector3 = knuckles[f]
		root.x *= side
		var fan := (0.05 * (FINGERS.find(f) - 1.4)) * side * float(curl.get("fan", 0.0))      # an empty hand spreads its fingers a little
		var t := at * Transform3D(Basis(Vector3.UP, -fan) * Basis(Vector3.RIGHT, -deg_to_rad(c[0])), root)
		out.append(["f1" + s, t.scaled_local(Vector3.ONE * k)])
		t = t * Transform3D(Basis(Vector3.RIGHT, -deg_to_rad(c[1])), Vector3(0, 0, -limb.f1 * k))
		out.append(["f2" + s, t.scaled_local(Vector3.ONE * k)])
		t = t * Transform3D(Basis(Vector3.RIGHT, -deg_to_rad(c[2])), Vector3(0, 0, -limb.f2 * k))
		out.append(["f3" + s, t.scaled_local(Vector3.ONE * k)])
	var th: Array = curl.get("thumb", [0, 20, 20])
	var root_ := thumb
	if side < 0.0:                                            # the left one is the right one in a mirror
		var m := Basis.from_scale(Vector3(-1, 1, 1))
		root_ = Transform3D(m * thumb.basis * m, thumb.origin * Vector3(-1, 1, 1))
	var tt := at * root_ * Transform3D(Basis(Vector3.UP, deg_to_rad(float(th[0])) * side) * Basis(Vector3.RIGHT, -deg_to_rad(th[1])), Vector3.ZERO)
	out.append(["t1" + s, tt])
	tt = tt * Transform3D(Basis(Vector3.RIGHT, -deg_to_rad(th[2])), Vector3(0, 0, -limb.t1))
	out.append(["t2" + s, tt])
	return out
