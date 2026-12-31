#!/usr/bin/env python3
"""V210DE: Slope Field (src/de*.c). The numbers against SciPy's (detest_expected.txt, written by detest_ref.py): curves, where and why
they stop (poles, vertical tangents, no value, stiff), equilibrium points, the methods' tables. Then the screens, by the keys a
student presses from HOME: what is written on them.
    tests/v210detest.py [-v]
Prints 'passed N of M'."""
import os, re, shutil, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, SIM = HERE + '/../src', HERE + '/../sim'
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info if not ok or VERB else ''))

#--- the numbers
CAS = 'cas cas_alg cas_int cas_trig cas_ineq cas_sim cas_steps cas_series cas_ode cas_tools'.split()
GCC = (['ccache'] if shutil.which('ccache') else []) + ['gcc', '-w', '-O1', '-g', '-DM2_HOST', '-I', SRC, '-I', SIM]
SAN = ['-fsanitize=address,undefined']
def obj(f, *flags):
    o = scratch.path(os.path.basename(f)[:-2] + '.o')
    subprocess.check_call([*GCC, *flags, '-c', f, '-o', o])
    return o
with ThreadPoolExecutor(6) as p:
    objs = list(p.map(lambda a: obj(*a), [(SRC + '/%s.c' % c,) for c in CAS] + [(SRC + '/de_num.c', *SAN), (HERE + '/detest.c', *SAN)]))
exe = scratch.path('detest')
subprocess.check_call(['gcc', *SAN, '-o', exe, *objs, '-lm'])
STOP = {'going': 0, 'end': 1, 'pole': 2, 'steep': 3, 'none': 4, 'stiff': 5, 'big': 6}
rows = [l.rstrip('\n').split('\t') for l in open(HERE + '/detest_expected.txt') if l.strip()]
r = subprocess.run([exe], input='\n'.join(x[0] for x in rows) + '\n', capture_output=True, text=True, timeout=120)
check('no fault', r.returncode == 0 and not r.stderr, r.stderr[-600:])
out = r.stdout.splitlines()
def near(a, b, tol): return len(a) == len(b) and all(abs(x - y) <= tol * (1 + abs(y)) for x, y in zip(a, b))
num = lambda s: [float(x) for x in s.split()]
for x, got in zip(rows, out + [''] * len(rows)):
    cmd = x[0].split()[0]
    if cmd == 'solve':
        g = [v.strip() for v in got.split('|')]
        h = g[0].split()
        ok = len(h) == 4 and h[0] == str(STOP[x[1].split()[0]])
        if len(x) > 2 and x[2]:
            _, at, tol = x[1].split()
            ok = ok and abs(float(h[1]) - float(at)) < 1e-5 * (1 + abs(float(at))) and int(h[2]) < 6000
            want = x[2].split('|')
            ok = ok and len(want) == len(g) - 1 and all(w != 'none' and near(num(w), num(v), float(tol)) for w, v in zip(g[1:], want))
        else: ok = ok and g[1] == 'none'
        check(x[0], ok, '%s, wanted %s' % (got, x[1:]))
    elif cmd == 'points':
        g = sorted(v.strip() for v in got.split('|')[1:])
        w = [v for v in x[1].split('|') if v] if len(x) > 1 else []
        cut = lambda v: ([round(float(q), 6) for q in v.split()[:2]], v.split(' ', 2)[2])
        check(x[0], got.split('|')[0].strip() == str(len(w)) and sorted(map(cut, g)) == sorted(map(cut, w)), '%s, wanted %s' % (got, w))
    else: check(x[0], near(num(got), num(x[1]), 1e-9), '%s, wanted %s' % (got, x[1]))
# what can't be read says which line it is in
def one(l): return subprocess.run([exe], input=l + '\n', capture_output=True, text=True).stdout.strip()
check('an error names its line', one('solve 2|x;x+*Y|0|1;1|1|1|1') == 'ERR 1 1', one('solve 2|x;x+*Y|0|1;1|1|1|1'))

#--- the screens, from HOME
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def words(p):
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), p.stderr.decode('latin-1'))
    last = re.split(r'(?:^|\n)KEY ', log)[-1]
    out = []
    for l in last.split('\n'):
        f = l.split(' ', 3)
        if f[0] in ('TEXT', 'MATH') and len(f) == 4 and (not out or out[-1] != f[3]): out.append(f[3])
    return [w.replace('\x0f', 'e').replace('\x87', '-') for w in out]
def sim(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', **env)
    p = subprocess.run([SIM + '/build/sim'] + keys.split(), capture_output=True, env=e, timeout=120)
    return dict(rc=p.returncode, img=p.stdout, t=words(p))
find = lambda w: 'CATALOG ' + ' '.join('DOT' if c == ' ' else LET[c] for c in w.upper() if c != "'") + ' '
OPEN = '2 ' + 'DOWN ' * 9 + 'EXE DOWN DOWN DOWN EXE '            # Equation > Differential Equation > Slope Field, Phase Plane
def first(f, x, y): return OPEN + '%s EXE %s EXE %s EXE EXE ' % (f, x, y)
def example(n): return OPEN + 'TOOLS EXE ' + ('DOWN ' * (n - 1) + 'EXE ' if n > 5 else '%d ' % n) + 'NEXTTAB '
XMY, YY = 'XTT MINUS ALPHA MINUS', 'ALPHA MINUS SQUARE'         # x-y, y^2
JOBS = {
    'trace': first(XMY, 0, 1) + 'TOOLS 1 2 EXE', 'exact': first(XMY, 0, 1) + 'TOOLS 3', 'euler': first(XMY, 0, 1) + 'TOOLS 4',
    'heun': first(XMY, 0, 1) + 'TOOLS 4 TOOLS 3 2', 'mid': first(XMY, 0, 1) + 'TOOLS 4 TOOLS 3 3', 'rk4': first(XMY, 0, 1) + 'TOOLS 4 TOOLS 3 4',
    'step': first(XMY, 0, 1) + 'TOOLS 4 TOOLS 2 DOT 2 5 EXE', 'working': first(XMY, 0, 1) + 'TOOLS 4 DOWN DOWN DOWN OK', 'worked': first(XMY, 0, 1) + 'TOOLS 4 DOWN DOWN DOWN OK NEXTTAB',
    'worked mid': first(XMY, 0, 1) + 'TOOLS 4 TOOLS 3 3 DOWN DOWN DOWN DOWN OK NEXTTAB', 'worked second': example(4) + 'TOOLS 5 DOWN DOWN DOWN OK NEXTTAB',
    'pole': first(YY, 0, 1), 'poletable': first(YY, 0, 1) + 'TOOLS 4' + ' DOWN' * 12, 'none': first('SIN XTT SQUARE PLUS ALPHA MINUS SQUARE RPAR', 0, 1) + 'TOOLS 3',
    'damped': example(4) + 'TOOLS 5', 'phase4': example(4) + 'TOOLS 3 TOOLS', 'prey': example(7) + 'TOOLS 5', 'coupled': example(9) + 'TOOLS 6',
    'coupledpoint': example(9) + 'TOOLS 5', 'modify': example(6) + 'TOOLS 3 RIGHT RIGHT', 'modifytools': example(6) + 'TOOLS 3 TOOLS',
    'epidemic': example(10) + 'TOOLS', 'empty': OPEN + 'NEXTTAB', 'syntax': first('XTT PLUS MUL 2', 0, 1), 'cooling': example(2) + 'TOOLS 6',
}
SEARCH = {'slope field': 'Slope Field  Equation', 'tangent field': 'Slope Field  Equation', 'direction field': 'Slope Field  Equation', 'phase plane': 'Phase Plane  Equation',
    'predator prey': 'Phase Plane  Equation', 'epidemic': 'Examples  Slope Field', 'heun': "Further: Euler's Method  Question", 'ap calculus': 'Slope Field  Equation',
    "euler's method": "Further: Euler's Method  Question", 'differential equation': 'Differential Equation  Question'}
JOBS.update({'find ' + w: find(w) for w in SEARCH})
JOBS['open'] = find('slope field') + 'OK'
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '6'))) as p:
    R = dict(zip(JOBS, p.map(sim, JOBS.values())))
    gone = dict(zip(SEARCH, p.map(lambda w: sim(find(w), SIM_NOPART='diff'), SEARCH)))
    plain = list(p.map(lambda a: sim(OPEN, **a), ({'SIM_VANILLA': '1'}, {'SIM_VANILLA': '1', 'SIM_NOPART': 'diff'})))
for n, r in R.items(): check('%s: no fault' % n, r['rc'] == 0 and r['img'])
from math import exp, cos, sin, sqrt
def sig(v, n=6): return float('%.*g' % (n, v))
def table(name):                        # the rows on the screen as numbers (None: ERROR)
    t = R[name]['t']
    v = [None if x == 'ERROR' else float(x) for x in t[t.index('Error') + 1:] if re.match(r'(ERROR|-?[\d.]+(e-?\d+)?)$', x)]
    return [v[i:i + 4] for i in range(0, len(v) - 3, 4)]
def words2(name): return ' | '.join(R[name]['t'])
def rows_are(name, h, ys, y):           # x, the method's y, the exact y, the error
    got = R[name]['t']
    t = got[got.index('Error') + 1:]
    # (two equal words after each other were logged as one: put against the whole row's text)
    want = []
    for i, v in enumerate(ys):
        for w in (i * h, v, y(i * h), abs(v - y(i * h))): want.append(w)
    g = [float(x) for x in t if re.match(r'-?[\d.]+(e-?\d+)?$', x)]
    w2 = []
    for k, w in enumerate(want):
        w = sig(w, 3) if k % 4 == 3 else sig(w)
        if not w2 or w2[-1] != w: w2.append(w)
    n = len(g)
    check('%s: the table' % name, n >= 16 and len(w2) >= n and all(abs(a - b) < 2e-6 * (1 + abs(b)) for a, b in zip(g, w2)), '%s, wanted %s' % (g, w2))
f = lambda x, y: x - y
Y = lambda x: x - 1 + 2 * exp(-x)        # (Y' = 1-2e^-x = x-Y, Y(0) = 1)
check('its exact solution, by substitution', all(abs((Y(x + 1e-5) - Y(x - 1e-5)) / 2e-5 - f(x, Y(x))) < 1e-8 for x in (0, 1, 2.5)) and Y(0) == 1)
def method(m, h, n):
    y = [1.0]
    for i in range(n):
        x, a = i * h, y[-1]
        k1 = h * f(x, a)
        if m == 'euler' or (m == 'mid' and not i): y.append(a + k1)
        elif m == 'mid': y.append(y[-2] + 2 * k1)
        elif m == 'heun': y.append(a + (k1 + h * f(x + h, a + k1)) / 2)
        else:
            k2 = h * f(x + h / 2, a + k1 / 2); k3 = h * f(x + h / 2, a + k2 / 2); k4 = h * f(x + h, a + k3)
            y.append(a + (k1 + 2 * k2 + 2 * k3 + k4) / 6)
    return y
for m in ('euler', 'heun', 'mid'): rows_are(m, .1, method(m, .1, 6), Y)
rows_are('step', .25, method('euler', .25, 6), Y)
check('rk4: four figures of the error are gone', all(abs(a - b) < 1e-6 for a, b in zip(method('rk4', .1, 6), map(Y, (0, .1, .2, .3, .4, .5, .6)))) and '0.909675' in R['rk4']['t'], words2('rk4'))
check('trace: x, y and the slope', all(w in R['trace']['t'] for w in ('x=2', 'y=%.6g' % Y(2), 'dy/dx=%.6g' % f(2, Y(2)))), words2('trace'))
check('the exact solution comes with its Working', 'Exact Solution:' in R['exact']['t'][:4] and 'Integrating factor' in words2('exact'), words2('exact'))
check('one it can\'t solve says so', 'No exact solution' in words2('none'), words2('none'))
s = lambda n: '\xe5' + chr(0xd0 + n)
check('OK on a row: Solve a Question\'s form with all of it filled in', all(w in R['working']['t'] for w in ("Euler's Method", 'Euler', 'Find y at x=')), words2('working'))
for n, w in (('worked', method('euler', .1, 3)), ('worked mid', method('mid', .1, 4))):
    check('... its answer is the row\'s (%s)' % n, '%.6g' % w[-1] in ''.join(R[n]['t']), words2(n))
check('a pole is named', 'Goes to infinity near x=1' in R['pole']['t'], words2('pole'))
t = R['poletable']['t']
check('... and beyond it the table has no exact values', t.count('ERROR') >= 1 and t[t.index('1.1') + 2] == 'ERROR' and '-10' not in t, words2('poletable'))
# y''=-0.4y'-4y, y(0)=1, y'(0)=0
w = sqrt(4 - .04)
D = lambda x: exp(-.2 * x) * (cos(w * x) + .2 / w * sin(w * x))
d1 = lambda x, h=1e-4: (D(x + h) - D(x - h)) / (2 * h)
check('damped: by substitution', all(abs((D(x + 1e-4) - 2 * D(x) + D(x - 1e-4)) / 1e-8 + .4 * d1(x) + 4 * D(x)) < 1e-5 for x in (.5, 2, 5)))
y = [1, 1 + .1 ** 2 / 2 * -4]           # the first step: y+hy'+h^2/2 y''
for i in range(5): y.append((2 * y[-1] - y[-2] + .2 * .1 * y[-2] - .04 * y[-1]) / (1 + .02))         # (y+ -2y+y-)/h^2 = -0.4(y+ -y-)/2h-4y
rows_are('damped', .1, y, D)
check('... OK on a row: its answer is the row\'s', '%.10g' % y[3] in ''.join(R['worked second']['t']), words2('worked second'))
check('predator and prey: (c/d, a/b) is a centre', all(x in R['prey']['t'] for x in ('Centre', 'x=3', 'y=2')) and 'Eigenvalues 0.866025i, -0.866025i' in words2('prey'), words2('prey'))
check('coupled: a stable spiral', all(x in R['coupledpoint']['t'] for x in ('Stable Spiral', 'x=0', 'y=0')) and '-0.5+2i' in words2('coupledpoint'), words2('coupledpoint'))
check('... solved with its Working', 'Exact Solution:' in R['coupled']['t'][:4] and 'cos' in words2('coupled'), words2('coupled'))
check('Phase Plane\'s TOOLS', all(x in R['phase4']['t'] for x in ('Against x', 'Equilibrium Points')), words2('phase4'))
check('a slider moves a letter', 'Step=0.1' in R['modify']['t'] and '=1.2' in R['modify']['t'], words2('modify'))
check('... its TOOLS have no Copy', R['modifytools']['t'][-4:] == ['Tools', 'Zoom', 'Pan', 'Slider Range'], words2('modifytools'))
check('three equations: nothing that is for two', 'Phase Plane' in words2('epidemic') and 'Equilibrium Points' not in words2('epidemic') and 'Exact Solution' not in words2('epidemic'), words2('epidemic'))
check('an example has a window of its own', all(x in R['cooling']['t'] for x in ('View Window', '-2', '12')), words2('cooling'))
check('nothing typed: it says so', R['empty']['t'][-2:] == ['Type dy/dx', 'first'], words2('empty'))
check('what can\'t be read: Syntax ERROR', 'Syntax ERROR' in words2('syntax'), words2('syntax'))
for w, row in SEARCH.items():
    t = R['find ' + w]['t']
    check('found by "%s"' % w, row in t[1:3], t)
    check('... not without its part', not any(x.endswith('Slope Field') or x.startswith(('Slope Field', 'Phase Plane')) for x in gone[w]['t']), gone[w]['t'])
check('the search opens it', R['open']['t'][:2] == ['Slope Field', 'Type:'] or 'Slope Field' in R['open']['t'], words2('open'))
check('with the + off nothing of it is there', plain[0]['img'] == plain[1]['img'] and 'Slope' not in ' '.join(plain[0]['t']))

print('passed %d of %d' % (passed, total))
