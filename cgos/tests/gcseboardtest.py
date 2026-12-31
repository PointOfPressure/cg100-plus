#!/usr/bin/env python3
"""GCSE Maths taken, and no A-level maths (My Subjects, subject.c; board.c), played from HOME: chosen by way of Calculate > SETTINGS > Exam
Board, left, kept after a restart; the welcome tour; a saved value that is no board; what only GCSE shows (FORMAT's two rows, Compound
Interest's line, the histogram's message, its icon on HOME, its Formulae) and that AQA and Edexcel show none of it; what GCSE has of Edexcel's
fixes. SIM_BOARD=2 is that.
Frames in gcseboard_frames (--update writes them, and gcseboard_pages.txt). Prints 'passed N of M'."""
import io, os, re, struct, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
from sciplay import LET, load, num
import sheetpage
from PIL import Image
SIM, UPDATE = HERE + '/../sim/build/sim', '--update' in sys.argv
AQA, EDX, GCSE = 0, 1, 2
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400] if not ok else ''))
def run(keys, board=None, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', **env)
    if board is not None: e['SIM_BOARD'] = str(board)
    p = subprocess.run([SIM] + (keys.split() if isinstance(keys, str) else keys), capture_output=True, timeout=120, env=e)
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), p.stderr.decode('latin-1'))
    frames = [[l.split(' ', 3)[3] for l in f.split('\n') if re.match('(TEXT|MATH) ', l) and len(l.split(' ', 3)) == 4] for f in re.split(r'(?:^|\n)KEY ', log)]
    return dict(log=p.stderr.decode('latin-1'), rc=p.returncode, img=p.stdout, frames=frames, t=[x for x in frames[-1] if x], all=' '.join(x for f in frames for x in f))
def j(r): return ' | '.join(r['t'])
def word(w):                    # (the search starts with ALPHA locked: digits need it off, then each letter its own ALPHA)
    out, lock = [], True
    for c in w.upper():
        if c.isdigit():
            if lock: out.append('ALPHA'); lock = False
        elif not lock: out.append('ALPHA')
        out.append('DOT' if c == ' ' else LET.get(c, c))
    return out

#--- 1. the setting, from HOME ------------------------------------------------------------------------------------
ROW = 'HOME 1 SETTINGS UP UP UP UP UP UP UP '            # Calculate > SETTINGS, its last rows
# My Subjects, whatever is ticked there: a subject's list opens on the board it has (CRITHOMEFIX), a figure picks a row, "Not taken" is the last row of one that is taken
def take(b): return 'OK %d ' % (b + 1)
DROP = 'OK 1 OK UP OK '
def choose(b): return 'EXE ' + (DROP + 'DOWN ' + DROP + 'UP UP ' + take(0) if b == GCSE else take(b) + 'DOWN ' + take(4) + 'UP UP ' + DROP) + 'BACK '
r = run(ROW + 'EXE')
check('it opens My Subjects, on A-level Maths', r['t'][:3] == ['My Subjects', 'A-level Maths', 'AQA'], j(r))
check('... whose list is AQA, Edexcel, OCR, OCR MEI, Not taken', run(ROW + 'EXE EXE')['t'][-5:] == ['AQA', 'Edexcel', 'OCR', 'OCR MEI', 'Not taken'])
_enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', _enum[_enum.index('SI_ANGLE'):_enum.index('SI_COUNT')])
AT = 12 + SI.index('SI_BOARD')
def shown(r): return next((r['t'][i + 1] for i, x in enumerate(r['t'][:-1]) if x == 'Exam Board'), None)
FM = 'Formulae: GCSE'
with tempfile.TemporaryDirectory() as st:
    cfg = os.path.join(st, 'CG100P.CFG')
    r = run(ROW + choose(GCSE) + 'HOME 1 SETTINGS UP UP UP UP UP UP UP', SIM_STORE=st)
    check('GCSE chosen, left, HOME, come back: GCSE', shown(r) == 'GCSE', j(r))
    b = open(cfg, 'rb').read()[:96]         # (V200STOP: a second part since, for the 81st value on)
    check('saved as 2', b[AT] == 2, b[:12].hex())
    r = run(ROW, SIM_STORE=st)
    check('a restart: still GCSE', shown(r) == 'GCSE', j(r))
    r = run('UP', SIM_STORE=st)
    check('... and GCSE Maths is on HOME', 'GCSE Maths' in r['t'], j(r))
    r = run(ROW + choose(AQA) + 'HOME 1 SETTINGS UP UP UP UP UP UP UP', SIM_STORE=st)
    check('back to AQA', shown(r) == 'AQA' and open(cfg, 'rb').read()[AT] == 0, j(r))
    def put(board, **more):
        v = bytearray(b)
        v[AT] = board
        for k, x in more.items(): v[12 + SI.index(k)] = x
        s = 0x5a
        for x in v[:92]: s = (s * 31 + x) & 0xffffffff
        open(cfg, 'wb').write(bytes(v[:92]) + struct.pack('<I', s))         # (as a file of before: without the values past the 80th)
    put(1)
    check('a file from before with Edexcel: Edexcel', shown(run(ROW, SIM_STORE=st)) == 'Edexcel')
    for bad in (3, 7, 255):
        put(bad, SI_LOWER=0)
        r = run(ROW, SIM_STORE=st)
        check('saved %d is no board: AQA' % bad, r['rc'] == 0 and shown(r) == 'AQA', j(r))
        r = run(ROW + 'DOWN DOWN DOWN DOWN DOWN DOWN', SIM_STORE=st)
        check('... and the other settings are kept', r['rc'] == 0 and open(cfg, 'rb').read()[12 + SI.index('SI_LOWER')] == 0, j(r))
for bad in (3, 9, 255): check('board %d in memory: as AQA' % bad, run('SQRT', bad)['img'] == run('SQRT', AQA)['img'])
for w in ('gcse', '8300', 'exam board'):
    r = run(['HOME', 'CATALOG'] + word(w), AQA)
    check('HOME search %s finds the page' % w.upper(), any(x.startswith(('My Subjects', 'Exam Board')) or x.endswith('My Subjects') for x in r['t']), j(r))
check('HOME search HIGHEST does not list the setting', not any('Exam Board' in x for x in run(['HOME', 'CATALOG'] + word('highest'), AQA)['t']))
# (1MA1 is one of its words too, but HOME's search still reads letters with digits as a sum: catalog.c's home_query)
check('+ off: GCSE saved changes nothing', all(run(k, GCSE, SIM_VANILLA='1')['img'] == run(k, AQA, SIM_VANILLA='1')['img'] for k in ('HOME', 'SQRT', 'HOME EXE 5 EXE SHIFT FORMAT')))

#--- 2. the welcome tour ------------------------------------------------------------------------------------------
Q = 'RIGHT RIGHT RIGHT RIGHT RIGHT DOWN'         # (V200UX: Next is lit first; DOWN goes round to A-level Maths)
r = run(Q, SIM_ONBOARD='1')
check('tour: What do you study? A-level Maths AQA is ticked, GCSE Maths is there', r['t'][:3] == ['What do you study?', 'A-level Maths', 'AQA'] and 'GCSE Maths' in r['t'], j(r))
r = run(Q + ' UP UP OK', SIM_ONBOARD='1')
check('tour, GCSE Maths: its two boards', r['t'][-3:] == ['GCSE Maths:', 'AQA', 'Edexcel'], j(r))
# (Next is the row under GCSE Maths; on a subject OK opens its boards)
for k, want in (('', 0), (' OK DOWN OK', 1), (' OK UP OK UP UP OK OK', 2), (' OK UP OK UP UP OK DOWN OK', 2), (' UP UP OK OK', 0)):
    with tempfile.TemporaryDirectory() as st:
        run(Q + k + ' RIGHT RIGHT BACK', SIM_ONBOARD='1', SIM_STORE=st)
        got = open(os.path.join(st, 'CG100P.CFG'), 'rb').read()[AT]
        check('tour:%s, Next: %d is kept' % (k, want), got == want, got)

#--- 3. only with GCSE -----------------------------------------------------------------------------------------------
CASIO = ['Sexagesimal', 'ENG Notation', 'Reverse ENG Notation']
FMT = 'HOME EXE 1 2 5 0 EXE SHIFT FORMAT'
def numbers(l): return ' '.join(' '.join(num(v)) + ' EXE' for v in l)
HIST = 'HOME DOWN EXE ' + numbers(['0', '1', '1.5', '2', '3']) + ' RIGHT ' + numbers(['90', '48', '22', '8', '12']) + \
       ' NEXTTAB EXE DOWN EXE DOWN EXE EXE UP DOWN DOWN DOWN DOWN DOWN EXE DOWN DOWN EXE DOWN EXE 2 EXE BACK NEXTTAB NEXTTAB'
def ask(vals): return 'HOME EXP DOWN OK DOWN RIGHT RIGHT RIGHT RIGHT DOWN ' + ' '.join('DOWN' if v is None else ' '.join(num(v)) + ' EXE' for v in vals) + ' PGUP OK TOOLS 4'        # (Financial > Compound Interest, Solve for FV, Show Working)
MONTHLY, YEARLY = ask(['48', '3', '-2000', '0', None, '12', '12']), ask(['4', '3', '-2000', '0', None, '1', '1'])
LINE, MSG = 'Interest once a year?', 'Unequal class widths?'
for n, b in (('AQA', AQA), ('Edexcel', EDX), ('GCSE', GCSE)):
    g = b == GCSE
    r = run(FMT, b)
    check('%s: FORMAT has Casio\'s five%s' % (n, ' and the two' if g else ''), all(x in run(FMT + ' UP' * (3 if g else 1), b)['all'] for x in CASIO), j(r))
    r = run(FMT + ' UP', b)
    check('%s: its last row' % n, ('Ordinary Number' in r['all'], 'Standard Form' in r['all']) == (g, g), j(r))
    r = run(MONTHLY, b)
    check('%s: Compound Interest, 12 a year: %s' % (n, 'asks' if g else 'no line'), any(LINE in x for x in r['t']) == g and any('12 times a year' in x for x in r['t']), j(r))
    check('%s: once a year: no line' % n, LINE not in run(YEARLY, b)['all'])
    check('%s: a histogram of unequal classes: %s' % (n, 'said' if g else 'nothing said'), (MSG in run(HIST, b)['all']) == g)
    r = run('UP', b)
    check('%s: GCSE Maths on HOME: %s' % (n, 'yes' if g else 'no'), ('GCSE Maths' in r['t']) == g, j(r))
    rows = [run('HOME SQRT' + ' DOWN' * k, b) for k in range(6)]
    check('%s: Database has no subject' % n, not any(s in x for r in rows for x in r['t'] for s in ('GCSE Maths', 'Chemistry', 'Biology', 'Physics', 'Computer')))
    check('%s: Database is 4 rows' % n, [x['img'] == rows[0]['img'] for x in rows[1:]] == [k == 4 for k in range(1, 6)])
OPENS = {'GCSE Maths': 'LEFT LEFT EXE', 'Chemistry': 'LEFT LEFT LEFT LEFT EXE', 'Biology': 'LEFT LEFT LEFT LEFT LEFT EXE', 'Physics': 'LEFT LEFT LEFT EXE'}       # (HOME's last cells but one; without GCSE Maths one less)
check('GCSE Maths opens', run(OPENS['GCSE Maths'], GCSE)['t'][0] == 'GCSE Maths')
for b in (AQA, EDX, GCSE):
    for w in ('Chemistry', 'Biology', 'Physics'): r = run('LEFT ' * (b == GCSE) + OPENS[w], b); check('board %d: %s opens from HOME' % (b, w), r['t'][0] == w, j(r))
for b, k, w in ((GCSE, 0, 'H'), (GCSE, 2, 'My files'), (GCSE, 3, FM), (AQA, 0, 'H'), (AQA, 2, 'My files'), (AQA, 3, 'Formulae'), (EDX, 2, 'My files'), (EDX, 3, 'Formulae: Edexcel')):
    r = run('HOME SQRT ' + 'DOWN ' * k + 'EXE', b)
    check('board %d: row %d opens %s' % (b, k + 1, w), w in r['all'].split('\n')[0] and (w in r['t'] or w == 'H'), j(r))
r = run('HOME SQRT DOWN DOWN DOWN EXE HOME SQRT', GCSE)
check('left with HOME, Database again: where it was', FM in r['t'], j(r))
r = run('HOME SQRT DOWN DOWN DOWN EXE ' + ROW + choose(AQA) + 'HOME SQRT', GCSE)
check('another board chosen since: no GCSE formulae', FM not in r['t'] and 'GCSE Maths' not in r['t'], j(r))

#--- 3b. HOME's search: GCSE Maths' forms with GCSE only, and the board changed back and forth ----------------------------
def sciences(keys, b=None, **e):                # the science rows of each list, as the search logs them
    g = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    g.update(SIM_APP='os', SIM_SEARCHLOG='1', **e)
    if b is not None: g['SIM_BOARD'] = str(b)
    p = subprocess.run([SIM] + (keys.split() if isinstance(keys, str) else keys), capture_output=True, timeout=120, env=g)
    return [l.split('|')[1:] for l in p.stderr.decode('latin-1').split('\n') if l.startswith('SCIENCE')]
S_ = ['HOME', 'CATALOG']
gc = lambda l: [x for x in l if 'GCSE Maths' in x]
WORDS = ('volume', 'sector', 'profit', 'midpoint', 'arc', 'histogram', 'box plot', 'compound interest', 'ratio', 'density', 'percentage', 'volum', 'histogrm', 'gcse maths', 'mean')
VOL = {}
for w in WORDS:
    l = {b: sciences(S_ + word(w), b) for b in (AQA, EDX, GCSE)}
    check('search %s: no GCSE form with AQA or Edexcel, GCSE Maths with GCSE' % w.upper(), not any(gc(x) for b in (AQA, EDX) for x in l[b]) and l[GCSE] and gc(l[GCSE][-1]), l[GCSE][-1:])
    check('search %s: GCSE Maths first' % w.upper(), l[GCSE] and gc(l[GCSE][-1])[:1] == l[GCSE][-1][:1], l[GCSE][-1:])
    if w == 'volume': VOL = {b: x[-1] for b, x in l.items()}
check('VOLUME has the same science rows with AQA and Edexcel, 15 or more', VOL[AQA] == VOL[EDX] and len(VOL[AQA]) > 14, VOL)
PIN = 'gcseboard_alevel.txt'                      # 'words: their science rows' with a build that has no GCSE Maths (what a word finds changed with Computer Science: recorded again, the same as main's then)
pin = dict(l.split(':', 1) for l in open(PIN, encoding='latin-1').read().split('\n') if l)
with ThreadPoolExecutor(4) as ex: now = {b: list(ex.map(lambda w: '|'.join((sciences(S_ + word(w), b) or [[]])[-1]), pin)) for b in (AQA, EDX)}
if UPDATE: open(PIN, 'w', encoding='latin-1').write(''.join('%s:%s\n' % x for x in zip(pin, now[AQA])))
for b in (AQA, EDX): check('board %d: %d searches list the science rows they did' % (b, len(pin)), len(pin) > 250 and now[b] == list(pin.values()), [w for w, x, y in zip(pin, pin.values(), now[b]) if x != y])
for b in (AQA, EDX, GCSE):
    q = run(S_ + word('question') + ['EXE'] + word('histogram'), b)
    check('board %d: Solve a Question lists no form of Database' % b, not any('GCSE Maths' in x for x in q['t']), j(q))
def board(b): return (ROW[5:] + choose(b) + 'HOME ').split()        # from HOME, back to HOME (HOME there opens Recent Apps)
r = sciences(board(GCSE) + ['CATALOG'] + word('volume') + ['HOME'] + board(AQA) + ['CATALOG'] + word('volume') + ['HOME'] + board(GCSE) + ['CATALOG'] + word('volume'))
full = [x for x in r if x in (VOL[AQA], VOL[GCSE])]
check('VOLUME, the board changed to GCSE, AQA, GCSE: each its own list', full[-1:] == [VOL[GCSE]] and VOL[AQA] in full and full.index(VOL[GCSE]) < full.index(VOL[AQA]), [len(x) for x in r])
# (from HOME's first cell; what a subject's icon is left of depends on GCSE Maths being there)
CHEM, MATHS = 'LEFT LEFT LEFT LEFT EXE EXE EXE', 'LEFT LEFT EXE EXE EXE DOWN'
plain = lambda r: [x for x in r['t'] if x[0] not in '[\xe6']                # (without the lit row's own words)
last = lambda r: list(dict.fromkeys(plain(r)))      # (a page is drawn again once what is typed has been tried out)
for n, at, b, other in (('a Chemistry form, by way of GCSE', CHEM, AQA, GCSE), ('a GCSE form, by way of AQA', MATHS, GCSE, AQA), ('a GCSE form, by way of Edexcel', MATHS, GCSE, EDX)):
    typed = run(board(b) + at.split() + ['7', 'EXE', 'UP'])
    empty = run(board(b) + at.split())
    again = run(board(b) + at.split() + ['7', 'EXE', 'HOME'] + board(other) + ['SQRT', 'EXE', 'HOME'] + board(b) + at.split()[:at.split().index('EXE') + 1])        # (its icon opens it where it was left)
    check('%s: the form and its value are still there' % n, last(again) == last(typed) != last(empty), (j(again), j(typed)))
r = run(board(GCSE) + MATHS.split() + ['HOME'] + board(AQA) + ['UP'])
check('a GCSE form left with HOME, then AQA: no GCSE Maths on HOME', 'Physics' in r['t'] and 'GCSE Maths' not in r['t'], j(r))
r = run(board(GCSE) + MATHS.split() + ['HOME'] + board(AQA) + ['HOME', 'EXE'])
check('... and by Recent Apps: no GCSE form', r['rc'] == 0 and not any('GCSE Maths' in x for x in r['t']), j(r))
r = run(CHEM + ' HOME ' + ROW[5:] + 'EXE EXE DOWN EXE BACK HOME LEFT LEFT LEFT LEFT EXE')
check('AQA to Edexcel: Chemistry still where it was left, as before GCSE', r['img'] == run(CHEM)['img'], j(r))
for w, n in (('kc', 'Kc'), ('histogram', 'Histogram')):  # a row picked in the search opens the form it names, with every board that lists it
    for b in (AQA, EDX, GCSE):
        l = sciences(S_ + word(w), b)
        if not l or not any(x.startswith(n + '  ') for x in l[-1]): check('board %d: no %s listed' % (b, n), n == 'Histogram' and b != GCSE, l[-1:]); continue
        i = next(i for i, x in enumerate(l[-1]) if x.startswith(n + '  '))
        r = run(S_ + word(w) + (['DOWN'] * i if n == 'Histogram' else ['UP'] * (len(l[-1]) - i)) + ['EXE'], b)      # (GCSE's own are on top)
        check('board %d: search %s, its row opens %s' % (b, w.upper(), n), n in r['t'], j(r))

#--- 3b2. HOME's search with GCSE: the forms over the other rows, and the board's word table (homesearch.c GCSE) -----------
def listed(w, b=GCSE): return [re.sub('  GCSE( Maths)?$', '', t) for t in run(['HOME', 'CATALOG'] + word(w), b)['t'] if 'Search' not in t]
src = open(HERE + '/../src/homesearch.c', encoding='latin-1').read()
named = dict(re.findall(r'\[(G_\w+)\] = "([^"]*)"', src))
forms = {f['name'] for (s, n), f in load().items() if s == 'GCSE Maths'}
check('every form that the word table names is there', named and set(named.values()) <= forms, set(named.values()) - forms)
lines = [(w.split(';')[0], [x.strip() for x in to.split(',')]) for w, to in re.findall(r'^    E\("([^"]*)", ([^)]*)\)', src[src.index('#define GCSE(E)'):src.index('/* one string')], re.M)]
check('the word table has its lines', len(lines) > 45, len(lines))
for w, to in lines:
    w = w.split('|')[0].lstrip('=')
    l, want = listed(w), [named.get(x, 'Speed-Time Graph' if x == 'G_STAGES' else 'Show That') for x in to if x != 'NONE']
    check('table: %s: its rows first' % w, all(any(t.startswith(x) for t in l[:len(want) + 1]) for x in want), (want, l))
for w, first in (('exam board', 'Exam Board'), ('statistics', 'Statistics'), ('equation', 'Equation'), ('iron', 'Iron (Fe'), ('speed of light', 'Speed of light'), ('power mode', 'Power Mode'),
                 ('graph table', 'Graph&Table'), ('standard deviation', 'Mean, SD'), ('sine cosine rule', 'Sine Rule'), ('osmosis', 'Osmosis'), ('histogram', 'Histogram'), ('percantage', 'Percentage of Amount')):
    check('GCSE: %s first for %s' % (first, w), any(t.startswith(first) for t in listed(w)[:1]), listed(w)[:4])
for w in ('packs', 'boxes', 'exactly', 'same number of each'): check('%s lists HCF and LCM' % w, any('HCF and LCM' in t for t in listed(w)), listed(w))
for w in ('polygon', 'circle', 'bowl', 'line and plane', 'edges', 'vectors'):       # Further rows under all the others
    l = [t.startswith('Further') for t in listed(w)]
    check('GCSE: %s: no Further row above another' % w, l == sorted(l), listed(w))
for w, first in (('heptagon', 'Regular Polygon'), ('nonagon', 'Regular Polygon'), ('two reflections', 'Describe the Move'), ('compound area', 'Joined Shapes'), ('prove congruent', 'Congruence Proof'), ('how many boxes', 'Prism, Cuboid'), ('shaded area', 'Joined Shapes'), ('trapezium and triangle', 'Joined Shapes'), ('perimeter of l shape', 'Joined Shapes'), ('lshape', 'Joined Shapes'),
                 ('area of each face', 'Prism, Cuboid'), ('tanks', 'Cylinder'), ('how many tanks', 'Cylinder'), ('litres', 'Cylinder'), ('diagonal of a face', '3-D: Line and Base'), ('shape a to shape c', 'Describe the Move'), ('area of plan', 'Plans, Elevations'), ('speed time', 'Speed-Time Graph')):
    check('GCSE: %s first for %s' % (first, w), any(t.startswith(first) for t in listed(w)[:1]), listed(w)[:4])
from sciplay import play
for f, v, want, no in (('Congruence Proof', [('Triangles', 'ACE,DBE')], 'ACE,DBE', 'acE'), ('Circle Theorem Angle', [('You', 'Cyclic, s'), ('Letters', 'ABDEC')], 'ABDEC', 'abdEc'), ('Move a Graph', [], 'y=x\xe5\xc2', '\x04')):
    k = list(play(f, v, None, subject='GCSE Maths', run=False))
    r = run((k if k[0] == 'HOME' else ['HOME'] + k) + ['UP'], GCSE, SIM_LOWER='1')
    check('%s: as printed, with Lowercase Letters on' % f, want in j(r).replace(' ', '') and no not in j(r), j(r))
p = subprocess.run([sys.executable, HERE + '/gcsesearch.py'], capture_output=True, text=True).stdout
three = [int(x) for x in re.findall(r'in three (\d+)', p)]
check('the words of gcsesearch_words.txt: no fewer in the first three than when the table was made', len(three) == 3 and all(a >= b for a, b in zip(three, (516, 89, 74))), p)
#--- 3c. words and rows only GCSE wants in tools for everybody (gcse_on.h) ------------------------------------------------
LESS = ['SHIFT', 'CATALOG'] + word('less') + ['DOWN', 'EXE']
def search(w, *k): return ['HOME', 'CATALOG'] + word(w) + [x for y in k for x in (y.split() if isinstance(y, str) else y)]
# UP or DOWN out of a number, then EXE in an expression field: the cursor goes on by one, not where the last key went
at_n = search('iteration', 'EXE DOWN DOWN DOWN DOWN DOWN 2')
check('UP out of a number, an expression and EXE: on by one', '| 5 | Values after it | Until they settle' in j(run(at_n + 'UP 5 EXE DEL'.split(), GCSE)))       # (on the number again: DEL empties it)
check('the same with DOWN and round to the top', run(at_n + 'DOWN DOWN 5 EXE'.split(), GCSE)['img'] == run(at_n + 'EXE DOWN 5 EXE'.split(), GCSE)['img'])
r = run(search('compare two groups', 'EXE'), GCSE)
check('Compare two groups: no SD with GCSE', 'IQR or range' in j(r) and 'SD' not in j(r), j(r))
TWO = lambda b: search(*(('solve exact', 'DOWN DOWN DOWN DOWN') if b == GCSE else ('inequality', 'DOWN')), 'EXE XTT SQUARE', LESS, '4 9 COMMA XTT', LESS, '2 EXE')
VEC = lambda b: search('transf', 'DOWN DOWN DOWN' if b == GCSE else '', 'EXE XTT SQUARE COMMA XTT SQUARE PLUS 3 EXE TOOLS EXE')
COMP = search('graph', 'EXE XTT SQUARE PLUS 5 EXE SQRT XTT RIGHT EXE UP UP TOOLS UP EXE NEXTTAB')
REC = search('recursion', 'EXE')
SUB0, SUB1 = 'u\xe5\xcd', 'u\xe5\xce'
for n, b in (('AQA', AQA), ('Edexcel', EDX), ('GCSE', GCSE)):
    g = b == GCSE
    r = run(TWO(b), b)
    check('%s: solve( with two inequalities names %s' % (n, 'the form' if g else 'no form'), ('Both: GCSE Maths > Inequality' in j(r), 'keep where both are true' in j(r)) == (g, not g), j(r))
    r = run(VEC(b), b)
    check('%s: a translation as a column: %s' % (n, 'said' if g else 'not said'), 'by the vector' in j(r) and ('Write it as a column' in j(r)) == g, j(r))
    r = run(COMP, b)
    check('%s: Composite says what to do for fg(x): %s' % (n, g), 'gf(x) = g(f(x))' in j(r) and ('swap the two' in j(r)) == g, j(r))
    r = run(REC, b)
    check('%s: Recursion starts at %s' % (n, 'u1' if g else 'u0'), (SUB1 in r['t'], SUB0 in r['t']) == (g, not g), [ascii(x) for x in r['t']])
A0, G0 = run(REC, AQA), run(REC, GCSE)
OPEN = REC[1:]
r = run(board(GCSE) + OPEN + ['HOME'] + board(AQA) + OPEN)
check('Recursion opened with GCSE, then AQA: u0 again', r['img'] == A0['img'], [ascii(x) for x in r['t']])
r = run(OPEN + ['HOME'] + board(GCSE) + OPEN)
check('opened with AQA, then GCSE: u1', r['img'] == G0['img'], [ascii(x) for x in r['t']])
r = run(OPEN + ['EXE', '5', 'EXE', 'HOME'] + board(GCSE) + OPEN)
check('a sequence typed with AQA keeps its u0', SUB0 in r['t'], [ascii(x) for x in r['t']])
with tempfile.TemporaryDirectory() as st:
    run(board(GCSE) + OPEN + ['HOME'], SIM_STORE=st)
    r = run(board(AQA) + OPEN, SIM_STORE=st)
    check('... and after a restart with AQA: u0', SUB0 in r['t'] and SUB1 not in r['t'], [ascii(x) for x in r['t']])

#--- 4. its Formulae -----------------------------------------------------------------------------------------------------
F = 'HOME SQRT DOWN DOWN DOWN EXE'
r = run(F, GCSE)
check('Formulae: the sheet, Must Know, Exact Values', r['t'] == [FM, '[CATALOG]: Search', 'Formulae Sheet', 'Must Know', 'Exact Values'], j(r))
def pieces(k, b=GCSE):          # (V210SHEETS: the notes page draws them) every line of words and every formula, in order, each once
    return sheetpage.walked(run(k + ' DOWN' * 200, b, SIM_COST='1')['log'].split('\n'), 200)[1]
sheet, know = pieces(F + ' EXE'), pieces(F + ' DOWN EXE')
check('the sheet is the one AQA and Edexcel list as GCSE: Formulae', sheet[1:] == pieces('HOME SQRT DOWN DOWN DOWN EXE DOWN DOWN EXE', AQA)[1:])
PAGE = 'gcseboard_pages.txt'
text = '\n'.join(sheet + know) + '\n'
if UPDATE: open(PAGE, 'w', encoding='utf-8').write(text)
check('both pages as pinned (%s)' % PAGE, os.path.exists(PAGE) and open(PAGE, encoding='utf-8').read() == text)
S, K = ' '.join(sheet), ' '.join(know)
for n, w in (('the sheet (AQA insert 2027, Pearson Exam Aid 2026)', ['Area of a trapezium=(1)÷(2)(a+b)h', 'Volume of a prism', 'Circumference of a circle=2πr=πd', 'Area of a circle=πr²', 'Quadratic formula',
                         'x=(-b±√(b²-4ac))÷(2a)', 'sin(A)=(a)÷(c)', 'sine rule', 'cosine rule', 'Area of triangle=(1)÷(2)absin(C)',
                         'Total accrued=P(1+(r)÷(100))^(n)', 'P(A or B)=P(A)+P(B)-P(A and B)', 'P(A and B)=P(A given B)P(B)']),): check(n, all(x in S for x in w), [x for x in w if x not in S])
w = ['Arc length', 'Area of a sector', 'Exterior angles', 'Speed', 'Density', 'Pressure', 'Percentage change', 'Inverse proportion', 'Perpendicular lines', 'Circle, centre (0, 0)', 'nth term=dn+(first term-d)', 'frequency density=(frequency)÷(class width)',
     'Interquartile range', 'Given in the question', 'Sphere', 'v=u+at']
check('Must Know', all(x in K for x in w), [x for x in w if x not in K])
bad = [x for x in ('dy/dx', 'radian', 'Sum', 'A-level', 'AQA', 'Edexcel') if x in S + K + run(F + ' UP EXE TOOLS', GCSE)['all']]
check('no A-level words there', not bad, bad)
check('Exact Values in degrees with Calculate in radians', '30\x9c' in run(F + ' UP EXE', GCSE, SIM_RAD='1')['t'], run(F + ' UP EXE', GCSE, SIM_RAD='1')['t'])
for w, want in (('must know', 'Must Know'), ('gcse formulae', 'Formulae Sheet')):
    r = run(['HOME', 'CATALOG'] + word(w) + ['EXE'], GCSE)
    check('HOME search %s opens %s' % (w.upper(), want), want in r['t'], j(r))
h = run('HOME EXE SHIFT TOOLS OK' + ' PGDOWN PGDOWN PGDOWN RIGHT' * 13, GCSE, SIM_HELP='1')['all']
check('Help says what GCSE has', 'the sheet you get in the GCSE exam' in h and 'formulae booklet' not in h)

#--- 5. right with Edexcel and GCSE ----------------------------------------------------------------------------------
IT = '2 DOWN DOWN DOWN DOWN DOWN DOWN EXE 3 3 MINUS 3 FRAC 2 RIGHT SHIFT EXP XTT RPAR EXE EXE DOWN EXE 4 EXE EXE EXE' + ' DOWN' * 14
a, e, g = (run(IT, b)['all'] for b in (AQA, EDX, GCSE))
check('iteration: GCSE is told it has not settled, as Edexcel', 'Not settled yet' in e and 'Not settled yet' in g and 'Not settled yet' not in a)
check('iteration: no g\'(x) with GCSE', "g'" in a and "g'" in e and "g'" not in g)
CD = ['HOME', '1', 'SHIFT', 'CATALOG'] + word('binomialcd') + ['EXE'] + '3 COMMA 8 COMMA 2 0 COMMA 0 DOT 4'.split()
OPT = ['HOME', 'CATALOG'] + word('question') + ['EXE'] + word('optimisation') + 'EXE DOWN 5 EXE DOWN DOWN EXE TOOLS EXE'.split()
IND = ['HOME', 'CATALOG'] + word('question') + ['EXE'] + word('conditional') + 'EXE EXE 0 DOT 5 EXE DOWN DOWN DOWN DOWN OK DOWN EXE'.split()
for n, b in (('AQA', AQA), ('Edexcel', EDX), ('GCSE', GCSE)):
    f = b != AQA
    r = run(CD, b)
    check('%s: BinomialCD(3,8,20,0.4: %s' % (n, 'one more is right, the comma stepped over' if f else 'as it was'), ('One more is right' in j(r), any(x.endswith('0.4)') for x in r['t'])) == (f, f), j(r))
    r = run(OPT, b)
    # (V210FORMLOOK: a question's Working names what was typed as the form does, with AQA too)
    check('%s: the Working starts with Radius=' % n, ('Radius =5' in j(r), 'Given =5' in j(r)) == (True, False), j(r))
    r = run(IND + ['DOWN'] * (7 if b == EDX else 3) + ['EXE'], b)      # (two rows under Independent, and Edexcel's four more)
    check('%s: Independent and one probability: the message' % n, 'Still needed: probability of A P(A)' in r['t'], j(r))     # (V210FORMALL: with every board, as the row it is called)
    p = subprocess.run([SIM, '--cas', 'factor(sin(X/2)^2)'], capture_output=True, env=dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}, SIM_CASTEXT='1', SIM_BOARD=str(b)))
    check('%s: the square of sin(x/2) %s' % (n, 'in brackets' if f else 'as it was'), (p.stderr.split(b'\n')[0][:1] == b'(') == f, ascii(p.stderr[:60]))
#--- 6. the frames -------------------------------------------------------------------------------------------------------
FR = 'gcseboard_frames'
SHOTS = [('list', ROW + 'EXE', {}), ('tour', Q, dict(SIM_ONBOARD='1')), ('home', 'LEFT LEFT', {}), ('formulae', F, {}), ('must_know', F + ' DOWN EXE', {}), ('format', FMT + ' UP', {})]
SHOTS = [(n + s, k, dict(e, **x)) for n, k, e in SHOTS for s, x in (('', {}), ('_oled', dict(SIM_THEME='oled')))]
if UPDATE: os.makedirs(FR, exist_ok=True)
with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda s: run(s[1], GCSE, **s[2])['img'], SHOTS))
for (n, k, e), p in zip(SHOTS, got):
    im, path = Image.open(io.BytesIO(p)).convert('RGB'), '%s/%s.png' % (FR, n)
    if UPDATE: im.save(path)
    check('frame ' + n, os.path.exists(path) and Image.open(path).convert('RGB').tobytes() == im.tobytes())
print('passed %d of %d' % (passed, total))
