# Building a district

PAR AVION is a side-view game: a child's letter to the Moon, folded into a paper plane, is thrown through a
gigantic neon city made of cardboard and scrap. The plane is a real paper plane, 2.2 m long in game units. The
city is **massive**: towers are 60 to 250 m tall and a district is 1.2 to 17 km long. Every district is a different
kind of rubbish that somebody with scissors, tape and love turned into architecture.

Boxtown (`art/boxtown.py`, `art/boxtown_x.py`, `game/scripts/world/districts/boxtown.gd`) is the finished example.
Read it first, together with `art/kit.py` (the modelling kit) and `art/parts.py` (ready-made parts).

## What it has to look like

The client's reference pictures are the law: handmade LittleBigPlanet-like sets, dark and theatrical, one strong lamp
from the upper left, real materials. Copy the *craft*, never the characters: everything here is our own.

* **Real board.** Kraft is olive-ochre, not orange, not beige. Cut edges show double-wall corrugation: pale waves over
  near-black cells (`Piece.slab`, `ledge`, edges of `sheet`). Boards meet with dark gaps and thin bright bevels.
  Diamond tape patches, stencil prints, wood with flecks, denim with pale stitches, tartan, knit, buttons, felt.
* **Hardware.** Hex bolts, bottle caps, chains, lolly sticks, clips holding neon tubes. Things are *fixed on*.
* **Neon is light, not paint.** Tubes stand 0.2 to 0.4 m off the board and colour it (the bake does that for you).
  Two or three neon colours per district, repeated. Leave dark board around them, otherwise nothing glows.
* **Scale by detail.** A storey is 10 to 18 m high and full of small human signs: windows, a balcony, washing,
  a lamp, a plant. That is what makes a cassette read as a *building* and not as a cassette.
* **Read in half a second.** Every storey is one idea with one silhouette ("a boombox", "a stack of noodle cups").
  Different silhouettes from storey to storey: overhangs, holes you see the sky through, tilted things, round things.
* **Depth.** Front board, holes with something behind them, side walls, a ledge on top. The camera looks along -Z with
  perspective, so towers right and left of the middle show their sides. Everything needs a closed front, sides and top.
  Backs are never seen.
* **Calm next to busy.** Each storey needs one quiet area of plain board. Detail for detail's sake is clutter.
* **Values.** Boards mid-tone, openings near black, one bright focal point. Coins (gold), power-ups (white sticker rim,
  red / mint / violet) and the white plane fly in front of all this, so: no pure white areas bigger than 3 m, no gold
  discs, no white outlines around scenery.
* **Surprise.** Two or three storeys per district should make somebody smile. Faces and eyes on at most two of them;
  `Piece.eye` follows the plane by itself.
* **Text** only from the decal sheet (`art/decals.json`, pictures in `tools/make_decals.py`) or `Piece.text` /
  `Piece.neon_text` with fonts in `art/fonts`. Never a real brand, person or existing character.

## The two Blender sets

Blender units are metres. The audience looks from **-Y**, X is right, Z is up. A front face lies at y = 0, depth goes to
+Y, things that stick out towards the audience go to y = -4 at most. Every prop stands on z = 0 and is centred on x = 0.

### `art/<id>.py`: the district set (24 to 30 props, at most about 60,000 triangles together)

`PROPS = [(name, function, light weight), ...]`, `AIRBORNE = (names that never touch the ground: decks, bridges, flyers)`,
`NEON_POWER = 20.0`. Names start with a two-letter prefix of your own, functions return a `Piece`.

| What | How many | Size | Notes |
|---|---|---|---|
| `xx_deck_a`, `_b`, `_c` | 3 | exactly 24 m long | The street and what holds it up: build them with `parts.deck(...)` and your own colours, or your own version of it with the same outside dimensions: street surface z = 0, front edge y = -3, back edge y = 34, both ends open so that the lengths join. Ends in `cut_x(3.0)`, because the street follows hills. |
| ground floors | 2 to 3 | 16 to 24 m wide, 10 to 16 m high, 7 to 10 m deep | doors, shop windows, awnings: the human scale |
| storeys | 9 to 11 | 14 to 24 m wide, 9 to 18 m high, 7 to 10 m deep | flat top (usually `ledge`), anything can stand on them |
| crowns | 4 to 6 | up to 26 m wide, up to 24 m high | the skyline: signs, dishes, tanks, antennas, open tops |
| street things | 6 to 8 | 2 to 8 m high, at most 2.5 m deep | lamps, trees, stalls, signs. They pop up along the street behind the flight path |
| movers | 3 to 5 | 2 to 8 m long, looking right | street traffic and flyers. Anything that spins is a prop of its own |

Storeys are stacked in any order by the game, so each has to look right on top of and below every other.
Weights are the light-map resolution, 1.0 is normal, 1.3 for small things seen close, 0.7 for big plain ones.

### `art/<id>_x.py`: set pieces (12 to 20 pieces, at most about 45,000 triangles)

One of a kind: the gate, the colossus, the things with a part in the game. Anything that moves is split at its joints,
each part modelled with the joint at the origin. `PROPS`, `AIRBORNE`, `NEON_POWER` as above.

* **The gate** (end of the district, see `make_gate` in boxtown.gd): 50 to 75 m long, 40 to 55 m high, mouth on the left
  at x = 0, open towards the audience, so the plane is seen flying into it at y = 1 to 45 m. Its near edge is a second
  piece. It has to feel like an arrival.
* **The colossus**: one enormous resident, 45 to 80 m tall, standing at z = -27 behind the flight path, looking at the
  plane, doing a job, made of the district's materials, jointed (head, two-bone arms). It is the poster of the district.

## `game/scripts/world/districts/<id>.gd`

`extends District`. `look()` returns the rules (copy the shape of Boxtown's): the set name, `pops`, `movers`, `lanes`
(deck, props, three rows of towers), `marks` (scenery of which there is only one, with positions along the whole length),
`traffic`, `zones` (light at the start, the middle and the end of the district: an evening that moves on).
`clear()` keeps towers away from set pieces. Then `make_<kind>` and `play_<kind>` for each resident.

Names to avoid: Godot's importer silently swallows meshes whose names end in `_wheel`, `_col`, `_rigid`, `_vehicle`, `_occ`,
`_navmesh`, `_loop` and the like. `tools/check_props.py` does not notice, the piece is simply missing in the game.
`"airy": [names]` in `look()` lists storeys one can see the sky through: the far towers do without them. Speeds of traffic must
be above zero.

Depth: flight path z = 0, street props z about -5.6, road z -8 to -14, first towers z = -24, then -78, then -190.
Game (x, y, z) = Blender (x, z, -y). The plane usually flies between y = 0 and 60 m, sometimes up to 160 m.
`Stage.now` is the clock for movement. `stage.beat` = (kick, snare, hats, position in the bar) follows the music.

## Working

```bash
# types, triangles, crashes (seconds)
blender -b --factory-startup -P tools/build_check.py -- <id> [names...]
# clay preview with neon, all props in rows
W=1500 ROW=150 tools/heavy.sh blender -b --factory-startup -P art/preview.py -- <id> out.png 6 [names...]
# draft light, then in the engine
tools/heavy.sh blender -b --factory-startup -P art/bake.py -- <id> 1024 6 && python3 art/finish_light.py <id>
python3 tools/imports.py && tools/heavy.sh godot --headless --path game --import
# pictures of the district: x, y, distance[, tilt]   (48 = throw view, 60 to 130 = in flight)
LIMIT=60 tools/heavy.sh tools/shot.sh /path/out <world index> 60,10,48,0.03 400,22,90 ...
```

* `tools/heavy.sh` runs one heavy job at a time on this machine (4 cores, no GPU, shared). Always use it for Blender
  renders, bakes and Godot. Keep each job under two minutes: few samples, only the props you are working on.
* Look at every picture you make, next to the reference pictures and Boxtown, and fix what is not as good. Three full
  rounds at least. Typical faults: everything the same size; flat fronts without depth; no dark openings; too many
  colours; neon on bright board; parts floating or sticking through; storeys that do not read from 90 m away;
  text cut off or mirrored; z-fighting (keep 0.03 m between layers).
* Do not change shared files (`kit.py`, `parts.py`, `bake.py`, `items.py`, shaders, other scripts). Helpers of your own go
  into your own files. If something shared is broken, say so in your report.
* Do not commit or push.
