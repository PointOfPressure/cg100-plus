#!/usr/bin/env python3
"""V200SUBJSEARCH: CATALOG in a subject searches that subject (docs/reports/REPORT-v200subjsearch.md).

1. words    20 words of each subject (v200subjsearch_words.py): the right page is among the first three rows
2. notes    a word that only a note has: the page's name, under it the line with the word in blue; OK opens the page with that line in view
3. nothing  a word nobody has: "Search everywhere" alone; OK is HOME's search with the word; BACK, BACK: the subject's search, its list
4. back     from a result to the results as they were, from the search to the list, sublist, page or form it was opened from; HOME goes HOME
5. where    the hint in the lists, Search in TOOLS, CATALOG in a field is Casio's Catalog
6. home     HOME's search has the notes too: under every name, 12 at most, only of the subjects taken
7. cost     a letter there costs less than one in HOME's search
    python3 tests/v200subjsearchtest.py [-v]"""
import io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
from v200subjsearch_words import WORDS                      # noqa: E402
SIM = os.environ.get('COST_SIM', HERE + '/../sim/build/sim')
VERB = '-v' in sys.argv
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
EVERYWHERE, LINE = 0xc3fb, 0xc3fa
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600] if not ok else ''))


def T(w): return ' '.join(LET[c] for c in w)


class Run:
    """the last screen and what was drawn, and the rows of the last list: (name, line or None)"""
    def __init__(self, app, keys, env):
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update(SIM_APP=app, SIM_TEXTLOG='1', SIM_ROWLOG='1', SIM_COST='1', **env)
        p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
        self.png, log = p.stdout, p.stderr.decode('latin-1')
        if p.returncode: print('sim ended with', p.returncode, keys[-120:])
        last = log[max(log.rfind('\nKEY '), 0):]
        self.text = [(int(y), int(x), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', last, re.M)]
        self.all = ' '.join([t for _, _, t in self.text] + re.findall('^BNLINE *(.*)', last, re.M))
        self.cost = [int(l.split()[2]) for l in log.split('\n') if l.startswith('COST ')]
        self.rows, self.ids = [], []
        if '\nFOUND ' not in log: return
        names = {int(i): n for i, n in re.findall(r'^ROWG? (\d+)\|([^|\n]*)', log, re.M)}
        tail = log[log.rindex('\nFOUND '):]
        note = {int(i): (n, l) for i, _, n, l in re.findall(r'^NOTE (\d+)\|([^|]*)\|([^|]*)\|(.*)$', tail, re.M)}
        names.update((int(i), 'Topic ' + n) for i, n in re.findall(r'^TOPIC (\d+)\|(.*)$', tail, re.M))
        self.ids = [int(i) for i in tail.split('\n')[1].split('|')[1].split() if int(i) != LINE]
        self.rows = [note.get(i) or (names.get(i, str(i)).split('  ')[0], None) for i in self.ids]

    def pic(self): return Image.open(io.BytesIO(self.png)).convert('RGB')


pool = ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 8)))
def go(l): return list(pool.map(lambda a: Run(*a), l))
OPEN = {s: a[:3] for s, a in WORDS.items()}
def at(s, keys): a, o, e = OPEN[s]; return a, o + ' ' + keys, e


#--- 1. the words
Q = [(s, w) for s, a in WORDS.items() for w in a[3]]
for (s, w), r in zip(Q, go([at(s, 'CATALOG ' + T(w[0])) for s, w in Q])):
    check('words %s: %s' % (s, w[0]), any(n in w[1:] for n, _ in r.rows[:3]), 'wants %s, got %s' % (w[1:], r.rows[:5]))
for s, a in WORDS.items(): check('words %s: 20 of them' % s, len(a[3]) == 20, len(a[3]))

#--- 2. words of the notes
def blue(im): return sum(1 for p in im.crop((40, 60, 345, 190)).getdata() if p[2] > 200 and p[0] < 60 and p[1] < 60)
NOTES = [('biology', 'negative'), ('chemistry', 'warming'), ('physics', 'kelvin'), ('gcse', 'corresponding'), ('computing', 'worm'), ('formulae', 'friction')]
for (s, w), r, o in zip(NOTES, go([at(s, 'CATALOG %s' % T(w)) for s, w in NOTES]), go([at(s, 'CATALOG %s OK' % T(w)) for s, w in NOTES])):
    check('notes %s: %s is in no name' % (s, w), r.rows and not any(w in n.lower() for n, _ in r.rows), r.rows)
    check('notes %s: %s, the line has it' % (s, w), r.rows and w in (r.rows[0][1] or '').lower(), r.rows[:3])
    check('notes %s: %s opens at that line' % (s, w), w in o.all.lower(), o.all[:300])
r = go([at('computing', 'CATALOG ' + T('packet'))])[0]
check('notes: the word is blue in the rows that are not lit', len(r.rows) > 1 and blue(r.pic()) > 40, (r.rows, blue(r.pic())))

#--- 3. nothing found
S = list(OPEN)
for s, a, b, c, d, e in zip(S, *[go([at(s, k) for s in S]) for k in ('CATALOG 0 0 0', 'CATALOG 0 0 0 OK', 'CATALOG 0 0 0 OK BACK', 'CATALOG 0 0 0 OK BACK BACK', '')]):
    check('nothing %s: one row' % s, a.ids == [EVERYWHERE] and 'Search everywhere' in a.all, a.rows)
    check('nothing %s: then HOME\'s search, the word typed' % s, 'Search: ZZZ' in b.all and 'No Match' in b.all, b.all)
    check('nothing %s: BACK is the subject\'s again' % s, c.png == a.png, c.all)
    check('nothing %s: BACK again, its list' % s, d.png == e.png, d.all)
a, b = go([at('biology', 'CATALOG %s OK' % T('derivative')), ('os', 'HOME CATALOG ' + T('derivative'), {})])
check('nothing: everywhere finds what HOME finds', a.ids == b.ids and len(a.ids) > 1, (a.rows[:4], b.rows[:4]))

#--- 4. the way back
W = {'biology': 'dilution', 'chemistry': 'moles', 'physics': 'energy', 'gcse': 'angle', 'computing': 'data', 'discrete': 'path', 'formulae': 'sine'}
for s, a, b in zip(W, go([at(s, 'CATALOG %s DOWN' % T(w)) for s, w in W.items()]), go([at(s, 'CATALOG %s DOWN OK BACK' % T(w)) for s, w in W.items()])):
    check('back %s: from a result, the same row lit' % s, a.png == b.png and len(a.ids) > 1, b.all)
for s in S:
    a, b, c, d = go([at(s, ''), at(s, 'CATALOG BACK'), at(s, 'CATALOG CATALOG'), at(s, 'CATALOG E BACK'.replace('E', LET['e']))])
    check('back %s: from the search to the list' % s, a.png == b.png == c.png == d.png, b.all)
for s, k in (('biology', 'DOWN DOWN OK DOWN'), ('computing', 'DOWN OK DOWN'), ('computing', 'CATALOG %s OK' % T('worm')), ('formulae', 'DOWN OK DOWN DOWN'), ('formulae', 'CATALOG %s OK' % T('unit circle')),
             ('discrete', 'DOWN OK'), ('statistics help', 'DOWN OK')):
    a, b, c = go([at(s, k), at(s, k + ' CATALOG'), at(s, k + ' CATALOG BACK')])
    check('back %s, %s: the search, then as it was' % (s, k[:30]), a.png == c.png and a.png != b.png and b.rows, c.all[:200])
a, b, c = go([at('computing', 'CATALOG %s OK' % T('worm')), at('computing', 'CATALOG %s OK CATALOG %s OK BACK BACK' % (T('worm'), T('floating'))),
              at('computing', 'CATALOG %s OK CATALOG %s OK BACK BACK BACK BACK' % (T('worm'), T('floating')))])
check('back: a search opened in what a search opened', a.png == b.png and c.png == Run(*at('computing', '')).png, (b.all[:200], c.all[:200]))
bio = 'HOME CATALOG %s OK' % T('biology')
h, *l = go([('os', k, {}) for k in ('HOME', bio + ' CATALOG HOME', bio + ' CATALOG %s HOME' % T('dilution'), bio + ' CATALOG %s OK HOME' % T('dilution'), bio + ' HOME')])
check('back: HOME goes HOME', all(x.png == h.png for x in l), [x.all[:80] for x in l])

def body(r): return r.pic().crop((0, 24, 384, 216)).tobytes()          # (the sign of the size, in the status bar, goes with the next key)
# ... with the letters of what is read larger or smaller (+ and -): the page is as it was, and a line found is in view
for s, w in (('computing', 'worm'), ('biology', 'negative'), ('chemistry', 'warming'), ('statistics help', 'gust')):
    for size in ('PLUS', 'MINUS'):
        k = 'CATALOG %s OK %s' % (T(w), size)
        a, b, c, d = go([at(s, k), at(s, k + ' CATALOG BACK'), at(s, k + ' CATALOG %s OK BACK BACK' % T(w)), at(s, k + ' CATALOG %s OK' % T(w))])
        check('back %s, %s: a page in other letters' % (s, size), body(a) == body(b) == body(c), (a.all[:150], b.all[:150], c.all[:150]))
        check('notes %s, %s: found in other letters' % (s, size), w in d.all.lower(), d.all[:300])

#--- 5. where it is
for s, r in zip(S, go([at(s, '') for s in S])): check('where %s: the hint in its list' % s, '[CATALOG]: Search' in r.all, r.all[:200])
for s, k in (('biology', 'OK OK'), ('chemistry', 'OK OK'), ('physics', 'OK OK'), ('gcse', 'OK OK'), ('computing', 'OK OK'), ('discrete', 'OK OK')):
    a = Run(*at(s, k + ' TOOLS UP'))
    b = Run(*at(s, k + ' TOOLS UP OK'))
    check('where %s: Search in a form\'s TOOLS' % s, any(t.strip() == 'Search' for _, _, t in a.text) and ': type a ' in b.all, (a.all[-200:], b.all[:200]))
r = Run(*at('biology', 'OK OK DOWN CATALOG'))
check('where: in a field CATALOG is Casio\'s Catalog', 'Function Analysis' in r.all, r.all[:200])

#--- 6. HOME's search
# (four rows of names first, the third the C++ page Segment tree: the note's line is the fifth)
a, b, c, d = go([('os', 'HOME CATALOG ' + T('segments'), {'SIM_SUBJ': 'maths,computing'}), ('os', 'HOME CATALOG ' + T('segments'), {'SIM_SUBJ': 'maths'}), ('os', 'HOME CATALOG ' + T('data'), {}),
                ('os', 'HOME CATALOG %s DOWN DOWN DOWN DOWN OK' % T('segments'), {'SIM_SUBJ': 'maths,computing'})])
check('home: a word of a note', any(l and 'segments' in l for _, l in a.rows), a.rows)
check('home: OK opens it there', 'into segments' in d.all.replace('  ', ' '), d.all[:200])
check('home: not a subject\'s that is not taken', not any(l for _, l in b.rows), b.rows)
k = [i for i, (_, l) in enumerate(c.rows) if l]
check('home: under every name, 12 at most', k and len(k) <= 12 and k == list(range(k[0], k[0] + len(k))) and len(c.rows) - k[-1] <= 2, c.rows)

#--- 7. what a letter costs (the simulator's instructions; HOME's own: v110searchtest)
for s in S:
    n = len('hypothesis')
    m = max(Run(*at(s, 'CATALOG ' + T('hypothesis'))).cost[-n:])
    check('cost %s: %d a letter' % (s, m), m < 2500000, m)
print('passed %d of %d' % (passed, total))
