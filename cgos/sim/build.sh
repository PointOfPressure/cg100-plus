#!/bin/sh
# Build the simulator from THIS working copy: cgos/sim/build/sim
#   ./build.sh [extra gcc flags, e.g. -fsanitize=address,undefined]
set -e
cd "$(dirname "$0")"
# in turn with the other builds, on the CPUs that are free (../../tools/cgcache.py; SIM_JOBS)
if [ -z "${CG_SLOT:-}" ] && [ -f ../../tools/cgcache.py ]; then
    CG_JOBS=${SIM_JOBS:-${CG_JOBS:-}} exec python3 ../../tools/cgcache.py run build "${CG_BUILDS:-1}" ./build.sh "$@"; fi
SRC=../src
O=${SIM_OUT:-build}      # V200CRASH: another folder for a special build (SIM_OUT=build-hunt); SIM_LINK: more to link (tests/crashhunt.py)
mkdir -p "$O"
# images: only when a PNG changed
if [ ! -f $O/assets.o ] || [ -n "$(find ../assets -name '*.png' -newer $O/assets.o)" ] || [ mkassets.py -nt $O/assets.o ]; then
    python3 mkassets.py ../assets $O/assets.c
    gcc -w -O0 -I. -c $O/assets.c -o $O/assets.o
fi
# every source file except the calculator-only ones (recvproto.c: its other half is the cable; tests/recvhost runs it)
FILES=$(ls $SRC/*.c | grep -v -e '/main\.c$' -e '/packed_assets\.c$' -e '/recvproto\.c$')
# One object per file, compiled side by side through ccache (22 Dec: the one-command build took 45 s idle and over
# 2 min with four lanes running; an edit now recompiles only what it touches, and every worktree shares the cache).
GCC=${SIM_CC:-gcc}        # (V200CRASH: SIM_CC=clang for its memory sanitizer)
CC="$GCC"; CXX="g++"
if command -v ccache >/dev/null 2>&1; then CC="ccache $GCC"; CXX="ccache g++"; export CCACHE_NOHASHDIR=1
    eval "$(python3 ../../tools/cgcache.py env)"; fi      # (the user's one ccache also when $HOME is another: tests/public.py)
J=${SIM_JOBS:-$([ -n "${CG_CPU:-}" ] && echo 2 || echo 12)}      # (in a suite: two)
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
compile $O/obj -w -O1 -g -DM2_HOST -DSIM_COST_ON "$@" -I. -I$SRC -include fxprintf.h $HOST -DSIM_WRAP_TEXT
# V110PYTHON: the Python app's interpreter (cgos/mpy), its own objects and flags
rm -rf $O/objpy; mkdir -p $O/objpy
for f in ../mpy/port.c ../mpy/mod*.c ../mpy/py/*.c; do echo "$f"; done | xargs -P "$J" -I{} sh -c '
    f=$1; o=$2; shift 2; exec "$@" -c "$f" -o "$o/objpy/$(basename "$f" .c).o"' sh {} "$O" $CC -w -O1 -g -DM2_HOST -DNDEBUG $HOST "$@" -I../mpy
# PY129: ... and the + 's, 1.29 (its folders' names in the objects' names)
rm -rf $O/objpy129; mkdir -p $O/objpy129
# (V210NUMPY: and numpy's, written with its calls)
(cd ../mpy129; ls *.c py/*.c extmod/*.c shared/*/*.c ../numpy/*.c) | xargs -P "$J" -I{} sh -c '
    f=$1; o=$2; shift 2; exec "$@" -c "../mpy129/$f" -o "$o/objpy129/$(echo "${f#../}" | tr / _ | sed "s/c$/o/")"' sh {} "$O" $CC -w -O1 -g -DM2_HOST -DNDEBUG $HOST "$@" -I../mpy129
python3 ../tools/langpack.py $O >/dev/null       # V200LANGTEXT: the languages' files, beside the program
$GCC -g "$@" $WRAP -o $O/sim $O/obj/*.o $O/objpy/*.o $O/objpy129/*.o $O/assets.o $SIM_LINK -lm
# GIAC1: with SIM_GIAC=<khicas-cg100's build/<variant>/giaccore> (its giac_cg.h) and the host's giac
# (libgiac-dev), also build/sim-giac: CG100+ with giac behind its CAS (CG_GIAC), giac being the host's
# through giac_host.cc. build/sim stays without giac. tests/giac1test.py runs sim-giac.
if [ -n "$SIM_GIAC" ]; then
    $CXX -O1 -g -c giac_host.cc -I"$SIM_GIAC" -o $O/giac_host.o
    compile $O/objg -w -O1 -g -DM2_HOST -DSIM_COST_ON -DCG_GIAC=1 "$@" -I. -I$SRC -I"$SIM_GIAC" -include fxprintf.h $HOST -DSIM_WRAP_TEXT
    gcc -g "$@" $WRAP -o $O/sim-giac $O/objg/*.o $O/objpy/*.o $O/objpy129/*.o $O/assets.o $O/giac_host.o -lgiac -lgmp -lstdc++ -lm
fi
