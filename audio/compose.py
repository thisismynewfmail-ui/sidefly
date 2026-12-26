#!/usr/bin/env python3
"""All the sound of PAR AVION, synthesised from nothing.

python3 audio/compose.py                      everything: nine songs in three layers, all effects, tempo.json
python3 audio/compose.py boxtown mixtape      only these songs
python3 audio/compose.py sfx [id ...]         only effects
python3 audio/compose.py --keep boxtown       also keep wav files of layers and mixes in audio/out (not in git)
python3 audio/compose.py --encode [boxtown]   only encode the kept wav files again, after a change of QUALITY
python3 audio/compose.py --stems a,b boxtown  hear only these stems (to audio/out, nothing is encoded)
"""
import argparse
import os
import subprocess
import sys
import time as clock

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import effects                                                                                             # noqa: E402
import night_effects                                                                                       # noqa: E402
import songs                                                                                               # noqa: E402
from dsp import SR, downsample, lufs, peak                                                                # noqa: E402
from score import LAYERS, clashes                                                                         # noqa: E402

OUT = os.path.join(HERE, "out")
ASSETS = os.path.join(HERE, "..", "game", "assets", "audio")
MIXES = (("base",), ("base", "drive"), ("base", "sky"), ("base", "drive", "sky"))


def wav(path, x):
    x = np.atleast_2d(x)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(len(x)), "-i", "-", "-c:a", "pcm_s24le", path],
                   input=x.T.astype(np.float32).tobytes(), check=True)


def unwav(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).T


def ogg(path, x, q, *more, rate=SR):
    x = np.atleast_2d(x)
    new = os.path.join(OUT, "new_" + os.path.basename(path))
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(rate), "-ac", str(len(x)), "-i", "-", "-map_metadata", "-1", "-fflags", "+bitexact",
                    "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", str(q), *more, new], input=x.T.astype(np.float32).tobytes(), check=True)
    os.replace(new, path)                           # in one step: the game may be running and must never meet half a file
    return os.path.getsize(path)


def song(name, keep=False, stems=None):
    t = clock.time()
    s = songs.ALL[name]()
    print("%s: %d bpm, %d bars, %.2f s" % (name, s.bpm, s.bars, s.n / SR))
    rubs = clashes(s)
    for weight, at, both, what, where in rubs[:8]:
        print("   ? %.2f  bar %d beat %.2f: %s for %.2f beats (%s)" % (weight, at // s.meter + 1, at % s.meter + 1, what, both, where))
    print("   %d rubs, %.1f in all" % (len(rubs), sum(r[0] for r in rubs)))
    layers = s.master(s.desk(stems))
    for n, (l, loud, p) in s.stems.items():
        print("   %-6s %-10s %6.1f LUFS  peak %5.1f" % (l, n, loud, p))
    for m in MIXES:
        x = sum(layers[l] for l in m)
        print("   = %-15s %6.1f LUFS  peak %5.1f" % ("+".join(m), lufs(x), peak(x)))
    if keep or stems:
        os.makedirs(OUT, exist_ok=True)
        for l in LAYERS:
            wav(os.path.join(OUT, "%s_%s.wav" % (name, l)), layers[l])
        wav(os.path.join(OUT, name + "_full.wav"), sum(layers.values()))
    if not stems:
        publish(name, layers)
    print("   %.0f s" % (clock.time() - t))
    return s


def publish(name, layers=None):
    """Encode the three layers. Without them: the wav files that --keep has left."""
    os.makedirs(os.path.join(ASSETS, "music"), exist_ok=True)
    for l in LAYERS:
        x = layers[l] if layers else unwav(os.path.join(OUT, "%s_%s.wav" % (name, l)))
        b = ogg(os.path.join(ASSETS, "music", "%s_%s.ogg" % (name, l)), x, QUALITY.get((name, l), QUALITY[l]), "-cutoff", str(TOP.get((name, l), 15000)))
        print("   %s_%-6s %4d kB  %3.0f kbit/s" % (name, l, b // 1000, b * 8e-3 * SR / x.shape[1]))


# Everything has to fit into 11 MB. The base is heard alone, so it gets the bits; drive and sky never play without it, and it
# covers most of what they lose (measured: noise against the masking threshold). A layer can have its own value: the finale
# plays the sky of Skyhook without drums, and the harbour is full of bare glass. At 2 the encoder starts to keep far more of
# the stereo difference, which costs 8 %. With room for 12 MB, 1.99 everywhere would be the next step: compose.py --encode.
QUALITY = {"base": 1.99, "drive": 0.8, "sky": 0.9, ("skyhook", "sky"): 1.6, ("harbour", "sky"): 1.3}
# The night shift has the longest song of all and 1.6 MB for it. Below 0 there is nothing, but bits that are not spent on the
# last octave (37 dB down) do more good underneath it: measured, this is quieter noise than half the sample rate at the same size.
QUALITY.update({("night", l): 0.0 for l in LAYERS})
TOP = {("night", "base"): 9000, ("night", "drive"): 8000, ("night", "sky"): 8000}


def fewer(x, part, loop):
    """The same sound with a fraction of the samples. Only a loop may ring round the corner, a single sound gets room to do it in."""
    if part == 1 or loop:
        return x if part == 1 else downsample(x, part)
    return downsample(np.concatenate([x, np.zeros(part * 1000 - len(x) % part)]), part)[:len(x) // part]


def sfx(names, keep=False):
    os.makedirs(os.path.join(ASSETS, "sfx"), exist_ok=True)
    total = 0
    for n in names:
        t = clock.time()
        x = effects.render(n)
        if keep:
            os.makedirs(OUT, exist_ok=True)
            wav(os.path.join(OUT, "sfx_" + n + ".wav"), x)
        part, q = night_effects.PACK.get(n, (1, 1.0 if n.startswith("n_") else 4.0))
        b = ogg(os.path.join(ASSETS, "sfx", n + ".ogg"), fewer(x, part, effects.SOUNDS[n][2]), q, rate=SR // part)
        total += b
        print("   %-9s %5.2f s  %5.1f LUFS in 50 ms  peak %5.1f  %5.1f kB   (%.1f s)" % (n, x.shape[-1] / SR, effects.punch(effects.middle(x)), peak(x), b / 1000, clock.time() - t))
    print("   %d effects, %d kB" % (len(names), total // 1000))


def tempo():
    """The beat clock of the game: beats per minute, bars and, if they are not 4, beats per bar. Nothing is played for this."""
    count = lambda s: ", ".join("%d" % x for x in ([s.bpm, s.bars] + ([s.meter] if s.meter != 4 else [])))
    text = "{\n" + ",\n".join('\t"%s": [%s]' % (n, count(f())) for n, f in songs.ALL.items()) + "\n}\n"
    new = os.path.join(OUT, "new_tempo.json")
    os.makedirs(OUT, exist_ok=True)
    with open(new, "w") as f:
        f.write(text)
    os.replace(new, os.path.join(ASSETS, "tempo.json"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="*")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--encode", action="store_true")
    ap.add_argument("--stems")
    a = ap.parse_args()
    if a.what[:1] == ["sfx"]:
        sfx(a.what[1:] or list(effects.SOUNDS), a.keep)
        sys.exit()
    for w in a.what or list(songs.ALL):
        if a.encode:
            publish(w)
        else:
            song(w, a.keep, a.stems.split(",") if a.stems else None)
    if not a.what and not a.encode:
        sfx(list(effects.SOUNDS), a.keep)
    if not a.stems:
        tempo()
