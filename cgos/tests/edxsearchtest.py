#!/usr/bin/env python3
"""EDXSEARCH: HOME's search with the board on Edexcel: a question's own words lead to the tool that answers it.
    tests/edxsearchtest.py [-v]        --count SIM: how many of the words another build finds (no suite)
edxsearch_words.txt: "part | words; words | the right row" (a pattern): single words and short phrases a student would
type for each part of 9MA0/01, 02, 31 and 32 (June 2022, 2023, 2024: parts named w), and the specification's other words
(s, h). Each is typed from HOME; the right row has to be one of the first three. A line that starts with ? holds words
that do not get there yet: printed with -v, not counted.
1. those words;  2. every row the word table (homesearch.c EDX) names is listed for one of its words, so no label
is misspelt;  3. what rows open;  4. AQA: the first page for edxsearch_aqa.txt's words is main's (recorded from
6a464452, the main without the table; rows of a science are left out), and none of the new rows is there.
Prints 'passed N of M'."""
import os, re, subprocess, sys
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def drawn(words, board='1', more='', sim=None, names=False):         # (y, x, text) drawn after the last key
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_BOARD=board, **{'SIM_ROWLOG': '1'} if names else {})
    keys = ['HOME', 'CATALOG'] + ['DOT' if c == ' ' else LETTER[c] for c in words.upper()] + more.split()
    log = subprocess.run([sim or SIM] + keys, capture_output=True, timeout=120, env=e).stderr.decode('latin-1')
    if names:                           # (V200SUBJSEARCH: without the words in notes, two places high, under the names)
        f = [int(i) for i in log[log.rindex('\nFOUND '):].split('\n')[1].split('|')[1].split()]
        names = next((k for k, i in enumerate(f) if 0xc390 <= i < 0xc3b8), 99)
        return [(int(y), int(x), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log[log.rfind('KEY '):], re.M) if int(y) < SL.Y0 + SL.PITCH * names]
    return [(int(y), int(x), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log[log.rfind('KEY '):], re.M)]
rows = lambda d: [t.replace('Solve a Question', 'Question') for y, x, t in sorted(d) if x in SL.XS and y >= SL.Y0]
SCIENCE = re.compile(r'  (Chemistry|Physics|Biology|Computer Science|Comp Science|CS|GCSE Maths|GCSE|Database)$|^Other subjects |^No Match$')
place = lambda r, right: next((i + 1 for i, t in enumerate(r) if re.search(right, t)), 0)

Q, LATER = [], []
for l in open('edxsearch_words.txt'):
    if l[0] == '#' or not l.strip(): continue
    part, words, right = l.rstrip('\n').lstrip('?').split(' | ', 2)
    (LATER if l[0] == '?' else Q).extend((part.strip(), w.strip(), right) for w in words.split(';'))
ex = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8)))
if '--count' in sys.argv:
    sim = os.path.abspath(sys.argv[sys.argv.index('--count') + 1])
    for kind in 'jsh':
        L = [q for q in Q + LATER if q[0][0] == kind]
        R = [place(r, q[2]) for q, r in zip(L, ex.map(lambda q: rows(drawn(q[1], sim=sim)), L))]
        print({'j': 'the papers', 's': 'specification', 'h': 'other words'}[kind], len(R), 'words: first', R.count(1), 'in three', sum(0 < x <= 3 for x in R))
    sys.exit()

#--- 1. the words
for (part, w, right), r in zip(Q, ex.map(lambda q: rows(drawn(q[1])), Q)):
    check('%s: %s' % (part, w), 0 < place(r, right) <= 3, '' if 0 < place(r, right) <= 3 else 'wants %s, got %s' % (right, r))
if VERB:
    for (part, w, right), r in zip(LATER, ex.map(lambda q: rows(drawn(q[1])), LATER)): print('later %s: %s: %s' % (part, w, r[:3]))

#--- 2. every label of the table
src = open('../src/homesearch.c', encoding='latin-1').read()
src = src[:src.index('//--- GCSE')] + src[src.index('hs_board_label[] = {'):]      # (GCSE's lines: gcseboardtest.py)
names = re.findall(r'L_\w+', src[src.index('enum { L_'):src.index('#define EDX(E)')])
label = dict(re.findall(r'\[(L_\w+) - HS_LABEL\] = "((?:[^"\\]|\\.)*)"', src))
check('every label has its text', set(label) == set(names) - {'L_'}, set(names) ^ set(label))
E = []
for words, to in re.findall(r'\bE\(((?:"[^"]*"\s*\\?\s*)+), ([^)]*)\)', src):
    for one in ''.join(re.findall(r'"([^"]*)"', words)).split(';'): E.append((one.split('|')[0], to))
got = list(ex.map(lambda e: rows(drawn(e[0].lstrip('='))), E))
for name, text in sorted(label.items()):
    text = re.sub(r'\\x[0-9a-f]{2}', '', text).split('  ')[-1].strip()      # (Casio's own characters out)
    check('row ' + text, any(name in e[1].split(', ') and any(text in t for t in r[:3]) for e, r in zip(E, got)))
check('every entry lists something', all(got), [e[0] for e, r in zip(E, got) if not r])
check('every entry has letters only', all(re.fullmatch(r'=?[a-z ]+', e[0]) for e in E))

#--- 3. what they open
for w, title in (('limitation', 'Projectile'), ('air resistance', 'Projectile'), ('month', 'Large Data Set'), ('heathrow', 'Large Data Set'),
                 ('interpret', 'Statistics in Words'), ('wheel', 'Sine, Cosine Model'), ('time delay', 'Differential Equation'),
                 ('cooling', 'Exponential Model'), ('rhombus', 'Vectors A, B, C, D'), ('bearing', 'Variable Acceleration'),
                 ('rod', 'Ladder'), ('distinct points', 'Range of k'), ('necessary assumption', 'Two Normals, Both'), ('concave', 'Stationary Points')):
    d = drawn(w, more='EXE')
    check('opens: ' + w, any(title in t for y, x, t in d if y < 40), [t for y, x, t in d][:3])
r = rows(drawn('strong'))
check('strong: correlation, then the acids', 'Correlation' in r[0] and 'Correlation' in r[1] and any('Acid' in t for t in r[2:]), r)
check('explain is no misspelling of explanatory', 'Statistics in Words' not in ' '.join(rows(drawn('explain interval'))))

#--- 4. AQA
G = [l.rstrip('\n').split('\t') for l in open('edxsearch_aqa.txt', encoding='utf-8')]
A = [[t for t in r if not SCIENCE.search(t)] for r in ex.map(lambda g: rows(drawn(g[0], '0', names=True)), G)]
for g, r in zip(G, A): check('AQA: ' + g[0], len(r) == len(g) - 1 and all(map(SL.same, r, g[1:])), '%s, was %s' % (r, g[1:]))
new = re.compile('Large Data Set  |Statistics in Words|Meets, Roots|Same P\(S')
check('AQA: none of the new rows', not any(new.search(t) for r in A for t in r))
print('passed %d of %d' % (passed, total))
