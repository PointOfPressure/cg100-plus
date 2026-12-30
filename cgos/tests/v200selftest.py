#!/usr/bin/env python3
"""V200SELFTEST: the self-test (cgos/src/selftest.h), what the simulator can see of it. v200selftestemu.py runs it on the emulated calculator.

1. checks   every key's name is one the player knows, every check compares something, every app and part has one, no two have one name
2. same     every check run twice, at another time and with other settings and files in the storage: the same screens; nothing written
3. page     System > Version > TOOLS and search, Last Result, what is said when it can't run; hidden with the + off and without its part
4. sums     tools/selftest-sums.py: as many checksums as screens, the same in a second run, one that is different names its check
5. picture  the PNG a wrong screen is kept as (selftest.c), against the screen, for every theme's kind of picture
    python3 tests/v200selftest.py [-v]
Prints 'passed N of M'."""
import importlib.util, io, os, re, subprocess, sys
import scratch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
VERB = '-v' in sys.argv
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
SRC = os.path.abspath('../src')
passed = total = 0
spec = importlib.util.spec_from_file_location('sums', '../../tools/selftest-sums.py')
sums = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sums)


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:400]))


def run(keys='', **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1')
    e.update(env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env={k: v for k, v in e.items() if v is not None})
    return p.stdout, p.stderr.decode('latin-1')


def texts(log): return re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log[log.rfind('KEY '):], re.M)
def read(f): return open(os.path.join(SRC, f)).read()


# 1 ------------------------------------------------------------------------------------------------------------------------------
player = read('selftest_player.inc')
table = player[player.index('} const keys[] = {'):player.index('/* A to Z')]
NAMES = set(re.findall(r'\{ "([A-Z0-9]+)", K_', table))
CHECKS = re.findall(r'^\{ "((?:[^"\\]|\\.)*)", (\w+), "((?:[^"\\]|\\.)*)" \},', read('selftest_checks.inc'), re.M)
rows = [l for l in read('selftest_checks.inc').split('\n') if l.strip() and not l.lstrip().startswith('/*')]
check('every row of selftest_checks.inc is read (%d)' % len(CHECKS), len(CHECKS) == len(rows), len(rows))
check('there are 80 or more', len(CHECKS) >= 80, len(CHECKS))
check('no two with one name', len({n for n, f, k in CHECKS}) == len(CHECKS))
KEY = re.compile(r'(?:([A-Z][A-Z0-9]*)(?:\*[1-9]\d*)?|@|~|\\"[A-Za-z0-9.-]+|\'[A-Za-z0-9.-]+|[0-9.][0-9A-Za-z.]*)$')
for n, f, k in CHECKS:
    bad = [w for w in k.split() if not (m := KEY.match(w)) or (m[1] and m[1] not in NAMES)]
    check('%s: its keys' % n, not bad and '@' in k, bad)
    check('%s: its name fits the page' % n, len(n) <= 34)
mark = int(re.search(r'#define ST_MAX (\d+)', read('selftest.h'))[1])
check('the mark has room for all of them', len(CHECKS) <= mark)
keys_said = ' '.join(k for n, f, k in CHECKS)
names = ' '.join(n for n, f, k in CHECKS)
apps = re.search(r'app_names\[APP_COUNT\] = \{(.*?)\};', read('apps.c'), re.S)[1]
OTHER = {'Database': 'Periodic Table', 'Exam Mode': None}      # (not in CG100+)
for a in re.findall(r'"([^"]+)"', apps):
    w = OTHER.get(a, a)
    if w: check('there is a check of %s' % a, w in names, names)
for w in 'Biology|Chemistry|Physics|Computer Science|GCSE Maths|Discrete|polar curve|Python|Financial|3D Graph|a document|pictures|saving|Theme|Full Screen|Large Text|Search|Link'.split('|'):
    check('and of %s' % w, w in names)
# (V210LAND: every part of the installer's list has one that needs it: five of 2.1's had none, and nothing said so)
NEEDS = {'CGMATHS': 'Question: tangent', 'CGFURTH': 'polar curve', 'CGPYTHON': 'Python: typing', 'CGNUMPY': 'Python: numpy', 'CGBIO': 'Biology', 'CGCHEM': 'Chemistry', 'CGFORMS': 'Chemistry', 'CGPHYS': 'Physics',
         'CGGCSE': 'GCSE Maths', 'CGCS': 'Computer Science', 'CGVN': 'Vietnamese: school pages', 'CGDISC': 'Discrete', 'CGAPPS': 'Geometry', 'CGDIFF': 'Slope Field', 'CGUNITS': 'Calculate: units',
         'CGTEST': 'System: Version', 'CGPRACT': 'Practise', 'CGDOCS': 'CAS', 'CGCAS': 'CAS', 'CGSHOW': 'Show Me', 'CGNOTES': 'My files: text',
         'CGCASIO': 'Statistics', 'CGECON': 'E-CON5'}
for p in __import__('json').load(open('../parts-info.json'))['parts']:
    if p == '.CGPY194.CGP': continue         # (the + off's Python, which no calculator runs)
    w = NEEDS.get(p[1:-4])              # (.CGNAME.CGP)
    check('the part %s has a check' % p, w and w in names, w)
check('and Check My Working', 'Check My Working' in names)
check('none goes to Exam Mode', not re.search(r'exam mode', keys_said + names, re.I))

# 2 ------------------------------------------------------------------------------------------------------------------------------
def once(i, **env):
    out = run(SIM_SELFTEST=str(i), SIM_APP=None, SIM_TEXTLOG=None, **env)[0]
    return re.findall(rb'^ST \d+ ([0-9a-f]{8})$', out, re.M)


def cfg():
    """the settings of someone who changed some: made by the simulator, a dark theme and Radian"""
    d = scratch.path('cfg')
    os.makedirs(d, exist_ok=True)
    run('BACK IDLE TAN DOWN DOWN DOWN DOWN EXE DOWN EXE UP EXE IDLE BACK HOME 1 SETTINGS DOWN DOWN EXE DOWN EXE HOME IDLE', SIM_STORE=d, SIM_ONBOARD='1')
    return open(d + '/CG100P.CFG', 'rb').read()


store = scratch.path('store')
os.makedirs(store + '/My files')
open(store + '/My files/Mine.txt', 'w').write('mine')
open(store + '/CG100P.CFG', 'wb').write(cfg())
before = {f: (os.path.getsize(p), os.stat(p).st_mtime_ns) for d, _, fs in os.walk(store) for f in fs for p in [os.path.join(d, f)]}
with ThreadPoolExecutor(8) as ex:
    a = list(ex.map(once, range(len(CHECKS))))
    b = list(ex.map(lambda i: once(i, SIM_STORE=store, TZ='Asia/Tokyo', SIM_OSCOUNTRY='us'), range(len(CHECKS))))
for (n, f, k), x, y in zip(CHECKS, a, b):
    check('%s: all its screens, and the same twice' % n, len(x) == k.count('@') and x == y, (len(x), k.count('@'), x, y))
after = {f: (os.path.getsize(p), os.stat(p).st_mtime_ns) for d, _, fs in os.walk(store) for f in fs for p in [os.path.join(d, f)]}
check('no file of the storage was written, made or deleted', before == after, (before, after))
check('screens differ from one another', len({x for l in a for x in l}) > 0.9 * sum(map(len, a)), len({x for l in a for x in l}))

# 3 ------------------------------------------------------------------------------------------------------------------------------
VERSION = 'TAN DOWN EXE TOOLS'
LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
WORD = lambda w: ' '.join('DOT' if c == ' ' else LETTER[c] for c in w.upper())
SAID = 'CG100+ presses its own keys in every app, and'
check('Version > TOOLS has it, last', texts(run(VERSION)[1])[-1:] == ['Self-test'] or 'Self-test' in texts(run(VERSION)[1]), texts(run(VERSION)[1]))
check('... and opens it', SAID in texts(run(VERSION + ' 5')[1]), texts(run(VERSION + ' 5')[1]))
check('+ off: Casio\'s list', 'Self-test' not in texts(run(VERSION, SIM_VANILLA='1')[1]) and 'OS Update' in texts(run(VERSION, SIM_VANILLA='1')[1]))
check('without its part: not there', 'Self-test' not in texts(run(VERSION, SIM_NOPART='test')[1]) and 'Licence' in texts(run(VERSION, SIM_NOPART='test')[1]))
for w in ('self test', 'selftest', 'self', 'faulty', 'broken', 'diagnostics'):
    t = texts(run('CATALOG ' + WORD(w))[1])
    check('search "%s" lists it' % w, any(x.startswith('Self-test') for x in t), t)
    check('... not with the + off', not any(x.startswith('Self-test') for x in texts(run('CATALOG ' + WORD(w), SIM_VANILLA='1')[1])))
check('search without its part does not', not any(x.startswith('Self-test') for x in texts(run('CATALOG ' + WORD('self test'), SIM_NOPART='test')[1])))
t = texts(run('CATALOG ' + WORD('self') + ' OK')[1])
check('search opens the page', SAID in t, t)
page = texts(run(VERSION + ' 5')[1])
check('no result yet: no Last Result', 'Start' in page and 'Last Result' not in page, page)
t = texts(run(VERSION + ' 5 OK')[1])
check('a build without checksums says so', 'screens to compare with.' in t, t)
st = scratch.path('log')
os.makedirs(st)
LOG = 'CG100T.LOG 1\n\n== 2026-12-25 20:00:00 selftest\n258 of 261 screens are as expected.\n' + ''.join('- Check number %d: Selftest %d\n' % (i, i) for i in range(1, 14)) + 'OS 02.20.0000\n--\nbattery 800, then 790\n'
open(st + '/CG100T.LOG', 'w').write(LOG)
t = texts(run(VERSION + ' 5', SIM_STORE=st)[1])
check('with one: Last Result', 'Last Result' in t, t)
o = run(VERSION + ' 5 DOWN OK', SIM_STORE=st)[1]
t = texts(o)
check('it shows the first record, from its first line', t[1:3] == ['258 of 261 screens are as expected.', '- Check number 1: Selftest 1'], t)
check('... and nothing of the details', not any('battery' in x for x in t))
t = texts(run(VERSION + ' 5 DOWN OK ' + 'DOWN ' * 30, SIM_STORE=st)[1])
check('DOWN goes to its last line and stops', t[-1] == 'OS 02.20.0000' and '- Check number 13: Selftest 13' in t, t)
for name, text in (('empty', ''), ('cut', 'CG100T.LOG 1\n\n== 2026'), ('long', 'CG100T.LOG 1\n\n== x\n' + 'a\n' * 20000), ('not ours', '\xff' * 3000)):
    open(st + '/CG100T.LOG', 'w', encoding='latin-1').write(text)
    out, err = run(VERSION + ' 5 DOWN OK DOWN DOWN BACK BACK', SIM_STORE=st)
    check('a log that is %s: no crash' % name, len(out) > 100000, err[-200:])

# 4 ------------------------------------------------------------------------------------------------------------------------------
W = sums.wanted('..')
check('the tool sees the same checks', [n for n, c in W] == [n for n, f, k in CHECKS])
check('... and as many screens', sum(c for n, c in W) == sum(k.count('@') for n, f, k in CHECKS))
got = [b' '.join(x) for x in a[:5]]
check('its own run gives the same checksums', [b' '.join(b'%08x' % v for v in sums.run_check(SIM, i)) for i in range(5)] == got)
old = [once(i, SIM_OSVER='02.00') for i in range(len(CHECKS))]
diff = [CHECKS[i][0] for i in range(len(CHECKS)) if old[i] != a[i]]
check('OS 02.00: only HOME with its last row, and E-CON5, which its HOME has not, are different', diff == ['E-CON5', 'Link'] or diff == ['Link', 'E-CON5'], diff)

# 5 ------------------------------------------------------------------------------------------------------------------------------
want = {n: i for i, (n, f, k) in enumerate(CHECKS)}
d = scratch.path('png')
os.makedirs(d)
for n in ('Calculate', 'Graph&Table: a graph', 'Theme: the last', 'My files: pictures', '3D Graph', 'Periodic Table', 'Every app, twice'):
    once(want[n], SIM_STDIR=d)
    for look in range(CHECKS[want[n]][2].count('@')):
        f = '%s/%03d-%d' % (d, want[n], look)
        p, q = Image.open(f + '.ppm').convert('RGB'), None
        try: q = Image.open(f + '.png').convert('RGB'); q.load()
        except Exception as x: check('%s, screen %d: a PNG' % (n, look + 1), False, x); continue
        few = len(p.getcolors(1 << 18)) <= 256
        far = max(abs(x - y) for x, y in zip(p.tobytes(), q.tobytes()))
        check('%s, screen %d: its PNG is the screen (%d bytes)' % (n, look + 1, os.path.getsize(f + '.png')), q.size == p.size and far <= (8 if few else 90), (few, far))
        check('... and small', os.path.getsize(f + '.png') < 60000)
print('v200selftest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
