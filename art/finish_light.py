"""Turn raw baked light into the atlases the game loads.   python3 finish_light.py boxtown ...

key  -> <name>_key.webp    sqrt(light / 1.5)
neon -> <name>_neon.webp   sqrt(light / 3)
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, label

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from denoise import denoise                               # noqa: E402
OUT = os.path.join(HERE, "..", "game", "assets", "props")
NIGHT = os.path.join(HERE, "..", "game", "assets", "night")


def nearest(px, mask):
    """Every empty texel takes the light of the closest one that has some."""
    idx = distance_transform_edt(mask < 0.5, return_distances=False, return_indices=True)
    return px[idx[0], idx[1]], idx


def clean(px, mask, split):
    """Take the grain out. Every island gets a colour of its own as a guide, so light does not leak into its neighbours.
    split: the channels are different lights and have nothing to do with each other."""
    full, idx = nearest(px, mask)
    isl, n = label(mask > 0.5, structure=np.ones((3, 3)))
    guide = (np.random.default_rng(1).random((n + 1, 3)).astype(np.float32) * 0.8 + 0.1)[isl[idx[0], idx[1]]]
    if not split:
        return denoise(full, guide)
    return np.stack([denoise(np.repeat(full[..., i:i + 1], 3, 2), guide).mean(2) for i in range(3)], 2)


for name in sys.argv[1:]:
    key = np.load(os.path.join(HERE, "out", name + "_key.npy")).astype(np.float32)
    mask = (key.sum(2) + np.load(os.path.join(HERE, "out", name + "_neon.npy")).astype(np.float32).sum(2) > 0).astype(np.float32)
    for tag, top, split, q in (("key", 1.5, True, 90), ("neon", 3.0, False, 90)):
        px = np.load(os.path.join(HERE, "out", "%s_%s.npy" % (name, tag))).astype(np.float32)
        out, _ = nearest(clean(px, mask, split), mask)
        v = np.sqrt(np.clip(out / top, 0, 1))
        path = os.path.join(NIGHT if name.startswith("night_") else OUT, "%s_%s.webp" % (name, tag))
        Image.fromarray((v * 255 + 0.5).astype(np.uint8)).save(path, quality=q, method=5)
        lit = px[mask > 0.5]
        print(name, tag, "coverage %.0f%%" % (100 * mask.mean()), "p50", np.percentile(lit, 50, axis=0).round(2), "p95", np.percentile(lit, 95, axis=0).round(2), "max", lit.max(0).round(2), os.path.getsize(path) // 1024, "KB")
