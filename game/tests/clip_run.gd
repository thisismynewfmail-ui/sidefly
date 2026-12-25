extends RefCounted
## Every resident, every wind machine and every item of a district, vertex by vertex, against the street:
##   deep   metres below the ground on the pavement or the road (what bends with the road cannot be)
##   lane   how far it reaches into the space where cars drive (z -7.6 to -15.6, up to 5 m)
##   front  how far it comes in front of the letter (z above 0.4) at the height where a letter lies or flies

const WAIT := 40


func go(tree: SceneTree) -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[0])
	var stage := Stage.new()
	tree.root.add_child(stage)
	stage.setup(w, 0.0)
	var fx := Fx.new()
	stage.add_child(fx)
	var gen := LevelGen.new(w, stage.look.get("marks", []))
	var lm := Landmarks.new()
	stage.add_child(lm)
	lm.setup(stage, gen, fx)
	var rows := []
	var seen := {}
	for act in lm.actors:
		if act.reach > 1e5 or act.kind in ["quiet", "taken", "keep_off", "snapper"]:
			continue
		var name_: String = act.kind + (":" + String(act.data.zone.kind) if act.kind == "air" else "")
		if seen.has(name_) and seen[name_] > (6 if act.kind == "air" else 2):
			continue
		seen[name_] = int(seen.get(name_, 0)) + 1
		stage.plane_at = Vector2(act.x - 30.0, 30.0)
		act.node = act.make.call(act)
		if act.node == null:
			rows.append([99.0, "%-18s x %6.0f  NOT THERE" % [name_, act.x]])
			continue
		lm.add_child(act.node)
		var worst := {}
		for f in WAIT:
			Stage.now += 0.23
			stage.front = 1e6
			act.play.call(act, 0.05)
			if f % 4 == 0:
				_look(act.node, stage.terrain, worst)
		for id: String in worst:
			var q: Array = worst[id]
			if q[0] > 0.25 or q[1] > 0.0 or q[2] > 0.0 or a.size() > 1:
				rows.append([q[0] + q[1] + q[2], "%-18s x %6.0f  %-16s deep %5.2f (z %.0f)   lane %4.1f   front %4.1f" % [name_, act.x, id, q[0], q[3], q[1], q[2]]])
		act.node.queue_free()
		act.node = null
	rows.sort_custom(func(p: Array, q: Array) -> bool: return p[0] > q[0])
	print("\n[", Worlds.get_def(w).name, "]")
	for r: Array in rows.slice(0, 40):
		print("  ", r[1])
	tree.quit()


func _look(n: Node, t: Terrain, worst: Dictionary) -> void:
	if n is MeshInstance3D and (n as MeshInstance3D).mesh is ArrayMesh and (n as MeshInstance3D).is_visible_in_tree():
		var m := n as MeshInstance3D
		var id := m.mesh.resource_name if m.mesh.resource_name != "" else String(m.name)
		if not id.ends_with("__glow"):
			var mat := m.material_override as ShaderMaterial
			var bent: bool = mat != null and mat.get_shader_parameter("bend") != null and float(mat.get_shader_parameter("bend")) > 0.5
			var tr := m.global_transform
			var q: Array = worst.get(id, [0.0, 0.0, 0.0, 0.0])
			for v: Vector3 in m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				var p := tr * v
				if p.z > 3.2 or p.z < -30.0:
					continue
				var h := t.height(p.x, Stage.now)
				var y := p.y if bent else p.y - h
				if -y > q[0] and p.z > -17.5 and not bent:
					q[0] = -y
					q[3] = p.z
				if p.z < -7.6 and p.z > -15.6 and y > 0.3 and y < 5.0:
					q[1] = maxf(q[1], minf(-7.6 - p.z, 5.0))
				if p.z > 0.4 and y > 0.25 and y < 30.0:
					q[2] = maxf(q[2], p.z)
			worst[id] = q
	for c in n.get_children():
		_look(c, t, worst)
