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


def put(path, text):
    if not os.path.exists(path + ".import"):
        open(path + ".import", "w").write(text)


for p in sorted(glob.glob(os.path.join(ROOT, "props", "*.glb"))):
    put(p, SCENE % os.path.basename(p))
for p in sorted(glob.glob(os.path.join(ROOT, "props", "*.webp")) + glob.glob(os.path.join(ROOT, "tex", "*.webp")) + glob.glob(os.path.join(ROOT, "cards", "*.webp"))):
    rel = os.path.relpath(p, ROOT)
    put(p, (ARRAY if os.path.basename(p) in ("mat_a.webp", "mat_d.webp") else TEX) % rel)
