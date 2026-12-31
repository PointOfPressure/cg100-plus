#!/usr/bin/env python3
"""V210HINT: the grey "TOOLS: Working" under an answer (Sayer, 29 Dec: "it looks ugly ... atleast make it toggleable"; asked for on Discord, 27 Dec).

System > CG100+ > TOOLS Hints: Until Used (as it starts): it is there until Working was opened from TOOLS once, then never again, also after the end;
On: always; Off: never. In Calculate, Equation, Solver and the subjects' forms alike; Working itself is where it was.
    python3 tests/v210hinttest.py [-v]          Prints 'passed N of M'."""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
import scratch
from onbcfg import settings
SIM = os.environ.get('SIM', '../sim/build/sim')
V = '-v' in sys.argv
passed = total = 0
HINT = 'TOOLS: Working'


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))


def texts(keys, d=None, **e):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_RAD='1', SIM_HOMEQ='0', SIM_TEXTLOG='1', **({'SIM_STORE': d} if d else {}), **{k: str(v) for k, v in e.items()})
    s = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=300).stderr.decode('latin-1')
    return re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', s[s.rfind('KEY '):], re.M)


K = {'Calculate': '1 SHIFT CATALOG EXP XTT SQRT DIV 9 6 DOWN EXE 4 XTT POW 3 RIGHT PLUS 8 XTT SQUARE PLUS 1 1 XTT PLUS 4 COMMA 2 XTT PLUS 1 EXE',
     'Solver': '2 DOWN DOWN EXE 8 0 ALPHA LPAR SHIFT LPAR 4 MUL 8 0 ALPHA LPAR SQUARE EXE NEXTTAB',
     'Polynomial': '2 DOWN EXE EXE 1 EXE MINUS 5 EXE 6 EXE EXE',
     'a form': '1 SHIFT CATALOG COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT EXE DOWN DOWN 2 EXE 3 EXE 5 EXE EXE EXE EXE EXE EXE EXE'}
if '--probe' in sys.argv:
    for n, k in K.items(): print(n, texts(k)[-14:])
    sys.exit()
for n, k in K.items():
    if n == 'a form':       # (a form's answer has its own row for it: no hint, whatever the setting)
        for t, more, d in (('there', '', {}), ('On', '', {'SIM_TOOLHINT': 1}), ('Off', '', {'SIM_TOOLHINT': 2}), ('TOOLS and back', ' TOOLS BACK', {})):
            b = texts(k + more, **d)
            check('%s: %s: the row Show Working' % (n, t), 'Show Working' in b, b)
            check('%s: %s: no hint as well' % (n, t), HINT not in b, b)
        continue
    a, on, off, v = texts(k), texts(k, SIM_TOOLHINT=1), texts(k, SIM_TOOLHINT=2), texts(k, SIM_VANILLA=1)
    check(n + ': there at first', HINT in a, a)
    check(n + ': On', on == a, on)
    check(n + ': Off: gone, the rest stays', HINT not in off and set(a) - set(off) == {HINT}, set(a) ^ set(off))
    check(n + ': not there with the + off', HINT not in v, v)
    w, w2 = texts(k + ' TOOLS EXE'), texts(k + ' TOOLS EXE', SIM_TOOLHINT=2)
    check(n + ': TOOLS, EXE: Working, with the hint or without', w == w2 and any(x.startswith('Working') for x in w), w)
    b = texts(k + ' TOOLS EXE BACK')
    check(n + ': gone once Working was opened from TOOLS', HINT not in b and set(off) <= set(b), b)
    b = texts(k + ' TOOLS EXE BACK', SIM_TOOLHINT=1)
    check(n + ': On: still there after it', HINT in b, b)
    b = texts(k + ' TOOLS BACK')
    check(n + ': TOOLS and back: still there', HINT in b, b)
d = tempfile.mkdtemp()
try:
    texts(K['Calculate'] + ' TOOLS EXE BACK HOME', d)
    b = texts(K['Solver'], d)
    check('after the end, in another app: still gone', HINT not in b and 'Lft=' in b, b)
    H, WORD = 'HOME CATALOG ', dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
    row = H + ' '.join(WORD[c] for c in 'HINTS')
    b = texts(row, d)
    check('the search finds the row, which says Off', any('TOOLS Hints' in x for x in b), b)
    b = texts(row + ' EXE', d)
    check('System > CG100+ has it', 'TOOLS Hints' in b and 'Menu Numbers' in b, b)
    texts(row + ' EXE EXE 2 HOME', d)
    b = texts(K['Solver'], d)
    check('On again by hand', HINT in b, b)
    b = texts(row + ' EXE', SIM_VANILLA=1)
    check('no such row with the + off', 'TOOLS Hints' not in b, b)
finally: shutil.rmtree(d, ignore_errors=True)
print('v210hinttest: passed %d of %d' % (passed, total))
