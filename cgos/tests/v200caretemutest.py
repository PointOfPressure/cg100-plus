#!/usr/bin/env python3
"""v200caretemutest: the smooth typing cursor on the calculator build, in cgemu (V200CARET, docs/reports/REPORT-v200caret.md).

1. keys   the same keys at the same moments with the glide off and on: as many frames, none later by more than 1.6 ms (typed: on average; held: the last)
          (cgemu's milliseconds: 45 million instructions a second), and the same picture at the end.
2. power  how long the CPU is awake while a line waits: each Blink against Casio's. A minute of Fade may not cost more than
          0.3 % of it (docs/reports/REPORT-v200caret.md has what that is of the battery)."""
import os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('CG_V200ANIM_WORK', os.path.expanduser('~/dev/cg100/v200caret/t'))
import v200animemu as A
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops
passed = total = 0
def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(what)[:500]))
def done():
    print('passed %d of %d' % (passed, total))
    sys.exit(0 if passed == total else 1)

lost = A.missing()
if lost:
    check('not ready', False, lost)
    done()
os.makedirs(A.WORK, exist_ok=True)
A.build()
FR, ST = '%x' % A.sym('anim_frame'), '%x' % A.sym('caret_step')
THEMES = {'Light': 0, 'Femboy Dark': 23}
def seq(ks, on, off): return [x for k in ks.split() for x in ('down=' + k, 'wait=%d' % on, 'up=' + k, 'wait=%d' % off)]
ONE = ['press=1', 'wait=600']
LONG = ONE + ['press=%d' % (k % 10) for k in range(1, 17)] + ['wait=600']
KEYS = {'typed fast': (ONE, seq('1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 PLUS MUL 1 2', 35, 25)),
        'held LEFT': (LONG, ['down=LEFT', 'wait=1300', 'up=LEFT']),
        'held DEL': (LONG, ['down=DEL', 'wait=1100', 'up=DEL']),
        'a fraction, a power': (ONE, seq('1 PLUS FRAC 2 DOWN 3 RIGHT POW 4 LEFT LEFT DEL', 50, 30))}

def state(th, caret, blink):
    return A.installed('ct_%d_%d_%d' % (THEMES[th], caret, blink), dict(CARET=caret, CARETBLINK=blink, CARETSHAPE=0, THEME=THEMES[th]))
def keys(j):
    th, what, caret = j
    pre, ks = KEYS[what]
    p = '%s/ct_%d_%s_%d.png' % (A.WORK, THEMES[th], re.sub(r'\W', '', what), caret)
    o = A.drv('load=' + state(th, caret, 1 if caret else 0), *pre, 'sliceus=50', 'bpt=%s:400' % FR, 'bpt=%s:800' % ST, 't0', *ks, 'wait=250', 'panel=' + p)
    o = ('\n' + o)[('\n' + o).rfind('\nt0\n'):]
    return [t for _, t in A.hits(o, FR)], [t for _, t in A.hits(o, ST)], p
def awake(j):
    th, blink = j
    o = A.drv('load=' + state(th, 2, blink), *ONE, *[x for k in ('1', 'PLUS', '2') for x in ('press=' + k, 'wait=300')], 'wait=1000', 'awake=6000')
    m = re.search(r'^AWAKE ([\d.]+)', o, re.M)
    return float(m[1]) * 10 if m else -1            # ms a minute

for th in THEMES:                                   # (the states one after another: each is made from the one below it)
    for c, b in ((0, 0), (2, 0), (2, 1), (2, 2), (2, 3)): state(th, c, b)
with ThreadPoolExecutor(6) as ex:
    J = [(th, what, c) for th in THEMES for what in KEYS for c in (0, 2)]
    R = list(ex.map(keys, J))
    P = [(th, b) for th in THEMES for b in range(4)]
    W = dict(zip(P, ex.map(awake, P)))
for i in range(0, len(J), 2):
    (a, _, pa), (b, steps, pb) = R[i], R[i + 1]
    # (a repeat falls up to a tick earlier or later either way: held, it is the last one that says if time was lost)
    late = b[-1] - a[-1] if J[i][1].startswith('held') and a and b else sum(y - x for x, y in zip(a, b)) / max(len(a), 1)
    same = ImageChops.difference(Image.open(pa).convert('RGB'), Image.open(pb).convert('RGB')).getbbox() is None
    check('%s, %s: %d frames both ways, %.1f ms later, %d steps, the same picture' % (J[i][0], J[i][1], len(a), late, len(steps)),
          len(a) == len(b) > 4 and late <= 1.6 and len(steps) > 20 and same, (len(a), len(b), late, len(steps), same))
for th in THEMES:
    c = W[th, 0]
    for b, name, most in ((1, 'Fade', 180), (2, 'Pulse', 360), (3, 'Solid', 0)):
        check('%s: %s is awake %.0f ms a minute, Casio %.0f' % (th, name, W[th, b], c), c > 0 and W[th, b] > 0 and W[th, b] - c <= most, W)
done()
