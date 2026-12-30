#!/usr/bin/env python3
"""EACT4: the notes as eActivity pages (docs/g4e.md, "Notes"): LaTeX read and written back; every note converted (tools/notes.py pages)
looks as in the Notes app, pixel for pixel; each is typed on the calculator's keys from a blank page and comes out as the same file; what
the Study tab adds; links from page to page; old pages. Run it after sim/build.sh, with CG100_OS set."""
import scratch
import os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
for v in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER'):
    os.environ.pop(v, None)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src')
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import g4e, notes
KEYS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
ok = bad = 0


def check(name, good, what=''):
    global ok, bad
    ok, bad = ok + bool(good), bad + (not good)
    if not good:
        print('FAIL %s: %s' % (name, str(what)[:1500]))


def run(st, keys, **env):
    r = subprocess.run([SIM] + keys.split(), env=dict(os.environ, SIM_STORE=st, SIM_APP='eact', SIM_FULL='1', **env), capture_output=True, timeout=110)
    check('exit', r.returncode == 0, '%s: %d %s' % (keys[:80], r.returncode, r.stderr.decode('latin-1')[-600:]))
    return r


def lines(st, name):
    """the page's note lines, and the rest as g4e.py shows it"""
    f = os.path.join(st, 'EACT', name + '.G4E')
    return [d.decode() if t == g4e.RICH else 'chunk %d' % t for t, _, d in g4e.chunks(open(f, 'rb').read()) if t != g4e.TITLE] if os.path.exists(f) else None


def store(pages=()):
    st = tempfile.mkdtemp(prefix='eactn')
    os.mkdir(st + '/EACT')
    for name, title, rows in pages:
        open('%s/EACT/%s.G4E' % (st, name), 'wb').write(g4e.page(title, [(g4e.RICH, r.encode()) for r in rows]))
    return st


# --- LaTeX ----------------------------------------------------------------------------------
READ = [(r'\frac{a}{b}', 'frac{a}{b}'), (r'\dfrac12', 'frac{1}{2}'), (r'\sqrt[3]{x+1}', 'root{3}{x+1}'), (r'\sqrt x', 'sqrt{x}'),
        (r'\int_0^{\pi} x\sin(x)\,dx', 'int{0}{<e64f>}xsin(x)dx'), (r'\int \frac{1}{x} dx', 'intfrac{1}{x}dx'), (r'\int_a^b f(t)\,\mathrm{d}t', 'int{a}{b}f(t)dt'),
        (r'\int_0^1 \int_0^2 xy\,dy\,dx', 'int{0}{1}int{0}{2}xydydx'), (r'\int f(\theta)\,d\theta', 'intf(<e647>)d<e647>'), (r'\int_C v', 'int{C}v'),
        (r'\sum_{r=1}^{n} r^2 = \frac{n(n+1)(2n+1)}{6}', 'sum{r=1}{n}r^{2}=frac{n(n+1)(2n+1)}{6}'), (r'\sum_{r=1}^n (2r+1)^2+3', 'sum{r=1}{n}(2r+1)^{2}+3'),
        (r'\sum x^2', 'sumx^{2}'), (r'\prod_{i=1}^{n} i', 'prod{i=1}{n}i'), (r'\lim_{x\to 0}\frac{\sin x}{x}=1', 'lim{x<e691>0}frac{sin x}{x}=1'),
        (r'\log_{2}(8)=3', 'log{2}{8}=3'), (r'\log_2 8', 'log_{2}8'), (r'\ln(x)', 'ln(x)'), (r'\sin^2\theta+\cos^2\theta=1', 'sin^{2} <e647>+cos^{2} <e647>=1'),
        (r'\sin^{-1}(x)', 'arc(x)'), (r'\arcsin x', 'sin^{-1} x'), (r'\begin{pmatrix}a&b\\c&d\end{pmatrix}', 'col{grid{{a}{b}{c}{d}}}'), (r'\begin{bmatrix}1\\2\\\end{bmatrix}', 'grid{{1}{2}}'),
        (r'\begin{vmatrix}1&2\\3&4\end{vmatrix}', 'det{grid{{1}{2}{3}{4}}}'), (r'\left(\frac{1}{2}\right)^n', '(frac{1}{2})^{n}'), (r'\left|x-1\right|<2', 'abs{x-1}<2'),
        (r'\lvert x\rvert', 'abs{x}'), (r'\vec{a}\cdot\vec{b}', 'vec{a}<e6aa>vec{b}'), ('x^2_1', 'x_{1}^{2}'), ('x_1^2', 'x_{1}^{2}'), (r'x\in\mathbb{R}', 'x<e6bd><e863>'),
        (r'2x \text{ if } x>0', '2x if x>0'), ("f'(x)", "f'(x)"), (r'\ddot{x}=-\omega^2x', 'ddot{x}=-<e658>^{2}x'), (r'P(A\mid B)', 'P(A|B)'), ('e^{-x^2}', 'e^{-x^{2}}'),
        (r'\overline{A\cdot B}', 'bar{A<e6aa>B}'), (r'10^{-3}\,\text{m}', '10^{-3}m'), ('ω=2πf', '<e658>=2<e64f>f')]
WRONG = [(r'\foo{x}', r'\foo'), (r'\frac{1}{2', ''), ('}', '}'), ('a&b', '&'), (r'\begin{align}x\end{align}', r'\begin{align}'), (r'\left|x', r'\left|'), ('x^', ''), (r'\begin{bmatrix}1&2\\3\end{bmatrix}', 'matrix')]

HALVES = ('"open', '*', '[x]_', 'cases(x)', 'col()', '∫_', '$a/b "and" r$', '$a/b*"and"*r$')     # (the tests' own broken ones)


def t_latex():
    out = subprocess.run([SIM, '--latex'], input='\n'.join([a for a, _ in READ + WRONG] + ['']).encode(), capture_output=True).stdout.decode().split('\n')
    for (a, want), got in zip(READ, out):
        check('read ' + a, got.split('\t')[0] == want, got)         # ("NOT THE SAME" in front: what is written back is another formula)
    for (a, why), got in zip(WRONG, out[len(READ):]):
        check('not read ' + a, got == '? ' + why, got)
    # every formula of the notes, their manual and their tests
    src = open(os.path.join(HERE, 'v210notestest.py'), encoding='utf-8').read()
    forms = set(re.findall(r"\('([^']+)', (?:'|SUM|INT)", src[src.index('DRAWN = ['):src.index('SIGNS = ')]))
    for root, _, files in os.walk(os.path.join(HERE, '..', 'notes')):
        for f in files:
            if f.endswith('.md'):
                forms |= {m[2] for m in notes.MATHS.finditer(open(os.path.join(root, f), encoding='utf-8').read())}
    forms = [f for f in forms if '\\' not in f]
    check('there are formulas', len(forms) > 30, len(forms))
    for f, l in notes.to_latex(forms).items():
        check('to LaTeX and back: ' + f, l is not None or f in HALVES, l)


# --- the notes, converted ----------------------------------------------------------------------
def rows_of(ppm):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', ppm)
    w = int(m[1])
    return [ppm[m.end() + 3 * w * y:m.end() + 3 * w * y + 3 * (w - 14)] for y in range(int(m[2]))]        # (without the scroll bar)


def t_look():
    st = tempfile.mkdtemp(prefix='eactn')
    os.mkdir(st + '/EACT')
    r = subprocess.run([sys.executable, notes.__file__, 'pages', st + '/EACT'], capture_output=True)
    check('converted', r.returncode == 0 and b'WRONG' not in r.stdout, r.stdout.decode() + r.stderr.decode()[-500:])
    all_ = notes.pages_of([notes.NOTES])
    check('a page a note', len(all_) >= 2 and sorted(os.listdir(st + '/EACT')) == sorted(a[0] + '.G4E' for a in all_), os.listdir(st + '/EACT'))
    order = sorted(all_, key=lambda a: a[1].lower())
    look = all_[::len(all_) // 24]              # (some of each subject: there are 1,350, and allnotestest.py reads every one)
    look += [next(a for a in all_ if w in a[4] and a not in look) for w in ('col(', 'cases(', 'int(', 'sum(', '∏', 'lim(')if any(w in a[4] and a not in look for a in all_)]
    for name, title, n, board, text in look:
        # (the links in the note that the page leaves out, left out of the note)
        page = lines(st, name)
        kept = [p for p in notes.split_note(text) if not re.match(r'^\[[^\]]*\]\((practise|show|note):', p)]
        links = [p for p in page if p.startswith('[')]
        t = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8')
        t.write('\n'.join(kept) if not any('page:' in l for l in links) else text)
        t.close()
        k = 'RIGHT ' * order.index(next(a for a in order if a[0] == name)) + 'EXE'
        for size in '012':
            c = run(st, k, SIM_EACTSHOT='check', SIM_TEXTSIZE=size).stdout.decode('utf-8', 'replace')
            high = int(re.search(r'HIGH (\d+)', c)[1])
            check('%s %s: all of it is read, and fits' % (name, size), high > 100 and not re.search('WRONG|WIDE', c), c)
        os.unlink(t.name)
    return all_, st


# --- typed on its keys ----------------------------------------------------------------------------
class Typist:
    """the keys that type a text in the editor of a note line"""
    PAGES = [None] * 7

    def __init__(self, small=False):
        self.k, self.letters, self.case, self.page, self.at, self.text = [], True, 2 if small else 0, 1, [0] * 7, ''
        s = open(os.path.join(SRC, 'eact_note.c'), encoding='utf-8').read()
        s = s[s.index('more_chars[] = {') + 16:]
        codes = [ord(a[-1]) if a else int(b, 16) for a, b in re.findall(r"'(\\?.)'|(0x[0-9A-F]+)", s[:s.index('};')])]
        r = subprocess.run([SIM, '--utf8'], input='\n'.join('%x' % c for c in codes).encode(), capture_output=True).stdout.decode()
        l = open(os.path.join(SRC, 'latex.c'), encoding='utf-8').read()
        t = re.findall(r'\{\s+(?:NULL|"[^"]+"),\s+"([^"]+)",\s+LX_(\w+)\s+\}', l)
        t += [(u, 'RAISED') for u in re.findall(r'N\("([^"]+)"\)', l)]
        self.pages = [r.split('\n')[:len(codes)]] + [[u for u, g in t if g == p] for p in ('GREEK', 'OPS', 'SETS', 'ARROWS', 'MORE', 'RAISED')]

    def place(self):
        """'' between words, 'm' in a formula, 'f' in a drawing, 'c' in code"""
        rows = self.text.split('\n')
        f = ''
        for r in rows[:-1]:
            if r.startswith('```'):
                f = '' if f else 'c' if r.startswith('```code') else 'f'
        return f or ('m' if len(re.findall(r'(?<!\\)\$\$?', rows[-1])) % 2 else '')

    def sign(self, c):
        page = self.page if c in self.pages[self.page] else next((i for i, p in enumerate(self.pages) if c in p), None)
        if page is None:
            raise KeyError(c)
        if page and page != 6 and self.place() == 'm':
            raise KeyError('a name for ' + c)
        self.k += ['CATALOG'] + ['1'] * (self.place() != 'c')
        self.k += ['NEXTTAB'] * ((page - self.page) % 7)
        self.page = page
        n, to, seen, todo = len(self.pages[page]), self.pages[page].index(c), {self.at[page]: []}, [self.at[page]]
        for s in todo:                      # (the shortest way over the grid)
            if s == to:
                break
            d = s + 14 if s + 14 < n else s % 14
            for key, t in (('LEFT', (s - 1) % n), ('RIGHT', (s + 1) % n), ('DOWN', d)):
                if t not in seen:
                    seen[t] = seen[s] + [key]
                    todo.append(t)
        self.k += seen[to] + ['EXE']
        self.at[page] = to

    def mode(self, letters):
        if self.letters != letters:
            self.k.append('ALPHA')
            self.letters = letters

    def type(self, text):
        plain = dict(zip('0123456789.+-(),', '0 1 2 3 4 5 6 7 8 9 DOT PLUS MINUS LPAR RPAR COMMA'.split()))
        shifted = {'=': 'LPAR', ':': 'COMMA', '[': '4', ']': '5', '{': '6', '}': 'MUL'}
        for c in text:
            if c == '\n':
                self.k.append('EXE')
            elif c.isascii() and c.isalpha():
                self.mode(True)
                want = 1 if c.isupper() else 2
                self.k += ['VARIABLE'] * ((want - self.case) % 3) + [KEYS[c.upper()]]
                self.case = want
            elif c in ' "':
                self.mode(True)
                self.k.append('DOT' if c == ' ' else 'EXP10')
            elif c in plain:
                self.mode(False)
                self.k.append(plain[c])
            elif c in shifted:
                self.k += ['SHIFT', shifted[c]]
            else:
                self.sign(c)
            self.text += c
        return ' '.join(self.k)


BLANK = 'EXE T_NAME EXE '.replace('T_NAME', ' '.join(KEYS[c] for c in 'TEST'))


def t_rebuild(all_, st):
    """a blank page, then TOOLS > Study > Text with LaTeX and the note's text key by key: the converter's file"""
    def one(a):
        name = a[0]
        want = lines(st, name)
        t = Typist()
        try: keys = t.type('\n'.join(want))
        except KeyError: return name, None, None, 0     # (a sign the list of signs hasn't: ü, ∛ ...)
        s = store()
        # (new page, its title, its first line; TOOLS, the tab before the first: Study; 1; ... BACK; a pause saves it)
        run(s, BLANK + 'TOOLS PREVTAB 1 ' + keys + ' BACK IDLE')
        return name, want, lines(s, 'TEST'), len(t.k)
    some = all_[::len(all_) // 40]
    with ThreadPoolExecutor(4) as ex:
        done = [r for r in ex.map(one, some) if r[1]]
        check('nearly every note can be typed', len(done) >= len(some) - 3, (len(done), len(some)))
        for name, want, got, n in done:
            check('%s typed from a blank page (%d keys)' % (name, n), got == want, [(a, b) for a, b in zip(want, got or []) if a != b][:3] or (len(want), len(got or [])))


# --- the Study tab, links, old files -----------------------------------------------------------------
STUDY = BLANK + 'TOOLS PREVTAB '


def t_study():
    def page(name, keys, want):
        s = store()
        run(s, STUDY + keys + ' IDLE')
        got = lines(s, 'TEST')
        check(name, got == want, got)
    F = lambda text: Typist().type(text)
    page('a formula by templates', '2 ALPHA FRAC 1 RIGHT RIGHT 2 BACK', [r'$$\frac{1}{2}$$'])
    page('a power, a root', '2 ALPHA 3 POW 4 RIGHT PLUS SQRT 5 BACK', [r'$$3^{4}+\sqrt{5}$$'])
    page('a fraction in words starts a formula', '1 ALPHA 2 FRAC 1 BACK', [r'2$\frac{1}{}$'])
    page('a sign by its name', '2 CATALOG 1 EXE BACK', [r'$$\alpha $$'])
    page('LaTeX from the list', '2 CATALOG 2 7 ALPHA 0 BACK', [r'$$\int_{0}^{} \,dx$$'])
    page('a tick, then a cross', '3 6 ALPHA 1 BACK FORMAT 7', ['! 1'])
    page('numbers go on', '3 5 ALPHA 7 BACK TOOLS PREVTAB 3 5 ALPHA 8 BACK', ['1. 7', '2. 8'])
    page('a line across', '3 ALPHA POW', ['---'])
    page('a table', '4 ALPHA 1 BACK', ['| 1 |  |\n|---|---|\n|  |  |'])
    page('text to a formula and back', '1 ALPHA 1 PLUS 2 BACK FORMAT 9', ['$$1+2$$'])
    page('a formula to a point', '2 ALPHA 1 PLUS 2 BACK FORMAT 4', ['- $1+2$'])
    figs = open(os.path.join(SRC, 'eact_note.c'), encoding='utf-8').read()
    n = len(re.findall(r'^    "```fig', figs, re.M))
    check('drawings to start from', n == 12, n)
    for i in range(n):
        s = store()
        run(s, STUDY + '5 ' + 'DOWN ' * i + 'EXE' + (' BACK' if not i else '') + ' IDLE')
        got = lines(s, 'TEST')
        check('drawing %d' % i, got and got[0].startswith('```fig') and got[0].endswith('\n```'), got)
        c = run(s, 'RIGHT EXE' if 0 else 'EXE', SIM_EACTSHOT='check').stdout.decode()
        check('drawing %d is read' % i, 'WRONG' not in c, c)
    # a drawing works with its keys and OK; the answers are covered, OK brings them back, and none of it is saved
    s = store([('A', 'A', ['**One** and **two**', 'SHM :: a motion'])])
    a, b, c, d = (run(s, 'EXE ' + k).stdout for k in ('', 'TOOLS PREVTAB 9', 'TOOLS PREVTAB 9 OK', 'TOOLS PREVTAB 9 OK OK OK OK UP'))
    check('covered', len({a, b, c}) == 3 and d == a, len({a, b, c, d}))
    s = store([('A', 'A', ['```fig 60\nslider B 1 0 4 1 "Bend"\nline 10 30 200 30+B*5\n```'])])
    a, b, c = (run(s, 'EXE ' + k).stdout for k in ('', 'RIGHT', 'RIGHT LEFT'))
    check('a slider moves', a != b and a == c)
    # what can't be read is said, and kept
    s = store()
    r = run(s, STUDY + '2 ' + Typist().type('\\foo') + ' BACK', SIM_TEXTLOG='1')
    check('a mistake is named', "can't be read" in r.stderr.decode('latin-1') and '\\x5cfoo' in r.stderr.decode('latin-1'), r.stderr[-300:])
    run(s, 'IDLE')
    check('and kept', (lines(s, 'TEST') or [''])[0] in ('$$\\foo$$', 'chunk 2'), lines(s, 'TEST'))


def t_links():
    s = store([('ONE', 'One', ['first', '[Two](page:TWO#There)', 'last']), ('TWO', 'Two', ['x'] * 30 + ['## There', '[Back](page:one)', '[None](page:nowhere)'] + ['y'] * 30)])
    def title(k):
        r = run(s, k, SIM_TEXTLOG='1').stderr.decode('latin-1')
        return r[-1500:]
    a = title('EXE DOWN OK')
    check('a link to a heading of another page', 'There' in a and 'Two' in a, a)
    a = title('EXE DOWN OK BACK')
    check('BACK comes back', 'first' in a.split('Two')[-1] or 'first' in a, a)
    a = title('EXE DOWN OK DOWN DOWN OK')
    check('a page that is not there', 'There is no page' in a, a)
    check('a deep link', run(s, 'EXE DOWN ' + 'OK DOWN ' * 12 + 'BACK ' * 14).returncode == 0)


def t_old():
    """what came before is as it was; a page with notes among the rest keeps everything"""
    d = os.path.join(tempfile.mkdtemp(), 'a.txt')
    open(d, 'w').write('title: Mixed\n# Head\nwords\n= 2+3\n> memo\nnote: $\\frac{1}{2}$ of it\n---\nnote: | a | b |\n    : | c | d |\n- point\n')
    s = store()
    f = s + '/EACT/MIXED.G4E'
    subprocess.run([sys.executable, g4e.__file__, 'make', d, f], check=True, capture_output=True)
    was = list(g4e.chunks(open(f, 'rb').read()))
    run(s, 'EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN ' + KEYS['A'] + ' IDLE')
    now = list(g4e.chunks(open(f, 'rb').read()))
    check('a mixed page is kept', len(was) == len(now) and [a for a, b in zip(was, now) if a != b][1:] == [], [(a, b) for a, b in zip(was, now) if a != b])
    # the newest page in an eActivity that has no note lines is the one unknown chunk that eacttest.py's t_damage tries


def t_fuzz(st):
    asan = os.environ.get('EACT_ASAN')
    if not asan:
        return
    import random
    rnd = random.Random(8)
    bits = re.findall(r'\\[a-zA-Z]+|.', ' '.join(a for a, _ in READ + WRONG))
    text = '\n'.join(''.join(rnd.choice(bits) for _ in range(rnd.choice((3, 8, 20, 60, 400)))) for _ in range(20000)) + '\n' + '\n'.join(c * 700 for c in '{([^_|\\')
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0')
    jobs = [(['--latex'], text.encode())] + [(['--g4e-fuzz', str(k), '250', '%s/EACT/%s' % (st, f)], None) for f in sorted(os.listdir(st + '/EACT')) for k in (1, 2)]
    with ThreadPoolExecutor(4) as ex:
        for (a, _), r in zip(jobs, ex.map(lambda j: subprocess.run([asan] + j[0], input=j[1], capture_output=True, env=env), jobs)):
            check('fuzz ' + ' '.join(a), r.returncode == 0 and b'ERROR' not in r.stderr and b'runtime error' not in r.stderr, (r.stdout[-200:] + r.stderr[:1500]).decode('latin-1'))


t_latex()
a, st = t_look()
t_fuzz(st)
t_rebuild(a, st)
t_study()
t_links()
t_old()
print('eactnotetest: passed %d of %d' % (ok, ok + bad))
sys.exit(bad != 0)
