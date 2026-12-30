#!/usr/bin/env python3
"""critgraphfix: what a critic found wrong on the graphs on 25 Dec 2026, one group of checks for each finding (docs/reports/REPORT-critgraphfix.md).

  1 roots      x^3-2 and four more: Trace and Key Points write the root as an n-th root that has the root's value
  2 degree     circles are round in Degree: Conic Graphs, r=, Param, an ellipse
  3 strict     < and > have a broken edge, <= and >= a whole one, relations too; + off: Broken lines are OS 02.20's dot for dot
               (VAN: the md5 of this simulator's frame on the day the emulator's OS drew the same one, 0 dots different)
  4 words      a slider's sentence is true of the two curves on the screen, or there is none (v110slidertest has the 30 kinds)
  5 strip      1<x<3
  6 range      [-3, 1]
  7 circles    sliders on x^2+y^2=a and (x-a)^2+y^2=9: radius and middle measured
  8 region     a slider on y<ax+1: the shaded dots are the formula's, the label has its <
  10 none      (x^2+y^2-4)^2=0 is drawn, a relation without points says so, an equation without y has no table and says so
  11 labels    Trace's coordinates are on the screen, off the axes' numbers and off X= and Y=
  12 numbers   the axes' numbers are as black over a shaded region as without it
  13 cost      shading costs what it does now, not what it did
  14 small     README, 3D Graph's title and its cut number
  empty        the pop-up when nothing of any row is in the window
  thin         24 curves with branches that run together, thin loops and near misses, against a fine grid in Python
  rows         17 rows typed as a student would, in each of the five types: the same label and the same picture whatever the type was
    tests/critgraphfixtest.py [-v]"""
import hashlib, io, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('CRIT_SIM', '../sim/build/sim')
V = '-v' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(why)[:300]))

def run(keys, deg=False, van=False, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1')
    if not deg: e['SIM_RAD'] = '1'
    if van: e.update(SIM_VANILLA='1', SIM_LOWER='0')
    e.update(kw)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    h = p.stdout.split(b'\n', 3)
    if len(h) < 4: raise SystemExit('no picture: %s %s' % (keys, p.stderr[-300:]))
    w, ht = map(int, h[1].split())
    im = np.frombuffer(h[3], dtype=np.uint8).reshape(ht, w, 3).astype(int)[:216, :384]
    log, out = p.stderr.decode('latin-1').splitlines(), []
    at = max([i for i, l in enumerate(log) if l.startswith('KEY ')] + [0])
    for l in log[at:]:
        q = l.split(' ', 3)
        if q[0] == 'TEXT' and len(q) > 3: out.append((int(q[1]), int(q[2]), re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), q[3])))
    return im, out, log
def words(r): return [t for x, y, t in r[1]]
def runs(jobs):
    """[(keys, deg, van)] at once"""
    with ThreadPoolExecutor(8) as x: return list(x.map(lambda j: run(*j), jobs))

X, Y, EQ, G = 'XTT', 'ALPHA MINUS', 'SHIFT LPAR', ' EXE NEXTTAB EXE'
SYM = 'CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN'
LT, GT, LE = SYM + ' EXE', SYM + ' DOWN EXE', SYM + ' DOWN DOWN EXE'
A, B = 'ALPHA XTT', 'ALPHA FRAC'
SQ = 'SQUARE'
CIRC = '%s SQUARE PLUS %s SQUARE ' % (X, Y)
BLUE = (0, 0, 248)
def blue(im):
    """the row's colour, a smooth line's edges too"""
    return (im[..., 2] > 200) & (im[..., 0] < 150) & (im[..., 1] < 150)
def px(x, y, w=(-6.3, 6.3, -3.1, 3.1)): return 3 + (x - w[0]) / (w[1] - w[0]) * 378, 213 - (y - w[2]) / (w[3] - w[2]) * 186

#--- 1 -----------------------------------------------------------------------------------------
def value(t):
    """an exact text as a number: \xe5\xc32 is superscript 3, \x86 the root"""
    t = t.replace('\x87', '-')
    m = re.fullmatch(r'(-?)(\d*)(?:\xe5([\xc0-\xc9]))?(?:\x86(\d+))?(?:/(\d+))?', t)
    if m:
        s, k, n, r, d = m.groups()
        return (-1 if s else 1) * float(k or 1) * (float(r) ** (1 / (ord(n) - 0xc0 if n else 2)) if r else 1) / float(d or 1)
    m = re.fullmatch(r'(-?)\(?(\d+(?:/\d+)?)\)?\^\(1/(\d)\)(?:/(\d+))?', t)
    if m:
        a = m.group(2).split('/')
        return (-1 if m.group(1) else 1) * (float(a[0]) / float(a[1] if len(a) > 1 else 1)) ** (1 / int(m.group(3))) / float(m.group(4) or 1)
    return None
ROOTS = [('x^3-2', 'XTT POW 3 RIGHT MINUS 2', 2 ** (1 / 3)), ('x^3+2', 'XTT POW 3 RIGHT PLUS 2', -2 ** (1 / 3)),
         ('2x^3-3', '2 XTT POW 3 RIGHT MINUS 3', 1.5 ** (1 / 3)), ('x^4-2', 'XTT POW 4 RIGHT MINUS 2', -2 ** .25),
         ('x^5-7', 'XTT POW 5 RIGHT MINUS 7', 7 ** .2)]
got = runs([('5 ' + k + G + ' TOOLS 2 1',) for n, k, r in ROOTS] + [('5 ' + k + G + ' TOOLS 2 0',) for n, k, r in ROOTS])
for (n, k, r), a, b in zip(ROOTS, got, got[5:]):
    xs = [t[2:] for t in words(a) if t.startswith('X=')]
    ex = [value(t) for t in xs if not re.fullmatch(r'\x87?[\d.]+', t)]
    dec = [float(t.replace('\x87', '-')) for t in xs if re.fullmatch(r'\x87?[\d.]+', t)]
    check('1 %s: Graph Solve, exact' % n, ex and all(v is not None and abs(v - r) < 1e-9 for v in ex) and dec and abs(dec[-1] - r) < 1e-8, xs)
    check('1 %s: no comma in it' % n, not any(',' in t for t in xs), xs)
    lab = [t for t in words(b) if re.fullmatch(r'\(.*,0\)', t)]
    vals = [value(t[1:-3]) for t in lab]
    vals += [float(t[1:-3].replace('\x87', '-')) for t, v in zip(lab, vals) if v is None and re.fullmatch(r'\x87?[\d.]+', t[1:-3])]
    check('1 %s: Key Points' % n, any(v is not None and abs(v - r) < 1e-4 for v in vals), lab)

#--- 2 -----------------------------------------------------------------------------------------
def on_curve(im, pts, seen=(26, 188)):
    """how many of the curve's points that are in sight have a dot of it within 1.5 dots"""
    ys, xs = np.nonzero(blue(im) | ((im[..., 0] > 200) & (im[..., 1] < 150) & (im[..., 2] < 150)))
    n = ok = 0
    for x, y in pts:
        cx, cy = px(x, y)
        if not (5 < cx < 379 and seen[0] < cy < seen[1]): continue
        n += 1
        ok += len(xs) and ((xs - cx) ** 2 + (ys - cy) ** 2).min() < 2.5
    return ok, n
C36 = [(math.cos(k * math.pi / 18), math.sin(k * math.pi / 18)) for k in range(36)]
R2 = '5 UP EXE 1 2 DOWN 2' + G
PAR = '5 UP EXE 1 3 DOWN 3 COS XTT RPAR EXE 2 SIN XTT RPAR' + G
for deg in (True, False):
    u = 'Degree' if deg else 'Radian'
    for n, k, pts in (('r=2', R2, [(2 * c, 2 * s) for c, s in C36]), ('Param ellipse', PAR, [(3 * c, 2 * s) for c, s in C36]),
                      ('Conic Graphs circle', '8 EXE DOWN DOWN DOWN DOWN EXE 1 EXE 2 EXE 3 EXE EXE EXE', [(1 + 3 * c, 2 + 3 * s) for c, s in C36])):
        ok, m = on_curve(run(k, deg)[0], pts)
        check('2 %s whole in %s' % (n, u), ok == m and m > 12, (ok, m))

k = '5 UP EXE 1 3 DOWN 4 LPAR 4 XTT PLUS 1 RPAR SQUARE EXE EXP MINUS 4 XTT RIGHT' + G
a, b = run(k, True)[0], run(k)[0]
check('2 Param without trig in Degree: as in Radian', (a[24:190] == b[24:190]).all() and blue(a)[24:190].any())

#--- 3 -----------------------------------------------------------------------------------------
def cover(im, f, lo, hi):
    """how much of y=f(x) is drawn in the row's own blue"""
    b = (im == BLUE).all(2)
    n = ok = 0
    for x in np.arange(lo, hi, .02):
        cx, cy = px(x, f(x))
        cx, cy = int(round(cx)), int(round(cy))
        n += 1
        ok += b[cy - 1:cy + 2, cx - 1:cx + 2].sum() > 6
    return ok / n
typed = [('<', LT, True), ('>', GT, True), ('<=', LE, False)]
for van in (False, True):
    for n, k, br in typed:
        row = {'<': 6, '>': 5, '<=': 8}[n]
        c = cover(run('5 UP EXE 1 %d DOWN XTT%s' % (row, G), van=van, SIM_LINES='1')[0], lambda x: x, -2, 2.8)
        check('3 y%sx, + %s: %s edge' % (n, 'off' if van else 'on', 'broken' if br else 'whole'), (.25 < c < .75) if br else c > .95, c)
im = run('5 ' + CIRC + LT + ' 9' + G)[0]
b = (im == BLUE).all(2)
def solid(im, r):
    n = 0
    for k in range(360):
        cx, cy = px(r * math.cos(k * math.pi / 180), r * math.sin(k * math.pi / 180))
        if cy > 188: continue
        w = im[int(round(cy)) - 1:int(round(cy)) + 2, int(round(cx)) - 1:int(round(cx)) + 2]
        n += (w == BLUE).all(2).sum() >= 7 or (w.sum(2) < 420).sum() >= 6
    return n
c1, c2 = solid(run('5 ' + CIRC + LT + ' 9' + G, SIM_LINES='1')[0], 3), solid(run('5 ' + CIRC + LE + ' 9' + G, SIM_LINES='1')[0], 3)
check('3 x^2+y^2<9: broken, <=9: whole', c1 < .8 * c2, (c1, c2))
t = words(run('5 %s %s XTT EXE' % (Y, LT)))
check('3 typed y<x: a y1< row', '<' in t, t)
VAN = {
    '1 Broken': ('5 1 EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '68dc8479e841'),
    'x Broken': ('5 XTT EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '08a6cd14072a'),
    'x2 Broken': ('5 XTT SQUARE EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '9d549b858c29'),
    '2x Broken': ('5 2 XTT EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '9a7481d0ecdf'),
    '3x Broken': ('5 3 XTT EXE UP TOOLS 3 3 BACK NEXTTAB EXE', 'c4f74acb7060'),
    'x/2 Broken': ('5 XTT DIV 2 EXE UP TOOLS 3 3 BACK NEXTTAB EXE', 'a42a6a2452e6'),
    '5x Broken': ('5 5 XTT EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '155205a49eb8'),
    'x3 Broken': ('5 XTT POW 3 RIGHT EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '96418e32f63d'),
    'sin Broken': ('5 2 SIN XTT RPAR EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '6ca4b01edcd4'),
    '4x+1 Broken': ('5 4 XTT PLUS 1 EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '712133cdd896'),
    '1.5x Broken': ('5 1 DOT 5 XTT EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '37a87259c418'),
    'x-1 Broken': ('5 XTT MINUS 1 EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '813e08dbd7de'),
    'X=': ('5 UP EXE 1 4 DOWN XTT SQUARE EXE UP TOOLS 3 2 BACK NEXTTAB EXE', 'df5f08c68a70'),
    'r= Broken': ('5 UP EXE 1 2 DOWN 2 EXE UP TOOLS 3 3 BACK NEXTTAB EXE', '1f24a0816acd'),
    'r=': ('5 UP EXE 1 2 DOWN 2 EXE UP TOOLS 3 2 BACK NEXTTAB EXE', '1eab75957282'),
    'par Broken': ('5 UP EXE 1 3 DOWN 3 COS XTT RPAR EXE 2 SIN XTT RPAR EXE UP UP TOOLS 3 3 BACK NEXTTAB EXE', '04b2f38f3176'),
}
if '--van' in sys.argv:
    print({n: hashlib.md5(run(k, van=True)[0].astype(np.uint8).tobytes()).hexdigest()[:12] for n, (k, h) in VAN.items()}); sys.exit()
for (n, (k, h)), r in zip(VAN.items(), runs([(k, False, True) for k, h in VAN.values()])):
    check('3 + off: %s as OS 02.20' % n, hashlib.md5(r[0].astype(np.uint8).tobytes()).hexdigest()[:12] == h)

#--- 4 -----------------------------------------------------------------------------------------
M = G + ' TOOLS 4'
SAY = ('Translation', 'Stretch', 'Reflection')
def said(keys):
    t = words(run(keys))
    return [s for s in t if s.startswith(SAY)], t
s, t = said('5 LPAR XTT MINUS %s RPAR SQUARE%s 2 EXE RIGHT' % (A, M))
check('4 (x-a)^2, a 2 to 3: translation by (1,0)', s and '1' in t and '0' in t and '3' not in [q for q in t if not q.startswith('=')], t[-8:])
for n, k in (('(x-a)^2 a=0', '5 LPAR XTT MINUS %s RPAR SQUARE%s' % (A, M)), ('ax^2 as it opens', '5 %s XTT SQUARE%s' % (A, M)),
             ('ax^2 to 0', '5 %s XTT SQUARE%s LEFT' % (A, M)), ('ax^2 from 0 to -1', '5 %s XTT SQUARE%s LEFT LEFT' % (A, M)),
             ('a typed as it was', '5 %s XTT SQUARE%s 2 EXE 2 EXE' % (A, M))):
    s, t = said(k)
    check('4 %s: nothing said' % n, not s, s)
s, t = said('5 %s XTT SQUARE%s RIGHT RIGHT' % (A, M))
check('4 ax^2, a 2 to 3: scale factor 3/2', s and s[0].startswith('Stretch') and any(q.startswith('scale factor 3/2') for q in t), t[-6:])
s, t = said('5 %s XTT SQUARE%s LEFT LEFT LEFT LEFT RIGHT' % (A, M))
check('4 ax^2, a -3 to -2: a stretch, no reflection', s and not any(q.startswith('Reflection') for q in s), s)

#--- 5, 6 --------------------------------------------------------------------------------------
im, _, _ = run('5 1 %s XTT %s 3%s' % (LT, LT, G))
b = (im == BLUE).all(2)
inside, out = b[60:110, 36 + 3 + 189:3 + 189 + 86].mean(), b[30:185, 4:215].sum() + b[30:185, 290:379].sum()
check('5 1<x<3: a strip from 1 to 3', inside > .4 and out == 0, (inside, out))
im, _, _ = run('5 3 %s XTT %s 1%s' % (LT, LT, G + ' BACK'))
t = words(run('5 1 %s XTT %s 3%s' % (LT, GT, G)))
check('5 1<x>3: the usual error', 'Syntax ERROR' in t, t[-3:])
t = words(run('5 XTT SQUARE MINUS 4 XTT PLUS 1' + G + ' TOOLS 2 9 DOWN 0 EXE 3 EXE EXE'))
check('6 Range: [-3, 1]', 'Interval: [\x873, 1]' in t, [q for q in t if 'Interval' in q])

#--- 7 -----------------------------------------------------------------------------------------
for n, k, pts in (('x^2+y^2=a, a=4', '5 %s%s %s%s RIGHT RIGHT RIGHT' % (CIRC, EQ, A, M), [(2 * c, 2 * s) for c, s in C36]),
                  ('(x-a)^2+y^2=9, a=2', '5 LPAR XTT MINUS %s RPAR SQUARE PLUS %s SQUARE %s 9%s RIGHT RIGHT' % (A, Y, EQ, M), [(2 + 3 * c, 3 * s) for c, s in C36]),
                  ('x^2+y^2<a, a=4', '5 %s%s %s%s RIGHT RIGHT RIGHT' % (CIRC, LT, A, M), []),
                  ('r=a, a=2', '5 UP EXE 1 2 DOWN %s%s RIGHT RIGHT' % (A, M), [(2 * c, 2 * s) for c, s in C36])):
    im, t, _ = run(k)
    t = [q for x, y, q in t]
    check('7 %s: Modify opens' % n, 'MODIFY' in t, t[-4:])
    if pts:
        ok, m = on_curve(im, pts, (40, 172))
        check('7 %s: the circle there' % n, ok >= m - 1 and m > 10, (ok, m))

#--- 8 -----------------------------------------------------------------------------------------
im, t, _ = run('5 %s %s %s XTT PLUS 1%s RIGHT RIGHT RIGHT' % (Y, LT, A, M))
t = [q for x, y, q in t]
check('8 y<ax+1: its label', any(re.fullmatch(r'\xe6\xf11<a\x90\+1', q) for q in t), t[-12:])
b = (im == BLUE).all(2)
dark = im.sum(2) < 100          # (letters over the shading, with their white edge)
for i in range(2): dark = dark | np.roll(dark, 1, 0) | np.roll(dark, -1, 0) | np.roll(dark, 1, 1) | np.roll(dark, -1, 1)
bad = 0
for r in range(60, 160):
    for c in range(4, 380):
        x, y = (c - 192) / 30, (120 - r) / 30
        d = (y - 4 * x - 1) / 17 ** .5 * 30         # dots from the edge, above it
        if d > 3 and b[r, c] and not (abs(d) < 3): bad += 1
        if d < -3 and (r + c) % 2 and im[r, c].sum() > 700 and not dark[r, c] and c > 215: bad += 1
check('8 y<ax+1, a=4: a clean region', bad == 0, bad)
t2 = words(run('5 %s %s %s XTT PLUS 1%s RIGHT BACK TOOLS 2 1' % (Y, LT, A, M)))
check('8 the same label in Graph Solve', any(q.startswith('\xe6\xf11<') for q in t2), t2[-6:])

#--- 10 ----------------------------------------------------------------------------------------
im = run('5 LPAR %sMINUS 4 RPAR SQUARE %s 0%s' % (CIRC, EQ, G))[0]
ok, m = on_curve(im, [(2 * c, 2 * s) for c, s in C36])
check('10 (x^2+y^2-4)^2=0: its circle', ok == m, (ok, m))
t = words(run('5 XTT SQUARE %s 4%s NEXTTAB' % (EQ, G)))
check('10 the Table of an equation with no y', 'It has no y for a table' in t, t[-3:])       # (the others have one: eqtabletest.py)
t = words(run('5 %s%s 9 EXE XTT SQUARE%s NEXTTAB' % (CIRC, EQ, G)))
check('10 ... with a y= row: that row\'s', 'Invalid Graph Type' not in t and t, t[-3:])

#--- 11 ----------------------------------------------------------------------------------------
def width(t): return 6 * len(t)
CURVES = [('x^2-4x+1', 'XTT SQUARE MINUS 4 XTT PLUS 1', ['0', '1 DOT 9', '3 DOT 7', 'MINUS DOT 4', '2', '4']), ('x/6', 'XTT DIV 6', ['6', 'MINUS 6', '6 DOT 2', '1', 'MINUS 1']),
          ('x^2', 'XTT SQUARE', ['1 DOT 7', 'MINUS 1 DOT 7', '0', '1', 'MINUS 1']), ('x+1', 'XTT PLUS 1', ['MINUS 1 DOT 1', 'MINUS 1', '2', 'MINUS 4', '0']),
          ('-3', 'MINUS 3', ['0', '5', 'MINUS 6'])]
jobs = [(n, x, '5 %s%s TOOLS 3 %s EXE' % (k, G, x)) for n, k, at in CURVES for x in at]
nums = {}
for (n, x, k), r in zip(jobs, runs([(k,) for n, x, k in jobs])):
    lab = [q for q in r[1] if re.fullmatch(r'\([^()]*,[^()]*\)', q[2])]
    if n not in nums:       # where the axes' numbers are: from the graph itself
        k0 = dict((c[0], c[1]) for c in CURVES)[n]
        nums[n] = [q for q in run('5 ' + k0 + G)[1] if re.fullmatch(r'\x87?\d+(\.\d+)?', q[2])]
    if not lab: check('11 %s at %s' % (n, x), False, 'no label'); continue
    x0, y0, t = lab[-1]
    x1, y1 = x0 + width(t), y0 + 9
    where = (x0, y0, x1, y1)
    check('11 %s at %s: on the screen' % (n, x), x0 >= 0 and x1 <= 384 and y0 >= 23 and y1 <= 198, where)
    hit = [q for q in nums[n] if x0 < q[0] + width(q[2]) - 1 and x1 > q[0] + 1 and y0 < q[1] + 8 and y1 > q[1] + 1]
    check('11 %s at %s: off the axes\' numbers' % (n, x), not hit, (where, hit))

#--- 12, 13 ------------------------------------------------------------------------------------
def ink(im): return im.sum(2) < 60
for n, k in (('y<x^2', '5 %s %s XTT SQUARE' % (Y, LT)), ('x^2+y^2<9 and y>x', '5 %s%s 9 EXE %s %s XTT' % (CIRC, LT, Y, GT))):
    im = run(k + G)[0]
    bare = run('5 1 0 0 XTT PLUS 5 0 0' + G)[0]
    a, z = ink(im)[122:138], ink(bare)[122:138]
    a[:, 86:298] = z[:, 86:298] = False         # (the numbers from 4 out: the edges themselves cross the others, as Casio's do)
    check('12 %s: the numbers whole' % n, z.sum() > 60 and not (z & ~a).any(), (z & ~a).sum())
def cost(k):
    c = [l.split() for l in run(k, SIM_COST='1')[2] if l.startswith('COST ')][-1]
    return int(c[2]) + int(c[10])
for n, k, was, limit in (('x^2+y^2<9', '5 %s%s 9%s' % (CIRC, LT, G), 13.6, 9.0), ('and y>x', '5 %s%s 9 EXE %s %s XTT%s' % (CIRC, LT, Y, GT, G), 19.6, 12.5),
                         ('a pan of the two', '5 %s%s 9 EXE %s %s XTT%s RIGHT' % (CIRC, LT, Y, GT, G), 19.3, 12.5), ('y<x^2', '5 %s %s XTT SQUARE%s' % (Y, LT, G), 9.4, 4.0)):
    c = cost(k) / 1e6
    check('13 %s: under %.1fM (it was %.1fM)' % (n, limit, was), c < limit, c)

#--- 14 ----------------------------------------------------------------------------------------
check('14 README: 3D Graph is there', 'being built' not in open('../../README.md').read())
r3 = '9 EXE 2 ALPHA PLUS SQUARE MINUS ALPHA MINUS SQUARE EXE NEXTTAB EXE'
t = words(run(r3 + ' TOOLS 3'))
check('14 3D Trace: Z=x^2-y^2, both slanted', any('Z=\x90\xe5\xc2-y\xe5\xc2' in q for q in t), t[-8:])
low = [q for q in run(r3)[1] if re.fullmatch(r'\x87?\d', q[2]) and q[1] < 192 <= q[1] + 9]
check('14 3D: no number under the tab bar\'s edge', not low, low)

#--- the pop-up --------------------------------------------------------------------------------
C2S2 = '5 COS XTT RPAR SQUARE %s SIN XTT RPAR SQUARE' % EQ
WAVE = '5 COS XTT RPAR SQUARE %s SIN %s RPAR SQUARE' % (EQ, Y)
t = words(run(C2S2 + G, True))
check('empty cos^2x=sin^2x in Degree', all(q in t for q in ('Nothing here in Degree', 'from x=\x876.3 to 6.3.', 'Trig Window', 'Change to Radian')), t[-5:])
ASK = ('Nothing here in Degree', 'Nothing in this window', 'No points found')
def asked(t): return [q for q in t if q in ASK]
im, t, _ = run(C2S2 + G + ' 1', True)
check('empty ... Trig Window: 12 lines', not asked([q[2] for q in t]) and ((blue(im)[60] & ~blue(im)[60 - 0][np.r_[0, 0:383]]).sum() == 12), (blue(im)[60] & ~blue(im)[60][np.r_[0, 0:383]]).sum())
im, t, _ = run(C2S2 + G + ' 2', True)
check('empty ... Change to Radian: 8 lines', not asked([q[2] for q in t]) and (blue(im)[60] & ~blue(im)[60][np.r_[0, 0:383]]).sum() == 8)
for key in ('BACK', 'AC'):
    im, t, _ = run(C2S2 + G + ' ' + key, True)
    check('empty ... %s: the empty graph' % key, not asked([q[2] for q in t]) and (im[100, 12:20].sum(1) > 480).all() and not blue(im).any(), t[-3:])
t = words(run(C2S2 + G + ' BACK PREVTAB NEXTTAB EXE', True))
check('empty ... not again for the same graph', not asked(t), t[-3:])
t = words(run(C2S2 + G))
check('empty cos^2x=sin^2x in Radian: none', not asked(t), t[-3:])
t = words(run(WAVE + G + ' 1', True))
check('empty cos^2x=sin^2y: Trig Window has y to 270', '180' in t and '90' in t and '\x8790' in t, t[-14:])
for n, k, show in (('y=100', '1 0 0', True), ('y=sqrt(x-50)', 'SQRT XTT MINUS 5 0', True), ('x^2+100', 'XTT SQUARE PLUS 1 0 0', True), ('x=100', 'XTT %s 1 0 0' % EQ, True),
                   ('(x-50)^2+y^2=9', 'LPAR XTT MINUS 5 0 RPAR SQUARE PLUS %s SQUARE %s 9' % (Y, EQ), True), ('x^2+y^2=10000', CIRC + EQ + ' 1 0 0 0 0', True),
                   ('x^2+y^2=-1', CIRC + EQ + ' MINUS 1', False), ('x^2', 'XTT SQUARE', None), ('ln(ax), a=0', 'SHIFT EXP %s XTT RPAR' % A, None)):
    t = words(run('5 ' + k + G))
    check('empty %s: %s' % (n, 'Show the graph' if show else 'none' if show is None else 'No points found'),
          asked(t) == ([] if show is None else ['Nothing in this window' if show else 'No points found']), asked(t))
    if show:
        im, t, _ = run('5 ' + k + G + ' EXE')
        check('empty %s: there it is' % n, blue(im)[26:189].sum() > 60 and not asked([q[2] for q in t]), blue(im)[26:189].sum())
t = words(run('5 1 0 0' + G, van=True))
check('empty y=100, + off: Casio\'s empty graph', not asked(t), t[-3:])
c0, c1 = cost('5 XTT SQUARE' + G), cost('5 XTT SQUARE EXE XTT EXE NEXTTAB EXE')
check('empty a normal graph pays nothing much', c0 < 2.3e6, c0)

#--- thin --------------------------------------------------------------------------------------
def D(f): return lambda x, y: f(np.radians(x), np.radians(y))
TRIG = (-540, 540, -1.6, 1.6)
TRIGR = (-3 * math.pi, 3 * math.pi, -1.6, 1.6)
num = lambda s: ' '.join({'.': 'DOT', '-': 'MINUS'}.get(c, c) for c in s)
P = lambda a: 'LPAR ' + a + ' RPAR SQUARE'
cx2, sy2, sx2 = 'COS XTT RPAR SQUARE', 'SIN %s RPAR SQUARE' % Y, 'SIN XTT RPAR SQUARE'
C = np.cos
S = np.sin
STD = None
THIN = [
    ('cos^2x=sin^2y, Degree, Trig', cx2 + ' ' + EQ + ' ' + sy2, True, TRIG, D(lambda x, y: (C(x + y), C(x - y)))),
    ('cos^2x=sin^2y, Radian, Trig', cx2 + ' ' + EQ + ' ' + sy2, False, TRIGR, lambda x, y: C(x) ** 2 - S(y) ** 2),
    ('cos^2x=sin^2y, Radian', cx2 + ' ' + EQ + ' ' + sy2, False, STD, lambda x, y: C(x) ** 2 - S(y) ** 2),
    ('cos^2x+0.001=0, Trig', cx2 + ' PLUS ' + num('0.001') + ' ' + EQ + ' 0', True, TRIG, D(lambda x, y: C(x) ** 2 + .001)),
    ('cos^2x+0.001=0', cx2 + ' PLUS ' + num('0.001') + ' ' + EQ + ' 0', False, STD, lambda x, y: C(x) ** 2 + .001),
    ('cos^2x=0.001', cx2 + ' ' + EQ + ' ' + num('0.001'), False, STD, lambda x, y: C(x) ** 2 - .001),
    ('cos^2x=0.0005 y^2', cx2 + ' ' + EQ + ' ' + num('0.0005') + ' ' + Y + ' SQUARE', False, STD, lambda x, y: C(x) ** 2 - .0005 * y * y),
    ('sin^2x=sin^2y, Degree, Trig', sx2 + ' ' + EQ + ' ' + sy2, True, TRIG, D(lambda x, y: (S(x + y), S(x - y)))),
    ('(x^2+y^2-4)^2=0.01', P(CIRC + 'MINUS 4') + ' ' + EQ + ' ' + num('0.01'), False, STD, lambda x, y: (x * x + y * y - 4) ** 2 - .01),
    ('(x^2+y^2-4)^2+0.01=0', P(CIRC + 'MINUS 4') + ' PLUS ' + num('0.01') + ' ' + EQ + ' 0', False, STD, lambda x, y: (x * x + y * y - 4) ** 2 + .01),
    ('(y-x^2)^2=0.002', P(Y + ' MINUS XTT SQUARE') + ' ' + EQ + ' ' + num('0.002'), False, STD, lambda x, y: (y - x * x) ** 2 - .002),
    ('(y-x^2)^2+0.002=0', P(Y + ' MINUS XTT SQUARE') + ' PLUS ' + num('0.002') + ' ' + EQ + ' 0', False, STD, lambda x, y: (y - x * x) ** 2 + .002),
    ('(y-x)^2=0.001', P(Y + ' MINUS XTT') + ' ' + EQ + ' ' + num('0.001'), False, STD, lambda x, y: (y - x) ** 2 - .001),
    ('x^2+y^2=0.01', CIRC + EQ + ' ' + num('0.01'), False, STD, lambda x, y: x * x + y * y - .01),
    ('x^2+y^2=0.03', CIRC + EQ + ' ' + num('0.03'), False, STD, lambda x, y: x * x + y * y - .03),
    ('x^2+100y^2=9', 'XTT SQUARE PLUS 1 0 0 ' + Y + ' SQUARE ' + EQ + ' 9', False, STD, lambda x, y: x * x + 100 * y * y - 9),
    ('x^2+2000y^2=9', 'XTT SQUARE PLUS 2 0 0 0 ' + Y + ' SQUARE ' + EQ + ' 9', False, STD, lambda x, y: x * x + 2000 * y * y - 9),
    ('2000x^2+y^2=4', '2 0 0 0 XTT SQUARE PLUS ' + Y + ' SQUARE ' + EQ + ' 4', False, STD, lambda x, y: 2000 * x * x + y * y - 4),
    ('y^2=x^4+0.001', Y + ' SQUARE ' + EQ + ' XTT POW 4 RIGHT PLUS ' + num('0.001'), False, STD, lambda x, y: y * y - x ** 4 - .001),
    ('y^2=x^2(x+1)', Y + ' SQUARE ' + EQ + ' XTT SQUARE LPAR XTT PLUS 1 RPAR', False, STD, lambda x, y: y * y - x * x * (x + 1)),
    ('x^2y^2=0.0004', 'XTT SQUARE ' + Y + ' SQUARE ' + EQ + ' ' + num('0.0004'), False, STD, lambda x, y: x * x * y * y - .0004),
    ('y^2=0.001', Y + ' SQUARE ' + EQ + ' ' + num('0.001') + ' XTT SQUARE', False, STD, lambda x, y: y * y - .001 * x * x),
    ('y-tan x=0', Y + ' MINUS TAN XTT RPAR ' + EQ + ' 0', False, STD, None),
    ('y-1/x=0', Y + ' MINUS 1 DIV XTT ' + EQ + ' 0', False, STD, None),
]
def near(m, r):
    """m grown by r dots each way"""
    o = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1): o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o
jobs = [('5 ' + k + (' EXE NEXTTAB 2 2 EXE' if w in (TRIG, TRIGR) else G), deg) for n, k, deg, w, f in THIN]
for (n, k, deg, w, f), r in zip(THIN, runs(jobs)):
    im = r[0]
    w = w or (-6.3, 6.3, -3.1, 3.1)
    m = blue(im) & (im[..., 2] - im[..., 0] > 100)
    m[:28] = False; m[189:] = False
    if [q for q in r[1] if q[2] in ASK]: m[:] = False           # (the pop-up says it: nothing there)
    if f is None:
        g = {'y-tan x=0': np.tan, 'y-1/x=0': lambda x: 1 / x}[n]
        with np.errstate(all='ignore'):
            xs = np.linspace(-6.3, 6.3, 200001); a, b = px(xs, g(xs))
        true = np.zeros((216, 384), bool); q = (b > 24) & (b < 200)
        true[np.round(b[q]).astype(int), np.round(a[q]).astype(int)] = True
    else:
        # the sign at 12 places across each dot and 12 down it, of each factor where the two lines are closer than that
        N = 12
        u = (np.arange(384 * N) + .5) / N - .5
        v = (np.arange(216 * N) + .5) / N - .5
        xs, ys = w[0] + (u - 3) / 378 * (w[1] - w[0]), w[2] + (213 - v) / 186 * (w[3] - w[2])
        fs = f(xs[None, :], ys[:, None])
        ch = np.zeros((216 * N, 384 * N), bool)
        for s in fs if isinstance(fs, tuple) else (fs,):
            s = s * np.ones(ch.shape) < 0
            ch[:, 1:] |= s[:, 1:] != s[:, :-1]
            ch[1:] |= s[1:] != s[:-1]
        true = ch.reshape(216, N, 384, N).any((1, 3))
    see = np.zeros_like(true); see[30:187, 5:379] = True
    false = m & ~near(true, 2)
    miss = true & see & ~near(m, 2) & ~near(im.sum(2) < 100, 1)
    check('thin %s: no false dots' % n, false.sum() == 0, false.sum())
    check('thin %s: nothing missing' % n, miss.sum() <= (3 if true.sum() < 60 else true.sum() // 100), '%d of %d' % (miss.sum(), true.sum()))

#--- rows --------------------------------------------------------------------------------------
BX, T_, TH, R = 'ALPHA PLUS', 'ALPHA DIV', 'SHIFT 2', 'ALPHA 6'
YN, RN, XN = '\xe6\xf1', '\xe5\xb2', '\xe5\xb3'
TYPES = [('y=', '5 ', X), ('r=', '5 UP EXE 1 2 DOWN ', BX), ('Param', '5 UP EXE 1 3 DOWN ', BX), ('X=', '5 UP EXE 1 4 DOWN ', BX),
         ('Equation', '5 UP EXE 1' + ' DOWN' * 12 + ' EXE DOWN ', X)]
ROWS = [('x^2', '{x} SQUARE', YN, '='), ('2x+1', '2 {x} PLUS 1', YN, '='), ('y=2x+1', '{y} {eq} 2 {x} PLUS 1', YN, '='), ('x+1=y', '{x} PLUS 1 {eq} {y}', YN, '='),
        ('y^2', '{y} SQUARE', XN, '='), ('x=3', '{x} {eq} 3', XN, '='), ('x=y^2', '{x} {eq} {y} SQUARE', XN, '='), ('y<x', '{y} {lt} {x}', YN, '<'),
        ('2>x', '2 {gt} {x}', XN, '<'), ('x+1<=y', '{x} PLUS 1 {le} {y}', YN, '\x12'), ('x^2+y^2=9', '{x} SQUARE PLUS {y} SQUARE {eq} 9', 'Eq', ':'),
        ('x^2=4', '{x} SQUARE {eq} 4', 'Eq', ':'), ('1<x<3', '1 {lt} {x} {lt} 3', 'Eq', ':'), ('2theta', '2 {th}', RN, '='), ('r=3', '{r} {eq} 3', RN, '='),
        ('x^3-x', '{x} POW 3 RIGHT MINUS {x}', YN, '='), ('y=x^2', '{y} {eq} {x} SQUARE', YN, '='), ('y=3', '{y} {eq} 3', YN, '='),
        ('sin(x)', 'SIN {x} RPAR', YN, '='), ('y=1/x', '{y} {eq} 1 DIV {x}', YN, '='), ('x^2-4x+3', '{x} SQUARE MINUS 4 {x} PLUS 3', YN, '='),
        ('y>x^2', '{y} {gt} {x} SQUARE', YN, '>'), ('y<=2x', '{y} {le} 2 {x}', YN, '\x10'), ('3-x', '3 MINUS {x}', YN, '='), ('2x=y', '2 {x} {eq} {y}', YN, '='),
        ('x>1', '{x} {gt} 1', XN, '>'), ('x<=4', '{x} {le} 4', XN, '\x10'), ('x=2y', '{x} {eq} 2 {y}', XN, '='), ('2y+1', '2 {y} PLUS 1', XN, '='),
        ('x^2-y^2=1', '{x} SQUARE MINUS {y} SQUARE {eq} 1', 'Eq', ':'), ('xy=4', '{x} {y} {eq} 4', 'Eq', ':'), ('y^2=4x', '{y} SQUARE {eq} 4 {x}', 'Eq', ':'),
        ('x^2+4y^2=4', '{x} SQUARE PLUS 4 {y} SQUARE {eq} 4', 'Eq', ':'), ('x^2+y^2<9', '{x} SQUARE PLUS {y} SQUARE {lt} 9', 'Eq', ':'),
        ('(x-1)^2+(y-1)^2=1', 'LPAR {x} MINUS 1 RPAR SQUARE PLUS LPAR {y} MINUS 1 RPAR SQUARE {eq} 1', 'Eq', ':'),
        ('r=2cos(theta)', '{r} {eq} 2 COS {th} RPAR', RN, '='), ('1+cos(theta)', '1 PLUS COS {th} RPAR', RN, '='), ('r=theta', '{r} {eq} {th}', RN, '='),
        ('r=2theta', '{r} {eq} 2 {th}', RN, '='), ('(cos(t),sin(t))', 'LPAR COS {t} RPAR COMMA SIN {t} RPAR RPAR', XN + 't', '=')]
def keys(row, x): return row.format(x=x, y=Y, eq=EQ, lt=LT, gt=GT, le=LE, th=TH, r=R, t=T_)
for n, k, lab, sign in ROWS:
    rs = runs([(t + keys(k, x) + ' EXE',) for tn, t, x in TYPES] + [(t + keys(k, x) + G,) for tn, t, x in TYPES])
    for (tn, _, _), r in zip(TYPES, rs):
        t = words(r)
        check('rows %s in %s: %s1%s' % (n, tn, {YN: 'y', RN: 'r', XN: 'X'}.get(lab, lab), sign), lab + '1' in t and t[t.index(lab + '1') + 1] == sign, t[:6])
    for (tn, _, _), r in zip(TYPES[1:], rs[6:]):
        d = (r[0][24:190] != rs[5][0][24:190]).any(2).sum()
        check('rows %s in %s: the picture is the y= one\'s' % (n, tn), d == 0 and blue(r[0])[24:190].any(), d)
for tn, t, x in TYPES:
    r = run(t + keys('{x} SQUARE PLUS {y} SQUARE', x) + ' EXE')
    check('rows x^2+y^2 in %s: what is missing' % tn, 'Add = and the other side' in words(r), words(r)[-3:])
r = words(run('5 XTT SQUARE PLUS %s SQUARE EXE BACK %s 9 EXE' % (Y, EQ)))
check('rows ... and typed on from there: Eq1', 'Eq1' in r, r)
r = words(run('5 LPAR 2 COMMA 3 RPAR' + G))
check('rows (2,3): as before', 'Syntax ERROR' in r, r[-2:])
r = words(run('5 UP EXE 1 3 DOWN COS XTT RPAR EXE'))
check('rows a Param row stays one', XN + 't1' in r, r)
r = words(run('5 %s XTT EXE' % A))
check('rows y=ax: a stays a letter', YN + '1' in r, r)
r = words(run('5 UP EXE 1 2 DOWN %s SQUARE EXE CATALOG BACK' % BX))
im, t, _ = run('5 XTT EXE UP TOOLS 3 2 BACK %s SQUARE %s 4 EXE' % (Y, EQ))
check('rows a new type keeps the row\'s line', 'Eq1' in [q[2] for q in t], t)
k = '5 XTT EXE UP EXE AC XTT %s 3 EXE' % EQ
r = [words(run(k + z)) for z in ('', ' SHIFT BACK', ' SHIFT BACK SHIFT OK')]
check('rows Undo takes the type back too, Redo brings it again', XN + '1' in r[0] and YN + '1' in r[1] and XN + '1' not in r[1] and XN + '1' in r[2], r)
r = words(run('5 XTT SQUARE PLUS %s SQUARE EXE' % Y, van=True))
check('rows + off: as typed', 'Add = and the other side' not in r and YN + '1' in r, r[-4:])

print('critgraphfixtest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
