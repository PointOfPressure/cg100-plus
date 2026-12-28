#!/usr/bin/env python3
"""V200EQFAST: the loading bar on the emulated calculator (busy.c work_meter; docs/reports/REPORT-v200eqfast.md).

CG100+ in cgemu, its panel looked at every 5 ms while the work goes on:
1. heavy   a graph, a search or a table of each kind that takes over 0.4 s: the bar comes, only grows, is full with the picture, and goes
2. quick   what is over sooner: never a bar
3. stop    AC, and any key while a graph is drawn: the bar goes with it
4. cost    the same graphs without the bar: not 2 % quicker
5. held    a held arrow: no bar
6. speed   Equation rows: the ms of a drawing, an arrow, a zoom, Trace and Graph Solve, no more than a sixth over what they were
           when this was written (REPORT-v200eqfast.md has them, and main's before)
    python3 tests/v200eqfastemutest.py [-v] [part ...]
Prints 'passed N of M'."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v200eqfast'))
import scratch
import v200animemu as A
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['heavy', 'quick', 'stop', 'cost', 'held', 'speed']
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok and not V else str(why)[:500]), flush=True)


if A.missing():
    print('v200eqfastemutest: not run, no ' + ', '.join(A.missing()))
    print('v200eqfastemutest: passed 0 of 1')
    sys.exit(0)
A.build()
CSV = A.WORK + '/LONG.CSV'
open(CSV, 'w').write(''.join('%.9g,%.9g,%d\n' % ((i * 37 % 211) / 7, 3 + (i * 29 % 97) / 8, i * 53 % 89 + 1) for i in range(999)))
ST = {n: A.installed('lb-' + n, v, files=[(CSV, 'LONG.CSV')]) for n, v in
      (('light', {'ANGLE': 1, 'MENUANIM': 1}), ('still', {'ANGLE': 1, 'MENUANIM': 0}), ('deg', {'ANGLE': 0, 'MENUANIM': 1}), ('dark', {'ANGLE': 1, 'THEME': 23, 'full': 1, 'MENUANIM': 1}))}

NEST = 'SIN COS ' * 4 + 'XTT' + ' RPAR' * 8             # (V103PERF: twice as deep, doubles take half the time)
NEST8 = 'SIN COS ' * 9 + 'XTT' + ' RPAR' * 18
C2 = 'COS XTT RPAR SQUARE SHIFT LPAR SIN ALPHA MINUS RPAR SQUARE'
C2L = C2 + ' PLUS SIN XTT RPAR MINUS SIN XTT RPAR'        # (the same line, more to reckon)
LISTS = '4 TOOLS 6 1 OK OK '
SYM = 'CATALOG UP EXE UP EXE' + ' DOWN' * 5
# name, settings, the keys up to the one that starts the work, that key, ms to look at
HEAVY = [
    ('a graph', 'light', '5 %s EXE %s EXE %s EXE %s EXE %s EXE %s EXE NEXTTAB' % ((NEST8,) * 6), 'EXE', 4000),
    ('an Equation row', 'deg', '5 %s EXE NEXTTAB 2 2' % C2, 'OK', 2500),
    ('... in a dark theme, Full Screen', 'dark', '5 %s EXE %s MINUS 1 EXE NEXTTAB' % (C2L, C2L), 'EXE', 3000),
    ('... animations off', 'still', '5 %s EXE %s MINUS 1 EXE NEXTTAB' % (C2, C2), 'EXE', 3000),
    ('inequalities', 'light', '5 ' + ' '.join('XTT SQUARE PLUS ALPHA MINUS SQUARE %s EXE %d EXE' % (SYM, n) for n in (4, 6, 9)) + ' NEXTTAB', 'EXE', 3000),
    ('a root', 'light', '5 %s EXE NEXTTAB EXE TOOLS 2' % NEST, '1', 4000),
    ('a maximum', 'light', '5 %s EXE NEXTTAB EXE TOOLS 2' % NEST, '2', 4000),
    ('a sine regression of 999', 'light', LISTS + 'OK DOWN OK UP UP OK DOWN DOWN DOWN', 'EXE', 10000),     # (over two minutes: its beginning)
    ('a minimum', 'light', '5 %s EXE NEXTTAB EXE TOOLS 2' % NEST, '3', 4000),
]
QUICK = [
    ('x^2', 'light', '5 XTT SQUARE EXE NEXTTAB', 'EXE', 900),
    ('a circle', 'light', '5 XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 9 EXE NEXTTAB', 'EXE', 900),
    ('the root of 2x-1', 'light', '5 2 XTT MINUS 1 EXE NEXTTAB EXE TOOLS 2', '1', 900),
    ('zoomed', 'light', '5 XTT SQUARE EXE NEXTTAB EXE', 'PLUS', 900),
    ('a table', 'light', '5 XTT SQUARE EXE DOWN DOWN', 'EXE', 900),
    ('a scatter graph of 999', 'light', LISTS + 'OK OK 2 UP', 'EXE', 900),
    ('one-variable statistics of 999, half a second', 'light', LISTS + 'OK UP', 'EXE', 900),
    ('999 binomial probabilities', 'light', '3 OK OK 2 DOWN DOWN 2 EXE 5 EXE 9 9 9 EXE 0 DOT 3 EXE', 'NEXTTAB', 900),
    ('a distribution\'s graph', 'light', '3 EXE DOWN DOWN 4 9 9 9 9 EXE 9 9 9 9 9 EXE DOT 5 EXE DOWN', 'EXE', 900),        # (V103PERF: half the time)
    ('a normal curve', 'light', '3 EXE DOWN', 'EXE', 900),
]


def press(keys): return [x for k in keys.split() for x in ('down=' + k, 'wait=70', 'up=' + k, 'wait=430')]


def lit(path, full):
    """how much of the bar is lit, in thousandths of its track; None: there is none"""
    im = Image.open(path).convert('RGB')
    x0, x1, y = (0, 396, 21) if full else (6, 390, 25)
    row = [im.getpixel((x, y)) for x in range(x0, x1)]
    bare = im.getpixel(((x0 + x1) // 2, y - 4 if not full else y - 4))
    d = [max(abs(a - b) for a, b in zip(p, bare)) for p in row]
    if min(d) < 4: return None                              # (a track is all along it)
    top = max(d)
    if top > 100 and min(d) >= .49 * top: return 1000       # (no track: all lit, though a step of the fade may be half sent)
    # (a picture taken while a row is being sent has the fade's next step in its left part: what is lit in the rest is .5 of that or more, the track .2 at most)
    return 1000 * sum(v > .45 * top for v in d) // len(d) if top > 100 else 0


def look(j, tag, steps=None):
    """what is seen from the key on: [(ms, lit)] for every changed frame"""
    name, st, keys, go, ms = j
    f = '%s/%s-%s' % (A.WORK, tag, re.sub(r'\W+', '-', name))
    o = A.drv('load=' + ST[st], 'wait=300', *press(keys), 'wait=900', 'seqname=' + f, 't0', 'down=' + go, 'trace=5:14', 'up=' + go,
              *(steps or ['trace=%d:%d' % ((5, ms // 5) if ms < 9000 else (30, ms // 30))]))
    fr = [(float(a), p) for a, p in re.findall(r'^T ([\d.]+) lit 1 fnv \w+ (\S+)', o, re.M)]
    return [(t, lit(p, st == 'dark')) for t, p in fr], o


pool = ThreadPoolExecutor(int(os.environ.get('CG_V200EQFAST_JOBS', '10')))
if 'heavy' in PARTS:
    for j, (s, o) in zip(HEAVY, pool.map(lambda j: look(j, 'heavy'), HEAVY)):
        n = 'heavy: ' + j[0]
        b = [(t, v) for t, v in s if v is not None]
        check(n + ': the bar comes', len(b) >= 4 and 'FAULT' not in o, s[-12:] or o[-300:])
        if len(b) < 4: continue
        while len(b) > 1 and not b[-1][1]: b.pop()              # (the last of the fade: hardly there)
        v = [x for _, x in b]
        still = j[1] == 'still'                                 # (the full bar and the picture come together)
        check(n + ': ... after 100 ms, in the first half second', 95 <= b[0][0] <= 520, b[:3])
        check(n + ': ... only grows', all(q >= p - 3 for p, q in zip(v, v[1:])), v)     # (a pixel is 2.6, cut to a whole number: its soft end is read no closer)
        check(n + ': ... begins empty and is full in the end', v[0] < 300 and (still or j[4] == 10000 or v[-1] >= 990), (v[0], v[-1]))
        check(n + ': ... glides', max([q - p for p, q in zip(v, v[1:-1])] or [0]) <= 330, v)
        if j[4] == 10000: continue
        full = next((t for t, x in b if x >= 990), b[-1][0])
        check(n + ': ... does not stand still full', b[-1][0] - full < 330, (full, b[-1]))
        check(n + ': ... on the screen for a quarter of a second', next((t for t, x in s if t > b[-1][0]), 1e9) - b[0][0] >= 240, (b[0], b[-1]))
        check(n + ': ... gone after it', s[-1][1] is None, s[-3:])
if 'quick' in PARTS:
    for j, (s, o) in zip(QUICK, pool.map(lambda j: look(j, 'quick'), QUICK)):
        check('quick: %s: no bar' % j[0], s and all(v is None for _, v in s) and 'FAULT' not in o, [x for x in s if x[1] is not None][:5])
if 'stop' in PARTS:
    J = [(HEAVY[k], key) for k in (0, 1, 2) for key in ('AC', 'RIGHT')]
    for (j, key), (s, o) in zip(J, pool.map(lambda a: look(a[0], 'stop' + a[1], ['trace=5:90', 't0', 'down=' + a[1], 'trace=5:14', 'up=' + a[1], 'trace=5:500']), J)):
        cut = next((i for i in range(1, len(s)) if s[i][0] < s[i - 1][0]), len(s))
        a, b = s[:cut], s[cut:]
        check('stop: %s, %s: the bar was there' % (j[0], key), any(v is not None for _, v in a), a[-4:])
        off = next((t for t, v in b if v is None), 1e9)
        if key == 'AC': check('stop: %s, AC: Break: it is not drawn again' % j[0], not any(v is not None for t, v in b if t > off), b[:12])
        check('stop: %s, %s: it is gone within 50 ms' % (j[0], key), off <= 50, b[:6])
if 'cost' in PARTS:
    d = '%x' % A.sym('wrap_dupdate')
    def cost(a):
        (name, st, keys, go, ms), off = a
        o = A.drv('load=' + ST[st], 'wait=300', *(['poke=%x:01' % A.sym('work_no_bar')] if off else []), *press(keys), 'slice=1', 'bpt=%s:40' % d, 't0', 'down=' + go, 'wait=60', 'up=' + go, 'wait=%d' % ms)
        return [t for _, t in A.hits(('\n' + o)[('\n' + o).rfind('\nt0\n'):], d)]
    J = [(HEAVY[k], off) for k in (0, 1, 2, 3, 4) for off in (False, True)]
    R = list(pool.map(cost, J))
    for k in range(0, len(J), 2):
        a, b = R[k], R[k + 1]
        check('cost: %s: %s ms with the bar, %s without' % (J[k][0][0], a and round(a[0]), b and round(b[0])), a and b and a[0] <= b[0] * 1.02 + 2, (a, b))
if 'held' in PARTS:
    J = [('an Equation row', 'light', '5 %s EXE NEXTTAB EXE' % C2, 'RIGHT', 0)]
    for j, (s, o) in zip(J, pool.map(lambda j: look(j, 'held', ['down=RIGHT', 'trace=5:500', 'up=RIGHT', 'trace=5:300']), J)):
        check('held: %s: no bar' % j[0], len(s) > 10 and all(v is None for _, v in s), [x for x in s if x[1] is not None][:5])
if 'speed' in PARTS:
    d = '%x' % A.sym('wrap_dupdate')
    C3, CIRC = C2.replace('ALPHA MINUS', 'XTT'), 'XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 9'
    ELL = 'ALPHA MINUS SQUARE SHIFT LPAR XTT POW 3 RIGHT MINUS XTT'
    # (Casio's Trigonometric window, y from -270 to 270)
    WIDE = ['poke=%x:%s' % (A.sym(n), v) for n, v in (('gt_ymin', 'c070e00000000000'), ('gt_ymax', '4070e00000000000'), ('gt_yscl', '4056800000000000'))]
    ROWS = [    # what, settings, the row, the keys before, the key, the ms of the first frame, of the exact one after a quick one
        ('cos(x)^2=sin(x)^2: drawn', 'light', C3, None, 'EXE', 140, 0), ('... an arrow', 'light', C3, '', 'RIGHT', 49, 187), ('... zoomed in', 'light', C3, '', 'PLUS', 57, 138),
        ('cos(x)^2=sin(y)^2: drawn', 'light', C2, None, 'EXE', 493, 0), ('... an arrow', 'light', C2, '', 'RIGHT', 68, 547),
        ('... in Degree, 540 by 270: drawn', 'deg', C2, 'wide', 'OK', 659, 0), ('... an arrow', 'deg', C2, 'wide OK', 'RIGHT', 80, 724),
        ('x^2+y^2=9: drawn', 'light', CIRC, None, 'EXE', 152, 0), ('... an arrow', 'light', CIRC, '', 'RIGHT', 34, 194),
        ('... Trace', 'light', CIRC, 'TOOLS', '3', 84, 0), ('... its maximum', 'light', CIRC, 'TOOLS 2', '2', 205, 0), ('... its root', 'light', CIRC, 'TOOLS 2', '1', 75, 0),
        ('y^2=x^3-x: its minimum', 'light', ELL, 'TOOLS 2', '3', 309, 0), ('... where it meets the circle', 'light', ELL + ' EXE ' + CIRC, 'TOOLS 2', '4', 308, 0)]
    def speed(a):
        n, st, row, pre, go, first, exact = a
        s = press('5 %s EXE NEXTTAB' % row)
        if pre is not None and 'wide' in pre: s += press('2 2') + WIDE + (press('OK') + ['wait=9000'] if 'OK' in pre else [])
        elif pre is not None: s += press('EXE') + ['wait=2000'] + press(pre)
        o = A.drv('load=' + ST[st], 'wait=300', *s, 'wait=900', 'slice=1', 'bpt=%s:40' % d, 't0', 'down=' + go, 'wait=60', 'up=' + go, 'wait=2500')
        return [t for _, t in A.hits(('\n' + o)[('\n' + o).rfind('\nt0\n'):], d)]
    for (n, st, row, pre, go, first, exact), t in zip(ROWS, pool.map(speed, ROWS)):
        check('speed: %s: %s ms (%d)' % (n, t and round(t[0]), first), t and t[0] <= first * 7 / 6 + 5, t)
        if exact: check('speed: %s: ... the exact picture after %s ms (%d)' % (n, len(t) > 1 and round(t[1]), exact), len(t) > 1 and t[1] <= exact * 7 / 6 + 5, t)
print('v200eqfastemutest: passed %d of %d' % (passed, total))
