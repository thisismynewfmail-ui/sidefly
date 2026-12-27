class_name CrumpleSkin
extends MultiMeshInstance3D
## Draws every Crumple there is, and answers where on the paper something is: for their eyes, and for staples.

enum {BALL, HALF, BEAST, SPREAD, LETTER}

const ROOM := 48

var nx := 21
var ny := 29
var pts: Array[PackedVector3Array] = []          ## the five shapes
var _tri := PackedInt32Array()
var _uv := PackedVector2Array()
var _late := PackedFloat32Array()
var _hulls := {}
var _n := 0
var mat: ShaderMaterial


func _init() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NightSet.DIR + "crumple.json"))
	nx = int(j.nx)
	ny = int(j.ny)
	var im := Image.create(nx * ny, 5, false, Image.FORMAT_RGBAF)
	for s in 5:
		var raw: Array = j.shapes[s]
		var p := PackedVector3Array()
		p.resize(nx * ny)
		for i in nx * ny:
			p[i] = Vector3(raw[i * 3], raw[i * 3 + 1], raw[i * 3 + 2]) * 0.001
			im.set_pixel(i, s, Color(p[i].x, p[i].y, p[i].z, 1.0))
		pts.append(p)
	for y in ny:
		for x in nx:
			_uv.append(Vector2(float(x) / (nx - 1), 1.0 - float(y) / (ny - 1)))
			_late.append(0.35 * _hash(floorf(_uv[-1].x * 5.0), floorf(_uv[-1].y * 7.0)))
	for y in ny - 1:
		for x in nx - 1:
			var i := y * nx + x
			_tri.append_array(PackedInt32Array([i, i + nx + 1, i + 1, i, i + nx, i + nx + 1]) if (x + y) % 2 else PackedInt32Array([i, i + nx, i + 1, i + 1, i + nx, i + nx + 1]))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = pts[LETTER]
	a[Mesh.ARRAY_TEX_UV] = _uv
	a[Mesh.ARRAY_INDEX] = _tri
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/night/crumple.gdshader")
	mat.set_shader_parameter("shapes", ImageTexture.create_from_image(im))
	mat.set_shader_parameter("letters", load(NightSet.DIR + "crumple_letters.webp"))
	mat.set_shader_parameter("folds", load(NightSet.DIR + "crumple_folds.webp"))
	NightSet.adopt(mat)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = m
	multimesh.instance_count = ROOM
	multimesh.visible_instance_count = 0
	multimesh.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
	material_override = mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The same as in the shader (scrap.gdshaderinc, hash2), so that both agree which corner is late.
static func _hash(x: float, y: float) -> float:
	var q := Vector3(fposmod(x * 0.1031, 1.0), fposmod(y * 0.1031, 1.0), fposmod(x * 0.1031, 1.0))
	var d := q.dot(Vector3(q.y, q.z, q.x) + Vector3.ONE * 33.33)
	q += Vector3.ONE * d
	return fposmod((q.x + q.y) * q.z, 1.0)


func begin() -> void:
	_n = 0


func put(t: Transform3D, from: int, to: int, k: float, feet: float, letter: int, flash := 0.0, tear := 0.0, flutter := 0.0) -> void:
	if _n >= ROOM:
		return
	multimesh.set_instance_transform(_n, t)
	multimesh.set_instance_custom_data(_n, Color(from, to, k, feet))
	multimesh.set_instance_color(_n, Color(letter / 8.0, flash, tear, flutter))
	_n += 1


func flush() -> void:
	multimesh.visible_instance_count = _n


# --- questions ------------------------------------------------------------------------------------------------------------------------

func _where(i: int, from: int, to: int, k: float) -> Vector3:
	var u := smoothstep(0.0, 1.0, clampf((k - _late[i] * 0.7) / (1.0 - 0.35 * 0.7), 0.0, 1.0))
	return pts[from][i].lerp(pts[to][i], u)


## Where an eye is (side -1 or 1). On the ball they peep out between two folds, everywhere else they are glued to the paper.
func eye(side: float, from: int, to: int, k: float) -> Transform3D:
	var a := _eye_on(side, from)
	if from == to or k <= 0.0:
		return a
	var b := _eye_on(side, to)
	var u := smoothstep(0.0, 1.0, k)
	return Transform3D(Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), u)), a.origin.lerp(b.origin, u))


func _eye_on(side: float, shape: int) -> Transform3D:
	if shape == BALL:
		var d := Vector3(0.44 * side, 0.30, 0.85).normalized()
		return Transform3D(Basis.looking_at(-d, Vector3.UP), d * 0.54)
	if shape == BEAST:                                     # they look where it runs, not up into the sky
		var t := spot(0.30 * side, 0.78, shape, shape, 0.0)
		var n := (t.basis.z + Vector3(0, -0.1, 1.5)).normalized()
		return Transform3D(Basis.looking_at(-n, Vector3.UP), t.origin)
	return spot(0.30 * side, 0.52, shape, shape, 0.0)


## A place on the paper (across and down, -1 .. 1), and which way the paper looks there.
func spot(s: float, t: float, from: int, to: int, k: float) -> Transform3D:
	var x := clampi(roundi((s * 0.5 + 0.5) * (nx - 1)), 1, nx - 2)
	var y := clampi(roundi((t * 0.5 + 0.5) * (ny - 1)), 1, ny - 2)
	var i := y * nx + x
	var p := _where(i, from, to, k)
	var ax := _where(i + 1, from, to, k) - _where(i - 1, from, to, k)
	var ay := _where(i + nx, from, to, k) - _where(i - nx, from, to, k)
	var n := ax.cross(ay).normalized()
	if n.length_squared() < 0.5:
		n = Vector3.BACK
	return Transform3D(Basis.looking_at(-n, ay.normalized() if absf(ay.normalized().dot(n)) < 0.98 else Vector3.UP), p)


## Does a staple go through this paper? {position, normal} in the paper's own space, or nothing.
func hit(from_: Vector3, to_: Vector3, a: int, b: int, k: float) -> Dictionary:
	var step := roundi(clampf(k, 0.0, 1.0) * 4.0)
	var key := a * 100 + b * 10 + step
	if not _hulls.has(key):
		var f := PackedVector3Array()
		f.resize(_tri.size())
		for i in _tri.size():
			f[i] = _where(_tri[i], a, b, step / 4.0)
		var m := TriangleMesh.new()
		m.create_from_faces(f)
		_hulls[key] = m
	return (_hulls[key] as TriangleMesh).intersect_segment(from_, to_)
