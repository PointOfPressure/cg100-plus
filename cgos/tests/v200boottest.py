#!/usr/bin/env python3
r"""V200BOOT (Sayer, 22 Dec 14:05: "make it so powering on doesn't power into the OS, flash, then go into our OS, it
needs to go straight into our OS cleanly"). From ON to CG100+'s first screen: only dark or black.
V200DIRECT: and not through Casio's HOME: the start hook runs the loader itself, HOME is set up when CG100+ is left.

cgemu (PRIVATE: Casio's OS 02.20 + storage unlock from Sayer's dump, as tests/v101emu.py) with the Casio Unlocked
2.0.0 image's changes put in, that loader (mpm.bin) and this CGOS.g3a. The driver (tests/v103power_emu/main.go) logs
every change of the panel and of the backlight's duty, looked at every 5 ms. A frame is seen when the panel is on and
the duty is not 0. Every way in, with Start in CG100+ On:
  cold     power applied (a battery change, a reset, the restart after a crash)
  long     ON after more than an hour off (the OS starts again), from CG100+, Casio's HOME and Casio's Calculate
  short    ON after a short off, from the same three
  each: nothing but black is seen before CG100+'s first screen, in Light and OLED
Start Off: Casio's own start, black where it was white, no busy circle, HOME as ever.
direct: HOME's code does not run before CG100+ is left. Then HOME is the one of a normal start: what HOME keeps in RAM,
every Casio app opened from it (the screens in it, back on HOME) and longer ways (setup, a graph, Python, an off by
itself), against the same calculator started with the OS's own start routine. An add-in started at ON that asks for one of Casio's apps gets
it, and TOOLS on HOME goes back. The USB cable in at ON: Casio's HOME, as ever (its USB pop-up is what the installer needs; that needs
the cable's interrupt, which the emulator doesn't have). OS 02.00 the same, in short.
safety: a missing, cut, damaged or wrong mpm.bin, CUSTART.BIN or CGOS.g3a, or DEL held at ON: Casio's HOME, lit, at
the user's level, and it takes keys; the OS's own start-up error still shows.
pairs: every image / loader / CG100+ of 1.0.x with every one of this build: CG100+ or HOME, never dark or stuck.
Needs ~/dev/cu-loader-v200direct built (CU_V200) and the 1.0.x files (CU_V100, CG_V200_OLD); WORK is CG_V200_WORK.
    python3 tests/v200boottest.py [-v] [-k]"""
import ctypes, hashlib, os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import emustore
import v101emu as E
V = '-v' in sys.argv
HOMED = os.path.expanduser('~')
WORK = os.environ.get('CG_V200_WORK', os.path.join(HERE, 'out', 'v200boot'))    # a folder a worktree: lanes run at once
CU = os.environ.get('CU_V200', os.path.join(HOMED, 'dev/cu-loader-v200direct'))
CU1 = os.environ.get('CU_V100', os.path.join(HOMED, 'dev/cu-loader-v1release'))
OLDG = os.environ.get('CG_V200_OLD', os.path.join(HOMED, 'dev/cg100/v200boot/emu/CGOS-103.g3a'))
IMG, IMG1 = CU + '/build/os-2.20-cu-876.bin', CU1 + '/build/os-2.20-cu-876.bin'
MPM, MPM1 = CU + '/build/mpm.bin', CU1 + '/build/mpm.bin'
G3A = os.environ.get('CG_V200_G3A', E.NORMAL)
F200 = os.environ.get('CG_V200_FLASH', os.path.join(HOMED, 'dev/cg100/v200kinfix/flash-200.bin'))     # OS 02.00 (as v200usbtest.py)
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:400]))


# ---- the private flashes and states -----------------------------------------------------------------
def build():
    os.makedirs(WORK, exist_ok=True)
    os.chmod(WORK, 0o700)
    emustore.link('v103power_emu', os.path.join(WORK, 'drv'))


def drv(flash, *steps):
    p = subprocess.run([WORK + '/drv', flash] + [s for s in steps if s], capture_output=True, timeout=3600, cwd=WORK)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


def put(path, b):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, bytes(b))
    os.close(fd)
    return path


def to_image(flash, img, img1, out):
    """flash (which holds img1, storage unlock and all) with img in its place: what differs, and the checksum by as much"""
    f, a, b = bytearray(open(flash, 'rb').read()), open(img1, 'rb').read(), open(img, 'rb').read()
    s = struct.unpack('>I', f[0xB5FFF8:0xB5FFFC])[0]
    for i in range(0x20000, 0xB5FFF8):
        if a[i] != b[i]:
            assert f[i] == a[i] or 0xB20000 <= i < 0xB5FEF0, hex(i)
            s += (b[i] - f[i]) if i < 0xB20000 or i >= 0xB5FEF0 else 0
            f[i] = b[i]
    f[0xB5FFF8:0xB5FFFC] = struct.pack('>I', s & 0xFFFFFFFF)
    return put(out, f)


def cached(name, key, make):
    fl, kf = '%s/%s.flash' % (WORK, name), '%s/%s.key' % (WORK, name)
    if not os.path.exists(fl) or not os.path.exists(kf) or open(kf).read() != key:
        o = make(fl)
        if os.path.exists(fl): open(kf, 'w').write(key)
        else: print('no flash %s: %s' % (name, o[-400:]))
    return fl


def installed(name, flash, mpm, g3a, tour, *more):
    """a flash with CG100+ set up in it: that loader, that CGOS.g3a started from its list, the welcome tour; then out by
    an off (settings and Casio's own flash data saved), as a calculator is left. With the state after it"""
    st = emustore.after(emustore.toured(g3a, tour, mpm, flash), 'wait=7000', *more, flash=flash)
    return cached(name, E.sha(flash, os.path.basename(st), WORK + '/drv'), lambda fl: drv(
        flash, 'load=' + st, 'SHIFT', 'press=AC', 'wait=4000', 'saveflash=' + fl)), st


EXIT = ['TOOLS', 'wait=500', 'EXE', 'wait=3000', 'HOME', 'wait=1500']           # CG100+ left: Casio's HOME
# Theme: RIGHT RIGHT = the last theme, OLED four above it; and the backlight five steps down, Casio's level 2 (duty 120)
OLED = [*E.SYS_THEME, 'OK', 'wait=800', *['RIGHT', 'wait=300'] * 2, *['UP', 'wait=300'] * 4, 'OK', 'wait=1500',
        'UP', 'wait=300', 'OK', 'wait=800', *['LEFT', 'wait=300'] * 5, 'OK', 'wait=800', 'HOME', 'wait=1500']
WHERE = {'cg': [], 'home': EXIT, 'calc': EXIT + ['EXE', 'wait=1500']}


def tr(d):
    d = '%s/tr/%s' % (WORK, d)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    return 'seqname=' + d + '/on'


def plain(src, out, at=0x3A400C, start=0x803A5840):
    """that flash with the OS's own start routine called again where the start hook is: a normal start"""
    f = bytearray(open(src, 'rb').read())
    old, new = bytes(f[at:at + 4]), struct.pack('>I', start)
    f[at:at + 4] = new
    f[0xB5FFF8:0xB5FFFC] = struct.pack('>I', (struct.unpack('>I', f[0xB5FFF8:0xB5FFFC])[0] + sum(new) - sum(old)) & 0xFFFFFFFF)
    return put(out, f)


def cabled():
    """the driver with a copy of the emulator that reads the port bit "a USB cable is in" as set when CG_CABLE=1, and the
    USB module's own (VBSTS in INTSTS0)"""
    d = WORK + '/emu_cable'
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(emustore.EMU_GO, d, ignore=shutil.ignore_patterns('*_test.go'))
    s, at = open(d + '/memory.go').read(), 'func (m *Memory) Read(va, size uint32) uint32 {\n'
    assert at in s
    open(d + '/memory.go', 'w').write(s.replace(at, at + '\tif va == 0xA4050162 && cableIn {\n\t\treturn m.mmio.Read(va, size) | 2\n\t}\n'
        '\tif va == 0xA4D80040 && cableIn {\n\t\treturn m.mmio.Read(va, size) | 0x80\n\t}\n', 1))
    open(d + '/cable.go', 'w').write('package cg50emu\n\nimport "os"\n\nvar cableIn = os.Getenv("CG_CABLE") == "1"\n')
    return emustore.driver('v103power_emu', d)


def os200():
    """OS 02.00: that image's hooks, the straight start and HOME after it. (The emulator's panel stays black under 02.00: the
    OS's own screen buffer and breakpoints say what it did)"""
    d, w = WORK + '/emu_200', WORK + '/os200'
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(emustore.EMU_GO, d, ignore=shutil.ignore_patterns('*_test.go'))
    shutil.copy('v200usb_emu/os200.go.txt', d + '/os200.go')
    s = open(d + '/memory.go').read()
    assert 'cg100OSs = []osAddrs{\n' in s
    open(d + '/memory.go', 'w').write(s.replace('cg100OSs = []osAddrs{\n', 'cg100OSs = []osAddrs{\n\t\tcg100OS200,\n', 1))
    exe = emustore.driver('v103power_emu', d)

    def run(fl, *st):
        p = subprocess.run([exe, fl, *st], capture_output=True, timeout=3600, cwd=WORK)
        return p.stdout.decode('latin1') + p.stderr.decode('latin1')
    fl = to_image(F200, CU + '/build/os-2.00-cu-875.bin', CU1 + '/build/os-2.00-cu-875.bin', w + '-new.flash')
    hook = struct.unpack('>I', open(CU + '/build/os-2.00-cu-875.bin', 'rb').read()[0x33F038:0x33F03C])[0]
    plain(fl, fl, 0x33F038, hook)           # (that flash was made without the start hook)
    o = run(fl, 'cold', 'wait=7000', 'put=%s:mpm.bin' % MPM, 'put=%s:CGOS.g3a' % G3A, 'launch=CGOS.g3a', 'wait=2500', *E.TOUR_START_ON, 'wait=7000',
            'SHIFT', 'press=AC', 'wait=4000', 'saveflash=' + w + '-on.flash')
    plain(w + '-on.flash', w + '-normal.flash', 0x33F038, 0x803407D0)
    out, o = {}, run(w + '-on.flash', 'cold', 'bpt=8033f34c:1', 'bpt=8c7f1060:1', 'wait=5000', 't0', *EXIT)
    direct = 'BP 8c7f1060' in o.split('\nt0')[0] and 'BP 8033f34c' not in o.split('\nt0')[0] and 'BP 8033f34c' in o
    for k, pre in (('on', EXIT), ('normal', [])):
        p = ['%s-%s-%d.raw' % (w, k, i) for i in range(5)]
        st = ['cold', 'wait=5000', *pre, 'dump=8c000000:28800:' + p[0]]
        for i, q in zip((0, 3, 4, 11), p[1:]):          # Calculate, Spreadsheet, Graph&Table, Python
            st += ['RIGHT'] * (i % 4) + ['DOWN'] * (i // 4) + ['wait=300', 'EXE', 'wait=3000', 'dump=8c000000:28800:' + q, 'HOME', 'wait=1500'] + ['LEFT'] * (i % 4) + ['UP'] * (i // 4)
        run('%s-%s.flash' % (w, k), *st)
        out[k] = [open(q, 'rb').read() for q in p]
    return direct, out, o


def cold(name, flash, *pre, n=700):
    return drv(flash, 'slice=5', tr(name), 'cold', *pre, 'trace=5:%d:0' % n)


def onoff(name, inst, where, sec=0, n=700):
    """from the installed state: to that place, SHIFT AC, sec seconds off, ON"""
    fl, st = inst
    return drv(fl, 'slice=5', 'load=' + st, *WHERE[where], 'SHIFT', 'press=AC', 'wait=5000', 'long=%d' % sec if sec else '',
               tr(name), 'press=ON', 't0', 'trace=5:%d:0' % n)


def segs(out):
    """the last trace: (ms, seen, fnv, png), a frame again when the light comes up over it"""
    cur, duty, panel = [], 1, False
    for l in out[out.rfind('\nt0\n') + 1:].splitlines():
        p = l.split(' ')
        if p[0] == 'D':
            was, duty = duty, int(p[3])
            if cur and panel and bool(was) != bool(duty): cur.append((float(p[1]), bool(duty), *cur[-1][2:]))
        elif p[0] == 'T':
            panel = p[3] == '1'
            cur.append((float(p[1]), panel and duty != 0, p[5], p[6]))
    return cur


def black(png):
    from PIL import Image
    return Image.open(png).convert('RGB').getextrema() == ((0, 0), (0, 0), (0, 0))


def dim(png):
    """no white screen: at least 19 of 20 pixels black (1.0.3's own first 4 ms: a battery and a line on black)"""
    from PIL import Image
    return Image.open(png).convert('L').histogram()[0] >= 0.95 * 396 * 224


def same(a, b):
    from PIL import Image, ImageChops
    return os.path.exists(a) and os.path.exists(b) and not ImageChops.difference(*(Image.open(p).convert('RGB') for p in (a, b))).getbbox()


def first(seg):
    """(ms of the first thing seen that is not black, its fnv, its png), or None"""
    return next(((f[0], f[2], f[3]) for f in seg if f[1] and not black(f[3])), None)


def seen(seg):
    return ['%g %s' % (f[0], 'dark' if not f[1] else 'black' if black(f[3]) else os.path.basename(f[3])) for f in seg]


def ends(out):
    """(lit and not black, its fnv, the duty) at the end of the last trace"""
    s = segs(out)
    d = re.findall(r'^D \S+ duty (\d+)', out[out.rfind('TEND', 0, out.rfind('TEND')) + 1:], re.M)
    return bool(s) and s[-1][1] and not black(s[-1][3]), s[-1][2] if s else '', int(d[-1]) if d else -1


def main():
    miss = [p for p in E.missing() + [IMG, IMG1, MPM, MPM1, OLDG, G3A] if not os.path.exists(p)]
    if miss:
        print('v200boottest: skipped, no ' + ', '.join(miss)); print('v200boottest: passed 0 of 0'); return 0
    build()
    new = to_image(E.FLASH, IMG, IMG1, WORK + '/new.flash')
    old5 = ['OK', 'wait=300'] * 5 + ['wait=500']                # 1.0.3's tour: a page shorter, no Full Screen row
    oldon = old5 + ['UP', 'wait=300', 'UP', 'wait=300', 'OK', 'wait=500', 'DOWN', 'wait=300', 'DOWN', 'wait=300', 'OK', 'wait=3000']      # (Start in CG100+ is two rows above Start there)
    pool = ThreadPoolExecutor(int(os.environ.get('CG_V200_JOBS', '6')))
    I = {'on': pool.submit(installed, 'on', new, MPM, G3A, E.TOUR_START_ON),
         'off': pool.submit(installed, 'off', new, MPM, G3A, E.TOUR_START_OFF),
         'oled': pool.submit(installed, 'oled', new, MPM, G3A, E.TOUR_START_ON, *OLED),
         'old': pool.submit(installed, 'old', new, MPM, OLDG, oldon)}
    I = {k: v.result() for k, v in I.items()}

    # ---- every way in: only dark or black before CG100+'s first screen (Start On), Casio's HOME (Start Off) ----
    J = {'cold-' + k: pool.submit(cold, 'cold-' + k, I[k][0]) for k in ('on', 'off', 'oled')}
    for k in ('on', 'oled', 'off'):
        for w in WHERE:
            for s in (0, 3700):
                n = '%s-%s-%d' % (k, w, s)
                J[n] = pool.submit(onoff, n, I[k], w, s)
    R = {k: v.result() for k, v in J.items()}
    F = {k: first(segs(o)) for k, o in R.items()}
    casio, cg = F['cold-off'][1] if F['cold-off'] else '', {'on': F['cold-on'], 'oled': F['cold-oled']}
    limit = {'cold': 2350, 'cg0': 100, 'long': 700}     # (v200boot, through HOME: 2410 and 820 ms; now 2190 and 545)
    for n, o in R.items():
        f, e = F[n], ends(o)
        k = 'oled' if 'oled' in n else 'off' if 'off' in n else 'on'
        if V: print('     %-14s %s' % (n, seen(segs(o))[:5]))
        check(n + ': lit at the end, at the user\'s level', e[0] and e[2] == (120 if k == 'oled' else 210), e)
        if k != 'off':
            lim = limit['cold' if 'cold' in n else 'cg0' if n.endswith('-cg-0') else 'long']
            check(n + ': dark or black, then CG100+\'s HOME', f and cg[k] and (f[1] == cg[k][1] != casio or n in ('oled-cg-0', 'oled-cg-3700') and f[1] == ends(o)[1] != casio), seen(segs(o)))
            check(n + ': in time', f and f[0] <= lim, '%s ms, limit %d' % (f and f[0], lim))
        elif 'cold' in n or n in ('off-cg-3700', 'off-home-3700'):
            check(n + ': dark or black, then Casio\'s HOME', f and f[1] == casio, seen(segs(o)))

    # ---- direct: HOME does not run before CG100+ is left, and is then the HOME of a normal start ----
    onfl, onst = I['on']
    HOME = 0x803A433C                       # HOME's code: its set-up, then its key loop
    o = drv(onfl, 'slice=5', tr('direct'), 'bpt=%x:1' % HOME, 'cold', 'trace=5:700:0', 't0', *EXIT)
    a, _, z = o.partition('\nt0')
    check('direct: HOME\'s code does not run before CG100+ is left', 'TEND' in a and 'BP ' not in a and 'BP ' in z, o[-300:])
    fl = {'normal': plain(onfl, WORK + '/normal.flash'), 'left': onfl}
    pre = {'normal': [], 'left': EXIT}
    # what HOME keeps: the start and error states, the app opened last, its cursor and table of apps; the app HOME would open again
    KEPT = ['peek=8c0b1304:512', 'peek=fd801a30:8']
    for k in fl: assert os.path.exists(fl[k])
    H = {k: pool.submit(drv, fl[k], 'slice=5', 'cold', 'wait=5000', *pre[k], 'home', *KEPT, 'shot=%s/home-%s.png' % (WORK, k), 'save=%s/%s.state' % (WORK, k)) for k in fl}
    H = {k: v.result() for k, v in H.items()}
    kept = {k: [l for l in v.splitlines() if re.match(r'(peek )?(8c0b1304|fd801a30)', l)] for k, v in H.items()}
    check('left: what HOME keeps in RAM is that of a normal start', kept['left'] == kept['normal'] and len(kept['left']) == 2, kept)
    check('left: HOME', same(WORK + '/home-left.png', WORK + '/home-normal.png'), H['left'][-200:])

    def ways(name, steps):
        """steps from both HOMEs; 'shot' is a picture: which of them differ"""
        out = {}
        for k in fl:
            st, n = [], 0
            for s in steps:
                if s == 'shot':
                    p = '%s/%s-%s-%d.png' % (WORK, name, k, n)
                    if os.path.exists(p): os.remove(p)
                    s, n = 'shot=' + p, n + 1
                st.append(s)
            out[k] = [l for l in drv(fl[k], 'load=%s/%s.state' % (WORK, k), 'slice=5', 'wait=300', *st).splitlines() if not l.startswith('shot')]
        bad = [i for i in range(n) if not same(*('%s/%s-%s-%d.png' % (WORK, name, k, i) for k in fl))]
        return not bad and out['left'] == out['normal'] and 'FAULT' not in str(out), (bad, out['left'][-3:])
    # the icons in order; the 20th's own screen is none of ours to open
    APPS = [i for i in range(21) if i != 19]
    WAYS = {'app-%02d' % i: ['RIGHT'] * (i % 4) + ['DOWN'] * (i // 4) + ['wait=300', 'EXE', 'wait=3000', 'shot', '1', 'wait=300', 'EXE', 'wait=1500', 'shot', 'DOWN', 'wait=300',
                             'TOOLS', 'wait=800', 'shot', 'AC', 'wait=300', 'HOME', 'wait=1500', 'home', 'shot', 'HOME', 'wait=700', 'shot'] for i in APPS}
    WAYS.update({
        'setup': ['EXE', 'wait=1500', 'SETTINGS', 'wait=1000', 'shot', 'DOWN', 'OK', 'wait=500', 'shot', 'DOWN', 'OK', 'wait=500', 'shot', 'AC', 'wait=400', 'SIN', '3', '0', 'EXE',
                  'wait=800', 'shot', 'HOME', 'wait=1000', 'RIGHT', 'EXE', 'wait=1200', 'shot', 'HOME', 'wait=800', 'LEFT', 'EXE', 'wait=1200', 'shot'],
        'graph': ['DOWN', 'wait=300', 'EXE', 'wait=1500', 'XTT', 'EXE', 'wait=600', 'shot', 'NEXTTAB', 'wait=3000', 'shot', 'HOME', 'wait=1500', 'shot', 'home'],
        'python': ['DOWN'] * 3 + ['wait=300', 'EXE', 'wait=2500', 'shot', '1', 'PLUS', '2', 'wait=500', 'shot', 'NEXTTAB', 'wait=2500', 'shot', 'HOME', 'wait=2000', 'shot', 'home'],
        'off by itself': ['EXE', 'wait=1000', 'long=290', 'shot', 'long=400', 'shot'],
    })
    for n, j in {n: pool.submit(ways, n.replace(' ', '-'), s) for n, s in WAYS.items()}.items():
        ok, why = j.result()
        check('left, %s: as after a normal start' % n, ok, why)

    # an add-in started at ON asks for one of Casio's apps (Conic Graphs) before there is a HOME: it opens, and TOOLS on HOME is
    # the add-in again. (its code: the request written where tag 0x21 of the list in r5 says, the hand-over's exit code)
    ask = bytes.fromhex('605661562008890988218bf9c705e3106204212043108ffb71019001000b0009ffb10009') + b'@CONICS'.ljust(16, b'\0')
    g3 = open(G3A, 'rb').read()
    asks = put(WORK + '/asks.bin', g3[:0x7000] + ask + g3[0x7000 + len(ask):])

    def hand(way):
        n = 'asks-' + way
        out = '%s/%s.flash' % (WORK, n)
        mpm = MPM1 if way == 'old loader' else MPM
        o = drv(onfl, 'load=' + onst, *EXIT, 'put=%s:CGOS.g3a' % asks, 'put=%s:mpm.bin' % mpm, 'wait=1000', 'SHIFT', 'press=AC', 'wait=4000', 'saveflash=' + out)
        assert 'put CGOS.g3a' in o, o[-300:]
        p = ['%s/%s-%d.png' % (WORK, n, i) for i in range(3)]
        more = ['wait=6000', 'SHIFT', 'press=AC', 'wait=5000', 'long=3700', 'press=ON'] if way == 'long' else []
        o = drv(out, 'slice=5', 'cold', *more, 'wait=6000', 'shot=' + p[0], 'HOME', 'wait=1500', 'home', 'shot=' + p[1], 'TOOLS', 'wait=3000', 'shot=' + p[2])
        return o, p
    conics = '%s/app-07-normal-0.png' % WORK
    for way, j in {w: pool.submit(hand, w) for w in ('cold', 'long')}.items():
        o, p = j.result()
        check('hand-over, %s: Casio\'s app opens' % way, same(p[0], conics), o[-300:])
        check('hand-over, %s: HOME, and TOOLS there is the add-in again' % way, 'at HOME true' in o and same(p[2], conics), o[-300:])

    # a 1.0.x loader finds no table of apps so early: an ordinary exit, and that is HOME
    o, p = pool.submit(hand, 'old loader').result()
    check('hand-over, a 1.0.x loader: Casio\'s HOME', same(p[0], WORK + '/home-normal.png'), o[-300:])

    if os.path.exists(F200):
        direct, out, o = pool.submit(os200).result()
        check('OS 02.00: the straight start, HOME\'s code only after CG100+ is left', direct, o[-300:])
        check('OS 02.00: ... and HOME and four apps as after a normal start', out['on'] == out['normal'] and len(set(out['on'])) == 5, [a == b for a, b in zip(out['on'], out['normal'])])
    else:
        print('OS 02.00: not run, no ' + F200)

    # the USB cable in at ON: no CG100+, Casio's HOME, after power and after a long off (the state it is loaded from is CG100+'s)
    cable = cabled()

    def plugged(k, way):
        p = '%s/cable-%s-%s.png' % (WORK, k, way)
        if os.path.exists(p): os.remove(p)
        st = ['cold', 'wait=5000'] + (['SHIFT', 'press=AC', 'wait=5000', 'long=3700', 'press=ON', 'wait=3000'] if way == 'long' else [])
        r = subprocess.run([cable, fl[k], 'slice=5', *st, 'shot=' + p], capture_output=True, timeout=3600, cwd=WORK, env=dict(os.environ, CG_CABLE='1', CG_EMU_CORE='old'))
        return p, r.stdout.decode('latin1')[-300:]
    C = {(k, w): pool.submit(plugged, k, w) for k, w in (('left', 'cold'), ('left', 'long'), ('normal', 'cold'))}
    C = {k: v.result() for k, v in C.items()}
    for w in ('cold', 'long'):
        check('the cable in at ON, %s: Casio\'s HOME, as after a normal start' % w, same(C['left', w][0], C['normal', 'cold'][0]) and same(C['left', w][0], WORK + '/home-normal.png'), C)

    # CG100+ started so, and one opened from HOME's list: the cable goes in: CG100+'s own box (V200CABLE; none of the OS's), the same picture;
    # the HOME key in it does as little as over one opened from the list, BACK is CG100+'s HOME again; an off, ON, and CG100+ left: HOME.
    # And USB Flash chosen in it: Casio's page, the same after both starts
    def popup(k):
        st, p = '%s/in-%s.state' % (WORK, k), ['%s/in-%s-%d.png' % (WORK, k, i) for i in range(5)]
        for x in p:
            if os.path.exists(x): os.remove(x)
        o = drv(fl[k], 'slice=5', 'cold', 'wait=5000', *([] if k == 'left' else ['launch=CGOS.g3a', 'wait=2500']), 'save=' + st)
        f = subprocess.run([cable, fl[k], 'load=' + st, 'slice=5', 'wait=5000', 'EXE', 'wait=8000', 'shot=' + p[4]],
                           capture_output=True, timeout=3600, cwd=WORK, env=dict(os.environ, CG_CABLE='1', CG_EMU_CORE='old')).stdout.decode('latin1')
        r = subprocess.run([cable, fl[k], 'load=' + st, 'slice=5', 'bp=800E9310', 'bp=%x' % HOME, 'wait=5000', 'shot=' + p[0], 'HOME', 'wait=1500', 'BACK', 'wait=2500', 'shot=' + p[1], 'save=' + st],
                           capture_output=True, timeout=3600, cwd=WORK, env=dict(os.environ, CG_CABLE='1', CG_EMU_CORE='old')).stdout.decode('latin1')
        o += drv(fl[k], 'load=' + st, 'slice=5', 'wait=1000', 'SHIFT', 'press=AC', 'wait=3000', 'press=ON', 'wait=1500', 'shot=' + p[2], *EXIT, 'shot=' + p[3])
        return p, r, o, f
    a, b = [j.result() for j in [pool.submit(popup, k) for k in ('left', 'normal')]]
    check('the cable going in on CG100+: its own box and not the OS\'s, as over a CG100+ opened from the list',
          same(a[0][0], b[0][0]) and not same(a[0][0], a[0][1]) and re.search(r'hits 800e9310 0\b', a[1], re.I) and 'FAULT' not in a[1] + a[2], a[1:])
    check('... HOME and BACK in it: CG100+\'s HOME, no second one of the OS\'s', same(a[0][1], b[0][1]) and re.search(r'hits %x 0\b' % HOME, a[1], re.I), a[1:])
    check('... USB Flash chosen in it: Casio\'s page, the same as in a CG100+ opened from the list',
          same(a[0][4], b[0][4]) and not same(a[0][4], a[0][0]) and not same(a[0][4], a[0][1]) and 'FAULT' not in a[3] + b[3], (a[3][-300:], b[3][-300:]))
    check('... then an off and ON, and CG100+ left: Casio\'s HOME', same(a[0][2], b[0][2]) and same(a[0][3], WORK + '/home-normal.png'), a[1:])

    # ---- safety: nothing leaves it dark or stuck ----
    fb = open(onfl, 'rb').read()
    mp = open(MPM, 'rb').read()

    def lost(name, entry):
        assert entry in fb
        return put('%s/%s.flash' % (WORK, name), fb.replace(entry, b'\xe5' + entry[1:]))

    def gave(name, base, what, data):
        """what on the storage with this in it, then an off, as a calculator is left"""
        src = put('%s/%s.bin' % (WORK, name), data) if isinstance(data, bytes) else data
        fl, st = I[base]
        out = '%s/%s.flash' % (WORK, name)
        o = drv(fl, 'load=' + st, *EXIT, 'put=%s:%s' % (src, what), 'wait=1000', 'SHIFT', 'press=AC', 'wait=4000', 'saveflash=' + out)
        assert 'put %s %d' % (what, os.path.getsize(src)) in o, o[-300:]
        return out

    def code(h):
        """this CGOS.g3a, whole by its header, with these instructions first"""
        return g3[:0x7000] + bytes.fromhex(h) + g3[0x7000 + len(h) // 2:]
    hurt = bytearray(mp); hurt[len(mp) // 2] ^= 0x10
    S = {
        'mpm missing': lambda n: lost(n, b'MPM     BIN'),
        'mpm cut': lambda n: gave(n, 'on', 'mpm.bin', mp[:9000]),
        'mpm damaged': lambda n: gave(n, 'on', 'mpm.bin', bytes(hurt)),
        'mpm not a loader': lambda n: gave(n, 'on', 'mpm.bin', b'\xff' * len(mp)),
        'mpm empty': lambda n: gave(n, 'on', 'mpm.bin', b'\0' * 16),
        'custart missing': lambda n: lost(n, b'CUSTART BIN'),
        'custart damaged': lambda n: gave(n, 'on', 'CUSTART.BIN', b'CUSTART9' + b'CGOS.g3a'.ljust(24, b'\0')),
        'custart names nothing there': lambda n: gave(n, 'on', 'CUSTART.BIN', b'CUSTART1' + b'NOTHERE.g3a'.ljust(24, b'\0')),
        'g3a missing': lambda n: lost(n, b'CGOS    G3A'),
        'g3a cut': lambda n: gave(n, 'on', 'CGOS.g3a', g3[:len(g3) // 2]),
        'g3a not an add-in': lambda n: gave(n, 'on', 'CGOS.g3a', b'\0' * 60000),
        'g3a crashes at once': lambda n: gave(n, 'on', 'CGOS.g3a', code('E1016012000B0009')),    # a 32-bit read at 1
        'g3a returns at once': lambda n: gave(n, 'on', 'CGOS.g3a', code('000BE000')),
    }
    keys = ['home', 'shot=%s', 'RIGHT', 'wait=300', 'EXE', 'wait=2500', 'shot=%s', 'home']

    def safe(name, make, *pre):
        fl = make(name.replace(' ', '-'))
        a, b = ['%s/%s-%d.png' % (WORK, name.replace(' ', '-'), i) for i in (0, 1)]
        for p in (a, b):
            if os.path.exists(p): os.remove(p)
        post = [k % (a if i == 1 else b) if '%s' in k else k for i, k in enumerate(keys)]
        d = tr(name.replace(' ', '-'))
        o = drv(fl, 'slice=5', d, 'cold', *pre, 'trace=5:700:0', *(['up=DEL'] if pre else []), *post)
        return o, os.path.exists(b) and not E.same(a, b)
    J = {n: pool.submit(safe, n, m) for n, m in S.items()}
    J['DEL held'] = pool.submit(safe, 'DEL held', lambda n: onfl, 'down=DEL')
    # (CG100+'s dimmer level is CG100+'s own: Casio's HOME is at Casio's own level, as ever)
    J['DEL held, OLED and dimmed'] = pool.submit(safe, 'DEL held, OLED and dimmed', lambda n: I['oled'][0], 'down=DEL')
    for n, j in J.items():
        o, keyed = j.result()
        f, e = first(segs(o)), ends(o)
        if V: print('     %-28s %s' % (n, seen(segs(o))[:5]))
        check('safety, %s: Casio\'s HOME, lit, at the user\'s level' % n,
              e[0] and e[1] == casio and e[2] == 210 and 'at HOME true' in o, (e, seen(segs(o))))
        check('safety, %s: only dark or black before it' % n, f and f[1] == casio, seen(segs(o)))
        check('safety, %s: it takes keys' % n, keyed, o[-300:])

    # an add-in that hangs before it draws: black as ever, the backlight the OS's own (on before anything of ours runs,
    # nothing of ours turns it off); RESTART with DEL held is Casio's HOME
    hang = gave('hang', 'on', 'CGOS.g3a', code('AFFE0009'))
    a, (b, keyed) = cold('hang', hang), safe('hang, DEL held', lambda n: hang, 'down=DEL')
    check('safety, a CG100+ that hangs: the backlight is on all the same', 'D 90.00 duty 210' in a and ends(a)[2] == 210, a[-300:])
    check('safety, a CG100+ that hangs, DEL held: Casio\'s HOME', ends(b)[0] and ends(b)[1] == casio and keyed, b[-300:])
    # the OS's own start-up error (its image does not add up) still shows, lit
    bad = bytearray(fb); bad[0xB5FFFB] ^= 1
    o = cold('oserror', put(WORK + '/oserror.flash', bad))
    check('safety, the OS\'s own error at a start shows', ends(o)[0] and ends(o)[1] not in (casio, cg['on'][1]), seen(segs(o)))
    # + off: no start file and no start entry, so it is Start Off's start (above)
    src = lambda p: open('../src/' + p).read()
    check('+ off: no CUSTART.BIN', 'bool on = set_v[SI_BOOTSTART] == 1 && os_extras;' in src('settings.c'))

    # ---- 1.0.x and 2.0.0 parts together, each pair: cold, short off, long off ----
    def pair(img, mpm, g):
        n = 'pair-%s-%s-%s' % (img, mpm, g)
        fl = gave(n, 'on' if g == 'new' else 'old', 'mpm.bin', MPM if mpm == 'new' else MPM1)
        if img == 'old': fl = to_image(fl, IMG1, IMG, fl)
        out = [cold(n, fl, n=800)]
        for s in (0, 3700):
            out.append(drv(fl, 'slice=5', 'cold', 'wait=6000', 'SHIFT', 'press=AC', 'wait=5000', 'long=%d' % s if s else '',
                           tr('%s-%d' % (n, s)), 'press=ON', 't0', 'trace=5:800:0'))
        return out
    P = {(a, b, c): pool.submit(pair, a, b, c) for a in ('new', 'old') for b in ('new', 'old') for c in ('new', 'old')}
    P = {k: j.result() for k, j in P.items()}
    for (a, b, c), outs in P.items():
        for i, (way, o) in enumerate(zip(('cold', 'short', 'long'), outs)):
            f, e = first(segs(o)), ends(o)
            n = 'image %s, loader %s, CG100+ %s, %s' % (a, b, c, way)
            if V: print('     %-46s %s' % (n, seen(segs(o))[:6]))
            check(n + ': ends in CG100+, lit', e[0] and e[1] != casio and e[2] == 210, (e, seen(segs(o))))
            # (1.0.3 itself puts its HOME up with the SHIFT badge, then without: the same frame as on the old image)
            own = [x[2] for x in segs(P['old', b, c][i]) if x[1] and x[0] >= 30] if c == 'old' and way == 'short' else []
            if a == 'new': check(n + ': no white, no Casio screen first', f and (f[1] == e[1] or f[1] in own or dim(f[2])), seen(segs(o)))
    print('v200boottest: passed %d of %d' % (passed, total))
    return passed != total


if __name__ == '__main__':
    sys.exit(main())
