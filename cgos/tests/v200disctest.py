#!/usr/bin/env python3
"""Discrete, AQA Further Maths 7367/3D (job v200disc).   v200disctest.py [-v] [word ...]
1. Every algorithm on random data against another way of finding the same thing,
   written here (all spanning subsets, every order of places, every cut, every
   corner...); a game's value by both players' mixes, a non-planar graph by the
   K5 or K3,3 it names. Runs go through SIM_CSSTDIN: "tool;row;row..." a line,
   a table's rows split by /, its cells by :.
2. Ties, a disconnected graph, a degenerate simplex, no feasible region, no
   end, wrong input.
3. The way there from HOME with a student's keys, HOME's search with AQA's
   words, hidden with the + off.
DISC_SEED=n for other random cases."""
import os, sys, subprocess, random, re, itertools
from fractions import Fraction as F
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = '../sim/build/sim' if os.path.exists('../sim/build/sim') else 'sim/sim'
words = [w for w in sys.argv[1:] if w != '-v']
verbose = '-v' in sys.argv
R = random.Random(int(os.environ.get('DISC_SEED', '7367')))
base = dict(os.environ)
for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER'): base.pop(k, None)
env = dict(base, SIM_APP='basen', SIM_CSSTDIN='1')
good = tot = 0

class Out:
    def __init__(self, text):
        self.raw, self.tabs, self.ans, self.work, self.notes, self.pics, self.err = text, [], [], [], [], 0, None
        table = False
        for l in text.split('\n'):
            if l.startswith('ERROR'): self.err = l[6:]; continue
            if l.startswith('P '): self.pics += 1; table = False; continue
            if l.startswith('| '):
                if not table: self.tabs.append([])
                table = True
                self.tabs[-1].append([c.strip() for c in l[2:].strip().strip('|').split('|')]); continue
            table = False
            to = {'=': self.ans, '#': self.notes, ' ': self.work}.get(l[:1])
            if to is None: continue
            if l[1:2] == '+' and to: to[-1] += ' ' + l[2:].strip()
            else: to.append(l[2:])
        self.text = '\n'.join(self.ans + self.work + self.notes)
    def num(self, pat, where=None):
        m = re.search(pat, where if where is not None else '\n'.join(self.ans))
        return F(m.group(1)) if m else None
NUM = r'(-?[0-9]+(?:[./][0-9]+)?)'

def run(specs):
    p = subprocess.run([SIM, 'SQUARE'], input='\n'.join(specs).encode('latin1') + b'\n', capture_output=True, env=env, timeout=240)
    out = p.stderr.decode('latin1').split('\nEND\n')
    if len(out) < len(specs): print('only %d of %d runs came back (rc %s)' % (len(out), len(specs), p.returncode)); out += [''] * len(specs)
    return [Out(o) for o in out[:len(specs)]]
tests = []
def test(f):
    if not words or any(w in f.__name__ for w in words): tests.append(f)
    return f
def check(name, ok, why=''):
    global good, tot
    tot += 1
    if ok: good += 1
    else: print('%s: %s' % (name, why))
def cases(name, l):
    global good, tot
    bad = 0
    for (spec, chk), o in zip(l, run([s for s, _ in l])):
        tot += 1
        try: e = chk(o)
        except Exception as x: e = '%s: %s' % (type(x).__name__, x)
        if e:
            bad += 1
            if bad <= (99 if verbose else 3): print('%s: %r\n   %s\n   got %s' % (name, spec, e, o.raw[:1500 if verbose else 500].replace('\n', '\n       ')))
        else: good += 1
    print('%-34s %d/%d' % (name, len(l) - bad, len(l)))
def eq(got, want, what=''): return None if got == want else '%s wanted %r, got %r' % (what, want, got)
def first(*e): return next((x for x in e if x), None)
def fmt(x): return ('%.3f' % float(x)).rstrip('0').rstrip('.') if F(x).denominator != 1 else str(F(x).numerator)

# ---- networks
L = 'ABCDEFGHIJKLMN'
def net(n, m, connected=True, top=20, dec=False):
    pairs = list(itertools.combinations(range(n), 2)); R.shuffle(pairs)
    es = []
    if connected:
        for i in range(1, n): es.append((R.randrange(i), i))
    for p in pairs:
        if len(es) >= m: break
        if p not in es: es.append(p)
    return [(a, b, F(R.randint(1, top * 10), 10) if dec else F(R.randint(1, top))) for a, b in es]
def arcs(es): return '/'.join('%s:%s:%s' % (L[a], L[b], fmt(w)) for a, b, w in es)
def comps(n, es):
    g = list(range(n))
    for a, b, *_ in es:
        x, y = g[a], g[b]
        g = [x if v == y else v for v in g]
    return len(set(g))
def dists(n, es, one=False):
    INF = F(10**9)
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = F(0)
        for _ in range(n):
            for a, b, w in es:
                if d[i][a] + w < d[i][b]: d[i][b] = d[i][a] + w
                if not one and d[i][b] + w < d[i][a]: d[i][a] = d[i][b] + w
    return d

@test
def spanning():
    l = []
    for k in range(60):
        n = R.randint(3, 6); es = net(n, R.randint(n, 10), dec=k % 5 == 0, top=R.choice([4, 20])); big = R.random() < .3
        tot_ = [sum(e[2] for e in s) for s in itertools.combinations(es, n - 1) if comps(n, s) == 1]
        want = max(tot_) if big else min(tot_)
        def chk(o, want=want, es=es, n=n):
            got = o.num('total ' + NUM)
            names = re.search('Arcs: (.*)', '\n'.join(o.ans)).group(1).split(', ')
            byname = {L[min(a, b)] + L[max(a, b)]: (a, b, w) for a, b, w in es}
            tree = [byname[x] for x in names]
            return first(eq(got, want, 'total'), eq(sum(t[2] for t in tree), want, 'arcs named'), eq(comps(n, tree), 1, 'joined'), eq(o.pics, 1, 'picture'))
        l.append(('Minimum Spanning Tree;0;%s;;%d;%s;%d;;' % (arcs(es), k % 2, L[R.randrange(n)], big), chk))
    for k in range(20):                          # one that must be used, one that can't
        n = 5; es = net(n, 9); must, no = R.sample(range(len(es)), 2)
        t = [sum(e[2] for e in s) for s in itertools.combinations(es, n - 1) if es[must] in s and es[no] not in s and comps(n, s) == 1]
        nm = lambda i: L[es[i][0]] + L[es[i][1]]
        l.append(('Minimum Spanning Tree;0;%s;;%d;A;0;%s;%s' % (arcs(es), k % 2, nm(must), nm(no)), (lambda o, t=t: eq(o.num('total ' + NUM), min(t), 'total')) if t else (lambda o: None if o.err else 'should refuse')))
    l.append(('Minimum Spanning Tree;0;A:B:3/C:D:4;;0;A;0;;', lambda o: None if o.err and 'not connected' in o.err else 'disconnected'))
    l.append(('Minimum Spanning Tree;0;A:B:3/B:C:x;;0;A;0;;', lambda o: None if o.err and 'Row 2' in o.err else 'bad length'))
    l.append(('Minimum Spanning Tree;0;;;0;A;0;;', lambda o: None if o.err else 'empty'))
    l.append(('Minimum Spanning Tree;0;A:B:3/B:C:3/A:C:3;;0;A;0;;', lambda o: None if 'Not the only one' in o.text and o.num('total ' + NUM) == 6 else 'ties'))
    cases('spanning tree', l)

@test
def inspection():
    l = []
    for k in range(70):
        n = R.randint(3, 7); es = net(n, R.randint(n, 11)); how = k % 3
        s, t = R.sample(range(n), 2)
        def odd(x): 
            c = [0] * n
            for a, b, _ in x: c[a] += 1; c[b] += 1
            return frozenset(i for i in range(n) if c[i] % 2)
        best = None
        for r in range(len(es) + 1):
            for sub in itertools.combinations(es, r):
                o = odd(es + list(sub))
                if (how == 0 and o) or (how == 2 and o != {s, t}) or (how == 1 and len(o) not in (0, 2)): continue
                w = sum(e[2] for e in sub)
                if best is None or w < best: best = w
        all_ = sum(e[2] for e in es)
        def chk(o, want=all_ + best, how=how):
            e = eq(o.num('= ' + NUM), want, 'length')
            if e or how: return e
            visits = [r for r in o.tabs[-1][1:]]
            return None if len(visits) == n_of(es) else 'visits'
        def n_of(es): return len({x for e in es for x in e[:2]})
        def chk2(o, want=all_ + best): return eq(o.num('= ' + NUM), want, 'length')
        l.append(('Route Inspection;0;%s;;%d;%s;%s' % (arcs(es), how, L[s], L[t]), chk2))
    l.append(('Route Inspection;0;A:B:3/B:C:4/C:A:5;;0;A;', lambda o: first(eq(o.num('= ' + NUM), 12), None if 'Eulerian' in o.text else 'Eulerian')))
    l.append(('Route Inspection;0;A:B:3/A:B:5/B:C:4;;0;A;', lambda o: eq(o.num('= ' + NUM), 16, 'two arcs between A and B')))
    l.append(('Route Inspection;0;A:B:3/C:D:4;;0;A;', lambda o: None if o.err else 'disconnected'))
    cases('route inspection', l)

@test
def salesperson():
    l = []
    for k in range(50):
        n = R.randint(3, 7)
        d = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i): d[i][j] = d[j][i] = F(R.randint(5, 40))
        if k % 2:                                # a network: gaps closed by the shortest way
            es = net(n, R.randint(n, 2 * n)); d = dists(n, es); spec = '0;%s;' % arcs(es)
        else: spec = '1;;' + '/'.join(':'.join(fmt(d[i][j]) if i != j else '' for j in range(n)) for i in range(n))
        st, de = R.randrange(n), R.randrange(n)
        u, seen, up = st, {st}, F(0)
        while len(seen) < n:
            v = min((x for x in range(n) if x not in seen), key=lambda x: (d[u][x], x)); up += d[u][v]; seen.add(v); u = v
        up += d[u][st]
        rest = [x for x in range(n) if x != de]
        pairs = [(a, b, d[a][b]) for a, b in itertools.combinations(rest, 2)]
        tree = min(sum(e[2] for e in s) for s in itertools.combinations(pairs, n - 2) if comps(n, s) == 2)
        two = sorted(d[de][x] for x in rest)[:2]
        opt = min(sum(d[p[i]][p[(i + 1) % n]] for i in range(n)) for p in ((0,) + q for q in itertools.permutations(range(1, n))))
        def chk(o, up=up, low=tree + sum(two), opt=opt):
            return first(eq(o.num('Upper bound: ' + NUM), up, 'upper'), eq(o.num('Lower bound: ' + NUM), low, 'lower'), eq(o.num('shortest tour of all is ' + NUM, o.text), opt, 'least'))
        l.append(('Travelling Salesperson;%s;%s;%s' % (spec, L[st], L[de]), chk))
    cases('travelling salesperson', l)

@test
def shortest():
    l = []
    for k in range(50):
        n = R.randint(3, 8); one = k % 3 == 0
        es = net(n, R.randint(n, 14), connected=k % 4 != 1, dec=k % 5 == 0)
        used = sorted({x for e in es for x in e[:2]}); s, t = R.sample(used, 2)
        d = dists(n, es, one)
        w = d[s][t]
        l.append(('Least Distance: Dijkstra;0;%s;;0;%s;%s;%d' % (arcs(es), L[s], L[t], one), lambda o, w=w: (None if 'no way' in o.text else 'no way') if w >= 10**9 else eq(o.num('length ' + NUM), w, 'length')))
        def chk(o, d=d, used=used):
            rows = o.tabs[0][1:]
            for i, r in zip(used, rows):
                for j, c in zip(used, r[1:]):
                    want = '-' if i == j else 'inf' if d[i][j] >= 10**9 else fmt(d[i][j])
                    if c != want: return '%s%s %s not %s' % (L[i], L[j], c, want)
        l.append(('Least Distance: Dijkstra;0;%s;;1;;;%d' % (arcs(es), one), chk))
    cases('shortest path', l)

# ---- flows
def cut_ok(n, ps, s, t, lower=True):
    """least and greatest flow by every cut, None if the lower capacities can't be met"""
    hi, lo = None, F(0)
    lo = None
    for r in range(1 << n):
        X = {i for i in range(n) if r >> i & 1}
        out_u = sum(u for a, b, l, u in ps if a in X and b not in X); in_l = sum(l for a, b, l, u in ps if a not in X and b in X)
        out_l = sum(l for a, b, l, u in ps if a in X and b not in X); in_u = sum(u for a, b, l, u in ps if a not in X and b in X)
        if s in X and t not in X:
            hi = out_u - in_l if hi is None else min(hi, out_u - in_l); lo = out_l - in_u if lo is None else max(lo, out_l - in_u)
        elif (s in X) == (t in X):
            if out_l > in_u: return None
        elif out_l > in_u and False: return None
    if hi is None or hi < 0 or lo > hi: return None
    # the source sends, never takes: a flow under 0 isn't one here
    return max(lo, 0), hi
@test
def flows():
    l = []
    for k in range(90):
        n = R.randint(4, 7); ps = []
        for a in range(n - 1):
            for b in range(1, n):
                if a != b and R.random() < .5 and (a < b or R.random() < .3): 
                    u = R.randint(1, 20); ps.append((a, b, F(R.randint(0, min(u, 4))) if k % 3 == 2 else F(0), F(u)))
        used = {x for p in ps for x in p[:2]}
        if 0 not in used or n - 1 not in used or len(used) < 3: continue
        idx = {}                                 # as the calculator numbers them doesn't matter: names
        spec = '/'.join('%s:%s:%s:%s' % ('S' if a == 0 else L[a], 'T' if b == n - 1 else L[b], fmt(lo) if lo else '', fmt(u)) for a, b, lo, u in ps)
        r = cut_ok(n, ps, 0, n - 1)
        for least in ((0, 1) if k % 3 == 2 else (0,)):
            def chk(o, r=r, least=least, ps=ps, n=n):
                if r is None: return None if o.err and 'No flow is possible' in o.err else 'no flow is possible'
                want = r[0] if least else r[1]
                e = eq(o.num('flow = ' + NUM), want, 'flow')
                if e: return e
                f = {x[0]: F(x[1]) for x in o.tabs[-1][1:]}           # the flow in each arc: within its capacities, nothing lost on the way
                bal = [F(0)] * n
                for a, b, lo, u in ps:
                    v = f[('S' if a == 0 else L[a]) + ('T' if b == n - 1 else L[b])]
                    if not lo <= v <= u: return 'an arc out of its capacities'
                    bal[a] -= v; bal[b] += v
                return first(eq([x for x in bal[1:n - 1] if x], [], 'balance'), eq(bal[n - 1], want, 'into the sink'), None if '= ' + fmt(want) in o.text else 'cut')
            l.append(('Maximum Flow;%s;%d;S;T;' % (spec, least), chk))
    # several sources and sinks, a node that passes on so much at most
    l.append(('Maximum Flow;A:C::10/B:C::8/C:D::15/C:E::9/B:E::4;0;;;', lambda o: first(eq(o.num('flow = ' + NUM), 22), None if 'S->A' in o.text and 'E->T' in o.text else 'supersource')))
    l.append(('Maximum Flow;S:A::10/A:B::9/A:C::9/B:T::9/C:T::9;0;;;A7', lambda o: eq(o.num('flow = ' + NUM), 7)))
    l.append(('Maximum Flow;S:A::10:6/A:T::9:6/S:T::3:1;0;;;', lambda o: first(eq(o.num('flow = ' + NUM), 12), None if 'The flow given: 7' in o.text else 'given')))
    l.append(('Maximum Flow;S:A::10:6/A:T::9:5;0;;;', lambda o: None if o.err and 'Flow at A' in o.err else 'flow lost at A'))
    l.append(('Maximum Flow;S:A:3:10:2/A:T::9:2;0;;;', lambda o: None if o.err and 'under the lower' in o.err else 'under the lower'))
    l.append(('Maximum Flow;S:A:8:10/A:T::5;0;;;', lambda o: None if o.err and 'No flow is possible' in o.err else 'impossible'))
    l.append(('Value of a Cut;S:A:2:10/A:B:1:7/B:A:3:6/S:B::5/B:T::12;S,A', lambda o: eq(o.num('cut = ' + NUM), 9)))
    for k in range(20):
        ps = [(a, b, F(R.randint(0, 3)), F(R.randint(4, 20))) for a in range(6) for b in range(6) if a != b and R.random() < .4]
        ps = [p for i, p in enumerate(ps) if p[1] != 0 and p[0] != 5]
        used = {x for p in ps for x in p[:2]}
        X = {x for x in used if R.random() < .5} or {min(used)}
        want = sum(p[3] for p in ps if p[0] in X and p[1] not in X) - sum(p[2] for p in ps if p[0] not in X and p[1] in X)
        l.append(('Value of a Cut;%s;%s' % ('/'.join('%s:%s:%s:%s' % (L[a], L[b], fmt(lo), fmt(u)) for a, b, lo, u in ps), ''.join(L[x] for x in sorted(X))), lambda o, want=want: eq(o.num('cut = ' + NUM), want)))
    cases('network flows', l)

# ---- critical path
def project(n, workers=False):
    a = []
    for i in range(n): a.append((F(R.randint(1, 12)), sorted(R.sample(range(i), min(i, R.choice([0, 1, 1, 2, 2, 3])))), R.randint(1, 3) if workers else 1))
    return a
def acts(a, w=False):
    s = list(range(len(a))); R.shuffle(s)
    return '/'.join('%s:%s:%s:%s' % (L[i], fmt(a[i][0]), R.choice(['', ',']).join(L[j] for j in a[i][1]), a[i][2] if w else '') for i in s)
@test
def critical():
    l = []
    for k in range(60):
        n = R.randint(2, 11); a = project(n)
        succ = [[j for j in range(n) if i in a[j][1]] for i in range(n)]
        import functools
        es = functools.lru_cache(None)(lambda i: max([F(0)] + [es(j) + a[j][0] for j in a[i][1]]))
        tail = functools.lru_cache(None)(lambda i: max([F(0)] + [tail(j) + a[j][0] for j in succ[i]]))
        end = max(es(i) + a[i][0] for i in range(n))
        ch, nd = R.randrange(n), F(R.randint(0, 20))
        b = [(nd if i == ch else x[0], x[1]) for i, x in enumerate(a)]
        es2 = functools.lru_cache(None)(lambda i: max([F(0)] + [es2(j) + b[j][0] for j in b[i][1]]))
        end2 = max(es2(i) + b[i][0] for i in range(n))
        def chk(o, end=end, end2=end2, want={L[i]: (es(i), a[i][0], end - tail(i), end - tail(i) - a[i][0] - es(i)) for i in range(n)}, a=a, n=n):
            e = eq(o.num('time: ' + NUM), end, 'time')
            if e: return e
            for r in o.tabs[0][1:]:
                got = (F(r[1]), F(r[2]), F(r[3]), F(r[4].split()[0]))
                if got != want[r[0]]: return '%s: %r not %r' % (r[0], got, want[r[0]])
            for m in re.findall('Critical path: ([A-Z]+)', '\n'.join(o.ans)):
                if sum(a[L.index(x)][0] for x in m) != end: return 'path ' + m
                if any(L.index(x) not in a[L.index(y)][1] for x, y in zip(m, m[1:])): return 'path does not follow ' + m
            line = next(x for x in o.ans if re.match('[A-Z] = ', x))
            return first(eq(F(re.search('(?:still|:) ' + NUM, line).group(1)), end2, 'changed'), eq(o.pics, 2, 'pictures'))
        l.append(('Critical Path;%s;%s;%s;' % (acts(a), L[ch], fmt(nd)), chk))
    l.append(('Critical Path;A:3:B/B:4:A;;;', lambda o: None if o.err and 'circle' in o.err else 'circle'))
    l.append(('Critical Path;A:3:/B:4:Q;;;', lambda o: None if o.err and 'no such' in o.err else 'no such'))
    l.append(('Critical Path;A:3:/B::A;;;', lambda o: None if o.err and 'Duration' in o.err else 'no duration'))
    l.append(('Critical Path;A:3:/B:5:/C:4:A,B/D:2:B;;;2', lambda o: None if 'Choose B, C: the project is 2 shorter, 7' in o.text else 'shorten'))
    cases('critical path', l)
@test
def workers():
    l = []
    for k in range(60):
        n = R.randint(2, 9); a = project(n, True); cap = R.randint(max(x[2] for x in a), 6)
        end = {}
        for i in range(n): end[i] = max([F(0)] + [end[j] for j in a[i][1]]) + a[i][0]
        crit = max(end.values())
        peak = max(sum(x[2] for i, x in enumerate(a) if end[i] - x[0] <= end[j] - a[j][0] < end[i]) for j in range(n))
        def chk(o, a=a, cap=cap, crit=crit, peak=peak):
            e = first(eq(o.num('Time ' + NUM), crit, 'time'), eq(o.num('up to ' + NUM), peak, 'at once'))
            if e: return e
            st = {r[0]: F(r[1]) for r in o.tabs[-1][1:]}
            for i, x in enumerate(a):
                for j in x[1]:
                    if st[L[j]] + a[j][0] > st[L[i]]: return 'too early: ' + L[i]
                if sum(y[2] for j, y in enumerate(a) if st[L[j]] <= st[L[i]] < st[L[j]] + y[0]) > cap: return 'too many at once'
            return eq(o.num('time ' + NUM), max(st[L[i]] + x[0] for i, x in enumerate(a)), 'time with so many')
        l.append(('Workers, Histogram;%s;%d' % (acts(a, True), cap), chk))
    cases('workers', l)

# ---- linear programming
def corners(cons, n):
    """every corner of a x <= b (n numbers and b), x >= 0, by Cramer's rule"""
    rows = cons + [tuple([F(-(i == j)) for j in range(n)] + [F(0)]) for i in range(n)]
    out = set()
    for s in itertools.combinations(rows, n):
        m = [list(r) for r in s]
        ok = True
        for i in range(n):
            p = next((r for r in range(i, n) if m[r][i]), None)
            if p is None: ok = False; break
            m[i], m[p] = m[p], m[i]
            m[i] = [x / m[i][i] for x in m[i]]
            for r in range(n):
                if r != i: m[r] = [x - m[r][i] * y for x, y in zip(m[r], m[i])]
        if not ok: continue
        x = tuple(r[n] for r in m)
        if all(sum(c * v for c, v in zip(r, x)) <= r[n] for r in rows): out.add(x)
    return out
def lp_case(n, signs, box=True):
    c = [F(R.randint(-3, 9)) for _ in range(n)]
    if not any(c): c[0] = F(1)
    cons = []
    for _ in range(R.randint(1, 3)): cons.append(([F(R.randint(-2, 6)) for _ in range(n)], R.choice(signs), F(R.randint(0 if R.random() < .2 else 2, 24))))
    cons = [x for x in cons if any(x[0])] or [([F(1)] * n, 1, F(9))]
    if box: cons.append(([F(1)] * n, 1, F(R.randint(5, 15))))
    return c, cons
def as_le(cons):
    r = []
    for a, s, b in cons:
        if s in (1, 3): r.append(tuple(a) + (b,))
        if s in (2, 3): r.append(tuple(-x for x in a) + (-b,))
    return r
def lp_spec(c, cons):
    pad = lambda v: ':'.join([str(x) for x in v] + [''] * (4 - len(v)))
    return pad(c) + '/' + '/'.join('%s:%s:%s' % (pad(a), s if s > 1 else '', b) for a, s, b in cons)
def with_m(x):                                   # '-5M+5', M: a very large number
    if 'M' not in x: return F(x)
    a, b = x.split('M')
    return F(a + '1' if a in ('', '-') else a) * 10 ** 9 + F(b or 0)
def tableaux(o):                                 # each one from the one before: its pivot by the rule, the ratios, the rows
    G = [t for t in o.tabs if 'value' in t[0] and any(re.fullmatch(r'R\d+', x[0]) for x in t[1:])]
    seen = 0
    for t, u in zip(G, G[1:] + [None]):
        h = t[0]; v = h.index('value'); num = lambda row: [with_m(x.strip('[]')) for x in row[1:v + 1]]
        at = [(i, j) for i, x in enumerate(t[1:]) for j, y in enumerate(x[1:v + 1]) if y.startswith('[')]
        if len(at) != 1: continue                # (the last one has none)
        (i, j), A = at[0], [num(x) for x in t[1:]]
        if A[0][j] >= 0 or A[0][j] != min(A[0][1:-1]) and 'I' not in h and 'Bland' not in o.text: return 'tableau: not the most negative'
        rat_ = [(A[k][-1] / A[k][j], k) for k in range(1 + (t[1][0] == 'I'), len(A)) if A[k][j] > 0 and re.fullmatch('[-0-9/.]+', t[k + 1][-1] or '-')]
        if A[i][j] <= 0 or A[i][-1] / A[i][j] != min(rat_)[0]: return 'tableau: not the least ratio'
        for q, k in rat_:
            if 'Ratio' in h and t[k + 1][h.index('Ratio')] != fmt_f(q): return 'tableau: ratio %s, not %s' % (t[k + 1][h.index('Ratio')], q)
        if not u or [x for x in u[0] if x != 'Ratio'] != [x for x in h if x != 'Ratio']: continue        # (stage two leaves columns out)
        p = [x / A[i][j] for x in A[i]]
        want = [p if k == i else [x - A[k][j] * y for x, y in zip(A[k], p)] for k in range(len(A))]
        if [num(x) for x in u[1:]] != want: return 'tableau: does not follow from the one before'
        seen += 1
    global followed; followed += seen
followed = 0
def fmt_f(x): return str(x.numerator) if x.denominator == 1 else '%d/%d' % (x.numerator, x.denominator)
@test
def simplex():
    l = []
    for k in range(120):
        n = R.choice([2, 2, 3, 3, 4]); c, cons = lp_case(n, [1] if k % 2 else [1, 2, 3], box=k % 10 != 9)
        least = k % 3 == 2
        pts = corners(as_le(cons), n)
        val = [sum(x * y for x, y in zip(c, p)) for p in pts]
        far = corners(as_le(cons) + [tuple([F(1)] * n + [F(100000)])], n)     # with an end far away: better only if it has none
        fv = [sum(x * y for x, y in zip(c, p)) for p in far]
        def chk(o, val=val, fv=fv, least=least, c=c, n=n, pts=pts, cons=cons):
            a = '\n'.join(o.ans)
            if not fv: return None if 'No values fit' in a else 'infeasible'
            best = min(val) if least else max(val)
            if (min(fv) < best) if least else (max(fv) > best): return None if 'for ever' in a else 'unbounded'
            x = [F(v) for v in re.findall('[xyzw] = ' + NUM, a)][:n]
            return first(eq(o.num('P = ' + NUM), best, 'P'), eq(sum(p * q for p, q in zip(c, x)), best, 'P at x'),
                None if all(sum(p * q for p, q in zip(r, x)) <= r[n] for r in as_le(cons)) and min(x) >= 0 else 'x is not feasible', tableaux(o))
        l.append(('Simplex Algorithm;%d;%s;%d' % (least, lp_spec(c, cons), k // 2 % 2), chk))
    # degenerate: ratios of 0 and ties; the classic one that goes round in circles
    l.append(('Simplex Algorithm;0;3/4:-20:1/2:-6/1/4:-8:-1:9::0/1/2:-12:-1/2:3::0/0:0:1:0::1;0', lambda o: None))
    l.append(('Simplex Algorithm;0;2:1/1:1:::1:4/1:0:::1:4/0:1:::1:4;0', lambda o: eq(o.num('P = ' + NUM), 8, 'tie')))
    l.append(('Simplex Algorithm;0;;0', lambda o: None if o.err else 'empty'))
    l.append(('Simplex Algorithm;0;1:1/1:q:::1:3;0', lambda o: None if o.err and 'Constraint 1' in o.err else 'wrong input'))
    cases('simplex', l)
    check('tableaux followed', followed > 100, followed); print('%d tableaux, each from the one before' % followed)
    # Beale's example has fractions, and / parts the rows here: scaled up
    cases('simplex, Beale cycling', [('Simplex Algorithm;0;3:-80:2:-24/1:-32:-4:36::0/1:-24:-1:6::0/0:0:1:0::1;0', lambda o: eq(o.num('P = ' + NUM), 5, 'P'))])
@test
def graphical():
    l = []
    for k in range(110):
        whole = k % 2; c, cons = lp_case(2, [1, 1, 2], box=k % 10 != 9); least = k % 3 == 2
        pts = corners(as_le(cons), 2); far = corners(as_le(cons) + [(F(1), F(1), F(100000))], 2)
        f = lambda p, c=c: c[0] * p[0] + c[1] * p[1]
        ints = [(x, y) for x in range(0, 40) for y in range(0, 40) if all(r[0] * x + r[1] * y <= r[2] for r in as_le(cons))]
        def chk(o, c=c, cons=cons, whole=whole, least=least, pts=pts, far=far, ints=ints, f=f):
            a = '\n'.join(o.ans); pick = min if least else max
            if not far: return None if 'no feasible region' in a else 'no region'
            best = pick(map(f, pts))
            if pick(map(f, far)) != best: return None if 'for ever' in a else 'unbounded'
            if whole:
                if k_box(cons): 
                    if not ints: return None if 'No whole numbers' in a else 'no whole numbers'
                    best = pick(map(f, ints))
                else: return None
            x, y = F(re.search('x = ' + NUM, a).group(1)), F(re.search('y = ' + NUM, a).group(1))
            return first(eq(o.num('P = ' + NUM), best, 'P'), eq(f((x, y)), best, 'P there'), None if all(r[0] * x + r[1] * y <= r[2] for r in as_le(cons)) else 'not in the region', eq(o.pics, 1, 'picture'))
        def k_box(cons): return cons[-1][1] == 1 and cons[-1][0] == [F(1), F(1)]
        l.append(('Graphical Method;%d;%s;%d' % (least, lp_spec(c, cons), whole), chk))
    l.append(('Graphical Method;0;1:1/1:1:::1:5/1:1:::2:9;0', lambda o: None if 'no feasible region' in o.text else 'region'))
    l.append(('Graphical Method;0;1:1:1/1:1:::1:5;0', lambda o: None if o.err and 'only x and y' in o.err else 'three letters'))
    cases('graphical method', l)
@test
def tableau():
    cases('read a tableau', [
        ('Read a Tableau;0;1:-3:-2:0:0:0/0:2:1:1:0:18/0:2:3:0:1:42', lambda o: first(None if 'Next pivot: 2 in column x, row R2' in o.text else 'pivot', None if 'Optimal now: P = 33' in o.text else 'end')),
        ('Read a Tableau;0;1:0:4:0:3:20/0:1:2:0:1:6/0:0:-1:1:2:8', lambda o: None if 'Optimal: P = 20' in o.text and 'x = 6, y = 0, r = 8, s = 0' in o.text else 'read'),
        ('Read a Tableau;0;1:-3:-2:0:0:0/0:2:1:1:1:18', lambda o: None if o.err or o.ans else 'one row')])

# ---- games
@test
def games():
    l = []
    for k in range(110):
        r, c = R.choice([(2, 2), (2, 3), (3, 2), (3, 3), (2, 4), (4, 3), (1, 3), (5, 5)]); A = [[F(R.randint(-6, 9)) for _ in range(c)] for _ in range(r)]
        spec = '/'.join(':'.join(map(str, x)) for x in A)
        lo, hi = max(map(min, A)), min(max(x[j] for x in A) for j in range(c))
        def mixof(line, n): 
            d = dict(re.findall('([A-Z]): ' + NUM, line)); return [F(x) for x in d.values()]
        def chk(o, A=A, r=r, c=c, lo=lo, hi=hi):
            a = '\n'.join(o.ans); v = o.num('value ' + NUM)
            if lo == hi: return first(None if a.startswith('Stable') else 'stable', eq(v, lo, 'value'))
            if not a.startswith('No stable'): return 'not stable'
            p, q = [mixof(next(x for x in o.ans if x.startswith(w)).split('mix:')[1], 0) for w in ('Rows', 'Columns')]
            return first(eq((len(p), len(q)), (r, c)), eq((sum(p), sum(q)), (1, 1), 'sum'), None if min(p + q) >= 0 else 'negative',
                eq(min(sum(p[i] * A[i][j] for i in range(r)) for j in range(c)), v, 'rows get'), eq(max(sum(q[j] * A[i][j] for j in range(c)) for i in range(r)), v, 'columns hold'),
                None if (r != 2 and c != 2) or o.pics or lo == hi or 'dominates' in o.text else 'no graph')
        l.append(('Zero-Sum Game;%s;' % spec, chk))
        def chl(o, A=A, r=r, c=c):
            v = o.num('Value of the game: ' + NUM); p = [F(x) for x in re.findall('[A-Z]: ' + NUM, o.ans[1])]
            end = re.findall('Optimal: v = ' + NUM, o.text)
            return first(eq(min(sum(p[i] * A[i][j] for i in range(r)) for j in range(c)), v, 'rows get'), eq(sum(p), 1), None if end else 'not to the end', tableaux(o))
        if r > 1: l.append(('Game as LP, Simplex;%s;0' % spec, chl))
    l.append(('Zero-Sum Game;1:2/3:;', lambda o: None if o.err and 'Row B, column Y' in o.err else 'a gap'))
    l.append(('Zero-Sum Game;=A:B|X:Y/1:4/3:2;Y', lambda o: None if 'Against Y always: play A, pay-off 4' in o.text else 'always'))
    l.append(('Expected Pay-off;1:3:4/3:2:1;2/7,5/7;', lambda o: eq(o.num('pay-off ' + NUM), F(13, 7))))
    l.append(('Expected Pay-off;1:3:4/3:2:1;2/7,4/7;', lambda o: None if o.err and '6/7' in o.err else 'sum'))
    cases('games', l)

# ---- graphs
def minor(adj):
    """has it K5 or K3,3 as a minor? by contracting and leaving out nodes"""
    seen = set()
    def go(g):
        key = frozenset(frozenset(e) for e in g)
        if key in seen: return False
        seen.add(key)
        vs = sorted({x for e in g for x in e}); n = len(vs)
        if n < 5 or len(g) < 9: return False
        if n == 5: return len(g) == 10
        for t in itertools.combinations(vs, 3):
            for u in itertools.combinations([v for v in vs if v not in t], 3):
                if all(frozenset((a, b)) in g for a in t for b in u): return True
        for e in g:
            a, b = tuple(e)
            h = {frozenset(a if x == b else x for x in f) for f in g if f != e}
            if go(frozenset(f for f in h if len(f) == 2)): return True
        return False
    return go(frozenset(adj))
@test
def graphs():
    l = []
    for k in range(90):
        n = R.randint(3, 7); es = net(n, R.randint(2, n * (n - 1) // 2) if k % 3 else n * (n - 1) // 2 - R.randint(0, 3), connected=k % 5 != 0)
        if not es: continue
        used = sorted({x for e in es for x in e[:2]}); m = len(used); es = [(used.index(a), used.index(b), w) for a, b, w in es]
        S = {frozenset(e[:2]) for e in es}
        ham = m > 2 and any(all(frozenset((p[i], p[(i + 1) % m])) in S for i in range(m)) for p in ((0,) + q for q in itertools.permutations(range(1, m))))
        con = comps(m, es) == 1; odd = sum(sum(i in e for e in S) % 2 for i in range(m))
        non = minor(S)
        bip = any(all(len({c >> x & 1 for x in e}) == 2 for e in S) for c in range(1 << m))
        def chk(o, ham=ham, con=con, odd=odd, non=non, bip=bip, S=S, m=m):
            a = '\n'.join(o.ans)
            e = first(eq('not Hamiltonian' not in a, ham, 'Hamiltonian'), eq(a.split(',')[0], 'Not connected' if not con else 'Eulerian' if not odd else 'Semi-Eulerian' if odd == 2 else 'Not Eulerian (nor semi-)'),
                eq('Not planar' in a, non, 'not planar'), eq('Not bipartite' not in o.text, bip, 'bipartite'), eq(o.num(NUM + ' edges'), len(S), 'edges'))
            if e: return e
            if con and not non and eq(o.num('Planar, ' + NUM), 2 - m + len(S)): return 'faces'
            if con and odd <= 2:
                t = re.search('A trail: ([A-Z]+)', o.text).group(1); es_ = [frozenset((L.index(x), L.index(y))) for x, y in zip(t, t[1:])]
                if len(es_) != len(S) or set(es_) != S: return 'trail'
            if non:                              # the subgraph it names: paths of the graph, apart from each other, making K5 or K3,3
                w = re.search(r'(K5|K3,3): ([A-Z, ]+)', o.text); ps = w.group(2).strip().split(', ')
                ends = [frozenset((p[0], p[-1])) for p in ps]; mid = [x for p in ps for x in p[1:-1]]
                for p in ps:
                    if any(frozenset((L.index(x), L.index(y))) not in S for x, y in zip(p, p[1:])): return 'a path not in the graph'
                vs = sorted({x for e in ends for x in e})
                if len(set(mid)) != len(mid) or set(mid) & set(vs) or len(set(ends)) != len(ends): return 'paths meet'
                if w.group(1) == 'K5': return eq((len(vs), len(ends)), (5, 10))
                return first(eq((len(vs), len(ends)), (6, 9)), None if any(all(len(e & set(t)) == 1 for e in ends) for t in itertools.combinations(vs, 3)) else 'not K3,3')
        l.append(('Properties of a Graph;0;%s;' % '/'.join('%s:%s' % (L[a], L[b]) for a, b, _ in es), chk))
    pet = ['AB', 'BC', 'CD', 'DE', 'EA', 'AF', 'BG', 'CH', 'DI', 'EJ', 'FH', 'HJ', 'JG', 'GI', 'IF']
    l.append(('Properties of a Graph;0;%s;' % '/'.join('%s:%s' % tuple(x) for x in pet), lambda o: None if 'not Hamiltonian' in o.text and 'Not planar' in o.text and 'subdivision of K3,3' in o.text else 'Petersen'))
    l.append(('Properties of a Graph;1;;0:1:2/1:0:1/2:1:2', lambda o: None if o.err is None and 'not simple' in o.text and '5 edges' in o.text else 'loop and double edge'))
    l.append(('Properties of a Graph;1;;0:1/1:1', lambda o: None if o.err else 'a loop of 1'))
    cases('graphs', l)
@test
def isomorphic():
    l = []
    for k in range(60):
        n = R.randint(3, 6); a = net(n, R.randint(n - 1, n * (n - 1) // 2)); p = list(range(n)); R.shuffle(p)
        b = [(p[x], p[y], w) for x, y, w in a] if k % 2 else net(n, len(a))
        A, B = ({frozenset(e[:2]) for e in g} for g in (a, b))
        same = any({frozenset(q[x] for x in e) for e in A} == B for q in itertools.permutations(range(n)))
        def chk(o, same=same, A=A, B=B):
            e = eq(o.ans[0], 'Isomorphic' if same else 'Not isomorphic')
            if e or not same: return e
            t = o.tabs[1]; m = {L.index(x): L.index(y) for x, y in zip(t[0][1:], t[1][1:])}
            return eq({frozenset(m[x] for x in e) for e in A}, B, 'matching')
        sp = lambda g: '/'.join('%s:%s' % (L[x], L[y]) for x, y, _ in g)
        l.append(('Isomorphic Graphs;%s;%s' % (sp(a), sp(b)), chk))
    cases('isomorphic graphs', l)
@test
def euler():
    l = [("Euler's Formula, v-e+f=2;12;18;", lambda o: None if o.ans[0] == 'f = 8' else 'f'),
         ("Euler's Formula, v-e+f=2;;18;8", lambda o: None if o.ans[0] == 'v = 12' else 'v'),
         ("Euler's Formula, v-e+f=2;9;;13", lambda o: None if o.ans[0] == 'e = 20' else 'e'),
         ("Euler's Formula, v-e+f=2;X+;3;2", lambda o: None if o.err else 'wrong input'),
         ("Euler's Formula, v-e+f=2;;;2", lambda o: None if o.err else 'two empty')]
    for k in range(40):
        a, b, c, d, e, f = (R.randint(0, 3), R.randint(1, 6), R.randint(0, 2), R.randint(1, 9), R.randint(0, 3), R.randint(0, 9))
        x0 = R.randint(1, 9)
        V, E, Fc = lambda x: a * x + b, lambda x: c * x * x + d * x + e, lambda x: 2 + E(x) - V(x)
        q = Fc(0), Fc(1), Fc(2)                  # f from the formula at x0 only: a constant more elsewhere
        k0 = Fc(x0) - 3 * x0
        G = lambda x: V(x) - E(x) + 3 * x + k0 - 2
        want = [x for x in range(1, 501) if G(x) == 0 and V(x) >= 1 and 3 * x + k0 >= 1 and E(x) >= V(x) - 1]
        l.append(("Euler's Formula, v-e+f=2;%dX+%d;%dX^2+%d*X+%d;3X%+d" % (a, b, c, d, e, k0), lambda o, want=want: (eq(sorted(int(x) for x in re.findall('x = ([0-9]+): v', '\n'.join(o.ans))), want) if want else None if 'No positive' in o.ans[0] else 'none') if len(want) < 8 else None))
    for n in range(1, 9): l.append(('Kn, Trees, Degrees;1;;%d;;' % n, lambda o, n=n: first(eq(o.num(NUM + ' edges'), n * (n - 1) // 2), eq('not planar' in o.ans[1], n > 4))))
    l.append(('Kn, Trees, Degrees;0;3,3,2;;;', lambda o: None if o.ans[0] == '4 edges' else 'edges'))
    l.append(('Kn, Trees, Degrees;0;3,2,2;;;', lambda o: None if 'No graph' in o.ans[0] else 'odd sum'))
    l.append(('Kn, Trees, Degrees;2;;3;3;', lambda o: None if '9 edges' in o.ans[0] and 'not planar' in o.ans[1] and 'Hamiltonian,' in o.ans[1] else 'K3,3'))
    cases("Euler's formula, Kn", l)

# ---- the other boards
@test
def more():
    l = []
    for k in range(30):
        v = [R.randint(1, 20) for _ in range(R.randint(1, 14))]; size = R.randint(20, 30)
        def ff(x):
            b = []
            for i in x:
                j = next((j for j in range(len(b)) if sum(b[j]) + i <= size), None)
                if j is None: b.append([i])
                else: b[j].append(i)
            return len(b)
        def chk(o, v=v, size=size, a=ff(v), b=ff(sorted(v, reverse=True))):
            for t in o.tabs[:3]:
                it = [[int(x) for x in r[1].split()] for r in t[1:]]
                if sorted(sum(it, [])) != sorted(v) or max(map(sum, it)) > size: return 'bins'
            return first(eq(o.num('First-fit: ' + NUM), a), eq(o.num('decreasing: ' + NUM), b), eq(o.num('Lower bound: ' + NUM), -(-sum(v) // size)), eq(o.num('Full-bin: ' + NUM), len(o.tabs[2]) - 1))
        l.append(('Bin Packing;%s;;%d' % (','.join(map(str, v)), size), chk))
    for k in range(40):
        v = [R.randint(1, 30) for _ in range(R.randint(1, 10))]; down = k % 2; how = k // 2 % 4
        inv = sum((x < y) if down else (x > y) for x, y in itertools.combinations(v, 2))
        l.append(('Quick Sort, Shuttle Sort;%s;%d;%d' % (','.join(map(str, v)), how, down), lambda o, v=v, down=down, inv=inv, how=how: first(eq(o.ans[0], 'Sorted: ' + ' '.join(map(str, sorted(v, reverse=bool(down))))), eq(o.num(NUM + ' swaps'), inv, 'swaps') if how < 2 else None)))
    for k in range(50):
        r, c = (R.choice([(3, 3), (4, 4), (3, 4), (4, 3), (5, 5)])); A = [[R.randint(1, 30) for _ in range(c)] for _ in range(r)]; big = k % 2
        t = [sum(A[i][p[i]] for i in range(r) if p[i] < c) for p in itertools.permutations(range(max(r, c)), r)] if r <= c else [sum(A[p[j]][j] for j in range(c)) for p in itertools.permutations(range(r), c)]
        l.append(('Allocation, Hungarian;%s;%d' % ('/'.join(':'.join(map(str, x)) for x in A), big), lambda o, w=max(t) if big else min(t): eq(o.num('total: ' + NUM), w)))
    for k in range(40):
        r, c = R.choice([(2, 2), (2, 3), (3, 2), (3, 3)]); A = [[R.randint(1, 9) for _ in range(c)] for _ in range(r)]
        s = [R.randint(1, 5) for _ in range(r)]; d = [R.randint(1, 5) for _ in range(c)]
        def best(s, d):                          # every way of sending the units, one after another
            memo = {}
            S, D = list(s), list(d)
            cost = [x[:] for x in A]
            if sum(S) > sum(D): D.append(sum(S) - sum(D)); cost = [x + [0] for x in cost]
            elif sum(D) > sum(S): S.append(sum(D) - sum(S)); cost.append([0] * len(D))
            def go(i, D):
                if i == len(S): return 0
                if (i, D) in memo: return memo[i, D]
                b = None
                def share(j, left, D, w):
                    nonlocal b
                    if j == len(D):
                        if left == 0:
                            t = w + go(i + 1, D)
                            if b is None or t < b: b = t
                        return
                    for q in range(min(left, D[j]) + 1): share(j + 1, left - q, D[:j] + (D[j] - q,) + D[j + 1:], w + q * cost[i][j])
                share(0, S[i], D, 0)
                memo[i, D] = 10**9 if b is None else b
                return memo[i, D]
            return go(0, tuple(D))
        l.append(('Transportation;%s;%s;%s' % ('/'.join(':'.join(map(str, x)) for x in A), ','.join(map(str, s)), ','.join(map(str, d))), lambda o, w=best(s, d): eq(o.num('Least cost: ' + NUM), w)))
    for k in range(40):
        layers = [[0]] + [list(range(1 + 3 * i, 1 + 3 * i + R.randint(1, 3))) for i in range(R.randint(1, 3))]; layers.append([12]); es = []
        for p, q in zip(layers, layers[1:]):
            for a in p:
                for b in q: es.append((a, b, R.randint(1, 15)))
        def ways(i): 
            if i == 12: yield []; return
            for a, b, w in es:
                if a == i:
                    for x in ways(b): yield [w] + x
        f = [lambda w: min(map(sum, w)), lambda w: max(map(sum, w)), lambda w: min(map(max, w)), lambda w: max(map(min, w))][k % 4]
        l.append(('Dynamic Programming;%s;%d;;' % ('/'.join('%s:%s:%d' % (L[a], L[b], w) for a, b, w in es), k % 4), lambda o, w=f(list(ways(0))): eq(o.num(', ' + NUM), w)))
    l.append(('Dynamic Programming;A:B:1/B:C:2/C:B:2/C:D:1;0;A;D', lambda o: None if o.err and 'circle' in o.err else 'circle'))
    l.append(('Decision Tree, EMV;A:B/A:C/B:D:0.6:50/B:E:0.4:-20/C:F:0.3:90/C:G:0.7:-5;0', lambda o: first(eq(o.num('value: ' + NUM), F(47, 2)), None if 'at A choose C' in o.text else 'choice')))
    l.append(('Decision Tree, EMV;A:B:0.6:5/A:C:0.3:4;0', lambda o: None if o.err and 'add up to 1' in o.err else 'chances'))
    cases('the other boards', l)

# ---- what sitting two papers showed (numbers of our own)
@test
def sat():
    ring = [(i, (i + 1) % 17, F(R.randint(2, 9))) for i in range(17)] + [(0, 8, F(5)), (3, 12, F(7))]
    LL = 'ABCDEFGHIJKLMNOPQ'
    big = '/'.join('%s:%s:%s' % (LL[a], LL[b], fmt(w)) for a, b, w in ring)
    d = dists(17, ring); odd = [0, 3, 8, 12]; a, b, c, e = odd
    least = min(d[a][b] + d[c][e], d[a][c] + d[b][e], d[a][e] + d[b][c])
    big20 = '/'.join('%s:%s' % (chr(65 + i), chr(65 + (i + 1) % 20)) for i in range(20))
    l = [('Route Inspection;0;%s;;0;A;' % big, lambda o: eq(o.num('= ' + NUM), sum(x[2] for x in ring) + least, '17 nodes')),
         ('Properties of a Graph;0;%s;' % big20, lambda o: None if 'Eulerian, Hamiltonian' in o.ans[0] and '20 vertices' in o.text else '20 nodes'),
         ('Properties of a Graph;0;%s;' % (big20 + '/A:C').replace('T:A', 'T:C'), lambda o: None if 'not Hamiltonian' in o.ans[0] else 'none on 20 nodes'),
         ('Minimum Spanning Tree;0;%s;;0;A;0;;' % '/'.join('A%d:A%d:1' % (i, i + 1) for i in range(1, 22)), lambda o: None if o.err and 'At most 20' in o.err else '21 nodes'),
         ('Travelling Salesperson;1;;;A;A;12,17;40,38,45', lambda o: None if o.ans == ['Best lower bound: 17', 'Best upper bound: 38'] else 'best bounds'),
         ('Travelling Salesperson;1;;;A;A;12,q;40', lambda o: None if o.err else 'bounds: wrong input'),
         ('Maximum Flow;S:A::6/S:B::4/A:T::5/B:T::9/A:B::3;0;;;;AB', lambda o: None if 'Without AB: 9, 1 less' in o.text else 'a pipe shut'),
         ('Maximum Flow;S:A::6/S:B::4/A:T::9/B:T::9/A:B::3;0;;;;AB', lambda o: None if 'Without AB: still 10' in o.text else 'a pipe shut, no loss'),
         ('Maximum Flow;S:A::6/A:T::9;0;;;;AX', lambda o: None if o.err and 'no such arc' in o.err else 'a pipe not there'),
         ('Zero-Sum Game;4:1:3:2/1:4:2:3;', lambda o: None if o.tabs[0][0][1:5] == list('WXYZ') else 'four columns')]
    for k in range(20):                          # each pipe in turn, against every cut
        n = 6; ps = [(a, b, F(0), F(R.randint(1, 15))) for a in range(5) for b in range(1, 6) if a != b and R.random() < .55]
        if not {0, 5} <= {x for p in ps for x in p[:2]}: continue
        z = R.randrange(len(ps)); nm = lambda i: 'S' if i == 0 else 'T' if i == 5 else L[i]
        was, now = cut_ok(n, ps, 0, 5), cut_ok(n, ps[:z] + ps[z + 1:], 0, 5)
        l.append(('Maximum Flow;%s;0;S;T;;%s%s' % ('/'.join('%s:%s::%s' % (nm(a), nm(b), fmt(u)) for a, b, _, u in ps), nm(ps[z][0]), nm(ps[z][1])),
            lambda o, was=was[1], now=now[1]: eq(o.num('Without ..: (?:still )?' + NUM), now, 'without it')))
    cases('what two papers showed', l)

# ---- the way there
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def keys(k, **more):
    k = re.sub('"([^"]*)"', lambda m: ' '.join(LET[c] for c in m.group(1)), k)
    return subprocess.run([SIM] + k.split(), capture_output=True, env=dict(base, SIM_APP='os', SIM_TEXTLOG='1', **more), timeout=60).stderr.decode('latin1')
def screen(t): return [x.split(' ', 3)[3] for x in t[t.rfind('KEY '):].split('\n') if x.startswith('TEXT ') and x.count(' ') >= 3]
def lines(t): return [x[7:] for x in t[t.rfind('KEY '):].split('\n') if x.startswith('BNLINE ')]
def rows(*r):                                    # what a table's cells take: letters without ALPHA, EXE after each
    return ' '.join(' '.join(LET[c] if c.isalpha() else {'-': 'MINUS', '.': 'DOT'}.get(c, c) for c in cell) + ' EXE' for x in r for cell in x.split(':'))
@test
def ways():
    n0 = tot
    ways = [
        ('menu', '0 "DISCRETE DECISION" OK', ['Graphs', 'Networks', 'Network Flows', 'Linear Programming']),
        ('spanning tree typed', '0 "KRUSKAL" OK DOWN OK ' + rows('A:B:4', 'B:C:3', 'A:C:6') + ' BACK DOWN DOWN DOWN DOWN EXE', ['Minimum spanning tree: total 7']),
        ('route inspection', 'CATALOG "EACH ROAD AT LEAST ONCE" OK DOWN OK ' + rows('A:B:4', 'B:C:3', 'A:C:6', 'A:B:5') + ' BACK EXE EXE EXE EXE', ['Shortest route: 18 + 4 = 22']),
        ('shortest path, ends without ALPHA', 'CATALOG "FLOYD" DOWN OK DOWN OK ' + rows('A:B:4', 'B:C:3', 'A:C:9') + ' BACK DOWN XTT EXE SQRT EXE DOWN EXE', ['Shortest path: ABC, length 7']),
        ('salesperson, half a table', 'CATALOG "TRAVELLING SALESPERSON" OK EXE 2 OK 3 3 EXE 5 EXE 4 EXE DOWN DOWN DOWN DOWN EXE', ['A->B->C->A', '3 + 4 + 5 = 12']),
        ('maximum flow', 'CATALOG "MAXIMUM FLOW" OK OK ' + rows('S:A::6:', 'S:B::4:', 'A:T::5:', 'B:T::9:') + ' BACK DOWN DOWN DOWN DOWN DOWN EXE', ['Maximum flow = 9']),
        ('cut, its nodes without ALPHA', 'CATALOG "CUT" DOWN DOWN DOWN OK OK ' + rows('S:A::6:', 'S:B::4:', 'A:T::5:', 'B:T::9:') + ' BACK MUL XTT EXE EXE', ['Value of the cut = 9']),
        ('critical path', 'CATALOG "CRITICAL PATH" OK OK ' + rows('A:3::', 'B:5:A:', 'C:2:A:', 'D:4:BC:') + ' BACK EXE EXE EXE', ['Minimum completion time: 12', 'Critical path: ABD']),
        ('histogram', 'CATALOG "RESOURCE HISTOGRAM" OK OK ' + rows('A:3::2', 'B:5:A:1', 'C:2:A:2') + ' BACK 2 EXE EXE', ['With 2: time 10']),
        ('linear programming', 'CATALOG "LINEAR PROGRAMMING" OK DOWN OK 5 EXE 4 EXE EXE ' + '6 EXE 4 EXE EXE 2 4 EXE 1 EXE 2 EXE EXE 6 EXE BACK EXE EXE EXE', ['Maximum P = 21']),
        ('simplex, y after x at once the sign', 'CATALOG "INITIAL SIMPLEX TABLEAU" OK DOWN OK 5 EXE 4 EXE EXE ' + '6 EXE 4 EXE EXE 2 4 EXE 1 EXE 2 EXE EXE 6 EXE BACK EXE EXE EXE', ['Maximum P = 21']),
        ('game', 'CATALOG "PLAY SAFE" OK OK 2 2 1 EXE 4 EXE 3 EXE 2 EXE EXE EXE', ['No stable solution, value 5/2']),
        ('graph, two cells an arc', 'CATALOG "PLANAR" OK DOWN OK ' + rows('A:B', 'B:C', 'C:A') + ' BACK EXE', ['Eulerian, Hamiltonian', 'Planar, 2 faces'])]
    for name, k, want in ways:
        t = keys(k); on = '\n'.join(lines(t) + screen(t))
        miss = [w for w in want if w not in on]
        check('ways/' + name, not miss, 'not on the screen: %s; there: %s' % (miss, on[:200]))
    left = 'CATALOG "TRAVELLING SALESPERSON" OK EXE 2 OK 3 3 EXE 5 EXE 4 EXE'      # it ends on Start=, a field for letters
    def last(k): return subprocess.run([SIM] + re.sub('"([^"]*)"', lambda m: ' '.join(LET[c] for c in m.group(1)), k).split(), capture_output=True, env=dict(base, SIM_APP='os'), timeout=60).stdout[-396 * 224 * 3:]
    check('ways/no letter lock left in Calculate', last(left + ' HOME 1 7 PLUS 6 EXE') == last('HOME 1 7 PLUS 6 EXE'), 'the screen differs')
    check('ways/nor in the form opened again', last(left + ' BACK EXE') == last(left + ' DOWN DOWN DOWN BACK EXE'), 'the screen differs')
    S = {'KRUSKAL': 'Minimum Spanning', 'ROUTE INSPECTION': 'Route Insp', 'TRAVELLING SALESPERSON': 'Travelling', 'BEST LOWER BOUND': 'Travelling', 'BEST UPPER BOUND': 'Travelling', 'SUPERSOURCE': 'Maximum Flow', 'LOWER AND UPPER CAPACITY': 'Maximum Flow', 'CRITICAL PATH': 'Critical', 'CASCADE DIAGRAM': 'Critical',
         'RESOURCE HISTOGRAM': 'Workers', 'SIMPLEX': 'Simplex', 'INITIAL SIMPLEX TABLEAU': 'Simplex', 'OBJECTIVE LINE': 'Graphical', 'ZERO SUM GAME': 'Zero-Sum', 'STABLE SOLUTION': 'Zero-Sum', 'EULERIAN': 'Properties', 'GRAPH SIMPLE': 'Properties', 'PLANAR': 'Properties',
         'ISOMORPHIC GRAPHS': 'Isomorphic', 'EULERS FORMULA': 'Euler', 'HUNGARIAN': 'Allocation', 'TRANSPORTATION': 'Transportation', 'BIN PACKING': 'Bin', 'QUICK SORT': 'Quick', 'DYNAMIC PROGRAMMING': 'Dynamic', 'DECISION TREE': 'Decision'}
    for w, name in S.items():
        for lead in ('CATALOG', '0'):
            f = [x for x in screen(keys(lead + ' "%s"' % w)) if not re.match('Search:|Question:', x)]
            check('search/%s/%s' % (lead, w), any(x.startswith(name) for x in f[:1] + [x for x in f if x[:2] not in ('',)][:2]), f[:4])
    for w in ('GRAPH', 'MATRIX', 'VECTOR', 'NORMAL', 'TANGENT', 'TREE DIAGRAM', 'PROBABILITY', 'DISCRETE', 'AT LEAST ONCE', 'MAXIMUM', 'MINIMUM', 'NETWORK DIAGRAM', 'TABLE', 'SIMPLE', 'SIMPLE HARMONIC', 'TRANS', 'TWO WAY TABLE', 'PROVE ODD'):
        f = [x for x in screen(keys('CATALOG "%s"' % w)) if not x.startswith('Search:') and x != 'HOME']
        check('search/maths first/' + w, f and 'Discrete' not in f[0].split('  ')[-1:], f[:3])
    check('ways/+ off', 'Discrete' not in keys('0 "KRUSKAL"', SIM_VANILLA='1'))
    w = subprocess.run([SIM, 'SQUARE'], capture_output=True, env=dict(base, SIM_APP='basen', SIM_CSWIDE='1')).stderr.decode('latin1')
    check('choices clear of the pencil', 'WIDE' not in w, w[:300])
    print('%-34s %d checks' % ('From HOME', tot - n0))

if __name__ == '__main__':
    for f in tests: f()
    print('v200disc: passed %d of %d' % (good, tot))
    sys.exit(good != tot)
