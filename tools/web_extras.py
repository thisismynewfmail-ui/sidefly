"""What the page around the game needs: pictures, a small font, the songs, and the sizes of everything for the way to the Moon."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from fontTools import subset
from PIL import Image

root, out = sys.argv[1], sys.argv[2]
ui = os.path.join(root, "game", "assets", "ui")
LEAD = 0.25
RATE = 48000

for n in ("flap_l", "flap_r"):
    Image.open(f"{ui}/{n}.webp").convert("RGB").save(f"{out}/{n}.webp", quality=82, method=6)
Image.open(f"{ui}/plane_letter.webp").save(f"{out}/plane.webp", quality=90, method=6)
Image.open(f"{ui}/moon.webp").save(f"{out}/moon.webp", quality=88, method=6)
Image.open(f"{ui}/icon.png").resize((128, 128), Image.LANCZOS).save(f"{out}/icon.png", optimize=True)
if os.path.exists(f"{out}/index.png"):                                        # the engine's own start picture, never shown
    os.remove(f"{out}/index.png")
o = subset.Options()
o.flavor = "woff2"
f = subset.load_font(f"{root}/game/assets/fonts/GochiHand-Regular.ttf", o)
s = subset.Subsetter(o)
s.populate(text="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,!?'%")
s.subset(f)
subset.save_font(f, f"{out}/hand.woff2", o)

# The songs, each with a little of its end in front and a little of its start behind: whatever delay a codec adds, the window
# of exactly one round that the page loops over sits inside a periodic signal, so the seam cannot be heard.
tempo = {k: (v + [4])[:3] for k, v in json.load(open(f"{root}/game/assets/audio/tempo.json")).items()}        # beats a minute, bars, beats in a bar


def song(job):
    name, layer = job
    src = f"{root}/game/assets/audio/music/{name}_{layer}.ogg"
    master = f"{root}/audio/out/{name}_{layer}.wav"
    if os.path.exists(master):
        src = master
    bpm, bars, beats = tempo[name]
    n = round(bars * beats * 60 / bpm * RATE)
    lead = round(LEAD * RATE)
    tail = lead * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-"], check=True, stdout=subprocess.PIPE).stdout
    import numpy as np
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)
    if abs(len(a) - n) > RATE // 100:
        raise SystemExit(f"{name}_{layer}: {len(a)} samples instead of {n}")
    a = np.resize(a[:n], (n, 2)) if len(a) >= n else np.concatenate([a, a[: n - len(a)]])
    a = np.concatenate([a[-lead:], a, a[:tail]])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-i", "-", "-c:a", "libopus", "-b:a", "64k" if layer == "base" else "48k", "-vbr", "on",
                    "-application", "audio", "-fflags", "+bitexact", "-flags:a", "+bitexact",             # the same music gives the same file
                    f"{out}/music/{name}_{layer}.webm"], input=a.astype(np.float32).tobytes(), check=True)


with ThreadPoolExecutor(4) as ex:
    list(ex.map(song, [(n, l) for n in tempo for l in ("base", "drive", "sky")]))

sizes = {}
for n in ["index.wasm.gz", "index.pck"] + sorted("parcels/" + p for p in os.listdir(f"{out}/parcels")):
    sizes[n] = os.path.getsize(f"{out}/{n}")
page = open(f"{out}/index.html").read()
for mark, value in (("{/*SIZES*/}", sizes), ("{/*TEMPO*/}", tempo)):
    assert mark in page, mark
    page = page.replace(mark, json.dumps(value))
open(f"{out}/index.html", "w").write(page)
total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
print("first load %.1f MB, everything %.1f MB" % ((sizes["index.wasm.gz"] + sizes["index.pck"]) / 1e6, total / 1e6))
