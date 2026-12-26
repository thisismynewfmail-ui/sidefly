#!/usr/bin/env python3
"""What can be seen from where in the night shift, so that the rest need not be drawn.

    python3 tools/night_see.py one two

Stands in some hundred places, looks around in colours that stand for pieces (game/tests/night_see.gd), counts, and writes
game/assets/night/see_one.json: for every place to stand a row of bits, one for every piece and every storey of the city.
The game draws what is seen from the places within ten metres.
To be run again after a new bake, or when towers move."""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE, LOOKS = 200, 5
JOBS = 3
LEAST = 3                # so many points of a picture have to show it


def see(stage):
    tmp = tempfile.mkdtemp()
    more = [os.environ["PICS"]] if "PICS" in os.environ else ["-"]
    jobs = []
    for i in range(JOBS):
        raw = os.path.join(tmp, "raw%d" % i)
        jobs.append((raw, subprocess.Popen(["timeout", "280", "xvfb-run", "-a", "-s", "-screen 0 640x360x24", "godot", "--path", os.path.join(HERE, "game"), "--rendering-driver", "opengl3",
                                            "--resolution", "320x180", "--audio-driver", "Dummy", "-s", "tests/night_see.gd", "--", stage, raw, *more, "%d/%d" % (i, JOBS)],
                                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    stands, pics, d = [], [], None
    for raw, job in jobs:
        for line in job.communicate()[0].splitlines():
            if "SAW" in line or "SCRIPT ERROR" in line or "Parse Error" in line:
                print(line)
        d = json.load(open(raw + ".json"))
        stands += d["stands"]
        pics.append(np.fromfile(raw, np.uint8).reshape(len(d["stands"]), LOOKS * SIZE * SIZE, 3))
        os.remove(raw)
    pics = np.concatenate(pics)
    d["stands"] = stands
    n = len(d["chunks"]) + d["towers"]
    areas = sorted({s[0] for s in d["stands"]})
    at = np.array([s[1:] for s in d["stands"]])
    of = [s[0] for s in d["stands"]]
    seen = np.zeros((len(of), n), bool)
    much = np.zeros((len(of), n), int)
    for i in range(len(of)):
        q = np.rint((pics[i].astype(float) - 10) / 20).astype(int)
        off = np.abs(pics[i].astype(int) - 10 - q * 20).max(1) > 8
        k = q[:, 0] + 12 * q[:, 1] + 144 * q[:, 2] - 1
        k = k[~off]
        c = np.bincount(k[(k >= 0) & (k < n)], minlength=n)
        seen[i] = c >= LEAST
        much[i] = c
    if "KEEP" in os.environ:
        np.savez(os.environ["KEEP"], much=much, at=at, of=np.array(of), pieces=len(d["chunks"]))
    bits = np.packbits(seen, axis=1, bitorder="little")
    lines = [[round(float(v), 1) for v in at[i]] + [bits[i].tobytes().hex()] for i in range(len(of))]
    json.dump({"chunks": d["chunks"], "stands": lines}, open(os.path.join(HERE, "game/assets/night/see_%s.json" % stage), "w"), separators=(",", ":"))
    c = len(d["chunks"])
    print("  %d places; from one of them one sees %.0f of %d pieces and %.0f of %d storeys" % (len(of), seen[:, :c].sum(1).mean(), c, seen[:, c:].sum(1).mean(), d["towers"]))
    never = [k for k, v in zip(d["chunks"], seen.any(0)) if not v]
    if never:
        print("  nobody ever sees", ", ".join(never))


for s in sys.argv[1:] or ["one", "two"]:
    see(s)
