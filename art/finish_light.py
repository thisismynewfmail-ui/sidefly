"""Turn raw baked light into the atlases the game loads.   python3 finish_light.py boxtown ...

key  -> <name>_key.webp    sqrt(light / 1.5)
neon -> <name>_neon.webp   sqrt(light / 3)
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "game", "assets", "props")


def clean(px, mask, soft):
    """Despeckle, then a small blur that never crosses out of an island."""
    a = np.stack([median_filter(px[..., i], 3) for i in range(3)], 2)
    hot = px > a * 1.6 + 0.03
    px = np.where(hot, a, px)
    w = gaussian_filter(mask, soft)
    return np.stack([gaussian_filter(px[..., i] * mask, soft) / np.maximum(w, 1e-4) for i in range(3)], 2)


def flood(out, mask):
    """Fill the gaps between islands so mipmaps do not bleed black."""
    for r in (4, 16, 64):
        hole = mask < 0.5
        w = gaussian_filter(mask, r)
        fill = np.stack([gaussian_filter(out[..., i] * mask, r) / np.maximum(w, 1e-5) for i in range(3)], 2)
        ok = hole & (w > 1e-3)
        out[ok] = fill[ok]
        mask = np.maximum(mask, ok.astype(np.float32))
    return out


for name in sys.argv[1:]:
    key = np.load(os.path.join(HERE, "out", name + "_key.npy")).astype(np.float32)
    mask = (key.sum(2) > 1e-5).astype(np.float32)
    for tag, top, soft, q in (("key", 1.5, 0.65, 90), ("neon", 3.0, 1.1, 88)):
        px = np.load(os.path.join(HERE, "out", "%s_%s.npy" % (name, tag))).astype(np.float32)
        out = flood(clean(px, mask, soft), mask.copy())
        v = np.sqrt(np.clip(out / top, 0, 1))
        path = os.path.join(OUT, "%s_%s.webp" % (name, tag))
        Image.fromarray((v * 255 + 0.5).astype(np.uint8)).save(path, quality=q, method=5)
        lit = px[mask > 0.5]
        print(name, tag, "coverage %.0f%%" % (100 * mask.mean()), "p50", np.percentile(lit, 50, axis=0).round(2), "p95", np.percentile(lit, 95, axis=0).round(2), "max", lit.max(0).round(2), os.path.getsize(path) // 1024, "KB")
