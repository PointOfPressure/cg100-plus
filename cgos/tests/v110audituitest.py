#!/usr/bin/env python3
"""V110AUDITUI (22 Dec): what the last look over HOME, search, settings, themes, lists and power off found.

1. off      a function typed in Graph&Table or Dyna Graph is there after a power off and a new start of CG100+ (it was
            kept only when the app was left); the row half typed is not; leaving Dyna Graph keeps Graph&Table's switches
2. dialog   a name longer than its line moves left under the cursor (it ran out of the panel, and Geometry's Text of
            17 to 31 letters went over the stack); [CATALOG]: Input Symbol opens Casio's four symbols (cgemu 02.20)
3. message  a line longer than the message's panel goes on in the next, inside the panel; "\\n" is a new line, not a P
4. themes   the tab bar's right arrow whole and in one colour with the last tab active; no light corner under the tab
5. tools    Theme list, New Theme lit: TOOLS has Theme Files only (Edit and Copy opened Theme Files)
6. pages    PGUP and PGDOWN in the lists, as on the OS (cgemu): the last row shown, then a page further
7. fields   SHIFT 0 and SHIFT . with nothing copied leave a value as it is; SHIFT or ALPHA goes after one key (cgemu)
8. files    a My files page with maths signs shows them (they were ?)
9. search   Conic Graphs and Geometry opened from HOME's search: BACK is the results again
10. tour    the version on it is 2.0.0
    python3 tests/v110audituitest.py [-v]          (SIM=... another build)"""
import os, re, shutil, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
SIM = os.path.abspath(os.environ.get('SIM', '../sim/build/sim'))
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


def sim(keys, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_PANEL='1')
    e.update(kw)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    err = p.stderr.decode('latin1')
    i = err.rfind('\nKEY ')
    return p.returncode, p.stdout, err[i:] if i >= 0 else err


def rows(log): return [(int(x), int(y), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log, re.M)]
def texts(log): return [t for _, _, t in rows(log)]
def maths(log): return [t for t in re.findall(r'^(?:MATH|FIELD) -?\d+ -?\d+ (.*)$', log, re.M)]


def pix(out):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', out)
    w, d = int(m.group(1)), out[m.end():]
    return lambda x, y: tuple(d[3 * (w * y + x):3 * (w * y + x) + 3])


LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
LET[' '] = 'DOT'
def word(w): return ' '.join(LET[c] for c in w)
def search(w): return 'CATALOG ' + word(w) + ' EXE'
tmp = tempfile.mkdtemp(prefix='v110aui')

#--- 1. power off -------------------------------------------------------------------------------
def off(name, keys, then=''):
    d = os.path.join(tmp, name)
    os.mkdir(d)
    sim(keys + ' SHIFT AC', SIM_STORE=d)
    return sim(then, SIM_STORE=d)
r = off('gt', '5 XTT SQUARE EXE XTT PLUS 1 EXE')
want = sim('5 XTT SQUARE EXE XTT PLUS 1 EXE UP UP')
check('off: Graph&Table: y1 and y2 are there after a new start', r[1] == want[1] and len(maths(want[2])) >= 2, (maths(r[2]), maths(want[2])))
r = off('gthalf', '5 XTT SQUARE EXE XTT PLUS 1')
check('off: a row half typed: the rows before it are there', r[1] == sim('5 XTT SQUARE EXE UP')[1], maths(r[2]))
r = off('gtwin', '5 XTT SQUARE EXE NEXTTAB')
check('off: with the View Window open: y1 is there', any('2' in t for t in maths(r[2])) and maths(r[2]) == maths(sim('5 XTT SQUARE EXE UP')[2]), maths(r[2]))
r = off('dyna', 'XTT XTT SQUARE EXE')
check('off: Dyna Graph: y1 is there', r[1] == sim('XTT XTT SQUARE EXE UP')[1], maths(r[2]))
# Dyna Graph has its own switches: leaving it must not change Graph&Table's
a = sim('5 XTT SQUARE EXE HOME XTT HOME 5')
b = sim('5 XTT SQUARE EXE UP HOME 5')
check("Dyna Graph left: Graph&Table's switches as they were", a[1] == b[1])

#--- 2. the name dialog -------------------------------------------------------------------------
NEW = 'TAN DOWN DOWN DOWN DOWN EXE DOWN EXE UP EXE '            # Theme list, New Theme
long_ = sim(NEW + 'UP EXE AC ' + word('G' * 15))
t = [t for t in texts(long_[2]) if set(t) == {'G'}]
check('dialog: a 15-letter theme name: the letters that fit its line', t and len(t[-1]) == 8, t)
full = sim(NEW + 'UP EXE AC ' + word('G' * 15) + ' EXE')
check('dialog: the whole name is kept', 'G' * 15 in texts(full[2]), texts(full[2])[-8:])
r = sim(NEW + 'UP EXE AC ' + word('ABCDEFGHIJKLMNO') + ' LEFT' * 15)
check('dialog: LEFT to the start shows the first letters', 'ABCDEFGH' in texts(r[2]), texts(r[2])[-8:])
r = sim(NEW + 'UP EXE AC ' + word('GAGAGAGA'))
check('dialog: 8 letters: as it was', 'GAGAGAGA' in texts(r[2]))
GT = 'COMMA TOOLS PREVTAB PREVTAB ALPHA POW '      # (the + 's TOOLS: View, D)
r = sim(GT + word('GA' * 10))
check('dialog: Geometry, Text, 20 letters: the last 15 (cgemu)', r[0] == 0 and 'AGAGAGAGAGAGAGA' in texts(r[2]), (r[0], texts(r[2])[-6:]))
r = sim(GT + word('GA' * 16) + ' EXE')
check('dialog: 31 letters: no crash, the text on the page', r[0] == 0 and ('GA' * 16)[:31] in texts(r[2]), (r[0], texts(r[2])[-3:]))
r = sim(GT + 'CATALOG')
check('dialog: [CATALOG]: Input Symbol: the four signs', texts(r[2])[-8:].count('Catalog') == 1 and all(s in texts(r[2]) for s in ("'", '*', '/')), texts(r[2])[-8:])
r = sim(GT + 'XTT CATALOG 1 CATALOG 2 CATALOG DOWN DOWN EXE SQUARE')
check("dialog: picked signs go in at the cursor: A'*/E", "A'*/E" in texts(r[2]), texts(r[2])[-4:])

#--- 3. messages --------------------------------------------------------------------------------
for w, whole, tail in (('PMCC', 'r is -1 to 1 only; r>0: rise, r<0: fall', 'r<0: fall'), ('GIVEN', None, 'in B'), ('INTERQUARTILE', 'Statistics: data in List 1, Results:', 'Results:')):
    r = sim(search(w))
    l = [t for x, y, t in rows(r[2]) if x == 72]
    check('message: %s: its long line goes on in the next' % w, l and whole not in l and tail in l, l)
    # the frame's right side (x 360-361 at the panel's middle rows) is one unbroken black line
    p = pix(r[1])
    check('message: %s: the frame whole on the right' % w, any(all(p(x, y) == (0, 0, 0) for y in range(95, 165)) for x in range(357, 365)))
r = sim(search('TANGENT')[:-3] + 'DOWN EXE')
check('message: a line that just fits stays one line', any(t.endswith('TOOLS >') for t in texts(r[2])), texts(r[2])[-4:])
AP = '1 SHIFT CATALOG ' + word('ARITHMETIC SEQUENCE') + ' EXE '
r = sim(AP + '3 COMMA 7 COMMA 1 2 EXE')
l = [(x, y, t) for x, y, t in rows(r[2]) if x == 72]
check('message: a new line in the words is a new line', [t for _, _, t in l][-2:] == ['Not arithmetic: the', 'differences are not equal'], l)

#--- 4. the tab bar in a theme ------------------------------------------------------------------
for th in ('Dark', 'Femboy Dark', 'OLED'):
    for name, keys in (('Memory', 'COS NEXTTAB'), ('Calculate', '1 PREVTAB')):
        light = pix(sim(keys)[1])
        p = pix(sim(keys, SIM_THEME=th)[1])
        W = (248, 252, 248)
        arrow = {p(x, y) for y in range(198, 214) for x in range(368, 388) if light(x, y) == W}
        check('theme %s: %s, last tab: the arrow in one colour' % (th, name), len(arrow) == 1, arrow)
        tab = p(330, 200)
        low = {p(x, 219) for x in range(300, 366)}
        check('theme %s: %s: no light corner under the tab' % (th, name), all(max(c) < 250 for c in low), low)

#--- 5. TOOLS on New Theme ----------------------------------------------------------------------
r = sim('TAN DOWN DOWN DOWN DOWN EXE DOWN EXE UP TOOLS')
check('Theme list, New Theme: TOOLS is Theme Files only', 'Theme Files' in texts(r[2]) and not any(t in ('Edit', 'Copy and Edit', 'Copy', 'Delete Theme') for t in texts(r[2])), texts(r[2])[-6:])

#--- 6. PGUP and PGDOWN -------------------------------------------------------------------------
same = [    # (name, keys with PGDOWN / PGUP, the same place by arrows)
    ('System Manager', 'TAN PGDOWN EXE', 'TAN DOWN DOWN DOWN DOWN DOWN DOWN EXE'),
    ('System Manager, twice', 'TAN PGDOWN PGDOWN EXE', 'TAN UP EXE'),
    ('System Manager, PGUP back', 'TAN PGDOWN PGDOWN PGUP PGUP EXE', 'TAN EXE'),
    ('Display Settings', 'TAN DOWN DOWN DOWN DOWN EXE PGDOWN PGDOWN PGDOWN', 'TAN DOWN DOWN DOWN DOWN EXE UP'),
    ('Power Properties', 'TAN DOWN DOWN DOWN DOWN DOWN EXE PGDOWN PGDOWN EXE', 'TAN DOWN DOWN DOWN DOWN DOWN EXE UP EXE'),
    ('Reset', 'TAN EXE PGDOWN PGDOWN EXE', 'TAN EXE UP EXE'),
    ('Theme', 'TAN DOWN DOWN DOWN DOWN EXE DOWN EXE UP PGDOWN', 'TAN DOWN DOWN DOWN DOWN EXE DOWN EXE UP' + ' DOWN' * 6),
    ('Main Memory', 'COS PGDOWN', 'COS DOWN'),
    ('Formulae', '1 CATALOG FRAC PGDOWN PGDOWN EXE', '1 CATALOG FRAC UP EXE'),
]
for n, k, l in same:
    a, b, c = sim(k), sim(l), sim(k.replace('PGDOWN', '').replace('PGUP', ''))
    check('pages: %s' % n, a[1] == b[1], (texts(a[2])[-4:], texts(b[2])[-4:]))

#--- 7. value fields ----------------------------------------------------------------------------
for n, base in (('Equation', '2 EXE EXE 3 EXE LEFT'), ('Distribution', '3 EXE DOWN DOWN'), ('Statistics', '4 5 EXE UP')):
    b = sim(base, SIM_VANILLA='1')
    for k, w in (('SHIFT 0', 'SHIFT 0'), ('SHIFT DOT', 'SHIFT . with nothing copied')):
        r = sim(base + ' ' + k, SIM_VANILLA='1')       # (+ on: SHIFT 0 over an answer is Clipboard, Copy)
        check('fields: %s: %s leaves the value' % (n, w), r[1] == b[1], (texts(r[2])[-5:], maths(r[2])))
for n, base in (('Equation', '2 EXE EXE 3 EXE LEFT'), ('Distribution', '3 EXE DOWN DOWN')):
    for m in ('SHIFT', 'ALPHA'):
        check('fields: %s: %s goes after one key' % (n, m), sim(base + ' ' + m + ' UP DOWN')[1] == sim(base + ' UP DOWN')[1])

#--- 8. My files --------------------------------------------------------------------------------
d = os.path.join(tmp, 'files')
os.makedirs(os.path.join(d, 'My files'))
open(os.path.join(d, 'My files', 'Roots.txt'), 'w', encoding='utf-8').write('\u221a3 \u2248 \u222b \u03a3 \u0394 \u221e \u2192\n\u03b1 \u03b2 \u03bb \u03bc \u03c3\n')
r = sim('CATALOG 7 MINUS OK EXE', SIM_STORE=d)
tx = ' '.join(texts(r[2]))
check('files: a page with roots, sums and Greek letters: none is ?', '3' in tx and '?' not in tx, texts(r[2])[-6:])
check('files: they are the OS\'s own signs', '\x863' in tx.replace('\\x86', '\x86'), texts(r[2])[-6:])

#--- 9. BACK to the results ---------------------------------------------------------------------
for w in ('CONIC GRAPHS', 'GEOMETRY'):
    back = sim(search(w) + ' BACK')
    check('search: %s: BACK is the results again' % w, any(t.startswith('Search: ') for t in texts(back[2])), texts(back[2])[-5:])
check('from HOME: BACK in Geometry stays there', not any(t.startswith('Search') for t in texts(sim('COMMA BACK')[2])))

#--- 10. the tour -------------------------------------------------------------------------------
r = sim('RIGHT RIGHT RIGHT', SIM_ONBOARD='1', SIM_FULLDEF='1')
check('tour: Also new in 2.0.0', 'Also new in 2.0.0' in texts(r[2]), texts(r[2])[:4])

shutil.rmtree(tmp, 1)
print('v110audituitest: passed %d of %d' % (passed, total))
