#!/usr/bin/env python3
r"""V200REAL: what stopped CG100+ on a real calculator on 24 Dec 2026, once more on Casio's OS 02.20 in the emulator.

  short   memory that runs short: the part of an app that nobody uses is open and of the rest only 50 KB are left in one piece. A Python script,
          a 3D graph, Spreadsheet, Memory, a statistics graph: the same screens as with plenty, no message, no record
          (before: Memory ERROR in Python, an empty 3D Graph, a crash where a picture could not be unpacked)
  stress  every part that nothing runs in is closed at every malloc: the same screens again
  stuck   a loop that never ends, in 3D Graph and in the interrupt of the USB module: after 20 s the screen says so, AC leaves, the
          next start writes one record: the app, the last keys, the memory, the calls. CG100+ starts and works again
  alive   half a minute with no key, a minute off, a Python loop of half a minute: no message, no record
  gint    the build has the gint that tools/get-toolchain.sh names in it, not one somebody was still working on (V200GINT)
  cable   a computer on the USB cable, and one whose cable loses the acknowledgement of each SETUP, so that it is sent twice: CG100+
          answers it and the keys. After the link was closed no storage call plugs the calculator in again.
          With a gint that has no GINT_CU_USB yet the interrupt hangs there: then the message has to come, and AC has to leave

The emulator needs the USB host (usb.go, in the emulator's branch v200real until it is merged: CG_REAL_EMU). PRIVATE: its states are Casio's.
    python3 tests/v200realtest.py [-v] [group ...]        CG_REAL_G3A=<CGOS.g3a>: another build (what failed before)"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
H = os.path.expanduser('~')
WORK = os.environ.get('CG_REAL_WORK', os.path.join(HERE, 'out', 'v200real'))
for d in (os.environ.get('CG_REAL_EMU'), os.path.join(H, 'dev/casio-cg100-v200real/emu_go')):
    if d and os.path.exists(d + '/usb.go'):
        os.environ['CG_EMU_GO'] = d
        break
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '../tools'))
import emustore as S                    # noqa: E402
import packcore                         # noqa: E402
import v101emu as V                     # noqa: E402
from PIL import Image                   # noqa: E402
G3A = os.environ.get('CG_REAL_G3A', V.NORMAL)
ELF = os.path.join(HERE, '..', 'build-cg', 'cgos')
TC = os.environ.get('CG_TOOLCHAIN', os.path.join(H, 'dev/cgdoom-cg100/toolchain'))
VERB = '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
TOTAL = 46
passed = total = 0


def case(name, ok, detail=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(detail)[-900:]), flush=True)


def miss():
    m = [p for p in (S.GO, S.EMU_GO + '/usb.go', S.FLASH, S.MPM, G3A, ELF) if not os.path.exists(p)]
    if m:
        print('not run: missing', *m)
        print('v200realtest: passed 0 of %d' % TOTAL)
        sys.exit(1)


def drv(*steps):
    p = subprocess.run([S.driver('v200real_emu'), S.FLASH, *steps], capture_output=True, timeout=3000, cwd=WORK)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


def keys(s, wait=250): return [x for k in s.split() for x in ('press=' + k, 'wait=%d' % wait)]
def px(n): return Image.open(os.path.join(WORK, n + '.png')).convert('RGB')
def same(a, b, box=None):
    try: return px(a).crop(box).tobytes() == px(b).crop(box).tobytes()
    except OSError: return False


HOME = keys('HOME', 1200)
LEAVE = keys('TOOLS', 800) + keys('1', 5000) + keys('HOME', 3000)       # from HOME (a second HOME there is "Recent") to Casio's: the storage can be read
OUT = keys('HOME', 1500) + LEAVE


def log_of(tag):
    p = os.path.join(WORK, tag + '.log')
    if os.path.exists(p): os.remove(p)
    return 'get=CG100P.LOG:' + p


def log_text(tag):
    p = os.path.join(WORK, tag + '.log')
    return open(p, encoding='latin1').read() if os.path.exists(p) else '== not read'


_syms = {}
def sym(name):
    """where a function is in the calculator's RAM, or a variable"""
    if not _syms:
        nm = os.path.join(TC, 'bin/sh-elf-nm')
        for l in subprocess.run([nm, ELF], capture_output=True, text=True, check=True).stdout.splitlines():
            p = l.split()
            if len(p) == 3: _syms.setdefault(re.sub(r'\..*', '', p[2]), int(p[0], 16))
    a = _syms[name]
    if a >= 0x08100000: return a - 0x08100000 + 0x8C160000
    return ((0x8C7F0000 - (len(packcore.unpack(open(G3A, 'rb').read())) - 0x7000)) & ~0xFFFF) + a - 0x00300000


# CG100+'s own link is off until HOME > Link > When plugged in > Remote (V200CABLE)
REMOTE = keys('CATALOG RPAR COS 8 LPAR', 300) + ['wait=500'] + keys('EXE', 1000) + keys('4', 800) + keys('3', 800) + keys('BACK', 3000) + keys('BACK', 3000)   # (long: the setting is saved then, and a BACK pressed during that stays in the OS's own key buffer: the Add-ins page took it after AC)


# ---------------------------------------------------------------- memory

# the symbolic maths: a part of 1.5 MB, open and used by nobody afterwards
EXPAND = keys('1', 2500) + keys('SHIFT CATALOG', 1500) + keys('SQUARE PLUS 4 XTT 8 POW', 400) + ['wait=1500'] + keys('EXE', 1500) \
    + keys('LPAR XTT PLUS 1 RPAR SQUARE') + keys('RIGHT RIGHT') + keys('EXE', 4000)
PARABOLA = keys('EXE 2', 1200) + keys('XTT SQUARE') + keys('EXE', 1000)      # 3D Graph: Z= x squared in the first row
DRAW = keys('NEXTTAB EXE', 1500)
APPS = [('Python', keys('POW', 2500) + keys('NEXTTAB', 7000)),
        ('3D', keys('9', 2500) + PARABOLA + DRAW + ['wait=8000']),
        ('3D turned', keys('9', 2500) + DRAW + ['wait=2000'] + keys('RIGHT RIGHT UP', 300) + ['wait=8000']),
        ('Spreadsheet', keys('FRAC', 2500)), ('Memory', keys('COS', 2500)),
        ('Statistics', keys('4', 2500) + keys('1 EXE 2 EXE 4 EXE', 400) + ['wait=600'])]


def tour(tag, *how):
    py = os.path.join(WORK, 'module.py')
    open(py, 'w').write('x=1\nprint(x)\n')
    st = S.stored(G3A)
    steps = ['load=' + st, 'wait=1000', 'put=%s:module.py' % py, 'launch=CGOS.g3a', 'wait=2000', *V.TOUR_START_OFF, *EXPAND, 'panel=%s-0.png' % tag, *HOME, *how, 'heap=start']
    for i, (n, k) in enumerate(APPS): steps += [*k, 'panel=%s-%d.png' % (tag, i + 1), *HOME]
    return drv(*steps, 'heap=end', *LEAVE, log_of(tag))


def memory(ex):
    runs = [('plenty', ()), ('short', ('eat=50000',))]
    if G3A == V.NORMAL: runs.append(('stress', ('poke=%X:01' % sym('_mem_stress'),)))
    if ONLY: runs = [r for r in runs if r[0] in ONLY or r[0] == 'plenty']
    logs = dict(zip([r[0] for r in runs], ex.map(lambda r: tour(r[0], *r[1]), runs)))
    p = logs['plenty']
    case('memory: with plenty, the heap is whole and nothing is recorded', len(re.findall('^heap .* whole true', p, re.M)) == 2 and not re.search('(?m)^== ', log_text('plenty')), p + log_text('plenty'))
    for t in [r[0] for r in runs][1:]:
        if t == 'short':
            m = re.search(r'heap start: free (\d+)', logs[t])
            case('short: 50 KB in one piece is all there is', 'eat 50000 ok' in logs[t] and m and int(m.group(1)) < 250000 and ' largest 50000 ' in logs[t], logs[t])      # (V210FORMLOOK: more small pieces between the parts, which open in another order)
        case(t + ': the symbolic maths before it', same('plenty-0', t + '-0'))
        for i, (n, _) in enumerate(APPS):       # (Python's cursor blinks: the lines over it)
            case('%s: %s is as with plenty' % (t, n), same('plenty-%d' % (i + 1), '%s-%d' % (t, i + 1), (0, 24, 396, 96) if n == 'Python' else None), 'plenty-%d.png, %s-%d.png' % (i + 1, t, i + 1))
        case(t + ': the heap is whole after it', re.search('^heap end: .* whole true', logs[t], re.M), logs[t])
        case(t + ': no record', not re.search('(?m)^== ', log_text(t)), log_text(t))


# ---------------------------------------------------------------- a freeze

LOOP = 'affe0009affe0009'               # bra to itself, nop
def told(n):
    """the message over the bottom 40 rows: a white line, white on black"""
    im = px(n)
    row = lambda y: im.crop((0, y, 396, y + 1)).convert('L').getextrema()
    return row(184)[0] > 240 and row(222)[1] < 10 and im.crop((0, 189, 200, 200)).convert('L').getextrema()[1] > 240


RECORD = re.compile(r'== \S+ \S+ freeze\nbuild \S+ (?:normal|giac), OS 02\.20\.0000\nin 3D Graph, screen [0-9A-F]{8}(, doing 3D points \d+)?\nkeys (?:key|[A-Z<>]+)(?:, (?:key|[A-Z<>]+))*\n'
                    r'(?:mem _\w+ [0-9A-F]{8}-[0-9A-F]{8} free \d+, largest \d+, \d+ blocks\n)+(?:open [^\n]+\n)?(?:last refused[^\n]*\n)?no key looked at for 20 s\n'
                    r'calls((?: [0-9A-F]{8})+)\n(?:log [^\n]*\n)+')


def stuck(ex):
    st = S.toured(G3A, V.TOUR_START_OFF)
    cone = keys('9', 2500) + PARABOLA
    draw = DRAW
    end = ['wait=16000', 'panel=%s-early.png', 'wait=8000', 'panel=%s-told.png', *keys('AC', 4000), 'panel=%s-left.png', 'usb=off', 'wait=1500', 'EXE', 'wait=5000', 'panel=%s-home.png', *keys('1', 2500),
           *keys('1 PLUS 2'), *keys('EXE', 1000), 'panel=%s-again.png', *OUT, None]

    def go(j):
        tag, steps = j
        return drv('load=' + st, *steps, *[log_of(tag) if x is None else x.replace('%s', tag) for x in end])
    # (the wait: the pause save, or the next start is the welcome tour)
    jobs = [('stuck-3d', ['wait=15000', *cone, 'poke=%X:%s' % (sym('_ev_grid_row'), LOOP), *draw]),
            ('stuck-usb', [*REMOTE, 'wait=15000', *cone, *draw, 'wait=3000', 'poke=%X:%s' % (sym('_usb_interrupt_handler'), LOOP), 'usb=0:1', 'wait=22000'])]        # (its link opens, closes for the pause save, and opens again after 21 s)
    for (tag, _), o in zip(jobs, ex.map(go, jobs)):
        t = log_text(tag)
        if tag == 'stuck-3d': case(tag + ': not a message too early', not told(tag + '-early'))      # (when the other one hangs is up to the computer)
        case(tag + ': after 20 s the screen says it', told(tag + '-told'), o)
        case(tag + ': AC leaves CG100+', not told(tag + '-left') and same(tag + '-left', 'stuck-3d-left'), o)
        case(tag + ': it starts and works again', same(tag + '-again', 'stuck-3d-again') and not told(tag + '-again') and not told(tag + '-home'), o)
        m = RECORD.search(t)
        case(tag + ': one record of it', m and len(re.findall('(?m)^== ', t)) == 1, t or o)
        case(tag + ': with the calls that led there', m and len(m.group(2).split()) >= 4, t)
        if tag == 'stuck-3d': case(tag + ': and the stage of the graph', m and m.group(1), t)


def alive(ex):
    st = S.toured(G3A, V.TOUR_START_OFF)
    new = ['load=' + S.stored(G3A), 'wait=1000', 'put=%s:module.py' % os.path.join(WORK, 'loop.py'), 'launch=CGOS.g3a', 'wait=2000', *V.TOUR_START_OFF]
    py = os.path.join(WORK, 'loop.py')
    open(py, 'w').write('n=0\nwhile n<10**9:\n  n+=1\n')

    def go(j): return drv(*(new if j[0] == 'loop' else ['load=' + st]), *j[1], *OUT, log_of('alive-' + j[0]))
    P = lambda n: 'panel=alive-%s.png' % n
    jobs = [('idle', ['panel=alive-a.png', 'wait=100000', P('b')]),              # (over the dimming: from there the waits are longer, V200POWER)
            ('off', [*keys('SHIFT', 400), 'press=AC', 'wait=8000', 'long=60', 'press=ON', 'wait=4000', P('c'), 'wait=3000', P('d')]),
            ('loop', [*keys('POW', 2500), *keys('NEXTTAB', 2000), 'wait=32000', P('e'), *keys('AC', 2500), P('f')])]
    out = dict(zip([j[0] for j in jobs], ex.map(go, jobs)))
    case('alive: 100 s with no key, dimmed in between', not told('alive-b') and same('alive-a', 'alive-b'), out['idle'])
    case('alive: a minute off', not told('alive-c') and not told('alive-d'), out['off'])
    case('alive: a Python loop of half a minute, AC stops it', not told('alive-e') and not told('alive-f') and not same('alive-e', 'alive-f'), out['loop'])
    case('alive: no record', not any('== ' in log_text('alive-' + j[0]) for j in jobs), [log_text('alive-' + j[0]) for j in jobs])


# ---------------------------------------------------------------- the toolchain

def gint():
    """on 24 Dec unfinished gints got into the shared toolchain, and nothing told the builds made then from the others"""
    want = re.search(r'(?m)^GINT_COMMIT=([0-9a-f]{40})$', open(os.path.join(HERE, '../../tools/get-toolchain.sh')).read()).group(1)[:7]
    has = sorted(set(re.findall(rb'-cu-([0-9a-f]{7}(?:-dirty)?)\0', open(ELF, 'rb').read())))
    case('gint: the build has the one get-toolchain.sh names, cu-' + want, has == [want.encode()], 'it has %s: tools/get-toolchain.sh, ./build.sh cgos' % has)


# ---------------------------------------------------------------- the cable

def cable(ex):
    st = S.toured(G3A, V.TOUR_START_OFF)
    sym('_main')
    fixed = G3A == V.NORMAL and '_usb_control_abort' in _syms      # what is in this build, not in the toolchain of the moment

    def go(us):
        # plugged in with a 3D graph on the screen. Then the link is held for a storage call (the pause save) again and again
        t = 'cable-%d' % us
        return drv('load=' + st, *REMOTE, *keys('9', 2500), *PARABOLA, *DRAW, 'wait=4000', 'usb=%d:1' % us, 'wait=%d' % (36000 if fixed or not us else 60000),
                   'usblog', 'panel=%s-a.png' % t, *(keys('AC', 4000) if us and not fixed else []), *keys('HOME', 1500), *keys('1', 2000), *keys('1 PLUS 2'), *keys('EXE', 1000), 'panel=%s-b.png' % t,
                   *keys('HOME', 9000), *keys('1', 9000), 'usb=off', 'wait=500', 'usblog')
    for us, o in zip((0, 6, 20, 45), ex.map(go, (0, 6, 20, 45))):
        n = 'cable, %s: ' % ('each SETUP twice, %d us apart' % us if us else 'a good one')
        first = o.split('shot cable-')[0]
        if us and not fixed:
            case(n + 'the interrupt hangs in this gint: the screen says so', told('cable-%d-a' % us), o)
            case(n + '... and AC leaves', not told('cable-%d-b' % us), o)
            continue
        case(n + 'the computer gets its answers', 'configured' in first and 'error' not in first, o)
        case(n + 'the keys are answered', same('cable-%d-b' % us, 'cable-0-b') and not told('cable-%d-b' % us), o)
        if us: continue
        # a "connected" has to end in an answer: again and again on the bus with nobody there is what the laptop saw for minutes. Once
        # is what plugging in is: the link opens, and is closed for the storage call that comes with it
        ev = re.findall(r'(?m)^USB\s+([\d.]+) ms  (connected|gone|configured)', o.split('shot cable-0-b.png')[-1])
        lone = [a for a, b in zip(ev, ev[1:]) if a[1] == 'connected' and b[1] == 'gone']
        case(n + 'not again and again on the bus with nobody to answer', len(ev) > 2 and len(lone) <= 1, o)


def main():
    miss()
    os.makedirs(WORK, exist_ok=True)
    os.chmod(WORK, 0o700)
    S.driver('v200real_emu')
    with ThreadPoolExecutor(4) as ex:
        if not ONLY or set(ONLY) & {'short', 'stress'}: memory(ex)
        if not ONLY or 'stuck' in ONLY: stuck(ex)
        if not ONLY or 'alive' in ONLY: alive(ex)
        if not ONLY or 'gint' in ONLY: gint()
        if not ONLY or 'cable' in ONLY: cable(ex)
    print('v200realtest: passed %d of %d' % (passed, total))


if __name__ == '__main__': main()
