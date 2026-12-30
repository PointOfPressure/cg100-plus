#!/usr/bin/env python3
"""Edexcel and AQA statistics and mechanics: empty boxes, impossible values and values that clash (the hunt of about 4,000
cases, docs/reports/REPORT-edx-fix4.md). Each says what is wrong, or asks; none shows a number that can't be. By hand."""
import os, sys
from said import Said
os.environ['SIM_ROWS'] = '1'     # the rows in the engine's order, each answer in full (cgos/src/formview.c)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('oct21stattest.py', encoding='utf-8').read().split('NORM, BIN, DATA')[0])      # its keys, rows and ask
MOM = ('beam moments', 'Moments', 13)
two = lambda v, b: ask('conditional probability', 'Two Events', 9, v, (N,) * 4 * b, b)
dx = lambda v, b: ask('discrete random variable', 'Further: Discrete X', 9, v, (N,) * 2 * b, b)
nt = lambda v, b: ask('normal hypothesis', 'Normal Hypothesis', 7, v, (), b)
mom = lambda v, b: ask(*MOM, v, (), b)
pul = lambda v, b: ask('pulley', 'Connected Particles', 14, v, (N,) * 2 * b, b)
sd = lambda v, b: ask('outliers', 'Mean, SD, Outliers', 14, v, (N,) * 4 * b, b)
br = lambda c: ask('binomial hypothesis', 'Binomial Hypothesis', 5, ['20', '0.3', 2, '5', N], (c,), 1)
st = lambda v, b: ask('two strings', 'Hanging', 9, [N] + v, (), b)
def keys(t): return ['HOME', 'CATALOG'] + [k for x in t.split() for k in [x.split('*')[0]] * int((x + '*1').split('*')[1])]
S, E, AE = (0,), (1,), (1, 0)
# (name, boards, keys of a board, what answers and Working hold, what they don't)
CASES = [
    #--- moments
    ('one support can\'t hold it', AE, lambda b: mom([N, '6', '20', '2', N, '30', '0'], b), ["can't rest on one support"], ['882']),
    ('one support, weights', AE, lambda b: mom([1, '6', '200', '1', N, '300', '5'], b), ["can't rest on one support"], ['tips']),
    ('both supports: 588 N, -98 N', AE, lambda b: mom([N, '6', '20', '2', '0', '30', '0'], b), ['R₁=588 N'], []),
    ('the balance point', AE, lambda b: mom([N, '6', '20', '2', N, '30'], b), ['Load 1 at=1.33', 'R₁=490 N'], []),
    ('reactions that don\'t add up', AE, lambda b: mom([N, '6', '20', '1', '1', N, N, N, N, '150'], b), ["don't balance"], []),
    ('a length below 0', AE, lambda b: mom([N, '-6', '20', '1', '1'], b), ['0 or more'], []),
    ('g=10', AE, lambda b: mom([N, '6', '20', '1', '1', N, N, N, N, N, N, 3], b), ['R₁=100 N'], ['9.8']),
    #--- pulleys
    ('m2 from a', AE, lambda b: pul([N, '6', N, '1.96'], b), ['m₂=4 kg', 'T=47.0'], ['One hanging']),
    ('m2 from T', AE, lambda b: pul([N, '6', N, N, '47.04'], b), ['m₂=4 kg', 'a=1.96'], ['One hanging']),
    ('m2 empty, nothing to find it', AE, lambda b: pul([N, '6'], b), ['needed: other mass'], []),
    ('m2 0: one hangs', AE, lambda b: pul([N, '6', '0', '1.96'], b), ['One hanging object', 'T=70.6|T=70.56'], []),
    ('m1 the lighter rises', AE, lambda b: pul([N, '3', '5'], b), ['Falling, m₂: 5×9.8-T=5a', 'Rising, m₁: T-3×9.8=3a', 'a=2.45', 'm₂ falls, m₁ rises'], ['a=-']),
    ('mu below 0', AE, lambda b: pul([1, '3', '5', N, N, '-0.2'], b), ['0 or more'], []),
    ('a mass below 0', AE, lambda b: pul([1, '-3', '5'], b), ['0 or more'], []),
    ('slope 95 degrees', AE, lambda b: pul([3, '5', '2', N, N, '0.1', N, N, N, 0, N, '95'], b), ['0 to 90'], []),
    # by hand: (5x10-3x10)/8=2.5, T=3(12.5)
    ('g=10', AE, lambda b: pul([N, '5', '3', N, N, N, N, N, N, 3], b), ['a=2.5', 'T=37.5'], ['9.8']),
    # by hand: (5x9.8 sin 30-0.1x5x9.8 cos 30-2x9.8)/7
    ('it slides down the slope', AE, lambda b: pul([3, '5', '2', N, N, '0.1', N, N, N, 0, N, '30'], b), ['a=0.0938|a =(14-7√(3))÷(20)', 'T=19.8|T =(210-7√(3))÷(10)', 'goes down: friction acts up'], []),
    #--- two events
    ('P(A or B) disagrees', AE, lambda b: two(['0.4', '0.5', '0.2', '0.8'], b), ['P(A∪B)=0.8 typed', 'other values give 0.7'], []),
    ('P(A|B) disagrees', AE, lambda b: two(['0.4', '0.5', '0.2', N, '0.5'], b), ['P(A|B)=0.5 typed', 'give 0.4'], []),
    ('they agree, one rounded', AE, lambda b: two(['0.4', '0.3', '0.2', '0.5', '0.67'], b), ['P(A|B)'], ['typed']),
    ('independent, from both', AE, lambda b: two([N, N, '0.12', '0.58', N, N, 1], b), ['P(A)=(3)÷(10)', 'P(B)=(2)÷(5)', 'or A and B swapped'], []),
    ('independent, P(B)=2P(A)', AE, lambda b: ask('conditional probability', 'Two Events', 9, [N, N, '0.08', N, N, N, 1, N, '2'], (), b), ['P(A)=(1)÷(5)', 'P(B)=(2)÷(5)'], []),
    ('independent, impossible', AE, lambda b: two([N, N, '0.4', '0.6', N, N, 1], b), ['Not independent with these'], []),
    #--- a probability table
    ('letters below 0', AE, lambda b: dx(['1,2,3', '0.2,a,b', '1.5'], b), ['below 0 or'], ['a=(11)']),
    ('a typed one below 0', AE, lambda b: dx(['0,1,2', '-0.2,0.7,0.5'], b), ['below 0 or'], []),
    ('E(X) disagrees', AE, lambda b: dx(['0,1,2', '0.2,0.5,0.3', '1.5'], b), ['E(X)=1.5 typed', 'give 1.1'], []),
    #--- tests
    ('a total in the mean\'s box', AE, lambda b: nt(['50', '4', 1, '5', '16', '832'], b), ['z=782', 'Check mean', "sample's mean, not its total"], []),
    ('the mean and the total disagree', AE, lambda b: nt(['50', '4', 1, '5', '16', '52', '900'], b), ['Mean=52 typed', 'give 56.25'], []),
    ('... and agree', AE, lambda b: nt(['50', '4', 1, '5', '16', '52', '832'], b), ['0.02275'], ['Check mean', 'typed']),
    ('0.024998 < 0.025', AE, lambda b: nt(['100', '10', 1, '2.5', '4', '109.8'], b), ['0.024998 < 0.025'], ['0.025 < 0.025']),
    ('binomial test: the actual level', AE, lambda b: ask('binomial hypothesis', 'Binomial Hypothesis', 5, ['20', '0.3', 0, '5', '2'], (), b), ['a 3.548% chance'], ['a 5% chance']),
    #--- mean, SD, outliers
    ('SD below 0', AE, lambda b: sd([N] * 6 + ['20', '-3', 1], b), ['more than 0'], []),
    ('outliers from the quartiles alone', AE, lambda b: sd([N] * 8 + [3, '20', '26', '32'], b), ['IQR=12', 'Lower limit=2', 'Upper limit=50'], []),
    ('IQR 120.05-111.95', AE, lambda b: ask('normal distribution', 'Normal Distribution', 13, ['116', '6'], (N,) * 3 * b, b), ['111.95'], ['=120-112=']),
    #--- Edexcel's rows
    ('aim 0.95', E, lambda b: ask('normal given that', 'Normal Distribution', 13, ['50', '4', N, '56'], (N, N, '0.95'), b), ['95 and not 0.95'], ['likely']),
    ('aim 95', E, lambda b: ask('normal given that', 'Normal Distribution', 13, ['50', '4', N, '56'], (N, N, '95'), b), ['unlikely to meet'], []),
    ('percentile 0.9', E, lambda b: ask('interpolation', 'Mean, SD, Outliers', 14, [N, '4,10,16,5'], ('0,10,20,30,50', '0.9', N, N), b), ['Percentile: 1 to 99'], []),
    ('histogram: bars 26, total 50', E, lambda b: ask('histogram', 'Histogram', 19, ['0', '4', '5', '2', '8'] + [N] * 8 + ['50', 0], (), b), ['Bars: 26, Total: 50'], []),
    # SciPy: B(20,0.3): P(X<=1)=0.0076, P(X<=2)=0.0355, P(X>=11)=0.0171, P(X>=10)=0.0480
    ('critical region, each tail closest to 2.5%', E, lambda b: br(1), ['CR: X≤2 or X≥11', 'Level=0.05263', 'P(X≤1)=0.007637, not as close', 'P(X≥10)=0.04796, not as close', 'As close as possible to 2.5%'], ['too big']),
    ('... not over it', E, lambda b: br(0), ['CR: X≤1 or X≥11', 'too big'], ['as close']),
    ('y=ax^n, raw points as log points', E, lambda b: keys('SQUARE PLUS 4 9 8 SQUARE 8 DIV COS XTT RPAR DOT 7 9 POW SQUARE RPAR EXE OK DOWN*2 OK DOWN OK DOWN*2 OK DOWN OK DOWN OK DOWN 2 EXE 1 2 EXE 5 EXE 7 0 EXE DOWN*9 EXE'), ['all but 0'], ['a=0 ']),
    ('two strings: T1 clashes', AE, lambda b: st(['30', '60', N, '2', N, '5'], b), ['T₁=5 typed', 'give 9.8'], []),
    ('two strings: T1 agrees', AE, lambda b: st(['30', '60', N, '2', N, '9.8'], b), ['T₂=17.0|T₂=16.97'], ['typed']),
    ('the bearing 045', E, lambda b: keys('EXP 9 6 SQRT SQUARE MUL DOT XTT MUL DOT 2 SQUARE SQRT DIV 9 6 MUL EXE 3 EXE 4 EXE 2 EXE 1 EXE DOWN*10 EXE'), ['=045°'], ['=45° Bearing']),
    ('approximation, n=10', E, lambda b: ask('normal approximation', 'Normal Approximation', 5, ['10', '0.5', 0, '5'], (), b), ['not over 5: a poor fit'], ['n is large']),
]
J = [(n, b, f(b), ans, bad) for n, bs, f, ans, bad in CASES for b in bs]
def seen(j):
    r = run(j[2] + ['DOWN'] * 30 + ['EXE'] + ['DOWN'] * 24, j[1])
    return ' '.join(t for f in r['frames'][len(j[2]):] for _, _, t in f).replace('  ', ' ').replace('| ', '').replace('= ', '=')
for (n, b, k, ans, bad), t in zip(J, par(seen, J)):
    n = ('Edexcel: ' if b else 'AQA: ') + n
    for s in ans: check('%s: %s' % (n, s), any(x in Said(t) for x in s.split('|')) or s in Said(t), t[:900])
    for s in bad: check('%s: no %s' % (n, s), s not in t, t[:900])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
