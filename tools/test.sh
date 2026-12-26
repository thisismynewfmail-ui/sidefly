#!/usr/bin/env bash
# Run the headless test suite. Test files run in parallel, each with its own time limit.
#   tools/test.sh              all tests
#   tools/test.sh flight       only tests/test_flight.gd
set -u
here="$(cd "$(dirname "$0")/.." && pwd)"
godot="${GODOT:-godot}"
"$godot" --headless --path "$here/game" --import >/dev/null 2>&1   # refresh the class cache
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
  for f in "$here"/game/tests/test_*.gd; do n="${f##*/test_}"; case "$n" in *_run.gd) ;; *) names+=("${n%.gd}") ;; esac; done
fi
out="$(mktemp -d)"
# A script error leaves the engine idling, so watch the log and stop at the first one.
run() {
  local log="$out/$1" pid waited=0
  # a test may ask for engine options of its own in a line "## flags: ..."
  "$godot" --headless --path "$here/game" $(sed -n 's/^## flags: //p' "$here/game/tests/test_$1.gd") -s "tests/test_$1.gd" >"$log" 2>&1 &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    sleep 0.2; waited=$((waited + 1))
    if grep -qE 'SCRIPT ERROR|Failed to load script' "$log"; then sleep 0.3; kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null; echo "script error" >"$log.code"; return; fi
    if [ "$waited" -ge $(( ${TEST_TIMEOUT:-100} * 5 )) ]; then kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null; echo "timeout" >"$log.code"; return; fi
  done
  wait "$pid"; echo $? >"$log.code"
}
running=0
for n in "${names[@]}"; do
  run "$n" &
  running=$((running + 1))
  if [ "$running" -ge "${JOBS:-4}" ]; then wait -n; running=$((running - 1)); fi
done
wait
code=0
for n in "${names[@]}"; do
  echo "===== $n (exit $(cat "$out/$n.code"))"
  grep -vE '^$|ALSA|^Godot Engine|^OpenGL API' "$out/$n"
  [ "$(cat "$out/$n.code")" = 0 ] || code=1
done
rm -r "$out"
exit $code
