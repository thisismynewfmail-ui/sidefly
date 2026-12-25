#!/usr/bin/env bash
# Screenshots of a world, headless:  tools/shot.sh out_prefix world x,y,dist ...
# FIXED=30 makes every frame 1/30 s long however slow the machine is.
# Stops at the first script error or after LIMIT seconds, because a broken script leaves the engine idling.
here="$(cd "$(dirname "$0")/.." && pwd)"
size="${SIZE:-1280x720}"
log="$(mktemp)"
xvfb-run -a -s "-screen 0 ${size}x24" "${GODOT:-godot}" --path "$here/game" --rendering-driver opengl3 --resolution "$size" --audio-driver Dummy ${FIXED:+--fixed-fps $FIXED} -s "${SCRIPT:-tests/shot.gd}" -- "$@" >"$log" 2>&1 &
pid=$!
n=0
while kill -0 $pid 2>/dev/null; do
  sleep 0.25; n=$((n + 1))
  if grep -qE 'SCRIPT ERROR|Parse Error|Failed to load script' "$log"; then sleep 0.5; pkill -P $pid 2>/dev/null; kill $pid 2>/dev/null; break; fi
  if [ $n -ge $(( ${LIMIT:-60} * 4 )) ]; then echo "TIME LIMIT"; pkill -P $pid 2>/dev/null; kill $pid 2>/dev/null; break; fi
done
wait $pid 2>/dev/null
grep -vE '^$|ALSA|^Godot Engine|^OpenGL API|XKEYBOARD|xkbcomp|Errors from|V-Sync|set_use_vsync' "$log" | head -${LINES_MAX:-40}
rm -f "$log"
