"""The night shift: what one hears with a stapler in the hand. effects.py calls this file at its end, so everything in here is
rendered, measured and shipped like the other sounds. All names begin with n_.

Nothing in here is a gun. A shot is a spring, two pieces of steel and a sheet of paper, but close to the ear and with weight.
Most of these are heard hundreds of times, so they are dry, short and round on top, and there are several takes of them. What
rings, rings in C, D, G and F again: over the song "night" (G minor) that is a way home, C-D-G."""
import functools

import numpy as np

import booth as B
import instruments as I
from dsp import (TAU, circ, curve, db, edges, fall, filt, hot, hz, modes, noise, reverb, rise, ring, rng, secs, slow, sweep,
                 time, turn)
from effects import (SOUNDS, _band_snap, _clap, crumple, dab, flap, flutter, glints, mix, note, sound, sung, table, thud, wet, whoosh, zip_)


# 92 files have to fit into 700 kB, and 3 kB of every one are tables that come before the first sound. So each is packed as tightly
# as one cannot hear (measured: the noise of the encoder against what the sound itself masks): name -> (what fraction of the sample
# rate, ogg quality). What is not in here gets (1, 1.0). What is dark or goes on for long needs no top octave.
PACK = {"n_staple_a": (1, 3.0), "n_staple_b": (1, 3.0), "n_staple_c": (1, 3.0), "n_hit_cloth": (3, 4.0), "n_hit_glass": (3, 4.0), "n_hit_tin_a": (3, 4.0),
        "n_hit_tin_b": (3, 4.0), "n_block": (3, 4.0),
        "n_cr_roll": (2, 2.0), "n_cr_run": (2, 2.0), "n_cr_flat": (2, 2.0), "n_jk_rattle": (2, 2.0), "n_jk_out": (2, 3.0), "n_jk_throw": (3, 4.0), "n_jk_dead": (3, 3.0),
        "n_jk_mutter": (3, 2.0),
        "n_sn_step_a": (3, 4.0), "n_sn_step_b": (3, 4.0), "n_sn_stuck": (3, 4.0), "n_sn_ping": (3, 4.0), "n_sn_fall": (2, 2.0), "n_sn_leap": (2, 3.0), "n_sn_open": (2, 4.0),
        "n_down": (2, 4.0), "n_pick": (2, 4.0),
        "n_in_unfold": (2, 1.0), "n_in_scan": (3, 1.0), "n_in_beep": (3, 4.0), "n_in_hurt": (2, 2.0), "n_in_alarm": (3, 2.0), "n_in_print": (2, 3.0), "n_in_fold": (2, 1.0),
        "n_gate": (2, 1.0), "n_door": (3, 2.0), "n_sign": (3, 2.0), "n_slide": (4, 1.0), "n_lorry": (4, 2.0), "n_belt": (4, 1.0), "n_steam": (3, 2.0), "n_letters": (3, 1.0),
        "n_tube": (4, 1.0),
        "n_dock": (4, 0.0), "n_hall": (4, 0.0), "n_city": (4, 0.0), "n_honk": (2, 3.0), "n_press": (2, 3.0),
        "n_step_a": (3, 4.0), "n_step_b": (3, 4.0), "n_step_c": (3, 4.0), "n_step_d": (3, 4.0), "n_step_tin_a": (3, 4.0), "n_step_tin_b": (3, 4.0), "n_jump": (3, 4.0), "n_low": (3, 2.0),
        "n_back": (2, 2.0), "n_wave": (3, 2.0), "n_clear": (2, 1.0)}


def takes(loud, letters="ab"):
    """One function, several takes: n_staple(0), n_staple(1) ... become n_staple_a, n_staple_b ..."""
    def keep(fn):
        for j, c in enumerate(letters):
            SOUNDS[fn.__name__ + "_" + c] = (functools.partial(fn, j), loud, False)
        return fn
    return keep


# --- the tool box -----------------------------------------------------------------------------------------------------

def knock(d, f, a, t60, contact, *key, loose=0.012):
    """Something is hit: its own notes, shaken by a push that lasts contact seconds. Steel on steel is over at once and bright,
    rubber on wood takes its time and is dull. loose: how far every take is off."""
    r = rng("knock", *key)
    f = np.asarray(f, float) * r.uniform(1.0 - loose, 1.0 + loose, len(f))
    y = modes(secs(d), f, np.asarray(a, float) * r.uniform(0.85, 1.15, len(f)), np.asarray(t60, float) * r.uniform(0.9, 1.1, len(f)))
    k = max(secs(contact), 2)
    push = np.sin(np.pi * (np.arange(k) + 0.5) / k)
    return edges(np.convolve(y, push / push.sum())[:len(y)], 0.0, 0.01)


def pew(d, f, late, *key, trips=4, top=6500.0, keep=0.6):
    """A shock runs up and down a steel wire. High notes run faster than low ones, so every arrival is a small falling cry, and
    each is longer than the one before. late: when the note f arrives for the first time."""
    n = secs(d)
    t = np.maximum(time(n), 1e-5)
    r = rng("pew", *key)
    out = np.zeros(n)
    for j in range(trips):
        far = late * (2 * j + 1)
        first = far * np.sqrt(f / top)
        here = rise(t - first, 0.0004) * (first / np.maximum(t, first)) ** 1.6 * keep ** j
        out += np.sin(-TAU * f * far * far / t + r.uniform(0, TAU)) * here * (t > first)
    return edges(out, 0.0002, d * 0.3)


def _wet(d, *key):
    """Ink again, but the last bubble may burst in peace."""
    return edges(wet(d, *key), 0.0, 0.018)


def glue(x, heat=1.2, split=210.0):
    """Round the peaks, however loud the thing is that comes in: 1 hardly touches it, 2 squashes it. The slow waves have a valve of
    their own. Noise that goes through the same one tears them to shreds, and then a boom is only a crunch."""
    low = filt(x, ("lp", split, 0.7))
    return sum(hot(y, heat / max(float(np.percentile(np.abs(y), 99.8)), 1e-6), 0.06) for y in (low, x - low))


def hops(at, gap, less, count, v=1.0, softer=0.6):
    """When something bounces: [(seconds, loudness), ...], sooner and softer every time."""
    out = []
    for _ in range(count):
        out.append((at, v))
        at, gap, v = at + gap, gap * less, v * softer
    return out


# --- the stapler ------------------------------------------------------------------------------------------------------

STEEL = np.array([1180.0, 1735.0, 2470.0, 3390.0, 4730.0, 6150.0])


@takes(-13.5, "abc")
def n_staple(j):
    """Chk-t. A spring lets go, steel meets steel with a sheet of paper in between, the table feels it, and before one has
    noticed the hammer is home again: that small second click is what makes a stapler a stapler."""
    k = (1.0, 0.968, 1.030)[j]
    catch = dab(0.004, ("catch", j), ("bp", 3300.0, 0.8), ("lp", 7000.0))
    snap = knock(0.14, STEEL * k, [0.42, 0.56, 0.52, 0.36, 0.20, 0.09], [0.050, 0.044, 0.034, 0.026, 0.018, 0.012], 0.00016, "staple", j)
    case = knock(0.14, np.array([318.0, 498.0, 742.0]) * k, [0.50, 0.55, 0.50], [0.050, 0.050, 0.045], 0.0005, "case", j)
    bite = dab(0.014, ("bite", j), ("bp", 1900.0, 0.45), ("lp", 7500.0))
    paper = mix((0, 1.0, thud(106.0 * k, 0.080, 1.25, 0.010, 0.8)), (0, 0.80, dab(0.028, ("sheet", j), ("bp", 820.0, 0.5), ("lp", 3600.0), t60=0.022)),
                (0.001, 1.10, crumple(0.05, [(0, 1700), (0.014, 800), (0.05, 0)], "staple", j, hi=5500.0)))
    coil = pew(0.055, 2100.0, 0.0042, "coil", j, trips=4)
    home = mix((0, 1.0, knock(0.05, STEEL[:4] * 1.17 * k, [0.44, 0.42, 0.25, 0.10], [0.022, 0.018, 0.013, 0.009], 0.0002, "home", j)), (0, 0.5, I.tap(0.7, j, f=455.0 * k)),
               (0, 0.45, dab(0.008, ("home", j), ("bp", 1700.0, 0.6), ("lp", 6000.0))), (0, 0.30, thud(178.0 * k, 0.040, 0.4, 0.008)))
    hit = 0.0022
    y = mix((0, 0.35, catch), (hit, 0.86, snap), (hit, 0.62, case), (hit, 1.35, bite), (hit, 0.72, paper), (hit + 0.001, 0.085, coil), (hit + 0.058 + 0.003 * j, 0.52, home))
    return ring(glue(y, 1.2), "box", 0.045, 0.04)


@sound(-19)
def n_dry():
    """The same two clicks with nothing in between: the hammer falls into an empty tin channel."""
    channel = knock(0.12, [612.0, 988.0, 1530.0, 2380.0, 3350.0], [0.62, 0.55, 0.34, 0.16, 0.07], [0.040, 0.034, 0.024, 0.016, 0.010], 0.0004, "dry")
    home = knock(0.05, [1290.0, 2020.0, 3010.0], [0.5, 0.34, 0.14], [0.020, 0.015, 0.010], 0.0003, "dry home")
    return mix((0, 1.0, channel), (0, 0.55, dab(0.007, "dry", ("bp", 2100.0, 0.7), ("lp", 6000.0))), (0.001, 0.05, pew(0.06, 1700.0, 0.0050, "dry")),
               (0.054, 0.40, home), (0.054, 0.16, dab(0.005, "dry home", ("bp", 2600.0, 0.8))))


@sound(-20)
def n_st_latch():
    """The thumb finds the catch: in, and out."""
    small = lambda f, *key: mix((0, 1.0, knock(0.05, np.array([1.0, 1.52, 2.31, 3.4]) * f, [0.5, 0.42, 0.26, 0.12], [0.022, 0.018, 0.012, 0.008], 0.0003, "latch", *key)),
                                (0, 0.40, dab(0.005, ("latch", *key), ("bp", 2700.0, 0.7), ("lp", 7000.0))))
    return mix((0, 0.75, small(980.0, 1)), (0, 0.30, thud(210.0, 0.030, 0.3, 0.006)), (0.031, 1.0, small(1290.0, 2)))


@sound(-16.5)
def n_st_open():
    """The lid swings up on its hinge until it cannot go further, and trembles for a moment."""
    hinge = zip_(0.085, [(0, 95), (0.085, 210)], [(0, 1000), (0.085, 2300)], "hinge", sharp=6.0) * curve(time(secs(0.085)), (0, 0.8), (0.05, 1.0), (0.085, 0.2))
    stop = mix((0, 0.8, knock(0.18, [265.0, 431.0, 688.0, 1190.0, 1910.0, 2840.0], [0.55, 0.60, 0.46, 0.34, 0.22, 0.12], [0.075, 0.065, 0.050, 0.040, 0.030, 0.020], 0.0005, "lid")),
               (0, 0.8, dab(0.010, "lid", ("bp", 1900.0, 0.5), ("lp", 6500.0))), (0, 0.45, thud(132.0, 0.060, 0.6)), (0.001, 0.11, pew(0.14, 1500.0, 0.0075, "lid", trips=6, keep=0.75)))
    rest = knock(0.05, [520.0, 1240.0, 2050.0], [0.5, 0.36, 0.2], [0.030, 0.022, 0.014], 0.0005, "lid rest")
    tap = dab(0.006, "lid tap", ("bp", 1500.0, 0.6), ("lp", 5000.0))
    return mix((0, 0.6, tap), (0, 0.55, hinge), (0.084, 1.0, stop), (0.128, 0.28, rest), (0.156, 0.14, rest))


def _rail(d, f, *key, falls=0.86):
    """Tin slides on tin. What already sticks out rings a little lower."""
    n = secs(d)
    t = time(n)
    r = rng("rail", *key)
    rub = r.standard_normal(n) * (0.55 + 0.45 * np.exp(-np.mod(turn(curve(t, (0, 150), (d, 95))), 1.0) * 5.0))
    out = 0.0
    for g, q, a in ((1.0, 9.0, 0.9), (1.58, 11.0, 1.0), (2.45, 12.0, 0.75), (3.6, 9.0, 0.4)):
        out = out + sweep(rub, "bp", f * g * np.linspace(1.0, falls, n), q) * a
    return out * 0.9 + filt(rub, ("bp", 1700.0, 0.5), ("lp", 6000.0)) * 0.16


@sound(-18)
def n_st_out():
    """The empty rail slides out and rings as soon as it is free."""
    d = 0.150
    slide_ = _rail(d, 1420.0, "out") * curve(time(secs(d)), (0, 0.35), (0.02, 0.8), (0.11, 1.0), (d, 0.25))
    free = knock(0.22, [1240.0, 1985.0, 3140.0, 4560.0], [0.42, 0.55, 0.34, 0.16], [0.120, 0.100, 0.065, 0.040], 0.0003, "rail free")
    return mix((0, 0.7, dab(0.007, "rail out", ("bp", 1500.0, 0.6), ("lp", 5500.0))), (0, 0.35, thud(190.0, 0.035, 0.4, 0.007)), (0, 0.62, slide_), (d - 0.004, 0.42, free),
               (d - 0.004, 0.40, dab(0.006, "rail end", ("bp", 2300.0, 0.7), ("lp", 7000.0))))


@sound(-15.5)
def n_st_in():
    """A new strip: eight teeth, faster and higher, and it sits."""
    parts, a = [], 0.0
    for j in range(8):
        f = 1130.0 * 1.045 ** j
        parts += [(a, 0.62 + 0.05 * j, knock(0.045, [f, f * 1.63, f * 2.48, f * 0.47], [0.42, 0.34, 0.18, 0.40], [0.018, 0.014, 0.009, 0.026], 0.0003, "tooth", j)),
                  (a, 0.32, dab(0.005, ("tooth", j), ("bp", 2500.0, 0.7), ("lp", 7000.0)))]
        a += 0.029 * 0.93 ** j
    slide_ = _rail(a, 1650.0, "in", falls=1.18) * np.linspace(0.5, 1.0, secs(a))
    sits = mix((0, 0.9, knock(0.12, [236.0, 392.0, 655.0, 1080.0, 1760.0], [0.55, 0.60, 0.42, 0.26, 0.14], [0.070, 0.058, 0.042, 0.030, 0.018], 0.0006, "sits")),
               (0, 0.55, thud(138.0, 0.060, 0.6)),
               (0, 0.60, dab(0.009, "sits", ("bp", 1600.0, 0.5), ("lp", 6000.0))))
    return mix(*parts, (0, 0.20, slide_), (a + 0.004, 1.0, sits))


@sound(-12.5)
def n_st_shut():
    """The lid comes down with the whole hand behind it. Three things in a row, and the last one says: ready."""
    touch = mix((0, 0.6, knock(0.05, [830.0, 1420.0, 2260.0], [0.5, 0.36, 0.2], [0.024, 0.018, 0.012], 0.0004, "shut touch")),
                (0, 0.5, dab(0.006, "shut touch", ("bp", 2000.0, 0.6), ("lp", 6000.0))))
    slam = mix((0, 1.05, knock(0.22, STEEL * 0.80, [0.50, 0.55, 0.42, 0.28, 0.16, 0.07], [0.070, 0.058, 0.044, 0.032, 0.022, 0.014], 0.00022, "shut")),
               (0, 0.88, knock(0.22, [214.0, 347.0, 541.0, 836.0], [0.60, 0.60, 0.45, 0.32], [0.095, 0.080, 0.062, 0.045], 0.0007, "shut case")),
               (0, 0.62, thud(86.0, 0.125, 1.2, 0.013, 0.8)), (0, 1.70, dab(0.018, "shut", ("bp", 1500.0, 0.45), ("lp", 6800.0))),
               (0.001, 0.13, pew(0.22, 1300.0, 0.0085, "shut", trips=7, keep=0.78)))
    ready = mix((0, 0.9, knock(0.06, [1460.0, 2230.0, 3340.0, 4700.0], [0.48, 0.44, 0.24, 0.10], [0.026, 0.021, 0.014, 0.009], 0.0002, "ready")),
                (0, 0.45, dab(0.006, "ready", ("bp", 2600.0, 0.7), ("lp", 7000.0))),
                (0, 0.35, thud(205.0, 0.032, 0.4, 0.007)))
    return ring(glue(mix((0, 0.42, touch), (0.013, 1.0, slam), (0.074, 0.58, ready)), 1.4), "box", 0.06, 0.08)


@sound(-18.5)
def n_st_drop():
    """The empty rail hits the floor, first with one end, then with the other."""
    parts = []
    for j, (a, v) in enumerate(hops(0.0, 0.128, 0.66, 6, softer=0.62)):
        k = (1.0, 1.21, 0.95, 1.17, 1.02, 1.12)[j]
        parts += [(a, v, knock(0.26, np.array([1105.0, 1790.0, 2690.0, 3980.0, 5450.0]) * k, [0.40, 0.55, 0.40, 0.24, 0.10],
                               np.array([0.150, 0.130, 0.090, 0.060, 0.035]) * (0.6 + 0.4 * v), 0.00025, "drop", j)),
                  (a, 0.55 * v, I.tap(max(v, 0.2), j, f=295.0)), (a, 0.40 * v, dab(0.006, ("drop", j), ("bp", 2400.0, 0.7), ("lp", 7000.0)))]
    return ring(mix(*parts), "box", 0.06, 0.06)


# --- the double popper --------------------------------------------------------------------------------------------------

@takes(-9.5)
def n_pop(j):
    """One pulls the string, and a paper bag as large as a car goes off: first the crack, then the push one feels in the
    stomach, then the air comes back. Long after that it rains glitter."""
    k = (1.0, 0.935)[j]
    string = mix((0, 1.0, dab(0.005, ("string", j), ("bp", 2900.0, 0.7), ("lp", 7000.0))), (0.001, 0.8, zip_(0.012, [(0, 520), (0.012, 900)], [(0, 2200), (0.012, 3800)], "string", j)))
    crack = mix((0, 0.95, dab(0.12, ("crack", j), ("lp", 3300.0, 0.6), ("peak", 560.0, 0.8, 6.0), attack=0.0003, t60=0.095)),
                (0, 0.70, dab(0.022, ("edge", j), ("bp", 2300.0, 0.5), ("lp", 7000.0))))
    push = mix((0, 1.55, thud(54.0 * k, 0.40, 2.1, 0.022, 1.2)), (0, 1.05, thud(98.0 * k, 0.19, 1.4, 0.015)))
    cones = knock(0.26, np.array([157.0, 243.0, 371.0, 548.0, 816.0]) * k, [0.60, 0.55, 0.40, 0.26, 0.14], [0.125, 0.105, 0.075, 0.050, 0.032], 0.0010, "cones", j)
    bag = crumple(0.24, [(0, 3000), (0.03, 2200), (0.10, 650), (0.24, 0)], "bag", j, lo=550.0, hi=6000.0, heavy=1.0, long=1.7)
    back_ = whoosh(0.46, [(0, 640), (0.11, 330), (0.46, 170)], [(0, 0.10), (0.055, 1.0), (0.13, 0.55), (0.25, 0.25), (0.46, 0)], 0.85, "air", j)
    d = 1.15
    n = secs(d)
    rain = crumple(d, [(0, 0), (0.05, 130), (0.20, 620), (0.50, 330), (0.85, 90), (d, 0)], "rain", j, lo=2100.0, hi=8000.0, heavy=0.5) * flutter(n, 15.0 - 6.0 * time(n) / d, 0.45)
    boom = mix((0, 1.0, glue(mix((0, 1.0, crack), (0, 1.0, push), (0, 0.62, cones), (0, 0.85, bag)), 1.5)), (0.012, 0.52, back_))
    return ring(mix((0, 1.10, string), (0.008, 0.80, boom), (0.06, 0.60, rain), (0.13, 0.085, glints(0.78, 17, ("gold", j), 91, 108, 0.13))), "box", 0.09, 0.12)


def _cone(f, v, *key, d=0.16):
    """A hollow cone of thick card: more hole than card."""
    return mix((0, 0.95, knock(d, np.array([1.0, 1.52, 2.36, 3.55, 5.1]) * f, [0.75, 0.50, 0.32, 0.17, 0.08], [0.075, 0.058, 0.040, 0.026, 0.016], 0.0009, "cone", *key)),
               (0, 0.42, dab(0.012, ("cone", *key), ("bp", 1250.0, 0.55), ("lp", 4500.0)))) * v


@sound(-15.5)
def n_pp_open():
    """Two clothes pegs for a hinge. The pair of barrels tips open and says so twice."""
    creak_ = zip_(0.075, [(0, 70), (0.075, 175)], [(0, 700), (0.075, 1500)], "peg", sharp=4.0) * curve(time(secs(0.075)), (0, 0.7), (0.05, 1.0), (0.075, 0.1))
    clop = mix((0, 1.1, _cone(262.0, 1.0, "open")), (0, 0.34, thud(118.0, 0.070, 0.7)),
               (0, 0.38, knock(0.10, [905.0, 1480.0, 2350.0], [0.5, 0.35, 0.2], [0.032, 0.024, 0.015], 0.0004, "open")),
               (0.002, 0.07, pew(0.12, 1150.0, 0.0080, "peg", trips=5, keep=0.7)))
    return mix((0, 0.55, I.tap(0.7, 3, f=610.0)), (0, 0.45, creak_), (0.070, 1.0, clop), (0.122, 0.34, _cone(305.0, 1.0, "open 2")))


@sound(-16)
def n_pp_out():
    """Two empty cones hop out over the shoulder and have a look at the floor."""
    leave = mix((0, 1.0, _cone(392.0, 1.0, "out 1")), (0.062, 0.92, _cone(466.0, 1.0, "out 2")), (0, 0.18, whoosh(0.10, [(0, 900), (0.10, 2100)], [(0, 1), (0.10, 0)], 0.6, "out")))
    floor = [(a, 0.62 * v, _cone(330.0 * (1.0, 1.10, 0.96)[j % 3], 1.0, "floor a", j)) for j, (a, v) in enumerate(hops(0.31, 0.120, 0.62, 4, softer=0.55))]
    floor += [(a, 0.50 * v, _cone(402.0 * (1.0, 0.93, 1.06)[j % 3], 1.0, "floor b", j)) for j, (a, v) in enumerate(hops(0.365, 0.135, 0.60, 4, softer=0.52))]
    return ring(mix((0, 1.0, leave), *floor), "box", 0.07, 0.06)


@sound(-13.5)
def n_pp_in():
    """Thock. One popper; the second one is played a little higher."""
    def thock(f, key):
        rub = whoosh(0.034, [(0, 1100), (0.034, 1900)], [(0, 0.3), (0.028, 1.0), (0.034, 0.3)], 0.7, "thock", key, win=512)
        return mix((0, 0.32, rub), (0.026, 1.25, _cone(f, 1.0, "in", key, d=0.2)), (0.026, 0.55, thud(f * 0.52, 0.100, 0.55, 0.012)),
                   (0.026, 0.95, dab(0.016, ("thock", key), ("bp", 780.0, 0.5), ("lp", 4000.0))))
    return mix((0, 0.3, I.tap(0.5, 1, f=700.0)), (0, 1.0, thock(200.0, 1)))


@sound(-12.5)
def n_pp_shut():
    """Wood on wood, a spring, and no doubt about it."""
    slam = mix((0, 1.20, knock(0.24, [181.0, 296.0, 468.0, 742.0, 1160.0, 1790.0, 2700.0], [0.55, 0.62, 0.52, 0.40, 0.26, 0.15, 0.07],
                               [0.105, 0.088, 0.066, 0.046, 0.032, 0.021, 0.013], 0.0006, "pp shut")),
               (0, 0.62, thud(80.0, 0.140, 1.1, 0.014, 0.6)), (0, 1.75, dab(0.020, "pp shut", ("bp", 1150.0, 0.45), ("lp", 5600.0))),
               (0.001, 0.12, pew(0.20, 1000.0, 0.0105, "pp shut", trips=5, keep=0.72)))
    peg = mix((0, 0.8, I.tap(1.0, 2, f=690.0)), (0, 0.6, dab(0.006, "pp peg", ("bp", 2300.0, 0.7), ("lp", 6500.0))))
    return ring(glue(mix((0, 0.45, peg), (0.012, 1.0, slam), (0.068, 0.62, peg)), 1.4), "box", 0.07, 0.08)


# --- the stamp ------------------------------------------------------------------------------------------------------------

@sound(-19)
def n_swing():
    """A pound of wood on the way, and the sleeve that goes with it."""
    d = 0.27
    low = whoosh(d, [(0, 210), (0.10, 520), (d, 230)], [(0, 0.35), (0.02, 0.6), (0.095, 1.0), (0.17, 0.35), (d, 0)], 0.6, "swing")
    air = whoosh(d, [(0, 620), (0.10, 1500), (d, 700)], [(0, 0.3), (0.02, 0.5), (0.10, 1.0), (0.17, 0.3), (d, 0)], 0.55, "swing air")
    sleeve = whoosh(0.16, [(0, 1900), (0.16, 2900)], [(0, 1.0), (0.05, 0.6), (0.16, 0)], 0.6, "sleeve") * flutter(secs(0.16), 44.0, 0.6)
    return mix((0, 1.0, low), (0, 0.55, air), (0, 0.20, sleeve), (0, 0.8, crumple(0.10, [(0, 500), (0.10, 0)], "swing", hi=4000.0)))


def _rubber(size, *key):
    """A slab of wet rubber as large as a door mat, and the wooden handle that drives it."""
    slam = mix((0, 1.15, thud(50.0 * size ** -0.5, 0.27, 1.5, 0.017, 1.6)), (0, 0.70, thud(92.0 / size, 0.13, 0.9, 0.012)),
               (0, 1.55, dab(0.045, (*key, "face"), ("bp", 480.0, 0.45), ("lp", 2500.0), t60=0.038)),
               (0, 1.05, dab(0.012, (*key, "edge"), ("bp", 1600.0, 0.5), ("lp", 6000.0))))
    handle = knock(0.20, np.array([274.0, 418.0, 663.0, 1045.0, 1620.0]) / size, [0.62, 0.55, 0.40, 0.24, 0.12], [0.090, 0.075, 0.055, 0.036, 0.022], 0.0006, *key, "handle")
    squelch = _wet(0.12, (*key, "wet"), 360.0, 1500.0, 300.0) + 0.9 * whoosh(0.12, [(0, 620), (0.05, 1350), (0.12, 700)], [(0, 0), (0.010, 1), (0.05, 0.6), (0.12, 0)], 0.35, *key)
    lift = mix((0, 0.9, _wet(0.060, (*key, "lift"), 800.0, 2400.0, 220.0)), (0.010, 0.40, zip_(0.045, [(0, 190), (0.045, 400)], [(0, 1100), (0.045, 2300)], *key, sharp=7.0)),
               (0.044, 0.38, I.pok(0.7, 2, m=65.0)))
    return slam, handle, squelch, lift


@sound(-9.0)
def n_stamp():
    """RETURN TO SENDER. The whole street feels it."""
    slam, handle, squelch, lift = _rubber(1.0, "night stamp")
    y = glue(mix((0, 0.90, slam), (0, 0.95, handle), (0.005, 0.68, squelch)), 1.5)
    return mix((0, 1.0, ring(y, "box", 0.10, 0.12)), (0.135, 0.27, lift))


@sound(-17)
def n_ink():
    """The stamp has a drink from its pad, and comes away with a kiss."""
    pad = mix((0, 0.8, thud(118.0, 0.07, 0.4, 0.02)), (0, 0.9, dab(0.022, "pad", ("bp", 520.0, 0.6), ("lp", 1800.0))), (0.008, 1.0, _wet(0.14, "pad", 380.0, 1500.0, 210.0)),
              (0.004, 0.5, whoosh(0.13, [(0, 500), (0.13, 1100)], [(0, 0.3), (0.04, 1), (0.13, 0)], 0.4, "pad")))
    kiss = mix((0, 0.9, _wet(0.055, "kiss", 900.0, 2600.0, 240.0)), (0.036, 0.75, I.pok(0.8, 1, m=70.0)), (0.034, 0.25, dab(0.006, "kiss", ("bp", 2100.0, 0.8))))
    return mix((0, 1.0, pad), (0.165, 0.75, kiss))


# --- what a staple does to things -------------------------------------------------------------------------------------------

@takes(-17.5)
def n_hit_card(j):
    """Into the wall of a house. The house does not mind."""
    k = (1.0, 0.91)[j]
    board = knock(0.10, np.array([212.0, 331.0, 487.0, 702.0, 1040.0]) * k, [0.60, 0.62, 0.46, 0.28, 0.15], [0.056, 0.046, 0.034, 0.024, 0.015], 0.0008, "card", j)
    return mix((0, 0.9, board), (0, 1.0, dab(0.010, ("card", j), ("bp", 1500.0, 0.5), ("lp", 5500.0))), (0, 0.35, thud(126.0 * k, 0.045, 0.5, 0.008)),
               (0.001, 0.9, crumple(0.055, [(0, 1500), (0.015, 600), (0.055, 0)], "hit card", j, hi=5000.0)))


@sound(-17)
def n_hit_wood():
    """Tock, and it sticks."""
    plank = knock(0.10, [382.0, 641.0, 1015.0, 1590.0, 2410.0], [0.55, 0.62, 0.45, 0.26, 0.12], [0.052, 0.042, 0.030, 0.020, 0.012], 0.0004, "wood")
    return filt(mix((0, 1.0, plank), (0, 0.75, dab(0.007, "wood", ("bp", 2300.0, 0.6), ("lp", 7000.0))), (0, 0.24, thud(172.0, 0.040, 0.5, 0.008)),
                    (0.001, 0.06, pew(0.05, 2300.0, 0.0036, "wood"))), ("hp", 95.0))


@takes(-16.5)
def n_hit_tin(j):
    """A bin, a lorry, a lamp: tin says its name, shortly. Then the staple falls off."""
    k = (1.0, 1.17)[j]
    f = np.array([418.0, 667.0, 968.0, 1432.0, 2015.0, 2840.0, 3960.0]) * k
    sheet = knock(0.30, f, [0.34, 0.50, 0.52, 0.44, 0.30, 0.18, 0.09], [0.170, 0.185, 0.160, 0.130, 0.095, 0.065, 0.040], 0.00028, "tin", j)
    twin = knock(0.30, f * 1.011, [0.20, 0.30, 0.30, 0.24, 0.16, 0.09, 0.04], [0.150, 0.160, 0.140, 0.110, 0.080, 0.055, 0.035], 0.00028, "tin twin", j)
    falls = [(a, 0.12 * v, knock(0.04, [2350.0 * k, 3720.0, 5300.0], [0.5, 0.4, 0.2], [0.022, 0.016, 0.010], 0.0002, "falls", j, int(a * 1000)))
             for a, v in hops(0.105 + 0.012 * j, 0.055, 0.6, 3)]
    return mix((0, 0.85, sheet), (0, 0.8, twin), (0, 0.65, dab(0.006, ("tin", j), ("bp", 2700.0, 0.6), ("lp", 7000.0))), (0, 0.40, thud(148.0, 0.045, 0.5, 0.008)), *falls)


@sound(-19)
def n_hit_glass():
    """A bottle, and it only wobbles."""
    f = np.array([1318.0, 2210.0, 3480.0, 4920.0, 6400.0])
    y = knock(0.36, f, [0.62, 0.46, 0.26, 0.12, 0.05], [0.230, 0.170, 0.110, 0.070, 0.040], 0.00022, "glass") + 0.6 * knock(
        0.36, f * 1.006, [0.62, 0.40, 0.22, 0.10, 0.04], [0.200, 0.150, 0.095, 0.060, 0.035], 0.00022, "glass 2")
    return mix((0, 0.8, y), (0, 0.45, dab(0.005, "glass", ("bp", 3600.0, 0.7), ("lp", 8000.0))), (0, 0.30, knock(0.05, [471.0, 760.0], [0.5, 0.4], [0.035, 0.028], 0.0006, "bottle")))


@sound(-19)
def n_hit_cloth():
    """Fup."""
    d = 0.11
    air = whoosh(d, [(0, 900), (0.03, 520), (d, 330)], [(0, 1.0), (0.018, 0.7), (0.05, 0.22), (d, 0)], 0.7, "cloth", win=512)
    return mix((0, 1.0, dab(0.030, "cloth", ("bp", 640.0, 0.5), ("lp", 2400.0), attack=0.0012, t60=0.034)), (0, 0.8, air), (0, 0.60, thud(116.0, 0.060, 0.5, 0.012)),
               (0.012, 0.20, whoosh(0.09, [(0, 2100), (0.09, 1300)], [(0, 1), (0.09, 0)], 0.5, "threads", win=512)))


def _tear(d, lo, hi, *key):
    """Paper gives way, fibre after fibre: a comb of small tears through two bands of noise."""
    n = secs(d)
    t = time(n)
    r = rng("tear", *key)
    teeth = np.exp(-np.mod(turn(curve(t, (0, lo), (d, hi)) * (1.0 + 0.30 * filt(r.standard_normal(n), ("lp", 90.0, 0.7)) * 7.0)), 1.0) * 4.0)
    bright = sweep(r.standard_normal(n), "bp", curve(t, (0, 1500), (d, 3000)), 0.65) * (0.2 + teeth)
    body = sweep(r.standard_normal(n), "bp", curve(t, (0, 420), (d, 720)), 1.0) * (0.2 + 1.2 * teeth)
    return 0.6 * bright + 1.2 * body


@takes(-14.5)
def n_hit_foe(j):
    """You hit somebody. The paper says it, and a small wooden tick on top says it again, so that one knows without looking."""
    k = (1.0, 0.94)[j]
    d = 0.075
    rip_ = _tear(d, 210.0 * k, 420.0, "foe", j) * curve(time(secs(d)), (0, 1.0), (0.012, 1.0), (0.040, 0.45), (d, 0))
    slap = mix((0, 0.9, dab(0.022, ("foe", j), ("bp", 1050.0, 0.5), ("lp", 5000.0))), (0, 0.50, thud(152.0 * k, 0.060, 0.9, 0.010)),
               (0, 0.8, crumple(0.07, [(0, 2400), (0.02, 1100), (0.07, 0)], "foe", j)))
    tick_ = knock(0.09, [float(hz(91)), float(hz(98)), float(hz(91)) * 2.76], [0.62, 0.46, 0.12], [0.085, 0.060, 0.014], 0.00022, "you hit", loose=0.0)
    return filt(mix((0, 0.72, slap), (0.002, 0.42, rip_), (0, 1.10, tick_), (0, 0.16, dab(0.003, ("you hit", j), ("bp", 3600.0, 0.9)))), ("hs", 4500.0, 0.7, -4.5))


@sound(-13.5)
def n_crit():
    """Right where it hurts: the same, higher, and somebody touches a very small bell."""
    d = 0.055
    rip_ = _tear(d, 330.0, 620.0, "crit") * curve(time(secs(d)), (0, 1.0), (0.010, 1.0), (d, 0))
    bell_ = mix((0, 1.0, note(I.celesta, 98, 0.9, 0.3)), (0, 0.42, note(I.music_box, 103, 0.8, 0.3)),
                (0.0, 0.40, knock(0.10, [float(hz(91)), float(hz(98))], [0.6, 0.6], [0.060, 0.050], 0.0002, "crit", loose=0.0)))
    bell_ = bell_ * fall(time(len(bell_)), 0.62)
    return mix((0, 0.8, dab(0.014, "crit", ("bp", 1700.0, 0.5), ("lp", 6500.0))), (0, 0.42, thud(170.0, 0.050, 0.9, 0.009)), (0.001, 0.50, rip_), (0, 0.72, bell_))[:secs(0.55)]


def _glock(m, d=0.6):
    """One bar of a glockenspiel and a hard little beater."""
    f = float(hz(m))
    n = secs(d)
    y = modes(n, [f, f * 1.0015, f * 2.756, f * 5.40], [0.55, 0.25, 0.20, 0.08], [d * 1.1, d, d * 0.30, d * 0.10], [0, 0.4, 0, 0])
    return mix((0, 1.0, y * rise(time(n), 0.0006)), (0, 0.22, dab(0.004, ("glock", m), ("bp", 4200.0, 0.8), ("lp", 8000.0))), (0, 0.15, I.tap(0.7, 1, f=640.0)))


@sound(-13)
def n_down():
    """Somebody is beaten and remembers where they wanted to go: C, D, G, the first three notes of "Dear Moon"."""
    tune = mix((0.0, 0.72, _glock(84, 0.28)), (0.062, 0.80, _glock(86, 0.28)), (0.124, 1.0, _glock(91, 0.62)), (0.124, 0.30, note(I.glass, 79, 0.7, 0.4)))
    paper = mix((0, 1.0, crumple(0.30, [(0, 1500), (0.06, 900), (0.16, 350), (0.30, 0)], "down")), (0, 0.55, flap(70, 1.1)), (0.10, 0.40, flap(71, 0.9)))
    return ring(mix((0, 0.85, edges(tune, 0.0, 0.10)), (0, 0.55, paper), (0, 0.35, thud(140.0, 0.05, 0.6))), "plate", 0.05, 0.12)[:secs(0.72)]


@sound(-14.5)
def n_block():
    """Tching. The staple changes its mind on a steel blade and leaves, spinning."""
    f = np.array([905.0, 1490.0, 2305.0, 3260.0, 4480.0, 5900.0])
    steel = knock(0.34, f, [0.26, 0.46, 0.52, 0.38, 0.20, 0.08], [0.170, 0.200, 0.170, 0.120, 0.080, 0.045], 0.00016, "block") + 0.7 * knock(
        0.34, f * 1.008, [0.20, 0.42, 0.46, 0.32, 0.16, 0.06], [0.150, 0.180, 0.150, 0.110, 0.070, 0.040], 0.00016, "block 2")
    d = 0.20
    n = secs(d)
    t = time(n)
    away = np.sin(TAU * turn(2750.0 * 2.0 ** (-1.15 * (t / d) ** 0.8))) * (0.55 + 0.45 * np.cos(TAU * turn(52.0 - 90.0 * t))) * curve(t, (0, 0), (0.012, 1.0), (d, 0)) ** 1.4
    return mix((0, 0.62, steel), (0, 0.65, dab(0.006, "block", ("bp", 2600.0, 0.6), ("lp", 8000.0))), (0, 0.42, thud(168.0, 0.040, 0.5, 0.008)), (0.010, 0.17, away))


# --- Crumple: a letter somebody has crumpled --------------------------------------------------------------------------------

def _round(d, parts, *floor):
    """A loop: what sticks out at its end goes in at its start."""
    out = np.zeros(secs(d))
    for a, g, x in parts:
        x = np.asarray(x, float)
        np.add.at(out, (secs(a % d) + np.arange(len(x))) % len(out), g * x)
    for g, x in floor:
        out += g * x[:len(out)]
    return out


@sound(-18, loop=True)
def n_cr_roll():
    """A paper ball as tall as a child comes down the street. It is not round, so it has a gait."""
    r = rng("cr roll")
    turn_ = 0.44                                                             # one turn, three of them in the loop
    dents = [(0.00, 1.00, 1.0), (0.17, 0.45, 1.22), (0.33, 0.80, 0.90), (0.52, 0.35, 1.35), (0.66, 0.70, 1.08), (0.85, 0.42, 1.18)]
    parts = []
    for lap in range(3):
        for j, (a, v, k) in enumerate(dents):
            at, v = (lap + a + r.normal(0, 0.012)) * turn_, v * r.uniform(0.75, 1.15)
            parts += [(at, 0.95 * v, crumple(0.10, [(0, 700), (0.02, 1900), (0.05, 700), (0.10, 0)], "roll", lap, j, lo=600.0, hi=4200.0, heavy=0.9, long=1.5)),
                      (at + 0.012, 1.10 * v, knock(0.09, np.array([168.0, 259.0, 402.0, 610.0]) * k, [0.7, 0.55, 0.35, 0.18], [0.060, 0.048, 0.032, 0.020], 0.0016, "dent", lap, j)),
                      (at + 0.010, 0.60 * v, dab(0.022, ("dent", lap, j), ("bp", 620.0, 0.5), ("lp", 2800.0), attack=0.002))]
    n = secs(3 * turn_)
    rub = circ(noise(n, "cr rub"), ("bp", 1350.0, 0.6), ("lp", 4500.0)) * (0.6 + 0.4 * np.sin(TAU * (3 * np.arange(n) / n + 0.1)))
    return _round(3 * turn_, parts, (0.055, rub))


@sound(-13)
def n_cr_open():
    """It takes a breath, and there it stands: all four corners at once."""
    d = 0.30
    n = secs(d)
    strain_ = crumple(0.050, [(0, 900), (0.050, 3600)], "cr strain", lo=900.0, hi=6000.0) * np.linspace(1.0, 1.05, secs(0.050))
    fwap = mix((0, 1.25, dab(0.034, "cr open", ("bp", 880.0, 0.45), ("lp", 5000.0), t60=0.044)), (0, 0.62, thud(134.0, 0.085, 0.75, 0.014)), (0, 0.55, _clap(1.15, "cr open")),
               (0, 0.55, knock(0.12, [231.0, 364.0, 561.0, 880.0], [0.6, 0.5, 0.35, 0.2], [0.060, 0.046, 0.032, 0.020], 0.0010, "cr open")))
    after = whoosh(d, [(0, 1700), (0.10, 1100), (d, 700)], [(0, 0.9), (0.05, 0.6), (0.16, 0.25), (d, 0)], 0.65, "cr open") * flutter(n, 36.0 - 46.0 * time(n), 0.75, 1.5)
    return mix((0, 0.45, dab(0.006, "cr first", ("bp", 1600.0, 0.6), ("lp", 5000.0))), (0, 0.95, strain_), (0.045, 1.0, fwap), (0.060, 0.48, after),
               (0.05, 0.7, crumple(0.24, [(0, 1700), (0.05, 600), (0.24, 0)], "cr open 2")))


@sound(-18.5, loop=True)
def n_cr_run():
    """Four paper corners in a great hurry: tapata, tapata."""
    r = rng("cr run")
    step = 0.34                                                              # three of them: a loop shorter than a second confuses some decoders
    feet = ((0.00, 1.00, 1.00), (0.24, 0.72, 1.17), (0.46, 0.86, 0.90), (0.70, 0.60, 1.29))
    parts = []
    for g in range(3):
        for j, (a, v, k) in enumerate(feet):
            at, v = (g + a + r.normal(0, 0.012)) * step, v * r.uniform(0.82, 1.12)
            parts += [(at, 0.95 * v, dab(0.013, ("foot", g, j), ("bp", 1750.0 * k, 0.65), ("lp", 5500.0))),
                      (at, 1.05 * v, knock(0.05, np.array([345.0, 562.0, 905.0]) * k, [0.6, 0.45, 0.25], [0.030, 0.023, 0.015], 0.0007, "foot", g, j)),
                      (at + 0.004, 0.75 * v, crumple(0.055, [(0, 1100), (0.055, 0)], "foot", g, j, hi=5500.0)),
                      (at + 0.030, 0.18 * v, whoosh(0.07, [(0, 1500), (0.07, 2300)], [(0, 0), (0.03, 1), (0.07, 0)], 0.5, "foot", g, j, win=512))]
    return _round(3 * step, parts)


@sound(-13)
def n_cr_leap():
    """Paper can shriek, if one blows along its edge hard enough."""
    d = 0.52
    n = secs(d)
    t = time(n)
    r = rng("leap")
    f = 330.0 * 2.0 ** curve(t, (0, 0), (0.05, 0.75), (0.15, 1.55), (0.30, 1.72), (0.42, 1.25), (d, 0.55))
    f = f * (1.0 + 0.035 * np.sin(TAU * 27.0 * t) + 0.05 * filt(r.standard_normal(n), ("lp", 45.0, 0.7)) * 9.0)
    ph = turn(f)
    a = curve(t, (0, 0.25), (0.035, 0.8), (0.16, 1.0), (0.32, 0.85), (0.45, 0.30), (d, 0)) * (0.72 + 0.28 * np.sin(TAU * turn(41.0, n)))
    x = sum(np.sin(TAU * k * ph + 0.4 * k) * k ** -0.55 for k in range(1, 9))
    throat = B.paper(x * a * 0.55, ph, a, r, 1.2)
    sheet_ = whoosh(d, [(0, 900), (0.18, 2300), (d, 1000)], [(0, 0.5), (0.05, 0.8), (0.20, 1.0), (0.36, 0.4), (d, 0)], 0.6, "leap") * flutter(n, 34.0 - 22.0 * t, 0.7)
    push = mix((0, 0.8, dab(0.020, "leap", ("bp", 1200.0, 0.5), ("lp", 5000.0))), (0, 0.5, thud(150.0, 0.06, 0.6)))
    return mix((0, 0.42, throat), (0, 0.75, sheet_), (0, 0.8, push), (0, 0.7, crumple(0.30, [(0, 1700), (0.08, 700), (0.30, 0)], "leap")))


@sound(-11.5)
def n_cr_slap():
    """On your face, all of it. The world goes dull for a moment."""
    d = 0.42
    n = secs(d)
    t = time(n)
    slap = mix((0, 1.0, _clap(1.35, "face", 0.6)), (0.006, 1.30, dab(0.040, "face", ("bp", 720.0, 0.45), ("lp", 4200.0), t60=0.036)), (0.006, 0.80, thud(108.0, 0.11, 0.9, 0.014)),
               (0.007, 0.50, knock(0.14, [268.0, 421.0, 690.0], [0.6, 0.5, 0.3], [0.080, 0.060, 0.040], 0.0010, "head")))
    under = filt(crumple(d, [(0, 1700), (0.08, 700), (0.20, 1000), (d, 0)], "face", lo=400.0, hi=2600.0, long=2.0), ("lp", 1100.0)) * 2.2
    breath = whoosh(d, [(0, 420), (0.18, 640), (d, 360)], [(0, 0), (0.06, 0.5), (0.18, 1.0), (d, 0)], 0.5, "face") * flutter(n, 30.0, 0.8)
    return mix((0, 1.0, glue(slap, 1.3)), (0.012, 0.50, under), (0.03, 0.42, breath * curve(t, (0, 1), (d, 0.4))))


@sound(-18.5)
def n_cr_flat():
    """It lets go of being crumpled, and that is a relief."""
    d = 0.78
    n = secs(d)
    t = time(n)
    unfold = crumple(d, [(0, 1100), (0.10, 620), (0.30, 260), (0.55, 70), (d, 0)], "flat", lo=800.0, hi=5500.0, heavy=0.8, long=1.2)
    f = 590.0 * 2.0 ** (-0.95 * np.clip((t - 0.06) / 0.62, 0, 1) ** 1.2) * (1.0 + 0.010 * np.sin(TAU * 5.5 * t))
    a = curve(t, (0, 0), (0.10, 0.9), (0.22, 1.0), (0.62, 0.12), (d, 0))
    sigh = (np.sin(TAU * turn(f)) + 0.16 * np.sin(2 * TAU * turn(f) + 0.4)) * a
    breath = whoosh(d, [(0, 1450), (0.15, 1250), (0.68, 560), (d, 500)], [(0, 0.1), (0.09, 0.9), (0.22, 1.0), (0.60, 0.22), (d, 0)], 0.30, "sigh")
    down = mix((0, 0.5, dab(0.020, "flat down", ("bp", 1100.0, 0.5), ("lp", 4000.0))), (0, 0.4, thud(155.0, 0.045, 0.4)), (0, 0.7, crumple(0.07, [(0, 500), (0.07, 0)], "flat down")))
    return mix((0, 0.95, unfold), (0, 0.11, sigh), (0, 0.55, breath), (0.60, 0.42, down))


# --- Jack: a parcel with a spring in it -------------------------------------------------------------------------------------

def _box(size, *key, lid=1.0):
    """A parcel as large as an armchair, dropped by a hand's width: hollow card, and the lid claps."""
    f = np.array([117.0, 182.0, 268.0, 385.0, 561.0, 820.0, 1190.0]) / size
    return mix((0, 1.0, knock(0.22, f, [0.40, 0.52, 0.60, 0.52, 0.36, 0.21, 0.11], [0.100, 0.090, 0.075, 0.056, 0.040, 0.026, 0.016], 0.0009, "box", *key)),
               (0, 1.15, dab(0.018, ("box", *key), ("bp", 1050.0 / size, 0.45), ("lp", 4600.0))), (0.021, 0.34 * lid, I.tap(0.8, len(key), f=395.0 / size)),
               (0.002, 0.55, crumple(0.06, [(0, 900), (0.06, 0)], "box", *key, hi=4500.0)))


def _jingle(v, *key):
    """What is inside: a spring as thick as an arm, and it touches the walls."""
    r = rng("jingle", *key)
    f = np.array([1370.0, 2090.0, 3010.0, 4240.0]) * r.uniform(0.92, 1.08)
    return mix((0, v, knock(0.13, f, [0.42, 0.44, 0.26, 0.12], [0.085, 0.070, 0.045, 0.030], 0.00035, "jingle", *key)),
               (0, 0.22 * v, pew(0.13, 1250.0, 0.0090, "jingle", *key, trips=4, keep=0.75)))


def _boing(d, f, wag, *key, high=0.62, bright=1.0, wire=0.045):
    """A huge spring with a head on it. The head goes up and down, the note goes with it, and so does the mouth: boi-oi-oi-oing.
    f: where the note comes to rest. wag: how often a second it nods, a number or a curve."""
    n = secs(d)
    t = time(n)
    r = rng("boing", *key)
    nod = np.cos(TAU * turn(np.broadcast_to(np.asarray(wag, float), (n,)))) * np.exp(-t / (d * 0.50))
    ph = turn(f * 2.0 ** (high * nod + 0.55 * np.exp(-t / 0.018)))
    x = np.zeros(n)
    for k in range(1, 34):
        if k * f * 1.7 < 7500.0:
            x += np.sin(TAU * k * ph + r.uniform(0, 0.9)) * abs(np.sin(np.pi * k * 0.215)) / k ** 0.42
    mouth = 640.0 * bright * 2.0 ** (1.15 * nod)
    y = 1.5 * sweep(x, "bp", mouth, 2.2) + 0.60 * sweep(x, "bp", mouth * 2.6, 2.6) + 0.42 * filt(x, ("lp", 420.0, 0.8))
    away = np.clip((d - t) / (d * 0.45), 0, 1) ** 1.3
    return y * rise(t, 0.0015) * fall(t, d * 1.9) * away * (0.80 + 0.20 * nod) * 0.30 + wire * pew(d, 760.0, 0.019, *key, trips=int(d * 11), top=7000.0, keep=0.80)


@sound(-17.5)
def n_jk_hop():
    """A parcel decides to be somewhere else."""
    n = secs(0.10)
    t = time(n)
    up = np.sin(TAU * turn(92.0 * 2.0 ** (0.95 * (t / 0.10) ** 0.7))) * rise(t, 0.003) * fall(t, 0.105)
    air = whoosh(0.16, [(0, 380), (0.16, 900)], [(0, 0.5), (0.04, 1.0), (0.16, 0)], 0.6, "hop")
    return mix((0, 0.95, _box(0.80, "hop", lid=0.4)), (0, 0.42, up), (0.01, 0.30, air), (0.030, 0.34, _jingle(1.0, "hop")))


@sound(-14)
def n_jk_land():
    """And there it is."""
    return ring(mix((0, 1.15, _box(1.06, "land")), (0, 0.36, thud(78.0, 0.12, 1.0, 0.014)), (0.012, 0.30, _jingle(1.0, "land")), (0.074, 0.34, _box(1.0, "land 2")),
                    (0.080, 0.16, _jingle(1.0, "land 2"))), "box", 0.06, 0.06)


@sound(-14.5)
def n_jk_rattle():
    """Something in this parcel cannot wait any longer."""
    d = 0.62
    parts, a, j = [], 0.0, 0
    while a < d - 0.02:
        u = a / d
        v = 0.42 + 0.58 * u
        parts += [(a, 0.85 * v, I.tap(v, j, f=(318.0, 402.0, 352.0)[j % 3] * (1.0 + 0.22 * u))), (a, 0.32 * v, _box(1.0 - 0.22 * u, "rattle", j, lid=0.5)),
                  (a + 0.006, 0.36 * v, _jingle(1.0, "rattle", j))]
        a += (0.074 - 0.034 * u) * (1.0, 0.86, 1.10)[j % 3]
        j += 1
    wind_ = zip_(d, [(0, 34), (d, 105)], [(0, 420), (d, 1350)], "wound", sharp=3.5) * curve(time(secs(d)), (0, 0.15), (d * 0.85, 1.0), (d, 0.9))
    return edges(mix(*parts, (0, 0.40, wind_))[:secs(d + 0.05)], 0.0004, 0.05)


@sound(-11)
def n_jk_out():
    """SURPRISE. Four flaps, and a spring with a face on it."""
    flaps = mix((0, 1.0, _clap(1.3, "jk out", 0.6)), (0, 0.9, _box(0.95, "out")), (0, 0.55, thud(98.0, 0.12, 1.1)), (0.019, 0.40, I.tap(0.9, 1, f=370.0)),
                (0.033, 0.36, I.tap(0.9, 2, f=455.0)),
                (0.006, 0.50, dab(0.020, "jk out", ("bp", 1500.0, 0.5), ("lp", 6000.0))))
    air = whoosh(0.30, [(0, 520), (0.10, 1700), (0.30, 700)], [(0, 0.5), (0.05, 1.0), (0.30, 0)], 0.6, "jk out")
    y = mix((0, 0.80, flaps), (0.012, 1.90, _boing(1.15, float(hz(43)), 7.8, "out", high=0.70)), (0.010, 0.38, air))
    return ring(glue(y, 1.2), "box", 0.05, 0.05)


@sound(-14.5)
def n_jk_throw():
    """The spring bends back and lets a ball of rubber bands go: thwop."""
    snap_ = _band_snap(196.0, 0.24, 0.9, "jk throw", 0.05)
    air = whoosh(0.26, [(0, 520), (0.07, 1650), (0.26, 800)], [(0, 0.5), (0.045, 1.0), (0.12, 0.35), (0.26, 0)], 0.5, "jk throw")
    return mix((0, 0.55, snap_), (0, 0.60, dab(0.013, "jk throw", ("bp", 1250.0, 0.5), ("lp", 5000.0))), (0, 0.60, thud(142.0, 0.070, 0.9)), (0.004, 0.55, air),
               (0, 0.45, I.pok(0.9, 2, m=57.0)))


@sound(-14)
def n_jk_in():
    """All of it goes back in, which nobody would have believed, and the lid shuts."""
    d = 0.26
    n = secs(d)
    t = time(n)
    coil = _boing(d, 98.0, 13.0, "in", high=0.40, bright=1.15)[::-1] * (0.45 + 0.55 * t / d)
    clicks = mix(*[(0.012 + 0.21 * (1 - (1 - j / 9.0) ** 1.5), 0.35 + 0.05 * j,
                    knock(0.03, np.array([1180.0, 1830.0, 2760.0]) * 1.05 ** j, [0.4, 0.4, 0.2], [0.016, 0.012, 0.008], 0.0003, "coil", j)) for j in range(10)])
    lid = mix((0, 1.0, _box(1.0, "in")), (0, 0.55, thud(104.0, 0.09, 0.8)), (0, 0.42, _clap(1.1, "jk in", 0.4)), (0.062, 0.34, I.tap(0.8, 4, f=430.0)), (0.012, 0.18, _jingle(1.0, "in")))
    return mix((0, 1.7, edges(coil, 0.002, 0.004)), (0, 0.62, clicks), (0, 0.85, dab(0.010, "jk in", ("bp", 1300.0, 0.6), ("lp", 5000.0))), (d - 0.006, 0.85, lid))


@sound(-15)
def n_jk_ball():
    """A ball of rubber bands, and it has just begun."""
    n = secs(0.20)
    t = time(n)
    p = turn(196.0 * (1.0 + 0.62 * (1 - np.exp(-t / 0.022)) - 0.09 * np.sin(TAU * 17.0 * t) * np.exp(-t / 0.06)))
    y = (np.sin(TAU * p) + 0.36 * np.sin(2 * TAU * p + 0.5) + 0.15 * np.sin(3 * TAU * p)) * rise(t, 0.0012) * fall(t, 0.17)
    return hot(mix((0, 0.75, y), (0, 0.95, dab(0.018, "ball", ("bp", 760.0, 0.6), ("lp", 3400.0))), (0, 0.42, thud(112.0, 0.065, 0.5)),
                   (0.002, 0.25, crumple(0.04, [(0, 900), (0.04, 0)], "ball", hi=3500.0))), 1.15, 0.1)


@sound(-11.5)
def n_jk_dead():
    """The spring runs wild, takes the head along and leaves by the roof. The box thinks about it and falls flat. A long way
    off something lands."""
    d = 0.95
    n = secs(d)
    t = time(n)
    r = rng("jk dead")
    u = t / d
    wag = np.cos(TAU * turn(9.0 + 26.0 * u ** 1.3)) * (0.62 - 0.40 * u)
    f = 98.0 * 2.0 ** (3.35 * u ** 1.45 + wag)
    ph = turn(f)
    x = sum(np.sin(TAU * k * ph + r.uniform(0, 0.9)) * abs(np.sin(np.pi * k * 0.215)) / k ** 0.6 * np.clip(1.6 - k * f / 5200.0, 0, 1) for k in range(1, 26))
    wild = (1.2 * sweep(x, "bp", np.clip(720.0 * 2.0 ** (1.2 * u + 0.9 * wag), 60, 9000), 1.5) + 0.42 * x) * rise(t, 0.0015) * curve(t, (0, 1.0), (0.25, 0.80), (0.70, 0.34), (d, 0)) * 0.34
    sprong = mix((0, 0.9, _box(1.0, "dead")), (0, 0.75, dab(0.016, "dead", ("bp", 1600.0, 0.5), ("lp", 6500.0))), (0, 0.55, _jingle(1.0, "dead")),
                 (0, 0.16, pew(0.5, 820.0, 0.017, "dead", trips=12, keep=0.86)), (0, 0.6, thud(92.0, 0.12, 1.1)))
    sides = mix((0.0, 0.42, _clap(1.25, "side a", 0.5)), (0.105, 0.48, _clap(1.38, "side b", 0.5)), (0.225, 0.52, _clap(1.30, "side c", 0.5)),
                (0.40, 0.95, _clap(1.75, "side d", 0.8)), (0.408, 0.85, _box(1.2, "flat")), (0.408, 0.62, thud(82.0, 0.13, 0.8)),
                (0.42, 0.30, whoosh(0.30, [(0, 900), (0.30, 350)], [(0, 1), (0.10, 0.4), (0.30, 0)], 0.7, "flat")))
    far = mix(*[(a, 0.13 * v, _jingle(1.0, "far", int(a * 1000))) for a, v in hops(0, 0.115, 0.62, 4)])
    return ring(mix((0, 0.95, sprong), (0.006, 1.05, wild), (0.66, 0.72, sides), (1.36, 0.8, far)), "box", 0.05, 0.06)


@sound(-16.5)
def n_jk_mutter():
    """Hmpf. "I was asleep." It says so through two layers of corrugated board."""
    words = [(0.00, 0.11, (55.0, 57.5), "mm", "uh", 0.75), (0.15, 0.10, (54.0, 52.5), "eh", "uh", 0.70), (0.29, 0.21, (56.0, 61.5, 57.0), "oh", "ah", 1.0),
             (0.55, 0.09, (53.0, 54.0), "uh", "eh", 0.70),
             (0.67, 0.10, (55.0, 53.5), "mm", "oh", 0.75), (0.81, 0.24, (57.5, 54.0, 48.0), "ah", "mm", 0.90)]
    y = B.babble(1.10, words, "jack", tremor=16.0, croak=0.22, breath=0.6)
    y = 0.55 * filt(y, ("hp", 120.0), ("lp", 1500.0, 0.7)) + 0.60 * filt(y, ("bp", 310.0, 1.6)) + 0.42 * filt(y, ("bp", 690.0, 2.0))      # inside a box
    return mix((0, 1.0, y), (0.50, 0.10, _jingle(1.0, "mutter")), (1.02, 0.16, I.tap(0.6, 2, f=360.0)))


# --- Snips: a pair of scissors on tiptoe ------------------------------------------------------------------------------------

BLADE = np.array([612.0, 1048.0, 1655.0, 2460.0, 3390.0, 4610.0, 6080.0])


def _blade(k, d, *key, hard=0.00018):
    """Three and a half metres of steel are touched: everything in it rings, the low notes longest."""
    a, z = [0.24, 0.40, 0.52, 0.44, 0.30, 0.16, 0.07], np.array([1.0, 0.95, 0.80, 0.62, 0.45, 0.30, 0.18]) * d
    return knock(d * 1.05, BLADE * k, a, z, hard, "blade", *key) + 0.75 * knock(d * 1.05, BLADE * k * 1.0065, a, z * 0.85, hard, "blade twin", *key)


def _shing(d, tone, env, *key):
    """Steel drawn along steel: a hiss that sings, because both blades are bells."""
    n = secs(d)
    t = time(n)
    r = rng("shing", *key)
    x = r.standard_normal(n) * np.maximum(curve(t, *env), 0.0) * (0.80 + 0.20 * np.sin(TAU * turn(63.0, n)))
    f = curve(t, *tone)
    y = sum(sweep(x, "bp", np.minimum(f * g, 15000.0), q) * a * np.sqrt(q) for g, q, a in ((1.0, 26.0, 0.8), (1.34, 34.0, 1.0), (1.87, 38.0, 0.8), (2.52, 30.0, 0.45)))
    return filt(0.36 * y + 0.34 * sweep(x, "bp", f * 1.15, 0.9), ("lp", 6800.0, 0.6), ("hs", 5000.0, 0.6, -3.0))


@takes(-14)
def n_sn_step(j):
    """One steel tip on stone. Then nothing, and one counts. Then the other."""
    k = (1.0, 1.122)[j]
    stone = mix((0, 1.1, dab(0.005, ("stone", j), ("bp", 3000.0, 0.6), ("lp", 8000.0))), (0, 0.60, thud(94.0 * k, 0.065, 0.9, 0.010)),
                (0, 0.62, knock(0.07, np.array([355.0, 610.0, 1130.0]) * k, [0.5, 0.5, 0.34], [0.042, 0.034, 0.022], 0.0003, "stone", j)))
    return ring(mix((0, 1.0, stone), (0, 0.36, _blade(1.06 * k, 0.34, "step", j)), (0.013, 0.10, _blade(1.75 * k, 0.12, "step 2", j)),
                    (0.030, 0.09, dab(0.03, ("dust", j), ("bp", 3600.0, 0.6), ("lp", 8000.0)))), "box", 0.07, 0.08)


@sound(-14)
def n_sn_open():
    """The blades part, slowly, so that one has time to hear it."""
    d = 0.62
    draw = _shing(d, [(0, 1180), (0.30, 1620), (d, 2200)], [(0, 0.35), (0.03, 0.55), (0.34, 1.0), (0.50, 0.80), (d, 0)], "open")
    end = mix((0, 0.62, _blade(1.22, 0.62, "open end")), (0, 0.45, dab(0.006, "sn open", ("bp", 2700.0, 0.6), ("lp", 8000.0))), (0, 0.30, thud(182.0, 0.05, 0.5)))
    pivot = mix((0, 0.8, knock(0.05, [742.0, 1260.0, 2110.0], [0.5, 0.4, 0.25], [0.026, 0.020, 0.014], 0.0004, "pivot")), (0, 0.4, dab(0.006, "pivot", ("bp", 1900.0, 0.6))))
    return ring(mix((0, 0.80, draw), (0, 0.55, pivot), (0.46, 0.50, end)), "plate", 0.05, 0.15)[:secs(1.05)]


@sound(-11)
def n_sn_snap():
    """SNIP. Everything in its way would now be two things."""
    cut = _shing(0.060, [(0, 1700), (0.060, 3300)], [(0, 0.45), (0.050, 1.0), (0.060, 0.2)], "snap")
    shut = mix((0, 0.90, _blade(1.0, 0.24, "snap")), (0, 1.25, dab(0.014, "sn snap", ("bp", 1900.0, 0.45), ("lp", 7500.0))), (0, 0.90, thud(118.0, 0.085, 1.0, 0.011, 0.5)),
               (0, 0.85, knock(0.14, [287.0, 463.0, 742.0, 1160.0], [0.55, 0.60, 0.46, 0.30], [0.062, 0.052, 0.040, 0.028], 0.0005, "sn snap")), (0.024, 0.30, _blade(1.38, 0.10, "snap 2")))
    return ring(glue(mix((0, 0.62, dab(0.006, "sn go", ("bp", 2300.0, 0.7), ("lp", 7000.0))), (0, 0.62, cut), (0.052, 0.90, shut)), 1.4), "box", 0.07, 0.08)


@sound(-13)
def n_sn_leap():
    """Blades first. The air has to go somewhere."""
    d = 0.62
    n = secs(d)
    t = time(n)
    push = mix((0, 0.75, _blade(0.86, 0.22, "leap")), (0, 0.8, thud(104.0, 0.10, 1.0)), (0, 0.9, dab(0.012, "sn leap", ("bp", 1700.0, 0.5), ("lp", 6500.0))))
    air = whoosh(d, [(0, 520), (0.16, 1500), (0.34, 2300), (d, 900)], [(0, 0.2), (0.08, 0.6), (0.27, 1.0), (0.42, 0.45), (d, 0)], 0.46,
                 "sn leap") * (0.72 + 0.28 * np.cos(TAU * turn(11.0 + 16.0 * t)))
    sing = _shing(d, [(0, 1250), (0.30, 2050), (d, 1500)], [(0, 0.1), (0.10, 0.5), (0.30, 1.0), (0.48, 0.4), (d, 0)], "sn leap")
    return mix((0, 0.70, push), (0.01, 0.95, air), (0.01, 0.30, sing))


@sound(-11.5)
def n_sn_stuck():
    """THOK, and there it stands, up to its elbows in the floor, and trembles with rage."""
    d = 1.0
    n = secs(d)
    t = time(n)
    thok = mix((0, 1.0, knock(0.24, [152.0, 244.0, 379.0, 588.0, 905.0, 1420.0], [0.60, 0.66, 0.56, 0.40, 0.24, 0.12],
                              [0.120, 0.100, 0.070, 0.048, 0.032, 0.020], 0.0006, "thok")),
               (0, 1.35, dab(0.020, "thok", ("bp", 1150.0, 0.45), ("lp", 6000.0))),
               (0, 0.75, thud(76.0, 0.15, 1.2, 0.014, 0.6)), (0, 0.40, _blade(0.92, 0.30, "thok")),
               (0.006, 0.9, crumple(0.10, [(0, 1500), (0.03, 500), (0.10, 0)], "splinters", lo=1000.0, hi=5000.0, heavy=1.0)))
    shake = np.exp(-t / 0.34)                                               # the blades are a ruler on the edge of a desk
    q = turn(24.0 * (1.0 - 0.18 * t / d))
    f = 146.8 * (1.0 + 0.05 * shake * np.cos(TAU * q))
    ph = turn(f)
    hum = sum(np.sin(TAU * k * ph + 0.5 * k) * k ** -0.75 for k in range(1, 15))
    hum = sweep(hum, "bp", 520.0 * 2.0 ** (0.9 * np.cos(TAU * q) * shake + 0.8 * shake), 1.2) * (
        0.22 + 0.78 * np.cos(np.pi * q) ** 2) * rise(t, 0.012) * fall(t, 1.5) * np.clip((d - t) / 0.4, 0, 1)
    ringing = _blade(1.10, 0.75, "quiver")[:n]
    ringing = np.pad(ringing, (0, n - len(ringing))) * (0.35 + 0.65 * np.cos(np.pi * q + 0.6) ** 2)
    return ring(mix((0, 1.0, glue(thok, 1.3)), (0.016, 0.85, hum), (0.016, 0.26, ringing)), "box", 0.05, 0.05)


@sound(-13)
def n_sn_ping():
    """The rivet has had enough. It leaves with a G, and one can follow it until it hits something."""
    g = float(hz(91))
    d = 0.52
    n = secs(d)
    t = time(n)
    ping = modes(secs(0.85), g * np.array([1.0, 1.004, 2.41, 3.93, 5.7]), [0.55, 0.32, 0.34, 0.16, 0.07], [0.62, 0.55, 0.30, 0.15, 0.07], [0, 0.5, 0, 0, 0]) * rise(time(secs(0.85)), 0.0005)
    away = np.sin(TAU * turn(g * 1.5 * 2.0 ** (0.55 * np.sin(np.pi * np.clip(t / d, 0, 1) ** 0.8) - 0.35 * t / d))) * (
        0.6 + 0.4 * np.cos(TAU * turn(31.0, n))) * curve(t, (0, 0), (0.03, 0.8), (0.30, 0.5), (d, 0))
    lands = [(0.50 + a, 0.16 * v, knock(0.16, np.array([1980.0, 3120.0, 4570.0]) * (1.0 + 0.05 * i), [0.45, 0.40, 0.20], [0.100, 0.075, 0.045], 0.0002, "rivet", i))
             for i, (a, v) in enumerate(hops(0, 0.095, 0.6, 5, softer=0.68))]
    pop_ = mix((0, 0.7, dab(0.008, "ping", ("bp", 2600.0, 0.6), ("lp", 8000.0))), (0, 0.55, thud(174.0, 0.05, 0.8)), (0, 0.45, I.pok(0.9, 1, m=67.0)))
    return ring(mix((0, 0.70, ping), (0, 0.75, pop_), (0.01, 0.085, away), *lands), "plate", 0.05, 0.12)[:secs(1.0)]


@sound(-11.5)
def n_sn_fall():
    """Two halves, two notes, a lot of floor."""
    parts = []
    for half, (at, k, gap) in enumerate(((0.0, 0.88, 0.215), (0.085, 1.12, 0.185))):
        for j, (a, v) in enumerate(hops(at, gap, 0.64, 6, softer=0.62)):
            tip = (1.0, 1.31, 0.94, 1.22, 1.05, 1.15)[j]                     # tip, handle, tip ...
            parts += [(a, 0.62 * v, _blade(k * tip, 0.20 + 0.28 * v, "fall", half, j)), (a, 0.70 * v, dab(0.008, ("fall", half, j), ("bp", 2300.0, 0.5), ("lp", 7500.0))),
                      (a, 0.62 * v, thud(108.0 * k, 0.075, 0.8, 0.010)),
                      (a, 0.45 * v, knock(0.08, np.array([295.0, 502.0, 860.0]) * k * tip, [0.6, 0.5, 0.3], [0.045, 0.036, 0.024], 0.0005, "fall", half, j))]
    slide_ = _shing(0.34, [(0, 1700), (0.34, 1150)], [(0, 0), (0.05, 1.0), (0.34, 0)], "fall")
    return ring(glue(mix(*parts, (0.60, 0.13, slide_)), 1.2), "box", 0.08, 0.10)


# --- the Inspector: eight metres of folding rule ------------------------------------------------------------------------------

def _joint(size, v, *key):
    """One wooden rule clacks into line with the next, and its brass spring says yes."""
    f = np.array([1.0, 1.62, 2.47, 3.72, 5.4]) * 468.0 / size
    return mix((0, v, knock(0.13, f, [0.50, 0.62, 0.52, 0.32, 0.16], np.array([0.062, 0.050, 0.036, 0.024, 0.015]) * size ** 0.5, 0.0003, "joint", *key)),
               (0, 1.15 * v, dab(0.009, ("joint", *key), ("bp", 1900.0 / size ** 0.5, 0.5), ("lp", 7000.0))),
               (0, 0.30 * v, thud(172.0 / size, 0.050, 0.5, 0.008)), (0.007, 0.34 * v, knock(0.06, [2140.0, 3280.0, 4700.0], [0.42, 0.32, 0.14], [0.030, 0.022, 0.013], 0.0002, "brass", *key)))


def _foot(size, *key):
    """A leg of folding rule as thick as a door comes down on stone."""
    return mix((0, 0.80, thud(48.0 * size, 0.31, 1.4, 0.019, 1.0)), (0, 0.50, thud(88.0 * size, 0.15, 1.0, 0.013)),
               (0, 1.35, knock(0.32, np.array([127.0, 204.0, 312.0, 473.0, 702.0, 1080.0, 1650.0]) * size, [0.42, 0.55, 0.58, 0.46, 0.30, 0.17, 0.08],
                               [0.150, 0.130, 0.100, 0.072, 0.048, 0.031, 0.019], 0.0007, "foot", *key)),
               (0, 1.60, dab(0.024, ("foot", *key), ("bp", 980.0, 0.45), ("lp", 5200.0))))


@sound(-12)
def n_in_unfold():
    """Twenty wooden rules, one after the other, and with every one of them it is a little taller. Then it stands."""
    parts, a = [], 0.0
    for j in range(20):
        u = j / 19.0
        size = 0.72 + 0.75 * u + 0.10 * (j % 4 == 0)
        parts.append((a, 0.50 + 0.36 * u + 0.12 * (j % 4 == 0), _joint(size, 1.0, "unfold", j)))
        a += (0.150 - 0.104 * np.sin(np.pi * min(u * 1.18, 1.0)) ** 0.8) * (1.0, 0.88, 1.08, 0.96)[j % 4]
    grow = whoosh(a + 0.1, [(0, 260), (a * 0.7, 720), (a + 0.1, 380)], [(0, 0.15), (a * 0.6, 1.0), (a, 0.7), (a + 0.1, 0)], 0.7, "unfold")
    creak_ = zip_(a, [(0, 24), (a * 0.6, 52), (a, 30)], [(0, 900), (a, 420)], "unfold", sharp=2.6) * curve(time(secs(a)), (0, 0.3), (a * 0.7, 1.0), (a, 0.2))
    stand = mix((0, 1.0, _foot(1.0, "stand")), (0.058, 0.52, _foot(1.12, "stand 2")), (0.105, 0.36, _joint(1.5, 1.0, "stand")))
    return ring(mix(*parts, (0, 0.26, grow), (0, 0.28, creak_), (a + 0.02, 0.72, glue(stand, 1.3))), "box", 0.07, 0.12)


@sound(-11)
def n_in_step():
    """One leg, measured, noted and put down."""
    return ring(mix((0, 1.0, glue(_foot(0.94, "step"), 1.5)), (0.052, 0.26, _joint(1.42, 1.0, "step a")), (0.108, 0.20, _joint(1.22, 1.0, "step b")),
                    (0.171, 0.12, _joint(1.05, 1.0, "step c")),
                    (0.004, 0.55, crumple(0.16, [(0, 900), (0.05, 300), (0.16, 0)], "grit", lo=900.0, hi=4000.0))), "box", 0.09, 0.16)


@sound(-20, loop=True)
def n_in_scan():
    """The red line comes across the ground: a transformer, a little motor that turns a mirror, and a note that looks for you."""
    d = 1.6
    n = secs(d)
    k = np.arange(n) / n
    w = lambda f: round(f * d)                                               # whole turns only, so that it closes
    hum = sum(g * np.sin(TAU * w(f) * k + p) for f, g, p in ((98.0, 0.55, 0), (196.0, 0.62, 0.4), (294.0, 0.38, 1.1), (392.5, 0.30, 2.0), (588.0, 0.16, 0.6), (785.0, 0.09, 1.7)))
    seek = 0.5 - 0.5 * np.cos(TAU * k)                                       # there and back once
    ph = w(800.0) * k - 380.0 * d / TAU * np.sin(TAU * k)                    # from 420 Hz to 1180 and home again
    voice = np.sin(TAU * ph) + 0.36 * np.sin(2 * TAU * ph + 0.5) + 0.16 * np.sin(3 * TAU * ph)
    voice = voice * (0.62 + 0.38 * np.cos(TAU * w(27.5) * k)) * (0.50 + 0.50 * seek)
    mirror = sum(np.sin(TAU * w(f) * k + 2.0 * f) for f in (1960.0, 2637.0, 3520.0)) * (0.5 + 0.5 * np.cos(TAU * w(27.5) * k + 1.0)) ** 7      # tick, tick, tick
    air = circ(noise(n, "scan"), ("bp", 900.0, 0.8), ("lp", 2500.0)) * (0.35 + 0.65 * seek)
    return 0.42 * hum * (0.88 + 0.12 * np.cos(TAU * w(13.75) * k)) + 0.27 * voice + 0.055 * mirror + 0.09 * air


@sound(-14)
def n_in_beep():
    """The cash desk has read you. Beep. You are on offer."""
    d = 0.17
    n = secs(d)
    t = time(n)
    p = turn(np.full(n, float(hz(91))))
    tone = (np.sin(TAU * p) + 0.30 * np.sin(2 * TAU * p + 0.3) + 0.16 * np.sin(3 * TAU * p) + 0.05 * np.sin(5 * TAU * p)) * rise(t, 0.0018) * np.clip((0.135 - t) / 0.014, 0, 1)
    case = filt(tone, ("bp", 1568.0, 5.0)) * 0.4                              # it sits in a plastic box, and the box likes this note
    low = (np.sin(TAU * turn(np.full(n, 98.0))) + 0.5 * np.sin(TAU * turn(np.full(n, 196.0)))) * rise(t, 0.003) * fall(t, 0.22)
    return ring(mix((0, 0.62, tone + case), (0, 0.42, edges(low, 0.001, 0.02)), (0, 0.55, dab(0.005, "beep", ("bp", 2400.0, 0.7), ("lp", 7000.0))),
                    (0.137, 0.16, I.tick(0.8, 1, f=1500.0))), "box", 0.10, 0.08)


@sound(-14)
def n_in_tag():
    """Thwip. A price tag, fired by somebody who does this for a living."""
    d = 0.20
    n = secs(d)
    t = time(n)
    gun = mix((0, 0.8, knock(0.07, [790.0, 1310.0, 2070.0, 3150.0], [0.52, 0.46, 0.30, 0.15], [0.030, 0.024, 0.016, 0.011], 0.0003, "tag")),
              (0, 0.9, dab(0.008, "tag", ("bp", 1900.0, 0.5), ("lp", 7000.0))), (0, 0.50, thud(168.0, 0.045, 0.8, 0.008)))
    fly = whoosh(d, [(0, 1100), (0.055, 3000), (d, 1500)], [(0, 0.3), (0.035, 1.0), (0.09, 0.5), (d, 0)], 0.40, "tag", win=512) * flutter(n, 85.0 - 160.0 * t, 0.75, 1.5)
    chirp_ = np.sin(TAU * turn(980.0 * 2.0 ** (1.25 * np.sin(np.pi * np.clip(t / 0.12, 0, 1))))) * curve(t, (0, 0), (0.02, 1.0), (0.10, 0.3), (0.13, 0), (d, 0))
    return mix((0, 0.85, gun), (0.006, 0.95, fly), (0.006, 0.13, chirp_), (0.004, 0.6, crumple(0.09, [(0, 1700), (0.09, 0)], "tag")))


@sound(-12)
def n_in_hurt():
    """The eye cracks, the lamp behind it stutters, and forty joints lose count."""
    d = 0.50
    n = secs(d)
    t = time(n)
    f = np.array([1180.0, 1930.0, 2870.0, 4210.0, 5800.0])
    glass = mix((0, 1.0, knock(0.30, f, [0.40, 0.50, 0.40, 0.22, 0.09], [0.180, 0.150, 0.110, 0.070, 0.040], 0.00018, "eye")), (0, 0.9, dab(0.012, "eye", ("bp", 2500.0, 0.5), ("lp", 7500.0))),
                *[(a, g, knock(0.09, f[1:4] * k, [0.4, 0.3, 0.15], [0.060, 0.045, 0.030], 0.0002, "shard", i))
                  for i, (a, g, k) in enumerate(((0.055, 0.34, 1.12), (0.098, 0.26, 1.31), (0.171, 0.20, 1.22), (0.262, 0.12, 1.4)))])
    p = np.mod(turn(116.5 * (1.0 + 0.5 * np.exp(-t / 0.05))), 1.0)
    on = curve(t, (0, 1.0), (0.05, 0.9), (0.055, 0.1), (0.085, 0.1), (0.09, 0.9), (0.15, 0.7), (0.155, 0.05), (0.20, 0.05), (0.205, 0.6), (0.30, 0.3), (0.42, 0), (d, 0))
    buzz = filt((np.exp(-p * 6.0) - 0.16) * (0.65 + 0.35 * rng("buzz").standard_normal(n)), ("bp", 980.0, 0.6), ("lp", 4600.0), ("hp", 160.0)) * on
    bones = [(0.030 + 0.052 * j + 0.012 * (j % 2), 0.42 - 0.05 * j, _joint(0.95 + 0.12 * (j % 3), 1.0, "bones", j)) for j in range(6)]
    knock_ = mix((0, 0.9, thud(98.0, 0.13, 1.1)), (0, 0.8, knock(0.16, [214.0, 338.0, 529.0, 830.0], [0.6, 0.55, 0.4, 0.2], [0.080, 0.064, 0.046, 0.030], 0.0007, "hurt")))
    return ring(mix((0, 0.55, glass), (0, 1.1, buzz), (0, 0.75, knock_), *bones), "box", 0.06, 0.08)


@sound(-17, loop=True)
def n_in_alarm():
    """A small beacon with a big opinion: D, G, D, G, while the lamp goes round. As long as two beats of the song."""
    d = 2 * 60.0 / 112.0
    n = secs(d)
    k = np.arange(n) / n
    out = np.zeros(n)
    for j, m in enumerate((86, 79)):
        q = secs(d / 2)
        t = time(q)
        ph = turn(float(hz(m)) * (1.0 - 0.02 * np.exp(-t / 0.012)))
        y = np.sin(TAU * ph) + 0.46 * np.sin(2 * TAU * ph + 0.4) + 0.30 * np.sin(3 * TAU * ph + 1.0) + 0.12 * np.sin(4 * TAU * ph) + 0.07 * np.sin(5 * TAU * ph)
        y = y * rise(t, 0.010) * np.clip((d / 2 - 0.012 - t) / 0.035, 0, 1) * (0.80 + 0.20 * fall(t, 0.5))
        out[j * (n // 2):j * (n // 2) + q] += y[:n - j * (n // 2)][:q]
    horn_ = circ(np.tanh(out * 0.9), ("hp", 380.0), ("bp", 1150.0, 0.45), ("lp", 4200.0))      # a tin funnel
    lamp = 0.62 + 0.38 * np.cos(TAU * 2 * k - 0.9)                           # it looks past you twice a loop
    motor = circ(noise(n, "motor"), ("bp", 620.0, 1.2)) * (0.6 + 0.4 * np.cos(TAU * round(38 * d) * k)) ** 2
    return horn_ * lamp + 0.05 * motor


@sound(-16)
def n_in_print():
    """The receipt. Brrt, brt, brrrt: seven lines, all of them your fault, and then somebody tears it off."""
    r = rng("in print")
    parts, a = [], 0.0
    for j, long in enumerate((0.082, 0.046, 0.094, 0.060, 0.088, 0.034, 0.076)):
        n = secs(long)
        p = np.mod(turn(np.full(n, 196.0 * (1.0 + 0.03 * (j % 2)))), 1.0)
        word = 0.45 + 0.55 * np.repeat(r.random(n // 551 + 2) > 0.28, 551)[:n]                              # letters and gaps
        head = filt((np.exp(-p * 8.0) - 0.12) * (0.6 + 0.4 * r.standard_normal(n)) * word, ("bp", 1500.0, 0.55), ("lp", 4600.0))
        parts += [(a, 1.25, edges(head, 0.0008, 0.004)), (a, 0.30, I.tap(0.6, j, f=352.0)), (a + long + 0.006, 0.62, I.tick(0.9, j, f=1320.0)),
                  (a + long + 0.006, 0.42, I.tap(0.7, j, f=296.0))]
        a += long + 0.036
    slip = crumple(a, [(0, 60), (a, 260)], "receipt", hi=5000.0)
    tear = mix((0, 0.9, _tear(0.13, 260.0, 520.0, "receipt") * curve(time(secs(0.13)), (0, 0.6), (0.10, 1.0), (0.13, 0))),
               (0.125, 0.55, dab(0.012, "receipt", ("bp", 2000.0, 0.5), ("lp", 7000.0))), (0.13, 0.50, flap(80, 0.9)))
    return ring(mix(*parts, (0, 0.35, slip), (a + 0.05, 0.75, filt(tear, ("lp", 5200.0, 0.6)))), "box", 0.05, 0.05)


@sound(-11.5)
def n_in_fold():
    """It gives in, leg by leg, and every leg takes a little of its voice along. Then the eye arrives."""
    parts = []
    for leg, at in enumerate((0.0, 0.40, 0.76, 1.07)):
        for j in range(5):
            size = (0.86 + 0.13 * leg) * (1.0 + 0.10 * j)
            parts.append((at + 0.052 * j * (1.0 - 0.05 * j), 0.78 - 0.07 * j + 0.05 * leg, _joint(size, 1.0, "fold", leg, j)))
        parts.append((at + 0.235, 0.26 + 0.06 * leg, _foot(1.45 - 0.09 * leg, "fold", leg)))
    d = 1.55
    sink = zip_(d, [(0, 62), (d, 21)], [(0, 980), (d, 330)], "fold", sharp=2.6) * curve(time(secs(d)), (0, 0.5), (0.7, 1.0), (d, 0.3))
    air = whoosh(d, [(0, 720), (d, 240)], [(0, 0.2), (1.1, 1.0), (d, 0)], 0.7, "fold")
    head = mix((0, 1.1, glue(_foot(0.86, "head"), 1.5)),
               (0, 0.34, knock(0.30, [1040.0, 1720.0, 2610.0, 3900.0], [0.45, 0.45, 0.30, 0.14], [0.170, 0.140, 0.095, 0.055], 0.0003, "head")),
               (0.120, 0.34, _joint(1.3, 1.0, "head")), (0.120, 0.22, _foot(1.2, "head 2")), (0.205, 0.16, _joint(1.1, 1.0, "head 3")))
    return ring(mix(*parts, (0, 0.34, sink), (0, 0.26, air), (1.50, 1.02, head)), "box", 0.08, 0.16)


# --- the place --------------------------------------------------------------------------------------------------------------

def _groan(d, rate, tone, *key, heavy=1.0):
    """Wood that is bent: it sticks and slips, and every slip rings the whole beam. rate in slips a second, tone in Hz."""
    r = rng("groan", *key)
    y = np.zeros(secs(d) + secs(0.16 * heavy))
    at = 0.0
    while at < d - 0.01:
        gap = 1.0 / float(np.interp(at, *zip(*rate))) * r.lognormal(0, 0.20)
        f = float(np.interp(at, *zip(*tone))) * r.normal(1.0, 0.010)
        c = modes(secs(0.15 * heavy), f * np.array([0.5, 1.0, 1.47, 2.31, 3.42, 4.9]), [0.55, 1.0, 0.72, 0.44, 0.22, 0.10],
                  np.array([0.110, 0.090, 0.062, 0.040, 0.024, 0.015]) * heavy, r.uniform(0, 1.2, 6)) * r.uniform(0.55, 1.0) * min((gap * 24.0) ** 0.5, 1.2)
        c *= rise(time(len(c)), 0.0011)
        i = secs(at)
        y[i:i + len(c)] += c[:len(y) - i]
        at += gap
    return edges(y, 0.002, 0.05)


@sound(-12)
def n_gate():
    """STAMP HERE, and somebody did. Six metres of tin roll themselves up and bump their head."""
    r = rng("n gate")
    lock = mix((0, 0.9, knock(0.20, [228.0, 371.0, 604.0, 985.0, 1590.0, 2510.0], [0.50, 0.58, 0.48, 0.34, 0.20, 0.10],
                              [0.100, 0.085, 0.064, 0.045, 0.030, 0.019], 0.0004, "lock")),
               (0, 0.9, dab(0.012, "lock", ("bp", 1700.0, 0.5), ("lp", 6500.0))), (0, 0.62, thud(92.0, 0.11, 0.9)))
    parts, a = [(0, 0.80, lock)], 0.15
    for j in range(25):
        k = 0.60 * 1.017 ** j
        v = (0.62 + 0.38 * r.random()) * min(0.55 + 0.05 * j, 1.0)
        parts += [(a, 1.25 * v, I.can(0.8, j, tone=k)), (a, 0.75 * v, I.tap(0.75, j, f=226.0 * 1.020 ** j)), (a, 0.95 * v, dab(0.012, ("n slat", j), ("bp", 1650.0, 0.6), ("lp", 5500.0)))]
        a += 0.078 * 0.972 ** j
    drum = whoosh(a, [(0, 150), (a, 260)], [(0, 0), (0.18, 0.7), (a * 0.8, 1.0), (a, 0.2)], 0.6, "n gate") * (0.72 + 0.28 * np.sin(TAU * turn(np.linspace(11.0, 18.0, secs(a)))))
    axle = _groan(a - 0.2, [(0, 26), (a, 44)], [(0, 610), (a * 0.5, 720), (a, 660)], "axle")
    bump = mix((0, 0.50, thud(80.0, 0.16, 1.0)), (0, 1.6, I.can(1.0, 3, tone=0.62)), (0, 0.55, table(0.24, 0.8, "n gate")),
               (0, 0.8, dab(0.014, "n bump", ("bp", 1200.0, 0.5), ("lp", 5000.0))), (0.062, 0.36, I.can(0.8, 4, tone=0.56)), (0.115, 0.20, I.can(0.8, 5, tone=0.60)))
    return ring(mix(*parts, (0, 0.36, drum), (0.18, 0.10, axle), (a + 0.01, 1.0, bump)), "room", 0.09, 0.22)


@sound(-15)
def n_door():
    """Number 41. It has not been oiled since the invitations went out."""
    latch = mix((0, 0.9, knock(0.10, [390.0, 655.0, 1120.0, 1930.0, 2900.0], [0.50, 0.52, 0.38, 0.22, 0.10], [0.044, 0.036, 0.026, 0.018, 0.012], 0.0004, "n latch")),
                (0, 0.6, dab(0.007, "n latch", ("bp", 1900.0, 0.6), ("lp", 6000.0))))
    creak_ = _groan(0.62, [(0, 105), (0.16, 74), (0.40, 47), (0.62, 88)], [(0, 520), (0.18, 690), (0.42, 575), (0.62, 760)], "n door") * curve(
        time(secs(0.62) + secs(0.16)), (0, 0.35), (0.12, 1.0), (0.45, 0.8), (0.62, 0.5), (0.78, 0))
    stop = mix((0, 0.8, knock(0.20, [131.0, 208.0, 327.0, 512.0, 800.0], [0.50, 0.60, 0.50, 0.32, 0.16], [0.110, 0.090, 0.066, 0.045, 0.030], 0.0011, "n door")),
               (0, 0.5, dab(0.014, "n door", ("bp", 900.0, 0.5), ("lp", 3500.0))))
    return ring(mix((0, 0.85, latch), (0.052, 0.55, I.tap(0.8, 2, f=300.0)), (0.10, 0.31, creak_), (0.74, 0.95, stop)), "room", 0.10, 0.2)


SLAM = 2.05                                                                   # seconds: when the sign has arrived


@sound(-8.5)
def n_sign():
    """One rope too few. Thirty metres of sign lean out over the street, think about it, and arrive. SLAM says when."""
    snap_ = mix((0, 1.0, dab(0.016, "rope", ("bp", 1700.0, 0.45), ("lp", 7500.0))),
                (0, 0.75, knock(0.12, [335.0, 560.0, 910.0, 1480.0], [0.6, 0.5, 0.35, 0.2], [0.050, 0.040, 0.028, 0.018], 0.0004, "rope")),
                (0, 0.55, _band_snap(82.4, 0.42, 0.9, "rope", 0.07)),
                (0, 0.7, _tear(0.10, 160.0, 420.0, "rope") * np.linspace(1.0, 0.0, secs(0.10))))
    splits = mix(*[(a, v, mix((0, 0.8, knock(0.14, np.array([188.0, 297.0, 466.0, 735.0, 1180.0]) * k, [0.55, 0.6, 0.45, 0.28, 0.14],
                                             [0.080, 0.064, 0.046, 0.030, 0.019], 0.0004, "split", j)),
                              (0, 1.0, dab(0.010, ("split", j), ("bp", 1900.0, 0.5), ("lp", 6500.0)))))
                   for j, (a, v, k) in enumerate(((0.21, 0.50, 1.25), (0.44, 0.40, 1.05), (0.52, 0.55, 1.4), (0.98, 0.45, 0.9), (1.36, 0.60, 1.1), (1.62, 0.55, 0.8)))])
    lean = _groan(1.92, [(0, 30), (0.5, 17), (1.1, 13), (1.6, 23), (1.92, 40)], [(0, 236), (0.5, 205), (1.1, 158), (1.92, 104)], "lean", heavy=1.7)
    lean = lean * curve(time(len(lean)), (0, 0.25), (0.35, 0.75), (1.2, 1.0), (1.92, 0.55), (2.2, 0))
    high = _groan(1.85, [(0, 36), (0.7, 24), (1.85, 52)], [(0, 640), (0.7, 520), (1.3, 455), (1.85, 610)], "lean high")
    fall_ = whoosh(SLAM + 0.02, [(0, 160), (1.0, 260), (1.7, 520), (SLAM, 980)], [(0, 0), (0.6, 0.10), (1.3, 0.38), (1.8, 0.80), (SLAM - 0.03, 1.15), (SLAM + 0.02, 0)], 0.75, "sign")
    flap_ = whoosh(SLAM, [(0, 900), (SLAM, 2300)], [(0, 0), (1.2, 0.25), (SLAM - 0.05, 1.0), (SLAM, 0)], 0.6, "sign cloth") * flutter(secs(SLAM), 9.0 + 9.0 * time(secs(SLAM)), 0.7)
    slam = mix((0, 1.55, thud(39.0, 0.62, 1.9, 0.032, 1.0)), (0, 1.10, thud(74.0, 0.28, 1.4, 0.018)),
               (0, 1.45, dab(0.24, "slam", ("lp", 1700.0, 0.6), ("peak", 360.0, 0.8, 5.0), t60=0.21)), (0, 1.35, dab(0.030, "slam edge", ("bp", 1200.0, 0.45), ("lp", 5500.0))),
               (0, 1.15, knock(0.50, [88.0, 139.0, 214.0, 331.0, 497.0, 742.0, 1120.0, 1690.0], [0.40, 0.50, 0.56, 0.50, 0.38, 0.25, 0.14, 0.07],
                               [0.240, 0.210, 0.170, 0.125, 0.085, 0.056, 0.036, 0.023], 0.0008, "slam")),
               (0.004, 0.9, filt(crumple(0.42, [(0, 2600), (0.07, 1000), (0.42, 0)], "slam", lo=400.0, hi=3200.0, heavy=1.1, long=2.2), ("lp", 4200.0))))
    r = rng("boards")
    boards = []
    for j in range(12):                                                       # every board bounces for itself
        k, at = r.uniform(0.75, 1.5), 0.10 + 0.040 * j + r.uniform(0, 0.03)
        for a, v in hops(at, r.uniform(0.10, 0.17), 0.68, 4, v=r.uniform(0.5, 1.0) * (1.0 - 0.045 * j), softer=0.62):
            boards.append((a, 0.62 * v, mix((0, 1.0, knock(0.13, np.array([196.0, 318.0, 503.0, 790.0, 1240.0]) * k, [0.50, 0.58, 0.44, 0.26, 0.13],
                                                           [0.075, 0.060, 0.042, 0.028, 0.018], 0.0005, "boards", j, int(a * 1e4))),
                                            (0, 0.6, dab(0.009, ("boards", j, int(a * 1e4)), ("bp", 1700.0, 0.5), ("lp", 6000.0))))))
    dust = whoosh(0.95, [(0, 1500), (0.95, 700)], [(0, 0.2), (0.12, 1.0), (0.4, 0.4), (0.95, 0)], 0.8, "dust")
    far = filt(slam, ("lp", 900.0, 0.6), ("hp", 90.0))
    down = mix((0, 1.0, glue(slam, 1.6)), *boards, (0.05, 0.34, dust), (0.19, 0.20, far), (0.33, 0.12, far))
    return ring(mix((0, 1.25, snap_), (0, 0.62, splits), (0.10, 0.80, lean), (0.14, 0.25, high), (0, 1.05, fall_), (0, 0.34, flap_), (SLAM, 1.0, down)), "room", 0.10, 0.2)[:secs(3.25)]


@sound(-17, loop=True)
def n_slide():
    """A long tin slide and the seat of one's trousers. Every plate has a joint."""
    d = 1.75
    n = secs(d)
    k = np.arange(n) / n
    rub = circ(noise(n, "n slide"), ("bp", 820.0, 0.5), ("lp", 4200.0, 0.6)) * (1.0 + 0.22 * slow(n, 5.0, "n slide", parts=6))
    low = circ(noise(n, "n slide low"), ("bp", 150.0, 0.8)) * (1.0 + 0.25 * slow(n, 3.0, "n slide 2", parts=5))
    tin = circ(noise(n, "n slide tin"), ("peak", 418.0, 14.0, 24.0), ("peak", 667.0, 16.0, 24.0), ("peak", 1132.0, 18.0, 22.0), ("peak", 1890.0, 18.0, 18.0),
               ("bp", 900.0, 0.4)) * (1.0 + 0.30 * slow(n, 7.0, "n slide 3", parts=6))
    air = circ(noise(n, "n slide air"), ("bp", 2300.0, 0.6), ("lp", 6500.0))
    r = rng("n joints")
    joints = []
    for j in range(7):
        at, v, q = j * d / 7.0 + r.normal(0, 0.004), r.uniform(0.8, 1.1), r.uniform(0.94, 1.06)
        for late, g in ((0.0, 1.0), (0.047, 0.62)):                         # front and back
            joints += [(at + late, 0.55 * g * v, knock(0.10, np.array([211.0, 352.0, 566.0, 930.0, 1500.0]) * q, [0.55, 0.55, 0.42, 0.24, 0.12],
                                                       [0.060, 0.050, 0.036, 0.024, 0.015], 0.0006, "n joint", j, late)),
                       (at + late, 0.30 * g * v, dab(0.008, ("n joint", j, late), ("bp", 1500.0, 0.6), ("lp", 5000.0)))]
    return _round(d, joints, (0.42, rub), (0.62, low), (0.085, tin), (0.10, air * (0.8 + 0.2 * np.cos(TAU * 2 * k))))


@sound(-13)
def n_lorry():
    """The night post drives past, in a hurry, with something loose in the back."""
    d = 2.6
    n = secs(d)
    t = time(n)
    x = (t - 1.18) * 3.4                                                     # how far along the street, in widths of the pavement
    near = 1.0 / np.sqrt(1.0 + x * x)
    shift = 1.0 - 0.115 * x * near                                           # it comes higher than it goes
    env = near ** 1.25 * np.clip(t / 0.25, 0, 1) * np.clip((d - t) / 0.55, 0, 1)
    r = rng("n lorry")
    p = turn(73.4 * shift * (1.0 + 0.012 * filt(r.standard_normal(n), ("lp", 9.0, 0.7)) * 20.0))
    motor = sum(np.sin(TAU * k * p + 0.8 * k * k) * g for k, g in ((0.5, 0.55), (1, 1.0), (1.5, 0.45), (2, 0.72), (3, 0.42), (4, 0.30), (5, 0.20), (6, 0.15), (8, 0.09)))
    chug = 0.62 + 0.38 * np.cos(TAU * p * 0.5) ** 3
    motor = hot(motor * chug * 0.5, 1.5, 0.12)
    tyres = whoosh(d, [(0, 620), (0.95, 760), (1.35, 560), (d, 480)], [(0, 1), (d, 1)], 0.75, "n tyres") * (0.82 + 0.18 * np.cos(TAU * turn(21.0 * shift)))
    wake = whoosh(d, [(0, 1500), (1.1, 1900), (1.5, 950), (d, 600)], [(0, 0), (0.8, 0.12), (1.16, 1.0), (1.40, 0.62), (1.9, 0.2), (d, 0)], 0.7, "n wake")
    loose = [(a, float(np.interp(a, t, env)) * v, mix((0, 0.8, I.can(0.7, j, tone=0.55 * float(np.interp(a, t, shift)))), (0, 0.7, _box(0.9, "loose", j, lid=0.6))))
             for j, (a, v) in enumerate(((0.42, 0.7), (0.80, 0.8), (1.10, 1.0), (1.19, 0.75), (1.62, 0.7), (2.02, 0.6)))]
    return edges(mix((0, 0.62, motor * env), (0, 0.80, tyres * env), (0, 0.42, wake), (0, 0.55, mix(*loose)))[:n], 0.01, 0.12)


@sound(-13)
def n_honk():
    """A tin horn with a rubber ball, on a lorry with eyes. D and G, and not angry at all."""
    d = 0.46
    n = secs(d)
    t = time(n)
    y = np.zeros(n)
    for m, g, c in ((62, 1.0, -5.0), (62, 0.6, 6.0), (67, 0.9, 4.0), (67, 0.55, -7.0)):
        f = float(hz(m)) * 2.0 ** (c / 1200.0) * (1.0 - 0.10 * np.exp(-t / 0.018) - 0.05 * np.clip((t - 0.34) / 0.12, 0, 1))
        p = turn(f)
        y += g * sum(np.sin(TAU * k * p + 0.5 * k) * k ** -0.45 * (0.25 + np.exp(-((k * f.mean() - 950.0) / 520.0) ** 2) + 0.55 * np.exp(-((k * f.mean() - 2050.0) / 600.0) ** 2)) for k in range(1, 14))
    y = y * rise(t, 0.012) * (0.86 + 0.14 * fall(t, 0.3)) * np.clip((d - t) / 0.13, 0, 1) ** 1.2
    puff_ = whoosh(d, [(0, 900), (d, 500)], [(0, 1.0), (0.05, 0.5), (0.30, 0.3), (d, 0)], 0.7, "honk")
    return ring(mix((0, 0.15, hot(y, 0.5, 0.15)), (0, 0.16, puff_), (0, 0.35, I.pok(0.8, 1, m=55.0))), "room", 0.10, 0.2)


@sound(-22, loop=True)
def n_belt():
    """The conveyor: a rubber mat, two dozen rollers, and one of them wants oil. Once round is one bar of the song."""
    d = 4 * 60.0 / 112.0
    n = secs(d)
    k = np.arange(n) / n
    w = lambda f: round(f * d)
    hum = np.sin(TAU * w(98.0) * k) + 0.6 * np.sin(TAU * w(196.0) * k + 1.0) + 0.35 * np.sin(TAU * w(294.0) * k + 0.3) + 0.5 * np.sin(TAU * w(49.0) * k)
    mat = circ(noise(n, "mat"), ("bp", 540.0, 0.6), ("lp", 2600.0)) * (1.0 + 0.30 * np.cos(TAU * w(9.2) * k) + 0.18 * slow(n, 2.0, "mat", parts=5))
    r = rng("rollers")
    parts = []
    for j in range(37):
        v = r.uniform(0.35, 1.0)
        parts += [(j * d / 37.0 + r.normal(0, 0.006), 0.30 * v, knock(0.06, np.array([318.0, 540.0, 905.0, 1480.0]) * r.uniform(0.85, 1.2), [0.5, 0.5, 0.35, 0.18],
                                                                      [0.034, 0.028, 0.020, 0.013], 0.0007, "roller", j))]
    for j, at in enumerate((0.30, 1.30)):
        parts.append((at, 0.045, _groan(0.16, [(0, 60), (0.16, 95)], [(0, 1050), (0.16, 1290)], "oil", j)))
    for late, g in ((0.0, 1.0), (0.085, 0.7)):                               # the seam
        parts.append((0.86 + late, 0.42 * g, _cone(250.0, 1.0, "seam", late)))
    return _round(d, parts, (0.13, hum), (0.50, mat))


@sound(-11.5)
def n_press():
    """The stamper comes down on the beat: the hit is at the very beginning, so that it can."""
    hit_ = mix((0, 0.80, thud(54.0, 0.23, 1.6, 0.017, 1.4)), (0, 0.52, thud(94.0, 0.12, 1.0, 0.012)),
               (0, 1.55, knock(0.30, [176.0, 283.0, 447.0, 698.0, 1090.0, 1720.0, 2650.0], [0.42, 0.52, 0.52, 0.42, 0.28, 0.17, 0.08],
                               [0.120, 0.105, 0.085, 0.066, 0.048, 0.034, 0.022], 0.0005, "press")),
               (0, 2.1, dab(0.022, "n press", ("bp", 1150.0, 0.45), ("lp", 5600.0))), (0.004, 0.5, _wet(0.08, "n press", 380.0, 1400.0, 220.0)))
    d = 0.42
    hiss = whoosh(d, [(0, 3300), (0.10, 2700), (d, 1700)], [(0, 0), (0.012, 1.0), (0.10, 0.55), (0.26, 0.16), (d, 0)], 0.6, "n press")
    up = mix((0, 0.7, knock(0.12, [402.0, 668.0, 1085.0, 1720.0], [0.50, 0.45, 0.30, 0.15], [0.050, 0.040, 0.028, 0.018], 0.0005, "press up")), (0, 0.45, thud(150.0, 0.05, 0.5)),
             (0, 0.4, dab(0.008, "press up", ("bp", 1700.0, 0.6), ("lp", 5500.0))))
    return ring(mix((0, 1.0, glue(hit_, 1.5)), (0.085, 0.32, hiss), (0.40, 0.36, up)), "room", 0.10, 0.22)


@sound(-18)
def n_steam():
    """Pfff. Somebody is cooking."""
    d = 0.95
    n = secs(d)
    puff_ = whoosh(d, [(0, 1700), (0.06, 3100), (0.35, 2300), (d, 1500)], [(0, 0.35), (0.028, 1.0), (0.12, 0.72), (0.40, 0.30), (d, 0)], 0.62,
                   "n steam") * (1.0 + 0.22 * filt(rng("n steam").standard_normal(n), ("lp", 34.0, 0.7)) * 13.0)
    low = whoosh(d, [(0, 480), (d, 300)], [(0, 0.8), (0.04, 1.0), (0.25, 0.3), (d, 0)], 0.6, "n steam low")
    lid = [(0.03 + a, 0.30 * v, I.can(0.5, j, tone=1.05 + 0.05 * j)) for j, (a, v) in enumerate(hops(0, 0.072, 0.80, 6, softer=0.70))]
    return mix((0, 0.80, puff_), (0, 0.42, low), (0, 0.35, dab(0.010, "n steam", ("bp", 1300.0, 0.6), ("lp", 5000.0))), *lid)


@sound(-17, loop=True)
def n_letters():
    """Thousands of letters in the air, and all of them know the way."""
    d = 2.5
    n = secs(d)
    r = rng("n letters")
    parts = []
    for j in range(350):
        parts.append((r.uniform(0, d), min(r.lognormal(-1.55, 0.55), 0.8), filt(flap(200 + j, float(np.exp(r.uniform(np.log(0.60), np.log(1.6))))), ("hp", 240.0))))
    whirl = circ(noise(n, "whirl"), ("bp", 900.0, 0.55), ("lp", 4200.0, 0.6)) * (1.0 + 0.30 * slow(n, 1.2, "whirl", parts=6)) * (
        1.0 + 0.16 * np.sin(TAU * round(15.0 * d) * np.arange(n) / n + 2.0 * slow(n, 1.0, "whirl 2")))
    low = circ(noise(n, "whirl low"), ("bp", 210.0, 0.7)) * (1.0 + 0.30 * slow(n, 0.9, "whirl 3", parts=5))
    bits = crumple(d, 420.0, "n letters", lo=1300.0, hi=6500.0, heavy=0.6)
    return _round(d, parts, (0.30, whirl), (0.30, low), (0.42, np.roll(bits, 700)))


@sound(-11.5)
def n_tube():
    """The big switch, and forty metres of glass draw breath. It begins as a draught under a door, grows into a storm, and where
    it cannot grow any more it turns out to be a chord: G, D, A, and all the space above."""
    d = 6.0
    n = secs(d)
    t = time(n)
    on = 3.55                                                                # here the storm finds its notes
    u = np.clip(t / on, 0, 1)
    switch = mix((0, 0.9, I.can(0.8, 4, tone=0.50)), (0, 1.0, thud(66.0, 0.24, 1.2)), (0, 0.8, table(0.3, 1.1, "n tube")),
                 (0, 0.8, dab(0.014, "n tube", ("bp", 1900.0, 0.5), ("lp", 7000.0))), (0.055, 0.5, I.tick(0.9, 3, f=1350.0)), (0.10, 0.5, thud(98.0, 0.12, 0.6)))
    swell = curve(t, (0, 0.05), (0.4, 0.13), (1.6, 0.34), (2.8, 0.72), (on, 1.0), (4.0, 0.62), (4.9, 0.26), (d, 0))
    roar = whoosh(d, [(0, 130), (1.4, 260), (2.6, 560), (on, 1050), (4.2, 800), (d, 520)], [(0, 1), (d, 1)], 0.85,
                  "n tube") * (1.0 + 0.16 * filt(rng("n tube").standard_normal(n), ("lp", 13.0, 0.7)) * 21.0)
    deep = whoosh(d, [(0, 62), (on, 98), (d, 98)], [(0, 1), (d, 1)], 0.42, "n tube deep", win=2048)
    x = rng("n tube air").standard_normal(n)
    pipe = np.zeros(n)                                                       # the glass sings along: noise in a pipe that gets shorter
    for g, a in ((1.0, 1.0), (2.0, 0.85), (3.0, 0.70), (4.0, 0.52), (6.0, 0.34)):
        pipe += sweep(x, "bp", 98.0 * g * 2.0 ** (-1.35 * (1.0 - u) ** 1.35), 24.0) * a * np.sqrt(g)
    letters_ = [(float(a), 0.42 * float(np.interp(a, (0.8, on, 5.6), (0.15, 1.0, 0.1))), flap(500 + j, 0.7 + 0.8 * float(rng("up", j).random())))
                for j, a in enumerate(np.sort(0.9 + 4.6 * rng("ups").random(120) ** 0.75))]
    tune = []
    for j, (m, g) in enumerate(((43, 0.9), (50, 0.9), (55, 0.8), (62, 0.8), (67, 0.75), (69, 0.62), (74, 0.7), (81, 0.42))):
        late = on - 0.35 + 0.045 * j
        tune += [(late, 0.62 * g, note(I.choir, m, 0.85, 1.35, j, attack=0.42, release=1.4, aah=0.9)),
                 (late, 0.50 * g, note(I.organ, m, 0.7, 2.6, j) * curve(time(secs(2.67)), (0, 0), (0.4, 1), (1.0, 0.8), (2.67, 0)))]
    fade = lambda x: x * curve(time(len(x)), (0, 1), (0.9, 0.9), (2.4, 0))
    horns = mix(*[(on - 0.02, g, fade(sung(I.brass, [(0.0, 2.3, m, 0.86)], ("n tube", m), bright=0.95))) for m, g in ((43, 0.8), (50, 0.7), (55, 0.7), (62, 0.8), (67, 0.7))])
    stars = mix(*[(on + 0.06 + 0.085 * j, 0.7 - 0.05 * j, mix((0, 1.0, note(I.glass, m, 0.75, 1.2, j)), (0, 0.6, note(I.celesta, m, 0.7, 1.2, j))))
                  for j, m in enumerate((79, 81, 86, 91, 93, 98, 103))])
    boom = mix((0, 1.0, thud(49.0, 0.70, 1.0, 0.05)), (0, 0.42, I.crash(0.9, 2, length=2.0)))
    y = mix((0, 0.62, switch), (0, 0.85, roar * swell), (0, 0.90, deep * swell), (0, 0.24, pipe * swell), (0, 0.55, mix(*letters_)), (0, 0.55, mix(*tune)), (0, 0.42, horns),
            (0, 0.55, stars), (on, 0.62, boom))
    return ring(hot(y * 0.8, 1.1, 0.05), "hall", 0.20, 0.8)[:secs(6.1)]


def _wide(x, name, level, n):
    """A loop in a room that goes on for ever. Stereo."""
    return np.stack([x, x]) * 0.7071 + reverb(x, name) * level


def _tide(n, rate, deep, *key):
    """Something a long way off comes and goes, and never quite goes."""
    return db(deep * slow(n, rate, "tide", *key, parts=4))


@sound(-27, loop=True)
def n_dock():
    """A yard at night. The city is a long way off and turns over in its sleep, and above the gate there is a tube that nearly works."""
    d = 8.0
    n = secs(d)
    k = np.arange(n) / n
    w = lambda f: round(f * d)
    out = np.zeros((2, n))
    for c in range(2):
        far = circ(noise(n, "dock far", c), ("hp", 60.0), ("lp", 300.0, 0.6), ("peak", 118.0, 0.8, 4.0)) * _tide(n, 0.30, 8.0, "dock far", c)
        road = circ(noise(n, "dock road", c), ("bp", 620.0, 0.7), ("lp", 1500.0)) * _tide(n, 0.22, 11.0, "dock road", c)             # one car, maybe two
        air = circ(noise(n, "dock air", c), ("bp", 1300.0, 0.4), ("lp", 3800.0, 0.6)) * _tide(n, 0.45, 5.0, "dock air", c)
        out[c] = 0.80 * far + 0.17 * road + 0.050 * air
    works = np.ones(n)
    for at, times in ((2.10, (0.0, 0.05, 0.11, 0.14, 0.27, 0.31)), (5.35, (0.0, 0.03, 0.09, 0.16))):                                    # off, on, off, on
        for j in range(0, len(times), 2):
            works[secs(at + times[j]):secs(at + times[j + 1])] = 0.10
    smooth = np.hanning(secs(0.004))
    works = np.convolve(np.concatenate([works[-200:], works, works[:200]]), smooth / smooth.sum(), "same")[200:-200]
    hum = sum(g * np.sin(TAU * w(f) * k + p) for f, g, p in ((98.0, 0.40, 0.0), (196.0, 1.0, 0.4), (294.0, 0.34, 1.0), (392.0, 0.52, 2.0), (588.0, 0.38, 0.6), (784.0, 0.28, 1.3),
                                                             (1176.0, 0.20, 0.2), (1568.0, 0.14, 0.9), (2156.0, 0.08, 2.1)))
    hum = np.tanh(hum * 1.4) * works * (0.86 + 0.09 * slow(n, 3.0, "tube", parts=6) + 0.05 * slow(n, 11.0, "tube 2", parts=6))
    r = rng("dock spit")
    spit = [(2.10 + r.uniform(0, 0.32) if j < 8 else 5.35 + r.uniform(0, 0.18) if j < 13 else r.uniform(0, d), min(r.lognormal(-1.3, 0.6), 0.9),
             dab(0.006, ("spit", j), ("bp", float(r.uniform(1500, 3600)), 1.0), ("lp", 5000.0))) for j in range(26)]
    tube_ = 0.100 * hum + 0.22 * _round(d, spit)
    return out + np.stack([0.50 * tube_, 1.0 * tube_])


@sound(-22.5, loop=True)
def n_hall():
    """A cathedral of post: belts, wheels, stampers, and far too much air. Sixteen beats of the song long: the big ones come down
    with every bar, if somebody starts it together with the song. The small ones have never cared."""
    d = 16 * 60.0 / 112.0
    n = secs(d)
    k = np.arange(n) / n
    w = lambda f: round(f * d)
    r = rng("hall")
    parts = []
    for bar in range(4):
        at = bar * d / 4.0
        parts += [(at, 0.75, thud(72.0, 0.22, 0.9)),
                  (at, 0.50, knock(0.26, np.array([197.0, 322.0, 510.0, 790.0]), [0.6, 0.5, 0.35, 0.18], [0.120, 0.090, 0.064, 0.042], 0.0008, "hall", bar)),
                  (at + 0.13, 0.13, whoosh(0.34, [(0, 2300), (0.34, 1500)], [(0, 1), (0.34, 0)], 0.6, "hall", bar)),
                  (at + d / 8.0, 0.40, knock(0.20, np.array([262.0, 431.0, 690.0, 1090.0]), [0.6, 0.55, 0.38, 0.2], [0.085, 0.066, 0.046, 0.030], 0.0007, "hall up", bar))]
    for count, f, v in ((7, 190.0, 0.62), (11, 312.0, 0.55), (18, 480.0, 0.42), (29, 760.0, 0.30)):       # nobody here shares a beat with anybody
        first = r.uniform(0, d)
        for j in range(count):
            parts.append((first + j * d / count + r.normal(0, 0.010), 0.42 * v * r.uniform(0.7, 1.15),
                          knock(0.12, np.array([1.0, 1.63, 2.6, 4.1]) * f, [0.6, 0.55, 0.35, 0.18], [0.070, 0.055, 0.038, 0.024], 0.0006, "hall", count, j)))
    works = filt(np.asarray(_round(d, parts)), ("lp", 3400.0, 0.6))
    wheels = circ(noise(n, "hall wheels"), ("bp", 420.0, 0.7), ("lp", 1500.0)) * (1.0 + 0.45 * np.cos(TAU * w(7.47) * k)) * _tide(n, 0.5, 4.0, "hall")
    hum = sum(g * np.sin(TAU * w(f) * k + p) for f, g, p in ((49.0, 0.7, 0), (98.0, 1.0, 1.0), (147.0, 0.5, 2.0), (196.0, 0.4, 0.5), (293.6, 0.16, 0.2)))
    out = _wide(1.0 * works + 0.15 * wheels, "hall", 0.80, n)
    room_ = np.stack([circ(noise(n, "hall room", c), ("hp", 70.0), ("lp", 380.0, 0.6)) * _tide(n, 0.3, 4.0, "hall room", c) for c in range(2)])
    return out + 0.15 * room_ + 0.022 * hum


@sound(-25, loop=True)
def n_city():
    """Over the roofs. The wind goes round chimneys of card and hums to itself, and so far down that it is almost music: horns."""
    d = 8.0
    n = secs(d)
    out = np.zeros((2, n))
    for c in range(2):
        gusts = _tide(n, 0.30, 8.0, "roofs", c)
        wind_ = circ(noise(n, "roofs", c), ("hp", 130.0), ("lp", 900.0, 0.6), ("peak", 400.0, 0.9, 5.0)) * gusts
        top = circ(noise(n, "roofs top", c), ("bp", 1900.0, 0.6), ("lp", 4600.0)) * gusts ** 1.7
        far = circ(noise(n, "roofs far", c), ("hp", 60.0), ("lp", 220.0, 0.6)) * _tide(n, 0.25, 3.0, "roofs far", c)
        sing = circ(noise(n, "roofs sing", c), ("bp", (587.0, 784.0)[c], 24.0)) * np.clip(gusts - 0.8, 0.0, 2.0)
        out[c] = 0.50 * wind_ + 0.075 * top + 0.42 * far + 1.5 * sing
    horns = []
    for at, m, long, g in ((1.3, 55, 0.34, 1.0), (1.75, 55, 0.60, 1.0), (4.4, 62, 0.42, 0.75), (6.2, 50, 0.85, 1.0)):
        q = secs(long + 0.12)
        t = time(q)
        ph = turn(float(hz(m)) * (1.0 - 0.02 * np.exp(-t / 0.05)))
        horns.append((at, g, sum(np.sin(TAU * i * ph + 0.6 * i) * i ** -0.9 for i in range(1, 8)) * rise(t, 0.05) * np.clip((long + 0.12 - t) / 0.12, 0, 1)))
    horns = circ(_round(d, horns), ("lp", 900.0, 0.7), ("hp", 150.0))
    out = out + 0.105 * reverb(horns, "sky") * np.array([[1.0], [0.7]])
    return out.mean(axis=0) + 0.65 * (out - out.mean(axis=0))                # wide enough to stand in


# --- you --------------------------------------------------------------------------------------------------------------------

@takes(-24, "abcd")
def n_step(j):
    """A wooden shoe on board: heel, then sole. It is somebody who tries to be quiet."""
    k, late, v = ((1.0, 0.058, 0.62), (0.93, 0.064, 0.50), (1.07, 0.053, 0.70), (0.97, 0.061, 0.56))[j]
    heel = mix((0, 1.0, knock(0.11, np.array([178.0, 296.0, 471.0, 735.0, 1130.0]) * k, [0.34, 0.60, 0.62, 0.42, 0.22], [0.060, 0.054, 0.042, 0.029, 0.018], 0.0009, "heel", j)),
               (0, 0.85, dab(0.012, ("heel", j), ("bp", 1100.0, 0.5), ("lp", 4200.0), attack=0.0008)))
    sole = mix((0, 0.8, knock(0.09, np.array([248.0, 403.0, 640.0, 985.0]) * k, [0.42, 0.58, 0.46, 0.26], [0.044, 0.038, 0.028, 0.019], 0.0013, "sole", j)),
               (0, 0.70, dab(0.016, ("sole", j), ("bp", 1300.0, 0.5), ("lp", 3600.0), attack=0.002)))
    rub = whoosh(0.07, [(0, 1300), (0.07, 1900)], [(0, 0.2), (0.04, 1.0), (0.07, 0)], 0.6, "n step", j, win=512)
    return mix((0, 1.0, heel), (0.020, 0.12, rub), (late, v, sole))


@takes(-22)
def n_step_tin(j):
    """The same shoe on a tin roof."""
    k, late = ((1.0, 0.060), (1.09, 0.066))[j]
    f = np.array([152.0, 251.0, 402.0, 638.0, 1015.0, 1590.0, 2380.0])
    plate = lambda q, *key: mix((0, 1.0, knock(0.26, f * q, [0.24, 0.42, 0.56, 0.52, 0.36, 0.20, 0.09], [0.150, 0.150, 0.135, 0.105, 0.075, 0.050, 0.032], 0.0005, "plate",
                                               *key)), (0, 0.85, dab(0.010, ("plate", *key), ("bp", 1600.0, 0.5), ("lp", 5200.0))))
    return mix((0, 1.0, plate(k, j, 1)), (late, 0.55, plate(k * 1.19, j, 2)))


@sound(-20)
def n_jump():
    """Knees of beech, trousers of denim."""
    cloth = whoosh(0.20, [(0, 700), (0.09, 1500), (0.20, 900)], [(0, 0.5), (0.05, 1.0), (0.20, 0)], 0.6, "jump", win=512) * flutter(secs(0.20), 42.0, 0.5)
    push = mix((0, 0.9, knock(0.10, [204.0, 331.0, 522.0, 830.0], [0.55, 0.58, 0.40, 0.2], [0.052, 0.042, 0.030, 0.019], 0.0014, "jump")),
               (0, 0.6, dab(0.014, "jump", ("bp", 900.0, 0.5), ("lp", 3500.0), attack=0.001)))
    return mix((0, 0.8, push), (0.006, 0.72, cloth), (0.034, 0.30, I.tap(0.6, 2, f=640.0)))


@sound(-16.5)
def n_land():
    """Both shoes, and then everything that is fixed to them."""
    feet = mix((0, 1.0, knock(0.18, [121.0, 194.0, 302.0, 471.0, 728.0, 1130.0], [0.30, 0.50, 0.62, 0.56, 0.36, 0.18],
                              [0.090, 0.080, 0.066, 0.048, 0.032, 0.021], 0.0009, "n land")),
               (0, 0.30, thud(84.0, 0.095, 0.8, 0.014)), (0, 1.6, dab(0.018, "n land", ("bp", 950.0, 0.45), ("lp", 4600.0))))
    second = knock(0.12, [168.0, 271.0, 428.0, 670.0], [0.55, 0.58, 0.40, 0.2], [0.070, 0.055, 0.038, 0.024], 0.0013, "n land 2")
    bones = [(0.040 + 0.034 * j, 0.30 - 0.07 * j, I.tap(0.7, j, f=(720.0, 610.0, 840.0)[j])) for j in range(3)]
    cloth = whoosh(0.18, [(0, 1100), (0.18, 700)], [(0, 1.0), (0.06, 0.5), (0.18, 0)], 0.6, "n land", win=512)
    return mix((0, 1.0, feet), (0.021, 0.55, second), *bones, (0, 0.26, cloth))


@takes(-12)
def n_hurt(j):
    """Knock on wood. The wood is you."""
    k = (1.0, 0.89)[j]
    body = mix((0, 1.10, knock(0.26, np.array([196.0, 327.0, 523.0, 812.0, 1240.0, 1880.0]) * k, [0.42, 0.70, 0.74, 0.54, 0.32, 0.16],
                               [0.130, 0.115, 0.085, 0.056, 0.036, 0.023], 0.0005, "n hurt", j)),
               (0, 0.50, thud(98.0 * k, 0.11, 0.9, 0.013)),
               (0, 1.75, dab(0.016, ("n hurt", j), ("bp", 1250.0, 0.45), ("lp", 5800.0))))
    bones = [(a, v, I.tap(0.9, i + 3 * j, f=f * k)) for i, (a, v, f) in enumerate(((0.052, 0.42, 590.0), (0.090, 0.30, 742.0), (0.121, 0.22, 660.0), (0.168, 0.13, 830.0)))]
    return ring(mix((0, 1.0, glue(body, 1.4)), *bones), "box", 0.09, 0.08)


@sound(-25, loop=True)
def n_low():
    """A heart of beech, close to one's ear. It hopes."""
    d = 1.60
    parts = []
    for j, (at, k, v) in enumerate(((0.10, 1.0, 1.0), (0.335, 0.86, 0.62), (0.90, 1.0, 0.94), (1.135, 0.86, 0.58))):
        parts += [(at, v, knock(0.22, np.array([196.0, 392.0, 604.0, 910.0]) * k, [0.62, 0.60, 0.36, 0.14], [0.115, 0.085, 0.055, 0.034], 0.0018, "heart", j)),
                  (at, 0.36 * v, thud(65.0 * k, 0.16, 0.5, 0.025))]
    return _round(d, parts)


@sound(-15)
def n_back():
    """One picks oneself up and counts the joints: C, D, F, G, C. All there."""
    parts = []
    for j, (a, m, v) in enumerate(((0.0, 72, 0.70), (0.105, 74, 0.72), (0.200, 77, 0.78), (0.285, 79, 0.86), (0.395, 84, 1.0))):
        f = float(hz(m))
        parts += [(a, v, knock(0.16, [f, f * 2.02, f * 3.9, f * 0.5], [0.70, 0.22, 0.08, 0.36], [0.085, 0.045, 0.018, 0.070], 0.0007, "n back", j, loose=0.002)),
                  (a, 0.40 * v, dab(0.007, ("n back", j), ("bp", 1900.0, 0.6), ("lp", 5500.0))), (a, 0.28 * v, thud(150.0, 0.05, 0.4))]
    cloth = whoosh(0.52, [(0, 600), (0.30, 1500), (0.52, 1000)], [(0, 0.4), (0.12, 0.6), (0.36, 1.0), (0.52, 0)], 0.6, "n back") * flutter(secs(0.52), 21.0, 0.6)
    warm_ = mix((0.395, 0.6, note(I.kalimba, 72, 0.8, 0.5)), (0.402, 0.5, note(I.kalimba, 79, 0.8, 0.5, 1)))
    return ring(mix((0, 0.95, mix(*parts)), (0, 0.24, cloth), (0, 0.42, edges(warm_, 0.0, 0.2))), "box", 0.08, 0.08)[:secs(1.05)]


@sound(-13)
def n_pick():
    """Yours now. Brown paper comes off, and three horns behind the next corner have been practising."""
    paper = mix((0, 1.0, crumple(0.34, [(0, 2100), (0.10, 1100), (0.34, 0)], "n pick")), (0, 0.55, _clap(1.1, "n pick")), (0.06, 0.4, flap(90, 1.2)))
    call = [(0.0, 0.075, 0.80, (67, 62, 55)), (0.110, 0.075, 0.84, (67, 62, 55)), (0.220, 0.62, 1.0, (74, 67, 62))]
    horns = mix(*[(0, g, sung(I.brass, [(a, d, ms[p], v) for a, d, v, ms in call], ("n pick", p), bright=1.2)) for p, g in ((0, 1.0), (1, 0.8), (2, 0.8))])
    drum = mix(*[(a, v, I.snare(v, j, length=0.09, tone=1.1)) for j, (a, v) in enumerate(((0.0, 0.7), (0.110, 0.75), (0.165, 0.45), (0.220, 0.95)))],
               (0.220, 0.8, I.kick(0.9, 1, low=52.0, length=0.24)))
    top = mix((0.220, 0.55, note(I.music_box, 91, 0.85, 0.5)), (0.290, 0.45, note(I.music_box, 98, 0.8, 0.5, 1)), (0.360, 0.40, note(I.music_box, 103, 0.8, 0.5, 2)))
    return ring(mix((0, 0.50, paper), (0.03, 0.60, horns), (0.03, 0.42, drum), (0.03, 0.42, edges(top, 0.0, 0.2)), (0.25, 0.30, I.crash(0.6, 1, length=0.9))), "plate", 0.09, 0.25)[:secs(1.25)]


@sound(-12.5)
def n_wave():
    """There are more of them. Two low notes, half a tone apart: E flat, D."""
    d = 1.25
    low = mix(*[(0, g, sung(I.brass, [(0.0, 0.27, m + 1, 0.86), (0.36, 0.72, m, 1.0)], ("n wave", m), bright=b)) for m, g, b in ((38, 1.0, 1.25), (50, 0.85, 1.05), (45, 0.45, 1.0))])
    drum = mix((0, 0.85, I.tom(0.9, 1, f=77.8, length=0.36)), (0.36, 1.0, I.tom(1.0, 2, f=73.4, length=0.50)), (0.36, 0.55, thud(49.0, 0.34, 1.0, 0.03)), (0, 0.4, thud(52.0, 0.20, 1.0, 0.02)))
    n = secs(d)
    shiver_ = crumple(d, [(0, 60), (0.36, 260), (0.62, 520), (d, 0)], "n wave", lo=1500.0, hi=6000.0, heavy=0.6) * flutter(n, 13.0, 0.7)
    fiddle = note(B.shiver, 62, 0.8, 0.62, 1, attack=0.10, release=0.3)
    return ring(mix((0, 0.62, low), (0, 0.66, drum), (0, 0.42, shiver_), (0.36, 0.20, fiddle)), "room", 0.16, 0.35)[:secs(1.6)]


@sound(-13)
def n_clear():
    """Quiet. One of the windows is lit, and somebody plays a chord that is glad you came: B flat, and C, D, F and G above it."""
    parts = []
    for j, (m, g) in enumerate(((46, 0.85), (53, 0.75), (60, 0.70), (62, 0.75), (65, 0.62), (67, 0.70), (74, 0.42))):
        a = 0.028 * j
        parts += [(a, 0.80 * g, note(I.felt, m, 0.62, 1.7, j)), (a, 0.42 * g, note(I.kalimba, m if m > 52 else m + 12, 0.72, 1.0, j)),
                  (0.0, 0.52 * g, note(I.choir, m if m > 52 else m + 12, 0.7, 0.85, j, attack=0.22, release=0.8, aah=0.55))]
    horn_ = mix((0.03, 0.5, sung(I.brass, [(0.0, 0.85, 58, 0.55)], "n clear", bright=0.7)), (0.03, 0.5, sung(I.brass, [(0.0, 0.85, 65, 0.55)], "n clear 2", bright=0.7)))
    top = mix(*[(0.21 + 0.10 * j, 0.55 - 0.08 * j, note(I.music_box, m, 0.75, 0.8, j)) for j, m in enumerate((84, 86, 91))])
    return ring(mix((0, 0.85, mix(*parts)), (0, 0.36, horn_), (0, 0.50, top), (0, 0.25, crumple(0.4, [(0, 700), (0.4, 0)], "n clear"))), "plate", 0.13, 0.4)[:secs(2.1)]
