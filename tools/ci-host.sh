#!/usr/bin/env bash
# What a fresh machine of GitHub's (ubuntu-24.04) needs for the builds and the suites (.github/workflows/build.yml): tools/ci-host.sh
#  1. Ubuntu packages, those of the list that the machine has not got already (most are there);
#  2. NumPy, Pillow and SymPy for the suites, each file's SHA-256 checked (tools/ci-python.txt): the versions of Ubuntu 24.04's own packages.
# Both are kept in one folder, CI_KEEP, which the workflow has in GitHub's cache: then nothing is downloaded.
set -euo pipefail
cd "$(dirname "$0")"
PACKAGES="cmake make gcc g++ git curl xz-utils zstd ccache 7zip python3-pip libpng16-16t64"
KEEP=${CI_KEEP:-$HOME/.local/share/cg100-host}
DEBS=$KEEP/debs PY=$KEEP/python
lacking() { for p in $PACKAGES; do dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q '^install ok' || echo "$p"; done; }
need=$(lacking)
if [ -n "$need" ] && ls "$DEBS"/*.deb >/dev/null 2>&1; then
    sudo dpkg -i "$DEBS"/*.deb >/dev/null 2>&1 || true        # (kept from another version of the machine: apt puts it right)
    need=$(lacking)
fi
if [ -n "$need" ]; then
    echo "from Ubuntu:" $need
    mkdir -p "$DEBS/partial"; rm -f "$DEBS"/*.deb
    sudo apt-get update -qq
    sudo apt-get install -y -qq --no-install-recommends --fix-broken -o Dir::Cache::archives="$DEBS" -o APT::Keep-Downloaded-Packages=true $need >/dev/null
    sudo rm -rf "$DEBS/partial" "$DEBS/lock"; sudo chown -R "$(id -u)" "$KEEP"
fi
if ! cmp -s ci-python.txt "$PY/made-from.txt"; then
    rm -rf "$PY"
    python3 -m pip install -q --disable-pip-version-check --no-deps --only-binary :all: --require-hashes -r ci-python.txt --target "$PY"
    cp ci-python.txt "$PY/made-from.txt"
fi
[ -z "${GITHUB_ENV:-}" ] || echo "PYTHONPATH=$PY" >> "$GITHUB_ENV"
PYTHONPATH=$PY python3 -c 'import numpy, PIL, sympy; print("numpy", numpy.__version__, "Pillow", PIL.__version__, "SymPy", sympy.__version__)'
