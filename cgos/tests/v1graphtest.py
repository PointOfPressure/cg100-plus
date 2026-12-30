#!/usr/bin/env python3
"""V1GRAPH: Graph&Table's circles, Trace, Graph Solve and Sketch Tangent / Normal (Sayer's list, 8 Dec:
"plotting circles and finding normals/tangents is buggy and laggy").

1. + off, against the real OS: frames in v1graph_ref/ were taken from the emulator (OS 02.20, Radian) on
   17 Dec 2026, from HOME: 5, the keys below. y=sqrt(4-x^2) and y=-sqrt(4-x^2) drawn (no gap at x=+-2),
   Root finds x=2, Root on sqrt(5-x^2) and on one graph y=x^2+1 says Not Found (one graph: no picking)
   and any key then goes to the Function tab, Trace at x=2 (Y=0) and x=2.1 (Y=ERROR), Max, Min on y=x^3
   (Not Found, not MIN (0,0)), a row that can't be read (2+, x^2+Y^2=4 in y1: Syntax ERROR, then the
   Function tab), Sketch Tangent / Normal at x=0, 1, 2 (the pointer and Y=0 with no line at the end),
   2.1 (Y=ERROR). Compared pixel by pixel (RGB); each case may differ in at most the pixels listed
   (NOT FIXED, as main: grid dots under the axis letter "y" (2), under the "Tangent" label (2); the
   tangent line's 3-px steps one column off the OS's (tan10); a leading "-" in the function list 4 px
   wider than the OS's (root5b)). main differs in 2 to 29505 pixels on these.
2. + on, Graph&Table from HOME, the answers on screen (TEXTLOG) and the Working lines: x^2+y^2=4 typed in
   y1 is an Eq row; Tangent / Normal on Eq circles, y= graphs and a Param graph at a typed x (T), with the
   AQA answers: 7356/2 Nov20 Q6b 3x+4y-43=0 (the readout y=-0.75x+10.75), SQP Q11b y=2x-11, Jun18 Q2 gradient 2/3 at the origin,
   7357/1 Jun22 Q5 y=-32x+16, 7356/1 Jun22 Q10 the surd line, Jun25 Q13b y=-x/8+3/2; an upright tangent
   at a semicircle's end (x=2); the readout: y=mx+c when m and c end as decimals, else ax+by+c=0
   (a fraction like 1/3), else the numbers (surds; the exact line in the Working); Degree: sin x's tangent at 0 is y=0.01745329x (pi/180), not y=x.
3. Speed (SIM_COST): with Full Screen the first Trace frame after a draw takes the kept values (the
   same picture as drawn with no caches, SIM_SLOW); Max works y out once per column.
    python3 tests/v1graphtest.py [-v]"""
import io, os, subprocess, sys
from said import Said, ordered
import numpy as np
from conform import list_strip_mask
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.join('..', 'sim', 'build', 'sim')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(keys, plus=False, rad=True, extra=None):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1')
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_FULL', 'SIM_SLOW', 'SIM_COST', 'SIM_LOWER'): e.pop(k, None)
    if not plus: e['SIM_VANILLA'] = '1'
    if rad: e['SIM_RAD'] = '1'
    e.update(extra or {})
    r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
    return r.stderr.decode('latin-1'), r.stdout

def after_last_key(log): return log[log.find('\n', log.rfind('KEY ')) + 1:].splitlines()
def strings(log):
    out = []
    for l in after_last_key(log):
        p = l.split(' ', 3)
        if p[0] in ('TEXT', 'MATH') and len(p) == 4 and p[3].strip(): out.append(p[3])
    return out
def work(log): return [l[5:] for l in log.splitlines() if l.startswith('WORK ')]
def pixels(ppm, png):
    a = np.asarray(Image.open(io.BytesIO(ppm)).convert('RGB'), int)
    b = np.asarray(Image.open(png).convert('RGB'), int)
    return int(((a != b).any(axis=2) & ~list_strip_mask((a != b).any(axis=2))).sum())    # V101FIX (conform.py)

# 1. + off against the OS
FRAMES = [
    ('semi', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK", 2),
    ('semi5', "SQRT 5 MINUS XTT SQUARE EXE MINUS SQRT 5 MINUS XTT SQUARE EXE NEXTTAB OK", 2),
    ('root1', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 2 1 OK", 2),
    ('root2', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 2 1 OK RIGHT", 3),
    ('root5', "SQRT 5 MINUS XTT SQUARE EXE MINUS SQRT 5 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 2 1 OK", 0),
    ('root5b', "SQRT 5 MINUS XTT SQUARE EXE MINUS SQRT 5 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 2 1 OK RIGHT", 8),
    ('nf1g', "XTT SQUARE PLUS 1 EXE NEXTTAB OK TOOLS 2 1", 0),
    ('r1g', "XTT SQUARE MINUS 1 EXE NEXTTAB OK TOOLS 2 1", 2),
    ('max1', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 2 2 OK", 2),
    ('x3min', "XTT POW 3 RIGHT EXE NEXTTAB OK TOOLS 2 3", 1),
    ('synt', "2 PLUS EXE NEXTTAB OK", 0),
    ('synt2', "2 PLUS EXE NEXTTAB OK OK", 0),
    ('yeq', "XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 4 EXE NEXTTAB OK", 0),
    ('tr19', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 3 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 3),
    ('tr20', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 3 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 3),
    ('tr21', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 3 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 2),
    ('tan0', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 6 2", 4),
    ('tan10', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 6 2 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 64),
    ('tan20', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 6 2 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 4),
    ('tan21', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 6 2 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 4),
    # the bounds of Graph Solve > integral dx on one graph: no picking; the pointer's middle open, the dashed line over
    # the readouts; under 0.01 Norm1's 9E-03; an upper bound equal to the lower refused (Select upper bound stays)
    ('int1', "XTT SQUARE EXE NEXTTAB OK TOOLS 2 5 1", 2),
    ('int2', "XTT SQUARE EXE NEXTTAB OK TOOLS 2 5 1 EXE RIGHT RIGHT RIGHT", 1),
    ('inteq', "XTT SQUARE EXE NEXTTAB OK TOOLS 2 5 1 2 EXE 2 EXE EXE", 12),
    ('intres', "XTT SQUARE EXE NEXTTAB OK TOOLS 2 5 1 EXE 0 EXE 1 EXE", 2),
    # the graph's label writes a fraction with Casio's own sign, a part bracketed only when it is not one number or letter
    ('frac1', "FRAC 1 DOWN XTT RIGHT EXE NEXTTAB OK TOOLS 3", 11),
    ('frac2', "FRAC XTT PLUS 1 DOWN XTT MINUS 1 RIGHT EXE NEXTTAB OK TOOLS 3", 5),
    ('frac3', "FRAC XTT DOWN 2 RIGHT EXE NEXTTAB OK TOOLS 3", 4),
    ('frac4', "FRAC 2 DOWN 3 XTT RIGHT EXE NEXTTAB OK TOOLS 3", 23),
    ('q09min', "FRAC 6 0 DOWN XTT MINUS XTT SQUARE RIGHT EXE NEXTTAB OK TOOLS 2 3", 4),
    # Trace's pointer is open in the middle
    ('trc', "XTT SQUARE EXE NEXTTAB OK TOOLS 3 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 2),
    ('nor20', "SQRT 4 MINUS XTT SQUARE EXE MINUS SQRT 4 MINUS XTT SQUARE EXE NEXTTAB OK TOOLS 6 3 RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT", 2),
]
# 2. + on: (name, keys from HOME, True: Radian, 'deg': Degree, 'van': + off, drawn (in order), not drawn, Working lines (in order))
G = '5 '
CIRC = 'XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 4 EXE '
NOV20 = 'XTT SQUARE PLUS ALPHA MINUS SQUARE PLUS 1 0 XTT MINUS 4 ALPHA MINUS MINUS 7 1 SHIFT LPAR 0 EXE '
SQP = 'LPAR XTT MINUS 7 RPAR SQUARE PLUS LPAR ALPHA MINUS PLUS 2 RPAR SQUARE SHIFT LPAR 5 EXE '
JUN18 = 'LPAR XTT MINUS 2 RPAR SQUARE PLUS LPAR ALPHA MINUS PLUS 3 RPAR SQUARE SHIFT LPAR 1 3 EXE '
Q5 = 'LPAR XTT MINUS 2 RPAR POW 4 RIGHT EXE '
SURD = 'SQRT 2 RIGHT DIV XTT SQUARE EXE '
SEMI = 'SQRT 4 MINUS XTT SQUARE EXE '
PAR = 'UP EXE EXE 3 BACK DOWN 4 LPAR 4 XTT PLUS 1 RPAR SQUARE EXE EXP MINUS 4 XTT RIGHT EXE UP '   # x=4(4T+1)^2, y=e^(-4T)
TAN, NOR = 'NEXTTAB OK TOOLS 6 2 ', 'NEXTTAB OK TOOLS 6 3 '
NEG, X = r'\x87', r'\x90'
PLUS = [
    ('x^2+y^2=4 typed in y1: an Eq row, drawn', G + CIRC + 'NEXTTAB OK', True, ['2', '1', 'O'], ['Syntax ERROR'], []),
    ('x^2+y^2=4 typed in y1: Sketch names it Eq1', G + CIRC + TAN, True, ['Eq1:', 'Tangent'], ['Syntax ERROR'], []),
    ('Y=2x+1 typed in y1: the row y1=2x+1', G + 'ALPHA MINUS SHIFT LPAR 2 XTT PLUS 1 EXE', True, [r'2' + X + '+1'], ['Eq1'], []),
    ('Nov20 Q6b: tangent at (1,10): 3x+4y-43=0', G + NOV20 + TAN + '1 EXE', True, ['Tangent', 'X=1', 'Y=10', 'Line: y=' + NEG + '0.75' + X + '+10.75'], [], []),
    ('Nov20 Q6b: Show Working, the radius method', G + NOV20 + TAN + '1 EXE TOOLS EXE', True, ['Working: Tangent Line'], [],
     ['Circle:', 'radius 10', 'Point (1, 10)', 'Gradient of radius', 'Tangent gradient = -1', 'y - 10 = ', 'y =', '3x + 4y ' + NEG + ' 43 = 0']),
    ('SQP Q11b: tangent at (5,-1): y=2x-11', G + SQP + TAN + '5 EXE', True, ['X=5', 'Y=' + NEG + '1', 'Line: y=2' + X + NEG + '11'], [], []),
    ('Jun18 Q2: tangent at the origin, gradient 2/3', G + JUN18 + TAN + '0 EXE', True, ['X=0', 'Y=0', 'Line: 2x' + NEG + '3y=0'], [], []),
    ('Jun18 Q2: DOWN: the other point at x=0', G + JUN18 + TAN + '0 EXE DOWN', True, ['X=0', 'Y=' + NEG + '6', 'Line: 2x+3y+18=0'], [], []),
    ('circle: tangent at x=-2 is upright', G + CIRC + TAN + 'MINUS 2 EXE', True, ['Line: x=' + NEG + '2'], [], []),
    ('circle: normal at the top is x=0', G + CIRC + NOR + '0 EXE', True, ['Normal', 'Y=2', 'Line: x=0'], [], []),
    ('circle: x=1, the surd point (1, sqrt3)', G + CIRC + TAN + '1 EXE', True, ['Y=1.732050808', 'Line: y=' + NEG + '0.57735027' + X + '+2.30940108'], [], []),
    ('circle: x=1 Show Working: gradient of radius sqrt3', G + CIRC + TAN + '1 EXE TOOLS EXE', True, ['Working: Tangent Line'], [],
     ['Centre (0, 0), radius 2', 'Gradient of radius', 'Tangent gradient']),
    ('Jun22 Q5: tangent y=-32x+16', G + Q5 + TAN + '0 EXE', True, ['Line: y=' + NEG + '32' + X + '+16'], ['32.0000'], []),
    ('Jun22 Q5: normal y=x/32+16 (0.03125 exactly)', G + Q5 + NOR + '0 EXE', True, ['Line: y=0.03125' + X + '+16'], [], []),
    ('Jun22 Q10: sqrt2/x^2 at x=2: the surd line in the Working', G + SURD + TAN + '2 EXE TOOLS EXE', True, ['Working: Tangent Line'], [],
     ['At x=2: dy/dx = ', 'y = ', 'y - ', 'y =']),
    ('Jun22 Q10: the readout', G + SURD + TAN + '2 EXE', True, ['Y=0.3535533906', 'Line: y=' + NEG + '0.35355339' + X + '+1.06066017'], [], []),
    ('semicircle (+ on): tangent at its end x=2 is upright', G + SEMI + TAN + '2 EXE', True, ['X=2', 'Y=0', 'Line: x=2'], [], []),
    ('semicircle (+ on): normal at x=2 is y=0', G + SEMI + NOR + '2 EXE', True, ['Line: y=0'], [], []),
    ('semicircle (+ off): at x=2 no line, as the OS', G + SEMI + TAN + ' '.join(['RIGHT'] * 20), 'van', ['X=2', 'Y=0'], ['Line:'], []),
    ('Degree: sin x at 0 is y=0.01745329x, not y=x', G + 'SIN XTT RPAR EXE ' + TAN + '0 EXE', 'deg', ['Line: y=0.01745329' + X], ['Line: y=' + X], []),
    ('Radian: sin x at 0 is y=x', G + 'SIN XTT RPAR EXE ' + TAN + '0 EXE', True, ['Line: y=' + X], [], []),
    ('Jun25 Q13b Param (Degree): T=0, y=-0.125x+1.5', G + PAR + TAN, 'deg', ['T=0', 'X=4', 'Y=1', 'Line: y=' + NEG + '0.125' + X + '+1.5'], [], []),
    ('Jun25 Q13b Param: Show Working', G + PAR + TAN + 'TOOLS EXE', 'deg', ['Working: Tangent Line'], [], ['At t=0: x = 4, y = 1', 'dy/dt', 'dx/dt', 'dy/dx', 'y - 1 = ', 'x + 8y ' + NEG + ' 12 = 0']),
]

def frame_case(c):
    name, keys, allow = c
    return run('5 ' + keys)[1]
def plus_case(c):
    name, keys, rad, want, lack, wl = c
    return run(keys, plus=rad != 'van', rad=rad != 'deg')[0]
with ThreadPoolExecutor(16) as ex:
    fr = list(ex.map(frame_case, FRAMES))
    pl = list(ex.map(plus_case, PLUS))
for (name, keys, allow), ppm in zip(FRAMES, fr):
    n = pixels(ppm, 'v1graph_ref/%s.png' % name)
    check('OS frame %s: %d pixels differ (at most %d)' % (name, n, allow), n <= allow)
for (name, keys, rad, want, lack, wl), log in zip(PLUS, pl):
    have = strings(log)
    miss = ordered(have, want) + ['NOT ' + w for w in lack if any(w in Said(s) for s in have)]
    if wl: miss += ['WORK ' + w for w in ordered(work(log), wl)]
    check(name, not miss, '%s\n     drawn: %s\n     work: %s' % (miss, ' | '.join(have)[:600], ' | '.join(work(log))[:500]))

# 3. speed and the cached pictures
def cost(keys, extra):
    log, ppm = run(keys, extra=dict(extra, SIM_COST='1'))
    rows = [l.split() for l in log.splitlines() if l.startswith('COST ')]
    return rows, ppm
TWO = SEMI + 'MINUS ' + SEMI
for keys, what in (('TOOLS 3', 'Trace'), ('TOOLS BACK', 'a popup closed'), ('TOOLS 6 2', 'Sketch Tangent')):
    rows, ppm = cost('5 ' + TWO + 'NEXTTAB OK ' + keys, {'SIM_FULL': '1'})
    slow = run('5 ' + TWO + 'NEXTTAB OK ' + keys, extra={'SIM_FULL': '1', 'SIM_SLOW': '1'})[1]
    draw, last = int(rows[-1 - len(keys.split())][2]), int(rows[-1][2])
    check('Full Screen: %s after the draw takes the kept values (%dK of the draw\'s %dK)' % (what, last // 1000, draw // 1000), last < draw * 0.7)
    check('Full Screen: %s: the same picture as with no caches' % what, ppm == slow)
rows, _ = cost('5 ' + TWO + 'NEXTTAB OK TOOLS 2 2 OK', {})
ev = int(rows[-1][7])
check('Max on the semicircle: y once per column (%d evaluations, main 762)' % ev, 0 < ev < 600)
print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
