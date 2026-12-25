#!/usr/bin/env python3
"""V200G3DHW: a graph of 3D Graph is there again however the app was left (docs/reports/REPORT-v200g3dhw.md).

On a calculator on 25 Dec 2026: Z=X^2 drawn, "went out of app, drew it again", an empty box. By BACK to the Function tab, HOME, 3D Graph and the
tab key: leaving freed the points, and the app still said the graph was there.

1. sim   ways out of the graph and back, in three themes: the picture is the one before, turned and zoomed as it was. With the + off, after another
         app: the first row and the View Window, as on Casio's OS (v1g3dtest has its frames)
2. emu   the calculator build in the emulator, those ways again; then with the memory full of a pattern before it starts, freed blocks filled with
         the same, and the emulator's caches and TLBs on (strict): the picture is there and nothing is found
3. walk  random keys at random paces on calculators of 12 to 60 MIPS (the seeds of SEEDS; 45 of the first 150 found the empty box before the fix): never an
         empty box. This is what found it; for the next one of its kind: --walk FROM TO
    python3 tests/v200g3dhwtest.py [-v] [part ...]        CG_REAL_G3A=<CGOS.g3a>: another build
PRIVATE: the emulator's states are Casio's. Prints 'passed N of M'."""
import io, os, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
ARGS = sys.argv[1:]
V = '-v' in ARGS
SEEDS = range(48)
if '--walk' in ARGS:
    i = ARGS.index('--walk')
    SEEDS = range(int(ARGS[i + 1]), int(ARGS[i + 2]))
    ARGS[i:i + 3] = ['walk']
PARTS = [a for a in ARGS if a[0] != '-'] or ['sim', 'emu', 'walk']
SIM = os.environ.get('SIM', '../sim/build/sim')
WORK = os.environ.get('CG_G3DHW_WORK', os.path.join(HERE, 'out', 'v200g3dhw'))
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:300]), flush=True)


def surface(im):            # what has a colour (each row's is another), not the page, the ink or a letter
    r, g, b = im.crop((60, 26, 330, 195)).split()
    most, least = ImageChops.lighter(ImageChops.lighter(r, g), b), ImageChops.darker(ImageChops.darker(r, g), b)
    return ImageChops.difference(most, least).point(lambda v: 255 if v > 90 else 0).histogram()[255]


#---- sim --------------------------------------------------------------------------------------------------------
def sim(keys, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1', **kw)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    log = p.stderr.decode('latin1')
    return Image.open(io.BytesIO(p.stdout)).convert('RGB') if p.stdout else Image.new('RGB', (396, 224)), log[log.rfind('KEY '):]


ROW = '9 OK 2 XTT SQUARE EXE '
DRAW = 'NEXTTAB OK '
TURN = 'LEFT LEFT UP PLUS PLUS '
# after the graph was drawn: the way out and back to it, and the way with the same end that never leaves the app
WAYS = [('BACK, HOME', 'BACK HOME 9 NEXTTAB', 'BACK NEXTTAB'), ('BACK, HOME, twice', 'BACK HOME 9 NEXTTAB BACK HOME 9 NEXTTAB', 'BACK NEXTTAB'),
        ('HOME, BACK', 'HOME 9 BACK NEXTTAB', 'BACK NEXTTAB'), ('HOME, BACK, HOME', 'HOME 9 BACK HOME 9 NEXTTAB', 'BACK NEXTTAB'),
        ('BACK, another row lit, HOME', 'BACK UP HOME 9 NEXTTAB', 'BACK NEXTTAB'), ('BACK, HOME, a key later', 'BACK HOME 9 NEXTTAB LEFT', 'BACK NEXTTAB LEFT'),
        ('BACK, HOME, Execute', 'BACK DOWN HOME 9 OK', 'BACK NEXTTAB'), ('HOME', 'HOME 9', '')]
PLUS = [('BACK, HOME, Calculate', 'BACK HOME 1 HOME 9 NEXTTAB', 'BACK NEXTTAB'), ('HOME, Calculate', 'HOME 1 HOME 9', '')]
if 'sim' in PARTS:
    J = [(t, v, turn, w) for t in ('Light', 'OLED', 'Femboy Dark') for v in ((0, 1) if t == 'Light' else (0,)) for turn in ('', TURN) for w in WAYS + ([] if v else PLUS)]
    def one(j):
        t, v, turn, (name, out, stay) = j
        kw = dict(SIM_THEME=t, **({'SIM_VANILLA': '1', 'SIM_LOWER': '0'} if v else {}))
        return sim(ROW + DRAW + turn + out, **kw), sim(ROW + DRAW + turn + stay, **kw)
    with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8))) as pool: R = list(pool.map(one, J))
    for (t, v, turn, w), ((a, la), (b, lb)) in zip(J, R):
        n = surface(a), surface(b)
        check('sim: %s%s%s: %s' % (t, ', the + off' if v else '', ', turned' if turn else '', w[0]), n[1] > 1500 and a.tobytes() == b.tobytes(), n)
    for name, out in (('HOME', 'HOME 1 HOME 9 '), ('BACK, HOME', 'BACK HOME 1 HOME 9 ')):
        kw = dict(SIM_THEME='Light', SIM_VANILLA='1', SIM_LOWER='0')
        (a, la), (b, lb) = sim(ROW + DRAW + TURN + out, **kw), sim('9 OK 2 XTT SQUARE EXE UP', **kw)
        check('sim: the + off, %s, Calculate: the Function tab, its first row' % name, a.tobytes() == b.tobytes())
        (a, la), (b, lb) = sim(ROW + DRAW + TURN + out + 'NEXTTAB', **kw), sim(ROW + DRAW + TURN + out + 'NEXTTAB OK', **kw)
        check('sim: the + off, %s, Calculate: the View Window, then a new graph' % name, 'Pre-set Windows' in la and b.tobytes() == sim(ROW + DRAW, **kw)[0].tobytes(), la[-200:])


#---- the emulator ------------------------------------------------------------------------------------------------
def emulator():
    """(the driver, a state with CG100+'s HOME, how it gets there), or None"""
    os.environ.setdefault('CG_REAL_WORK', WORK)
    os.environ.setdefault('CG_V200ANIM_WORK', WORK + '/base')
    os.makedirs(WORK, mode=0o700, exist_ok=True)
    keep, sys.argv = sys.argv, sys.argv[:1]
    import v200realtest as R
    import v200animemu as A
    sys.argv = keep
    m = [p for p in (R.S.GO, R.S.EMU_GO + '/strict.go', R.S.EMU_GO + '/usb.go', R.S.FLASH, R.G3A, R.ELF) if not os.path.exists(p)] + A.missing()
    if m: print('not run: missing', *m); return None
    A.build()
    R.S.driver('v200real_emu')
    return R, A
CFG = {'THEME': 23, 'ANGLE': 1, 'HOMEQ': 1}         # Femboy Dark: a black page, the box in white
P = lambda s, w=700: [x for k in s.split() for x in ('press=' + k, 'wait=%d' % w)]
ROW1 = [*P('9', 2500), *P('EXE 2', 1000), *P('XTT SQUARE EXE', 400)]
E = emulator() if 'emu' in PARTS or 'walk' in PARTS else None


def drv(steps, **env):
    R = E[0]
    p = subprocess.run([R.S.driver('v200real_emu'), R.S.FLASH, *steps], capture_output=True, timeout=1500, cwd=WORK, env={**os.environ, **env})
    return (p.stdout + p.stderr).decode('latin1')


def panel(n):
    p = os.path.join(WORK, n + '.png')
    return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (396, 224))


def clean(*names):
    for n in names:
        if os.path.exists(WORK + '/%s.png' % n): os.remove(WORK + '/%s.png' % n)


def emu():
    R, A = E
    X2 = [*ROW1, *P('NEXTTAB EXE'), 'wait=5000']
    OUT = {'HOME': [*P('HOME 9', 2500), 'wait=3000'], 'BACK, HOME': [*P('BACK', 1500), *P('HOME 9', 2500), *P('NEXTTAB'), 'wait=5000'],
           'BACK, HOME, Calculate': [*P('BACK', 1500), *P('HOME 1 HOME 9', 2500), *P('NEXTTAB'), 'wait=5000']}
    st = A.installed('hw', CFG, g3a=R.G3A)
    # as it stands; then memory as something before it may have left it, and the caches
    HARD = ['A5', '00000001', 'rnd1', 'rnd2']
    def plain(n):
        t = 'p%d' % list(OUT).index(n)
        clean(t + '-1', t + '-2')
        return drv(['load=' + st, *X2, 'panel=%s-1.png' % t, *OUT[n], 'panel=%s-2.png' % t]), surface(panel(t + '-1')), surface(panel(t + '-2'))
    base, cfg = R.S.stored(R.G3A), A.cfg('hw', CFG)
    def hard(p):
        t = 'h' + p
        clean(*['%s-%d' % (t, i) for i in range(4)])
        o = drv(['load=' + base, 'put=%s:CG100P.CFG' % cfg, 'strict=1', 'fill=8C200000-8C7E0000:' + p, 'launch=CGOS.g3a', 'wait=5000', 'poison=%x:%s' % (R.sym('_gint_free') & 0x1fffffff, p),
                 *X2, 'panel=%s-0.png' % t, *[x for i, n in enumerate(OUT) for x in (*OUT[n], 'panel=%s-%d.png' % (t, i + 1), *P('BACK', 1500), *P('NEXTTAB'), 'wait=3000')], 'report=after'], CG_EMU_OCI='keep')
        return o, [surface(panel('%s-%d' % (t, i))) for i in range(4)]
    with ThreadPoolExecutor(7) as pool:
        a, b = pool.map(plain, OUT), pool.map(hard, HARD)
        for n, (o, x, y) in zip(OUT, a): check('emu: %s: the graph again' % n, x > 1500 and .8 < y / x < 1.25 and 'FAULT' not in o, (x, y, o[-200:]))
        for p, (o, s) in zip(HARD, b):
            check('emu: memory full of %s, strict: the graph every time' % p, s[0] > 1500 and all(.8 < x / s[0] < 1.25 for x in s) and 'FAULT' not in o, (s, o[-200:]))
            open(WORK + '/hard-%s.log' % p, 'w').write(o)
            check('emu: memory full of %s, strict: nothing found' % p, not found(o), found(o)[:3])


def found(o):
    """strict mode's findings; not how deep the stacks went, and not the cache the loader drops as it starts CG100+ (its own fault, mended on its branch v200real)"""
    r = o[o.rfind('== after'):].split('\n')
    return [l for l in r if l.startswith('STRICT ') and not re.match(r'STRICT (CCR|stack low|the whole data cache dropped.* dropped at 8c7f)', l)] if len(r) > 1 else ['no report']


#---- walk --------------------------------------------------------------------------------------------------------
def look(im):
    """'graph'; 'empty': the small axes of the Graph tab are there and no surface; 'other': another screen"""
    px = im.load()
    ax = sum(1 for y in range(34, 62) for x in (350, 351, 352) if min(px[x, y]) > 150)
    left = sum(1 for y in range(26, 190) for x in range(6, 60) if min(px[x, y]) > 150)
    return 'other' if ax < 12 or left >= 30 else 'graph' if surface(im) > 240 else 'empty'


def steps_of(seed):
    r = random.Random(seed)
    s, ends = [], []
    def tap(k, gap=None):
        h, g = r.choice([40, 60, 80, 120, 200, 450]), r.choice([20, 60, 120, 250, 400, 800, 1500]) if gap is None else gap
        s.extend(['down=' + k, 'wait=%d' % h, 'up=' + k, 'wait=%d' % g])
    def shot():
        s.extend(['wait=%d' % r.choice([4000, 6000, 9000, 17000]), 'panel=w%d-%02d.png' % (seed, len(ends))])
        ends.append(len(s))
    def row(): [tap(k) for k in ('XTT', 'SQUARE', 'EXE')]
    def draw():
        tap('NEXTTAB')
        if r.random() < .7: tap('EXE')
    tap('9'); row(); draw(); shot()
    for i in range(r.randint(3, 7)):
        w = r.random()
        if w < .35: tap('HOME'); tap('9')
        elif w < .5:
            tap('HOME'); tap(r.choice('12504873'))
            for _ in range(r.randint(0, 6)): tap(r.choice(['1', 'XTT', 'SQUARE', 'EXE', 'OK', 'DOWN', 'BACK', 'PLUS']))
            tap('HOME', 1500); tap('9')
        elif w < .6: tap(r.choice(['TOOLS', 'SETTINGS', 'CATALOG'])); tap(r.choice(['BACK', 'AC', 'BACK', 'HOME']))
        elif w < .7: tap(r.choice(['PREVTAB', 'BACK', 'NEXTTAB']))
        elif w < .8: tap('SHIFT'); tap('AC', r.choice([3000, 9000])); tap('ON', 3000)
        else: [tap(r.choice(['LEFT', 'RIGHT', 'UP', 'DOWN', 'EXE', 'OK', 'PGUP', 'AC'])) for _ in range(r.randint(1, 5))]
        w = r.random()
        if w < .4: draw()
        elif w < .6: row(); draw()
        elif w < .7: tap('EXE'); tap('EXE')
        shot()
    return s, ends, r.choice([12, 20, 30, 45, 60])


def walk():
    R, A = E
    st = WORK + '/walk.state'           # (the first row is Z=X^2 and lit: a new row's type is Z= from there on; no View Window before a graph)
    drv(['load=' + A.installed('hw0', dict(CFG, VWIN=0), g3a=R.G3A), *ROW1, *P('UP'), *P('HOME', 2500), 'save=' + st])
    def one(seed):
        s, ends, mips = steps_of(seed)
        names = ['w%d-%02d' % (seed, i) for i in range(len(ends))]
        clean(*names)
        o = drv(['load=' + st, *s], CG_IPS=str(mips * 1000000))
        res = [look(panel(n)) if os.path.exists(WORK + '/%s.png' % n) else 'none' for n in names]
        clean(*[n for n, x in zip(names, res) if x != 'empty'])
        bad = res.index('empty') if 'empty' in res else -1
        return seed, res, 'FAULT' in o, '%d MIPS: %s' % (mips, ' '.join(x[5:] for x in s[:ends[bad]] if x.startswith('down='))) if bad >= 0 else o[-200:]
    all_ = []
    with ThreadPoolExecutor(int(os.environ.get('CG_G3DHW_JOBS', '12'))) as pool:
        for seed, res, fault, why in pool.map(one, SEEDS):
            all_ += res
            check('walk %d: no empty box' % seed, 'empty' not in res and 'none' not in res and not fault, (''.join(x[0] for x in res), why))
    check('walk: a third of the screens or more are graphs', all_.count('graph') > len(all_) // 3, all_.count('graph'))
    if V or '--walk' in sys.argv: print({x: all_.count(x) for x in sorted(set(all_))})


if E and 'emu' in PARTS: emu()
if E and 'walk' in PARTS: walk()
print('v200g3dhwtest: passed %d of %d' % (passed, total))
