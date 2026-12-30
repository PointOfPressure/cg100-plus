#!/usr/bin/env python3
"""MEMKEEP: memory that is kept after use, in the simulator with malloc counted (its objects linked again with a counter): the same keys over and
over from HOME, through Calculate's Working, graphs, statistics, Further Maths' and Physics' forms, Python with a drawing, geometry, settings. What is
still held at the end may grow until the history is full (30 answers), and not after that; and the history has no memory it does not use.
    tests/memkeeptest.py [-v]
What the calculator does when its heap is short is partstest.py's. Prints 'passed N of M'."""
import scratch
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(HERE, '..', 'sim', 'build')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

COUNTER = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <malloc.h>
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void *__real_realloc(void *, size_t); void __real_free(void *);
static long live;                       /* (as malloc_usable_size counts it) */
static void end(void) { fprintf(stderr, "LIVE %ld\n", live); }
static void *in(void *p) { static int on; if(!on) { on = 1; atexit(end); } if(p) live += malloc_usable_size(p); return p; }
void *__wrap_malloc(size_t n) { return in(__real_malloc(n)); }
void *__wrap_calloc(size_t a, size_t n) { return in(__real_calloc(a, n)); }
void *__wrap_realloc(void *o, size_t n) { long had = o ? malloc_usable_size(o) : 0; void *p = __real_realloc(o, n); if(p || !n) live -= had; return in(p); }
void __wrap_free(void *p) { if(p) live -= malloc_usable_size(p); __real_free(p); }
'''
SIM, src = scratch.path('simlive'), scratch.path('counter.c')
open(src, 'w').write(COUNTER)
objs = [o for d in ('obj', 'objpy', 'objpy129') for o in sorted(glob.glob(os.path.join(OBJ, d, '*.o')))] + [os.path.join(OBJ, 'assets.o')]
subprocess.run(['gcc', '-O1', '-w', '-o', SIM, src] + ['-Wl,--wrap=' + f for f in ('os_text', 'm2_draw', 'm2_draw_color', 'malloc', 'calloc', 'realloc', 'free')] + objs + ['-lm'])
if not os.path.exists(SIM): sys.exit('the simulator did not link')
def live(keys, times):
    st = scratch.path('store%d-%d' % (hash(keys) & 0xffffffff, times))
    os.makedirs(st, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    p = subprocess.run([SIM] + (keys + ' HOME HOME BACK BACK HOME').split() * times, env=dict(env, SIM_APP='os', SIM_STORE=st), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=200)
    t = [l for l in p.stderr.decode('latin1').splitlines() if l.startswith('LIVE ')]
    return int(t[-1][5:]) if t and not p.returncode else -1

WORKING = '1 SHIFT CATALOG MUL DIV XTT DIV COS 9 8 XTT 6 MINUS DOT 4 9 COS 8 DIV EXE XTT SQUARE PLUS 2 ALPHA MINUS POW 3 RIGHT MINUS 4 XTT ALPHA MINUS SHIFT LPAR 0 EXE'
KEYS = {'Calculate, Working': WORKING, 'Calculate, sums': '1 1 PLUS 2 EXE 3 FRAC 4 EXE', 'an equation': '2 DOWN OK 1 EXE 2 EXE', 'a graph': '5 XTT SQUARE MINUS 2 EXE NEXTTAB OK TOOLS 3 1',
        'statistics': '4 1 EXE 2 EXE 4 EXE RIGHT 3 EXE 5 EXE 8 EXE NEXTTAB OK 2 NEXTTAB', 'Python': 'POW NEXTTAB VARIABLE 2 1 COMMA 2 RIGHT 3 EXE', 'geometry': 'COMMA TOOLS 3 1',
        'Question': 'ALPHA 7 DOWN OK OK 2 EXE 3 EXE 4 EXE NEXTTAB', 'the search': 'CATALOG COS 9 7 7 EXE', 'the themes': 'TAN DOWN DOWN DOWN DOWN OK DOWN OK DOWN DOWN BACK'}
TIMES = (1, 35, 70)                     # (Python's Shell keeps its last 200 lines, some more each time)
with ThreadPoolExecutor(int(os.environ.get('CG_JOBS', 4))) as ex: got = dict(zip([(k, n) for k in KEYS for n in TIMES], ex.map(lambda a: live(KEYS[a[0]], a[1]), [(k, n) for k in KEYS for n in TIMES])))
for k in KEYS:
    a, b, c = (got[k, n] for n in TIMES)
    check('%s: %d times over holds no more than %d times' % (k, TIMES[2], TIMES[1]), 0 < c <= b + 12288 and b > 0, (a, b, c))
full = got['Calculate, Working', 35]
check('30 answers with their Working are held without empty places', 0 < full < 900000, full)      # (1,142,000 before; a PC's lines are twice the calculator's)
print('passed %d of %d' % (passed, total))
