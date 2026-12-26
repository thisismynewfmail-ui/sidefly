#!/usr/bin/env bash
# Build the browser version: index.html, the engine (gzipped), the first parcel and one more for every other district.
#   tools/build_web.sh [folder]        default: build/web
# Serve the folder with any static web server; it needs no special headers.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:-$here/build/web}"
godot="${GODOT:-godot}"
rm -rf "$out.new"; mkdir -p "$out.new/parcels" "$out.new/music"
python3 "$here/tools/imports.py"
"$godot" --headless --path "$here/game" --import >/dev/null 2>&1 || true
"$godot" --headless --path "$here/game" --export-release Web "$out.new/index.html" 2>&1 | grep -E "ERROR|WARNING" | grep -v "Unable to open\|at: " || true
test -s "$out.new/index.pck"
"$godot" --headless --path "$here/game" -s web/parcels.gd -- "$out.new/parcels" mixtape market harbour clockworks skyhook fortune loft night night2 | grep parcel
gzip -9 -n -c "$out.new/index.wasm" > "$out.new/index.wasm.gz"; rm "$out.new/index.wasm"
python3 "$here/tools/web_extras.py" "$here" "$out.new"
rm -rf "$out"; mv "$out.new" "$out"
du -ch "$out"/* | sort -h
