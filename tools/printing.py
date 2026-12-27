"""The city's print shop, for borrowing: canvas, inks and every print of tools/make_decals.py. Used by tools/night_prints.py."""
import os
import runpy                                                # noqa: F401
import sys

import numpy as np
from PIL import Image

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "make_decals.py")).read()
_defs, _rest = _src.split("# =============================================================== shipping", 1)
_city = _rest.split("# =============================================================== pack", 1)[0]
_shop = {"__file__": os.path.join(_here, "make_decals.py"), "__name__": "make_decals"}
exec(compile(_defs, "make_decals.py", "exec"), _shop)
_down = _shop["down"]
_res = [1.0]
_shop["down"] = lambda im, size: _down(im, (max(1, round(size[0] * _res[0])), max(1, round(size[1] * _res[0]))))
globals().update({k: v for k, v in _shop.items() if not k.startswith("__")})
_want, _house, _city_done = [], {}, {}
OLD_RES = 1.35                                              # the city's prints were made for a look from across the street


def resize(a, k):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    return _down(im, (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))))


def take(*names):
    """Prints from the city's sheet."""
    if not _city_done:
        kept = os.path.join(_here, "..", "art", "out", "city_prints.npz")
        src = os.path.join(_here, "make_decals.py")
        if os.path.exists(kept) and os.path.getmtime(kept) > os.path.getmtime(src):      # drawn once, they stay drawn
            with np.load(kept) as z:
                _city_done.update({k: z[k].astype(np.float32) for k in z.files})
        else:
            mine, _shop["ALL"][:] = list(_shop["ALL"]), []
            _res[0] = OLD_RES
            exec(compile(_city, "make_decals.py", "exec"), _shop)
            _res[0] = 1.0
            _city_done.update(dict(_shop["ALL"]))
            _shop["ALL"][:] = mine
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            np.savez_compressed(kept, **{k: v.astype(np.float16) for k, v in _city_done.items()})
    for n in names:
        if n not in _city_done:
            sys.exit("the city has no print called %s. It has: %s" % (n, ", ".join(sorted(_city_done))))
        _want.append((n, _city_done[n]))


def house(*names):
    """Prints all the places of the night share (art/prints_house.py)."""
    import prints_house
    for n in names:
        if n not in _house:
            sys.exit("no house print called %s. There are: %s" % (n, ", ".join(sorted(_house))))
        _want.append((n, _run(n, *_house[n])))


def _run(name, fn, w, h, bg, round_, finish):
    before = len(_shop["ALL"])
    c = _shop["C"](w, h, bg, round_)
    fn(c)
    c.done(name, **finish)
    out = _shop["ALL"][before:]
    del _shop["ALL"][before:]
    return out[0][1]


def draw(name, w, h, bg=None, round_=0, **finish):
    """Decorator: a print of your own. finish: worn (stamp ink), sticker (white rim), scuff (rubbed off)."""
    def deco(fn):
        _want.append((name, _run(name, fn, w, h, bg, round_, finish)))
        return fn
    return deco


def draw_house(name, w, h, bg=None, round_=0, **finish):
    def deco(fn):
        _house[name] = (fn, w, h, bg, round_, finish)
        return fn
    return deco


def sheet():
    seen = {}
    for n, a in _want:
        seen[n] = a
    return list(seen.items())
