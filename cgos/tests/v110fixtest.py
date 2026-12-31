#!/usr/bin/env python3
"""V110FIXES (Sayer, 21 Dec): HOME's bar, copying a past calculation, each setting on Casio's own page.

1. home    HOME's status bar with + on is Casio's (no CATALOG hint), in Full Screen and themes too; CATALOG on HOME
           still opens search, and the tour says so on a page every new user sees
2. copy    9x9x9 EXE, UP UP: OK puts the calculation in the input line and the clipboard (the OS only puts the light
           out: cgemu 02.20); SHIFT 0 on a lit calculation or answer: Clipboard, Copy; SHIFT . pastes it in Calculate,
           Graph&Table, Equation; with + off it is the OS's
3. settings  every setting CG100+ adds, from HOME by its page and by HOME's search: the same screen, the row lit; the
           pages with + off are Casio's rows only; nothing on the old page but Level; a change made in Calculate's
           Settings is kept by a power-off with the list still open; the values' places in CG100P.CFG are 1.0.0's
4. help    Help's status bar says the angle that is set
    python3 tests/v110fixtest.py [-v]"""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
SIM = os.environ.get('SIM', '../sim/build/sim')
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


def sim(keys, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1')
    e.update(kw)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    err = p.stderr.decode('latin1')
    i = err.rfind('\nKEY ')
    return p.stdout, err[i:] if i >= 0 else err


def texts(log): return [l.split(' ', 3)[3] for l in log.splitlines() if re.match(r'TEXT \d+ \d+ .', l)]
def maths(log): return [l.split(' ', 3)[3] for l in log.splitlines() if re.match(r'(MATH|FIELD) -?\d+ \d+ .', l)]


def ppm(out):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', out)
    return int(m.group(1)), int(m.group(2)), out[m.end():]


def bar(out, y0=0, h=23):
    w, _, d = ppm(out)
    return d[3 * w * y0:3 * w * (y0 + h)]


def white(out):
    """the lit row's white letters: (first, last) rows with a black pixel at the row's left (x 3)"""
    w, h, d = ppm(out)
    return [y for y in range(24, h) if d[3 * (w * y + 3):3 * (w * y + 3) + 3] == bytes(3)]


L = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
L.update({' ': 'DOT', '+': 'DOT', '-': 'DOT'})
word = lambda s: ' '.join(L.get(c, '') for c in s.upper())

# 1. home -------------------------------------------------------------------------------------------------
for name, kw in (('Light', {}), ('Full Screen', {'SIM_FULL': '1'}), ('Dark', {'SIM_THEME': 'Dark'}), ('OLED', {'SIM_THEME': 'OLED'})):
    a, b = sim('', **kw)[0], sim('', SIM_VANILLA='1', **kw)[0]
    check('home: %s: the status bar is Casio\'s, every pixel' % name, bar(a) == bar(b))
_, log = sim('CATALOG')
check('home: CATALOG on HOME opens search', any(t.startswith('Search:') for t in texts(log)), texts(log))
_, log = sim('OK', SIM_ONBOARD='1')
check('home: the tour\'s second page says CATALOG searches', 'CATALOG' in texts(log) and any('try it now' in t for t in texts(log)), texts(log))

# 2. copy -------------------------------------------------------------------------------------------------
C = '1 9 MUL 9 MUL 9 EXE UP UP'
E9 = maths(sim(C)[1])
EXPR = E9[0]
check('copy: the calculation is lit', E9[:2] == [EXPR, '729'] and EXPR == '9\\xa99\\xa99', E9)
o, log = sim(C + ' OK')
check('copy: OK puts it in the input line', maths(log)[:3] == [EXPR, '729', EXPR] and set(maths(log)) == {EXPR, '729'}, maths(log))
check('copy: ... to run again: EXE', maths(sim(C + ' OK EXE')[1]).count('729') == 2)
check('copy: ... to edit: DEL 8 EXE is 648', maths(sim(C + ' OK DEL 8 EXE')[1]).count('648') == 1, maths(sim(C + ' OK DEL 8 EXE')[1]))
check('copy: ... at the cursor of a line being typed: 1+9x9x9 = 730', '730' in maths(sim('1 9 MUL 9 MUL 9 EXE 1 PLUS UP UP OK EXE')[1]))
check('copy: ... and in the clipboard: AC, SHIFT . is it again', maths(sim(C + ' OK AC SHIFT DOT')[1])[-1:] == [EXPR])
for what, keys, want in (('a calculation', C, EXPR), ('an answer', C + ' DOWN', '729')):
    _, log = sim(keys + ' SHIFT 0')
    check('copy: SHIFT 0 on %s: Clipboard, Copy' % what, [t for t in texts(log) if t in ('Clipboard', 'Copy', 'Cut')] == ['Clipboard', 'Copy'], texts(log))
    before, after = sim(keys)[0], sim(keys + ' SHIFT 0 BACK')[0]
    check('copy: ... BACK: the screen as it was', before == after)
    cp = keys + ' SHIFT 0 OK'
    m = maths(sim(cp + ' SHIFT DOT')[1])
    check('copy: ... pasted at once: SHIFT .', m.count(want) >= 2 and m[:2] == [EXPR, '729'], m)
    m = maths(sim(cp + ' HOME 1 SHIFT DOT')[1])
    check('copy: ... pasted on a new Calculate line', m.count(want) >= 2, m)
    m = maths(sim(cp + ' HOME 5 SHIFT DOT')[1])
    check('copy: ... pasted in Graph&Table', want in m or any(want in t for t in m), m)
    m = maths(sim(cp + ' HOME 2 DOWN DOWN OK SHIFT DOT')[1])
    check('copy: ... pasted in Equation\'s Solver', any(want in t for t in m), m)
v, log = sim(C + ' OK', SIM_VANILLA='1')
check('copy: + off: OK only puts the light out, as the OS', maths(log) == [EXPR, '729'], maths(log))
check('copy: + off: ... nothing in the clipboard', maths(sim(C + ' OK SHIFT DOT', SIM_VANILLA='1')[1]) == [EXPR, '729'])
check('copy: + off: SHIFT 0 does nothing on a lit line, as the OS', sim(C + ' SHIFT 0', SIM_VANILLA='1')[0] == sim(C, SIM_VANILLA='1')[0])
m = maths(sim('1 1 FRAC 2 RIGHT PLUS 1 FRAC 3 EXE UP UP OK EXE')[1])
check('copy: fractions too: 1/2+1/3 again', '(1)\\xb9(2)+(1)\\xb9(3)' in m and m.count('(5)\\xb9(6)') == 2, m)
_, log = sim('CATALOG ' + word('copy'))
check('copy: found from HOME\'s search', any('Copy an Answer' in t for t in texts(log)), texts(log))

# 2b. EXE on an old calculation (v200stop): copied as OK does; Settings: Work Out Again is Casio's way ------
SETOLD = '1 SETTINGS UP OK DOWN OK '               # its list open, the second choice
o1, log = sim(C + ' EXE')
check('old line: EXE on a lit calculation is OK: the same screen', ppm(o1)[2] == ppm(sim(C + ' OK')[0])[2] and maths(log)[:3] == [EXPR, '729', EXPR], maths(log))
check('old line: ... EXE again works it out as a new line', maths(sim(C + ' EXE EXE')[1]).count('729') == 2)
check('old line: ... at the cursor of a line being typed: 1+9x9x9 = 730', '730' in maths(sim('1 9 MUL 9 MUL 9 EXE 1 PLUS UP UP EXE EXE')[1]))
check('old line: ... and in the clipboard', maths(sim(C + ' EXE AC SHIFT DOT')[1])[-1:] == [EXPR])
m = maths(sim(C + ' LEFT DEL 8 EXE')[1])
check('old line: LEFT opens it, EXE there works it out in place', m.count('648') == 1 and '729' not in m, m)
v = sim(C + ' EXE', SIM_VANILLA='1')
check('old line: + off: EXE does not copy it, as the OS', maths(v[1])[-1:] != [EXPR] and ppm(v[0])[2] != ppm(o1)[2], maths(v[1]))
with tempfile.TemporaryDirectory() as st:
    sim('1', SIM_STORE=st)
    sim(SETOLD + 'BACK HOME', SIM_STORE=st)
    a, log = sim('HOME 1 ' + C[2:] + ' EXE', SIM_STORE=st)
check('old line: Work Out Again, kept over an exit: EXE as the OS\'s', ppm(a)[2] == ppm(v[0])[2], maths(log))
for w in ('copy', 'history', 'redo'):
    _, log = sim('CATALOG ' + word(w))
    check('old line: HOME\'s search for "%s" finds the setting' % w, any('Old Calculations' in t for t in texts(log)), texts(log))

# 3. settings ---------------------------------------------------------------------------------------------
SYS = lambda n: 'TAN' + ' DOWN' * n + ' OK'
FONTS = SYS(4) + ' DOWN' * 6 + ' OK'         # (V210FONTS: a page of its own)
ROWS = [   # name, page's title, keys from HOME
    ('Theme', 'Display Settings', SYS(4) + ' DOWN'), ('Full Screen', 'Display Settings', SYS(4) + ' DOWN' * 2),
    ('Power-off', 'Display Settings', SYS(4) + ' DOWN' * 3), ('Large Text', 'Display Settings', SYS(4) + ' DOWN' * 5),
    ('Question Pages', 'Fonts', FONTS + ' DOWN' * 3), ('Notes and Working', 'Fonts', FONTS + ' DOWN' * 4), ('Bold Maths', 'Display Settings', SYS(4) + ' DOWN' * 7), ('Colour-blind Safe', 'Display Settings', SYS(4) + ' DOWN' * 8), ('Question on HOME', 'System > CG100+', SYS(10) + ' DOWN'),      # (V200UX: with CG100+'s other rows)
   
    ('Power Mode', 'Power Properties', SYS(5) + ' DOWN' * 2), ('Start in CG100+', 'Power Properties', SYS(5) + ' DOWN' * 3),
    ('Battery Warning', 'Battery Settings', SYS(6) + ' DOWN' * 2),
    ('Answer Form', 'Calculate Settings', '1 SETTINGS' + ' DOWN' * 10), ('Unlimited Integers', 'Calculate Settings', '1 SETTINGS' + ' DOWN' * 11),
    ('Exact ln and e', 'Calculate Settings', '1 SETTINGS' + ' DOWN' * 12), ('Error Reasons', 'Calculate Settings', '1 SETTINGS' + ' DOWN' * 13),
    ('Lowercase Letters', 'Calculate Settings', '1 SETTINGS' + ' DOWN' * 14),
    ('Old Calculations', 'Calculate Settings', '1 SETTINGS' + ' DOWN' * 15)]


def row(r):
    name, page, keys = r
    out, log = sim(keys)
    t = texts(log)
    s_out, s_log = sim('CATALOG ' + word(name))
    found = texts(s_log)
    k = next((i for i, x in enumerate([x for x in found if not x.startswith('Search:')]) if x.split('  ')[0] == name), None)
    where = next((x for x in found if x.split('  ')[0] == name), '')
    o2, l2 = sim('CATALOG ' + word(name) + ' DOWN' * (k or 0) + ' OK')
    return name, page, t, where, o2 == out, texts(l2), out, o2


for name, page, t, where, same, t2, out, o2 in ThreadPoolExecutor(8).map(row, ROWS):
    label = name + (':' if page == 'Power Properties' else '')
    check('settings: %s is on %s' % (name, page), label in t and (page.split(' > ')[-1] in t or 'Settings' in t or page == 'Calculate Settings'), t)
    check('settings: %s: search says %s' % (name, page), where == name + '  ' + page or where == name, where)
    if page == 'Calculate Settings':        # (over HOME, not Calculate: the popup's own box; the row on its page)
        check('settings: %s: search opens its list with it' % name, name in t2 and 'Settings' in t2, t2)
    else:
        check('settings: %s: search opens its page with it lit, as the keys do' % name, same)
for n, page, want in ((4, 'Display Settings', []), (5, 'Power Properties', ['Auto Power Off:', 'Backlight:']),
                      (6, 'Battery Settings', ['Alkaline batteries'])):
    t = texts(sim(SYS(n), SIM_VANILLA='1')[1])       # (Display Settings: V110KEYS, the slider at once, its words in the picture: v110keystest)
    names = [x for x in t if x not in (page, '10 Min.', '30 Sec.', '60 Min.', '1 Min.', '3 Min.')]
    check('settings: + off: %s has Casio\'s rows only' % page, names == want, t)
t = texts(sim('1 SETTINGS UP', SIM_VANILLA='1')[1])
check('settings: + off: Calculate\'s Settings end at FORMAT Key', 'FORMAT Key' in t and 'Lowercase Letters' not in t, t)
t = texts(sim('TAN UP')[1])
check('settings: System\'s rows are Casio\'s ten, then CG100+ (My Subjects is on its page)', t[-2:] == ['User Name', 'CG100+'], t)
for keys, name, page in (('1 SETTINGS UP OK DOWN OK SHIFT AC', 'Old Calculations', 0), ('1 SETTINGS UP UP OK SHIFT AC', 'Lowercase Letters', 0), ('1 SETTINGS UP UP UP OK SHIFT AC', 'Error Reasons', 0)):
    with tempfile.TemporaryDirectory() as st:
        sim('1', SIM_STORE=st)
        sim(keys, SIM_STORE=st)
        a = sim('HOME 1 SETTINGS UP', SIM_STORE=st)[0]
    check('settings: %s changed and switched off with the list open: kept' % name, ppm(a)[2] != ppm(sim('1 SETTINGS UP')[0])[2])
enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', enum[enum.index('SI_ANGLE,', re.search(r'enum\s*\{', enum).end()):enum.index('SI_COUNT')])
PLACES = open('v110fix_places.txt').read().split()
check('settings: CG100P.CFG: every value where 1.0.0 to 1.1.0 had it (%d of them)' % len(PLACES), SI[:len(PLACES)] == PLACES,
      [(a, b) for a, b in zip(SI, PLACES) if a != b][:4])

# 4. help -------------------------------------------------------------------------------------------------
deg, rad = sim('1')[0], sim('1', SIM_RAD='1')[0]
check('help: Deg in Degree', bar(sim('1 SHIFT TOOLS OK', SIM_HELP='1')[0]) == bar(deg) and bar(deg) != bar(rad))
check('help: Rad in Radian', bar(sim('1 SHIFT TOOLS OK', SIM_RAD='1', SIM_HELP='1')[0]) == bar(rad))

print('v110fixtest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
