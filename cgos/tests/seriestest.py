#!/usr/bin/env python3
"""Geometric Series and Arithmetic Series against plain Python: each of a, r (d), n, term, sum and sum to infinity found from
the others, on the simulator's screen. A shown value has to fit every equation (n whole, or the logs' n of a positive ratio;
a sum to infinity only for -1<r<1), the series the question was made from has to be among the answers, and "No Solution" is
right only when there is none.

    python3 tests/seriestest.py [-v] [-k words] [-s seed]        (SIM=... another build)
Prints 'passed N of M'."""
import itertools, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, 'edxfix2test.py'), encoding='utf-8').read()
exec(_s[:_s.index('\nQs = [')].split('"""', 2)[2])       # its keys: word(), tok(), decode()
passed = total = 0
r2 = math.sqrt(2)
KEYS = {r2: 'sqrt{2}', -r2: '-sqrt{2}', r2 / 2: 'frac{sqrt{2}}{2}', -r2 / 2: '-frac{sqrt{2}}{2}'}

def typed(v):
    """a value as a student types it: a short decimal as it is, else a fraction, else a root"""
    if v in KEYS: return KEYS[v]
    if isinstance(v, float): return None
    v = Fr(v)
    if v.denominator == 1: return str(v.numerator)
    d = v.denominator
    for p in (2, 5):
        while d % p == 0: d //= p
    if d == 1:
        s = ('%.12f' % v).rstrip('0')
        if len(s) < 9 and Fr(s) == v: return s
    return '%sfrac{%d}{%d}' % ('-' if v < 0 else '', abs(v.numerator), v.denominator)

SUP = {ord('²'): '2', ord('³'): '3'}
def value(t):
    """a drawn value: (31√(2))÷(16), (ln(1200))÷(ln(2)), -0.5, 1.2E-3"""
    t = t.replace('÷', '/').replace('×', '*').replace('√', 'sqrt').replace('−', '-').replace('^', '**').replace('\x0f', 'e').replace('E', 'e')
    t = t.replace('\xe6\xfc\xe6\xfd', 'e').replace('\xe6\xfc\xe6\xfe', 'e-').translate(SUP)
    t = re.sub('\xe5([\xc0-\xc9])', lambda m: str(ord(m[1]) - 0xc0), t)
    t = re.sub(r'(?<=[\d)])(?=sqrt|ln|\()', '*', t)
    try: return float(eval(t, {'sqrt': math.sqrt, 'ln': math.log, 'log': math.log10, '__builtins__': {}}))
    except Exception: return None

ROWS = {'a=': 'a', 'r=': 'r', 'n=': 'n', 'Term n=': 'U', 'Sum n=': 'S', 'd=': 'd'}
def solve(ks, names):
    """what the screen says: ('ok', [{name: value}], text) for each solution, or ('no', [], text)"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e['SIM_ROWS'] = '1'         # the engine's rows in their order (formview.c)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_BOARD='0')
    go = lambda more: subprocess.run([SIM] + ks + more, capture_output=True, timeout=60, env=e).stderr.decode('latin-1')
    def frames(log):
        for f in log[log.rindex('KEY NEXTTAB'):].split('\nKEY '):
            yield [(m[1], int(m[2]), int(m[3]), decode(m[4])) for m in re.finditer(r'^(TEXT|MATH) (-?\d+) (-?\d+) (.*)$', f, re.M)]
    first = list(frames(go(['DOWN'] * 7)))
    f0 = first[0]
    said = ' | '.join(t for _, x, y, t in f0 if t.strip())
    if not any('Working' in t or 'diverges' in t for *_, t in f0) or re.search('No Solution|ERROR|Not enough|Many', said):
        return 'no', [], said
    many = re.search(r'Solution 1 / (\d+)', said)
    out = []
    if any(t == 'Solution 2' for *_, t in f0):          # (all of them on one page)
        sols = {}
        for f in first[:1]:
            k = 1
            for i, (_, x, y, t) in enumerate(f):
                m = re.fullmatch(r'Solution (\d)', t)
                if m: k = int(m[1])
                if t in ROWS and i + 1 < len(f):
                    v = f[i + 1][3]
                    sols.setdefault(k, {})[ROWS[t]] = value(v) if value(v) is not None else v
                if 'it diverges' in t: sols.setdefault(k, {})['T'] = 'none'
        return 'ok', [sols[k] for k in sorted(sols)], said
    for k in range(int(many[1]) if many else 1):
        got = {}
        for f in frames(go(['RIGHT'] * k + ['DOWN'] * 7)) if k else first:
            for i, (_, x, y, t) in enumerate(f):
                if t in names and i + 2 < len(f) and f[i + 1][3] == '=':
                    v = f[i + 2][3]
                    got[names[t]] = None if v == '?' else value(v) if value(v) is not None else v
            for *_, t in f:
                if t == 'it diverges': got['T'] = 'none'
                m = re.match(r'First past (\S+): n=(\d+)', t)
                if m: got['past'] = int(m[2])
        out.append(got)
    return 'ok', out, said

near = lambda x, y: abs(x - y) <= 2e-8 * (1 + abs(x) + abs(y))
def gp(a, r, n):
    a, r = (x if isinstance(x, float) else Fr(x) for x in (a, r))
    return dict(a=a, r=r, n=n, U=a * r ** (n - 1), S=a * n if r == 1 else a * (1 - r ** n) / (1 - r), T=a / (1 - r) if abs(r) < 1 else None)
def gp_bad(v):
    """what does not fit in a set of values, or None (a hole is no fault here)"""
    g = lambda k: v.get(k) if isinstance(v.get(k), (int, float, Fr)) else None
    a, r, n, U, S, T = map(g, 'arnUST')
    if any(isinstance(x, str) and x != 'none' for x in v.values()): return 'unread %s' % v
    if n is not None and (n <= 0 or (abs(n - round(n)) > 1e-9 and not (r and r > 0))): return 'n=%s' % n
    if T is not None and r is not None and abs(r) >= 1: return 'a sum to infinity with r=%s' % r
    if v.get('T') == 'none' and r is not None and abs(r) < 1 and a: return 'it converges'
    if a is not None and r is not None:
        if T is not None and not near(T * (1 - r), a): return 'T'
        if n is not None :
            if abs(n - round(n)) < 1e-9: n = round(n)
            if U is not None and not near(U, a * float(r) ** (n - 1)): return 'U'
            if S is not None and not near(S, a * n if abs(r - 1) < 1e-9 else a * (1 - float(r) ** n) / (1 - float(r))): return 'S'
    return None
def ap(a, d, n):
    a, d = Fr(a), Fr(d)
    return dict(a=a, d=d, n=n, U=a + (n - 1) * d, S=Fr(n) * (2 * a + (n - 1) * d) / 2)
def ap_bad(v):
    if any(isinstance(x, str) for x in v.values()): return 'unread %s' % v
    a, d, n, U, S = (v.get(k) for k in 'adnUS')
    if n is not None and n <= 0: return 'n=%s' % n
    if None not in (a, d, n):
        if U is not None and not near(U, a + (n - 1) * d): return 'U'
        if S is not None and not near(S, n * (2 * a + (n - 1) * d) / 2): return 'S'
    return None

def cases():
    G = 'arnUST'
    As, Rs, Ns = [3, Fr(-1, 2), 6, -4], [Fr(-1, 2), -2, Fr(-1, 3), Fr(-3, 2), Fr(-9, 10), Fr(1, 2), 2, Fr(3, 2), Fr(27, 25), Fr(2, 3), -1, 1], [4, 5, 2, 3, 7, 1]
    ways = ['arn', 'arU', 'arS', 'anU', 'rnU', 'rnS', 'anS', 'aUS', 'rUS', 'aT', 'rT', 'aTn', 'aTU', 'rTS', 'nUT', 'TUS', 'nST', 'nUS']
    for i, r in enumerate(Rs):
        for j, w in enumerate(ways):
            for k in range(3 if w in ('arU', 'arS') else 1):
                a, n = As[(i + j + k) % 4], Ns[(i + 2 * j + k) % 6]
                v = gp(a, r, n)
                if any(v[x] is None for x in w): continue
                yield 'geo', w, v, True
    for a, r, n in ((3, 0, 1), (3, 0, 4), (0, 2, 4), (0, Fr(1, 2), 3), (0, -1, 3)):
        for w in ('arn', 'arU', 'arS', 'anU', 'rnU'): yield 'geo', w, gp(a, r, n), True
    # another term given: two terms of it
    for i, r in enumerate((Fr(-1, 2), -2, Fr(1, 2), 3, Fr(-2, 3), -1)):
        for n, m in ((2, 5), (3, 5), (4, 1)):
            a = [6, -4, 3][i % 3]
            yield 'geo', 'nUmV', {**gp(a, r, n), 'm': m, 'V': a * Fr(r) ** (m - 1)}, True
    # roots
    for a, r, n in ((r2, -r2, 4), (3, -r2, 5), (2, -r2 / 2, 3), (-r2, r2, 5), (4, r2 / 2, 5)):
        v = gp(a, r, n)
        for w in ('arn', 'arU', 'arS', 'rnU'):
            v = {k: next((q for q in list(KEYS) + [Fr(p, 8) for p in range(-400, 400)] if x is not None and abs(float(q) - x) < 1e-9), x) for k, x in v.items()}
            if all(typed(v[x]) for x in w): yield 'geo', w, v, True
    yield 'geo', 'nST', gp(-48, Fr(1, 10), 9), True     # (r^n small beside 1)
    # a term or a sum that no whole n gives, a negative ratio; and a sum to infinity that is none
    for a, r, k, x in ((Fr(-1, 2), Fr(-1, 2), 'U', Fr(3, 50)), (3, -2, 'U', 50), (3, -2, 'U', 48 * -1), (3, -2, 'S', 34), (6, Fr(-1, 2), 'S', 5), (6, Fr(-1, 2), 'U', -Fr(3, 2)),
                       (3, -1, 'U', 4), (3, -1, 'S', 1), (3, 1, 'U', 5), (3, 1, 'S', 10), (3, Fr(1, 2), 'U', -1), (3, 2, 'S', -5), (3, Fr(1, 2), 'S', 7), (0, 2, 'U', 5)):
        v = dict.fromkeys(G); v.update({'a': a, 'r': r, k: x})
        yield 'geo', 'ar' + k, v, False
    for a, T in ((3, 1), (-4, -1), (6, -2), (5, Fr(5, 2)), (4, 1)):
        v = dict.fromkeys(G); v.update(a=a, T=T); yield 'geo', 'aT', v, False
    for r, T in ((2, 5), (-2, 5), (-1, 4), (1, 4)):
        v = dict.fromkeys(G); v.update(r=r, T=T); yield 'geo', 'rT', v, False
    # arithmetic
    for i, (a, d) in enumerate(((3, 4), (-5, 3), (20, -3), (Fr(1, 2), Fr(1, 4)), (7, 0), (10, Fr(-5, 2)), (0, 2), (-4, Fr(-1, 3)))):
        for j, w in enumerate(('adn', 'adU', 'adS', 'anU', 'anS', 'dnU', 'dnS', 'aUS', 'dUS', 'nUS')):
            yield 'arith', w, ap(a, d, (5, 8, 12, 2, 1, 9, 30)[(i + 2 * j) % 7]), True
    for a, d, k, x in ((3, 4, 'U', 2), (3, 0, 'U', 5), (20, -3, 'S', 100), (3, 4, 'S', -1)):
        v = dict.fromkeys('adnUS'); v.update({'a': a, 'd': d, k: x})
        yield 'arith', 'ad' + k, v, False

def chance(seed):
    """-s seed: 400 more, by chance"""
    import random
    R = random.Random(seed)
    for _ in range(400):
        if R.random() < .25:
            v, w = ap(Fr(R.randint(-40, 40), R.choice((1, 1, 2, 5))), Fr(R.randint(-20, 20), R.choice((1, 1, 2, 4))), R.randint(1, 40)), R.choice(('adn', 'adU', 'adS', 'anU', 'anS', 'dnU', 'dnS', 'aUS', 'dUS', 'nUS'))
            yield 'arith', w, v, True
            continue
        q = R.choice((1, 2, 3, 4, 5, 10)); r = Fr(R.randint(-4 * q, 4 * q), q)
        v = gp(R.choice((1, -1)) * Fr(R.randint(1, 60), R.choice((1, 1, 2, 5))), r, R.randint(1, 9))
        w = R.choice(('arn', 'arU', 'arS', 'arU', 'arS', 'anU', 'rnU', 'rnS', 'anS', 'aUS', 'rUS', 'aT', 'rT', 'aTn', 'aTU', 'aTS', 'rTU', 'rTS', 'nUT', 'TUS', 'nST', 'nUS'))
        if all(v[x] is not None and len(typed(v[x])) < 28 for x in w): yield 'geo', w, v, True
GN = {'First term a': 'a', 'Ratio r': 'r', 'nth term: n': 'n', 'nth term': 'U', 'Sum Sₙ': 'S', 'Sum to infinity': 'T'}
AN = {'First term a': 'a', 'Difference d': 'd', 'nth term: n': 'n', 'nth term': 'U', 'Sum Sₙ': 'S'}
def two(c, ks):
    """two terms: a and r are lines of the Working"""
    _, w, v, _ = c
    rows = run(ks + ['NEXTTAB', 'TOOLS', 'EXE'], 0)['work']
    rs, As = ([value(l.split('=')[1]) for l in rows if l.startswith(t + '=')] for t in ('Ratio r', 'First term a'))
    name, said = 'geo %s' % ', '.join('%s=%s' % (k, typed(v[k])) for k in w), ' | '.join(rows)
    if not rs or len(rs) != len(As): return name, 'not found', said
    for a, r in zip(As, rs):
        if not near(a * r ** (v['n'] - 1), float(v['U'])) or not near(a * r ** (v['m'] - 1), float(v['V'])): return name, 'wrong: a=%s, r=%s' % (a, r), said
    return name, None if any(near(a, float(v['a'])) and near(r, float(v['r'])) for a, r in zip(As, rs)) else 'a=%s, r=%s is missing' % (v['a'], v['r']), said
def ratios(w, v):
    """how many r there are, from a (or the term), n and the sum (or the term): sign changes on a grid, and r=1"""
    n, e = v['n'], v['a'] if 'a' in w else v['U']
    if n < 2 or not e: return None
    if 'S' not in w: return 2 if n % 2 and v['U'] else 1
    g = [sum((Fr(k, 40) + Fr(1, 997)) ** i for i in range(n)) - Fr(v['S']) / e for k in range(-400, 401)]
    return sum((x < 0) != (y < 0) for x, y in zip(g, g[1:])) - ('a' not in w and v['S'] == v['U'])       # (there it is 1/r, not 0)
def judge(c):
    kind, w, v, real = c
    G, names, bad = ('arnUST', GN, gp_bad) if kind == 'geo' else ('adnUS', AN, ap_bad)
    skip = ['DOWN'] * (2 if kind == 'geo' else 4)
    ks = ['HOME', 'CATALOG'] + word('geometric sequence' if kind == 'geo' else 'arithmetic series') + ['EXE'] + skip
    for k in G + 'mV' * ('m' in w): ks += (tok(typed(v[k])) + ['EXE']) if k in w else ['DOWN']
    if kind == 'arith' and set('nUS') <= set(w): ks += tok(typed(v['n'])) + ['EXE']      # (the sum's n)
    if 'm' in w: return two(c, ks)
    how, sols, said = solve(ks + ['NEXTTAB'], names)
    name = '%s %s' % (kind, ', '.join('%s=%s' % (k, typed(v[k])) for k in G + 'mV' if k in w))
    given = {k: float(v[k]) for k in w if k in G}
    if how == 'no':
        if 'Infinitely Many' in said:           # which n it says, against each n
            fits = [n for n in range(1, 13) if not gp_bad({**given, 'a': float(v['a']), 'r': float(v['r']), 'n': n})]
            say = [n for n in range(1, 13) if ('odd' in said and n % 2) or ('even' in said and n % 2 == 0) or ('from 2' in said and n > 1) or 'Every n fits' in said]
            return name, None if fits == say and kind == 'geo' else 'it says %s, but %s fit' % (say, fits), said
        if not real: return name, None if re.search('No Solution|ERROR', said) else 'no reason', said
        if 'No Solution' in said or 'ERROR' in said: return name, 'says there is none, but %s' % {k: str(v[k]) for k in v}, said
        return name, None, 'LEFT: ' + said
    for s in sols:
        b = bad({**s, **given})
        if b: return name, 'wrong: %s in %s' % (b, s), said
    a = v.get('a'); r = v.get('r')
    whole = [s for s in sols if s.get('n') is None or abs(s['n'] - round(s['n'])) < 1e-9]
    if not real:
        if any(s.get('n') is not None for s in whole) or w in ('aT', 'rT'): return name, 'an answer where there is none: %s' % sols, said
        return name, None, said
    hole = [k for s in sols for k in G if k not in w and k in s and s[k] is None and not (w in ('aT', 'rT') and k in 'nUS') and not (kind == 'arith' and k == 'd' and (v['n'] == 1))]
    if hole: return name, 'not found: %s' % hole, said
    if w in ('anU', 'anS', 'nUS') and kind == 'geo' and not isinstance(v['a'], float) and isinstance(ratios(w, v), int) and len(sols) < ratios(w, v): return name, '%d r, not %d' % (len(sols), ratios(w, v)), said
    if not any(all(s.get(k) is None or isinstance(s[k], str) or near(s[k], float(v[k])) for k in G if k not in w and v[k] is not None) for s in sols):
        return name, 'not among %s: %s' % (sols, {k: str(v[k]) for k in v}), said
    return name, None, said

if __name__ == '__main__':
    todo = list(cases()) if '-s' not in sys.argv else list(chance(int(sys.argv[sys.argv.index('-s') + 1])))
    with ThreadPoolExecutor(6) as ex:
        for name, why, said in ex.map(judge, todo):
            if ONLY and ONLY not in name: continue
            total += 1; passed += not why
            if why or V: print('%s %s %s %s' % ('FAIL' if why else 'ok  ', name, why or '', said[:230]))
    print('passed %d of %d' % (passed, total))
