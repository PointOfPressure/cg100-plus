#!/usr/bin/env python3
"""V210FONTS: System > Display Settings > Fonts: each place's letters, Casio's or smooth; smooth letters and LaTeX for what is typed; Typing Size.
SIM_FONTS=mbqnts: a digit each for menus, top bar, question pages, notes and working, typing (0 Casio, 1 LaTeX, 2 Smooth), size (1 Small).
SIM_CASIOLOG=1: every text, badge and picture drawn in Casio's letters, with the place it belongs to; =2: smooth ones too, with a +.
1. page     the rows, All (sets the others, says Mixed by itself, never chooses LaTeX), what is kept, what an older settings file becomes, search, the tour
2. walk     every fourth route of crashhunt_routes.txt with all smooth: nothing in Casio's letters but signs that are no letters; and Python's own
3. places   one row at a time: its letters change, nobody else's
4. badges   the discs of lists and Catalog: round, their sign in the middle by its ink
5. typing   smooth letters stand in Casio's cells: the cursor's places, the text and the answers are the same for every line of v210texintest.py
6. size     Small: lower, the same text, fractions in fractions level; back to Normal it is as it was
7. fit      routes in six languages, all smooth: no word runs off the screen, into its row's arrow or over what is there already where Casio's don't
8. off      the + off: not a pixel of it
Some parts only: v210fontstest.py page size ..."""
import scratch
import io, os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import onbcfg
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.abspath('../sim/build/sim')
VERB = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['page', 'walk', 'places', 'badges', 'typing', 'size', 'fit', 'off']
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:600]))

TMP = tempfile.mkdtemp()
KEEP = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
def sim(keys, fonts=None, store=None, **e):
    """the last screen, the whole log"""
    e = {k: str(v) for k, v in e.items()}
    d = store or tempfile.mkdtemp(dir=TMP)
    e = dict(KEEP, **dict(dict(SIM_APP='os', SIM_STORE=d, SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_PLACELOG='1', SIM_CASIOLOG='2', SIM_BLINK='0'), **e))
    if fonts: e['SIM_FONTS'] = fonts
    p = subprocess.run([SIM] + (keys.split() or ['PAUSE=10']), capture_output=True, timeout=300, env=e)
    if not store: shutil.rmtree(d, True)
    a = np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.stdout[:2] == b'P6' else np.zeros((224, 396, 3), int)
    return a, p.stderr.decode('latin-1')
same = lambda a, b: a.shape == b.shape and (a == b).all()
last = lambda log: re.split(r'^KEY ', log, flags=re.M)[-1]
texts = lambda s: re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', s, re.M)
maths = lambda s: re.findall(r'^MATH -?\d+ -?\d+ (.*)$', s, re.M)
place = lambda s: re.findall(r'^PLACE (.*)$', s, re.M)
drawn = lambda s: re.findall(r'^CASIO (-?\d+) (\w+) (\S+) (-?\d+) (-?\d+) (.*)$', s, re.M)
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
Q = lambda words: 'HOME CATALOG ' + ' '.join(LET[c] for c in words)
PAGE = Q('FONTS') + ' OK'
ROWS = ['All', 'Menus', 'Top Bar', 'Question Pages', 'Notes and Working', 'Typing', 'Typing Size']
SI = onbcfg.settings()
FONTS = ['SI_SMOOTHALL', 'SI_FONTBAR', 'SI_FONTFORM', 'SI_SMOOTHTEXT', 'SI_TEXTYPE', 'SI_TYPESIZE']
def rows(log):
    t = [x.strip() for x in texts(last(log))]
    return {r: t[t.index(r) + 1] for r in ROWS if r in t and t.index(r) + 1 < len(t)}
def saved(d):
    if not os.path.exists(d + '/CG100P.CFG'): return None
    b = open(d + '/CG100P.CFG', 'rb').read()
    v = list(b[12:92]) + list(b[96:123]) + list(b[128:160].ljust(32, b'\0'))
    return ''.join(str(v[SI.index(n)]) for n in FONTS)

if 'page' in PARTS:
    a, log = sim(PAGE)
    r = rows(log)
    check('page: search finds it, OK opens it: its seven rows', list(r) == ROWS, r)
    check('page: a new CG100+: Casio, but Notes and Working', r == dict(zip(ROWS, 'Mixed Casio Casio Casio Smooth Casio Normal'.split())), r)
    b, log = sim('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN DOWN DOWN DOWN')
    check('page: Display Settings has one row for it', [t.strip() for t in texts(last(log))].count('Fonts') == 1 and not any('Smooth' in t for t in texts(last(log))), texts(last(log)))
    check('page: ... which opens the same page', same(sim('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN DOWN DOWN DOWN OK')[0], a))
    def became(keys, start=None):
        d = tempfile.mkdtemp(dir=TMP)
        sim(PAGE + ' ' + keys + ' HOME', start, d)
        return saved(d), rows(sim(PAGE, None, d)[1])
    for what, keys, want, all_ in (('All: Smooth', 'OK DOWN OK', '111120', 'Smooth'), ('All: Smooth, then Casio', 'OK DOWN OK OK UP OK', '000000', 'Casio'),
                                   ('All: Mixed is seen, not chosen', 'OK DOWN DOWN OK', '000000', 'Casio'), ('All: looked at: nothing', 'OK BACK', None, 'Mixed'),
                                   ('Menus alone', 'DOWN OK DOWN OK', '100100', 'Mixed'), ('Top Bar alone', 'DOWN DOWN OK DOWN OK', '010100', 'Mixed'),
                                   ('Question Pages alone', 'DOWN DOWN DOWN OK DOWN OK', '001100', 'Mixed'), ('Notes and Working off', 'DOWN DOWN DOWN DOWN OK UP OK', '000000', 'Casio'),
                                   ('Typing: Smooth', 'UP UP OK DOWN OK', '000120', 'Mixed'), ('Typing: LaTeX', 'UP UP OK DOWN DOWN OK OK', '000110', 'Mixed'),
                                   ('Typing Size: Small', 'UP OK DOWN OK', '000101', 'Mixed'), ('all smooth, then LaTeX: Mixed', 'OK DOWN OK UP UP OK DOWN OK OK', '111110', 'Mixed'),
                                   ('all smooth row by row: All says Smooth', 'DOWN OK DOWN OK DOWN OK DOWN OK DOWN OK DOWN OK DOWN DOWN OK DOWN OK', '111120', 'Smooth')):
        got, r = became(keys)
        check('page: %s: kept' % what, want is None or got == want, got)
        check('page: %s: All says %s after a new start' % (what, all_), r.get('All') == all_, r)
    # All: Smooth leaves Typing Size, and no row but Typing itself brings LaTeX
    for k in ('OK DOWN OK', 'DOWN OK DOWN OK', 'DOWN DOWN OK DOWN OK', 'DOWN DOWN DOWN OK DOWN OK', 'UP OK DOWN OK'):
        check('page: no LaTeX from another row (%s)' % k, became(k)[0][4] != '1', became(k)[0])
    d = tempfile.mkdtemp(dir=TMP)
    sim(PAGE + ' UP OK DOWN OK UP UP UP UP UP UP OK DOWN OK HOME', None, d)
    check('page: All leaves Typing Size as it is', saved(d) == '111121', saved(d))
    # an older file: one switch for the first three
    for old, tex, want in ((1, 0, '111100'), (0, 0, '000100'), (1, 1, '111110'), (0, 1, '000110')):
        d = tempfile.mkdtemp(dir=TMP)
        sim(PAGE + ' DOWN OK DOWN OK HOME', None, d)
        b = bytearray(open(d + '/CG100P.CFG', 'rb').read())
        n = SI.index('SI_FONTBAR') - 107
        b[128 + SI.index('SI_SMOOTHALL') - 107] = old
        b[128 + SI.index('SI_TEXTYPE') - 107] = tex
        b[128 + n] = b[128 + n + 1] = b[128 + n + 2] = 0
        b[160] = n                      # (how many it has: none of the new ones)
        s = 0x5b
        for x in b[128:161]: s = (s * 31 + x) & 0xffffffff
        b[164:168] = struct.pack('<I', s)
        open(d + '/CG100P.CFG', 'wb').write(b)
        r = rows(sim(PAGE, None, d)[1])
        ways = [['Casio', 'Smooth'][int(c)] for c in want[:4]] + [['Casio', 'LaTeX'][int(want[4])], 'Normal']
        check('page: a file with Smooth Text %s, TeX Typing %s' % (('off', 'on')[old], ('off', 'on')[tex]), [r.get(x) for x in ROWS[1:]] == ways, (r, ways))
    for w, row in (('SMOOTH TEXT', 'Fonts'), ('SMOOTH', 'Fonts'), ('LATEX', 'Typing'), ('QUESTION PAGES', 'Question Pages'), ('NOTES AND WORKING', 'Notes and Working'), ('TYPING SIZE', 'Typing Size'), ('MENUS', 'Menus'), ('TOP BAR', 'Top Bar'), ('TYPEFACE', 'Fonts')):
        t = texts(last(sim(Q(w))[1]))
        check('page: search %s has %s' % (w, row), any(x.startswith(row + '  ' + ('Display Settings' if row == 'Fonts' else 'Fonts')) for x in t), t)
    # the lit row's example is in its letters
    pics = {f: [sim(PAGE + ' DOWN' * k, f)[0][190:] for k in range(7)] for f in ('000000', '111120', '000010', '000001')}
    for k, r in enumerate(ROWS[:6]): check('page: the example of %s changes with it' % r, not same(pics['000000'][k], pics['111120'][k]))
    check('page: ... of Typing: LaTeX too', not same(pics['000010'][5], pics['000000'][5]) and not same(pics['000010'][5], pics['111120'][5]))
    check('page: ... of Typing Size', not same(pics['000001'][6], pics['000000'][6]))
    d = tempfile.mkdtemp(dir=TMP)
    a, log = sim('RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT DOWN DOWN DOWN DOWN OK DOWN DOWN', None, d, SIM_ONBOARD=1)
    check('page: the tour has the row, and names the page', 'Fonts' in [t.strip() for t in texts(last(log))] and any('Display Settings, Fonts' in t for t in texts(last(log))), texts(last(log)))
    a, log = sim('RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT DOWN DOWN DOWN DOWN OK DOWN DOWN OK', None, d, SIM_ONBOARD=1)
    t = [x.strip() for x in texts(last(log))]
    check('page: ... with Casio and Smooth', 'Smooth' in t and 'Casio' in t and 'LaTeX' not in t, t)
    check('page: without its file it stays Casio\'s, and says why', not any('Smooth' == v for v in rows(sim(PAGE + ' OK DOWN OK OK', '000000', SIM_NOPART='rfs')[1]).values()))

# signs, no letters: arrows, a pin, CASIO's own marks, two pictures of ours in a name
SIGNS = re.compile(r'^(\\xe6\\x[ed][0-9a-f]|\\xe8\\x8[01]| )*$')
def casio(log, fine=('casio',)):
    return [d for d in drawn(log) if d[2][0] != '+' and d[1] not in fine and not SIGNS.match(d[5])]
if 'walk' in PARTS:
    seen, js = set(), []
    for l in open('crashhunt_routes.txt'):
        if ' | ' not in l or l[0] == '#': continue
        e, k = l.rstrip('\n').split(' | ', 1)
        e = {a: b for a, b in (x.split('=', 1) for x in e.split()) if a not in ('SIM_VANILLA', 'SIM_MENUANIM', 'SIM_ANIMLOG', 'SIM_KPLOG', 'SIM_COST', 'SIM_STORE', 'SIM_BUSYSHOT', 'SIM_SMOOTHTEXT')}
        if (str(sorted(e.items())), k) not in seen: seen.add((str(sorted(e.items())), k)); js.append((e, k))
    js = js[::int(os.environ.get('STEP', '4'))]
    def walk(j):
        try: _, log = sim(j[1], '111120', **j[0])
        except subprocess.TimeoutExpired: return j, [], 0, set()
        return j, casio(log), len(drawn(log)), {d[0] for d in drawn(log)}
    apps, n, left = set(), 0, {}
    for j, bad, k, a in pool.map(walk, js):
        apps |= a; n += k
        for b in bad: left.setdefault(b[:3] + (b[5][:40],), (b[3:5], j[0], j[1][-160:]))
    check('walk: %d routes, %d texts, %d apps' % (len(js), n, len(apps)), len(js) > 250 // max(1, int(os.environ.get('STEP', '4')) // 4) and n > 100000 and len(apps) > 15, (len(js), n, len(apps)))
    for p in ('app', 'menu', 'bar', 'form', 'notes'):
        l = {k: v for k, v in left.items() if k[1] == p}
        check('walk: all smooth: nothing in Casio\'s letters: %s' % p, not l, list(l.items())[:6])
    log = sim('HOME', '111120', SIM_APP='python')[1]
    def py(keys): return sim(keys, '111120', SIM_APP='python')[1]
    l = [d for d in drawn(py('')) + drawn(py('OK 1 PLUS 2')) if d[1] == 'casio']
    check('walk: Python\'s editor and shell keep Casio\'s', all(d[2][0] != '+' for d in l), l[:4])

SCREENS = {'HOME': 'HOME', 'Catalog': 'OK CATALOG', 'Calculate': 'OK 1 FRAC 2 RIGHT PLUS SQRT 3 EXE', 'its settings': 'OK SETTINGS', 'Statistics': 'HOME 4 1 EXE 2 EXE', 'a form': Q('SUVAT') + ' EXE',
           'E-CON5': Q('ECON') + ' EXE', 'Help': Q('HELP') + ' OK DOWN DOWN DOWN DOWN DOWN OK', 'Must Know': Q('MUST KNOW') + ' EXE', 'Working': 'OK SHIFT CATALOG ' + ' '.join(LET[c] for c in 'INTEGRATE') + ' EXE 3 XTT SQUARE MUL SIN XTT EXE TOOLS 5', 'search': Q('MEAN')}
PLACES = {'menu': '100000', 'bar': '010000', 'form': '001000', 'notes': '000100', 'app': '000020'}
if 'places' in PARTS:
    off = dict(zip(SCREENS, pool.map(lambda k: sim(k, '000000'), SCREENS.values())))
    for n, (a, log) in off.items(): check('places: all Casio: %s: nothing smooth' % n, not [d for d in drawn(log) if d[2][0] == '+'] and drawn(log), [d for d in drawn(log) if d[2][0] == '+'][:4])
    hit = {}
    for (p, f), n, (a, log) in pool.map(lambda x: (x[0], x[1], sim(SCREENS[x[1]], x[0][1])), [(q, n) for q in PLACES.items() for n in SCREENS]):
        # (a word of an app follows Menus, its maths Typing: both are "app" in the log)
        mine = {'menu': ('menu', 'app'), 'app': ('app',)}.get(p, (p,))
        up = [d for d in drawn(log) if d[2][0] == '+']
        check('places: %s smooth alone: %s: nobody else\'s letters are' % (p, n), all(d[1] in mine for d in up), [d for d in up if d[1] not in mine][:5])
        low = [d for d in casio(log) if d[1] == p] if p != 'app' else [d for d in casio(log) if d[1] == p and d[2] == 'maths']
        check('places: %s smooth alone: %s: ... and all of its own are' % (p, n), not low, low[:5])
        hit[p] = hit.get(p, 0) + (len(up) if p != 'notes' else 10 * (not same(a, off[n][0])))      # (a page's own words are readtext.c's: no letters of Casio's to ask about, but another picture)
    check('places: each was seen', all(hit.get(p, 0) > (10 if p == 'notes' else 20) for p in PLACES), hit)

if 'badges' in PARTS:
    a, _ = sim('OK CATALOG', '000000'); b, log = sim('OK CATALOG', '100000')
    at = [(int(d[3]), int(d[4]), d[5]) for d in drawn(last(log)) if d[2] == '+badge']
    c, log = sim('OK SETTINGS TOOLS', '100000', SIM_MENUNUM=1)
    at2 = [(int(d[3]), int(d[4]), d[5]) for d in drawn(last(log)) if d[2] == '+badge']
    check('badges: found', len(at) + len(at2) >= 6, (at, at2))
    for im, x, y, t in [(b,) + q for q in at] + [(c,) + q for q in at2]:
        x += (im.shape[1] - 384) // 2; y += (im.shape[0] - 216) // 2        # (the frame's corner on the panel)
        for size in (18, 15):
            box = im[y:y + size, x:x + size].sum(2)
            if box.shape != (size, size): continue
            corner = im[y, x].sum(); ink = im[y + size // 2, x].sum()
            m = abs(box - corner) > 200             # the disc, with a hole where its letter is
            edge = m[0].any() and m[-1].any() and m[:, 0].any() and m[:, -1].any()
            if edge: break
        first = [np.where(r)[0] for r in m]
        solid = np.array([[bool(len(f)) and f[0] <= i <= f[-1] for i in range(size)] for f in first])
        check('badges: %s: round and even' % t, edge and (solid == solid[::-1]).all() and (solid == solid[:, ::-1]).all() and (solid == solid.T).mean() > .97, (x, y, size))
        hole = solid & ~m
        yy, xx = np.where(hole)
        ok = len(yy) and abs((yy.min() + yy.max()) / 2 - (size - 1) / 2) <= 1 and abs((xx.min() + xx.max()) / 2 - (size - 1) / 2) <= 1
        check('badges: %s: its sign in the middle' % t, ok, (yy.min(), yy.max(), xx.min(), xx.max()) if len(yy) else 'none')

src = open('v210texintest.py').read()
exec(src[src.index('DD, D2, INT'):src.index('\nif ', src.index('LINES = '))].split('\ndef ')[0])
if 'typing' in PARTS or 'size' in PARTS:
    got = {f: list(pool.map(lambda l: sim(l, f, SIM_APP='calc'), LINES)) for f in ('000000', '000020', '000001', '000021')}
if 'typing' in PARTS:
    check('typing: the lines were read', len(LINES) > 100, len(LINES))
    for l, (a, la), (b, lb) in zip(LINES, got['000000'], got['000020']):
        check('typing: smooth, in Casio\'s cells: %s' % l, place(la) == place(lb) and maths(la) == maths(lb) and not [d for d in casio(lb) if d[2] == 'maths'], [d for d in casio(lb) if d[2] == 'maths'][:3])
if 'size' in PARTS:
    for l, (a, la), (b, lb), (c, lc) in zip(LINES, got['000000'], got['000001'], got['000021']):
        check('size: Small: the same text, smooth ones in its cells: %s' % l, maths(la) == maths(lb) == maths(lc) and place(lb) == place(lc), (maths(la)[-1:], maths(lb)[-1:]))
    low = lambda a: np.where((a[28:190, :380].sum(2) < 384).any(1))[0]
    for l in ('1 PLUS 2', '1 FRAC 2', 'SQRT 3 PLUS 1'):
        n, s = (low(sim(l, f, SIM_APP='calc', SIM_CARET=0)[0]) for f in ('000000', '000001'))
        check('size: Small is lower: ' + l, len(n) and len(s) and s[-1] - s[0] < n[-1] - n[0], (n, s))
    # 1+1/3 in a denominator: the inner bar at the height of the + beside it. Every row of the screen: the longest level strokes
    for f in ('000001', '000021'):
        a = sim('1 FRAC 1 PLUS 1 FRAC 3 EXE', f, SIM_APP='calc')[0][28:110, 6:80].sum(2) < 384
        run = lambda r: max((len(x) for x in ''.join('#' if v else ' ' for v in r).split()), default=0)
        long = [y for y in range(len(a)) if run(a[y]) >= 16]
        plus = [y for y in range(long[0] + 2, len(a)) if 5 <= run(a[y, :30]) <= 12 and run(a[y - 2, :30]) <= 3 and run(a[y + 2, :30]) <= 3] if long else []
        check('size: %s: a fraction in a fraction is level' % f, len(long) >= 2 and any(abs(p - long[-1]) <= 1 for p in plus), (long, plus))
    d = tempfile.mkdtemp(dir=TMP)
    K = '1 FRAC 1 PLUS 1 FRAC 3 RIGHT RIGHT RIGHT EXE 2 POW 5 RIGHT EXE '
    n = sim('OK ' + K, None)
    s = sim('OK ' + K + PAGE + ' UP OK DOWN OK HOME OK', None)
    check('size: chosen with a history: Small there too', not same(n[0], s[0]) and same(s[0], sim('OK ' + K + 'HOME OK', '000101')[0]))
    b = sim('OK ' + K + PAGE + ' UP OK DOWN OK HOME OK ' + PAGE + ' UP OK UP OK HOME OK', None)
    check('size: back to Normal: as it was', same(b[0], sim('OK ' + K + 'HOME OK', None)[0]))

if 'fit' in PARTS:
    # looked at: a list that slides under its title, a lit row with its bar drawn first, the big symbol of the periodic table's square
    FIT_OK = {'Simple interest', 'Compound interest', '1', '3', '4', '42'}
    js = [r.rstrip('\n').split(' | ') for r in open('crashhunt_routes.txt') if ' | ' in r]
    js = [r for r in js if 'SIM_APP=' in r[0] and 'SIM_VANILLA=1' not in r[0]][::3 * int(os.environ.get('STEP', '4'))]
    def fit(a):
        i, lang, fonts = a
        f = tempfile.mktemp(dir=TMP)
        e = dict(kv.split('=', 1) for kv in re.findall(r'SIM_\w+=\S*', js[i][0]))
        if lang: e['SIM_LANG'] = lang
        if i & 1: e['SIM_FULL'] = '1'
        subprocess.run([SIM] + js[i][1].split(), capture_output=True, timeout=600, env=dict(KEEP, SIM_FITLOG=f, SIM_FONTS=fonts, **e))
        got = {}
        for x in open(f, encoding='latin-1').read().split('\n') if os.path.exists(f) else []:
            x = x.split('|')
            if len(x) > 2: k = (x[0].split()[0], x[1]); got[k] = max(got.get(k, 0), int(x[0].split()[4]))
        return got
    for lang in ('', 'fr', 'es', 'pt', 'it', 'nl'):
        bad = set()
        for a, b in zip(pool.map(fit, [(i, lang, '000000') for i in range(len(js))]), pool.map(fit, [(i, lang, '111121') for i in range(len(js))])):
            bad |= {'%s %s by %d' % (k + (v,)) for k, v in b.items() if k[1] not in FIT_OK and v > a.get(k, 0) + (2 if k[0] != 'INK' else 5) and not (k[0] == 'INK' and k in a)}
        check('fit: %s, %d routes: no smooth word is cut or over another' % (lang or 'en', len(js)), not bad and len(js) > 200 // (3 * int(os.environ.get('STEP', '4'))), sorted(bad))

if 'off' in PARTS:
    KEYS = dict(SCREENS, **{'more typing': 'OK SQRT 2 FRAC 3 RIGHT RIGHT POW 4', 'Graph': 'HOME 5 XTT SQUARE EXE NEXTTAB', 'Equation': 'HOME 2', 'Spreadsheet': 'HOME 6 1 EXE'})
    del KEYS['a form'], KEYS['E-CON5'], KEYS['Must Know']
    for n, a, b in pool.map(lambda k: (k[0], sim(k[1], '000000', SIM_VANILLA=1), sim(k[1], '111121', SIM_VANILLA=1)), KEYS.items()):
        check('off: the + off: %s: not a pixel of it' % n, same(a[0], b[0]) and not [d for d in drawn(b[1]) if d[2][0] == '+'])

shutil.rmtree(TMP, True)
print('v210fontstest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
