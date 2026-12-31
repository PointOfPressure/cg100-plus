#!/usr/bin/env python3
"""V210TEXIN: System > CG100+ > TeX Typing (Experimental): the line that is typed, set by tex.c. docs/reports/REPORT-v210texin.md
    tests/v210texintest.py [-v] [part ...]
1. lines    more than a hundred typed lines, every template, nested, empty, long, with the switch off and on: the same linear text, the same answers
2. places   the cursor in each of them, from the end to the start with LEFT, then with RIGHT: inside the line's box and on the screen, never where the
            place beside it was; as many places as with Casio's letters
3. delete   DEL until nothing is there: the empty line again, as it was before the first key
4. signs    x is a dot between figures (half way up, room on both sides: no decimal point), a cross beside a vector or a matrix
5. switch   its row, its search, what it says, that it is kept; a missing CGFONT.CGP; Casio's own (SIM_VANILLA) never has it
6. apps     Graph&Table and Recursion have it; the fields that stay Casio's are as they were, to the pixel
Prints 'passed N of M'."""
import scratch
import io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM, VERB = os.path.abspath(os.environ.get('CG_SIM', '../sim/build/sim')), '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['lines', 'places', 'delete', 'signs', 'switch', 'apps']
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600]))

TMP = tempfile.mkdtemp()
KEEP = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
def sim(keys, on=1, store=None, **e):
    """the last screen, the whole log"""
    e = dict(KEEP, SIM_APP='os', SIM_STORE=store or tempfile.mkdtemp(dir=TMP), SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_PLACELOG='1', **{k: str(v) for k, v in e.items()})
    if on is not None: e['SIM_TEXTYPE'] = str(on)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e)
    a = np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.stdout[:2] == b'P6' else np.zeros((224, 396, 3), int)
    return a, p.stderr.decode('latin-1')
same = lambda a, b: a.shape == b.shape and (a == b).all()
keys_of = lambda log: re.split(r'^KEY ', log, flags=re.M)[1:]
maths = lambda s: re.findall(r'^MATH -?\d+ -?\d+ (.*)$', s, re.M)
texts = lambda s: re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', s, re.M)
place = lambda s: [tuple(map(int, m)) for m in re.findall(r'^PLACE (-?\d+) (-?\d+) (-?\d+)  (-?\d+) (-?\d+) (-?\d+) (-?\d+)$', s, re.M)]
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
Q = lambda words: 'HOME CATALOG ' + ' '.join(LET[c] for c in words)

DD, D2, INT, SUM, ABS = 'CATALOG 2 1', 'CATALOG 2 2', 'CATALOG 2 3', 'CATALOG 2 4', 'CATALOG 4 1'
MIXED, ROOT, LOGB = 'SHIFT FRAC', 'SHIFT SQRT', 'SHIFT POW'
LINES = [l.strip() for l in ('''
1 PLUS 2
1 2 MUL 3 DOT 5
3 DOT 5 MUL 2 DOT 5 MUL 4
MINUS 3 MUL MINUS 4
2 MINUS MINUS 5
5 DIV 2 DIV 4
7 MUL DIV
MUL
PLUS PLUS
DOT 5 PLUS DOT
1 2 3 4 5 6 7 8 9 0 PLUS 9 8 7 6 5 4 3 2 1 0 MUL 1 1 1 1 1 1 1 1
FRAC
FRAC 1
FRAC 1 DOWN 2
1 FRAC 2 RIGHT PLUS 1 FRAC 3
1 FRAC 2 FRAC 3 FRAC 4
FRAC FRAC 1 DOWN 2 RIGHT DOWN 3
FRAC SQRT 2 PLUS 1 RIGHT DOWN SQRT 3 MINUS 1
FRAC 1 PLUS FRAC 1 DOWN 2 RIGHT DOWN 3 MUL 4
FRAC XTT SQUARE MINUS 1 DOWN XTT PLUS 1
{MIXED}
{MIXED} 1 RIGHT 2 DOWN 3
{MIXED} 2 RIGHT 1 DOWN 2 RIGHT MUL 4
SQRT
SQRT 1 6
SQRT 2 PLUS XTT SQUARE RIGHT MUL 5
SQRT SQRT SQRT 2
SQRT 1 FRAC 2 RIGHT PLUS 3
2 SQRT 3 RIGHT PLUS 5 SQRT 3
{ROOT}
{ROOT} 3 RIGHT 2 7
{ROOT} 4 RIGHT 1 FRAC 1 6
SQUARE
POW
3 SQUARE
3 POW 4
2 POW 3 POW 2
2 POW 3 POW 4 POW 5
2 POW XTT PLUS 1 RIGHT PLUS EXP 3
2 POW 2 MUL 5
2 POW 1 FRAC 2
LPAR 1 FRAC 2 RIGHT PLUS 3 RPAR SQUARE
LPAR 2 PLUS 3 RPAR POW 3
SQRT 5 RIGHT SQUARE
XTT SQUARE POW 3
EXP
EXP 1
EXP MINUS XTT SQUARE
EXP 1 FRAC 2
2 EXP10 5
2 EXP10 MINUS 3
1 DOT 5 EXP10 5 RIGHT MUL 3 EXP10 2
SHIFT EXP
SIN 3 0 RPAR
SIN 3 0 RPAR MUL COS 6 0 RPAR
SIN 3 0
TAN XTT
SIN 3 0 RPAR SQUARE PLUS COS 3 0 RPAR SQUARE
SHIFT SIN 1 RPAR
SHIFT COS 1 FRAC 2 RIGHT RPAR
SHIFT TAN 1
SIN COS TAN 1
{LOGB}
{LOGB} 2 RIGHT 8
{LOGB} 2 RIGHT 8 RIGHT MUL 3
SHIFT SQUARE 1 0 0 RPAR
LPAR
LPAR 1 PLUS 2 RPAR MUL LPAR 3 MINUS 4 RPAR
LPAR LPAR 1 PLUS 2 RPAR SQUARE MINUS LPAR 3
LPAR LPAR LPAR LPAR LPAR 1 RPAR RPAR RPAR RPAR RPAR
2 LPAR 3 PLUS 4
RPAR
LPAR MINUS 3 RPAR SQUARE
{ABS}
{ABS} MINUS 3 RIGHT MUL 2
{ABS} 1 FRAC 2 RIGHT MINUS 3
{DD}
{DD} XTT SQUARE RIGHT 3
{DD} SIN XTT RPAR RIGHT 0
{D2}
{D2} XTT POW 3 RIGHT RIGHT 5
{INT}
{INT} XTT SQUARE RIGHT 0 RIGHT 1
{INT} SQRT XTT RIGHT RIGHT 1 RIGHT 4
{INT} 1 FRAC XTT RIGHT RIGHT 1 RIGHT EXP 1
2 MUL {INT} 3 XTT RIGHT 0 RIGHT 2 RIGHT PLUS 1
{SUM}
{SUM} XTT RIGHT XTT RIGHT 1 RIGHT 1 0
{SUM} XTT SQUARE RIGHT XTT RIGHT 1 RIGHT 5 RIGHT DIV 5
{SUM} 1 FRAC XTT RIGHT RIGHT XTT RIGHT 1 RIGHT 4
SHIFT 7 MUL 5 SQUARE
2 SHIFT 7 FRAC 3
5 CATALOG 3 3 2
6 CATALOG 3 2 2
5 CATALOG 3 1
ALPHA XTT PLUS ALPHA FRAC
ALPHA XTT ALPHA FRAC MUL ALPHA SQRT
XTT SQUARE PLUS 2 XTT PLUS 1
3 XTT MUL 4 XTT
XTT MUL XTT
2 XTT POW 3 RIGHT MINUS 5 XTT SQUARE PLUS 7 XTT MINUS 1 1
SHIFT MINUS PLUS 1
SHIFT MINUS MUL 2 PLUS SHIFT MINUS
2 COMMA 3
FRAC MINUS 5 PLUS SQRT 5 SQUARE MINUS 4 MUL 2 MUL 3 DOWN 2 MUL 2
FRAC 4 DOWN 3 RIGHT SHIFT 7 MUL 5 POW 3
SQRT FRAC 1 2 DOWN 5 RIGHT RIGHT MUL SQRT 5
FRAC 6 DOT 6 7 EXP10 MINUS 1 1 RIGHT MUL 5 DOWN 3 SQUARE
2 POW SQRT 2
2 POW FRAC 1 DOWN 2 POW 3
SQRT 2 POW 3 RIGHT PLUS EXP 2
LPAR 1 PLUS FRAC 0 DOT 0 5 DOWN 1 2 RIGHT RPAR POW 1 2 MUL 5
1 0 0 0 MUL 1 DOT 0 5 POW 1 0
SIN SQRT 2 RIGHT RPAR POW 2
SQRT SIN 3 0 RPAR SQUARE RIGHT RIGHT
1 2 3 PLUS 1 2 3 PLUS 1 2 3 PLUS 1 2 3 PLUS 1 2 3 PLUS 1 2 3 PLUS 1 2 3 PLUS 1 2 3 PLUS 1 2 3 MUL 4
SQRT 1 1 1 1 1 1 1 1 1 1 PLUS 2 2 2 2 2 2 2 2 2 2 PLUS 3 3 3 3 3 3 3 3 3 PLUS 4 4 4 4 RIGHT PLUS 1
'''.format(**globals())).strip().split('\n')]

if 'lines' in PARTS:
    def one(l):
        r = []
        for k in ('OK ' + l, 'OK ' + l + ' EXE'):
            a, b = (sim(k, on, SIM_TEXLOG=1)[1] for on in (0, 1))
            r.append((maths(keys_of(a)[-1]), maths(keys_of(b)[-1]), texts(keys_of(a)[-1]), texts(keys_of(b)[-1])))
            r[-1] += (re.findall(r'^TEX 0.*|^TEXCASIO.*', b, re.M),)
        return r
    check('lines: more than a hundred of them', len(LINES) >= 100 and len(set(LINES)) == len(LINES), len(LINES))
    for l, r in zip(LINES, pool.map(one, LINES)):
        u = lambda s: list(dict.fromkeys(s))            # (how often a line is drawn is each drawer's own)
        check('typed: ' + l, r[0][0] and u(r[0][0]) == u(r[0][1]) and r[0][2] == r[0][3], r[0])
        check('set by TeX\'s rules, no sign of it in Casio\'s letters: ' + l, not r[0][4] and not r[1][4], (r[0][4][:3], r[1][4][:3]))
        check('answer: ' + l, u(r[1][0]) == u(r[1][1]) and r[1][2] == r[1][3], r[1])

if 'places' in PARTS:
    def walk(l):
        n = 46
        r = []
        for on in (0, 1):
            log = keys_of(sim('OK ' + l + ' LEFT' * n + ' RIGHT' * n, on)[1])
            r.append([(place(k) or [None])[-1] for k in log][-2 * n - 1:])
        return r
    for l, (a, b) in zip(LINES, pool.map(walk, LINES)):
        bad = []
        for i, p in enumerate(b):
            if not p: bad.append((i, 'no cursor')); continue
            x, y0, y1, bx0, by0, bx1, by1 = p
            if not (bx0 - 2 <= x <= bx1 + 3 and by0 - 2 <= y0 <= y1 <= by1 + 3): bad.append((i, 'out of its line', p))
            if not (-1 <= x <= 380 and y1 - y0 >= 8): bad.append((i, 'off the screen, or too small', p))
            # the line scrolls: where it is in the line. The same place as before: only where the cursor didn't move with Casio's letters either
            if i and b[i - 1] and a[i] and a[i - 1]:
                moved = lambda q, o: (q[0] - q[3], q[1] - q[4], q[2] - q[4]) != (o[0] - o[3], o[1] - o[4], o[2] - o[4])
                if moved(a[i], a[i - 1]) and not moved(p, b[i - 1]): bad.append((i, 'two places in one', b[i - 1], p, a[i - 1], a[i]))
                if not moved(a[i], a[i - 1]) and moved(p, b[i - 1]) and i % 46 > 40: bad.append((i, 'one more place', p))
        check('places: ' + l, not bad, bad[:4])

    # the cursor glides and fades (Cursor's settings): what is left when it stands is the picture it would have been without
    for l in LINES[::9]:
        for n in (1, 7):
            k = 'OK ' + l + ' LEFT' * n
            still = sim(k, SIM_CARET=0, SIM_BLINK=0)[0]
            check('places: gliding and fading leave nothing behind: %s, %d LEFT' % (l, n), same(sim(k, SIM_CARET=1, SIM_BLINK=0)[0], still) and same(sim(k, SIM_CARET=1, SIM_BLINK=1)[0], still))

if 'delete' in PARTS:
    empty = sim('OK')[0]
    zero = sim('OK', 0)[0]
    n = lambda l: ' DEL' * (len(l.split()) + 6)
    for l, a, b in zip(LINES, pool.map(lambda l: sim('OK ' + l + ' RIGHT' * 9 + n(l), 0)[0], LINES), pool.map(lambda l: sim('OK ' + l + ' RIGHT' * 9 + n(l))[0], LINES)):
        check('delete: ' + l, same(b, empty) or not same(a, zero))
    check('delete: the empty line has a box, not Casio\'s to the pixel', not same(empty, zero))

def ink(a): return (a.sum(2) < 384)
def line_of(keys, **e): return ink(sim(keys, **e)[0])[24:70, :380]
if 'signs' in PARTS:
    # what the sign adds between two ones: the difference of 1 1 and 1 x 1 would move; so the columns between the figures are looked at
    def between(keys, **e):
        a = line_of(keys, SIM_CARET=0, **e)
        cols = np.where(a.any(0))[0]
        runs = np.split(cols, np.where(np.diff(cols) > 2)[0] + 1)
        return a, runs
    a, r = between('OK 1 MUL 1 EXE')
    dot = r[1]
    rows = np.where(a[:22, dot[0]:dot[-1] + 1].any(1))[0]
    fig = np.where(a[:22, r[0][0]:r[0][-1] + 1].any(1))[0]
    check('signs: x is a dot, not a cross', len(dot) <= 4 and len(rows) <= 4, (dot, rows))
    check('signs: ... in the middle of the figures\' height', abs((rows[0] + rows[-1]) / 2 - (fig[0] + fig[-1]) / 2) <= 3 and rows[-1] < fig[-1] - 4, (rows, fig))
    check('signs: ... with room on both sides', dot[0] - r[0][-1] >= 5 and r[2][0] - dot[-1] >= 5, r[:3])
    b, q = between('OK 1 DOT 1 EXE')
    cols = np.where(b[:22, :60].any(0))[0]
    low = [c for c in cols if not b[:12, c].any()]
    check('signs: the decimal point stands on the line, close to its figures', low and cols[-1] - cols[0] < r[2][-1] - r[0][0] - 6, (cols, low))
    mat = sim('OK 2 MUL CATALOG 5 1 ALPHA XTT')[0]
    vec = ink(mat)[24:46, :60]
    cross = np.where(vec.any(0))[0]
    runs = np.split(cross, np.where(np.diff(cross) > 2)[0] + 1)
    check('signs: beside a vector x stays a cross', len(runs[1]) >= 8, runs[:3])

SW = Q('LATEX') + ' EXE'
ON, OFF = ' EXE DOWN DOWN EXE EXE', ' EXE UP UP EXE'         # (V210FONTS: Casio, Smooth, LaTeX in a list; the last EXE: what it says, read)
if 'switch' in PARTS:
    pic, log = sim(Q('LATEX'), None)
    check('switch: HOME\'s search for latex has it first', [t for t in texts(keys_of(log)[-1]) if 'Search' not in t][-1].startswith('Typing  Fonts'), texts(keys_of(log)[-1]))
    for w in ('TEX', 'DOT', 'TYPING', 'TYPESET', 'LATEX TYPING'):
        check('switch: ... and ' + w, any(t.startswith('Typing  Fonts') for t in texts(keys_of(sim(Q(w), None)[1])[-1])))
    for w in ('MULTIPLE OF', 'EXP', 'TIMES', 'MULTIPLY', 'PRINT'):            # (its row stood where a maths question was)
        check('switch: not in the way of ' + w, not any('Typing  Fonts' in t for t in texts(keys_of(sim(Q(w), None)[1])[-1])))
    t = texts(keys_of(sim(SW, None)[1])[-1])
    check('switch: its row is on Display Settings > Fonts, after Notes and Working', 'Notes and Working' in t and t.index('Typing') == t.index('Notes and Working') + 2, t)
    t = texts(keys_of(sim(SW + ' EXE DOWN DOWN EXE', None)[1])[-1])
    check('switch: on, it says what it does', 'Typed maths looks like print.' in t and '\\xa9 is shown as a dot.' in t, t)
    LINE = 'OK 2 MUL 3 FRAC 4'
    d = tempfile.mkdtemp(dir=TMP)
    sim(SW + ON + ' HOME', None, d)
    on, off = sim(LINE, 1)[0], sim(LINE, 0)[0]
    check('switch: it is kept', same(sim(LINE, None, d)[0], on))
    sim(SW + OFF + ' HOME', None, d)
    check('switch: off again', same(sim(LINE, None, d)[0], off))
    check('switch: a fresh CG100+ has it off', same(sim(LINE, None)[0], off) and not same(on, off))
    check('switch: Notes and Working in CASIO letters is another matter', same(sim(LINE, 1, SIM_SMOOTHTEXT=0)[0], on))
    a, log = sim(SW + ' EXE DOWN DOWN EXE', None, SIM_NOPART='tex')
    t = texts(keys_of(log)[-1])
    check('switch: without CGFONT.CGP it says what is missing', any('Smooth Text' in s for s in t) and any("isn't installed" in s for s in t), t)
    check('switch: ... and stays off', same(sim(SW + ON + ' HOME ' + LINE, None, SIM_NOPART='tex')[0], sim('HOME ' + LINE, 0)[0]))
    a, log = sim(LINE, 1, SIM_NOPART='tex')
    check('switch: ... on, the file gone: Casio\'s letters, not a word', same(a, off) and sorted(texts(log)) == sorted(texts(sim(LINE, 0)[1])))
    for l in (LINE, LINE + ' EXE', 'OK ' + LINES[2]):
        check('switch: Casio\'s own is never touched: ' + l, same(sim(l, 1, SIM_VANILLA=1)[0], sim(l, 0, SIM_VANILLA=1)[0]))

if 'apps' in PARTS:
    G = 'HOME 5 XTT SQUARE MINUS 3 MUL XTT'
    for name, k in (('Graph&Table: typing', G), ('Graph&Table: the rows', G + ' EXE 1 FRAC XTT EXE UP'), ('Recursion: typing', 'HOME 7 2 MUL'), ('Show Working', 'OK SHIFT CATALOG ' + ' '.join(LET[c] for c in 'INTEGRATE') + ' EXE 3 XTT SQUARE MUL SIN XTT EXE TOOLS 5')):
        (a, la), (b, lb) = sim(k, 0), sim(k, 1)
        u = lambda log: set(maths(keys_of(log)[-1]))
        check('apps: %s has it, and says the same' % name, not same(a, b) and u(la) <= u(lb) | set(), (u(la), u(lb)))
    # nothing moves at the first key: the rows below stand where they stood
    for name, k in (('Graph&Table', 'HOME 5'), ('Recursion', 'HOME 7')):
        a, b = sim(k)[0], sim(k + ' 2')[0]
        check('apps: %s: the first figure moves nothing below it' % name, same(a[78:], b[78:]))
    for name, k in (('Solver', 'HOME 2 DOWN DOWN EXE XTT SQUARE MINUS 2 MUL XTT'), ('Solver\'s setup', 'HOME 2 DOWN DOWN EXE XTT SQUARE MINUS 2 EXE'), ('Polynomial', 'HOME 2 DOWN EXE EXE 1 FRAC 2'),
                    ('Distribution', 'HOME 3 EXE 2 MUL 3'), ('Statistics', 'HOME 4 2 MUL 3'), ('Spreadsheet', 'HOME B 2 MUL 3'.replace(' B ', ' FRAC ')), ('a question\'s form', Q('NORMAL') + ' EXE 2 MUL 3')):
        check('apps: %s stays Casio\'s, to the pixel' % name, same(sim(k, 0)[0], sim(k, 1)[0]))

print('v210texintest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
