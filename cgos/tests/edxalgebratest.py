#!/usr/bin/env python3
"""EDXALG: Edexcel A-level algebra (algebra, functions, sequences, lines and circles, exponential and log models, proof):
the parts of 9MA0/01 and /02 (June 2022, 2023, 2024) that lost marks, and others like them (REPORT-edx-algebra.md).
    tests/edxalgebratest.py [-v] [-k WORD] [--show]
Keys from HOME; the answers and lines are the mark schemes', or worked by hand / SymPy, never the program's own.
Prints 'passed N of M'."""
import os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from qnames import full
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = '../sim/build/sim'
V, SHOW = '-v' in sys.argv, '--show' in sys.argv
ONLY = sys.argv[sys.argv.index('-k') + 1] if '-k' in sys.argv else ''
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:600]))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return [LET[c] if c != ' ' else 'DOT' for c in w.upper()]
SYM = 'CATALOG UP EXE UP EXE'.split()          # Catalog > All > Symbol: sqrt ^ { } != < > <= >=
REL = {c: SYM + ['DOWN'] * (4 + k) + ['EXE'] for k, c in enumerate('≠<>≤≥')}
ABS = 'CATALOG DOWN DOWN DOWN EXE EXE'.split() # Catalog > Numeric Calc > Absolute Value (its template)
NAMES = (('sin(', ['SIN']), ('cos(', ['COS']), ('tan(', ['TAN']), ('ln(', ['SHIFT', 'EXP']), ('pi', ['SHIFT', '7']), ('theta', ['SHIFT', '2']))
def tok(s):
    """a typed expression as keys: frac{a}{b}, sqrt{a}, e^{a}, ^{a} (templates); x the x key, capitals ALPHA's letters"""
    out, i = [], 0
    def grp(i):
        d, j = 1, i + 1
        while d: d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        return s[i + 1:j - 1], j
    s = s.replace(' ', '')
    while i < len(s):
        if s.startswith('frac{', i):
            a, i = grp(i + 4); b, i = grp(i)
            out += ['FRAC'] + tok(a) + ['DOWN'] + tok(b) + ['RIGHT']; continue
        if s.startswith('sqrt{', i): a, i = grp(i + 4); out += ['SQRT'] + tok(a) + ['RIGHT']; continue
        if s.startswith('e^{', i): a, i = grp(i + 2); out += ['EXP'] + tok(a) + ['RIGHT']; continue
        if s.startswith('abs{', i): a, i = grp(i + 3); out += ABS + tok(a) + ['RIGHT']; continue
        for n, k in NAMES:
            if s.startswith(n, i): out += k; i += len(n); break
        else:
            c = s[i]
            if c == '^': a, i = grp(i + 1); out += ['POW'] + tok(a) + ['RIGHT']; continue
            if c in REL: out += REL[c]
            elif c.isupper(): out += ['ALPHA', LET[c]]
            else: out += {'=': ['SHIFT', 'LPAR'], ',': ['COMMA']}.get(c, [{'+': 'PLUS', '-': 'MINUS', '(': 'LPAR', ')': 'RPAR', '.': 'DOT', 'x': 'XTT', '²': 'SQUARE', '*': 'MUL', '/': 'DIV'}.get(c, c)])
            i += 1
    return out

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\xe6\xc3': '∪', b'\xe5\xd0': '₀', b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\xe5\xd3': '₃', b'\xe5\xd4': '₄',
       b'\x90': 'x', b'\xe6\xb1': '≈', b'\xe5\xbe': '±', b'\xe5\xde': 'ₙ', b'\x7f\x53': '∞', b'\xe6\x91': '→', b'\xe5\xca': '⁻¹', b'\xe6\xbb': '∫', b'\xe6\x40': 'α'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = [], 0
    while i < len(b):
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)
def run(ks, board=1, **env):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_SLOW', 'SIM_BOARD', 'SIM_ONBOARD'): e.pop(k, None)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_BOARD=str(board), SIM_ALLROWS='1', **env)      # (ALLROWS: its keys count the rows a choice makes idle too)
    p = subprocess.run([SIM] + (ks.split() if isinstance(ks, str) else ks), capture_output=True, timeout=300, env=e)
    frames, cur, work = [], [], []
    for l in p.stderr.decode('latin-1').split('\n'):
        if l.startswith('KEY '): frames.append(cur); cur = []
        elif l.startswith('WORK '): work.append(decode(l[5:]))
        else:
            m = re.match(r'(TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', l)
            if m: cur.append(decode(m[4]))
    frames.append(cur)
    return {'rc': p.returncode, 'frame': p.stdout, 'frames': frames, 'texts': frames[-1], 'work': work}
def par(f, xs):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as ex: return list(ex.map(f, xs))
def joined(r): return ' | '.join(r['texts'])

#--- 1. Solve a Question's types -----------------------------------------------------------------------------------
PICK = ['HOME', 'CATALOG'] + word('question') + ['EXE']
def form(t, *f):
    """a type by its words, its fields: None empty, a number: that many DOWN in a choice, else typed"""
    ks = PICK + word(t) + ['EXE']
    acc = len(f) - 1 if t == 'exponential model' else 99
    for i, v in enumerate(f):               # (V200UX: EXE goes past the Accuracy row, OK opens its list)
        ks += ['EXE'] if v is None else (['OK'] + ['DOWN'] * v + ['OK', 'EXE'] if i == acc else ['EXE'] + ['DOWN'] * v + ['EXE']) if isinstance(v, int) else tok(v) + ['EXE']
    return ks + ['EXE']
def every(ks, board=1):
    """the answers (all of them: the Result tab scrolled) and the Working"""
    r = run(ks + ['DOWN'] * 16, board)
    a = ' | '.join(t for f in r['frames'][len(ks) - 1:] for t in f)
    return a, '\n'.join(run(ks + ['TOOLS', 'EXE'], board)['work'])
IMG, FUN, FIT, CRO, TER, REC, LOG, PRO = 'image of a point', 'functions f and', 'find its constants', 'crossings', 'sequence terms', 'next term', 'logs in terms', 'proof sums'
Qs = [  # (question, keys, the answers the scheme wants, its method in the Working)
    ('Jun22 P1 Q1a', form(IMG, '(-2,-5)', 'F(x-2)'), ['(0,-5)'], []),
    ('Jun22 P1 Q1b', form(IMG, '(-2,-5)', 'abs{F(x)}'), ['(-2,5)'], []),
    ('Jun22 P1 Q1c', form(IMG, '(-2,-5)', '3F(x-2)+2'), ['(0,-13)'], []),
    ('Jun24 P2 Q3a', form(IMG, '(3,-2)', 'F(x-2)'), ['(5,-2)'], []),
    ('Jun24 P2 Q3b', form(IMG, '(3,-2)', 'F(2x)'), ['((3)÷(2),-2)'], []),
    ('Jun24 P2 Q3c', form(IMG, '(3,-2)', '3F(-x)+5'), ['(-3,-1)'], []),
    ('image of (6,4), y=f(x/2)-1', form(IMG, '(6,4)', 'F(frac{x}{2})-1'), ['(12,3)'], []),
    ('Jun22 P1 Q5a', form(FIT, 0, 'H²=AT+B', 'T=2,H=2.6', 'T=10,H=5.1', None, None, None, 'T=20', '7', 0), ['A=2.41', 'B=1.95', 'H=7.08'], ['reliable']),
    ('Jun22 P1 Q6c', form(FIT, 2, None, '(0,0)', '(2,8)', None, '(6,0)', None, None, None, 0), ['A=(1)÷(4)', 'B=-3', 'C=9', 'D=0'], []),
    ('Jun22 P1 Q6ab', form(FIT, 2, None, None, None, None, '(2,8)', '(6,0)', None, None, 0), ['2<x<6', 'K<0', 'K>8'], ['{K : K<0} ∪ {K : K>8}']),
    ('Jun23 P1 Q13a', form(FIT, 0, 'H=A-B(T-20)²', 'T=0,H=2', 'T=20,H=60', None, None, None, 'T=40', None, 0), ['A=60', 'B=(29)÷(200)', 'H=2'], []),
    ('quadratic, max at x=9 from two points', form(FIT, 1, None, '(0,19)', '(9,100)', None, '9', None, None, None, 0), ['A=-1', 'B=18', 'C=19'], []),
    ('y=ab^x through (0,5) and (3,40)', form(FIT, 0, 'Y=A*B^{x}', '(0,5)', '(3,40)', None, None, None, '5', None, 0), ['A=5', 'B=2', 'y=160'], []),
    ('Jun24 P1 Q1', form(CRO, 'Y=x²+4x+K', None, 1, None, None), ['K=4'], ["b²-4ac=0"]),
    ('discriminant: x²+kx+9 has no real roots', form(CRO, 'x²+K x+9=0', None, 2, None, None), ['-6<K<6'], []),
    ('Jun22 P1 y=2x²-5x+k and y=x twice', form(CRO, 'Y=2x²-5x+K', 'Y=x', 0, None, None), ['K<(9)÷(2)'], []),
    ('Jun23 P1 Q10b', form(CRO, 'x²+Y²+6K x-2K Y+7=0', 'Y=2x-1', 0, None, None), ['7-√(85)', '7+√(85)'], ['Critical values']),
    ('Jun22 P2 Q16c', form(CRO, 'Y=frac{1}{2}x²-3x+frac{25}{2}'.replace('frac{25}{2}','10'), 'x+Y=K', 0, '1', '4'), ['8<k≤(17)÷(2)'], []),
    ('Jun24 P2 Q14b', form(CRO, '(x-3)²+(Y+7)²=36', '(x+6)²+(Y+8)²=K²', 0, None, None), ['<K<'], ['√((82))'.replace('((82))','(82)')]),
    ('Jun24 P1 Q8d', form(CRO, '3+sqrt{x-2}', 'K', 1, None, None), ['K≥3'], []),
    ('Jun23 P1 Q9', form(TER, 0, '3K+4', '12-3K', 'K+16', None, None), ['3K²-62K+40=0', '20', '(2)÷(3)', '(256)÷(7)'], ['(-3k+12)²=(3k+4)(k+16)', '-1<r<1']),
    ('Jun22 P2 Q15', form(TER, 0, '12cos(theta)', '5+2sin(theta)', '6tan(theta)', 'frac{5pi}{6}', None), ['4sin(θ)²-52sin(θ)+25=0', '9(1-√(3))'], []),
    ('Jun24 P1 Q9', form(TER, 0, '3^{4K-5}', '9^{7-2K}', '3^{2(K-1)}', None, None), ['(5)÷(2)', '(729)÷(2)'], []),
    ('arithmetic k, 2k+1, k²', form(TER, 1, 'K', '2K+1', 'K²', None, None), ['k²-3k-2=0'], []),
    ('Jun24 P2 Q4', form(REC, '6', 'K U-5', 1, '-1', 1, None), ['6K²-5K-4=0', '(4)÷(3)', '|8|'], ['K = ']),
    ('u1=2, u(n+1)=kU+3, sum of 3 = 26', form(REC, '2', 'K U+3', 4, '26', 1, None), ['2k²+5k-18=0', 'k=2'], []),
    ('Jun23 P1 Q6a', form(LOG, '2', 'x+3', 'x+4', '(x+3)²'.replace('(x+3)²','sqrt{x+3}'), None, None, None), ['(A)÷(2)'], ['log₂']),
    ('Jun23 P1 Q6b', form(LOG, '2', 'x+3', 'x+4', '(x+3)(x+4)', None, None, None), ['A+B'], ['add']),
    ('Jun23 P1 Q6c', form(LOG, '2', 'x+3', 'x+4', 'frac{8x+32}{x+3}', None, None, None), ['b-a+3'], []),
    ('Jun22 P2 Q5bi', form(LOG, '10', 'x', None, 'sqrt{x}', '2.76', '3', '9'), ['1.38'], []),
    ('Jun22 P2 Q5bii', form(LOG, '10', 'x', None, '100x^{3}', '2.76', '3', '9'), ['20.28'], []),
    ('Jun22 P2 Q10a', form(FUN, 7, 'frac{8x+5}{2x+3}', 'x>-frac{3}{2}', None, None, 'frac{3}{2}'), ['-(1)÷(10)'], []),
    ('Jun22 P2 Q10c', form(FUN, 8, '16-x²', '0≤x≤4', None, None, None), ['0≤f⁻¹(x)≤4'], []),
    ('Jun22 P2 Q10d', form(FUN, 10, 'frac{8x+5}{2x+3}', 'x>-frac{3}{2}', '16-x²', '0≤x≤4', None), ['(5)÷(3)', '(37)÷(11)'], []),
    ('Jun23 P1 Q7a', form(FUN, 5, '3+sqrt{x-2}', 'x>2', None, None, None), ['f(x)>3'], []),
    ('Jun23 P1 Q7c', form(FUN, 1, '3+sqrt{x-2}', 'x>2', 'frac{15}{x-3}', 'x≠3', '6'), ['3+√(3)'], ['g(6) = ']),
    ('Jun23 P1 Q7b', form(FUN, 6, '3+sqrt{x-2}', 'x>2', None, None, None), ['x²-6x+11', 'x>3'], []),
    ('Jun24 P1 Q8a', form(FUN, 3, '4-3x²', None, 'frac{5}{2x-9}', 'x>frac{9}{2}', None), ['4-'], []),
    ('Jun24 P1 Q8b', form(FUN, 6, 'frac{5}{2x-9}', 'x>frac{9}{2}', None, None, None), ['x>0'], []),
    ('Jun24 P1 Q15ii', form(PRO, 4, '3x+2Y', '2x-5Y', '28'), ['proved'], ['a contradiction']),
    ('(x+y)(x-y)=15 has whole-number solutions', form(PRO, 4, 'x+Y', 'x-Y', '15'), ['false'], []),
    ('Jun22 P1 Q7ii', form(PRO, 5, '(x+Y)²<9x²+Y²', 'Y>4x', None), ['Shown if x<0'], []),
    ('pq even', form(PRO, 0, None, None, None), [], ['p=2m+1', 'a contradiction']),
    ('Jun23 P2 geometric sum', form(PRO, 3, None, None, None), [], ['S(1-r) = a(1-r']),
    ('Jun22 P1 Q11a', form(PRO, 6, '2x^{3}+10', '42x-15x²-7', 'frac{1}{2}'), ['((1)÷(2),(41)÷(4))'], ['10+2×((1)÷(2))³=(41)÷(4)', 'the curves meet']),
    ('y=x² and y=x+3 at x=2: no', form(PRO, 6, 'x²', 'x+3', '2'), ['do not meet'], []),
    ('Jun23 P2 Q2a', form(REC, '35', 'U+7cos(frac{Npi}{2})-5*(-1)^{N}', 0, None, 0, None), ['40'], ['u₂=35+7cos']),
    ('Jun23 P1 Q11b', form('exponential model', 1, 2, 1, '0', '3', '10', '2.79', None, None, '24', None, None, None, None, None, 1), ['a=1000', 'b=0.953', 'y=313'], ['each time x goes up by 1', 'extrapolation']),
    ('ln P line through (0,2) and (5,4), P=Ae^kt', form('exponential model', 0, 2, 0, '0', '2', '5', '4', None, None, None, None, None, None, None, None, 1), ['A=7.39', 'k=0.4'], []),
    ('Jun23 P1 Q10a', form('centre radius', 'x²+Y²+6Kx-2KY+7=0', None, None, None, None, None, None, 0, None), ['(-3k,k)', '√(10k²-7)'], []),
    ('Jun22 P2 Q7b', form('expansion', 'sqrt{4-9x}', '4', 'frac{1}{9}', None, None, None), ['1.7'], ['Every term after the first is negative', 'an overestimate', '9×(1)÷(9)']),
    ('1/sqrt(4-9x) at 1/9: every term positive', form('expansion', 'frac{1}{sqrt{4-9x}}', '4', 'frac{1}{9}', None, None, None), [], ['Every term is positive', 'an underestimate']),
    ]
Qs = [q for q in Qs if ONLY.lower() in q[0].lower()]
for (n, k, ans, wk), (a, w) in zip(Qs, par(lambda q: every(q[1]), Qs)):
    if SHOW: print('====', n, '\n', a[:700], '\n---\n' + w)
    a, w, ans, wk = [t.replace(' ', '').lower() for t in (a, w)] + [[s.replace(' ', '').lower() for s in t] for t in (ans, wk)]
    check(n + ': the answers', a and all(s in a for s in ans), ([s for s in ans if s not in a], a[:300]))
    if wk: check(n + ': the method', all(s in w for s in wk), ([s for s in wk if s not in w], w[:300]))

#--- 2. commands typed in Calculate --------------------------------------------------------------------------------
def cas(c, board=1):
    e = dict(os.environ, SIM_BOARD=str(board), SIM_CASTEXT='1', SIM_WORK='1', SIM_REASON='1')
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER'): e.pop(k, None)
    p = subprocess.run([SIM, '--cas', c], capture_output=True, timeout=60, env=e)
    return decode(p.stderr.decode('latin-1')).replace(' ', '')
Cs = [  # (command, in its answer or lines, never there); by hand or the mark scheme
    ('factorthm((X-4)(X^(2)-3X+K)-42,X+2)', ['K=-17'], ['NotaFactor']),
    ('factorthm(X^(3)-5X^(2)+AX+6,X-2)', ['A=3'], ['NotaFactor']),
    ('factorthm(X^(3)-7X+6,X-5)', ['96'], []),                      # no letter: 125-35+6=96, not a factor
    ('fnrange(3+(x-2)^(1/2),x>2)', ['f(x)>3'], ['f(x)≥3']),
    ('fnrange(3x/(2x-5),x>2)', ['f(x)<-6', 'f(x)>(3)÷(2)', 'Notinthedomain:x=2'], ['undefinedatx=2']),
    ('inverse(3/(x-2),x>2)', ['x>0'], []),
    ('transf(F(x),2F(x+3))', ['3totheleft', 'factor2'], ['vector']),
    ('transf(F(x),F(2x))', ['x-axis'], ['Stretchparalleltothey-axis']),
    ('showthat((X+Y)^(2)<9X^(2)+Y^(2),Y>4X)', ['ShownifX<0'], []),
    ('showthat(2X<8,X<4)', ['Shown'], ['Shownif']),
    ('showthat(2X<8,X<5)', ['MathERROR'], ['Shown']),             # x<4 does give x<5, but no step shows it: refused
    ('showthat(X+1/X>=2,X>0)', ['Shown'], ['Shownif']),            # main's: the second is the condition
    ('circle(X^(2)+Y^(2)-10X+16Y=80)', ['13+√89'], []),
    ('linmodel(2,(0,3),(10,2.79))', ['a=1000', 'b=0.9528'], []),
    ]
Cs = [q for q in Cs if ONLY.lower() in q[0].lower()]
for (c, yes, no), t in zip(Cs, par(lambda q: cas(q[0]), Cs)):
    if SHOW: print('====', c, '\n' + t)
    check(c, all(s in t.replace('(', '').replace(')', '') for s in [y.replace('(', '').replace(')', '') for y in yes]) and not any(s in t for s in no), t[:500])
t = cas('circle(X^(2)+Y^(2)-10X+16Y=80)', 0)
check('AQA: circle() as it was', 'Furthest' not in t and '169' in t, t[:300])
#--- 3. one tool for each job: the words, Edexcel's first row, never listed there, AQA's first row ------------------
Ws = [('domain', 'Functions f and g', 'Function: Domain', 'Function: Domain'), ('equal roots', 'Range of k', 'Discriminant: How', 'Discriminant: How'),
      ('parallelogram', 'Vectors: Points A, B, C', 'Points: Parallel', 'Points: Parallel'), ('proof sums', 'Proof: Sums', None, None),
      ('contradiction', 'Proof, Counter Example', None, 'Proof, Counter Example'), ('image of a point', 'Image of a Point', None, None),
      ('speed time graph', 'Speed-Time Graph: Stages', None, None), ('velocity time graph', 'Velocity-Time Graph', None, 'Velocity-Time Graph')]
for q, e, never, a in Ws:
    for b, want in ((1, e), (0, a)):
        if not want: continue
        t = [full(x) for x in run(PICK + word(q), b)['texts']]
        rows = [x for x in t if any(x.startswith(w) for w in (e, never or e, a or e))]
        check('%s: %s leads to %s' % ('Edexcel' if b else 'AQA', q, want), rows and rows[0].startswith(want) and not (b and never and any(x.startswith(never) for x in t)), t)
print('passed %d of %d' % (passed, total))
