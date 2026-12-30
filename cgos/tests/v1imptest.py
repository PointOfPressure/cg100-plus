#!/usr/bin/env python3
"""V1IMP: System > CG100+ fits its rows (Sayer to Criftal, 15 Dec: the "Power-off Animation" label ran into its
toggle). The label is "Power-off Effect" now (V200ANIM: "Power-off", a page of its own) (REPORT-v1imp.md).

1. fit     every row of Display Settings, in each state it can be drawn in (Student, Advanced with giac's rows,
           Power Mode Battery Saver, a long theme name, scrolled to the end): the label's letters
           (18 px cells of the menu font, from x 8) end before what is on the right of the row (the value's
           text or the toggle), and the columns between are blank
2. name    the row is "Power-off Effect" from HOME (TAN UP OK, 2 DOWN, lit); no "Power-off Animation" left on a
           screen (src strings); search from HOME finds it by its name and by the words people use for it
           (POWER OFF, POWER OFF ANIMATION, ANIMATION), on the first page, and EXE on it opens the page
    python3 tests/v1imptest.py [-v] [--previews]     --previews: PNGs in docs/shots/v1imp/ (REPORT-v1imp.md)"""
import os, re, sys, subprocess
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM, SIMG = '../sim/build/sim', '../sim/build/sim-giac'
V = '-v' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))

AK = ['XTT', 'FRAC', 'SQRT', 'POW', 'SQUARE', 'EXP', 'COMMA', 'SIN', 'COS', 'TAN', 'LPAR', 'RPAR', '7', '8', '9', '4', '5',
      '6', 'MUL', 'DIV', '1', '2', '3', 'PLUS', 'MINUS', '0']
def word(s):
    """a name as HOME's search takes it: its letters (ALPHA's keys), a space (DOT) between words"""
    return ' DOT '.join(' '.join(AK[ord(c) - 97] for c in w) for w in re.findall(r'[a-z]+', s.lower()))

def run(keys, sim=SIM, **kw):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1')
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_STORE', 'SIM_FULL', 'SIM_ADVANCED', 'SIM_SEARCHLOG'):
        e.pop(k, None)
    e.update({k: str(v) for k, v in kw.items()})
    p = subprocess.run([sim] + keys.split(), env=e, capture_output=True, timeout=300)
    return p.returncode, p.stdout, p.stderr.decode('latin1')
def last(err):
    i = err.rfind('\nKEY ')
    return err[i:] if i >= 0 else err
def texts(err):
    return [(int(a), int(b), c) for a, b, c in (l.split(' ', 3)[1:] for l in last(err).splitlines()
            if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4)]
def ppm(out):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', out)
    return (int(m.group(1)), int(m.group(2)), out[m.end():]) if m else (0, 0, b'')

CELL, X0 = 18, 8
CG = 'TAN DOWN DOWN DOWN DOWN OK DOWN'          # V110FIXES: Display Settings, Theme lit (System > CG100+ until then)
BAT = 'TAN DOWN DOWN DOWN DOWN DOWN DOWN OK DOWN'      # Battery Settings
SB = 376                                    # the scrollbar's column and right of it: not the row's
def ink_cols(out, y0, y1):
    """columns left of the scrollbar with a pixel unlike the band's most common colour, rows y0..y1-1"""
    w, h, d = ppm(out)
    px = lambda x, y: d[3 * (w * y + x):3 * (w * y + x) + 3]
    band = [px(x, y) for y in range(y0, min(y1, h)) for x in range(min(w, SB))]
    bg = max(set(band), key=band.count) if band else None
    return sorted({x for y in range(y0, min(y1, h)) for x in range(min(w, SB)) if px(x, y) != bg})

def rows_fit(state, keys, sim=SIM, x0=X0, **kw):
    """(state, [(label, right edge of its cells, what is right of it, where that starts, blank between)])"""
    rc, out, err = run(keys, sim, **kw)
    t = texts(err)
    labels = [(x, y, s) for x, y, s in t if x == x0 and y % 24 == 0 and y >= 48]
    res = []
    for x, y, s in labels:
        right = [(vx, vs) for vx, vy, vs in t if vx > x and y <= vy < y + 24]
        e = x + CELL * len(s)
        cols = ink_cols(out, y, y + 24)
        if right:
            r, what = right[0][0], 'value "%s"' % right[0][1]
        else:
            # a toggle (or nothing): its left edge is where every toggle row's is (TOG, measured below)
            r, what = TOG, 'toggle'
            if not [c for c in cols if c >= TOG]: continue          # nothing on the right of this row
        gap = not [c for c in cols if e <= c < r - 1]                # blank from the label's last cell to it
        res.append((s, e, what, r, gap))
    return state, res

# the toggle's left edge and the menu font's cell, from the Full Screen row (a short label: nothing touches)
rc, out, err = run(CG)
fs = [(x, y) for x, y, s in texts(err) if s == 'Full Screen']
cols = ink_cols(out, fs[0][1], fs[0][1] + 24) if fs else []
runs = []
for c in cols:
    if runs and c == runs[-1][1] + 1: runs[-1][1] = c
    else: runs.append([c, c])
TOG = runs[-1][0] if runs else 999
lab = [c for c in cols if c < TOG]
check('fit: the toggle starts at x %d, the menu font has %d px cells (Full Screen ends at x %s)' % (TOG, CELL, lab[-1] if lab else '?'),
      fs and 300 < TOG < 384 and lab and X0 + CELL * 10 < lab[-1] < X0 + CELL * 11, (TOG, lab[-1:] if lab else None))

STATES = [('Student, the top', CG, SIM, {}),
          ('Student, the last row lit', CG + ' UP UP', SIM, {}),
          ('Student, the middle rows', CG + ' DOWN DOWN DOWN DOWN DOWN DOWN', SIM, {}),
          ('Power-off Style Casio', CG + ' DOWN DOWN OK OK 4 BACK', SIM, {}),
          ('Power-off Style Your Screen', CG + ' DOWN DOWN OK OK 2 BACK', SIM, {}),
          ('Animations on, slow', CG + ' UP UP UP UP', SIM, {'SIM_MENUANIM': '3', 'SIM_ANIMSPEED': '2', 'SIM_STARTANIM': '4'}),
          ('the rows in the middle', CG + ' UP' * 9, SIM, {}),
          ('Battery Settings', BAT, SIM, {'x0': 18}),
          ('theme Dark', CG, SIM, {'SIM_THEME': 'Dark'}),
          ('theme Solarized Light', CG, SIM, {'SIM_THEME': 'Solarized Light'}),
          ('theme Dark, the last row lit', CG + ' UP UP', SIM, {'SIM_THEME': 'Dark'})]
if os.path.exists(SIMG):
    STATES += [('Advanced with giac (Level)', 'TAN UP OK', SIMG, {'SIM_ADVANCED': '1'}),
               ('Advanced with giac, Display Settings', CG, SIMG, {'SIM_ADVANCED': '1'})]
else:
    print('v1imptest: no %s: the Advanced rows are checked without giac' % SIMG)
    STATES += [('Advanced', CG, SIM, {'SIM_ADVANCED': '1'}), ('Advanced, the last row lit', CG + ' UP UP', SIM, {'SIM_ADVANCED': '1'}),
               ('Advanced (Question on HOME)', 'TAN UP OK', SIM, {'SIM_ADVANCED': '1'})]
with ThreadPoolExecutor(8) as ex:
    results = list(ex.map(lambda st: rows_fit(st[0], st[1], st[2], **st[3]), STATES))
seen = set()
for state, res in results:
    check('fit: %s: rows with something on the right (%d)' % (state, len(res)), len(res) >= (1 if 'Battery' in state or 'Level' in state else 4), res)
    for s, e, what, r, gap in res:
        seen.add(s)
        check('fit: %s: "%s" (to x %d) clear of its %s (x %d)' % (state, s, e, what, r), e <= r - 4 and gap, (e, r, gap))
check('fit: every row of the page was seen: %s' % ', '.join(sorted(seen)), {'Theme', 'Full Screen', 'Power-off', 'Start-up', 'Large Text',
      'Colour-blind Safe', 'Question on HOME', 'Battery Warning'} <= seen, sorted(seen))

# 2. name ------------------------------------------------------------------------------------------------------
rc, out, err = run(CG + ' DOWN DOWN')
t = texts(err)
row = [(x, y) for x, y, s in t if s == 'Power-off']
w, h, d = ppm(out)
litbar = row and tuple(d[3 * (w * (row[0][1] + 8) + row[0][0] - 3):][:3]) == (0, 0, 0)
check('name: from HOME, Display Settings and 3 DOWN light "Power-off"', row and litbar, t[-6:])
check('name: no "Power-off Animation" on the page', all(s != 'Power-off Animation' for x, y, s in t))
srcs = ''.join(open(os.path.join('..', 'src', f), encoding='latin1').read() for f in os.listdir('../src') if f.endswith(('.c', '.h')))
strs = re.findall(r'"((?:[^"\\\n]|\\.)*)"', re.sub(r'/\*.*?\*/', '', srcs, flags=re.S))
check('name: no string in src says "Power-off Animation" (comments may)', not [s for s in strs if 'Power-off Animation' in s])

rc, out, err = run('CATALOG ' + word('a'), SIM_SETLIST=1)
SETROWS = [l.split(' ', 1)[1].split('|') for l in err.splitlines() if l.startswith('SETROW ')]
me = [int(r[0]) for r in SETROWS if r[1] == 'Power-off']
check('search: the setting is listed as "Power-off" (Display Settings)', me and any(r[1] == 'Power-off' and r[2] == 'Display Settings' for r in SETROWS),
      [r for r in SETROWS if 'Power' in r[1]])
def find(q):
    rc, out, err = run('CATALOG ' + word(q), SIM_SEARCHLOG=1)
    s = [l for l in err.splitlines() if l.startswith('SEARCH ')]
    ids = [int(x) for x in s[-1].rsplit(':', 1)[1].split()] if s else []
    return ids.index(0xE000 + me[0]) if me and 0xE000 + me[0] in ids else None
for q in ('power off effect', 'power off', 'power off animation', 'animation'):
    p = find(q)
    check('search: %s lists it on the first page (row %s)' % (q.upper(), None if p is None else p + 1), p is not None and p < 5, p)
p = find('power off effect')
if p is not None:
    rc, out, err = run('CATALOG ' + word('power off effect') + ' DOWN' * p + ' EXE')
    rc2, out2, err2 = run(CG + ' DOWN DOWN')
    check('search: EXE on it opens Display Settings on the row, as the route does', rc == 0 and out == out2)
else:
    check('search: EXE on it opens Display Settings on the row, as the route does', False, 'not listed')

if '--previews' in sys.argv:
    from PIL import Image
    dst = os.path.join(HERE, '..', '..', 'docs', 'shots', 'v1imp')
    os.makedirs(dst, exist_ok=True)
    for name, keys, sim, kw in [('cg100plus-page-after', CG + ' DOWN DOWN', SIM, {}),
                                ('cg100plus-page-after-dark', CG + ' DOWN DOWN', SIM, {'SIM_THEME': 'Dark'}),
                                ('cg100plus-page-after-advanced-giac', CG + ' DOWN' * 4, SIMG, {'SIM_ADVANCED': '1'}),
                                ('search-power-off-after', 'CATALOG ' + word('power off'), SIM, {})]:
        if not os.path.exists(sim): continue
        rc, out, err = run(keys, sim, **kw)
        w, h, d = ppm(out)
        Image.frombytes('RGB', (w, h), d[:w * h * 3]).resize((w * 2, h * 2), Image.NEAREST).save(os.path.join(dst, name + '.png'))
    # the screens everyone sees daily, as combo9 brought them in: HOME, the start at power-on (boot3: no picture),
    # SHIFT AC's power-off (boot3's red CRT close) frame by frame, and HOME again after ON
    import tempfile, shutil
    def frames(keys, **kw):
        d = tempfile.mkdtemp(prefix='v1imp')
        rc, out, err = run(keys, SIM_FRAMEDIR=d, **kw)
        fs = sorted(f for f in os.listdir(d) if f.endswith('.ppm'))
        ims = [(f[:-4], Image.open(os.path.join(d, f)).convert('RGB')) for f in fs]
        shutil.rmtree(d)
        return ims, out
    def img(out):
        w, h, d = ppm(out)
        return Image.frombytes('RGB', (w, h), d[:w * h * 3])
    rc, out, err = run('')
    img(out).resize((768, 432), Image.NEAREST).save(os.path.join(dst, 'home.png'))
    ims, out = frames('', SIM_POWERON='1')
    sheet = [im for _, im in ims] + [img(out)]
    S = Image.new('RGB', (sum(i.width for i in sheet) + 8 * (len(sheet) - 1), max(i.height for i in sheet)), (128, 128, 128))
    x = 0
    for i in sheet: S.paste(i, (x, 0)); x += i.width + 8
    S.save(os.path.join(dst, 'startup-poweron.png'))
    ims, out = frames('SHIFT AC ON')
    pick = [ims[k] for k in sorted({0, 18, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 59, 60}) if k < len(ims)] + [('after-on', img(out))]
    cols = 5
    W1, H1 = max(i.width for _, i in pick), max(i.height for _, i in pick)
    S = Image.new('RGB', (cols * (W1 + 8) - 8, ((len(pick) + cols - 1) // cols) * (H1 + 8) - 8), (128, 128, 128))
    for k, (_, i) in enumerate(pick): S.paste(i, ((k % cols) * (W1 + 8), (k // cols) * (H1 + 8)))
    S.save(os.path.join(dst, 'poweroff-sequence.png'))

print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
