"""Eight songs, one tune.

The title of the game has eight letters, and they are a scale: C D E F G A B C. "Dear Moon" is made of the same eight
notes. It takes pairs from the lower half (C D, C D, E F) and jumps from each into the upper half (G, A, C), a little
higher every time, like somebody throwing a letter. Its first strain is hidden in every song, slow in one and fast in
another, in minor, in 6/8, on a horn, on a glass. The second strain, where the pair C D comes back an octave higher and
finally reaches E, is only heard on the way to the Moon.

Every song is in the key in which its district pitches the coins (audio.gd, KEYS), so that the streak sings along.
base is complete on its own, drive brings drums and bass, sky brings the tune at its widest. The three are written
against each other: the hook of base leaves the long notes of sky room, and nobody else touches the lowest octave of drive."""
import numpy as np

import booth as B
import instruments as I
from dsp import TAU, chorus, slow
from night_song import night
from score import Song, chord, line, shift

# --- the tune ------------------------------------------------------------------------------------------------------------

DEAR = "G5:3 E5:1 | D5:3 C5:.5 D5 | A5:3 G5:1 | E5:3 E5:.5 F5 | C6:2 B5:1 A5 | G5:4 | F5:1.5 E5:.5 D5:1 A4 | D5:3 C5:.5 D5 |"
MOON = "G5:3 E5:1 | D5:3 C5:.5 D5 | A5:2 G5:1 A5 | C6:3 C6:.5 D6 | E6:2 D6:1 C6 | B5:1.5 C6:.5 G5:2 | A5:1.5 G5:.5 E5:1 D5 | C5:3 C5:.5 D5 |"


def bars(text):
    """Chords, one per bar: "C4 E4 G4 | D4 F4 A4" """
    return [chord(b) for b in text.split("|") if b.strip()]


def strike(chords, *rhythms, v=0.7, beats=4.0):
    """Play each chord with a rhythm [(beat, beats, loudness), ...]; several rhythms take turns."""
    out = []
    for i, c in enumerate(chords):
        for a, d, q in rhythms[i % len(rhythms)]:
            out += [(i * beats + a, d, m, v * q) for m in c]
    return out


def hold(chords, beats=4.0, v=0.7, over=0.0):
    """Lay chords, tying what stays from one to the next."""
    out, open_ = [], {}
    for i, c in enumerate(chords + [[]]):
        for m in [m for m in open_ if m not in c]:
            a = open_.pop(m)
            out.append((a, i * beats - a + over, m, v))
        for m in c:
            open_.setdefault(m, i * beats)
    return sorted(out)


def arp(chords, order, step=0.25, beats=4.0, v=0.6, accent=(1.0,), d=None):
    """Broken chords: order lists chord degrees, None is a rest."""
    out = []
    n = int(round(beats / step))
    for i, c in enumerate(chords):
        for k in range(n):
            j = order[(i * n + k) % len(order)]
            if j is not None:
                out.append((i * beats + k * step, d or step, c[j % len(c)] + 12 * (j // len(c)), v * accent[k % len(accent)]))
    return out


# --- desk tricks -----------------------------------------------------------------------------------------------------------

def suitcase(depth=0.28, beats=1.0):
    """The electric piano wanders from speaker to speaker."""
    def f(x, song):
        k = round(song.beats / beats)
        a = depth * np.sin(TAU * k * np.arange(song.n) / song.n)
        return np.stack([x[0] * (1 - a), x[1] * (1 + a)])
    return f


def shimmer(depth=0.0022, rate=0.5, mix=0.55):
    return lambda x, song: chorus(x, depth, rate, mix, song.name)


def breathing(depth=0.25, beats=8.0, start=0.0):
    """Slow tide of loudness."""
    def f(x, song):
        k = round(song.beats / beats)
        return x * (1.0 - depth * (0.5 + 0.5 * np.cos(TAU * (k * np.arange(song.n) / song.n - start))))
    return f


# --- the songs ----------------------------------------------------------------------------------------------------------------

def boxtown():
    """C major, 100, sixteenths that lean back. Parcels at dusk: a kalimba on a box, a rubber band, somebody whistling."""
    s = Song("boxtown", 100, 16, swing=0.565, feel=0.005, tape=(0.75, 2.0, 0.6, 15500.0))
    # -- base
    hook = line("""
        C5:.5 D5:.25 G5!:.75 E5:.5 D5 C5:.25 A4:.5 C5:.75 | .:.5 G4,:.5 A4, C5:.75 D5:.25 E5:.5 D5:1 |
        C5:.5 D5:.25 A5!:.75 G5:.5 E5 D5:.25 C5:.5 E5:.75 | .:.5 A4,:.5 C5, D5:.75 E5:.25 G5:.5 E5:1 |
        E5:.5 G5:.25 C6!:.75 A5:.5 G5 E5:.25 C5:.5 E5:.75 | .:.5 D5,:.5 G5, A5:.75 B5:.25 G5:.5 D5:1 |
        A5:.5 C6:.25 A5!:.75 G5:.5 D5 C5:.25 A4:.5 C5:.75 | D5:.75 G4,:.25 A4,:.5 C5:.5 D5:.5 G5!:.5 D5 C5 |
        [A4 C5]:.75 [A4 C5] [B4 D5]:.5 [C5 E5]!:1 .:.5 [B4 D5],:.5 | [G4 B4]:.75 [G4 B4] [A4 C5]:.5 [B4 D5]!:1 .:.5 [G4 B4],:.5 |
        [A4 C5]:.75 [A4 C5] [C5 E5]:.5 [E5 G5]!:1 .:.5 [C5 E5],:.5 | [E5 G5]:.75 [D5 G5] [C5 E5]:.5 [G4 C5]!:1 .:.5 [G4 C5],:.5 |
        [F4 A4]:.75 [A4 C5] [C5 E5]:.5 [D5 F5]!:1 .:.5 [C5 E5],:.5 | [B4 D5]:.75 [G4 B4] [B4 D5]:.5 [D5 G5]!:1 .:.5 [B4 D5],:.5 |
        [A4 C5]:.5 [C5 E5] [E5 G5] [C5 E5] [A4 C5]:.75 [C5 E5] [E5 A5]!:.5 | [D5 G5]:1.25 .:.25 G4,:.25 A4, C5 D5 E5 G5 A5 C6! .:.5 |""", 0.72)
    t = s.track("kalimba", "base", -20.5, pan=-0.14, eq=(("hp", 130.0), ("peak", 650.0, 0.7, -2.0), ("hs", 1800.0, 0.6, 3.5)), drive=1.0, box=-13, plate=-17,
                echo=(0.75, 0.32, -17.0))
    t.notes(I.kalimba, hook, ring=0.3, wander=0.10)
    # the answers come from a second, lower board on the other side
    chords = bars("""E3 A3 D4 G4 | E3 G3 D4 G4 | E3 A3 C4 G4 | A3 C4 E4 G4 | G3 C4 D4 E4 | G3 B3 D4 A4 | F3 A3 C4 G4 | F3 A3 C4 D4 |
                     G3 C4 D4 E4 | G3 B3 D4 E4 | G3 A3 C4 E4 | G3 C4 D4 G4 | F3 A3 C4 D4 | G3 B3 D4 E4 | A3 C4 E4 G4 | A3 C4 D4 G4""")
    t = s.track("piano", "base", -24.0, pan=0.10, eq=(("hp", 150.0), ("peak", 420.0, 1.0, -2.0), ("hs", 1500.0, 0.6, 2.0)), drive=1.0, wow=4.0, box=-20, plate=-15,
                after=suitcase(0.25, 2.0))
    t.notes(I.tines, strike(chords, [(0, 1.4, 1.0), (1.75, 0.9, 0.72), (3.0, 0.8, 0.55)], [(0, 1.7, 0.95), (2.25, 0.5, 0.6), (3.0, 0.9, 0.7)], v=0.55), strum=0.012)
    roots = "C3 C3 F2 F2 A2 B2 F2 G2 A2 E3 F2 E3 D3 E3 F2 G2".split()
    t = s.track("floor", "base", -26.0, eq=(("hp", 62.0), ("lp", 900.0)), width=0.3, box=-18)
    t.notes(I.tines, [(i * 4 + a, d, chord(m)[0], q) for i, m in enumerate(roots) for a, d, q in ((0, 1.6, 0.62), (2.5, 1.2, 0.45))])
    t = s.track("knuckles", "base", -33.0, pan=0.22, eq=(("hp", 160.0),), box=-9, room=-20)
    t.hits(I.tap, ".... x..- .-.. x.-. .... x..- ..-. x..o", bars=16, f=390.0)
    t.hits(I.brush, "..-. ..-. ..-. ..o.", bars=16, v=0.7, pan=-0.3)
    s.track("needle", "base", -50.0, feel=0.0).add(I.crackle(s.n, "boxtown"), 0)
    # -- drive
    kick = "X... ...x X.x. .... X... ...x ..X. ..x. X... ...x X.x. .... X... ..x. ..X. ..x."
    t = s.track("kick", "drive", -21.0, eq=(("hp", 38.0), ("peak", 62.0, 1.1, 1.5), ("peak", 330.0, 1.2, -3.0)), width=0.0, box=-22, feel=0.002)
    t.hits(I.kick, kick, bars=16, is_kick=True, low=52.0, length=0.22)
    t = s.track("snare", "drive", -27.5, pan=0.03, eq=(("hp", 130.0), ("peak", 210.0, 1.2, 1.5)), box=-11, plate=-19, lag=0.006, feel=0.003)
    t.hits(I.snare, "...- X..- .-.. X... ...- X... .--. X..-", bars=8)
    t.hits(I.snare, "...- X..- .-.. X... ...- X... .--. X..-", at=32, bars=7)
    t.hits(I.snare, "...- X..- .o.o X.xx", at=60, bars=1)
    t = s.track("clap", "drive", -32.0, pan=-0.1, eq=(("hp", 500.0),), box=-12, plate=-14, lag=0.004)
    t.hits(I.clap, ".... x... .... x...", at=32, bars=8)
    t.hits(I.snap, ".... x... .... x...", bars=8)
    t = s.track("rice", "drive", -32.0, pan=0.32, eq=(("hp", 1200.0),), box=-18, lag=-0.003)
    t.hits(I.shaker, "o-x- o-x- o-x- o-xo", bars=16)
    t = s.track("foil", "drive", -33.5, pan=-0.34, eq=(("hp", 3000.0),), box=-20)
    t.hits(I.hat, "..x. ..x. ..x. ..x-", bars=16, foil=0.5)
    t.hits(I.hat, ".... .... .... ..o.", at=28, bars=1, open=0.8)
    t = s.track("tubes", "drive", -28.0, eq=(("hp", 80.0),), box=-12, room=-18)
    for at in (28, 60):
        for b, f, p in ((2.5, 196, -0.4), (2.75, 165, -0.2), (3.0, 131, 0.1), (3.5, 98, 0.35)):
            t.add(I.tom(0.8, int(b * 4), f=f), t._at(at + b), pan=p)
    bass = line("""
        C2:1 .:.5 C2,:.25 E2:.25 G2:.5 A2 G2 E2 | C2:1 .:.75 C3,:.25 C2:.5 .:.5 G1 A1 | F2:1 .:.5 F2,:.25 A2:.25 C3:.5 D3 C3 A2 | F2:1 .:.75 F2,:.25 F2:.5 .:.5 E2 G2 |
        A1:1 .:.5 A1,:.25 C2:.25 E2:.5 G2 E2 C2 | B1:1 .:.75 B1,:.25 D2:.5 .:.5 G2 E2 | F2:1 .:.5 F2,:.25 G2:.25 A2:.5 C3 A2 F2 | G2:1 .:.75 G1,:.25 G1:.5 .:.5 G2 G1 |
        A1:.75 A2,:.25 .:.5 A1:.25 B1 C2:.5 E2 C2 B1 | E2:1 .:.75 E2,:.25 G2:.5 .:.5 G2 E2 | F2:.75 F2,:.25 .:.5 F2:.25 G2 A2:.5 C3 A2 F2 | E2:1 .:.75 E2,:.25 G2:.5 .:.5 E2 C2 |
        D2:.75 D3,:.25 .:.5 D2:.25 E2 F2:.5 A2 F2 D2 | E2:1 .:.75 E2,:.25 G2:.5 .:.5 E2 G2 | F2:1 .:.5 F2,:.25 G2 A2:.5 C3 A2 F2 | G2:1 .:.5 G1,:.25 G1 .:.5 G1:.5 A1 B1 |""", 0.8)
    t = s.track("band", "drive", -20.5, eq=(("hp", 36.0), ("peak", 95.0, 0.9, 1.0), ("peak", 260.0, 1.0, -1.5)), width=0.15, drive=0.9, duck=2.5, box=-20, feel=0.004, lag=0.003)
    t.notes(I.rubber, bass, held=0.92)
    # -- sky
    tune = line(DEAR, 0.74) + shift(line("""E5:1.5 G5:.5 A5:2 | B5:1.5 A5:.5 G5:2 | E5:1.5 G5:.5 C6:2 | B5:1 G5 E5:2 |
        F5:1.5 A5:.5 D6:1 C6 | B5:1.5 D6:.5 G5:2 | A5:1 G5:.5 A5 C6:1 A5 | D6:1.5 C6:.5 G5:1 C5:.5 D5 |""", 0.74), 32)
    t = s.track("whistle", "sky", -20.5, pan=0.12, eq=(("hp", 350.0), ("peak", 1100.0, 0.8, -1.0)), plate=-12, hall=-15, echo=(1.5, 0.3, -17.0), lag=0.008)
    t.phrase(I.whistle, tune)
    # the second time round somebody on another roof joins in, an octave higher
    t = s.track("sparrow", "sky", -27.0, pan=-0.38, eq=(("hp", 700.0), ("peak", 2200.0, 0.8, -2.0)), plate=-9, hall=-10, echo=(1.5, 0.3, -14.0), lag=0.022)
    t.phrase(I.whistle, shift([q for q in tune if q[0] >= 32.0], up=12, v=0.9), air=0.7)
    t = s.track("melodica", "sky", -23.5, pan=-0.06, eq=(("hp", 220.0), ("peak", 2600.0, 0.7, 2.0)), plate=-13, hall=-18, lag=0.012)
    t.phrase(I.melodica, shift(tune, up=-12, v=0.95))
    air = bars("""G4 C5 D5 | G4 C5 E5 | G4 A4 C5 | A4 C5 E5 | G4 A4 E5 | G4 B4 D5 | A4 C5 D5 | A4 C5 D5 |
                  G4 A4 E5 | G4 B4 E5 | A4 C5 E5 | G4 D5 E5 | A4 C5 D5 | B4 D5 G5 | A4 C5 E5 | C5 D5 G5""")
    t = s.track("lamps", "sky", -27.5, eq=(("hp", 260.0), ("peak", 500.0, 0.8, -1.5)), duck=2.5, hall=-12, after=shimmer())
    t.notes(I.pad, hold(air, v=0.7), attack=0.45, release=0.9, cuts=(700.0, 1700.0, 4200.0))
    t = s.track("glasses", "sky", -32.0, eq=(("hp", 700.0),), plate=-10, hall=-14, echo=(0.75, 0.4, -10.0))
    t.notes(I.celesta, arp([[m + 12 for m in c] for c in air], (0, None, 2, 1, None, 3, 2, None, 4, None, 3, 2, None, 1, 2, None), v=0.6, accent=(1.0, 0.7, 0.85, 0.7)), wander=0.5)
    t = s.track("curtain", "sky", -36.0, eq=(("hp", 900.0),), hall=-12, feel=0.0)
    for at in (32, 64):
        t.add(I.swell(0.8, 0, length=2.2), s.clock(at) - 2.2)
        t.add(I.crash(0.7, at % 7, length=2.2), s.clock(at))
    return s


def under(chords, steps, v=0.5, beats=4.0, let=True):
    """A hand rolling through chords: steps [(beat, degree, loudness), ...]. let: notes ring to the end of the bar."""
    out = []
    for i, c in enumerate(chords):
        for a, k, q in steps[i % len(steps)] if isinstance(steps[0], list) else steps:
            if k < len(c):
                out.append((i * beats + a, (beats - a) if let else 0.5, c[k], v * q))
    return out


def title():
    """C major, 84. A child finds the eight notes on a music box, a piano answers, and then the piano knows the tune.
    The last scale runs down, not up, and its final C is the first note of the loop: every flight lands where it began."""
    s = Song("title", 84, 16, feel=0.009, tape=(0.7, 5.0, 1.0, 14000.0), loud=-16.0)
    # -- base
    box = line("""C5:1 D5 E5 F5 | G5 A5, B5!:2 | C6!:3 .:1 | .:4 | .:2 C5,:.5 D5, E5 F5 | G5:1 A5, B5!:2 | C6!:3 .:1 | .:4 |
        .:.5 E6,,:1 G6,, D6,, G6,,:.5 | .:.5 D6,,:1 G6,, B5,, G6,,:.5 | .:.5 E6,,:1 A6,, C6,, E6,,:.5 | .:.5 E6,,:1 G6,, B5,, G6,,:.5 |
        .:.5 F6,,:1 A5,, A6,, C6,,:.5 | .:.5 E6,,:1 G6,, C6,, G6,,:.5 | C6:1 B5, A5, G5 | F5 E5, D5:2 |""", 0.72)
    t = s.track("comb", "base", -21.0, pan=0.12, eq=(("hp", 220.0), ("peak", 900.0, 0.7, -1.5), ("hs", 2500.0, 0.6, 3.0)), box=-15, plate=-13, hall=-20, feel=0.013,
                echo=(1.5, 0.3, -19.0))
    t.notes(I.music_box, box, ring=0.5, wander=0.06)
    left = bars("""C3 G3 C4 D4 | B2 G3 D4 G4 | A2 E3 G3 C4 | F2 C3 A3 E4 | D3 A3 C4 F4 | G2 D3 B3 E4 | E3 G3 C4 D4 | F2 C3 A3 G4 |
                   C3 G3 D4 E4 | B2 G3 D4 G4 | A2 E3 G3 C4 | G2 D3 B3 E4 | F2 C3 A3 G4 | E3 G3 C4 E4 | D3 A3 C4 F4 | G2 D3 A3 C4""")
    roll = [(0, 0, 1.0), (0.5, 1, 0.62), (1.0, 2, 0.75), (1.5, 3, 0.70), (2.5, 2, 0.55), (3.0, 1, 0.5)]
    t = s.track("piano", "base", -22.5, pan=-0.06, eq=(("hp", 58.0), ("peak", 230.0, 0.9, -2.5), ("hs", 1600.0, 0.6, 3.0)), box=-18, plate=-14, hall=-19, wow=3.0)
    t.notes(I.felt, under(left, [roll, roll, roll, [(0, 0, 1.0), (0.5, 1, 0.62), (1.0, 2, 0.75), (1.5, 3, 0.70), (3.0, 2, 0.5)]], v=0.44))
    answer = line(""".:4 | .:4 | .:2 C5,:.5 D5 G5:1 | E5:1 D5,:3 | .:4 | .:4 | .:2 C5,:.5 D5 A5:1 | G5:1 E5,:2 D5,:.5 .:.5 |""", 0.60)
    song = line("G5:3 E5:1 | D5:3 C5:.5 D5 | A5:3 G5:1 | E5:3 E5:.5 F5 | C6:2 B5:1 A5 | G5:4 | F5:1.5 E5:.5 D5:1 A4 | D5:3.5 .:.5 |", 0.62)
    pick = [(31.0, 0.5, 72, 0.42), (31.5, 0.5, 74, 0.5)]
    t = s.track("hand", "base", -21.0, pan=0.02, eq=(("hp", 180.0), ("hs", 1500.0, 0.6, 3.5)), box=-18, plate=-13, hall=-17, wow=3.0)
    t.notes(I.felt, answer[:-1] + pick + shift(song, 32), held=1.02)
    t = s.track("warmth", "base", -33.0, eq=(("hp", 160.0), ("lp", 2600.0)), hall=-10, after=breathing(0.3, 16.0))
    t.notes(I.pad, hold(bars("""G3 C4 D4 | G3 D4 G4 | G3 C4 E4 | A3 C4 E4 | A3 C4 F4 | B3 D4 E4 | G3 C4 D4 | A3 C4 G4 | G3 D4 E4 | G3 D4 G4 |
        G3 C4 E4 | G3 B3 E4 | A3 C4 G4 | G3 C4 E4 | A3 C4 F4 | G3 C4 D4""")), attack=0.9, release=1.2, cuts=(400.0, 800.0, 1500.0))
    s.track("needle", "base", -46.0, feel=0.0).add(I.crackle(s.n, "title", rate=9.0), 0)
    # -- drive: a heart, a broom, a rubber band
    t = s.track("heart", "drive", -23.5, eq=(("hp", 36.0), ("peak", 300.0, 1.0, -3.0)), width=0.0, box=-18, room=-22, feel=0.003)
    t.hits(I.kick, "X.o. .... x.-. .... X.o. .... x.-. ..-.", bars=16, is_kick=True, low=47.0, length=0.26, click=0.5, sweep_to=0.7)
    t = s.track("broom", "drive", -30.0, pan=0.12, eq=(("hp", 350.0),), box=-12, plate=-16, lag=0.006)
    t.hits(I.brush, ".... x... .... x..-", bars=16, length=0.17)
    t.hits(I.snare, ".... o... .... o...", bars=16, v=0.7, paper=1.2, tone=1.12)
    t.hits(I.tap, "...- ..-. .-.. ..-.", bars=16, f=520.0, pan=-0.35)
    for at in (28, 60):
        t.hits(I.tom, ".... ..-. o..- o.x.", at=at, f=131.0, v=0.7, pan=0.25)
        t.hits(I.tap, ".... .... .o-. .oxo", at=at, f=430.0, v=0.8, pan=0.1)
    t = s.track("rice", "drive", -34.0, pan=-0.28, eq=(("hp", 1500.0),), box=-18)
    t.hits(I.shaker, "o.-. o.-. o.-. o.--", bars=16)
    low = line("""C2:1.5 G2,:.5 C3,:1.5 C2,:.5 | B1:1.5 G2,:.5 D3,:1.5 B1,:.5 | A1:1.5 E2,:.5 A2,:1.5 G2,:.5 | F2:1.5 C3,:.5 F2,:1 E2,:.5 F2, |
        D2:1.5 A2,:.5 D3,:1.5 A1,:.5 | G1:1.5 D2,:.5 G2,:1 A1,:.5 B1, | E2:1.5 G2,:.5 C3,:1.5 E2,:.5 | F2:1.5 A2,:.5 G2:1.5 G1,:.5 |
        C2:1.5 G2,:.5 C3,:1.5 C2,:.5 | B1:1.5 G2,:.5 D3,:1.5 B1,:.5 | A1:1.5 E2,:.5 A2,:1.5 A1,:.5 | G1:1.5 D2,:.5 G2,:1.5 E2,:.5 |
        F2:1.5 C3,:.5 F2,:1.5 F2,:.5 | E2:1.5 G2,:.5 C3,:1.5 E2,:.5 | D2:1.5 A2,:.5 F2,:1 E2,:.5 D2, | G1:1.5 D2,:.5 G2,:1 A1,:.5 B1, |""", 0.85)
    t = s.track("band", "drive", -22.5, eq=(("hp", 38.0), ("peak", 240.0, 1.0, -1.5)), width=0.1, box=-20, duck=1.5)
    t.notes(I.rubber, low, held=0.95)
    t = s.track("thumbs", "drive", -27.0, pan=-0.3, eq=(("hp", 180.0), ("hs", 1800.0, 0.6, 3.0)), box=-14, plate=-16, duck=1.5)
    t.notes(I.kalimba, arp(left, (2, None, 3, 2, None, 3, 1, None, 2, None, 3, None, 2, 3, None, 1), v=0.5, accent=(1.0, 0.7, 0.85, 0.75)))
    # -- sky
    whistle = line(""".:4 | .:4 | E6:1.5 D6:.5 C6:1 B5 | A5:3.5 .:.5 | .:4 | .:2 B5:1 D6 | E6:2 D6:1 C6 | A5:1.5 B5:.5 G5:1 C5:.5 D5 |
        G5:3 E5:1 | D5:3 C5:.5 D5 | A5:3 G5:1 | E5:3 E5:.5 F5 | C6:2 B5:1 A5 | G5:4 | F5:1.5 E5:.5 D5:1 A4 | D5:3.5 .:.5 |""", 0.72)
    t = s.track("whistle", "sky", -21.0, pan=0.14, eq=(("hp", 350.0),), plate=-11, hall=-13, lag=0.010)
    t.phrase(I.whistle, whistle)
    alto = line(""".:4 | .:4 | .:4 | .:4 | .:4 | .:4 | .:4 | .:4 | E5:3 C5:1 | B4:3 A4:.5 B4 | C5:3 E5:1 | B4:4 | A5:2 G5:1 F5 | E5:4 | A4:1.5 C5:.5 A4:1 F4 | A4:2 G4:1.5 .:.5 |""", 0.6)
    t = s.track("fiddles", "sky", -27.0, eq=(("hp", 200.0), ("hs", 2500.0, 0.6, 1.5)), plate=-14, hall=-11)
    t.phrase(I.solo_strings, [n for n in alto if n])
    high = bars("""G4 C5 D5 | G4 B4 D5 | A4 C5 E5 | A4 C5 E5 | A4 C5 D5 | G4 D5 E5 | G4 C5 D5 | A4 C5 G5 | G4 C5 E5 | G4 B4 D5 | A4 C5 E5 | G4 D5 E5 | A4 C5 G5 | G4 C5 E5 | A4 C5 D5 | A4 C5 D5""")
    t = s.track("windows", "sky", -27.5, eq=(("hp", 240.0), ("peak", 480.0, 0.8, -2.0)), hall=-9, after=shimmer())
    t.notes(I.choir, hold(high, v=0.7), attack=0.8, release=1.1, aah=0.45)
    t = s.track("stars", "sky", -31.0, eq=(("hp", 700.0),), plate=-10, hall=-12, echo=(0.75, 0.42, -9.0))
    t.notes(I.celesta, arp([[m + 12 for m in c] for c in high], (0, None, 1, None, 2, None, 3, None, 2, None, 4, None, 3, None, 1, None), v=0.55, accent=(1.0, 0.8)), wander=0.55)
    return s


def mixtape():
    """B flat, 118. A house record that somebody copied from tape to tape until it learned to dream."""
    s = Song("mixtape", 118, 24, swing=0.525, feel=0.003, tape=(1.0, 6.0, 1.8, 13500.0))
    loop = "G3 Bb3 D4 F4 | G3 Bb3 D4 F4 | A3 C4 D4 G4 | A3 C4 F4 G4 | Bb3 D4 F4 G4 | Bb3 D4 F4 A4 | Bb3 C4 Eb4 G4 | Bb3 C4 D4 F4 |"
    chords = bars(loop * 2 +
                  "Eb3 G3 Bb3 C4 | G3 Bb3 C4 D4 | F3 A3 C4 F4 | F3 A3 D4 F4 | G3 Bb3 D4 F4 | G3 Bb3 D4 G4 | F3 Bb3 C4 G4 | F3 A3 C4 G4")
    roots = "Eb2 Eb2 F2 F2 G2 G2 C2 D2 Eb2 Eb2 F2 F2 G2 G2 C2 D2 C2 C2 D2 D2 Eb2 Eb2 F2 F2".split()
    kick = "X... X... X... X... X... X... X... X..o"
    # -- base
    riff = line("""
        Bb4:.75 D5 F5:.5 G5!:.75 F5 D5:.5 | C5:.75 D5 F5:.5 D5!:.75 C5 Bb4:.5 | C5:.75 D5 F5:.5 G5!:.75 F5 D5:.5 | C5:.75 D5 F5:.5 G5!:.75 A5 F5:.5 |
        Bb4:.75 D5 F5:.5 A5!:.75 G5 F5:.5 | D5:.75 F5 G5:.5 F5!:.75 D5 C5:.5 | Bb4:.75 Eb5 F5:.5 G5!:.75 F5 Eb5:.5 | C5:.75 D5 Bb4:.5 G4!:.75 F4 .:.5 |""", 0.68)
    turn_ = line("""
        G4:.75 Bb4 D5:.5 Eb5!:.75 D5 Bb4:.5 | G4:.75 Bb4 D5:.5 G5!:.75 F5 D5:.5 | A4:.75 C5 D5:.5 F5!:.75 D5 C5:.5 | A4:.75 C5 D5:.5 A5!:.75 G5 F5:.5 |
        Bb4:.75 D5 F5:.5 G5!:.75 F5 D5:.5 | Bb4:.75 D5 G5:.5 Bb5!:.75 A5 G5:.5 | F5:.75 G5 C5:.5 F5!:.75 G5 C6:.5 | A5:.75 G5 F5:.5 C5!:.75 F4 G4:.5 |""", 0.68)
    t = s.track("blips", "base", -22.0, eq=(("hp", 240.0), ("peak", 900.0, 0.8, -1.0)), wow=3.0, box=-22, plate=-15, duck=2.0, echo=(0.75, 0.42, -11.0))
    t.notes(I.blip, riff + shift(riff, 32) + shift(turn_, 64), cuts=(420.0, 1000.0, 2300.0, 5000.0), sharp=0.12, ring=0.32, pan=-0.05)
    t = s.track("cassette", "base", -23.0, eq=(("hp", 140.0), ("peak", 380.0, 0.9, -2.5), ("hs", 1800.0, 0.6, 2.5)), drive=1.2, wow=5.0, box=-24, plate=-14, duck=3.0,
                after=suitcase(0.3, 2.0))
    t.notes(I.tines, strike(chords, [(0, 0.7, 1.0), (1.5, 1.0, 0.8), (3.25, 0.7, 0.62)], [(0, 0.7, 0.9), (1.5, 0.5, 0.75), (2.5, 1.3, 0.85)], v=0.60), strum=0.006)
    t = s.track("haze", "base", -27.0, eq=(("hp", 170.0), ("peak", 420.0, 0.8, -2.0)), hall=-14, duck=3.5, after=shimmer(0.003, 0.4, 0.6))
    t.notes(I.pad, hold(chords, v=0.7), attack=0.35, release=0.8, cuts=(500.0, 1200.0, 3000.0), spread=10.0)
    t = s.track("reel", "base", -26.5, eq=(("hp", 40.0), ("lp", 700.0)), width=0.2, duck=3.0)
    t.notes(I.synth_bass, [(i * 4 + a, d, chord(r)[0], q) for i, r in enumerate(roots) for a, d, q in ((0.0, 1.4, 0.5), (1.5, 1.0, 0.4), (3.0, 0.8, 0.4))], cuts=(110.0, 190.0, 320.0, 600.0))
    t = s.track("capstan", "base", -36.0, pan=0.25, eq=(("hp", 400.0),), box=-14, plate=-20)
    t.hits(I.tick, "..-. ..-. ..-. ..o.", bars=24, f=1900.0)
    t.hits(I.snap, ".... x... .... x...", bars=24, v=0.8, pan=-0.15)
    s.track("needle", "base", -47.0, feel=0.0).add(I.crackle(s.n, "mixtape", rate=4.0, hiss=0.016), 0)
    # -- drive
    t = s.track("kick", "drive", -19.5, eq=(("hp", 36.0), ("peak", 58.0, 1.0, 1.5), ("peak", 300.0, 1.0, -3.0), ("peak", 3200.0, 0.9, 3.0)), width=0.0, box=-24, feel=0.001)
    t.hits(I.kick, kick, bars=24, is_kick=True, low=49.0, length=0.21, click=1.5)
    t = s.track("clap", "drive", -26.5, eq=(("hp", 420.0),), box=-14, plate=-13, feel=0.002)
    t.hits(I.clap, ".... X... .... X...", bars=24)
    t.hits(I.snare, ".... X... .... X...", bars=24, v=0.8, tone=1.1, length=0.12)
    t.hits(I.snare, "................ ............x.xx", at=56, bars=2, v=0.7, tone=1.25, length=0.09)
    t.hits(I.snare, "................ ........x.x.xxxX", at=88, bars=2, v=0.7, tone=1.25, length=0.09)
    t = s.track("foil", "drive", -30.0, pan=0.12, eq=(("hp", 3500.0),), box=-24, plate=-24, feel=0.002)
    t.hits(I.hat, "..x. ..x. ..x. ..x.", bars=24, open=0.42, foil=0.45)
    t.hits(I.hat, "o.-o o.-- o.-o o.--", bars=24, foil=0.3, tone=1.1, pan=-0.2)
    t = s.track("rice", "drive", -33.0, pan=-0.35, eq=(("hp", 1500.0),), box=-20)
    t.hits(I.shaker, "o-x- o-x- o-x- o-xo", bars=24)
    t = s.track("boxes", "drive", -29.5, pan=0.3, eq=(("hp", 180.0),), box=-12, plate=-20)
    t.hits(I.tap, "...x ..x. .... .x.. ...x ..x. ..o. .x.x", bars=24, f=560.0)
    t.hits(I.tom, ".... .... .... .... .... .... ..x. x...", at=0, bars=24, f=147.0, v=0.7, pan=-0.3)
    bounce = []
    for i, r in enumerate(roots):
        m = chord(r)[0] - (12 if r in ("F2", "G2") else 0)
        five = m + (8 if r == "D2" and i < 16 else 7)     # B flat over D: the sixth, not the fifth
        for a, d, k, q in (((0.5, 0.25, m, .8), (0.75, 0.25, m, .6), (1.5, 0.25, m + 12, .85), (1.75, 0.25, m, .6), (2.5, 0.25, m, .8), (2.75, 0.25, m, .6), (3.25, 0.25, m + 12, .7), (3.5, 0.25, five, .8), (3.75, 0.25, m + (12 if r in ("Eb2", "D2") else 10), .55)) if i % 2 == 0 else
                           ((0.5, 0.25, m, .8), (0.75, 0.25, m + 12, .6), (1.25, 0.25, m, .7), (1.5, 0.25, m, .8), (2.25, 0.25, m + 12, .75), (2.5, 0.25, m, .8), (3.0, 0.5, m, .8), (3.5, 0.5, five, .75))):
            bounce.append((i * 4 + a, d, k, q))
    t = s.track("bass", "drive", -20.0, eq=(("hp", 36.0), ("peak", 230.0, 1.0, -1.5), ("hs", 900.0, 0.6, 2.5)), width=0.0, duck=3.5, feel=0.002)
    t.notes(I.synth_bass, bounce, held=0.95)
    t = s.track("stabs", "drive", -25.5, eq=(("hp", 260.0), ("peak", 2600.0, 0.8, 1.5)), plate=-14, duck=4.0, echo=(0.75, 0.35, -15.0))
    t.notes(I.stab, strike([[m + 12 if m < 57 else m for m in c] for c in chords], [(0.75, 0.3, 0.9), (1.5, 0.3, 0.8), (2.5, 0.3, 0.9), (3.25, 0.3, 0.8)], [(0.75, 0.3, 0.9), (1.5, 0.3, 0.8), (2.75, 0.6, 1.0)], v=0.7))
    # -- sky
    tune = shift(line(DEAR, 0.78), up=-2)[:-2] + shift(line("""
        G5:1.5 F5:.5 D5:1 F5 | G5:1.5 Bb5:.5 F5:2 | A5:1.5 G5:.5 F5:1 G5 | C6:1.5 A5:.5 G5:2 | Bb5:1.5 A5:.5 G5:1 F5 | D5:1.5 F5:.5 G5:2 | F5:1.5 A5:.5 C6:1 A5 | G5:1 F5 D5 C5 |
        Eb5:1.5 G5:.5 Bb5:2 | D6:1.5 C6:.5 Bb5:2 | A5:1.5 C6:.5 F5:2 | A5:1 C6 D6:2 | D6:1.5 Bb5:.5 G5:2 | F5:1 G5 Bb5 D6 | C6:4 | A5:2 .:1 Bb4:.5 C5 |""", 0.78), 32)
    t = s.track("lead", "sky", -18.5, eq=(("hp", 260.0), ("peak", 3000.0, 0.8, 1.5)), wow=4.0, plate=-13, hall=-17, duck=2.0, echo=(0.75, 0.38, -12.0))
    t.phrase(I.lead, tune)
    wide = [[m + 12 for m in c[1:]] for c in chords]
    t = s.track("voices", "sky", -26.5, eq=(("hp", 280.0), ("peak", 600.0, 0.8, -1.5)), hall=-11, duck=4.0, after=shimmer())
    t.notes(I.choir, hold(wide, v=0.7), attack=0.3, release=0.7, aah=0.75)
    t = s.track("lights", "sky", -29.5, eq=(("hp", 600.0),), plate=-14, duck=3.0, echo=(0.75, 0.45, -8.0))
    t.notes(I.blip, arp([[m + 12 for m in c] for c in chords], (0, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 5, 4, 3, 2, 1), v=0.6, accent=(1.0, 0.6, 0.8, 0.65)), kind="saw", wander=0.6,
            cuts=(700.0, 1700.0, 3600.0, 7000.0), sharp=0.07, ring=0.16)
    t = s.track("rush", "sky", -34.0, eq=(("hp", 700.0),), hall=-12, feel=0.0)
    for at in (32, 64, 96):
        t.add(I.swell(0.9, 1, length=3.0), s.clock(at) - 3.0)
        t.add(I.crash(0.8, at % 5, length=2.4), s.clock(at))
    return s


def market():
    """C minor, 96, lazy sixteenths. Steam, tin and neon after midnight: a wire lute argues with the bottles, and the horn
    plays the tune twice, first in the minor, then in the major, the way the same street looks different walking home."""
    s = Song("market", 96, 16, swing=0.60, feel=0.006, tape=(0.9, 2.0, 0.6, 15000.0))
    chords = bars("""Eb3 G3 Bb3 C4 | Eb3 G3 A3 D4 | Eb3 G3 Bb3 C4 | Eb3 A3 C4 F4 | Eb3 G3 Bb3 C4 | D3 F3 Bb3 C4 | Eb3 Ab3 C4 Eb4 | F3 B3 D4 G4 |
                     Eb3 G3 Bb3 C4 | D3 Ab3 C4 F4 | Eb3 G3 Bb3 D4 | F3 Bb3 D4 | Eb3 G3 C4 Eb4 | F3 Ab3 C4 D4 | Eb3 Ab3 C4 Eb4 | F3 B3 D4 G4""")
    roots = "C2 F2 C2 F2 Ab1 G1 F2 G1 Ab1 Bb1 C2 G1 Ab1 Bb1 F2 G1".split()
    # -- base
    riff = line("""
        C4:.5 C4,:.25 Eb4 F4!:.75 Eb4:.25 C4:.5 Bb3 C4 . | .:.5 [A3 Eb4]:.25 [A3 Eb4], .:.5 G4!:.5 F4:.25 Eb4 C4:.5 Eb4 F4 |
        C4:.5 C4,:.25 Eb4 F4!:.75 G4:.25 Bb4:.5 G4 F4 Eb4 | .:.5 [A3 Eb4]:.25 [A3 Eb4], .:.5 C5!:.75 Bb4:.25 G4:.5 F4:.25 Eb4 C4:.5 |
        C4:.5 Eb4,:.25 G4 Bb4!:.75 G4:.25 Eb4:.5 C4 Eb4 . | .:.5 D4,:.25 F4 G4!:.75 F4:.25 D4:.5 Bb3 C4:.25 D4 F4:.5 |
        C4:.5 Eb4,:.25 F4 Ab4!:.75 F4:.25 Eb4:.5 C4 Eb4 F4 | [B3 F4]:.5 .:.25 [B3 F4], Bb4!:.75 G4:.25 F4 D4 B3:.5 G3 B3 |
        [Eb4 C5]!:.75 [C4 G4]:.25 .:.5 [Eb4 Bb4] [C4 G4] Eb4:.25 G4 Bb4:.5 C5 | [D4 Bb4]!:.75 [F4 C5]:.25 .:.5 [D4 Bb4] [C4 Ab4] F4:.25 Ab4 C5:.5 Bb4 |
        [Bb3 G4]!:.75 [D4 Bb4]:.25 .:.5 [G4 D5] [D4 Bb4] C4:.25 Eb4 G4:.5 Bb4 | [D4 Bb4]!:.75 [D4 F4]:.25 .:.5 [Bb3 G4] [Bb3 F4] D4:.25 F4 G4:.5 F4 |
        [Eb4 C5]!:.75 [G4 Eb5]:.25 .:.5 [Eb4 C5] [C4 G4] Eb4:.25 G4 C5:.5 Eb5 | [D4 Bb4]!:.75 [F4 D5]:.25 .:.5 [D4 Bb4] [C4 Ab4] Bb3:.25 D4 F4:.5 Ab4 |
        [Ab3 F4]!:.75 [C4 Ab4]:.25 .:.5 [Eb4 C5] [C4 Ab4] F4:.25 Ab4 C5:.5 Eb5 | [B3 F4]:.5 D4,:.25 F4 B4!:.5 D5 F5 D5:.25 B4 Bb4 G4 F4 D4 |""", 0.72)
    t = s.track("lute", "base", -20.5, pan=-0.12, eq=(("hp", 130.0), ("peak", 2400.0, 0.8, 1.0)), box=-14, plate=-18, drive=0.7, echo=(0.75, 0.25, -20.0))
    t.notes(I.lute, riff, held=1.15, strum=0.010)
    t = s.track("straws", "base", -25.0, eq=(("hp", 120.0), ("peak", 350.0, 0.8, -2.0), ("hs", 2200.0, 0.6, 2.0)), plate=-15, room=-18,
                after=lambda x, s: suitcase(0.22, 0.25)(chorus(x, 0.0012, 0.9, 0.5, "leslie"), s))
    t.notes(I.organ, hold(chords, v=0.55), held=0.99)
    jug = [(i * 4 + a, d, chord(r)[0] + (12 if chord(r)[0] < 41 else 0), q) for i, r in enumerate(roots) for a, d, q in ((0, 0.9, 0.8), (1.75, 0.35, 0.5), (2.5, 0.9, 0.65))]
    t = s.track("jug", "base", -25.0, eq=(("hp", 62.0), ("lp", 2400.0)), width=0.2, box=-14, pan=0.05)
    t.notes(I.bottle, jug, held=0.95)
    bottles = []
    for i, c in enumerate(bars("""G5 Bb5 C6 Eb6 | G5 A5 C6 Eb6 | G5 Bb5 C6 Eb6 | A5 C6 D6 Eb6 | G5 Bb5 C6 Eb6 | F5 Bb5 C6 D6 | Ab5 C6 Eb6 F6 | F5 G5 B5 D6 |
                                 G5 Bb5 C6 Eb6 | F5 Bb5 C6 D6 | G5 Bb5 C6 Eb6 | F5 G5 Bb5 D6 | G5 C6 Eb6 G6 | F5 Bb5 D6 F6 | Ab5 C6 Eb6 F6 | F5 G5 B5 D6""")):
        for a, k, q in ((0.5, 0, .5), (1.25, 1, .7), (1.75, 2, .55), (2.5, 3, .8), (3.0, 2, .45), (3.75, 1, .6)):
            bottles.append((i * 4 + a, 0.25, c[k], q))
    t = s.track("bottles", "base", -31.0, pan=0.38, eq=(("hp", 500.0),), box=-14, plate=-15, echo=(0.75, 0.3, -15.0))
    for a, d, m, q in bottles:
        t.add(I.clink(q, int(a * 4), m=float(m), length=0.4), t._at(a), pan=0.38 + 0.3 * (m % 3 - 1))
        s.score.append(("base", "bottles", a, 0.3, m, q))
    t = s.track("pan", "base", -36.5, pan=-0.35, eq=(("hp", 1800.0),), box=-18, plate=-22)
    t.hits(I.sizzle, "..-. .... ..x. .... ..-. ...- ..x. ....", bars=16, length=0.26)
    fry = np.stack([I.noise(s.n, "fry", c) for c in range(2)]) * (0.55 + 0.45 * np.stack([slow(s.n, 3.0, "fry", c, parts=6) for c in range(2)])) ** 2
    s.track("oil", "base", -47.0, eq=(("hp", 3500.0, 0.7), ("lp", 9500.0, 0.6)), feel=0.0).add(fry * 0.1 + I.crackle(s.n, "market", rate=26.0, hiss=0.0) * 1.4, 0)
    # -- drive
    t = s.track("kick", "drive", -21.0, eq=(("hp", 38.0), ("peak", 66.0, 1.0, 1.5), ("peak", 320.0, 1.0, -2.5)), width=0.0, box=-20, feel=0.002)
    t.hits(I.kick, "X..o .... ..X. .-.. X..o ..x. ..X. ..o.", bars=16, is_kick=True, low=53.0, length=0.20)
    t = s.track("tins", "drive", -26.5, pan=0.04, eq=(("hp", 170.0),), box=-12, plate=-18, lag=0.008, feel=0.003)
    t.hits(I.snare, ".... X..- .-.. X... .... X..- .--. X.-o", bars=16, tone=1.08, length=0.13)
    t.hits(I.can, ".... x... .... x... .... x... .... x..o", bars=16, v=0.55)
    t = s.track("steam", "drive", -32.0, pan=-0.25, eq=(("hp", 2600.0),), box=-20)
    t.hits(I.hat, "x.o- x.o- x.o- x.oo", bars=16, foil=0.15, tone=0.95)
    t.hits(I.hat, "..x. .... ..x. ....", bars=16, open=0.5, foil=0.25, v=0.8, pan=0.2)
    t = s.track("rice", "drive", -34.0, pan=0.42, eq=(("hp", 1500.0),), box=-18)
    t.hits(I.shaker, "-.x- -.x- -.x- -.xo", bars=16, tone=0.85)
    t = s.track("corks", "drive", -28.0, eq=(("hp", 120.0),), box=-12, plate=-22)
    for i in range(16):
        for a, m, p in ((1.5, 60, -0.5), (3.25, 67, 0.1), (3.5, 63, 0.45)) if i % 2 == 0 else ((0.75, 67, 0.3), (1.5, 63, -0.4), (2.75, 60, -0.1), (3.5, 55, 0.4), (3.75, 58, 0.5)):
            t.add(I.pok(0.75, i + int(a * 4), m=float(m)), t._at(i * 4 + a), pan=p)
    for at in (28, 60):
        for b, m, p in ((2.0, 67, -0.5), (2.5, 63, -0.25), (2.75, 60, 0.0), (3.0, 58, 0.2), (3.5, 55, 0.4), (3.75, 48, 0.5)):
            t.add(I.pok(0.9, int(b * 4), m=float(m)), t._at(at + b), pan=p)
            t.add(I.tom(0.5, int(b * 4), f=float(I.hz(m - 12))), t._at(at + b), pan=p * 0.6)
    bass = line("""
        C2:.75 C2,:.25 .:.5 Eb2 .:.25 F2 G2:.5 Bb2 G2 | F2:.75 F2,:.25 .:.5 A2 .:.25 C3 D3:.5 C3 A2 | C2:.75 C3,:.25 .:.5 G2 .:.25 Eb2 F2:.5 G2 Bb1 | F2:.75 F2,:.25 .:.5 Eb2 .:.25 D2 Eb2:.5 F2 G2 |
        Ab1:.75 Ab1,:.25 .:.5 C2 .:.25 Eb2 G2:.5 Eb2 C2 | G1:.75 G1,:.25 .:.5 Bb1 .:.25 D2 F2:.5 D2 Bb1 | F2:.75 F2,:.25 .:.5 Ab2 .:.25 G2 F2:.5 Eb2 D2 | G1:.75 G2,:.25 .:.5 F2 .:.25 D2 B1:.5 D2 B1 |
        Ab1:.75 Ab2,:.25 .:.5 G2 .:.25 Eb2 C2:.5 Eb2 Ab1 | Bb1:.75 Bb2,:.25 .:.5 Ab2 .:.25 F2 D2:.5 F2 Bb1 | C2:.75 C3,:.25 .:.5 Bb2 .:.25 G2 Eb2:.5 G2 C2 | G1:.75 G2,:.25 .:.5 F2 .:.25 D2 Bb1:.5 D2 G1 |
        Ab1:.75 Ab2,:.25 .:.5 Eb2 .:.25 G2 Ab2:.5 Eb2 C2 | Bb1:.75 Bb2,:.25 .:.5 F2 .:.25 Ab2 Bb2:.5 F2 D2 | F2:.75 F2,:.25 .:.5 Eb2 .:.25 C2 Ab1:.5 C2 F2 | G1:.75 G1,:.25 .:.5 B1 .:.25 D2 F2:.5 D2 B1 |""", 0.82)
    t = s.track("band", "drive", -20.0, eq=(("hp", 36.0), ("peak", 250.0, 1.0, -1.5), ("hs", 700.0, 0.6, 2.0)), width=0.1, drive=1.1, duck=2.0, box=-20, feel=0.004, lag=0.004)
    t.notes(I.rubber, bass, held=0.9)
    t = s.track("chops", "drive", -28.0, pan=0.22, eq=(("hp", 300.0), ("hs", 1800.0, 0.6, 2.0)), box=-16, plate=-17)
    t.notes(I.organ, strike([[m + 12 for m in c[-3:]] for c in chords], [(0.5, 0.18, 0.8), (1.5, 0.18, 1.0), (2.25, 0.15, 0.6), (3.5, 0.18, 0.9)], [(0.5, 0.18, 0.8), (1.25, 0.15, 0.6), (1.5, 0.3, 1.0), (3.5, 0.18, 0.9)], v=0.8))
    # -- sky
    minor = line("G5:3 Eb5:1 | D5:3 C5:.5 D5 | A5:3 G5:1 | Eb5:3 Eb5:.5 F5 | C6:2 Bb5:1 Ab5 | G5:4 | F5:1.5 Eb5:.5 D5:1 C5 | D5:3 Eb5:.5 F5 |", 0.80)
    major = shift(line(DEAR, 0.84), 32, 3)
    major = major[:-3] + [(60.0, 3.0, 77, 0.80), (63.0, 0.5, 72, 0.72), (63.5, 0.5, 74, 0.76)]
    t = s.track("horn", "sky", -18.0, pan=0.06, eq=(("hp", 180.0), ("peak", 2100.0, 0.7, 2.0)), plate=-12, hall=-17, lag=0.012, echo=(1.5, 0.3, -18.0))
    t.phrase(I.brass, shift(minor + major, up=0), bright=1.0)
    t = s.track("horn2", "sky", -26.0, pan=-0.35, eq=(("hp", 180.0),), plate=-12, hall=-15, lag=0.016)
    under_ = line("""Eb5:3 C5:1 | A4:4 | Eb5:3 D5:1 | C5:3 .:1 | Eb5:2 D5:1 C5 | D5:4 | Ab4:2 Ab4:2 | D5:3 .:1 |
        G5:3 Eb5:1 | D5:4 | G5:3 G5:1 | D5:3 .:1 | G5:2 F5:1 Eb5 | D5:4 | C5:1.5 Eb5:.5 C5:1 Ab4 | B4:3 .:1 |""", 0.62)
    t.phrase(I.brass, under_, bright=0.8, players=1)
    air = bars("""G4 Bb4 C5 Eb5 | G4 A4 D5 | G4 Bb4 C5 Eb5 | A4 C5 Eb5 F5 | Bb4 C5 Eb5 | F4 Bb4 C5 D5 | Ab4 C5 F5 | F4 G4 D5 |
                  G4 Bb4 C5 Eb5 | Ab4 C5 D5 | G4 Bb4 C5 D5 | F4 Bb4 D5 | G4 C5 Eb5 | Ab4 C5 D5 | Ab4 C5 Eb5 | F4 G4 D5""")
    t = s.track("neon", "sky", -28.0, eq=(("hp", 300.0), ("peak", 560.0, 0.8, -2.0)), hall=-12, duck=2.0, after=shimmer())
    glow = [chord({2: "G4 Bb4 C5", 4: "F4 Bb4 C5"}[i]) if i in (2, 4) else c for i, c in enumerate(air)]   # room for the horns, who walk down here
    t.notes(I.pad, hold(glow, v=0.7), attack=0.35, release=0.8, cuts=(700.0, 1700.0, 4000.0))
    t = s.track("strings", "sky", -28.5, pan=-0.1, eq=(("hp", 500.0),), plate=-12, hall=-16, echo=(0.75, 0.35, -11.0))
    t.notes(I.lute, arp(air, (0, None, 1, 2, None, 3, None, 2, 4, None, 3, 2, None, 1, 2, None), v=0.55, accent=(1.0, 0.7, 0.85, 0.7), d=0.3), wander=0.5, tin=0.6)
    t = s.track("curtain", "sky", -36.0, eq=(("hp", 900.0),), hall=-12, feel=0.0)
    for at in (32, 64):
        t.add(I.swell(0.8, 2, length=2.2), s.clock(at) - 2.2)
        t.add(I.crash(0.7, at % 7, length=2.0), s.clock(at))
    return s


def six(text, v=0.8, up=0):
    """A line in 6/8, written in eighths; three eighths are one beat of the clock."""
    return [(a / 3.0, d / 3.0, m, q) for a, d, m, q in line(text, v, up, bar=6.0)]


def harbour():
    """F major, 6/8, 72 dotted. Bubble wrap tide: glasses roll, a squeeze box rocks, and far out something enormous sings."""
    s = Song("harbour", 72, 12, feel=0.008, tape=(0.7, 5.0, 0.8, 14500.0), loud=-15.5)
    chords = bars("""A3 C4 F4 G4 | G3 C4 E4 G4 | F3 A3 C4 E4 | G3 A3 C4 E4 | F3 A3 C4 D4 | F3 A3 C4 F4 | F3 G3 Bb3 D4 | F3 Bb3 C4 G4 |
                     A3 C4 F4 G4 | G3 C4 E4 G4 | F3 A3 C4 D4 | A3 C4 F4 G4 | F3 A3 C4 D4 | G3 A3 C4 E4 | F3 Bb3 D4 F4 | F3 Bb3 C4 D4 |
                     A3 C4 D4 F4 | Bb3 C4 E4 G4 | A3 C4 E4 G4 | A3 C4 D4 F4 | Bb3 D4 F4 G4 | A3 C4 F4 | A3 C4 D4 F4 | G3 Bb3 C4 F4""")
    roots = "F2 E2 D2 A1 Bb1 A1 G1 C2 F2 E2 D2 C2 Bb1 A1 G1 C2 Bb1 C2 A1 D2 G1 A1 Bb1 C2".split()
    # -- base
    t = s.track("glasses", "base", -22.0, eq=(("hp", 200.0), ("peak", 700.0, 0.7, -1.5), ("hs", 1800.0, 0.6, 3.0)), plate=-13, hall=-13, box=-20)
    t.notes(I.glass, arp([c + [c[0] + 12] for c in chords], (0, 1, 3, 4, 3, 1, 0, 2, 3, 4, 2, 3), step=1 / 3, beats=2.0, v=0.58, accent=(1.0, 0.6, 0.72, 0.85, 0.6, 0.7)), wander=0.30, ring=0.2)
    hook = six("""A4:2 C5:1 F5:3 | E5:2 D5:1 C5:3 | D5:2 E5:1 A4:3 | C5:2 G4:1 E4:3 | F4:2 A4:1 D5:3 | C5:2 A4:1 F4:3 | G4:2 A4:1 Bb4:2 D5:1 | C5:5 .:1 |
        A4:2 C5:1 F5:3 | G5:2 E5:1 C5:3 | D5:2 E5:1 F5:3 | A5:2 G5:1 F5:3 | D5:2 F5:1 A5:3 | G5:2 E5:1 C5:3 | Bb4:2 C5:1 D5:2 F5:1 | G5:5 .:1 |
        F5:3 D5 | E5:3 C5 | C5:2 E5:1 G5:3 | F5:2 E5:1 A4:3 | Bb4:2 D5:1 F5:3 | C5:2 F5:1 A5:3 | F5:2 D5:1 C5:2 A4:1 | G4:5 .:1 |""", 0.66)
    t = s.track("squeeze", "base", -21.5, pan=-0.08, eq=(("hp", 200.0), ("peak", 2500.0, 0.8, 1.5)), box=-18, plate=-14, hall=-18, lag=0.01)
    t.notes(I.reed, hook, held=0.97)
    t = s.track("bellows", "base", -26.5, pan=0.1, eq=(("hp", 150.0), ("peak", 420.0, 0.8, -2.0)), plate=-16, hall=-16, after=breathing(0.35, 2.0, 0.55))
    t.notes(I.reed, hold([c[:3] for c in chords], beats=2.0, v=0.45), held=0.99)
    t = s.track("keel", "base", -25.5, eq=(("hp", 45.0), ("lp", 1200.0)), width=0.3, hall=-20)
    t.notes(I.felt, [(i * 2.0, 1.9, chord(r)[0], 0.55) for i, r in enumerate(roots)] + [(i * 2.0 + 1.0, 0.95, chord(r)[0] + 12, 0.35) for i, r in enumerate(roots)])
    t = s.track("far", "base", -35.0, pan=0.35, eq=(("hp", 90.0), ("lp", 1500.0)), hall=-3, sky=-2)
    t.phrase(I.whale, [(6.0, 2.0, 53, .7), (8.0, 3.0, 60, .8), (11.0, 1.0, 57, .6), (12.0, 1.6, 55, .5), (30.0, 2.0, 58, .7), (32.0, 3.5, 53, .8), (35.5, 2.0, 57, .5)])
    tide = np.stack([I.noise(s.n, "tide", c) for c in range(2)]) * 0.1
    k = np.arange(s.n) / s.n
    s.track("tide", "base", -39.0, eq=(("hp", 260.0, 0.6), ("lp", 1900.0, 0.5)), feel=0.0).add(np.stack([tide[c] * (0.12 + (0.5 - 0.5 * np.cos(TAU * (6 * k + 0.12 * c))) ** 2.2) for c in range(2)]), 0)
    # -- drive: the tug boat
    t = s.track("engine", "drive", -22.0, eq=(("hp", 36.0), ("peak", 300.0, 1.0, -3.0)), width=0.0, box=-18, feel=0.003)
    t.hits(I.kick, "X....- x...o.", bars=12, step=1 / 3, is_kick=True, low=49.0, length=0.26, click=0.7)
    t = s.track("sail", "drive", -28.0, pan=0.06, eq=(("hp", 250.0),), box=-13, plate=-15, lag=0.006)
    t.hits(I.snare, "...X.. ...x.- ...X.. ...x-o", bars=12, step=1 / 3, v=0.8, paper=1.3, length=0.17)
    t.hits(I.brush, "...x.. ...x.. ...x.. ...x.o", bars=12, step=1 / 3, length=0.22)
    for at in (20, 44):
        for b, f, p in ((2.0, 196.0, -0.4), (2 + 2 / 3, 165.0, -0.2), (3.0, 147.0, 0.0), (3 + 1 / 3, 131.0, 0.2), (3 + 2 / 3, 98.0, 0.4)):
            t.add(I.tom(0.55, int(b * 3), f=f), t._at(at + b), pan=p)
    t = s.track("rice", "drive", -32.5, pan=-0.3, eq=(("hp", 1500.0),), box=-18)
    t.hits(I.shaker, "x-ox-o", bars=12, step=1 / 3, length=0.07)
    t = s.track("wrap", "drive", -33.0, pan=0.34, eq=(("hp", 2500.0),), box=-20, plate=-22)
    t.hits(I.hat, "..x..x", bars=12, step=1 / 3, foil=0.55, v=0.8)
    t.hits(I.pok, "....x. .....x ....x. ..x.xx", bars=12, step=1 / 3, m=79.0, v=0.5, wander=0.4)
    low = []
    for i, r in enumerate(roots):
        m, nxt = chord(r)[0], chord(roots[(i + 1) % 24])[0]
        five = {"E2": 43, "A1": 40 if i in (3, 13, 18) else 41}.get(r, m + 7)
        low += [(i * 2, 0.62, m, .9), (i * 2 + 2 / 3, 0.30, five, .55), (i * 2 + 1.0, 0.62, m + 12 if m < 38 else five, .7), (i * 2 + 5 / 3, 0.30, five if i % 2 == 0 else (nxt + 2 if nxt < m else nxt - 2 if nxt - 2 != 32 else 33), .5)]
    t = s.track("band", "drive", -21.0, eq=(("hp", 36.0), ("peak", 250.0, 1.0, -1.5), ("hs", 700.0, 0.6, 1.5)), width=0.1, drive=0.9, duck=2.0, box=-20)
    t.notes(I.rubber, low, held=0.96)
    t = s.track("plucks", "drive", -28.0, pan=0.25, eq=(("hp", 260.0), ("hs", 2000.0, 0.6, 1.5)), box=-15, plate=-16)
    t.notes(I.strings, strike([c[1:] for c in chords], [(2 / 3, 0.12, 0.8), (1.0, 0.12, 1.0), (5 / 3, 0.12, 0.7)], [(1 / 3, 0.12, 0.6), (2 / 3, 0.12, 0.8), (4 / 3, 0.12, 0.7), (5 / 3, 0.12, 0.9)], v=0.7, beats=2.0), release=0.08)
    # -- sky
    tune = six("""C6:5 A5:1 | G5:4 F5:1 G5 | D6:5 C6:1 | A5:4 A5:1 Bb5 | F6:3 E6:2 D6:1 | C6:6 | Bb5:3 A5:1 G5 D5 | G5:4 F5:1 G5 |
        C6:3 A5:2 C6:1 | G5:4 F5:1 G5 | D6:3 C6:2 D6:1 | A5:4 A5:1 Bb5 | F6:3 E6:2 D6:1 | C6:4 A5:1 C6 | Bb5:2 A5:1 G5:2 D5:1 | G5:5 .:1 |
        A5:3 F5:2 D5:1 | G5:5 E5:1 | C6:3 G5:2 E5:1 | A5:5 C6:1 | D6:3 Bb5:2 G5:1 | C6:3 A5:2 C6:1 | D6:3 F6:2 D6:1 | C6:4 F5:1 G5 |""", 0.74)
    t = s.track("rims", "sky", -20.0, pan=0.05, eq=(("hp", 380.0),), plate=-12, hall=-9)
    t.notes(I.rubbed_glass, tune, held=1.0, attack=0.12, release=0.45)
    t = s.track("whistle", "sky", -23.0, pan=0.12, eq=(("hp", 350.0),), plate=-12, hall=-12, lag=0.014)
    t.phrase(I.whistle, tune, air=1.4)
    t = s.track("whale", "sky", -26.0, pan=-0.3, eq=(("hp", 80.0), ("peak", 260.0, 0.8, -1.5)), hall=-6, sky=-9)
    t.phrase(I.whale, [(0.5, 2.0, 57, .7), (2.5, 3.0, 60, .85), (5.5, 2.0, 57, .7), (10.0, 2.0, 57, .7), (12.0, 2.5, 62, .8), (14.5, 1.2, 60, .6),
                       (17.0, 3.0, 60, .7), (20.0, 2.6, 65, .9), (22.6, 1.5, 62, .7), (26.0, 2.2, 57, .7), (28.2, 3.0, 62, .8),
                       (32.5, 1.6, 57, .7), (34.1, 2.6, 64, .9), (37.5, 2.0, 60, .7), (40.5, 2.0, 62, .7), (42.5, 3.2, 65, .9), (45.7, 1.6, 60, .6)])
    high = [[m + 12 for m in c[-3:]] for c in chords]
    t = s.track("mist", "sky", -29.0, eq=(("hp", 300.0), ("peak", 560.0, 0.8, -2.0)), hall=-9, after=shimmer(0.003, 0.35, 0.6))
    t.notes(I.pad, hold(high, beats=2.0, v=0.7), attack=0.6, release=1.2, cuts=(600.0, 1500.0, 3600.0))
    t = s.track("spray", "sky", -31.5, eq=(("hp", 900.0),), plate=-12, hall=-11, echo=(2 / 3, 0.42, -9.0))
    t.notes(I.celesta, arp([[m + 12 for m in c] for c in high], (0, None, 2, None, 1, 3), step=1 / 3, beats=2.0, v=0.5), wander=0.6)
    return s


def clockworks():
    """F minor, 128. Everything here runs on time, mostly: over a steady four the wheels turn in 7 + 7 + 2 eighths, so the
    cog with the missing tooth catches up every second bar. The last eight bars wind the spring, one note of the title a bar."""
    s = Song("clockworks", 128, 24, feel=0.0025, tape=(0.8, 1.5, 0.4, 15500.0))
    cells = {   # two bars each: 7 + 7 + 2 eighths
        "Fm": "F3 C4 F4 C4 Ab4 C4 G4  F3 C4 F4 C4 Ab4 C4 Eb4  F4 G4", "Db": "Db3 Ab3 F4 Ab3 C5 Ab3 F4  Db3 Ab3 F4 Ab3 Eb4 Ab3 F4  Ab4 C5",
        "Ab": "C3 Ab3 Eb4 Ab3 C5 Ab3 Eb4  C3 Ab3 Eb4 Ab3 F4 Ab3 Eb4  Ab4 Bb4", "Eb": "Eb3 Bb3 F4 Bb3 Ab4 Bb3 F4  Eb3 Bb3 G4 Bb3 F4 Bb3 G4  Bb4 G4",
        "Bbm": "Bb2 F3 Db4 F3 Ab4 F3 Db4  Bb2 F3 Db4 F3 C5 F3 Db4  Bb4 Ab4", "C-D": "C3 Ab3 Eb4 Ab3 C5 Ab3 Eb4  Db3 Ab3 F4 Ab3 Db5 Ab3 F4  Ab4 F4",
        "E-F": "Eb3 Bb3 G4 Bb3 F4 Bb3 G4  F3 Ab3 Db4 Ab3 F4 Ab3 Db4  Ab4 F4", "G-C": "G3 Bb3 Eb4 Bb3 G4 Bb3 Eb4  C3 Bb3 E4 Bb3 Ab4 Bb3 E4  C5 Bb4"}
    plan = "Fm Db Ab Eb Fm Db Ab Eb Bbm C-D E-F G-C".split()
    wheel, big = [], []
    for i, p in enumerate(plan):
        for k, m in enumerate(chord(cells[p])):
            first = k in (0, 7, 14)
            wheel.append((i * 8 + k * 0.5, 0.42, m, 0.95 if first else 0.58 + 0.1 * (k in (2, 4, 9, 11))))
            if first and k < 14:
                big.append((i * 8 + k * 0.5, 3.2 if k == 0 else 4.2, m - 12 if m > 44 else m, 0.8 if k == 0 else 0.62))
    # -- base
    t = s.track("wheel", "base", -20.5, pan=-0.05, drive=1.3, eq=(("hp", 120.0), ("peak", 300.0, 0.9, -1.5), ("hs", 1700.0, 0.6, 3.0)), box=-14, plate=-17)
    t.notes(I.prepared, wheel, wander=0.18)
    t = s.track("weights", "base", -24.5, eq=(("hp", 40.0), ("lp", 1600.0)), width=0.3, box=-20, hall=-22)
    t.notes(I.felt, big, held=0.95)
    held = bars("""Ab3 C4 Eb4 G4 | Ab3 C4 Eb4 F4 | Ab3 C4 Eb4 | Ab3 Bb3 Eb4 F4 | Ab3 C4 Eb4 G4 | Ab3 C4 Eb4 F4 | Ab3 C4 Eb4 | G3 Bb3 Eb4 F4 | Ab3 Bb3 Db4 F4""")
    held = [c for c in held for _ in range(2)][:18] + bars("Ab3 C4 Eb4 | Ab3 Db4 F4 | Bb3 Eb4 G4 | Ab3 Db4 F4 | Bb3 Eb4 G4 | Bb3 E4 Ab4")
    t = s.track("oil", "base", -28.5, eq=(("hp", 180.0), ("peak", 420.0, 0.8, -2.0)), hall=-13, after=shimmer())
    t.notes(I.pad, hold(held, v=0.6), attack=0.5, release=0.8, cuts=(480.0, 1000.0, 2200.0))
    t = s.track("escapement", "base", -33.0, drive=1.5, eq=(("hp", 300.0),), box=-10, plate=-22, feel=0.001)
    t.hits(I.tick, "x...", bars=24, f=2350.0, step=0.5, pan=-0.3)
    t.hits(I.tick, "..x.", bars=24, f=1720.0, step=0.5, pan=0.3)
    t.hits(I.tick, ".-.-", bars=24, f=3100.0, v=0.8, pan=0.0)
    chime = []
    for i in range(3):
        for b, m, q in ((0, 72, .6), (3.5, 75, .45), (7, 79, .5), (16, 80, .6), (19.5, 75, .45), (23, 70, .5)):
            chime.append((i * 32 + b, 2.0, m + (0 if i < 2 else {72: 1, 79: 1, 80: -1}.get(m, 0)), q))
    t = s.track("chimes", "base", -29.0, pan=0.25, eq=(("hp", 400.0),), plate=-13, hall=-12, echo=(1.75, 0.4, -10.0))
    t.notes(I.music_box, chime)
    # -- drive
    t = s.track("piston", "drive", -20.5, eq=(("hp", 38.0), ("peak", 60.0, 1.0, 1.5), ("peak", 320.0, 1.0, -3.0), ("peak", 3000.0, 0.9, 2.0)), width=0.0, box=-22, feel=0.001)
    t.hits(I.kick, "X... X... X... X..o X... X... X... X...", bars=24, is_kick=True, low=51.0, length=0.18, click=1.3)
    t = s.track("hammer", "drive", -26.0, pan=0.05, drive=1.3, eq=(("hp", 180.0),), box=-12, plate=-17, feel=0.002)
    t.hits(I.snare, ".... X... .... X... .... X... .... X.-o", bars=16, tone=1.15, length=0.11)
    t.hits(I.snare, ".... X... .... X... .... X... .... X.oo", at=64, bars=6, tone=1.15, length=0.11)
    t.hits(I.snare, "x.x. X.x. x.x. X.x. xxxx Xxxx XxXx XXXX", at=88, bars=2, tone=1.25, length=0.09, v=0.72)
    t.hits(I.can, ".... x... .... x...", bars=24, v=0.6, tone=1.2)
    t = s.track("teeth", "drive", -32.0, drive=1.2, eq=(("hp", 900.0),), box=-16, plate=-22, feel=0.001)
    t.hits(I.tick, "X.xx.xx.xx.xx.x.", bars=24, f=2800.0, wander=0.3)
    t.hits(I.ratchet, ".... .... .... .... .... .... .... ..x.", bars=16, pan=0.45, v=0.9)
    for i in range(8):
        t.hits(I.ratchet, "x... ....", at=64 + i * 4, bars=1, step=0.5, teeth=4 + i, speed=0.05 - 0.0035 * i, v=0.7, pan=-0.45)
    t = s.track("foil", "drive", -32.5, pan=-0.2, eq=(("hp", 4000.0),), box=-24, feel=0.001)
    t.hits(I.hat, "..x. ..x. ..x. ..x.", bars=24, foil=0.7, open=0.12)
    t.hits(I.hat, "-.-- -.-- -.-- -.--", bars=24, foil=0.7, tone=1.1, pan=0.25)
    stomp = []
    for i, p in enumerate(plan):
        c = chord(cells[p])
        a, b = c[0], c[7]
        a, b = (x - 12 if x > 44 else x for x in (a, b))
        for k in range(16):
            m = a if k < 7 else b
            q = 0.95 if k in (0, 7) else 0.8 if k == 14 else 0.55
            if k in (0, 2, 3, 5, 7, 9, 10, 12, 14, 15):
                stomp.append((i * 8 + k * 0.5, 0.36, m + (12 if k in (3, 10) else 7 if k == 15 and p not in ("G-C", "Ab", "C-D") else 0), q))
    t = s.track("mainspring", "drive", -20.0, eq=(("hp", 38.0), ("peak", 240.0, 1.0, -1.5), ("hs", 900.0, 0.6, 3.0)), width=0.0, duck=2.5, feel=0.0015)
    t.notes(I.synth_bass, stomp, held=0.9, sharp=0.08)
    t = s.track("fiddles", "drive", -24.0, drive=1.1, eq=(("hp", 240.0), ("hs", 2500.0, 0.6, 1.0)), box=-16, plate=-15, feel=0.003)
    odd = [(0, .16, 1.0), (.75, .16, .7), (1.5, .16, .85), (2.25, .16, .7), (3.0, .16, .9), (3.5, .16, .8)]
    t.notes(I.strings, strike(held, odd, v=0.75), release=0.07)
    # -- sky
    first = shift(line(DEAR, 0.76), up=-4)
    second = shift(line("""G5:3 E5:1 | D5:3 C5:.5 D5 | A5:3 G5:1 | E5:3 E5:.5 F5 | C6:2 B5:1 A5 | G5:2 C6:2 | D6:1.5 C6:.5 A5:1 F5 | G5:3 .:1 |""", 0.78), 32, -4)
    climb = line("Ab4:4 | Bb4:4 | C5:4 | Db5:4 | Eb5:4 | F5:4 | G5:4 | Ab5:3 Ab4:.5 Bb4 |", 0.80)
    t = s.track("violins", "sky", -19.5, eq=(("hp", 220.0), ("hs", 2200.0, 0.6, 2.0)), plate=-13, hall=-13, lag=0.004)
    t.phrase(I.solo_strings, first[:-2] + [(31.0, .5, 68, .7), (31.5, .5, 70, .74)] + second + shift(climb, 64), players=6)
    t = s.track("bells", "sky", -24.0, pan=0.15, eq=(("hp", 500.0),), plate=-12, hall=-13, echo=(0.75, 0.32, -13.0))
    t.notes(I.celesta, shift(first[:-2] + [(31.0, .5, 68, .7), (31.5, .5, 70, .74)] + second, up=12) +
            [(64 + i * 4 + k * 0.5, 0.5, m, 0.8 if k == 0 else 0.5) for i, (_, _, r, _) in enumerate(climb[:8]) for k, m in enumerate((r + 12, r + 12, r + 24, r + 12, r + 12, r + 24, r + 12, r + 24))])
    t = s.track("steam", "sky", -28.0, eq=(("hp", 300.0), ("peak", 560.0, 0.8, -2.0)), hall=-12, duck=2.5, after=shimmer())
    t.notes(I.choir, hold([[m + 12 for m in c[1:]] for c in held], v=0.7), attack=0.35, release=0.7, aah=0.6)
    t = s.track("sparks", "sky", -30.5, eq=(("hp", 700.0),), plate=-14, echo=(0.75, 0.4, -10.0))
    t.notes(I.blip, arp([[m + 12 for m in c] for c in held], (0, 1, 2, 3, 4, 2, 3), v=0.55, accent=(1.0, 0.6, 0.8, 0.6)), kind="tri", wander=0.6, sharp=0.06, ring=0.14)
    t = s.track("vent", "sky", -35.0, eq=(("hp", 900.0),), hall=-12, feel=0.0)
    for at, l in ((32, 1.8), (64, 1.8), (96, 3.4)):
        t.add(I.swell(0.9, 3, length=l), s.clock(at) - l)
        t.add(I.crash(0.8, at % 5, length=2.0), s.clock(at))
    return s


MORSE = {"D": "-..", "E": ".", "A": ".-", "R": ".-.", "M": "--", "O": "---", "N": "-."}


def telegraph(words):
    """Dots and dashes as (sixteenth, length)."""
    out, at = [], 0
    for w in words.split():
        for c in w:
            for k in MORSE[c]:
                n = 3 if k == "-" else 1
                out.append((at, n))
                at += n + 1
            at += 2
        at += 4
    return out


def skyhook():
    """D major, 90. Tin foil and starlight. The whole letter at last: both strains of the tune over a bass that sinks while
    the tune climbs. The pulse underneath is a radio beacon, and it says DEAR MOON."""
    s = Song("skyhook", 90, 16, feel=0.007, tape=(0.7, 4.0, 0.8, 15500.0), loud=-15.0)
    chords = bars("""A3 D4 E4 F#4 | A3 C#4 E4 A4 | A3 B3 D4 F#4 | A3 C#4 E4 F#4 | A3 B3 D4 F#4 | A3 D4 E4 F#4 | G3 B3 D4 E4 | A3 B3 D4 E4 |
                     A3 B3 D4 F#4 | A3 C#4 E4 A4 | A3 D4 F#4 A4 | A3 B3 D4 F#4 | A3 B3 D4 F#4 | A3 C#4 E4 F#4 | G3 B3 D4 E4 | A3 D4 E4 F#4""")
    roots = "D2 C#2 B1 A1 G1 F#1 E2 A1 G1 G1 F#1 B1 G1 F#1 E2 D2".split()
    up8 = lambda cs: [[m + 12 for m in c] for c in cs]
    # -- base
    t = s.track("hum", "base", -22.5, eq=(("hp", 150.0), ("peak", 380.0, 0.8, -2.0)), hall=-10, sky=-14)
    t.notes(I.choir, hold(chords, v=0.75), attack=1.0, release=1.6, aah=0.25)
    t = s.track("dawn", "base", -25.0, eq=(("hp", 90.0), ("peak", 300.0, 0.8, -2.0), ("hs", 1800.0, 0.6, 2.0)), hall=-13, after=shimmer(0.003, 0.3, 0.6))
    t.notes(I.pad, hold([[chord(r)[0] + (24 if chord(r)[0] < 38 else 12)] + c for r, c in zip(roots, chords)], v=0.7), attack=1.1, release=1.8, cuts=(450.0, 1000.0, 2400.0), spread=10.0)
    star = [(0, 74, .9), (.5, 76, .6), (1, 81, .8), (1.5, 86, .62), (2.5, 88, .75), (3, 81, .55), (3.5, 76, .5)]
    star2 = [(0, 74, .8), (.5, 76, .6), (1, 81, .75), (2, 83, .7), (2.5, 81, .55), (3, 88, .7)]
    t = s.track("celesta", "base", -22.0, pan=0.08, eq=(("hp", 260.0), ("hs", 2200.0, 0.6, 3.0)), plate=-14, hall=-12, echo=(0.75, 0.38, -12.0))
    lean = lambda i, m: m - (1 if m == 74 and 61 in chords[i] else 0)       # D gives way where the choir sings C sharp
    t.notes(I.celesta, [(i * 4 + a, 1.0, lean(i, m), q * 0.72) for i in range(16) for a, m, q in (star if i % 2 == 0 else star2)], wander=0.25)
    t = s.track("floor", "base", -25.0, eq=(("hp", 40.0), ("lp", 1500.0)), width=0.3, hall=-16)
    t.notes(I.felt, [(i * 4.0, 3.9, chord(r)[0] + (12 if chord(r)[0] < 33 else 0), 0.6) for i, r in enumerate(roots)] + [(i * 4.0 + 2.5, 1.4, chord(r)[0] + 12 + (12 if chord(r)[0] < 33 else 0), 0.32) for i, r in enumerate(roots)])
    s.track("ether", "base", -47.0, eq=(("hp", 500.0),), feel=0.0).add(I.crackle(s.n, "skyhook", rate=3.0, hiss=0.02), 0)
    # -- drive
    t = s.track("heart", "drive", -21.5, eq=(("hp", 36.0), ("peak", 55.0, 1.0, 1.5), ("peak", 300.0, 1.0, -3.0)), width=0.0, box=-22, hall=-26, feel=0.002)
    t.hits(I.kick, "X... x... X..o x... X... x... X... x.o.", bars=16, is_kick=True, low=47.0, length=0.26, click=0.8)
    t = s.track("sheet", "drive", -27.0, eq=(("hp", 220.0),), plate=-13, hall=-12, lag=0.006)
    t.hits(I.snare, ".... .... X... .... .... .... X... ...o", bars=16, length=0.20, paper=1.2, tone=0.94)
    t.hits(I.clap, ".... .... x... ....", bars=16, v=0.7)
    for at in (28, 60):
        for b, f, p in ((2.5, 220.0, -0.5), (2.75, 185.0, -0.3), (3.0, 165.0, -0.1), (3.25, 147.0, 0.1), (3.5, 110.0, 0.3), (3.75, 98.0, 0.5)):
            t.add(I.tom(0.45 + 0.12 * (b - 2.5), int(b * 4), f=f, length=0.36), t._at(at + b), pan=p)
    t = s.track("dust", "drive", -32.5, pan=0.25, eq=(("hp", 2500.0),), box=-20, plate=-20)
    t.hits(I.hat, "o.x- o.x- o.x- o.xo", bars=16, foil=0.6, tone=1.05)
    t.hits(I.shaker, "..o. ..o. ..o. ..o.", bars=16, pan=-0.35)
    pulse = []
    for i, r in enumerate(roots):
        m = chord(r)[0]
        m += 12 if m < 30 else 0
        for k in range(8):
            pulse.append((i * 4 + k * 0.5, 0.40, m + (12 if k in (3, 6) else 0), (.95, .55, .7, .5, .85, .55, .6, .65)[k]))
    t = s.track("engine", "drive", -20.5, eq=(("hp", 36.0), ("peak", 230.0, 1.0, -1.5), ("hs", 800.0, 0.6, 2.0)), width=0.0, duck=3.0, feel=0.002)
    t.notes(I.synth_bass, pulse, cuts=(110.0, 230.0, 480.0, 1100.0), sharp=0.14)
    code = telegraph("DEAR MOON")
    beep = [(half + at * 0.25, n * 0.25 - 0.06, m, q) for half in (0, 32) for at, n in code for m, q in ((81, .75), (88, .4))]
    t = s.track("beacon", "drive", -28.5, pan=-0.32, eq=(("hp", 500.0),), plate=-12, hall=-14, duck=2.0, echo=(1.5, 0.35, -11.0), feel=0.001)
    t.notes(I.blip, beep, kind="tri", cuts=(900.0, 1800.0, 3600.0, 6500.0), sharp=0.5, ring=0.10)
    t = s.track("circuits", "drive", -27.5, pan=0.3, eq=(("hp", 350.0),), plate=-14, duck=3.0, echo=(0.75, 0.4, -11.0))
    t.notes(I.blip, arp(chords, (0, None, 2, 1, None, 3, None, 2, 0, None, 3, 1, None, 2, 3, None), v=0.62, accent=(1.0, 0.7, 0.85, 0.7)), cuts=(500.0, 1200.0, 2800.0, 5600.0), sharp=0.10, ring=0.20)
    # -- sky: the tune, whole
    tune = shift(line(DEAR, 0.74) + shift(line(MOON, 0.80), 32), up=2)
    t = s.track("whistle", "sky", -20.0, pan=0.08, eq=(("hp", 380.0),), plate=-12, hall=-10, lag=0.010)
    t.phrase(I.whistle, tune)
    t = s.track("moon", "sky", -22.5, eq=(("hp", 260.0), ("hs", 2500.0, 0.6, 1.5)), hall=-9, sky=-14)
    t.phrase(I.solo_strings, shift(tune, up=-12), players=6)
    t = s.track("bells", "sky", -25.0, pan=-0.12, eq=(("hp", 600.0),), plate=-12, hall=-11, echo=(0.75, 0.35, -12.0))
    ladder = [(47.0 + k * 0.125, 0.2, m, 0.35 + 0.05 * k) for k, m in enumerate(chord("D6 E6 F#6 G6 A6 B6 C#7 D7"))]
    t.notes(I.celesta, shift(tune, up=12) + ladder, held=1.0)
    alto = shift(line("""E5:3 C5:1 | B4:3 .:1 | E5:3 D5:1 | B4:3 .:1 | A5:2 G5:1 E5 | E5:4 | D5:1.5 C5:.5 A4:1 F4 | G4:3 .:1 |
        E5:3 C5:1 | B4:3 .:1 | E5:2 E5:1 E5 | A5:3 E5:1 | A5:2 A5:1 A5 | G5:1.5 G5:.5 E5:2 | F5:1.5 E5:.5 C5:1 A4 | G4:3 .:1 |""", 0.62), up=2)
    t = s.track("second", "sky", -27.0, pan=0.3, eq=(("hp", 220.0),), plate=-13, hall=-11, lag=0.012)
    t.phrase(I.brass, alto, bright=0.85, players=2)
    t = s.track("everyone", "sky", -26.5, eq=(("hp", 280.0), ("peak", 600.0, 0.8, -1.5)), hall=-8, duck=2.0, after=shimmer())
    people = [c[1:] for c in up8(chords)]
    people[4] = [69, 71, 78]                                                # room for the strings, which come down past C sharp here
    t.notes(I.choir, hold(people, v=0.75), attack=0.6, release=1.2, aah=0.95)
    t = s.track("rush", "sky", -35.0, eq=(("hp", 800.0),), hall=-10, feel=0.0)
    for at, l in ((32, 2.6), (48, 3.2), (64, 2.0)):
        t.add(I.swell(0.8, 4, length=l), s.clock(at) - l)
        t.add(I.crash(0.8, at % 5, length=2.8), s.clock(at))
    return s


def climb(chords, meter, step, low, wide, voices, rise_, v=0.7):
    """Voices that rise for ever: each climbs through the notes of the harmony and fades out on top while the next one fades
    in below. step: beats between notes, rise_: half tones per note; the loop closes if all rises together make whole rounds."""
    out = []
    for k in range(int(round(len(chords) * meter / step))):
        c = chords[int(k * step // meter)]
        for j in range(voices):
            place = (j * wide / voices + k * rise_) % wide
            near = min((m + 12 * o for m in c for o in range(-2, 5)), key=lambda m: abs(m - low - place))
            q = np.sin(np.pi * (place + 0.5) / (wide + 1.0)) ** 1.3
            if q > 0.12:
                out.append((k * step, step, near, v * float(q)))
    return sorted(out)


def fortune():
    """A minor, 132, three to the bar. Madame Crease's booth at midnight. The tune is "Dear Moon" with a limp: the music box
    asks in the minor, the comb and paper answers; then she sings it in C major, much too pleased with herself, while the
    music box runs up the eight notes of the title; and the third time the floor sinks under both of them, half a tone a bar."""
    s = Song("fortune", 132, 24, meter=3, swing=0.55, unit=0.5, feel=0.006, tape=(0.9, 8.0, 2.2, 13500.0))
    three = lambda text, v=0.8: line(text, v, bar=3.0)
    chords = bars("""A3 C4 E4 | B3 D4 G#4 | A3 D4 F4 | A3 C4 E4 | A3 D#4 F#4 | G#3 D4 E4 | A3 D4 F4 | G#3 B3 D4 |
                     G3 C4 E4 | A3 C4 F#4 | B3 D4 F4 | Bb3 C4 E4 | A3 C4 F4 | A3 C#4 G4 | A3 C4 F4 | G#3 D4 E4 |
                     A3 C4 E4 | B3 D4 E4 | B3 D4 F4 | A3 C4 D4 | A3 C4 F4 | A3 C4 E4 | A3 B3 F#4 | G#3 B3 D4""")
    # -- base: oom, and the second beat cannot wait
    oom = three("""A2:1.5 .:1 E2,:.5 | B1:1.5 .:.5 E2,:1 | D2:1.5 .:1 A2,:.5 | C2:1.5 .:.5 A1,:1 | B1:1.5 .:1 F#2,:.5 | E2:1.5 .:.5 B1,:1 | F2:1.5 .:1 A2,:.5 | E2:1.5 B1 |
        C2:1.5 .:1 G2,:.5 | D2:1.5 .:.5 A2,:1 | G1:1.5 .:1 D2,:.5 | E2:1.5 .:.5 C2,:1 | F2:1.5 .:1 C2,:.5 | C#2:1.5 .:.5 A2,:1 | D2:1.5 .:1 A2,:.5 | E2:1.5 B1 |
        A2:1.5 .:1 E2,:.5 | G#2:1.5 .:.5 E2,:1 | G2:1.5 .:1 D2,:.5 | F#2:1.5 .:.5 D2,:1 | F2:1.5 .:1 C2,:.5 | E2:1.5 .:.5 A2,:1 | D#2:2 F#2:1 | .:1 E2:1 B1:.5 G#1 |""", 0.92)
    t = s.track("band", "base", -21.5, eq=(("hp", 38.0), ("peak", 95.0, 0.9, 1.0), ("peak", 260.0, 1.0, -1.5), ("hs", 700.0, 0.6, 1.5)), width=0.15, drive=0.8, box=-19, feel=0.004)
    t.notes(I.rubber, oom, held=0.92)
    pah = []
    for i, c in enumerate(chords):
        steps = {7: ((0.5, .55), (1.0, .7), (2.0, .8)), 15: ((0.5, .55), (1.0, .7), (2.0, .8)), 22: ((1.0, .75),), 23: ((0.0, .8), (2.0, .6))}      # where it trips
        pah += [(i * 3 + a, 0.5, m, q) for a, q in steps.get(i, ((0.93, .80), (2.02, .60))) for m in c]
    sneak = three(""".:3 | .:3 | .:3 | .:1 E4:.5 D4 C4 B3! | .:3 | .:3 | .:3 | .:1.5 G#3:.5 B3 D4! | .:3 | .:3 | .:3 | .:1 Bb3:.5 C4 D4 E4! |
        .:3 | .:3 | .:3 | .:1 E4:.5 D4 B3 G#3! | .:3 | .:3 | .:3 | .:1 A3:.5 C4 D4 E4! | .:3 | .:3 | .:3 | .:1.5 D4:.5 B3 G#3! |""", 0.78)
    t = s.track("pizz", "base", -20.0, pan=-0.12, eq=(("hp", 130.0), ("peak", 420.0, 0.8, -1.5), ("hs", 1600.0, 0.6, 4.0)), drive=0.9, box=-14, plate=-17)
    t.notes(B.pizz, pah, strum=0.009, wander=0.06)
    t.notes(B.pizz, sneak, pan=0.22)
    t = s.track("pipes", "base", -29.0, pan=0.12, eq=(("hp", 190.0), ("peak", 420.0, 0.8, -3.0), ("hs", 1300.0, 0.6, 4.0)), wow=6.0, plate=-13, hall=-17,
                after=lambda x, s: suitcase(0.30, 0.25)(chorus(x, 0.0016, 0.7, 0.5, "pipes"), s))
    t.notes(I.organ, hold(chords, beats=3.0, v=0.5), held=0.99)
    t = s.track("caps", "base", -32.0, pan=0.34, eq=(("hp", 420.0),), box=-13, plate=-17, lag=0.004)
    t.hits(B.caps, ".... x... o.-. .... x... o... .... x... o.-. .... x.-. o.o.", bars=24, shake=0.45)
    t = s.track("brush", "base", -32.0, pan=-0.28, eq=(("hp", 240.0),), box=-12, plate=-22)
    t.hits(I.brush, "x... .... ....", bars=24, length=0.24)
    t.hits(I.tap, ".... o... -...", bars=24, f=300.0, v=0.9, pan=-0.2)
    s.track("needle", "base", -49.0, feel=0.0).add(I.crackle(s.n, "fortune", rate=6.0, hiss=0.006), 0)
    # -- drive: two voices who have known each other for a long time
    comb = three(""".:3 | .:1 E4:.5 E4, .:1 | F5!:2 E5:1 | C5:2 C5:.5 D5 | .:3 | .:1 B4,:.5 G#4, E4, .:.5 | D5:1 C5 B4 | G#4!:1.5 B4:1 .:.5 |
        G5!:2 E5:1 | D5:2 C5:.5 D5 | A5!:2 G5:1 | E5:2 E5:.5 F5 | C6!:1 B5 A5 | G5:2.5 .:.5 | F5:1 E5:.5 D5:1 A4:.5 | D5:2 C5:.5 D5 |
        E5!:2 C5:1 | B4:2 A4:.5 B4 | F5!:2 E5:1 | C5:2 C5:.5 D5 | A5!:1 G5 F5 | E5:2.5 .:.5 | F#5:1 E5:.5 D#5!:1 B4:.5 | E5:1 .:.5 D5,:.25 .:.25 B4,:.25 .:.25 G#4,:.25 .:.25 |""", 0.76)
    t = s.track("comb", "drive", -17.5, pan=0.10, eq=(("hp", 240.0), ("peak", 2300.0, 0.6, -5.5)), box=-15, plate=-14, hall=-19, lag=0.006)
    t.phrase(B.kazoo, B.doo(comb))
    box = three("""E6!:2 C6:1 | B5:2 A5:.5 B5 | .:3 | .:1 A5,:.5 C6, E6 .:.5 | A6!:1 G#6 F#6 | E6:2 .:1 | .:3 | .:1.5 B6:.5 G#6 E6 |
        C6!:.5 D6 E6 F6 G6 A6 | B6:.5 C7!:2 .:.5 | B6:.5 A6 G6 F6 E6 D6 | C6:.5 E6 G6 Bb6! .:1 | A6!:1 G6 F6 | E6:.5 G6 C#7! G6 E6 C#6 | D6:.5 F6 A6! F6 D6 A5 | B5:.5 D6 E6 G#6 B6 D7! |
        E6!:.5 C6 A5 C6 E6 A6 | G#6!:.5 E6 B5 D6 E6 G#6 | F6!:.5 D6 B5 D6 F6 G6 | F#6!:.5 D6 A5 C6 D6 F#6 | F6!:.5 C6 A5 C6 F6 A6 | E6!:.5 C6 A5 C6 E6 A6 | D#6!:.5 F#6 A6 F#6 D#6 B5 | G#5:.5 A5 B5 C6 D6 D#6! |""", 0.74)
    t = s.track("comb box", "drive", -21.0, pan=-0.18, eq=(("hp", 420.0), ("hs", 3000.0, 0.6, 2.0)), wow=6.0, box=-20, plate=-12, hall=-15, echo=(1.5, 0.28, -17.0))
    t.notes(I.music_box, box, wander=0.12)
    t = s.track("parade", "drive", -24.0, eq=(("hp", 38.0), ("peak", 330.0, 1.0, -2.5)), width=0.1, box=-15, feel=0.003)
    t.hits(I.kick, "X... .... .... x... .... ..o.", bars=24, low=54.0, length=0.26, click=0.6)
    t = s.track("boards", "drive", -31.0, pan=-0.2, eq=(("hp", 220.0),), box=-12, plate=-18, lag=0.004)
    t.hits(I.snare, ".... x... o.-- .... x... o... .... x... o.-- .... x.o- o.xo", bars=24, v=0.8, length=0.11, tone=1.1)
    t.hits(I.can, ".... .... .... .... ..x. ....", bars=24, v=0.45, pan=0.35)
    t = s.track("lids", "drive", -34.0, pan=0.15, eq=(("hp", 900.0),), box=-18, plate=-13)
    t.hits(B.caps, "x..o ..x. .-..", bars=24, shake=0.8, hand=0.4, v=0.8)
    for at in (0, 24, 48):
        t.add(I.crash(0.75, at % 7, length=1.8), s.clock(at))
    # -- sky: the paper is getting thin. Everything climbs and never arrives
    t = s.track("shiver", "sky", -23.0, eq=(("hp", 210.0), ("peak", 520.0, 0.8, -1.5), ("hs", 2500.0, 0.6, 1.0)), plate=-14, hall=-11)
    t.notes(B.shiver, climb(chords, 3, 3, 55, 36, 4, 3, 0.85), held=1.0)
    t = s.track("rims", "sky", -26.5, pan=0.15, eq=(("hp", 700.0),), plate=-12, hall=-9, echo=(1.5, 0.35, -14.0))
    t.notes(I.rubbed_glass, climb(chords, 3, 1, 76, 24, 2, 2, 0.8), attack=0.05, release=0.45, wander=0.35)
    t = s.track("clock", "sky", -28.0, drive=1.4, eq=(("hp", 350.0),), box=-11, plate=-18, feel=0.001)
    t.hits(I.tick, "X..... ......", bars=24, f=2300.0, pan=-0.25)
    t.hits(I.tick, "...... X.....", bars=24, f=1640.0, pan=0.25)
    t.hits(I.tick, "...o.. ...o..", at=48, bars=8, f=2900.0, pan=0.0)
    t = s.track("heart", "sky", -25.5, eq=(("hp", 36.0), ("lp", 420.0, 0.6)), width=0.0, box=-20, feel=0.002)
    t.hits(I.kick, "X.x. .... ....", bars=24, low=46.0, length=0.2, click=0.0, box=0.5)
    breath_ = lambda x, s: x * (0.25 + 0.75 * (0.5 - 0.5 * np.cos(TAU * 6 * np.arange(s.n) / s.n)) ** 1.5)
    t = s.track("roll", "sky", -31.5, pan=0.05, eq=(("hp", 620.0, 0.7), ("hp", 420.0)), box=-13, plate=-16, after=breath_, feel=0.004)
    t.hits(I.snare, "-", bars=24, step=0.125, v=0.9, length=0.07, tone=0.9, paper=1.2, wander=0.3)
    t = s.track("curtain", "sky", -33.5, eq=(("hp", 900.0),), hall=-12, feel=0.0)
    for at in (24, 48, 72):
        t.add(I.swell(0.9, 5, length=2.4), s.clock(at) - 2.4)
    return s


ALL = {f.__name__: f for f in (title, boxtown, mixtape, market, harbour, clockworks, skyhook, fortune, night)}
