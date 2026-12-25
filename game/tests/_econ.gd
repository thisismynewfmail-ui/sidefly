extends SceneTree
## usage: -s tests/_econ.gd -- skill style seed worlds verbose
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var P := load("res://tests/sim_player.gd")
	var p = P.new()
	p.skill = float(a[0]); p.style = a[1]
	p.run(int(a[2]), int(a[3]), a.size() > 4 and a[4] == "1")
	var lv := 0
	for k in p.levels: lv += p.levels[k]
	print("skill %.2f %-6s seed %s | first buy visit %d, steer visit %d, worst dry %d | throws %s | avg flight %s | minutes %s = %.0f | levels %d" % [p.skill, p.style, a[2], p.first_buy, p.steer_at, p.worst_dry, p.world_throws,
		p.world_flight.map(func(v): return roundi(v)), p.world_time.map(func(v): return snappedf(v / 60.0, 0.1)), p.total_time / 60.0, lv])
	quit()
