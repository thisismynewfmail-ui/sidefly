extends RefCounted

func run(tree: SceneTree, a: PackedStringArray, game: Node) -> void:
	var layer := CanvasLayer.new()
	tree.root.add_child(layer)
	var ui: Control
	var tick := Callable()
	match a[1]:
		"map", "gate", "browse":
			var book := Book.new()
			tree.root.add_child(book)
			var m := MapScreen.new()
			m.book = book
			layer.add_child(m)
			ui = m
			book.enter()
			await tree.process_frame
			if a[1] == "browse":
				m.open_browse()
			elif a[1] == "gate":
				var w := int(game.d.world)
				m.open({"world": w, "from": Worlds.get_def(w).length * 0.8, "to": 0.0, "gate": true, "unlocked": w + 1, "class": 3})
				game.d.unlocked = w + 1
			else:
				var w := int(game.d.world)
				m.open({"world": w, "from": float(game.d.x[w]) * 0.6, "to": float(game.d.x[w]), "gate": false})
		"shop":
			var b := Workshop.new()
			tree.root.add_child(b)
			b.enter()
			var s := Shop.new()
			s.bench = b
			layer.add_child(s)
			ui = s
			await tree.process_frame
			s.open()
			tick = b.tick
	var ts := a[2].split_floats(",")
	var t := 0.0
	var n := 0
	var acts: Array = [] if a.size() < 5 else JSON.parse_string(a[4])
	while n < ts.size():
		var dt := 1.0 / 30.0
		RenderingServer.render_loop_enabled = t + dt >= ts[n]        # only draw what is photographed
		if tick.is_valid():
			tick.call(dt)
		t += dt
		while not acts.is_empty() and t >= float(acts[0][0]):
			var q: Array = acts.pop_front()
			if q[1] == "buy": (ui as Shop).take((ui as Shop)._find(q[2]))
			elif q[1] == "choose": (ui as Shop).choose(q[2])
			elif q[1] == "leaf": (ui as MapScreen).leaf(int(q[2]))
		await tree.process_frame
		if t >= ts[n]:
			await RenderingServer.frame_post_draw
			tree.root.get_texture().get_image().save_png("%s_%d.png" % [a[0], n])
			n += 1
	print("SCREENS ", n)
	tree.quit()
