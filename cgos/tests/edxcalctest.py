#!/usr/bin/env python3
"""EDXCALC (22 Dec): Edexcel A-level trig, calculus, numerical methods and differential equations, replayed from HOME.
Every form is found by its search words and filled in as a student would; the numbers wanted are the mark schemes'
(9MA0 Jun22, Jun23, Jun24) or worked by hand for the variants, never the calculator's own.

    python3 tests/edxcalctest.py [-v]          (SIM=... another build)"""
from formwork import with_work
from said import Said
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
SIM = os.path.abspath(os.environ.get('SIM', '../sim/build/sim'))
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
WORD = (('frac{', 'FRAC', 'f'), ('sqrt{', 'SQRT', 'p'), ('e^{', 'EXP', 'p'), ('^{', 'POW', 'p'))
FUN = (('sin(', 'SIN'), ('cos(', 'COS'), ('tan(', 'TAN'), ('ln(', 'SHIFT EXP'), ('pi', 'SHIFT 7'))
ONE = {'x': 'XTT', '^2': 'SQUARE', '+': 'PLUS', '-': 'MINUS', '.': 'DOT', '(': 'LPAR', ')': 'RPAR', '=': 'SHIFT LPAR', ',': 'COMMA'}


def keys(m):
    """The keys that type m: frac{a}{b}, sqrt{a}, e^{a}, ^{a}, ^2, sin( ... letters with ALPHA"""
    o, st = [], []
    while m:
        for w, k, s in WORD:
            if m.startswith(w): o.append(k); st.append(s); m = m[len(w):]; break
        else:
            f = next((f for f in FUN if m.startswith(f[0])), None)
            if f: o += f[1].split(); m = m[len(f[0]):]
            elif m.startswith('}{') and st[-1] == 'f': o.append('DOWN'); st[-1] = 'p'; m = m[2:]
            elif m[0] == '}': o.append('RIGHT'); st.pop(); m = m[1:]
            elif m.startswith('^2'): o.append('SQUARE'); m = m[2:]
            elif m[0] in ONE: o += ONE[m[0]].split(); m = m[1:]
            elif m[0].isdigit(): o.append(m[0]); m = m[1:]
            else: o += ['ALPHA', LET[m[0].upper()]]; m = m[1:]
    return o


def play(ks, board='1', deg=False):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_BOARD=board)
    if deg: e['SIM_DEG'] = '1'
    p = subprocess.run([SIM] + ks, env=e, capture_output=True, timeout=300)
    return with_work(p.stderr.decode('latin1'), lambda more: subprocess.run([SIM] + ks + more, env=e, capture_output=True, timeout=300).stderr.decode('latin1'))


def texts(log):
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g[1], 16)), log)
    for a, b in (('\xb9', '/'), ('\x90', 'x'), ('\xa9', '*'), ('\x87', '-'), ('\xe5\xc2', '^2')): log = log.replace(a, b)
    return [m[3] for m in re.finditer(r'^(?:TEXT|MATH) (-?\d+) (-?\d+) (.*)$', log, re.M)]


def form(title, search, fields, board='1', deg=False):
    """All the text of a Question form's result, from HOME: found by its search words, filled in, NEXTTAB, read to the end"""
    ks = ['HOME', 'CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in search.upper()]
    log = play(ks, board, deg)
    rows = [t for t in texts(log[log.rfind('\nKEY '):]) if 'Search:' not in t]
    n = next((i for i, t in enumerate(rows) if t.startswith(title) and 'Question' in t), next((i for i, t in enumerate(rows) if t.startswith(title)), None))
    if n is None: return 'NOT FOUND ' + str(rows)
    ks += ['DOWN'] * n + ['EXE']
    for f in fields:
        if f == '-': ks.append('DOWN')
        elif re.fullmatch(r'c\d', f): ks += ['OK'] + ['DOWN'] * int(f[1]) + ['OK', 'DOWN']
        else: ks += keys(f) + ['EXE']
    log = play(ks + ['NEXTTAB'] + ['DOWN'] * 45, board, deg)
    i = log.rfind('KEY NEXTTAB')
    return ' | '.join(dict.fromkeys(texts(log[i if i >= 0 else 0:])))


def cas(cmd, board='1', deg=False):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_CASTEXT='1', SIM_WORK='1', SIM_REASON='1', SIM_BOARD=board)
    if deg: e['SIM_DEG'] = '1'
    p = subprocess.run([SIM.encode(), b'--cas', cmd.encode('latin1')], env=e, capture_output=True, timeout=300)
    t = p.stderr.decode('latin1')
    for a, b in (('\xb9', '/'), ('\x90', 'x'), ('\xa9', '*'), ('\x87', '-'), ('\xe5\xc2', '^2')): t = t.replace(a, b)
    return t


C = []          # (name, what to run, words wanted, words not wanted)
def F(name, title, search, fields, want, no=(), **kw): C.append((name, lambda: form(title, search, fields, **kw), want, no))
def K(name, cmd, want, no=(), **kw): C.append((name, lambda: cas(cmd, **kw), want, no))

#--- integrals with letters (they said "undefined between the limits") ---------------------------
K('integrate: k through 1 of 1/(x+4)', 'integrate(K/(X+4),X,0,1)', ['Kln('], ['undefined'])        # k ln(5/4)
K('integrate: Ax from 0 to 2 is 2A', 'integrate(A*X,X,0,2)', ['2A'], ['undefined'])
K('integrate: a letter limit is F(n)-F(1)', 'integrate(X*ln(X),X,1,N)', ['Put the limits in', '+(1)/(4)'])
K('integrate: 1/(2x^2+x-1) by partial fractions', 'integrate(1/(2X^(2)+X-1),X)', ['ln((2X-1))', 'ln((X+1))', '/(3)'], ['ERROR'])
K('integrate: 2 ln 3 is ln 9', 'integrate(2/X,X,2.1,6.3)', ['= ln(9)'])
K('integrate: 3 ln 2 is ln 8', 'integrate(3/X,X,1.2,2.4)', ['= ln(8)'])
K('AQA: 2 ln 3 as it was', 'integrate(2/X,X,2.1,6.3)', ['2ln(3)'], ['ln(9)'], board='0')
#--- wording that lost marks ---------------------------------------------------------------------
K('diff: (sec(x/2)) squared', 'diff(X+tan(X/2),X)', ['(sec((X)/(2)))^2'], [')/(2))^2)'])
K('statpts: the factorised line', 'statpts((2X-3)/(X^(2)+4))', ['-2(X+1)(X-4) = 0'])
K('statpts: ... another', 'statpts(X^(3)-3X+2)', ['3(X-1)(X+1) = 0'])
K('AQA: statpts without it', 'statpts(X^(3)-3X+2)', ['x = -1 or x = 1'], ['3(X-1)(X+1) = 0'], board='0')
K('fixedpt: not settled, and where it goes', 'fixedpt((2e^(3X)-4)/(e^(3X)+4),1,4)', ['Not settled yet', '1.968 (3 d.p.)'])
K('fixedpt: ... cos x', 'fixedpt(cos(X),1,5)', ['0.739 (3 d.p.)'])
K('dsolve: T is the time', 'dsolve(T*Y,0,3)', ['T is the variable', 'Y=3e^((T^2)/(2))'])
K('dsolve: x is still x', 'dsolve(x*Y,0,3)', ['Y=3e^((x^2)/(2))'], ['T is the variable'])
#--- Show That -----------------------------------------------------------------------------------
F('show that: 1-sin^2 is cos^2', 'Show That', 'show that', ['frac{1}{frac{1}{sin(x)}-1}+frac{1}{frac{1}{sin(x)}+1}', '2tan(x)frac{1}{cos(x)}'], ['1 - sin^2(x) = cos^2(x)', '(2sin(x))/(cos^2(x))', 'As required'])
F('show that: ln of a product', 'Show That', 'show that', ['8xe^{4x^2-1}=frac{8}{x}', '4x^2+2ln(x)-1=0'], ['Take ln', 'As required'])
F('show that: ... to ln 2', 'Show That', 'show that', ['3xe^{2x}=frac{12}{x}', 'x+ln(x)=ln(2)'], ['As required'])
F('show that: not ln 3', 'Show That', 'show that', ['3xe^{2x}=frac{12}{x}', 'x+ln(x)=ln(3)'], [], ['As required'])
#--- Trapezium Rule, first principles ------------------------------------------------------------
F('trapezium: letters in the table', 'Trapezium Rule', 'trapezium', ['-', 'a,16.8,b,20.2,18.7,13.5', '3', '4'], ['h=0.2', 'A+2B', '124.9'])
F('first principles: sin x', 'Gradient from First', 'gradient from first', ['sin(x)'], ['(cos h-1)/(h)', 'sin(h)/(h)', 'cos(x)'])
F('first principles: 3cos 2x', 'Gradient from First', 'gradient from first', ['3cos(2x)'], ['-6sin(2x)'])
K('firstp: As h->0 names dy/dx', 'firstp(2x^(2))', ['dy/dx='])
F('first principles: the line is dy/dx', 'Gradient from First', 'gradient from first', ['2x^2'], ['dy/dx=', '4x+2h'])
#--- Area Between, Partial Fractions, Substitution, Parametric -----------------------------------
F('area: a curve and two lines, 384/35', 'Area Between', 'area between', ['8x-x^{frac{5}{2}}', 'c1', '48-12x', '8x'], ['(384)/(35)'])
F('partial fractions: k/((2-x)(x+4)) then -3 to 1', 'Partial Fractions', 'partial fr', ['frac{9+k}{(x-2)(x+4)}', 'c1', '-3', '1'], ['ln('], ['ERROR'])
F('substitution: x = a sin^2', 'Integration by Sub', 'integration by sub', ['sqrt{x}sqrt{a-x}', 'c1', 'a(sin(x))^2', '0', 'a'], ['a^2', '/(8)'], ['ERROR'])
F('parametric: 2pi + 4 root 2', 'Parametric Curve', 'parametric', ['8(sin(t))^2', '2sin(2t)+3sin(t)', '-', '-', '-', '0', 'frac{pi}{2}', '0', '4'], ['2\xe6O+4', '(0, (\xe6O)/(4))'])
F('parametric: the point (4,2) finds t', 'Parametric Curve', 'parametric', ['t^2+3', '2t', '-', '4', '2'], ['2t = 2: t = 1', 'y=x-2'])
F('parametric: ... a point not on it', 'Parametric Curve', 'parametric', ['t^2+3', '2t', '-', '4', '3'], ['No t gives this point'])
F('partial fractions: k from the integral = 21', 'Partial Fractions', 'partial fr', ['frac{3k-18}{(x+4)(x-2)}', 'c1', '-3', '1', '-', '21'], ['6-(21)/(ln(5))'])
F('tangent: from dy/dx and a point', 'Tangent and Normal', 'tangent and', ['2x+frac{1}{2}cos(x)', '0', '3', 'c1'], ['y=(x)/(2)+3', 'y-3='])
F('tangent: integers with ln', 'Tangent and Normal', 'tangent and', ['6ln(frac{sqrt{4x+100}}{2})', '0'], ['25y-3x=150ln(5)'])
#--- stationary points -----------------------------------------------------------------------------
F('stationary: every one from 0 to 20', 'Stationary Points', 'stationary points', ['8sin(frac{x}{2})-3x+9', '-', '0', '20'], ['1.45', '14.0', '4cos('])
F('stationary: ... in degrees too', 'Stationary Points', 'stationary points', ['8sin(frac{x}{2})-3x+9', '-', '0', '20'], ['1.45', '14.0'], deg=True)
F('stationary: the letter r', 'Stationary Points', 'stationary points', ['0.8r^2+frac{1680}{r}'], ["f'(r)=", '(1680)/(r^2)', '10.2', 'a minimum'], ['dy/dx'])   # r^3 = 1050
F('stationary: small angles, 2x+(1-x^2/2)/2 = 0', 'Stationary Points', 'stationary points', ['2x+frac{1}{2}cos(x)', 'c1', '-', '-', '-', '-', 'c1'], ['-0.24'])
#--- binomial, rates, roots -------------------------------------------------------------------------
F('binomial: 6x/(3+x)^2 has three terms', 'Binomial Expansion', 'binomial exp', ['frac{6x}{(3+x)^2}', '3'], ['(2x)/(3)-(4x^2)/(9)+(2x\xe5\xc3)/(9)'])
F('binomial: the estimate, 223/6750', 'Binomial Expansion', 'binomial exp', ['(3+x)^{-2}', '3', '-', '0.2', '0.4', '6x'], ['0.03303703704'])
F('rates: the rate of increase at 10', 'Connected Rates of', 'connected rat', ['45+220e^{0.05x}', 'c2', '-', '10'], ['18.1'])
F('root: 0.432 to 3 d.p.', 'Root: Sign Change', 'sign change', ['x=frac{2e^{3x}-4}{e^{3x}+4}', '-', '-', '0.432'], ['0.4315', '0.4325', 'Continuous'])
#--- trig -------------------------------------------------------------------------------------------
T = 'Trig Equation', 'trig equation'
F('trig: compound angles by tan', *T, ['2sin(2x)=cos(2x+30)', '0', '180'], ['cos 2x cos 30', '/ cos 2x: tan 2x', '9.5533', '99.5533'], deg=True)
F('trig: tan x = 3 root 3 shown', *T, ['2sin(x-60)=cos(x-30)', '0', '180', 'tan(x)=3sqrt{3}'], ['Shown', 'sin x cos 60', '79.1066'], deg=True)
F('trig: another, tan x = -2.8806', *T, ['3sin(x+45)=2cos(x-60)', '0', '360'], ['109.1445', '289.1445'], deg=True)
F('trig: A=23, B=-8, C=-15', *T, ['2tan(x)(8cos(x)+23(sin(x))^2)=8sin(2x)(1+(tan(x))^2)', '360', '540', 'sin(2x)(a(cos(x))^2+bcos(x)+c)=0'], ['23', '-8', '-15', '490.7057'], deg=True)
#--- models -----------------------------------------------------------------------------------------
W = 'Sine or Cosine Model', 'sine or cos'
F('model: |50 sin(0.25t+1.15)|', *W, ['c2', '-', '-', '-', '-', '50', '-', '1', '-', '720'], ['A = greatest = 50', '0.25t+1.15'], deg=True)
F('model: 31+29cos(9t+180)', *W, ['c1', '-', '29', '9', '-', '60', '-', '2'], ['31', '180'], deg=True)
F('model: least of 100+70sin(30t+70)', *W, ['-', '100', '70', '30', '70'], ['Least 30 at t=6.67'], deg=True)
F('R form: A from the greatest', 'R sin(x+', 'r sin', ['140cos(x)-480sin(x)', 'c2', 'A+140cos(x)-480sin(x)', '1500', '30t', 'frac{20}{3}'], ['1000', 'Least=500', '1032.6'], ['Undefined'], deg=True)
# 2+5sin(..) is 0 at some x: it goes to infinity both ways
F('R form: no greatest', 'R sin(x+', 'r sin', ['3sin(x)+4cos(x)', '-', 'frac{1}{2+3sin(x)+4cos(x)}'], ['no greatest or least'], ['Max='], deg=True)
F('exponential model: a starting rate', 'Exponential Model', 'exponential mod', ['c3', 'c3', '-', '0', '85', '-', '-', '-', '-', '10', '50', '30', '7.5'], ['A=55', '0.13636', '44.065', '7.4184'])
F('sector: r is a division, what is left', 'Arc and Sector', 'arc', ['-', '2.3', '27.6'], ['(27.6)/(2.3)=12', '0.8415927', '0.4207963'])
F('sector: ... r=5, arc 8', 'Arc and Sector', 'arc', ['5', '-', '8'], ['8/5 = 1.6', '0.7707963'])
#--- differential equations, implicit ---------------------------------------------------------------
D = 'Differential Equation', 'differential eq'
F('DE: V in the form 100/(e^(-kt)+4)', *D, ['c5', '-', 'frac{1}{10}v(25-v)', '0', '20', '-', '-', '-', '24'], ['+4)', '0.7167', '43.00'])
F('DE: delay and limit', *D, ['c5', '-', 'frac{3v}{(2t-1)(t+1)}', '2', '3'], ['V=(3(2t-1))/(t+1)', '30 minutes', 'upper limit'])
F('DE: k from a rate', *D, ['c9', '-', 'frac{k}{sqrt{r}}', '10', '16', '0.9', '-', '-', '-', '20'], ['=5.4t+10', '24.0577'])
F('DE: k from a second point', *D, ['c3', '-', 'frac{k}{sqrt{h}}', '0', '1.44', '-', '8', '3.24', '5'], ['0.513t+1.728', '18.4256'])
F('DE: cooling', *D, ['c1', '-', 'k(20-y)', '0', '80', '-', '5', '60', '30'], ['22.095'])
F('implicit: the normal does not meet it again', 'Implicit Curve', 'implicit curve', ['(x+y)^{3}=3x^2-3y-2', '1', '0', '-', 'c1'], ['y=-2(x-1)', '+60) = 0', 'no real roots', 'does not meet the curve'])
F('implicit: ... an ellipse it does meet', 'Implicit Curve', 'implicit curve', ['x^2+xy+y^2=7', '2', '1', '-', 'c1'], ['61)'], ['does not meet'])

passed = 0
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8'))) as ex: got = list(ex.map(lambda c: c[1](), C))
for (name, _, want, no), g in zip(C, got):
    miss = [w for w in want if w not in Said(g)] + ['NOT ' + w for w in no if w in g]
    passed += not miss
    if V or miss: print('ok  ' if not miss else 'FAIL', name, miss, g[:1500] if miss else '')
print('passed %d of %d' % (passed, len(C)))
