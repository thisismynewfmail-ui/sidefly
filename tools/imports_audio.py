"""Write import settings for the sound: the songs and the endless noises loop, everything else plays once.

Run it after audio/compose.py. Godot writes an .import file of its own as soon as it sees a new sound, with looping off, so
files that exist are corrected too: only their [params] change, the uid and the paths stay as Godot chose them.
"""
import glob
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "audio")
LOOPS = ("wind", "fire", "surf", "n_cr_roll", "n_cr_run", "n_in_scan", "n_in_alarm", "n_slide", "n_belt", "n_letters", "n_dock", "n_hall", "n_city", "n_low")
HEAD = '''[remap]

importer="oggvorbisstr"
type="AudioStreamOggVorbis"

[deps]

source_file="res://assets/audio/%s"

'''
PARAMS = '''[params]

loop=%s
loop_offset=0
bpm=%s
beat_count=%d
bar_beats=%d
'''


def put(rel, loop, bpm=0, beats=0, meter=4):
    path = os.path.join(ROOT, rel + ".import")
    params = PARAMS % ("true" if loop else "false", bpm, beats, meter)
    old = open(path).read() if os.path.exists(path) else HEAD % rel
    new = re.sub(r"\[params\].*", "", old, flags=re.S) + params
    if new != old or not os.path.exists(path):
        with open(path + ".new", "w") as f:
            f.write(new)
        os.replace(path + ".new", path)
        return 1
    return 0


if __name__ == "__main__":
    with open(os.path.join(ROOT, "tempo.json")) as f:
        tempo = json.load(f)
    changed = total = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "music", "*.ogg"))):
        name = os.path.basename(p)
        bpm, bars, meter = (tempo[name.rsplit("_", 1)[0]] + [4])[:3]
        changed += put("music/" + name, True, bpm, bars * meter, meter)
        total += 1
    for p in sorted(glob.glob(os.path.join(ROOT, "sfx", "*.ogg"))):
        name = os.path.basename(p)
        changed += put("sfx/" + name, name[:-4] in LOOPS)
        total += 1
    print("%d sounds, %d import files written" % (total, changed))
