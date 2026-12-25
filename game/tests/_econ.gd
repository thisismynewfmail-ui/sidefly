extends SceneTree
## One simulated player from the first throw to the Moon, in detail.
## usage: -s tests/_econ.gd -- skill style folds seed worlds [verbose]

func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	var p: RefCounted = load("res://tests/sim_player.gd").new()
	p.skill = float(a[0])
	p.style = a[1]
	p.folds = int(a[2])
	p.run(int(a[3]), int(a[4]))
	if a.size() > 5 and a[5] == "1":
		print("\n".join(p.log))
	print(p.report())
	quit()
