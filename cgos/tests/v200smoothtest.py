#!/usr/bin/env python3
"""V200SMOOTH: Graph Lines, Smooth or Casio (src/lines.c, docs/reports/REPORT-v200smooth.md).

1. cover   the drawer alone (sim --lines): lines at every slope, place and width against the exact area worked out here; round
           ends; a line in 40 pieces is the line in one; where two lines cross or a curve turns, the most of them, never a sum
2. curves  Graph&Table: each branch in one piece, no gaps, to the plot's edge; an asymptote not joined; the middle in full colour
3. styles  how wide Normal, Thick, Thin are and what Broken and Dot leave out; a colour hard to see is drawn wider
4. themes  in every theme each edge lies between the line's colour and the page's, both the theme's own
5. casio   Graph Lines Casio is what the + off draws, pixel for pixel, in every graph app; with the + off it is always Casio's
6. setting its rows, HOME's search, kept after the end
7. times   the calculator build in cgemu: a graph as soon with Smooth as with Casio, and panned as soon
    python3 tests/v200smoothtest.py [-v] [part ...]
Prints 'passed N of M'."""
import io, math, os, random, re, shutil, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['cover', 'curves', 'styles', 'themes', 'casio', 'setting', 'times']
SIM = os.path.abspath(os.environ.get('SIM', '../sim/build/sim'))
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8)))
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


#---- the drawer alone ------------------------------------------------------------------------------------------
def covers(paths):          # [(width in pixels, [[(x, y), ...], ...])] -> 48 x 48 covers, 0..1
    t = ''.join('%d %s\n' % (round(w * 256), ' | '.join(' '.join('%.6f %.6f' % p for p in part) for part in parts)) for w, parts in paths)
    out = subprocess.run([SIM, '--lines'], input=t, capture_output=True, text=True, timeout=300).stdout.split('\n')[:-1]
    assert len(out) == len(paths), len(out)
    return [np.frombuffer(o.encode('latin1'), np.uint8).reshape(48, 48).astype(float) / 32 - 1.5 for o in out]


def exact(w, a, b, n=16):   # the area of each pixel within w / 2 of the line from a to b (n x n points a pixel)
    s = (np.arange(48 * n) + .5) / n - .5
    x, y = np.meshgrid(s, s)
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    inside = np.hypot(x - a[0] - t * dx, y - a[1] - t * dy) <= w / 2
    return inside.reshape(48, n, 48, n).mean(axis=(1, 3))


if 'cover' in PARTS:
    rnd = random.Random(1)
    J = []
    for w in (1.1, 1.75, 2.75, 3.25, 4.5):
        for k in range(48):
            a, r = math.pi * k / 48 + .001, 17
            cx, cy = 23.5 + rnd.random(), 23.5 + rnd.random()
            J.append((w, (cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))))
    got = covers([(w, [[a, b]]) for w, a, b in J])
    ends = lambda a, b: np.minimum(*[np.hypot(np.arange(48)[None, :] - p[0], np.arange(48)[:, None] - p[1]) for p in (a, b)])
    for (w, a, b), g in zip(J, got):
        d = np.abs(g - exact(w, a, b))
        end = ends(a, b) < w / 2 + 1.5
        check('cover: %.2f wide, %.0f degrees' % (w, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), d[~end].max() <= .07 and d[end].max() <= .16 and d.mean() < .002,
              'along it %.3f, at its ends %.3f' % (d[~end].max(), d[end].max()))
    # in pieces: 40 of them, some shorter than a pixel
    Q = []
    for w in (1.1, 1.75, 2.75, 3.25, 4.5):
        for a in (3, 29, 45, 61, 90, 118, 151):
            u, v = 19 * math.cos(math.radians(a)), 19 * math.sin(math.radians(a))
            cut = sorted([-1, 1] + [rnd.uniform(-1, 1) for _ in range(39)])
            Q += [(w, [[(24.2 + u * c, 23.7 + v * c) for c in cut]]), (w, [[(24.2 - u, 23.7 - v), (24.2 + u, 23.7 + v)]])]
    R = covers(Q)
    for (w, p), g, h in zip(Q[::2], R[::2], R[1::2]):
        check('pieces: %.2f wide: 40 pieces are one line' % w, np.abs(g - h).max() <= .13, np.abs(g - h).max())
    # crossing: the most of the two, not a sum; the same path twice: once
    for w in (1.1, 1.75, 2.75, 3.25, 4.5):
        A, B = [(5.3, 8.1), (42.2, 37.4)], [(7.7, 40.9), (39.1, 4.6)]
        both, a, b, twice, back = covers([(w, [A, B]), (w, [A]), (w, [B]), (w, [A, A]), (w, [A + A[::-1]])])
        check('crossing, %.2f wide: the most of the two, nowhere more' % w, (both == np.maximum(a, b)).all())
        check('the same line twice, %.2f wide: once' % w, (twice == a).all() and np.abs(back - a).max() <= .1, np.abs(back - a).max())
    # a bend: no notch outside, no blob inside
    for a in (30, 80, 120, 165):
        P = [(8.0, 24.0), (24.0, 24.0), (24 + 15 * math.cos(math.radians(a)), 24 + 15 * math.sin(math.radians(a)))]
        g = covers([(3.25, [P])])[0]
        want = np.maximum(exact(3.25, P[0], P[1]), exact(3.25, P[1], P[2]))
        check('a bend of %d degrees: round, and no darker' % a, np.abs(g - want).max() <= .2 and g.max() <= 1, np.abs(g - want).max())
    # a circle in 100 pieces, against the ring's exact area
    n, s = 16, (np.arange(48 * 16) + .5) / 16 - .5
    x, y = np.meshgrid(s, s)
    ring = (np.abs(np.hypot(x - 23.4, y - 24.3) - 15.2) <= .875).reshape(48, n, 48, n).mean(axis=(1, 3))
    g = covers([(1.75, [[(23.4 + 15.2 * math.cos(t * math.pi / 50), 24.3 + 15.2 * math.sin(t * math.pi / 50)) for t in range(101)]])])[0]
    check('a circle in 100 pieces: the ring', np.abs(g - ring).max() <= .1, np.abs(g - ring).max())


#---- the app ----------------------------------------------------------------------------------------------------
def sim(keys, app='gt', err=False, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP=app, SIM_RAD='1', **{k: str(v) for k, v in env.items()})
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=600)
    im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int)
    return (im, p.stderr.decode('latin-1')) if err else im


D = ' EXE NEXTTAB OK'
PLOT = (slice(27, 190), slice(3, 380))
CURVES = {'sin X': ('SIN XTT RPAR', 1), 'X squared': ('XTT SQUARE', 1), '1/X': ('1 DIV XTT', 2), 'tan X': ('TAN XTT RPAR', 5), 'ln X': ('SHIFT EXP XTT RPAR', 1),
          '2X+1': ('2 XTT PLUS 1', 1), 'X^3-3X': ('XTT POW 3 RIGHT MINUS 3 XTT', 1), '2': ('2', 1), 'sin 9X': ('SIN 9 XTT RPAR', 1),
          'a circle': ('XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 9', 1)}
def ink(im, base, col=(0, 0, 248)):     # how much of the line's colour there is in each pixel
    page, d = base.astype(float), np.array(col) - base.astype(float)
    n = (d * d).sum(-1)
    return np.where(n > 0, ((im - page) * d).sum(-1) / np.maximum(n, 1), 0)
def pieces(m):              # joined by a side or a corner
    m, n = m.copy(), 0
    for y, x in zip(*np.nonzero(m)):
        if not m[y, x]: continue
        n += 1
        todo = [(y, x)]; m[y, x] = False
        while todo:
            a, b = todo.pop()
            for i in range(max(a - 1, 0), min(a + 2, m.shape[0])):
                for j in range(max(b - 1, 0), min(b + 2, m.shape[1])):
                    if m[i, j]: m[i, j] = False; todo.append((i, j))
    return n


if 'curves' in PARTS or 'styles' in PARTS:
    # the page without a curve: a graph far away
    base = sim('1 EXP 5' + D + ' BACK')
if 'curves' in PARTS:
    R = dict(zip(CURVES, pool.map(lambda k: sim(CURVES[k][0] + D), CURVES)))
    for n, (k, want) in CURVES.items():
        im = R[n]
        m = ink(im, base)[PLOT]
        # (a graph's own colour over the black axes and the letters: those pixels are left out of the counting of gaps by joining across them)
        dark = (base[PLOT].sum(-1) < 200)
        solid = (m > .3) | (dark & (np.abs(im[PLOT] - base[PLOT]).sum(-1) > 0))
        near = pieces(solid)
        check('curves: %s: %d in one piece each' % (n, want), near == want, near)
        check('curves: %s: its middle in full colour' % n, (m > .97).sum() >= 30, (m > .97).sum())
        check('curves: %s: soft edges' % n, n == '2' or ((m > .1) & (m < .9)).sum() > 60, ((m > .1) & (m < .9)).sum())
    for n in ('X squared', 'tan X', '1/X', 'X^3-3X'):
        check('curves: %s: up to the plot\'s top edge' % n, (ink(R[n], base)[27, 3:380] > .6).any())
    check('curves: 2: a level line is on whole rows, and even', len({tuple(r) for r in ink(R['2'], base)[55:66, 200:300].round(1).T}) == 1)

#---- styles ------------------------------------------------------------------------------------------------------
if 'styles' in PARTS:
    # Tools > Line Style (3rd row), Colour (4th) of the graph's own row
    tools = lambda row, down: ' EXE UP TOOLS ' + 'DOWN ' * row + 'OK ' + 'DOWN ' * down + 'OK BACK NEXTTAB OK'
    for name, k, lo, hi in (('Normal', 0, 2.65, 2.95), ('Thick', 1, 4.35, 4.75), ('Broken', 2, 1.3, 2.1), ('Thin', 3, 1.0, 1.35), ('Dot', 4, .6, 1.6)):
        m = ink(sim('XTT PLUS DOT 3' + tools(2, k)), base)[60:180, 200:238]
        cols = m.sum(0) * math.cos(math.pi / 4)
        check('styles: %s: %.2f pixels wide' % (name, cols.mean()), lo <= cols.mean() <= hi, cols.round(1)[:40])
        if k in (2, 4):
            m = ink(sim('2' + tools(2, k)), base)[40:80, 200:300].max(0) > .4
            runs = np.diff(np.nonzero(np.diff(m.astype(int)) == 1)[0])
            check('styles: %s: a gap after each piece, evenly' % name, len(runs) > 6 and runs.max() - runs.min() <= 1 and not m.all(), runs)
    # a light colour on the white page is drawn a little wider: Yellow against Black
    def wide(c):
        im = sim('XTT PLUS DOT 3' + tools(3, c))
        d = np.abs(im - base)[60:180, 200:238] * (base[60:180, 200:238].min(-1, keepdims=True) > 240)     # (on the white page)
        full = d.reshape(-1, 3)[d.reshape(-1, 3).sum(-1).argmax()]
        return (d @ full / (full @ full)).sum(0).mean() * math.cos(math.pi / 4)
    a, b = wide(0), wide(6)
    check('styles: Yellow wider than Black', a + .2 <= b <= a + .7, (a, b))


#---- themes ------------------------------------------------------------------------------------------------------
if 'themes' in PARTS:
    n = int(re.search(r'THEMES (\d+)', subprocess.run([SIM, '--palettes'], capture_output=True, text=True).stdout).group(1))
    J = [(t, k) for t in range(n) for k in ('XTT SQUARE MINUS 2', 'SIN XTT RPAR')]
    bases = dict(zip(range(n), pool.map(lambda t: sim('1 EXP 5' + D + ' BACK', SIM_THEME=t), range(n))))
    for (t, k), im in zip(J, pool.map(lambda j: sim(j[1] + D, SIM_THEME=j[0]), J)):
        b = bases[t]
        d = np.abs(im[PLOT] - b[PLOT]).sum(-1)
        px, bg = im[PLOT][d > 0], b[PLOT][d > 0]
        line = px[np.argmax(np.bincount(np.unique(px, axis=0, return_inverse=True)[1].ravel())[np.unique(px, axis=0, return_inverse=True)[1].ravel()])]
        v = line - bg
        k_ = np.clip(((px - bg) * v).sum(-1) / np.maximum((v * v).sum(-1), 1), 0, 1)
        off = np.abs(px - (bg + k_[:, None] * v)).max(-1)
        check('themes: %d, %s: every edge between the line\'s colour and what is behind it' % (t, k), len(px) > 300 and off.max() <= 12, (len(px), off.max(), line))

#---- casio -------------------------------------------------------------------------------------------------------
src = open('v200g3dtest.py').read(); G3 = {}
exec(src[src.index('TEMPLATE ='):src.index('#---- grid')], G3)
if 'casio' in PARTS:
    # a parabola, a circle, an ellipse, a hyperbola with its asymptotes
    CONICS = ['OK OK 1 EXE 2 EXE 3 EXE EXE 1', 'OK DOWN DOWN DOWN DOWN OK 1 EXE 1 EXE 2 EXE EXE 1', 'OK DOWN DOWN DOWN DOWN DOWN DOWN OK 3 EXE 2 EXE 0 EXE 0 EXE EXE 1',
              'OK DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK 2 EXE 1 EXE 0 EXE 0 EXE EXE 1']
    J = [('gt', CURVES[k][0] + D) for k in CURVES if k != 'a circle']
    J += [('os', G3['START'](n) + ' OK OK LEFT') for n in ('sphere', 'Z=X^2-Y^2', 'plane')]
    J += [('os', '8 ' + k) for k in CONICS]
    R = list(pool.map(lambda j: (sim(j[1], j[0], SIM_VANILLA=1), sim(j[1], j[0], SIM_LINES=1), sim(j[1], j[0], SIM_VANILLA=1, SIM_LINES=0), sim(j[1], j[0])), J))
    for (app, k), (off, casio, off2, smooth) in zip(J, R):
        at = (slice(27, 190), slice(3, 330))
        check('casio: %s: what the + off draws' % k[:50], (off[at] == casio[at]).all(), (off[at] != casio[at]).sum())
        check('casio: %s: the + off never smooth' % k[:50], (off == off2).all())
        check('casio: %s: Smooth is another picture' % k[:50], k[0] == '2' and k[1] == ' ' and 'XTT' not in k or (smooth[at] != casio[at]).any())

#---- setting -----------------------------------------------------------------------------------------------------
LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
if 'setting' in PARTS:
    texts = lambda keys, app='os', **e: re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', (lambda s: s[s.rfind('KEY '):])(sim(keys, app, True, SIM_TEXTLOG=1, **e)[1]), re.M)
    for w in ('smooth', 'thin', 'jagged', 'line', 'lines', 'graph lines', 'edges'):
        t = [x[2] for x in texts('HOME CATALOG ' + ' '.join('DOT' if c == ' ' else LETTER[c] for c in w.upper()))]
        found, n = any(x.startswith('Graph Lines') for x in t), 0
        while not found and n < 8:          # (a row further down)
            n += 1
            found = any(x[2].startswith('Graph Lines') for x in texts('HOME CATALOG ' + ' '.join('DOT' if c == ' ' else LETTER[c] for c in w.upper()) + ' DOWN' * n))
        check('setting: "%s" in HOME\'s search finds Graph Lines' % w, found, (t, n))
    APPS = {'Graph&Table': '5', 'Recursion': None, '3D Graph': '9', 'Conic Graphs': '8'}
    for a, k in APPS.items():
        if not k: continue
        t = [x[2] for x in texts(k + ' SETTINGS UP')]
        check('setting: %s > Settings: Graph Lines, Smooth' % a, 'Graph Lines' in t and 'Smooth' in t, t)
        t = [x[2] for x in texts(k + ' SETTINGS UP', SIM_VANILLA=1)]
        check('setting: %s with the + off: no such row' % a, 'Graph Lines' not in t, t)
    d = tempfile.mkdtemp()
    try:
        sim('5 SETTINGS UP OK DOWN OK BACK HOME', 'os', SIM_STORE=d)
        c = sim('5 SETTINGS UP', 'os', True, SIM_STORE=d, SIM_TEXTLOG=1)[1]
        c = c[c.rfind('KEY '):]
        check('setting: Casio is kept after the end', re.search(r'TEXT -?\d+ \d+ Casio', c) and 'Graph Lines' in c, c[-300:])
        e = sim('5 SIN XTT RPAR EXE NEXTTAB OK', 'os', SIM_STORE=d)
        s = sim('SIN XTT RPAR' + D, SIM_LINES=1)
        check('setting: ... and the graph is drawn so', (e[27:190, 3:330] == s[27:190, 3:330]).all(), (e[27:190, 3:330] != s[27:190, 3:330]).sum())
    finally: shutil.rmtree(d, ignore_errors=True)

#---- times -------------------------------------------------------------------------------------------------------
def ms(cfg, key, step, n, setup):       # from the key to the first and the last change of the frame under the status bar
    d = tempfile.mkdtemp()
    try:
        st = []
        for k in setup.split(): st += [k] if k.startswith('wait=') else [k, 'wait=700']
        st += ['shot=%s/s.png' % d, key]
        for i in range(n): st += ['shot=%s/%d.png' % (d, i), 'wait=%d' % step]
        p = emustore.cgemu(st, '../CGOS.g3a', [(os.path.expanduser('~/dev/cu-loader-flash3/build/mpm.bin'), 'mpm.bin'), (cfg, 'CG100P.CFG')], opts=['--raw', '--key-ms', '20'])
        if p.returncode: return (99999, 99999)
        f = [Image.open('%s/%s.png' % (d, i)).convert('RGB').crop((0, 24, 384, 216)).tobytes() for i in ['s'] + list(range(n))]
        ch = [i for i in range(n) if f[i + 1] != f[i]]
        return (20 + ch[0] * step, 20 + ch[-1] * step) if ch else (99998, 99998)
    finally: shutil.rmtree(d, ignore_errors=True)


if 'times' in PARTS:
    import emustore
    from onbcfg import seen_cfg
    CFG = seen_cfg(), seen_cfg(SI_LINES=1)
    J = [(n + ' drawn', 'OK', 10, 70, '5 ' + CURVES[n][0] + ' EXE NEXTTAB') for n in ('sin X', 'X squared', '1/X', 'tan X')]
    J += [('three graphs drawn', 'OK', 10, 70, '5 XTT SQUARE MINUS 2 XTT MINUS 3 EXE SIN XTT RPAR EXE 2 XTT PLUS 1 EXE NEXTTAB')]
    J += [('a circle drawn', 'OK', 40, 60, '5 ' + CURVES['a circle'][0] + ' EXE NEXTTAB')]
    J += [(n + ' moved', 'RIGHT', 10, 70, '5 ' + CURVES[n][0] + ' EXE NEXTTAB OK wait=1500') for n in ('sin X', 'tan X')]
    here = os.path.exists(emustore.CGEMU) if hasattr(emustore, 'CGEMU') else os.path.exists(os.path.expanduser('~/dev/cg100/v1giac/cgemu'))
    for j in J if not here else []: check('times: ' + j[0], False, 'the emulator is not here')
    if not here: J = []
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(lambda j: ms(CFG[j[1]], *j[0][1:]), [(j, c) for j in J for c in (0, 1)]))
    for i, j in enumerate(J):
        s, c = R[2 * i], R[2 * i + 1]
        # (10 ms: how finely it is looked at; a circle of 1 s: 40)
        check('times: %s: %d ms, with Casio %d' % (j[0], s[1], c[1]), s[1] <= c[1] + j[2] and s[1] < 5000, (s, c))

print('v200smoothtest: passed %d of %d' % (passed, total))
