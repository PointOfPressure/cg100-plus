#!/usr/bin/env python3
"""V210SHEETS: Database > Formulae's sheets, written and drawn as the subjects' notes are (cgos/sheets, tools/mksheets.py, src/dblearn.c, src/notepage.c).

  1. text      nothing lost and nothing added: every sheet of every board against the text that was checked against the board's documents
               (v210sheets_text.txt), a part at a time: every sign, fraction, power and word in its order, and after which formula a screen is opened.
               What is meant to be different is in CHANGED, with its reason. sheets_packed.c is what cgos/sheets has
  2. page      each sheet: every formula can be read, its name in the top bar, not a line cut in two by a page turn, no condition at the top
               of a page without its formula, Contents lists its parts
  3. opens     OK on each row that opens a screen: that screen, by the name on the row; BACK: the same page and place
  4. places    HOME and Database again: the same page and place; UP and DOWN go through the rows
  5. search    a formula found by HOME's search and by the subject's: the page opens with it on the screen; its line in the list is plain letters
  6. looks     six languages (the line that says the pages are in English), themes, Smooth Text on and off, three sizes: drawn, no colour without a theme's"""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '../tools')
import mksheets, sheetpage, zlib
SIM = '../sim/build/sim'
passed = failed = 0
def check(name, ok, what=''):
    global passed, failed
    passed, failed = passed + bool(ok), failed + (not ok)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok or what == '' else ': ' + str(what)[:700]))
def par(f, xs):
    with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as ex: return list(ex.map(f, xs))

#--- 1. the text -------------------------------------------------------------------------------------------------------
NC = lambda r: 'col{grid{{n}{%s}}}' % r
CHANGED = {     # sheet ('' all): (as it was, as it is, why)
    '': [(r'nCr=', NC('r') + '=nCr=', 'as the booklets print it: n over r, and what it is called on the calculator, once'),
         (r'nC([12rx])(?!=)', lambda m: NC(m[1]), 'n over r'),
         (r'lim(frac\{.*\}\{h\})ash→0', r'lim{h→0}\1', 'h→0 stands under lim'),
         (r'Sxx', 'S_{xx}', 'a real subscript'), (r'S∞', 'S_{∞}', 'the same')],
    'edexcel-booklet': [('RandomNumbers⟨', '⟨', 'the row that opens them has this very name')],
    'gcse-must-know': [('Cylindercurved', 'curved', 'Cylinder: is said once for both its formulas')],
}
ADDED = {       # words that are only in the new one, and why
    'edexcel-booklet': ['| or '],                                                  # two forms of an integral: a row each, a comma before
    'large-data-set': ['| Variable | Unit |', '| Station | Where |', '| Beaufort | Speed |'],     # a table has a heading
}
SIGNS = {0xe647: 'θ', 0xe64f: 'π', 0xe64b: 'μ', 0xe651: 'σ', 0xe594: '…', 0xe5be: '±', 0xe5bf: '∓', 0xe6b2: '≡', 0xe6b1: '≈', 0xe691: '→', 0xe6d6: '⇔', 0xe6c3: '∪',
         0xe6c4: '∩', 0x7f53: '∞', 0x11: '≠', 0x10: '≤', 0x12: '≥', 0xa9: '×', 0xb9: '÷', 0x9c: '°', 0x8c: '°'}
def plain(t):
    """what is left to compare: no spaces, commas and colons, sin(A) as sin A"""
    t = re.sub(r'[\s,:]', '', t).replace('...', '…').replace('−', '-').replace('²', '^{2}')
    t = re.sub(r'vec\{(.)\}', r'\1', t)
    return re.sub(r'(sin|cos|tan|sec|cot|ln)(\^\{2\})?\(([^()]*)\)', lambda m: m[1] + (m[2] or '') + m[3], t)
def old_parts():
    out, sheet = {}, None
    for l in open('v210sheets_text.txt', encoding='utf-8').read().split('\n'):
        if l.startswith('== '): sheet = out[l[3:]] = []; continue
        if l.startswith('# ') or not l: continue
        what, _, t = l.partition('|')
        if what == '#': sheet.append([plain(t), []]); continue
        sheet[-1][1].append((what, t))
    for name, parts in out.items():
        for p in parts:
            s, was = '', '-'
            for i, (what, t) in enumerate(p[1]):
                s += t
                later = next((w for w, _ in p[1][i + 1:] if w != '-'), None)
                if what != '-' and later != what: s += '⟨%s⟩' % what
            s = plain(s)
            for a, b, _ in CHANGED[''] + CHANGED.get(name, []): s = re.sub(a, b, s)
            p[1] = s
    return out
def trees(fs):
    r = subprocess.run([SIM, '--cudb-math'], input='\n'.join(fs) + '\n', capture_output=True, text=True, encoding='utf-8').stdout.split('\n')
    return dict(zip(fs, r))
def new_parts():
    text = {n: mksheets.sheet(n) for n in mksheets.ORDER}
    esc = lambda l: l.replace('\\|', '\x01')
    cells = lambda l: ' '.join(l.strip('|').split('|')) if l.startswith('|') else l
    maths = sorted({f.replace('\x01', '|') for t in text.values() for l in t.split('\n') for f in re.findall(r'\$+([^$]+)\$+', esc(l))})
    tree = trees(maths)
    out, bad = {}, [f for f in maths if tree[f] == '?' or '\t' in tree[f]]
    for name, t in text.items():
        out[name] = parts = []
        for a in ADDED.get(name, []): t = t.replace(a, '')
        for l in t.split('\n'):
            if l.startswith('## '): parts.append([plain(l[3:]), '']); continue
            if not l or re.match(r'[|-]+$', l): continue
            m = re.match(r'\[.*\]\(open:(.)\)$', l)
            if m: parts[-1][1] += '⟨%s⟩' % mksheets.OPENS[ord(m[1]) - 97]; continue
            l = cells(esc(l))
            l = re.sub(r'\$+([^$]+)\$+', lambda m: re.sub(r'<([0-9a-f]+)>', lambda c: SIGNS[int(c[1], 16)], tree[m[1].replace('\x01', '|')]), l)
            parts[-1][1] += plain(l)
    return out, bad
old, (new, bad) = old_parts(), new_parts()
check('every formula can be read and has all its signs', not bad, bad)
check('the same sheets', list(old) == list(new), (list(old), list(new)))
for name in old:
    check('%s: its parts, in their order' % name, [p[0] for p in old[name]] == [p[0] for p in new[name]], ([p[0] for p in old[name]], [p[0] for p in new[name]]))
    for (h, a), (_, b) in zip(old[name], new[name]):
        k = next((i for i, (x, y) in enumerate(zip(a + '$', b + '$')) if x != y), None)
        check('%s, %s: every line of it, none more' % (name, h), a == b, k is not None and 'was ...%s, is ...%s' % (a[max(0, k - 25):k + 40], b[max(0, k - 25):k + 40]))
packed = open('../src/sheets_packed.c').read()
check('sheets_packed.c is cgos/sheets (python3 tools/mksheets.py)', zlib.decompress(bytes(int(x) for x in re.search(r'sheets_z\[\d+\] = \{([\d,]+)\}', packed)[1].split(','))) == mksheets.raw())
check('sheet_tables.h is its tables', open('../src/sheet_tables.h').read() == mksheets.tables())

if '--text' in sys.argv: print('v210sheetstest: passed %d of %d' % (passed, passed + failed)); sys.exit(failed > 0)

#--- on the screen ------------------------------------------------------------------------------------------------------
import random
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def word(w): return ' '.join(LET[c] for c in w.upper())
def run(keys, img=False, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_COST='1', **env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    log = p.stderr.decode('latin-1').split('\n')
    return p.stdout if img else log
FORM = 'SQRT DOWN DOWN DOWN OK '
EDX, OCR, MEI, GCSE = dict(SIM_BOARD='1'), dict(SIM_SUBJ='maths=ocr'), dict(SIM_SUBJ='maths=mei'), dict(SIM_BOARD='2')
PAGES = {       # the sheet: how to get there, the name it has in the top bar, the board
    'aqa-booklet': (FORM + 'OK', 'A-level: Booklet', {}), 'must-know': (FORM + 'DOWN OK', 'A-level: Must Know', {}), 'gcse': (FORM + 'DOWN DOWN OK', 'GCSE: Formulae', {}),
    'edexcel-booklet': (FORM + 'OK', 'Edexcel: Booklet', EDX), 'large-data-set': (FORM + 'UP OK OK', 'Large Data Set', EDX), 'statistics-in-words': (FORM + 'UP OK DOWN OK', 'Statistics in Words', EDX),
    'gcse-must-know': (FORM + 'DOWN OK', 'Must Know', GCSE), 'ocr-mei-booklet ocr': (FORM + 'OK', 'OCR: Booklet', OCR), 'ocr-mei-booklet mei': (FORM + 'OK', 'MEI: Booklet', MEI)}
check('each sheet is looked at', sorted(PAGES) == sorted(mksheets.ORDER), sorted(PAGES))
heads = lambda n: [re.sub(r'[$*\\]', '', l[3:]) for l in mksheets.sheet(n).split('\n') if l.startswith('## ')]
links = lambda n: sorted({m for m in re.findall(r'^\[(.*)\]\(open:', mksheets.sheet(n), re.M)})
shown = lambda f: [(k, sheetpage.plain(t)) for k, t in sheetpage.lines(f)]
def there(f, name): return any(t == name and y == 3 for k, x, y, t in f)

#--- 2. the page --------------------------------------------------------------------------------------------------------
LOOKS = [(letters, size) for letters in '10' for size in ('012' if letters == '1' else '1')]
def dumped(a):
    n, (letters, size) = a
    keys, _, env = PAGES[n]
    return run(keys, SIM_NOTESHOT='-1', SIM_SMOOTHTEXT=letters, SIM_TEXTSIZE=size, **env)
D = [(n, l) for n in PAGES for l in LOOKS]
for (n, (letters, size)), log in zip(D, par(dumped, D)):
    wrong = [l for l in log if l.startswith('WRONG')]
    head = [l for l in log if l.startswith('HEAD')]
    check('%s, %s letters, size %s: every formula is drawn whole, %d headings' % (n, 'our' if letters == '1' else "Casio's", size, len(heads(n))), not wrong and len(head) == len(heads(n)), (wrong[:3], len(head)))
def walk(a):
    n, letters, key = a
    keys, _, env = PAGES[n]
    return sheetpage.frames(run(keys + (' ' + key) * (60 if key == 'RIGHT' else 200), SIM_SMOOTHTEXT=letters, **env))[-61 if key == 'RIGHT' else -201:]
W = [(n, l, k) for n in PAGES for l in '10' for k in ('RIGHT', 'DOWN')]
walks = dict(zip(W, par(walk, W)))
for n in PAGES:
    for l in '10':
        right, down = walks[n, l, 'RIGHT'], walks[n, l, 'DOWN']
        name = '%s, %s letters' % (n, 'our' if l == '1' else "Casio's")
        check('%s: its name in the top bar of every screen' % name, all(there(f, PAGES[n][1]) for f, _ in right + down))
        end = [next(i for i in range(len(w)) if all(h == w[-1][1] for _, h in w[i:])) for w in (right, down)]
        dead = [i for w, e in zip((right, down), end) for i in range(1, e) if w[i][1] == w[i - 1][1]]
        check('%s: every key moves something till the end is there' % name, not dead and end[0] < 60 and end[1] < 200, (dead, end))
        rows = [{x for f, _ in w for x in shown(f) if x[1][:len(PAGES[n][1])] != PAGES[n][1]} for w in (right, down)]
        check('%s: turning the pages shows every line that DOWN shows' % name, rows[0] == rows[1], rows[0] ^ rows[1])
        first = [shown(f)[1] for f, _ in right[1:end[0]] if len(shown(f)) > 1]
        check('%s: no page begins with the condition of the one before' % name, not [t for k, t in first if k == 'T' and re.match(r'(for|where|or)\b', t)], first)
def contents(n): return [t for k, x, y, t in sheetpage.frames(run(PAGES[n][0] + ' TOOLS OK' + ' DOWN' * 15, SIM_SLOW='1', **PAGES[n][2]))[-16][0]] + [t for f, _ in sheetpage.frames(run(PAGES[n][0] + ' TOOLS OK' + ' DOWN' * 15, SIM_SLOW='1', **PAGES[n][2]))[-16:] for k, x, y, t in f]
for n, c in zip(PAGES, par(contents, PAGES)):
    c = {x.strip().rstrip('.') for x in map(sheetpage.plain, c)}
    miss = [h for h in heads(n) if not any(x and (x == h or (len(x) > 9 and h.startswith(x.rstrip('… ')))) for x in c)]
    check('%s: TOOLS, Contents lists its %d parts' % (n, len(heads(n))), not miss, (miss, sorted(c)[:20]))
def jump(a): return shown(sheetpage.frames(run(PAGES[a[0]][0] + ' TOOLS OK' + ' UP' * a[1] + ' OK', SIM_SLOW='1', **PAGES[a[0]][2]))[-1][0])
J = [(n, up) for n in PAGES for up in (1, 2, 3)]          # (the list opens on the part that is on the screen: UP goes round to the last)
for n in PAGES:
    f = par(jump, [j for j in J if j[0] == n])
    check('%s: the last one of them goes there' % n, any(t.strip() == heads(n)[-1] for g in f for k, t in g), [g[:3] for g in f])

#--- 3. the screens they open --------------------------------------------------------------------------------------------
for n in PAGES:
    end = next(i for i in range(201) if all(h == walks[n, '1', 'DOWN'][-1][1] for _, h in walks[n, '1', 'DOWN'][i:]))
    def go(k):
        w = sheetpage.frames(run(PAGES[n][0] + ' DOWN' * k + ' OK BACK', **PAGES[n][2]))[-3:]
        t = next((t for kind, x, y, t in w[1][0] if y in (24, 25) and x in (0, 4)), None) or next((t for kind, x, y, t in w[1][0] if y == 3 and x > 30), None)
        return None if w[0][1] == w[1][1] else t, w[0][1] == w[2][1]
    got = par(go, range(end + 1))
    check('%s: its rows open %s' % (n, ', '.join(links(n)) or 'nothing'), sorted({t for t, _ in got if t}) == links(n), sorted({t for t, _ in got if t}))
    check('%s: BACK from there: the same screen' % n, all(b for t, b in got if t), [i for i, (t, b) in enumerate(got) if t and not b])

#--- 4. places -----------------------------------------------------------------------------------------------------------
for n in PAGES:
    keys, _, env = PAGES[n]
    at = keys + ' DOWN' * 9
    a, b, c, d = par(lambda k: run(k, img=True, **env), (at, at + ' HOME SQRT', keys, at + ' UP' * 30))
    check('%s: HOME, Database again: where it was' % n, a == b != c)
    check('%s: UP all the way: as it opened' % n, d == c)

#--- 5. search -----------------------------------------------------------------------------------------------------------
FIND = [        # typed in CATALOG of Formulae, the board, the row of the list, the page it opens and what is on its first screen
    ('cosine rule', {}, 'Cosine rule: a²=b²+c²-2bc cos(A)', 'A-level: Must Know', 'a²=b²+c²-2bccos(A)'), ('friction', {}, 'Friction: F≤μR', 'A-level: Must Know', 'F≤μR'),
    ('small angle', {}, 'Trigonometry: small angles', 'A-level: Booklet', 'sin(θ)≈θ'), ('geometric series', {}, 'Geometric series', 'A-level: Booklet', '(a(1-r^(n)))÷(1-r)'),
    ('sector', {}, 'Sector, angle θ in radians: s=rθ', 'A-level: Must Know', 's=rθ'), ('sphere', EDX, 'Surface area of sphere=4πr²', 'Edexcel: Booklet', 'Surface area of sphere=4πr²'),
    ('beaufort scale', EDX, 'Beaufort scale', 'Large Data Set', 'Beaufort scale'), ('sample variance', MEI, 'Sample variance', 'MEI: Booklet', 's²=(S(xx))÷(n-1)'),
    ('inverse proportion', GCSE, 'Inverse proportion: y=k/x', 'Must Know', 'y=(k)÷(x)')]
for (q, env, row, name, on), log in zip(FIND, par(lambda f: run(FORM + 'CATALOG ' + word(f[0]) + ' OK', **f[1]), FIND)):
    fr = sheetpage.frames(log)
    line = {}
    for k, x, y, t in fr[-2][0]:
        if not (line.get(y) and line[y][-1:] == [(x - 1, t)]): line.setdefault(y, []).append((x, t))
    l = [sheetpage.plain(''.join(t for i, (x, t) in enumerate(v) if not i or v[i - 1][1] != t)) for v in line.values()]
    check('search %s: the row "%s"' % (q.upper(), row), row in l, l)
    check('... opens %s with it' % name, there(fr[-1][0], name) and any(on in t for k, t in shown(fr[-1][0])), shown(fr[-1][0])[:6])
r = sheetpage.frames(run('CATALOG ' + word('formulae booklet') + ' OK'))[-1][0]
check("HOME's search: FORMULAE BOOKLET", any('A-level: Booklet' in t for k, x, y, t in r), r[:4])

#--- 6. the looks ---------------------------------------------------------------------------------------------------------
NAMES = re.findall(r'PALX?\("([^"]+)"', open('../src/theme.c').read())
def themed(a):
    th, n = a
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'log')
        run(PAGES[n][0] + ' DOWN' * 5 + ' RIGHT RIGHT', SIM_THEME=th, SIM_THEMECHECK='1', SIM_THEMELOG=f, **PAGES[n][2])
        return open(f).read()[:200] if os.path.exists(f) else ''
TH = [(th, n) for th in NAMES for n in ('aqa-booklet', 'large-data-set')]
bad = {t[0]: r for t, r in zip(TH, par(themed, TH)) if r}
for th in NAMES: check('theme %s: only its colours' % th, th not in bad, bad.get(th))
LANGS = ('fr', 'es', 'pt', 'it', 'nl')
def notice(l):
    f = sheetpage.frames(run(PAGES['aqa-booklet'][0], SIM_LANG=l))[-1][0]
    return shown(f)
en = shown(sheetpage.frames(run(PAGES['aqa-booklet'][0]))[-1][0])
for l, f in zip(LANGS, par(notice, LANGS)):
    more = [x for x in f if x not in en]
    check('%s: a line of its own language above the first part, the sheet itself as it is' % l, f[0] == en[0] and 1 <= len(more) <= 2 and f[1] in more and ('T', 'Binomial expansion') in f, f[:5])
print('v210sheetstest: passed %d of %d' % (passed, passed + failed))
sys.exit(failed > 0)
