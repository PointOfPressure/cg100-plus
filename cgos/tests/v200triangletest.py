#!/usr/bin/env python3
"""Triangle: Sine, Cosine Rule (Solve a Question, + on), every set of three facts of a b c A B C Area, replayed from HOME.
    tests/v200triangletest.py [-v]
Two triangles, each from every three facts: the four others are on the answers (worked here by the cosine rule), or, from the
three angles, it says that they fix the shape only. Two sides and the area: both triangles, named acute and obtuse
(with GCSE, which goes on to every side and angle; the A-level boards' own form of it is in v110maths2test.py). Prints 'passed N of M'."""
import itertools, math, os, re, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sciplay import sim, plain, num, LET
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
N = 'abcABCS'
START = ['HOME', 'CATALOG'] + [LET[c] for c in 'TRIANGLE'] + ['EXE']
START2 = ['HOME', 'CATALOG'] + [LET[c] if c != ' ' else 'DOT' for c in 'SINE COSINE RULE'] + ['UP', 'EXE', 'EXE']      # (with GCSE: its own forms, then this one under Other subjects)
def facts(a, b, c):
    A = math.degrees(math.acos((b * b + c * c - a * a) / 2 / b / c)); B = math.degrees(math.acos((a * a + c * c - b * b) / 2 / a / c))
    return dict(zip(N, (a, b, c, A, B, 180 - A - B, b * c * math.sin(math.radians(A)) / 2)))
def rows(given, end=('NEXTTAB',)):
    two = set(given) in ({'a', 'b', 'S'}, {'a', 'c', 'S'}, {'b', 'c', 'S'})
    k = (START2 if two else START) + [x for n in N for x in (num('%.9g' % given[n]) + ['EXE'] if n in given else ['DOWN'])] + list(end) + ['DOWN'] * 16
    log = plain(sim(k, SIM_MATHLOG='1', SIM_BOARD='2' if two else '0')[1])
    out = []
    for part in log[log.rfind('KEY ' + end[-1]):].split('\nKEY '):
        out += [m.group(1).strip() for m in re.finditer(r'(?:TEXT|MATH) \d+ -?\d+ (.*)', part)]
    return out
def shows(r, v):
    n = [float(x) for t in r for x in re.findall(r'(?<![\w.])\d+(?:\.\d+)?', t)]
    return any(abs(x - v) < 2e-5 * v for x in n)
def one(job):
    tri, t = job
    f = facts(*tri)
    r = rows({n: f[n] for n in t})
    name = '%s from %s' % (tri, ''.join(t))
    if ''.join(t) == 'ABC': return name + ': the shape only', any('Still needed: side a' in x for x in r), r
    left = [n for n in N if n not in t and not shows(r, f[n])]
    return name, not left and not any('Still needed: one more value' in x for x in r), (left, r)
jobs = [(tri, t) for tri in ((5, 6, 7), (8, 5, 10)) for t in itertools.combinations(N, 3)]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
    for n, ok, i in ex.map(one, jobs): check(n, ok, i)
r = rows(dict(a=5, b=6, S=12))
check('5, 6, area 12: acute, sin C=0.8', any('C=53.13' in x for x in r) and any('C acute' in x for x in r), r)
check('and obtuse', any('or C=126.8' in x for x in r) and any('C obtuse' in x for x in r), r)
r = rows(dict(a=5, b=6, S=16))
check('area over 1/2 ab: no triangle', any('No triangle' in x or 'too large' in x for x in r), r)
r = rows(dict(a=5, b=6))
check('two facts: not enough', any('Still needed: one more value' in x for x in r), r)
f = facts(7.3, 9.8, 12.1)
for t in ('aAB', 'aBC'):                        # the cosine rule gives the 3rd side twice: the one that fits is not the only one shown, so the other is said to be out
    r = rows({n: float('%.7g' % f[n]) for n in t}, ('NEXTTAB', 'TOOLS', 'EXE'))
    two = [x for x in r if re.match(r'^[abc] ?= ?[\d.]+$', x)]
    check('the working from %s rejects the side that does not fit' % t, two and any('Rejected' in x for x in r), r)
print('passed %d of %d' % (passed, total))
