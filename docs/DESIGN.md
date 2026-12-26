# PAR AVION: design

*A child folds a letter to the Moon into a paper plane and throws it out of the window. You are the letter.*

This file holds the decisions. Code comments refer back to it. How to build a district is in `DISTRICTS.md`, the game of luck
is in `FORTUNES.md`.

## 1. The idea in one breath

You throw a paper plane with a real flick of the mouse. It flies on honest aerodynamics, lands, gets its distance on a lit
sign, hops along the map, and the next throw starts where it came to rest. Every third throw the workshop opens. Six
districts of a gigantic neon city made of cardboard and scrap stand between the window with the yellow curtains and the Moon.
The Moon hangs on a chain in every sky, and it gets bigger.

## 2. Look: a city of scraps

| Rule | Why |
|---|---|
| Everything is **made of rubbish by somebody with scissors, tape and love**: corrugated board, wood, denim, tin, cellophane, buttons | One idea that never needs explaining, and a new material for every district |
| **Massive against tiny**: towers of 60 to 250 m, a letter of 2.2 m | The way is long, so every metre counts |
| Storeys are **things that became architecture**: a cassette, a sardine tin, a washing machine, a gear train | Read in half a second, smiled at for longer |
| **One strong lamp from the upper left, neon in every seam** | Theatre: the light says where the front is and what is hollow |
| The city **builds itself ahead of the letter**: storeys drop, trees pop up, tubes stutter on | Anticipation at the edge of the screen, where the eye already is |
| **Residents look at you.** Eyes follow the letter, giants do their job and look up | Somebody lives here, and they care |
| **White cut-out rim = you can fly into it.** Scenery never has one | The eye finds what matters at any speed |
| The trail is the **airmail border** (red, white, blue) | The player draws the brand mark, live |
| The sky is a painted cloth | And one can find out what it hangs from |

### Colour is function

| Colour | Hex | Means | Never used for |
|---|---|---|---|
| Vermilion | `#E8392E` | the main action: throw, buy, go | decoration in the interface |
| Cobalt | `#1F5FBF` | information, navigation, progress, "not now" | actions |
| Foil gold | `#F6B71E` | money, only money | anything else |
| Mint | `#1FC7A6` | wind and lift: "this carries you" | anything else |
| Violet | `#8B4FE0` | secrets, rarity and chance | anything else |
| Paper, ink | `#FBFAF5`, `#1B2A49` | surface, text | |

### Type

Shrikhand for names and numbers, Barlow Condensed for labels, Gochi Hand for everything the child wrote and for hints.

### The interface is stage scenery

Signs and boards come down on chains and swing out. Standees rise from below on sticks. Flaps of a box shut between scenes.
Buttons are layers of corrugated board that are pressed flat. Quit shuts the box and tapes it up; a browser cannot be left from
inside, so there it stays shut and quiet until somebody clicks it. Nothing fades in from nowhere. In flight there are only the
distance, the progress rail, the purse and what is running at the moment.

## 3. The loop and its timing

`READY -> FLIGHT -> LANDED (sign, receipt) -> MAP -> READY`, and after every third throw `MAP -> WORKSHOP -> READY`.

* From landing to the next possible throw: a few seconds untouched, about one for somebody who clicks.
* Every celebration can be hurried with a click or a key once its first beat has landed.
* The first upgrade is affordable at the first visit to the workshop, even after weak throws.
* A gate gives a district its ending: slow motion, a loop by itself, a postmark across the whole screen, a medal for few
  throws (Standard, First Class, Express), then the next page of the map lights up.

### The throw

Take the letter and it is in your hand: it follows the mouse anywhere on the street, with a weight of its own. It lags a
little, swings through when the hand stops, turns its nose into its own movement, bends its wings. Letting go hands over
exactly what the hand gave it: same place, same direction, same speed on the screen, which then settles into the speed the
arm can really throw (the Throwing Arm upgrade makes the arm stronger). The hand is measured in *screen heights per second*,
so every monitor plays the same. A hand that is not moving only puts the letter down again: there is no slingshot, no pull
to build up, no line to aim along. A quick throw close to the best angle for this plane is a **crisp throw**: faster, and
worth extra coins. The first coins lie along it.

## 4. Flight physics (`scripts/flight/flight_model.gd`)

A rigid body in the side view, 240 steps a second, drawn in between.

* Lift with a real stall: attached flow up to the critical angle, separated flow beyond it, and a separation state with lag and
  hysteresis, so the nose has to come down before the air takes hold again.
* Drag `CD0 + K CL²` plus separation. Close to the ground `K` shrinks: skimming pays.
* Pitch: stability about a trim angle, damping, elevator, a nose that drops in the stall. Trim relaxes with speed because paper
  bends, which keeps hard throws from looping by themselves.
* Everything that helps or hurts is **wind or thrust**, never a teleport (except the hole punch, which says so).
* Flight Controls is one stamp that switches steering on. W and S move flaps: they turn the nose and bend the wing at the same
  moment, so the path follows the nose, smoothly, from the first instant after the hand has let go. A flares (brake), D tucks
  (fast, little lift).
* A stall is nobody's button and no event on the screen. Whoever holds the nose up trades speed for height until there is no
  speed left; the paper starts to tremble, the wind goes quiet, the nose drops, and it flies again once it is fast enough.

### What else has weight

* **Vehicles** (`scripts/world/rig.gd`, [VEHICLES.md](VEHICLES.md)): axles follow the street, bodies sit on springs between
  them, wheels turn exactly as far as they roll, loads and drivers feel every hill and every braking. Drivers keep their
  distance, crawl up hills, brake for a landing next to them, are rocked by the wind the letter surfs on, and queue at the gate.
* **The 4:15** runs on its own track a step behind the letter, so it never hides it. The engine pulls, every hill pulls too, and
  each wagon leans with its two axles. Its roofs are the only moving ground a letter can land on (`FlightSession.roof`).
* **Cranes** that follow the letter fly along the way it took, but above every hill and every roof.
* **The pavement** (`scripts/world/pavement.gd`): trees and lamps are stems that bend in the letter's wind and swing back, boxes
  rock on their edges and hop when it lands next to them, buoys nod. Lorries and the gusts that run along the street do it too.
  Only what somebody pushed is worked out; the shape is bent in the shader (`nudge`).
* **Power-ups** hang on springs: whoever shoots past pulls them along for a moment.
* **The sea** (`FlightSession._splash`): nobody lands on water. In the harbour a letter goes in with a crown of cellophane, dives as
  deep as it was fast, comes up again because paper floats, and rocks on the waves until the next throw.
* `tests/clip.gd` measures for a whole district what sinks into the street, stands in a lane or hides the letter.

## 5. Districts

| # | District | Made of | Length | Its own air and power-ups | Who lives there |
|---|---|---|---|---|---|
| 1 | Boxtown | shipping boxes | 1.2 km | gusts to surf, cotton puffs, pinwheels | the Stacker, cranes, conveyor belts, a traffic robot with something under its hat |
| 2 | Mixtape Mile | cassettes, vinyl, speakers | 3.4 km | updrafts, twisters, firecrackers, kites, the Snapper | the DJ, dancing speakers, the 4:15 tape train, a Ferris wheel |
| 3 | Night Market | tin cans, takeaway cups | 5.6 km | steam vents, headlines, magnets | Lucky, the cat on the awning, a lantern fish, an octopus in a hat |
| 4 | Cellophane Harbour | cellophane, bubble wrap | 9 km | great waves, lanterns, crane flocks, rain | bottle whales, a crab with table tennis bats, jellyfish, a stranded ship |
| 5 | The Clockworks | gears, springs, typewriters | 12.5 km | jet streams, lightning ink, wind-up gears | the Foreman, an organ, a typewriter, a clock tower with your time |
| 6 | Skyhook | tin foil, circuit boards | 17 km | little gravity, planets that pull, comets, hole punches | a puppet, the lamplighter, a star factory, a very small planet with a rose |

Then **Beyond the Map**: endless, stitched from all six. The light moves from evening to deep night along every district.
Any district reached can be flown again from the map.

## 6. Upgrades: stamps

1: Throwing Arm, Crisp Creases, Flight Controls (WASD), Foil Coins, Wax Belly. 2: Rubber Band (Space), Paperclip Magnet, Bone
Folder, Eraser Nose. 3: Front Page (streaks), Wide Wings, Wind Catcher. 4: Crane Escort, Golden Ink. 5: Match Rocket (Shift),
Gyroscope. 6: Star Sail, Comet Tail.

The number under every stamp ("17 m/s -> 19 m/s") is worked out from the plane as it would really be. The plane in the wind
tunnel shows what the stamp under the mouse does before it is bought. What comes next hangs on the board as a dark shape.

## 7. Secrets

* **Golden cranes**: three a district. **Scraps of the second page**: two a district. With all twelve the Moon answers.
* **Items**: fifteen, each found by doing something curious, each changes how you fly. Room for one at first, for three later.
* **Papers**: sixteen planes, some of them behave.
* **Stamps**: 56 in the album, 29 of them show nothing but a hint.
* The Moon on the title screen only pretends to sleep. What happens then is a game of its own: [the night shift](NIGHT.md).
* The title has eight letters, which is an octave. Throwing left is an idea. The calendar and the clock matter a little.
  Residents who sleep wake up for people who fly past them twice.
* The sky is a cloth pegged to a beam, 175 m up. Behind it there is a loft with lamps, spare stars, a watering can and somebody
  who is not amused.

Madame Crease gives honest hints for many of these.

## 8. Pacing, measured with simulated players (`tests/_econ.gd`, `tests/test_economy.gd`)

| Moment | Target | Measured |
|---|---|---|
| First stamp | workshop visit 1, for every skill | visit 1 |
| Flight Controls | visit 2 for an average player | visits 1 to 4, depending on what is bought first |
| Bought per visit | 1 to 2, never two dry visits in a row | holds |
| All six districts | an evening | 34 to 57 throws, 70 to 90 minutes, without looking for a single secret |

## 9. Budgets

* About 250 draw calls and 700,000 triangles a frame at most; measured 90 to 190 calls, up to 400,000 triangles, 3 to 6 ms of processor time.
* No shadow maps: light is baked in Blender (Cycles) into two atlases per set, one for lamp, sky and street glow, one for neon,
  and coloured live. So the evening can move on, music can play the tubes and somebody can bump into the lamp.
* The lamp's beams hang in the dust between the rows of towers (`shaft.gdshader`). They take the colour of each district's
  air, fall the way the baked light falls, leave the Moon alone and go out when the lamp does.
* Browser version: every file under 32 MiB, the first district in the first parcel, the others fetched while you play.
