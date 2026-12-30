#!/usr/bin/env python3
"""v210glideemutest: a long row's slide on the calculator build, in cgemu (V210GLIDE, docs/reports/REPORT-v210glide.md).

1. steps  one every 16 ms on its way (cgemu's milliseconds: 45 million instructions a second), and what one costs
2. keys   the same keys at the same moments in a list of long names and one of names that just fit: the frames no later, DOWN held too, and
          the same picture at the end as in the simulator; a key while a row slides is as quick as one before it goes
3. rest   after three times the CPU sleeps as in a list of short names"""
import contextlib, io, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(HERE, 'out'), 'glideemu')
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import scratch
import v200animemu as A
import notes, tempfile
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400]))


need = A.missing()
if need: print('needs: %s' % need); sys.exit(1)
os.makedirs(A.WORK, exist_ok=True)
A.build()
TOPICS = 20
LAST = TOPICS - 1               # the frames DOWN held makes on its way from the first to the last
LONG = 'Forced Vibrations, Resonance and the Effects of Damping on Both'


def pack(name, f):
    src, out = tempfile.mkdtemp(), A.WORK + '/' + name
    os.makedirs(out, exist_ok=True)
    os.mkdir(src + '/physics')
    for i in range(1, TOPICS + 1): open('%s/physics/%02d.md' % (src, i), 'w').write('ref: 3.1.%d\ngroup: All\n\n# %s\n\nWords.\n' % (i, f % i))
    with contextlib.redirect_stdout(io.StringIO()): notes.build(out, [src], False)
    return out
P = {'long': pack('long', LONG + ', part %d'), 'short': pack('short', 'Forced Vibrations, Resonanc %d')}
open(A.WORK + '/s.txt', 'w').write('CG100+ subjects 1\nmaths=aqa\nphysics\n')
STATE = {}
for th in ('Light', 'Femboy Dark'):
    for n in P:
        STATE[th, n] = A.installed('%s%d' % (n, A.THEMES[th]), {'full': 1, 'STARTANIM': 0, 'MENUANIM': 0, 'SELANIM': 1, 'CASHOME': 1, 'THEME': A.THEMES[th]},
                                   files=((A.WORK + '/s.txt', 'CGSUBJ.TXT'), (P[n] + '/.CGNPHYS.CGP', '.CGNPHYS.CGP')))
FR, ST, SH = ['%x' % A.sym(n) for n in ('anim_frame', 'slide_step', 'slide_key')]
IN = [x for k in ('LEFT', 'EXE') for x in ('press=' + k, 'wait=900')]       # Notes on HOME: its list of topics


def run(state, *steps, shot=None):
    """the ms after t0 of each frame and of each step"""
    o = A.drv('load=' + STATE[state], *IN, 'sliceus=50', 'bpt=%s:400' % FR, 'bpt=%s:1500' % ST, 't0', *steps, shot and 'panel=' + shot)
    if 'FAULT' in o: print(o[-400:])
    o = ('\n' + o)[('\n' + o).rfind('\nt0\n'):]
    return [t for _, t in A.hits(o, FR)], [t for _, t in A.hits(o, ST)], o


def made(state, *steps):
    """when a line's picture is made: it begins to slide"""
    o = A.drv('load=' + STATE[state], *IN, 'bpt=%x:20' % A.sym('slide_picture'), 't0', *steps)
    return [t for _, t in A.hits(('\n' + o)[('\n' + o).rfind('\nt0\n'):])]


def awake(state, *before):
    o = A.drv('load=' + STATE[state], *IN, *before, 'awake=4000')
    m = re.search(r'^AWAKE ([\d.]+)', o, re.M)
    return float(m[1]) if m else -1


tap = lambda k, on=60: ('down=' + k, 'wait=%d' % on, 'up=' + k)
HELD = ('down=DOWN', 'wait=1600', 'up=DOWN', 'wait=300')
FAST = [x for _ in range(8) for x in (*tap('DOWN', 40), 'wait=40')] + ['wait=300']
J = {}
for th in ('Light', 'Femboy Dark'):
    for n in P:
        J[th, n, 'held'] = ((th, n), *HELD)
        J[th, n, 'fast'] = ((th, n), *FAST)
        J[th, n, 'mid'] = ((th, n), *tap('DOWN'), 'wait=1100', *tap('DOWN'), 'wait=300')
    J[th, 'long', 'go'] = ((th, 'long'), *tap('DOWN'), 'wait=2500')
with ThreadPoolExecutor(6) as ex:
    R = dict(zip(J, ex.map(lambda j: run(j[0], *j[1:]), J.values())))
    B = {(th, n, w): ex.submit(awake, (th, n), *tap('DOWN'), 'wait=%d' % ms) for th in ('Light', 'Femboy Dark') for n in P for w, ms in (('goes', 600), ('rests', 20000))}
    B = {k: v.result() for k, v in B.items()}
for th in ('Light', 'Femboy Dark'):
    R[th, 'long', 'made'] = made((th, 'long'), 'down=DOWN', 'wait=1600'), made((th, 'long'), 'down=DOWN', 'wait=1600', 'up=DOWN', 'wait=700')
    check('%s: ... and it does when DOWN is let go' % th, len(R[th, 'long', 'made'][1]) == 1, R[th, 'long', 'made'][1])
    f, s, _ = R[th, 'long', 'go']
    s = [t for t in s if t > f[-1] + 300] if f else []
    d = [b - a for a, b in zip(s[1:60], s[2:60])]
    check('%s: the first step about 0.4 s after the row' % th, s and 380 <= s[0] - f[-1] <= 500, s and '%.0f ms' % (s[0] - f[-1]))
    check('%s: a step every 16 ms' % th, len(d) > 50 and max(d) < 18 and 15.5 < sum(d) / len(d) < 16.5, d and '%.1f to %.1f ms' % (min(d), max(d)))
    for w in ('held', 'fast', 'mid'):
        a, b = R[th, 'short', w][0], R[th, 'long', w][0]
        if w == 'held':
            # The last row ends DOWN's way: the selector slows down onto it, in steps of about 22 ms, and what comes after it is the list drawn again
            # as it stands. Whether that glide has four steps or five hangs on less than a millisecond, so on where the code lies: frames after it
            # are not the same ones by number (MEND5)
            ends = [x[LAST] - x[LAST - 1] if len(x) > LAST else 999 for x in (a, b)]
            check('%s, held: the last row is reached both ways, its glide at most a step longer' % th, max(ends) < 140 and ends[1] - ends[0] < 31,
                  '%.0f and %.0f ms' % tuple(ends))
            a, b = a[:LAST], b[:LAST]
        late = max([y - x for x, y in zip(a, b)] or [99])
    # (eight names are measured up to their dots in each frame; before V210GLIDE this list's frames came 4 ms later still)
        check('%s, %s: %d frames both ways, none more than 8 ms later' % (th, w, len(a)), abs(len(a) - len(b)) < 2 and len(b) > 1 and late < 8, 'the latest %.1f ms; %d and %d' % (late, len(a), len(b)))
    f, s, _ = R[th, 'long', 'held']
    check('%s: nothing slides while DOWN is held' % th, len(f) > 8 and not R[th, 'long', 'made'][0], R[th, 'long', 'made'][0][:3])
    check('%s: on its way it is awake a part of the time' % th, 0 < B[th, 'long', 'goes'] < 1600, '%.0f ms of 4000' % B[th, 'long', 'goes'])
    a, b = B[th, 'short', 'rests'], B[th, 'long', 'rests']
    check('%s: after three times it sleeps as ever' % th, 0 < b < a + 2, '%.1f ms of 4000, a short one %.1f' % (b, a))
print('v210glideemutest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
