#!/usr/bin/env python3
"""V200COUNTRY: System > Country: International, Portugal, United Kingdom, United States, as OS 02.20 has them.
    tests/v200countrytest.py [-v]       COST_SIM=path: another build
1. HOME, the Catalog and System > Country (switching too) in each country as the real OS: the frames are Casio's, so
   they are not in the repo (ref/v200country, tests/README.md); without them this part is not counted;
2. what each country's HOME and Catalog hold, from the code's own log: no app or item lost, UK as it was;
3. the setting: an old CG100P.CFG stays on United Kingdom, a new one takes the OS's country, what is chosen is kept
   and is the OS's too, an OS that is not known keeps it for itself;
4. CG100+'s own on HOME (Question, Recent, search, the place kept) in every country;
5. the calculator's build in the emulator: a new install takes the OS's country, and a country and a language chosen in
   CG100+ are the OS's after its RAM is lost (os_save_due).
Prints 'passed N of M'."""
import hashlib, io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from ref_index import skip
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
VERB = '-v' in sys.argv
CTRY = 'int pt uk us'.split()
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


def run(keys, **env):
    """the last frame and the log, from HOME with CG100+'s own on; X=None takes X out"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_HOMEQ='0')
    for k, v in env.items():
        if v is None: e.pop(k, None)
        else: e[k] = v
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e, cwd='../sim')
    return p.stdout, p.stderr.decode('latin-1')


def pic(ppm): return np.asarray(Image.open(io.BytesIO(ppm)).convert('RGB')).astype(int)


# 1. the real OS's frames
REF = 'ref/v200country'


def same(c, case):
    ppm, _ = run(case, SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0', SIM_COUNTRY=c, SIM_TEXTLOG=None)
    a, b = pic(ppm), np.asarray(Image.open('%s/%s/%s.png' % (REF, c, hashlib.md5(case.encode()).hexdigest()[:12])).convert('RGB')).astype(int)
    d = np.abs(a - b).max(2) > 24
    d[42:200, 346:354] = False              # a list's scroll bar (as v200langtest)
    d[:, 378:384] = False
    k = case.split() or ['HOME']
    if k[0] in ('LEFT', 'RIGHT', 'UP', 'DOWN', 'PGUP', 'PGDOWN') or k[-1] == 'HOME': d[24:216, 370:384] = False    # HOME's
    return not d.any()


if os.path.exists(REF + '/cases.txt'):
    jobs = [tuple(l.rstrip('\n').split('|')) for l in open(REF + '/cases.txt')]
    with ThreadPoolExecutor(12) as ex:
        for (c, case), ok in zip(jobs, ex.map(lambda j: same(*j), jobs)):
            check('as the OS, %s: %s' % (c, case), ok)
elif not skip('v200country', 1456):
    check('the real OS\'s frames: %s' % REF, False)

# 2. HOME's keys: the app each opens
KEYS = '1 2 3 4 5 6 7 8 9 XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR'.split()
UK = ['Calculate', 'Equation', 'Distribution', 'Statistics', 'Graph&Table', 'Num Ineq', 'Recursion', 'Conic Graphs',
      '3D Graph', 'Dyna Graph', 'Spreadsheet', 'Database', 'Python', 'Base-N', 'Financial', 'Geometry', 'Prob Sim', 'Memory',
      'System', 'Exam Mode', 'E-CON5']
ORDER = {'uk': UK,
         'int': ['Calculate', 'Statistics', 'Distribution', 'Spreadsheet', 'Graph&Table', 'Dyna Graph', 'Conic Graphs', '3D Graph',
                 'Recursion', 'Equation', 'Num Ineq', 'Python', 'Base-N', 'Financial', 'Geometry', 'Database', 'Prob Sim', 'E-CON5',
                 'Memory', 'System', 'Exam Mode'],
         'us': ['Calculate', 'Graph&Table', 'Statistics', 'Equation', 'Recursion', 'Dyna Graph', 'Distribution', 'Num Ineq',
                'Base-N', 'Conic Graphs', 'Spreadsheet', 'Geometry', 'Financial', '3D Graph', 'Prob Sim', 'Python', 'Database',
                'System', 'Memory', 'Exam Mode', 'E-CON5']}
ORDER['pt'] = ORDER['int']
src = open('../src/home.c').read()
rows = [[int(x) for x in r.split(',') if x.strip()] for r in re.findall(r'^    \{ ([\d, ]+)\},\s+/\* (?:International, Portugal|United)', src, re.M)]
check('home.c has the two orders, each app once', len(rows) == 2 and all(sorted(r) == list(range(21)) for r in rows), rows)
if len(rows) == 2:
    check('International\'s order', [UK[i] for i in rows[0]] == ORDER['int'], [UK[i] for i in rows[0]])
    check('United States\' order', [UK[i] for i in rows[1]] == ORDER['us'], [UK[i] for i in rows[1]])


# (System opened by its key shows the country: the key, the page and the badge agree)
def sysk(c): return KEYS[ORDER[c].index('System')]


NAMES = dict(zip(CTRY, ('International', 'Portugal', 'United Kingdom', 'United States')))
texts = lambda log: re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log[log.rfind('KEY '):], re.M)
for c in CTRY:
    t = texts(run(sysk(c) + ' DOWN DOWN DOWN OK', SIM_COUNTRY=c)[1])
    check('System > Country, %s' % c, NAMES[c] in t, t)


def store(d, **o):
    return dict(SIM_STORE=d, **o)


def country(st, **o):
    """the country CG100+ starts in: the System key that opens System, and the row's words"""
    for c in ('uk', 'us', 'int'):
        t = texts(run(sysk(c) + ' DOWN DOWN DOWN OK', **store(st, **o))[1])
        n = [x for x in t if x in NAMES.values()]
        if n: return n[0]


# 3. the setting
with tempfile.TemporaryDirectory() as tmp:
    for c in CTRY:
        st = tmp + '/new' + c; os.mkdir(st)
        check('a new CG100+ takes the OS\'s country, %s' % c, country(st, SIM_OSCOUNTRY=c) == NAMES[c])
        run('1 SETTINGS 1 2 HOME', **store(st, SIM_OSCOUNTRY=c))        # (something saved)
        check('... after a restart too, %s' % c, country(st, SIM_OSCOUNTRY=c) == NAMES[c])
    check('... and follows the OS\'s when that is changed outside', country(tmp + '/newint', SIM_OSCOUNTRY='us') == NAMES['us'])
    # an owner's file from before 2.0.0
    enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
    enum = enum[:enum.index('SI_COUNT')]
    enum = [x.split('=')[0].strip() for x in enum[enum.rindex('{') + 1:].split(',')]
    st = tmp + '/old'; os.mkdir(st)
    run('1 SETTINGS 1 2 HOME', **store(st))
    cfg = bytearray(open(st + '/CG100P.CFG', 'rb').read()[:96])       # (V200STOP: a second part since, for the 81st value on)
    n = enum.index('SI_LANG')               # as 1.x wrote it: the values before this one
    cfg[5] = n
    cfg[12 + n:-4] = bytes(len(cfg) - 4 - 12 - n)
    x = 0x5a
    for b in cfg[:-4]: x = (x * 31 + b) & 0xffffffff
    cfg[-4:] = x.to_bytes(4, 'little')
    old = bytes(cfg)
    for c in ('int', 'us'):
        open(st + '/CG100P.CFG', 'wb').write(old)
        check('an updater\'s HOME follows the OS too, on %s' % c, country(st, SIM_OSCOUNTRY=c) == NAMES[c])
        run('1 SETTINGS 1 2 HOME', **store(st, SIM_OSCOUNTRY=c))
        check('... after the file is written again', country(st, SIM_OSCOUNTRY=c) == NAMES[c])
    open(st + '/CG100P.CFG', 'wb').write(old)
    check('... United Kingdom where the OS\'s cannot be read', country(st, SIM_OSCOUNTRY='none') == NAMES['uk'])
    open(st + '/CG100P.CFG', 'wb').write(old)
    run(sysk('int') + ' DOWN DOWN DOWN OK OK 4 HOME', **store(st, SIM_OSCOUNTRY='int'))
    check('... until another is chosen', country(st, SIM_OSCOUNTRY='us') == NAMES['us'])
    # chosen here, and the calculator restarted before the OS saved it (its word is the old one): still the chosen one
    st = tmp + '/keep'; os.mkdir(st)
    run(sysk('uk') + ' DOWN DOWN DOWN OK OK 1 HOME', **store(st, SIM_OSCOUNTRY='uk'))
    check('chosen, then a restart before the OS saved it', country(st, SIM_OSCOUNTRY='uk') == NAMES['int'])
    check('... and a change in the OS after that is followed', country(st, SIM_OSCOUNTRY='us') == NAMES['us'])
    # an OS whose country cannot be read
    st = tmp + '/none'; os.mkdir(st)
    check('an OS that is not known: United Kingdom', country(st, SIM_OSCOUNTRY='none') == NAMES['uk'])
    for i, c in enumerate(CTRY):
        run('%s DOWN DOWN DOWN OK OK %d HOME' % (sysk('uk' if i == 0 else CTRY[i - 1]), i + 1), **store(st, SIM_OSCOUNTRY='none'))
        check('... %s chosen there is kept' % c, country(st, SIM_OSCOUNTRY='none') == NAMES[c])

# 4. CG100+'s own
uk = pic(run('', SIM_VANILLA='1')[0])
check('no country named: the United Kingdom', (uk == pic(run('', SIM_VANILLA='1', SIM_COUNTRY='uk')[0])).all())
for c in CTRY:
    k = KEYS[ORDER[c].index('Statistics')]
    a = pic(run(k + ' HOME', SIM_COUNTRY=c)[0])
    b = pic(run(' '.join(['RIGHT'] * ORDER[c].index('Statistics')), SIM_COUNTRY=c)[0])
    check('back from an app, it is lit, %s' % c, (a == b).all())
    t = texts(run(k + ' HOME HOME', SIM_COUNTRY=c)[1])
    check('Recent, %s' % c, 'Recent' in t and 'Statistics' in t, t)
    # (Question's cell is after Casio's 21: it moves none of them, and keeps its letter)
    q, v = pic(run('', SIM_COUNTRY=c, SIM_HOMEQ='1')[0]), pic(run('', SIM_COUNTRY=c, SIM_HOMEQ='0')[0])
    check('Question on HOME moves no app, %s' % c, (q[:, :380] == v[:, :380]).all())
    t = texts(run('ALPHA 7', SIM_COUNTRY=c, SIM_HOMEQ='1')[1])
    check('... and ALPHA M opens it, %s' % c, 'Question' in t, t)
ALPHA = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
lists = {}
for c in CTRY:
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_COUNTRY=c, SIM_SEARCHLOG='1')
    for w in ('EQUATION', 'MATRIX', 'PORTUGAL'):
        p = subprocess.run([SIM, 'HOME', 'CATALOG'] + [ALPHA[x] for x in w], capture_output=True, timeout=60, env=e, cwd='../sim')
        s = [l for l in p.stderr.decode('latin-1').split('\n') if l.startswith('SEARCH ')]
        lists[c, w] = s[-1].rsplit(':', 1)[1].split() if s else None
for w in ('EQUATION', 'MATRIX', 'PORTUGAL'):
    check('the search finds the same in every country: ' + w, lists['uk', w] and all(lists[c, w] == lists['uk', w] for c in CTRY), lists)
# the Catalog's own Algebra and Calculus stay in every country
for c in CTRY:
    a, b = texts(run('1 CATALOG', SIM_COUNTRY=c)[1]), texts(run('1 CATALOG', SIM_COUNTRY='uk')[1])
    check('CG100+\'s own Catalog groups, %s' % c, [x for x in a if x in ('Algebra', 'Calculus')] == [x for x in b if x in ('Algebra', 'Calculus')])

# the first off after a change is the OS's own, once
with tempfile.TemporaryDirectory() as st:
    cfgat = lambda i: open(st + '/CG100P.CFG', 'rb').read()[12 + i]
    run('TAN DOWN DOWN DOWN OK OK 4 HOME', **store(st, SIM_COUNTRY=None, SIM_OSCOUNTRY='uk'))
    check('a country chosen: the OS has it to save', cfgat(enum.index('SI_OSSAVE')) == 1)
    run('SHIFT AC', **store(st, SIM_OSCOUNTRY='us'))
    check('... saved by one off', cfgat(enum.index('SI_OSSAVE')) == 0)
    run('COS DOWN DOWN DOWN OK OK 4 HOME', **store(st, SIM_OSCOUNTRY='us'))
    check('the same one again: nothing to save', cfgat(enum.index('SI_OSSAVE')) == 0)

# 5. the real chain in the emulator
sys.path.insert(0, HERE)
import emustore
import v101emu as E
if E.missing() or not os.path.exists(E.NORMAL):
    print('not checked in the emulator: no %s' % ', '.join(E.missing() or [E.NORMAL]))
else:
    E.WORK += '-country'
    E.build()
    os.makedirs(E.WORK + '/shots', exist_ok=True)
    first = emustore.stored(E.NORMAL, uk=False)
    WORD = {'int': 0, 'pt': 7, 'uk': 2, 'us': 4}
    pick = lambda n, row=3: ['LPAR', 'wait=1500'] + ['DOWN', 'wait=300'] * row + ['OK', 'wait=800', 'OK', 'wait=800', str(n), 'wait=1000', 'HOME', 'wait=1500']
    peek = lambda o, a: [int(x.replace(' ', ''), 16) for x in re.findall(r'peek %s ((?:[0-9a-f]{2} ){4})' % a, o)]
    C, L = 'peek=FD801428:4', 'peek=FD801418:4'

    def fresh(c):
        st, sh = '%s/%s.state' % (E.WORK, c), lambda n: E.shot('%s-%s' % (c, n))
        o = E.drv('load=' + first, *(pick(CTRY.index(c) + 1) if c != 'int' else []), C, 'launch=CGOS.g3a',
                  'wait=2000', *E.TOUR_START_OFF, 'shot=' + sh('home'), 'save=' + st, C)
        return o, sh('home')

    def lost(name, keys):
        """from the new International one: keys, an off, and a cold start of the OS from its flash"""
        fl = '%s/%s.flash' % (E.WORK, name)
        E.drv('load=%s/int.state' % E.WORK, *keys, 'SHIFT', 'press=AC', 'wait=8000', 'saveflash=' + fl)
        o = E.drv('boot', 'wait=2500', C, L, 'launch=CGOS.g3a', 'wait=2500', 'shot=' + E.shot(name), flash=fl)
        os.remove(fl)
        return o, E.shot(name)
    with ThreadPoolExecutor(4) as ex:
        got = dict(zip(CTRY, ex.map(fresh, CTRY)))
        LEAVE = ['TOOLS', 'wait=500', 'EXE', 'wait=3000', 'HOME', 'wait=1500']
        jobs = {'us-inside': pick(4), 'us-outside': pick(4) + LEAVE, 'spanish': pick(2, 2)}
        after = dict(zip(jobs, ex.map(lambda k: lost(k, jobs[k]), jobs)))
    for c in CTRY:
        o, p = got[c]
        check('emulator: a new install, the OS on %s' % c, peek(o, 'FD801428') == [WORD[c]] * 2, o[-300:])
        a = np.asarray(Image.open(p).convert('RGB')).astype(int) if os.path.exists(p) else None
        b = pic(run('', SIM_COUNTRY=c)[0])
        # (Casio's frame starts 4 rows down on the emulator's screen; the battery and the scroll bar aside)
        n = -1 if a is None else int((np.abs(a[4:] - b[:212]).max(2) > 24)[:, 24:376].sum())
        check('emulator: its HOME is %s\'s' % c, n == 0, n)
    for n in ('us-inside', 'us-outside'):
        o, p = after[n]
        check('emulator: %s, still United States after the RAM is lost' % n, peek(o, 'FD801428') == [4], o[-300:])
        check('emulator: ... and in CG100+', E.same(p, got['us'][1]))
    check('emulator: Spanish, still after the RAM is lost', peek(after['spanish'][0], 'FD801418') == [2], after['spanish'][0][-300:])
print('passed %d of %d' % (passed, total))
