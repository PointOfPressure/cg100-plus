#!/usr/bin/env python3
"""Equation > Simultaneous > Any (cas_any.c, x_eqx.c, equation.c).
    tests/anytest.py [-v]                         COST_SIM=path: another build
1. anytest_cases.txt, "equations | the first point" (x nearest 0, the positive one of a pair, then y ...): the
   answers are SymPy's (every real solution, then that rule) or worked by bisection (~: a decimal), not this
   program's. An exact answer must come exact.
2. the screens, from what is drawn (SIM_TEXTLOG): the Any row (+ on only), its list of 2 to 6, Setup, Result,
   FORMAT, every message, AC, HOME and back, and the state saved while Any's list is shown.
Prints 'passed N of M'."""
import math, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
TMP = tempfile.mkdtemp(prefix='anytest')
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('ok  ' if ok else 'FAIL', name, '' if ok else info)

#--- 1. the maths
EXE = TMP + '/any'
CC = ['gcc', '-w', '-O1', '-g', '-fsanitize=address,undefined', '-I../src']
SRC = ['anytest.c'] + ['../src/%s.c' % f for f in ('cas_any', 'cas', 'cas_alg', 'cas_int', 'cas_trig', 'cas_ineq', 'cas_sim', 'cas_series', 'cas_ode', 'cas_tools')]
OBJ = [TMP + '/%s.o' % os.path.basename(f)[:-2] for f in SRC]
with ThreadPoolExecutor(5) as ex: list(ex.map(lambda f, o: subprocess.check_call(CC + ['-c', f, '-o', o]), SRC, OBJ))
subprocess.check_call(CC + ['-o', EXE] + OBJ + ['-lm'])
NAMES = {'sqrt': math.sqrt, 'pi': math.pi, 'E': math.e, 'log': math.log, 'ln': math.log, 'sin': math.sin, 'cos': math.cos}
def num(s): return float(eval(s, {'__builtins__': {}}, NAMES))
def run(lines, **env):
    return subprocess.run([EXE], input='\n'.join(lines) + '\n', capture_output=True, text=True, env=dict(os.environ, **env)).stdout.splitlines()
cases = [l.strip().split(' | ') for l in open('anytest_cases.txt') if l.strip()]
got = run([c for c, _ in cases])
check('a line for every system', len(got) == len(cases), len(got))
for (c, want), g in zip(cases, got):
    if want.split()[0].isupper(): check(c, g == want, '%s, want %s' % (g, want)); continue
    w, p = want.split(';'), g.split(';')
    ok = len(w) == len(p) and not g[0].isupper()
    for a, b in zip(w, p) if ok else ():
        ok = ok and abs(num(a.lstrip('~')) - num(b)) < 1e-9 and (a[0] == '~' or not re.search(r'\d\.\d', b))
    check(c, ok, '%s, want %s' % (g, want))
DEG = ['Y=sin(x);Y=1/2', 'Y=sin(x);x=30', 'Y=tan(x);x=45', 'Y=cos(x);Y^(2)+Y=3/4', 'x=1/2;Y=asin(x)', 'Y=sin(x);x+Z=47;Z=30', 'x=0.3;Y=asin(x)']
g = run(DEG, ANY_DEG='1')
check('Degree', g[:5] == ['30;(1/2)', '30;(1/2)', '45;1', '60;(1/2)', '(1/2);30'], g)
check('Degree: arcs of other values', all(abs(num(q) - w) < 1e-9 for q, w in zip(g[6].split(';'), (.3, 17.457603123722095))), g[6:])
check('Degree: sin 17 as its value', g[5].startswith('17;(0.29237170472273') and g[5].endswith(';30'), g[5:])
SLOW = 'sin(x)+Y^(3)+Y=1;x+cos(Y)=2'
for n in (1, 3, 40): check('AC at look %d' % n, run([SLOW], ANY_STOP=str(n)) == ['STOPPED'])
check('AC in the scan', run(['Y=e^(x);Y=ln(x)'], ANY_STOP='900') == ['STOPPED'])

#--- 2. the screens
Y, Z, T, U, V = ('ALPHA ' + k for k in ('MINUS', '0', 'DIV', '1', '2'))
EQ, SQ = 'SHIFT LPAR', 'SQUARE'
def screen(keys, env={}, app='equation'):
    """the words of the last screen drawn, in order"""
    e = dict(os.environ, SIM_APP=app, SIM_TEXTLOG='1', SIM_LOWER='1', SIM_RAD='1')
    e.pop('SIM_VANILLA', None)
    e.update(env)
    r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=60)
    t = r.stderr.decode('latin1').split('\nKEY ')[-1] if r.returncode == 0 else 'crash %d' % r.returncode
    return [m[2] for m in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', t, re.M)]
def maths(keys, env={}):
    """the maths lines drawn last (the Result's rows)"""
    e = dict(os.environ, SIM_APP='equation', SIM_MATHLOG='1', SIM_TEXTLOG='1', SIM_LOWER='1', SIM_RAD='1')
    e.pop('SIM_VANILLA', None)
    e.update(env)
    r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=60)
    t = r.stderr.decode('latin1').split('\nKEY ')[-1]
    return [l.split(' ', 3)[-1].replace('\\x90', 'x') for l in t.splitlines() if l.startswith('MATH')]
def form(n, *eqs):
    """to Any's Setup for n letters, the equations typed (the bar is then on Execute)"""
    return ' '.join(['OK UP OK'] + ['DOWN'] * (n - 2) + ['OK'] + [e + ' EXE' for e in eqs])
LINE = f'{Y} {EQ} XTT PLUS 1'
CIRCLE = f'XTT {SQ} PLUS {Y} {SQ} {EQ} 2 5'
SIX = [f'XTT PLUS {Y} {EQ} 3', f'{Y} PLUS {Z} {EQ} 5', f'{Z} PLUS {T} {EQ} 7', f'{T} PLUS {U} {EQ} 9', f'{U} PLUS {V} {EQ} 1 1', f'XTT {V} {EQ} 6']
OFF = {'SIM_VANILLA': '1'}
store = TMP + '/store'
os.mkdir(store)
KEEP = {'SIM_STORE': store}
J = {
    'top': lambda: screen('OK'), 'last': lambda: screen('OK UP'), 'offlast': lambda: screen('OK UP', OFF),
    'offwrap': lambda: screen('OK UP DOWN', OFF), 'poly': lambda: screen('DOWN OK UP'),
    'any': lambda: screen('OK UP OK'), 'anyend': lambda: screen('OK UP OK UP'), 'back': lambda: screen('OK UP OK BACK'),
    'back2': lambda: screen('OK UP OK BACK BACK'), 'setup6': lambda: screen(form(6)), 'back3': lambda: screen(form(4) + ' BACK'),
    'two': lambda: maths(form(2, CIRCLE, LINE) + ' EXE'), 'six': lambda: maths(form(6, *SIX) + ' EXE'),
    'exact': lambda: maths(form(2, f'XTT {SQ} {EQ} 2', LINE) + ' EXE'), 'dec': lambda: maths(form(2, f'XTT {SQ} {EQ} 2', LINE) + ' EXE FORMAT'),
    'none': lambda: screen(form(2, f'XTT PLUS {Y} {EQ} 2', f'XTT PLUS {Y} {EQ} 5') + ' EXE'),
    'inf': lambda: screen(form(2, f'XTT PLUS {Y} {EQ} 2', f'2 XTT PLUS 2 {Y} {EQ} 4') + ' EXE'),
    'notfound': lambda: screen(form(2, f'{Y} {EQ} EXP XTT RIGHT', f'{Y} {EQ} SHIFT EXP XTT RPAR') + ' EXE'),
    'letter': lambda: screen(form(3, LINE, f'{Z} {EQ} 1', f'{T} {EQ} 1') + ' EXE'),
    'noteq': lambda: screen(form(2, LINE, 'XTT PLUS 1') + ' EXE'),
    'missing': lambda: screen(form(2, LINE) + ' EXE EXE'),
    'stopped': lambda: screen(form(2, f'{Y} {EQ} EXP XTT RIGHT', f'{Y} {EQ} SHIFT EXP XTT RPAR') + ' EXE !AC'),
    'afterstop': lambda: screen(form(2, f'{Y} {EQ} EXP XTT RIGHT', f'{Y} {EQ} SHIFT EXP XTT RPAR') + ' EXE !AC BACK'),
    'table': lambda: screen('OK DOWN OK'),
    'keep': lambda: maths(form(2, CIRCLE, LINE) + ' BACK DOWN OK BACK UP OK EXE EXE EXE'),
}
with ThreadPoolExecutor(4) as ex: R = {k: f.result() for k, f in {k: ex.submit(v) for k, v in J.items()}.items()}
has = lambda k, *w: all(any(x in t for t in R[k]) for x in w)
def shows(name, k, *w): check(name, has(k, *w), R[k])
check('the list starts as Casio\'s', [t for t in R['top'] if t in '23456'] == ['2', '3', '4', '5'] and 'Any' not in R['top'], R['top'])
shows('Any is the last row', 'last', 'Any', '6')
check('+ off: no Any, 6 Unknowns last', 'Any' not in R['offlast'] and '6' in R['offlast'], R['offlast'])
check('+ off: five rows', 'Any' not in R['offwrap'] and '2' in R['offwrap'], R['offwrap'])
check('Polynomial: no Any', 'Any' not in R['poly'], R['poly'])
shows('Any asks for the letters', 'any', 'Simultaneous: Any', 'x,y', 'x,y,z', 'x,y,z,t', 'x,y,z,t,u', 'Setup')
check('... each its own', [t for t in R['anyend'] if t.startswith('x,')] == ['x,y,z', 'x,y,z,t', 'x,y,z,t,u', 'x,y,z,t,u,v'], R['anyend'])
check('BACK: the first list, Any lit', 'Any' in R['back'] and 'Setup' not in R['back'], R['back'])
shows('BACK again: Type', 'back2', 'Polynomial')
check('Setup for 6', all(any(t.startswith('Eq%d' % i) for t in R['setup6']) for i in range(1, 6)), R['setup6'])
shows('BACK from Setup: Any\'s list, its number kept', 'back3', 'x,y,z,t', '4')
check('circle and line', R['two'] == ['x=3', 'y=4'], R['two'])
check('six letters', R['six'] == ['x=1', 'y=2', 'z=3', 't=4', 'u=5', 'v=6'], R['six'])
check('exact', len(R['exact']) == 2 and '1.4142' not in ''.join(R['exact']), R['exact'])
check('FORMAT: decimals', len(R['dec']) == 2 and R['dec'][0].startswith('x=1.41421356') and R['dec'][1].startswith('y=2.41421356'), R['dec'])
shows('No Solution', 'none', 'No Solution')
shows('Infinitely Many', 'inf', 'Infinitely Many', 'Solutions')
shows('Not Found', 'notfound', 'Not Found', 'No point found that fits all')
shows('another letter', 'letter', 'Syntax ERROR', 'Use only x, y, z')
check('... only those', not any('x, y, z,' in t for t in R['letter']), R['letter'])
shows('not an equation', 'noteq', 'Type an equation, with =')
shows('an empty row', 'missing', 'Missing Value', 'Fill in Eq2')
shows('AC stops', 'stopped', 'Stopped (AC)')
check('... and back at the Setup', any(t.startswith('Eq1') for t in R['afterstop']) and 'Stopped (AC)' not in R['afterstop'], R['afterstop'])
check('3 Unknowns is Casio\'s table still', 'Z=' in R['table'] and 'Execute' not in R['table'], R['table'])
check('the equations stay for another number of letters', R['keep'] == ['x=3', 'y=4'], R['keep'])
# saved while Any's own list is lit at 6 (row 4: not Casio's 6 Unknowns), with a 3 x 3 table typed before
screen('OK DOWN OK 7 EXE BACK UP UP OK UP HOME IDLE', KEEP)
s = screen('', KEEP)
check('saved in Any\'s list: Any lit in the first', 'Any' in s and 'Simultaneous: Any' not in s and '3' in s, s)
s = screen('OK', KEEP)
check('... OK opens Any\'s list', 'Simultaneous: Any' in s, s)
s = screen('BACK BACK OK DOWN OK', KEEP)
check('... the table is kept', '7' in s, s)
s = screen('', dict(KEEP, **OFF))
check('... opened with the + off: Casio\'s list, no Any', 'Any' not in s and '2' in s and 'Simultaneous' in s, s)
s = screen('OK DOWN OK', dict(KEEP, **OFF))
s = screen('DOWN OK', dict(KEEP, **OFF))
check('... and its table is kept too', '7' in s, s)
check('... all six fit the box', max(len(t) for t in screen(form(6, *[LINE] * 5, f'ALPHA XTT {EQ} 1') + ' EXE') if t.startswith('Use only')) <= 28)
print('passed %d of %d' % (passed, total))
