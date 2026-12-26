"""The Crumple: a sheet of paper that somebody crumples up, worked out as what it is.   python3 art/night_crumple.py [preview.png]

A letter is a net of 21 x 29 points that keep their distances, because paper does not stretch. A shrinking ball around it does the
crumpling. From that and from two poses drawn by formula come the five shapes the game moves between (shaders/night/crumple.gdshader):

    0 ball   1 half open   2 beast: on its four corners, back arched   3 spread: how it leaps   4 letter: flat, as it lies there in the end

game/assets/night/crumple.json          the net: points across and down, size, radius of the ball, and the five shapes: 609 points x 3 each, in millimetres
                                        (x right, y up, z towards you)
game/assets/night/crumple_folds.webp    the fine folds
"""
import json
import math
import os
import sys

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "game", "assets", "night")
NX, NY = 21, 29
W, H = 2.2, 3.08                                   # metres: a letter as large as a door
R_BALL = 0.62
rng = np.random.default_rng(12)

s, t = np.meshgrid(np.linspace(-1, 1, NX), np.linspace(-1, 1, NY))
S, T = s.ravel(), t.ravel()                        # t = -1 is the lower edge
idx = np.arange(NX * NY).reshape(NY, NX)


def pairs(a, b):
    return np.stack([a.ravel(), b.ravel()], 1)


def groups():
    """Distances to keep, in sets that do not share points, so that each can be settled at once."""
    out = []
    for step, k in ((1, 1.0), (2, 0.10)):                       # neighbours; and one farther, which is the stiffness of paper
        for ax in (0, 1):
            a = idx[:, :-step] if ax else idx[:-step]
            b = idx[:, step:] if ax else idx[step:]
            pos = np.arange(a.shape[1]) if ax else np.arange(a.shape[0])
            for r in range(2 * step):
                m = (pos % (2 * step)) == r
                if m.any():
                    out.append((pairs(a[:, m] if ax else a[m], b[:, m] if ax else b[m]), k))
    for a, b in ((idx[:-1, :-1], idx[1:, 1:]), (idx[:-1, 1:], idx[1:, :-1])):
        for r in range(2):
            out.append((pairs(a[r::2], b[r::2]), 0.8))
    return out


flat = np.stack([S * W / 2, T * H / 2, np.zeros_like(S)], 1)


def crumple():
    x = flat.copy()
    # nobody crumples evenly: a few folds to begin with
    x[:, 2] += 0.10 * np.sin(3.1 * S + 1.7 * T) + 0.08 * np.sin(5.3 * T - 2.2 * S) + rng.normal(0, 0.02, len(S))
    v = np.zeros_like(x)
    G = [(p, k, np.linalg.norm(flat[p[:, 0]] - flat[p[:, 1]], axis=1)) for p, k in groups()]
    grid = np.stack([np.repeat(np.arange(NY), NX), np.tile(np.arange(NX), NY)], 1)
    kept = {}
    n = 620
    for i in range(n):
        u = i / (n - 1)
        R = 1.95 + (R_BALL - 1.95) * min(1.0, u * 1.12) ** 0.8
        v *= 0.86
        v += rng.normal(0, 0.010, x.shape) * (1 - u)
        q = x + v
        for it in range(26):
            for p, k, l0 in G:
                d = q[p[:, 1]] - q[p[:, 0]]
                l = np.linalg.norm(d, axis=1)
                f = (k * 0.5 * (l - l0) / np.maximum(l, 1e-6))[:, None] * d
                if k < 0.5:                                            # a crease stays a crease: paper gives way once it is bent hard
                    f *= np.clip(1.6 - 2.4 * (l0 - l)[:, None] / l0[:, None], 0.12, 1.0)
                q[p[:, 0]] += f
                q[p[:, 1]] -= f
            if it % 5 == 0:                                            # layers do not go through each other
                pr = cKDTree(q).query_pairs(0.085, output_type="ndarray")
                if len(pr):
                    far = np.abs(grid[pr[:, 0]] - grid[pr[:, 1]]).max(1) > 1
                    pr = pr[far]
                    d = q[pr[:, 1]] - q[pr[:, 0]]
                    l = np.linalg.norm(d, axis=1)
                    f = ((l - 0.085) / np.maximum(l, 1e-6) * 0.35)[:, None] * d
                    np.add.at(q, pr[:, 0], f)
                    np.add.at(q, pr[:, 1], -f)
            r = np.linalg.norm(q, axis=1)
            out = r > R
            q[out] *= (R / r[out])[:, None]
        v = q - x
        x = q
        for name, rr in (("half", 1.02),):
            if name not in kept and R <= rr:
                kept[name] = x.copy()
    kept["ball"] = x.copy()
    return kept


def creases(k, seed, s_=None, t_=None):
    """Folds that stay in a sheet that was crumpled once: flat facets with sharp edges between k bends."""
    r = np.random.default_rng(seed)
    s_, t_ = (S, T) if s_ is None else (s_, t_)
    p = r.uniform(-1.05, 1.05, (k, 2))
    p = np.concatenate([p, [(-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2), (0, -1.2), (0, 1.2), (-1.2, 0), (1.2, 0)]])
    n = LinearNDInterpolator(p * (W / 2, H / 2), r.normal(size=len(p)))(np.stack([s_ * W / 2, t_ * H / 2], -1))
    return (n - n.mean()) / n.std()


def beast(half):
    """Back arched, the four corners on the ground, head low in front (t = +1 is in front, towards +z)."""
    c = (np.abs(S) * np.abs(T)) ** 1.9
    x = S * 0.80 * (1 + 0.55 * c) - 0.12 * np.sign(S) * (1 - c) * np.abs(S) ** 3
    z = T * 0.96 * (1 + 0.40 * c)
    y = 1.12 - 1.12 * c ** 0.75 - 0.24 * (S * S) * (1 - c) + 0.10 * np.cos(T * 2.4) - 0.30 * np.clip(T, 0, 1) ** 3 * (1 - np.abs(S)) - 0.10 * np.clip(-T, 0, 1) ** 2
    y += (creases(46, 5) * 0.062 + creases(120, 15) * 0.026) * (1 - c)
    x += creases(40, 6) * 0.045 * (1 - c)
    z += creases(40, 7) * 0.045 * (1 - c)
    return np.stack([x, np.maximum(y, 0.0), z], 1)


def spread():
    """In the air: all paper spread, corners reaching forward (+z), belly first."""
    n = creases(44, 9) + 0.5 * creases(110, 19)
    k = S * S * 0.55 + T * T * 0.75
    return np.stack([S * W / 2 * (1 - 0.10 * T * T), T * H / 2 * (1 - 0.14 * S * S), 0.62 * k - 0.42 + n * 0.055], 1)


def letter():
    """As it lies there: flat again, but one can see what it has been through. Up is +z of the sheet, so it is read from above."""
    n = creases(60, 3) + 0.5 * creases(130, 13)
    return np.stack([S * W / 2, T * H / 2, 0.055 + n * 0.024 + 0.12 * np.abs(S * T) ** 3], 1)


k = crumple()
ball = k["ball"] - k["ball"].mean(0)
half = k["half"] - k["half"].mean(0)
r = np.linalg.norm(ball, axis=1)
print("ball: radius %.2f, middle of the layers at %.2f, longest edge %.3f of %.3f" % (r.max(), r.mean(), max(np.linalg.norm(ball[p[:, 0]] - ball[p[:, 1]], axis=1).max() for p, q in groups()[:4]), H / (NY - 1)))
shapes = np.stack([ball, half, beast(half), spread(), letter()]).astype(np.float32)
os.makedirs(OUT, exist_ok=True)
json.dump({"nx": NX, "ny": NY, "w": W, "h": H, "ball": R_BALL, "shapes": [np.round(q * 1000).astype(int).ravel().tolist() for q in shapes]}, open(os.path.join(OUT, "crumple.json"), "w"), separators=(",", ":"))
print(shapes.shape, os.path.getsize(os.path.join(OUT, "crumple.json")) // 1024, "kB")
# the fine folds nobody can model: a picture of what a sheet looks like that was a ball once. rg which way it leans, b worn ridges, a dirt in the valleys
from PIL import Image                                                                   # noqa: E402
from scipy.ndimage import gaussian_filter                                               # noqa: E402

PX, PY = 512, 716
u_, v_ = np.meshgrid((np.arange(PX) + 0.5) / PX * 2 - 1, 1 - (np.arange(PY) + 0.5) / PY * 2)
hgt = sum(creases(n_, 100 + n_, u_, v_) * a_ for n_, a_ in ((50, 1.0), (170, 0.42), (520, 0.17), (1500, 0.06)))
hgt = gaussian_filter(hgt, 0.7)
gx, gy = np.gradient(hgt, axis=1) * PX / W, -np.gradient(hgt, axis=0) * PY / H
k_ = 0.055
nn = np.stack([-gx * k_, -gy * k_, np.ones_like(gx)], 2)
nn /= np.linalg.norm(nn, axis=2, keepdims=True)
bend = gaussian_filter(hgt, 1.2) - gaussian_filter(hgt, 5.0)
bend /= bend.std()
tex = np.stack([nn[..., 0] * 0.5 + 0.5, nn[..., 1] * 0.5 + 0.5, np.clip(bend * 0.30, 0, 1), np.clip(1.0 + np.minimum(bend, 0) * 0.16, 0.06, 1)], 2)
Image.fromarray((tex * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "crumple_folds.webp"), quality=90, method=6, exact=True)
print("folds", os.path.getsize(os.path.join(OUT, "crumple_folds.webp")) // 1024, "kB")
if len(sys.argv) > 1:                              # a look, without any help: triangles painted from back to front
    from PIL import ImageDraw
    tri = np.concatenate([np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel()], 1), np.stack([idx[:-1, :-1].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)])
    im = Image.new("RGB", (2000, 860), "#2b2a52")
    d = ImageDraw.Draw(im)
    for i, q in enumerate(shapes):
        P = q if i < 4 else q[:, [0, 2, 1]] * (1, 1, -1)
        for row, turn in enumerate((0.55, 2.5)):
            c, k_ = math.cos(turn), math.sin(turn)
            V = np.stack([P[:, 0] * c + P[:, 2] * k_, P[:, 1], -P[:, 0] * k_ + P[:, 2] * c], 1)
            e = 0.38
            V = np.stack([V[:, 0], V[:, 1] * math.cos(e) - V[:, 2] * math.sin(e), V[:, 1] * math.sin(e) + V[:, 2] * math.cos(e)], 1)
            f = V[tri]
            n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
            n *= np.sign(n[:, 2:])
            l = np.clip(n @ np.array([-0.45, 0.6, 0.66]), 0, 1) * 0.85 + 0.15
            for j in np.argsort(f[:, :, 2].mean(1)):
                b = l[j]
                d.polygon([(200 + 400 * i + a[0] * 125, 215 + 430 * row - a[1] * 125) for a in f[j]], fill=(int(255 * b), int(248 * b), int(228 * b)))
    im.save(sys.argv[1])
