#!/usr/bin/env python3
"""V200KIN173: small faults from pull request #173, by Kin1009, and what main had right already and must keep.
1. HOME stays behind its search after CATALOG was used inside an app;
2. a physical constant found in HOME's search opens where the constants are;
3. Question's list: a letter's key starts the search, with no ALPHA;
4. a number and EXE on its row are one way of opening it: as many frames on the way.
5. Financial with the + on gives what it gives with the + off, for every Solve for, and says it in words; every number that can be typed, wrong ones, leaving half way;
6. the same for a length typed in Geometry's measurement box.
(The x-th root sign of a one-line field, the pull request's 661dd7f9, was never missing on main: v110keystest has it against the OS.)
    tests/v200kin173test.py [-v]        CG_SIM: another simulator (an older build shows the faults)
Prints 'passed N of M'."""
import io, os, re, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sciplay import LET
SIM = os.environ.get('CG_SIM') or HERE + '/../sim/build/sim'
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:300] if not ok else ''))
def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', **env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e)
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), p.stderr.decode('latin-1'))
    last = re.split(r'(?:^|\n)KEY ', log)[-1]
    im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.returncode == 0 else None
    return im, [l.split(' ', 3)[3] for l in last.split('\n') if re.match('(TEXT|MATH) ', l) and len(l.split(' ', 3)) == 4]
W = lambda w: ' '.join('DOT' if c == ' ' else LET[c] for c in w)

#--- 1. HOME behind the search (main left the screen under the search black)
for app, name in (('CALCULATE', 'Calculate'), ('STATISTICS', 'Statistics')):
    want = run('HOME CATALOG ' + W(app))[0]
    im, t = run('HOME CATALOG %s EXE CATALOG BACK BACK' % W(app))
    check('%s from the search, CATALOG there, BACK, BACK: the search as it was left, HOME behind it' % name, im is not None and (im == want).all(), t)
    im, t = run('HOME CATALOG %s EXE BACK' % W(app))
    check('... and with no CATALOG in between', im is not None and (im == want).all(), t)
    im, t = run('HOME CATALOG %s EXE CATALOG BACK HOME' % W(app))
    check('... HOME is HOME', im is not None and (im[30:, :300] == run('HOME CATALOG %s EXE HOME' % W(app))[0][30:, :300]).all(), t)

#--- 2. constants: the search has each of them and their menu, and opens them where they are
for w, row, page, value in (('SPEED OF LIGHT', 'Speed of light  Constants', 'Universal', '299792458'), ('PLANCK', 'Planck constant  Constants', 'Universal', '6.6260701\x0f\x8734'),
                            ('AVOGADRO', 'Avogadro constant  Constants', 'Physico-Chemical', '6.02214076\x0f23')):
    t = run('HOME CATALOG ' + W(w))[1]
    check('%s: the first row is the constant' % w, t[1:2] == [row], t)
    t = run('HOME CATALOG ' + W(w) + ' EXE')[1]
    check('... opens %s, with its value' % page, page in t and value in t, t)
check('Physical Constants itself', run('HOME CATALOG ' + W('PHYSICAL'))[1][1:2] == ['Physical Constants  Database'])
t = run('HOME CATALOG ' + W('PHYSICAL') + ' EXE')[1]
check('... opens the menu', 'Physical Constants' in t and 'Universal' in t and 'My Drawer' in t, t)

#--- 3. Question's list: letters without ALPHA
for w, row in (('KRUSKAL', 'Minimum Spanning Tree'), ('TANGENT', 'Tangent and Normal'), ('PROJ', 'Projectiles')):
    t = run('HOME 0 ' + W(w))[1]
    check('Question: %s is typed as it is' % w, t[0] == 'Question: ' + w and t[1].startswith(row), t)

#--- 4. a number is EXE on its row: the page comes in the same way (Menu Animations), frame by frame
# (v200animlib: SIM_MENUANIM's styles)
import v200animlib as L
for style in (1, 2):
    for a, b, n in (('HOME 3', '3', 'DOWN DOWN'), ('HOME SQRT', '4', 'DOWN DOWN DOWN'), ('EXP', '2', 'DOWN'), ('EXP', '7', 'DOWN DOWN DOWN DOWN DOWN DOWN')):
        x, y = L.run('%s %s' % (a, b), style, shots=True, SIM_MENUNUM='1'), L.run('%s %s EXE' % (a, n), style, shots=True, SIM_MENUNUM='1')
        A, B = [x.shots[i] for i in x.pics[-1]], [y.shots[i] for i in y.pics[-1]]
        check('%s then %s, %s: the frames of EXE on that row' % (a, b, L.STYLES[style]), len(A) > 3 and A[-1] == B[-1] and len(A) == len(B), (len(A), len(B)))

#--- 5. Financial against itself with the + off, which is Casio's (v1fintest: every pixel): the same numbers typed, the same answer
import random
T = lambda v: ' '.join({'-': 'MINUS', '.': 'DOT', 'E': 'EXP10', '/': 'DIV'}.get(c, c) for c in str(v))
def lines(keys, off=False):
    return [x.replace('\x87', '-').replace('\x0f', 'E') for x in run(keys, SIM_RAD='1', **(dict(SIM_VANILLA='1', SIM_LOWER='0') if off else {}))[1]]
def setup(mode, item, vals):            # the calculation, its Solve for, the rows from the first, Solve
    while vals and vals[-1] is None: vals = vals[:-1]        # (DOWN on the last row goes round)
    return 'EXP %s OK DOWN %s DOWN %s PGUP OK' % ('DOWN ' * mode, 'RIGHT ' * item, ' '.join('DOWN' if v is None else T(v) + ' EXE' for v in vals))
def words(mode, item, vals):            # TOOLS > Answer in Words, by its number (Show Working stands above it where there is one)
    k = setup(mode, item, vals)
    t = lines(k + ' TOOLS')
    return k + ' TOOLS %d' % (t[t.index('Tools') + 1:].index('Answer in Words') + 1) if 'Answer in Words' in t else k
def same(a, b):                         # a, b: a row of ten characters, cut
    try: x, y = float(a), float(b)
    except ValueError: return a == b
    m, _, e = a.partition('E')
    return abs(x - y) <= 1.001 * 10.0 ** (int(e or 0) - len(m.partition('.')[2]))
rnd = random.Random(173)
money = lambda: rnd.choice((str(rnd.randint(1, 99999)), '%.2f' % rnd.uniform(1, 5000)))
rate = lambda: rnd.choice(('3', '4.75', '7.2', '11.99', '0.5', '20'))
def values(mode):
    n = rnd.choice((1, 4, 12))
    if mode == 0: return [rnd.randint(1, 900), rate(), rnd.choice(('', '-')) + money()], None
    if mode == 1: return [rnd.randint(2, 360), rate(), '-' + money(), rnd.choice(('-', '')) + str(rnd.randint(1, 90)), money(), n, rnd.choice((1, 2, 12))], (0, 1, 2, 3, 4)
    if mode == 3: return [rnd.randint(1, 5), rnd.randint(6, 30), rnd.randint(31, 99), rate(), money(), '-' + str(rnd.randint(9, 900)), rnd.choice(('0', '-50')), n, n], None
    if mode == 4: return [rnd.randint(1, 365), rate(), rate()], (1, 2)
    if mode == 5: return [money(), money(), rnd.randint(1, 95)], (0, 1, 2)
    if mode == 6: return [None, None, rnd.randint(1, 5000)], None
    return [rnd.randint(3, 12), rnd.randint(5, 60), str(rnd.randint(5000, 90000)), rnd.randint(0, 4000), rnd.randint(1, 3), rnd.randint(1, 12)], None
ITEMS = {0: 2, 1: 5, 3: 5, 4: 2, 5: 3, 6: 3, 7: 4}
def compare(j):
    mode, item, v = j
    a, b = lines(setup(mode, item, v), True), lines(setup(mode, item, v))
    name = a[3] if len(a) > 3 else '?'
    name = {'FV (SI)': 'FV', 'SL': 'SL1'}.get(name, name)
    val = lambda t: next((t[i + 2] for i in range(4, len(t) - 2) if t[i] == name and t[i + 1] == '='), None)
    want, got = val(a), val(b)
    bad = next((x for x in a if x in ('Invalid Setting', 'Out of Domain', 'Math ERROR', 'Wrong argument size')), None)
    if bad: return bad in b, (bad, b)
    big = want == 'Setup' and got in ('Setup', 'you get', 'you pay')         # (a power of ten: the row draws it, it isn't text)
    if want is None or not (big or same(want, got or '')): return want is None and got is None, (name, want, got)
    # ... and in words: to two places, or the day
    w = lines(words(mode, item, v))[len(b):]
    if mode == 6 and item: return bool(w) and str(int(want[3:5])) in w[0].split() and want[6:10] in w[0], (want, w)
    m = re.search(r': (-?[\d.E-]+)', ' '.join(w))
    if big: return bool(m) and abs(float(m.group(1))) >= 99999, (want, w)
    x = abs(float(want))
    return bool(m) and (abs(abs(float(m.group(1))) - x) <= 0.00501 + 1e-5 * x), (want, w)
jobs = []
for mode, n in ITEMS.items():
    for item in range(n):
        for _ in range(6):
            v, wanted = values(mode)
            if wanted: v[wanted[item]] = None
            jobs.append((mode, item, v))
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex:
    for j, (ok, info) in zip(jobs, ex.map(compare, jobs)): check('Financial %s: as the + off' % (j,), ok, info)
#    what can be typed in a row, and leaving it half way
def row(t, name='PV'): return next((t[i + 2] for i in range(4, len(t) - 2) if t[i] == name and t[i + 1] == '='), None)
F = 'EXP DOWN OK DOWN DOWN DOWN DOWN '
for v in [str(d) for d in range(10)] + ['0.05', '-3', '1E3', '-2.5E3', '1/4', '12345.67', '100/3']:
    a = lines('EXP DOWN OK DOWN DOWN DOWN DOWN %s EXE' % T(v), True)
    want = next((a[i + 2] for i in range(len(a) - 2) if a[i:i + 2] == ['PV', '=']), None)
    got = row(lines(F + T(v) + ' EXE'))
    check('typed %s: the value the + off has' % v, want and want == got, (want, got))
stay = run(F + '5 EXE UP DOWN')
for name, k in (('BACK half way', '7 8 BACK'), ('a wrong number, BACK, BACK', '1 DOT DOT 2 EXE BACK BACK'), ('AC, then BACK', '7 AC BACK'), ('a function without its number', 'SIN EXE BACK BACK')):
    r = run(F + '5 EXE UP ' + k + ' DOWN')
    check('%s: the row as it was' % name, r[0] is not None and row(r[1]) == '5' and (r[0] == stay[0]).all(), r[1])
t = lines(F + '1 DOT DOT 2 EXE')
check('a wrong number: said, and still to be put right', 'Syntax ERROR' in t, t)
t = lines(F + '1 DOT DOT 2 EXE BACK DEL DEL DEL 7 EXE')
check('... put right', 'Syntax ERROR' not in t, t)
check('HOME half way: nothing was taken', row(lines(F + '5 EXE UP 7 HOME EXP')) in (None, '5') and row(lines(F + '5 EXE UP 7 HOME EXP')) == '5', lines(F + '5 EXE UP 7 HOME EXP'))

#    left with the + on, opened with it off: one of Casio's screens, with the numbers typed
import scratch, tempfile
for k in ('DOWN OK DOWN DOWN 4 EXE 3 EXE', 'DOWN OK NEXTTAB', 'UP OK', 'DOWN DOWN DOWN DOWN DOWN DOWN OK DOWN DOWN OK 1 2 EXE'):
    with tempfile.TemporaryDirectory() as st:
        run('EXP ' + k + ' PAUSE=6000', SIM_STORE=st)
        t = run('EXP', SIM_STORE=st, SIM_VANILLA='1')[1]
        check('+ off after the + (%s): Casio\'s own screen' % k, t and ('Simple Interest' in t or 'Solve for' in t) and not any(x in t for x in ('Number of payments', 'Loan payments', 'Start amount')), t)

#--- 6. a number typed in Geometry's measurement box (VARIABLE): the segment is that long; wrong ones and leaving it change nothing
PTR = ('RIGHT ' * 20 + 'UP ' * 10 + 'OK BACK ' + 'LEFT ' * 10 + 'DOWN ' * 5 + 'OK VARIABLE ')
SEG, BOX = 'COMMA TOOLS 1 2 OK ' + PTR, 'COMMA TOOLS OK DOWN OK OK ' + PTR          # (by numbers with the + on, by the arrows with it off)
base = run(SEG)
say = ('Syntax ERROR', 'Condition ERROR', 'Math ERROR', 'Invalid Measurement')
for v in [str(d) for d in range(10)] + ['0.5', '2.25', '10', '12.5', '0.01', '3.14159', '-2', '1..2', '--1', '.']:
    a, b = lines(BOX + T(v) + ' EXE', True), lines(SEG + T(v) + ' EXE')
    bad = [x for x in say if x in a]
    if bad:
        check('Geometry, %s typed: %s, as the + off says' % (v, bad[0]), bad[0] in b, b)
        check('... BACK: the segment as it was', (run(SEG + T(v) + ' EXE BACK')[0] == base[0]).all())
    else:
        x, y = a[2] if len(a) > 2 else '', b[b.index('Segment AB: Length') + 1] if 'Segment AB: Length' in b else ''
        check('Geometry, %s typed: the length the + off has' % v, x and y and abs(float(x) - float(y)) < 6e-5, (a, b))
for name, k in (('BACK half way', '7 BACK'), ('AC, BACK', '7 AC BACK'), ('all deleted, BACK', '7 DEL BACK')):
    check('Geometry, %s: the segment as it was' % name, (run(SEG + k)[0] == base[0]).all())
check('Geometry, AC, another number', lines(SEG + '7 AC 5 EXE') == lines(SEG + '5 EXE'))
print('passed %d of %d' % (passed, total))
