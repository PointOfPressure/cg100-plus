#!/usr/bin/env python3
r"""V103POWER (Sayer, 20 Dec 20:18: "speed of powering off and powering on, fixing the double flash, booting straight
into cg+ is finnicky"). Every power path frame by frame in cgemu, with timings; the fixes' host and simulator checks.

cgemu (PRIVATE: Casio's OS 02.20 + storage unlock from Sayer's dump, as tests/v101emu.py; the loader's mpm.bin from
~/dev/cu-loader-v103power if built, else v1release's; this CGOS.g3a installed through the welcome tour). The driver
(tests/v103power_emu/main.go) logs every change of the panel ("T ms lit fnv png") and of the OS's backlight duty
("D ms duty v"): a frame sent while the duty is 0, or with the panel off, is dark (not seen). Times are cgemu ms
(45M instructions a second: CPU-bound steps are slower there than on the calculator).
  - ON at a cold start, Start in CG100+ On: Casio's HOME (the OS's, drawn before the start event) for at most
    10 ms, then black (the loader, before its file reads), then CG100+'s HOME and nothing between
  - SHIFT AC in CG100+ (Power-off Effect CG100+, Off, Casio), in Calculate, outside CG100+ (Start On and Off),
    Auto Power Off in and outside: after the screen is black nothing more is seen (the backlight dark before
    the save's busy circle and PowerOff's white work area, 02.20 0x80307040)
  - ON after those: the screen as it was (SHIFT's indicator gone, in an editor too), nothing seen before it
    (V110FIXES: the OS's white wake dark and black); outside CG100+ with Start On: the OS's restart, then black, then CG100+'s HOME
  - an OS image without the start hook (the table's magic swapped, as an OS from before Casio Unlocked 1.0):
    System > CG100+ > Start in CG100+ says why and stays Off
host: lib's LZ unpacker (one period at a time) against a byte-at-a-time one, every packed image and random streams.
sim: SIM_NOSTART's messages (System and the welcome tour), the backlight dark before PowerOff, the wake frame.
src: the wiring.
    python3 tests/v103powertest.py [-v]"""
import os, random, re, shutil, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import emustore
import partfiles
import v101emu as E
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, why))


SIM = '../sim/build/sim'
HOMED = os.path.expanduser('~')
WORK = os.environ.get('CG_V103_WORK', os.path.join(HERE, 'out', 'v103power'))    # a folder a worktree: lanes run at once
LOADER = os.environ.get('CU_MPM_V103', os.path.join(HOMED, 'dev/cu-loader-v103power/build/mpm.bin'))
if not os.path.exists(LOADER):
    LOADER = E.MPM
G3A = os.environ.get('CG_V103_G3A', E.NORMAL)        # (another build: CG_V103_G3A; its states apart, WORK by CG_V103_WORK)


# ---- src -----------------------------------------------------------------------------------------
kw = open('../src/keywait.c').read()
po = kw[kw.index('static void power_off('):]
po = po[:po.index('\n}\n')]
check('src: keywait.c: the backlight dark (os_hw_dark) after the screen is black and before the save',
      po.index('off_play(autooff)') < po.index('os_hw_dark()') < po.index('while(save_piece())') < po.index('os_hw_off()'))
check('src: keywait.c: the frame kept for ON without SHIFT\'s indicator (os_mod_unpatch)', 'os_mod_unpatch(gint_vram)' in po)
check('src: keywait.c: an editor\'s own icon under ours: the status bar\'s colour (mod_drawn compared)',
      'memcmp(mod_under, mod_drawn' in kw)
oh = open('../hook/offhook.c').read()
check('src: offhook.c: panel_dark before each panel_close (the payload: the backlight dark at the end of its picture)',
      oh.count('panel_dark(') >= 3 and all(oh.rfind('panel_dark(', 0, m.start()) > oh.rfind('\n}', 0, m.start())
                                          for m in re.finditer(r'panel_close\(\);', oh) if 'static' not in oh[m.start() - 20:m.start()]))
th = open('../src/theme.c').read()
check('src: theme.c: theme_set untags the frame only when it was tagged (40 ms a pass, twice a start)',
      'int was = theme_cur;' in th and 'if(!theme_cur && was)' in th)
sy = open('../../lib/sys.c').read()
check('src: lib/sys.c: cg_init waits for keys only when one is down (30 ms of every start)',
      re.search(r'if\(key_any_down\(\)\)\s*key_wait_release\(\);', sy) is not None)
sa, ob, ohk = open('../src/sysapp.c').read(), open('../src/onboard.c').read(), open('../src/oshook.c').read()
check('src: Start in CG100+ refused with a reason in Power Properties and the welcome tour (sys_start_no)',
      'sys_start_no(draw_power)' in sa and 'sys_start_no(draw_cg)' in sa and 'cg_load_tag(0x21)' in ohk
      and '(oshook_present() & 4)' in ohk)
pr = open('../../lib/putrecv.c').read()
lz = re.search(r'(__attribute__\(\(optimize\("O2"\)\)\)\s*)?int cg_lz_unpack\(.*?\n}\n', pr, re.S)
check('src: lib/putrecv.c: cg_lz_unpack, O2', lz is not None and 'optimize("O2")' in lz.group(0))

# ---- host: LZ ------------------------------------------------------------------------------------
REF = r'''
static int lz_ref(uint8_t const *s, int slen, uint8_t *dst, int dmax)
{
    uint8_t const *se = s + slen;
    uint8_t *d = dst, *de = dst + dmax;
    while(s < se) {
        int tok = *s++, lit = tok >> 4, b;
        if(lit == 15) do { if(s >= se) return -1; b = *s++; lit += b; } while(b == 255);
        if(lit > se - s || lit > de - d) return -1;
        while(lit--) *d++ = *s++;
        if(s >= se) break;
        if(se - s < 2) return -1;
        int off = s[0] | (s[1] << 8), ml = (tok & 15) + 4;
        s += 2;
        if((tok & 15) == 15) do { if(s >= se) return -1; b = *s++; ml += b; } while(b == 255);
        if(off == 0 || off > d - dst || ml > de - d) return -1;
        while(ml--) { *d = d[-off]; d++; }
    }
    return d - dst;
}
'''
pk = open('../src/packed_assets.c').read()
lzarrays = re.findall(r'static uint8_t const (lz_\w+)\[\d*\]\s*=\s*\{(.*?)\};', pk, re.S)
items = re.findall(r'\{\s*&(img_\w+), (lz_\w+), (\d+) \}', pk)
# { format, flags, colours, width, height, stride, data, palette }: the unpacked size is stride x height
sizes = {m[0]: int(m[2]) * int(m[1]) for m in
         re.findall(r'bopti_image_t (img_\w+)\s*=\s*\{\s*\w+,\s*\w+,\s*\d+,\s*\d+,\s*(\d+),\s*(\d+),', pk)}
ok_src = lzarrays and items and lz
if ok_src:
    c = ['#include <stdio.h>', '#include <stdlib.h>', '#include <string.h>', '#include <stdint.h>', REF,
         lz.group(0).replace('__attribute__((optimize("O2")))', '')]
    for n, body in lzarrays:
        c.append('static uint8_t const %s[] = {%s};' % (n, body))
    known = [(i, l, s) for i, l, s in items if i in sizes]
    c.append('static struct { uint8_t const *lz; int size, raw; } const T[] = {%s};' % ','.join(
        '{%s,%s,%d}' % (l, s, sizes[i]) for i, l, s in known))
    c.append(r'''
static unsigned rs = 1;
static unsigned rnd(void) { rs = rs * 1103515245u + 12345u; return rs >> 8; }
int main(void)
{
    int bad = 0, n = 0; long bytes = 0;
    for(unsigned k = 0; k < sizeof T / sizeof *T; k++) {
        uint8_t *a = calloc(1, T[k].raw + 1), *b = calloc(1, T[k].raw + 1);
        uint8_t const *s = T[k].lz, *se = s + T[k].size; int at = 0, ok = 1;
        while(s + 8 <= se) {
            unsigned c32 = ((unsigned)s[0]<<24)|(s[1]<<16)|(s[2]<<8)|s[3];
            int clen = (int)(c32 & 0x7fffffffu), rlen = (s[4]<<24)|(s[5]<<16)|(s[6]<<8)|s[7];
            s += 8;
            if(at + rlen > T[k].raw) { ok = 0; break; }
            /* V110MERGE: a block whose length has its top bit set is a zlib stream (v110implicit's tabs,
               v110daily's HOME cells), inflated by inflate.c, not this unpacker: their own tests check them */
            if(c32 >> 31) { s += clen; at += rlen; continue; }
            int r1 = lz_ref(s, clen, a + at, rlen), r2 = cg_lz_unpack(s, clen, b + at, rlen);
            if(r1 != r2 || r1 != rlen) ok = 0;
            s += clen; at += rlen;
        }
        if(!ok || at != T[k].raw || memcmp(a, b, T[k].raw)) bad++;
        n++; bytes += T[k].raw; free(a); free(b);
    }
    printf("images %d bytes %ld differ %d\n", n, bytes, bad);
    int fbad = 0;
    for(int t = 0; t < 20000; t++) {
        uint8_t src[96], a[160], b[160];
        int sl = 1 + rnd() % 96, dm = rnd() % 160;
        for(int i = 0; i < sl; i++) src[i] = rnd() % 4 == 0 ? (rnd() % 3) : rnd();
        memset(a, 0xAA, sizeof a); memset(b, 0xAA, sizeof b);
        int r1 = lz_ref(src, sl, a, dm), r2 = cg_lz_unpack(src, sl, b, dm);
        if(r1 != r2 || (r1 >= 0 && memcmp(a, b, r1))) fbad++;
    }
    printf("random 20000 differ %d\n", fbad);
    return 0;
}''')
    td = tempfile.mkdtemp()
    open(os.path.join(td, 'lz.c'), 'w').write('\n'.join(c))
    r = subprocess.run(['cc', '-O1', '-o', os.path.join(td, 'lz'), os.path.join(td, 'lz.c')], capture_output=True, text=True)
    out = subprocess.run([os.path.join(td, 'lz')], capture_output=True, text=True, timeout=120).stdout if r.returncode == 0 else r.stderr[-300:]
    shutil.rmtree(td)
    m = re.search(r'images (\d+) bytes (\d+) differ (\d+)', out)
    check('host: every packed image unpacks to the same bytes as one byte at a time (%s)' % (m.group(0) if m else out),
          m and int(m.group(1)) == len(items) and int(m.group(1)) > 50 and m.group(3) == '0', out)
    m = re.search(r'random 20000 differ (\d+)', out)
    check('host: 20000 random streams: the same result (bytes, or -1 for a bad one)', m and m.group(1) == '0', out)
else:
    check('host: packed_assets.c read', False, 'no arrays')
    check('host: random streams', False)


# ---- sim -----------------------------------------------------------------------------------------
def sim(keys, app='os', extra=None):
    env = dict(os.environ, SIM_APP=app, SIM_RAD='1', SIM_TEXTLOG='1', SIM_FRAMELOG='1')
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_PANEL', 'SIM_FRAMEDIR', 'SIM_NOSTART',
              'SIM_ONBOARD', 'SIM_OSHOOK', 'SIM_PAUSELOG', 'SIM_BOOTLOG'):
        env.pop(k, None)
    env.update(extra or {})
    p = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=300)
    return p.stdout, p.stderr.decode('latin1')


def texts(err):
    i = err.rfind('\nKEY ')
    return [l.split(' ', 3)[3] for l in err[i:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]


ROW = 'TAN DOWN DOWN DOWN DOWN DOWN OK UP'      # V110FIXES: System, Power Properties, Start in CG100+ (On, Off: a list)
jobs = {
    'row': (ROW, {}), 'nsrow': (ROW, {'SIM_NOSTART': '1'}), 'ok': (ROW + ' OK 1', {}), 'ns1': (ROW + ' OK 1', {'SIM_NOSTART': '1'}),
    'ns2': (ROW + ' OK 1', {'SIM_NOSTART': '2'}), 'ns1b': (ROW + ' OK 1 EXE', {'SIM_NOSTART': '1'}),
    'tour': ('RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT UP OK DOWN DOWN DOWN DOWN OK', {'SIM_ONBOARD': '1', 'SIM_NOSTART': '1'}),
    'tourb': ('RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT UP OK DOWN DOWN DOWN DOWN OK EXE', {'SIM_ONBOARD': '1', 'SIM_NOSTART': '1'}),
    'tour0': ('RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT UP OK DOWN DOWN DOWN DOWN', {'SIM_ONBOARD': '1', 'SIM_NOSTART': '1'}),
    'off': ('SHIFT AC', {}), 'offcalc': ('1 2 SHIFT AC', {}),
}
with ThreadPoolExecutor(8) as ex:
    S = dict(zip(jobs, ex.map(lambda j: sim(j[0], extra=j[1]), jobs.values())))
MSG1 = ["This OS can't start CG100+:", 'flash it with Casio Unlocked']
MSG2 = ["This loader can't start CG100+:", 'Add apps with Casio Unlocked']
t = texts(S['ns1'][1])
check('sim: SIM_NOSTART=1 (no start hook): OK on Start in CG100+ says so', t[-2:] == MSG1, t[-3:])
t = texts(S['ns2'][1])
check('sim: SIM_NOSTART=2 (an older loader): its own reason', t[-2:] == MSG2, t[-3:])
check('sim: ... any key closes it and the switch is still Off (the screen as before OK)', S['ns1b'][0] == S['nsrow'][0])      # (greyed: it can't be On)
check('sim: with the start hook: OK turns it On, no message', S['ok'][0] != S['row'][0]
      and not any(m in texts(S['ok'][1]) for m in MSG1 + MSG2))
t = texts(S['tour'][1])
check('sim: the welcome tour\'s Start in CG100+: the same message', t[-2:] == MSG1, t[-3:])
check('sim: ... and it stays Off there', S['tourb'][0] == S['tour0'][0])
for k, what in (('off', 'HOME'), ('offcalc', 'Calculate')):
    e = S[k][1]
    i, j = e.find('BACKLIGHT dark'), e.find('OS PowerOff')
    check('sim: SHIFT AC in %s: the backlight dark after the black frame, before the OS\'s PowerOff' % what,
          0 < e.rfind('off-black', 0, i) < i < j, (i, j))
fd = tempfile.mkdtemp()
shot1, _ = sim('1 2', app='calc', extra={'SIM_PANEL': '1'})
_, e = sim('1 2 SHIFT AC ON', app='calc', extra={'SIM_PANEL': '1', 'SIM_FRAMEDIR': fd})
wk = sorted(f for f in os.listdir(fd) if f.endswith('cg-wake.ppm'))
wake = open(os.path.join(fd, wk[0]), 'rb').read() if wk else b''
shutil.rmtree(fd)
check('sim: Calculate, SHIFT AC, ON: the wake frame is the screen without SHIFT\'s icon', wake and wake == shot1,
      len(wk))

# ---- cgemu ---------------------------------------------------------------------------------------
N = 24
miss = E.missing() + [p for p in (G3A, LOADER) if not os.path.exists(p)]
if miss:
    for i in range(N):
        check('emu: not ready', False, 'needs %s' % miss)
    print('v103powertest: passed %d of %d' % (passed, total))
    sys.exit(0)


def build():
    os.makedirs(WORK, exist_ok=True)
    os.chmod(os.path.dirname(WORK), 0o700)
    os.chmod(WORK, 0o700)
    emustore.link('v103power_emu', os.path.join(WORK, 'drv'))


def drv(*steps, flash=None):
    p = subprocess.run([os.path.join(WORK, 'drv'), flash or E.FLASH] + [s for s in steps if s], capture_output=True,
                       timeout=3600, cwd=WORK)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


def installed(name, tour, flash=None):
    """CG100+'s HOME after the tour: the state, and the flash as it is then"""
    fl, st = os.path.join(WORK, name + '.flash'), emustore.stored(G3A, LOADER)
    st = emustore.after(st, 'launch=CGOS.g3a', 'wait=2000', *tour, 'wait=7000', flash=flash, say=[emustore.STARTED])
    drv('load=' + st, 'saveflash=' + fl, flash=flash)
    return st, fl


build()
NOHOOK = os.path.join(WORK, 'nohook.flash')
fb = bytearray(open(E.FLASH, 'rb').read())
if fb[0xB01000:0xB01004] == b'CUHK':
    fb[0xB01000:0xB01002] = b'UC'           # the table's magic swapped (the image's byte sum unchanged)
if not os.path.exists(NOHOOK) or open(NOHOOK, 'rb').read() != bytes(fb):
    open(NOHOOK, 'wb').write(bytes(fb))
    os.chmod(NOHOOK, 0o600)
(on, onfl), (off, offfl) = installed('on', E.TOUR_START_ON), installed('off', E.TOUR_START_OFF)
nh, _ = installed('nohook', E.TOUR_START_ON, flash=NOHOOK)      # (V200ONB: On by itself only where it can work: Off here)
EXIT = ['TOOLS', 'wait=500', 'EXE', 'wait=3000', 'HOME', 'wait=1500']
SYSROW = lambda n: ['TAN', 'wait=400'] + ['DOWN', 'wait=300'] * n + ['OK', 'wait=600']
PAGE = SYSROW(4) + ['DOWN', 'wait=300'] * 3       # Display Settings: Power-off (V200ANIM: a page; its first row is Style)
STARTROW = SYSROW(5) + ['UP', 'wait=300']         # Power Properties: Start in CG100+
# (the emulator's calculator has a User Name: 5 is Casio, 6 Off (V210OFF: two styles fewer))
FX = lambda n: PAGE + ['OK', 'wait=400', 'OK', 'wait=400', n, 'wait=800', 'HOME', 'wait=3500']


def sd(d):
    return os.path.join(WORK, 'tr', d)


OFFT = lambda d: ['seqname=' + sd(d) + '/off', 'SHIFT', 'press=AC', 't0', 'trace=5:500:2500']
ONT = lambda d: ['wait=3000', 'seqname=' + sd(d) + '/on', 'press=ON', 't0', 'trace=5:1200:3000']
AUTO = lambda d: ['long=590', 'seqname=' + sd(d) + '/off', 't0', 'trace=10:2000:0']
# (V110G3D: in CG100+ from 585 s, to see the off begin: how far into the 10 minutes the saved state is moves with the build)
AUTOIN = lambda d: ['long=585', 'seqname=' + sd(d) + '/off', 't0', 'trace=10:2000:0']
COLD = lambda d: ['seqname=' + sd(d) + '/on', 'cold', 'trace=5:1600:3000']
HELD = range(100, 340, 20)
scen = {
    'cold-on': (onfl, lambda d: COLD(d)),
    'cold-off': (offfl, lambda d: COLD(d)),
    'in': (None, lambda d: ['load=' + on, *OFFT(d), *ONT(d)]),
    'in-none': (None, lambda d: ['load=' + on, *FX('6'), *OFFT(d), *ONT(d)]),
    'in-casio': (None, lambda d: ['load=' + on, *FX('5'), *OFFT(d), *ONT(d)]),
    # (V200CARET: AC held as long as fingers do, a setting still to be saved: one of the save's file calls sees it go down, none sees it up)
    **{'in-held%d' % ms: (None, lambda d, ms=ms: ['load=' + on, *FX('5'), 'seqname=' + sd(d) + '/off', 'SHIFT', 't0', 'down=AC', 'wait=%d' % ms,
                                                  'up=AC', 'trace=5:400:0']) for ms in HELD},
    'out-on': (None, lambda d: ['load=' + on, *EXIT, *OFFT(d), *ONT(d)]),
    'out-off': (None, lambda d: ['load=' + off, *EXIT, *OFFT(d), *ONT(d)]),
    'out-none': (None, lambda d: ['load=' + on, *FX('6'), *EXIT, *OFFT(d), *ONT(d)]),
    'calc': (None, lambda d: ['load=' + on, 'EXE', 'wait=500', '1', '2', 'PLUS', '3', '4', 'wait=500', *OFFT(d), *ONT(d)]),
    'auto-in': (None, lambda d: ['load=' + on, *AUTOIN(d), *ONT(d)]),
    'auto-out': (None, lambda d: ['load=' + on, *EXIT, *AUTO(d), *ONT(d)]),
}


def run(k):
    d = sd(k)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    fl, steps = scen[k]
    return drv('seqname=' + d + '/f', 'slice=5', *steps(k), flash=fl)


with ThreadPoolExecutor(6) as ex:
    R = dict(zip(scen, ex.map(run, scen)))
    nhout = ex.submit(drv, 'load=' + nh, *STARTROW, 'shot=' + os.path.join(WORK, 'nh-row.png'), 'OK', 'wait=800', '1', 'wait=800',
                      'shot=' + os.path.join(WORK, 'nh-msg.png'), 'EXE', 'wait=800',
                      'shot=' + os.path.join(WORK, 'nh-after.png'), flash=NOHOOK).result()
    okout = ex.submit(drv, 'load=' + off, *STARTROW, 'shot=' + os.path.join(WORK, 'ok-row.png'), 'OK', 'wait=800', '1', 'wait=800',
                      'shot=' + os.path.join(WORK, 'ok-after.png')).result()


def segs(out):
    """the trace's segments: lists of (ms, visible, fnv, png path), the duty followed"""
    res, cur, duty, panel = [], None, 1, False
    for l in out.splitlines():
        p = l.split(' ')
        if l == 't0' or (p[0] == 'T' and cur is None):
            cur = []
            res.append(cur)
        if p[0] == 'D':
            was, duty = duty, int(p[3])
            # V110FIXES: the backlight up over a frame already sent: seen from now
            if cur and not was and duty and panel:
                cur.append((float(p[1]), True, *cur[-1][2:]))
        elif p[0] == 'T':
            panel = p[3] == '1'
            cur.append((float(p[1]), panel and duty != 0, p[5], p[6] if len(p) > 6 else ''))
        elif p[0] == 'TEND':
            cur = None
    return res


def kind(png):
    """'black', 'white' (mostly) or 'screen'"""
    if not png or not os.path.exists(png):
        return '?'
    px = E.px(png)
    n = len(px)
    if sum(1 for c in px if c == (0, 0, 0)) == n:
        return 'black'
    if sum(1 for c in px if min(c) > 230) > n * 0.9:      # (the OS's white: 93%; CG100+'s screens 70-80%)
        return 'white'
    return 'screen'


def after_black(seg):
    """the visible frames after the first black one (seen or already dark)"""
    i = next((k for k, f in enumerate(seg) if kind(f[3]) == 'black'), None)
    return None if i is None else [f for f in seg[i + 1:] if f[1]]


def dark_at(seg):
    """when the panel goes dark for good (the last change to not visible)"""
    t = None
    for f in seg:
        t = None if f[1] else (t if t is not None else f[0])
    return t


def settle(seg):
    """the last visible frame: its ms and fnv"""
    v = [f for f in seg if f[1]]
    return (v[-1][0], v[-1][2]) if v else (None, None)


def wake_ok(seg, limit):
    """ON: the last screen, nothing seen before it (V110FIXES: the OS's white wake is dark, lib/power.c); its time"""
    v = [f for f in seg if f[1]]
    rest = [f for f in v if kind(f[3]) != 'white']
    t, h = settle(seg)
    # (an editor's cursor blinks on: the first screen is one of the later ones)
    whites = [f for f in v if kind(f[3]) == 'white']
    ok = (rest and not whites and (rest[0][2] == h or rest[0][2] in [f[2] for f in rest[1:]]) and rest[0][0] <= limit)
    return ok, rest[0][0] if rest else None, [kind(f[3]) for f in v]


def casio_ms(seg, tb):
    """how long Casio's HOME was on the panel before the black at tb: from the first frame after the OS's
    white start-up screen"""
    if tb is None:
        return None
    bf = [f for f in seg if f[1] and f[0] < tb]
    w = max((k for k, f in enumerate(bf) if kind(f[3]) == 'white'), default=-1)
    return tb - bf[w + 1][0] if w + 1 < len(bf) else None


def offinfo(seg):
    return dark_at(seg), after_black(seg)


TIMES = {}
# The loader copies the whole CGOS.g3a at a start: 5.5 to 6 KB a ms here (measured: 436 KB more, 75 ms more). The limits were set with a file of 2,360,000 bytes;
# a bigger one (23 Dec: Edexcel, the sciences) gets that copy's time on top, nothing else
SIZE = max(0, os.path.getsize('../CGOS.g3a') - 2360000) // 5500 + 1
s = segs(R['cold-on'])
c = s[0] if s else []
tb = next((f[0] for f in c if f[1] and f[0] > 1000 and kind(f[3]) == 'black'), None)
casio = casio_ms(c, tb)
t, h = settle(c)
TIMES['cold-on'] = t
check('emu: cold start, Start On: Casio\'s HOME on the panel at most 10 ms (%s), then black at once (the loader)' % casio,
      casio is not None and casio <= 10)
ab = after_black([f for f in c if f[0] >= (tb or 0)])
check('emu: ... then CG100+\'s HOME, nothing between (%s)' % [kind(f[3]) for f in (ab or [])],
      ab is not None and len(ab) == 1 and ab[0][2] == h)
# V200BOOT: CG100+'s own part, from the loader's black, is what is limited (271 ms; 280 with the 5 ms steps). Before it
# the OS opens the storage, 2139-2154 ms by CGOS.g3a's length alone (main's own file with 1388 bytes added: 15 ms later)
check('emu: ... CG100+\'s HOME at %s ms, %s after the black (main before V103POWER: 2545)' % (t, t and tb and t - tb),
      t is not None and tb is not None and t - tb <= 280 + SIZE and t <= 2440 + SIZE)
t, _ = settle(segs(R['cold-off'])[0] if segs(R['cold-off']) else [])
TIMES['cold-off'] = t
# Casio's own start, before any of CG100+'s code, but the storage it reads has CGOS.g3a and its parts in it: bytes added to the end of one
# file move it 2130 to 2145 ms by where its blocks end (V200ANIM), and a longer file a third of the copy's time
check('emu: cold start, Start Off: Casio\'s HOME at %s ms (the OS\'s own start)' % t, t is not None and t <= 2140 + (SIZE + sum(os.path.getsize(p) for p in partfiles.paths(G3A)) // 5500) // 3)

for k, what, limit_off, limit_on in (('in', 'in CG100+ (Power-off Effect CG100+)', 1075, 40),
                                     ('in-none', 'in CG100+, Power-off Effect Off', 20, 40),
                                     ('calc', 'in Calculate', 1110, 40),
                                     ('out-off', 'from Casio\'s HOME, Start Off', 1110, 110),
                                     ('out-none', 'from Casio\'s HOME, Power-off Effect Off', 70, None)):
    sg = segs(R[k])
    if len(sg) < 2:
        check('emu: %s: traced' % what, False, R[k][-300:])
        continue
    dk, ab = offinfo(sg[0])
    TIMES[k + ' off'] = dk
    check('emu: SHIFT AC %s: dark at %s ms, nothing seen after the black (%s)' % (what, dk, [kind(f[3]) for f in (ab or [])]),
          dk is not None and dk <= limit_off and ab == [] if k != 'in-none' else dk is not None and dk <= limit_off
          and not [f for f in sg[0][1:] if f[1]])
    if limit_on:
        ok, t, kinds = wake_ok(sg[1], limit_on)
        TIMES[k + ' on'] = t
        if k == 'out-off':
            check('emu: ... ON: Casio\'s screen at %s ms (the OS\'s wake and its own redraw)' % t, t is not None and t <= limit_on)
        else:
            check('emu: ... ON: the screen as it was at %s ms, nothing seen before it (%s)' % (t, kinds), ok)
sg = segs(R['in-casio'])
if len(sg) >= 2:
    ok, t, kinds = wake_ok(sg[1], 40)
    check('emu: Power-off Effect Casio (the OS\'s own off and message), ON: CG100+ at %s ms' % t, ok)
else:
    check('emu: Power-off Effect Casio: traced', False)
stays = [ms for ms in HELD if not any(' lit 0 ' in l for l in R['in-held%d' % ms].splitlines())]
check('emu: Power-off Effect Casio, AC held for 100-320 ms while a setting is saved: it goes off (stays on: %s)' % stays, not stays)
for k, what in (('out-on', 'SHIFT AC from Casio\'s HOME'), ('auto-out', 'Auto Power Off outside CG100+')):
    sg = segs(R[k])
    if len(sg) < 2:
        check('emu: %s: traced' % what, False)
        check('emu: %s: ON' % what, False)
        continue
    dk, ab = offinfo(sg[0])
    check('emu: %s, Start On: dark at %s ms, nothing seen after the black (%s)' % (what, dk, [kind(f[3]) for f in (ab or [])]),
          dk is not None and ab == [])
    t, h = settle(sg[1])
    TIMES[k + ' on'] = t
    on_ = sg[1]
    tb = next((f[0] for f in on_ if f[1] and kind(f[3]) == 'black'), None)
    ab = [f for f in on_ if f[1] and tb is not None and f[0] > tb]
    casio = casio_ms(on_, tb)
    check('emu: ... ON: the OS starts again, Casio\'s HOME %s ms, black, CG100+\'s HOME at %s ms (before: 970), nothing between'
          % (casio, t), t is not None and t <= 840 + SIZE and casio is not None and casio <= 10 and len(ab) == 1)
sg = segs(R['auto-in'])
# (V110G3D: from the first change of the screen; it was from 590 s, so a build that starts at another moment read 0 or 280)
dk = dark_at(sg[0]) if sg else None
dk = dk - sg[0][1][0] if dk and len(sg[0]) > 1 and sg[0][0][1] else None
TIMES['auto-in off'] = dk
check('emu: Auto Power Off in CG100+: dark %s ms after it begins, nothing seen after the black' % dk,
      dk is not None and dk <= 1000 and sg and after_black(sg[0]) == [])
check('emu: ... ON: the screen at %s ms' % (wake_ok(sg[1], 40)[1] if len(sg) > 1 else None), len(sg) > 1 and wake_ok(sg[1], 40)[0])
P = lambda n: os.path.join(WORK, n + '.png')
check('emu: an OS without the start hook: OK on Start in CG100+ shows a message', E.diff(P('nh-msg'), P('nh-row')) > 5000,
      E.diff(P('nh-msg'), P('nh-row')))
check('emu: ... a key closes it, the switch still Off', E.same(P('nh-after'), P('nh-row')), E.diff(P('nh-after'), P('nh-row')))
check('emu: with the hook (and this loader\'s hand-over tag): OK turns it On, no message',
      0 < E.diff(P('ok-after'), P('ok-row')) < 2000, E.diff(P('ok-after'), P('ok-row')))
if V:
    for k, v in TIMES.items():
        print('     %-14s %s ms' % (k, v))
print('v103powertest: passed %d of %d' % (passed, total))
