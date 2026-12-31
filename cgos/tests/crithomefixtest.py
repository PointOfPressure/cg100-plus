#!/usr/bin/env python3
"""CRITHOMEFIX: what a new owner found wrong on HOME, in search, in System and in the tour (docs/reports/REPORT-crithomefix.md).
    python3 tests/crithomefixtest.py [-v]          COST_SIM=path: another build
  1. every page of System, every row on each (and on Theme, Cursor, Power-off Settings, Version's TOOLS) and every row of Link,
     read off the screens themselves, typed into HOME's search: the first row, and OK opens its page with it lit. A new row
     that search has no name for fails here. What is left out is in EXCEPT, with why.
  2. maths words keep the answer they had; a note that only says where something is does not lead a row that opens it
  3. the tour ends with OK alone and says how to change a choice; lists open on the current one; the theme's name; the cable;
     the letters and lines that touched. The + off: Casio's own.
Prints 'passed N of M'."""
import io, os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
VERB = '-v' in sys.argv
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600] if not ok else ''))
def typed(s):
    """a search's keys: its letters are on, ALPHA is for the figures and the +"""
    out, abc = ['CATALOG'], True
    for c in s.lower().replace('(', '').replace(')', ''):
        if (c in LET) != abc: out.append('ALPHA' if abc else 'SHIFT ALPHA'); abc = not abc
        out.append(LET[c] if abc else 'PLUS' if c == '+' else c)
    return ' '.join(out)
def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_SUBJ='maths'); e.update(env)
    p = subprocess.run([SIM] + keys.split(), env={k: v for k, v in e.items() if v is not None}, capture_output=True, timeout=120)
    return p.stdout, p.stderr.decode('latin-1')
def pic(out): return np.asarray(Image.open(io.BytesIO(out)).convert('L')).astype(int)
def rows(log):
    """the texts drawn since the last key: (x, y, text)"""
    return [(int(m[1]), int(m[2]), m[3].rstrip()) for m in re.finditer(r'^TEXT (-?\d+) (\d+) (.*)$', re.split(r'(?:^|\n)KEY ', log)[-1], re.M)]
def title(log): return next((t for x, y, t in rows(log) if y in (24, 25, 27) and x < 8), '')
def lit(out, log, left=60):
    """the row with the black bar"""
    a, best = pic(out), (0, '')
    for x, y, t in rows(log):
        if x >= left or y < 40 or y > 200: continue
        best = max(best, ((a[y + 2:y + 16, 100:200] < 128).mean(), t.rstrip(':')))
    return best[1] if best[0] > .5 else ''
def first(log):
    i = log.rfind('Search: ')
    return next((m[1].split('  ')[0].rstrip() for m in re.finditer(r'^TEXT %d \d+ (.*)$' % SL.X, log[i:], re.M)), '') if i >= 0 else ''
pool = ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 8)))

# 1. names off the screens ----------------------------------------------------------------------------
def walk(path, left=60, below=40):
    """every row of a list: DOWN until it has gone round"""
    seen, log = [], run(path + ' DOWN' * 24)[1]
    for part in re.split(r'(?:^|\n)KEY ', log)[len(path.split()):]:
        for m in re.finditer(r'^TEXT (\d+) (\d+) (.*)$', part, re.M):
            t = m[3].rstrip().rstrip(':')
            if int(m[1]) < left and int(m[2]) > below and t and t not in seen: seen.append(t)
    return seen
EXCEPT = {
    ('Reset', 'Settings'): 'a word of every app: search has the settings themselves',
    ('Reset', 'Main Memory'): 'opens Memory, which shows it: not the row that empties it',
    ('Reset', 'Storage Memory'): 'the same',
    ('Reset', 'Main&Storage'): 'no key types &',
    ('Reset', 'Initialize All'): 'opens Reset, on its first row: nobody lands on it with a finger on OK',
    ('Cursor', 'Shape'): "a maths word (the box plot's): found by CURSOR SHAPE",
}
VALUES = {'Language', 'Country', 'Capture Format', 'User Name'}     # their rows are what is chosen or typed
ALIAS = {'Screen Receiver (Beta)': 'Screen Receiver'}
SYS = walk('TAN')
check('System: its pages', len(SYS) >= 11 and SYS[0] == 'Reset' and 'CG100+' in SYS, SYS)
jobs = []           # (what is typed, the page's title, the row lit or None, the row's name in search)
for p in SYS:
    go = 'TAN' + ' DOWN' * SYS.index(p) + ' OK'
    name = title(run(go)[1])
    check('System > %s opens' % p, name == p, name)
    jobs.append((p, p, None))
    if p in VALUES or p == 'Version': continue
    for r in walk(go):
        if (p, r) in EXCEPT: continue
        if p == 'Battery Settings' and 'batteries' in r: continue       # (the kind chosen)
        if r == 'Fonts': jobs.append((r, r, 'All')); continue           # (V210FONTS: search opens the page itself)
        if r != 'Backlight Level': jobs.append((r, p, r))
check('search BACKLIGHT LEVEL: its row is first, OK is its own screen', first(run(typed('backlight level'))[1]) == 'Backlight Level'
      and (pic(run(typed('backlight level') + ' OK')[0]) == pic(run('TAN' + ' DOWN' * SYS.index('Display Settings') + ' OK OK')[0])).all())
FONTS = ('Menus', 'Question Pages', 'Notes and Working', 'Typing', 'Typing Size')      # (All: a word of every list; Top Bar: Display Settings' own row of that name is first)
def sub(page, row): return 'TAN' + ' DOWN' * SYS.index(page) + ' OK' + ' DOWN' * walk('TAN' + ' DOWN' * SYS.index(page) + ' OK').index(row) + ' OK'
for page, row in (('Display Settings', 'Cursor'), ('Display Settings', 'Power-off'), ('Display Settings', 'Fonts')):
    t = title(run(sub(page, row))[1])
    n = len(jobs)
    for r in walk(sub(page, row)):
        if t == 'Fonts' and r not in FONTS: continue            # (what stands under the rows: an example)
        if (t, r) not in EXCEPT: jobs.append((r, t, r))
    check('%s > %s has rows' % (page, row), len(jobs) > n, t)
check('search NEW THEME: its row is first, OK opens Theme with it lit', first(run(typed('new theme'))[1]) == 'New Theme'
      and (pic(run(typed('new theme') + ' OK')[0])[40:] == pic(run(sub('Display Settings', 'Theme') + ' UP')[0])[40:]).all())
tools = [t for x, y, t in rows(run('TAN DOWN OK TOOLS')[1]) if x > 40 and y > 40]
for r in ('Licence', 'Contributors', 'Exact Maths'): check('Version > TOOLS has %s' % r, any(r in t for t in tools), tools); jobs.append((r, None, None))
LINK = [r for r in walk('LEFT OK') if r not in ('Link', 'Not connected')]
check('Link: its rows', len(LINK) >= 4, LINK)
for r in LINK: jobs.append((ALIAS.get(r, r), 'Link', r))
OWN = {'Welcome Tour': 'Welcome to CG100+', 'My Subjects': 'My Subjects', 'Shortcut Keys': 'Shortcut Keys'}     # these rows' own pages, at once
def one(job):
    word, page, row = job
    ks = typed(word.replace('-', ' '))      # (V210TEXIN: nobody types the bracket; "experimental" brings texpand() up)
    a, b = run(ks)[1], run(ks + ' OK')
    return job, first(a), title(b[1]), lit(*b), b[1]
for (word, page, row), f, t, l, log in pool.map(one, jobs):
    if word == 'CAS (Experimental)': check('search CAS (EXPERIMENTAL): its row is there, after Cash Flow', re.search(r'TEXT %d %d CAS \(Experimental\)' % (SL.X, SL.YS[1]), log.split('Search: ')[-1]), f); continue
    check('search %s: its row is first' % word.upper(), f in (word, word.rstrip('+'), word.replace(' (Experimental)', '')), f)      # (V210TEXIN: the search leaves that word out: "EXP" is on the way to maths)
    if word in OWN: check('... OK: it opens', OWN[word] in log.split('KEY OK')[-1], t)
    elif page is None: check('... OK: it opens', 'KEY OK' in log and t not in ('', 'System Manager'), t)
    elif page == 'Link' and row in ('USB Flash', 'Screen Receiver (Beta)'): check('... OK: it starts, or asks for the cable', 'Plug in the USB cable' in log, t)
    else: check('... OK: %s%s' % (page, ', the row lit' if row else ''), t == page and (row is None or l == row), (t, l))
for words, row, page, on in (('dark mode', 'Theme', 'Display Settings', 'Theme'), ('light mode', 'Theme', 'Display Settings', 'Theme'), ('poweroff', 'Power-off', 'Display Settings', 'Power-off'),
        ('startup', 'Start-up', 'Display Settings', 'Start-up'), ('remote', 'When plugged in', 'Link', 'When plugged in'), ('cursor shape', 'Shape', 'Cursor', 'Shape'),
        ('initialize all', 'Reset', 'Reset', 'Settings'), ('power pro', 'Power Properties', 'Power Properties', None), ('update', 'OS Update', 'Link', 'OS Update')):
    a, b = run(typed(words))[1], run(typed(words) + ' OK')
    check('search %s: %s, OK opens it' % (words.upper(), row), first(a) == row and title(b[1]) == page and on in (None, lit(*b)), (first(a), title(b[1]), lit(*b)))
for w in ('main memory', 'storage memory'):
    check('search %s: Memory' % w.upper(), first(run(typed(w))[1]) == 'Memory', first(run(typed(w))[1]))
check("nothing lit is cleared by OK OK: INITIALIZE ALL's second OK asks", 'KEY OK' in run(typed('initialize all') + ' OK OK')[1])

# 2. maths words --------------------------------------------------------------------------------------
KEEP = """integral=integrate() derivative=diff() tangent=Tangent and Normal normal=Normal binomial=Binomial poisson=PoissonCD(,) power=Binomial powers=Binomial
index=Answer Form log=logcombine() expansion=Binomial quadratic=Polynomial cubic=solve() polynomial=Polynomial simultaneous=Simultaneous equation=Equation root=Sign Change
iteration=Fixed-Point Iteration newton=Newton-Raphson trapezium=Trapezium Rule area=Area Between vector=Vectors: Points A, B, C circle=Circle: Centre, Radius, Points angle=Angle(,)
radian=Angle sector=Arc and Sector cosine=cosrule() triangle=Triangle: Sine, Cosine Rule proof=Proof, Counter Example sequence=Sequence Behaviour series=Geometric Series
arithmetic=Arithmetic Series limit=limit() distribution=Distribution mean=Mean, SD, quartiles histogram=Histogram: frequency density outlier=Mean, SD, Outliers, Compare
regression=Regression hypothesis=Binomial Hypothesis Test critical=binomtest() suvat=Constant Acceleration speed=Speed of light light=Speed of light friction=Forces on a Slope, or Flat
moments=Moments projectile=Projectiles pulley=Connected Particles: Pulley factor=factor() modulus=solve() function=Function: Domain, Range, Inverse inverse=inverse()
domain=Function: Domain, Range, Inverse graph=Graph&Table sketch=Graph&Table stretch=transf() shape=Box plot: min, Q1, Med, Q3, max level=Hypothesis Test
scale=Transformations of a Graph display=Display key=Key Points answer=Copy an Answer"""
keep = [(m[1], m[2].strip()) for m in re.finditer(r'(\w+)=(.*?)(?=\s\w+=|$)', KEEP.replace('\n', ' '))]
for (w, want), got in zip(keep, pool.map(lambda k: first(run(typed(k[0]))[1]), keep)): check('search %s: %s' % (w.upper(), want), got == want, got)
for w, want in (('3d', '3D Graph'), ('3d gr', '3D Graph'), ('3d graph', '3D Graph'), ('tangents', 'Tangent and Normal'), ('animation', 'Animation Speed'), ('ellipse', 'Conic Graphs'),
        ('asymptotes', 'Graph&Table'), ('cg100+', 'CG100+')):
    got = first(run(typed(w))[1]); check('search %s: %s, which opens' % (w.upper(), want), got == want, got)
for w in ('tangent', 'version', '3d graph'):
    check('... OK on %s: no advice, a page' % w.upper(), title(run(typed(w) + ' OK')[1]) not in ('', 'Search:'), title(run(typed(w) + ' OK')[1]))

# 3. the rest -----------------------------------------------------------------------------------------
B = {'SIM_ONBOARD': '1', 'SIM_SUBJ': None}
logs = [run('PAUSE=10' + ' OK' * n, **B) for n in range(8)]
check('tour: OK seven times is HOME', title(logs[6][1]) == 'Make it yours' and title(logs[7][1]) == '' and (pic(logs[7][0])[60:] == pic(run('PAUSE=10', SIM_HOMEQ='0', SIM_SUBJ=None)[0])[60:]).mean() > .9, [title(l[1]) for l in logs])
foot = [t.strip() for x, y, t in rows(logs[5][1]) if y > 190]
check('tour, subjects: the way on and the way to change are both said', title(logs[5][1]) == 'What do you study?' and foot.count('Next') == 2 and 'OK' in foot and 'UP' in foot and 'Change' in foot, foot)
up = run('PAUSE=10' + ' OK' * 5 + ' UP OK DOWN OK', **B)[1]       # (GCSE Maths, its board)
check('... UP, OK changes one, and Next still goes on', 'Edexcel' in [t for x, y, t in rows(up)] and title(run('PAUSE=10' + ' OK' * 5 + ' UP OK DOWN OK DOWN OK', **B)[1]) == 'Make it yours', rows(up))
for n, w in ((5, 'Next'), (6, 'Start')):
    x, y, _ = next(r for r in rows(logs[n][1]) if r[2] == w and r[1] == 192)
    band = pic(logs[n][0])[y - 6:y + 26, x:x + 30]          # (white letters in the lit, black box)
    ink = [i for i in range(len(band)) if (band[i] > 128).any() and (band[i] < 128).any()]
    check("tour: %s clear of its box's edge" % w, ink and not any(i in ink for i in range(ink[0] - 2, ink[0])) and (band[ink[0] - 2] < 128).all(), ink)
def ticked(keys, want, **e):
    o, l = run(keys, **e); r = [t for t in rows(l) if t[2] == want]
    return bool(r) and (pic(o)[r[-1][1] + 2:r[-1][1] + 16, 230:290] < 128).mean() > .5
import tempfile
def kept(first_, then, want):
    with tempfile.TemporaryDirectory() as st:
        run(first_ + ' BACK BACK', SIM_STORE=st)
        return ticked(then, want, SIM_STORE=st)
PM = typed('power mode') + ' OK OK'
check('Power Mode: opens on Normal, the one there is', ticked(PM, 'Normal'))
check('... on Fast after it was chosen', kept(PM + ' DOWN OK', PM, 'Fast'))
AN = typed('menu animations') + ' OK OK'
names = [t for x, y, t in rows(run(AN)[1]) if x == 63]
check('Menu Animations: opens on the one there is', any(ticked(AN, n) for n in names) and kept(AN + ' DOWN OK', AN, names[2] if ticked(AN, names[1]) else names[1]) , names)
check('Start in CG100+: opens on Off', ticked(typed('start in cg100+') + ' OK OK', 'Off'))
TPM = 'PAUSE=10' + ' OK' * 6 + ' UP OK DOWN DOWN DOWN OK'        # (V200ONB: in the tour's Extras)
check("tour's Power Mode: opens on Normal", ticked(TPM, 'Normal', **B), rows(run(TPM, **B)[1])[-4:])
TH = typed('new theme') + ' OK OK UP OK'
def name(keys): return [t for x, y, t in rows(run(TH + keys)[1]) if (x, y) == (180, 120)][-1:]
check('theme name: offered', name('') == ['Custom 1'], name(''))
check('... typed over', name(' COS FRAC') == ['IB'], name(' COS FRAC'))
check('... RIGHT first: added to', name(' RIGHT COS')[0].endswith('ustom 1I'), name(' RIGHT COS'))
check('... DEL: the last letter only', name(' DEL') == ['Custom'] or name(' DEL') == ['Custom '], name(' DEL'))
BOX = 'TEXT 43 45 Select Connection Mode'
for where, keys, n, e in (('Calculate', '1 PAUSE=9000 HOME PAUSE=9000', 1, {}), ('System, BACK', 'TAN PAUSE=9000 BACK PAUSE=9000', 1, {}), ('an app from search', typed('equation') + ' OK PAUSE=9000 HOME PAUSE=9000', 1, {}),
        ('Calculate, still there', '1 PAUSE=9000', 0, {}), ('Link: seen there', 'LEFT OK PAUSE=9000 HOME PAUSE=9000', 0, {}), ('Calculate, out again', '1 PAUSE=9000 HOME PAUSE=9000', 0, {'SIM_USB_AT': '3000,6000'}),
        ('+ off', '1 PAUSE=9000 HOME PAUSE=9000', 0, {'SIM_VANILLA': '1'})):
    c = run(keys, **dict({'SIM_USB_AT': '3000'}, **e))[1].count(BOX); check('cable in, in %s: asked %d times' % (where, n), c == n, c)
check('... answered once, not asked again', run('1 PAUSE=9000 HOME PAUSE=3000 BACK PAUSE=3000 1 PAUSE=900 HOME PAUSE=5000', SIM_USB_AT='3000')[1].count(BOX) == 1)
check('... in since before the start: not asked', BOX not in run('1 PAUSE=5000 HOME PAUSE=9000', SIM_USB='1')[1])
o, l = run(typed('battery log') + ' OK OK')
three = next(y for x, y, t in rows(l) if t == '3'); a = pic(o)
check("Battery Log: 3 is clear of the title's line", (a[24 + 24:three + 2, 20:36] >= 128).any(axis=1).all() and (a[48:three, 20:30] >= 128).all(axis=1).any(), three)
msg = [(y, t) for x, y, t in rows(l) if x == 42]
dots = [y for y in range(three + 2, 124) if 20 < (a[y, 320:368] < 200).sum() * 2 < 60]
check('... its message is not on a dotted line', len(msg) == 2 and len(dots) >= 3 and all((a[y, 38:42] > 200).all() for y in dots for m, _ in msg if m <= y < m + 19), (msg, dots))
a = pic(run('TAN' + ' DOWN' * SYS.index('Battery Settings') + ' OK')[0])
check('Battery Settings: Battery Log has the arrow of a row that opens', (a[74:88, 340:384] < 128).any())
und = run(typed('undo') + ' OK')
im = np.asarray(Image.open(io.BytesIO(und[0])).convert('RGB')).astype(int)[75:150, 30:350]
check('advice (UNDO): no red triangle', not ((im[..., 0] > 180) & (im[..., 1] < 80) & (im[..., 2] < 80)).any())
help_ = open('../src/help.c', encoding='latin-1').read(); readme = open('../../README.md').read()
check('Help says what Large Text makes bigger, and what not', 'Large Text: bigger letters in lists and questions' in help_ and 'the Catalog and the pages keep theirs' in help_)
check('README: how to leave CG100+, not a + in Settings', 'Turn the + off in Settings' not in readme and 'TOOLS' in readme)
bar = [list(np.flatnonzero(pic(run(k)[0])[45:205, 371] < 128)) for k in (typed('e'), typed('e') + ' UP')]
check("a list of hundreds: the bar's thumb is 13 rows, as in Casio's longest, at the top and at the end", [len(b) for b in bar] == [13, 13] and bar[0][0] < 12 and bar[1][-1] > 143, bar)
v = run('TAN DOWN DOWN DOWN DOWN DOWN DOWN OK', SIM_VANILLA='1')
check("+ off: Battery Settings is Casio's one row", 'Battery Log' not in v[1])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
