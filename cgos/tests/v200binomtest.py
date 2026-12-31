#!/usr/bin/env python3
"""V200BINOM: binomial expansions line by line, a coefficient given, the letters filled in from memory, Distribution's plain rows.
    tests/v200binomtest.py [-v]                     COST_SIM=path: another build
1. random (a+bx)^n: n whole, negative and a fraction. The answer against SymPy's coefficients, and every line of the
   Working is worked out by this file's own reader: what is left and right of each =, the substituted line first;
2. random (p+qx+rx^2)(a+bx)^n with a letter in the front bracket, in b, in a or for n, one coefficient given: the letter
   against SymPy's solutions, every way of making the power, and their sum;
3. from HOME: the same in Calculate's form and in Solve a Question, nothing past the edge (normal, Large Text, Full Screen, Dark);
4. SolveN and Solve name the letters filled in from memory (+ on only);
5. Distribution > TOOLS: Mean and Variance, When to Use It, Approximations, no blanks; + off: none of them.
Prints 'passed N of M'."""
import glob, os, random, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path += glob.glob(os.path.expanduser('~/dev/cg100/venv/lib/python3*/site-packages'))
import sympy as sp
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
x, K = sp.symbols('x K')
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def cas(cmds):
    """[(answer, [Working rows])] for commands typed in Calculate"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_WORKROWS='1', SIM_LOWER='0')
    p = subprocess.run([SIM, '--cas'] + cmds, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=300, env=e)
    out = []
    for l in p.stderr.decode('latin-1').split('\n'):
        if l.startswith('    | '): out[-1][1].append(l[6:])
        elif l and not l.startswith('    '): out.append((l, []))
    assert len(out) == len(cmds), (len(out), len(cmds))
    return out

#--- the reader: a line as it is drawn, worked out exactly
SUP = {'\xe5' + chr(0xc0 + i): i for i in range(10)}
class Bad(Exception): pass
def value(s):
    s = s.replace('\x87', '-').replace('\x99', '-').replace(' ', '')
    pos = [0]
    def peek(): return s[pos[0]] if pos[0] < len(s) else ''
    def expr():
        v = term()
        while peek() in ('+', '-'):
            if s.startswith('+...', pos[0]): pos[0] += 4; break
            c = peek(); pos[0] += 1
            t = term()
            v = v + t if c == '+' else v - t
        return v
    def term():
        if peek() == '-': pos[0] += 1; return -term()
        v = power()
        while True:
            c = peek()
            if c == '\xa9': pos[0] += 1; v = v * power()
            elif c == '\xb9': pos[0] += 1; v = v / power()
            elif c and (c.isdigit() or c in '(xKN\x90\x86'): v = v * power()
            else: return v
    def power():
        c = peek()
        if c.isdigit():
            m = re.match(r'\d+', s[pos[0]:]).group(0); pos[0] += len(m)
            v = sp.Integer(m)
            if peek() == '\x1c':                    # nCr
                pos[0] += 1
                m = re.match(r'\d+', s[pos[0]:]).group(0); pos[0] += len(m)
                v = sp.binomial(v, int(m))
        elif c == '(':
            pos[0] += 1; v = expr()
            if peek() == ',': pos[0] += 1; v = sp.root(expr(), v)      # the cube root of 4: (3,4)
            if peek() != ')': raise Bad(s, pos[0])
            pos[0] += 1
        elif c == '\x86': pos[0] += 1; return sp.sqrt(power())
        elif c in ('\x90', 'x'): pos[0] += 1; v = x
        elif c in ('K', 'N'): pos[0] += 1; v = K
        else: raise Bad(s, pos[0])
        while True:
            c = peek()
            if c == '!': pos[0] += 1; v = sp.factorial(v)
            elif s[pos[0]:pos[0] + 2] in SUP: v = v ** SUP[s[pos[0]:pos[0] + 2]]; pos[0] += 2
            elif c == '^':
                pos[0] += 1
                v = v ** power()
            else: return v
    v = expr()
    if pos[0] != len(s): raise Bad(s, pos[0])
    return v
def same(a, b):
    d = sp.expand(a - b)
    return d == 0 or sp.simplify(d) == 0
num = lambda q: str(q.p) if q.q == 1 else '((%d)/(%d))' % (q.p, q.q)
def lin(a, b, s='x'):
    """a+bx as it is typed"""
    t = '' if a == 0 else num(a)
    if b != 0: t += ('-' if b < 0 else '+' if t else '') + ('' if abs(b) == 1 else num(abs(b))) + s
    return t
Q = lambda p, q=1: sp.Rational(p, q)

# 1. expansions
R = random.Random(200)
def a_case(kind):
    b = Q(R.choice([-1, 1]) * R.randint(1, 7))
    if kind == 'whole': return Q(R.choice([-1, 1, 1, 1]) * R.randint(1, 5)), b, Q(R.randint(2, 12)), R.randint(2, 6)
    if kind == 'negative': return Q(R.randint(1, 5)), b, Q(-R.randint(1, 5)), R.randint(2, 5)
    q = R.choice([2, 2, 3])
    n = Q(R.choice([k for k in range(-5, 6) if k % q]), q)
    a = Q(R.choice([1, 1, 4, 9, 16, 25] if q == 2 else [1, 1, 8, 27]))
    if R.random() < .15: a = Q(R.choice([2, 3, 5]))          # a root that stays: 2^(1/2)
    if R.random() < .2: b = b / R.choice([2, 3])
    return a, b, n, R.randint(2, 5)
CASES = [a_case(k) for k in ['whole'] * 80 + ['negative'] * 80 + ['fraction'] * 80]
CASES += [(Q(2), Q(3), Q(5), 3), (Q(1), Q(-5), Q(7), 3), (Q(2), Q(3), Q(-2), 3), (Q(4), Q(-3), Q(1, 2), 4)]
got = cas(['binomial((%s)^(%s),x,%d)' % (lin(a, b), '(%d)/(%d)' % (n.p, n.q) if n.q > 1 else n, t - 1) for a, b, n, t in CASES])       # (CRITCALCFIX: the command's number is the highest power: t terms go to x^(t-1))
def series(a, b, n, t):
    top = min(t - 1, int(n)) if n.is_integer and n > 0 else t - 1
    return sum(sp.binomial(n, k) * a ** (n - k) * b ** k * x ** k for k in range(top + 1))
for (a, b, n, t), (ans, work) in zip(CASES, got):
    name = '(%s)^%s, %d terms' % (lin(a, b), n, t)
    want, whole, why = series(a, b, n, t), n.is_integer and n > 0, []
    u = b * x / a
    try:
        shown = ans if whole else ans.strip('{}').rsplit(',', 1)[0]
        full = series(a, b, n, int(n) + 1) if whole else want
        if not same(value(shown.replace('+...', '')), want): why.append('answer ' + ans)
        if not whole:                                       # |x| < |a/b|
            m = re.fullmatch(r'\(\x90\)<(.*)', ans.strip('{}').rsplit(',', 1)[1])
            if not m or value(m.group(1)) != abs(a / b): why.append('range ' + ans)
        sums = subs = 0
        now = want                                          # what the lines are equal to now
        for l in work:
            if l.startswith('Expand') or l.startswith('n is not'): continue
            if l.startswith('Valid while'):
                if not same(value(l.split('|')[1]), u) or value(l.rsplit('<', 1)[1]) != abs(a / b): why.append(repr(l))
                continue
            if l.startswith('All '):
                if not same(value(l.split(': ', 1)[1]), full) or int(l.split()[1]) != int(n) + 1: why.append(repr(l))
                continue
            if l.startswith('Multiply by'):
                if not same(value(l[12:].rstrip(':')), a ** n): why.append(repr(l))
                now = want
                continue
            if l.startswith('Take out the factor: '):
                left, right = l[21:].split(' = ')
                if not same(value(left).subs(x, a / b / 7), value(right).subs(x, a / b / 7)): why.append(repr(l))
                now = None
                continue
            sides = [s for s in l.split(' = ') if s]
            if l.startswith('= '): sides = [l[2:]]
            elif now is None and 'x' not in l and '\x90' not in l:      # 2^-2 = 1/4
                if not same(value(sides[0]), a ** n) or not same(value(sides[1]), a ** n): why.append(repr(l))
                continue
            else:                                           # (1+u)^n = 1+nu+...
                if not same(value(sides[0]).subs(x, a / b / 7), ((1 + u) ** n).subs(x, a / b / 7)): why.append(repr(l))
                now = series(Q(1), b / a, n, t)
                sides = sides[1:]
            for s in sides:
                sums += 1
                if '\x1c' in s or re.search(r'\)[(\x90]', s): subs += 1
                if not same(value(s), now): why.append('%r is not %s' % (s, now))
        if sums < 2: why.append('only %d lines' % sums)
        if not subs: why.append('no substituted line')
    except (Bad, IndexError, ValueError, TypeError) as e: why.append('unread: %r %r' % (e, work))
    check(name, not why, '; '.join(why)[:600])

# 2. a coefficient given
def coef_case(kind):
    while True:
        n, r = R.randint(3, 9), R.randint(1, 4)
        a, b = Q(R.randint(1, 4)), Q(R.choice([-1, 1]) * R.randint(1, 6))
        p, q, s = Q(R.choice([-1, 1, 1]) * R.randint(1, 6)), Q(R.choice([-1, 1]) * R.randint(1, 6)), Q(0)
        if R.random() < .3: s = Q(R.choice([-1, 1]) * R.randint(1, 4))
        k = Q(R.choice([-1, 1]) * R.randint(1, 9), R.choice([1, 1, 2, 5]))
        front, inner, top = [p, q, s], [a, b], Q(n)
        if kind == 'front': front[R.randint(0, 2 if s else 1)] = K
        elif kind == 'b': inner[1] = K; front = [p, q, Q(0)] if R.random() < .4 else [Q(1), Q(0), Q(0)]; k = Q(k.p); r = min(r, 3)
        elif kind == 'a':
            inner[0] = K; front = [Q(1), Q(0), Q(0)]; r = n - R.randint(1, 3); k = Q(k.p)
            if r < 1: continue
        elif kind == 'n': front = [Q(1), Q(0), Q(0)]; top = K; inner[0] = Q(1); r = R.randint(1, 3); k = Q(n)
        if r > n + 2: continue
        def coef(v):
            fr, i, t = [sp.sympify(c).subs(K, v) for c in front], [sp.sympify(c).subs(K, v) for c in inner], n
            return sum(fr[j] * sp.binomial(t, r - j) * i[0] ** (t - r + j) * i[1] ** (r - j) for j in range(3) if 0 <= r - j <= t)
        w = sp.expand(coef(k))
        if w == 0 or abs(w.p) > 10 ** 7: continue
        sym = coef(K) if kind != 'n' else None
        if kind != 'n' and not sp.sympify(sym).has(K): continue
        return kind, front, inner, top, r, w, sym
def side(a, b, s=''):
    A, B = (c if c == K else num(c) for c in (a, b))
    return '%s%s%sx' % (A, '+' if b == K or b > 0 else '', 'K*' if b == K else '-' if b == -1 else '' if b == 1 else B)
def typed(c):
    kind, f, i, top, r, w, _ = c
    t = '(%s)^(%s)' % (side(*i), 'N' if kind == 'n' else top)
    fr = '' if f[1:] == [0, 0] and f[0] == 1 else '(%s' % side(f[0], f[1]) + ('' if f[2] == 0 else '+K*x^(2)' if f[2] == K else '%s%sx^(2)' % ('+' if f[2] > 0 else '', num(f[2]))) + ')*'
    return 'binterm(%s%s,%d,%s)' % (fr, t, r, num(w))
COEF = [coef_case(k) for k in ['front'] * 60 + ['b'] * 30 + ['a'] * 15 + ['n'] * 15]
for c, (ans, work) in zip(COEF, cas([typed(c) for c in COEF])):
    kind, front, inner, top, r, w, sym = c
    why = []
    try:
        if kind == 'n':
            sols = [t for t in range(1, 101) if sp.binomial(t, r) * inner[1] ** r == w]
        else: sols = [s for s in sp.solve(sp.Eq(sym, w), K) if s.is_real]
        have = [value(t.split('=', 1)[1]) for t in ans.strip('{}').split(',')]
        if len(have) != len(sols) or any(min(abs(sp.N(h - s, 30)) for h in have) > 1e-20 for s in sols): why.append('%r, SymPy %s' % (ans, sols))
        if kind != 'n':
            ways = [l for l in work if re.search(r' = .*', l) and '\xa9' in l and 'term:' not in l and 'Coef' not in l]
            tot = sp.Integer(0)
            for l in ways:
                a_, b_ = l.split(' = ')
                if not same(value(a_), value(b_)): why.append(repr(l))
                tot += value(b_)
            terms = [l.split(': ', 1)[1] for l in work if ' term: ' in l]
            for l in terms:
                parts = l.split(' = ')
                if any(not same(value(parts[0]), value(q)) for q in parts[1:]): why.append(repr(l))
            if re.search('(Every|The one) way of making', ' '.join(work)):
                need = [j for j in range(3) if front[j] != 0 and 0 <= r - j <= top]
                if len(ways) != len(need) or not same(tot, sym * x ** r): why.append('ways %r' % ways)
            elif front[1:] != [0, 0]: why.append('the ways are not listed')
            eq = [l for l in work if l.startswith('Coefficient: ')]
            l_, r_ = eq[0][13:].split(' = ')
            if not same(value(l_) - value(r_), sym - w): why.append(repr(eq))
    except (Bad, IndexError, ValueError, TypeError) as e: why.append('unread: %r %r %r' % (e, ans, work))
    check(typed(c), not why, '; '.join(why)[:600])

#--- from HOME
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
WORD = lambda w: ' '.join(LET[c] for c in w.upper())
KEY = dict(zip('x+-*:()^=_;,.<>', 'XTT PLUS MINUS MUL DIV LPAR RPAR POW SHIFT_LPAR DOWN EXE COMMA DOT LEFT RIGHT'.split()))
def T(s):
    """1-9 x + - ( ) ^ and K, A, B... as they are typed"""
    return ' '.join(c if c.isdigit() else KEY[c].replace('_', ' ') if c in KEY else 'ALPHA ' + LET[c] for c in s)
def frames(keys, env={}):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_FIELDLOG='1', SIM_LOWER='0')
    e.update(env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=240, env=e)
    out = []
    for part in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1')):
        out.append([(k, int(a), int(b), re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), t)) for k, a, b, t in re.findall(r'^(TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', part, re.M)])
    return out, p.stdout
def rows(f):
    """a screen's rows, top to bottom, spaces left out"""
    by = {}
    for _, a, b, t in f: by.setdefault(b, []).append((a, t))
    # (nCr is a column in brackets: written 7C1 here)
    return [re.sub(r'\(?\[\[(\w+)\]\[(\w+)\]\]\)?', '\\1\x1c\\2', ''.join(t for _, t in sorted(by[b], key=lambda q: q[0])).replace(' ', '')) for b in sorted(by)]
def walk(keys, pages=5, env={}, by='PGDOWN'):
    """a page read to its end: its rows, and whether a row runs past the edge (the blue mark at the right)"""
    if by == 'DOWN': pages = 16                                         # (Solve a Question's answers scroll a row at a time)
    fr, ppm = frames(keys + (' ' + by) * pages, env)
    seen = []
    for f in fr[-pages - 1:]: seen += [r for r in rows(f) if r not in seen]
    return seen, cut(ppm) or cut(frames(keys, env)[1])
def cut(ppm):
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(ppm)).convert('RGB')
    return any(im.getpixel((c, r)) == (0, 0, 255) for r in range(48, im.height - 26) for c in range(358, im.width))
FORM = '1 SHIFT CATALOG ' + WORD('binomial') + ' EXE '                  # Calculate > search > Binomial Expansion
QX = '0 ' + WORD('binomial expansion') + ' EXE '                        # HOME > Solve a Question > its type
QK = '0 ' + WORD('coefficient of x') + ' EXE '
print('expansions and coefficients: %d of %d' % (passed, total))
if __name__ == '__main__' and '--maths' in sys.argv: sys.exit()

# 3. from HOME
B7, B2 = T('(1-5x)^7>;'), T('(2+3x)^-2>;')
def has(name, got, want, env=''):
    r, over = got
    j = [q.replace('\x87', '-') for q in r]                              # (Solve a Question writes letters small)
    for w in want: check('%s: %r' % (name, w), any(w.lower() in q.lower() for q in j), j)
    check('%s: nothing past the edge' % name, not over)
W7 = ['=1+7\x1c1(-5\x90)+7\x1c2(-5\x90)', '+7\x1c3(-5\x90)', '=1+7\xa9(-5\x90)+21\xa925\x90', '=1-35\x90+525\x90\xe5\xc2-4375\x90']
W2 = ['Takeoutthefactor:(2+3\x90)', '1+(-2)(', 'Validwhile|', 'nisnotapositivewholenumber']
jobs = [
    ('Calculate, (1-5x)^7', FORM + B7 + ' ' + T('4;') + ' NEXTTAB TOOLS 1', W7),
    ('Calculate, (2+3x)^-2', FORM + B2 + ' ' + T('3;') + ' NEXTTAB TOOLS 1', W2),
    ('Solve a Question, (1-5x)^7', QX + B7 + ' ' + T('4;') + ' NEXTTAB', W7),
    ('Solve a Question, (2+3x)^-2', QX + B2 + ' ' + T('3;') + ' NEXTTAB', W2),
    ('Calculate, (3+kx)(1-5x)^7', FORM + B7 + ' EXE ' + T('2;1477;3+Kx;') + ' NEXTTAB TOOLS 1',
     ['Everywayofmaking', '3\xa9525\x90\xe5\xc2=1575\x90', 'k\x90\xa9(-35\x90)=-35k\x90', '1575-35k=1477', '-35k=-98']),
    ('Solve a Question, (3+kx)(1-5x)^7', QK + B7 + ' ' + T('3+Kx;2;1477;') + ' NEXTTAB',
     ['Coefficientgiven:findtheletter', '3\xa9525\x90\xe5\xc2=1575\x90', 'k\x90\xa9(-35\x90)=-35k\x90', '1575-35k=1477', '-35k=-98']),
    ('Solve a Question, (2+kx)^5, two answers', QK + T('(2+Kx)^5>;;2;720;') + ' NEXTTAB', ['K=-3orK=3']),
    ('Solve a Question, (1+3x)^n', QK + T('(1+3x)^N>;;2;189;') + ' NEXTTAB', ['SoN(N-1)=42', 'TryN=7:']),
]
VIEWS = [('', {}), (', Large Text', {'SIM_LARGE': '1'}), (', Full Screen', {'SIM_FULL': '1'}), (', Dark', {'SIM_THEME': 'Dark'})]
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(lambda j: walk(j[0][1], env=j[1][1], by='DOWN' if j[0][0].startswith('Solve') else 'PGDOWN'), [(j, v) for j in jobs for v in VIEWS]))
for (j, v), r in zip([(j, v) for j in jobs for v in VIEWS], res): has(j[0] + v[0], r, j[2] if v[0] != ', Full Screen' else [])

r, _ = walk(FORM + B7 + ' EXE ' + T('2;1477;3+Kx;') + ' NEXTTAB TOOLS 1', 0, {'SIM_LOWER': '1'})
check('Small letters: the question above the Working says 3+kx', any('3+k\x90' in q for q in r), r)

# 4. the letters filled in from memory
SN = '1 SHIFT CATALOG ' + WORD('solven') + ' EXE '
def note(keys, env):
    f, _ = frames(keys, env)
    return [t for t in rows(f[-1]) if t.startswith('with')]
E1 = SN + T('(3+Kx)(35x)=1477x') + ' SQUARE COMMA ALPHA LPAR EXE EXE BACK'
E2 = SN + T('AK+Bx=7,K') + ' EXE EXE BACK'
E4 = SN + T('AK+Bx+C=7,K') + ' EXE EXE BACK'
V3 = {'SIM_X': '6.591234567', 'SIM_VARS': 'A=2.123456789,B=0.3333333333,C=1.414213562'}
SV = '1 SHIFT CATALOG ' + WORD('solve') + ' DOWN EXE '
for name, keys, env, want in [
    ('SolveN((3+kx)(35x)=1477x^2,k), x 6.59', E1, {'SIM_X': '6.59'}, ['withx=6.59']),
    ('the same, small letters', E1, {'SIM_X': '6.59', 'SIM_LOWER': '1'}, ['withx=6.59']),
    ('the same in Dark', E1, {'SIM_X': '6.59', 'SIM_THEME': 'Dark'}, ['withx=6.59']),
    ('the same, Large Text', E1, {'SIM_X': '6.59', 'SIM_LARGE': '1'}, ['withx=6.59']),
    ('two letters side by side', E2, {'SIM_X': '6.59', 'SIM_VARS': 'A=2,B=0.5'}, ['withA=2,B=0.5,x=6.59']),
    ('no room for four numbers', E4, V3, ['withA,B,Candxfrommemory']),
    ('x never stored is 0', SN + T('2K+x=7,K') + ' EXE EXE BACK', {}, ['withx=0']),
    ('no other letter: no line', SN + T('2K+1=7,K') + ' EXE EXE BACK', {'SIM_X': '6.59'}, []),
    ('Solve(x^2=A,1)', SV + 'XTT SQUARE ' + T('=A>1;'), {'SIM_VARS': 'A=2'}, ['withA=2']),
]:
    got_ = [n.replace('\x87', '-') for n in note(keys, env)]
    check('with ...: ' + name, got_ == want, got_)

# 5. Distribution > TOOLS
def num_keys(*v): return ' '.join(T(q) + ' EXE' for q in v)
DB = 'HOME 3 OK DOWN DOWN DOWN %s TOOLS'
DN = 'HOME 3 DOWN OK DOWN DOWN DOWN %s TOOLS'
DP = 'HOME 3 DOWN DOWN OK DOWN DOWN DOWN %s TOOLS'
DG = 'HOME 3 DOWN DOWN DOWN OK DOWN DOWN DOWN %s TOOLS'
def menu(keys, env={}):
    """the rows of the TOOLS popup, scrolled to its end"""
    f, _ = frames(keys + ' UP', env)
    out = []
    for q in f[-2:]: out += [t for t in rows(q) if t not in out]
    return out
MV, WU, AP = 'MeanandVariance', 'WhentoUseIt', 'Approximations'
for name, keys, want in [
    ('Binomial(20, 0.3)', DB % num_keys('20', '0.3'), {MV: 1, WU: 1, AP: 1}),
    ('Binomial(10, 0.3)', DB % num_keys('10', '0.3'), {MV: 1, WU: 1, AP: 0}),
    ('Binomial(100, 0.03)', DB % num_keys('100', '0.03'), {MV: 1, WU: 1, AP: 1}),
    ('Normal', DN % num_keys('0', '50', '4'), {MV: 1, WU: 1, AP: 0}),
    ('Poisson', DP % num_keys('2.5'), {MV: 1, WU: 1, AP: 0}),
    ('Geometric', DG % num_keys('0.2'), {MV: 1, WU: 1, AP: 0}),
]:
    m = menu(keys)
    for w, there in want.items(): check('%s TOOLS, %s %s' % (name, w, 'there' if there else 'not there'), any(w in t for t in m) == bool(there), m)
    check('%s TOOLS: no Conditions' % name, not any('Conditions' in t for t in m), m)
    off = menu(keys, {'SIM_VANILLA': '1'})
    check('%s TOOLS, + off: none of them' % name, not any(w in t for w in (MV, WU, AP) for t in off), off)
L_, S2 = '\xe6\x4a', '\xe5\xc2'
MU, SG = '\xe6\x4b', '\xe6\x51'
import math
def page(name, keys, want, pages=5):
    for v, env in VIEWS:
        r, over = walk(keys, pages, env)
        whole = ''.join(r).replace('\x87', '-')
        if v != ', Full Screen':
            for w in want: check('%s%s: %r' % (name, v, w), w.replace(' ', '') in whole, whole[:900])
        check('%s%s: no blanks' % (name, v), '__' not in whole, whole[:300])
        check('%s%s: nothing past the edge' % (name, v), not over)
def g(q): return '%.6g' % q
def fr(*v): return tuple(g(q) for q in v)
# (the values worked out here: np, np(1-p), 1/p, (1-p)/p^2, and their roots)
n_, p_ = 20, F('0.3')
page('Binomial, Mean and Variance', DB % num_keys('20', '0.3') + ' DOWN OK',
     ['Mean=np=20\xa90.3=%s' % g(n_ * p_), 'Variance=np(1-p)=20\xa90.3\xa90.7=%s' % g(n_ * p_ * (1 - p_)), '=%s' % g(math.sqrt(n_ * p_ * (1 - p_))), '1-p=variance\xb9mean', 'n=mean\xb9p'])
page('Binomial, When to Use It', DB % num_keys('20', '0.3') + ' DOWN DOWN OK',
     ['The number of trials is fixed at 20', 'success or failure', 'independent', 'the same every time: p = 0.3', 'Seeds are planted', 'The number of seeds planted is fixed', 'the same for every seed', 'may affect each other'])
page('Binomial, Approximations by Normal', DB % num_keys('50', '0.4') + ' UP OK', ['np = 20 and n(1-p) = 30', 'N(20, 12)', 'Continuity correction'], 1)
page('Binomial, Approximations by Poisson', DB % num_keys('100', '0.03') + ' UP OK', ['n is large and p is small', 'Po(3)'], 1)
page('Normal, Mean and Variance', DN % num_keys('0', '50', '4') + ' DOWN DOWN DOWN OK',
     ['Mean = ' + MU + ' = 50', 'Variance = ' + SG + S2 + ' = 4' + S2 + ' = 16', 'Standard deviation = ' + SG + ' = 4', 'inflection: 46 and 54', '42 to 58', '38 to 62', 'P(X=a) = 0'])
page('Normal, When to Use It', DN % num_keys('0', '50', '4') + ' DOWN DOWN DOWN DOWN OK', ['can take any value', 'symmetrical', '38 to 62', 'X is the height of a plant', 'Height is continuous'])
page('Poisson, Mean and Variance', DP % num_keys('2.5') + ' DOWN OK', ['Mean = ' + L_ + ' = 2.5', 'the same as the mean', '=%s' % g(math.sqrt(2.5))], 2)
page('Poisson, When to Use It', DP % num_keys('2.5') + ' DOWN DOWN OK', ['one at a time, at random', 'the same at 2.5', 'calls to an office in an hour', 'Some hours are busier'])
page('Geometric, Mean and Variance', DG % num_keys('0.2') + ' DOWN OK', ['(1)\xb9(0.2)=%s' % g(1 / .2), '(0.8)\xb9(0.2' + S2 + ')=%s' % g(.8 / .04), '=%s' % g(math.sqrt(20)), 'Most likely value: X = 1'], 2)
page('Geometric, When to Use It', DG % num_keys('0.2') + ' DOWN DOWN OK', ['until the first success', 'rolls of a dice until the first 6', 'gets better with practice'])
print('passed %d of %d' % (passed, total))
