#!/usr/bin/env python3
"""Mechanics, question types of 9MA0/32 October 2021 (docs/reports/REPORT-edx-fix4.md): two particles with the one on a slope
going down it, a slope given as tan, a rod pushed at a rough floor, F<=mu R before mu, a velocity-time graph to sketch.
Opened from HOME by the question's words; the paper's numbers and others by hand."""
import os, sys
os.environ['SIM_ROWS'] = '1'     # the rows in the engine's order, each answer in full (cgos/src/formview.c)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('oct21stattest.py', encoding='utf-8').read().split('NORM, BIN, DATA')[0])      # its keys, rows and ask
PUL = ('pulley', 'Connected Particles', 14)
ROD = ('vertical wall', 'Further: Rod or Prism', 14)
TH = 'TAN ALPHA XTT RPAR SHIFT LPAR 5 FRAC 4 RIGHT'.split()
def rod(l, w, mu, about, board=1, isb=0):
    """tan(theta)=5/4, its length, weight, mu, a push P at the foot, which way it would move"""
    c = lambda n: ['OK'] + ['DOWN'] * n + ['OK', 'DOWN']
    return ['HOME', 'CATALOG'] + word('vertical wall') + ['EXE'] + TH + ['EXE'] + typed(l) + ['EXE', 'DOWN'] + typed(w) + ['EXE', 'DOWN'] + typed(mu) + ['EXE', 'DOWN', 'DOWN', '0', 'EXE', 'ALPHA', '4', 'EXE'] + c(2) + c(isb) + c(about) + ['NEXTTAB']
CASES = [
    ('Oct21 Q2b: 3m down the slope, a=g/10', ask(*PUL, (3, '3m', 'm', N, N, 'frac{1}{6}', N, N, N, 2, N, 'frac{3}{4}', N, N), (N, 3)), ['a=0.1g'], ['sin θ=0.6, cos θ=0.8', '3Mg sin θ-1÷6×12gm÷5-T=3Ma', 'Rising, m₂: T-Mg=Ma', 'a straight line from the origin']),
    # by hand: 10g sin 30-0.1x10g cos 30-2g over 12 = 1.7428; T=2(9.8+a)
    ('10 kg and 2 kg at 30 degrees', ask(*PUL, (3, '10', '2', N, N, '0.1', N, N, N, 0, N, '30', N, N), (N, N)), ['a=1.74', 'T=23.1'], ['m₁ goes down: friction acts up the slope', 'Rising, m₂: T-2×9.8=2a']),
    # by hand: 8g x 0.6-3g over 11 = 1.8g/11 = 1.6036; T=3(9.8+a)
    ('8 kg, 3 kg, smooth, sin=3/5', ask(*PUL, (3, '8', '3', N, N, N, N, N, N, 0, N, 'frac{3}{5}', N, N), (N, 1)), ['a=1.6', 'T=34.2'], ['sin θ=0.6: sin θ=0.6, cos θ=0.8']),
    ('mu from a=g/10', ask(*PUL, (3, '3m', 'm', 'frac{g}{10}', N, N, N, N, N, 2, N, 'frac{3}{4}', N, N), (N, 3)), ['μ=0.167'], ['Rising, m₂']),
    ('up the slope as before', ask(*PUL, (3, '2', '5', N, N, '0.2', N, N, N, 0, N, '30', N, N), (N, N)), ['a=5.12', 'T=23.4'], ['Hanging, m₂: 5×9.8-T=5a']),
    ('at rest as before', ask(*PUL, (3, '5', '2', N, N, '0.5', N, N, N, 0, N, '30', N, N), (N, N)), ['At rest: a=0', 'T=19.6'], []),
    ('Oct21 Q3b: k=9/10', rod('2a', 'mg', 'frac{1}{2}', 2), ['Push=(9gm)÷(10)'], ['P = F+S']),
    # by hand: S=100x2/5=40, F=20: 60 and 20
    ('push, up the wall: 60', rod('4', '100', '0.2', 2), ['Push=60 N'], []),
    ('push, slipping down: 20', rod('4', '100', '0.2', 1), ['Push=20 N'], []),
    ('Oct21 Q3a: ladder, F≤μR first', ask('ladder', 'Ladder', 3, (N, N, N)) [:-1] + ['2', 'ALPHA', 'XTT', 'EXE', 'NEXTTAB'], ['μ≥0.5 cot θ', 'μ=0.5 cot θ'], ['At rest: F≤μR', 'About to slip (limiting)']),
    ('Oct21 Q2c: sketch a velocity-time graph', ['HOME', 'CATALOG'] + word('sketch a velocity time graph') + ['EXE', 'NEXTTAB'], ['A straight line', 'Starts at (0,0)'], ['because the acceleration is constant']),
    ('its corners, in words', ask('sketch a velocity time graph', 'Velocity-Time Graph', 6, ('0,5,12,16', '0,8,8,0')), [], ['Sketch: straight lines from (0, 0) to (5, 8) to (12, 8) to (16, 0)']),
]
flat = lambda s: s.replace('| ', '').replace('  ', ' ')
for (n, k, ans, wk), (a, w) in zip(CASES, par(lambda c: every(c[1]), CASES)):
    a = flat(a)
    for s in ans: check('%s: %s' % (n, s), s in a or s.replace('=', '= ') in a, a[:500])
    for s in wk: check('%s, Working: %s' % (n, s), s in w, w[:700])
BAD = [
    ('a push, no way chosen', rod('2a', 'mg', 'frac{1}{2}', 0), 1, 'Choose: it is about to'),
    ('a push below 0', rod('2a', 'mg', 'frac{1}{2}', 1), 1, 'below 0'),
    ('a push below 0, AQA', rod('2a', 'mg', 'frac{1}{2}', 1, 0), 0, 'below 0'),
    ('tan typed as an angle', ask(*PUL, (3, '3m', 'm', N, N, 'frac{1}{6}', N, N, N, 2, N, 'frac{3}{4}', N, N), (N, N)), 1, 'Under 1'),
    ('tan typed as an angle, AQA', ask(*PUL, (3, '3m', 'm', N, N, 'frac{1}{6}', N, N, N, 2, N, 'frac{3}{4}', N, N), (), 0), 0, 'Under 1'),
    ('two letters: which way?', ask(*PUL, (3, 'k', 'm', N, N, N, N, N, N, 2, N, '30', N, N), (N, N)), 1, 'Choose: it moves'),
]
for (n, k, b, why), r in zip(BAD, par(lambda c: run(c[1], c[2]), BAD)): check('refused: ' + n, why in ' '.join(r['texts']), joined(r))
# by hand: 3mg/2-3mg mu cos 30-mg = 4mg/10, so mu=0.1/(3 cos 30)
r = run(ask(*PUL, (3, '3m', 'm', 'frac{g}{10}', N, N, N, N, N, 2, N, '30', N, N), (), 0), 0)
check('AQA, a given and the letter cancels: mu, no m=0 kg', 'μ=0.0384900' in ' '.join(r['texts']), joined(r))
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
