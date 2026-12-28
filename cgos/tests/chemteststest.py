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

def seen(query, **env):    # all the text drawn while opening the page and scrolling to its end, in order
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', **env)
    p = subprocess.run([SIM, 'CATALOG'] + word(query) + ['EXE'] + ['DOWN'] * 40, capture_output=True, timeout=120, env=e)
    rows = [l.split(' ', 3)[3] for l in p.stderr.decode('latin-1').split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
    return p.returncode, rows

def up(s):          # the calculator's raised and lowered characters (^2+ and _4), as the text log writes them
    out, mode = '', 0
    for c in s:
        if c in '^_': mode = c
        elif mode and c.isdigit(): out += '\\xe5\\x%s%s' % ('c' if mode == '^' else 'd', c)
        elif mode and c in '+-': out += '\\xe5\\xcb' if c == '+' else '\\xe5\\xcc'
        else: mode = 0; out += c
    return out

PAGES = [
    ('bromine water', 'Organic Tests', ['Alkene', 'Silver mirror', 'Blue to brick-red solid', 'Carboxylic acid', 'Primary or sec. alcohol', 'Aldehyde',
                                        'Tertiary alcohol, ketone', 'Chloroalkane', 'Bromoalkane', 'Iodoalkane']),
    ('test for ions', 'Tests for Ions', ['Cl^-', 'Br^-', 'I^-', 'SO_4^2-', 'CO_3^2-', 'NH_4^+', 'Fe^2+', 'Fe^3+', 'Cu^2+', 'White, dissolves in excess',
                                         'Deep blue solution', 'Al^3+',
                                         'OH^-', 'Ba^2+, Sr^2+', 'Mg^2+', 'Ca^2+', 'Blue-green solid', 'Brown solid, fizzes', 'White solid, fizzes']),
]
for query, title, want in PAGES:
    rc, rows = seen(query)
    check('%s: runs' % title, rc == 0, rc)
    check('%s: opens from "%s"' % (title, query), title in rows, rows[:20])
    for w in want: check('%s: %s' % (title, w), up(w) in rows, rows[-20:])
# a table's row has one translation for both its sides: looked up whole (before 27 Dec each side by itself, so all of them stayed English)
for query, want in (('test for ions', ('Solide blanc', 'Bleuit')), ('proton nmr', ('Type de proton', r'R-CO-CH (pr\xe6\x09s de C=O)')), ('infrared', ('O-H (acides)',))):
    rows = seen(query, SIM_LANG='fr')[1]
    for w in want: check('in French, %s: %s' % (query, w), w in rows, rows[-20:])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
