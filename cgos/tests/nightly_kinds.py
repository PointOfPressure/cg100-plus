"""V210NIGHTLY: the questions nightly.py asks, kind by kind, and what is right for each, by SymPy and mpmath alone.
A kind is a class: make(R) gives a question's numbers (tuples of whole numbers, words and trees, so that nightly.py can make them smaller),
ask(p) what is typed, judge(p, a) returns when the answer is right and raises Wrong, Cant (it says it can't: not a finding) or Unsure
(the checker can't tell: never a finding). A new kind is one more class with @kind; nightlytest.py then
sees by itself whether its answers pass and whether changed ones are caught.

A tree is what a student types: a whole number, 'x', ('q', 1, 2), (op, a, b) with + - * / ^, or (function, a)."""
import math, random, re, sys
import mpmath as mp
import sympy as sp
mp.mp.dps = 30
x = sp.Symbol('x', real=True)
Y, Z = sp.Symbol('Y'), sp.Symbol('Z')
NS = dict(x=x, E=sp.E, pi=sp.pi, I=sp.I, log=sp.log, Abs=sp.Abs, oo=sp.oo, Y=Y, Z=Z, S=sp.Symbol('S'), N=sp.Symbol('N'), Q=sp.Symbol('Q'), C=sp.Symbol('C'), O=sp.Symbol('O'))
KINDS = {}
def kind(name, topic):
    def f(c): c.name, c.topic = name, topic; KINDS[name] = c; return c
    return f

class Wrong(Exception):
    """fault: a few words that stay the same however small the question gets; right: the right answer; how: how that was found"""
    def __init__(s, fault, right, how): super().__init__(fault); s.fault, s.right, s.how = fault, str(right), how
class Unsure(Exception): pass
class Cant(Exception): pass
class Domain(Exception): pass           # no real value here
class Branch(Exception): pass           # an odd root of something negative: real for CASIO, not for SymPy

# ---- trees
FN = {'sin': 'sin', 'cos': 'cos', 'tan': 'tan', 'sec': 'sec', 'cosec': 'cosec', 'cot': 'cot', 'ln': 'ln', 'sqrt': 'sqrt', 'abs': 'abs',
      'asin': 'asin', 'acos': 'acos', 'atan': 'atan', 'sinh': 'sinh', 'cosh': 'cosh', 'tanh': 'tanh'}
SY = dict(sin=sp.sin, cos=sp.cos, tan=sp.tan, sec=sp.sec, cosec=sp.csc, cot=sp.cot, ln=sp.log, sqrt=sp.sqrt, abs=sp.Abs, asin=sp.asin, acos=sp.acos, atan=sp.atan,
          sinh=sp.sinh, cosh=sp.cosh, tanh=sp.tanh, exp=sp.exp)
OPS = set('+-*/^') | set(FN) | {'exp', 'q'}
is_tree = lambda t: isinstance(t, int) or t == 'x' or isinstance(t, tuple) and bool(t) and isinstance(t[0], str) and t[0] in OPS

def ty(t, need=0):
    """as typed (the calculator's ASCII form; ~ is the (-) key)"""
    s, own = _ty(t)
    return '(' + s + ')' if own < need else s
def _ty(t):                             # (text, 0 a sum, 1 a minus in front, 2 a product, 3 one thing)
    if isinstance(t, int): return (str(t), 3) if t >= 0 else ('~%d' % -t, 1)
    if isinstance(t, str): return t, 3
    o = t[0]
    if o == 'q': return '((%s)/(%d))' % (ty(t[1]), t[2]), 3
    if o == 'exp': return 'e^(%s)' % ty(t[1]), 3
    if o in FN: return '%s(%s)' % (FN[o], ty(t[1])), 3
    a, b = t[1], t[2]
    if o in '+-':
        if isinstance(b, int) and b < 0: o, b = '-' if o == '+' else '+', -b
        elif isinstance(b, tuple) and b[0] == '*' and isinstance(b[1], int) and b[1] < 0: o, b = '-' if o == '+' else '+', ('*', -b[1], b[2])
        return ty(a) + o + ty(b, 0 if o == '+' else 2), 0
    if o == '*':
        if a == 1: return _ty(b)
        if a == -1: return '~' + ty(b, 2), 1
        if isinstance(a, int) and a < 0: return '~' + _ty(('*', -a, b))[0], 1
        l, r = ty(a, 2), ty(b, 2)
        return l + ('*' if r[0].isdigit() and l[-1].isdigit() else '') + (r if not (r[0].isdigit() and not l[-1].isdigit()) else '(' + r + ')'), 2
    if o == '/': return '((%s)/(%s))' % (ty(a), ty(b)), 3
    return '%s^(%s)' % (ty(a, 3), ty(b)), 3

def sy(t):
    if isinstance(t, int): return sp.Integer(t)
    if t == 'x': return x
    o = t[0]
    if o == 'q': return sp.Rational(t[1], t[2])
    if o in SY: return SY[o](sy(t[1]))
    a, b = sy(t[1]), sy(t[2])
    return a + b if o == '+' else a - b if o == '-' else a * b if o == '*' else a / b if o == '/' else a ** b

MF = dict(sin=mp.sin, cos=mp.cos, atan=mp.atan, sinh=mp.sinh, cosh=mp.cosh, tanh=mp.tanh, abs=abs, exp=mp.exp)
def at(t, v, turn=1):
    """its real value at x = v, 30 digits (turn: one of the angle's units in radians); Domain where a student has none either"""
    if isinstance(t, (int, mp.mpf)): return mp.mpf(t)
    if t == 'x': return mp.mpf(v)
    o = t[0]
    if o == 'q': return mp.mpf(t[1]) / t[2]
    a = at(t[1], v, turn)
    if o in ('sin', 'cos', 'tan', 'sec', 'cosec', 'cot'):
        s, c = mp.sin(a * turn), mp.cos(a * turn)
        if o == 'sin': return s
        if o == 'cos': return c
        top, bot = {'tan': (s, c), 'sec': (1, c), 'cosec': (1, s), 'cot': (c, s)}[o]
        if abs(bot) < mp.mpf(10) ** -20: raise Domain
        return top / bot
    if o in ('asin', 'acos'):
        if abs(a) > 1: raise Domain
        return getattr(mp, o)(a) / turn
    if o == 'atan': return mp.atan(a) / turn
    if o == 'ln':
        if a <= 0: raise Domain
        return mp.log(a)
    if o == 'sqrt':
        if a < 0: raise Domain
        return mp.sqrt(a)
    if o in MF: return MF[o](a)
    b = at(t[2], v, turn)
    if o == '+': return a + b
    if o == '-': return a - b
    if o == '*': return a * b
    if o == '/' or o == '^' and b < 0 and a == 0:
        if o == '^' or abs(b) < mp.mpf(10) ** -22: raise Domain
        return a / b
    if a < 0 and b != int(b):
        if isinstance(t[2], tuple) and t[2][0] == 'q' and t[2][2] % 2: raise Branch
        raise Domain
    if abs(b) > 400 or abs(a) > 1e6: raise Domain
    return a ** b
def real_at(t, v, turn=1):
    try: return at(t, v, turn)
    except (Domain, Branch, OverflowError, ZeroDivisionError): return None

def shaken(t, v, turn, R):
    """the same with every step out by up to 1 in 10^15, as a calculator's steps are: how far the end moves is what no calculator can tell"""
    if isinstance(t, int) or t == 'x' or t[0] == 'q': return at(t, v, turn)
    kids = [k if isinstance(k, int) or k[0] == 'q' else shaken(k, v, turn, R) for k in t[1:]]
    return at((t[0], *kids), v, turn) * (1 + mp.mpf(R.uniform(-1, 1)) * mp.mpf(10) ** -15)

# ---- its answers
def S(t):
    try: return sp.sympify(t, locals=NS)
    except Exception: raise Unsure('its answer could not be read: ' + t[:80])
def parts(t):
    """[a,b] apart, also nested"""
    out, d, cur = [], 0, ''
    for c in t.strip()[1:-1]:
        d += (c in '([') - (c in ')]')
        if c == ',' and not d: out.append(cur); cur = ''
        else: cur += c
    return out + [cur] if cur else out
NONE = ('No Solution', 'No Real Roots')
def text_of(a):
    """the answer in SymPy's writing; Cant when it says it has none"""
    if 'ERROR' in a['shown'] or a['shown'].startswith("Can't"): raise Cant(a['shown'])
    if a['text'] is None: raise Unsure('no value to read: ' + a['shown'][:60])
    return a['text']
def num(e):
    """a complex number of an expression without letters"""
    if isinstance(e, str): e = S(e)
    if e.free_symbols: raise Unsure('letters in %s' % e)
    try: v = mp.mpmathify(sp.N(e, 30))
    except TypeError: raise Unsure('no number: %s' % e)
    if not mp.isfinite(v): raise Unsure('no number: %s' % e)
    return v
def near(a, b, rel=1e-7): return abs(a - b) <= rel * (1 + abs(b))
def shown_near(text, want, v=None, sf=0):
    """a decimal as shown against the right value: right to its last digit (0.021029 for 0.0210289...); an exact one to 9 digits. sf: the
    screen rounds to so many figures (0.9999955 is 1 there)"""
    want = mp.mpf(want)
    if sf and v is not None and abs(want) < 1e-12 and abs(v - want) < 1e-13: return True         # (a tail nobody can tell from 0)
    if sf and v is not None and want and abs(v - want) <= 0.51 * mp.mpf(10) ** (mp.floor(mp.log10(abs(want))) + 1 - sf): return True
    m = re.fullmatch(r'\s*([~-]?)(\d+)\.?(\d*)(?:E([~-]?\d+))?\s*', text)
    if not m: return v is not None and near(mp.mpf(v), want, 1e-8)
    got = mp.mpf('%s%s.%s' % ('-' if m[1] else '', m[2], m[3] or '0')) * mp.mpf(10) ** int((m[4] or '0').replace('~', '-'))
    unit = mp.mpf(10) ** (int((m[4] or '0').replace('~', '-')) - len(m[3]))
    return abs(got - want) <= (0.51 * unit if m[3] or m[4] else 1e-9) + abs(want) * mp.mpf(10) ** -9
SPOTS = [mp.mpf(k) / 97 for k in (13, 41, 88, 125, 171, 239, 301, 388, -17, -64, -119, -203, -291, 455, 902, -777)]
def same_curve(f, e, fault, how, want):
    """f(v): the right value (or None) against the expression e in x, at 16 places: Wrong when two of them differ"""
    if e.free_symbols - {x}: raise Unsure('letters in %s' % e)
    bad, good = [], 0
    for v in SPOTS:
        r = f(v)
        if r is None or abs(r) > 1e12: continue
        try: g = mp.mpmathify(sp.N(e.subs(x, sp.Rational(int(v * 97 + (0.5 if v > 0 else -0.5)), 97)), 25))
        except Exception: continue
        if not mp.isfinite(g) or abs(mp.im(g)) > 1e-12 * (1 + abs(g)): continue
        if near(mp.re(g), r, 1e-8): good += 1
        else: bad.append((v, r, mp.re(g)))
    if len(bad) > 1: v, r, g = bad[0]; raise Wrong(fault, want, how + '; at x = %s it is %s, the answer gives %s' % (mp.nstr(v, 5), mp.nstr(r, 9), mp.nstr(g, 9)))
    if bad or good < 2: raise Unsure('too few places to compare')
def roots_in(t, lo, hi, turn=1, n=6000):
    """the real x in [lo, hi] where the tree is 0: changes of sign and places where it only touches, each then found to 25 digits"""
    lo, hi = mp.mpf(lo), mp.mpf(hi)
    from cqsweep import fnum, val
    e = sy(t)
    if turn != 1: e = e.subs(x, x * sp.pi / 180)
    f = fnum(e); got = []
    def add(a, b):
        try:
            r = mp.findroot(lambda v: at(t, v, turn), (a, b), solver='anderson', tol=1e-22, maxsteps=60) if a != b else mp.mpf(a)
        except Exception:
            try: r = mp.findroot(lambda v: at(t, v, turn), (mp.mpf(a) + b) / 2, tol=1e-18, maxsteps=60)
            except Exception: return
        q = real_at(t, r, turn)
        if q is None or not is_root(t, r, q, turn) or not lo - 1e-12 <= r <= hi + 1e-12: return
        if not any(abs(r - o) < 1e-6 * (1 + abs(r)) for o in got): got.append(r)
    X = [float(lo) + float(hi - lo) * i / n for i in range(n + 1)]
    V = [val(f, v) for v in X]
    for i in range(n + 1):
        b = V[i]
        if abs(b) < 1e-12 and not (i and abs(V[i - 1]) < 1e-12) or i in (0, n) and abs(b) < 1e-10: add(lo if i == 0 else hi if i == n else X[i], lo if i == 0 else hi if i == n else X[i])
        if i and V[i - 1] * b < 0: add(X[i - 1], X[i])
        if i > 1:
            p, q = V[i - 2], V[i - 1]
            if p * q > 0 and q * b > 0 and abs(q) <= abs(p) and abs(q) <= abs(b) and abs(q) < 0.05: touch(t, X[i - 2], X[i], turn, add)
    return sorted(got)
def is_root(t, r, q, turn=1):
    """0 there and not beside it: a difference of 1e-20 between two sides that are both 1e-20 is no root (nor sinh 80 = cosh 80, the same to
    30 digits: 120 of them; nor a place where it is 0 all round)"""
    with mp.workdps(120): return is_root_(t, r, beside(t, r, turn) if q is None or abs(q) < 1e-12 else q, turn)
def beside(t, r, turn=1):
    """its value at r; where it has none, a hair to the one side it has any: -7/3 in digits lies outside sqrt(3x+7), whose root it is
    (values on both sides: a hole, as x^2/x has at 0, and no root)"""
    q, l, u = (real_at(t, r + d * mp.mpf(10) ** -25 * (1 + abs(r)), turn) for d in (0, -1, 1))
    return q if q is not None else None if l is not None and u is not None else u if l is None else l
def is_root_(t, r, q, turn):
    s = [abs(v) for v in (real_at(t, r + d, turn) for d in (mp.mpf('0.01'), -mp.mpf('0.01'), mp.mpf('0.001'), -mp.mpf('0.001'))) if v is not None]
    return q is not None and abs(q) <= 1e-9 and bool(s) and max(s) > 0 and abs(q) <= 1e-6 * max(s)
def touch(t, a, b, turn, add):
    try:
        r = mp.findroot(lambda v: mp.diff(lambda w: at(t, w, turn), v), (mp.mpf(a) + b) / 2, tol=1e-15, maxsteps=40)
        if a <= r <= b and abs(at(t, r, turn)) < 1e-15: add(r, r)
    except Exception: pass
def roots_judge(t, ours, want, lo=None, hi=None, turn=1, how='each root put into the equation; the others by changes of sign'):
    nice = lambda rs: ', '.join(mp.nstr(r, 10) for r in rs[:12]) + ' ...' * (len(rs) > 12) or 'no root'
    for o in ours:
        if abs(mp.im(o)) > 1e-12: raise Unsure('complex root')
        o = mp.re(o)
        if any(near(o, w, 2e-9) for w in want): continue
        try: q = at(t, o, turn)
        except Branch: raise Unsure('an odd root of a negative')
        except Domain:
            if is_root(t, o, None, turn): continue
            if any(real_at(t, o + d, turn) is not None for d in (1e-9, -1e-9)): raise Unsure('at the edge of where it has a value')
            raise Wrong('a root that is none', nice(want), 'put into the equation: it has no value there')
        step = max(mp.mpf(10) ** -9 * (1 + abs(o)), mp.mpf(10) ** -12)
        with mp.workdps(120): l, r = real_at(t, o - step, turn), real_at(t, o + step, turn)
        if not is_root(t, o, q, turn) and not (l is not None and r is not None and l * r <= 0):
            raise Wrong('a root that is none', nice(want), 'put into the equation: the two sides differ by ' + mp.nstr(abs(q), 6))
        if lo is not None and not mp.mpf(lo) - 1e-9 <= o <= mp.mpf(hi) + 1e-9: raise Wrong('a root outside the range', nice(want), 'the range asked for')
    miss = [w for w in want if not any(near(o, w, 1e-7) for o in ours)]
    # (a root of a high order is so flat that the search finds it again a little beside it)
    if miss and all(any(abs(o - w) < 0.01 * (1 + abs(w)) and abs(at(t, w, turn)) < 1e-9 for o in ours) for w in miss): raise Unsure('a very flat root')
    if miss: raise Wrong('a root is missing', nice(want), how + '; missing: ' + nice(miss))
    got = sorted(mp.re(o) for o in ours)
    if any(near(a, b, 1e-12) for a, b in zip(got, got[1:])): raise Wrong('the same root twice', nice(want), how)
def root_list(a):
    if a['shown'] in NONE: return []
    t = text_of(a)
    return [num(p) for p in (parts(t) if t[0] == '[' else [t.split('==')[-1]])]

# ---- pieces of questions
nz = lambda R, a, b: R.choice([i for i in range(a, b + 1) if i])
add = lambda a, b: a if b == 0 else ('+', a, b)
mul = lambda k, t: t if k == 1 else ('*', k, t)
lin = lambda a, b: add(mul(a, 'x'), b)
pw = lambda k: 'x' if k == 1 else ('^', 'x', k)
def poly(*c):
    """highest power first"""
    t = None
    for i, k in enumerate(c):
        n = len(c) - 1 - i
        if k: m = mul(k, pw(n)) if n else k; t = m if t is None else ('+', t, m)
    return t if t is not None else 0
def inner(R): return R.choice(['x', 'x', mul(R.randint(2, 5), 'x'), lin(R.randint(1, 5), nz(R, -7, 7)), poly(1, 0, nz(R, -6, 6))])
def easy(R):
    """a function an A-level question is made of"""
    k = R.choice(['pow', 'pow', 'exp', 'ln', 'sin', 'cos', 'tan', 'sec', 'sqrt', 'poly', 'inv'])
    u = inner(R)
    if k == 'pow': return ('^', u, R.choice([2, 3, 4, 5, -1, -2, ('q', 1, 2), ('q', 3, 2), ('q', -1, 2)])) if u != 'x' else pw(R.randint(1, 5))
    if k == 'poly': return poly(*[R.randint(-6, 6) for _ in range(R.randint(2, 3))], nz(R, -9, 9))
    if R.random() < 0.12: return (R.choice(['asin', 'acos', 'atan', 'sinh', 'cosh', 'tanh', 'cosec', 'cot']), u)
    if k == 'inv': return ('/', nz(R, 1, 6), lin(R.randint(1, 4), nz(R, -7, 7)))
    return (k, u)
def smooth(R, d=1):
    if d == 0: return easy(R)
    k = R.random()
    a, b = smooth(R, d - 1), easy(R)
    if k < 0.35: return ('*', a, b)
    if k < 0.6: return ('/', a, b)
    if k < 0.8: return ('+', mul(nz(R, -5, 5), a), b)
    if k < 0.9: return ('^', (R.choice(['sin', 'cos', 'tan']), mul(R.randint(1, 4), 'x')), R.randint(2, 4))
    return a
cas = lambda q, **k: dict(way='cas', q=q, **k)
def has_x(t): return t == 'x' or isinstance(t, tuple) and any(has_x(c) for c in t[1:])
def ok_tree(*ts):
    """typed so, it means what it is here (nothing divided by 0, no 0^0), and x is in it"""
    for t in ts:
        if not is_tree(t): return False
        if isinstance(t, tuple):
            if t[0] in ('/', 'q') and t[2] == 0 or t[0] == '^' and t[1] == 0: return False
            if t[0] != 'q' and not ok_tree(*t[1:]): return False
    return True

# ---- calculus
@kind('diff', 'Differentiate')
class Diff:
    make = staticmethod(lambda R: (smooth(R, R.choice([0, 1, 1, 2])),))
    @staticmethod
    def ask(p): return cas('diff(%s)' % ty(p[0])) if ok_tree(p[0]) and has_x(p[0]) else None
    @staticmethod
    def judge(p, a):
        d = sp.diff(sy(p[0]), x)
        g = S(text_of(a))
        def f(v):
            if real_at(p[0], v) is None: return None
            try: return mp.diff(lambda w: at(p[0], w), v)
            except (Domain, Branch): return None
        same_curve(f, g, 'a wrong derivative', 'differentiated by mpmath in numbers and by SymPy', d)

@kind('integral', 'Integrate')
class Integral:
    @staticmethod
    def make(R):
        k = R.choice(['lin', 'lin', 'parts', 'parts', 'chain', 'chain', 'rational', 'rational', 'trig', 'poly', 'root', 'hard', 'hard', 'hard'])
        u = lin(R.randint(1, 5), R.choice([0, 0, nz(R, -7, 7)]))
        if k == 'lin': t = R.choice([('sin', u), ('cos', u), ('exp', u), ('/', nz(R, 1, 6), u), ('^', u, R.choice([2, 3, 4, -2, -3, ('q', 1, 2), ('q', -1, 2)])), ('^', ('sec', u), 2), ('tan', u)])
        elif k == 'parts': t = ('*', R.choice(['x', pw(2), lin(R.randint(1, 3), nz(R, -5, 5))]), R.choice([('exp', mul(nz(R, -3, 3), 'x')), ('sin', mul(R.randint(1, 4), 'x')), ('cos', mul(R.randint(1, 4), 'x')), ('ln', 'x')]))
        elif k == 'chain':
            q = poly(1, 0, nz(R, -7, 7))
            t = R.choice([('*', 'x', ('^', q, R.choice([2, 3, 4, ('q', 1, 2), -2]))), ('/', mul(R.randint(1, 4), 'x'), q), ('*', 'x', ('exp', poly(nz(R, -2, 2), 0, 0))),
                          ('*', ('cos', 'x'), ('^', ('sin', 'x'), R.randint(1, 4))), ('*', ('sin', 'x'), ('^', ('cos', 'x'), R.randint(1, 4))), ('/', ('ln', 'x'), 'x'), ('/', ('exp', 'x'), ('+', ('exp', 'x'), R.randint(1, 5)))])
        elif k == 'rational':
            b, c = R.sample([i for i in range(-6, 7) if i], 2)
            t = ('/', R.choice([R.randint(1, 9), lin(R.randint(1, 5), nz(R, -9, 9)), poly(1, 0, nz(R, -5, 5))]), R.choice([('*', lin(1, b), lin(R.choice([1, 1, 2]), c)), ('*', lin(1, b), ('^', lin(1, c), 2)), poly(1, 0, R.choice([1, 4, 9, -4, -9]))]))
        elif k == 'trig': t = R.choice([('^', (R.choice(['sin', 'cos', 'tan']), mul(R.randint(1, 4), 'x')), R.choice([2, 2, 3])), ('*', ('sin', mul(R.randint(1, 4), 'x')), ('cos', mul(R.randint(1, 4), 'x')))])
        elif k == 'hard':
            n, m = R.randint(1, 4), R.randint(1, 4)
            sx, cx = ('sin', mul(n, 'x')), ('cos', mul(n, 'x'))
            t = R.choice([('*', ('exp', mul(nz(R, -3, 3), 'x')), R.choice([sx, cx])), ('^', ('ln', mul(n, 'x')), 2), ('/', ('ln', 'x'), pw(R.randint(2, 4))), ('*', ('^', sx, 2), ('^', cx, 2)), ('*', sx, ('sin', mul(m, 'x'))), ('*', cx, ('cos', mul(m, 'x'))),
                          ('/', 'x', ('^', lin(n, m), R.choice([2, 3]))), ('/', nz(R, 1, 6), ('+', m * m, ('*', n * n, pw(2)))), ('/', 1, ('sqrt', ('-', m * m, ('*', n * n, pw(2))))), ('sqrt', ('-', m * m, pw(2))), ('*', pw(3), ('sqrt', poly(1, 0, m))), ('*', pw(3), ('exp', pw(2))),
                          ('atan', mul(n, 'x')), ('*', 'x', ('^', ('sec', 'x'), 2)), ('/', ('exp', mul(2, 'x')), ('+', ('exp', 'x'), m)), ('/', 1, ('*', 'x', ('^', ('ln', 'x'), R.choice([1, 2])))), ('/', sx, ('+', m + 1, cx)), ('/', poly(1, R.randint(-3, 3), 0, nz(R, -5, 5)), poly(1, 0, -m * m)),
                          ('/', poly(1, nz(R, -4, 4)), poly(1, 2 * nz(R, -3, 3), 9 + m * m)), ('*', ('^', 'x', ('q', 1, 2)), ('ln', 'x')), ('^', ('+', 'x', ('/', m, 'x')), 2), ('/', ('+', 'x', m), ('sqrt', 'x')), ('*', ('sec', mul(n, 'x')), ('tan', mul(n, 'x'))), ('^', R.randint(2, 5), mul(n, 'x')),
                          ('/', 1, ('+', m, ('exp', 'x'))), ('*', ('tan', 'x'), ('^', ('sec', 'x'), R.choice([2, 4]))), ('^', sx, R.choice([4, 5])), ('*', ('sinh', mul(n, 'x')), 'x'), ('^', ('cosh', mul(n, 'x')), 2)])
        elif k == 'root': t = R.choice([('*', 'x', ('sqrt', lin(1, nz(R, -6, 6)))), ('/', 'x', ('sqrt', lin(R.randint(1, 3), nz(R, 1, 6)))), ('/', 1, ('sqrt', ('-', R.choice([1, 4, 9]), pw(2)))), ('/', 1, ('+', 1, ('sqrt', 'x')))])
        else: t = ('+', poly(*[R.randint(-6, 6) for _ in range(3)], nz(R, -5, 5)), R.choice([('/', nz(R, -5, 5), pw(R.randint(1, 3))), mul(nz(R, -4, 4), ('sqrt', 'x'))]))
        return (t,)
    @staticmethod
    def ask(p): return cas('integrate(%s)' % ty(p[0])) if ok_tree(p[0]) and has_x(p[0]) else None
    @staticmethod
    def judge(p, a):
        g = S(text_of(a)).subs(NS['C'], 0)
        if g.free_symbols - {x}: raise Unsure('letters')
        same_curve(lambda v: real_at(p[0], v), sp.diff(g, x), 'a wrong integral', 'the answer differentiated by SymPy is not what was integrated', sp.Integral(sy(p[0]), x))

def poles(t, lo, hi):
    """where in [lo, hi] a bottom, a tan or a ln has no value"""
    bots, todo = [], [t]
    while todo:
        q = todo.pop()
        if not isinstance(q, tuple) or q[0] == 'q': continue
        todo += [c for c in q[1:]]
        if q[0] == '/': bots.append(q[2])
        if q[0] == '^' and (isinstance(q[2], int) and q[2] < 0 or isinstance(q[2], tuple)): bots.append(q[1])
        if q[0] in ('ln', 'sqrt'): bots.append(q[1])
        if q[0] in ('tan', 'sec'): bots.append(('cos', q[1]))
        if q[0] in ('cot', 'cosec'): bots.append(('sin', q[1]))
    return [r for b in bots if has_x(b) for r in roots_in(b, lo, hi, n=2000)]
def rational(t): return isinstance(t, (int, str)) or t[0] in '+-*/' and rational(t[1]) and rational(t[2]) or t[0] == 'q' or t[0] == '^' and isinstance(t[2], int) and rational(t[1])
@kind('definite', 'Integrate between limits')
class Definite:
    @staticmethod
    def make(R):
        lo = R.choice([0, 0, 1, 1, 2, -1, -2])
        return Integral.make(R) + (lo, lo + R.randint(1, 4))
    @staticmethod
    def ask(p):
        if not ok_tree(p[0]) or not has_x(p[0]) or p[1] >= p[2]: return None
        return cas('integrate(%s,%s,%s)' % (ty(p[0]), ty(p[1]), ty(p[2])))
    @staticmethod
    def judge(p, a):
        t, lo, hi = p
        bad = poles(t, lo, hi)
        if a['shown'] != 'Diverges': got = num(text_of(a))
        if bad:
            if not rational(t): raise Unsure('no value at a place in the range')
            top, bot = sp.fraction(sp.cancel(sy(t)))
            if not [r for r in sp.real_roots(sp.Poly(bot, x)) if lo <= r <= hi] if bot.has(x) else True: raise Unsure('it cancels')
            if a['shown'] == 'Diverges': return
            raise Wrong('a number for an integral that has none', 'no value: the curve has an asymptote in the range', 'SymPy: the bottom is 0 at x = ' + mp.nstr(bad[0], 6))
        if any(real_at(t, lo + (hi - lo) * mp.mpf(k) / 40) is None for k in range(41)): raise Unsure('not real all the way')
        w, err = mp.quad(lambda v: at(t, v), mp.linspace(lo, hi, 9), error=True)
        if err > 1e-10 * (1 + abs(w)): raise Unsure('mpmath is not sure of the integral')
        if a['shown'] == 'Diverges': raise Wrong('says it diverges', mp.nstr(w, 12), 'mpmath.quad')
        if not near(got, w, 1e-8): raise Wrong('a wrong value', mp.nstr(w, 12), 'mpmath.quad')

@kind('poles', 'Integrals up to and over an asymptote')
class Poles:
    """k/(ax+b)^n and something added, multiplied out or not: over the asymptote it diverges, beside it it has a value; k/sqrt(ax+b) has one
    up to the asymptote too"""
    @staticmethod
    def make(R):
        a, r, n = R.choice([1, 1, 2, 3]), R.randint(-3, 3), R.choice([1, 1, 2, 3, ('q', 1, 2)])
        lo = R.randint(-3, 3)
        return (nz(R, -5, 5), a, -a * r + (R.randint(0, 1) if a > 1 else 0), n, R.choice([0, 0, 1, 'x', 1000000, ('sqrt', 7)]), R.random() < 0.4, lo, lo + R.randint(1, 4))
    @staticmethod
    def tree(p):
        k, a, b, n, more, out, lo, hi = p
        bot = lin(a, b) if n == 1 else ('^', lin(a, b), n)
        if out and n in (2, 3): bot = poly(a * a, 2 * a * b, b * b) if n == 2 else poly(a ** 3, 3 * a * a * b, 3 * a * b * b, b ** 3)
        return add(('/', k, bot), more)
    @staticmethod
    def ask(p):
        if not all(isinstance(i, int) for i in p[:3] + p[6:]) or p[1] < 1 or p[0] == 0 or p[3] not in (1, 2, 3, ('q', 1, 2)) or p[6] >= p[7]: return None
        t = Poles.tree(p)
        return cas('integrate(%s,%s,%s)' % (ty(t), ty(p[6]), ty(p[7]))) if ok_tree(t) else None
    @staticmethod
    def judge(p, a):
        k, a_, b, n, more, out, lo, hi = p
        r, half = sp.Rational(-b, a_), n == ('q', 1, 2)
        if half and r > lo: raise Unsure('not real all the way')
        if not half and lo <= r <= hi:
            if a['shown'] == 'Diverges':
                at_ = re.search(r'at (?:x|\x90)=(.*)', a['notes'].replace('\x90', 'x').replace('\x87', '-').replace('\x99', '-'))
                if at_ and re.fullmatch(r'-?[\d/]+', at_[1].strip()) and sp.Rational(at_[1].strip()) != r: raise Wrong('the asymptote somewhere else', r, 'the bottom is 0 there')
                return
            text_of(a)                                                      # (an error: it can't)
            raise Wrong('a number for an integral that has none', 'it diverges at x = %s' % r, '1/(x-a)^n with n of 1 or more')
        if a['shown'] == 'Diverges': raise Wrong('says it diverges', 'it has a value', 'no asymptote in the range that is too steep')
        F = sp.integrate(sy(Poles.tree(p)), x)
        w = num(sp.limit(F, x, hi, '-') - sp.limit(F, x, lo, '+'))
        if abs(mp.im(w)) > 1e-12: w = mp.mpmathify(sp.N(sp.integrate(sy(Poles.tree(p)), (x, lo, hi)), 25))
        if not near(num(text_of(a)), mp.re(w), 1e-8): raise Wrong('a wrong value', mp.nstr(mp.re(w), 12), 'SymPy')

@kind('area', 'Area under a curve (form)')
class Area:
    @staticmethod
    def make(R):
        t = R.choice([poly(R.choice([1, 1, -1, 2]), R.randint(-5, 5), R.randint(-6, 6)), poly(1, R.randint(-4, 4), R.randint(-5, 5), 0), ('exp', mul(nz(R, -2, 2), 'x')), ('sqrt', lin(1, R.randint(2, 6)))])
        lo = R.randint(-2, 2)
        return (t, lo, lo + R.randint(1, 4))
    @staticmethod
    def ask(p): return dict(way='form', n=2, f={0: ty(p[0]), 3: ty(p[1]), 4: ty(p[2])}) if ok_tree(p[0]) and has_x(p[0]) and p[1] < p[2] else None
    @staticmethod
    def judge(p, a):
        t, lo, hi = p
        if poles(t, lo, hi): raise Unsure('no value at a place in the range')
        cut = [lo] + [r for r in roots_in(t, lo, hi) if lo < r < hi] + [hi]
        w = sum(abs(mp.quad(lambda v: at(t, v), [u, v])) for u, v in zip(cut, cut[1:]))
        got = answers(a, r'(\(\w\) )?(Total )?[Aa]rea')
        if not any(shown_near(s, w, v) for s, v in got): raise Wrong('a wrong area', mp.nstr(w, 12), 'mpmath.quad, each piece above and below the axis by itself')

@kind('tangent', 'Tangent and normal (form)')
class Tangent:
    make = staticmethod(lambda R: (R.choice([poly(1, R.randint(-5, 5), R.randint(-5, 5), nz(R, -5, 5)), smooth(R, 1), easy(R)]), R.randint(-3, 4)))
    @staticmethod
    def ask(p): return dict(way='form', n=1, f={0: ty(p[0]), 1: ty(p[1])}, rad=True) if ok_tree(p[0]) and has_x(p[0]) else None
    @staticmethod
    def judge(p, a):
        t, c = p
        if real_at(t, c) is None: raise Unsure('no value there')
        try: m = mp.diff(lambda v: at(t, v), c)
        except (Domain, Branch): raise Unsure('at the edge')
        if a['err']: raise Cant(a['err'])
        after = [n.strip() + s.strip() for n, s, v in a['ans']]                 # (the row after "Point": "(c) Tangent: y=..", or "y=" alone if it is long)
        after = after[[i for i, q in enumerate(after) if q.startswith('Point')][0] + 1:] if any(q.startswith('Point') for q in after) else []
        m_ = re.fullmatch(r'(?:\(\w\) )?(?:Tangent:)? *y=(.*)', after[0]) if after else None
        if not m_: raise Unsure('no tangent shown')
        line, y0 = read(m_[1]), at(t, c)
        for v in (c, c + 1):
            g, w = num(line.subs(x, v)), y0 + m * (v - c)
            if not near(g, w, 1e-7): raise Wrong('a wrong tangent', 'y = %s(x - %s) + %s' % (mp.nstr(m, 9), c, mp.nstr(y0, 9)), 'the gradient and the point by mpmath')

@kind('statpts', 'Stationary points')
class Stat:
    @staticmethod
    def make(R):
        k = R.random()
        if k < 0.5: return (poly(nz(R, -3, 3), R.randint(-6, 6), R.randint(-12, 12), R.randint(-9, 9)),)
        if k < 0.7: return (('+', mul(nz(R, -4, 4), 'x'), ('/', nz(R, 1, 16), pw(R.randint(1, 2)))),)
        if k < 0.85: return (('*', R.choice(['x', pw(2), lin(1, nz(R, -4, 4))]), ('exp', mul(nz(R, -3, 3), 'x'))),)
        return (R.choice([('/', ('ln', 'x'), 'x'), ('*', pw(R.randint(1, 3)), ('ln', 'x')), ('/', mul(nz(R, 1, 5), 'x'), poly(1, 0, R.randint(1, 9))), poly(1, 0, R.randint(-9, 9), 0, R.randint(-5, 5))]),)
    @staticmethod
    def ask(p): return cas('statpts(%s)' % ty(p[0])) if ok_tree(p[0]) and has_x(p[0]) else None
    @staticmethod
    def judge(p, a):
        t = p[0]
        if a['text'] is None and re.search('[Nn]o [Ss]tationary|No Solution|No Real', a['shown']): pts = []
        else: pts = [[num(c) for c in parts(q)] for q in parts(text_of(a))]
        d = sp.diff(sy(t), x)
        top = sp.numer(sp.together(d))
        try: want = [r for r in map(num, sp.real_roots(sp.Poly(top, x))) if real_at(t, r) is not None] if top.is_polynomial(x) else None
        except Exception: want = None
        if want is None:
            f = sp.lambdify(x, d, 'mpmath'); want = []
            grid = [mp.mpf(k) / 16 + mp.mpf(1) / 977 for k in range(-160, 161)]
            for u, v in zip(grid, grid[1:]):
                if real_at(t, u) is None or real_at(t, v) is None: continue
                if f(u) * f(v) < 0: want.append(mp.findroot(f, (u, v), solver='anderson'))
            if real_at(t, 0) is not None and real_at(t, 1e-9) is not None and abs(f(mp.mpf(0))) == 0 and not any(abs(w) < 1e-6 for w in want): want.append(mp.mpf(0))
        want = [w for i, w in enumerate(want) if not any(near(w, o, 1e-9) for o in want[:i])]
        nice = ', '.join('(%s, %s)' % (mp.nstr(w, 8), mp.nstr(at(t, w), 8)) for w in want) or 'none'
        for px, py in pts:
            if abs(num(d.subs(x, sp.Float(str(px), 30)))) > 1e-6: raise Wrong('a point that is not stationary', nice, 'dy/dx by SymPy is not 0 there')
            if not near(py, at(t, px), 1e-7): raise Wrong('a wrong y at a stationary point', nice, 'x put into the curve')
            k = {'max': -1, 'min': 1}.get((re.findall('max|min', a['shown']) + [None] * 9)[pts.index([px, py])])
            c = mp.diff(lambda v: at(t, v), px, 2)
            if k and len(re.findall('max|min|[Ii]nfl', a['shown'])) == len(pts) and not re.search('[Ii]nfl', a['shown']) and abs(c) > 1e-6 and (c > 0) != (k > 0): raise Wrong('max and min the wrong way round', nice, "the second derivative's sign")
        if [w for w in want if not any(near(q[0], w, 1e-6) for q in pts)]: raise Wrong('a stationary point is missing', nice, 'dy/dx = 0 by SymPy')

@kind('implicit', 'Implicit differentiation')
class Implicit:
    @staticmethod
    def make(R): return (nz(R, -4, 4), nz(R, -5, 5), nz(R, -4, 4), R.choice(['Y^(2)', 'Y^(3)', 'Y^(2)', 'e^(Y)', 'sin(Y)']), R.choice([1, 1, 2]), R.randint(1, 30))
    @staticmethod
    def ask(p):
        a, b, c, q, k, r = p
        if not a or not b or not c or k < 1: return None
        return cas('implicit(%s%sxY%s%s=%d)' % (ty(mul(a, pw(2))), term(b, first=False), term(c, first=False), q if k == 1 else 'x' + q, r))
    @staticmethod
    def judge(p, a):
        a_, b, c, q, k, r = p
        F = a_ * x ** 2 + b * x * Y + c * (x if k > 1 else 1) * {'Y^(2)': Y ** 2, 'Y^(3)': Y ** 3, 'e^(Y)': sp.exp(Y), 'sin(Y)': sp.sin(Y)}[q] - r
        want = sp.simplify(-sp.diff(F, x) / sp.diff(F, Y))
        two(S(text_of(a)), want, {x: 0, Y: 1}, 'a wrong dy/dx', '-(dF/dx)/(dF/dy) by SymPy')
def term(k, first=True): return ('' if first or k < 0 else '+') + ('-' if k < 0 and not first else '~' if k < 0 else '') + (str(abs(k)) if abs(k) != 1 else '')
def two(got, want, letters, fault, how, right=None):
    """two expressions in some letters, at 8 places"""
    if got.free_symbols - set(letters): raise Unsure('letters in %s' % got)
    good, bad = 0, 0
    for k in range(8):
        at_ = {s: sp.Rational(7 + 13 * k + 29 * i * (k + 1), 31) * (-1) ** (k * (i + 1)) for i, s in enumerate(letters)}
        try: g, w = num(got.subs(at_)), num(want.subs(at_))
        except Unsure: continue
        if abs(mp.im(w)) > 1e-12 or abs(mp.im(g)) > 1e-12: continue
        if near(g, w, 1e-9): good += 1
        else: bad += 1
    if bad > 1: raise Wrong(fault, right or want, how)
    if bad or good < 2: raise Unsure('too few places to compare')

@kind('parametric', 'Parametric differentiation')
class Param:
    F = {'T^(2)': 'T**2', '2T': '2*T', 'T^(3)-3T': 'T**3-3*T', 'sin(T)': 'sin(T)', 'cos(T)': 'cos(T)', 'sin(2T)': 'sin(2*T)', 'e^(T)': 'exp(T)', 'e^(2T)': 'exp(2*T)', 'ln(T)': 'log(T)', '((1)/(T))': '1/T', 'T+((1)/(T))': 'T+1/T', 'Te^(T)': 'T*exp(T)', 'cos(2T)': 'cos(2*T)', 'tan(T)': 'tan(T)', 'sec(T)': '1/cos(T)'}
    make = staticmethod(lambda R: (R.randint(1, 5), *R.sample(sorted(Param.F), 2), R.randint(1, 5), R.randint(-5, 5)))
    @staticmethod
    def ask(p):
        if p[0] < 1 or p[3] < 1: return None
        return cas('paramdiff(%s,%s)' % (('%d(%s)' % (p[0], p[1]) if p[0] > 1 else p[1]), ('%d(%s)' % (p[3], p[2]) if p[3] > 1 else p[2]) + ('%+d' % p[4] if p[4] else '')))
    @staticmethod
    def judge(p, a):
        T = sp.Symbol('T'); u, v = (sp.sympify(Param.F[k], locals={'T': T}) for k in p[1:3])
        two(S(text_of(a)), p[3] * sp.diff(v, T) / (p[0] * sp.diff(u, T)), {T: 0}, 'a wrong dy/dx', '(dy/dt)/(dx/dt) by SymPy')

@kind('limit', 'Limits')
class Limit:
    @staticmethod
    def make(R):
        a, b = R.randint(1, 6), R.randint(1, 6)
        return R.choice([(('/', ('sin', mul(a, 'x')), mul(b, 'x')), 0), (('/', ('-', 1, ('cos', mul(a, 'x'))), pw(2)), 0), (('/', ('-', ('exp', mul(a, 'x')), 1), mul(b, 'x')), 0), (('/', ('ln', ('+', 1, mul(a, 'x'))), mul(b, 'x')), 0),
                         (('/', poly(1, a - b, -a * b), lin(1, a)), -a), (('/', ('tan', mul(a, 'x')), ('sin', mul(b, 'x'))), 0), (('/', ('-', ('sqrt', lin(a, b * b)), b), 'x'), 0), (('/', ('*', 'x', ('sin', mul(a, 'x'))), ('-', 1, ('cos', mul(b, 'x')))), 0),
                         (('/', ('-', ('exp', 'x'), ('+', 1, 'x')), mul(a, pw(2))), 0), (('/', ('-', ('sin', mul(a, 'x')), mul(a, 'x')), pw(3)), 0)])
    @staticmethod
    def ask(p): return cas('limit(%s,%s)' % (ty(p[0]), ty(p[1]))) if ok_tree(p[0]) and has_x(p[0]) else None
    @staticmethod
    def judge(p, a):
        t, c = p
        got = num(text_of(a))
        near_ = [real_at(t, c + s * mp.mpf(10) ** -k) for k in (6, 7) for s in (1, -1)]
        if None in near_ or max(near_) - min(near_) > 1e-4 * (1 + abs(near_[0])): raise Unsure('no clear limit')
        w = num(sp.limit(sy(t), x, c))
        if not near(w, near_[2], 1e-4): raise Unsure('SymPy and mpmath disagree')
        if not near(got, w, 1e-9): raise Wrong('a wrong limit', w, 'SymPy, and the values 0.000001 either side')

@kind('maclaurin', 'Maclaurin series')
class Mac:
    @staticmethod
    def make(R):
        u = mul(nz(R, -4, 4), 'x')
        f = R.choice([('exp', u), ('sin', u), ('cos', u), ('ln', ('+', 1, u)), ('^', ('+', 1, u), R.choice([-1, -2, ('q', 1, 2), ('q', -1, 2), ('q', 1, 3)]))])
        g = R.choice([None, None, ('exp', 'x'), ('sin', 'x'), ('cos', mul(2, 'x')), lin(1, nz(R, -3, 3))])
        return (f if g is None else ('*', f, g), R.randint(2, 5))
    @staticmethod
    def ask(p): return cas('seriesx(%s,%d)' % (ty(p[0]), p[1])) if ok_tree(p[0]) and has_x(p[0]) and p[1] > 0 else None
    @staticmethod
    def judge(p, a):
        t, n = p
        if real_at(t, 0) is None: raise Unsure('no value at 0')
        w = mp.taylor(lambda v: at(t, v), 0, n)
        g = text_of(a); g = S(parts(g)[0] if g[0] == '[' else g)
        if not g.is_polynomial(x): raise Unsure('no polynomial')
        g = sp.Poly(g, x)
        right = ' '.join('%+sx^%d' % (mp.nstr(c, 8), i) for i, c in enumerate(w) if abs(c) > 1e-12)
        for i, c in enumerate(w):
            if not near(num(g.coeff_monomial(x ** i)), c, 1e-8): raise Wrong('a wrong term', right, "mpmath's Taylor series, the term in x^%d" % i)

# ---- algebra
@kind('polynomial', 'Quadratics, cubics, quartics = 0')
class PolyEq:
    @staticmethod
    def make(R):
        k = R.random()
        if k < 0.3: c = (R.choice([1, 1, 2, 3, 4, 5, -1]), R.randint(-12, 12), R.randint(-15, 15))
        elif k < 0.8:
            r = [R.randint(-6, 6) for _ in range(R.choice([2, 3, 3, 4]))]; c = (R.choice([1, 1, 2, 3]),)
            for i, q in enumerate(r): d = R.choice([1, 1, 1, 2, 3]) if i == 0 else 1; c = tuple(d * u - q * v for u, v in zip(c + (0,), (0,) + c))
        else: c = (R.randint(1, 3), R.randint(-6, 6), R.randint(-9, 9), R.randint(-9, 9))
        return (c, R.choice([0, 0, R.randint(-9, 9)]))
    @staticmethod
    def ask(p): return cas('solve(%s=%s)' % (ty(poly(*p[0][:-1], p[0][-1] + p[1])), ty(p[1]))) if has_x(poly(*p[0])) else None
    @staticmethod
    def judge(p, a):
        want = list(dict.fromkeys(sp.real_roots(sp.Poly(p[0], x))))
        ours = root_list(a)
        roots_judge(poly(*p[0]), ours, [num(w) for w in want], how='every real root by SymPy (real_roots)')

@kind('equation', 'Equations with fractions, roots, powers, logs')
class Equation:
    @staticmethod
    def make(R):
        k = R.choice(['frac', 'frac', 'root', 'exp', 'exp', 'log', 'log', 'abs', 'abs', 'hidden', 'pow', 'more', 'more', 'more'])
        l = lambda: lin(nz(R, -4, 5), nz(R, -9, 9))
        L, Rr = l(), R.randint(-9, 9)
        if k == 'frac': return (R.choice([('+', ('/', nz(R, 1, 9), l()), ('/', nz(R, 1, 9), l())), ('/', l(), l()), ('+', 'x', ('/', nz(R, -9, 9), 'x')), ('/', nz(R, 1, 9), l())]), R.choice([Rr, l()]))
        if k == 'root': return R.choice([(('sqrt', L), R.randint(0, 9)), (('sqrt', L), l()), (('+', ('sqrt', lin(1, R.randint(1, 9))), ('sqrt', 'x')), R.randint(2, 9)), (('-', 'x', mul(R.randint(1, 5), ('sqrt', 'x'))), R.randint(-6, 6))])
        if k == 'exp': return R.choice([(('exp', L), R.randint(1, 20)), (('^', R.randint(2, 7), l()), R.randint(2, 90)), (('^', R.randint(2, 5), lin(1, R.randint(-3, 3))), ('^', R.randint(2, 7), lin(R.randint(1, 2), R.randint(-3, 3)))), (mul(R.randint(2, 9), ('exp', mul(nz(R, -3, 3), 'x'))), R.randint(1, 30))])
        if k == 'log': return R.choice([(('ln', L), R.randint(-2, 4)), (('+', ('ln', 'x'), ('ln', lin(1, nz(R, -6, 6)))), R.choice([('ln', R.randint(2, 20)), R.randint(0, 3)])), (('-', ('ln', l()), ('ln', 'x')), ('ln', R.randint(2, 9))), (mul(2, ('ln', 'x')), ('ln', l())), (('ln', l()), ('ln', l()))])
        if k == 'abs': return R.choice([(('abs', L), R.randint(0, 9)), (('abs', L), l()), (('abs', L), ('abs', l())), (('abs', poly(1, R.randint(-5, 5), R.randint(-6, 6))), R.randint(1, 9)), (('+', ('abs', L), 'x'), R.randint(-5, 12))])
        if k == 'hidden': return R.choice([(('+', ('+', ('exp', mul(2, 'x')), mul(nz(R, -9, 9), ('exp', 'x'))), R.randint(-9, 12)), 0), (('+', poly(1, 0, nz(R, -13, 13), 0, 0), R.randint(-36, 36)), 0), (('+', ('exp', 'x'), mul(nz(R, -9, 9), ('exp', mul(-1, 'x')))), R.randint(-5, 9)), (('+', 'x', mul(nz(R, -7, 7), ('sqrt', 'x'))), R.randint(-9, 12))])
        if k == 'more':
            n, m = R.randint(2, 6), nz(R, -6, 6)
            return R.choice([(('+', ('sinh', 'x'), mul(m, ('cosh', 'x'))), R.randint(-4, 6)), (('+', ('^', ('cosh', 'x'), 2), mul(m, ('sinh', 'x'))), R.randint(-3, 8)), (('tanh', mul(R.randint(1, 3), 'x')), ('q', R.randint(-3, 3), 4)), (('^', n, mul(2, 'x')), ('+', mul(m, ('^', n, 'x')), R.randint(-9, 20))),
                             (('+', ('/', nz(R, 1, 6), lin(1, m)), ('/', nz(R, -6, 6), lin(1, nz(R, -6, 6)))), nz(R, -3, 3)), (('-', ('sqrt', lin(n, R.randint(1, 9))), ('sqrt', lin(1, R.randint(-3, 5)))), R.randint(0, 3)), (('*', 'x', ('exp', 'x')), mul(n, ('exp', 'x'))), (('*', pw(2), ('ln', 'x')), mul(n, ('ln', 'x'))),
                             (('^', ('ln', 'x'), 2), ('+', mul(m, ('ln', 'x')), R.randint(-6, 6))), (('^', lin(1, m), 2), ('^', lin(n, 1), 2)), (('/', 'x', lin(1, m)), ('/', n, 'x')), (('abs', ('-', ('abs', lin(1, m)), n)), R.randint(1, 5)), (('+', ('abs', lin(1, m)), ('abs', lin(1, n))), R.randint(1, 15)), (('ln', poly(1, m, n)), R.randint(0, 2)), (('exp', ('/', 1, lin(1, m))), n)])
        return R.choice([(('^', L, R.choice([2, 3, 4])), R.randint(1, 64)), (('^', 'x', ('q', R.choice([2, 3, -1, -2]), R.choice([2, 3]))), R.randint(1, 16)), (('^', L, ('q', 3, 2)), R.randint(1, 27))])
    @staticmethod
    def ask(p):
        l, r = p
        return cas('solve(%s=%s)' % (ty(l), ty(r))) if ok_tree(l, r) and has_x(('-', l, r)) else None
    @staticmethod
    def judge(p, a):
        t = ('-', *p)
        if re.search('All Real|Identity|Infinitely|every', a['shown']):
            vs = [q for q in (real_at(t, v) for v in SPOTS) if q is not None]
            if any(abs(q) > 1e-12 for q in vs): raise Wrong('says every x does it', 'not every x', 'values put in')
            return
        ours = root_list(a)
        want = roots_in(t, -80, 80)
        roots_judge(t, ours, want)

@kind('simultaneous', 'Simultaneous equations')
class Simult:
    @staticmethod
    def make(R):
        k = R.choice(['two', 'two', 'three', 'curve', 'curve', 'curve'])
        if k == 'two': return (k, *[(nz(R, -9, 9), nz(R, -9, 9), R.randint(-20, 20)) for _ in range(2)])
        if k == 'three': return (k, *[(nz(R, -5, 5), R.randint(-5, 5), nz(R, -5, 5), R.randint(-15, 15)) for _ in range(3)])
        return (k, R.choice(['circle', 'para', 'xy', 'mix']), (nz(R, -4, 4), R.randint(-9, 9)), (R.randint(1, 60), R.randint(-6, 6)))
    @staticmethod
    def lines(p):
        """[(left as typed, right as typed, left - right)]"""
        if p[0] != 'curve':
            for r in p[1:]:
                if not any(r[:-1]): return None
            out, names = [], ('x', 'Y', 'Z')
            for r in p[1:]:
                s = ''
                for c, n in zip(r, names):
                    if c: s += term(c, not s) + n
                out.append(('%s=%s' % (s, ty(r[-1])), sum(c * q for c, q in zip(r, (x, Y, Z))) - r[-1]))
            return out
        _, f, (m, c), (r, b) = p
        if r < 1: return None
        q = {'circle': ('x^(2)+Y^(2)=%d' % r, x ** 2 + Y ** 2 - r), 'para': ('Y=x^(2)%s' % ('%+dx' % b if b else ''), Y - x ** 2 - b * x), 'xy': ('xY=%d' % r, x * Y - r), 'mix': ('x^(2)+xY+Y^(2)=%d' % r, x ** 2 + x * Y + Y ** 2 - r)}[f]
        return [q, ('Y=%s' % ty(lin(m, c) if m else c), Y - m * x - c)]
    @staticmethod
    def ask(p):
        l = Simult.lines(p)
        return cas('simult(%s)' % ','.join(q for q, _ in l)) if l else None
    @staticmethod
    def judge(p, a):
        es = [e for _, e in Simult.lines(p)]
        used = [s for s in (x, Y, Z) if any(e.has(s) for e in es)]
        if p[0] == 'curve':
            _, _, (m, c), _ = p
            q = sp.Poly(sp.expand(es[0].subs(Y, m * x + c)), x)
            if q.is_ground: raise Unsure('x is gone')
            want = [(r, m * r + c) for r in dict.fromkeys(sp.real_roots(q))]
        else:
            if len(used) < len(es): raise Unsure('a letter is missing')
            s = sp.linsolve(es, used)
            if s == sp.S.EmptySet: want = []
            else:
                want = list(s)
                if want[0] and any(e.free_symbols for e in want[0]):
                    if a['text'] is not None and 'nfinit' not in a['shown'] and not S(a['text'].replace('==', '-')).free_symbols: raise Wrong('one answer where there are endless ones', 'infinitely many', 'SymPy, linsolve')
                    return
        nice = '; '.join(', '.join('%s=%s' % (n, sp.nsimplify(v)) for n, v in zip(used, w)) for w in want) or 'none'
        if a['shown'] in NONE or 'nfinit' in a['shown']: ours = []
        else:
            t = text_of(a); ours = []
            for s in ([t] if not t.startswith('[[') else parts(t)):
                d = {}
                for q in parts(s): n, _, v = q.partition('=='); d[n.strip('() ')] = num(v)
                ours.append([d.get(str(n)) for n in used])
            if any(None in o for o in ours): raise Unsure('not every letter has a value')
        if 'nfinit' in a['shown']: raise Wrong('says endless solutions', nice, 'SymPy')
        W = [[num(v) for v in w] for w in want]
        eq = lambda o, w: all(near(i, j, 1e-7) for i, j in zip(o, w))
        for o in ours:
            if not any(eq(o, w) for w in W): raise Wrong('a solution that is none', nice, 'SymPy: put into the equations it does not fit')
        if any(not any(eq(o, w) for o in ours) for w in W): raise Wrong('a solution is missing', nice, 'SymPy')

def said_exact(ours, r):
    """whether the fraction r is in the answer"""
    env = dict(E=sp.E, pi=sp.pi, log=sp.log, Abs=sp.Abs, x=r, R=sp.Rational, __builtins__={})
    return any(bool(eval(re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'R(\1)', o), dict(env))) for o in ours)
def no_bottom(t, r):
    """whether a fraction in it, as typed, has the bottom 0 at r (SymPy has cancelled (4-x)/(4-x) before it is asked)"""
    return isinstance(t, tuple) and (t[0] == '/' and sy(t[2]).subs(x, r) == 0 or any(no_bottom(k, r) for k in t[1:]))
@kind('inequality', 'Inequalities')
class Ineq:
    @staticmethod
    def make(R):
        k = R.choice(['lin', 'quad', 'quad', 'quad', 'cubic', 'frac', 'frac', 'abs', 'abs'])
        r = R.randint(-9, 9)
        l = lambda: lin(nz(R, -4, 5), nz(R, -9, 9))
        L = {'lin': l(), 'quad': poly(nz(R, -3, 3), R.randint(-9, 9), R.randint(-12, 12)), 'cubic': ('*', ('*', lin(1, R.randint(-5, 5)), lin(1, R.randint(-5, 5))), l()),
             'frac': ('/', R.choice([nz(R, 1, 9), l()]), l()), 'abs': ('abs', l())}[k]
        return (L, R.choice([0, r]) if k != 'cubic' else 0, R.choice(['<', '>', '<=', '>='])) if R.random() < 0.8 or k == 'cubic' else (L, l(), R.choice('<>'))
    @staticmethod
    def ask(p): return cas('solve(%s%s%s)' % (ty(p[0]), p[2], ty(p[1]))) if ok_tree(p[0], p[1]) and has_x(('-', p[0], p[1])) else None
    @staticmethod
    def judge(p, a):
        t, op = ('-', p[0], p[1]), p[2]
        holds = {'<': lambda v: v < 0, '>': lambda v: v > 0, '<=': lambda v: v <= 0, '>=': lambda v: v >= 0}[op]
        edge = sorted(set(roots_in(t, -200, 200, n=20000)) | set(poles(t, -200, 200)))
        if any(b - a_ < 1e-4 for a_, b in zip(edge, edge[1:])): raise Unsure('two ends close together')
        if a['shown'] == 'All Real Numbers': ours = ['True']
        elif a['shown'] in NONE: ours = []
        else: q = text_of(a); ours = parts(q) if q[0] == '[' else [q]
        env = dict(E=mp.e, pi=mp.pi, log=mp.log, Abs=abs, __builtins__={})
        def said(v):
            for o in ours:
                if '==' in o and 'x' not in o: raise Unsure('another form')
                e = re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'mpf(\1)', o)
                if eval(e, dict(env, x=v, mpf=mp.mpf)): return True
            return False
        right = '%s%s0 at: %s' % ('left - right', op, 'ends ' + ', '.join(mp.nstr(e, 9) for e in edge))
        ends = [mp.mpf(-220)] + edge + [mp.mpf(220)]
        for u, v in zip(ends, ends[1:]):
            for w in ((u + v) / 2, u + (v - u) * mp.mpf('0.001'), v - (v - u) * mp.mpf('0.001')):
                q = real_at(t, w)
                if q is None: raise Unsure('no value there')
                if said(w) != holds(q): raise Wrong('a wrong part of the line', right, 'x = %s put in: the inequality is %s, the answer says %s' % (mp.nstr(w, 8), bool(holds(q)), said(w)))
        for e in edge:
            r = sp.nsimplify(sp.Float(str(e), 25), rational=True, tolerance=1e-15)
            if r.q > 400: continue                                       # (an end that is no fraction: < or <= can't be told in decimals)
            q = None if no_bottom(t, r) else sy(t).subs(x, r)              # (exactly: 1/(1/9) is not a hair under 9)
            if q is not None and (not q.is_finite or not q.is_rational): q = None
            if said_exact(ours, r) != (q is not None and bool(holds(q))): raise Wrong('an end wrongly in or out', right, 'x = %s put in: %s' % (r, 'no value' if q is None else 'the inequality is %s' % bool(holds(q))))

@kind('waves', 'Inequalities that repeat: 3+2sin(pi x/6)>=5')
class Waves:
    """a+b fn(pi x/k)^n against c: the answer in decimals, two repeats from 0"""
    @staticmethod
    def make(R):
        a, b, n = R.randint(-6, 6), nz(R, -5, 5), R.choice([1, 1, 1, 2])
        return (a, b, R.choice(['sin', 'sin', 'cos', 'cos', 'tan', 'csc']), R.randint(1, 12), n, R.choice([a, a + b, a - b, a + b, R.randint(-9, 9)]), R.choice(['<', '>', '<=', '>=']))
    @staticmethod
    def ask(p):
        a, b, f, k, n, c, op = p
        if not b or k < 1 or n < 1: return None
        w = '%s(pi*x/%d)' % ('sin' if f == 'csc' else f, k)
        w = ('1/%s' % w if f == 'csc' and n == 1 else '1/%s^(%d)' % (w, n) if f == 'csc' else '%s^(%d)' % (w, n) if n > 1 else w)
        return cas('solve(%d%+d*%s%s%d)' % (a, b, w, op, c))
    @staticmethod
    def judge(p, a):
        A, b, f, k, n, c, op = p
        def val(v):
            """left - right; None: no value"""
            u = mp.pi * v / k
            if f == 'tan': return None if abs(mp.cos(u)) < 1e-25 else A - c + b * mp.tan(u) ** n
            s = mp.cos(u) if f == 'cos' else mp.sin(u)
            if f == 'csc': return None if abs(s) < 1e-25 else A - c + b / s ** n
            return A - c + b * s ** n
        def holds(v):
            q = val(v)
            if q is None: return False
            if abs(q) < 1e-20: q = 0
            return {'<': q < 0, '>': q > 0, '<=': q <= 0, '>=': q >= 0}[op]
        if a['shown'] == 'All Real Numbers': ours = ['True']
        elif a['shown'] in NONE: ours = []
        else: q = text_of(a); ours = parts(q) if q[0] == '[' else [q]
        env = dict(E=mp.e, pi=mp.pi, __builtins__={})
        def said(v): return any(eval(o, dict(env, x=v)) for o in ours)
        edge = [mp.mpf(m) for o in ours for m in re.findall(r'\d+\.?\d*', o)]
        turn = 4 * k
        for i in range(400):
            v = (i + mp.mpf('0.437')) * turn / 400
            if any(abs(v - e) < turn * 1e-4 for e in edge) or val(v) is None or abs(val(v)) < 1e-3: continue
            if said(v) != holds(v): raise Wrong('a wrong part of the line', 'x = %s: %s' % (mp.nstr(v, 8), holds(v)), 'values of the inequality at 400 places')
        for j in range(4 * 24 + 1):                                        # the turning points, zeros and poles, where five figures are all of it
            v = sp.Rational(j * k, 24)
            if sp.Rational(str(float('%.5g' % float(v)))) != v: continue
            if said(float(v)) != holds(mp.mpf(v.p) / v.q): raise Wrong('an end wrongly in or out', 'x = %s: %s' % (v, holds(mp.mpf(v.p) / v.q)), 'the inequality at x = %s' % v)

@kind('domains', 'Domain and range (form)')
class Domains:
    @staticmethod
    def make(R):
        far = lambda: R.choice([R.randint(-9, 9), R.randint(-9, 9), R.randint(-300, 300)])
        l = lambda: lin(R.choice([1, 1, 2, 3, -1, -2]), far())
        two = lambda: R.choice([('*', l(), l()), ('^', l(), 2), poly(1, 0, -R.randint(1, 30)), poly(1, 0, R.randint(1, 30))])
        k = R.choice(['inv', 'inv', 'inv2', 'inv2', 'root', 'root2', 'ln', 'ln2', 'quad', 'quad', 'cubic', 'quart', 'frac', 'exp', 'abs'])
        t = {'inv': lambda: ('/', nz(R, -5, 5), l()), 'inv2': lambda: ('/', nz(R, -5, 5), two()), 'root': lambda: ('sqrt', l()), 'root2': lambda: ('sqrt', two()), 'ln': lambda: ('ln', l()),
             'ln2': lambda: ('ln', two()), 'quad': lambda: ('+', mul(nz(R, -3, 3), ('^', l(), 2)), far()), 'cubic': lambda: poly(1, far(), R.randint(-9, 9), far()), 'quart': lambda: poly(1, 0, R.randint(-9, 9), 0, far()),
             'frac': lambda: ('/', l(), l()), 'exp': lambda: ('+', ('exp', mul(nz(R, -2, 2), 'x')), far()), 'abs': lambda: ('abs', l())}[k]()
        return (t,)
    @staticmethod
    def ask(p): return dict(way='form', n=38, f={0: ty(p[0])}, rad=True) if ok_tree(p[0]) and has_x(p[0]) else None
    @staticmethod
    def sets(s, name):
        """what "x<=~100 or x>=100", "1<x<=3", "x<>1, x<>1/3", "all real x" say of a number"""
        s = s.replace('~', '-').replace(name, 'x')
        if s.startswith('all real'): return []
        out = []
        for bit in re.split(' or ', s):
            m = re.split(r'(<>|<=|>=|=|<|>)', bit) if ',' not in bit else None
            if m is None: out.append([('x', '<>', b.split('<>')[1]) for b in bit.split(', ')]); continue
            out.append([tuple(m)] if len(m) == 3 else [(m[0], m[1], 'x'), ('x', m[3], m[4])])
        return out
    @staticmethod
    def numb(s):
        m = re.fullmatch(r'(-?)sqrt(\d+)', s)
        if m: return (-1 if m[1] else 1) * mp.sqrt(int(m[2]))
        m = re.fullmatch(r'(-?)(\d*)e', s)
        if m: return (-1 if m[1] else 1) * int(m[2] or 1) * mp.e
        s = s.replace('*10^', 'E')
        return mp.mpf(sp.Rational(s).p) / sp.Rational(s).q if '/' in s else mp.mpf(s)
    @classmethod
    def inside(k, sets, v, tol):
        """in, and whether v is too near an end to tell"""
        if not sets: return True, False
        got, edge = False, False
        for conds in sets:
            ok = True
            for l, op, r in conds:
                a, b = (v if q == 'x' else k.numb(q) for q in (l, r))
                if abs(a - b) <= tol * (1 + abs(a)): edge = True
                ok = ok and {'<': a < b, '>': a > b, '<=': a <= b, '>=': a >= b, '=': a == b, '<>': a != b}[op]
            got = got or ok
        return got, edge
    @classmethod
    def judge(k, p, a):
        t = p[0]
        if a['err']:
            if any(real_at(t, mp.mpf(v) / 7) is not None for v in range(-4000, 4000)): raise Cant(a['err'])
            return
        rows = {m[1]: m[2] for n, s, v in a['ans'] for m in [re.match(r'(?:\(\w\) )?(Domain|Range): (.*)', n + s)] if m}
        if 'Domain' not in rows: raise Unsure('no domain shown')
        if 'not found' in rows.get('Range', 'not found'): raise Cant('no range')
        dom, ran = k.sets(rows['Domain'], 'x'), k.sets(rows['Range'], 'f(x)')
        seen = [(v, y) for v in (mp.mpf(-10) ** 9, mp.mpf(10) ** 9) for y in [real_at(t, v)] if y is not None]
        ends = sorted({k.numb(c) for s in dom for l, op, r in s for c in (l, r) if c != 'x'})
        # (between two ends close together too: 2/((-2x-3)(3x+4)) from -1.5 to -4/3)
        for v in [mp.mpf(i) / 4 + mp.mpf(1) / 977 if i % 3 else mp.sign(i + 0.5) * mp.mpf(10) ** (abs(i) / mp.mpf(300)) for i in range(-1500, 1500)] \
                + [a + (b - a) * j / 101 for a, b in zip(ends, ends[1:]) for j in range(1, 101)]:
            y = real_at(t, v); said, edge = k.inside(dom, v, 1e-4)
            if not edge and said != (y is not None): raise Wrong('a wrong domain', 'x = %s: %s' % (mp.nstr(v, 8), 'no value' if y is None else 'f = %s' % mp.nstr(y, 8)), 'f at 3000 places')
            if y is None: continue
            seen.append((v, y))
            said, edge = k.inside(ran, y, 1e-4)
            if not edge and not said: raise Wrong('a value outside the range', 'f(%s) = %s' % (mp.nstr(v, 8), mp.nstr(y, 8)), 'f at 3000 places')
        if not seen: raise Unsure('no value at any place tried')
        e = sy(t)
        for c in [c for s in dom for l, op, r in s for c in (l, r) if c != 'x' and '.' not in c and 'E' not in c]:         # the ends of the domain, exactly
            w = e.subs(x, sp.sqrt(int(c[c.index('t') + 1:])) * (-1 if c[0] == '-' else 1) if 'sqrt' in c else sp.Rational(c))
            has = bool(sp.simplify(w).is_finite)
            if k.inside(dom, k.numb(c), 0)[0] != has: raise Wrong('an end of the domain wrongly in or out', 'f(%s) = %s' % (c, w), 'SymPy')
        for v in [k.numb(c) for s in ran for l, op, r in s for c in (l, r) if c != 'x']:       # every end of the range: f comes near it
            far = lambda u: abs((lambda y: mp.inf if y is None else y)(real_at(t, u)) - v)
            u, w = min(seen, key=lambda q: abs(q[1] - v)); lo, hi = max([u - 1] + [d for d in ends if u - 1 < d < u]), min([u + 1] + [d for d in ends if u < d < u + 1])
            for _ in range(60):
                m1, m2 = lo + (hi - lo) * mp.mpf('0.382'), lo + (hi - lo) * mp.mpf('0.618')
                lo, hi = (lo, m2) if far(m1) < far(m2) else (m1, hi)
            if min(abs(w - v), far(lo), far(hi)) > 2e-3 * (1 + abs(v)): raise Wrong('an end of the range that f never comes near', mp.nstr(v, 8), 'f at 3000 places, then the nearest of them made nearer')

def neg_tree(t):
    """minus a polynomial, term by term"""
    if isinstance(t, int): return -t
    if isinstance(t, tuple) and t[0] == '+': return ('+', neg_tree(t[1]), neg_tree(t[2]))
    return ('*', -t[1], t[2]) if isinstance(t, tuple) and t[0] == '*' and isinstance(t[1], int) else ('*', -1, t)
def abs_line(R, k):
    """a sum of |..| and lines"""
    t = ('abs', R.choice([lin(nz(R, -3, 3), R.randint(-6, 6))] * 3 + [poly(nz(R, -2, 2), R.randint(-4, 4), R.randint(-6, 6))]))
    for _ in range(k): t = (R.choice('+-'), t, R.choice([('abs', lin(nz(R, -3, 3), R.randint(-6, 6))), lin(nz(R, -3, 3), R.randint(-6, 6)), R.randint(1, 6)]))
    return t
def member(ours):
    """is this number in the answer (SymPy's, exactly at its ends)? ours: its parts, x<=1, 0<x<2, a root by itself, True"""
    env = dict(E=mp.e, pi=mp.pi, log=mp.log, Abs=abs, sqrt=mp.sqrt, __builtins__={})
    def said(r):
        v = mp.mpmathify(sp.N(r, 30))
        for o in ours:
            w = re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'mpf(\1)', o)
            m = re.fullmatch(r'x(<=|>=|==|<|>)(.*)', o)
            if not re.search('[<>=]', o): m = re.fullmatch('()(.*)', o)     # (a root by itself)
            if m and abs(mp.mpmathify(eval(re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'mpf(\1)', m[2]), dict(env, mpf=mp.mpf))) - v) < 1e-9 * (1 + abs(v)):
                if m[1] in ('', '<=', '>=', '=='): return True
                continue
            m = re.fullmatch(r'(.*?)(<=?)x(<=?)(.*)', o)
            if m:
                lo, hi = (mp.mpmathify(eval(re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'mpf(\1)', s), dict(env, mpf=mp.mpf))) for s in (m[1], m[4]))
                if abs(lo - v) < 1e-9 * (1 + abs(v)): 
                    if m[2] == '<=': return True
                elif abs(hi - v) < 1e-9 * (1 + abs(v)):
                    if m[3] == '<=': return True
                elif lo < v < hi: return True
                continue
            if re.search('[<>=]', o) and eval(w, dict(env, x=v, mpf=mp.mpf)): return True
            if o == 'True': return True
        return False
    return said
@kind('holes', 'Equations and inequalities where part of what was typed cancels')
class Holes:
    """x^2/x, 1/(x-2)-1/(x-2)+.., e^(ln x), sqrt(x)^2: what is left is simple, but where the part that is gone has no value there is no answer either"""
    @staticmethod
    def make(R):
        r = R.randint(-6, 6)
        l = lin(R.choice([1, 1, 1, 2, -1, 3]), -r)
        N = R.choice([l, lin(1, -r), lin(nz(R, -3, 3), R.randint(-6, 6)), ('*', lin(1, -r), lin(1, R.randint(-5, 5))), poly(1, R.randint(-5, 5), R.randint(-6, 6))])
        return (R.choice(['over', 'over', 'both', 'both', 'explog', 'root', 'logs', 'power', 'twice']), N, l, R.choice([0, 0, nz(R, -5, 5)]), nz(R, -6, 6), R.choice(['=', '=', '=', '<', '>', '<=', '>=']))
    @staticmethod
    def tree(p):
        w, N, l, c, k, op = p
        return {'over': lambda: (('/', ('*', N, l), l), c), 'both': lambda: (('+', N, ('/', k, l)), ('/', k, l)), 'explog': lambda: (('exp', ('ln', l)), c), 'root': lambda: (('^', ('sqrt', l), 2), c),
                'logs': lambda: (('+', ('ln', l), N), ('ln', l)), 'power': lambda: (('/', ('^', l, 3), l), c), 'twice': lambda: (('/', 1, ('/', 1, l)), c)}[w]()
    @staticmethod
    def ask(p):
        if p[0] not in ('over', 'both', 'explog', 'root', 'logs', 'power', 'twice') or not has_x(p[1]) or not has_x(p[2]) or not isinstance(p[3], int) or not isinstance(p[4], int) or p[4] == 0: return None
        a, b = Holes.tree(p)
        return cas('solve(%s%s%s)' % (ty(a), p[5], ty(b))) if ok_tree(a, b) and p[5] in ('=', '<', '>', '<=', '>=') else None
    @staticmethod
    def judge(p, a):
        w, N, l, c, k, op = p
        N, l = sp.expand(sy(N)), sp.expand(sy(l))
        g = sp.expand({'over': N - c, 'both': N, 'explog': l - c, 'root': l - c, 'logs': N, 'power': l ** 2 - c, 'twice': l - c}[w])
        there = {'explog': lambda v: v > 0, 'logs': lambda v: v > 0, 'root': lambda v: v >= 0}.get(w, lambda v: v != 0)
        holds = {'<': lambda v: v < 0, '>': lambda v: v > 0, '<=': lambda v: v <= 0, '>=': lambda v: v >= 0, '=': lambda v: v == 0}[op]
        E_ = sorted(set(sp.real_roots(sp.Poly(l, x))) | (set(sp.real_roots(sp.Poly(g, x))) if g.has(x) else set()), key=lambda r: sp.N(r, 30))
        every = a['shown'].startswith(('All Real', 'True for every'))            # ("where both sides have a value" is under it)
        if every: ours = ['True']
        elif a['shown'] in NONE: ours = []
        else: q = text_of(a); ours = parts(q) if q[0] == '[' else [q]
        said = member(ours)
        for r in E_ + [E_[0] - 1] + [(u + v) / 2 for u, v in zip(E_, E_[1:])] + [E_[-1] + 1]:
            has = bool(there(sp.simplify(l.subs(x, r)))); h = has and bool(holds(sp.simplify(g.subs(x, r))))
            if every and not has: continue
            if said(r) != h: raise Wrong('an answer where a side has no value' if not has else 'a value wrongly in or out', 'left - right is %s where %s has a value' % (g, w), 'x = %s put in: %s, the answer says %s' % (sp.N(r, 8), h, not h))

@kind('modulus', 'Equations and inequalities with |..|')
class Modulus:
    """the right side is often the inside itself, or minus it: true (or equal) for a whole stretch of x. Judged part by part: lines and
    quadratics between the places where an inside is 0, their roots by SymPy"""
    @staticmethod
    def make(R):
        op = R.choice(['=', '=', '<', '>', '<=', '>='])
        if R.random() < 0.5:
            f = R.choice([lin(nz(R, -5, 5), R.randint(-9, 9)), poly(nz(R, -2, 2), R.randint(-5, 5), R.randint(-6, 6))])
            return (('abs', f), op, R.choice([f, f, neg_tree(f), abs_line(R, 0), R.randint(0, 6)]))
        return (abs_line(R, R.randint(0, 2)), op, R.choice([0, R.randint(-3, 9), lin(nz(R, -3, 3), R.randint(-6, 6))]))
    @staticmethod
    def ask(p): return cas('solve(%s%s%s)' % (ty(p[0]), p[1], ty(p[2]))) if ok_tree(p[0], p[2]) and has_x(('-', p[0], p[2])) and p[1] in ('=', '<', '>', '<=', '>=') else None
    @staticmethod
    def judge(p, a):
        t, op = ('-', p[0], p[2]), p[1]
        ins = []
        def walk(u):
            if isinstance(u, tuple):
                if u[0] == 'abs': ins.append(sy(u[1]))
                for k in u[1:]: walk(k)
        walk(t); e = sy(t)
        cuts = set()
        def zeros(f):
            f = sp.expand(f)
            return set(sp.real_roots(sp.Poly(f, x))) if f.has(x) else set()
        for f in ins: cuts |= zeros(f)
        order = sorted(cuts, key=lambda r: sp.N(r, 30))
        mids = lambda E: [E[0] - 1] + [(u + v) / 2 for u, v in zip(E, E[1:])] + [E[-1] + 1] if E else [sp.Integer(0)]
        for m in mids(order):                                               # (each part's own formula, its roots)
            g = e.replace(lambda u: isinstance(u, sp.Abs), lambda u: u.args[0] if sp.N(u.args[0].subs(x, m), 30) >= 0 else -u.args[0])
            cuts |= {r for r in zeros(g) if abs(sp.N(e.subs(x, r), 30)) < 1e-20}
        E_ = sorted(cuts, key=lambda r: sp.N(r, 30))
        holds = {'<': lambda v: v < 0, '>': lambda v: v > 0, '<=': lambda v: v <= 0, '>=': lambda v: v >= 0, '=': lambda v: v == 0}[op]
        def value(r): v = sp.N(e.subs(x, r), 40); return 0 if abs(v) < 1e-25 else v
        if a['shown'].startswith(('All Real', 'True for every')): ours = ['True']
        elif a['shown'] in NONE: ours = []
        else: q = text_of(a); ours = parts(q) if q[0] == '[' else [q]
        said = member(ours)
        right = 'left - right %s 0; it changes at: %s' % (op, ', '.join(map(str, E_)) or 'nowhere')
        for r in E_ + mids(E_):
            h = bool(holds(value(r)))
            if said(r) != h: raise Wrong(('a stretch' if r not in cuts else 'a single value') + ' wrongly in or out', right, 'x = %s put in: %s, the answer says %s' % (sp.N(r, 8), h, not h))

@kind('trig', 'Trig equations in a range')
class Trig:
    @staticmethod
    def make(R):
        f = lambda: R.choice(['sin', 'cos', 'tan'])
        k = R.choice(['one', 'one', 'one', 'square', 'square', 'mixed', 'double', 'rform', 'recip', 'tansq', 'ident', 'hard', 'hard', 'hard'])
        b, c = R.choice([1, 1, 2, 2, 3]), R.choice([0, 0, 0, 30, -20, 45, 60, -75, 10])
        u = lin(b, c)
        if k == 'one':
            g = f(); a, r = R.randint(1, 5), R.randint(-5, 5)
            L, r = (mul(a, (g, u)), r)
        elif k == 'square': g = f(); L, r = ('+', mul(R.randint(1, 4), ('^', (g, 'x'), 2)), mul(nz(R, -5, 5), (g, 'x'))), R.randint(-3, 3)
        elif k == 'mixed': L, r = ('+', mul(R.randint(1, 6), ('^', ('sin', 'x'), 2)), mul(nz(R, -7, 7), ('cos', 'x'))), R.randint(-3, 5)
        elif k == 'double': L, r = R.choice([(('sin', mul(2, 'x')), mul(nz(R, -2, 2), (R.choice(['sin', 'cos', 'tan']), 'x'))), (('+', ('cos', mul(2, 'x')), mul(nz(R, -5, 5), (R.choice(['sin', 'cos']), 'x'))), R.randint(-3, 3))])
        elif k == 'rform': L, r = ('+', mul(R.randint(1, 8), ('sin', mul(b, 'x'))), mul(nz(R, -8, 8), ('cos', mul(b, 'x')))), R.randint(-5, 5)
        elif k == 'recip': L, r = R.choice([(mul(R.randint(1, 3), (R.choice(['sec', 'cosec', 'cot']), mul(b, 'x'))), nz(R, -5, 5)), (('+', mul(R.randint(1, 3), ('^', ('sec', 'x'), 2)), mul(nz(R, -5, 5), ('tan', 'x'))), R.randint(0, 5)), (('+', ('^', ('cosec', 'x'), 2), mul(nz(R, -4, 4), ('cot', 'x'))), R.randint(0, 5))])
        elif k == 'hard':
            n, m, q = R.randint(1, 5), nz(R, -5, 5), R.choice([10, 20, 30, 45, 60])
            L, r = R.choice([(('sin', ('+', 'x', q)), mul(n, ('cos', 'x'))), (('sin', ('+', 'x', q)), ('cos', ('-', 'x', R.choice([10, 30, 60])))), (('sin', mul(3, 'x')), ('sin', 'x')), (('cos', mul(3, 'x')), ('cos', 'x')), (('tan', mul(2, 'x')), mul(n, ('tan', 'x'))), (('cos', mul(2, 'x')), ('sin', 'x')),
                             (('*', ('sin', 'x'), ('cos', 'x')), ('q', nz(R, -2, 2), 4)), (('*', mul(n, ('sin', 'x')), ('tan', 'x')), m), (('+', ('sin', 'x'), ('sin', mul(2, 'x'))), 0), (('*', ('+', mul(2, ('sin', 'x')), R.choice([-1, 1])), ('+', ('tan', 'x'), m)), 0), (mul(n, ('sec', 'x')), ('+', ('tan', 'x'), m)), (('+', ('^', ('sec', 'x'), 2), mul(m, ('sec', 'x'))), R.randint(-6, 6)),
                             (('+', ('*', n, ('^', ('cos', 'x'), 2)), ('*', m, ('*', ('sin', 'x'), ('cos', 'x')))), 0), (('^', ('sin', u), 2), ('q', R.randint(1, 3), 4)), (('+', mul(n, ('sin', 'x')), mul(m, ('cosec', 'x'))), R.randint(-4, 4)), (('^', ('sin', 'x'), 3), mul(nz(R, -1, 1), ('sin', 'x'))), (('+', ('cot', 'x'), mul(m, ('tan', 'x'))), R.randint(-3, 3))])
        elif k == 'tansq': L, r = ('^', ('tan', mul(b, 'x')), 2), R.randint(0, 5)
        else: L, r = mul(R.randint(1, 5), ('sin', 'x')), mul(nz(R, -5, 5), ('cos', 'x'))
        return (L, r, *R.choice([(0, 360), (0, 360), (0, 180), (-180, 180), (-90, 90), (0, 90), (0, 720), (-360, 0), (90, 270)]))
    @staticmethod
    def ask(p): return cas('trigsolve(%s=%s,x,%s,%s)' % (ty(p[0]), ty(p[1]), ty(p[2]), ty(p[3])), deg=True) if ok_tree(p[0], p[1]) and has_x(('-', p[0], p[1])) and p[2] < p[3] else None
    @staticmethod
    def judge(p, a):
        t, turn = ('-', p[0], p[1]), mp.pi / 180
        if 'Infinit' in a['shown'] or 'All Real' in a['shown']: raise Unsure('every x')
        ours = root_list(a)
        roots_judge(t, ours, roots_in(t, p[2], p[3], turn), p[2], p[3], turn)

@kind('radians', 'Trig equations in radians')
class Rad:
    @staticmethod
    def make(R):
        t = Trig.make(R)
        def no_degrees(q):
            if isinstance(q, tuple) and q[0] == '+' and isinstance(q[2], int) and abs(q[2]) > 9: return q[1]
            return tuple(no_degrees(c) for c in q) if isinstance(q, tuple) else q
        return (no_degrees(t[0]), no_degrees(t[1]), R.choice([0, 0, -1]), R.choice([1, 2]))
    @staticmethod
    def ask(p):
        if not ok_tree(p[0], p[1]) or not has_x(('-', p[0], p[1])) or p[2] >= p[3]: return None
        n = lambda k: '0' if k == 0 else ('~' if k < 0 else '') + ('%dpi' % abs(k) if abs(k) > 1 else 'pi')
        return cas('trigsolve(%s=%s,x,%s,%s)' % (ty(p[0]), ty(p[1]), n(p[2]), n(p[3])))
    @staticmethod
    def judge(p, a):
        t = ('-', p[0], p[1])
        if 'Infinit' in a['shown'] or 'All Real' in a['shown']: raise Unsure('every x')
        ours = root_list(a)
        lo, hi = p[2] * mp.pi, p[3] * mp.pi
        roots_judge(t, ours, roots_in(t, lo, hi), lo, hi)

def exact_same(p_tree, e, fault, how, right):
    """a fraction of polynomials: exactly, at 7 fractions"""
    w, n = sy(p_tree), 0
    if e.free_symbols - {x}: raise Unsure('letters')
    for k in range(7):
        v = sp.Rational(10 * k + 3, 7)
        q, g = w.subs(x, v), e.subs(x, v)
        if not q.is_finite or not g.is_finite: continue
        if abs(num(q - g)) > 1e-15 * (1 + abs(num(q))): raise Wrong(fault, right() if callable(right) else right, how + ' at x = %s' % v)
        n += 1
    if n < 3: raise Unsure('too few places')
@kind('partfrac', 'Partial fractions')
class PartFrac:
    @staticmethod
    def make(R):
        b, c, d = R.sample([i for i in range(-7, 8) if i], 3)
        k = R.choice(['two', 'two', 'coef', 'three', 'again', 'again', 'quad', 'top'])
        one = lin(R.choice([1, 1, 2, 3]) if k in ('coef', 'again') else 1, b)
        bot = {'three': ('*', ('*', one, lin(1, c)), lin(1, d)), 'again': ('*', one, ('^', lin(1, c), 2)), 'quad': ('*', one, poly(1, 0, R.randint(1, 9)))}.get(k, ('*', one, lin(R.choice([1, 2, 5]) if k == 'coef' else 1, c)))
        top = poly(*[R.randint(-9, 9) for _ in range({'top': 4, 'two': 2, 'coef': 2}.get(k, 3) - 1)], nz(R, -9, 9))
        return (top, bot)
    @staticmethod
    def ask(p):
        if not ok_tree(('/', *p)) or not has_x(p[1]): return None
        return cas('partfrac(((%s)/(%s)))' % (ty(p[0]), ty(p[1])))
    @staticmethod
    def judge(p, a):
        t = ('/', *p); g = S(text_of(a))
        exact_same(t, g, 'not equal to the fraction', 'both worked out exactly', lambda: sp.apart(sy(t), x))
        w = sp.apart(sy(t), x)
        deg = lambda e: max((sp.degree(sp.denom(sp.together(q)), x) for q in sp.Add.make_args(sp.expand_mul(e))), default=0)
        if deg(g) > deg(w): raise Cant('not split all the way')

@kind('binomial', 'Binomial expansion')
class Binomial:
    @staticmethod
    def make(R):
        n = R.choice([(-1, 1), (-2, 1), (-3, 1), (1, 2), (-1, 2), (3, 2), (1, 3), (-1, 3), (2, 3), (1, 4), (4, 1), (5, 1), (7, 1), (9, 1)])
        a = {2: R.choice([1, 1, 4, 9, 16]), 3: R.choice([1, 1, 8, 27]), 4: R.choice([1, 16])}.get(n[1], R.choice([1, 1, 2, 3, 5]))
        return (a, nz(R, -6, 6), n, R.randint(2, 4))
    @staticmethod
    def ask(p):
        a, b, (n, d), k = p
        if a < 1 or not b or not n or d < 1 or k < 1: return None
        return cas('binomial((%s)^(%s),%d)' % (ty(('+', a, mul(b, 'x'))), ty(n) if d == 1 else ty(('q', n, d)), k))
    @staticmethod
    def judge(p, a):
        A, b, (n, d), k = p; r = mp.mpf(n) / d
        t = text_of(a); ps = parts(t) if t[0] == '[' else [t]
        g = S(ps[0])
        if not g.is_polynomial(x): raise Unsure('no polynomial')
        g = sp.Poly(g, x)
        w = [mp.binomial(r, i) * mp.mpf(A) ** (r - i) * mp.mpf(b) ** i for i in range(k + 1)]
        right = ' '.join('%sx^%d' % (mp.nstr(c, 8), i) for i, c in enumerate(w))
        for i, c in enumerate(w):
            if not near(num(g.coeff_monomial(x ** i)), c, 1e-9): raise Wrong('a wrong term', right, 'nCr a^(n-r) b^r by mpmath, the term in x^%d' % i)
        if len(ps) > 1 and (d > 1 or n < 0):
            m = re.fullmatch(r'Abs\(x\)<(.+)', ps[1])
            if m and not near(num(m[1]), mp.mpf(A) / abs(b), 1e-9): raise Wrong('a wrong range of x', '|x| < %d/%d' % (A, abs(b)), '|bx/a| < 1')

@kind('coefficient', 'One term of an expansion')
class Coef:
    make = staticmethod(lambda R: (nz(R, -6, 6), nz(R, -5, 5), R.randint(3, 12), R.randint(1, 8)))
    @staticmethod
    def ask(p): return cas('binterm((%s)^(%d),%d)' % (ty(('+', p[0], mul(p[1], 'x'))), p[2], p[3])) if p[0] and p[1] and 1 <= p[3] <= p[2] else None
    @staticmethod
    def judge(p, a):
        A, b, n, k = p; w = math.comb(n, k) * A ** (n - k) * b ** k
        g = S(text_of(a)); g = g.subs(x, 1)
        if num(g) != w: raise Wrong('a wrong term', '%d x^%d' % (w, k), 'nCr a^(n-r) b^r in whole numbers')

@kind('sums', 'Sums of series')
class Sums:
    @staticmethod
    def make(R):
        k = R.choice(['poly', 'poly', 'geo', 'tele'])
        c = {'poly': (R.randint(0, 3), R.randint(-4, 6), R.randint(-6, 6)), 'geo': (R.randint(1, 5), R.randint(2, 4), R.randint(0, 1)), 'tele': (1, R.randint(1, 3), 0)}[k]
        lo = R.choice([1, 1, 1, R.randint(2, 6)])
        return (k, c, lo, R.choice(['N', 'N', '2N', lo + R.randint(3, 20)]))
    @staticmethod
    def f(p, r):
        k, (a, b, c) = p[:2]
        return {'poly': lambda: a * r ** 2 + b * r + c, 'geo': lambda: a * sp.Rational(b) ** r, 'tele': lambda: 1 / (r * (r + b))}[k]()
    @staticmethod
    def ask(p):
        k, (a, b, c), lo, hi = p
        if lo < 1 or isinstance(hi, int) and hi < lo or k == 'poly' and not a and not b or k == 'geo' and (a < 1 or b < 2) or k == 'tele' and b < 1: return None
        t = {'poly': ty(poly(a, b, c)).replace('x', 'R'), 'geo': '%s%d^(R)' % ('%d*' % a if a > 1 else '', b), 'tele': '((1)/(R(R+%d)))' % b}[k]
        return cas('sumseries(%s,R,%d,%s)' % (t, lo, hi))
    @staticmethod
    def judge(p, a):
        g = S(text_of(a)); N = NS['N']
        for n in (6, 9, 14) if isinstance(p[3], str) else (0,):
            hi = {'N': n, '2N': 2 * n}.get(p[3], p[3])
            w = sum(Sums.f(p, sp.Integer(r)) for r in range(p[2], hi + 1))
            v = g.subs(N, n)
            if v.free_symbols: raise Unsure('letters')
            if not near(num(v), num(w), 1e-9): raise Wrong('a wrong sum', '%s for %s' % (w, hi), 'the terms added up one by one' + (', n = %d' % n if n else ''))

@kind('simplify', 'Simplify, expand, factorise')
class Simplify:
    @staticmethod
    def make(R):
        k = R.choice(['simplify', 'simplify', 'simplify', 'expand', 'factor', 'factor', 'together', 'compsq'])
        l = lambda: lin(R.randint(1, 4), nz(R, -7, 7))
        if k == 'expand': t = R.choice([('*', ('*', l(), l()), l()), ('^', l(), R.randint(2, 5)), ('-', ('^', l(), 2), ('*', l(), l()))])
        elif k == 'factor': c = [nz(R, -5, 5) for _ in range(4)]; t = R.choice([poly(abs(c[0]) * abs(c[2]), abs(c[0]) * c[3] + c[1] * abs(c[2]), c[1] * c[3]), poly(1, R.randint(-6, 6), R.randint(-9, 9), R.randint(-9, 9)), poly(R.randint(1, 9) ** 2, 0, -R.randint(1, 9) ** 2)])
        elif k == 'compsq': t = poly(nz(R, -4, 5), nz(R, -11, 11), R.randint(-9, 9))
        elif k == 'together': t = (R.choice('+-'), ('/', nz(R, 1, 9), l()), ('/', R.choice([nz(R, 1, 9), l()]), l()))
        else:
            u = mul(R.randint(1, 3), 'x')
            t = R.choice([('/', ('*', lin(1, 2), l()), ('*', lin(1, 2), l())), ('/', ('+', ('/', 1, 'x'), R.randint(1, 5)), l()), ('*', ('exp', u), ('exp', l())), ('+', ('^', ('sin', u), 2), ('^', ('cos', u), 2)), ('/', ('-', 1, ('^', ('cos', u), 2)), ('sin', u)),
                          ('+', ('ln', u), ('ln', pw(R.randint(2, 4)))), ('^', ('*', 4, pw(R.choice([2, 4, 6]))), ('q', 1, 2)), ('/', ('*', pw(5), pw(2)), pw(R.randint(1, 9))), ('/', poly(1, 0, -R.randint(1, 5) ** 2), l()), ('exp', ('*', R.randint(2, 4), ('ln', 'x'))), ('-', ('/', R.randint(1, 6), l()), ('/', 'x', l()))])
        return (k, t)
    @staticmethod
    def ask(p): return cas('%s(%s)' % (p[0], ty(p[1]))) if ok_tree(p[1]) and has_x(p[1]) else None
    @staticmethod
    def judge(p, a): same_curve(lambda v: real_at(p[1], v), S(text_of(a)), 'not equal to what was typed', 'both worked out by mpmath', sp.factor(sy(p[1])) if rational(p[1]) else sp.simplify(sy(p[1])))

@kind('inverse', 'Inverse functions')
class Inverse:
    @staticmethod
    def make(R):
        l = lambda: lin(nz(R, -4, 5), nz(R, -9, 9))
        return (R.choice([l(), ('/', l(), l()), ('/', nz(R, 1, 9), l()), ('+', ('exp', l()), R.randint(-5, 5)), ('ln', l()), ('sqrt', l()), ('^', l(), 3), ('+', ('/', nz(R, 1, 9), l()), R.randint(-5, 5)), mul(R.randint(2, 5), ('ln', l()))]),)
    @staticmethod
    def ask(p): return cas('inverse(%s)' % ty(p[0])) if ok_tree(p[0]) and has_x(p[0]) else None
    @staticmethod
    def judge(p, a):
        g, bad, good = text_of(a), 0, 0
        g = S(parts(g)[0] if g[0] == '[' else g)                        # (with where it holds)
        if g.free_symbols - {x}: raise Unsure('letters')
        for v in SPOTS + [mp.mpf(k) for k in (-23, -15, -11, 11, 15, 23)]:
            y = real_at(p[0], v)
            if y is None or abs(y) > 1e8: continue
            try: b = num(g.subs(x, sp.Float(str(y), 30)))
            except Unsure: continue
            if abs(mp.im(b)) > 1e-9: continue           # (an odd root of something negative)
            if near(b, v, 1e-6): good += 1
            else: bad += 1
        if bad > 1: raise Wrong('not the inverse', sp.solve(sy(p[0]) - Y, x), 'f(x) put into it does not give x back')
        if bad or good < 2: raise Unsure('too few places')

@kind('rform', 'R sin(x + a)')
class RForm:
    make = staticmethod(lambda R: (nz(R, -12, 12), nz(R, -12, 12), R.choice([1, 1, 2, 3]), R.randint(1, 4)))
    @staticmethod
    def ask(p): return cas('rform(%s,x,%d)' % (ty(('+', mul(p[0], ('sin', mul(p[2], 'x'))), mul(p[1], ('cos', mul(p[2], 'x'))))), p[3]), deg=True) if p[0] and p[1] and p[2] > 0 and 1 <= p[3] <= 4 else None
    @staticmethod
    def judge(p, a):
        g = S(text_of(a)); t = ('+', mul(p[0], ('sin', mul(p[2], 'x'))), mul(p[1], ('cos', mul(p[2], 'x'))))
        g = g.replace(lambda e: isinstance(e, (sp.sin, sp.cos)) and e.has(x), lambda e: e.func(e.args[0] * sp.pi / 180))
        for v in (0, 17, 101, 233):
            w, q = at(t, v, mp.pi / 180), num(g.subs(x, v))
            if not near(q, w, 1e-7): raise Wrong('not equal to what was typed', 'R = %s' % sp.sqrt(p[0] ** 2 + p[1] ** 2), 'x = %d put into both: %s and %s' % (v, mp.nstr(w, 9), mp.nstr(q, 9)))

# ---- differential equations
def residue(e, p_, how, near_=None, branch=False):
    """e is 0 wherever it is worked out. near_: only near that x (a square root has the other sign further away); branch: some places alone say nothing"""
    good = bad = 0
    for k in range(9):
        letters = {s: sp.Rational(5 + 7 * i + k, 9) for i, s in enumerate(sorted(e.free_symbols - {x, Y}, key=str))}
        letters.update({x: sp.Rational(3 + 5 * k, 17) if near_ is None else near_ + sp.Rational(k - 4, 400) + sp.Rational(1, 977), Y: sp.Rational(11 + 6 * k, 13)})
        try: v = num(e.subs(letters))
        except Unsure: continue
        if abs(mp.im(v)) > 1e-12: continue
        if abs(v) < 1e-9: good += 1
        else: bad += 1
    if branch and bad and near_ is None: raise Unsure('a root with two signs')
    if bad > 1: raise Wrong('does not fit the equation', p_, how)
    if bad or good < 2: raise Unsure('too few places')
@kind('separable', 'First-order differential equations')
class Sep:
    G = {'x': x, 'x^(2)': x ** 2, 'cos(x)': sp.cos(x), 'e^(x)': sp.exp(x), '((1)/(x))': 1 / x, '1': sp.Integer(1), 'e^(2x)': sp.exp(2 * x), '(2x+1)': 2 * x + 1}
    H = {'Y': Y, 'Y^(2)': Y ** 2, '((1)/(Y))': 1 / Y, 'sqrt(Y)': sp.sqrt(Y), 'e^(~Y)': sp.exp(-Y), '(Y+2)': Y + 2, '(Y-3)': Y - 3, '1': sp.Integer(1), '(1+Y^(2))': 1 + Y ** 2}
    LIN = {'': 0, '+x': x, '+e^(x)': sp.exp(x), '+3': 3, '-x^(2)': -x ** 2}
    @staticmethod
    def make(R): return (R.choice(['sep', 'sep', 'sep', 'lin']), nz(R, -4, 5), R.choice(sorted(Sep.G)), R.choice(sorted(Sep.H)), R.choice(sorted(Sep.LIN)[1:]), R.choice([(), (R.randint(0, 2), R.randint(1, 5))]))
    @staticmethod
    def parts(p):
        kind_, k, g, h, l, c = p
        if kind_ == 'lin': return '%sY%s' % (term(k), l), k * Y + Sep.LIN[l]
        s = ''.join(q for q in (g, h) if q != '1')
        return term(k) + s if s else ty(k), k * Sep.G[g] * Sep.H[h]
    @staticmethod
    def ask(p):
        if not p[1]: return None
        s, f = Sep.parts(p)
        if p[5] and p[0] == 'sep' and p[3] == 'sqrt(Y)' and p[5][-1] < 1: return None        # (Y = 0 there: more than one answer)
        if p[5] and (len(p[5]) != 2 or not sp.sympify(f).subs({x: p[5][0], Y: p[5][1]}).is_finite): return None
        return cas('dsolve(%s%s)' % (s, ''.join(',' + ty(v) for v in p[5])))
    @staticmethod
    def judge(p, a):
        f = Sep.parts(p)[1]
        t = text_of(a)
        if t.count('==') != 1: raise Unsure('another form')
        l, r = map(S, t.split('=='))
        if l == Y and not r.has(Y): e = sp.diff(r, x) - f.subs(Y, r)
        else: F = l - r; e = -sp.diff(F, x) / sp.diff(F, Y) - f
        free = (l - r).free_symbols - {x, Y}
        e = e.subs({s: s for s in free})
        residue(e, 'dy/dx = %s' % f, 'its answer differentiated by SymPy and put into the equation', p[5][0] if p[5] else None, p[3] == 'sqrt(Y)')
        if p[5]:
            if free: raise Unsure('a constant is left')
            v = num((l - r).subs({x: p[5][0], Y: p[5][1]}))
            if abs(v) > 1e-9: raise Wrong('misses the point given', 'through (%d, %d)' % p[5], 'the point put into its answer')
        elif not free: raise Wrong('no constant', 'a general solution has one', 'its answer has no letter for it')

@kind('second', 'Second-order differential equations')
class Second:
    F = {'0': sp.Integer(0), 'x': x, '4': sp.Integer(4), 'e^(3x)': sp.exp(3 * x), 'e^(~x)': sp.exp(-x), 'sin(2x)': sp.sin(2 * x), 'cos(x)': sp.cos(x), 'x^(2)+1': x ** 2 + 1, 'e^(x)': sp.exp(x), 'e^(2x)': sp.exp(2 * x)}
    @staticmethod
    def make(R):
        m, n = R.randint(-4, 4), R.randint(-4, 4)
        a, b, c = R.choice([(1, -m - n, m * n), (1, -m - n, m * n), (1, -2 * m, m * m + n * n), (1, 0, n * n), (1, -2 * m, m * m), (2, R.randint(-5, 5), R.randint(-3, 3))])
        return (a, b, c, R.choice(sorted(Second.F)), R.choice([(), (), (R.randint(-3, 3), R.randint(-3, 3))]))
    @staticmethod
    def ask(p): return cas('dsolve2(%s,%s,%s,%s%s)' % (*map(ty, p[:3]), p[3], ''.join(',' + ty(v) for v in p[4]))) if p[0] and (p[1] or p[2]) and len(p[4]) in (0, 2) else None
    @staticmethod
    def judge(p, a):
        t = text_of(a)
        if t.count('==') != 1: raise Unsure('another form')
        l, r = map(S, t.split('=='))
        if l != Y or r.has(Y): raise Unsure('another form')
        d = sp.diff(r, x)
        residue(p[0] * sp.diff(d, x) + p[1] * d + p[2] * r - Second.F[p[3]], "%sy'' + %sy' + %sy = %s" % (*p[:3], Second.F[p[3]]), 'its answer differentiated by SymPy and put into the equation')
        free = r.free_symbols - {x}
        if p[4]:
            if free: raise Unsure('a constant is left')
            if abs(num(r.subs(x, 0)) - p[4][0]) > 1e-9 or abs(num(d.subs(x, 0)) - p[4][1]) > 1e-9: raise Wrong('misses the values given', "y(0) = %d, y'(0) = %d" % p[4], 'x = 0 put into its answer')
        elif len(free) != 2: raise Wrong('not two constants', 'a general solution has two', 'its answer has %d' % len(free))

# ---- complex numbers, matrices, vectors
def gauss(R, d):
    if d == 0: return (R.randint(-6, 6), nz(R, -6, 6))
    return (R.choice('+-**/'), gauss(R, d - 1), gauss(R, R.randint(0, d - 1)))
def ctype(t): return '(%s)' % (ty(t[0]) + term(t[1], False) + 'i' if t[1] else ty(t[0])) if isinstance(t[0], int) else '(%s%s%s)' % (ctype(t[1]), t[0], ctype(t[2])) if t[0] in '+-' else ctype(t[1]) + ctype(t[2]) if t[0] == '*' else '((%s)/(%s))' % (ctype(t[1]), ctype(t[2]))
def cval(t):
    if isinstance(t[0], int): return sp.Integer(t[0]) + t[1] * sp.I
    a, b = cval(t[1]), cval(t[2])
    if t[0] == '/' and sp.expand(b) == 0: raise Domain
    return sp.expand(a + b if t[0] == '+' else a - b if t[0] == '-' else a * b if t[0] == '*' else sp.expand(a * sp.conjugate(b)) / sp.expand(b * sp.conjugate(b)))
@kind('complex', 'Complex numbers')
class Complex:
    make = staticmethod(lambda R: (R.choice(['', '', '', 'abs']), gauss(R, R.randint(1, 3)), R.choice([1, 1, 1, 2, 3, 5])))
    @staticmethod
    def ask(p):
        try: cval(p[1])
        except Exception: return None
        if p[2] < 1: return None
        t = ctype(p[1])
        if p[2] > 1: t = '(%s)^(%d)' % (t, p[2])
        return dict(way='eval', q='abs(%s)' % t if p[0] else t, mode='@abi')
    @staticmethod
    def judge(p, a):
        if a['err']: raise Cant(a['err'])
        w = sp.expand(cval(p[1]) ** p[2])
        if p[0]: w = sp.Abs(w)
        if not near(mp.mpc(a['re'], a['im']), num(w), 1e-9): raise Wrong('a wrong value', w, 'SymPy, exactly')

@kind('complexroots', 'Complex roots of a polynomial')
class CRoots:
    @staticmethod
    def make(R):
        c = (R.choice([1, 1, 1, 2]), R.randint(-8, 8), R.randint(-9, 20))
        for _ in range(R.randint(0, 1)): q = R.randint(-4, 4); c = tuple(u - q * v for u, v in zip(c + (0,), (0,) + c))
        if R.random() < 0.2: u, v, w, z = R.randint(-3, 3), R.randint(1, 9), R.randint(-3, 3), R.randint(1, 9); c = (1, u + w, v + z + u * w, u * z + v * w, v * z)
        return (c,)
    @staticmethod
    def ask(p): return cas('solve(%s=0)' % ty(poly(*p[0])), abi=True) if has_x(poly(*p[0])) else None
    @staticmethod
    def judge(p, a):
        want = [mp.mpmathify(r) for r in set(sp.Poly(p[0], x).sqf_part().nroots(n=25))]
        ours = root_list(a)
        nice = ', '.join(mp.nstr(w, 8) for w in want)
        for o in ours:
            if not any(near(o, w, 1e-7) for w in want): raise Wrong('a root that is none', nice, 'SymPy, nroots')
        if len(ours) < len(want):
            if all(abs(mp.im(o)) < 1e-12 for o in ours) and re.search('complex', a['notes']): raise Cant('complex roots only told')
            raise Wrong('a root is missing', nice, 'SymPy, nroots')

mat = lambda m: '(' + ''.join('(' + ','.join(ty(v) for v in r) + ')' for r in m) + ')'
@kind('matrix', 'Determinants and inverses')
class Matrix:
    @staticmethod
    def make(R): n = R.choice([2, 2, 3]); return (R.choice(['mdet', 'minv']), tuple(tuple(R.randint(-6, 7) for _ in range(n)) for _ in range(n)))
    ask = staticmethod(lambda p: cas('%s(%s)' % (p[0], mat(p[1]))))
    @staticmethod
    def judge(p, a):
        M = sp.Matrix(p[1]); d = M.det()
        if p[0] == 'mdet':
            if num(text_of(a)) != num(d): raise Wrong('a wrong determinant', d, 'SymPy, exactly')
            return
        if d == 0:
            if a['text'] is not None and 'ERROR' not in a['shown']: raise Wrong('an inverse that does not exist', 'determinant 0', 'SymPy')
            return
        g = [[num(v) for v in parts(r)] for r in parts(text_of(a))]
        w = M.inv()
        if len(g) != M.rows or any(len(r) != M.rows for r in g): raise Unsure('another shape')
        if any(not near(g[i][j], num(w[i, j]), 1e-9) for i in range(M.rows) for j in range(M.rows)): raise Wrong('a wrong inverse', w.tolist(), 'SymPy, exactly')

@kind('eigen', 'Eigenvalues (form)')
class Eigen:
    @staticmethod
    def make(R):
        if R.random() < 0.6: return (tuple(tuple(R.randint(-4, 6) for _ in range(2)) for _ in range(2)),)
        m = [[R.randint(-3, 4) for _ in range(3)] for _ in range(3)]
        if R.random() < 0.7: m[1][0] = m[2][0] = m[2][1] = 0
        return (tuple(map(tuple, m)),)
    ask = staticmethod(lambda p: dict(way='form', n=78, f={i: ','.join(ty(v) for v in r) for i, r in enumerate(p[0])}))
    @staticmethod
    def judge(p, a):
        want = [mp.mpmathify(r) for r in sp.Poly(sp.Matrix(p[0]).charpoly().as_expr().subs(sp.Symbol('lambda'), x), x).sqf_part().nroots(n=25)]
        real = [mp.re(w) for w in want if abs(mp.im(w)) < 1e-15]
        got = [num(read(s)) for n, s, v in a['ans'] if re.search(r'lambda=$', n)]
        if not got: raise Cant(a['err'] or 'no eigenvalue shown')
        for g in got:
            if not any(near(g, w, 1e-6) for w in want): raise Wrong('an eigenvalue that is none', ', '.join(mp.nstr(w, 8) for w in want), 'the characteristic polynomial by SymPy')
        if any(not any(near(g, w, 1e-6) for g in got) for w in real): raise Wrong('an eigenvalue is missing', ', '.join(mp.nstr(w, 8) for w in want), 'the characteristic polynomial by SymPy')

vec = lambda v: '(' + ','.join(map(ty, v)) + ')'
@kind('vectors', 'Angles, distances, planes')
class Vectors:
    @staticmethod
    def make(R): v = lambda: tuple(R.randint(-6, 7) for _ in range(3)); return (R.choice(['vangle', 'vdist', 'vplane']), v(), v(), v())
    @staticmethod
    def ask(p):
        k, u, v, w = p
        c = lambda q, r: sp.Matrix(q).cross(sp.Matrix(r))
        if k == 'vangle': return cas('vangle(%s,%s)' % (vec(u), vec(v)), deg=True) if any(u) and any(v) else None
        if k == 'vdist': return cas('vdist(%s,%s,%s)' % (vec(u), vec(v), vec(w))) if any(w) else None
        return cas('vplane(%s,%s,%s)' % (vec(u), vec(v), vec(w))) if any(c([j - i for i, j in zip(u, v)], [j - i for i, j in zip(u, w)])) else None
    @staticmethod
    def judge(p, a):
        k, u, v, w = p; U, V, W_ = map(sp.Matrix, (u, v, w))
        t = text_of(a)
        if k == 'vangle': r = mp.degrees(mp.acos(num(U.dot(V)) / mp.sqrt(num(U.dot(U)) * num(V.dot(V))))); how = 'a.b/(|a||b|) by mpmath'
        elif k == 'vdist': n = (U - V).cross(W_); r = mp.sqrt(num(n.dot(n)) / num(W_.dot(W_))); how = '|AP x d|/|d| by mpmath'
        else:
            l, _, d = t.partition('==')
            e = S(re.sub(r'F(\d)', r'Symbol("F\1")', l)) - S(d); fs = [sp.Symbol('F%d' % i) for i in range(3)]
            for q in (u, v, w):
                if abs(num(e.subs(dict(zip(fs, q))))) > 1e-9: n = (V - U).cross(W_ - U); raise Wrong('a point is not on the plane', '%dx%+dy%+dz = %d' % (*n, n.dot(U)), 'the three points put into it')
            return
        if not near(num(t), r, 1e-8): raise Wrong('a wrong value', mp.nstr(r, 11), how)

@kind('vmeet', 'Where two lines meet')
class VMeet:
    @staticmethod
    def make(R):
        v = lambda n=4: tuple(R.randint(-n, n) for _ in range(3))
        a, d, e = v(), v(), v(); s, t = R.randint(-3, 3), R.randint(-3, 3)
        b = tuple(i + s * j - t * k for i, j, k in zip(a, d, e))
        return (a, d, b if R.random() < 0.7 else v(6), e)
    @staticmethod
    def ask(p):
        if not any(p[1]) or not any(p[3]) or not any(sp.Matrix(p[1]).cross(sp.Matrix(p[3]))): return None
        return cas('vmeet(%s,%s,%s,%s)' % tuple(map(vec, p)))
    @staticmethod
    def judge(p, a):
        s, t = sp.symbols('s t'); A, d, B, e = map(sp.Matrix, p)
        r = sp.linsolve(list(A + s * d - B - t * e), [s, t])
        if 'ERROR' in a['shown']: raise Cant(a['shown'])
        if r == sp.S.EmptySet:
            if re.fullmatch(r'\[[^a-zA-Z]*\]', a['text'] or ''): raise Wrong('a point for lines that miss', 'they do not meet (skew)', 'SymPy: the three equations have no solution')
            return
        P = A + list(r)[0][0] * d
        if re.search('[Ss]kew|not meet|[Pp]arallel', a['shown']): raise Wrong('says they do not meet', tuple(P), 'SymPy')
        g = [num(v) for v in parts(text_of(a))]
        if len(g) != 3: raise Unsure('another shape')
        if any(not near(i, num(j), 1e-9) for i, j in zip(g, P)): raise Wrong('a wrong point', tuple(P), 'SymPy')

# ---- numerical methods
@kind('numerical', 'Newton-Raphson, iteration, trapezium rule')
class Numerical:
    @staticmethod
    def make(R):
        k = R.choice(['newton', 'trap', 'fixedpt'])
        if k == 'newton': t = R.choice([poly(1, R.randint(-3, 3), nz(R, -7, 7), nz(R, -9, 9)), ('-', ('exp', 'x'), lin(R.randint(1, 5), R.randint(1, 5))), ('-', ('cos', 'x'), mul(R.randint(1, 3), 'x')), ('+', ('ln', 'x'), lin(1, -R.randint(2, 6)))])
        elif k == 'trap': t = R.choice([('exp', poly(R.choice([1, -1]), 0, 0)), ('sqrt', poly(1, 0, 0, R.randint(1, 9))), ('/', nz(R, 1, 5), poly(1, 0, R.randint(1, 5))), ('ln', lin(1, R.randint(1, 5))), ('*', 'x', ('sin', 'x')), ('^', R.randint(2, 4), 'x')])
        else: t = R.choice([('^', lin(R.randint(1, 5), R.randint(1, 9)), ('q', 1, R.choice([2, 3]))), ('cos', 'x'), ('+', R.randint(1, 4), ('/', 1, 'x')), ('ln', lin(R.randint(1, 3), R.randint(3, 9))), ('exp', ('-', 0, 'x'))])
        return (k, t, R.randint(0, 3) if k == 'trap' else R.randint(1, 4), R.randint(1, 3) if k == 'trap' else 0, R.randint(2, 6))
    @staticmethod
    def ask(p):
        k, t, s, w, n = p
        if not ok_tree(t) or not has_x(t) or n < 1 or k == 'trap' and w < 1: return None
        return cas('trap(%s,%d,%d,%d)' % (ty(t), s, s + w, n) if k == 'trap' else '%s(%s,%s,%d)' % (k, ty(t), ty(s), n))
    @staticmethod
    def judge(p, a):
        k, t, s, w, n = p; f = lambda v: at(t, v)
        try:
            if k == 'trap':
                h = mp.mpf(w) / n; r = h / 2 * (f(s) + f(s + w) + 2 * sum(f(s + i * h) for i in range(1, n)))
                if not near(num(text_of(a)), r, 1e-9): raise Wrong('a wrong estimate', mp.nstr(r, 12), 'h/2 (first + last + 2 the rest) by mpmath')
                return
            v = [mp.mpf(s)]
            for _ in range(n): v.append(v[-1] - f(v[-1]) / mp.diff(f, v[-1]) if k == 'newton' else f(v[-1]))
        except (Domain, Branch, ZeroDivisionError): raise Unsure('no value on the way')
        if any(abs(q) > 1e6 for q in v): raise Unsure('it runs away')
        g = [num(q) for q in parts(text_of(a))]
        for i, (q, r) in enumerate(zip(g, v)):
            if not near(q, r, 1e-7): raise Wrong('a wrong step', ', '.join(mp.nstr(r, 9) for r in v), 'the same steps by mpmath, x%d' % i)
        if len(g) < min(len(v), 2): raise Unsure('too few steps shown')

# ---- statistics, by the forms of Solve a Question
WORDS = set(SY) - {'exp'} | {'root', 'xsin', 'xcos', 'xln', 'xtan'}
def read(t):
    """an expression as a form writes it (the calculator's ASCII), in SymPy: exact"""
    if re.search(r'(?<![A-Za-z])[A-Zfgy]\(', t) or any(w not in WORDS for w in re.findall('[a-zA-Z]{3,}', re.sub('sqrt|pi|x(?=[a-z])', ' ', t))): raise Unsure('words or functions in ' + t[:60])
    toks = re.findall(r'\d+\.?\d*(?:E[~-]?\d+)?|\.\d+|a?(?:sin|cos|tan)h?|cosec|sec|cot|ln|sqrt|root|abs|pi|[A-Za-z]|[-+*/^(),!~]|\S', t.replace('`dg', ''))
    i = 0
    def peek(): return toks[i] if i < len(toks) else ''
    def take(w=None):
        nonlocal i
        if w and peek() != w: raise Unsure('could not read ' + t[:80])
        i += 1; return toks[i - 1]
    def whole():
        v = product()
        while peek() in ('+', '-'): v = v + product() if take() == '+' else v - product()
        return v
    def product():
        v = factor()
        while peek() and peek() not in ('+', '-', ')', ','):
            o = peek()
            if o in '*/': take(); w = factor(); v = v * w if o == '*' else v / w
            elif re.match(r'\d|\.\d|[A-Za-z(]', o): v = v * factor()
            else: raise Unsure('could not read ' + t[:80])
        return v
    def factor():
        if peek() in ('~', '-'): take(); return -factor()
        v = atom()
        while peek() in ('^', '!'):
            if take() == '!': v = sp.factorial(v)
            else: take('('); v = v ** whole(); take(')')
        return v
    def atom():
        if not peek(): raise Unsure('could not read ' + t[:80])
        o = take()
        if o == '(': v = whole(); take(')'); return v
        if re.match(r'[\d.]', o): return sp.Rational(o.split('E')[0].rstrip('.') or '0') * sp.Integer(10) ** int((o.split('E') + ['0'])[1].replace('~', '-'))
        if o in SY: take('('); v = whole(); take(')'); return SY[o](v)
        if o == 'root': take('('); n = whole(); take(','); v = whole(); take(')'); return v ** (1 / n)
        if o == 'pi': return sp.pi
        if o == 'e': return sp.E
        if o == 'i': return sp.I
        if o == 'x': return x
        if re.match('[A-Za-z]', o): return sp.Symbol(o)
        raise Unsure('could not read ' + t[:80])
    v = whole()
    if i < len(toks): raise Unsure('could not read ' + t[:80])
    return v
def answers(a, name):
    """[(as shown, value)] of the rows whose name fits"""
    if not a['ans'] and a['err']: raise Cant(a['err'])
    r = [(s, v) for n, s, v in a['ans'] if re.match(name, n.strip())]
    if not r: raise Unsure('no row ' + name)
    out = []
    for s, v in r:
        s = re.sub(r'(?<=\d) [^\d()=]*$', '', s.strip().split(' (')[0])          # (without its unit)
        if v is None:
            try: v = float(mp.re(num(read(s))))
            except Unsure: v = None
        out.append((s, v))
    return out
def one(a, name, want, how, sf=0, called=''):
    got = answers(a, name)
    if all(v is None for _, v in got): raise Unsure('no number in ' + name)
    if not any(shown_near(s, want, v, sf) for s, v in got): raise Wrong('a wrong ' + (called or re.sub(r'\d+', 'n', name.replace(L_, '').replace('\\', ''))), mp.nstr(want, 10), how)
L_ = r'(\(\w\) )?'               # (the part's letter)
dec = lambda k, d=2: ('%.*f' % (d, k / 10 ** d)).rstrip('0').rstrip('.')
binom = lambda n, p, k: mp.binomial(n, k) * p ** k * (1 - p) ** (n - k)
upto = lambda n, p, k: sum(binom(n, p, i) for i in range(0, k + 1)) if k >= 0 else mp.mpf(0)
@kind('binomdist', 'Binomial distribution (form)')
class BDist:
    make = staticmethod(lambda R: (R.randint(4, 60), R.randint(2, 97), *[R.randint(0, 14) for _ in range(5)], R.randint(1, 8)))
    @staticmethod
    def ask(p):
        n, q, *k, w = p
        if n < 2 or not 0 < q < 100 or min(k) < 0 or w < 1 or max(k) > n or k[0] + w > n: return None
        return dict(way='form', n=28, f={0: str(n), 1: dec(q), **{i + 2: str(v) for i, v in enumerate(k)}, 7: str(k[0]), 8: str(k[0] + w)})
    @staticmethod
    def judge(p, a):
        n, q, *k, w = p; q = mp.mpf(q) / 100; how = 'nCr p^r q^(n-r) added up by mpmath'
        L = L_
        one(a, L + 'Mean=', n * q, 'np'); one(a, L + 'Variance=', n * q * (1 - q), 'np(1-p)')
        for name, v in ((r'P\(X=%d\)' % k[0], binom(n, q, k[0])), (r'P\(X≤%d\)' % k[1], upto(n, q, k[1])), (r'P\(X<%d\)' % k[2], upto(n, q, k[2] - 1)), (r'P\(X≥%d\)' % k[3], 1 - upto(n, q, k[3] - 1)),
                        (r'P\(X>%d\)' % k[4], 1 - upto(n, q, k[4])), (r'P\(%d≤X≤%d\)' % (k[0], k[0] + w), upto(n, q, k[0] + w) - upto(n, q, k[0] - 1))): one(a, L + name, v, how)

@kind('poisson', 'Poisson distribution (form)')
class Pois:
    make = staticmethod(lambda R: (R.randint(5, 140), *[R.randint(1, 14) for _ in range(5)], R.randint(1, 8)))
    @staticmethod
    def ask(p):
        m, *k, w = p
        if m < 1 or min(k) < 1 or w < 1: return None
        return dict(way='form', n=128, f={0: dec(m, 1), **{i + 6: str(v) for i, v in enumerate(k)}, 11: str(k[0]), 12: str(k[0] + w)})
    @staticmethod
    def judge(p, a):
        m, *k, w = p; m = mp.mpf(m) / 10; how = 'e^-m m^r / r! added up by mpmath'; L = L_
        f = lambda r: mp.exp(-m) * m ** r / mp.factorial(r); c = lambda r: sum(f(i) for i in range(r + 1))
        for name, v in ((r'P\(X=%d\)' % k[0], f(k[0])), (r'P\(X≤%d\)' % k[1], c(k[1])), (r'P\(X<%d\)' % k[2], c(k[2] - 1)), (r'P\(X≥%d\)' % k[3], 1 - c(k[3] - 1)), (r'P\(X>%d\)' % k[4], 1 - c(k[4]))): one(a, L + name, v, how, 5)

@kind('normal', 'Normal distribution (form)')
class Normal:
    make = staticmethod(lambda R: (R.randint(20, 1500), R.randint(5, 200), R.randint(-250, 200), R.randint(10, 300), R.randint(1, 99), R.randint(0, 1)))
    @staticmethod
    def ask(p):
        m, s, lo, w, q, up = p
        if s < 1 or w < 1 or not 0 < q < 100 or up not in (0, 1): return None
        return dict(way='form', n=27, f={0: dec(m, 1), 1: dec(s, 1), 2: dec(m * 100 + s * lo, 3).replace('-', '~'), 3: dec(m * 100 + s * (lo + w), 3).replace('-', '~'), 4: '#%d' % up, 5: dec(q)})
    @staticmethod
    def judge(p, a):
        m, s, lo, w, q, up = p
        one(a, L_ + r'P\(.*<X<', mp.ncdf(mp.mpf(lo + w) / 100) - mp.ncdf(mp.mpf(lo) / 100), 'mpmath.ncdf')
        z = mp.sqrt(2) * mp.erfinv(2 * mp.mpf(q) / 100 - 1)
        one(a, L_ + 'x=', (m + s * (-z if up else z)) / mp.mpf(10), 'mpmath.erfinv')

def tail(H, lo, hi): return {0: lo, 1: hi}.get(H, min(lo, hi))
@kind('binomtest', 'Binomial hypothesis test (form)')
class BTest:
    make = staticmethod(lambda R: (R.randint(8, 60), R.randint(5, 95), R.randint(0, 2), R.choice([1, 5, 5, 10]), R.randint(0, 40)))
    @staticmethod
    def ask(p):
        n, q, H, l, k = p
        if n < 5 or not 0 < q < 100 or l not in (1, 5, 10) or not 0 <= k <= n or H not in (0, 1, 2): return None
        return dict(way='form', n=24, f={0: str(n), 1: dec(q), 2: '#%d' % H, 3: str(l), 4: str(k)})
    @staticmethod
    def judge(p, a):
        n, q, H, l, k = p; q = mp.mpf(q) / 100; how = 'the binomial tail by mpmath'
        lo, hi = upto(n, q, k), 1 - upto(n, q, k - 1); t = tail(H, lo, hi); lev = mp.mpf(l) / (200 if H == 2 else 100)
        if H < 2: one(a, L_ + r'P\(X', t, how, 5, 'tail')
        said = ' '.join(n_ + s for n_, s, v in a['ans'])
        if 'eject' not in said: raise Unsure('no conclusion')
        rej = not re.search(r"[Nn]ot reject|n't reject|Accept", said)
        if abs(t - lev) < 1e-6: raise Unsure('on the line')
        if rej != (t < lev): raise Wrong('the wrong conclusion', '%s: %s against %s' % ('reject' if t < lev else 'do not reject', mp.nstr(t, 6), mp.nstr(lev, 4)), how)
        cr = re.search(r'CR: *(.*?)(\(|$)', said)
        if cr and H < 2:
            m = re.match(r'X(<=|>=|≤|≥|=)(\d+)', cr[1])
            c = max([i for i in range(-1, n + 1) if upto(n, q, i) < lev], default=-1) if H == 0 else min([i for i in range(n + 2) if 1 - upto(n, q, i - 1) < lev])
            if m and int(m[2]) != c: raise Wrong('a wrong critical region', 'X %s %d' % ('<=' if H == 0 else '>=', c), how)

@kind('normaltest', 'Normal hypothesis test (form)')
class NTest:
    make = staticmethod(lambda R: (R.randint(20, 900), R.randint(5, 150), R.randint(0, 2), R.choice([1, 5, 5, 10]), R.randint(4, 80), R.randint(-320, 320)))
    @staticmethod
    def mean(p): m, s, H, l, n, z = p; return round(m * 100 + s * z / math.sqrt(n))
    @staticmethod
    def ask(p):
        m, s, H, l, n, z = p
        if s < 1 or n < 2 or l not in (1, 5, 10) or H not in (0, 1, 2) or NTest.mean(p) <= 0: return None
        return dict(way='form', n=25, f={0: dec(m, 1), 1: dec(s, 1), 2: '#%d' % H, 3: str(l), 4: str(n), 5: dec(NTest.mean(p), 3)})
    @staticmethod
    def judge(p, a):
        m, s, H, l, n, z = p; z = (mp.mpf(NTest.mean(p)) / 100 - m) / (s / mp.sqrt(n)); how = 'z and its tail by mpmath'
        t = tail(H, mp.ncdf(z), mp.ncdf(-z)); lev = mp.mpf(l) / (200 if H == 2 else 100)
        if H < 2: one(a, L_ + r'P\(', t, how, 5, 'tail')
        said = ' '.join(n_ + q for n_, q, v in a['ans'])
        if 'eject' not in said: raise Unsure('no conclusion')
        if abs(t - lev) < 1e-6: raise Unsure('on the line')
        if (not re.search(r"[Nn]ot reject|n't reject|Accept", said)) != (t < lev): raise Wrong('the wrong conclusion', '%s: %s against %s' % ('reject' if t < lev else 'do not reject', mp.nstr(t, 6), mp.nstr(lev, 4)), how)

@kind('twoevents', 'Conditional probability (form)')
class Two:
    @staticmethod
    def make(R):
        c = [R.randint(1, 30) for _ in range(4)]; return (*c, R.randint(0, 2))
    @staticmethod
    def ask(p):
        a, b, c, d, w = p
        if min(p[:4]) < 1 or w not in (0, 1, 2): return None
        n = a + b + c + d; f = lambda v: '((%d)/(%d))' % (v, n)
        return dict(way='form', n=26, f={0: f(a + b), 1: f(b + c), **{0: {2: f(b)}, 1: {3: f(a + b + c)}, 2: {4: '((%d)/(%d))' % (b, b + c)}}[w]})
    @staticmethod
    def judge(p, a):
        A, B, C, D, w = map(mp.mpf, p); n = A + B + C + D; how = 'the four parts of the Venn diagram'
        rows = {n_.strip(): (s, v) for n_, s, v in a['ans']}
        if not rows: raise Cant(a['err'] or 'nothing')
        for k, v in (('P(A|B)=', B / (B + C)), ('P(B|A)=', B / (A + B)), ("P(A|B')=", A / (A + D)), ("P(B|A')=", C / (C + D))):
            for q, (s, g) in rows.items():
                if re.sub(r'^\(\w\) ', '', q) == k and not shown_near(s, v, g): raise Wrong('a wrong ' + k.rstrip('='), mp.nstr(v, 10), how)

# ---- mechanics and triangles
@kind('suvat', 'Constant acceleration (form)')
class Suvat:
    NAMES = 'suvat'
    make = staticmethod(lambda R: (R.randint(-20, 30), nz(R, -40, 40), R.randint(1, 60), ''.join(sorted(R.sample('suvat', 3)))))
    @staticmethod
    def all(p): u, a, t = mp.mpf(p[0]), mp.mpf(p[1]) / 4, mp.mpf(p[2]) / 4; return dict(s=u * t + a * t * t / 2, u=u, v=u + a * t, a=a, t=t)
    @staticmethod
    def ask(p):
        if not p[1] or p[2] < 1: return None
        w = Suvat.all(p)
        return dict(way='form', n=30, f={Suvat.NAMES.index(k): mp.nstr(w[k], 14).rstrip('0').rstrip('.').replace('-', '~') or '0' for k in p[3]})
    @staticmethod
    def judge(p, a):
        w = Suvat.all(p)
        if not a['ans']: raise Cant(a['err'] or 'nothing')
        for k in 'suvat':
            if k in p[3]: continue
            got = answers(a, r'(\(\w\) )?%s=' % k)
            if any(shown_near(s, w[k], v) for s, v in got): continue
            # (another motion may fit the three as well: then its five have to fit each other)
            g = {j: w[j] if j in p[3] else mp.mpf(answers(a, r'(\(\w\) )?%s=' % j)[0][1]) for j in 'suvat'}
            if near(g['v'], g['u'] + g['a'] * g['t'], 1e-6) and near(g['s'], (g['u'] + g['v']) * g['t'] / 2, 1e-6) and g['t'] >= 0: raise Unsure('another motion that fits')
            raise Wrong('a wrong ' + k, mp.nstr(w[k], 10), 'made from u, a and t: v = u+at, s = ut+at^2/2')

@kind('triangle', 'Triangles (form)')
class Tri:
    make = staticmethod(lambda R: (R.randint(3, 20), R.randint(3, 20), R.randint(15, 160), R.choice(['abc', 'abC', 'abC', 'aBC', 'abA', 'cAB'])))
    @staticmethod
    def all(p):
        a, b, C = mp.mpf(p[0]), mp.mpf(p[1]), mp.radians(p[2]); c = mp.sqrt(a * a + b * b - 2 * a * b * mp.cos(C))
        g = lambda o, q, r: mp.degrees(mp.acos((q * q + r * r - o * o) / (2 * q * r)))
        return dict(a=a, b=b, c=c, A=g(a, b, c), B=g(b, a, c), C=mp.mpf(p[2]))
    @staticmethod
    def ask(p):
        if p[0] < 1 or p[1] < 1 or not 5 <= p[2] <= 170: return None
        w = Tri.all(p); return dict(way='form', n=14, f={'abcABC'.index(k): mp.nstr(w[k], 13).rstrip('0').rstrip('.') for k in p[3]})
    @staticmethod
    def judge(p, a):
        w = Tri.all(p); L = r'(\(\w\) )?(or )?'
        if not a['ans']: raise Cant(a['err'] or 'nothing')
        for k in 'abcABC':
            if k in p[3]: continue
            got = answers(a, L + k + '=')
            if not any(v is not None and near(mp.mpf(v), w[k], 1e-6) for s, v in got): raise Wrong('a wrong ' + ('side' if k in 'abc' else 'angle'), '%s = %s' % (k, mp.nstr(w[k], 10)), 'the cosine rule by mpmath')

@kind('projectile', 'Projectiles (form)')
class Projectile:
    make = staticmethod(lambda R: (R.randint(5, 60), R.randint(5, 85), R.choice([0, 0, R.randint(1, 40)]), R.choice([98, 98, 981, 10])))
    @staticmethod
    def ask(p):
        U, q, h, g = p
        if U < 1 or not 1 <= q <= 89 or h < 0 or g not in (98, 981, 10): return None
        return dict(way='form', n=33, f={0: str(U), 1: str(q), **({4: dec(h, 1)} if h else {}), 5: {98: '9.8', 981: '9.81', 10: '10'}[g]})
    @staticmethod
    def judge(p, a):
        U, q, h, g = p; h = mp.mpf(h) / 10; g = {98: mp.mpf('9.8'), 981: mp.mpf('9.81'), 10: mp.mpf(10)}[g]
        c, s = U * mp.cos(mp.radians(q)), U * mp.sin(mp.radians(q)); t = (s + mp.sqrt(s * s + 2 * g * h)) / g
        for k, w in (('t', t), ('R', c * t), ('H', h + s * s / (2 * g)), ('V', mp.sqrt(c * c + (s - g * t) ** 2))):
            if k == 'V' and not h and not any(n.strip().endswith('V=') for n, _, _ in a['ans']): continue
            one(a, L_ + k + '=', w, 'x = Ut cos q, y = h + Ut sin q - gt^2/2 by mpmath', called=k)

@kind('circle', 'Circles (form)')
class Circle:
    @staticmethod
    def make(R):
        if R.random() < 0.6: return ('eq', R.randint(-12, 12), R.randint(-12, 12), R.randint(-30, 30))
        v = lambda: (R.randint(-9, 9), R.randint(-9, 9)); return ('points', v(), v(), v())
    @staticmethod
    def right(p):
        if p[0] == 'eq': _, a, b, c = p; u, v = mp.mpf(-a) / 2, mp.mpf(-b) / 2; return u, v, u * u + v * v - c
        A, B, C = p[1:]; d = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1]))
        if not d: return None
        q = [i * i + j * j for i, j in p[1:]]
        u = mp.mpf(q[0] * (B[1] - C[1]) + q[1] * (C[1] - A[1]) + q[2] * (A[1] - B[1])) / d; v = mp.mpf(q[0] * (C[0] - B[0]) + q[1] * (A[0] - C[0]) + q[2] * (B[0] - A[0])) / d
        return u, v, (A[0] - u) ** 2 + (A[1] - v) ** 2
    @staticmethod
    def ask(p):
        r = Circle.right(p)
        if not r or r[2] <= 0: return None
        if p[0] != 'eq': return dict(way='form', n=20, f={3: vec(p[1]), 4: vec(p[2]), 5: vec(p[3])})
        return dict(way='form', n=20, f={0: 'x^(2)+Y^(2)' + ''.join(term(c, False) + n for c, n in zip(p[1:3], 'xY') if c) + ('%+d' % p[3] if p[3] else '') + '=0'})
    @staticmethod
    def judge(p, a):
        u, v, r = Circle.right(p); how = 'the square completed by hand' if p[0] == 'eq' else 'the point as far from all three'
        one(a, L_ + 'Radius=', mp.sqrt(r), how)
        c = [s for n, s, _ in a['ans'] if 'Centre' in n]
        if not c: raise Unsure('no centre shown')
        g = [num(read(q)) for q in parts(c[0].strip())]
        if len(g) != 2 or not near(g[0], u) or not near(g[1], v): raise Wrong('a wrong centre', '(%s, %s)' % (mp.nstr(u, 9), mp.nstr(v, 9)), how)

@kind('volume', 'Mean value, volume of revolution (form)')
class Volume:
    @staticmethod
    def make(R):
        t = R.choice([poly(R.randint(1, 3), R.randint(-3, 3), R.randint(-3, 5)), ('exp', mul(nz(R, -2, 2), 'x')), ('sqrt', lin(R.randint(1, 4), R.randint(1, 9))), ('/', nz(R, 1, 5), lin(1, R.randint(1, 5))), ('sin', mul(R.randint(1, 3), 'x')), ('/', 1, ('sqrt', poly(1, 0, R.randint(1, 9))))])
        lo = R.randint(0, 2); return (t, lo, lo + R.randint(1, 3), R.choice([0, 1, 2, 3, 3]))
    @staticmethod
    def ask(p): return dict(way='form', n=75, f={0: '#%d' % p[3], 1: ty(p[0]), 2: ty(p[1]), 3: ty(p[2])}, rad=True) if ok_tree(p[0]) and has_x(p[0]) and p[1] < p[2] and p[3] in (0, 1, 2, 3) else None
    @staticmethod
    def judge(p, a):
        t, lo, hi, k = p
        if poles(t, lo, hi): raise Unsure('no value at a place in the range')
        I = mp.quad(lambda v: at(t, v) ** (1 if k < 2 else 2), mp.linspace(lo, hi, 5)); w = {0: I, 1: I / (hi - lo), 2: mp.sqrt(I / (hi - lo)), 3: mp.pi * I}[k]
        one(a, L_ + {0: 'Integral', 1: 'Mean', 2: '(Root|RMS|rms|r.m.s)', 3: 'Volume'}[k], w, 'mpmath.quad', called={0: 'integral', 1: 'mean value', 2: 'root mean square', 3: 'volume'}[k])

@kind('polar', 'Area in polar coordinates (form)')
class Polar:
    make = staticmethod(lambda R: (R.randint(0, 6), nz(R, -5, 5), R.choice(['sin', 'cos']), R.randint(1, 3), R.choice([1, 2, 2]), R.choice([1, 2, 2])))
    @staticmethod
    def ask(p):
        a, b, f, n, num_, den = p
        if a < abs(b) or n < 1 or den < 1 or num_ < 1: return None                    # (r is never below 0)
        return dict(way='form', n=63, f={0: '%d%s%s(%stheta)' % (a, term(b, False), f, '' if n == 1 else n), 1: '0', 2: ('' if num_ == 1 else str(num_)) + 'pi' if den == 1 else '((%spi)/(%d))' % ('' if num_ == 1 else num_, den)}, rad=True)
    @staticmethod
    def judge(p, a):
        A, b, f, n, u, d = p
        one(a, L_ + '(Total )?Area=', mp.quad(lambda q: (A + b * getattr(mp, f)(n * q)) ** 2 / 2, mp.linspace(0, mp.pi * u / d, 7)), 'half the integral of r^2 by mpmath.quad', called='area')

@kind('discrete', 'Discrete random variables (form)')
class DRV:
    make = staticmethod(lambda R: tuple((R.randint(-4, 12), R.randint(1, 9)) for _ in range(R.randint(2, 5))))
    @staticmethod
    def ask(p):
        if len(p) < 2 or len({v for v, _ in p}) < len(p) or min(w for _, w in p) < 1 or list(p) != sorted(p): return DRV.ask(tuple(sorted(p))) if len({v for v, _ in p}) == len(p) and min(w for _, w in p) > 0 and list(p) != sorted(p) else None
        n = sum(w for _, w in p); return dict(way='form', n=127, f={0: ','.join(ty(v) for v, _ in p), 1: ','.join('((%d)/(%d))' % (w, n) for _, w in p)})
    @staticmethod
    def judge(p, a):
        n = sum(w for _, w in p); m = mp.mpf(sum(v * w for v, w in p)) / n
        one(a, L_ + r'E\(X\)=', m, 'the sum of x P(x)', 5, 'mean'); one(a, L_ + r'Var\(X\)=', mp.mpf(sum(v * v * w for v, w in p)) / n - m * m, 'the sum of x^2 P(x), less the mean squared', 5, 'variance')

@kind('continuous', 'Probability density functions (form)')
class PDF:
    make = staticmethod(lambda R: (R.choice([0, 1, 1, 2, 3]), R.randint(0, 3), R.randint(1, 5)))
    @staticmethod
    def ask(p):
        n, lo, w = p; hi = lo + w
        if n < 0 or lo < 0 or w < 1: return None
        k = sp.Rational(n + 1, hi ** (n + 1) - lo ** (n + 1))
        return dict(way='form', n=126, f={1: '((%s)/(%d))' % (ty(mul(int(k.p), pw(n))) if n else k.p, k.q), 2: str(lo), 3: str(hi)})
    @staticmethod
    def judge(p, a):
        n, lo, w = p; hi = mp.mpf(lo + w); k = (n + 1) / (hi ** (n + 1) - lo ** (n + 1)); M = lambda r: k * (hi ** (n + r + 1) - mp.mpf(lo) ** (n + r + 1)) / (n + r + 1)
        how = 'the powers of x integrated by hand'
        one(a, L_ + r'E\(X\)=', M(1), how, 5, 'mean'); one(a, L_ + r'Var\(X\)=', M(2) - M(1) ** 2, how, 5, 'variance'); one(a, L_ + 'Median=', ((hi ** (n + 1) + mp.mpf(lo) ** (n + 1)) / 2) ** (mp.mpf(1) / (n + 1)), how, 5, 'median')

@kind('waiting', 'Geometric and exponential distributions (form)')
class Waiting:
    make = staticmethod(lambda R: (R.choice(['geo', 'exp']), R.randint(2, 95), R.randint(1, 20), R.randint(1, 12)))
    @staticmethod
    def ask(p):
        k, q, m, n = p
        if not 0 < q < 100 or m < 1 or n < 1: return None
        return dict(way='form', n=129, f={0: dec(q), 2: str(m), 3: str(n)}) if k == 'geo' else dict(way='form', n=133, f={0: dec(q), 3: str(m), 4: str(n)})
    @staticmethod
    def judge(p, a):
        k, q, m, n = p; q = mp.mpf(q) / 100
        for name, w, c in ((r'P\(X=%d\)=' % m, q * (1 - q) ** (m - 1), 'P(X=n)'), (r'P\(X>%d\)=' % n, (1 - q) ** n, 'P(X>n)'), (r'E\(X\)=', 1 / q, 'mean'), (r'Var\(X\)=', (1 - q) / q ** 2, 'variance')) if k == 'geo' else \
            ((r'P\(X<%d\)=' % m, 1 - mp.exp(-q * m), 'P(X<n)'), (r'P\(X>%d\)=' % n, mp.exp(-q * n), 'P(X>n)'), ('Mean=', 1 / q, 'mean'), ('Variance=', 1 / q ** 2, 'variance'), ('Median=', mp.log(2) / q, 'median')): one(a, L_ + name, w, 'its formula by mpmath', 5, c)

@kind('steps', "Euler's method, mid-point and trapezium rules (form)")
class Steps:
    @staticmethod
    def make(R):
        if R.random() < 0.5: return ('euler', R.choice(['x+Y', 'xY', 'x-Y', 'x^(2)+Y', '((x)/(Y))', 'sqrt(x+Y)', 'x^(2)-Y^(2)', '2x+3Y']), R.randint(0, 2), R.randint(1, 4), R.choice([1, 2, 5]), R.randint(1, 5))
        return ('area', R.choice([('/', 1, lin(1, R.randint(1, 4))), ('sqrt', poly(1, 0, 0, R.randint(1, 5))), ('exp', ('*', -1, pw(2))), ('sin', pw(2)), ('ln', lin(1, R.randint(1, 4)))]), R.randint(0, 2), R.randint(1, 3), R.randint(1, 4), 1)
    @staticmethod
    def ask(p):
        k, f, u, v, w, n = p
        if k == 'euler': return dict(way='form', n=88, f={0: '#0', 1: f, 2: str(u), 3: str(v), 4: dec(w), 5: dec(u * 100 + w * n)}) if min(v, w, n) > 0 and u >= 0 and isinstance(f, str) else None
        return dict(way='form', n=112, f={0: ty(f), 1: str(u), 2: str(u + v), 3: str(w)}, rad=True) if ok_tree(f) and has_x(f) and min(v, w) > 0 else None
    @staticmethod
    def judge(p, a):
        k, f, u, v, w, n = p
        if k == 'euler':
            e = read(f); X, Q, h = mp.mpf(u), mp.mpf(v), mp.mpf(w) / 100
            for _ in range(n): Q += h * num(e.subs({x: sp.Float(str(X), 25), Y: sp.Float(str(Q), 25)})); X += h
            rows = [m for m in (re.search(r'x=([-~\d.]+): y=([-~\d.]+)', n_ + s) for n_, s, _ in a['ans']) if m]
            if not rows: raise Cant(a['err']) if a['err'] else Unsure('no steps shown')
            g = [m for m in rows if near(mp.mpf(m[1].replace('~', '-')), X)]
            if not g: raise Unsure('the last step is not shown')
            if not shown_near(g[0][2], Q): raise Wrong("a wrong step of Euler's method", mp.nstr(Q, 10), 'y + h f(x, y), step by step by mpmath')
            return
        F = lambda q: at(f, q); h = mp.mpf(v) / w; M = h * sum(F(u + h * (i + mp.mpf(1) / 2)) for i in range(w)); T = h * ((F(u) + F(u + v)) / 2 + sum(F(u + h * i) for i in range(1, w)))
        said = {re.sub('[₀-₉]', lambda c: str('₀₁₂₃₄₅₆₇₈₉'.index(c[0])), n_.strip()): (s, v_) for n_, s, v_ in a['ans']}
        if not said: raise Cant(a['err'] or 'nothing')
        for name, r in (('M%d=' % w, M), ('T%d=' % w, T), ('S%d=' % (2 * w), (2 * M + T) / 3)):
            if name in said and not shown_near(said[name][0], r, said[name][1]): raise Wrong('a wrong ' + name[0] + 'n', mp.nstr(r, 12), 'the rule by mpmath')
        if not any(q[0] in 'MTS' for q in said): raise Unsure('no rule shown')

# ---- GCSE
def frac_tree(R, d):
    if d == 0: return R.choice([R.randint(1, 9), ('q', nz(R, 1, 11), R.randint(2, 12)), ('q', nz(R, 1, 11), R.randint(2, 12))])
    return (R.choice('+-*/'), frac_tree(R, d - 1), frac_tree(R, 0))
@kind('fractions', 'Fractions')
class Fractions:
    make = staticmethod(lambda R: (frac_tree(R, R.randint(1, 3)),))
    @staticmethod
    def ask(p):
        try: real = ok_tree(p[0]) and real_at(p[0], 0) is not None
        except Exception: real = False
        return dict(way='eval', q=ty(p[0]), mode='@real') if real else None
    @staticmethod
    def judge(p, a):
        if a['err']: raise Cant(a['err'])
        w = sy(p[0])
        if not near(mp.mpf(a['re']), num(w), 1e-12): raise Wrong('a wrong value', w, 'SymPy, exactly')
        shown_exact(a, w)
def shown_exact(a, w):
    """what is shown (not only the value behind it)"""
    t = a['shown'].replace('\xb9', '/').replace('\x87', '-').replace('\x99', '-').replace('\x86', 'sqrt').replace('\xe6O', 'pi')
    if not re.fullmatch(r'[-+/().\d sqrtpi]*', t): return
    try: g = num(read(t))
    except Unsure: return
    if not shown_near(t, num(w), g): raise Wrong('shown wrongly', w, 'the answer as shown read back')
@kind('surds', 'Surds')
class Surds:
    @staticmethod
    def make(R):
        r = lambda: ('sqrt', R.choice([2, 3, 5, 6, 7, 8, 12, 18, 20, 27, 32, 45, 48, 50, 75]))
        n = lambda: R.randint(1, 9)
        return (R.choice([('+', mul(n(), r()), mul(nz(R, -5, 5), r())), ('*', ('+', n(), r()), ('-', n(), r())), ('/', n(), ('+', n(), r())), ('/', ('+', n(), r()), ('-', n(), r())), ('^', ('+', n(), mul(n(), r())), 2), ('/', n(), r()), ('*', r(), r()), ('/', r(), ('-', r(), r()))]), R.choice(['', 'simplify', 'rationalise']))
    @staticmethod
    def ask(p):
        try:
            if not ok_tree(p[0]) or real_at(p[0], 0) is None or abs(real_at(p[0], 0)) > 1e9: return None
        except Exception: return None
        return cas('%s(%s)' % (p[1], ty(p[0]))) if p[1] else dict(way='eval', q=ty(p[0]), mode='@real')
    @staticmethod
    def judge(p, a):
        w = sp.radsimp(sy(p[0]))
        if p[1]:
            if not near(num(text_of(a)), num(w), 1e-10): raise Wrong('a wrong value', w, 'SymPy, exactly')
            return
        if a['err']: raise Cant(a['err'])
        if not near(mp.mpf(a['re']), num(w), 1e-10): raise Wrong('a wrong value', w, 'SymPy, exactly')
        shown_exact(a, w)

@kind('graph', 'Values of functions, as graphs work them out')
class Graph:
    XS = [0, 1, -1, 2, -2, 0.5, -0.5, 3, 1e-9, -1e-9, 1e8, -1e8, 0.1, 1.5707963267948966, 3.141592653589793, -3.141592653589793, 45, 90, 180, 270, 360, 30, 60, 1e-300, 7.25, -7.25, 0.3333333333333333,
          2.718281828459045, 1e15, 123456789, 0.999999999, 1.000000001, 4, 9, 16, -8, -27, 0.25, 100, 1e-5]          # (sim.c, --value)
    make = staticmethod(lambda R: (smooth(R, R.choice([1, 2, 2, 3])),))
    ask = staticmethod(lambda p: dict(way='value', q=ty(p[0])) if ok_tree(p[0]) and has_x(p[0]) else None)
    @staticmethod
    def judge(p, a):
        for turn, col in ((1, 0), (mp.pi / 180, 1)):
            for i, v in enumerate(Graph.XS):
                if abs(v) > 1000 or 0 < abs(v) < 1e-4: continue
                ok, g = a['rows'][col * len(Graph.XS) + i]
                w = real_at(p[0], v, turn)
                if w is None or not ok or abs(w) > 1e30: continue             # (an end of the domain a float can't tell)
                # as good as 15 digits of x and of every step can be
                near_ = [real_at(p[0], v * (1 + s * mp.mpf(10) ** -13) + s * mp.mpf(10) ** -14, turn) for s in (1, -1)]
                if None in near_: continue
                if abs(g - w) <= 1e-7 * (1 + abs(w)) + 100 * max(abs(q - w) for q in near_): continue
                S_ = random.Random(1)
                try: loose = max(abs(shaken(p[0], v, turn, S_) - w) for _ in range(12))
                except (Domain, Branch, OverflowError, ZeroDivisionError): continue
                if abs(g - w) > 1e-7 * (1 + abs(w)) + 5 * loose: raise Wrong('a wrong value', '%s at x = %s (%s)' % (mp.nstr(w, 12), v, 'degrees' if col else 'radians'), 'mpmath; it gives %.12g' % g)

@kind('working', 'The lines of the Working')
class Working:
    """v210worksweep.py's sums and its check of every line against the one before, by SymPy"""
    @staticmethod
    def make(R):
        import v210worksweep as w
        keep = w.R; w.R = R
        try: return ('text', *R.choice(w.sums()))
        finally: w.R = keep
    @staticmethod
    def ask(p): return cas(p[2], deg=True) if p[2].count('(') == p[2].count(')') else None
    @staticmethod
    def judge(p, a):
        import v210worksweep as w
        if 'ERROR' in a['shown'] or a['shown'] in NONE or 'All Real' in a['shown']: raise Cant(a['shown'])
        rows = [r.replace('?', '∫' if p[1] == 'int' else '±') for r in a['rows']]
        if not rows: raise Unsure('no lines')
        del w.ASK[:]
        arg = p[2][p[2].index('(') + 1:-1]
        if p[1] == 'trig': arg = p[2]
        try: w.check(0, p[1], arg if p[1] != 'trig' else arg[arg.index('(') + 1:-1], rows, w.ans_ascii(a['shown_plain']))
        except w.Wrong as e:
            if str(e).startswith(('no line', 'not factorised')): raise Unsure(str(e)[:40])
            raise Wrong('a line that is not equal to the one before', str(e), 'v210worksweep.py, by SymPy')
        except Exception as e: raise Unsure('%s: %s' % (type(e).__name__, str(e)[:60]))

def false_line(row, deg=False):
    """a line of a Working, 'label: a = b = c': two sides next to each other that are plain numbers and not the same. None: nothing to say"""
    m = row.rsplit(': ', 1)[-1].strip()
    if '=' not in m or re.search(r'[<>?|]|!=|[a-z]{3,} [a-z]{2,}|\bor\b|,', m): return None
    vals = []
    for s in m.split('='):
        s = s.strip()
        if '...' in s or not s: vals.append(None); continue
        try: e = read(s); v = None if e.free_symbols else (s, [num(e)] + ([num(e.replace(lambda q: isinstance(q, (sp.sin, sp.cos, sp.tan)), lambda q: q.func(q.args[0] * sp.pi / 180)))] if e.has(sp.sin, sp.cos, sp.tan) or re.search('sin|cos|tan', s) and deg else []))
        except (Unsure, ZeroDivisionError, TypeError, ValueError, RecursionError): v = None
        vals.append(v)
    for l, r in zip(vals, vals[1:]):
        if not l or not r: continue
        # each number in it may be cut to the digits shown
        cut = max([mp.mpf(10) ** -len(d) for s in (l[0], r[0]) for d in re.findall(r'\.(\d+)', s)] or [0])
        big = max([1] + [abs(float(d)) for s in (l[0], r[0]) for d in re.findall(r'\d+\.?\d*', s) if len(d) < 15])
        if not any(abs(p - q) <= 1e-9 * (1 + abs(q)) + 20 * cut * big for p in l[1] for q in r[1]): return '%s is %s, %s is %s' % (l[0], mp.nstr(l[1][0], 9), r[0], mp.nstr(r[1][0], 9))
    return None
