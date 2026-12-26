"""Every noise in the city, one function each, named like the file it becomes. Nothing here is a beep: paper cracks, rubber
stretches, boxes knock, and only rewards ring. What rings uses the notes C, D, G (now and then F), because they belong to
the key of all eight songs, and C-D-G is how "Dear Moon" begins. Only the Moon itself sings in the key of Skyhook.

@sound(-16) says how loud a sound is: the loudness of its loudest 50 ms in LUFS, so that the game can play it at volume 1.
"""
import numpy as np

import booth as B
import instruments as I
from dsp import (SR, TAU, cents, circ, curve, db, edges, fall, filt, grains, hill, hot, hz, modes, noise, punch, ring,
                 rise, rng, secs, slow, sweep, time, turn, wash)

SOUNDS = {}


def sound(loud, loop=False):
    def keep(fn):
        SOUNDS[fn.__name__.rstrip("_")] = (fn, loud, loop)
        return fn
    return keep


# --- the tool box -----------------------------------------------------------------------------------------------------

def mix(*parts):
    """(seconds, gain, sound), ... on top of each other."""
    parts = [(secs(a), g, np.asarray(x, float)) for a, g, x in parts]
    out = np.zeros(max(a + len(x) for a, _, x in parts))
    for a, g, x in parts:
        out[a:a + len(x)] += g * x
    return out


def note(inst, m, v=0.8, d=0.4, i=0, **k):
    x = np.asarray(inst(m, v, d, i, **k), float)
    return x if x.ndim == 1 else x.mean(axis=0)


def sung(voice, notes, key, **k):
    """A phrase of a voice, from its first breath."""
    x = np.asarray(voice(notes, key=("fx", key), **k)[1], float)
    return x if x.ndim == 1 else x.mean(axis=0)


def crumple(d, rate, *key, lo=900.0, hi=7500.0, heavy=0.7, long=1.0):
    """Paper giving way: hundreds of tiny cracks, only a few of them loud. rate per second, may be a curve [(t, rate), ...];
    where the hand slows down the cracks grow rarer and softer."""
    n = secs(d)
    push = 1.0
    if isinstance(rate, (list, tuple)):
        rate = np.maximum(curve(time(n), *rate), 0.0)
        push = (rate / rate.max()) ** 0.65

    def crack(k, q):
        f = np.exp(q.uniform(np.log(lo), np.log(hi)))
        tau = q.uniform(0.0003, 0.0022) * long
        t = np.arange(int(tau * 7 * SR) + 8) / SR
        return (np.sin(TAU * f * t + q.uniform(0, TAU)) + 0.6 * q.standard_normal(len(t))) * np.exp(-t / tau) * min(q.lognormal(0.0, heavy), 3.6)
    y = grains(n, rate, crack, "crumple", *key) * push
    return filt(y, ("hp", 450.0), ("peak", 1250.0, 0.9, 4.0), ("peak", 3000.0, 1.1, 2.5), ("lp", 8500.0)) * 0.22


def whoosh(d, f, env, octaves, *key, win=1024):
    """Air: noise whose centre f and strength env follow curves [(seconds, value), ...]."""
    n = secs(d)
    x, y = zip(*f)
    w = wash(n, lambda fr, t: hill(fr, np.interp(t, x, y), octaves), "whoosh", *key, win=win)
    return w * np.maximum(curve(time(n), *env), 0.0)


def flutter(n, rate, depth=0.7, sharp=2.0, start=0.0):
    """Gain of a sheet beating in the wind, rate in Hz (number or array)."""
    p = 0.5 + 0.5 * np.cos(TAU * turn(rate, n, start))
    return 1.0 - depth + depth * p ** sharp


def flap(i, size=1.0, v=1.0):
    """One beat of a paper wing: air, a soft whup, and the crease."""
    d = 0.078 * size
    n = secs(d)
    q = time(n) / d
    y = wash(n, lambda f, s: hill(f, (820.0 + 1500.0 * np.sin(np.pi * np.clip(s / d, 0, 1)) ** 2) / size, 0.62), "flap", i, win=512)
    y = y * (np.sin(np.pi * q ** 0.45) ** 2 + 0.25 * np.exp(-q * 9.0))
    whup = np.sin(TAU * turn((240.0 - 90.0 * q) / size)) * np.sin(np.pi * q ** 0.6) ** 2 * 0.20
    return edges((y + whup + crumple(d, [(0, 500), (d, 0)], "flap", i) * 0.8)[:n] * v, 0.0008, 0.012)


def dab(d, key, *specs, attack=0.0004, t60=None):
    """A single touch: noise that is over before it has begun."""
    n = secs(d)
    t = time(n)
    return edges(filt(rng("dab", key).standard_normal(n), *specs) * rise(t, attack) * fall(t, t60 or d * 0.8), 0.0002, d * 0.2)


def thud(f, d, drop=0.9, quick=0.018, hard=0.0):
    """Something heavy meets something hollow."""
    n = secs(d * 1.3)
    t = time(n)
    y = np.sin(TAU * turn(f * (1.0 + drop * np.exp(-t / quick) + hard * np.exp(-t / 0.004)))) * rise(t, 0.0011) * fall(t, d)
    return edges(y, 0.0003, 0.02)


def table(d=0.3, size=1.0, key="table", bright=1.0):
    """The wooden top of a desk."""
    r = rng("table", key)
    f = np.array([118, 187, 262, 371, 498, 705, 1010, 1480]) / size
    a = np.array([0.42, 0.50, 0.40, 0.30, 0.22, 0.15, 0.10, 0.06]) * bright ** np.arange(8)
    return modes(secs(d), f, a, np.array([0.20, 0.15, 0.14, 0.12, 0.09, 0.07, 0.05, 0.035]) * d / 0.3, r.uniform(0, 1.0, 8))


def glints(d, count, key, low=84, high=103, t60=0.16):
    """Light on foil: tiny high notes out of C, D and G."""
    r = rng("glints", key)
    pool = [m for m in range(low, high + 1) if m % 12 in (0, 2, 7)]
    y = np.zeros(secs(d + 0.3))
    for j in range(count):
        a = secs(d * r.random() ** 1.5)
        f = float(hz(pool[r.integers(len(pool))]))
        m = modes(secs(0.28), [f, f * 2.76], [1.0, 0.12], [t60 * r.uniform(0.6, 1.4), t60 * 0.3], [0.0, 0.0])
        m *= rise(time(len(m)), 0.0015) * r.uniform(0.25, 1.0) * (1.0 - 0.6 * a / len(y))
        k = min(len(m), len(y) - a)
        y[a:a + k] += m[:k]
    return edges(y * 0.35, 0.0005, 0.05)


def wet(d, key, lo=700.0, hi=2600.0, rate=120.0):
    """Ink, thick and sticky: many small bubbles, each sliding up."""
    def bubble(k, q):
        m = int(q.uniform(0.006, 0.018) * SR)
        t = np.arange(m) / SR
        f = np.exp(q.uniform(np.log(lo), np.log(hi)))
        return np.sin(TAU * np.cumsum(f * (1.0 + 0.9 * t * SR / m)) / SR) * np.sin(np.pi * np.arange(m) / m) ** 1.5 * q.uniform(0.2, 1.0)
    return grains(secs(d), rate, bubble, "wet", key) * 0.4


def zip_(d, rate, tone, *key, sharp=5.0):
    """Stick and slip: a train of little clicks through a moving resonance. For zips, stickers and creases."""
    n = secs(d)
    t = time(n)
    r = rng("zip", *key)
    f = np.maximum(curve(t, *rate) * (1.0 + 0.12 * filt(r.standard_normal(n), ("lp", 90.0, 0.7)) * 9.0), 5.0)
    p = np.mod(turn(f), 1.0)
    y = np.exp(-p * sharp) * (0.4 + 0.6 * r.standard_normal(n))
    return sweep(y, "bp", curve(t, *tone), 1.1)


# --- in the air -------------------------------------------------------------------------------------------------------

@sound(-15.5)
def grab():
    """Two fingers close on the paper."""
    pat = dab(0.022, "pat", ("bp", 620.0, 0.7), ("lp", 2400.0))
    pat2 = dab(0.020, "pat2", ("bp", 850.0, 0.7), ("lp", 3000.0))
    bend = crumple(0.17, [(0, 1500), (0.03, 1300), (0.08, 420), (0.17, 0)], "grab", hi=6000.0)
    return mix((0.0, 2.6, pat), (0.031, 1.7, pat2), (0.004, 1.4, bend), (0.0, 0.22, I.tap(0.5, 1, f=250.0)))


def _throw(power=1.0):
    d = 0.62
    n = secs(d)
    t = time(n)
    air = whoosh(d, [(0, 520), (0.055, 1500), (0.11, 2500), (0.28, 1250), (d, 560)], [(0, 0.12), (0.012, 0.30), (0.080, 1.0), (0.17, 0.60), (0.36, 0.20), (d, 0)], 0.46, "throw")
    air *= flutter(n, 38.0 - 26.0 * t, 0.42, 1.5)
    body = whoosh(d, [(0, 210), (0.09, 420), (0.4, 190)], [(0, 0.3), (0.06, 0.8), (0.22, 0.2), (d, 0)], 0.8, "throw body")
    snap = dab(0.012, "snap", ("bp", 2500.0, 0.6), ("lp", 7000.0)) * 1.5
    palm = thud(165.0, 0.075, 0.5, 0.012)
    crease = crumple(0.30, [(0, 900), (0.05, 650), (0.3, 0)], "throw")
    return mix((0, 0.85 * power, air), (0, 0.75, body), (0, 0.85, snap), (0, 0.60, palm), (0.002, 0.55, crease))


@sound(-13.5)
def throw():
    """The wrist snaps, the paper bites into the air."""
    return _throw()


@sound(-12.5)
def crisp():
    """The same throw, let go at exactly the right moment, and the city answers: G, C."""
    two = mix((0.040, 0.9, note(I.glass, 79, 0.75, 0.3)), (0.040, 0.42, note(I.kalimba, 79, 0.85, 0.3)), (0.040, 0.16, note(I.celesta, 91, 0.6, 0.3)),
              (0.128, 1.0, note(I.glass, 84, 0.85, 0.7, 1)), (0.128, 0.55, note(I.kalimba, 84, 0.95, 0.6, 1)), (0.128, 0.26, note(I.celesta, 96, 0.7, 0.6, 1)))
    light = glints(0.34, 9, "crisp", 91, 103, 0.12)
    return ring(mix((0, 0.80, _throw(0.9)), (0, 0.75, filt(two, ("hp", 300.0))), (0.15, 0.10, light)), "plate", 0.10, 0.35)


def _pling(f, d, bright=1.0):
    n = secs(d)
    t = time(n)
    y = modes(n, f * np.array([0.9995, 1.0010, 2.002, 3.010, 5.42]), np.array([0.62, 0.30, 0.36 * bright, 0.15 * bright, 0.14 * bright]),
              np.array([0.42, 0.52, 0.27, 0.15, 0.045]) * d / 0.45, [0, 0, 0, 0, 0])
    return y * rise(t, 0.0009)


@sound(-11)
def coin():
    """A chocolate coin: foil outside, so there is a little crackle before it rings. Exactly C5, and nothing much above 5 kHz,
    because the game plays it up to four times as fast."""
    foil = filt(crumple(0.03, [(0, 1500), (0.012, 700), (0.03, 0)], "coin", lo=1500.0, hi=4200.0, heavy=0.5), ("lp24", 4800.0))
    tick = dab(0.006, "coin", ("bp", 2300.0, 0.8), ("lp", 4500.0))
    f = 440.0 * 2 ** (3 / 12)
    y = _pling(f, 0.45)
    pre = _pling(f * 2, 0.09) * 0.20                    # the rim, touched first
    return filt(mix((0, 1.0, y), (0, 1.0, pre), (0, 0.62, foil), (0, 0.34, tick)), ("lp", 6500.0))


@sound(-14)
def ink():
    """A golden one, full of ink: the same C, an octave of warmth below, a drop falling, and a shimmer."""
    f = 440.0 * 2 ** (3 / 12)
    n = secs(0.95)
    t = time(n)
    ringing = _pling(f * 1.0008, 0.80, 0.8) + 0.9 * _pling(f * 0.9978, 0.80, 0.6)
    gold = modes(n, f * np.array([0.5, 1.5, 2.0, 3.0, 4.0]), [0.30, 0.20, 0.16, 0.10, 0.06], [0.75, 0.6, 0.55, 0.4, 0.3], [0] * 5) * rise(t, 0.004) * (1 + 0.25 * np.sin(TAU * 7.5 * t))
    k = secs(0.055)
    q = time(k)
    drop = np.sin(TAU * turn(330.0 + 620.0 * (q / 0.055) ** 2)) * np.sin(np.pi * q / 0.055) ** 1.2
    return ring(mix((0, 0.55, ringing), (0, 0.8, gold), (0.0, 0.42, drop), (0.05, 0.16, glints(0.4, 10, "ink", 91, 103))), "plate", 0.07, 0.25)


def _band_snap(f0, d, stretch=1.1, key="band", wob=0.05):
    """A rubber band let go: far too sharp at first, then it finds its note and wobbles."""
    n = secs(d)
    t = time(n)
    bend = 1.0 + stretch * np.exp(-t / 0.028) + wob * np.sin(TAU * 11.0 * t) * np.exp(-t / 0.16)
    k = np.arange(1, 17)
    amp = np.abs(np.sin(np.pi * k * 0.21)) / k ** 0.75
    y = modes(n, f0 * k * (1 + 0.0009 * k * k), amp, d * 0.95 / k ** 0.62, rng(key).uniform(0, 0.6, 16), bend)
    y = sweep(y, "lp", 500.0 + 5200.0 * np.exp(-t / 0.07), 1.3)
    return y * rise(t, 0.0008)


@sound(-11.5)
def kick():
    """The rubber band under the letter lets go."""
    twang = _band_snap(92.5, 0.62)
    slap = dab(0.016, "kick", ("bp", 1500.0, 0.5), ("lp", 6000.0))
    air = whoosh(0.55, [(0, 420), (0.10, 1900), (0.5, 800)], [(0, 0.5), (0.05, 1.0), (0.2, 0.32), (0.55, 0)], 0.75, "kick")
    return edges(hot(mix((0, 0.62, twang), (0, 0.5, slap), (0, 0.62, thud(82.0, 0.20, 1.1)), (0, 0.34, air)), 1.25, 0.08), 0.0002, 0.05)


@sound(-12)
def gust():
    """A wave of wind rolls up the street and takes everything loose with it."""
    d = 1.35
    n = secs(d)
    t = time(n)
    env = [(0, 0.32), (0.05, 0.42), (0.24, 1.0), (0.50, 0.72), (0.9, 0.24), (d, 0)]
    main = whoosh(d, [(0, 330), (0.24, 1250), (0.6, 620), (d, 300)], env, 0.46, "gust")
    top = whoosh(d, [(0, 1700), (0.26, 3600), (0.7, 2000), (d, 1500)], env, 0.55, "gust top")
    low = whoosh(d, [(0, 130), (0.3, 190), (d, 110)], env, 0.7, "gust low")
    sing = whoosh(d, [(0, 720), (0.2, 1180), (0.42, 1010), (0.62, 1240), (d, 640)], [(0, 0), (0.12, 0.6), (0.28, 1), (0.6, 0.5), (1.1, 0)], 0.035, "gust sing", win=2048)
    bits = crumple(d, [(0, 500), (0.2, 420), (0.5, 160), (1.0, 20), (d, 0)], "gust")
    return mix((0, 0.95, main), (0, 0.30, top), (0, 0.65, low), (0, 0.26, sing), (0, 0.6, bits * flutter(n, 17.0 - 6.0 * t, 0.5)))


@sound(-13)
def bounce():
    """An eraser. Boink."""
    n = secs(0.30)
    t = time(n)
    f = 168.0 * (1.0 + 0.95 * (1 - np.exp(-t / 0.030)) - 0.10 * np.sin(TAU * 13 * t) * np.exp(-t / 0.08))
    p = turn(f)
    y = (np.sin(TAU * p) + 0.34 * np.sin(2 * TAU * p + 0.5) + 0.14 * np.sin(3 * TAU * p)) * rise(t, 0.0015) * fall(t, 0.24)
    slap = dab(0.02, "bounce", ("bp", 640.0, 0.6), ("lp", 2600.0))
    m = secs(0.06)
    q = time(m)
    squeak = np.sin(TAU * turn(820.0 + 520.0 * q / 0.06) + 1.2 * np.sin(TAU * turn(np.full(m, 240.0)))) * np.sin(np.pi * q / 0.06) ** 2
    return edges(hot(mix((0, 0.8, y), (0, 0.8, slap), (0, 0.35, thud(95.0, 0.09, 0.4)), (0.012, 0.055, squeak)), 1.15, 0.12), 0.0002, 0.03)


@sound(-15)
def cranes():
    """Three folded birds beat their wings, and one of them hums."""
    r = rng("cranes")
    parts = []
    for b, (start, gap, size, v) in enumerate(((0.0, 0.118, 1.0, 1.0), (0.055, 0.131, 0.80, 0.36), (0.075, 0.152, 1.2, 0.30))):
        a = start
        for j in range(8 if b == 0 else 5):
            parts.append((a, v * (0.62 + 0.38 * np.sin(np.pi * min((j + 1.2) / 7.0, 1.0))) * r.uniform(0.85, 1.1), flap(b * 10 + j, size * r.uniform(0.94, 1.06))))
            a += gap * r.uniform(0.93, 1.07) * (1.0 + 0.03 * j)
    call = mix((0.10, 1.0, note(I.glass, 86, 0.5, 0.3)), (0.20, 1.0, note(I.glass, 91, 0.5, 0.3, 1)), (0.32, 0.8, note(I.glass, 96, 0.5, 0.6, 2)))
    return ring(mix(*parts, (0, 0.16, filt(call, ("hp", 500.0)))), "plate", 0.07, 0.3)


@sound(-13.5)
def skip():
    """The nose taps a box and is off again."""
    return mix((0, 1.0, I.tap(0.95, 2, f=318.0)), (0, 0.5, dab(0.014, "skip", ("bp", 2100.0, 0.6), ("lp", 6500.0))), (0, 0.4, thud(205.0, 0.05, 0.35, 0.01)),
               (0.006, 0.8, crumple(0.06, [(0, 900), (0.06, 0)], "skip")))


@sound(-12)
def land():
    """Paper comes down on cardboard, hops twice and lies there."""
    slap = dab(0.03, "land", ("bp", 1500.0, 0.45), ("lp", 5200.0)) * 1.3
    box = modes(secs(0.24), [134, 208, 297, 415, 590, 860], [0.62, 0.50, 0.30, 0.20, 0.12, 0.07], [0.17, 0.13, 0.10, 0.08, 0.05, 0.03], [0.2, 0.5, 0.1, 0.9, 0.3, 0.7])
    rub = whoosh(0.30, [(0, 2100), (0.3, 1300)], [(0, 0.9), (0.06, 0.45), (0.18, 0.18), (0.30, 0)], 0.7, "land")
    hop = mix((0, 0.8, I.tap(0.5, 3, f=300.0)), (0, 0.5, dab(0.01, "hop", ("bp", 2400.0, 0.7))))
    return mix((0, 0.75, slap), (0, 0.85, box), (0.006, 0.20, rub), (0.088, 0.40, hop), (0.150, 0.20, hop), (0.0, 0.9, crumple(0.26, [(0, 1100), (0.05, 420), (0.26, 0)], "land")))


@sound(-15.5)
def slide():
    """A paper belly on corrugated board, exactly long enough to join up with the next one."""
    d = 0.124
    n = secs(d)
    t = time(n)
    y = wash(n + 2048, lambda f, _: hill(f, 1750.0, 0.75) + 0.35 * hill(f, 3900.0, 0.5) + 0.5 * hill(f, 520.0, 0.5), "slide", win=512)[1024:1024 + n]
    ribs = 0.62 + 0.38 * np.sin(TAU * 74.0 * t + 2.0 * np.sin(TAU * 11.0 * t)) ** 2
    y = y * ribs + 0.8 * crumple(d, 900.0, "slide", hi=5000.0)[:n]
    x = np.clip(t / 0.014, 0, 1) * np.clip((d - t) / 0.024, 0, 1)
    return y * np.sin(np.pi / 2 * x) ** 1.2


@sound(-15)
def stall():
    """The air lets go: a flutter that slows down and sinks, and a small sigh with it."""
    d = 0.95
    n = secs(d)
    t = time(n)
    y = whoosh(d, [(0, 1700), (0.3, 1050), (d, 430)], [(0, 0.7), (0.05, 1.0), (0.4, 0.7), (d, 0)], 0.6, "stall") * flutter(n, 23.0 - 14.0 * t / d, 0.85, 1.6)
    f = 760.0 * 2.0 ** (-1.25 * (t / d) ** 1.3) * (1.0 + 0.012 * np.sin(TAU * 6.5 * t))
    sigh = (np.sin(TAU * turn(f)) + 0.12 * np.sin(2 * TAU * turn(f))) * curve(t, (0, 0), (0.05, 0.8), (0.3, 1.0), (d, 0)) * (0.7 + 0.3 * flutter(n, 23.0 - 14.0 * t / d, 0.8))
    return mix((0, 0.9, y), (0, 0.085, sigh), (0, 0.9, crumple(d, [(0, 420), (0.4, 260), (d, 0)], "stall") * flutter(n, 23.0 - 14.0 * t / d, 0.8)))


@sound(-15)
def recover():
    """Air under the wings again."""
    d = 0.46
    n = secs(d)
    t = time(n)
    y = whoosh(d, [(0, 480), (0.2, 1300), (0.34, 2700), (d, 2300)], [(0, 0.35), (0.03, 0.5), (0.22, 1.0), (0.33, 0.55), (d, 0)], 0.6, "recover")
    f = 392.0 * 2.0 ** (5 / 12 * np.clip((t - 0.06) / 0.16, 0, 1) ** 1.5)
    hum = np.sin(TAU * turn(f)) * curve(t, (0, 0), (0.05, 0.6), (0.2, 1.0), (d, 0)) ** 1.3
    return mix((0, 0.9, y * flutter(n, 26.0, 0.3)), (0, 0.075, hum), (0.0, 0.5, crumple(0.2, [(0, 700), (0.2, 0)], "recover")))


@sound(-12.5)
def loop():
    """All the way round: the wind goes over the top, and the music box runs after it."""
    d = 0.85
    n = secs(d)
    t = time(n)
    y = whoosh(d, [(0, 520), (0.30, 2500), (0.46, 2900), (0.70, 1000), (d, 520)], [(0, 0.45), (0.05, 0.7), (0.34, 1.0), (0.6, 0.5), (d, 0)], 0.55, "loop") * flutter(n, 14.0 + 16.0 * np.sin(np.pi * t / d), 0.5)
    run = []
    for j, m in enumerate((72, 74, 77, 79, 84, 86, 91)):
        a = 0.035 + 0.062 * j
        run += [(a, 0.60 + 0.06 * j, note(I.kalimba, m, 0.8, 0.25, j)), (a, 0.20, note(I.celesta, m + 12, 0.6, 0.25, j))]
    run.append((0.035 + 0.062 * 6, 0.35, note(I.glass, 96, 0.7, 0.5)))
    return ring(mix((0, 0.72, y), (0, 0.52, filt(mix(*run), ("hp", 250.0)))), "plate", 0.09, 0.4)


@sound(-13)
def secret():
    """Something nobody has seen before looks back at you."""
    swell = mix((0.0, 0.5, note(I.glass, 79, 0.6, 0.8)), (0.0, 0.5, note(I.glass, 86, 0.6, 0.8, 1)))
    k = secs(0.30)
    back = np.zeros(k)
    z = swell[:k][::-1]
    back[-len(z):] = z * (np.arange(len(z)) / len(z)) ** 1.5
    parts = [(0.0, 1.1, back)]
    for j, (a, m, v) in enumerate(((0.0, 72, .5), (0.16, 79, .7), (0.30, 86, .85), (0.42, 84, .6), (0.54, 91, .75), (0.68, 98, .5))):
        parts += [(a, v, note(I.glass, m, 0.7, 0.9, j)), (a, v * 0.35, note(I.celesta, m, 0.55, 0.9, j)), (a + 0.19, v * 0.22, note(I.glass, m, 0.5, 0.6, j + 1))]
    y = mix(*parts, (0.30, 0.20, glints(0.9, 16, "secret", 91, 103, 0.22)))
    n = len(y)
    t = time(n)
    hush = sung(I.whistle, [(0.0, 0.5, 79, 0.5), (0.5, 0.9, 86, 0.6)], "secret")
    pos = np.arange(n) + 26.0 * np.sin(TAU * 5.2 * t) * np.clip(t / 0.5, 0, 1)      # a little dizzy
    y = np.interp(pos, np.arange(n), y)
    return ring(filt(mix((0, 1.0, y), (0.06, 0.10, hush)), ("hp", 220.0)), "hall", 0.30, 0.7)[:secs(2.1)]


@sound(-12)
def parcel():
    """Somebody else's post: the flaps spring open, and the contents ring."""
    pop = mix((0, 0.9, I.pok(1.0, 1, m=57.0)), (0, 0.7, I.tap(1.0, 4, f=235.0)), (0, 0.5, thud(118.0, 0.12, 0.6)), (0, 0.5, dab(0.018, "parcel", ("bp", 1700.0, 0.5), ("lp", 6500.0))))
    flaps = mix((0.055, 0.45, I.tap(0.7, 5, f=290.0)), (0.075, 0.35, I.tap(0.6, 6, f=342.0)), (0.02, 1.1, crumple(0.30, [(0, 1300), (0.1, 700), (0.3, 0)], "parcel")))
    bells = []
    for j, m in enumerate((79, 84, 86, 91, 96)):
        a = 0.085 + 0.058 * j
        bells += [(a, 0.55 + 0.07 * j, note(I.music_box, m, 0.8, 0.5, j)), (a, 0.30, note(I.kalimba, m, 0.8, 0.4, j))]
    return ring(mix((0, 0.85, pop), (0, 0.55, flaps), (0, 0.85, mix(*bells)), (0.16, 0.10, glints(0.5, 12, "parcel"))), "plate", 0.09, 0.45)


@sound(-12)
def punch_():
    """Ka-chunk goes the hole punch, and the letter falls through the hole."""
    clunk = mix((0, 0.7, I.can(0.5, 2, tone=0.62)), (0, 0.9, table(0.22, 0.8, "punch")), (0, 0.6, thud(88.0, 0.13, 0.9)), (0, 0.6, dab(0.012, "punch", ("bp", 2700.0, 0.7), ("lp", 7000.0))),
                (0.048, 0.5, I.tick(0.9, 1, f=1500.0)), (0.048, 0.45, thud(140.0, 0.06, 0.4)))
    d = 0.72
    n = secs(d)
    t = time(n)
    u = np.clip(t / d, 0, 1)
    f = 150.0 * 2.0 ** (3.1 * np.sin(np.pi * u ** 0.8) ** 1.3)
    hole = whoosh(d, [(k * d / 12, 150.0 * 2.0 ** (3.1 * np.sin(np.pi * (k / 12) ** 0.8) ** 1.3) * 2.2) for k in range(13)], [(0, 0), (0.10, 0.8), (0.32, 1.0), (d, 0)], 0.22, "hole")
    tone = (np.sin(TAU * turn(f)) + 0.35 * np.sin(2 * TAU * turn(f * 1.006)) + 0.12 * np.sin(3 * TAU * turn(f))) * curve(t, (0, 0), (0.12, 0.7), (0.36, 1.0), (d, 0))
    spin = 1.0 - 0.55 * (0.5 + 0.5 * np.cos(TAU * turn(9.0 + 22.0 * np.sin(np.pi * u))))
    return ring(mix((0, 1.0, clunk), (0.045, 0.55, (hole * 1.0 + tone * 0.42) * spin), (0.50, 0.12, glints(0.2, 6, "punch"))), "plate", 0.12, 0.35)


@sound(-10.5)
def gate():
    """You have reached the next part of the city. Everyone has been waiting with bells, tubes and confetti."""
    boom = mix((0, 1.0, I.kick(1.0, 2, low=46.0, length=0.55, click=1.2)), (0, 0.5, table(0.4, 1.3, "gate")), (0, 0.5, I.crash(1.0, 1, length=2.2)))
    brass = [sung(I.brass, [(0.0, 0.16, m, 0.80), (0.17, 0.16, m, 0.85), (0.34, 1.25, u, 0.95)], ("gate", m), bright=1.1) for m, u in ((60, 60), (67, 67), (72, 74), (67, 72))]
    brass = [b * curve(time(len(b)), (0, 1), (0.50, 1), (0.95, 0.52), (1.6, 0.42), (3, 0.42)) for b in brass]
    bells = []
    for j, (a, m) in enumerate(((0.34, 84), (0.42, 86), (0.50, 91), (0.60, 96), (0.72, 98), (0.86, 103), (1.04, 96), (1.22, 91))):
        bells += [(a, 0.8, note(I.music_box, m, 0.85, 0.8, j)), (a, 0.35, note(I.glass, m - 12, 0.7, 0.8, j))]
    drums = mix(*[(a, v, I.tom(v, j, f=f, length=0.24)) for j, (a, v, f) in enumerate(((0.0, .7, 98.0), (0.17, .8, 98.0), (0.255, .5, 131.0), (0.34, 1.0, 65.4)))])
    pops = mix(*[(a, 0.5, I.pok(0.9, j, m=62.0 + 5 * (j % 3))) for j, a in enumerate((0.40, 0.57, 0.83, 1.12))])
    bits = crumple(2.0, [(0, 0), (0.3, 300), (0.6, 420), (1.4, 120), (2.0, 0)], "gate", lo=1800.0, hi=8000.0, heavy=0.6)
    y = mix((0, 0.62, boom), *[(0.0, 0.36, b) for b in brass], (0, 0.62, mix(*bells)), (0, 0.65, drums), (0, 0.5, pops), (0, 0.45, bits), (0.34, 0.45, I.crash(0.9, 2, length=1.8)), (0.35, 0.10, glints(1.4, 26, "gate")))
    return ring(hot(y * 0.9, 1.1, 0.05), "hall", 0.16, 0.6)[:secs(2.75)]


@sound(-20)
def rest():
    """It has stopped. The paper settles by the width of a hair."""
    puff = whoosh(0.26, [(0, 900), (0.26, 420)], [(0, 0.8), (0.03, 1.0), (0.26, 0)], 0.8, "rest")
    return mix((0, 0.5, I.tap(0.45, 1, f=262.0)), (0, 0.42, puff), (0.004, 1.0, crumple(0.22, [(0, 420), (0.08, 160), (0.22, 0)], "rest", hi=5000.0)), (0.13, 0.25, I.tap(0.3, 2, f=330.0)))


# --- things you fly through -------------------------------------------------------------------------------------------

@sound(-16)
def power():
    """The glint under every one of them."""
    y = mix(*[(0.046 * j, 0.7 + 0.15 * j, mix((0, 1.0, note(I.celesta, m, 0.75, 0.4, j)), (0, 0.5, note(I.glass, m, 0.6, 0.5, j)))) for j, m in enumerate((91, 96, 98))],
            (0.08, 0.16, glints(0.35, 10, "power")))
    air = whoosh(0.4, [(0, 3000), (0.15, 6500), (0.4, 5000)], [(0, 0.3), (0.06, 1.0), (0.4, 0)], 0.5, "power")
    return ring(mix((0, 0.8, y), (0, 0.10, air)), "plate", 0.10, 0.35)


@sound(-14)
def puff():
    """A dandelion of cotton wool goes off underneath you, softly, and up you go."""
    d = 0.80
    n = secs(d)
    t = time(n)
    breath = whoosh(d, [(0, 520), (0.10, 800), (0.45, 1700), (d, 2300)], [(0, 0.8), (0.02, 1.0), (0.12, 0.7), (0.45, 0.42), (d, 0)], 0.75, "puff")
    pillow = thud(98.0, 0.20, 0.55, 0.03)
    f = 262.0 * 2.0 ** (t / d * 1.0)
    lift = (np.sin(TAU * turn(f)) + 0.5 * np.sin(TAU * turn(f * 1.5))) * curve(t, (0, 0), (0.12, 0.8), (0.4, 1.0), (d, 0)) ** 1.5
    seeds = grains(n, np.maximum(90.0 * (1 - t / d), 0), lambda k, q: np.sin(TAU * float(hz(q.choice([84, 86, 91, 96, 98]))) * np.arange(2600) / SR) * np.exp(-np.arange(2600) / 520.0) * np.minimum(np.arange(2600) / 90.0, 1) * q.uniform(0.2, 1.0), "seeds")
    return ring(mix((0, 0.85, breath), (0, 0.62, pillow), (0, 0.12, lift), (0.05, 0.028, seeds)), "plate", 0.06, 0.25)


@sound(-13.5)
def pinwheel():
    """Four paper blades catch you and spin up."""
    d = 0.80
    n = secs(d)
    t = time(n)
    rate = 15.0 + 46.0 * np.clip(t / 0.42, 0, 1) ** 1.4 - 20.0 * np.clip((t - 0.42) / 0.38, 0, 1)
    phase = np.mod(turn(rate), 1.0)
    blades = np.exp(-phase * 4.0) * np.minimum(phase * 24.0, 1.0)
    y = whoosh(d, [(0, 850), (0.42, 2500), (d, 1500)], [(0, 0.8), (0.04, 0.9), (0.36, 1.0), (0.5, 0.6), (d, 0)], 0.6, "pinwheel") * (0.18 + 1.25 * blades)
    whirr = np.sin(TAU * turn(rate * 7.0)) * (0.3 + blades) * curve(t, (0, 0.5), (0.4, 1.0), (d, 0))
    air = whoosh(d, [(0, 420), (0.3, 1500), (d, 700)], [(0, 0.5), (0.1, 0.8), (0.34, 1.0), (d, 0)], 0.7, "pinwheel air")
    snap = dab(0.012, "pinwheel", ("bp", 2200.0, 0.6), ("lp", 7000.0))
    return mix((0, 0.95, y), (0, 0.12, whirr), (0, 0.42, air), (0, 0.45, snap), (0, 0.35, thud(150.0, 0.08, 0.5)))


@sound(-10.5)
def cracker():
    """BANG, says the firecracker, and drags you along by the tail."""
    d = 1.15
    n = secs(d)
    t = time(n)
    bang = mix((0, 1.0, dab(0.09, "bang", ("lp", 4200.0, 0.6), ("peak", 700.0, 0.8, 5.0), attack=0.0003, t60=0.075)), (0, 1.3, thud(72.0, 0.20, 1.6, 0.014)),
               (0, 0.5, dab(0.02, "bang2", ("bp", 3400.0, 0.6), ("lp", 7500.0))), (0.03, 0.35, dab(0.10, "bang3", ("bp", 420.0, 0.5), t60=0.12)))
    jet = whoosh(d, [(0, 900), (0.16, 2300), (0.7, 1700), (d, 800)], [(0, 0.2), (0.07, 0.9), (0.5, 0.75), (d, 0)], 0.55, "jet") * (1.0 + 0.45 * np.sin(TAU * 31.0 * t + 1.5 * np.sin(TAU * 6.0 * t)))
    f = 880.0 * 2.0 ** (0.9 * np.clip(t / 0.35, 0, 1) - 0.7 * np.clip((t - 0.35) / 0.8, 0, 1)) * (1.0 + 0.02 * np.sin(TAU * 9.0 * t))
    whistle = np.sin(TAU * turn(f)) * curve(t, (0, 0), (0.08, 0.7), (0.4, 1.0), (d, 0))
    spit = crumple(d, [(0, 0), (0.06, 300), (0.6, 170), (d, 0)], "cracker", heavy=1.1, long=2.2)
    return edges(hot(mix((0, 1.0, bang), (0.02, 0.55, jet), (0.02, 0.045, whistle), (0.03, 0.9, spit)), 1.2, 0.06), 0.0002, 0.05)


@sound(-14)
def kite():
    """The line runs out over the thumb, goes tight, and sings."""
    d = 0.95
    n = secs(d)
    t = time(n)
    run = zip_(0.36, [(0, 70), (0.36, 260)], [(0, 1200), (0.36, 3200)], "kite") * curve(time(secs(0.36)), (0, 0.8), (0.28, 1.0), (0.36, 0.0))
    taut = sung(I.solo_strings, [(0.0, 0.10, 67, 0.7), (0.10, 0.55, 79, 0.8)], "kite", players=2, bright=1.2)
    cloth = whoosh(d, [(0, 700), (0.35, 1200), (d, 900)], [(0, 0.6), (0.3, 1.0), (d, 0)], 0.7, "kite") * flutter(n, 13.0 + 12.0 * t, 0.85, 2.0)
    pluck = _band_snap(196.0, 0.42, 0.35, "kite", 0.02)
    return ring(mix((0, 0.50, run), (0.27, 0.42, taut), (0, 0.68, cloth), (0.26, 0.30, pluck), (0, 0.4, thud(170.0, 0.06, 0.4))), "plate", 0.07, 0.25)


@sound(-12.5)
def headline():
    """Extra! Extra! A newspaper slaps open, two muted trumpets, and the bell of the typewriter."""
    fwap = mix((0, 0.9, dab(0.035, "fwap", ("bp", 950.0, 0.45), ("lp", 4800.0), t60=0.05)), (0, 0.6, thud(128.0, 0.09, 0.6)), (0.0, 1.3, crumple(0.34, [(0, 1700), (0.08, 700), (0.34, 0)], "headline")),
               (0.02, 0.5, whoosh(0.3, [(0, 1700), (0.3, 900)], [(0, 1), (0.3, 0)], 0.7, "headline")))
    horns = [sung(I.brass, [(0.0, 0.10, a, 0.8), (0.125, 0.42, b, 0.95)], ("headline", a), bright=1.25) for a, b in ((67, 72), (62, 67), (74, 79))]
    bell = mix((0, 1.0, note(I.celesta, 96, 0.9, 0.6)), (0, 0.7, note(I.music_box, 91, 0.8, 0.6)))
    keys = mix(*[(0.045 * j, 0.7, I.tick(0.7, j, f=1650.0 + 120 * (j % 2))) for j in range(4)])
    return ring(mix((0, 0.85, fwap), *[(0.075, 0.36, h) for h in horns], (0.205, 0.42, bell), (0.40, 0.30, keys)), "plate", 0.09, 0.3)


@sound(-14.5)
def magnet():
    """It hums, and every paper clip in the street starts to listen."""
    d = 0.95
    n = secs(d)
    t = time(n)
    pull = 5.0 + 17.0 * np.clip(t / 0.6, 0, 1) ** 1.5
    hum = sum(a * np.sin(TAU * turn(f * (1.0 + 0.06 * np.clip(t / 0.5, 0, 1)), n) + p) for f, a, p in ((98.0, 0.42, 0), (98.6, 0.36, 1), (196.0, 0.50, 0.4), (294.0, 0.42, 2.0), (392.8, 0.34, 1), (588.0, 0.22, 0.2), (785.0, 0.12, 0.9)))
    hum = hot(hum * (0.62 + 0.38 * np.cos(TAU * turn(pull))) * curve(t, (0, 0.35), (0.03, 0.7), (0.34, 1.0), (0.6, 0.7), (d, 0)), 2.0, 0.2)
    r = rng("magnet")
    clips = []
    a = 0.05
    for j in range(8):
        clips.append((a, 0.35 + 0.08 * j, modes(secs(0.10), np.array([1980, 3010, 4270, 5650]) * r.uniform(0.85, 1.25), [0.3, 0.26, 0.16, 0.08], [0.06, 0.045, 0.03, 0.02], r.uniform(0, 6, 4))))
        a += 0.105 * 0.82 ** j
    clack = mix((0, 0.8, I.can(0.8, 3, tone=1.25)), (0, 0.5, I.tap(0.9, 2, f=520.0)))
    return mix((0, 0.62, hum), (0, 0.60, mix(*clips)), (a, 0.34, clack))


@sound(-15)
def lantern():
    """A match, a small flame, and then you weigh almost nothing."""
    d = 1.35
    n = secs(d)
    t = time(n)
    scratch = whoosh(0.16, [(0, 2600), (0.16, 4300)], [(0, 1.0), (0.11, 0.9), (0.16, 0)], 0.5, "match") * (0.6 + 0.4 * rng("match").random(secs(0.16)))
    flame = whoosh(d, [(0, 420), (0.18, 900), (0.5, 520), (d, 300)], [(0, 0), (0.10, 0.15), (0.17, 1.0), (0.34, 0.45), (d, 0)], 0.8, "flame") * (1 + 0.4 * filt(rng("flame").standard_normal(n), ("lp", 14.0, 0.7)) * 25.0)
    glow = mix(*[(0.12 + 0.05 * j, 0.5, note(I.choir, m, 0.7, 0.75, j, attack=0.22, release=0.5, aah=0.7)) for j, m in enumerate((60, 67, 74, 79))])
    chime = mix((0.20, 0.8, note(I.glass, 79, 0.6, 0.8)), (0.32, 0.8, note(I.glass, 86, 0.6, 0.8, 1)))
    return ring(mix((0, 0.36, scratch), (0, 0.46, flame), (0, 0.95, glow), (0, 0.62, chime), (0.02, 0.6, crumple(0.25, [(0, 600), (0.25, 0)], "lantern", long=2.0))), "hall", 0.12, 0.4)


@sound(-12)
def bolt():
    """Electric ink: a fat blue spark, a splash, and everything hums a little higher than before."""
    d = 0.85
    n = secs(d)
    t = time(n)
    r = rng("bolt")
    steps = np.repeat(r.uniform(0.5, 1.5, n // 380 + 1), 380)[:n]
    buzz = np.zeros(n)
    f = 96.0 * steps * (1.0 + 0.8 * np.exp(-t / 0.05))
    p = np.mod(turn(f), 1.0)
    buzz = (np.exp(-p * 7.0) - 0.14) * (0.5 + 0.5 * r.standard_normal(n))
    buzz = filt(buzz, ("bp", 1500.0, 0.5), ("lp", 5200.0), ("hp", 300.0)) * curve(t, (0, 1.0), (0.05, 0.9), (0.15, 0.35), (0.19, 0.7), (0.24, 0.2), (0.32, 0.4), (0.42, 0.0), (d, 0))
    crack = mix((0, 1.0, dab(0.05, "bolt", ("lp", 5200.0, 0.6), ("peak", 1200.0, 0.8, 4.0), t60=0.05)), (0, 0.9, thud(105.0, 0.13, 1.6, 0.012)))
    up = 196.0 * 2.0 ** (2.0 * np.clip(t / 0.45, 0, 1) ** 0.7)
    charge = (np.sin(TAU * turn(up)) + 0.5 * np.sin(2 * TAU * turn(up * 1.004)) + 0.25 * np.sin(3 * TAU * turn(up))) * curve(t, (0, 0), (0.06, 0.6), (0.38, 1.0), (d, 0)) * (0.75 + 0.25 * np.sin(TAU * 27.0 * t))
    return edges(hot(mix((0, 0.8, crack), (0, 1.35, buzz), (0.0, 0.13, charge), (0.02, 0.6, wet(0.20, "bolt", 500.0, 1900.0, 130.0)), (0.40, 0.10, glints(0.2, 6, "bolt"))), 1.1, 0.05), 0.0002, 0.06)


@sound(-13)
def gear():
    """Eight quick teeth, and the spring is full."""
    parts = []
    a = 0.0
    for j in range(9):
        parts.append((a, 0.55 + 0.05 * j, mix((0, 1.0, I.tick(0.95, j, f=1250.0 * 1.045 ** j)), (0, 0.8, I.tap(0.7, j, f=430.0 * 1.045 ** j)))))
        a += 0.050 * 0.95 ** j
    coil = sweep(_band_snap(147.0, 0.40, 0.25, "gear", 0.06), "hp", np.full(secs(0.40), 90.0))
    air = whoosh(0.4, [(0, 700), (0.12, 2000), (0.4, 1000)], [(0, 0.4), (0.07, 1.0), (0.4, 0)], 0.7, "gear")
    return mix(*parts, (a, 0.62, coil), (a, 0.55, thud(110.0, 0.13, 0.8)), (a, 0.42, air), (a, 0.40, I.can(0.7, 2, tone=1.1)))


@sound(-10)
def comet():
    """Hold on."""
    d = 1.9
    n = secs(d)
    t = time(n)
    boom = mix((0, 1.0, thud(48.0, 0.62, 1.5, 0.05)), (0, 0.6, dab(0.12, "comet", ("lp", 2200.0, 0.6), t60=0.14)), (0, 0.4, I.crash(1.0, 3, length=1.8)))
    roar = whoosh(d, [(0, 260), (0.22, 950), (0.6, 620), (d, 260)], [(0, 0.35), (0.16, 1.0), (0.55, 0.7), (1.2, 0.25), (d, 0)], 0.85, "comet") * (1 + 0.35 * filt(rng("comet").standard_normal(n), ("lp", 26.0, 0.7)) * 18.0)
    hiss = whoosh(d, [(0, 2400), (0.24, 5200), (d, 2600)], [(0, 0.3), (0.18, 1.0), (0.7, 0.42), (d, 0)], 0.5, "comet hiss")
    tail = []
    for j, m in enumerate((103, 98, 96, 91, 86, 84, 79, 74)):
        tail += [(0.10 + 0.085 * j, 0.9 - 0.07 * j, note(I.glass, m, 0.75, 0.7, j)), (0.10 + 0.085 * j, 0.4, note(I.celesta, m, 0.7, 0.5, j))]
    y = mix((0, 1.0, boom), (0, 0.62, roar), (0, 0.16, hiss), (0, 0.56, mix(*tail)), (0.1, 0.12, glints(1.3, 34, "comet")))
    return ring(hot(y, 1.2, 0.05), "hall", 0.10, 0.4)[:secs(2.1)]


# --- loops ------------------------------------------------------------------------------------------------------------

def _loop_noise(n, *key):
    return noise(n, "loop", *key)


@sound(-19, loop=True)
def wind():
    """Air along paper. No single thing in it may be recognised, or one hears it come round."""
    n = secs(4.0)
    x = _loop_noise(n, "wind")
    y = circ(x, ("hp", 110.0), ("lp", 1500.0, 0.6), ("peak", 560.0, 0.8, 6.0)) * (1.0 + 0.16 * slow(n, 1.3, "wind", parts=6))
    top = circ(_loop_noise(n, "wind top"), ("bp", 2700.0, 0.5), ("lp", 6000.0)) * (1.0 + 0.22 * slow(n, 2.1, "wind2", parts=6))
    edge = 1.0 + 0.10 * np.sin(TAU * (np.arange(n) / n * 92 + 1.6 * slow(n, 0.8, "wind3")))
    return y * 0.55 + top * 0.16 * edge


@sound(-17, loop=True)
def fire():
    """A sparkler on the tail."""
    n = secs(3.0)
    k = np.arange(n) / n
    lick = 1.0 + 0.32 * slow(n, 11.0, "fire", parts=9) + 0.18 * np.sin(TAU * (54 * k + 0.9 * slow(n, 2.0, "fire3")))
    low = circ(_loop_noise(n, "fire low"), ("hp", 90.0), ("lp", 420.0, 0.7)) * 1.2
    mid = circ(_loop_noise(n, "fire mid"), ("bp", 1100.0, 0.5)) * 0.34
    top = circ(_loop_noise(n, "fire top"), ("bp", 4300.0, 0.6), ("lp", 8000.0)) * 0.20
    y = (low + mid) * lick + top * (0.8 + 0.4 * lick)
    q = rng("fire sparks")
    out = y * 0.5
    for j in range(150):
        m = int(q.uniform(40, 420))
        s = q.standard_normal(m) * np.exp(-np.arange(m) / (m / 5.0)) * min(q.lognormal(-1.9, 0.8), 0.75)
        s = filt(np.concatenate([s, np.zeros(200)]), ("bp", float(np.exp(q.uniform(np.log(900), np.log(5200)))), 0.9))
        at = int(q.integers(n))
        np.add.at(out, (at + np.arange(len(s))) % n, s * 0.9)
    return out


@sound(-17.5, loop=True)
def surf():
    """The great cellophane wave: foam, crackle, and the weight of it underneath."""
    n = secs(4.0)
    k = np.arange(n) / n
    roll = 0.80 + 0.20 * np.sin(TAU * 2 * k) + 0.10 * slow(n, 1.8, "surf", parts=5)
    foam = circ(_loop_noise(n, "foam"), ("hp", 700.0), ("lp", 5200.0, 0.6), ("peak", 2400.0, 0.7, 3.0)) * 0.42 * roll
    deep = circ(_loop_noise(n, "deep"), ("hp", 70.0), ("lp", 330.0, 0.6)) * 1.0 * (1.5 - roll * 0.6)
    q = rng("surf foil")
    out = foam + deep * 0.8
    for j in range(420):
        m = int(q.uniform(20, 160))
        f = np.exp(q.uniform(np.log(1800), np.log(6800)))
        s = np.sin(TAU * f * np.arange(m) / SR + q.uniform(0, 6)) * np.exp(-np.arange(m) / (m / 4.5)) * min(q.lognormal(-1.9, 0.8), 1.0)
        at = int(q.integers(n))
        np.add.at(out, (at + np.arange(m)) % n, s)
    return out


# --- buttons, stamps, paper --------------------------------------------------------------------------------------------

@sound(-31)
def hover():
    """The edge of a fingernail."""
    return mix((0, 1.0, I.tap(0.35, 1, f=930.0)[:secs(0.05)]), (0, 0.35, dab(0.012, "hover", ("bp", 2400.0, 0.7), ("lp", 5000.0))))


def _push(f, v, key):
    """A square of thick card pressed down until it touches."""
    return mix((0, 0.75, I.tap(v, key, f=f)), (0, 0.55, thud(f * 0.52, 0.055, 0.35, 0.010)), (0, 0.55 * v, dab(0.007, ("push", key), ("bp", 2300.0, 0.6), ("lp", 6000.0))),
               (0.002, 0.35, crumple(0.03, [(0, 900), (0.03, 0)], "push", key)))


@sound(-16.5)
def click():
    """Down, and up again."""
    return mix((0, 1.0, _push(262.0, 1.0, 1)), (0.062, 0.42, _push(392.0, 0.7, 2)))


@sound(-18.5)
def back():
    """The same button, going home."""
    return mix((0, 0.8, _push(349.0, 0.85, 3)), (0.070, 0.75, _push(220.0, 0.85, 4)))


@sound(-18)
def deny():
    """Mm-mm."""
    def hum(f, d):
        n = secs(d)
        t = time(n)
        q = turn(f * (1.0 - 0.06 * t / d + 0.05 * np.exp(-t / 0.02)))
        return (np.sin(TAU * q) + 0.60 * np.sin(2 * TAU * q + 0.3) + 0.32 * np.sin(3 * TAU * q) + 0.12 * np.sin(4 * TAU * q)) * rise(t, 0.004) * np.clip((d - t) / (d * 0.55), 0, 1) ** 1.3
    return filt(mix((0, 0.70, hum(174.6, 0.11)), (0, 0.40, I.tap(0.6, 2, f=210.0)), (0.130, 0.80, hum(146.8, 0.17)), (0.130, 0.40, I.tap(0.7, 3, f=178.0))), ("lp", 1900.0, 0.6))


def _stamp(size=1.0, key="stamp"):
    """Rubber, ink, wood. The hand comes down hard, stays for a moment, and the rubber lets go of the paper."""
    slam = mix((0, 1.05, thud(56.0 * size ** -0.5, 0.26, 1.1, 0.016, 1.8)), (0, 0.88, table(0.38, size, key)), (0, 0.36, thud(31.0, 0.20, 1.0, 0.03)),
               (0, 1.75, dab(0.040, (key, "rubber"), ("bp", 560.0, 0.45), ("lp", 2800.0), t60=0.034)), (0, 1.15, dab(0.011, (key, "edge"), ("bp", 1900.0, 0.5), ("lp", 7000.0))),
               (0, 0.42, modes(secs(0.08), [880.0, 1390.0, 2240.0], [0.5, 0.35, 0.2], [0.05, 0.035, 0.02], [0.9, 1.0, 0.8])))
    squelch = wet(0.10, key, 420.0, 1700.0, 260.0) + 0.8 * whoosh(0.10, [(0, 700), (0.05, 1500), (0.10, 850)], [(0, 0), (0.012, 1), (0.05, 0.6), (0.10, 0)], 0.35, key)
    lift = mix((0, 0.9, wet(0.05, (key, "lift"), 900.0, 2600.0, 200.0)), (0.012, 0.35, zip_(0.045, [(0, 210), (0.045, 420)], [(0, 1300), (0.045, 2500)], key, sharp=7.0)), (0.044, 0.30, I.pok(0.6, 2, m=69.0)))
    pencils = mix(*[(a, g, modes(secs(0.12), [f, f * 1.62, f * 2.4], [0.3, 0.2, 0.1], [0.05, 0.03, 0.02], [0, 1, 2])) for a, g, f in ((0.021, 1.0, 1240.0), (0.047, 0.6, 1530.0), (0.071, 0.4, 1180.0), (0.112, 0.25, 1610.0))])
    return slam, squelch, lift, pencils


@sound(-9.0)
def stamp():
    """The postmark. The whole table feels it."""
    slam, squelch, lift, pencils = _stamp()
    body = mix((0, 1.0, slam), (0.006, 0.62, squelch), (0, 0.055, pencils))
    y = ring(hot(body, 1.15, 0.06), "room", 0.20, 0.36)
    return mix((0, 1.0, y), (0.150, 0.26, lift))


@sound(-19)
def print_():
    """One line on the receipt: seven needles, and the wheel moves on."""
    d = 0.075
    n = secs(d)
    t = time(n)
    p = np.mod(turn(np.full(n, 187.0)), 1.0)
    head = filt((np.exp(-p * 9.0) - 0.11) * (0.55 + 0.45 * rng("print").standard_normal(n)), ("bp", 1750.0, 0.55), ("lp", 4800.0)) * curve(t, (0, 1), (0.055, 0.85), (d, 0)) * (0.7 + 0.3 * np.sign(np.sin(TAU * 41.0 * t)))
    return mix((0, 1.5, head), (0, 0.35, I.tap(0.5, 1, f=370.0)), (0.078, 0.85, I.tick(0.9, 2, f=1450.0)), (0.078, 0.45, I.tap(0.6, 2, f=300.0)), (0.02, 0.35, crumple(0.09, 500.0, "print")))


@sound(-23)
def tick():
    """A bead on a counting frame."""
    y = modes(secs(0.07), [1046.5, 2093.0 * 1.31, 523.2], [0.5, 0.16, 0.2], [0.045, 0.018, 0.035], [0, 0.5, 0])
    return mix((0, 1.0, y * rise(time(len(y)), 0.0006)), (0, 0.35, dab(0.004, "tick", ("bp", 3200.0, 0.8))))


@sound(-11)
def best():
    """Further than ever before."""
    tune = [(0.0, 0.10, 67, .75), (0.125, 0.10, 72, .8), (0.25, 0.10, 74, .85), (0.375, 0.26, 79, .95), (0.70, 1.0, 84, 1.0)]
    under = [(0.0, 0.10, 60, .7), (0.125, 0.10, 67, .7), (0.25, 0.10, 67, .8), (0.375, 0.26, 74, .85), (0.70, 1.0, 79, .9)]
    root = [(0.375, 0.26, 55, .8), (0.70, 1.0, 60, .95)]
    horns = mix((0, 1.0, sung(I.brass, tune, "best 1", bright=1.2)), (0, 0.72, sung(I.brass, under, "best 2")), (0.375, 0.62, sung(I.brass, root, "best 3")))
    bells = []
    for j, (a, _, m, v) in enumerate(tune):
        bells += [(a, 0.8 * v, note(I.music_box, m + 12, 0.85, 0.5, j)), (a, 0.35 * v, note(I.glass, m + 12, 0.7, 0.6, j))]
    for j, m in enumerate((91, 96, 98, 103)):
        bells.append((0.80 + 0.075 * j, 0.6 - 0.08 * j, note(I.music_box, m, 0.8, 0.6, j)))
    roll = mix(*[(a, v, I.tom(v, j, f=f, length=0.2)) for j, (a, v, f) in enumerate(((0, .6, 131), (0.125, .6, 131), (0.25, .7, 131), (0.375, .9, 98), (0.50, .4, 98), (0.5625, .5, 98), (0.625, .7, 98), (0.70, 1.0, 65.4)))])
    top = mix((0.70, 0.75, I.crash(1.0, 1, length=1.4)), (0.70, 0.55, I.kick(1.0, 1, low=49.0, length=0.35)), (0.72, 0.16, glints(0.8, 22, "best")))
    return ring(hot(mix((0, 0.60, horns), (0, 0.50, mix(*bells)), (0, 0.55, roll), (0, 0.75, top)), 1.1, 0.05), "plate", 0.11, 0.4)[:secs(2.05)]


@sound(-13)
def payout():
    """A handful of chocolate coins lands on the desk."""
    r = rng("payout")
    pool = [84, 86, 91, 96, 98]
    parts = []
    a = 0.0
    for j in range(15):
        m = pool[int(r.integers(5))]
        v = r.uniform(0.5, 1.0) * (1.0 - 0.45 * a / 0.8)
        f = float(hz(m)) * r.uniform(0.996, 1.004)
        c = _pling(f, 0.26) + 0.10 * modes(secs(0.26), [f * 1.52, f * 2.62], [1, 0.6], [0.06, 0.04], [0, 1])
        parts += [(a, 0.60 * v, c), (a, 0.30 * v, I.tap(v, j, f=380.0 * r.uniform(0.85, 1.2))), (a + r.uniform(0.028, 0.05), 0.22 * v, c)]
        a += (0.028 + 0.050 * (j / 14.0) ** 1.6) * r.uniform(0.7, 1.35)
    foil = crumple(0.8, [(0, 700), (0.35, 420), (0.8, 0)], "payout", lo=1800.0, hi=6500.0, heavy=0.6)
    return ring(mix((0, 0.8, mix(*parts)), (0, 0.42, foil), (0, 0.28, table(0.2, 0.8, "payout"))), "box", 0.10, 0.1)


@sound(-16.5)
def map_():
    """Three folds of a very big map, and the flat of the hand."""
    parts = []
    for j, (a, v) in enumerate(((0.0, 1.0), (0.30, 0.8), (0.55, 0.92))):
        d = 0.32
        n = secs(d)
        t = time(n)
        sail = whoosh(d, [(0, 600), (0.09, 1250), (d, 500)], [(0, 0.55), (0.05, 1.0), (0.16, 0.45), (d, 0)], 0.75, "map", j) * flutter(n, 34.0 - 40.0 * t, 0.4)
        parts += [(a, 0.62 * v, sail), (a + 0.045, 0.62 * v, thud(104.0 + 16 * j, 0.12, 0.5, 0.02)), (a, 1.25 * v, crumple(d, [(0, 700), (0.05, 1500), (0.13, 520), (d, 60)], "map", j, lo=700.0, hi=6000.0, heavy=1.1, long=1.3)),
                  (a + 0.045, 0.5 * v, dab(0.03, ("map", j), ("bp", 1100.0, 0.5), ("lp", 4500.0)))]
    parts.append((0.84, 0.36, whoosh(0.36, [(0, 1500), (0.18, 2400), (0.36, 1700)], [(0, 0.2), (0.12, 1.0), (0.36, 0)], 0.6, "map hand")))
    return mix(*parts)


@sound(-17.5)
def step():
    """A wooden piece on a paper board."""
    y = modes(secs(0.11), [523.3, 1184.0, 1893.0, 262.0], [0.55, 0.24, 0.10, 0.36], [0.075, 0.035, 0.02, 0.07], [0, 0.6, 0.2, 0])
    return mix((0, 0.9, y * rise(time(len(y)), 0.0007)), (0, 0.45, dab(0.012, "step", ("bp", 1500.0, 0.6), ("lp", 5000.0))), (0, 0.35, thud(140.0, 0.06, 0.3)), (0.004, 0.6, crumple(0.06, [(0, 700), (0.06, 0)], "step")))


@sound(-12)
def unlock():
    """Somewhere in the dark a big switch is thrown, and window after window a new part of the city lights up."""
    switch = mix((0, 0.8, I.can(0.6, 4, tone=0.55)), (0, 0.9, thud(74.0, 0.22, 1.2)), (0, 0.5, table(0.25, 1.0, "unlock")), (0, 0.5, dab(0.012, "unlock", ("bp", 2300.0, 0.6), ("lp", 7000.0))), (0.052, 0.4, I.tick(0.9, 3, f=1400.0)))
    stairs = []
    for j, m in enumerate((60, 62, 67, 72, 74, 79, 84, 86, 91, 96)):
        a = 0.17 + 0.105 * j
        v = 0.55 + 0.045 * j
        stairs += [(a, v, note(I.glass, m + 12, 0.75, 1.0, j)), (a, 0.62 * v, note(I.music_box, m + 12, 0.8, 0.8, j)), (a, 0.55 * v, note(I.kalimba, m, 0.85, 0.6, j))]
        stairs.append((a, 0.05 * v, dab(0.02, ("lamp", j), ("bp", 3000.0, 1.0))))
    people = mix(*[(0.30 + 0.12 * j, 0.5, note(I.choir, m, 0.8, 1.55 - 0.12 * j, j, attack=0.55, release=0.75, aah=0.9)) for j, m in enumerate((60, 67, 72, 74, 79))])
    horn = sung(I.brass, [(0.0, 0.30, 67, 0.6), (0.30, 1.0, 72, 0.85)], "unlock", bright=0.9)
    rush = whoosh(1.35, [(0, 380), (1.2, 3600), (1.35, 4200)], [(0, 0), (0.9, 0.5), (1.22, 1.0), (1.35, 0)], 0.7, "unlock")
    land_ = mix((0, 0.8, I.crash(0.9, 4, length=1.7)), (0, 0.6, I.kick(0.9, 3, low=46.0, length=0.45)))
    return ring(mix((0, 0.85, switch), (0, 0.42, mix(*stairs)), (0, 0.46, people), (0.92, 0.34, horn), (0.0, 0.26, rush), (1.22, 0.55, land_), (1.2, 0.16, glints(1.2, 34, "unlock", t60=0.22))), "hall", 0.17, 0.8)[:secs(3.25)]


@sound(-15)
def shop():
    """The shutter rattles up, bumps, and the bell over the door has something to say."""
    parts = []
    a = 0.0
    r = rng("shop")
    for j in range(17):
        v = 0.55 + 0.45 * r.random()
        parts.append((a, v, mix((0, 0.6, I.can(0.55, j, tone=0.50 * 1.028 ** j)), (0, 0.55, I.tap(0.7, j, f=205.0 * 1.030 ** j)), (0, 0.18, dab(0.014, ("slat", j), ("bp", 2100.0, 0.6), ("lp", 5000.0))))))
        a += 0.052 * 0.955 ** j
    stop = mix((0, 0.9, thud(92.0, 0.15, 0.8)), (0, 0.8, table(0.2, 0.9, "shop")), (0, 0.5, I.can(0.8, 3, tone=0.62)))
    bell = mix(*[(b, v, mix((0, 1.0, note(I.music_box, m, 0.95, 0.8, j)), (0, 0.55, note(I.celesta, m, 0.9, 0.8, j)))) for j, (b, v, m) in enumerate(((0, 1.0, 96), (0.105, 0.72, 91), (0.215, 0.62, 96), (0.36, 0.30, 91)))])
    return ring(mix((0, 1.05, mix(*parts)), (a + 0.01, 0.70, stop), (a + 0.09, 0.42, bell)), "box", 0.14, 0.15)


@sound(-12)
def buy():
    """Stamped, paid, yours. The big stamp plays along, so this one is mostly the reward."""
    slam, squelch, lift, pencils = _stamp(0.82, "buy")
    till = mix((0.055, 0.55, I.can(0.7, 1, tone=1.35)), (0.075, 0.5, I.tick(0.9, 2, f=1900.0)))
    pay = []
    for j, (a, m) in enumerate(((0.085, 84), (0.165, 91), (0.245, 96))):
        pay += [(a, 0.8 + 0.1 * j, note(I.music_box, m, 0.9, 0.5, j)), (a, 0.45, _pling(float(hz(m)), 0.4)), (a, 0.35, note(I.kalimba, m, 0.85, 0.4, j))]
    return ring(mix((0, 0.42, hot(slam, 1.2)), (0.004, 0.25, squelch), (0, 0.42, till), (0, 0.66, mix(*pay)), (0.25, 0.10, glints(0.3, 9, "buy"))), "plate", 0.07, 0.25)


@sound(-10.5)
def maxed():
    """The last level. There is a little parade."""
    slam, squelch, _, _ = _stamp(1.0, "maxed")
    run = []
    for j, m in enumerate((72, 74, 79, 84, 86, 91, 96)):
        a = 0.08 + 0.068 * j
        run += [(a, 0.62 + 0.05 * j, note(I.music_box, m, 0.85, 0.5, j)), (a, 0.5, note(I.kalimba, m, 0.85, 0.4, j)), (a, 0.22, note(I.glass, m, 0.7, 0.6, j))]
    horns = mix(*[(0.56, g, sung(I.brass, [(0.0, 0.12, a, 0.85), (0.14, 0.85, b, 1.0)], ("maxed", b), bright=1.1)) for a, b, g in ((67, 72, 1.0), (62, 67, 0.8), (74, 79, 0.9), (55, 60, 0.7))])
    drums = mix(*[(a, v, I.tom(v, j, f=f, length=0.2)) for j, (a, v, f) in enumerate(((0.34, .4, 131), (0.42, .5, 131), (0.49, .6, 131), (0.56, .85, 98), (0.70, 1.0, 65.4)))])
    end = mix((0.70, 0.7, I.crash(1.0, 2, length=1.2)), (0.70, 0.13, glints(0.7, 20, "maxed")), *[(0.70 + 0.07 * j, 0.5, note(I.music_box, m, 0.8, 0.6, j)) for j, m in enumerate((96, 98, 103))])
    return ring(hot(mix((0, 0.55, hot(slam, 1.3)), (0.004, 0.3, squelch), (0, 0.46, mix(*run)), (0, 0.46, horns), (0, 0.5, drums), (0, 0.8, end)), 1.1, 0.05), "plate", 0.10, 0.35)[:secs(1.9)]


@sound(-18)
def sheet():
    """A page is turned."""
    d = 0.42
    n = secs(d)
    t = time(n)
    y = whoosh(d, [(0, 1100), (0.16, 3000), (0.27, 2100), (d, 1000)], [(0, 0.35), (0.03, 0.5), (0.17, 1.0), (0.29, 0.5), (d, 0)], 0.65, "sheet") * flutter(n, 26.0 + 20.0 * t, 0.35)
    fall_ = mix((0, 0.5, dab(0.02, "sheet", ("bp", 1500.0, 0.5), ("lp", 5000.0))), (0, 0.35, thud(172.0, 0.05, 0.4)))
    return mix((0, 0.8, y), (0, 0.8, crumple(d, [(0, 900), (0.1, 420), (0.24, 700), (d, 0)], "sheet")), (0.275, 0.55, fall_), (0, 0.4, dab(0.008, "sheet edge", ("bp", 2500.0, 0.7))))


@sound(-18)
def peel():
    """A sticker comes off, faster and faster, and lets go."""
    d = 0.30
    y = zip_(d, [(0, 65), (0.18, 170), (d, 380)], [(0, 1000), (d, 3300)], "peel", sharp=6.0) * curve(time(secs(d)), (0, 0.65), (0.2, 1.0), (d - 0.01, 0.9), (d, 0))
    return mix((0, 0.85, y), (0, 0.16, crumple(d, [(0, 700), (d, 900)], "peel", hi=5500.0)), (d - 0.012, 0.42, I.pok(0.7, 1, m=74.0)), (0, 0.25, dab(0.008, "peel", ("bp", 1800.0, 0.7))))


@sound(-12)
def award():
    """A commemorative stamp for the album: a soft thump and four gold notes."""
    slam, squelch, _, _ = _stamp(0.9, "award")
    bells = []
    for j, (a, m, v) in enumerate(((0.050, 84, .8), (0.135, 86, .75), (0.220, 91, .85), (0.340, 96, 1.0))):
        bells += [(a, v, note(I.music_box, m, 0.9, 0.8, j)), (a, 0.5 * v, note(I.glass, m, 0.75, 1.0, j)), (a, 0.4 * v, note(I.kalimba, m, 0.85, 0.5, j))]
    warm_ = mix((0.32, 0.6, note(I.choir, 72, 0.7, 0.45, 1, attack=0.12, release=0.5, aah=0.8)), (0.32, 0.5, note(I.choir, 79, 0.7, 0.45, 2, attack=0.12, release=0.5, aah=0.8)))
    return ring(mix((0, 0.44, slam), (0.004, 0.22, squelch), (0, 0.62, mix(*bells)), (0, 0.20, warm_), (0.34, 0.14, glints(0.6, 18, "award"))), "plate", 0.12, 0.45)


@sound(-25)
def type_():
    """One letter, written by a machine that does not want to wake anybody."""
    return mix((0, 0.8, I.tap(0.7, 1, f=345.0)[:secs(0.07)]), (0, 0.45, I.tick(0.6, 1, f=1500.0)), (0, 0.35, dab(0.006, "type", ("bp", 2300.0, 0.7), ("lp", 5000.0))))


@sound(-18)
def fold():
    """A crease, pressed flat with the nail."""
    d = 0.23
    n = secs(d)
    line = whoosh(d, [(0, 1500), (0.15, 3700), (d, 2500)], [(0, 0.5), (0.02, 0.75), (0.13, 1.0), (d, 0)], 0.5, "fold") * (0.75 + 0.25 * np.sin(TAU * turn(np.linspace(130.0, 330.0, n))))
    return mix((0, 0.8, line), (0, 1.2, crumple(d, [(0, 1500), (0.03, 700), (0.16, 420), (d, 0)], "fold", lo=1200.0)), (0.165, 0.42, I.tap(0.7, 4, f=365.0)), (0, 0.4, dab(0.008, "fold", ("bp", 2100.0, 0.6))))


@sound(-14)
def bell():
    """One tooth of the comb: C5. The title is eight of these."""
    y = note(I.music_box, 72, 0.85, 1.6, 0)
    return ring(mix((0, 1.0, y), (0, 0.18, note(I.glass, 72, 0.5, 1.0, 0))), "plate", 0.05, 0.2)


@sound(-16.5)
def pop():
    """Up it comes."""
    n = secs(0.13)
    t = time(n)
    f = 330.0 * 2.0 ** (1.3 * (1 - np.exp(-t / 0.028)))
    y = (np.sin(TAU * turn(f)) + 0.22 * np.sin(2 * TAU * turn(f))) * rise(t, 0.0015) * fall(t, 0.10)
    return mix((0, 0.8, y), (0, 0.4, dab(0.010, "pop", ("bp", 1300.0, 0.6), ("lp", 5000.0))), (0, 0.35, I.tap(0.7, 2, f=300.0)), (0.004, 0.4, crumple(0.06, [(0, 700), (0.06, 0)], "pop")))


@sound(-13)
def confetti():
    """Party popper: a dull bang, then a hundred bits of paper that are in no hurry."""
    bang = mix((0, 0.9, dab(0.05, "popper", ("lp", 3600.0, 0.6), ("peak", 800.0, 0.8, 4.0), t60=0.05)), (0, 0.9, thud(128.0, 0.12, 1.2)), (0, 0.4, I.pok(1.0, 3, m=55.0)))
    d = 1.4
    n = secs(d)
    t = time(n)
    puff_ = whoosh(d, [(0, 2100), (0.12, 3300), (d, 1700)], [(0, 0.8), (0.03, 1.0), (0.16, 0.35), (0.6, 0.12), (d, 0)], 0.75, "confetti")
    bits = crumple(d, [(0, 0), (0.04, 700), (0.35, 420), (0.9, 150), (d, 0)], "confetti", lo=1700.0, hi=8000.0, heavy=0.7)
    return ring(mix((0, 0.9, bang), (0, 0.42, puff_), (0, 1.0, bits), (0.08, 0.13, glints(1.0, 26, "confetti"))), "plate", 0.05, 0.2)


# --- residents ----------------------------------------------------------------------------------------------------------

@sound(-21)
def purr():
    """The cat on the roof. In, out, in, out."""
    d = 2.2
    n = secs(d)
    t = time(n)
    breath = 0.5 - 0.5 * np.cos(TAU * t / (d / 2))
    out = np.mod(t / (d / 2), 1.0)
    rate = 24.0 + 2.5 * np.sin(TAU * t / (d / 2)) + 0.8 * filt(rng("purr").standard_normal(n), ("lp", 6.0, 0.7)) * 30.0
    p = np.mod(turn(rate), 1.0)
    puffs = np.exp(-p * 5.5) * np.minimum(p * 30.0, 1.0)
    x = rng("purr2").standard_normal(n)
    y = filt(x * puffs, ("bp", 235.0, 0.9)) * 1.6 + filt(x * puffs, ("bp", 620.0, 0.8)) * 0.42 + filt(x * puffs, ("bp", 1500.0, 0.7)) * 0.10
    y += np.sin(TAU * turn(rate * 4.0)) * puffs * 0.10
    return edges(y * (0.25 + 0.75 * breath ** 0.8) * (0.8 + 0.2 * np.cos(TAU * out)), 0.05, 0.18)


@sound(-13)
def strike():
    """The clock tower. Its bell is the lid of a pot the size of a bus."""
    n = secs(2.5)
    t = time(n)
    f = float(hz(60))
    fs = f * np.array([0.5, 1.0, 1.003, 1.19, 1.5, 2.0, 2.007, 2.52, 3.01, 4.03, 5.2])
    y = modes(n, fs, [0.24, 0.40, 0.24, 0.26, 0.20, 0.44, 0.26, 0.20, 0.20, 0.13, 0.08], [2.9, 2.5, 2.3, 1.8, 1.7, 2.0, 1.8, 1.1, 1.0, 0.7, 0.4], rng("strike").uniform(0, 0.8, 11))
    hammer = mix((0, 0.7, dab(0.03, "hammer", ("bp", 900.0, 0.5), ("lp", 4500.0))), (0, 0.6, thud(98.0, 0.16, 0.7)), (0, 0.35, I.can(0.8, 1, tone=0.8)))
    works = mix((0.42, 0.5, I.ratchet(0.7, 2, teeth=5, speed=0.05, f=900.0)))
    return ring(mix((0, 0.9, y * rise(t, 0.0012)), (0, 0.6, hammer), (0, 0.06, works)), "hall", 0.14, 0.3)[:secs(2.6)]


@sound(-14)
def spout():
    """The bottle whale breathes out."""
    d = 1.45
    n = secs(d)
    t = time(n)
    jet = whoosh(d, [(0, 700), (0.10, 1900), (0.45, 1500), (d, 700)], [(0, 0.55), (0.07, 1.0), (0.42, 0.75), (0.8, 0.25), (d, 0)], 0.75, "spout") * (1 + 0.3 * filt(rng("spout").standard_normal(n), ("lp", 40.0, 0.7)) * 14.0)
    neck = whoosh(d, [(0, 196), (0.3, 208), (d, 185)], [(0, 0.5), (0.1, 1.0), (0.5, 0.5), (1.0, 0)], 0.05, "neck", win=2048)
    drops = np.zeros(n)
    q = rng("drops")
    for j in range(46):
        a = secs(0.28 + 1.0 * q.beta(1.6, 2.2))
        m = secs(q.uniform(0.012, 0.030))
        s = np.sin(TAU * turn(q.uniform(700, 2300) * (1.0 + 0.7 * np.linspace(0, 1, m) ** 2))) * np.sin(np.pi * np.arange(m) / m) * q.uniform(0.15, 0.7)
        k = min(m, n - a)
        drops[a:a + k] += s[:k]
    return ring(mix((0, 0.95, jet), (0, 0.50, neck), (0, 0.20, drops), (0, 0.4, thud(92.0, 0.16, 0.5))), "plate", 0.07, 0.25)


@sound(-15)
def whale():
    """One line of its song."""
    y = sung(I.whale, [(0.0, 0.75, 48, 0.8), (0.75, 0.85, 60, 1.0), (1.6, 1.1, 53, 0.8)], "whale fx", glide=0.55)
    return ring(filt(y, ("hp", 60.0), ("peak", 700.0, 0.8, 4.0)), "sky", 0.55, 0.7)[:secs(3.3)]


@sound(-12.5)
def moon():
    """The Moon, half asleep, says something kind: mm-hmm. A voice of cork and felt with its mouth closed, and it answers with
    the first two notes of the tune, the falling third, in the key of the song that is playing then (D to B, around C3)."""
    d = 0.92
    n = secs(d)
    t = time(n)
    r = rng("moon")
    w = np.hanning(secs(0.075))
    supple = lambda *p: np.convolve(np.pad(curve(t, *p), len(w) // 2, mode="edge"), w / w.sum(), "same")[len(w) // 2:][:n]     # no corners in a voice
    drift = filt(r.standard_normal(n), ("lp", 5.0, 0.7)) * 0.9
    m = supple((0, 49.1), (0.09, 50.0), (0.33, 50.0), (0.53, 47.0), (0.74, 46.95), (d, 46.3)) + drift * 0.05
    a = supple((0, 0), (0.05, 0.62), (0.13, 1.0), (0.29, 0.88), (0.395, 0.50), (0.52, 0.95), (0.68, 0.82), (0.84, 0.30), (d, 0)) * (1 + 0.10 * drift)
    open_ = supple((0, 0.0), (0.16, 0.55), (0.38, 0.15), (0.56, 0.9), (0.80, 0.25), (d, 0.0))        # the lips give a little on every note
    out = 0.0
    for c, g, start in ((0.0, 1.0, 0.0), (-4.0, 0.42, 0.18)):               # two of it, so that it is round and not a buzzer; in step while it lasts
        f = hz(m) * float(cents(c))
        p = turn(f, None, start)
        for k in range(1, 15):
            q = f * k
            nose = np.exp(-((q - 235.0 - 70.0 * open_) / 150.0) ** 2) + 0.42 * np.exp(-((q - 480.0 - 90.0 * open_) / 170.0) ** 2) * (0.5 + 0.8 * open_)
            cork = 0.20 * np.exp(-((q - 860.0) / 260.0) ** 2) * (0.4 + open_) + 0.05 * np.exp(-((q - 1500.0) / 420.0) ** 2) * open_
            out = out + g * np.sin(TAU * k * p + 0.9 * k * k) * (0.05 + nose + cork) * k ** -0.35 * (1.0 if k > 1 else 0.85)
    puff = 0.55 + 0.45 * np.cos(TAU * turn(hz(m))) ** 2                     # breath comes with the voice, not beside it
    breath = filt(r.standard_normal(n) * puff, ("bp", 620.0, 0.6), ("lp", 2600.0, 0.6)) * curve(t, (0, 0), (0.03, 1.0), (0.14, 0.5), (0.4, 0.75), (0.55, 0.45), (0.8, 0.9), (d, 0))
    y = hot(out * a * 0.42, 0.8, 0.12) + breath * 0.085
    return ring(edges(y, 0.012, 0.06), "room", 0.16, 0.45)


@sound(-14)
def train():
    """The 4:15 from Tape Street: toot, toooot."""
    def pipe(m, d, key):
        n = secs(d + 0.09)
        t = time(n)
        f = float(hz(m)) * (1.0 - 0.055 * np.exp(-t / 0.022) - 0.03 * np.clip((t - d) / 0.09, 0, 1))
        p = turn(f)
        a = rise(t, 0.009) * np.clip((d + 0.09 - t) / 0.09, 0, 1) ** 1.4
        air = filt(rng("pipe", key).standard_normal(n), ("bp", float(hz(m)) * 2.0, 2.0), ("lp", 5000.0))
        return (np.sin(TAU * p) + 0.36 * np.sin(2 * TAU * p + 0.4) + 0.17 * np.sin(3 * TAU * p + 1) + 0.06 * np.sin(4 * TAU * p)) * a * 0.5 + air * a * 0.11
    def toot(d, k):
        return mix(*[(0.004 * j, g, pipe(m, d, (k, j))) for j, (m, g) in enumerate(((67, 1.0), (72, 0.9), (74, 0.55), (79, 0.45)))])
    steam = whoosh(0.9, [(0, 2600), (0.9, 1800)], [(0, 0.5), (0.05, 0.6), (0.3, 0.4), (0.6, 0.35), (0.9, 0)], 0.6, "steam")
    return ring(mix((0, 0.75, toot(0.13, 1)), (0.21, 0.85, toot(0.42, 2)), (0, 0.13, steam)), "hall", 0.11, 0.3)


@sound(-17)
def ufo():
    """Two paper plates and something humming inside them."""
    d = 1.6
    n = secs(d)
    t = time(n)
    f = 523.25 * 2.0 ** ((2.0 * np.sin(TAU * 0.95 * t - 0.8) + 0.55 * np.sin(TAU * 6.3 * t) * np.clip(t / 0.2, 0.2, 1)) / 12.0)
    p = turn(f)
    voice = (np.sin(TAU * p) + 0.20 * np.sin(2 * TAU * p) + 0.07 * np.sin(3 * TAU * p)) * curve(t, (0, 0.5), (0.03, 0.9), (0.5, 1.0), (1.1, 0.8), (d, 0)) * (0.80 + 0.20 * np.sin(TAU * 6.3 * t + 1))
    deep = np.sin(TAU * turn(f * 0.25)) * curve(t, (0, 0.4), (0.3, 1), (d, 0)) * (0.6 + 0.4 * np.sin(TAU * 12.6 * t))
    rim = whoosh(d, [(0, 3000), (0.8, 4200), (d, 2800)], [(0, 0.5), (0.5, 1), (d, 0)], 0.4, "ufo") * flutter(n, 12.6, 0.8)
    return ring(mix((0, 0.55, edges(voice, 0.003, 0.05)), (0, 0.42, deep), (0, 0.10, rim), (0, 0.12, glints(1.0, 9, "ufo"))), "plate", 0.13, 0.35)


@sound(-17)
def robot():
    """Bi-di-boop? A tin head turns and is pleased to see you."""
    parts = []
    for j, (a, m0, m1, d) in enumerate(((0.0, 79, 84, 0.075), (0.095, 84, 82, 0.06), (0.175, 74, 86, 0.13))):
        n = secs(d)
        t = time(n)
        p = turn(hz(m0 + (m1 - m0) * np.clip(t / d, 0, 1) ** 0.7))
        s = np.tanh(2.2 * np.sin(TAU * p) + 0.5) + 0.25 * np.sin(2 * TAU * p)
        parts.append((a, 0.6, filt(edges(s * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.35, 0.002, 0.012), ("lp", 3300.0, 0.8), ("hp", 300.0))))
    d = 0.36
    n = secs(d)
    t = time(n)
    q = turn(118.0 + 60.0 * np.sin(np.pi * t / d))
    servo = filt((np.mod(q, 1.0) - 0.5) + 0.6 * np.sin(TAU * q * 6.0), ("bp", 850.0, 0.8)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.5
    return ring(mix(*parts, (0, 0.16, servo), (d - 0.01, 0.35, I.can(0.45, 2, tone=1.4)), (0, 0.2, I.tick(0.7, 1, f=1700.0))), "box", 0.16, 0.12)


@sound(-25)
def snore():
    """A paper plane, asleep."""
    n1, n2 = secs(0.75), secs(0.85)
    t = time(n1)
    rate = 21.0 - 5.0 * t / 0.75
    p = np.mod(turn(rate), 1.0)
    x = whoosh(0.75, [(0, 900), (0.5, 1500), (0.75, 1700)], [(0, 0.1), (0.4, 1.0), (0.72, 0), (0.75, 0)], 0.5, "snore") * (0.15 + np.exp(-p * 4.0) * np.minimum(p * 20, 1))
    q = time(n2)
    f = 1250.0 * 2.0 ** (-0.75 * (q / 0.85) ** 0.8) * (1 + 0.012 * np.sin(TAU * 7.0 * q))
    phew = np.sin(TAU * turn(f)) * np.sin(np.pi * np.clip(q / 0.85, 0, 1) ** 0.6) ** 1.5
    breath = whoosh(0.85, [(0, 1500), (0.85, 800)], [(0, 0), (0.12, 1), (0.85, 0)], 0.6, "snore out")
    return mix((0, 0.9, x), (0.86, 0.16, phew), (0.86, 0.42, breath), (0.0, 0.4, crumple(0.75, [(0, 60), (0.6, 160), (0.74, 0), (0.75, 0)], "snore")))


@sound(-17)
def horn():
    """A ship that is still a long way off."""
    d = 1.7
    n = secs(d + 0.35)
    t = time(n)
    y = np.zeros(n)
    for m, g in ((41, 1.0), (48, 0.8), (53, 0.30)):
        for c in (-4.0, 3.5):
            p = turn(float(hz(m)) * 2 ** (c / 1200) * (1.0 - 0.03 * np.exp(-t / 0.10)), n)
            y += g * sum(np.sin(TAU * k * p + 0.7 * k) / k ** 1.25 for k in range(1, 12))
    y = filt(y, ("lp", 620.0, 0.7), ("peak", 300.0, 1.0, 5.0)) * rise(t, 0.16) * np.clip((d + 0.35 - t) / 0.35, 0, 1) ** 1.5 * (1 + 0.05 * filt(rng("horn").standard_normal(n), ("lp", 9.0, 0.7)) * 25)
    air = whoosh(d + 0.35, [(0, 500), (d, 420)], [(0, 0), (0.2, 1), (d, 0.8), (d + 0.35, 0)], 0.6, "horn")
    return ring(mix((0, 0.16, y), (0, 0.10, air)), "sky", 0.42, 1.0)[:secs(3.2)]


@sound(-18)
def thunder():
    """Dry, far away: somebody shakes a very large sheet of card."""
    d = 2.5
    n = secs(d)
    t = time(n)
    r = rng("thunder")
    env = np.zeros(n)
    for a, g, w in ((0.0, 0.75, 0.22), (0.20, 1.0, 0.40), (0.62, 0.62, 0.45), (1.05, 0.42, 0.55), (1.5, 0.22, 0.6)):
        q = t - a
        env += np.where(q > 0, g * np.minimum(q / 0.012, 1) * np.exp(-np.maximum(q, 0) / w * 2.6), 0)
    rough = np.maximum(1 + 0.9 * filt(r.standard_normal(n), ("lp", 17.0, 0.7)) * 22.0, 0.05)
    y = whoosh(d, [(0, 240), (0.4, 130), (d, 85)], [(0, 1), (d, 1)], 0.85, "thunder") * env * rough
    boards = sum(whoosh(d, [(0, f), (d, f * 0.92)], [(0, 1), (d, 1)], 0.05, "board", j, win=2048) * g for j, (f, g) in enumerate(((92, .8), (147, .6), (221, .4), (330, .22)))) * env
    return edges(mix((0, 1.0, y), (0, 0.32, boards), (0, 0.09, crumple(1.4, [(0, 240), (0.5, 120), (1.4, 0)], "thunder", lo=250.0, hi=900.0, long=6.0))), 0.004, 0.25)


# --- Madame Crease ------------------------------------------------------------------------------------------------------

def _clap(size=1.0, key="clap", puff=1.0):
    """Two stiff paper faces meet: first the corners, then everything, and the air between them has to go somewhere."""
    corners = dab(0.010, (key, "corners"), ("bp", 3300.0 / size, 0.7), ("lp", 7200.0))
    faces = dab(0.036 * size, (key, "faces"), ("bp", 1550.0 / size, 0.55), ("lp", 6200.0))
    cup = modes(secs(0.11 * size), np.array([392.0, 523.25, 930.0, 1480.0]) / size, [0.42, 0.85, 0.34, 0.18], np.array([0.050, 0.062, 0.034, 0.020]) * size, [0.2, 0.0, 0.4, 0.1])
    air = whoosh(0.085 * size, [(0, 850 / size), (0.085 * size, 2300 / size)], [(0, 1), (0.02, 0.5), (0.085 * size, 0)], 0.7, key)
    crease = crumple(0.10 * size, [(0, 1700), (0.03, 500), (0.10 * size, 0)], key)
    return mix((0, 0.85, corners), (0.0065 * size, 1.35, faces), (0.0065 * size, 0.55, cup), (0.009, 0.28 * puff, air), (0.0065 * size, 0.85, crease))


def _munch(j, size=1.0, d=0.105):
    """Paper teeth close on a paper bird, and grind once."""
    n = secs(d)
    t = time(n)
    bite = crumple(d, [(0, 2600), (0.016, 2300), (0.036, 750), (0.062, 1150), (d, 0)], "munch", j, lo=700.0, hi=5600.0, long=1.5)[:n]
    bite = 0.45 * bite + 1.5 * sweep(bite, "bp", curve(t, (0, 1900 / size), (0.03, 780 / size), (0.065, 1250 / size), (d, 700 / size)), 1.0)
    jaw = modes(n, np.array([233.0, 392.0, 610.0]) / size, [0.55, 0.42, 0.20], [0.050, 0.040, 0.025], [0.3, 0.0, 0.5])
    return mix((0, 1.25, bite), (0, 0.42, jaw), (0, 0.45, dab(0.012, ("munch", j), ("bp", 1300.0 / size, 0.6), ("lp", 5000.0))))


def _gulp(f=1.0):
    """Down it goes: the throat closes behind it, and opens again."""
    n = secs(0.19)
    t = time(n)
    ph = turn(f * curve(t, (0, 430), (0.055, 178), (0.085, 150), (0.150, 415), (0.19, 520)))
    y = (np.sin(TAU * ph) + 0.30 * np.sin(2 * TAU * ph + 0.4) + 0.10 * np.sin(3 * TAU * ph)) * curve(t, (0, 0), (0.006, 0.85), (0.048, 0.62), (0.080, 0.10), (0.118, 1.0), (0.165, 0.25), (0.19, 0))
    click = dab(0.010, "gulp", ("bp", 950.0, 0.9), ("lp", 3000.0))
    return mix((0, 0.85, y), (0, 0.25, click), (0.098, 0.35, click))


@sound(-14)
def snap():
    """One of her four corners meets the others. She spells with it."""
    return _clap()


@sound(-14)
def chew():
    """Mmm. Washi."""
    return mix((0.0, 1.0, _munch(1)), (0.127, 0.86, _munch(2, 1.10)), (0.248, 0.94, _munch(3, 0.94)), (0.405, 1.05, _gulp()), (0.43, 0.3, crumple(0.12, [(0, 260), (0.12, 0)], "crumbs", lo=1500.0)))


@sound(-13.5)
def strain():
    """Thick paper, bent further than it likes. It sticks and slips, higher and faster, gives a little twice, and does not
    stop: what comes next is another sound."""
    d = 1.5
    n = secs(d)
    t = time(n)
    r = rng("strain")
    bend = [(0, 0.0), (0.42, 0.34), (0.455, 0.25), (0.90, 0.68), (0.935, 0.57), (d, 1.0)]     # how far it is bent
    far = np.maximum(curve(t, *bend), 0)
    y = np.zeros(n + secs(0.10))
    at = 0.0
    while at < d - 0.004:                                                   # every slip rings the whole sheet for a moment
        u = float(np.interp(at, *zip(*bend)))
        gap = 1.0 / (13.0 + 78.0 * u ** 1.5) * r.lognormal(0, 0.22)
        f = (430.0 + 760.0 * u) * r.normal(1.0, 0.012)
        k = secs(0.075)
        c = modes(k, f * np.array([0.53, 1.0, 1.52, 2.37, 3.61, 5.2]), [0.55, 1.0, 0.75, 0.50, 0.26, 0.13], np.array([0.060, 0.058, 0.044, 0.028, 0.016, 0.010]), r.uniform(0, 1.2, 6))
        q = dab(0.005, ("slip", int(at * 1e4)), ("bp", 2700.0, 0.6), ("lp", 6500.0))
        c[:len(q)] += q * 0.55
        a = secs(at)
        y[a:a + k] += c * min((gap * 26.0) ** 0.5, 1.15) * r.uniform(0.55, 1.0) * (0.50 + 0.50 * u)
        at += gap
    y = y[:n]
    fibres = crumple(d, [(0, 70), (0.42, 260), (0.45, 900), (0.50, 240), (0.90, 520), (0.93, 1500), (0.99, 480), (d, 1500)], "strain", lo=1100.0, hi=6500.0, heavy=0.9)[:n]
    edge = whoosh(d, [(a, 620.0 * 2 ** (1.55 * b)) for a, b in bend], [(0, 0.05), (0.42, 0.30), (0.46, 0.18), (0.90, 0.62), (0.94, 0.45), (d, 1.0)], 0.07, "strain", win=2048)
    board = whoosh(d, [(a, 135.0 * 2 ** (0.9 * b)) for a, b in bend], [(0, 0.35), (d, 1.0)], 0.35, "board", win=2048) * (0.65 + 0.35 * np.sin(TAU * turn(7.0 + 9.0 * far)))
    crack = lambda j, v: mix((0, 1.0 * v, dab(0.012, ("crack", j), ("bp", 2100.0, 0.5), ("lp", 6500.0))), (0, 0.4 * v, modes(secs(0.05), [310.0, 545.0, 890.0], [0.6, 0.5, 0.3], [0.035, 0.028, 0.02])))
    out = mix((0, 0.95, y), (0, 0.52, fibres), (0, 0.26, edge), (0, 0.62, board), (0.424, 1.5, crack(1, 1.0)), (0.904, 1.9, crack(2, 1.0)))
    return out[:n] * curve(t, (0, 0.75), (0.1, 0.55), (d, 1.0)) * np.clip((d - t) / 0.020, 0, 1)


@sound(-11)
def press():
    """The thumb runs down the crease and arrives. The hit is 0.11 s in, and it has a note, so that seven folds are a scale."""
    d = 0.106
    n = secs(d)
    t = time(n)
    nail = zip_(d, [(0, 190), (d, 520)], [(0, 1250), (d, 4300)], "press", sharp=4.0) * (0.45 + 0.55 * (t / d) ** 1.4)
    rub = whoosh(d, [(0, 1500), (d, 4600)], [(0, 0.40), (d * 0.9, 1.0), (d, 0.7)], 0.5, "press", win=512)
    zipped = edges(mix((0, 0.70, nail), (0, 0.42, rub))[:n], 0.0006, 0.006)
    k = secs(0.26)
    q = time(k)
    tok = modes(k, [130.81, 261.63, 523.25, 784.0], [0.80, 0.85, 0.26, 0.10], [0.16, 0.14, 0.07, 0.04], [0, 0, 0, 0], 1.0 + 0.10 * np.exp(-q / 0.010)) * rise(q, 0.0010)
    flat = dab(0.030, "flat", ("bp", 1050.0, 0.45), ("lp", 5200.0))
    after = crumple(0.18, [(0, 1100), (0.04, 260), (0.18, 0)], "press")
    hit_ = mix((0, 0.95, tok), (0, 0.72, thud(72.0, 0.15, 1.0, 0.016)), (0, 1.0, flat), (0, 0.38, table(0.2, 0.95, "press")), (0.004, 0.55, after))
    return hot(mix((0, 1.25, zipped), (0.111, 0.80, hit_)), 1.2, 0.06)


@sound(-12)
def rip():
    """The paper goes. Long, wet, and all of it; the scraps have time to fall."""
    d = 0.43
    n = secs(d)
    t = time(n)
    r = rng("rip")
    pull = curve(t, (0, 0.80), (0.025, 1.0), (0.085, 0.62), (0.110, 0.20), (0.135, 0.42), (0.165, 0.95), (0.235, 0.74), (0.262, 0.26), (0.285, 0.52), (0.33, 1.0), (0.405, 1.2), (d, 0.0))   # three pulls
    speed = curve(t, (0, 0.25), (0.10, 0.38), (0.135, 0.34), (0.28, 0.66), (0.315, 0.60), (d, 1.0))
    comb = np.mod(turn(70.0 + 190.0 * speed * (1.0 + 0.30 * filt(r.standard_normal(n), ("lp", 60.0, 0.7)) * 9.0)), 1.0)
    teeth = np.exp(-comb * 4.2)                                             # fibre after fibre lets go
    raw = r.standard_normal(n)
    bright = sweep(raw, "bp", 1300.0 + 2300.0 * speed, 0.65) * (0.16 + 1.1 * teeth)
    body = sweep(r.standard_normal(n), "bp", 330.0 + 360.0 * speed, 1.0) * (0.20 + 1.2 * teeth)

    def cord(k, q):                                                         # the thick ones say pop
        tau = q.uniform(0.0025, 0.0075)
        m = np.arange(int(tau * 6 * SR)) / SR
        return np.sin(TAU * np.exp(q.uniform(np.log(260.0), np.log(1500.0))) * m) * np.exp(-m / tau) * min(q.lognormal(0, 0.6), 2.6)
    thick = grains(n, curve(t, (0, 230), (0.11, 140), (0.17, 330), (0.26, 170), (0.33, 420), (d, 520)), cord, "cords")
    grit = crumple(d, [(0, 1400), (0.10, 1000), (0.2, 2600), (d, 3400)], "rip", lo=900.0, hi=6500.0, heavy=0.8)[:n]
    tear = (0.62 * bright + 1.35 * body + 0.62 * grit + 0.42 * thick) * pull
    flick = mix((0, 1.0, dab(0.020, "flick", ("bp", 2300.0, 0.5), ("lp", 7000.0))), (0, 0.45, modes(secs(0.07), [330.0, 494.0, 820.0], [0.6, 0.5, 0.3], [0.05, 0.04, 0.025])))
    scraps = []
    for j, (a, size, v) in enumerate(((0.475, 1.15, 0.70), (0.560, 0.85, 0.52), (0.630, 1.0, 0.42), (0.705, 0.75, 0.32), (0.765, 0.9, 0.20))):
        scraps += [(a, v, flap(40 + j, size)), (a + 0.055, v * 0.45, dab(0.012, ("scrap", j), ("bp", 2300.0 - 260.0 * j, 0.8), ("lp", 6000.0)))]
    return mix((0, 0.9, tear), (0.408, 0.85, flick), *scraps)


@sound(-13)
def fortune():
    """The slip of paper slides out from under the flap, and somebody has left the music box open."""
    slip = whoosh(0.20, [(0, 1700), (0.12, 3300), (0.20, 2500)], [(0, 0.5), (0.05, 1.0), (0.13, 0.5), (0.20, 0)], 0.5, "slip") * flutter(secs(0.20), 46.0, 0.35)
    notes = []
    for j, (a, m, v, long) in enumerate(((0.030, 84, .62, .30), (0.098, 86, .66, .30), (0.166, 91, .76, .35), (0.234, 96, .92, .9), (0.412, 98, .50, .3), (0.470, 96, .74, .9))):
        notes += [(a, v, note(I.music_box, m, 0.80, long, j)), (a, v * 0.30, note(I.glass, m - 12, 0.6, long, j))]
    low = mix((0.234, 0.5, note(I.kalimba, 72, 0.7, 0.6)), (0.242, 0.35, note(I.kalimba, 79, 0.7, 0.6, 1)))
    shimmer = crumple(0.75, [(0, 700), (0.08, 420), (0.25, 170), (0.75, 0)], "fortune", lo=2200.0, hi=7500.0, heavy=0.5) * flutter(secs(0.75), 19.0, 0.6)
    return ring(mix((0, 0.42, slip), (0, 0.80, mix(*notes)), (0, 0.45, low), (0, 0.55, shimmer), (0.26, 0.10, glints(0.5, 14, "fortune", 91, 103))), "plate", 0.10, 0.45)[:secs(1.25)]


def _tube(m, d=1.6, v=1.0):
    """A tubular bell, cut from a piece of water pipe."""
    n = secs(d)
    f = float(hz(m))
    y = modes(n, f * np.array([0.9992, 1.0011, 1.50, 2.08, 2.72, 3.41, 4.12]), np.array([0.5, 0.4, 0.30, 0.42, 0.26, 0.15, 0.08]) * v, np.array([1.0, 0.9, 0.55, 0.62, 0.36, 0.22, 0.13]) * d, [0, 0, 0, 0, 0, 0, 0])
    return edges(mix((0, 1.0, y * rise(time(n), 0.0012)), (0, 0.35 * v, dab(0.012, ("tube", m), ("bp", 2600.0, 0.6), ("lp", 6500.0))))[:n], 0.0004, 0.08)


@sound(-10)
def jackpot():
    """Nobody folds a paper seven times. Every cork brass player in the city stands up, the whole tune of the title runs up
    the bells, and it rains paper."""
    top = [(0.0, 0.10, 72, 0.80), (0.125, 0.10, 72, 0.80), (0.250, 0.10, 72, 0.88), (0.375, 0.42, 76, 0.95), (0.875, 0.10, 74, 0.85), (1.000, 0.10, 76, 0.88), (1.125, 1.55, 79, 1.0)]
    second = [(0.0, 0.10, 67, 0.75), (0.125, 0.10, 67, 0.75), (0.250, 0.10, 67, 0.8), (0.375, 0.42, 72, 0.9), (0.875, 0.10, 71, 0.8), (1.000, 0.10, 71, 0.8), (1.125, 1.55, 76, 0.95)]
    third = [(0.0, 0.10, 64, 0.70), (0.125, 0.10, 64, 0.70), (0.250, 0.10, 64, 0.8), (0.375, 0.42, 67, 0.9), (0.875, 0.10, 67, 0.8), (1.000, 0.10, 67, 0.8), (1.125, 1.55, 72, 0.95)]
    low = [(0.0, 0.10, 48, 0.85), (0.250, 0.10, 48, 0.85), (0.375, 0.42, 48, 0.95), (0.875, 0.20, 55, 0.9), (1.125, 1.55, 48, 1.0)]
    brass = [sung(I.brass, p, ("jackpot", j), bright=b) for j, (p, b) in enumerate(((top, 1.15), (second, 1.05), (third, 1.0), (low, 1.1)))]
    brass = [b * curve(time(len(b)), (0, 1), (1.40, 1), (1.75, 0.66), (2.7, 0.55), (4, 0.5)) for b in brass]
    bells = []
    for j, m in enumerate((84, 86, 88, 89, 91, 93, 95, 96)):                # C D E F G A B C
        a = 1.125 + 0.0815 * j
        bells += [(a, 0.62 + 0.05 * j, note(I.music_box, m, 0.85, 0.7, j)), (a, 0.34, note(I.glass, m - 12, 0.7, 0.7, j))]
    for j, (a, m) in enumerate(((0.0, 84), (0.125, 84), (0.250, 84), (0.375, 88), (0.375, 91), (1.90, 100), (2.02, 103), (2.14, 96), (2.30, 91))):
        bells += [(a, 0.55, note(I.music_box, m, 0.8, 0.8, 20 + j)), (a, 0.25, note(I.glass, m - 12, 0.7, 0.8, 20 + j))]
    tubes = mix((0.375, 0.7, _tube(72)), (0.375, 0.5, _tube(76)), (1.125, 0.9, _tube(72, 2.2)), (1.125, 0.7, _tube(79, 2.0)), (1.375, 0.45, _tube(76, 1.6)), (1.625, 0.5, _tube(84, 1.5)))
    drums = [(a, v, I.tom(v, j, f=f, length=0.26)) for j, (a, v, f) in enumerate(((0.0, .75, 98.0), (0.125, .65, 98.0), (0.250, .8, 116.5), (0.875, .7, 98.0), (0.9375, .6, 116.5), (1.0, .8, 131.0), (1.0625, .85, 131.0)))]
    drums += [(0.375, 0.9, I.kick(1.0, 1, low=49.0, length=0.40, click=1.0)), (1.125, 1.1, I.kick(1.0, 2, low=43.0, length=0.65, click=1.2)), (1.125, 0.5, table(0.4, 1.3, "jackpot"))]
    caps = [(a, v, B.caps(1.0, 60 + j, shake=s, hand=0.4)) for j, (a, v, s) in enumerate(((0.0, 1.0, .5), (0.125, .8, .3), (0.25, .9, .3), (0.375, 1.9, 1.0), (0.875, 1.0, .4), (1.0, 1.1, .4), (1.125, 2.4, 1.0)))]
    caps += [(1.20 + 0.0625 * j, 1.25 * np.sin(np.pi * (j + 3) / 25.0) ** 1.5 * (1.0 if j % 2 == 0 else 0.7), B.caps(0.8, 80 + j, shake=0.35, hand=0.0)) for j in range(22)]   # and keep shaking
    corks = [(a, 0.62, I.pok(0.95, j, m=60.0 + 5 * (j % 3))) for j, a in enumerate((0.385, 0.62, 1.14, 1.33, 1.58, 1.86, 2.2))]
    rain = crumple(2.6, [(0, 0), (0.35, 120), (0.42, 420), (1.1, 170), (1.18, 760), (1.7, 520), (2.6, 0)], "jackpot", lo=1700.0, hi=7500.0, heavy=0.6)
    rain = rain * flutter(len(rain), 13.0, 0.35) + 0.5 * whoosh(2.6, [(0, 2600), (2.6, 1500)], [(0, 0), (0.4, 0.1), (1.12, 0.15), (1.25, 0.9), (1.7, 0.5), (2.6, 0)], 0.7, "jackpot")[:len(rain)]
    y = mix(*[(0.0, 0.40, b) for b in brass], (0, 0.80, mix(*bells)), (0, 0.32, tubes), (0, 0.42, mix(*drums)), (0, 1.15, mix(*caps)), (0, 0.50, mix(*corks)), (0, 0.75, rain),
            (0.375, 0.30, I.crash(0.8, 1, length=1.2)), (1.125, 0.55, I.crash(1.0, 2, length=2.0)), (1.25, 0.10, glints(1.5, 34, "jackpot")))
    return ring(hot(y * 0.85, 1.1, 0.05), "hall", 0.15, 0.7)[:secs(3.2)]


@sound(-13.5)
def chirp():
    """A paper crane joins you: two beats of its wings and one word. The word is exactly C5, and nothing here goes much above
    5 kHz, because the game sings a scale with it."""
    d = 0.30
    n = secs(d)
    t = time(n)
    f = 523.25 * cents(curve(t, (0, -520), (0.035, -190), (0.075, 12), (0.10, 0), (0.24, 0), (d, 60)) + 9.0 * np.sin(TAU * 7.0 * t) * np.clip((t - 0.1) / 0.1, 0, 1))
    ph = turn(f)
    env = curve(t, (0, 0), (0.028, 0.75), (0.070, 1.0), (0.16, 0.80), (0.24, 0.45), (d, 0))
    tone = (np.sin(TAU * ph) + 0.20 * np.sin(2 * TAU * ph + 0.3) + 0.06 * np.sin(3 * TAU * ph)) * env
    breath = whoosh(d, [(0, 900), (0.08, 1500), (d, 1300)], [(0, 0.6), (0.05, 1.0), (0.2, 0.35), (d, 0)], 0.35, "chirp")
    wings = mix((0, 1.0, flap(50, 0.80)), (0.074, 0.80, flap(51, 0.72)))
    return filt(mix((0, 0.95, filt(wings, ("lp24", 4600.0))), (0.045, 0.62, tone), (0.045, 0.09, breath)), ("lp", 6000.0))


@sound(-14)
def mad_ask():
    """Her: "Shall I fold it again?" """
    return B.babble(0.86, [(0.0, 0.10, (62, 61), "mm", "eh", 0.72), (0.125, 0.085, (60.5, 61.5), "ah", "ah", 0.66), (0.225, 0.10, (61.5, 60), "oh", "eh", 0.78),
                           (0.345, 0.075, (60, 60.5), "ee", "eh", 0.62), (0.435, 0.38, (59.5, 61, 66, 71.5), "oh", "ee", 1.0)], "ask", tremor=50.0)


@sound(-14)
def mad_say():
    """Her: "It was only paper." """
    return B.babble(0.66, [(0.0, 0.095, (65, 64), "ee", "eh", 0.85), (0.115, 0.085, (62.5, 62), "uh", "uh", 0.66), (0.215, 0.13, (64.5, 61.5), "oh", "oh", 0.95),
                           (0.365, 0.24, (60.5, 58, 54), "ah", "uh", 0.82)], "say", tremor=42.0, croak=curve(time(secs(0.66)), (0, 0), (0.42, 0.05), (0.52, 0.75), (0.66, 0.9)))


@sound(-13.5)
def mad_laugh():
    """Her, delighted, usually with herself."""
    at, words = 0.0, []
    for j, (m, v) in enumerate(((66, .62), (72, .88), (74.5, 1.0), (72.5, .92), (70, .82), (67.5, .70), (64.5, .58))):
        long = 0.066 + 0.004 * j
        words.append((at, long, (m + 1.8, m, m - 2.2), "eh", "ah" if j % 2 else "eh", v))
        at += 0.112 + 0.0055 * j
    return B.babble(at + 0.05, words, "laugh", tremor=24.0, breath=1.6, croak=curve(time(secs(at + 0.05)), (0, 0.1), (0.5, 0.1), (at, 0.6)))


@sound(-14)
def mad_gasp():
    """Her, for once without an answer."""
    d = 0.46
    n = secs(d)
    t = time(n)
    air = whoosh(d, [(0, 700), (0.17, 2100), (0.22, 2700), (d, 2200)], [(0, 0.75), (0.03, 0.62), (0.165, 1.0), (0.21, 0.35), (0.34, 0.12), (d, 0)], 0.28, "gasp") * (1.0 + 0.4 * np.sin(TAU * 31.0 * t))
    low = whoosh(d, [(0, 480), (0.17, 900), (d, 700)], [(0, 0.75), (0.16, 0.9), (0.22, 0.2), (d, 0)], 0.35, "gasp low")
    squeak = B.babble(0.24, [(0.0, 0.20, (69, 77, 79.5, 78), "oh", "ee", 1.0)], "gasp", tremor=55.0, breath=0.4)
    return mix((0, 0.55, air), (0, 0.40, low), (0.165, 0.50, squeak))


@sound(-12)
def double():
    """Straight through the big paper mouth while it yawns: it shuts behind you, too late, and everything you have rings twice."""
    d = 0.50
    n = secs(d)
    t = time(n)
    air = whoosh(d, [(0, 620), (0.07, 1700), (0.15, 2600), (0.30, 1100), (d, 600)], [(0, 0.35), (0.02, 0.6), (0.10, 1.0), (0.20, 0.5), (0.35, 0.16), (d, 0)], 0.5, "double") * flutter(n, 34.0 - 20.0 * t, 0.35, 1.5)
    hollow = whoosh(d, [(0, 260), (0.12, 520), (0.3, 240)], [(0, 0.4), (0.10, 1.0), (0.26, 0.25), (d, 0)], 0.30, "hollow", win=2048)
    coins = []
    for j, (a, m) in enumerate(((0.085, 79), (0.160, 84), (0.235, 86), (0.310, 91), (0.385, 96))):
        f = float(hz(m))
        for k, (late, v) in enumerate(((0.0, 1.0), (0.034, 0.55))):         # twice
            coins += [(a + late, v * (0.62 + 0.095 * j), _pling(f * (1.0 + 0.003 * k), 0.34 if j < 4 else 0.62)), (a + late, 0.22 * v, dab(0.006, ("double", j, k), ("bp", 3000.0, 0.8), ("lp", 6000.0)))]
    return ring(mix((0, 0.75, air), (0, 0.60, hollow), (0, 0.62, mix(*coins)), (0.150, 0.34, _clap(1.25, "double")), (0.38, 0.10, glints(0.25, 8, "double"))), "plate", 0.07, 0.3)[:secs(0.95)]


@sound(-11.5)
def bite():
    """And straight into it while it shuts. She chews once, thinks better of it, and you are out, faster than you like."""
    shut = mix((0, 1.0, _clap(1.45, "bite")), (0, 0.62, thud(104.0, 0.11, 0.7)))
    d = 0.42
    n = secs(d)
    t = time(n)
    f = 118.0 * 2.0 ** (0.95 * (1 - np.exp(-t / 0.075)))                    # the rubber behind her teeth: up and out, and it wobbles
    f = f * (1.0 + 0.16 * np.sin(TAU * turn(17.0 - 9.0 * t / d)) * np.exp(-t / 0.15))
    ph = turn(f)
    boing = sum(np.sin(TAU * k * ph + 0.3 * k) * abs(np.sin(np.pi * k * 0.23)) / k ** 0.7 for k in range(1, 15))
    boing = sweep(boing, "lp", 650.0 + 3600.0 * np.exp(-t / 0.09), 1.4) * rise(t, 0.0012) * fall(t, 0.36)
    spit = mix((0, 0.9, dab(0.020, "spit", ("bp", 1250.0, 0.5), ("lp", 5000.0))), (0, 0.55, whoosh(0.26, [(0, 900), (0.10, 2300), (0.26, 1200)], [(0, 0.6), (0.05, 1.0), (0.26, 0)], 0.6, "spit")))
    return hot(mix((0, 1.30, shut), (0.095, 0.40, _munch(4, 1.25, 0.080)), (0.185, 0.50, boing), (0.183, 0.55, spit)), 1.15, 0.06)


# --- behind the sky -----------------------------------------------------------------------------------------------------

def _tin(size=1.0, key="tin"):
    """A paper nose meets a big tin barrel."""
    r = rng("tin", key)
    f = np.array([196.0, 327.0, 511.0, 742.0, 1190.0, 1730.0, 2440.0]) / size
    y = modes(secs(0.55), f, [0.50, 0.62, 0.48, 0.36, 0.26, 0.15, 0.09], np.array([0.20, 0.17, 0.15, 0.12, 0.09, 0.06, 0.04]) * size, r.uniform(0, 1.2, 7))
    return mix((0, 1.0, y), (0, 0.7, dab(0.010, (key, "tip"), ("bp", 2100.0, 0.7), ("lp", 6500.0))))


def _relay(key="relay", size=1.0):
    """The big switch in the box on the wall."""
    a = mix((0, 0.8, dab(0.009, (key, 0), ("bp", 1750.0 / size, 0.9), ("lp", 6000.0))), (0, 0.5, modes(secs(0.10), np.array([310.0, 540.0, 905.0]) / size, [0.6, 0.4, 0.25], [0.035, 0.028, 0.02])))
    return mix((0, 0.45, a), (0.024, 1.0, a))


@sound(-12)
def lightsout():
    """Somebody has walked into the lamp that lights the sky. Bonk, clack, and the hum of it all runs down."""
    d = 1.15
    n = secs(d)
    t = time(n)
    f = 98.0 * 2.0 ** (-1.7 * np.clip((t - 0.10) / 0.85, 0, 1) ** 1.3)
    p = turn(f)
    hum = sum(np.sin(TAU * k * p + 0.5 * k) * g for k, g in ((1, 0.8), (2, 1.0), (3, 0.45), (4, 0.42), (6, 0.26), (8, 0.16), (10, 0.10)))
    hum = sweep(hum, "lp", 420.0 + 2600.0 * np.exp(-np.maximum(t - 0.08, 0) / 0.16), 0.8) * curve(t, (0, 0), (0.03, 0.25), (0.11, 1.0), (0.45, 0.55), (0.9, 0.12), (d, 0))
    return ring(mix((0, 0.85, _tin(1.0)), (0.10, 0.95, _relay()), (0, 0.30, hum), (0.12, 0.16, glints(0.4, 7, "filament", t60=0.10))), "box", 0.18, 0.35)[:secs(1.5)]


@sound(-15)
def lightson():
    """Tick. Tick-tick. Then it remembers how to burn, and the hot glass sings a little."""
    d = 1.05
    n = secs(d)
    t = time(n)
    p = turn(98.0 * (1.0 + 0.0 * t))
    buzz = np.tanh(3.0 * np.sin(TAU * p)) + 0.5 * np.sin(2 * TAU * p) + 0.4 * np.sin(4 * TAU * p + 0.6)
    on = curve(t, (0, 0), (0.004, 1), (0.055, 0.8), (0.06, 0), (0.20, 0), (0.204, 1), (0.26, 0.9), (0.265, 0), (0.33, 0), (0.335, 0.8), (0.42, 1.0), (0.70, 0.45), (d, 0))
    buzz = filt(buzz, ("bp", 640.0, 0.5), ("lp", 3600.0)) * on
    glass = modes(secs(0.8), [float(hz(91)), float(hz(98)), float(hz(103))], [0.5, 0.35, 0.2], [0.34, 0.26, 0.18]) * rise(time(secs(0.8)), 0.05)
    return ring(mix((0, 0.45, buzz), (0, 0.6, _relay("on", 0.8)), (0.20, 0.45, _relay("on2", 0.7)), (0.33, 0.30, glass)), "plate", 0.10, 0.4)[:secs(1.5)]


@sound(-12)
def spill():
    """The bottom of the box gives way, and all the spare stars go down the stairs."""
    d = 1.25
    r = rng("spill")
    pool = [m for m in range(79, 106) if m % 12 in (0, 2, 7)]
    parts = [(0, 0.95, _clap(1.55, "flap")), (0.012, 0.50, thud(132.0, 0.13, 0.5))]
    for j in range(34):
        q = j / 33.0
        a = 0.05 + d * q ** 1.25 + r.uniform(0, 0.02)
        m = pool[int(np.clip((1.0 - q) * (len(pool) - 1) + r.normal(0, 1.4), 0, len(pool) - 1))]
        v = (0.35 + 0.65 * r.random()) * (1.0 - 0.45 * q)
        f = float(hz(m))
        parts.append((a, 0.40 * v, modes(secs(0.42), [f, f * 2.76, f * 5.4], [1.0, 0.22, 0.07], [0.20, 0.07, 0.03]) * rise(time(secs(0.42)), 0.0012)))
        parts.append((a, 0.30 * v, dab(0.007, ("spill", j), ("bp", r.uniform(1800, 4200), 0.8), ("lp", 7500.0))))
    parts.append((0.02, 0.32, whoosh(d, [(0, 1500), (0.3, 2400), (d, 900)], [(0, 0.8), (0.15, 1), (d, 0)], 0.7, "spill")))
    return ring(mix(*parts), "plate", 0.10, 0.5)[:secs(1.9)]


@sound(-19)
def patter():
    """Rain, cut out of blue paper by hand. Every drop lands flat."""
    d = 5.6
    n = secs(d)

    def drop(k, q):
        m = int(q.uniform(0.010, 0.028) * SR)
        t = np.arange(m) / SR
        f = np.exp(q.uniform(np.log(650.0), np.log(2600.0)))
        tap = (0.55 * np.sin(TAU * f * t * (1.0 - 5.0 * t)) + 0.65 * q.standard_normal(m)) * np.exp(-t / q.uniform(0.0016, 0.0055))
        return tap * min(q.lognormal(-0.2, 0.7), 2.6)
    rate = curve(time(n), (0, 0), (0.25, 40), (1.0, 150), (3.6, 170), (4.9, 60), (d, 0))
    taps = filt(grains(n, np.maximum(rate, 0.0), drop, "patter"), ("hp", 380.0), ("peak", 1500.0, 0.9, 3.0), ("lp", 6000.0))
    hush = whoosh(d, [(0, 2100), (d, 1700)], [(0, 0), (0.8, 1), (4.0, 1), (d, 0)], 1.0, "patter", win=2048)
    return ring(mix((0, 0.55, taps), (0, 0.055, hush)), "box", 0.10, 0.2)[:secs(5.7)]


@sound(-14)
def grumble():
    """The Stagehand talks into a work glove. It is not hard to guess what he says."""
    words = [(0.02, 0.17, (45.5, 48.5, 46.0), "mm", "uh", 0.9), (0.24, 0.13, (47.5, 49.0), "oh", "mm", 0.8), (0.40, 0.12, (46.0, 44.5), "ah", "uh", 0.75), (0.56, 0.24, (50.5, 48.0, 43.0), "eh", "mm", 1.0)]
    y = B.babble(0.86, words, "stagehand", tremor=18.0, croak=0.30, breath=0.25)
    y = filt(y, ("hp", 90.0), ("peak", 240.0, 1.0, 7.0), ("lp", 1500.0, 0.7))                 # wool and leather
    cloth = whoosh(0.5, [(0, 600), (0.25, 1400), (0.5, 700)], [(0, 0.2), (0.2, 1.0), (0.5, 0)], 0.7, "sleeve") * flutter(secs(0.5), 26.0, 0.5, 1.6)
    return mix((0.05, 0.85, y), (0, 0.42, cloth))


@sound(-11.5)
def heave():
    """Leather creaks, "hup!", and the letter is back in the picture."""
    up = filt(B.babble(0.24, [(0.0, 0.19, (47.0, 57.0, 54.0), "uh", "mm", 1.0)], "hup", tremor=8.0, croak=0.1, breath=0.7), ("hp", 100.0), ("peak", 260.0, 1.0, 5.0), ("lp", 1900.0, 0.7))
    creak = zip_(0.34, [(0, 34), (0.2, 58), (0.34, 26)], [(0, 520), (0.2, 900), (0.34, 640)], "leather", sharp=3.0)
    air = whoosh(0.62, [(0, 420), (0.16, 1900), (0.62, 700)], [(0, 0), (0.05, 0.4), (0.16, 1.0), (0.32, 0.4), (0.62, 0)], 0.6, "heave")
    snap_ = dab(0.012, "heave", ("bp", 2300.0, 0.6), ("lp", 6500.0))
    return mix((0, 0.32, creak), (0.17, 0.80, up), (0.20, 1.15, air), (0.35, 0.75, snap_), (0.33, 0.35, thud(120.0, 0.10, 0.8)))


@sound(-11.5)
def splash():
    """A letter falls into a sea of cellophane: a flat slap, a deep plop, and then it rains upwards for a moment."""
    d = 1.15
    n = secs(d)
    t = time(n)
    slap = dab(0.022, "splash", ("bp", 1250.0, 0.5), ("lp", 5200.0))
    f = 92.0 + 250.0 * np.exp(-t / 0.045) + 120.0 * np.clip((t - 0.10) / 0.09, 0, 1) * (t < 0.24)
    plop = np.sin(TAU * turn(f)) * curve(t, (0, 0), (0.006, 1.0), (0.09, 0.55), (0.24, 0.12), (0.34, 0), (d, 0))
    body = whoosh(d, [(0, 1500), (0.07, 900), (0.3, 620), (d, 480)], [(0, 0.2), (0.03, 1.0), (0.16, 0.55), (0.5, 0.16), (d, 0)], 0.8, "splash", win=1024)

    def drop(k, q):
        m = int(q.uniform(0.012, 0.045) * SR)
        u = np.arange(m) / SR
        g = np.exp(q.uniform(np.log(900.0), np.log(3400.0)))
        return np.sin(TAU * g * u * (1.0 + 9.0 * u)) * np.exp(-u / q.uniform(0.004, 0.012)) * min(q.lognormal(-0.3, 0.7), 2.4)
    rain = filt(grains(n, np.maximum(curve(t, (0, 0), (0.10, 60), (0.28, 230), (0.62, 90), (1.0, 14), (d, 0)), 0.0), drop, "splash"), ("hp", 700.0))
    foil = crumple(0.55, [(0, 900), (0.08, 1500), (0.3, 420), (0.55, 0)], "splash", lo=1500.0, hi=7000.0, heavy=0.4)
    return ring(mix((0, 0.8, slap), (0.004, 0.95, plop), (0, 0.85, body), (0, 0.5, rain), (0.01, 0.4, foil)), "box", 0.06, 0.25)[:secs(1.3)]


@sound(-17)
def clack():
    """A box that was lifted onto its edge comes down flat again."""
    side = modes(secs(0.16), [176, 262, 371, 540, 760], [0.62, 0.42, 0.26, 0.15, 0.08], [0.085, 0.07, 0.05, 0.035, 0.02], [0.2, 0.5, 0.1, 0.9, 0.3])
    return mix((0, 0.8, side), (0, 0.55, dab(0.012, "clack", ("bp", 1300.0, 0.6), ("lp", 4600.0))), (0, 0.35, thud(120.0, 0.07, 0.5)), (0.012, 0.22, I.tap(0.4, 5, f=310.0)), (0, 0.5, crumple(0.07, [(0, 700), (0.07, 0)], "clack")))


@sound(-19)
def rustle():
    """A tree of cut paper in somebody's wind: hundreds of leaves, and none of them minds."""
    d = 0.62
    n = secs(d)
    t = time(n)
    leaves = crumple(d, [(0, 200), (0.10, 1700), (0.26, 1100), (0.45, 420), (d, 0)], "rustle", lo=1300.0, hi=6500.0, heavy=0.5) * flutter(n, 21.0 - 9.0 * t / d, 0.55)
    air = whoosh(d, [(0, 1300), (0.12, 2700), (d, 1200)], [(0, 0), (0.10, 1.0), (0.3, 0.45), (d, 0)], 0.75, "rustle") * flutter(n, 17.0, 0.4, 1.2)
    return mix((0, 0.85, leaves), (0, 0.42, air))


# --- finishing ----------------------------------------------------------------------------------------------------------

CEILING = db(-1.6)


def middle(x):
    """What one hears of a sound in the middle: all of it, unless it is wide."""
    return x if x.ndim == 1 else (x[0] + x[1]) * 0.7071


def render(name):
    """One finished effect at the loudness it asks for. Mono, only an ambience may be wide."""
    fn, loud, loop = SOUNDS[name]
    x = np.asarray(fn(), float)
    if loop:
        x = circ(x - x.mean(axis=-1, keepdims=True), ("hp", 45.0))
        return x * min(db(loud - punch(middle(x))), CEILING / np.abs(x).max())
    x = filt(x, ("hp", 30.0, 0.6))
    top = np.abs(x).max()
    first = max(int(np.argmax(np.abs(x) > top * 0.02)) - secs(0.0012), 0)               # start where it starts
    loudness = np.sqrt(np.maximum(np.convolve(x ** 2, np.ones(441) / 441, "same"), 0))
    last = min(len(x) - 1 - int(np.argmax(loudness[::-1] > loudness.max() * db(-54.0))) + secs(0.01), len(x))
    x = edges(x[first:last], 0.0004, min(0.05, (last - first) / SR * 0.25))
    for _ in range(3):                                                      # the loudest peaks bend instead of being cut
        x = x * db(loud - punch(x))
        a = np.abs(x)
        knee = CEILING * 0.72
        x = np.sign(x) * np.where(a > knee, knee + (CEILING - knee) * np.tanh((a - knee) / (CEILING - knee)), a)
    return np.concatenate([x, np.zeros(secs(0.008))])                       # the encoder smears the last block: into silence


import night_effects                                                        # noqa: E402,F401   the night shift adds its own
