#!/usr/bin/env bash
# GitHub's build (.github/workflows/build.yml): the add-in and the simulator side by side, then the checks of size and printf. What is wrong goes
# to the page of the job "result" in one line: said=... in GITHUB_OUTPUT.
set -uo pipefail
cd "$(dirname "$0")/.."
fail() { m=$(printf %s "$1" | tr '\r\n' '  ' | cut -c1-300); echo "::error::$m"; echo "said=$m" >> "${GITHUB_OUTPUT:-/dev/null}"; exit 1; }
first() { grep -m1 -E '(error|Error|ERROR)( |:)|undefined reference|overflowed|No such file' "$1" | sed "s|$PWD/||g" || tail -1 "$1"; }
L=$(mktemp -d); trap 'rm -rf "$L"' EXIT
cgos/sim/build.sh > "$L/sim" 2>&1 & sim=$!
r=0; ./build.sh cgos > "$L/cg" 2>&1 || r=1
s=0; wait $sim || s=1
[ $s = 0 ] || { cat "$L/sim"; fail "the simulator: $(first "$L/sim")"; }
[ $r = 0 ] || { cat "$L/cg"; fail "the add-in: $(first "$L/cg")"; }
tail -8 "$L/cg"
s=$(stat -c %s cgos/CGOS.g3a); echo "CGOS.g3a $s bytes"
[ "$s" -le 2097152 ] || fail "the core CGOS.g3a is $s bytes, over 2 MiB: a subject or an app of its own belongs in a part (docs/ARCHITECTURE.md)"
star=$(grep -rnE 'printf *\([^;]*"[^"]*%[-+ #0]*([0-9]*\.)?\*' lib cgos/src --include=*.c --include=*.h | head -1)
[ -z "$star" ] || fail "a star in printf's width or precision, which the calculator's libc hasn't got: $star"
exit 0
