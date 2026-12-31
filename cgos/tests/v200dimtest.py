#!/usr/bin/env python3
"""V200DIM: popups' shadows in themes; Display Settings > Behind Menus (docs/reports/REPORT-v200dim.md).

1. frame   every kind of popup in every theme: an outline of one colour, 2 px on all four sides, the same round corner four times; past
           it on the right and below a shadow, 2 px, no lighter than what is behind
2. behind  Darken: each colour behind has one darker colour, no pattern; the status bar stays; Casio: its dots, the rest as it was;
           Darken More darker than Darken; moving in a list changes nothing behind it; closing brings each pixel back; a popup over a
           popup: the screen twice, the first popup once
3. casio   Light as it comes and the + off: Casio's black dots, whatever the setting says
4. fade    Menu Animations Fade: behind the popup each pixel goes one way, from the screen to the dimmed one
5. bar     V220TOPBAR (topbar.h): Top Bar's tints: under the bar the page, elsewhere the same screen; the signs read; a pop-up leaves nothing
6. hide    Hide on Scroll: gone while a page or a graph moves, back at any other key, never where nothing scrolls; no slide
7. setting its row, kept after the end, an older settings file is read; HOME's search
    python3 tests/v200dimtest.py [-v] [part ...]
Prints 'passed N of M'."""
import scratch
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import io, os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from onbcfg import settings
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['frame', 'behind', 'casio', 'fade', 'bar', 'hide', 'setting']
SIM = os.path.abspath(os.environ.get('SIM', '../sim/build/sim'))
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8)))
passed = total = 0
AUTO, CASIO, DARKEN, MORE = range(4)


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


def sim(keys, theme=None, style=AUTO, err=False, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update({'SIM_APP': 'os', 'SIM_RAD': '1', 'SIM_HOMEQ': '0', 'SIM_PANEL': '1', 'SIM_BEHIND': str(style)}, **{k: str(v) for k, v in env.items()})
    if theme and theme != 'Light': e['SIM_THEME'] = theme
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=600)
    im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int)
    im = im[4:220, 6:390] if im.shape[0] == 224 else im         # (the OS's frame on the panel)
    return (im, p.stderr.decode('latin-1')) if err else im


def par(f, xs): return list(pool.map(f, xs))


THEMES = [l.split('|')[1] for l in subprocess.run([SIM, '--palettes'], capture_output=True, text=True).stdout.split('\n') if l.startswith('PAL ')]
THEMES = [t for t in dict.fromkeys(THEMES) if t != 'Light']
lum = lambda c: float(np.asarray(c) @ [.2126, .7152, .0722])
BASE = '1 1 1 PLUS 2 EXE SQRT 8 EXE'
# (what is behind has no blinking cursor in the rows compared: a lit row or an answer)
SET = 'TAN DOWN DOWN DOWN DOWN OK UP UP UP UP UP UP'  # (Display Settings, on Behind Menus)
POP = {'a list': BASE + ' TOOLS', 'the catalog': BASE + ' CATALOG', 'settings': BASE + ' SETTINGS', 'a choice': SET + ' DOWN DOWN DOWN OK', 'a question': 'TOOLS',
       'an error': '1 1 DIV 0 EXE', 'over a tab bar': '5 XTT SQUARE EXE TOOLS', 'a constant': 'SQRT DOWN OK OK DOWN OK', 'database search': 'SQRT OK OK TOOLS 2'}


def panel(im):
    """the panel's box in Light's own picture (Casio's dots): from its first to its last long black row, and x and width: 331 at x 27 (SIM_PANEL's 384), or the large panel's 374 at x 5 (V210BIGSEARCH)"""
    k = (im == 0).all(2)
    run = lambda r: max(map(len, ''.join('#' if v else ' ' for v in r).split()), default=0)
    r = {y: run(k[y]) for y in range(24, im.shape[0])}
    for least, most, x, w in ((345, 378, 5, 374), (300, 340, 27, 331)):
        ys = [y for y in r if least <= r[y] < most]
        if len(ys) > 1: return ys[0], ys[-1], x, w


def shape(im, y0, y1, x0, w):
    """what is wrong with the outline and the shadow of the panel there; their colours"""
    h = y1 - y0 + 1
    P = im[y0:y1 + 1, x0:x0 + w]
    o = P[h // 2, 0]
    m = (np.abs(P - o).max(2) <= 8)
    H, W = h - 2, w - 2                 # the outline's own box
    bad = []
    if not (m[8:H - 8, :2].all() and m[8:H - 8, W - 2:W].all()): bad.append('sides')
    if not (m[:2, 8:W - 8].all() and m[H - 2:H, 8:W - 8].all()): bad.append('top or bottom')
    if m[8:H - 8, 2].mean() > .2 or m[8:H - 8, W - 3].mean() > .2 or m[2, 8:W - 8].mean() > .2 or m[H - 3, 8:W - 8].mean() > .2: bad.append('more than 2 px')
    c = [m[:7, :9], m[:7, W - 9:W][:, ::-1], m[H - 7:H, :9][::-1], m[H - 7:H, W - 9:W][::-1, ::-1]]
    s = np.concatenate([P[9:h - 9, w - 2:].reshape(-1, 3), P[h - 2:, 9:w - 9].reshape(-1, 3)])
    IN = [6, 4, 3, 2, 1, 1, 0]          # (Casio's corner)
    same = np.abs(s[0] - o).max() <= 8  # (a light theme: text behind can touch the outline, and the shadow is its colour: only that it is there)
    for i, q in enumerate(c):
        if not all(r[x] for r, x in zip(q, IN)) or not same and [int(np.argmax(r)) for r in q] != IN: bad.append('corner %d' % i)
    if np.abs(s - s[0]).max() > 0: bad.append('shadow not one colour')
    return bad, tuple(o.tolist()), tuple(s[0].tolist())


if 'frame' in PARTS:
    L = dict(zip(POP, par(lambda k: panel(sim(POP[k], style=CASIO)), POP)))
    L['database search'] = (53, 184, 27, 331)    # (a lit row behind its last rows)
    J = [(t, n, AUTO) for t in THEMES for n in POP] + [('Light', n, s) for n in POP for s in (DARKEN, MORE)]
    for (t, n, s), im in zip(J, par(lambda j: sim(POP[j[1]], j[0], j[2]), J)):
        y0, y1, x0, w = L[n]
        bad, o, s = shape(im, y0, y1, x0, w)
        dark = lum(im[y0 + 4, x0 + 20]) < lum(o)
        if n == 'a constant' and t == 'Light': bad = [b for b in bad if b not in ('sides', 'corner 3')]      # (Casio's own has a pixel less there)
        check('frame: %s: %s: one even outline, a shadow past it' % (t, n), not bad and (s == (0, 0, 0) if dark else s == o), (bad, o, s))
    # Prob Sim's own panel (dice), over a screen that is not dimmed
    K = 'SIN DOWN OK DOWN OK DOWN DOWN EXE DOWN OK DOWN DOWN DOWN DOWN EXE DOWN DOWN 1 0 EXE NEXTTAB PAUSE=1400'
    for t, im in zip(THEMES, par(lambda t: sim(K, t), THEMES)):
        bad, o, s = shape(im, 25, 192, 113, 159)
        check('frame: %s: the dice panel' % t, not bad, (bad, o, s))

def outside(y0, y1, x0=27, w=331):                    # not the panel, not the status bar
    m = np.ones((216, 384), bool)
    m[:24] = False
    m[max(y0 - 1, 0):y1 + 2, x0 - 1:x0 + w + 2] = False
    return m
def one_to_one(a, b):                   # {colour of a: its colour in b}, or None if one has two
    d = {}
    for p, q in set(zip(map(tuple, a.tolist()), map(tuple, b.tolist()))):
        if d.setdefault(p, q) != q: return None
    return d
DOT = np.zeros((216, 384), bool)
for y in range(216): DOT[y, y & 1::2] = True

BG = {'Display Settings': (SET, SET + ' OK'), 'Database': ('SQRT DOWN OK OK DOWN', 'SQRT DOWN OK OK DOWN OK'), 'HOME': ('RIGHT RIGHT', 'RIGHT RIGHT TOOLS')}
if 'behind' in PARTS:
    Q = {n: panel(sim(k[1], style=CASIO)) for n, k in BG.items()}
    J = [(t, n, s) for t in ['Light'] + THEMES for n in BG for s in (CASIO, DARKEN, MORE)]
    R = dict(zip(J, par(lambda j: sim(BG[j[1]][1], j[0], j[2]), J)))
    A = dict(zip(J, par(lambda j: sim(BG[j[1]][0], j[0], j[2]), J)))
    for t, n, s in J:
        a, b, m = A[t, n, s], R[t, n, s], outside(*Q[n])
        name = 'behind: %s: %s: %s' % (t, n, ('', 'Casio', 'Darken', 'Darken More')[s])
        check(name + ': the status bar is the same', (a[:23] == b[:23]).all())
        if s == CASIO:
            d = b[m & DOT]
            check(name + ': dots of one colour, between them the screen', (d == d[0]).all() and (b[m & ~DOT] == a[m & ~DOT]).all())
            continue
        d = one_to_one(a[m], b[m])
        lo = [k for k, v in (d or {}).items() if lum(v) > lum(k) + 8]
        big = max(d, key=lum) if d else None
        check(name + ': each colour has one, none lighter', d and not lo and (lum(big) < 40 or lum(d[big]) < .85 * lum(big)), 'a pattern' if d is None else (lo[:3], big, d[big]))
        if s == MORE:
            e = R[t, n, DARKEN]
            check(name + ': darker than Darken', lum(b[m].mean(0)) < lum(e[m].mean(0)) or lum(a[m].mean(0)) < 6, (b[m].mean(0), e[m].mean(0)))
    # moving, closing, a popup over a popup
    TH = ['Light', 'Dark', 'OLED', 'Femboy Dark', 'Amber', 'Sky']
    J = [(t, s) for t in TH for s in (AUTO, CASIO, DARKEN, MORE)]
    def job(j):
        r = lambda k: sim(k, *j)
        return [r(k) for k in (SET + ' OK', SET + ' OK DOWN DOWN', SET + ' OK DOWN DOWN UP UP', SET, SET + ' OK BACK', 'SQRT OK OK DOWN', 'SQRT OK OK DOWN TOOLS BACK')]
    for (t, s), (p, dn, up, a, back, b0, b3) in zip(J, par(job, J)):
        name = 'behind: %s: %s: ' % (t, ('Automatic', 'Casio', 'Darken', 'Darken More')[s])
        m = outside(*Q['Display Settings'])
        check(name + 'moving in the list changes nothing behind it', (p[m] == dn[m]).all() and (p != dn).any() and (p == up).all())
        check(name + 'closed, each pixel is back', (back == a).all(), (back != a).sum())
        check(name + 'a popup from TOOLS closed, each pixel is back', (b3[24:] == b0[24:]).all(), (b3[24:] != b0[24:]).sum())
    # "No data" over the search's own box: the screen behind both twice, the box once
    K = ('SQRT OK', 'SQRT OK TOOLS 5 3', 'SQRT OK TOOLS 5 3 2 0 0 OK')
    B1, B2 = (53, 184), (61, 168)
    for t in TH:
        for s in (DARKEN, MORE):
            a, p1, p2 = par(lambda k: sim(k, t, s), K)
            m = outside(*B1) & outside(*B2)
            d1, d2 = one_to_one(a[m], p1[m]), one_to_one(p1[m], p2[m])
            name = 'behind: %s: %s: two popups: ' % (t, ('', '', 'Darken', 'Darken More')[s])
            top = max(d1, key=lum) if d1 else None
            check(name + 'what is behind both is darkened twice', d1 and d2 and lum(d2[d1[top]]) < lum(d1[top]) <= lum(top) and all(lum(v) <= lum(k) + 8 for k, v in d2.items()), (top, d1 and d1[top]))
            q = np.zeros((216, 384), bool)
            q[B1[0] + 8:B1[1] - 8, 30:354] = True
            q[max(B2[0] - 2, 0):B2[1] + 3, 24:362] = False
            if q.any():
                d = one_to_one(p1[q], p2[q])
                check(name + 'the first popup once', d is not None and all(lum(v) <= lum(k) + 8 for k, v in d.items()) and any(k != v or lum(k) < 8 for k, v in d.items()), d and list(d.items())[:3])

    # a photo with a tag's number among its colours (iron's has two): in its own colours, and darkened with them
    E = [1, 6, 8, 26, 29, 47, 53, 56]
    H = lambda n: 'SQRT OK' + ' RIGHT' * (n - 1) + ' OK'
    J = [(n, t) for n in E for t in ('Dark', 'Femboy Dark', 'OLED')]
    for (n, t), (l, a, b) in zip(J, par(lambda j: (sim(H(j[0])), sim(H(j[0]), j[1]), sim(H(j[0]) + ' TOOLS', j[1], DARKEN)), J)):
        check('behind: %s: photo %d in its own colours' % (t, n), (l[24:120, 192:384] == a[24:120, 192:384]).all())
        ph = outside(35, 202); ph[120:] = False; ph[:, :192] = False
        q = np.abs(b[ph] - np.round(255 * (((a[ph] / 255) ** 2.2) / 2) ** (1 / 2.2))).max(1)
        check('behind: %s: photo %d darkened, no pixel of another picture' % (t, n), q.max() <= 40, (q.max(), (q > 40).sum()))

if 'casio' in PARTS:
    for n, k in POP.items():
        a, c, v, w, x = par(lambda e: sim(k, None, **e), [dict(), dict(style=CASIO), dict(SIM_VANILLA=1), dict(SIM_VANILLA=1, style=DARKEN), dict(SIM_VANILLA=1, style=MORE)])
        check('casio: Light: %s: Automatic is Casio' % n, (a == c).all())
        check('casio: the + off: %s: always Casio\'s' % n, (v == w).all() and (v == x).all())
        y0, y1, x0, w = panel(c)
        check('casio: Light: %s: black dots' % n, (c[outside(y0, y1, x0, w) & DOT] == 0).all())

if 'fade' in PARTS:
    names = re.search(r'\[SI_MENUANIM\]\s*=\s*\{[^"]*"[^"]*",\s*"([^"]*)"', open('../src/settings.c').read()).group(1).split('\\n')
    F = names.index('Fade')
    for t in ('Light', 'Dark', 'OLED', 'Femboy Dark', 'Amber', 'Sky'):
        for s in (AUTO, CASIO, DARKEN, MORE):
            d = tempfile.mkdtemp()
            try:
                last = sim(SET + ' OK', t, s, SIM_MENUANIM=F, SIM_ANIMDIR=d)
                st = sim(SET, t, s, SIM_MENUANIM=F)
                fr = [np.asarray(Image.open(os.path.join(d, f)).convert('RGB')).astype(int) for f in sorted(os.listdir(d))]
            finally: shutil.rmtree(d, ignore_errors=True)
            fr = [f[4:220, 6:390] & [248, 252, 248] for f in fr]
            same = [k for k, f in enumerate(fr) if (f[24:] == st[24:]).all()]
            fr = fr[max(same, default=len(fr)):]
            m = outside(*panel(sim(SET + ' OK', style=CASIO, SIM_MENUANIM=F)))
            q = [np.abs(f[m] - last[m]).sum() for f in fr]
            lums = np.array([f[m] @ [.2126, .7152, .0722] for f in fr])
            up = (np.diff(lums, axis=0) > 8).any()
            check('fade: %s: %s: behind it, step by step to the dimmed screen' % (t, ('Automatic', 'Casio', 'Darken', 'Darken More')[s]),
                  len(fr) >= 3 and q[-1] == 0 and all(a >= b for a, b in zip(q, q[1:])) and not up, (len(fr), q, up))

# V220TOPBAR ------------------------------------------------------------------------------------------------------
LINES = ' '.join('%s PLUS %s EXE' % (c, c) for c in '123456789') + ' 1 PLUS 1 EXE 2 PLUS 2 EXE'
TRI = 'TOOLS 3 3 5 EXE 6 EXE DOWN 5 0 EXE NEXTTAB'      # (a triangle with two answers)
GR = 'XTT SQUARE MINUS 2 EXE XTT EXE NEXTTAB OK'
# (keys to where it has scrolled, keys for its start, the app, the first row that is the same as Solid's: a plot now meets the bar)
BARS = {'Calculate': (LINES + ' UP UP UP UP', '1 PLUS 1 EXE UP', {}, 23),
        'a result': (TRI + ' TOOLS EXE' + ' DOWN' * 12, TRI + ' TOOLS EXE', dict(SIM_APP='equation'), 23),
        'a working': (TRI + ' TOOLS EXE' + ' DOWN' * 7, TRI + ' TOOLS EXE', dict(SIM_APP='equation'), 23),
        'a graph': (GR + ' RIGHT', None, dict(SIM_APP='gt'), 27),
        'a 3D graph': ('OK 2 XTT SQUARE MINUS ALPHA MINUS SQUARE EXE NEXTTAB OK OK PLUS PLUS PLUS PLUS PLUS PLUS', None, dict(SIM_APP='g3d'), 27)}
def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722]
def ratio(a, b):
    a, b = lin(a), lin(b)
    return (np.maximum(a, b) + .05) / (np.minimum(a, b) + .05)
def near(m):                            # the pixels next to these
    o = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o & ~m

if 'bar' in PARTS:
    J = [(n, t) for n in BARS for t in ('Light', 'Dark', 'OLED', 'Midnight', 'Ocean', 'Sky')]
    def job(j):
        k, k0, env, _ = BARS[j[0]]
        return [sim(k, j[1], **env, SIM_TOPBAR=b) for b in range(3)] + ([sim(k0, j[1], **env, SIM_TOPBAR=b) for b in range(3)] if k0 else [])
    for (n, t), r in zip(J, par(job, J)):
        y = BARS[n][3]
        s = r[0]
        paper = s[1, 200]               # (the bar's own colour)
        bg = (s[1:22] == paper).all(2)
        ink = ratio(s[1:22], paper) >= (.8 * ratio(s[1:22], paper).max())
        for b, look in ((1, 'Light Tint'), (2, 'Dark Tint')):
            name = 'bar: %s: %s: %s: ' % (n, t, look)
            a = r[b]
            check(name + 'under the bar the screen is as with Solid', (a[y:] == s[y:]).all(), np.argwhere((a[y:] != s[y:]).any(2))[:3])
            check(name + 'the signs stay', (a[1:22][ink] == s[1:22][ink]).all())
            q = ratio(a[1:22][near(ink) & bg], s[1:22][ink].mean(0))
            check(name + 'the signs read: 4.5 to 1 at least', len(q) and q.min() >= 4.5, len(q) and q.min())
            check(name + 'something of the page shows', len({tuple(c) for c in a[1:22][bg]}) > 1)
            if len(r) > 3:
                p = r[3 + b]
                far = p[1:22][(r[3][1:22] == paper).all(2)]
                check(name + 'at its start the bar is one colour', (far == far[0]).all() and (p[y:] == r[3][y:]).all(), {tuple(c) for c in far[:900]})
        d = [np.abs(r[b][1:22][bg] - paper).mean() for b in (1, 2)]
        check('bar: %s: %s: the dark tint shows less than the light one' % (n, t), d[1] <= d[0], d)
    for t in ('Light', 'OLED'):
        for b in (1, 2):
            K = BARS['Calculate'][0]
            a, p, q, e = par(lambda k: sim(k, t, SIM_TOPBAR=b), (K, K + ' TOOLS BACK', K + ' SHIFT SHIFT', K + ' UP DOWN'))
            name = 'bar: %s: %s: ' % (t, ('', 'Light Tint', 'Dark Tint')[b])
            check(name + 'a pop-up closed: each pixel is back', (a == p).all(), (a != p).sum())
            check(name + 'SHIFT and off again: each pixel is back', (a == q).all(), (a != q).sum())
            check(name + 'there and back: the same', (a == e).all(), (a != e).sum())
    for n, (k, _, env, _) in BARS.items():
        if n.startswith('a w'): continue        # (CG100+'s own)
        v, w = par(lambda e: sim(k, **env, SIM_VANILLA=1, **e), [{}, dict(SIM_TOPBAR=2, SIM_BARHIDE=1)])
        check('bar: the + off: %s: Casio\'s bar, whatever is chosen' % n, (v == w).all())

if 'hide' in PARTS:
    for t in ('Light', 'OLED', 'Ocean'):
        for b in range(3):
            E = dict(SIM_TOPBAR=b)
            for n, back in (('Calculate', ('SHIFT', 'ALPHA', 'TOOLS BACK', '1', 'DOWN DOWN DOWN DOWN DOWN')), ('a result', ('SHIFT', 'TOOLS BACK', 'UP ' * 14)), ('a working', ('SHIFT', 'UP UP UP UP UP UP UP UP UP')), ('a graph', ('SHIFT', 'ALPHA'))):
                k, _, env, y = BARS[n]
                ks = [k] + [k + ' ' + x for x in back]
                R = par(lambda e: sim(e[0], t, **env, **E, SIM_BARHIDE=e[1]), [(x, h) for x in ks for h in (0, 1)])
                name = 'hide: %s: %s, %s: ' % (t, ('Solid', 'Light Tint', 'Dark Tint')[b], n)
                s, h = R[:2]
                page = h[40:180].reshape(-1, 3)
                page = np.array(max({tuple(c) for c in page[::97]}, key=lambda c: (page == c).all(1).sum()))
                check(name + 'gone while it scrolls: the page up to the top', (h[1:22] == page).all(2).mean() > .6 and (h[:22] != s[:22]).any(), (h[1:22] == page).all(2).mean())
                check(name + 'the page does not jump', (h[y:] == s[y:]).all())
                for i, x in enumerate(back):
                    d = (R[2 * i + 3] != R[2 * i + 2]).any(2)
                    check(name + 'back at %s' % x, not d[:23].any() and not d[y:].any(), d.sum())
    for n, k in (('HOME', 'RIGHT DOWN'), ('HOME, scrolled', 'DOWN DOWN DOWN DOWN'), ('a page that fits', '1 PLUS 1 EXE UP'), ('a menu', 'TAN DOWN')):
        a, b = par(lambda h: sim(k, SIM_BARHIDE=h), (0, 1))
        check('hide: %s: nothing scrolls, the bar stays' % n, (a == b).all())
    for t in ('Light', 'OLED'):         # HOME goes a whole row at a time: nothing of it lies under the bar
        s, a = par(lambda b: sim('DOWN DOWN DOWN DOWN', t, SIM_TOPBAR=b), (0, 1))
        far = a[1:22][(s[1:22] == s[1, 200]).all(2)]
        check('hide: HOME, scrolled: %s: the tint is one colour' % t, (far == far[0]).all() and (a[23:] == s[23:]).all(), {tuple(c) for c in far[:900]})
    K = BARS['Calculate'][0]
    for sel in (0, 1):
        frames = [int(x) for x in re.findall(r'^BAR (\d+)', sim(K + ' PAUSE=400 SHIFT PAUSE=400', err=True, SIM_BARHIDE=1, SIM_SELANIM=sel, SIM_TOPBARLOG=1)[1], re.M)]
        check('hide: Selector Animation %s: gone and back at once, no slide' % ('Off', 'On')[sel], frames == [0], frames)      # (the one frame that brings it back)

if 'setting' in PARTS:
    def texts(keys, **e):               # the strings of the last screen, with the setting as it is stored
        e = dict({'SIM_BEHIND': ''}, **e)
        env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
        env.update(SIM_APP='os', SIM_RAD='1', SIM_HOMEQ='0', SIM_TEXTLOG='1', **{k: str(v) for k, v in e.items() if v != ''})
        s = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=600).stderr.decode('latin-1')
        return re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', s[s.rfind('KEY '):], re.M)
    def value(keys, **e):
        t = texts(keys, **e)
        return t[t.index('Behind Menus') + 1] if 'Behind Menus' in t else None
    check('setting: Display Settings > Behind Menus, Automatic at first', value(SET) == 'Automatic', texts(SET))
    t = texts(SET, SIM_VANILLA=1)
    check('setting: not there with the + off', 'Behind Menus' not in t, t)
    LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
    for w in ('dim', 'dimmed', 'darken', 'shadow', 'background', 'behind'):
        k = 'HOME CATALOG ' + ' '.join(LETTER[c] for c in w.upper())
        n = next((n for n in range(9) if any(x.startswith('Behind Menus') for x in texts(k + ' DOWN' * n))), None)
        check('setting: "%s" in HOME\'s search finds it' % w, n is not None, texts(k))
    def csum(b):
        x = 0x5a
        for c in b: x = (x * 31 + c) & 0xffffffff
        return struct.pack('<I', x)       # (the simulator's byte order)
    SI = settings()
    at = SI.index('SI_BEHIND')
    check('setting: after every value there was before (older files keep their places)', at > max(SI.index(x) for x in ('SI_OLDEXE', 'SI_CARET', 'SI_CARETBLINK', 'SI_CARETSHAPE')), at)
    d = tempfile.mkdtemp()
    f = os.path.join(d, 'CG100P.CFG')
    try:
        for n, v in enumerate(('Casio', 'Darken', 'Darken More', 'Automatic')):
            texts(SET + ' OK %d HOME' % (n % 3 + 2 if v != 'Automatic' else 1), SIM_STORE=d)
            check('setting: %s chosen and kept after the end' % v, value(SET, SIM_STORE=d) == v, value(SET, SIM_STORE=d))
        texts(SET + ' OK 3 HOME', SIM_STORE=d)
        c = bytearray(open(f, 'rb').read())
        check('setting: in the file\'s second part, its first 96 bytes as before', c[96 + at - 80] == DARKEN and c[5] == 80 and c[123] == min(len(SI), 107) - 80 and c[92:96] == csum(c[:92]) and c[124:128] == csum(c[96:124]), c.hex())
        c[96 + at - 80] = 0; c[123] = at - 80; c[12 + SI.index('SI_THEME')] = 1
        c[92:96] = csum(c[:92]); c[124:128] = csum(c[96:124])
        open(f, 'wb').write(c)
        t = texts(SET, SIM_STORE=d)
        u = texts('TAN DOWN DOWN DOWN DOWN OK', SIM_STORE=d)
        check('setting: a file of the version before is read: its theme, and Behind Menus Automatic', 'Automatic' in t and 'Dark' in u, (t, u))
        # V220TOPBAR: the two rows after it, in the file's third part
        ROW = SET + ' DOWN'
        t = texts(ROW)
        check('setting: Top Bar, Solid at first', 'Top Bar' in t and t[t.index('Top Bar') + 1] == 'Solid (Casio)', t)
        texts(ROW + ' OK 3 DOWN OK HOME', SIM_STORE=d)
        c = bytearray(open(f, 'rb').read())
        i, j = SI.index('SI_TOPBAR') - 107, SI.index('SI_BARHIDE') - 107     # (settings.c, cfg3_t)
        x = 0x5b
        for v in c[128:161]: x = (x * 31 + v) & 0xffffffff
        check('setting: Dark Tint and Hide on Scroll are in it', len(c) == 168 and (c[128 + i], c[128 + j]) == (2, 1) and c[164:168] == struct.pack('<I', x), c[128:].hex())
        t = texts(ROW, SIM_STORE=d)
        check('setting: and read at the next start', t[t.index('Top Bar') + 1] == 'Dark Tint', t)
        for what, b in (('from before it', bytes(c[:128])), ('with a damaged third part', bytes(c[:130]) + b'\x07' + bytes(c[131:]))):
            open(f, 'wb').write(b)
            t = texts(ROW, SIM_STORE=d)
            check('setting: a file %s: Solid, the rest stays' % what, t[t.index('Top Bar') + 1] == 'Solid (Casio)' and t[t.index('Behind Menus') + 1] == 'Automatic', t)
        t = texts(ROW, SIM_VANILLA=1)
        check('setting: Top Bar is not there with the + off', 'Top Bar' not in t and 'Hide on Scroll' not in t, t)
    finally: shutil.rmtree(d, ignore_errors=True)

print('v200dimtest: passed %d of %d' % (passed, total))
