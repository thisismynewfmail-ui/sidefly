#!/usr/bin/env python3
"""Measure what ships, after encoding: python3 audio/check.py

Songs: are the three layers equally long, does Godot turn round where the file ends, how loud is every combination the game can
mix, does a peak go over, is the seam of the loop as quiet as any other place. Effects: does the sound begin at once, how loud, how high the peak. And the size of it all.
Ends with the number of complaints, which is also the exit code.
"""
import glob
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dsp import SR, filt, lufs, peak, punch                                                                # noqa: E402

ASSETS = os.path.join(HERE, "..", "game", "assets", "audio")
LAYERS = ("base", "drive", "sky")
SLOW = ("whale", "horn", "purr", "snore", "moon", "patter", "grumble", "heave", "n_lorry")            # these are allowed to breathe in
LIMIT = 14.3e6                                                                             # 12 MB, and 2.3 for the night shift
wrong = []


def load(path, channels):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(channels), "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, channels).T.astype(float)


def endless(path):
    """A loop in the middle of the room, as the game plays it: decoded at its own rate and joined to itself, and only then brought to
    44100 (ffmpeg would start from silence and end in it, and hear a seam that is not there)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate,channels", "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    rate, channels = (int(v) for v in r.stdout.strip().split(","))
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).reshape(-1, channels).astype(float).sum(axis=1) * (1.0 if channels == 1 else 0.7071)
    n = round(len(x) * SR / rate)
    X = np.zeros(n // 2 + 1, complex)
    Y = np.fft.rfft(x)[:len(X)]
    X[:len(Y)] = Y
    return np.fft.irfft(X, n) * n / len(x)


def seam(x, bars=1):
    """Roughness of the 3 ms around the loop point in dB, against the loudest 3 ms elsewhere and against what is usual on the
    first beat of a bar (below 0: nothing to hear)."""
    x = np.atleast_2d(x)
    n = x.shape[1]
    y = np.stack([filt(np.diff(np.roll(c, n // 2), 2, append=[0.0, 0.0]), ("hp", 5000.0)) for c in x])      # the seam is in the middle now
    w = int(0.003 * SR)
    e = np.convolve((y ** 2).sum(axis=0), np.ones(w) / w, "same")
    at = lambda i: e[max(i - w, 0):i + w].max()
    rest = np.percentile(e[2 * w:-2 * w], 99.5)
    if bars > 2:
        rest = max(rest, np.median([at((n // 2 + int(round(n * b / bars))) % n) for b in range(1, bars) if b != bars // 2]))
    return 10 * np.log10(at(n // 2) / (rest + 1e-20) + 1e-12)


def complain(text):
    wrong.append(text)
    return "   <-- " + text


def music():
    tempo = json.load(open(os.path.join(ASSETS, "tempo.json")))
    names = sorted({os.path.basename(p).rsplit("_", 1)[0] for p in glob.glob(os.path.join(ASSETS, "music", "*.ogg"))})
    print("%-11s %8s  %6s %6s %6s %6s   %5s  %-18s %-18s" % ("song", "seconds", "base", "+drive", "+sky", "all", "peak", "seams (dB)", "kbit/s"))
    for n in names:
        p = [os.path.join(ASSETS, "music", "%s_%s.ogg" % (n, l)) for l in LAYERS]
        x = [load(q, 2) for q in p]
        note = ""
        if len({a.shape[1] for a in x}) != 1:
            note = complain(n + ": layers differ in length %s" % [a.shape[1] for a in x])
            print(n, note)
            continue
        mixes = [x[0], x[0] + x[1], x[0] + x[2], sum(x)]
        top = max(peak(m) for m in mixes)
        if top > -0.5:
            note += complain("%s: peak %.1f dBFS" % (n, top))
        if max(abs(a.mean()) for a in x) > 1e-3:
            note += complain(n + ": DC")
        bpm, bars, meter = (tempo[n] + [4])[:3]
        late = x[0].shape[1] - int(bars * meter * SR * 60 / bpm)                        # Godot counts beats, and cuts what is longer
        if not -88 < late <= 0:
            note += complain("%s: %d samples longer than its bars" % (n, late))
        s = [seam(a, bars) for a in x]
        if max(s) > 3.0:
            note += complain("%s: seam %.1f dB" % (n, max(s)))
        d = x[0].shape[1] / SR
        print("%-11s %8.3f  %6.1f %6.1f %6.1f %6.1f   %5.1f  %-18s %-18s%s" % (
            n, d, *[lufs(m) for m in mixes], top, " ".join("%5.1f" % q for q in s), " ".join("%3.0f" % (os.path.getsize(q) * 8e-3 / d) for q in p), note))


def effects():
    from effects import SOUNDS
    print("%-11s %8s  %6s %6s   %9s  %6s" % ("effect", "seconds", "loud", "peak", "onset ms", "seam"))
    for n, (_, loud, loop) in SOUNDS.items():
        path = os.path.join(ASSETS, "sfx", n + ".ogg")
        if not os.path.exists(path):
            print(n, complain(n + ": missing"))
            continue
        x = endless(path) if loop else load(path, 1)[0]
        note = ""
        a = np.abs(x)
        onset = np.argmax(a > a.max() * 0.1) / SR * 1000
        if onset > 5.0 and n not in SLOW and not loop:
            note += complain("%s: starts after %.1f ms" % (n, onset))
        if peak(x) > -0.8:
            note += complain("%s: peak %.1f dBFS" % (n, peak(x)))
        if abs(x.mean()) > 2e-3:
            note += complain(n + ": DC")
        s = seam(x) if loop else None
        if loop and s > 3.0:
            note += complain("%s: seam %.1f dB" % (n, s))
        if not loop and max(abs(x[-1]), 0) > 0.003:
            note += complain(n + ": ends abruptly")
        if abs(punch(x) - loud) > 1.0:
            note += complain("%s: %.1f instead of %.1f LUFS" % (n, punch(x), loud))
        print("%-11s %8.3f  %6.1f %6.1f   %9.1f  %6s%s" % (n, len(x) / SR, punch(x), peak(x), onset, "" if s is None else "%.1f" % s, note))


if __name__ == "__main__":
    music()
    print()
    effects()
    size = {k: sum(os.path.getsize(p) for p in glob.glob(os.path.join(ASSETS, k, "*.ogg"))) for k in ("music", "sfx")}
    print("\nmusic %.2f MB, effects %.2f MB, together %.2f MB" % (size["music"] / 1e6, size["sfx"] / 1e6, sum(size.values()) / 1e6))
    if sum(size.values()) > LIMIT:
        complain("more than %.0f MB" % (LIMIT / 1e6))
    print("%d complaints%s" % (len(wrong), "".join("\n   " + w for w in wrong)))
    sys.exit(min(len(wrong), 99))
