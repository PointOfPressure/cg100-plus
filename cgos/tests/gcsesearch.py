#!/usr/bin/env python3
"""HOME's search with Exam Board: GCSE: how many of gcsesearch_words.txt's words have the right row among the first three. A measurement,
not a suite; gcseboardtest holds its numbers (docs/reports/REPORT-gcse-all.md).
    tests/gcsesearch.py [-v] [--board N] [--sim SIM]        -v: each word that is not there, and what is"""
import os, re, subprocess, sys
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
arg = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
SIM, BOARD = os.path.abspath(arg('--sim', HERE + '/../sim/build/sim')), arg('--board', '2')
LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def rows(words):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_BOARD=BOARD)
    keys = ['HOME', 'CATALOG'] + ['DOT' if c == ' ' else LETTER[c] for c in re.sub('[^A-Z ]', '', words.upper())]
    log = subprocess.run([SIM] + keys, capture_output=True, timeout=120, env=e).stderr.decode('latin-1')
    d = re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log[log.rfind('KEY '):], re.M)
    return [t for x, y, t in sorted(d, key=lambda q: int(q[1])) if int(x) in SL.XS and int(y) >= SL.Y0]
L = []
for l in open(HERE + '/gcsesearch_words.txt', encoding='utf8'):
    if l[0] == '#' or not l.strip(): continue
    part, words, right = l.rstrip('\n').split(' | ', 2)
    L += [(part, w.strip(), right) for w in words.split(';')]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 4))) as ex: R = list(ex.map(lambda q: rows(q[1]), L))
at = [next((i + 1 for i, t in enumerate(r) if re.search(q[2], t)), 0) for q, r in zip(L, R)]
for kind, name in (('ae', 'the papers\' words'), ('o', 'other words for them'), ('r', 'the reports\' words')):
    P = [(q, a) for q, a in zip(L, at) if q[0][0] in kind]
    parts = {q[0] for q, a in P}
    print('%-22s %4d: first %d, in three %d, on the first page %d' % (name, len(P), sum(a == 1 for q, a in P), sum(0 < a <= 3 for q, a in P), sum(a > 0 for q, a in P))
          + ('; of %d parts %d have a word in three' % (len(parts), len({q[0] for q, a in P if 0 < a <= 3})) if kind == 'ae' else ''))
if '-v' in sys.argv:
    for q, a, r in zip(L, at, R):
        if not 0 < a <= 3: print('%s: %s: wants %s, at %d: %s' % (*q, a, [t[:32] for t in r[:4]]))
