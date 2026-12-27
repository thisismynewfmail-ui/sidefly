"""The night shift: where everything stands. No art in here, only what one can bump into, stand on or walk through.

    python3 art/night_plan.py                        writes game/assets/night/plan_one.json and plan_two.json
    python3 art/night_plan.py --draw one plan.png    draws a stage from above

Stage one is Loading Street (docks, alley, street, No. 41, the roof, the plaza), stage two the Dead Letter Office (chute, sorting
hall, the Moon post). The artwork (art/night_a.py ... night_d.py) dresses exactly these solids: a wall in here is a wall in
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
P.box("alley.wall_se", -4, -1, 23, 24, 0, 15)                                     # behind the south wall of the way out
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

# --- Loading Street: thirty wide, a cross road in the middle, closed in the north ------------------------------------------------------------
P.area("street", 0, 30, 16, 82, 0, 24, "night_a")
P.box("street.road", 5, 25, 15, 95, -1, 0)
P.box("street.walk_w", 0, 4.5, 15, 46, -1, UP)
P.ramp("street.kerb_w", 4.5, 5, 15, 46, 0, UP, "-x", under=1.0)
P.box("street.walk_e", 25.5, 30, 15, 46, -1, UP)
P.ramp("street.kerb_e", 25, 25.5, 15, 46, 0, UP, "+x", under=1.0)
P.box("street.walk_wn", 0, 4.5, 58, 83, -1, UP)
P.ramp("street.kerb_wn", 4.5, 5, 58, 83, 0, UP, "-x", under=1.0)
P.box("street.walk_en", 25.5, 30, 58, 83, -1, UP)
P.ramp("street.kerb_en", 25, 25.5, 58, 83, 0, UP, "+x", under=1.0)
P.box("street.cross_w", 0, 5, 46, 58, -1, 0)                                        # the cross road runs under both rows of houses
P.box("street.cross_e", 25, 30, 46, 58, -1, 0)
P.box("street.wall_s", -1, 31, 15, 16, 0, 20)                                       # a cul-de-sac with a puppet theatre in its window
P.box("street.wall_w1", -1, 0, 16, 24, 0, 20)
P.box("street.wall_w1_top", -1, 0, 24, 30, 6.8, 20)                                 # over the mouth of the alley
P.box("street.wall_w2", -1, 0, 30, 46, 0, 20)
P.box("street.arch_w_top", -1, 0, 46, 58, 9.0, 20)                                  # lorries come out of here, through strips of cellophane
P.box("street.wall_w3", -1, 0, 58, 64.4, 0, 20)                                     # No. 41 begins at y 60
P.box("street.wall_w3_top", -1, 0, 64.4, 67.6, 4.6, 20)
P.box("street.wall_w4", -1, 0, 67.6, 88, 0, 20)
P.box("street.wall_e1", 30, 31, 16, 46, 0, 20)
P.box("street.arch_e_top", 30, 31, 46, 58, 9.0, 20)
P.box("street.wall_e2", 30, 31, 58, 78, 0, 20)
P.box("street.strips_w", -0.6, -0.2, 46, 58, 0, 9.0, "film", only="player")          # stops people, not lorries
P.box("street.strips_e", 30.2, 30.6, 46, 58, 0, 9.0, "film", only="player")
P.box("street.van", 19.2, 24.2, 30.5, 40.0, 0, 4.4, "tin")                           # parked, nose to the north
P.box("street.crate_a", 7, 9.6, 33, 35.6, 0, 2.3)
P.box("street.crate_c", 9.6, 11.2, 34, 35.6, 0, 1.3)
P.box("street.crate_b", 12.2, 15.8, 40.6, 42.6, 0, 1.7)
P.box("street.stack_w", 1.0, 3.6, 36.4, 38.8, UP, 2.9)
P.box("street.stack_e", 26.6, 29.4, 41.0, 43.4, UP, 3.1)
P.drum("street.podium", 24.6, 44.8, 0, 1.05, 0.4, "wood")                         # the robot that directs the traffic
P.drum("street.robot", 24.6, 44.8, 0.4, 0.6, 3.0, "tin")
P.drum("street.hydrant_a", 3.75, 43.6, 0, 0.34, 1.3, "tin")
P.drum("street.hydrant_b", 26.15, 60.1, 0, 0.34, 1.3, "tin")
P.drum("street.tub_a", 3.5, 17.3, 0, 0.7, 1.1, "wood")
P.drum("street.tub_b", 26.5, 74.4, 0, 0.7, 1.1, "wood")
P.drum("street.lamp_a", 5.6, 22.0, 0, 0.3, 9, "plastic")                          # not in the first view when one steps out of the alley
P.drum("street.lamp_b", 24.4, 43.6, 0, 0.3, 9, "plastic")
P.drum("street.lamp_c", 5.6, 60.4, 0, 0.3, 9, "plastic")
P.drum("street.lamp_d", 24.4, 76.0, 0, 0.3, 9, "plastic")
P.box("street.shelter_back", 28.9, 29.4, 65, 72, UP, 3.9, "film")                    # a bus shelter
P.box("street.shelter_n", 26.4, 28.9, 71.6, 72, UP, 3.9, "film")
P.box("street.shelter_roof", 26.0, 29.4, 64.6, 72.4, 3.9, 4.3, "tin")
P.box("street.crate_d", 9.8, 12.8, 62.0, 64.8, 0, 2.2)
P.box("street.crate_e", 16.6, 19.8, 69, 72, 0, 2.6)
P.box("street.crate_f", 14.8, 16.6, 70.2, 72, 0, 1.4)
P.box("street.cart", 7.4, 11.6, 75.0, 77.4, 0, 2.0, "wood")                           # a cart on its side
P.box("street.barricade", 0, 30, 82, 95, 0, 5.2)                                      # ROAD CLOSED: an avalanche of parcels
P.mark("street.robot", 24.6, 44.8, 0, 135)                                            # directs the traffic of the cross road
P.mark("street.crane", 30, 26, 14, 90)                                                # its arm reaches over the street
P.mark("street.crate_hung", 15, 37, 10.5, 0)                                          # on a rope. Shoot the rope
P.mark("street.lane_east", -14, 49.0, 0, -90)                                         # lorries drive from here ...
P.mark("street.lane_east_end", 44, 49.0, 0, -90)
P.mark("street.lane_west", 44, 55.0, 0, 90)                                           # ... and back over here
P.mark("street.lane_west_end", -14, 55.0, 0, 90)
P.mark("street.theatre", 15, 16, 0.9, 0)                                              # the window with the puppets, faces north
P.mark("street.jack_a", 2.3, 40.8, UP, -90)
P.mark("street.jack_b", 28.0, 38.6, UP, 90)
P.mark("street.jack_c", 27.6, 78.6, UP, 90)
P.mark("street.foe_a", 15, 20, 0, 0)
P.mark("street.foe_b", 9, 44, 0, 180)
P.mark("street.foe_c", 21, 44, 0, 180)
P.mark("street.foe_d", 15, 79, 0, 180)
P.mark("street.foe_e", 22, 80, 0, 180)
P.mark("street.awning_a", 1.2, 32, 5.5, -90)                                          # things roll off the awnings here
P.mark("street.awning_b", 28.8, 62, 5.5, 90)
P.mark("street.door", 0, 66, UP, -90)                                                 # the front door of No. 41, 3.2 wide, 4.35 high
P.mark("street.plate", 0.32, 69.0, 2.4, -90)                                          # STAMP HERE: faces east
P.mark("street.secret", 27.4, 18.6, UP, 0)
P.zone("street.in", 0, 9, 22, 32, 0, 6)
P.zone("street.north", 0, 30, 59, 82, 0, 6)
P.mark("respawn.street", 2.6, 27, UP, -90)
P.mark("respawn.north", 13, 60.4, 0, 0)

# --- No. 41: a hall, two flights, and a party nobody came to -------------------------------------------------------------------------------
P.area("house", -20, 0, 64, 88, 0, 12.4, "night_b")
P.box("house.floor_hall", -17, 0, 64, 68, -1, UP, "wood")
P.ramp("house.stairs_a", -12, -4, 64, 68, UP, 3.2, "-x", "wood")
P.box("house.landing", -16, -12, 64, 72, 2.8, 3.2, "wood")
P.ramp("house.stairs_b", -12, -4, 68, 72, 3.2, B1, "+x", "wood", 0.4)
P.box("house.top", -4, 0, 68, 72, B1 - 0.4, B1, "wood")
P.box("house.wall_hall_s", -17, 0, 63, 64, 0, 12.4)
P.box("house.wall_hall_w", -17, -16, 64, 72, 0, 12.4)
P.box("house.wall_mid", -12, -4, 67.8, 68.2, UP, 4.3, "wood")                       # between the flights, a banister on top
P.box("house.wall_under", -4.2, -4, 68, 72, 0, B1 - 0.4)                              # nothing behind the stairs
P.box("house.wall_close", -4, 0, 67.8, 68.2, B1, B1 + 1.3, "wood")                    # banister of the top landing
P.box("house.wall_cloak", -4.2, 0, 67.8, 68.2, UP, B1 - 0.4)                              # the cloakroom below the top landing is closed
P.ramp("house.banister", -12, -4, 67.8, 68.2, 4.4, B1 + 1.2, "+x", "wood", 1.2)
P.box("house.wall_party_s1", -19, -3.8, 72, 72.6, 0, 12.4)
P.box("house.wall_party_s2", -0.8, 0, 72, 72.6, 0, 12.4)
P.box("house.wall_party_s_top", -3.8, -0.8, 72, 72.6, B1 + 4.2, 12.4)
P.box("house.floor_party", -19, 0, 72, 88, B1 - 0.8, B1, "wood")
P.box("house.wall_party_w", -19, -18, 72.6, 88, 0, 12.4)
P.box("house.wall_party_n1", -19, -7.4, 87.6, 88.4, 0, 12.4)
P.box("house.wall_party_n2", -3.8, 0, 87.6, 88.4, 0, 12.4)
P.box("house.wall_party_n_top", -7.4, -3.8, 87.6, 88.4, B1 + 4.4, 12.4)
P.box("house.ceiling", -19, 0, 63, 88.4, 12.4, 13.0)
P.box("house.table", -13.2, -5.2, 78.7, 81.3, B1, B1 + 1.35, "wood")
P.box("house.piano", -12.6, -8.8, 85.8, 87.6, B1, B1 + 2.3, "wood")                    # shoot it, it answers
P.box("house.stool", -16.4, -14.8, 79.2, 80.8, B1, B1 + 1.0, "wood")
P.mover("house.front_door", -0.3, 0.1, 64.4, 67.6, UP, 4.6, "wood", opens="swing")
P.mover("house.party_door", -3.8, -0.8, 72.15, 72.45, B1, B1 + 4.2, "wood", opens="swing")
P.mover("house.balcony_door", -7.4, -3.8, 88.3, 88.6, B1, B1 + 4.4, "wood", opens="burst")
P.mark("house.present", -15.6, 80, B1 + 1.0, -90)                                       # the Double Popper is in it
P.mark("house.flap", -18, 84.4, B1 + 2.6, -90)                                          # the letter flap by the fireplace, 1.6 wide
P.mark("house.hearth", -18, 78.6, B1, -90)                                              # the fireplace, 4 wide
P.mark("house.foe_a", -16.4, 85.4, B1, -90)
P.mark("house.foe_b", -3.4, 75.4, B1, 60)
P.zone("house.hall", -9, 0, 64, 68, 0, 5)
P.zone("house.party", -18, 0, 73.4, 87, B1 - 0.5, B1 + 4)
P.mark("respawn.house", -2.4, 74.4, B1, 60)

# --- over the street: the balcony, the great sign that becomes a bridge, the roof ------------------------------------------------------------
P.area("roof", -9, 52, 78, 113, B1, 34, "night_b")
P.box("roof.balcony", -9.4, 0, 88.4, 95, B1 - 0.6, B1, "wood")
P.box("roof.balcony_wall", -10.4, -9.4, 88.4, 95, 0, 14)
P.box("roof.deckchairs", -9.4, -7.6, 89.4, 93.4, B1, B1 + 1.2, "cloth")
P.box("roof.balcony_n", -10.4, 0, 95, 95.4, B1 - 0.6, B1 + 1.25, "wood")                 # railings one can look over
P.box("roof.balcony_e", -0.4, 0, 88.4, 89.6, B1, B1 + 1.25, "wood")
P.box("roof.balcony_e2", -0.4, 0, 93.8, 95, B1, B1 + 1.25, "wood")
P.mover("roof.sign", 0, 30.4, 89.6, 93.8, B1 - 0.5, B1, "wood", opens="fall")              # as it lies. Before, it stands upright on x 30.4
P.box("roof.floor", 30, 52, 78, 100, B1 - 0.6, B1)
P.box("roof.under_w", 30, 31, 78, 100, 0, B1 - 0.6)                                         # the house below the terrace
P.box("roof.under_n", 31, 52, 99, 100, 0, B1 - 0.6)
P.box("roof.rail_w1", 30, 30.4, 78, 89.6, B1, B1 + 1.2)
P.box("roof.rail_w2", 30, 30.4, 93.8, 100, B1, B1 + 1.2)
P.box("roof.wall_s", 30, 53, 77, 78, 0, 20)
P.box("roof.wall_e", 52, 53, 78, 101, 0, 20)
P.box("roof.rail_n1", 30, 34, 99.6, 100, B1, B1 + 1.2)
P.box("roof.rail_n2", 38, 52, 99.6, 100, B1, B1 + 1.2)
P.box("roof.skylight", 36, 41, 84.4, 87.6, B1, B1 + 1.3, "wood")
P.box("roof.fan", 43.6, 46.2, 94.0, 96.6, B1, B1 + 1.7, "tin")
P.box("roof.chimney", 48.6, 50.8, 96.2, 98.4, B1, B1 + 3.6)
for i, (x, y) in enumerate(((45.0, 79.6), (49.6, 79.6), (45.0, 84.0), (49.6, 84.0))):
    P.drum("roof.tank_leg_%d" % i, x, y, B1, 0.35, 5.0, "wood")                                # a cotton reel up there is the water tank
P.ramp("roof.slide", 34, 38, 100, 113, 0.1, B1, "-y", "plastic", 0.0, slick=True)              # an awning, let down: slide
P.mark("roof.snips_perch", 30.2, 91.7, B1 + 26, 90)                                             # on top of the sign that still stands
P.mark("roof.snips", 38, 92, B1, 90)
P.mark("roof.foe_a", 42, 81, B1, 30)
P.mark("roof.foe_b", 50, 91, B1, 90)
P.mark("roof.cranes", 49.8, 97.3, B1 + 3.6, 180)
P.mark("roof.view", -3, 91.7, B1, -60)
P.zone("roof.balcony", -9.4, 0, 88.8, 95, B1 - 0.5, B1 + 4)
P.zone("roof.terrace", 31, 52, 78, 100, B1 - 0.5, B1 + 5)
P.mark("respawn.balcony", -5.6, 90.4, B1, -60)
P.mark("respawn.roof", 33, 91.7, B1, -90)

# --- the plaza in front of the Dead Letter Office -----------------------------------------------------------------------------------------------
P.area("plaza", -9, 39, 95, 147, 0, 46, "night_b")
P.box("plaza.floor", -9, 39, 95, 147, -1, 0)
P.box("plaza.wall_w", -10, -9, 94, 148, 0, 22)
P.box("plaza.wall_e", 39, 40, 100, 148, 0, 22)
P.box("plaza.wall_s", -10, 0, 94, 95.4, 0, 5.6)
P.ramp("plaza.steps", 4, 26, 136, 140, 0, 1.6, "+y", "wood")
P.box("plaza.porch", 4, 26, 140, 147, 0, 1.6, "wood")
P.box("plaza.front_w", -9, 11, 146, 149, 0, 38)                                               # the Office itself
P.box("plaza.front_e", 19, 39, 146, 149, 0, 38)
P.box("plaza.front_top", 11, 19, 146, 149, 12, 38)
for i, x in enumerate((5.6, 9.4, 20.6, 24.4)):
    P.drum("plaza.column_%d" % i, x, 142.6, 1.6, 0.9, 12.5)
P.box("plaza.lion_w", 1.15, 3.85, 135.6, 139.8, 0, 3.5)
P.box("plaza.lion_e", 26.15, 28.85, 135.6, 139.8, 0, 3.5)
P.box("plaza.monument_foot", 10, 20, 114, 121.6, 0, 1.1)                                        # The First Dispenser, a monument
P.box("plaza.monument", 11.2, 18.8, 115.8, 119.8, 1.1, 6.4, "plastic")
P.turned("plaza.crates_a", 0.6, 109.6, 0, 3.4, 2.6, 2.4, 24)
P.turned("plaza.crates_b", 29.6, 114.0, 0, 3.0, 2.6, 2.4, -18)
P.turned("plaza.bench_a", 3.4, 129.6, 0, 5.0, 1.3, 1.5, 40, "wood")
P.turned("plaza.bench_b", 26.6, 129.6, 0, 5.0, 1.3, 1.5, -40, "wood")
P.turned("plaza.planter_a", -3.6, 120.6, 0, 4.4, 2.2, 1.7, 88, "wood")
P.turned("plaza.planter_b", 33.6, 122.6, 0, 4.4, 2.2, 1.7, -86, "wood")
P.drum("plaza.kiosk", -3.4, 100.6, 0, 2.0, 5.2)                                                 # a pillar for posters
P.box("plaza.letterbox", 31.6, 34.0, 134.6, 137.0, 0, 4.4, "tin")
P.mover("plaza.door_w", 11, 15, 146.2, 146.8, 1.6, 12, "wood", opens="swing")
P.mover("plaza.door_e", 15, 19, 146.2, 146.8, 1.6, 12, "wood", opens="swing")
P.mark("plaza.plate", 20.4, 145.7, 4.0, 180)                                                    # STAMP HERE: faces south
P.mark("plaza.inspector", 15, 131, 0, 180)                                                      # where it unfolds
P.mark("plaza.inspector_from", -22, 128, 24, -90)                                               # it comes over the roofs in the west
P.mark("plaza.foe_a", -6, 104.6, 0, -60)
P.mark("plaza.foe_b", 36, 130, 0, 90)
P.mark("plaza.foe_c", -6, 134, 0, -90)
P.mark("plaza.secret", 36.8, 103.4, 0, 0)
P.zone("plaza.in", 18, 39, 106, 126, 0, 6)
P.zone("plaza.exit", 11, 19, 144.6, 148, 1.4, 8)
P.mark("respawn.plaza", 34, 115.6, 0, 40)
P.zone("fallen", -80, 110, -60, 220, -40, -4)

# =============================================================================================================================
# Stage two: the Dead Letter Office
# =============================================================================================================================
Q = Plan("two")
F1 = 7.0                               # the gallery and the Moon post lie on this level

# --- the chute. One slides, and may look round and shoot ---------------------------------------------------------------------------
Q.area("chute", -20, 12, -54, 0, 0, 34, "night_c")
CHUTE = [(-10, -50, 30.0), (-10, -43, 28.6), (-5, -36, 25.8), (3, -34, 23.2), (8, -27, 20.2), (4, -19, 17.0), (-4, -17, 14.0), (-9, -11, 10.6), (-5, -5, 7.0), (0, -3, 4.6),
         (0, 0, 2.8), (0, 3, 1.8)]
Q.mark("chute.path", 0, 0, 0, 0, points=[list(p) for p in CHUTE])                    # the middle of its floor; 4.4 wide, 5 high inside
Q.mark("start", -10, -50, 30.0, 0)

# --- the sorting hall ---------------------------------------------------------------------------------------------------------------------
Q.area("hall", -23, 23, 0, 42, 0, 21, "night_c")
Q.box("hall.floor", -24, 24, -1, 43, -1, 0, "wood")
Q.room("hall.wall", -23, 23, 0, 42, 0, 21, [("s", -2.6, 2.6, 7.4), ("e", 38, 41.6, F1 + 4.6)])
Q.box("hall.wall_e_low", 23, 24, 38, 41.6, 0, F1)
Q.box("hall.chute_block", -2.6, 2.6, -1.4, -1.0, 0, 7.4, "film", only="player")
Q.ramp("hall.tongue", -2.1, 2.1, 0, 3.1, 1.7, 2.8, "-y", "plastic", 1.7)             # the end of the chute sticks out into the hall
Q.box("hall.belt_a", -23, 23, 12, 16, 0, 1.1, "tin", belt=[-2.6, 0])                  # runs west, under the stampers
Q.box("hall.belt_b", -23, 23, 25, 29, 0, 1.1, "tin", belt=[2.6, 0])                   # runs east
Q.ramp("hall.over_a_up", -15, -11, 8.0, 11.0, 0, 2.0, "+y", "wood")
Q.box("hall.over_a", -15, -11, 11.0, 17.0, 1.7, 2.0, "wood")
Q.ramp("hall.over_a_down", -15, -11, 17.0, 20.0, 0, 2.0, "-y", "wood")
Q.ramp("hall.over_b_up", 10, 14, 21.0, 24.0, 0, 2.0, "+y", "wood")
Q.box("hall.over_b", 10, 14, 24.0, 30.0, 1.7, 2.0, "wood")
Q.ramp("hall.over_b_down", 10, 14, 30.0, 33.0, 0, 2.0, "-y", "wood")
Q.box("hall.desk_a", -20.4, -16.8, 3.6, 6.0, 0, 1.45, "wood")
Q.box("hall.desk_b", 16.4, 20.4, 19, 21.4, 0, 1.45, "wood")
Q.box("hall.crate_a", 8.4, 11.0, 5.4, 8.0, 0, 2.3)
Q.box("hall.crate_b", -3.6, -0.6, 19.0, 21.8, 0, 2.4)
Q.box("hall.crate_c", -0.6, 1.2, 19.8, 21.6, 0, 1.4)
Q.box("hall.crate_d", 17.6, 20.4, 32.6, 35.4, 0, 2.5)
Q.box("hall.crate_e", -9.4, -7.0, 31.0, 33.4, 0, 1.9)
for i, (x, y) in enumerate(((-8.4, 8.6), (17.8, 9.0), (-17.6, 22.4), (6.6, 19.0))):
    Q.drum("hall.column_%d" % i, x, y, 0, 0.95, 21)
Q.drum("hall.sorter", 0, 34.0, 0, 2.6, 8.6, "tin")                                      # she sorts. Eight arms, one face, no hurry
Q.ramp("hall.stairs", -23, -19.4, 20.0, 30, 0, F1, "+y", "wood")
Q.ramp("hall.stairs_rail", -19.4, -19.1, 20.0, 30, 1.2, F1 + 1.2, "+y", "wood", 1.2)     # a banister all the way up
Q.box("hall.gallery_w", -23, -19, 30, 42, F1 - 0.5, F1, "tin")
Q.box("hall.gallery_n", -19, 23, 37.6, 42, F1 - 0.5, F1, "tin")
Q.box("hall.rail_w", -19.2, -19, 30, 37.6, F1, F1 + 1.2, "tin")
Q.box("hall.rail_n", -19, 23, 37.6, 37.8, F1, F1 + 1.2, "tin")
for i, x in enumerate((-10, 0, 10, 20)):
    Q.drum("hall.gallery_leg_%d" % i, x, 38, 0, 0.35, F1 - 0.5, "tin")
Q.mover("hall.shutter", -23, -19.4, 19.7, 20.0, 0, 5.2, "tin", opens="up")
Q.mover("hall.post_door", 23.2, 23.6, 38, 41.6, F1, F1 + 4.6, "tin", opens="split")
for i, x in enumerate((-7.0, 0.0, 7.0)):
    Q.mark("hall.stamper_%d" % i, x, 14, 1.1, 0)                                           # comes down on the belt from z 9, 3.2 square
Q.mark("hall.landing", 0, 4.6, 0, 0)
Q.mark("hall.sorter", 0, 34.0, 8.6, 180)
Q.mark("hall.holes", 0, 42, 0, 180, cols=16, rows=6, cell=[2.875, 2.15])                   # the wall of pigeonholes: x -23 .. 23, z 0 .. 13
Q.mark("hall.plate", -18.6, 19.3, 2.3, -120)                                               # STAMP HERE, on a post of its own beside the shutter
Q.mark("hall.post_plate", 22.7, 36.9, F1 + 2.3, 90)
Q.mark("hall.foe_a", -18, 10, 0, 200)
Q.mark("hall.foe_b", 19, 13, 0, 150)
Q.mark("hall.foe_c", 0, 30.4, 0, 180)
Q.mark("hall.foe_d", -14, 36, 0, 180)
Q.mark("hall.foe_e", 14, 35.6, 0, 180)
Q.mark("hall.jack_a", 20.6, 23.4, 0, 120)
Q.mark("hall.jack_b", -6.0, 23.4, 0, 180)
Q.mark("hall.snips", 12, 39.8, F1, 90)
Q.mark("hall.secret", 21.0, 2.8, 0, 90)
Q.zone("hall.in", -12, 12, 2.4, 11, 0, 6)
Q.zone("hall.mid", -23, 23, 17, 25, 0, 6)
Q.zone("hall.gallery", -23, 23, 32, 42, F1 - 0.4, F1 + 5)
Q.mark("respawn.hall", 0, 6, 0, 0)
Q.mark("respawn.gallery", -21, 33, F1, 0)

# --- the Moon post: a round tower lined with pigeonholes, up to the open roof ---------------------------------------------------------------------
MX, MY, MR = 47.0, 39.8, 18.0
Q.area("post", 24, 66, 21, 59, F1, 58, "night_d")
Q.box("post.passage", 24, 29.6, 38, 41.6, F1 - 1, F1, "tin")
Q.box("post.passage_n", 24, 29.6, 41.6, 42.6, F1, F1 + 5)
Q.box("post.passage_s", 24, 29.6, 37, 38, F1, F1 + 5)
Q.box("post.passage_top", 24, 29.6, 37, 42.6, F1 + 5, F1 + 5.6)
Q.drum("post.floor", MX, MY, F1 - 1, MR + 1, 1.0, "wood")
N = 26
for i in range(N):                                                                           # a round tower out of flat boards
    a = math.tau * (i + 0.5) / N
    x, y = MX + math.cos(a) * (MR + 0.5), MY + math.sin(a) * (MR + 0.5)
    w = 2 * (MR + 1.0) * math.tan(math.pi / N) + 0.05
    low = F1 + 5 if abs(a - math.pi) < 0.13 else F1
    Q.turned("post.wall_%02d" % i, x, y, low, w, 1.0, F1 + 41 - low, math.degrees(a) - 90, wall=True)
Q.box("post.jamb_n", 28.4, 30.2, 41.6, 45.2, F1, F1 + 5.6)                                       # between the passage and the round wall
Q.box("post.jamb_s", 28.4, 30.2, 34.4, 38.0, F1, F1 + 5.6)
Q.drum("post.tube", MX, MY, F1, 2.6, 41, "film")                                              # a pneumatic tube, all the way up to the Moon
Q.drum("post.base", MX, MY, F1, 3.8, 1.0, "tin")
G = F1 + 4.6                                                                                  # a gallery inside the tower
for k, (a0, a1) in enumerate(((205, 325), (35, 155))):                                        # two arcs, a gap in the east and one over the door
    n = 5
    for i in range(n):
        if (k, i) in ((0, 4), (1, 0)):                                                        # here the stairs come up
            continue
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        wide = 2 * (MR - 2.6) * math.tan(math.radians((a1 - a0) / n / 2)) + 1.0
        Q.turned("post.gallery_%d%d" % (k, i), MX + math.cos(a) * (MR - 2.0), MY + math.sin(a) * (MR - 2.0), G - 0.5, wide, 4.0, 0.5, math.degrees(a) - 90, "wood")
for k, s in (("a", -1), ("b", 1)):                                                            # they sweep up along the wall from the east
    a, yaw = math.radians(41.4 * s), -s * 48.6
    x, y = MX + math.cos(a) * 15.9, MY + math.sin(a) * 15.9
    Q.ramp("post.stairs_" + k, x - 3.8, x + 3.8, y - 1.7, y + 1.7, F1, G, "-x", "wood", yaw=yaw)
    Q.turned("post.landing_" + k, x - math.cos(math.radians(yaw)) * 4.9, y - math.sin(math.radians(yaw)) * 4.9, G - 0.5, 2.2, 3.4, 0.5, yaw, "wood")
# --- railings and furniture of the galleries (asked for by art/night_d.py)
for k, first in enumerate((0, 1)):                                                             # railings along the inner edge, one across the end next to the door
    for i in range(first, first + 4):
        a = math.radians((205, 35)[k] + 24 * (i + 0.5))
        Q.turned("post.rail_%d%d" % (k, i), MX + math.cos(a) * 14.1, MY + math.sin(a) * 14.1, G, 6.14, 0.2, 1.2, math.degrees(a) - 90, "wood")
    a, e = math.radians((217, 143)[k]), (3.67, -3.67)[k]
    Q.turned("post.rail_%d_end" % k, MX + math.cos(a) * 16.05 + math.sin(a) * e, MY + math.sin(a) * 16.05 - math.cos(a) * e, G, 0.2, 3.9, 1.2, math.degrees(a) - 90, "wood")
for k, s in (("a", -1), ("b", 1)):                                                             # and down the stairs, with a post where the two railings meet
    a, yaw = math.radians(41.4 * s), -s * 48.6
    x, y = MX + math.cos(a) * 14.3, MY + math.sin(a) * 14.3
    Q.ramp("post.stairs_rail_" + k, x - 3.8, x + 3.8, y - 0.1, y + 0.1, F1 + 1.2, G + 1.2, "-x", "wood", 1.2, yaw=yaw)
    x, y = MX + math.cos(a) * 14.04, MY + math.sin(a) * 14.04
    Q.drum("post.newel_" + k, x - math.cos(math.radians(yaw)) * 4.05, y - math.sin(math.radians(yaw)) * 4.05, G, 0.3, 1.5, "wood")
for id, a, r, w, d, h in (("armchair", 214, 16.5, 2.2, 1.9, 2.3), ("table", 223.5, 16.9, 1.3, 1.3, 1.2), ("desk", 137, 16.6, 3.2, 1.4, 1.4), ("globe", 150.5, 16.2, 1.7, 1.7, 2.4)):
    b = math.radians(a)                                                                        # what stands about up there, its front to the tube
    Q.turned("post." + id, MX + math.cos(b) * r, MY + math.sin(b) * r, G, w, d, h, a - 90, "wood")
Q.turned("post.crate_a", 38.4, 48.6, F1, 3.0, 2.6, 2.3, 30)
Q.turned("post.crate_b", 38.8, 30.6, F1, 2.6, 2.6, 1.8, -20)
Q.turned("post.crate_c", 55.6, 37.0, F1, 2.8, 2.4, 2.2, 12)
for k, a in enumerate((90, 210, 330)):                                                         # three consoles, three stamps
    r = math.radians(a)
    Q.turned("post.console_%d" % k, MX + math.cos(r) * 9.6, MY + math.sin(r) * 9.6, F1, 2.4, 1.2, 2.5, a - 90, "tin")
    Q.mark("post.plate_%d" % k, MX + math.cos(r) * 8.9, MY + math.sin(r) * 8.9, F1 + 1.9, a + 90)      # faces the tube
Q.mover("post.door", 29.0, 29.4, 38, 41.6, F1, F1 + 5, "tin", opens="up")
Q.mark("post.hatch", MX, MY, 48, 0)                                                              # the roof is open here, the Moon looks in
Q.mark("post.foe_a", 33, 47, F1, -60)
Q.mark("post.foe_b", 62, 39.8, F1, 90)
Q.mark("post.foe_c", 42, 25.6, F1, 20)
Q.mark("post.foe_d", 42, 54, F1, 160)
Q.mark("post.foe_e", 54, 25.6, G, 40)
Q.mark("post.foe_f", 54, 54, G, 140)
Q.mark("post.inspector", 58, 39.8, F1, 90)
Q.mark("post.secret", 40.6, 54.4, G, 180)
Q.zone("post.in", 32, 66, 21, 59, F1 - 0.4, F1 + 5)
Q.mark("respawn.post", 33, 39.8, F1, -90)
Q.zone("fallen", -80, 140, -100, 140, -40, -4)

SETS = {"night_a": (P, ("dock", "alley", "street")), "night_b": (P, ("house", "roof", "plaza")), "night_c": (Q, ("chute", "hall")), "night_d": (Q, ("post",))}


def belongs(set_):
    """The solids and movers one art module has to dress: {id: definition}."""
    plan, areas = SETS[set_]
    return {k: v for k, v in list(plan.solids.items()) + list(plan.movers.items()) if k.split(".")[0] in areas}


def draw(p, path, k=9.0):
    """The plan from above: floors dark, walls blue, what one can stand on or hide behind in kraft, marks pink, zones green, movers cyan."""
    from PIL import Image, ImageDraw, ImageFont
    xs = [v for a in p.areas.values() for v in (a["from"][0], a["to"][0])]
    ys = [v for a in p.areas.values() for v in (a["from"][1], a["to"][1])]
    x0, x1, y0, y1 = min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3
    im = Image.new("RGB", (int((x1 - x0) * k), int((y1 - y0) * k)), "#14142a")
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(os.path.join(OUT, "..", "fonts", "BarlowCondensed-SemiBold.ttf"), int(1.5 * k))

    def T(x, y):
        return (x - x0) * k, (y1 - y) * k

    def corners(s):
        w, dd, _ = s["size"]
        a = math.radians(s["yaw"])
        cx, cy, _ = s["at"]
        return [T(cx + u * w / 2 * math.cos(a) - v * dd / 2 * math.sin(a), cy + u * w / 2 * math.sin(a) + v * dd / 2 * math.cos(a)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for id, s in sorted(p.solids.items(), key=lambda q: q[1]["at"][2] + q[1]["size"][2] / 2):
        top, low = s["at"][2] + s["size"][2] / 2, s["at"][2] - s["size"][2] / 2
        if low > 9.5:
            continue
        c = "#3a3a63" if any(q in id for q in ("floor", "road", "walk")) else ("#8a6a3c" if s.get("up") else ("#c49c56" if top < 8 else "#5b5f8e"))
        if s.get("round"):
            r = s["size"][0] / 2
            d.ellipse((*T(s["at"][0] - r, s["at"][1] + r), *T(s["at"][0] + r, s["at"][1] - r)), fill=c, outline="#000")
        else:
            d.polygon(corners(s), fill=c, outline="#000")
    for s in p.movers.values():
        d.polygon(corners(s), outline="#19e3ff")
    for id, z in p.zones.items():
        if id != "fallen":
            d.rectangle((*T(z["from"][0], z["to"][1]), *T(z["to"][0], z["from"][1])), outline="#2f7b4f")
    for id, m in p.marks.items():
        x, y = T(m["at"][0], m["at"][1])
        a = math.radians(m["yaw"])
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill="#ff2f8e")
        d.line((x, y, x - math.sin(a) * 12, y - math.cos(a) * 12), fill="#ff2f8e", width=2)
        d.text((x + 4, y - 6), id.split(".")[-1], fill="#ffd9ec", font=font)
    im.save(path)


if __name__ == "__main__":
    import sys
    os.makedirs(OUT, exist_ok=True)
    if "--draw" in sys.argv:
        draw({"one": P, "two": Q}[sys.argv[2]], sys.argv[3])
        sys.exit()
    for p in (P, Q):
        with open(os.path.join(OUT, "plan_%s.json" % p.name), "w") as f:
            json.dump(p.dump(), f, separators=(",", ":"))
        print("plan %s: %d solids, %d movers, %d marks, %d zones" % (p.name, len(p.solids), len(p.movers), len(p.marks), len(p.zones)))
