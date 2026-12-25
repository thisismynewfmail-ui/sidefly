class_name AirColumn
extends Node3D
## The look of a wind zone: strips of tissue that go where the air goes.

var z: LevelGen.Zone
var gen: LevelGen
var mat: ShaderMaterial
var quad: MeshInstance3D
var planet: Node3D
var cloud: Node3D
var source: Node3D                       ## what it comes out of, made by the district
var cast: District


func setup(zone: LevelGen.Zone, g: LevelGen, c: District = null) -> void:
	z = zone
	gen = g
	cast = c
	position = Vector3(z.x, z.y, -3.0)
	if z.kind == &"well":
		planet = Planet.new()
		(planet as Planet).build(z.h, z.w)
		add_child(planet)
		position.z = 0.0
		return
	quad = MeshInstance3D.new()
	var q := QuadMesh.new()
	mat = ShaderMaterial.new()
	mat.shader = preload("res://shaders/air.gdshader")
	mat.render_priority = 20
	quad.mesh = q
	quad.material_override = mat
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(quad)
	var size := Vector2(z.w * 2.5, z.h * 1.06)
	var kind := 0
	var paint := Pal.MINT
	var speed := z.s * 1.5
	match z.kind:
		&"vent":
			kind = 4
			size.x = z.w * 2.3
			speed = 20.0
		&"devil":
			kind = 1
			size.x = z.w * 3.4
		&"sink":
			kind = 2
			paint = Color("7c93c8")
			speed = 8.0
			size.x = z.w * 2.2
		&"rain":
			kind = 3
			size.x = z.w * 2.1
		&"jet":
			size = Vector2(z.h * 2.6, z.w * 2.0)
			speed = 30.0
			quad.rotation.z = -PI * 0.5
			quad.position.x = -z.w
	q.size = size
	q.center_offset = Vector3(0, size.y * 0.5, 0)
	mat.set_shader_parameter("size", size)
	mat.set_shader_parameter("kind", kind)
	mat.set_shader_parameter("paint", paint)
	mat.set_shader_parameter("speed", speed)
	mat.set_shader_parameter("phase", z.phase * 10.0)
	source = cast.air_source(z.kind, z.w if z.kind != &"jet" else z.h) if cast else null
	if source:
		if z.kind == &"sink" or z.kind == &"rain":
			source.position.y = z.h
		elif z.kind == &"jet":
			source.position.x = -z.w
		source.position.z -= 1.0
		add_child(source)


func move(clock: float, dt: float) -> void:
	if planet:
		(planet as Planet).turn(clock)
		return
	if z.kind == &"devil":
		position.x = z.x + sin(clock * 0.35 + z.phase) * 7.0
	var on := 1.0
	if z.kind == &"vent":
		on = clampf(sin(clock * 2.1 + z.phase) * 2.2 + 0.9, 0.0, 1.0)
		mat.set_shader_parameter("on", on)
	if source:
		cast.play_air_source(z.kind, source, on, dt)
	if gen.terrain.water and z.kind != &"jet":
		position.y = 0.0
