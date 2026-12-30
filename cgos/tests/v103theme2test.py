#!/usr/bin/env python3
r"""V103THEME2 (Sayer, 20 Dec 20:18: "smoother theme colours everywhere (especially femboy), dark femboy theme,
more themes as well and a better theme selector that's more simplistic").
    tests/v103theme2test.py [-v]        THEME_SIM=<sim> runs it on another simulator (main's: the old code)
 1. Palettes: the 23 before keep their places (the saved setting is the index); Femboy Dark, Ember, Blueprint,
    Lemon, Retro and High Contrast Dark come after them, each well apart from every other palette; Femboy Dark
    has Femboy's extras, on a near-black page, its text at 4.5.
 2. Femboy's and Femboy Dark's bars: a smooth gradient (dithered: averaged down the bar, no step between
    4-px blocks over 4 of 255, where 565's bands stepped a whole level), Femboy Dark's hearts and gradient on HOME.
 3. Dimming: behind a popup (Calculate's Tools, Settings, Catalog, the Periodic Table's Tools) in every theme, each
    of Casio's dots is the colour of the pixel it pairs with (one calm tint, no checkerboard), and dimmed (not
    the page's own colour).
 4. A blue title bar (Statistics', the Spreadsheet's): the theme's lit row in every theme, Casio's blue in Light;
    the frame in Casio's colours (SIM_THEMECHECK) is Light's, also with a popup over it; nothing unreadable.
 5. The Theme picker (System > CG100+ > Theme): one list, light themes, dark ones, then Femboy's two; each row's
    chip shows its own page; it opens on the theme in use (lit); every move shows that theme at once (the
    preview); UP from the first row wraps to the last and DOWN from the last to the first; PGDOWN / PGUP move 7;
    RIGHT / LEFT go to the next / previous group's first theme (from Light, RIGHT: Dark);
    OK keeps the theme (saved), BACK and HOME put the one before back (not saved); readable in every theme;
    a move maps no more than one whole frame.
Prints 'passed N of M'."""
from tabline import norm_array
import scratch
import io, os, re, subprocess, sys, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


def env_for(extra):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', SIM_LOWER='0', SIM_LINES='1')
    e.update(extra)
    return e


def run(keys, extra=None, store=None):
    """(the frame as an array, stderr); store: a directory kept between runs"""
    e = env_for(extra or {})
    if store is not None:
        e['SIM_STORE'] = store
    p = subprocess.run([SIM] + keys, capture_output=True, timeout=300, env=e)
    try:
        im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB'), dtype=np.int32)
    except Exception:
        im = None
    return im, p.stderr.decode('latin-1')


def par(f, jobs):
    with ThreadPoolExecutor(16) as ex:
        return list(ex.map(f, jobs))


# --- 1. the palettes -----------------------------------------------------------------------------------
pal = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=env_for({})).stdout
PAL = {}
ORDER = []
for l in pal.splitlines():
    if l.startswith('PAL '):
        n, name, rest = l[4:].split('|')
        PAL[name] = {k: int(v, 16) for k, v in (x.split('=') for x in rest.split())}
        ORDER.append(name)
IDX = {n: i for i, n in enumerate(ORDER)}


def rgb(c):
    r, g, b = c >> 11, (c >> 5) & 63, c & 31
    return np.array([r << 3, g << 2, b << 3])     # as the simulator writes its PPM


def lin(v):
    v = np.asarray(v, dtype=np.float64) / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def lum(a):
    l = lin(a)
    return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]


def cr(x, y):
    a, b = lum(rgb(x)), lum(rgb(y))
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


OLD = ['Light', 'Dark', 'Casio Unlocked', 'High Contrast', 'Midnight', 'Ocean', 'Forest', 'Sunset',
       'Solarized Light', 'Solarized Dark', 'Mono', 'Mint', 'Femboy', 'Arctic', 'Grape', 'Coffee', 'Paper',
       'Neon', 'Lavender', 'Amber', 'Sky', 'Slate', 'OLED']
NEW = ['Femboy Dark', 'Ember', 'Blueprint', 'Lemon', 'Retro', 'High Contrast Dark',
       'Femboy (Gay)', 'Femboy (Gay) Dark', 'Syrup',      # (GAYTHEME, SYRUP)
       'Trans', 'Trans Dark', 'Lesbian', 'Lesbian Dark', 'Bi', 'Bi Dark', 'Nonbinary', 'Nonbinary Dark', 'Pride', 'Pride Dark',      # (V200PRIDE)
       r'Great Sage by \xe8\x80\xe8\x81']      # (GREATSAGE)
SAGE = NEW[-1]
check('the 23 palettes before keep their places', ORDER[:23] == OLD, ORDER[:23])
check('the new palettes come after them, in order', ORDER[23:] == NEW, ORDER[23:])
check('Light is Casio\'s black and white', (PAL['Light']['bg'], PAL['Light']['ink'], PAL['Light']['sel']) == (0xffff, 0, 0))
KEYS = ('bg', 'ink', 'bar', 'sel', 'accent')


def sig(n):
    return np.concatenate([rgb(PAL[n][k]) for k in KEYS]).astype(np.float64)


for n in NEW:
    if n not in PAL:
        check('%s is in the list' % n, False)
        continue
    d = min(np.linalg.norm(sig(n) - sig(m)) / np.sqrt(len(KEYS)) for m in ORDER if m != n)
    check('%s is well apart from every other palette (page, ink, bar, lit row, accent)' % n, d >= 40, '%.1f' % d)
FD = 'Femboy Dark' if 'Femboy Dark' in PAL else 'Femboy'       # (THEME_SIM=main's: none)
check('Femboy Dark has Femboy\'s extras', FD in NEW and PAL[FD]['ex'] and PAL['Femboy']['ex'])
check('only the LGBTQ+ themes, Syrup and Great Sage have extras', [n for n in ORDER if PAL[n]['ex']] == ['Femboy', 'Femboy Dark', 'Femboy (Gay)', 'Femboy (Gay) Dark'] + NEW[8:])
fd = PAL[FD]
check('Femboy Dark: a near-black page', lum(rgb(fd['bg'])) < 0.01, '%.4f' % lum(rgb(fd['bg'])))
for a, b in (('ink', 'bg'), ('bar_ink', 'bar'), ('sel_ink', 'sel'), ('accent', 'bg'), ('muted', 'bg')):
    check('Femboy Dark: %s on %s at 4.5' % (a, b), cr(fd[a], fd[b]) >= 4.5, '%.2f' % cr(fd[a], fd[b]))
for n in NEW:
    if n not in PAL:
        continue
    p = PAL[n]
    check('%s: text on its page and lit row at 4.5' % n, min(cr(p['ink'], p['bg']), cr(p['sel_ink'], p['sel']),
                                                         cr(p['bar_ink'], p['bar'])) >= 4.5)

# --- 2. the gradient bars --------------------------------------------------------------------------------
light_home, _ = run(['wait=100'])
barpx = np.all(light_home == 0, axis=2)               # the bar's own black in Light
barpx[22:] = False
for n in ('Femboy', FD, 'Femboy (Gay)', 'Femboy (Gay) Dark', 'Syrup'):
    im, _ = run(['wait=100'], {'SIM_THEME': str(IDX[n])})
    # (as an eye sees it: the bar's colour down each column, then 4 columns at a time; a 565 band's edge is
    # a step of a whole 565 level, 8 in 8 bits, between two blocks; dithered, the blocks climb by a fraction)
    k = barpx[:22].sum(axis=0)
    k[220:] = 0                                     # (right of x 220: Femboy's line and heart over the bar)
    colm = np.where(k[:, None] >= 8, (im[:22] * barpx[:22, :, None]).sum(axis=0) / np.maximum(k, 1)[:, None], np.nan)
    blk = colm[:384 // 4 * 4].reshape(-1, 4, 3).mean(axis=1)
    steps = np.abs(np.diff(blk, axis=0))
    steps = steps[~np.isnan(steps).any(axis=1)]
    worst = float(steps.max()) if len(steps) else 99
    check('%s: the status bar is a smooth gradient (no step between 4-px blocks over 4 of 255)' % n,
          len(steps) > 30 and worst <= 4, 'worst step %.1f over %d blocks' % (worst, len(steps)))
    ends = blk[~np.isnan(blk).any(axis=1)]
    check('%s: the bar is a gradient (its ends apart)' % n, len(ends) and np.abs(ends[0] - ends[-1]).max() >= 10,
          (ends[0].round().tolist(), ends[-1].round().tolist()) if len(ends) else '')
fdh, _ = run(['wait=100'], {'SIM_THEME': str(IDX[FD])})
heart = rgb(((0xFF >> 3) << 11) | ((0xC8 >> 2) << 5) | (0xE6 >> 3))      # (theme.c fbx: the lighter heart)
check('Femboy Dark: HOME shows its hearts', (np.all(fdh == heart, axis=2)).sum() >= 10)
check('Femboy Dark: HOME\'s page is its near-black', (np.all(fdh[60:200] == rgb(fd['bg']), axis=2)).mean() > 0.3)

# --- 3. dimming ------------------------------------------------------------------------------------------
POPS = {'Calculate Tools': ['1', 'TOOLS'], 'Statistics type': '4 1 EXE 2 EXE 3 EXE NEXTTAB EXE'.split(), 'Catalog': ['1', 'CATALOG'],
        'Periodic Table Tools': ['SQRT', 'TOOLS']}
LIGHT = {k: run(v)[0] for k, v in POPS.items()}


def dots(im):
    """Casio's dots on a light part of the screen: a black pixel with no black beside, above or below"""
    b = np.all(im == 0, axis=2)
    nb = ~b
    d = np.zeros_like(b)
    d[1:-1, 1:-2] = b[1:-1, 1:-2] & nb[1:-1, :-3] & nb[1:-1, 2:-1] & nb[:-2, 1:-2] & nb[2:, 1:-2] & b[:-2, :-3] & b[2:, 2:-1]     # (and dots on the diagonals: not a popup's dotted rule)
    d[:24] = False
    return d


def dimjob(a):
    t, s = a
    return t, s, run(POPS[s], {'SIM_THEME': str(t)})[0], run(POPS[s][:-1], {'SIM_THEME': str(t)})[0]


# V110POLISH: the screen behind is shown whole under the dots, every pixel dimmed (it was each dot in the colour of
# the pixel beside it: a copy of every other pixel, fuzzy text). So the measure is the screen without the popup:
# the pixels of one colour there are one colour here, under a dot and beside it.
for t, s, im, un in par(dimjob, [(t, s) for t in range(1, len(ORDER)) for s in POPS]):
    d = dots(LIGHT[s])
    ys, xs = np.nonzero(d)
    n = len(ys)
    if n < 200:
        check('%s / %s: dots found in Light' % (ORDER[t], s), False, n)
        continue
    Y, X = np.concatenate([ys, ys]), np.concatenate([xs, xs + 1])
    k = un[Y, X] @ np.array([65536, 256, 1]) * 2 + (Y >= 193)    # (the tab bar apart: its tab goes to the page's colour)
    v = im[Y, X]
    same = 0.
    for c in np.unique(k):
        q = v[k == c]
        same += (np.abs(q - np.median(q, axis=0)).max(axis=1) <= 10).sum() / len(k)
    p = PAL[ORDER[t]]
    dimmed = (~np.all(im[ys, xs] == rgb(p['bg']), axis=1)).mean() if p['bg'] != p['dim'] else 1.0  # (OLED: black dims black)
    check('%s / %s: the dimmed screen is one tint, no checkerboard' % (ORDER[t], s), same >= 0.97 and dimmed >= 0.97,
          'pairs %.3f dimmed %.3f of %d' % (same, dimmed, n))

# --- 4. blue title bars -----------------------------------------------------------------------------------
BLUE = {'Statistics': '4 1 EXE 2 EXE 3 EXE NEXTTAB'.split(), 'Spreadsheet Stats': ['FRAC', 'NEXTTAB', 'OK']}
POPBLUE = {'Statistics popup': '4 1 EXE 2 EXE 3 EXE NEXTTAB EXE'.split(),
           'Graph type popup': '5 XTT SQUARE MINUS 2 EXE SIN XTT EXE NEXTTAB EXE'.split(),
           'Spreadsheet Stats popup': ['FRAC', 'NEXTTAB', 'OK', 'TOOLS']}
LB = {k: run(v)[0] for k, v in list(BLUE.items()) + list(POPBLUE.items())}


def dominant(a):
    v, c = np.unique(a.reshape(-1, 3), axis=0, return_counts=True)
    return v[c.argmax()]


for s in BLUE:
    check('Light / %s: the title bar is Casio\'s blue' % s, (dominant(LB[s][26:46, 0:300]) == rgb(0x001f)).all(),
          dominant(LB[s][26:46, 0:300]))


def bluejob(a):
    t, s = a
    keys = BLUE.get(s) or POPBLUE[s]
    shown = run(keys, {'SIM_THEME': str(t)})[0] if s in BLUE else None
    with tempfile.NamedTemporaryFile('r', suffix='.log') as lg:
        chk, _ = run(keys, {'SIM_THEME': str(t), 'SIM_THEMECHECK': '1', 'SIM_THEMELOG': lg.name})
        bad = open(lg.name).read().strip()
    return t, s, shown, chk, bad


for t, s, shown, chk, bad in par(bluejob, [(t, s) for t in range(1, len(ORDER)) for s in list(BLUE) + list(POPBLUE)]):
    n = ORDER[t]
    if shown is not None:
        dm = dominant(shown[26:46, 0:300])
        check('%s / %s: the title bar is the lit row' % (n, s), (dm == rgb(PAL[n]['sel'])).all(), dm)
    check('%s / %s: in Casio\'s colours, Light\'s frame; readable' % (n, s),
          chk is not None and np.array_equal(norm_array(chk), norm_array(LB[s])) and not bad, bad[:200])

# --- 5. the Theme picker -----------------------------------------------------------------------------------
dark = lambda n: lum(rgb(PAL[n]['bg'])) < lum(rgb(PAL[n]['ink']))
PICK = [n for n in ORDER if not PAL[n]['ex'] and not dark(n)] + [n for n in ORDER if (not PAL[n]['ex'] or n == SAGE) and dark(n)] \
    + ['LGBTQ+', 'Syrup']
# V200PRIDE: the row LGBTQ+ (lit: the theme in use, Light, stays) opens the section's own list
SECTION = [n for n in ORDER if PAL[n]['ex'] and n not in ('Syrup', SAGE)]
SHOWS = {'LGBTQ+': 'Light'}
WAY = {n: ['DOWN'] * k for k, n in enumerate(PICK)}
WAY.update({n: WAY['LGBTQ+'] + ['OK'] + ['DOWN'] * k for k, n in enumerate(SECTION)})
ROUTE = ['TAN'] + ['DOWN'] * 4 + ['EXE', 'DOWN'] + ['OK']
ROW0, PITCH = 48, 24


def names(log):
    t = re.findall(r'^TEXT (\d+) (\d+) (.*)$', log, re.M)
    i = max(k for k, (x, y, s) in enumerate(t) if s in ('Theme', 'LGBTQ+') and (x, y) == ('0', '24'))
    return [(int(y), s) for x, y, s in t[i + 1:] if x == '80']


def page(im):
    return dominant(im[24:])


im, log = run(ROUTE, {'SIM_TEXTLOG': '1'})
rows = names(log)
check('the picker: one list, New Theme (V110MYTHEME), light themes, dark ones, then the four Femboys (first 7 rows)',
      [s for y, s in rows] == ['New Theme'] + PICK[:6], rows)
check('the picker: its rows %d px apart' % PITCH, [y for y, s in rows] == [ROW0 + 2 + PITCH * i for i in range(7)], rows)
for i, (y, s) in enumerate(rows):
    chip = im[ROW0 + PITCH * i + 8: ROW0 + PITCH * i + 11, 56:68]      # (right of its ink and accent stubs)
    ok = (dominant(chip) == rgb(PAL['Light' if s == 'New Theme' else s]['bg'])).all()     # (New Theme's: an empty one)
    check('the picker: %s\'s chip shows its page' % s, ok, dominant(chip))


def pickjob(n):
    im, _ = run(ROUTE + WAY[n])
    return n, im


for n, im in par(pickjob, PICK + SECTION):
    check('the picker: %s shows %s at once' % (' '.join(WAY[n]) or 'opened', n), (page(im) == rgb(PAL[SHOWS.get(n, n)]['bg'])).all(), page(im))


def litname(t, keys):
    im, log = run(ROUTE + keys, {'SIM_THEME': str(t), 'SIM_TEXTLOG': '1'})
    p = PAL[ORDER[t]]
    for y, s in names(log):
        if (im[y + 6, 330] == rgb(p['sel'])).all():
            return s
    return None


for n in ('Light', 'Dark', 'Femboy', 'Retro', 'High Contrast Dark', 'Femboy Dark', *NEW[6:]):
    if n not in IDX:
        continue
    check('the picker opens on the theme in use, lit: %s' % n, litname(IDX[n], []) == n)
im, _ = run(ROUTE + ['UP', 'UP'])
check('the picker: UP from the first row (New Theme) wraps to the last (%s)' % PICK[-1], (page(im) == rgb(PAL[PICK[-1]]['bg'])).all())
im, _ = run(ROUTE + ['DOWN'], {'SIM_THEME': str(IDX[PICK[-1]])})
check('the picker: DOWN from the last row wraps to the first (New Theme: the theme in use)', (page(im) == rgb(PAL[PICK[-1]]['bg'])).all())
# V110AUDITUI (cgemu, System Manager): PGDOWN goes to the last row shown, then a page further
im, _ = run(ROUTE + ['PGDOWN'])
check('the picker: PGDOWN goes to the last row shown (%s)' % PICK[5], (page(im) == rgb(PAL[PICK[5]]['bg'])).all())
im, _ = run(ROUTE + ['PGDOWN', 'PGUP'])
check('the picker: PGUP moves back 7 (Light)', (page(im) == rgb(0xffff)).all())

B = 'Blueprint' if 'Blueprint' in PICK else 'Dark'
FIRST = [PICK[0], next(n for n in PICK if n in PAL and not PAL[n]['ex'] and dark(n)), 'LGBTQ+']
for keys, want in ((['RIGHT'], FIRST[1]), (['RIGHT', 'RIGHT'], FIRST[2]), (['RIGHT'] * 3, SECTION[0]), (['RIGHT'] * 4, SECTION[0]), (['LEFT', 'LEFT'], FIRST[2]),
                   (['RIGHT', 'LEFT'], FIRST[0]), (['RIGHT', 'DOWN', 'DOWN', 'LEFT'], FIRST[1])):
    im, _ = run(ROUTE + keys)
    check('the picker: %s goes to %s (the groups\' first rows)' % (' '.join(keys), want),
          (page(im) == rgb(PAL[SHOWS.get(want, want)]['bg'])).all(), page(im))
K = PICK.index(B)
for how in ('OK', 'EXE', 'BACK', 'HOME'):
    st = tempfile.mkdtemp()
    try:
        im, log = run(ROUTE + ['DOWN'] * K + [how], {'SIM_TEXTLOG': '1'}, store=st)
        im2, _ = run(['wait=100'], store=st)
        want = B if how in ('OK', 'EXE') else 'Light'
        check('the picker: DOWN to %s, %s: %s shown' % (B, how, want), (page(im) == rgb(PAL[want]['bg'])).all(), page(im))
        check('the picker: ... and %s after a restart' % want, (page(im2) == rgb(PAL[want]['bg'])).all(), page(im2))
        if how == 'BACK':
            check('the picker: BACK goes back to the CG100+ page', 'Theme' in log.split('TEXT 0 24 Theme')[-1] or
                  re.search(r'TEXT \d+ \d+ CG100\+\n', log.split('TEXT 0 24 Theme')[-1]) is not None)
    finally:
        shutil.rmtree(st, ignore_errors=True)


def readjob(t):
    with tempfile.NamedTemporaryFile('r', suffix='.log') as lg:
        im, _ = run(ROUTE + ['DOWN', 'UP'], {'SIM_THEME': str(t), 'SIM_THEMECHECK': '1', 'SIM_THEMELOG': lg.name})
        return t, im is not None, open(lg.name).read().strip()


for t, ok, bad in par(readjob, range(1, len(ORDER))):
    check('the picker in %s: nothing unreadable' % ORDER[t], ok and not bad, bad[:200])

_, log = run(ROUTE + ['DOWN'] * 8, {'SIM_THEME': '1', 'SIM_PANELCOST': '1'})
pc = [tuple(map(int, m)) for m in re.findall(r'^PANEL (\d+) (\d+)$', log, re.M)]
moves = pc[-8:]
check('the picker: a move maps no more than one frame\'s rows', len(moves) == 8 and all(r <= 224 for _, r in moves), moves)

print('passed %d of %d' % (passed, total))
