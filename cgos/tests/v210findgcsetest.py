#!/usr/bin/env python3
"""V210FINDGCSE: GCSE Maths' tools in HOME's search for somebody with A-level maths (docs/reports/REPORT-v210findgcse.md).
Four calculators: A-level Maths alone; with CGGCSE.CGP there but GCSE Maths not ticked; both ticked; GCSE Maths alone.

1. words    what a student types to rearrange a formula, and for bounds, HCF, ...: the tool on the first page, and what OK opens
2. missing  without the file: the row GCSE Maths, which leads to My Subjects, where it says how to get it
3. names    every tool of GCSE Maths by its whole name: it is there, unless A-level maths has one named so
4. under    under A-level's own rows with every word, under an app or a setting typed by its name; two at most
5. loose    a word far back in a tool's key words, an everyday word of A-level maths: no row of GCSE Maths
6. lists    the words of edxsearch_words.txt and edxsearch_aqa.txt: the first five rows are A-level's own, and the same with and without the file
7. others   Question's search over HOME has them too, behind its own rows, Calculate's Catalog has not; with the + off nothing of it is there
    python3 tests/v210findgcsetest.py [-v]"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
VERB = '-v' in sys.argv
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
NONE, THERE = dict(SIM_SUBJ='maths', SIM_NOPART='gcse'), dict(SIM_SUBJ='maths')
BOTH, GCSE = dict(SIM_SUBJ='maths,gcse'), dict(SIM_SUBJ='gcse')
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:500] if not ok else ''))


class Run:
    """rows: the names listed (GCSE Maths' that is not ticked: g), without notes and what is behind the list; t: the texts of the last screen"""
    def __init__(self, words, env, more='', app='os', start='HOME CATALOG'):
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update(SIM_APP=app, SIM_ROWLOG='1', SIM_TEXTLOG='1', **env)
        p = subprocess.run([SIM] + start.split() + [LET[c] for c in words] + more.split(), capture_output=True, timeout=300, env=e)
        log = p.stderr.decode('latin-1')
        self.rc = p.returncode
        self.t = [x for x in re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log[max(log.rfind('\nKEY '), 0):], re.M)]
        name = {int(i): n.split('  ')[0] for i, n in re.findall(r'^ROWG? (\d+)\|([^|\n]*)', log, re.M)}
        self.gcse = {int(i): n.split('  ')[0] for i, n in re.findall(r'^ROWG (\d+)\|([^|\n]*)', log, re.M)}
        ids = [int(i) for i in log[log.rindex('\nFOUND '):].split('\n')[1].split('|')[1].split()] if '\nFOUND ' in log else []
        self.ids = [i for i in ids if not 0xc390 <= i < 0xc500]
        self.rows = [name.get(i, str(i)) for i in self.ids]


ex = ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 8)))
def go(l): return list(ex.map(lambda a: Run(*a), l))
first = Run('a', THERE)
TOOLS = {i: n for i, n in first.gcse.items() if n and n != 'GCSE Maths'}      # (by number: Chemistry has a Share in a Ratio too)
SUBJECT = next((i for i, n in first.gcse.items() if n == 'GCSE Maths'), None)
check('the tools of GCSE Maths are known', len(TOOLS) > 100 and SUBJECT, len(TOOLS))
def tools(r): return [TOOLS[i] for i in r.ids if i in TOOLS]
def maths(r): return [i for i in r.ids if i not in TOOLS and i != SUBJECT]

#--- 1. the words, and what opens
CS = 'Change the Subject'
WANT = [('subject', CS), ('change the subject', CS), ('make the subject', CS), ('make x the subject', CS), ('rearrange', CS), ('rearrange formula', CS),
        ('rearrange the formula', CS), ('change the subject of the formula', CS), ('bounds', 'Bounds of a Formula'), ('error interval', 'Error Interval'),
        ('hcf', 'HCF and LCM, Primes'), ('share in a ratio', 'Share in a Ratio'), ('percentage change', 'Percentage Change'), ('bearings', 'Bearings'),
        ('standard form', 'Standard Form'), ('recurring decimal', 'Recurring Decimal')]
for who, env in (('not ticked', THERE), ('ticked', BOTH), ('GCSE only', GCSE)):
    R = go([(w, env) for w, _ in WANT])
    for (w, n), r in zip(WANT, R): check('words, %s: %s' % (who, w), n in r.rows[:5], r.rows[:6])
    O = go([(w, env, 'DOWN ' * r.rows.index(n) + 'OK') if n in r.rows else (w, env) for (w, n), r in zip(WANT, R)])
    for (w, n), r in zip(WANT, O): check('... OK opens it, %s: %s' % (who, w), r.t[:1] == [n] and not r.rc, r.t[:4])
for w in ('change the subject', 'change the subject of the formula'): check('first, for its own name: ' + w, Run(w, THERE).rows[:1] == [CS])

#--- 2. without the file
R = go([(w, NONE) for w, _ in WANT])
for (w, n), r in zip(WANT, R): check('missing: %s' % w, 'GCSE Maths' in r.rows[:5] and r.rows.count('GCSE Maths') == 1 and not tools(r), r.rows[:6])
r = Run('rearrange', NONE, 'DOWN ' * R[4].rows.index('GCSE Maths') + 'OK') if 'GCSE Maths' in R[4].rows else first
check('missing: OK is My Subjects, not installed', r.t[:1] == ['My Subjects'] and 'Not installed' in r.t, r.t)
r = Run('rearrange', NONE, 'DOWN ' * R[4].rows.index('GCSE Maths') + 'OK OK') if 'GCSE Maths' in R[4].rows else first
check('... OK there: how it gets there', any('CGGCSE.CGP' in x for x in r.t), r.t)

#--- 3. every tool by its name
def typed(n): return re.sub(' +', ' ', re.sub('[^a-z ]', ' ', n.lower())).strip()
NAMES = sorted(n for n in TOOLS.values() if len(typed(n)) > 3 and re.fullmatch('[A-Za-z ,:%-]+', n))
OWN = []
for n, r in zip(NAMES, go([(typed(n), THERE) for n in NAMES])):
    if not tools(r): OWN.append((n, r.rows[:3]))
    check('names: ' + n, n in tools(r) or (not tools(r) and r.rows), r.rows[:6])
check('names: A-level maths has its own for few of them', len(OWN) <= 20, OWN)
if VERB: print('own:', OWN)

#--- 4. under what
for w, over in (('subject', ['My Subjects']), ('rearrange', ['Solver']), ('hcf', ['GCD(,)']), ('factorise', ['factor()']), ('statistics', ['Statistics']), ('equation', ['Equation']),
                ('angle', ['Angle']), ('display', ['Display']), ('probability', None), ('spreadsheet', ['Spreadsheet'])):
    r = Run(w, THERE)
    at = min([k for k, i in enumerate(r.ids) if i in TOOLS], default=99)
    check('under: ' + w, at > 0 and all(o in [x.split('(')[0] + ('(' + x.split('(')[1] if '(' in x else '') for x in r.rows[:at]] for o in over or []), r.rows[:6])
    check('... two at most: ' + w, len(tools(r)) <= 2, tools(r))

#--- 5. loose
for w in ('triangle', 'curve', 'gradient', 'ratio', 'vectors', 'histogram', 'venn diagram', 'time', 'number', 'solve', 'integrate', 'two forces', 'moments', 'fraction'):
    for env in (THERE, NONE):
        r = Run(w, env)
        check('loose: %s%s' % (w, '' if env is THERE else ', without the file'), not tools(r) and 'GCSE Maths' not in r.rows and r.rows, r.rows[:6])

#--- 6. the A-level lists
L = set()
for l in open('edxsearch_words.txt', encoding='utf8'):
    if l[0] != '#' and l.strip(): L |= {w.strip().lower() for w in l.lstrip('?').split(' | ', 2)[1].split(';')}
for l in open('edxsearch_aqa.txt', encoding='latin-1'): L.add(l.split('\t')[0].lower())
L = sorted(w for w in L if re.fullmatch('[a-z ]+', w))
check('lists: they were read', len(L) > 900, len(L))
A, B = go([(w, NONE) for w in L]), go([(w, THERE) for w in L])
for w, a, b in zip(L, A, B):
    ga, gb = maths(a), maths(b)
    check('lists: ' + w, ga == gb and b.ids[:min(5, len(gb))] == gb[:5] and a.ids[:min(5, len(ga))] == ga[:5], (a.rows[:7], b.rows[:7]))

#--- 7. Calculate's search; the + off
for w in ('approx', 'integral'):
    r = Run(w, THERE, app='calc', start='1 SHIFT CATALOG')
    check("Calculate's Catalog is as it was: " + w, not tools(r) and r.rows, r.rows[:6])
r = Run('rearrange', THERE, start='0')
check("Question over HOME: rearrange, behind its own", CS in r.rows and not r.ids[0] in TOOLS, r.rows[:6])
check('... OK opens it', Run('rearrange', THERE, 'DOWN ' * r.rows.index(CS) + 'OK' if CS in r.rows else '', start='0').t[:1] == [CS])
r = Run('rearrange', dict(THERE, SIM_VANILLA='1'))
check('the + off: nothing of GCSE Maths', not any('GCSE' in x or 'Subject' in x for x in r.t), r.t)

print('passed %d of %d' % (passed, total))
