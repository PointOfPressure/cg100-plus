#!/usr/bin/env python3
"""THEME3: lit rows, tab bars and the cursor in every theme's own colours, with no guessing.
   tests/theme3test.py [-v]         needs the OS image (CG100_OS) for the text
1. A highlight is one colour: where Light's page has a black box (48 x 12 or more), a theme has its
   lit colour in all of it (a row with a picture in it, the graph headers, the round buttons).
2. The tab bar never takes the lit colour on the side of the tab that is not open.
3. Behind a popup the lit row still shows. (The Periodic Table's page: v103themetest.py.)
4. The cursor blinks as it does in Light (PAUSE=, cg_update_rect).
5. Behind a popup: the tab bar keeps its colours, a lit row stays lit (dimmed).
6. The panel is the whole frame mapped afresh, also when a row is lit and unlit (SIM_PANELCHECK).
Prints 'passed N of M'."""
import scratch
import io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
THEMES = ['dark', 'paper', 'femboy', 'neon', 'casio-unlocked', 'femboy-dark']
TMP = tempfile.mkdtemp()

def run(theme, app, keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP=app, SIM_THEME=theme, **env)
    return subprocess.run([SIM] + keys.split(), capture_output=True, env=e, timeout=60)
def shot(theme, app, keys, **env):
    return Image.open(io.BytesIO(run(theme, app, keys, **env).stdout)).convert('RGB')

good = total = 0
def check(name, ok, why=''):
    global good, total
    total += 1; good += bool(ok)
    if VERB or not ok: print('ok  ' if ok else 'FAIL', name, '' if ok else why)

SCR = [('os', 'SHIFT EXP10'), ('stat', ''), ('stat', '1 EXE 2 EXE 3 EXE RIGHT UP UP'), ('equation', 'DOWN'), ('equation', 'DOWN DOWN DOWN DOWN DOWN DOWN'),
       ('numineq', 'OK DOWN OK 1 EXE 2 EXE 5 EXE BACK BACK'), ('equation', 'TOOLS 1 7 5 EXE DOWN 2 EXE'),
       ('dist', '3'), ('dist', 'OK'), ('dist', 'DOWN OK'), ('dist', 'DOWN OK DOWN DOWN'), ('gt', 'UP'), ('gt', 'DOWN'),
       ('gt', 'DOWN DOWN'), ('gt', 'SIN XTT RPAR EXE COS XTT RPAR EXE'), ('recur', 'UP'), ('recur', 'OK 4 1 EXE 1 0 EXE BACK DOWN'),
       ('recur', 'DOWN DOWN')]   # (Database's menu went: + on, HOME's Periodic Table opens the table, checked below)

def boxes(im):
    """the black pixels of the black boxes of Light's page: 48 wide, 12 tall, half of it or more black
    (white words in it), its left end within 6 px of the row above"""
    px, out, open_ = im.load(), set(), []
    for y in range(23, 193):
        segs, x = [], 0
        while x < 384 and y < 192:
            if px[x, y] != (0, 0, 0): x += 1; continue
            run, e, gap = [], x, 0
            while e < 384 and gap <= 14:
                if px[e, y] == (0, 0, 0): run.append(e); gap = 0
                else: gap += 1
                e += 1
            if run[-1] - x >= 48 and 2 * len(run) > run[-1] - x: segs.append(run)
            x = run[-1] + 1
        now = []
        for r in segs:
            up = next((c for c in open_ if abs(c[-1][1][0] - r[0]) <= 6), None)
            if up: open_.remove(up); up.append((y, r)); now.append(up)
            else: now.append([(y, r)])
        for c in open_:
            if len(c) >= 12: out.update((x, yy) for yy, r in c for x in r)
        open_ = now
    return out

with ThreadPoolExecutor(4) as x:
    LIGHT = list(x.map(lambda s: shot('light', *s), SCR))
BOX = [boxes(i) for i in LIGHT]
CUR = ('os', '1 2')                                     # an input line

def rects(theme):
    m = re.findall(rb'rects (\d+)', run(theme, CUR[0], CUR[1] + ' PAUSE=1600', SIM_PAUSELOG='1').stderr)
    return int(m[-1]) if m else 0

def one(theme):
    res = []
    im = shot(theme, 'equation', 'DOWN')
    L = im.getpixel((4, 100))                           # the lit colour
    for (app, keys), b in zip(SCR, BOX):
        im = shot(theme, app, keys)
        # (a list's grid line and a button's outline touch their box: not part of it; nor are Femboy's
        # sparkles and hearts; the list editor's grid is 412 px of it)
        bad = [p for p in b if im.getpixel(p) != L]
        res.append((f'{theme}: {app} {keys}: {len(b)} px lit', len(bad) <= (420 if app == 'stat' else 140),
                    f'{len(bad)} px are not, first {min(bad, key=lambda p: (p[1], p[0])) if bad else ""}'))
    for app, keys in (('equation', 'DOWN'), ('numineq', 'OK DOWN OK 1 EXE 2 EXE 5 EXE BACK BACK')):
        im = shot(theme, app, keys)
        n = sum(im.getpixel((x, y)) == L for x in range(206, 345) for y in range(195, 214))
        res.append((f'{theme}: tab bar of {app}', n == 0, f'{n} px lit'))
    # POLISH: behind a popup's checkerboard the tab bar stays dark where it is dark (was the ink's light
    # dots), and a lit row stays lit, dimmed (was a light grey band)
    LD, D, B = shot('light', 'calc', '1 PLUS 2 EXE TOOLS'), shot(theme, 'calc', '1 PLUS 2 EXE TOOLS'), shot(theme, 'calc', '1 PLUS 2 EXE')
    luma = lambda c: (c[0] * 3 + c[1] * 6 + c[2]) / 10
    n = sum(1 for x in list(range(0, 26)) + list(range(360, 384)) for y in range(197, 216)
            if LD.getpixel((x, y)) == (0, 0, 0) and luma(B.getpixel((x, y))) < 128 and luma(D.getpixel((x, y))) >= 128)
    res.append((f'{theme}: tab bar behind a popup', n == 0, f'{n} px light'))
    # (V110POLISH: what is lit behind a popup stays lit, dimmed: its own colour, not the page's)
    D = shot(theme, 'sys', 'DOWN DOWN DOWN DOWN DOWN OK OK')
    most = lambda y: max(D.crop((2, y, 24, y + 18)).getcolors(999))[1]
    d = sum(abs(a - b) for a, b in zip(most(50), most(140)))
    res.append((f'{theme}: a lit row behind a popup', d >= 60, f'{most(50)} on {most(140)}'))
    res.append((f'{theme}: the cursor blinks', rects(theme) == rects('light') > 0, f"{rects(theme)}, Light {rects('light')}"))
    f = f'{TMP}/{theme}'
    for app, keys in (('dist', 'DOWN OK OK DOWN DOWN DOWN'), ('gt', 'UP UP'), ('os', 'HOME DOWN RIGHT DOWN'),
                      ('recur', 'UP UP DOWN'), ('stat', '1 EXE 2 EXE UP RIGHT UP')):
        run(theme, app, keys, SIM_PANELCHECK=f)
    res.append((f'{theme}: the panel is the frame', not os.path.exists(f), open(f).readline() if os.path.exists(f) else ''))
    return res

with ThreadPoolExecutor(4) as x:
    for r in x.map(one, THEMES):
        for c in r: check(*c)
print(f'passed {good} of {total}')
