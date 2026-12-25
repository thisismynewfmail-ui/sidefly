"""Write import settings for baked props, so a fresh checkout imports the way the game expects."""
import glob
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "props")
for p in sorted(glob.glob(os.path.join(ROOT, "*.glb"))):
    if not os.path.exists(p + ".import"):
        n = os.path.basename(p)
        open(p + ".import", "w").write('''[remap]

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
''' % n)
for p in sorted(glob.glob(os.path.join(ROOT, "*_light.webp"))):
    if not os.path.exists(p + ".import"):
        open(p + ".import", "w").write('''[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://assets/props/%s"

[params]

compress/mode=1
compress/lossy_quality=0.9
mipmaps/generate=true
''' % os.path.basename(p))
