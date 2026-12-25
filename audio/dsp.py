"""Signal tools. A song is a loop, so everything that touches a whole song is circular: what rings past the end comes
back at the start, and filters, echoes and rooms are computed in their steady state. No seams to hide, no tails to cut.

Signals are float arrays, mono (n,) or stereo (2, n). Oscillators read band-limited tables, so nothing aliases."""
import functools
import zlib

import numpy as np
from scipy import fft as sfft, signal
from scipy.ndimage import convolve1d, minimum_filter1d
SR = 44100
TAU = 2.0 * np.pi


def rng(*key):
    """The same dice for the same thing, every time the program runs."""
    return np.random.default_rng(zlib.crc32(repr(key).encode()))


def secs(d):
    return max(int(round(d * SR)), 1)


def time(n):
    return np.arange(n) / SR


def db(x):
    return 10.0 ** (np.asarray(x) / 20.0)


def to_db(x):
    return 20.0 * np.log10(np.maximum(np.abs(x), 1e-9))


def hz(m):
    return 440.0 * 2.0 ** ((np.asarray(m, float) - 69.0) / 12.0)


def cents(c):
    return 2.0 ** (np.asarray(c, float) / 1200.0)


# --- envelopes --------------------------------------------------------------------------------------------------------

def fall(t, t60):
    """Exponential decay that has lost 60 dB after t60 seconds."""
    return np.exp(-6.9078 * np.maximum(t, 0.0) / t60)


def rise(t, a):
    """Smooth attack, 0 to 1 in a seconds."""
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(t / max(a, 1e-5), 0.0, 1.0))


def gate(t, hold, r):
    """1 until hold, then a smooth release of r seconds."""
    return 0.5 + 0.5 * np.cos(np.pi * np.clip((t - hold) / max(r, 1e-5), 0.0, 1.0))


def bump(t, at, width):
    return np.exp(-0.5 * ((t - at) / width) ** 2)


def curve(t, *points):
    """Straight lines between (time, value) points."""
    return np.interp(t, [p[0] for p in points], [p[1] for p in points])


def edges(x, a=0.0005, r=0.004):
    """Make sure a sound starts and ends at zero."""
    x = np.array(x, float)
    n = x.shape[-1]
    i, o = min(secs(a), n // 2), min(secs(r), n // 2)
    x[..., :i] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(i) / i)
    x[..., n - o:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(o) + 1) / o)
    return x


# --- filters ----------------------------------------------------------------------------------------------------------

def biquad(kind, f, q=0.7071, g=0.0):
    """The usual cookbook filters: lp hp bp notch ap peak ls hs."""
    w = TAU * min(max(f, 5.0), SR * 0.49) / SR
    c, s = np.cos(w), np.sin(w)
    al = s / (2.0 * q)
    A = 10.0 ** (g / 40.0)
    if kind == "lp":
        b, a = [(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + al, -2 * c, 1 - al]
    elif kind == "hp":
        b, a = [(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al]
    elif kind == "bp":
        b, a = [al, 0.0, -al], [1 + al, -2 * c, 1 - al]
    elif kind == "notch":
        b, a = [1.0, -2 * c, 1.0], [1 + al, -2 * c, 1 - al]
    elif kind == "ap":
        b, a = [1 - al, -2 * c, 1 + al], [1 + al, -2 * c, 1 - al]
    elif kind == "peak":
        b, a = [1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]
    else:
        r = 2.0 * np.sqrt(A) * al
        k = 1.0 if kind == "ls" else -1.0
        b = [A * ((A + 1) - k * (A - 1) * c + r), k * 2 * A * ((A - 1) - k * (A + 1) * c), A * ((A + 1) - k * (A - 1) * c - r)]
        a = [(A + 1) + k * (A - 1) * c + r, -k * 2 * ((A - 1) + k * (A + 1) * c), (A + 1) + k * (A - 1) * c - r]
    b, a = np.array(b, float), np.array(a, float)
    return np.concatenate([b, a]) / a[0]


def _sos(specs):
    out = []
    for s in specs:
        if s[0] in ("lp24", "hp24"):                   # two in a row, Butterworth
            out += [biquad(s[0][:2], s[1], 0.5412), biquad(s[0][:2], s[1], 1.3066)]
        else:
            out.append(biquad(*s))
    return np.array(out)


def filt(x, *specs):
    """Filter a single sound: filt(x, ("hp", 200), ("peak", 900, 2, 4))."""
    return signal.sosfilt(_sos(specs), x, axis=-1) if specs else x


def response(n, *specs):
    z = np.exp(-1j * TAU * np.arange(n // 2 + 1) / n)
    h = np.ones(len(z), complex)
    for b0, b1, b2, _, a1, a2 in _sos(specs):
        h *= (b0 + z * (b1 + z * b2)) / (1.0 + z * (a1 + z * a2))
    return h


def circ(x, *specs):
    """The same filters for a loop."""
    if not specs:
        return x
    n = x.shape[-1]
    return back(turned(x) * response(n, *specs).astype(np.complex64), n)


def turned(x):
    """Spectrum of a whole loop; single precision is plenty and twice as fast."""
    return sfft.rfft(np.asarray(x, np.float32), axis=-1, workers=2)


def back(X, n):
    return sfft.irfft(X, n=n, axis=-1, workers=2)


def sweep(x, kind, f, q=0.7071, block=32):
    """A filter whose frequency moves (f is an array as long as x)."""
    zi = np.zeros((1, 2))
    out = np.empty(len(x))
    for i in range(0, len(x), block):
        s = biquad(kind, float(f[min(i + block // 2, len(f) - 1)]), q)[None]
        out[i:i + block], zi = signal.sosfilt(s, x[i:i + block], zi=zi)
    return out


# --- noise ------------------------------------------------------------------------------------------------------------

def noise(n, *key):
    return rng("noise", n, *key).standard_normal(n)


def wash(n, mag, *key, win=1024):
    """Noise painted in time and frequency: mag(f, t) says how loud, f in Hz, t in seconds (both arrays)."""
    hop = win // 4
    k = n // hop + 6
    r = rng("wash", n, *key)
    f = np.fft.rfftfreq(win, 1.0 / SR)[None, :]
    t = ((np.arange(k) - 1.0) * hop / SR)[:, None]
    m = np.broadcast_to(mag(np.maximum(f, 1.0), np.maximum(t, 0.0)), (k, win // 2 + 1))
    z = (r.standard_normal((k, win // 2 + 1)) + 1j * r.standard_normal((k, win // 2 + 1))) * m
    y = sfft.irfft(z, n=win, axis=1) * np.sin(np.pi * (np.arange(win) + 0.5) / win) * np.sqrt(win) * 0.5
    out = np.zeros((k + 4) * hop)
    for j in range(4):                                  # overlap-add, four interleaved combs of frames
        part = y[j::4]
        a = j * hop
        out[a:a + part.size] += part.ravel()[:len(out) - a]
    return out[3 * hop:3 * hop + n]


def band(f, lo, hi, slope=2.0):
    """Magnitude of a soft band between lo and hi for wash()."""
    return 1.0 / np.sqrt(1.0 + (lo / f) ** (2 * slope)) / np.sqrt(1.0 + (f / hi) ** (2 * slope))


def hill(f, at, octaves):
    """Magnitude of one hump, octaves wide."""
    return np.exp(-0.5 * (np.log2(f / at) / octaves) ** 2)


def grains(n, rate, grain, *key):
    """Crackle: grain(k, rng) placed at random, rate per second (a number or an array over time)."""
    r = rng("grains", n, *key)
    out = np.zeros(n)
    dens = np.broadcast_to(np.asarray(rate, float), (n,)) / SR
    for k, i in enumerate(np.flatnonzero(r.random(n) < dens)):
        g = grain(k, r)
        m = min(len(g), n - i)
        out[i:i + m] += g[:m]
    return out


# --- oscillators ------------------------------------------------------------------------------------------------------

TABLE = 4096


def cycle(amps, phases=None):
    """One turn of a wave from the strength of its harmonics."""
    amps = np.asarray(amps, float)
    spec = np.zeros(TABLE // 2 + 1, complex)
    k = min(len(amps), TABLE // 2 - 1)
    ph = np.zeros(k) if phases is None else np.asarray(phases, float)[:k]
    spec[1:k + 1] = amps[:k] * np.exp(1j * (ph - np.pi / 2)) * TABLE / 2
    w = np.fft.irfft(spec, TABLE)
    return np.append(w, w[0])


@functools.lru_cache(maxsize=4096)
def bank(kind, f0, cuts, slope=2.0, res=0.0, formants=(), seed=0):
    """A shelf of waves of the same pitch, from dull to bright: the analogue filter, frozen in steps.
    kind is saw, square, tri, reed or glottis; cuts are the cutoff frequencies."""
    k = np.arange(1, max(int(min(17000.0, SR * 0.46) / f0), 1) + 1)
    f = k * f0
    a = {"saw": 1.0 / k, "square": (k % 2) / k, "tri": (k % 2) / k ** 2.0, "reed": k ** -0.75 * (1.0 + 0.35 * (k % 2)),
         "pulse": np.abs(np.sin(np.pi * k * 0.23)) / k * 1.3, "glottis": k ** -1.35}[kind]
    if formants:
        shape = np.full(len(k), 0.045)
        for at, width, gain in formants:
            shape = shape + gain / (1.0 + ((f - at) / (width * 0.5)) ** 2)
        a = a * shape
    ph = rng("bank", kind, seed).uniform(0, TAU, len(k)) if seed else np.zeros(len(k))
    out = []
    for c in cuts:
        h = 1.0 / np.sqrt(1.0 + (f / c) ** (2.0 * slope))
        if res:
            h = h * (1.0 + res * np.exp(-0.5 * (np.log2(f / c) / 0.22) ** 2))
        out.append(cycle(a * h, ph))
    if len(out) == 1:
        out = out * 2
    return np.array(out)


def turn(f, n=None, start=0.0):
    """Phase in turns for a frequency (number or curve)."""
    if np.ndim(f) == 0:
        return start + np.arange(n) * (float(f) / SR)
    return start + (np.cumsum(f) - f[0]) / SR


def play(shelf, phase, pos=0.0):
    """Read a shelf of waves. pos chooses the wave, 0 the dullest; it may move."""
    p = (phase % 1.0) * TABLE
    i = p.astype(np.int64)
    i[i >= TABLE] = TABLE - 1
    fr = p - i
    last = shelf.shape[0] - 1
    if np.ndim(pos) == 0:
        k = int(min(max(pos, 0.0), last - 1e-6))
        m = min(max(pos, 0.0), last - 1e-6) - k
        w = shelf[k] * (1.0 - m) + shelf[k + 1] * m
        return w[i] * (1.0 - fr) + w[i + 1] * fr
    pos = np.clip(pos, 0.0, last - 1e-6)
    k = pos.astype(np.int64)
    m = pos - k
    flat = shelf.ravel()
    j = k * shelf.shape[1] + i
    lo = flat[j] * (1.0 - fr) + flat[j + 1] * fr
    j += shelf.shape[1]
    return lo * (1.0 - m) + (flat[j] * (1.0 - fr) + flat[j + 1] * fr) * m


def modes(n, freqs, amps, t60s, phases=None, bend=None):
    """A struck thing: decaying sines. bend is an optional curve multiplying all frequencies."""
    t = time(n)
    out = np.zeros(n)
    base = t if bend is None else turn(bend, n)
    for j, (f, a, d) in enumerate(zip(freqs, amps, t60s)):
        if f < SR * 0.45 and a != 0.0:
            p = 0.0 if phases is None else phases[j]
            m = min(n, secs(d * 1.35))
            out[:m] += a * np.sin(TAU * f * base[:m] + p) * np.exp(-6.9078 / d * t[:m])
    return out


def string(f, n, excite, t60, damp=0.5, stretch=0.0):
    """A plucked string: a delay as long as the wave, a little duller on every trip. Exactly in tune."""
    b = float(np.clip(damp, 0.0, 1.0)) * 0.5
    lag = SR / f - 1.0                                  # the 3-tap low-pass is one sample long
    whole = int(np.floor(lag)) - 1
    d = lag - whole
    lagr = np.array([-(d - 1) * (d - 2) * (d - 3) / 6, d * (d - 2) * (d - 3) / 2, -d * (d - 1) * (d - 3) / 2, d * (d - 1) * (d - 2) / 6])
    loop = np.convolve(lagr, [b / 2, 1.0 - b, b / 2]) * 10.0 ** (-3.0 / (f * t60))
    a = np.zeros(whole + len(loop) + 1)
    a[0] = 1.0
    a[whole:whole + len(loop)] -= loop
    x = np.zeros(n)
    m = min(n, len(excite))
    x[:m] = excite[:m]
    return signal.lfilter([1.0], a, x)


# --- whole loops ------------------------------------------------------------------------------------------------------

def lay(buf, x, at, gain=1.0):
    """Mix a sound into a loop. What sticks out at the end goes in at the start."""
    n = buf.shape[-1]
    x = np.asarray(x)
    if x.ndim == 1 and buf.ndim == 2:
        x = np.stack([x, x])
    at = int(at) % n
    done, total = 0, x.shape[-1]
    while done < total:
        m = min(total - done, n - at)
        buf[..., at:at + m] += x[..., done:done + m] * gain
        done += m
        at = 0


def read_at(x, pos):
    """Read a loop at fractional places (four-point Lagrange)."""
    n = x.shape[-1]
    i = np.floor(pos).astype(np.int64)
    d = pos - i
    im, i0, i1, i2 = (i - 1) % n, i % n, (i + 1) % n, (i + 2) % n
    return (x[..., im] * (-d * (d - 1) * (d - 2) / 6) + x[..., i0] * ((d + 1) * (d - 1) * (d - 2) / 2)
            + x[..., i1] * (-(d + 1) * d * (d - 2) / 2) + x[..., i2] * ((d + 1) * d * (d - 1) / 6))


def slow(n, rate, *key, parts=3):
    """A lazy random wave for a loop, about rate Hz, between -1 and 1. Whole turns only, so it closes."""
    r = rng("slow", *key)
    t = np.arange(n) / n
    k0 = max(rate * n / SR, 1.0)
    out = np.zeros(n)
    for j in range(parts):
        k = max(int(round(k0 * r.uniform(0.6, 1.5))), 1)
        out += np.sin(TAU * (k * t + r.random())) / parts
    return out


def wobble(x, wow=5.0, flutter=1.5, *key):
    """Worn tape transport: wow and flutter in cents."""
    n = x.shape[-1]
    t = np.arange(n) / n
    r = rng("wobble", *key)
    d = np.zeros(n)
    for rate, c in ((0.55, wow * 0.6), (1.3, wow * 0.4), (6.1, flutter * 0.6), (9.7, flutter * 0.4)):
        k = max(int(round(rate * r.uniform(0.85, 1.15) * n / SR)), 1)
        w = TAU * k / n
        d += (2.0 ** (c / 1200.0) - 1.0) / w * np.sin(TAU * (k * t + r.random()))
    return read_at(x, np.arange(n) + d)


def upsample(x, k=2):
    return back(turned(x), x.shape[-1] * k) * k


def downsample(x, k=2):
    n = x.shape[-1] // k
    return back(turned(x)[..., :n // 2 + 1], n) / k


def warm(x, drive=1.0, bias=0.12):
    """Soft saturation for a loop, twice oversampled. drive 1 only rounds the peaks."""
    if drive <= 0.0:
        return x
    y = upsample(x)
    y = (np.tanh(y * drive + bias) - np.tanh(bias)) / (drive * (1.0 - np.tanh(bias) ** 2))
    y = downsample(y)
    return y - y.mean(axis=-1, keepdims=True)


def hot(x, drive=1.0, bias=0.1):
    """The same for a single sound."""
    y = signal.resample_poly(x, 2, 1, axis=-1)
    y = (np.tanh(y * drive + bias) - np.tanh(bias)) / (drive * (1.0 - np.tanh(bias) ** 2))
    return signal.resample_poly(y, 1, 2, axis=-1)[..., :x.shape[-1]]


def tape(x, drive=0.8, wow=0.0, flutter=0.0, top=14000.0, *key):
    if wow or flutter:
        x = wobble(x, wow, flutter, *key)
    x = warm(x, drive)
    return circ(x, ("peak", 75.0, 0.8, 1.2), ("hs", 9000.0, 0.6, -1.5), ("lp", top, 0.62))


def chorus(x, depth=0.0025, rate=0.6, mix=0.5, *key):
    """Two moving copies, one per side."""
    n = x.shape[-1]
    x = np.stack([x, x]) if x.ndim == 1 else x
    out = []
    for c in range(2):
        d = SR * (0.011 + 0.004 * c + depth * slow(n, rate, "chorus", c, *key, parts=2))
        out.append(x[c] * (1 - mix * 0.5) + read_at(x[1 - c], np.arange(n) - d) * mix)
    return np.stack(out)


def echo(x, delay, feedback=0.45, lo=300.0, hi=3200.0, cross=True):
    """Tape echo for a loop, all repeats at once. cross sends them from side to side."""
    n = x.shape[-1]
    x = np.stack([x, x]) if x.ndim == 1 else x
    X = turned(x)
    w = TAU * np.arange(n // 2 + 1) / n
    L = feedback * response(n, ("hp", lo, 0.6), ("lp", hi, 0.6)) * np.exp(-1j * w * delay * SR)
    if cross:                                          # the first repeat on the left, the second on the right
        m = (X[0] + X[1]) * 0.7071
        Y = np.stack([m * L, m * L * L]) / (1.0 - L * L)
    else:
        Y = X * L / (1.0 - L)
    return back(Y.astype(np.complex64), n) / feedback


# --- rooms ------------------------------------------------------------------------------------------------------------

ROOMS = {   # seconds of decay at 125, 500, 2k, 8k Hz; pre-delay; bloom; early reflections (count, spread, level); low cut; high cut
    "box": ((0.32, 0.30, 0.22, 0.12), 0.002, 0.004, (14, 0.028, 1.5), 150.0, 6500.0),
    "room": ((0.70, 0.62, 0.50, 0.28), 0.006, 0.008, (12, 0.045, 0.9), 160.0, 8500.0),
    "plate": ((1.5, 1.7, 1.5, 0.8), 0.014, 0.006, (6, 0.030, 0.35), 220.0, 9500.0),
    "hall": ((2.6, 2.7, 2.2, 1.0), 0.026, 0.035, (10, 0.090, 0.45), 190.0, 7500.0),
    "sky": ((4.2, 5.2, 4.4, 1.9), 0.040, 0.120, (6, 0.140, 0.2), 230.0, 7000.0),
}


@functools.lru_cache(maxsize=16)
def room(name):
    """Impulse response, (4, n): left to left, left to right, right to left, right to right. Dense noise whose bands die
    at their own speed, with a few early reflections in front. Lows are the same on both sides, highs are not."""
    rt, pre, bloom, (count, spread, level), lo, hi = ROOMS[name]
    n = secs(max(rt) * 1.15 + pre)
    r = rng("room", name)
    t = time(n)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    lf = np.log2(np.maximum(f, 20.0))
    centres = np.arange(np.log2(62.5), np.log2(16001.0), 1.0)
    out = np.zeros((4, n))
    src = np.fft.rfft(r.standard_normal((4, n)), axis=1)
    both = src[0] * 0.7071 + src[3] * 0.7071
    for j, c in enumerate(centres):
        w = np.cos(np.clip(lf - c, -1, 1) * np.pi / 2) ** 2
        if j == 0:
            w = np.where(lf < c, 1.0, w)
        if j == len(centres) - 1:
            w = np.where(lf > c, 1.0, w)
        d = np.exp(np.interp(c, np.log2([125.0, 500.0, 2000.0, 8000.0]), np.log(rt)))
        same = np.clip((8.6 - c) / 1.6, 0.0, 0.85)     # below 200 Hz nearly mono
        part = np.fft.irfft((src * np.sqrt(1 - same ** 2) + both * same) * np.sqrt(w), n=n, axis=1)
        out += part * np.exp(-6.9078 * t / d) * (1.0 - np.exp(-t / bloom))
    out /= np.sqrt((out ** 2).sum(axis=1).mean())
    for j in range(count):                              # early reflections: walls of board
        at = pre * 0.6 + spread * ((j + r.random()) / count) ** 1.2
        g = level * 0.42 * np.exp(-1.6 * at / spread) * r.choice([-1, 1])
        pan = r.uniform(0.15, 0.85)
        i = secs(at)
        for ch, a in ((0, 1 - pan), (1, pan), (2, pan), (3, 1 - pan)):
            out[ch, i:i + 24] += g * a * np.hanning(26)[1:-1] / 6.0
    shift = secs(pre)
    out = np.concatenate([np.zeros((4, shift)), out], axis=1)[:, :n]
    out = filt(out, ("hp", lo, 0.7), ("lp", hi, 0.6))
    return edges(out, 0.0002, 0.1) / np.sqrt((out ** 2).sum(axis=1).mean())


def reverb(x, name):
    """The room alone, for a loop."""
    n = x.shape[-1]
    x = np.stack([x, x]) if x.ndim == 1 else x
    h = room(name)
    if h.shape[1] > n:
        h = h[:, :n] + np.pad(h[:, n:], ((0, 0), (0, 2 * n - h.shape[1])))
    H = turned(np.pad(h, ((0, 0), (0, n - h.shape[1]))))
    X = turned(x)
    return back(np.stack([X[0] * H[0] + X[1] * H[2], X[0] * H[1] + X[1] * H[3]]), n) * 0.7071


def ring(x, name, level, tail=None):
    """A single mono sound in a room, tail and all."""
    h = room(name)
    h = (h[0] + h[1] + h[2] + h[3]) * 0.5
    wet = signal.fftconvolve(x, h)
    n = len(x) + secs(tail if tail is not None else max(ROOMS[name][0]) * 0.8)
    out = np.zeros(n)
    out[:len(x)] = x
    m = min(n, len(wet))
    out[:m] += wet[:m] * level
    return edges(out, 0.0, 0.08 if tail is None else min(tail * 0.5, 0.08))


# --- loudness ---------------------------------------------------------------------------------------------------------

def _k_filter():
    k = np.tan(np.pi * 1681.974450955533 / SR)
    q, vh = 0.7071752369554196, 10.0 ** (3.999843853973347 / 20.0)
    vb, a0 = vh ** 0.4996667741545416, 1.0 + k / q + k * k
    shelf = [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0, 1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    k, q = np.tan(np.pi * 38.13547087602444 / SR), 0.5003270373238773
    a0 = 1.0 + k / q + k * k
    return np.array([shelf, [1.0, -2.0, 1.0, 1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]])


K_FILTER = _k_filter()


def k_weight(x, loop=True):
    """What the ear makes of it. A loop is played in from its own last second."""
    if not loop:
        return signal.sosfilt(K_FILTER, x, axis=-1)
    m = min(SR, x.shape[-1])
    return signal.sosfilt(K_FILTER, np.concatenate([x[..., -m:], x], axis=-1), axis=-1)[..., m:]


def blocks(x, size=0.4, hop=0.1, loop=True):
    """K-weighted loudness of short windows, in LUFS (stereo adds up, mono counts once)."""
    y = k_weight(np.atleast_2d(x), loop) ** 2
    p = y.sum(axis=0)
    w, h = secs(size), secs(hop)
    if loop:
        p = np.concatenate([p, p[:w]])
    elif len(p) < w:
        p = np.pad(p, (0, w - len(p)))
    c = np.concatenate([[0.0], np.cumsum(p)])
    i = np.arange(0, len(c) - w, h)
    return -0.691 + 10.0 * np.log10(np.maximum((c[i + w] - c[i]) / w, 1e-12))


def lufs(x, loop=True):
    """Integrated loudness, ITU-R BS.1770 with both gates."""
    b = blocks(x, loop=loop)
    b = b[b > -70.0]
    if not len(b):
        return -99.0
    mean = lambda v: 10.0 * np.log10(np.mean(10.0 ** (v / 10.0)))
    return float(mean(b[b > mean(b) - 10.0]))


def punch(x, size=0.05):
    """How loud a short sound seems: the loudest 50 ms."""
    return float(blocks(np.pad(x, (0, secs(size))), size, 0.005, loop=False).max())


def peak(x, true=True):
    y = np.asarray(x)
    if true:
        y = signal.resample_poly(y, 4, 1, axis=-1)
    return float(to_db(np.abs(y).max()))


def limiter_gain(x, ceiling, look=0.003, release=0.12):
    """Gain curve that keeps a loop under the ceiling, seeing peaks before they come."""
    p = np.abs(upsample(x, 2))
    p = np.maximum(p[..., ::2], p[..., 1::2])
    p = p.max(axis=0) if p.ndim == 2 else p
    g = np.minimum(1.0, ceiling / np.maximum(p, 1e-9))
    if g.min() >= 1.0:
        return np.ones(len(g))
    m = secs(look)
    g = minimum_filter1d(g, 2 * m + 1, mode="wrap")
    hop = 32
    pad = (-len(g)) % hop
    c = np.pad(g, (0, pad), constant_values=1.0).reshape(-1, hop).min(axis=1)
    k = 1.0 - np.exp(-hop / SR / release)
    v = 1.0
    for _ in range(2):                                 # the second lap starts where the first one ended
        out = np.empty(len(c))
        for i, want in enumerate(c):
            v = want if want < v else v + (want - v) * k
            out[i] = v
    g = np.minimum(g, np.interp(np.arange(len(g)), (np.arange(len(out)) + 0.5) * hop, out, period=len(g)))
    w = np.hanning(2 * m + 1)
    return convolve1d(g, w / w.sum(), mode="wrap")


def squeeze(x, over=-20.0, ratio=2.0, attack=0.012, release=0.16, key=None, knee=6.0):
    """Gentle bus compressor for a loop. key is what it listens to."""
    y = np.atleast_2d(x if key is None else key)
    hop = 64
    n = y.shape[-1]
    pad = (-n) % hop
    lev = 10.0 * np.log10(np.maximum(np.pad((y ** 2).mean(axis=0), (0, pad)).reshape(-1, hop).mean(axis=1), 1e-10))
    o = lev - over
    red = np.where(o < -knee / 2, 0.0, np.where(o > knee / 2, o, (o + knee / 2) ** 2 / (2 * knee))) * (1.0 / ratio - 1.0)
    ka, kr = 1.0 - np.exp(-hop / SR / attack), 1.0 - np.exp(-hop / SR / release)
    v = 0.0
    for _ in range(2):
        out = np.empty(len(red))
        for i, want in enumerate(red):
            v += (want - v) * (ka if want < v else kr)
            out[i] = v
    g = db(np.interp(np.arange(n), (np.arange(len(out)) + 0.5) * hop, out, period=n))
    return x * g
