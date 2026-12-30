#!/usr/bin/env python3
"""V210CAS: a CAS page on the calculator build in cgemu, with giac from its own file: how long a sum takes from opening its page to its
frame, what memory and stack it takes, AC in the middle of a long one, giac's file missing. (cgemu has no caches or bus waits: a real
calculator is some 2 times slower.) What the answers are: v210castest.py.
    python3 tests/v210casemutest.py [-v]"""
import os, re, struct, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(HERE, 'out'), 'casemu')
import partfiles
import v200animemu as A
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


need = A.missing() + [p for p in (partfiles.GIAC_FILE,) if not os.path.exists(p)]
if need: print('needs: %s' % need); sys.exit(1)
A.build()


def sym(n):
    try: return A.sym(n)
    except KeyError: return next(v for k, v in A._sym[A.ELF].items() if k.startswith(n + '.'))


UP, MEM = '%x' % A.sym('dupdate'), sym('giac_mem')
keys = lambda s, w=700: [x for k in s.split() for x in ('press=' + k, 'wait=%d' % w)]


def page(name, lines, wait=20000, ac=0, giac=True):
    """(ms until the page is there, all of it in one frame, giac_mem, the log). ac: AC is tapped that long after"""
    put = os.path.join(A.WORK, name + '.md')
    open(put, 'w').write('= letters\n' + ''.join('= %s\n' % l for l in lines))
    st = A.installed('cas_' + name, {'CASHOME': 1}, files=((put, 'My files\\P.md'),) + (((partfiles.GIAC_FILE, '.CGGIAC.CGP'),) if giac else ()))
    s = ['down=AC', 'wait=60', 'up=AC'] if ac else []
    o = A.drv('load=' + st, *keys('CATALOG 7 MINUS OK', 900), 'slice=5', 'bpt=%s:200' % UP, 't0', 'down=OK', 'wait=60', 'up=OK', 'wait=%d' % (ac or 10), *s, 'wait=%d' % wait,
              'shot=%s/%s.png' % (A.WORK, name), 'peek=%x:64' % MEM)
    t = [t for _, t in A.hits(('\n' + o)[('\n' + o).rfind('\nt0\n'):], UP)]
    t = [x for x in t if x < wait]
    m = re.search(r'^peek %x ((?:\w\w ?)+)' % MEM, o, re.M)
    return t[0] if t else 0, struct.unpack('>16I', bytes.fromhex(m[1].replace(' ', ''))) if m else [0] * 16, o


ASKED, MOST, SP, LOW = 1, 3, 14, 15
TEN = ['simplify(2+2)', 'integrate(x^2*exp(x),x)', 'solve(x^2=B,x)', 'laplace(sin(3*T),T,S)', 'diff(x^x,x)', 'limit(sin(x)/x,x,0)', 'expand((x+A)^5)', 'sum(K^2,K,1,N)', 'factor(x^4-1)', 'solve(x^2>4,x)']
JOBS = {'sum': (['x+x'], 1000), 'solve': (['solve(x^2-5x+6=0,x)'], 1000), 'integral': (['integrate(x^2*exp(x),x)'], 1200), 'matrix': (['eigenvectors([[4,1],[2,3]])'], 1000), 'inequality': (['solve(x^2>4,x)'], 1500),
        'laplace': (['laplace(sin(3*T),T,S)'], 2500), 'trig': (['solve(2sin(x)^2+3cos(x)=3,x)'], 9000), 'ode': (["desolve(Y''+2Y'+5Y=sin(x),x,Y)"], 11000), 'ten': (TEN, 6500)}
with ThreadPoolExecutor(4) as pool:
    R = {n: pool.submit(page, n, *a) for n, a in {k: (l,) for k, (l, _) in JOBS.items()}.items()}
    AC = pool.submit(page, 'ac', ["desolve(Y''+2Y'+5Y=sin(x),x,Y)", 'x+x'], 12000, 1500)
    NO = pool.submit(page, 'nogiac', ['laplace(sin(3*T),T,S)', 'expand((x+1)^2)'], 6000, 0, False)
    for n, (l, most) in JOBS.items():
        t, m, o = R[n].result()
        check('%s: there in %.1f s' % (n, most / 1000), 0 < t < most and 'FAULT' not in o and m[ASKED], '%.0f ms, asked %d, %d KB, %d bytes of stack' % (t, m[ASKED], m[MOST] >> 10, m[SP] - m[LOW]))
        check('%s: giac takes 1 MB at most, 32 KB of stack' % n, 0 < m[MOST] <= 1 << 20 and 0 < m[SP] - m[LOW] < 32 << 10, m)
    t, m, o = AC.result()
    check('AC in the middle of a sum of 8 s: the page is there within half a second', 1500 < t < 2100 and 'FAULT' not in o, '%.0f ms' % t)
    t, m, o = NO.result()
    check('without CGGIAC.CGP: the page opens, at once', 0 < t < 1500 and not m[ASKED] and 'FAULT' not in o, (t, m[ASKED]))
print('v210casemutest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
