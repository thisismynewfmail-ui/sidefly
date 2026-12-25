# Vehicles

Everything that drives, rolls or floats through the city is a **rig**: a body, its wheels and its loose parts, put together
by the game and moved by the road (`game/scripts/world/rig.gd`, `fleet.gd`, `traffic.gd`). Axles follow the street, the body
sits on springs between them, wheels turn exactly as far as they travel, and whatever is loose (heads, aerials, loads,
lanterns) feels every hill, every braking and every gust.

All six districts have a fleet, `art/<id>_v.py`. Read one of them together with `art/wheels.py`, the garage kit
(lathe, pressed bodies, tyres, lamps with beams, springs, drivers).

## What a good one looks like

* **One idea, told by the silhouette.** "A walkman with a licence", "a boombox that got a job". Readable from 60 m away,
  funny up close. Never a box with circles under it. Every vehicle of a district has another outline, another size, another
  colour. They have to stand out from the street behind them: look at pictures of the district first.
* **Built like a real contraption.** Chassis, axles, mudguards, bumpers, lamps, exhaust, doors with gaps, a seat, a steering
  wheel, somebody driving. Things are bolted on. Scrap of the district everywhere: nothing smooth and plain larger than a
  metre and a half.
* **Volume.** `pillow()` gives soft shoulders that catch the lamp from the upper left; layers in front of layers; windows
  are holes with a dark inside and a driver behind them, not stickers.
* **Life.** At least four loose parts on every vehicle: a driver who bobs, an aerial that whips, a load on springs, a
  lantern that swings, a reel that turns, steam. Each of them moved by the physics, not by a fixed cycle, where that is possible.
* **Real materials** (CARD, EDGE, WOOD, TIN, KNIT, DENIM, FOIL, PLASTIC, CORK, NEWS …), prints from `art/decals.json`, one or
  two neon lines, headlamps with a beam. Characters are our own: no Sackboy, no brands.

## Pieces (`art/<id>_v.py`)

* A body stands on the road at z = 0, x = 0 is the middle between the axles, its flank is at y = 0, depth goes to +y
  (2.4 to 2.8 m; nothing further out than y = -0.45 towards the audience, nothing deeper than y = 3.0).
* It is built the way it drives. Near lane: to the **right**. Far lane: to the **left**. Nothing is mirrored by the game.
* A wheel has its hub at the origin and its outer face at y = -w / 2. Give it something that shows it turning.
* Every other loose part has its joint at the origin, in the position it has at rest.
* Size: 3.5 to 12 m long, 2.5 to 7 m high. Wheels 0.6 to 1.1 m radius. The street has hills with a radius of 25 m: keep
  0.45 m of air under the floor, no more than 1.9 m of car beyond an axle, no more than 6 m between two axles (put another
  axle in the middle, or make it a train of two).
* Triangles: up to about 6,000 for a body, 900 for a wheel, 800 for a loose part, 45,000 for the whole set. Every kind of
  piece is a draw call: share wheels, drivers, aerials between vehicles.
* `PROPS = [(name, function, light weight), …]`, `AIRBORNE` = everything that is not a body, `NEON_POWER = 14.0`.
  Names start with a two-letter prefix of your own; none may contain `_deck` (the light baker takes that for a piece of street) or end in `_wheel`, `_col`, `_rigid`, `_vehicle`, `_occ`, `_loop`.

## `RIGS`: how it belongs together

```python
RIGS = {
    "coupe": dict(body="mv_coupe", nose=4.35, tail=-4.6, high=3.1,       # from the middle to its ends; height of the roof
                  axles=[(-2.38, 0.86), (2.38, 0.86)],                   # x, radius; a list, left to right
                  wheels="mv_w_reel",                                    # or one name per axle, "" for none
                  track=(0.12, 2.25),                                    # y of the near and of the far wheels
                  hz=1.9, damp=0.24, cg=0.9,                             # spring, share of critical damping, height of its weight
                  pull=4.2, top=1.12,                                    # engine in m/s², speed compared to the lane
                  puff=(-4.6, 0.7, 0.8), chimney=False,                  # where smoke comes out
                  belly=0.45, belly_nose=0.5, belly_tail=0.5,            # air under the floor, under the chin, under the tail
                  parts=[(piece, (x, y, z) of the joint, how, {…}), …]),
}
```

How a loose part moves: `fix`, `spin` (gear turns per metre, idle turns per second), `bob` (a weight on a spring: hz, damp, far,
lean, nod), `whip` (a rod: hz, damp, len, dir in degrees, wind), `hang` (a pendulum: len, damp, wind), `beat` (jumps with the
music: by, grow, on), `wag` (amp, hz, phase, mid), `rod` (coupling rod: rr, phase, axle), `coil` (a spring between body and
axle: axle, long), `brake` (lamp), `beacon` (hz), `peep` (looks out when the letter comes near: up, off). They are explained at
the top of `rig.gd`. On rails: `rails=True` (they hold the wheels down as well, so nothing takes off over a crest). Water: `floats=True`, no wheels, the axles are the two points it floats on, hz around 0.5, damp 0.35.

## Lanes (`look()` in `game/scripts/world/districts/<id>.gd`)

```gdscript
"road": [
	{"z": -7.9, "dir": 1, "speed": [11.0, 14.0], "n": 5, "mix": {"coupe": 2, "van": 1}},
	{"z": -12.7, "dir": -1, "speed": [8.0, 11.0], "n": 4, "mix": {"taxi": 2, "limo": 1}},
],
```

z is the plane of the flanks. The street runs from z = -5 to -17.5, its middle line is at -11. `n` is what a usual view shows.
`"loco+wagon+wagon"` in a mix is a train with one driver. `"gap"` is the distance they keep. `"water": true` is a lane for boats.
`"air": true, "y": 14.0, "spread": 26.0, "bob": 0.8` is a lane for flyers: rigs with `floats=True` and no wheels, whose two "axles" are
carried by a road that is not there; they lean into their flight, and what hangs below them swings.
A lane has a `stop` (metres, normally infinite): the road ends there, everybody queues up in front of it.

## Working

```bash
# the whole fleet in clay, assembled (15 to 25 s; W small and 8 samples are enough for a first look)
W=1500 ROW=26 tools/heavy.sh blender -b --factory-startup -P art/garage.py -- <id>_v /abs/out.png 10 [rigs…]
# only the numbers in RIGS changed (2 s)
blender -b --factory-startup -P tools/rigs.py -- <id>
# light, export (about a minute), then let Godot see it
tools/heavy.sh blender -b --factory-startup -P art/bake.py -- <id>_v 1024 6 && python3 art/finish_light.py <id>_v
python3 tools/imports.py && tools/heavy.sh godot --headless --path game --import
# pictures of the real street: world, x,height,distance, seconds of driving, pictures, seconds between them
SCRIPT=tests/road_shot.gd SIZE=1600x900 LIMIT=100 FRONT=1 LANE=0 CAR=1 tools/heavy.sh tools/shot.sh /abs/out <world> 640,6,28 3 2 0.8
# physics: wheels on the road, floors off it, distances
tools/test.sh rig
# is anything inside out or open, so that one looks through it? (20 s; windows may stay open on both sides)
blender -b --factory-startup -P tools/open_faces.py -- <id>_v
# what sinks into the street, stands in a lane or hides the letter, for a whole district
godot --headless --path game -s tests/clip.gd -- <world>
```

`LANE` follows a vehicle of that lane, `CAR` says which one; without LANE the camera stands still. `FRONT=1` leaves out trees and
lamps, and there are no set pieces in these pictures. The final light is baked with `2048 12`.

Learned on the way: flyers need a weight below their axles (`cg` below 0), or they lean the wrong way. `track` belongs to the whole
rig, not to an axle. The usual `wind` of `hang` suits cloth; a bell or a crate wants about 0.03.
