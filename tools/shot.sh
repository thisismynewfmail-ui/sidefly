#!/usr/bin/env bash
# Screenshots of a world, headless:  tools/shot.sh out_prefix world x,y,dist ...
here="$(cd "$(dirname "$0")/.." && pwd)"
size="${SIZE:-1280x720}"
xvfb-run -a -s "-screen 0 ${size}x24" "${GODOT:-godot}" --path "$here/game" --rendering-driver opengl3 --resolution "$size" --audio-driver Dummy -s "${SCRIPT:-tests/shot.gd}" -- "$@" 2>&1 | grep -vE '^$|ALSA|^Godot Engine|^OpenGL API|XKEYBOARD|xkbcomp|Errors from'
