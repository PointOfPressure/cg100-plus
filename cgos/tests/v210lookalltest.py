#!/usr/bin/env python3
"""V210LOOKALL: one look for what isn't a form.
    tests/v210lookalltest.py [-v]
casio  a screen Casio's OS has is Casio's with the + on: the same pixels, or (where CG100+ adds a row) every word Casio draws, in the same place
what   the Formula Solver's lists: TOOLS > What Is This? about every row, in six languages, nothing running out of the pop-up; EXE opens it
hints  no line that names a key everybody knows under the CAS app's commands
daily  the new look of the search and of the tour's "Text" page is built in only with NEW_DAILY, which is 0 until it has been said yes to
Prints 'passed N of M'."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sciplay
V = '-v' in sys.argv
SIM, JOBS = sciplay.SIM, int(os.environ.get('SIM_JOBS', '8'))
passed = total = 0

def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print(('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else why))[:600])

def run(app, keys, **more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_OS'}
    e.update(SIM_APP=app, SIM_TEXTLOG='1', **{k: str(v) for k, v in more.items()})
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')

def par(f, xs):
    with ThreadPoolExecutor(JOBS) as ex:
        return list(ex.map(f, xs))

# (app, keys)
SAME = [
    ("os", "SETTINGS"),
    ("sys", "OK"),
    ("stat", ""),
    ("gt", ""),
    ("gt", "TOOLS"),
    ("calc", "CATALOG DOWN DOWN DOWN OK"),
    ("memory", ""),
    ("sheet", ""),
    ("db", "DOWN DOWN DOWN DOWN OK"),
    ("python", ""),
    ("probsim", ""),
    ("dyna", ""),
    ("recur", ""),
    ("conic", ""),
    ("g3d", ""),
    ("numineq", ""),
    ("basen", ""),
    ("calc", "1 DIV 0 EXE"),
    ("dist", "OK"),
    ("dist", "DOWN OK"),
    ("dist", "OK DOWN DOWN 3 EXE 1 0 EXE 0 DOT 3 EXE OK"),
    ("stat", "1 EXE 2 EXE 3 EXE NEXTTAB OK"),
    ("stat", "NEXTTAB"),
    ("equation", "DOWN OK"),
    ("equation", "DOWN OK OK"),
    ("equation", "DOWN DOWN OK"),
    ("equation", "OK OK"),
    ("gt", "XTT SQUARE EXE DOWN OK"),
    ("sheet", "TOOLS"),
    ("conic", "OK"),
    ("dyna", "TOOLS"),
    ("probsim", "OK"),
    ("calc", "VARIABLE"),
    ("calc", "1 DIV 3 EXE FORMAT"),
    ("calc", "NEXTTAB NEXTTAB"),
]
# screens with a row, an entry or a scroll bar of CG100+'s: Casio's words stand where they stood
WORDS = [
    ("calc", "TOOLS"),
    ("calc", "CATALOG"),
    ("calc", "SETTINGS"),
    ("sys", ""),
    ("equation", ""),
    ("dist", ""),
    ("stat", "TOOLS"),
    ("sheet", "SETTINGS"),
]

def words(log):
    return {l for l in log.split('\n') if l.startswith('TEXT ')}

def casio():
    def one(c):
        on, off = run(*c), run(*c, SIM_VANILLA=1)
        return c, on, off
    for c, on, off in par(one, SAME):
        check('casio pixels %s %s' % c, on[0] == 0 and off[0] == 0 and len(on[1]) > 1000 and on[1] == off[1])
    for c, on, off in par(one, WORDS):
        gone = words(off[2]) - words(on[2])
        # (kept on purpose: CATALOG's title moves left for "[CATALOG]: Search" beside it, a key nobody would guess)
        gone -= {'TEXT 158 45 Catalog'}
        check('casio words %s %s' % c, on[0] == 0 and words(off[2]) and not gone, sorted(gone)[:4])

LANGS = ['', 'fr', 'es', 'pt', 'it', 'nl']
# Mechanics (and Free Body), Normal, Pure, Further Mechanics
ROWS = [(1, 12), (2, 2), (3, 4), (4, 7)]

def what():
    jobs = [(lang, cat, i) for lang in LANGS for cat, n in ROWS for i in range(n)]
    def one(j):
        lang, cat, i = j
        keys = 'TOOLS %d %s' % (cat, 'DOWN ' * i)
        more = {'SIM_LANG': lang} if lang else {}
        return j, run('equation', keys, **more), run('equation', keys + 'TOOLS OK', **more)
    for (lang, cat, i), lst, pop in par(one, jobs):
        n = '%s %d.%d' % (lang or 'en', cat, i + 1)
        new = [l for l in pop[2].split('\n') if l.startswith('TEXT ') and l not in words(lst[2])]
        check('what %s: a name and what it is' % n, pop[0] == 0 and len(new) >= 3 and pop[1] != lst[1], new[:6])
        check('what %s: nothing runs out of the pop-up' % n, 'OVER WHAT' not in pop[2], re.findall('OVER WHAT.*', pop[2]))
    for cat, n in ROWS:
        for i in range(n):
            if cat == 1 and i == n - 1:
                continue        # (Free Body's own drawing)
            keys = 'TOOLS %d %s' % (cat, 'DOWN ' * i)
            direct, through = run('equation', keys + 'OK'), run('equation', keys + 'TOOLS OK EXE')
            check('what %d.%d: EXE opens it' % (cat, i + 1), through[0] == 0 and through[1] == direct[1])
        back = run('equation', 'TOOLS %d DOWN TOOLS OK BACK OK' % cat), run('equation', 'TOOLS %d DOWN OK' % cat)
        check('what %d: BACK returns to the same row' % cat, back[0][1] == back[1][1])
    off = run('equation', 'TOOLS', SIM_VANILLA=1)
    check('what: + off has none of it', 'What Is This' not in off[2] and 'Formula Solver' not in off[2])

def hints():
    src = open('../src/cw_menu.c').read()
    check('hints: no "OK: type it"', 'OK: type it' not in src)
    check('hints: the key nobody would guess is named', '"FORMAT: type the example"' in src)

def daily():
    check('daily: NEW_DAILY is off', re.search(r'#define NEW_DAILY 0\b', open('../src/os.h').read()))
    rc, _, log = run('os', 'SHIFT CATALOG')
    check('daily: the search reads as it did', rc == 0 and 'A-level Maths  HOME' in log)

for f in (casio, what, hints, daily):
    f()
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
