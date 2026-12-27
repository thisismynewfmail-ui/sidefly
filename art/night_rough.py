"""The plan in plain cardboard: every solid as a box, a board or a flight of steps. What a place looks like before anybody has dressed it."""
from night import *

TONES = {"wood": ("#c99a5e", WOOD), "tin": ("#8f98ab", TIN), "cloth": ("#c9a36b", DENIM), "plastic": ("#d9584a", PLASTIC), "card": (KRAFT, CARD)}


def slab_box(p, x0, x1, y0, y1, z0, z1, color, mat=CARD, tile=5.0, top=True, sides=True):
    """All sides of a big box, laid out in boards."""
    c = p.rng
    if sides:
        for a, b, l in (((x0, y0), (x1, y0), x1 - x0), ((x1, y0), (x1, y1), y1 - y0), ((x1, y1), (x0, y1), x1 - x0), ((x0, y1), (x0, y0), y1 - y0)):
            n = max(1, round(l / tile))
            for i in range(n):
                w = l / n
                p.sheet(rect(w - 0.03, z1 - z0, w * (i + 0.5)), shade(color, 1 + c.uniform(-0.07, 0.07)), t=0.12, mat=mat, bevel=0.03)
                p.stand(*a, *b, z0)
    if top:
        ground(p, x0, x1, y0, y1, z1, shade(color, 1.05), mat, tile)
    return p


def rough(set_):
    pl, areas = plan.SETS[set_]
    r = random.Random(4)
    for id, q in pl.solids.items():
        if id.split(".")[0] not in areas or q["kind"] == "film":
            continue
        p = Round(r.randint(1, 9999))
        (x, y, z), (w, d, h) = q["at"], q["size"]
        x0, x1, y0, y1, z0, z1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2, z - h / 2, z + h / 2
        col, mat = TONES.get(q["kind"], TONES["card"])
        if q.get("up"):
            steps(p, id, color=KRAFT)
        elif q.get("round"):
            if w > 12:
                n = 9
                for i in range(n):
                    a = w * (i + 0.5) / n - w / 2
                    l = 2 * math.sqrt(max((w / 2) ** 2 - a * a, 1))
                    planks(p, x - l / 2, x + l / 2, y + a - w / n / 2, y + a + w / n / 2, z1)
            else:
                p.tube(w / 2, h, col, 18, mat=mat).move(x, y, z0)
        elif h <= 1.02 and w * d > 14 and not q["yaw"]:
            if mat == WOOD:
                planks(p, x0, x1, y0, y1, z1)
            else:
                ground(p, x0, x1, y0, y1, z1, "#6f6a86" if "road" in id or "floor" in id else "#a99a8c", CARD)
            if z0 > 1.0:
                p.slab(w, d, h, KRAFT, layers=1).move(x, y0, z0 - 0.13)
        elif w * d * h < 60 and "wall" not in id:
            parcel(p, x, y, z0, w, d, h, shade(KRAFT, r.uniform(0.85, 1.12)), q["yaw"], labels=(("s", "this_way_up", 0.3, 0.2, min(h, w) * 0.4), ("e", "fragile", 0, 0.3, min(h, d) * 0.22)))
        elif q["yaw"]:
            p.box(w, d, h, shade(KRAFT, r.uniform(0.85, 1.1))).turn(q["yaw"], "Z").move(x, y, z0)
        else:
            slab_box(p, x0, x1, y0, y1, z0, z1, (KRAFT, "#2f9aa0", "#e4c48e", "#c9745a")[r.randint(0, 3)] if "wall" in id or "front" in id else col, CARD if "wall" in id else mat, top=z1 < 13)
        if "wall" in id and h > 6 and max(w, d) > 5 and not q["yaw"]:
            c = (PINK, CYAN, AMBER)[r.randint(0, 2)]
            zz = min(z0 + 5.2, z1 - 1)
            for a, b in (((x0 + 1, y0 - 0.25), (x1 - 1, y0 - 0.25)), ((x1 + 0.25, y0 + 1), (x1 + 0.25, y1 - 1)), ((x1 - 1, y1 + 0.25), (x0 + 1, y1 + 0.25)), ((x0 - 0.25, y1 - 1), (x0 - 0.25, y0 + 1))):
                if (Vector(a) - Vector(b)).length > 3:
                    p.neon([(*a, zz), (*b, zz)], c, r=0.1, glow=6)
        yield p
