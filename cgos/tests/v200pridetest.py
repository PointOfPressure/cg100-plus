#!/usr/bin/env python3
"""V200PRIDE: the section LGBTQ+ of the Theme picker and the five flags' themes (Trans, Lesbian, Bi, Nonbinary, Pride, each light and dark).
1. the palettes: numbers 32 to 41, after every older one (a saved theme keeps its number); every text pair at 4.5, the lit row, the
   icons' hues and the graph colours at 3; the colour-blind-safe graph colours at 2.5, as every theme's;
2. the bars: one colour each, nothing blended, the text at 4.5 on it; the flag's own stripes, whole, in order and
   of the flag's colours alone, on two rows of the status bar's edge; the mark at the end is the only thing over the frame, on the
   bar alone, and gone with a screen's own things there. Nonbinary's two have no stripes on the edge: the
   screen itself is the flag, top to bottom yellow, white, purple, black: the status bar, the page, the lit row, the bar at the bottom;
3. the section: one row over Syrup; OK, EXE and RIGHT open it, its themes in order, each shown at once; OK keeps, BACK and LEFT come back
   to its row with the theme as it was; it has the check, and the picker opens inside, with a theme of it in use;
4. HOME's search: every theme by name, the section by PRIDE, LGBT, LGBTQ, RAINBOW; BI, TRANS, GAY push no tool off the top;
5. saved files: every older number and one's own theme stay; CG100+ 1.0.2's file (v102_femboy.cfg, written by 1.0.2) is still Femboy;
6. the power-off: CRT glows in each theme's colour;   7. nothing of it with the + off.
    tests/v200pridetest.py [-v]
Prints 'passed N of M'."""
import io, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import scratch
import v200animlib as A
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('CG_SIM') or HERE + '/../sim/build/sim'
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:300] if not ok else ''))
def run(keys, cfg=None, store=None, **env):
    """the frame, the texts of the last key's screen, the saved file"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    st = store or tempfile.mkdtemp()
    if cfg is not None: open(st + '/CG100P.CFG', 'wb').write(cfg)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_STORE=st, **env)
    p = subprocess.run([SIM] + (keys.split() or ['wait=1']), capture_output=True, timeout=120, env=e)
    last = re.split(r'(?:^|\n)KEY ', p.stderr.decode('latin-1'))[-1]
    im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.returncode == 0 else np.zeros((216, 384, 3), int)
    c = open(st + '/CG100P.CFG', 'rb').read() if os.path.exists(st + '/CG100P.CFG') else b''
    if not store: shutil.rmtree(st, True)
    return im, [l.split(' ', 3)[3] for l in last.split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4], c
def par(f, jobs):
    with ThreadPoolExecutor(12) as ex: return list(ex.map(f, jobs))
def rgb(c): return np.array([(c >> 11) << 3, (c >> 5 & 63) << 2, (c & 31) << 3])
def c8(h): return rgb((h >> 19 & 31) << 11 | (h >> 10 & 63) << 5 | h >> 3 & 31)
def lum(v):
    v = np.asarray(v, float) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    return .2126 * v[..., 0] + .7152 * v[..., 1] + .0722 * v[..., 2]
def cr(a, b):
    a, b = sorted((float(lum(a)), float(lum(b))))
    return (b + .05) / (a + .05)
def eq(im, c): return (im == c).all(axis=-1)

out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout
PAL, SI = [], int(re.search(r'SI_THEME (\d+)', out)[1])
for l in out.splitlines():
    if l.startswith('PAL '):
        f = l.split('|')
        PAL.append((f[1], {k: int(v, 16) for k, v in (x.split('=') for x in f[2].split())}))
NAME, P = [n for n, _ in PAL], dict(PAL)
FLAGS = {'Trans': (0x5BCEFA, 0xF5A9B8, 0xFFFFFF, 0xF5A9B8, 0x5BCEFA), 'Lesbian': (0xD52D00, 0xFF9A56, 0xFFFFFF, 0xD362A4, 0xA30262),
         'Bi': (0xD60270, 0xD60270, 0x9B4F96, 0x0038A8, 0x0038A8), 'Nonbinary': (0xFCF434, 0xFFFFFF, 0x9C59D1, 0x2C2C2C),
         'Pride': (0xE40303, 0xFF8C00, 0xFFED00, 0x008026, 0x24408E, 0x732982)}
NEW = [n + d for n in FLAGS for d in ('', ' Dark')]
FOUR = ['Femboy', 'Femboy Dark', 'Femboy (Gay)', 'Femboy (Gay) Dark']
SECTION = FOUR + NEW

#--- 1. the palettes
check('numbers 32 to 41, in order, after the older ones', NAME[32:42] == NEW, NAME[32:42])
check('the older ones keep their numbers', [NAME.index(n) for n in FOUR + ['Syrup', 'OLED']] == [12, 23, 29, 30, 31, 22])
CB = re.findall(r'/\* (.+?) *\*/ \{ (.+?) \}', open(HERE + '/../src/cb_cols.h').read())
CB = {n: [int(x, 16) for x in re.findall(r'0x([0-9A-F]{6})', v)] for n, v in CB}
for n in NEW:
    p = {k: rgb(v) for k, v in P[n].items() if k != 'ex'}
    pairs = [(k, 'bg') for k in ('ink', 'accent', 'muted', 'red', 'green', 'magenta', 'blue') if k in p] + [('sel_ink', 'sel'), ('bar_ink', 'bar')]
    bad = ['%s %.2f' % (a, cr(p[a], p[b])) for a, b in pairs if cr(p[a], p[b]) < (3 if a in ('green', 'magenta', 'red') else 4.45)]
    check(n + ': its text pairs', not bad, bad)
    bad = ['%s %.2f' % (k, cr(p[k], p['bg'])) for k in ('sel', 'ic1', 'ic2', 'red', 'green', 'magenta', 'cyan', 'yellow') if cr(p[k], p['bg']) < 2.95]
    check(n + ': the lit row, the icons and the graph colours on the page at 3', not bad, bad)
    check(n + ': five colour-blind-safe graph colours (tools/cbpalette.py\'s 2.5)', len(CB.get(n, ())) == 5 and min(cr(c8(c), p['bg']) for c in CB[n]) >= 2.5, CB.get(n))
    check(n + ': light or dark as its name says', (cr(p['bg'], [255] * 3) < 2) == ('Dark' not in n))

#--- 2. the bars, the mark
SCREENS = ['', 'OK 1 PLUS 2 EXE', 'TAN', '4 1 EXE 2 EXE NEXTTAB', 'SQRT OK', 'FRAC']
lightf = dict(zip(SCREENS, par(lambda k: run(k)[0], SCREENS)))
J = [(n, k) for n in NEW for k in SCREENS]
MARK, EDGE = {}, (21, 22)
for (n, k), (a, b) in zip(J, par(lambda j: (run(j[1], SIM_THEME=j[0])[0], run(j[1], SIM_THEME=j[0], SIM_FBPLAIN='1')[0]), J)):
    d = (a != b).any(axis=-1)
    ys, xs = np.nonzero(d)
    MARK[n, k] = (a, b, d)
    check('%s / %s: over the frame only the mark, on the bar\'s own black' % (n, k or 'HOME'),
          (lightf[k][d] == 0).all() and (not len(ys) or ys.max() < 22 and xs.min() >= 355), (len(ys), ys.max() if len(ys) else 0))
for n in NEW:
    a, b, d = MARK[n, 'OK 1 PLUS 2 EXE']
    check(n + ': its mark is there in Calculate', 25 <= d.sum() <= 130, int(d.sum()))
    ink = rgb(P[n]['bar_ink'])
    ys, xs = np.nonzero(d)
    check(n + ': the mark can be seen', d.any() and np.median([cr(a[y, x], b[y, x]) for y, x in zip(ys, xs)]) >= 3)
    top, L = a[1:20], lightf['OK 1 PLUS 2 EXE']
    black = top[(L[1:20] == 0).all(axis=-1) & ~d[1:20]]
    cols = np.unique(black, axis=0)
    check(n + ': the bar is one colour, the palette\'s', len(cols) == 1 and (cols[0] == rgb(P[n]['bar'])).all(), cols[:6])
    check(n + ': text on the bar at 4.5', min(cr(c, ink) for c in cols) >= 4.45)
    F = [c8(c) for c in FLAGS[n.replace(' Dark', '')]]
    if n.startswith('Nonbinary'): continue
    for k in SCREENS:
        im = MARK[n, k][0]
        want = np.array([F[min(x * len(F) // 384, len(F) - 1)] for x in range(384)])
        bad = [(y, int(x)) for y in EDGE for x in np.nonzero((im[y] != want).any(axis=-1))[0] if min(x * len(F) % 384, 384 - x * len(F) % 384) >= len(F)]
        check('%s / %s: the flag whole on the status bar\'s edge' % (n, k or 'HOME'), not bad, bad[:8])
        check('%s / %s: ... and only there' % (n, k or 'HOME'), (im[EDGE[0] - 1] == rgb(P[n]['bar'])).all(axis=-1).mean() > .6, im[EDGE[0] - 1, ::16][:4])      # (the bar's own signs are on that row too)
check('ten looks: no two alike, bar and page', len({tuple(MARK[n, ''][0][3, ::40].ravel()) + tuple(MARK[n, ''][0][200, 380]) for n in NEW}) == 10)
for n in ('Nonbinary', 'Nonbinary Dark'):       # (the flag stack)
    for k in SCREENS:
        im = MARK[n, k][0]
        check('%s / %s: no stripes on the edge' % (n, k or 'HOME'), (im[22, :300] == rgb(P[n]['bar'])).all(axis=-1).mean() > .9, im[22, ::40])
    im = MARK[n, '4 1 EXE 2 EXE NEXTTAB'][0]      # Statistics, its second tab: a tab bar at the bottom, a lit cell
    first = {}
    for c, name in ((rgb(P[n]['bar']), 'yellow'), (rgb(P[n]['bg']), 'the page'), (rgb(P[n]['sel']), 'purple')):
        hit = np.nonzero(eq(im, c).sum(axis=1) >= 40)[0]
        first[name] = int(hit[0]) if len(hit) else -1
    low = im[204:].reshape(-1, 3)
    v, c = np.unique(low, axis=0, return_counts=True)
    dark = v[c.argmax()]
    check(n + ': yellow, the page and purple are there, from the top down', 0 <= first['yellow'] < first['the page'], first)
    check(n + ': the bar at the bottom is the flag\'s black, not the yellow; white on it at 4.5', cr(dark, [255] * 3) >= 4.5 and dark.max() < 0x50, dark)

#--- 3. the section
T = 'TAN DOWN DOWN DOWN DOWN OK DOWN OK '
im, t, _ = run(T + 'UP UP')
check('the list ends LGBTQ+, Syrup', t[-2:] == ['LGBTQ+', 'Syrup'], t)
seen = set()
for x in par(lambda k: run(T + 'DOWN ' * k)[1], range(0, 34, 2)): seen |= set(x)
check('none of the section in the first list', not seen & set(SECTION) and 'LGBTQ+' in seen, seen & set(SECTION))
IN = T + 'UP UP UP '
row = run(IN)
check('its row lit: the theme in use stays', eq(row[0], [248, 252, 248]).sum() > 20000)
for k in ('OK', 'EXE', 'RIGHT'):
    im, t, _ = run(IN + k)
    check(k + ' opens it: its title, the first seven', t == ['LGBTQ+'] + SECTION[:7], t)
def bg(im): v, c = np.unique(im[24:].reshape(-1, 3), axis=0, return_counts=True); return v[c.argmax()]
for i, (n, (im, t, _)) in enumerate(zip(SECTION, par(lambda i: run(IN + 'OK ' + 'DOWN ' * i), range(len(SECTION))))):
    check('DOWN x%d in it shows %s at once' % (i, n), n in t and (bg(im) == rgb(P[n]['bg'])).all(), t)
for n, (im, t, c) in zip(NEW, par(lambda n: run(IN + 'OK ' + 'DOWN ' * SECTION.index(n) + 'OK'), NEW)):
    check('OK keeps %s: saved as %d, on Display Settings\' row' % (n, NAME.index(n)), c[12 + SI:13 + SI] == bytes([NAME.index(n)]) and n in t, t)
    im2, t2, _ = run(T, cfg=c)
    check('... after a restart the picker opens inside, on it', t2[:1] == ['LGBTQ+'] and n in t2 and (bg(im2) == rgb(P[n]['bg'])).all(), t2)
back = row[0]
for k in ('BACK', 'LEFT'):
    im, t, c = run(IN + 'OK DOWN DOWN ' + k)
    check(k + ' comes back to its row, the theme as it was', (im == back).all() and 'Theme' in t)
    check('... and nothing is saved', not c or c[12 + SI] == 0)
check('BACK twice: Display Settings', run(IN + 'OK DOWN BACK BACK')[1] == run('TAN DOWN DOWN DOWN DOWN OK DOWN')[1])
check('HOME from the section: HOME in the theme there was', (run(IN + 'OK DOWN HOME DOWN')[0][30:] == run('TAN HOME DOWN')[0][30:]).all())
check('UP from the first goes round to Pride Dark', (bg(run(IN + 'OK UP')[0]) == rgb(P['Pride Dark']['bg'])).all())
def tick(im, y): return eq(im[y + 9:y + 16, 9:19], im[y + 9:y + 16, 9:19].reshape(-1, 3)[0]).all()
im, t, _ = run(T + 'BACK', SIM_THEME='Bi')
y = 48 + 24 * (t.index('LGBTQ+') - 1)
check('with Bi in use its row has the check', 'LGBTQ+' in t and not tick(im, y), t)
im, t, _ = run(IN)
check('... with Light in use it has none', tick(im, 48 + 24 * (t.index('LGBTQ+') - 1)), t)
im, t, _ = run(T + 'BACK DOWN', SIM_THEME='Bi')
check('... and from there DOWN goes to Syrup', (bg(im) == rgb(P['Syrup']['bg'])).all())
im, t, _ = run(IN + 'TOOLS')
check('TOOLS on its row: Theme Files alone', 'Theme Files' in t and 'Copy and Edit' not in t, t)

#--- 4. search
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def find(w, k=''):
    im, t, c = run('CATALOG ' + ' '.join(LET[c] for c in w if c not in '()') + ' ' + k)
    return im, [x.split('  ')[0] for x in t if not x.startswith('Search: ')], c
def is_open(n, im, t): n = 'Femboy' if n == 'Pride' else n; return t[:1] == ['LGBTQ+'] and n in t and (bg(im) == rgb(P[n]['bg'])).all()     # (PRIDE is the section's name first)
for n, (im, t, _), (im2, t2, _) in zip(SECTION, par(lambda n: find(n.lower()), SECTION), par(lambda n: find(n.lower() + ' theme', 'EXE'), SECTION)):
    check('search: %s lists it' % n.upper(), n in t, t)
    check('search: %s THEME, EXE: the section, shown' % n.upper(), is_open(n, im2, t2), t2)
for w in ('lgbtq', 'lgbt', 'pride', 'rainbow', 'pride theme', 'rainbow theme'):
    t = find(w)[1]
    check('search: %s: the section first' % w.upper(), t[:1] == ['LGBTQ+'], t)
    t = find(w, 'EXE')[1]
    check('... EXE opens it', t[:1] == ['LGBTQ+'] and 'Femboy' in t, t)
for w, whole in (('binomial', 'Binomial'), ('transform', 'ransform'), ('triangle', 'riangle'), ('gaussian', '')):
    t = find(w)[1]
    check('search: %s: no theme over the maths' % w.upper(), not set(t) & set(SECTION) and any(whole in x for x in t), t)
for w in ('bi', 'trans'):
    t = find(w)[1]
    i = [k for k, x in enumerate(t) if x in SECTION]
    check('search: %s: its theme last, the tools over it' % w.upper(), i == [4] and t[4].lower() == w, t)

#--- 5. saved files
V = open(HERE + '/v102_femboy.cfg', 'rb').read()
im = run('', cfg=V)[0]
check('1.0.2\'s own file: Femboy', (bg(im) == rgb(P['Femboy']['bg'])).all(), bg(im))
check('... the picker opens in the section, on it', run(T, cfg=V)[1][:2] == ['LGBTQ+', 'Femboy'])
def keep(n):
    im, t, _ = run(T, SIM_THEME=n)
    return n, (bg(im) == rgb(P[n]['bg'])).all() and n in t and t[0] == ('LGBTQ+' if n in SECTION else 'Theme')
for n, ok in par(keep, NAME): check('in use, the picker opens on it in its list: ' + n, ok)

#--- 6. the power-off (V210OFF: the style Theme, whose sun was the flag, is gone): CRT's glow is the theme's own colour
A.SIM = SIM
def off(n):
    """the colour of the picture as it closes and of the line's glow, each against the lit row's: 1 the same mix of red, green and blue"""
    like = []
    sel = rgb(P[n]['sel']).astype(float)
    if np.ptp(sel) <= 40: sel = rgb(P[n]['ic1']).astype(float)        # (Nonbinary's lit row is grey: its icons' violet)
    fs = [b for w, b in A.frames('OK 1 SHIFT AC', n, 3)[0] if w.startswith('off-')]
    for b in (fs[14], fs[17]):
        im = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(float).reshape(-1, 3)
        c = im[(im.max(1) > 40) & (im.min(1) < 200)].sum(0)
        like.append(round(float(c @ sel / np.linalg.norm(c) / np.linalg.norm(sel)), 3))
    return n, like
for n, like in par(off, NEW): check('power-off: %s: it closes in the theme\'s colour' % n, min(like) > .97, like)

#--- 7. the + off
for w in ('TAN DOWN DOWN DOWN DOWN OK', 'TAN DOWN DOWN DOWN DOWN OK DOWN OK', 'CATALOG'):
    t = run(w, SIM_VANILLA='1')[1]
    check('+ off: nothing of it: ' + w, not (set(t) & set(SECTION + ['LGBTQ+', 'Theme'])), t)
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
