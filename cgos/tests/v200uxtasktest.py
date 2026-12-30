#!/usr/bin/env python3
"""v200ux: everyday jobs from HOME, each as the keys a person presses, counted. A job fails when its keys no longer end on
   its answer, and when it takes more keys than here: a change that moves a row or adds a question shows. Where Casio's OS
   does the job too (the + off), its keys are played as well, and CG100+ may never need more of them.

    tests/v200uxtasktest.py [-v]            tests/v200uxtasktest.py --table     (docs/reports/REPORT-v200ux.md's table)

   Keys: "word" its letters in a search, #2x+1 its keys, KEY*3 three times. A task: name, the most keys it may take, its keys, what
   the last screen has, Casio's keys for it ('' it can't, '=' the same; with what its screen has, where that differs), and
   'all' when it is for somebody who takes the sciences too."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('SIM', '../sim/build/sim')
V, TABLE = '-v' in sys.argv, '--table' in sys.argv
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
SIGN = {'.': 'DOT', '+': 'PLUS', '-': 'MINUS', '*': 'MUL', '/': 'DIV', '(': 'LPAR', ')': 'RPAR', ',': 'COMMA', 'x': 'XTT'}
def keys(s):
    s = re.sub(r'"([^"]*)"', lambda m: ' '.join(LET[c] for c in m[1]), s)
    s = re.sub(r'#(\S+)', lambda m: ' '.join(SIGN.get(c, c) for c in m[1]), s)
    return re.sub(r'(\w+)\*(\d+)', lambda m: ' '.join([m[1]] * int(m[2])), s).split()

TASKS = [
    # Calculate
    ('3/4 + 2/5', 10, '1 3 FRAC 4 RIGHT PLUS 2 FRAC 5 EXE', ['(23)÷(20)'], '='),
    ('11/3 as a decimal', 7, '1 #11 FRAC 3 EXE FORMAT', ['3.666666667'], '='),
    ('√50 simplified', 5, '1 SQRT 5 0 EXE', ['5√(2)'], '='),
    ('sin 30°', 5, '1 SIN 3 0 EXE', ['sin(30', '0.5'], '='),
    ('Degrees to radians, then sin π/6', 12, '1 SETTINGS OK DOWN OK BACK SIN SHIFT 7 FRAC 6 EXE', ['(1)÷(2)'], '='),
    ('Find the setting for radians', 10, 'CATALOG "radians" OK OK', ['Angle', 'Degree', 'Radian'], ''),
    ('10C3', 8, '1 #10 CATALOG 3 3 3 EXE', ['120'], '='),
    ('3x10^8 / 2', 8, '1 3 EXP10 8 RIGHT DIV 2 EXE', ['150000000'], '='),
    ('Store an answer in A, use it', 12, '1 5 SHIFT XTT ALPHA XTT EXE ALPHA XTT PLUS 1 EXE', ['A+1', '6'], '='),
    ('Get back a line cleared with AC', 9, '1 #12+34 AC SHIFT BACK', ['12+34'], ''),
    ('Copy an answer down', 12, '1 #2+3 EXE UP SHIFT 0 OK DOWN SHIFT DOT', ['2+3', '5', '5'], ''),
    ('Integral template', 4, '1 CATALOG 2 3', ['(,,)'], '='),
    ('Prime factors of 360', 8, '1 #360 EXE SHIFT FORMAT 6', ['Prime Factorization', '360'], ''),       # (moved to FORMAT on purpose: SHIFT is one key more than Casio's TOOLS 4)
    ('Differentiate x³', 11, 'CATALOG "diff" OK XTT POW 3 RIGHT EXE', ['3x²'], ''),
    ('Integrate x²', 14, 'CATALOG "integrate" OK XTT SQUARE EXE', ['(x³)÷(3)+C'], ''),
    ('Solve x²-5x+6=0 with its method', 17, 'CATALOG "solve" OK XTT SQUARE MINUS 5 XTT PLUS 6 EXE TOOLS OK', ['Working: solve', 'Factorise: (x-2)(x-3)=0'], ''),
    # Equation, Num Ineq
    ('Quadratic in Equation', 12, '2 DOWN OK OK 1 EXE MINUS 5 EXE 6 EXE EXE', ['X1', '3', 'X2', '2'], '='),
    ('Its method', 14, '2 DOWN OK OK 1 EXE MINUS 5 EXE 6 EXE EXE TOOLS OK', ['Working: Polynomial', 'Factorise: (x-2)(x-3)=0'], ''),
    ('Simultaneous equations', 17, '2 OK OK 1 EXE 2 EXE 5 EXE 3 EXE MINUS 1 EXE 1 EXE EXE', ['X', '1', 'Y', '2'], '='),
    ('Solver: x²=5', 11, '2 DOWN DOWN OK XTT SQUARE SHIFT LPAR 5 EXE NEXTTAB', ['2.236067977'], '='),
    ('Every root of sin x=0.5', 15, '2 DOWN*3 OK SIN XTT RPAR SHIFT LPAR 0 DOT 5 EXE NEXTTAB', ['30', '150'], ''),
    ('x²-5x+6>0', 11, '6 OK OK 1 EXE MINUS 5 EXE 6 EXE EXE', ['X<X1, X2<X', '2', '3'], '='),
    # Graph&Table, Recursion, Spreadsheet
    ('Draw x²-4x+1', 11, '5 XTT SQUARE MINUS 4 XTT PLUS 1 EXE NEXTTAB OK', ['-6', '6'], '='),
    ('Its roots', 14, '5 XTT SQUARE MINUS 4 XTT PLUS 1 EXE NEXTTAB OK TOOLS 2 1', ['ROOT', 'X=2-√3'], ('=', ['ROOT', 'X=0.2679491924'])),
    ('Table of x²', 5, '5 XTT SQUARE EXE PREVTAB', ['16'], '='),
    ('Find sin by its name in a graph row', 7, '5 SHIFT CATALOG "sin" EXE', ['=', 'sin('], ''),
    ('Table of a sequence', 4, '7 2 EXE NEXTTAB', ['3', '2'], '='),
    ('Two cells', 7, '"b" 5 EXE 7 EXE SHIFT LPAR', ['='], '='),
    # Statistics, Distribution, Prob Sim, Financial
    ('Mean and SD of 3, 5, 8', 9, '4 3 EXE 5 EXE 8 EXE NEXTTAB NEXTTAB', ['5.33333333', '2.05480466'], '='),
    ('Binomial P(X≤3), n=10, p=0.5', 14, '3 OK DOWN DOWN 3 EXE #10 EXE #0.5 EXE NEXTTAB', ['0.171875'], '='),
    ('Normal P(X≤110)', 18, '3 DOWN OK DOWN DOWN DOWN #110 EXE #100 EXE #15 EXE NEXTTAB', ['0.7475074625'], '='),
    ('A coin', 2, '"h" OK', ['Coin Toss'], '='),
    ('Loan payments', 2, '"f" 4', ['Loan payments'], ''),
    # a question
    ('SUVAT with its method', 18, 'CATALOG "suvat" OK DOWN 0 EXE DOWN #9.8 EXE 2 EXE NEXTTAB', ['s=19.6 m', 'v = u + at'], ''),
    ('Hypothesis test form', 12, 'CATALOG "hypothesis" OK', ['Binomial Test', 'Level %='], ''),
    ('Stationary points', 19, 'CATALOG "stationary points" OK', ['Stationary Points', 'Curve y='], ''),
    ('Tangent to a curve', 9, 'CATALOG "tangent" OK', ['Tangent and Normal'], ''),
    ('Triangle form', 11, 'CATALOG "sine rule" OK', ['Triangle', 'a='], ''),
    ('Area under a curve', 6, 'CATALOG "area" OK', ['Area', 'Curve y='], ''),
    ('Solve a triangle: a form to its end, EXE each time', 25, 'CATALOG "sine rule" OK 5 EXE 6 EXE EXE EXE EXE #40 EXE EXE EXE EXE EXE', ['c=3.877800074'], ''),
    # sciences and boards
    ('Moles', 7, 'CATALOG "moles" OK', ['Moles'], '', 'all'),
    ('Magnification', 15, 'CATALOG "magnification" OK', ['Magnification', 'Size of image'], '', 'all'),
    ('Percentage uncertainty', 13, 'CATALOG "uncertainty" OK', ['% Uncertainty'], '', 'all'),
    ('g in the constants', 9, 'CATALOG "gravity" OK', ['9.80665'], ''),
    ('Iron in the periodic table', 6, 'CATALOG "iron" OK', ['26 Fe', '55.845'], ''),
    ('Change to Edexcel', 12, 'CATALOG "edexcel" OK OK DOWN OK', ['My Subjects', 'Edexcel'], ''),
    # HOME, System
    ('Theme, by its name', 8, 'CATALOG "theme" OK OK', ['Theme', 'Mono'], ''),
    ('Theme, by the menus', 8, '"j" DOWN*4 OK DOWN OK', ['Theme', 'New Theme'], ''),
    ('Full Screen', 9, '"j" DOWN*4 OK DOWN*2 OK', ['Full Screen'], ''),
    ('Language', 7, '"j" DOWN*2 OK OK DOWN OK', ['Idioma'], '='),
    ('Auto Power Off', 8, '"j" DOWN*5 OK OK', ['Auto Power Off:', '10 Min.'], '='),
    ('Look at Power Mode, change nothing', 14, 'CATALOG "power mode" OK OK OK', ['Power Mode:', 'Normal'], ''),
    ('Question on HOME', 5, '"j" UP OK DOWN OK', ['CG100+', 'Question on HOME'], ''),
    ('My Subjects', 4, '"j" UP OK OK', ['My Subjects', 'A-level Maths'], ''),
    ('The tour again', 2, 'TOOLS 3', ['Welcome to CG100+'], ''),
    ('Help, switched on', 10, 'CATALOG "help" OK OK HOME TOOLS 4', ['CG100+ Help', 'Typing'], ''),
    ('Back to Casio', 2, 'TOOLS OK', [], ''),
    ('The app used before', 3, '5 HOME HOME', ['Recent', 'Graph&Table'], ''),
    ('Link, for the cable', 2, 'ALPHA 8', ['Link', 'USB Flash', 'Screen Receiver (Beta)'], ''),
    ('My files', 10, 'CATALOG "my files" OK', ['My files'], ''),
    ('A new Python script', 1, '"d"', ['module.py'], '='),
]

def text(s):
    # (the log writes a byte over 126 as \x and its two figures)
    for a, b in ((r'\x90', 'x'), (r'\xb9', '÷'), (r'\x86', '√'), (r'\x87', '-'), (r'\xe5\xc2', '²'), (r'\xe5\xc3', '³'), (r'\xe6\xf1', 'y')): s = s.replace(a, b)
    return s
def run(ks, vanilla=False, subj='maths'):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SUBJ=SUBJ.get(subj, subj))
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + ks, env=e, capture_output=True, timeout=120)
    f = re.split(r'(?:^|\n)KEY ', p.stderr.decode('latin-1'))[-1]
    return p.returncode, [text(l.split(' ', 3)[3]) for l in f.split('\n') if re.match(r'(TEXT|MATH|FIELD) ', l) and len(l.split(' ', 3)) == 4]
SUBJ = {'all': 'maths,further=all,biology,chemistry,physics,computing,gcse'}
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or V: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else info))

def job(t):
    name, most, k, want, casio = t[:5]
    rc, got = run(keys(k), subj=t[5] if len(t) > 5 else 'maths')
    ck, cwant = casio if isinstance(casio, tuple) else (casio, want)
    ck = k if ck == '=' else ck
    return t, rc, got, ck, cwant, run(keys(ck), True) if ck else None
if TABLE:
    print('| Job | Keys | Casio | |\n|---|---|---|---|')
    for name, most, k, want, casio, *_ in TASKS:
        c = casio[0] if isinstance(casio, tuple) else casio
        print('| %s | %d | %s | `%s` |' % (name, len(keys(k)), len(keys(k if c == '=' else c)) if c else '-', k))
    sys.exit()
with ThreadPoolExecutor(min(16, os.cpu_count() or 4)) as ex: done = list(ex.map(job, TASKS))
for (name, most, k, want, *_), rc, got, ck, cwant, cas in done:
    j = ' | '.join(got)
    check('%s: %d keys' % (name, most), rc == 0 and len(keys(k)) <= most and all(w in j for w in want), '%d keys, rc %d: %s' % (len(keys(k)), rc, j[:300]))
    if cas:
        j = ' | '.join(cas[1])
        check('... on Casio\'s OS, in no fewer keys', cas[0] == 0 and len(keys(k)) <= len(keys(ck)) and all(w in j for w in cwant), '%d keys: %s' % (len(keys(ck)), j[:300]))

#--- the same thing the same way
def last(k, **kw): return [t for t in run(keys(k), **kw)[1] if len(t) > 1]      # (the Periodic Table's cell is drawn letter by letter)
r = last('TOOLS')
check('HOME TOOLS lists what had no row (Help only when it is on: V200ONB)', r[:4] == ['Tools', 'Exit CG100+', 'Search', 'Welcome Tour'] and 'CG100+ Help' not in r, r)
r = last('5 HOME TOOLS')
check('... and Recent Apps once there is one', r[4:5] == ['Recent Apps'], r)
r = last('1 #2+3 EXE TOOLS 4')
check('Show Working with none to show says so', any('No working' in t for t in r), r)
r = last('"j" UP OK DOWN OK HOME OK')
check('Question put on HOME: System is still the lit icon (it opens where it was)', r[:2] == ['CG100+', 'My Subjects'], r)
r = last('CATALOG "power mode" OK OK OK CATALOG')
check('Power Mode opened to look: Normal stays', 'Normal' in r and 'Battery Saver' not in r, r)
for a, n in (('5', 'Graph&Table'), ('7', 'Recursion'), ('5 2 PLUS', 'a graph row being typed'), ('"b" SHIFT LPAR', 'Spreadsheet')):
    r = last(a + ' SHIFT CATALOG "ln"')
    check('SHIFT CATALOG is the search in %s' % n, any(t.startswith('Search: LN') for t in r), r)
    r = run(keys(a + ' SHIFT CATALOG'), True)[1]
    check('... and with the + off it isn\'t', not any(t.startswith('Search') for t in r), r)
r = last('1 #360 EXE SHIFT FORMAT', vanilla=True)
check('with the + off Prime Factorization is only in TOOLS, as on the OS', 'Sexagesimal' in ' '.join(r) and not any('Prime' in t for t in r), r)
print('passed %d of %d' % (passed, total))
