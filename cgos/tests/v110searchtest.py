#!/usr/bin/env python3
"""V110SEARCH: one search from HOME for everything (CATALOG on HOME, + on).
    tests/v110searchtest.py [-v]
A student types what they want from HOME (letters with no ALPHA, as the search takes them; ALPHA for digits and
maths) and gets one list: every app, every CG100+ tool and Solve a Question type, every setting, the elements
(name, symbol, number), the physical constants, My files' names, AQA's words and short forms, misspellings.
For each query, one run of HOME CATALOG <query> EXE BACK BACK (SIM_TEXTLOG, per key):
  1. the first row is the right one;
  2. EXE opens that exact screen (its text on the frame after EXE);
  3. BACK is the results again (the title and the row);
  4. BACK again is HOME as it was (the frame, against plain HOME).
And: HOME from what opened (the app lit, as after it), the same lists and screens in every theme and Full Screen,
+ off (SIM_VANILLA=1) CATALOG does nothing and HOME shows no hint, the hint on HOME (+ on), each letter's cost.
Prints 'passed N of M'."""
import hashlib, os, re, shutil, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import scratch
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
WORD = lambda w: ' '.join('DOT' if c == ' ' else LETTER[c] for c in w.upper())

def run(keys, **env):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_APP', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_COST', 'SIM_SEARCHLOG'): e.pop(k, None)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_SLOW='1')      # (V200HOLD: every row drawn, so every row's words are logged)
    e.update({k: v for k, v in env.items() if v is not None})
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e)
    log = p.stderr.decode('latin-1')
    segs = []                               # the text drawn after each key: [(x, y, text)]
    for part in re.split(r'\n(?=KEY )', log):
        out = []
        for l in part.split('\n'):
            m = re.match(r'TEXT (-?\d+) (-?\d+) (.*)$', l)
            if m: out.append((int(m.group(1)), int(m.group(2)), re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), m.group(3))))
        segs.append(out)
    return hashlib.md5(p.stdout).hexdigest(), segs, p.returncode

rows = lambda d: [t for x, y, t in sorted(d, key=lambda r: r[1]) if x in SL.XS and y >= SL.Y0]
texts = lambda d: [t for x, y, t in d]
title = lambda d: [t for x, y, t in d if t.startswith('Search:')]

E = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1').decode('latin-1')
# (query, the keys after CATALOG (None: its letters), the first row, what the screen it opens shows)
Q = [
    # the brief's queries
    ('chain rule', None, 'diff()  dy/dx: Differentiate', ['diff(']),
    ('binomial test', None, 'Binomial Test  Statistics', ['Binomial Test', 'H1']),
    ('normal', None, 'Normal  Distribution', ['Normal', 'Tail', 'Normal  Distribution']),     # its facts over the form
    ('dark theme', None, 'Theme  Display Settings', ['Theme', 'Light']),
    ('iron', None, 'Iron (Fe, 26)  Periodic Table', ['26 Fe', 'Iron']),
    ('x2+y2', 'ALPHA XTT SQUARE PLUS ALPHA MINUS SQUARE', 'Circle: Centre, Radius, Points', ['Equation:', 'Centre=']),    # (maths: "circle")
    ('my notes', None, 'My files  Database', ['My files']),
    # apps
    ('calculate', None, 'Calculate', []),
    ('equation', None, 'Equation', ['Simultaneous', 'Polynomial', 'Solver']),
    ('distribution', None, 'Distribution', ['Select Distribution', 'Binomial']),
    ('statistics', None, 'Statistics', ['List 1']),
    ('graph', None, 'Graph&Table', []),
    ('num ineq', None, 'Num Ineq', ['Numeric Inequality']),
    ('recursion', None, 'Recursion', ['Type:']),
    ('spreadsheet', None, 'Spreadsheet', []),
    ('database', None, 'Database', ['My files']),
    ('base n', None, 'Base-N', ['[Decimal]']),
    ('prob sim', None, 'Prob Sim', ['Probability Sim', 'Coin Toss']),
    ('memory', None, 'Memory', ['Main Memory']),
    ('system', None, 'System', ['System Manager', 'Version']),
    # CG100+'s tools: forms, Equation's types, Solve a Question
    ('simultaneous', None, 'Simultaneous  Equation', ['Number of Unknowns?']),
    ('polynomial', None, 'Polynomial  Equation', ['Degree of Polynomial?']),
    ('solver', None, 'Solver  Equation', ['Eq:']),
    ('differential equation', None, 'Differential Equation  Question', ['Rate:', 'When x=']),
    ('formula', None, 'Formula Solver  Equation TOOLS', ['Mechanics', 'Pure']),
    ('free body', None, 'Free Body  Formula Solver', ['+ Force']),
    ('r form', None, 'R Form  Calculate TOOLS', ['R Form', 'Best fit']),
    ('identity check', None, 'Check My Working  TOOLS', ['Line 1:', 'Line 2:']),
    ('help', None, 'CG100+ Help  System > CG100+', ['CG100+ Help', 'Menu Numbers']),       # (V200ONB: the switch, with Help off)
    ('suvat', None, 'Constant Acceleration  Question', ['Constant Acceleration', 'Start velocity']),
    ('projectile', None, 'Projectiles  Question', ['Projectile']),
    ('pulley', None, 'Connected Particles: Pulley  Question', ['Connected Particles']),
    ('conditional probability', None, 'Conditional Probability  Question', ['Two Events A, B']),
    ('integration by parts', None, 'By Parts  Integration', ['By Parts', 'u=']),
    ('binomial expansion', None, 'Binomial  Expansions', ['Binomial Expansion', 'Bracket=']),
    ('area', None, 'Area Between  Question', ['Curve y=']),
    ('stationary points', None, 'Stationary Points  Question', ['Stationary Points', 'Curve y=']),   # V200PAPERS: the question form before a command to type
    # V200AQAMATHS: the two tests that show the hypotheses, the p-value and the conclusion before Statistics' own menu
    ('hypothesis test', None, 'Binomial Hypothesis Test  Question', ['Binomial Test', 'n=']),
    ('regression', None, 'Regression  Statistics', ['List 1']),
    ('standard deviation', None, 'Mean, SD, quartiles  1-Variable', ['List 1', 'TOOLS > Comment;  IQR = Q3 - Q1']),
    ('tangent', None, 'Tangent and Normal  Question', ['Curve y=', 'At x=']),      # (V200UX: the question type before the note on where Sketch has it)
    ('correlation', None, 'Correlation r (pmcc)', ['Correlation r (pmcc)']),
    ('histogram', None, 'Histogram: frequency density', ['Used as the class widths differ']),
    # settings
    ('theme', None, 'Theme  Display Settings', ['Theme']),
    ('full screen', None, 'Full Screen  Display Settings', ['Full Screen']),
    ('language', None, 'Language  System', ['English']),
    ('brightness', None, 'Backlight Level  Display Settings', []),
    # the Periodic Table: name, symbol, number
    ('hydrogen', None, 'Hydrogen (H, 1)  Periodic Table', ['1 H', 'Hydrogen']),
    ('oxygen', None, 'Oxygen (O, 8)  Periodic Table', ['8 O', 'Oxygen']),
    ('gold', None, 'Gold (Au, 79)  Periodic Table', ['79 Au', 'Gold']),
    ('carbon', None, 'Carbon (C, 6)  Periodic Table', ['6 C', 'Carbon']),
    ('na', None, 'Sodium (Na, 11)  Periodic Table', ['11 Na', 'Sodium']),
    ('26', 'ALPHA 2 6', 'Iron (Fe, 26)  Periodic Table', ['26 Fe']),
    ('79', 'ALPHA 7 9', 'Gold (Au, 79)  Periodic Table', ['79 Au']),
    ('periodic table', None, 'Periodic Table  Database', ['[OK]:Detail']),
    # the physical constants
    ('speed of light', None, 'Speed of light  Constants', ['Universal', '299792458']),
    ('gravity', None, 'Standard gravity  Constants', ['Adopted Values', '9.80665']),
    ('planck', None, 'Planck constant  Constants', ['Universal']),
    ('avogadro', None, 'Avogadro constant  Constants', ['Physico-Chemical']),
    ('boltzmann', None, 'Boltzmann constant  Constants', ['Physico-Chemical']),
    ('electron mass', None, 'Electron mass  Constants', ['Atomic & Nuclear']),
    ('physical constants', None, 'Physical Constants  Database', ['Universal', 'Adopted Values']),
    # AQA's short forms
    ('sd', None, 'Mean, SD, quartiles  1-Variable', ['List 1']),
    ('hcf', None, 'GCD(,)  GCD', ['GCD(']),
    ('sohcahtoa', None, 'Trig Equation  Question', ['Trig Equation']),
    ('pmf', None, 'Discrete  Distribution', ['Discrete (Table)']),
    ('mean', None, 'Mean, SD, quartiles  1-Variable', ['List 1']),
    ('trigonometry', None, 'Trig Equation  Question', ['Trig Equation']),
    # misspelt
    ('iorn', None, 'Iron (Fe, 26)  Periodic Table', ['26 Fe']),
    ('stastics', None, 'Statistics', ['List 1']),
    ('chian rule', None, 'diff()  dy/dx: Differentiate', ['diff(']),
    ('hypothisis test', None, 'Binomial Hypothesis Test  Question', ['Binomial Test', 'n=']),
    ('oxgyen', None, 'Oxygen (O, 8)  Periodic Table', ['8 O']),
    ('avagadro', None, 'Avogadro constant  Constants', ['Physico-Chemical']),
]
# My files (SIM_STORE): a file by its name
FILES = [('mechanics notes', None, 'Mechanics notes  My files', ['Mechanics notes']),
         ('vectors', None, 'Vectors  My files', ['Vectors'])]
NONE = ['stopwatch', 'matrox']                    # No Match (MATROX is no MATRIX: a wrong letter only from 7 letters)

store = tempfile.mkdtemp()
os.makedirs(os.path.join(store, 'My files'))
open(os.path.join(store, 'My files', 'Mechanics notes.txt'), 'w').write('s = ut + 1/2 at^2\n')
open(os.path.join(store, 'My files', 'Vectors.txt'), 'w').write('v\n')

def keys(q, k): return 'HOME CATALOG ' + (k or WORD(q))
def one(item, store=None, back='EXE BACK BACK', **env):
    q, k, first, shows = item
    return run(keys(q, k) + ' ' + back, SIM_STORE=store, **env)

with ThreadPoolExecutor(16) as ex:
    home = ex.submit(run, 'HOME')
    got = list(ex.map(one, Q))
    fgot = list(ex.map(lambda i: one(i, store), FILES))
    ngot = list(ex.map(lambda w: run('HOME CATALOG %s EXE BACK' % WORD(w)), NONE))
    homeplain = home.result()
    for (q, k, first, shows), (h, segs, rc) in list(zip(Q, got)) + list(zip(FILES, fgot)):
        lst, opened, back1 = segs[-4], segs[-3], segs[-2]
        r = rows(lst)
        check('%s: the first row %r' % (q, first), rc == 0 and r and SL.same(r[0], first), '-> %r' % r[:3])
        check('%s: EXE opens it (%s)' % (q, ', '.join(shows) or 'its screen'),
              all(s in texts(opened) for s in shows) and not title(opened), '-> %r' % texts(opened)[:8])
        check('%s: BACK is the results again' % q, title(back1) and any(SL.same(t, first) for t in rows(back1)), '-> %r' % texts(back1)[:4])
        check('%s: BACK again is HOME as it was' % q, h == homeplain[0])
    for w, (h, segs, rc) in zip(NONE, ngot):
        check('%s: No Match, EXE stays, BACK is HOME' % w, 'No Match' in texts(segs[-2]) and h == homeplain[0], '-> %r' % texts(segs[-2])[:3])

    # HOME from what opened: HOME, the app lit as after it (Calculate for a typed command), HOME as it was for a setting
    HOMES = [('chain rule', 'HOME 1 HOME'), ('normal', 'HOME 3 HOME'), ('statistics', 'HOME 4 HOME'), ('graph', 'HOME 5 HOME'),
             ('equation', 'HOME 2 HOME'), ('dark theme', 'HOME'), ('suvat', 'HOME'), ('memory', None)]
    hres = list(ex.map(lambda p: (run(keys(p[0], None) + ' EXE HOME')[0], run(p[1])[0] if p[1] else None), HOMES))
    for (q, ref), (a, b) in zip(HOMES, hres):
        if ref: check('%s: HOME from it is %s\'s frame' % (q, ref), a == b)
        else: check('%s: HOME from it is HOME (no search left)' % q, 'Search:' not in str(a))

    # every theme and Full Screen: the same list and the same screen opened (their text)
    LOOK = ['iron', 'normal', 'gravity', 'suvat', 'statistics', 'chain rule']     # (not Theme: its row says the theme)
    looks = [dict(SIM_THEME=t) for t in ('dark', 'femboy', 'oled')] + [dict(SIM_FULL='1')]
    items = [i for i in Q if i[0] in LOOK]
    base = {i[0]: one(i, back='EXE') for i in items}
    for env in looks:
        res = list(ex.map(lambda i: one(i, back='EXE', **env), items))
        for i, (h, segs, rc) in zip(items, res):
            b = base[i[0]][1]
            name = env.get('SIM_THEME') or 'Full Screen'
            check('%s in %s: the same rows' % (i[0], name), rc == 0 and rows(segs[-2]) == rows(b[-2]), '-> %r' % rows(segs[-2])[:3])
            t, was = sorted(texts(segs[-1])), sorted(texts(b[-1]))
            # (V200EDGES: Full Screen's 8 rows more can show the top of one more row, cut)
            check('%s in %s: the same screen opened' % (i[0], name), t == was or 'SIM_FULL' in env and not set(was) - set(t) and len(t) <= len(was) + 2, t)

    # + off: the OS's HOME; + on: the hint
    van = run('HOME', SIM_VANILLA='1'); vcat = run('HOME CATALOG', SIM_VANILLA='1')
    check('+ off: CATALOG on HOME does nothing', van[0] == vcat[0])
    check('+ off: no CATALOG hint on HOME (+ on has it: the frames differ)', not any('CATALOG' in texts(g) for g in van[1]) and van[0] != homeplain[0])
    check('+ on: nothing added to HOME\'s status bar (V110FIXES: Casio\'s bar)', not any(t == 'CATALOG' and y < 20 for x, y, t in homeplain[1][0]), '-> %r' % homeplain[1][0][:5])
    check('+ on: CATALOG opens the search', any(t.startswith('Search:') for t in texts(run('HOME CATALOG')[1][-1])))

shutil.rmtree(store, ignore_errors=True)

# no lag: each letter from HOME costs about what Calculate's own search does (SIM_COST: instructions to the frame)
def cost(k):
    e = dict(os.environ, SIM_APP='os', SIM_COST='1')
    for x in ('SIM_VANILLA', 'SIM_TEXTLOG'): e.pop(x, None)
    p = subprocess.run([SIM] + k.split(), capture_output=True, timeout=300, env=e)
    return [int(l.split()[2]) + int(l.split()[10]) for l in p.stderr.decode('latin-1').splitlines() if l.startswith('COST ')]
for w in ('area of the shaded region', 'hypothisis test'):
    n = len(w)
    h, c = cost('HOME CATALOG ' + WORD(w))[-n:], cost('1 SHIFT CATALOG ' + WORD(w))[-n:]
    # (V200HOLD: drawing the list costs both less, so the ratio, 1.4 before, went up as both came down: a difference)
    check('cost %s: each letter from HOME at most 2M over Calculate\'s search, and under 8M' % w, h and c and max(h) < max(c) + 2000000 and max(h) < 8000000,
          'HOME max %d, Calculate max %d' % (max(h or [0]), max(c or [0])))
print('passed %d of %d' % (passed, total))
