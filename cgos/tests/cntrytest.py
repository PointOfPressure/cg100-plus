#!/usr/bin/env python3
"""CNTRY1: the Catalog's root in Casio's order for each Country (System > Country).

International (screenshots from an fx-CG100, OS 02.00): 1 History .. 0 Statistics, A Angle/Coord/Sexa,
B Distribution, C Hyperbolic Calc, D Engineer Symbol, E Symbol, F All; Symbol is All's last list.
United Kingdom: the order it had. With the + on, Sci Constants is on row 6 (International) or A, Formulae is after it,
and Algebra, Calculus just before All.  Reads the drawn rows (SIM_TEXTLOG), no frames needed.
    tests/cntrytest.py
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
ok = n = 0
def check(name, good, why=''):
    global ok, n
    n += 1; ok += bool(good)
    if not good: print('FAIL', name, why)

def rows(keys, country, vanilla):
    env = dict(os.environ, SIM_APP='calc', SIM_TEXTLOG='1', SIM_COUNTRY='int' if country == 0 else 'uk')
    if country == 0: env['SIM_OSVER'] = '02.00.0000'       # (02.20's order: v200countrytest.py)
    if vanilla: env['SIM_VANILLA'] = '1'
    else: env.pop('SIM_VANILLA', None)
    err = subprocess.run([SIM] + keys.split(), env=env, capture_output=True).stderr.decode('latin1')
    err = err.split('\nKEY ')[-1]
    return [l.split(' ', 3)[3] for l in err.splitlines() if l.startswith('TEXT 67 ') and len(l.split(' ', 3)) == 4]

def root(country, vanilla):
    """every root row, from the screens DOWN shows"""
    seen = []
    for d in range(0, 24):
        for r in rows('CATALOG' + ' DOWN' * d, country, vanilla):
            if r not in seen: seen.append(r)
    return [r.split('  ')[0].strip() for r in seen]

HIST = 'History (Pin \\xe6\\xea)'
CASIO = ['Function Analysis', 'Probability', 'Numeric Calc', 'Unit Conversions', 'Variable Data', 'Vector', 'Matrix',
         'Complex Number', 'Statistics', 'Angle/Coord/Sexa', 'Distribution', 'Hyperbolic Calc', 'Engineer Symbol']
intl = root(0, True)
check('International, + off: Casio\'s order, Symbol row E', intl == [HIST] + CASIO + ['Symbol', 'All'], intl)
plus = root(0, False)
want = [HIST] + CASIO[:4] + ['Sci Constants', 'Formulae'] + CASIO[4:] + ['Symbol', 'Algebra', 'Calculus', 'All']
check('International, + on: Sci Constants row 6, Formulae after it, Algebra and Calculus before All', plus == want, plus)
sym = rows('CATALOG UP UP EXE', 0, True)
check('International: Symbol opens All\'s Symbol list', sym[:2] == ['\\xe5\\xdf\\x86()', '\\xb5^()'], sym)
all_last = rows('CATALOG UP EXE UP', 0, True)
check('International: All still ends with Symbol', all_last[-1:] == ['Symbol'], all_last)
uk = root(2, True)
check('United Kingdom, + off: unchanged, no Symbol row', 'Symbol' not in uk and uk[-1] == 'All' and uk[0] == HIST, uk)
check('United Kingdom differs from International', uk != intl, uk)
ukp = root(2, False)
check('United Kingdom, + on: Sci Constants still row A, Formulae B', ukp[10:12] == ['Sci Constants', 'Formulae'], ukp)
for c, k in ((0, '6'), (2, 'XTT')):
    check('country %d: key %s opens Sci Constants' % (c, k), rows('CATALOG ' + k, c, False)[:2] == ['Universal', 'Electromagnetic'], rows('CATALOG ' + k, c, False))
def values(keys):
    env = dict(os.environ, SIM_APP='calc', SIM_TEXTLOG='1', SIM_COUNTRY='uk'); env.pop('SIM_VANILLA', None)
    err = subprocess.run([SIM] + keys.split(), env=env, capture_output=True).stderr.decode('latin1').split('\nKEY ')[-1]
    return [(int(l.split()[2]), l.split('= ')[1]) for l in err.splitlines() if l.startswith('TEXT ') and ' = ' in l]
# (02.20's International order, the one its OS has: Sci Constants and Formulae follow Unit Conversions there too)
os.environ['SIM_OSVER'] = '02.20.0000'
env220 = dict(os.environ, SIM_APP='calc', SIM_TEXTLOG='1', SIM_COUNTRY='int'); env220.pop('SIM_VANILLA', None)
seen = []
for d in range(24):
    err = subprocess.run([SIM, 'CATALOG'] + ['DOWN'] * d, env=env220, capture_output=True).stderr.decode('latin1').split('\nKEY ')[-1]
    for l in err.splitlines():
        if l.startswith('TEXT 67 ') and l.split(' ', 3)[3].split('  ')[0].strip() not in seen: seen.append(l.split(' ', 3)[3].split('  ')[0].strip())
del os.environ['SIM_OSVER']
k = seen.index('Unit Conversions') if 'Unit Conversions' in seen else -9
check('International 02.20, + on: Sci Constants and Formulae after Unit Conversions, Vector then Matrix',
      seen[k + 1:k + 3] == ['Sci Constants', 'Formulae'] and seen[seen.index('Vector') + 1] == 'Matrix', seen)
v = values('CATALOG XTT 1')
check('constants: four rows, 31 px apart', [y for y, t in v] == [75, 106, 137, 168], v)
seen = []
for d in range(10):
    for y, t in values('CATALOG XTT 1' + ' DOWN' * d):
        if t not in seen: seen.append(t)
check('constants: all ten Universal ones are reached with DOWN', len(seen) == 10, seen)
check('constants: PGDOWN goes to the last row shown, then four on', values('CATALOG XTT 1 PGDOWN')[-1:] == v[-1:] and len(values('CATALOG XTT 1 PGDOWN PGDOWN')) == 4)
print('passed %d of %d' % (ok, n))
