#!/usr/bin/env python3
"""What tin, glass and puddles of the night shift mirror: the places, seen all round from a few spots.

    python3 tools/night_around.py one two      after the last bake of a stage

Writes game/assets/night/around_<stage>_<spot>.webp, six sides of 128 in a row (x+ x- y+ y- z+ z-)."""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "game", "assets", "night")

for stage in sys.argv[1:] or ["one", "two"]:
    tmp = tempfile.mkdtemp()
    out = subprocess.run(["timeout", "280", "xvfb-run", "-a", "-s", "-screen 0 640x360x24", "godot", "--path", os.path.join(HERE, "game"), "--rendering-driver", "opengl3", "--resolution", "320x180",
                          "--audio-driver", "Dummy", "-s", "tests/night_around.gd", "--", stage, tmp], capture_output=True, text=True)
    for line in (out.stdout + out.stderr).splitlines():
        if "SCRIPT ERROR" in line or "Parse Error" in line:
            print(line)
    for f in sorted(glob.glob(os.path.join(tmp, "*.png"))):
        im = Image.open(f).convert("RGB")
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(OUT, os.path.basename(f)[:-4] + ".webp"), quality=92, method=6)
        print(os.path.basename(f)[:-4])
