#!/usr/bin/env bash
# Parse every script and print only the mistakes.
cd "$(dirname "$0")/.." && timeout 60 "${GODOT:-godot}" --headless --path game -s tests/parse.gd 2>&1 | grep -E "Parse Error|Compile Error|at: GDScript::reload|^BAD|^PARSED" | grep -vE "Failed to compile depended|hang.gd:0|:0\)$" | head -${1:-60}
