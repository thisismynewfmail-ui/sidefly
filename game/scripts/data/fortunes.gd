class_name Fortunes
extends RefCounted
## What Madame Crease can see in a folded paper, and how likely the paper is to survive another fold.
## Every fold doubles it. Nobody folds seven.

const COST := 3                            ## cranes for the first fortune of a visit; with her, everything doubles
const FOLDS := 7
const HOLD: Array[float] = [0.95, 0.88, 0.78, 0.67, 0.55, 0.43, 0.32]      ## the chance that this fold holds
const CORNERS: Array[String] = ["red", "blue", "gold", "mint"]            ## she spells the one you pick

## kind: how it is counted. weight: how often it lies under a flap.
const LIST: Array[Dictionary] = [
	{"id": "coins", "name": "Pocket Money", "kind": "coins", "weight": 26, "pic": "coin", "ink": "gold",
		"text": "Coins, straight into the purse."},
	{"id": "golden", "name": "Golden Hour", "kind": "throws", "weight": 14, "pic": "ft_golden", "ink": "gold",
		"text": "Every coin you fly through counts double."},
	{"id": "tail", "name": "Tailwind", "kind": "throws", "weight": 14, "pic": "ft_tail", "ink": "mint",
		"text": "Your throws start with the wind behind them."},
	{"id": "light", "name": "Light as a Thought", "kind": "throws", "weight": 12, "pic": "ch_feather", "ink": "blue",
		"text": "You weigh a fifth less."},
	{"id": "guard", "name": "Guardian Flock", "kind": "throws", "weight": 10, "pic": "up_crane", "ink": "mint",
		"text": "Cranes catch you once before you land."},
	{"id": "birds", "name": "Birds of a Feather", "kind": "cranes", "weight": 12, "pic": "crane", "ink": "blue",
		"text": "Cranes for cranes. Do not ask."},
	{"id": "offer", "name": "Loose Change", "kind": "offer", "weight": 7, "pic": "ft_offer", "ink": "red",
		"text": "Your next stamp in the workshop costs less."},
	{"id": "secret", "name": "A Little Bird Told Me", "kind": "secret", "weight": 8, "pic": "ft_secret", "ink": "violet",
		"text": "Lights a beacon over something hidden."},
]

const OFFER: Array[int] = [10, 20, 40, 80, 100, 200, 300, 500]             ## per cent off; every full hundred is a free stamp


## Cranes for the next fortune, after so many on the same visit: 3, 6, 12 ...
static func cost(told_here: int) -> int:
	return COST << clampi(told_here, 0, 6)


## "three", "six", and digits once the word gets too long for a button.
static func count(cranes: int) -> String:
	return {3: "three", 6: "six", 12: "twelve"}.get(cranes, str(cranes))


static func get_def(id: String) -> Dictionary:
	for f in LIST:
		if f.id == id:
			return f
	return {}


## How steady her hands are, 0 to 0.85: golden cranes found, the bone folder, and pity after two tears in a row.
static func luck(golden: int, bone: int, torn_row: int) -> float:
	return minf(0.02 * golden + 0.06 * bone + (0.25 if torn_row >= 2 else 0.0), 0.85)


## The chance that fold number `n` (0 is the first) holds.
static func hold(n: int, lucky := 0.0) -> float:
	var h := HOLD[clampi(n, 0, FOLDS - 1)]
	return h + (1.0 - h) * lucky


## Four different fortunes for the four flaps.
static func draw_four(rng: RandomNumberGenerator, without: Array = []) -> Array[String]:
	var pool := LIST.filter(func(f: Dictionary) -> bool: return not without.has(f.id))
	var out: Array[String] = []
	while out.size() < 4 and not pool.is_empty():
		var total := 0
		for f: Dictionary in pool:
			total += int(f.weight)
		var roll := rng.randi() % total
		for f: Dictionary in pool:
			roll -= int(f.weight)
			if roll < 0:
				out.append(f.id)
				pool.erase(f)
				break
	return out


## How much of it there is after n folds. base: what a single layer of coins is worth right now. left: secrets not found yet.
static func amount(id: String, n: int, base := 20, left := 99) -> int:
	match String(get_def(id).get("kind", "")):
		"coins": return base << n
		"cranes": return 2 << n
		"offer": return OFFER[clampi(n, 0, OFFER.size() - 1)]
		"secret": return mini(1 << n, maxi(left, 1))
	return 1 << n


## The amount in words. short: for the ladder, where the kind is clear.
static func say(id: String, n: int, base := 20, left := 99, short := false) -> String:
	var a := amount(id, n, base, left)
	match String(get_def(id).get("kind", "")):
		"coins": return Ui.num(a) if not short else Ui.short(a)
		"cranes": return "%d cranes" % a if not short else str(a)
		"offer":
			if a < 100: return "%d%% off" % a
			return "free stamp" if a == 100 else "%d free stamps" % (a / 100)
		"secret": return ("%d secret%s" % [a, "" if a == 1 else "s"]) if not short else str(a)
	return ("%d throw%s" % [a, "" if a == 1 else "s"]) if not short else str(a)


# --- What she says ---------------------------------------------------------------------------------------------------------

const TALK := {
	"meet": ["Cranes, darling! I eat nothing else.", "You brought birds. I like you already."],
	"hello": ["Back again? The paper missed you.", "Sit. I was just unfolding.", "I knew you would come. I fold these things."],
	"free": ["A new face in a new town. This one is on the house."],
	"sleep": ["Zzz... three cranes... zzz...", "Mm? Come back with three."],
	"more": ["Once more? Then it is %s. With me, everything doubles.", "Again, for %s this time. Everything doubles, darling."],
	"full": ["That will do. Go and fly. I will be hungry again.", "I need a nap now. Three, after your next throws."],
	"fed": ["Mmm. Washi.", "Crunchy.", "Delicious. A little dry."],
	"corner": ["Now pick a corner.", "Any corner. The right one."],
	"flap": ["Four flaps. One of them is yours.", "Lift one. Do not peek."],
	"fold": ["Shall I fold it again?", "Twice as thick, twice as good.", "Paper has a good memory."],
	"thick": ["It is getting thick...", "I would hold my breath, if I were you.", "The paper is thinking about it."],
	"six": ["Nobody folds seven. Nobody."],
	"held": ["Flat as a pancake!", "There. Like it was born that way.", "Ha!"],
	"torn": ["Oh, crumbs.", "It was only paper.", "That is the trouble with luck. It has edges."],
	"pity": ["Come here. I will be gentle with the next one."],
	"mended": ["Lucky you. Somebody brought tape."],
	"keep": ["Sensible. Dull, but sensible.", "A bird in the hand.", "Quit while you are a head. I did."],
	"seven": ["...I stand corrected."],
}


static func talk(what: String, rng: RandomNumberGenerator = null) -> String:
	var l: Array = TALK.get(what, [""])
	return l[(rng.randi() if rng else randi()) % l.size()]


# --- The slip that comes with the winnings ---------------------------------------------------------------------------------

## [what it is about, what it says]. Quite a few of them are true: they stop turning up once the thing has been found.
const SLIPS: Array[Array] = [
	["left", "The wind on your left has been waiting for years."],
	["home", "A window is still open where you began. Look over your shoulder."],
	["m42", "Your lucky number is 42. It has always been 42."],
	["m404", "404 will bring you luck, if you can find it."],
	["round", "You will make an accountant very happy: one hundred, and not a metre more."],
	["sun", "Somebody big is up late, without a hat. The hat hangs high over Boxtown."],
	["ufo", "Strangers with very clean plates will pick you up."],
	["train", "A train of tape leaves at 4:15. It takes letters."],
	["window", "The cook keeps two windows open. In at one, out at the other."],
	["ape", "Eight arms would love to hug you. Fly close. Not that close."],
	["whale", "Where the harbour breathes out, breathe in."],
	["torii", "Seven gates. One breath."],
	["clock", "You will be on time. Just this once."],
	["edge", "The sky is paper, too. Go and see what it hangs from."],
	["stars", "Join them in order, and the stars will spell your name."],
	["tune", "Twinkle, twinkle: the letters of the title know the tune."],
	["code", "Up, up, down, down. The rest will come back to you."],
	["nap", "You will be rewarded for doing nothing at all."],
	["snap3", "My cousin in the street bites. It respects persistence."],
	["vee", "Five birds make a V. Bring all of them home."],
	["loop", "What goes around comes around. Dive first. Then pull, and keep pulling."],
	["surf2", "After the first wave comes a second. Stay up for it."],
	["dart", "Pride goes before a fall. Go nose first and enjoy it."],
	["house", "Losing three times in a row is a talent. I collect talents."],
	["letter", "A letter has two pages. You are only the first."],
	["cranes1", "Not every crane is white. Look where nobody lands."],
]
const WISDOM: Array[String] = [
	"You will land softly. Once.",
	"The way up begins with a short way down.",
	"Someone far away can already see you coming.",
	"A fold is forever.",
	"Beware of scissors.",
	"You will meet a tall, dark cardboard box.",
	"Coins love those who fly low and fast.",
	"The Moon reads slowly, but it reads everything.",
	"Help! I am being held in a fortune folding booth.",
	"You will go far. Then a little further.",
	"Trust the wind. Do not lend it money.",
	"Good news is on its way. It is made of paper.",
	"What you lose in height you gain in speed. What you lose in speed, you lose.",
	"Tomorrow you will be thinner. That is how folding works. No, wait.",
	"Somebody is keeping a light on for you.",
]


## found: everything that has turned up already. Two slips in three are about something real.
static func slip(found: Dictionary, rng: RandomNumberGenerator) -> String:
	var l := SLIPS.filter(func(s: Array) -> bool: return not found.has(s[0]))
	if not l.is_empty() and rng.randf() < 0.66:
		return l[rng.randi() % l.size()][1]
	return WISDOM[rng.randi() % WISDOM.size()]


## Lucky numbers, printed small. One of them really is.
static func numbers(rng: RandomNumberGenerator) -> String:
	var l: Array[int] = [[42, 404, 100, 200, 300, 500, 7][rng.randi() % 7]]
	while l.size() < 4:
		var k := rng.randi_range(2, 99)
		if not l.has(k):
			l.append(k)
	l.sort()
	return "lucky numbers  " + "  ".join(l.map(func(k: int) -> String: return str(k)))
