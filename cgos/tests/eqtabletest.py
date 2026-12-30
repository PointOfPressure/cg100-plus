#!/usr/bin/env python3
"""Equation rows of Graph&Table (x^2+y^2=9) in the Table, Trace anywhere on them, and long ones.

1. values  each y in the Table, by the big number of the lit cell (ten digits), against the roots NumPy or the formula gives at that x
2. cells   how many columns; an empty cell where there are fewer y's, ERROR where there is none; beside a y= row; no y: says so;
           Graph Points draws a point for each y; with the + off the row is the OS's
3. trace   starts on a curve that is not in the middle column (x^2-y^2=1, a circle to the side); X: goes to the curve at any x
4. long    an equation too long for the boxes of ev_box draws what the short one with the same curve draws, near enough
    python3 tests/eqtabletest.py [-v]
Prints 'passed N of M'."""
import io, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('SIM', '../sim/build/sim')
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))


def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='gt', SIM_TEXTLOG='1', SIM_RAD='1', **env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    segs = [[]]
    for l in p.stderr.decode('latin-1').splitlines():
        if l.startswith('KEY '): segs.append([])
        elif l.startswith('TEXT '):
            f = l.split(' ', 3)
            segs[-1].append((int(f[1]), int(f[2]), re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), f[3] if len(f) > 3 else '')))
    return p.stdout, segs


X, Y, EQ, DRAW = 'XTT', 'ALPHA MINUS', 'SHIFT LPAR', ' EXE NEXTTAB OK'
XX, YY = X + ' SQUARE', Y + ' SQUARE'
TABLE = DRAW + ' NEXTTAB'
CIRCLE = XX + ' PLUS ' + YY + ' ' + EQ + ' 9'


def num(t):
    t = t.replace('\x87', '-')
    m = re.fullmatch(r'(-?[\d.]+)\xe6\xfc\xe6([\xfd\xfe])((?:\xe5[\xc0-\xc9])+)', t)       # x10 and a small exponent
    if m: return float(m.group(1)) * 10 ** ((1 if m.group(2) == '\xfd' else -1) * int(''.join(chr(ord(c) - 0xc0 + 48) for c in m.group(3)[1::2])))
    return float(t) if re.fullmatch(r'-?\d*\.?\d+', t) else t


def big(seg):               # the lit cell's value in full: the last text at the bottom right, above the tab bar
    t = [s for x, y, s in seg if y == 168]
    return num(t[-1]) if t else None


def cells(seg):             # the 4 rows of the table as drawn: {y: [texts]}
    out = {}
    for x, y, s in seg:
        if y in (78, 102, 126, 150): out.setdefault(y, []).append((x, s))
    return [[s for x, s in sorted(out.get(y, []))] for y in (78, 102, 126, 150)]


def roots(p):               # the real roots of a polynomial, top first, a double one once
    r = sorted((z.real for z in np.roots(p) if abs(z.imag) < 1e-6), reverse=True)
    r = [round(v, 6) if np.polyval(p, round(v, 6)) == 0 else v for v in r]      # (a double root comes out to 8 digits)
    return [v for i, v in enumerate(r) if not i or r[i - 1] - v > 1e-5]


#---- values: x = 1 2 3 4 5 --------------------------------------------------------------------------------------------
def near0(ys): return sorted(sorted(ys, key=abs)[:4], reverse=True)
CASES = [
    ('x^2+y^2=9', CIRCLE, lambda x: roots([1, 0, x * x - 9])),
    ('x^2+y^2=1000000', XX + ' PLUS ' + YY + ' ' + EQ + ' 1 0 0 0 0 0 0', lambda x: [math.sqrt(1e6 - x * x), -math.sqrt(1e6 - x * x)]),
    ('xy=1', X + ' ' + Y + ' ' + EQ + ' 1', lambda x: [1 / x]),
    ('3x+2y=6', '3 ' + X + ' PLUS 2 ' + Y + ' ' + EQ + ' 6', lambda x: [(6 - 3 * x) / 2]),
    ('x^2+xy+y^2=7', XX + ' PLUS ' + X + ' ' + Y + ' PLUS ' + YY + ' ' + EQ + ' 7', lambda x: roots([1, x, x * x - 7])),
    ('y^3-3y=x-2', Y + ' POW 3 RIGHT MINUS 3 ' + Y + ' ' + EQ + ' ' + X + ' MINUS 2', lambda x: roots([1, 0, -3, 2 - x])),
    ('y^4-5y^2+4=x-1', Y + ' POW 4 RIGHT MINUS 5 ' + YY + ' PLUS 4 ' + EQ + ' ' + X + ' MINUS 1', lambda x: roots([1, 0, -5, 0, 5 - x])),
    ('xy^5+y=10', X + ' ' + Y + ' POW 5 RIGHT PLUS ' + Y + ' ' + EQ + ' 1 0', lambda x: roots([x, 0, 0, 0, 1, -10])),
    ('(y-1)^4=x-1', 'LPAR ' + Y + ' MINUS 1 RPAR POW 4 RIGHT ' + EQ + ' ' + X + ' MINUS 1', lambda x: [1 + (x - 1) ** .25, 1 - (x - 1) ** .25][:1 + (x > 1)]),
    ('ln y=5x', 'SHIFT EXP ' + Y + ' RPAR ' + EQ + ' 5 ' + X, lambda x: [math.exp(5 * x)]),
    ('sin y=x-1', 'SIN ' + Y + ' RPAR ' + EQ + ' ' + X + ' MINUS 1', lambda x: near0([2 * math.pi * k + s for k in range(-4, 5) for s in {math.asin(x - 1), math.pi - math.asin(x - 1)}]) if x <= 2 else []),
    ('sin(2pi y)=x-3', 'SIN 2 SHIFT 7 ' + Y + ' RPAR ' + EQ + ' ' + X + ' MINUS 3', lambda x: None if abs(x - 3) == 0 or abs(x - 3) == 1 else []),
    ('y+1/y=x+1', Y + ' PLUS FRAC 1 DOWN ' + Y + ' RIGHT ' + EQ + ' ' + X + ' PLUS 1', lambda x: roots([1, -x - 1, 1])),
    ('1/y=x-3 (no pole taken for a y)', 'FRAC 1 DOWN ' + Y + ' RIGHT ' + EQ + ' ' + X + ' MINUS 3', lambda x: [1 / (x - 3)] if x != 3 else []),
    ('x^y=8', X + ' POW ' + Y + ' RIGHT ' + EQ + ' 8', lambda x: [math.log(8) / math.log(x)] if x > 1 else []),
    ('e^y+y=x', 'EXP ' + Y + ' RIGHT PLUS ' + Y + ' ' + EQ + ' ' + X + ' PLUS 0 ' + X + ' ' + Y, None),
    ('x^2+y^2<=9: the edge', None, lambda x: roots([1, 0, x * x - 9])),
]
def lambertish(x):          # e^y + y = x by Newton
    y = 0.
    for _ in range(60): y -= (math.exp(y) + y - x) / (math.exp(y) + 1)
    return [y]
def table(case):
    name, keys, f = case
    if keys is None: keys = CIRCLE + ' EXE UP TOOLS 2 5 BACK DOWN'
    f = f or lambertish
    cols, out = max(len(f(x) or []) for x in (1, 2, 3, 4, 5)), {}
    for c in range(1, max(cols, 1) + 1):
        _, s = run(keys + (' EXE' if 'TOOLS' not in keys else '') + ' DOWN DOWN OK' + ' RIGHT' * c + ' DOWN' * 4, SIM_SLOW='1')
        for r in range(5): out[r + 1, c] = big(s[-5 + r])
    return name, f, cols, out
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 4)))
for name, f, cols, got in pool.map(table, CASES):
    for x in (1, 2, 3, 4, 5):
        want = f(x)
        if want is None: continue
        have = [got[x, c] for c in range(1, max(cols, 1) + 1)]
        full = want + [None if want else 'ERROR'] * (max(cols, 1) - len(want))
        ok = all(((h in (None, '')) if w is None else h == w if isinstance(w, str) else isinstance(h, float) and abs(h - w) <= 2e-9 * max(1, abs(w)))
                 for h, w in zip(have, full))
        check('values: %s at x=%d' % (name, x), ok, (have, full))

#---- cells ------------------------------------------------------------------------------------------------------------
_, s = run(CIRCLE + TABLE)
c = cells(s[-1])
check('cells: two columns of y beside x', [len(r) for r in c[:2]] == [3, 3] and c[0][0] == '1' and c[0][1].startswith('2.828') and c[0][2].startswith('\x872.82'), c)
check('cells: x=3: one y, the second cell empty', c[2][:2] == ['3', '0'] and [t for t in c[2][2:] if t] == [], c[2])
check('cells: x=4: ERROR in both', c[3] == ['4', 'ERROR', 'ERROR'], c[3])
check('cells: the columns say Eq1', sum(t == 'Eq1' for _, y, t in s[-1] if y == 48) == 2, s[-1])
_, s = run(CIRCLE + ' EXE ' + X + TABLE)
check('cells: a y= row beside it keeps its own', [r[-1] for r in cells(s[-1])] == ['1', '2', '3', '4'], cells(s[-1]))
_, s = run(XX + ' ' + EQ + ' 4' + TABLE)
check('cells: x^2=4 has no y: says so', any('It has no y for a table' in t for _, _, t in s[-1]), s[-1][-3:])
def ink(ppm, rgb=(0, 0, 248)):
    im = np.asarray(Image.open(io.BytesIO(ppm)).convert('RGB')).astype(int)
    return (np.abs(im - rgb).sum(-1) < 40)
p, _ = run(CIRCLE + TABLE + ' OK OK')
m = ink(p)
at = [(3 + (x + 6.3) * 30, 213 - (y + 3.1) * 30) for x, y in ((1, 8 ** .5), (2, 5 ** .5), (2, -5 ** .5))]
check('cells: Graph Points: a point for each y', all(m[round(v), round(u)] for u, v in at) and 20 < m[27:190].sum() < 40, m[27:190].sum())
_, s = run(CIRCLE + TABLE, SIM_VANILLA='1')
check('cells: + off: no Equation row', not any('Eq1' in t for q in s for _, _, t in q))

#---- trace ------------------------------------------------------------------------------------------------------------
def at_now(seg):
    x = [num(t[2:]) for _, _, t in seg if t.startswith('X=')]
    y = [num(t[2:]) for _, _, t in seg if t.startswith('Y=')]
    return (x[-1], y[-1]) if x and y else (None, None)
HYP = XX + ' MINUS ' + YY + ' ' + EQ + ' 1'
for name, k, f, in_y in (('x^2-y^2=1', HYP, lambda x, y: x * x - y * y - 1, 3.1), ('xy=1', X + ' ' + Y + ' ' + EQ + ' 1', lambda x, y: x * y - 1, 3.1),
                         ('(x-4)^2+y^2=1', 'LPAR ' + X + ' MINUS 4 RPAR SQUARE PLUS ' + YY + ' ' + EQ + ' 1', lambda x, y: (x - 4) ** 2 + y * y - 1, 3.1)):
    x, y = at_now(run(k + DRAW + ' TOOLS 3')[1][-1])
    check('trace: %s: starts on the curve, in the window' % name, isinstance(x, float) and isinstance(y, float) and abs(f(x, y)) < 1e-7 and abs(x) <= 6.3 and abs(y) <= in_y, (x, y))
for name, k, x, want in (('the circle', CIRCLE, 2, 5 ** .5), ('the hyperbola\'s other branch', HYP, 3, 8 ** .5)):
    got = at_now(run(k + DRAW + ' TOOLS 3 %d EXE' % x)[1][-1])
    check('trace: X: %d on %s' % (x, name), got[0] == x and isinstance(got[1], float) and abs(abs(got[1]) - want) < 1e-8, got)
_, s = run(CIRCLE + DRAW + ' TOOLS 3 5 EXE')
check('trace: X: 5, where the circle is not: says so', any('No points found' in t for _, _, t in s[-1]), s[-1][-3:])

#---- long ones --------------------------------------------------------------------------------------------------------
for n in (8, 14, 20, 30, 45):
    a = ink(run(' PLUS '.join([XX + ' ' + YY] * n) + ' ' + EQ + ' ' + ' '.join(str(4 * n)) + DRAW)[0])[27:190]
    b = ink(run(XX + ' ' + YY + ' ' + EQ + ' 4' + DRAW)[0])[27:190]
    check('long: x^2y^2 %d times = %d: the short one\'s curve' % (n, 4 * n), b.sum() > 500 and (a != b).mean() < .004, (a.sum(), b.sum(), (a != b).sum()))
for n in (14, 30):          # two branches a few dots apart: no false end, down to the plot's edge
    a = ink(run(' PLUS '.join([XX + ' ' + YY] * n) + ' ' + EQ + ' 4' + DRAW)[0])
    cols = [a[115:127, u].any() for u in range(330, 378)]
    ends = [u for u in range(200, 330) if a[113:128, u].all()]
    check('long: %dx^2y^2=4 goes on to the edge' % n, all(cols) and not ends, (cols, ends))
print('passed %d of %d' % (passed, total))
