#!/usr/bin/env python3
"""V210FONTS: every row of Display Settings > Fonts on Smooth, in the emulated calculator with every part installed: each key's picture is on the
panel in 50 ms while a line is typed, what is on the panel is what the simulator draws, no request for memory got nothing. The same with Typing Size: Small.
    tests/v210fontsemutest.py [-v]          docs/reports/REPORT-v210fonts.md"""
import scratch
import io, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
os.environ['CG_V200ANIM_WORK'] = os.path.join(HERE, 'out', 'v210fonts')
from PIL import Image, ImageChops
import v210perfemu as V
P, A, VERB = V.P, V.A, '-v' in sys.argv
if A.missing(): sys.exit('needs: %s' % A.missing())
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:500]))

SMOOTH = {'MENUANIM': 0, 'CARET': 0, 'CARETBLINK': 0, 'SMOOTHALL': 1, 'FONTBAR': 1, 'FONTFORM': 1, 'SMOOTHTEXT': 1, 'TEXTYPE': 2, 'full': 1}
P.SETS['fonts'] = SMOOTH
P.SETS['fontsmall'] = dict(SMOOTH, TYPESIZE=1)
ALL = {'fonts': '111120', 'fontsmall': '111121'}
QUAD = 'FRAC MINUS 5 PLUS SQRT 5 SQUARE MINUS 4 MUL 2 MUL 3 DOWN 2 MUL 2'
JOBS = {
    'the first key': ('', '1'),
    'typing': ('1 1 PLUS 2 EXE', '1 PLUS 2 FRAC 3 RIGHT LEFT DEL EXE UP DOWN SQRT'),
    'the formula three times': ('1 %s EXE %s EXE %s' % (QUAD, QUAD, QUAD), '5 LEFT DEL RIGHT PLUS 1 EXE'),
    'a long line': ('1 ' + '1 2 3 PLUS ' * 12, '4 LEFT DEL MUL SQUARE EXE'),
    'an integral': ('1 CATALOG 2 3 XTT SQUARE SIN XTT RPAR RIGHT 0 RIGHT', '1 RIGHT MUL 2 LEFT'),
    'Graph&Table': ('5 XTT SQUARE MINUS 3 XTT EXE 1 FRAC XTT EXE', '2 XTT SQUARE EXE UP'),
    'Recursion': ('7', '2 MUL 3 EXE'),
}
V.SCREENS.update(JOBS)
STATE = {k: V.state(k) for k in ALL}
def shot(a):
    n, look = a
    s = STATE[look]
    f = '%s/%s-%s.png' % (A.WORK, look, n.replace(' ', '-').replace('&', ''))
    ks = (JOBS[n][0] + ' ' + JOBS[n][1]).split()
    A.drv('load=' + s, 'wait=3000', *[x for k in ks for x in P.tap(k)], 'wait=1500', 'shot=' + f)
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    r = subprocess.run(['../sim/build/sim'] + ks, env=dict(e, SIM_APP='os', SIM_FULL='1', SIM_FONTS=ALL[look]), capture_output=True, timeout=120)
    a, b = Image.open(f).convert('RGB'), Image.open(io.BytesIO(r.stdout)).convert('RGB')
    d = ImageChops.difference(*[i.crop((6, 24, 384, 190) if i.width == 396 else (0, 24, 378, 190)) for i in (a, b)]).getbbox()
    return f, not d or (d[2] - d[0] <= 3 and d[3] - d[1] <= 30)     # (the cursor: it blinks here)
for s in STATE.values(): V.heap_at(s)
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 6))) as pool:
    DO = [(n, l) for l in ALL for n in JOBS]
    t = pool.map(lambda a: V.keys(a[0], STATE[a[1]]), DO)
    p = pool.map(shot, DO)
    m = pool.map(lambda a: V.low(a[0], STATE[a[1]]), DO)
    for (n, l), ks, (f, ok), low in zip(DO, t, p, m):
        slow = [(d['key'], round(V.settled(d))) for d in ks if not 0 < V.settled(d) <= 50]
        n = '%s, %s' % (('Normal', 'Small')[l == 'fontsmall'], n)
        check('%s: each key in 50 ms' % n, len(ks) == len(JOBS[n.split(', ', 1)[1]][1].split()) and not slow, slow or max(round(V.settled(d)) for d in ks))
        check('%s: as in the simulator' % n, ok, f)
        check('%s: memory for all of it' % n, low and not any(x[4] for x in low), low[-1:])
print('v210fontsemutest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
