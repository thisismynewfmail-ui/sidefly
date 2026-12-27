# The night shift

*Point at the Moon on the title screen: it only pretended to sleep. Click it, it comes closer, the box closes around you, and you wake up
in a parcel on a loading dock.*

| | |
|---|---|
| ![Loading Street at night: a noodle bowl, a sock shop, a lorry that is somebody's living room, and the Moon over the Dead Letter Office](pictures/night_street.webp) | ![A birthday party nobody came to, until now](pictures/night_party.webp) |
| ![The Inspector steps over the plaza](pictures/night_plaza.webp) | ![The Sorter has eight arms and all night](pictures/night_hall.webp) |
| ![The Moon post: nothing is lost, it is only on its way](pictures/night_tower.webp) | ![Eleven thousand letters](pictures/night_letters.webp) |

A short first-person shooter hidden behind the Moon, set in Boxtown, at street level, in the same city one otherwise only flies past.
Short and sweet: about five minutes, two stages, four kinds of enemies, three weapons. A new thing every twenty seconds, nothing twice, and it
ends while one still wants more.

## 1. The idea

Letters that cannot be delivered end up in the Dead Letter Office. They have been lying there for years, and they have turned
bitter. Tonight they are loose in Loading Street. The night post needs hands, so the Moon has sent for somebody: you. You carry an
office stapler, somebody's unused party poppers and the big rubber stamp that says RETURN TO SENDER, and you bring all those letters
where they always wanted to go: up the pneumatic tube, to the Moon.

You are a postman of articulated wood, like an artist's hand model: blue denim cuffs with an airmail stripe, brass buttons, a knitted
wrist warmer. You only ever see your hands.

Tone: a slapstick puppet theatre at night. Menacing for a moment, then funny, a little sad at the end. No blood, no people: paper,
staples, confetti. Whoever is beaten unfolds.

## 2. Rules for everything that is built

1. **Same world.** Everything is made of rubbish by somebody with scissors, tape and love: corrugated board, wood, tin, denim, tartan,
   cellophane, buttons, bottle caps, pencils, drinking straws. Storeys and machines are things that became architecture. `DESIGN.md`, section 2.
2. **You stand right next to it.** From across a street a wall may be a board with a print. From two metres it needs an edge that shows
   its flutes, a seam, tape with zigzag ends, a dent, a scuffed corner, a label somebody has half torn off, a screw. Put detail where the
   way leads past, not where nobody gets.
3. **Whole.** One can walk around things. No missing backs, no floating parts, no holes, nothing that sinks into something else.
4. **Big, middle, small.** Every place has one large shape one remembers, a few middle ones that guide the eye, small ones that reward
   looking. Leave quiet areas: a wall may be a wall. No detail for detail's sake.
5. **Light tells where to go.** The big lamp comes from the south-west (so what faces south and west is lit), neon marks what matters.
   The next door, gap or stairs is always the brightest or most colourful thing in view.
6. **Something moves everywhere.** Each place has at least three things that move by themselves and one that answers when it is shot.
7. **Something new round every corner.** Colours, width, height and material change from place to place, see section 4.
8. **Residents.** Things have eyes in rubber cups, and they look at you. They are not enemies. They are on their way home, or worried.
9. **Characters are our own.** Nothing that reminds of a character, brand or logo that exists.
10. **Readable in a fight.** Enemies are paper white, tomato red, steel and laser red against walls in kraft, teal, sand, plum and navy.
    Keep pure white and tomato red off large walls. Floors are calm.

People here are 2.9 m tall, their eyes are at 2.62 m. Doors 3 x 4.2 m, a table 1.35 m high, cover to crouch behind 1.4 to 1.9 m, cover to
stand behind 2.2 m and more.

## 3. Colours of the places

| Place | Big surfaces | Neon | Feeling |
|---|---|---|---|
| Dock | kraft, navy, sand | cyan, amber | a yard at work, orderly |
| Alley | plum, teal, brick red board | pink, amber, one green | narrow, warm, cooking smells |
| Loading Street | all of Boxtown: teal, coral, sand, kraft | every colour | the wide view, traffic, noise |
| No. 41 | wallpaper: mustard and rose, wood | strings of bulbs, amber | a party nobody came to |
| The roof | kraft, tar black, denim | pink sign, cyan | wind, the whole city below |
| Plaza | cream, sand, dark blue | gold, violet, red alarm | pompous, theatrical |
| Chute | tin, cellophane | rings of cyan and pink that rush past | a slide |
| Sorting hall | teal machines, cream tiles of card, brass | amber, cyan, red alarm | a cathedral of post |
| Moon post | dark wood, yellowed paper, brass, midnight blue with gold stars | moonlight, gold, mint in the tube, a few green reading lamps | a library and a planetarium at once: solemn, then a storm |

## 4. The way, and what happens on it

The exact plan is `art/night_plan.py`: solids one bumps into, marks, zones. Scripts and art both build on it. Draw it with
`python3 art/night_plan.py --draw one out.png`. **The art follows the plan to within 10 cm wherever one can touch or stand on it.** What
is higher than 5 m may lean, overhang and stick out as it likes, up to 2 m into the way, 4 m above the ground at least.

### Stage one: Loading Street

* **Dock.** One wakes in a taped box; the front falls open into a ramp. A yard with a loading platform: a conveyor high along the north wall
  carries parcels and drops them on a heap of undelivered letters. A mail lorry is parked in the south. On a crate in a cone of light: the
  stapler. The heap stirs: the first Crumple. In the east a roller shutter with a plate: STAMP HERE.
* **Alley.** Laundry overhead, a kitchen's steam, a cat on a sill, a footbridge, a drinks machine, posters in layers. A burst mail bag at the first
  corner (Crumples), up a flight of steps, a row of parcels under an awning; one of them looks at you (Jack). Letters roll out of a flap high in the wall.
* **Loading Street.** The alley opens and there is the city: thirty metres wide, eighty long, towers behind, the Moon over the end of the street.
  Shops with moving windows, a puppet theatre in the south, a crane with a crate on a rope one can shoot through, a cross road with lorries that a
  worried robot directs, a bus shelter, an avalanche of parcels at the north end: ROAD CLOSED. The way leads through No. 41.
* **No. 41.** A hall with portraits whose eyes follow, two flights of stairs, and upstairs a birthday party: long table, cake, balloons, paper hats
  on empty chairs, a banner. The invitations never arrived. A present, "for whoever comes": the Double Popper. Then the invitations arrive
  after all, through the letter flap.
* **The roof.** Out on the balcony: the whole street below, the plaza ahead. On the roof across the road stands a sign thirty metres high and four wide. Snips cuts
  its rope, it falls across the street, and that is the bridge. A roof terrace with laundry, fans, a cotton reel as a water tank and a loft for paper
  cranes: the duel. An awning is let down into the plaza as a slide.
* **The plaza.** A round square with a monument (The First Dispenser) before the front of the Dead Letter Office: columns of cardboard rolls, a clock, pipes
  that lead up to the Moon. The Inspector comes over the roofs, unfolds, and inspects.

### Stage two: the Dead Letter Office

* **The chute.** The door has no floor behind it. One slides, letters fly alongside, windows give glimpses of the machines.
* **The sorting hall.** Belts, stampers that come down on the beat, a wall of pigeonholes with a lamp in each, and in the middle the Sorter: she has eight arms,
  one face and no hurry. She is on nobody's side. Letters roll out of the pigeonholes. A stair to the gallery, along the pigeonholes, to the tower.
* **The Moon post.** A round tower, its walls one single shelf of letters that were never delivered, forty metres up; a glass tube in the middle, the roof open, the
  Moon looking in. Three consoles want a stamp, and everybody who is left comes. Then the tube starts: all the dead letters rise from their shelves in a whirl past
  you, up to the Moon. DELIVERED.

## 5. Who is out there

Movement follows from what somebody is made of. Everybody announces what they are about to do with a sound and a pose of at least 0.35 s.

| | Crumple | Jack | Snips | Inspector |
|---|---|---|---|---|
| Is | a letter somebody crumpled | a parcel with a spring in it | a pair of scissors, 3.6 m | a barcode scanner on four folding rulers, 8 m |
| Moves | rolls and bounces as a ball, pops open, runs on its four corners, leaps with all its paper spread | hops, box shut; looks like every other parcel until then | walks like a pair of compasses: one tip stays, the other swings round | measures its steps; legs fold and unfold like carpenter's rules |
| Does | slaps itself onto your face | lid open, spring out: throws rubber-band balls that bounce | snaps; leaps blades first; holds the closed blades before its rivet and deflects staples | sweeps a red line across the ground, beeps when it has you, then shoots price tags; stamps with a foot |
| Weak | always; the stamp flattens it at once | only while it is out of its box | the rivet; and stuck in the floor after a leap | the glowing eye, longer after a scan |
| Ends | unfolds and sails down as a letter one can read | the spring flies off with the head, the box falls open flat | the rivet jumps out, two halves clatter apart | folds up, leg by leg, and prints a receipt: VOID |

## 6. What one carries

* **Stapler.** Automatic, exact, chrome and red enamel, a clothes peg for a grip. Every staple comes from a strip one can see getting shorter. 40 a strip.
* **Double Popper.** Two party poppers side by side on a hinge of pegs. Two shots of confetti that bowl over whatever is near.
* **The stamp.** Left hand, any time, RETURN TO SENDER: flattens Crumples, stops Snips short, opens doors where it says STAMP HERE.

| | Mouse and keys | Touch | Gamepad |
|---|---|---|---|
| Walk, run | W A S D, Shift | left thumb, push the stick to its rim | left stick, press it |
| Look | mouse | right thumb anywhere | right stick |
| Staple, aim | left button, right button | by itself when somebody is in the cross; red button, eye | right trigger, left trigger |
| Stamp | F, E, V or the middle button | stamp button | right shoulder |
| Load | R | round arrow | X |
| Change | 1, 2, Q, wheel | round button | Y |
| Jump, crouch | Space, Ctrl or C | arrow | A, B |
| Look at what one carries | I, or R with a full strip | | |

**Aim and hits.** A shot goes exactly where the cross was in the picture on the screen, and it is tested against the triangles that were drawn: every piece of
every puppet in the pose it had, the paper of a Crumple in the shape it had (`NightFoe.touch`). A miss by a hand's breadth is forgiven, 10 cm and 3.5 mm more
for every metre (`NightFoes.nearly`). Damage falls in whole numbers: stapler 10, popper 16 grains of 9.5 up close and a third of that far away, added up into one
blow. Weak spots: Jack's head 1.8, the rivet 2.4 (3.6 while it is stuck), the Inspector's eye 2.2 (3.4 while it is hot). The rhythm of the stapler does
not depend on the frame rate.

**Loading** can be cut short by the stamp. It counts from the moment the strip or the popper is in, not at the end of the movement (`LINES` in
`night_arms.gd`: one time line per movement, with hands, weapon, sounds and the moment it is loaded). Every grip was worked out finger by finger
against the model (`grip_r`, `grip_l`, `strip_l`, `shell_l`, `open_r`, `shut_l` in `night_arms.json`): what a hand carries is held the way it will be held when
it goes in, and nothing floats.

## 7. How it is made

| File | What |
|---|---|
| `art/night_plan.py` | the plan of both stages: `game/assets/night/plan_one.json`, `plan_two.json` |
| `art/night.py` | the kit for things seen from all sides: `Round`, `stand lay hang face`, `parcel crate steps planks ground tube_run letters_heap`, `spot lamp screen_light` |
| `art/night_a.py` ... `night_d.py` | dock, alley, street; No. 41, roof, plaza; chute, hall; the Moon post |
| `art/night_arms.py`, `night_foes.py` | hands and weapons; everybody who is out there |
| `art/prints_<module>.py`, `tools/night_prints.py` | printed scraps, one sheet per module |
| `art/bake_night.py`, `night_grid.py`, `finish_light.py` | light |
| `tools/night.sh` | all of that in the right order: `tools/night.sh raw night_a`, `quick`, `full` |
| `game/shaders/night/` | the look |
| `game/scripts/night/` | the game, see below |
| `game/tests/night_shot.gd`, `night_check.gd` | pictures from anywhere; does the art fit the plan |
| `game/tests/night_run.gd` | plays it: steps, pictures, and a test player who aims like a person |
| `game/tests/test_night*.gd` | hits, hands, falling and getting up; both stages from beginning to end |

| Script | |
|---|---|
| `night.gd` | the conductor. Every frame in the same order: the hand turns the view and shoots at the picture that is on the screen, you walk, the others move, everything is drawn |
| `night_stage.gd`, `stage_one.gd`, `stage_two.gd` | the story in beats. Each beat can begin again from its own mark; what an old one was still waiting for never comes back |
| `postman.gd`, `night_keys.gd`, `night_fingers.gd` | you: walking, jumping, kerbs, the eye; keys, mouse, gamepad; thumbs |
| `night_arms.gd`, `hand_kit.gd` | both hands and what they hold |
| `night_foe.gd`, `crumple.gd` with `crumple_skin.gd`, `jack.gd`, `snips.gd`, `inspector.gd`, `night_foes.gd` | who is out there, and who keeps them from all jumping at once |
| `night_place.gd`, `night_ways.gd` | the plan as walls, floors, doors, and where one can walk |
| `night_set.gd`, `night_troupe.gd`, `night_scenery.gd` | baked pieces, drawn in bulk; what moves by itself |
| `night_air.gd`, `night_towers.gd` | light and haze of every place, the city all around, the Moon |
| `night_fx.gd`, `night_loose.gd`, `night_marks.gd`, `night_shots.gd`, `night_sound.gd` | scraps, things that fall, staples and prints that stay, what is thrown at you, sounds with a place |
| `night_hud.gd`, `night_results.gd` | the display, the board at the end |

In the browser the night shift comes in two parcels of its own, after everything else, or at once for whoever wakes the Moon. To work on the second stage,
start the game with `godot --path game -- night=two` and click the Moon.

### Light

Places are baked as a whole. `key`: R the big lamp, G the sky, B whatever the game switches on (`ALARMS`: red beacons for the Inspector and the last
fight). `neon`: tubes, bulbs, screens, windows (they light their surroundings by themselves) and `LIGHTS` (lamps without a tube). A grid of light
probes carries the same light to everything that moves. Movable pieces are baked one by one without any direction, because they turn.

What shines shows the room it is in: `tools/night.sh around one` looks all round from the spots in `NightAir.VIEWS` and writes one strip of six pictures for
each; the nearest one is what tin, brass, glass, enamel and puddles mirror. Lamps that are off are dark glass. After a bake: `around`, then `see` (below).

### What moves by itself

A place lists it in `AMBIENT`, and the game does the rest (`scripts/night/night_scenery.gd`). Pieces come from the module's `PROPS`. One entry:

    {"piece": "tin_lamp", "at": [x, y, z], "yaw": 180, "how": "swing", "amount": 7, "period": 3.1, "shot": "swing"}

`at` and `yaw` as in the plan (a piece built facing the audience, -y, has yaw 180). Optional everywhere: `scale`, `tint` "#rrggbb", `phase` 0..1, `seed`.

| how | what it does | says |
|---|---|---|
| `still` | nothing, but it can be shot | |
| `spin` | turns round its `axis` ("x" "y" "z" of the piece as it was modelled) | `speed` turns a second |
| `swing` | hangs from its origin and swings, also when shot or when something bursts nearby | `amount` degrees, `period` seconds |
| `sway` | cloth, hung up along its upper edge at the origin | `amount` degrees |
| `bob` | floats up and down | `amount` metres, `period` |
| `turn` | looks about, left and right | `amount` degrees, `period` |
| `watch` | turns its front towards you | `limit` degrees to either side, `speed`, `tilt` true if it may nod too |
| `pump` | goes back and forth along `axis` | `amount` metres, `period`, `beat` true: with the music |
| `ride` | travels along `path` [[x, y, z], ...] | `speed` m/s, `count` how many, evenly spread, `closed` true: round and round, `upright` true: does not tip on slopes |
| `flicker` | its tubes stutter | `amount` 0..1 |
| `bird` | sits, looks about, flies off when you come close, comes back later | piece is the body; `wing` the piece of one wing |
| `steam` | no piece: puffs from `at` towards `to` [dx, dy, dz] | `rate` a second, `size`, `color` |

`shot` says what a staple does to it: `swing`, `ring` (a bell), `pop` (bursts), `drop` (falls and lies there), `spark` (a lamp goes out), `spin` (gives it a push).

### Budgets

The city around a stage is half a million triangles, most of them hidden behind something. `tools/night.sh see one` stands in three hundred places, looks
around and writes down which pieces and storeys can be seen from there (`see_one.json`); the game draws what is seen from the places within ten metres. Run
it again after a bake. From the street that is about 480,000 triangles in 390 draw calls, half of what it would be.

A place module: at most 200,000 triangles standing still after what nobody sees is gone, 60 kinds of movable pieces with 60,000 triangles in all, 90 AMBIENT
entries. Its GLB stays under 20 MB (about 100 bytes a triangle), its print sheet is one 2048 x 2048 picture.

### Checks

* `tools/night.sh check night_a` compares the art with the plan: floors one stands on, walls one bumps into, things in the way, holes.
* `tools/night.sh raw night_a` shows shapes in seconds, `quick` adds coarse light in about a minute, `full` is the real thing (about ten minutes).
