#!/usr/bin/env python3
"""V200FONT, CASIOFONT: CASIO's letters in three sizes on the pages that are read. docs/reports/REPORT-casiofont.md
    tests/v200fonttest.py [-v] [part ...]
1. pages    every page that has them, opened from HOME: no pixel of a letter's edge between ink and ground; [+] and [-] change the size, the ends
            stay, the sign is there after them and gone at the next key; nothing wider than the screen; TOOLS says it too; the same words in
            every size, in Vietnamese too
2. place    the line at the top stays there when the size changes; there and back is the picture there was
3. kept     one size for all pages, after HOME and after a new start
4. off      what Smooth Text was set to changes nothing; nor does the size with the + off
5. setting  Text Size: its row in Display Settings, HOME's search finds it
6. colours  in every theme and in custom ones: a page's words are in two colours, ink and ground
7. apart    menus, lists, titles, forms, Results, Show Working, the formula sheets, pictures: the same pixels in every size
8. line     a formula in a line of words stands on the words' base line, in each size
Prints 'passed N of M'."""
import scratch
import io, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM, VERB = os.path.abspath(os.environ.get('CG_SIM', '../sim/build/sim')), '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['pages', 'place', 'kept', 'off', 'setting', 'colours', 'apart', 'line']
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400]))

LINES = ['Line %d of the note, with words enough that it does not fit in one row of the screen and goes on in the next' % i for i in range(1, 31)]
LINK = 'https://www.example.org/maths/a-level/further/mechanics/elastic-strings-and-springs/worked-examples.html'
FILES = {'Note.md': '# Chain rule\nThe **chain rule** is for a function of a function.\n- Not for a product\n\n' + '\n\n'.join(LINES) + '\n',
         'Formulas.md': '# In a line\nHHH $3$ HHH\n',
         'Zlink.md': 'See ' + LINK + ' for more.\n',
         'Table.csv': 'Word,Meaning,Marks\nderivative,the gradient function,12\nchain,one after the other,3.5\n' + 'mean,the sum over the number,4\n' * 20}
STORE = tempfile.mkdtemp()
os.makedirs(STORE + '/My files')
for n, t in FILES.items(): open(STORE + '/My files/' + n, 'w').write(t)
def custom(name, five): return 'name=%s\n' % name + ''.join('%s=#%s\n' % kv for kv in zip(('background', 'text', 'primary', 'secondary', 'accent'), five.split()))

def sim(keys, store=None, **e):
    """the last screen, the texts on it [(x, y, text)]; store: a folder that is kept"""
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    d = store or tempfile.mkdtemp()
    if not store: shutil.copytree(STORE, d, dirs_exist_ok=True)
    thm = e.pop('THM', None)
    if thm: open(d + '/CG100P.THM', 'w').write(thm)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=dict(env, SIM_APP='os', SIM_STORE=d, SIM_TEXTLOG='1', SIM_HELP='1', **{k: str(v) for k, v in e.items()}))
    if not store: shutil.rmtree(d, True)
    if p.returncode: return np.zeros((216, 384, 3), int), [(0, 0, 'rc %d' % p.returncode)]
    log = p.stderr.decode('latin-1')
    return (np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int),
            [(int(a), int(b), t) for a, b, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log[log.rfind('\nKEY '):], re.M) if int(a) < 900])
def par(jobs):
    for (name, _), r in zip(jobs, pool.map(lambda j: j[1](), jobs)): check(name, *(r if isinstance(r, tuple) else (r,)))
def same(a, b): return a.shape == b.shape and (a == b).all()

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def Q(words): return 'HOME CATALOG ' + ' '.join(LET[c] for c in words)         # HOME's search
MY = 'CATALOG 7 MINUS OK '                                                       # HOME's search > My Files: Formulas, Note, Table
FORMULAE = 'HOME OK CATALOG FRAC'
def example(tool): return Q(tool) + ' OK TOOLS OK UP OK'                        # a tool of Computer Science with its example, worked out
CHEM = Q('CHEMISTRY') + ' EXE EXE EXE TOOLS 1'
PAGES = {'a note': (MY + 'DOWN OK', {}), 'a table': (MY + 'DOWN DOWN OK', {}), 'Computer Science': (example('TRUTH TABLE'), {}),
         'Computer Science, a drawing': (example('DIJKSTRA'), {}), 'a science note': (CHEM, {}), 'a data table': (Q('INFRARED') + ' OK', {}), 'Help': (Q('HELP') + ' OK DOWN DOWN DOWN DOWN DOWN OK', {}),
         'Statistics in Words': (FORMULAE + ' DOWN' * 6 + ' EXE DOWN EXE', dict(SIM_BOARD=1)), 'Large Data Set': (FORMULAE + ' DOWN' * 6 + ' EXE EXE', dict(SIM_BOARD=1))}
SIGN = (slice(0, 22), slice(310, 384))                                          # where the sign is
def greys(a):
    """how many shades of grey (Light): what the edges leave; Casio's pages have one or two, of rules and heads"""
    v = a[22:].reshape(-1, 3)
    v = v[(np.ptp(v, axis=1) < 14) & (v[:, 0] > 24) & (v[:, 0] < 232)]
    return len(np.unique(v, axis=0))
def words(t): return re.sub(r'\s+', '', ''.join(s for _, _, s in sorted(t, key=lambda q: (q[1], q[0]))))

if 'pages' in PARTS:
    J = []
    for name, (keys, env) in PAGES.items():
        def run(keys=keys, env=env):
            n, tn = sim(keys, **env)
            l, tl = sim(keys + ' PLUS', **env)
            l2, _ = sim(keys + ' PLUS PLUS', **env)
            s, ts = sim(keys + ' MINUS', **env)
            s2, _ = sim(keys + ' MINUS MINUS', **env)
            bad = []
            if max(greys(n), greys(l), greys(s)) > 3: bad.append('letters that are not CASIO\'s')
            if same(n[22:], l[22:]) or same(n[22:], s[22:]) or same(s[22:], l[22:]): bad.append('the size is the same')
            if not same(l, l2) or not same(s, s2): bad.append('past the end')
            if (l[SIGN].sum(2) > 600).sum() < 100 or same(l[SIGN], s[SIGN]): bad.append('no sign')
            if (n[SIGN].sum(2) > 600).sum() > 60: bad.append('a sign without a key')
            back, _ = sim(keys + ' PLUS MINUS LEFT', **env)
            if (back[SIGN].sum(2) > 600).sum() > 60: bad.append('the sign stays')
            return not bad, bad
        J.append(('pages: %s: [+], [-], the ends, the sign' % name, run))
        def tools(keys=keys, env=env):
            _, t = sim(keys + ' TOOLS', **env)
            return any('Text Size' in s for _, _, s in t) and any('Normal' in s for _, _, s in t), t[-6:]
        J.append(('pages: %s: Text Size in TOOLS' % name, tools))
        def wide(keys=keys, env=env):
            bad = []
            for size in (0, 1, 2):
                a, _ = sim(keys, **dict(env, SIM_TEXTSIZE=size))
                if (abs(a[50:214, 377] - a[50:214, 378]).sum(1) > 60).any(): bad.append(size)
            return not bad, bad
        if name not in ('a table', 'Computer Science, a drawing'): J.append(('pages: %s: nothing runs under the scroll bar' % name, wide))   # (those two go on to the right)
    def pick():
        a, _ = sim(PAGES['Help'][0] + ' PLUS LEFT')
        b, _ = sim(PAGES['Help'][0] + ' TOOLS OK DOWN OK LEFT')
        return same(a[22:], b[22:])
    J.append(('pages: Help: Large from TOOLS is Large from [+]', pick))
    for tool in ('TRUTH TABLE', 'SIMPLIFY', 'DIJKSTRA', 'HUFFMAN', 'RPN'):
        def text(tool=tool):
            w = [words([q for q in sim(example(tool) + ' PGDOWN' * 0, SIM_TEXTSIZE=z)[1] if q[1] > 44]) for z in (0, 1, 2)]
            n = min(len(w[2]), 24)                            # (fewer rows fit in Large)
            return n > 10 and w[0][:n] == w[1][:n] == w[2][:n], (w[0][:40], w[1][:40], w[2][:40])
        J.append(('pages: %s: the same words in every size' % tool.title(), text))
    for name in ('Help', 'a science note'):
        def viet(keys=PAGES[name][0]):
            rows = [sorted((y, x, t) for x, y, t in sim(keys, SIM_LANG='vi', SIM_TEXTSIZE=z)[1] if y > 44) for z in (0, 1, 2)]
            w = [''.join(re.sub(r'\s+', '', t) for _, _, t in r) for r in rows]
            n = min(map(len, w)) - 12
            lone = [t for r in rows for _, _, t in r if re.fullmatch(r'\s*[a-z]\s*', t)]      # (a syllable cut in two)
            return n > 20 and w[0][:n] == w[1][:n] == w[2][:n] and not lone, (lone, [x[:n] for x in w])
        J.append(('pages: %s in Vietnamese: the same words in every size, none cut in two' % name, viet))
    par(J)

def top_line(t):
    """the number of the note's line that the first row on the screen belongs to"""
    rows = {}
    for x, y, s in sorted(t): rows[y] = rows.get(y, '') + s
    seen = [(y, int(m.group(1))) for y, s in rows.items() for m in [re.match(r'Line (\d+)', s)] if m and y > 5]
    return min(seen)[1] if seen else None
if 'place' in PARTS:
    J = []
    note = PAGES['a note'][0]
    for down in (1, 3, 5):
        def stay(down=down):
            a, ta = sim(note + ' PGDOWN' * down)
            tops = [top_line(ta)] + [top_line(sim(note + ' PGDOWN' * down + k)[1]) for k in (' PLUS', ' MINUS', ' PLUS MINUS MINUS', ' MINUS PLUS PLUS')]
            return None not in tops and max(tops) - min(tops) <= 1, tops
        J.append(('place: a note, %d pages down: its line stays' % down, stay))
        def back(down=down):
            first = lambda t: ''.join(s for x, y, s in sorted(t) if y == min(b for _, b, _ in t if b > 5))
            w = [first(sim(note + ' PGDOWN' * down + k)[1]) for k in (' PLUS MINUS', ' MINUS PLUS', ' PLUS MINUS MINUS PLUS', ' PLUS PLUS MINUS')]
            return len(set(w)) == 1 and w[0], w
        J.append(('place: a note, %d pages down: there and back' % down, back))
    def left():                                                             # (critsubjectsfix keeps a note's place while My files is open)
        w = [top_line(sim(note + ' PGDOWN PGDOWN PGDOWN BACK UP OK' + k + ' BACK DOWN OK')[1]) for k in ('', ' PLUS', ' MINUS')]
        return None not in w and w[0] > 3 and max(w) - min(w) <= 1, w
    J.append(('place: a note left and opened again, another size since', left))
    for size in ('', ' PLUS', ' MINUS'):
        def link(size=size):
            a, t = sim(MY + 'DOWN DOWN DOWN OK' + size + ' SHIFT')
            return LINK in words(t) and (a[24:, 378:] == a[-1, -1]).all(), words(t)
        J.append(('place: an address wider than the screen goes on in the next row%s' % size, link))
    for name in ('Help', 'Statistics in Words'):
        def there(keys=PAGES[name][0], env=PAGES[name][1]):
            a, ta = sim(keys + ' PGDOWN' * 2, **env)
            b, tb = sim(keys + ' PGDOWN' * 2 + ' PLUS', **env)
            first = [s.strip() for _, y, s in sorted(ta, key=lambda q: q[1]) if y > 22 and len(s) > 8][:6]
            now = ' '.join(s for _, y, s in tb if y > 0)
            return any(f[:12] in now for f in first), (first, now[:200])
        J.append(('place: %s: what was read is still there' % name, there))
    par(J)

if 'kept' in PARTS:
    d = tempfile.mkdtemp()
    shutil.copytree(STORE, d, dirs_exist_ok=True)
    sim(PAGES['Help'][0] + ' PLUS HOME', store=d)
    a, _ = sim(PAGES['a science note'][0], store=d)
    b, _ = sim(PAGES['a science note'][0], SIM_TEXTSIZE=2)
    c, _ = sim(PAGES['a science note'][0])
    check('kept: Large in Help is Large in a science note after a new start', same(a[22:], b[22:]) and not same(a, c))
    a, _ = sim(PAGES['Help'][0] + ' MINUS HOME ' + PAGES['a science note'][0])
    b, _ = sim(PAGES['a science note'][0], SIM_TEXTSIZE=0)
    check('kept: ... and with HOME between them', same(a[22:], b[22:]))
    cfg = [f for f in os.listdir(d) if f.upper().endswith('.CFG')]
    check('kept: it is in the settings file', len(cfg) == 1, os.listdir(d))
    shutil.rmtree(d, True)

if 'off' in PARTS:
    J = [('off: %s: what Smooth Text was set to changes nothing' % name, lambda k=keys, e=env: same(sim(k, **dict(e, SIM_SMOOTHTEXT=0))[0], sim(k, **dict(e, SIM_SMOOTHTEXT=1))[0])) for name, (keys, env) in PAGES.items()]
    for keys in ('', 'HOME 1 1 PLUS 2 EXE', 'HOME SQRT', 'HOME 2', 'HOME SQRT DOWN EXE'):
        J.append(('off: the + off: the size changes nothing (%s)' % keys, lambda keys=keys: same(sim(keys or 'wait=1', SIM_VANILLA=1, SIM_TEXTSIZE=0)[0], sim(keys or 'wait=1', SIM_VANILLA=1, SIM_TEXTSIZE=2)[0])))
    par(J)

if 'setting' in PARTS:
    im, t = sim(Q('TEXT SIZE') + ' OK')
    r = [s for x, y, s in t]
    check('setting: its row is in Display Settings', 'Text Size' in r and 'Display Settings' in r, r)
    a, _ = sim(Q('TEXT SIZE') + ' OK EXE DOWN EXE HOME ' + PAGES['Help'][0])
    b, _ = sim(PAGES['Help'][0], SIM_TEXTSIZE=2)
    check('setting: Large chosen there, Help is in it', same(a, b))
    for w in ('FONT', 'TEXT SIZE', 'LETTERS', 'SIZE'):
        _, t = sim(Q(w))
        check('setting: HOME\'s search finds it with ' + w, any('Text Size' in s for _, _, s in t), t)
    _, t = sim('HOME SETTINGS UP EXE', SIM_VANILLA=1)
    check('setting: no such row with the + off', not any('Text Size' in s for _, _, s in t))

CUSTOM = {'Reef': '081828 e0f0ff 103050 0a2038 40c0f0', 'Bubblegum': 'fff0f6 3c143c d6336c 7048e8 f06595', 'Yellow': 'ffff00 0000ff ff0000 00ff00 ffffff'}
if 'colours' in PARTS:
    names = re.findall(r'PALX?\("([^"]+)"', open('../src/theme.c').read())
    check('colours: the themes\' names were found', len(names) > 8, names)
    J = []
    def mixed(keys, env, box):
        n = [len(np.unique(sim(keys, **dict(env, SIM_TEXTSIZE=z))[0][box].reshape(-1, 3), axis=0)) for z in (0, 1, 2)]
        return n == [2, 2, 2], n
    plain = CHEM
    body = (slice(50, 150), slice(13, 376))
    for n in names: J.append(('colours: %s: words' % n, lambda n=n: mixed(plain, dict(SIM_THEME=n), body)))
    for n, five in CUSTOM.items():
        want = tuple(int(five[i:i + 2], 16) for i in (0, 2, 4))
        J.append(('colours: a theme of one\'s own, %s: it is the one on the screen' % n, lambda n=n, five=five, want=want: (abs(sim(plain, SIM_THEME=n, THM=custom(n, five))[0][205, 200] - want).max() <= 8, want)))
        J.append(('colours: a theme of one\'s own, %s: words' % n, lambda n=n, five=five: mixed(plain, dict(SIM_THEME=n, THM=custom(n, five)), body)))
    lit = PAGES['Statistics in Words'][0]
    for n in names:
        if not any(w in n for w in ('Gay', 'Femboy', 'Great Sage')): J.append(('colours: %s: a lit row' % n, lambda n=n: mixed(lit, dict(SIM_THEME=n, SIM_BOARD=1), (slice(78, 83), slice(4, 340)))))      # (those lit rows have more colours, a heart or a gold line)
    par(J)

if 'apart' in PARTS:
    APART = {'HOME': 'HOME', 'HOME\'s search': Q('CHAIN'), 'a Calculate Result': 'HOME 1 1 PLUS 2 EXE', 'My files\' list': MY, 'a list of topics': Q('CHEMISTRY') + ' EXE', 'a list of forms': Q('CHEMISTRY') + ' EXE EXE',
             'a form': Q('CHEMISTRY') + ' EXE EXE EXE', 'Computer Science\'s list': Q('COMPUTER SCIENCE') + ' EXE', 'Formulae': FORMULAE, 'the formula booklet': FORMULAE + ' EXE EXE', 'Must Know': FORMULAE + ' DOWN EXE EXE',
             'System': 'HOME SETTINGS', 'a menu of TOOLS': 'HOME 1 TOOLS', 'the Catalog': 'HOME 1 CATALOG', 'Solve a Question': Q('SOLVE A QUESTION') + ' OK', 'Statistics': 'HOME 2', 'Python': 'HOME DIV'}
    J = [('apart: %s' % n, lambda k=k: same(sim(k, SIM_TEXTSIZE=2)[0], sim(k, SIM_TEXTSIZE=0)[0])) for n, k in APART.items()]
    par(J)

if 'line' in PARTS:
    J = []
    for z in (0, 1, 2):
        def based(z=z):
            a, t = sim(MY + 'OK', SIM_TEXTSIZE=z)
            y = [y for _, y, s in t if s.startswith('HHH')]
            if not y: return False, t
            dark = a[y[0] - 8:y[0] + 26, 4:120].sum(2) < 300
            low = {int(np.nonzero(dark[:, c])[0][-1]) for c in range(3) for c in [np.nonzero(dark.sum(0) > 7)[0][c]]}       # an H's upright stroke
            all_ = int(np.nonzero(dark.any(1))[0][-1])
            return low == {all_}, (low, all_)
        J.append(('line: size %d: words and maths on one line' % z, based))
    par(J)
shutil.rmtree(STORE, True)
print('passed %d of %d' % (passed, total))
