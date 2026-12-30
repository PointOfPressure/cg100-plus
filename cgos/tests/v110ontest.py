#!/usr/bin/env python3
"""V110FIXES (Sayer, 21 Dec): switching off and on: no white flash at ON, and the calculator's own User Name.

1. dark    lib/power.c cg_power_dark_build, on the OS's bytes (os-2.20.bin): the copy of PowerOff is the OS's but for
           its calls (each to a jump to where the OS's call went), the wake without the backlight's step, the panel's
           start with duty 0 and a black fill; any other byte in the OS: nothing is built (the plain PowerOff is used).
           v103powertest measures the light on the emulated panel
2. record  lib/osuser.c cg_user_last: the newest record of the OS's log (empty, one, several, a cut one, full)
3. hook    the picture the loader's hook plays when Casio's own screens are switched off has the name exactly where
           CG100+'s has it, at every moment (v1pwrhook.c, v1pwrref.c; v1pwrtest does the same with no name)
4. sim     the name typed in System > User Name is on the power-off picture, where Casio's message has it (bottom
           right, the name over the organization); with none the picture is as before; the hook's file follows it
    python3 tests/v110ontest.py [-v]"""
import ctypes, os, re, shutil, struct, subprocess, sys, tempfile
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
SIM = os.environ.get('SIM', '../sim/build/sim')
OS_IMG = os.environ.get('CG100_OS', os.path.expanduser('~/dev/cg100/os-images/os-2.20.bin'))
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


TMP = tempfile.mkdtemp()
rom = open(OS_IMG, 'rb').read()

# 1. dark -------------------------------------------------------------------------------------------------
so = os.path.join(TMP, 'p.so')
subprocess.run(['cc', '-O1', '-shared', '-fPIC', '-DCG_POWER_HOST', '-o', so, '../../lib/power.c'], check=True)
P = ctypes.CDLL(so)
N = int(re.search(r'#define CG_POWER_DARK (\d+)', open('../../lib/power.h').read()).group(1))


def build(r, at):
    b = ctypes.create_string_buffer(N)
    return P.cg_power_dark_build(b, ctypes.c_uint32(at), r), b.raw


check('dark: its size fits CG_POWER_DARK', 0 < P.cg_power_dark_build(None, ctypes.c_uint32(0), rom) <= N, N)
AT = 0x8C100000
n, code = build(rom, AT)
check('dark: built, as long as it says', n == P.cg_power_dark_build(None, ctypes.c_uint32(0), rom), n)
check('dark: only at a 4-aligned address', build(rom, AT + 2)[0] == 0)
PO, LEN, PANEL, PLEN, WAKE = 0x306F50, 0x4D0, 0x73FB0, 0x8D0, 0x80307420
w16 = lambda b, i: b[i] << 8 | b[i + 1]
w32 = lambda b, i: struct.unpack('>I', b[i:i + 4])[0]


def target(b, i, base):
    d = w16(b, i) & 0xfff
    return base + i + 4 + 2 * (d - 0x1000 if d & 0x800 else d)


off = [i for i in range(0, LEN, 2) if code[i:i + 2] != rom[PO + i:PO + i + 2]]
check('dark: PowerOff is the OS\'s but for 10 calls', len(off) == 10 and all(w16(code, i) >> 12 == 0xB for i in off), off)
to = {}
for i in off:
    t = target(code, i, 0)
    to[target(rom[PO:PO + LEN], i, 0x80000000 + PO)] = w32(code, t + 8) if code[t:t + 8] == bytes.fromhex('d101412b00090009') else None
check('dark: each goes to a jump to where the OS\'s call went; the wake\'s to the copy\'s own',
      all((AT + LEN <= v < AT + N) if k == WAKE else v == k for k, v in to.items() if v is not None) and None not in to.values() and WAKE in to,
      {hex(k): v and hex(v) for k, v in to.items()})
lits = [w32(code, i) for i in range(LEN, N - 3, 4)]
check('dark: the wake never calls the backlight\'s level (0x80074A7E)', 0x80074A7E not in lits)
at = code.index(rom[PANEL:PANEL + 32])
po = [i for i in range(0, PLEN, 2) if code[at + i:at + i + 2] != rom[PANEL + i:PANEL + i + 2]]
ch = {(w16(rom, PANEL + i), w16(code, at + i)) for i in po if w16(rom, PANEL + i) >> 12 != 0xB}
check('dark: the panel\'s start: its calls, duty 0xD2 to 0, the white fill to black; nothing else', ch == {(0xE4FF, 0xE400), (0xE2D2, 0xE200)}, ch)
bad = []
for where in (PO, PO + 0x123, PO + LEN - 1, 0x307420, 0x30765C, PANEL, PANEL + 0x300, PANEL + PLEN - 1):
    b = bytearray(rom)
    b[where] ^= 1
    if build(bytes(b), AT)[0]: bad.append(hex(where))
check('dark: a byte different anywhere in what it copies: nothing built', not bad, bad)
pw = open('../../lib/power.c').read()
fn = pw[pw.index('bool cg_power_off_with('):]
check('dark: only with CG100+\'s own wake (cg_power_wake), which draws and then lights the backlight',
      re.search(r'if\(cg_power_wake\) cg_power_wake\(\);', fn) and 'SET_LEVEL' in fn and fn.index('cg_power_wake();') < fn.rindex('SET_LEVEL'))

# 2. record -----------------------------------------------------------------------------------------------
so = os.path.join(TMP, 'u.so')
subprocess.run(['cc', '-O1', '-shared', '-fPIC', '-DCG_USER_HOST', '-o', so, '../../lib/osuser.c'], check=True)
U = ctypes.CDLL(so)
U.cg_user_last.restype = ctypes.c_void_p


def last(log):
    b = ctypes.create_string_buffer(log, 0x20000)
    p = U.cg_user_last(b)
    return None if p is None else (p - ctypes.addressof(b)) // 64


def rec(k, tag=0x0fff):
    return struct.pack('>HH20s20s20s', tag, 0, b'Org%d' % k, b'Name%d' % k, b'')


FF = b'\xff' * 0x20000
check('record: an empty log: none', last(FF) is None)
check('record: one', last(rec(1) + FF[64:]) == 0)
check('record: three: the last', last(rec(1) + rec(2) + rec(3) + FF[192:]) == 2)
check('record: one being written when the power went (its mark not set): the one before', last(rec(1) + rec(2, 0xffff) + FF[128:]) == 0)
check('record: a full log: the last of 2048', last(b''.join(rec(k) for k in range(2048))) == 2047)
us = open('../../lib/osuser.c').read()
check('record: written by the OS\'s own function, its bytes checked, the link held off (cg_os_run), never in the sandbox',
      all(s in us for s in ('fnv1a(', 'if(cg_files_sandbox) return false;', 'cg_os_run(GINT_CALL((void *)USER_ADD')))

# 3. hook -------------------------------------------------------------------------------------------------
HK, RF = os.path.join(TMP, 'hk'), os.path.join(TMP, 'rf')
subprocess.run(['cc', '-O2', '-w', '-D_FORTIFY_SOURCE=0', '-o', HK, 'v1pwrhook.c', '../src/fxdraw.c'], check=True)
subprocess.run(['cc', '-O2', '-w', '-DBOOT_NO_PLAY', '-o', RF, 'v1pwrref.c'], check=True)
W, H = 396, 224


def frames(path):
    d = open(path, 'rb').read()
    n = W * H * 2 + 4
    return [(struct.unpack('<i', d[i:i + 4])[0], d[i + 4:i + n]) for i in range(0, len(d), n)]


def both(own):
    env = {k: v for k, v in os.environ.items() if k != 'OWNER'}
    if own: env['OWNER'] = '1'
    a, b = os.path.join(TMP, 'a'), os.path.join(TMP, 'b')
    subprocess.run([HK, '1', '100', '0', a], env=env, capture_output=True, check=True)
    fr = frames(a)
    subprocess.run([RF, b] + [str(t) for t, _ in fr], env=env, check=True)
    return fr, dict(frames(b))


fr, ref = both(True)
fr0, ref0 = both(False)
bad = [t for t, f in fr if ref[t] != f]
check('hook: with a name: each of its %d panels is CG100+\'s frame, every pixel' % len(fr), len(fr) == 50 and not bad, bad[:8])
px = lambda f: {(i % W, i // W) for i in range(W * H) if f[2 * i:2 * i + 2] != fr0[0][1][2 * i:2 * i + 2]}
d = px(fr[0][1])
check('hook: the still differs from the one with no name only in the name\'s place (x 150-381, y 180-215)',
      d and min(x for x, y in d) >= 150 and max(x for x, y in d) <= 381 and min(y for x, y in d) >= 180 and max(y for x, y in d) <= 215)
check('hook: the end is black with a name too', fr[-1][1] == bytes(W * H * 2))

# 4. sim --------------------------------------------------------------------------------------------------
def sim(keys, store, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    d = tempfile.mkdtemp()
    e.update(SIM_APP='os', SIM_STORE=store, SIM_PANEL='1', SIM_FRAMELOG='1', SIM_FRAMEDIR=d, SIM_CLOCKLOG='1', **kw)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    fr = {f: open(os.path.join(d, f), 'rb').read()[-W * H * 3:] for f in ['000-off-still.ppm'] if os.path.exists(os.path.join(d, f))}
    shutil.rmtree(d)
    return p.stderr.decode('latin1'), fr


def still(fr):
    """CG100+'s picture before it goes"""
    return fr.get('000-off-still.ppm', b'')


USER = 'TAN UP UP OK DOWN '  # System > Password & Username (the last row but CG100+'s), Username lit; its alpha lock is on: XTT A, FRAC B, SQRT C
a, b = tempfile.mkdtemp(), tempfile.mkdtemp()
_, f0 = sim('SHIFT AC', a)
_, _ = sim(USER + 'XTT FRAC SQRT DOWN FRAC FRAC EXE BACK HOME', b)
e1, f1 = sim('SHIFT AC', b)
s0, s1 = still(f0), still(f1)
df = [(i // 3 % W, i // 3 // W) for i in range(0, len(s0), 3) if s0[i:i + 3] != s1[i:i + 3]]
xs, ys = [x for x, y in df], [y for x, y in df]
check('sim: ABC over BB typed in User Name: on the power-off picture, bottom right', df and min(xs) > 330 and 376 <= max(xs) <= 381
      and min(ys) >= 180 and max(ys) <= 215, (min(xs or [0]), max(xs or [0]), min(ys or [0]), max(ys or [0])))
rows = sorted(set(ys))
check('sim: two lines, 19 rows apart', any(y not in rows for y in range(min(rows or [0]), max(rows or [0]))) and 28 <= len(range(rows[0], rows[-1])) <= 36, rows)
check('sim: white letters', all(s1[3 * (W * y + x)] > 240 for x, y in df[:200]))
# (a line ending in O: its last row is narrower than the letter, which used to cut both lines at that column)
CAS, FULL = 'SQRT XTT MUL COS 9', 'SIN XTT 8'       # CASIO; HAN, whose last letter is as wide in every row
pics = []
for org in (CAS, FULL):
    n = tempfile.mkdtemp()
    sim(USER + CAS + ' DOWN ' + org + ' EXE BACK HOME', n)
    pics.append(still(sim('SHIFT AC', n)[1])[3 * W * 180:3 * W * 195])
    shutil.rmtree(n)
check('sim: CASIO over CASIO: no letter cut at the right (the line as it is over a full-width one)', pics[0] and pics[0] == pics[1])
_, _ = sim(USER + 'AC DOWN AC EXE BACK HOME', b)
_, f2 = sim('SHIFT AC', b)
check('sim: the name emptied: the picture as with none', still(f2) == s0)
c = tempfile.mkdtemp()
e, _ = sim('PAUSE=100', c, SIM_OSHOOK='1')
rd = lambda: open(os.path.join(c, 'CUHOOKS.BIN'), 'rb').read() if os.path.exists(os.path.join(c, 'CUHOOKS.BIN')) else b''
h0 = rd()
sim(USER + 'XTT FRAC SQRT EXE BACK HOME', c, SIM_OSHOOK='1')
h1 = rd()
sim('PAUSE=100', c, SIM_OSHOOK='1')
check('sim: the hook\'s file is written again with the name (the off from Casio\'s screens has it too)', h0 and h1 and h0 != h1 and len(h0) == len(h1), (len(h0), len(h1)))
check('sim: ... and not again at the next start', rd() == h1)
for d in (a, b, c, TMP): shutil.rmtree(d, ignore_errors=True)
print('v110ontest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
