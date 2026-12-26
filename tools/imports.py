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
# the night shift: the same kinds of things in a folder of their own, and the light probes, which are read as numbers
for p in sorted(glob.glob(os.path.join(ROOT, "night", "*.glb"))):
    # a piece called lorry_wheel is a mesh like any other: without this Godot makes a vehicle's wheel of it, and the mesh is gone
    put(p, (SCENE % os.path.basename(p)).replace("assets/props/", "assets/night/") + "nodes/use_node_type_suffixes=false\n", ("meshes/generate_lods=false", "nodes/use_node_type_suffixes=false"))
CUBE = '''[remap]

importer="cubemap_texture"
type="CompressedCubemap"

[deps]

source_file="res://assets/%s"

[params]

compress/mode=1
compress/lossy_quality=0.86
mipmaps/generate=true
slices/arrangement=3
'''
for p in sorted(glob.glob(os.path.join(ROOT, "night", "around_*.webp"))):          # six pictures in a row: what mirrors show
    put(p, CUBE % os.path.relpath(p, ROOT), ('importer="cubemap_texture"', "slices/arrangement=3"))
for p in sorted(set(glob.glob(os.path.join(ROOT, "night", "*.webp"))) - set(glob.glob(os.path.join(ROOT, "night", "around_*.webp")))):
    light = p.endswith(("_key.webp", "_neon.webp"))
    put(p, (LIGHT if light else TEX) % os.path.relpath(p, ROOT), SMALL + (("lossy_quality=0.8\n",) if light else ()))
IMAGE = '[remap]\n\nimporter="image"\ntype="Image"\n\n[deps]\n\nsource_file="res://assets/%s"\n\n[params]\n\n'
for p in sorted(glob.glob(os.path.join(ROOT, "night", "*_grid_*.png"))):
    put(p, IMAGE % os.path.relpath(p, ROOT), ('importer="image"',))
put(os.path.join(ROOT, "ui", "splash.png"), '[remap]\n\nimporter="keep"\n', ('importer="keep"',))         # shown before there is an importer
# pictures that are drawn at many sizes: smaller copies keep them calm
for p in sorted(glob.glob(os.path.join(ROOT, "ui", "*.webp")) + glob.glob(os.path.join(ROOT, "map", "*.webp"))):
    put(p, TEX % os.path.relpath(p, ROOT), SMALL)
PAPER = TEX.replace("lossy_quality=0.92", "lossy_quality=0.82")                # printed paper hides it
for p in sorted(glob.glob(os.path.join(ROOT, "papers", "*.webp"))):
    put(p, PAPER % os.path.relpath(p, ROOT), SMALL + ("lossy_quality=0.82",))
