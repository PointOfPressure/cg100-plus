"""V200ANIM: the calculator build with animations on in cgemu (v200animtest.py, v200animcost.py): Casio's OS 02.20, the
loader and CGOS.g3a, as v101emu.py puts them together; the driver is v200snap_emu's, which logs the calculator's time at
breakpoints. Every step of an animation ends in anim_step (theme.c): the times it is called at are the steps' times.

cgemu runs 45 million instructions a second and has no caches or bus waits: a real calculator's times differ
(~/dev/cg100/DEVICE-TODO.md has what to look at there)."""
import os, re, struct, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
HOMED = os.path.expanduser('~')
WORK = os.environ.get('CG_V200ANIM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'v200anim'))
os.environ['CG_V101_WORK'] = WORK + '/base'
import emustore                                         # noqa: E402
import v101emu as E                                     # noqa: E402
from onbcfg import seen_cfg, settings                             # noqa: E402
ELF = os.path.join(HERE, '..', 'build-cg', 'cgos')
NM = next((p for p in (os.path.join(HOMED, 'dev/cgdoom-cg100/toolchain/bin/sh-elf-nm'),) if os.path.exists(p)), 'sh-elf-nm')
THEMES = {'Light': 0, 'Amber': 19, 'OLED': 22, 'Femboy Dark': 23}
GIAC_ELF = os.path.join(HERE, '..', '..', 'build-giac', 'giac.elf')           # giac's own program (V200GIAC)
_sym = {}


def missing():
    return [p for p in E.missing() + [E.NORMAL, ELF] if not os.path.exists(p)]


def sym(name, elf=ELF):
    if elf not in _sym:
        d = {}
        for l in subprocess.run([NM, elf], capture_output=True, text=True).stdout.split('\n'):
            p = l.split()
            if len(p) == 3: d[p[2].lstrip('_')] = int(p[0], 16)
        _sym[elf] = d
    return _sym[elf][name]


def hits(o, *addrs):
    """bpt='s lines as [(address, ms)], a call once: the emulator stops twice at the same instruction or once, as the function lies"""
    h = []
    for a, t in re.findall(r'^BP (\w+) ([\d.]+) ', o, re.M):
        if (not addrs or a in addrs) and not any(b == a and float(t) - u < .2 for b, u in h[-4:]): h.append((a, float(t)))
    return h


def cstr(a):
    """a string in the ELF, by its address"""
    global _rodata
    try: _rodata
    except NameError:
        b = open(ELF, 'rb').read()
        sh, n = struct.unpack('>I', b[32:36])[0], struct.unpack('>H', b[48:50])[0]
        _rodata = []
        for i in range(n):
            t = struct.unpack('>10I', b[sh + 40 * i:sh + 40 * i + 40])
            if t[1] != 8 and t[3]: _rodata.append((t[3], b[t[4]:t[4] + t[5]]))
    for base, d in _rodata:
        if base <= a < base + len(d): return d[a - base:d.index(b'\0', a - base)].decode('latin-1')
    return '%08x' % a


def build():
    os.makedirs(WORK + '/base', exist_ok=True)
    os.chmod(WORK, 0o700)
    E.build()
    emustore.link('v200snap_emu', WORK + '/drv')


def drv(*steps):
    p = subprocess.run([WORK + '/drv', E.FLASH] + [s for s in steps if s], capture_output=True, timeout=1800, cwd=WORK)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


_lock, _seen = threading.Lock(), []


def cfg(name, vals):
    with _lock:
        if not _seen: _seen.append(open(seen_cfg(), 'rb').read())
    d = bytearray(_seen[0]).ljust(168, b'\0')
    si = settings()
    if 'MENUANIM' in vals: vals = dict(dict(SELANIM=int(vals['MENUANIM'] != 0)), **vals)      # (V200HOMETILE: both, as before there were two)
    for k, v in vals.items():
        if k == 'full': d[6] = v
        else: i = si.index('SI_' + k); d[12 + i if i < 80 else 96 + i - 80 if i < 107 else 128 + i - 107] = v
    s = 0x5a
    for x in d[:92]: s = (s * 31 + x) & 0xffffffff
    d[92:96] = struct.pack('>I', s)
    s = 0x5a                                # (V200CARET: the values past the 80th)
    for x in d[96:124]: s = (s * 31 + x) & 0xffffffff
    d[124:128] = struct.pack('>I', s)
    if any(d[128:160]):                     # (V210KEYS: and past the 107th, a third)
        d[160] = len(si) - 107
        s = 0x5b
        for x in d[128:161]: s = (s * 31 + x) & 0xffffffff
        d[164:168] = struct.pack('>I', s)
    else: d = d[:128]
    p = os.path.join(WORK, name + '.cfg')
    open(p, 'wb').write(d)
    return p


def installed(name, vals, g3a=None, files=(), start=True, parts=True):
    """CG100+'s HOME with those settings: a state (start=False: it is installed, the OS's menu is open; parts=False: without its parts)"""
    g3a = g3a or E.NORMAL
    c, b = cfg(name, vals), emustore.stored(g3a, parts=parts)
    st, kf = WORK + '/' + name + '.state', WORK + '/' + name + '.key'
    key = E.sha(b, c, WORK + '/drv', *[f for f, _ in files]) + repr(files)
    if not os.path.exists(st) or not os.path.exists(kf) or open(kf).read() != key:
        o = drv('load=' + b, 'put=%s:CG100P.CFG' % c, *['put=%s:%s' % f for f in files],
                *(['launch=CGOS.g3a', 'wait=2500'] if start else []), 'save=' + st)
        if (emustore.STARTED if start else 'put CG100P.CFG') in o: open(kf, 'w').write(key)
        else: print('not installed: %s: %s' % (name, o[-300:]))
    return st


def anim(st, before, key, wait=700):
    """before: keys; then key: (its steps [(what, ms after the key is down)], the frame's end ms, the log)
    (slice: how fine the times are. In whole ms a frame of 16.2 ms read as 17 when it lay across one more tick, over the 16.7 allowed)"""
    o = drv('load=' + st, *[x for k in before for x in ('press=' + k, 'wait=700')], 'slice=0.1', 'bpt=%x:400' % sym('anim_step'),
            'bpt=%x:40' % sym('anim_frame'), 't0', 'down=' + key, 'wait=110', 'up=' + key, 'wait=%d' % wait)
    a, f = '%x' % sym('anim_step'), '%x' % sym('anim_frame')
    hits = re.findall(r'^BP (\w+) ([\d.]+) r4=(\w+) pr=(\w+)', ('\n' + o)[('\n' + o).rfind('\nt0\n'):], re.M)
    return [(cstr(int(r, 16)), float(t)) for b, t, r, _ in hits if b == a], [float(t) for b, t, _, _ in hits if b == f], o


def hold(st, before, key, ms=2600, elf=ELF, shot=None):
    """V200GLIDE: before: driver steps; then key held for ms: (the ms each frame comes at, each step's, the log)"""
    f, a = '%x' % sym('anim_frame', elf), '%x' % sym('anim_until', elf)
    o = drv('load=' + st, *before, 'slice=1', 'bpt=%s:400' % f, 'bpt=%s:1500' % a, 't0', 'down=' + key, 'wait=%d' % ms, 'up=' + key,
            'wait=700', shot and 'panel=' + shot)
    hits = re.findall(r'^BP (\w+) ([\d.]+) ', ('\n' + o)[('\n' + o).rfind('\nt0\n'):], re.M)
    return [float(t) for b, t in hits if b == f], [float(t) for b, t in hits if b == a], o
