class_name District
extends RefCounted
## One part of the city: what it looks like (look) and what the things in it do. Each district is a script in
## districts/, named like its world id and like its two Blender sets, art/<id>.py and art/<id>_x.py.
##
## A resident of kind "robot" is two functions: make_robot(a) -> Node3D builds it, play_robot(a, dt) moves it.
## `a` is a Landmarks.Actor: a.x is its place on the street, a.data its settings, a.node what make returned.
## Where the kinds come from: gen.specials (things with a part in the game), look().marks (scenery), and "gate".

var lm: Landmarks
var stage: Stage
var gen: LevelGen
var fx: Fx
var kit: SetKit                        ## the set pieces, art/<id>_x.py


static func look() -> Dictionary:
	return {}


## Street and towers near a resident stay empty: kind -> [metres to the left, metres to the right].
func clear() -> Dictionary:
	return {"gate": [-30.0, 90.0]}


func setup(l: Landmarks) -> void:
	lm = l
	stage = l.stage
	gen = l.gen
	fx = l.fx
	kit = SetKit.get_set(String(stage.look.set) + "_x")


## A set piece as a node, or null if the set does not have it. dropping: it falls into place as the city builds itself.
func box(id: String, dropping := false) -> Node3D:
	return kit.piece(id, dropping) if kit.has(id) else null


## The same, hung under `parent` with a name to find it by.
func hang(parent: Node3D, id: String, called: String, at := Vector3.ZERO, dropping := false) -> Node3D:
	var n := box(id, dropping)
	if n:
		n.name = called
		n.position = at
		parent.add_child(n)
	return n


## Where a wind comes from: a speaker, a pot of noodles, a fan. Return a node with its mouth at the origin, or null.
## "thermal", "vent" and "devil" stand on the street and blow up, "sink" and "rain" hang at the top (origin = where the
## cold air or the rain comes out, facing down), "jet" blows to the right from its left end. half is half its width.
func air_source(_kind: StringName, _half: float) -> Node3D:
	return null


## Called every frame with the node from air_source. on: how hard it blows right now, 0..1.
func play_air_source(_kind: StringName, _node: Node3D, _on: float, _dt: float) -> void:
	pass


func ground(x: float) -> float:
	return gen.ground(x)


## How close the letter is to this resident, 1 at its feet, 0 from `reach` metres on.
func near(a: Landmarks.Actor, reach: float) -> float:
	return clampf(1.0 - absf(stage.plane_at.x - a.x) / reach, 0.0, 1.0)


## Two bones reaching for a point: nodes "Arm<i>" (length la) and "Fore<i>" (length lb), both pointing right at rest.
func reach_for(n: Node3D, i: int, shoulder: Vector2, hand: Vector2, bend: float, la: float, lb: float, z := 1.2) -> Vector2:
	var d := hand - shoulder
	var l := clampf(d.length(), absf(la - lb) + 0.5, la + lb - 0.4)
	var a0 := d.angle() + bend * acos(clampf((la * la + l * l - lb * lb) / (2.0 * la * l), -1.0, 1.0))
	var elbow := shoulder + Vector2(cos(a0), sin(a0)) * la
	var a1 := (shoulder + d.normalized() * l - elbow).angle()
	var arm := n.get_node("Arm%d" % i) as Node3D
	var fore := n.get_node("Fore%d" % i) as Node3D
	arm.position = Vector3(shoulder.x, shoulder.y, z)
	arm.rotation.z = a0
	fore.position = Vector3(elbow.x, elbow.y, z + 1.0)
	fore.rotation.z = a1
	return elbow + Vector2(cos(a1), sin(a1)) * lb
