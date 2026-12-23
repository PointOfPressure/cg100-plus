#!/usr/bin/env python3
r"""V101FIX item 4 (Sayer, 18 Dec 15:07: "the settings toggles lag"): every toggle and choice of CG100+'s settings
redraws at once and saves later, never losing a change.

On 1.0.0 each toggle wrote CG100P.CFG (and some the loader's CUHOOKS.BIN) from inside the key: an OS file write,
with Casio's busy spinner on the status bar, before the row was drawn again (cgemu: 210-230 ms in the giac build,
Start in CG100+ about 1 s). Now a toggle only marks the settings changed (settings.c cfg_dirty,
settings_files_later); the files are written by settings_flush() at the pause save (keywait.c, IDLE_MS after the
last key), when CG100+ is left (main.c) and before a power-off (keywait.c power_off).

1. sim (SIM_STORE, SIM_CLOCKLOG's FILE WRITE lines between the KEY lines), every one of CG100+'s rows:
   - the key that changes it writes no file; the pause (IDLE) writes CG100P.CFG once
   - the change is there in the next run: after the pause, after the run ends with no pause (CG100+ left), and
     after SHIFT AC straight away (written before the off, not after it)
   - a toggle twice then the pause: one write, the first value back
2. cgemu, the real OS and loader (tests/v101emu.py, PRIVATE flash), CGOS.g3a and CGOS-giac.g3a: each row's key
   to its first changed frame (10 ms slices) at most 60 ms for a toggle, 100 ms for a pop-up; no OS spinner on
   the status bar during the key; after the pause save the status bar is as before (the spinner cleared)
3. the giac build's giac Digits (inbox, 18 Dec 15:28): its pop-up drawn as Settings' other short T_LIST pop-ups
   (all five rows on the screen, number keys pick) against tests/v101set_ref/, and its row's value after a pick
   python3 tests/v101settest.py [-v] [--record]"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
V = '-v' in sys.argv
RECORD = '--record' in sys.argv
SIM = os.environ.get('SIM', '../sim/build/sim')
REF = os.path.join(HERE, 'v101set_ref')
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, why))


#--- 1. sim ----------------------------------------------------------------------------------------------------
# CG100+'s rows (+ on), how each is changed (a toggle: OK; a pop-up: OK, then a choice's number
# key: its first row is lit, whichever is ticked)
# SYS3: they are in System's Display, Power and Battery ; the maths ones are Calculate's Settings' last rows
D, P, B = 'TAN OK', 'TAN DOWN OK', 'TAN DOWN DOWN OK'
SETT = '1 SETTINGS'
ROWS = [('Theme', 'OK RIGHT OK', D), ('Full Screen', 'OK', D + ' DOWN'), ('Power-off Effect', 'OK 2', P + ' DOWN'),
        ('Power Mode', 'OK 3', P + ' DOWN DOWN'), ('Start in CG100+', 'OK', P + ' DOWN DOWN DOWN'), ('Battery Warning', 'OK', B + ' DOWN'),
        ('Large Text', 'OK', D + ' UP UP UP UP'), ('Colour-blind Safe', 'OK', D + ' UP UP UP'),
        ('Menu Animations', 'OK', D + ' UP'),
        ('Answer Form', 'OK 2', SETT + ' UP' * 5),          # (2: Index)
        ('Unlimited Integers', 'OK', SETT + ' UP' * 4), ('Error Reasons', 'OK', SETT + ' UP' * 3),
        ('Exact ln and e', 'OK', SETT + ' UP' * 2)]
# (not Question on HOME: it moves HOME's letters, TAN with them)
ROUTE = D
AT_ONCE = ('Start in CG100+',)     # its files are written as it is flipped: a power cycle can come before the pause


def sim(keys, store):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_GIAC'}
    e.update(SIM_APP='os', SIM_STORE=store, SIM_CLOCKLOG='1', SIM_TEXTLOG='1')     # TEXTLOG: the KEY lines
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    ev = [l for l in p.stderr.decode('latin1').splitlines() if l.startswith('KEY ') or l.startswith('FILE WRITE')]
    return p.returncode, p.stdout, ev


def writes_after(ev, i):
    """CG100P.CFG writes after the i-th KEY line (0-based), before the next KEY line"""
    k = -1; n = 0
    for l in ev:
        if l.startswith('KEY '):
            k += 1
            continue
        if k == i and 'CG100P.CFG' in l: n += 1
    return n


def row_case(r):
    name, change, to = ROWS[r]
    nto = len(to.split())
    nch = len(change.split())
    out = []
    with tempfile.TemporaryDirectory() as st:
        sim(ROUTE + ' BACK', st)                                     # the store made, CG100P.CFG written once
        rc0, before, _ = sim(to, st)
        rc, after, ev = sim(to + ' ' + change + ' IDLE', st)
        keyw = sum(writes_after(ev, i) for i in range(nto, nto + nch))
        now = name in AT_ONCE
        out.append(('%s: %s' % (name, 'its key writes CG100P.CFG once, the pause nothing' if now else 'its key writes no file, the pause writes CG100P.CFG once'),
                    rc == 0 and keyw == now and writes_after(ev, nto + nch) == (not now),
                    'key %d, pause %d' % (keyw, writes_after(ev, nto + nch))))
        rc2, again, _ = sim(to, st)
        out.append(('%s: changed, and kept after the pause' % name, after != before and again == after, ''))
    with tempfile.TemporaryDirectory() as st:
        sim(ROUTE + ' BACK', st)
        rc, after, ev = sim(to + ' ' + change, st)
        rc2, again, _ = sim(to, st)
        out.append(('%s: kept when CG100+ is left with no pause' % name, again == after, ''))
    with tempfile.TemporaryDirectory() as st:
        sim(ROUTE + ' BACK', st)
        rc, after, ev = sim(to + ' ' + change + ' SHIFT AC HOME', st)
        offw = writes_after(ev, nto + nch + 1)                       # the AC of SHIFT AC
        rc2, again, _ = sim('HOME ' + to, st)
        rc3, want, _ = sim(to + ' ' + change, tempfile.mkdtemp())
        out.append(('%s: SHIFT AC straight away: written before the off, kept' % name,
                    offw == (name not in AT_ONCE) and again == want, 'off writes %d' % offw))
    return out


def twice():
    with tempfile.TemporaryDirectory() as st:
        sim(ROUTE + ' BACK', st)
        to = ROUTE + ' DOWN'
        rc0, before, _ = sim(to, st)
        rc, after, ev = sim(to + ' OK OK IDLE', st)
        n = sum('CG100P.CFG' in l for l in ev)
        rc2, again, _ = sim(to, st)
        return [('Full Screen twice, then the pause: one write, the first value back', n == 1 and again == before,
                 '%d writes' % n)]


with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as ex:
    for res in list(ex.map(row_case, range(len(ROWS)))) + [twice()]:
        for c in res: check('sim: ' + c[0], c[1], c[2])

# the source: the toggle path only marks; the three places that write
src = lambda f: open(os.path.join(HERE, '..', 'src', f)).read()
s, k, m = src('settings.c'), src('keywait.c'), src('main.c')
body = s.split('void calc_save_settings(')[1].split('\n}')[0] if 'void calc_save_settings(' in s else ''
check('src: calc_save_settings only marks (no file call)', body and 'cfg_dirty' in body
      and not any(w in body for w in ('Bfile_', 'file_write', 'cfg_write(', 'hooks_write')))
piece = k.split('static bool save_piece(void)\n{')[1].split('\n}')[0] if 'static bool save_piece(void)\n{' in k else ''
off = k.split('static void power_off(bool autooff)\n{')[1].split('\n}')[0] if 'static void power_off(bool autooff)\n{' in k else ''
check('src: the pause save and the power-off flush the settings (V200SNAP: a piece at a time)', 'settings_flush_step()' in piece
      and 'save_start(true);' in off and off.index('while(save_piece())') < off.index('os_hw_off();'))
check('src: leaving CG100+ flushes the settings', 'settings_flush()' in m)

#--- 2-3. cgemu ------------------------------------------------------------------------------------------------
import v101emu as E
NE = 2 * len(ROWS) + 2 * len(ROWS) + 2 + 4
miss = E.missing() + [p for p in (E.NORMAL,) if not os.path.exists(p)]
if miss:
    for i in range(NE): check('emu: not ready', False, 'needs %s' % miss)
    print('v101settest: passed %d of %d' % (passed, total))
    sys.exit(0)
from PIL import Image
E.build()
SHOTS = os.path.join(E.WORK, 'shots', 'set')
os.makedirs(SHOTS, exist_ok=True)
SYS_CG = ['TAN', 'wait=1500', 'UP', 'wait=300', 'EXE', 'wait=1500']


def top(path):
    """the status bar (Casio's busy spinner is drawn there by the OS during a file write)"""
    return list(Image.open(path).convert('RGB').crop((0, 0, 384, 24)).getdata())


def body(path):
    return list(Image.open(path).convert('RGB').crop((0, 24, 384, 216)).getdata())


def emu_row(args):
    build, st, r, lead = args
    name, change, to = ROWS[r]
    d = os.path.join(SHOTS, '%s-%d' % (build, r))
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    pre = os.path.join(d, 'pre.png')
    go = [s for k in to.split() for s in (k, 'wait=1500' if k in ('TAN', 'OK', '1', 'SETTINGS') else 'wait=300')]
    E.drv('load=' + st, *go, 'wait=500', 'shot=' + pre,
          'seqname=' + os.path.join(d, 's'), 'press=OK', 'seq=10:100', 'seq=50:200', 'shot=' + os.path.join(d, 'idle.png'))
    fr = sorted((int(f[2:7]), os.path.join(d, f)) for f in os.listdir(d) if f.startswith('s-'))
    idle = os.path.join(d, 'idle.png')
    if not (os.path.exists(pre) and os.path.exists(idle)): return name, change, None, ['no frames'], False
    pb = body(pre)
    # the status bar as it should be: as before the key (Full Screen changes it: as its first frame after the key)
    want = top(pre) if name != 'Full Screen' else top(next((f for ms, f in fr if body(f) != pb), idle))
    first = next((ms for ms, f in fr if body(f) != pb), None)
    spin = [ms for ms, f in fr if ms <= 1000 and top(f) != want]           # during the key (1 s)
    return name, change, first, spin, top(idle) == want                     # 11 s on: the pause save's spinner gone


def emu_cases(build, st, lead):
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(emu_row, [(build, st, r, lead) for r in range(len(ROWS))]))
    for name, change, first, spin, idle in res:
        lim = 60 if change == 'OK' else 100
        check('emu %s: %s redrawn in %s ms (at most %d), no spinner' % (build, name, first, lim),
              first is not None and first <= lim and not spin, 'spinner at %s' % spin if spin else '')
        check('emu %s: %s: the status bar as before after the pause save' % (build, name), idle)


off = E.installed(E.NORMAL, 'n-start-off', E.TOUR_START_OFF)
emu_cases('normal', off, [])
if os.path.exists(E.GIAC):
    goff = E.installed(E.GIAC, 'g-start-off', E.TOUR_START_OFF)
    emu_cases('giac', goff, [])
    D = lambda n: os.path.join(SHOTS, 'giac-' + n + '.png')
    # Level Advanced (System > CG100+: the giac build's page), then Calculate's Settings, its last row
    E.drv('load=' + goff, *SYS_CG, 'OK', 'wait=600', 'DOWN', 'wait=300', 'OK', 'wait=800', 'HOME', 'wait=1500',
          '1', 'wait=1500', 'SETTINGS', 'wait=1000', 'UP', 'wait=500', 'shot=' + D('row'), 'OK', 'wait=800', 'shot=' + D('digits'), '4', 'wait=800', 'shot=' + D('row50'),
          'OK', 'wait=800', 'DOWN', 'DOWN', 'wait=500', 'shot=' + D('digits-lit'), 'EXIT', 'wait=800')
    os.makedirs(REF, exist_ok=True)
    for n in ('digits', 'row50', 'digits-lit'):
        rp = os.path.join(REF, 'giac-' + n + '.png')
        if RECORD and os.path.exists(D(n)): Image.open(D(n)).save(rp)
        check('emu giac: giac Digits frame %s as tests/v101set_ref' % n, E.same(D(n), rp), '%d px differ' % E.diff(D(n), rp))
    # the pop-up inside the screen: its bottom edge (3+ dark rows, the frame and its shadow) above the last row;
    # 1.0.0's ran on past y 215 (choices 4 and 5 under the screen's edge)
    im = Image.open(D('digits')).convert('RGB'); px = im.load()
    dark = [sum(px[200, y]) < 120 for y in range(150, 216)]
    edge = next((150 + i for i in range(len(dark) - 3) if all(dark[i:i + 3])), None)
    check('emu giac: giac Digits pop-up ends inside the screen', edge is not None and edge <= 212, 'edge at %s' % edge)
else:
    for i in range(2 * len(ROWS) + 4): check('emu giac: no cgos/CGOS-giac.g3a (tools/build-giac.sh)', False)
print('v101settest: passed %d of %d' % (passed, total))
