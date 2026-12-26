#!/usr/bin/env python3
"""V200G3D: 3D Graph is quick, its bar tells the truth (REPORT-v200g3d.md).

1. grid   the simulator: a formula read once for a whole grid gives the evaluator's own values, to the last digit
2. same   the quick picture (while a key is held) and the full one: the same place, the same size, nearly the same pixels,
          with every point, with fewer, and with the fewest
3. first  the calculator build in cgemu: the first picture in time, without a pop-up; a slow formula too
4. held   an arrow held: ten pictures a second, in Light and on a black page, in the frame and in Full Screen
5. bar    with + off "One Moment Please" and its bar: from 0, only growing, never by more than a tenth, full as the picture comes
6. stop   AC while the picture gets finer; the memory after leaving the app
    python3 tests/v200g3dtest.py [-v] [part ...]
Prints 'passed N of M'."""
import io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['grid', 'same', 'emu']
SIM = os.environ.get('SIM', '../sim/build/sim')
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300] if V or not ok else ''))


TEMPLATE = 'OK 1 %s OK OK %s EXE EXE '
PLANE = TEMPLATE % ('DOWN', '1 EXE 1 EXE 1 EXE 0')
SPHERE = TEMPLATE % ('DOWN DOWN', '0 EXE 0 EXE 0 EXE 2')
SADDLE = 'OK 2 XTT SQUARE MINUS ALPHA MINUS SQUARE EXE '
SIN = lambda n, x: ' '.join(['SIN COS'] * n) + ' ' + x + ' RPAR' * (2 * n)
SCENES = {
    'plane': PLANE, 'sphere': SPHERE,
    'cylinder': 'OK 1 DOWN DOWN DOWN OK 2 EXE MINUS 2 EXE 2 EXE 0 EXE 0 EXE EXE ',
    'cone': 'OK 1 UP OK 2 EXE MINUS 2 EXE 2 EXE 0 EXE 0 EXE EXE ',
    'Z=X^2-Y^2': SADDLE, 'Z=sin(X)cos(Y)': 'OK 2 SIN XTT RPAR COS ALPHA MINUS RPAR EXE ',
    'a dome': 'OK 2 SQRT 4 MINUS XTT SQUARE MINUS ALPHA MINUS SQUARE EXE ',
    'a parametric surface': 'OK 3 ALPHA MUL EXE ALPHA DIV EXE ALPHA MUL SQUARE MINUS ALPHA DIV SQUARE EXE ',
    'a curve turned': 'OK 4 XTT SQUARE DIV 3 EXE ',
    'three graphs': SPHERE + 'DOWN ' + PLANE + 'DOWN ' + SADDLE,
    'a slow formula': 'OK 2 %s EXE ' % SIN(4, 'XTT ALPHA MINUS'),
}
POLES = {'Z=tan(X)': 'OK 2 TAN XTT RPAR EXE ', 'Z=1/X': 'OK 2 1 DIV XTT EXE ', 'Z=ln(XY)': 'OK 2 SHIFT EXP XTT ALPHA MINUS RPAR EXE '}
START = lambda n: '9 ' + (SCENES.get(n) or POLES[n]) + 'NEXTTAB'

#---- grid -------------------------------------------------------------------------------------------------------
FORMULAS = ['X^2-Y^2', 'sin(X)cos(Y)', 'sin(XY)', 'sqrt(4-X^2-Y^2)', '1/X', 'XY/(X^2+Y^2)', 'tan(X)', 'X^Y', 'Y^(1/3)', 'e^(-X^2-Y^2)', 'ln(XY)', 'log(X)',
            'abs(XY)', '2', 'X', 'Y', '-X^2', '2X+3Y-1', '(X+Y)^3', 'X^-2', 'sin(X)^2+cos(X)^2', 'asin(X)', 'sinh(X)-Y', '3XY^2-X/Y', 'piX']
if 'grid' in PARTS:
    p = subprocess.run([SIM, '--grid'], input='\n'.join(FORMULAS) + '\n', capture_output=True, text=True, timeout=120)
    out = p.stdout.splitlines()
    for k, f in enumerate(FORMULAS):
        r = out[k].split() if k < len(out) else []
        check('grid: Z=%s: as the evaluator' % f, len(r) == 3 and int(r[0]) > 100 and r[1] == '0' and float(r[2]) == 0, r)


#---- same -------------------------------------------------------------------------------------------------------
def sim(keys, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', **kw)
    return Image.open(io.BytesIO(subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300).stdout)).convert('RGB')


def surface(im):            # what has a colour: not the page, the ink or a letter
    r, g, b = im.crop((0, 26, im.width, im.height)).split()
    return ImageChops.difference(ImageChops.lighter(ImageChops.lighter(r, g), b), ImageChops.darker(ImageChops.darker(r, g), b)).point(lambda v: 255 if v > 60 else 0)


if 'same' in PARTS:
    # the first turn, a closer look, and as far as it goes back
    TURNS = {'': '', 'turned': 'LEFT LEFT UP', 'zoomed': 'PLUS PLUS PLUS PLUS DOWN'}
    J = [(n, t, q) for n in list(SCENES)[:-1] + list(POLES) for t in TURNS for q in ('', '0e', '1e', '3e')]
    def one(j):
        n, t, q = j
        return sim('%s OK OK %s' % (START(n), TURNS[t]), **({'SIM_G3QUICK': q} if q else {}))
    with ThreadPoolExecutor(12) as pool: R = dict(zip(J, pool.map(one, J)))
    for n, t, q in J:
        if not q: continue
        a, b = R[n, t, ''], R[n, t, q]
        A, B = surface(a).getbbox(), surface(b).getbbox()
        far = max(abs(x - y) for x, y in zip(A, B)) if A and B else 99
        d = max(ImageChops.difference(a, b).split(), key=lambda c: sum(c.histogram()[64:]))
        off = sum(d.histogram()[64:]) / (a.width * a.height)
        # (with fewer points the mesh is half as close: it is the place and the size that count)
        fine = q == '0e'
        check('same: %s %s: %s' % (n, t, {'0e': 'every point', '1e': 'fewer', '3e': 'the fewest'}[q]), far <= (1 if fine else 3) and off < (.02 if fine else .11), (A, B, '%.3f' % off))


#---- emu --------------------------------------------------------------------------------------------------------
def emu():
    os.environ.setdefault('CG_V200ANIM_WORK', os.path.expanduser('~/dev/cg100/v200g3d/t'))
    import v200animemu as A
    if A.missing(): print('emu: not run, no ' + ', '.join(A.missing())); return
    A.build()
    A.E.base()
    P = lambda keys, w=300: [x for k in keys.split() for x in ('press=' + k, 'wait=%d' % w)]
    frames = lambda o: [(float(t), h) for t, h in re.findall(r'^T ([\d.]+) lit 1 fnv (\w+)', ('\n' + o)[('\n' + o).rfind('\nt0\n'):], re.M)]
    bar, pop, extras = A.sym('popup_progress_bar'), A.sym('popup_progress'), 'poke=%x:00' % A.sym('os_extras')
    hits = lambda o, a: [(float(t), int(v, 16)) for t, v in re.findall(r'^BP %x ([\d.]+) r4=(\w+)' % a, ('\n' + o)[('\n' + o).rfind('\nt0\n'):], re.M)]
    with ThreadPoolExecutor(int(os.environ.get('CG_V200G3D_JOBS', '8'))) as pool:
        # animations as they come: the turn to the Graph tab is the pop-up's or the first picture itself
        S = {n: pool.submit(A.installed, 'g3d-' + n, v) for n, v in (('light', {'THEME': 0, 'ANGLE': 1}), ('oled', {'THEME': 22, 'ANGLE': 1}), ('full', {'THEME': 0, 'ANGLE': 1, 'full': 1}), ('oledfull', {'THEME': 22, 'ANGLE': 1, 'full': 1}))}
        S = {k: s.result() for k, s in S.items()}
        run = lambda st, *s: pool.submit(A.drv, 'load=' + S[st], 'wait=300', *s)
        F = {n: run('light', *P(START(n)), 'slice=1', 'bpt=%x:9' % pop, 't0', 'down=OK', 'trace=5:22', 'up=OK', 'trace=5:700') for n in SCENES}
        HELD = [('light', n) for n in SCENES if n != 'a slow formula'] + [('oled', 'sphere'), ('oled', 'three graphs'), ('full', 'three graphs'), ('oledfull', 'Z=X^2-Y^2')]
        H = {j: run(j[0], *P(START(j[1])), 'press=OK', 'wait=3500', 'down=LEFT', 'wait=900', 't0', 'trace=2:1000', 'up=LEFT', 'wait=900') for j in HELD}
        B = {n: run('light', extras, *P(START(n)), 'slice=1', 'bpt=%x:400' % bar, 't0', 'down=OK', 'trace=5:22', 'up=OK', 'trace=5:700') for n in SCENES}
        # AC while the full picture is on its way: it stays the quick one, and turns; then out of the app, six times
        GO = P(START('three graphs'))
        T = run('light', *GO, 'press=OK', 'wait=3500', *P('LEFT', 60), 'press=AC', 'wait=1500', 't0', 'down=LEFT', 'trace=5:22', 'up=LEFT', 'trace=5:400')
        # ... and that AC is the last thing that changes the picture
        Q = run('light', *GO, 'press=OK', 'wait=3500', 'down=LEFT', 'wait=60', 'up=LEFT', 'wait=60', 't0', 'down=AC', 'trace=5:22', 'up=AC', 'trace=5:1500')
        at = next(v for k, v in A._sym[A.ELF].items() if k.startswith('arenas') and v >> 24 == 8)       # (in RAM; LTO may add to its name)
        ptr = re.search(r'^peek \S+ ((?:[0-9a-f]{2} ?)+)', A.drv('load=' + S['light'], 'peek=%08x:32' % at), re.M).group(1).replace(' ', '')
        heaps = ['peek=%08x:20' % (int(x, 16) + 36) for x in re.findall('.{8}', ptr) if int(x, 16)]
        # (straight to the graph: OK on a row of the Function tab leaves an Undo step, which is kept)
        # (the waits: a tap in the emulator lasts a few looks at the keys, and is over before a picture being drawn is left)
        visit = ['press=9', 'wait=2500', 'press=NEXTTAB', 'wait=700', 'press=NEXTTAB', 'wait=2500', *P('LEFT LEFT UP', 150), 'press=TOOLS', 'wait=400', 'press=3', 'wait=1200', 'press=RIGHT', 'wait=400', 'press=HOME', 'wait=900']
        M = run('light', *GO, 'press=OK', 'wait=3500', 'press=HOME', 'wait=900', *visit, *heaps, *visit * 6, *heaps)

        for n, f in F.items():
            o = f.result()
            fr = [t for t, _ in frames(o)]
            # (the first frames after OK: the picture itself; what is first there with a pop-up is the pop-up)
            limit = 500 if n in ('plane', 'sphere', 'cylinder', 'cone', 'three graphs') else 1000
            shown = min((t for t in fr if t > 0 and t != 110), default=9e9)
            check('first: %s: a picture %d ms after OK' % (n, shown), shown <= limit and 'FAULT' not in o, fr)
            check('first: %s: no pop-up' % n, not hits(o, pop), hits(o, pop))
        for (st, n), f in H.items():
            t = [a for a, _ in frames(f.result()) if a > 0]
            gaps = [b - a for a, b in zip(t, t[1:])]
            rate = 1000 * len(gaps) / sum(gaps) if gaps else 0
            check('held: %s, %s: %.1f pictures a second' % (n, st, rate), rate >= 10, gaps)
        for n, f in B.items():
            o = f.result()
            b = hits(o, bar)
            v = [x for _, x in b]
            up = [y - x for x, y in zip(v, v[1:])]
            fr = [t for t, _ in frames(o)]
            after = min((t - b[-1][0] for t in fr if b and t >= b[-1][0]), default=99)
            check('bar: %s: %d steps, from 0 to full, up only, by %d thousandths at most' % (n, len(v), max(up or [0])),
                  len(v) > 10 and v[0] == 0 and v[-1] == 1000 and min(up) >= 0 and max(up) <= 100, b)
            check('bar: %s: ... full as the picture comes' % n, v and len([t for t in fr if b[-1][0] <= t]) >= 1 and after <= 60, (b[-1:], fr[-6:]))
        o = T.result()
        check('stop: AC, then an arrow: it turns', len({h for _, h in frames(o)}) >= 2 and 'FAULT' not in o, o[-300:])
        t = [t for t, _ in frames(Q.result())]
        check('stop: AC while the picture gets finer: nothing moves 0.2 s later', t and t[-1] <= 200, t)
        b = re.findall(r'^peek \S+ ((?:[0-9a-f]{2} ?)+)', M.result(), re.M)
        live = [int(x.replace(' ', '')[:8], 16) for x in b]
        h = len(live) // 2
        check('stop: six visits to the app: as many blocks of memory taken as after one (%s)' % live[:h], h and live[:h] == live[h:], live)


if 'emu' in PARTS: emu()
print('v200g3dtest: passed %d of %d' % (passed, total))
