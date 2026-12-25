extends Node
var play: Play

func _ready() -> void:
	play = Play.new()
	add_child(play)
	play.open(Game.d.world, Game.d.x[Game.d.world])
