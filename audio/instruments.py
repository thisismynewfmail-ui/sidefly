"""The orchestra: things found in the city, modelled from how they vibrate. Struck things are sums of dying modes, plucked
things are strings with a memory, breath is noise around a tone. Velocity changes the colour, not only the loudness, and
every note exists in several takes, so that nothing repeated sounds copied.

A note:    instrument(midi, velocity 0..1, seconds held, take) -> (n,) or (2, n)
A phrase:  voice([(start, length, midi, velocity), ...]) -> one breath, notes tied where they touch
A hit:     drum(velocity, take)
"""
import functools

import numpy as np
from scipy import signal

from dsp import (SR, TAU, band, bank, bump, cents, curve, cycle, edges, fall, filt, gate, grains, hill, hot, hz, modes,
                 noise, play, rise, rng, secs, string, time, turn, wash)

TAKES = 5


def played(fn):
    """Keep what has been rendered: a loop asks for the same note many times."""
    store = {}

    @functools.wraps(fn)
    def f(m, v=0.8, d=0.5, i=0, **k):
        vq = max(round(float(v) * 10), 1) / 10
        key = (round(float(m), 3), vq, round(float(d), 2), i % TAKES, tuple(sorted(k.items())))
        if key not in store:
            store[key] = np.asarray(fn(key[0], vq, max(key[2], 0.02), key[3], **k), np.float32)
        return store[key] * (float(v) / vq)
    f.forget = store.clear
    return f


def hit(fn):
    store = {}

    @functools.wraps(fn)
    def f(v=0.8, i=0, **k):
        vq = max(round(float(v) * 8), 1) / 8
        key = (vq, i % 7, tuple(sorted(k.items())))
        if key not in store:
            store[key] = np.asarray(fn(vq, key[1], **k), np.float32)
        return store[key] * (float(v) / vq)
    f.forget = store.clear
    return f


def _burst(n, r, a, t60, *specs):
    """A short filtered noise with a fast attack."""
    t = time(n)
    return filt(r.standard_normal(n), *specs) * rise(t, a) * fall(t, t60)


# --- struck -----------------------------------------------------------------------------------------------------------

@played
def kalimba(m, v, d, i):
    """Flattened nails on a parcel. The bottle cap on the board buzzes only while the note is loud."""
    r = rng("kalimba", m, i)
    f = float(hz(m) * cents(r.normal(0, 2.0)))
    T = 1.55 * (440.0 / f) ** 0.5
    n = secs(min(T * 1.1, 3.2))
    t = time(n)
    bend = 1.0 + 0.004 * v * np.exp(-t / 0.018)
    y = modes(n, [f, 2 * f, 3.01 * f, 5.42 * f * r.uniform(0.985, 1.015), 6.31 * f * r.uniform(0.985, 1.015), 11.7 * f],
              [0.56, 0.10 + 0.08 * v, 0.045, 0.21 * v, 0.12 * v, 0.045 * v], [T, T * 0.55, T * 0.35, 0.24, 0.17, 0.06],
              r.uniform(0, TAU, 6) * [0, 1, 1, 1, 1, 1], bend)
    cap = np.maximum(np.abs(y) - 0.34, 0.0) * np.sign(y)
    y += filt(cap, ("bp", 3100.0, 0.8)) * 1.1 * v
    y += modes(n, [172 * r.uniform(0.97, 1.03), 241, 418], np.array([0.10, 0.07, 0.05]) * (0.4 + 0.6 * v), [0.10, 0.08, 0.05], r.uniform(0, 1, 3))
    k = secs(0.012)
    y[:k] += _burst(k, r, 0.0004, 0.006, ("bp", 2400.0, 0.7)) * 0.10 * (0.3 + v)
    return edges(y * (0.25 + 0.75 * v), 0.0006, 0.05)


@played
def music_box(m, v, d, i):
    """A steel comb in a shoe box: a pure tone with a slow shimmer, a glint two and a half octaves up, a pin letting go."""
    r = rng("box", m, i)
    f = float(hz(m) * cents(r.normal(0, 1.5)))
    T = 2.5 * (880.0 / f) ** 0.55
    n = secs(min(T * 1.05, 4.0))
    y = modes(n, [f, f * 1.0012, 2.002 * f, 6.25 * f * r.uniform(0.99, 1.01), 17.4 * f],
              [0.46, 0.17, 0.030, 0.10 * (0.4 + v), 0.03 * v], [T, T * 0.8, T * 0.4, 0.26, 0.045], [0, r.uniform(-0.8, 0.8), 0, r.uniform(0, TAU), 0])
    y += modes(n, [327, 505, 1890, 3170], np.array([0.045, 0.03, 0.012, 0.010]) * v, [0.06, 0.05, 0.05, 0.04], r.uniform(0, 1, 4))
    k = secs(0.006)
    y[:k] += _burst(k, r, 0.0002, 0.0025, ("bp", 5200.0, 0.8)) * 0.07 * v
    return edges(y * (0.3 + 0.7 * v), 0.0004, 0.08)


@played
def celesta(m, v, d, i):
    """Felt on small steel plates over wooden tubes."""
    r = rng("celesta", m, i)
    f = float(hz(m) * cents(r.normal(0, 1.2)))
    T = 1.9 * (523.0 / f) ** 0.5
    n = secs(min(T * 1.1, 3.4))
    y = modes(n, [f, f * 0.9991, 2 * f, 2.76 * f, 4.02 * f, 5.41 * f], [0.5, 0.16, 0.05, 0.05 * v, 0.075 * v, 0.022 * v],
              [T, T * 0.7, T * 0.45, 0.22, 0.30, 0.09], r.uniform(0, 1, 6) * [0, 0.8, 1, 6, 6, 6])
    y += modes(n, [214, 390], [0.05 * v, 0.03 * v], [0.05, 0.04])
    k = secs(0.01)
    y[:k] += _burst(k, r, 0.001, 0.007, ("bp", 1500.0, 0.6)) * 0.035 * v
    return edges(y * (0.3 + 0.7 * v), 0.0015, 0.08)


@played
def glass(m, v, d, i):
    """A drinking glass, tapped. Each mode is a pair, because no glass is round."""
    r = rng("glass", m, i)
    f = float(hz(m) * cents(r.normal(0, 1.5)))
    s = (523.0 / f) ** 0.4
    n = secs(min(2.9 * s, 3.8))
    fs, am, ts = [], [], []
    for k, a, T in ((1.0, 0.50, 2.7), (2.32, 0.15 * (0.4 + v), 1.3), (4.25, 0.07 * v, 0.6), (6.63, 0.03 * v, 0.3)):
        split = r.uniform(0.0006, 0.0018)
        fs += [f * k, f * k * (1 + split)]
        am += [a * 0.6, a * 0.4]
        ts += [T * s, T * s * 0.85]
    y = modes(n, fs, am, ts, r.uniform(0, TAU, 8) * [0, 0.12, 1, 1, 1, 1, 1, 1])
    k = secs(0.004)
    y[:k] += _burst(k, r, 0.0003, 0.002, ("bp", 4200.0, 0.8)) * 0.05 * v
    return edges(y * (0.3 + 0.7 * v), 0.0008, 0.1)


@played
def tines(m, v, d, i):
    """Electric piano off a worn tape: a tine, its short bell, and a pickup that bites when it is hit."""
    r = rng("tines", m, i)
    f = float(hz(m) * cents(r.normal(0, 1.5)))
    T = 4.2 * (262.0 / f) ** 0.45
    n = secs(min(d + 0.35, T))
    t = time(n)
    ph = TAU * turn(f, n)
    ix = (0.35 + 1.75 * v ** 1.5) * np.exp(-t / (0.30 * (262.0 / f) ** 0.3)) + 0.26
    y = np.sin(ph + ix * np.sin(ph + 0.3)) * fall(t, T)
    bell = f * 13.9
    if bell < 9000:
        y += 0.17 * v * np.sin(TAU * bell * t) * fall(t, 0.20)
    y += 0.08 * v * np.sin(3.98 * ph) * fall(t, 0.6)
    y = y + 0.30 * (y * y - 0.5 * fall(t, T) ** 2)
    k = secs(0.012)
    y[:k] += _burst(k, r, 0.0015, 0.008, ("lp", 900.0, 0.7)) * 0.10 * v
    return edges(y * rise(t, 0.0025) * gate(t, d, 0.16) * (0.2 + 0.8 * v) * 0.45, 0.0005, 0.02)


@played
def felt(m, v, d, i):
    """An upright piano with a strip of felt between hammers and strings, microphones inside. Stereo."""
    r = rng("felt", m, i)
    f = float(hz(m) * cents(r.normal(0, 0.8)))
    B = 3.2e-4 * 2.0 ** ((m - 60) / 8.0)
    k = np.arange(1, min(int(6500.0 / f), 34) + 1)
    fk = k * f * np.sqrt(1.0 + B * k * k)
    a = (0.25 + np.abs(np.sin(np.pi * k / 7.6))) * k ** -0.85 * np.exp(-fk / (650.0 + 2300.0 * v ** 1.6))
    T = 6.5 * 2.0 ** (-(m - 60) / 20.0) / (1.0 + fk / 1500.0)
    rel = 0.32 if m < 60 else 0.24
    n = secs(min(d + rel, 6.0))
    t = time(n)
    out = np.zeros((2, n))
    for j in range(len(k)):
        env = 0.62 * fall(t, T[j] * 0.30) + 0.38 * fall(t, T[j])
        w = fk[j] * cents(r.normal(0, 0.45))
        beat = 1.0 + r.uniform(0.0002, 0.0007)
        p = r.uniform(0, TAU)
        s1 = np.sin(TAU * w * t + p)
        s2 = np.sin(TAU * w * beat * t + p + r.uniform(-0.5, 0.5))
        pan = r.uniform(-0.28, 0.28) + np.clip((m - 60) / 70.0, -0.35, 0.35)
        out[0] += a[j] * env * (s1 * 0.6 + s2 * 0.4) * (1 - pan)
        out[1] += a[j] * env * (s1 * 0.4 + s2 * 0.6) * (1 + pan)
    out *= rise(t, 0.003 + 0.005 * (1 - v)) * gate(t, d, rel) * 0.42
    q = secs(0.06)
    thump = _burst(q, r, 0.002, 0.045, ("lp", 330.0, 0.8), ("hp", 60.0)) * 0.13 * (0.3 + v)
    brush = _burst(q, r, 0.004, 0.03, ("bp", 1900.0, 0.5)) * 0.012
    q = min(q, n)
    out[:, :q] += (thump + brush)[:q]
    return edges(out * (0.18 + 0.82 * v), 0.0008, 0.03)


@played
def prepared(m, v, d, i):
    """The same piano after somebody put bolts, a rubber and a spoon between the strings."""
    r = rng("prepared", m, i)
    pr = rng("bolt", int(m))                            # what sits on this string stays there
    f = float(hz(m) * cents(r.normal(0, 1.5)))
    n = secs(min(d, 0.5) + 0.35)
    ks = np.array([1.0, 2.004, 3.02, 4.05, 5.1, 6.2])
    T = np.array([0.75, 0.42, 0.33, 0.24, 0.18, 0.12]) * (262.0 / f) ** 0.3
    y = modes(n, f * ks, np.array([0.55, 0.30, 0.20, 0.13, 0.08, 0.05]) * [1, 1, .5 + v / 2, .4 + .6 * v, v, v], T, r.uniform(0, TAU, 6))
    b = f * pr.uniform(2.35, 2.75), f * pr.uniform(3.4, 3.8), f * pr.uniform(5.6, 7.1)
    y += modes(n, b, np.array([0.16, 0.12, 0.07]) * v, [0.20, 0.13, 0.08], r.uniform(0, TAU, 3))
    y += modes(n, [146, 233, 377, 910], np.array([0.17, 0.10, 0.08, 0.04]) * (0.3 + v), [0.07, 0.06, 0.045, 0.02], r.uniform(0, 1, 4))
    q = secs(0.012)
    y[:q] += _burst(q, r, 0.0004, 0.006, ("bp", 2900.0, 0.7)) * 0.16 * v
    return edges(y * gate(time(n), max(d, 0.08), 0.22) * (0.25 + 0.75 * v) * 0.8, 0.0006, 0.04)


# --- plucked ----------------------------------------------------------------------------------------------------------

@played
def rubber(m, v, d, i):
    """A rubber band stretched over a parcel: the pitch gives when it is pulled, and the box says boo."""
    r = rng("rubber", m, i)
    f = float(hz(m))
    n = secs(min(d, 1.8) + 0.10)
    t = time(n)
    fr = f * (1.0 + 0.028 * v * np.exp(-t / 0.030) + 0.0035 * np.sin(TAU * 9.0 * t + 1.0) * np.exp(-t / 0.16))
    ph = TAU * turn(fr, n)
    T = 1.7 * (55.0 / f) ** 0.25
    y = np.zeros(n)
    for k in range(1, 15):
        if k * f > 5000:
            break
        a = np.abs(np.sin(np.pi * k * 0.205)) / k ** (1.18 - 0.25 * v) * (1.3 if k == 1 else 1.0)
        y += a * np.sin(k * ph + (0 if k == 1 else r.uniform(-0.6, 0.6))) * fall(t, T / (1.0 + 0.46 * (k - 1)))
    y += modes(n, [92, 168, 251], [0.10 * v, 0.09 * v, 0.05 * v], [0.12, 0.08, 0.06])
    q = secs(0.014)
    y[:q] += _burst(q, r, 0.0006, 0.009, ("bp", 1300.0, 0.7)) * 0.20 * v
    y = hot(y * 0.9, 0.9 + 0.7 * v, 0.18)
    return edges(y * gate(t, d, 0.05) * (0.3 + 0.7 * v) * 0.55, 0.0015, 0.01)


@played
def lute(m, v, d, i, tin=1.0):
    """Two wires over a biscuit tin, plucked with a bottle cap."""
    f = float(hz(m))
    out = 0.0
    n = secs(min(d, 1.6) + 0.30)
    for s in range(2):
        r = rng("lute", m, i, s)
        fs = f * float(cents(r.normal((-3.2, 3.2)[s], 1.0)))
        per = SR / fs
        e = r.standard_normal(int(per * 1.0) + 40)
        e = filt(e * np.hanning(len(e)) ** 0.5, ("lp", 1500.0 + 5200.0 * v ** 1.4, 0.6))
        c = int(per * (0.13 + 0.03 * r.random()))      # where the pick is
        e = np.concatenate([e, np.zeros(c)]) - 0.85 * np.concatenate([np.zeros(c), e])
        y = string(fs, n, e, 1.9 * (196.0 / fs) ** 0.45, 0.34 + 0.22 * (1 - v))
        lag = secs(0.0015 + 0.006 * r.random()) * s
        out = out + np.concatenate([np.zeros(lag), y])[:n] * (1.0, 0.75)[s]
    r = rng("lute", m, i, "body")
    out = out / (np.abs(out[:secs(0.05)]).max() + 1e-9)
    body = filt(out, ("bp", 335.0, 4.0)) * 0.8 + filt(out, ("bp", 815.0, 6.0)) * 0.7 + filt(out, ("bp", 1490.0, 7.0)) * 0.55 + filt(out, ("bp", 2650.0, 5.0)) * 0.4
    y = filt(out * 0.75 + body * tin, ("hp", 110.0), ("lp", 7200.0, 0.6))
    q = secs(0.006)
    y[:q] += _burst(q, r, 0.0003, 0.003, ("bp", 3600.0, 0.8)) * 0.18 * v
    return edges(y * gate(time(n), d, 0.10) * (0.2 + 0.8 * v) * 0.5, 0.0005, 0.04)


# --- blown and bowed ---------------------------------------------------------------------------------------------------

@played
def bottle(m, v, d, i):
    """Breath over a bottle."""
    r = rng("bottle", m, i)
    f = float(hz(m) * cents(r.normal(0, 3)))
    n = secs(d + 0.16)
    t = time(n)
    fr = f * cents(-55.0 * np.exp(-t / 0.035) + 5.0 * np.sin(TAU * 4.6 * t + r.uniform(0, 6)) * rise(t - 0.2, 0.3))
    ph = TAU * turn(fr, n)
    puff = filt(r.standard_normal(n), ("lp", 26.0, 0.7))
    env = rise(t, 0.045 + 0.03 * (1 - v)) * gate(t, d, 0.13) * (1.0 - 0.22 * rise(t, 0.35)) * (1.0 + 0.9 * puff)
    y = np.sin(ph) + 0.13 * v * np.sin(2 * ph + 0.4) + 0.075 * v * np.sin(3 * ph + 1.0)
    air = filt(r.standard_normal(n), ("bp", min(f * 1.0, 9000.0), 5.0)) * 1.1 + filt(r.standard_normal(n), ("bp", min(f * 3.1, 9000.0), 1.2)) * 0.16
    chiff = filt(r.standard_normal(n), ("bp", 2600.0, 0.6)) * bump(t, 0.018, 0.012) * 0.30 * v
    return edges((y * env * 0.42 + air * env * 0.12 + chiff * 0.25) * (0.25 + 0.75 * v), 0.002, 0.02)


@played
def organ(m, v, d, i):
    """A small pipe organ made of drinking straws, more milk than church."""
    r = rng("organ", m, i)
    f = float(hz(m)) * 0.5
    n = secs(d + 0.07)
    t = time(n)
    bars = {1: 0.42, 2: 1.0, 3: 0.24, 4: 0.40, 6: 0.17, 8: 0.11, 12: 0.03}
    shelf = np.stack([cycle([bars.get(k, 0.0) if k * f < 9000 else 0.0 for k in range(1, 13)], rng("organ", int(m)).uniform(0, TAU, 12))] * 2)
    y = play(shelf, turn(f, n, r.random())) * 0.30
    y += 0.13 * v * np.sin(TAU * f * 6 * t) * fall(t, 0.35)
    q = secs(0.01)
    y[:q] += _burst(q, r, 0.0008, 0.006, ("bp", 1800.0, 0.6)) * 0.05
    return edges(hot(y, 1.1, 0.15) * rise(t, 0.012) * gate(t, d, 0.06) * (0.3 + 0.7 * v), 0.001, 0.01)


@played
def reed(m, v, d, i):
    """Squeeze box: three reeds a hair apart, bellows behind them. Stereo."""
    r = rng("reed", m, i)
    f = float(hz(m))
    n = secs(d + 0.14)
    t = time(n)
    shelf = bank("reed", round(f, 2), (700.0, 1500.0, 2900.0), 1.6, 0.0, ((420.0, 520.0, 1.0), (1250.0, 900.0, 0.55), (2700.0, 1300.0, 0.22)), 3)
    env = rise(t, 0.07) * gate(t, d, 0.12) * (0.86 + 0.14 * np.sin(np.pi * np.clip(t / max(d, 0.1), 0, 1)))
    pos = np.clip(env * (0.9 + 0.9 * v), 0, 1.95)
    out = np.zeros((2, n))
    for c, pan, g in ((-7.5, -0.7, 0.55), (0.5, 0.0, 1.0), (8.5, 0.7, 0.55)):
        y = play(shelf, turn(f * float(cents(c + r.normal(0, 0.7))), n, r.random()), pos) * g
        out[0] += y * (1 - pan) * 0.5
        out[1] += y * (1 + pan) * 0.5
    chiff = filt(r.standard_normal(n), ("bp", 1600.0, 0.6)) * bump(t, 0.02, 0.014) * 0.02
    high = 10 ** (np.clip((m - 70.0) * 0.6, 0.0, 7.0) / 20)        # small reeds are filed thinner, so that they speak up
    return edges((out * 0.30 * env * high + chiff) * (0.3 + 0.7 * v), 0.002, 0.02)


BODY = ((290.0, 130.0, 0.8), (470.0, 180.0, 1.0), (880.0, 420.0, 0.75), (1500.0, 700.0, 0.55), (2700.0, 1500.0, 0.55))


@played
def strings(m, v, d, i, attack=0.022, release=0.10, players=5, top=4300.0):
    """A handful of players on cigar-box fiddles. Short by default. Stereo."""
    r = rng("strings", m, i)
    f = float(hz(m))
    n = secs(d + release + 0.02)
    t = time(n)
    shelf = bank("saw", round(f, 2), (900.0, 2000.0, top), 1.5, 0.0, BODY, 5)
    out = np.zeros((2, n))
    for p in range(players):
        late = r.uniform(0, min(attack * 0.5, 0.012))
        env = rise(t - late, attack * r.uniform(0.8, 1.25)) * gate(t, d + r.uniform(-0.008, 0.008), release)
        vib = 9.0 * np.sin(TAU * r.uniform(4.9, 5.9) * t + r.uniform(0, TAU)) * rise(t - 0.16, 0.35) if d > 0.35 else 0.0
        fr = f * cents(r.normal(0, 5.5) + vib - 16.0 * np.exp(-t / 0.02)) if d > 0.35 else f * cents(r.normal(0, 5.5) - 14.0 * np.exp(-t / 0.018))
        start = r.random() * (1.0 if d > 0.35 else 0.3)     # short notes: bows bite together
        y = play(shelf, turn(fr, n, start), np.clip((0.55 + 1.25 * v) * (0.6 + 0.4 * env) + 0.5 * v * np.exp(-t / 0.05), 0, 1.95)) * env
        pan = (p / max(players - 1, 1) - 0.5) * 1.3
        out[0] += y * (1 - pan) * 0.5
        out[1] += y * (1 + pan) * 0.5
    rosin = filt(r.standard_normal(n), ("bp", 3300.0, 0.6)) * rise(t, 0.006) * fall(t, 0.10) * 0.05 * v
    return edges((out / players ** 0.6 * 0.55 + rosin) * (0.25 + 0.75 * v), 0.001, 0.02)


@played
def pad(m, v, d, i, kind="saw", cuts=(420.0, 850.0, 1700.0), attack=0.7, release=1.3, voices=6, spread=8.0, open=(0.4, 1.4, 0.8)):
    """An old analogue machine warming up. open: brightness at the start, at the height and at the end. Stereo."""
    r = rng("pad", m, i, kind)
    f = float(hz(m))
    n = secs(d + release)
    t = time(n)
    shelf = bank(kind, round(f, 2), cuts, 2.0, 0.35, (), 7)
    env = rise(t, attack) * gate(t, d, release)
    pos = curve(t, (0, open[0]), (min(attack * 1.4, d * 0.6), open[1]), (max(d, attack * 1.5), open[2]), (n / SR, open[2] * 0.6))
    out = np.zeros((2, n))
    for j in range(voices):
        c = (j / max(voices - 1, 1) - 0.5) * 2 * spread + r.normal(0, 1.2)
        drift = 2.2 * np.sin(TAU * r.uniform(0.13, 0.4) * t + r.uniform(0, TAU))
        y = play(shelf, turn(f * cents(c + drift), n, r.random()), pos)
        pan = ((j * 2) % voices / max(voices - 1, 1) - 0.5) * 1.5
        out[0] += y * (1 - pan) * 0.5
        out[1] += y * (1 + pan) * 0.5
    return edges(out * env / voices ** 0.6 * 0.42 * (0.3 + 0.7 * v), 0.002, 0.03)


OOH = ((330.0, 110.0, 1.0), (790.0, 160.0, 0.42), (2300.0, 380.0, 0.055), (3250.0, 500.0, 0.03))
AAH = ((640.0, 170.0, 1.0), (1090.0, 200.0, 0.62), (2500.0, 420.0, 0.15), (3350.0, 550.0, 0.08))


@played
def choir(m, v, d, i, attack=0.7, release=1.2, singers=8, aah=0.5):
    """People humming behind windows. aah: how far the mouths open. Stereo."""
    r = rng("choir", m, i)
    f = float(hz(m))
    n = secs(d + release)
    t = time(n)
    a = bank("glottis", round(f, 2), (3600.0,), 1.5, 0.0, OOH, 11)
    b = bank("glottis", round(f, 2), (4600.0,), 1.5, 0.0, AAH, 11)
    a, b = a / np.abs(a).max(), b / np.abs(b).max()
    shelf = np.stack([a[0], b[0]])
    mouth = np.clip(aah * rise(t, max(d * 0.6, attack)) * (0.65 + 0.35 * np.sin(np.pi * np.clip(t / d, 0, 1))), 0.0, 0.98)
    out = np.zeros((2, n))
    for j in range(singers):
        late = r.uniform(0, 0.12) * min(attack, 1.0)
        env = rise(t - late, attack * r.uniform(0.85, 1.2)) * gate(t, d - r.uniform(0, 0.06), release * r.uniform(0.8, 1.0))
        vib = r.uniform(7, 14) * np.sin(TAU * r.uniform(4.5, 5.6) * t + r.uniform(0, TAU)) * rise(t - 0.3, 0.6)
        fr = f * cents(r.normal(0, 5.0) + vib + 3.5 * np.sin(TAU * r.uniform(0.3, 0.9) * t + r.uniform(0, TAU)) - 25.0 * np.exp(-t / 0.09))
        y = play(shelf, turn(fr, n, r.random()), mouth) * env
        pan = (j / (singers - 1) - 0.5) * 1.7
        out[0] += y * (1 - pan) * 0.5
        out[1] += y * (1 + pan) * 0.5
    breath = wash(n, lambda q, _: hill(q, 900.0, 0.5) + 0.5 * hill(q, 2600.0, 0.35), "breath", m, i) * rise(t, attack) * gate(t, d, release)
    return edges((out / singers ** 0.55 * 0.5 + breath * 0.010) * (0.3 + 0.7 * v), 0.002, 0.03)


@played
def rubbed_glass(m, v, d, i, attack=0.35, release=0.9):
    """A wet finger on the rim. Stereo."""
    r = rng("rubbed", m, i)
    f = float(hz(m) * cents(r.normal(0, 1.5)))
    n = secs(d + release)
    t = time(n)
    env = rise(t, attack) * gate(t, d, release)
    out = []
    for c in range(2):
        ph = TAU * turn(f * (1.0 + 0.0006 * c) * cents(2.0 * np.sin(TAU * 0.3 * t + r.uniform(0, 6))), n)
        slip = 1.0 + 0.10 * np.sin(TAU * r.uniform(3.4, 4.6) * t + r.uniform(0, 6))
        out.append((np.sin(ph) + 0.09 * np.sin(2.0 * ph + 1) + 0.05 * v * np.sin(2.32 * ph) + 0.018 * np.sin(4.25 * ph)) * slip)
    skin = filt(r.standard_normal(n), ("bp", min(f * 2.3, 8000.0), 1.5)) * 0.012
    return edges((np.stack(out) + skin) * env * 0.4 * (0.3 + 0.7 * v), 0.002, 0.03)


# --- machines ----------------------------------------------------------------------------------------------------------

@played
def blip(m, v, d, i, kind="pulse", cuts=(500.0, 1300.0, 3000.0, 6200.0), sharp=0.09, ring=0.28):
    """Sequencer note: bright for a moment, then gone. Stereo."""
    r = rng("blip", m, i, kind)
    f = float(hz(m))
    n = secs(max(d, 0.05) + ring)
    t = time(n)
    shelf = bank(kind, round(f, 2), cuts, 2.0, 0.6, (), 9)
    pos = (0.5 + 2.4 * v) * np.exp(-t / sharp) + 0.15
    env = rise(t, 0.0025) * (0.75 * fall(t, ring * 1.6) + 0.25 * fall(t, ring * 3.0)) * gate(t, max(d, 0.05), ring)
    a = play(shelf, turn(f * float(cents(-4 + r.normal(0, 1))), n, r.random()), pos)
    b = play(shelf, turn(f * float(cents(4 + r.normal(0, 1))), n, r.random()), pos)
    return edges(np.stack([a * 0.8 + b * 0.35, b * 0.8 + a * 0.35]) * env * 0.42 * (0.25 + 0.75 * v), 0.0008, 0.02)


@played
def synth_bass(m, v, d, i, cuts=(130.0, 280.0, 620.0, 1500.0), sharp=0.11):
    """Transistor bass with a soft edge."""
    r = rng("sbass", m, i)
    f = float(hz(m))
    n = secs(d + 0.06)
    t = time(n)
    a = bank("saw", round(f, 2), cuts, 2.0, 0.7, (), 0)
    b = bank("square", round(f, 2), cuts, 2.0, 0.4, (), 0)
    pos = (0.7 + 1.9 * v) * np.exp(-t / sharp) + 0.35
    y = play(a, turn(f * float(cents(2.5)), n, 0.0), pos) * 0.55 + play(b, turn(f * float(cents(-2.5)), n, 0.25), pos) * 0.45
    y += 0.55 * np.sin(TAU * f * t)
    y = hot(y * 0.55, 1.2, 0.12)
    return edges(y * rise(t, 0.004) * (0.72 + 0.28 * fall(t, 0.7)) * gate(t, d, 0.05) * (0.35 + 0.65 * v) * 0.7, 0.001, 0.008)


@played
def stab(m, v, d, i, cuts=(700.0, 1500.0, 3200.0)):
    """One note of a house chord, sampled off a cassette. Stereo."""
    r = rng("stab", m, i)
    f = float(hz(m))
    n = secs(d + 0.22)
    t = time(n)
    shelf = bank("saw", round(f, 2), cuts, 2.0, 0.3, (), 13)
    pos = 0.4 + 1.4 * v * np.exp(-t / 0.12)
    out = np.zeros((2, n))
    for j, c in enumerate((-9.0, -3.0, 4.0, 10.0)):
        y = play(shelf, turn(f * float(cents(c + r.normal(0, 1))), n, r.random()), pos)
        pan = (-0.7, 0.4, -0.4, 0.7)[j]
        out[0] += y * (1 - pan) * 0.5
        out[1] += y * (1 + pan) * 0.5
    bell = np.sin(TAU * f * t + 0.9 * v * np.exp(-t / 0.2) * np.sin(TAU * f * t)) * fall(t, 1.4)
    return edges((out * 0.20 + bell * 0.22) * rise(t, 0.004) * fall(t, 1.7) * gate(t, d, 0.2) * (0.3 + 0.7 * v), 0.001, 0.02)


# --- one breath ---------------------------------------------------------------------------------------------------------

def contour(notes, glide=0.055, scoop=0.0, vib=(5.4, 18.0, 0.28), attack=0.035, release=0.09, swell=0.18, dip=0.12, key=0):
    """How a player gets from note to note. Returns start time, pitch in Hz, loudness and note age, at audio rate.
    Notes that touch are tied: the pitch slides, the breath only dips. scoop: cents below when a note starts afresh."""
    r = rng("contour", key, len(notes), round(float(notes[0][0]), 3), notes[0][2])
    notes = sorted(notes)
    t0 = notes[0][0]
    hop = 32
    end = max(s + d for s, d, _, _ in notes) - t0 + release + 0.05
    t = np.arange(0.0, end + 2 * hop / SR, hop / SR)
    pitch = np.full(len(t), float(notes[0][2]))
    amp, wide = np.zeros(len(t)), np.zeros(len(t))
    last_end, last_m = -9.0, None
    for j, (s, d, m, v) in enumerate(notes):
        s = s - t0
        tied = s - last_end < 0.035
        follows = j + 1 < len(notes) and notes[j + 1][0] - t0 - (s + d) < 0.035
        if tied:
            g = glide * (1.0 + 0.03 * abs(m - last_m))
            u = np.clip((t - s + g * 0.55) / g, 0, 1)
            here = t >= s - g * 0.55
            now = pitch[min(int(np.argmax(here)), len(t) - 1)]      # maybe still on the way to the last note
            pitch = np.where(here, now + (m - now) * u * u * (3 - 2 * u), pitch)
        else:
            here = t >= s
            pitch = np.where(here, m - scoop / 100.0 * np.exp(-np.maximum(t - s, 0) / 0.045), pitch)
        age = np.maximum(t - s, 0.0)
        body = (1.0 - swell) + swell * np.sin(np.pi * np.clip(age / max(d, 0.05), 0, 1) ** 0.8)
        up = np.where(t >= s - 0.02, 1.0 - dip * np.exp(-((t - s) / 0.030) ** 2), 0.0) if tied else rise(t - s, attack)
        down = np.where(t < s + d, 1.0, 0.0) if follows else gate(t - s, d, release)
        mine = t >= s - (0.02 if tied else 0.0)          # the pitch leaves early, the breath hands over at the note
        amp = np.where(mine, v * body * up * down, amp)
        deep = rise(age - vib[2], 0.40) * (1.0 if d > vib[2] * 1.4 else 0.0)
        wide = np.where(mine, deep, wide)
        last_end, last_m = s + d, m
    k = signal.windows.hann(9)
    amp = np.convolve(np.pad(amp, 4, mode="edge"), k / k.sum(), "valid")
    rate = vib[0] * (1.0 + 0.05 * np.sin(TAU * 0.31 * t + r.uniform(0, 6)))
    pitch = pitch + vib[1] / 100.0 * wide * np.sin(TAU * np.cumsum(rate) * hop / SR + r.uniform(0, 6))
    pitch = pitch + 0.035 * np.sin(TAU * 0.7 * t + r.uniform(0, 6)) + 0.02 * np.sin(TAU * 2.3 * t + r.uniform(0, 6))
    n = secs(end)
    at = np.arange(n) / hop
    return t0, hz(np.interp(at, np.arange(len(t)), pitch)), np.interp(at, np.arange(len(t)), amp), r


def whistle(notes, key=0, air=1.0):
    """Somebody whistling on a roof."""
    t0, f, a, r = contour(notes, 0.07, 45.0, (5.3, 26.0, 0.26), 0.045, 0.09, 0.22, 0.16, key)
    n = len(f)
    ph = TAU * turn(f)
    breath = filt(r.standard_normal(n), ("lp", 170.0, 0.7)) * 3.2
    hiss = filt(r.standard_normal(n), ("bp", 5200.0, 0.5))
    shake = 1.0 + 0.5 * filt(r.standard_normal(n), ("lp", 9.0, 0.7))
    y = np.sin(ph) + 0.045 * np.sin(2 * ph + 0.5) + 0.012 * np.sin(3 * ph)
    y = y * a * shake + air * (breath * np.sin(ph + 0.8) * 0.075 * a ** 0.7 + hiss * 0.0035 * a)
    return t0, edges(y * 0.6, 0.002, 0.02)


def melodica(notes, key=0, bright=1.0):
    """A toy with a keyboard and one breath: a single reed, a little nasal, a little shy."""
    t0, f, a, r = contour(notes, 0.035, 12.0, (5.2, 11.0, 0.30), 0.045, 0.07, 0.20, 0.18, key)
    n = len(f)
    mid = round(float(np.median(f)), 1)
    shelf = bank("reed", mid, (1100.0, 2200.0, 4200.0), 1.6, 0.0, ((520.0, 600.0, 1.0), (1500.0, 1100.0, 0.7), (3300.0, 1500.0, 0.4)), 29)
    shake = 1.0 + 0.4 * filt(r.standard_normal(n), ("lp", 7.0, 0.7))
    y = play(shelf, turn(f, None, r.random()), np.clip((0.3 + 1.9 * a) * bright, 0, 1.95)) * a * shake
    return t0, edges(y * 0.6 + filt(r.standard_normal(n), ("bp", 2400.0, 0.5)) * 0.010 * a, 0.002, 0.02)


CUP = ((420.0, 420.0, 1.0), (1000.0, 520.0, 0.55), (1900.0, 700.0, 0.20), (3000.0, 900.0, 0.05))


def brass(notes, key=0, bright=1.0, players=2):
    """A horn with a paper cup over the bell. Stereo."""
    out = 0.0
    for p in range(players):
        t0, f, a, r = contour(notes, 0.06, 38.0, (5.0, 13.0, 0.34), 0.05 + 0.01 * p, 0.10, 0.26, 0.22, (key, p))
        n = len(f)
        mid = float(np.median(f))
        shelf = bank("saw", round(mid, 1), (420.0, 850.0, 1700.0, 3200.0), 1.6, 0.0, CUP, 17)
        lip = 1.0 + 0.35 * filt(r.standard_normal(n), ("lp", 14.0, 0.7))
        y = play(shelf, turn(f * float(cents((-4.0, 5.0, 0.0)[p])), None, r.random()), np.clip(3.1 * bright * a ** 1.15, 0, 2.95)) * a ** 1.1 * lip
        air = filt(r.standard_normal(n), ("bp", 1400.0, 0.5)) * 0.018 * a
        pan = (-0.35, 0.35, 0.0)[p]
        y = (y * 0.95 + air) * (1.0, 0.6, 0.5)[p]
        out = out + np.stack([y * (1 - pan), y * (1 + pan)]) * 0.5
    return t0, edges(out, 0.002, 0.02)


def lead(notes, key=0, cuts=(600.0, 1200.0, 2400.0, 4600.0), glide=0.06, bright=1.0, kind="saw"):
    """The solo voice of a small synthesiser that has seen better days. Stereo."""
    t0, f, a, r = contour(notes, glide, 20.0, (5.5, 17.0, 0.24), 0.018, 0.14, 0.15, 0.10, key)
    n = len(f)
    mid = float(np.median(f))
    shelf = bank(kind, round(mid * 1.2, 1), cuts, 2.0, 0.45, (), 19)
    sq = bank("square", round(mid * 1.2, 1), cuts, 2.0, 0.2, (), 19)
    pos = np.clip((0.7 + 2.0 * a) * bright, 0, 2.95)
    out = np.zeros((2, n))
    for c, pan, g, s in ((-6.0, -0.7, 0.8, shelf), (6.0, 0.7, 0.8, shelf), (0.0, 0.0, 0.55, sq)):
        y = play(s, turn(f * float(cents(c)), None, r.random()), pos) * g
        out[0] += y * (1 - pan) * 0.5
        out[1] += y * (1 + pan) * 0.5
    return t0, edges(out * a * 0.42, 0.002, 0.02)


def solo_strings(notes, key=0, players=4, bright=1.0):
    """The fiddles again, singing. Stereo."""
    out = 0.0
    for p in range(players):
        t0, f, a, r = contour(notes, 0.075, 22.0, (rng("vib", p).uniform(5.1, 5.9), 17.0, 0.22), 0.11, 0.18, 0.24, 0.14, (key, p))
        n = len(f)
        shelf = bank("saw", round(float(np.median(f)) * 1.1, 1), (900.0, 2000.0, 3900.0), 1.5, 0.0, BODY, 23 + p)
        y = play(shelf, turn(f * float(cents(r.normal(0, 4.5))), None, r.random()), np.clip((0.5 + 1.3 * a) * bright, 0, 1.95)) * a
        pan = (p / max(players - 1, 1) - 0.5) * 1.3
        out = out + np.stack([y * (1 - pan), y * (1 + pan)]) * 0.5
    slip = np.mod(turn(f), 1.0) ** 3                    # rosin only hisses while the string slips
    bow = filt(r.standard_normal(n) * slip, ("bp", 2700.0, 0.7), ("lp", 5200.0)) * a ** 1.3 * 0.010
    return t0, edges(out / players ** 0.6 * 0.55 + bow, 0.002, 0.02)


def whale(notes, key=0, glide=0.9):
    """Something enormous, singing with its mouth closed."""
    t0, f, a, r = contour(notes, glide, 180.0, (3.1, 22.0, 0.5), 0.35, 0.7, 0.45, 0.05, key)
    n = len(f)
    ph = TAU * turn(f)
    t = time(n)
    throat = 0.5 + 0.5 * np.sin(TAU * 0.37 * t + r.uniform(0, 6))
    y = np.sin(ph + 0.35 * throat * np.sin(ph)) + (0.05 + 0.16 * throat) * np.sin(2 * ph + 0.4) + (0.02 + 0.07 * throat ** 2) * np.sin(3 * ph + 1.0)
    y += 0.12 * np.sin(0.5 * ph) * throat
    rough = filt(r.standard_normal(n), ("lp", 60.0, 0.7)) * 2.2
    return t0, edges(y * a * (1.0 + 0.16 * rough) * 0.5, 0.01, 0.05)


# --- boxes, paper, bottles, tins ------------------------------------------------------------------------------------------

@hit
def kick(v, i, low=50.0, sweep_to=1.0, box=1.0, length=0.26, click=1.0):
    """A big parcel, kicked."""
    r = rng("kick", i)
    n = secs(length * 1.7 + 0.05)
    t = time(n)
    f = low * (1.0 + 1.25 * sweep_to * np.exp(-t / 0.020) + 2.6 * sweep_to * v * np.exp(-t / 0.0045))
    y = np.sin(TAU * turn(f)) * rise(t, 0.0012) * (0.84 * np.exp(-t / (length * 0.42)) + 0.16 * np.exp(-t / (length * 0.75)))
    y += box * modes(n, np.array([97, 176, 259, 388, 604]) * r.uniform(0.98, 1.02), np.array([0.16, 0.20, 0.11, 0.07, 0.04]) * (0.4 + 0.6 * v),
                     [0.13, 0.085, 0.06, 0.04, 0.025], r.uniform(0, 1.5, 5))
    q = secs(0.03)
    y[:q] += click * (_burst(q, r, 0.0004, 0.014, ("lp", 2300.0, 0.7)) * 0.16 + _burst(q, r, 0.0003, 0.005, ("bp", 3600.0, 0.8)) * 0.05) * v
    return edges(hot(y * 0.95, 1.25, 0.1) * (0.3 + 0.7 * v) * 0.8, 0.0004, 0.03)


@hit
def snare(v, i, tone=1.0, paper=1.0, length=0.15, bright=1.0):
    """The lid of a shoe box with a sheet of paper under it."""
    r = rng("snare", i)
    n = secs(length * 2.0 + 0.06)
    t = time(n)
    fs = np.array([186, 251, 334, 483, 718, 1050]) * tone * r.uniform(0.985, 1.015)
    y = modes(n, fs, np.array([0.40, 0.18, 0.23, 0.13, 0.09, 0.05]), np.array([0.13, 0.09, 0.09, 0.06, 0.04, 0.03]), r.uniform(0, 1.2, 6),
              1.0 + 0.10 * v * np.exp(-t / 0.012))
    grain = np.maximum(filt(r.standard_normal(n), ("lp", 420.0, 0.7)) * 5.0, 0.0)
    rattle = wash(n, lambda f, _: band(f, 900.0, 5200.0 * bright, 2.0) + 0.5 * hill(f, 2300.0, 0.4), "snare", i, win=512)
    rattle = rattle * (0.55 + 0.45 * grain) * rise(t, 0.0012) * (0.7 * fall(t, length * 0.55) + 0.3 * fall(t, length * 1.7))
    q = secs(0.012)
    y[:q] += _burst(q, r, 0.0003, 0.006, ("bp", 2700.0, 0.6)) * 0.16 * v
    return edges(hot(y * 0.85 + rattle * 0.26 * paper * (0.5 + 0.5 * v), 1.1, 0.05) * (0.25 + 0.75 * v), 0.0004, 0.03)


@hit
def tap(v, i, f=420.0, dry=1.0):
    """Knuckles on board."""
    r = rng("tap", i)
    n = secs(0.16)
    fs = f * np.array([1.0, 1.58, 2.31, 3.44, 5.2]) * r.uniform(0.985, 1.015, 5)
    y = modes(n, fs, np.array([0.5, 0.26, 0.17, 0.09, 0.05]) * [1, 1, .5 + v / 2, v, v], np.array([0.10, 0.07, 0.05, 0.03, 0.018]) * dry, r.uniform(0, 1.2, 5))
    q = secs(0.008)
    y[:q] += _burst(q, r, 0.0003, 0.004, ("bp", 2600.0, 0.7)) * 0.13 * v
    return edges(y * (0.2 + 0.8 * v), 0.0003, 0.02)


@hit
def tom(v, i, f=110.0, length=0.28):
    """A drum of cardboard tube."""
    r = rng("tom", i)
    n = secs(length * 1.6)
    t = time(n)
    fr = 1.0 + 0.22 * np.exp(-t / 0.03)
    y = modes(n, f * np.array([1.0, 1.59, 2.14, 2.65]), [0.8, 0.24, 0.14, 0.07], np.array([1.0, 0.6, 0.4, 0.3]) * length * 1.3, r.uniform(0, 0.6, 4), fr)
    q = secs(0.02)
    y[:q] += _burst(q, r, 0.0005, 0.010, ("bp", 1300.0, 0.6)) * 0.15 * v
    return edges(hot(y, 1.1, 0.1) * (0.25 + 0.75 * v) * 0.8, 0.0005, 0.04)


@hit
def hat(v, i, open=0.0, foil=0.35, tone=1.0):
    """Two strips of foil, or one edge of paper, depending on the mix."""
    r = rng("hat", i)
    n = secs(0.10 + 0.32 * open)
    t = time(n)
    paper = wash(n, lambda f, _: band(f, 5200.0 * tone, 12500.0, 3.0) + 0.35 * hill(f, 7600.0 * tone, 0.25), "hat", i, win=256)
    ph = [np.sign(np.sin(TAU * (f * tone * t + r.random()))) for f in (3113.0, 4283.0, 5209.0, 6571.0, 7907.0)]
    metal = filt(sum(ph) / 5.0 * r.standard_normal(n) * 0.6 + ph[1] * ph[3] * 0.25, ("hp", 6800.0, 0.8), ("lp", 13000.0, 0.7))
    env = rise(t, 0.0008) * fall(t, 0.045 + 0.02 * v + 0.30 * open)
    return edges((paper * (1 - foil) + metal * foil) * env * 0.42 * (0.2 + 0.8 * v), 0.0003, 0.012)


@hit
def shaker(v, i, length=0.055, tone=1.0):
    """Rice in a matchbox."""
    r = rng("shaker", i)
    n = secs(length * 2.4)
    t = time(n)
    y = wash(n, lambda f, _: hill(f, 5600.0 * tone, 0.42) + 0.35 * hill(f, 2900.0 * tone, 0.3), "shaker", i, win=256)
    rice = grains(n, 1500.0 * (0.4 + 0.6 * v), lambda k, q: q.normal() * np.exp(-np.arange(60) / 9.0) * np.sin(np.arange(60) * q.uniform(0.6, 1.2)), "rice", i)
    env = np.sin(np.pi * np.clip(t / (length * 0.9), 0, 1) ** 0.75) ** 1.3 + 0.12 * fall(t, length * 2)
    return edges((y * 0.6 + filt(rice, ("hp", 3000.0)) * 0.5) * env * 0.42 * (0.2 + 0.8 * v), 0.001, 0.015)


@hit
def clap(v, i, hands=4, bright=1.0):
    """A few people, not quite together."""
    r = rng("clap", i)
    n = secs(0.30)
    y = np.zeros(n)
    t = time(n)
    for j in range(hands):
        at = j * 0.0088 + r.uniform(-0.002, 0.003) * (j > 0)
        last = j == hands - 1
        e = np.where(t >= at, np.exp(-np.maximum(t - at, 0) / (0.0055 if not last else 0.034)), 0.0) * rise(t - at, 0.0005)
        f0 = r.uniform(1050, 1650) * bright
        y += filt(r.standard_normal(n), ("bp", f0, 1.1), ("hp", 500.0)) * e * r.uniform(0.75, 1.0)
        y += filt(r.standard_normal(n), ("bp", 3300.0 * bright, 0.8)) * e * 0.35
    y += filt(r.standard_normal(n), ("bp", 1500.0, 0.6)) * fall(t, 0.26) * rise(t, 0.01) * 0.10
    return edges(y * 0.42 * (0.25 + 0.75 * v), 0.0003, 0.05)


@hit
def snap(v, i):
    """Fingers."""
    r = rng("snap", i)
    n = secs(0.12)
    t = time(n)
    y = _burst(n, r, 0.0004, 0.030, ("bp", 2150.0 * r.uniform(0.95, 1.05), 2.2)) * 1.0 + _burst(n, r, 0.0004, 0.014, ("bp", 4300.0, 1.4)) * 0.35
    y += modes(n, [1230.0, 2080.0], [0.10, 0.12], [0.025, 0.02])
    return edges(y * (0.25 + 0.75 * v) * 0.8, 0.0003, 0.02)


@hit
def clink(v, i, m=84.0, length=0.5):
    """A bottle, struck with a spoon, tuned with water."""
    r = rng("clink", i, m)
    f = float(hz(m))
    n = secs(length * 1.1)
    y = modes(n, f * np.array([1.0, 1.003, 2.71, 3.9, 5.15]), np.array([0.40, 0.20, 0.22 * v, 0.13 * v, 0.07 * v]), np.array([1.0, 0.9, 0.38, 0.22, 0.12]) * length,
              r.uniform(0, TAU, 5) * [0, 1, 1, 1, 1])
    y += modes(n, [f * 0.36], [0.07], [0.05])
    q = secs(0.005)
    y[:q] += _burst(q, r, 0.0002, 0.002, ("bp", 6000.0, 0.7)) * 0.10 * v
    return edges(y * (0.25 + 0.75 * v), 0.0003, 0.03)


@hit
def pok(v, i, m=60.0):
    """A cork, or a palm on the neck of a bottle."""
    r = rng("pok", i, m)
    n = secs(0.18)
    t = time(n)
    f = float(hz(m)) * (1.0 + 0.10 * (1 - np.exp(-t / 0.05)) - 0.25 * np.exp(-t / 0.006))
    y = np.sin(TAU * turn(f)) * rise(t, 0.0015) * fall(t, 0.13) * 0.8
    y += filt(r.standard_normal(n), ("bp", float(hz(m)) * 2.2, 1.5)) * fall(t, 0.035) * 0.15
    return edges(y * (0.25 + 0.75 * v), 0.0005, 0.02)


@hit
def can(v, i, tone=1.0):
    """An empty tin, tapped with a stick."""
    r = rng("can", i)
    n = secs(0.34)
    fs = np.array([431, 689, 1127, 1571, 2243, 3119, 4390]) * tone * r.uniform(0.99, 1.01, 7)
    y = modes(n, fs, np.array([0.20, 0.24, 0.20, 0.15, 0.10, 0.07, 0.04]), np.array([0.20, 0.26, 0.20, 0.17, 0.12, 0.08, 0.05]), r.uniform(0, TAU, 7))
    q = secs(0.008)
    y[:q] += _burst(q, r, 0.0003, 0.004, ("bp", 3400.0, 0.6)) * 0.2
    return edges(y * (0.2 + 0.8 * v) * 0.8, 0.0003, 0.04)


@hit
def tick(v, i, f=2300.0):
    """An escapement."""
    r = rng("tick", i)
    n = secs(0.06)
    y = modes(n, np.array([f, f * 1.47, f * 2.13, f * 0.41, 870.0]), np.array([0.30, 0.20, 0.10, 0.24, 0.12]), [0.022, 0.016, 0.010, 0.035, 0.03], r.uniform(0, 2, 5))
    q = secs(0.003)
    y[:q] += _burst(q, r, 0.0002, 0.0015, ("hp", 3000.0)) * 0.12
    return edges(y * (0.2 + 0.8 * v), 0.0002, 0.01)


@hit
def ratchet(v, i, teeth=5, speed=0.022, f=1500.0):
    """A spring being wound."""
    r = rng("ratchet", i)
    n = secs(teeth * speed + 0.08)
    y = np.zeros(n)
    for j in range(teeth):
        a = secs(j * speed + 0.0001)
        g = 0.55 + 0.45 * (j / max(teeth - 1, 1))
        m = modes(secs(0.05), np.array([f, f * 1.71, f * 2.6, 610.0]) * (1 + 0.02 * j) * r.uniform(0.98, 1.02), [0.28, 0.2, 0.1, 0.2], [0.016, 0.012, 0.008, 0.022], r.uniform(0, 2, 4))
        k = min(len(m), n - a)
        y[a:a + k] += m[:k] * g
    return edges(y * (0.2 + 0.8 * v), 0.0003, 0.02)


@hit
def crash(v, i, length=1.6, tone=1.0):
    """A curtain of sweet wrappers."""
    r = rng("crash", i)
    n = secs(length)
    t = time(n)
    y = wash(n, lambda f, q: (band(f, 2800.0 * tone, 11500.0, 2.0) * np.exp(-q * 2.6 / length * (0.5 + f / 9000.0)) + 0.25 * hill(f, 4100.0 * tone, 0.25) * np.exp(-q * 3 / length)), "crash", i, win=512)
    c = grains(n, 240.0 * np.exp(-t * 3 / length), lambda k, q: q.normal() * np.exp(-np.arange(90) / 14.0) * np.sin(np.arange(90) * q.uniform(0.5, 1.3)), "foil", i)
    return edges((y * 0.5 + c * 0.35) * rise(t, 0.002) * fall(t, length * 1.15) * 0.4 * (0.25 + 0.75 * v), 0.0005, 0.12)


@hit
def swell(v, i, length=1.2, tone=1.0):
    """The same curtain drawn: noise that grows into the next bar."""
    n = secs(length)
    t = time(n)
    y = wash(n, lambda f, q: hill(f, (900.0 + 5200.0 * (q * SR / n) ** 1.6) * tone, 0.7), "swell", i, win=1024)
    return edges(y * (t / length) ** 2.4 * 0.35 * (0.25 + 0.75 * v), 0.01, 0.012)


@hit
def brush(v, i, length=0.16, tone=1.0):
    """A sheet of paper stroked with the flat hand."""
    n = secs(length * 1.5)
    t = time(n)
    y = wash(n, lambda f, q: hill(f, (3000.0 + 1800.0 * np.sin(np.pi * np.clip(q / length, 0, 1))) * tone, 0.75), "brush", i, win=512)
    return edges(y * np.sin(np.pi * np.clip(t / (length * 1.45), 0, 1)) ** 1.2 * 0.35 * (0.2 + 0.8 * v), 0.002, 0.02)


@hit
def sizzle(v, i, length=0.18):
    """A drop of water in a hot pan."""
    n = secs(length * 1.7)
    t = time(n)
    y = wash(n, lambda f, _: band(f, 3800.0, 11000.0, 2.0), "sizzle", i, win=256)
    c = grains(n, 900.0 * fall(t, length * 1.5), lambda k, q: q.exponential() * np.exp(-np.arange(50) / 6.0) * np.sin(np.arange(50) * q.uniform(0.7, 1.5)), "drop", i)
    return edges((y * 0.35 + c * 0.5) * rise(t, 0.002) * fall(t, length * 1.6) * 0.42 * (0.2 + 0.8 * v), 0.0005, 0.03)


def crackle(n, *key, rate=7.0, hiss=0.008):
    """The needle finds the groove: pops, dust and a little hiss for a whole loop. Stereo."""
    r = rng("crackle", *key)
    out = np.zeros((2, n))
    for _ in range(int(n / SR * rate)):
        at, a = r.integers(n), min(r.lognormal(-1.5, 0.75), 1.2)
        k = int(r.uniform(12, 70))
        g = np.exp(-np.arange(k * 4) / k * 2.2) * np.sin(np.arange(k * 4) * r.uniform(0.12, 0.75) + r.uniform(0, 6)) * a
        pan = r.uniform(0.2, 0.8)
        idx = (at + np.arange(len(g))) % n
        out[0, idx] += g * (1 - pan)
        out[1, idx] += g * pan
    dust = r.standard_normal((2, n)) * (r.random((2, n)) < 0.0015) * 0.22
    spec = np.fft.rfft(r.standard_normal((2, n)) * hiss + dust, axis=1)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    return out * 0.5 + np.fft.irfft(spec * band(np.maximum(f, 1.0), 700.0, 5200.0, 1.0), n=n, axis=1)
