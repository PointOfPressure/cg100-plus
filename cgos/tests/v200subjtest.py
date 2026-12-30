#!/usr/bin/env python3
"""V200SUBJ: My Subjects (src/subject.c; docs/reports/REPORT-v200subj.md), played from HOME.

  1. settings files of every version: what somebody saw before, they see after
  2. the page: ticked, its board, "Not taken", kept after a restart; an older CG100+ still finds its board
  3. boards are only offered where something follows them
  4. HOME: nobody's, each alone, three, all; the icon opens that subject; with the + off Casio's HOME, pixel for pixel
  5. search: a profile's own rows first, its subject by its name, the others under "Other subjects", never "No Match"
  6. every place that asks for a board asks for the board of its subject
  7. a part that isn't there: no icon, "Not installed", which file
  8. CGSUBJ.TXT, the installer's answers (docs/PARTS-FORMAT.md); asked once, there or here (V200ONEASK)
  9. the tour asks: skipped, answered, only that page for whoever saw the tour before
 10. a letter typed in HOME's search costs what it did
 11. subjects that have notes and no tools (GCSE Biology, Chemistry, Physics; V210GCSESCI): nowhere without their file, off until picked, a list
     that scrolls, no icon of their own, found by name
    python3 tests/v200subjtest.py [-v]"""
import scratch
import os, re, struct, subprocess, sys, tempfile
import onbcfg
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = HERE + '/../sim/build/sim'
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600] if not ok else ''))
def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', **env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=200, env=e)
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), p.stderr.decode('latin-1'))
    fr = [[l.split(' ', 3)[3] for l in f.split('\n') if re.match('(TEXT|MATH) ', l) and len(l.split(' ', 3)) == 4] for f in re.split(r'(?:^|\n)KEY ', log)]
    if p.returncode: print('sim ended with', p.returncode, keys, env)
    return dict(rc=p.returncode, img=p.stdout, t=[x for x in fr[-1] if x], all=[x for f in fr for x in f if x])
word = lambda w: ' '.join(LET[c] for c in w.upper())
find = lambda w, **env: run('CATALOG ' + word(w), **env)
PAGE = 'CATALOG ' + word('subjects') + ' OK '
NAMES = ['A-level Maths', 'Further Maths', 'Biology', 'Chemistry', 'Physics', 'Computer Science', 'GCSE Maths']
KEYS = ['maths', 'further', 'biology', 'chemistry', 'physics', 'computing', 'gcse']
NOTED = ['GCSE Biology', 'GCSE Chemistry', 'GCSE Physics']         # notes and no tools (part 11)
NKEYS = ['gcsebio', 'gcsechem', 'gcsephys']
CELLS = ['Biology', 'Chemistry', 'Physics', 'Comp Science', 'GCSE Maths']
SHOWN = {'aqa': 'AQA', 'edexcel': 'Edexcel', 'ocr': 'OCR', 'mei': 'OCR MEI', 'all': 'All boards'}
def boards(r):
    """the page's text: {subject: what stands right of it}"""
    at = [(r['t'].index(n), n) for n in NAMES + NOTED if n in r['t']]
    return {n: r['t'][i + 1] if r['t'][i + 1] in list(SHOWN.values()) + ['Made for AQA', 'Not installed'] else '' for i, n in at}
# (Biology, Chemistry and Physics are one icon, Science, with a list of those that are taken; all three while none is, so the icon is always there)
def icons(names):
    sci = [x for x in names if x in CELLS[:3]]
    return ['Science'] + [x for x in names if x not in sci]
def cells(r): return [x for x in r['t'] if x in CELLS + ['Science']]
MADE = 'Made for AQA'
def want(maths='', further='', gcse=''): return dict(zip(NAMES, [maths, further, MADE, MADE, MADE, MADE, gcse]))

enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', enum[enum.index('SI_ANGLE'):enum.index('SI_COUNT')])
SUBJ, BOARD, WELCOME = SI.index('SI_SUBJ'), SI.index('SI_BOARD'), SI.index('SI_WELCOME')
def total_of(b):
    s = 0x5a
    for x in b: s = (s * 31 + x) & 0xffffffff
    return struct.pack('<I', s)

pool = ThreadPoolExecutor(8)

#--- 1. settings of every version ------------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as st:
    run(PAGE + 'DOWN DOWN DOWN DOWN OK BACK', SIM_STORE=st, SIM_SUBJ='maths')         # (something is written)
    now = open(st + '/CG100P.CFG', 'rb').read()
check('the file has its second part', len(now) == 128 and now[123] > SUBJ - 80, (len(now), now[96:].hex()))
def cfg(board, count=80, more=None, subj=None):
    """a CG100P.CFG: count values, a second part with more of them (None: none), the list's own (None: as an older CG100+: not there)"""
    v = bytearray(now[:92])
    v[5] = count
    if board is not None and count > BOARD: v[12 + BOARD] = board
    for i in range(count, 80): v[12 + i] = 0
    out = bytes(v) + total_of(v)
    if more is None: return out
    w = bytearray(now[96:124])
    w[27] = more
    for i in range(27): w[i] = w[i] if i < more else 0
    if subj is not None:
        for i, x in enumerate(subj): w[SUBJ - 80 + i] = x
    return out + bytes(w) + total_of(w)
def with_file(data, keys, **env):
    with tempfile.TemporaryDirectory() as d:
        if data is not None: open(d + '/CG100P.CFG', 'wb').write(data)
        return run(keys, SIM_STORE=d, **env)
OLD = SUBJ - 80                                                             # (a second part that ends before the list)
SCI = ['Biology', 'Chemistry', 'Physics', 'Comp Science']
FILES = [
    ('CG100+ 0.x: the file of 12 bytes', struct.pack('<I8B', 0x43473132, 0, 0, 0, 0, 0, 0, 0, 0), want('AQA'), []),
    ('1.0.x: no exam board yet', cfg(None, count=BOARD), want('AQA'), []),
    ('1.0.x: fewer values still', cfg(None, count=40), want('AQA'), []),
    ('a test build: AQA', cfg(0, count=BOARD + 1), want('AQA', 'All boards'), SCI),
    ('a test build: Edexcel', cfg(1, count=BOARD + 1), want('Edexcel', 'All boards'), SCI),
    ('a test build: GCSE', cfg(2, count=BOARD + 1), want('', '', 'AQA'), SCI + ['GCSE Maths']),
    ('80 values, no second part: Edexcel', cfg(1), want('Edexcel', 'All boards'), SCI),
    ('a second part from before the list: AQA', cfg(0, more=OLD), want('AQA', 'All boards'), SCI),
    ('... Edexcel', cfg(1, more=OLD), want('Edexcel', 'All boards'), SCI),
    ('... GCSE', cfg(2, more=OLD), want('', '', 'AQA'), SCI + ['GCSE Maths']),
    ('... with only one value', cfg(1, more=1), want('Edexcel', 'All boards'), SCI),
    ('the list: Further OCR, Physics', cfg(0, more=SUBJ - 80 + 7, subj=[1, 4, 1, 1, 2, 1, 1]), want('', 'OCR'), ['Physics']),
    ('the list: nothing', cfg(0, more=SUBJ - 80 + 7, subj=[1] * 7), want(), []),
    ('the list: OCR, OCR MEI', cfg(0, more=SUBJ - 80 + 7, subj=[4, 5, 1, 1, 1, 1, 1]), want('OCR', 'OCR MEI'), []),
    ('the list with boards nobody has', cfg(0, more=SUBJ - 80 + 7, subj=[6, 6, 5, 2, 2, 2, 6]), want('AQA', 'All boards', 'AQA'), SCI + ['GCSE Maths']),
]
for (name, data, page, home), a, b in zip(FILES, pool.map(lambda f: with_file(f[1], PAGE), FILES), pool.map(lambda f: with_file(f[1], 'HOME UP'), FILES)):
    check(name + ': the page', boards(a) == page, (boards(a), page))
    check(name + ': HOME', cells(b) == icons(home), (b['t'], home))
damaged = bytearray(cfg(1, more=OLD)); damaged[20] ^= 1
check('a damaged file: as new', boards(with_file(bytes(damaged), PAGE)) == want('AQA'))
torn = bytearray(cfg(1, more=OLD)); torn[100] ^= 1
check('a damaged second part: by the board', boards(with_file(bytes(torn), PAGE)) == want('Edexcel', 'All boards'))

#--- 2. the page, kept ----------------------------------------------------------------------------------------------
ASK = 'What do you study?'
ASKED = onbcfg.settings().index('SI_SUBJASKED') - 80
def asked(d): return open(d + '/CG100P.CFG', 'rb').read()[96 + ASKED]
def saved(d):
    b = open(d + '/CG100P.CFG', 'rb').read()
    return list(b[96 + SUBJ - 80:96 + SUBJ - 80 + 7]), b[12 + BOARD]
with tempfile.TemporaryDirectory() as d:
    r = run(PAGE, SIM_STORE=d, SIM_SUBJ='fresh')
    check('new: A-level Maths, AQA', boards(r) == want('AQA'), r['t'])
    r = run(PAGE + 'OK DOWN OK DOWN OK DOWN DOWN OK', SIM_SUBJ='fresh')
    check('Edexcel chosen, Further asks for its board', boards(r) == want('Edexcel', 'OCR'), r['t'])
    run(PAGE + 'OK DOWN OK BACK', SIM_STORE=d, SIM_SUBJ='fresh')
    check('saved: Edexcel', saved(d) == ([3, 1, 1, 1, 1, 1, 1], 1), saved(d))
    check('... a restart later', boards(run(PAGE, SIM_STORE=d)) == want('Edexcel'))
    run(PAGE + 'OK DOWN DOWN DOWN OK BACK', SIM_STORE=d)      # (the list opens on Edexcel)
    check('"Not taken" is under its boards', saved(d)[0][0] == 1, saved(d))
    r = run(PAGE + 'DOWN DOWN DOWN DOWN OK BACK BACK HOME HOME UP', SIM_STORE=d)
    check('Physics ticked: on HOME at once', cells(r) == icons(['Physics']), r['t'])
    check('... saved', saved(d)[0] == [1, 1, 1, 1, 2, 1, 1], saved(d))
    r = run(PAGE + 'UP OK DOWN OK BACK BACK HOME HOME UP', SIM_STORE=d)
    check('GCSE Edexcel beside it', cells(r) == icons(['Physics', 'GCSE Maths']) and saved(d) == ([1, 1, 1, 1, 2, 1, 3], 2), (r['t'], saved(d)))
    run(PAGE + 'DOWN DOWN DOWN DOWN OK BACK', SIM_STORE=d)
    check('unticked again', saved(d)[0] == [1, 1, 1, 1, 1, 1, 3], saved(d))
for k in ('BACK', 'LEFT', 'AC'): check(k + ' leaves it', 'My Subjects  System > CG100+' in run(PAGE + k)['t'], k)
r = run(PAGE + 'HOME')                   # (HOME's own page: the cells that are ours have names drawn as text)
check('HOME leaves it', r['t'] == run('HOME')['t'] and 'My Subjects' not in r['t'], r['t'])
r = run('HOME 1 SETTINGS ' + 'UP ' * 7 + 'OK')
check("Calculate's Settings, Exam Board opens it", r['t'][0] == 'My Subjects' and boards(r)['A-level Maths'] == 'AQA', r['t'])
check('... and BACK is Settings again', 'Exam Board' in run('HOME 1 SETTINGS ' + 'UP ' * 7 + 'OK BACK')['t'])

#--- 3. boards --------------------------------------------------------------------------------------------------------
src = open('../src/subject.c').read()
for i, (n, w) in enumerate(zip(NAMES, [['AQA', 'Edexcel', 'OCR', 'OCR MEI'], ['AQA', 'Edexcel', 'OCR', 'OCR MEI', 'All boards'], None, None, None, None, ['AQA', 'Edexcel']])):
    r = run(PAGE + 'DOWN ' * i + 'OK', SIM_SUBJ='none')
    pop = [x for x in r['t'][r['t'].index(n + ':') + 1:]] if n + ':' in r['t'] else None
    check(n + ': the boards it offers', pop == w, (r['t'], w))
    r = run(PAGE + 'DOWN ' * i + 'OK', SIM_SUBJ=KEYS[i])
    pop = [x for x in r['t'][r['t'].index(n + ':') + 1:]] if n + ':' in r['t'] else None
    if w and len(w) > 4:                    # (five rows are on the screen, the sixth is above the first)
        pop = (pop or []) + run(PAGE + 'DOWN ' * i + 'OK UP', SIM_SUBJ=KEYS[i])['t'][-1:]
    check(n + ': ... when it is taken', pop == (w and w + ['Not taken']), (r['t'], pop, w))

#--- 4. HOME --------------------------------------------------------------------------------------------------------
ALL = 'maths,further=all,biology,chemistry,physics,computing,gcse'
check('all: the list\'s order', cells(run('HOME UP', SIM_SUBJ=ALL)) == icons(CELLS))
check('none: Science alone', cells(run('HOME UP', SIM_SUBJ='none')) == icons([]))
r = run('HOME ALPHA 9', SIM_SUBJ='none')
check('... with all three', r['t'][-3:] == CELLS[:3], r['t'])
check('three', cells(run('HOME UP', SIM_SUBJ='maths,physics,biology,gcse')) == icons(['Biology', 'Physics', 'GCSE Maths']))
for s in ('biology', 'chemistry,physics', 'physics,biology,gcse', 'biology,chemistry,physics'):
    r = run('HOME ALPHA 9', SIM_SUBJ=s)
    t = r['t'][len(r['t']) - r['t'][::-1].index('Science'):] if 'Science' in r['t'] else []
    check('Science with %s: those only' % s, t == [c for c in CELLS[:3] if c.lower() in s], r['t'])
FIRST = {'biology': 'Biology', 'chemistry': 'Chemistry', 'physics': 'Physics', 'computing': 'Computer Science', 'gcse': 'GCSE Maths'}
for k, c in zip(KEYS[2:], CELLS):
    r = run('HOME UP', SIM_SUBJ=k)
    check(c + ' alone', cells(r) == icons([c]), r['t'])
    # (the row of Link and the like: the subject is the first of Casio's next cells)
    r = run('CATALOG ' + word(FIRST[k]) + ' OK', SIM_SUBJ=k)
    check(c + ': opened by its name', FIRST[k] in r['t'][0], r['t'])
    b = run('CATALOG ' + word(FIRST[k]) + ' OK BACK', SIM_SUBJ=k)
    check(c + ': BACK is the search again', any(x.startswith('Search: ') for x in b['t']), b['t'])
for k in ('maths', 'further'): check(k + ' alone: no icon of its own (it is Solve a Question)', cells(run('HOME UP', SIM_SUBJ=k)) == icons([]))
base = [run(k, SIM_VANILLA='1', SIM_SUBJ='none')['img'] for k in ('HOME', 'HOME UP', 'HOME DOWN DOWN DOWN DOWN')]
for s in (ALL, 'maths', 'physics,gcse=edexcel'):
    got = [run(k, SIM_VANILLA='1', SIM_SUBJ=s)['img'] for k in ('HOME', 'HOME UP', 'HOME DOWN DOWN DOWN DOWN')]
    check('+ off: the same HOME with ' + s, got == base)

#--- 5. search --------------------------------------------------------------------------------------------------------
def rows(r): return [x for x in r['t'] if not x.startswith('Search:')]
check('half-life with Physics: Physics only', all('Physics' in x or 'Solve' in x or 'Other' in x or 'Constant' in x for x in rows(find('half life', SIM_SUBJ='physics'))[:2]), find('half life', SIM_SUBJ='physics')['t'])
two = rows(find('magnification', SIM_SUBJ='biology,physics'))
check('magnification with Biology and Physics: each says whose it is', any('Biology' in x for x in two) and any('Physics' in x for x in two), two)
r = find('half life', SIM_SUBJ='maths')
check('half-life with neither: the others are one row, last', not any('Biology' in x or 'Physics' in x for x in rows(r)[:-1]), r['t'])
for k, n in zip(KEYS, NAMES):
    r = find(n if k != 'maths' else 'maths', SIM_SUBJ=k)
    check(n + ' taken: by its name, first', rows(r) and rows(r)[0].startswith(n + '  '), r['t'])
    if k in ('maths', 'gcse'): continue
    if n in CELLS[:3]:
        r = find(n, SIM_SUBJ='maths')
        check(n + ', no science taken: its name opens it from HOME', rows(r)[0] == n + '  HOME', r['t'])
    mine = 'maths' + ',physics' * (k in ('biology', 'chemistry')) + ',biology' * (k == 'physics')       # (another science, then this one isn't on HOME)
    r = find(n, SIM_SUBJ=mine)
    check(n + ' not taken: its name leads to My Subjects', rows(r)[0] == n + '  My Subjects', r['t'])
    r = run('CATALOG ' + word(n) + ' OK', SIM_SUBJ=mine)
    check('... on its row', r['t'][0] == 'My Subjects' and boards(r)['A-level Maths'] == 'AQA', r['t'])
# nothing CG100+ has is ever "No Match", whatever somebody takes
WORDS = ['titration', 'photosynthesis', 'half life', 'moles', 'chi squared', 'lens', 'floating point', 'turing', 'eigenvalue', 'complex', 'projectile', 'tangent', 'pythagoras', 'compound interest',
         'magnification', 'projectile', 'integral', 'rate', 'spanning tree', 'poisson']
PROF = ['none', 'maths', 'biology', 'physics', 'gcse', 'maths=edexcel,chemistry', 'further=mei', ALL]
jobs = [(w, p) for w in WORDS for p in PROF]
for (w, p), r in zip(jobs, pool.map(lambda j: find(j[0], SIM_SUBJ=j[1]), jobs)):
    check('"%s" with %s: found' % (w, p), len(rows(r)) and not any('No Match' in x for x in r['t']), r['t'])
for w, p in (('titration', 'maths'), ('turing', 'biology'), ('eigenvalue', 'maths'), ('lens', 'none')):
    r = run('CATALOG ' + word(w) + ' UP OK', SIM_SUBJ=p)
    check('"%s" with %s: Other subjects opens them' % (w, p), len(r['t']) > 1 and not any('No Match' in x or x.startswith('Other subjects') for x in r['t']), r['t'])

#--- 6. the board of its subject ------------------------------------------------------------------------------------
opens = lambda w, s, more='': run('CATALOG ' + word(w) + ' OK ' + more, SIM_SUBJ=s)
mix = 'maths=edexcel,further=aqa,gcse=aqa'
r = find('normal approximation', SIM_SUBJ=mix)
check("Edexcel's own type with A-level Maths Edexcel", any('Normal Approximation' in x for x in rows(r)), r['t'])
r = find('normal approximation', SIM_SUBJ='maths=aqa,further=edexcel,gcse=edexcel')
check('... not because Further or GCSE Maths is Edexcel', not any(x.startswith('Normal Approximation') for x in rows(r)), r['t'])
ed, aq = find('discrete random variable', SIM_SUBJ='maths=edexcel'), find('discrete random variable', SIM_SUBJ='maths=aqa')
check("E(X) with letters is in Edexcel's A-level", any('Discrete X' in x for x in rows(ed)[:-1]) or any('Discrete X' in x for x in rows(ed)), ed['t'])
check("... with AQA it is Further Maths'", not any('Discrete X' in x for x in rows(aq)), aq['t'])
fr = lambda b: [x for x in rows(find('taylor', SIM_SUBJ='maths,further=' + b)) if 'Taylor' in x]
check("Taylor series: Edexcel's Further Maths", any('Taylor' in x for x in fr('edexcel')) and any('Taylor' in x for x in fr('all')), fr('edexcel'))
def others(s):                          # (Question's own search: "Other subjects (n)" is its last row)
    r = run('CATALOG ' + word('question') + ' OK ' + word('series') + ' UP', SIM_SUBJ=s)
    return sum(int(x) for x in re.findall(r'Other subjects \((\d+)\)', ' '.join(r['t'])))
n = {b: others('maths,further=' + b) for b in SHOWN}
check("... to AQA, OCR and MEI it is another board's", n['aqa'] > n['edexcel'] and n['ocr'] > n['edexcel'] and n['mei'] > n['edexcel'] and n['all'] == 0, n)

#--- 7. a part that is missing --------------------------------------------------------------------------------------
HOW = 'Add it with the installer: Your subjects'
PART = {'further': 'furth', 'biology': 'bio', 'chemistry': 'chem', 'physics': 'phys', 'computing': 'cs', 'gcse': 'gcse'}
FILE = {'further': '.CGFURTH.CGP', 'biology': '.CGBIO.CGP', 'chemistry': '.CGCHEM.CGP', 'physics': '.CGPHYS.CGP', 'computing': '.CGCS.CGP', 'gcse': '.CGGCSE.CGP'}
for k, part in PART.items():
    i = KEYS.index(k)
    r = run(PAGE, SIM_NOPART=part, SIM_SUBJ=ALL)
    check(FILE[k] + ' missing: the page says so', boards(r)[NAMES[i]] == 'Not installed', r['t'])
    r = run('HOME UP', SIM_NOPART=part, SIM_SUBJ=ALL)
    check('... no icon, the others stay', cells(r) == icons([c for c in CELLS if not (i > 1 and c == CELLS[i - 2])]), r['t'])
    r = run(PAGE + 'DOWN ' * i + 'OK', SIM_NOPART=part, SIM_SUBJ='none')
    check('... ticked: which file, and how it gets there', 'Your subjects (%s)' % FILE[k] in r['t'] and 'Add it with the installer:' in r['t'], r['t'])
    r = run(PAGE + 'DOWN ' * i + 'OK BACK', SIM_NOPART=part, SIM_SUBJ='none')
    check('... and it is ticked', r['t'][0] == 'My Subjects', r['t'])
    check('... the line under the list says how to get it', r['t'][-1] == HOW, r['t'])
# (what draws the sciences' forms is a file of its own: without it none of them is there)
r = run(PAGE, SIM_NOPART='sci', SIM_SUBJ=ALL)
FORMED = ('biology', 'chemistry', 'physics', 'gcse')
check('CGFORMS.CGP missing: the page says so of the four that need it, and of no other', {k for k in KEYS if boards(r)[NAMES[KEYS.index(k)]] == 'Not installed'} == set(FORMED), r['t'])
r = run('HOME UP', SIM_NOPART='sci', SIM_SUBJ=ALL)
check('... no icon of them, Computer Science stays', cells(r) == [c for c in CELLS if c not in [CELLS[KEYS.index(k) - 2] for k in FORMED]], r['t'])
for k in FORMED:
    r = run(PAGE + 'DOWN ' * KEYS.index(k) + 'OK', SIM_NOPART='sci', SIM_SUBJ='none')
    check('... %s ticked: that file is named, for its own is there' % k, 'Your subjects (.CGFORMS.CGP)' in r['t'], r['t'])
r = run(PAGE + 'DOWN ' * KEYS.index('physics') + 'OK', SIM_NOPART='sci,phys', SIM_SUBJ='none')
check('... both missing: its own', 'Your subjects (.CGPHYS.CGP)' in r['t'], r['t'])
r = find('complex', SIM_NOPART='furth', SIM_SUBJ=ALL)
check("without CGFURTH.CGP: none of Further Maths' types", not any(x.startswith('Further') for x in rows(r)), r['t'])
r = find('discrete random variable', SIM_NOPART='furth', SIM_SUBJ='maths=edexcel')
check("... but Edexcel's A-level keeps its own", any('Discrete X' in x for x in rows(r)), r['t'])

#--- 8. the installer's answers -------------------------------------------------------------------------------------
def answers(text, keys=PAGE, **env):
    """(the frame after keys, is the file still there)"""
    with tempfile.TemporaryDirectory() as d:
        open(d + '/CG100P.CFG', 'wb').write(cfg(0, more=SUBJ - 80 + 7, subj=[2, 1, 1, 1, 1, 1, 1]))
        open(d + '/CGSUBJ.TXT', 'wb').write(text)
        return run('HOME ' + keys, SIM_STORE=d, **env), os.path.exists(d + '/CGSUBJ.TXT')
H = b'CG100+ subjects 1\n'
CASES = [
    ('maths and physics', H + b'maths=edexcel\nphysics\n', want('Edexcel'), ['Physics']),
    ('the example of PARTS-FORMAT.md', H + b'maths=edexcel\nfurther=all\nphysics\n', want('Edexcel', 'All boards'), ['Physics']),
    ('lines of Windows, no last line end', H.replace(b'\n', b'\r\n') + b'maths=aqa\r\nfurther=mei\r\ngcse=edexcel', want('AQA', 'OCR MEI', 'Edexcel'), ['GCSE Maths']),
    ('capital letters and spaces', H + b' Maths = Edexcel\nBIOLOGY \n', want('Edexcel'), ['Biology']),
    ('not in it: not taken', H + b'chemistry\n', want(), ['Chemistry']),
    ('lines of a newer installer', H + b'maths=edexcel\nmusic=aqa\n# hello\n\nphysics=ocr\n', want('Edexcel'), ['Physics']),
    ('OCR', H + b'maths=ocr\ncomputing\n', want('OCR'), ['Comp Science']),
    ('OCR MEI', H + b'maths=mei\n', want('OCR MEI'), []),
    ('a board it has not', H + b'maths=all\ngcse=ocr\n', want('AQA', '', 'AQA'), ['GCSE Maths']),
    ('nothing it knows: no change', H + b'music\n', want('AQA'), []),
    ('another file: no change', b'physics\nbiology\n', want('AQA'), []),
    ('the first line alone: none is taken', H, want(), []),
    ('... and empty lines', H + b'\r\n\n', want(), []),
    ('... cut off in it: no change', H[:-1], want('AQA'), []),
]
for (name, text, page, home), a, b in zip(CASES, pool.map(lambda c: answers(c[1]), CASES), pool.map(lambda c: answers(c[1], 'HOME UP'), CASES)):
    check('CGSUBJ.TXT, %s: the page' % name, boards(a[0]) == page, (boards(a[0]), page))
    check('... HOME', cells(b[0]) == icons(home), b[0]['t'])
    check('... and it is gone', not a[1] and not b[1])
r, there = answers(H + b'physics\n', 'HOME', SIM_VANILLA='1')
check('with the + off it waits', there)
with tempfile.TemporaryDirectory() as d:
    open(d + '/CGSUBJ.TXT', 'wb').write(H + b'maths=edexcel\nchemistry\ngcse\n')
    r = run('OK OK OK OK OK', SIM_STORE=d, SIM_ONBOARD='1')
    check('a first start: the tour goes from page 5 to the first choices', r['t'][0] == 'Make it yours' and ASK not in r['all'], r['t'])
    check('... the file is gone, the answers and that they were given are kept (it was switched off in the tour)', not os.path.exists(d + '/CGSUBJ.TXT') and saved(d)[0] == [3, 1, 1, 2, 1, 1, 2] and asked(d) == 1, (saved(d), asked(d)))
    r = run('OK OK OK OK OK', SIM_STORE=d, SIM_ONBOARD='1')
    check('... the next start: the tour again, still without it', r['t'][0] == 'Make it yours' and ASK not in r['all'], r['t'])
    check('... LEFT on the first choices is page 5', run('OK OK OK OK OK LEFT', SIM_STORE=d, SIM_ONBOARD='1')['t'][0] == "Casio's own screens")
    r = run('OK OK OK OK OK OK', SIM_STORE=d, SIM_ONBOARD='1')
    check('... six OK: HOME, with Chemistry and GCSE Maths', ASK not in r['all'] and cells(run('HOME UP', SIM_STORE=d, SIM_ONBOARD='1')) == icons(['Chemistry', 'GCSE Maths']), r['t'])
    r = run(PAGE, SIM_STORE=d, SIM_ONBOARD='1')
    check('... My Subjects has them', r['t'][0] == 'My Subjects' and boards(r) == want('Edexcel', '', 'AQA'), r['t'])

def there(before, text, keys, **env):
    """CG100P.CFG (None: a first start) and CGSUBJ.TXT there, then the starts one after the other; (each one's frames, asked)"""
    with tempfile.TemporaryDirectory() as d:
        if before is not None: open(d + '/CG100P.CFG', 'wb').write(before)
        if text is not None: open(d + '/CGSUBJ.TXT', 'wb').write(text)
        return [run(k, SIM_STORE=d, SIM_ONBOARD='1', **env) for k in keys], asked(d), saved(d)[0]
def seen_cfg(v, **k):
    b = bytearray(cfg(1, **k)); b[12 + WELCOME] = v
    return bytes(b[:92]) + total_of(b[:92]) + bytes(b[96:])
GO = 'OK OK OK OK OK OK OK HOME'
for name, before, text, n in (
        ('new, answered in the installer', None, H + b'maths=edexcel\n', 0),
        ('new, none taken in the installer', None, H, 0),
        ('new, files copied by hand', None, None, 1),
        ('new, a file with nothing CG100+ knows', None, H + b'music\n', 1),
        ('from 1.0, answered in the installer', seen_cfg(0, count=WELCOME), H + b'maths=edexcel\n', 0),
        ('from 1.0, by hand', seen_cfg(0, count=WELCOME), None, 1),
        ('the first tour seen, answered in the installer', seen_cfg(1, more=OLD), H + b'maths=edexcel\n', 0),
        ('the first tour seen, by hand', seen_cfg(1, more=OLD), None, 1),
        ('this tour seen, new answers from the installer', seen_cfg(2, more=OLD), H + b'maths=edexcel\n', 0),
        ('this tour seen, by hand', seen_cfg(2, more=OLD), None, 0)):
    rs, a, s = there(before, text, [GO, GO, 'HOME TOOLS DOWN DOWN OK ' + GO])
    got = [r['all'].count(ASK) > 0 for r in rs]
    check('asked %d times in three starts and a tour opened by hand: %s' % (n, name), got[:2] == [n == 1, False] and (got[2] is False or name.startswith('this tour seen, by')), got)
rs, a, s = there(None, None, ['BACK', 'HOME TOOLS DOWN DOWN OK ' + GO, 'HOME TOOLS DOWN DOWN OK ' + GO])
check('the tour skipped, not answered: only a tour opened by hand asks, until it is answered', [ASK in r['all'] for r in rs] == [False, True, False] and a == 1, a)
rs, a, s = there(None, None, ['OK OK OK OK OK DOWN DOWN DOWN OK BACK', 'HOME TOOLS DOWN DOWN OK ' + GO])
check('ticked, then BACK: answered', ASK not in rs[1]['all'] and a == 1 and s == [2, 1, 2, 1, 1, 1, 1], (a, s))
rs, a, s = there(None, None, ['BACK', PAGE + 'DOWN DOWN OK BACK', 'HOME TOOLS DOWN DOWN OK ' + GO])
check('changed in My Subjects: answered', ASK not in rs[2]['all'] and a == 1, a)
rs, a, s = there(None, None, ['BACK', PAGE + 'DOWN DOWN BACK'])
check('... only looked at: not', a == 0, a)
rs, a, s = there(None, H + b'physics\n', ['BACK', 'HOME TAN OK OK OK OK DOWN OK OK OK HOME', GO])
check('System > Reset: the subjects stay, nothing is asked', s == [1, 1, 1, 1, 2, 1, 1] and ASK not in rs[2]['all'] and rs[1]['all'].count('Reset!') >= 2, (s, rs[1]['all'][-8:]))

#--- 9. the tour ----------------------------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as d:
    run('BACK', SIM_STORE=d, SIM_ONBOARD='1')
    check('skipped: A-level Maths, AQA', saved(d) == ([2, 1, 1, 1, 1, 1, 1], 0), saved(d))
with tempfile.TemporaryDirectory() as d:
    r = run('OK OK OK OK OK DOWN OK DOWN OK DOWN DOWN OK UP UP UP UP', SIM_STORE=d, SIM_ONBOARD='1')     # (V200UX: Next is lit first)
    check('answered: Edexcel and Biology', saved(d)[0] == [3, 1, 2, 1, 1, 1, 1], (saved(d), r['t']))
def seen(v, keys):
    b = bytearray(cfg(1, more=OLD)[:92]); b[12 + WELCOME] = v
    with tempfile.TemporaryDirectory() as d:
        open(d + '/CG100P.CFG', 'wb').write(bytes(b) + total_of(b))
        return run(keys, SIM_STORE=d, SIM_ONBOARD='1'), saved(d)
r, s = seen(1, 'HOME')
r, s = seen(1, 'DOWN')
check('who saw the first tour gets that page alone, with what they had', r['t'][0] == 'What do you study?' and boards(r) == want('Edexcel', 'All boards'), r['t'])
r, s = seen(2, 'HOME')
check('... once', 'What do you study?' not in r['all'], r['all'][:5])

#--- 10. a letter typed on HOME is no slower for the subjects' list -------------------------------------------------
def cost(keys, **env):
    """the last key's instructions on this PC (sim/sim.c), the least of three; None: it has no counter"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_COST='1', SIM_LINES='1', **env)
    c = [[l.split() for l in subprocess.run([SIM] + keys.split(), capture_output=True, env=e).stderr.decode('latin-1').splitlines() if l.startswith('COST ')] for _ in range(3)]
    return min(int(x[-1][2]) for x in c) if all(c) and c[0][-1][2].isdigit() else None
for name, env in (('all but GCSE Maths', {}), ('A-level Maths alone', dict(SIM_SUBJ='maths'))):
    c = cost('CATALOG COMMA FRAC XTT DEL DEL DEL COMMA', **env)     # (1.19 M before the list; whose each form is asked at every letter: 1.41 M, 24 ms more in the emulated calculator)
    check('a letter in HOME\'s search, %s' % name, not c or c < 1360000, c)     # (the count moves by 6 K from run to run; 1.33 M with the settings of 2.0.0 in the list)

#--- 11. notes and no tools -------------------------------------------------------------------------------------------
sys.path.insert(0, HERE + '/../tools')
import contextlib, io, json, notes
for k, n, f in zip(NKEYS, NOTED, ('.CGNGBIO.CGP', '.CGNGCHEM.CGP', '.CGNGPHYS.CGP')):       # (the notes' own jobs put them there)
    notes.SUBJECTS.setdefault(k, ['aqa']); notes.FILES.setdefault(k, f); notes.TITLES.setdefault(k, n)
nsrc, nout, nbio = tempfile.mkdtemp(), tempfile.mkdtemp(), tempfile.mkdtemp()
for k, w in zip(NKEYS, ('Osmosis', 'Electrolysis', 'Momentum')):
    os.mkdir(nsrc + '/' + k)
    open('%s/%s/a.md' % (nsrc, k), 'w').write('ref: 4.1.3.2\ngroup: Higher\n\n# %s\n\nWater moves through the membrane.\n\n[Beside it](note:gcsebio/4.1.3.2)\n' % w)
with contextlib.redirect_stdout(io.StringIO()): notes.build(nout, [nsrc], False)
open(nbio + '/.CGNGBIO.CGP', 'wb').write(open(nout + '/.CGNGBIO.CGP', 'rb').read())
N, G3 = dict(SIM_NOTES=nout), 'gcse,gcsebio,gcsechem,gcsephys'
def shown(r): return list(boards(r))
info = json.load(open('../parts-info.json'))
for k, n in zip(NKEYS, NOTED):
    i = [(f, p) for f, p in info['in_place'].items() if p.get('subject') == k]
    check(n + ': the installer\'s entry', len(i) == 1 and i[0][0] == notes.FILES[k] and i[0][1]['title'] == n and i[0][1]['level'] == 'GCSE' and i[0][1]['boards'] == ['aqa'] and i[0][1]['default'] is False and i[0][1].get('listed', True) and i[0][1]['needs'] == ['.CGNOTES.CGP'], i)
without = run(PAGE, SIM_SUBJ=G3)
check('no file: no row, the page as it was', shown(without) == NAMES and without['img'] == run(PAGE, SIM_SUBJ='gcse')['img'], without['t'])
check('... no row in the tour', run('OK OK OK OK OK', SIM_SUBJ='fresh', SIM_ONBOARD='1')['img'] == run('OK OK OK OK OK', SIM_SUBJ='fresh', SIM_ONBOARD='1', SIM_NOTES='/nowhere')['img'])
for q in ('gcse biology', 'trilogy', 'gcse physics'):
    r = find(q, SIM_SUBJ=G3)
    check('... not found: ' + q, not any(x.startswith(n) for x in r['t'] for n in NOTED), r['t'])
check('... nor the icon Notes', 'Notes' not in run('HOME LEFT', SIM_SUBJ=G3)['t'])
r = run(PAGE + 'UP', SIM_SUBJ='none', SIM_NOTES=nbio)
check('one file: one row', shown(r) == NAMES[1:] + NOTED[:1] and boards(r)[NOTED[0]] == MADE, r['t'])
r, e = run(PAGE, SIM_SUBJ='none', **N), run(PAGE + 'UP', SIM_SUBJ='none', **N)
check('three files: ten rows, seven at a time', shown(r) == NAMES and shown(e) == NAMES[3:] + NOTED, (r['t'], e['t']))
check('... DOWN goes through all of them and round', shown(run(PAGE + 'DOWN ' * 9, SIM_SUBJ='none', **N)) == NAMES[3:] + NOTED and run(PAGE + 'DOWN ' * 10, SIM_SUBJ='none', **N)['img'] == r['img'])
check('... off until picked', run(PAGE + 'UP', SIM_SUBJ='fresh', **N)['t'][-1] == 'OK: I study this')
def cfgs(d): b = open(d + '/CG100P.CFG', 'rb').read(); return list(b[96 + SUBJ - 80:96 + SUBJ - 80 + 10])
with tempfile.TemporaryDirectory() as d:
    r = run(PAGE + 'UP OK UP UP OK', SIM_STORE=d, SIM_SUBJ='none', **N)
    check('ticked: what it has', r['t'][-1] == "Its notes: Notes on HOME, or HOME's search", r['t'])
    run(PAGE + 'UP OK UP UP OK BACK', SIM_STORE=d, SIM_SUBJ='none', **N)
    check('... saved', cfgs(d) == [1] * 7 + [2, 1, 2], cfgs(d))
    run(PAGE + 'DOWN DOWN OK BACK', SIM_STORE=d)
    check('... its file taken away: the tick stays', cfgs(d) == [1, 1, 2, 1, 1, 1, 1, 2, 1, 2], cfgs(d))
    r = run('HOME LEFT OK', SIM_STORE=d, **N)
    check('... put back: in Notes again', r['t'][:3] == ['Notes', NOTED[0], NOTED[2]], r['t'])
for name, data in (('CG100+ 1.0', cfg(None, count=BOARD)), ('all boards', cfg(0, more=OLD)), ('GCSE', cfg(2, more=OLD)), ('the list with seven', cfg(0, more=SUBJ - 80 + 7, subj=[2, 2, 2, 2, 2, 2, 2]))):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/CG100P.CFG', 'wb').write(data)
        a, b = run(PAGE + 'UP', SIM_STORE=d, **N), run(PAGE + 'BACK HOME LEFT', SIM_STORE=d, **N)
        check('an older file (%s): none of the three' % name, a['t'][-1] == 'OK: I study this' and shown(a) == NAMES[3:] + NOTED and 'Notes' not in b['t'], (a['t'], b['t']))
with tempfile.TemporaryDirectory() as d:
    open(d + '/CGSUBJ.TXT', 'wb').write(H + b'gcse=edexcel\ngcsechem\n')
    r = run('HOME ' + PAGE + 'UP BACK', SIM_STORE=d, **N)
    check("the installer's answers", cfgs(d) == [1] * 6 + [3, 1, 2, 1], cfgs(d))
r = run('HOME LEFT OK', SIM_SUBJ=G3, **N)
check('HOME: no icon but Notes, with the three', cells(run('HOME LEFT', SIM_SUBJ=G3, **N)) == ['Science', 'GCSE Maths'] and r['t'] == ['Notes'] + NOTED, r['t'])
for i, n in enumerate(NOTED):
    r = run('HOME LEFT OK ' + 'DOWN ' * i + 'OK', SIM_SUBJ=G3, **N)
    s = run('CATALOG ' + word(n) + ' OK', SIM_SUBJ=G3, **N)
    check(n + ': its topics, from Notes and by its name', r['t'][0] == n + ': Notes' and s['img'] == r['img'], (r['t'], s['t']))
    r = run('CATALOG ' + word(n) + ' OK', SIM_SUBJ='maths', **N)
    check(n + ': not taken, its row in My Subjects', r['t'][0] == 'My Subjects' and n in r['t'] and r['t'][-1] == 'OK: I study this', r['t'])
check('a link into another of them', 'Osmosis' in ' '.join(run('CATALOG ' + word('momentum') + ' OK DOWN OK', SIM_SUBJ='gcsebio,gcsephys', **N)['all']))
for q in ('trilogy', 'combined science'): check(q + ': all three', [x.split('  ')[0] for x in rows(find(q, SIM_SUBJ=G3, **N))[:3]] == NOTED, find(q, SIM_SUBJ=G3, **N)['t'])
r = rows(find('osmosis', SIM_SUBJ='gcsebio', **N))
check("a note of theirs is over A-level Biology's tools, which they don't take", r[0].startswith('Osmosis  GCSE Biology'), r)
r = rows(find('biology', SIM_SUBJ='biology,gcsebio', **N))
check('biology with both: A-level first', [x.split('  ')[0] for x in r[:2]] == ['Biology', 'GCSE Biology'], r)
r = run('OK OK OK OK OK UP', SIM_SUBJ='fresh', SIM_ONBOARD='1', **N)
check('the tour: UP from Next is the last of ten', r['t'][0] == ASK and shown(r) == NAMES[3:] + NOTED and 'Tick ' in r['t'], r['t'])
with tempfile.TemporaryDirectory() as d:
    run('OK OK OK OK OK UP OK DOWN OK OK HOME', SIM_STORE=d, SIM_ONBOARD='1', **N)
    check('... ticked there, then Next', cfgs(d) == [2, 1, 1, 1, 1, 1, 1, 1, 1, 2] and asked(d) == 1, cfgs(d))
check('+ off: the same HOME', run('HOME LEFT', SIM_VANILLA='1', SIM_SUBJ=G3, **N)['img'] == run('HOME LEFT', SIM_VANILLA='1', SIM_SUBJ='none')['img'])

print('passed %d of %d' % (passed, total))
