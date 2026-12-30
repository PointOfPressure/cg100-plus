#!/usr/bin/env python3
"""V200CORE: CG100+ with some of its parts not installed (SIM_NOPART; docs/ARCHITECTURE.md): the lists and searches leave out what needs
them, a saved Exam Board of GCSE counts as AQA until its part is there again, one plain line says what isn't installed, and what doesn't
need them is as before. The files themselves are partstest.py's. Prints 'passed N of M'."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sciplay import LET
SIM = HERE + '/../sim/build/sim'
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400] if not ok else ''))
MATHS, PYTHON, SCI, GCSE, CS, DISC, APP2, DOCS, UNITS = 'cas,solve,formula,qbig', 'python,pyplus,numpy', 'bio,chem,phys', 'gcse', 'cs', 'disc', 'apps', 'docs', 'units'
FURTH = 'furth'
ALL = ','.join((MATHS, FURTH, PYTHON, SCI, GCSE, CS, DISC, 'diff', APP2, DOCS, UNITS, 'sci'))
def run(keys, no='', board=0, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_BOARD=str(board), **env)
    if env.get('SIM_STORE'): e.pop('SIM_BOARD')
    if no: e['SIM_NOPART'] = no
    p = subprocess.run([SIM] + (keys.split() if isinstance(keys, str) else keys), capture_output=True, timeout=120, env=e)
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), p.stderr.decode('latin-1'))
    last = re.split(r'(?:^|\n)KEY ', log)[-1]
    return dict(rc=p.returncode, img=p.stdout, t=[l.split(' ', 3)[3] for l in last.split('\n') if re.match('(TEXT|MATH) ', l) and len(l.split(' ', 3)) == 4])
find = lambda w: ['HOME', 'CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()]
j = lambda r: ' | '.join(r['t'])

#--- GCSE Maths: Exam Board
ROW = 'HOME 1 SETTINGS UP UP UP UP UP UP UP '
def shown(r): return next((r['t'][i + 1] for i, x in enumerate(r['t'][:-1]) if x == 'Exam Board'), None)
boards = lambda r: [x for x in r['t'] if x in ('AQA', 'Edexcel', 'GCSE')]
for what, no in (('GCSE Maths', GCSE), ('A-level Maths', MATHS)):
    check('%s not installed: Exam Board GCSE counts as AQA' % what, shown(run(ROW, no, 2)) == 'AQA' and shown(run(ROW, '', 2)) == 'GCSE')
    check('... Edexcel stays Edexcel', shown(run(ROW, no, 1)) == 'Edexcel')
    if no == MATHS:                         # (a tick and nothing to choose until its part is there)
        check('... My Subjects and the welcome tour say so, with no list', all(r['t'][1:3] == ['A-level Maths', 'Not installed'] and not boards(r) for r in (run(ROW + 'EXE EXE', no), run('RIGHT RIGHT RIGHT RIGHT RIGHT DOWN OK', no, SIM_ONBOARD='1'))))
    else:
        check('... its list and the welcome tour have the other two', boards(run(ROW + 'EXE EXE', no))[-2:] == ['AQA', 'Edexcel'] == boards(run('RIGHT RIGHT RIGHT RIGHT RIGHT DOWN OK', no, SIM_ONBOARD='1'))[-2:])
    check('... and all is as with AQA', all(run(k, no, 2)['img'] == run(k, no, 0)['img'] for k in ('HOME SQRT', 'HOME 1 5 EXE SHIFT FORMAT UP', ROW)))
with tempfile.TemporaryDirectory() as st:
    DROP = 'OK 1 OK UP OK '                   # (Not taken: the last row of a subject's boards)
    run(ROW + 'EXE ' + DROP + 'DOWN ' + DROP + 'UP UP OK OK BACK HOME', SIM_STORE=st)      # (GCSE Maths and no A-level maths)
    r = run(ROW + 'DOWN DOWN EXE BACK HOME', GCSE, SIM_STORE=st)        # (another setting is changed while it is away: the file is written)
    check('GCSE was chosen, its part taken away: AQA', shown(run(ROW, GCSE, SIM_STORE=st)) == 'AQA')
    check('... put back: GCSE again', shown(run(ROW, SIM_STORE=st)) == 'GCSE')
r = run(find('TAGGED'), GCSE, 2)
check('GCSE Maths not installed: the search has none of its rows', 'No Match' in r['t'], j(r))

#--- A-level Maths: the symbolic commands, Question's types, the formula forms
GONE = {'SOLVE': ('solve()', 'dsolve()'), 'FACTOR': ('factor()', 'factorthm()'), 'EXPAND': ('expand()', 'Binomial  Expansions'), 'INTEGRAL': ('By Parts', 'By Substitution'),
        'NEWTON': ('Newton-Raphson',), 'TRAPEZIUM': ('Trapezium Rule',), 'QUADRATIC': ('Discriminant',), 'PROJECTILE': ('Projectiles  Solve', 'Further: Projectile')}
for w, names in GONE.items():
    a, b = run(find(w)), run(find(w), MATHS)
    check('%s: found with it' % w, any(x.startswith(n) for n in names for x in a['t']), j(a))
    check('%s: not without it' % w, b['rc'] == 0 and not any(x.startswith(n) for n in names for x in b['t']), j(b))
for w in ('STATISTICS', 'BINOMIAL PROB', 'PYTHON', 'ANGLE', 'SPEED OF LIGHT'):
    a, b = run(find(w)), run(find(w), MATHS)
    check('%s: still found' % w, b['t'][:1] == a['t'][:1] and 'No Match' not in b['t'], j(b))
r = run('HOME 1 CATALOG UP UP', MATHS)
check('its Catalog menus go when nothing in them is left', 'Calculus' not in r['t'] and 'Calculus' in run('HOME 1 CATALOG UP UP')['t'], j(r))
r = run('HOME 1 CATALOG UP UP OK OK', MATHS)      # (Algebra > Trigonometry)
check('... what is not of the symbolic maths stays', any(x.startswith('sec x') for x in r['t']) and not any(x.startswith(('expand', 'factor', 'simplify')) for x in r['t']), j(r))
r = run('HOME 1 XTT SQUARE SHIFT LPAR 9 EXE', MATHS)
check('an equation in Calculate: said', "Can't open A-level Maths:" in r['t'] and "It isn't installed" in r['t'], j(r))
r = run('HOME 1 XTT SQUARE SHIFT LPAR 9 EXE BACK AC 1 PLUS 2 EXE', MATHS)
check('... and a sum after it is right', r['rc'] == 0 and '3' in r['t'], j(r))
for k in ('HOME 1 5 PLUS 2 EXE', 'HOME 1 SHIFT SQUARE 1 2 EXE', 'HOME 1 SIN 3 0 EXE FORMAT', 'HOME 1 1 FRAC 3 EXE FORMAT'):
    check('%s: as with it' % k, run(k, MATHS)['img'] == run(k)['img'])

#--- Python: its editor works, running a script says it
r = run('HOME POW NEXTTAB', PYTHON)
check('Python not installed: said', "Can't open Python" in r['t'] and "It isn't installed" in r['t'], j(r))
check('... and the editor is as before', run('HOME POW 1 2 3', PYTHON)['img'] == run('HOME POW 1 2 3')['img'])

#--- Computer Science: its icon on HOME, the search, Base-N's TOOLS
a, b = run('UP'), run('UP', CS)
check('Computer Science not installed: not on HOME', 'Comp Science' in a['t'] and 'Comp Science' not in b['t'] and 'Science' in b['t'], j(b))
for w, name in (('TURING', 'Turing Machine'), ('HASH TABLE', 'Hash Table'), ('COMPUTER SCIENCE', 'Computer Science'), ('STATE MACHINE', 'Finite State Machine')):
    a, b = run(find(w)), run(find(w), CS)
    check('%s: in the search with it, not without' % w, any(name in x for x in a['t'][1:]) and b['rc'] == 0 and not any((name in x or 'Computer Science' in x or 'Comp Science' in x) and not x.endswith('  My Subjects') for x in b['t'][1:]), j(b))       # (the subject itself is found: My Subjects says it isn't installed)
bn = 'HOME SQUARE TOOLS'
a, b = run(bn), run(bn, CS)
check("Base-N's tools: said", 'Computer Science' in a['t'] and "Can't open Computer Science" in ' '.join(b['t']) and "It isn't installed" in b['t'], j(a) + ' / ' + j(b))

#--- Discrete: Solve a Question's last row of the Further types, the searches; it is on Computer Science's screens, so it goes with that part too
Q = lambda w: ['HOME', '0'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()]
for w, name in (('KRUSKAL', 'Minimum Spanning Tree'), ('ROUTE INSPECTION', 'Route Inspection'), ('SIMPLEX', 'Simplex Algorithm')):
    for no in (DISC, CS):
        for where in (find, Q):
            a, b = run(where(w)), run(where(w), no)
            check('%s: there with it, not without %s' % (w, no), any(name in x for x in a['t'][1:]) and b['rc'] == 0 and not any(name in x or 'Discrete' in x for x in b['t'][1:]), j(b))
a, b, c = run('HOME 0 UP'), run('HOME 0 UP', DISC), run('HOME 0 UP', CS)
check("Discrete not installed: not in Question's list", 'Further: Discrete' in a['t'] and not any('Discrete' in x for x in b['t'] + c['t']) and 'Further: Forces and Motion' in b['t'], j(b))
a, b = run(find('TURING')), run(find('TURING'), DISC)
check('... Computer Science without it is as with it', a['img'] == b['img'] and run(find('HASH TABLE') + ['OK'], DISC)['img'] == run(find('HASH TABLE') + ['OK'])['img'])

#--- Slope Field: a row of Equation > Differential Equation and of the search; it works things out with the symbolic maths
DE = 'HOME 2 ' + 'DOWN ' * 9 + 'EXE'
a, b = run(DE), run(DE, 'diff')
check("Slope Field not installed: not in Equation's list", 'Slope Field, Phase Plane' in a['t'] and b['rc'] == 0 and not any('Slope' in x for x in b['t']) and [x for x in a['t'] if 'Slope' not in x] == b['t'], j(b))
check('... the other differential equations are as with it', run(DE + ' EXE', 'diff')['img'] == run(DE + ' EXE')['img'])
for w, name in (('SLOPE FIELD', 'Slope Field'), ('PHASE PLANE', 'Phase Plane')):
    a, b = run(find(w)), run(find(w), 'diff')
    check('%s: in the search with it, not without' % w, any(name in x for x in a['t'][1:]) and b['rc'] == 0 and not any(name in x for x in b['t'][1:]), j(b))
r = run(find('SLOPE FIELD') + ['OK'], MATHS)
check('... without A-level Maths: no crash', r['rc'] == 0, j(r))

#--- Geometry and Financial: apps of Casio's that are in a part of their own (V200KIN173)
for k, name in (('EXP', 'Financial'), ('COMMA', 'Geometry')):
    for van in ({}, {'SIM_VANILLA': '1'}):
        r = run('HOME ' + k, APP2, **van)
        check('%s not installed: said%s' % (name, ', + off too' if van else ''), "Can't open Geometry, Financial" in r['t'] and "It isn't installed" in r['t'], j(r))
        check('... and BACK is HOME again, on its cell', run('HOME %s BACK' % k, APP2, **van)['img'] == run('HOME %s HOME' % k, APP2, **van)['img'])
a, b = run(find('DAYS')), run(find('DAYS'), APP2)
check("Financial's calculations: in the search with it, not without", any('Days and Dates' in x for x in a['t'][1:]) and b['rc'] == 0 and not any('Days and Dates' in x for x in b['t'][1:]), j(b))
check('... the other apps are as with it', all(run(k, APP2)['img'] == run(k)['img'] for k in ('HOME 1 1 PLUS 2 EXE', 'HOME 5', 'HOME 4', 'HOME SQRT', 'HOME COS')))

#--- + on: what needs a part that isn't installed is grey (HOME's cells, the Tools menus); with + off HOME is as Casio's
def ink(keys, no, **env):
    r = run(keys, no, **env)['img']
    return r, run(keys, '', **env)['img']
for what, keys, no in (('Python', 'HOME DOWN DOWN DOWN DOWN', PYTHON), ('Geometry and Financial', 'HOME DOWN DOWN DOWN DOWN', APP2), ('Prob Sim', 'HOME DOWN DOWN DOWN DOWN DOWN', 'prob'),
                       ('E-CON5', 'HOME DOWN DOWN DOWN DOWN DOWN', 'econ'),
                       ('Question', 'HOME DOWN DOWN DOWN DOWN DOWN', MATHS), ("Equation's forms", 'HOME 2 DOWN DOWN DOWN', MATHS), ("Calculate's Tools", 'HOME 1 TOOLS DOWN DOWN DOWN DOWN DOWN', MATHS)):
    a, b = ink(keys, no)
    check('%s: grey without its part' % what, a != b)
    if keys.startswith('HOME DOWN'):
        a, b = ink(keys, no, SIM_VANILLA='1')
        check("... + off: as with it", a == b)

#--- Documents: My files' notes with sums in them (V210DOC)
with tempfile.TemporaryDirectory() as st:
    os.mkdir(st + '/My files')
    open(st + '/My files/Sums.md', 'w').write('# Sums\n\n= u = 5\n= 2u\n')
    L = 'HOME CATALOG 7 MINUS OK '          # (My Files by HOME's search: no Database menu with the + on)
    CAS = dict(SIM_CASHOME='1')             # (the documents are a part of CAS (Experimental), which is off by default)
    a, b = run(L + 'TOOLS', SIM_STORE=st, **CAS), run(L + 'TOOLS', DOCS, SIM_STORE=st, **CAS)
    check('Documents not installed: no New Document in My files', 'New Document' in a['t'] and b['rc'] == 0 and 'New Document' not in b['t'], j(b))
    a, b = run(L + 'OK', SIM_STORE=st, **CAS), run(L + 'OK', DOCS, SIM_STORE=st, **CAS)
    check('... a note with sums is read as its text', '10' in a['t'] and b['rc'] == 0 and 'Sums' in b['t'] and '10' not in b['t'], j(b))
    down = 'HOME 1 1 PLUS 2 EXE TOOLS' + ' DOWN' * 8
    a, b = run(down, **CAS), run(down, DOCS, **CAS)
    check('... Calculate has no Copy to Document', 'Copy to Document' in a['t'] and b['rc'] == 0 and 'Copy to Document' not in b['t'], j(b))

#--- Units in Calculate (V210UNITS)
r = run('HOME 1 5 SHIFT VARIABLE', UNITS)
check('Units not installed: said', "Can't open Units" in r['t'] and "It isn't installed" in r['t'], j(r))
a, b = run('HOME 1 TOOLS UP UP UP UP UP UP'), run('HOME 1 TOOLS UP UP UP UP UP UP', UNITS)
check("... not in Calculate's Tools", 'Units' in a['t'] and 'Units' not in b['t'], j(a) + ' / ' + j(b))
a, b = run(find('UNITS')), run(find('UNITS'), UNITS)
check('... nor in the search', any(x.startswith('Units') for x in a['t'][1:]) and not any(x.startswith('Units') for x in b['t'][1:]), j(a) + ' / ' + j(b))
check('... sums are as with it', run('HOME 1 5 MUL 2 0 EXE', UNITS)['img'] == run('HOME 1 5 MUL 2 0 EXE')['img'])

#--- Casio's apps (V210PACK): the installer puts their file beside the core; without it each says so, and what is the core's stays
CASIO = 'graph,solid,stat,sheet,data,prob'
HAS = dict(zip('2 3 4 5 6 7 8 9 XTT FRAC SQRT SIN'.split(), 'Equation Distribution Statistics Graph NumIneq Recursion Conics 3D Dynamic Spreadsheet Database ProbSim'.split()))
for van in ({}, {'SIM_VANILLA': '1'}):
    off = ', + off too' if van else ''
    with ThreadPoolExecutor(8) as ex:
        for (k, name), r, back, home in zip(HAS.items(), ex.map(lambda k: run('HOME ' + k, CASIO, **van), HAS), ex.map(lambda k: run('HOME %s BACK' % k, CASIO, **van), HAS), ex.map(lambda k: run('HOME %s HOME' % k, '' if van else CASIO, **van), HAS)):
            check('%s without its file: said%s' % (name, off), r['rc'] == 0 and "Can't open Casio's apps" in r['t'] and "It isn't installed" in r['t'], j(r))
            check('... and BACK is HOME again, on its cell', back['img'] == home['img'])
        KEEP = ['HOME', 'HOME 1 5 PLUS 2 EXE', 'HOME 1 SETTINGS', 'HOME 1 CATALOG UP UP UP', 'HOME POW', 'HOME SQUARE', 'HOME EXP', 'HOME COMMA', 'HOME COS', 'HOME TAN'] + ([] if van else ['HOME 0', 'HOME 0 OK', 'HOME CATALOG', 'HOME 1 5 EXE SHIFT FORMAT UP'])
        for k, a, b in zip(KEEP, ex.map(lambda k: run(k, CASIO, **van), KEEP), ex.map(lambda k: run(k, **van), KEEP)):
            check("%s: as with Casio's apps%s" % (k, off), a['rc'] == 0 and (a['t'] == b['t'] if not van and k in ('HOME', 'HOME CATALOG') else a['img'] == b['img']), j(a))      # (+ on: HOME's cells are grey)

#--- what draws the forms of the sciences and of GCSE Maths (V210SCIENGINE): without it they count as not there, nothing says anything, the rest is as with it
FORMS = 'sci'
a, b, c = run('UP', SIM_SUBJ='maths,biology,chemistry,physics,computing,gcse'), run('UP', FORMS, SIM_SUBJ='maths,biology,chemistry,physics,computing,gcse'), run('UP', SCI + ',' + GCSE, SIM_SUBJ='maths,biology,chemistry,physics,computing,gcse')
check("The forms' engine not installed: HOME is as without the four subjects", 'Science' in a['t'] and 'Science' not in b['t'] and 'Comp Science' in b['t'] and b['img'] == c['img'], j(b))
for w, name in (('TITRATION', 'Titration'), ('MITOTIC', 'Mitotic'), ('PHOTON', 'Photon')):
    a, b, c = run(find(w)), run(find(w), FORMS), run(find(w), SCI)
    check('%s: in the search with it, without it what is left without the sciences' % w, any(name in x for x in a['t'][1:]) and b['rc'] == 0 and b['t'] == c['t'] and a['t'] != b['t'], j(b) + ' / ' + j(c))
r = run(find('TAGGED'), FORMS, 2)
check('... none of GCSE Maths', 'No Match' in r['t'], j(r))
a, b, c = run(find('PRACTISE') + ['OK']), run(find('PRACTISE') + ['OK'], FORMS), run(find('PRACTISE') + ['OK'], SCI)
check('... Practise opens, without the sciences', a['img'] != b['img'] == c['img'] and b['rc'] == 0, j(b))
check('... and nothing said a word', not any("Can't open" in x for r in (b, run('UP', FORMS), run(find('TITRATION') + ['OK'], FORMS)) for x in r['t']))
check('... Computer Science, Question and Calculate are as with it', all(run(k, FORMS)['img'] == run(k)['img'] for k in (find('TURING') + ['OK'], 'HOME 0 OK', 'HOME 1 1 PLUS 2 EXE')))
# (a damaged file is partstest.py's: here everything is linked in, and only the stubs of the calculator's build say it)

#--- none of them: the + off is Casio's OS as before; every app opens
WALK = ['HOME', 'HOME 1 5 PLUS 2 EXE', 'HOME 1 SETTINGS', 'HOME 1 CATALOG UP UP UP', 'HOME SQRT', 'HOME 2', 'HOME 5']
with ThreadPoolExecutor(8) as ex:
    for k, a, b in zip(WALK, ex.map(lambda k: run(k, ALL, SIM_VANILLA='1'), WALK), ex.map(lambda k: run(k, SIM_VANILLA='1'), WALK)):
        check('+ off, %s: the same without any part' % k, a['rc'] == 0 and a['img'] == b['img'])
    APPS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'XTT', 'FRAC', 'SQRT', 'POW', 'SQUARE', 'EXP', 'COMMA', 'SIN', 'COS', 'TAN']
    for k, a, b in zip(APPS, ex.map(lambda k: run('HOME ' + k, ALL), APPS), ex.map(lambda k: run('HOME ' + k), APPS)):
        if k in ('EXP', 'COMMA'): continue        # (above)
        if k == 'SQRT': check('Database without its parts: its own rows', a['t'][:3] == b['t'][:3], j(a)); continue
        check('app [%s] opens the same without any part' % k, a['rc'] == 0 and a['img'] == b['img'], j(a))
print('passed %d of %d' % (passed, total))
