"""The song of the night shift, and the instruments only it has: a tea chest for a bass, a clarinet rolled from wallpaper, a
drainpipe tuba, clothes pegs for a xylophone, a toy piano and the bell of an alarm clock.

A night watchman goes his rounds and tries to look brave. songs.py puts it on the same shelf as the others."""
import numpy as np

import booth as B
import instruments as I
from dsp import TAU, bank, cents, chorus, edges, filt, gate, hot, hz, modes, play, rise, rng, secs, time, turn
from instruments import _burst, contour, hit, played
from score import Song, chord, line, shift

# --- the band ---------------------------------------------------------------------------------------------------------------


@played
def chest(m, v, d, i):
    """The upright bass: a tea chest, a broomstick, a washing line. The finger is slow, the line is thick, the chest does the rest."""
    r = rng("chest", m, i)
    f = float(hz(m) * cents(r.normal(0, 3.0)))
    n = secs(min(d, 1.6) + 0.16)
    t = time(n)
    k = np.arange(1, 24)
    k = k[k * f < 4200.0]
    a = np.abs(np.sin(np.pi * k * (0.17 + 0.015 * r.random()))) / k ** (0.98 - 0.32 * v)
    a[0] *= 1.15
    T = 1.55 * (73.4 / f) ** 0.35
    y = modes(n, f * k * (1.0 + 0.00014 * k * k), a, T / (1.0 + 0.36 * (k - 1)), r.uniform(-0.4, 0.4, len(k)), 1.0 + 0.020 * v * np.exp(-t / 0.016) - 0.006 * np.exp(-t / 0.06))
    y = 0.70 * y + 0.48 * filt(y, ("bp", 101.0, 1.8)) + 0.46 * filt(y, ("bp", 197.0, 2.4)) + 0.50 * filt(y, ("bp", 415.0, 2.2)) + 0.40 * filt(y, ("bp", 930.0, 1.8))
    y += modes(n, [92.0, 147.0, 243.0], np.array([0.10, 0.11, 0.07]) * v, [0.11, 0.085, 0.055])
    q = secs(0.022)
    y[:q] += (_burst(q, r, 0.0014, 0.014, ("bp", 640.0, 0.6)) * 0.26 + _burst(q, r, 0.0006, 0.006, ("bp", 1900.0, 0.8)) * 0.10) * v
    return edges(hot(y * 0.85, 1.05, 0.16) * gate(t, d, 0.10) * (0.25 + 0.75 * v) * 0.60, 0.0014, 0.02)


CANE = ((300.0, 260.0, 1.0), (720.0, 480.0, 0.62), (1450.0, 800.0, 0.40), (2600.0, 1100.0, 0.15))


def cane(notes, key=0, bright=1.0):
    """A bass clarinet out of wallpaper: hollow, because every second overtone is missing, and one hears the lips."""
    t0, f, a, r = contour(notes, 0.024, 26.0, (4.7, 9.0, 0.34), 0.016, 0.050, 0.14, 0.40, key)
    n = len(f)
    mid = round(float(np.median(f)), 1)
    odd = bank("square", mid, (380.0, 800.0, 1700.0, 3200.0), 1.7, 0.0, CANE, 0)
    even = bank("saw", mid, (380.0, 800.0, 1700.0, 3200.0), 1.7, 0.0, CANE, 31)
    p = turn(f, None, r.random())
    pos = np.clip((0.35 + 2.3 * a) * bright, 0, 2.95)
    shake = 1.0 + 0.3 * filt(r.standard_normal(n), ("lp", 9.0, 0.7))
    y = (0.86 * play(odd, p, pos) + 0.16 * play(even, p, pos)) * a * shake
    lips = np.maximum(np.diff(a, prepend=0.0), 0.0)                         # a little air whenever a note begins
    lips = np.convolve(lips, np.exp(-np.arange(secs(0.03)) / secs(0.006)), "full")[:n]
    air = filt(r.standard_normal(n), ("bp", 1700.0, 0.6), ("lp", 5000.0)) * (0.012 * a + 0.16 * lips / max(lips.max(), 1e-9) * a.max())
    return t0, edges(y * 0.9 + air, 0.0015, 0.02)


@played
def drain(m, v, d, i):
    """The tuba: three metres of drainpipe and a funnel."""
    r = rng("drain", m, i)
    f = float(hz(m))
    n = secs(d + 0.12)
    t = time(n)
    shelf = bank("saw", round(f, 2), (170.0, 360.0, 760.0, 1600.0), 1.9, 0.0, ((115.0, 130.0, 0.72), (230.0, 190.0, 1.0), (470.0, 360.0, 1.0), (980.0, 700.0, 0.55)), 37)
    env = rise(t, 0.020) * gate(t, d, 0.075) * (0.74 + 0.26 * np.exp(-t / 0.13))
    y = play(shelf, turn(f * cents(-42.0 * np.exp(-t / 0.016) + r.normal(0, 3.0)), n, 0.0), np.clip((0.25 + 2.3 * v) * env * (1.0 + 0.45 * np.exp(-t / 0.045)), 0, 2.95)) * env
    y = y * 1.15 + 0.16 * np.sin(TAU * f * t) * env
    y += filt(r.standard_normal(n), ("bp", 420.0, 0.7)) * env * (0.012 + 0.05 * np.exp(-t / 0.02)) * v
    return edges(hot(y * 0.9, 1.15, 0.14) * (0.28 + 0.72 * v) * 0.62, 0.002, 0.02)


@played
def pegs(m, v, d, i):
    """A xylophone of clothes pegs, sorted by size."""
    r = rng("pegs", m, i)
    f = float(hz(m) * cents(r.normal(0, 4.0)))
    n = secs(0.34)
    T = 0.26 * (784.0 / f) ** 0.5
    y = modes(n, f * np.array([1.0, 2.94, 5.9, 9.6]), [0.62, 0.30 * (0.4 + v), 0.13 * v, 0.05 * v], [T, T * 0.36, T * 0.16, T * 0.08], [0, 0.4, 0.8, 1.2])
    y += modes(n, [405.0, 690.0], [0.09 * v, 0.06 * v], [0.035, 0.026])
    q = secs(0.006)
    y[:q] += _burst(q, r, 0.0003, 0.003, ("bp", 2700.0, 0.7)) * 0.20 * v
    return edges(y * (0.22 + 0.78 * v), 0.0005, 0.04)


@played
def toy(m, v, d, i):
    """A toy piano: steel rods, plastic hammers, and a box that rattles along. No key has ever been quite in tune."""
    r = rng("toy", m, i)
    f = float(hz(m) * cents(rng("toy key", int(m)).normal(0, 5.0)))
    T = 1.25 * (880.0 / f) ** 0.5
    n = secs(min(T * 1.1, 2.2))
    y = modes(n, f * np.array([1.0, 1.0035, 2.001, 2.98, 4.21, 6.27, 8.9]), [0.36, 0.19, 0.24 * (0.5 + v), 0.17 * v, 0.17 * v, 0.12 * v, 0.045 * v],
              [T, T * 0.8, T * 0.55, T * 0.34, T * 0.22, T * 0.13, T * 0.06], r.uniform(0, 1, 7) * [0, 1, 1, 1, 1, 1, 1])
    y += modes(n, [288.0, 512.0, 1190.0, 2080.0], np.array([0.10, 0.09, 0.05, 0.03]) * v, [0.055, 0.042, 0.026, 0.016], r.uniform(0, 1, 4))
    q = secs(0.006)
    y[:q] += _burst(q, r, 0.0003, 0.003, ("bp", 3400.0, 0.7)) * 0.13 * v
    return edges(y * (0.25 + 0.75 * v), 0.0005, 0.08)


@played
def blare(m, v, d, i):
    """Three horns with paper cups say one short word, and nobody takes a run-up. Stereo."""
    r = rng("blare", m, i)
    f = float(hz(m))
    n = secs(d + 0.10)
    t = time(n)
    shelf = bank("saw", round(f, 1), (420.0, 850.0, 1700.0, 3200.0), 1.6, 0.0, I.CUP, 17)
    out = np.zeros((2, n))
    for pan in (-0.6, 0.1, 0.6):
        env = rise(t - r.uniform(0, 0.005), 0.012) * gate(t, d + r.uniform(-0.006, 0.006), 0.065) * (0.66 + 0.34 * np.exp(-t / 0.055))
        fr = f * cents(r.normal(0, 6.0) - 65.0 * np.exp(-t / 0.014))
        y = play(shelf, turn(fr, n, 0.25 * r.random()), np.clip((0.5 + 2.5 * v) * env * (1.0 + 0.35 * np.exp(-t / 0.04)), 0, 2.95)) * env
        out += np.stack([y * (1 - pan), y * (1 + pan)]) * 0.5
    puff = filt(r.standard_normal(n), ("bp", 1500.0, 0.6)) * rise(t, 0.003) * np.exp(-t / 0.018) * 0.10 * v
    return edges((out * 0.62 + puff) * (0.25 + 0.75 * v), 0.001, 0.02)


@hit
def clapper(v, i, m=86.0, length=0.55):
    """The bell of an alarm clock, struck once."""
    r = rng("clapper", i, m)
    f = float(hz(m))
    n = secs(length * 1.05)
    y = modes(n, f * np.array([1.0, 1.0045, 2.41, 3.92, 5.7]), np.array([0.42, 0.24, 0.24, 0.11 * v, 0.05 * v]), np.array([1.0, 0.9, 0.42, 0.20, 0.10]) * length,
              r.uniform(0, TAU, 5) * [0, 1, 1, 1, 1])
    q = secs(0.005)
    y[:q] += _burst(q, r, 0.0002, 0.002, ("bp", 4500.0, 0.7)) * 0.10 * v
    return edges(y * (0.25 + 0.75 * v), 0.0004, 0.05)


# --- how they play ------------------------------------------------------------------------------------------------------------

def nip(notes, longest=0.6, keep=0.60):
    """On tiptoe: short notes are over before one has turned round, long ones are left alone."""
    return [(a, d * keep if d <= longest else d - 0.06, m, v) for a, d, m, v in notes]


def ringing(notes, up=0, v=1.0):
    """What a toy piano makes of long notes: it says them again until the next one comes."""
    out = []
    for a, d, m, q in notes:
        for b, w in ((0.0, 1.0), (1.0, 0.56), (1.5, 0.48), (2.0, 0.66), (3.0, 0.56), (3.5, 0.48)):
            if b < d - 0.2 or b == 0.0:
                out.append((a + b, 0.5, m + up, min(q * v * w, 1.0)))
    return out


def off(chords, beats, v=0.7, long=0.2):
    """The other half of oom-pah: chords on the beats named, taking turns with accents."""
    return [(i * 4.0 + b, long, m, v * w) for i, half in enumerate(chords) for b, w in beats for m in half[0 if b < 2.0 else -1]]


# --- the song --------------------------------------------------------------------------------------------------------------------

# "Dear Moon" (songs.py) four times: in G minor, in B flat, down in the cellar in C minor, and home again.
TUNE = """D5:3 Bb4:1 | A4:3 G4:.5 A4 | E5:3 D5:1 | Bb4:3 Bb4:.5 C5 | G5:2 F5:1 Eb5 | D5:4 | C5:1.5 Bb4:.5 A4:1 G4 | A4:3 G4:.5 A4 |"""
BRAVE = """F5:3 D5:1 | C5:3 Bb4:.5 C5 | G5:3 F5:1 | D5:3 D5:.5 Eb5 | Bb5:2 A5:1 G5 | F5:4 | Eb5:1.5 D5:.5 C5:1 G4 | C5:3 .:1 |"""
CELLAR = """G4:3 Eb4:1 | D4:3 C4:.5 D4 | A4:3 G4:1 | Eb4:3 Eb4:.5 F4 | C5:2 Bb4:1 Ab4 | G4:4 | F4:1.5 Eb4:.5 D4:1 C4 | D4:3 G4:.5 A4 |"""

# One chord a bar, two where there is a stroke. The bass always goes downstairs: G F# E Eb C D, then B flat A G F Eb D, then C B A A flat.
HARMONY = """D4 G4 Bb4 | D4 F#4 C5 | E4 G4 Bb4 | Eb4 G4 Bb4 | Eb4 G4 C5 | D4 G4 Bb4 | Eb4 A4 C5 | D4 F#4 C5 / F#4 A4 C5 |
    D4 G4 Bb4 | D4 F4 Bb4 | E4 G4 Bb4 | Eb4 G4 Db5 | Eb4 Ab4 C5 | D4 F#4 C5 | D4 G4 Bb4 / E4 G4 C5 | Eb4 G4 Db5 / D4 F#4 C5 |
    D4 F4 Bb4 | C4 F4 A4 | D4 G4 Bb4 | D4 F4 Bb4 | Eb4 G4 Bb4 | D4 F4 Bb4 | Eb4 G4 C5 | F#4 A4 C5 |
    Eb4 G4 C5 | D4 F4 B4 | Eb4 F4 C5 | Eb4 Ab4 C5 | F4 Ab4 C5 | Eb4 G4 C5 | F4 Ab4 D5 | D4 F#4 C5 |
    D4 G4 Bb4 | D4 F#4 C5 | E4 G4 Bb4 | Eb4 G4 Bb4 | Eb4 G4 C5 | D4 G4 Bb4 | Eb4 A4 C5 | D4 F#4 C5 / F#4 A4 C5"""


def night():
    """G minor, 112, eighths that limp. The watchman of Loading Street: he sneaks (1), hears something (9), whistles so that
    nobody notices (17), goes down into the cellar after all (25), and has been brave the whole time (33)."""
    from songs import hold                                                   # here, because songs.py starts by asking for this song
    s = Song("night", 112, 40, swing=0.64, unit=0.5, feel=0.006, tape=(0.9, 4.0, 1.0, 14000.0), loud=-15.0)
    halves = [[chord(h) for h in b.split("/")] for b in HARMONY.split("|")]
    # -- base: he sneaks. The clarinet has the tune from the start, it only looks over its shoulder on every note
    sneak = line("""D4!:.5 C#4 D4 . .:1 Bb3:.5 . | A3!:.5 G#3 A3 . .:1 G3:.5 A3 | E4!:.5 D#4 E4 . .:1 D4:.5 . | Bb3!:.5 A3 Bb3 . .:1 Bb3:.5 C4 |
        G4!:.5 F#4 G4 . F4 . Eb4 . | D4!:.5 C#4 D4 . .:2 | C4:.5 C4 . Bb3 A3 . G3 . | A3!:.5 G#3 A3 . F#3 . D3 . |""", 0.70)
    listen = line(""".:.5 G3, Bb3, D4 G4! . F#4 . | F4!:.5 . D4 . Bb3, D4 F4 . | .:.5 G3, Bb3, C4 E4! . D4 . | Db4!:.5 . Bb3 . G3, Bb3 Db4 . |
        .:.5 Eb3, Ab3, C4 Eb4! . G4 . | F#4!:.5 . D4 . C4 A3 F#3 . | G3!:.5 A3 Bb3 D4 E4! D4 C4 . | Eb4!:.5 Db4 Bb3 . A3 . C4 . |""", 0.70)
    hum = line(""".:1 D4:.5 F4 . D4, Bb3, . | .:1 C4:.5 F4 . C4, A3, . | .:1 D4:.5 G4 . D4, Bb3, . | .:1 D4:.5 F4 . D4, Bb3, . |
        .:1 Bb3:.5 Eb4 . Bb3, G3, . | .:1 D4:.5 F4 . D4, Bb3, . | .:1 Eb4:.5 G4 . Eb4, C4, . | Eb4!:.5 D4 C4 . A3 . F#3 . |""", 0.52)
    cellar = line("""G3!:.5 F#3 G3 . .:1 Eb3:.5 . | D3!:.5 C#3 D3 . .:1 C3:.5 D3 | A3!:.5 G#3 A3 . .:1 G3:.5 . | Eb3!:.5 D3 Eb3 . .:1 Eb3:.5 F3 |
        C4!:.5 B3 C4 . Bb3 . Ab3 . | G3!:.5 F#3 G3 . .:2 | F3:.5 F3 . Eb3 D3 . C3 . | D3!:.5 C#3 D3 . F#3, A3 C4 . |""", 0.74)
    home = [n for n in sneak if n[0] < 24.0] + shift(line("C4:.5 C4 . Bb3 A3 . Eb4! . | D4!:.5 C#4 D4 . .:2 |", 0.72), 24)
    t = s.track("cane", "base", -20.0, pan=-0.10, eq=(("hp", 90.0), ("peak", 420.0, 0.8, -1.0), ("hs", 1500.0, 0.6, 2.5)), box=-15, plate=-17, room=-20, lag=0.004)
    t.phrase(cane, nip(sneak + shift(listen, 32) + shift(hum, 64) + shift(cellar, 96) + shift(home, 128)))
    stairs = line("""G2!:.5 .:1 D2,:.5 G2 .:1 G2,:.5 | F#2!:.5 .:1 D2,:.5 F#2 . F2 . | E2!:.5 .:1 Bb2,:.5 E2 .:1 E2,:.5 | Eb2!:.5 .:1 Bb2,:.5 Eb2 . D2 . |
        C3!:.5 .:1 G2,:.5 C3 .:1 C3,:.5 | D3!:.5 . C3 . Bb2 . G2 . | A2!:.5 .:1 Eb2,:.5 A2 . C3 . | D3!:.5 . A2 . D2 . F#2 . |
        G2!:.5 .:1 D2,:.5 G2 . F#2 . | F2!:.5 .:1 D2,:.5 F2 .:1 F2,:.5 | E2!:.5 .:1 C3,:.5 E2 .:1 E2,:.5 | Eb2!:.5 .:1 Bb2,:.5 Eb2 . G2 . |
        Ab2!:.5 .:1 Eb2,:.5 Ab2 .:1 C3,:.5 | D3!:.5 .:1 A2,:.5 D2 . F#2 . | G2!:.5 . D2 . E2! . C3 . | Eb2!:.5 . Bb2 . D2! . A2 . |
        Bb2!:.5 . F2 . Bb2 . D3 . | A2!:.5 . F2 . A2 . C3 . | G2!:.5 . D2 . G2 . Bb2 . | F2!:.5 . Bb2 . F2 . D2 . |
        Eb2!:.5 . Bb2 . Eb2 . G2 . | D2!:.5 . F2 . Bb2 . F2 . | C3!:.5 . G2 . C3 . Eb3 . | D3!:.5 .:2.5 D2,:.5 . |
        C3!:.5 .:1 G2,:.5 C3 .:1 C3,:.5 | B2!:.5 .:1 G2,:.5 B2 . Bb2 . | A2!:.5 .:1 F2,:.5 A2 .:1 A2,:.5 | Ab2!:.5 .:1 Eb2,:.5 Ab2 . G2 . |
        F2!:.5 .:1 C3,:.5 F2 .:1 F2,:.5 | G2!:.5 . Eb2 . C3 . G2 . | Ab2!:.5 .:1 F2,:.5 Ab2 . F2 . | D2!:.5 . A2 . D3 . F#2 . |
        G2!:.5 .:1 D2,:.5 G2 .:1 G2,:.5 | F#2!:.5 .:1 D2,:.5 F#2 . F2 . | E2!:.5 .:1 Bb2,:.5 E2 .:1 E2,:.5 | Eb2!:.5 .:1 Bb2,:.5 Eb2 . D2 . |
        C3!:.5 .:1 G2,:.5 C3 .:1 C3,:.5 | D3!:.5 . C3 . Bb2 . G2 . | Eb2!:.5 .:1 A2,:.5 C3 . A2 . | D2!:.5 .:2 D2,:.5 E2 F#2 |""", 0.74)
    t = s.track("chest", "base", -20.5, eq=(("hp", 58.0), ("peak", 240.0, 1.0, -1.0), ("hs", 900.0, 0.6, 2.0)), width=0.15, box=-17, room=-22, feel=0.005)
    t.notes(chest, stairs, held=1.05)
    pah = [[c[:2] for c in b] for b in halves]
    t = s.track("pizz", "base", -26.5, pan=0.20, eq=(("hp", 170.0), ("peak", 420.0, 0.8, -1.5), ("hs", 1600.0, 0.6, 3.0)), box=-13, plate=-17)
    t.notes(B.pizz, off(pah, ((1.0, 0.72), (3.0, 1.0)), 0.60, 0.3), strum=0.010, wander=0.05)
    lamp = [(i * 4.0 + b, d, m, q) for i, half in enumerate(halves)
            for b, d, q in (((0.0, 3.4, 0.46),) if len(half) == 1 else ((0.0, 1.8, 0.46), (2.0, 1.8, 0.42))) for m in half[0 if b < 2.0 else 1]]
    t = s.track("lamps", "base", -28.5, pan=-0.05, eq=(("hp", 220.0), ("peak", 480.0, 0.8, -2.0), ("hs", 1700.0, 0.6, 1.5)), wow=5.0, plate=-13, hall=-18,
                after=lambda x, s: chorus(x, 0.0016, 0.8, 0.45, "night lamps"))
    t.notes(I.tines, lamp, strum=0.016)
    # the music box stands in somebody's window and answers when he stops
    box = line(""".:4 | .:1.5 D6:.5 F#6 A6 .:1 | .:4 | .:1.5 G6:.5 Bb6 D7 .:1 | .:4 | .:2 C6:.5 D6 G6!:1 | .:4 | .:1.5 D7,:.5 .:2 |
        .:4 | .:1.5 F6:.5 Bb6 D7 .:1 | .:4 | .:1.5 Db7:.5 Bb6 G6 .:1 | .:4 | .:1.5 A6:.5 F#6 D6 .:1 | .:4 | .:1.5 G6:.5 .:1.5 F#6:.5 |
        .:4 | .:4 | .:1.5 Bb6,:.5 D7, G7, .:1 | .:4 | .:1.5 G6,:.5 Eb7, .:1.5 | .:4 | .:4 | .:1 C7!:.5 .:2.5 |
        .:4 | .:3 B6,:1 | .:4 | .:3 C7,:1 | .:4 | .:2 C6:.5 D6 G6!:1 | .:4 | .:2.5 F#6,:.5 A6, C7, |""", 0.62)
    box += shift(line(TUNE, 0.60)[:-3], 128, 12) + shift(line(""".:3 F#6,:.5 A6, |""", 0.6), 156)
    t = s.track("window", "base", -27.0, pan=0.32, eq=(("hp", 450.0), ("hs", 3000.0, 0.6, 1.5)), box=-20, plate=-11, hall=-14, echo=(1.5, 0.30, -15.0), wow=4.0)
    t.notes(I.music_box, box, ring=0.3, wander=0.12)
    # so that nobody notices. He stops when something answers
    whistle = line("""F5:3 D5:1 | C5:2.6 .:.4 Bb4:.5 C5 | G5:3 F5:1 | D5:2.6 .:.4 D5:.5 Eb5 | Bb5:2 A5:1 G5 | F5:3 .:1 | Eb5:1.5 D5:.5 C5:.7 .:1.3 | .:4 |""", 0.60)
    t = s.track("whistle", "base", -22.8, pan=0.10, eq=(("hp", 380.0), ("peak", 1000.0, 0.8, -1.0)), plate=-11, hall=-13, lag=0.012)
    t.phrase(I.whistle, shift(whistle, 64), air=1.5)
    t = s.track("broom", "base", -30.5, pan=-0.24, eq=(("hp", 260.0),), box=-13, plate=-19, lag=0.005)
    t.hits(I.brush, "..x-..x-", step=0.5, bars=40, length=0.20)
    t.hits(I.brush, "o...-...", step=0.5, bars=40, length=0.34, tone=0.8, v=0.8)
    t = s.track("fingers", "base", -32.0, pan=0.16, eq=(("hp", 300.0),), box=-14, plate=-14)
    t.hits(I.snap, "..x...x.", step=0.5, bars=40)
    t = s.track("shoes", "base", -35.0, eq=(("hp", 110.0),), box=-11, room=-15)       # his own, on the stairs
    t.hits(I.tap, "x.......", step=0.5, bars=40, f=236.0, pan=-0.35)
    t.hits(I.tap, "....x...", step=0.5, bars=40, f=208.0, pan=0.35)
    s.track("needle", "base", -50.0, feel=0.0).add(I.crackle(s.n, "night", rate=5.0, hiss=0.006), 0)
    # -- drive: they have found him. Oom-pah, as fast as it goes; down in the cellar (25) it stamps in threes
    page = lambda drum, usual, below, t, **k: [t.hits(drum, below if at == 96 else usual, step=0.5, at=at, bars=8, **k) for at in (0, 32, 64, 96, 128)]
    t = s.track("kick", "drive", -19.6, eq=(("hp", 38.0), ("peak", 60.0, 1.0, 1.5), ("peak", 320.0, 1.0, -3.0), ("peak", 3000.0, 0.9, 2.5)), width=0.0, box=-22, feel=0.002)
    page(I.kick, "X.x.X.x. X.x.X.xx", "X..X..X. X..X..Xx", t, is_kick=True, low=52.0, length=0.17, click=1.4)
    t = s.track("lid", "drive", -23.0, pan=0.04, eq=(("hp", 150.0), ("peak", 220.0, 1.2, 1.0)), box=-11, plate=-19, lag=0.004, feel=0.003)
    for at in (0, 32, 64, 96, 128):
        t.hits(I.snare, "..X..-X. ..X-..Xo", step=0.5, at=at, bars=7, length=0.12, tone=1.08)
        t.hits(I.snare, "....X.-. x.x-XxXX", at=at + 28, bars=1, length=0.10, tone=1.12, v=0.9)
    t = s.track("palms", "drive", -27.5, pan=-0.12, eq=(("hp", 480.0),), box=-12, plate=-16, lag=0.004)
    t.hits(I.clap, "..x...x.", step=0.5, bars=40, hands=3)
    for at in range(12, 160, 16):
        t.hits(I.clap, "x..xx.x.", step=0.5, at=at, bars=1, hands=5, bright=1.1, v=0.9, pan=0.2)
    t = s.track("foil", "drive", -30.5, pan=0.26, eq=(("hp", 2800.0),), box=-20, plate=-24, feel=0.003)
    t.hits(I.hat, "x.xxx.xx", step=0.5, bars=40, foil=0.55)
    t.hits(I.hat, "......o.", step=0.5, bars=40, foil=0.5, open=0.6, v=0.7)
    t = s.track("rice", "drive", -34.0, pan=-0.34, eq=(("hp", 1500.0),), box=-18)
    t.hits(I.shaker, "-x-x-x-x", step=0.5, bars=40)
    oom = line("""G2! D2 G2 G2, | F#2! D2 F#2 F2 | E2! Bb1 E2 E2, | Eb2! Bb1 Eb2 D2 | C2! G1 C2 C2, | D2! Bb1 D2 G1 | A1! Eb2 A1 C2 | D2! A1 D2 F#2 |
        G2! D2 G2 F#2 | F2! D2 F2 F2, | E2! C2 E2 E2, | Eb2! Bb1 Eb2 G1 | Ab1! Eb2 Ab1 C2 | D2! A1 D2 F#2 | G2! D2 E2! C2 | Eb2! Bb1 D2! A1 |
        Bb2! F2 Bb2 F2 | A2! F2 A2 F2 | G2! D2 G2 D2 | F2! Bb1 F2 D2 | Eb2! Bb1 Eb2 G1 | D2! F2 Bb1 F2 | C2! G1 C2 Eb2 | D2! A1 D2 D2, |
        C2! G1 C2 C2, | B1! G1 B1 Bb1 | A1! F1 A1 A1, | Ab1! Eb2 Ab1 G1 | F2! C2 F2 F2, | G1! Eb2 G1 C2 | Ab1! D2 Ab1 F1 | D2! A1 D2 F#2 |
        G2! D2 G2 G2, | F#2! D2 F#2 F2 | E2! Bb1 E2 E2, | Eb2! Bb1 Eb2 D2 | C2! G1 C2 C2, | D2! Bb1 D2 G1 | A1! Eb2 A1 C2 | D2! D2 D2! F#2 |""", 0.78)
    t = s.track("drain", "drive", -20.8, eq=(("hp", 36.0), ("peak", 230.0, 1.0, -1.0), ("hs", 700.0, 0.6, 2.5)), width=0.1, drive=0.8, duck=2.5, box=-19, feel=0.004, lag=0.006)
    t.notes(drain, oom, held=0.40)
    beats = ((0.5, 0.80), (1.5, 0.70), (2.5, 1.0), (3.5, 0.74))
    t = s.track("fiddles", "drive", -23.0, pan=-0.06, drive=0.9, eq=(("hp", 230.0), ("hs", 2400.0, 0.6, 1.5)), box=-15, plate=-17, feel=0.004)
    saw = tuple((0.5 * k, 1.0 if k in (0, 3, 6) else 0.46) for k in range(8))
    t.notes(I.strings, off(halves[:24], beats, 0.80, 0.13) + shift(off(halves[24:32], saw, 0.80, 0.12), 96) + shift(off(halves[32:], beats, 0.86, 0.13), 128), release=0.05, attack=0.014)
    run = line("""G5:.5 D5, Bb5 D5, G5 D5, Bb5 A5 | F#5:.5 D5, A5 D5, F#5 D5, A5 C6 | Bb5:.5 E5, G5 E5, Bb5 E5, G5 Bb5 | G5:.5 Eb5, Bb5 Eb5, G5 A5 Bb5 C6 |
        C6:.5 G5, Eb5 G5, C6 G5, Eb6 C6 | D6:.5 Bb5, G5 Bb5, D6 C6 Bb5 A5 | C6:.5 A5, Eb5 A5, C6 A5, Eb5 G5 | F#5:.5 A5, C6 A5, D6! C6 A5 F#5 |
        G5:.5 D5, Bb5 D5, G5 D5, Bb5 D6 | F5:.5 D5, Bb5 D5, F5 D5, Bb5 D6 | E5:.5 C5, G5 C5, Bb5 G5, E5 G5 | Eb5:.5 Bb4, G5 Bb4, Db6 Bb5, G5 Bb5 |
        C6:.5 Ab5, Eb5 Ab5, C6 Ab5, Eb6 C6 | D6:.5 C6, A5 F#5, D5 F#5, A5 C6 | Bb5:.5 G5, D5 G5, C6 G5, E5 G5 | Bb5:.5 G5, Eb5 G5, A5 F#5, D5 F#5 |
        F5:.5 D5, Bb5 D5, F5 D5, Bb5 D6 | F5:.5 C5, A5 C5, F5 C5, A5 C6 | G5:.5 D5, Bb5 D5, G5 D5, Bb5 D6 | F5:.5 D5, Bb5 D5, D6 Bb5, F5 D5 |
        G5:.5 Eb5, Bb5 Eb5, G5 Eb5, Bb5 Eb6 | F5:.5 D5, Bb5 D5, F5 D5, Bb5 D6 | G5:.5 Eb5, C6 Eb5, G5 Eb5, C6 Eb6 | D6!:.5 C6 A5 F#5 Eb5 F#5 A5 C6 |
        G5:.5 Eb5, C6 Eb5, G5 Eb5, C6 Eb6 | G5:.5 D5, B5 D5, F5 D5, B5 D6 | F5:.5 C5, A5 C5, F5 C5, A5 C6 | Ab5:.5 Eb5, C6 Eb5, Ab5 Eb5, C6 Eb6 |
        Ab5:.5 F5, C6 F5, Ab5 F5, C6 F6 | G5:.5 Eb5, C6 Eb5, Eb6 C6, G5 Eb5 | F5:.5 D5, Ab5 D5, C6 Ab5, F5 D5 | F#5:.5 A5 C6 D6 F#6! D6 C6 A5 |
        G5:.5 D5, Bb5 D5, G5 D5, Bb5 A5 | F#5:.5 D5, A5 D5, F#5 D5, A5 C6 | Bb5:.5 E5, G5 E5, Bb5 E5, G5 Bb5 | G5:.5 Eb5, Bb5 Eb5, G5 A5 Bb5 C6 |
        C6:.5 G5, Eb5 G5, C6 G5, Eb6 C6 | D6:.5 Bb5, G5 Bb5, D6 C6 Bb5 A5 | C6:.5 A5, Eb5 A5, C6 A5, Eb6 C6 | D6!:.5 D6 C6 A5 F#5 A5 C6 D6 |""", 0.66)
    t = s.track("pegs", "drive", -26.0, pan=0.30, eq=(("hp", 380.0), ("hs", 2500.0, 0.6, 1.0)), box=-14, plate=-17, feel=0.004)
    t.notes(pegs, run, wander=0.12)
    t = s.track("tubes", "drive", -27.5, eq=(("hp", 75.0),), box=-12, room=-18)
    t.hits(I.tom, "x..x..x. x..x..xx", step=0.5, at=96, bars=7, f=98.0, v=0.75, length=0.22, pan=-0.25)
    t.hits(I.tom, "...x..x. ...x..x.", step=0.5, at=96, bars=7, f=131.0, v=0.6, length=0.2, pan=0.3)
    for at in (28, 60, 92, 124, 156):
        for b, f, p in ((2.0, 196.0, -0.45), (2.5, 165.0, -0.25), (2.75, 165.0, -0.1), (3.0, 131.0, 0.1), (3.5, 110.0, 0.3), (3.75, 98.0, 0.45)):
            t.add(I.tom(0.62 + 0.1 * (b - 2.0), int(b * 4) + at, f=f), t._at(at + b), pan=p)
    for at in (12, 44, 76, 108, 140):
        for b, m, p in ((3.0, 67.0, -0.4), (3.5, 62.0, 0.4)):
            t.add(I.pok(0.8, int(b * 2), m=m), t._at(at + b), 0.9, pan=p)
    # -- sky: the Inspector. All the cork brass there is, a toy piano, and an alarm clock that nobody turns off
    parade = """D5:1.5 D5:.5 D5:1 Bb4 | A4:1.5 A4:.5 A4:1 G4:.5 A4 | E5:1.5 E5:.5 E5:1 D5 | Bb4:1.5 Bb4:.5 Bb4:1 Bb4:.5 C5 |
        G5:1 G5 F5 Eb5 | D5:1.5 D5:.5 D5:2 | C5:1.5 Bb4:.5 A4:1 G4 | A4:1.5 A4:.5 A4:1 G4:.5 A4 |"""
    storm = """G4:1.5 D5:.5 D5:2 | F5:1 Eb5:.5 D5 D5:2 | E5:1.5 D5:.5 C5:1 E5 | Eb5:1.5 Db5:.5 Db5:1 Bb4 | C5:1.5 Eb5:.5 Ab5:2 | A5:1 F#5 D5 C5 | Bb4:1 D5 E5 G5 | G5:.5 Eb5 Db5:1 D5 Bb4:.5 C5 |"""
    lead = line(TUNE, 0.80)[:-2] + [(31.0, 0.5, 67, 0.7), (31.5, 0.5, 69, 0.74)]
    lead = lead + shift(line(storm, 0.84), 32) + shift(line(BRAVE, 0.88), 64) + shift(line(CELLAR, 0.92), 96) + shift(line(parade, 0.94), 128)
    t = s.track("horn", "sky", -18.5, pan=0.05, eq=(("hp", 170.0), ("peak", 2000.0, 0.7, 2.0)), plate=-13, hall=-17, lag=0.008)
    t.phrase(I.brass, lead, bright=1.15, players=3)
    second = line("""Bb4:3 G4:1 | F#4:3 D4:.5 F#4 | Bb4:3 Bb4:1 | G4:3 G4:.5 A4 | Eb5:2 D5:1 C5 | Bb4:4 | A4:1.5 G4:.5 Eb4:1 Eb4 | F#4:3 .:1 |
        D4:1.5 Bb4:.5 Bb4:2 | Bb4:1 G4:.5 F4 Bb4:2 | C5:1.5 Bb4:.5 G4:1 Bb4 | G4:1.5 G4:.5 G4:1 Eb4 | Ab4:1.5 C5:.5 Eb5:2 | F#5:1 D5 A4 F#4 | G4:1 Bb4 C5 C5 | Bb4:.5 G4 G4:1 F#4 G4:.5 A4 |
        D5:3 Bb4:1 | A4:3 F4:.5 A4 | D5:3 D5:1 | Bb4:3 Bb4:.5 C5 | G5:2 F5:1 Eb5 | D5:4 | C5:1.5 Bb4:.5 G4:1 Eb4 | F#4:3 .:1 |
        Eb4:3 C4:1 | B3:3 G3:.5 B3 | F4:3 Eb4:1 | C4:3 C4:.5 D4 | Ab4:2 F4 | Eb4:4 | D4:1.5 C4:.5 Ab3:1 Ab3 | A3:3 .:1 |
        Bb4:3 G4:1 | F#4:3 D4:.5 F#4 | Bb4:3 Bb4:1 | G4:3 G4:.5 A4 | Eb5:2 D5:1 C5 | Bb4:4 | A4:1.5 G4:.5 Eb4:1 Eb4 | F#4:3 .:1 |""", 0.70)
    t = s.track("horn 2", "sky", -25.0, pan=-0.36, eq=(("hp", 170.0),), plate=-13, hall=-16, lag=0.012)
    t.phrase(I.brass, second, bright=0.95)
    low = line("""G3:3 D3:1 | D3:3.5 .:.5 | Bb3:3 G3:1 | Eb3:3 F3:1 | C4:2 Bb3:1 G3 | G3:4 | Eb3:2 C3 | D3:3 .:1 |
        G3:3 F#3:1 | F3:3 F3:1 | E3:3 C3:1 | Eb3:3 G3:1 | Ab3:3 C4:1 | D4:1 C4 A3 F#3 | G3:2 C3 | Eb3:2 D3 |
        Bb3:3 F3:1 | A3:3 F3:1 | G3:3 Bb3:1 | F3:3 Bb3:1 | Eb3:2 G3 | F3:4 | C3:2 G3 | D3:3 .:1 |
        C3:3 G3:1 | G3:3 F3:1 | A3:3 C4:1 | Ab3:3 G3:1 | F3:3 C3:1 | G3:3 C3:1 | F3:2 D3 | D3:3 .:1 |
        G3:3 D3:1 | D3:3.5 .:.5 | Bb3:3 G3:1 | Eb3:3 F3:1 | C4:2 Bb3:1 G3 | G3:4 | Eb3:2 C3 | D3:4 |""", 0.72)
    shout = ((2.5, 0.8),), ((0.5, 0.8), (2.5, 0.9), (3.5, 0.7)), ((1.0, 0.7), (1.5, 0.9), (2.5, 0.7)), (), (
        (0.0, 0.8), (1.0, 0.7), (1.5, 1.0), (2.5, 0.9), (3.5, 0.7))      # on every page more often
    t = s.track("shouts", "sky", -24.0, pan=-0.05, eq=(("hp", 220.0), ("peak", 2200.0, 0.7, 2.5)), box=-15, plate=-14, hall=-19, feel=0.004)
    t.notes(blare, [n for k, beats_ in enumerate(shout) for n in shift(off(halves[k * 8:k * 8 + 8], beats_, 0.92, 0.20), k * 32)])
    t = s.track("trombone", "sky", -25.5, pan=0.30, eq=(("hp", 120.0), ("peak", 260.0, 0.9, -1.5)), plate=-15, hall=-17, lag=0.010)
    t.phrase(I.brass, low, bright=1.0)
    keys = ringing(line(TUNE, 0.74), 12)
    keys += shift([(i * 4.0 + b, 0.5, half[0 if b < 2.0 else -1][k] + 12 + o, q) for i, half in enumerate(halves[8:16]) for b, k, o, q in
                   ((0.0, 2, 0, .72), (0.5, 0, 12, .5), (1.0, 1, 12, .6), (1.5, 2, 12, .66), (2.0, 1, 12, .55), (2.5, 0, 12, .5), (3.0, 2, 0, .6), (3.5, 1, 0, .45))], 32)
    keys += shift(ringing(line(BRAVE, 0.80), 12), 64)
    keys += shift(line(""".:4 | .:1 G5:.5 B5 D6 G6! F6 D6 | .:4 | .:1 Eb5:.5 Ab5 C6 Eb6! C6 Ab5 | .:4 | .:1 G5:.5 C6 Eb6 G6! Eb6 C6 | .:4 | .:1 A5:.5 C6 D6 F#6! A6 C7 |""", 0.74), 96)
    keys += shift(ringing(line(TUNE, 0.86), 12) + ringing(line(TUNE, 0.86), 24, 0.55), 128)
    t = s.track("toy", "sky", -21.5, pan=-0.14, eq=(("hp", 380.0), ("hs", 2600.0, 0.6, 2.0)), box=-17, plate=-13, hall=-17)
    t.notes(toy, sorted(keys), ring=0.2, wander=0.10)
    t = s.track("alarm", "sky", -26.0, pan=0.40, eq=(("hp", 700.0),), box=-18, plate=-15, hall=-18, feel=0.002)
    t.hits(clapper, "x...x...", step=0.5, bars=40, m=86.0, length=0.45)
    t.hits(clapper, "..x...x.", step=0.5, bars=40, m=79.0, length=0.45)
    for at in (28, 60, 92, 124, 156):                                        # and at the end of every page it loses its temper
        t.hits(clapper, "........ xxxxXxXx", at=at, bars=1, m=91.0, length=0.25, v=0.7, pan=0.1)
    # one high note that fits nearly everything, bows trembling: that is all it takes to be afraid. Where he is brave, people sing
    fear = line("D6:16 | C6:4 | D6:12 | D6:12 | Db6:4 | C6:4 | D6:8 | Db6:2 D6 |", 0.70, bar=1.0) + shift(line("G5:12 | C6:20 | D6:16 | C6:4 | D6:12 |", 0.76, bar=1.0), 96)
    people = hold([[m + 12 for m in b[0][:2]] for b in halves[16:24]], v=0.8)
    t = s.track("nerves", "sky", -28.0, eq=(("hp", 380.0), ("peak", 620.0, 0.8, -2.0)), plate=-14, hall=-12)
    t.notes(B.shiver, fear, held=1.0, attack=0.35, release=0.35)
    t.notes(I.choir, shift(people, 64), held=1.0, attack=0.25, release=0.5, aah=0.95)
    t = s.track("curtain", "sky", -35.0, eq=(("hp", 900.0),), hall=-13, feel=0.0)
    for at in (32, 64, 96, 128, 160):
        t.add(I.swell(0.9, 6, length=1.9), s.clock(at) - 1.9)
        t.add(I.crash(0.8, at % 7, length=1.8), s.clock(at))
    return s
