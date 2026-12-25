class_name PlaneMesh2
extends RefCounted
## The letter: one A4 sheet, cut only by its own creases. The vertex shader (plane.gdshader) does the folding, so
## the flat page of the opening, the half-folded sheet and the plane in flight are the same mesh.
##
## Sheet coordinates in centimetres: x from the centre line, y from the tail (0) to the nose (L).

const A := 10.5          ## half width of the sheet
const L := 29.7
const W := 2.5           ## depth of the keel: the wing crease runs this far from the centre line
const S := 0.0735        ## metres in the world per centimetre of paper
const CG := 12.4         ## balance point, from the tail

const T22 := 0.41421356  ## tan 22.5 degrees

static var _mesh: ArrayMesh


static func mesh() -> ArrayMesh:
	if _mesh == null:
		_mesh = _build()
	return _mesh


## Where a point of the sheet ends up after both corner folds (right half).
static func _folded(p: Vector2, corner: bool, outer: bool) -> Vector2:
	if corner:
		p = Vector2(L - p.y, L - p.x)
	if outer:
		var d := Vector2(sin(PI / 8.0), -cos(PI / 8.0))
		var o := Vector2(0, L)
		var r := p - o
		p = o + d * (2.0 * r.dot(d)) - r
	return p


static func _clip(poly: Array, axis: int, at: float, keep_less: bool) -> Array:
	## poly: array of [folded point, sheet point]
	var out := []
	for i in poly.size():
		var a: Array = poly[i]
		var b: Array = poly[(i + 1) % poly.size()]
		var da: float = a[0][axis] - at
		var db: float = b[0][axis] - at
		if keep_less:
			da = -da
			db = -db
		if da >= -1e-6:
			out.append(a)
		if (da > 1e-6 and db < -1e-6) or (da < -1e-6 and db > 1e-6):
			var t := da / (da - db)
			out.append([(a[0] as Vector2).lerp(b[0], t), (a[1] as Vector2).lerp(b[1], t)])
	return out


static func _build() -> ArrayMesh:
	var yc := L - A / T22
	# sheet polygon, corner fold, outer fold, layer
	var parts := [
		[[Vector2(0, 0), Vector2(A, 0), Vector2(A, yc), Vector2(0, L)], false, false, 0.0],
		[[Vector2(0, L), Vector2(A, yc), Vector2(A, L - A)], false, true, 3.0],
		[[Vector2(0, L), Vector2(A, L - A), Vector2(A, L - T22 * A)], true, true, 2.0],
		[[Vector2(0, L), Vector2(A, L - T22 * A), Vector2(A, L)], true, false, 1.0],
	]
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var uvs := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	var cuts := [0.0, W * 0.5, W, W + 1.6, W + 3.2, W + 4.8, W + 6.4, A]

	var emit := func(poly: Array, corner: bool, outer: bool, layer: float, extra: float) -> void:
		if poly.size() < 3:
			return
		for half: float in [1.0, -1.0]:
			for face: float in [1.0, -1.0]:
				var base := verts.size()
				for p: Array in poly:
					var s: Vector2 = p[1]
					verts.append(Vector3(s.x * half, s.y, 0))
					norms.append(Vector3(0, 0, face))
					uvs.append(Vector2(0.5 + s.x * half * face / (2.0 * A), 1.0 - s.y / L))
					uv2.append(Vector2(layer, face))
					cols.append(Color(1.0 if corner else 0.0, 1.0 if outer else 0.0, extra, 1.0))
				var area := 0.0
				for i in poly.size():
					var a: Vector2 = poly[i][1]
					var b: Vector2 = poly[(i + 1) % poly.size()][1]
					area += a.x * b.y - b.x * a.y
				# Godot's front faces are clockwise
				var flip := (area * half * face) > 0.0
				for i in range(1, poly.size() - 1):
					idx.append(base)
					idx.append(base + (i + 1 if flip else i))
					idx.append(base + (i if flip else i + 1))

	for part: Array in parts:
		var poly := []
		for s: Vector2 in part[0]:
			poly.append([_folded(s, part[1], part[2]), s])
		for i in cuts.size() - 1:
			var strip := _clip(_clip(poly, 0, cuts[i], false), 0, cuts[i + 1], true)
			emit.call(strip, part[1], part[2], part[3], 0.0)
	# control flaps, glued along the trailing edge (extra = 0.5), and taped-on wingtips (extra = 1)
	for i in 2:
		var x0 := W + 1.4 + i * 2.9
		var q := [Vector2(x0, -2.1), Vector2(x0 + 2.8, -2.1), Vector2(x0 + 2.8, 0.25), Vector2(x0, 0.25)]
		emit.call(q.map(func(v: Vector2) -> Array: return [v, v]), false, false, 0.6, 0.5)
	for i in 2:
		var x0 := A - 0.35 + i * 1.6
		var x1 := x0 + 1.6
		var q := [Vector2(x0, 0.0), Vector2(x1, 0.0), Vector2(x1, yc - (x1 - A) * 1.5), Vector2(x0, yc - (x0 - A) * 1.5)]
		emit.call(q.map(func(v: Vector2) -> Array: return [v, v]), false, false, 0.6, 1.0)

	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = norms
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	arrays[Mesh.ARRAY_COLOR] = cols
	arrays[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	m.custom_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 6, 6))
	return m


## Where a point on the finished plane sits, in the plane's own space (x forward, y up, z towards the audience).
static func spot(u: float, v: float, up := 0.0, lean := 0.14, dihedral := 0.16) -> Vector3:
	var s := signf(u) if u != 0.0 else 1.0
	u = absf(u)
	var y := -W * 0.86
	var z := 0.0
	var b := minf(u, W)
	y += cos(lean) * b
	z += sin(lean) * b
	if u > W:
		y += sin(dihedral) * (u - W)
		z += cos(dihedral) * (u - W)
	return Vector3((v - CG) * S, (y + up) * S, z * s * S)
