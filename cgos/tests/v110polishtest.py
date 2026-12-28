#!/usr/bin/env python3
r"""V110POLISH (REPORT-v110polish.md): what CG100+ added looks as if Casio drew it, in every theme.
    tests/v110polishtest.py [-v] [--update]      THEME_SIM=<sim> runs it on another simulator (main's: the old code)
 1. tiles    every HOME tile selected x every theme, with and without the Question cell: round the lit box (its
             corners, 3 pixels outside it) no pixel is off the way from the lit colour to the page.
 2. popups   Exit CG100+, Calculate's Tools and Catalog, Settings, Statistics' No data, x every theme: Casio's panel
             pixel for pixel (Light's frame is the measure): its black line one colour, its white the page, the lit
             row the lit colour edge to edge, blended edges between the two colours they join; nothing lighter
             than both neighbours along frame and corners.
 3. backdrop the screen behind each of them: Light's is Casio's checker to the pixel (the screen without the popup,
             every other pixel black); a theme's is that screen dimmed evenly: a colour becomes one colour, dot or not,
             and black text on the page still reads.
 4. buttons  Draw Graph, Display Table, Execute (Statistics, Distribution), Solver's, selected x every theme: a clean pill.
 5. icons    every icon (HOME's, Equation's, Distribution's, Prob Sim's, Conic's, System's, Database's), on the page and
             selected, x every theme: each main colour of it stands off what it is drawn on, and stays a colour.
 6. busy     the turning icon while storage is written, x every theme, framed and Full Screen: only the bar and its ink,
             no box; it turns; the bar is put back.
 7. art      the added pictures use Casio's blues; the panels have no holes; generated files are up to date.
 8. photos   a picture in My files keeps its own colours in every theme; an element's photo too, dimmed behind a popup.
 9. frames   the new screens, Light and themed (tests/v110polish_ref/; --update).
POLISH_THM=<a CG100P.THM> (V110MYTHEME, from v110mythemetest.py): 1 to 6 on that file's own themes instead of the built-in ones.
Prints 'passed N of M'."""
import colorsys, glob, io, os, re, subprocess, sys, tempfile, shutil
import scratch
import ref_index
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
REF = 'v110polish_ref'
VERB, UPDATE = '-v' in sys.argv, '--update' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:400]))


def env_for(extra):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', SIM_LOWER='0')
    e.update(extra)
    return e


THM = os.environ.get('POLISH_THM')


def run(keys, **extra):
    k = keys.split() if isinstance(keys, str) else keys
    if THM:
        own = 'SIM_STORE' not in extra
        extra = dict(extra, SIM_STORE=extra.get('SIM_STORE') or tempfile.mkdtemp())
        shutil.copy(THM, extra['SIM_STORE'] + '/CG100P.THM')
    p = subprocess.run([SIM] + (k or ['wait=1']), capture_output=True, timeout=300, env=env_for(extra))
    if THM and own:
        shutil.rmtree(extra['SIM_STORE'], True)
    try:
        return np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB'), dtype=np.int32)
    except Exception:
        return np.zeros((216, 384, 3), np.int32) + 77


def par(f, jobs):
    with ThreadPoolExecutor(16) as ex:
        return list(ex.map(f, jobs))


def rgb(c):
    return np.array([(c >> 11) << 3, ((c >> 5) & 63) << 2, (c & 31) << 3])


def wlum(v):                                    # (a theme is dark where its page is darker than its ink: theme.c)
    v = np.asarray(v) / 255
    return float(np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722])


def lum(a):
    v = (np.asarray(a, float) / 255) ** 2.2
    return v[..., 0] * .2126 + v[..., 1] * .7152 + v[..., 2] * .0722


def contrast(a, b):
    x, y = lum(np.asarray(a)), lum(np.asarray(b))
    return (np.maximum(x, y) + .05) / (np.minimum(x, y) + .05)


PAL = {}
with tempfile.TemporaryDirectory() as _d:
    if THM:
        shutil.copy(THM, _d + '/CG100P.THM')
    _out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=env_for({'SIM_STORE': _d} if THM else {})).stdout
for l in _out.splitlines():
    if l.startswith('PAL '):
        n, name, rest = l[4:].split('|')
        PAL[name] = {k: int(v, 16) for k, v in (x.split('=') for x in rest.split())}
THEMES = [t for t in PAL if t != 'Light']
if THM:
    OWN = [l[5:].strip() for l in open(THM) if l.startswith('name=')]
    check('own themes: the file\'s are there', all(t in PAL for t in OWN), [t for t in OWN if t not in PAL])
    THEMES = [t for t in OWN if t in PAL]
PLAIN = {'SIM_FBPLAIN': '1'}                    # (without Femboy's hearts: they are drawn over the page on purpose)


def between(px, a, b, slack=9):
    """each pixel on the way from colour a to colour b (each channel)"""
    lo, hi = np.minimum(a, b) - slack, np.maximum(a, b) + slack
    return ((px >= lo) & (px <= hi)).all(-1)


# --- 1. HOME's tiles -------------------------------------------------------------------------------------
def boxes(q, n):
    """each tile's lit box, from Light's black one: the rows and columns that are black at its left edge"""
    out = []
    for im in par(lambda i: run(['RIGHT'] * i, SIM_HOMEQ=q), range(n)):
        k = (im == 0).all(2)
        k[:24] = False
        best = None                             # (the widest run of black in a row of the page is a tile's top)
        for y in range(24, 216):
            x = 0
            while x < 384:
                if not k[y, x]:
                    x += 1
                    continue
                e = x
                while e < 384 and k[y, e]:
                    e += 1
                if e - x > 60:
                    best = (min(best[0], x), min(best[1], y), max(best[2], e - 1), max(best[3], y)) if best else (x, y, e - 1, y)
                x = e
        if best:                                # (a picture as wide as its tile: the sides, past the round corners)
            x0, y0, x1, y1 = best
            while x0 and k[y0 + 6:y1 - 5, x0 - 1].all():
                x0 -= 1
            while x1 < 383 and k[y0 + 6:y1 - 5, x1 + 1].all():
                x1 += 1
            best = (x0, y0, x1, y1)
        out.append(best)
    return out


for q, n in (('0', 21), ('1', 22)):
    B = boxes(q, n)
    check('tiles: HOME%s has %d tiles, each with its lit box' % (' with Question' if q == '1' else '', n),
          None not in B and all(74 <= b[2] - b[0] <= 84 and 28 <= b[3] - b[1] <= 42 for b in B), B)

    def tile(j):
        t, i = j
        im = run(['RIGHT'] * i, SIM_THEME=t, SIM_HOMEQ=q, **PLAIN)
        sel, bg = rgb(PAL[t]['sel']), rgb(PAL[t]['bg'])
        x0, y0, x1, y1 = B[i]
        X0, Y0, X1, Y1 = max(0, x0 - 3), max(24, y0 - 3), min(383, x1 + 3), min(215, y1 + 3)
        a = im[Y0:Y1 + 1, X0:X1 + 1]
        yy, xx = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]
        # the ring outside the box and its four corners; not the badge at the top right (its circle ends 3 px in) nor
        # the label under the box or the scrollbar at the right edge
        ring = (xx < x0) | (xx > x1) | (yy < y0) | (yy > y1)
        ring &= (yy <= y1 + 1) & (xx < 380)
        corner = ((xx < x0 + 3) | (xx > x1 - 3)) & ((yy < y0 + 3) | (yy > y1 - 3))
        bad = (ring | corner) & ~between(a, sel, bg)
        return t, i, [(int(x), int(y), a[y - Y0, x - X0].tolist()) for y, x in zip(yy[bad], xx[bad])][:3]
    R = {}
    if None not in B:
        for t, i, bad in par(tile, [(t, i) for t in THEMES for i in range(n)]):
            if bad:
                R.setdefault(t, []).append((i, bad))
    for t in THEMES:
        check('tiles%s: %s: no stray pixel round any lit tile' % (' (Question)' if q == '1' else '', t), t not in R and None not in B, R.get(t))

# --- 2 and 3. popups and what is behind them ---------------------------------------------------------------
POPS = {'Exit CG100+': ('', 'TOOLS'), 'Calculate Tools': ('1', 'TOOLS'), 'Catalog': ('1', 'CATALOG'), 'Settings': ('1', 'SETTINGS'),
        'Tail': ('RIGHT RIGHT OK OK DOWN', 'OK'), 'No data': ('4 NEXTTAB', 'NEXTTAB'), 'Periodic Table Tools': ('SQRT OK', 'TOOLS')}
Q0 = {'SIM_HOMEQ': '0'}


def pop_light(s):
    base, key = POPS[s]
    a, b = run(base, **Q0), run((base + ' ' + key).strip(), **Q0)
    dotted = a.copy()
    dot = np.zeros((216, 384), bool)
    for y in range(24, 216):
        dot[y, y & 1::2] = True
    dotted[dot] = 0
    d = (dotted != b).any(2)
    if key != 'OK' and base == '1':
        d[24:48, :26] = False                   # (Calculate's empty entry box blinks)
    ys, xs = np.nonzero(d)
    return a, b, dot, (xs.min(), ys.min(), xs.max(), ys.max()) if len(ys) else None, d


LP = dict(zip(POPS, par(pop_light, list(POPS))))
for s in POPS:
    a, b, dot, box, d = LP[s]
    ok = box is not None and box[1] >= 24
    x0, y0, x1, y1 = box if ok else (0, 0, 0, 0)
    out = np.ones((216, 384), bool)
    out[y0:y1 + 1, x0:x1 + 1] = False
    check('backdrop: Light / %s: Casio\'s checker over the screen, to the pixel, round one panel' % s,
          ok and not d[out].any() and out[24:].mean() > .15, box)


def popjob(j):
    t, s = j
    base, key = POPS[s]
    return t, s, run(base, SIM_THEME=t, **Q0, **PLAIN), run((base + ' ' + key).strip(), SIM_THEME=t, **Q0, **PLAIN)


for t, s, A, P in par(popjob, [(t, s) for t in THEMES for s in POPS]):
    a, b, dot, box, d = LP[s]
    if box is None:
        check('popup: %s / %s' % (t, s), False, 'no panel in Light')
        continue
    p = PAL[t]
    x0, y0, x1, y1 = box
    # the panel: Light's black, white, and what is lit. Its outline: 3 px in from the box, where Light is black or white
    L, T = b[y0:y1 + 1, x0:x1 + 1], P[y0:y1 + 1, x0:x1 + 1]
    h, w = L.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    blk, wht = (L == 0).all(2), (L > 240).all(2)
    # a corner's pixels that are surely the panel's: white where the checker has a dot, black where it has none and the
    # screen behind is not black
    par2 = dot[y0:y1 + 1, x0:x1 + 1]
    corner = ((xx < 7) | (xx > w - 8)) & ((yy < 7) | (yy > h - 8))
    cin, cfr = corner & wht & par2, corner & blk & ~par2 & (a[y0:y1 + 1, x0:x1 + 1] > 200).all(2)
    side = ((xx < 3) | (xx > w - 4)) & ~corner & (yy > 8) & (yy < h - 9)
    line = side & blk & ((xx < 2) | (xx == w - 4) | (xx == w - 3))
    shade = side & blk & (xx >= w - 2)          # (V200DIM: Casio's shadow, 2 px past the outline)
    inside = np.zeros((h, w), bool)
    inside[8:h - 8, 4:w - 4] = True
    cols = {tuple(c) for c in T[line].tolist()}
    page = {tuple(c) for c in T[side & wht].tolist()}
    fr = np.array(sorted(cols)[0]) if cols else np.zeros(3, int)
    pg = np.array(sorted(page)[0]) if page else fr
    sh = np.zeros(3, int) if wlum(rgb(p['bg'])) < wlum(rgb(p['ink'])) else fr       # (black in a dark theme, in a light one the ink, as Casio's)
    check('popup: %s / %s: the panel\'s outline is one colour, its shadow darker, its inside the page, its corners only these' % (t, s),
          len(cols) == 1 and np.abs(T[shade] - sh).max(initial=0) <= 8 and len(page) <= 1 and (np.abs(pg - rgb(p['bg'])).max() <= 8 or not page)
          and np.abs(T[cin] - pg).max(initial=0) <= 10 and np.minimum(np.abs(T[cfr] - fr).max(1), np.abs(T[cfr] - sh).max(1)).max(initial=0) <= 10 and (cfr.sum() > 8 or s.startswith('Periodic')),
          (sorted(cols)[:4], sorted(page)[:4], T[cin][np.abs(T[cin] - pg).max(1) > 10][:3].tolist(), T[cfr][np.abs(T[cfr] - fr).max(1) > 10][:3].tolist()))
    # the lit row: Light's black rows inside the panel
    rows = [y for y in range(8, h - 8) if blk[y, 4:w - 14].mean() > .5]
    sel, ink = rgb(p['sel']), rgb(p['sel_ink'])
    bad = []
    if rows and s != 'No data':
        for y in rows:
            xs = np.nonzero(blk[y, 3:w - 3])[0] + 3
            e0, e1 = xs.min(), xs.max()
            for x in list(range(e0, e0 + 3)) + list(range(e1 - 14, e1 + 1)):
                if x < w - 13 and blk[y, x] and not between(T[y, x], sel, sel, 6):
                    bad.append((x + x0, y + y0, T[y, x].tolist()))
            for x in (e0 - 1, e0 - 2):
                if x > 3 and wht[y, x] and not between(T[y, x], pg, sel, 9):
                    bad.append((x + x0, y + y0, T[y, x].tolist()))
    check('popup: %s / %s: the lit row is the lit colour to its ends' % (t, s), (rows or s == 'No data') and not bad, (len(rows), bad[:4]))
    # what is behind: a colour of the screen becomes one colour, on a dot or between two
    far = np.zeros((216, 384), bool)
    far[24:] = True
    far[y0 - 2:y1 + 3, max(0, x0 - 2):x1 + 3] = False
    if POPS[s][0] == '1':
        far[24:48, :26] = False
    far[190:] = False                           # (the tab bar: its active tab goes to the page's colour, v103themetest 8)
    key = A[..., 0] * 65536 + A[..., 1] * 256 + A[..., 2]
    off = n = 0
    inkd = None
    for c in np.unique(key[far]):
        m = far & (key == c)
        if m.sum() < 12:
            continue
        v = P[m]
        med = np.median(v, axis=0)
        off += (np.abs(v - med).max(1) > 10).sum()
        n += len(v)
        if c == (rgb(p['bg']) * [65536, 256, 1]).sum():
            bgd = med
        if c == (rgb(p['ink']) * [65536, 256, 1]).sum():
            inkd = med
    check('backdrop: %s / %s: dimmed evenly, no checker' % (t, s), n > 3000 and off / max(n, 1) < .02, '%d of %d' % (off, n))
    if inkd is not None:
        check('backdrop: %s / %s: what is behind still reads, dimmed' % (t, s),
              contrast(inkd, bgd) >= 1.5 and contrast(inkd, bgd) < contrast(rgb(p['ink']), rgb(p['bg'])) + .01, contrast(inkd, bgd))

# --- 4. buttons ----------------------------------------------------------------------------------------------
GT = 'RIGHT RIGHT RIGHT RIGHT OK XTT SQUARE EXE'
BTN = {'Draw Graph': (GT, 'DOWN'), 'Display Table': (GT + ' DOWN', 'DOWN'), 'Statistics Execute': ('4 1 EXE 2 EXE NEXTTAB', 'UP'),
       'Distribution Execute': ('RIGHT RIGHT OK OK', 'UP')}


def btnlight(s):
    a, b = run(BTN[s][0], **Q0), run(' '.join(BTN[s]), **Q0)
    k = (b == 0).all(2) & (a > 200).all(2)      # turned black
    k[:, :190] = k[:, 380:] = False             # (the buttons are at the right, the scrollbar right of them)
    ys, xs = np.nonzero(k)
    if len(ys) < 300:
        return b, None, None
    # the button's rows: the ones with the most of it
    cnt = k.sum(1)
    top = int(cnt.argmax())
    r0 = r1 = top
    while cnt[r0 - 1] > cnt[top] * .45:
        r0 -= 1
    while cnt[r1 + 1] > cnt[top] * .45:
        r1 += 1
    xs = np.nonzero(k[r0:r1 + 1].any(0))[0]
    return b, (xs.min(), r0, xs.max(), r1), a


LB = dict(zip(BTN, par(btnlight, list(BTN))))
for s in BTN:
    b, box, a = LB[s]
    check('buttons: Light / %s: selected, a black pill' % s, box is not None and 13 <= box[3] - box[1] <= 26 and box[2] - box[0] > 60, box)
for t, s, P in par(lambda j: j + (run(' '.join(BTN[j[1]]), SIM_THEME=j[0], **Q0, **PLAIN),), [(t, s) for t in THEMES for s in BTN]):
    b, box, a = LB[s]
    if box is None:
        check('buttons: %s / %s' % (t, s), False, 'none in Light')
        continue
    p = PAL[t]
    x0, y0, x1, y1 = box
    sel, ink, bg = rgb(p['sel']), rgb(p['sel_ink']), rgb(p['bg'])
    Y, X = slice(max(24, y0 - 2), y1 + 3), slice(max(0, x0 - 3), min(384, x1 + 4))
    L, T = b[Y, X], P[Y, X]
    yy, xx = np.mgrid[Y, X]
    blk = (L == 0).all(2)
    label = (xx > x0 + 10) & (xx < x1 - 10)
    # (what is white in Light both ways is the page round it; the outline of the button below it is not its own)
    own = (yy >= y0) & (yy <= y1) & (xx >= x0) & (xx <= x1)
    near = ~label & (own | (L > 240).all(2) & (a[Y, X] > 240).all(2))
    e = T[near & ~(own & (xx > x0 + 7) & (xx < x1 - 7))]
    bad = ~between(e, sel, bg)
    solid = np.abs(T[blk & (yy > y0 + 1) & (yy < y1 - 1)] - sel).max(1) <= 8
    check('buttons: %s / %s: the lit colour edge to edge, its rounded ends only between it and the page' % (t, s),
          not bad.any() and solid.mean() > .97, (int(bad.sum()), e[bad][:3].tolist(), float(solid.mean())))
    lab = T[(yy > y0 + 2) & (yy < y1 - 2) & label & (L > 240).all(2)]
    check('buttons: %s / %s: its label is in the lit row\'s text colour and reads' % (t, s),
          len(lab) > 40 and (np.abs(lab - ink).max(1) <= 8).mean() > .95 and contrast(ink, sel) >= 3, (len(lab), contrast(ink, sel)))

# --- 5. icons ------------------------------------------------------------------------------------------------
SYS = 'RIGHT ' * 18 + 'OK '
ICONS = {}                                      # name: keys, the columns of the icons
for i in range(21):
    ICONS['HOME %d' % i] = ('RIGHT ' * i, None)
for i in range(10):
    ICONS['Equation %d' % i] = ('RIGHT OK ' + 'DOWN ' * i, (296, 378))
for i in (0, 3, 6, 7, 8, 9):
    ICONS['Distribution %d' % i] = ('RIGHT RIGHT OK ' + 'DOWN ' * i, (296, 378))
for i in range(6):
    ICONS['Prob Sim %d' % i] = ('RIGHT ' * 16 + 'OK ' + 'DOWN ' * i, (296, 372))
for i in range(4):
    ICONS['Conic %d' % i] = ('RIGHT ' * 7 + 'OK ' + 'DOWN ' * i, (296, 378))
for i in range(8):
    ICONS['System %d' % i] = (SYS + 'DOWN ' * i, (4, 34))
for i in range(4):
    ICONS['Database %d' % i] = ('SQRT ' + 'DOWN ' * i, (4, 32))
ICONS['Question'] = ('RIGHT', None)             # (HOME's own cell, there unless it is turned off)
def hq(n): return {'SIM_HOMEQ': '1'} if n == 'Question' else Q0


LI = dict(zip(ICONS, par(lambda n: run(ICONS[n][0], **hq(n)), list(ICONS))))


def icon_colours(im, cols, box):
    """Light's solid icon colours: [(colour, mask, lit)]"""
    out = []
    sat = im.max(2) - im.min(2)
    m = sat > 60
    m[:46] = False
    if cols is None:
        m[:, 380:] = False
    else:
        m[:, :cols[0]] = m[:, cols[1]:] = False
    m &= ~(im == rgb(0x001f)).all(2)            # (the titles' blue)
    m[190:] &= cols is None or cols[0] < 200
    g = im // 32                                # (Casio's pictures dither between neighbouring shades: one colour)
    key = g[..., 0] * 65536 + g[..., 1] * 256 + g[..., 2]
    # lit: the rows black at the left edge, clear of their numbers (a list), HOME's selected tile
    lit = np.zeros(m.shape, bool)
    if cols is not None:
        lit[(im[:, 0] == 0).all(1) & (im[:, 200] == 0).all(1)] = True
        for y in range(46, 215):                # (a letter at x 200: its rows are lit when their neighbours are)
            lit[y] |= lit[max(0, y - 14):y].any() and lit[y + 1:y + 15].any() or (im[y, 0] == 0).all() 
    else:
        x0, y0, x1, y1 = box
        lit[y0:y1 + 1, x0:x1 + 1] = True
    for c in np.unique(key[m]):
        for l in (False, True):
            q = m & (key == c) & (lit == l)
            # (a solid colour, not a blended edge: 2 x 2 blocks of it)
            if q.sum() >= 14 and (q[1:, 1:] & q[:-1, 1:] & q[1:, :-1] & q[:-1, :-1]).sum() >= 4:
                out.append((np.median(im[q], axis=0).astype(int), q, l))
    return out


HB = boxes('0', 21)
HBQ = boxes('1', 2)[1]
IC = {n: icon_colours(LI[n], ICONS[n][1], HB[int(n.split()[1])] if n.startswith('HOME') else HBQ if n == 'Question' else None) for n in ICONS}
check('icons: colours found in every icon list, page and lit', sum(len(v) for v in IC.values()) > 120
      and {l for v in IC.values() for _, _, l in v} == {False, True}, sum(len(v) for v in IC.values()))
worst = {}
for t, n, P in par(lambda j: j + (run(ICONS[j[1]][0], SIM_THEME=j[0], **hq(j[1]), **PLAIN),), [(t, n) for t in THEMES for n in ICONS]):
    p = PAL[t]
    for c, q, l in IC[n]:
        on = rgb(p['sel'] if l else p['bg'])
        strong = contrast(c, [0, 0, 0] if l else [255, 255, 255]) >= 2.5
        v = np.median(P[q], axis=0)
        k = float(contrast(v, on))
        # (Casio's own pale fills, with an outline round them, need only be seen)
        need = 2.5 if strong else 1.15
        if l and c[2] > 200 and c[0] < 40:
            need = 1.7                          # (the strong blue inside a light blue outline)
        dull = (v.max() - v.min()) < 28 and strong
        if THM:
            # (any five colours: on a strong mid-bright page no shade of an icon's own colour can stand off both the page
            # and its fill: its outline is then the theme's text)
            need = min(need, 2.2)
            dull = dull and not (k >= 3 and np.abs(v - rgb(p['ink'])).max() <= 40)
        w = worst.setdefault((t, l), [])
        if k < need or dull:
            w.append((round(k, 2), n, c.tolist(), v.astype(int).tolist()))
for (t, l), w in sorted(worst.items()):
    check('icons: %s, %s: every icon\'s colours stand off and stay colours' % (t, 'selected' if l else 'on the page'), not w, (len(w), sorted(w)[:3]))

# --- 6. the busy icon ------------------------------------------------------------------------------------------
def busy(j):
    t, full = j
    d, st = tempfile.mkdtemp(), tempfile.mkdtemp()
    env = dict(SIM_THEME=t, SIM_BUSYSHOT=d, SIM_STORE=st)
    if full:
        env['SIM_FULL'] = '1'
    last = run('BACK OK 1 PLUS 2 EXE SHIFT EXP10 PAUSE=2500', **env)
    fs = sorted(glob.glob(d + '/*.ppm'), key=lambda f: int(os.path.basename(f)[:-4]))
    ims = [np.asarray(Image.open(f).convert('RGB'), dtype=np.int32) for f in fs[:6]]
    shutil.rmtree(d, True)
    shutil.rmtree(st, True)
    return t, full, len(fs), ims, last


# (GAYTHEME, SYRUP: these three's gradient ends further from the bar's middle colour: theme.c fbx)
GAY_END = {'Gay': (0x50, 0x49, 0xCC), 'Gay Dark': (0x2B, 0x2A, 0x70), 'Syrup': (0x8A, 0x52, 0x10)}
# (V200PRIDE: and the flags' last colours; the bar's last two rows are the flag itself there)
FLAG_END = {'Trans': (0x5B, 0xCE, 0xFA), 'Trans Dark': (0x1A, 0x5C, 0x80), 'Lesbian': (0xA3, 0x02, 0x62), 'Lesbian Dark': (0x5C, 0x02, 0x38),
            'Bi': (0x00, 0x38, 0xA8), 'Bi Dark': (0x06, 0x24, 0x68), 'Nonbinary': (0xAC, 0x70, 0xDC), 'Nonbinary Dark': (0x1C, 0x1C, 0x1C),
            'Pride': (0x73, 0x29, 0x82), 'Pride Dark': (0x4C, 0x1C, 0x58)}
GAY_END.update(FLAG_END)
GOLD_END = r'Great Sage by \xe8\x80\xe8\x81'       # (GREATSAGE: the bar's last row is its gold edge)
def end_tol(t): return 72 if t == 'Trans' else 40 if 'Femboy' in t or t in GAY_END else 12      # (Trans: pink to blue in the bar's last quarter)
def bar_end(t): r, g, b = GAY_END.get(t, (0, 0, 0)); return rgb((r >> 3) << 11 | (g >> 2) << 5 | b >> 3) if t in GAY_END else rgb(PAL[t]['bar'])
for t, full, n, ims, last in par(busy, [(t, f) for t in THEMES + ['Light'] for f in (0, 1)]):
    tag = 'busy: %s%s' % (t, ', Full Screen' if full else '')
    if t == 'Light' and not full:
        check(tag + ': the OS\'s own icon (CG100+ draws none)', all((i[4:27, 350:390] == 0).all() for i in ims), n)
        continue
    bar, ink = bar_end(t), rgb(PAL[t]['bar_ink'])
    if not ims:
        check(tag + ': the icon is shown while the capture is saved', False, n)
        continue
    H, Wd = ims[0].shape[:2]                    # (the panel's own 396 x 224)
    fx, fy = (0, 0) if full else ((Wd - 384) // 2, (H - 216) // 2)
    x1 = Wd - fx
    a = ims[0][fy:fy + (21 if t in FLAG_END or t == GOLD_END else 23), x1 - 40:x1]
    ok = between(a, bar, ink, end_tol(t))
    inkpx = (np.abs(a - bar).max(2) > 60).sum()
    yy, xx = np.nonzero(np.abs(a - bar).max(2) > 60)     # (the ring: the four corners round it are bare bar, not a box)
    box = max(int(np.abs(a[y, x] - bar).max()) for y in (yy.min(), yy.max()) for x in (xx.min(), xx.max())) if len(yy) else 999
    check(tag + ': the ring of dots on the bar\'s own colour, no box', ok.mean() > .995 and 25 < inkpx < 420 and box <= max(40, end_tol(t)), (float(ok.mean()), int(inkpx), box))

# (a graph that moves on its own, Dyna Graph's: its last frame has the ring; Prob Sim draws it with the same busy_draw())
GO = 'XTT TOOLS 1 1 NEXTTAB TOOLS 1 1 EXE 3 EXE BACK 2 4 BACK UP OK OK PAUSE=900'
for (t, full), im in zip([(t, f) for t in THEMES + ['Light'] for f in (0, 1)],
                         par(lambda j: run(GO, SIM_THEME=j[0], **dict(Q0, **({'SIM_FULL': '1'} if j[1] else {}))), [(t, f) for t in THEMES + ['Light'] for f in (0, 1)])):
    bar, ink = bar_end(t), rgb(PAL[t]['bar_ink'])
    a = im[1:21 if t in FLAG_END or t == GOLD_END else 23, im.shape[1] - 30:]
    n = int((np.abs(a - bar).max(2) > 60).sum())
    edge = max(int(np.abs(a[y, x] - bar).max()) for y in (0, len(a) - 1) for x in (0, 29))
    check('busy: Dyna Graph: %s%s: the ring at the bar\'s end, on its own colour' % (t, ', Full Screen' if full else ''),
          between(a, bar, ink, end_tol(t)).mean() > .995 and 25 < n < 420 and edge <= 60, (n, edge))
SRCS = {os.path.basename(f): open(f, encoding='latin1').read() for f in glob.glob(os.path.join(HERE, '..', 'src', '*.c'))}
check('busy: one drawing of it (busy.c) for every app', [f for f in sorted(SRCS) if 'psa_busy' in SRCS[f]] == ['busy.c', 'busy_pic.c'])

if THM:
    print('v110polishtest: passed %d of %d' % (passed, total))
    sys.exit(0 if passed == total else 1)

# --- 7. the pictures and the generated files -----------------------------------------------------------------------
ROOT = os.path.join(HERE, '..')
im = np.asarray(Image.open(ROOT + '/assets/xq_icons.png').convert('RGB')).reshape(-1, 3) if os.path.exists(ROOT + '/assets/xq_icons.png') else np.zeros((1, 3), int)
u, cnt = np.unique(im, axis=0, return_counts=True)
main4 = {tuple(c) for c in u[np.argsort(-cnt)[:4]].tolist()}
blues = [c for c in main4 if max(c) - min(c) > 60]
eq = np.unique(np.asarray(Image.open(ROOT + '/assets/dist_icons.png').convert('RGB')).reshape(-1, 3), axis=0).astype(int)
check('art: the added pictures: 84 x 432, 16 colours, black, white and Casio\'s two blues', len(u) == 16 and im.shape[0] == 84 * 432
      and (0, 0, 0) in main4 and (255, 255, 255) in main4 and len(blues) == 2
      and all(np.abs(eq - np.array(c)).max(1).min() <= 8 for c in blues), (len(u), main4))
light = {k: run(v, **Q0) for k, v in {'db': 'SQRT DOWN DOWN DOWN', 'eq': 'RIGHT OK ' + 'DOWN ' * 5, 'dist': 'RIGHT RIGHT OK UP'}.items()}
blue = {k: sorted({tuple(c) for c in v[48:192].reshape(-1, 3).tolist() if c[2] - c[0] > 200}) for k, v in light.items()}
check('art: no icon in the titles\' pure blue (Database, Equation, Distribution)', all((0, 0, 248) not in v for v in blue.values()) and any(blue.values()), blue)
for tool, outs in (('mkxqicons', ['assets/xq_icons.png', 'src/xq_lit.h']), ('iconpal', ['src/icon_cols.h'])):
    if not os.path.exists(ROOT + '/tools/%s.py' % tool):
        check('art: %s.py' % tool, False, 'missing')
        continue
    d = tempfile.mkdtemp()
    for x in ('assets', 'src', 'tools'):
        shutil.copytree(os.path.join(ROOT, x), os.path.join(d, 'cgos', x), ignore=shutil.ignore_patterns('__pycache__'))
    os.makedirs(d + '/cgos/sim', exist_ok=True)
    r = subprocess.run([sys.executable, d + '/cgos/tools/%s.py' % tool], capture_output=True, text=True, cwd=d + '/cgos')
    same = [open(os.path.join(d, 'cgos', o), 'rb').read() == open(os.path.join(ROOT, o), 'rb').read() for o in outs]
    check('art: %s.py makes the committed files' % tool, r.returncode == 0 and all(same), (r.returncode, same, r.stderr[-200:]))
    shutil.rmtree(d, True)
fc = open(ROOT + '/../lib/files.c').read()
check('src: the OS\'s own hourglass is held only for CG100+\'s own call, on the OS it is known on', '0xFD801B24' in fc and 'cg_file_busy' in fc
      and re.search(r'memcmp\([^;]*0x80020020', fc) is not None)

# (Casio's panel, OS 02.20: its frame solid all the way; ours had white nicks in the right side of the ask popup and no
# lower right corner on a list over a tab bar)
b = LP['Exit CG100+'][1]
check('panels: Exit CG100+: the frame has no nicks', (b[44:150, 354:357] == 0).all() and (b[44:150, 27:29] == 0).all())
CORNER = {195: '.......#########', 196: '......#####.####', 199: '################'}     # (columns 346-361, the calculator's own frame)
for nm, k in (('Trig Solve Tools', 'RIGHT OK DOWN DOWN DOWN EXE TOOLS'), ('Calculate Tools', '1 TOOLS')):
    b = run(k, **Q0)
    got = {y: ''.join('#' if b[y, x].max() < 16 else '.' for x in range(346, 358)) for y in CORNER}
    check('panels: %s: the lower right corner is Casio\'s' % nm, all(got[y] == CORNER[y][:12] for y in CORNER), got)

# --- 8. photos -------------------------------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as st:
    os.makedirs(st + '/My files')
    p = np.zeros((189, 336, 3), np.uint8)
    p[:] = (88, 148, 208)
    p[40:150, 80:250] = (232, 200, 56)
    p[60:90, 100:140] = (0, 0, 0)
    p[60:90, 150:190] = (255, 255, 255)
    p[100:140, 100:240] = (200, 40, 40)
    Image.fromarray(p).save(st + '/My files/Sun.png')
    keys = 'BACK SQRT DOWN DOWN OK OK'
    ref = run(keys, SIM_STORE=st)
    pic = (slice(30, 210), slice(30, 350))
    check('photos: Light: the picture is shown', len(np.unique(ref[pic].reshape(-1, 3), axis=0)) >= 5)
    for t, im in zip(THEMES, par(lambda t: run(keys, SIM_STORE=st, SIM_THEME=t), THEMES)):
        check('photos: %s: a picture in My files keeps its own colours' % t, (im[pic] == ref[pic]).all(), int((im[pic] != ref[pic]).any(2).sum()))
ref = run('SQRT OK OK', **Q0)[24:52, 200:380]
# (CASIO's photos are in the OS image: without it there is none to look at, in any theme)
photo = len(np.unique(ref[:9].reshape(-1, 3), axis=0)) > 8 or not ref_index.skip('the photos of the elements', len(THEMES))
for t, im in zip(THEMES if photo else (), par(lambda t: run('SQRT OK OK TOOLS', SIM_THEME=t, **Q0), THEMES)):
    a = im[24:33, 200:380].reshape(-1, 3).astype(float)
    r = ref[:9].reshape(-1, 3).astype(float)
    # (dimmed: brighter pixels stay the brighter: the photo's light and dark, not turned over)
    c = np.corrcoef(lum(a), lum(r))[0, 1]
    check('photos: %s: an element\'s photo behind Tools is itself, dimmed' % t, c > .9, round(float(c), 3))

# --- 9. the new screens --------------------------------------------------------------------------------------------
FR = {'eq-added': ('RIGHT OK ' + 'DOWN ' * 5, {}), 'eq-added2': ('RIGHT OK ' + 'DOWN ' * 9, {}), 'dist-added': ('RIGHT RIGHT OK UP', {}),
      'dist-added2': ('RIGHT RIGHT OK UP UP', {}), 'database': ('SQRT DOWN DOWN', {}), 'database2': ('SQRT DOWN DOWN DOWN', {}),
      'app-coming': ('RIGHT ' * 20 + 'OK', {}), 'exit': ('TOOLS', {}), 'draw-graph': (GT + ' DOWN', {}), 'execute': ('RIGHT RIGHT OK OK UP', {})}
J = [(n + ('' if t == 'Light' else '-' + t.lower().replace(' ', '')), k, dict(e, SIM_THEME=t)) for n, (k, e) in FR.items() for t in ('Light', 'Dark', 'OLED', 'Femboy Dark')]
J += [('eq-added-full', FR['eq-added'][0], {'SIM_FULL': '1'}), ('app-coming-full', FR['app-coming'][0], {'SIM_FULL': '1'}),
      ('exit-full-dark', 'TOOLS', {'SIM_FULL': '1', 'SIM_THEME': 'Dark'})]
os.makedirs(REF, exist_ok=True)
for n, im in zip([j[0] for j in J], par(lambda j: run(j[1], **dict(Q0, **j[2])), J)):
    f = '%s/%s.png' % (REF, n)
    if UPDATE:
        Image.fromarray(im.astype(np.uint8)).save(f, optimize=True)
    ref = np.asarray(Image.open(f).convert('RGB'), dtype=np.int32) if os.path.exists(f) else None
    d = (np.abs(im - ref).sum(2) > 24).sum() if ref is not None and ref.shape == im.shape else -1
    check('frame ' + n, d == 0, '%d pixels differ' % d)
print('v110polishtest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)