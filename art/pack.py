"""Light-atlas packing: find UV islands, stand them on shelves, search for the largest scale that fits."""
import numpy as np


def islands(me, uv, use):
    """Group polygons that share a UV edge. Returns lists of polygon indices."""
    parent = list(range(len(me.polygons)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    seen = {}
    for p in me.polygons:
        if not use[p.index]:
            continue
        n = p.loop_total
        for i in range(n):
            la, lb = p.loop_start + i, p.loop_start + (i + 1) % n
            va, vb = me.loops[la].vertex_index, me.loops[lb].vertex_index
            ka = (va, round(float(uv[la][0]), 5), round(float(uv[la][1]), 5))
            kb = (vb, round(float(uv[lb][0]), 5), round(float(uv[lb][1]), 5))
            key = (ka, kb) if ka < kb else (kb, ka)
            if key in seen:
                a, b = find(seen[key]), find(p.index)
                if a != b:
                    parent[a] = b
            else:
                seen[key] = p.index
    groups = {}
    for p in me.polygons:
        if use[p.index]:
            groups.setdefault(find(p.index), []).append(p.index)
    return list(groups.values())


def shelf(sizes, order, scale, pad):
    """Place rectangles row by row. Returns positions or None when the square is full."""
    x = y = row = pad
    pos = {}
    row = 0.0
    for i in order:
        w, h = sizes[i][0] * scale + pad, sizes[i][1] * scale + pad
        if x + w > 1.0:
            x = pad
            y += row
            row = 0.0
        if x + w > 1.0 or y + h > 1.0:
            return None
        pos[i] = (x, y)
        x += w
        row = max(row, h)
    return pos


def pack(rects, pad):
    """rects: [(w, h)] in any unit, already with w >= h or not. Returns scale, positions, turned flags."""
    turned = [h > w for w, h in rects]
    sizes = [(h, w) if t else (w, h) for (w, h), t in zip(rects, turned)]
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i][1])
    area = sum(w * h for w, h in sizes)
    lo, hi = 0.0, 1.0 / max(area, 1e-9) ** 0.5
    best = None
    for _ in range(26):
        mid = (lo + hi) / 2
        pos = shelf(sizes, order, mid, pad)
        if pos:
            best, lo = (mid, pos), mid
        else:
            hi = mid
    if best is None:
        raise RuntimeError("atlas too small for %d islands" % len(rects))
    return best[0], best[1], turned


def atlas(meshes, uvs, uses, density, pad, thin=0.0):
    """Lay every island of every mesh into one unit square. uvs are arrays (loops, 2), edited in place.

    density: how much room a metre gets, one number per mesh or an array with one per face.

    thin: smallest width of an island in the finished atlas; slivers are stretched to it so they catch some light."""
    items = []
    rects = []
    for m, me in enumerate(meshes):
        uv, use = uvs[m], uses[m]
        isl = islands(me, uv, use)
        for polys in isl:
            a3 = a2 = 0.0
            idx = []
            for i in polys:
                p = me.polygons[i]
                r = np.arange(p.loop_start, p.loop_start + p.loop_total)
                q = uv[r]
                a2 += abs(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1))) / 2
                a3 += p.area
                idx.append(r)
            idx = np.concatenate(idx)
            dm = density[m]
            if isinstance(dm, np.ndarray):
                dm = float(sum(dm[i] * me.polygons[i].area for i in polys) / max(a3, 1e-12))
            k = (a3 / max(a2, 1e-12)) ** 0.5 * dm
            q = uv[idx] * k
            q = _tight(q)
            lo = q.min(0)
            uv[idx] = q - lo
            ext = q.max(0) - lo
            items.append((m, idx))
            rects.append((max(float(ext[0]), 1e-6), max(float(ext[1]), 1e-6)))
    base = list(rects)
    scale, pos, turned = pack(rects, pad)
    for _ in range(2 if thin else 0):
        fat = [(max(w, thin / scale), max(h, thin / scale)) for w, h in base]
        for i, (m, idx) in enumerate(items):
            uvs[m][idx] *= np.array([fat[i][0] / max(rects[i][0], 1e-9), fat[i][1] / max(rects[i][1], 1e-9)])
        rects = fat
        scale, pos, turned = pack(rects, pad)
    for i, (m, idx) in enumerate(items):
        q = uvs[m][idx] * scale
        if turned[i]:
            q = np.stack([q[:, 1], rects[i][0] * scale - q[:, 0]], 1)
        uvs[m][idx] = q + np.array(pos[i])
    return len(items), scale


def _tight(q):
    """Turn an island to its smallest bounding box."""
    best = None
    for a in np.linspace(0, np.pi / 2, 19)[:-1]:
        c, s = np.cos(a), np.sin(a)
        r = np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1)
        e = r.max(0) - r.min(0)
        if best is None or e[0] * e[1] < best[0] - 1e-12:
            best = (e[0] * e[1], r)
    return best[1]
