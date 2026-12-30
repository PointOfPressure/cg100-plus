#!/usr/bin/env python3
"""Computer Science, AQA 7517 (job v200cs).   v200cstest.py [-v] [word ...]
1. Every algorithm on random data, against its own independent version in
   Python here (nothing is read back from the calculator's code). The runs go
   through SIM_CSSTDIN: "tool;field;field;..." a line, a choice as its number,
   the result screen's lines back ("= " the answer, "# " a note, "  " working,
   "| " a table's row, "+" in the second place a line that went on).
2. What a student gets wrong: nothing typed, a wrong expression, a loop that
   does not end, results wider than the screen.
3. The way there from HOME, with the keys a student presses, and by HOME
   search with the specification's words; hidden with the + off.
The seed is fixed, so a run is the same every time; CS_SEED=n for others."""
import os, sys, subprocess, random, heapq, re, ipaddress, itertools
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = 'sim/sim'
words = [w for w in sys.argv[1:] if w != '-v']
verbose = '-v' in sys.argv
R = random.Random(int(os.environ.get('CS_SEED', '7517')))
env = dict(os.environ, SIM_APP='basen', SIM_CSSTDIN='1')
for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER'):
    env.pop(k, None)
good = tot = 0

class Out:
    def __init__(self, text):
        self.raw = text
        self.ans, self.work, self.notes, self.rows, self.err = [], [], [], [], None
        last = None
        for l in text.split('\n'):
            if l.startswith('ERROR'): self.err = l[6:]; continue
            if l.startswith('| '): self.rows.append([c.strip() for c in l[2:].strip('|').split('|')]); continue
            to = {'=': self.ans, '#': self.notes, ' ': self.work}.get(l[:1])
            if to is None: continue
            if l[1:2] == '+' and to: to[-1] += ' ' + l[2:].strip()
            else: to.append(l[2:])
        self.text = '\n'.join(self.ans + self.work + self.notes)
    def last(self, col):                      # the last thing written in a table's column
        i = self.rows[0].index(col)
        v = [r[i] for r in self.rows[1:] if i < len(r) and r[i]]
        return v[-1] if v else None

def run(specs):
    p = subprocess.run([SIM, 'SQUARE'], input='\n'.join(s.replace('\n', '\\n') for s in specs).encode('latin1') + b'\n', capture_output=True, env=env, timeout=120)
    out = p.stderr.decode('latin1').split('\nEND\n')
    if len(out) < len(specs) + 0:
        print('only %d of %d runs came back (rc %s)' % (len(out), len(specs), p.returncode)); out += [''] * len(specs)
    return [Out(o) for o in out[:len(specs)]]

tests = []
def test(f):
    if not words or any(w in f.__name__ for w in words): tests.append(f)
    return f
def cases(name, l):
    """l: (spec, check); check gives None or what is wrong"""
    global good, tot
    bad = 0
    for (spec, chk), o in zip(l, run([s for s, _ in l])):
        tot += 1
        try: e = chk(o)
        except Exception as x: e = '%s: %s' % (type(x).__name__, x)
        if e:
            bad += 1
            if bad <= (99 if verbose else 3): print('%s: %r\n   %s\n   got %s' % (name, spec, e, o.raw[:900 if verbose else 300].replace('\n', '\n       ')))
        else: good += 1
    print('%-34s %d/%d' % (name, len(l) - bad, len(l)))
def eq(got, want): return None if got == want else 'wanted %r, got %r' % (want, got)

# ---- Boolean algebra
def rand_bool(depth, vs):
    k = R.random()
    if depth == 0 or k < .2: return ('v', R.choice(vs))
    if k < .4: return ('!', rand_bool(depth - 1, vs))
    return (R.choice('**++^' if depth > 1 else '*+'), rand_bool(depth - 1, vs), rand_bool(depth - 1, vs))
def ev(t, e):
    if t[0] == 'v': return e[t[1]] if t[1] in e else int(t[1])
    if t[0] == '!': return 1 - ev(t[1], e)
    a, b = ev(t[1], e), ev(t[2], e)
    return a & b if t[0] == '*' else a | b if t[0] == '+' else a ^ b
def typed(t):                                 # as it is typed: * AND, + OR, - NOT, / XOR
    if t[0] == 'v': return t[1]
    if t[0] == '!': return '-(' + typed(t[1]) + ')'
    return '(' + typed(t[1]) + {'*': '*', '+': '+', '^': '/'}[t[0]] + typed(t[2]) + ')'
def shown_ev(s, e):                           # what is on the screen: . AND, + OR, ~( ) a bar, ^ XOR; AND before XOR before OR
    s = s.replace(' ', '')
    p = [0]
    def orr():
        v = xor()
        while s[p[0]:p[0] + 1] == '+': p[0] += 1; v |= xor()
        return v
    def xor():
        v = an()
        while s[p[0]:p[0] + 1] == '^': p[0] += 1; v ^= an()
        return v
    def an():
        v = at()
        while s[p[0]:p[0] + 1] == '.': p[0] += 1; v &= at()
        return v
    def at():
        c = s[p[0]]; p[0] += 1
        if c == '~': assert s[p[0]] == '('; p[0] += 1; v = 1 - orr(); assert s[p[0]] == ')'; p[0] += 1; return v
        if c == '(': v = orr(); assert s[p[0]] == ')'; p[0] += 1; return v
        return int(c) if c in '01' else e[c]
    v = orr()
    assert p[0] == len(s), 'left over: ' + s[p[0]:]
    return v
def envs(vs): return [dict(zip(vs, b)) for b in itertools.product((0, 1), repeat=len(vs))]
def fewest(t, vs):
    """the fewest letters a sum of products or a product of sums needs (by brute force over the prime implicants)"""
    f = [ev(t, e) for e in envs(vs)]
    n = len(vs)
    if len(set(f)) == 1: return 0
    best = 99
    for want in (1, 0):
        on = {i for i in range(2 ** n) if f[i] == want}
        cubes = []
        for c in itertools.product((0, 1, 2), repeat=n):
            cov = {i for i in range(2 ** n) if all(x == 2 or (i >> (n - 1 - k) & 1) == x for k, x in enumerate(c))}
            if cov <= on: cubes.append((cov, sum(x != 2 for x in c)))
        prime = [c for c in cubes if not any(c[0] < d[0] for d in cubes)]
        for r in range(1, 5):
            for pick in itertools.combinations(prime, r):
                if set().union(*(c[0] for c in pick)) == on: best = min(best, sum(c[1] for c in pick))
    return best
@test
def simplify():
    l = []
    for i in range(300):
        vs = 'ABC'[:R.choice((2, 2, 3))] if i < 260 else 'ABCD'
        t = rand_bool(R.choice((2, 3, 3)), vs + ('' if R.random() < .7 else '01'))
        def chk(o, t=t, vs=vs):
            if o.err: return 'error'
            ans = o.ans[0].split('  (')[0]
            lines = [w.strip().lstrip('= ') for w in o.work] + [ans]
            for s in lines:
                for e in envs(vs):
                    if shown_ev(s, e) != ev(t, e): return 'this line is not equal: ' + s
            n, want = sum(c in vs for c in ans), fewest(t, vs)
            if n > want: return '%d letters in %s, %d are enough' % (n, ans, want)
            if want == 0 and ans not in '01': return 'not a constant'
            if '~(~(' in ans.replace(' ', '') and re.search(r'~\(~\([A-D]\)\)', ans): return 'a double bar is left'
        l.append(('Simplify;' + typed(t), chk))
    cases('Simplify: each line, shortest', l)
@test
def truth():
    l = []
    for i in range(60):
        vs = 'ABCD'[:R.choice((2, 3, 4))]
        t = rand_bool(3, vs)
        used = sorted({c for c in typed(t) if c in vs})
        def chk(o, t=t, used=used):
            got = [[int(x) for x in (r[:len(used)] + r[-1:])] for r in o.rows[1:]]
            return eq(got, [[*e.values(), ev(t, e)] for e in envs(used)])
        l.append(('Truth Table;' + typed(t) + ';%d' % (i & 1), chk))
    cases('Truth Table', l)
@test
def equal():
    l = []
    for i in range(60):
        a, b = rand_bool(2, 'ABC'), rand_bool(2, 'ABC')
        if i & 1: b = ('!', ('!', a)) if i & 2 else ('+', a, ('*', a, b))
        same = all(ev(a, e) == ev(b, e) for e in envs('ABC'))
        l.append(('Are They Equal?;%s;%s' % (typed(a), typed(b)), lambda o, same=same: eq(o.ans[0].startswith('Yes'), same)))
    cases('Are They Equal?', l)
@test
def from_table():
    l = []
    for i in range(60):
        n = R.choice((2, 3, 3, 4))
        q = ''.join(R.choice('01') for _ in range(2 ** n))
        def chk(o, n=n, q=q):
            vs = 'ABCD'[:n]
            s = o.ans[0].split('=', 1)[1]
            return eq(''.join(str(shown_ev(s, e)) for e in envs(vs)), q)
        l.append(('Expression from a Table;%d;%s' % (n - 2, q), chk))
    cases('Expression from a Table', l)

# ---- trace tables
@test
def assembly():
    l = []
    ops = ['ADD', 'SUB', 'AND', 'ORR', 'EOR', 'LSL', 'LSR', 'MOV', 'MVN']
    for i in range(80):
        reg = {'R%d' % k: R.randrange(1, 200) for k in range(3)}
        start = ','.join('%s=%d' % kv for kv in reg.items())
        prog, n = ['MOV R4,#0', 'LOOP:'], R.randrange(1, 5)
        reg['R4'] = 0
        body = []
        for _ in range(R.randrange(1, 6)):
            op, d, a = R.choice(ops), 'R%d' % R.randrange(3), 'R%d' % R.randrange(3)
            b = R.choice(('R%d' % R.randrange(3), '#%d' % R.randrange(0, 50)))
            if op in ('LSL', 'LSR'): b = '#%d' % R.randrange(1, 4)
            body.append((op, d, a, b))
            prog.append('%s %s,%s' % (op, d, b) if op in ('MOV', 'MVN') else '%s %s,%s,%s' % (op, d, a, b))
        prog += ['ADD R4,R4,#1', 'CMP R4,#%d' % n, 'BNE LOOP', 'STR R0,50', 'HALT']
        for _ in range(n):
            for op, d, a, b in body:
                x, y = reg[a], int(b[1:]) if b[0] == '#' else reg[b]
                reg[d] = {'ADD': x + y, 'SUB': x - y, 'AND': x & y, 'ORR': x | y, 'EOR': x ^ y, 'LSL': x << y, 'LSR': x >> y, 'MOV': y, 'MVN': ~y}[op] & 0xffff
            reg['R4'] += 1
        def chk(o, reg=dict(reg), start=start):
            if o.err: return 'error'
            for k, v in reg.items():
                g = o.last(k) if k in o.rows[0] else dict(x.split('=') for x in start.split(',')).get(k)
                if g is None or int(g) != v: return '%s should end as %d, is %s' % (k, v, g)
            return eq(int(o.last('50')), reg['R0'])
        l.append((';'.join(['Assembly Language', '', start, '0', '0', '1', '\n'.join(prog)]), chk))
    # every branch, with numbers under 0: which way it goes
    for i in range(60):
        a, b, sg = R.randrange(-5, 6), R.randrange(-5, 6), 1
        op, f = R.choice((('BEQ', a == b), ('BNE', a != b), ('BGT', a > b), ('BLT', a < b)))
        p = 'CMP R1,#%d\n%s YES\nMOV R0,#1\nHALT\nYES:\nMOV R0,#2\nHALT' % (b, op)
        l.append((';'.join(['Assembly Language', '', 'R1=%d' % a, '0', str(sg), '1', p]), lambda o, f=f: eq(o.last('R0'), '2' if f else '1')))
    cases('Assembly Language', l)

@test
def pseudocode():
    l = []
    def add(src, inputs, var, want):
        def chk(o):
            if o.err: return 'error'
            return next((x for x in (eq(o.last(k) if k in o.rows[0] else None, str(v)) for k, v in zip(var, want)) if x), None)
        l.append(('Pseudocode;%s;%s' % (inputs, src), chk))
    for i in range(20):
        a, b = R.randrange(1, 200), R.randrange(1, 200)
        x, y = a, b
        while y: x, y = y, x % y
        add('A <- USERINPUT\nB <- USERINPUT\nWHILE B <> 0\nT <- A MOD B\nA <- B\nB <- T\nENDWHILE\nOUTPUT A', '%d,%d' % (a, b), ['Output'], [x])
        s = ''.join(R.choice('ABCDE') for _ in range(R.randrange(1, 9)))
        add('S <- "%s"\nT <- ""\nFOR I <- 0 TO LEN(S) - 1\nT <- S[I] + T\nENDFOR\nOUTPUT T' % s, '', ['Output', 'I'], [s[::-1], len(s) - 1])
        L = [R.randrange(100) for _ in range(R.randrange(2, 8))]
        add('L <- [%s]\nM <- L[0]\nC <- 0\nI <- 1\nREPEAT\nIF L[I] > M THEN\nM <- L[I]\nC <- C + 1\nENDIF\nI <- I + 1\nUNTIL I = %d\nOUTPUT M' % (','.join(map(str, L)), len(L)),
            '', ['Output'], [max(L)])
        n = R.randrange(1, 40)
        c, x = 0, n
        while x != 1: x = x // 2 if x % 2 == 0 else 3 * x + 1; c += 1
        if c < 60: add('X <- %d\nC <- 0\nWHILE X <> 1\nIF X MOD 2 = 0 THEN\nX <- X DIV 2\nELSE\nX <- 3 * X + 1\nENDIF\nC <- C + 1\nENDWHILE\nOUTPUT C' % n, '', ['Output', 'X'], [c, 1])
        m = R.randrange(101)
        g = 'A' if m >= 70 else 'B' if m >= 50 else 'C' if m >= 30 else 'U'
        add('IF %d >= 70 THEN\nG <- "A"\nELSE IF %d >= 50 THEN\nG <- "B"\nELSE IF %d >= 30 THEN\nG <- "C"\nELSE\nG <- "U"\nENDIF\nOUTPUT G' % (m, m, m), '', ['Output'], [g])
        L = [R.randrange(50) for _ in range(5)]
        add('L <- [%s]\nFOR I <- 0 TO 3\nFOR J <- 0 TO 3 - I\nIF L[J] > L[J + 1] THEN\nT <- L[J]\nL[J] <- L[J + 1]\nL[J + 1] <- T\nENDIF\nENDFOR\nENDFOR' % ','.join(map(str, L)),
            '', ['L[%d]' % k for k in range(5)], sorted(L))
        a, b, c = (R.randrange(1, 20) for _ in range(3))
        add('X <- %d + %d * %d - (%d - %d) MOD 7\nY <- X > %d AND NOT (X = %d)\nOUTPUT X' % (a, b, c, a + 20, b, a, b), '', ['X', 'Y'],
            [a + b * c - (a + 20 - b) % 7, str(a + b * c - (a + 20 - b) % 7 > a and a + b * c - (a + 20 - b) % 7 != b)])
    cases('Pseudocode', l)

@test
def recursion():
    l = []
    for i in range(60):
        a, b, c = R.randrange(-3, 4), R.randrange(1, 4), R.randrange(0, 5)
        rows = []
        if i & 1:
            L = [R.randrange(10) for _ in range(R.randrange(0, 7))]
            def f(x):
                k = len(rows); rows.append(None)
                r = c if not x else x[0] * a + b * f(x[1:])
                rows[k] = [str(k + 1), str(x), str(r)]
                return r
            f(L)
            spec = 'Recursive Function;0;%s;0;%d;X*(%d)+%d*F(XS)' % (','.join(map(str, L)), c, a, b)
        else:
            def f(n):
                k = len(rows); rows.append(None)
                r = c + n if n <= 1 else n * a + b * f(n - 1) - (f(n - 2) if i % 4 else 0)
                rows[k] = [str(k + 1), str(n), str(r)]
                return r
            n = R.randrange(0, 7)
            f(n)
            spec = 'Recursive Function;1;%d;1;%d+N;N*(%d)+%d*F(N-1)%s' % (n, c, a, b, '-F(N-2)' if i % 4 else '')
        l.append((spec, lambda o, rows=rows: eq(o.rows[1:], rows)))
    cases('Recursive Function', l)

# ---- algorithms
@test
def sort():
    l = []
    for i in range(80):
        L = [R.randrange(-20, 100) for _ in range(R.randrange(1, 9))]
        if i % 2 == 0:
            a, comp, sw, passes = L[:], 0, 0, []
            for e in range(len(a) - 1, 0, -1):
                c = s = 0
                for j in range(e):
                    c += 1
                    if a[j] > a[j + 1]: a[j], a[j + 1] = a[j + 1], a[j]; s += 1
                comp += c; sw += s; passes.append(a[:])
                if not s: break
            def chk(o, a=sorted(L), n=len(L), passes=passes, comp=comp, sw=sw):
                if n == 1: return eq(o.ans[0], str(a[0]))
                return eq(o.ans[0], ', '.join(map(str, a))) or eq([[int(x) for x in r[1:n + 1]] for r in o.rows[2:]], passes) or eq(re.findall(r'\d+', o.work[0]), [str(len(passes)), str(comp), str(sw)])
        else:
            def merge(a):
                if len(a) < 2: return a, 0
                (x, p), (y, q) = merge(a[:len(a) // 2]), merge(a[len(a) // 2:])
                r, c = [], p + q
                while x and y:
                    c += 1
                    r.append((x if x[0] <= y[0] else y).pop(0))
                return r + x + y, c
            s, c = merge(L[:])
            def chk(o, s=s, c=c): return eq(o.ans[0], ', '.join(map(str, s))) or (None if len(s) == 1 or any(x.startswith('%d comparison' % c) for x in o.notes) else '%d comparisons' % c)
        l.append(('Sort a List;%s;%d;0' % (','.join(map(str, L)), i & 1), chk))
    cases('Sort a List', l)
@test
def search():
    l = []
    for i in range(80):
        L = sorted(R.sample(range(100), R.randrange(1, 14)))
        x = R.choice(L) if R.random() < .6 else R.randrange(100)
        if i & 1:
            R.shuffle(L); n = L.index(x) + 1 if x in L else len(L)
        else:
            lo, hi, n = 0, len(L) - 1, 0
            while lo <= hi:
                m = (lo + hi) // 2; n += 1
                if L[m] == x: break
                if L[m] < x: lo = m + 1
                else: hi = m - 1
        def chk(o, L=L, x=x, n=n):
            f = o.ans[0].startswith('Found')
            return eq(f, x in L) or (eq(int(o.ans[0].split()[-1]), L.index(x)) if f else None) or (None if any(re.match(r'%d (items? looked at|compared)' % n, w) for w in o.work) else '%d looked at' % n)
        l.append(('Search a List;%s;%d;%d' % (','.join(map(str, L)), x, i & 1), chk))
    cases('Search a List', l)
@test
def graph():
    l = []
    for i in range(90):
        V = 'ABCDEFGH'[:R.randrange(2, 9)]
        E = {}
        for k in range(1, len(V)): E[V[R.randrange(k)], V[k]] = R.randrange(1, 20)
        for _ in range(R.randrange(0, 5)):
            a, b = R.sample(V, 2)
            if (a, b) not in E and (b, a) not in E: E[a, b] = R.randrange(1, 20)
        way = i % 4 == 3
        adj = {v: {} for v in V}
        for (a, b), w in E.items():
            adj[a][b] = w
            if not way: adj[b][a] = w
        s, t = V[0], V[-1]
        do = i % 3
        spec = 'Graphs, Dijkstra;%s;;%d;%d;%s;%s' % (','.join('%s%s%s' % (a, b, '' if do else w) for (a, b), w in E.items()), way, do, s, t)
        if do == 0:
            d, h = {}, [(0, s)]
            while h:
                x, v = heapq.heappop(h)
                if v in d: continue
                d[v] = x
                for u, w in adj[v].items(): heapq.heappush(h, (x + w, u))
            def chk(o, d=d, adj=adj, s=s, t=t):
                if t not in d: return None if 'No' in o.ans[0] else 'there is no way'
                path, n = o.ans[0].rsplit(':', 1)
                p = path.split(' -> ')
                if eq(int(n), d[t]) or p[0] != s or p[-1] != t: return 'wanted %d' % d[t]
                return eq(sum(adj[a][b] for a, b in zip(p, p[1:])), d[t])
        else:
            order, seen = [], set()
            if do == 1:
                q = [s]; seen = {s}
                while q:
                    v = q.pop(0); order.append(v)
                    for u in sorted(adj[v]):
                        if u not in seen: seen.add(u); q.append(u)
            else:
                def go(v):
                    seen.add(v); order.append(v)
                    for u in sorted(adj[v]):
                        if u not in seen: go(u)
                go(s)
            def chk(o, order=order): return eq(o.ans[0], 'Order: ' + ', '.join(order))
        l.append((spec, chk))
    cases('Graphs', l)
@test
def tree():
    l = []
    for i in range(50):
        L = R.sample(range(100), R.randrange(1, 12))
        root = None
        def ins(t, x): return [None, x, None] if t is None else [ins(t[0], x), t[1], t[2]] if x < t[1] else [t[0], t[1], ins(t[2], x)]
        for x in L: root = ins(root, x)
        def walk(t, k): return [] if t is None else ([t[1]] if k == 0 else []) + walk(t[0], k) + ([t[1]] if k == 1 else []) + walk(t[2], k) + ([t[1]] if k == 2 else [])
        want = [', '.join(map(str, walk(root, k))) for k in range(3)]
        l.append(('Trees;0;%s;' % ','.join(map(str, L)), lambda o, want=want: eq([a.split(': ')[1] for a in o.ans[:3]], want)))
    cases('Trees', l)
@test
def rpn():
    l = []
    def ex(d):
        if d == 0 or R.random() < .25: return R.randrange(1, 30)
        return (R.choice('+-*/'), ex(d - 1), ex(d - 1))
    def inf(t, up=0, right=False):
        if isinstance(t, int): return str(t)
        p = 1 if t[0] in '+-' else 2
        s = inf(t[1], p) + t[0] + inf(t[2], p, True)
        return '(' + s + ')' if p < up or (p == up and right) else s
    def post(t): return [str(t)] if isinstance(t, int) else post(t[1]) + post(t[2]) + [t[0]]
    def val(t):
        if isinstance(t, int): return t
        a, b = val(t[1]), val(t[2])
        return a + b if t[0] == '+' else a - b if t[0] == '-' else a * b if t[0] == '*' else a / b
    dv = lambda s: s.replace('\xb8', '/').replace('\xb9', '/').replace('\xa9', '*').replace('\xd7', '*')
    while len(l) < 90:
        t = ex(3)
        if isinstance(t, int): continue
        try: v = val(t)
        except ZeroDivisionError: continue
        k = len(l) % 3
        p = post(t)
        if k == 0: l.append(('Reverse Polish (RPN);0;' + inf(t), lambda o, p=p: eq(dv(o.ans[0]).split(), p)))
        elif k == 1: l.append(('Reverse Polish (RPN);1;' + ','.join(p), lambda o, v=v: None if abs(float(re.findall(r'-?[\d.]+(?:e-?\d+)?$', re.sub(r'[\xa9\xd7]10\^', 'e', o.ans[0]))[0]) - v) <= 1e-4 * max(1, abs(v)) else 'wanted %r' % v))
        else: l.append(('Reverse Polish (RPN);2;' + ','.join(p), lambda o, v=v, p=p: None if abs(eval(dv(o.ans[0])) - v) < 1e-6 * max(1, abs(v)) else 'wanted the value %r' % v))
    cases('Reverse Polish', l)

# ---- data structures
@test
def hashing():
    l = []
    for i in range(50):
        m = R.randrange(3, 14)
        K = R.sample(range(1, 500), R.randrange(1, m + 1))
        T, col = [''] * m, 0
        for k in K:
            j = k % m
            if T[j]: col += 1
            while T[j]: j = (j + 1) % m
            T[j] = str(k)
        l.append(('Hash Table;%s;%d;0' % (','.join(map(str, K)), m), lambda o, T=T, col=col: eq([(r + [''])[1] for r in o.rows[1:]], T) or eq(int(o.ans[0].split()[0]) if o.ans[0][0].isdigit() else 0, col)))
    cases('Hash Table', l)
@test
def vectors():
    l = []
    for i in range(40):
        n = R.choice((2, 2, 3, 4))
        u, v = ([R.randrange(-9, 10) for _ in range(n)] for _ in range(2))
        s = R.randrange(2, 6)
        def chk(o, u=u, v=v, s=s):
            t = o.text.replace('\x10', '-').replace('\x87', '-')
            for want in ('u.v = %d' % sum(a * b for a, b in zip(u, v)), 'u + v = %s' % [a + b for a, b in zip(u, v)], 'u - v = %s' % [a - b for a, b in zip(u, v)], '%d u = %s' % (s, [s * a for a in u])):
                if want not in t: return 'not there: ' + want
        l.append(('Vectors, Dot Product;%s;%s;%d;;' % (','.join(map(str, u)), ','.join(map(str, v)), s), chk))
    cases('Vectors', l)
@test
def sets():
    l = []
    for i in range(40):
        A, B = (R.sample(range(10), R.randrange(1, 6)) for _ in range(2))
        if i % 5 == 0: B = R.sample(A, max(1, len(A) - 1))
        def chk(o, A=set(A), B=set(B)):
            got = [set(re.findall(r'\d+', re.search(r'\{(.*?)\}', w).group(1))) if '{' in w else set() for w in o.work[:4]]
            return eq(got, [set(map(str, x)) for x in (A | B, A & B, A - B, B - A)]) or eq('%d pairs' % (len(A) * len(B)) in o.work[4] or len(A) * len(B) == 1, True)
        l.append(('Sets;%s;%s' % (','.join(map(str, A)), ','.join(map(str, B))), chk))
    cases('Sets', l)

# ---- theory of computation
@test
def fsm():
    l = []
    for i in range(50):
        n = R.randrange(1, 5)
        d = {(q, c): R.randrange(n) for q in range(n) for c in '01'}
        acc = R.sample(range(n), R.randrange(1, n + 1))
        w = ''.join(R.choice('01') for _ in range(R.randrange(0, 10)))
        q = 0
        for c in w: q = d[q, c]
        l.append(('Finite State Machine;%s;S0;%s;%s' % (w, ','.join('S%d' % a for a in acc), '\n'.join('S%d,%s,S%d' % (a, c, b) for (a, c), b in d.items())),
                  lambda o, ok=q in acc, q=q: eq(o.ans[0].startswith('Accepted'), ok) or (None if o.ans[0].endswith('S%d' % q) else 'ends in S%d' % q)))
    cases('Finite State Machine', l)
@test
def turing():
    l = []
    P = {'inc': ('S0,0,S0,0,R\nS0,1,S0,1,R\nS0,_,S1,_,L\nS1,1,S1,0,L\nS1,0,SH,1,L\nS1,_,SH,1,L', lambda w: bin(int(w, 2) + 1)[2:].zfill(len(w))),
         'not': ('S0,0,S0,1,R\nS0,1,S0,0,R\nS0,_,SH,_,L', lambda w: ''.join('10'[int(c)] for c in w)),
         'par': ('S0,0,S0,0,R\nS0,1,S1,1,R\nS1,0,S1,0,R\nS1,1,S0,1,R\nS0,_,SH,0,R\nS1,_,SH,1,R', lambda w: w + str(w.count('1') % 2))}
    for i in range(45):
        w = ''.join(R.choice('01') for _ in range(R.randrange(1, 8)))
        p, f = P[list(P)[i % 3]]
        l.append(('Turing Machine;%s;S0;1;SH;%s' % (w, p), lambda o, t=f(w): eq(re.sub('[^01]', '', o.ans[0].split(':')[1]), t)))
    cases('Turing Machine', l)
@test
def regex():
    l = []
    def rx(d):
        k = R.random()
        if d == 0 or k < .3: return R.choice('ab')
        if k < .55: return rx(d - 1) + rx(d - 1)
        if k < .75: return '(' + rx(d - 1) + '|' + rx(d - 1) + ')'
        return '(' + rx(d - 1) + ')' + R.choice('*+?')
    for i in range(80):
        r = rx(3)
        W = [''.join(R.choice('ab') for _ in range(R.randrange(1, 6))) for _ in range(6)]
        W = list(dict.fromkeys(W))
        all_ = [''.join(x) for n in range(0, 5) for x in itertools.product('ab', repeat=n)]
        def chk(o, r=r, W=W, first=[x for x in all_ if re.fullmatch(r, x)]):
            e = eq([x[1] for x in o.rows[1:]], ['Yes' if re.fullmatch(r, x) else 'No' for x in W])
            got = [w for w in o.work if w.startswith('Shortest')]
            if e or not got: return e
            g = [x.strip() for x in got[0].split(':')[1].split(',')]
            g = ['' if 'empty' in x or not re.fullmatch('[ab]+', x) else x for x in g]
            return next(('%r does not match' % x for x in g if not re.fullmatch(r, x)), None) or (eq(sorted(g[:3], key=len), sorted(first[:3], key=len)) if len(first) >= 3 and len(set(map(len, first[:4]))) == 4 else None)
        l.append(('Regular Expression;%s;%s' % (r, ','.join(W)), chk))
    cases('Regular Expression', l)
@test
def bnf():
    l = []
    D = '<DIGIT>::=' + '|'.join('0123456789')
    G = [('INT', '<INT>::=<DIGIT>|<DIGIT><INT>\n' + D, lambda s: bool(re.fullmatch(r'\d+', s)), '0123A'),
         ('NUM', '<NUM>::=<INT>|-<INT>|<INT>.<INT>\n<INT>::=<DIGIT>|<INT><DIGIT>\n' + D, lambda s: bool(re.fullmatch(r'\d+|-\d+|\d+\.\d+', s)), '12.-'),
         ('ID', '<ID>::=<L>|<ID><L>|<ID><D>\n<L>::=' + 'A|...|Z' + '\n<D>::=0|1|2', lambda s: bool(re.fullmatch('[A-Z][A-Z012]*', s)), 'AZ012'),
         ('B', '<B>::=()|(<B>)|<B><B>', lambda s: bal(s), '()')]
    def bal(s):
        n = 0
        for c in s:
            n += 1 if c == '(' else -1
            if n < 0: return False
        return n == 0 and bool(s)
    for i in range(80):
        name, g, f, al = G[i % 4]
        s = ''.join(R.choice(al) for _ in range(R.randrange(1, 7)))
        l.append(('BNF;%s;%s;%s' % (s, name, g), lambda o, ok=f(s): 'error' if o.err else eq(o.ans[0].startswith('Yes'), ok)))
    cases('BNF', l)

# ---- networks, ciphers, compression
@test
def ip():
    l = []
    for i in range(60):
        a, b, n = R.randrange(1 << 24, 0xdfffffff), None, R.randrange(8, 31)
        b = a ^ R.randrange(1 << R.randrange(1, 32))
        I = ipaddress.ip_network((a, n), strict=False)
        mask = str(n) if i & 1 else str(I.netmask)
        same = ipaddress.ip_address(b) in I
        def chk(o, I=I, same=same):
            for w in ('= %d' % (I.num_addresses - 2), 'From %s to %s' % (I[1], I[-2]), str(I.broadcast_address)):
                if w not in o.text: return 'not there: ' + w
            return eq(o.ans[0], 'Network ID %s' % I[0]) or eq(o.ans[1].startswith('Same'), same)
        l.append(('IP Address, Subnet;%s;%s;%s' % (ipaddress.ip_address(a), mask, ipaddress.ip_address(b)), chk))
    cases('IP Address, Subnet', l)
@test
def ciphers():
    l = []
    A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for i in range(60):
        t = ''.join(R.choice(A + ' ') for _ in range(R.randrange(1, 12))).strip() or 'A'
        k = R.randrange(1, 26)
        if i % 3 < 2:
            w = ''.join(A[(A.index(c) + (k if i % 3 == 0 else -k)) % 26] if c in A else c for c in t)
            l.append(('Caesar Cipher;%s;%d;%d' % (t, i % 3, k), lambda o, w=w: eq(o.ans[0], w)))
        else:
            t = t.replace(' ', 'X')
            key = ''.join(R.choice(A) for _ in t)
            b = R.choice((0, 1, 2))
            f = [lambda c: format(ord(c), '07b'), lambda c: format(ord(c), '08b'), lambda c: format(ord(c) - 65, '05b')][b]
            w = ''.join(format(int(f(x), 2) ^ int(f(y), 2), '0%db' % len(f(x))) for x, y in zip(t, key))
            l.append(('Vernam Cipher;%s;0;%s;0;%d' % (t, key, b), lambda o, w=w: eq(''.join(o.ans[0].split()), w)))
    cases('Caesar, Vernam', l)
@test
def compress():
    l = []
    for i in range(50):
        if i & 1:
            s = ''.join(c * R.randrange(1, 9) for c in R.choices('WBR', k=R.randrange(1, 7)))
            g = [(k, len(list(v))) for k, v in itertools.groupby(s)]
            l.append(('Compression;%s;;0;8;8' % s, lambda o, g=g: eq([x.split() for x in o.ans[0].split(', ')], [[a, str(n)] for a, n in g]) or eq('= %d bits' % (len(g) * 16) in o.text, True)))
        else:
            W = R.choices(['THE', 'CAT', 'DOG', 'AND', 'SAT', 'ON'], k=R.randrange(2, 8))
            o_ = list(dict.fromkeys(W))
            l.append(('Compression;%s;;1;8;8' % ' '.join(W), lambda o, w=[str(o_.index(x) + 1) for x in W]: eq(o.ans[0].split(), w)))
    for i in range(30):                       # the colours of a row of pixels
        s = [x for _ in range(R.randrange(1, 8)) for x in [R.choice((0, 7, 24, 255))] * R.randrange(1, 4)]
        g = [(len(list(v)), k) for k, v in itertools.groupby(s)]
        l.append(('Compression;%s;;0;8;8' % ','.join(map(str, s)), lambda o, g=g, n=len(s):
                  None if n == 1 else eq(o.ans, ['Before %d bytes, after %d bytes' % (n, 2 * len(g)), ', '.join('%d, %d' % x for x in g)])))
    cases('Compression', l)
@test
def rates():
    l = []
    for i in range(20):
        n, b = R.randrange(1, 7), R.randrange(1, 50) * 100
        l.append(('Bit Rate, Baud Rate;0;%d;%d' % (b, 2 ** n), lambda o, w=n * b: eq('%d bit/s' % w in o.ans[0], True)))
    cases('Bit rate, baud rate', l)

# ---- mistakes and sizes
@test
def mistakes():
    err = lambda *w: lambda o: None if o.err and all(x in o.err for x in w) else 'wanted an error with %r' % (w,)
    has = lambda *w: lambda o: None if not o.err and all(x in re.sub(r'\n#\+ *', ' ', o.raw) for x in w) else 'wanted %r' % (w,)
    names = subprocess.run([SIM, 'SQUARE'], capture_output=True, env=dict({k: v for k, v in env.items() if k != 'SIM_CSSTDIN'}, SIM_CSLIST='1')).stderr.decode('latin1').split('\n')
    l = [(s, err()) for s in ('Simplify;', 'Truth Table;', 'Are They Equal?;;', 'Expression from a Table;1;', 'Assembly Language;;;0;0;1;', 'Pseudocode;;', 'Sort a List;;0;0', 'Search a List;;;0',
         'Graphs, Dijkstra;;;0;0;A;B', 'Trees;0;;', 'Reverse Polish (RPN);0;', 'Reverse Polish (RPN);1;', 'Hash Table;;10;0', 'Vectors, Dot Product;;;;;', 'Finite State Machine;01;S0;S0;', 'Turing Machine;1;S0;1;SH;',
         'Regular Expression;;', 'BNF;1;INT;', 'IP Address, Subnet;;24;', 'Caesar Cipher;;0;3', 'Vernam Cipher;;0;;0;0', 'Compression;;;0;8;8')]
    l += [('Simplify;A+', err()), ('Simplify;(A*B', has('= A.B')), ('Simplify;A*B)', err()), ('Simplify;A*B*C*D*E*F*G', err('6')), ('Simplify;A2 B', has('A2.B')),
          ('Simplify;AB+-AB', has('= B')), ('Simplify;' + '-(' * 30 + 'A' + ')' * 30, has('= A')), ('Simplify;' + '-(' * 90 + 'A' + ')' * 90, lambda o: None if o.raw else 'nothing came back'),
          ('Truth Table;A*B*C*D*E*F;0', err('5')), ('Truth Table;A*B*C*D*E+-(A/B);0', has('| ')), ('Vernam Cipher;LONGERTEXTS;0;QWERTYUIOPA;0;0', has('= 0011101 0011000')), ('Sort a List;%s;0;0' % ','.join(map(str, range(30, 0, -1))), lambda o: None if o.raw else 'nothing'),
          ('Sort a List;5,5,5;0;0', has('1 pass')), ('Search a List;5,1,3;3;0', err('order')), ('Graphs, Dijkstra;AB,XX;;0;0;A;B', err('distance')), ('Graphs, Dijkstra;AB1,CD1;;0;0;A;D', has('No')),
          ('Pseudocode;;WHILE 1 = 1\nX <- 1\nENDWHILE', has('does not end')), ('Pseudocode;;WHILE 1 = 1\nX <- 1', err('ENDWHILE')), ('Pseudocode;;X <- 1 / 0', err('0')), ('Pseudocode;;X <- Y', err('Y has')),
          ('Pseudocode;;L <- [1,2]\nX <- L[2]', err('item')), ('Pseudocode;;x <- 1\nwhile x < 3\nx <- x + 1\nendwhile', has('X=3')), ('Pseudocode;;ENDIF', err('IF')),
          ('Assembly Language;;;0;0;1;L:\nB L', has('does not reach')), ('Assembly Language;;;0;0;1;ADD R1', err()), ('Assembly Language;;;0;0;1;B NOWHERE', err('label')),
          ('Hash Table;1,2,3;2;0', err('More keys')), ('Hash Table;1;0;0', err()), ('Reverse Polish (RPN);0;(3+4', err()), ('Reverse Polish (RPN);1;3,+', err()), ('Reverse Polish (RPN);1;3,4', err()), ('Reverse Polish (RPN);1;3,0,/', err()),
          ('IP Address, Subnet;300.1.1.1;24;', err()), ('IP Address, Subnet;10.0.0.1;255.0.255.0;', err()), ('IP Address, Subnet;10.0.0.1;33;', err()),
          ('Turing Machine;1;S0;1;SH;S0,1,S0,1,R\nS0,_,S0,_,R', has('step')), ('Turing Machine;0;S0;1;SH;S0,1,S0,1,R', has('S0')), ('Finite State Machine;0;S0;S0;S0,1,S0', lambda o: None if o.raw else 'nothing'),
          ('Regular Expression;(a|b;a', err('bracket')), ('Regular Expression;*a;a', err()), ('Regular Expression;(a*)*b;aab', has('Yes')), ('BNF;11;INT;<INT>::=<INT><INT>|1', has('Yes')), ('BNF;1;INT;<INT>::=<NO>', err('NO')),
          ('Recursive Function;1;5;0;1;N*F(N)', err('stops')), ('Recursive Function;0;4,x;0;0;X', err('numbers')), ('Recursive Function;1;25;1;N;F(N-1)+F(N-2)', err('stops')),
          ('Truth Table;-(A+B)*C;0', has('1. OR: A, B', '2. NOT: A+B', '3. AND: ~(A+B), C')), ('Bits, Buses, Opcodes;2;36;16;', has('= 128 GiB')),
          ('Vernam Cipher;HELLO;0;AB;0;0', err()), ('Caesar Cipher;KHOOR;2;', has('HELLO'))]
    cases('Mistakes, sizes', l)

# ---- the C++ pages: each shows its code and what it prints, in English; the source is notes/cpp
@test
def pages():
    sys.path.insert(0, '../tools')
    from cpp_pages import parse
    def shows(p):
        def chk(o):
            have = [l.rstrip() for l in o.work]
            miss = [c for c in p['@code'] + p['@out'] if c.strip() and c.rstrip() not in have]
            return None if not miss else 'not on the page: %r' % miss[:3]
        return chk
    cases('C++ pages', [(p['name'], shows(p)) for ch in parse() for p in ch['pages']])

# ---- the way there
def keys(k, **more):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', **more)
    for x in ('SIM_RAD', 'SIM_LOWER') + (() if 'SIM_VANILLA' in more else ('SIM_VANILLA',)): e.pop(x, None)
    return subprocess.run([SIM] + k.split(), capture_output=True, env=e, timeout=60).stderr.decode('latin1')
@test
def ways():
    global good, tot
    CS = 'LEFT OK '            # (HOME's last: Science before it is one icon)
    ex = lambda t, i: CS + 'DOWN ' * t + 'OK ' + 'DOWN ' * i + 'OK TOOLS OK UP OK'
    l = [('HOME, the last subject', 'LEFT', ['Comp Science']), ('its topics', CS, ['Boolean Algebra', 'Trace Tables', 'Algorithms']),
         ('Simplify typed', CS + 'DOWN OK OK MINUS LPAR ALPHA 4 MUL ALPHA 5 RPAR EXE EXE', ['BNLINE']), ('Truth Table', ex(1, 1), ['BNLINE']), ('Assembly', ex(2, 0), ['|100|101|102|']), ('Pseudocode', ex(2, 1), ['Output']),
         ('Sort', ex(3, 0), ['Compared']), ('Dijkstra', ex(3, 2), ['Visit']), ('Hash', ex(4, 0), ['collision']), ('FSM', ex(5, 0), ['Rejected']), ('IP', ex(6, 0), ['192.168.32.0']), ('a fact page', CS + 'UP UP OK OK', ['Half adder']), ('C++ Programming', CS + 'UP OK', ['C++ Basics', 'Branches, loops']), ('a C++ page', CS + 'UP OK DOWN OK OK', ['What it is'])]
    bad = 0
    for name, k, want in l:
        tot += 1
        t = keys(k)
        miss = [w for w in want if w not in t]
        if miss: bad += 1; print('ways/%s: not on the screen: %s' % (name, miss))
        else: good += 1
    LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
    def found(w):
        t = keys('CATALOG ' + ' '.join(LET[c] for c in w))
        return [x.split(' ', 3)[3] for x in t[t.rfind('KEY '):].split('\n') if x.startswith('TEXT ') and x.count(' ') >= 3 and 'Search:' not in x]
    # HOME search: the specification's words, the tool first; what is maths too has maths first
    S = {'TRUTH TABLE': 'Truth Table', 'DE MORGAN': 'Simplify', 'BOOLEAN': 'Simplify', 'DIJKSTRA': 'Graphs', 'SHORTEST PATH': 'Graphs', 'HASH TABLE': 'Hash Table', 'BUBBLE SORT': 'Sort', 'BINARY SEARCH': 'Search a', 'TURING': 'Turing',
         'REGULAR EXPRESSION': 'Regular Expression', 'BNF': 'BNF', 'TRACE TABLE': 'Assembly', 'SUBNET': 'IP Address', 'BAUD RATE': 'Bit Rate', 'CAESAR': 'Caesar', 'VERNAM': 'Vernam', 'RUN LENGTH': 'Compression', 'FLOATING POINT': 'Floating',
         'STATE MACHINE': 'Finite State', 'CHECKSUM': 'Parity', 'SAMPLE RATE': 'File Size', 'REVERSE POLISH': 'Reverse', 'FETCH EXECUTE': 'Processor', 'SQL': 'SQL', 'INTERRUPT': 'Processor', 'BIG O': 'Big-O', 'COMPUTER SCIENCE': 'Computer Science'}
    for w, name in S.items():
        tot += 1
        f = found(w)
        if f and f[0].startswith(name): good += 1
        else: bad += 1; print('search/%s: wanted %s first, got %s' % (w, name, f[:3]))
    for w in ('VECTOR', 'GRAPH', 'SIMPLIFY', 'CONVEX', 'DOT PRODUCT', 'MATRIX', 'NETWORK DIAGRAM'):
        tot += 1
        f = found(w)
        if f and 'Computer Science' not in f[0]: good += 1
        else: bad += 1; print('search/%s: maths first, got %s' % (w, f[:3]))
    l += [0] * (len(S) + 7)
    tot += 1
    t = keys('LEFT OK', SIM_VANILLA='1') + keys('SQRT UP OK', SIM_VANILLA='1')
    if 'Computer Science' in t or 'Comp Science' in t: bad += 1; print('ways/+ off: Computer Science is there')
    else: good += 1
    print('%-34s %d/%d' % ('From HOME', len(l) + 1 - bad, len(l) + 1))

for f in tests: f()
print('v200cs: passed %d of %d' % (good, tot))
sys.exit(good != tot)
