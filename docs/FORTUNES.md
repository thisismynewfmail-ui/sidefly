# Madame Crease, and why nobody folds seven

A game of luck inside the game, played with cranes. It is never in the way: no cranes, no Madame.
Cranes are only ever earned by flying. There is nothing to buy with real money, nothing to wait for, and the odds
she shows are the odds the dice use.

## Cranes

* **Wild cranes** (`bird` items) flutter near the route, alone, in twos or in threes. Fly through one and it follows the
  letter in a V until it lands. In the display they hop on to a violet plate next to the coins.
* A new personal best brings one along; a gate brings as many as its medal is worth.
* `Game.d.flock` is how many you have. The 18 **golden cranes** stay collectibles; each one found steadies Madame's hands.

## When you can go

Only from the workshop, so only after every third throw, and only if you want to.

* The very first visit to the workshop is about upgrades and nothing else.
* From the second visit on, a violet tag hangs under the workshop's name as soon as you can afford her (three cranes),
  or when a fortune is **on the house**: the first one in every newly reached district.
* Once you have met her the tag stays and counts: "2 of 3 cranes", "another for 6 cranes", "sleeping it off".
* Leaving the workshop without her costs nothing and nothing is said about it.

**With her, everything doubles**, the price too: 3 cranes for the first fortune of a visit, 6 for the second, then 12, 24.
Any throw brings it back to 3. This keeps a rich player flying instead of sitting at her table.

## The booth

A shoebox theatre at the left end of the workshop bench. The camera travels along the bench, the lid opens, bulbs run
around the arch, and she wakes up on the roof of her own booth: a paper fortune teller with eyes, larger than you.

1. **Feed her.** The cranes fly out of the violet plate into her mouth, one by one. She chews.
2. **Pick a corner**: red, blue, gold or mint. She spells the colour, snapping up-down, left-right.
3. **Pick a flap.** Four fortunes lie under four flaps. All four are drawn beforehand and really there; the other three
   open afterwards, so you see what you missed.
4. **Fold or keep.** The slip comes out of her mouth on to the bench. Pull its edge over with the mouse or a finger, or press
   "Fold it again". Paper gets twice as thick with every fold, and so does the fortune. But paper does not like it:

| fold | holds | what you started with |
|---|---|---|
| 1 | 95 % | x2 |
| 2 | 88 % | x4 |
| 3 | 78 % | x8 |
| 4 | 67 % | x16 |
| 5 | 55 % | x32 |
| 6 | 43 % | x64 |
| 7 | 32 % | x128 |

The chance of the next fold is shown three times: in the crystal ball, on the red button, on the ladder at the right.
**Luck** closes part of the gap to 100 %: 2 % of it for every golden crane, 6 % for every level of the Bone Folder, 25 % after
two tears in a row (she feels sorry), 85 % at most. Rungs of the ladder that would add nothing stay empty, and "Fold it again"
disappears when another fold cannot be worth more.

Whatever lies on the table is saved after every fold. Close the game in the middle and it is yours next time
("Kept for you"). A torn fortune is gone; nothing else ever is.

Seven small creases on each of her doors show the best number of folds you ever kept.

## Fortunes (`game/scripts/data/fortunes.gd`)

| | |
|---|---|
| Pocket Money | coins, scaled to what your throws earn in this district |
| Golden Hour | coins you fly through count double, for some throws |
| Tailwind | throws start faster, for some throws |
| Light as a Thought | you weigh a fifth less, for some throws |
| Guardian Flock | cranes catch you once before you land, for some throws |
| Birds of a Feather | more cranes |
| Loose Change | your next stamp costs less; from 100 % on it is free |
| A Little Bird Told Me | lights a beacon over something hidden |

The ones that last for throws hang in the flight display as violet badges with the throws left. With every winning she hands
over a slip of paper with a saying on it. Two in three are honest hints at secrets this player has not found yet.

**Beacons** are violet shafts of light over a golden crane, a scrap of the second page or a special item nobody has found yet.
They also show on the progress rail and on the pages of the map.

## Perks, sparingly

* Upgrade **Bone Folder**: from Mixtape Mile on, and only once you have met her.
* Items **Wishbone** (mends the first tear of every visit; for three tears in a row), **Crane Whistle** (wild cranes come to you;
  for five cranes in one flight), **Paper Tooth** (the Snapper stays open longer; for three times through it in one flight).
* Paper **Madame's Own** for the seventh fold. Five album stamps.

## The Snapper

Her cousin: a paper mouth that hangs from a wooden cross on strings, from Mixtape Mile on, beside the route and never on it.
It opens and shuts every 2.6 seconds. Through it while it is open: everything collected since the last one counts twice.
Shut: it bites, keeps half of that and spits you out slower. In the first meeting time stops and a card explains it.

## Balance

Simulated players (`game/tests/_econ.gd`) with and without her reach the Moon in about the same time: a fifth fewer throws,
slightly more minutes. So nobody needs her, and nobody wastes an evening on her either. That is the target; check it again
after changing any number above.

`game/tests/test_fortune.gd` holds the rules: prices, odds against thousands of throws of the dice, saving in the middle of a
sitting, every fortune's effect, the Snapper, beacons, stamps and items.
