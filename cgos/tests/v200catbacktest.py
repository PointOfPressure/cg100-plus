#!/usr/bin/env python3
"""V200CATBACK: no press is lost, and BACK, HOME, AC and the next key typed act at once (docs/reports/REPORT-v200catback.md).
CG100+ as it is built for the calculator, in the emulator at the calculator's speed (v200animemu.py).

1. catalog  CATALOG on HOME and in Calculate, then BACK at every 10 ms after it went down, with Menu Animations Off and each of its styles:
            taken within 50 ms, and what was there before is on the panel again
2. search   BACK, HOME, AC and the next letter while the list is made, while it scrolls, after a second letter
3. screens  BACK after every key that opens a list or a popup
4. slow     the search with a storage 20 times as slow as the emulator's (110 KB in 62 ms, as measured on the calculator)
5. roll     keys typed one over the other, down to 20 ms apart: each one once, in their order
6. sleep    the next key at every ms round the moment the calculator goes to sleep: seen at once, not when the sleep is over
7. held     a key held: 500 ms, then 50 ms; none after it is let go
8. gap      a key that goes down between the look at the keys and the sleep after it, at every 2 us: taken at once, not a tick later
            (V210LAND: it was taken for one held on: 16 ms late, about one key in a thousand)
    python3 tests/v200catbacktest.py [-v] [part ...]
Not published: it needs the emulator and the OS image. CG_V200ANIM_WORK: its folder. Prints 'passed N of M'."""
import scratch
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(scratch.DIR, 'v200catback'))
import v200animemu as A
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['catalog', 'search', 'screens', 'slow', 'roll', 'sleep', 'held', 'gap']
passed = total = 0
MS = 50


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:400]), flush=True)


if A.missing():
    print('needs: %s' % A.missing())
    print('v200catbacktest: passed 0 of 1')
    sys.exit(1)
A.build()
FILTER, FRAME = '%x' % A.sym('os_key_filter'), '%x' % A.sym('anim_frame')
CODE = {m[1]: int(m[2], 16) for m in re.finditer(r'K_(\w+)\s*=\s*(0x[0-9a-fA-F]+)', open(A.HERE + '/../../lib/cg.h').read())}
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8)))


def slow_storage():
    """the driver's words for it: lib/files.c's os_job, from its start to its ends, runs 20 times as slowly"""
    a = A.sym('os_job')
    d = subprocess.run([A.NM.replace('-nm', '-objdump'), '-d', '--start-address=%d' % a, '--stop-address=%d' % (a + 4000), A.ELF], capture_output=True, text=True).stdout
    body = re.split(r'\n[0-9a-f]+ <', d.split('<_os_job>:')[1])[0]
    return ['readx=20', 'ops=%x:%s' % (a, ','.join('%x' % int(m, 16) for m in re.findall(r'^\s*([0-9a-f]+):.*\trts', body, re.M)))]


def keys_of(log):
    """(the emulator stops once or twice at the same instruction, as the function lies: v200animemu.hits. With slice=1 its clock has whole ms, and one
    may begin between the two: 89 and 90 were one key. The keys are looked at every 16 ms: a second one is never that near)"""
    h = []
    for a, t, r in re.findall(r'^BP (\w+) ([\d.]+) r4=(\w+)', log, re.M):
        if a == FILTER and r != 'ffffffff' and not (h and h[-1][1] == int(r, 16) and float(t) - h[-1][0] < 1.5): h.append((float(t), int(r, 16)))
    return h


def press(st, pre, opener, off, key, slow=()):
    """opener down, and off ms after it key: when it was taken, in ms from its going down (None: never); the panel at the end.
    (The emulator holds a key 91 ms at least, and puts one off that comes while another is on its way up: an opener that would be let
    go sooner stays down until after key. With the slow storage its time runs differently: there it always does)"""
    up = off >= 100 and not slow
    png = tempfile.mktemp(suffix='.png')
    o = A.drv('load=' + st, *slow, *[x for k in pre for x in ('press=' + k, 'wait=900')], 'sliceus=200' if slow else 'slice=1', 'bpt=%s:60' % FILTER,
              'down=' + opener, *(['wait=100', 'up=' + opener, 'wait=%d' % (off - 100)] if up else ['wait=%d' % off]), 't0', 'down=' + key,
              'wait=100', 'up=' + key, None if up else 'up=' + opener, 'wait=1300', 'panel=' + png)
    b = [t for t, k in keys_of(o.split('\nt0')[-1]) if k == CODE[key]]
    im = np.asarray(Image.open(png).convert('RGB')).astype(int) if os.path.exists(png) else None
    return off, b[0] if b else None, im, o


def same(a, b):
    """but for the typing cursor, which blinks"""
    if a is None or b is None: return False
    ys, xs = np.nonzero((a != b).any(2))
    return not len(ys) or (xs.max() - xs.min() < 4 and ys.max() - ys.min() < 26)


def sweep(name, st, pre, opener, key, offs, slow=(), back=True, late=MS):
    r = list(pool.map(lambda f: press(st, pre, opener, f, key, slow), offs))
    lost, over = [f for f, t, _, _ in r if t is None], ['%d: %.0f' % (f, t) for f, t, _, _ in r if t is not None and t > late]
    check(name + ': none lost', not lost, 'lost at %s ms' % lost)
    check(name + ': each within %d ms' % late, not over, over)
    if back:
        odd = [f for f, _, im, _ in r if not same(im, r[-1][2])]
        check(name + ': the screen it leads to', not odd, 'another one at %s ms' % odd)
    if V: print('     the longest %.0f ms' % max([t for _, t, _, _ in r if t is not None] or [-1]))


STYLES = ['Off', 'Slide', 'Fade', 'Zoom', 'Push', 'CRT']
def state(style=1): return A.installed('catback_%d' % style, dict(MENUANIM=style))
R = range(20, 500, 20)

if 'catalog' in PARTS:
    for s, n in enumerate(STYLES):
        st = state(s)
        for name, pre in (('HOME', []), ('HOME, again', ['CATALOG', 'BACK']), ('Calculate', ['1', '1', 'CATALOG', 'BACK'])):
            sweep('catalog %s, %s' % (n, name), st, pre, 'CATALOG', 'BACK', range(20, 420, 10))

if 'search' in PARTS:
    st = state()
    for key in ('AC', 'HOME', '6'): sweep('search opened, then ' + key, st, [], 'CATALOG', key, R)
    for key in ('BACK', 'HOME', 'AC', '6'): sweep('search a first letter, then ' + key, st, ['CATALOG'], '7', key, R)
    for key in ('BACK', '5'): sweep('search a second letter, then ' + key, st, ['CATALOG', '7'], '6', key, R)
    sweep('search DOWN, then BACK', st, ['CATALOG', '7'], 'DOWN', 'BACK', R)
    sweep('search in Calculate, then BACK', st, ['1', '1', 'SHIFT'], 'CATALOG', 'BACK', R)

if 'screens' in PARTS:
    st = state()
    for k in ('TOOLS', 'SETTINGS', 'VARIABLE', 'FORMAT'): sweep('screens %s in Calculate, then BACK' % k, st, ['1', '1'], k, 'BACK', R)
    # (the first time since the start its part is read from the storage and unpacked: BACK is kept, and taken straight after)
    sweep('screens TOOLS > Solve a Question, then BACK', st, ['1', 'TOOLS'], '8', 'BACK', R, late=200)
    sweep('screens ... opened again, then BACK', st, ['1', 'TOOLS', '8', 'BACK', 'TOOLS'], '8', 'BACK', R)
    sweep('screens SETTINGS on HOME, then BACK', st, [], 'SETTINGS', 'BACK', R, late=70)     # (Settings\' part is unpacked first)
    for k, n in (('1', 'Calculate'), ('4', 'Statistics'), ('TAN', 'System')): sweep('screens %s, then HOME' % n, st, [], k, 'HOME', R)

if 'slow' in PARTS:
    st, slow = state(), slow_storage()
    # (the first search since the start asks the OS which parts there are: 4 ms, 85 here, when the OS has not just looked at the storage itself.
    #  Whether it had was the luck of the kept start: main's took 44 ms at once and 116 after 3 s of nothing. CRITHOMEFIX)
    sweep('slow CATALOG, then BACK', st, [], 'CATALOG', 'BACK', R, slow, late=130)
    sweep('slow CATALOG again, then BACK', st, ['CATALOG', 'BACK'], 'CATALOG', 'BACK', R, slow)
    sweep('slow a second letter, then BACK', st, ['CATALOG', '7'], '6', 'BACK', R, slow)
    sweep('slow a second letter, then the third', st, ['CATALOG', '7'], '6', '5', R, slow)
    # (the first letter reads the names of My files: a key tapped wholly inside one such call of the OS is seen by nobody; held on, it is taken after it.
    #  V210USBSCREENS: a listing leaves the OS between its steps when a key has changed: lib/files.c, find_step)
    r = list(pool.map(lambda f: press(st, ['CATALOG'], '7', f, 'BACK', slow), R))
    bad = [(f, t) for f, t, _, _ in r if t is None or t > 180]
    check('slow the first letter, then BACK: lost only inside a call of the OS', len(bad) <= 3, bad)

if 'roll' in PARTS:
    st = state()
    def roll(gap, pre=('1', '1')):
        k = ['4', '5', '6']
        ev = sorted([(i * gap, 0, 'down=' + x) for i, x in enumerate(k)] + [(i * gap + 95, 1, 'up=' + x) for i, x in enumerate(k)])
        steps, t = [], 0
        for at, _, s in ev:
            if at > t: steps.append('wait=%d' % (at - t))
            t = at
            steps.append(s)
        o = A.drv('load=' + st, *[x for q in pre for x in ('press=' + q, 'wait=900')], 'slice=1', 'bpt=%s:60' % FILTER, 't0', *steps, 'wait=1200')
        return [q for _, q in keys_of(o.split('\nt0')[-1])]
    for gap in (20, 30, 45, 60, 80):
        for name, pre in (('Calculate', ('1', '1')), ('HOME\'s search', ('CATALOG',))):
            got = roll(gap, pre)
            check('roll %s, %d ms apart' % (name, gap), got == [CODE['4'], CODE['5'], CODE['6']], got)

if 'sleep' in PARTS:
    st = state()
    def second(gap):
        o = A.drv('load=' + st, 'press=9', 'wait=2500', 'press=EXE', 'wait=1500', 'slice=1', 'bpt=%s:60' % FILTER, 't0', 'press=DOWN', 'wait=%d' % gap, 'press=DOWN', 'wait=1500')
        return gap, [t for t, _ in keys_of(o.split('\nt0')[-1])]
    r = list(pool.map(second, range(270, 330)))
    bad = [(g, t) for g, t in r if len(t) != 2 or t[1] - g > MS]
    check('sleep a second key 270 to 329 ms after the first', not bad, bad)

if 'held' in PARTS:
    st = state()
    for name, pre, key, ms, want in (('Calculate', ['1', '1'], '2', 300, (1,)), ('Calculate', ['1', '1'], '2', 400, (1,)), ('Calculate', ['1', '1'], '2', 1000, (11, 12)),
                                     ('Calculate', ['1', '1'], '2', 3000, (50, 51, 52)), ('HOME\'s search', ['CATALOG'], '7', 400, (1,)),
                                     ('HOME\'s search', ['CATALOG'], '7', 2000, tuple(range(9, 33))), ('HOME: a shortcut', [], '1', 2000, (1,)),
                                     ('Tools: a choice', ['1', 'TOOLS'], '2', 2000, (1,))):
        o = A.drv('load=' + st, *[x for q in pre for x in ('press=' + q, 'wait=900')], 'slice=1', 'bpt=%s:80' % FILTER, 't0', 'down=' + key, 'wait=%d' % ms, 'up=' + key, 'wait=1000')
        t = [a for a, _ in keys_of(o.split('\nt0')[-1])]
        check('held %s, %d ms' % (name, ms), len(t) in want and max(t) <= ms + 20, '%d keys, the first repeat after %s ms, the last at %s' % (len(t), t[1:2], t[-1:]))
        if V: print('     %d keys' % len(t))

if 'gap' in PARTS:
    pre = ['load=' + state(), 'press=1', 'wait=900', 'press=1', 'wait=900', 'sliceus=50', 'bpt=%s:400' % FILTER]
    scan = '%x' % A.sym('keys_update')
    o = A.drv(*pre, 'bpt=%s:4000' % scan, 'down=4', 'wait=100', 'up=4', 'wait=60', 'sliceus=5', 't0', 'wait=40').split('\nt0')[-1]
    at = [t for _, t in A.hits(o, scan)]
    def gap(us):
        o = A.drv(*pre, 'down=4', 'wait=100', 'up=4', 'wait=60', 'waitus=%d' % us, 'sliceus=5', 't0', 'down=5', 'wait=60', 'up=5', 'wait=60')
        t = [t for t, k in keys_of(o.split('\nt0')[-1]) if k == CODE['5']]
        return t[0] if t else 99
    check('gap two looks at the keys, a tick apart', len(at) > 1 and 15 < at[1] - at[0] < 17, at)
    offs = range(int(at[1] * 1000) - 40, int(at[1] * 1000) + 100, 2) if len(at) > 1 else []
    r = list(zip(offs, pool.map(gap, offs))) or [(0, 99)]
    check('gap a key at every 2 us round the second one: none later than 1 ms', max(t for _, t in r) < 1, [x for x in r if x[1] >= 1])
    if V: print('     the longest %.2f ms' % max(t for _, t in r))

print('passed %d of %d' % (passed, total))
