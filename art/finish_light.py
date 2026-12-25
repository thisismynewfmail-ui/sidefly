"""Turn raw baked light into the atlases the game loads.   python3 finish_light.py boxtown ...

key  -> <name>_key.webp    sqrt(light / 1.5)
neon -> <name>_neon.webp   sqrt(light / 3)
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, label, median_filter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "game", "assets", "props")


def nearest(px, mask):
    """Every empty texel takes the light of the closest one that has some."""
    idx = distance_transform_edt(mask < 0.5, return_distances=False, return_indices=True)
    return px[idx[0], idx[1]], idx


def clean(px, mask, soft, edge):
    """Despeckle, then blur inside each island only. `edge` keeps shadows crisp: light that differs a lot does not mix."""
    isl, _ = label(mask > 0.5, structure=np.ones((3, 3)))
    full, _ = nearest(px, mask)
    med = np.stack([median_filter(full[..., i], 3) for i in range(3)], 2)
    px = np.where(full > med * 1.5 + 0.02, med, full)
    lum = np.sqrt(np.clip(px.sum(2), 0, 9))
    r = int(np.ceil(soft * 2.2))
    acc = px.copy()
    tot = np.ones(px.shape[:2], np.float32)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if (dx == 0 and dy == 0) or dx * dx + dy * dy > r * r + 0.5:
                continue
            w = np.exp(-(dx * dx + dy * dy) / (2 * soft * soft))
            q = np.roll(px, (dy, dx), (0, 1))
            k = w * (np.roll(isl, (dy, dx), (0, 1)) == isl)
            if edge:
                k = k * np.exp(-((np.roll(lum, (dy, dx), (0, 1)) - lum) / edge) ** 2)
            acc += q * k[..., None]
            tot += k
    return (acc / tot[..., None]).astype(np.float32)


for name in sys.argv[1:]:
    key = np.load(os.path.join(HERE, "out", name + "_key.npy")).astype(np.float32)
    mask = (key.sum(2) + np.load(os.path.join(HERE, "out", name + "_neon.npy")).astype(np.float32).sum(2) > 0).astype(np.float32)
    for tag, top, soft, edge, q in (("key", 1.5, 0.9, 0.22, 90), ("neon", 3.0, 2.2, 0.45, 88)):
        px = np.load(os.path.join(HERE, "out", "%s_%s.npy" % (name, tag))).astype(np.float32)
        out, _ = nearest(clean(px, mask, soft, edge), mask)
        v = np.sqrt(np.clip(out / top, 0, 1))
        path = os.path.join(OUT, "%s_%s.webp" % (name, tag))
        Image.fromarray((v * 255 + 0.5).astype(np.uint8)).save(path, quality=q, method=5)
        lit = px[mask > 0.5]
        print(name, tag, "coverage %.0f%%" % (100 * mask.mean()), "p50", np.percentile(lit, 50, axis=0).round(2), "p95", np.percentile(lit, 95, axis=0).round(2), "max", lit.max(0).round(2), os.path.getsize(path) // 1024, "KB")
