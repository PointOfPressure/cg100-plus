#!/usr/bin/env python3
"""V210SHOW: Show Me on the emulated calculator: Casio's OS, the loader and the real CGOS.g3a with its parts, in the hands of somebody who
has files, variables, a history, a dark theme and another country (v210showtest.py is the simulator's half).

1. played   every lesson by itself to its end: its last screen is the simulator's, pixel for pixel; the storage is byte for byte as after a
            look at its page without starting it (of CG100+'s own file of variables: all but the battery diary and the times)
2. turn     Your Turn, with a wrong key before each right one; the storage as before
3. AC       at 12 places of a lesson: back on the lesson's page, and the storage as before
4. battery  taken out in the middle of a lesson: a cold start, and the storage as before
5. cable    put in during a lesson: it ends; in already: it does not begin
    python3 tests/v210showemu.py [-v] [part ...]
PRIVATE: the emulator's states are Casio's. Prints 'passed N of M'."""
import io, os, re, shutil, struct, subprocess, sys
import scratch
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, '../tools')
for d in (os.environ.get('CG_REAL_EMU'), os.path.expanduser('~/dev/casio-cg100-v200real/emu_go')):      # (its USB host: as v200screenemu)
    if d and os.path.exists(d + '/usb.go'):
        os.environ['CG_EMU_GO'] = d
        break
import emustore                                                                 # noqa: E402
import mklessons                                                                # noqa: E402
import usbemu                                                                   # noqa: E402
import v101emu as E                                                             # noqa: E402
VERB = '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if a[0] != '-']
W = os.path.join(HERE, 'out', 'v210show')
G3A = os.path.abspath('../CGOS.g3a')
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
LESSONS = [l for l in mklessons.lessons() if not l.get('form')]
PLACES = 12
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



OPEN = 'CATALOG wait=700 MUL SIN 9 3 DOT 7 SQUARE wait=900 OK wait=900 '           # HOME's search: SHOW ME
PAGE = lambda i: 'DOWN wait=150 ' * i + 'OK wait=1200 '
START = 'hold=OK:60 wait=4000 '
LEAVE = 'HOME wait=700 HOME wait=1000 TOOLS wait=800 1 wait=2500 HOME wait=2000 '       # to Casio's HOME, where the storage can be read

# somebody's calculator --------------------------------------------------------------------------------------------------------------
MINE = {'NOTES.txt': b'my notes\n' * 40, 'hello.py': b'print("hello")\n', 'DATA.csv': b'1,2\n3,4\n', 'ODD.bin': bytes(range(256)) * 9 + b'x'}



def user():
    """CG100+'s HOME there, a state: International, files, sums in the history, a variable, a graph, a program, a dark theme"""
    d = tmp('mine')
    os.makedirs(d, exist_ok=True)
    for n, b in MINE.items(): open(d + '/' + n, 'wb').write(b)
    keys = ('1 wait=700 1 2 MUL 3 EXE wait=700 5 SQUARE EXE wait=700 HOME wait=900 5 wait=900 XTT POW 3 EXE wait=900 HOME wait=900 '
            'CATALOG wait=700 DIV SIN SQUARE 7 SQUARE wait=900 OK wait=1200 OK wait=1200 DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK wait=1500 HOME wait=6000')
    return emustore.after(emustore.stored(G3A, uk=False), *['put=%s/%s:%s' % (d, n, n) for n in MINE], 'launch=CGOS.g3a', 'wait=2000', *E.TOUR_START_OFF, *keys.split())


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

def pic(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)


def sim(i, keys='PLAY', turn=False):
    """the same lesson in the simulator in the same theme: its last picture, the lesson's keys"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_SHOW='%d%s' % (i, ',turn' if turn else ''), SIM_THEME='21', SIM_SMOOTHTEXT='1', SIM_TEXTSIZE='1', SIM_TEXTLOG='1')          # (a lesson looks as its student has it: both as they come)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    return np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int), re.findall(r'^KEY show ([A-Z0-9]+)$', p.stderr.decode('latin-1'), re.M)


miss = E.missing() + [p for p in (E.EMU_GO + '/usb.go', G3A, SIM) if not os.path.exists(p)]
if miss:
    print('not run: missing', *miss)
    print('v210showemu: passed 0 of 1')
    sys.exit(1)
os.makedirs(W, exist_ok=True)
ex = ThreadPoolExecutor(int(os.environ.get('CG_EMU_JOBS', '8')))
usb = ex.submit(usbemu.build, W) if want('cable') else None
ME = user()
said = drv(ME, OPEN + PAGE(0) + 'shot=%s.png BACK wait=700 BACK wait=700 BACK wait=700 ' % tmp('ctl') + LEAVE + 'all=' + tmp('ctl'))
before = files(tmp('ctl'))
check('the calculator has its files', set(MINE) <= set(before) and all(before[n][:len(b)] == b for n, b in MINE.items()) and 'CG100P.VAR' in before, (sorted(before), said[-400:]))
as_before = lambda name, d, s: check(name + ': the storage is as before', before and differ(before, files(d)) == [], (differ(before, files(d)), s[-300:]))
near = lambda a, b: (abs(a - b).max(2) > 12).sum()                               # (RGB565 made 24 bits in two ways)
same = lambda d, b: near(pic(d + '.png')[4:], b[:-4]) if os.path.exists(d + '.png') else -1      # (the driver's picture begins at the panel's top)

# 1 -------------------------------------------------------------------------------------------------------------------------------------
if want('played'):
    def played(i):
        d = tmp('play%d' % i)
        s = drv(ME, OPEN + PAGE(i) + START + 'PLUS wait=300 PLUS wait=60000 shot=%s.png AC wait=5000 shot=%s-back.png BACK wait=900 ' % (d, d) + LEAVE + 'all=' + d)
        return s, sim(i)
    for i, (l, (s, (want_, _))) in enumerate(zip(LESSONS, ex.map(played, range(len(LESSONS))))):
        d = tmp('play%d' % i)
        if VERB: shutil.copy(d + '-back.png', W), shutil.copy(d + '.png', W), Image.fromarray(want_.astype(np.uint8)).save(W + '/sim%d.png' % i)
        n = same(d, want_)
        check('%s: its last screen is the simulator\'s' % l['title'], n == 0, '%d pixels; %s' % (n, s[-300:]))
        as_before(l['title'], d, s)

    # a question type, from its form with x² typed in it: what is there after the lesson is what was there before
    d, form = tmp('form'), 'CATALOG wait=700 MUL DIV XTT DIV COS 9 8 XTT 6 MINUS DOT 4 9 COS 8 DIV MUL wait=900 OK wait=1200 XTT SQUARE EXE wait=700 '
    n = [i for i, l in enumerate(mklessons.lessons()) if l['form'] == 'XS_STAT'][0]
    s = drv(ME, form + 'shot=%s-was.png TOOLS wait=600 DOWN wait=300 DOWN wait=300 OK wait=1200 ' % d + START + 'PLUS wait=300 PLUS wait=40000 shot=%s.png AC wait=5000 BACK wait=1200 shot=%s-now.png BACK wait=900 ' % (d, d) + LEAVE)
    k = same(d, sim(n)[0])
    check('a question type: its last screen is the simulator\'s', k == 0, '%d pixels; %s' % (k, s[-300:]))
    k = near(pic(d + '-was.png'), pic(d + '-now.png')) if os.path.exists(d + '-now.png') else -1
    check('... and its form as it was', k == 0, k)
    if VERB: [shutil.copy(d + e, W) for e in ('.png', '-was.png', '-now.png')]

# 2 -------------------------------------------------------------------------------------------------------------------------------------
if want('turn'):
    d = tmp('turn')
    keys = sim(0)[1]
    end = sim(0, ' '.join(keys) + ' PAUSE=9000', True)[0]
    s = drv(ME, OPEN + PAGE(0) + 'DOWN wait=300 ' + START + ' '.join('SIN wait=400 %s wait=900' % k for k in keys) + ' wait=9000 shot=%s.png AC wait=5000 BACK wait=900 ' % d + LEAVE + 'all=' + d)
    check('Your Turn: there are keys', len(keys) > 10, keys)
    n = same(d, end)
    check('Your Turn: its last screen is the simulator\'s', n == 0, '%d pixels; %s' % (n, s[-300:]))
    as_before('Your Turn', d, s)

# 3, 4 ----------------------------------------------------------------------------------------------------------------------------------
places = [tmp('at%02d.state' % i) for i in range(PLACES)]
if want('AC') or want('battery') or want('cable'):
    drv(ME, OPEN + PAGE(7) + 'hold=OK:60 ' + ''.join('wait=%d save=%s ' % (300 + 100 * i if i < 3 else 1870 + 37 * i, p) for i, p in enumerate(places)))
if want('AC'):
    def ac(i):
        d = tmp('ac%02d' % i)
        return drv(places[i], 'wait=%d hold=AC:%d wait=6000 shot=%s.png BACK wait=900 ' % (3000 + 53 * i, 900 if i % 3 else 200, d) + LEAVE + 'all=' + d)
    for i, s in enumerate(ex.map(ac, range(PLACES))):
        d = tmp('ac%02d' % i)
        a = pic(d + '.png') if os.path.exists(d + '.png') else None
        b = pic(tmp('ac00') + '.png')
        check('AC at %d: the lesson\'s page' % i, a is not None and near(a[24:], b[24:]) == 0 and near(a[110:170], pic(tmp('ctl') + '.png')[110:170]) > 0, s[-300:])
        as_before('AC at %d' % i, d, s)
if want('battery'):
    for i in (1, 6, 10):
        f, d = tmp('flash%d' % i), tmp('bat%d' % i)
        s = drv(places[i], 'saveflash=' + f)
        s += drv(None, 'boot wait=3000 home all=' + d, flash=f)
        as_before('battery out at %d' % i, d, s)

# 5 -------------------------------------------------------------------------------------------------------------------------------------
if want('cable'):
    d = tmp('cable')
    s = usbemu.drv(usb.result(), W, emustore.FLASH, 'load=%s wait=3000 cable=1 wait=5000 panel=%s.png cable=0 wait=3000 save=%s.state' % (places[6], d, d))
    s += drv(d + '.state', 'BACK wait=1200 ' + LEAVE + 'all=' + d)
    drv(d + '.state', 'shot=%s-page.png' % d)
    if not os.path.exists(tmp('ac00') + '.png'): drv(places[0], 'wait=3000 hold=AC:900 wait=6000 shot=%s.png' % tmp('ac00'))
    check('cable put in: the lesson has ended, its page is back', near(pic(d + '-page.png')[24:], pic(tmp('ac00') + '.png')[24:]) == 0)
    as_before('cable put in', d, s)
    shutil.copy(d + '.png', W + '/cable.png')
    d = tmp('cablein')
    s = drv(ME, OPEN + PAGE(0) + 'save=%s.state' % d)
    s += usbemu.drv(usb.result(), W, emustore.FLASH, 'load=%s.state wait=1000 cable=1 wait=2000 hold=OK:60 wait=8000 panel=%s.png cable=0 wait=2000 save=%s.state' % (d, d, d))
    s += drv(d + '.state', 'BACK wait=1200 BACK wait=1200 BACK wait=1200 BACK wait=1200 BACK wait=1200 shot=%s-after.png ' % (W + '/cablein') + LEAVE + 'all=' + d)
    as_before('cable in already', d, s)
    shutil.copy(d + '.png', W + '/cablein.png')
print('v210showemu: passed %d of %d' % (passed, total))
sys.exit(passed != total)
