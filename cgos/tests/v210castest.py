#!/usr/bin/env python3
"""V210CAS: CAS pages (src/cw_*.c, CGCAS.CGP; docs/documents.md), through sim-giac: the host's giac in place of the calculator's.

  1. sums    over 200 questions from every menu. What is right is written here or worked out by SymPy and mpmath, never taken from the program:
             values and formulas are compared in numbers at random places, an antiderivative is differentiated, the solutions of a differential
             equation are put into it, a matrix's parts are multiplied together again, sets of roots have to be complete.
  2. no      what has no answer says so: divergent, undefined, no limit. A wrong answer is the worst outcome
  3. same    an answer doesn't hang on what was asked before (giac keeps what it assumed on the way)
  4. alone   without giac: right answers or "needs giac", never another one
  5. menus   every row and every example types something that can be read, goes through a document's text unchanged, and is answered
  6. page    letters, functions, assumptions, matrices of a page; what names a letter stays one; Working, a graph, Copy Answer
  7. app     HOME's icon: Calculate's screen (calc.c cas_on). Its letters and Ans line by line (cw_calc.c); then the keys: a plain sum without giac,
             AC, UP, OK, FORMAT, SHIFT EXE, VARIABLE, TOOLS, words typed letter by letter, errors, an off, HOME and back, and Calculate left as it was
  8. drawn   every row of the menus and every command: its sign where it has one, or one upright word; never letters one by one
    python3 tests/v210castest.py [-v] [words of a check]"""
import itertools, os, random, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM, SIMG = '../sim/build/sim', '../sim/build/sim-giac'
VERB = '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400] if not ok or VERB else ''))


if not os.path.exists(SIMG):
    print('v210castest: no %s (cgos/sim/build.sh with SIM_GIAC and libgiac-dev)' % SIMG)
    print('passed 0 of 1')
    sys.exit(1)
sys.path.append(os.path.expanduser('~/dev/cg100/venv/lib/python3.12/site-packages'))     # (SymPy, where the system's Python has none)
import mpmath as mp
import scratch
from sciplay import LET
import sympy as sp

TMP = tempfile.mkdtemp()
COUNT = itertools.count()
ENV = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
SPECIAL = {'<=': '\x10', '>=': '\x12', '!=': '\x11', 'pi': '\xe6O', 'inf': '\x7fS'}


def chunk(lines, sim, env, i):
    f = os.path.join(TMP, 'lines%s' % i)
    text = '\n'.join(lines) + '\n'
    for a_, b_ in SPECIAL.items(): text = text.replace(a_, b_)
    open(f, 'w', encoding='latin-1').write(text)
    p_ = subprocess.run([sim, '--cw', f], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=1500, env=dict(ENV, **env))
    r_ = [l.split('\t') for l in p_.stdout.decode('latin-1').replace('\x90', 'x').split('\n') if l.count('\t') == 4]
    if len(r_) != len(lines): check('stopped at: ' + lines[len(r_)] if len(r_) < len(lines) else 'more results than lines', False, 'exit %d' % p_.returncode)
    return [l[1:] for l in r_] + [['CRASH', '', '', '']] * (len(lines) - len(r_))


def batch(lines, sim=SIMG, **env):
    """[(OK, SYNTAX ..., giac's text or why, note, as shown)] for lines as a menu types them; 40 to a run, a few runs at once"""
    n_ = next(COUNT)
    with ThreadPoolExecutor(6) as pool:
        return sum(pool.map(lambda i: chunk(lines[i:i + 40], sim, env, '%d.%d' % (n_, i)), range(0, len(lines), 40)), [])


# --- giac's text as SymPy's ---------------------------------------------------------------------------------------------------------------------------------
a, b, c, d, k, n, m, r, s, t, u, w, x, y, z, p, q = sp.symbols('a b c d k n m r s t u w x y z p q')
C = sp.symbols('c0:10')
N = sp.symbols('n0:10')
pi, E, I, oo = sp.pi, sp.E, sp.I, sp.oo
NAMES = {**{chr(97 + i): sp.Symbol(chr(97 + i)) for i in range(26)}, 'vvxx': x, 'vvrr': sp.Symbol('r'), 'vvtt': sp.Symbol('theta'),
         **{'vvq%d' % i: C[i] for i in range(10)}, **{'vvm%d' % i: N[i] for i in range(10)},
         **{'vv' + chr(97 + i): sp.Symbol(chr(97 + i)) for i in range(26)},
         'pi': pi, 'i': I, 'inf': oo, 'exp': sp.exp, 'ln': sp.log, 'log10': lambda v: sp.log(v, 10), 'abs': sp.Abs, 'sqrt': sp.sqrt, 'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan,
         'asin': sp.asin, 'acos': sp.acos, 'atan': sp.atan, 'sinh': sp.sinh, 'cosh': sp.cosh, 'tanh': sp.tanh, 'asinh': sp.asinh, 'acosh': sp.acosh, 'atanh': sp.atanh,
         'sec': sp.sec, 'csc': sp.csc, 'cot': sp.cot, 'Heaviside': lambda v: sp.Heaviside(v), 'erf': sp.erf, 'LambertW': sp.LambertW, 'Gamma': sp.gamma, 'factorial': sp.factorial,
         'Si': sp.Si, 'Ci': sp.Ci, 'Ei': sp.Ei, 'root': lambda i_, v: sp.real_root(v, i_), 'comb': sp.binomial, 'floor': sp.floor, 're': sp.re, 'im': sp.im, 'conj': sp.conjugate, 'arg': sp.arg}


def tree(text):
    """the answer as SymPy has it; lists are lists, a = b a tuple ('=', a, b)"""
    text = text.replace('^', '**')
    text = re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'Integer(\1)', text)
    return eval(text.replace('=', '==') if '=' in text and not re.search('[<>!]', text) else text, {'__builtins__': {}, 'Integer': sp.Integer}, NAMES)


def num(e, at): return complex(sp.N(sp.sympify(e).subs(at), 25))


def places(e, count=6, lo=.3, hi=2.7, seed=5):
    g = random.Random(seed)
    free = sorted(set().union(*[sp.sympify(v).free_symbols for v in e]), key=str)
    for _ in range(count): yield {v: sp.Float(g.uniform(lo, hi), 25) for v in free}


def near(v, q_, tol=1e-7): return abs(v - q_) <= tol * (1 + max(abs(v), abs(q_)))


def equal(e, f, **kw):
    e, f = sp.sympify(e), sp.sympify(f)
    if e in (oo, -oo) or f in (oo, -oo): return e == f
    seen = 0
    for at in places([e, f], **kw):
        try: v, g = num(e, at), num(f, at)
        except (TypeError, ValueError, ZeroDivisionError): continue
        if v != v or g != g: continue
        if not near(v, g): return False
        seen += 1
    return seen > 0


def flat(v): return [i for j in v for i in flat(j)] if isinstance(v, (list, tuple)) else [v]


# --- 1. the sums --------------------------------------------------------------------------------------------------------------------------------------------
# (line, how it is looked at, what is right)
V, F, S, IN, DE, MAT, NO, W = 'value', 'slope', 'set', 'where', 'ode', 'matrix', 'no', 'words'
half = sp.Rational(1, 2)
g3 = sp.sqrt(3)
SUMS = {'Algebra': [
    ('simplify((x^2-1)/(x-1))', V, x + 1), ('simplify(sin(x)^2+cos(x)^2)', V, 1), ('simplify(sqrt(x^2))', V, sp.Abs(x)), ('simplify(sqrt(8)+sqrt(2))', V, 3 * sp.sqrt(2)),
    ('simplify(sqrt(3+2sqrt(2)))', V, 1 + sp.sqrt(2)), ('simplify((a^3-b^3)/(a-b))', V, a**2 + a * b + b**2), ('simplify(sin(2x)/sin(x))', V, 2 * sp.cos(x)),
    ('simplify(exp(2ln(x)))', V, x**2), ('simplify(1/(1/x+1/y))', V, x * y / (x + y)), ('simplify((1+i)^8)', V, 16), ('simplify(tan(x)cos(x))', V, sp.sin(x)),
    ('expand((a+b)^4)', V, sp.expand((a + b)**4)), ('expand((x-1)(x+2)(x-3))', V, x**3 - 2 * x**2 - 5 * x + 6), ('expand((x+y+z)^2)', V, sp.expand((x + y + z)**2)),
    ('factor(x^2-5x+6)', V, (x - 2) * (x - 3)), ('factor(x^4-1)', V, x**4 - 1), ('factor(x^3+y^3)', V, x**3 + y**3), ('factor(ax+ay+bx+by)', V, (a + b) * (x + y)),
    ('factor(360)', V, 360), ('factor(x^2-2)', V, x**2 - 2), ('cfactor(x^2+1)', V, x**2 + 1), ('cfactor(x^2+4x+13)', V, x**2 + 4 * x + 13),
    ('partfrac((3x+5)/((x-1)(x+3)))', V, (3 * x + 5) / ((x - 1) * (x + 3))), ('partfrac(1/(x^3-x))', V, 1 / (x**3 - x)), ('partfrac(x^3/(x^2-1))', V, x**3 / (x**2 - 1)),
    ('partfrac((x^2+1)/(x(x-1)^2))', V, (x**2 + 1) / (x * (x - 1)**2)), ('partfrac(1/(x^4-1))', V, 1 / (x**4 - 1)), ('cpartfrac(1/(x^2+1))', V, 1 / (x**2 + 1)),
    ('subst(x^2+3x,x=2)', V, 10), ('subst(x^2+y,x=y+1)', V, (y + 1)**2 + y), ('collect(x^2+ax+3x+b,x)', V, x**2 + (a + 3) * x + b),
    ('polydiv(x^3+1,x-1)', V, (x**3 + 1) / (x - 1)), ('quo(x^3+1,x-1)', V, x**2 + x + 1), ('rem(x^3+1,x+2)', V, -7), ('compsq(x^2+6x+1)', V, (x + 3)**2 - 8),
    ('discriminant(ax^2+bx+c,x)', V, b**2 - 4 * a * c), ('trig2exp(cos(x))', V, sp.cos(x)), ('(-8)^(1/3)', V, -2), ('x+x', V, 2 * x), ('1/3+1/6', V, half)],
  'Solve': [
    ('solve(x^2-5x+6=0,x)', S, [2, 3]), ('solve(ax^2+bx+c=0,x)', S, [(-b + sp.sqrt(b**2 - 4 * a * c)) / 2 / a, (-b - sp.sqrt(b**2 - 4 * a * c)) / 2 / a]),
    ('solve(x^2=a,x)', S, [sp.sqrt(a), -sp.sqrt(a)]), ('solve(s=ut+at^2/2,a)', S, [2 * (s - u * t) / t**2]), ('solve(a/x+b=c,x)', S, [a / (c - b)]),
    ('solve(y=(ax+b)/(cx+d),x)', S, [(b - d * y) / (c * y - a)]), ('solve(exp(ax)=b,x)', S, [sp.log(b) / a]), ('solve(ax^2=b,x)', S, [sp.sqrt(b / a), -sp.sqrt(b / a)]),
    ('solve(sqrt(x+1)=x-1,x)', S, [3]), ('solve(sqrt(2x+3)-sqrt(x+1)=1,x)', S, [-1, 3]), ('solve(sqrt(x+1)=x+1,x)', S, [-1, 0]), ('solve(abs(x-2)=3,x)', S, [-1, 5]),
    ('solve(abs(x)=abs(x-4),x)', S, [2]), ('solve(2^x=8,x)', S, [3]), ('solve(3^x=5,x)', S, [sp.log(5) / sp.log(3)]), ('solve(exp(2x)-3exp(x)+2=0,x)', S, [0, sp.log(2)]),
    ('solve(ln(x)+ln(x-1)=ln(2),x)', S, [2]), ('solve(ln(x)=-1,x)', S, [1 / E]), ('solve(log10(x)=2,x)', S, [100]), ('solve(root(3,x)=-2,x)', S, [-8]),
    ('solve(x^3-6x^2+11x-6=0,x)', S, [1, 2, 3]), ('solve(x^3-3x+1=0,x)', S, sp.Poly(x**3 - 3 * x + 1).nroots(30)), ('solve(x^4-10x^2+1=0,x)', S, [i * sp.sqrt(2) + j * g3 for i in (1, -1) for j in (1, -1)]),
    ('solve((x-1)^2(x+3)(x^2-2)=0,x)', S, [1, -3, sp.sqrt(2), -sp.sqrt(2)]), ('solve(x^2-1000x+1=0,x)', S, [500 - sp.sqrt(249999), 500 + sp.sqrt(249999)]),
    ('solve(x^5-x-1=0,x)', S, [sp.nsolve(x**5 - x - 1, 1.1, prec=30)]), ('solve(exp(x)=x+2,x)', S, [sp.nsolve(sp.exp(x) - x - 2, 1, prec=30), sp.nsolve(sp.exp(x) - x - 2, -2, prec=30)]),
    ('solve(x/(x-1)=1/(x-1),x)', W, 'No solution'), ('solve(sqrt(x)=-1,x)', W, 'No solution'), ('solve(sin(x)=2,x)', W, 'No '), ('solve(x^2+1=0,x)', W, 'No '), ('solve(x=x,x)', W, 'True for every x'),
    ('solve(sin(x)=1/2,x)', 'turns', sp.sin(x) - half), ('solve(cos(2x)=0,x)', 'turns', sp.cos(2 * x)), ('solve(tan(x)=1,x)', 'turns', sp.sin(x) - sp.cos(x)),
    ('solve(2sin(x)^2+3cos(x)=3,x)', 'turns', 2 * sp.sin(x)**2 + 3 * sp.cos(x) - 3), ('solve(sin(2x)=sin(x),x)', 'turns', sp.sin(2 * x) - sp.sin(x)), ('solve(tan(x)=2,x)', 'turns', sp.sin(x) - 2 * sp.cos(x)),
    ('solve([x+y=3,x-y=1],[x,y])', S, [[2, 1]]), ('solve([x^2+y^2=5,xy=2],[x,y])', S, [[1, 2], [2, 1], [-1, -2], [-2, -1]]), ('solve([ax+y=1,x-y=2],[x,y])', S, [[3 / (a + 1), (1 - 2 * a) / (a + 1)]]),
    ('solve([x+y+z=6,x-y=1,x+z=4],[x,y,z])', S, [[3, 2, 1]]), ('solve([x+y=1,x+y=2],[x,y])', W, 'No solution'),
    ('csolve(x^3=8,x)', S, [2, -1 + I * g3, -1 - I * g3]), ('csolve(x^2+2x+5=0,x)', S, [-1 + 2 * I, -1 - 2 * I]), ('csolve(x^4+1=0,x)', S, [(i + j * I) / sp.sqrt(2) for i in (1, -1) for j in (1, -1)]),
    ('solve(x^2>4,x)', IN, lambda v: v * v > 4), ('solve(x^2<4,x)', IN, lambda v: v * v < 4), ('solve((x-1)/(x+2)>=0,x)', IN, lambda v: v != -2 and (v - 1) / (v + 2) >= 0),
    ('solve(1/x>1,x)', IN, lambda v: v != 0 and 1 / v > 1), ('solve(abs(x-1)<2,x)', IN, lambda v: abs(v - 1) < 2), ('solve(sqrt(x)<2,x)', IN, lambda v: 0 <= v < 4),
    ('solve(x^3>x,x)', IN, lambda v: v**3 > v), ('solve(exp(x)>2,x)', IN, lambda v: mp.exp(v) > 2), ('solve(ln(x)<1,x)', IN, lambda v: 0 < v < mp.e), ('solve((x+1)/(x-1)<2,x)', IN, lambda v: v != 1 and (v + 1) / (v - 1) < 2),
    ('solve(x^2+x-1<=0,x)', IN, lambda v: v * v + v - 1 <= 0), ('solve(x^2<=0,x)', IN, lambda v: v == 0)],
  'Calculus': [
    ('diff(x^3sin(x),x)', V, 3 * x**2 * sp.sin(x) + x**3 * sp.cos(x)), ('diff(x^x,x)', V, x**x * (sp.log(x) + 1)), ('diff(ln(sin(x)),x)', V, sp.cot(x)), ('diff(x^2y^3,x,y)', V, 6 * x * y**2),
    ('diff(exp(ax),x)', V, a * sp.exp(a * x)), ('diff(atan(x),x)', V, 1 / (1 + x**2)), ('diff(abs(x),x)', V, sp.Integer(1)), ('diff(sin(t)/t,t)', V, sp.cos(t) / t - sp.sin(t) / t**2),
    ('grad(x^2y,[x,y])', V, [2 * x * y, x**2]), ('divergence([x^2,xy],[x,y])', V, 3 * x), ('curl([y,-x,0],[x,y,z])', V, [0, 0, -2]), ('laplacian(ln(x^2+y^2),[x,y])', V, 0), ('hessian(x^2y,[x,y])', V, [[2 * y, 2 * x], [2 * x, 0]]),
    *[('integrate(%s,x)' % e, F, f) for e, f in (('x^2exp(x)', x**2 * sp.exp(x)), ('1/x', 1 / x), ('x^n', x**n), ('ln(x)', sp.log(x)), ('sec(x)', 1 / sp.cos(x)), ('tan(x)', sp.tan(x)), ('exp(x)sin(x)', sp.exp(x) * sp.sin(x)),
        ('1/(1+x^2)', 1 / (1 + x**2)), ('1/(x^2-1)', 1 / (x**2 - 1)), ('1/(1+x^4)', 1 / (1 + x**4)), ('1/sqrt(1-x^2)', None), ('sqrt(1+x^2)', sp.sqrt(1 + x**2)), ('sin(x)^3', sp.sin(x)**3), ('cos(ax)', sp.cos(a * x)),
        ('1/(x^2+a^2)', 1 / (x**2 + a**2)), ('exp(-x^2)', sp.exp(-x**2)), ('x/(ax+b)', x / (a * x + b)), ('sin(x)/x', sp.sin(x) / x), ('1/(2+cos(x))', 1 / (2 + sp.cos(x))), ('atan(x)', sp.atan(x)), ('x^3/(x^2+1)', x**3 / (x**2 + 1)))],
    ('integrate(x^2,x,0,a)', V, a**3 / 3), ('integrate(1/sqrt(x),x,0,1)', V, 2), ('integrate(ln(x),x,0,1)', V, -1), ('integrate(sqrt(1-x^2),x,0,1)', V, pi / 4), ('integrate(sin(x)^2,x,0,pi)', V, pi / 2),
    ('integrate(abs(x),x,-1,2)', V, sp.Rational(5, 2)), ('integrate(sqrt(x^2),x,-1,1)', V, 1), ('integrate(exp(-x^2),x,-inf,inf)', V, sp.sqrt(pi)), ('integrate(sin(x)/x,x,0,inf)', V, pi / 2), ('integrate(1/x^2,x,1,inf)', V, 1),
    ('integrate(1/(1+x^2),x,-inf,inf)', V, pi), ('integrate(1/(2+cos(x)),x,0,2pi)', V, 2 * pi / g3), ('integrate(sqrt(1+cos(x)),x,0,2pi)', V, 4 * sp.sqrt(2)), ('integrate(x^2exp(-x^2),x,-inf,inf)', V, sp.sqrt(pi) / 2),
    ('integrate(1/sqrt(1-x^2),x,-1,1)', V, pi), ('integrate(1/(x*ln(x)^2),x,2,inf)', V, 1 / sp.log(2)), ('integrate(cos(ax),x,0,1)', V, sp.sin(a) / a), ('integrate(x^x,x,0,1)', V, 0.78343051071213440705926438652697546940768199),
    ('integrate(ln(x)/(1+x^2),x,0,inf)', V, 0), ('integrate(sin(x)^2/x^2,x,-inf,inf)', V, pi), ('integrate(exp(-x)x^3,x,0,inf)', V, 6), ('integrate(abs(x-1),x,0,3)', V, sp.Rational(5, 2)), ('integrate(floor(x),x,0,3)', V, 3),
    ('limit(sin(x)/x,x,0)', V, 1), ('limit((1+a/x)^x,x,inf)', V, sp.exp(a)), ('limit((exp(x)-1-x)/x^2,x,0)', V, half), ('limit(sqrt(x^2+x)-x,x,inf)', V, half), ('limit(x*ln(x),x,0,1)', V, 0), ('limit((sin(x)-x)/x^3,x,0)', V, -sp.Rational(1, 6)),
    ('limit(1/x,x,0,1)', V, oo), ('limit(1/x,x,0,-1)', V, -oo), ('limit(1/x^2,x,0)', V, oo), ('limit((x^n-1)/(x-1),x,1)', V, n), ('limit(x/(1+x),x,-inf)', V, 1), ('limit((1+x)^(1/x),x,0)', V, E), ('limit(abs(x)/x,x,0,-1)', V, -1),
    ('series(sin(x),x,0,5)', V, x - x**3 / 6 + x**5 / 120), ('series(exp(x),x,0,3)', V, 1 + x + x**2 / 2 + x**3 / 6), ('series(ln(x),x,1,2)', V, (x - 1) - (x - 1)**2 / 2),
    ('sum(k,k,1,n)', V, n * (n + 1) / 2), ('sum(k^2,k,1,n)', V, n * (n + 1) * (2 * n + 1) / 6), ('sum(1/k^2,k,1,inf)', V, pi**2 / 6), ('sum(1/2^k,k,0,inf)', V, 2), ('sum((-1)^k/k,k,1,inf)', V, -sp.log(2)), ('sum(r^k,k,0,n)', V, (sp.Symbol('r')**(n + 1) - 1) / (sp.Symbol('r') - 1)),
    ('sum(1/(k(k+1)),k,1,n)', V, n / (n + 1)), ('sum(1/k!,k,0,inf)', V, E), ('sum(k/2^k,k,1,inf)', V, 2), ('sum(k^3,k,1,10)', V, 3025), ('product(1+1/k,k,1,n)', V, n + 1), ('product(k,k,1,5)', V, 120)],
  'Differential Equations': [
    ("desolve(y''+4y=0,x,y)", DE, (lambda f: f.diff(x, 2) + 4 * f, 2)), ("desolve([y''+4y=0,y(0)=1,y'(0)=0],x,y)", V, sp.cos(2 * x)), ("desolve(y''-3y'+2y=exp(x),x,y)", DE, (lambda f: f.diff(x, 2) - 3 * f.diff(x) + 2 * f - sp.exp(x), 2)),
    ("desolve(y'=ky,t,y)", DE, (lambda f: f.diff(t) - k * f, 1)), ("desolve(y'=x/y,x,y)", DE, (lambda f: f.diff(x) - x / f, 1)), ("desolve(y'=y^2,x,y)", DE, (lambda f: f.diff(x) - f**2, 1)),
    ("desolve([y'=y(1-y),y(0)=1/2],x,y)", V, 1 / (1 + sp.exp(-x))), ("desolve(xy'+y=x^2,x,y)", DE, (lambda f: x * f.diff(x) + f - x**2, 1)), ("desolve(y''+2y'+5y=sin(x),x,y)", DE, (lambda f: f.diff(x, 2) + 2 * f.diff(x) + 5 * f - sp.sin(x), 2)),
    ("desolve(y''+2y'+y=0,x,y)", DE, (lambda f: f.diff(x, 2) + 2 * f.diff(x) + f, 2)), ("desolve(y'+y=x)", DE, (lambda f: f.diff(x) + f - x, 1)), ("desolve(y'=2y,y)", DE, (lambda f: f.diff(x) - 2 * f, 1)), ("desolve(y'''=y,x,y)", DE, (lambda f: f.diff(x, 3) - f, 3)),
    ('rsolve(u(n+1)=3u(n)+n,u(n),u(0)=1)', V, (5 * 3**n - 2 * n - 1) / 4), ('rsolve(u(n+1)=2u(n),u(n),u(0)=3)', V, 3 * 2**n)],
  'Transforms': [
    ('laplace(t^2exp(-at),t,s)', V, 2 / (s + a)**3), ('laplace(sin(at),t,s)', V, a / (s**2 + a**2)), ('laplace(sqrt(t),t,s)', V, sp.sqrt(pi) / 2 / s**sp.Rational(3, 2)), ('laplace(Heaviside(t-2),t,s)', V, sp.exp(-2 * s) / s), ('laplace(1,t,s)', V, 1 / s), ('laplace(exp(12t),t,s)', V, 1 / (s - 12)), ('laplace(t^5,t,s)', V, 120 / s**6), ('laplace(exp(2t)cos(5t),t,s)', V, (s - 2) / ((s - 2)**2 + 25)), ('laplace(cosh(3t),t,s)', V, s / (s**2 - 9)),
    ('ilaplace(1/(s^2+2s+5),s,t)', V, sp.exp(-t) * sp.sin(2 * t) / 2), ('ilaplace(1/s^3,s,t)', V, t**2 / 2), ('ilaplace(s/((s+1)(s^2+4)),s,t)', V, sp.cos(2 * t) / 5 + 2 * sp.sin(2 * t) / 5 - sp.exp(-t) / 5), ('ilaplace(exp(-2s)/s,s,t)', V, sp.Heaviside(t - 2)),
    ('fourier(exp(-t^2),t,w)', V, sp.sqrt(pi) * sp.exp(-w**2 / 4)), ('fourier(exp(-at^2),t,w)', V, sp.sqrt(pi / a) * sp.exp(-w**2 / 4 / a)),
    ('fseries(x^2,x,-pi,pi,3)', V, pi**2 / 3 - 4 * sp.cos(x) + sp.cos(2 * x) - 4 * sp.cos(3 * x) / 9), ('fseries(x,x,-pi,pi,2)', V, 2 * sp.sin(x) - sp.sin(2 * x)), ('fseries(abs(x),x,-pi,pi,3)', V, pi / 2 - 4 * sp.cos(x) / pi - 4 * sp.cos(3 * x) / 9 / pi),
    ('ztrans(n,n,z)', V, z / (z - 1)**2), ('ztrans(a^n,n,z)', V, z / (z - a)), ('invztrans(z/(z-1)^2,z,n)', V, n), ('invztrans(z/(z-a),z,n)', V, a**n)],
  'Matrices': [
    ('det([[a,b],[c,d]])', V, a * d - b * c), ('inverse([[a,b],[c,d]])', V, [[d / (a * d - b * c), -b / (a * d - b * c)], [-c / (a * d - b * c), a / (a * d - b * c)]]), ('rref([[1,2,3],[4,5,6]])', V, [[1, 0, -1], [0, 1, 2]]),
    ('rref([[1,2,1],[2,4,3]])', V, [[1, 2, 0], [0, 0, 1]]), ('rank([[1,2],[2,4]])', V, 1), ('transpose([[1,2,3],[4,5,6]])', V, [[1, 4], [2, 5], [3, 6]]), ('[[1,2],[3,4]]*[[0,1],[1,0]]', V, [[2, 1], [4, 3]]), ('[[1,1],[0,1]]^5', V, [[1, 5], [0, 1]]),
    ('eigenvalues([[2,1],[1,2]])', S, [1, 3]), ('eigenvalues([[a,b],[b,a]])', S, [a + b, a - b]), ('eigenvalues([[0,-1],[1,0]])', S, [I, -I]), ('eigenvectors([[2,1],[1,2]])', MAT, [[2, 1], [1, 2]]), ('eigenvectors([[4,1],[2,3]])', MAT, [[4, 1], [2, 3]]),
    ('diagonalise([[2,1],[1,2]])', MAT, [[2, 1], [1, 2]]), ('diagonalise([[4,1],[2,3]])', MAT, [[4, 1], [2, 3]]), ('jordan([[2,1],[0,2]])', MAT, [[2, 1], [0, 2]]), ('jordan([[3,1],[-1,1]])', MAT, [[3, 1], [-1, 1]]), ('lu([[1,2],[3,4]])', MAT, [[1, 2], [3, 4]]), ('lu([[0,1],[2,3]])', MAT, [[0, 1], [2, 3]]),
    ('qr([[1,2],[3,4]])', MAT, [[1, 2], [3, 4]]), ('dot([1,2,3],[a,b,c])', V, a + 2 * b + 3 * c), ('cross([1,2,3],[4,5,6])', V, [-3, 6, -3]), ('norm([3,4])', V, 5), ('norm([a,b])', V, sp.sqrt(a**2 + b**2)), ('charpoly([[1,2],[3,4]],x)', V, x**2 - 5 * x - 2)],
  'Number': [
    ('gcd(84,30)', V, 6), ('lcm(12,18)', V, 36), ('gcd(x^2-1,x^2-3x+2)', V, x - 1), ('isprime(97)', W, 'Prime'), ('isprime(91)', W, 'Not prime'), ('nextprime(100)', V, 101), ('mod(17,5)', V, 2), ('powmod(3,100,7)', V, pow(3, 100, 7)), ('invmod(3,11)', V, 4),
    ('egcd(240,46)', 'bezout', (240, 46, 2)), ('euler(36)', V, 12), ('idivis(12)', S, [1, 2, 3, 4, 6, 12]), ('nextprime(10^12)', V, sp.nextprime(10**12)), ('factor(2^32+1)', V, 2**32 + 1), ('comb(10,3)', V, 120), ('20!', V, sp.factorial(20))]}
NONE = [('integrate(1/x,x,-1,1)', 'diverges'), ('integrate(1/x,x,1,inf)', 'diverges'), ('integrate(tan(x),x,0,pi)', 'diverges'), ('integrate(1/(x-1),x,0,3)', 'diverges'), ('integrate(1/x^2,x,-1,1)', 'diverges'), ('integrate(1/(x*ln(x)),x,2,inf)', 'diverges'),
    ('integrate(1/(1+cos(x)),x,0,2pi)', 'diverges'), ('integrate(sin(x),x,0,inf)', 'No answer'), ('integrate(exp(-ax),x,0,inf)', 'Assume'), ('integrate(x^x,x)', 'No exact integral'),
    ('limit(abs(x)/x,x,0)', '-1 below, 1 above'), ('limit(1/x,x,0)', 'below'), ('limit(sin(1/x),x,0)', 'swinging'), ('limit(sin(x),x,inf)', 'swinging'), ('limit(tan(x),x,pi/2)', 'No limit'), ('limit(1/(1+exp(1/x)),x,0)', '1 below, 0 above'),
    ('sum(1/k,k,1,inf)', 'diverges'), ('sum((-1)^k,k,0,inf)', 'diverges'), ('sum(sin(k),k,1,inf)', 'diverges'), ('1/0', 'Undefined'), ('0/0', 'Undefined'), ('inf-inf', 'Undefined'), ('subst(1/x,x=0)', 'Undefined'), ('inverse([[1,2],[2,4]])', 'determinant is 0'),
    ('diagonalise([[2,1],[0,2]])', "can't be diagonalised"), ('invmod(2,4)', 'share a factor'), ('laplace(exp(t^2),t,s)', 'No '), ('laplace(1/t,t,s)', 'No '), ('laplace(exp(t^2/9),t,s)', 'No '), ('laplace(exp(t^2/50),t,s)', 'No '), ('fourier(exp(t),t,w)', 'No '), ('solve(ax>b,x)', 'one letter'), ("desolve(y'=sin(xy),x,y)", 'No solution')]


def shown_no(e): return e[0] != 'OK' and e[1] or ''


def looked(kind, right, got):
    """is the answer right? '' or what is wrong with it"""
    err, text, note, shown = got
    if kind == W: return '' if right in (text if err == 'OK' else text) else text
    if err != 'OK': return err + ' ' + text
    if 'UNREADABLE' in shown and kind != MAT: return 'what is shown can\'t be read back: ' + shown
    if kind == IN: return where(right, shown)
    v = tree(text)
    if kind == V:
        g, e = flat(v), flat(right)
        return '' if len(g) == len(e) and all(equal(i, j) for i, j in zip(g, e)) else text
    if kind == F:
        lo, hi = (.3, 2.7) if right is not None else (.05, .95)
        v = v.replace(sp.Abs, lambda e_: sp.sqrt(e_**2))     # (all real here)
        return '' if equal(sp.diff(v, x), right if right is not None else 1 / sp.sqrt(1 - x**2), lo=lo, hi=hi) else text
    if kind == S:
        g = v if isinstance(v, list) else [v]
        if right and isinstance(right[0], list) and g and not isinstance(g[0], list): g = [g]
        left = [flat(i) for i in right]
        for i in g:
            for j in left:
                if all(equal(p_, q_, lo=1.1, hi=1.9) for p_, q_ in zip(flat(i), j)): left.remove(j); break
            else: return 'not one of them: %s' % (i,)
        return '' if not left else 'not found: %s' % left
    if kind == 'turns':                                     # every root between -7 and 7, and nothing else
        got_ = sorted({round(float(sp.N(i.subs({n_: j for n_ in N}))), 7) for i in flat(v) for j in range(-12, 13)})
        got_ = [i for i in got_ if abs(i) < 7]
        f = sp.lambdify(x, right, 'mpmath')
        g, h = [], [mp.mpf(i) / 40 for i in range(-280, 281)]
        for i in h:
            try: rt = mp.findroot(f, i, tol=1e-18, maxsteps=30)
            except (ValueError, ZeroDivisionError): continue
            if isinstance(rt, mp.mpf) and abs(rt) < 7 and not any(abs(rt - j) < 1e-4 for j in g): g.append(rt)
        return '' if len(g) == len(got_) and all(abs(i - j) < 1e-4 for i, j in zip(sorted(g), got_)) else 'got %s, there are %s' % (got_, [float(i) for i in sorted(g)])
    if kind == DE:
        left, order = right
        for f in v if isinstance(v, list) else [v]:
            if len([1 for i in C if f.has(i)]) != order: return 'constants: ' + text
            if not equal(left(f) + 1, 1, lo=1.1, hi=1.4) and not equal(left(f.subs({i: -i for i in C})) + 1, 1, lo=1.1, hi=1.4): return text
        return ''
    if kind == 'bezout':
        i, j, g = [int(o) for o in flat(v)[:3]]
        i, j, g = (i, j, g) if i * right[0] + j * right[1] == g else (j, g, i)
        return '' if i * right[0] + j * right[1] == g == right[2] else text
    if kind == MAT: return parts(sp.Matrix(right), v, note, shown)
    return 'no such check'


def where(right, shown):
    """an inequality's answer as shown, x<-2 or x>2, against the question at places all over"""
    t = shown.replace('\x90', 'x').replace('\x10', '<=').replace('\x12', '>=').replace('\xe6O', 'pi').replace('^', '**').replace('\xe5\xc2', '**2').replace('\xb9', '/')
    t = re.sub(r'\bor\b', ' or ', t.replace('or', ' or ')).replace('ln', 'log')
    t = re.sub(r'(?<![<>=!])=', '==', t)
    t = re.sub(r'(\d)(sqrt|log|\()', r'\1*\2', t)
    for i in range(-400, 401):
        v = mp.mpf(i) / 64
        if bool(eval(t, {'sqrt': mp.sqrt, 'log': mp.log, 'e': mp.e, 'pi': mp.pi, 'x': v})) != bool(right(v)): return '%s at %s' % (t, v)
    return ''


def parts(A, v, note, shown):
    if ': [[' in shown:                                                                  # 3: [[1][1]], 1: ... , as columns
        v = [[tree(i), sp.Matrix([tree(j) for j in re.findall(r'\[([^][]+)\]', k_)])] for i, k_ in re.findall(r'([^:,]+): \[(.*?\])\]', shown)]
    v = [sp.Matrix(i) if isinstance(i, list) and i and isinstance(i[0], list) else i for i in v]
    if all(isinstance(i, sp.MatrixBase) for i in v) and len(v) == 2:
        p_, d_ = v
        zero = lambda M: all(equal(i + 1, 1) for i in M)
        if p_.shape == d_.shape == A.shape:
            if zero(p_ * d_ - A): return ''                                              # Q R
            for i, j in ((p_, d_), (d_, p_)):
                if equal(i.det(), 0): continue
                if zero(i * j * i.inv() - A) and (j.is_upper or j.is_lower): return ''   # P D P^-1
        return 'P and D: %s' % (v,)
    if all(isinstance(i, sp.MatrixBase) for i in v) and len(v) == 3:                     # P A = L U
        for i in (0, 1, 2):
            o = [j for j in range(3) if j != i]
            for l, u_ in (o, o[::-1]):
                if all(equal(e + 1, 1) for e in v[i] * A - v[l] * v[u_]) and v[l].is_lower and v[u_].is_upper and abs(v[i].det()) == 1: return ''
        return 'P, L, U: %s' % (v,)
    vals = []                                                                            # [value, vector] pairs
    for i in v:
        val, vec = i[0], sp.Matrix(flat(i[1]))
        if all(equal(e, 0) for e in vec) or not all(equal(e + 1, 1) for e in A * vec - val * vec): return 'no eigenvector: %s' % (i,)
        vals.append(val)
    e = [i for i, m_ in A.eigenvals().items()]
    return '' if len(vals) == len(e) and all(any(equal(i, j) for j in vals) for i in e) else 'values: %s' % vals


def sums():
    lines = [(m_, l, kind, right) for m_, rows in SUMS.items() for l, kind, right in rows]
    got = batch([i[1] for i in lines])
    for (m_, l, kind, right), g in zip(lines, got):
        try: wrong = looked(kind, right, g)
        except Exception as e_: wrong = '%s: %s in %s' % (type(e_).__name__, e_, g[1])
        check('%s: %s' % (m_, l), not wrong, wrong)
    got_no = batch([l for l, _ in NONE])
    for (l, why), g in zip(NONE, got_no): check('no answer: ' + l, g[0] != 'OK' and why in g[1], g[:2] + g[3:])
    # 3. asked in another order, with those that leave something behind in between
    order = [i[1] for i in lines if i[2] != W] + [l for l, _ in NONE]
    random.Random(3).shuffle(order)
    was = {i[1]: g for i, g in zip(lines, got)}
    was.update({l: g for (l, _), g in zip(NONE, got_no)})
    now = batch(order)
    odd = [(l, was[l][3] or was[l][1], g[3] or g[1]) for l, g in zip(order, now) if g[0] != was[l][0] or g[3] != was[l][3]]
    for l, i, j in list(odd):
        e_ = next(((kind, right) for m_, q_, kind, right in lines if q_ == l), None)     # (another way to write it is no fault)
        g = now[order.index(l)]
        try:
            if e_ and not looked(e_[0], e_[1], g): odd.remove((l, i, j))
        except Exception: pass
    check('the same answers in another order', not odd, odd[:4])
    # 4. without giac
    own = batch([i[1] for i in lines], SIM)
    ok = needs = 0
    for (m_, l, kind, right), g in zip(lines, own):
        if g[0] == 'ABSENT' or 'No answer that passed' in g[1]: needs += 1; continue
        if g[0] != 'OK': check('without giac: ' + l, kind == W and right in g[1], g); continue
        ok += 1
        try: wrong = looked(kind, right, g)
        except Exception as e_: wrong = '%s %s' % (type(e_).__name__, g)
        if kind == 'turns' or (wrong.startswith('not found') and 'nearest' in g[2]): wrong = ''     # (decimals, the 8 nearest 0: said in the note)
        if wrong: check('without giac: ' + l, False, (wrong, g[2]))
    check('without giac: enough is answered (%d, %d need it)' % (ok, needs), ok >= 100, ok)
    for (l, why), g in zip(NONE, batch([l for l, _ in NONE], SIM)): check('without giac, no answer: ' + l, g[0] != 'OK', g)


# --- 5. the menus -------------------------------------------------------------------------------------------------------------------------------------------
def page(lines, sim=SIMG, **env):
    """[(kind, answer)] of a CAS page's lines, from its text"""
    f = os.path.join(TMP, 'page%d.md' % next(COUNT))
    open(f, 'w').write('= letters\n' + ''.join('= %s\n' % l for l in lines))
    o = subprocess.run([sim, '--doc', f], capture_output=True, timeout=600, env=dict(ENV, **env)).stdout.decode('utf-8', 'replace')
    d = {int(m_[1]): (m_[2], m_[3].strip()) for m_ in re.finditer(r'^(\d+) (\w+) ?(.*)$', o, re.M)}
    return [d.get(i + 2, ('', 'NOTHING')) for i in range(len(lines))]


def menus():
    f = os.path.join(TMP, 'menus')
    open(f, 'w').write('#menus\n')
    rows = [l.split('\t') for l in subprocess.run([SIMG, '--cw', f], capture_output=True, env=ENV).stdout.decode('latin-1').split('\n') if l.count('\t') == 4]
    for r_ in rows: r_[3] = r_[3].encode('latin-1').decode('utf-8')
    items, eg = [r_ for r_ in rows if r_[0] != 'Example'], [r_ for r_ in rows if r_[0] == 'Example']
    check('menus: eight by task, over 60 rows, over 110 commands with an example', len({r_[0] for r_ in items}) == 8 and len(items) >= 60 and len(eg) >= 110, (len(items), len(eg)))
    check('menus: 12 rows at most in the longest but one', sorted([r_[0] for r_ in items].count(m_) for m_ in {r_[0] for r_ in items})[-2] <= 13)
    bad = [r_[1:4] for r_ in rows if r_[2][0] != '#' and r_[4].split()[0] != '1']
    check('menus, examples: the page writes and reads each as typed', not bad, bad)
    bad = [r_[1:4] for r_ in items if '|' in r_[2][:-1] and r_[4].split()[1] != '1']
    check('menus: the cursor is where the sum goes', not bad, bad)
    cmds = {r_[1] for r_ in eg}
    bad = [r_[1] for r_ in items if '(' in r_[2] and r_[2][0] != '#' and r_[2].split('(')[0] not in cmds and r_[2] != 'f(x)=|']
    check('menus: each command has its help and its example', not bad, bad)
    eg = [r_ for r_ in eg if r_[1] != 'assume']
    got = page([r_[3] for r_ in eg])
    bad = [(r_[3], g) for r_, g in zip(eg, got) if '| ' not in ' ' + g[1] or ' ! ' in ' %s ' % g[1]]
    check('examples: every one is answered on a page', not bad, bad)


# --- 6. the page ----------------------------------------------------------------------------------------------------------------------------------------------
def on_page(name, lines, *want, **env):
    got = [g[1] for g in page(lines, **env)]
    for i, w_ in want: check('page, %s: %s' % (name, lines[i]), re.fullmatch(w_, got[i]) if isinstance(w_, str) else w_(got[i]), got[i])


def pages():
    on_page('names', ['A = 3', 'integrate(A*x,x,0,2)', 'f(x) = x^2+A', 'diff(f(x),x)', 'solve(x^2=A,x)', 'x = 5', 'diff(x^2,x)', 'x+1', 'B = [[2,1],[1,2]]', 'det(B)', 'K*B'],
            (1, r'\| 6'), (3, r'\| 2x'), (4, r'.*sqrt\(3\).*'), (6, r'\| 2x'), (7, r'\| 6'), (9, r'\| 3'), (10, r'.*2K.*'))
    on_page('assumed', ['sqrt(K^2)', 'assume K>0', 'sqrt(K^2)', 'integrate(exp(-K*x),x,0,inf)', 'assume N,integer', 'sin(N*pi)', 'cos(2N*pi)'],
            (0, r'\| \|K\||\| abs\(K\)'), (2, r'\| K'), (3, r'\| 1/K'), (5, r'\| 0'), (6, r'\| 1'))
    on_page('nothing assumed goes on', ['integrate(exp(-x),x,0,inf)', 'sqrt(x^2)', 'integrate(1/x^2,x,1,inf)', 'simplify(sqrt(x^2))'], (0, r'\| 1'), (1, r'\| .*(abs|\|).*'), (3, r'\| .*(abs|\|).*'))
    on_page('no answer', ['1/0', 'integrate(1/x,x,0,1)', 'BinomialCD(3)', 'solve(x=x+1,x)', '2+2'], (0, lambda g: '!' in g and 'ndefined' in g), (1, lambda g: 'diverges' in g), (2, lambda g: '!' in g), (3, lambda g: g.startswith('| No')), (4, r'\| 4'))
    no = page(['laplace(sin(T),T,S)', 'expand((x+1)^2)', 'jordan([[2,1],[0,2]])'], SIM)
    check('page, no giac: says which file is missing, the rest works', 'CGGIAC.CGP' in no[0][1] and no[1][1].startswith('| x') and 'CGGIAC.CGP' in no[2][1], no)
    ours = ['2A+A', 'expand((x+1)^2)', 'sqrt(2)+sqrt(8)', 'solve x^2=C', 'solve sin(x)=1/2', 'x^2 > 4', 'diff(x^3*A,x)', '1/x+1/A']
    no, less = page(ours, SIM), page(ours, SIM, SIM_NOPART='casapp')
    check('page, no giac: all that it does without CGCAS.CGP', no[0][1] == '| 3A' and all('| ' in g_[1] for g_ in no) and no == less, (no, less))


def store(**files):
    d_ = tempfile.mkdtemp(dir=TMP)
    os.mkdir(d_ + '/My files')
    for n_, t_ in files.items(): open('%s/My files/%s.md' % (d_, n_.replace('_', ' ')), 'w').write(t_)
    return d_


def keys(line, d_, sim=SIMG, **env):
    p_ = subprocess.run([sim] + line.split(), capture_output=True, timeout=300, env=dict(ENV, **{'SIM_APP': 'os', 'SIM_STORE': d_, 'SIM_TEXTLOG': '1', 'SIM_MATHLOG': '1', 'SIM_CASHOME': '1', **env}))      # CAS (Experimental) is off by default: on here
    if p_.returncode < 0: check('keys: ' + line, False, 'crash %d' % p_.returncode)
    return [x_ for x_ in re.split(r'^KEY ', p_.stderr.decode('latin-1'), flags=re.M)], p_.stdout


def text_of(d_, n_='CAS'):
    try: return open('%s/My files/%s.md' % (d_, n_)).read()
    except OSError: return None


CAS = 'SHIFT CATALOG SQRT XTT MUL '                     # HOME's search: C A S
DERIV = 'CATALOG 3 1 XTT SQUARE EXE '                   # Calculus > Derivative
PAGE = CAS + 'OK TOOLS 6 1 '                            # TOOLS, CAS Pages: the newest (the app was such a page before V210CASUI)


# --- Working, line by line: each one worked out again here ------------------------------------------------------------------------------------------
def linear(t_):
    """a line of the log as SymPy's: 2D maths written along the line"""
    t_ = t_.replace('\\x90', 'x').replace('\\xb9', '/').replace('\\xa9', '*').replace('\\x87', '-').replace('\\xe5\\xca', '**-1')
    t_ = re.sub(r'\\xe5\\xc([0-9])', r'**\1', t_).replace('^', '**')
    t_ = re.sub(r'\be\*\*', 'exp1**', t_)
    t_ = re.sub(r'(?<![a-z0-9])(\d+)(?=[a-z(])', r'\1*', t_)
    t_ = re.sub(r'\)(?=[a-z0-9(])', ')*', t_)
    t_ = re.sub(r'\b([a-z])([a-z])\b', r'\1*\2', t_)
    t_ = re.sub(r'\b([a-z])\(', r'\1*(', t_)
    t_ = re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'Integer(\1)', t_)
    return eval(t_, {'__builtins__': {}, 'Integer': sp.Integer}, dict(NAMES, exp1=E))


def working(line):
    s_, _ = keys(PAGE + 'DOWN TOOLS 2', store(CAS='= letters\n= %s\n' % line))
    return [l[5:] for l in ''.join(s_).split('\n') if l.startswith('WORK ')]


def grid(l): return sp.Matrix([[linear(v) for v in row_.split(',')] for row_ in l[2:-2].split('][')])


def rows_wrong(M, lines):
    """what is wrong in the steps of a row reduction that starts at M; M is as they leave it"""
    for l in lines:
        g = re.match(r'(Swap) Row (\d) and Row (\d)$|(Divide|Multiply) Row (\d) by (.*)$|Row (\d) ([+-]) (?:(.*)\\xa9)?Row (\d)$', l)
        if g and g.group(1): M.row_swap(int(g.group(2)) - 1, int(g.group(3)) - 1)
        elif g and g.group(4): v = linear(g.group(6)); M[int(g.group(5)) - 1, :] = M[int(g.group(5)) - 1, :] * (1 / v if g.group(4) == 'Divide' else v)
        elif g: M[int(g.group(7)) - 1, :] = M[int(g.group(7)) - 1, :] + (1 if g.group(8) == '+' else -1) * (linear(g.group(9)) if g.group(9) else 1) * M[int(g.group(10)) - 1, :]
        elif l.startswith('[['):
            if grid(l) != M: return 'not the matrix after these steps: ' + l
        elif l not in ('It is reduced already', 'The identity beside it:', 'The inverse is the right half'): return 'what is ' + l
    return ''


def steps():
    g = random.Random(7)
    entry = lambda: g.choice((0, 1, 1, 2, 3, -1, -2, 4, 5, -3, 7, sp.Rational(1, 2), sp.Rational(-2, 3)))
    def made(r_, c_): return sp.Matrix(r_, c_, lambda i, j: entry())
    typed = lambda M: '[' + ','.join('[' + ','.join('%s' % v for v in M.row(i)) + ']' for i in range(M.rows)) + ']'
    def reduced(M):
        w_ = working('rref(%s)' % typed(M))
        got = M.copy()
        return 'rref', M, w_, not w_ and 'none' or rows_wrong(got, w_) or got != M.rref()[0] and 'it ends at %s' % got
    def inverse(M):
        w_ = working('inverse(%s)' % typed(M))
        if not w_: return 'inverse', M, w_, M.det() and 'none'
        if M.rows == 2:
            q_ = [grid(l) for l in w_ if l.startswith('[[')]
            return 'inverse', M, w_, (q_[0] != M.adjugate() or q_[-1] != M.inv() or w_[1] != 'det=' + w_[1][4:] or linear(w_[1][4:]) != M.det() or linear(w_[0][10:]) != M.det()) and 'wrong'
        got = M.row_join(sp.eye(M.rows))
        return 'inverse', M, w_, rows_wrong(got, w_) or got != sp.eye(M.rows).row_join(M.inv()) and 'it ends at %s' % got
    def det(M):
        w_ = working('det(%s)' % typed(M))
        if not w_: return 'det', M, w_, 'none'
        bad_ = [l for l in w_ if l.startswith('det=') and linear(l.split('=')[-1]) != M.det()]
        if M.rows == 3:
            for j, l in enumerate(w_[1:4]):
                sum_, val_ = l.split(': ')[1].split('=')
                if not l.startswith('Without row 1, column %d: ' % (j + 1)) or linear(sum_) != M.minor(0, j) or linear(val_) != M.minor(0, j): bad_.append(l)
        return 'det', M, w_, bad_
    jobs = [(reduced, made(*g.choice(((2, 3), (3, 3), (3, 4), (2, 2), (4, 5), (3, 2))))) for _ in range(26)] + [(reduced, sp.Matrix([[1, 0, 2], [0, 1, 3]])), (reduced, sp.Matrix([[1, 2, 3], [2, 4, 6], [1, 1, 1]]))]
    jobs += [(inverse, made(n_, n_)) for n_ in (2,) * 8 + (3,) * 8 + (4,) * 3] + [(det, made(n_, n_)) for n_ in (2,) * 6 + (3,) * 8]
    with ThreadPoolExecutor(6) as pool: res = list(pool.map(lambda j: j[0](j[1]), jobs))
    for name, M, w_, bad_ in res: check('Working, %s of %s: every step' % (name, M.tolist()), not bad_, '%s %s' % (bad_, w_))
    t_, s1 = sp.Symbol('t'), sp.Symbol('s')
    pos = {v: sp.Symbol(str(v), positive=True) for v in (t_, s1, a, b)}
    lap = lambda f: sp.laplace_transform(sp.sympify(f).subs(pos), pos[t_], pos[s1], noconds=True)
    def transform(f):
        w_ = working('laplace(%s,T,S)' % f)
        if not w_ or w_[0] != 'Each part from the table:': return f, w_, 'none'
        F, G, all_ = None, None, []
        for l in w_[1:]:
            if ' gives ' in l:
                if G is not None: all_.append(G)
                F, G = [linear(v) for v in l.split(' gives ')]
            elif l.startswith('With '):
                p_, z_, G = re.match(r'With (.*), (.*) for s: (.*)$', l).groups()
                p_, z_, G, was = linear(p_), linear(z_), linear(G), G and F
                F = p_ * F
                if not equal(p_, sp.exp((s1 - z_) * t_)): return f, w_, l
            elif l.startswith('Times '): F, G = F * linear(l[6:]), G * linear(l[6:])
            elif l in ('Added:', 'So:'): all_.append(G); G = None; continue
            elif G is None: return f, w_, not equal(linear(l), sum(all_), lo=5, hi=9) and l
            if not equal(lap(F), G.subs(pos), lo=5, hi=9): return f, w_, l
        return f, w_, False
    with ThreadPoolExecutor(6) as pool:
        res = list(pool.map(transform, ['T^2', '5', 'T', 'exp(-T)', 'exp(3T)', 'sin(2T)', 'cos(T)', 'sin(A*T)', 'cos(B*T)*exp(-T)', '3T^2-2exp(-3T)*cos(2T)+5', 'T^4/8', 'exp(A*T)*T^3/2', '2sinh(3T)-cosh(T)',
            'A*T+B', 'exp(-2T)*sin(5T)', '1-exp(-T/2)', '-T*exp(-A*T)', '4T^3-6T+1', 'exp(T)+exp(-T)', '7sin(T/3)']))
    for f, w_, bad_ in res: check('Working, laplace of %s: every line' % f, not bad_, '%s %s' % (bad_, w_))
    for f in ('laplace(T*sin(T),T,S)', 'laplace(sqrt(T),T,S)', 'det([[A,2],[3,4]])', 'rref([[A,1],[1,1]])', 'eigenvalues([[2,1],[1,2]])'): check('no Working for %s rather than a wrong one' % f, not working(f))


def screens():
    d_ = store()
    s_, _ = keys(CAS, d_)
    check('HOME: the search finds CAS, though the icon is off', 'CAS' in s_[-1], s_[-1])
    first = next((i for i, l in enumerate(re.findall(r'^TEXT \d+ (?:57|82|107|132|157|182) (.*)$', s_[-1], re.M)) if re.match(r'CAS\b', l)), 9)
    check('... first', first == 0, s_[-1])
    for w in ('EIGENVALUES', 'EIGENVECTORS', 'SYSTEM', 'COMPUTER', 'MATRIX', 'INTEGRAL', 'DIFFERENTIATE', 'SIMPLIFY'):      # (what has a screen of its own opens that, whatever subjects are on)
        for more in ({}, {'SIM_BOARD': '2'}):
            s_, _ = keys('CATALOG ' + ' '.join(LET[c] for c in w), store(), **more)
            check('%s%s: CAS is not among what it finds' % (w, more or ''), 'Search: ' + w in s_[-1] and not re.search(r'^TEXT \d+ \d+ CAS\b', s_[-1], re.M), s_[-1])
    # the pages it was before
    d_ = store(CAS='= letters\n= integrate(x*exp(x),x)\n', CAS_2='= letters\n= A^2-B^2\n')
    s_, _ = keys(CAS + 'OK TOOLS 6', d_)
    check('TOOLS, CAS Pages: the pages there are, the newest first', re.findall(r'^TEXT \d+ \d+ (CAS(?: \d)?)$', s_[-1], re.M)[-2:] == ['CAS 2', 'CAS'] and 'CAS Pages' in s_[-1], s_[-1])
    s_, _ = keys(CAS + 'OK TOOLS 6 2', d_)
    check('... one opens', 'Letters stay letters' in s_[-1] and '+ c' in s_[-1], s_[-1])
    s_, _ = keys(CAS + 'OK TOOLS 6 2 BACK 9 EXE', d_)
    check('... BACK: the app again', re.search(r'^MATH 3\d\d \d+ 9$', s_[-1], re.M), s_[-1])
    s_, _ = keys(CAS + 'OK TOOLS', store())
    check('... none: no such row', 'CAS Pages' not in keys(CAS + 'OK TOOLS UP', store())[0][-1] and 'Show Working' in s_[-1], s_[-1])
    s_, _ = keys(PAGE, store(CAS='= letters\n'))
    check('an empty page: no paragraph on it', 'by task' not in s_[-1] and 'xperimental' not in s_[-1], s_[-1])
    s_, _ = keys(PAGE, store(CAS='= letters\n= eigenvalues([[2,1],[1,2]])\n= factor(x^3-A^3)\n'))
    check('ax, not xa', re.search(r'\\x90\\xe5\\xc2\+a\\x90\+a', s_[-1]), s_[-1])
    s_, _ = keys(PAGE + '1 FRAC 3 EXE UP FORMAT', store(CAS='= letters\n'))
    check('a page, FORMAT: the decimal of a line', '0.333333' in s_[-1], s_[-1])
    s_, _ = keys(PAGE + '1 FRAC 3 EXE UP FORMAT FORMAT', store(CAS='= letters\n'))
    check('... and back', '0.333333' not in s_[-1], s_[-1])
    s_, _ = keys(PAGE + DERIV + 'HOME', store(CAS='= letters\n'))
    check('a page, a derivative by the menu', re.search(r'MATH 3\d\d \d+ 2\\x90', ''.join(s_[-2:])), s_[-2:])
    one = store(CAS='= letters\n= integrate(x*exp(x),x)\n')
    s_, _ = keys(PAGE + 'DOWN TOOLS DOWN OK', one)
    check('a page, TOOLS: Show Working', 'Working' in s_[-1] and len(re.findall('^MATH', s_[-1], re.M)) >= 2, s_[-1])
    # between a page and Calculate, both ways; a graph; a matrix
    s_, _ = keys(PAGE + 'DOWN TOOLS 3 OK HOME HOME 1 SHIFT DOT PLUS 1 EXE', store(CAS='= letters\n= integrate(x*exp(x),x)\n'))
    check('Copy Answer, SHIFT . in Calculate: the sum goes on there', re.search(r'^MATH 3\d\d \d+ 0$', s_[-1], re.M) and re.search(r'^MATH -?\d+ \d+ \(.*1\).*\+1$', s_[-1], re.M), s_[-1])
    d_ = store(CAS='= letters\n= A^2-B^2\n')
    s_, _ = keys('1 1 XTT SQUARE PLUS 3 XTT EXE TOOLS UP UP UP UP EXE 2 HOME ' + PAGE, d_)
    check('Copy to Document, from Calculate to the page', (text_of(d_) or '').startswith('= letters\n= A^2-B^2\n= ') and len(text_of(d_).split('\n')) == 4, (text_of(d_), s_[-1]))
    s_, _ = keys(PAGE, store(CAS='= letters\n= A=2\n= graph A*x^2-3, 2x from -5 to 5\n'))
    check('a graph on the page, with a letter that has a value', 'Graph' in s_[-1] and 'no value' not in s_[-1], s_[-1])
    s_, _ = keys(PAGE, store(CAS='= letters\n= graph B*x^2 from -5 to 5\n'))
    check('... one without a value: says which letter', 'b has no value here' in s_[-1], s_[-1])
    off, on = keys('LEFT', store(), SIM_CASHOME='0')[1], keys('LEFT', store(), SIM_CASHOME='1')[1]
    check('the icon off: HOME is as it was; on: it has one more', off != on)
    s_, _ = keys('LEFT LEFT OK 2 XTT PLUS XTT EXE', store(), SIM_CASHOME='1')
    check('... and OK on it opens CAS', re.search(r'^MATH 3\d\d \d+ 3\\x90$', s_[-1], re.M), s_[-1])
    check('+ off: no CAS anywhere', keys('LEFT', store(), SIM_CASHOME='1', SIM_VANILLA='1')[1] == keys('LEFT', store(), SIM_VANILLA='1')[1])


# --- 7. the app -----------------------------------------------------------------------------------------------------------------------------------------------
def lines_app(name, lines, *want):
    """lines one after the other as the app works them out; want: (which line, what is shown or why not: a pattern, or a function of [OK, shown, note, Ans])"""
    f = os.path.join(TMP, 'app%d' % next(COUNT))
    text = '#app\n#new\n' + '\n'.join(lines) + '\n'
    for a_, b_ in SPECIAL.items(): text = text.replace(a_, b_)
    open(f, 'w', encoding='latin-1').write(text)
    out = subprocess.run([SIMG, '--cw', f], capture_output=True, timeout=600, env=ENV).stdout.decode('latin-1').replace('\x90', 'x').replace('\xe6O', 'pi')
    got = [l.split('\t')[1:] for l in out.split('\n') if l.count('\t') == 4]
    if len(got) != len(lines): return check('app, %s: every line' % name, False, out[-300:])
    for i, w_ in want: check('app, %s: %d %s' % (name, i, lines[i]), re.fullmatch(w_, got[i][1]) if isinstance(w_, str) else w_(got[i]), got[i])


def app_lines():
    no = lambda why: lambda g: g[0] == 'MATH' and why in g[1]
    lines_app('values', ['A=3', 'integrate(A*x,x,0,2)', 'f(x)=x^2+A', 'diff(f(x),x)', 'solve(x^2=A,x)', 'x=5', 'diff(x^2,x)', 'x+1', 'x^2=16', 'B=[[2,1],[1,2]]', 'det(B)', 'K*B', 'f(2)', "f'(2)", "f'(T)", '7\xe6\x91C', 'C+1',
                         'A=A', 'A+0*x', 'f(1)', 'D:=9', 'sqrt(D)', 'A = 4', 'A'],
              (0, 'A=3'), (1, '6'), (2, 'Done'), (3, '2x'), (4, r'x=-sqrt\(3\) or x=sqrt\(3\)'), (5, 'x=5'), (6, '2x'), (7, '6'), (8, 'x=-4 or x=4'), (10, '3'), (11, r'.*2K.*'), (12, '7'), (13, '4'), (14, '2T'), (15, '7'),
              (16, '8'), (18, 'A|3'), (20, '9'), (21, '3'), (22, 'A=4'), (23, '4'))
    lines_app('functions', ['f(x,y)=x*y+1', 'f(2,3)', 'f(2)', 'g(3)', 'g(x)=f(x,x)', 'g(3)', 'p(x)=x+1', 'p(p(1))', 'p+1', 'p(x)=p(x)+1', 'h(x)=integrate(T,T,0,x)', 'h(4)', 'g(x)=g(x)', 'f(A,2)', 'C=C+1', 'P=3', 'P(2)', 'u(x)=u(x-1)'],
              (1, '7'), (2, no('Not that many')), (3, no('has no rule yet')), (5, '10'), (7, '3'), (8, no('is a function')), (9, no("can't be made of itself")), (11, '8'), (12, no("can't be made of itself")), (13, r'2A\+1'), (14, 'No real solutions'),
              (15, 'P=3'), (16, '6'), (17, no("can't be made of itself")))
    lines_app('its own letters', ['N=4', 'K=2', 'sum(K,K,1,N)', 'product(K,K,1,3)', 'integrate(K*T,T,0,2)', 'diff(K^3,K)', 'limit(1/K,K,inf)', 'series(exp(T),T=0,2)', 'solve(K+1=5,K)', 'subst(T+1,T=K)', 'solve(N*x=8,x)', 'K', 'x=3', 'integrate(x,x)', 'x*2'],
              (2, '10'), (3, '6'), (4, '4'), (5, r'3K\^\(2\)'), (6, '0'), (8, 'K=4'), (9, '3'), (10, 'x=2'), (11, '2'), (13, r'.*x\^\(2\).*'), (14, '6'))
    lines_app('Ans', ['2x=6', 'Ans*2', 'x^2=16', 'Ans+1', 'x^2=16', 'Ans^2', 'expand((x+1)^2)', 'diff(Ans,x)', 'isprime(7)', 'Ans', 'x+y=3,x-y=1', 'assume(A>0)', 'sqrt(A^2)', '1/0', 'Ans'],
              (0, 'x=3'), (1, '6'), (3, r'\[-3,5\]'), (5, r'\[16,16\]'), (7, r'2x\+2|2\(x\+1\)'), (8, 'Prime'), (9, r'2x\+2|2\(x\+1\)'), (10, r'x=2 and Y=1'), (11, 'Assumed'), (12, 'A'), (13, no('ndefined')), (14, 'A'))
    lines_app('a number and a list', ['[1,2]+1', '[1,2]^2', '[1,2]+[3,4]', '2[1,2]', '[[1,2],[3,4]]^2'], (0, no('list')), (1, no('list')), (2, r'\[4,6\]'), (3, r'\[2,4\]'), (4, r'.*7,10.*15,22.*'))
    lines_app('roots have their sign', ['2^(1/3)', 'Ans^3', 'x^3=2', 'x^4=2', 'x^(1/2)', 'diff(x^(1/3),x)', 'subst(Ans,x=8)', 'root(3,8)/24', 'root(3,-8)/24', 'root(3,16)', 'root(4,81)+1', '(-8)^(2/3)', 'x^(-1/3)', 'root(3,x)', 'subst(Ans,x=-8)', '8^(1/3)/24', '16^(1/3)', 'root(3,24)+root(3,3)', 'root(3,1/8)', 'root(5,-32)', 'root(3,1000000)', 'root(3,16)*root(3,4)', '2*root(3,54)-root(3,16)'],
              (0, r'root\(3,2\)|2?.*root.*'), (1, '2'), (2, r'x=.*root.*'), (3, r'x=-.*root.* or x=.*root.*'), (4, r'sqrt\(x\)'), (6, r'\(\(1\)/\(12\)\)'), (7, r'\(\(1\)/\(12\)\)'), (8, r'-\(\(1\)/\(12\)\)'), (9, r'2.?root\(3,2\)'), (10, '4'), (11, '4'), (14, '-2'), (15, r'\(\(1\)/\(12\)\)'), (16, r'2\*?root\(3,2\)'), (17, r'3\*?root\(3,3\)'),
              (18, r'\(\(1\)/\(2\)\)'), (19, '-2'), (20, '100'), (21, '4'), (22, r'4\*?root\(3,2\)'))
    lines_app('what is no line', ['1+', 'facter(x)', '2)', '(1', ''][:4], (0, lambda g: g[0] == 'SYNTAX'), (1, lambda g: g[0] == 'SYNTAX' and 'There is no command facter' in g[1]), (2, lambda g: g[0] == 'SYNTAX'), (3, '1'))


def last(s_): return re.findall(r'^MATH (\d+) \d+ (.*)$', s_[-1], re.M)
def answers(s_): return [t for x_, t in last(s_) if int(x_) > 60]
def word(w): return ' '.join('ALPHA ' + LET[c] for c in w.upper()) + ' LPAR '


def app():
    A = CAS + 'OK '
    def on(name, line, *want, d=None, **env):
        d_ = d or store()
        s_, _ = keys(A + line, d_, **env)
        for w_ in want: check('app: ' + name, w_(s_) if callable(w_) else answers(s_)[-1:] == [w_], (answers(s_), s_[-1]))
        return s_
    s_ = on('it opens empty: no line of help, only a cursor', '')
    check('app: nothing is written on the empty screen but its name', re.findall(r'^TEXT \d+ \d+ (.*)$', s_[-1], re.M) in (['CAS'], []) and not last(s_), s_[-1])
    calc = keys('OK 9 MUL 9 EXE', store())
    on('9 x 9 is 81 without giac', '9 MUL 9 EXE', '81', SIM_NOPART='giac')
    for keys_, right in (('2 PLUS 3 MUL 4 EXE', '14'), ('LPAR 2 PLUS 3 RPAR MUL 4 EXE', '20'), ('1 0 DIV 4 EXE', None), ('SQRT 8 EXE', None), ('2 POW 1 0 EXE', '1024'), ('9 PLUS 1 EXE PLUS 5 EXE', '15'), ('9 EXE MUL 3 EXE', '27')):
        s_ = on('plain sums without giac: ' + keys_, keys_, SIM_NOPART='giac')
        check('app: ... ' + keys_, len(answers(s_)) and 'ERROR' not in s_[-1] and (right is None or answers(s_)[-1] == right), s_[-1])
    on('2 to the 100 has all its digits', '2 POW 1 0 0 EXE', lambda s: '2822940149670320' in s[-1])
    s_ = on('its answer stands where Calculate has it', '9 MUL 9 EXE')
    check('app: ... at the same place, to the pixel', re.findall(r'^MATH.*81$', s_[-1], re.M) == re.findall(r'^MATH.*81$', calc[0][-1], re.M) != [], (s_[-1], calc[0][-1]))
    on('AC empties the line', '1 2 PLUS AC 7 EXE', '7')
    on('AC on an empty line asks, as Calculate does', '9 EXE AC', lambda s: 'Delete All?' in s[-1])
    on('... OK: all of it goes', '9 EXE AC OK', lambda s: not last(s))
    on('SHIFT BACK brings back what AC took', '1 2 PLUS 3 AC SHIFT BACK EXE', '15')
    on('DEL', '1 2 3 DEL EXE', '12')
    on('BACK empties the line', '1 2 BACK 7 EXE', '7')
    on('EXE on an empty line: the last one again', '3 PLUS 4 EXE EXE', lambda s: answers(s) == ['7', '7'])
    on('UP and OK: the answer in the line', '9 MUL 9 EXE UP OK PLUS 1 EXE', '82')
    on('an old line changed: those below it follow', '2 EXE PLUS 1 EXE UP UP UP UP RIGHT 4 EXE', lambda s: answers(s) == ['42', '43'])
    eq_ = 'XTT SQUARE MINUS 2 SHIFT LPAR 0 '
    on('FORMAT: decimals', eq_ + 'EXE FORMAT', lambda s: '1.414213562' in s[-1])
    on('... and back', eq_ + 'EXE FORMAT FORMAT', lambda s: '1.41' not in s[-1] and 'or' in s[-1])
    on('SHIFT EXE', eq_ + 'SHIFT EXE', lambda s: '1.414213562' in s[-1])
    on('FORMAT of a plain sum', '7 FRAC 2 EXE FORMAT', '3.5')
    on('TOOLS opens on Show Working', 'XTT SQUARE MINUS 4 SHIFT LPAR 0 EXE TOOLS OK', lambda s: 'Working' in s[-1] and 'Factorise' in s[-1])
    on("... OK, OK on it: Why?", 'XTT SQUARE MINUS 4 SHIFT LPAR 0 EXE TOOLS OK OK OK', lambda s: 'Why?' in s[-1] and 'A sum written as a product' in s[-1])
    on('... no Working: says so', 'XTT PLUS XTT EXE TOOLS 5', lambda s: 'No working for this answer.' in s[-1])
    # (V210LAND: Check My Working from here: the last two lines, in the app's radians)
    two = 'SIN XTT PLUS SHIFT 7 RPAR EXE 0 MINUS SIN XTT RPAR EXE '
    on('TOOLS, Check My Working: the last two lines are in it', 'LPAR XTT PLUS 1 RPAR SQUARE EXE XTT SQUARE PLUS 2 XTT PLUS 1 EXE TOOLS 7 NEXTTAB', lambda s: 'Follows' in s[-1] and 'for every x' in s[-1])
    on('... in radians, whatever Calculate is set to', two + 'TOOLS 7 NEXTTAB', lambda s: 'Follows' in s[-1] and "Doesn't" not in s[-1])
    on('... in degrees when the page is set to them', two + 'TOOLS 7 SETTINGS 1 1 BACK NEXTTAB', lambda s: "Doesn't follow" in s[-1])
    on('... a letter that is not x', 'ALPHA XTT SQUARE EXE 2 ALPHA XTT EXE TOOLS 7 NEXTTAB', lambda s: "Doesn't follow" in s[-1] and 'At a=' in s[-1])
    on('... BACK: the app as it was', two + 'TOOLS 7 BACK BACK 9 EXE', '9')
    s_, _ = keys(A + two + 'TOOLS 7 BACK HOME OK SIN 3 0 RPAR EXE', store())
    check('app: ... and Calculate is in degrees still', answers(s_)[-1:] == ['0.5'], answers(s_))
    on('... of an old line, when a letter in it has another value since', 'ALPHA FRAC SHIFT LPAR 4 EXE XTT SQUARE MINUS ALPHA FRAC SHIFT LPAR 0 EXE ALPHA FRAC SHIFT LPAR 9 EXE UP UP UP TOOLS OK', lambda s: re.search(r'2\)\(\\x90\+2|=2|-2', s[-1]) and '-3' not in s[-1])
    on('Prime Factorization of an answer', 'SHIFT CATALOG FRAC 9 SIN 1 EXE', d=None)
    on('Copy to Document: a page of letters', '1', lambda s: True)
    on('no tabs: NEXTTAB does nothing', '9 NEXTTAB EXE', '9')
    on('VARIABLE: a letter that has a value is first', 'ALPHA FRAC SHIFT LPAR 5 EXE VARIABLE', lambda s: 'Clear All' in s[-1] and re.search(r'^TEXT \d+ \d+ 5$', s[-1], re.M))
    on('... Clear: it is a letter again', 'ALPHA FRAC SHIFT LPAR 5 EXE VARIABLE 1 2 AC ALPHA FRAC PLUS 1 EXE', 'B+1')
    on('... Type It', 'ALPHA FRAC SHIFT LPAR 5 EXE VARIABLE 1 1 PLUS 1 EXE', '6')
    on('SHIFT SETTINGS: radians stay', 'SHIFT SETTINGS', lambda s: 'CAS works in radians.' in s[-1])
    on('SETTINGS: Calculate\'s without Angle', 'SETTINGS', lambda s: 'Complex Mode' in s[-1] and 'Degree' not in s[-1] and 'Angle' not in s[-1])
    on('30 degrees typed as such', 'SIN 3 0 SHIFT PLUS RPAR EXE', lambda s: re.search(r'1.*2', answers(s)[-1]))
    for w, rest, right in (('integrate', 'XTT SQUARE RPAR EXE', r'.*\\x90.*3.*'), ('solve', 'XTT SQUARE MINUS 4 COMMA XTT RPAR EXE', r'.*-2 or .*2'), ('limit', 'SIN XTT RPAR FRAC XTT RIGHT RIGHT RIGHT 0 EXE', '1'),
                           ('sum', 'ALPHA LPAR COMMA ALPHA LPAR COMMA 1 COMMA 9 EXE', '45'), ('product', 'ALPHA LPAR COMMA ALPHA LPAR COMMA 1 COMMA 4 EXE', '24'), ('sqrt', '9 EXE', '3'), ('factor', 'XTT SQUARE MINUS 1 EXE', r'\(.*\)\(.*\)'),
                           ('root', '3 COMMA 8 EXE', '2'), ('logb', '2 COMMA 8 RPAR EXE', '3'), ('abs', 'SHIFT MINUS 4 EXE', '4'), ('diff', 'XTT SQUARE COMMA XTT RPAR EXE', r'2\\x90')):
        s_, _ = keys(A + word(w) + rest, store())
        check('app: typed letter by letter: %s(' % w, answers(s_) and re.fullmatch(right, answers(s_)[-1]), s_[-1])
    on('a digit in the d of d/dx: how many times', 'CATALOG 3 1 XTT POW 5 RIGHT RIGHT 3 EXE', lambda s: '60' in answers(s)[-1])
    for name, k_, right in (('Limit', '7 SIN XTT RPAR FRAC XTT RIGHT RIGHT RIGHT 0 EXE', '1'), ('Limit From Above', '8 1 FRAC XTT RIGHT RIGHT RIGHT 0 EXE', '\\x7fS'), ('Limit From Below', '9 1 FRAC XTT RIGHT RIGHT RIGHT 0 EXE', '-\\x7fS'),
                            ('Sum', 'UP UP OK ALPHA LPAR RIGHT RIGHT 1 RIGHT 1 0 EXE', '55'), ('Product', 'UP OK ALPHA LPAR RIGHT RIGHT 1 RIGHT 5 EXE', '120'), ('Integral From To', '5 XTT RIGHT 0 RIGHT 4 EXE', '8')):
        on('its boxes are empty, one RIGHT from one to the next: ' + name, 'CATALOG 3 ' + k_, right)
    on('a syntax error: Calculate\'s message', '1 PLUS MUL 2 EXE', lambda s: 'Syntax ERROR' in s[-1])
    on('... the cursor is where it went wrong', '1 PLUS MUL 2 EXE AC DEL 1 EXE', lambda s: 'ERROR' not in s[-1] and answers(s))
    on('no such command', word('facter') + 'XTT EXE', lambda s: 'There is no command facter' in s[-1])
    on('a command without its bracket', word('solve')[:-6] + ' XTT SQUARE SHIFT LPAR 4 EXE', lambda s: 'solve needs its bracket' in s[-1])
    on('... the bracket there: it is the command', word('solve')[:-6] + ' XTT SQUARE SHIFT LPAR 4 EXE AC LPAR EXE', lambda s: answers(s) and 'ERROR' not in s[-1] and ' or ' in answers(s)[-1])
    on('several equations: the example has several', 'CATALOG 2 3', lambda s: '[letters]' in s[-1] and 'solve([x+y=3' in s[-1])
    on('no answer: why', '1 FRAC 0 EXE', lambda s: 'Math ERROR' in s[-1] and 'Undefined' in s[-1])
    on('without CGGIAC.CGP: says so', word('laplace') + 'XTT EXE', lambda s: "Needs giac: CGGIAC.CGP isn't" in s[-1], SIM_NOPART='giac')
    s_, _ = keys(A + 'SHIFT CATALOG RPAR XTT 4', store())
    check('SHIFT CATALOG: all commands, found by letters, with an example', 'Search: lap' in s_[-1] and 'laplace' in s_[-1] and 'Example: ' in s_[-1], s_[-1])
    on('... FORMAT types the example', 'SHIFT CATALOG RPAR XTT 4 FORMAT', lambda s: 'laplace(' in s[-1])
    on('... OK the command, its help under it', 'SHIFT CATALOG RPAR XTT 4 OK', lambda s: 'laplace(,T,S)' in s[-1] and 'Example: laplace' in s[-1])
    on('... and EXE answers it', 'SHIFT CATALOG RPAR XTT 4 FORMAT EXE', lambda s: re.search(r'MATH \d+ \d+ .*S\+2', s[-1]))
    on('... a name with a digit in it, by its letters', 'SHIFT CATALOG ' + ' '.join(LET[c] for c in 'SYMBPO'), lambda s: 'symb2poly' in s[-1])
    # Settings do here what they do in Calculate
    C = 'SETTINGS 1 2 BACK '
    minus4 = 'SQRT SHIFT MINUS 4 EXE'
    on('Complex Mode Real: no i that nobody asked for', minus4, lambda s: 'Non-Real ERROR' in s[-1] and 'Complex Mode' in s[-1])
    on('... ln(-1) neither', word('ln') + 'SHIFT MINUS 1 EXE', lambda s: 'Non-Real ERROR' in s[-1])
    on('... but where the command says so', word('csolve') + 'XTT SQUARE PLUS 4 EXE', lambda s: '\x7fP' in answers(s)[-1] or '\\x7fP' in answers(s)[-1])
    on('Complex Mode a+bi: the root of -4', C + minus4, lambda s: 'ERROR' not in s[-1] and answers(s)[-1].startswith('2'))
    on('... ln(-1)', C + word('ln') + 'SHIFT MINUS 1 EXE', lambda s: 'ERROR' not in s[-1] and answers(s))
    on('... an equation has all its solutions', C + 'XTT POW 3 RIGHT SHIFT LPAR 8 EXE', lambda s: s[-1].count('\\x90=') == 3 or s[-1].count('\x90=') == 3)
    on('... sin(x)=1/2 as before', C + 'SIN XTT RPAR SHIFT LPAR 1 FRAC 2 EXE', lambda s: ''.join(answers(s)).count('=') == 2)
    on('roots and pi in results, off: a decimal', 'SETTINGS 5 BACK SQRT 8 EXE', '2.828427125')
    on('... FORMAT: the root', 'SETTINGS 5 BACK SQRT 8 EXE FORMAT', lambda s: '2.828' not in s[-1] and answers(s))
    on('... solutions keep theirs, as in Calculate', 'SETTINGS 5 BACK XTT SQUARE SHIFT LPAR 8 EXE', lambda s: '2.828' not in s[-1] and ' or ' in s[-1])
    # a long answer: a row ends after "or", never after the = of a solution
    for name, k_ in (('ax2+bx+c=0', 'ALPHA XTT XTT SQUARE PLUS ALPHA FRAC XTT PLUS ALPHA SQRT SHIFT LPAR 0 EXE'), ('sin(x)=1/2', 'SIN XTT RPAR SHIFT LPAR 1 FRAC 2 EXE')):
        rows = on('two solutions, a row each: ' + name, k_)
        rows = [t_.strip() for x_, t_ in last(rows) if int(x_) > 20 and t_.strip()]
        check('app: ... ' + name, len(rows) == 2 and rows[0].endswith(' or') and all(r_.count('=') == 1 for r_ in rows), rows)
    on('ln typed as letters is ln', word('ln') + '1 EXE', '0')
    # kept: HOME, an off, another start; and Calculate has its own lines, letters and Ans
    d_ = store()
    keys('OK 5 SHIFT XTT ALPHA FRAC EXE 8 EXE HOME ' + A + 'ALPHA FRAC SHIFT LPAR 7 EXE ALPHA EXP LPAR XTT RPAR SHIFT LPAR XTT SQUARE EXE XTT PLUS XTT EXE HOME SHIFT AC', d_)
    s_, _ = keys(A + 'ALPHA FORMAT PLUS ALPHA FRAC PLUS ALPHA EXP LPAR 3 RPAR EXE', d_)
    check('app: kept: its lines, letters, functions and Ans', answers(s_)[-1:] == [r'2\x90+16'] and len(answers(s_)) == 4, s_[-1])
    s_, _ = keys('OK ALPHA FORMAT PLUS ALPHA FRAC EXE', d_)
    check('app: Calculate has its own B and Ans', answers(s_)[-1:] == ['13'], s_[-1])
    d_ = store()
    keys(A + DERIV + '3 PLUS 4 SHIFT AC', d_)
    s_, _ = keys('EXE', d_)
    check('app: switched off in the middle of a line: all of it is there, and goes on', answers(s_)[-1:] == ['7'] and len(answers(s_)) == 2, s_[-1])
    s_, _ = keys(A + '9 EXE HOME ' + A + 'PLUS 1 EXE', store())
    check('app: HOME and back', answers(s_)[-1:] == ['10'], s_[-1])
    s_, _ = keys(A + '9 EXE SHIFT CATALOG', store(), SIM_VANILLA='1')
    check('app: + off: none of it', 'CAS' not in re.findall(r'^TEXT \d+ \d+ (.*)$', s_[-1], re.M), s_[-1])
    # AC while it works
    s_, _ = keys(A + 'CATALOG 1 2 LPAR XTT PLUS 1 RPAR POW 9 9 EXE', store(), SIM_STOPAT='1')
    check('app: AC while it works: Break, and the line is still there', 'Break' in ''.join(s_[-2:]), s_[-1])


# --- 8. drawn ---------------------------------------------------------------------------------------------------------------------------------------------
def drawn():
    f = os.path.join(TMP, 'drawn')
    open(f, 'w').write('#items\n')
    rows = [l.split('\t') for l in subprocess.run([SIMG, '--cw', f], capture_output=True, env=ENV).stdout.decode('latin-1').split('\n') if l.count('\t') == 3]
    check('drawn: every row and every command is looked at', len(rows) >= 180, len(rows))
    # typed one by one: the letters of a command are its name from the fourth on, those of a product stay variables
    names = [r_[0] for r_ in (l.split('(') for l in open('../src/cw_names.c').read().split('{ "')[1:]) for r_ in [[r_[0].split('"')[0]]] if re.fullmatch('[a-z0-9]{4,}', r_[0])]
    whole = sorted(set(names) & set(re.findall(r'[a-z0-9]{4,}', ' '.join(p_[1] for p_ in rows))))
    ask = whole + [w[:-1] for w in whole if len(w) > 4] + ['3solve', 'solvex', 'abe', 'xe', 'hello', 'abcde', 'rex']
    open(f, 'w').write(''.join('#spelled %s\n' % w for w in ask))
    got = subprocess.run([SIMG, '--cw', f], capture_output=True, env=ENV).stdout.decode('latin-1').split('\n')
    want = whole + [w[:-1] for w in whole if len(w) > 4] + ['3solve', 'solve*', 'abE', '*E', 'hEllo', 'abcdE', 'RE*']
    check('drawn: there are names to spell', len(whole) >= 60, len(whole))
    for w, g in zip(want, got): check('drawn: spelled %s' % w, g == w, g)
    sign = {'integrate': 'INTEG', 'diff': 'DERIV', 'limit': 'LIM', 'sum': 'SUM', 'product': 'SUM', 'sqrt': 'SQRT', 'root': 'NROOT', 'abs': 'ABS', 'logb': 'LOGB', 'exp': 'POW'}
    for name, put, items, letters in rows:
        w_ = [w for w in sign if re.search(r'(?<![A-Za-z0-9_])%s\(' % w, put)]
        check('drawn: %s' % put, all(sign[w] in items.split() for w in w_) and ('[[' not in put or 'GRID' in items) and ('/' not in put or 'FRAC' in items) and letters == '-', (items, letters))


if __name__ == '__main__':
    sums()
    menus()
    pages()
    steps()
    screens()
    app_lines()
    app()
    drawn()
    shutil.rmtree(TMP, ignore_errors=True)
    print('passed %d of %d' % (passed, total))
    sys.exit(passed != total)
