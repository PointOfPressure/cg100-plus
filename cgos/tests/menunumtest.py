#!/usr/bin/env python3
"""The numbers of the full-screen menus (+ on): Equation, Distribution, Inequality, Formulae and the sciences' lists.
    tests/menunumtest.py [-v]
1. a row's number opens what DOWN to it and EXE open: 1 to 9, 0 the tenth, then A to E with ALPHA;
2. a number past the last row does nothing;
3. every row up to the 15th has its number on it, and none with Show Option Numbers off (its keys still work);
4. + off (SIM_VANILLA=1): the keys do nothing.
Prints 'passed N of M'."""
import io, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM, VERB = '../sim/build/sim', '-v' in sys.argv
KEYS = '1 2 3 4 5 6 7 8 9 0'.split() + ['ALPHA ' + k for k in 'XTT FRAC SQRT POW SQUARE'.split()]
def sim(app, keys, **e):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=dict(env, SIM_APP=app, SIM_TEXTLOG='1', **e))
    return p.returncode, p.stdout
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
C = lambda words: 'HOME CATALOG ' + ' '.join(LET[c] for c in words) + ' '         # HOME's search
# the menu, its app, the keys that open it (+ on), its rows; and + off: the keys, its rows
# (DOWN UP: the simulator started in an app takes that app's own HOME key, pressed first, for the one that opened it)
MENUS = [('Equation', 'equation', 'DOWN UP', 10, 'DOWN UP', 3), ('Distribution', 'dist', 'DOWN UP', None, 'DOWN UP', None),
         ('Degree of Inequality', 'numineq', '', 3, '', 3), ('Type of Inequality', 'numineq', 'EXE', 4, 'EXE', 4),
         ('Formulae', 'os', C('FORMULAE') + 'DOWN EXE', None, None, 0),
         ('Chemistry', 'os', C('CHEMISTRY') + 'EXE', None, None, 0)]
FORM = C('FORMULAE')[5:] + 'DOWN EXE'       # (the constants' own menu is gone: they are in CATALOG)
OFF = 'HOME CATALOG ' + ' '.join(LET[c] for c in 'SHOW OPTION NUMBERS') + ' EXE EXE HOME '
def rows(app, keys):
    """how many rows: DOWN comes round to the first (the frame after as many DOWNs is the first's)"""
    first = sim(app, keys + ' UP DOWN')[1]
    for n in range(2, 40):
        if sim(app, keys + ' UP DOWN' + ' DOWN' * n)[1] == first: return n
def number(app, keys, k, n, **e):
    """is the row's number drawn: k rows down, its left edge (clear of the icons) has both the row's colour and its text's"""
    im = Image.open(io.BytesIO(sim(app, keys + ' DOWN' * k, **e)[1])).convert('RGB')
    y = next(y for y in range(47, 200) if im.getpixel((0, y)) == (0, 0, 0) and im.getpixel((0, y + 10)) == (0, 0, 0))     # (the lit row)
    h = next(h for h in range(10, 60) if im.getpixel((0, y + h)) != (0, 0, 0) or y + h > 214)
    box = im.crop((1, y, 8, y + min(h, 48)))
    return len(set(box.getdata())) > 1
jobs = []
def add(name, f): jobs.append((name, f))
for name, app, keys, n, vkeys, vn in MENUS:
    n = n or rows(app, keys)
    check('%s: its rows are counted' % name, n and n > 1, n)
    for i in range(n):
        k = ' DOWN' * i
        if i < 15:
            add('%s: %s opens row %d' % (name, KEYS[i], i + 1), lambda app=app, keys=keys, i=i, k=k: (lambda a, b: a[0] == 0 and a == b)(sim(app, keys + ' ' + KEYS[i]), sim(app, keys + k + ' EXE')))
            add('%s: not the same as the menu: row %d' % (name, i + 1), lambda app=app, keys=keys, i=i, k=k: sim(app, keys + ' ' + KEYS[i])[1] != sim(app, keys + k)[1])
        add('%s: row %d %s number' % (name, i + 1, 'has a' if i < 15 else 'has no'), lambda app=app, keys=keys, i=i: number(app, keys, i, n) == (i < 15))
    if n < 10: add('%s: %d does nothing' % (name, n + 1), lambda app=app, keys=keys, n=n: sim(app, (keys + ' ' + KEYS[n]).strip())[1] == sim(app, (keys + ' SHIFT SHIFT').strip())[1])
    if vkeys is not None and vn:
        for i in range(vn):
            add('+ off: %s: %s does nothing' % (name, KEYS[i]), lambda app=app, vkeys=vkeys, i=i: sim(app, (vkeys + ' DOWN UP ' + KEYS[i]).strip(), SIM_VANILLA='1')[1] == sim(app, (vkeys + ' DOWN UP').strip(), SIM_VANILLA='1')[1])
add('from HOME: 3 is Distribution, 3 there Poisson', lambda: sim('os', 'HOME 3 3') == sim('os', 'HOME 3 DOWN DOWN EXE') != sim('os', 'HOME 3'))
for i, k in ((0, '1'), (2, '3'), (4, '5')):
    add('Show Option Numbers off: Formulae: no number on row %d' % (i + 1), lambda i=i: not number('os', OFF + FORM, i, 7) if i < 1 else True)
    add('Show Option Numbers off: Formulae: %s still opens' % k, lambda i=i, k=k: sim('os', OFF + FORM + ' ' + k) == sim('os', OFF + FORM + ' DOWN' * i + ' EXE'))
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '6'))) as ex:
    for (name, _), ok in zip(jobs, ex.map(lambda j: j[1](), jobs)): check(name, ok)
print('passed %d of %d' % (passed, total))
