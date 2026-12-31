#!/usr/bin/env python3
"""WRONGANS (23 Dec): the wrong answers of the hunt and three seen while merging, replayed from HOME on both boards.
Every form is found by its search words and filled in; the numbers wanted are worked by hand or by SymPy, never the
calculator's own.

    python3 tests/wronganstest.py [-v]          (SIM=... another build)"""
import os, re, subprocess, sys
from said import Said
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
V = '-v' in sys.argv
SIM = os.path.abspath(os.environ.get('SIM', '../sim/build/sim'))
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
NAMES = (('sin(', 'SIN'), ('cos(', 'COS'), ('tan(', 'TAN'), ('ln(', 'SHIFT EXP'), ('pi', 'SHIFT 7'), ('^2', 'SQUARE'))
ONE = {'x': 'XTT', '+': 'PLUS', '-': 'MINUS', '.': 'DOT', '(': 'LPAR', ')': 'RPAR', '=': 'SHIFT LPAR', ',': 'COMMA', '*': 'MUL', '/': 'DIV', '~': 'SHIFT DIV'}
TEMPL = (('frac{', 'FRAC'), ('sqrt{', 'SQRT'), ('e^{', 'EXP'), ('^{', 'POW'))


def keys(m):
    """The keys that type m: x is the x key, any other letter ALPHA; frac{a}{b}, sqrt{a}, e^{a}, ^{a}, ^2, sin( ..."""
    o, st = [], []
    while m:
        t = next((t for t in TEMPL if m.startswith(t[0])), None)
        f = next((f for f in NAMES if m.startswith(f[0])), None)
        if t: o.append(t[1]); st.append(t[1] == 'FRAC'); m = m[len(t[0]):]
        elif f: o += f[1].split(); m = m[len(f[0]):]
        elif m.startswith('}{') and st[-1]: o.append('DOWN'); st[-1] = False; m = m[2:]
        else:
            c, m = m[0], m[1:]
            if c == '}': o.append('RIGHT'); st.pop()
            else: o += ONE[c].split() if c in ONE else [c] if c.isdigit() else ['ALPHA', LET[c.upper()]]
    return o


def play(ks, board, deg, env={}):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_ROWS='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_BOARD=str(board), SIM_ALLROWS='1', **env)      # (ALLROWS: its keys count the rows a choice makes idle too)
    if deg: e['SIM_DEG'] = '1'
    p = subprocess.run([SIM] + ks, env=e, capture_output=True, timeout=300)
    return p.stderr.decode('latin1') + ('\nTEXT 0 0 EXIT %d' % p.returncode if p.returncode else '')


def texts(log):
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g[1], 16)), log)
    for a, b in (('\xe5\xc2', '^2'), ('\xe5\xc3', '^3'), ('\xb9', '/'), ('\x90', 'x'), ('\xa9', '*'), ('\x87', '-'), ('\x10', '<='), ('\x12', '>='), ('\x11', '!='),
                 ('\xe6\x4b', 'mu'), ('\xe6\x4f', 'pi'), ('\x86', 'sqrt'), ('\x9c', 'deg')): log = log.replace(a, b)
    return [m[3] for m in re.finditer(r'^(?:TEXT|MATH) (-?\d+) (-?\d+) (.*)$', log, re.M)]


def form(title, search, fields, board=1, deg=False, env={}):
    """All the text of a Question form's result, from HOME: found by its search words, filled in, NEXTTAB, read to the end, and its Working (EXE)"""
    ks = ['HOME', 'CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in search.upper()]
    log = play(ks, board, deg, env)
    rows = [t for t in texts(log[log.rfind('\nKEY '):]) if 'Search:' not in t]
    n = next((i for i, t in enumerate(rows) if t.startswith(title) and 'Question' in t), next((i for i, t in enumerate(rows) if t.startswith(title)), None))
    if n is None: return 'NOT FOUND ' + str(rows)
    ks += ['DOWN'] * n + ['EXE']
    for f in fields:
        if f == '': ks.append('DOWN')
        elif isinstance(f, int): ks += ['OK'] + ['DOWN'] * f + ['OK', 'DOWN']
        else: ks += keys(f) + ['EXE']
    log = play(ks + ['NEXTTAB'] + ['DOWN'] * 45 + ['EXE'] + ['DOWN'] * 40, board, deg, env)
    i = log.rfind('KEY NEXTTAB')
    return ' | '.join(dict.fromkeys(texts(log[i if i >= 0 else 0:])))


def command(word, args, board=1, deg=False):
    """A command found by HOME's search, its arguments typed (`x: ALPHA X), EXE, and its Working"""
    ks = ['HOME', 'CATALOG'] + [LET[c] for c in word.upper()] + ['EXE']
    for i, p in enumerate(args.split('`')): ks += keys(p) if not i else ['ALPHA', LET[p[0].upper()]] + keys(p[1:])
    log = play(ks + ['EXE'], board, deg) + play(ks + ['EXE', 'TOOLS', 'EXE'] + ['DOWN'] * 20, board, deg)
    return ' | '.join(dict.fromkeys(texts('KEY'.join(p for p in log.split('KEY') if re.match(r' (EXE|TOOLS|DOWN)', p)))))


C = []          # (name, what to run, words wanted, words not wanted)
def F(name, title, search, fields, want, no=(), boards=(1, 0), **kw):
    for b in boards:
        C.append(('%s (%s)' % (name, 'Edexcel' if b else 'AQA'), lambda b=b: form(title, search, fields, b, **kw), want, no))

def K(name, word, args, want, no=(), **kw):
    for b in (1, 0): C.append(('%s (%s)' % (name, 'Edexcel' if b else 'AQA'), lambda b=b: command(word, args, b, **kw), want, no))

#--- three seen while merging: R form with no greatest, R and F with a letter, points that are never in one line
R = 'R sin(x+', 'r sin'
for m in ('2+3sin(x)+4cos(x)', '3sin(x)+4cos(x)-1'):
    F('R form: 1/(%s) has no greatest' % m, *R, ['3sin(x)+4cos(x)', '', 'frac{1}{%s}' % m], ['no greatest or least'], ['Max='], deg=True)
F('R form: 1/(6+3sin x+4cos x) has: 1 and 1/11', *R, ['3sin(x)+4cos(x)', '', 'frac{1}{6+3sin(x)+4cos(x)}'], ['Max=1 at x=216.869', '0.0909'], ['no greatest'], deg=True)
S = 'Forces on a Slope', 'friction slope'
F('slope with a letter: R typed', *S, ['30', 'm', '', '', '20', '', '50'], ['leave them'], ['a= | ('], boards=(0,), deg=True)
F('slope with a letter: F typed', *S, ['', 'm', '', '0.5', '20', '', '', '10'], ['leave them'], [], boards=(0,), deg=True)
F('slope with a letter: as it was', *S, ['', 'm', '', '0.5', 'p'], ['(2p-gm)/(2m)'], [], boards=(0,), deg=True)
P = 'Points: Parallel', 'parallel paths'
for q in (['(0,0,0)', '(1,1,0)', '(2,p,1)'], ['(0,0,0)', '(1,2,3)', '(3,p,8)'], ['(1,p,2)', '(2,2p,4)', '(4,4p,9)']):
    F('points %s: no p' % q[2], *P, q, ['Never in one line', 'So no value of p'], ['p= |'], boards=(0,))
F('points: p=6', *P, ['(0,0,0)', '(1,2,3)', '(3,p,9)'], ['p= | 6', 'collinear'], boards=(0,))
F('points: never parallel to a direction', *P, ['(0,0,0)', '(1,p,2)', '', '', '(2,3,5)'], ['Never parallel'], ['p= |'], boards=(0,))
#--- 1. a binomial with a whole power: the estimate and the integral from the terms asked
B = 'Binomial Expansion', 'binomial exp'
F('binomial: (2-x/4)^7, 4 terms', *B, ['(2-frac{x}{4})^{7}', '4', '0.1', '0', '0.2'], ['117.21125', '23.4685', 'the first 4 terms'], ['23.46856'])
F('binomial: (1+2x)^5, 3 terms', *B, ['(1+2x)^{5}', '3', '', '0', '0.1'], ['0.1633333', 'An underestimate'], ['0.16549'])
F('binomial: (3-x)^5, 3 terms', *B, ['(3-x)^{5}', '3', '', '0', '1'], ['130.5'], ['estimate'])
F('binomial: x(1+2x)^5, 3 terms', *B, ['(1+2x)^{5}', '3', '', '0', '0.1', 'x'], ['0.0093333'], ['0.009507'], boards=(1,))
F('binomial: every term asked', *B, ['(1+2x)^{5}', '6', '', '0', '0.1'], ['0.16549866'])
#--- 2. the letter that takes x^2 away
N = 'Range of k', 'crossings'
D = 'Discriminant', 'discriminant'
for e, w in (('kx^2-3kx+5=0', '0<=k<(20)/(9)'), ('kx^2+4kx+3=0', '0<=k<(3)/(4)'), ('(k+2)x^2-2(k+2)x+7=0', '-2<=k<5')):
    F('no roots: ' + e, *N, [e, '', 2], [w, 'so it counts'], boards=(1,))
    F('no roots: ' + e, *D, [e, 2], [w, 'so it counts'], boards=(0,))
F('no roots: a line and a curve', *N, ['y=kx^2+1', 'y=2kx-3', 2], ['0<=k<4'], boards=(1,))
F('no roots: k^2x^2+kx+1=0 never has any', *D, ['k^2x^2+kx+1=0', 2], ['Always'], boards=(0,))
F('real roots: 5=0 at k=0', *N, ['kx^2-3kx+5=0', '', 3], ['k<0', 'k>=(20)/(9)', '5 = 0, never true'], ['k<=0'], boards=(1,))
F('real roots: 5=0 at k=0', *D, ['kx^2-3kx+5=0', 3], ['k<0', 'k>=(20)/(9)'], ['k<=0'], boards=(0,))
F('real roots: 4x+3=0 at k=0 has one', *N, ['kx^2+4x+3=0', '', 3], ['k<=(4)/(3)', 'one root, so it counts'], ['but'], boards=(1,))
F('two roots: not at k=0', *D, ['kx^2+4x+3=0', 0], ['k<(4)/(3)', 'but  | k!=0'], boards=(0,))
F('equal roots: 20/9 only', *D, ['kx^2-3kx+5=0', 1], ['k= | (20)/(9)', 'k = '], ['k= | 0'], boards=(0,))
F('equal roots: 20/9 only', *N, ['kx^2-3kx+5=0', '', 1], ['k=(20)/(9)'], ['or  |'], boards=(1,))
#--- 3. R form: the model's own greatest and least with x standing for something
F('R form: 10-(3sin+4cos), x is 20t', *R, ['3sin(x)+4cos(x)', '', '10-(3sin(x)+4cos(x))', '', '20t'], ['Max=15', 'Min=5', '1.8434', '10.8434'], ['Max=5'], boards=(1,), deg=True)
F('R form: 12+2sin+5cos, x is 15t', *R, ['2sin(x)+5cos(x)', '', '12+2sin(x)+5cos(x)', '', '15t'], ['Max=17.385', 'Min=6.614'], ['Max=5'], boards=(1,), deg=True)
#--- 11. A, B, C, D typed in the wrong order
X = 'Vectors: Points A', 'vectors points'
for p, w in ((('0,0', '4,4', '4,0', '0,4'), 'ACBD: a parallelogram'), (('0,0', '6,0', '1,2', '3,2'), 'ABDC: a trapezium')):
    F('ABCD crosses itself', *X, [''] + sum([q.split(',') + [''] for q in p], []), [w[:4], 'crosses itself', w[6:]], ['ABCD: a'], boards=(1,))
    F('ABCD crosses itself', *P, ['(%s)' % q for q in p], [w, 'crosses itself'], [], boards=(0,))
F('ABCD in order', *P, ['(0,0)', '(4,0)', '(4,3)', '(1,3)'], ['A trapezium'], ['crosses'], boards=(0,))
F('ABCD in order', *X, ',0,0,,4,0,,4,3,,1,3,'.split(','), ['ABCD: a trapezium'], ['crosses'], boards=(1,))
F('ABCD on one line', *P, ['(0,0)', '(1,1)', '(2,2)', '(5,5)'], ['one line'], ['trapezium'], boards=(0,))
#--- 4. an integral across an asymptote has no value; a removable or an integrable end has
A = 'Area Between', 'area between'
# (V210WRONG: it says so, and where)
for f, a, b, at in (('frac{1}{x-1}', '0', '3', 'x=1'), ('frac{1}{x^2}', '-1', '2', 'x=0'), ('frac{x}{x^2-4}', '0', '3', 'x=2'), ('frac{1}{cos(x)^2}', '0', 'pi', 'x='), ('tan(x)', '0', 'pi', 'x='), ('frac{1}{xln(x)}', '0.5', '2', 'x=1')):
    K('integral of %s from %s to %s' % (f, a, b), 'integrate', '%s,x,%s,%s' % (f, a, b), ['Diverges', 'not defined at ' + at], ['F(b)'])
K('integral that has a value: 1/(x-1)^2 from 2 to 3', 'integrate', 'frac{1}{(x-1)^2},x,2,3', ['| (1)/(2) |'], ['undefined'])
K('integral that has a value: 1/sqrt x from 0 to 4', 'integrate', 'frac{1}{sqrt{x}},x,0,4', ['| 4 |'], ['undefined'])
K('integral that has a value: tan x to pi/4', 'integrate', 'tan(x),x,0,frac{pi}{4}', ['(ln(2))/(2)'], ['undefined'])
F('area across an asymptote', *A, ['frac{1}{x^2}', '', '', '', '-1', '2'], ['Diverges', 'at x=0'], ['Area='], boards=(1,))
F('area across an asymptote', *A, ['frac{1}{x^2}', '', '', '-1', '2'], ['Diverges', 'at x=0'], ['Area='], boards=(0,))
F('area to a line across an asymptote', *A, ['frac{1}{x-1}', 1, 'x', '0', '3'], ['Diverges', 'at x=1'], ['Area='], boards=(0,))
F('area short of the asymptote: ln 2', *A, ['frac{1}{x-1}', '', '', '2', '3'], ['ln(2)'], ['undefined'], boards=(0,))
#--- 5-7. a differential equation: the root of the start's sign, and where the solution stops
E = 'Differential Equation', 'differential eq'
def DE(name, f, x0, y0, at='', when='', want=(), no=()):
    F('DE: ' + name, *E, ['', '', f, x0, y0, '', '', '', when, at], want, no, boards=(1,))
    F('DE: ' + name, *E, ['', '', f, x0, y0, at, when], [re.sub(r'^y=(?=-?\d+$)', 'y= | ', w) for w in want], no, boards=(0,))
DE('y below 0 stays below', 'frac{x}{y}', '0', '-3', '4', want=['y=-5'], no=['y=5'])
DE('... a circle', '-frac{x}{y}', '0', '-5', '3', want=['y=-4'], no=['y=4'])
DE('... x at y=-5', 'frac{x}{y}', '0', '-3', when='-5', want=['x= | ', ' 4'], no=['never'])
DE('... never y=5', 'frac{x}{y}', '0', '-3', when='5', want=['never'], no=['x= | 4'])
DE('... past the circle', '-frac{x}{y}', '0', '5', '6', want=['No value: it stops at x=5'])
DE('tank empty from 50', '-0.2sqrt{y}', '0', '25', '60', want=['y=0 (from x=50)'], no=['y=1', 'y= | 1'])
DE('... empty from 30', '-0.4sqrt{y}', '0', '36', '40', want=['y=0 (from x=30)'])
DE('... still 9 at 20', '-0.2sqrt{y}', '0', '25', '20', want=['y=9'], no=['stops'])
DE('y=1/(1-x) stops at 1', 'y^2', '0', '1', '3', want=['No value: it stops at x=1'], no=['Limit'])
DE('... y=2 at 1/2', 'y^2', '0', '1', '0.5', want=['y=2'], no=['stops'])
DE('... y=-0.5 never', 'y^2', '0', '1', when='-0.5', want=['never'])
F('DE: k from a second point, empty from 40', *E, ['', '', '-ksqrt{y}', '0', '16', '', '10', '9', '', '50'], ['(1)/(5)', 'y=0 (from x=40)'], ['y=1 ', 'y = 1 '], boards=(1,))
F('DE: no limit past an asymptote', *E, ['', '', 'y(1-y)', '0', '-1', '', '', '', '', '2'], ['stops at x=0.6931472'], ['Limit'], boards=(1,))
F('DE: a limit when it goes on', *E, ['', '', 'y(1-y)', '0', '0.5', '', '', '', '', '2'], ['0.880797', 'Limit of y= | 1'], ['stops'], boards=(1,))
# e^(x-y) is e^x e^-y (ln((3-e^0.4)/2) = -0.2822467); sqrt(xy) from (1,1): sqrt y = (x^1.5+2)/3
DE('e^(x-y)', 'e^{x-y}', '0', '0', '1', want=['y=1'], no=['Not separable'])
DE('e^(x-y) from y=1', 'e^{x-y}', '0', '1', '1', want=['ln('], no=['Not separable'])
DE('e^(2x+y)', 'e^{2x+y}', '0', '0', '0.2', want=['0.282246'], no=['Not separable'])
DE('sqrt(xy)', 'sqrt{xy}', '1', '1', '4', want=['11.11111'], no=['Not separable'])
DE('x+y is not separable', 'x+y', '0', '1', '1', want=['Not separable'])
#--- 8. a block that friction holds: T is the hanging weight
Q = 'Connected Particles', 'pulley table'
for m, n, mu, t in (('8', '2', '0.5', '19.6'), ('10', '3', '0.4', '29.4'), ('5', '1', '0.3', '9.8')):
    F('held at rest: T=%s' % t, *Q, [1, m, n, '', '', mu], ['At rest: a=0', 'T=%s N' % t, 'T = %s*g = %s N' % (n, t)])
F('it slides: T=29.4', *Q, [1, '4', '6', '', '', '0.25'], ['a=4.9', 'T=29.4'], ['At rest'])
#--- 9. transf with ALPHA X in the bracket
K('transf F(X), F(2X-4)', 'transf', '`f(`x),`f(2`x-4)', ['translation of 4 to', 'parallel to the x-axis', '(1)/(2)'], ['Stretch (y)'])
K('transf F(X), F(-X)', 'transf', '`f(`x),`f(-`x)', ['reflection in the y-axis'])
K('transf F(X), 3F(X)+1', 'transf', '`f(`x),3`f(`x)+1', ['factor 3', 'translation of 1 up'])
#--- 10. r equal to the critical value (n=4: it is 1-level exactly)
O = 'Correlation', 'correlation test'
F('correlation: 0.9 is the critical value', *O, ['0.9', '4', 2, '10'], ['|0.9| <= 0.9', 'Do not reject H0', 'not beyond it'], ['| Reject'])
F('correlation: 0.95 is the critical value', *O, ['-0.95', '4', 2, '5'], ['|-0.95| <= 0.95', 'Do not reject H0'], ['| Reject'])
F('correlation: 0.8054 only rounds to it', *O, ['0.8054', '5', 1, '5'], ['0.8054 > 0.80538', 'round to the same', 'tie'])
F('correlation: 0.91 is beyond it', *O, ['0.91', '4', 2, '10'], ['|0.91| > 0.9', 'Reject H0'], ['not beyond', 'round to'])
#--- messages
Z = 'Trapezium Rule', 'trapezium'
F('trapezium in Degree: sin x is in radians', *Z, ['sin(x)', '', '0', '90'], ['x is in radians', 'this is not the area'], ['Below the x-axis'], deg=True)
F('trapezium in Degree: no word for x^2', *Z, ['x^2', '', '0', '1'], ['0.34375'], ['in radians'], deg=True)
F('trapezium: all below the axis', *Z, ['x^2-9', '', '0', '2'], ['-15.25', 'Below the x-axis', 'Area= | 15.25'], ['not the area'])
M = 'Moments', 'moments'
F('a beam that tips', *M, ['', '10', '5', '2', '3', '20', '0'], ['=-49 N', 'It tips about support 1'])
F('a beam that tips the other way', *M, ['', '10', '5', '2', '3', '20', '10'], ['It tips about support 2'])
F('a beam that does not', *M, ['', '10', '5', '2', '3', '20', '4'], ['Uniform'], ['tips'])

if __name__ == '__main__':
    passed = 0
    with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex: got = list(ex.map(lambda c: c[1](), C))
    for (name, _, want, no), g in zip(C, got):
        miss = [w for w in want if w not in Said(g)] + ['NOT ' + w for w in no if w in g] + ['EXIT'] * ('EXIT' in g)
        passed += not miss
        if V or miss: print('ok  ' if not miss else 'FAIL', name, miss, g[:1500] if miss else '')
    print('passed %d of %d' % (passed, len(C)))
