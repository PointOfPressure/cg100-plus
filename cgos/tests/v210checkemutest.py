#!/usr/bin/env python3
"""V210CHECK: Check My Working on the calculator build in cgemu: the pages are the simulator's, pixel for pixel (soft floating point, fxlibc's printf), how
long each kind of pair takes, and a page of eight questions. (cgemu has no caches or bus waits: a real calculator is some 2 times slower.)
    python3 tests/v210checkemutest.py [-v]"""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(HERE, 'out'), 'checkemu')
import v200animemu as A
import scratch
import io
from PIL import Image, ImageChops
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


need = A.missing()
if need: print('needs: %s' % need); sys.exit(1)
A.build()
PAIRS = [       # (name, the lines, ms it may take)
    ('expand', '= (x+3)^2\n= x^2+9', 1500),
    ('quadratic', '= x^2-5x+6=0\n= (x-2)(x-3)=0\n= x=2,x=3', 1500),
    ('lost', '= x^2=5x\n= x=5', 1500),
    ('trig', '= 2sin(x)=1 from 0 to 360\n= x=30,x=150', 1500),
    ('trig2', '= sin(2x)=cos(x) from 0 to 360\n= 2sin(x)cos(x)=cos(x)\n= sin(x)=1/2', 1500),
    ('squared', '= sqrt(x+7)=x-5\n= x+7=(x-5)^2\n= x=2,x=9\n= x=9', 1500),
    ('derivative', '= y=x^3*ln(x)\n= derivative: 3x^2*ln(x)+x^2', 1500),
    ('integral', '= 6x^2\n= integral: 2x^3', 1500),
    ('inequality', '= 3-x>1\n= x>2', 1500),
    ('letters', '= v^2=u^2+2*a*s\n= s=(v^2-u^2)/(2*a)', 2500),
]
text = {n: '= check\n%s\n' % t for n, t, _ in PAIRS}
text['all'] = '= check\n' + ''.join('# %s\n%s\n' % (n, t) for n, t, _ in PAIRS[:8])
files = []
for n, t in sorted(text.items()):
    p = os.path.join(A.WORK, n + '.md')
    open(p, 'w').write(t)
    files.append((p, 'My files\\%s.md' % n.upper()))
st = A.installed('check', {}, files=files)
order = sorted(text)
keys = lambda s, w=700: [x for k in s.split() for x in ('press=' + k, 'wait=%d' % w)]
up = '%x' % A.sym('dupdate')
MY = keys('CATALOG 7 MINUS OK', 1500)


def ppm(name):
    """the simulator's screen of the same file"""
    d = tempfile.mkdtemp()
    os.mkdir(d + '/My files')
    for n, t in text.items(): open('%s/My files/%s.md' % (d, n.upper()), 'w').write(t)
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_STORE=d, SIM_SLOW='1')
    return subprocess.run([HERE + '/../sim/build/sim'] + ('CATALOG 7 MINUS OK ' + 'DOWN ' * order.index(name) + 'OK').split(), env=e, capture_output=True)


def run(name, wait, *after):
    shot = '%s/%s.png' % (A.WORK, name)
    if os.path.exists(shot): os.remove(shot)
    o = A.drv('load=' + st, *MY, *keys('DOWN ' * order.index(name), 500), 'slice=1', 'bpt=%s:400' % up, 't0', 'down=OK', 'wait=60', 'up=OK', 'wait=%d' % wait, *after, 'shot=' + shot)
    t = [t for _, t in A.hits(('\n' + o)[('\n' + o).rfind('\nt0\n'):], up)]
    return max([x for x in t if x < wait] or [0]), shot, o


if __name__ == '__main__':
    for n, limit in [(n, l) for n, _, l in PAIRS] + [('all', 4000)]:
        t, shot, o = run(n, 5000)              # (at 5.5 s the battery is looked at: a frame)
        ok = os.path.exists(shot)
        print('     %-11s %6.0f ms' % (n, t))
        p = ppm(n)
        mine, sim = Image.open(shot).convert('RGB') if ok else None, Image.open(io.BytesIO(p.stdout)).convert('RGB')
        # (without the status bar and the scroll bar; the emulator's picture starts a few rows elsewhere)
        diff = ok and min((ImageChops.difference(mine.crop((0, 30 + d, 378, 206 + d)), sim.crop((0, 30, 378, 206))).getbbox() or () for d in range(-8, 9)), key=len)
        check('%s: the simulator\'s page' % n, ok and not diff, diff)
        check('%s: in %d ms' % (n, limit), ok and 0 < t < limit, '%.0f ms %s' % (t, '' if ok else o[-300:]))
    print('v210checkemutest: passed %d of %d' % (passed, total))
    sys.exit(passed != total)
