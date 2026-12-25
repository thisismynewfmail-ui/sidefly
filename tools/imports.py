"""Write import settings for baked props, so a fresh checkout imports the way the game expects."""
import glob
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets")
SCENE = '''[remap]

importer="scene"
importer_version=1
type="PackedScene"

[deps]

source_file="res://assets/props/%s"

[params]

nodes/root_type=""
nodes/root_name=""
meshes/ensure_tangents=false
meshes/generate_lods=false
meshes/create_shadow_meshes=false
meshes/light_baking=0
animation/import=false
'''
TEX = '''[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://assets/%s"

[params]

compress/mode=1
compress/lossy_quality=0.92
mipmaps/generate=true
process/fix_alpha_border=false
'''
ARRAY = '''[remap]

importer="2d_array_texture"
type="CompressedTexture2DArray"

[deps]

source_file="res://assets/%s"

[params]

compress/mode=1
compress/lossy_quality=0.92
mipmaps/generate=true
slices/horizontal=4
slices/vertical=4
'''


def put(path, text, must=()):
    """Write settings where there are none, or where the ones there lack something."""
    f = path + ".import"
    old = open(f).read() if os.path.exists(f) else ""
    if not old or any(m not in old for m in must):
        open(f, "w").write(text)


SMALL = ("compress/mode=1", "mipmaps/generate=true")        # what Godot does by itself is large and has no smaller copies


for p in sorted(glob.glob(os.path.join(ROOT, "props", "*.glb"))):
    put(p, SCENE % os.path.basename(p), ("meshes/generate_lods=false",))
LIGHT = TEX.replace("lossy_quality=0.92", "lossy_quality=0.8")                 # baked light is soft: a third smaller, nothing to see
for p in sorted(glob.glob(os.path.join(ROOT, "props", "*_key.webp")) + glob.glob(os.path.join(ROOT, "props", "*_neon.webp"))):
    put(p, LIGHT % os.path.relpath(p, ROOT), SMALL + ("lossy_quality=0.8\n",))
for p in sorted(glob.glob(os.path.join(ROOT, "tex", "*.webp")) + glob.glob(os.path.join(ROOT, "cards", "*.webp"))):
    rel = os.path.relpath(p, ROOT)
    put(p, (ARRAY if os.path.basename(p) in ("mat_a.webp", "mat_d.webp") else TEX) % rel, SMALL)
put(os.path.join(ROOT, "ui", "splash.png"), '[remap]\n\nimporter="keep"\n', ('importer="keep"',))         # shown before there is an importer
# pictures that are drawn at many sizes: smaller copies keep them calm
for p in sorted(glob.glob(os.path.join(ROOT, "ui", "*.webp")) + glob.glob(os.path.join(ROOT, "map", "*.webp"))):
    put(p, TEX % os.path.relpath(p, ROOT), SMALL)
PAPER = TEX.replace("lossy_quality=0.92", "lossy_quality=0.82")                # printed paper hides it
for p in sorted(glob.glob(os.path.join(ROOT, "papers", "*.webp"))):
    put(p, PAPER % os.path.relpath(p, ROOT), SMALL + ("lossy_quality=0.82",))
