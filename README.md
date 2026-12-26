# PAR AVION

*A letter to the Moon, folded into a paper plane. You are the letter.*

![The title: eight letters on chains above a neon street of cardboard, and the Moon](docs/pictures/title.webp)

A side-view game about one paper plane in a gigantic city of cardboard, scrap and neon. Take the letter, throw it.
It flies on real aerodynamics, lands, and the next throw starts where it came to rest. Six districts, 48.7 kilometres, lie
between the window with the yellow curtains and the Moon.

| | |
|---|---|
| ![Boxtown: a mail truck, a crane truck and an egg express under the conveyor belts](docs/pictures/boxtown.webp) | ![Mixtape Mile: the 4:15 leaves its station behind the letter](docs/pictures/mixtape.webp) |
| ![Cellophane Harbour: a shoe that is a ferry, a duck pedalo, a freighter of matchboxes](docs/pictures/harbour.webp) | ![The Clockworks: a sewing machine, a cuckoo clock and a stapler on rails](docs/pictures/clockworks.webp) |
| ![The workshop with the letter in the wind tunnel](docs/pictures/workshop.webp) | ![Madame Crease folds a fortune](docs/pictures/madame.webp) |

## How it plays

* **Throw** with the mouse or a finger: take the plane and it follows your hand wherever you go. Slide, let go while the hand
  is moving, and it flies on the way your hand was going, as hard as your hand was fast. No slingshot, no aiming line. A quick
  throw along the first coins is a *crisp throw*.
* **Land.** A sign counts the distance, the letter hops along the map, and you throw again from that spot.
* **Every third throw the workshop opens.** 18 upgrades, glued on like stamps and shown on your own plane in the wind tunnel
  before you buy. *Flight Controls* is one stamp, and from then on you fly: W tilts the nose up, S down, from the moment
  the letter leaves your hand. Climb too steeply and it runs out of speed and drops, as every paper plane does.
* **Fly into things**: gusts to surf, pinwheels, firecrackers, kites, steam vents, great waves, comets. Each district brings
  its own, and its own upgrades.
* **Everything has weight.** Egg trucks, taxis, clockwork trains and shoe ferries climb the hills on springs, brake, queue and
  honk; loads swing, aerials whip. Trees bend in the letter's wind, boxes hop when it lands next to them.
* **Cranes** that follow you home can be fed to Madame Crease, who folds fortunes. Every fold doubles it, every fold may tear
  it, and nobody folds seven.
* And there are secrets. 56 stamps, 29 of them only a hint; 16 planes; 15 special items; 18 golden cranes; the second page of
  the letter, in twelve pieces. The logbook on the title screen keeps count.
* One of them is a small game of its own. Somebody on the title screen is only pretending to sleep.

| | Mouse and keys | Touch | Gamepad |
|---|---|---|---|
| Throw | take it, slide, let go | the same with a finger | |
| Nose up, nose down | W, S or arrows | slide a finger up, down | left stick |
| Brake, dive | A, D or arrows | | left stick |
| Rubber band | Space | red button | A |
| Rocket | hold Shift | hold the orange button | X |
| Pause | Esc or P | button | Start |

Progress is saved by itself. The settings have both volumes, camera shake, a calm mode with fewer sparks, "pull to climb" for
pilots, and full screen.

## Run it

You need [Godot 4.8](https://godotengine.org) and nothing else. The first start imports the pictures and models, which takes a
minute or two.

```bash
godot --headless --path game --import
godot --path game
```

### The browser version

```bash
tools/build_web.sh
```

writes a folder `build/web` (80 MB; needs the Godot export templates, `python3` with Pillow, fonttools and numpy, and `ffmpeg`).
Put that folder on any static web host as it is: itch.io, Netlify, GitHub Pages, your own server. It needs no special headers and
no threads. A visitor starts playing after about 35 MB; the other districts arrive in the background.

To try it at home:

```bash
python3 -m http.server --directory build/web 8000
```

### Linux and Windows

```bash
mkdir -p build/linux && godot --headless --path game --export-release Linux ../build/linux/par_avion.x86_64
```

```bash
mkdir -p build/windows && godot --headless --path game --export-release Windows ../build/windows/par_avion.exe
```

## What is where

| Folder | |
|---|---|
| `game/` | the Godot project. `scripts/flight` physics and rules of a flight, `scripts/play` the throw, camera and particles, `scripts/world` the city and its residents, `scripts/ui` every screen, `scripts/data` prices, odds, texts; `tests/` |
| `art/` | the models, written as Python for Blender: `kit.py` cuts, bends and bolts scrap, one file per district, `bake.py` and `finish_light.py` make the light |
| `audio/` | the orchestra: nine songs in three layers each and 180 effects, synthesised from nothing |
| `tools/` | builds, tests, checks, texture makers |
| `docs/` | [design](docs/DESIGN.md), [building a district](docs/DISTRICTS.md), [vehicles](docs/VEHICLES.md), [Madame Crease](docs/FORTUNES.md), [the night shift](docs/NIGHT.md) (tells everything) |

```bash
tools/test.sh
```

runs the tests without a window: flight physics, rules, prices, secrets, the city, vehicles, pavements, simulated players, the hand that throws.

## Making changes to the art

Everything on the screen is made by a script in this repository. After a change to a district, for example:

```bash
blender -b --factory-startup -P art/bake.py -- mixtape 1024 6 && python3 art/finish_light.py mixtape
python3 tools/imports.py && godot --headless --path game --import
```

Larger numbers give finer light (the game uses 2048 and 14 or so) and take longer. `docs/DISTRICTS.md` explains the rest.

## Credits

Fonts under the SIL Open Font License, listed in `game/assets/fonts/LICENSES.txt` and `art/fonts/LICENSES.txt`.
Models, textures, light, music, sounds and code were made for this game.
