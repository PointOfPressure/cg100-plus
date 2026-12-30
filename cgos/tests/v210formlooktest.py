#!/usr/bin/env python3
"""V210FORMLOOK: the forms in their own look (cgos/src/formview.c, fpic.c; docs/FORMS.md): all of Mechanics in Solve a Question and in the
Formula Solver.
    tests/v210formlooktest.py [-v] [--only look,rows,...]
look   every form, empty, filled in, with long numbers and with minus ones, in six languages and in both letter settings: the simulator says what
       isn't right (CUT: the line over the tabs had to be shortened, OVER: a row's name runs into its value, PIC: a label left out or ink outside
       the drawing's room)
rows   each row has words of its own, a sentence, and every field of the engine is there; each form says what it is, when, and one example
taken  what an empty row is taken as, what is never assumed, directions in words, what is still needed, [DEL] on what to find
tools  What Is This? in lists and forms; BACK out of Tools in every form there is
same   an answer is the engine's own whatever row the cursor is on; 200 openings leave nothing behind
Prints 'passed N of M'."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import scratch, sciplay
A = sys.argv
V, ONLY = '-v' in A, A[A.index('--only') + 1].split(',') if '--only' in A else None
SIM, JOBS = sciplay.SIM, int(os.environ.get('SIM_JOBS', '8'))
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print(('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else why))[:700])
def par(f, xs):
    with ThreadPoolExecutor(JOBS) as ex: return list(ex.map(f, xs))
clean = lambda t: re.sub(r'/\*.*?\*/', '', t, flags=re.S)
TYPES = [t.strip() for t in clean(open('../src/x_solve.h').read()).split('enum { XS_STAT')[1].split('}')[0].split(',')]
TYPES = ['XS_STAT'] + [t for t in TYPES if t]
LOOKS = open('../src/x_look.c').read() + open('../src/x_flook.c').read()
MOVED = sorted({TYPES.index(t) for t in re.findall(r'case (XS_\w+):', LOOKS)})
FORMULA = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 17, 18, 19, 20, 21, 22, 23]        # (x_xlook.c: the Formula Solver's forms for mechanics)
LANGS = ['', 'fr', 'es', 'pt', 'it', 'nl']

def env(**more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update({k: str(v) for k, v in more.items()})
    return e
def forms(script, **more):
    """sim/forms.inc: a form opened as somebody has it, filled in, and then keys"""
    text = '\n'.join('\t'.join(str(w).replace('\n', '\\n') for w in l) for l in script) + '\n'
    p = subprocess.run([SIM], input=text.encode('latin-1'), capture_output=True, timeout=600, env=env(SIM_APP='forms', SIM_TEXTLOG=1, SIM_MATHLOG=1, **more))
    return p.returncode, p.stderr.decode('latin-1')
def shown(engine, n, values, keys, **more):
    put = [('set', i, v) for i, v in sorted(values.items(), key=lambda q: (q[1][:1] != '#', q[0]))]
    return forms([('open', engine, n, 1)] + put + [('show', engine, n, keys)], **more)

from v210forms_cases import CASES
MINE = [c for c in CASES if (c[0] == 1 and c[1] in MOVED or c[0] == 2 and c[1] in FORMULA) and c[2] == 0 and isinstance(c[3], dict) and len(c) < 5]
number = lambda v: re.fullmatch(r'-?\d+(\.\d+)?', v)

def look():
    walk = 'DOWN ' * 16 + 'NEXTTAB ' + 'DOWN ' * 8 + 'FORMAT EXE'
    kinds = [('filled in', lambda v: v), ('long', lambda v: {i: x if x[:1] == '#' or not number(x) else '%.4f' % (float(x) + (.3719 if abs(float(x)) < 1000 else 0)) for i, x in v.items()}),
             ('minus', lambda v: {i: '-' + x if number(x) and x[0] != '-' and x != '0' else x for i, x in v.items()})]
    first = {}
    for c in MINE: first.setdefault(c[:2], c)
    jobs = [(c[0], c[1], {}, 'empty', l, s) for c in first.values() for l in LANGS for s in (0, 1)]
    jobs += [(c[0], c[1], f(c[3]), k, '', s) for c in MINE for k, f in kinds for s in (0, 1)]
    jobs += [(c[0], c[1], c[3], 'filled in', l, s) for c in MINE for l in LANGS[1:] for s in (0, 1)]
    def one(j):
        e = {'SIM_LANG': j[4]} if j[4] else {}
        return shown(j[0], j[1], j[2], walk, SIM_SMOOTHALL=j[5], **e)
    for j, (rc, t) in zip(jobs, par(one, jobs)):
        bad = [l for l in t.split('\n') if l[:5] == 'OVER ' and l[5:] or l[:4] == 'CUT ' and l[4:11] != 'Under 1' and not j[4] or l[:4] == 'PIC ' and int(l.split()[1]) >= 50]
        check('look: %d/%d %s, %s%s: %s' % (j[0], j[1], j[3], j[4] or 'en', ', Smooth Text' * j[5], j[2]), rc == 0 and not bad, (rc, sorted(set(bad))[:6]))

PARTS = ['look', 'rows', 'taken', 'tools', 'same']
for p in PARTS:
    if (not ONLY or p in ONLY) and p in globals(): globals()[p]()
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
