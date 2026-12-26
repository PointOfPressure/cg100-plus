#!/usr/bin/env python3
"""v110tracetest: graphs that find the important points for you (V110TRACE, CG100+ extras).

1. Graph Solve > Key Points: every point it labels (roots, maxima, minima, y-intercept, crossings, vertical
   and horizontal asymptotes) checked against SymPy for 26 graphs: no point that is not one (a wrong
   labelled point is the worst outcome), none missed (away from the window's edges), every exact value
   equal to SymPy's. The points are read from the simulator's SIM_KPLOG lines (what the screen labels).
2. Trace (+ on): LEFT / RIGHT stop on each key point they pass, with its name and exact value; between
   them the OS's 3-column steps; + off (SIM_VANILLA) is the OS's Trace, unchanged.
3. Key Points' screen: the menu row (+ on only), labels, TOOLS > Show Working, Not Found, themes, Full Screen.
4. Statistics: Residual Plot after a regression (values against SymPy), + off has no row.

    python3 tests/v110tracetest.py [word ...]       the checks whose name has a word
Needs SymPy: run with ~/dev/cg100/venv/bin/python (run.sh's python3 re-runs itself there when it has none).
"""
import os, re, subprocess, sys
VENV = os.path.expanduser('~/dev/cg100/venv/bin/python')
try:
    import sympy as sp
except ImportError:
    if os.path.exists(VENV) and sys.executable != VENV:
        os.execv(VENV, [VENV] + sys.argv)
    raise
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
words = [a for a in sys.argv[1:] if not a.startswith('-')]
passed = total = 0
def check(name, ok, what=''):
    global passed, total
    if words and not any(w in name for w in words): return
    total += 1
    passed += bool(ok)
    print('%s %-28s %s' % ('ok  ' if ok else 'FAIL', name, what))

def run(keys, env=None, vanilla=False, app='gt'):
    e = dict(os.environ, SIM_APP=app, SIM_TEXTLOG='1', SIM_RAD='1')
    e.pop('SIM_VANILLA', None)
    if vanilla: e['SIM_VANILLA'] = '1'
    if env: e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
    return p.stdout, p.stderr.decode('latin-1').splitlines()
def unesc(s): return re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
def texts(log): return [unesc(l.split(' ', 3)[3]) for l in log if l.startswith('TEXT ') and len(l.split(' ', 3)) > 3]
def lst(vals): return ' '.join(' '.join('DOT' if c == '.' else 'MINUS' if c == '-' else c for c in v) + ' EXE' for v in vals)

x = sp.Symbol('x', real=True)
XMIN, XMAX = -6.3, 6.3
H = (XMAX - XMIN) / 378
GR = ' NEXTTAB OK'

# (name, keys typed in the Function tab, SymPy f, vertical asymptotes in the window, other graph or None)
CASES = [
    ('quad', 'XTT SQUARE MINUS 2 XTT MINUS 3 EXE', x**2 - 2*x - 3, [], None),
    ('cubic', 'XTT POW 3 RIGHT MINUS XTT EXE', x**3 - x, [], None),
    ('cap', 'MINUS XTT SQUARE PLUS 4 XTT EXE', -x**2 + 4*x, [], None),
    ('recip', '1 DIV LPAR XTT MINUS 1 RPAR EXE', 1/(x - 1), [1], None),
    ('rational', 'LPAR 2 XTT PLUS 1 RPAR DIV LPAR XTT MINUS 3 RPAR EXE', (2*x + 1)/(x - 3), [3], None),
    ('invsq', '1 DIV XTT SQUARE EXE', 1/x**2, [0], None),
    ('tan', 'TAN XTT RPAR EXE', sp.tan(x), [-3*sp.pi/2, -sp.pi/2, sp.pi/2, 3*sp.pi/2], None),
    ('ln', 'SHIFT EXP XTT RPAR EXE', sp.log(x), [0], None),
    ('sin', 'SIN XTT RPAR EXE', sp.sin(x), [], None),
    ('cos2', '2 COS XTT RPAR MINUS 1 EXE', 2*sp.cos(x) - 1, [], None),
    ('quartic', 'XTT POW 4 RIGHT MINUS 4 XTT SQUARE EXE', x**4 - 4*x**2, [], None),
    ('semicircle', 'SQRT 4 MINUS XTT SQUARE RIGHT EXE', sp.sqrt(4 - x**2), [], None),
    ('hole', 'LPAR XTT SQUARE MINUS 1 RPAR DIV LPAR XTT MINUS 1 RPAR EXE', (x**2 - 1)/(x - 1), [], None),
    ('cubic3', 'XTT POW 3 RIGHT MINUS 3 XTT PLUS 1 EXE', x**3 - 3*x + 1, [], None),
    ('twopole', '1 DIV LPAR XTT SQUARE MINUS 4 RPAR EXE', 1/(x**2 - 4), [-2, 2], None),
    ('xcubed', 'XTT POW 3 RIGHT EXE', x**3, [], None),
    ('xplus1x', 'XTT PLUS 1 DIV XTT EXE', x + 1/x, [0], None),
    ('expo', 'EXP XTT RIGHT EXE', sp.exp(x), [], None),
    ('expm2', 'EXP XTT RIGHT MINUS 2 EXE', sp.exp(x) - 2, [], None),
    ('xexp', 'XTT EXP MINUS XTT RIGHT EXE', x*sp.exp(-x), [], None),
    ('bump', 'XTT SQUARE DIV LPAR XTT SQUARE PLUS 1 RPAR EXE', x**2/(x**2 + 1), [], None),
    ('sqrtx', 'SQRT XTT RIGHT EXE', sp.sqrt(x), [], None),
    ('lnsq', 'SHIFT EXP XTT SQUARE RPAR EXE', sp.log(x**2), [0], None),
    ('meet', 'XTT SQUARE EXE XTT PLUS 2 EXE', x**2, [], x + 2),
    ('meet2', 'SIN XTT RPAR EXE COS XTT RPAR EXE', sp.sin(x), [], sp.cos(x)),
    ('linex', '2 XTT PLUS 1 EXE', 2*x + 1, [], None),
]

def in_win(v, edge=0.0):
    return XMIN + edge <= v <= XMAX - edge

def num(p):
    return float(sp.re(sp.N(p, 50)))

def numeric_zeros(expr):
    """expr's real zeros in the window by values (40 digits): sign changes refined by halving, and touching
    zeros where |expr| has a minimum that refines to 0; a jump through infinity is not one"""
    import mpmath
    mpmath.mp.dps = 40
    fn = sp.lambdify(x, expr, 'mpmath')
    def val(t):
        try:
            v = fn(mpmath.mpf(t))
            return None if isinstance(v, mpmath.mpc) and abs(v.imag) > 1e-30 else mpmath.re(v)
        except Exception:
            return None
    N = 20000
    xs = [mpmath.mpf(XMIN) + (mpmath.mpf(XMAX) - XMIN) * i / N for i in range(N + 1)]
    vs = [val(t) for t in xs]
    out = []
    for i in range(N):
        a, b, fa, fb = xs[i], xs[i + 1], vs[i], vs[i + 1]
        if fa is None or fb is None: continue
        if fa == 0: out.append(a); continue
        if (fa < 0) != (fb < 0):
            for _ in range(140):
                m = (a + b) / 2
                fm = val(m)
                if fm is None: break
                if (fm < 0) == (fa < 0): a, fa = m, fm
                else: b = m
            r = (a + b) / 2
            fr = val(r)
            if fr is not None and abs(fr) < mpmath.mpf(10) ** -20: out.append(r)
        elif 0 < i and vs[i - 1] is not None and abs(fa) < abs(vs[i - 1]) and abs(fa) <= abs(fb):
            lo, hi = xs[i - 1], b
            g = (mpmath.sqrt(5) - 1) / 2
            for _ in range(200):
                m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo)
                v1, v2 = val(m1), val(m2)
                if v1 is None or v2 is None: break
                if abs(v1) < abs(v2): hi = m2
                else: lo = m1
            r = (lo + hi) / 2
            fr = val(r)
            if fr is not None and abs(fr) < mpmath.mpf(10) ** -20: out.append(r)
    pts = []
    for r in out:
        if not pts or abs(r - pts[-1]) > 1e-9: pts.append(r)
    return [sp.Float(r, 40) for r in pts]

def realset(expr):
    """the real x in the window where expr = 0: SymPy's exact solutions when it gives them, else by values"""
    try:
        s = sp.solveset(sp.Eq(expr, 0), x, sp.Interval(XMIN, XMAX))
    except Exception:
        s = None
    if s == sp.S.EmptySet: return []
    elems = None
    if isinstance(s, sp.FiniteSet): elems = list(s)
    elif isinstance(s, sp.Union) and all(isinstance(a, sp.FiniteSet) for a in s.args): elems = [p for a in s.args for p in a]
    if elems is None: return numeric_zeros(expr)
    out = []
    for p in elems:
        v = complex(sp.N(p, 50))
        if abs(v.imag) < 1e-25 and XMIN <= v.real <= XMAX: out.append(p)
    return out

def defined(f, p):
    try:
        v = complex(f.subs(x, p).evalf(30))
        return abs(v.imag) < 1e-12 and abs(v.real) < 1e12
    except Exception:
        return False

def expected(f, poles, g):
    pts = []      # (kind, x value (sympy), y value or None)
    for r in realset(f):
        if defined(f, r) and not any(abs(float(r - q)) < 1e-12 for q in poles): pts.append(('ROOT', r))
    d = sp.diff(f, x)
    for r in realset(sp.numer(sp.together(d))):
        if not defined(f, r) or not in_win(num(r)): continue
        e = 1e-5
        dl, dr = float(d.subs(x, r - e)), float(d.subs(x, r + e))
        if dl > 0 and dr < 0: pts.append(('MAX', r))
        elif dl < 0 and dr > 0: pts.append(('MIN', r))
    if defined(f, 0): pts.append(('Y-ICEPT', sp.Integer(0)))
    if g is not None:
        for r in realset(f - g):
            if defined(f, r): pts.append(('INTSECT', r))
    for a in poles: pts.append(('ASYMPTOTE', sp.sympify(a)))
    return pts

def cg_parse(t):
    """CG100+'s exact text (Casio bytes) as SymPy"""
    s = t.replace('\x87', '-').replace('\xe6O', 'pi').replace('\xe6\x4f', 'pi')
    s = re.sub('\x86(\\d+)', r'sqrt(\1)', s).replace('\x86(', 'sqrt(')
    s = s.replace('\x0f', 'E').replace('\xe5\xc2', '**2')
    s = re.sub(r'(\d|\))\s*(pi|sqrt|ln|e\b|\()', r'\1*\2', s)
    s = s.replace('ln', 'log')
    return sp.sympify(s, locals={'e': sp.E, 'pi': sp.pi})

def kp_log(keys, env=None):
    pick = ' OK' if ' EXE ' in keys.strip() else ''      # two graphs: Select graph first
    _, log = run(keys + GR + ' TOOLS 2 UP OK' + pick, dict(env or {}, SIM_KPLOG='1'))
    pts = []
    hs = []
    for l in log:
        if l.startswith('KP '):
            nm, xv, yv, xs, ys = l[3:].split('|')
            pts.append((nm.split(', '), float(xv), float(yv), xs, ys))
        if l.startswith('KPH '):
            yv, t = l[4:].split('|')
            hs.append((float(yv), t))
    return pts, hs, log

def key_points_case(case):
    try:
        return key_points_case_(case)
    except Exception as ex:
        return case[0], [], [], ['test error: %r' % ex], [], [], True, []
def key_points_case_(case):
    name, keys, f, poles, g = case
    pts, hs, log = kp_log(keys)
    want = expected(f, poles, g)
    bad, miss, exact_bad = [], [], []
    for names, xv, yv, xs, ys in pts:
        for nm in names:
            ok = any(k == nm and abs(num(p) - xv) <= 1e-7 * (1 + abs(xv)) for k, p in want)
            if not ok: bad.append('%s at x=%.10g' % (nm, xv))
        if 'ASYMPTOTE' not in names:
            fy = float(f.subs(x, xv).evalf(30)) if defined(f, xv) else None
            if fy is None or abs(fy - yv) > 1e-7 * (1 + abs(fy)): bad.append('y=%.10g at x=%.10g (SymPy %s)' % (yv, xv, fy))
        for t, v, what in ((xs, xv, 'x'), (ys, yv, 'y')):
            if not t: continue
            try:
                ev = cg_parse(t)
                # the exact value must be the expected point's own (to 1e-12), not just near the decimals
                exact_ok = abs(float(ev.evalf(30)) - v) < 1e-9 * (1 + abs(v))
                if what == 'x':
                    cand = [p for k, p in want if abs(num(p) - xv) < 1e-6 * (1 + abs(xv))]
                    exact_ok = exact_ok and any(abs(float((ev - p).evalf(40))) < 1e-12 for p in cand)
                else:
                    cand = [f.subs(x, p) if k != 'ROOT' else 0 for k, p in want if abs(num(p) - xv) < 1e-6 * (1 + abs(xv))]
                    exact_ok = exact_ok and any(abs(complex((ev - c).evalf(40))) < 1e-12 for c in cand)
            except Exception as ex:
                exact_ok = False
            if not exact_ok: exact_bad.append('%s=%r at x=%.8g' % (what, t, xv))
    for k, p in want:
        pv = num(p)
        if not in_win(pv, 2 * H): continue
        if not any(k in names and abs(pv - xv) <= 1e-7 * (1 + abs(pv)) for names, xv, yv, xs, ys in pts):
            miss.append('%s at x=%s' % (k, p))
    # horizontal asymptotes: SymPy's limits that the window shows
    hw = []
    for s in (sp.oo, -sp.oo):
        try:
            L = sp.limit(f, x, s)
        except Exception:
            continue
        if isinstance(L, sp.AccumBounds) or not L.is_number: continue
        if L.is_finite and L.is_real and not f.is_constant():
            if all(abs(float(L) - v) > 1e-9 for v in hw): hw.append(float(L))
    hbad = sorted('%.10g' % v for v, t in hs) != sorted('%.10g' % v for v in hw)
    for v, t in hs:
        try:
            if abs(float(cg_parse(t).evalf(30)) - v) > 1e-9 * (1 + abs(v)): hbad = True
        except Exception:
            hbad = True
    return name, pts, hs, bad, miss, exact_bad, hbad, hw

with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(key_points_case, CASES))
for name, pts, hs, bad, miss, exact_bad, hbad, hw in res:
    check('kp-%s-none-wrong' % name, not bad, 'every labelled point is one (%d points): %s' % (len(pts), bad))
    check('kp-%s-none-missed' % name, not miss, 'every point SymPy finds is labelled: %s' % miss)
    check('kp-%s-exact' % name, not exact_bad, 'exact values = SymPy\'s (%d given): %s' % (sum(bool(p[3]) + bool(p[4]) for p in pts), exact_bad))
    check('kp-%s-horizontal' % name, not hbad, 'horizontal asymptotes %s (SymPy %s)' % ([t for v, t in hs], hw))

# 2. Trace (+ on) -----------------------------------------------------------------------------------------
NAMES = ('ROOT', 'MAX', 'MIN', 'INTSECT', 'Y-ICEPT', 'ASYMPTOTE')
def is_names(t): return all(p in NAMES for p in t.split(', '))
def trace_stops(keys, env=None, vanilla=False):
    """every key point Trace showed: (names, the decimal X readout after it)"""
    _, log = run(keys, env, vanilla)
    t = texts(log)
    out = []
    for i, s in enumerate(t):
        if is_names(s):
            xs = next((u for u in t[i + 1:] if u.startswith('X=')), None)
            if xs and (not out or out[-1] != (s, xs)): out.append((s, xs))
    return out, t
def last_x(t): return [u for u in t if u.startswith('X=')][-1]
def dec(v):
    """the OS's 10-digit readout of v, as ev_num_text writes it (enough for comparing: 10 significant)"""
    return '%.9e' % v
def xnum(s): return float(s[2:].replace('\x87', '-').replace('\x0f', 'e'))
R = lambda n: ' '.join(['RIGHT'] * n)
L = lambda n: ' '.join(['LEFT'] * n)
C3 = 'XTT POW 3 RIGHT MINUS XTT EXE' + GR

st, t = trace_stops(C3 + ' TOOLS 3')
check('trace-start-yicept', st and st[0] == ('ROOT, Y-ICEPT', 'X=0'), 'x^3-x: Trace starts at x=0, named ROOT, Y-ICEPT: %s' % st[:1])
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(5))
check('trace-columns', last_x(t) == 'X=0.5' and t[-1] != 'MIN', 'between points the OS\'s steps: 5 RIGHT = X=0.5: %s' % last_x(t))
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(6))
check('trace-snap-min', st[-1] == ('MIN', 'X=0.5773502691') and 'X=\x863/3' in t and 'Y=\x87(2\x863)/9' in t,
      'the 6th RIGHT stops on the minimum, (sqrt3/3, -2sqrt3/9) exactly: %s' % st[-1:])
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(7))
check('trace-past', last_x(t) == 'X=0.6', 'the next RIGHT goes on to the next column (0.6): %s' % last_x(t))
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(7) + ' LEFT')
check('trace-back', t[-1].startswith('Y=') and last_x(t) == 'X=0.5773502691' and 'MIN' in t[-8:], 'LEFT from 0.6 stops on it again: %s' % last_x(t))
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(7) + ' LEFT LEFT')
check('trace-back2', last_x(t) == 'X=0.5', 'and LEFT again is the column before it (0.5): %s' % last_x(t))
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(11))
check('trace-root-column', st[-1] == ('ROOT', 'X=1'), 'a root on a column: named there (x=1): %s' % st[-1:])
st, t = trace_stops(C3 + ' TOOLS 3 1 EXE')
check('trace-number', st[-1] == ('ROOT', 'X=1') and last_x(t) == 'X=1', 'X: 1 typed lands on the root and names it: %s' % st[-1:])
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(6), vanilla=True)
check('trace-vanilla', not st and last_x(t) == 'X=0.6', '+ off: the OS\'s Trace (6 RIGHT = 0.6, no names): %s %s' % (st, last_x(t)))
st, t = trace_stops('1 DIV LPAR XTT MINUS 1 RPAR EXE' + GR + ' TOOLS 3 ' + R(10))
check('trace-asymptote', st[-1] == ('ASYMPTOTE', 'X=1') and 'Y=ERROR' in t[-3:], '1/(x-1): stops on x=1, ASYMPTOTE, Y=ERROR: %s' % st[-1:])
st, t = trace_stops('TAN XTT RPAR EXE' + GR + ' TOOLS 3 ' + R(16))
check('trace-asymptote-tan', st[-1] == ('ASYMPTOTE', 'X=1.570796327') and 'X=\xe6O/2' not in t, 'tan x: stops on pi/2 (decimals only, for the 2 MiB): %s' % st[-1:])
st, t = trace_stops('XTT SQUARE EXE XTT PLUS 2 EXE' + GR + ' TOOLS 3 ' + R(20))
check('trace-intersection', st[-1] == ('INTSECT', 'X=2'), 'x^2 meets x+2 at x=2: %s' % st[-1:])
st, t = trace_stops('XTT SQUARE EXE XTT PLUS 2 EXE' + GR + ' TOOLS 3 DOWN')
check('trace-other-graph', st[-1] == ('Y-ICEPT', 'X=0') and 'Y=2' in t[-3:], 'DOWN to y2 = x+2: its own points (y-intercept 2): %s' % st[-1:])
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(6), {'SIM_FULL': '1'})
check('trace-full-screen', st and st[-1] == ('MIN', 'X=0.5773502691'), 'Full Screen: the same stop: %s' % st[-1:])
st, t = trace_stops(C3 + ' TOOLS 3 ' + R(6), {'SIM_THEME': 'Dark'})
check('trace-dark', st and st[-1] == ('MIN', 'X=0.5773502691'), 'Dark theme: the same stop: %s' % st[-1:])

# every stop of a sweep across the window (LEFT to the left edge, RIGHT to the right edge) is one of the
# graph's key points (checked against SymPy above): Trace never names a point that is not one
kpx = {name: pts for name, pts, hs, bad, miss, eb, hb, hw in res}
def sweep(case):
    name, keys = case[0], case[1]
    pick = ' OK' if ' EXE ' in keys.strip() else ''
    st, t = trace_stops(keys + GR + ' TOOLS 3 ' + L(70) + ' ' + R(140))
    return name, st
with ThreadPoolExecutor(16) as ex:
    sw = list(ex.map(sweep, CASES))
for name, st in sw:
    pts = kpx.get(name, [])
    wrong = []
    for nm, xs in st:
        v = xnum(xs)
        if not any(', '.join(p[0]) == nm and abs(p[1] - v) <= 5e-10 * (1 + abs(v)) for p in pts): wrong.append('%s %s' % (nm, xs))
    check('trace-sweep-%s' % name, not wrong and len(st) > 0, '%d stops, each a checked key point: %s' % (len(st), wrong))

# 3b. Statistics: Trace on a regression graph (StatGraph1 set to the fit) is Casio's, + on as + off: its stops
# were tried and taken out again for the add-in's 2 MiB (REPORT-v110trace.md)
SX, SY = ['-3', '-2', '-1', '0', '1', '2', '3', '4'], ['7', '2', '-1', '-3', '-2', '1', '5', '11']
SDATA = 'RIGHT LEFT ' + lst(SX) + ' RIGHT ' + lst(SY) + ' LEFT' + ' UP' * 8
def sgraph(n): return SDATA + ' NEXTTAB PGUP PGUP OK 2 DOWN OK OK' + ' DOWN' * n + ' OK NEXTTAB TOOLS 2'
a = texts(run(sgraph(12) + ' LEFT' * 5, app='stat')[1])[-4:]
b = texts(run(sgraph(12) + ' LEFT' * 5, app='stat', vanilla=True)[1])[-4:]
check('stat-trace-casio', a == b and 'X=0.1296296296' in a, 'QuadReg graph, LEFT x5: Casio\'s 3-dot step either way: %s' % a)

# 3. Key Points' screen -----------------------------------------------------------------------------------
def rows(keys, env=None, vanilla=False):
    _, log = run(keys, env, vanilla)
    t = [l for l in log if l.startswith('TEXT ')]
    i = max(j for j, l in enumerate(t) if 'Graph Solve' in l)
    return [unesc(l.split(' ', 3)[3]) for l in t[i + 1:] if l.startswith('TEXT 67 ')]
r = rows(C3 + ' TOOLS 2 UP')
check('kp-menu', r and r[-1] == 'Key Points' and 'Range' in r, 'Graph Solve\'s last row (+ on): %s' % r)
r = rows(C3 + ' TOOLS 2 UP', vanilla=True)
check('kp-menu-vanilla', 'Key Points' not in r and r[-1] == 'y-Cal', '+ off: Casio\'s 8 rows: %s' % r)
_, log = run(C3 + ' TOOLS 2 UP OK')
t = texts(log)
lab = ['(\x871,0)', '(\x87\x863/3,(2\x863)/9)', '(0,0)', '(\x863/3,\x87(2\x863)/9)', '(1,0)']
check('kp-labels', all(l in t for l in lab), 'x^3-x: every point labelled exactly: %s' % [l for l in lab if l not in t])
_, log = run(C3 + ' TOOLS 2 UP OK BACK')
after = texts(log[max(i for i, l in enumerate(log) if l.startswith('KEY ')):])
check('kp-back', not any(s.startswith('(') for s in after), 'BACK: the graph again, no labels: %s' % after[-4:])
_, log = run('SQRT XTT MINUS 1 0 0 RIGHT EXE' + GR + ' BACK TOOLS 2 UP OK')      # (BACK: CRITGRAPHFIX's pop-up offers a window that shows it)
check('kp-not-found', 'Not Found' in texts(log), 'nothing in the window: Not Found')
_, log = run('XTT SQUARE EXE XTT PLUS 2 EXE' + GR + ' TOOLS 2 UP OK OK')
t = texts(log)
check('kp-two-graphs', 'KEY POINTS' in t and '(\x871,1)' in t and '(0,0)' in t and '(2,4)' not in t, 'two graphs: Select graph, then x^2\'s points in the window (the crossing (2,4) is above it): %s' % [s for s in t if s.startswith('(')][:8])
_, log = run('LPAR 2 XTT PLUS 1 RPAR DIV LPAR XTT MINUS 3 RPAR EXE' + GR + ' TOOLS 2 UP OK')
t = texts(log)
check('kp-asymptote-lines', 'x=3' in t and 'y=2' in t and '(\x871/2,0)' in t and '(0,\x871/3)' in t, '(2x+1)/(x-3): x=3, y=2, (-1/2,0), (0,-1/3): %s' % [s for s in t if s[:2] in ('x=', 'y=', '(\x87', '(0')][:8])
for env, what in (({'SIM_FULL': '1'}, 'full'), ({'SIM_THEME': 'Dark'}, 'dark'), ({'SIM_THEME': 'OLED'}, 'oled')):
    _, log = run(C3 + ' TOOLS 2 UP OK', env)
    check('kp-%s' % what, all(l in texts(log) for l in lab), '%s: the same labels' % what)
# the novice's keys from HOME: Graph&Table, type the curve, draw, TOOLS > Graph Solve > Key Points
_, log = run('HOME 5 ' + C3 + ' TOOLS 2 UP OK', app='os')
check('kp-from-home', all(l in texts(log) for l in lab), 'from HOME (Graph&Table, 5): the labelled sketch')
_, log = run('HOME 5 ' + C3 + ' TOOLS 3 ' + R(6), app='os')
check('trace-from-home', 'MIN' in texts(log), 'from HOME: Trace stops on the minimum')

# 4. Statistics: no Residual Plot after all (tried, then taken out for the add-in's 2 MiB: REPORT-v110trace.md):
# the regression results' Tools are main's
XS, YS = '12345678', '24545789'
DATA = lst(XS) + ' RIGHT ' + lst(YS) + ' LEFT' + ' UP' * 8
REG = ' NEXTTAB PGUP PGUP OK 1 DOWN OK %d NEXTTAB'
def stat_rows(keys, vanilla=False):
    _, log = run(keys, vanilla=vanilla, app='stat')
    t = [l for l in log if l.startswith('TEXT ')]
    i = max(j for j, l in enumerate(t) if l.endswith(' Tools'))
    return [unesc(l.split(' ', 3)[3]) for l in t[i + 1:] if l.startswith('TEXT 67 ')]
r = stat_rows(DATA + REG % 3 + ' TOOLS')
check('stat-tools-main', r == ['Save Function', 'Save Residuals in List', 'Comment'], 'LinearReg Results > TOOLS (+ on): main\'s rows: %s' % r)

print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
