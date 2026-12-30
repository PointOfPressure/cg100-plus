#!/usr/bin/env python3
"""v210work: the Working of Casio's Rref(, Ref(, Det( and a matrix's inverse, as the screen shows it, for random matrices typed
from HOME. Each line's row operation is done here with exact fractions on the matrix of the line before and must give the matrix
beside it; the first is the one typed, the last the answer, and that is right by a second way (its own elimination).

    tests/v210matrixtest.py [-v] [seed]"""
import os, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for k in [k for k in os.environ if k.startswith('SIM_')]: del os.environ[k]
sys.path.insert(0, '.')
import critcalcfixtest as K
VERB = '-v' in sys.argv
seed = [a for a in sys.argv[1:] if a.isdigit()]
rnd = random.Random(int(seed[0]) if seed else 210)
good = total = 0
def check(name, ok, info=''):
    global good, total
    total += 1; good += bool(ok)
    if not ok or VERB: print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(info)))

def keys(m): return ''.join('{SHIFT 4}' if c == '[' else '{SHIFT 5}' if c == ']' else c for c in '[%s]' % ''.join('[%s]' % ','.join(map(str, r)) for r in m))
CAT = '1{SHIFT CATALOG}"%s";'
def line(op, m):
    if op == 'inv': return '1' + keys(m) + '^-1>;'
    return CAT % {'rref': 'rref', 'ref': 'ref', 'det': 'determinant'}[op] + keys(m) + ';'
def number(s):
    s = s.replace(' ', '')
    m = re.fullmatch(r'(-?)\((-?\d+)\)÷\((\d+)\)', s)
    if m: return (-1 if m[1] else 1) * F(int(m[2]), int(m[3]))
    s = s.strip('()')
    m = re.fullmatch(r'(-?)\(?(-?\d+)\)?÷\(?(\d+)\)?', s)
    return (-1 if m[1] else 1) * F(int(m[2]), int(m[3])) if m else F(s)
def matrix(s):
    if not re.fullmatch(r'\[(\[[^\[\]]*\])+\]', s): return None
    return [[number(c) for c in r.split(',')] for r in re.findall(r'\[([^\[\]]*)\]', s[1:-1])]
def rows(op, m):
    """the Working's pieces from its top to its end: one page after another, put together where they overlap"""
    n = 26
    rc, text, raw, _ = K.play(line(op, m) + K.WORK, n)
    out, last = [], []
    for r in raw:
        # (V210WORKING: each row whole; the title and the question before them are no steps)
        for l in re.findall(r'^WORK (.*)$', r, re.M):
            g = re.match(r'(The matrix|Swap R\d and R\d|Swap a and d.*?|Turn rows into columns|Each number.*?|Change the signs.*?|R\d ?÷ ?.*?|R\d[+-].*?): ?(\[\[.*)$', K.decode(l))
            if g and (g[1] + ':', g[2]) not in out: out.append((g[1].replace(' ÷ ', '÷').replace('÷', ' ÷ ') + ':', g[2]))
        p = [x.strip() for x in (K.decode(t) for t in re.findall(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', r, re.M)) if x.strip()]
        last += [x for x in p if x not in last]
        label = ''
        for x in p:                     # a line's label (in pieces round a fraction) and its matrix; one cut at the page's edge has no whole label there
            if not matrix(x): label = '' if x.startswith(('Working', 'OK:', 'Rref(', 'Ref(', 'Det(')) else label + x; continue
            g = re.search(r'(The matrix|Swap R\d and R\d|Swap a and d.*|Turn rows into columns|Each number.*|Change the signs.*|R\d ÷ .*|R\d[+-].*):$', label)
            if g and (g[0], x) not in out: out.append((g[0], x))
            label = ''
    return out, last

def rref(m):
    m = [list(map(F, r)) for r in m]; row = 0
    for c in range(len(m[0])):
        p = next((i for i in range(row, len(m)) if m[i][c]), None)
        if p is None: continue
        m[row], m[p] = m[p], m[row]
        m[row] = [x / m[row][c] for x in m[row]]
        for i in range(len(m)):
            if i != row: m[i] = [x - m[i][c] * y for x, y in zip(m[i], m[row])]
        row += 1
        if row == len(m): break
    return m
def det(m): return F(m[0][0]) if len(m) == 1 else sum((-1) ** j * m[0][j] * det([r[:j] + r[j + 1:] for r in m[1:]]) for j in range(len(m)))

def done(label, m):
    """the matrix after what the line says"""
    m = [list(r) for r in m]
    s = label.rstrip(': ')
    g = re.fullmatch(r'Swap R(\d) and R(\d)', s)
    if g: a, b = int(g[1]) - 1, int(g[2]) - 1; m[a], m[b] = m[b], m[a]; return m
    g = re.fullmatch(r'R(\d) ÷ (.*)', s)
    if g: i = int(g[1]) - 1; m[i] = [x / number(g[2]) for x in m[i]]; return m
    was = [list(r) for r in m]
    for part in s.split(','):
        g = re.fullmatch(r'\s*R(\d)([+-])(.*?)R(\d)', part)
        if not g: return None
        i, j, k = int(g[1]) - 1, int(g[4]) - 1, number(g[3]) if g[3] else F(1)
        if i == j: return None
        m[i] = [x + (k if g[2] == '+' else -k) * y for x, y in zip(was[i], was[j])]
    return m

def one(job):
    op, m = job
    return rows(op, m)
jobs = []
for op, sizes in (('rref', [(2, 3), (3, 4), (2, 2), (3, 3)]), ('ref', [(2, 3), (3, 4), (3, 3)]), ('det', [(2, 2), (3, 3)]), ('inv', [(2, 2), (3, 3)])):
    for size in sizes:
        n = 0
        while n < 8:
            m = [[rnd.randint(-6, 6) if rnd.random() > .15 else 0 for _ in range(size[1])] for _ in range(size[0])]
            if op in ('inv', 'det') and n and not det(m): continue
            if op == 'inv' and not det(m): continue
            jobs.append((op, m)); n += 1
with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 3)) as ex: got = list(ex.map(one, jobs))
for (op, m), r in zip(jobs, got):
    name = '%s %s' % (op, m)
    try:
        seq, r = [(l, matrix(x)) for l, x in r[0]], r[1]
        ok, why = seq[0][1] == m, 'the first matrix'
        if ok and op in ('rref', 'ref'):
            for (l0, a), (l1, b) in zip(seq, seq[1:]):
                if done(l1, a) != b: ok, why = False, (l1, a, b); break
            end = seq[-1][1]
            if ok and op == 'rref' and end != rref(m): ok, why = False, 'the end'
            if ok and op == 'ref' and (rref(end) != rref(m) or any(next((x for x in q if x), 1) != 1 for q in end)): ok, why = False, 'the end'
        if ok and op in ('det', 'inv'):
            s = ' '.join(r).replace(' ', '')
            ok, why = 'det=%s' % det(m) in s, 'det'
            p = next(x for x in r if x.replace(' ', '').startswith(('ad-bc=', '=')) ).split('=', 1)[1]
            i = next(i for i, x in enumerate(r) if x.replace(' ', '').startswith(('ad-bc=', '=')))
            while not r[i + 1].startswith('det'): i += 1; p += r[i]
            if ok and F(eval(re.sub(r'(\d|\))\(', r'\1*(', p.replace('×', '*').replace(' ', '')))) != det(m): ok, why = False, 'worked out: ' + p
            if ok and ('it has an inverse' in ' '.join(r)) != (op == 'det' and det(m) != 0): ok, why = False, 'its last line'
        if ok and op == 'inv':
            adj, n = seq[-1][1], len(m)
            if [[sum(m[i][k] * adj[k][j] for k in range(n)) for j in range(n)] for i in range(n)] != [[det(m) * (i == j) for j in range(n)] for i in range(n)]: ok, why = False, 'the adjugate'
    except Exception as e: ok, why = False, repr(e)
    check(name, ok, (why, r))
v = K.play(line('rref', [[1, 2], [3, 4]]), vanilla=True)
check('the + off: no Working', 'Working' not in v[1], v[1])
two = K.play('1' + keys([[1, 2], [3, 4]]) + '^-1>' + '+' + keys([[1, 0], [0, 1]]) + ';')
check('more than one thing asked: no Working', 'Working' not in two[1] and 'ERROR' not in two[1], two[1])
print('passed %d of %d' % (good, total))
sys.exit(good != total)
