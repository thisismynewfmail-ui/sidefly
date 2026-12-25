#!/usr/bin/env python3
"""Look into the exported sets: every prop must carry exactly two UV maps (pattern, light), or it is lit from the wrong corner.

    python3 tools/check_props.py            all sets
    python3 tools/check_props.py boxtown    one of them
"""
import glob
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def meshes(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        j = json.loads(f.read(n))
    for m in j["meshes"]:
        yield m["name"], [p["attributes"] for p in m["primitives"]]


bad = 0
names = sys.argv[1:]
for p in sorted(glob.glob(os.path.join(HERE, "game/assets/props/*.glb"))):
    s = os.path.basename(p)[:-4]
    if names and s not in names:
        continue
    wrong = [n for n, prims in meshes(p) if any("TEXCOORD_2" in a for a in prims)]
    none = [n for n, prims in meshes(p) if not n.endswith("__glow") and any("TEXCOORD_1" not in a for a in prims)]
    total = sum(1 for _ in meshes(p))
    bad += len(wrong) + len(none)
    print("%-14s %3d meshes  %s" % (s, total, "fine" if not wrong and not none else "WRONG: " + ", ".join(wrong + none)))
sys.exit(1 if bad else 0)
