#!/usr/bin/env python3
"""V200SELFTEST: the self-test on the emulated calculator: Casio's OS, the loader and the real CGOS.g3a with its parts, in the hands of
somebody who has files, variables, a history, a dark theme and another country (v200selftest.py is the simulator's half).

1. good     every screen as expected; the storage byte for byte as it is after a look at the page without a run (of CG100+'s own file of
            variables: all but the battery diary and the times, which every start adds to)
2. AC       held at 30 places of that run: it says where it stopped, and the storage is as before
3. battery  taken out in the middle: a cold start, and the storage is as before
4. fault    the same source with a wrong sign in Num Ineq and a crash in Spreadsheet, built here: it names Num Ineq, keeps its picture, and
            says after the crash that CG100+ ended in Spreadsheet
5. full     that build with no room in the storage: the result is shown all the same, nothing of the user's is lost
6. cable    put in during a run: it stops and says so
7. OS 02.00 twice, without Further Maths and without others (all of it is too much for its storage): no screen is wrong (V200SELFTEST found 288 names of the Catalog read from the wrong place there: osfont.c, os_rom)
8. parts    without Physics, and with giac's file: what needs Physics is named as that, nothing is called wrong
    python3 tests/v200selftestemu.py [-v] [part ...]
PRIVATE: the emulator's states are Casio's. Prints 'passed N of M'."""
import json, os, re, shutil, struct, subprocess, sys, time
import scratch
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
for d in (os.environ.get('CG_REAL_EMU'), os.path.expanduser('~/dev/casio-cg100-v200real/emu_go')):      # (its USB host: as v200screenemu)
    if d and os.path.exists(d + '/usb.go'):
        os.environ['CG_EMU_GO'] = d
        break
import emustore                                                                 # noqa: E402
import partfiles                                                                # noqa: E402
import usbemu                                                                   # noqa: E402
import v101emu as E                                                             # noqa: E402
VERB = '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if a[0] != '-']
W = os.path.join(HERE, 'out', 'v200selftest')                                   # (a worktree's own; the fault's build stays there)
F200 = os.environ.get('CG_V200_FLASH', os.path.expanduser('~/dev/cg100/v200kinfix/flash-200.bin'))
G3A = os.path.abspath('../CGOS.g3a')
CHECKS = re.findall(r'^\{ "((?:[^"\\]|\\.)*)", \w+, "((?:[^"\\]|\\.)*)" \},', open('../src/selftest_checks.inc').read(), re.M)
SCREENS = sum(k.count('@') for n, k in CHECKS)
PLACES = 30
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:600]), flush=True)


def want(part): return not ONLY or part in ONLY
def tmp(name): return scratch.path(name)
def drv(state, *steps, flash=None):
    s = [x for y in steps for x in y.split(' ') if x]
    p = subprocess.run([emustore.driver('v101boot_emu'), flash or emustore.FLASH, *(['load=' + state] if state else []), *s], capture_output=True, timeout=3000)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


OPEN = 'CATALOG wait=700 MUL SQUARE RPAR EXP wait=900 OK wait=1500 '             # HOME's search: SELF (each country has its own order of apps)
START = OPEN + 'hold=OK:60 '
MARK = 'until=8c7fd000:00000000:%d wait=3000 '                                  # (strun.c's mark: gone when a run is over)
LEAVE = 'HOME wait=700 HOME wait=1000 TOOLS wait=800 1 wait=2500 HOME wait=2000 '       # to Casio's HOME, where the storage can be read
TO_LOG = lambda d: MARK % 200 + 'shot=%s.png BACK wait=1200 ' % d + LEAVE + 'all=%s ' % d

# somebody's calculator --------------------------------------------------------------------------------------------------------------
MINE = {'NOTES.txt': b'my notes\n' * 40, 'hello.py': b'print("hello")\n', 'DATA.csv': b'1,2\n3,4\n', 'ODD.bin': bytes(range(256)) * 9 + b'x'}


def user(g3a, fill=False, parts=None):
    """CG100+'s HOME there, a state: International, files, a sum in the history, a variable, a graph, a program, a dark theme"""
    d = tmp('mine')
    os.makedirs(d, exist_ok=True)
    for n, b in MINE.items():
        if not os.path.exists(d + '/' + n): open(d + '/' + n, 'wb').write(b)
    puts, more = ['put=%s/%s:%s' % (d, n, n) for n in MINE], []
    if fill:                                                                    # until nothing goes in any more
        for k, size in (('A', 1 << 20), ('B', 1 << 17), ('C', 1 << 14), ('D', 1 << 11)):
            open(d + '/' + k, 'wb').write(os.urandom(256) * (size // 256))
        more = [*LEAVE.split(), *('put=%s/%s:%s%d.bin' % (d, k, k, i) for k, n in (('A', 16), ('B', 8), ('C', 8), ('D', 8)) for i in range(n)), 'launch=CGOS.g3a', 'wait=4000']   # (its settings are saved by then)
    s = emustore.stored(g3a, uk=False, parts=parts is None)
    puts += parts or []
    keys = ('1 wait=700 1 2 MUL 3 EXE wait=700 5 SQUARE EXE wait=700 HOME wait=900 5 wait=900 XTT POW 3 EXE wait=900 HOME wait=900 '
            'CATALOG wait=700 DIV SIN SQUARE 7 SQUARE wait=900 OK wait=1200 OK wait=1200 DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK wait=1500 HOME wait=6000')
    return emustore.after(s, *puts, 'launch=CGOS.g3a', 'wait=2000', *E.TOUR_START_OFF, *keys.split(), *more)


def records(b):
    """CG100P.VAR without the diary and the times (vars.c: T_BATLOG, T_TLOG)"""
    r, at = {}, 16
    n, = struct.unpack('<I', b[8:12])
    while at + 6 <= min(len(b), 16 + n):
        tag, idx, size = struct.unpack('<BBI', b[at:at + 6])
        if tag not in (11, 12): r[tag, idx, len(r)] = b[at + 6:at + 6 + size]
        at += 6 + size
    return r


def files(d):
    r = {}
    for p, _, fs in os.walk(d):
        for f in fs:
            n = os.path.relpath(os.path.join(p, f), d)
            b = open(os.path.join(p, f), 'rb').read()
            r[n] = records(b) if n in ('CG100P.VAR', 'CG100P.VA2') and b[:4] == b'CGVR' else b
    return r


def differ(a, b, but=()): return sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n) and n not in but)
def log_of(d): return open(d + '/CG100T.LOG').read() if os.path.exists(d + '/CG100T.LOG') else ''
def first(d): return log_of(d).split('--')[0].split('\n')[3:]


# the build with faults ----------------------------------------------------------------------------------------------------------------
def fault_build():
    root, stage = os.path.abspath('../..'), os.path.join(W, 'fault')
    os.makedirs(stage + '/cgos', exist_ok=True)
    for a, b in (('lib/', 'lib/'), ('tools/', 'tools/'), *(('cgos/%s/' % d, 'cgos/%s/' % d) for d in ('src', 'stub', 'assets', 'tools', 'giac', 'mpy', 'mpy129', 'numpy'))):
        subprocess.run(['rsync', '-a', '--checksum', '--delete', '--exclude', 'numineq.c', '--exclude', 'sheet.c', root + '/' + a, stage + '/' + b], check=True)
    for f in ('cgos/CMakeLists.txt', 'cgos/parts-info.json', 'build.sh'): shutil.copy2(root + '/' + f, stage + '/' + f)
    for f, old, new in (('numineq.c', 'rel_text[4] = { ">", "<"', 'rel_text[4] = { "<", "<"'),
                        ('sheet.c', 'os_next_t sheet_run(void)\n{\n', 'os_next_t sheet_run(void)\n{\n    __asm__ volatile(".word 0x0000");\n')):
        s = open('../src/' + f).read()
        assert old in s, f
        s, p = s.replace(old, new), stage + '/cgos/src/' + f
        if not os.path.exists(p) or open(p).read() != s: open(p, 'w').write(s)
    sums = W + '/sums.h'
    subprocess.run([sys.executable, root + '/tools/selftest-sums.py', 'cgos', sums], check=True, stdout=subprocess.DEVNULL)
    p = subprocess.run([stage + '/build.sh', 'cgos'], env=dict(os.environ, CG_NO_GIAC='1', CG_SELFTEST_SUMS=sums), capture_output=True, text=True)
    if p.returncode: print('the build with the faults failed:', p.stdout[-1500:], p.stderr[-1500:])
    return stage + '/cgos/CGOS.g3a' if p.returncode == 0 else None


miss = E.missing() + [p for p in (E.EMU_GO + '/usb.go', G3A, F200) if not os.path.exists(p)]
if miss:
    print('not run: missing', *miss)
    print('v200selftestemu: passed 0 of 1')
    sys.exit(1)
os.makedirs(W, exist_ok=True)
ex = ThreadPoolExecutor(int(os.environ.get('CG_EMU_JOBS', '8')))
bad_build = ex.submit(fault_build) if want('fault') or want('full') else None
usb = ex.submit(usbemu.build, W)
ME = user(G3A)
ctl = ex.submit(lambda: drv(ME, OPEN + 'BACK wait=700 BACK wait=700 BACK wait=700 ' + LEAVE + 'all=' + tmp('ctl')))

# 1 -------------------------------------------------------------------------------------------------------------------------------------
places = [tmp('at%02d.state' % i) for i in range(PLACES)]
if want('good') or want('AC') or want('battery') or want('cable'):
    t = time.time()
    steps = ''.join('wait=%d save=%s ' % (500 if not i else 2700 + 37 * i % 200, p) for i, p in enumerate(places))
    good = ex.submit(lambda: drv(ME, START + steps + TO_LOG(tmp('good'))))


# (its storage is the 4.7 MB one, and all the parts don't fit in it: with too little left Calculate can't keep its history, an error that the
# self-test tells. So twice, each time without other parts; those that are still being made stay out, as in an installer: parts-info.json, "listed")
OUT_200 = {'200': {'.CGFURTH.CGP'}, '200b': {'.CGDOCS.CGP', '.CGCAS.CGP', '.CGDIFF.CGP', '.CGGCSE.CGP', '.CGAPPS.CGP'}}       # (V210TEX: Geometry too: CGFONT.CGP is 112 KB larger)


def on_200(name):
    out = tmp(name)
    made = {f for f, i in json.load(open('../parts-info.json'))['parts'].items() if not i.get('listed', True)}
    puts = ['put=%s:%s' % f for f in partfiles.of(G3A) if f[1] not in made | OUT_200[name]]
    keys = 'boot wait=2000 put=%s:mpm.bin %s put=%s:CGOS.g3a launch=CGOS.g3a wait=2500 %s wait=1000 ' % (E.MPM, ' '.join(puts), G3A, ' '.join(E.TOUR_START_OFF))
    return usbemu.drv(usb.result(), W, F200, keys + START + 'wait=200000 own=%s.png:%s' % (out, usbemu.symbol('../build-cg/cgos', '_gint_vram')))      # (its display is black in the emulator)


def some_parts():
    d = tmp('parts')
    st = user(G3A, parts=['put=%s:%s' % f for f in partfiles.of(G3A) if f[1] != '.CGPHYS.CGP'] + ['put=%s:.CGGIAC.CGP' % partfiles.GIAC_FILE])
    return drv(st, START + TO_LOG(d))


less = ex.submit(some_parts) if want('parts') and os.path.exists(partfiles.GIAC_FILE) else None
if want('parts') and not less: check('parts: giac has been built (tools/build-giac.sh)', False)
old = {n: ex.submit(on_200, n) for n in OUT_200} if want('200') else {}
if bad_build:
    BAD = bad_build.result()
    check('the build with the faults is made', BAD)


def faults(fill):
    st, d = user(BAD, fill), tmp('full' if fill else 'fault')
    crash = drv(st, START + 'wait=120000 shot=%s-crash.png save=%s.state' % (d, d))
    # its crash screen (it has been there for more than 20 s: stall.c has nothing to say to that): AC, and CG100+ once more from the loader's list
    return crash + drv(d + '.state', 'AC wait=6000 shot=%s-after.png EXE wait=6000 shot=%s.png BACK wait=1200 shot=%s-kept.png BACK wait=1200 BACK wait=1200 ' % (d, d, d) + LEAVE + 'ls=* all=%s' % d)


jobs = {k: ex.submit(faults, k == 'full') for k in ('fault', 'full') if want(k) and BAD} if bad_build else {}
said = ctl.result()
before = files(tmp('ctl'))
check('the calculator has its files', set(MINE) <= set(before) and all(before[n][:len(b)] == b for n, b in MINE.items()) and 'CG100P.VAR' in before, (sorted(before), said[-400:]))
OURS = ('CG100T.LOG',)
if want('good'):
    said = good.result()
    after = files(tmp('good'))
    check('good: all %d screens as expected' % SCREENS, first(tmp('good'))[:1] == ['All %d screens are as expected.' % SCREENS], (first(tmp('good')), said[-300:]))
    check('good: the page says it', os.path.exists(tmp('good') + '.png'))
    check('good: the build and the OS are named', re.search(r'\nCG100\+ \d+\.\d+\.\d+ \S+-g?[0-9a-f]{7}\S*\nOS 02\.20\.', log_of(tmp('good'))), log_of(tmp('good'))[:300])
    lines = [l for l in log_of(tmp('good')).split('\n') if re.match(r'\d+ .*: as expected, (\d+)/\1, \d+\.\d\d s, \d+ \d+, 0$', l)]
    check('good: a line for each check, its time and memory', len(lines) == len(CHECKS), (len(lines), log_of(tmp('good'))[-300:]))
    check('good: the battery before and after', re.search(r'\nbattery \d+, then \d+;', log_of(tmp('good'))))
    check('good: the log is text the installer can send', log_of(tmp('good')).startswith('CG100T.LOG 1\n') and log_of(tmp('good')).count('\n== ') == 1 and len(log_of(tmp('good'))) < 24576)
    check('good: nothing else in the storage is different', differ(before, after, OURS) == [], differ(before, after, OURS))

# 2, 3, 6 -------------------------------------------------------------------------------------------------------------------------------
if want('AC') or want('battery') or want('cable'): good.result()
if want('AC'):
    def ac(i):
        d = tmp('ac%02d' % i)
        # (a loaded state has the key scanner and the clock as after the OS's start, until CG100+ starts again: past the next check's)
        return drv(places[i], 'wait=%d hold=AC:%d ' % (3000 + 53 * i, 900 if i % 3 else 1500) + TO_LOG(d))
    r = list(ex.map(ac, range(PLACES)))
    seen = []
    for i in range(PLACES):
        d = tmp('ac%02d' % i)
        m = re.search(r'\nStopped with AC after (\d+) of %d checks\.' % len(CHECKS), log_of(d))
        seen.append(int(m[1]) if m else -1)
        check('AC at %d: it stopped there, no check is called wrong' % i, m and '\n- ' not in log_of(d), (first(d), r[i][-300:]))
        check('AC at %d: the storage is as before' % i, before and differ(before, files(d), OURS) == [], differ(before, files(d), OURS))
    check('AC: from the first check to the last ones', seen == sorted(seen) and seen[0] <= 8 and seen[-1] > 0.8 * len(CHECKS), seen)
if want('battery'):
    for i in (3, 14, 25):
        f, d = tmp('flash%d' % i), tmp('bat%d' % i)
        s = drv(places[i], 'saveflash=' + f)
        s += drv(None, 'boot wait=3000 home all=' + d, flash=f)
        check('battery out at %d: the storage is as before' % i, differ(before, files(d), OURS) == [], (differ(before, files(d), OURS), s[-300:]))
if want('cable'):
    d = tmp('cable')
    s = usbemu.drv(usb.result(), W, emustore.FLASH, 'load=%s wait=3000 cable=1 wait=3000 panel=%s.png cable=0 wait=3000 save=%s.state' % (places[9], d, d))
    s += drv(d + '.state', 'BACK wait=1200 BACK wait=1200 ' + LEAVE + 'all=' + d)
    check('cable: it stops and says so', re.search(r'\nStopped by the USB cable after \d+ of', log_of(d)), (first(d), s[-300:]))
    check('cable: the storage is as before', differ(before, files(d), OURS) == [], differ(before, files(d), OURS))
    d = tmp('cablein')
    s = drv(ME, OPEN + 'save=%s.state' % d)
    s += usbemu.drv(usb.result(), W, emustore.FLASH, 'load=%s.state wait=1000 cable=1 wait=2000 hold=OK:60 wait=8000 panel=%s.png cable=0 wait=2000 save=%s.state' % (d, d, d))
    s += drv(d + '.state', 'BACK wait=1200 BACK wait=1200 BACK wait=1200 shot=%s-back.png ' % d + LEAVE + 'all=' + d)
    check('cable in already: Start does not begin', files(d) and 'CG100T.LOG' not in files(d) and os.path.exists(d + '.png'), (sorted(files(d)), s[-300:]))

# 4, 5 ----------------------------------------------------------------------------------------------------------------------------------
if 'fault' in jobs:
    s, d = jobs['fault'].result(), tmp('fault')
    f, now = first(d), files(d)
    named = [l for l in f if l.startswith('- ')]
    check('fault: Num Ineq is named, and only it and Spreadsheet', named == ['- Num Ineq: Selftest 1', '- Spreadsheet: CG100+ ended here'], (f, s[-500:]))
    k = [n for n, _ in CHECKS].index('Spreadsheet')
    check('fault: it says that CG100+ ended, and where', 'CG100+ ended after %d of %d checks.' % (k + 1, len(CHECKS)) in f, f)
    p = d + '/My files/Selftest 1.png'
    check('fault: the picture is kept, 396 x 224', os.path.exists(p) and Image.open(p).size == (396, 224), sorted(now))
    check('fault: the crash is in the error log', b'Illegal instruction' in now.get('CG100P.LOG', b''), now.get('CG100P.LOG', b'')[:200])
    check('fault: and nothing else is, though its screen waited', now.get('CG100P.LOG', b'').count(b'\n== ') == 1, now.get('CG100P.LOG', b''))
    now = {n: before.get(n, b) if re.match(r'\.?CG\w*\.(CGP|g3a)$', n) else b for n, b in now.items()}   # (this build's own files)
    check('fault: nothing else is different', differ(before, now, OURS + ('CG100P.LOG', 'My files/Selftest 1.png')) == [], differ(before, now, OURS))
    if os.path.exists(p): shutil.copy(p, W + '/wrong.png')
if 'full' in jobs:
    s, d = jobs['full'].result(), tmp('full')
    now = files(d)
    a, b = (np.asarray(Image.open(tmp(x) + '-kept.png').convert('L')).astype(int) for x in ('full', 'fault')) if 'fault' in jobs else (np.zeros(1), np.ones(1) * 99)
    check('full: it says that the result was not kept (a crash once: the box had no picture yet)', (abs(a - b) > 60).mean() > 0.1, 'the same screen as with room')
    check('full: the storage was full', 'A0.bin' in now and len(now) > 10, (sorted(now), s[-900:]))
    check('full: the files are as they were', all(now.get(n, b'')[:len(b)] == b for n, b in MINE.items()), [n for n in MINE if n not in now])
    check('full: the fillers too', all(b == b[:256] * (len(b) // 256) for n, b in now.items() if re.match(r'[ABCD]\d+\.bin', n)))
    check('full: no half picture is left', not any(n.startswith('My files') and not b for n, b in now.items()), sorted(now))
    a, b = (np.asarray(Image.open(tmp(x) + '.png').convert('RGB')) for x in ('full', 'fault')) if 'fault' in jobs else (0, 0)
    check('full: the result is shown', 'fault' not in jobs or (a[:86] == b[:86]).all(), 'other first lines')

# 8 -------------------------------------------------------------------------------------------------------------------------------------
if less:
    s, d = less.result(), tmp('parts')
    named = [l for l in first(d) if l.startswith('- ')]
    check('parts: what needs Physics is said as that, nothing is called wrong', not named and any(re.match(r"\d+ checks need a part that isn't installed\.", l) for l in first(d)), (first(d), s[-300:]))
    lines = [l for l in log_of(d).split('\n') if ": a part isn't installed, " in l]
    check('parts: the log has which', any(': '.join(('Physics', "a part isn't installed")) in l for l in lines) and len(lines) <= 12, lines)
    check('parts: the rest is as expected', re.match(r'\d+ of %d screens' % SCREENS, first(d)[0]) and log_of(d).count(': as expected, ') == len(CHECKS) - len(lines), first(d))
    check('parts: no picture', not [n for n in files(d) if 'Selftest' in n], sorted(files(d)))
    check('parts: giac was there', os.path.exists(d + '/.CGGIAC.CGP') and not os.path.exists(d + '/.CGPHYS.CGP'))

# 7 -------------------------------------------------------------------------------------------------------------------------------------
def lines_200(png):
    """its page: "253 of 261 screens are as expected.", "4 checks need a part that isn't installed.", the time, the build, the OS. A check with another
    screen or an error has a line that begins with "- " there: (how many lines, which of them are such)"""
    if not os.path.exists(png): return 0, []
    a = np.asarray(Image.open(png).convert('L')).astype(int)
    ink = np.abs(a - int(np.median(a[52:, 12:]))) > 90
    text = [y for y in range(53, 216) if ink[y, 12:380].any()]
    lines = [ink[y:y + 16, 12:24] for y in text if y - 1 not in text and ink[y:y + 16, 12:300].sum() > 100]
    return len(lines), [i for i, l in enumerate(lines) if l.any(1).sum() < 5]


for name, job in old.items():
    s = job.result()
    n, dash = lines_200(tmp(name) + '.png')
    check('02.00, without %s: 5 lines, no wrong screen and no error among them' % ' '.join(sorted(OUT_200[name])), n == 5 and not dash, (s[-300:], n, dash))
for n in ('good', '200', '200b', 'cable', 'cablein', 'cablein-back', 'fault', 'fault-crash', 'fault-after', 'full', 'full-crash', 'ac10'):
    if os.path.exists(tmp(n) + '.png'): shutil.copy(tmp(n) + '.png', W + '/%s.png' % n)
print('v200selftestemu: passed %d of %d' % (passed, total))
sys.exit(passed != total)
