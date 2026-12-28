#!/usr/bin/env bash
# GitHub's "result", when nothing is kept of the commit before a change: tools/ci-before.sh COMMIT RESULTS.json suite...
# builds that commit beside this checkout and runs these suites on it. No file: it could not be done (the page then says "not known").
set -uo pipefail
cd "$(dirname "$0")/.."
base=$1 out=$2; shift 2
export GITHUB_ENV=
tools/ci-host.sh; export PYTHONPATH=${CI_KEEP:-$HOME/.local/share/cg100-host}/python
git cat-file -e "$base^{commit}" 2>/dev/null || git fetch -q --depth 1 origin "$base" || exit 0
git worktree add -q --detach ../before "$base" || exit 0
cp -n cgos/sim/standin.py ../before/cgos/sim/ || true
( cd ../before && tools/get-toolchain.sh && { cgos/sim/build.sh > /dev/null 2>&1 & sim=$!; ./build.sh cgos > /dev/null 2>&1; wait $sim; } ) || echo "the commit before does not build"
python3 cgos/tests/public.py run --in-place --root ../before --out "$PWD/$out" "$@" > /dev/null || true        # (its page would be about that commit)
