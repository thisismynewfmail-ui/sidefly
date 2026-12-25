"""Which parts of a fleet are inside out or open towards the audience? Godot does not draw faces that look away, so one sees through them.

    blender -b --factory-startup -P tools/open_faces.py -- <set, e.g. boxtown_v> [least pixels, 500] [rig=angle ...]

Puts every rig together at rest, looks at it from the front and from the two edges of the screen (33 degrees), ten degrees from above, and
from below as well if it flies, and counts the pixels (90 per metre) where the nearest face looks the other way. Needs no renderer.
Windows one can look through on both sides are on the list too, and may stay. With rig=angle it writes pictures of those rigs to
art/out instead, with everything open in pink.
"""
import importlib
import os
import sys

import numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
sys.dont_write_bytecode = True
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "art"))
from kit import *                                                                                          # noqa: E402,F403
mod = importlib.import_module(args[0])
least = int(args[1]) if len(args) > 1 else 500
reset()
fns = {q[0]: q[1] for q in mod.PROPS}
both = set(getattr(mod, "TWO_SIDED", ()))
cache = {}


def tris(name):
    if name not in cache:
        ob, gl = fns[name]().build(name)
        me = ob.data
        me.calc_loop_triangles()
        v = np.array([tuple(q.co) for q in me.vertices], dtype=np.float64)
        cache[name] = v[np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=int)]
    return cache[name]


SHOW, COL = None, None
only = dict(q.split("=") for q in args[2:])                             # rig=angle ... : only these, and pictures of them


def look(P, ends, names, yaw, pitch, ppm=90.0):
    a, b = math.radians(yaw), math.radians(pitch)
    M = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    q = P @ M.T
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    away = n[:, 1] > 1e-3 * (np.linalg.norm(n, axis=1) + 1e-12)
    X, Z, Y = (q[..., 0] - q[..., 0].min()) * ppm, (q[..., 2].max() - q[..., 2]) * ppm, q[..., 1]
    W, H = int(X.max()) + 2, int(Z.max()) + 2
    depth, idx = np.full((H, W), 1e9), np.full((H, W), -1)
    for i in range(len(P)):
        x, z, e = X[i], Z[i], Y[i]
        det = (z[1] - z[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (z[0] - z[2])
        if abs(det) < 1e-9:
            continue
        lx, hx, ly, hy = int(x.min()), int(x.max()) + 1, int(z.min()), int(z.max()) + 1
        gx, gz = np.meshgrid(np.arange(lx, hx + 1) + 0.5, np.arange(ly, hy + 1) + 0.5)
        u = ((z[1] - z[2]) * (gx - x[2]) + (x[2] - x[1]) * (gz - z[2])) / det
        v = ((z[2] - z[0]) * (gx - x[2]) + (x[0] - x[2]) * (gz - z[2])) / det
        w = 1 - u - v
        s = depth[ly:hy + 1, lx:hx + 1]
        D = (u * e[0] + v * e[1] + w * e[2])[:s.shape[0], :s.shape[1]]
        t = ((u >= 0) & (v >= 0) & (w >= 0))[:s.shape[0], :s.shape[1]] & (D < s)
        s[t] = D[t]
        idx[ly:hy + 1, lx:hx + 1][t] = i
    if SHOW:                                                          # a picture of it: what is open is pink
        nn = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
        g = np.clip(nn @ np.array([-0.45, -0.75, 0.55]), 0, 1) * 0.6 + 0.3
        im = np.zeros((H, W, 3)); im[:] = (0.42, 0.39, 0.58)
        ok = idx >= 0
        im[ok] = g[idx[ok]][:, None] * COL[idx[ok]]
        im[ok & away[idx]] = (1.0, 0.0, 1.0)
        flat = np.concatenate([np.clip(im, 0, 1), np.ones((H, W, 1))], axis=2)[::-1].astype(np.float32)
        pic = bpy.data.images.new("open", W, H)
        pic.pixels.foreach_set(flat.ravel())
        pic.filepath_raw, pic.file_format = SHOW, "PNG"
        pic.save()
    bad = idx[(idx >= 0)]
    bad = bad[away[bad]]
    out = {}
    for i, k in zip(*np.unique(bad, return_counts=True)):
        j = int(np.searchsorted(ends, i, side="right"))
        if names[j] in both:
            continue
        o = out.setdefault(names[j], [0, 0, None])
        o[0] += int(k)
        if k > o[1]:
            o[1], o[2] = int(k), tuple(round(float(c), 2) for c in (P[i].mean(0) - AT[j]))
    return out


for rig, d in mod.RIGS.items():
    if only and rig not in only:
        continue
    parts, names, AT = [], [], []

    def put(name, at):
        parts.append(tris(name) + np.array(at)); names.append(name); AT.append(np.array(at))
    put(d["body"], (0, 0, 0))
    ws = d.get("wheels") or ""
    ws = ws if isinstance(ws, (list, tuple)) else [ws] * len(d["axles"])
    for (x, r), w in zip(d["axles"], ws):
        for y in d.get("track", (0,)) if w else ():
            put(w, (x, y, r))
    for q in d.get("parts", []):
        o = q[3] if len(q) > 3 else {}
        if q[2] in ("rod", "coil"):
            x, r = d["axles"][o.get("axle", 0)]
            put(q[0], (x, q[1][1], r))
        else:
            put(q[0], q[1])
    P, ends = np.concatenate(parts), np.cumsum([len(a) for a in parts])
    if only:
        COL = np.repeat((0.35 + 0.6 * np.random.default_rng(3).random((len(names), 3))), [len(a) for a in parts], axis=0)
        COL[:len(parts[0])] = (0.95, 0.90, 0.78)
        SHOW = os.path.abspath(os.path.join(ROOT, "art", "out", "open_%s_%s.png" % (args[0], rig)))
        look(P, ends, names, float(only[rig]), 10)
        continue
    worst = {}
    for yaw, pitch in ((0, 10), (33, 10), (-33, 10)) + (((0, -18),) if d.get("floats") else ()):
        for nm, (k, _, at) in look(P, ends, names, yaw, pitch).items():
            if k > worst.get(nm, (0,))[0]:
                worst[nm] = (k, yaw, pitch, at)
    for nm, (k, yaw, pitch, at) in sorted(worst.items(), key=lambda q: -q[1][0]):
        if k >= least:
            print("OPEN %-12s %-14s %6d px at %d/%d degrees, most of it at %s of the part" % (rig, nm, k, yaw, pitch, at), flush=True)
print("LOOKED AT", len(mod.RIGS), "rigs of", args[0])
