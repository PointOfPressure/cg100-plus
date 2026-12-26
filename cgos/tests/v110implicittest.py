#!/usr/bin/env python3
"""V110IMPLICIT: Graph&Table draws any relation in x and y (x^2+y^2=9, xy=4, y^2=x^3-x, sin x=cos y,
x^2/4+y^2/9<=1), with CG100+'s extras on.

What it checks (each line one case; PASS/FAIL, then a score line for score.py):
  * the curves: 9 relations drawn, every dot in the row's colour checked against the true curve (sampled from
    its own formula in Python, 0.2 dot apart): none more than 2 dots from it (the pen's own width: no false
    bits, no line down a pole of tan x or 1/x) and no point of it more than 1.5 dots from a drawn dot (no missing
    piece: the node of y^2=x^2(x+1), the double line (x-y)^2=0, the lone point x^2+y^2=0);
  * inequalities: every other dot (Casio's pattern) shaded exactly where the relation holds, more than 2.5 dots
    from an edge; x^2/4+y^2/9<=1 alone, x^2+y^2<9 with y>x under Settings > Ineq Region Type: Intersection and
    Union;
  * typing: = (SHIFT ( ) and < > <= from CATALOG pick the row's type (Eq1 or y1<), TOOLS > Change Symbol on an
    Equation row (its list, and the region it shades);
  * Trace along the circle: starts at (0,3), stops at ROOT (3,0) exactly; dy/dx under Settings > Derivative;
  * Graph Solve on Equation rows: Root, Maximum, Minimum, y-Intercept, x-Cal, y-Cal, Intersection with a y= row
    and with another Equation row, the cubic's roots, values to 10 digits;
  * speed (SIM_COST): the draw key under fixed bounds (main's simulator: circle 7.45M, xy=4 5.12M, ellipse
    10.5M, sin x=cos y 6.71M, tan 7.54M);
  * + off (SIM_VANILLA=1) and screens the job doesn't touch: frame for frame as main's (tests/v110implicit_frames/,
    recorded with main's simulator);
  * themes: Dark and Full Screen draw and shade; SIM_THEMECHECK finds nothing;
  * found: HOME's search CIRCLE and INEQUALITY, its EXE, Help's Graph&Table page; the novice's keys from HOME.
    tests/v110implicittest.py [--update]     (--update records the frames with IMPLICIT_SIM=main's simulator)
"""
import os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('IMPLICIT_SIM', '../sim/build/sim')
FR = 'v110implicit_frames'
UPDATE = '--update' in sys.argv
passed = failed = 0
def check(name, ok, what=''):
    global passed, failed
    if ok: passed += 1
    else: failed += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok or not what else ': ' + str(what)))

def run(keys, env=None, vanilla=False, app='gt'):
    e = dict(os.environ, SIM_APP=app, SIM_TEXTLOG='1', SIM_RAD='1')
    for k in ('SIM_VANILLA', 'SIM_LOWER', 'SIM_SLOW', 'SIM_THEME', 'SIM_FULL', 'SIM_STORE', 'SIM_COST'):
        e.pop(k, None)      # run.sh sets SIM_VANILLA=1 and SIM_LOWER=0: this suite checks a fresh CG100+
    if vanilla: e['SIM_VANILLA'] = '1'
    if env: e.update(env)
    e = {k: v for k, v in e.items() if v is not None}       # None: left out (SIM_RAD: None is Degree)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
    return p.stdout, p.stderr.decode('latin-1').splitlines()
def image(ppm):
    h = ppm.split(b'\n', 3)
    w, ht = map(int, h[1].split())
    return np.frombuffer(h[3], dtype=np.uint8).reshape(ht, w, 3).astype(int)
def unesc(s): return re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
def segments(log):
    """the texts drawn after each key"""
    segs, cur = [], []
    for l in log:
        if l.startswith('KEY '): segs.append(cur); cur = []
        elif l.startswith('TEXT '):
            p = l.split(' ', 3)
            if len(p) > 3: cur.append(unesc(p[3]))
    segs.append(cur)
    return segs
def texts(log): return segments(log)[-1]
def num(t): return float(t.replace('\x87', '-'))
def readout(ts):
    """the last X= and Y= drawn"""
    x = [num(t[2:]) for t in ts if t.startswith('X=') and re.fullmatch(r'X=\x87?[0-9.]+(E\x87?[0-9]+)?', t)]
    y = [num(t[2:]) for t in ts if t.startswith('Y=') and re.fullmatch(r'Y=\x87?[0-9.]+(E\x87?[0-9]+)?', t)]
    return (x[-1] if x else None, y[-1] if y else None)
def near(a, b, tol=2e-9): return a is not None and abs(a - b) <= tol * max(1, abs(b))

# keys: x is XTT, y is ALPHA MINUS, = is SHIFT LPAR; < > <= from CATALOG > All > Symbol (sqrt ^ { } != < > <= >=)
X, Y, EQ = 'XTT', 'ALPHA MINUS', 'SHIFT LPAR'
SYM = 'CATALOG UP EXE UP EXE' + ' DOWN' * 5
LT, GT_, LE = SYM + ' EXE', SYM + ' DOWN EXE', SYM + ' DOWN DOWN EXE'
DRAW = ' NEXTTAB OK'
CIRC = X + ' SQUARE PLUS ' + Y + ' SQUARE ' + EQ + ' 9 EXE'

#--- 1. the curves against their own formulas ----------------------------------------------------------------
# the window: x -6.3..6.3 over columns 3..381, y -3.1..3.1 over rows 213..27 (30 dots a unit)
def to_px(X_, Y_):
    return 213 - (Y_ + 3.1) * 30, 3 + (X_ + 6.3) * 30
def mind(A, B):
    if not len(B): return np.full(len(A), 99.0)
    out = np.empty(len(A))
    for i in range(0, len(A), 1500):
        d = ((A[i:i + 1500, None, :] - B[None, :, :]) ** 2).sum(-1)
        out[i:i + 1500] = np.sqrt(d.min(1))
    return out
def truth(Xs, Ys):
    ok = np.isfinite(Xs) & np.isfinite(Ys)
    R, C = to_px(Xs[ok], Ys[ok])
    box = (C > 2) & (C < 382) & (R > 26) & (R < 192)
    return np.unique(np.round(np.stack([R[box], C[box]], 1) * 5).astype(int), axis=0) / 5.0
def colour_dots(im, rgb):
    d = np.argwhere((im[:, :, 0] == rgb[0]) & (im[:, :, 1] == rgb[1]) & (im[:, :, 2] == rgb[2]))
    return d[(d[:, 0] >= 27) & (d[:, 0] <= 190)].astype(float)
BLUE, RED = (0, 0, 248), (248, 0, 0)
def curve_check(name, im, key, rgb=BLUE):
    dots = colour_dots(im, rgb)
    df = mind(dots, key) if len(dots) else np.zeros(0)
    inner = key[(key[:, 0] > 28) & (key[:, 0] < 189) & (key[:, 1] > 4) & (key[:, 1] < 380)]
    dm = mind(inner, dots)
    pix = im[np.clip(np.round(inner[:, 0]).astype(int), 0, 215), np.clip(np.round(inner[:, 1]).astype(int), 0, 383)]
    covered = pix.sum(1) < 100          # a label or an axis drawn over it (black)
    miss = (dm > 1.5) & ~covered
    check('%s: no false dots' % name, len(dots) and (df > 2.05).sum() == 0,
          '%d of %d dots more than 2 from the curve (worst %.1f)' % ((df > 2.05).sum(), len(dots), df.max() if len(df) else 0))
    check('%s: no missing piece' % name, miss.sum() == 0,
          '%d of %d points of the curve with no dot near (worst %.1f)' % (miss.sum(), len(inner), dm[~covered].max()))
t = np.linspace(0, 2 * np.pi, 20000)
xs = np.linspace(-6.4, 6.4, 400001)
def both(x, y): return np.concatenate([x, x]), np.concatenate([y, -y])
def sincos():
    P = [(xs, s * (np.pi / 2 - xs) + 2 * np.pi * k) for k in range(-2, 3) for s in (1, -1)]
    return np.concatenate([p[0] for p in P]), np.concatenate([p[1] for p in P])
with np.errstate(all='ignore'):
    CURVES = [
        ('x^2+y^2=9', CIRC, (3 * np.cos(t), 3 * np.sin(t))),
        ('xy=4', X + ' ' + Y + ' ' + EQ + ' 4 EXE', (xs, 4 / xs)),
        ('y^2=x^3-x', Y + ' SQUARE ' + EQ + ' ' + X + ' POW 3 RIGHT MINUS ' + X + ' EXE', both(xs, np.sqrt(xs ** 3 - xs))),
        ('sin x=cos y', 'SIN ' + X + ' RPAR ' + EQ + ' COS ' + Y + ' RPAR EXE', sincos()),
        ('x^2/4+y^2/9=1', X + ' SQUARE FRAC 4 RIGHT PLUS ' + Y + ' SQUARE FRAC 9 RIGHT ' + EQ + ' 1 EXE', (2 * np.cos(t), 3 * np.sin(t))),
        ('(x-y)^2=0', 'LPAR ' + X + ' MINUS ' + Y + ' RPAR SQUARE ' + EQ + ' 0 EXE', (xs, xs)),
        ('y^2=x^2(x+1)', Y + ' SQUARE ' + EQ + ' ' + X + ' SQUARE LPAR ' + X + ' PLUS 1 RPAR EXE', both(xs, xs * np.sqrt(xs + 1))),
        ('y-tan x=0', Y + ' MINUS TAN ' + X + ' RPAR ' + EQ + ' 0 EXE', (xs, np.tan(xs))),
        ('y-1/x=0', Y + ' MINUS FRAC 1 DOWN ' + X + ' RIGHT ' + EQ + ' 0 EXE', (xs, 1 / xs)),
    ]
for name, keys, (Xs, Ys) in CURVES:
    ppm, log = run(keys + DRAW)
    curve_check(name, image(ppm), truth(Xs, Ys))
# Degree (a fresh CG100+'s angle): trig of x in degrees, boxes and points alike
ppm, log = run(Y + ' MINUS SIN 3 0 ' + X + ' RPAR ' + EQ + ' 0 EXE' + DRAW, env={'SIM_RAD': None})
curve_check('Degree: y-sin(30x)=0', image(ppm), truth(xs, np.sin(np.pi * xs / 6)))
ppm, log = run(Y + ' MINUS TAN 3 0 ' + X + ' RPAR ' + EQ + ' 0 EXE' + DRAW, env={'SIM_RAD': None})
with np.errstate(all='ignore'):
    curve_check('Degree: y-tan(30x)=0', image(ppm), truth(xs, np.tan(np.pi * xs / 6)))
ppm, log = run(X + ' SQUARE PLUS ' + Y + ' SQUARE ' + EQ + ' 0 EXE' + DRAW)
im = image(ppm)
check('x^2+y^2=0: its one point drawn', tuple(im[120, 192]) == BLUE and len(colour_dots(im, BLUE)) < 12, len(colour_dots(im, BLUE)))

#--- 2. inequalities: Casio's every other dot, where the relation holds -----------------------------------------
GRID, BG = (0, 252, 248), (248, 252, 248)
def region_check(name, im, holds, edges, colours=(BLUE, RED)):
    rr, cc = np.mgrid[28:190, 4:380]
    sel = (rr + cc) % 2 == 1        # (CRITGRAPHFIX: the dots of OS 02.20 itself, measured: they were the other half)
    rr, cc = rr[sel], cc[sel]
    Xp, Yp = -6.3 + (cc - 3) / 30.0, -3.1 + (213 - rr) / 30.0
    d = mind(np.stack([rr, cc], 1).astype(float), edges)
    far = d > 2.5
    pix = im[rr, cc]
    shaded = np.zeros(len(rr), bool)
    for c in colours: shaded |= (pix == c).all(1)
    ink = im.sum(2) < 100
    halo = np.zeros_like(ink)
    halo[1:, 1:] = ink[:-1, :-1]            # a number on an axis is drawn over the shading, with its white copy one dot right and down
    other = (pix.sum(1) < 100) | (pix == GRID).all(1) | (halo[rr, cc] & (pix.sum(1) > 700))
    want = holds(Xp, Yp)
    wrong_in = far & want & ~shaded & ~other
    wrong_out = far & ~want & shaded
    check('%s: shaded where it holds' % name, wrong_in.sum() == 0 and want[far].sum() > 50,
          '%d dots inside not shaded' % wrong_in.sum())
    check('%s: nothing shaded where it fails' % name, wrong_out.sum() == 0, '%d dots outside shaded' % wrong_out.sum())
ELL = X + ' SQUARE FRAC 4 RIGHT PLUS ' + Y + ' SQUARE FRAC 9 RIGHT '
ppm, log = run(ELL + LE + ' 1 EXE' + DRAW)
region_check('x^2/4+y^2/9<=1', image(ppm), lambda x, y: x * x / 4 + y * y / 9 <= 1, truth(2 * np.cos(t), 3 * np.sin(t)))
TWO = X + ' SQUARE PLUS ' + Y + ' SQUARE ' + LT + ' 9 EXE ' + Y + ' ' + GT_ + ' ' + X + ' EXE'
E2 = np.concatenate([truth(3 * np.cos(t), 3 * np.sin(t)), truth(xs, xs)])
ppm, log = run(TWO + ' SETTINGS 4 1 BACK' + DRAW)
region_check('x^2+y^2<9 and y>x, Intersection', image(ppm), lambda x, y: (x * x + y * y < 9) & (y > x), E2)
ppm, log = run(TWO + ' SETTINGS 4 2 BACK' + DRAW)
region_check('x^2+y^2<9 or y>x, Union', image(ppm), lambda x, y: (x * x + y * y < 9) | (y > x), E2)

#--- 3. typing picks the row's type; Change Symbol --------------------------------------------------------------
_, log = run(X + ' SQUARE PLUS ' + Y + ' SQUARE ' + LT + ' 9 EXE')
check('x^2+y^2<9 typed: an Equation row', 'Eq1' in texts(log), texts(log))
_, log = run(Y + ' ' + LT + ' ' + X + ' SQUARE EXE')
ts = texts(log)
check('y<x^2 typed: a y1< row', '\xe6\xf11' in ts and '<' in ts and 'Eq1' not in ts, ts)
ppm, log = run(Y + ' ' + LT + ' ' + X + ' SQUARE EXE' + DRAW)
region_check('y<x^2 (typed)', image(ppm), lambda x, y: y < x * x, truth(xs, xs * xs))
_, log = run(CIRC + ' UP TOOLS')
check('an Equation row\'s TOOLS: Change Symbol', 'Change Symbol' in texts(log), texts(log))
_, log = run(CIRC + ' UP TOOLS 2')
ts = texts(log)
check('Change Symbol lists = > < >= <=', all(s in ts for s in ('=', '>', '<', '\x12', '\x10')), ts)
ppm, log = run(CIRC + ' UP TOOLS 2 5 BACK' + DRAW)
region_check('x^2+y^2=9 changed to <=', image(ppm), lambda x, y: x * x + y * y <= 9, truth(3 * np.cos(t), 3 * np.sin(t)))

#--- 4. Trace along the curve -----------------------------------------------------------------------------------
_, log = run(CIRC + DRAW + ' TOOLS 3' + ' RIGHT' * 50, env={'SIM_SLOW': '1'})
segs = segments(log)
start = readout(segs[-51])
check('Trace starts at the top of the circle (0,3)', near(start[0], 0) and near(start[1], 3), start)
stop = [i for i, s in enumerate(segs) if 'ROOT' in s]
r = readout(segs[stop[0]]) if stop else (None, None)
check('Trace stops at ROOT (3,0) exactly', stop and near(r[0], 3, 1e-12) and near(r[1], 0, 1e-12), r)
pts = [readout(s) for s in segs[-50:]]
check('every step on the circle', all(p[0] is not None and abs(p[0] ** 2 + p[1] ** 2 - 9) < 1e-8 for p in pts),
      [p for p in pts if p[0] is None or abs(p[0] ** 2 + p[1] ** 2 - 9) >= 1e-8][:3])
# y^2=x^3-x from its start: the oval's top, x=-1/sqrt 3 to 10 digits (the slope's sign from a fine step)
_, log = run(Y + ' SQUARE ' + EQ + ' ' + X + ' POW 3 RIGHT MINUS ' + X + ' EXE' + DRAW + ' TOOLS 3' + ' RIGHT' * 10)
r = readout(texts(log))
check('Trace y^2=x^3-x: stops on MAX (-1/sqrt 3, sqrt(2/sqrt 27))', 'MAX' in texts(log) and near(r[0], -3 ** -0.5) and near(r[1], (2 / 27 ** 0.5) ** 0.5), (r, texts(log)[-4:]))
_, log = run(CIRC + ' SETTINGS 5 BACK' + DRAW + ' TOOLS 3 RIGHT RIGHT RIGHT')
ts = texts(log)
x, y = readout(ts)
dy = [num(s.split('=', 1)[1]) for s in ts if s.startswith('d\xe6\xf0/d\x90=')]
check('dy/dx shown on the circle: -x/y (as y= rows write it)', dy and x is not None and abs(dy[-1] + x / y) < 5e-4, (ts, x, y))

#--- 5. Graph Solve -----------------------------------------------------------------------------------------------
def gs(keys, n=1):
    _, log = run(keys + ' RIGHT' * (n - 1), env={'SIM_SLOW': '1'})
    return [readout(s) for s in segments(log)[-n:]], texts(log)
r2, r3 = 2 ** 0.5, 3 ** 0.5
for what, keys, n, want in (
        ('Root', CIRC + DRAW + ' TOOLS 2 1', 2, [(-3, 0), (3, 0)]),
        ('Maximum', CIRC + DRAW + ' TOOLS 2 2', 1, [(0, 3)]),
        ('Minimum', CIRC + DRAW + ' TOOLS 2 3', 1, [(0, -3)]),
        ('y-Intercept', CIRC + DRAW + ' TOOLS 2 6', 2, None),
        ('x-Cal Y=1', CIRC + DRAW + ' TOOLS 2 7 1 EXE', 2, [(-8 ** 0.5, 1), (8 ** 0.5, 1)]),
        ('y-Cal X=2', CIRC + DRAW + ' TOOLS 2 8 2 EXE', 2, None),
        ('Intersection with y=x', CIRC + ' ' + X + ' EXE' + DRAW + ' TOOLS 2 4', 2, [(-4.5 ** 0.5, -4.5 ** 0.5), (4.5 ** 0.5, 4.5 ** 0.5)]),
        ('y^2=x^3-x: Root', Y + ' SQUARE ' + EQ + ' ' + X + ' POW 3 RIGHT MINUS ' + X + ' EXE' + DRAW + ' TOOLS 2 1', 3, [(-1, 0), (0, 0), (1, 0)]),
        ('y^2=x^3-x: Maximum', Y + ' SQUARE ' + EQ + ' ' + X + ' POW 3 RIGHT MINUS ' + X + ' EXE' + DRAW + ' TOOLS 2 2', 1, [(-3 ** -0.5, (2 / 27 ** 0.5) ** 0.5)]),
        ('y^2=x^3-x: Minimum', Y + ' SQUARE ' + EQ + ' ' + X + ' POW 3 RIGHT MINUS ' + X + ' EXE' + DRAW + ' TOOLS 2 3', 1, [(-3 ** -0.5, -(2 / 27 ** 0.5) ** 0.5)]),
        ):
    got, ts = gs(keys, n)
    if what == 'y-Intercept': ok = sorted(p[1] for p in got if p[1] is not None) == [-3, 3] and all(p[0] == 0 for p in got)
    elif what == 'y-Cal X=2': ok = all(near(p[0], 2) for p in got) and sorted(round(p[1], 9) for p in got) == [round(-5 ** 0.5, 9), round(5 ** 0.5, 9)]
    else: ok = all(near(g[0], w[0]) and near(g[1], w[1]) for g, w in zip(got, want)) and len(got) == len(want)
    check('Graph Solve on x^2+y^2=9: ' + what if not what.startswith('y^2') else 'Graph Solve on ' + what, ok, (got, ts[-6:]))
# xy=2 and the circle: (a, b) with a^2+b^2=9, ab=2: a^2 = (9 +- sqrt(65))/2
a1, a2 = ((9 - 65 ** 0.5) / 2) ** 0.5, ((9 + 65 ** 0.5) / 2) ** 0.5
got, ts = gs(X + ' ' + Y + ' ' + EQ + ' 2 EXE ' + CIRC + DRAW + ' TOOLS 2 4', 4)
want = sorted([(-a2, -a1), (-a1, -a2), (a1, a2), (a2, a1)])
check('Graph Solve: two Equation rows meet (xy=2, the circle)', len(got) == 4 and all(near(g[0], w[0]) and near(g[1], w[1]) for g, w in zip(sorted(got), want)), got)

#--- 6. speed -----------------------------------------------------------------------------------------------------
def cost(keys):
    _, log = run(keys, env={'SIM_COST': '1'})
    c = [l.split() for l in log if l.startswith('COST ')][-1]
    return int(c[2]) + int(c[10])
for name, keys, bound in (('x^2+y^2=9', CIRC, 5000000), ('xy=4', CURVES[1][1], 3500000), ('ellipse', CURVES[4][1], 5000000),
                          ('sin x=cos y', CURVES[3][1], 7500000), ('y-tan x=0', CURVES[7][1], 10500000)):
    c = cost(keys + DRAW)
    check('speed: %s drawn in under %.1fM' % (name, bound / 1e6), c < bound, c)

#--- 7. + off and the screens the job doesn't touch: as main's ------------------------------------------------
FRAMES = [
    ('van-circle', CIRC + DRAW, True),
    ('van-circle-lt', X + ' SQUARE PLUS ' + Y + ' SQUARE ' + LT + ' 9 EXE' + DRAW, True),
    ('van-ygt', Y + ' ' + GT_ + ' ' + X + ' SQUARE EXE' + DRAW, True),
    ('van-tools', CIRC + ' UP TOOLS', True),
    ('plus-yrow-ineq', X + ' SQUARE EXE UP TOOLS 2 3 BACK' + DRAW, False),
    ('plus-trace-y', X + ' SQUARE MINUS 2 EXE' + DRAW + ' TOOLS 3 RIGHT RIGHT', False),
    ('plus-gsolve-isect', X + ' SQUARE MINUS 2 EXE ' + X + ' EXE' + DRAW + ' TOOLS 2 4', False),
    ('plus-gsolve-integral', X + ' SQUARE MINUS 2 EXE' + DRAW + ' TOOLS 2 5 0 EXE 1 EXE', False),
]
os.makedirs(FR, exist_ok=True)
for name, keys, van in FRAMES:
    ppm, _ = run(keys, vanilla=van)
    path = os.path.join(FR, name + '.png')
    im = Image.fromarray(image(ppm).astype(np.uint8))
    if UPDATE: im.save(path)
    ok = os.path.exists(path) and (np.array(Image.open(path).convert('RGB')).astype(int) == image(ppm)).all()
    check(('+ off: ' if van else 'untouched: ') + name + ' as main\'s', ok)

#--- 8. themes and Full Screen ----------------------------------------------------------------------------------
for th, full in (('Dark', False), ('Light', True), ('Dark', True)):
    with tempfile.TemporaryDirectory() as d:
        lg = os.path.join(d, 'theme.log')
        env = {'SIM_THEME': th, 'SIM_THEMECHECK': '1', 'SIM_THEMELOG': lg}
        if full: env['SIM_FULL'] = '1'
        ppm, log = run(TWO + ' SETTINGS 4 2 BACK' + DRAW, env=env)
        im = image(ppm)
        bad = open(lg).read() if os.path.exists(lg) else ''
        cols = len(np.unique(im.reshape(-1, 3), axis=0))
        check('%s%s: drawn and shaded, the theme check clean' % (th, ', Full Screen' if full else ''), not bad and cols >= 5, (bad[:300], cols))

#--- 9. found: HOME's search, its EXE, Help; the novice from HOME ----------------------------------------------
L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
         M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def word(w): return ' '.join(L[c] for c in w.upper())
for w in ('circle', 'inequality', 'ellipse'):
    _, log = run('CATALOG ' + word(w), app='os')
    check('search %s lists Circle, Inequality' % w.upper(), any(s.startswith('Circle, Inequality') for s in texts(log)), texts(log))
# V110MERGE: with v110search HOME's list for CIRCLE is Circle (Equation), circle(), circle3(), Circle, Inequality,
# Arc and Sector: the row is the fourth, no longer the last
_, log = run('CATALOG ' + word('circle') + ' DOWN DOWN DOWN EXE', app='os')
check('its EXE says where and how', 'Graph&Table, Function tab: type' in ' '.join(texts(log)), texts(log))
_, log = run('CATALOG ' + word('circle'), vanilla=True, app='os')
check('+ off search: no Circle, Inequality', not any(s.startswith('Circle, Inequality') for s in texts(log)), texts(log))
_, log = run('SHIFT TOOLS' + ' DOWN' * 5 + ' OK' + ' DOWN' * 10, env={'SIM_HELP': '1'}, app='calc')
check('Help: the relation line', any('Any relation in x and y' in s for s in texts(log)), texts(log))
ppm, log = run('5 ' + CIRC + DRAW, app='os')
curve_check('from HOME: x^2+y^2=9', image(ppm), truth(3 * np.cos(t), 3 * np.sin(t)))
ppm, log = run('5 ' + X + ' SQUARE PLUS ' + Y + ' SQUARE ' + LT + ' 9 EXE' + DRAW, app='os')
region_check('from HOME: x^2+y^2<9', image(ppm), lambda x, y: x * x + y * y < 9, truth(3 * np.cos(t), 3 * np.sin(t)))
_, log = run('5 ' + CIRC + DRAW + ' TOOLS 2 1', app='os')
check('from HOME: Graph Solve > Root on the circle: -3', near(readout(texts(log))[0], -3), texts(log)[-6:])

print('v110implicittest: passed %d of %d' % (passed, passed + failed))
