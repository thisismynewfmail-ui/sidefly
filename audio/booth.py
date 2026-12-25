"""What only Madame Crease's booth has: gut strings over a cigar box, a tambourine of bottle caps, fiddlers who shiver, and
her voice, which is a comb with a sheet of paper over it. She sings on it in the song and babbles on it in the effects."""
import numpy as np

from dsp import SR, TAU, bank, cents, curve, edges, filt, gate, hot, hz, modes, play, rise, rng, secs, sweep, time, turn
from instruments import BODY, _burst, contour, hit, played


@played
def pizz(m, v, d, i):
    """Gut strings over a cigar box, pulled with a thumb: more wood than string."""
    r = rng("pizz", m, i)
    f = float(hz(m) * cents(r.normal(0, 3.0)))
    n = secs(0.70)
    t = time(n)
    T = 0.62 * (220.0 / f) ** 0.40 * (0.8 + 0.3 * v)
    k = np.arange(1, 15)
    a = np.abs(np.sin(np.pi * k * (0.14 + 0.02 * r.random()))) / k ** (1.02 - 0.30 * v)
    a[0] *= 1.4
    y = modes(n, f * k * (1.0 + 0.0002 * k * k), a, T / (1.0 + 0.30 * (k - 1)), r.uniform(-0.5, 0.5, 14), 1.0 + 0.011 * v * np.exp(-t / 0.013))
    y = 0.62 * y + filt(y, ("bp", 262.0, 2.6)) * 0.55 + filt(y, ("bp", 515.0, 3.0)) * 0.50 + filt(y, ("bp", 1120.0, 3.0)) * 0.42 + filt(y, ("bp", 2350.0, 2.5)) * 0.25
    y += modes(n, [131.0, 218.0], [0.12 * v, 0.09 * v], [0.09, 0.06])
    q = secs(0.012)
    y[:q] += _burst(q, r, 0.0005, 0.007, ("bp", 1150.0, 0.6)) * 0.22 * v
    y = hot(filt(y, ("hp", 90.0), ("lp", 7500.0, 0.6)) * 0.9, 1.0, 0.15)                   # a thumb is round
    return edges(y * gate(t, max(d, 0.25), 0.22) * (0.25 + 0.75 * v) * 0.62, 0.0009, 0.05)


@hit
def caps(v, i, shake=0.5, hand=1.0):
    """A tambourine: bottle caps on nails in a wooden frame, and the heel of a hand. shake: how long they go on talking."""
    r = rng("caps", i)
    n = secs(0.12 + 0.26 * shake)
    t = time(n)
    y = np.zeros(n)
    for j in range(int(6 + 12 * shake)):
        at = secs(min(abs(r.normal(0, 0.006 + 0.055 * shake)), 0.10 + 0.2 * shake))
        f = r.uniform(2500.0, 4700.0)
        c = modes(secs(0.08), f * np.array([1.0, 1.52, 2.21, 0.56]), [0.5, 0.36, 0.18, 0.22], np.array([0.055, 0.038, 0.024, 0.035]) * r.uniform(0.7, 1.4), r.uniform(0, 6, 4))
        c = c * r.uniform(0.25, 1.0) * np.exp(-at / SR * 9.0)
        k = min(len(c), n - at)
        y[at:at + k] += c[:k]
    y = y * 0.42 + _burst(n, r, 0.0008, 0.05 + 0.10 * shake, ("bp", 6200.0, 0.7)) * 0.10
    q = secs(0.09)
    y[:q] += hand * (_burst(q, r, 0.0006, 0.030, ("bp", 520.0, 0.8)) * 0.50 + modes(q, [286.0, 447.0], [0.22, 0.12], [0.05, 0.035]))
    return edges(filt(y, ("lp", 9500.0, 0.6)) * (0.2 + 0.8 * v) * 0.6, 0.0004, 0.03)


@played
def shiver(m, v, d, i, rate=12.0, players=5, attack=0.22, release=0.35):
    """The cigar-box fiddlers again, but their bows tremble. Stereo."""
    r = rng("shiver", m, i)
    f = float(hz(m))
    n = secs(d + release + 0.02)
    t = time(n)
    shelf = bank("saw", round(f, 2), (1000.0, 2300.0, 4600.0), 1.5, 0.0, BODY, 13)
    env = rise(t, attack) * gate(t, d, release)
    out = np.zeros((2, n))
    for p in range(players):
        bow = turn(rate * r.uniform(0.90, 1.10) * (1.0 + 0.10 * np.sin(TAU * r.uniform(0.6, 1.4) * t + r.uniform(0, 6))), n, r.random())
        stroke = np.abs(np.sin(np.pi * bow)) ** 0.75
        y = play(shelf, turn(f * cents(r.normal(0, 6.0) + 5.0 * np.sin(np.pi * bow)), n, r.random()), np.clip((0.35 + 1.1 * v) * (0.55 + 0.6 * stroke), 0, 1.95)) * (0.20 + 0.80 * stroke)
        pan = (p / max(players - 1, 1) - 0.5) * 1.5
        out[0] += y * (1 - pan) * 0.5
        out[1] += y * (1 + pan) * 0.5
    return edges(out * env / players ** 0.6 * 0.6 * (0.3 + 0.7 * v), 0.002, 0.03)


# --- comb and paper -------------------------------------------------------------------------------------------------------

def paper(x, ph, a, r, rattle=1.0):
    """The sheet over the comb: it slaps against the teeth once in every turn of the voice, and that is the whole charm."""
    y = hot(x * 2.4, 1.3, 0.30) * 0.5 + rasp(ph, a, r) * rattle
    return filt(y, ("hp", 250.0), ("peak", 1200.0, 1.0, 3.5), ("peak", 2750.0, 1.3, 2.5), ("lp", 5400.0, 0.6))


def rasp(ph, a, r):
    slap = np.clip(np.sin(TAU * ph + 0.7), 0.0, 1.0) ** 5
    return filt(r.standard_normal(len(ph)) * slap, ("bp", 2900.0, 0.8)) * a * 0.16


def kazoo(notes, key=0, bright=1.0):
    """Somebody hums through it, scooping into every note and rather pleased about it. The buzz belongs to the paper and not
    to the note, so high notes get as much of it as low ones."""
    t0, f, a, r = contour(notes, 0.055, 95.0, (5.8, 30.0, 0.20), 0.020, 0.050, 0.22, 0.50, key)
    n = len(f)
    ph = turn(f, None, r.random())
    shake = 1.0 + 0.6 * filt(r.standard_normal(n), ("lp", 11.0, 0.7))
    loud = np.clip(a * bright, 0.02, 1.0)
    x = np.zeros(n)
    for k in range(1, 15):
        q = k * f
        if q.min() > 9000.0:
            break
        g = 1.0 + 0.9 * np.exp(-(np.log2(q / 1500.0) / 0.55) ** 2) + 1.6 * np.exp(-(np.log2(q / 2800.0) / 0.50) ** 2)
        x += np.sin(TAU * k * ph + 0.25 * k) * k ** -0.62 * loud ** (0.16 * (k - 1)) * g / (1.0 + (q / 5600.0) ** 4)
    y = hot(x * a * shake * 0.42, 0.5, 0.12) + rasp(ph, a, r) * 1.3
    return t0, edges(filt(y, ("hp", 260.0), ("lp", 6200.0, 0.6)) * 0.62, 0.002, 0.02)


def doo(notes, gap=0.10):
    """Phrasing for a hum: steps are slurred, after a leap the next note is said again."""
    out = []
    for p, q in zip(notes, notes[1:] + [None]):
        joined = q is not None and abs(q[0] - p[0] - p[1]) < 0.02
        out.append((p[0], p[1] - (gap if joined and (abs(q[2] - p[2]) > 2 or q[2] == p[2]) else 0.0), p[2], p[3]))
    return out


VOWELS = {"ee": (350.0, 2350.0, 3100.0), "eh": (620.0, 1900.0, 2750.0), "ah": (870.0, 1380.0, 2700.0), "oh": (540.0, 960.0, 2600.0),
          "oo": (390.0, 830.0, 2500.0), "uh": (660.0, 1250.0, 2600.0), "mm": (300.0, 1050.0, 2300.0)}


def babble(d, words, *key, tremor=45.0, croak=0.0, breath=0.5):
    """An old lady talks through the comb, and not one word of it is a word. Mono.
    words: (start, length, pitches from its beginning to its end, first vowel, last vowel, loudness), "mm" shuts the lips."""
    n = secs(d)
    t = time(n)
    r = rng("babble", *key)

    def supple(points, ms):
        w = np.hanning(secs(ms / 1000.0) | 1)
        return np.convolve(np.pad(curve(t, *points), len(w) // 2, mode="edge"), w / w.sum(), "valid")[:n]
    pitch, loud, mouth, hiss = [], [(0.0, 0.0)], ([], [], []), [(0.0, 0.0)]
    for at, long, tune, first, last, v in words:
        pitch += [(at + long * j / max(len(tune) - 1, 1), m) for j, m in enumerate(tune)]
        loud += [(max(at - 0.004, loud[-1][0] + 1e-4), 0.0), (at + 0.012, v), (at + long * 0.55, v * 0.92), (at + long, 0.0)]
        hiss += [(max(at - 0.012, hiss[-1][0] + 1e-4), 0.25), (at + 0.010, v), (at + 0.05, 0.3 * v), (at + long, 0.35 * v)]
        for j in range(3):
            shut = VOWELS["mm"][j] if first == "mm" else 0.75 * VOWELS[first][j] + 0.25 * VOWELS["mm"][j]
            first_ = VOWELS["eh" if first == "mm" else first][j]
            mouth[j].extend([(at, shut), (at + min(0.045, long * 0.4), first_), (at + long * 0.8, VOWELS[last][j])])
    age = np.sin(TAU * turn(6.3 + 0.8 * np.sin(TAU * 0.9 * t), n, r.random()))
    m = supple(pitch, 26.0) + tremor / 100.0 * age + 0.8 * filt(r.standard_normal(n), ("lp", 16.0, 0.7))
    a = supple(loud, 11.0) * (1.0 + 0.004 * tremor * np.roll(age, secs(0.02)))
    form = [supple(q, 30.0) for q in mouth]
    f = hz(m)
    ph = turn(f)
    x = np.zeros(n)
    for k in range(1, 27):
        q = k * f
        g = sum(w / (1.0 + ((q - c) / (b * 0.5)) ** 2) for c, b, w in zip(form, (190.0, 280.0, 420.0), (1.0, 0.80, 0.42)))
        x += np.sin(TAU * k * ph + 0.35 * k * k) * (0.05 + g) * k ** -0.35 * (q < 7500.0)
    x *= 1.0 - np.clip(croak, 0, 1) * (0.5 + 0.5 * np.cos(np.pi * ph))      # tired cords skip every second turn
    wind = filt(r.standard_normal(n), ("bp", 1900.0, 0.6), ("lp", 5000.0)) * supple(hiss, 9.0) * 0.10 * breath
    y = paper(x * a * 0.62, ph, a, r, 1.1)
    y = 0.42 * y + 0.95 * sweep(y, "bp", form[0], 2.2) + 0.90 * sweep(y, "bp", form[1], 3.0) + 0.35 * sweep(y, "bp", form[2], 3.0) + wind    # the hand in front of the comb
    return edges(y / np.abs(y).max(), 0.0015, 0.02)
