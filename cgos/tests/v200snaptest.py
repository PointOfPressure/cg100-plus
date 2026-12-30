"""V200SNAP: switching off and on at once, and nothing lost (REPORT-v200snap.md).

  cuts   the simulator: the power goes in the middle of every single storage call of a save (SIM_CUT), and again in the
         middle of the next save: what is loaded then is the state before or the one after, whole, for CG100P.VAR (one
         block, several, a first one), CG100P.CFG and the OS hook's file
  logs   the timing record: packed, read back, its text; the last 50 of each
  keep   the last screen's packing (keepscr.c): every pixel back, on real screens and on noise
  emu    Casio's OS 02.20 in cgemu, its flash as slow as the data sheet says: SHIFT AC every 50 ms over a calculation, its
         redraw, the pause save and a battery reading: a changed panel within 30 ms (60 while a piece is written); the
         effect's frames 16 ms apart; ON: the screen, and a key 0 to 60 ms after it is answered; ON in the effect; an off
         of more than an hour; a long sum; Auto Power Off and a key
Needs for emu: ~/dev/cg100/casio-emu/casio-cg50-v200snap (its flash takes time; CG_EMU_GO), what v101emu.py needs, and
cgos/CGOS.g3a and .CGGIAC.CGP. Times are the emulator's: no caches, so a real calculator's differ.
    python3 tests/v200snaptest.py [-v]
Prints 'passed N of M'."""
import ctypes, os, re, shutil, struct, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
HOMED = os.path.expanduser('~')
SIZE = max(0, os.path.getsize('../CGOS.g3a') - 2360000) // 5500 + 1 if os.path.exists('../CGOS.g3a') else 0        # ms: see 'long'
WORK = os.environ.get('CG_V200SNAP_WORK', os.path.join(HERE, 'out', 'v200snap'))    # a folder a worktree: lanes run at once
os.environ['CG_V101_WORK'] = WORK + '/base'
import emustore                                         # noqa: E402
import v101emu as E                                     # noqa: E402
from onbcfg import seen_cfg                             # noqa: E402
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
SRC = os.path.join(HERE, '..', 'src')
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok and not V else str(why)[:500]))


def sim(keys, store, app=None, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_RAD='1', SIM_LOWER='0', SIM_STORE=store, SIM_FILELOG='1', **{k: str(v) for k, v in env.items()})
    if app: e['SIM_APP'] = app
    r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    return r.returncode, r.stdout, r.stderr.decode('latin-1')


pool = ThreadPoolExecutor(12)
TMP = tempfile.mkdtemp(prefix='v200snap-')


def copy(store, name):
    d = os.path.join(TMP, name)
    shutil.copytree(store, d)
    return d


# ---- cuts ------------------------------------------------------------------------------------------------------
def cuts(what, store, first, second, look, app='calc', **env):
    """store: what is saved before; first, second: keys that change it, saved; look: keys that show it"""
    def shown(s): return sim(look, s, app, **env)[1]
    old = shown(copy(store, what + '-old'))
    s1 = copy(store, what + '-new')
    calls = len(re.findall(r'^FILE (?:CREATE|WRITE AT)', sim(first, s1, app, **env)[2], re.M))
    after1 = copy(s1, what + '-new1')
    new = shown(copy(s1, what + '-shown'))
    sim(second, s1, app, **env)
    new2 = shown(s1)
    check('cuts: %s: three states that show (%d storage calls a save)' % (what, calls), len({old, new, new2}) == 3 and calls >= 2)

    def one(n):
        """cut in call n of the first save; then in every call m of a second"""
        bad = []
        s = copy(store, '%s-%d' % (what, n))
        code = sim(first, s, app, SIM_CUT=n, **env)[0]
        got = shown(copy(s, '%s-%d-l' % (what, n)))
        if code != 9: bad.append((n, 'no cut'))
        if got not in (old, new): bad.append((n, 'neither'))
        m = 1
        while m < 60:
            t = copy(s, '%s-%d-%d' % (what, n, m))
            # (what was typed is typed again: the calculator went off before it was kept)
            code = sim(second, t, app, SIM_CUT=m, **env)[0]
            got2 = shown(t)
            shutil.rmtree(t)
            if code != 9: break
            if got2 == old and got != old: bad.append((n, m, 'older than was loaded'))
            alone = got2 in (old, new, new2) or got2 == two.get(got)
            if not alone: bad.append((n, m, 'neither'))
            m += 1
        return bad, m - 1
    # second on top of the old state (the first was lost)
    s = copy(store, what + '-skip')
    sim(second, s, app, **env)
    two = {old: shown(s), new: new2}
    r = list(pool.map(one, range(1, calls + 1)))
    bad = [b for x, _ in r for b in x]
    check('cuts: %s: the power gone in each of the %d calls: the old state or the new one, never a broken one'
          % (what, calls), not [b for b in bad if len(b) == 2], bad[:4])
    check('cuts: %s: ... and again in each call of the next save (%d pairs)' % (what, sum(m for _, m in r)),
          sum(m for _, m in r) >= calls and not [b for b in bad if len(b) == 3], bad[:4])
    del after1


st = os.path.join(TMP, 'one')
os.makedirs(st)
sim('1 PLUS 2 EXE IDLE', st, 'calc')
LOOK = 'SHIFT SHIFT'
cuts('CG100P.VAR', st, '5 MUL 6 EXE IDLE', '7 MINUS 8 EXE IDLE', LOOK)
st = os.path.join(TMP, 'none')
os.makedirs(st)
cuts('the first CG100P.VAR', st, '5 MUL 6 EXE IDLE', '7 MINUS 8 EXE IDLE', LOOK)
big = os.path.join(TMP, 'big')
os.makedirs(big)
line = ' PLUS '.join('SQRT %d RIGHT' % k for k in (2, 3, 5, 7, 2, 3, 5, 7, 2, 3))
sim(' '.join('%s MUL %s EXE' % (' '.join(str(k)), line) for k in range(1, 24)) + ' IDLE', big, 'calc')
check('cuts: a CG100P.VAR of more than one block of flash', os.path.getsize(big + '/CG100P.VAR') >= 2 * 4096, os.path.getsize(big + '/CG100P.VAR'))
cuts('a long CG100P.VAR', big, '5 MUL 6 EXE IDLE', '7 MINUS 8 EXE IDLE', LOOK)
st = os.path.join(TMP, 'cfg')
os.makedirs(st)
sim('SETTINGS 3 1 BACK BACK IDLE', st, 'calc')
cuts('CG100P.CFG', st, 'SETTINGS 1 1 BACK BACK IDLE', 'SETTINGS 1 3 BACK BACK IDLE', 'SETTINGS')
# damaged beyond both copies: defaults, no crash
s = copy(big, 'both')
for f in ('CG100P.VAR', 'CG100P.VA2'): open(os.path.join(s, f), 'r+b').write(b'garbage!')
code, out, err = sim(LOOK, s, 'calc')
e = os.path.join(TMP, 'empty')
os.makedirs(e)
check('cuts: both copies damaged: a fresh start, no crash', code == 0 and out == sim(LOOK, e, 'calc')[1])
# nothing changed: nothing written
s = copy(big, 'same')
code, out, err = sim('LEFT RIGHT IDLE IDLE UP DOWN IDLE', s, 'calc')
check('cuts: keys that change nothing write nothing', not re.search(r'^FILE (?:CREATE|WRITE)', err, re.M), re.findall(r'^FILE.*', err, re.M))
s = copy(big, 'little')
code, out, err = sim('1 PLUS 1 EXE IDLE', s, 'calc')
w = [int(x) for x in re.findall(r'^FILE WRITE AT \S+ \d+ (\d+)', err, re.M)]
check('cuts: a save is written in pieces of 4 KB at most', w and max(w) <= 4096, w)

# the OS hook's file: none, or whole
def hook(cut=None, s=None):
    d = s or tempfile.mkdtemp(dir=TMP)
    a = {'SIM_OSHOOK': 3}
    if cut: a['SIM_CUT'] = cut
    code, _, err = sim('SHIFT SHIFT IDLE IDLE', d, 'os', **a)
    p = os.path.join(d, 'CUHOOKS.BIN')
    return code, open(p, 'rb').read() if os.path.exists(p) else None, d, err
code, whole, d, err = hook()
n = len(re.findall(r'^FILE (?:CREATE|WRITE AT)', err, re.M))
def called(b):
    """would the OS hook run it (cu-loader's hooks.S): its header, its entry, the payload's sum"""
    if len(b) < 48 or b[:8] != whole[:8]: return False
    at, size = struct.unpack('>II', b[20:28])
    if at + size > len(b): return False
    h = 0x811C9DC5
    for x in b[at:at + size]: h = (h ^ x) * 0x01000193 & 0xffffffff
    return h == struct.unpack('>I', b[36:40])[0]
def hcut(k):
    code, b, d, _ = hook(k)
    code2, b2, _, _ = hook(None, d)
    return code == 9 and (b is None or b == whole or not called(b)) and b2 == whole
ok = list(pool.map(hcut, range(1, n + 1)))
check("cuts: the OS hook's file: with the power gone in each of the %d calls the OS leaves it alone; the next start "
      'makes it whole' % n, whole and n > 4 and all(ok), ok)

# ---- logs, keep: the C as it is, on this computer -----------------------------------------------------------------
C = r'''
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
uint32_t clock_s = 86400;
uint32_t os_rtc_s(void) { return clock_s++; }
'''
open(os.path.join(TMP, 'x.c'), 'w').write(C)
so = os.path.join(TMP, 'x.so')
r = subprocess.run(['gcc', '-O1', '-w', '-shared', '-fPIC', '-DM2_HOST', '-I' + SRC, '-I../sim', '-I../../lib', '-o', so, os.path.join(TMP, 'x.c'),
                    os.path.join(SRC, 'tlog.c'), os.path.join(SRC, 'keepscr.c')], capture_output=True, text=True)
check('logs: tlog.c and keepscr.c build on their own', r.returncode == 0, r.stderr[-500:])
if r.returncode == 0:
    L = ctypes.CDLL(so)
    ent = lambda *v, a=0, b=0: struct.pack('<I5HBB', 0, *v, a, b)
    for i in range(60): L.tlog_add(0, ent(i, 800, 880, 0, 0, a=0, b=2))
    L.tlog_add(1, ent(31, 16, 2, 0, 0))
    L.tlog_add(2, ent(0, 25, 66, 1100, 12))
    L.tlog_add(2, ent(0, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, a=1, b=1))
    b = ctypes.create_string_buffer(4096)
    n = L.tlog_pack(b, 4096)
    t = ctypes.create_string_buffer(40000)
    L.tlog_text(t, 40000)
    txt = t.value.decode('latin-1')
    check('logs: the last 50 of each', len(re.findall(r'OS off', txt)) == 50 and 'first change 10,' in txt and 'first change 9,' not in txt, txt[:300])
    check('logs: plain numbers', 'in all 31, longest piece 16, pieces 2, gave way 0' in txt and 'first key 25, answered 66, idle 1100, off for 12 min' in txt
          and 'started again (last screen kept)' in txt and '(a save)' in txt, txt[-500:])
    L2 = ctypes.CDLL(shutil.copy(so, so + '2'))
    L2.tlog_add(0, ent(7, 7, 7, 0, 0))
    L2.tlog_unpack(b, n)
    L2.tlog_text(t, 40000)
    t2 = t.value.decode('latin-1')
    check('logs: read back in front of what is new', 'first change 7,' in [l for l in t2.splitlines() if 'OS off' in l][-1] and t2.count('OS off') == 50)
    for cut in (0, 5, 8, 9, 30, n - 1): L2.tlog_unpack(b, cut)
    check('logs: a cut one does no harm', True)

    import random
    random.seed(1)
    def pack_ok(px, room=20480):
        raw = struct.pack('<%dH' % len(px), *px)
        out, s = (ctypes.c_uint16 * room)(), ctypes.c_uint32()
        n = L.keep_pack(raw, 396, 224, out, room, ctypes.byref(s))
        if not n: return 0, True
        back = ctypes.create_string_buffer(396 * 224 * 2)
        return n, bool(L.keep_unpack(out, n, back, 396, 224) & 1) and back.raw == raw
    scr = []
    for app, keys in (('os', 'RIGHT'), ('calc', '1 PLUS 2 EXE FRAC 3 DOWN 4 EXE'), ('gt', 'XTT SQUARE EXE'), ('calc', 'TOOLS'), ('equation', 'OK')):
        for th in ('0', '19', '22'):
            o = sim(keys, tempfile.mkdtemp(dir=TMP), app, SIM_THEME=th, SIM_PANEL='1')[1]
            m = re.match(rb'P6\n(\d+) (\d+)\n255\n', o)
            d = o[m.end():]
            w, h = int(m[1]), int(m[2])
            if (w, h) != (396, 224): d = b''.join(d[y * w * 3:y * w * 3 + w * 3].ljust(396 * 3, b'\0') for y in range(h)).ljust(396 * 224 * 3, b'\0')
            scr.append([(d[i] >> 3) << 11 | (d[i + 1] >> 2) << 5 | d[i + 2] >> 3 for i in range(0, 396 * 224 * 3, 3)])
    r = [pack_ok(p) for p in scr]
    check('keep: %d real screens, three themes: every pixel back, in the room there is (at most %d words of 20472)' % (len(r), max(n for n, _ in r)),
          all(ok and 0 < n <= 20472 for n, ok in r), r)
    n, ok = pack_ok([random.randrange(65536) for _ in range(396 * 224)])
    check('keep: noise does not fit: none is kept', n == 0)
    n, ok = pack_ok([random.choice((0, 0, 0, 65535)) if y % 9 == 0 else 5 for y in range(224) for x in range(396)])
    check('keep: single pixels among flat rows', n and ok, n)
    n, ok = pack_ok([7] * (396 * 224))
    check('keep: one colour', n and ok and n < 20, n)

# ---- emu -----------------------------------------------------------------------------------------------------------
miss = [p for p in E.missing() + [E.GIAC, E.NORMAL] if not os.path.exists(p)]
MARK, BLACK = 'a6cad905', 'e40a61c5'
FL = 'flashms=5.5:275'
os.makedirs(WORK + '/base', exist_ok=True)
os.makedirs(WORK, exist_ok=True)
os.chmod(WORK, 0o700)


def build():
    emustore.link('v200snap_emu', WORK + '/drv')


def drv(*steps):
    p = subprocess.run([WORK + '/drv', E.FLASH] + [s for s in steps if s], capture_output=True, timeout=3600, cwd=WORK)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


def cfg(name, vals):
    """a first start's settings (onbcfg.py) with these in them"""
    d = bytearray(open(seen_cfg(), 'rb').read())
    enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
    si = re.findall(r'\bSI_\w+', enum[enum.index('SI_ANGLE'):enum.index('SI_COUNT')])
    for k, v in vals.items():
        if k == 'full': d[6] = v
        else: d[12 + si.index('SI_' + k)] = v
    s = 0x5a
    for x in d[:92]: s = (s * 31 + x) & 0xffffffff
    d[92:96] = struct.pack('>I', s)
    p = os.path.join(WORK, name + '.cfg')
    open(p, 'wb').write(d)
    return p


def installed(name, g3a, vals):
    """Calculate open in that CG100+ with those settings: a state"""
    c, b, st, kf = cfg(name, vals), emustore.stored(g3a), WORK + '/' + name + '.state', WORK + '/' + name + '.key'
    key = E.sha(b, c, WORK + '/drv')
    if not os.path.exists(st) or not os.path.exists(kf) or open(kf).read() != key:
        o = drv('load=' + b, 'wait=1000', 'put=%s:CG100P.CFG' % c, 'launch=CGOS.g3a', 'wait=2000', 'press=EXE', 'wait=9000', 'save=' + st)
        if emustore.STARTED in o: open(kf, 'w').write(key)
        else: print('not installed: %s: %s' % (name, o[-300:]))
    return st


def P(*k): return [x for a in k for x in ('press=' + a, 'wait=250')]
def SW(o): return [(int(a), float(b), int(c), int(d), int(f)) for a, b, c, d, f in
                   re.findall(r'^SW (\d+) (-?[\d.]+) flash (\d+) erases \d+ dark (-?\d+) off (-?\d+)$', o, re.M)]
def tr(o): return [(float(a), int(b), h) for a, b, h in re.findall(r'^T ([\d.]+) lit (\d) fnv (\w+)', ('\n' + o)[('\n' + o).rfind('\nt0\n'):], re.M)]


def late(sw):
    """the ones slower than asked: 30 ms, 60 when a piece was being written"""
    return [x for x in sw if x[1] < 0 or x[1] > (60 if x[2] else 30)]


SUMK = P('1', 'PLUS', '2')
OFF = ['press=SHIFT', 'wait=400', 'down=AC', 'wait=110', 'up=AC', 'wait=6000']
LONG = P('CATALOG', '2', '4', 'SIN', 'XTT', 'RPAR', 'RIGHT', 'XTT', 'RIGHT', '1', 'RIGHT', '9', '9', '9', '9')
THEME = {'Amber': 19, 'OLED': 22, 'Femboy Dark': 23}        # (src/theme.c's order)


def emu():
    E.build()
    build()
    th = lambda n: THEME[n]
    inst = {k: pool.submit(installed, k, g, v) for k, g, v in (
        ('amber', E.NORMAL, dict(THEME=th('Amber'), BOOTSTART=1)), ('light', E.NORMAL, dict(THEME=0)),
        ('oled', E.NORMAL, dict(THEME=th('OLED'))), ('fdark', E.NORMAL, dict(THEME=th('Femboy Dark'))),
        ('full', E.NORMAL, dict(THEME=th('Amber'), full=1)), ('none', E.NORMAL, dict(THEME=th('Amber'), OFFANIM=0)),
        ('giac', E.GIAC, dict(THEME=th('Amber'))))}
    S = {k: v.result() for k, v in inst.items()}
    go = lambda st, *s: pool.submit(drv, 'load=' + S[st], FL, *s)
    see = 'still=%s,%s' % (MARK, BLACK)
    J = {}
    # SHIFT AC every 50 ms: EXE at 0 (the sum, its redraw), the pause save from 1.5 s, the battery reading 10 s on
    for a, b in ((50, 650), (700, 1300), (1350, 1950), (2000, 2600)): J['amber', a] = go('amber', *SUMK, see, 'sweep=%d:%d:50:EXE' % (a, b))
    J['amber', 'battery'] = go('amber', *SUMK, 'press=EXE', see, 'sweep=9500:10700:50')
    for k in ('light', 'oled', 'fdark', 'full', 'none'): J[k, 0] = go(k, *SUMK, see, 'sweep=100:2100:200:EXE')
    for a in (50, 1350): J['giac', a] = go('giac', *SUMK, see, 'sweep=%d:%d:100:EXE' % (a, a + 1200))
    # the long sum: 100 ms to 2.1 s into it
    J['amber', 'sum'] = go('amber', *LONG, see, 'sweep=100:2100:400:EXE')
    # the effect, a line a ms
    J['frames'] = go('amber', *SUMK, 'press=EXE', 'wait=4000', 'press=SHIFT', 'wait=400', 'slice=1', 'seqname=%s/fr' % WORK, 't0', 'down=AC', 'trace=1:1400')
    J['stop'] = go('amber', *SUMK, 'press=EXE', 'wait=4000', 'seqname=%s/st' % WORK, 't0', 'trace=5:1', 'press=SHIFT', 'wait=400', 'down=AC', 'wait=110', 'up=AC', 'wait=250',
                   't0', 'down=ON', 'trace=5:22', 'up=ON', 'wait=2500', 'press=7', 'wait=400', 'shot=%s/st.png' % WORK)
    for k in ('amber', 'light', 'oled', 'giac'): J['on', k] = go(k, *SUMK, 'press=EXE', 'wait=4000', *OFF, 'onsweep=0:60:20:7')
    # the loader copies the whole CGOS.g3a at such a start, 5.5 to 6 KB a ms: the times are those of a file of 2,360,000 bytes, and that much later
    J['long'] = go('amber', *SUMK, 'press=EXE', 'wait=3000', *P('5', 'PLUS'), 'shot=%s/l0.png' % WORK, *OFF, 'long=3700', 'seqname=%s/lo' % WORK, 't0', 'down=ON',
                   'trace=5:20', 'up=ON', 'trace=5:500', 'shot=%s/l1.png' % WORK)
    for at in (750, 800, 860, 920): J['longkey', at] = go('amber', *SUMK, 'press=EXE', 'wait=3000', *OFF, 'long=3700', 'down=ON', 'wait=100', 'up=ON',
                                                         'wait=%d' % (at + SIZE - 100), 'down=7', 'wait=50', 'up=7', 'wait=2000', 'shot=%s/k%d.png' % (WORK, at))
    J['sum'] = go('amber', *LONG, 'shot=%s/s0.png' % WORK, 'seqname=%s/su' % WORK, 'down=EXE', 'wait=110', 'up=EXE', 'wait=400', 'down=SHIFT', 'wait=60', 'up=SHIFT', 'wait=200', 't0',
                  'down=AC', 'trace=5:22', 'up=AC', 'trace=5:300', 'wait=5000', 'press=ON', 'wait=600', 'shot=%s/s1.png' % WORK)
    J['auto'] = go('amber', *SUMK, 'press=EXE', 'wait=5000', 'long=592', 'still=' + MARK, 'untilstill=9000', 'wait=100', 'press=7', 'wait=1500', 'shot=%s/au.png' % WORK)
    J['log'] = go('amber', *SUMK, 'press=EXE', 'wait=4000', *OFF, 'press=ON', 'wait=1000', *P('9'), 'wait=5000', *OFF, 'press=ON', 'wait=1500', 'press=8', 'wait=5000', 'saveflash=%s/log.flash' % WORK)
    R = {k: v.result() for k, v in J.items()}

    for k, o in R.items():
        if not (isinstance(k, tuple) and 'SW ' in o): continue
        s = SW(o)
        if V: print('     ', k, [(a, b) for a, b, *_ in s])
        what = {'battery': 'a battery reading', 'sum': 'a long sum'}.get(k[1], 'a sum, its redraw, the pause save')
        check('emu: %s, from %s: SHIFT AC over %s: a changed panel within 30 ms, 60 while flash is written (%d times, most %.0f)'
              % (k[0], k[1], what, len(s), max([x[1] for x in s] or [-1])), len(s) >= 5 and not late(s), late(s) or o[-200:])
    t = tr(R['frames'])
    first = next((x[0] for x in t if x[2] == MARK), None)
    mv = [x[0] for x in t if first is not None and x[0] > first]
    end = next((x[0] for x in t if x[2] == BLACK), None)
    mv = [x for x in mv if end and x <= end]
    gaps = [b - a for a, b in zip(mv, mv[1:])]
    check('emu: the mark within 5 ms of AC, still for 0.2 s at most', first is not None and first <= 5 and mv and mv[0] - first <= 200, (first, mv[:2]))
    check('emu: %d frames after it, each %.0f to %.0f ms after the one before, black at %s ms' % (len(mv), min(gaps or [0]), max(gaps or [0]), end),
          len(mv) > 30 and max(gaps) <= 20 and end < 850, gaps)
    t = tr(R['stop'])
    before = re.findall(r'^T [\d.]+ lit 1 fnv (\w+)', R['stop'], re.M)[:1]
    check('emu: ON while the effect runs: the screen is back (%s ms)' % (t and t[-1][0]), t and before and t[-1][0] <= 60 and t[-1][1] == 1, t)
    for k in ('amber', 'light', 'oled', 'giac'):
        on = re.findall(r'^ON (\d+) screen (-?\d+) first (\w+) key (-?\d+)', R['on', k], re.M)
        check('emu: %s: ON: the screen in %s ms, and 7 pressed 0, 20, 40, 60 ms after it is answered in %s' % (k, on and on[0][1], [x[3] for x in on]),
              len(on) == 4 and all(0 < int(x[1]) <= 45 and 0 <= int(x[3]) <= 100 for x in on), on)
    t = tr(R['long'])
    lit = [x for x in t if x[1] and x[0] > 100]
    dark = next((x[0] for x in lit if x[2] == BLACK), 0)
    kept = [x for x in lit if x[0] > dark]
    check('emu: ON after more than an hour: the last screen at %s ms (0.2 s before Calculate has drawn; was 925)' % (kept and kept[0][0]),
          kept and kept[0][0] <= 780 + SIZE, t[:12])
    def close(a, b): return os.path.exists(a) and os.path.exists(b) and E.diff(a, b) <= 70        # (the cursor)
    check('emu: ... and the sum, and the line that was being typed, are still there', close(WORK + '/l0.png', WORK + '/l1.png'), E.diff(WORK + '/l0.png', WORK + '/l1.png'))
    n = [E.diff(WORK + '/k750.png', WORK + '/k%d.png' % at) for at in (800, 860, 920)]
    check('emu: ... and 7 pressed %d to %d ms after ON, while CG100+ starts, is typed' % (750 + SIZE, 920 + SIZE), all(0 <= x <= 70 for x in n)
          and E.diff(WORK + '/k750.png', WORK + '/l1.png') > 100, n)
    t = tr(R['sum'])
    off = next((x[0] for x in t if not x[1]), None)
    # (V110FMSTATS: 1126 to 1734 ms by CGOS.g3a's length alone, which decides whether the save needs a sector erased first: main's
    # own file 1141, and 1734 with 102,936 zero bytes after it; this one 1734, and 1141 with 4096 more)
    check('emu: SHIFT AC in a sum of 6 s stops it: off %s ms after AC, and the line is there at ON' % off, off and off < 1800 and close(WORK + '/s0.png', WORK + '/s1.png'), t[-3:])
    check('emu: Auto Power Off: a key stops the effect and is typed', E.diff(WORK + '/au.png', WORK + '/k750.png') in range(0, 71), E.diff(WORK + '/au.png', WORK + '/k750.png'))
    v = open(WORK + '/log.flash', 'rb').read() if os.path.exists(WORK + '/log.flash') else b''
    ents = []
    # (in the storage as it is in flash: both copies and older ones; the longest)
    i = max((m.start() for m in re.finditer(rb'CGTL\x01\x10\x03\0', v)), key=lambda i: v[i + 8], default=0)
    if i > 0:
        at = i + 8
        for k in range(3):
            n = v[at]; at += 2
            ents.append([struct.unpack('<I5HBB', v[at + 16 * j:at + 16 * j + 16]) for j in range(n)]); at += 16 * n
    check('emu: the timing record is in CG100P.VAR: offs, saves and ONs with their times', len(ents) == 3 and all(ents) and all(e[1] <= 30 for e in ents[0])
          and ents[2][0][2] < 65535, ents or R['log'][-300:])


NEMU = 26
if miss:
    print('emu: not run, missing: ' + ', '.join(miss))
    for _ in range(NEMU): check('emu: (not run)', False)
else:
    try:
        emu()
    except Exception as x:
        import traceback
        traceback.print_exc()
        check('emu: ran to its end', False, x)
shutil.rmtree(TMP, ignore_errors=True)
print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
