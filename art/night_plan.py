"""The night shift: where everything stands. No art in here, only what one can bump into, stand on or walk through.

    python3 art/night_plan.py        writes game/assets/night/plan_one.json and plan_two.json

Stage one is Loading Street (docks, alley, street, No. 41, the roof, the plaza), stage two the Dead Letter Office (chute, sorting
hall, archive, the Moon post). The artwork (art/night_a.py ... night_d.py) dresses exactly these solids: a wall in here is a wall in
there, to within a hand. docs/NIGHT.md tells what happens where.

Metres. x to the east, y to the north, z up; the game turns that into x, -z, y. People here are 2.9 tall and look out at 2.62.
yaw: 0 looks north, 90 west, 180 south, -90 east.
"""
import json
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "night")
SETS = {}                              # name of the art module -> Plan and the areas it dresses


class Plan:
    def __init__(self, name):
        self.name = name
        self.solids, self.marks, self.zones, self.areas, self.movers = {}, {}, {}, {}, {}

    # --- solids ----------------------------------------------------------------------------------------------------------
    def box(self, id, x0, x1, y0, y1, z0, z1, kind="card", **more):
        assert x1 > x0 and y1 > y0 and z1 > z0, id
        assert id not in self.solids, id
        self.solids[id] = {"at": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], "size": [x1 - x0, y1 - y0, z1 - z0], "yaw": 0.0, "kind": kind, **more}
        return self.solids[id]

    def turned(self, id, x, y, z, w, d, h, yaw=0.0, kind="card", **more):
        """A box standing on z, w along its own x, d along its own y, turned to the left by yaw degrees."""
        assert id not in self.solids, id
        self.solids[id] = {"at": [x, y, z + h / 2], "size": [w, d, h], "yaw": yaw, "kind": kind, **more}
        return self.solids[id]

    def drum(self, id, x, y, z, r, h, kind="card", **more):
        """Something round, standing on z."""
        assert id not in self.solids, id
        self.solids[id] = {"at": [x, y, z + h / 2], "size": [2 * r, 2 * r, h], "yaw": 0.0, "kind": kind, "round": True, **more}
        return self.solids[id]

    def ramp(self, id, x0, x1, y0, y1, z0, z1, up, kind="card", under=0.0, **more):
        """A wedge that climbs from z0 to z1 towards up ("+x", "-x", "+y", "-y"). Stairs are ramps with treads drawn on.
        under: how far its flat bottom lies below z0."""
        assert id not in self.solids, id
        self.solids[id] = {"at": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], "size": [x1 - x0, y1 - y0, z1 - z0], "yaw": 0.0, "kind": kind, "up": up, "under": under, **more}
        return self.solids[id]

    def room(self, id, x0, x1, y0, y1, z0, z1, gaps=(), t=1.0, sides="nesw", kind="card"):
        """Four walls around a floor plan, t thick, outside of it. gaps: (side, from, to, top) cuts a door into a wall; from and to
        run along the wall in world coordinates, top is where the lintel begins."""
        for s in sides:
            along = (x0 - t, x1 + t) if s in "ns" else (y0, y1)
            cuts = sorted(g for g in gaps if g[0] == s)
            a = along[0]
            k = 0
            for g in list(cuts) + [None]:
                b = along[1] if g is None else g[1]
                if b > a + 1e-6:
                    self._wall("%s.%s%d" % (id, s, k), s, a, b, x0, x1, y0, y1, z0, z1, t, kind)
                if g:
                    if g[3] < z1:
                        self._wall("%s.%s%d_top" % (id, s, k), s, g[1], g[2], x0, x1, y0, y1, g[3], z1, t, kind)
                    a = g[2]
                k += 1

    def _wall(self, id, s, a, b, x0, x1, y0, y1, z0, z1, t, kind):
        q = {"n": (a, b, y1, y1 + t), "s": (a, b, y0 - t, y0), "e": (x1, x1 + t, a, b), "w": (x0 - t, x0, a, b)}[s]
        self.box(id, *q, z0, z1, kind, wall=s)

    # --- the rest ----------------------------------------------------------------------------------------------------------
    def mark(self, id, x, y, z, yaw=0.0, **more):
        assert id not in self.marks, id
        self.marks[id] = {"at": [x, y, z], "yaw": yaw, **more}

    def zone(self, id, x0, x1, y0, y1, z0, z1):
        assert id not in self.zones, id
        self.zones[id] = {"from": [x0, y0, z0], "to": [x1, y1, z1]}

    def area(self, id, x0, x1, y0, y1, z, roof, set_):
        """A stretch of the way with a character of its own: for the light grid, for what is drawn, for who may go where."""
        self.areas[id] = {"from": [x0, y0, z], "to": [x1, y1, roof], "set": set_}

    def mover(self, id, x0, x1, y0, y1, z0, z1, kind="card", **more):
        """Something solid that moves: a gate, a falling wall, a shelf on rails."""
        assert id not in self.movers, id
        self.movers[id] = {"at": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], "size": [x1 - x0, y1 - y0, z1 - z0], "yaw": 0.0, "kind": kind, **more}

    def dump(self):
        r = lambda v: [r(q) for q in v] if isinstance(v, (list, tuple)) else ({k: r(q) for k, q in v.items()} if isinstance(v, dict) else (round(v, 4) if isinstance(v, float) else v))
        return r({"name": self.name, "solids": self.solids, "marks": self.marks, "zones": self.zones, "areas": self.areas, "movers": self.movers})


# =============================================================================================================================
# Stage one: Loading Street
# =============================================================================================================================
P = Plan("one")
UP = 0.25                              # a pavement above the road
B1 = 6.2                               # the first floor: No. 41, the bridge, the roof terrace

# --- the dock: a yard with a platform along its west side ------------------------------------------------------------------------
P.area("dock", -46, -18, -14, 12, 0, 13, "night_a")
P.box("dock.floor", -47, -17, -15, 13, -1, 0)
P.box("dock.platform", -46, -38, -14, 12, 0, 1.2, "wood")
P.ramp("dock.steps", -38, -35, -4.2, 0.2, 0, 1.2, "-x", "wood")
P.room("dock.wall", -46, -18, -14, 12, 0, 14, [("e", -4, 2, 5.4)])
P.box("dock.stand", -34.2, -32.6, -2.8, -1.2, 0, 1.5)                          # the stapler lies on this one
P.box("dock.crate_a", -30, -27, 3, 6, 0, 2.6)
P.box("dock.crate_b", -29.7, -27.5, 3.3, 5.5, 2.6, 4.4)
P.box("dock.crate_c", -26.5, -24.3, -3.4, -1.2, 0, 1.9)
P.box("dock.crate_d", -21.6, -19.4, 3.6, 5.8, 0, 2.3)
P.box("dock.lorry", -32, -21.5, -13.4, -9.2, 0, 5.2, "tin")                     # the mail lorry, parked, its doors to the west
P.box("dock.belt", -46, -21, 7.2, 9.6, 5.9, 6.6, "tin")                         # parcels ride east on it and drop off its end
P.drum("dock.belt_leg_a", -40, 8.4, 1.2, 0.35, 4.7, "tin")
P.drum("dock.belt_leg_b", -31, 8.4, 0, 0.35, 5.9, "tin")
P.drum("dock.belt_leg_c", -22.6, 8.4, 0, 0.35, 5.9, "tin")
P.box("dock.bags", -45.4, -42.6, 8.4, 11.4, 1.2, 2.6, "cloth")
P.mover("dock.gate", -18.2, -17.8, -4, 2, 0, 5.4, "tin", opens="up")
P.mark("start", -43.4, -2, 1.2, -90)
P.mark("dock.parcel", -43.4, -2, 1.2, -90)                                      # the box you arrive in: 3.4 wide, 3.4 deep, 3.6 high inside
P.mark("dock.stapler", -33.4, -2, 1.5, -90)
P.mark("dock.belt_end", -21, 8.4, 6.6, -90)
P.mark("dock.heap", -20.6, 8.6, 0, 180)                                          # undelivered letters, a soft heap of them, 2.4 across
P.mark("dock.plate", -18.32, 3.2, 2.3, 90)                                       # STAMP HERE: faces west
P.mark("dock.foe_a", -21, 6.6, 0, 120)
P.mark("dock.foe_b", -24, -6.4, 0, 90)
P.mark("dock.foe_c", -20.4, 10.6, 0, 130)
P.zone("dock.near_heap", -30, -18, -8, 12, 0, 5)
P.mark("respawn.dock", -36.5, -2, 1.0, -90)

# --- the alley: east, round a corner, north, up a flight, round another corner -------------------------------------------------------
P.area("alley", -17, 0, -4, 30, 0, 14, "night_a")
P.box("alley.floor_a", -17, -5, -4, 2, -1, 0)
P.box("alley.floor_b", -11, -5, 2, 14, -1, 0)
P.ramp("alley.steps", -11, -5, 14, 17.6, 0, 1.5, "+y", "wood", 1.0)
P.box("alley.floor_c", -11, -5, 17.6, 30, -1, 1.5)
P.box("alley.floor_d", -5, -3.4, 24, 30, -1, 1.5)
P.ramp("alley.steps_out", -3.4, 0, 24, 30, UP, 1.5, "-x", "wood", 1.25)
P.box("alley.wall_s", -17, -4, -5, -4, 0, 15)
P.box("alley.wall_n", -17, -11, 2, 3, 0, 15)
P.box("alley.wall_w", -12, -11, 3, 31, 0, 15)
P.box("alley.wall_e", -5, -4, -4, 24, 0, 15)
P.box("alley.wall_nn", -11, 0, 30, 31, 0, 15)
P.box("alley.bridge", -11, -5, 11.4, 13.4, 6.2, 7.0, "wood")                      # somebody's footbridge, overhead
P.drum("alley.bin_a", -10.3, 9.6, 0, 0.6, 1.7, "tin")
P.drum("alley.bin_b", -10.2, 11.0, 0, 0.6, 1.7, "tin")
P.box("alley.parcels", -6.9, -5, 19.2, 20.6, 1.5, 3.1)
P.box("alley.parcels_b", -6.6, -5, 23.0, 24.0, 1.5, 2.7)
P.box("alley.vendor", -11, -9.6, 21, 23.4, 1.5, 5.4, "plastic")                    # a drinks machine
P.mark("alley.heap", -8.2, -1.2, 0, 90)                                           # a mail bag, burst
P.mark("alley.vent", -11, 6, 1.0, -90)
P.mark("alley.chute", -11, 26.6, 5.2, -90)                                        # a flap in the west wall, 1.6 square
P.mark("alley.jack", -6.0, 21.8, 1.5, 90)
P.mark("alley.cat", -5, 8.4, 4.6, 90)                                             # on a window sill, watching
P.zone("alley.in", -15, -9, -4, 2, 0, 5)
P.zone("alley.turn", -11, -5, 4, 9, 0, 5)
P.zone("alley.up", -11, -5, 17.6, 22, 1.4, 6)
P.mark("respawn.alley", -15, -1, 0, -90)

# --- Loading Street ---------------------------------------------------------------------------------------------------------------------
P.area("street", 0, 30, 16, 96, 0, 24, "night_a")
P.box("street.road", 5, 25, 15, 105, -1, 0)
P.box("street.walk_w", 0, 4.5, 15, 53.5, -1, UP)
P.ramp("street.kerb_w", 4.5, 5, 15, 53.5, 0, UP, "-x", under=1.0)
P.box("street.walk_e", 25.5, 30, 15, 53.5, -1, UP)
P.ramp("street.kerb_e", 25, 25.5, 15, 53.5, 0, UP, "+x", under=1.0)
P.box("street.walk_wn", 0, 4.5, 66.5, 97, -1, UP)
P.ramp("street.kerb_wn", 4.5, 5, 66.5, 97, 0, UP, "-x", under=1.0)
P.box("street.walk_en", 25.5, 30, 66.5, 97, -1, UP)
P.ramp("street.kerb_en", 25, 25.5, 66.5, 97, 0, UP, "+x", under=1.0)
P.box("street.cross_w", 0, 5, 53.5, 66.5, -1, 0)                                   # the cross road runs under both rows of houses
P.box("street.cross_e", 25, 30, 53.5, 66.5, -1, 0)
P.box("street.wall_s", -1, 31, 15, 16, 0, 20)                                      # a cul-de-sac with a puppet theatre in its window
P.box("street.wall_w1", -1, 0, 16, 24, 0, 20)
P.box("street.wall_w1_top", -1, 0, 24, 30, 6.8, 20)                                # over the mouth of the alley
P.box("street.wall_w2", -1, 0, 30, 53.5, 0, 20)
P.box("street.arch_w_top", -1, 0, 53.5, 66.5, 9.0, 20)                             # lorries come out of here, through strips of cellophane
P.box("street.wall_w3", -1, 0, 66.5, 74.4, 0, 20)                                  # No. 41 begins at y 70
P.box("street.wall_w3_top", -1, 0, 74.4, 77.6, 4.6, 20)
P.box("street.wall_w4", -1, 0, 77.6, 98, 0, 20)
P.box("street.wall_e1", 30, 31, 16, 53.5, 0, 20)
P.box("street.arch_e_top", 30, 31, 53.5, 66.5, 9.0, 20)
P.box("street.wall_e2", 30, 31, 66.5, 88, 0, 20)
P.box("street.strips_w", -0.6, -0.2, 53.5, 66.5, 0, 9.0, "film", only="player")     # stops people, not lorries
P.box("street.strips_e", 30.2, 30.6, 53.5, 66.5, 0, 9.0, "film", only="player")
P.box("street.van", 19.2, 24.2, 33.5, 43.0, 0, 4.4, "tin")                          # parked, nose to the north
P.box("street.crate_a", 7, 9.6, 36, 38.6, 0, 2.3)
P.box("street.crate_b", 12.6, 16.2, 45, 47, 0, 1.7)
P.box("street.crate_c", 9.6, 11.2, 37, 38.6, 0, 1.3)
P.box("street.stack_w", 1.0, 3.6, 41, 43.4, UP, 2.9)
P.box("street.stack_e", 26.6, 29.4, 45.0, 47.4, UP, 3.1)
P.drum("street.lamp_a", 5.6, 31.8, 0, 0.3, 9, "plastic")
P.drum("street.lamp_b", 24.4, 50.4, 0, 0.3, 9, "plastic")
P.drum("street.lamp_c", 5.6, 69.6, 0, 0.3, 9, "plastic")
P.drum("street.lamp_d", 24.4, 88.0, 0, 0.3, 9, "plastic")
P.box("street.shelter_back", 28.9, 29.4, 76, 84, UP, 3.9, "film")                   # a bus shelter
P.box("street.shelter_n", 26.4, 28.9, 83.6, 84, UP, 3.9, "film")
P.box("street.shelter_roof", 26.0, 29.4, 75.6, 84.4, 3.9, 4.3, "tin")
P.box("street.crate_d", 9.8, 12.8, 72.5, 75.3, 0, 2.2)
P.box("street.crate_e", 16.6, 19.8, 80, 83, 0, 2.6)
P.box("street.crate_f", 14.8, 16.6, 81.2, 83, 0, 1.4)
P.box("street.cart", 7.4, 11.6, 87.0, 89.4, 0, 2.0, "wood")                          # a cart on its side
P.box("street.barricade", 0, 30, 97, 105, 0, 5.4)                                    # ROAD CLOSED: an avalanche of parcels
P.mark("street.robot", 24.6, 52.2, 0, 135)                                           # directs the traffic of the cross road
P.mark("street.crane", 30, 26, 14, 90)                                               # its arm reaches over the street
P.mark("street.crate_hung", 15, 41, 10.5, 0)                                         # on a rope. Shoot the rope
P.mark("street.lane_east", -14, 56.9, 0, -90)                                        # lorries drive from here ...
P.mark("street.lane_east_end", 44, 56.9, 0, -90)
P.mark("street.lane_west", 44, 63.1, 0, 90)                                          # ... and back over here
P.mark("street.lane_west_end", -14, 63.1, 0, 90)
P.mark("street.theatre", 15, 16, 0.9, 0)                                             # the window with the puppets, faces north
P.mark("street.jack_a", 2.3, 45.4, UP, -90)
P.mark("street.jack_b", 28.0, 42.6, UP, 90)
P.mark("street.jack_c", 27.6, 91.0, UP, 90)
P.mark("street.jack_d", 8.4, 40.6, 0, -30)
P.mark("street.foe_a", 15, 20, 0, 0)
P.mark("street.foe_b", 9, 51, 0, 180)
P.mark("street.foe_c", 21, 51, 0, 180)
P.mark("street.foe_d", 15, 92, 0, 180)
P.mark("street.foe_e", 21, 93, 0, 180)
P.mark("street.foe_f", 9, 93, 0, 180)
P.mark("street.awning_a", 1.2, 35, 5.5, -90)                                         # things roll off the awnings here
P.mark("street.awning_b", 28.8, 72, 5.5, 90)
P.mark("street.door", 0, 76, UP, -90)                                                # the front door of No. 41, 3.2 wide, 4.35 high
P.mark("street.plate", 0.32, 79.0, 2.4, -90)                                         # STAMP HERE: faces east
P.mark("street.secret", 27.4, 18.6, UP, 0)
P.zone("street.in", 0, 9, 22, 32, 0, 6)
P.zone("street.north", 0, 30, 67, 96, 0, 6)
P.mark("respawn.street", 2.6, 27, UP, -90)
P.mark("respawn.north", 13, 69, 0, 0)

# --- No. 41: a hall, two flights, and a party nobody came to -------------------------------------------------------------------------------
P.area("house", -24, 0, 74, 98, 0, 12.4, "night_b")
P.box("house.floor_hall", -17, 0, 74, 78, -1, UP, "wood")
P.ramp("house.stairs_a", -12, -4, 74, 78, UP, 3.2, "-x", "wood")
P.box("house.landing", -16, -12, 74, 82, 2.8, 3.2, "wood")
P.ramp("house.stairs_b", -12, -4, 78, 82, 3.2, B1, "+x", "wood", 0.4)
P.box("house.top", -4, 0, 78, 82, B1 - 0.4, B1, "wood")
P.box("house.wall_hall_s", -17, 0, 73, 74, 0, 12.4)
P.box("house.wall_hall_w", -17, -16, 74, 82, 0, 12.4)
P.box("house.wall_mid", -12, -4, 77.8, 78.2, UP, 4.3, "wood")                       # between the flights, a banister on top
P.box("house.wall_under", -4.2, -4, 78, 82, 0, B1 - 0.4)                              # nothing behind the stairs
P.box("house.wall_close", -4, 0, 77.8, 78.2, B1, B1 + 1.3, "wood")                    # banister of the top landing
P.box("house.wall_party_s1", -23, -3.8, 82, 82.6, 0, 12.4)
P.box("house.wall_party_s2", -0.8, 0, 82, 82.6, 0, 12.4)
P.box("house.wall_party_s_top", -3.8, -0.8, 82, 82.6, B1 + 4.2, 12.4)
P.box("house.floor_party", -23, 0, 82, 98, B1 - 0.8, B1, "wood")
P.box("house.wall_party_w", -23, -22, 82.6, 98, 0, 12.4)
P.box("house.wall_party_n1", -23, -7.4, 97.6, 98.4, 0, 12.4)
P.box("house.wall_party_n2", -3.8, 0, 97.6, 98.4, 0, 12.4)
P.box("house.wall_party_n_top", -7.4, -3.8, 97.6, 98.4, B1 + 4.4, 12.4)
P.box("house.ceiling", -24, 0, 73, 98.4, 12.4, 13.0)
P.box("house.table", -15.6, -6.4, 88.7, 91.3, B1, B1 + 1.35, "wood")
P.box("house.sideboard", -22, -20.4, 83.6, 87.4, B1, B1 + 1.9, "wood")
P.box("house.piano", -11.6, -7.6, 95.8, 97.6, B1, B1 + 2.3, "wood")                    # shoot it, it answers
P.box("house.stool", -19.5, -17.9, 89.2, 90.8, B1, B1 + 1.0, "wood")
P.mover("house.front_door", -0.3, 0.1, 74.4, 77.6, UP, 4.6, "wood", opens="swing")
P.mover("house.party_door", -3.8, -0.8, 82.15, 82.45, B1, B1 + 4.2, "wood", opens="swing")
P.mover("house.balcony_door", -7.4, -3.8, 97.85, 98.15, B1, B1 + 4.4, "wood", opens="burst")
P.mark("house.present", -18.7, 90, B1 + 1.0, -90)                                       # the Double Popper is in it
P.mark("house.flap", -22, 93.6, B1 + 2.6, -90)                                          # the letter flap by the chimney
P.mark("house.hearth", -22, 90, B1, -90)                                                # the fireplace, 4 wide
P.mark("house.foe_a", -20.6, 95.6, B1, -90)
P.mark("house.foe_b", -4, 85.4, B1, 60)
P.mark("house.foe_c", -12, 94.4, B1, 180)
P.zone("house.hall", -9, 0, 74, 78, 0, 5)
P.zone("house.party", -22, 0, 83.4, 97, B1 - 0.5, B1 + 4)
P.mark("respawn.house", -2.4, 84.4, B1, 60)

# --- over the street: the balcony, the great sign that becomes a bridge, the roof ------------------------------------------------------------
P.area("roof", -9, 54, 84, 126, B1, 34, "night_b")
P.box("roof.balcony", -9.4, 0, 98.4, 105, B1 - 0.6, B1, "wood")
P.box("roof.balcony_wall", -10.4, -9.4, 98.4, 105, 0, 14)
P.box("roof.balcony_n", -10.4, 0, 105, 105.4, B1 - 0.6, B1 + 1.25, "wood")                # railings one can look over
P.box("roof.balcony_e", -0.4, 0, 98.4, 99.6, B1, B1 + 1.25, "wood")
P.box("roof.balcony_e2", -0.4, 0, 103.8, 105, B1, B1 + 1.25, "wood")
P.mover("roof.sign", 0, 30.4, 99.6, 103.8, B1 - 0.5, B1, "wood", opens="fall")             # as it lies. Before, it stands upright on x 30.4
P.box("roof.floor", 30, 54, 88, 114, B1 - 0.6, B1)
P.box("roof.under_w", 30, 31, 88, 114, 0, B1 - 0.6)                                         # the house below the terrace
P.box("roof.under_n", 31, 54, 113, 114, 0, B1 - 0.6)
P.box("roof.rail_w1", 30, 30.4, 88, 99.6, B1, B1 + 1.2)
P.box("roof.rail_w2", 30, 30.4, 103.8, 114, B1, B1 + 1.2)
P.box("roof.wall_s", 30, 55, 87, 88, 0, 20)
P.box("roof.wall_e", 54, 55, 88, 115, 0, 20)
P.box("roof.rail_n1", 30, 36, 113.6, 114, B1, B1 + 1.2)
P.box("roof.rail_n2", 40, 54, 113.6, 114, B1, B1 + 1.2)
P.box("roof.skylight", 36, 41, 95, 98.4, B1, B1 + 1.3, "wood")
P.box("roof.fan_a", 44.4, 47, 103.6, 106.2, B1, B1 + 1.7, "tin")
P.box("roof.fan_b", 48.4, 50.6, 107.4, 109.6, B1, B1 + 1.7, "tin")
P.box("roof.chimney", 33, 35.2, 107.6, 109.8, B1, B1 + 3.6)
P.box("roof.hut", 49.6, 54, 99, 102.4, B1, B1 + 4.2, "wood")                                 # a pigeon loft for paper cranes
for i, (x, y) in enumerate(((46.4, 90.4), (51.6, 90.4), (46.4, 95.0), (51.6, 95.0))):
    P.drum("roof.tank_leg_%d" % i, x, y, B1, 0.35, 5.0, "wood")                                # a cotton reel up there is the water tank
P.ramp("roof.slide", 36, 40, 114, 127, 0.1, B1, "-y", "plastic", 0.0, slick=True)              # an awning, let down: slide
P.mark("roof.snips_perch", 30.2, 101.7, B1 + 26, 90)                                           # on top of the sign that still stands
P.mark("roof.snips", 38, 102, B1, 90)
P.mark("roof.snips_b", 50, 111, B1, 120)
P.mark("roof.foe_a", 43, 91, B1, 30)
P.mark("roof.foe_b", 52, 105, B1, 90)
P.mark("roof.cranes", 51.8, 99, B1 + 4.2, 180)
P.mark("roof.view", -3, 101.7, B1, -60)
P.zone("roof.balcony", -9.4, 0, 98.8, 105, B1 - 0.5, B1 + 4)
P.zone("roof.terrace", 31, 54, 88, 114, B1 - 0.5, B1 + 5)
P.mark("respawn.balcony", -5.6, 100.4, B1, -60)
P.mark("respawn.roof", 33, 101.7, B1, -90)

# --- the plaza in front of the Dead Letter Office -----------------------------------------------------------------------------------------------
P.area("plaza", -13, 43, 105, 169, 0, 46, "night_b")
P.box("plaza.floor", -13, 43, 105, 169, -1, 0)
P.box("plaza.wall_w", -14, -13, 104, 170, 0, 22)
P.box("plaza.wall_e", 43, 44, 114, 170, 0, 22)
P.box("plaza.wall_s1", -14, 0, 104, 105.4, 0, 5.6)
P.box("plaza.wall_s3", 31, 44, 114, 115, 0, 0.6)
P.ramp("plaza.steps", 2, 28, 158, 162, 0, 1.6, "+y", "wood")
P.box("plaza.porch", 2, 28, 162, 169, 0, 1.6, "wood")
P.box("plaza.front_w", -13, 11, 168, 171, 0, 40)                                              # the Office itself
P.box("plaza.front_e", 19, 43, 168, 171, 0, 40)
P.box("plaza.front_top", 11, 19, 168, 171, 12, 40)
for i, x in enumerate((4.4, 8.6, 21.4, 25.6)):
    P.drum("plaza.column_%d" % i, x, 164.6, 1.6, 0.95, 12.5)
P.box("plaza.monument_foot", 9.5, 20.5, 134, 142, 0, 1.1)                                      # The First Dispenser, a monument
P.box("plaza.monument", 10.8, 19.2, 136, 140, 1.1, 6.4, "plastic")
P.turned("plaza.crates_a", -2.6, 126.5, 0, 3.4, 2.6, 2.4, 24)
P.turned("plaza.crates_b", 32.5, 131.0, 0, 3.0, 2.6, 2.4, -18)
P.turned("plaza.bench_a", 2.4, 149.5, 0, 5.0, 1.3, 1.5, 40, "wood")
P.turned("plaza.bench_b", 28.0, 150.5, 0, 5.0, 1.3, 1.5, -40, "wood")
P.turned("plaza.planter_a", -5.4, 141.5, 0, 4.4, 2.2, 1.7, 88, "wood")
P.turned("plaza.planter_b", 36.0, 143.0, 0, 4.4, 2.2, 1.7, -86, "wood")
P.drum("plaza.kiosk", 1.0, 114.5, 0, 2.0, 5.2)                                                 # a pillar for posters
P.drum("plaza.hydrant", 24.6, 122.0, 0, 0.95, 3.6, "plastic")
P.box("plaza.letterbox", 34.2, 36.6, 155.0, 157.4, 0, 4.4, "tin")
P.mover("plaza.door_w", 11, 15, 168.2, 168.8, 1.6, 12, "wood", opens="swing")
P.mover("plaza.door_e", 15, 19, 168.2, 168.8, 1.6, 12, "wood", opens="swing")
P.mark("plaza.plate", 20.4, 167.7, 4.0, 180)                                                   # STAMP HERE: faces south
P.mark("plaza.inspector", 15, 152, 0, 180)                                                     # where it unfolds
P.mark("plaza.inspector_from", -26, 150, 24, -90)                                              # it comes over the roofs in the west
P.mark("plaza.foe_a", -10, 120, 0, -60)
P.mark("plaza.foe_b", 40, 138, 0, 90)
P.mark("plaza.foe_c", -10, 156, 0, -90)
P.mark("plaza.foe_d", 40, 164, 0, 100)
P.mark("plaza.secret", 40.6, 117.4, 0, 0)
P.zone("plaza.in", 20, 43, 122, 140, 0, 6)
P.zone("plaza.exit", 11, 19, 166.6, 170, 1.4, 8)
P.mark("respawn.plaza", 37, 128, 0, 40)
P.zone("fallen", -80, 110, -60, 220, -40, -4)

# =============================================================================================================================
# Stage two: the Dead Letter Office
# =============================================================================================================================
Q = Plan("two")
F1 = 7.0                               # the gallery, the archive and the Moon post lie on this level

# --- the chute. One slides, and may look round and shoot ---------------------------------------------------------------------------
Q.area("chute", -22, 14, -66, 0, 0, 42, "night_c")
CHUTE = [(-12, -62, 38.0), (-12, -54, 36.4), (-6, -46, 33.2), (3, -44, 30.2), (9, -37, 27.0), (6, -28, 23.6), (-3, -25, 20.2), (-11, -29, 17.0),
         (-15, -21, 13.4), (-9, -13, 9.8), (-2, -9, 6.4), (0, -4, 3.7), (0, 1, 2.2), (0, 4, 1.6)]
Q.mark("chute.path", 0, 0, 0, 0, points=[list(p) for p in CHUTE])                    # the middle of its floor; 4.4 wide, 5 high inside
Q.mark("start", -12, -62, 38.0, 0)

# --- the sorting hall ---------------------------------------------------------------------------------------------------------------------
Q.area("hall", -27, 27, 0, 48, 0, 22, "night_c")
Q.box("hall.floor", -28, 28, -1, 49, -1, 0, "wood")
Q.room("hall.wall", -27, 27, 0, 48, 0, 22, [("s", -2.6, 2.6, 7.4), ("e", 44, 47.6, F1 + 4.6)])
Q.box("hall.wall_e_low", 27, 28, 44, 47.6, 0, F1)
Q.box("hall.chute_block", -2.6, 2.6, -1.4, -1.0, 0, 7.4, "film", only="player")
Q.box("hall.belt_a", -27, 27, 13, 17, 0, 1.1, "tin", belt=[-2.6, 0])                  # runs west, under the stampers
Q.box("hall.belt_b", -27, 27, 27, 31, 0, 1.1, "tin", belt=[2.6, 0])                   # runs east
Q.ramp("hall.over_a_up", -17, -13, 8.6, 11.8, 0, 2.0, "+y", "wood")
Q.box("hall.over_a", -17, -13, 11.8, 18.2, 1.7, 2.0, "wood")
Q.ramp("hall.over_a_down", -17, -13, 18.2, 21.4, 0, 2.0, "-y", "wood")
Q.ramp("hall.over_b_up", 12, 16, 22.6, 25.8, 0, 2.0, "+y", "wood")
Q.box("hall.over_b", 12, 16, 25.8, 32.2, 1.7, 2.0, "wood")
Q.ramp("hall.over_b_down", 12, 16, 32.2, 35.4, 0, 2.0, "-y", "wood")
Q.box("hall.desk_a", -21.4, -17.8, 4.2, 6.6, 0, 1.45, "wood")
Q.box("hall.desk_b", 17.4, 21.4, 20, 22.4, 0, 1.45, "wood")
Q.box("hall.crate_a", 9.4, 12.0, 6.0, 8.6, 0, 2.3)
Q.box("hall.crate_b", -3.6, -0.6, 20.8, 23.6, 0, 2.4)
Q.box("hall.crate_c", -0.6, 1.2, 21.6, 23.4, 0, 1.4)
Q.box("hall.crate_d", 19.6, 22.6, 36.6, 39.4, 0, 2.5)
Q.box("hall.crate_e", -9.4, -7.0, 34.4, 36.8, 0, 1.9)
for i, (x, y) in enumerate(((-9.6, 9.4), (20.6, 9.8), (-20.6, 24.2), (9.0, 21.0))):
    Q.drum("hall.column_%d" % i, x, y, 0, 0.95, 22)
Q.drum("hall.sorter", 0, 38.4, 0, 3.0, 9.0, "tin")                                      # she sorts. Eight arms, one face, no hurry
Q.ramp("hall.stairs", -27, -23.4, 20.6, 34, 0, F1, "+y", "wood")
Q.box("hall.stairs_rail", -23.4, -23.1, 20.6, 34, 0, F1 + 1.2, "wood", low=[20.6, 1.2])
Q.box("hall.gallery_w", -27, -23, 34, 48, F1 - 0.5, F1, "tin")
Q.box("hall.gallery_n", -23, 27, 43.6, 48, F1 - 0.5, F1, "tin")
Q.box("hall.rail_w", -23.2, -23, 34, 43.6, F1, F1 + 1.2, "tin")
Q.box("hall.rail_n", -23, 27, 43.6, 43.8, F1, F1 + 1.2, "tin")
for i, x in enumerate((-12, 0, 12, 23)):
    Q.drum("hall.gallery_leg_%d" % i, x, 44, 0, 0.35, F1 - 0.5, "tin")
Q.mover("hall.shutter", -27, -23.4, 20.3, 20.6, 0, 5.2, "tin", opens="up")
Q.mover("hall.archive_door", 27.2, 27.6, 44, 47.6, F1, F1 + 4.6, "tin", opens="split")
for i, x in enumerate((-8.0, 0.0, 8.0)):
    Q.mark("hall.stamper_%d" % i, x, 15, 1.1, 0)                                          # comes down on the belt from z 9, 3.2 square
Q.mark("hall.landing", 0, 5.2, 0, 0)
Q.mark("hall.sorter", 0, 38.4, 9.0, 180)
Q.mark("hall.holes", 0, 48, 0, 180, cols=18, rows=6, cell=[3.0, 2.15])                    # the wall of pigeonholes: x -27 .. 27, z 0 .. 13 (and up)
Q.mark("hall.plate", -23.0, 19.4, 2.3, 180)
Q.mark("hall.archive_plate", 26.7, 42.9, F1 + 2.3, 90)
Q.mark("hall.foe_a", -18, 11, 0, 200)
Q.mark("hall.foe_b", 22, 14, 0, 150)
Q.mark("hall.foe_c", 0, 33.4, 0, 180)
Q.mark("hall.foe_d", -16, 41, 0, 180)
Q.mark("hall.foe_e", 16, 41, 0, 180)
Q.mark("hall.jack_a", 23.6, 26, 0, 120)
Q.mark("hall.jack_b", -6.0, 25.2, 0, 180)
Q.mark("hall.snips", 14, 45.8, F1, 90)
Q.mark("hall.secret", 24.8, 3.0, 0, 90)
Q.zone("hall.in", -12, 12, 3, 12, 0, 6)
Q.zone("hall.mid", -27, 27, 18, 27, 0, 6)
Q.zone("hall.gallery", -27, 27, 36, 48, F1 - 0.4, F1 + 5)
Q.mark("respawn.hall", 0, 7, 0, 0)
Q.mark("respawn.gallery", -25, 37, F1, 0)

# --- the archive: shelves on rails, and somebody walking about on two blades ------------------------------------------------------------
Q.area("archive", 28, 60, 28, 70, F1, 19, "night_d")
Q.box("archive.floor", 28, 60, 28, 70, F1 - 1, F1, "wood")
Q.box("archive.wall_w1", 27.6, 28, 28, 44, F1, 19)
Q.box("archive.wall_w2", 27.6, 28, 47.6, 70, F1, 19)
Q.box("archive.wall_w_top", 27.6, 28, 44, 47.6, F1 + 4.6, 19)
Q.box("archive.wall_n", 28, 60, 70, 71, F1, 19)
Q.box("archive.wall_s", 28, 60, 27, 28, F1, 19)
Q.box("archive.wall_e1", 56, 57, 28, 42, F1, 19)
Q.box("archive.wall_e2", 56, 57, 46, 70, F1, 19)
Q.box("archive.wall_e_top", 56, 57, 42, 46, F1 + 5, 19)
Q.box("archive.ceiling", 27.6, 60, 27, 71, 19, 19.6)
Q.box("archive.passage_n", 57, 60, 46, 47, F1, F1 + 5)
Q.box("archive.passage_s", 57, 60, 41, 42, F1, F1 + 5)
Q.box("archive.passage_top", 57, 60, 41, 47, F1 + 5, F1 + 5.6)
#   aisle 1: x 28 .. 33    shelf a: 33 .. 35.4 (gap in the north)    aisle 2: 35.4 .. 40.4    shelf b: 40.4 .. 42.8 (gap in the south)
#   aisle 3: 42.8 .. 47.8  shelf c: 47.8 .. 50.2 (gap in the north)  aisle 4: 50.2 .. 56, door in its middle
Q.box("archive.shelf_a", 33, 35.4, 28, 64, F1, F1 + 9.5, "wood")
Q.box("archive.shelf_b", 40.4, 42.8, 34, 70, F1, F1 + 9.5, "wood")
Q.box("archive.shelf_c", 47.8, 50.2, 28, 64, F1, F1 + 9.5, "wood")
Q.mover("archive.slide_a", 28.4, 32.6, 36.4, 38.4, F1, F1 + 9.5, "wood", opens="slide")           # closes behind you
Q.mover("archive.slide_b", 35.4, 40.4, 48.0, 50.4, F1, F1 + 9.5, "wood", opens="slide")           # runs into shelf b and makes way
Q.mover("archive.slide_c", 42.8, 47.8, 50.0, 52.4, F1, F1 + 9.5, "wood", opens="slide")
Q.box("archive.desk", 29.4, 32.0, 31.0, 33.0, F1, F1 + 1.45, "wood")
Q.box("archive.ladder", 54.4, 55.8, 60, 62.4, F1, F1 + 2.0, "wood")
Q.mark("archive.lantern_a", 30.5, 58, F1 + 6.5, 0)
Q.mark("archive.lantern_b", 37.9, 40, F1 + 6.5, 0)
Q.mark("archive.lantern_c", 45.3, 44, F1 + 6.5, 0)
Q.mark("archive.lantern_d", 53, 52, F1 + 6.5, 0)
Q.mark("archive.snips_a", 37.9, 32, F1, 0)
Q.mark("archive.snips_b", 45.3, 67, F1, 180)
Q.mark("archive.foe_a", 30.5, 68, F1, 180)
Q.mark("archive.foe_b", 45.3, 60, F1, 180)
Q.mark("archive.foe_c", 53, 66, F1, 180)
Q.mark("archive.jack", 53, 32, F1, 0)
Q.mark("archive.secret", 30.6, 29.6, F1, 0)
Q.zone("archive.in", 28, 33, 44, 52, F1 - 0.4, F1 + 5)
Q.zone("archive.two", 35.4, 40.4, 52, 64, F1 - 0.4, F1 + 5)
Q.zone("archive.three", 42.8, 47.8, 34, 44, F1 - 0.4, F1 + 5)
Q.zone("archive.four", 50.2, 56, 54, 70, F1 - 0.4, F1 + 5)
Q.mark("respawn.archive", 30.4, 46, F1, 0)
Q.mark("respawn.archive_b", 45.3, 36, F1, 0)

# --- the Moon post --------------------------------------------------------------------------------------------------------------------------
MX, MY, MR = 80.0, 44.0, 20.0
Q.area("post", 60, 100, 24, 64, F1, 60, "night_d")
Q.drum("post.floor", MX, MY, F1 - 1, MR + 1, 1.0, "wood")
Q.box("post.sill", 57, 62, 42, 46, F1 - 1, F1, "wood")
Q.box("post.jamb_n", 59.6, 60.8, 46, 49.4, F1, F1 + 5.6)                                       # between the passage and the round wall
Q.box("post.jamb_s", 59.6, 60.8, 38.6, 42, F1, F1 + 5.6)
N = 28
for i in range(N):                                                                           # a round tower out of flat boards
    a = math.tau * (i + 0.5) / N
    x, y = MX + math.cos(a) * (MR + 0.5), MY + math.sin(a) * (MR + 0.5)
    w = 2 * (MR + 1.0) * math.tan(math.pi / N) + 0.05
    if abs(a - math.pi) < 0.125:
        Q.turned("post.wall_%02d" % i, x, y, F1 + 5, w, 1.0, 38, math.degrees(a) - 90, wall=True)
    else:
        Q.turned("post.wall_%02d" % i, x, y, F1, w, 1.0, 43, math.degrees(a) - 90, wall=True)
Q.drum("post.tube", MX, MY, F1, 3.0, 43, "film")                                              # a pneumatic tube, all the way up to the Moon
Q.drum("post.base", MX, MY, F1, 4.4, 1.0, "tin")
G = F1 + 5.2                                                                                  # the gallery inside the tower
for k, (a0, a1) in enumerate(((200, 330), (20, 160))):                                        # two arcs of gallery, a gap in the east and one over the door
    n = 5
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        wide = 2 * 16.9 * math.tan(math.radians((a1 - a0) / n / 2)) + 1.2
        Q.turned("post.gallery_%d%d" % (k, i), MX + math.cos(a) * 17.6, MY + math.sin(a) * 17.6, G - 0.5, wide, 4.6, 0.5, math.degrees(a) - 90, "wood")
Q.ramp("post.stairs_a", 88.4, 97.4, 32.4, 35.4, F1, G, "-x", "wood")                           # they lead up to both arcs from the east
Q.ramp("post.stairs_b", 88.4, 97.4, 52.6, 55.6, F1, G, "-x", "wood")
Q.turned("post.crate_a", 70.6, 53.6, F1, 3.0, 2.6, 2.3, 30)
Q.turned("post.crate_b", 71.0, 34.2, F1, 2.6, 2.6, 1.8, -20)
Q.turned("post.crate_c", 87.8, 41.4, F1, 2.8, 2.4, 2.2, 12)
Q.turned("post.crate_d", 86.6, 49.8, F1, 2.0, 2.0, 1.4, -30)
for k, a in enumerate((90, 210, 330)):                                                         # three consoles, three stamps
    r = math.radians(a)
    Q.turned("post.console_%d" % k, MX + math.cos(r) * 10.5, MY + math.sin(r) * 10.5, F1, 2.4, 1.2, 2.5, a - 90, "tin")
    Q.mark("post.plate_%d" % k, MX + math.cos(r) * 9.8, MY + math.sin(r) * 9.8, F1 + 1.9, a + 90)      # faces the tube
Q.mover("post.door", 60.2, 60.6, 42, 46, F1, F1 + 5, "tin", opens="up")
Q.mark("post.hatch", MX, MY, 50, 0)                                                              # the roof is open here, the Moon looks in
Q.mark("post.foe_a", 64, 52, F1, -60)
Q.mark("post.foe_b", 96, 44, F1, 90)
Q.mark("post.foe_c", 74, 28, F1, 20)
Q.mark("post.foe_d", 74, 60, F1, 160)
Q.mark("post.foe_e", 88, 28.6, G, 40)
Q.mark("post.foe_f", 88, 59.4, G, 140)
Q.mark("post.inspector", 92, 44, F1, 90)
Q.mark("post.secret", 73.2, 60.6, G, 180)
Q.zone("post.in", 63, 100, 24, 64, F1 - 0.4, F1 + 5)
Q.mark("respawn.post", 64, 44, F1, -90)
Q.zone("fallen", -80, 140, -100, 140, -40, -4)

SETS = {"night_a": (P, ("dock", "alley", "street")), "night_b": (P, ("house", "roof", "plaza")), "night_c": (Q, ("chute", "hall")), "night_d": (Q, ("archive", "post"))}


def belongs(set_):
    """The solids and movers one art module has to dress: {id: definition}."""
    plan, areas = SETS[set_]
    return {k: v for k, v in list(plan.solids.items()) + list(plan.movers.items()) if k.split(".")[0] in areas}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for p in (P, Q):
        with open(os.path.join(OUT, "plan_%s.json" % p.name), "w") as f:
            json.dump(p.dump(), f, separators=(",", ":"))
        print("plan %s: %d solids, %d movers, %d marks, %d zones" % (p.name, len(p.solids), len(p.movers), len(p.marks), len(p.zones)))
