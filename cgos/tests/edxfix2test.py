#!/usr/bin/env python3
"""EDXFIX2: the question types that lost marks in 9MA0/01 October 2021 (docs/reports/REPORT-edx-fix2.md), each with two
others of its kind.  tests/edxfix2test.py [-v] [-k WORD] [--show]
Keys from HOME; the answers and lines are the mark scheme's, or worked by hand / SymPy, never the program's own.
Prints 'passed N of M'."""
import os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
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

PICK = ['HOME', 'CATALOG'] + word('question') + ['EXE']
def every(ks, board=1):
    """the answers (all of them: the Result tab scrolled) and the Working"""
    r = run(ks + ['DOWN'] * 16, board)
    return ' | '.join(t for f in r['frames'][len(ks):] for t in f), '\n'.join(run(ks + ['TOOLS', 'EXE'], board)['work'])
VEC, PF, PRF, REC, GEO, MOD, STA = 'vectors points', 'partial', 'proof counter', 'next term', None, 'exponential model', 'stationary'
def form(t, *f):
    """a type by its words, its fields: None left as it is, a number: that many DOWN in a choice, else typed; then the Result tab"""
    ks = PICK + word(t) + ['EXE']
    for v in f: ks += ['DOWN'] if v is None else ['EXE'] + ['DOWN'] * v + ['EXE'] if isinstance(v, int) else tok(v) + ['EXE']
    return ks + ['NEXTTAB']
def search(w, down=0): return ['HOME', 'CATALOG'] + word(w) + ['DOWN'] * down + ['EXE']
def geo(a, r, u, s=None):
    """Geometric Series: a, r, then the nth term or the sum given (n empty)"""
    return search('geometric sequence') + ['DOWN', 'DOWN'] + tok(a) + ['EXE'] + tok(r) + ['EXE', 'EXE'] + (tok(u) if u else []) + ['EXE'] + (tok(s) + ['EXE'] if s else []) + ['NEXTTAB']
def vangle(a, b): return search('vangle') + tok('(%s),(%s)' % (a, b)) + ['EXE']
def model(y0, pct, y): return search('first year when') + ['DOWN', 'EXE', 'UP', 'EXE', 'DOWN', 'DOWN'] + tok(y0) + ['EXE'] + tok(pct) + ['EXE'] + ['DOWN'] * 4 + tok(y) + ['EXE', 'NEXTTAB']
FIT = 'find its constants'
def show(a, b): return search('show that') + tok(a) + ['EXE'] + tok(b) + ['EXE', 'NEXTTAB']
def trig(e, to): return search('hence solve', 1) + tok(e) + ['EXE'] + tok('0') + ['EXE'] + tok(to) + ['EXE', 'NEXTTAB']
Qs = [  # (question, keys, answers, lines of the Working, what must not be there); Oct21: 9MA0/01 October 2021, the rest by hand
    # the angle at B, and AC from AB and BC
    ('Oct21 Q6', form(VEC, 1, '-3', '-4', '-5', '1', '1', '4'), ['AC=-2i-3j-k', 'cos ABC= | (9)÷(10)', 'Angle ABC=25.8419°'], ['AC=AB+BC', 'cos B = (50+18-14)÷(2×30) = (9)÷(10)'], ['-(9)÷(10)']),
    ('AB, BC in 3D', form(VEC, 1, '2', '1', '-2', '1', '-2', '2'), ['AC=3i-j', '√(10)', 'cos ABC= | (4)÷(9)', 'Angle ABC=63.6122°'], [], []),
    ('AB, AC in 3D', form(VEC, 2, '1', '2', '2', '4', '0', '3'), ['BC=3i-2j+k', '√(14)', 'cos BAC= | (2)÷(3)', 'Angle BAC=48.1897°'], ['BC=AC-AB'], []),
    ('Oct21 Q6b, Calculate', vangle('-3,-4,-5', '1,1,4'), ['angle ABC=25.84°'], ['cos ABC=-cosθ= (9)÷(10)'], []),
    ('vangle in 3D', vangle('2,1,-2', '1,-2,2'), ['angle ABC=63.61°'], ['cos ABC=-cosθ= (4)÷(9)'], []),
    # a model of whole years
    ('Oct21 Q5b', model('20000', '8', '65000'), ['x=15.31', 'First whole x=16', 'it is Year 17'], ['x=15: y=63443.38, x=16: y=68518.85', 'First above 65000: x=16'], ['hours', ' min']),
    ('5000, 6% a year, past 8000', model('5000', '6', '8000'), ['First whole x=9', 'it is Year 10'], ['First above 8000: x=9'], ['hours']),
    ('1200, -15% a year, under 300', model('1200', '-15', '300'), ['First whole x=9', 'it is Year 10'], ['First below 300: x=9'], ['hours']),
    ('Oct21 Q5b, Geometric', geo('20000', '1.08', '65000'), ['First past 65000: n=17'], ['(n-1) log 1.08 = log 3.25', 'n-1 = (log 3.25)÷(log 1.08) = 15.315', 'is n=17'], ['No Working']),
    ('100, 0.9: term under 20', geo('100', '0.9', '20'), ['First past 20: n=17'], ['(n-1) log 0.9 = log 0.2', 'is n=17'], ['No Working']),
    ('5, 1/2: sum past 9.9', geo('5', 'frac{1}{2}', None, '9.9'), ['First past 9.9: n=7'], ['is n=7'], ['No Working']),
    # partial fractions as typed
    ('Oct21 Q9a', form(PF, 'frac{50x²+38x+9}{(5x+2)²(1-2x)}'), ['A=0, B=1, C=2', '(2)÷(1-2x)+(1)÷((5x+2)²)'], ['50x²+38x+9 = A(5x+2)(1-2x)+B(1-2x)+C(5x+2)²', 'x² terms: 50 = 50-10A, so A = 0'], ['2x-1']),
    ('(2x²+1)/((x+1)(3-x))', form(PF, 'frac{2x²+1}{(x+1)(3-x)}'), ['A=-2, B=(3)÷(4), C=(19)÷(4)'], ['x = 3: 19 = 4C, so C = (19)÷(4)'], ['x-3']),
    ('(x²-3x+3)/((x-1)²(2-x))', form(PF, 'frac{x²-3x+3}{(x-1)²(2-x)}'), ['A=0, B=1, C=1'], [], ['x-2']),
    # proof: given P show Q, every case, contradiction's words
    ('Oct21 Q15ii', form(PRF, 'M^{3}+5', 1, None, 0, 3, 0), ['True: m is even'], ['Assume the opposite: m is odd', 'This contradicts what is given: m³+5 is odd', 'So the assumption is wrong: m is even'], ['Not true', 'false']),
    ('n² a multiple of 3', form(PRF, 'N²', 2, '3', 0, 5, 0), ['True: n is a multiple of 3'], ['Case 1: n=3p+1', 'Case 2: n=3p+2', 'Every case contradicts'], ['false']),
    ('5n+2 odd: n odd', form(PRF, '5N+2', 1, None, 0, 4, 0), ['True: n is odd'], ['So n=2p, p a whole number'], ['false']),
    ('n²+n even: n even is false', form(PRF, 'N²+N', 0, None, 0, 3, 0), ['False: try n=1'], [], ['True:']),
    ('n²+1 is never a multiple of 3', form(PRF, 'N²+1', 2, '3', 0, 5, 0), ['It is never a multiple of 3'], [], ['True:']),
    ('m³+5 with contradiction', form(PRF, 'M^{3}+5', 1, None, 0, 2, 0), ['It depends on m'], [], ['the statement is false', 'Not true']),
    ('n²+n even by contradiction', form(PRF, 'N²+N', 0, None, 0, 2, 0), ['Proved'], ['Assume it is not always even', 'This contradicts the assumption, so the statement is true'], ['Not true']),
    ('Oct21 Q15i', form(PRF, '(N+1)^{3}', 4, '3^{N}', 0, 0, None, None, '4'), ['Proved'], ['n=4: (n+1)³=125, 3^(n)=81', '125≥81: true', 'so it is true for n=1 to 4'], ['No proof']),
    ('2^n > n², 5 to 8', form(PRF, '2^{N}', 3, 'N²', 0, 0, None, '5', '8'), ['Proved'], ['256>64: true'], []),
    ('n²+1 at least 2^n, to 5', form(PRF, 'N²+1', 4, '2^{N}', 0, 0, None, None, '5'), ['Not true: n=5'], ['26≥32: false'], ['Proved']),
    # recurrence
    ('Oct21 Q3', form(REC, '2', 'K-frac{24}{U}', 0, None, 3, 'U1+2U2+U3=0'), ['3k²-58k+240=0', 'k=6', '10'], ['(3k-22)(k-12) - 24 = 0', 'It is a whole number: k = 6'], []),
    ('u1+u2+u3=6', form(REC, '2', 'K-frac{6}{U}', 0, None, 3, 'U1+U2+U3=6'), ['2k²-13k+15=0', 'k=5'], ['(2k-7)(k-3) - 6 = 0'], []),
    ('u3-2u2+u1=2', form(REC, '3', 'KU+1', 0, None, 0, 'U3-2U2+U1=2'), ['(5)÷(3)'], [], []),
    ('Oct21 Q3, only the terms', form(REC, '2', 'K-frac{24}{U}', 0, None, 0, None), ['k-12', 'k-(24)÷(k-12)'], [], ['Missing']),
    ('an equation without k', form(REC, '2', 'U+1', 0, None, 0, 'U1+U2=5'), ['No letter to find'], [], []),
    # the line that multiplies out
    ('Oct21 Q4a', form(STA, 'x²+ln(2x²-4x+5)'), ['0.34'], ['Multiply by the bottom: (2x)(2x²-4x+5) + (4x-4) = 0', '2x³-4x²+7x-2 = 0'], []),
    ('3x+ln(x²+2)', form(STA, '3x+ln(x²+2)'), ['No stationary points'], ['3(x²+2) + 2x = 0'], []),
    # double angles that need factorising
    ('Oct21 Q10a', show('frac{1-cos(2x)+sin(2x)}{1+cos(2x)+sin(2x)}', 'tan(x)'), ['Shown'], ['Factorise: 2sin(x)(sin(x)+cos(x))', 'Factorise: 2cos(x)(sin(x)+cos(x))', 'As required'], ['Not Shown']),
    ('cos 2x/(1+sin 2x)', show('frac{cos(2x)}{1+sin(2x)}', 'frac{1-tan(x)}{1+tan(x)}'), ['Shown'], ['As required'], ['Not Shown']),
    ('(1-cos 2x+sin 2x)/sin 2x', show('frac{1-cos(2x)+sin(2x)}{sin(2x)}', '1+tan(x)'), ['Shown'], ['As required'], ['Not Shown']),
    ('not an identity', show('frac{1-cos(2x)+sin(2x)}{1+cos(2x)+sin(2x)}', '2tan(x)'), [], [], ['Shown', 'As required']),
    # the quotient rule to its simple form
    ('Oct21 Q14', search('dy dx') + tok('frac{x-4}{2+sqrt{x}}') + ['EXE'], ['(1)÷(2√(x))'], ['Factorise: ((√(x)+2)²)÷(2√(x)(√(x)+2)²)', 'Cancel: (1)÷(2√(x))'], []),
    ('(x-9)/(root x+3)', search('dy dx') + tok('frac{x-9}{sqrt{x}+3}') + ['EXE'], ['(1)÷(2√(x))'], ['Cancel:'], []),
    ('x/(root x+1), nothing cancels', search('dy dx') + tok('frac{x}{sqrt{x}+1}') + ['EXE'], ['(√(x)+2)÷(2(√(x)+1)²)'], [], []),
    # a circle from fractions in t
    ('Oct21 Q13', search('parametric', 2) + tok('frac{T²+5}{T²+1},frac{4T}{T²+1}') + ['EXE'], ['(x-3)²+y²=4'], ['Square and add:', '4(T²+1)²'], []),
    ('unit circle in t', search('parametric', 2) + tok('frac{1-T²}{1+T²},frac{2T}{1+T²}') + ['EXE'], ['x²+y²=1'], [], []),
    ('centre (2, 0)', search('parametric', 2) + tok('frac{3T²+1}{T²+1},frac{2T}{T²+1}') + ['EXE'], ['(x-2)²+y²=1'], [], []),
    ('an ellipse is no circle', search('parametric', 2) + tok('frac{T²+5}{T²+1},frac{8T}{T²+1}') + ['EXE'], [], [], ['a circle']),
    # two exponential models
    ('Oct21 Q8c', form(MOD, 0, 5, None, None, '1000', '5', None, None, None, None, None, None, None, '500', '1.4K'), ['Equal at x=12.5'], ['2=e^(0.05545177444x)', '=12.5'], []),
    ('half-life 4 from 800, 100 at half the rate', form(MOD, 0, 4, None, None, '800', '4', None, None, None, None, None, None, None, '100', '0.5K'), ['Equal at x=24'], [], []),
    ('the same k', form(MOD, 0, 5, None, None, '1000', '5', None, None, None, None, None, None, None, '500', 'K'), ['Never equal'], [], ['Equal at']),
    # a height: its greatest, and the ground
    ('Oct21 Q12', form(FIT, 1, None, '0,3', '120,27', None, '90'), ['y=30', 'x=90+30√(10)'], ['x = 90+30√(10) = 184.868'], []),
    ('-x²+6x+2', form(FIT, 1, None, '0,2', '4,10', None, '3'), ['Greatest', 'y=11', 'x=3+√(11)'], [], ['Least']),
    ('x²-4x+3', form(FIT, 1, None, '0,3', '1,0', None, '2'), ['Least', 'y=-1', 'x=1', 'x=3'], [], ['Greatest']),
    # "hence solve": the identity first
    ('Oct21 Q10b', trig('frac{1-cos(4x)+sin(4x)}{1+cos(4x)+sin(4x)}=3sin(2x)', '180'), ['35.26438968°', '90°', '144.7356103°'], ['= tan(2x)', 'So tan(2x)=3sin(2x)', 'sin(2x)(1-3cos(2x))=0'], []),
    ('hence, = 1', trig('frac{1-cos(2x)+sin(2x)}{1+cos(2x)+sin(2x)}=1', '360'), ['45°', '225°'], ['So tan(x)=1'], ['135°']),
    ('hence, = -1 has no root (0/0 there)', trig('frac{1-cos(2x)+sin(2x)}{1+cos(2x)+sin(2x)}=-1', '360'), [], [], ['135°', '315°', 'So tan(x)=']),
]
got = {}
def go(q): got[q[0]] = every(q[1])
qs = [q for q in Qs if ONLY in q[0]]
with ThreadPoolExecutor(5) as ex: list(ex.map(go, qs))
for n, ks, ans, lines, never in qs:
    a, w = got[n]
    if SHOW: print('=====', n, '\n', a[:1500], '\n--\n', w)
    norm = lambda t: t.lower().replace(' ', '').replace('\n', '')
    a, w = norm(a), norm(w)
    for t in ans: check('%s: %s' % (n, t), norm(t) in a, a)
    for t in lines: check('%s: Working %s' % (n, t), norm(t) in w, w)
    for t in never: check('%s: no %s' % (n, t), norm(t) not in a and norm(t) not in w, 'found')
print('passed %d of %d' % (passed, total))
