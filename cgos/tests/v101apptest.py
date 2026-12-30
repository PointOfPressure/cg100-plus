#!/usr/bin/env python3
r"""V101FIX item 1: the OS-app hand-off (v1osapp) is gone; HOME's apps that CG100+ doesn't build open its own page.

Sayer, 18 Dec (1.0.1): HOME's Spreadsheet, Geometry, Prob Sim, Conic Graphs, Python and E-CON5 no longer leave
CG100+ for Casio's own app. Spreadsheet and Prob Sim say "Not built yet" (built next, v101sheet / v101probsim);
Exam Mode says "Coming in a future update".
V101SHEET: Spreadsheet is built now (sheet.c): its checks look for the app itself, and BACK stays on its grid.
V110CONIC: Conic Graphs too (conic.c): BACK stays on its Type tab.
V110DYNA: Dyna Graph too (dyna.c): BACK stays on its Function tab.
V110G3D: 3D Graph too (g3d.c): the same.
V110PYTHON: Python too (python.c, mpy/): BACK stays on its file list.
V101PROBSIM: Prob Sim is built now (probsim.c): the same, BACK stays on its list (OS 02.20, cgemu 20 Dec).
This replaces tests/v1osapptest.py (61 cases) and checks the new route, with more cases than it had:

1. sim     each of the nine from its badge key and by the arrows + EXE, extras on and off (SIM_VANILLA): its page
           (the app's name, its line, "HOME or BACK returns."), CG100+ not left
2. back    HOME and BACK from each page come back to CG100+'s HOME with the cursor on the app (the same frame as
           HOME with the arrows on it), extras on and off
3. src     the hand-off is gone from lib/ (cg.h, sys.c), the simulator (cg.h, sim.c) and cgos (main.c, apps.c,
           apps.h); the nine are app_placeholder / app_coming in apps.c; no text says CG100+ opens Casio's apps
           (the welcome tour's first page included); v1osapptest is gone from run.sh's list
    python3 tests/v101apptest.py [-v]"""
import os, re, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SIM = '../sim/build/sim'
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


def sim(keys, extra=None):
    env = dict(os.environ, SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1')
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_PANEL', 'SIM_LOWER', 'SIM_ONBOARD'):
        env.pop(k, None)
    env.update(extra or {})
    p = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=300)
    return p.stdout, p.stderr.decode('latin1')


def last(err):
    i = err.rfind('\nKEY ')
    return err[i:] if i >= 0 else err


def texts(err):
    return [l.split(' ', 3)[3] for l in last(err).splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]


# app: (its place on CG100+'s HOME (UK order), its badge key, its name, its line)
COMING = 'Coming in a future update.'
APPS = {
    'sheet':   (10, 'FRAC',  'Spreadsheet',  None),         # V101SHEET: built (sheet.c)
    'probsim': (16, 'SIN',   'Prob Sim',     None),         # V101PROBSIM: built (probsim.c)
    'geom':    (15, 'COMMA', 'Geometry',     None),         # V110GEOM: built (geom.c)
    'conic':   (7,  '8',     'Conic Graphs', None),         # V110CONIC: built (conic.c, conic_graph.c)
    'python':  (12, 'POW',   'Python',       None),         # V110PYTHON: built (python.c, mpy/)
    'econ':    (20, 'RPAR',  'E-CON5',       None),
    'fin':     (14, 'EXP',   'Financial',    None),         # V110FIN: built (fin.c)
    'dyna':    (9,  'XTT',   'Dyna Graph',   None),         # V110DYNA: built (dyna.c)
    'g3d':     (8,  '9',     '3D Graph',     None),         # V110G3D: built (g3d.c)
}
MODES = {'': {}, '/vanilla': {'SIM_VANILLA': '1'}}


def arrows(i, on):
    return ' '.join(['DOWN'] * (i // 4) + ['RIGHT'] * (i % 4))      # (Question is after Casio's apps)


jobs = {}
for n, (i, k, name, line) in APPS.items():
    for m, env in MODES.items():
        jobs[n + m] = (k, env)
        jobs[n + m + '/arrows'] = (arrows(i, not m) + ' EXE', env)
        jobs[n + m + '/on-it'] = (arrows(i, not m), env)
        jobs[n + m + '/lit'] = (k + ' BACK' if line and not m else arrows(i, not m), env)
        jobs[n + m + '/home'] = (k + ' HOME', env)
        jobs[n + m + '/back'] = (k + ' BACK', env)
        if n == 'geom' and m == '': jobs[n + '/back'], jobs[n] = (k + ' BACK BACK', env), (k + ' BACK', env)     # (the first BACK puts away its question, v200geomboxtest)
with ThreadPoolExecutor(8) as ex:
    res = dict(zip(jobs, ex.map(lambda j: sim(*j), jobs.values())))

# 1. sim: the pages ---------------------------------------------------------------------------------
for n, (i, k, name, line) in APPS.items():
    for m in MODES:
        if n == 'econ' and m: line = COMING         # (built by CG100+ alone: with the + off, the pop-up as ever)
        for how, key in (('', k), ('/arrows', 'arrows + EXE')):
            out, err = res[n + m + how]
            t = texts(err)
            if line is None:        # V101SHEET: built: its own screen, no placeholder page
                check('page %s%s by %s: %s opens (built)' % (n, m, key, name),
                      out and out != res[n + m + '/on-it'][0] and not any('Not built' in x or 'Coming' in x for x in t)
                      and 'LEAVE CG100+' not in err and not re.search(r'^OSAPP ', err, re.M), t)
                continue
            want = [name, line]         # (V200KINFIX: a pop-up over HOME)
            check('page %s%s by %s: %s' % (n, m, key, ' / '.join(want)),
                  all(w in t for w in want) and 'LEAVE CG100+' not in err and not re.search(r'^OSAPP ', err, re.M)
                  and not any('Casio' in x for x in t), t)

# 2. back -------------------------------------------------------------------------------------------
for n, (i, k, name, line) in APPS.items():
    for m in MODES:
        if n == 'econ' and m: line = COMING
        on_it = res[n + m + '/lit'][0]
        for how in ('home', 'back'):
            out, err = res[n + m + '/' + how]
            if line is None and how == 'back' and n != 'econ':      # V101SHEET, V101PROBSIM, V110GEOM, V110CONIC: measured: BACK on the grid / list / drawing does nothing
                check('back %s%s: BACK stays on the %s %s (OS 02.20)' % (n, m, name, {'probsim': 'list', 'geom': 'drawing', 'conic': 'Type tab', 'python': 'file list'}.get(n, 'grid')),
                      out and out == res[n + m][0] and 'LEAVE CG100+' not in err)
                continue
            check('back %s%s: %s returns to CG100+\'s HOME on %s' % (n, m, how.upper(), name),
                  out and out == on_it and 'LEAVE CG100+' not in err)

# 3. src --------------------------------------------------------------------------------------------
def src(p):
    return open(os.path.join(ROOT, p), encoding='utf-8', errors='replace').read()


gone = re.compile(r'cg_osapp|os_handoff|casio_app|CG_OSAPP|SIM_OSAPP|sim_handoff|osapp_slot')
for p in ('lib/cg.h', 'lib/sys.c', 'cgos/sim/cg.h', 'cgos/sim/sim.c', 'cgos/src/main.c', 'cgos/src/apps.c', 'cgos/src/apps.h'):
    hits = [l.strip() for l in src(p).splitlines() if gone.search(l) and 'V101FIX' not in l]
    check('src %s: no hand-off code left' % p, not hits, hits)
appsc = src('cgos/src/apps.c')
stubs = later = set(re.findall(r'^os_next_t (\w+)\(void\) __attribute__\(\(weak\)\);', appsc, re.M))       # (V200KINFIX)
check('src: Prob Sim is built (V101PROBSIM: probsim.c, no stub)', 'probsim_run' not in stubs and 'os_next_t probsim_run(void)' in src('cgos/src/probsim.c') and 'IN_PART(probsim, prob)' in appsc, stubs)
check('src: Spreadsheet is built (V101SHEET: sheet.c, no stub)', 'sheet_run' not in stubs and 'os_next_t sheet_run(void)' in src('cgos/src/sheet.c'), stubs)
check('src: Geometry is built (V110GEOM: geom.c, no stub)', 'geom_run' not in stubs and 'geom_run' not in later and 'os_next_t geom_main(void)' in src('cgos/src/geom.c') and 'return PART_READY(apps, NULL) ? geom_main()' in appsc, later)
check('src: Conic Graphs is built (V110CONIC: conic.c, no stub)', 'conic_run' not in stubs and 'conic_run' not in later and 'os_next_t conic_run(void)' in src('cgos/src/conic.c'), later)
check('src: Dyna Graph is built (V110DYNA: dyna.c, no stub)', 'dyna_run' not in stubs and 'dyna_run' not in later and 'os_next_t dyna_run(void)' in src('cgos/src/dyna.c'), later)
check('src: 3D Graph is built (V110G3D: g3d.c, no stub)', 'g3d_run' not in stubs and 'g3d_run' not in later and 'os_next_t g3d_run(void)' in src('cgos/src/g3d.c'), later)
check('src: Financial is built (V110FIN: fin.c, no stub)', 'fin_run' not in stubs and 'fin_run' not in later and 'os_next_t fin_main(void)' in src('cgos/src/fin.c') and 'return PART_READY(apps, NULL) ? fin_main()' in appsc, later)
check('src: Python is built (V110PYTHON: python.c, no stub)', 'python_run' not in stubs and 'python_run' not in later and 'os_next_t python_run(void)' in src('cgos/src/python.c'), later)
check('src apps.c: Exam Mode is the one not built: app_coming ("Coming in a future update")',
      later == {'exam_run'}, later)
check('src apps.c: the pop-up\'s line, and no page of its own', COMING in appsc and 'app_page' not in appsc and 'HOME or BACK returns' not in appsc)
said = []
for d in ('cgos/src', 'lib'):
    for f in sorted(os.listdir(os.path.join(ROOT, d))):
        if f.endswith(('.c', '.h')) and f != 'packed_assets.c':
            for l in src(d + '/' + f).splitlines():
                for s in re.findall(r'"((?:[^"\\]|\\.)*)"', l.split('/*')[0]):     # the strings shown, not comments
                    if re.search(r"All of Casio's apps|opens? Casio's (own )?app|Leave CG100\+ and open", s):
                        said.append(f + ': ' + s)
check("text: nothing says CG100+ opens Casio's apps (help, catalog, tour)", not said, said)
out, err = sim('', {'SIM_ONBOARD': '1'})
t = texts(err)
check("tour page 1: \"Casio's calculator, plus tools for\" (was \"All of Casio's apps, plus tools for\")",
      any("Casio's calculator, plus tools for" in x for x in t) and not any("All of Casio's apps" in x for x in t), t)
base = open('baseline.txt').read()
check('run.sh: v1osapptest is gone from baseline.txt (this suite replaces it)', not re.search(r'^v1osapptest ', base, re.M)
      and re.search(r'^v101apptest ', base, re.M) is not None)
check('tests: v1osapptest.py and its driver are gone', not os.path.exists('v1osapptest.py') and not os.path.exists('v1osapp_emu'))
print('v101apptest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
