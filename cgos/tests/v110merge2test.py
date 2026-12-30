#!/usr/bin/env python3
"""V110MERGE2: v110merge (v103power, v110search, v110daily, v110files) merged with main's v110learn (Database >
Formulae). What the merge had to join, checked (REPORT-v110merge2.md):

1. Source: catalog.c keeps both sides' rows (v110learn's five Formulae rows, then v110files' two CSV rows, last);
   HOME's search opens a Formulae row in Database (db_preset(3, row), as its other Database rows open), Calculate's
   search opens it where it is (screen_open); mkpacked.py's zlib set is the union of both sides', and
   packed_assets.c is exactly what mkpacked.py makes from the merged inputs (not hand-merged).
2. HOME's search finds the formula sheets, the unit circle and the exact values by their own words, its EXE opens
   each page, BACK comes back to the list, HOME goes HOME as from any Database row; the words that must not list
   them (VALUES keeps its four rows first, EXACT and CIRCLE none) as on main.
3. The novice from HOME: CATALOG UNIT CIRCLE, EXE, 150 EXE: sin = 1/2 and "S: only sin is +".
4. Database: + on its four rows in order (Periodic Table, Constants, My files, Formulae), My files with
   v110files' line, Formulae from the menu; HOME's search MY FILES and CSV (v110files) still there.
5. Help has both sides' parts (v110daily's "Every app", v110learn's Formulae line).

    tests/v110merge2test.py [-v]"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
CG = os.path.dirname(HERE)
SIM = os.path.join(CG, 'sim', 'build', 'sim')
V = '-v' in sys.argv
passed = failed = 0
def check(name, ok, info=''):
    global passed, failed
    if ok: passed += 1
    else: failed += 1
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else info))

src = open('perfbench.py').read().split('\nSIM = ')[0]
ns = {'__file__': os.path.abspath('perfbench.py')}
exec(compile(src, 'perfbench.py', 'exec'), ns)
WORD = ns['W']
def keys_of(k): return re.sub(r'\{([^}]*)\}', lambda m: WORD(m.group(1)), k)
def run(keys, app='os', **env):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_COST', 'SIM_SEARCHLOG', 'SIM_SLOW'): e.pop(k, None)
    e.update(SIM_APP=app, SIM_TEXTLOG='1')
    e.update({k: v for k, v in env.items() if v is not None})
    p = subprocess.run([SIM] + keys_of(keys).split(), capture_output=True, timeout=120, env=e)
    segs = []
    for part in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1')):
        segs.append([(int(m.group(1)), int(m.group(2)), m.group(3)) for m in re.finditer(r'TEXT (-?\d+) (-?\d+) (.*)', part)])
    return hashlib.md5(p.stdout).hexdigest(), segs
texts = lambda seg: [t for x, y, t in seg]
rows = lambda seg: [t for t in texts(seg) if not t.startswith(('Search', 'CATALOG', 'HOME', 'UK'))]

#--- 1. source --------------------------------------------------------------------------------------------------
cat = open(os.path.join(CG, 'src', 'catalog.c')).read()
labels = re.findall(r'^    \{ "([^"]+)", "', cat[cat.index('screens[] = {'):cat.index('#define SCREENS_ALL')], re.M)
edx = ['Statistical Tables  Formulae', 'Large Data Set  Formulae', 'Statistics in Words  Formulae']      # only with Edexcel: NSCREENS leaves them out
tail = ['Formulae  Database', 'Must Know  Formulae', 'GCSE Formulae  Database', 'Unit Circle  Database',
        'Exact Values  Database', 'Save as CSV  My files', 'Open a CSV  My files', 'Units  Calculate',         # (V210UNITS)
        'Check My Working  TOOLS', 'Check Many Lines  My Files']          # (V210CHECK: the last)
check("source: catalog.c's screens end with v110learn's five rows, then v110files' two; after them only Edexcel's three, which NSCREENS leaves out",
      labels[-13:] == tail + edx and '#define NSCREENS (SCREENS_ALL - (screens_tables ? 0 : 3))' in cat, labels[-13:])
check("source: Calculate's search opens a Formulae row where it is (screen_open: SC_LEARN)",
      'case SC_LEARN: return sc->a ? learn_open(sc->a - 1) : learn_run();' in cat)
check("source: HOME's search opens it in Database (db_preset(3, row), home_open_app(11))",
      'if(sc->kind == SC_LEARN) { db_preset(3, sc->a); return home_open_app(11); }' in cat)
db = open(os.path.join(CG, 'src', 'database.c')).read()
check('source: Database opens a preset Formulae row (what 3) and resets its menu scroll',
      "what == 3 ? (arg > 0 ? learn_open(arg - 1) : learn_run())" in db and 'menu_sel = menu_top = 0;' in db)
mk = open(os.path.join(CG, 'tools', 'mkpacked.py')).read()
m = re.search(r"^ZLIB = \{([^}]*)\}", mk, re.M)
zset = set(re.findall(r"'(\w+)'", m.group(1))) if m else set()
LEARN = {'stat_tabs', 'eq_tabs', 'ps_icons', 'dist_icons', 'mem_icons', 'ps_tabs', 'sheet_tabs', 'eq_icons', 'recur_tabs'}
MERGE = {'home_sel', 'stat_tabs', 'eq_tabs', 'mem_icons', 'ps_tabs', 'sheet_tabs', 'recur_tabs', 'dist_tail', 'dist_poptail'}
check("source: mkpacked.py's zlib images are both sides' (v110learn's and v110merge's), 12", zset == LEARN | MERGE and len(zset) == 12, sorted(zset))
with tempfile.TemporaryDirectory() as td:
    os.makedirs(os.path.join(td, 'tools')); os.makedirs(os.path.join(td, 'src'))
    for f in os.listdir(os.path.join(CG, 'tools')):
        if f.endswith('.py'): shutil.copy(os.path.join(CG, 'tools', f), os.path.join(td, 'tools', f))
    os.symlink(os.path.join(CG, 'assets'), os.path.join(td, 'assets'))
    p = subprocess.run([sys.executable, os.path.join(td, 'tools', 'mkpacked.py')], capture_output=True, cwd=td)
    made = open(os.path.join(td, 'src', 'packed_assets.c')).read() if p.returncode == 0 else ''
check('source: packed_assets.c is exactly mkpacked.py\'s output from the merged inputs',
      made and made == open(os.path.join(CG, 'src', 'packed_assets.c')).read(), p.stderr.decode()[-300:])

#--- 2. HOME's search ---------------------------------------------------------------------------------------------
# (query, the row, where it is in the list, the page's title EXE opens)
Q = [('formula', 'Formulae  Database', 1, 'Formulae'),
     ('formulae booklet', 'Formulae  Database', 0, 'Formulae'),
     ('formula sheet', 'Formulae  Database', 0, 'Formulae'),
     ('unit circle', 'Unit Circle  Database', 0, 'Unit Circle'),
     ('cast', 'Unit Circle  Database', 0, 'Unit Circle'),
     ('exact values', 'Exact Values  Database', 0, 'Exact Values'),
     ('gcse', 'GCSE Formulae  Database', 1, 'GCSE: Formulae'),
     ('must know', 'Must Know  Formulae', 0, 'A-level: Must Know')]
def one(q):
    query, label, at, title = q
    k = 'HOME CATALOG {%s}' % query
    _, s = run(k)
    _, o = run(k + ' DOWN' * at + ' EXE')
    _, b = run(k + ' DOWN' * at + ' EXE BACK')
    h1, _ = run(k + ' DOWN' * at + ' EXE HOME')
    return rows(s[-1]), texts(o[-1]), texts(b[-1]), h1
with ThreadPoolExecutor(16) as ex:
    got = list(ex.map(one, Q))
    h_iron = ex.submit(run, 'HOME CATALOG {iron} EXE HOME').result()[0]
for (query, label, at, title), (r, opened, back, hh) in zip(Q, got):
    check('HOME search %s: %s is row %d' % (query.upper(), label, at + 1), len(r) > at and r[at] == label, r[:4])
    check('  EXE opens %s' % title, title in opened[:3], opened[:4])
    check('  BACK: the list again, %s lit' % label, ('Search: ' + query.upper()) in ''.join(back) and label in back, back[:4])
    check('  HOME: HOME, as from a Periodic Table row', hh == h_iron)
_, s = run('HOME CATALOG {values}')
check("HOME search VALUES: main's four rows first, Exact Values 5th",
      rows(s[-1])[:5] == ['meanval()  Mean Value of f', 'rmsval()  RMS Value of f', 'Abs()  Absolute Value', 'Range  Graph Solve', 'Exact Values  Database'], rows(s[-1]))
FIVE = ('Formulae', 'Must Know', 'GCSE Formulae', 'Unit Circle', 'Exact Values')
for q in ('exact', 'circle', 'iterative formula', 'surd'):
    _, s = run('HOME CATALOG {%s}' % q)
    check('HOME search %s: none of the five rows' % q.upper(), rows(s[-1]) and not any(t.startswith(FIVE) for t in rows(s[-1])), rows(s[-1]))
_, s = run('SHIFT CATALOG {unit circle} EXE', app='calc')
check("Calculate's SHIFT CATALOG UNIT CIRCLE EXE: the unit circle", 'Unit Circle' in texts(s[-1])[:3], texts(s[-1])[:4])
for q, title in (('formulae booklet', 'Formulae'), ('exact values', 'Exact Values')):
    _, s = run('SHIFT CATALOG {%s} EXE' % q, app='calc')
    check("Calculate's SHIFT CATALOG %s EXE: %s" % (q.upper(), title), title in texts(s[-1])[:3], texts(s[-1])[:4])

#--- 3. the novice from HOME ----------------------------------------------------------------------------------------
_, s = run('HOME CATALOG {unit circle} EXE 1 5 0 EXE')
t = texts(s[-1])
DEG, TH = '\\x9c', '\\xe6G'          # (TEXTLOG's escapes: the degree sign, theta)
check('novice: HOME CATALOG UNIT CIRCLE EXE 150 EXE: theta=150, sin\'s angles 30 and 150, S: only sin is +',
      any(l.startswith(TH + '=150' + DEG + '=') for l in t) and t[t.index('sin ' + TH + '=') + 2].replace('\\x9c', DEG) == '30' + DEG + ', 150' + DEG and 'S: only sin is +' in t, t)

#--- 4. Database ---------------------------------------------------------------------------------------------------
h0, s0 = run('SQRT')
_, s = run('SQRT DOWN DOWN DOWN')
at = {t: y for x, y, t in s[-1]}
check('Database + on: My files 3rd, Formulae 4th (DOWN x3 scrolls one row: My files at y 110, Formulae lit at 158)',
      at.get('My files') == 110 and at.get('Formulae') == 158 and [t for t in texts(s0[-1]) if t == 'My files'], s[-1])
hv, _ = run('SQRT', SIM_VANILLA='1')
check("Database + on is not + off's screen (its 4th row gives it the lists' scroll bar)", h0 != hv)
_, s = run('SQRT DOWN DOWN DOWN OK')
check('Database > Formulae (DOWN x3 OK): its five rows', 'Formulae' in texts(s[-1]) and 'Exact Values' in texts(s[-1]), texts(s[-1]))
_, s = run('SQRT DOWN DOWN EXE')
check("Database > My files: v110files' line (tables saved in an app)", any('Tables saved in an app' in x for x in texts(s[-1])), texts(s[-1]))
_, s = run('SQRT UP', SIM_VANILLA='1')
check('Database + off: no Formulae, no 4th row', not any('Formulae' in x for seg in s for x in texts(seg)))
_, s = run('HOME CATALOG {my files} EXE')
check('HOME search MY FILES EXE: My files', 'My files' in texts(s[-1])[:2], texts(s[-1])[:3])
_, s = run('HOME CATALOG {csv}')
check('HOME search CSV: Save as CSV, Open a CSV first', rows(s[-1])[:2] == ['Save as CSV  My files', 'Open a CSV  My files'], rows(s[-1]))

#--- 5. Help ---------------------------------------------------------------------------------------------------------
_, s = run('SHIFT TOOLS OK' + ' RIGHT' * 30, app='calc', SIM_HELP='1')
allt = [x for seg in s for x in texts(seg)]
check("Help: v110learn's Formulae line", any('Formulae: AQA' in x for x in allt))
check("Help: v110daily's Every app part", any('Every App' in x for x in allt))

print('v110merge2test: passed %d of %d' % (passed, passed + failed))
