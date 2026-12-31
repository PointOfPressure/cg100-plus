#!/usr/bin/env python3
"""V210OCRMATHS: OCR A (H240) and OCR MEI (H640) for A-level Maths (src/board.c, docs/reports/REPORT-v210ocrmaths.md), played from HOME.
    tests/v210ocrmathstest.py [-v]
1. choosing   My Subjects and the tour: four boards, each is kept after a restart; HOME's search finds the setting once
2. booklet    each board's page against what OCR prints on pages 2 and 3 of its papers (June 2023 to 2025), typed from the paper; the
              percentage points worked out here; every row with an arrow opens its form
3. rounding   3 significant figures to start with, an exact answer stays exact; AQA as it was
4. SD         OCR A divides by n, MEI by n-1 (H640's formulae page): against Python's statistics
5. words      no "AQA", no "Edexcel", not AQA's cars, wherever OCR's student looks; with AQA and Edexcel nothing of OCR's
6. notes      every topic has OCR's and MEI's number, none twice; the lists are in the order of each specification
Prints 'passed N of M'."""
from said import plain
import scratch
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import os
for k in [k for k in os.environ if k.startswith('SIM_') and k not in ('SIM_JOBS', 'SIM_ROWS')]: del os.environ[k]          # (run.sh's: Casio's letters, the + off)
import math, re, statistics, subprocess, sys, tempfile
import sheetpage
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, '../tools')
SIM = '../sim/build/sim'
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if '-v' in sys.argv or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(why)[:600]))
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
word = lambda w: ' '.join(LET[c] for c in w.upper()) + ' '
REP = {b'\xe5\xc2': '²', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\x86': '√', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\x10': '≤',
       b'\xe6\xc4': '∩', b'\xe6\xc3': '∪', b'\xe5\xd1': '₁', b'\xc2': 'x̄', b'\x90': 'x', b'\xe6\xb1': '≈', b'\xe5\xbe': '±', b'\xe5\xbf': '∓',
       b'\xe5\x51': 'Σ', b'\xe5\xde': 'ₙ', b'\x7f\x53': '∞', b'\xe6\x91': '→', b'\xe5\x94': '…', b'\xe6\xbb': '∫'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = '', 0
    while i < len(b):
        n = 2 if b[i:i + 2] in REP else 1
        out += REP.get(b[i:i + n]) or chr(b[i])
        i += n
    return out
class Run:
    def __init__(self, keys, board=None, **env):
        e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_COST='1')
        if board: e['SIM_SUBJ'] = 'maths=' + board
        e.update(env)
        p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
        self.rc, self.img, self.frames, self.log = p.returncode, p.stdout, [], p.stderr.decode('latin-1')
        for f in re.split(r'(?:^|\n)KEY ', p.stderr.decode('latin-1')):
            self.frames.append([decode(m[1]) for m in re.finditer(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', f, re.M)])
        self.t = self.frames[-1]
        self.last, self.all = ' | '.join(self.t), ' | '.join(x for f in self.frames for x in f)
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
def many(jobs): return list(pool.map(lambda j: Run(j[0], j[1], **(j[2] if len(j) > 2 else {})), jobs))
BOARDS = [('aqa', 'AQA'), ('edexcel', 'Edexcel'), ('ocr', 'OCR'), ('mei', 'OCR MEI')]
NEW = BOARDS[2:]
SHOWN = [n for _, n in BOARDS]
PAGE = 'CATALOG ' + word('subjects') + 'OK '

#--- 1. choosing -----------------------------------------------------------------------------------------------------
r = Run(PAGE + 'OK', 'aqa')
check('1. the boards of A-level Maths', r.t[r.t.index('A-level Maths:') + 1:] == SHOWN + ['Not taken'], r.t)
enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', enum[enum.index('SI_ANGLE'):enum.index('SI_COUNT')])
def board_of(r): return r.t[r.t.index('A-level Maths') + 1] if 'A-level Maths' in r.t else r.t
for i, (b, n) in enumerate(BOARDS):
    for way, keys, env in (('My Subjects', PAGE + 'OK ' + ('UP DOWN ' if not i else 'DOWN ' * i) + 'OK BACK HOME', {}),
                           ('the tour', 'RIGHT ' * 5 + 'DOWN OK ' + 'DOWN ' * i + 'OK RIGHT RIGHT BACK', {'SIM_ONBOARD': '1'})):
        with tempfile.TemporaryDirectory() as d:
            Run(keys, None, SIM_STORE=d, **env)
            f = d + '/CG100P.CFG'
            v = open(f, 'rb').read() if os.path.exists(f) else b''
            again = Run(PAGE, None, SIM_STORE=d)
            check('1. %s in %s: there after a restart' % (n, way), board_of(again) == n, again.t)
            if v: check('1. ... an older CG100+ reads AQA or Edexcel', v[12 + SI.index('SI_BOARD')] == (b == 'edexcel'), v[:12 + 60].hex())
            title = Run('DOWN DOWN DOWN EXE', None, SIM_STORE=d, SIM_APP='db')
            check('1. ... and Formulae is its own', ('Formulae' if b == 'aqa' else 'Formulae: ' + n) in title.t, title.t)
for w, b in (('ocr', 'aqa'), ('ocr', 'ocr'), ('mei', 'aqa'), ('mei', 'mei')):
    r = Run('CATALOG ' + word(w), b)
    check('1. HOME search %s (%s): the setting, once' % (w.upper(), b), sum('Exam Board' in x or 'My Subjects' in x for x in r.t) == 1 and any('Exam Board' in x for x in r.t[1:3]), r.t)          # (MEI: after the element Meitnerium)

#--- 2. the booklets -------------------------------------------------------------------------------------------------
FORM = 'DOWN DOWN DOWN EXE EXE'
BOTH = [('Arithmetic series', 'S(n)=(1)÷(2)n(a+l)=(1)÷(2)n{2a+(n-1)d}'), ('Geometric series', 'S(n)=(a(1-r^(n)))÷(1-r)', 'S(∞)=(a)÷(1-r)', '|r|<1'),
        ('Binomial series', '([[n][r]])=nCr=(n!)÷(r!(n-r)!)', '(n(n-1))÷(2!)', '(n(n-1)...(n-r+1))÷(r!)x^(r)', '|x|<1'),
        ('Differentiation', 'M ksec²(kx)', 'M sec(x)tan(x)', 'M -cosec²(x)', 'M -cosec(x)cot(x)', 'Quotient rule', '(v(du)÷(dx)-u(dv)÷(dx))÷(v²)'),
        ('Differentiation from first principles', "f'(x)=(h→0)(f(x+h)-f(x))÷(h)"),
        ('Integration', "∫(f'(x))÷(f(x))dx=ln|f(x)|+c", "∫f'(x)(f(x))^(n)dx=(1)÷(n+1)(f(x))^(n+1)+c", '∫u(dv)÷(dx)dx=uv-∫v(du)÷(dx)dx'),
        ('Small angle approximations', 'sin(θ)≈θ', 'cos(θ)≈1-(θ²)÷(2)', 'tan(θ)≈θ', 'is measured in radians'),
        ('Trigonometric identities', 'sin(A±B)=sin(A)cos(B)', '±cos(A)sin(B)', 'cos(A±B)=cos(A)cos(B)', '∓sin(A)sin(B)', '(tan(A)±tan(B))÷(1∓tan(A)tan(B))'),
        ('Numerical methods', 'The trapezium rule:', '∫[a,b]ydx≈(1)÷(2)h{(y(0)+y(n))', 'h=(b-a)÷(n)', "x(n+1)=x(n)-(f(x(n)))÷(f'(x(n)))"),
        ('Probability', 'P(A∪B)=P(A)+P(B)-P(A∩B)', 'P(A∩B)=P(A)P(B|A)=P(B)P(A|B)', '(P(A∩B))÷(P(B))'),
        ('The binomial distribution', 'X~B(n, p)'), ('Test for the mean of a Normal', '~N(μ, (σ²)÷(n))', '((x)-μ)÷((σ)÷(√(n)))~N(0, 1)'),
        ('Kinematics', 'Motion in a straight line:', 'Motion in two dimensions, with vectors:', 'v=u+at', 's=ut+(1)÷(2)at²', 's=(1)÷(2)(u+v)t', 'v²=u²+2as', 's=vt-(1)÷(2)at²', '(s)=(1)÷(2)((u)+(v))t')]
OWN = {'ocr': [('Standard deviation', '√((Sum(x-(x))²)÷(n))=√((Sumx²)÷(n)-(x)²)', '√((Sumf(x-(x))²)÷(Sumf))=√((Sumfx²)÷(Sumf)-(x)²)'), ('its binomial', 'P(X=x)=([[n][x]])p^(x)(1-p)^(n-x)', 'M np', 'M np(1-p)')],
       'mei': [('Sample variance', 's²=(S(xx))÷(n-1)', 'S(xx)=Sum(x-(x))²=Sumx²-((Sumx)²)÷(n)', 'Standard deviation, s=√(variance)'), ('its binomial', 'P(X=r)=([[n][r]])p^(r)q^(n-r)', 'M q=1-p', 'Mean of', 'M np')]}
Z = statistics.NormalDist().inv_cdf
POINTS = {'ocr': [('%s' % p, '%.3f' % Z(float(p))) for p in '0.75 0.90 0.95 0.975 0.99 0.995 0.9975 0.999 0.9995'.split()],
          'mei': [('%s' % p, '%.3f' % Z(1 - float(p) / 200)) for p in '10 5 2 1'.split()]}
OPENS = ['Arithmetic Series', 'Binomial Distribution', 'Binomial Expansion', 'By Parts', 'Constant Acceleration', 'Geometric Series', 'Newton-Raphson', 'Normal Distribution',
         'Normal Test: Mean', 'Trapezium Rule', 'Trig Equation', 'Two Events A, B']      # (V210SHEETS: a link under its group, before every row was one)
DB = {'SIM_APP': 'db'}
rows = {}
for b, n in NEW:
    r = Run(FORM + ' DOWN' * 200, b, **DB)
    page = sheetpage.walked(r.log.split('\n'), 200)[1]           # (every line of words and every formula: the notes page draws it)
    first = r.frames[5]
    check('2. %s: the page is named' % n, any(x == {'ocr': 'OCR', 'mei': 'MEI'}[b] + ': Booklet' for x in first), first)
    for h in BOTH + OWN[b]: check('2. %s: %s' % (n, h[0]), all(any(s in x for x in page) for s in h[(h[0][:4] == 'its '):]), [s for s in h if not any(s in x for x in page)])
    there = {(f[i], f[i + 1]) for f in r.frames for i in range(len(f) - 1)}
    check('2. %s: the percentage points, worked out here' % n, set(POINTS[b]) <= there, set(POINTS[b]) - there)
    other = OWN['mei' if b == 'ocr' else 'ocr']
    check("2. %s: not the other one's standard deviation" % n, not any(s in x for s in other[0][1:2] for x in page), n)
    # every place by itself: OK opens the form of the link that is lit, or does nothing
    jobs = many([(FORM + ' DOWN' * i + k, b, DB) for i in range(110) for k in ('', ' EXE')])
    count = {}
    for i in range(110):
        a, o = jobs[2 * i], jobs[2 * i + 1]
        if o.img != a.img: t = next((x for x in o.t if x in OPENS), (o.t or ['nothing'])[0]); count[t] = count.get(t, 0) + 1
    check('2. %s: the rows open what they are about' % n, sorted(count) == OPENS, count)
    rows[b] = r.all

#--- 3. rounding ------------------------------------------------------------------------------------------------------
Q = 'CATALOG ' + word('question') + 'EXE '
BIN = Q + word('binomial distribution') + 'EXE 1 5 EXE 0 DOT 4 8 EXE 3 EXE NEXTTAB'
SUV = Q + word('suvat') + 'EXE EXE 2 EXE EXE 0 DOT 5 EXE 1 EXE NEXTTAB'
p3 = math.comb(15, 3) * .48 ** 3 * .52 ** 12
for (b, n), r, s in zip(BOARDS, many([(BIN, b) for b, _ in BOARDS]), many([(SUV, b) for b, _ in BOARDS])):
    check('3. %s: P(X=3)' % n, ('P(X=3)=%.10g' if b == 'aqa' else 'P(X=3)=%.3g') % p3 in [x[4:] for x in r.t], r.t[:12])
    check('3. %s: exact answers are not rounded or filled with 0' % n, s.t.count('2.25') and s.t.count('2.5') and '2.50' not in s.last and 'significant' not in s.last, s.t[:14])
    check('3. %s: the mean and variance are exact' % n, 'Mean=7.2' in r.last and 'Variance=3.744' in r.last, r.t[:6])

#--- 4. standard deviation --------------------------------------------------------------------------------------------
def data(v): return ' COMMA '.join(' '.join({'.': 'DOT'}.get(c, c) for c in str(x)) for x in v)
OUT = 'CATALOG ' + word('outliers') + 'OK '
for v in ([2, 4, 4, 6], [3, 7, 7, 19, 24, 1.5], [10, 12, 23, 23, 16, 23, 21, 16]):
    for (b, n), r in zip(BOARDS, many([(OUT + data(v) + ' EXE NEXTTAB' + ' DOWN' * 12, b) for b, _ in BOARDS])):
        sd, var = (statistics.stdev(v), statistics.variance(v)) if b == 'mei' else (statistics.pstdev(v), statistics.pvariance(v))
        num = lambda s: next((float(x.split('=')[1]) for f in r.frames for x in f if x.startswith(('(b) ', '')) and re.match(r'(\([a-z]\) )?%s=[\d.]+$' % s, x)), 0)
        check('4. %s: SD of %s' % (n, v), abs(num('SD') - sd) < 1e-5 * sd and abs(num('Variance') - var) < 1e-5 * var, (sd, var, r.t[:8]))
        check('4. %s: its Working divides by %s' % (n, 'n-1' if b == 'mei' else 'n'), (plain('Sxx÷(n-1)') in plain(r.all)) == (b == 'mei') and ('Variance=Σx²/n-' in plain(r.all)) == (b != 'mei'), r.all[-500:])
one = many([(OUT + '2 EXE NEXTTAB', b) for b, _ in BOARDS])
check('4. OCR MEI: one value has no standard deviation, and it says why', 'Range ERROR' in one[3].last and 'n-1' in one[3].last, one[3].t)
check('4. ... the others: 0, as before', all('SD=0' in r.last for r in one[:3]), [r.t for r in one[:3]])
for (b, n), r in zip(BOARDS, many([('CATALOG ' + word('mean sd from sums') + 'OK', b) for b, _ in BOARDS])):
    check('4. %s: the card "Mean, SD from sums"' % n, ('s = √(Sxx ÷ (n-1))' in r.last) == (b == 'mei') and ('σ = √(Sxx ÷ n)' in r.last) == (b != 'mei'), r.t)

#--- 5. the words -----------------------------------------------------------------------------------------------------
KNOW = 'DOWN DOWN DOWN EXE' + ' EXE' + ' RIGHT' * 18 + ' BACK DOWN EXE BACK DOWN EXE BACK DOWN EXE BACK DOWN EXE BACK DOWN EXE'
SWEEP = [('Formulae', KNOW, DB), ('Help', 'EXE SHIFT TOOLS OK' + ' PGDOWN PGDOWN PGDOWN RIGHT' * 13 + ' PGDOWN' * 20, {'SIM_HELP': '1', 'SIM_APP': 'db'}),
         ('the types', Q + 'PGDOWN ' * 40, {}), ('search', 'HOME CATALOG ' + word('formulae'), {})]
for name, k, env in SWEEP:
    got = dict(zip(('aqa', 'edexcel', 'ocr', 'mei'), many([(k, b, env) for b, _ in BOARDS])))
    for b, n in NEW:
        for x in ('AQA', 'Edexcel', 'Pearson'): check('5. %s with %s: no "%s"' % (name, n, x), x not in got[b].all, got[b].all[max(0, got[b].all.find(x) - 80):][:160])
    for b in ('aqa', 'edexcel'): check('5. %s with %s: no "OCR"' % (name, b), not re.search(r'\bOCR\b|\bMEI\b', got[b].all), b)
for w in ('large data set', 'cars'):
    for (b, n), r in zip(BOARDS, many([('CATALOG ' + word(w), b) for b, _ in BOARDS])):
        check("5. %s, %s: AQA's cars only with AQA" % (w, n), any('Cars' in x or 'cars' in x for x in r.t[1:]) == (b == 'aqa'), r.t)

#--- 6. the notes -----------------------------------------------------------------------------------------------------
import notes
d = os.path.join(notes.NOTES, 'maths')
all_notes = [notes.Note(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith('.md')]
for b, n in NEW:
    has = [x for x in all_notes if x.ref.get(b)]
    refs = [x.ref[b] for x in has if not x.ref[b].startswith('0')]
    check('6. %s: every topic has its number, none twice' % n, len(has) > 80 and len(refs) == len(set(refs)), (len(has), sorted(r for r in refs if refs.count(r) > 1)))
    check('6. %s: the numbers are the specification\'s kind' % n, all(re.fullmatch(r'[123]\.\d\d[a-z]?\d*' if b == 'ocr' else r'[A-Z][A-Za-z]*\d+[a-z]?', x) for x in refs), refs)
out = tempfile.mkdtemp()
r = subprocess.run([sys.executable, '../tools/notes.py', 'build', out], capture_output=True, text=True)
check('6. the notes are built', r.returncode == 0, r.stdout[-500:] + r.stderr[-500:])
for (b, n), r in zip(BOARDS, many([('LEFT OK', b, {'SIM_NOTES': out}) for b, _ in BOARDS])):
    check('6. %s: the list opens' % n, r.rc == 0 and len(r.t) > 5, r.t)
    alg = [x for x in r.t if x in ('Algebra and functions', 'Algebra', 'Functions', 'Graphs')]
    check("6. ... with the specification's headings", alg == (['Algebra', 'Functions', 'Graphs'] if b == 'mei' else ['Algebra and functions']), r.t)
print('passed %d of %d' % (passed, total))
