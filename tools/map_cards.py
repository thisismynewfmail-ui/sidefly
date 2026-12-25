"""Cut the photographs of map_cards.gd out along their outline, with a rim of cream paper.   python3 tools/map_cards.py <dir>"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "map")
os.makedirs(OUT, exist_ok=True)
RIM = 6.5
for f in sorted(os.listdir(SRC)):
    if not f.endswith(".png") or "_" not in f:
        continue
    im = np.asarray(Image.open(os.path.join(SRC, f)).convert("RGBA"), dtype=np.float32) / 255
    a = im[..., 3]
    rgb = np.where(a[..., None] > 0.02, im[..., :3], 0)
    solid = a > 0.5
    dist = distance_transform_edt(~solid)
    rim = np.clip(RIM - dist + 0.5, 0, 1)
    rim[-4:] = np.maximum(rim[-4:], 0)
    paper = np.array([0.955, 0.915, 0.80])[None, None] * (0.94 + 0.06 * np.clip(1 - dist / RIM, 0, 1))[..., None]
    col = rgb * a[..., None] + paper * (1 - a[..., None])
    alpha = np.maximum(a, rim)
    # colour under empty pixels = paper, so nothing dark bleeds in
    out = np.dstack([np.where(alpha[..., None] > 0.01, col, paper), alpha])
    img = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    k = 1024 / img.width
    img = img.resize((1024, round(img.height * k)), Image.LANCZOS)
    p = os.path.join(OUT, f.replace(".png", ".webp"))
    img.save(p, quality=86, method=6)
    print(f, img.size, os.path.getsize(p) // 1024, "KB")
