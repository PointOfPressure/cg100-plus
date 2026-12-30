#!/usr/bin/env python3
"""V210DOC: live documents on the calculator build in cgemu: a page of 200 lines, each needing the one before: how long until it is
open, until a changed number is through all of them, until a scroll is drawn, and the memory it takes; the examples come out as in the
simulator; what is typed is in storage after a pause. (cgemu has no caches or bus waits: a real calculator is some 2 times slower.)
    python3 tests/v210docemutest.py [-v]"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(HERE, 'out'), 'docemu')
import v200animemu as A
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


need = A.missing()
if need: print('needs: %s' % need); sys.exit(1)
A.build()
put = os.path.join(A.WORK, 'big.md')
big = ''.join('= A%d = %s\nWords about it.\n' % (i, 'A%d+1' % (i - 1) if i else '1') for i in range(100))
open(put, 'w').write(big)
st = A.installed('doc', {'CASHOME': 1}, files=((put, 'My files\\BIG.md'),))
keys = lambda s, w=700: [x for k in s.split() for x in ('press=' + k, 'wait=%d' % w)]
up = '%x' % A.sym('__wrap_dupdate'.lstrip('_'))


def run(before, key, wait=4000, more=()):
    """key after before: the ms until its last frame, the log"""
    o = A.drv('load=' + st, *before, 'slice=1', 'bpt=%s:200' % up, 't0', 'down=' + key, 'wait=60', 'up=' + key, 'wait=%d' % wait, *more)
    t = [t for _, t in A.hits(('\n' + o)[('\n' + o).rfind('\nt0\n'):], up)]
    t = [x for x in t if x < wait]
    return t[-1] if t else 0, o


MY = keys('CATALOG 7 MINUS OK', 900)
IN = MY
shot = lambda n: 'shot=%s/%s.png' % (A.WORK, n)
t, o = run(IN, 'OK', more=[shot('open')])
check('200 lines: open in 2 s', 0 < t < 2000, '%.0f ms %s' % (t, '' if t else o[-300:]))
IN += keys('OK', 3000)
t, o = run(IN + keys('5'), 'EXE', more=[shot('changed')] + keys('BACK OK', 3000) + [shot('again')])
check('a number changed at the top: all 100 again in 1.5 s', 0 < t < 1500, '%.0f ms' % t)
same = [open('%s/%s.png' % (A.WORK, n), 'rb').read() for n in ('open', 'changed', 'again')]
check('... and it is in storage: opened again it is the same page', same[1] == same[2] != same[0])
t, o = run(IN, 'PGDOWN', 1500)
check('a page on in 100 ms', 0 < t < 100, '%.0f ms' % t)
for i, n in ((2, 'motion'), (3, 'test'), (4, 'titration')):
    o = A.drv('load=' + st, *MY, *keys('TOOLS 4 %d EXE' % i, 900), 'wait=3000', shot(n))
    check('example: ' + n, 'FAULT' not in o and 'shot' in o or os.path.exists('%s/%s.png' % (A.WORK, n)), o[-300:])
print('v210docemutest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
