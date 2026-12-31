#!/usr/bin/env python3
"""V210FINDIT: how many of v210findit_words.txt's searches on HOME have the right row among the first three (docs/reports/REPORT-v210findit.md).
    python3 tests/v210findit_words.py [-v] [the simulator]      prints a line for each that has not, and the counts"""
import os, re, subprocess, sys
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
WHO = {'F': 'maths,further,physics,chemistry', 'M': 'maths', 'G': 'maths,gcse'}


def rows(sim, words, subjects, more=()):
    """the rows on the first page of HOME's search with words typed"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_SUBJ=subjects)
    p = subprocess.run([sim, 'HOME', 'CATALOG'] + [LET[c] for c in words] + list(more), capture_output=True, timeout=300, env=e)
    log = p.stderr.decode('latin-1')
    t = re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log[max(log.rfind('\nKEY '), 0):], re.M)
    return [s for x, y, s in t if int(x) == SL.X and int(y) in SL.YS]


def cases():
    part = 0
    for l in open(os.path.join(HERE, 'v210findit_words.txt')):
        l = l.rstrip('\n')
        if re.match(r'# \d', l): part = int(l[2])
        if l and l[0] != '#': yield (part, *l.split('|'))


def right(got, want, k=3):
    return any(r.lower().startswith(w.lower()) for r in got[:k] for w in want.split(';'))


def measure(sim):
    ex = ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 8)))
    return [(c, r) for c, r in zip(cases(), ex.map(lambda c: rows(sim, c[2], WHO[c[1]]), cases()))]


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '-v']
    n = {}
    for (part, who, q, want), r in measure(a[0] if a else os.path.join(HERE, '../sim/build/sim')):
        ok = right(r, want)
        s = n.setdefault(part, [0, 0]); s[0] += ok; s[1] += 1
        if not ok or '-v' in sys.argv: print('%s %d%s %-28s %s' % ('ok  ' if ok else 'MISS', part, who, q, ' / '.join(r)))
    print(' '.join('%d: %d of %d' % (p, *s) for p, s in sorted(n.items())), '| all: %d of %d' % tuple(map(sum, zip(*n.values()))))
