"""Every sound the scripts ask for, and whether there is a file for it.   python3 tools/check_sounds.py"""
import glob
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game")
have = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(ROOT, "assets", "audio", "sfx", "*.ogg"))}
asked = {}
for f in glob.glob(os.path.join(ROOT, "scripts", "**", "*.gd"), recursive=True):
    for i, line in enumerate(open(f), 1):
        for m in re.finditer(r'Audio\.(?:sfx|loop|note)\((.*)', line):
            for s in re.findall(r'"([a-z_0-9]+)"', m.group(1).split(",")[0] if '"' in m.group(1).split(",")[0] else m.group(1)):
                asked.setdefault(s, []).append("%s:%d" % (os.path.relpath(f, ROOT), i))
for f in glob.glob(os.path.join(ROOT, "scripts", "night", "*.gd")):                   # there every sound is called n_...
    for i, line in enumerate(open(f), 1):
        for s in re.findall(r'"(n_[a-z_0-9]+)"', line):
            hits = [s] if s in have or not s.endswith("_") else [h for h in have if h.startswith(s)]        # "n_step_" + one of four
            for h in hits:
                asked.setdefault(h, []).append("%s:%d" % (os.path.relpath(f, ROOT), i))
missing = {k: v for k, v in asked.items() if k not in have}
print("asked for", len(asked), " files", len(have))
for k in sorted(missing):
    print("  missing", k, missing[k][:3])
print("  never asked for:", ", ".join(sorted(have - set(asked))) or "-")
songs = {os.path.basename(f).rsplit("_", 1)[0] for f in glob.glob(os.path.join(ROOT, "assets", "audio", "music", "*.ogg"))}
print("songs", sorted(songs))
