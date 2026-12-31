#!/usr/bin/env python3
"""V210TEX: maths in TeX's letters, set by TeX's rules, on the pages that are read. docs/reports/REPORT-v210tex.md
    tests/v210textest.py [-v] [part ...]
1. forms    every way to write maths in docs/NOTES.md's table, and every formula of every note, is set by tex.c: none falls back to Casio's letters
2. rules    TeX's spaces (round = + and names, none in a product or a sign), fractions full size on their own line and small in a sentence, brackets, roots and
            bars as high as what they hold, a drawn = in the middle of a fraction's bar
3. sizes    a formula grows with the text size; what is raised is at least 7 px high (its x); a formula in a sentence stands on the words' base line and matches them
4. heavier  Bold Maths: more ink, nothing moves; TOOLS turns it on the open page, which stays where it was, and it is kept; its row and its search
5. themes   the thin letters' darkest line against the ground in every theme
6. off      Smooth Notes off, the part missing: Casio's letters, as before; no Bold Maths; Calculate, a form, Show Working never have the new letters
7. licence  the font's licence is in the repository, the credits name it
Prints 'passed N of M'."""
import scratch
import io, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath('../tools'))
import notes
SIM, VERB = os.path.abspath(os.environ.get('CG_SIM', '../sim/build/sim')), '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['forms', 'rules', 'sizes', 'heavier', 'themes', 'off', 'licence']
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600]))

TMP = tempfile.mkdtemp()
def env(**e): return dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_')}, **{k: str(v) for k, v in e.items()})
def page(text, scroll=0, **e):
    """a note's page: the picture, what tex.c set: [(ok, wide, above the base line, below)]"""
    fd, p = tempfile.mkstemp('.txt', dir=TMP)
    with open(fd, 'w', encoding='utf-8') as f: f.write(text)            # (closed: one a page left open was past 1024 with every subject's notes)
    r = subprocess.run([SIM], env=env(SIM_APP='note', SIM_NOTE=p, SIM_NOTETITLE='t', SIM_NOTESHOT=scroll, SIM_FULL=1, SIM_TEXLOG=1, **e), capture_output=True, timeout=120)
    a = np.array(Image.open(io.BytesIO(r.stdout)).convert('RGB')).astype(int) if r.stdout[:2] == b'P6' else np.zeros((224, 396, 3), int)
    return a, [tuple(map(int, m)) for m in re.findall(rb'^TEX (\d) (-?\d+) (-?\d+) (-?\d+)$', r.stderr, re.M)]
def boxes(fs, **e):
    """each formula alone: how tex.c first set it (wide, above, below)"""
    def one(f):
        t = page(f if '$' in f else '$$%s$$' % f, **e)[1]
        return t[0][1:] if t and all(q[0] for q in t) else (0, 0, 0)
    return dict(zip(fs, pool.map(one, fs)))
def ink(a, y0=24, y1=222, x1=384):              # how dark each pixel is against the ground, 0 to 1 (Light)
    v = 1 - a[y0:y1, :x1].sum(2) / 765.
    return v - np.median(v)

# docs/NOTES.md's own table, and what stands in it only as a word
DOC = open('../../docs/NOTES.md', encoding='utf-8').read()
TABLE = DOC[DOC.index('| Written between $ signs | Drawn |'):]
TABLE = [l[2:].split(' | ')[0].replace('\\|', '|') for l in TABLE[:TABLE.index('\n\n')].split('\n')[2:]]
FORMS = ['(a+b)/(2c)', '∑x^2/n', '∫1/x*dx', '(∑x)/n', 'dy/dx', 'd^2*y/dx^2', 'x^2', 'e^(-kt)', 'u_n', 'u_(n+1)', 'z*', 'sqrt(x)', '√(x)', 'root(3,x)', '∫_0^2 u*du', '∑_(r=1)^n r^2', '∏_(k=1)^n k', '∫_0^(π/2) x*dx',
         '∫y*dx/dt*dt', 'int(f,u,0,2)', 'int(f,u)', 'int(f,0,2)', 'sum(r^2,r,1,n)', '[x^3/3]_0^2', 'lim(h→0, f(h))', 'abs(a/b)', 'col(1,2,3)', 'col([[1,2],[3,4]])', 'cases([[x^2,x<0],[2x,x>=0]])', 'x "if" y', '9 "m s⁻¹"',
         'a≠b≈c≤d≥e≡f⇒g⇔h→i±j', 'a<>b<=c>=d', '[[1,2],[3,4]]', '[[1],[2]]', '1/16*[[1,2],[3,4]]', 'det([[a,b],[c,d]])', 'det(A-λI)', 'bar(x)', 'bar(A·B)', 'vec(a)', 'dot(x)', 'ddot(x)', 'abs(x)', 'P(A|B)', "f'(x)", '(a,b)',
         'theta+pi+ω+λ', 'A·B⊕C∩D', 'log(2,8)', 'ln(x)', 'asin(x)', 'atan(y/x)', 'αβγδεθλμνπρστφχψω', 'ΓΔΘΛΦΨΩ', '10^(-19)', 'v_(max)^2', '3!', '45°', '[H⁺]', 'x₁²', 'root(3,x/2)^2', '-(-x)', '∞', 'e^(x^2)', 'abs(abs(x)-1)', '2^(1/2)', '(((x+1)/2)^2+1)^3']
if 'forms' in PARTS:
    missing = [w for t in TABLE for w in re.split(r', (?!f\(h\)\)|b\))| and ', t) if '(' in w and w not in FORMS and w.replace(' ', '') not in FORMS]
    check('forms: the table in docs/NOTES.md is tried here', len(TABLE) > 20 and not missing, missing)
    for size in (0, 1, 2):
        b = boxes(FORMS, SIM_TEXTSIZE=size)
        check('forms: all of them set, size %d' % size, all(v[0] > 0 for v in b.values()), [f for f, v in b.items() if not v[0]])
    files = [os.path.join(d, f) for d, _, fs in os.walk('../notes') for f in fs if f.endswith('.md')]
    def note(f):
        try: text = notes.Note(f).text('aqa')[0]
        except Exception: return None
        t = page(text)[1]
        return [q for q in t if not q[0]], len(t)
    got = {f: r for f, r in zip(files, pool.map(note, files)) if r}
    check('forms: every formula in the notes', len(got) == len(files) > 1 and sum(n for _, n in got.values()) > 30 and not any(b for b, _ in got.values()), [f for f, (b, _) in got.items() if b] or (len(files), len(got)))

if 'rules' in PARTS:
    F = ['a', 'b', 'ab', '2ab', '2', 'a+b', 'a-b', 'a=b', '-b', '-', '+', '=', 'a<b', 'cos(b)', 'a+cos(b)', 'cos(b)+a', 'log(2,b)', 'a+log(2,b)', 'log(2,b)+a', '2cos(b)', 'a+b "if" a', 'b "if" a', 'a×b', '(a)', '(a)b', 'a/b', 'a*b', '(a/b)', '(x)', 'abs(a/b)', 'abs(x)',
         '√(a/b)', '√x', '[a/b]_0^2', 'x^(a+b)', 'x^(ab)', 'a*x', 'x', '∫a*dx', '∫a', 'dx', '[[a],[b],[a]]', '[[a]]', 'In $a/b$ it', 'In $a$ it', 'In $∑_(r=1)^n a$ it', '∑_(r=1)^n a', '∑a', '2 "N"', '"N"', 'a "N"']
    B = boxes(F)
    w = lambda f: B[f][0]
    high = lambda f: B[f][1] + B[f][2]
    plus, equal = w('a+b') - w('a') - w('b'), w('a=b') - w('a') - w('b')
    check('rules: a product: no room', w('ab') == w('a*b') == w('a') + w('b') and w('2ab') == w('2') + w('ab') and w('(a)b') == w('(a)') + w('b'), B)
    check('rules: + and - have room, = has more, x too', plus - w('+') >= 8 and equal - w('=') > plus - w('+') and w('a-b') == w('a+b') and w('a×b') > w('ab') + 14 and w('a<b') >= w('a=b') - 2, (plus, equal, w('+'), w('=')))
    check('rules: a sign in front: no room', w('-b') == w('-') + w('b'), (w('-b'), w('-'), w('b')))
    check('rules: the same round a + before a name', w('a+cos(b)') - w('a') - w('cos(b)') == plus and w('a+log(2,b)') - w('a') - w('log(2,b)') == plus, B)
    check('rules: ... and behind its bracket', w('cos(b)+a') - w('a') - w('cos(b)') == plus and w('log(2,b)+a') - w('a') - w('log(2,b)') == plus, B)
    check('rules: ... and with words behind it', w('a+b "if" a') - w('b "if" a') - w('a') == plus, B)
    check('rules: a thin space: 2 cos, and before dx', 2 <= w('2cos(b)') - w('2') - w('cos(b)') <= 5 and 2 <= w('∫a*dx') - w('∫a') - w('dx') <= 5, B)
    check('rules: a unit behind a number', 2 <= w('2 "N"') - w('2') - w('"N"') <= 5 and w('a "N"') == w('a') + w('"N"'), B)
    check('rules: what is raised has none', w('x^(a+b)') - w('x^(ab)') < plus, B)
    check('rules: a fraction is full size on a line of its own, small in a sentence', high('a/b') > 1.4 * (high('In $a/b$ it')) and B['a/b'][1] > 20, B)
    check('rules: brackets, bars, a root, [ ] as high as a fraction', all(high(f) >= high('a/b') > high('(x)') for f in ('(a/b)', 'abs(a/b)', '√(a/b)', '[a/b]_0^2')) and high('√(a/b)') > high('√x') + 15, B)
    check('rules: a matrix is as high as its rows', high('[[a],[b],[a]]') > 2.4 * high('[[a]]'), B)
    check('rules: a sum: its ends above and below, in a sentence beside it', high('∑_(r=1)^n a') > high('∑a') + 14 and high('In $∑_(r=1)^n a$ it') < high('∑a') + 8 and w('∑_(r=1)^n a') < w('∑a') + 14, B)
    a, _ = page('$$a/b=c$$')
    k = ink(a) > .8
    runs = [(y, x, n) for y in range(k.shape[0]) for m in re.finditer(r'1{9,}', ''.join('01'[int(v)] for v in k[y])) for x, n in ((m.start(), m.end() - m.start()),)]
    check("rules: a fraction's bar stands in the middle of the =", len(runs) == 3 and runs[1][0] * 2 == runs[0][0] + runs[2][0] and runs[0][2] == runs[2][2], runs)

    # (v210texland: the power's own index put the power below the line. Its size was right all the same: so the picture)
    def feet(f):
        """the lowest and the highest row of its first letter, and of all of it"""
        a = ink(page('$$%s$$' % f)[0]) > .4
        cols = np.where(a.any(0))[0]
        one = cols[:np.where(np.diff(cols) > 1)[0][0] + 1]
        rows, first = np.where(a.any(1))[0], np.where(a[:, one].any(1))[0]
        return first[-1], first[0], rows[-1], rows[0]
    for f in ('m^(b_n/c)', 'm^(b_n)', 'm^(-b_n/(2c))', 'm^(b/c)'):
        l, t, L, T = feet(f)
        check('rules: %s: the power stands above' % f, L <= l + 2 and T < t - 3, (l, t, L, T))
    # (the 0 touched the 2 of π/2 above it)
    B2 = boxes(['In $∫_0^(π/2) a$ it', 'In $∫_0^2 a$ it', 'In $∫^(π/2) a$ it', 'X"~"N', 'X=N', 'XN', '"~"'])
    check('rules: a fraction above an integral in a sentence does not touch what is below', B2['In $∫_0^(π/2) a$ it'][2] > B2['In $∫_0^2 a$ it'][2], B2)
    B3 = boxes(['[a]_0^(π/2)', '[a]_0^2'], SIM_TEXTSIZE=0)
    check('rules: nor does one at a square bracket', B3['[a]_0^(π/2)'][2] > B3['[a]_0^2'][2], B3)
    check('rules: ~ has the room of =', B2['X"~"N'][0] - B2['XN'][0] - B2['"~"'][0] >= 8, B2)
    l, t, L, T = feet('m_(b^n)')
    check('rules: m_(b^n): the index stands below', L > l + 1 and T >= t - 3, (l, t, L, T))

if 'sizes' in PARTS:
    S = [boxes(['x', 'a/b', 'In $x$ it'], SIM_TEXTSIZE=z) for z in (0, 1, 2)]
    check('sizes: Small, Normal, Large grow', S[0]['x'][1] < S[1]['x'][1] < S[2]['x'][1] and S[0]['a/b'][1] < S[1]['a/b'][1] < S[2]['a/b'][1], S)
    for z in (0, 1, 2):
        # (row by row: the raised x stands to the right of an empty column)
        for f in ('m^x', 'm_x', 'm^(e^x)'):
            a = ink(page('$$%s$$' % f, SIM_TEXTSIZE=z)[0]) > .25
            cols = np.where(a.any(0))[0]
            last = cols[np.where(np.diff(cols) > 1)[0][-1] + 1:] if (np.diff(cols) > 1).any() else cols[-6:]
            rows = np.where(a[:, last].any(1))[0]
            check('sizes: %s, size %d: the x is at least 7 px high' % (f, z), len(rows) >= 7, (len(rows), list(last)))
        a = ink(page('mmm $xxx$', SIM_TEXTSIZE=z)[0]) > .5
        cols = np.where(a.any(0))[0]
        cut = np.argmax(np.diff(cols))
        rows = [np.where(a[:, c].any(1))[0] for c in (cols[:cut + 1], cols[cut + 1:])]
        check('sizes: a formula in a sentence, size %d: on the base line, as high as the words within 1 px' % z, rows[0][-1] == rows[1][-1] and abs(len(rows[0]) - len(rows[1])) <= 1, [(r[0], r[-1]) for r in rows])

    # (v210texland: one in a sentence that is wider than its row was cut at the right)
    LONG = '∫(2x+5)/(x^2+9)*dx=ln(x^2+9)+5/3*"arctan"(x/3)+c'
    for z in (1, 2):
        for f in ('$%s$' % LONG, '2. In: $∫_0^(π/2) 4cos^2(θ)*dθ=∫_0^(π/2) 2(1+cos(2θ))*dθ$', '- So $%s$' % LONG):
            a = ink(page(f, SIM_TEXTSIZE=z)[0], x1=396) > .25
            right = np.where(a.any(0))[0][-1]
            check('sizes: a long formula in a sentence, size %d: not cut (%s)' % (z, f[:6]), 300 < right < 388, right)

STORE = tempfile.mkdtemp()
os.makedirs(STORE + '/My files')
open(STORE + '/My files/Sheet.md', 'w').write('# Sheet\n' + 'Words before it.\n' * 12 + '$$x=(-b±√(b^2-4ac))/(2a)$$\nThen $x^2+1$ here.\n' * 6)
def sim(keys, store=None, **e):
    """the last screen, the texts on it"""
    d = store or tempfile.mkdtemp(dir=TMP)
    if not store: shutil.copytree(STORE, d, dirs_exist_ok=True)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env(SIM_APP='os', SIM_STORE=d, SIM_TEXTLOG=1, SIM_TEXLOG=1, **e))
    log = p.stderr.decode('latin-1')
    a = np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.stdout[:2] == b'P6' else np.zeros((216, 384, 3), int)
    return a, [t for _, _, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log[log.rfind('\nKEY '):], re.M)], len(re.findall('^TEX ', log, re.M))
same = lambda a, b: a.shape == b.shape and (a == b).all()
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
Q = lambda words: 'HOME CATALOG ' + ' '.join(LET[c] for c in words)
SHEET = 'SQRT DOWN DOWN OK OK PGDOWN PGDOWN'
TURN = ' TOOLS DOWN DOWN EXE'

if 'heavier' in PARTS:
    F = ['a+b', '(-b±√(b^2-4ac))/(2a)', '[[a],[b],[a]]', '∫_0^2 x*dx', 'cases([[x^2,x<0],[2x,x>=0]])']
    A, B = boxes(F), boxes(F, SIM_BOLDMATHS=1)
    check('heavier: nothing moves', A == B, (A, B))
    for f in F:
        a, b = (ink(page('$$%s$$' % f, SIM_BOLDMATHS=v)[0]).clip(0) for v in (0, 1))
        check('heavier: more ink, nowhere less: ' + f, b.sum() > 1.25 * a.sum() and (b - a).min() > -.08, (a.sum(), b.sum(), (b - a).min()))
    d = tempfile.mkdtemp(dir=TMP)
    shutil.copytree(STORE, d, dirs_exist_ok=True)
    thin, _, _ = sim(SHEET)
    heavy, _, _ = sim(SHEET + TURN, store=d)
    dark = lambda a: (765 - a[24:].sum(2)).sum() / 765
    check('heavier: TOOLS turns it on the open page at once', not same(thin[24:], heavy[24:]) and dark(heavy) > 1.05 * dark(thin), (dark(thin), dark(heavy)))
    words = np.where((abs(thin - heavy).sum(2) > 0).any(1))[0]
    check('heavier: ... which stays where it was: the words stand still', same(sim(SHEET + ' UP DOWN')[0], thin) and same(sim(SHEET + TURN + ' UP DOWN')[0], heavy) and same(sim(SHEET + TURN + TURN)[0], thin), words[:5])
    check('heavier: it is kept', same(sim('HOME ' + SHEET, store=d)[0][24:], heavy[24:]))
    check('heavier: TOOLS says how it is', [t for t in sim(SHEET + ' TOOLS')[1]][-2:] == ['Bold Maths', 'Off'] and sim(SHEET + ' TOOLS', SIM_BOLDMATHS=1)[1][-1] == 'On')
    row = lambda **e: sim(Q('NOTES AND WORKING') + ' EXE', **e)[1]
    PAGE = 'TAN DOWN DOWN DOWN DOWN OK' + ' DOWN' * 7
    check('heavier: its row is under Fonts', 'Bold Maths' in sim(PAGE)[1], sim(PAGE)[1])
    check('heavier: HOME\'s search finds it, and lights it', any('Bold Maths' in t for t in sim(Q('BOLD MATHS'))[1]) and same(sim(Q('BOLD MATHS') + ' EXE')[0], sim(PAGE)[0]))
    check('heavier: the row turns it', dark(sim(PAGE + ' OK HOME ' + SHEET)[0]) > 1.05 * dark(thin))
    check('heavier: with Notes and Working in CASIO letters no row, and it is not found', 'Bold Maths' not in sim(PAGE, SIM_SMOOTHTEXT=0)[1] and not any('Bold Maths  ' in t for t in sim(Q('BOLD MATHS'), SIM_SMOOTHTEXT=0)[1]))
    check('heavier: the row comes and goes with Fonts > Notes and Working', 'Bold Maths' not in sim(PAGE + ' UP OK' + ' DOWN' * 4 + ' OK UP OK BACK')[1] and 'Bold Maths' in sim(PAGE + ' UP OK' + ' DOWN' * 4 + ' OK UP OK OK DOWN OK BACK')[1])

if 'themes' in PARTS:
    names = re.findall(r'^\s*PALX?\("([^"]+)"', open('../src/theme.c').read(), re.M)       # (in their order: a theme's number)
    def lum(c):
        c = np.asarray(c) / 255.
        c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        return c @ [.2126, .7152, .0722]
    def contrast(n):
        a, _ = page('$$x^2+u_n$$\nIn $x$ it', SIM_THEME=names.index(n))
        a = a[26:120, :380]
        g = lum(np.median(a.reshape(-1, 3), axis=0))
        l = lum(a)
        r = np.where(l > g, (l + .05) / (g + .05), (g + .05) / (l + .05))
        rows = np.where((r > 2).any(1))[0]
        first = r[rows[0]:rows[0] + 24]                     # (the formula: a letter's line is where a column is darkest)
        c = first.max(0)
        return float(np.median(c[c > 2]))
    C = dict(zip(names, pool.map(contrast, names)))
    check('themes: all of them', len(C) == len(names) > 40 and len({page('x', SIM_THEME=k)[0].tobytes() for k in range(len(names))}) == len(names), names)
    for n, v in C.items(): check('themes: %s: a thin letter\'s lines stand out 4.5 to 1' % n, v >= 4.5, '%.1f' % v)

if 'off' in PARTS:
    T = '$$x=(-b±√(b^2-4ac))/(2a)$$\nThen $x^2+1$ here.\n'
    a, t = page(T, SIM_SMOOTHTEXT=0)
    b, t2 = page(T, SIM_NOPART='rfs,rfn,rfl,tex,texm,texl')
    c, t3 = page(T, SIM_SMOOTHTEXT=0, SIM_BOLDMATHS=1)
    check('off: Smooth Notes off: tex.c isn\'t asked, the file missing is the same, Bold Maths changes nothing', not t and not t2 and not t3 and same(a, b) and same(a, c), (len(t), len(t2), len(t3)))
    k = ink(a)
    check('off: ... and it is in Casio\'s letters: no grey', ((k > .1) & (k < .9)).sum() == 0, ((k > .1) & (k < .9)).sum())
    x = page('Words alone, and 5 of them.\\n', SIM_NOPART='tex')[0]
    check('off: a note without maths is the same without it', same(x, page('Words alone, and 5 of them.\\n')[0]))
    for part in ('tex', 'texm'):
        a, t = page(T, SIM_NOPART=part)
        check('off: without %s alone the words stay smooth, the maths is Casio\'s' % part, not t and not same(a, b), len(t))
    check('off: ... and TOOLS has no Bold Maths', 'Bold Maths' not in sim(SHEET + ' TOOLS', SIM_NOPART='tex')[1] and 'Text Size' in sim(SHEET + ' TOOLS', SIM_NOPART='tex')[1])
    for name, keys in (('Calculate', 'OK FRAC 1 DOWN 2 RIGHT PLUS SQRT 3 EXE'), ('Working', 'OK FRAC 1 DOWN 2 RIGHT PLUS FRAC 1 DOWN 3 EXE TOOLS'), ('Solve a Question', '0 OK'), ('the formula sheet of a form', Q('QUADRATIC') + ' OK')):
        on, off = sim(keys, SIM_BOLDMATHS=1), sim(keys, SIM_SMOOTHTEXT=0)
        check('off: %s: as before' % name, not on[2] and same(on[0], off[0]) and len(np.unique(on[0].reshape(-1, 3), axis=0)) > 1, on[2])

if 'licence' in PARTS:
    lic = open('../../docs/licences/AMSFonts-OFL.txt', encoding='latin-1').read()
    check('licence: the font\'s licence is here', 'American Mathematical Society' in lic and 'SIL OPEN FONT LICENSE' in lic.upper() and 'PERMISSION & CONDITIONS' in lic)
    for f, words in (('../../NOTICE.md', 'docs/licences/AMSFonts-OFL.txt'), ('../../README.md', 'Computer Modern'), ('../src/sysapp.c', 'Computer Modern, (C) AMS, SIL OFL 1.1'), ('../src/texfont.h', 'SIL Open Font License')):
        check('licence: %s names it' % f[6:], words in open(f, encoding='utf-8').read())
    names = [n.lower() for n in re.findall(r'^"(\S+)" is a Reserved Font Name', lic, re.M)]
    ours = ''.join(open('../src/' + f, encoding='utf-8').read().lower() for f in os.listdir('../src') if re.match(r'te?xfont', f))
    check('licence: ours doesn\'t bear a reserved name', len(names) > 50 and not [n for n in names if n in ours], [n for n in names if n in ours])

shutil.rmtree(TMP, True); shutil.rmtree(STORE, True)
print('v210textest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
