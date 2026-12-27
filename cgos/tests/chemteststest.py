#!/usr/bin/env python3
"""Chemistry's Organic Tests and Tests for Ions pages: found by the question's words from HOME's search, and every
row, scrolled to, says what AQA 7405 expects. Prints 'passed N of M'."""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')
from sciplay import LET
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
passed = total = 0

def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:400]))

def word(w):        # the search starts with ALPHA locked: letters and spaces need no other key
    return ['DOT' if c == ' ' else LET.get(c, c) for c in w.upper()]

def seen(query):    # all the text drawn while opening the page and scrolling to its end, in order
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1')
    p = subprocess.run([SIM, 'CATALOG'] + word(query) + ['EXE'] + ['DOWN'] * 40, capture_output=True, timeout=120, env=e)
    rows = [l.split(' ', 3)[3] for l in p.stderr.decode('latin-1').split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
    return p.returncode, rows

PAGES = [
    ('bromine water', 'Organic Tests', ['Alkene', 'Silver mirror', 'Blue to brick-red solid', 'Carboxylic acid', 'Alcohol or aldehyde',
                                        'Tertiary alc., ketone', 'Chloroalkane', 'Bromoalkane', 'Iodoalkane']),
    ('test for ions', 'Tests for Ions', ['Cl-', 'Br-', 'I-', 'SO4 2-', 'CO3 2-', 'NH4+', 'Fe2+', 'Fe3+', 'Cu2+', 'White, dissolves in excess',
                                         'Deep blue solution',
                                         'OH-', 'Ba2+, Sr2+', 'Mg2+', 'Ca2+', 'Blue-green solid', 'Brown solid and fizz', 'White solid and fizz']),
]
for query, title, want in PAGES:
    rc, rows = seen(query)
    check('%s: runs' % title, rc == 0, rc)
    check('%s: opens from "%s"' % (title, query), title in rows, rows[:20])
    for w in want: check('%s: %s' % (title, w), w in rows, rows[-20:])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
