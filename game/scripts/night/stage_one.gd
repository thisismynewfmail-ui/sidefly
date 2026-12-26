class_name StageOne
extends NightStage
## Loading Street. Dock, alley, street, a birthday party, a roof, and the plaza before the Dead Letter Office.

const LORRIES := ["lorry_a", "lorry_b", "lorry_c"]
const FAST := 17.0


class Lorry:
	var id := ""
	var x := 0.0
	var way := 1.0
	var z := 0.0
	var v := FAST
	var roll := 0.0
	var bob := 0.0
	var bob_v := 0.0
	var honked := false
	var said := false
	var cargo := 0


var gate: Door
var door_41: Door
var door_party: Door
var leaves: Array[Door] = []
var office: Array[Door] = []
var box_open := 0.0                                  ## the front of the parcel you came in: 0 shut, 1 lies on the ground
var _box_v := 0.0
var _box_go := false
var _stapler := true                                 ## it still lies there
var _popper := false
var _lid := 0.0
var _lid_go := false
var lorries: Array[Lorry] = []
var _lorry_t := 3.0
var _no_lorries := false
var strips := PackedVector2Array()                   ## angle and speed of every strip of cellophane, eight an arch
var crate := 0                                        ## 0 hangs, 1 falls, 2 lies about in pieces
var _crate_at := Vector3.ZERO
var _crate_v := 0.0
var _crate_a := Vector2.ZERO
var _crate_av := Vector2.ZERO
var sign_a := 0.0                                     ## the great sign: radians from upright
var _sign_v := 0.0
var _sign_go := false
var _sign_home := Transform3D.IDENTITY
var _sign_rel := Transform3D.IDENTITY
var _rope := true
var _neon := 0.0                                       ## the neon arrow: how bright
var _party_on := false
var _flap := 0.0
var _flap_v := 0.0
var _letter_flap := 0.0
var _letter_v := 0.0
var _snips: NightFoe = null
var _strip_at: Array[Transform3D] = []                 ## how things are placed when nothing happens to them
var _crate_home := Transform3D.IDENTITY
var _crane_top := Vector3.ZERO
var _neon_at := Transform3D.IDENTITY
var _flap_at := Transform3D.IDENTITY
var _letter_at := Transform3D.IDENTITY
var _present_at := Transform3D.IDENTITY
var _lid_at := Transform3D.IDENTITY
var _piano_at := Transform3D.IDENTITY
var _piano := 0.0
var _piano_v := 0.0
var _rope_from := Vector3.ZERO
var _rope_to := Vector3.ZERO
var _perch_rel := Vector3.ZERO
var _perch := false
var _away := 9.0
var _jack_a: NightFoe = null


func prepare() -> void:
	beats = ["parcel", "dock", "alley", "street", "north", "party", "sign", "duel", "plaza", "office"]
	homes = {"parcel": "start", "dock": "respawn.dock", "alley": "respawn.alley", "street": "respawn.street", "north": "respawn.north", "party": "respawn.house", "sign": "respawn.balcony",
		"duel": "respawn.roof", "plaza": "respawn.plaza", "office": "respawn.plaza"}
	var p := night.place
	gate = shutter("dock.gate", "gate_slat", 0, 90.0)
	door_41 = leaf("house.front_door", "door_41", 1, Vector3(-0.1, 64.4, 0.25), -90.0, 1.0)
	door_party = leaf("house.party_door", "door_party", 1, Vector3(-3.8, 72.24, 6.2), 180.0, 1.0)
	door_party.wide = deg_to_rad(172.0)                             # right back against the wall, out of everybody's way
	leaves = [leaf("house.balcony_door", "door_balcony", 1, Vector3(-7.4, 87.94, 6.2), 180.0, 1.0, false), leaf("house.balcony_door", "door_balcony", 1, Vector3(-3.8, 88.06, 6.2), 0.0, -1.0, false)]
	for d in leaves:
		d.stiff = 60.0
		d.damp = 7.0
		d.wide = deg_to_rad(171.0)                                  # flung back against the house: nothing before your eyes but the great sign
	office = [leaf("plaza.door_w", "dlo_door", 1, Vector3(11, 146.5, 1.6), 180.0, 1.0), leaf("plaza.door_e", "dlo_door_r", 1, Vector3(19, 146.5, 1.6), 180.0, -1.0)]
	for d in office:
		d.stiff = 2.6
		d.damp = 3.0
	draw_doors()
	night.plate("dock.plate", 0)
	night.plate("street.plate", 0)
	night.plate("plaza.plate", 1)
	var s0 := night.scenery[0]
	var s1 := night.scenery[1]
	_strip_at = s0.claim("strip")
	if _strip_at.is_empty():
		for k in 16:
			_strip_at.append(Transform3D(Basis(Vector3.UP, (-PI if k < 8 else PI) * 0.5 - PI), Vector3(-0.4 if k < 8 else 30.4, 8.95, -(46.75 + 1.5 * (k % 8)))))
	strips.resize(_strip_at.size())
	s0.claim("crane_rope")
	_crate_home = s0.claim_one("crane_crate", Transform3D(Basis(Vector3.UP, 0.35), p.at("street.crate_hung")))
	var crane: Dictionary = NightSet.get_set("night_a_x").data.get("crane", {})
	_crane_top = NightPlace.turned(crane.rope_top) if crane.has("rope_top") else _crate_home.origin + Vector3(0, 8, 0)
	_neon_at = s0.claim_one("neon_party", Transform3D(Basis(Vector3.UP, deg_to_rad(-270.0)), Vector3(0.35, 6.4, -66.0)))
	_flap_at = s0.claim_one("flap", Transform3D(Basis(Vector3.UP, deg_to_rad(-270.0)), p.at("alley.chute")))
	_letter_at = s1.claim_one("letter_flap", Transform3D(Basis(Vector3.UP, deg_to_rad(-270.0)), p.at("house.flap")))
	_present_at = s1.claim_one("present", Transform3D(Basis(Vector3.UP, deg_to_rad(-270.0)), p.at("house.present")))
	_lid_at = s1.claim_one("present_lid", _present_at.translated(Vector3(0, 0.9, 0)))
	_piano_at = s1.claim_one("piano_lid", Transform3D(Basis(Vector3.UP, 0.0), Vector3(-10.7, 7.4, -86.4)))
	_sign_home = s1.claim_one("sign", Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), Vector3(30.4, 5.95, -91.7)))
	var rope: Dictionary = (NightSet.get_set("night_b_x").data.get("places", {}) as Dictionary).get("sign_rope", {"from": [30.72, 91.7, 30.8], "to": [51.25, 91.7, 20.72]})
	_rope_from = _sign_home.affine_inverse() * NightPlace.turned(rope.from)
	_rope_to = NightPlace.turned(rope.to)
	night.hide_letter("street.secret", "It says: \"You dropped a glove on the 4:15. I have kept it warm.\"")
	night.hide_letter("plaza.secret", "It says: \"Come home. The lamp is on.\" Posted forty years ago.")
	_sign_rel = _sign_at(PI * 0.5).affine_inverse() * (p.movers["roof.sign"] as NightPlace.Mover).home
	var top := 29.0
	if s1.troupe and s1.troupe.kit.meshes.has("sign"):
		top = (s1.troupe.kit.meshes["sign"] as Mesh).get_aabb().end.y
	_perch_rel = Vector3(0, top + 1.95, 0)                          # on its two tips on the upper edge
	s0.more.append(_draw_south)
	s1.more.append(_draw_north)


func before(i: int) -> void:
	var is_ := func(b: String) -> bool: return i >= beats.find(b)
	gate.open = 1.0 if is_.call("alley") else 0.0
	gate.want = gate.open
	door_41.open = 1.0 if is_.call("party") else 0.0
	door_41.want = door_41.open
	door_party.open = 1.0 if is_.call("party") else 0.0
	door_party.want = door_party.open
	for d in leaves:
		d.open = 1.0 if is_.call("sign") else 0.0
		d.want = d.open
	_balcony(not is_.call("sign"))
	for d in office:
		d.open = 0.0
		d.want = 0.0
		d.v = 0.0
	box_open = 1.0 if is_.call("dock") else 0.0
	_box_go = is_.call("dock")
	_stapler = not night.arms.owned.has("stapler")
	if is_.call("alley") and _stapler:                            # somebody starts in the middle: a test, or a picture
		night.arms.owned["stapler"] = true
		night.arms.gun = "stapler"
		_stapler = false
	_popper = not night.arms.owned.has("popper")
	if is_.call("sign") and _popper:
		night.arms.owned["popper"] = true
		_popper = false
	_lid_go = not _popper
	_lid = 1.0 if _lid_go else 0.0
	_party_on = is_.call("party")
	sign_a = PI * 0.5 if is_.call("duel") else 0.0
	_sign_go = is_.call("duel")
	_sign_v = 0.0
	_rope = not is_.call("duel")
	_perch = i == beats.find("sign")
	_away = 9.0
	_place_sign()
	_snips = null
	_no_lorries = is_.call("sign")
	if is_.call("office"):
		pass


func _balcony(shut: bool) -> void:
	var m: NightPlace.Mover = night.place.movers["house.balcony_door"]
	m.at(m.home if shut else m.home.translated(Vector3(0, -20, 0)))


# =============================================================================================================================================
# What happens
# =============================================================================================================================================

func _parcel(r: int) -> void:
	var h := night.hud
	stand("start")
	night.postman.frozen = true
	may_look = true
	quiet = true
	h.want = 0.0
	h.black = 1.0
	h._black = 1.0
	await wait(0.5, r)
	h.black = 0.0
	h.title("Dead Letters", "a night shift for the Moon")
	night.sound.flat("rustle", 0.5, 0.8)
	await wait(1.5, r)
	h.say("Good evening, postman. Sorry about the box.")
	await wait(2.1, r)
	night.sound.at("peel", night.place.at("dock.parcel") + Vector3(1.6, 2.5, 0), 0.9)
	await wait(0.55, r)
	_box_go = true
	_box_v = 0.6
	await until(func() -> bool: return box_open >= 1.0, r, 4.0)
	night.postman.frozen = false
	h.want = 1.0
	quiet = false
	aim_for("take the stapler", night.place.at("dock.stapler"))
	h.teach([["W A S D", "walk"], ["Shift", "run"], ["Space", "jump"]], 6.5)
	h.say("Letters nobody could deliver are loose in Boxtown. Somebody has to bring them to me.")


func _dock(r: int) -> void:
	var h := night.hud
	var pl := night.place
	_box_go = true
	if _stapler:
		aim_for("take the stapler", pl.at("dock.stapler"))
		await until(func() -> bool: return night.postman.global_position.distance_to(pl.at("dock.stapler")) < 3.0, r)
		_stapler = false
		night.arms.take("stapler")
		night.fx.stars(pl.at("dock.stapler") + Vector3(0, 0.4, 0), 10, Color("ffd76a"), 4.0, 0.2)
		aim_for("")
		await wait(1.5, r)
	h.teach([["Click", "staple"], ["Right click", "aim"], ["R", "load"]], 7.0)
	var heap := pl.at("dock.heap") + Vector3(0, 0.9, 0)
	night.sound.at("rustle", heap, 0.9)
	night.fx.scraps(heap, Vector3.UP, 12, [Color("f3e6cc"), Color("fffdf4")], 0.12, 5.0)
	await wait(0.4, r)
	await pour(1, heap, Vector3(-4.0, 6.0, 3.0), 0.0, r)
	aim_for("staple the letters down")
	await down_to(0, r, 14.0)
	await wait(0.5, r)
	await pour(2, pl.at("dock.belt_end"), Vector3(-1.0, 0.5, 2.5), 0.7, r, 0.3)
	await down_to(1, r, 12.0)
	await pour(2, pl.at("dock.foe_b") + Vector3(0, 0.4, 0), Vector3(-1.0, 3.0, -5.0), 0.4, r)
	await down_to(0, r)
	night.sound.flat("n_clear", 0.6)
	h.say("They read much nicer once they lie still.")
	aim_for("stamp the gate open", pl.at("dock.plate"))
	h.teach([["F", "stamp it"]], 8.0)
	await stamp_on("dock.plate", r)
	aim_for("")
	await wait(0.35, r)
	night.sound.at("n_gate", pl.at("dock.plate"), 1.0)
	gate.want = 1.0
	await wait(0.8, r)


func _alley(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("find Loading Street", Vector3(4.0, 1.5, -27.0))
	var j := night.foes.spawn("jack", pl.at("alley.jack") + Vector3(-1.7, 0, 0), {"hidden": true, "yaw": (pl.marks["alley.jack"] as Transform3D).basis.get_euler().y})      # not under the awning: he needs headroom
	await inside("alley.in", r)
	var bag := pl.at("alley.heap") + Vector3(0, 0.7, 0)
	night.sound.at("rustle", bag, 1.0, 0.8)
	night.fx.scraps(bag, Vector3.UP, 16, [Color("f3e6cc"), Color("fffdf4"), Color("cfa268")], 0.13, 6.0)
	await pour(3, bag, Vector3(-4.5, 5.0, 0.0), 0.16, r, 0.8)
	await until(func() -> bool: return night.foes.alive("crumple") <= 1 or pl.inside("alley.up", night.postman.global_position), r)
	await inside("alley.up", r)
	await until(func() -> bool: return j == null or not is_instance_valid(j) or j.dead or not (j as Jack).hidden, r, 9.0)
	h.say("Shoot him while he is out of his box.")
	await until(func() -> bool: return not is_instance_valid(j) or j.dead or j.hp < j.most * 0.55, r, 9.0)
	_flap_v = 9.0
	night.sound.at("n_hit_tin_b", pl.at("alley.chute"), 0.9, 0.7)
	await pour(2, pl.at("alley.chute") + Vector3(0.9, -0.4, 0), Vector3(3.5, 1.0, 0), 0.35, r, 0.3)
	await until(func() -> bool: return night.foes.alive() == 0 or pl.inside("street.in", night.postman.global_position), r)


func _street(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("find Loading Street", Vector3(4.0, 1.5, -27.0))
	_jack_a = foe("jack", "street.jack_a", {"hidden": true})
	var jb := foe("jack", "street.jack_b", {"hidden": true})
	await inside("street.in", r)
	h.title("Loading Street", "mind the lorries")
	aim_for("clear the street")
	night.sound.flat("n_wave", 0.8)
	await wait(1.2, r)
	pour(3, pl.at("street.awning_a") + Vector3(0.4, 1.2, 0), Vector3(3.0, 1.0, -2.0), 0.45, r, 1.4)
	await wait(1.6, r)
	await pour(2, pl.at("street.foe_b") + Vector3(0, 0.5, 0), Vector3(0, 3, 5), 0.5, r)
	await until(func() -> bool: return night.foes.alive("crumple") <= 1, r, 16.0)
	_send(1, 3)                                             # a lorry loses some of its load
	await wait(2.2, r)
	(jb as Jack).hidden = false
	(_jack_a as Jack).hidden = false
	await pour(2, pl.at("street.foe_c") + Vector3(0, 0.5, 0), Vector3(0, 3, 5), 0.5, r)
	await down_to(1, r, 28.0)
	await down_to(0, r, 14.0)
	h.say("There is a party at No. 41. I would so like to know how it was.")
	aim_for("cross the road", Vector3(13.0, 1.5, -61.0))
	await inside("street.north", r)


func _north(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("cross the road", Vector3(13.0, 1.5, -61.0))
	var j := foe("jack", "street.jack_c", {"hidden": true})
	await inside("street.north", r)
	aim_for("clear the street")
	night.sound.flat("n_wave", 0.8, 1.1)
	pour(3, pl.at("street.awning_b") + Vector3(-0.4, 1.2, 0), Vector3(-3.0, 1.0, -1.0), 0.4, r, 1.4)
	await wait(1.4, r)
	await pour(2, pl.at("street.foe_d") + Vector3(0, 2.4, 0), Vector3(0, 2, 5), 0.4, r, 2.0)
	(j as Jack).hidden = false
	await down_to(0, r)
	night.sound.flat("n_clear", 0.6)
	_party_on = true
	aim_for("go to the party", pl.at("street.plate"))
	await stamp_on("street.plate", r)
	night.sound.at("n_door", pl.at("street.door"), 1.0)
	door_41.want = 1.0
	aim_for("upstairs!", pl.at("house.present"))


func _party(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("upstairs!", pl.at("house.present"))
	var up := func() -> bool: return night.postman.global_position.y > 5.0
	if not up.call():
		await until(func() -> bool: return up.call() or pl.inside("house.hall", night.postman.global_position + Vector3(0, 0.6, 0)), r)
		h.say("Nobody has been here for a hundred years. The invitations never arrived.")
		await until(up, r)
	night.sound.at("n_door", pl.at("respawn.house"), 0.8, 1.15)
	door_party.want = 1.0
	await inside("house.party", r)
	if _popper:
		aim_for("open the present", pl.at("house.present"))
		await until(func() -> bool: return night.postman.global_position.distance_to(pl.at("house.present")) < 4.6, r)
		_lid_go = true
		night.sound.at("n_jk_out", pl.at("house.present"), 0.6, 1.4)
		night.fx.confetti(pl.at("house.present") + Vector3(0, 1.4, 0), Vector3.UP, 60, 9.0, 0.6)
		night.fx.flash(pl.at("house.present") + Vector3(0, 1.5, 0), 2.0, Color("ffd98a"), 0.12)
		await wait(0.55, r)
		await until(func() -> bool: return night.postman.global_position.distance_to(pl.at("house.present")) < 4.9, r)
		_popper = false
		night.arms.take("popper")
		aim_for("")
		await wait(1.5, r)
	else:
		await wait(1.0, r)
	h.teach([["1", "stapler"], ["2", "popper"], ["R", "load"]], 7.0)
	h.say("Oh! There they come. All of them.")
	aim_for("receive the guests")
	night.sound.flat("n_wave", 0.9, 1.15)
	var flap := pl.at("house.flap") + Vector3(0.6, -0.2, 0)
	for k in 3:
		_letter_v = 11.0
		night.sound.at("n_hit_tin_a", flap, 0.9, 0.7)
		await pour(3 if k < 2 else 4, flap, Vector3(6.5, 1.5, -1.0), 0.22, r, 0.5, 4)
		await down_to(2 if k < 2 else 0, r, 9.0 if k < 2 else 1e9)
	night.sound.flat("n_clear", 0.6)
	h.say("So it was a good party after all.")
	await wait(1.4, r)
	aim_for("out onto the balcony", Vector3(-4.6, 7.6, -91.0))
	night.sound.at("n_door", Vector3(-5.6, 7.5, -88.0), 1.0, 0.8)
	night.sound.at("n_steam", Vector3(-5.6, 7.5, -88.0), 0.8, 0.7)
	for d in leaves:
		d.want = 1.0
		d.v = 6.0
	_balcony(false)
	night.fx.scraps(Vector3(-5.6, 7.6, -87.6), Vector3(0, 0.3, 1.0), 30, NightFx.PARTY, 0.09, 10.0)
	night.scenery_shock(Vector3(-5.6, 9.0, -86.0), 16.0, 2.4)
	_no_lorries = true


## Somebody sits on top of the great sign and has a pair of blades.
func _sign(r: int) -> void:
	var h := night.hud
	var pl := night.place
	_perch = true
	aim_for("out onto the balcony", Vector3(-4.6, 7.6, -91.0))
	await inside("roof.balcony", r)
	quiet = true
	h.say("Do you see the sign over there? Thirty metres. It has always held.")
	await wait(2.4, r)
	aim_for("get across the street", Vector3(33.0, 7.8, -91.7))
	night.sound.at("n_sn_open", pl.at("roof.snips_perch"), 1.0, 0.8)
	await wait(1.1, r)
	night.sound.at("n_sn_snap", pl.at("roof.snips_perch"), 1.0, 0.9)
	night.fx.sparks(pl.at("roof.snips_perch") - Vector3(0, 1.0, 0), Vector3.UP, 16, Color("ffe9c0"), 9.0)
	_rope = false
	_perch = false
	_away = 0.0
	night.fx.scraps(_sign_home * _perch_rel, Vector3.UP, 10, [Color("e9cfa0"), Color("c49c56")], 0.12, 6.0)
	await wait(0.35, r)
	_sign_go = true
	_sign_v = 0.10
	night.sound.at("n_door", Vector3(29.0, 8.0, -91.7), 0.8, 0.45)
	await wait(0.86, r)                                          # it falls for 2.9 seconds, and in the sound the slam comes after two
	night.sound.at("n_sign", Vector3(16.0, 12.0, -91.7), 1.0)
	await until(func() -> bool: return sign_a >= PI * 0.5, r, 8.0)
	quiet = false
	await wait(0.6, r)
	h.say("It has always held until now.")


func _duel(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("get across the street", Vector3(33.0, 7.8, -91.7))
	await until(func() -> bool: return pl.inside("roof.terrace", night.postman.global_position + Vector3(0, 0.6, 0)) or night.postman.global_position.x > 26.0, r)
	h.title("Snips", "property of the Dead Letter Office")
	night.sound.flat("n_wave", 1.0, 0.8)
	_snips = foe("snips", "roof.snips", {"drop": true, "high": 17.0})
	aim_for("stop the scissors")
	await wait(2.0, r)
	h.say("The rivet! Mind the rivet, it holds everything together.")
	await until(func() -> bool: return not is_instance_valid(_snips) or _snips.dead or _snips.hp < _snips.most * 0.62, r)
	if is_instance_valid(_snips) and not _snips.dead:
		pour(2, pl.at("roof.foe_a") + Vector3(0, 0.6, 0), Vector3(2, 4, -3), 0.4, r)
		await wait(4.0, r)
		pour(2, pl.at("roof.foe_b") + Vector3(0, 0.6, 0), Vector3(-4, 4, 0), 0.4, r)
	await down_to(0, r)
	night.sound.flat("n_clear", 0.7)
	h.say("Look down there. That is where they all come from.")
	aim_for("slide down to the plaza", pl.at("respawn.plaza"))
	await inside("plaza.in", r)


func _plaza(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("get to the Dead Letter Office", pl.at("respawn.plaza"))
	await inside("plaza.in", r)
	await wait(0.7, r)
	h.say("Oh dear. The Inspector.")
	quiet = true
	await wait(1.3, r)
	quiet = false
	loud = true
	night.alarm = 0.85
	night.air.dim = 0.72
	var who := foe("inspector", "plaza.inspector")
	aim_for("")
	await wait(3.8, r)
	h.boss = who
	aim_for("fail the inspection")
	h.say("Hide from the red line. Its eye is what it can be hurt in.", 5.0)
	await until(func() -> bool: return not is_instance_valid(who) or who.dead, r)
	aim_for("")
	loud = false
	night.alarm = 0.0
	night.air.dim = 1.0
	await wait(3.2, r)
	h.boss = null
	await down_to(0, r)
	night.sound.flat("n_clear", 0.8)
	h.say("Receipt says: void. How very satisfying.")
	await wait(1.0, r)


func _office(r: int) -> void:
	var h := night.hud
	var pl := night.place
	aim_for("stamp the great door", pl.at("plaza.plate"))
	await stamp_on("plaza.plate", r)
	aim_for("go in", Vector3(15.0, 4.0, -147.0))
	night.sound.at("n_door", pl.at("plaza.plate"), 1.0, 0.6)
	night.sound.at("n_gate", pl.at("plaza.plate"), 0.7, 0.7)
	for d in office:
		d.want = 1.0
	await inside("plaza.exit", r)
	night.sound.flat("n_slide", 0.0)
	h.want = 0.0
	night.sound.flat("n_sn_leap", 0.5, 0.5)
	await wait(0.35, r)
	night.over.emit("next")


func help(who: NightFoe) -> void:
	var pl := night.place
	var m := "plaza.foe_a" if who.middle.distance_to(pl.at("plaza.foe_a")) > who.middle.distance_to(pl.at("plaza.foe_b")) else "plaza.foe_b"
	pour(4, pl.at(m) + Vector3(0, 0.8, 0), (who.middle - pl.at(m)).normalized() * Vector3(5, 0, 5) + Vector3(0, 3, 0), 0.4, run)


# =============================================================================================================================================
# What moves
# =============================================================================================================================================

func tick(dt: float) -> void:
	super.tick(dt)
	_tick_box(dt)
	_tick_sign(dt)
	if beats[beat] in ["sign", "duel"] and night.postman.global_position.y < 2.6 and (beats[beat] == "sign" or night.foes.alive() > 0 or not night.place.inside("plaza.in", night.postman.global_position + Vector3(0, 0.6, 0)) and night.postman.is_on_floor() and night.postman.global_position.z > -100.0):
		fetch(homes[beats[beat]])
	_tick_lorries(dt)
	_tick_crate(dt)
	_flap_v += (-_flap * 120.0 - _flap_v * 4.0) * dt
	_flap = maxf(_flap + _flap_v * dt, -0.05)
	_letter_v += (-_letter_flap * 160.0 - _letter_v * 5.0) * dt
	_letter_flap = maxf(_letter_flap + _letter_v * dt, -0.05)
	_neon = move_toward(_neon, 1.0 if _party_on else 0.0, dt * 1.4)
	if _lid_go and _lid < 1.0:
		_lid = minf(_lid + dt * 1.4, 1.0)
	var y := 0.35 * night.sound.global_position.x
	y += 0.0
	var e := night.postman.global_position
	if e.x < -10.0:
		night.sound.hum("yard", "n_dock", Vector3(-30, 6, 0), 0.5)
	elif e.z < -95.0 or e.y > 5.0:
		night.sound.hum("roofs", "n_city", e + Vector3(0, 6, -8), 0.45)
	else:
		night.sound.hum("street", "n_dock", e + Vector3(0, 8, -6), 0.30, 1.12)


func _tick_box(dt: float) -> void:
	if not _box_go or box_open >= 1.0 and absf(_box_v) < 0.01:
		return
	_box_v += 7.0 * (0.25 + sin(box_open * PI * 0.5)) * dt
	box_open += _box_v * dt
	if box_open >= 1.0:
		box_open = 1.0
		if _box_v > 0.6:
			night.sound.at("n_hit_card_a", night.place.at("dock.parcel") + Vector3(3.0, 0, 0), 1.0, 0.55)
			night.fx.dust(night.place.at("dock.parcel") + Vector3(3.2, 0.1, 0), Vector3.UP * 0.4, 12, 0.9)
			night.near_shake(night.place.at("dock.parcel"), 0.5, 12.0)
		_box_v = -_box_v * 0.22 if _box_v > 0.6 else 0.0
		if _box_v < 0.0:
			box_open = 0.999


# --- the great sign ------------------------------------------------------------------------------------------------------------------------------

func _sign_at(a: float) -> Transform3D:
	# it turns about its lower edge, which runs north and south, and falls to the west
	return Transform3D(Basis(Vector3.BACK, a), Vector3.ZERO) .translated(_sign_home.origin) * Transform3D(_sign_home.basis, Vector3.ZERO)


func _place_sign() -> void:
	var m: NightPlace.Mover = night.place.movers["roof.sign"]
	m.at(_sign_at(sign_a) * _sign_rel)


func _tick_sign(dt: float) -> void:
	if not _sign_go or sign_a >= PI * 0.5 and _sign_v == 0.0:
		return
	_sign_v += 1.55 * sin(maxf(sign_a, 0.04)) * dt
	sign_a += _sign_v * dt
	if sign_a >= PI * 0.5:
		sign_a = PI * 0.5
		if _sign_v > 0.4:
			night.near_shake(night.postman.global_position, 1.0, 60.0)
			for i in 9:
				var p := Vector3(lerpf(1.0, 29.5, i / 8.0), 6.3, -91.7)
				night.fx.dust(p, Vector3.UP * 0.5, 5, 1.6, Color("d6bb94"), 6.0)
				night.fx.scraps(p, Vector3.UP, 4, [Color("ff5a9c"), Color("ffd76a"), Color("c79a5c")], 0.13, 9.0)
			night.scenery_shock(Vector3(4, 7, -91.7), 30.0, 2.0)
		_sign_v = -_sign_v * 0.13 if _sign_v > 0.4 else 0.0
	_place_sign()


# --- lorries and cellophane ------------------------------------------------------------------------------------------------------------------------

## Send one. way 1 east, -1 west; cargo: so many Crumples fall off it in the middle of the road.
func _send(way: int, cargo := 0) -> void:
	var l := Lorry.new()
	l.id = LORRIES[randi() % 3]
	l.way = float(way)
	l.x = -16.0 if way > 0 else 46.0
	l.z = -49.0 if way > 0 else -55.0
	l.v = FAST * randf_range(0.9, 1.1)
	l.cargo = cargo
	lorries.append(l)
	_lorry_t = randf_range(3.2, 6.5)


func _tick_lorries(dt: float) -> void:
	_lorry_t -= dt
	var near := night.postman.global_position.z > -80.0 and night.postman.global_position.x > -6.0
	if _lorry_t < 0.0 and near and not _no_lorries:
		_send(1 if randf() < 0.5 else -1)
	for i in range(lorries.size() - 1, -1, -1):
		var l := lorries[i]
		l.x += l.v * l.way * dt
		l.roll += l.v * dt / 0.75
		l.bob_v += (-l.bob * 120.0 - l.bob_v * 6.0 + sin(l.roll * 1.7) * 3.0) * dt
		l.bob += l.bob_v * dt
		var p := night.postman.global_position
		if not l.said and (p.x - l.x) * l.way < 1.1 * l.v:                # it passes you a good second after one begins to hear it
			l.said = true
			night.sound.at("n_lorry", Vector3(clampf(p.x, 0.0, 30.0), 2, l.z), 0.9, randf_range(0.94, 1.06))
		if not l.honked and absf(p.z - l.z) < 4.0 and (p.x - l.x) * l.way > 0.0 and absf(p.x - l.x) < 26.0:
			l.honked = true
			night.sound.at("n_honk", Vector3(l.x, 2, l.z), 1.0, randf_range(0.9, 1.1))
		if l.cargo > 0 and absf(l.x - 15.0) < 5.0:
			l.cargo -= 1
			night.foes.spawn("crumple", Vector3(l.x - l.way * 4.0, 2.6, l.z), {"push": Vector3(l.way * 6.0, 4.0, randf_range(3.0, 7.0))})
		night.crush(AABB(Vector3(l.x - 4.0, 0.0, l.z - 1.5), Vector3(8.0, 3.8, 3.0)), "lorry", Vector3(l.way * 13.0, 5.0, 0), 45.0)
		if randf() < dt * 14.0:
			night.fx.put(NightFx.PUFF, Vector3(l.x - l.way * 3.8, 0.4, l.z + randf_range(-1, 1)), Vector3(-l.way * 1.5, 0.6, 0), 0.6, 0.9, Color("b9a9b9"), 0.0, -0.6, 1.4)
		if l.x > 48.0 or l.x < -18.0:
			lorries.remove_at(i)
	for k in strips.size():                                  # strips hang, and are pushed aside
		var at := _strip_at[k].origin
		var push := 0.0
		for l in lorries:
			if absf(at.z - l.z) < 1.9 and absf(l.x - at.x) < 4.6:
				push = l.way * 1.25
		var s := strips[k]
		s.y += ((push - s.x) * (90.0 if push != 0.0 else 9.0) - s.y * (9.0 if push != 0.0 else 0.9) + 0.25 * sin(Stage.now * 1.1 + k)) * dt
		s.x = clampf(s.x + s.y * dt, -1.4, 1.4)
		strips[k] = s


# --- a crate on a rope ---------------------------------------------------------------------------------------------------------------------------------

func shot_at(at: Vector3, _h: Dictionary) -> void:
	if at.distance_to(_piano_at.origin) < 2.6:                  # it answers
		_piano_v += 5.0
		Audio.sfx("bell", 0.35, pow(2.0, float([0, 2, 4, 7, 9, 12, 14][randi() % 7]) / 12.0), 0.0)


## The crate has no wall to be shot at: its rope and its boards are looked for on every line a staple takes.
func on_line(from: Vector3, to: Vector3) -> Dictionary:
	if crate != 0:
		return {}
	var c := Geometry3D.get_closest_points_between_segments(from, to, _crane_top, _crate_at)
	if c[0].distance_to(c[1]) < 0.22:
		return {"position": c[0], "normal": (from - to).normalized(), "paint": Color(0.8, 0.7, 0.5, 4.0 / 32.0), "crane": true}
	return {}


func _cut() -> void:
	crate = 1
	_crate_v = 0.0
	night.sound.at("n_sn_ping", night.place.at("street.crate_hung"), 0.8, 0.7)


func _tick_crate(dt: float) -> void:
	if crate == 0:
		_crate_av += (-_crate_a * 1.4 - _crate_av * 0.12 + Vector2(sin(Stage.now * 0.7), cos(Stage.now * 0.55)) * 0.03) * dt
		_crate_a += _crate_av * dt
		_crate_at = _crane_top + Vector3(sin(_crate_a.x), -cos(_crate_a.length()), sin(_crate_a.y)) * _crane_top.distance_to(_crate_home.origin)
	elif crate == 1:
		_crate_v += 24.0 * dt
		_crate_at.y -= _crate_v * dt
		if _crate_at.y - 2.5 < 0.05:
			crate = 2
			night.sound.at("n_hit_card_a", _crate_at, 1.0, 0.5)
			night.sound.at("n_sn_fall", _crate_at, 0.6, 0.7)
			for k in 9:                                            # it was a piano
				Audio.sfx("bell", 0.5, pow(2.0, float([-12, -8, -5, -1, 2, 5, 6, 11, 13][k]) / 12.0), 0.0)
			night.near_shake(_crate_at, 1.0, 30.0)
			night.crush(AABB(_crate_at + Vector3(-2.4, -3.2, -2.4), Vector3(4.8, 4.0, 4.8)), "press", Vector3(0, 6, 0), 60.0)
			night.fx.scraps(_crate_at - Vector3(0, 1.5, 0), Vector3.UP, 60, [Color("c49c56"), Color("e9cfa0"), Color("1b1626"), Color("fbfaf5")], 0.22, 15.0)
			night.fx.confetti(_crate_at - Vector3(0, 1.5, 0), Vector3.UP, 40, 14.0, 1.0, [Color("fbfaf5"), Color("1b1626")])
			night.fx.dust(_crate_at - Vector3(0, 2.3, 0), Vector3.UP * 0.5, 18, 1.5, Color("d6bb94"), 7.0)


# --- drawing it all --------------------------------------------------------------------------------------------------------------------------------------

func _draw_south(_dt: float) -> void:
	var s := night.scenery[0]
	var t := s.troupe
	if t == null:
		return
	var pl := night.place
	var home: Transform3D = pl.marks["dock.parcel"]
	var you_ := night.postman.global_position
	if you_.x < 2.0:
		# the front of the parcel falls forward onto the platform
		var out := -home.basis.z
		t.put("box_front", Transform3D(Basis.looking_at(-out, Vector3.UP), home.origin + out * 1.72 + Vector3(0, 0.02, 0)) * Transform3D(Basis(Vector3.RIGHT, box_open * PI * 0.5), Vector3.ZERO), 0.2)
		if _stapler:
			_show_stapler(pl.at("dock.stapler"))
		t.put("flap", _flap_at * Transform3D(Basis(Vector3.RIGHT, -_flap * 1.2), Vector3.ZERO), 0.2)
	if you_.x > -8.0:
		for l in lorries:
			var b := Transform3D(Basis(Vector3.UP, PI * 0.5 * l.way), Vector3(l.x, 0, l.z))
			t.put(l.id, b * Transform3D(Basis(Vector3.RIGHT, l.bob * 0.01), Vector3(0, l.bob * 0.02, 0)), 0.4)
			for q: Vector3 in _axles(l.id):
				t.put("lorry_wheel", b * Transform3D(Basis(Vector3.RIGHT, l.roll), q), 0.4)
		for k in strips.size():
			var at := _strip_at[k]
			t.put("strip", at * Transform3D(Basis(Vector3.RIGHT, -strips[k].x * signf(at.basis.z.x)), Vector3.ZERO), k * 0.13)
		var swing := Basis(Vector3.RIGHT, _crate_a.y) * Basis(Vector3.BACK, -_crate_a.x)
		if crate < 2:
			t.put("crane_crate", Transform3D(swing * Basis(Vector3.UP, 0.15 * sin(Stage.now * 0.3)) * _crate_home.basis, _crate_at), 0.3)
		var end := _crate_at if crate == 0 else _crane_top + Vector3(0.3 * sin(Stage.now * 1.9), -2.4, 0.2 * sin(Stage.now * 1.4))
		var long := _crane_top.distance_to(end)
		var n := maxi(1, roundi(long))
		var turn := Basis(Quaternion(Vector3.DOWN, (end - _crane_top).normalized())) * Basis.from_scale(Vector3(1, long / n, 1))
		for i in n:
			t.put("crane_rope", Transform3D(turn, _crane_top.lerp(end, i / float(n))), 0.2)
		t.put("neon_party", _neon_at, 0.2, Color.WHITE, 0.0, 0.0, 1.0 - _neon * (1.0 if fmod(Stage.now * 3.0, 1.0) > 0.12 or _neon >= 1.0 else 0.3))


## Where wheels are, seen from the middle of a lorry. The workshop says so in RIG; without that a good guess.
func _axles(id: String) -> Array:
	if _axle.has(id):
		return _axle[id]
	var r: Dictionary = (NightSet.get_set("night_a_x").data.get("lorries", {}) as Dictionary).get(id, {})
	var out := []
	for y: float in r.get("axles", [-2.5, 2.3]):
		for side: float in [1.0, -1.0]:
			out.append(Vector3(float(r.get("track", 1.2)) * side, 0.75, -y))
	_axle[id] = out
	return out

var _axle := {}


## The stapler as it lies there: it turns a little in its light, so that nobody walks past it.
func _show_stapler(at: Vector3) -> void:
	var b := Transform3D(Basis(Vector3.UP, 0.7 + 0.35 * sin(Stage.now * 0.8)) * Basis(Vector3.BACK, 0.10), at + Vector3(0.10, 0.62 + 0.05 * sin(Stage.now * 2.0), 0.55)).scaled_local(Vector3.ONE * 1.15)
	for id: String in ["st_base", "st_arm", "st_channel"]:
		night.gear.put(id, b, 0.3)
	night.lamp(at + Vector3(0, 1.6, 0), Color(1.0, 0.85, 0.55) * 1.2, 2.4)


func _show_popper(at: Vector3) -> void:
	var up := Ui.ease_out(clampf(_lid * 1.6 - 0.3, 0.0, 1.0))
	var b := Transform3D(Basis(Vector3.UP, Stage.now * 1.6) * Basis(Vector3.BACK, 0.25), at + Vector3(0, 0.2 + 1.15 * up + 0.06 * sin(Stage.now * 2.2), 0)).scaled_local(Vector3.ONE * 1.15)
	for id: String in ["pp_stock", "pp_barrels"]:
		night.gear.put(id, b, 0.3)
	var seats: Array = (night.arms.rig.get("popper", {}) as Dictionary).get("seats", [[-0.75, 0.6, 0.5], [0.75, 0.6, 0.5]])
	for i in 2:
		night.gear.put("pp_popper_a" if i == 0 else "pp_popper_b", b * Transform3D(Basis.IDENTITY, HandKit.v(seats[i], night.arms.hand.scale)), 0.3)
	night.lamp(at + Vector3(0, 1.8, 0), Color(1.0, 0.8, 0.4) * 1.6 * up, 3.0)


func _draw_north(dt: float) -> void:
	var s := night.scenery[1]
	var t := s.troupe
	if t == null or night.postman.global_position.z > -40.0:
		return
	t.put("present", _present_at, 0.3)
	if _lid < 1.0:
		var u := _lid
		t.put("present_lid", _lid_at * Transform3D(Basis(Vector3.RIGHT, -u * 5.0) * Basis(Vector3.BACK, u * 2.0), Vector3(0.6 * u, 7.0 * u - 9.0 * u * u, -2.4 * u)), 0.3)
	if _popper and _lid > 0.05:
		_show_popper(_present_at.origin + Vector3(0, 0.5, 0))
	t.put("letter_flap", _letter_at * Transform3D(Basis(Vector3.RIGHT, -_letter_flap * 1.3), Vector3.ZERO), 0.3)
	_piano_v += (-_piano * 90.0 - _piano_v * 5.0) * minf(dt, 0.03)
	_piano = maxf(_piano + _piano_v * minf(dt, 0.03), 0.0)
	t.put("piano_lid", _piano_at * Transform3D(Basis(Vector3.RIGHT, -_piano), Vector3.ZERO), 0.3)
	var sg := _sign_at(sign_a)
	t.put("sign", sg, 0.4, Color.WHITE, 0.0, 0.0, 0.0 if sign_a < 0.3 else (1.0 if fmod(Stage.now * 13.0, 1.0) < 0.6 or sign_a > 1.5 else 0.2))
	if _rope:                                                  # from the top of the sign back to the roof
		var a := sg * _rope_from
		var n := 24
		for i in n:
			var p := a.lerp(_rope_to, i / float(n)) - Vector3(0, 1.6 * sin(PI * i / n), 0)
			var q := a.lerp(_rope_to, (i + 1) / float(n)) - Vector3(0, 1.6 * sin(PI * (i + 1) / n), 0)
			t.put("sign_rope", Transform3D(Basis(Quaternion(Vector3.DOWN, (q - p).normalized())) * Basis.from_scale(Vector3(1, p.distance_to(q), 1)), p), 0.3)
	if _perch:                                                 # somebody sits up there and swings its legs
		_away = 0.0
		_draw_perch(_sign_home, 0.0)
	elif _away < 1.6 and _sign_go:                             # ... and is gone with a leap, backwards over the roofs
		_away += dt
		_draw_perch(_sign_home, _away)
	for b in s.find("beacon"):
		b.d["dark"] = night.air.alarm < 0.05


## Snips on top of the sign, seen from the balcony: opening and shutting its blades, bored.
func _draw_perch(sg: Transform3D, gone := 0.0) -> void:
	var at := sg * _perch_rel + Vector3(9.0 * gone, 10.0 * gone - 12.0 * gone * gone, 2.0 * gone)
	var open_ := 0.55 + 0.35 * sin(Stage.now * 2.1)
	var b := Transform3D(Basis(Vector3.UP, deg_to_rad(90.0 - 180.0)) * Basis(Vector3.RIGHT, -gone * 7.0), at)
	var c := night.cast
	c.put("sn_left", b * Transform3D(Basis(Vector3.BACK, open_ * 0.5), Vector3(0, 0, 0.06)), 0.3)
	c.put("sn_right", b * Transform3D(Basis(Vector3.BACK, -open_ * 0.5), Vector3(0, 0, -0.06)), 0.3)
	c.put("sn_rivet", b, 0.3)
	for q: float in [1.0, -1.0]:
		var e := b * Transform3D(Basis(Vector3.BACK, q * open_ * 0.5), Vector3.ZERO) * night.joint("snips", "eye_left" if q > 0.0 else "eye_right", Vector3(0.46 * q, 1.45, 0))
		c.put("sn_eye", Transform3D(Basis.looking_at(-(night.postman.face() - e).normalized(), Vector3.UP), e), 0.3)
