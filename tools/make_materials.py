"""Everything the city is made of, as tileable materials.   python3 tools/make_materials.py [preview.png]

mat_a.webp  4 x 4 tiles, albedo: rgb multiplies the piece's own colour, a = 1 - 0.9 x white ink mixed in on top (never 0: importers throw colour away under clear pixels)
mat_d.webp  the same tiles, detail: rg = surface normal, b = gloss, a = cavity (dark in the gaps)
Both import as Texture2DArray. Order: see MATERIALS, shared with art/kit.py and shaders/scrap.gdshaderinc.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_textures as T   # noise, fibres, wrap_draw, line, news

MATERIALS = ["CARD", "EDGE", "PAPER", "WOOD", "DENIM", "TARTAN", "KNIT", "TIN", "FOIL", "PLASTIC", "PCB", "BUBBLE", "NEWS", "STRIPE", "TAPE", "CORK"]
OUT = T.OUT
S = T.S
noise, fibres, wrap_draw, line = T.noise, T.fibres, T.wrap_draw, T.line
yy, xx = (np.mgrid[0:S, 0:S] + 0.5) / S
TAU = 2 * np.pi
one = np.ones((S, S), np.float32)
zero = np.zeros((S, S), np.float32)
albedo, detail = [], []


def grad(h, k):
    """Height to normal (tileable). x right, y up."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    n = np.stack([-gx * k, gy * k, np.ones_like(h)], 2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5


def put(rgb, height, bump, gloss, cavity=None, ink=None):
    rgb = np.asarray(rgb, np.float32)
    if rgb.ndim == 2:
        rgb = np.repeat(rgb[..., None], 3, 2)
    nx, ny = grad(height, bump)
    g = gloss if isinstance(gloss, np.ndarray) else one * gloss
    albedo.append(np.dstack([np.clip(rgb, 0, 1), 1.0 - 0.9 * np.clip(zero if ink is None else ink, 0, 1)]))
    detail.append(np.dstack([nx, ny, np.clip(g, 0, 1), np.clip(one if cavity is None else cavity, 0, 1)]))


fine = noise(S, 60, 220, 1)
mid = noise(S, 8, 40, 2, 0.5)
big = noise(S, 0, 6, 3, 0.8)
fl = fibres(520, 5, 0.015, 0.07, 3)
fd = fibres(520, 6, 0.015, 0.07, 3)

# 0 CARD: kraft liner. Fine pressed lines run down it where the flutes sit behind, uneven like real board
def columns(n, seed, lo, hi):
    """Per-column random values, smoothly varying downwards a little."""
    r = np.random.default_rng(seed)
    v = r.uniform(lo, hi, n)
    return v[(np.floor(xx * n).astype(int)) % n]


fw = xx * 32 + 0.035 * noise(S, 0, 10, 13, 0.6)
ph = fw % 1.0
press = np.exp(-((ph - 0.5) / 0.115) ** 2) * columns(32, 4, 0.25, 1.0)          # thin dark lines
sheen = 0.5 + 0.5 * np.cos((ph - 0.05) * TAU)
speck = np.clip(noise(S, 40, 200, 12) - 2.1, 0, 1)
vert = gaussian_filter(np.random.default_rng(14).normal(size=(S, S)), (26, 0.7), mode="wrap")
vert = (vert - vert.mean()) / vert.std()
a = 0.925 + 0.030 * big + 0.016 * fine + 0.022 * vert - 0.070 * press + 0.016 * (sheen - 0.5) - 0.07 * fd + 0.055 * fl - 0.35 * speck
ridge = sheen
put(np.stack([a, a * (0.992 - 0.012 * big), a * (0.965 - 0.03 * big)], 2), sheen * 0.32 - press * 0.42 + fine * 0.03 + mid * 0.05, 3.2, 0.16 + 0.05 * big)

# 1 EDGE: corrugated board seen from its cut edge. A tile is 6 layer heights square: 4 flutes wide, 6 layers deep,
# each layer glued on by a slightly different machine
from scipy.spatial import cKDTree
LAYERS = 6
X, Y = xx * LAYERS, yy * LAYERS
row = np.clip(Y.astype(int), 0, LAYERS - 1)
fy = Y - row
dist = np.zeros((S, S))
ts = np.linspace(-0.1, 1.1, 9000)
for k in range(LAYERS):
    r = np.random.default_rng(30 + k)
    wob = 0.022 * np.interp(ts % 1, np.arange(14) / 13, r.normal(size=13)[np.r_[0:13, 0]])
    wave = -np.cos((ts * 4 + r.random()) * TAU)
    wave = np.sign(wave) * np.abs(wave) ** 0.80                     # crests glued flat against the liner
    curve = np.stack([ts * LAYERS, 0.5 + 0.375 * wave + wob], 1)
    m = row == k
    dist[m] = cKDTree(curve).query(np.stack([X[m], fy[m]], 1))[0]
fray = noise(S, 10, 90, 31, 0.5)
flute = np.clip((0.074 + 0.008 * fray - dist) / 0.020, 0, 1)
liner = np.clip((0.094 + 0.010 * noise(S, 10, 90, 37, 0.5) - np.minimum(fy, 1 - fy)) / 0.018, 0, 1)
solid = np.maximum(flute, liner)
cell = np.clip(np.minimum(dist, np.minimum(fy, 1 - fy)) / 0.30, 0, 1)
warmth = np.clip(fy * 1.35 - 0.20, 0, 1)
hollow = 0.05 + 0.16 * (1 - cell) ** 2 + 0.26 * warmth ** 1.8      # light spills onto the floor of each cell
streaks = gaussian_filter(np.random.default_rng(19).normal(size=(S, S)), (30, 1.6), mode="wrap")
streaks = (streaks - streaks.mean()) / streaks.std()
lit = 0.94 + 0.035 * fine + 0.05 * streaks * liner
v = hollow * (1 - solid) + solid * lit
col = np.stack([v, v * (0.74 + 0.24 * solid), v * (0.46 + 0.48 * solid)], 2)
put(col, gaussian_filter(solid, 1.2, mode="wrap"), 3.0, 0.08, 0.66 + 0.34 * solid)

# 2 PAPER
put(0.955 + 0.016 * fine + 0.02 * big + 0.03 * fl - 0.03 * fd, fine * 0.12 + mid * 0.3, 0.8, 0.14)

# 3 WOOD: three planks, grain with dark flecks
plank = np.floor(yy * 3)
py = (yy * 3) % 1
warp = 0.55 * noise(S, 0, 4, 41, 0.6) + 0.16 * noise(S, 3, 14, 42, 0.6)
rings = 0.5 + 0.5 * np.sin((yy * 21 + warp * 1.15 + plank * 2.7) * TAU)
streak = gaussian_filter(np.random.default_rng(5).normal(size=(S, S)), (0.7, 34), mode="wrap")
streak = (streak - streak.mean()) / streak.std()
fleck = gaussian_filter(np.random.default_rng(6).normal(size=(S, S)), (0.9, 8), mode="wrap")
fleck = np.clip(fleck / fleck.std() - 1.25, 0, 1.4)
gap = np.clip(1.6 - np.minimum(py, 1 - py) * S / 3 / 2.0, 0, 1)
w = 0.90 - 0.13 * rings ** 2.2 + 0.065 * streak - 0.30 * fleck + np.take([0.05, -0.07, 0.0], plank.astype(int))
wood = np.stack([w, w * 0.955, w * 0.885], 2) * (1 - 0.72 * gap[..., None])
put(wood, rings * -0.5 + streak * 0.22 - fleck * 0.8 - gap * 4, 2.2, 0.26, 1 - 0.7 * gap)

# 4 DENIM: twill
tw = 0.5 + 0.5 * np.sin((xx * 64 + yy * 64) * TAU)
wp = 0.5 + 0.5 * np.sin(xx * 128 * TAU)
thread = gaussian_filter(np.random.default_rng(9).normal(size=(S, S)), (12, 0.6), mode="wrap")
thread = (thread - thread.mean()) / thread.std()
d = 0.72 + 0.20 * tw * (0.7 + 0.3 * wp) + 0.07 * thread + 0.07 * big
put(d, tw * 1.2 + wp * 0.4 + thread * 0.3, 2.2, 0.05, 0.8 + 0.2 * tw)

# 5 TARTAN: coloured in, for blankets and awnings
def band(v, lo, hi):
    return ((v % 1 >= lo) & (v % 1 < hi)).astype(np.float32)


def sett(v):
    col = np.zeros((S, S, 3), np.float32) + np.array([0.80, 0.16, 0.18], np.float32)
    for lo, hi, c_ in ((0.10, 0.34, (0.10, 0.17, 0.30)), (0.20, 0.24, (0.95, 0.75, 0.25)), (0.52, 0.56, (0.97, 0.95, 0.90)), (0.66, 0.90, (0.08, 0.32, 0.30)), (0.77, 0.79, (0.97, 0.95, 0.90))):
        m = band(v, lo, hi)[..., None]
        col = col * (1 - m) + np.array(c_, np.float32) * m
    return col


weave = ((np.floor(xx * S / 4) + np.floor(yy * S / 4)) % 2)[..., None]
t = sett(xx * 2) * weave + sett(yy * 2) * (1 - weave)
t = 0.55 * t + 0.45 * (sett(xx * 2) + sett(yy * 2)) / 2
put(t * (0.92 + 0.10 * thread[..., None] * 0.5), tw * 0.8 + wp * 0.3, 1.6, 0.04)

# 6 KNIT: rows of V stitches
kx, ky = xx * 16, yy * 20
lx, ly = kx % 1 - 0.5, ky % 1
vee = np.abs(lx) * 1.15
lane = (ly - vee * 0.9) % 1
stitch = np.clip(np.sin(lane * np.pi), 0, 1) ** 0.7 * np.clip(1.15 - np.abs(np.abs(lx) - 0.25) * 3.2, 0, 1)
put(0.46 + 0.54 * stitch + 0.05 * fl - 0.05 * fd, gaussian_filter(stitch, 1.0, mode="wrap") * 3.0, 4.0, 0.03, 0.4 + 0.6 * stitch)

# 7 TIN: brushed, with rolled ribs
br = gaussian_filter(np.random.default_rng(15).normal(size=(S, S)), (0.6, 60), mode="wrap")
br = (br - br.mean()) / br.std()
rib = np.exp(-((((yy * 4) % 1) - 0.5) / 0.055) ** 2)
put(0.86 + 0.045 * br + 0.05 * big, rib * 5 + br * 0.22, 1.6, 0.72 + 0.10 * br, 1 - 0.12 * rib)

# 8 FOIL: crinkled
cr = T.crumple(8, 60) * 6 + T.crumple(18, 24) * 6
put(0.90 + 0.35 * T.crumple(8, 60) + 0.25 * T.crumple(18, 24), gaussian_filter(cr, 1.4, mode="wrap") * 2.4 + noise(S, 3, 16, 51, 0.8) * 0.9, 3.6, 0.95)

# 9 PLASTIC
put(0.97 + 0.012 * big, big * 0.6 + noise(S, 2, 10, 52, 0.6) * 0.5, 1.2, 0.88 + 0.03 * fine)


# 10 PCB: traces and pads in white ink
def traces():
    r = np.random.default_rng(33)
    paths = []
    for _ in range(46):
        x, y = r.integers(0, 32, 2) / 32
        dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[r.integers(4)]
        pts = [(x, y)]
        for _ in range(r.integers(2, 6)):
            k = r.integers(2, 9) / 32
            x, y = x + dx * k, y + dy * k
            pts.append((x, y))
            if dx:
                dx, dy = 0, (1 if r.random() < 0.5 else -1)
            else:
                dx, dy = (1 if r.random() < 0.5 else -1), 0
        paths.append(pts)

    def go(d_, s, ox, oy):
        for pts in paths:
            q = [(p[0] * s + ox, p[1] * s + oy) for p in pts]
            d_.line(q, fill=255, width=int(s * 0.0065), joint="curve")
            for p in (q[0], q[-1]):
                k = s * 0.0125
                d_.ellipse([p[0] - k, p[1] - k, p[0] + k, p[1] + k], fill=255)
    return wrap_draw(go)


tr = traces()
put(0.90 + 0.02 * fine + 0.03 * big, tr * 1.4 + fine * 0.05, 3.0, 0.55 + 0.3 * tr, None, tr * 0.80)

# 11 BUBBLE wrap: staggered domes
gx, gy = xx * 12, yy * 14
ox = np.where(np.floor(gy) % 2 == 0, 0.0, 0.5)
bx, by = (gx + ox) % 1 - 0.5, gy % 1 - 0.5
rr = np.hypot(bx, by * 12 / 14 * 1.16)
dome = np.sqrt(np.clip(1 - (rr / 0.43) ** 2, 0, 1))
put(0.80 + 0.16 * dome, dome * 7, 1.6, 0.95, 0.72 + 0.28 * (dome > 0), np.clip((dome - 0.86) * 2.2, 0, 1) * 0.3)

# 12 NEWS
n = T.news()
col = np.ones((S, S, 3), np.float32) * (0.95 + 0.02 * fine + 0.03 * big)[..., None]
col = col * (1 - n[..., None] * 0.66 * (1 - np.array([0.23, 0.25, 0.32], np.float32)))
put(col, fine * 0.08 + mid * 0.3, 0.8, 0.08)

# 13 STRIPE: hazard paint, worn
worn = np.clip(0.95 + 0.4 * noise(S, 10, 80, 61, 0.4) - 0.6 * speck, 0, 1)
stripe = np.clip((np.abs(((xx + yy) * 4) % 1 - 0.5) - 0.25) * S / 4 * 0.7 + 0.5, 0, 1)
put(a, ridge * 0.5 + fine * 0.1, 3.0, 0.2, None, stripe * worn * 0.92)

# 14 TAPE: glossy brown packing tape with trapped air
wr = noise(S, 3, 30, 71, 0.7)
band_ = gaussian_filter(np.random.default_rng(73).normal(size=(S, S)), (30, 1.2), mode="wrap")
band_ = (band_ - band_.mean()) / band_.std()
put(0.92 + 0.03 * wr + 0.03 * band_, wr * 0.8 + band_ * 0.10, 1.4, 0.72 + 0.10 * wr)

# 15 CORK
ck = noise(S, 6, 60, 81, 0.3)
pit = np.clip(noise(S, 10, 60, 82) - 1.25, 0, 1)
put(0.82 + 0.09 * ck - 0.45 * pit, ck * 0.8 - pit * 3, 2.2, 0.03, 1 - 0.6 * pit)


def sheet(layers):
    out = np.zeros((S * 4, S * 4, 4), np.float32)
    for i, l in enumerate(layers):
        out[(i // 4) * S:(i // 4 + 1) * S, (i % 4) * S:(i % 4 + 1) * S] = l
    return out


A, D = sheet(albedo), sheet(detail)
Image.fromarray((A * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "mat_a.webp"), quality=90, method=4, exact=True)
Image.fromarray((D * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "mat_d.webp"), quality=92, method=4, exact=True)
if len(sys.argv) > 1:
    n = np.dstack([D[..., 0] * 2 - 1, D[..., 1] * 2 - 1])
    z = np.sqrt(np.clip(1 - (n ** 2).sum(2), 0, 1))
    l = np.clip(-0.5 * n[..., 0] + 0.6 * n[..., 1] + 0.62 * z, 0, 1)
    spec = np.clip(-0.30 * n[..., 0] + 0.36 * n[..., 1] + 0.88 * z, 0, 1) ** 40 * D[..., 2]
    tint = np.ones((4, 4, 3)) * np.array([0.80, 0.60, 0.40])
    for i, c_ in {2: (.95, .93, .88), 3: (.78, .55, .34), 4: (.22, .33, .52), 5: (1, 1, 1), 6: (.2, .6, .7), 7: (.75, .78, .82), 8: (.85, .85, .9), 9: (.9, .25, .2), 10: (.05, .35, .28), 11: (.7, .85, .9), 12: (1, 1, 1), 13: (.95, .7, .1)}.items():
        tint[i // 4, i % 4] = c_
    tt = np.repeat(np.repeat(tint, S, 0), S, 1)
    rgb = A[..., :3] * tt * (1 - A[..., 3:]) + A[..., 3:]
    rgb = rgb * (0.30 + 1.05 * l[..., None]) * D[..., 3:] + spec[..., None] * 0.6
    Image.fromarray((np.clip(rgb, 0, 1) ** 0.9 * 255).astype(np.uint8)).resize((1400, 1400), Image.LANCZOS).save(sys.argv[1])
print({f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in ("mat_a.webp", "mat_d.webp")}, "KB")
