"""Paper itself: tileable fibre and 16 print patterns.   python3 tools/make_textures.py

art/patterns.webp   4 x 4 tiles for tools/make_papers.py. rgb = dark ink (multiplied), a = white ink (mixed in).
                One tile covers 1.28 m of paper.
fibre.webp      r fine fibre, g blotches, b crumple shading, a tearing noise. All centred on 0.5.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "tex")
S = 512
SS = 4
rng = np.random.default_rng(7)


def noise(size, lo, hi, seed, slope=0.0):
    """Tileable band-passed noise, zero mean, unit deviation."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.normal(size=(size, size)))
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(size) * size, np.fft.fftfreq(size) * size))
    band = np.exp(-(k / hi) ** 2) * (1 - np.exp(-(k / max(lo, 1e-3)) ** 2)) * np.power(np.maximum(k, 1), -slope)
    n = np.real(np.fft.ifft2(f * band))
    return (n - n.mean()) / n.std()


def wrap_draw(draw_fn, size=S, ss=SS, mode="L", bg=0):
    """Draw at ss times the size with wrap-around, then shrink. draw_fn(draw, scale, dx, dy)."""
    big = Image.new(mode, (size * ss, size * ss), bg)
    d = ImageDraw.Draw(big)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            draw_fn(d, size * ss, dx * size * ss, dy * size * ss)
    return np.asarray(big.resize((size, size), Image.LANCZOS)).astype(np.float32) / 255.0


# --- fibre --------------------------------------------------------------------------------------------------
def fibres(n, seed, lmin, lmax, width):
    r = np.random.default_rng(seed)
    strokes = []
    for _ in range(n):
        x, y, a, l = r.random(), r.random(), r.random() * np.pi * 2, r.uniform(lmin, lmax)
        bend = r.normal() * 1.6
        pts = [(x, y)]
        for i in range(6):
            a += bend / 6
            x += np.cos(a) * l / 6
            y += np.sin(a) * l / 6
            pts.append((x, y))
        strokes.append((pts, int(r.uniform(90, 255))))

    def go(d, s, dx, dy):
        for pts, v in strokes:
            q = [(p[0] * s + dx, p[1] * s + dy) for p in pts]
            if max(p[0] for p in q) < 0 or min(p[0] for p in q) > s or max(p[1] for p in q) < 0 or min(p[1] for p in q) > s:
                continue
            d.line(q, fill=v, width=width)
    return wrap_draw(go)


grain = 0.45 * noise(S, 60, 220, 1) + 0.35 * noise(S, 20, 90, 2)
light_f = fibres(900, 3, 0.02, 0.09, 3)
dark_f = fibres(700, 4, 0.02, 0.07, 3)
fine = np.clip(0.5 + 0.085 * grain + 0.20 * (light_f - light_f.mean()) - 0.20 * (dark_f - dark_f.mean()), 0, 1)
blotch = np.clip(0.5 + 0.16 * noise(S, 0, 7, 5, 0.8), 0, 1)


def crumple(seed, cells=26):
    """Facets of a sheet that was once crumpled and smoothed again."""
    r = np.random.default_rng(seed)
    pts = r.random((cells, 2))
    grad = r.normal(size=(cells, 2))
    yy, xx = np.mgrid[0:S, 0:S] / S
    best = np.full((S, S), 9.0)
    second = np.full((S, S), 9.0)
    idx = np.zeros((S, S), int)
    for i, (px, py) in enumerate(pts):
        dx = (xx - px + 0.5) % 1 - 0.5
        dy = (yy - py + 0.5) % 1 - 0.5
        d = np.hypot(dx, dy)
        nearer = d < best
        second = np.where(nearer, best, np.minimum(second, d))
        idx = np.where(nearer, i, idx)
        best = np.where(nearer, d, best)
    shade = (grad[idx] @ np.array([-0.6, -0.8]))
    crease = np.exp(-((second - best) / 0.006) ** 2)
    return gaussian_filter(shade, 1.2, mode="wrap") * 0.10 + crease * 0.16


crease = np.clip(0.5 + crumple(8), 0, 1)
tear = np.clip(0.5 + 0.17 * (noise(S, 4, 60, 9, 0.9)), 0, 1)
if __name__ == "__main__":
    Image.fromarray((np.stack([fine, blotch, crease, tear], 2) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "fibre.png"))

# --- patterns -------------------------------------------------------------------------------------------------
white = lambda: np.ones((S, S, 3), np.float32)
none = lambda: np.zeros((S, S), np.float32)
yy, xx = (np.mgrid[0:S, 0:S] + 0.5) / S


def ink(mask, col, base=None):
    """Dark ink of a given sRGB colour, printed where mask is 1."""
    c = np.array([int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
    b = white() if base is None else base
    return b * (1 - mask[..., None] * (1 - c))


def line(v, period, width):
    """Anti-aliased lines: v in 0..1, period as a fraction, width in pixels."""
    d = np.abs((v / period + 0.5) % 1 - 0.5) * period * S
    return np.clip(width / 2 + 0.5 - d, 0, 1)


layers = []


def put(rgb, a=None):
    layers.append(np.dstack([np.clip(rgb, 0, 1), np.clip(none() if a is None else a, 0, 1)]))


put(white())                                                                                    # 0 plain
put(ink(line(yy, 1 / 8, 3.0) * 0.75, "#9cc3e6"))                                                # 1 ruled
put(ink(np.maximum(line(yy, 1 / 16, 2.0), line(xx, 1 / 16, 2.0)) * 0.6, "#a9cbe6"))             # 2 grid


def news(seed=11):
    r = np.random.default_rng(seed)
    im = Image.new("L", (S * SS, S * SS), 0)
    d = ImageDraw.Draw(im)
    s = S * SS
    cols = 4
    cw = s / cols
    for c in range(cols):
        y = r.uniform(0, 0.03) * s
        while y < s - 20:
            k = r.random()
            x0, x1 = c * cw + 14, (c + 1) * cw - 14
            if k < 0.16 and y < s * 0.85:                       # a headline
                for _ in range(2):
                    x = x0
                    while x < x1 - 30:
                        w = r.uniform(26, 80)
                        d.rectangle([x, y, min(x + w, x1), y + 30], fill=235)
                        x += w + 12
                    y += 42
                y += 8
            elif k < 0.24 and y < s * 0.72:                     # a halftone picture
                h = r.uniform(0.12, 0.18) * s
                for yy_ in np.arange(y, y + h, 12):
                    for xx_ in np.arange(x0, x1, 12):
                        u, v = (xx_ - x0) / (x1 - x0), (yy_ - y) / h
                        t = 0.5 + 0.35 * np.sin(u * 5 + seed) * np.cos(v * 4) - 0.25 * v
                        rad = 7 * np.sqrt(np.clip(t, 0.03, 1))
                        d.ellipse([xx_ - rad / 2 + 6, yy_ - rad / 2 + 6, xx_ + rad / 2 + 6, yy_ + rad / 2 + 6], fill=200)
                y += h + 14
            else:                                               # a paragraph
                for ln in range(int(r.integers(5, 12))):
                    if y > s - 14:
                        break
                    x = x0 + (18 if ln == 0 else 0)
                    end = x1 if r.random() < 0.8 else x1 - r.uniform(0, cw * 0.5)
                    while x < end:
                        w = r.uniform(8, 34)
                        d.rectangle([x, y, min(x + w, end), y + 7], fill=170)
                        x += w + 7
                    y += 16
                y += 12
        d.line([((c + 1) * cw, 0), ((c + 1) * cw, s)], fill=90, width=3)
    return np.asarray(im.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255


put(ink(news() * 0.62, "#3a3f52"))                                                              # 3 newsprint
n = 32
cx, cy = (xx * n) % 1 - 0.5, (yy * n) % 1 - 0.5
ox, oy = ((xx * n + 0.5) % 1) - 0.5, ((yy * n + 0.5) % 1) - 0.5
dots = np.maximum(np.clip((0.26 - np.hypot(cx, cy)) * S / n + 0.5, 0, 1), np.clip((0.26 - np.hypot(ox, oy)) * S / n + 0.5, 0, 1))
put(ink(dots * 0.32, "#33466b"))                                                                # 4 halftone
fl = np.cos(xx * 2 * np.pi * 24)
spk = np.clip(noise(S, 30, 160, 12) - 1.9, 0, 1)
put(white() * (0.955 + 0.045 * fl[..., None]) * (1 - 0.35 * spk[..., None]), np.clip(fl - 0.90, 0, 1) * 1.6)   # 5 corrugated
kf = fibres(420, 14, 0.02, 0.10, 5)
kl = fibres(260, 15, 0.02, 0.10, 4)
put(white() * (1 - 0.22 * kf[..., None]), kl * 0.16)                                            # 6 kraft


def seigaiha(n=8):
    m = np.zeros((S, S), np.float32)
    cell = 1 / n
    for row in range(-2, 2 * n + 4):              # paint from the back (top) to the front (bottom)
        cy_ = row * cell / 2
        off = 0.5 * cell if row % 2 else 0.0
        dx = (xx - off + cell / 2) % cell - cell / 2
        r_ = np.hypot(dx, yy - cy_) / (cell / 2)
        inside = (r_ <= 1.0) & (yy <= cy_)
        ring = np.zeros_like(m)
        for k in (0.97, 0.72, 0.47, 0.22):
            ring = np.maximum(ring, np.clip(1.7 - np.abs(r_ - k) * cell / 2 * S, 0, 1))
        m = np.where(inside, ring, m)
    return m


put(white(), seigaiha() * 0.62)                                                                 # 7 seigaiha (white ink)


def asanoha():
    def go(d, s, dx, dy):
        w, h = s / 4, s / 4 * 1.0
        for i in range(4):
            for j in range(4):
                x, y = dx + i * w + (w / 2 if j % 2 else 0), dy + j * h
                c = (x, y)
                p = [(x + np.cos(a) * w / 1.732, y + np.sin(a) * h / 1.5) for a in np.radians([30, 90, 150, 210, 270, 330])]
                q = [(x + np.cos(a) * w / 2 * 1.0, y + np.sin(a) * h / 1.732) for a in np.radians([0, 60, 120, 180, 240, 300])]
                for k in range(6):
                    d.line([c, p[k]], fill=255, width=6)
                    d.line([c, q[k]], fill=255, width=6)
                    d.line([q[k], p[k]], fill=255, width=6)
                    d.line([q[(k + 1) % 6], p[k]], fill=255, width=6)
    return wrap_draw(go)


put(white(), asanoha() * 0.55)                                                                  # 8 asanoha
major = np.maximum(line(xx, 1 / 4, 2.6), line(yy, 1 / 4, 2.6))
minor = np.maximum(line(xx, 1 / 20, 1.3), line(yy, 1 / 20, 1.3))
put(white(), np.maximum(major * 0.55, minor * 0.22))                                            # 9 blueprint grid


def stars():
    r = np.random.default_rng(21)
    pts = [(r.random(), r.random(), r.uniform(0.6, 2.2), r.uniform(0.35, 1)) for _ in range(150)]
    big = [(r.random(), r.random(), r.uniform(5, 9)) for _ in range(7)]

    def go(d, s, dx, dy):
        for x, y, rad, v in pts:
            q = rad * SS * 0.7
            d.ellipse([x * s + dx - q, y * s + dy - q, x * s + dx + q, y * s + dy + q], fill=int(255 * v))
        for x, y, rad in big:
            cx_, cy_ = x * s + dx, y * s + dy
            R = rad * SS
            d.polygon([(cx_ + np.cos(np.pi * k / 4) * (R if k % 2 == 0 else R * 0.18), cy_ + np.sin(np.pi * k / 4) * (R if k % 2 == 0 else R * 0.18)) for k in range(8)], fill=255)
    return wrap_draw(go)


put(white(), stars())                                                                           # 10 stars
wood = 0.5 + 0.5 * np.sin((yy * 14 + 0.35 * noise(S, 0, 5, 31, 0.6) + 0.5 * np.sin(xx * 2 * np.pi)) * 2 * np.pi)
streak = gaussian_filter(np.random.default_rng(5).normal(size=(S, S)), (0.8, 40), mode="wrap")
streak = (streak - streak.mean()) / streak.std()
put(white() * np.clip(0.93 - 0.10 * wood + 0.05 * streak, 0, 1)[..., None])                     # 11 wood
st = np.zeros((S, S), np.float32)
for b in range(3):
    for k in range(5):
        st = np.maximum(st, np.clip(1.6 - np.abs(yy * S - (40 + b * 170 + k * 16)), 0, 1))
put(ink(st * 0.8, "#4a4f5c"))                                                                   # 12 sheet music staves
ga = ((xx * 8) % 1 < 0.5).astype(np.float32)
gb = ((yy * 8) % 1 < 0.5).astype(np.float32)
put(white(), gaussian_filter((ga + gb) * 0.32, 0.7, mode="wrap"))                               # 13 gingham
wx, wy = (xx * 4) % 1, (yy * 4) % 1
win = ((wx > 0.24) & (wx < 0.76) & (wy > 0.22) & (wy < 0.80)).astype(np.float32)
put(ink(gaussian_filter(win, 0.6, mode="wrap") * 0.8, "#2a3350"))                               # 14 windows
d1 = line(xx + yy, 1 / 8, 26)
put(white(), d1 * 0.35)                                                                         # 15 tape / caution stripes

if __name__ == "__main__":
    import sys
    sheet = np.zeros((S * 4, S * 4, 4), np.float32)
    for i, l in enumerate(layers):
        sheet[(i // 4) * S:(i // 4 + 1) * S, (i % 4) * S:(i % 4 + 1) * S] = l
    Image.fromarray((sheet * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "..", "..", "..", "art", "patterns.webp"), quality=90, method=4, exact=True)
    prev = Image.fromarray(((sheet[..., :3] * np.array([0.86, 0.80, 0.70]) * (1 - sheet[..., 3:]) + sheet[..., 3:]) * 255).astype(np.uint8)).resize((1400, 1400), Image.LANCZOS)
    if len(sys.argv) > 1:
        f = np.stack([fine, blotch, crease, tear], 0)
        pv = Image.fromarray((np.hstack(list(f)) * 255).astype(np.uint8)).resize((1400, 350))
        im = Image.new("RGB", (1400, 1750))
        im.paste(prev, (0, 0))
        im.paste(pv.convert("RGB"), (0, 1400))
        im.save(sys.argv[1])
    print("layers", len(layers), [(f, os.path.getsize(os.path.join(OUT, f)) // 1024) for f in os.listdir(OUT)])
