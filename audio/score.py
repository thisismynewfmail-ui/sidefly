"""From notes to layers: a small notation, a grid with swing, hands that are never exactly on time, and a mixing desk.

A line of music:   "G5:3 E5:1 | D5:3 C5:.5 D5 |"      note:beats; the length stays until it changes; . is a rest;
                                                      ! louder  , softer; [C4 E4 G4]:4 is a chord; | checks the bar
A drum line:       "X..x ..o. x... ..-."              one sign per sixteenth, X loud, x normal, o soft, - a ghost
"""
import glob
import hashlib
import os
import re

import numpy as np

from dsp import (SR, circ, db, echo, lay, limiter_gain, lufs, peak, reverb, rng, secs, squeeze, tape, to_db, warm,
                 wobble)

STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
LAYERS = ("base", "drive", "sky")
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "out", "stems")
SOURCE = hashlib.sha1(b"".join(open(os.path.join(HERE, f), "rb").read() for f in ("dsp.py", "instruments.py"))).hexdigest()
OWN = {m: hashlib.sha1(open(os.path.join(HERE, m + ".py"), "rb").read()).hexdigest() for m in ("booth", "night_song")}      # instruments only some songs have
LOUD = {"X": 1.0, "x": 0.78, "o": 0.52, "-": 0.30}


def midi(name):
    m = re.fullmatch(r"([A-G])([#b]*)(-?\d)", name)
    if not m:
        raise ValueError("not a note: " + name)
    return 12 * (int(m[3]) + 1) + STEPS[m[1]] + m[2].count("#") - m[2].count("b")


def chord(text):
    return [midi(x) for x in text.split()]


def line(text, v=0.8, up=0, bar=4.0, start=0.0):
    """Notation to [(beat, beats, midi, velocity), ...]. start: where in the bar the line begins."""
    out, at, d = [], start, 1.0
    for tok in re.findall(r"\[[^\]]*\]\S*|\S+", text):
        if tok == "|":
            if abs(at / bar - round(at / bar)) > 1e-6:
                raise ValueError("bar is not full at beat %.3f in: %s" % (at, text[:70]))
            continue
        body, _, length = tok.rpartition(":") if ":" in tok else (tok, "", "")
        if length:
            d = eval(length, {})                        # "1/3" is allowed
        loud = v * 1.22 ** body.count("!") * 0.74 ** body.count(",")
        body = body.replace("!", "").replace(",", "")
        if body != ".":
            for n in (body[1:-1].split() if body[0] == "[" else [body]):
                out.append((at, d, midi(n) + up, min(loud, 1.0)))
        at += d
    return out


def shift(notes, beats=0.0, up=0, v=1.0):
    return [(a + beats, d, m + up, min(q * v, 1.0)) for a, d, m, q in notes]


def length(notes):
    return max(a + d for a, d, _, _ in notes)


class Track:
    """One stem: its sounds, and its channel on the desk. loud is its loudness in LUFS while it plays."""

    def __init__(self, song, name, layer, loud, pan=0.0, eq=(), drive=0.0, wow=0.0, duck=0.0, width=1.0, box=None, room=None, plate=None,
                 hall=None, sky=None, echo=None, lag=0.0, feel=None, after=None):
        self.song, self.name, self.layer, self.loud, self.pan = song, name, layer, loud, pan
        self.eq, self.drive, self.wow, self.duck, self.width, self.after = eq, drive, wow, duck, width, after
        self.sends = {"box": box, "room": room, "plate": plate, "hall": hall, "sky": sky}
        self.echo, self.lag, self.feel = echo, lag, song.feel if feel is None else feel
        self.calls = []
        self.r = rng(song.name, name)

    def _at(self, beat):
        return self.song.clock(beat) + self.lag + self.r.normal(0, self.feel)

    # What to play is only written down here; record() plays it, or finds that it has been played before.

    def add(self, x, at_seconds, gain=1.0, pan=None):
        self.calls.append((self._add, (np.asarray(x, np.float32), at_seconds, gain, pan), {}))
        return self

    def notes(self, inst, notes, at=0.0, held=1.0, ring=0.0, **k):
        """Play notes on an instrument. strum: seconds between the notes of a chord; wander: random pan per note."""
        self.song.score += [(self.layer, self.name, at + a, d * held + ring, m, v) for a, d, m, v in notes]
        self.calls.append((self._notes, (inst, list(notes), at, held), k))
        return self

    def phrase(self, voice, notes, at=0.0, **k):
        """Sing notes in one breath per phrase (a rest is a breath)."""
        self.song.score += [(self.layer, self.name, at + a, d, m, v) for a, d, m, v in notes]
        self.calls.append((self._phrase, (voice, sorted(notes), at), k))
        return self

    def hits(self, drum, pattern, at=0.0, bars=1, step=0.25, v=1.0, **k):
        """Repeat a drum line for a number of bars (the pattern may be longer than a bar)."""
        self.calls.append((self._hits, (drum, re.sub(r"[\s|]", "", pattern), at, bars, step, v), k))
        return self

    def _add(self, x, at_seconds, gain=1.0, pan=None):
        p = self.pan if pan is None else pan
        x = np.asarray(x)
        if x.ndim == 1:
            a = (p + 1) * np.pi / 4
            x = np.stack([x * np.cos(a), x * np.sin(a)]) * 1.4142
        elif p:
            x = np.stack([x[0] * min(1.0, 1 - p), x[1] * min(1.0, 1 + p)])
        lay(self.buf, x, round(at_seconds * SR), gain)

    def _pan(self, pan, wander):
        p = self.pan if pan is None else pan
        return float(np.clip(p + self.r.uniform(-wander, wander), -1, 1)) if wander else p

    def _notes(self, inst, notes, at, held, strum=0.0, pan=None, wander=0.0, **k):
        same = {}
        for take, (a, d, m, v) in enumerate(notes):
            j = same.get(a, 0)
            same[a] = j + 1
            t = self._at(at + a) + j * strum
            sec = max(self.song.clock(at + a + d) - self.song.clock(at + a), 0.02) * held
            x = inst(m, float(np.clip(v * self.r.normal(1.0, 0.05), 0.05, 1.0)), sec, take, **k)
            self._add(x, t, pan=self._pan(pan, wander))

    def _phrase(self, voice, notes, at, **k):
        runs, last = [], None
        for a, d, m, v in notes:
            if last is None or a - last > 0.24:
                runs.append([])
            t = self.song.clock(at + a)
            runs[-1].append((t, self.song.clock(at + a + d) - t, m, float(np.clip(v * self.r.normal(1.0, 0.03), 0.05, 1.0))))
            last = a + d
        for j, run in enumerate(runs):
            t0, x = voice(run, key=(self.song.name, self.name, at, j), **k)
            self._add(x, t0 + self.lag + self.r.normal(0, self.feel))

    def _hits(self, drum, p, at, bars, step, v, pan=None, wander=0.0, is_kick=False, **k):
        for i in range(int(round(bars * self.song.meter / step))):
            c = p[i % len(p)]
            if c == ".":
                continue
            t = self._at(at + i * step)
            x = drum(float(np.clip(LOUD[c] * v * self.r.normal(1.0, 0.06), 0.05, 1.0)), int(self.r.integers(7)), **k)
            self._add(x, t, pan=self._pan(pan, wander))
            if is_kick:
                self.kicks.append((float(t), LOUD[c]))

    def record(self):
        """The dry recording of this stem, kept as 16 bit in audio/out/stems until its score or its instruments change."""
        s = self.song
        told = [SOURCE, s.name, s.n, s.bpm, s.swing, s.unit, self.name, self.pan, self.lag, self.feel]
        told += [h for m, h in OWN.items() if any(getattr(x, "__module__", "") == m for _, a, _ in self.calls for x in a)]
        for f, a, k in self.calls:
            told.append([f.__name__] + [hashlib.sha1(x.tobytes()).hexdigest() if isinstance(x, np.ndarray) else getattr(x, "__name__", x) for x in a] + sorted(k.items()))
        path = os.path.join(CACHE, "%s_%s_%s.npz" % (s.name, self.name, hashlib.sha1(repr(told).encode()).hexdigest()[:12]))
        if not os.path.exists(path):
            self.buf, self.kicks = np.zeros((2, s.n), np.float32), []
            for f, a, k in self.calls:
                f(*a, **k)
            os.makedirs(CACHE, exist_ok=True)
            for old in glob.glob(os.path.join(CACHE, "%s_%s_*.npz" % (s.name, self.name))):
                os.remove(old)
            top = max(float(np.abs(self.buf).max()), 1e-9)
            np.savez(path, x=np.round(self.buf / top * 32767).astype(np.int16), top=top, kicks=np.array(self.kicks).reshape(-1, 2))
        with np.load(path) as f:
            s.kicks += [tuple(k) for k in f["kicks"]]
            return f["x"].astype(np.float64) * (float(f["top"]) / 32767)


def handy(n):
    """A loop length that Fourier transforms like: n itself, or a neighbour less than a millisecond away without large prime
    factors. Never a longer one: Godot turns round at the beat it has counted, and would cut the end off."""
    def largest(k):
        p, top = 2, 1
        while p * p <= k:
            while k % p == 0:
                k, top = k // p, p
            p += 1
        return max(k, top)
    return n if largest(n) < 32 else min(range(n - 44, n + 1), key=lambda k: (largest(k), abs(k - n)))


class Song:
    def __init__(self, name, bpm, bars, swing=0.5, unit=0.25, feel=0.005, tape=(0.7, 0.0, 0.0, 15000.0), loud=-15.0, meter=4):
        """swing: where the second of two units falls, 0.5 straight, 0.62 lazy. tape: drive, wow, flutter (cents), top.
        meter: quarter notes in a bar."""
        self.name, self.bpm, self.bars, self.swing, self.unit, self.feel, self.meter = name, bpm, bars, swing, unit, feel, meter
        self.n = handy(int(bars * meter * SR * 60 / bpm))   # the same sum as Godot does
        self.tape, self.loud = tape, loud
        self.tracks, self.score, self.kicks, self.marks = {}, [], [], []

    @property
    def beats(self):
        return self.bars * self.meter

    def clock(self, beat):
        """Beats to seconds, with swing."""
        pair = 2 * self.unit
        k = np.floor(beat / pair + 1e-9)
        x = beat / pair - k
        x = x * 2 * self.swing if x < 0.5 else self.swing + (x - 0.5) * 2 * (1 - self.swing)
        return (k + x) * pair * 60.0 / self.bpm

    def track(self, name, layer, loud, **k):
        self.tracks[name] = Track(self, name, layer, loud, **k)
        return self.tracks[name]

    def pump(self, depth, back=0.62):
        """Side-chain: every kick pushes the others down by depth dB and lets them come back within back beats."""
        n = secs(back * 60 / self.bpm)
        t = np.arange(n) / n
        shape = np.concatenate([np.linspace(0, 1, secs(0.006)), np.cos(np.pi / 2 * np.clip((t - 0.06) / 0.94, 0, 1)) ** 1.6])
        g = np.zeros(self.n)
        for at, v in self.kicks:
            i = (round((at - 0.006) * SR) + np.arange(len(shape))) % self.n
            g[i] = np.maximum(g[i], shape * v)
        return db(-depth * g)

    def desk(self, solo=None, say=print):
        """Every stem through its channel into the three layers."""
        dry = {l: np.zeros((2, self.n)) for l in LAYERS}
        send = {}
        self.stems = {}
        self.kicks = []
        takes = {t.name: t.record() for t in self.tracks.values()}
        for t in self.tracks.values():
            x = takes.pop(t.name)
            if solo and t.name not in solo:
                continue
            if not x.any():
                say("   %-10s is silent" % t.name)
                continue
            x = circ(x - x.mean(axis=1, keepdims=True), ("hp", 28.0), *t.eq)
            if t.drive:
                x = x * db(-14.0 - lufs(x))
                x = warm(x, t.drive)
            if t.wow:
                x = wobble(x, t.wow, t.wow * 0.3, self.name, t.name)
            if t.after:
                x = t.after(x, self)
            if t.width != 1.0:
                m, s = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2 * t.width
                x = np.stack([m + s, m - s])
            x = x * db(t.loud - lufs(x))
            if t.duck and self.kicks:
                x = x * self.pump(t.duck)
            wet = x
            if t.echo:
                beats, fb, level = t.echo[:3]
                e = echo(x, beats * 60 / self.bpm, fb, *t.echo[3:])
                e *= db(level)
                if t.duck and self.kicks:
                    e = e * self.pump(t.duck)
                x = x + e
                wet = x
            dry[t.layer] += x
            for name, level in t.sends.items():
                if level is not None:
                    send.setdefault((t.layer, name), np.zeros((2, self.n)))
                    send[t.layer, name] += wet * db(level)
            self.stems[t.name] = (t.layer, lufs(x), peak(x, False))
        for (l, name), x in send.items():
            dry[l] += reverb(x, name)
        return dry

    def master(self, layers, ceiling=-1.8, say=print):
        """Balance, tape on every layer, one common level, and a limiter that sees every combination the game can mix."""
        drive, wow, flutter, top = self.tape
        for l in layers:
            if layers[l].any():
                layers[l] = shaped(layers[l], balance(layers[l], WISH[l], *ROOM_FOR[l]))
        common = balance(sum(layers.values()), WISH["all"], 0.6, 30.0, 3.0)
        g = db(self.loud - lufs(sum(layers.values())))
        out = {}
        for l, x in layers.items():
            if x.any():
                x = squeeze(shaped(x * g, common), -17.0, 1.6, 0.02, 0.2)
                x = tape(x, drive, wow, flutter, top, self.name)      # the same wobble on all layers
            out[l] = x
        g = db(self.loud - lufs(sum(out.values())))
        out = {l: x * g for l, x in out.items()}
        a, b, c = (out[l] for l in LAYERS)
        top = db(ceiling)
        lim = np.ones(self.n)
        for mix in (a, b, c, a + b, a + c, b + c, a + b + c):
            lim = np.minimum(lim, limiter_gain(mix, top))
        say("   limiter: at most %.1f dB, active %.1f %% of the time" % (to_db(lim.min()), 100 * np.mean(lim < 0.97)))
        return {l: x * lim for l, x in out.items()}


# --- one balance for all songs ----------------------------------------------------------------------------------------------

THIRDS = 1000.0 * 2.0 ** (np.arange(-14, 13) / 3.0)         # 39 Hz to 16 kHz
#             39   50   62   79   99  125  157  198  250  315  397  500  630  794   1k 1.26 1.59   2k 2.52 3.17   4k 5.04 6.35   8k 10.1 12.7  16k
WISH = {
    "all":   [-34, -28, -26, -25, -24, -25, -25, -26, -26, -27, -27, -28, -28, -29, -29, -30, -31, -33, -34, -35, -37, -38, -40, -42, -45, -50, -58],
    "base":  [-44, -36, -30, -28, -27, -26, -26, -26, -26, -26, -27, -27, -28, -28, -29, -30, -31, -33, -35, -37, -39, -41, -44, -47, -51, -57, -66],
    "drive": [-30, -23, -21, -20, -21, -23, -25, -27, -28, -29, -30, -31, -31, -31, -32, -33, -34, -34, -35, -35, -36, -36, -37, -38, -41, -46, -54],
    "sky":   [-60, -60, -55, -50, -45, -40, -35, -31, -29, -28, -27, -27, -27, -27, -27, -28, -29, -31, -33, -35, -37, -40, -43, -46, -50, -56, -64]}
ROOM_FOR = {"base": (0.65, 120.0, 5.0), "drive": (0.35, 200.0, 3.0), "sky": (0.65, 400.0, 5.0)}       # how strongly, from where, how far


def thirds(x):
    """Power in third octaves in dB, as if the music were at -15 LUFS."""
    X = np.abs(np.fft.rfft(np.atleast_2d(x))) ** 2
    c = np.concatenate([[0.0], np.cumsum(X.sum(axis=0))])
    n = np.atleast_2d(x).shape[1]
    edge = lambda f: np.clip((f * n / SR).astype(int), 0, len(c) - 1)
    p = (c[edge(THIRDS * 2 ** (1 / 6))] - c[edge(THIRDS * 2 ** (-1 / 6))]) * 2 / n / n
    return 10 * np.log10(p + 1e-20) - lufs(x) - 15.0


def balance(x, wish, strength, lowest, most):
    """Gain over THIRDS that leads the spectrum of x towards a wish: broad strokes only, no more than so many dB."""
    d = np.asarray(wish, float) - thirds(x)
    far = np.abs(np.subtract.outer(np.arange(len(d)), np.arange(len(d))))
    w = np.exp(-0.5 * (far / 2.2) ** 2)
    d = (w * np.clip(d, -12, 12)).sum(axis=1) / w.sum(axis=1)
    heard = THIRDS >= lowest * 1.6
    d = d - np.average(d[heard])                    # a change of colour, not of level
    d = most * np.tanh(d * strength / most)
    return d * np.clip(np.log2(THIRDS / lowest) / 0.7, 0, 1)


def shaped(x, gain):
    """Filter a loop with a gain curve over THIRDS (zero phase, circular)."""
    f = np.fft.rfftfreq(x.shape[-1], 1 / SR)
    g = np.interp(np.log2(np.maximum(f, 1.0)), np.log2(THIRDS), gain)
    return np.fft.irfft(np.fft.rfft(x) * db(g), x.shape[-1])


# --- does it fit together? ------------------------------------------------------------------------------------------------

NOTE = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def name(m):
    return NOTE[int(round(m)) % 12] + str(int(round(m)) // 12 - 1)


def clashes(song, shortest=0.3):
    """Notes a semitone or a minor ninth apart that sound together for longer than a passing moment, the worst first:
    long, loud, rubbing (a semitone rather than a ninth) and on a strong beat."""
    out = []
    s = sorted(song.score, key=lambda e: e[2])
    for i, (l1, t1, a1, d1, m1, v1) in enumerate(s):
        for l2, t2, a2, d2, m2, v2 in s[i + 1:]:
            if a2 >= a1 + d1:
                break
            both = min(a1 + d1, a2 + d2) - a2
            gap = abs(m1 - m2)
            if both >= shortest and round(gap) in (1, 13):
                weight = both * v1 * v2 * (1.0 if round(gap) == 1 else 0.7) * (1.0 if abs(a2 - round(a2)) < 0.02 else 0.7)
                out.append((weight, a2, both, "%s %s / %s %s" % (t1, name(m1), t2, name(m2)), l1 + "+" + l2))
    return sorted(out, reverse=True)
