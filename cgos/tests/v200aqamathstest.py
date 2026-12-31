#!/usr/bin/env python3
"""V200AQAMATHS: 30 everyday A-level questions from HOME, by the keys a student presses, each with its key count; and the fixes of that job.
    tests/v200aqamathstest.py [-v]                     COST_SIM=path: another build
1. the 30 tasks (own numbers, worked out by hand or by the formulas here, not by the program): the words typed at HOME put the right tool
   first, the keys give the right answer, and the keys are no more than KEYS says. A change that makes one longer fails here;
2. what the job changed: idle rows passed over, axis crossings with a letter, two points read off a log graph, the angle of a force that
   points left, a trig graph in degrees, the note under solve(, the sign from SHIFT CATALOG;
3. + off: none of it.
Prints 'passed N of M' and the keys of the 30 tasks together."""
from said import Said
import math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
WORD = lambda w: ' '.join(LET[c] for c in w.upper())
# one character a key: ; EXE, _ DOWN, > RIGHT, / the fraction, $ the next tab, 'A ALPHA A, {..} a key by its name
K = dict(zip("x+-*:()^²√/>_<|;=sctelπθ.#$~!,S", [k.replace('_', ' ') for k in "XTT PLUS MINUS MUL DIV LPAR RPAR POW SQUARE SQRT FRAC RIGHT DOWN LEFT UP EXE SHIFT_LPAR SIN COS TAN EXP SHIFT_EXP SHIFT_7 SHIFT_2 DOT TOOLS NEXTTAB BACK FORMAT COMMA SHIFT".split()]))
REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\x10': '≤', b'\x12': '≥', b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\x90': 'x', b'\xe5\xde': 'ₙ', b'\xe6\xb1': '≈'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = [], 0
    while i < len(b):
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)
def keys(s):
    o, i = [], 0
    while i < len(s):
        c = s[i]
        if c == '"': j = s.index('"', i + 1); o.append(WORD(s[i + 1:j])); i = j + 1; continue
        if c == "'": o.append('ALPHA ' + LET[s[i + 1].upper()]); i += 2; continue
        if c == '{': j = s.index('}', i); o.append(s[i + 1:j]); i = j + 1; continue
        o.append(c if c in '0123456789' else K[c])
        i += 1
    return ' '.join(o)
def run(k, vanilla=False):
    """the text of every frame, a string a key"""
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_') or a == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_ROWS='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1')
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + k.split(), capture_output=True, timeout=240, env=e)
    out = []
    for part in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1')):
        out.append(' | '.join(decode(m) for m in re.findall(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', part, re.M)))
    return p.returncode, out
flat = lambda s: re.sub(r'\s+', '', s)
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def seen(k, downs=14, vanilla=False):
    rc, f = run(keys(k) + ' DOWN' * downs + ' EXE' + ' DOWN' * downs, vanilla)       # (EXE: its Working)
    return rc, flat(' | '.join(f[-2 * downs - 2:]))

# 1. (the task, the words typed at HOME, the keys after EXE on the first row, KEYS: all of them, what the page must say)
TASKS = [
    ('tangent at a point', 'equation of tangent', 'x^3>-4x+1;2;$', 34, ['y=8x-15']),
    ('turning points', 'stationary points', 'x^3>-6x²+9x+2;$', 34, ['(1, 6)', '(3, 2)', 'minimum']),
    ('area under a curve', 'area under curve', '6x-x²;0;6;$', 29, ['36']),
    ('trig equation', 'trig equation', '2cx)=1;$', 24, ['x=60', '300']),
    ('x in the power', 'use logarithms to solve', '3^x>=20;$', 35, ['(ln(20))÷(ln(3))', '2.73']),
    ('binomial, n not whole', 'binomial expansion', '(1+2x)^-1>;x²;$', 35, ['1-2x+4x²', '<(1)÷(2)']),
    ('arithmetic sum', 'arithmetic sequence', '5;3;20;$', 29, ['670']),
    ('sum to infinity', 'sum to infinity', '__12;/1_4>;$', 29, ['16']),
    ('circle from its equation', 'equation of circle', "x²+'Y²-6x+4'Y-12=0;$", 41, ['(3, -2)', 'Radius: 5']),
    ('sector', 'area of sector', '6;1.2;$', 23, ['Arc=7.2', 'Sector=21.6']),
    ('triangle, cosine rule', 'obtuse angle triangle', '7;8;___60;$', 34, ['c=7.5498']),
    ('factor theorem with a letter', 'factor theorem', "x^3>-7x+'K;x-2;$", 32, ['(x-2)(x-1)(x+3)', 'k = 6']),
    ('partial fractions', 'partial fractions', '/5x+1_(x-1)(x+2)>;$', 38, ['(2)÷(x-1)+(3)÷(x+2)']),
    ('implicit gradient', 'implicit', "x²+x'Y+'Y²=7;1;2;$", 29, ['(-2x-y)÷(x+2y)', '-(4)÷(5)']),
    ('parametric gradient', 'parametric equations', 'x²;2x;3;$', 31, ['(1)÷(t)', '(1)÷(3)']),
    ('trapezium rule', 'trapezium rule', 'lx);;1;3;4;$', 29, ['1.27161']),
    ('Newton-Raphson', 'newton raphson', 'x^3>-x-4;____2;2;$', 34, ['1.796613']),
    ('exponential model', 'exponential model', '___0;50;4;90;$', 33, ['A=50', 'k=0.146946']),
    ('connected rates', 'rate of increase', '/4πx^3>_3>;_10;5;$', 37, ['(1)÷(10π)']),
    ('inverse function', 'inverse function', '2x+3;$', 24, ['(x)÷(2)-(3)÷(2)']),
    ('suvat', 'constant acceleration', '_5;_2;6;$', 32, ['s=66', 'v=17']),
    ('projectile', 'projected', '20;30;$', 18, ['R=35.3479']),
    ('rough slope', 'rough slope', '20;5;_.3;$', 23, ['a=-0.58910', 'R=46.0449']),
    ('moments', 'uniform beam moments', '_4;10;0;0;30;1;$', 38, ['269.5', '122.5']),
    ('calculus in motion', 'displacement of particle', '_x^3>-6x²+9x;$', 40, ['3t²-12t+9', '6t-12']),
    ('pulley', 'pulley', '_5;3;$', 14, ['a=2.45', 'T=36.75']),
    ('binomial probability', 'binomial distribution', '15;.3;4;$', 32, ['0.218623']),
    ('normal probability', 'normally distributed', '50;8;;60;$', 32, ['0.89435']),
    ('binomial test', 'evidence proportion increased', '20;.4;;25;13;$', 45, ['0.021029', 'Reject H0']),
    ('test on a mean', 'mean has increased', '50;8;;25;16;54;$', 36, ['0.02275', 'Reject H0']),
]
# 2. (what, the keys, what must be there, what must not)
FIXES = [
    ('two points read off a log graph: n, and a from the intercept', '0"constants log graph"_;;3;6;21;2;3;5;$', ['Gradient=(5-2)÷(3-1)=1.5', 'log y=0.5+1.5log x', 'a=3.16227'], []),
    ('the log line of y=ab^x: a=10^-2, b=10^0.5', '0"constants log graph"_;;2;6;22;-1;5;.5;$', ['log y=-2+0.5x', 'a=0.01', 'b=3.16227'], []),
    ('a force that points left: its angle with i is over 90', '0"resultant bearing";;210;270;5;0;$', ['180-26.56505118', '153.4349488° from i'], ['153.4349488° above -i']),
    ('a trig graph in degrees starts from the Trigonometric window', '0"sketch the graph";s2x);$', ['Minimum | -540', 'Maximum | 540'], []),
    ('inverse sine keeps the first window', '0"sketch the graph";{SHIFT SIN}x);$', ['Minimum | -6.3'], []),
    ('sin beside a parabola keeps the first window', '0"sketch the graph";s2x);x²-3;$', ['Minimum | -6.3'], []),
    ('x times cos x keeps the first window', '0"sketch the graph";xc2x);$', ['Minimum | -6.3'], []),
    ('sin x + cos 2x starts from the Trigonometric window', '0"sketch the graph";3sx)+c2x)+1;$', ['Minimum | -540'], []),
    ('sin beside a constant starts from the Trigonometric window', '0"sketch the graph";s2x);.5;$', ['Minimum | -540'], []),
    ('a curve with no trig keeps the first window', '0"sketch the graph";x²;$', ['Minimum | -6.3'], []),
    ('the note under solve( says where > is', '0"solve the inequality"_;(x+1)(x-5)', ['SHIFT CATALOG, then the list'], []),
    ('> from that list', '0"solve the inequality"_;(x+1)(x-5){SHIFT CATALOG}__;0;', ['{x<-1,x>5}'], []),
    ('a letter in the curve: where it meets the axes', '0"stationary points";x²(x+3\'A);;$', ['Touches x-axis: | (0, 0)', 'Crosses x-axis: | (-3a, 0)'], []),
    ('e^(k ln 3) with k a number is 9', '0"solve the equation";x-e2l3)>=0;', ['{9}'], []),
    ('a curve in theta: dy/dx by theta', '0"stationary points";2sθ)-θ;;$', ['dy/dθ=2cos(θ)-1'], ['(a) Differentiate | dy/dθ=0']),
    ('a curve in t: dy/dx by t', "0\"stationary points\";'T²-6'T;$", ['dy/dt=2t-6'], []),
    ('displacement: when s > 0', '0"displacement of particle";_x^3>-6x²+9x;$', ['s > 0 for 0<t<3', 's > 0 for t>3'], []),
]
with ThreadPoolExecutor(12) as ex:
    a = list(ex.map(lambda t: seen('0"%s";%s' % (t[1], t[2]), 40), TASKS))
    b = list(ex.map(lambda t: seen(t[1], 18 if 'sketch' not in t[1] and 'inequality' not in t[1] else 0), FIXES))
all_keys = 0
for (name, w, k, n, want), (rc, s) in zip(TASKS, a):
    c = len(keys('0"%s";%s' % (w, k)).split())
    all_keys += c
    check('%s: the answer' % name, rc == 0 and all(flat(x) in Said(s) for x in want), ([x for x in want if flat(x) not in Said(s)], s[:200]))
    check('%s: %d keys, no more than %d' % (name, c, n), c <= n)
for (name, k, want, no), (rc, s) in zip(FIXES, b):
    check(name, rc == 0 and all(flat(x) in Said(s) for x in want) and not any(flat(x) in s for x in no), ([x for x in want if flat(x) not in Said(s)], s[:300]))
# a row a choice makes idle is passed over: DOWN from Logs in "Line: gradient, intercept" lands on Gradient=
rc, f = run(keys('0"constants log graph"_;;3;2_7;'))
check('idle rows are passed over: a 7 typed after Logs is the gradient', rc == 0 and 'Gradient= | (Line)' not in f[-1] and 'Intercept= | (Line)' in f[-1], f[-1][:300])

# 3. + off: the window stays as the calculator's own, whatever the graph
rc, f = run('HOME CATALOG ' + WORD('trig equation'), True)
check('+ off: no search at HOME', rc == 0 and 'Trig Equation' not in f[-1], f[-1][:100])
print('keys for the %d tasks: %d' % (len(TASKS), all_keys))
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
