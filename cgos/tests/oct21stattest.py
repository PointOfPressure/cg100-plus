#!/usr/bin/env python3
"""Edexcel statistics, question types of 9MA0/31 October 2021 (docs/reports/REPORT-edx-fix4.md): the independence of named
events, a conditional Normal or binomial, coded and grouped data, a probability table with several letters. Every form is
opened from HOME by the question's words; each type has the paper's numbers and others by hand or SciPy."""
import os, re, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from said import Said
import searchlist as _SL
os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('edxstatstest.py', encoding='utf-8').read().split('# (name, keys, the answers wanted')[0])      # its keys, simulator and checks
def typed(s):
    """tok, with commas, every letter and log{base}{of}"""
    out = []
    for q in re.split(r'(log\{\d+\}\{[^}]*\}|frac\{[^}]*\}\{[^}]*\}|,|[a-w])', s):
        m = re.fullmatch(r'log\{(\d+)\}\{([^}]*)\}', q)
        if m: out += ['SHIFT', 'POW'] + list(m[1]) + ['RIGHT'] + typed(m[2]) + ['RIGHT']
        elif q.startswith('frac'): a, b = re.findall(r'\{([^}]*)\}', q); out += ['FRAC'] + typed(a) + ['DOWN'] + typed(b) + ['RIGHT']
        elif q == ',': out.append('COMMA')
        elif re.fullmatch('[a-w]', q): out += ['ALPHA', LET[q.upper()]]
        elif q: out += tok(q)
    return out
def rows(words, board=1):
    r = run(['HOME', 'CATALOG'] + word(words), board)
    return [t for y, t in sorted((y, t) for x, y, t in r['last'] if x in _SL.XS and y >= _SL.Y0)]
def ask(words, name, own, vals, more=(), board=1):
    """HOME, the words, the row called name, its fields (None: left, a number: that many DOWN in a choice); more: the rows after its own"""
    at = [i for i, t in enumerate(rows(words, board)) if t.startswith(name)]
    ks = ['HOME', 'CATALOG'] + word(words) + ['DOWN'] * (at[0] if at else 0) + ['EXE']
    vals = list(vals) + [N] * (own - len(vals)) + list(more)
    for v in vals: ks += ['DOWN'] if v is None else ['OK'] + ['DOWN'] * v + ['OK', 'DOWN'] if isinstance(v, int) else typed(v) + ['EXE']
    return ks + ['EXE']
NORM, BIN, DATA, DX = ('normal given that', 'Normal Distribution', 13), ('binomial distribution', 'Binomial Distribution', 13), ('coding', 'Mean, SD, Outliers', 14), ('discrete random variable', 'Further: Discrete X', 9)
VENN = ('venn diagram', 'Venn Diagram', 15)
L36 = 'log{36}{a},log{36}{b},log{36}{c}'
LIST = 'summarised'
R = ['0.08', '0.09', '0.36', '0.05', '0.12', '0.1', '0', '0.2']                  # only A, B, C, AB, AC, BC, all, none
CASES = [
    #--- independent? The events the question names
    ('Oct21 Q4d: C and not B with A', ask(*VENN, R, (15, 1)), ["C∩B' and A: independent"], ["P(C∩B')×P(A)=0.48×0.25=0.12", 'equal, so independent']),
    ('Venn: B and not A with C, not', ask(*VENN, R, (12, 3)), ["B∩A' and C: not independent"], ['=0.19×0.58=0.1102']),
    # by hand: not A 0.5, B or C 0.1+0.2+0.1+0.1+0.1+0+0=0.6, both 0.3
    ('Venn: not A with B or C', ask(*VENN, ['0.2', '0.1', '0.2', '0.1', '0.2', '0', '0', '0.2'], (4, 18)), ["A' and B∪C: independent"], ['P(B∪C)=', '=0.5×0.6=0.3']),
    ('Venn, no events named: says which', ask(*VENN, R, (N, N)), ['A,B not independent', 'A part? Test event 1'], []),
    #--- Normal and binomial, given that (SciPy)
    ('Oct21 Q5c: P(X>160 | 150<X<175)', ask(*NORM, ['166.5', '6.1', '160'], ('150', '175', N)), ['P(A|B)=0.847', 'P(B)=0.915', 'P(A and B)=0.775'], ['=0.7749÷0.9148=0.8471', 'P(A|B)=P(A and B)÷P(B)']),
    ('P(X>58 | X>52), N(50,6²)', ask(*NORM, ['50', '6', '58'], ('52', N, N)), ['P(A|B)=0.247'], ['=0.09121÷0.3694']),
    ('P(X<20 | X<30), N(25,4²)', ask(*NORM, ['25', '4', N, '20'], (N, '30', N)), ['P(A|B)=0.118'], []),
    ('given, nothing in common: 0', ask(*NORM, ['25', '4', N, '20'], ('30', N, N)), ['P(A|B)=0'], ['A and B: impossible, 0']),
    ('10% of those over 48 are over x', ask(*NORM, ['50', '4', N, N, 1, '0.1'], ('48', N, N)), ['x=55.9'], ['P(X>48)=0.69146', '=0.1×0.69146=0.069146']),
    ('a quarter of 48 to 55 are under x', ask(*NORM, ['50', '4', N, N, 0, '0.25'], ('48', '55', N)), ['x=49.5'], ['=0.30854+0.25×0.58581=0.45499']),
    ('B(20,0.3): P(X≥6 | X≥3)', ask(*BIN, ['20', '0.3', N, N, N, '6'], ('3', N, '60')), ['P(A|B)=0.605', 'P(B)=0.965', '0.6051>0.6'], ['=0.5836÷0.9645=0.6051']),
    ('B(20,0.3): P(4≤X≤8 | X≥6)', ask(*BIN, ['20', '0.3', N, N, N, N, N, '4', '8'], ('6', N, N)), ['P(A|B)=0.806'], ['A and B: 6≤X≤8']),
    ('B(12,0.4): P(X=5 | X≤6)', ask(*BIN, ['12', '0.4', '5'], (N, '6', N)), ['P(A|B)=0.270'], []),
    #--- coded data
    ('Oct21 Q3bc: y=x-1010', ask(*DATA, [N, N, '30', '214', '5912'], (N, N, 'y=x-1010', N)), ['Mean(y)=7.13333', 'Mean(x)=1017.13', 'SD(x)=12.09', 'SD(y)=12.09'], ["doesn't change the spread"]),
    ('coded y=(x-100)/5', ask(*DATA, [N, N, N, N, N, N, '14.2', '3.5'], (N, N, 'y=frac{x-100}{5}', N)), ['Mean(x)=171', 'SD(x)=17.5', 'Var(x)=306.25'], ['x = 5y+100', '5×3.5']),
    ('y=2x+3 from x', ask(*DATA, [N, N, N, N, N, N, '14.2', '3.5'], (N, N, 'y=2x+3', 1)), ['Mean(y)=31.4', 'SD(y)=7'], []),
    ('coded y=10-x/2: the spread stays above 0', ask(*DATA, [N, N, N, N, N, N, '4', '1.5'], (N, N, 'y=10-x/2', N)), ['Mean(x)=12', 'SD(x)=3'], []),
    #--- grouped data
    # by hand: 4, 10, 16, 5 in 0-10-20-30-50: 770/35, 20+3.5/16*10, 10+4.75, 20+12.25/16*10, 30+1.5/5*20
    ('grouped: mean, median, 90th percentile', ask('interpolation', 'Mean, SD, Outliers', 14, [N, '4,10,16,5'], ('0,10,20,30,50', '90', N, N)), ['Mean=22', 'SD=9.87', 'Median=22.18', '14.75', '27.65', 'Percentile 90=36'], ['Midpoints: 5, 15, 25, 40', '(17.5-14)÷16×10']),
    # by hand: 6, 14, 20 in 1.5-4.5-7.5-12.5: median at 20 of 40, 7.5; Q1 at 10: 4.5+4/14*3; Q3 at 30: 7.5+10/20*5
    ('grouped, gaps closed', ask('grouped', 'Mean, SD, Outliers', 14, [N, '6,14,20'], ('1.5,4.5,7.5,12.5', N, N, N)), ['Median=7.5', '5.3571', '=10'], []),
    ('grouped and coded, y=(x-20)/10', ask('percentile', 'Mean, SD, Outliers', 14, [N, '4,10,16,5'], ('0,10,20,30,50', N, 'y=frac{x-20}{10}', N)), ['Mean(y)=22', 'Mean(x)=240', 'Median(x)=241.87'], []),
    #--- the other types of the specification's list: a histogram's bars on paper, a critical region for the mean
    # by hand: 5 wide 2 cm, density 3.6 is 6 cm: 10 wide 4 cm, 1.2 is 2 cm; 2.5 wide 1 cm, 4 is 20/3 cm
    ('histogram from a table, in cm', ask('histogram', 'Histogram', 19, ['10', '18', '15', '12', '25', '10', '27.5', N, N, N, N, N, N, N, 2, N, N, '2', '6']), ['10 to 15: fd=3.6', 'Bar 2 width=4 cm', 'Bar 2 height=2 cm', 'Bar 3 width=1 cm', 'Bar 3 height=6.667 cm'], ['frequency density 12÷10=1.2']),
    ('histogram from densities, in cm', ask('histogram', 'Histogram', 19, ['0', '4', '5', '2', '15'] + [N] * 12 + ['2.5', '8']), ['Bar 2 width=5 cm', 'Bar 2 height=4 cm'], []),
    # SciPy: 50+1.6449*4/4; 100-1.96*15/6, 100+1.96*15/6
    ('Normal test, the critical region', ask('normal hypothesis', 'Normal Hypothesis', 7, ['50', '4', 1, '5', '16']), ['CR: x̄≥51.645'], ['The tail has the level, 0.05', '50+1.6449×4÷√16']),
    ('Normal test, two tails', ask('normal hypothesis', 'Normal Hypothesis', 7, ['100', '15', 2, '5', '36']), ['CR: x̄≤95.1 or x̄≥104.9'], ['0.025 in each tail']),
    #--- a probability table with letters
    ('Oct21 Q6a: logs to base 36', ask(*DX, ['a,b,c', L36], (2, N)), ['abc=36', 'a>1, b>1, c>1', 'a=2, b=3, c=6', '0.3814'], ['log(abc) = 1, base 36', '36 = 2×2×3×3']),
    ('... the letters not said to be whole', ask(*DX, ['a,b,c', L36], (N, N)), ['abc=36', 'Set Letters are'], []),
    ('logs to base 12: two ways', ask(*DX, ['1,2', 'log{12}{a},log{12}{b}'], (2, N)), ['ab=12', 'a=2, b=6', 'or a=3, b=4'], []),
    ('logs to base 30', ask(*DX, ['1,2,3', 'log{30}{a},log{30}{b},log{30}{c}'], (2, N)), ['a=2, b=3, c=5'], []),
    ('k(x+1): the total of two', ask(*DX, ['1,2,3', 'k(x+1)'], (N, '4')), ['P(total 4)=0.30864'], []),
    ('two letters and E(X)', ask(*DX, ['1,2,3', '0.2,a,b', '2.3'], (N, N)), ['a=(3)÷(10)', 'b=(1)÷(2)'], []),
]
for (n, k, ans, wk), (a, w) in zip(CASES, par(lambda c: every(c[1]), CASES)):
    a = a.replace('| ', '')
    for s in ans: check('%s: %s' % (n, s), s in Said(a), a[:420])
    for s in wk: check('%s, Working: %s' % (n, s), s in w, w[:600])
BAD = [
    ('given 0 probability', ask(*NORM, ['25', '4', N, '20'], ('900', N, N)), 'never happens'),
    ('given, nothing asked', ask(*NORM, ['25', '4'], ('30', N, N)), 'Still needed: from'),
    ('given upside down', ask(*NORM, ['25', '4', N, '20'], ('30', '20', N)), 'below To'),
    ('binomial given, not whole', ask(*BIN, ['20', '0.3', '5'], ('2.5', N, N)), 'Whole numbers'),
    ('only one event named', ask(*VENN, R, (15, 0)), 'event'),
    ('coding with a curve', ask(*DATA, [N, N, N, N, N, N, '14', '3'], (N, N, 'y=x²', N)), 'straight-line'),
    ('coding with a letter for a number', ask(*DATA, [N, N, N, N, N, N, '14', '3'], (N, N, 'y=x-a', N)), 'one letter'),
    ('a class with no frequency', ask(*DATA, [N, '4,10'], ('0,10,20,30', N, N, N)), 'one fewer'),
    ('three letters, two equations', ask(*DX, ['1,2,3', 'a,b,c', '2.3'], (N, N)), 'not enough'),
    ('no whole numbers', ask(*DX, ['1,2', 'log{7}{a},log{7}{b}'], (2, N)), 'No whole numbers'),
]
for (n, k, why), r in zip(BAD, par(lambda c: run(c[1], 1), BAD)): check('refused: ' + n, why in ' '.join(r['texts']).replace('  ', ' '), joined(r))
#--- the words lead there, first or second
for q, w in (('coding', 'Mean, SD, Outliers'), ('interpolation', 'Mean, SD, Outliers'), ('grouped', 'Mean, SD, Outliers'), ('conditional normal', 'Normal Distribution')):
    t = rows(q)
    check('HOME, "%s"' % q, any(x.startswith(w) for x in t[:2]), t)
#--- the Large Data Set page: wind (Oct21 Q3d)
t = ' '.join(' '.join(x for f in run('DOWN DOWN DOWN EXE UP EXE EXE'.split() + ['DOWN'] * 60, 1, SIM_APP='db')['frames'] for _, _, x in f).split())     # (drawn word by word)
for s in ('where it blows from', 'Round high pressure it goes', 'Dorset, south coast'): check('Large Data Set: ' + s, s in t, t[-300:])
#--- AQA: only the named events are new
t = ' '.join(x for f in run(ask('venn diagram', 'Venn Diagram', 11, ['s,e,g', 1, '0.36', '0.09', '0.08', '0.1', '0.12', '0.05', '0', '0.2'], (10, 3), 0) + ['DOWN'] * 20, 0)['frames'] for _, _, x in f)
check('AQA Venn: S and not E with G', "S∩E' and G: independent" in t, t[-300:])
for q, w in (('normal distribution', 'Given X'), ('binomial distribution', 'Given X'), ('outliers', 'Coding')):
    t = ' '.join(x for f in run(['HOME', 'CATALOG'] + word(q) + ['EXE'] + ['DOWN'] * 20, 0)['frames'] for _, _, x in f)
    check('AQA %s: as it was' % q, w not in t)
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
