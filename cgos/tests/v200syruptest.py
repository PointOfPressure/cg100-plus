#!/usr/bin/env python3
"""V200SYRUP: the theme Syrup and Version > TOOLS > Contributors (Supporters until 26 Dec).
1. Syrup's palette: the last number (31), brown and golden: not black as Amber, not grey as Ember, the lit row a gold;
2. its bars: dark maple to amber, all text on them at 4.5; the drip in the status bar's corner, the only thing over the
   frame, on the bar alone: no hearts, sparkles, heart cursor or splash line, and nothing where a screen has something there;
3. chosen in the picker, saved, there after a restart;
4. Contributors: the row, the page, every name in the source, scrolling when there are more, the ways out; none of it with
   the + off, and Version itself the same with it on or off.
    tests/v200syruptest.py [-v]
Prints 'passed N of M'."""
import colorsys, io, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('CG_SIM') or HERE + '/../sim/build/sim'
SRC = open(HERE + '/../src/sysapp.c', encoding='latin-1').read()
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:300] if not ok else ''))
def run(keys, **env):
    """the frame, and the texts of the last key's screen"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', **env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e)
    last = re.split(r'(?:^|\n)KEY ', p.stderr.decode('latin-1'))[-1]
    im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.returncode == 0 else np.zeros((216, 384, 3), int)
    return im, [l.split(' ', 3)[3] for l in last.split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def rgb(c): return np.array([(c >> 11) << 3, (c >> 5 & 63) << 2, (c & 31) << 3])
def c8(h): return (h >> 19 & 31) << 11 | (h >> 10 & 63) << 5 | h >> 3 & 31
def lum(v):
    v = np.asarray(v, float) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    return .2126 * v[..., 0] + .7152 * v[..., 1] + .0722 * v[..., 2]
def cr(a, b):
    a, b = sorted((float(lum(a)), float(lum(b))))
    return (b + .05) / (a + .05)
def hsv(c): h, s, v = colorsys.rgb_to_hsv(*(rgb(c) / 255)); return h * 360, s, v

#--- 1. the palette
out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout
PAL = {}
for l in out.splitlines():
    if l.startswith('PAL '):
        i, name, rest = l[4:].split('|')
        PAL[name] = {k: int(v, 16) for k, v in (x.split('=') for x in rest.split())}
N = list(PAL).index('Syrup')
P = PAL['Syrup']
check('Syrup is number 31 (a saved one stays)', N == 31, N)
h, s, v = hsv(P['bg'])
check('the page is a warm brown', 15 <= h <= 32 and s > .6 and .18 <= v <= .35, (h, s, v))
check('... never black: clearly lighter than Amber\'s and Ember\'s', lum(rgb(P['bg'])) > 1.8 * max(lum(rgb(PAL[n]['bg'])) for n in ('Amber', 'Ember')))
h, s, v = hsv(P['sel'])
check('the lit row is golden, not orange', 35 <= h <= 48 and s > .6 and v > .8, (h, s, v))
for a, b in (('ink', 'bg'), ('sel_ink', 'sel'), ('accent', 'bg'), ('muted', 'bg'), ('ink', 'hi'), ('bar_ink', 'bar')):
    check('%s on %s at 4.5' % (a, b), cr(rgb(P[a]), rgb(P[b])) >= 4.5, cr(rgb(P[a]), rgb(P[b])))

#--- 2. the bars and the drip
G0, G1, GOLD, INK = rgb(c8(0x2A1206)), rgb(c8(0x8A5210)), rgb(c8(0xE8A62C)), rgb(P['bar_ink'])
GR = '5 XTT SQUARE MINUS 2 EXE SIN XTT EXE NEXTTAB EXE'
for name, keys in (('HOME at the start', ''), ('HOME', 'RIGHT'), ('Calculate, a cursor', 'OK 1 PLUS 2'), ('Graph', GR), ('a list', 'TAN'), ('Equation', '2')):
    for full in (0, 1):
        f = dict(SIM_FULL='1') if full else {}
        a, _ = run(keys, SIM_THEME='syrup', **f)
        b, _ = run(keys, SIM_THEME='syrup', SIM_FBPLAIN='1', **f)
        yy, xx = np.nonzero((a != b).any(2))
        t = name + (', Full Screen' if full else '')
        check(t + ': the drip in the bar\'s corner and nothing else over the frame', len(yy) > 60 and yy.max() <= 13 and xx.min() >= a.shape[1] - 16, len(yy))
        px = a[yy, xx]
        gold, gleam = (px == GOLD).all(1), (px == INK).all(1)
        check(t + ': its gold, and two pixels of light', (gold | gleam).all() and gleam.sum() == 2, (int(gold.sum()), int(gleam.sum())))
        row = b[2:4]                    # (two rows: the dither)
        check(t + ': the bar goes from dark maple to amber', (abs(row[:, 0] - G0) <= 8).all() and (abs(row[:, -1] - G1) <= 8).all(), (row[0, 0], row[0, -1]))
        light = run(keys, SIM_THEME='light', **f)[0]
        black = b[:22][(light[:22] == 0).all(2)]
        worst = min(cr(c, INK) for c in np.unique(black, axis=0))
        check(t + ': text on every colour of the bar at 4.5', worst >= 4.5, worst)

#--- 3. chosen, saved, started in
with tempfile.TemporaryDirectory() as st:
    im, t = run('TAN DOWN DOWN DOWN DOWN OK DOWN OK UP UP', SIM_STORE=st)
    check('the picker: Syrup is the last row, after LGBTQ+', t[-2:] == ['LGBTQ+', 'Syrup'], t)
    im, t = run('TAN DOWN DOWN DOWN DOWN OK DOWN OK UP UP OK', SIM_STORE=st)
    check('OK: Display Settings says Syrup', 'Syrup' in t, t)
    im, _ = run('', SIM_STORE=st)
    check('a restart starts in Syrup', (im[120, 200] == rgb(P['bg'])).all(), im[120, 200])

#--- 4. Contributors
V = 'TAN DOWN OK'
S = V + ' TOOLS DOWN DOWN EXE'
names = re.findall(r'LANG_RAW\("([^"]+)"\)', SRC[SRC.index('contributors[] = {'):].split('};')[0])
ROWS = [(n or None, w) for n, w in re.findall(r'\{ (?:LANG_RAW\("([^"]+)"\)|NULL), "([^"]+)" \}', SRC[SRC.index('contributors[] = {'):].split('};')[0])]
check('who made it, then the heading, and who is thanked', names[:4] == ['PointOfPressure', 'Criftal', 'Kin', 'bash-zip'] and names[4:] == ['OverheatedSyrup', 'hexfalk']
      and ROWS[4] == (None, 'Thanks to') and len(ROWS) == len(names) + 1, ROWS)
t = run(V + ' TOOLS')[1]
check('Tools: OS Update, Licence, Supporters', [x for x in t if x in ('OS Update', 'Licence', 'Contributors')] == ['OS Update', 'Licence', 'Contributors'], t)
t = run(V + ' TOOLS', SIM_VANILLA='1')[1]
check('+ off: OS Update alone', 'OS Update' in t and 'Licence' not in t and 'Contributors' not in t, t)
check('Version is the same with the + on and off', (run(V)[0] == run(V, SIM_VANILLA='1')[0]).all())
im, t = run(S)
check('the page: title, the names and what they did', t == ['Contributors'] + [x for r in ROWS for x in r if x], t)
check('they fit: no scroll bar, nothing at the right edge', (im[30:, -4:] == im[30, -1]).all())
check('Licence is still the second row', 'Licence' in run(V + ' TOOLS DOWN EXE')[1])
for k in ('BACK', 'LEFT', 'EXE', 'OK'):
    t = run(S + ' ' + k)[1]
    check('%s: back to Version' % k, 'Version' in t and 'Contributors' not in t, t)
check('HOME: HOME', (run(S + ' HOME')[0][30:] == run(V + ' HOME')[0][30:]).all())
check('DOWN when they fit: nothing moves', (run(S + ' DOWN')[0] == im).all())
E = dict(SIM_SUPPORTERS='10')
F = [run(S + ' DOWN' * k, **E)[0] for k in range(7)]
check('ten rows: a scroll bar', (F[0][30:, -4:] != F[0][30, 0]).any())
check('... DOWN scrolls to the last and stops there', (F[2] != F[3]).any() and (F[3] == F[4]).all() and (F[5] == F[6]).all())
check('... the last page is whole rows, the end bare', (F[4][213:, :300] == F[4][213, 0]).all())
check('... UP scrolls back', (run(S + ' DOWN' * 6 + ' UP' * 6, **E)[0] == F[0]).all())
check('... opened again: from the top', (run(S + ' DOWN DOWN BACK TOOLS DOWN DOWN EXE', **E)[0] == F[0]).all())
for l in ('es', 'fr', 'it', 'pt', 'nl'):
    im, t = run(S, SIM_LANG=l)
    check('%s: the page opens, the names as they are, inside the screen' % l, all(n in t for n in names) and (im[30:, -4:] == im[30, -1]).all(), t)
for l in ('light', 'syrup'):
    im = run(S, SIM_THEME=l, SIM_LARGE='1')[0]
    check('Large Text, %s: inside the screen' % l, (im[30:, -4:] == im[30, -1]).all())

print('v200syruptest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
