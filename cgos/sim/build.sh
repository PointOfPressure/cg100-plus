#!/bin/sh
# Build the simulator from THIS working copy: cgos/sim/build/sim
#   ./build.sh [extra gcc flags, e.g. -fsanitize=address,undefined]
set -e
cd "$(dirname "$0")"
SRC=../src
mkdir -p build
# images: only when a PNG changed
if [ ! -f build/assets.o ] || [ -n "$(find ../assets -name '*.png' -newer build/assets.o)" ] || [ mkassets.py -nt build/assets.o ]; then
    python3 mkassets.py ../assets build/assets.c
    gcc -w -O0 -I. -c build/assets.c -o build/assets.o
fi
# every source file except the calculator-only ones
FILES=$(ls $SRC/*.c | grep -v -e '/main\.c$' -e '/packed_assets\.c$')
# One object per file, compiled side by side through ccache (22 Dec: the one-command build took 45 s idle and over
# 2 min with four lanes running; an edit now recompiles only what it touches, and every worktree shares the cache).
CC="gcc"; CXX="g++"
if command -v ccache >/dev/null 2>&1; then CC="ccache gcc"; CXX="ccache g++"; export CCACHE_NOHASHDIR=1; fi
J=${SIM_JOBS:-12}
WRAP="-Wl,--wrap=os_text -Wl,--wrap=m2_draw -Wl,--wrap=m2_draw_color"
# macOS: its ld has no --wrap. The files that define the three compile them as __real_*, and the public names
# are aliases of sim.c's __wrap_*. simhost.h: prototypes clang insists on, and math.h's DOMAIN out of the way.
RENAME=""
HOST=""
if [ "$(uname)" = Darwin ]; then
    WRAP="-Wl,-alias,___wrap_os_text,_os_text -Wl,-alias,___wrap_m2_draw,_m2_draw -Wl,-alias,___wrap_m2_draw_color,_m2_draw_color"
    RENAME="-Dos_text=__real_os_text -Dm2_draw=__real_m2_draw -Dm2_draw_color=__real_m2_draw_color"
    HOST="-include simhost.h -D_XOPEN_SOURCE=700 -D_DARWIN_C_SOURCE"     # (the Python app: ucontext.h)
fi
export RENAME
# compile DIR FLAGS...: sim.c and every source into DIR/*.o; a failure stops the build
compile() {
    dir=$1; shift
    rm -rf "$dir"; mkdir -p "$dir"
    for f in sim.c $FILES; do echo "$f"; done | xargs -P "$J" -I{} sh -c '
        f=$1; d=$2; shift 2; r=; case "$f" in */osfont.c|*/math2d.c) r=$RENAME ;; esac; exec "$@" $r -c "$f" -o "$d/$(basename "$f" .c).o"' sh {} "$dir" $CC "$@"
}
# fxprintf.h: printf without '*', as on the calculator; os_text wrapped for SIM_TEXTLOG (sim.c)
compile build/obj -w -O1 -g -DM2_HOST -DSIM_COST_ON "$@" -I. -I$SRC -include fxprintf.h $HOST -DSIM_WRAP_TEXT
# V110PYTHON: the Python app's interpreter (cgos/mpy), its own objects and flags
rm -rf build/objpy; mkdir -p build/objpy
for f in ../mpy/port.c ../mpy/mod*.c ../mpy/py/*.c; do echo "$f"; done | xargs -P "$J" -I{} sh -c '
    f=$1; shift; exec "$@" -c "$f" -o "build/objpy/$(basename "$f" .c).o"' sh {} $CC -w -O1 -g -DM2_HOST -DNDEBUG $HOST "$@" -I../mpy
# PY129: ... and the + 's, 1.29 (its folders' names in the objects' names)
rm -rf build/objpy129; mkdir -p build/objpy129
(cd ../mpy129; ls *.c py/*.c extmod/*.c shared/*/*.c) | xargs -P "$J" -I{} sh -c '
    f=$1; shift; exec "$@" -c "../mpy129/$f" -o "build/objpy129/$(echo "$f" | tr / _ | sed "s/c$/o/")"' sh {} $CC -w -O1 -g -DM2_HOST -DNDEBUG $HOST "$@" -I../mpy129
gcc -g "$@" $WRAP -o build/sim build/obj/*.o build/objpy/*.o build/objpy129/*.o build/assets.o -lm
# GIAC1: with SIM_GIAC=<khicas-cg100's build/<variant>/giaccore> (its giac_cg.h) and the host's giac
# (libgiac-dev), also build/sim-giac: CG100+ with giac behind its CAS (CG_GIAC), giac being the host's
# through giac_host.cc. build/sim stays without giac. tests/giac1test.py runs sim-giac.
if [ -n "$SIM_GIAC" ]; then
    $CXX -O1 -g -c giac_host.cc -I"$SIM_GIAC" -o build/giac_host.o
    compile build/objg -w -O1 -g -DM2_HOST -DSIM_COST_ON -DCG_GIAC=1 "$@" -I. -I$SRC -I"$SIM_GIAC" -include fxprintf.h $HOST -DSIM_WRAP_TEXT
    gcc -g "$@" $WRAP -o build/sim-giac build/objg/*.o build/objpy/*.o build/objpy129/*.o build/assets.o build/giac_host.o -lgiac -lgmp -lstdc++ -lm
fi
