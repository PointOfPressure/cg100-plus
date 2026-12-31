#!/usr/bin/env python3
"""V110EDEXCEL: the exam board (AQA, the default, or Edexcel): src/board.c, REPORT-v110edexcel.md.
    tests/v110edexceltest.py [-v] [--update]      (--update: v110edexcel_pages.txt and v110edexcel_frames/)
1. setting    Calculate > SETTINGS > Exam Board: AQA first and by default, saved, found by its name; none with the extras off
2. tour       "What do you study?" (My Subjects): A-level Maths is ticked with AQA, its list takes Edexcel, kept in CG100P.CFG
3. booklet    Edexcel's booklet page: the packed text is cgos/sheets's, every line drawn as pinned, and by hand against
              Pearson's booklet (Issue 1, July 2017, pages 5-8); Must Know and GCSE are AQA's text (same content)
4. tables     every value of the four statistical tables, read off the screen, against the printed ones
              (v110edexcel_tables.txt)
5. words      no "AQA" anywhere with Edexcel, no "Edexcel" with AQA (Formulae, Help, the types' list, HOME's search)
6. questions  real 9MA0 questions (June 2022, 2023, 2024), key by key from HOME: the mark scheme's answers
7. AQA        the same keys with AQA: the answers as they were (p in decimals, all digits, no new types)
8. frames     the new screens, pixel for pixel
Prints 'passed N of M'."""
import os, re, struct, subprocess, sys, tempfile
import sheetpage
from said import Said
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = '../sim/build/sim'
V, UPDATE = '-v' in sys.argv, '--update' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return [LET[c] if c != ' ' else 'DOT' for c in w.upper()]
def tok(s):
    """a typed expression as keys: frac{a}{b}, ^{a} (templates), ln( tan(, digits"""
    out, i = [], 0
    def grp(i):
        d, j = 1, i + 1
        while d: d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        return s[i + 1:j - 1], j
    while i < len(s):
        if s.startswith('frac', i):
            a, i = grp(i + 4); b, i = grp(i)
            out += ['FRAC'] + tok(a) + ['DOWN'] + tok(b) + ['RIGHT']
        elif s.startswith('atan(', i): out += ['SHIFT', 'TAN']; i += 5
        elif s.startswith('ln(', i): out += ['SHIFT', 'EXP']; i += 3
        elif s[i] == '^': a, i = grp(i + 1); out += ['POW'] + tok(a) + ['RIGHT']
        else:
            m = {'+': 'PLUS', '-': 'MINUS', '(': 'LPAR', ')': 'RPAR', '.': 'DOT', 'x': 'XTT', '²': 'SQUARE'}.get(s[i], s[i])
            out += {'=': ['SHIFT', 'LPAR'], 't': ['ALPHA', 'DIV'], 'y': ['ALPHA', 'MINUS']}.get(s[i], [m])
            i += 1
    return out

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\xe6\xc4': '∩', b'\xe6\xc3': '∪',
       b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\xe5\xd3': '₃', b'\xc2': 'x̄', b'\x90': 'x', b'\xe6\xb1': '≈', b'\xe5\xbe': '±', b'\xe5\xbf': '∓',
       b'\xe5\x51': 'Σ', b'\xe5\xde': 'ₙ', b'\x7f\x53': '∞', b'\xe6\x91': '→', b'\xe5\x94': '…', b'\xe6\xbb': '∫'}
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
    e.update(SIM_APP='os', SIM_ROWS='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1')
    if board is not None: e['SIM_BOARD'] = str(board)
    e.update(env)
    p = subprocess.run([SIM] + (ks.split() if isinstance(ks, str) else ks), capture_output=True, timeout=300, env=e)
    log = p.stderr.decode('latin-1')
    frames, cur, work = [], [], []
    for l in log.split('\n'):
        if l.startswith('KEY '): frames.append(cur); cur = []
        elif l.startswith('WORK '): work.append(decode(l[5:]))
        else:
            m = re.match(r'(TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', l)
            if m: cur.append((int(m[2]), int(m[3]), decode(m[4])))
    frames.append(cur)
    return {'log': log, 'rc': p.returncode, 'frame': p.stdout, 'frames': frames, 'last': frames[-1], 'texts': [t for x, y, t in frames[-1]], 'work': work}
def par(f, xs):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as ex: return list(ex.map(f, xs))
def joined(r): return ' | '.join(r['texts'])

#--- 1. the setting ------------------------------------------------------------------------------------------------
_enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', _enum[_enum.index('SI_ANGLE'):_enum.index('SI_COUNT')])
BOARD = SI.index('SI_BOARD')
check('SI_BOARD, then only values added later (older CG100P.CFG files load)', SI[BOARD:SI.index('SI_SUBJ')] == ['SI_BOARD', 'SI_LANG', 'SI_OFFTIME', 'SI_DIMTIME', 'SI_CASIOTIMES', 'SI_REGION', 'SI_OSSAVE',
                                                                                                        'SI_ANIMSPEED', 'SI_OFFFX', 'SI_STARTANIM', 'SI_OLDEXE', 'SI_CARET', 'SI_CARETBLINK', 'SI_CARETSHAPE', 'SI_LINES', 'SI_BEHIND'], SI[BOARD:])
def stored(keys, before=None, **env):
    with tempfile.TemporaryDirectory() as st:
        f = os.path.join(st, 'CG100P.CFG')
        if before: open(f, 'wb').write(before)
        r = run(keys, None, SIM_STORE=st, **env)
        cfg = open(f, 'rb').read() if os.path.exists(f) else b''
        return r, cfg, (run('', None, SIM_STORE=st) if cfg else None)
find = ['HOME', 'CATALOG'] + word('exam board')
ROW = ['HOME', '1', 'SETTINGS'] + ['UP'] * 7        # Calculate's Settings, on Exam Board
r = run(find, None)
check('HOME search EXAM BOARD: the setting first', any('Exam Board' in t for t in r['texts'][:3]), r['texts'][:6])
r = run(['HOME', 'CATALOG'] + word('edexcel'), None)
check('HOME search EDEXCEL finds it', 'Exam Board' in joined(r), joined(r))
r = run(find + ['EXE'], None)
check('... opens My Subjects at once: AQA', 'Exam Board' not in joined(r) and 'AQA' in joined(r) and 'Edexcel' not in joined(r), joined(r))
r = run(ROW + ['EXE'], None)
check('Calculate > SETTINGS > Exam Board opens it too, on A-level Maths', r['texts'][:3] == ['My Subjects', 'A-level Maths', 'AQA'], joined(r))
r = run(find + ['EXE', 'EXE'], None)
check('its list: AQA, then Edexcel', [t for t in r['texts'] if t in ('AQA', 'Edexcel')][-2:] == ['AQA', 'Edexcel'], joined(r))
r, cfg, _ = stored(find + ['EXE', 'EXE', 'DOWN', 'EXE', 'BACK', 'HOME'])
check('Edexcel chosen is saved', len(cfg) > 12 + BOARD and cfg[12 + BOARD] == 1, cfg[:12].hex())
r = run(find + ['EXE'], None, SIM_VANILLA='1')
check('extras off: no such setting', 'Exam Board' not in joined(r), joined(r))
a, b = run('HOME', 1, SIM_VANILLA='1'), run('HOME', None, SIM_VANILLA='1')
check('extras off: HOME the same with Edexcel saved', a['frame'] == b['frame'])

#--- 2. the tour ----------------------------------------------------------------------------------------------------
Q = ['RIGHT'] * 5 + ['DOWN']               # (V200UX: Next is lit first; DOWN goes round to A-level Maths)
r = run(Q, None, SIM_ONBOARD='1')
check('tour: What do you study? A-level Maths with AQA is ticked', r['texts'][:3] == ['What do you study?', 'A-level Maths', 'AQA'], joined(r))
r = run(Q + ['OK'], None, SIM_ONBOARD='1')
check('... OK on it: its boards, AQA first, Edexcel', [t for t in r['texts'] if t in ('AQA', 'Edexcel')][-2:] == ['AQA', 'Edexcel'], joined(r))
ON = ['RIGHT', 'RIGHT', 'BACK']                 # (the first choices, the last page, HOME)
r, cfg, _ = stored(Q + ['OK', 'OK'] + ON, SIM_ONBOARD='1')
check('OK, OK: AQA', len(cfg) > 12 + BOARD and cfg[12 + BOARD] == 0, len(cfg))
r, cfg, _ = stored(Q + ['OK', 'DOWN', 'OK'] + ON, SIM_ONBOARD='1')
check('OK, DOWN, OK: Edexcel, kept', len(cfg) > 12 + BOARD and cfg[12 + BOARD] == 1, len(cfg))
r = run(Q + ['UP', 'OK'], None, SIM_ONBOARD='1')
check('Next goes on to the first choices', 'Make it yours' in r['texts'], joined(r))
r, cfg, _ = stored('BACK', SIM_ONBOARD='1')
check('BACK on page 1: AQA', cfg and cfg[12 + BOARD] == 0)

#--- 3. the booklet -------------------------------------------------------------------------------------------------
sys.path.insert(0, '../tools')
import mksheets, zlib
packed = open('../src/sheets_packed.c').read()
z = bytes(int(x) for x in packed[packed.index('= {') + 3:packed.index('};')].split(','))
raw = mksheets.raw()
check('sheets_packed.c is cgos/sheets (python3 tools/mksheets.py)', zlib.decompress(z) == raw)
DB = dict(SIM_APP='db')
FORM = 'DOWN DOWN DOWN EXE'          # (the sciences are below it)
words = lambda r: [t for t in r['texts'] if not t.isdigit()]         # (without the rows' numbers)
r = run(FORM, 1, **DB)
check('Formulae with Edexcel', words(r)[-9:] == ['Formulae: Edexcel', '[CATALOG]: Search', 'A-level: Booklet', 'A-level: Must Know', 'GCSE: Formulae', 'Unit Circle', 'Exact Values', 'Statistical Tables', 'Statistics Help'], r['texts'])
r = run(FORM, 0, **DB)
check('Formulae with AQA', words(r)[-7:] == ['Formulae', '[CATALOG]: Search', 'A-level: Booklet', 'A-level: Must Know', 'GCSE: Formulae', 'Unit Circle', 'Exact Values'], r['texts'])
def pieces(keys, board):
    """(V210SHEETS: the notes page draws it) every line of words and every formula of the page, in order, each once: sheetpage.py"""
    return sheetpage.walked(run(keys + ' DOWN' * 200, board, SIM_COST='1', **DB)['log'].split('\n'), 200)[1]
book = pieces(FORM + ' EXE', 1)
PAGES = 'v110edexcel_pages.txt'
if UPDATE: open(PAGES, 'w').write('\n'.join(book) + '\n')
check('booklet: every piece as pinned (%s)' % PAGES, os.path.exists(PAGES) and open(PAGES).read() == '\n'.join(book) + '\n')
HAND = [        # Pearson's booklet, the page each is on
    ('p5 sphere, cone', 'Surface area of sphere=4πr²', 'Area of curved surface of cone', '=πr×slant height'),
    ('p5 arithmetic series', 'S(n)=(1)÷(2)n(a+l)=(1)÷(2)n[2a+(n-1)d]'),
    ('p5 binomial series', '=1+nx+(n(n-1))÷(1×2)x²', '(n(n-1)...(n-r+1))÷(1×2×...×r)x^(r)', '|x|<1', 'T real', '([[n][r]])=nCr=(n!)÷(r!(n-r)!)'),
    ('p5 change of base', 'Logarithms and exponentials', 'log(a)(x)=(log(b)(x))÷(log(b)(a))', 'e^(xln(a))=a^(x)'),
    ('p5 geometric series', 'S(n)=(a(1-r^(n)))÷(1-r)', 'S(∞)=(a)÷(1-r)', '|r|<1'),
    ('p6 A±B', 'sin(A±B)=sin(A)cos(B)', '±cos(A)sin(B)', 'cos(A±B)=cos(A)cos(B)', '∓sin(A)sin(B)', '(tan(A)±tan(B))÷(1∓tan(A)tan(B))'),
    ('p6 sums to products', 'sin(A)+sin(B)=2sin((A+B)÷(2))cos((A-B)÷(2))', 'sin(A)-sin(B)=2cos((A+B)÷(2))sin((A-B)÷(2))',
     'cos(A)+cos(B)=2cos((A+B)÷(2))cos((A-B)÷(2))', 'cos(A)-cos(B)=-2sin((A+B)÷(2))sin((A-B)÷(2))'),
    ('p6 small angles', 'cos(θ)≈1-(θ²)÷(2)', 'is measured in radians'),
    ('p6 first principles', "f'(x)=(h→0)(f(x+h)-f(x))÷(h)"),
    ('p6 derivatives', 'M ksec²(kx)', 'M ksec(kx)tan(kx)', 'M -kcosec²(kx)', 'M -kcosec(kx)cot(kx)', "(f'(x)g(x)-f(x)g'(x))÷((g(x))²)"),
    ('p7 integrals', '(1)÷(k)tan(kx)', '(1)÷(k)ln|sec(kx)|', '(1)÷(k)ln|sin(kx)|', '-(1)÷(k)ln|cosec(kx)+cot(kx)|', '(1)÷(k)ln|tan((1)÷(2)kx)|', '(1)÷(k)ln|sec(kx)+tan(kx)|',
     '(1)÷(k)ln|tan((1)÷(2)kx+(1)÷(4)π)|', '∫u(dv)÷(dx)dx=uv-∫v(du)÷(dx)dx'),
    ('p7 numerical methods', 'The trapezium rule:', '∫[a,b]ydx≈(1)÷(2)h{(y(0)+y(n))', '+2(y(1)+y(2)+...+y(n-1))}', 'h=(b-a)÷(n)', "x(n+1)=x(n)-(f(x(n)))÷(f'(x(n)))"),
    ('p7 probability', "P(A')=1-P(A)", 'P(A∪B)=P(A)+P(B)-P(A∩B)', 'P(A∩B)=P(A)P(B|A)', "(P(B|A)P(A))÷(P(B|A)P(A)+P(B|A')P(A'))",
     'For independent events', 'P(B|A)=P(B)', 'P(A|B)=P(A)', 'P(A∩B)=P(A)P(B)'),
    ('p8 standard deviation', 'Interquartile range=IQR=Q(3)-Q(1)', 'S(xx)=Sum(x-(x))²=Sumx²-((Sumx)²)÷(n)', '√((S(xx))÷(n)) or √((Sumx²)÷(n)-(x)²)'),
    ('p8 distributions', 'T Binomial', 'B(n, p)', 'P(X=x)=([[n][x]])p^(x)(1-p)^(n-x)', 'M np', 'np(1-p)', '((x)-μ)÷((σ)÷(√(n)))~N(0, 1)'),
    ('p8 kinematics', 'v=u+at', 's=ut+(1)÷(2)at²', 's=vt-(1)÷(2)at²', 'v²=u²+2as', 's=(1)÷(2)(u+v)t'),
]
for h in HAND: check('booklet ' + h[0], all(any(s in p for p in book) for s in h[1:]), [s for s in h[1:] if not any(s in p for p in book)])
for i, n in ((1, 'Must Know'), (2, 'GCSE')):
    k = FORM + ' DOWN' * i + ' EXE'
    e, q = pieces(k, 1), pieces(k, 0)
    check(n + ': the header names Edexcel, the rest is the shared text', e[0] != q[0] and 'Edexcel' in e[0] and [l.replace('Edexcel: ', 'A-level: ') for l in e[1:]] == q[1:], (e[0], q[0]))        # (its table's heading goes up beside the name)

#--- 4. the tables --------------------------------------------------------------------------------------------------
want = {'B': {}, 'N': [], 'R': {}, 'D': []}
for l in open('v110edexcel_tables.txt'):
    p = l.split()
    if p[0] == 'B': want['B'].setdefault(int(p[1]), []).append(p[3:])
    if p[0] == 'N': want['N'].append(p[1:])
    if p[0] == 'R': want['R'][p[1]] = p[2:]
    if p[0] == 'D': want['D'].append(p[1:])
def rows(f, y0):
    """a table's rows as drawn: [cells by x] per y"""
    d = {}
    for x, y, t in f:
        if y - (23 if 0 else 0) >= y0: d.setdefault(y, []).append((x, t))
    return [[t for x, t in sorted(v)] for y, v in sorted(d.items())]
TAB = FORM + ' UP UP EXE'
base = min(y for x, y, t in run(TAB + ' EXE', 1, **DB)['last'] if t == '0')      # the first row's y
NS = [5, 6, 7, 8, 9, 10, 12, 15, 20, 25, 30, 40, 50]
def bino(j):
    k, half = j
    r = run(TAB + ' EXE' + ' RIGHT' * ((2 * (k - 5) + half) % 26) + ' DOWN' * 40, 1, **DB)
    head = ' '.join(t for x, y, t in r['last'])
    got = {}
    for f in r['frames'][-41:]:
        for c in rows(f, base):
            if len(c) == 6: got[int(c[0])] = c[1:]
    w = want['B'][NS[k]]
    return NS[k], half, 'B(%d, p)' % NS[k] in head and got == {x: w[x][5 * half:5 * half + 5] for x in range(len(w))}, (head[:80], len(got), len(w))
for n, half, ok, why in par(bino, [(k, h) for k in range(13) for h in (0, 1)]):
    check('binomial n=%d, p %s: every value as printed' % (n, '0.30-0.50' if half else '0.05-0.25'), ok, why)
r = run(TAB + ' DOWN EXE', 1, **DB)
check('percentage points of the Normal: all 12', rows(r['last'], base) == want['N'], rows(r['last'], base)[:2])
r = run(TAB + ' DOWN DOWN EXE' + ' DOWN' * 34, 1, **DB)
got = {c[0]: c[1:] for f in r['frames'][-35:] for c in rows(f, base) if len(c) == 6}
check('PMCC critical values: all 34 rows', got == want['R'], (len(got), [k for k in want['R'] if got.get(k) != want['R'][k]][:4]))
r = run(TAB + ' UP EXE' + ' DOWN' * 20, 1, **DB)
got = []
for f in r['frames'][-21:]:
    for c in rows(f, 24):
        if len(c) == 20 and c not in got: got.append(c)
check('random numbers: all 20 rows of 20', got == want['D'], (len(got), got[:1]))
r = run(['HOME', 'CATALOG'] + word('percentage points') + ['EXE'], 1)
check('HOME search PERCENTAGE POINTS opens the tables', 'Statistical Tables' in r['texts'], joined(r))
TABLES = ['Binomial Cumulative', 'Percentage Points', 'Correlation (PMCC)', 'Random Numbers']
def linked(k):
    r = run(FORM + ' EXE' + ' DOWN' * k + ' EXE BACK', 1, SIM_COST='1', **DB)
    h = [l.split()[-1] for l in r['log'].split('\n') if l.startswith('COST ')]
    return next((t for x, y, t in r['frames'][-2] if y < 20 and t in TABLES), None), h[-1] == h[-3]
opened = [x for x in par(linked, range(60, 120)) if x[0]]
check('the four tables open from the booklet, BACK: the booklet, where it was', {t for t, _ in opened} == set(TABLES) and all(b for _, b in opened), opened)

#--- 5. the words ----------------------------------------------------------------------------------------------------
def all_text(keys, board, **env): return ' '.join(t for f in run(keys, board, **env)['frames'] for x, y, t in f)
SWEEP = [('Formulae', FORM + ' EXE' + ' RIGHT' * 18 + ' BACK DOWN EXE BACK DOWN EXE BACK DOWN EXE BACK DOWN EXE BACK DOWN EXE', DB),
         ('Help', 'EXE SHIFT TOOLS OK' + ' PGDOWN PGDOWN PGDOWN RIGHT' * 13 + ' PGDOWN' * 20, {'SIM_HELP': '1'}), ('the types', ' '.join(['HOME', 'CATALOG'] + word('question') + ['EXE'] + ['PGDOWN'] * 40), {}),
         ('search', ' '.join(['HOME', 'CATALOG'] + word('formulae')), {})]
for n, k, env in SWEEP:
    e, q = all_text(k, 1, **env), all_text(k, 0, **env)
    check('%s with Edexcel: no "AQA"' % n, 'AQA' not in e, e[max(0, e.find('AQA') - 60):][:120])
    check('%s with AQA: no "Edexcel"' % n, 'Edexcel' not in q and 'Pearson' not in q)
    if n == 'Help': check('Help names the board', "Edexcel's formulae booklet" in e and "AQA's formulae booklet" in q)
    if n == 'the types': check('two types more with Edexcel', all(s in e and s not in q for s in ('Normal Approximation', 'Ladder: Rod on Rough Ground')))
r = run(['HOME', 'CATALOG'] + word('ladder'), 0)
check('AQA: LADDER as before (no such type)', 'Ladder' not in joined(r), joined(r))

#--- 6. the questions -------------------------------------------------------------------------------------------------
PICK = ['HOME', 'CATALOG'] + word('question') + ['EXE']
def form(t, *f):
    """a type by its words, its fields: None empty, a number: that many DOWN in a choice, else typed"""
    ks = PICK + word(t) + ['EXE']
    for v in f[:-1]: ks += ['EXE'] if v is None else ['EXE'] + ['DOWN'] * v + ['EXE'] if isinstance(v, int) else tok(v) + ['EXE']
    v = f[-1]                               # (V200UX: a number at the end is the Accuracy row's: OK opens it, EXE goes past it)
    ks += ['EXE'] if v is None else ['OK'] + ['DOWN'] * v + ['OK'] if isinstance(v, int) else tok(v) + ['EXE']
    return ks + ['NEXTTAB']
def every(ks, board):
    """the answers (all of them: the Result tab scrolled) and the Working"""
    r = run(ks + ['DOWN'] * 14, board)
    a = ' | '.join(t for f in r['frames'][len(ks):] for x, y, t in f)
    return a, '\n'.join(run(ks + ['TOOLS', 'EXE'], board)['work'])
Qs = [  # (paper and question, keys, the answers the scheme wants, its method in the Working)
    ('Jun22 P31 Q1a', form('binomial distribution', '15', '0.48', '3', None, None, '5', None, None, None, None, None, None, 0), ['P(X=3)=0.0197', 'P(X≥5)=0.920'], ['0.01966', '1-P(X≤4)', '0.92013']),
    ('Jun22 P31 Q1b', form('normal approximation', '250', '0.48', 3, '110', 0), ['Y~N(120, 62.4)', 'P(X>110)≈P(Y>110.5)', 'P(Y>110.5)=0.885'], ['=0.8854']),
    ('Jun22 P31 Q2ab', form('normally distributed', '8', None, '7.94', '8.09', 0, None, '7.902', 0, '0.025', None, 0, None, 0), ['σ=0.0500', '=0.849'], ['z=-1.96']),
    ('Jun22 P31 Q2d', form('binomial distribution', '200', '0.015', None, None, '6', None, None, None, None, None, None, None, 0), ['P(X<6)=0.918'], ['P(X≤5)']),
    ('Jun22 P31 Q4', form('binomial hypothesis', '50', '0.1', 2, '5', '15'), ['H0: p=0.1', 'X≤0 or X≥10'], ['0.0051538', '0.024538', '0.029692']),
    ('Jun22 P31 Q6c', form('exponential model', 2, 1, 1, '-0.05', '1.92', None, None, None, None, None, None, 1), ['a=83.2', 'n=-0.05'], []),
    ('Jun23 P31 Q2d', form('binomial hypothesis', '110', 'frac{1}{7}', 0, '5', '9'), ['H0: p=', '(1)÷(7)', 'Reject H0'], ['0.038292', 'X~B(110,(1)÷(7))']),
    ('Jun23 P31 Q4bc', form('normal hypothesis', '175.4', '6.8', 2, '5', '52', '177.2', None), ['H1: μ≠175.4', '0.02814', 'p-value=0.05628', 'x̄≥177.25', 'Do not reject H0'], ['p-value=2×0.02814', '0.02814 ≥ 0.025']),
    ('Jun24 P31 Q1d', form('normal approximation', '600', 'frac{1}{6}', 3, '95', 0), ['Y~N(100, 83.3333)', 'P(Y>95.5)=0.689'], ['1÷6', '=-0.493']),
    ('Jun24 P31 Q2b', form('correlation', '-0.51', '10', 0, '5', None), ['Do not reject H0'], ['0.5494']),
    ('Jun22 P32 Q3', form('forces as vectors', '4', '-1', '2', '3', None, None, 0, None, None, '4', None, None, '4', 0), ['a=1.5i+0.5j'], []),
    ('Jun22 P32 Q1', form('variable acceleration', 1, '3x²', '-6x^{frac{1}{2}}', '4', None, None, '1', '-4', '1', 0, 0, None, None, 0), ['s=-62i+24j m'], ['c=-63', 'c=28']),
    ('Jun22 P32 Q2', form('inclined', 3, 'frac{3}{4}', '5', 3, 0, None, None, '0.5', None, None, None, 0, 0), ['a=1.96', '(down the slope)', 'R=39.2'], ['mg cos θ']),
    ('Jun22 P32 Q4', form('ladder', 1, 2, 'frac{3}{5}', '2', None, None, None, '2', '1.5', None, 0), ['(6)÷(5)', '(57)÷(25)', '(8)÷(19)'], ['Moments about A']),
    ('Jun23 P32 Q1', form('suvat', None, '0', None, '3.2', '5', 0), ['v=16 m/s', 's=40 m'], ['v = u + at']),
    ('Jun23 P32 Q4a', form('forces as vectors', '2.4', '1', None, None, None, None, 0, None, None, '1', '-16', '-3', '5', 0), ['v=-4i+2j'], []),
    ('Jun23 P32 Q6', form('ladder', 0, 3, 'frac{3}{4}', '2', None, None, None, None, None, None, 0), ['(2)÷(3)Mg', '(2)÷(3)', '(√(13))÷(3)Mg'], ['S×2 sin θ=Mg×1 cos θ']),
    ('Jun24 P32 Q5', form('projectile', '35', 3, 'frac{3}{4}', None, None, None, None, None, None, None, None, None, None, None, 0), ['R=120 m', 'H=22.5 m'], []),
    ('Jun24 P32 Q6', form('ladder', 1, 3, 'frac{4}{3}', '2', '1.5', None, None, None, None, None, 0), ['(2)÷(5)', '(8)÷(19)'], ['T×1.5=Mg×1 cos θ']),
    ('Jun23 P2 Q7', form('implicit', 'x^{3}+2xy+3y²=47', '-2', '5', 1, 0), ['-(11)÷(13)', '13x-11y+81=0'], ['2y + 2x dy/dx']),
    ('Jun24 P1 Q10', form('tangent', '8x-x^{frac{5}{2}}', '4', None, 0), ['12x+y-48=0'], []),
    ('Jun23 P2 Q13c', form('partial', 'frac{6x}{(3+x)²}', 1, '0.2', '0.4', None, None), ['6ln((17)÷(16))-(45)÷(136)'], []),
]
res = par(lambda q: every(q[1], 1), Qs)
for (n, k, ans, wk), (a, w) in zip(Qs, res):
    check(n + ': the answers', all(s in a for s in ans), ([s for s in ans if s not in a], a[:300]))
    if wk: check(n + ': the method', all(s in Said(w) for s in wk), ([s for s in wk if s not in Said(w)], w[:300]))
# (a ladder's numbers: the weight and load in newtons, an angle in degrees; what cannot be)
a, w = every(form('ladder', 0, 0, '60', '6', None, '200', None, '700', '4', None, 0), 1)
check('ladder in newtons, by hand: S=(200×3+700×4)cos60°/(6sin60°)=327', 'S=327 N' in a and 'R=900 N' in a and '(17√(3))÷(81)' in a, a[:200])
for n, f, why in (('sin θ=2', (0, 1, '2', '6', None, None, None, None, None, None, 0), 'from 0'), ('a load, not where', (0, 0, '60', '6', None, '200', None, '700', None, None, 0), 'Load from A'),
                  ('a peg off the rod', (1, 0, '60', '2', '3', None, None, None, None, None, 0), 'on the rod')):
    r = run(form('ladder', *f), 1)
    check('ladder, %s: says why' % n, why in joined(r), joined(r))
r = run(form('normal approximation', '250', '1.2', 3, '110', 0), 1)
check('normal approximation, p=1.2: Range ERROR', 'Range ERROR' in joined(r), joined(r))

#--- 7. AQA as it was --------------------------------------------------------------------------------------------------
a, w = every(form('binomial hypothesis', '110', 'frac{1}{7}', 0, '5', '9'), 0)
check('AQA: p in decimals, as before', 'p=0.142857' in a and '(1)÷(7)' not in (a + w).replace('n=110, p=(1)÷(7), Level', ''), a[:200])
a, w = every(form('normal hypothesis', '175.4', '6.8', 2, '5', '52', '177.2', None), 0)
check('AQA: no p-value, no critical region', 'p-value' not in a + w and 'CR:' not in a, a[:200])
a, w = every(form('projectile', '35', 'atan(frac{3}{4})', None, None, None, None, None, None, None, None, None, None, None, None, 0), 0)
check('AQA: all digits until Accuracy is set', 't=4.285714286' in a, a[:200])
a, w = every(form('tangent', '8x-x^{frac{5}{2}}', '4'), 0)
check('AQA: ax+by=c', '12x+y=48' in w.replace('\x90', 'x') and '48=0' not in a, a[:200])
KEYS = [q[1] for q in Qs if q[0] not in ('Jun22 P31 Q1b', 'Jun24 P31 Q1d') and 'ladder' not in q[0]]
same = par(lambda k: run(k, 0)['frame'] == run(k, None)['frame'] if k[len(PICK):len(PICK) + 6] != word('ladder') else True, KEYS)
check('AQA chosen is the default: %d question screens the same' % len(KEYS), all(same))

#--- 8. the frames ------------------------------------------------------------------------------------------------------
FR = 'v110edexcel_frames'
SHOTS = [('list', FORM, DB), ('booklet', FORM + ' EXE', DB), ('integrals', FORM + ' EXE' + ' RIGHT' * 15, DB), ('bayes', FORM + ' EXE' + ' RIGHT' * 18, DB),
         ('know', FORM + ' DOWN EXE', DB), ('gcse', FORM + ' DOWN DOWN EXE', DB), ('tables', TAB, DB), ('binomial', TAB + ' EXE', DB), ('binomial50', TAB + ' EXE' + ' LEFT' * 11 + ' UP', DB),
         ('normal', TAB + ' DOWN EXE', DB), ('pmcc', TAB + ' DOWN DOWN EXE', DB), ('random', TAB + ' UP EXE', DB),
         ('binomial_full', TAB + ' EXE', dict(DB, SIM_FULL='1')), ('pmcc_theme', TAB + ' DOWN DOWN EXE', dict(DB, SIM_THEME='2')),
         ('setting', ' '.join(ROW), {}), ('subjects', ' '.join(find + ['EXE']), {}), ('board_list', ' '.join(find + ['EXE', 'EXE']), {}), ('tour', ' '.join(Q), dict(SIM_ONBOARD='1', SIM_BOARD='0')), ('tour_full', ' '.join(Q), dict(SIM_ONBOARD='1', SIM_FULL='1', SIM_BOARD='0')),
         ('approx_form', ' '.join(PICK + word('normal approximation') + ['EXE']), {}), ('approx', ' '.join(Qs[1][1]), {}),
         ('ladder_form', ' '.join(PICK + word('ladder') + ['EXE']), {}), ('ladder', ' '.join(Qs[13][1]), {}), ('ntest', ' '.join(Qs[7][1]), {}), ('btest', ' '.join(Qs[6][1]), {})]
def ppm(out):
    from PIL import Image
    h = out.split(b'\n', 3)
    w, ht = map(int, h[1].split())
    return Image.frombytes('RGB', (w, ht), h[3])
from PIL import Image
if UPDATE: os.makedirs(FR, exist_ok=True)
for (n, k, env), r in zip(SHOTS, par(lambda s: run(s[1], 1, **s[2]), SHOTS)):
    im, path = ppm(r['frame']), os.path.join(FR, n + '.png')
    if UPDATE: im.save(path)
    check('frame ' + n, os.path.exists(path) and Image.open(path).convert('RGB').tobytes() == im.tobytes())
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
