#!/usr/bin/env python3
"""EDXFIX3 (23 Dec): what lost marks in 9MA0/02 October 2021, a question type at a time, replayed from HOME: the paper's own
numbers (its mark scheme's answers) and at least two more of the same kind, worked by hand.

    python3 tests/edxfix3test.py [-v]          (SIM=... another build)"""
from said import Said
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
exec(open('edxcalctest.py').read().split("\nC = []")[0].split('"""', 2)[2].replace("if deg: e['SIM_DEG'] = '1'", "e['SIM_DEG' if deg else 'SIM_RAD'] = '1'"))   # its keys(), form(), cas(); Radian unless deg
ONE.update({'@': 'SHIFT 2'})      # theta

C = []
def F(name, title, search, fields, want, no=(), **kw): C.append((name, lambda: form(title, search, fields, **kw), want, no))
def K(name, cmd, want, no=(), **kw): C.append((name, lambda: cas(cmd, **kw), want, no))
def P(name, ks, want, no=(), board='1', deg=True):
    """Any keys from HOME: w:letters n:digits; all the text from the last * on"""
    def run():
        out, at = [], 0
        for k in ks.split():
            if k == '*': at = len(out)
            elif k[:2] == 'w:': out += ['DOT' if c == '_' else LET[c] for c in k[2:].upper()]
            elif k[:2] == 'n:': out += [{'-': 'MINUS', '.': 'DOT'}.get(c, c) for c in k[2:]]
            else: out.append(k)
        log = play(out, board, deg)
        i = [m.start() for m in re.finditer(r'^KEY ', log, re.M)][at]
        return ' | '.join(dict.fromkeys(texts(log[i:])))
    C.append((name, run, want, no))

#--- a series with cos(180n) in it: a geometric one (Q9) --------------------------------------------
GEO = 'HOME CATALOG w:infinity EXE '
N = 'ALPHA 8 '
def geo(a, b, rest): return GEO + 'LPAR FRAC %s DOWN %s RIGHT RPAR POW ' % (a, b) + N + 'RIGHT ' + rest + ' EXE NEXTTAB * TOOLS EXE PGDOWN PGDOWN'
P('Q9: (3/4)^n cos(180n), n from 2: 9/28', geo(3, 4, 'COS n:180 ' + N + 'RPAR EXE 2'), ['(9)/(28)', 'cos(180n)=(-1)', '(9)/(16)'], ['Not geometric'])
P('(1/3)^n sin(90(2n+1)), n from 0: 3/4', geo(1, 3, 'SIN n:90 LPAR 2 ' + N + 'PLUS 1 RPAR RPAR EXE 0'), ['(3)/(4)'], ['Not geometric'])
P('(2/5)^n cos(n pi), n from 1: -2/7', geo(2, 5, 'COS ' + N + 'SHIFT 7 RPAR EXE 1'), ['(2)/(7)', 'r=-'], ['Not geometric'])
P('5(1/2)^n cos(360n), n from 0: 10', GEO + '5 LPAR FRAC 1 DOWN 2 RIGHT RPAR POW ' + N + 'RIGHT COS n:360 ' + N + 'RPAR EXE 0 EXE NEXTTAB * TOOLS EXE PGDOWN PGDOWN', ['= 10', 'for every n'], ['Not geometric'])
P('(1/2)^n cos(90n) is still not one', geo(1, 2, 'COS n:90 ' + N + 'RPAR EXE 1').split(' *')[0].replace('NEXTTAB', '* NEXTTAB'), ['Not geometric'])
P('180n in Radian: says what to set', geo(3, 4, 'COS n:180 ' + N + 'RPAR EXE 2').split(' *')[0].replace('NEXTTAB', '* NEXTTAB'), ['Angle is Radian'], deg=False)
P('Q9 on AQA', geo(3, 4, 'COS n:180 ' + N + 'RPAR EXE 2'), ['(9)/(28)'], ['Not geometric'], board='0')
#--- its n with a negative ratio, and what the equations alone let through (seriestest.py has the numbers) --
S = 'HOME CATALOG w:geometric_sequence EXE DOWN DOWN '
def row(name, ks, want, no=(), work=False, board='0'): P(name, S + ks + ' EXE ' + ('NEXTTAB * TOOLS EXE PGDOWN PGDOWN' if work else '* NEXTTAB'), want, no, board)
HALF = 'FRAC MINUS 1 DOWN 2 RIGHT EXE '
row('a=r=-1/2, term 0.0625: n=4', HALF + HALF + 'DOWN n:0.0625', ['The sizes: ', 'n = 4', 'is negative'], ['No Solution'], True)
row('the same on Edexcel', HALF + HALF + 'DOWN n:0.0625', ['is negative', 'n = 4'], ['No Solution'], True, '1')
row('a=6, r=-0.5, sum 3.75: n=4', '6 EXE n:-0.5 EXE DOWN DOWN n:3.75', ['is positive', '4 fits', '-0.75'], ['No Solution'], True)
row('a=3, r=-2, term 50: between terms 5 and 6', '3 EXE n:-2 EXE DOWN n:50', ['No Solution', 'Term 5=48, term 6=-96'])
row('a=3, r=-2, term -48: the sign', '3 EXE n:-2 EXE DOWN n:-48', ['No Solution', 'Term 5=48, not -48'])
row('a=6, r=-0.5, sum 5: between sums 2 and 3', '6 EXE n:-0.5 EXE DOWN DOWN 5', ['No Solution', 'Sum 2=3, sum 3=4.5'])
row('a=6, r=-0.5, sum 4: never reached', '6 EXE n:-0.5 EXE DOWN DOWN 4', ['No Solution', 'The sums tend to 4'])
row('r=-1, term -3: every even n', '3 EXE n:-1 EXE DOWN n:-3', ['Infinitely Many Solutions', 'Every even n fits', 'terms 3, -3, 3'], ['No Solution'])
row('r=-1, sum 3: every odd n', '3 EXE n:-1 EXE DOWN DOWN 3', ['Infinitely Many Solutions', 'Every odd n fits'], ['No Solution'])
row('r=-1, term 4: none', '3 EXE n:-1 EXE DOWN 4', ['No Solution', 'terms 3, -3, 3'])
row('r=1, sum 42: n=7', '6 EXE 1 EXE DOWN DOWN n:42', ['na = 42', 'n = 7', 'so it diverges'], ['No Solution'], True)
row('r=0, term 0: every n from 2', '3 EXE 0 EXE DOWN 0', ['Every n from 2 fits'])
row('a, n, sum: no false r=1', '6 EXE DOWN 4 EXE DOWN n:3.75', ['-0.5'], ['Solution 2'])
row('n=3, term 3, sum 9: r=1 as well', 'DOWN DOWN 3 EXE 3 EXE 9', ['Solution 2', '-0.5', '12'])
row('a=3, sum to infinity 1: r=-2, none', '3 EXE DOWN DOWN DOWN DOWN 1', ['No Solution', '=-2', 'needs -1<r<1'])
row('r=2 with a sum to infinity: none', 'DOWN 2 EXE DOWN DOWN DOWN 5', ['No Solution', 'no sum to infinity'])
row('n=4, term -1/9, sum to infinity 2.25: a=3', 'DOWN DOWN 4 EXE FRAC MINUS 1 DOWN 9 RIGHT EXE DOWN n:2.25', ['-0.33333', 'a = 3'], ['1.0434'], True)
row('fractions: n=5, not 5ln(2/3)/(ln2-ln3)', '3 EXE FRAC 2 DOWN 3 RIGHT EXE DOWN FRAC n:16 DOWN n:27 RIGHT', ['(211)/(27)', '5'], ['ln('])

#--- a number times the rate (Q14b, c) ----------------------------------------------------------------
D = 'Differential Equation', 'differential eq'
F('Q14b: 1200dh/dt=24-5h, 2 at first', *D, ['c3', '1200', '24-5h', '0', '2'],
  ['1200 dh/dt = ', '(14e^(-(t)/(240)))/(5)', '(24)/(5)', 'Limit of h=', 'A tank deeper than 4'])
F('Q14c: it never reaches 5', *D, ['c3', '1200', '24-5h', '0', '2', '-', '-', '-', '5'], ['h never reaches 5', 'Limit of h='], ['ERROR'])
F('3dy/dt=12-6y, 5 at first: 2+3e^(-2t)', *D, ['c1', '3', '12-6y', '0', '5'], ['3e^(-2t)', 'Limit of y=', 'lower limit'])
F('2000dV/dt=300-V, 50 at first: 300-250e^(-t/2000)', *D, ['c5', '2000', '300-v', '0', '50'], ['250e^(-(t)/(2000))', '300', 'Limit of V='])
F('nothing in front: as before', *D, ['c1', '', '4-2y', '0', '5'], ['3e^(-2t)'], ['The rate on its own'])
F('Q14b on AQA', *D, ['c3', '1200', '24-5h', '0', '2'], ['(14)/(5e^((t)/(240)))', '1200 dh/dt = '], board='0')
F('... 4dy/dx=xy, 3 at first, on AQA: 3e^(x^2/8)', *D, ['c0', '4', 'xy', '0', '3'], ['3e^('], ['ERROR'], board='0')

#--- forming it from the flow (Q14a) ------------------------------------------------------------------
R = 'Connected Rates of', 'tank'
F('Q14a: V=24h, 0.48-0.1h: 1200dh/dt=24-5h', *R, ['v=8(3)h', '-', '0.48-0.1h'], ['dV/dh=', '24', '1200dh/dt=', '24-5h', 'Chain rule: dh/dt=(dV/dt)/(dV/dh)'])
F('base 10, in 0.5, out 0.2h: 100dh/dt=5-2h', *R, ['v=10h', '-', '0.5-0.2h'], ['100dh/dt=', '5-2h'])
F('a cylinder 4pi: dh/dt=(6-h)/(4pi)', *R, ['v=4pih', '-', '6-h'], ['dV/dh=', '4\xe6O'], ['ERROR'])
F('a ball: dV/dt=5 at r=2 is 5/(16pi)', *R, ['v=frac{4}{3}pir^{3}', '-', '5', '2'], ['dr/dt=', '(5)/(16\xe6O)'], ['ERROR'])

#--- f and g, a stationary point to verify, a point in letters ----------------------------------------
G = 'Functions f and', 'functions f and'
F('Q2b: gf(1.8) is 39/40', *G, ['c2', '7-2x^2', '-', 'frac{3x}{5x-1}', '-', '1.8'], ['gf= ', '(39)/(40)', 'Work out f first, then g'])
F('gf(2) with f=x+3, g=x^2: 25', *G, ['c2', 'x+3', '-', 'x^2', '-', '2'], ['gf= ', '25'])
F('fg(2) of the same: 7', *G, ['c1', 'x+3', '-', 'x^2', '-', '2'], ['fg= ', '7'])
F('gf(x) of the same: (x+3)^2', *G, ['c4', 'x+3', '-', 'x^2'], ['gf(x)', '(x+3)'])
ST = 'Stationary Points', 'stationary points'
F('Q5b: stationary at 1', *ST, ['5x^{4}-24x^{3}+42x^2-32x+11', '-', '-', '-', '-', '1'], ['Shown: stationary there', '0, so it is a stationary point', 'inflection'], ['ERROR'])
F('x^3-12x: stationary at -2', *ST, ['x^{3}-12x', '-', '-', '-', '-', '-2'], ['Shown: stationary there'], ['ERROR'])
F('x^3-12x: not at 1', *ST, ['x^{3}-12x', '-', '-', '-', '-', '1'], ['Not stationary there'], ['Shown'])
I = 'Image of a Point', 'image of a point'
F('Q11c: (3k/2,k) on y=3-5f(x/2)', *I, ['(frac{3k}{2},k)', '3-5F(frac{x}{2})'], ['(3k, -5k+3)'])
F('(a,2a) on y=2f(x-1): (a+1,4a)', *I, ['(a,2a)', '2F(x-1)'], ['(a+1, 4a)'])
F('(4,p) on y=f(2x)+3: (2,p+3)', *I, ['(4,p)', 'F(2x)+3'], ['(2, p+3)'])

#--- a model as printed, below a level (Q15) --------------------------------------------------------------
W = 'R sin(x+', 'r sin'
wheel = ['2cos(x)-sin(x)', 'c2', '3+4cos(0.5t)-2sin(0.5t)']
F('Q15b: typed with 0.5t as printed', *W, wheel, ['Max=7.472135955', 'Greatest first at t=11.639', 'put a function of t in place of 3'], ['not made'])
F('Q15c: under water for 3.34', *W, wheel + ['-', '-', '-', '0'], ['Below 0 for ', '3.3419', 't = 3.68493 and t = 7.02685'], ['ERROR'])
# 5+10sin(t) below 0: t from 7pi/6 to 11pi/6, 2pi/3 = 2.0944
F('5+6sin t+8cos t below 0: 2pi/3', *W, ['6sin(x)+8cos(x)', '-', '5+6sin(t)+8cos(t)', '-', '-', '-', '0'], ['Below 0 for ', '2.0943951'])
# 10-(3sin 30t+4cos 30t) below 7.5: 3sin+4cos above 2.5: cos u > 1/2: 120 degrees of 360 at 30 a time: 4
F('10-(3sin 30t+4cos 30t) below 7.5: 4', *W, ['3sin(x)+4cos(x)', '-', '10-3sin(30t)-4cos(30t)', '-', '-', '-', '7.5'], ['Below 7.5 for 4 |'], ['ERROR'], deg=True)
F('never below', *W, wheel + ['-', '-', '-', '-2'], ['never below -2'])
F('on AQA: the model with 0.5t', *W, ['2cos(x)-sin(x)', 'c2', '3+4cos(0.5t)-2sin(0.5t)'], ['Max=7.472135955', 'where x='], ['not made'], board='0')

#--- comments ------------------------------------------------------------------------------------------
P('Q15d: refine the model', 'HOME CATALOG w:refine_model * EXE NEXTTAB TOOLS EXE PGDOWN PGDOWN', ['Refine, improve a model', 'water level changes'], ['rope'])
F('Q10c: a is T when l=1', 'Exponential Model', 'exponential mod', ['c2', 'c2', 'c1', '-0.7', '0', '0.21', '0.45'], ['a is the value of y when x', '=1: 2.218', 'a=2.21'])
F('y=ab^x: a at x=0', 'Exponential Model', 'exponential mod', ['c1', '-', '-', '0', '5', '2', '20'], ['a is the value of y when x=0', 'b: y is multiplied by 2 each'])
SK = 'HOME CATALOG w:sketch EXE EXE ALPHA LPAR MINUS CATALOG DOWN DOWN DOWN EXE EXE 2 XTT MINUS 3 ALPHA LPAR RIGHT EXE DOWN EXE EXE TOOLS DOWN EXE UP * EXE'
P('Q11a: the key points with k never set', SK, ['(3K/2,K)', '(2K,0)', '(K,0)', '(0,K-3K)', 'Drawn with k=1'])

#--- sectors in letters (Q6) ---------------------------------------------------------------------------
S = 'Arc and Sector', 'sector'
F('Q6: middle r=2r, the pair r=r', *S, ['2r', '@', '-', '-', '-', '-', '-', 'r'],
  ['Each angle beside it= | -(\xe6G)/(2)+(\xe6O)/(2)', 'Area of all three= | (3r^2\xe6G)/(2)+(\xe6Or^2)/(2)', 'Perimeter of all three= | r\xe6G+4r+\xe6Or', 'r^2(3\xe6G+\xe6O)'], ['ERROR'])
F('in letters: arc, area', *S, ['2r', '@'], ['Arc=2r\xe6G', 'Sector=2r^2\xe6G'], ['ERROR', 'all three'])
F('perimeter 20: the angle is (20-2r)/r, the area 10r-r^2', *S, ['r', '-', '-', '-', '-', '-', '20'], ['(-2r+20)/(r)', '-r^2+10r'], ['ERROR'])
# 6, 1.2 and a pair of 4: 21.6+16(pi-1.2)/2; 12+7.2+4(pi-1.2)
F('numbers: 6, 1.2 and a pair of 4', *S, ['6', '1.2', '-', '-', '-', '-', '-', '4'], ['37.13274123', '26.96637061'], ['ERROR'])
F('numbers alone: as before', *S, ['5', '1.2'], ['Arc=6', 'Segment=3.349511425', '0.9707963'])

#--- a curve's letters from its normal or tangent (Q8b) -------------------------------------------------
M = 'Implicit Curve', 'implicit curve'
F('Q8b: p=2, q=-5', *M, ['px^{3}+qxy+3y^2=26', '-1', '-4', '-', '-', '19x+26y+123=0'], ['p=2', 'q=-5', '4q-p+22 = 0', '57p-102q-624'], ['ERROR'])
F('from the tangent: x^2+xy+y^2=7 at (2,1)', *M, ['x^2+pxy+qy^2=7', '2', '1', '-', '-', '-', '5x+4y=14'], ['p=1', 'q=', '2p+q-3 = 0', 'q = 1'], ['ERROR'])
F('one letter, y from the normal: a=1', *M, ['x^2+axy+y^2=7', '2', '-', '-', '-', '4x-5y=3'], ['x = 2: y = 1', 'so -6a+6=0', '(c) Solve: | a=1'], ['ERROR'])
F('a point that does not fit', *M, ['x^2+axy+y^2=8', '2', '1', '-', '-', '4x-5y=3'], ['No Solution'], ['a= |'])

#--- a positive constant in an equation (Q11b) ----------------------------------------------------------
MOD = 'CATALOG w:modulus EXE '
K('Q11b: k<x<5k/3', 'solve(K-abs(2X-3K)>X-K)', ['K<X<(5K)/(3)', 'K is a positive constant'], ['ERROR'])
K('|x-2a|<=|3x+a|: x<=-3a/2, x>=a/4', 'solve(abs(X-2A)<=abs(3X+A))', ['(-3/2)*A', '(1/4)*A', 'Fails: ((-3/2)*A)<X'], ['ERROR'])
K('|x-4k|=2x: 4k/3 only', 'solve(abs(X-4K)=2X)', ['((4/3)*K)]', '4K, not in this part'], ['ERROR'])
K('not alike in x and k: refused', 'solve(X^2+3K*X<4,X)', ['Two letters'])
P('Q11b from HOME', 'HOME ' + MOD + 'ALPHA LPAR MINUS CATALOG DOWN DOWN DOWN EXE EXE 2 XTT MINUS 3 ALPHA LPAR RIGHT CATALOG' + ' PGDOWN' * 4 + ' EXE' + ' PGDOWN' * 8 + ' EXE' + ' DOWN' * 6 + ' EXE XTT MINUS ALPHA LPAR * EXE', ['(5K)/(3)', 'for k>0'], ['ERROR'])

#--- a substitution with a root (Q12) --------------------------------------------------------------------
U = 'Integration by Substitution', 'by substitution'
F('Q12: x/(1+sqrt x), 0 to 16: 104/3-2ln 5', *U, ['frac{x}{1+sqrt{x}}', '-', '1+sqrt{x}', '0', '16'], ['(104-6ln(5))/(3)', '31.44779'], ['ERROR'])
F('1/(3+sqrt(2x+1)), 0 to 4: 2+3ln(2/3)', *U, ['frac{1}{3+sqrt{2x+1}}', '-', '3+sqrt{2x+1}', '0', '4'], ['0.7836046'], ['ERROR'])
F('sqrt x/(1+sqrt x), 1 to 4: 1+2ln(3/2)', *U, ['frac{sqrt{x}}{1+sqrt{x}}', '-', '1+sqrt{x}', '1', '4'], ['1.8109302'], ['ERROR'])
F('says what is wrong: 1/x from -1 to 1', *U, ['frac{1}{x}', '-', 'x+1', '-1', '1'], ['no value somewhere between the limits'], ['Check each field'])

passed = 0
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '6'))) as ex: got = list(ex.map(lambda c: c[1](), C))
for (name, _, want, no), g in zip(C, got):
    flat = re.sub(r' *\| *', ' ', g)                      # (a line cut in two on the screen)
    miss = [w for w in want if w not in Said(g) and w not in flat] + ['NOT ' + w for w in no if w in g]
    passed += not miss
    if V or miss: print('ok  ' if not miss else 'FAIL', name, miss, g[:1200] if miss else '')
print('passed %d of %d' % (passed, len(C)))
