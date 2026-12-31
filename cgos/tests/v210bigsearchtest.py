#!/usr/bin/env python3
"""V210BIGSEARCH: the large panel (src/popup_panel.h pop_large), docs/reports/REPORT-v210bigsearch.md.

    tests/v210bigsearchtest.py [-v] [part ...]     size used steady fits two cut cost

size    the size is in one place: nothing else in src/ has numbers of its own for it, searchlist.py has it as it is
used    large: the search from HOME and from Calculate, Question's list, CG100+'s own lists of more than five; Casio's: its own menus,
        its Catalog, its Settings, our short lists; with the + off nothing is large
steady  the same panel after every key of a search, with one row, fifty or none, with the letters, SHIFT and ALPHA too
fits    in every theme, six languages, Large Text, Full Screen, one subject only: no text outside the panel, and the panel whole
two     rows two places high in the notes: a step draws only what changes, and every frame is what drawing all of it gives
cut     how many names are cut in each language: no more than when it was made
cost    an arrow, a list that scrolls, the search opening: no more than before the large panel (and what a row more takes)
The panel's box is read from Light's picture (its two long black lines). Prints 'passed N of M'."""
import scratch
import io, os, re, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import searchlist as SL
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
parts = [a for a in sys.argv[1:] if a != '-v']
want = lambda p: not parts or p in parts
passed = total = 0
def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s: %s' % ('ok' if ok else 'FAIL', name, str(what)[:500]))
pool = ThreadPoolExecutor(min(16, os.cpu_count() or 4))
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
T = lambda w: ' '.join(LET[c] for c in w.upper())

class R: pass
def run(keys, app='os', **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update({'SIM_APP': app, 'SIM_RAD': '1', 'SIM_TEXTLOG': '1', 'SIM_TEXTW': '1', 'SIM_HOMEQ': '0'}, **{k: str(v) for k, v in env.items()})
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
    r = R()
    r.err = p.stderr.decode('latin-1')
    r.last = r.err[r.err.rfind('\nKEY '):]
    r.texts = [(int(x), int(y), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', r.last, re.M)]
    r.ends = [(int(x), int(y), int(z)) for x, y, z in re.findall(r'^TEXTW (-?\d+) (-?\d+) (-?\d+)', r.last, re.M)]
    im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.returncode == 0 else np.zeros((216, 384, 3), int)
    r.im = im[4:220, 6:390] if im.shape[0] == 224 else im       # (Casio's frame on the whole panel)
    r.rc = p.returncode
    return r

SRC = open('../src/popup.c', encoding='latin-1').read()
size = lambda n: [27 if v == 'POP_X' else 35 if v == 'POP_Y' else 331 if v == 'POP_W' else int(v) for v in re.search(r'\b%s = \{ ([^}]*) \}' % n, SRC).group(1).split(', ')]
SMALL, LARGE = size('pop_small'), size('pop_large')
def box(r):
    """which panel is on the screen: SMALL, LARGE or None (Light)"""
    k = (r.im == 0).all(2)
    for s in (LARGE, SMALL):
        x, y, w, n, _, head = s
        h = head + 25 * n + 6
        if y + h > 216: continue
        line = lambda yy: k[yy, x + 10:x + w - 14].all()
        side = lambda xx: k[y + 10:y + h - 14, xx].mean() > .99
        inside = r.im[y + 3:y + 5, x + 10:x + w - 14]
        if line(y) and line(y + h - 2) and side(x) and side(x + w - 2) and (inside == inside[0, 0]).all() and inside[0, 0].min() > 200: return s
    return None
name = lambda s: {str(SMALL): 'small', str(LARGE): 'large'}.get(str(s), 'none')

QUESTION = '1 TOOLS DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK'
LP = 'AC NEXTTAB TOOLS DOWN DOWN DOWN EXE'

if want('size'):
    check('size: the large one is 374 wide, six rows; between the status bar and the end', LARGE[2] == 374 and LARGE[3] == 6 and LARGE[1] >= 24 and LARGE[1] + LARGE[5] + 25 * LARGE[3] + 6 <= 216, LARGE)
    x, y, w, n, title, head = LARGE
    check('size: searchlist.py has it as it is', (SL.X, SL.TITLE_Y, SL.Y0, SL.PITCH, SL.ROWS, SL.END) == (x + 17, y + title, y + head, 25, n, x + w - 14), (SL.X, SL.TITLE_Y, SL.Y0, SL.ROWS, SL.END))
    for f in ('catalog.c', 'popup.c', 'sysapp.c', 'home.c', 'x_solve.c'):
        s = re.sub(r'/\*.*?\*/', '', open('../src/' + f, encoding='latin-1').read(), flags=re.S)
        own = [m for m in re.findall(r'\bpop_(?:large|small) *(?:=|\.[xyw]) *[^;]*', s) if f != 'popup.c'] + re.findall(r'\b(?:374|187)\b', re.sub(r'pop_large = \{[^}]*\}', '', s) if f in ('catalog.c', 'popup.c') else '')
        check('size: no other numbers of it in %s' % f, not own, own)

if want('used'):
    J = [('HOME: the search', 'large', 'CATALOG', 'os', {}), ('HOME: a word found', 'large', 'CATALOG ' + T('angle'), 'os', {}),
         ('Calculate: the search', 'large', 'SHIFT CATALOG', 'calc', {}), ('Calculate: Search everywhere', 'large', 'SHIFT CATALOG ' + T('zzq') + ' OK', 'calc', {}),
         ('Lines & Planes (10)', 'large', LP, 'calc', {}), ("Question's list", 'large', QUESTION, 'os', {}), ('the search on a page of Physics', 'large', 'CATALOG', 'physics', {'SIM_SUBJ': 'physics'}),
         ('Theme (42)', 'large', 'TAN DOWN DOWN DOWN DOWN OK UP UP UP UP UP UP DOWN DOWN DOWN OK', 'os', {}),
         ("HOME's Tools", 'small', 'TOOLS', 'os', {}),
         ("Casio's Tools", 'small', 'TOOLS', 'calc', {}), ("Casio's Catalog", 'small', 'CATALOG', 'calc', {}), ("Casio's Catalog, All", 'small', 'CATALOG UP OK', 'calc', {}),
         ("Casio's Settings", 'small', 'SETTINGS', 'calc', {}), ("Casio's Variable", 'small', 'VARIABLE', 'calc', {}),
         ("the + off: Tools", 'small', 'TOOLS', 'calc', {'SIM_VANILLA': '1'}), ("the + off: Catalog", 'small', 'CATALOG', 'calc', {'SIM_VANILLA': '1'}),
         ("the + off: Settings", 'small', 'SETTINGS', 'calc', {'SIM_VANILLA': '1'})]
    for (n, w, k, a, e), r in zip(J, pool.map(lambda j: run(j[2], j[3], **j[4]), J)):
        check('used: %s: %s' % (n, w), r.rc == 0 and name(box(r)) == w and ('Question' not in n or any(t.startswith('Question:') for x, y, t in r.texts)), (name(box(r)), r.texts[:3]))
    r = run('SHIFT CATALOG', 'calc', SIM_VANILLA='1')
    check('used: the + off: no search', box(r) != LARGE and not any('Search' in t for x, y, t in r.texts), r.texts[:3])

if want('steady'):
    for start, app in (('CATALOG', 'os'), ('SHIFT CATALOG', 'calc')):
        word = T('stationary points zq').split()
        ks = [start + ' ' + ' '.join(word[:k]) for k in range(len(word) + 1)] + [start + ' ' + ' '.join(word) + ' DEL' * k for k in (3, 9, 17)]
        ks += [start + ' ' + k for k in ('TOOLS', 'TOOLS DOWN OK DOWN OK', T('sin') + ' TOOLS', T('zzq') + ' TOOLS', 'SHIFT', 'ALPHA', 'DOWN ' * 9, 'PGDOWN PGDOWN', 'UP', T('a') + ' UP')]
        bad = [(k, name(box(r))) for k, r in zip(ks, pool.map(lambda k: run(k, app), ks)) if box(r) != LARGE]
        check('steady: %s: the same panel after %d ways of typing' % (app, len(ks)), not bad, bad[:4])
    # the letters under the rows found: each in its place, none outside
    r = run('CATALOG ' + T('ang') + ' TOOLS')
    keys = [(x, y, t) for x, y, t in r.texts if re.fullmatch('[A-Z]', t)]
    x, y, w, n, title, head = LARGE
    check('steady: the keyboard: 26 letters inside, under three rows found', len(keys) == 26 and all(x + 4 <= a < x + w - 20 and y + head + 73 <= b <= y + head + 25 * n - 16 for a, b, t in keys)
          and [b for a, b, t in r.texts if a in SL.XS] == [SL.Y0, SL.Y0 + 25, SL.Y0 + 50], (keys[:3], r.texts[:4]))

def outside(r):
    """texts of the panel's title and rows that go past where words end"""
    x, y, w, n, title, head = LARGE
    return [(a, b, e) for a, b, e in r.ends if b >= SL.TITLE_Y and (a in (SL.X, SL.PIC_X) and e > SL.END or b > y + head + 25 * n)]
if want('fits'):
    themes = [l.split('|')[1] for l in subprocess.run([SIM, '--palettes'], capture_output=True, text=True).stdout.split('\n') if l.startswith('PAL ')]
    themes = [t for t in dict.fromkeys(themes) if t != 'Light']
    plain = run('CATALOG ' + T('angle') + ' DOWN')
    x, y, w, n, title, head = LARGE
    def shape(im):          # where the outline's colour is, at the four sides
        o = im[y + 90, x]
        k = np.abs(im - o).max(2) <= 8
        return k[y, x + 10:x + w - 14].all() and k[y + head + 25 * n + 2, x + 10:x + w - 14].all() and k[y + 10:y + head + 25 * n - 8, x].all() and k[y + 10:y + head + 25 * n - 8, x + w - 4].all()       # (2 pixels, then its shadow)
    for t, r in zip(themes, pool.map(lambda t: run('CATALOG ' + T('angle') + ' DOWN', SIM_THEME=t), themes)):
        check('fits: %s: the whole outline, the same rows' % t, r.rc == 0 and shape(r.im) and r.texts == plain.texts, r.texts[:3])
    LOOK = [('French', {'SIM_LANG': 'fr'}), ('Spanish', {'SIM_LANG': 'es'}), ('Portuguese', {'SIM_LANG': 'pt'}), ('Italian', {'SIM_LANG': 'it'}), ('Dutch', {'SIM_LANG': 'nl'}),
            ('Large Text', {'SIM_LARGE': 1}), ('Full Screen', {'SIM_FULL': 1}), ('sciences only', {'SIM_SUBJ': 'biology,chemistry,physics'}), ('GCSE only', {'SIM_SUBJ': 'gcse=aqa'}), ('nothing ticked', {'SIM_SUBJ': 'none'})]
    WAYS = ['CATALOG', 'CATALOG ' + T('test'), 'CATALOG ' + T('graph') + ' PGDOWN', 'CATALOG TOOLS', QUESTION, QUESTION + ' PGDOWN PGDOWN']
    J = [(n, k, e) for n, e in LOOK for k in WAYS]
    got = {}
    for (n, k, e), r in zip(J, pool.map(lambda j: run(j[1], **j[2]), J)):
        bad = 'none: %s' % name(box(r)) if box(r) != LARGE else outside(r)
        if r.rc or bad: got.setdefault(n, []).append((k[:40], bad))
    for n, e in LOOK: check('fits: %s: the large panel, no word past its row' % n, n not in got, got.get(n))

if want('two'):
    # rows two places high (a word found in the notes, its line under the name): a step draws only what changes, and it is what drawing all of it gives
    import contextlib, random, shutil, tempfile
    sys.path.insert(0, '../tools')
    import notes
    src, out = tempfile.mkdtemp(), tempfile.mkdtemp()
    os.mkdir(src + '/physics')
    for i in range(9): open('%s/physics/%02d.md' % (src, i), 'w').write('ref: 3.1.%d\ngroup: All\nfind: q%d\n\n# Topic number %d\n\nIt is greatest when the natural frequency of part %d equals the driving one.\n' % (i + 1, i, i, i))
    with contextlib.redirect_stdout(io.StringIO()): notes.build(out, [src], False)
    def walk(j):
        seed, look = j
        rnd = random.Random(seed)
        keys = 'CATALOG ' + T('natural') + ' ' + ' '.join(rnd.choice(['DOWN'] * 5 + ['UP'] * 4 + ['PGDOWN', 'PGUP']) for _ in range(50))
        e = dict(look, SIM_NOTES=out, SIM_SUBJ='maths=aqa,physics', SIM_COST='1')
        a, b = run(keys, **e), run(keys, SIM_SLOW='1', **e)
        h = lambda r: [l.split()[1::11] for l in r.err.split('\n') if l.startswith('COST ')]
        t = max(sum(x == SL.X and 'greatest' in s for x, y, s in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', k, re.M) for x in [int(x)]) for k in b.err.split('\nKEY '))
        return j, a.rc == b.rc == 0 and h(a) == h(b) and len(h(a)) > 50 and (a.im == b.im).all(), (next((i for i, (p, q) in enumerate(zip(h(a), h(b))) if p != q), None), len(h(a)), keys), t, a, b
    for (s, e), ok, why, t, a, b in pool.map(walk, [(s, e) for s in (1, 2, 3) for e in ({}, {'SIM_THEME': 'Dark'}, {'SIM_LANG': 'fr'})]):
        check('two: %d, %s: 50 steps through rows of two lines, each frame as drawn whole' % (s, e), ok, why)
        if s == 1 and not e:
            check('two: rows of two lines were there', t >= 1 and any('natural' in x[2] for x in b.texts), (t, b.texts[:6]))
    shutil.rmtree(src); shutil.rmtree(out)

if want('cut'):       # (V210SEARCHICON: French, 137 before the setting Search on HOME: "Chercher sur HOME", as long as "Exercice sur HOME")
    for lang, most in (('', (81, 0)), ('fr', (138, 0)), ('es', (210, 0)), ('pt', (194, 0)), ('it', (210, 0)), ('nl', (120, 0))):
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update(SIM_FITALL='1', SIM_APP='os', **({'SIM_LANG': lang} if lang else {}))
        p = subprocess.run([SIM], env=e, capture_output=True, timeout=120)
        got = {a: (int(b), int(c), int(d)) for a, b, c, d in re.findall(r'^SHORTER (\w+) (\d+) of (\d+), with dots (\d+)', (p.stderr + p.stdout).decode('latin-1'), re.M)}
        ok = 'large' in got and got['large'][0] <= most[0] and got['large'][2] <= most[1] and got['large'][0] < got['small'][0] * .6
        check('cut: %s: at most %d names shortened, %d with dots' % (lang or 'en', *most), ok, got)

if want('cost'):
    def cost(keys, app='os', **env):
        r = run(keys, app, SIM_COST='1', **env)
        return [int(l.split()[2]) for l in r.err.split('\n') if l.startswith('COST ')]
    D = 'DOWN '
    # (the simulator's count in the small panel, 30 Dec 2026, and 2 % more: v210formlook, Casio's letters set close: 4 % more to draw a word)
    for n, app, start, was in (('HOME', 'os', 'CATALOG', ((3506761, 99741, 113628), (7880881, 104699, 118588))), ('Calculate', 'calc', 'SHIFT CATALOG', ((1874385, 108569, 123898), (5860218, 113529, 128858)))):
        for (look, e), most in zip((('', {}), (', Dark', {'SIM_THEME': 'Dark'})), was):
            most = [int(v * 1.02) for v in most]
            c = cost(start + ' ' + D * 8 + 'HOME', app, **e)
            c = c[-10:]
            check('cost: %s%s: opening %d, an arrow %d, one that scrolls %d' % (n, look, *most), len(c) == 10 and c[0] <= most[0] and max(c[1:6]) <= most[1] and max(c[6:9]) <= most[2], c)
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
