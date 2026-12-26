#!/bin/sh
# Build the simulator from this working copy and run suites against the real-OS frames.
#   tests/run.sh --touched [BASE]   what a change needs (tests/groups.txt): the quick suites, and the slow ones that what is different
#                                   from BASE could show in (BASE: a commit; none: where this branch left main)
#   tests/run.sh                    every suite in baseline.txt: a full run. One at a time on this PC: a second one says so and waits
#   tests/run.sh suite ...          these
#   tests/run.sh --public [suite ...]   what anybody can run, without the OS image and the frames: as GitHub does (public.py)
# Prints one score line per suite and FAIL if a score is below tests/baseline.txt; the last line is ALL AT BASELINE or FAIL.
# In the first two, suites below their baseline run once more by themselves (first output: tests/out/<suite>-first.log).
# A suite that leaves something in its temporary folder fails too (runsuites.py, scratch.py).
# Full output of each suite: tests/out/<suite>.txt. CPU seconds of each: tests/out/cpu.txt
set -e
cd "$(dirname "$0")"
[ "$1" != --public ] || { shift; exec python3 public.py run "$@"; }
REF=${CG_REF:-$HOME/dev/cg100/emu/ref}
[ -e ref ] || [ -L ref ] || ln -s "$REF" ref
[ -e sim ] || [ -L sim ] || ln -s ../sim/build sim
mkdir -p out
case "$1" in
--touched) KIND=touched; python3 groups.py why $2 > out/why.txt; PICK=$(python3 groups.py pick $2); cat out/why.txt ;;
"") KIND=full; PICK=$(python3 groups.py split $(cut -d' ' -f1 baseline.txt)) ;;
-*) echo "usage: tests/run.sh [--touched [BASE] | --public [suite ...] | suite ...]" >&2; exit 2 ;;
*) KIND=named; PICK=$(python3 groups.py split "$@") ;;
esac
SUITES=$(echo "$PICK" | sed 's/ -- / /; s/^-- //; s/ --$//')
ALL=$(python3 groups.py split $(cut -d' ' -f1 baseline.txt))
[ "$PICK" != "$ALL" ] || KIND=full        # (a change that counts for all of them)
if [ $KIND != named ]; then
    # nothing is tested twice, and nothing runs for half an hour without the builds it needs (CG_ANYWAY=1: it does)
    if python3 tested.py has $SUITES; then echo "this very tree passed these suites already: not run again"; echo "ALL AT BASELINE"; exit 0; fi
    if ! python3 tested.py builds > out/builds.txt; then cat out/builds.txt
        [ -n "$CG_ANYWAY" ] || { echo "build first (CG_ANYWAY=1 runs what there is)"; echo FAIL; exit 1; }; fi
fi
if [ $KIND = full ]; then
    # one full run at a time on this PC, whoever starts it: the others sleep until it is over, in the order they came (each waits for the
    # ticket of the one before it, then for the lock). The kernel lets go of both when this script ends, however it ends: the suites
    # do not have them (6>&- 8>&-)
    LOCK=${CG_FULL_LOCK:-$HOME/.cache/cg100-tested/full-run.lock}; mkdir -p "$(dirname "$LOCK")"
    exec 7>>"$LOCK.queue"; flock 7
    LAST=$(cat "$LOCK.queue"); TICKET=$LOCK.$$; exec 6>"$TICKET"; flock 6; echo "$TICKET" > "$LOCK.queue"; exec 7>&-
    trap 'rm -f "$TICKET"' EXIT; trap 'exit 130' INT TERM
    exec 8>>"$LOCK"
    if [ -f "$LAST" ] && flock -n "$LAST" true; then rm -f "$LAST"; fi        # (one that was killed)
    if [ -f "$LAST" ] || ! flock -n 8; then
        M="waiting: a full run is going on ($(cat "$LOCK.who" 2>/dev/null)); this one starts when it is over"
        echo "$M"; [ -z "$CG_WAIT_LOG" ] || echo "$(date '+%d %H:%M') $(basename "$(cd ../.. && pwd)"): $M" >> "$CG_WAIT_LOG"
        [ ! -f "$LAST" ] || flock "$LAST" true
        flock 8
        echo "waited until $(date +%H:%M)"
        if python3 tested.py has $SUITES; then echo "this very tree passed meanwhile: not run again"; echo "ALL AT BASELINE"; exit 0; fi
    fi
    echo "since $(date '+%d %H:%M') in $(cd ../.. && pwd)" > "$LOCK.who"
fi
# GIAC1: also sim-giac (giac1test.py) when the host has giac (libgiac-dev): giac_cg.h from khicas-cg100's
# giaccore (make core there) if built, else sim/giac_cg.h, the same interface (V1IMP)
G=${SIM_GIAC:-$HOME/dev/khicas-cg100/build/light/giaccore}
[ -f "$G/giac_cg.h" ] || G=$(cd ../sim && pwd)
if [ -f /usr/include/giac/giac.h ]; then SIM_GIAC=$G ../sim/build.sh 6>&- 8>&-; else ../sim/build.sh 6>&- 8>&-; fi
export SIM_VANILLA=1      # the suites compare with the real OS: CG100+'s extra menu items hidden
export SIM_RAD=1          # ... scraped in Radian (a fresh CG100+ starts in Degree: gt5test checks that)
export SIM_LOWER=0        # ... and recorded with capital letters (a fresh CG100+ draws a, b, c: ez3test checks that)
export SIM_LINES=1        # V200SMOOTH: Graph Lines Casio, what the frames are (v200smoothtest checks Smooth)
export SIM_SMOOTHTEXT=0   # V200FONT: Casio's letters on the pages that are read (v200fonttest checks ours)
T0=$(date +%s)
python3 runsuites.py $PICK 6>&- 8>&-
r=0; python3 score.py $SUITES > out/score.txt || r=$?
if [ $r != 0 ] && [ $KIND != named ] && [ -z "$CG_ONCE" ]; then
    # on a busy PC a suite can run out of time: those that failed run once more by themselves, and that is said (CG_ONCE=1: the caller does it)
    BAD=$(awk '/ FAIL: | NO SCORE/ {print $1}' out/score.txt); N=$(echo $BAD | wc -w)
    if [ $N -gt 0 ] && [ $N -le 12 ]; then
        echo "below baseline, once more by themselves: "$BAD
        cp out/cpu.txt out/cpu1.txt; for s in $BAD; do cp out/$s.txt out/$s-first.log; done        # (what they said at first)
        CG_QUICK_JOBS=4 python3 runsuites.py $(python3 groups.py split $BAD) 6>&- 8>&-
        cat out/cpu1.txt >> out/cpu.txt; r=0; python3 score.py $SUITES > out/score.txt || r=$?
        [ $r != 0 ] || { SECOND=" second try: "$(echo $BAD); echo "passed only at the second try: "$BAD; }; fi
fi
CPU=$(awk '{s += $2} END {printf "%d", s}' out/cpu.txt)
[ $r != 0 ] || [ $KIND = named ] || python3 tested.py note $SUITES || true
if [ -n "$CG_TESTED_DIR" ]; then mkdir -p "$CG_TESTED_DIR"
    echo "$(date '+%Y-%m-%d %H:%M') $KIND $(basename "$(cd ../.. && pwd)") suites $(echo $SUITES | wc -w) cpu $CPU clock $(($(date +%s) - T0)) exit $r$SECOND" >> "$CG_TESTED_DIR/runs.log"; fi
# what the suites this change edited say without the OS image, as GitHub will: only told, it fails nothing here (public.py)
[ $KIND != touched ] || [ -n "$CG_ONCE" ] || nice python3 public.py touched $2 6>&- 8>&- || true
# the suites' work folders in out/ (1.4 GB after a full run). A named run leaves them: others may be going on in this folder. CG_KEEP=1: they stay
[ $KIND = named ] || [ -n "$CG_KEEP" ] || find out -mindepth 1 -maxdepth 1 -type d -exec rm -rf {} +
echo "$KIND run: $(echo $SUITES | wc -w) suites, $CPU CPU seconds (out/cpu.txt)"
cat out/score.txt
exit $r
