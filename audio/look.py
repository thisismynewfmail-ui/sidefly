"""Eyes for the ears: spectrograms, waveforms and spectra as pictures, and the numbers that go with them.

python3 audio/look.py out.png file.ogg [file.ogg ...]      one panel per file
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from dsp import SR, lufs, peak, punch, to_db

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "fonts", "BarlowCondensed-Medium.ttf")
_STOPS = np.array([[8, 7, 26], [42, 18, 92], [120, 30, 120], [205, 60, 95], [250, 140, 60], [255, 220, 120], [255, 255, 240]], float)
MAP = np.stack([np.interp(np.linspace(0, 6, 256), range(7), _STOPS[:, c]) for c in range(3)], 1).astype(np.uint8)


def font(s):
    return ImageFont.truetype(FONT, s)


def load(path, channels=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(channels), "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, channels).T.astype(float)


def spectrogram(x, w, h, lo=40.0, hi=18000.0, win=4096, floor=-84.0):
    """Log frequency upwards, time to the right, 0..255."""
    x = x.mean(axis=0) if x.ndim == 2 else x
    x = np.pad(x, (win // 2, win // 2))
    at = np.linspace(0, len(x) - win, w).astype(int)
    fr = np.stack([x[a:a + win] for a in at]) * np.hanning(win)
    s = np.abs(np.fft.rfft(fr, axis=1)) / (win * 0.25)
    f = np.fft.rfftfreq(win, 1 / SR)
    rows = np.geomspace(hi, lo, h + 1)
    out = np.zeros((h, w))
    for j in range(h):
        a, b = np.searchsorted(f, rows[j + 1]), np.searchsorted(f, rows[j])
        if b > a:
            out[j] = s[:, a:b].max(axis=1)
        else:
            c = np.interp(np.sqrt(rows[j] * rows[j + 1]), f, np.arange(len(f)))
            k = int(c)
            out[j] = s[:, k] * (1 - c + k) + s[:, min(k + 1, len(f) - 1)] * (c - k)
    return np.clip((to_db(out) - floor) / -floor, 0, 1)


def panel(x, title, w=620, h=250, win=4096, lines=None, floor=-84.0):
    """One sound: spectrogram on top, waveform below."""
    im = Image.new("RGB", (w, h + 64), "#0c0b18")
    s = spectrogram(x, w - 40, h, win=win, floor=floor)
    im.paste(Image.fromarray(MAP[(s * 255).astype(int)]), (40, 18))
    d = ImageDraw.Draw(im)
    for f in (50, 100, 200, 500, 1000, 2000, 5000, 10000):
        y = 18 + h * (1 - np.log(f / 40) / np.log(18000 / 40))
        d.line([(36, y), (40, y)], fill="#8a86b0")
        d.text((4, y - 7), "%dk" % (f // 1000) if f >= 1000 else str(f), font=font(12), fill="#8a86b0")
    m = x if x.ndim == 1 else x.mean(axis=0)
    n = len(m)
    c = 18 + h + 23
    k = w - 40
    idx = np.linspace(0, n, k + 1).astype(int)
    for i in range(k):
        seg = m[idx[i]:max(idx[i + 1], idx[i] + 1)]
        d.line([(40 + i, c - 21 * seg.max()), (40 + i, c - 21 * seg.min())], fill="#6fd0ff")
    dur = n / SR
    step = next(v for v in (0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10) if dur / v <= 12)
    for i in range(int(dur / step) + 1):
        d.line([(40 + k * i * step / dur, 18 + h + 44), (40 + k * i * step / dur, 18 + h + 47)], fill="#8a86b0")
        d.text((40 + k * i * step / dur + 2, 18 + h + 46), "%g" % (i * step), font=font(12), fill="#8a86b0")
    for v in lines or ():
        d.line([(40 + k * v / dur, 18), (40 + k * v / dur, 18 + h)], fill="#ffffff40")
    d.text((42, 0), title, font=font(15), fill="#f2ecd8")
    return im


def sheet(panels, path, cols=3):
    w, h = panels[0].size
    rows = (len(panels) + cols - 1) // cols
    im = Image.new("RGB", (w * cols + 8 * (cols - 1), (h + 8) * rows), "#000")
    for i, p in enumerate(panels):
        im.paste(p, ((i % cols) * (w + 8), (i // cols) * (h + 8)))
    im.save(path)


def thirds(x):
    """Long-term spectrum in third octaves, dB."""
    x = np.atleast_2d(x)
    p = (np.abs(np.fft.rfft(x, axis=1)) ** 2).sum(axis=0) / x.shape[1] ** 2 * 2
    f = np.fft.rfftfreq(x.shape[1], 1 / SR)
    c = 1000.0 * 2.0 ** (np.arange(-14, 13) / 3.0)
    return c, np.array([10 * np.log10(p[(f >= v * 2 ** (-1 / 6)) & (f < v * 2 ** (1 / 6))].sum() + 1e-12) for v in c])


COLS = ["#ff5c9a", "#19e3ff", "#ffa51f", "#a8ff3a", "#9a6dff", "#ffffff", "#ff3b30", "#4fd6b0", "#c0c0d0"]


def spectra(named, path, w=1100, h=520, lo=-75, hi=-10):
    """Third-octave curves of several signals in one picture."""
    im = Image.new("RGB", (w, h), "#0c0b18")
    d = ImageDraw.Draw(im)
    X = lambda f: 50 + (w - 70) * np.log2(f / 35.0) / np.log2(18000 / 35.0)
    Y = lambda v: 20 + (h - 60) * (hi - v) / (hi - lo)
    for f in (50, 100, 200, 500, 1000, 2000, 5000, 10000):
        d.line([(X(f), 20), (X(f), h - 40)], fill="#26233f")
        d.text((X(f) - 8, h - 36), "%dk" % (f // 1000) if f >= 1000 else str(f), font=font(14), fill="#8a86b0")
    for v in range(lo, hi + 1, 10):
        d.line([(50, Y(v)), (w - 20, Y(v))], fill="#26233f")
        d.text((16, Y(v) - 8), str(v), font=font(14), fill="#8a86b0")
    for i, (name, x) in enumerate(named):
        c, p = thirds(x)
        d.line([(X(f), Y(np.clip(v, lo, hi))) for f, v in zip(c, p)], fill=COLS[i % len(COLS)], width=2)
        d.text((60 + 118 * (i % 9), h - 18 - 14 * (i // 9)), name, font=font(15), fill=COLS[i % len(COLS)])
    im.save(path)


def roll(song, path, w=1880, row=7, names=None):
    """The score as a piano roll, one colour per stem: rows are semitones, white lines bars."""
    ev = [e for e in song.score if names is None or e[1] in names]
    lo, hi = int(min(e[4] for e in ev)) - 2, int(max(e[4] for e in ev)) + 3
    order = list(dict.fromkeys(e[1] for e in ev))
    h = (hi - lo) * row
    im = Image.new("RGB", (w, h + 26), "#0c0b18")
    d = ImageDraw.Draw(im)
    X = lambda b: 34 + (w - 40) * b / song.beats
    for m in range(lo, hi):
        y = h - (m - lo + 1) * row
        if m % 12 in (1, 3, 6, 8, 10):
            d.rectangle([34, y, w, y + row - 1], fill="#141226")
        if m % 12 == 0:
            d.text((4, y - 5), "C%d" % (m // 12 - 1), font=font(12), fill="#8a86b0")
    for b in range(int(song.beats) + 1):
        d.line([(X(b), 0), (X(b), h)], fill="#4a4670" if b % song.meter == 0 else "#1e1b36")
        if b % song.meter == 0 and b < song.beats:
            d.text((X(b) + 2, 0), str(b // song.meter + 1), font=font(12), fill="#8a86b0")
    for l, n, a, b, m, v in ev:
        c = COLS[order.index(n) % len(COLS)]
        y = h - (m - lo + 1) * row
        d.rectangle([X(a), y + 1, max(X(a + b) - 1, X(a) + 2), y + row - 2], fill=c if v > 0.5 else None, outline=c)
    for i, n in enumerate(order):
        d.text((40 + i * 120, h + 6), n, font=font(16), fill=COLS[i % len(COLS)])
    im.save(path)


def onset(x):
    """Milliseconds until the sound first reaches a quarter of its first strong peak."""
    m = np.abs(x if x.ndim == 1 else x.mean(axis=0))
    return 1000.0 * int(np.argmax(m > m.max() * 0.25)) / SR


if __name__ == "__main__":
    ps = []
    for p in sys.argv[2:]:
        x = load(p, 2)
        n = x.shape[1] / SR
        ps.append(panel(x, "%s  %.2f s  %.1f LUFS  peak %.1f  punch %.1f" % (os.path.basename(p), n, lufs(x, n > 5), peak(x), punch(x.mean(axis=0))),
                        win=4096 if n > 4 else 1024))
    sheet(ps, sys.argv[1], min(3, len(ps)))
