class_name Economy
extends RefCounted
## What a throw pays. Shared by the game and by the simulated players that set the prices.

## Coins paid for distance: this is what guarantees an upgrade at the first shop visit.
static func distance_pay(metres: float, world: Dictionary, stats: PlaneStats, left := false) -> int:
	return int(floorf(metres) * float(world.pay) * (stats.left_pay if left else 1.0))


## Crisp releases pay a tip that keeps mattering late in the game.
static func crisp_pay(stats: PlaneStats) -> int:
	return stats.coin_value * 2


static func best_pay(old_best: float, new_best: float, world: Dictionary) -> int:
	if old_best <= 0.0:
		return 0
	return int((new_best - old_best) * float(world.pay) * 0.5) + int(10 * float(world.pay))


## Crossing the end of a page.
static func gate_pay(index: int) -> int:
	return ([250, 1200, 4000, 11000, 28000, 80000] as Array[int])[mini(index, 5)]
