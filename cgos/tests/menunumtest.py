#!/usr/bin/env python3
"""Menu Numbers (System > CG100+, off as it starts): the numbers of the full-screen menus. docs/reports/REPORT-v200menunum.md
    tests/menunumtest.py [-v] [part ...]
1. off      no number in any of them, the words where they always were, the number keys do nothing; the + off: the setting changes nothing
2. look     on: each row's number is the badge of Casio's own lists, pixel for pixel: in a row of the pop-up lists (Variable > Alpha, which has
            1 to 9, 0 and A to S), as far from the row's end and from the words; on lit and unlit rows, in Light and in the dark themes; the words
            of every row begin in the same column; a row cut by the screen's end has it cut there
3. keys     a row's number opens what DOWN to it and EXE open: 1 to 9, 0, then the letters, with ALPHA and (to L) without; past the last row nothing
4. apart    Show Option Numbers is the pop-ups' alone, Menu Numbers the menus'; Geometry (Casio's own lists) is the same either way, Financial's list is one of the menus
5. setting  its row, its words in HOME's search, kept in the file, an older file has it off
6. popups   Casio's lists past the 15th row: the letters F on, their keys, as measured on OS 02.20, the + off too
7. past Z  V210KEYS39: a list longer than 36 rows (Catalog > Algebra): the keys with a space, " and Ans in red are rows 37 to 39, with ALPHA or
            without; their badges are there; the + off: no badge, the keys pick nothing
Prints 'passed N of M'."""
import onbcfg
import scratch
import io, os, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM, VERB = os.path.abspath('../sim/build/sim'), '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['off', 'look', 'keys', 'apart', 'setting', 'popups', 'pastz']
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:300]))
def sim(app, keys, **e):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=dict(env, SIM_APP=app, SIM_TEXTLOG='1', **{k: str(v) for k, v in e.items()}))
    if p.returncode: return None, 'rc %d' % p.returncode
    return Image.open(io.BytesIO(p.stdout)).convert('RGB'), p.stderr.decode('latin-1')
def pic(app, keys, **e): return sim(app, keys, **e)[0]
def same(a, b): return a is not None and b is not None and a.size == b.size and a.tobytes() == b.tobytes()
def par(jobs):
    """[(name, f)]: f() is the check, or (it, why)"""
    for (name, _), r in zip(jobs, pool.map(lambda j: j[1](), jobs)): check(name, *(r if isinstance(r, tuple) else (r,)))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
Q = lambda words: 'HOME CATALOG ' + ' '.join(LET[c] for c in words)         # HOME's search
LABEL = '1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def key(i, alpha=True): return LABEL[i] if i < 10 else ('ALPHA ' if alpha else '') + LET[LABEL[i]]
ON = dict(SIM_MENUNUM=1)
GCSE = dict(SIM_SUBJ='maths,gcse')
# the menu: its app, the keys that open it, its rows, the first row's top, a row's height, what else; 0 to 3 of its rows the + off has
# (DOWN UP: the simulator started in an app takes that app's own HOME key, pressed first, for the one that opened it)
MENUS = {
    'Equation': ('equation', 'DOWN UP', 10, 48, 48, {}, 3), 'Distribution': ('dist', 'DOWN UP', 10, 48, 48, {}, 3),
    'Degree of Inequality': ('numineq', 'DOWN UP', 3, 96, 24, {}, 3), 'Type of Inequality': ('numineq', 'EXE', 4, 96, 24, {}, 3),
    'Database': ('os', 'HOME SQRT', 4, 48, 48, {}, 2), 'Physical Constants': ('os', 'HOME SQRT DOWN EXE', 6, 48, 24, {}, 3),
    'Formulae': ('os', 'HOME SQRT DOWN DOWN DOWN EXE', 5, 48, 24, {}, 0), 'Formulae, Edexcel': ('os', 'HOME SQRT DOWN DOWN DOWN EXE', 7, 48, 24, dict(SIM_BOARD=1), 0),
    'Conic Graphs': ('os', 'HOME 8', 3, 48, 48, {}, 3), 'Conic Graphs, Cartesian': ('os', 'HOME 8 EXE', 9, 48, 48, {}, 3), 'Conic Graphs, Polar': ('os', 'HOME 8 DOWN EXE', 15, 48, 48, {}, 3),
    'Prob Sim': ('os', 'HOME SIN', 6, 48, 48, {}, 3),
    'Chemistry': ('os', Q('CHEMISTRY') + ' EXE', 8, 48, 24, {}, 0), 'Amount of Substance': ('os', Q('CHEMISTRY') + ' EXE EXE', 21, 48, 24, {}, 0),
    'Biology': ('os', Q('BIOLOGY') + ' EXE', 10, 48, 24, {}, 0), 'Physics': ('os', Q('PHYSICS') + ' EXE', 17, 48, 24, {}, 0),
    'GCSE Maths': ('os', Q('GCSE MATHS') + ' EXE', 17, 48, 24, GCSE, 0), 'GCSE Algebra': ('os', Q('GCSE MATHS') + ' EXE DOWN DOWN DOWN DOWN DOWN EXE', 9, 48, 24, GCSE, 0),
    'Computer Science': ('os', Q('COMPUTER SCIENCE') + ' EXE', 8, 48, 24, {}, 0), 'Binary, Files, Bits': ('os', Q('COMPUTER SCIENCE') + ' EXE EXE', 9, 48, 24, {}, 0)}
def go(name, more='', **e):
    app, keys, n, y, h, env, _ = MENUS[name]
    return pic(app, (keys + ' ' + more).strip(), **dict(env, **e))
def shown(name, at):
    """with row at lit after DOWN from the first: the rows on show, [(row, its top)], those that are whole and one that is cut"""
    _, _, n, y0, h, _, _ = MENUS[name]
    end = 216 if h == 24 or name == 'Database' else 192
    if h == 24 and y0 == 96: end = 192
    vis = (end - y0) // h
    top = max(0, at - vis + 1)
    return [(top + r, y0 + h * r) for r in range(vis + 1) if top + r < n and y0 + h * r < end], end

# --- off
if 'off' in PARTS:
    J = []
    for name, (app, keys, n, y0, h, env, vn) in MENUS.items():
        def plain(name=name, n=n):
            """left of the words nothing but the row's own colour (they begin at 18, or an icon at 8)"""
            bad = []
            for at in {0, 1, n - 1}:
                im = go(name, 'DOWN ' * at)
                rows, end = shown(name, at)
                for i, y in rows:
                    c = {im.getpixel((x, yy)) for x in range(0, 7 if name == 'Database' else 17) for yy in range(y + 1, min(y + h - 1, end))}
                    if c != {im.getpixel((0, y + 1))}: bad.append((at, i, c))
            return not bad, bad
        J.append(('off: %s: no number' % name, plain))
        for i in range(n):
            J.append(('off: %s: %s does nothing' % (name, key(i)), lambda name=name, i=i: same(go(name, 'DOWN UP ' + key(i) + (' SHIFT SHIFT' if i > 9 else '')), go(name, 'DOWN UP' + (' SHIFT SHIFT' if i > 9 else '')))))
        if vn:
            J.append(('+ off: %s: the setting changes nothing' % name, lambda name=name: same(go(name, SIM_VANILLA=1), go(name, SIM_VANILLA=1, **ON))))
            J += [('+ off: %s: %s does nothing' % (name, key(i)), lambda name=name, i=i: same(go(name, 'DOWN UP ' + key(i), SIM_VANILLA=1, **ON), go(name, 'DOWN UP', SIM_VANILLA=1))) for i in range(vn)]
    par(J)

# --- look
def badge(im, x, y, lit):
    """the 18 x 18 disc at x, y as it is there: where the words' colour is"""
    back = im.getpixel((x - 2, y + 1))
    return tuple(tuple(im.getpixel((x + c, y + r)) != back for c in range(18)) for r in range(18)), back
def casio(theme):
    """the badges of Casio's list (Variable > Alpha), row 0 to 28: a row's bar begins at x 31, its disc at 43, 0 to 17 rows under y 72 + 25 k"""
    out = {}
    for at in range(0, 29):
        im = pic('calc', '1 VARIABLE 1' + ' DOWN' * at, SIM_THEME=theme)
        out[at, True] = badge(im, 43, 72 + 25 * min(at, 4), True)
        i = at - 1 if at else 1
        out[i, False] = badge(im, 43, 72 + 25 * (min(at, 4) - 1 if at else 1), False)
    return out
if 'look' in PARTS:
    THEMES = ['Light', 'Dark', 'Femboy Dark']
    ref = dict(zip(THEMES, pool.map(casio, THEMES)))
    check('look: Casio\'s list has a badge on rows 1 to S', all(sum(map(sum, ref['Light'][i, s][0])) > 150 for i in range(28) for s in (True, False)))
    check('look: a lit one and an unlit one have the same shape', all(ref['Light'][i, True][0] == ref['Light'][i, False][0] for i in range(28)))
    J = []
    for name, (app, keys, n, y0, h, env, _) in MENUS.items():
        for th in THEMES:
            def looks(name=name, n=n, h=h, th=th):
                bad = []
                for at in range(n):
                    im = go(name, 'DOWN ' * at, SIM_THEME=th, **ON)
                    rows, end = shown(name, at)
                    for i, y in rows:
                        d = y + (h - 18) // 2
                        if d + 18 > min(end, im.size[1]):         # (cut by the end of the page: as much of it as there is)
                            k = max(0, min(end, im.size[1]) - d)
                            back = im.getpixel((2, y + 2))
                            got = [[im.getpixel((12 + c, d + r)) != back for c in range(18)] for r in range(k)]
                            if got != [list(q) for q in ref[th][i, False][0][:k]]: bad.append(('cut', at, i))
                            continue
                        got, back = badge(im, 12, d, i == at)
                        if got != ref[th][i, i == at][0]: bad.append((at, i, 'shape'))
                        if any(im.getpixel((x, yy)) != back for x in (*range(1, 12), *range(30, 36)) for yy in range(y + 3, min(y + h - 3, end))): bad.append((at, i, 'room beside it'))
                return not bad, bad
            J.append(('look: %s, %s: Casio\'s badges, 12 px from the end, 6 px to the words' % (name, th), looks))
        def column(name=name, n=n):
            """a name's place is that of the same name with the numbers off, 18 px on: every row alike"""
            x = set()
            for at in range(n):
                _, log = sim(app0(name), MENUS[name][1] + ' DOWN' * at, **dict(MENUS[name][5], **ON))
                last = log[log.rfind('KEY '):]
                x |= {l.split()[1] for l in last.splitlines() if l.startswith('TEXT ') and rowtext(name, l)}
            return len(x) == 1, x
        if not name.startswith('Conic Graphs,'): J.append(('look: %s: the words of every row begin in one column' % name, column))
    def app0(name): return MENUS[name][0]
    def rowtext(name, l):
        _, x, y, t = l.split(' ', 3)
        _, _, _, y0, h, _, _ = MENUS[name]
        return int(x) < 80 and y0 <= int(y) < shown(name, 0)[1]
    par(J)
    # the colours: the words' own
    def inks(name, th):
        im = go(name, SIM_THEME=th, **ON); y = MENUS[name][3]; h = MENUS[name][4]
        p = pic('calc', '1 VARIABLE 1', SIM_THEME=th)
        a = [im.getpixel((14, y + h // 2 - 4)), im.getpixel((14, y + h + h // 2 - 4))]
        return a == [p.getpixel((45, 77)), p.getpixel((45, 102))], a
    par([('look: %s, %s: the colours of Casio\'s list on a lit and an unlit row' % (n, t), lambda n=n, t=t: inks(n, t)) for n in ('Equation', 'Chemistry', 'Physical Constants') for t in THEMES])

# --- keys
if 'keys' in PARTS:
    J = []
    for name, (app, keys, n, y0, h, env, _) in MENUS.items():
        for i in range(n):
            for alpha in ([True, False] if i > 9 else [True]):
                J.append(('keys: %s: %s opens row %d' % (name, key(i, alpha), i + 1),
                          lambda name=name, i=i, alpha=alpha: (lambda a, b, c: same(a, b) and not same(a, c))(go(name, key(i, alpha), **ON), go(name, 'DOWN ' * i + 'EXE', **ON), go(name, 'DOWN ' * i, **ON))))
        J.append(('keys: %s: %s, past its last row, does nothing' % (name, key(n)), lambda name=name, n=n: same(go(name, 'DOWN UP ' + key(n) + ' SHIFT SHIFT', **ON), go(name, 'DOWN UP SHIFT SHIFT', **ON))))
    J.append(('keys: 7 after ALPHA is no 7', lambda: same(go('GCSE Maths', 'ALPHA 7', **ON), go('GCSE Maths', '', **ON))))
    J.append(('keys: a number after SHIFT opens nothing', lambda: same(go('GCSE Maths', 'SHIFT 2 SHIFT SHIFT', **ON), go('GCSE Maths', 'SHIFT SHIFT', **ON))))
    par(J)

# --- apart
if 'apart' in PARTS:
    OFF = Q('SHOW OPTION NUMBERS') + ' EXE EXE HOME '
    LIST = 'HOME 1 1 VARIABLE'
    par([('apart: Menu Numbers off: Casio\'s lists have theirs', lambda: same(pic('os', LIST), pic('os', LIST, **ON))),
         ('apart: Show Option Numbers off: Casio\'s lists have none', lambda: not same(pic('os', OFF + LIST), pic('os', LIST))),
         ('apart: Show Option Numbers off: the menus still have theirs', lambda: same(pic('os', OFF + 'HOME SQRT', **ON), pic('os', 'HOME SQRT', **ON))),
         ('apart: Show Option Numbers off: and their keys', lambda: same(pic('os', OFF + 'HOME SQRT 4 2', **ON), pic('os', 'HOME SQRT 4 2', **ON))),
         ('apart: both off: nothing', lambda: same(pic('os', OFF + 'HOME SQRT'), pic('os', 'HOME SQRT')))]
        + [('apart: Geometry: the same either way (%s)' % (k or 'as it opens'), lambda k=k: same(pic('os', 'HOME COMMA ' + k), pic('os', 'HOME COMMA ' + k, **ON))) for k in ('', '2', 'TOOLS')]
        # (Financial's list is a menu as the others: numbers with the setting only, and then its keys)
        + [('apart: Financial: numbers with the setting only', lambda: not same(pic('os', 'HOME EXP'), pic('os', 'HOME EXP', **ON))),
           ('apart: Financial: off, a number key does nothing', lambda: same(pic('os', 'HOME EXP 2'), pic('os', 'HOME EXP'))),
           ('apart: Financial: on, 2 opens the second row', lambda: same(pic('os', 'HOME EXP 2', **ON), pic('os', 'HOME EXP DOWN OK', **ON)) and not same(pic('os', 'HOME EXP 2', **ON), pic('os', 'HOME EXP', **ON)))])

# --- setting
if 'setting' in PARTS:
    def rows(log): return [l.split(' ', 3)[3] for l in log[log.rfind('KEY '):].splitlines() if l.startswith('TEXT ')]
    ROW = 'Menu Numbers  System > CG100+'
    for q, down in (('MENU NUMBERS', 0), ('MENU NUM', 0), ('NUMBERS', 5), ('BADGES', 4)):
        got = rows(sim('os', Q(q) + ' DOWN' * down)[1])
        check('setting: HOME\'s search finds it: ' + q, any('Menu Numbers' in r for r in got), got[:12])
    CG = Q('MENU NUMBERS') + ' OK'
    _, log = sim('os', CG)
    check('setting: search opens System > CG100+, where its row is', 'Menu Numbers' in rows(log) and 'Key Repeat' in rows(log), rows(log))
    _, log = sim('os', CG, SIM_VANILLA=1)
    check('setting: the + off has no such row', 'Menu Numbers' not in rows(log))
    with tempfile.TemporaryDirectory() as d:
        cfg = os.path.join(d, 'CG100P.CFG')
        sim('os', CG + ' OK HOME IDLE', SIM_STORE=d)
        check('setting: written', os.path.exists(cfg))
        b = bytearray(open(cfg, 'rb').read()); n = b[123]
        at = onbcfg.settings().index('SI_MENUNUM')
        check('setting: On, its value in the file\'s second part', at >= 80 and n > at - 80 and b[96 + at - 80] == 1, list(b[96:124]))
        on = pic('os', 'HOME SQRT', **ON); off = pic('os', 'HOME SQRT')
        check('setting: On is kept', same(pic('os', 'HOME SQRT', SIM_STORE=d), on) and not same(on, off))
        b[96 + n - 1] = 0; b[123] = n - 1                          # as 2.0.0 before this wrote it
        s = 0x5a
        for x in b[96:124]: s = (s * 31 + x) & 0xffffffff
        b[124:128] = struct.pack('>I', s)
        open(cfg, 'wb').write(b)
        check('setting: a file of before it: Off', same(pic('os', 'HOME SQRT', SIM_STORE=d), off))
        open(cfg, 'wb').write(bytes(b[:96]))                       # and one of before the second part (1.0.x)
        check('setting: a file with no second part: Off', same(pic('os', 'HOME SQRT', SIM_STORE=d), off))

# --- popups: Statistics' Settings (19 rows), Graph2's kinds (21), Variable > Alpha (29)
if 'popups' in PARTS:
    SET, KIND, ALPHA = 'HOME 4 SETTINGS', 'HOME 4 NEXTTAB EXE 2 DOWN DOWN EXE EXE', 'HOME 1 VARIABLE 1'
    J = []
    for v in (dict(SIM_VANILLA=1), {}):
        w = '+ off' if v else '+ on'
        for i in (14, 15, 16, 17):
            for alpha in (True, False):
                J.append(('popups: %s: Statistics\' Settings: %s opens row %d' % (w, key(i, alpha), i + 1), lambda i=i, v=v, alpha=alpha: (lambda a, b, c: same(a, b) and not same(a, c))(
                    pic('os', SET + ' ' + key(i, alpha), **v), pic('os', SET + ' DOWN' * i + ' EXE', **v), pic('os', SET, **v))))
        for i in (15, 20):
            J.append(('popups: %s: Graph2\'s kinds: %s takes row %d' % (w, key(i, False), i + 1), lambda i=i, v=v: (lambda a, b, c: same(a, b) and not same(a, c))(
                pic('os', KIND + ' ' + key(i, False), **v), pic('os', KIND + ' DOWN' * i + ' EXE', **v), pic('os', KIND, **v))))
        J.append(('popups: %s: Alpha: ALPHA and × is S, Ans' % w, lambda v=v: same(pic('os', ALPHA + ' ALPHA MUL', **v), pic('os', ALPHA + ' UP EXE', **v))))
        J.append(('popups: %s: Alpha: × alone picks nothing' % w, lambda v=v: same(pic('os', ALPHA + ' MUL', **v), pic('os', ALPHA, **v))))
    par(J)
if 'pastz' in PARTS:
    ALG = 'HOME 1 CATALOG' + ' DOWN' * 14 + ' EXE'
    J = []
    for i, k in ((36, 'DOT'), (37, 'EXP10'), (38, 'FORMAT')):
        for a in ('', 'ALPHA '):
            J.append(('past Z: %s%s opens row %d' % (a, k, i + 1), lambda i=i, k=k, a=a: (lambda x, y, z: same(x, y) and not same(x, z))(
                pic('os', ALG + ' ' + a + k), pic('os', ALG + ' DOWN' * i + ' EXE'), pic('os', ALG))))
        J.append(('past Z: row %d has its badge' % (i + 1), lambda i=i: (lambda im: 60 < sum(im.getpixel((x, y))[0] < 128 for x in range(40, 64) for y in range(im.height - 216 + 72, im.height - 216 + 94)) < 420)(
            pic('os', ALG + ' DOWN' * (i + 2) + ' UP UP UP UP'))))
    LONG = 'HOME SQRT OK TOOLS 5 2'
    for k in ('DOT', 'EXP10', 'FORMAT'):
        J.append(('past Z: + off: %s picks nothing' % k, lambda k=k: same(pic('os', LONG + ' ' + k, SIM_VANILLA=1), pic('os', LONG, SIM_VANILLA=1))))
    par(J)
print('passed %d of %d' % (passed, total))
