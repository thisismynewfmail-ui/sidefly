"""Put the light probes of both halves of a stage into one grid.   python3 art/night_grid.py one|two

<stage>_grid_key.png, <stage>_grid_neon.png   nx wide, below each other for every direction (x+ x- y+ y- z+ z-) and every level a slice nz high,
                                              north on top. sqrt(light / 1.5) and sqrt(light / 3), like the atlases
<stage>_grid.json                             where the grid stands, in the game's axes
Probes that sit inside something take the light of the nearest one that does not.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import night_plan as plan                                 # noqa: E402

OUT = os.path.join(HERE, "..", "game", "assets", "night")


def inside(pl, x, y, z):
    """Is this point in something solid?"""
    m = np.zeros(x.shape, bool)
    for q in pl.solids.values():
        if q["kind"] == "film":
            continue
        (cx, cy, cz), (w, d, h) = q["at"], q["size"]
        a = np.radians(q["yaw"])
        u = (x - cx) * np.cos(a) + (y - cy) * np.sin(a)
        v = -(x - cx) * np.sin(a) + (y - cy) * np.cos(a)
        k = (abs(u) < w / 2 + 0.05) & (abs(v) < d / 2 + 0.05) & (abs(z - cz) < h / 2 + 0.02)
        if q.get("up"):
            s = {"+x": u / w, "-x": -u / w, "+y": v / d, "-y": -v / d}[q["up"]] + 0.5
            k &= z < cz - h / 2 + h * s
        m |= k
    return m


for stage in sys.argv[1:]:
    pl = {"one": plan.P, "two": plan.Q}[stage]
    parts = [np.load(os.path.join(HERE, "out", s + "_probes.npz")) for s, (p, _) in plan.SETS.items() if p is pl and os.path.exists(os.path.join(HERE, "out", s + "_probes.npz"))]
    x0, y0, step, nx, ny = parts[0]["grid"]
    nx, ny = int(nx), int(ny)
    lv = parts[0]["levels"]
    key, neon, n = np.zeros((len(lv), ny, nx, 6, 3)), np.zeros((len(lv), ny, nx, 6, 3)), np.zeros((len(lv), ny, nx))
    for p in parts:
        ix, iy, iz = p["at"].T
        w = 1.0
        np.add.at(key, (iz, iy, ix), p["key"].astype(float) * w)
        np.add.at(neon, (iz, iy, ix), p["neon"].astype(float) * w)
        np.add.at(n, (iz, iy, ix), w)
    zz, yy, xx = np.meshgrid(lv, y0 + np.arange(ny) * step, x0 + np.arange(nx) * step, indexing="ij")
    good = (n > 0) & ~inside(pl, xx, yy, zz)
    key /= np.maximum(n, 1)[..., None, None]
    neon /= np.maximum(n, 1)[..., None, None]
    near = distance_transform_edt(~good, sampling=(1.4, 1.0, 1.0), return_distances=False, return_indices=True)
    key, neon = key[tuple(near)], neon[tuple(near)]
    for a, top, tag in ((key, 1.5, "key"), (neon, 3.0, "neon")):
        v = np.sqrt(np.clip(a / top, 0, 1))
        rows = [v[iz, ::-1, :, f] for f in range(6) for iz in range(len(lv))]
        Image.fromarray((np.concatenate(rows, 0) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "%s_grid_%s.png" % (stage, tag)))
    # row 0 of a slice is the northernmost row: z grows with the rows in the game
    json.dump({"x": float(x0), "z": float(-(y0 + (ny - 1) * step)), "step": float(step), "nx": nx, "nz": ny, "levels": [float(q) for q in lv]}, open(os.path.join(OUT, stage + "_grid.json"), "w"))
    print("grid %s: %d x %d x %d, %.0f%% of %d probes are in the open" % (stage, nx, ny, len(lv), 100 * good.sum() / max((n > 0).sum(), 1), (n > 0).sum()))
