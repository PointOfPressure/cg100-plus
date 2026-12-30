#!/usr/bin/env python3
r"""V103THEME (Sayer, 20 Dec 18:01: "database periodic table looks like shit with themes and some of the buttons
are broken, overall rendering of stuff and themes in new places is fucked, database area has white clipping
edges; also we need an oled mode, also lots of dark themes have clipping white dot issues on boxes and
selection for apps").
    tests/v103themetest.py [-v]        THEME_SIM=<sim> runs it on another simulator (main's: the old code)
Every dark palette (page darker than its ink: Dark, Casio Unlocked, Midnight, ..., OLED) on every screen below
(HOME, Database, the Periodic Table and its zoom, series, search, store and detail screens, Physical
Constants, My files, Spreadsheet, Prob Sim's six activities with their results and animations, Solve a
Question, the tour, the crash screen, Version and Licence, Calculate's Tools, Settings, the Theme picker):
 1. Periodic Table: nothing on it is taken for a lit row (no pixel of the selection colour on the table, its
    zoom or a series), its page is dark, and every text / tile edge keeps its contrast (>= Casio's own or 4.5).
 2. Popups: every pixel of a popup's panel that is white in Light is the theme's page (no selection-colour
    strip, no white wedge over a tab bar), and the dimmed screen behind it has no selection colour.
 3. Lit boxes: no stray light pixel on the edge of a lit box (a pixel touching both the lit colour and the
    page is no lighter than both: HOME's lit tile's corners, popups' rows, chips).
 4. Clipping: no white strip left inside a lit row (Database in Full Screen) or on the page's edge.
 5. Text: the simulator's own readability check (SIM_THEMECHECK) finds no unreadable pair on these screens.
 6. OLED: a palette at the end of the list (saved numbers keep their themes), page, bars, popups and bezel pure
    black, soft white text, a lit colour apart from Casio Unlocked's and Neon's; listed by the Theme picker
    and found by HOME's search for "oled" and "black"; its bars keep a thin rule to the page.
 7. Light: no theme mark is left in a Light frame (every Light frame is Casio's own: the suites check them).
 8. Keys ("some of the buttons are broken"): every Database key path of tests/v1db_ref/cases.json (the table,
    zoom, series, search, store, detail and their Tools, from many elements; Physical Constants) draws the
    real OS's frame with CG100+ on in Light, in Dark and in OLED (the frame in Casio's colours,
    SIM_THEMECHECK), and with Question off HOME (the other HOME layout).
Prints 'passed N of M'."""
import io, multiprocessing, os, re, subprocess, sys, tempfile, shutil, colorsys
import scratch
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
    e.update(SIM_APP='os', SIM_RAD='1', SIM_LOWER='0')
    e.update(extra)
    return e


def run(keys, extra=None, store=None):
    e = env_for(extra or {})
    tmp = None
    if store is not None:
        tmp = tempfile.mkdtemp()
        if store:
            shutil.copytree(store, tmp, dirs_exist_ok=True)
        e['SIM_STORE'] = tmp
    try:
        p = subprocess.run([SIM] + keys, capture_output=True, timeout=300, env=e)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    try:
        im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB'), dtype=np.int32)
    except Exception:
        im = None
    return im, p.stderr.decode('latin-1')


# --- the palettes ------------------------------------------------------------------------------------
pal = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=env_for({})).stdout
PAL = {}
ORDER = []
for l in pal.splitlines():
    if l.startswith('PAL '):
        n, name, rest = l[4:].split('|')
        PAL[name] = {k: int(v, 16) for k, v in (x.split('=') for x in rest.split())}
        ORDER.append(name)


def rgb(c):
    r, g, b = c >> 11, (c >> 5) & 63, c & 31
    return np.array([r << 3, g << 2, b << 3])     # as the simulator writes its PPM


def lin(v):
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


LIN = lin(np.arange(256))


def lum(a):
    a = np.asarray(a)
    l = LIN[a] if a.dtype.kind in 'iu' else lin(a.astype(np.float64))
    return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]


def cr(x, y):
    hi, lo = np.maximum(x, y), np.minimum(x, y)
    return (hi + 0.05) / (lo + 0.05)


DARK = [n for n in ORDER if lum(rgb(PAL[n]['bg'])) < lum(rgb(PAL[n]['ink']))]

# --- the screens -------------------------------------------------------------------------------------
W = lambda ms: 'wait=%d' % ms
PT = ['SQRT']                 # HOME's Periodic Table (the constants are in CATALOG, My Files in eActivity)
FILES = tempfile.mkdtemp()


def my_files_store():
    m = os.path.join(FILES, 'My files')
    os.makedirs(m)
    im = Image.new('RGB', (320, 240), (250, 250, 245))
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 300, 80], fill=(30, 60, 160))
    d.ellipse([40, 100, 160, 220], fill=(200, 40, 40))
    im.save(os.path.join(m, 'Board photo.jpg'), quality=90)
    open(os.path.join(m, 'notes.txt'), 'w').write('Notes\nline two\n')
    open(os.path.join(m, 'data.csv'), 'w').write('x,y\n1,2\n3,4\n')
    return FILES


my_files_store()
MY = ['CATALOG', '7', 'MINUS', 'DOT', 'EXP', 'COS', 'RPAR', 'SQUARE', 'MUL', 'EXE']      # HOME's search: MY FILES (no EACT.g3a in the store)
SC = ['OK', 'CATALOG', 'XTT']
# name: (keys, extra env, store (None: none, '': empty, path), kinds)  kinds: pt = the table (no popup), pop = a popup is up
S = {
    'home': (['wait=100'], {}, None, ''),
    'home_p2': (['PGDOWN'], {}, None, ''),
    'home_p3': (['PGDOWN', 'PGDOWN'], {}, None, ''),
    'home_us': (['wait=100'], {'SIM_HOMEQ': '0'}, None, ''),
    'pt': (PT, {}, None, 'pt'),
    'pt_full': (PT, {'SIM_FULL': '1'}, None, 'pt full'),
    'pt_move': (PT + ['RIGHT'] * 30, {}, None, 'pt'),
    'pt_lstar': (PT + ['DOWN'] * 5 + ['RIGHT', 'RIGHT'], {}, None, 'pt'),
    'pt_la': (PT + ['DOWN'] * 5 + ['RIGHT', 'RIGHT', 'OK'], {}, None, 'pt'),
    'pt_zoom': (PT + ['PLUS'], {}, None, 'pt'),
    'pt_zoom_far': (PT + ['PLUS'] + ['RIGHT'] * 40, {}, None, 'pt'),
    'pt_zoom_lan': (PT + ['PLUS'] + ['DOWN'] * 5 + ['RIGHT', 'RIGHT', 'OK'], {}, None, 'pt'),
    'pt_series': (PT + ['TOOLS', '1', '1'], {}, None, 'pt'),
    'pt_series6': (PT + ['TOOLS', '1', '6'], {}, None, 'pt'),
    'pt_tools': (PT + ['TOOLS'], {}, None, 'pop'),
    'pt_tools_series': (PT + ['TOOLS', '1'], {}, None, 'pop'),
    'pt_search': (PT + ['TOOLS', '5'], {}, None, 'pop'),
    'pt_search_name': (PT + ['TOOLS', '5', '1'], {}, None, 'pop'),
    'pt_search_no': (PT + ['TOOLS', '5', '3'], {}, None, 'pop'),
    'pt_store': (PT + ['TOOLS', '3'], {}, None, 'pop'),
    'pt_init': (PT + ['TOOLS', '4'], {}, None, 'pop'),
    'pt_detail': (PT + ['OK'], {}, None, 'photo'),
    'pt_detail_full': (PT + ['OK'], {'SIM_FULL': '1'}, None, 'full photo'),
    'pt_detail_fe': (PT + ['RIGHT'] * 25 + ['OK'], {}, None, 'photo'),
    'pt_detail_tools': (PT + ['OK', 'TOOLS'], {}, None, 'pop photo'),
    'pt_detail_edit': (PT + ['OK', 'TOOLS', '1'], {}, None, 'photo'),
    'consts': (SC, {}, None, 'pop'),
    'consts_list': (SC + ['OK'], {}, None, 'pop'),
    'consts_list_full': (SC + ['OK'], {'SIM_FULL': '1'}, None, 'pop'),
    'myfiles_empty': (MY, {}, '', ''),
    'myfiles_list': (MY, {}, FILES, ''),
    'myfiles_list_full': (MY, {'SIM_FULL': '1'}, FILES, 'full'),
    'myfiles_photo': (MY + ['OK'], {}, FILES, 'photo'),
    'myfiles_text': (MY + ['DOWN', 'DOWN', 'OK'], {}, FILES, ''),
    'myfiles_csv': (MY + ['DOWN', 'OK'], {}, FILES, ''),
    'myfiles_tools': (MY + ['TOOLS'], {}, FILES, 'pop'),
    'myfiles_add': (MY + ['OK'], {'SIM_USB': '-1'}, '', 'pop'),
    'sheet': (['FRAC'], {}, None, ''),
    'sheet_typed': (['FRAC', '1', 'EXE', '2', 'EXE', 'DOWN', 'RIGHT'], {}, None, ''),
    'sheet_tools': (['FRAC', 'TOOLS'], {}, None, 'pop'),
    'sheet_setup': (['FRAC', 'NEXTTAB'], {}, None, ''),
    'sheet_stats': (['FRAC', 'NEXTTAB', 'OK'], {}, None, ''),
    'sheet_setup_pop': (['FRAC', 'TOOLS', '1'], {}, None, ''),
    'calc_tools': (['1', 'TOOLS'], {}, None, 'pop'),
    'calc_hist': (['1', '1', 'PLUS', '2', 'EXE', 'UP'], {}, None, ''),
    'ps_menu': (['SIN', W(800)], {}, None, ''),
    'ps_menu_low': (['SIN', W(800), 'UP'], {}, None, ''),
    'ps_tools': (['SIN', W(800), 'OK', W(500), 'TOOLS'], {}, None, 'pop'),
}
for i, n in enumerate(('coin', 'dice', 'spin', 'marble', 'card', 'random')):
    down = ['DOWN'] * i
    S['ps_%s' % n] = (['SIN', W(800)] + down + ['OK', W(500)], {}, None, '')
    S['ps_%s_res' % n] = (['SIN', W(800)] + down + ['OK', '1', '0', 'EXE', 'NEXTTAB', W(4000)], {}, None, '')
S['ps_coin_anim'] = (['SIN', 'OK', 'NEXTTAB', 'PAUSE=320'], {}, None, '')
S['ps_dice_anim'] = (['SIN', 'DOWN', 'OK', 'NEXTTAB', 'PAUSE=470'], {}, None, '')
S['ps_card_anim'] = (['SIN', 'UP', 'UP', 'OK', 'NEXTTAB', 'PAUSE=710'], {}, None, '')
S['ps_marble_anim'] = (['SIN', 'DOWN', 'DOWN', 'DOWN', 'OK', 'NEXTTAB', 'PAUSE=590'], {}, None, '')
S['ps_res_tools'] = (['SIN', W(800), 'OK', '1', '0', 'EXE', 'NEXTTAB', W(4000), 'TOOLS'], {}, None, 'pop')
S['ps_trace'] = (['SIN', W(800), 'OK', '1', '0', 'EXE', 'NEXTTAB', W(4000), 'TOOLS', '5'], {}, None, '')
S.update({
    'question': (['ALPHA', '7'], {}, None, ''),
    'question_typed': (['ALPHA', '7', 'ALPHA', 'MUL'], {}, None, 'pop'),     # (its search: S)
    'tour1': (['wait=100'], {'SIM_ONBOARD': '1'}, '', ''),
    'tour3': (['RIGHT', 'RIGHT'], {'SIM_ONBOARD': '1'}, '', ''),
    'tour6': (['RIGHT'] * 6, {'SIM_ONBOARD': '1'}, '', ''),
    'crash': (['OK', '1', 'PLUS', '2', 'EXE', 'CRASH'], {}, '', ''),
    'crash_after': (['OK', '1', 'PLUS', '2', 'EXE', 'CRASH', 'RESTART'], {}, '', ''),
    'system': (['TAN'], {}, None, ''),
    'version': (['TAN', 'DOWN', 'OK'], {}, None, ''),
    'licence': (['TAN', 'DOWN', 'OK', 'TOOLS', '2'], {}, None, ''),
    'cgplus': (['TAN'] + ['DOWN'] * 4 + ['EXE', 'DOWN'], {}, None, ''),
    'picker': (['TAN'] + ['DOWN'] * 4 + ['EXE', 'DOWN'] + ['OK'], {}, None, ''),
    'search_theme': (['CATALOG', 'DIV', 'SIN', 'SQUARE', '7', 'SQUARE'], {}, None, 'pop'),
})

# --- render ------------------------------------------------------------------------------------------
jobs = [(n, t) for n in S for t in ['Light'] + DARK]


def render(j):
    n, t = j
    keys, extra, store, kinds = S[n]
    if t == 'Light': return j, run(keys, dict(extra, SIM_THEME=t), store)[0], ''
    fd, path = tempfile.mkstemp()
    os.close(fd)
    im, err = run(keys, dict(extra, SIM_THEME=t, SIM_THEMECHECK='2', SIM_THEMELOG=path), store)      # (V210GHFAST: one run for the frame and the check)
    log = open(path).read()
    os.unlink(path)
    return j, im, log


with ThreadPoolExecutor(os.cpu_count() or 8) as ex:
    R = {j: (im, log) for j, im, log in ex.map(render, jobs)}
shutil.rmtree(FILES, ignore_errors=True)


def near(im, c, tol=0):
    r, g, b = rgb(c)                   # (channel by channel: numpy is slow along an axis of three)
    return (np.abs(im[..., 0] - r) <= tol) & (np.abs(im[..., 1] - g) <= tol) & (np.abs(im[..., 2] - b) <= tol)


def all3(m):
    return m[..., 0] & m[..., 1] & m[..., 2]


def neighbours(mask, diag=True):
    """pixels with a neighbour in mask (8- or 4-neighbourhood)"""
    p = np.pad(mask, 1)
    out = np.zeros_like(mask)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if (dy or dx) and (diag or not (dy and dx)):
                out |= p[1 + dy:1 + dy + mask.shape[0], 1 + dx:1 + dx + mask.shape[1]]
    return out


def dilate(mask, r):
    out = mask.copy()
    for _ in range(r):
        out = out | neighbours(out)
    return out


def white_inside(L):
    """Light pixels white with their four neighbours white (rows below the status bar): a page's or a
    popup's inside, never dimmed (the dots are every other pixel) nor thin text"""
    w = all3(L >= 240)
    m = w.copy()
    m[1:, :] &= w[:-1, :]; m[:-1, :] &= w[1:, :]; m[:, 1:] &= w[:, :-1]; m[:, :-1] &= w[:, 1:]
    m[:24, :] = False
    m[-1, :] = False
    return m


KINDS = ('pt_lit', 'pt_page', 'pt_contrast', 'pop_body', 'pop_behind', 'edge', 'clip', 'text', 'light_tags')


def judge(n):
    """what is wrong on that screen, in all themes: ({kind: [...]}, [what did not run])"""
    kinds, bad, missing = S[n][3], {k: [] for k in KINDS}, []
    L, _ = R[(n, 'Light')]
    if L is None: return bad, [n]
    tags = sum(int(near(L, c).sum()) for c in (0x0040, 0x0060, 0xff9f, 0x0080, 0x00a0, 0x00c0, 0xfebf))
    if tags and 'photo' not in kinds.split():     # (an element's photo has every colour)
        bad['light_tags'].append('%s %d' % (n, tags))
    inside = white_inside(L)
    for t in DARK:
        im, log = R[(n, t)]
        if im is None:
            missing.append('%s/%s' % (n, t))
            continue
        p = PAL[t]
        sel, bg, ink = rgb(p['sel']), rgb(p['bg']), rgb(p['ink'])
        is_sel = near(im, p['sel'], 2)
        is_bg = near(im, p['bg'], 2)
        same = all3(im == L)            # a picture in its own colours (a photo, a theme card)
        tag = '%s / %s' % (t, n)
        if 'pt' in kinds.split():
            area = slice(24, 191)
            k = int(is_sel[area].sum())
            if k:
                bad['pt_lit'].append('%s: %d px' % (tag, k))
            Lb = all3(L[area] <= 8)     # Casio's black page
            pl = lum(im[area][Lb])
            if pl.size and np.median(pl) > 0.2:
                bad['pt_page'].append('%s: page lum %.2f' % (tag, np.median(pl)))
            # every edge between Casio's white or black and another colour keeps its contrast
            a, b = L[area, :-1], L[area, 1:]
            A, B = im[area, :-1], im[area, 1:]
            ext = lambda x: all3(x >= 240) | all3(x <= 8)
            diff = np.any(np.abs(a - b) > 24, axis=-1) & (ext(a) | ext(b))
            cl = cr(lum(a), lum(b))
            ct = cr(lum(A), lum(B))
            # text (Casio's white on a tile or the page): its own contrast or 4.5; a tile's edge on the
            # black page (a shape): Casio's 3:1 or near it
            text = all3(a >= 240) | all3(b >= 240)
            need = np.where(text, np.minimum(cl, 4.5) - 0.15, np.minimum(cl, 3) - 0.4)
            weak = diff & (cl >= 3) & (ct < need)
            if weak.sum():
                ys, xs = np.nonzero(weak)
                bad['pt_contrast'].append('%s: %d edges, worst %.2f (Casio %.2f) at %d,%d' % (
                    tag, weak.sum(), ct[weak].min(), cl[weak][ct[weak].argmin()], xs[0], ys[0] + 24))
        if 'pop' in kinds.split():
            # (a badge's white on a popup's lit row is the lit row's text)
            on_row = near(im, p['sel_ink'], 2) & dilate(is_sel, 8)
            body = inside & ~same & ~on_row
            wrong = body & ~is_bg
            if p.get('ex') and t.endswith('Dark'):  # (its popups' own heart and sparkle, 7 x 7 in the panel's top corners)
                ys, xs = np.nonzero(inside)
                if len(ys):
                    top = ys.min()
                    wrong[top:top + 16, xs.min():xs.min() + 20] = wrong[top:top + 16, xs.max() - 20:xs.max() + 1] = False
            if wrong.sum():
                ys, xs = np.nonzero(wrong)
                bad['pop_body'].append('%s: %d px not the page, e.g. %d,%d %s' % (tag, wrong.sum(), xs[0], ys[0], im[ys[0], xs[0]].tolist()))
            ys, xs = np.nonzero(inside)
            if ys.size:
                box = np.zeros_like(inside)
                box[max(ys.min() - 6, 0):ys.max() + 7, max(xs.min() - 6, 0):xs.max() + 7] = True
                behind = ~box
                behind[:24, :] = False
                k = int((behind & is_sel).sum())
                if k > (n == 'question_typed'):     # (one softened pixel of a type's picture has the lit colour in Ocean and Forest)
                    yy, xx = np.nonzero(behind & is_sel)
                    bad['pop_behind'].append('%s: %d px of the lit colour behind, e.g. %d,%d' % (tag, k, xx[0], yy[0]))
        # 3. a pixel touching both the lit colour and the page is no lighter than both
        edge = neighbours(is_sel) & neighbours(is_bg) & ~is_sel & ~is_bg & ~same
        lim = max(float(lum(sel)), float(lum(bg))) + 0.03
        stray = edge & (lum(im) > lim) & ~near(im, p['sel_ink'], 2) & ~near(im, p['ink'], 2)
        stray &= L.max(axis=-1) - L.min(axis=-1) <= 60      # (V110POLISH: a lit icon's own colour in Casio's picture is no fringe)
        if tag.split(' / ')[0].rsplit(' ', 1)[0] in ('Trans', 'Lesbian', 'Bi', 'Nonbinary', 'Pride'):
            stray[20:24] = stray[190:196] = False         # (V200PRIDE: the bars' edge is the flag, its stripe beside a stripe the lit row's colour)
        if tag.startswith('Great Sage'):
            stray &= ~near(im, 0xD567, 2)                  # (GREATSAGE: a lit box has a gold edge: greatsage.h SAGE_TRIM)
        if stray.sum():
            ys, xs = np.nonzero(stray)
            bad['edge'].append('%s: %d px, e.g. %d,%d %s' % (tag, stray.sum(), xs[0], ys[0], im[ys[0], xs[0]].tolist()))
        # 4. a lit row with a light strip through it: in each lit row (rows with >= 60 px of the lit
        # colour, 12 or more of them together) no column inside its span is light on most of its rows
        # (text and badges on the row are light on a few)
        if 'full' in kinds.split() or n.startswith('db'):
            # (V103THEME2: lighter than the lit row too: Blueprint's and High Contrast Dark's lit rows are light)
            light = (lum(im) > max(0.5, float(lum(rgb(p['sel']))) + 0.1)) & ~same & ~is_sel
            rows = [y for y in range(24, im.shape[0]) if is_sel[y].sum() >= 60]
            groups, g = [], []
            for y in rows:
                if g and y != g[-1] + 1:
                    groups.append(g); g = []
                g.append(y)
            if g:
                groups.append(g)
            for g in groups:
                if len(g) < 12:
                    continue
                xs = np.nonzero(is_sel[g].any(axis=0))[0]
                # (GREATSAGE: its first and last row are the gold edge, not the lit colour, and count as the row's height as in any theme)
                frac = light[g][:, xs.min():xs.max() + 1].sum(axis=0) / (len(g) + 2 * tag.startswith('Great Sage'))
                if frac.max() >= 0.8:
                    bad['clip'].append('%s: rows %d-%d: column %d light on %.0f%% of the lit row' % (tag, g[0], g[-1], xs.min() + frac.argmax(), 100 * frac.max()))
        # (question: 7 softened pixels where Tangent and Normal's orange line crosses its blue curve join the curve in Ocean and Forest;
        # 2 where Area Between's line meets its curve in Femboy (Gay) Dark)
        if log.strip() and not (n == 'question' and re.search(r'pairs=[1-7] worst edge (4b54/037d|f2a0/bac7)', log)):
            bad['text'].append('%s: %s' % (tag, log.strip().splitlines()[0][:160]))
    return bad, missing


bad, missing = {k: [] for k in KINDS}, []
# (V210GHFAST: minutes of arithmetic for one processor. In processes that have the pictures from this one)
with multiprocessing.get_context('fork').Pool(os.cpu_count() or 4) as pool:
    for b, m in pool.imap(judge, S, 1):
        missing += m
        for k in KINDS: bad[k] += b[k]

if os.environ.get('V103_DUMP'):
    import json
    json.dump(bad, open(os.environ['V103_DUMP'], 'w'), indent=1)
check('every screen ran in every theme', not missing, ' '.join(missing[:10]))
for k, what in (('pt_lit', '1. Periodic Table: nothing taken for a lit row'),
                ('pt_page', '1. Periodic Table: the page is dark in a dark theme'),
                ('pt_contrast', '1. Periodic Table: text and tiles keep their contrast'),
                ('pop_body', '2. popups: the panel is the page (no strip, no wedge)'),
                ('pop_behind', '2. popups: no lit colour in the dimmed screen behind'),
                ('edge', '3. lit boxes: no stray light pixel on their edges'),
                ('clip', '4. no light strip inside a lit row'),
                ('text', '5. text readable (SIM_THEMECHECK)'),
                ('light_tags', '7. Light frames carry no theme mark')):
    v = bad[k]
    check(what, not v, '%d: %s' % (len(v), ' | '.join(v[:4])) if v else '')
# per screen, so a count shows what got better or worse
for n in S:
    fails = [k for k, v in bad.items() if any(x.split(':')[0].endswith('/ ' + n) or x.split(' ')[0] == n for x in v)]
    check('screen %s: clean in every dark theme' % n, not fails, ','.join(fails))

# 4. a popup with its whole frame where no tab bar is under it: Casio's list popup picture was measured
# over a tab bar and carries a piece of the tab at its foot (a black run across row 200, Light too)
im = R[('myfiles_tools', 'Light')][0]
if im is not None:
    # the longest black run at its foot is its bottom edge: it reaches the right side (the tab's piece
    # stops at its slant, x 302)
    best = (0, 0, 0)
    for y in range(190, 216):
        blk = (im[y, :, :].sum(axis=1) < 150).astype(int)
        cur = 0
        for x, v in enumerate(blk):
            cur = cur + 1 if v else 0
            if cur > best[0]:
                best = (cur, x, y)
    check('4. My files\' Tools popup: its whole frame, no piece of a tab bar at its foot', best[1] >= 340,
          'its foot\'s black edge ends at x %d (row %d)' % (best[1], best[2]))

# --- 8. the tab bar goes to the last row (V110FIXES, Sayer 21 Dec: "a white line under the Vector tab") -----
# Casio's own bar ends one row early, on a page that is white. In a theme (and in Full Screen, Light too) no run
# of 8 or more columns of the last row may be another colour than the bar or tab four rows above it.
TABBED = {'Calculate': ['1'], 'Equation': ['2'], 'Solver': '2 DOWN DOWN DOWN EXE'.split(), 'Distribution': ['3'],
          'Statistics': ['4'], 'Graph&Table': ['5'], 'Graph': '5 XTT SQUARE EXE NEXTTAB EXE'.split(),
          'Table': '5 XTT SQUARE EXE NEXTTAB NEXTTAB EXE'.split(), 'Num Ineq': ['6'], 'Recursion': ['7'],
          'Calculate, second tab': ['1', 'NEXTTAB']}


def last_row(j):
    app, t, full = j
    im, _ = run(TABBED[app], dict({'SIM_FULL': '1'} if full else {}, **({'SIM_THEME': t} if t != 'Light' else {})))
    if im is None: return j, 999
    a, b = im[-1].astype(int), im[-5].astype(int)
    best = cur = 0
    for v in np.abs(a - b).max(axis=1) > 48:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return j, best


with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as ex:
    LR = dict(ex.map(last_row, [(a, t, f) for a in TABBED for t in ORDER for f in (0, 1) if t != 'Light' or f]))
for a in TABBED:
    v = ['%s%s: %d px' % (t, ' (Full Screen)' if f else '', n) for (b, t, f), n in LR.items() if b == a and n >= 8]
    check('8. %s: the tab bar goes to the last row, every theme, Full Screen on and off' % a, not v, '%d: %s' % (len(v), ' | '.join(v[:4])))

# ... and behind a popup the dimmed bar and its tab stay dark in a dark theme (they went pale: the bar in Casio's
# frame, the active tab in both), light only where the tabs' names are
dk8 = [t for t in ORDER if lum(rgb(PAL[t]['bg'])) < 0.2]
def tab8(j, keys):
    return float(np.median(lum(run([j[1]] + keys, dict({'SIM_FULL': '1'} if j[2] else {}, SIM_THEME=j[0]))[0][-3, 40:180])))


# (V200DIM: what is behind is the screen as it was, with half its light: Blueprint's active tab is light, so half of that)
with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as ex:
    v = ['%s%s %s: %.2f' % r[:4] for r in ex.map(lambda j: (j[0], ' (Full Screen)' if j[2] else '', j[1], tab8(j, ['TOOLS']), tab8(j, [])),
        [(t, a, f) for t in dk8 for a in ('1', '4', '5') for f in (0, 1)]) if r[3] > max(0.2, 0.55 * r[4])]
check('8. behind a popup the active tab is dark in every dark theme (%d)' % len(dk8), dk8 and not v, '%d: %s' % (len(v), ' | '.join(v[:4])))

# --- 6. OLED ------------------------------------------------------------------------------------------
check('6. OLED is a palette', 'OLED' in PAL)
if 'OLED' in PAL:
    o = PAL['OLED']
    check('6. OLED is after every theme before it, at 22 (the saved number of each theme is kept)', ORDER.index('OLED') == 22 and ORDER.index('Slate') == 21, str(ORDER.index('OLED')))
    check('6. OLED: page, bars, dim and bezel pure black', all(o[k] == 0 for k in ('bg', 'bar', 'dim', 'bezel')))
    ink = rgb(o['ink'])
    check('6. OLED: soft white text (not pure white, >= 12:1 on black)', ink.min() >= 200 and o['ink'] != 0xffff and cr(lum(ink), 0) >= 12)
    hue = lambda c: colorsys.rgb_to_hsv(*(rgb(c) / 255.0))[0] * 360
    hd = lambda a, b: min(abs(a - b), 360 - abs(a - b))
    h = hue(o['sel'])
    check('6. OLED: its lit colour is apart from Casio Unlocked\'s red and Neon\'s pink (hue > 60 degrees)',
          hd(h, hue(PAL['Casio Unlocked']['sel'])) > 60 and hd(h, hue(PAL['Neon']['sel'])) > 60, '%.0f' % h)
    check('6. OLED: lit row text readable (>= 4.5)', cr(lum(rgb(o['sel_ink'])), lum(rgb(o['sel']))) >= 4.5)
    im, _ = run(['wait=100'], {'SIM_THEME': 'OLED', 'SIM_PANEL': '1'})
    check('6. OLED: HOME\'s page and the bezel round it pure black', im is not None and np.all(im[0, 0] == 0) and np.all(im[120, 200] == 0))
    im, _ = run(['FRAC'], {'SIM_THEME': 'OLED'})
    if im is not None:
        r22, r23, r192 = im[22], im[24], im[192]
        check('6. OLED: the status bar keeps a thin rule to the page', np.any(lum(r22) > 0.02) and np.all(lum(im[10, 300:380]) < 0.02))
        check('6. OLED: the tab bar keeps a thin rule to the page', np.any(lum(im[193]) > 0.02))
    # the picker lists it; HOME's search finds it
    # (V103THEME2: the picker is one list, light themes, dark ones, then the Femboys: down to OLED's row)
    dk = lambda n: lum(rgb(PAL[n]['bg'])) < lum(rgb(PAL[n]['ink']))
    pick = [n for n in ORDER if not PAL[n].get('ex') and not dk(n)] + [n for n in ORDER if not PAL[n].get('ex') and dk(n)] \
        + [n for n in ORDER if PAL[n].get('ex')]
    _, log = run(['TAN'] + ['DOWN'] * 4 + ['EXE', 'DOWN'] + ['OK'] + ['DOWN'] * pick.index('OLED'), {'SIM_TEXTLOG': '1'})
    check('6. the Theme picker lists OLED', re.search(r'TEXT \d+ \d+ OLED$', log, re.M) is not None)
    for word, keys in (('oled', ['9', 'RPAR', 'SQUARE', 'POW']), ('black', ['FRAC', 'RPAR', 'XTT', 'SQRT', 'LPAR'])):
        _, log = run(['CATALOG'] + keys, {'SIM_TEXTLOG': '1'})
        last = log[log.rfind('KEY '):]
        check('6. HOME\'s search for "%s" lists Theme' % word, re.search(r'TEXT \d+ \d+ Theme', last) is not None)

# --- 8. Keys -----------------------------------------------------------------------------------------
# A theme only recolours the frame: every key does what the OS does in every theme. The frame in Casio's
# colours against the OS's (v1dbtest's references); "top" is Database's own menu (CG100+'s My files row),
# and a photo's near-black pixels can be a theme mark's colour (left out: they are shown as they are).
sys.path.insert(0, HERE)
from conform import strip_keep          # noqa: E402
import json                             # noqa: E402
REF = os.path.join(HERE, 'v1db_ref')
# (with the + on the Periodic Table is an app of its own: Database's keys without its first OK. The constants are in
#  CATALOG then, so Casio's pages of them are only there with the + off: v1dbtest)
CASES = {n: dict(c, keys=['SQRT'] + c['keys'][2:]) for n, c in json.load(open(os.path.join(REF, 'cases.json'))).items()
         if c['keys'][:2] == ['SQRT', 'OK']}
MARKS = (8, 12, 16, 20, 24)               # (0, that, 0)


def keys_case(j):
    n, how = j
    extra = {'SIM_THEME': how, 'SIM_THEMECHECK': '1'} if how in ('Dark', 'OLED') else {}
    if how == 'noq':
        extra['SIM_HOMEQ'] = '0'
    im, _ = run(CASES[n]['keys'], extra)
    ref = np.asarray(Image.open(os.path.join(REF, CASES[n]['ref'])).convert('RGB'), dtype=np.int32)
    if im is None or im.shape != ref.shape:
        return n, how, -1
    off = np.abs(im - ref).sum(-1) > 48
    if how in ('Dark', 'OLED'):
        off &= ~((ref[..., 0] == 0) & (ref[..., 2] == 0) & np.isin(ref[..., 1], MARKS))
        if n == 's_no_bad': off[168] = False      # (V200DIM: the shadow's last row, not in the OS's picture)
    keep = np.fromiter(strip_keep(im.size), dtype=np.int64)
    return n, how, int(off.reshape(-1)[keep // 3].sum())


with ThreadPoolExecutor(os.cpu_count() or 8) as ex:
    K = list(ex.map(keys_case, [(n, how) for n in sorted(CASES) for how in ('Light', 'Dark', 'OLED', 'noq')]))
for how in ('Light', 'Dark', 'OLED', 'noq'):
    off = ['%s (%d px)' % (n, d) for n, h, d in K if h == how and d]
    check('8. Database keys as the OS%s: %d key paths' % ({'Light': '', 'noq': ', Question off HOME'}.get(how, ' in ' + how),
          len(CASES)), not off, ', '.join(off[:6]))

print('v103themetest: passed %d of %d' % (passed, total))
