#!/usr/bin/env python3
r"""V1PWR: power-off for 1.0.0 (REPORT-v1pwr.md).

CG100+'s power-off picture when the calculator is switched off outside CG100+ too, through the
Casio Unlocked OS image's hook (cu-loader, branch v1pwr: src/blob/hooks.S), and Power-off Effect's
third choice, Casio (TODO.md, Sayer 15 Dec: "Hand over to the OS's own off screen").

1. hook    the payload (hook/offhook.c: boot.c built with BOOT_HOOK, rows straight to the panel)
           on the host (v1pwrhook.c), against CG100+'s own frames (v1pwrref.c: boot.c as CG100+
           builds it): the still and every frame the same, every pixel, on time (61 frames) and
           with a slow panel (late frames skipped as CG100+ skips them); Off: black at once; it
           fits the area the OS hook gives it (0x28800 bytes from 0x8C000000) with its tables
2. build   hook/build.sh gives the same bytes twice, and src/offhook_bin.c is what it gives now
           (when the toolchain is here); the payload's header
3. setting System > CG100+ > Power-off Effect: its value on the row (CG100+ for a fresh CG100+),
           OK opens CG100+ / Casio / Off; Casio kept in CG100P.CFG; Casio: SHIFT AC and Auto Power
           Off are the OS's own off with its message (PowerOff(1)) over the screen, no picture
4. file    \\fls0\CUHOOKS.BIN as the setting wants it, only when the OS image has the hook
           (SIM_OSHOOK in the simulator): CG100+ the payload in mode 1, Off mode 0, Casio no file,
           extras off no file; not written again when it is right; its bytes are what the
           hook's stub accepts (cu-loader tests/check-hooks.py's rules)
5. os      the real thing, in cu-loader's SH-4 interpreter (tests/sh4.py, branch v1pwr): the
           Casio Unlocked OS 02.20 image's SHIFT AC hook, with the CUHOOKS.BIN CG100+ wrote,
           runs the payload's SH-4 code on an emulated panel (new and old panel) and RTC: every
           panel it leaves between frames is one of CG100+'s frames (the still first, rising
           in time, black last), the old panel's window put back, then PowerOff(0)
6. src     the wiring: main.c syncs the file at start, the setting syncs it, keywait.c's Casio
    python3 tests/v1pwrtest.py [-v] [--previews]   --previews: PNGs in docs/shots/v1pwr/"""
import os, re, sys, glob, struct, subprocess, tempfile, shutil, importlib.util, zlib
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SIM = '../sim/build/sim'
W, H = 396, 224
V = '-v' in sys.argv
PREVIEWS = '--previews' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


TMP = tempfile.mkdtemp(prefix='v1pwr-')
BH = dict(re.findall(r'#define (OFF_\w+)\s+(\d+)', open('../src/boot.h').read()))
END = sum(int(BH['OFF_%s_MS' % k]) for k in ('HOLD', 'SQUASH', 'BEAT', 'SHRINK', 'DOT'))
ALL_T = list(range(0, END, 16)) + [END]          # the still (0), a frame every 16 ms, the end (OFF_MS)


def fnv1a(b):
    h = 0x811C9DC5
    for x in b:
        h = ((h ^ x) * 0x01000193) & 0xFFFFFFFF
    return h


def read_frames(path):
    d = open(path, 'rb').read()
    n = W * H * 2 + 4
    return [(struct.unpack('<i', d[i:i + 4])[0], d[i + 4:i + n]) for i in range(0, len(d), n)]


# 1. hook -------------------------------------------------------------------------------------
HK, RF = os.path.join(TMP, 'hk'), os.path.join(TMP, 'rf')
r1 = subprocess.run(['cc', '-O2', '-Wall', '-Wno-unused-function', '-D_FORTIFY_SOURCE=0', '-o', HK, 'v1pwrhook.c', '../src/fxdraw.c'], capture_output=True, text=True)
r2 = subprocess.run(['cc', '-O2', '-Wall', '-DBOOT_NO_PLAY', '-o', RF, 'v1pwrref.c'], capture_output=True, text=True)
check('hook: v1pwrhook.c (the payload, HOOK_HOST) and v1pwrref.c (CG100+\'s renderer) build',
      r1.returncode == 0 and r2.returncode == 0, r1.stderr[-300:] + r2.stderr[-300:])
REF = {}
if r2.returncode == 0:
    subprocess.run([RF, os.path.join(TMP, 'ref.bin')] + [str(t) for t in ALL_T], check=True)
    REF = dict(read_frames(os.path.join(TMP, 'ref.bin')))


def run_hook(mode, step, row):
    out = os.path.join(TMP, 'hook-%d-%d-%d.bin' % (mode, step, row))
    p = subprocess.run([HK, str(mode), str(step), str(row), out], capture_output=True, text=True)
    vals = [int(v) for v in p.stdout.split()] if p.returncode == 0 else [-9, 0, 0, 0]
    return vals, read_frames(out) if p.returncode == 0 else []


BLACK = bytes(W * H * 2)
if r1.returncode == 0 and REF:
    (ret, crt, wins, rows), fr = run_hook(1, 100, 0)
    ts = [t for t, _ in fr]
    check('hook: CG100+ (mode 1): returns 0, so the OS\'s PowerOff(0): the same off without its message', ret == 0, ret)
    check('hook: on time: a frame every 16 ms from the cut, 0 (the still) to the end, %d ms (%d)' % (END, len(ALL_T)), ts == ALL_T, ts[:4] + ts[-3:])
    check('hook: on time: the still is CG100+\'s (boot_still), every pixel', fr and fr[0][1] == REF[0])
    bad = [t for t, f in fr if REF.get(t) != f]
    check('hook: on time: each of the %d panels is CG100+\'s frame at that moment, every pixel' % len(fr), fr and not bad, bad[:8])
    check('hook: on time: the panel black at the end, every pixel', fr and fr[-1][1] == BLACK)
    check('hook: only the rows that change are sent (%d rows in %d windows, a whole panel is %d rows a frame)' % (rows, wins, H),
          0 < rows < H * len(fr) // 2, (rows, wins))
    HOOK_FRAMES = fr
    (ret, crt2, wins, rows), fr = run_hook(1, 100, 120)
    ts = [t for t, _ in fr]
    bad = [t for t, f in fr if REF.get(t) != f]
    check('hook: slow panel (120 us a row): late frames skipped (%d of %d drawn), moments rising, the end at %d' % (len(fr), len(ALL_T), END),
          ret == 0 and len(ALL_T) // 2 < len(fr) < len(ALL_T) and ts == sorted(set(ts)) and ts[0] == 0 and ts[-1] == END, ts)
    check('hook: slow panel: each panel is CG100+\'s frame at its moment, the last black', fr and not bad and fr[-1][1] == BLACK, bad[:8])
    (ret, _, wins, rows), fr = run_hook(0, 100, 0)
    check('hook: Off (mode 0): the panel black at once (one window, every pixel 0), then PowerOff(0)',
          ret == 0 and wins == 1 and [t for t, _ in fr] == [-1] and fr[0][1] == BLACK, (ret, wins, [t for t, _ in fr]))
    src = open('../src/offhook_bin.c').read()
    need = int(re.search(r'offhook_need = (\d+);', src).group(1))
    check('hook: memory: the payload with its bss (%d) and its tables (crt_t, %d, 32-aligned) fit the area (0x28800 = %d): %d left'
          % (need, crt, 0x28800, 0x28800 - need - crt - 32), need + crt + 32 <= 0x28800, (need, crt))
else:
    HOOK_FRAMES = []
    for _ in range(9):
        check('hook: (not built)', False)

# 2. build ------------------------------------------------------------------------------------
TC = os.environ.get('TC', os.path.expanduser('~/.local/share/cg100-toolchain/bin/sh-elf-'))
src = open('../src/offhook_bin.c').read()
payload = zlib.decompress(bytes(int(x, 16) for x in re.findall(r'0x([0-9a-f]{2}),', src[src.index('offhook_z['):])))


def made_of(mode):
    """V110FIXES: the entry's word at +24 (oshook.c made_of, no User Name)"""
    return ((int(re.search(r'offhook_sum = 0x([0-9a-f]+);', src).group(1), 16) ^ mode) * 0x01000193 ^ len(payload)) & 0xffffffff


plen = int(re.search(r'offhook_len = (\d+);', src).group(1))
pentry = int(re.search(r'offhook_entry = (\d+);', src).group(1))
pneed = int(re.search(r'offhook_need = (\d+);', src).group(1))
magic, layout, mode, entry, need = struct.unpack('>4sIIII', payload[:20])
check('build: the payload\'s header: CUPO, layout 1, mode 1 (CG100+ sets it), entry +%d, %d bytes with its bss (%d of code and data)'
      % (entry, need, plen), magic == b'CUPO' and layout == 1 and mode == 1 and entry == pentry and need == pneed
      and len(payload) == plen and plen % 4 == 0 and need >= plen, (magic, layout, mode, entry, need))
if os.path.exists(TC + 'gcc'):
    outs = []
    for i in (1, 2):
        o = os.path.join(TMP, 'offhook_bin%d.c' % i)
        p = subprocess.run(['../hook/build.sh', o], capture_output=True, text=True,
                           env=dict(os.environ, TC=TC, HOOK_BUILD=os.path.join(TMP, 'hb%d' % i)))
        outs.append(open(o).read() if p.returncode == 0 else None)
    check('build: hook/build.sh twice: the same bytes (byte-reproducible)', outs[0] is not None and outs[0] == outs[1])
    check('build: src/offhook_bin.c is what hook/build.sh gives from hook/ and src/boot.c now', outs[0] == src)
    elf = os.path.join(TMP, 'hb1', 'offhook.elf')
    dis = subprocess.run([TC + 'objdump', '-d', elf], capture_output=True, text=True).stdout if os.path.exists(elf) else ''
    code = [l for l in dis.splitlines() if re.match(r'^\s*8c[0-9a-f]+:\s+[0-9a-f]{2} [0-9a-f]{2}\s+\S', l)]
    # (c3 28 after 8c 00 is the second half of an address in a literal pool, 0x8C00C328, not a trapa)
    code = [l for i, l in enumerate(code) if not (i and re.search(r':\s+8c 00\s', code[i - 1]))]
    bad = [l.strip()[:50] for l in code if re.search(r'\t(trapa|ldc\t\S+,vbr|f[a-z.]+\t|lds\t\S+,fpscr|sleep)', l)]
    check('build: the payload has no trapa, no FPU, no sleep, no VBR (%d instructions; section 5 runs it: nothing but its own code)' % len(code),
          code and not bad, bad[:4])
else:
    for n in ('twice', 'up to date', 'calls'):
        check('build: (no toolchain here: %s not checked)' % n, True)

# 3. setting ----------------------------------------------------------------------------------
def sim(keys, app='os', extra=None):
    env = dict(os.environ, SIM_APP=app, SIM_RAD='1', SIM_TEXTLOG='1', SIM_FRAMELOG='1', SIM_BOOTLOG='1')
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_PANEL', 'SIM_FRAMEDIR', 'SIM_CLOCKLOG',
              'SIM_PAUSELOG', 'SIM_BATT', 'SIM_OSHOOK', 'SIM_LOWER', 'SIM_ADVANCED'):
        env.pop(k, None)
    env.update(extra or {})
    p = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=300)
    return p.stdout, p.stderr.decode('latin1')


def last(err):
    i = err.rfind('\nKEY ')
    return err[i:] if i >= 0 else err


def texts(err):
    return [(int(a), int(b), c) for a, b, c in (l.split(' ', 3)[1:] for l in last(err).splitlines()
            if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4)]


def frames(err):
    return [m[1] for m in re.findall(r'^FRAME (\d+) (\S+) black', err, re.M)]


PAGE = 'TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN'        # System, CG100+, Theme lit first, Full Screen, Power-off Effect
CFGSLOT = None
enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
enum = enum[enum.index('SI_ANGLE,', re.search(r'enum\s*\{', enum).end()):enum.index('SI_COUNT\n')]
CFGSLOT = [n.strip() for n in enum.split(',') if n.strip()].index('SI_OFFANIM')


def row_value(err):
    t = texts(err)
    row = [(x, y) for x, y, s in t if s in ('Style', 'Power-off')]
    if not row:
        return None
    y = row[-1][1]                                          # (not the page's title)
    right = [(x, s) for x, yy, s in t if x > 200 and y <= yy < y + 24]
    return right[-1] if right else None


jobs = {
    'row': (PAGE, 'os', {}),
    'popup': (PAGE + ' OK OK', 'os', {}),
    'calc': ('1 PLUS 2 EXE', 'calc', {}),
}
with ThreadPoolExecutor(8) as ex:
    res = dict(zip(jobs, ex.map(lambda j: sim(*j), jobs.values())))
v = row_value(res['row'][1])
check('setting: the Power-off row shows its choice, "CG100+" for a fresh CG100+, at the right (x %s), clear of the label'
      % (v[0] if v else '?'), v and v[1] == 'CG100+' and v[0] >= 200, v)
t = [s for x, y, s in texts(res['popup'][1])]
i = t.index('Power-off Style:') if 'Power-off Style:' in t else -1
check('setting: Style\'s OK opens "Power-off Style:" with CG100+, Your Screen, Your Own File, Casio, Off (V210OFF)', i >= 0 and t[i + 1:] == ['CG100+', 'Your Screen', 'Your Own File', 'Casio', 'Off'], t[-6:])

with tempfile.TemporaryDirectory() as st:
    _, e = sim(PAGE + ' OK OK 4', extra={'SIM_STORE': st})
    cfg = open(os.path.join(st, 'CG100P.CFG'), 'rb').read() if os.path.exists(os.path.join(st, 'CG100P.CFG')) else b''
    v2 = row_value(e)
    check('setting: 4 picks Casio: the row says Casio, kept in CG100P.CFG (its slot, %d, is 2)' % CFGSLOT,
          v2 and v2[1] == 'Casio' and v2[0] >= 200 and len(cfg) > 12 + CFGSLOT and cfg[12 + CFGSLOT] == 2, (v2, cfg[12 + CFGSLOT] if cfg else None))
    _, e3 = sim(PAGE + ' OK OK 5', extra={'SIM_STORE': st})
    v3 = row_value(e3)
    check('setting: 5 picks Off: the row says Off', v3 and v3[1] == 'Off' and v3[0] >= 200, v3)
    _, e4 = sim(PAGE + ' OK OK 4', extra={'SIM_STORE': st})
    # Casio: the OS's own off
    cfgc = open(os.path.join(st, 'CG100P.CFG'), 'rb').read()
with tempfile.TemporaryDirectory() as st:
    open(os.path.join(st, 'CG100P.CFG'), 'wb').write(cfgc)
    _, ec = sim('1 PLUS 2 EXE SHIFT AC ON', 'calc', {'SIM_STORE': st})
    fc = frames(ec)
    check('setting: Casio: SHIFT AC is the OS\'s own off: PowerOff(1), its message over the screen, no picture, the screen at ON',
          fc[:3] == ['os-message', 'os-off', 'os-wake'] and re.search(r'OS PowerOff\(1\): its screen [1-9]\d* of', ec)
          and 'OFF played' not in ec and 'off-black' not in fc, fc[:5])
with tempfile.TemporaryDirectory() as st:
    open(os.path.join(st, 'CG100P.CFG'), 'wb').write(cfgc)
    _, ea = sim('1 PLUS 2 EXE PAUSE=600000 PAUSE=1000 ON', 'calc', {'SIM_STORE': st, 'SIM_PAUSELOG': '1'})
    check('setting: Casio: Auto Power Off the same: PowerOff(1), no picture',
          'POWER OFF' in ea and 'OFF played' not in ea and 'OS PowerOff(1)' in ea and 'off-black' not in frames(ea),
          re.findall(r'^(?:OFF|OS P|POWER).*', ea, re.M)[:4])
_, ed = sim('1 PLUS 2 EXE SHIFT AC ON', 'calc')
check('setting: CG100+ (the default) still plays the picture, then PowerOff(0) over black',
      'OFF played' in ed and 'OS PowerOff(0): its screen 0 of' in ed, re.findall(r'^(?:OFF|OS P).*', ed, re.M)[:3])

# 4. file -------------------------------------------------------------------------------------
def want_file(mode):
    p = bytearray(payload)
    p[8:12] = struct.pack('>I', mode)
    head = b'CUHF' + struct.pack('>HHII', 1, 1, 0, 0)
    ent = struct.pack('>HHIIIIII4x', 1, 0, 48, len(p), 0x8C000000, 0x8C000000 + pentry, fnv1a(p), made_of(mode))
    return head + ent + bytes(p)


def stub_accepts(f):
    """cu-loader src/blob/hooks.S's checks (tests/check-hooks.py runs them): the entry it would run, or None"""
    if len(f) < 48 or f[:4] != b'CUHF' or struct.unpack('>H', f[4:6])[0] != 1:
        return None
    n = struct.unpack('>H', f[6:8])[0]
    if not 1 <= n <= 8:
        return None
    for i in range(n):
        hid, fl, off, size, link, ent, sm = struct.unpack('>HHIIIII', f[16 + 32 * i:40 + 32 * i])
        if hid != 1:
            continue
        ok = link == 0x8C000000 and 0 < size <= 0x28800 and link <= ent < link + size and not ent & 1 \
            and fnv1a(f[off:off + size]) == sm and off + size <= len(f)
        return (off, size, ent) if ok else None
    return None


HF = 'CUHOOKS.BIN'
with tempfile.TemporaryDirectory() as st:
    sim('AC', 'os', {'SIM_STORE': st})
    check('file: no hook in the OS image (no SIM_OSHOOK): no CUHOOKS.BIN written', not os.path.exists(os.path.join(st, HF)))
with tempfile.TemporaryDirectory() as st:
    hk = {'SIM_STORE': st, 'SIM_OSHOOK': '1', 'SIM_CLOCKLOG': '1'}
    _, e = sim('AC', 'os', hk)
    f1 = open(os.path.join(st, HF), 'rb').read() if os.path.exists(os.path.join(st, HF)) else b''
    check('file: with the hook: a fresh CG100+ writes CUHOOKS.BIN at start, the payload in mode 1 (%d bytes)' % len(f1),
          f1 == want_file(1) and 'FILE WRITE CUHOOKS.BIN' in e, len(f1))
    acc = stub_accepts(f1)
    check('file: its bytes are what the hook\'s stub takes (CUHF layout 1, power-off at link 0x8C000000, entry +%d, sum)' % pentry,
          acc == (48, plen, 0x8C000000 + pentry), acc)
    _, e = sim('AC', 'os', hk)
    check('file: the next start, the file right: not written again', 'FILE WRITE CUHOOKS.BIN' not in e and 'FILE DELETE CUHOOKS.BIN' not in e)
    _, e = sim(PAGE + ' OK OK 5', 'os', hk)
    f0 = open(os.path.join(st, HF), 'rb').read() if os.path.exists(os.path.join(st, HF)) else b''
    check('file: Off: written again in mode 0 (black at once), the stub takes it', f0 == want_file(0) and stub_accepts(f0))
    _, e = sim(PAGE + ' OK OK 4', 'os', hk)
    check('file: Casio: deleted (the OS\'s own off outside CG100+ too)', not os.path.exists(os.path.join(st, HF)) and 'FILE DELETE CUHOOKS.BIN' in e)
    _, e = sim('AC', 'os', hk)
    check('file: Casio, the next start: nothing written or deleted', 'CUHOOKS' not in e)
    _, e = sim(PAGE + ' OK OK 1', 'os', hk)
    f1b = open(os.path.join(st, HF), 'rb').read() if os.path.exists(os.path.join(st, HF)) else b''
    check('file: CG100+ again: the payload in mode 1 again', f1b == want_file(1))
    _, e = sim('AC', 'os', dict(hk, SIM_VANILLA='1'))
    check('file: the extras off (Casio\'s own screens): deleted', not os.path.exists(os.path.join(st, HF)))
FILE1 = want_file(1)

# 5. os ---------------------------------------------------------------------------------------
def find_sh4():
    for d in [os.path.expanduser('~/dev/cu-loader-v1pwr')] + sorted(glob.glob(os.path.expanduser('~/dev/cu-loader*'))):
        p = os.path.join(d, 'tests', 'sh4.py')
        img = os.path.join(d, 'build', 'os-2.20-cu-876.bin')
        if os.path.exists(p) and 'self.io' in open(p).read() and os.path.exists(img) \
                and open(img, 'rb').read()[0xB01000:0xB01004] == b'CUHK':
            return p, img
    return None, None


SH4, IMG = find_sh4()
OS_JOB = r'''
import sys, struct
sys.path.insert(0, %(dir)r)
from sh4 import Cpu, Stop, put_log, record, EXAM_OFF
W, H = 396, 224
img = open(%(img)r, 'rb').read()
FILE = open(%(file)r, 'rb').read()
cpu = Cpu(put_log(img, [record(EXAM_OFF)]))
cpu.max_steps = 200_000_000
for base, size in ((0xFE200000, 0x200000), (0xE5007000, 0x2000), (0xE5017000, 0x2000), (0xE5200000, 0x1000)):
    cpu.map(base, size)
cpu.map(0xA4050162, 2)                          # batteries (no cable)
class Panel:
    def __init__(s, version):
        s.rs = 0; s.reg = None; s.version = version; s.px = [0x5555] * (W * H); s.vals = []
        s.at = 0; s.y0 = 0; s.y1 = H - 1; s.reads = 0; s.shots = []
        s.win = {0x210: 6, 0x211: 389, 0x212: 4, 0x213: 219}     # the OS's own window (old panel)
    def write(s, n, v):
        if not s.rs:
            s.reg = v; s.vals = []; s.reads = 0
            if v in (0x2c, 0x202):
                s.shots.append(bytes(struct.pack('<%%dH' %% (W * H), *s.px)))
                s.at = s.y0 * W
            return
        if s.reg in (0x2c, 0x202):
            if s.at < (s.y1 + 1) * W: s.px[s.at] = v
            s.at += 1; return
        s.vals.append(v)
        if s.reg == 0x2b and len(s.vals) == 4: s.y0 = (s.vals[0] << 8) | s.vals[1]; s.y1 = (s.vals[2] << 8) | s.vals[3]
        if s.reg in s.win: s.win[s.reg] = v
        if s.reg == 0x212: s.y0 = v
        if s.reg == 0x213: s.y1 = v
    def read(s, n):
        if s.reg == 0xda:
            s.reads += 1; return s.version if s.reads == 2 else 0
        return s.win.get(s.reg, 0)
class Port:
    def __init__(s, p): s.p = p; s.v = 0x10
    def read(s, n): return s.v
    def write(s, n, v): s.v = v; s.p.rs = (v >> 4) & 1
class Clock:
    def __init__(s): s.n = 0; s.c = 0
    def read(s, n):
        s.c += 1
        if s.c %% 3 == 0: s.n = (s.n + 1) & 0x7f
        return s.n
    def write(s, n, v): pass
class Zero:
    def read(s, n): return 0
    def write(s, n, v): pass
p = Panel(%(version)d)
cpu.io[0xB4000000] = p
cpu.io[0xA405013C] = Port(p)
cpu.io[0xA413FEC0] = Clock()
cpu.io[0xFE00802C] = Zero()
win0 = dict(p.win)
calls = []
fds = {}
def t_exam(c): calls.append('exam'); c.r[0] = 0
def t_open(c): calls.append('open'); fds[3] = True; c.r[0] = 3
def t_read(c):
    calls.append('read'); d = FILE[c.r[7]:c.r[7] + c.r[6]]; c.put(c.r[5], d); c.r[0] = len(d)
def t_close(c): calls.append('close'); fds[c.r[4]] = False; c.r[0] = 0
def t_spuinit(c): calls.append('spuinit')
def t_spualloc(c): calls.append('spualloc'); c.r[0] = 0xFE200010
off = {}
def t_off(c):
    off['r4'] = c.r[4]; c.stops.add(c.pr)
vram0 = bytes((i * 7) & 0xFF for i in range(0x28800))
cpu.put(0xAC000000, vram0)
cpu.traps.update({0x80308A8C: t_exam, 0x803985FC: t_open, 0x8039877A: t_close, 0x80398AEE: t_read,
                  0x8029A0B6: t_spuinit, 0x8029A1C6: t_spualloc, 0x80306F50: t_off})
entry = struct.unpack('>I', img[0xB01000 + 16 + 12:0xB01000 + 16 + 16])[0]
ran_outside = set()
plen = %(plen)d
_exec = cpu.exec
def exec_(pc, slot):
    if not (0xA0B01000 <= pc < 0xA0B02000 or 0x8C000000 <= pc < 0x8C000000 + plen):
        ran_outside.add(pc)
    return _exec(pc, slot)
cpu.exec = exec_
cpu.r[4] = 1; cpu.r[15] = 0x8C0F0000; cpu.pr = 0x8CF00000; cpu.sr = 0x40000000
cpu.stops.add(0x8CF00000)
try:
    cpu.run(entry); err = ''
except Stop as e:
    err = str(e)
open(%(out)r, 'wb').write(b''.join(struct.pack('<i', 0) + s for s in p.shots[1:] + [bytes(struct.pack('<%%dH' %% (W * H), *p.px))]))
print(repr(dict(err=err, off=off.get('r4'), calls=calls, steps=cpu.steps, vram=cpu.get(0xAC000000, 0x28800) == vram0,
                win=p.win == win0, closed=not any(fds.values()), sr=cpu.sr, outside=sorted(ran_outside)[:4])))
'''


def os_run(version):
    out = os.path.join(TMP, 'os-%d.bin' % version)
    fpath = os.path.join(TMP, 'CUHOOKS.BIN')
    script = OS_JOB % dict(dir=os.path.dirname(SH4), img=IMG, file=fpath, out=out, version=version, plen=plen)
    p = subprocess.run([sys.executable, '-I', '-c', script], capture_output=True, text=True, timeout=3600)
    try:
        r = eval(p.stdout.strip().splitlines()[-1])
    except Exception:
        r = dict(err=p.stderr[-300:])
    return r, [f for _, f in read_frames(out)] if os.path.exists(out) else []


if SH4 and REF:
    open(os.path.join(TMP, 'CUHOOKS.BIN'), 'wb').write(FILE1)
    with ThreadPoolExecutor(2) as ex:
        runs = list(ex.map(os_run, (82, 0x1526)))
    def moments(shots):
        """for each panel the first moment at or after the one before whose frame it is (None: none)"""
        out, at = [], 0
        for s in shots:
            t = next((t for t in ALL_T if t >= at and REF[t] == s), None)
            out.append(t)
            if t is None:
                break
            at = t
        return out
    for (r, shots), name in zip(runs, ('new panel (version 82)', 'old panel (R61524)')):
        ts = moments(shots)
        check('os: %s: the OS image\'s SHIFT AC hook ran CG100+\'s file\'s payload (%d instructions) and switched off with PowerOff(0)'
              % (name, r.get('steps', 0)), not r.get('err') and r.get('off') == 0 and r.get('calls') ==
              ['exam', 'open', 'read', 'spuinit', 'spualloc', 'read', 'close'], r)
        check('os: %s: every panel between frames is one of CG100+\'s frames (%d), the still first, rising in time, black last'
              % (name, len(shots)), shots and None not in ts and ts[0] == 0 and ts == sorted(ts) and ts[-1] == END, ts)
        check('os: %s: the OS\'s VRAM, its window registers and SR as they were; the file closed' % name,
              r.get('vram') and r.get('win') and r.get('closed') and r.get('sr') == 0x40000000, r)
        check('os: %s: every instruction run was the hook\'s (0xA0B01000) or the payload\'s: no other code (the OS\'s routines are stand-ins)' % name,
              'outside' in r and not r['outside'], r.get('outside'))
else:
    print('v1pwrtest: no cu-loader v1pwr (tests/sh4.py with io, build/os-2.20-cu-876.bin with the hooks): os not run')
    for _ in range(8):
        check('os: (cu-loader v1pwr not here)', False)

# 7. off -------------------------------------------------------------------------------------
# PWR1 hands CG100+'s off to the OS's PowerOff (lib/power.c); CG100+ and the hook call it with 0
# (no message: the picture was CG100+'s), the OS's SHIFT AC with 1. Here: the two are the same off.
# OS 02.20's PowerOff run in sh4.py with every routine it calls stood in (each returns 0, its
# order kept): both reach the same sleep step with the same calls from where they join.
OFF_JOB = r'''
import sys
sys.path.insert(0, %(dir)r)
from sh4 import Cpu, Stop
img = open(%(img)r, 'rb').read()
PO, LEN, SLEEP = 0x80306F50, 0x4D0, 0x80306C64
def u16(a): o = a - 0x80000000; return (img[o] << 8) | img[o + 1]
def u32(a): o = a - 0x80000000; return int.from_bytes(img[o:o + 4], 'big')
targets = set()
for pc in range(PO, PO + LEN, 2):
    op = u16(pc)
    if op >> 12 == 0xB:
        d = op & 0xFFF; d = d - 0x1000 if d & 0x800 else d
        targets.add(pc + 4 + 2 * d)
    if op >> 12 == 0xD:
        v = u32((pc & ~3) + 4 + (op & 0xFF) * 4)
        if 0x80000000 <= v < 0x80B00000 or 0xA0000000 <= v < 0xA0B00000:
            targets.add(v)
targets = {t for t in targets if not PO <= t < PO + LEN}
out = {}
for r4 in (0, 1):
    cpu = Cpu(img)
    cpu.max_steps = 100000
    for b, n in ((0xA4000000, 0x1000000), (0xFE000000, 0x100000), (0xFF000000, 0x100000)):
        cpu.map(b, n)
    seq = []
    def mk(t):
        def f(c):
            seq.append(t)
            c.r[0] = 0
            if t == SLEEP:
                raise Stop('sleep')
        return f
    for t in targets: cpu.traps[t] = mk(t)
    cpu.r[4] = r4; cpu.r[15] = 0x8C0F0000; cpu.pr = 0x8CF00000; cpu.stops.add(0x8CF00000)
    try: cpu.run(PO); end = 'returned'
    except Stop as e: end = str(e)
    out[r4] = (end, seq)
print(repr(out))
'''
STOCK = [p for p in (os.path.expanduser('~/dev/cu-loader/testdata/os/os-2.20-stock-876.bin'),
                     os.path.expanduser('~/dev/cg100/os-images/os-2.20.bin')) if os.path.exists(p)]
if SH4 and STOCK:
    import hashlib
    p = subprocess.run([sys.executable, '-I', '-c', OFF_JOB % dict(dir=os.path.dirname(SH4), img=STOCK[0])],
                       capture_output=True, text=True, timeout=300)
    try:
        o = eval(p.stdout.strip().splitlines()[-1])
    except Exception:
        o = {0: ('?', []), 1: ('?', [])}
    (e0, s0), (e1, s1) = o[0], o[1]
    j0 = s0.index(0xA00204EA) if 0xA00204EA in s0 else -1
    j1 = s1.index(0xA00204EA) if 0xA00204EA in s1 else -1
    check('off: OS 02.20 PowerOff(0) and PowerOff(1) reach the same sleep step (0x80306C64) with the same %d calls from where '
          'they join (0xA00204EA)' % (len(s0) - j0 if j0 >= 0 else 0),
          e0 == e1 == 'sleep' and j0 >= 0 and j1 >= 0 and s0[j0:] == s1[j1:] and s0[-1] == 0x80306C64,
          (e0, e1, [hex(x) for x in s0], [hex(x) for x in s1]))
    check('off: before that they differ only as read from the code: PowerOff(1) its message (0x8030753E), PowerOff(0) the '
          'backlight and display calls (0x800747B8, 0x8007C492, 0x801102A6)',
          s1[:j1] == [0x8039848E, 0x80293B5A, 0x8030753E, 0x8029C648] and
          s0[:j0] == [0x8039848E, 0x80293B5A, 0x800747B8, 0x8007C492, 0x801102A6], ([hex(x) for x in s0[:j0]], [hex(x) for x in s1[:j1]]))
else:
    check('off: (no stock 02.20 image or cu-loader v1pwr\'s sh4.py here)', False)
    check('off: (not run)', False)

# 6. src --------------------------------------------------------------------------------------
mainc = open('../src/main.c').read()
sysc = open('../src/sysapp.c').read()
kw = open('../src/keywait.c').read()
oh = open('../src/oshook.c').read()
bc = open('../src/boot.c').read()
check('src: main.c: the loader\'s start flag and the hook file are looked at after the start (V200SNAP: settings_files_check), the flag first',
      'settings_files_check();' in mainc and 'oshook_sync();' not in mainc
      and re.search(r'files_dirty = false; hook_due = true; settings_start_sync\(\);.*?hook_due = false; oshook_begin\(\);', open('../src/settings.c').read(), re.S) is not None)
# V101FIX: the files are written later (settings_flush: the idle pause, power-off, leaving), never at the key
check('src: sysapp.c: a new Power-off Effect is kept, CG100P.CFG and CUHOOKS.BIN written later (V101FIX)', re.search(
    r'set_v\[item\] = \(uint8_t\)v;\s*if\(item == SI_OFFANIM\) off_styles_changed\(\);[^}]*?settings_files_later\(\);', sysc) is not None
    and re.search(r'bool settings_flush_step\(void\)\s*\{.*?cfg_write\(\).*?oshook_begin\(\);', open('../src/settings.c').read(), re.S) is not None)
check('src: keywait.c: Casio (or the extras off) is the OS\'s off with its message',
      'static bool os_off_casio(void) { return !os_extras || set_v[SI_OFFANIM] == 2 || (set_v[SI_OSSAVE] & 1); }' in kw
      and 'power_off_quiet = own || off_quiet;' in kw)
check('src: oshook.c: the file only when the image\'s table says so (CUHK, layout 1, this OS version, a power-off slot)',
      '(uint8_t const *)0x80B01000' in oh and '"CUHK"' in oh and 't[17 + 16 * i] == 1' in oh and 'if(!oshook_present()) return;' in oh)
check('src: boot.c: in CG100+ the row hooks are nothing (BOOT_ROW is the row in the frame, BOOT_ROW_DONE / BOOT_ROWS nothing)',
      '#define BOOT_ROW(base, y)       ((base) + (y) * W)' in bc and '#define BOOT_ROW_DONE(y, row)   ((void)0)' in bc)

# previews ------------------------------------------------------------------------------------
if PREVIEWS and HOOK_FRAMES:
    from PIL import Image
    d = os.path.join(ROOT, 'shots', 'v1pwr')
    os.makedirs(d, exist_ok=True)
    def img(b):
        px = struct.unpack('<%dH' % (W * H), b)
        im = Image.new('RGB', (W, H))
        im.putdata([((c >> 11) << 3 | (c >> 13), ((c >> 5) & 63) << 2 | ((c >> 9) & 3), (c & 31) << 3 | ((c >> 2) & 7)) for c in px])
        return im
    for i, (t, b) in enumerate(HOOK_FRAMES):
        img(b).save(os.path.join(d, 'off-%02d-%03dms.png' % (i, t)))
    cols = 8
    rows_ = (len(HOOK_FRAMES) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W // 2 + 4), rows_ * (H // 2 + 4)), (40, 40, 40))
    for i, (t, b) in enumerate(HOOK_FRAMES):
        sheet.paste(img(b).resize((W // 2, H // 2)), ((i % cols) * (W // 2 + 4), (i // cols) * (H // 2 + 4)))
    sheet.save(os.path.join(d, 'off-sheet.png'))
    print('v1pwrtest: %d frames and off-sheet.png in %s' % (len(HOOK_FRAMES), d))

shutil.rmtree(TMP, ignore_errors=True)
print('v1pwrtest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
