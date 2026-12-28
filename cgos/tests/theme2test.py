#!/usr/bin/env python3
"""THEME2: themes that recolour everything, more of them, a picker, and a panel as quick as Light's.
(Sayer 8 Dec 16:53: "some themes ... break the appearance of a lot of things ... not changing the
colour of app icons so some themes make the entire thing look like camouflage, also need more themes
and a proper selector rather than the drop down"; 23:14 Femboy's "screen tearing type thing".)
   tests/theme2test.py [-v]
1. The palettes: the nine new themes are there, after Femboy's number (saved numbers keep their
   theme); every theme's three icon colours stand out on its page (3:1) and from each other (dE 20).
2. App icons take the theme's colours: on the three HOME pages, almost none of Casio's icon colours
   are left (a pixel Light draws in a colour is another colour), and every frame passes the
   simulator's readability check (an icon's shades stay told apart, dE >= 3).
3. The active tab of a tab bar: the page's colour in a light theme, the lit colour in a dark one
   (never a glaring white bar on a dark screen).
4. Casio's own lit bars the screens do not register (Num Ineq, the solver, Binomial ...) are found
   and drawn as lit rows: on the audited screens no page-coloured-ink bar is left (SIM_LITLOG).
5. Display Settings: a long theme name ("Casio Unlocked") does not run into "Theme".
6. The picker: every theme is a card and can be chosen (RIGHT, OK: saved); LEFT stops at the first;
   UP and DOWN move a row; HOME leaves to HOME; the current theme is ticked; each card shows its
   own theme's colours (not mapped by the theme in use).
7. The panel: each frame of a theme sent is the whole frame mapped afresh (SIM_PANELCHECK), only the
   changed rows are mapped (typing: a fraction of 224), Light adds nothing, and the mapping costs
   less than theme1's every-row mapping (instructions per frame, SIM_PANELCOST).
Prints 'passed N of M'."""
import io, itertools, math, os, re, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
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
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(keys, **kw):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_TEXTLOG='1')
    env.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')
def frame(ppm):
    im = Image.open(io.BytesIO(ppm)).convert('RGB')
    w, h = im.size
    return w, h, [((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3) for r, g, b in im.getdata()]
def rgb(c):
    r, g, b = c >> 11, (c >> 5) & 63, c & 31
    return (r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2)
def lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
def lum(c):
    r, g, b = rgb(c)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)
def cr(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)
def lab(c):
    R, G, B = (lin(v) for v in rgb(c))
    X = (0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047
    Y = 0.2126 * R + 0.7152 * G + 0.0722 * B
    Z = (0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z)))
def de(a, b):
    return math.dist(lab(a), lab(b))

#--- 1. The palettes ------------------------------------------------------------------------------

out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout
SI_THEME = int(re.search(r'SI_THEME (\d+)', out).group(1))
PAL = []
for line in out.splitlines():
    if line.startswith('PAL '):
        i, name, rest = line[4:].split('|')
        PAL.append((name, {k: int(v, 16) for k, v in (kv.split('=') for kv in rest.split())}))
N = len(PAL)
NAMES = [n for n, _ in PAL]
NEW = ['Arctic', 'Grape', 'Coffee', 'Paper', 'Neon', 'Lavender', 'Amber', 'Sky', 'Slate']
# (V103THEME: later themes come after these: OLED is 22)
check('nine new themes, after Femboy\'s number (12)', NAMES[13:13 + len(NEW)] == NEW and NAMES[12] == 'Femboy', str(NAMES))
check('Light\'s icon colours are Casio\'s', (PAL[0][1]['ic1'], PAL[0][1]['ic2'], PAL[0][1]['ic3']) == (0x037d, 0xf2a0, 0xfd23),
      '%04x %04x %04x' % (PAL[0][1]['ic1'], PAL[0][1]['ic2'], PAL[0][1]['ic3']))
for name, p in PAL[1:]:
    ic = [p['ic1'], p['ic2'], p['ic3']]
    w = min(cr(c, p['bg']) for c in ic)
    check('%s: its icon colours stand out on its page (3:1)' % name, w >= 3, '%.2f' % w)
    d = min(de(a, b) for a, b in itertools.combinations(ic, 2))
    check('%s: its icon colours told apart (dE 20)' % name, d >= 20, '%.0f' % d)

#--- 2. App icons in the theme's colours ------------------------------------------------------------

PAGES = [('HOME', ''), ('HOME page 2', 'PGDOWN PGDOWN'), ('HOME page 3', 'PGDOWN PGDOWN PGDOWN PGDOWN'), ('HOME lit Graph', 'RIGHT RIGHT RIGHT RIGHT')]
LIGHT = {k: frame(run(k)[1]) for _, k in PAGES}
def colourful(c):
    r, g, b = rgb(c)
    return max(r, g, b) - min(r, g, b) >= 48
def icons(args):
    t, (pname, keys) = args
    with tempfile.NamedTemporaryFile('r', suffix='.log') as lg:
        rc, ppm, _ = run(keys, SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg.name)
        bad = open(lg.name).read().strip()
    rc2, shown, _ = run(keys, SIM_THEME=str(t))
    return t, pname, keys, rc == rc2 == 0, bad, shown
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(icons, [(t, pg) for t in range(1, N) for pg in PAGES]))
for t, pname, keys, ok, bad, shown in res:
    w, h, L = LIGHT[keys]
    _, _, s = frame(shown)
    col = [i for i in range(w * 23, w * h) if colourful(L[i])]
    kept = sum(1 for i in col if s[i] == L[i])
    check('%s / %s: icons recoloured (Casio\'s colours left: %d of %d), readable' % (PAL[t][0], pname, kept, len(col)),
          ok and col and kept * 20 <= len(col) and not bad, bad[:200])

#--- 3. The active tab ------------------------------------------------------------------------------

GR = 'RIGHT RIGHT RIGHT RIGHT OK XTT SQUARE MINUS 2 EXE SIN XTT EXE'
def tab(t):
    rc, ppm, _ = run(GR, SIM_THEME=str(t))
    w, h, s = frame(ppm)
    return t, rc, s[w * 212 + 40], s[w * 212 + 300]
with ThreadPoolExecutor(16) as ex:
    for t, rc, on, off in ex.map(tab, range(N)):
        p = PAL[t][1]
        dark = lum(p['bg']) < lum(p['ink'])
        want = 0xffff if t == 0 else p['sel'] if dark else p['bg']
        check('%s: the active tab is the %s' % (PAL[t][0], 'lit colour' if dark else 'page'), rc == 0 and on == want and off != on,
              '%04x (want %04x), the bar %04x' % (on, want, off))

#--- 4. Casio's lit bars, found ---------------------------------------------------------------------

SCR = [('Num Ineq', 'DOWN RIGHT OK'), ('Eq solver', 'RIGHT OK DOWN DOWN OK'), ('Binomial', 'RIGHT RIGHT OK OK'),
       ('Statistics', 'RIGHT RIGHT RIGHT OK 1 EXE 2 EXE 3 EXE'), ('Recursion', 'DOWN RIGHT RIGHT OK'),
       ('Conic', 'DOWN RIGHT RIGHT RIGHT OK'), ('Distribution', 'RIGHT RIGHT OK'), ('Equation', 'RIGHT OK'),
       ('Graph Tools', GR + ' NEXTTAB EXE TOOLS'), ('Table', GR + ' NEXTTAB NEXTTAB'), ('Variable', 'OK VARIABLE')]
def lit(args):
    t, (sname, keys) = args
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'lit.log')
        rc, ppm, _ = run(keys, SIM_THEME=t, SIM_LITLOG=f)
        left = open(f).read().strip() if os.path.exists(f) else ''
    return t, sname, rc, left, ppm
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(lit, [(t, s) for t in ('dark', 'paper', 'neon', 'femboy') for s in SCR]))
for t, sname, rc, left, ppm in res:
    check('%s / %s: no lit bar left in ink' % (t, sname), rc == 0 and not left, left[:200])
dk = PAL[1][1]
w, h, s = frame(run('DOWN RIGHT OK', SIM_THEME='dark')[1])
n = sum(1 for i in range(w * 23, w * (h - 24)) if s[i] == dk['sel'])
check('Dark / Num Ineq: its lit row is Dark\'s lit colour', n > 1000, '%d px' % n)

#--- 5. System > CG100+ (SET2; it was Display Settings): a long name ---------------------------------------

ROUTE = 'TAN DOWN DOWN DOWN DOWN OK DOWN'     # V110FIXES: System > Display Settings, its Theme row
# V103THEME2: the picker's list: light themes, dark ones, then those with extras (Casio Unlocked: the second dark row)
LIST = ([i for i, (n, p) in enumerate(PAL) if not p.get('ex') and not lum(p['bg']) < lum(p['ink'])]
        + [i for i, (n, p) in enumerate(PAL) if not p.get('ex') and lum(p['bg']) < lum(p['ink'])]
        + [i for i, (n, p) in enumerate(PAL) if p.get('ex')])     # (of these the test takes Casio Unlocked alone)
with tempfile.TemporaryDirectory() as st:
    run(ROUTE + ' OK' + ' DOWN' * LIST.index(2) + ' OK', SIM_STORE=st)
    rc, ppm, log = run(ROUTE, SIM_STORE=st)
    m = re.search(r'TEXT (\d+) (\d+) Casio Unlocked\n', log)
    lab_ = re.search(r'TEXT (\d+) (\d+) Theme\n', log)
    check('System > CG100+: "Casio Unlocked" clear of "Theme"', rc == 0 and m and lab_ and int(m.group(1)) >= int(lab_.group(1)) + 90
          and int(m.group(1)) + 150 <= 384, m and m.group(0).strip())

#--- 6. The picker ----------------------------------------------------------------------------------
# V103THEME2: one list (light themes, then dark ones, then those with extras), a row a key, previewed at once

def is_dark(p):
    return lum(p['bg']) < lum(p['ink'])
SAGE = r'Great Sage by \xe8\x80\xe8\x81'         # (GREATSAGE: extras of its own, the last of the dark ones)
ORDER = ([i for i, (n, p) in enumerate(PAL) if not p.get('ex') and not is_dark(p)]
         + [i for i, (n, p) in enumerate(PAL) if (not p.get('ex') or n == SAGE) and is_dark(p)]
         + [i for i, (n, p) in enumerate(PAL) if n == 'Syrup'])
# V200PRIDE: over Syrup the row LGBTQ+ opens the section: Femboy's and Gay's two, then the flags', in palettes[]' order
PRIDE = [i for i, (n, p) in enumerate(PAL) if p.get('ex') and n not in ('Syrup', SAGE)]
WAY = {t: ' DOWN' * (k + (NAMES[t] == 'Syrup')) for k, t in enumerate(ORDER)}
WAY.update({t: ' DOWN' * (len(ORDER) - 1) + ' OK' + ' DOWN' * k for k, t in enumerate(PRIDE)})
ALL = ORDER + PRIDE
def cfgtheme(st):
    f = os.path.join(st, 'CG100P.CFG')
    return open(f, 'rb').read()[12 + SI_THEME] if os.path.exists(f) else 0     # (nothing saved: factory, Light)
def choose(k):
    with tempfile.TemporaryDirectory() as st:
        rc, ppm, log = run(ROUTE + ' OK' + WAY[ALL[k]] + ' OK', SIM_STORE=st)
        v = cfgtheme(st)
    return k, rc, v, log
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(choose, range(N)))
for k, rc, v, log in res:
    check('the picker: theme %d chosen with%s, OK: %s saved' % (k + 1, WAY[ALL[k]] or ' no key', NAMES[ALL[k]]),
          rc == 0 and v == ALL[k] and re.search(r'TEXT \d+ \d+ %s\n' % re.escape(NAMES[ALL[k]]), log.split('KEY OK')[-1]),
          'saved %d' % v)
def saved(keys):
    with tempfile.TemporaryDirectory() as st:
        rc, ppm, log = run(ROUTE + ' OK ' + keys, SIM_STORE=st)
        return cfgtheme(st)
check('UP on the first row (New Theme, V110MYTHEME, over Light) goes round to the last', saved('UP UP OK') == ORDER[-1])
check('DOWN moves a row (Light to the second)', saved('DOWN OK') == ORDER[1])
check('UP moves back a row', saved('DOWN DOWN UP OK') == ORDER[1])
check('EXE chooses as OK does', saved('DOWN EXE') == ORDER[1])
rc, ppm, log = run(ROUTE + ' OK DOWN DOWN HOME')
check('HOME leaves the picker for HOME in the theme there was (System lit, as it was)', rc == 0 and ppm == run('DOWN DOWN DOWN DOWN RIGHT RIGHT RIGHT')[1])   # V101FIX: + on, System is a cell further (HOME's Question cell)
rc, ppm, log = run(ROUTE + ' OK DOWN')
w, h, s = frame(ppm)
tick = sum(1 for y in range(72, 96) for x in range(0, 24) if s[w * y + x] == PAL[ORDER[1]][1]['accent'])
check('the theme in use is ticked (Light, while the next row is lit and previewed: Casio\'s blue in its colour)', tick >= 8, '%d px' % tick)
def chip(s, w, row):
    y0 = 48 + 24 * row + 3
    return [s[w * y + x] for y in range(y0, y0 + 18) for x in range(26, 70)]
KD = ORDER.index(1)
rc, ppm, log = run(ROUTE + ' OK', SIM_THEME='dark')       # (opens on Dark, three rows from the top)
w, h, s = frame(ppm)
lt = ORDER[KD - 2]
n = chip(s, w, 1).count(PAL[lt][1]['bg'])
check('in Dark, %s\'s chip is %s\'s own page' % (NAMES[lt], NAMES[lt]), n > 200, '%d px' % n)
rc, ppm, log = run(ROUTE + ' OK', SIM_THEME=str(ORDER[KD - 1]))
w, h, s = frame(ppm)
n = chip(s, w, 4).count(PAL[1][1]['bg'])
check('in %s, Dark\'s chip is Dark\'s page' % NAMES[ORDER[KD - 1]], n > 200, '%d px' % n)
for t in ('dark', 'femboy', 'paper', 'femboy dark', 'blueprint', 'high contrast dark'):
    with tempfile.NamedTemporaryFile('r', suffix='.log') as lg:
        rc, ppm, log = run(ROUTE + ' OK', SIM_THEME=t, SIM_THEMECHECK='1', SIM_THEMELOG=lg.name)
        bad = open(lg.name).read().strip()
    check('in %s, the picker is readable (its rows, the names)' % t, rc == 0 and not bad, bad[:200])

#--- 7. The panel ---------------------------------------------------------------------------------------

SWITCH = ('OK HOME RIGHT RIGHT OK HOME RIGHT RIGHT RIGHT OK HOME RIGHT RIGHT RIGHT RIGHT OK HOME RIGHT RIGHT RIGHT RIGHT RIGHT OK HOME '
          'DOWN DOWN DOWN DOWN RIGHT RIGHT RIGHT OK DOWN OK HOME PGDOWN PGUP')     # V101FIX: + on, every app a cell further (HOME's Question cell); arrows as before, not badge keys, so the frames stay like main's
TYPING = 'OK 1 PLUS 2 MUL 3 MINUS 4 DIV 5 EXE 6 7 8 9 DEL DEL LEFT RIGHT'
def panel(args):
    t, keys = args
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'pc.log')
        rc, _, log = run(keys, SIM_THEME=str(t), SIM_PANELCHECK=f)
        bad = open(f).read().strip() if os.path.exists(f) else ''
    rc2, _, log2 = run(keys, SIM_THEME=str(t), SIM_PANELCOST='1')
    rows = [tuple(map(int, m)) for m in re.findall(r'^PANEL (\d+) (\d+)$', log2, re.M)]
    return t, keys, rc == rc2 == 0, bad, rows
COUNTER = not os.environ.get('HOST_NO_COUNTER')        # (a machine that counts no instructions, GitHub's: what a frame costs is not known, in any theme)
uncounted = 0
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(panel, [(t, k) for t in range(N) for k in (SWITCH, TYPING)]))
for t, keys, ok, bad, rows in res:
    what = 'switching screens' if keys == SWITCH else 'typing'
    if t == 0:
        check('Light, %s: nothing added on the way to the panel' % what, ok and not rows and not bad)
        continue
    nm = PAL[t][0]
    check('%s, %s: every frame sent is the frame mapped afresh' % (nm, what), ok and rows and not bad, bad[:200])
    if not rows: continue
    ins = sum(a for a, _ in rows) / len(rows)
    r = sum(b for _, b in rows) / len(rows)
    uncounted += not COUNTER
    if keys == TYPING:
        check('%s, typing: only changed rows mapped (%.0f of 224 a frame)' % (nm, r), r <= 60)
        if COUNTER: check('%s, typing: under theme1\'s cost (%.0f < 838,000 instructions a frame)' % (nm, ins), 0 < ins < 838000 * 0.75)
    else:
        # (Great Sage has a picture behind HOME, laid under its icons on every whole frame: 1,563,000 with the finished picture kept, 6,734,000 without)
        top = 1650000 if nm.startswith('Great Sage') else 1330000
        if COUNTER: check('%s, switching: no dearer than theme1 (%.0f <= %d instructions a frame)' % (nm, ins, top), 0 < ins <= top)

if uncounted: print("skipped %d: the processor's instruction counter is not here" % uncounted)
print('passed %d of %d' % (passed, total))
