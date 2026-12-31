#!/usr/bin/env python3
"""EDX-STATS: Edexcel's statistics (src/x_solve_stats.h, docs/reports/REPORT-edx-stats.md).
    tests/edxstatstest.py [-v]
Each case is keys from HOME, its answers and its method lines, against Pearson's mark scheme (9MA0/31 June 2022, 2023,
2024) or values worked out here by hand / SciPy with other numbers: never the calculator's own output.
Prints 'passed N of M'."""
import os, re, struct, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import searchlist as SL
from qnames import full
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = '../sim/build/sim'
V, UPDATE = '-v' in sys.argv, '--update' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return [LET[c] if c != ' ' else 'DOT' for c in w.upper()]
def tok(s):
    """a typed expression as keys: frac{a}{b}, ^{a} (templates), ln( tan(, digits"""
    out, i = [], 0
    def grp(i):
        d, j = 1, i + 1
        while d: d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        return s[i + 1:j - 1], j
    while i < len(s):
        if s.startswith('frac', i):
            a, i = grp(i + 4); b, i = grp(i)
            out += ['FRAC'] + tok(a) + ['DOWN'] + tok(b) + ['RIGHT']
        elif s.startswith('atan(', i): out += ['SHIFT', 'TAN']; i += 5
        elif s.startswith('ln(', i): out += ['SHIFT', 'EXP']; i += 3
        elif s.startswith('e^', i): a, i = grp(i + 2); out += ['EXP'] + tok(a) + ['RIGHT']
        elif s[i] == '^': a, i = grp(i + 1); out += ['POW'] + tok(a) + ['RIGHT']
        else:
            m = {'+': 'PLUS', '-': 'MINUS', '(': 'LPAR', ')': 'RPAR', '.': 'DOT', 'x': 'XTT', '²': 'SQUARE'}.get(s[i], s[i])
            out += {'=': ['SHIFT', 'LPAR'], 't': ['ALPHA', 'DIV'], 'y': ['ALPHA', 'MINUS'], 'k': ['ALPHA', 'LPAR'], 'p': ['ALPHA', '4'], 'q': ['ALPHA', '5'], 'r': ['ALPHA', '6'], '/': ['DIV'], '*': ['MUL']}.get(s[i], [m])
            i += 1
    return out

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\xe6\xc4': '∩', b'\xe6\xc3': '∪',
       b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\xe5\xd3': '₃', b'\xc2': 'x̄', b'\x90': 'x', b'\xe6\xb1': '≈', b'\xe5\xbe': '±', b'\xe5\xbf': '∓',
       b'\xe5\x51': 'Σ', b'\xe5\xde': 'ₙ', b'\x7f\x53': '∞', b'\xe6\x91': '→', b'\xe5\x94': '…', b'\xe6\xbb': '∫'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = [], 0
    while i < len(b):
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)

def run(ks, board=1, **env):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_SLOW', 'SIM_BOARD', 'SIM_ONBOARD'): e.pop(k, None)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_ALLROWS='1')      # (ALLROWS: its keys count the rows a choice makes idle too)
    if board is not None: e['SIM_BOARD'] = str(board)
    e.update(env)
    p = subprocess.run([SIM] + (ks.split() if isinstance(ks, str) else ks), capture_output=True, timeout=300, env=e)
    log = p.stderr.decode('latin-1')
    frames, cur, work = [], [], []
    for l in log.split('\n'):
        if l.startswith('KEY '): frames.append(cur); cur = []
        elif l.startswith('WORK '): work.append(decode(l[5:]))
        else:
            m = re.match(r'(TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', l)
            if m: cur.append((int(m[2]), int(m[3]), decode(m[4])))
    frames.append(cur)
    return {'rc': p.returncode, 'frame': p.stdout, 'frames': frames, 'last': frames[-1], 'texts': [t for x, y, t in frames[-1]], 'work': work}
def par(f, xs):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as ex: return list(ex.map(f, xs))
def joined(r): return ' | '.join(r['texts'])


N = None
PICK = ['HOME', 'CATALOG'] + word('question') + ['EXE']
def form(t, *f):
    """a type by its words, its fields: None empty, a number: that many DOWN in a choice, else typed"""
    ks = PICK + word(t) + ['EXE']
    # (V110MATHS3's rows, both boards': Two Events' neither (last here) and ratio, a second known x, the mean and variance given)
    if t == 'conditional': f = f[:7] + (f[11], N) + f[7:11]
    elif t in ('binomial distribution', 'normally distributed'): f = f[:9] + (N, N if t[0] == 'b' else 0, N) + f[9:]
    elif t == 'histogram': f += (N, N)
    own = {'conditional': 9, 'binomial distribution': 13, 'normally distributed': 13}.get(t, 99)      # Edexcel's extra rows: UP from Execute
    if len(f) > own: f, more = f[:own], f[own:]
    else: more = ()
    acc = {'two normals': len(f) - 1, 'expected profit': len(f) - 1, 'curve on a histogram': len(f) - 1, 'binomial distribution': 12, 'normally distributed': 12}.get(t, 99)
    for i, v in enumerate(f):               # (V200UX: EXE goes past the Accuracy row, OK opens its list)
        ks += ['EXE'] if v is None else (['OK'] + ['DOWN'] * v + ['OK', 'EXE'] if i == acc else ['EXE'] + ['DOWN'] * v + ['EXE']) if isinstance(v, int) else tok(v) + ['EXE']
    if any(v is not None for v in more):
        ks += ['UP'] * len(more)
        for v in more: ks += (tok(v) if v else []) + ['EXE']
    return ks + ['EXE']
def every(ks, board=1):
    """the answers (all of them: the Result tab scrolled) and the Working"""
    r = run(ks + ['DOWN'] * 24, board)
    a = ' | '.join(t for f in r['frames'][len(ks):] for x, y, t in f)
    return a, '\n'.join(run(ks + ['TOOLS', 'EXE'], board)['work'])

# (name, keys, the answers wanted, method lines wanted in the Working)
CASES = [
    #--- Venn Diagram
    ('Jun23 Q1 Venn: P(A), p, q, P(A|B\')', form('venn diagram', '0.13', '0.05', 'p', '0.25', N, '0.3', N, 'q', N, 3, 0, N, 0, N, 8),
     ['P(A)=0.38', 'p=0.2', 'q=0.07', "P(A|B')=0.325"], ['(0.6)×(p+0.3)=0.3', '(0.13)÷(0.4)']),
    ('Jun24 Q6bc Venn: p, greatest P(A|B\')', form('venn diagram', 'q', 'p', '0.08+0.25', '0.05', N, '0.27', N, 'r', N, 3, 0, N, 0, N, 8),
     ['p=0.13', 'q+r=0.22', "Max P(A|B')=0.4"], ['(p+0.32)×(0.6)=0.27', 'q=0.22, r=0']),
    ('Jun24 Q6d Venn: P(B|A\')=0.5 gives q, r', form('venn diagram', 'q', 'p', '0.33', '0.05', N, '0.27', N, 'r', N, 3, 9, '0.5', 0, N, 0),
     ['q=0.15', 'p=0.13', 'r=0.07'], ['(0.4)÷(r+0.73)=0.5']),
    # by hand: 12, 8, 5 and 15 of 40: 12/27 and 8/23
    ('Venn, people: P(A|B\')=12/27', form('venn diagram', '12', '8', N, '5', N, N, N, '15', '40', 0, 0, N, 0, N, 8), ["P(A|B')=(4)÷(9)=0.4444"], []),
    ('Venn, people: P(B|A\')=8/23', form('venn diagram', '12', '8', N, '5', N, N, N, '15', '40', 0, 0, N, 0, N, 9), ["P(B|A')=(8)÷(23)=0.3478"], []),
    # by hand: 0.3(p+0.1)=0.1, p=7/30, q=7/15
    ('Venn, independent: p=7/30', form('venn diagram', '0.2', 'p', N, '0.1', N, N, N, 'q', N, 1, 0, N, 0, N, 0), ['p=', '7', '30'], ['(0.3)×(p+0.1)=0.1']),
    # by hand: p+q=0.5, (p+0.3)(p+0.2)=p: p=0.2 or 0.3
    ('Venn, two answers', form('venn diagram', '0.3', '0.2', N, 'p', N, N, N, 'q', N, 1, 0, N, 0, N, 0), ['p=0.3, q=0.2', 'p=0.2, q=0.3'], []),
    # by hand: 0.1/(p+0.1), p from 0 to 0.6: 1 down to 1/7
    ('Venn, least P(B|A)=1/7', form('venn diagram', 'p', '0.3', N, '0.1', N, N, N, 'q', N, 0, 0, N, 0, N, 7), ['Max P(B|A)=1', 'Min P(B|A)=(1)÷(7)=0.1429'], []),
    #--- Two-Way Table
    ('Jun22 Q5cef table', form('two way table', '740', '380', '65', '275', '90', '40', '260', '80', '5', N, N, N, 0),
     ['All three: 481', 'H, A only: 123', 'H, Row 1 only: 247', 'Only H: 40', 'Row 1, A only: 259', 'Only A: 412', 'Only Row 1: 133', 'Outside: 130',
      '(263)÷(1825)=0.1441', '(728)÷(891)=0.8171'], ['740×0.65=481', '275×0.4+260×0.05=123']),
    # by hand: 15, 10, 2, 8 with H of 100
    ('table, 2 rows', form('two way table', '30', '20', '50', '10', '40', '20', N, N, N, N, N, N, 0),
     ['All three: 15', 'H, A only: 2', 'H, Row 1 only: 10', 'Only H: 8', 'Outside: 32', 'P(H)=(35)÷(100)', '(25)÷(35)=0.7143'], []),
    ('table, no percentages', form('two way table', '12', '18', N, '20', '10', N, N, N, N, N, N, N, 0), ['P(Row 1|A)=(12)÷(32)=0.375', 'P(A|Row 1)=(12)÷(30)=0.4'], []),
    #--- Two Normals, Both (the others: SciPy)
    ('Jun24 Q5bc both', form('two normals', '1.4', '0.15', '1.6', N, '330', '26', N, '300', 1), ['P(both)=0.0113'], ['P(both)=0.09121×0.1243', 'Assume the two are independent']),
    ('both, 25 and 90', form('two normals', '20', '3', '25', N, '100', '8', N, '90', 1), ['P(X>25)=0.04779', 'P(Y<90)=0.1056', 'P(both)=0.005049'], []),
    ('both, 4.5 and 70', form('two normals', '5', '0.4', N, '4.5', '60', '5', '70', N, 1), ['P(X<4.5)=0.1056', 'P(Y>70)=0.02275', 'P(both)=0.002404'], []),
    #--- Expected Profit
    ('Jun22 Q2c profit: 122.3 pounds', form('expected profit', '8', '0.05', '7.94', '8.09', N, N, '5', '50', '50', N, N, '10', '20', '500', 1),
     ['P(X<7.94)=0.1151', 'P(X>8.09)=0.03593', 'For 500=12230'], ['-15×0.1151+30×0.849+20×0.03593', '=12231']),
    ('profit, SciPy: 45.2658 each', form('expected profit', '50', '2', '46', '53', N, N, '0', '120', '90', N, N, N, '70', '1000', 1), ['Each=45.27', 'For 1000=45270'], ['=45265.8']),
    ('profit from probabilities: 1.7 each', form('expected profit', N, N, N, N, '0.1', N, '2', '5', N, N, N, N, '3', '200', 1), ['Each=1.7', 'For 200=340'], []),
    #--- Same P(S and X=x)
    ('Jun23 Q5 same product', form('spinner', '20', '50', '80', '100', N, N, 'k/x', '100', '0.3'),
     ['c=(8)÷(5)b', 'a=P(X=20)=0.08', 'b=P(X=50)=0.2', 'c=P(X=80)=0.32', 'd=P(X=100)=0.4', 'gives k=30', 'not suitable'], ['=1.5>1, not possible']),
    ('same product, k/x at 1, 2, 3', form('spinner', '1', '2', '3', N, N, N, 'k/x', '3', '0.4'), ['a=P(X=1)=(1)÷(6)', 'b=P(X=2)=(1)÷(3)', 'c=P(X=3)=0.5', 'gives k=1.2', '=1.2>1, not possible'], []),
    ('same product, k/x squared at 1, 2', form('spinner', '1', '2', N, N, N, N, 'k/x²', '2', '0.2'), ['a=P(X=1)=0.2', 'b=P(X=2)=0.8', 'gives k=0.8'], []),
    #--- Histogram
    ('Jun23 Q6a histogram', form('histogram', '10', '4.2', '12', '4', '16', '3.5', '20', '1', '30', N, N, N, N, '90', 0, '10', '30'), ['How many: 48.4', '(48.4)÷(90)=0.5378'], ['2×4.2+4×4+4×3.5+10×1=48.4']),
    ('histogram, part bars', form('histogram', '0', '2', '5', '3', '10', '1', '20', N, N, N, N, N, N, N, 0, '3', '12'), ['How many: 21', '(21)÷(35)=0.6'], ['5×3=15']),
    ('histogram, squares: 10 and 30 of 40 are 20 and 60 of 80', form('histogram', '0', '1', '10', '3', '20', N, N, N, N, N, N, N, N, '80', 1, '10', '20'), ['How many: 60', '0.75'], []),
    #--- Curve on a Histogram (the others: SciPy's quad)
    ('Jun23 Q6def curve', form('curve on a histogram', 'kxe^{-x}', '0', '4', '90', '10', '10', '30', 1), ['k=99.07', '=0.5907', 'Nothing over 40'], ['Integral of y from 0 to 4=90', 'Integral of y from 1 to 3=53.16']),
    ('curve kx^2 e^-x', form('curve on a histogram', 'kx²e^{-x}', '0', '5', '200', N, '1', '2', 1), ['k=114.2', 'How many=55.52'], ['=0.2776']),
    ('curve kx(6-x): k=5/3', form('curve on a histogram', 'kx(6-x)', '0', '6', '60', N, '2', '4', 1), ['k=1.66667', 'How many=28.889'], ['=0.4815']),
    #--- Binomial Test with no x: the critical region
    ('Jun22 Q4 critical region', form('binomial hypothesis', '50', '0.1', 2, '5', N), ['H1: p≠0.1', 'P(X≤0)=0.005154', 'P(X≥10)=0.02454', 'X=0 or X≥10', 'Level=0.02969'], ['P(X≤1)=0.03379, too big', 'P(X≥9)=0.05787, too big']),
    ('region, upper', form('binomial hypothesis', '30', '0.25', 1, '5', N), ['CR: X≥13', 'P(X≥13)=0.02159'], ['P(X≥12)=0.05066, too big']),
    ('region, lower', form('binomial hypothesis', '40', '0.3', 0, '5', N), ['CR: X≤6', 'P(X≤6)=0.02376'], ['P(X≤7)=0.05528, too big']),
    #--- an aim
    ('Jun22 Q2d aim 95%', form('binomial distribution', '200', '0.015', N, N, '6', N, N, N, N, 1, '95'), ['P(X<6)=0.9176', 'unlikely to meet it', '0.9176<0.95: unlikely to meet the aim'], []),
    ('aim, met', form('binomial distribution', '40', '0.1', N, '3', N, N, N, N, N, 1, '40'), ['P(X≤3)=0.4231', '0.4231>0.4', 'likely'], []),
    ('aim, Normal', form('normally distributed', '3', '0.05', '3.1', N, 0, N, N, 0, N, 1, '5'), ['=0.02275', '<0.05: unlikely'], []),
    #--- Two Events
    ('Jun23 Q1c from P(A), P(B), overlap', form('conditional', '0.38', '0.6', '0.25', N, N, N, 0, N, N, N, N, N), ["P(A|B')=", '(13)÷(40)', "P(B|A')=", '(35)÷(62)'], []),
    # by hand: P(A)=0.6, P(A|B')=0.5, P(B|A')=0.25: regions 0.3, 0.3, 0.1, 0.3
    ('events from given nots', form('conditional', '0.6', N, N, N, N, N, 0, '0.5', '0.25', N, N, N), ['Solved: P(A)=0.6, P(B)=0.4, P(A∩B)=0.3'], []),
    ('events from regions', form('conditional', N, N, '0.2', N, N, N, 0, N, N, '0.3', '0.1', N), ['Solved: P(A)=0.5, P(B)=0.3, P(A∩B)=0.2', "P(A|B')=", '(3)÷(7)'], []),
    ('events, independent and a union', form('conditional', '0.6', N, N, '0.8', N, N, 1, N, N, N, N, N), ['P(B)=0.5, P(A∩B)=0.3'], []),
    ('events, greatest and least', form('conditional', '0.6', '0.7', N, N, N, N, 0, N, N, N, N, N), ['Max P(A∩B)=0.6', 'Min P(A∩B)=0.3', 'Max P(A∪B)=1', 'Min P(A∪B)=0.7'], []),
    ('events, greatest and least, small', form('conditional', '0.2', '0.35', N, N, N, N, 0, N, N, N, N, N), ['Max P(A∩B)=0.2', 'Min P(A∩B)=0', 'Max P(A∪B)=0.55', 'Min P(A∪B)=0.35'], []),
    ('Jun22 Q6a correlation in words', form('correlation', '-0.9', '10', 0, '5', N), ['as ___ increases, ___ decreases'], []),
]
for (n, k, ans, wk), (a, w) in zip(CASES, par(lambda c: every(c[1]), CASES)):
    check(n, all(s in a or s in w for s in ans) and all(s in w for s in wk), ([s for s in ans if s not in a and s not in w], [s for s in wk if s not in w], a[:260], w[:400]))

#--- what cannot be done says so: a letter never becomes a number, probabilities that don't fit are refused
BAD = [
    ('Normal, mean a letter', form('normally distributed', 'k', '2', '3', N, 0, N, N, 0, N, 0, N), 'not a letter'),
    ('Binomial, p a letter', form('binomial distribution', '20', 'p', '3', N, N, N, N, N, N, 0, N), 'not a letter'),
    ('Binomial Test, n a letter', form('binomial hypothesis', 'k', '0.1', 2, '5', N), 'not a letter'),
    ('Two Normals, a letter', form('two normals', 'k', '0.15', '1.6', N, '330', '26', N, '300', 1), 'letter'),
    ('profit, a letter price', form('expected profit', '8', '0.05', '7.94', N, N, N, 'k', '50', N, N, N, N, '20', '500', 1), 'letter'),
    ('table, a letter', form('two way table', 'k', '18', N, '20', '10', N, N, N, N, N, N, N, 0), 'letter'),
    ('histogram, a letter', form('histogram', '0', 'k', '5', N, N, N, N, N, N, N, N, N, N, N, 0, N, N), 'letter'),
    ('Two Events, a letter', form('conditional', '0.6', 'p', N, N, N, N, 1, N, N, N, N, N), 'not a letter'),
    ('Two Events, independent, one value', form('conditional', '0.6', N, N, N, N, N, 1, N, N, N, N, N), 'needed'),
    ('Two Events, impossible', form('conditional', '0.6', '0.7', '0.1', N, N, N, 0, N, N, N, N, N), 'fit together'),
    ('Venn, over 1', form('venn diagram', '0.6', '0.5', N, '0.1', N, N, N, 'q', N, 0, 0, N, 0, N, 0), 'ERROR'),
    ('profit, Below above Above', form('expected profit', '8', '0.05', '8.09', '7.94', N, N, '5', '50', '50', N, N, N, '20', '500', 1), 'ERROR'),
]
for (n, k, why), r in zip(BAD, par(lambda c: run(c[1], 1), BAD)):
    check('refused: ' + n, why in ' '.join(r['texts']), joined(r))

#--- a letter with a value stored: used, and said so (letters.h; every number field: lettertest)
for n, k, v, ans in (
    ('Normal, SD k', form('normally distributed', '3', 'k', '3.1', N, 0, N, N, 0, N, 0, N), 'K=0.05', '0.0227'),
    ('Two Events, P(A)=k', form('conditional', 'k', '0.6', '0.25', N, N, N, 0, N, N, N, N, N), 'K=0.38', '(13)÷(40)'),
    ('Two Normals, mean k', form('two normals', 'k', '0.15', '1.6', N, '330', '26', N, '300', 1), 'K=1.4', '0.0113')):
    r = run(k + ['DOWN'] * 24, 1, SIM_VARS=v)
    t = ' | '.join(x for f in r['frames'][len(k):] for _, _, x in f)
    check('stored letter: ' + n, ans in t and v + ' (stored)' in t, t[:300])

#--- the bracket's comma and hint (Edexcel), pages, AQA
P = ['HOME', 'CATALOG'] + word('binomial probability') + ['EXE']
C = ['HOME', 'CATALOG'] + word('binomial cumulative') + ['EXE']
c = lambda *v: sum([tok(x) + ['COMMA'] for x in v], [])[:-1]
for b in (1,):                # (AQA: as it was, ux6test and nov4fix2test)
    check('BinomialPD(3,15,0.48) typed with its commas = 0.01967 (board %d)' % b, '0.0196686' in ''.join(run(P + c('3', '15', '0.48') + ['EXE'], b)['texts']))
    r = run(C + c('3', '8', '20', '0.4'), b)
    check('BinomialCD lower, upper: no "Too many" (board %d)' % b, 'One more is right' in ' '.join(r['texts']), joined(r))
    r = run(C + c('3', '8', '20', '0.4', '1'), b)
    check('BinomialCD, five values: Too many (board %d)' % b, 'Too many values' in ' '.join(r['texts']), joined(r))
    check('P(3<=X<=8) = 0.5920 (board %d)' % b, '0.5919872' in ''.join(run(C + c('3', '8', '20', '0.4') + ['EXE'], b)['texts']))
def pages(keys, b): return ' '.join(' '.join(t for f in run(keys, b, SIM_APP='db')['frames'] for x, y, t in f).split())         # (V210SHEETS: drawn word by word)
# (Database > Formulae is the fourth row: the sciences are below it)
DS = 'DOWN DOWN DOWN EXE UP EXE EXE' + ' DOWN' * 100
t = pages(DS, 1)
for s in ('Perth: southern', 'Leuchars, Leeming', '184 days', 'less than 0.05 mm', 'its warmest', 'many 0s', 'oktas', '1 kn = 1.15 mph'): check('Large Data Set: ' + s, s in t)
t = pages('DOWN DOWN DOWN EXE UP EXE DOWN EXE' + ' DOWN' * 80, 1)
for s in ('Negative: as ___ increases,', 'follow a curve', 'highest or lowest', 'unlikely to meet'): check('Statistics in Words: ' + s, s in t)
t = pages('DOWN DOWN DOWN EXE', 0)
check('AQA: no Statistics Help', 'Statistics Help' not in t and 'Exact Values' in t)
t = ' '.join(x for f in run(PICK + ['PGDOWN'] * 10, 0)['frames'] for _, _, x in f)
check('AQA: none of the new types', not any(s in t for s in ('Two-Way Table, Venn', 'Two Normals', 'Expected Profit', 'Same P(S', 'Curve on a Histogram')), t[-300:])
t = ' '.join(x for f in run(PICK + word('conditional') + ['EXE'] + ['DOWN'] * 8, 0)['frames'] for _, _, x in f)
check('AQA: Two Events as it was', 'Independent:' in t and 'given not' not in t and 'Only A' not in t)
#--- the searches (V110MATHS3's types have the same words): Edexcel's own first, AQA's cars never with this board
def first(q, b, home=False):
    r = run((['HOME', 'CATALOG'] if home else PICK) + word(q), b)
    return [t if b and t == 'Venn Diagram' else full(t) for y, t in sorted((y, t) for x, y, t in r['last'] if x in SL.XS and y >= SL.Y0)]
for q, w in (('venn', 'Venn Diagram'), ('venn diagram', 'Venn Diagram'), ('two way table', 'Two-Way Table, Venn'), ('diagram', 'Venn Diagram'), ('sine model', 'Sine or Cosine Model'), ('rod peg', 'Ladder')):
    for h in (False, True):
        t = first(q, 1, h)
        check('Edexcel finds its own: %s%s' % (q, ', HOME' if h else ''), t and t[0].startswith(w) and not t[0].startswith('Venn Diagram:'), t)
check('AQA finds its own: venn', first('venn', 0)[0] == 'Venn Diagram: Three Sets')
check('Large data set: the cars with AQA only', 'Cars' in first('large data set', 0)[0] and not any('Cars' in t for q in ('large data set', 'emissions', 'cars') for h in (False, True) for t in first(q, 1, h)))
t = ' '.join(x for f in run(PICK + ['PGDOWN'] * 42, 1)['frames'] for _, _, x in f)
check('... and in its list', 'Two-Way Table, Venn' in t and 'Cars' not in t)
#--- the estimate uses every one of the terms shown when the series has no constant: by hand 0.2/3-0.04/9+0.002/9
a, w = every(PICK + word('binomial expansion') + ['EXE', 'FRAC'] + tok('6x') + ['DOWN'] + tok('(3+x)²') + ['EXE', '3', 'EXE'] + tok('0.1') + ['EXE'] * 5)
check('6x/(3+x)^2, 3 terms at 0.1 = 0.0624444', '0.06244444' in a, a[:300])
t = ' '.join(x for f in run(PICK + word('binomial distribution') + ['EXE'] + ['UP'] * 4, 0)['frames'] for _, _, x in f)
check('AQA: Binomial Distribution as it was', 'Aim' not in t)
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
