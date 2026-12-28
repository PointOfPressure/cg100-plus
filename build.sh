#!/usr/bin/env bash
# ./build.sh <addin-folder> [extra fxsdk args]     e.g. ./build.sh demo
# Builds <folder>/<Name>.g3a.
# The toolchain (sh-elf-gcc, fxSDK, gint-cu): $CG_TOOLCHAIN, else $CG100_TOOLCHAIN, else where tools/get-toolchain.sh
# puts it (~/.local/share/cg100-toolchain). A build folder set up for another toolchain is started again (CMake keeps
# the compiler's path). lib needs gint-cu's page-table miss handler (lib/codemap.c); any other gint is refused.
set -e
TC=${CG_TOOLCHAIN:-${CG100_TOOLCHAIN:-$HOME/.local/share/cg100-toolchain}}
[ -x "$TC/bin/fxsdk" ] || { echo "build.sh: no toolchain in $TC. Get it with tools/get-toolchain.sh (Linux x86_64)," >&2
  echo "or point CG_TOOLCHAIN at one (docs/DEVELOPING.md)." >&2; exit 1; }
TC=$(cd "$TC" && pwd -P)
export PATH=$TC/bin:$PATH
cd "$(dirname "$0")/${1:?usage: ./build.sh <addin-folder>}"
shift
if [ -x ./build.sh ]; then TC="$TC/bin/sh-elf-" exec ./build.sh "$@"; fi    # V210CG50: cg50/ has no gint and its own way
if [ -f build-cg/CMakeCache.txt ] && ! grep -q "=$TC/" build-cg/CMakeCache.txt; then
    rm -rf build-cg
fi
# A new gint in the toolchain, or CG_CLEAN=1 (the chain's merges): everything is made again (build-cg/lto can stay: GCC compares
# the code itself before it uses a part again)
gint=$TC/share/fxsdk/sysroot/sh3eb-elf/lib/libgint-cg.a
if [ -d build-cg ] && { [ -n "${CG_CLEAN:-}" ] || { [ -f "$gint" ] && [ "$gint" -nt build-cg/CMakeCache.txt ]; }; }; then
    find build-cg -mindepth 1 -maxdepth 1 ! -name lto -exec rm -rf {} +
fi
# RIG1: the build id (branch, commit, time) that lib/remote.c answers "ver" with,
# and that the rig finds in the file as CGBUILD:<id>
# ccache (22 Dec): a rebuild after an edit takes seconds; every worktree and the cmtest copy share the cache.
if command -v ccache >/dev/null 2>&1 && [ -z "${CG_NO_CCACHE:-}" ]; then
    export CMAKE_C_COMPILER_LAUNCHER=ccache CMAKE_CXX_COMPILER_LAUNCHER=ccache CCACHE_NOHASHDIR=1 CCACHE_BASEDIR=${PWD%/*}    # (the same file in another worktree is the same: its paths count from here)
    if [ -f build-cg/CMakeCache.txt ] && ! grep -q "COMPILER_LAUNCHER.*ccache" build-cg/CMakeCache.txt; then rm -rf build-cg; fi
fi
export CMAKE_BUILD_PARALLEL_LEVEL=${CG_JOBS:-8} MAKEFLAGS=-j${CG_JOBS:-8}
mkdir -p build-cg
id="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo nogit)-$(git describe --always --dirty --abbrev=7 2>/dev/null || echo 0)-$(date +%m%d-%H%M)"
echo "#define CG_BUILD \"$id\"" > build-cg/cg_build.h
# V200SELFTEST: what the self-test's screens are, by the simulator
[ ! -f src/selftest.c ] || [ ! -f ../tools/selftest-sums.py ] || python3 ../tools/selftest-sums.py "$(basename "$PWD")" "$PWD/build-cg/selftest_sums.h"
fxsdk build-cg "$@"
# V210PACK: what is copied to a calculator is the add-in packed (cgos/stub/README.md). As it was linked it stays in build-cg
if [ -f tools/packcore.py ]; then
    for f in *.g3a; do
        head -c 28712 "$f" | tail -c 36 | grep -q CGPK || cp "$f" "build-cg/$f"         # (a build with nothing to link leaves the packed one)
        [ ! -f "build-cg/$f" ] || CG_TOOLCHAIN=$TC python3 tools/packcore.py pack "build-cg/$f" "$f"
    done
fi
# V200CORE: the add-in's parts, files of their own beside it (docs/ARCHITECTURE.md), and what they are for whoever sends them
for f in ./*.CGP; do [ "$f" = ./CGGIAC.CGP ] || rm -f "$f"; done
rm -f parts.json
if [ -f build-cg/parts/parts.json ]; then
    cp build-cg/parts/*.CGP .
    # V200GIAC: and the one that is no piece of this link: it is there if giac's library is (tools/build-giac.sh)
    [ ! -d giac ] || [ -n "${CG_NO_GIAC:-}" ] || CG_TOOLCHAIN=$TC CG_GIAC_OPTIONAL=0 ../tools/build-giac.sh
    # V200LANGTEXT: and CG100+'s own words in the OS's other languages
    [ ! -d lang ] || python3 tools/langpack.py .
    # V210NOTESLAND: and the notes, a file a subject
    [ ! -d notes ] || python3 ../tools/notes-files.py "$(basename "$PWD")" "$PWD"
    python3 ../lib/partsjson.py build-cg/parts/parts.json "$(grep -l "CGSET:$(sed -n 's/.*"set": "\([0-9a-f]*\)".*/\1/p' build-cg/parts/parts.json)" ./*.g3a | head -1 | cut -c3-)" "$id" parts.json
    ls -la ./*.CGP
fi
ls -la *.g3a
