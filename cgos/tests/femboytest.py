#!/usr/bin/env python3
"""FEMBOY: the Femboy theme (Sayer 7 Dec 17:47: public, "at the very bottom of the themes"; "obv fem gets
extra stuff") and its extras (src/theme.c, FEMBOY).   tests/femboytest.py [-v] [--sheet FILE]
1. The palette: number 12 (saved settings keep it), the only one with extras; its text pairs are checked by
   themetest (WCAG 4.5); here every colour of the bars' gradient keeps the bar text >= 4.5.
2. The novice's route from HOME: System > Display Settings > Theme; Femboy is the last card of the
   picker (THEME2), after every other theme; OK shows it at once, it is saved, a restart starts in it (with the splash).
3. The extras, on the main screens from HOME. Each is found as the difference between the frame and the
   same frame with the extras left out (SIM_FBPLAIN), and each must be there:
   - the status bar's heart (46 pixels, pastel pink) and the gradient (rose at the left, lavender at the right);
   - the splash line on the first HOME screen (bar text colour), not in the text log; it stays through keys and is gone while something is open;
   - a heart on a lit list row (27 pixels, pastel pink: a decoration, not the row's text colour) after its name,
     and none on a row with a value or a button (THEME2: "Angle ♥ Degree" read as part of the value);
   - the lit HOME tile's two sparkles (17 + 9 pixels);
   - the cursor: hot pink with a heart on its top 7 wide, blinking as before (shown, hidden, shown).
4. The extras cover nothing: every pixel they change is, in Casio's colours (the Light frame), the page's
   white or the bar's / lit row's black, never text, a picture or a line. Nothing moves: the frame in
   Casio's colours is Light's (SIM_THEMECHECK), and every frame passes the simulator's readability check.
5. The other themes have none of it: no gradient, no hearts, frames with and without SIM_FBPLAIN the same.
Prints 'passed N of M'."""
from tabline import norm
import scratch
import io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
SHEET = sys.argv[sys.argv.index('--sheet') + 1] if '--sheet' in sys.argv else None

passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(keys, **kw):
    env = dict(os.environ)
    for k in list(env):
        if k.startswith('SIM_'): env.pop(k)
    env.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_LINES='1')      # (V200SMOOTH: a soft edge is a colour of its own in a theme)
    env.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')

def c8(h):
    return (((h >> 19) & 0x1f) << 11) | (((h >> 10) & 0x3f) << 5) | ((h >> 3) & 0x1f)
def frame(ppm):
    im = Image.open(io.BytesIO(ppm)).convert('RGB')
    w, h = im.size
    d = im.tobytes()
    return w, h, [(((d[i] >> 3) << 11) | ((d[i + 1] >> 2) << 5) | (d[i + 2] >> 3)) for i in range(0, len(d), 3)]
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

#--- 1. The palette -------------------------------------------------------------------------------

out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout
PAL = []
for line in out.splitlines():
    if line.startswith('PAL '):
        i, name, rest = line[4:].split('|')
        PAL.append((name, {k: int(v, 16) for k, v in (kv.split('=') for kv in rest.split())}))
N = len(PAL)
FB = [n for n, _ in PAL].index('Femboy')
P = PAL[FB][1]
check('Femboy keeps its number (12: a saved Femboy stays Femboy)', FB == 12, FB)
FOUR = ['Femboy', 'Femboy Dark', 'Femboy (Gay)', 'Femboy (Gay) Dark']       # (V103THEME2, GAYTHEME)
check('only Femboy, Femboy Dark, Femboy (Gay) and Femboy (Gay) Dark have extras, and Syrup and the flags, whose have no hearts (v200syruptest, v200pridetest)', [n for n, p in PAL if p.get('ex')][:5] == FOUR + ['Syrup'])
check('Femboy Dark, Femboy (Gay) and Femboy (Gay) Dark: numbers 23, 29, 30 (a saved one stays)', [[n for n, _ in PAL].index(n) for n in FOUR[1:]] == [23, 29, 30])
HEART, CURSOR, G0, G1 = c8(0xFFC8E6), c8(0xD81B67), c8(0xC03A7C), c8(0x8456C0)

#--- 2. The route from HOME -------------------------------------------------------------------------

ROUTE = 'TAN DOWN DOWN DOWN DOWN OK DOWN'     # V110FIXES: System > Display Settings, its Theme row
# V103THEME2: the picker is one list (light themes, dark themes, then the palettes with extras): these four
# are the first of the section LGBTQ+ (V200PRIDE), the row over Syrup, the last; UP from Light is New Theme (V110MYTHEME), UP goes round to the last
DOWNS = ' UP UP UP OK'
rc, ppm, log = run(ROUTE + ' OK' + DOWNS)
last = re.split(r'KEY [A-Z0-9]+', log)[-1]       # (the last key's frame)
rows = [n for y, n in re.findall(r'TEXT \d+ (\d+) (.+)', last) if int(y) >= 50]
check('the Theme picker: Femboy, Femboy Dark, Femboy (Gay) and Femboy (Gay) Dark are the first rows of LGBTQ+', rows[:4] == FOUR, str(rows))
with tempfile.TemporaryDirectory() as st:
    rc, ppm, log = run(ROUTE + ' OK' + DOWNS + ' OK', SIM_STORE=st)
    w, h, f = frame(ppm)
    top = max(set(f), key=f.count)     # COMBO9: the page has more rows (Power-off Animation): its most common colour, not one pixel
    check('OK on Femboy: the page is Femboy at once', rc == 0 and top == P['bg'], '%04x' % top)
    check('...and the row says Femboy', re.search(r'TEXT \d+ \d+ Femboy\n', log.split('KEY OK')[-1]) is not None)
    cfg = open(os.path.join(st, 'CG100P.CFG'), 'rb').read()
    m = re.search(r'SI_THEME (\d+)', out)
    si = int(m.group(1))
    check('saved in CG100P.CFG (its index, %d)' % FB, cfg[12 + si] == FB, 'value %d' % cfg[12 + si])
    rc, ppm, log = run('', SIM_STORE=st)
    w, h, f = frame(ppm)
    check('a restart starts in Femboy, with the splash line', rc == 0 and f[w * 120 + 200] == P['bg']
          and sum(1 for y in range(3, 20) for x in range(230, 360) if f[w * y + x] == P['bar_ink']) > 50)
    rc, ppm, log = run(ROUTE + ' OK', SIM_STORE=st)
    check('the list opens on Femboy, checked', re.search(r'TEXT \d+ \d+ Femboy', log.split('KEY OK')[-1]) is not None)

# GAYTHEME: the new pair, chosen in the picker, saved and there after a restart
for n in FOUR[2:]:
    k = [x for x, _ in PAL].index(n)
    with tempfile.TemporaryDirectory() as st:
        rc, ppm, log = run(ROUTE + ' OK' + DOWNS + ' DOWN' * FOUR.index(n) + ' OK', SIM_STORE=st)
        cfg = open(os.path.join(st, 'CG100P.CFG'), 'rb').read()
        check('%s: chosen, its name on the row, saved as %d' % (n, k), cfg[12 + si] == k and re.search(r'TEXT \d+ \d+ %s\n' % re.escape(n), log.split('KEY OK')[-1]) is not None, cfg[12 + si])
        w, h, f = frame(run('', SIM_STORE=st)[1])
        check('%s: a restart starts in it' % n, f[w * 120 + 200] == PAL[k][1]['bg'])

#--- 3, 4. The extras -----------------------------------------------------------------------------------

GR = '5 XTT SQUARE MINUS 2 EXE SIN XTT EXE'
SCREENS = [     # name, keys from HOME, the extras it must show
    ('HOME (start)', '', {'heart', 'splash', 'sparkles', 'gradient'}),
    ('HOME after a key', 'RIGHT', {'heart', 'splash', 'sparkles'}),
    ('HOME after an app', 'OK HOME', {'heart', 'splash', 'sparkles'}),
    ('HOME page 2', 'PGDOWN PGDOWN', {'heart', 'sparkles'}),
    ('Calculate 1+2', 'OK 1 PLUS 2', {'heart', 'nosplash', 'cursor', 'gradient'}),
    ('Calculate 1/2', 'OK 1 FRAC 2', {'cursor'}),
    ('Calculate cursor hidden', 'OK 1 PLUS 2 PAUSE=500', {'nocursor'}),
    ('Calculate cursor back', 'OK 1 PLUS 2 PAUSE=1000', {'cursor'}),
    ('Calculate result', 'OK 1 FRAC 2 RIGHT PLUS SQRT 3 EXE', {'cursor'}),
    ('Calculate Settings', 'OK SETTINGS', {'norowheart'}),     # THEME2: rows with a value: no heart between the two
    ('Calculate Tools', 'OK TOOLS', {'rowheart'}),
    ('Calculate Catalog', 'OK CATALOG', {'norowheart'}),
    ('Search', 'SHIFT CATALOG', {'rowheart'}),
    ('System Manager', 'TAN', {'rowheart'}),     # V101FIX: the apps by their badges (+ on, HOME's Question cell moves the arrows' way)
    ('Display Settings', ROUTE, {'norowheart'}),   # SET2: where Theme is now (Level's row has a value: no heart, as Settings)
    ('Theme list', ROUTE + ' OK', {'rowheart'}),                 # (V103THEME2: the list: a heart after the lit theme's name)
    ('Equation', '2', {'nosparkle'}),           # V103THEME2: sparkles only on HOME's tiles
    ('Trig Solve', '2 DOWN DOWN DOWN EXE', set()),
    ('Graph functions', GR, {'norowheart'}),                    # (the row's ... button: no heart in the entry)
    ('Graph', GR + ' NEXTTAB EXE', {'heart', 'gradient'}),
    ('Distribution', '3', {'nosparkle'}),
    ('Statistics', '4 1 EXE 2 EXE 3 EXE', set()),
]

# GAYTHEME: theme, its place in palettes[], heart, cursor, the gradient's ends (theme.c fbx)
LOOKS = [(FB, HEART, CURSOR, G0, G1)] + [([x for x, _ in PAL].index(n), c8(0xB4F5D8), c8(c), c8(0x067A61), c8(0x5049CC))
                                         for n, c in (('Femboy (Gay)', 0x067A61), ('Femboy (Gay) Dark', 0x3EE0BC))]

def one(s):
    look, (name, keys, want) = s
    th = str(look[0])
    if look[0] != FB: name = PAL[look[0]][0] + ': ' + name
    rc, shown, log = run(keys, SIM_THEME=th)
    rc2, plain, _ = run(keys, SIM_THEME=th, SIM_FBPLAIN='1')
    with tempfile.NamedTemporaryFile('r', suffix='.log') as lg:
        rc3, raw, _ = run(keys, SIM_THEME=th, SIM_THEMECHECK='1', SIM_THEMELOG=lg.name)
        bad = open(lg.name).read().strip()
    rc4, light, _ = run(keys)
    return look, name, keys, want, rc == rc2 == rc3 == rc4 == 0, shown, plain, raw, light, bad, log

with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(one, [(k, s) for k in LOOKS for s in SCREENS]))
shots = []
for look, name, keys, want, ok, shown, plain, raw, light, bad, log in res:
    (th, HEART, CURSOR, G0, G1), P = look, PAL[look[0]][1]
    check(name + ': runs', ok)
    if not ok: continue
    same = norm(raw) == norm(light) or name.split(': ')[-1] in ('Display Settings', 'Theme list')    # (Femboy named and checked: not Light's)
    check(name + ': nothing moves (Casio colours = Light), readable', same and not bad, bad[:200])
    w, h, s = frame(shown)
    _, _, p = frame(plain)
    _, _, L = frame(light)
    diff = [i for i in range(w * h) if s[i] != p[i]]
    under = sorted(set('%04x' % L[i] for i in diff) - {'ffff', '0000'})
    check(name + ': the extras cover nothing (only page white or bar black under them)', not under, ' '.join(under[:8]))
    bar = [i for i in diff if i // w < 23]
    page = [i for i in diff if i // w >= 23]
    hearts = [i for i in bar if s[i] == HEART]
    rowh = [i for i in page if s[i] == HEART]
    if PAL[th][0].endswith('Dark') and name.split(': ')[-1] in ('Calculate Settings', 'Calculate Tools', 'Calculate Catalog'):
        top = min((i // w for i in rowh), default=0)      # (a dark one's popup has its own heart, in the panel's top left corner)
        check(name + ': the popup\'s heart', sum(i // w < top + 6 for i in rowh) == 27, '%d px' % len(rowh))
        rowh = [i for i in rowh if i // w >= top + 6]
    if 'heart' in want:
        check(name + ': the status bar heart', len(hearts) == 46 and all(355 <= i % w < 384 for i in hearts), '%d px' % len(hearts))
    if 'gradient' in want:
        bl = [i for i in range(w * 23) if L[i] == 0]
        cols = {p[i] for i in bl}
        lo, hi = p[w * 2 + 0], p[w * 2 + w - 1]
        check(name + ': the bar is a gradient, its own two colours', len(cols) > 20 and lo == G0 and abs((hi >> 11) - (G1 >> 11)) <= 1,
              '%d colours, %04x..%04x' % (len(cols), lo, hi))
        worst = min(cr(c, P['bar_ink']) for c in cols)
        check(name + ': bar text on every colour of it >= 4.5', worst >= 4.5, '%.2f' % worst)
    sp = [i for i in bar if s[i] == P['bar_ink']]
    if 'splash' in want:
        xs = [i % w for i in sp]
        check(name + ': the splash line, right of the title, left of the heart', len(sp) > 50 and min(xs) >= 220 and max(xs) < 360,
              '%d px x %s..%s' % (len(sp), min(xs, default=0), max(xs, default=0)))
        check(name + ': the splash line is not a screen\'s text (text log)', 'got this' not in log)
    if 'nosplash' in want:
        check(name + ': the splash line has gone', not sp, '%d px' % len(sp))
    lit = [i for i in page if s[i] == P['sel_ink']]
    if 'rowheart' in want:
        xs, ys = [i % w for i in rowh], [i // w for i in rowh]
        check(name + ': a pastel heart on the lit row', len(rowh) == 27 and max(xs) - min(xs) == 6 and max(ys) - min(ys) == 5,
              '%d px' % len(rowh))
    if 'sparkles' in want:      # V103THEME2: soft: pastel arms (the heart's colour) round a white core
        check(name + ': two sparkles on the lit tile', len(lit) == 5 + 1 and len(rowh) == 12 + 8, '%d + %d px' % (len(lit), len(rowh)))
    if 'nosparkle' in want:
        check(name + ': no sparkles on a tall list row (only on HOME tiles)', not lit and not rowh, '%d px' % len(lit + rowh))
    cur = [i for i in page if s[i] == CURSOR]
    if 'cursor' in want:
        xs = [i % w for i in cur]
        check(name + ': the cursor in its colour, a heart 7 wide on its top', cur and (max(xs) - min(xs) == 6 or min(xs) == 0),
              '%d px' % len(cur))       # (at a line's start the heart's left is past the frame's edge)
    if 'nocursor' in want:
        check(name + ': the cursor blinks off (no heart)', not cur, '%d px' % len(cur))
    if 'norowheart' in want:
        check(name + ': no heart between a lit row\'s name and its value', not rowh, '%d px' % len(rowh))
    if not want & {'rowheart', 'norowheart', 'sparkles', 'nosparkle'}:
        check(name + ': no hearts or sparkles where nothing is lit', not lit and not rowh, '%d px' % len(lit + rowh))
    elif want & {'rowheart', 'norowheart'}:
        check(name + ': no sparkles on a list row', not lit, '%d px' % len(lit))
    if th == FB: shots.append((name, shown))

#--- 5. The other themes have none of it ------------------------------------------------------------------

def other(args):
    t, keys = args
    a = run(keys, SIM_THEME=str(t))[1]
    b = run(keys, SIM_THEME=str(t), SIM_FBPLAIN='1')[1]
    return t, keys, a, b
jobs = [(t, k) for t in range(1, N) if not PAL[t][1].get('ex') for k in ('', 'OK 1 PLUS 2', 'OK SETTINGS')]
with ThreadPoolExecutor(16) as ex:
    for t, keys, a, b in ex.map(other, jobs):
        w, h, s = frame(a)
        bars = {s[i] for i in range(w * 3, w * 4)} - {PAL[t][1]['bar_ink']}
        check('%s (%s): no extras, a plain bar' % (PAL[t][0], keys or 'HOME'), a == b and HEART not in s and len(bars) <= 3,
              '%d bar colours' % len(bars))

if SHEET:
    W, H, cols = 384, 216, 4
    rows = (len(shots) + cols - 1) // cols
    im = Image.new('RGB', (cols * (W + 8) + 8, rows * (H + 22) + 30), (40, 40, 40))
    d = ImageDraw.Draw(im)
    d.text((8, 8), 'Theme: Femboy', fill=(255, 255, 255))
    for k, (n, ppm) in enumerate(shots):
        x, y = 8 + (k % cols) * (W + 8), 30 + (k // cols) * (H + 22)
        im.paste(Image.open(io.BytesIO(ppm)).convert('RGB'), (x, y))
        d.text((x, y + H + 4), n, fill=(220, 220, 220))
    im.save(SHEET)

print('passed %d of %d' % (passed, total))
