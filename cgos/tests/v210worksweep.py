#!/usr/bin/env python3
"""v210work: 675 random sums: every line of their Working against the one before it, by CG100+'s own check (cas_verify, through
verify( ) and by SymPy, which knows nothing of the calculator's. A sum without lines counts as wrong where one is due.

    tests/v210worksweep.py [-v] [seed]"""
import os, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')
sys.path.append(os.path.expanduser('~/dev/cg100/venv/lib/python3.12/site-packages'))
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication
from v210worklib import run, readable
VERB = '-v' in sys.argv
R = random.Random(int(next((a for a in sys.argv[1:] if a.isdigit()), 210)))
x, u = sp.symbols('x u')
nz = lambda a, b: R.choice([i for i in range(a, b + 1) if i])
pm = lambda n: ('+%d' % n if n > 0 else '-%d' % -n) if n else ''
def co(n): return '' if n == 1 else '-' if n == -1 else str(n)
lin = lambda a, b: co(a) + 'x' + pm(b)
def quad(a, b, c): return co(a) + 'x^(2)' + (('+' if b > 0 else '-') + co(abs(b)) + 'x' if b else '') + pm(c)
def poly(*c):                       # from the highest power down
    s, n = '', len(c) - 1
    for i, k in enumerate(c):
        p = n - i
        if k: s += ('+' if k > 0 and s else '-' if k < 0 else '') + ('' if abs(k) == 1 and p else str(abs(k))) + ('x^(%d)' % p if p > 1 else 'x' if p else '')
    return s

def sums():
    J = []
    def add(kind, n, f):
        seen = set()
        while len(seen) < n:
            s = f()
            if s and s not in seen: seen.add(s); J.append((kind, s))
    add('eq', 40, lambda: 'solve(%s=%d)' % (lin(nz(-9, 9), nz(-20, 20)), R.randint(-30, 30)))
    def two():
        a, c = nz(-9, 9), nz(-9, 9)
        return a != c and 'solve(%s=%s)' % (lin(a, nz(-20, 20)), lin(c, nz(-20, 20)))
    add('eq', 35, two)
    add('eq', 25, lambda: 'solve(%d(%s)=%d)' % (R.randint(2, 9), lin(nz(-5, 5), nz(-9, 9)), nz(-40, 40)))
    add('eq', 20, lambda: 'solve((%s)/(%d)=%d)' % (lin(nz(-5, 5), nz(-9, 9)), R.randint(2, 9), nz(-9, 9)))
    add('eq', 15, lambda: 'solve(x/%d+x/%d=%d)' % (R.randint(2, 6), R.randint(2, 6), nz(-9, 9)))
    add('ineq', 35, lambda: 'solve(%s%s%d)' % (lin(nz(-9, 9), nz(-20, 20)), R.choice('<>'), R.randint(-30, 30)))
    def q():
        p, r, a = nz(-9, 9), nz(-9, 9), R.choice([1, 1, 1, 2, 3])
        return 'solve(%s=0)' % quad(a, -a * p - r, p * r)
    add('eq', 40, q)
    add('eq', 25, lambda: 'solve(%s=%s)' % (quad(1, nz(-9, 9), nz(-12, 12)), lin(nz(-5, 5), nz(-9, 9))))
    add('eq', 15, lambda: 'solve(%s=%d)' % (quad(R.randint(1, 4), 0, R.randint(-9, 9)), R.randint(10, 40)))
    add('root', 15, lambda: 'solve(sqrt(%s)=%d)' % (lin(nz(-5, 5), nz(-9, 9)), R.randint(1, 9)))
    add('over', 15, lambda: 'solve((%d)/(%s)=%d)' % (nz(-9, 9), lin(nz(-5, 5), nz(-9, 9)), nz(-9, 9)))
    add('same', 25, lambda: 'expand((%s)(%s))' % (lin(nz(-5, 5), nz(-9, 9)), lin(nz(-5, 5), nz(-9, 9))))
    add('same', 10, lambda: 'expand((%s)^(2))' % lin(nz(-5, 5), nz(-9, 9)))
    add('same', 10, lambda: 'expand((%s)(%s)(%s))' % tuple(lin(1, nz(-6, 6)) for _ in range(3)))
    add('same', 10, lambda: 'expand(%d(%s)%s(%s))' % (R.randint(2, 9), lin(nz(-5, 5), nz(-9, 9)), pm(nz(2, 9)), lin(nz(-5, 5), nz(-9, 9))))
    def f2():
        a, b, c, d = R.randint(1, 4), nz(-7, 7), R.randint(1, 3), nz(-7, 7)
        return 'factor(%s)' % quad(a * c, a * d + b * c, b * d)
    add('same', 45, f2)
    def f3():
        k, p, q_, r = R.choice([1, 1, 2]), nz(-4, 4), nz(-4, 4), nz(-4, 4)
        return 'factor(%s)' % poly(k, k * p + q_, p * q_ + k * r + 0, q_ * r) if False else 'factor(%s)' % poly(1, -(p + q_ + r), p * q_ + q_ * r + p * r, -p * q_ * r)
    add('same', 25, f3)
    add('same', 25, lambda: 'compsq(%s)' % quad(R.choice([1, 1, 2, 3, -1, -2]), nz(-9, 9), R.randint(-9, 9)))
    def can():
        a, b, c = nz(-7, 7), nz(-7, 7), nz(-7, 7)
        return b != c and a != b and a != c and 'simplify((%s)/(%s))' % (quad(1, a + b, a * b), quad(1, a + c, a * c))
    add('same', 20, can)
    def pf():
        a, b = nz(-7, 7), nz(-7, 7)
        c = R.randint(1, 3)
        n = R.choice([(0, R.randint(1, 9)), (R.randint(1, 5), nz(-9, 9))])
        if n[0] and (n[1] == a * n[0] or n[1] * c == b * n[0]): return None     # (it cancels: one bracket is left)
        return b != a * c and 'partfrac((%s)/((%s)(%s)))' % (lin(*n) if n[0] else n[1], lin(1, a), lin(c, b))
    add('pf', 20, pf)
    fn = lambda: R.choice(['sin(%s)', 'cos(%s)', 'e^(%s)', 'ln(%s)', '(%s)^(%d)' % ('%s', R.randint(3, 7))])
    add('diff', 15, lambda: 'diff(%s)' % poly(*[R.randint(-9, 9) for _ in range(4)], 0) )
    add('diff', 25, lambda: 'diff(%s)' % (fn() % lin(R.randint(2, 6), nz(-9, 9))))
    add('diff', 15, lambda: 'diff(%s)' % (fn() % ('x^(2)' + pm(R.randint(1, 9)))))
    add('diff', 20, lambda: 'diff(x^(%d)*%s)' % (R.randint(2, 6), R.choice(['sin(x)', 'cos(x)', 'e^(x)', 'ln(x)', 'e^(3x)'])))
    add('diff', 15, lambda: 'diff((%s)/(%s))' % (R.choice(['x', 'x^(2)', 'sin(x)', 'e^(x)']), lin(R.randint(1, 5), nz(-9, 9))))
    add('int', 15, lambda: 'integrate(%s)' % poly(*[R.randint(-9, 9) for _ in range(4)]))
    add('int', 20, lambda: 'integrate(%s*%s)' % (R.choice(['x', 'x^(2)', '(x+1)', '(2x-3)']), R.choice(['e^(x)', 'e^(2x)', 'sin(x)', 'cos(3x)', 'sin(2x)'])))
    # v210work (d): a rule inside a sum, functions of ax+b, powers of a number, a quadratic in sin or cos
    add('diff', 20, lambda: 'diff(%s+%s)' % (R.choice(['x^(2)*sin(x)', 'x*e^(2x)', '(2x+1)^(4)', 'sin(3x)', 'x/(x+2)', 'x^(3)*ln(x)', '(x^(2)+1)^(3)']), poly(nz(-9, 9), nz(-9, 9), 0)))
    add('int', 25, lambda: 'integrate(%s)' % (R.choice(['cos(%s)', 'sin(%s)', 'e^(%s)', '1/(%s)', '(%s)^(4)', 'sqrt(%s)']) % lin(R.randint(2, 7), nz(-9, 9))))
    add('exp', 20, lambda: 'solve(%d^(%s)=%d)' % (R.randint(2, 9), lin(R.choice([1, 1, 2, 3]), nz(-6, 6)), R.randint(10, 99)))
    def tq():
        a, p, r = R.randint(1, 3), nz(-3, 3), R.choice([-1, 1])
        return trigq(a, -a * r - p, p * r)
    def trigq(a, b, c):
        f = R.choice(['sin(x)', 'cos(x)'])
        return 'trigsolve(%s%s^(2)%s%s=0,x,0,360)' % (co(a), f, ('+' if b > 0 else '-') + (str(abs(b)) if abs(b) > 1 else '') + f if b else '', pm(c))
    add('trig', 15, tq)
    return J

def sym(t):
    t = t.replace('~', '-').replace('^', '**').replace('≤', '<=').replace('×', '*')
    t = re.sub(r'(?<=[0-9x)uABC])(?=(sin|cos|tan|ln|e\b|e\*|sqrt|x|u|\())', '*', t)
    t = re.sub(r'(?<=\))(?=[0-9xuABC])', '*', t)
    t = re.sub(r'(?<![a-z])e(?![a-z])', 'E', t)
    return parse_expr(t, local_dict={'x': x, 'u': u, 'ln': sp.log, 'abs': lambda q: sp.sqrt(q ** 2), 'E': sp.E, 'A': sp.Symbol('A'), 'B': sp.Symbol('B'), 'C': sp.Symbol('C')}, transformations=standard_transformations)
PTS = [sp.Rational(37, 100), sp.Rational(129, 100), sp.Rational(271, 100), sp.Rational(-83, 100)]
def equal(a, b):
    good = 0
    for p in PTS:
        try: va, vb = complex(a.subs(x, p).evalf()), complex(b.subs(x, p).evalf())
        except TypeError: continue
        if abs(va - vb) > 1e-8 * (1 + abs(vb)): return False
        good += 1
    return good > 1

class Wrong(Exception): pass
ASK = []                            # (the sum, L, R) for verify(
def same(job, a, b, ta, tb):
    if not equal(a, b): raise Wrong('%s is not %s' % (ta, tb))
    ASK.append((job, ta, tb))
def math_of(row): return row.rsplit(': ', 1)[-1].strip()

def plain_rows(rows):
    """d/dx in front of brackets as "d/dx of "; the rule itself (u dv/dx + v du/dx) is no line to check"""
    out = []
    for r in rows:
        if '((dv)/(dx))' in r or '((du)/(dx))' in r: continue
        if r.startswith('((d)/(dx))('):
            d = 0
            for j in range(10, len(r)):
                d += (r[j] == '(') - (r[j] == ')')
                if not d: break
            r = 'd/dx of ' + r[11:j] + r[j + 1:]
        out.append(r)
    return out
def eq_side(t):
    l, r = t.split('=')
    return l.strip(), r.strip()
def check(job, kind, arg, rows, ans):
    if not rows: raise Wrong('no lines')
    n = 0
    rows = plain_rows(rows)
    if kind in ('eq', 'root', 'over'):
        l, r = eq_side(arg)
        prev = '(%s)-(%s)' % (l, r)
        roots = set(sp.solve(sym(l) - sym(r), x)) if kind != 'eq' else set(sp.roots(sp.numer(sp.together(sym(l) - sym(r))), x))
        for row in rows:
            m = math_of(row)
            if row.startswith('b^2-4ac') or '=' not in m or 'real roots' in m: continue
            if ' or ' in m or '±' in m:
                parts = m.split(' or ')
                got = set()
                for p in parts:
                    a, b = eq_side(p)
                    for s in ('+', '-') if '±' in b else ('',):
                        bb = b.replace('±', s, 1).lstrip('+') if s else b
                        got |= set(sp.solve(sym(a) - sym(bb), x))
                if {sp.nsimplify(sp.simplify(g - h)) for g in got for h in [0]} and not all(any(sp.simplify(g - h) == 0 for h in roots) for g in got) or len(got) != len(roots): raise Wrong(row)
                n += 1; continue
            a, b = eq_side(m)
            now = '(%s)-(%s)' % (a, b)
            F, G = sym(prev), sym(now)
            if kind == 'root' or sp.degree(sp.numer(sp.together(F)), x) != sp.degree(G, x) or kind == 'over' and n == 0:
                if not all(sp.simplify(G.subs(x, g)) == 0 for g in roots): raise Wrong(row)
            else:
                k = sp.Rational(11, 7)
                fk, gk = F.subs(x, k), G.subs(x, k)
                same(job, F * gk, G * fk, '(%s)*(%s)' % (prev, gk), '(%s)*(%s)' % (now, fk))
            prev = now; n += 1
    elif kind == 'ineq':
        op = '<' if '<' in arg else '>'
        want = sp.solve_univariate_inequality(sp.Rel(sym(arg.split(op)[0]), sym(arg.split(op)[1]), op), x, relational=False)
        for row in rows:
            m = math_of(row)
            o = '<' if '<' in m else '>'
            a, b = m.split(o)
            if sp.solve_univariate_inequality(sp.Rel(sym(a), sym(b), o), x, relational=False) != want: raise Wrong(row)
            n += 1
    elif kind == 'same':
        orig = prev = arg
        part = None                 # the first two brackets of three
        whole = next((math_of(r) for r in rows if r.startswith('Write the brackets out')), arg)
        for row in rows:
            m = math_of(row)
            if row.startswith(('Turning', 'Discriminant', 'Cancel')) and not row.startswith('Cancel'): continue
            if row.startswith('Half of'):
                a, b = eq_side(m); same(job, sym(a), sym(b), a, b); n += 1; continue
            if row.startswith(('Two numbers', 'Try ')):
                nums = [sym(q) for q in re.findall(r'(?<![\w.])[-~]?\d+', row)]
                if row.startswith('Two') and (nums[-1] * nums[-2] != nums[-4] or nums[-1] + nums[-2] != nums[-3]): raise Wrong(row)
                if row.startswith('Try'):
                    a = sym(eq_side(row[4:].split(':')[0])[1])
                    if sp.simplify(sym(arg).subs(x, a)) != 0: raise Wrong(row)
                n += 1; continue
            if row.startswith('Difference'):
                q = sp.cancel(sym(orig) / sym(m))       # (what is left after a common factor or a root)
                if not q.is_polynomial(x): raise Wrong(row)
                n += 1; continue
            m = m.lstrip('= ')
            if row.startswith('The first two'):
                a, b, c = re.findall(r'\([^()]*\)', whole)
                part = a + b
            if row.startswith('Times the next'): part = None; prev = orig
            want = part or orig
            if row.startswith(('Split', 'Factorise in')) and not equal(sym(m), sym(orig)):
                # what is left after a common factor or a root: it times that is the sum
                q = sp.cancel(sym(orig) / sym(m))
                if not q.is_polynomial(x) and not q.is_number: raise Wrong(row)
                n += 1; continue
            same(job, sym(want), sym(m), want, m)
            n += 1
    elif kind == 'pf':
        N, D = [sp.numer(sp.together(sym(arg))), sp.denom(sp.together(sym(arg)))]
        top = next(r for r in rows if r.startswith('Multiply by'))
        a, b = eq_side(math_of(top))
        val = {r.rsplit('so ', 1)[1].split(' = ')[0]: sym(r.rsplit(' = ', 1)[1]) for r in rows if r.startswith('Put')}
        got = sym(b).subs({sp.Symbol(k): v for k, v in val.items()})
        if sp.expand(got - sym(a)) != 0: raise Wrong(top)
        n = len(rows)
    elif kind == 'diff':
        f = sym(arg); d = sp.diff(f, x)
        whole = f, d
        for k, row in enumerate(rows):
            m = row
            if re.match('(Product|Quotient|Chain) rule', m) and rows[0].startswith('Differentiate term'):       # one term's own rule: its line comes after it
                f = sym(next(r for r in rows[k:] if r.startswith('d/dx of '))[8:].split(' = ')[0]); d = sp.diff(f, x)
            if m.startswith('d/dx of '):
                a, b = m[8:].split(' = ')
                if not equal(sp.diff(sym(a), x), sym(b)): raise Wrong(row)
            elif m.startswith('dy/dx = dy/du') or m.startswith('= ') or m.startswith('Times the power') or m.startswith('dy/dx=') and 'u' not in m:
                e = re.split(r'(?<![<>])[=]', m)[-1].strip() if not m.startswith('Times') else math_of(m)
                if d == whole[1]: same(job, sym(e), d, e, ans)
                elif not equal(sym(e), d): raise Wrong(row)
            elif 'u=' in m and not m.startswith('du'): U = sym(m.split('u=')[1])
            elif m.startswith('du/dx='):
                if not equal(sp.diff(U, x), sym(m[6:])): raise Wrong(row)
            elif m.startswith('y='):
                g = sym(m[2:])
                if not equal(g.subs(u, U), f): raise Wrong(row)
            elif m.startswith('dy/du='):
                if not equal(sp.diff(g, u).subs(u, x), sym(m[6:]).subs(u, x)): raise Wrong(row)
            else: continue
            n += 1
    elif kind == 'int':
        f = sym(arg)
        for row in rows:
            if row.startswith('∫'):
                a, b = row[1:].split(' = ')
                if not equal(sp.diff(sym(b), x), sym(re.sub(' ?dx$', '', a))): raise Wrong(row)
                n += 1
            elif row.startswith('= ') and '∫' in row:      # by parts: what is found so far, + or - a number times the integral that is left
                g = re.match(r'= (.*?)([+-])((?:\(\(\d+\)/\(\d+\)\)|\d+)?)∫(.*)dx$', row)
                if not equal(sp.diff(sym(g[1]), x) + (1 if g[2] == '+' else -1) * sym(g[3] or '1') * sym(g[4] or '1'), f): raise Wrong(row)
                n += 1
            elif row.startswith('= '):
                if not equal(sp.diff(sym(re.sub(r'\+c$', '', row[2:])), x), f): raise Wrong(row)
                n += 1
            elif row.startswith('Reverse chain rule'):
                k = int(re.search(r'divide by (-?\d+)', row)[1])
                if k != sp.diff(sym(re.search(r'\((\d+x[^()]*)\)', arg)[1]), x): raise Wrong(row)
                n += 1
    elif kind == 'exp':
        l, r = eq_side(arg)
        root = float(sp.solve(sp.log(sym(l.split('^')[0])) * sym(l.split('^', 1)[1]) - sp.log(sym(r)), x)[0])
        for row in rows:
            m = math_of(row)
            if '=' not in m: continue
            a, b = eq_side(m)
            if abs(complex((sym(a) - sym(b)).subs(x, root).evalf())) > 1e-9 * (1 + abs(complex(sym(b).subs(x, root).evalf()))): raise Wrong(row)
            n += 1
        if not rows[-1].startswith('Exactly one') or eq_side(math_of(rows[-1]))[0] != 'x': raise Wrong('its end: ' + rows[-1])
    elif kind == 'trig':
        fn = 'sin(x)' if 'sin' in arg else 'cos(x)'
        g = sym(arg.split('=')[0].replace(fn, 'x'))
        have = {sp.nsimplify(t) for t in sp.solve(g, x)}
        for row in rows:
            if row.startswith(('In one function', 'Factorise')):
                q = sp.cancel(sym(math_of(row).split('=')[0].replace(fn, 'x')) / g)
                if not q.is_number: raise Wrong(row)
                n += 1
            if row.startswith('So '):
                if {sp.nsimplify(sym(p.split('=')[1])) for p in row[3:].split(' or ')} != have: raise Wrong(row)
                n += 1
            if row.startswith('In the range'):
                for v in row.split('=')[1].split(','):
                    if min(abs(float(sym(fn).subs(x, float(v) * sp.pi / 180)) - float(t)) for t in have) > 1e-8: raise Wrong(row)
                n += 1
        if not any(r.startswith('Factorise') for r in rows) and all(t.is_rational for t in have) and len(have) > 1 and 0 not in have and sum(have) != 0: raise Wrong('not factorised')
    if not n: raise Wrong('no line could be checked: %s' % rows)
    return n

def main():
    J = sums()
    def batch(js):
        t = run([s for _, s in js], SIM_DEG='1', SIM_WORKASCII='1').split(b'\n')
        out, cur = [], None
        for l in t:
            if l.startswith(b'    | '): cur[1].append(readable(l[6:]))
            elif l.startswith(b'    ') or not l: continue
            else: cur = [readable(l), []]; out.append(cur)
        assert len(out) == len(js), (len(out), len(js))
        return out
    parts = [J[i:i + 30] for i in range(0, len(J), 30)]
    with ThreadPoolExecutor(8) as ex: res = sum(ex.map(batch, parts), [])
    bad, lines = {}, 0
    for i, ((kind, s), (ans, rows)) in enumerate(zip(J, res)):
        arg = s[s.index('(') + 1:-1]
        rows[:] = [r.replace('`pm', '±').replace('?', '∫' if kind == 'int' else '±') for r in rows]         # (the typed form has neither)
        try: lines += check(i, kind, arg, rows, ans_ascii(ans))
        except Wrong as e: bad[i] = str(e)
        except Exception as e: bad[i] = '%s: %s' % (type(e).__name__, e)
    # and by cas_verify: verify(line, the one before)
    def ask(q):
        t = run(['verify(%s,%s)' % (a, b) for _, a, b in q], SIM_RAD='1').split(b'\n')
        return [l for l in t if l and not l.startswith(b'    ')]
    qs = [(j, typed(a), typed(b)) for j, a, b in ASK]
    parts = [qs[i:i + 40] for i in range(0, len(qs), 40)]
    with ThreadPoolExecutor(8) as ex: said = list(ex.map(ask, parts))
    yes = 0
    for p, got in zip(parts, said):
        if len(got) != len(p): bad[-1] = 'verify( gave %d answers to %d' % (len(got), len(p)); continue
        for (j, a, b), g in zip(p, got):
            if re.match(rb'Identity|True|Equal|Always', g): yes += 1
            else: bad.setdefault(j, 'verify(%s,%s): %s' % (a, b, g))
    for i, w in sorted(bad.items()):
        print('FAIL %s\n     %s\n     %s' % (J[i][1] if i >= 0 else '', w, ' | '.join(res[i][1]) if i >= 0 else ''))
    print('%d lines checked, %d of them by cas_verify' % (lines, yes))
    print('passed %d of %d' % (len(J) - len(bad), len(J)))
    return bool(bad)
def ans_ascii(a):
    a = re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '^(' + ''.join(str('⁰¹²³⁴⁵⁶⁷⁸⁹'.index(c)) for c in m.group()) + ')', a)
    return a.replace('÷', '/')
def typed(t): return re.sub(r'(?<=\))(?=[0-9x])', '*', t.replace('**', '^').replace('~', '-'))
if __name__ == '__main__': sys.exit(main())
