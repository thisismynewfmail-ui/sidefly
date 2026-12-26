#!/usr/bin/env bash
# The night shift, from the art modules into the game.
#   tools/night.sh raw   night_a      shapes only, seconds            (also: night_b night_c night_d night_arms night_foes)
#   tools/night.sh quick night_a      with coarse light, about a minute
#   tools/night.sh full  night_a      the real light, about ten minutes. SAMPLES=24 for less grain
#   tools/night.sh check night_a      does the art fit the plan? (after raw, quick or full)
#   tools/night.sh prints night_a     the module's sheet of printed scraps (art/prints_night_a.py)
#   tools/night.sh around one         what tin and glass mirror, after the last bake of a stage (tools/night_around.py)
#   tools/night.sh see one            what can be seen from where, after the last bake of a stage (tools/night_see.py)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; cd "$here"
how="$1"; m="$2"
b() { "$here/tools/heavy.sh" blender -b --factory-startup -P art/bake_night.py -- "$@" 2>&1 | grep -E "^ *[0-9.]+s |Error|error|File \"|^    " || true; }
case "$m" in night_a|night_b) stage=one ;; night_c|night_d) stage=two ;; *) stage="" ;; esac
imp() { python3 tools/imports.py; "$here/tools/heavy.sh" timeout 280 godot --headless --path game --import 2>&1 | grep -E "ERROR|SCRIPT" | head -8 || true; }
has_props() { grep -qE "^PROPS" "art/$m.py"; }
case "$how" in
  see) python3 tools/night_see.py "$m"; exit ;;
  around) python3 tools/night_around.py "$m"; imp; exit ;;
  prints) python3 tools/night_prints.py "$m" ${3:-}; imp; exit ;;
  check) LIMIT="${LIMIT:-120}" SCRIPT=tests/night_check.gd LINES_MAX=90 tools/heavy.sh timeout 200 godot --headless --path game -s tests/night_check.gd -- "$m" 2>&1 | grep -vE "^$|Godot Engine|^OpenGL"; exit ;;
esac
python3 art/night_plan.py >/dev/null
if [ -z "$stage" ]; then
  case "$how" in raw) b cast "$m" 512 1 raw ;; quick) b cast "$m" 1024 4 ;; full) b cast "$m" "${SIZE:-2048}" "${SAMPLES:-16}" ;; esac
  [ "$how" = raw ] || python3 art/finish_light.py "$m"
else
  case "$how" in
    raw) b place "$m" 512 1 raw; if has_props; then b cast "$m" 512 1 x raw; fi ;;
    quick) b place "$m" 1024 3 alone; python3 art/night_grid.py "$stage"; python3 art/finish_light.py "$m"
      if has_props; then b cast "$m" 512 3 x; python3 art/finish_light.py "${m}_x"; fi ;;
    full) b place "$m" 2048 "${SAMPLES:-16}"; python3 art/night_grid.py "$stage"; python3 art/finish_light.py "$m"
      if has_props; then b cast "$m" 1024 "${SAMPLES:-16}" x; python3 art/finish_light.py "${m}_x"; fi ;;
  esac
fi
imp
