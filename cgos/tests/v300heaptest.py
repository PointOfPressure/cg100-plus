#!/usr/bin/env python3
"""V300HEAP: memory does not depend on where things happen to lie (docs/reports/REPORT-v300heap.md). The two long walks that each failed by a few KB
of layout, every screen twice and then a script (v210perftest, leak) and ten minutes of keys with all animations on (v210animmemtest), each eight
times with blocks of another size taken before it, which never go again and move all that comes after them (heapmap.pads):

script  a Python script gets its whole megabyte both times, and no request got nothing
walk    everything v210animmemtest asks: the animations have their frame on every screen, the power-off plays, no request got nothing

    tests/v300heaptest.py [script|walk] [BYTES ...] [-v]"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v300heap'))
import v210perfemu as Q                                 # noqa: E402
if Q.A.missing(): print('needs: %s' % Q.A.missing()); print('v300heaptest: passed 0 of 0'); sys.exit(0)
import v210animmemtest as W                             # noqa: E402
import heapmap as H                                     # noqa: E402
SIZES = [1024, 2500, 4096, 7004, 12288, 18000, 25004, 32768]
args = [a for a in sys.argv[1:] if a[0] != '-']
sizes = [int(a) for a in args if a.isdigit()] or SIZES
kinds = [a for a in args if not a.isdigit()] or ['script', 'walk']
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': %s' % (why,)))


def run(job):
    kind, n = job
    # (a block that was not given moves nothing: the driver says what a call returned)
    return Q.mixed(oled, *H.pads(n)) if kind == 'script' else W.walk('light', *H.pads(n), tag='pad%d' % n)


oled = Q.state('oled')
W.state('light')
jobs = [(k, n) for k in kinds for n in sizes]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8))) as ex:
    for (k, n), r in zip(jobs, ex.map(run, jobs)):
        if k == 'script':
            v, o = r
            check('script, %d bytes: a megabyte both times, nothing refused' % n, v == [1 << 20, 1 << 20, 0], v)
        else:
            o, had = r, (W.passed, W.total)
            W.judge('light', o, 'pad%d' % n)
            check('walk, %d bytes: %s' % (n, 'all of it'), W.total - had[1] > 80 and W.passed - had[0] == W.total - had[1], '%d of %d' % (W.passed - had[0], W.total - had[1]))
        got = H.padded(o)
        check('%s, %d bytes: they were taken' % (k, n), len(got) == (3 if n <= 12288 else 2) and all(got), got)
print('v300heaptest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
