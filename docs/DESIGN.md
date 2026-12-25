# PAR AVION: design bible

*A child folds a letter to the Moon into a paper plane and throws it out of the window.
You are the letter.*

This file is the single source of truth for decisions. Code comments refer back to it.

---

## 1. The idea in one breath

You throw a paper plane with a real flick of the mouse. It flies on honest aerodynamics, lands,
gets postmarked with its distance, and the next throw starts where it came to rest. Three throws
make a **round**; after each round you spend what you earned. Six worlds, each folded from a
different kind of paper, stand between the window with the yellow curtain and the Moon. The Moon
is always visible in the sky, and it gets bigger.

## 2. Look: "pop-up airmail"

| Rule | Why |
|---|---|
| Every world is a **different paper**: ruled notebook, corrugated card, newsprint, washi, blueprint, star chart | Novelty per world without a new visual language each time |
| The world is a **pop-up book**: props hinge up off the page as you approach, with a paper spring | Anticipation at the leading edge of the screen, where the eye already is |
| Torn hills show a **white paper core** along the tear | Signature silhouette, separates layers without outlines |
| **White cut-out rim = you can interact with it** (plane, coins, powerups). Scenery never has a rim | Visual hierarchy: the eye finds what matters at any speed |
| The plane's trail is the **airmail border** (red / white / blue parallelograms) | The brand mark is drawn by the player, live |
| Help text is in the **child's handwriting**; system text is in postal condensed caps | Two voices, never confused |

### Colour is function
| Colour | Hex | Means | Never used for |
|---|---|---|---|
| Vermilion | `#E8392E` | the main action (throw, buy, go) | decoration in UI |
| Cobalt | `#1F5FBF` | information, navigation, progress | actions |
| Foil gold | `#F6B71E` | money, only money | anything else |
| Mint | `#1FC7A6` | wind and lift: "this carries you" | anything else |
| Violet | `#8B4FE0` | secrets and rare finds | anything else |
| Paper / Ink | `#FBFAF5` / `#1B2A49` | surface / text | |

### Type
Shrikhand (display and numbers), Barlow Condensed (labels, buttons), Gochi Hand (help, letter).

## 3. Core loop and timing

`AIM -> FLIGHT -> LANDED (postmark) -> MAP -> AIM`, and after every third throw `MAP -> SHOP -> AIM`.

* Landing to next possible throw: under 5 s untouched, about 1 s if the player clicks through.
* Every celebration can be skipped with a click or key after its first beat has landed.
* First upgrade is affordable at the first shop visit, even after weak throws.

### Throw
Grab the plane, drag, let go while moving. Release velocity over the last 90 ms sets power and
angle. Hand speed is measured in *screen heights per second* so every monitor plays the same.
If you let go while holding still after pulling back, it works as a slingshot at reduced power,
so nobody ever gets a dud. A printed **protractor** shows angle and the sweet spot; releasing inside it
at 90 %+ power is a **Crisp throw** (bonus speed and coins).

## 4. Flight physics (scripts/flight/flight_model.gd)

Longitudinal rigid-body model, fixed 240 Hz step, render-interpolated.

* Lift slope with stall: attached flow up to the critical angle, then separated flat-plate flow,
  blended by a separation state with lag and hysteresis (you must lower the nose to re-attach).
* Drag polar `CD0 + K CL^2` plus separation drag. Ground effect reduces `K` near the surface.
* Pitch: static stability about a trim angle, pitch damping, elevator, nose-down break in the stall.
  Trim relaxes with speed (paper flexes), which keeps hard throws from looping themselves.
* Everything that helps or hurts you is **wind or thrust**, never a teleport: gusts, thermals, vents,
  jet streams and waves are velocity fields the wing actually feels.
* W/S pitch, A flare (air brake), D tuck (fast and low lift). Pull too hard for too long and it stalls.

## 5. Worlds

| # | World | Paper | Time | Length | New air | Set pieces |
|---|---|---|---|---|---|---|
| 1 | Ruled Meadow | notebook, construction paper | morning | 1.2 km | gusts, dandelions, pinwheels | windmills, kites, scarecrow, balloon |
| 2 | Cardboard Canyon | corrugated card, kraft, tape | late sun | 2.4 km | thermals, dust devils, firecrackers | matchbox train, arches, mesas |
| 3 | Newsprint City | newspaper, cellophane | night | 4 km | steam vents, headlines, magnets | live headlines about you, blimp, tram |
| 4 | Washi Sea | patterned washi | dawn | 6 km | great waves, lanterns, cranes | whale, torii, lighthouse |
| 5 | Blueprint Heights | cyanotype | storm | 8 km | jet streams, lightning ink | machines that draw themselves, real-time clock tower |
| 6 | Midnight Atlas | black card, foil | space | 10 km | low gravity, comets, hole punches | constellations, planets, the Moon |

Then **Beyond the Map**: endless, shuffled paper.

Each world is split into zones that shift palette, props and light, so the scenery keeps changing.
Finishing a world in few throws earns a postal class (Standard, First Class, Express). Any finished
world can be replayed from the map.

## 6. Upgrades (stamps)

World 1: Throwing Arm, Crisp Creases, Flight Controls (WASD), Foil Coins, Wax Belly.
World 2: Rubber Band (Space), Paperclip Magnet, Eraser Nose.
World 3: Front Page (streaks), Wide Wings, Wind Catcher.
World 4: Crane Escort, Golden Ink.
World 5: Match Rocket (hold), Gyroscope.
World 6: Star Sail, Comet Tail.

Prices come from `tools`-driven simulated players, not guesses (see section 9).

## 7. Secrets

* **Golden cranes**: three per world.
* **Letter pieces**: two per world; together they are the child's letter. All of them: the Moon writes back.
* **Charms**: twelve special items with real effects, found by doing curious things.
* **Papers**: plane skins, several with behaviour (sheet music plays a tune through the coins).
* The title has eight letters, which is an octave. They are playable.
* Album stamps for odd distances, odd landings, odd ideas. Throwing left is an idea.
* The calendar and the clock matter a little.

## 8. Screens
Title (pop-up book on the child's desk), HUD (distance, coins, throws left, progress line: nothing else),
postmark + receipt, accordion map that unfolds a panel per world, stamp-book shop with live plane,
help cards, logbook, settings.

## 9. Pacing targets (checked by bots)
| Moment | Target |
|---|---|
| First upgrade | shop visit 1 (3 throws), all skill levels |
| WASD | shop visit 2 for an average player |
| Purchases per shop visit | about 1 to 2, never two dry visits in a row |
| World 1 | 9 to 14 throws |
| Later worlds | 12 to 20 throws each |

## 10. Budgets
Web build must publish as files under 32 MiB each: `.pck` stays under 30 MiB.
Under about 250 draw calls and 200k triangles a frame. No real-time shadow maps in the world: light is
baked in Blender (Cycles) into one light atlas per world.
