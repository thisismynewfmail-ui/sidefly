"""Turn raw baked light into the atlas the game loads.   python3 finish_light.py meadow ..."""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
for name in sys.argv[1:]:
    px = np.load(os.path.join(HERE, "out", name + "_light.npy")).astype(np.float32)
    mask = (px.sum(2) > 1e-4).astype(np.float32)
    s = 0.9
    w = gaussian_filter(mask, s)
    out = np.stack([gaussian_filter(px[..., i] * mask, s) / np.maximum(w, 1e-4) for i in range(3)], 2)
    # flood the gaps so mipmaps do not bleed black into the paper
    for r in (4, 16, 64):
        hole = mask < 0.5
        w = gaussian_filter(mask, r)
        fill = np.stack([gaussian_filter(out[..., i] * mask, r) / np.maximum(w, 1e-5) for i in range(3)], 2)
        ok = hole & (w > 1e-3)
        out[ok] = fill[ok]
        mask = np.maximum(mask, ok.astype(np.float32))
    lit = px[(px.sum(2) > 1e-4)]
    v = np.clip(out / 2.0, 0, 1)
    v = np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(v, 1 / 2.4) - 0.055)
    im = Image.fromarray((v * 255 + 0.5).astype(np.uint8))
    path = os.path.join(HERE, "..", "game", "assets", "props", name + "_light.webp")
    im.save(path, quality=88, method=6)
    print(name, "coverage %.0f%%" % (100 * (px.sum(2) > 1e-4).mean()), "light p5/p50/p95", np.percentile(lit.mean(1), [5, 50, 95]).round(2), os.path.getsize(path) // 1024, "KB")
